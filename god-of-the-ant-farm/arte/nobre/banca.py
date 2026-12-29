# banca: a joiner's bench for the furniture of the palace that is lived in (planos/vitrine.md §3, the group «corte») — a face's drawing
# whose every part knows its matter (Des), the pieces of a set by name and the models put together from them (Banca), the bake of a set, the
# far level part by part, the sheet. It came from the Greek state's hand (povos/grego_estado.py); a people's file keeps only its pieces.
#   b = Banca(); D = Des(.6, .4); D.filete(…); b.prancha('tampo', .6, .4, .03, {'Z': D}, id=3); b.monta('mesa', ('tampo', T(0, .7, 0)), anc=…)
#   SO=mesa TAM=512 FINO=2: one function of a set alone, small and coarse: a draft (never packed)
import math, os, pickle, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'povos')]
from scipy import ndimage as nd
import forma as f, motivos as mo
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z
from relevo import Folha, traco
from grego import outra, petalas

SO = [k for k in os.environ.get('SO', '').split(',') if k]; TAM = int(os.environ.get('TAM', 0)); FINO = float(os.environ.get('FINO', 2 if 0 < TAM < 1024 else 1.5))
q90 = math.pi / 2; ESP = f.ESPELHO; DG = lambda *k: np.diag([*k, 1.0])
def T(x=0, y=0, z=0, r=0.0, rx=0.0, rz=0.0): return mat(rot_y(r) @ rot_x(rx) @ rot_z(rz), (x, y, z))


class Des:
    """A drawing for a face w × h metres (x to the right, y up from its lower left corner): its relief and what each part of it is made of."""
    def __init__(s, w, h, ppm=1100): s.w, s.h = w, h; s.F = Folha(w, h, ppm / FINO, 1, em_x=False); s.M = {}
    def m(s, fn): return s.F.mascara(fn)
    def ret(s, x0, y0, x1, y1): return s.m(lambda c, p: mo.ret(c, p, x0, y0, x1, y1))
    def cor(s, m, mat_):
        for k in s.M: s.M[k] = s.M[k] * (1 - m)
        if mat_: s.M[mat_] = np.maximum(s.M.get(mat_, 0), m)
    def poe(s, m, alto, mat_=None, larg=.004, jeito='redondo'):
        if alto: s.F.z += s.F.secao(m, jeito, larg) * alto
        if mat_ is not None: s.cor(m, mat_)
        return s
    def filete(s, x0, y0, x1, y1, w=.004, alto=.0015, mat_='ouro'):
        """A thin frame just inside a rectangle."""
        m = np.clip(s.ret(x0, y0, x1, y1) - s.ret(x0 + w, y0 + w, x1 - w, y1 - w), 0, 1); return s.poe(m, alto, mat_, w / 2)
    def discos(s, pts, r, alto, mat_, larg=None): return s.poe(s.m(lambda c, p: [mo.disco(c, p, x, y, r) for x, y in pts]), alto, mat_, larg or r)
    def img(s, H, x, y, w, h, k, mat_, vira=False, corte=.10, so=None):
        """A drawing of forma.py (a palmette, a wave…) set with its lower left corner at (x, y)."""
        Y, X = np.mgrid[0:s.F.ny, 0:s.F.nx].astype(np.float32); X = (X + .5) / s.F.px - x; Y = s.h - (Y + .5) / s.F.py - y; q = (X >= 0) & (X <= w) & (Y >= 0) & (Y <= h); I = np.zeros(X.shape, np.float32); I[q] = le_img(H, w - X[q] if vira else X[q], Y[q], w, h, False)
        if so is not None: I = I * so
        s.F.z += I * k; s.cor(f.passo(corte, corte * 2.2, I).astype(np.float32), mat_); return s
    def cola(s, P, x, y, e, alto, mats, vira=False, zera=True):
        """A clay figure seen from the front (figura.Peca), its own (0, 0) at (x, y), e times its size, alto metres deep at the most."""
        Y, X = np.mgrid[0:s.F.ny, 0:s.F.nx].astype(np.float32); X = ((X + .5) / s.F.px - x) / e * (-1 if vira else 1); Y = (s.h - (Y + .5) / s.F.py - y) / e; ph, pw = P.h.shape; I = [(P.y0 + ph / P.px - Y) * P.px - .5, (X - P.x0) * P.px - .5]; le = lambda a: nd.map_coordinates(np.asarray(a, np.float32), I, order=1, mode='constant')
        m = le(P.m.astype(np.float32)); h = le(P.h) / P.h.max() * alto; s.F.z = np.where(m > .5, np.maximum(h, s.F.z if not zera else 0), s.F.z)
        for mt in dict.fromkeys(mats.values()):   # (the parts of one matter painted at once: one by one, a hair of the ground showed between them)
            q = sum(P.tags[k].astype(np.float32) for k, x in mats.items() if x == mt and k in P.tags)
            if np.ndim(q): s.cor(np.clip(le(q), 0, 1) * (m > .3), mt)
        return s
    def le(s, a, b):
        """Read at (a, b), metres from the face's middle: → (metres out, {mask})."""
        return le_img(s.F.z, a + s.w / 2, b + s.h / 2, s.w, s.h, False), {k: le_img(v, a + s.w / 2, b + s.h / 2, s.w, s.h, False) for k, v in s.M.items()}


class Banca(dict):
    """The pieces of a set by name; the models as they are put together from them."""
    def __init__(s): s.montas = {}; s.anc = {}; s.perto = {}
    def poe(s, n, alta, leve, **k): s[n] = Peca(n, alta, leve, **k); return n
    def prancha(s, n, w, h, d, des=None, r=.003, passo=.0020, faces='xXyYzZ', id=3, ch=0.0, **k):
        """A board: des = {face: Des}; ch: the light one's own bevel (else its edges are only drawn)."""
        des = des or {}; k.setdefault('gaiola', .008)
        def rel(face, a, b):
            if face not in des: return np.zeros_like(a)
            return des[face].le(a, b)
        al = f.junta([q for q, fc in zip(faces_altas(w, h, d, r, passo * FINO, rel), 'xXyYzZ') if fc in faces]); return s.poe(n, al, f.caixa(w, h, d, ch, faces=faces), id=id, **k)
    def chapa(s, n, w, h, D, passo=.0014, id=3, **k):
        """One face alone, toward +Z."""
        k.setdefault('gaiola', .007); return s.poe(n, f.placa(w, h, max(3, int(w / passo / FINO)), max(3, int(h / passo / FINO)), D.le if D is not None else None), f.placa(w, h, 2, 2), id=id, **k)
    def torno(s, n, prof, rel, lados, id=1, res=300, h=.0011, **k):
        P, C = f.perfil(*prof, h=h * FINO); k.setdefault('gaiola', .007); return s.poe(n, f.torno(P, int(res / FINO), rel), f.torno_leve(C, lados), id=id, **k)
    def monta(s, nome, *partes, anc=None, lod=None, duplo=False):
        """partes: (piece, where, where…). duplo: a sheet alone, seen from both sides (a hanging cloth)."""
        s.montas[nome] = [outra(s[n], *vs) for n, *vs in partes if vs]; s.anc[nome] = (anc or {}, lod) + ((True,) if duplo else ())


def faces_altas(w, h, d, r, passo, rel):
    """forma.caixa_alta, face by face (a board whose back nobody sees leaves it out)."""
    guarda_, out = f.junta, []; f.junta = lambda q: q
    try: out = f.caixa_alta(w, h, d, r, passo, rel, max_n=1100)
    finally: f.junta = guarda_
    return out



def aneis(y, *faixas): return np.maximum.reduce([((y > a) & (y < b)).astype(float) for a, b in faixas])
_M = {}
def des_(nome, fn):
    if nome not in _M: _M[nome] = fn()
    return _M[nome]
def PALM(n=9): return des_('palm%d' % n, lambda: f.palmeta(768, 768, 1.0, n, 1.5, .18))
def ONDA(): return des_('onda', lambda: f.ondas_v(512, 256, 2.0))
def OVO(): return des_('ovo', lambda: f.ovos(384, 480, .8))
def CONTA(): return des_('conta', lambda: f.contas(512, 256))
def ANT(): return des_('ant', lambda: f.antemio(1536, 384, 4.0, 2))
def roseta(D, x, y, R, n=12, mat_='marfim', botao='ouro', alto=.0012):
    Y, X = np.mgrid[0:D.F.ny, 0:D.F.nx].astype(np.float32); X = (X + .5) / D.F.px - x; Y = D.h - (Y + .5) / D.F.py - y; m, h = petalas(X, Y, R, n, .24, veia=max(.0012, R * .028)); D.F.z += h * alto; D.cor(m.astype(np.float32), mat_); D.discos([(x, y)], R * .19, alto * 1.4, botao)


def disco(b, n, R, D, bojo, lados=24, k=2, **o):
    """A round boss toward +Z: its middle bojo metres out, its drawing D read flat."""
    def gr(nr, na, det):
        r, a = np.meshgrid(np.linspace(0, R, nr), np.linspace(0, TAU, na + 1), indexing='ij'); X, Y = r * np.sin(a), r * np.cos(a); d, M = D.le(X, Y) if det else (0 * X, {}); return f.grade(np.stack([X, Y, bojo * np.sqrt(np.clip(1 - (r / R) ** 2 * .98, 0, 1)) + d], -1), vira=True, uv=np.stack([X, Y], -1), A={q: v.ravel() for q, v in M.items()})
    o.setdefault('gaiola', .006); return b.poe(n, gr(int(R / .0011 / FINO), int(R * 6 / .0011 / FINO), True), gr(k + 1, lados, False), **o)


def casas_de(L, montas, n):
    """Where the shade of each piece is taken, when it stands in more than one place: one of each model it is in, and others of them up to n (forno.grava)."""
    out = {}
    for p in L:
        C = [(m, w, M) for m, ps in montas.items() for q in ps if q.nome == p.nome for w, M in enumerate(q.vezes)]; E = [next(c for c in C if c[0] == m) for m in dict.fromkeys(c[0] for c in C)]; r = [c for c in C if not any(c is e for e in E)]
        if len(C) < 2: continue
        if r and len(E) < n: E += [r[i] for i in np.unique(np.linspace(0, len(r) - 1, n - len(E)).astype(int))]
        out[p.nome] = [([(q.nome, q.vezes) for q in montas[m]], w, M) for m, w, M in E]
    return out


def assa(fns, tam, MASC, casas=1):
    """The functions of a set called on one bench; their pieces laid in one picture and baked. → (models, maps, points a metre, anchors, close looks). casas: in how many of its places a repeated piece's shade is taken (1: the first alone)."""
    t0 = time.time(); b = Banca()
    for fn in fns:
        if SO and fn.__name__ not in SO: continue
        b.atual = fn.__name__; fn(b); print('  %s: %.0f s' % (fn.__name__, time.time() - t0), flush=True)
    dono = {}
    for m, ps in b.montas.items():
        for p in ps: dono.setdefault(p.nome, (m, p.vezes))
    L = [b[n] for n in b if n in dono]
    for p in L: p.modelo, p.vezes = dono[p.nome]
    dens = f.empacota(L, tam, 4); print('  %.1f M faces, densidade %.0f pontos/m' % (sum(len(p.alta.F) for p in L) / 1e6, dens), {m: sum(len(p.leve.tri()) * len(p.vezes) for p in ps) for m, ps in b.montas.items()}, flush=True)
    m = f.grava(L, tam, MASC, ao=20 if FINO == 1 else 8, ao_longe=.30, ao_perto=.02, casas=casas_de(L, b.montas, casas) if casas > 1 else None); uv = {p.nome: p.leve for p in L}
    for ps in b.montas.values():
        for p in ps: p.leve = uv[p.nome]
    return b.montas, m, dens, b.anc, b.perto



def sem(m, k):
    """The leaf m without the faces that k (of their normals) leaves out."""
    F = m.tri(); a, b, c = (m.V[F[:, i]] for i in range(3)); n = np.cross(b - a, c - a); n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; return f.enxuga(f.Malha(m.V, F[k(n)], uv=m.uv, N=m.N))


# (the far level part by part: the sculptor's quadrics, given the whole at once, weld two mirrored halves where they meet — and
#  their drawings run into each other — and eat the thin boards. A flat part stays as it is; only the rich ones are thinned.)
INTEIRA = ('soco', 'cornija', 'arquitrave', 'teto')


def ao_longe(ps, tri=None, LONGE={}):
    """Its far leaf to each part of a model: a quarter of the triangles in all (or tri)."""
    n = lambda m: len(m.tri()); rica = []
    for p in ps:
        if p.nome in LONGE: p.longe = LONGE[p.nome](p.leve)
        elif n(p.leve) <= 18 or p.nome.split('-')[-1] in INTEIRA: p.longe = p.leve
        else: rica.append(p)
    if not rica: return
    resto = (tri or .246 * sum(n(p.leve) * len(p.vezes) for p in ps)) - sum(n(p.longe) * len(p.vezes) for p in ps if p not in rica); k = resto / sum(n(p.leve) * len(p.vezes) for p in rica); assert k > .05, 'nada sobra para as partes ricas'
    for p in rica: m = p.leve; p.longe = f.fecha_normais(f.decima(f.Malha(m.V, m.tri(), uv=m.uv), max(8, int(n(m) * k)), uv='mantem'), 100)


def guarda(A, set_, r, tex, LONGE={}):
    M, _, _, anc, perto = r
    for k, ps in M.items(): ao_longe(ps, anc[k][1], LONGE)
    A.guarda(set_, {set_: dict(t=tex)}, {k: dict(lods=(lambda q: q[:1] if len(q[0][3]) <= 120 else q)(f.lods(v, anc[k][1])), anc={a: [round(float(q), 4) for q in c] for a, c in anc[k][0].items()} or None, **(dict(duplo=1) if len(anc[k]) > 2 else {})) for k, v in M.items()}); pickle.dump(perto, open(A.em(set_ + '.perto'), 'wb'))


def olha(A, set_, lado=640, **kw):
    """A sheet of each model of a set: from both sides, and close."""
    import ver as w; d = A.abre(set_); a, n, o = next(iter(d['tex'].values()))['t']; perto = pickle.load(open(A.em(set_ + '.perto'), 'rb'))
    for k, x in d['modelos'].items(): print(k, [len(q[3]) for q in x['lods']], '%.0f s' % w.folha(A.em('ver-%s.png' % k), x['lods'][0], a, n, o, **{**dict(vistas=((28, 14, 1.0), (200, 12, 1.0)), perto=perto.get(k), lado=lado, colunas=3, legenda=k), **kw}), flush=True)
