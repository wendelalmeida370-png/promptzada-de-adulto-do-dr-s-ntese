# grego_estado: the state's hand of the Greek palace that is lived in — «o marfim e o mar» (planos/vitrine.md §9) —: the ruler's study (the
# desk, the table of the map, the archive, the scribe's desk), the treasury (the coffer, the shelves, the strong door), the chamber (the bed of
# the two swans, the small shrine) and the small things of the state. The hall's own joinery: ebony frames, cedar fields, bone inlay, blue ground.
#   VENV/bin/python arte/nobre/povos/grego_estado.py estado [camara cofres] [ver] [tinta]     sculpts, bakes and paints a set (drafts in NOBRE_RASCUNHO)
#   SO=mesa-gabinete TAM=512 …                                                        a quick draft of one model alone (never packed)
#   VENV/bin/python arte/nobre/povos/grego_estado.py porta                            the strong door (a sheet, as grego_porta.py)
#   VENV/bin/python arte/nobre/povos/grego_estado.py pacote                           writes js/nobre-grego-corte-3.js
# Every piece is drawn EMPTY: what it holds is the building's (anc: apoioN a free top [x, y, z, w, d], nichoN a pigeonhole [x, y, z, w, h, d]).
import math, os, pickle, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
from scipy import ndimage as nd
import forma as f, tinta as t, motivos as mo, figura as fg
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z, v3, u, tira
from atelie import Atelie
from relevo import Folha
import grego as g
from grego import outra, volta, petalas, pata, hipocampo, cheia
from grego_porta import golfinho, redondo

A = Atelie('grego', grupo='corte', sufixo='-3', Q={'estado': dict(a=46, n=('webp', 66), o=60), 'camara': dict(a=52, n=44, o=60), 'cofres': dict(a=44, n=36, o=56), 'porta-forte': dict(a=72, n=58, o=46)}, relevo=dict(estado=.5, camara=.5, cofres=.5))
feito, assado, guarda = A.feito, A.assado, A.guarda
SO = [k for k in os.environ.get('SO', '').split(',') if k]; TAM = int(os.environ.get('TAM', 1024)); FINO = float(os.environ.get('FINO', 1.5 if TAM >= 1024 else 2))  # (a draft: coarser steps)
q90 = math.pi / 2; ESP = f.ESPELHO; DG = lambda *k: np.diag([*k, 1.0])
def T(x=0, y=0, z=0, r=0.0, rx=0.0, rz=0.0): return mat(rot_y(r) @ rot_x(rx) @ rot_z(rz), (x, y, z))
MASC = ('ouro', 'marfim', 'azul', 'rubro', 'bronze', 'escuro')


# ------------------------------ the bench ------------------------------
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
        al = f.junta([q for q, fc in zip(_faces_altas(w, h, d, r, passo * FINO, rel), 'xXyYzZ') if fc in faces]); return s.poe(n, al, f.caixa(w, h, d, ch, faces=faces), id=id, **k)
    def chapa(s, n, w, h, D, passo=.0014, id=3, **k):
        """One face alone, toward +Z."""
        k.setdefault('gaiola', .007); return s.poe(n, f.placa(w, h, max(3, int(w / passo / FINO)), max(3, int(h / passo / FINO)), D.le if D is not None else None), f.placa(w, h, 2, 2), id=id, **k)
    def torno(s, n, prof, rel, lados, id=1, res=300, h=.0011, **k):
        P, C = f.perfil(*prof, h=h * FINO); k.setdefault('gaiola', .007); return s.poe(n, f.torno(P, int(res / FINO), rel), f.torno_leve(C, lados), id=id, **k)
    def monta(s, nome, *partes, anc=None, lod=None):
        """partes: (piece, where, where…)."""
        s.montas[nome] = [outra(s[n], *vs) for n, *vs in partes if vs]; s.anc[nome] = (anc or {}, lod)


def _faces_altas(w, h, d, r, passo, rel):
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
def DOLF(): return des_('dolf', lambda: redondo(golfinho(), 420))
def roseta(D, x, y, R, n=12, mat_='marfim', botao='ouro', alto=.0012):
    Y, X = np.mgrid[0:D.F.ny, 0:D.F.nx].astype(np.float32); X = (X + .5) / D.F.px - x; Y = D.h - (Y + .5) / D.F.py - y; m, h = petalas(X, Y, R, n, .24, veia=max(.0012, R * .028)); D.F.z += h * alto; D.cor(m.astype(np.float32), mat_); D.discos([(x, y)], R * .19, alto * 1.4, botao)


# ------------------------------ the study ------------------------------
def _perna_bicho():
    """A lion's leg for a table, .62 high, the paw to +Z: the thigh under a leaf, the hock, a gilt anklet. → high Malha."""
    Tb = lambda q, r, k=0.0, **o: u(f.Tubo(q, r, **o), k)
    P = [Tb([(0, .635, -.004), (0, .560, .004), (0, .455, .030), (0, .345, .022), (0, .235, -.012), (0, .150, -.016), (0, .080, .000)], [.0400, .0445, .0415, .0310, .0225, .0205, .0230], n=60), u(f.Movido(pata(), mat(s=.86)), .014)]
    P += [Tb([(.018 * s_, .50, .050), (.017 * s_, .38, .046), (.012 * s_, .27, .012)], [.012, .011, .006], .014) for s_ in (1, -1)] + [Tb([(0, .30, -.022), (0, .235, -.036), (0, .170, -.026)], [.010, .0125, .007], .012)] + [tira(f.Tubo([(.030 * s_, .42, .012), (.024 * s_, .33, .010), (.018 * s_, .25, -.008)], [.004, .005, .002]), .010) for s_ in (1, -1)]
    m = f.barro(P, .0023 * min(FINO, 1.6), it=2); V = m.V; an = np.arctan2(V[:, 0], V[:, 2] - .010)
    # (the leaf of the thigh: five lobes hanging from the block; the anklet: a cord between two rings)
    w = np.clip((.632 - V[:, 1]) / .150, 0, 1); q = np.abs(((an * 6 / TAU) % 1) - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((w - .45) / .55, 0, 1) ** 1.8, 0, 1)); d = la * .94 - q; fo = f.domo(np.maximum(d, 0), .45) * (w < 1) * (.62 + .38 * np.exp(-(q / .13) ** 2))
    y = V[:, 1]; an_ = f.domo(.0050 - np.abs(y - .136), .005) + f.domo(.0050 - np.abs(y - .170), .005); co = (np.abs(y - .153) < .012) * (.5 + .5 * np.sin(an * 9 + y * 420)); m = m.desloca(.0046 * fo + .0032 * an_ + .0020 * co)
    return m.marca(marfim=f.passo(.22, .34, fo) * (y < .612), ouro=np.maximum(f.passo(.1, .35, an_), ((y > .612) & (y < .628)).astype(float)), escuro=0)


def gabinete(b):
    """The ruler's desk: 1.6 × .8 × .76."""
    X, Z, E_ = .70, .312, .046; yt = .76
    D = Des(.8, .4); D.poe(D.ret(0, 0, .8, .4), 0, None)  # (a quarter of the top: (0, 0) the table's middle)
    fa = np.clip(D.ret(0, 0, .8, .4) - D.ret(0, 0, .728, .328), 0, 1); D.cor(fa, 'escuro'); n = 10
    for i in range(n): D.img(ONDA(), .038 + i * .069, .334, .069, .038, .0006, 'marfim')
    for i in range(5): D.img(np.rot90(ONDA(), 1), .734, .0 + i * .0655, .038, .0655, .0006, 'marfim')
    D.cor(D.ret(.728, .328, .8, .4), 'escuro'); roseta(D, .764, .364, .029, 10); D.filete(-.1, -.1, .728, .328, .0045, .0008); D.filete(-.1, -.1, .7965, .3965, .0035, .0008)
    li = np.clip(D.ret(-.1, -.1, .655, .255) - D.ret(-.1, -.1, .6525, .2525), 0, 1); D.poe(li, .0004, 'marfim', .002); D.img(PALM(), .560, .160, .088, .088, .0009, 'marfim', so=None); roseta(D, 0, 0, .085, 16); an = D.m(lambda c, p: c.drawCircle(0, 0, .098, mo.traco(.0042) if hasattr(mo, 'traco') else _traco(.0042))); D.poe(an, .0008, 'ouro', .002)
    D.F.z -= f.passo(.7955, .800, _x(D)) * .003 + f.passo(.3955, .400, _y(D)) * .003
    al = f.placa(.8, .4, int(.8 / .0013 / FINO), int(.4 / .0013 / FINO), D.le).r(rot_x(-q90)).t(.4, 0, -.2); b.poe('g-tampo', al, f.placa(.8, .4, 2, 2).r(rot_x(-q90)).t(.4, 0, -.2), id=4, gaiola=.006)
    # the edge: a bead of ivory between two gold lines, on ebony
    D = Des(.4, E_); D.filete(-.1, .036, .5, .041, .005, .0014); D.filete(-.1, .004, .5, .009, .005, .0014)
    for i in range(10): D.img(CONTA(), i * .04, .0125, .04, .020, .0036, 'marfim', corte=.05)
    b.chapa('g-beira', .4, E_, D, id=3, peso=1.1); b.chapa('g-avesso', 1.6, .8, None, id=3, peso=.10)
    # the rail: dolphins at the leap over the running wave, all to the middle; the block over each leg
    D = Des(.66, .092); c = D.ret(.006, .010, .654, .082); D.cor(c, 'azul'); D.filete(.0, .004, .66, .088, .0045, .0020)
    for i in range(11): D.img(ONDA(), .008 + i * .0586, .0095, .0586, .026, .0022, 'marfim', vira=True)
    for x in (.11, .33, .55): D.cola(DOLF(), x, .0505, .098, .0050, dict(corpo='marfim', nadadeira='ouro', olho='escuro'), vira=True)
    b.prancha('g-saia', .66, .092, .026, {'Z': D}, r=.002, id=3, faces='yYzZ', passo=.0012, peso=1.35)
    D = Des(.086, .092); D.filete(.004, .004, .082, .088, .004, .0016); roseta(D, .043, .046, .030, 12, alto=.0026); b.prancha('g-bloco', .086, .092, .086, {'Z': D, 'X': D, 'z': D, 'x': D}, r=.002, id=3, faces='zxXZ', passo=.0011, peso=1.1)
    D = Des(1.10, .070); D.filete(.0, .0, 1.10, .070, .004, .0014); D.filete(.016, .014, 1.084, .056, .0025, .0008, 'marfim'); [roseta(D, x, .035, .015, 8, alto=.0016) for x in (.10, 1.0)]; [D.discos([(x, .035)], .019, .003, 'bronze', .006) for x in (.40, .70)]; b.prancha('g-gaveta', 1.10, .070, .012, {'Z': D}, r=.002, id=4, faces='xXyYZ', passo=.0014, peso=.75)
    an = np.linspace(0, TAU, 65)[:-1]; ci = lambda n_: np.stack([.024 * np.sin(np.arange(n_) * TAU / n_), .024 * np.cos(np.arange(n_) * TAU / n_), 0 * np.arange(n_)], 1); lv = f.varre(f.redonda(5, .0042), ci(12), fecha=True); b.poe('argola', f.varre(f.redonda(14, .0040), ci(80), fecha=True).marca(bronze=1), lv, id=10, gaiola=.004, peso=.8)
    pb = _perna_bicho(); b.poe('g-perna', pb, f.leve_de(pb, 520, .0042, peso=lambda V: np.where(V[:, 1] < .16, .5, 1)), id=1, gaiola=.010, peso=.9)
    P = (('p', .006, 0), ('p', .012, .004), ('c', .017, .060, .10), ('p', .024, .062), ('r', .024, .074, .5), ('p', .015, .076), ('s', .022, .215, .15), ('p', .029, .217), ('r', .029, .235, .5), ('p', .029, .260))
    def rt(U, V, an, y): k = aneis(y, (.062, .074), (.217, .235)); mf = aneis(y, (.236, .261)); q = mf * f.domo(.5 - np.abs((an / TAU * 10) % 1 - .5), .4); return q * .0022, dict(ouro=k, marfim=mf * f.passo(.1, .3, q))
    b.torno('g-travessa', P, rt, 8, id=1, res=200, peso=.8)
    legs = [T(sx * X, 0, Z) if sz > 0 else T(sx * X, 0, -Z, math.pi) for sx in (1, -1) for sz in (1, -1)]
    b.monta('mesa-gabinete', ('g-tampo', *[T(0, yt, 0) @ DG(sx, 1, sz) for sx in (1, -1) for sz in (1, -1)]), ('g-beira', *[T(-.6 + .4 * i, yt - E_ / 2, .4) for i in range(4)], *[T(0, 0, 0, math.pi) @ T(-.6 + .4 * i, yt - E_ / 2, .4) for i in range(4)], *[T(0, 0, 0, s_ * q90) @ T(x, yt - E_ / 2, .8) for s_ in (1, -1) for x in (-.2, .2)]), ('g-avesso', T(0, yt - E_, 0, 0, q90)),
            ('g-saia', T(.33, .668, Z + .010), ESP @ T(.33, .668, Z + .010), T(0, 0, 0, math.pi) @ T(.33, .668, Z + .010), T(0, 0, 0, math.pi) @ ESP @ T(.33, .668, Z + .010), *[T(0, 0, 0, s_ * q90) @ e_ @ T(.142, .668, X + .010) @ DG(.43, 1, 1) for s_ in (1, -1) for e_ in (np.eye(4), ESP)]), ('g-bloco', *[T(sx * X, .668, sz * Z) for sx in (1, -1) for sz in (1, -1)]),
            ('g-gaveta', T(0, .668, -Z - .028, math.pi)), ('argola', *[T(x, .654, -Z - .040, math.pi, .25) for x in (.15, -.15)]), ('g-perna', *[M @ DG(1, 1, .80) for M in legs]), ('g-travessa', *[M for sx in (1, -1) for M in (T(sx * X, .153, 0) @ mat(rot_x(-q90)) @ T(0, -.260, 0), T(sx * X, .153, 0) @ mat(rot_x(q90)) @ T(0, -.260, 0))]),
            anc=dict(apoio1=(0, yt, 0, .60, .50), apoio2=(-.50, yt, 0, .34, .50), apoio3=(.50, yt, 0, .34, .50)))
    b.perto['mesa-gabinete'] = [((.45, .70, .35), 1.0, 25, 25), ((.70, .25, .32), 1.1, 40, 8), ((0, .68, -.35), 1.1, 180, 8)]


def _traco(w): from relevo import tinta; p = tinta(); import skia; p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); return p
def _x(D): return ((np.arange(D.F.nx) + .5) / D.F.px)[None, :].astype(np.float32)
def _y(D): return (D.h - (np.arange(D.F.ny) + .5) / D.F.py)[:, None].astype(np.float32)


class Dobrado(f.Prim):
    """Prims carved on their front alone, met by their own mirror (z → −z): a beast seen from both sides."""
    def __init__(self, P, M): self.P, self.I, self.M = P, np.linalg.inv(M), np.asarray(M, float); self.e = abs(np.linalg.det(self.M[:3, :3])) ** (1 / 3)
    def bbox(self):
        b = [p.bbox() for p in self.P if p.op == 'u']; lo = np.min([q[0] for q in b], 0); hi = np.max([q[1] for q in b], 0); lo[2] = -hi[2]; C = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]) @ self.M[:3, :3].T + self.M[:3, 3]; return C.min(0), C.max(0)
    def sdf(self, P): q = P @ self.I[:3, :3].T + self.I[:3, 3]; q[:, 2] = np.abs(q[:, 2]); return f.CS.field_at(self.P, q) * self.e


def mapa(b):
    """The table of the map: 1.8 × 1.2 × .85; the slab's field 12 mm under its rim, for the sheet; two trestles, each two horses of the sea back to back."""
    yt, E_, RB = .85, .052, .078
    D = Des(.9, .6, 1000); ar = np.clip(D.ret(0, 0, .9, .6) - D.ret(0, 0, .9 - RB, .6 - RB), 0, 1); D.cor(ar, 'azul'); n = 11; w = (.9 - RB) / n
    for i in range(n): D.img(ONDA(), i * w, .6 - RB + .013, w, .050, .0014, 'marfim')
    n = 7; w = (.6 - RB) / n
    for i in range(n): D.img(np.rot90(ONDA(), 1), .9 - RB + .013, i * w, .050, w, .0014, 'marfim')
    D.cor(D.ret(.9 - RB, .6 - RB, .9, .6), 'azul'); roseta(D, .9 - RB / 2, .6 - RB / 2, .031, 12); D.filete(-.1, -.1, .896, .596, .0055, .0012); D.filete(-.1, -.1, .9 - RB + .009, .6 - RB + .009, .0055, .0012)
    roseta(D, 0, 0, .105, 16); D.poe(D.m(lambda c, p: c.drawCircle(0, 0, .120, _traco(.005))), .0006, 'ouro', .002); D.filete(-.1, -.1, .9 - RB - .05, .6 - RB - .05, .0035, .0004, 'marfim')
    z_ = D.F.z - .012 * f.passo(.0, .004, np.minimum(.9 - RB - _x(D), .6 - RB - _y(D))) - .003 * np.maximum(f.passo(.894, .9, _x(D)), f.passo(.594, .6, _y(D))); D.F.z = z_.astype(np.float32)
    def grd(xs, ys, fn): X, Y = np.meshgrid(xs, ys, indexing='ij'); d, M = fn(X, Y); return f.grade(np.stack([X, Y, d], -1), uv=np.stack([X, Y], -1), A={k: v.ravel() for k, v in M.items()}).r(rot_x(-q90))
    n_ = lambda L: np.linspace(0, L, int(L / .0014 / FINO)); q = .9 - RB, .6 - RB; al = grd(n_(.9), n_(.6), lambda X, Y: D.le(X - .45, Y - .3)); lv = grd(np.array([0, q[0] - .004, q[0], .9]), np.array([0, q[1] - .004, q[1], .6]), lambda X, Y: (np.where((X < q[0] - .001) & (Y < q[1] - .001), -.012, 0.), {})); b.poe('m-tampo', al, lv, id=4, gaiola=.009, peso=.80)
    D = Des(.3, E_)
    for i in range(6): D.img(OVO(), i * .05, .010, .05, .034, .0050, 'marfim', corte=.08)
    D.filete(-.1, .0445, .4, .0490, .0045, .0014); D.filete(-.1, .0025, .4, .0070, .0045, .0014); b.chapa('m-beira', .3, E_, D, id=3); b.chapa('m-avesso', 1.8, 1.2, None, id=3, peso=.08)
    # the horses: two whole beasts of cedar, their manes and fins gilt
    P, G, F = hipocampo(); K, C = 1.075, .525; MZ = np.eye(4); MZ[:3, :3] = np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]) * K; MZ[:3, 3] = (0, .060 - .150 * K, C)   # (the panel's x runs to −z: they look outward)
    N_ = f.barro([u(Dobrado(P + G, MZ))], .0036 * min(FINO, 1.5), it=2, coarse=4); V = (N_.V - MZ[:3, 3]) @ np.linalg.inv(MZ[:3, :3]).T; V[:, 2] = np.abs(V[:, 2]); dg = f.campo(G, V) - f.campo(P, V); ou = f.passo(.0012, -.0008, dg)
    from scipy import spatial; Cc = f.reparte(F, 900); Tn = f.nrm(np.gradient(Cc, axis=0)); _, j = spatial.cKDTree(Cc).query(V[:, :2]); r_ = np.interp(j / 900, np.linspace(0, 1, 9), [.074, .070, .057, .046, .038, .031, .024, .017, .011]); q = V[:, :2] - Cc[j]; lado = -q[:, 0] * Tn[j, 1] + q[:, 1] * Tn[j, 0]; an = np.arctan2(V[:, 2] / .66, lado); la = an / math.pi * 6; fi = j / 900 * 30; fr = np.floor(fi); e = (fi % 1) - 1.7 * ((la + .5 * (fr % 2)) % 1 - .5) ** 2; esc = np.where(e > 0, 1 - .8 * e, .30)
    k = (1 - ou) * f.passo(5.0, 8.0, fi) * f.passo(.115, .085, np.linalg.norm(q, axis=1)); N_ = N_.desloca((esc - .6) * .0048 * np.sqrt(r_ / .07) * k); N_.marca(ouro=ou, escuro=f.passo(.0105, .0092, np.linalg.norm(V - [.172, .712, .0265], axis=1)) * 1.0, marfim=0)
    b.poe('m-cavalo', N_, f.leve_de(N_, 860, .0065, peso=lambda V: np.where(V[:, 1] > .45, .55, 1)), id=11, gaiola=.016, peso=.72)
    # the post between them, the beams, the shoe, the long rail
    Pp = (('p', .046, 0), ('p', .046, .016), ('r', .046, .040, .5), ('p', .030, .044), ('s', .040, .250, .2), ('p', .050, .253), ('r', .050, .273, .5), ('p', .034, .277), ('c', .028, .560, .06), ('p', .040, .564), ('r', .040, .578, .5), ('c', .056, .672, .20), ('p', .056, .686))
    def rp(U, V, an, y): k = aneis(y, (.016, .040), (.253, .273), (.564, .578)); fl = ((y > .29) & (y < .552)) * -.0030 * np.abs(np.sin(an * 8)) ** .5; w_ = np.clip((y - .580) / .092, 0, 1); q = np.abs((an * 8 / TAU) % 1 - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((w_ - .5) / .5, 0, 1) ** 2, 0, 1)); H = f.domo(np.maximum(la * .94 - q, 0), .4) * ((y > .582) & (y < .672)); return fl + H * .004, dict(ouro=k, marfim=f.passo(.08, .25, H))
    b.torno('m-poste', Pp, rp, 10, id=1, res=260, peso=.75)
    D = Des(1.04, .058); D.filete(0, .003, 1.04, .055, .0045, .0016); D.cor(D.ret(.02, .012, 1.02, .046), 'azul')
    for i in range(10): D.img(PALM(7), .024 + i * .1 - .002, .011, .096, .034, .0022, 'marfim')
    b.prancha('m-trave', .10, .058, 1.04, {'X': D, 'x': D}, r=.003, id=8, faces='xXyzZ', passo=.0016, peso=.8); D = Des(1.10, .060); D.filete(0, .046, 1.10, .053, .007, .0022); [roseta(D, x, .024, .017, 8, alto=.002) for x in (.05, .55, 1.05)]; b.prancha('m-sapata', .15, .060, 1.10, {'X': D, 'x': D}, r=.005, id=8, faces='xXYzZ', passo=.0020, peso=.7, ch=.004)
    D = Des(.55, .07); D.filete(0, .008, .55, .012, .004, .001, 'marfim'); D.filete(0, .058, .55, .062, .004, .001, 'marfim'); b.prancha('m-longa', .55, .07, .045, {'Z': D, 'z': D}, r=.003, id=3, faces='yYzZ', passo=.0025, peso=.6)
    X = .58; lados = [T(sx * X, 0, 0) @ e_ for sx in (1, -1) for e_ in (np.eye(4), DG(1, 1, -1))]
    b.monta('mesa-mapa', ('m-tampo', *[T(0, yt, 0) @ DG(sx, 1, sz) for sx in (1, -1) for sz in (1, -1)]), ('m-beira', *[T(0, 0, 0, r) @ T(-.75 + .3 * i, yt - E_ / 2, .6) for r in (0, math.pi) for i in range(6)], *[T(0, 0, 0, s_ * q90) @ T(-.45 + .3 * i, yt - E_ / 2, .9) for s_ in (1, -1) for i in range(4)]), ('m-avesso', T(0, yt - E_, 0, 0, q90)),
            ('m-cavalo', *lados), ('m-poste', T(X, .058, 0), T(-X, .058, 0)), ('m-trave', T(X, yt - E_ - .029, 0), T(-X, yt - E_ - .029, 0)), ('m-sapata', T(X, .030, 0), T(-X, .030, 0)), ('m-longa', T(.275, .155, 0), ESP @ T(.275, .155, 0)), anc=dict(apoio1=(0, .838, 0, 1.62, 1.02), mapa=(0, .8385, 0)))
    b.perto['mesa-mapa'] = [((.6, .85, .45), 1.2, 25, 35), ((.58, .42, .30), 1.2, 68, 5), ((.5, .5, .6), 1.4, 10, 5)]


def _coruja():
    """An owl .215 tall standing at the origin, facing +Z: the great head with its two dials, the wings shut along the body, the feet on the ledge."""
    E = lambda c, r, k=0.0: u(f.Ellipsoid(v3(*c), r), k); Tb = lambda q, r, k=0.0, **o: u(f.Tubo(q, r, **o), k)
    P = [E((0, .078, .000), (.049, .066, .040)), E((0, .160, .004), (.0475, .043, .040), .018), E((0, .030, -.012), (.026, .036, .020), .02)]
    for s_ in (1, -1):
        P += [E((.041 * s_, .082, .000), (.016, .062, .034), .006), Tb([(.044 * s_, .060, -.004), (.034 * s_, .024, -.012), (.022 * s_, .004, -.016)], [.014, .010, .004], .006), E((.0205 * s_, .164, .030), (.0225, .0245, .012), .004), tira(f.Ellipsoid(v3(.0205 * s_, .164, .0455), (.0165, .0185, .0065)), .002), E((.0195 * s_, .165, .0385), (.0088, .0088, .0070), .0006)]
        P += [Tb([(.030 * s_, .192, .030), (.010 * s_, .180, .041), (.002 * s_, .168, .044)], [.0050, .0055, .0040], .003)] + [Tb([(.018 * s_, .024, .018), (.018 * s_, .008, .026)], [.011, .008], .006)] + [Tb([((.018 + dx) * s_, .009, .026), ((.018 + dx * 1.7) * s_, .004, .042)], [.0046, .0026], .002) for dx in (-.007, 0, .007)]
    P += [Tb([(0, .168, .042), (0, .156, .050), (0, .146, .046)], [.0052, .0052, .0014], .002)]; m = f.barro(P, .0013 * min(FINO, 1.5), it=2); V = m.V; x, y, z = V.T
    fi = (y + .012 * np.abs(x) / .05) / .0125; fr = np.floor(fi); la = np.arctan2(x, z + .05) * 9 + .5 * (fr % 2); e = (1 - fi % 1) - 1.6 * (la % 1 - .5) ** 2; k = f.passo(.128, .118, y) * f.passo(.020, .032, y) * f.passo(-.030, -.010, z); esc = np.where(e > 0, 1 - .8 * e, .25); asa = f.passo(.040, .044, np.abs(x)) * k
    r = np.hypot(np.abs(x) - .0205, y - .164); disco = np.sin(r * 1500) * f.passo(.0095, .011, r) * f.passo(.022, .018, r) * f.passo(.02, .03, z); m = m.desloca((esc - .5) * .0022 * k * (1 - asa) + np.sin(y * 420 + np.abs(x) * 160) * .0009 * asa + disco * .0005)
    olho = f.passo(.0092, .0086, np.linalg.norm(np.stack([np.abs(x) - .0195, y - .165, z - .0385], 1), axis=1)) * (z > .036); pup = f.passo(.0046, .0040, np.hypot(np.abs(x) - .0195, y - .165)) * (z > .040); bico = (np.abs(x) < .0056) & (z > .043) & (y < .172) & (y > .143); return m.marca(marfim=1 - np.maximum(olho, bico), ouro=np.maximum(olho * (1 - pup), bico * 1.0), escuro=pup)


def celula(b, n, L, R, fundo, quad, lados, dx=0.0, **k):
    """A pigeonhole: a board L × L with its hole (R: its half breadth), framed in bone, and the depth behind it. Its frame's front the origin's plane."""
    c = 4 if quad else 1
    def fora(a): m = np.maximum(np.abs(np.sin(a)), np.abs(np.cos(a))); return np.stack([np.sin(a) / m, np.cos(a) / m], -1) * L / 2
    def dentro(a):
        if not quad: return np.stack([np.sin(a), np.cos(a)], -1) * R
        return fora(a) * (2 * R / L)
    def malha(na, vs, zs, det):
        a = np.linspace(0, TAU, na + 1) + math.pi / 4; o, i = fora(a), dentro(a); P, U = [], []
        for v in vs: q = o + (i - o) * v; P.append(np.concatenate([q, 0 * q[:, :1]], 1)); U.append(q + L / 2)
        F1 = np.stack(P, 1); s = np.linspace(0, TAU, na + 1) * R * (1.27 if quad else 1); P2 = [np.concatenate([i, 0 * i[:, :1] - z], 1) for z in zs]; F2 = np.stack(P2, 1); U1 = np.stack(U, 1); U2 = np.stack([np.stack([s, 0 * s + L * 1.1 + z * .30], -1) for z in zs], 1); A = {}
        if det:
            r = np.maximum(np.abs(F1[..., 0]), np.abs(F1[..., 1])) if quad else np.hypot(F1[..., 0], F1[..., 1]); e = r - R; an = f.domo(.0052 - np.abs(e - .0075), .0052); bo = np.maximum(np.abs(F1[..., 0]), np.abs(F1[..., 1])); li = f.domo(.0018 - np.abs(L / 2 - bo - .0035), .0018); F1[..., 2] += an * .0055 + li * .0012 - .0025 * f.passo(.0016, 0, L / 2 - bo); ou = f.passo(.1, .4, li); mf = f.passo(.1, .3, an)
            if not quad: cr = np.hypot(np.abs(F1[..., 0]) - L / 2 + .017, np.abs(F1[..., 1]) - L / 2 + .017); bt = f.domo(.0065 - cr, .0065); F1[..., 2] += bt * .004; ou = np.maximum(ou, f.passo(.05, .3, bt))
            A = dict(ouro=ou, marfim=mf)
        g1 = f.grade(F1, uv=U1, A={k_: v.ravel() for k_, v in A.items()}); g2 = f.grade(F2, uv=U2, A={k_: np.zeros(F2.shape[0] * F2.shape[1]) for k_ in A}); o_ = f.junta(g1, g2); T_ = g1.tri(); nz = np.cross(g1.V[T_[:, 1]] - g1.V[T_[:, 0]], g1.V[T_[:, 2]] - g1.V[T_[:, 0]])[:, 2].sum()
        if nz < 0: o_.F = o_.F[:, ::-1]
        return f.limpa(o_) if not det else o_
    na = int((256 if not quad else 320) / min(FINO, 2)); al = malha(na, np.linspace(0, 1, 46), np.linspace(0, fundo, 26), True); lv = malha(lados, [0, 1], [0, fundo], False); mv = lambda m: m.t(dx, 0, 0); return b.poe(n, mv(al), mv(lv), gaiola=.009, **k)


def arquivo(b):
    """The archive: 1.6 × .45 × 2.1 — ten square holes below, twenty-eight round ones over them, the owl in its pediment."""
    Lr, Lq, zf = .20, .28, .190; y0, y1, y2, y3 = .130, .690, .780, 1.580
    celula(b, 'a-redonda', Lr, .074, .34, False, 16, id=4, peso=.95); celula(b, 'a-redonda2', Lr, .074, .34, False, 16, dx=.9, id=4, peso=.95); celula(b, 'a-quadra', Lq, .119, .34, True, 4, id=4, peso=.80)
    D = Des(.70, y2 - y1); D.cor(D.ret(0, .012, .70, .078), 'azul'); D.filete(-.1, .006, .8, .084, .005, .0022)
    for i in range(7): D.img(ONDA(), i * .1, .0125, .1, .058, .0040, 'marfim', vira=True)
    b.chapa('a-friso', .70, y2 - y1, D, id=3, peso=1.1)
    # the posts: a slender pilaster, its lily under the cornice
    D = Des(.070, y3 - y0, 900); h = D.h; D.filete(.012, .10, .058, h - .115, .0035, .0016); D.img(PALM(7), .008, h - .092, .054, .062, .0030, 'marfim'); [D.poe(D.ret(0, y, .07, y + .010), .004, 'ouro', .005) for y in (.072, h - .108, h - .022)]; D.img(PALM(7), .014, .108, .042, .050, .0022, 'marfim'); b.prancha('a-pilar', .070, h, .022, {'Z': D}, r=.002, id=1, faces='xXZ', passo=.0018, peso=.75)
    # the side: a cedar field in its ebony frame, an olive spray up the middle
    D = Des(.405, y3 - y0, 800); h = D.h; D.cor(np.clip(D.ret(0, 0, .405, h) - D.ret(.055, .075, .350, h - .075), 0, 1), 'escuro'); D.F.z -= .006 * D.F.secao(D.ret(.055, .075, .350, h - .075), 'chanfro', .010); D.filete(.055, .075, .350, h - .075, .005, .0016); D.filete(.085, .105, .320, h - .105, .0030, .0004, 'marfim')
    yy = np.linspace(.30, h - .32, 30); hx = [(.2025 + .010 * math.sin(y * 9), y) for y in yy]; D.poe(D.m(lambda c, p: c.drawPath(mo.fita(np.array(hx), .0050), p)), .0014, 'ouro', .002)
    for par, al, mt in ((0, .0022, 'marfim'), ): D.poe(D.m(lambda c, p: [c.drawPath(mo.via(mo.poe(_folha_oliva(.092), x, y, s_ * (.75 + .1 * (i % 3))), True), p) for i, (x, y) in enumerate(hx[1:-1:2]) for s_ in (1, -1)]), al, mt, .006, 'folha')
    roseta(D, .2025, .19, .052, 12, alto=.0018); roseta(D, .2025, h - .19, .052, 12, alto=.0018); b.chapa('a-lado', .405, h, D, id=1, peso=.62, passo=.0022)
    b.chapa('a-costas', 1.54, 1.70, None, id=3, peso=.12)
    a_, l_ = volta(1.54, .410, (('p', .018, 0), ('p', .018, .066), ('r', .010, .084, .3), ('p', .010, .086), ('p', .010, .128), ('p', .0, .131)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.0022 * FINO, passo_=.0036 * FINO, rel=lambda x, L, y, r: (.0016 * f.domo(.004 - np.abs(y - .100), .004), dict(ouro=f.passo(.1, .4, f.domo(.004 - np.abs(y - .100), .004))))); b.poe('a-soco', a_, l_, id=3, gaiola=.007, peso=.55)
    n = lambda L: max(1, round(L / .052))
    def rc(x, L, y, r):
        k = (y > .052) & (y < .094); H = le_img(OVO(), (x / L + .5) * n(L) * .8, np.clip((y - .052) / .042, 0, 1), .8, 1.0) * k; fi = f.domo(.0032 - np.abs(y - .046), .0032) + f.domo(.0035 - np.abs(y - .128), .0035); return H * .0060 + fi * .0018, dict(marfim=f.passo(.08, .25, H), ouro=f.passo(.1, .4, fi))
    a_, l_ = volta(1.54, .405, (('p', .002, 0), ('p', .002, .050), ('r', .020, .094, .22), ('p', .026, .096), ('p', .026, .132), ('p', .016, .140)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.0015, passo_=.0016, rel=rc); b.poe('a-cornija', a_, l_, id=3, gaiola=.009, peso=.80)
    # the pediment: its field (a half), the raking boards, the owl, the three palmettes
    Hp, Wp = .275, .77; ALT = lambda x: Hp * (1 - x / Wp) + .010
    D = Des(Wp, Hp + .01, 1000); D.cor(D.ret(0, 0, Wp, Hp + .01), 'azul'); hx = mo.bez((.050, .016), (.16, .060), (.30, .030), (.53, .052), 26); D.poe(D.m(lambda c, p: c.drawPath(mo.fita(np.array(hx), np.linspace(.0075, .003, len(hx))), p)), .003, 'ouro', .003)
    fo_ = [(hx[i], s_, k_) for i, s_, k_ in [(j, s_, 1 - .5 * j / 26) for j in range(3, 26, 3) for s_ in (1, -1)]]; D.poe(D.m(lambda c, p: [c.drawPath(mo.via(mo.poe(_folha_oliva(.082 * (.55 + .45 * k_)), x, y, -q90 * .95 + s_ * .72), True), p) for (x, y), s_, k_ in fo_]), .0042, 'marfim', .007, 'folha')
    def tri(nx, ny, det): X, S = np.meshgrid(np.linspace(0, Wp, nx), np.linspace(0, 1, ny), indexing='ij'); Y = S * ALT(X); d, M = D.le(X - Wp / 2, Y - (Hp + .01) / 2) if det else (0 * X, {}); return f.grade(np.stack([X, Y, d], -1), uv=np.stack([X, Y], -1), A={k: v.ravel() for k, v in M.items()})
    b.poe('a-timpano', tri(int(Wp / .0016 / FINO), int(Hp / .0016 / FINO), True), tri(2, 2, False), id=3, gaiola=.008); an = math.atan2(Hp, Wp); Lb = math.hypot(Hp, Wp) + .035
    D = Des(Lb, .046); D.filete(-.1, .0365, Lb + .1, .0425, .006, .0026)
    for i in range(int(Lb / .034)): D.poe(D.ret(.006 + i * .034, .006, .026 + i * .034, .027), .0040, 'marfim', .003, 'chanfro')
    b.prancha('a-empena', Lb, .046, .420, {'Z': D}, r=.003, id=3, faces='xXyYZ', passo=.0022, peso=.80); co = _coruja(); b.poe('a-coruja', co, f.leve_de(co, 620, .0026, peso=lambda V: np.where((V[:, 1] > .13) & (V[:, 2] > .01), .45, 1)), id=6, gaiola=.007, peso=1.7)
    PB = le_img(PALM(9), *np.meshgrid(np.linspace(0, 1, 300), np.linspace(1, 0, 270)), 1.0, 1.0, False) * .006; al, lv = f.recorte(PB, f.distancia(cheia(PB, 12), .12), .12, .108, .008, quinas=56, miolo=7, passo_=.0013 * FINO); b.poe('a-palma', al.marca(ouro=1), f.fecha_normais(lv, 60), id=5, gaiola=.007, peso=.9)
    yp = y3 + .140; ti = zf - .036; em = T(Wp / 2 + .008, yp + Hp / 2 + .020, -.004, 0, 0, -an); red = [(x, r) for r in range(4) for x in range(7)]; qx = [(x, r) for r in range(2) for x in range(5)]
    pos = lambda i, r: (-.6 + .2 * i, y2 + .1 + .2 * r); sel = lambda k: [T(*pos(i, r), zf) @ DG(-1 if (i + r) % 3 == 0 else 1, -1 if (i * 2 + r) % 4 > 1 else 1, 1) @ T(-.9 * k, 0, 0) for i, r in red if (i * 3 + r * 5) % 2 == k]
    anc = {}; z_ = zf - .17
    for i, r in qx: anc['nicho%d' % (len(anc) + 1)] = (round(-.56 + .28 * i, 3), y0 + .14 + .28 * r, z_, .236, .236, .33)
    for i, r in red: x, y = pos(i, r); anc['nicho%d' % (len(anc) + 1)] = (round(x, 3), round(y, 3), z_, .105, .105, .33)
    b.monta('estante-arquivo', ('a-redonda', *sel(0)), ('a-redonda2', *sel(1)), ('a-quadra', *[T(-.56 + .28 * i, y0 + .14 + .28 * r, zf) @ DG(-1 if (i + r) % 2 else 1, -1 if i % 3 == 1 else 1, 1) for i, r in qx]), ('a-friso', T(.35, (y1 + y2) / 2, zf), ESP @ T(.35, (y1 + y2) / 2, zf)), ('a-pilar', T(.735, y0 + D_h(b, 'a-pilar') / 2, zf + .004), T(-.735, y0 + D_h(b, 'a-pilar') / 2, zf + .004)),
            ('a-lado', T(.770, y0 + D_h(b, 'a-lado') / 2, -.0125, q90), ESP @ T(.770, y0 + D_h(b, 'a-lado') / 2, -.0125, q90)), ('a-costas', T(0, .85, -.215, math.pi), T(0, .85, zf - .338)), ('a-soco', T(0, 0, -.010)), ('a-cornija', T(0, y3, -.010)), ('a-timpano', T(0, yp, ti), ESP @ T(0, yp, ti), T(0, yp, -.200, math.pi), ESP @ T(0, yp, -.200, math.pi)), ('a-empena', em, ESP @ em), ('a-coruja', T(0, yp + .002, ti + .016) @ mat(s=.96)), ('a-palma', T(0, 2.022, .195) @ DG(.74, .74, 1), T(.745, yp + .030, .195) @ DG(.70, .70, 1), T(-.745, yp + .030, .195) @ DG(.70, .70, 1)), anc=anc)
    b.perto['estante-arquivo'] = [((0, 1.82, .15), 1.2, 12, 0), ((.35, 1.15, .19), 1.2, 20, 5), ((-.4, .55, .19), 1.2, -25, 8), ((.77, 1.0, 0), 1.9, 75, 5)]


def D_h(b, n): V = b[n].leve.V; return float(np.ptp(V[:, 1]))
def _folha_oliva(L): s = np.linspace(0, 1, 16); w = L * .145 * np.sin(np.pi * s ** .85) ** .9; return np.concatenate([np.stack([w, s * L], 1), np.stack([-w, s * L], 1)[::-1]])


def _lado(nz, ny, ya):
    """The side of the slanting desk, toward +X: as high as the board over it."""
    zz = np.concatenate([np.linspace(.280, -.0979, nz), np.linspace(-.0981, -.280, max(2, nz // 3))]); Z, K = np.meshgrid(zz, np.linspace(0, 1, ny), indexing='ij'); Y = .555 + (np.where(Z < -.098, .713, ya(Z)) - .555) * K; return np.stack([0 * Z, Y, Z], -1)


def escriba(b):
    """The scribe's desk: 1.0 × .6 × .75: the board that leans to him (+Z), the flat shelf behind it with its two sunk rings for ink and water."""
    P = (('p', .017, 0), ('r', .017, .026, .40), ('p', .015, .028), ('p', .022, .030), ('r', .022, .040, .5), ('p', .017, .042), ('c', .029, .205, .035), ('p', .029, .208), ('r', .027, .220, .5), ('p', .016, .222), ('p', .018, .300), ('p', .024, .303), ('r', .024, .315, .5), ('p', .018, .317), ('c', .032, .520, .025), ('p', .030, .560))
    def rp(U, V, an, y):
        ou = aneis(y, (.030, .040), (.208, .220), (.303, .315)); mf = aneis(y, (.223, .300)); d = mf * .0012 * np.abs(np.sin(an * 6)); w_ = np.clip((y - .060) / .140, 0, 1); q = np.abs((an * 7 / TAU) % 1 - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((w_ - .4) / .6, 0, 1) ** 2, 0, 1)); H = f.domo(np.maximum(la * .94 - q, 0), .4) * ((y > .060) & (y < .200)); return d + H * .0030, dict(ouro=ou, marfim=mf)
    b.torno('e-perna', P, rp, 9, id=1, res=220, peso=.85); q = math.atan2(.083, .380)
    D = Des(.96, .066); D.cor(D.ret(.012, .012, .948, .054), 'azul'); D.filete(0, .006, .96, .060, .0045, .0018)
    for i in range(6): D.img(ANT(), .012 + i * .156, .012, .156, .042, .0024, 'marfim')
    b.prancha('e-saia', .956, .066, .560, {'Z': D, 'z': D}, r=.002, id=3, faces='yzZ', passo=.0016, peso=.85)
    D = Des(.96, .390, 900); D.cor(np.clip(D.ret(0, 0, .96, .39) - D.ret(.036, .036, .924, .354), 0, 1), 'escuro'); D.filete(.034, .034, .926, .356, .0040, .0008); D.filete(.060, .060, .900, .330, .0028, .0004, 'marfim'); D.img(PALM(), .068, .068, .070, .070, .0008, 'marfim'); D.img(PALM(), .822, .068, .070, .070, .0008, 'marfim')
    b.prancha('e-tabua', .96, .390, .024, {'Z': D}, r=.003, id=4, faces='xXyYZ', passo=.0020, peso=.80)
    ya = lambda z: .632 + (.272 - z) * math.tan(q) - .020; cu = lambda nz, ny: (lambda G: f.grade(G, uv=np.stack([-G[..., 2], G[..., 1]], -1)))(_lado(nz, ny, ya)); b.poe('e-face', cu(60, 20), cu(2, 2), id=8, gaiola=.006, peso=.5)
    D = Des(.96, .190, 1000); D.filete(.010, .010, .950, .180, .0035, .0006, 'marfim'); [(D.poe(D.m(lambda c, p: mo.disco(c, p, x, .095, .034)), -.007, 'escuro', .004, 'chanfro'), D.poe(D.m(lambda c, p: c.drawCircle(x, .095, .0385, _traco(.007))), .0035, 'ouro', .0035)) for x in (.76, .86)]; D.poe(D.ret(.10, .080, .60, .110), -.008, 'escuro', .010); D.filete(.094, .074, .606, .116, .004, .0014)
    b.prancha('e-prateleira', .96, .190, .090, {'Z': D}, r=.003, id=4, faces='xXyYZ', passo=.0020, peso=.85); D = Des(.96, .034); D.filete(0, .026, .96, .031, .005, .0014); [D.poe(D.m(lambda c, p: mo.oval(c, p, .02 + i * .0307, .013, .009, .0105)), .0030, 'marfim', .009) for i in range(31)]
    b.prancha('e-galeria', .96, .034, .016, {'Z': D, 'z': D}, r=.002, id=3, faces='xXYzZ', passo=.0014, peso=.75); b.prancha('e-beira', .96, .024, .016, None, r=.004, id=3, faces='xXYzZ', passo=.004, peso=.5, ch=.004); b.prancha('e-longa', .86, .026, .026, None, r=.004, id=3, faces='yYzZ', passo=.004, peso=.5)
    zc = .092; yb = lambda z: .632 + (.272 - z) * math.tan(q)
    b.monta('mesa-escriba', ('e-perna', *[T(sx * .445, 0, sz * .245) for sx in (1, -1) for sz in (1, -1)]), ('e-saia', T(0, .590, 0)), ('e-tabua', T(0, yb(zc), zc, 0, -q90 + q) @ T(0, 0, -.010) @ DG(.997, 1, 1)), ('e-face', T(.4795), ESP @ T(.4795)), ('e-prateleira', T(0, .670, -.190, 0, -q90) @ DG(.997, 1, 1)), ('e-galeria', T(0, .732, -.272)), ('e-beira', T(0, .640, .274, 0, q)), ('e-longa', T(0, .260, 0)),
            anc=dict(apoio1=(-.10, .715, -.180, .60, .10), tinteiro1=(.28, .708, -.190), tinteiro2=(.38, .708, -.190), tabua=(0, round(yb(zc) + .003, 4), zc, .84, .33)))
    b.montas['mesa-escriba'].append(outra(b['e-longa'], *[T(sx * .445, .260, 0, q90) @ DG(.54, 1, 1) for sx in (1, -1)])); b.perto['mesa-escriba'] = [((.2, .70, 0), 1.0, 15, 40), ((.44, .35, .24), 1.0, 35, 8)]


# ------------------------------ the treasury ------------------------------
def disco(b, n, R, D, bojo, lados=24, k=2, **o):
    """A round boss toward +Z: its middle bojo metres out, its drawing D read flat."""
    def gr(nr, na, det):
        r, a = np.meshgrid(np.linspace(0, R, nr), np.linspace(0, TAU, na + 1), indexing='ij'); X, Y = r * np.sin(a), r * np.cos(a); d, M = D.le(X, Y) if det else (0 * X, {}); return f.grade(np.stack([X, Y, bojo * np.sqrt(np.clip(1 - (r / R) ** 2 * .98, 0, 1)) + d], -1), vira=True, uv=np.stack([X, Y], -1), A={q: v.ravel() for q, v in M.items()})
    o.setdefault('gaiola', .006); return b.poe(n, gr(int(R / .0011 / FINO), int(R * 6 / .0011 / FINO), True), gr(k + 1, lados, False), **o)


def _garra(b):
    """The coffer's foot: a lion's paw of bronze, .085 high."""
    m = f.barro([u(f.Movido(pata(), mat(s=.88)), 0), u(f.Tubo([(0, .062, -.004), (0, .080, -.006)], [.033, .042]), .02)], .0020 * min(FINO, 1.5), it=2); b.poe('garra', m, f.leve_de(m, 150, .004), id=10, gaiola=.008, peso=.8)


def cofre(b):
    """The coffer: .7 × .6 × .7 — oak under bronze straps, the lock a round shield with a star of rays, a barrel lid."""
    W, D_, y0, y1 = .640, .520, .080, .470; _garra(b)
    def corpo(w, lado):
        D = Des(w, y1 - y0); h = D.h; n = 5
        for i in range(1, n): D.F.z -= .0022 * np.exp(-((_y(D) - h * i / n) / .0016) ** 2)
        xs = (.075, w - .075) if lado else (.060, .215, w - .215, w - .060)
        for x in xs: q = D.ret(x - .022, 0, x + .022, h); D.F.z = np.where(q > .5, 0, D.F.z); D.poe(q, .0052, 'bronze', .003, 'chanfro')
        for y in (.0, h - .050): q = D.ret(-.1, y, w + .1, y + .050); D.F.z = np.where(q > .5, .0052, D.F.z); D.poe(q, .0030, 'bronze', .003, 'chanfro')
        D.discos([(x, y) for x in xs for y in np.linspace(.025, h - .025, 6)], .0095, .0085, 'bronze'); q = [(x, y) for x in np.arange(.03, w, .0385) for y in (h - .025,) if min(abs(x - k) for k in xs) > .02]; D.discos(q, .0052, .0040, 'ouro')
        return D
    b.prancha('c-corpo', W, y1 - y0, D_, {'Z': corpo(W, 0), 'X': corpo(D_, 1), 'x': corpo(D_, 1), 'z': corpo(W, 0)}, r=.004, id=9, faces='xXzZ', passo=.0021, peso=.95)
    fo = Des(W, D_, 500); b.prancha('c-fundo', W, .012, D_, None, id=9, faces='y', passo=.006, peso=.1)
    # the lid: an arc from behind to before, its straps going on from the body's
    LW, LD, Hl = .680, .560, .205; na = lambda n: np.linspace(0, math.pi, n + 1); D = Des(LW, 1.0, 700); xs = (.080, .235, LW - .235, LW - .080)
    for i in range(1, 9): D.F.z -= .0022 * np.exp(-((_y(D) - i / 9) / .0026) ** 2)
    for x in xs: q = D.ret(x - .022, 0, x + .022, 1); D.F.z = np.where(q > .5, 0, D.F.z); D.poe(q, .0052, 'bronze', .003, 'chanfro')
    for x in (.0, LW - .034): q = D.ret(x, 0, x + .034, 1); D.F.z = np.where(q > .5, 0, D.F.z); D.poe(q, .0070, 'bronze', .003, 'chanfro')
    for y in (0, .955): q = D.ret(-.1, y, LW + .1, y + .045); D.F.z = np.where(q > .5, .0052, D.F.z); D.poe(q, .0025, 'bronze', .003, 'chanfro')
    D.discos([(x, y) for x in xs for y in np.linspace(.0225, .9775, 10)], .0095, .0085, 'bronze')
    def tampa(nx, nt, det):
        X, A_ = np.meshgrid(np.linspace(-LW / 2, LW / 2, nx + 1), na(nt), indexing='ij'); e = .80; c, s = -np.cos(A_), np.sin(A_); Z = np.sign(c) * np.abs(c) ** e * LD / 2; Y = s ** e * Hl; d, M = D.le(X, A_ / math.pi - .5) if det else (0 * X, {}); return f.grade(np.stack([X, Y + d * s, Z + d * c], -1), vira=True, uv=np.stack([X, A_ / math.pi * .72], -1), A={k: v.ravel() for k, v in M.items()})
    b.poe('c-tampa', tampa(int(LW / .0022 / FINO), int(330 / FINO), True), tampa(1, 12, False), id=9, gaiola=.012, peso=.95)
    def topo(det, n):
        a = na(n); e = .80; c, s = -np.cos(a), np.sin(a); P = np.stack([np.sign(c) * np.abs(c) ** e * LD / 2, s ** e * Hl], 1); t_ = np.linspace(0, 1, 60 if det else 2); G = np.stack([np.concatenate([P * [1, k], ], 0) for k in t_], 1); d = .0045 * f.passo(.10, .06, np.abs(t_ - .86))[None] * np.ones((len(a), 1)) if det else np.zeros(G.shape[:2]); return f.grade(np.concatenate([G, d[..., None]], -1), uv=G, A=dict(bronze=(np.broadcast_to(np.abs(t_ - .86) < .1, G.shape[:2]).astype(float).ravel())) if det else None)
    b.poe('c-topo', topo(True, 160), topo(False, 12), id=9, gaiola=.008, peso=.7)
    D = Des(.62, .040); D.filete(-.1, .010, .8, .030, .0045, .002); b.prancha('c-beira', .672, .026, .552, None, r=.003, id=3, faces='xXyzZ', passo=.004, peso=.5)
    # the shield: three rings, sixteen rays, a boss; behind it the tongue that comes down from the lid
    D = Des(.17, .17, 1600); [D.poe(D.m(lambda c, p: c.drawCircle(.085, .085, r, _traco(w))), al, mt, w / 2) for r, w, al, mt in ((.079, .010, .0050, 'ouro'), (.064, .003, .0018, 'ouro'), (.028, .004, .0022, 'ouro'))]; D.poe(D.m(lambda c, p: mo.sol(c, p, .085, .085, .058, 16, 0, 0, .5, .8)), .0034, 'ouro', .003); D.discos([(.085, .085)], .016, .012, 'ouro'); D.discos([(.085 + .0715 * math.sin(i * TAU / 24), .085 + .0715 * math.cos(i * TAU / 24)) for i in range(24)], .0032, .0028, 'bronze'); D.M['bronze'] = np.maximum(D.M.get('bronze', 0), 1 - D.M['ouro'])
    disco(b, 'c-escudo', .084, D, .020, 26, 2, id=10, peso=1.5); D = Des(.06, .16); D.filete(0, 0, .06, .16, .005, .002); D.discos([(.03, .02), (.03, .14)], .008, .006, 'ouro'); b.prancha('c-lingua', .06, .16, .014, {'Z': D}, r=.002, id=10, faces='xXyZ', passo=.0014, peso=.9)
    ci = lambda n_, R: np.stack([R * np.sin(np.arange(n_) * TAU / n_), R * np.cos(np.arange(n_) * TAU / n_), 0 * np.arange(n_)], 1); b.poe('c-argola', f.varre(f.redonda(16, .0075), ci(120, .048), fecha=True).marca(bronze=1), f.varre(f.redonda(6, .0078), ci(16, .048), fecha=True), id=10, gaiola=.005, peso=.9)
    D = Des(.05, .05); D.cor(D.ret(0, 0, .05, .05), 'bronze'); roseta(D, .025, .025, .023, 8, 'ouro', alto=.003); disco(b, 'c-roseta', .024, D, .012, 12, 1, id=10, peso=1.0)
    yc = (y0 + y1) / 2
    b.monta('cofre', ('garra', *[T(sx * .275, 0, sz * .215 + .0, 0 if sz > 0 else math.pi) for sx in (1, -1) for sz in (1, -1)]), ('c-corpo', T(0, yc, 0)), ('c-fundo', T(0, y0 + .006, 0)), ('c-beira', T(0, y1 + .012, 0)), ('c-tampa', T(0, y1 + .022, 0)), ('c-topo', T(LW / 2, y1 + .022, 0, -q90) @ DG(1, 1, -1), T(-LW / 2, y1 + .022, 0, -q90)), ('c-lingua', T(0, .478, D_ / 2 + .018)), ('c-escudo', T(0, .385, D_ / 2 + .012)), ('c-roseta', T(W / 2, .345, 0, q90), T(-W / 2, .345, 0, -q90)), ('c-argola', T(W / 2 + .014, .297, 0, q90, .14), T(-W / 2 - .014, .297, 0, -q90, .14)), anc=dict(apoio1=(0, .697, 0, .30, .12)))
    b.perto['cofre'] = [((0, .42, .28), .75, 12, 12), ((.3, .3, .2), .9, 60, 12), ((0, .6, 0), .9, 160, 40)]


def tesouro(b):
    """The treasure's shelves: 1.6 × .5 × 1.9 — a black frame, three deep shelves, and the lattice of bronze: at each side one leaf over its bay, the other folded back upon it."""
    y0, y1, z0, z1 = .110, 1.700, -.235, .130; n = lambda L: max(1, round(L / .052))
    def rs(x, L, y, r): fi = f.domo(.0045 - np.abs(y - .080), .0045); return fi * .0024, dict(ouro=f.passo(.1, .4, fi))
    a_, l_ = volta(1.52, .390, (('p', .036, 0), ('p', .036, .052), ('r', .030, .074, .4), ('p', .024, .076), ('p', .024, .110), ('p', .0, .112)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.0022 * FINO, passo_=.0034 * FINO, rel=rs); b.poe('t-soco', a_, l_, id=3, gaiola=.007, peso=.6)
    def rc(x, L, y, r):
        k = (y > .060) & (y < .104); H = le_img(OVO(), (x / L + .5) * n(L) * .8, np.clip((y - .060) / .044, 0, 1), .8, 1.0) * k; fi = f.domo(.0035 - np.abs(y - .052), .0035) + f.domo(.0035 - np.abs(y - .150), .0035); return H * .0060 + fi * .0018, dict(marfim=f.passo(.08, .25, H), ouro=f.passo(.1, .4, fi))
    a_, l_ = volta(1.52, .390, (('p', .002, 0), ('p', .002, .056), ('r', .022, .104, .22), ('p', .034, .106), ('p', .034, .156), ('p', .0, .160)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.0015, passo_=.0016, rel=rc); b.poe('t-cornija', a_, l_, id=3, gaiola=.009, peso=.85)
    h = y1 - y0; D = Des(z1 - z0, h, 800); D.F.z -= .006 * D.F.secao(D.ret(.05, .07, D.w - .05, h - .07), 'chanfro', .010); D.filete(.05, .07, D.w - .05, h - .07, .005, .0016)
    for y in (.30, .795, 1.29): roseta(D, D.w / 2, y, .075, 14, alto=.0022); D.poe(D.m(lambda c, p: c.drawCircle(D.w / 2, y, .092, _traco(.004))), .0014, 'ouro', .002)
    b.prancha('t-lado', .040, h, z1 - z0, {'X': D}, r=.003, id=1, faces='xXZ', passo=.0024, peso=.55); b.chapa('t-costas', 1.48, h, None, id=4, peso=.30); b.chapa('t-tras', 1.52, h, None, id=3, peso=.12)
    D = Des(1.48, .034); D.filete(-.1, 0, 1.6, .034, .005, .0014)
    for i in range(37): D.img(CONTA(), i * .04, .008, .04, .018, .0034, 'marfim', corte=.05)
    b.prancha('t-prateleira', 1.48, .034, .350, {'Z': D}, r=.002, id=4, faces='yYZ', passo=.0020, peso=.75)
    b.prancha('t-teto', 1.580, .012, .452, None, r=.002, id=3, faces='Y', passo=.004, peso=.25)
    # a leaf of the lattice: its frame, its bars both ways, a gilt nail where they cross
    Lw, Lh, m = .372, h - .012, .024; B, R_, Q = [], [], []; c45 = math.sqrt(.5); passo = (Lw - m) / 2; nn = int(round((Lh - m) / passo)); py = (Lh - m) / nn; w_, h_ = Lw - m, Lh - m
    ang = math.atan2(py, passo); u_ = v3(math.cos(ang), math.sin(ang), 0)
    def barra(L, l, e, lv): return f.caixa(L, l, e, 0, faces='yYzZ') if lv else f.varre([(np.sign(math.cos(a)) * abs(math.cos(a)) ** .7 * l / 2, np.sign(math.sin(a)) * abs(math.sin(a)) ** .7 * e / 2) for a in np.arange(20) * TAU / 20], np.stack([np.linspace(-L / 2, L / 2, int(L / .006)), 0 * np.arange(int(L / .006)), 0 * np.arange(int(L / .006))], 1), up=(0, 1, 0))
    al, lv = [], []; u0 = 0
    def por(M, L, l, e): al.append(barra(L, l, e, False).move(M)); q = barra(L, l, e, True); q.uv = q.uv + [0, por.v]; por.v += l + .03; lv.append(q.move(M))
    por.v = 0
    pts = set()
    for s_ in (1, -1):
        for k in range(-2, nn):   # (each bar from edge to edge of the field: in units of half a leaf across, one step up)
            a, c = max(0, -k), min(2, nn - k)
            if c - a < 1: continue
            P0, P1 = v3(-w_ / 2 + a * passo, -h_ / 2 + (k + a) * py, 0), v3(-w_ / 2 + c * passo, -h_ / 2 + (k + c) * py, 0); P0[0] *= s_; P1[0] *= s_; L_ = float(np.linalg.norm(P1 - P0)); por(T(*((P0 + P1) / 2 + v3(0, 0, .003 * s_)), 0, 0, math.atan2(P1[1] - P0[1], P1[0] - P0[0])), L_, .0085, .0060)
            for j in range(a, c + 1): pts.add((round(s_ * (-w_ / 2 + j * passo), 4), round(-h_ / 2 + (k + j) * py, 4)))
    for sx in (1, -1): por(T(sx * w_ / 2, 0, 0, 0, 0, q90), Lh, m, .016); por(T(0, sx * h_ / 2, 0), w_ - m, m, .016)
    nos = [(x, y) for x, y in pts if abs(x) < w_ / 2 - .01 and abs(y) < h_ / 2 - .01]; V, C = f.perfil(('p', .017, 0), ('r', .010, .0065, .3), ('r', .0005, .0125, .4), h=.0010); bt = f.torno(V, 40).marca(ouro=1).r(rot_x(q90)).t(0, 0, .004); bl = f.torno_leve(np.array([[.0165, 0.], [.0005, .0125]]), 6).r(rot_x(q90)).t(0, 0, .004); al += [bt.t(x, y, 0) for x, y in nos]
    for i, (x, y) in enumerate(nos): q = bl.t(x, y, 0); q.uv = q.uv + [2.0 + .05 * (i % 6), .05 * (i // 6)]; lv.append(q)
    for k in al: k.marca(bronze=1 if 'ouro' not in k.A else 0)
    b.poe('t-grade', f.junta(al), f.junta(lv), id=10, gaiola=.006, peso=.75, angulo=80)
    ys = [y0 + .017, .620, 1.120]; zp = (z0 + z1) / 2 + .004; yg = (y0 + y1) / 2; an = {}
    for i, y in enumerate(ys):
        for j, x in enumerate((0, -.555, .555)): an['apoio%d' % (3 * i + j + 1)] = (x, round(y + .017, 4), round(zp, 3), .70 if not j else .33, .30)
    alt = [ys[1] - ys[0] - .034, ys[2] - ys[1] - .034, y1 - ys[2] - .034]
    FR = T(0, 0, .045); b.monta('estante-tesouro', *[(k_, *[FR @ M for M in vs]) for k_, *vs in (('t-soco', T(0, 0, (z0 + z1) / 2)), ('t-cornija', T(0, y1, (z0 + z1) / 2)), ('t-teto', T(0, y1 + .152, (z0 + z1) / 2)), ('t-lado', T(.740, yg, (z0 + z1) / 2), ESP @ T(.740, yg, (z0 + z1) / 2)), ('t-costas', T(0, yg, z0 + .012)), ('t-tras', T(0, .926, z0 + .002, math.pi) @ DG(1, 1.852 / (y1 - y0), 1)), ('t-prateleira', *[T(0, y, zp) for y in ys], T(0, y1 - .010, zp)), ('t-grade', *[M for s_ in (np.eye(4), ESP) for M in (s_ @ T(.572, yg, z1 + .018), s_ @ T(.392, yg, z1 + .034, .13) @ T(Lw / 2, 0, 0))]))], anc={k_: (x, y, round(z + .045, 3), w, d_) for k_, (x, y, z, w, d_) in an.items()})
    b.perto['estante-tesouro'] = [((.55, 1.3, .15), 1.0, 20, 5), ((-.4, 1.65, .15), 1.1, -25, 12), ((.75, .9, 0), 1.6, 75, 5)]


# ------------------------------ the chamber ------------------------------
def cisne():
    """A swan on the water, .9 m long, turned to the right: the neck an S, the wings lifted like a sail."""
    B = fg.Barro(); B.elip((-.06, .13, 0), (.300, .125, .090), .05, .05, 'corpo'); B.elip((.14, .150, .008), (.130, .120, .085), .5, .05, 'corpo'); B.fio([(-.30, .150, 0), (-.40, .205, 0), (-.47, .270, 0)], [.060, .032, .006], .05, 'corpo', .5)
    P = mo.curva([(.190, .180), (.275, .265), (.262, .375), (.185, .465), (.178, .560), (.238, .632), (.305, .640)], 7); B.fio([(x, y, .010) for x, y in P], [.072, .050, .036, .031, .029, .030, .034], .018, 'corpo')
    B.elip((.318, .630, .012), (.054, .037, .034), -.32, .020, 'corpo'); B.cap((.352, .616, .014), (.430, .578, .014), .0200, .0085, .006, 'bico', .8); B.elip((.366, .616, .030), (.013, .011, .010), 0, .003, 'olho'); B.elip((.330, .640, .042), (.0085, .0085, .006), 0, .001, 'olho')
    for j, (n, L0, L1, r, z, tg) in enumerate(((9, .27, .41, .0330, .030, 'pena'), (7, .20, .29, .0300, .058, 'corpo'), (5, .13, .18, .0270, .082, 'corpo'))):   # (three ranks of feathers, fanned up and back from the shoulder)
        for i in range(n):
            k = i / (n - 1); a = 1.50 + 1.22 * k; L = L0 + (L1 - L0) * math.sin(math.pi * (.30 + .55 * k)); x0, y0 = .115 - .15 * k, .175 - .02 * k; x1, y1 = x0 + L * math.cos(a), y0 + L * math.sin(a); xm, ym = (x0 + x1) / 2 + .03 * L * math.sin(a), (y0 + y1) / 2 + .02; xq, yq = x0 + (x1 - x0) * .80 + .012 * math.sin(a), y0 + (y1 - y0) * .80 + .008; B.fio([(x0, y0, z * .8), (xm, ym, z + .010 - .004 * i / n), (xq, yq, z), (x1, y1, z - .008)], [r * .8, r * 1.22, r * 1.12, r * .24], .0030, tg, .30)
    return B


def almofada(b, n, w, d, alt, seed, faixas):
    """A pillow of wool pressed where the head lies: rings from its seam to its middle, above and below."""
    rng = np.random.default_rng(seed); fa, fb = rng.uniform(0, TAU, 6), rng.uniform(.6, 1.4, 6); e = 5.0
    def sup(na, qs, det, cima):
        an = np.linspace(0, TAU, na + 1); q, A_ = np.meshgrid(qs, an, indexing='ij'); cs, sn = np.cos(A_), np.sin(A_); X, Z = np.sign(cs) * np.abs(cs) ** .55, np.sign(sn) * np.abs(sn) ** .55; r = (np.abs(X) ** e + np.abs(Z) ** e) ** (-1 / e); canto = (np.abs(X * r) * np.abs(Z * r)) ** 3; bo = 1 - .055 * (1 - canto); X, Z = X * r * q * bo * w / 2, Z * r * q * bo * d / 2
        h = np.clip(1 - q ** 3.2, 0, 1) ** .60; Y = h * alt * (.70 if cima else -.30)
        if cima: Y -= .20 * alt * np.exp(-((X - .02) / (.22 * w)) ** 2 - (Z / (.28 * d)) ** 2)
        if det:
            ru = sum(np.maximum(0, np.cos(A_ * k_ + fa[i])) ** 6 * fb[i] for i, k_ in enumerate((7, 11, 13, 17))) * np.exp(-((q - .74) / .20) ** 2); Y = Y + (.0036 if cima else -.0020) * (ru - .8 * np.exp(-((q - .74) / .20) ** 2))
        s = 1 if cima else -1; g_ = f.grade(np.stack([X, Y, Z], -1), vira=cima, uv=np.stack([X + (0 if cima else w + .02), -Z], -1))
        if det: co = (q > .985); g_.marca(ouro=0, rubro=0, azul=np.maximum.reduce([f.passo(l_ + .0012, l_ - .0012, np.abs(np.abs(X) - k_)) for k_, l_ in faixas]).ravel() * float(cima), marfim=1)
        return g_
    n1 = int(520 / FINO); al = f.junta(sup(n1, np.linspace(0, 1, int(190 / FINO)), True, True), sup(n1, np.linspace(0, 1, 40), True, False)); co = lambda na, m_: f.varre(f.redonda(m_, .0065), np.stack([np.interp(np.arange(na) / na, np.linspace(0, 1, n1 + 1), al.V[(int(190 / FINO) - 1) * (n1 + 1):int(190 / FINO) * (n1 + 1), i]) for i in range(3)], 1), fecha=True)
    k = co(600, 10); u_ = k.uv[:, 0]; k = k.desloca(.0010 * np.sin(u_ * 700 + np.arctan2(k.V[:, 1], .001))).marca(rubro=1, marfim=0, azul=0, ouro=0); b.poe(n, al, f.junta(sup(22, np.array([0, .45, .72, .90, 1.0]), False, True), sup(22, np.array([0, 1.0]), False, False)), id=7, gaiola=.012, peso=.62); b.poe(n + '-corda', k, co(36, 4), id=7, gaiola=.005, peso=.9)


def cama(b):
    """The bed of the two swans: 1.4 × 1.95, the mattress at .50; the posts at the head 1.55, at the foot .82; the headboard finished behind."""
    X, ZC, ZP = .652, -.925, .925; W = 1.232
    # the posts
    base = (('p', .030, 0), ('r', .034, .040, .4), ('p', .024, .044), ('p', .038, .047), ('r', .038, .063, .5), ('p', .026, .066), ('c', .044, .225, .035), ('p', .044, .229), ('p', .046, .232), ('p', .046, .420), ('p', .044, .423))
    def alto_(H): return (('p', .030, .430), ('p', .040, .434), ('r', .040, .452, .5), ('p', .026, .456), ('s', .036, .600, .12), ('p', .040, .603), ('r', .040, .619, .5), ('p', .028, .623), ('c', .021, H - .150, .012), ('p', .034, H - .147), ('r', .034, H - .133, .5), ('p', .018, H - .130), ('c', .036, H - .085, .25), ('r', .022, H - .040, .30), ('p', .012, H - .036), ('r', .001, H, .32))
    def rp(H):
        def r_(U, V, an, y):
            ou = aneis(y, (.047, .063), (.434, .452), (.603, .619), (H - .147, H - .133)); fl = ((y > .63) & (y < H - .16)) * -.0022 * np.abs(np.sin(an * 7)) ** .6 * (1 if H > 1 else 0)
            w_ = np.clip((y - .075) / .140, 0, 1); q = np.abs((an * 8 / TAU) % 1 - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((w_ - .4) / .6, 0, 1) ** 2, 0, 1)); L1 = f.domo(np.maximum(la * .94 - q, 0), .4) * ((y > .075) & (y < .215)); w2 = np.clip((y - .460) / .130, 0, 1); la = np.sqrt(np.clip(1 - np.clip((w2 - .4) / .6, 0, 1) ** 2, 0, 1)); L2 = f.domo(np.maximum(la * .94 - q, 0), .4) * ((y > .460) & (y < .590))
            w3 = np.clip((y - H + .128) / .088, 0, 1); q3 = np.abs((an * 5 / TAU) % 1 - .5) * 2; L3 = f.domo(np.maximum((1 - w3 ** 1.6) * .96 - q3, 0), .4) * ((y > H - .128) & (y < H - .040)); az = aneis(y, (.250, .402)); mf = np.maximum.reduce([f.passo(.08, .25, L1), f.passo(.08, .25, L2), f.passo(.08, .25, L3)]); on = le_img(ONDA(), an / TAU * 5, np.clip((y - .262) / .128, 0, 1), 1, 1.0) * ((y > .262) & (y < .390)); fi = aneis(y, (.240, .247), (.405, .412))
            return fl + (L1 + L2) * .0042 + L3 * .0030 + on * .0030 + fi * .0012, dict(ouro=np.maximum(ou, np.maximum(fi, aneis(y, (H - .036, H + .01)))), marfim=np.maximum(mf, f.passo(.1, .22, on)), azul=az * (on < .15))
        return r_
    for n, H in (('b-poste', 1.550), ('b-pe', .820)):
        P, C = f.perfil(*base, *alto_(H), h=.0011 * FINO); b.poe(n, f.torno(P, int(330 / FINO), rp(H)), f.torno_leve(C, 12), id=1, gaiola=.007, peso=.72 if H > 1 else .55)
    # the headboard: half of it, the swan on the water under one great star; the top a wave that rises to the middle
    h0, HW = .430, W / 2; TOP = lambda x: 1.150 + .165 * np.cos(np.clip(np.abs(x) / HW, 0, 1) * math.pi * .93) ** 1 * .5 + .0825 - .03 * (np.abs(x) / HW) ** 6; Hm = 1.36 - h0
    D = Des(HW, Hm, 1150); Y_ = _y(D) + h0; X_ = _x(D); to = TOP(X_) - Y_; dentro = np.minimum(np.minimum(HW - .040 - X_, to - .052), Y_ - .560); D.cor((dentro > 0).astype(np.float32) * np.ones_like(D.F.z), 'azul'); D.F.z -= .010 * f.passo(0, .010, dentro)
    for a_, w2, mt in ((.000, .0055, 'ouro'), ): fi = f.domo(w2 - np.abs(dentro + w2), w2); D.F.z += fi * .0035; D.cor(f.passo(.1, .4, fi).astype(np.float32), mt)
    bo = np.abs(dentro + .024); pe = f.domo(.0085 - np.hypot(bo, ((np.arctan2(Y_ - .85, X_ + .001) * 26) % 1 - .5) * .022), .0085) * (Y_ > .575) * (X_ > -1); D.F.z += pe * .0045; D.cor(f.passo(.06, .2, pe).astype(np.float32), 'marfim')
    mar = .640 - h0
    for i in range(5): D.img(ONDA(), .0 + i * .1152, mar - .068, .1152, .078, .0052, 'marfim', vira=True, so=(dentro > .004))
    D.poe(D.ret(0, .134, HW - .044, .142) * (dentro > .003), .002, 'ouro', .003)
    P = redondo(cisne(), 900 / FINO); D.cola(P, .315, mar - .012, .60, .034, dict(corpo='marfim', pena='marfim', bico='ouro', olho='escuro'), vira=True)
    q = D.m(lambda c, p: mo.sol(c, p, 0, 1.105 - h0, .105, 16, 0, 0, .34, .8)); D.poe(q, .004, 'ouro', .004); D.discos([(0, 1.105 - h0)], .036, .010, 'ouro'); D.discos([(.335, 1.125 - h0), (.46, 1.06 - h0), (.525, .955 - h0), (.235, 1.165 - h0), (.10, .93 - h0), (.53, .82 - h0)], .0075, .003, 'ouro')
    for x, y in ((.40, .985 - h0 + .09), (.55, 1.02 - h0)): roseta(D, x, y, .017, 6, 'ouro', alto=.0015)
    def espelho(nx, ny, det, D_=None): X, S = np.meshgrid(np.linspace(0, HW, nx + 1), np.linspace(0, 1, ny + 1), indexing='ij'); Y = h0 + S * (TOP(X) - h0); d, M = D_.le(X - HW / 2, Y - h0 - Hm / 2) if det else (0 * X, {}); return f.grade(np.stack([X, Y, d], -1), uv=np.stack([X, Y], -1), A={k: v.ravel() for k, v in M.items()})
    b.poe('b-cisne', espelho(int(HW / .0014 / FINO), int(.90 / .0014 / FINO), True, D), espelho(8, 1, False), id=3, gaiola=.040, peso=1.25)
    D = Des(HW, Hm, 700); X_ = _x(D); Y_ = _y(D) + h0; de = np.minimum(np.minimum(HW - .060 - X_, TOP(X_) - Y_ - .075), Y_ - .50); D.F.z -= .006 * f.passo(0, .012, de); fi = f.domo(.0045 - np.abs(de - .024), .0045); D.F.z += fi * .0016; D.cor(f.passo(.1, .4, fi).astype(np.float32), 'ouro'); D.img(PALM(11), -.17, .70 - h0, .34, .34, .0050, 'marfim'); [D.img(PALM(), .26 + .15 * i, .72 - h0, .10, .10, .0035, 'marfim') for i in range(2)]
    b.poe('b-dorso', espelho(int(HW / .0028 / FINO), int(.90 / .0028 / FINO), True, D).move(ESP), espelho(8, 1, False).move(ESP), id=4, gaiola=.010, peso=.42)
    xs = lambda n: np.stack([np.linspace(0, HW + .012, n), TOP(np.linspace(0, HW + .012, n)) + .010, 0 * np.linspace(0, 1, n)], 1); sec = lambda n: [(math.cos(a) * .024, math.sin(a) * .030) for a in np.arange(n) * TAU / n]; ra = f.varre(sec(44), xs(int(560 / FINO)), up=(0, 1, 0)); u_, v_ = ra.uv.T; an = v_ / v_.max() * TAU
    fl = np.abs(((u_ / .034 + (np.round(an / TAU * 2) % 2) * .5) % 1) - .5); ra = ra.desloca(-.0024 * f.passo(.42, .5, fl)); b.poe('b-crista', ra.marca(ouro=((np.abs(ra.V[:, 2]) > .0) & (fl > .36)).astype(float) * 0), f.varre(sec(6), xs(9), up=(0, 1, 0)), id=3, gaiola=.007, peso=.8)
    pm = le_img(PALM(11), *np.meshgrid(np.linspace(0, 1, 420), np.linspace(1, 0, 360)), 1.0, 1.0, False) * .009; al, lv = f.recorte(pm, f.distancia(cheia(pm, 14), .21), .21, .18, .014, quinas=64, miolo=9, passo_=.0016 * FINO); b.poe('b-palma', al.marca(ouro=1), f.fecha_normais(lv, 60), id=5, gaiola=.008, peso=.9)
    # the footboard, low: the sea between two gold lines
    D = Des(HW, .300, 1000); D.filete(-.1, .040, .8, .048, .006, .0024); D.filete(-.1, .252, .8, .260, .006, .0024); D.cor(D.ret(0, .052, HW, .248), 'azul'); D.F.z -= .005 * D.F.secao(D.ret(-.1, .050, HW + .1, .250), 'chanfro', .008)
    for i in range(5): D.img(ONDA(), i * .1232, .055, .1232, .062, .0048, 'marfim', vira=True)
    Pd = redondo(golfinho(), 700 / FINO); [D.cola(Pd, x, .176, .185, .014, dict(corpo='marfim', nadadeira='ouro', olho='escuro'), vira=True) for x in (.125, .335, .530)]
    b.poe('b-pezeira', *[f.placa(HW, .300, *k, r_).t(HW / 2, .150, 0) for k, r_ in (((int(HW / .0016 / FINO), int(.3 / .0016 / FINO)), D.le), ((2, 2), None))], id=3, gaiola=.018, peso=.95); b.prancha('b-travessa', W, .044, .052, None, r=.010, id=3, faces='yYzZ', passo=.004, peso=.6, ch=.012); b.prancha('b-longarina', .040, .120, 1.80, None, r=.004, id=8, faces='xXy', passo=.005, peso=.4)
    # the bedding: the mattress under its cover, that falls over the rails; the border of waves on the falls and along the foot
    Z0, Z1, xb, ye = -.880, .885, .640, .275; Lx = np.array([0, .035, .070, .10]); rng = np.random.default_rng(5); fz = rng.uniform(0, TAU, 9)
    def colcha(sx, sz, det):
        """s: from the middle outward along the cloth, metres; half the bed is woven once and mirrored."""
        S, Z = np.meshgrid(sx, sz, indexing='ij'); r = .058; pl = xb - r - .008; arc = r * math.pi / 2; a = np.clip((S - pl) / r, 0, math.pi / 2); de = np.maximum(S - pl - arc, 0); X = np.minimum(S, pl) + r * np.sin(a) * (S > pl); yt = .500 + .010 * np.cos(np.clip(S / pl, 0, 1) * math.pi / 2) - .018 * np.exp(-((S - .30) / .20) ** 2 - ((Z + .15) / .50) ** 2); Y = yt - r * (1 - np.cos(a)) - de
        on = (.55 * np.sin(Z * 15.5 + fz[0] + .8 * np.sin(Z * 4 + fz[1])) + .45 * np.sin(Z * 25 + fz[2] + 1.1 * np.sin(Z * 6 + fz[3]))) * np.clip(de / .17, 0, 1) ** .8; X = X + on * .0135 + .004 * np.clip(de / .1, 0, 1); Y = Y + .006 * on * np.clip(de / .15, 0, 1)
        fim = np.clip((Z - (Z1 - .070)) / .070, 0, 1); Y -= .055 * (1 - np.sqrt(np.clip(1 - fim ** 2, 0, 1))) * (S < pl + arc)
        if det: Y += (.0036 * np.sin(S * 23 + 2.2 * np.sin(Z * 5 + fz[4]) + Z * 9) * np.sin(Z * 7 + S * 4 + fz[5]) + .0024 * np.sin(Z * 31 + 3 * np.sin(S * 8 + fz[6]))) * (S < pl) * np.clip((pl - S) / .1, 0, 1)
        return X, Y, Z, S
    Sm = xb - .066 + .058 * math.pi / 2 + .205; ZF = -.330   # (ZF: where the sheet folds back over the cover)
    def malha(sx, sz, det, d0=0.0, cor=None):
        X, Y, Z, S = colcha(sx, sz, det); G = np.stack([X, Y, Z], -1); m = f.grade(G, vira=True, uv=np.stack([S, -Z], -1), A=cor(S, Z) if det else None)
        return m.desloca(d0) if d0 else m
    def cor(S, Z):
        bx = Sm - S; bz = Z1 - .030 - Z; d = np.minimum(bx, np.maximum(bz, 0) + .0); lado = bx <= bz; ru = np.where(lado, Z / .118 % 1, S / .118 % 1); va = d; H = le_img(ONDA(), ru, np.clip((va - .026) / .070, 0, 1), 1, 1.0) * ((va > .026) & (va < .096)); fx = f.passo(.0108, .0132, d) * f.passo(.1112, .1088, d); li = np.maximum(f.passo(.0057, .0033, np.abs(d - .009)), f.passo(.0057, .0033, np.abs(d - .114))); on_ = f.passo(.10, .24, H); gx, gz = S / .170, Z / .170; k = np.round(gx - gz), np.round(gx + gz); px, pz = (k[0] + k[1]) / 2 - gx, (k[1] - k[0]) / 2 - gz; rr = np.hypot(px, pz) * .170; an = np.arctan2(px, pz); fl = f.passo(.0012, -.0012, rr - .0150 * (.70 + .30 * np.cos(an * 6))) * (d > .135); mf_ = np.maximum.reduce([fx * on_, li, fl])
        return dict(azul=(fx * (1 - on_)).ravel(), marfim=mf_.ravel(), ouro=0 * S.ravel(), rubro=np.clip(1 - np.maximum(fx, mf_), 0, 1).ravel())
    pl = xb - .066; arc = .058 * math.pi / 2; leS = np.array([0, .30, pl, pl + arc / 2, pl + arc, pl + arc + .08, Sm]); leZ = np.concatenate([np.linspace(ZF - .03, Z1 - .070, 19), [Z1 - .02, Z1]]); D1 = lambda a, c, p: np.linspace(a, c, int((c - a) / p / FINO))
    b.poe('b-colcha', malha(D1(0, Sm, .0026), D1(ZF - .03, Z1, .0026), True, 0, cor), malha(leS, leZ, False), id=7, gaiola=.016, peso=.62)
    fz_ = lambda Z: f.passo(.0105, .0080, np.abs(Z - ZF + .045)); cl = lambda S, Z: dict(marfim=(1 - fz_(Z)).ravel(), azul=fz_(Z).ravel(), rubro=0 * S.ravel(), ouro=0 * S.ravel()); lz = np.concatenate([np.linspace(Z0, ZF - .19, 6), [ZF - .17]]); vz = np.concatenate([[ZF - .175], np.linspace(ZF - .16, ZF - .01, 4), [ZF + .004]])
    b.poe('b-lencol', malha(D1(0, Sm, .0034), D1(Z0, ZF - .17, .0034), True, 0, cl), malha(leS, lz, False), id=7, gaiola=.014, peso=.42)
    def virada(sx, sz, det): X, Y, Z, S = colcha(sx, sz, det); t_ = (Z - (ZF - .175)) / .179; e_ = .013 * np.sqrt(np.clip(1 - (2 * t_ - 1) ** 6, 0, 1)); n_ = np.clip((S - pl) / .058, 0, math.pi / 2); return f.grade(np.stack([X + np.sin(n_) * e_, Y + np.cos(n_) * e_, Z], -1), vira=True, uv=np.stack([S, -Z], -1), A=cl(S, Z) if det else None)
    b.poe('b-virada', virada(D1(0, Sm - .012, .0026), D1(ZF - .175, ZF + .004, .0022), True), virada(np.append(leS[:-1], Sm - .012), vz, False), id=7, gaiola=.010, peso=.62)
    almofada(b, 'b-travesseiro', .560, .340, .150, 3, ((.225, .010), (.200, .004))); g_ = [np.eye(4), ESP]; zc = ZC + .012
    b.monta('cama-casal', ('b-poste', T(X, 0, ZC), T(-X, 0, ZC)), ('b-pe', T(X, 0, ZP), T(-X, 0, ZP)), ('b-cisne', *[k @ T(0, 0, zc + .014) for k in g_]), ('b-dorso', *[k @ T(0, 0, zc - .016, math.pi) for k in g_]), ('b-crista', *[k @ T(0, 0, zc - .001) for k in g_]), ('b-palma', T(0, float(TOP(np.array(0.))) + .022, zc - .001)), ('b-pezeira', *[k @ T(0, .270, ZP + .016) for k in g_], *[k @ T(0, .270, ZP - .016, math.pi) for k in g_]), ('b-travessa', T(0, .580, ZP), T(0, .262, ZP)), ('b-longarina', T(.606, .330, 0), T(-.606, .330, 0)), anc=dict(apoio1=(0, .512, .30, 1.0, .9)))
    b.monta('cama-roupa', ('b-colcha', *g_), ('b-lencol', *g_), ('b-virada', *g_), ('b-travesseiro', T(.298, .556, -.690, .04, .30), T(-.298, .556, -.695, -.05, .30)), ('b-travesseiro-corda', T(.298, .556, -.690, .04, .30), T(-.298, .556, -.695, -.05, .30)))   # (its linen, a model of its own: wool, hide or reed, as the people has)
    b.perto['cama-casal'] = [((0, .95, -.9), 1.5, 0, 8), ((-.3, .55, -.6), 1.4, 40, 30), ((.62, .45, .8), 1.4, 40, 12), ((0, .9, -.95), 1.9, 180, 5)]


def oratorio(b):
    """The small shrine: .9 × .45 × 1.5, of marble — an altar's block, two columns, a pediment; on its painted ground a dove with the olive; the bronze bowl before it."""
    y1, yn, ye = .760, .765, 1.210
    r0 = lambda x, L, y, r: (.0 * y, {})
    def rs(x, L, y, r): fi = f.domo(.0035 - np.abs(y - .092), .0035); return fi * .0012, dict(ouro=f.passo(.1, .4, fi))
    a_, l_ = volta(.80, .350, (('p', .048, 0), ('p', .048, .060), ('r', .034, .086, .4), ('p', .024, .088), ('c', .004, .116, .2), ('p', 0, .120)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.0020 * FINO, passo_=.0036 * FINO, rel=rs); b.poe('o-soco', a_, l_, id=2, gaiola=.007, peso=.7)
    n = lambda L: max(1, round(L / .050))
    def rc(x, L, y, r): k = (y > .012) & (y < .056); H = le_img(OVO(), (x / L + .5) * n(L) * .8, np.clip((y - .012) / .044, 0, 1), .8, 1.0) * k; fi = f.domo(.0032 - np.abs(y - .088), .0032); return H * .0075 + fi * .0012, dict(ouro=f.passo(.1, .4, fi))
    a_, l_ = volta(.80, .350, (('p', 0, 0), ('p', .004, .010), ('r', .032, .056, .22), ('p', .048, .058), ('p', .048, .098), ('p', .044, .102)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.0015, passo_=.0016, rel=rc); b.poe('o-cornija', a_, l_, id=2, gaiola=.010, peso=.9)
    D = Des(.80, .540, 900); D.poe(D.m(lambda c, p: mo.guirlanda(c, p, .10, .70, .430, .150, .085, 0)), .010, None, .012, 'folha'); [D.poe(D.m(lambda c, p: mo.guirlanda(c, p, .10, .70, .430, .150, .085, k_)), .008, None, .008, 'folha') for k_ in (1, 2)]; [roseta(D, x, .432, .046, 12, 'ouro', alto=.0030) for x in (.10, .70)]; D.M['ouro'] = D.M.get('ouro', 0 * D.F.z) * (((_x(D) - .10) ** 2 + (_y(D) - .432) ** 2 < .010 ** 2) | ((_x(D) - .70) ** 2 + (_y(D) - .432) ** 2 < .010 ** 2)); D.M.pop('marfim', None); D.poe(D.ret(.04, .04, .76, .046), .0016, 'ouro', .003); Pd = redondo(golfinho(), 700 / FINO); [D.cola(Pd, x, .135, .230, .016, {}, vira=v) for x, v in ((.265, False), (.535, True))]; D.discos([(.40, .135)], .020, .012, None)
    b.prancha('o-corpo', .80, .540, .350, {'Z': D}, r=.004, id=2, faces='xXZ', passo=.0020, peso=.95, gaiola=.034); b.prancha('o-tampo', .888, .010, .438, None, r=.002, id=2, faces='Y', passo=.004, peso=.6); b.chapa('o-tras', .80, .757, None, id=2, peso=.15)
    # the niche: two cheeks, the painted ground, the columns before the cheeks
    NW, ND = .500, .170; b.prancha('o-face', .130, ye - yn, .200, None, r=.003, id=2, faces='xXZ', passo=.004, peso=.6)
    D = Des(NW, ye - yn, 1300); h = D.h; D.cor(D.ret(0, 0, NW, h), 'azul'); D.filete(.014, .014, NW - .014, h - .014, .004, .0006); [D.img(ONDA(), .022 + i * .0912, .022, .0912, .052, .0006, 'marfim') for i in range(5)]; Q = D.m(lambda c, p: mo.sol(c, p, NW / 2, .335, .066, 16, 0, 0, .34, .8)); D.poe(Q, .0010, 'ouro', .003); D.discos([(NW / 2, .335)], .023, .003, 'ouro'); D.discos([(.09, .33), (.41, .33), (.14, .26), (.36, .26), (.075, .20), (.425, .20)], .005, .001, 'ouro')
    Pp = redondo(pomba(), 900 / FINO); D.cola(Pp, .245, .150, .30, .005, dict(corpo='marfim', pena='marfim', bico='rubro', olho='escuro', ramo='ouro')); b.chapa('o-fundo', NW, h, D, id=3, passo=.0014, peso=1.0)
    Pc = (('p', .042, 0), ('p', .042, .012), ('r', .042, .026, .5), ('c', .036, .036, .3), ('r', .036, .046, .5), ('p', .030, .048), ('p', .026, .372), ('p', .029, .376), ('r', .029, .384, .5), ('r', .034, .400, .3)); b.torno('o-coluna', Pc, lambda U, V, an, y: (((y > .056) & (y < .362)) * -.0026 * np.abs(np.sin(an * 10)) ** .7, dict(ouro=aneis(y, (.376, .384)))), 14, id=2, res=280, peso=.75)
    # the capital: a cushion rolled at both sides; its volutes
    D = Des(.112, .052, 2200); Y, X_ = _y(D), _x(D)
    for cx, s_ in ((.026, 1), (.086, -1)): r = np.hypot(X_ - cx, Y - .024); a = np.arctan2((Y - .024), (X_ - cx) * s_); fr = np.log(np.maximum(r, 1e-4) / .0235) / math.log(.42) + a / TAU; D.F.z += .0034 * np.abs(np.cos(fr * math.pi)) ** .5 * (r < .0235) * (r > .0035); D.discos([(cx, .024)], .0042, .004, 'ouro')
    D.F.z += .003 * ((X_ > .026) & (X_ < .086) & (Y > .030)); b.prancha('o-capitel', .112, .052, .064, {'Z': D}, r=.004, id=2, faces='xXyYZ', passo=.0012, peso=1.2)
    def rh(x, L, y, r):
        D_ = (y > .044) & (y < .062); de = D_ * (np.abs((x / .024) % 1 - .5) < .31); fi = f.domo(.0025 - np.abs(y - .034), .0025); return de * .0060 + fi * .0010, dict(ouro=f.passo(.1, .4, fi), azul=(D_ & (de < .5)).astype(float))
    a_, l_ = volta(.780, .310, (('p', .0, 0), ('p', .0, .016), ('p', .004, .017), ('p', .004, .038), ('p', .006, .042), ('p', .006, .064), ('p', .030, .066), ('p', .030, .080), ('p', .024, .084)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.0015, passo_=.0016, rel=rh); b.poe('o-arquitrave', a_, l_, id=2, gaiola=.009, peso=.8)
    Hp, Wp = .165, .400; D = Des(Wp, Hp, 1100); D.cor(D.ret(0, 0, Wp, Hp), 'azul'); hx = np.array(mo.bez((.050, .030), (.12, .062), (.20, .018), (.30, .030), 22)); D.poe(D.m(lambda c, p: [c.drawPath(mo.via(mo.poe(_folha_oliva(.050 * (1 - .4 * i / 8)), *hx[2 + i * 2], -q90 * .95 + s_ * .75), True), p) for i in range(9) for s_ in (1, -1)]), .0036, 'marfim', .006, 'folha'); D.poe(D.m(lambda c, p: c.drawPath(mo.fita(hx, .005), p)), .0048, 'ouro', .003); D.poe(D.m(lambda c, p: mo.sol(c, p, 0, .064, .046, 12, 0, 0, .4, .8)), .004, 'ouro', .003)
    def tri(nx, ny, det): X, S = np.meshgrid(np.linspace(0, Wp, nx), np.linspace(0, 1, ny), indexing='ij'); Y = S * (Hp * (1 - X / Wp) + .002); d, M = D.le(X - Wp / 2, Y - Hp / 2) if det else (0 * X, {}); return f.grade(np.stack([X, Y, d], -1), uv=np.stack([X, Y], -1), A={k: v.ravel() for k, v in M.items()})
    b.poe('o-timpano', tri(int(Wp / .0014 / FINO), int(Hp / .0014 / FINO), True), tri(2, 2, False), id=3, gaiola=.008); an = math.atan2(Hp, Wp); Lb = math.hypot(Hp, Wp) + .022; D = Des(Lb, .036); D.filete(-.1, .027, Lb + .1, .033, .005, .0018); b.prancha('o-empena', Lb, .036, .350, {'Z': D}, r=.003, id=2, faces='xXyYZ', passo=.0022, peso=.7)
    PB = le_img(PALM(9), *np.meshgrid(np.linspace(0, 1, 300), np.linspace(1, 0, 270)), 1.0, 1.0, False) * .006; al, lv = f.recorte(PB, f.distancia(cheia(PB, 12), .10), .10, .09, .010, quinas=48, miolo=6, passo_=.0014 * FINO); b.poe('o-palma', al.marca(ouro=1), f.fecha_normais(lv, 60), id=5, gaiola=.007, peso=.8)
    Pt = (('p', .034, 0), ('p', .034, .006), ('r', .012, .018, .15), ('p', .012, .026), ('p', .018, .028), ('r', .018, .036, .5), ('p', .014, .038), ('r', .074, .072, .28), ('p', .080, .078), ('p', .080, .083), ('p', .073, .083), ('r', .0005, .050, -.25)); b.torno('o-tigela', Pt, lambda U, V, a_, y: (0 * y, dict(bronze=1 + 0 * y)), 24, id=10, res=300, peso=.9)
    yt = 1.294; em = T(Wp / 2 + .006, yt + Hp / 2 + .014, -.045, 0, 0, -an); zf = .118
    k = .985; b.monta('oratorio', *[(n_, *[DG(1, k, 1) @ M for M in vs]) for n_, *vs in (('o-soco', T(0, 0, 0)), ('o-corpo', T(0, .390, 0)), ('o-cornija', T(0, .660, 0)), ('o-tampo', T(0, .757, 0)), ('o-tras', T(0, .3785, -.176, math.pi), T(0, .99, -.214, math.pi) @ DG(.95, .60, 1)), ('o-face', *[T(s_ * .315, (yn + ye) / 2, -.115) for s_ in (1, -1)]), ('o-fundo', T(0, (yn + ye) / 2, -.200)), ('o-coluna', T(.318, yn, .040), T(-.318, yn, .040)), ('o-capitel', T(.318, 1.184, .040), T(-.318, 1.184, .040)), ('o-arquitrave', T(0, ye, -.065)), ('o-timpano', T(0, yt, zf - .012), ESP @ T(0, yt, zf - .012), T(0, yt, -.205, math.pi), ESP @ T(0, yt, -.205, math.pi)), ('o-empena', em, ESP @ em), ('o-palma', T(0, yt + Hp + .016, zf - .01) @ DG(.62, .52, 1), T(.395, yt + .012, zf - .01) @ DG(.62, .62, 1), T(-.395, yt + .012, zf - .01) @ DG(.62, .62, 1)), ('o-tigela', T(0, .762, .115)))], anc=dict(incenso=(0, .825 * k, .115), apoio1=(-.30, round(.762 * k, 4), .150, .20, .12), apoio2=(.30, round(.762 * k, 4), .150, .20, .12)))  # (k: the whole of it into the plan's metre and a half)
    b.perto['oratorio'] = [((0, 1.0, 0), 1.0, 10, 10), ((-.35, 1.2, .1), .8, -30, 5), ((0, .45, .2), 1.0, 20, 8)]


def pomba():
    """A dove at rest, turned to the right, an olive spray in its beak: .9 long."""
    B = fg.Barro(); B.elip((-.02, .12, 0), (.250, .135, .100), .32, .06, 'corpo'); B.elip((.170, .285, .004), (.085, .078, .066), 0, .06, 'corpo'); B.cap((.09, .20, 0), (.165, .285, 0), .105, .070, .05, 'corpo'); B.cap((.235, .280, .006), (.295, .262, .006), .020, .006, .008, 'bico'); B.elip((.195, .300, .058), (.0125, .0125, .008), 0, .001, 'olho')
    for i in range(4): B.fio([(-.18, .04 - .012 * i, .01 * i), (-.34, -.02 - .03 * i, .008 * i), (-.50, -.055 - .040 * i, 0)], [.040, .030, .016], .006, 'pena', .4)
    for j in range(2):
        for i in range(6): k = i / 5; L = (.40, .24)[j] * (1 - .28 * k); a = math.pi + .20 + .38 * k; x0, y0 = .085 - .05 * k, .185 - .070 * k; B.fio([(x0, y0, .085 + .02 * j), (x0 + L * .5 * math.cos(a) , y0 + L * .5 * math.sin(a) + .02, .100 + .02 * j), (x0 + L * math.cos(a), y0 + L * math.sin(a), .070 + .02 * j)], [.022, .026, .008], .005, 'pena', .5)
    for s_ in (0, .07): B.fio([(.02 + s_, .0, .03), (.03 + s_, -.075, .03), (.075 + s_, -.085, .03)], [.013, .010, .006], .004, 'bico')
    q = mo.bez((.285, .262), (.36, .25), (.42, .19), (.46, .10), 12); B.fio([(x, y, .01) for x, y in q], .0055, .002, 'ramo')
    for i in range(2, 12, 2):
        for s_ in (1, -1): x, y = q[i]; a = -.9 + s_ * .8; B.fio([(x, y, .012), (x + .035 * math.cos(a), y + .035 * math.sin(a), .016), (x + .075 * math.cos(a), y + .075 * math.sin(a), .010)], [.004, .014, .002], .002, 'ramo', .5)
    return B


# ------------------------------ the small things ------------------------------
def miudos(b):
    """The rolls tied in a bundle, the coins with their owl, the seal and its wax."""
    # a roll: its paper wound at the ends, .29 long, along z
    def rolo(U, V, an, y): fim = np.minimum(y, .290 - y); return .0006 * np.sin(y * 260 + 2 * np.sin(an)) - .0010 * (np.abs(an - .9) < .05), dict(marfim=1 + 0 * y, rubro=0 * y, azul=aneis(y, (.030, .036), (.254, .260)))
    P, C = f.perfil(('p', .0004, .004), ('p', .0215, 0), ('p', .0225, .003), ('p', .0225, .287), ('p', .0215, .290), ('p', .0004, .286), h=.0012 * FINO); esp_ = lambda r: .0011 * np.sin(r / .00125 * TAU / 2.2)
    def rl(U, V, an, y): d, M = rolo(U, V, an, y); return d, M
    al = f.torno(P, int(160 / FINO), rl); r = np.hypot(al.V[:, 0], al.V[:, 2]); topo = (r < .0212); fr = (r / .0062 + np.arctan2(al.V[:, 0], al.V[:, 2]) / TAU) % 1; al.V[:, 1] += np.where(topo, np.where(al.V[:, 1] < .1, 1, -1) * .0022 * (fr < .32), 0); al.A['escuro'] = np.maximum(al.A.get('escuro', 0 * r), (topo & (fr < .26)).astype(np.float32)); al.A['marfim'] = np.where(topo & (fr < .26), 0, al.A['marfim']).astype(np.float32); al.A['azul'] = al.A['azul'] * ~topo; al.A['marfim'] = np.where(al.A['azul'] > .5, 0, al.A['marfim']).astype(np.float32)
    b.poe('r-rolo', al, f.torno_leve(np.array([[.0004, .004], [.0215, 0], [.0225, .287], [.0004, .286]]), 9), id=12, gaiola=.004, peso=.9); d = .0452; hx = [(0, 0)] + [(d * math.cos(k * TAU / 6), d * math.sin(k * TAU / 6)) for k in range(6)]; cy = d * math.sin(TAU / 6) + .0275; rng = np.random.default_rng(2)
    R_ = [T(x, cy + y, rng.uniform(-.008, .008)) @ mat(rot_x(q90)) @ mat(rot_y(rng.uniform(0, TAU))) @ T(0, -.145, 0) for x, y in hx]
    def laco(n): a = np.arange(n) * TAU / n; m_ = np.abs(np.cos(3 * a)) ; r_ = .0452 * math.cos(math.pi / 6) / np.cos((a + math.pi / 6 + math.pi / 6) % (TAU / 6) - math.pi / 6) * 1.0 + .0235; return np.stack([r_ * np.cos(a), cy + r_ * np.sin(a), 0 * a], 1)
    k = f.varre(f.redonda(10, .0036), laco(400), fecha=True); k = k.desloca(.0007 * np.sin(k.uv[:, 0] * 900 + np.repeat(np.arange(400), 10) * 0 + np.tile(np.arange(10), 400) * TAU / 10)).marca(rubro=1); b.poe('r-laco', k, f.varre(f.redonda(4, .0042), laco(18), fecha=True), id=7, gaiola=.004, peso=.8)
    b.monta('rolos', ('r-rolo', *R_), ('r-laco', T(0, 0, .055), T(0, 0, -.055)), anc=None, lod=160); b.perto['rolos'] = [((0, .06, 0), .5, 35, 25)]
    # a coin: the owl and an olive twig; the other side the dolphin
    R = .0150; P = redondo(_corujinha(), 420 / min(FINO, 1.3)); De = Des(2 * R, 2 * R, 9000); De.cola(P, R - .0005, R * .30, .0230, .0011, {}); De.F.z += .0007 * f.passo(R * .90, R * .96, np.hypot(_x(De) - R, _y(De) - R)); De.poe(De.m(lambda c, p: [c.drawPath(mo.via(mo.poe(_folha_oliva(.0052), R * .42, R * 1.45, g_), True), p) for g_ in (.5, 1.3, 2.1)]), .0005, None, .0006)
    Dv = Des(2 * R, 2 * R, 9000); Dv.cola(DOLF(), R, R, .0225, .0010, {}); Dv.F.z += .0007 * f.passo(R * .90, R * .96, np.hypot(_x(Dv) - R, _y(Dv) - R))
    def moeda(nr, na, det):
        out = []
        for s_, D in ((1, De), (-1, Dv)): r_, a = np.meshgrid(np.linspace(0, R, nr), np.linspace(0, TAU, na + 1), indexing='ij'); X, Y = r_ * np.sin(a), r_ * np.cos(a); h_ = D.le(X, Y)[0] if det else 0 * X; q = f.grade(np.stack([X, .0016 + h_, -Y], -1), vira=True, uv=np.stack([X + (0 if s_ > 0 else .034), Y], -1)); q = q if s_ > 0 else q.r(rot_z(math.pi)); out.append(q)
        a = np.linspace(0, TAU, na + 1); y = np.linspace(-.0016, .0016, 2); A_, Y = np.meshgrid(a, y, indexing='ij'); out.append(f.grade(np.stack([R * np.sin(A_), Y, R * np.cos(A_)], -1), vira=True, uv=np.stack([A_ * R, Y + .04], -1))); m_ = f.junta(out); return m_
    al = moeda(int(110 / FINO), int(420 / FINO), True); lv = moeda(2, 10, False); nv = np.cross(lv.V[lv.tri()[:, 1]] - lv.V[lv.tri()[:, 0]], lv.V[lv.tri()[:, 2]] - lv.V[lv.tri()[:, 0]]); b.poe('moeda', al.marca(bronze=1), lv, id=10, gaiola=.0025, peso=3.2); b.poe('moeda-ouro', al.marca(bronze=0, ouro=1), lv.copia(), id=10, gaiola=.0025, peso=2.6)
    rng = np.random.default_rng(11); L = []
    for y, Rr, n_, tl in ((.0022, .058, 9, .10), (.0045, .024, 3, .12), (.0085, .040, 6, .30), (.0145, .020, 3, .32), (.0190, .004, 1, .25)):
        for i in range(n_): a = i * TAU / n_ + rng.uniform(-.2, .2); rr = Rr * rng.uniform(.90, 1.1); L.append(T(rr * math.cos(a), y + rng.uniform(0, .0012) + tl * R * .35, rr * math.sin(a)) @ mat(rot_y(-a) @ rot_z(-tl * rng.uniform(.5, 1.1)) @ rot_y(a + rng.uniform(0, TAU))) @ (mat(rot_z(math.pi)) if rng.uniform() < .35 else np.eye(4)))
    b.monta('moedas', ('moeda', *[m_ for i, m_ in enumerate(L) if i % 4 != 3]), ('moeda-ouro', *[m_ for i, m_ in enumerate(L) if i % 4 == 3]), anc=None, lod=200); b.perto['moedas'] = [((0, .01, 0), .28, 20, 40), ((0, .01, 0), .20, 0, 75)]
    # the seal: a small tray of cedar, the stamp standing in it, a stick of wax, a cake of wax already pressed
    D = Des(.150, .090, 1800); D.F.z -= .0012 * D.F.secao(D.ret(.007, .007, .143, .083), 'chanfro', .003); D.filete(.002, .002, .148, .088, .0022, .0004); b.prancha('s-bandeja', .150, .090, .012, {'Z': D}, r=.0015, id=4, faces='xXyYZ', passo=.0010, peso=1.6)
    Ps = (('p', .0004, 0), ('p', .0125, 0), ('p', .0135, .002), ('p', .0135, .009), ('p', .006, .012), ('c', .005, .022, .1), ('p', .008, .0235), ('r', .008, .027, .5), ('p', .005, .0285), ('r', .0105, .042, .25), ('r', .0004, .056, .35)); b.torno('s-sinete', Ps, lambda U, V, an, y: (((y > .030) & (y < .050)) * -.0006 * np.abs(np.sin(an * 5)), dict(bronze=(y < .0285).astype(float), marfim=(y >= .0285).astype(float))), 12, id=1, res=200, h=.0006, peso=2.2, gaiola=.003)
    Dc = Des(.034, .034, 9000); r_ = np.hypot(_x(Dc) - .017, _y(Dc) - .017); Dc.F.z -= .0022 * f.passo(.0122, .0112, r_); Dc.cola(P, .0165, .0085, .0185, .0014, {}, zera=False); Y, X = np.mgrid[0:Dc.F.ny, 0:Dc.F.nx]; Dc.cor(Dc.ret(0, 0, 1, 1), 'rubro')
    disco(b, 's-lacre', .0165, Dc, .0040, 16, 2, id=7, peso=3.0, gaiola=.004); b.prancha('s-pau', .060, .008, .009, None, r=.0015, id=7, faces='xXYzZ', passo=.0012, peso=1.2, gaiola=.003); b['s-pau'].alta.marca(rubro=1)
    b.monta('selo', ('s-bandeja', T(0, .006, 0, 0, -q90)), ('s-sinete', T(-.045, .0112, -.008)), ('s-lacre', T(.030, .0116, .014, .3) @ mat(rot_x(-q90))), ('s-pau', T(.030, .0158, -.022, .12)), anc=None, lod=130); b.perto['selo'] = [((0, .02, 0), .32, 20, 35)]


def _corujinha():
    """The owl of the coins, 1 high, its body to the right and its face to us: seen as small as a nail."""
    B = fg.Barro(); B.elip((.03, .36, 0), (.200, .300, .13), .25, .06, 'corpo'); B.elip((-.05, .76, .02), (.215, .190, .15), 0, .05, 'corpo'); B.cap((.15, .20, 0), (.30, -.02, 0), .085, .035, .05, 'corpo')
    for s_ in (1, -1): x = -.05 + s_ * .095; B.anel((x, .775, .140), .072, .020, .006, 'corpo'); B.elip((x, .775, .145), (.036, .036, .04), 0, .003, 'corpo'); B.cap((-.05 + s_ * .10, .10, .05), (-.05 + s_ * .11, -.02, .06), .040, .030, .02, 'corpo')
    B.cap((-.05, .765, .165), (-.05, .665, .17), .026, .008, .01, 'corpo')
    for i in range(4): B.tira((.115 + .02 * i, .42 - .085 * i, .125 - .01 * i), (.11, .012, .05), -.9, .01)
    for i in range(9): B.tira((-.105 + .075 * (i % 3) , .50 - .10 * (i // 3), .135), (.016, .024, .03), 0, .01)
    return B


# ------------------------------ the strong door ------------------------------
W_, H_ = 472, 1024
def _leao_de_frente(px, alt):
    """The lion of the hall's arms seen full face, as a height: alt metres tall, px points a metre. → (height, mask), the picture's middle the head's."""
    m = g.busto(.0042); V = m.V * alt; q = .0026; n = int(alt * 1.24 / q); I = np.full((n, n), -9., np.float32); i, j = ((V[:, 0] / q) + n / 2).astype(int), (n / 2 - (V[:, 1] - alt * .50) / q).astype(int); k = (i >= 0) & (i < n) & (j >= 0) & (j < n)
    # (each triangle laid down by a few of its points: the vertices alone leave holes)
    T_ = m.tri(); P = V[T_]; sel = np.random.default_rng(1).dirichlet((1, 1, 1), 9)
    for w in np.concatenate([np.eye(3), sel]): p = np.einsum('k,nkd->nd', w, P); i, j = ((p[:, 0] / q) + n / 2).astype(int), (n / 2 - (p[:, 1] - alt * .50) / q).astype(int); k = (i >= 0) & (i < n) & (j >= 0) & (j < n); np.maximum.at(I, (j[k], i[k]), p[k, 2].astype(np.float32))
    b = I > -8; b = nd.binary_closing(b, iterations=2); I = np.where(I > -8, I, nd.grey_dilation(np.where(I > -8, I, -9), size=(5, 5))); I = np.where(b, I, I[b].min()); I = nd.gaussian_filter(I, 1.0); z = px * q; return nd.zoom(I, z, order=3), nd.zoom(b.astype(np.float32), z, order=1)


def porta():
    """The treasury's strong door, 1.2 × 2.6 m, the hinge at x = 0, all of it on +z: oak under bronze plates and rows of studs, the lion on his shield, two bars."""
    from grego_fora import pano_, longe, mapas, leves; from grego_porta import tabua; from relevo import ruido, lin, hexa, borra
    L, H, = 1.2, 2.6; BR, BRC, OU, FE = '#8f6238', '#b98249', '#f3bb66', '#48464a'; F = Folha(L, H, 394, 3, em_x=False, W=W_, H=H_, seed=57, cor='#5b3a20', asp=.52); R = lambda *b: F.mascara(lambda c, p: mo.ret(c, p, *b)); ds = lambda pts, r: F.mascara(lambda c, p: [mo.disco(c, p, x, y, r) for x, y in pts]); F.z += .030
    oc = lambda q, al, l, cor, asp=.40, jeito='redondo': (F.poe(q, al, jeito, l, 'soma'), F.pinta(q, cor, 1, asp, 1))
    # the oak: six upright boards, their joints open to the hand
    gr = 0; xs = np.linspace(.0, L, 7)
    for i in range(6): gr = gr + tabua(F, R(xs[i], 0, xs[i + 1], H), False, 21 + i * 3, ('#6a4526', '#5c3a1f', '#64401f')[i % 3])
    F.z += gr
    for x in xs[1:-1]: F.cava(R(x - .0028, 0, x + .0028, H), .006, 'redondo', .003)
    n2 = ruido(F.ny, F.nx, .05 * F.px, 72, 4, wx=False, wy=False); n3 = ruido(F.ny, F.nx, .012 * F.px, 73, 3, wx=False, wy=False)
    # the plates: two stiles and four bands of beaten bronze, a drawn line within their edge
    ch = np.clip(R(.0, 0, .125, H) + R(L - .125, 0, L, H) + sum(R(0, a, L, b) for a, b in ((0, .150), (.965, 1.255), (2.440, H))), 0, 1); F.z = np.where(ch > .5, .030, F.z); oc(ch, .009, .005, BR, .42, 'chanfro'); F.z += (n2 * .0012 + n3 * .0005) * ch; F.c *= (1 + n2 * .28 * ch)[..., None]; F.r = np.clip(F.r + n2 * .12 * ch, .05, 1)
    d = F.dist(ch, teto=.05); li = np.exp(-((d - .021) / .0028) ** 2) * ch; F.z -= li * .0030; F.c *= (1 - .35 * li)[..., None]
    # the studs, a row on every plate
    al = [(x, y) for x in (.0625, L - .0625) for y in np.concatenate([np.linspace(.235, .885, 7), np.linspace(1.335, 2.365, 10)])]; de = [(x, y) for y in (.075, 2.52) for x in np.linspace(.0625, L - .0625, 11)]; q = ds(al + de, .0235); F.z = np.where(q > .5, .041, F.z); oc(q, .021, .0235, BRC, .34)
    q = ds(al + de, .0085); oc(q, .003, .0085, OU, .30)
    # below: bands crossed in lozenges over the oak, a rosette where they meet
    x0, x1, y0, y1 = .125, L - .125, .150, .965; nx, ny = 3, 3; px, py = (x1 - x0) / nx, (y1 - y0) / ny; campo = R(x0, y0, x1, y1)
    def tl(c, p): p.setStyle(p.Style.kStroke_Style); p.setStrokeWidth(.040); [c.drawLine(float(x0 + k * px), float(y0), float(x0 + (k + s_ * ny) * px), float(y1), p) for k in range(-3, 7) for s_ in (1, -1)]
    q = F.mascara(tl) * campo; F.z = np.where(q > .5, .030, F.z); oc(q, .0075, .004, BR, .42, 'chanfro'); F.c *= (1 + n2 * .25 * q)[..., None]
    nos = [(x0 + k * px, y0 + j * py) for k in range(nx + 1) for j in range(ny + 1)]; mei = [(x0 + (k + .5) * px, y0 + (j + .5) * py) for k in range(nx) for j in range(ny)]; dentro = [(x, y) for x, y in nos + mei if x0 + .03 < x < x1 - .03 and y0 + .03 < y < y1 - .03]
    for k_, al_, c_ in ((0, .009, BRC), ): q = F.mascara(lambda c, p: [mo.roseta(c, p, x, y, .050, 8) for x, y in dentro]) * campo; oc(q, al_, .010, c_, .36, 'folha')
    q = ds(dentro, .015); oc(q, .010, .015, OU, .30)
    # the two bars, round, in their staples; the shell and the ring to draw them
    for y in (1.110, 2.300): 
        q = R(.045, y - .031, L - .045, y + .031); yy = (F.ny - .5 - np.arange(F.ny)) / F.py; r = np.sqrt(np.clip(1 - ((yy - y) / .031) ** 2, 0, 1))[:, None]; F.z = np.where(q > .5, np.maximum(.047 + .026 * r, F.z), F.z); F.pinta(q, FE, 1, .42, 1); F.c *= (1 + n3 * .22 * q)[..., None]; F.z += n3 * .0004 * q
        q = np.clip(R(.045, y - .036, .070, y + .036) + R(L - .070, y - .036, L - .045, y + .036), 0, 1); F.z = np.where(q > .5, .050, F.z); oc(q, .028, .016, OU, .30)
        for x in (.235, .965): q = R(x - .032, y - .062, x + .032, y + .062); F.z = np.where(q > .5, np.maximum(.045 + .036 * np.sqrt(np.clip(1 - ((yy - y) / .046) ** 2, 0, 1))[:, None], .045), F.z); F.pinta(q, BRC, 1, .36, 1); oc(ds([(x, y + s_ * .053) for s_ in (1, -1)], .0065), .005, .0065, OU, .3)
    X, Y = .600, 1.110
    # above: the lion full face on his round shield
    cx, cy, RR = .600, 1.735, .400; D_ = np.hypot(((np.arange(F.nx) + .5) / F.px)[None] - cx, ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None] - cy); q = (D_ < RR).astype(np.float32); F.z = np.where(q > .5, .034 + .012 * np.sqrt(np.clip(1 - (D_ / RR) ** 2, 0, 1)), F.z); F.pinta(q, BR, 1, .40, 1); F.c *= (1 + n2 * .25 * q)[..., None]
    an = lambda r, w: np.sqrt(np.clip(1 - ((D_ - r) / w) ** 2, 0, 1)); 
    for r, w, al_, c_ in ((RR - .016, .016, .016, BRC), (.338, .0055, .006, OU)): k = an(r, w); F.z += k * al_; F.pinta((k > .15).astype(np.float32), c_, 1, .32, 1)
    q = ds([(cx + .361 * math.sin(i * TAU / 40), cy + .361 * math.cos(i * TAU / 40)) for i in range(40)], .0125); oc(q, .010, .0125, OU, .30); q = F.mascara(lambda c, p: mo.sol(c, p, cx, cy, .330, 24, 0, 0, .62, .8)); oc(q, .0055, .006, BRC, .34, 'chanfro')
    AL = .72; I, m = _leao_de_frente(F.px, AL); h, w = I.shape; ix, iy = int(cx * F.px - w / 2), int((H - cy) * F.py - h / 2 + .035 * AL * F.py); s = np.s_[iy:iy + h, ix:ix + w]; m = m * f.passo(.322, .300, D_[s]); f_ = f.passo(.30, .62, m); ref = np.percentile(I[m > .5], 99.8); lo = np.percentile(I[m > .5], 6); z = .046 + (np.clip((I - lo) / (ref - lo), 0, 1.05) ** .8 * .062 + .010) * np.sqrt(np.clip((.322 - D_[s]) / .07, 0, 1)); F.z[s] = np.where(m > .5, np.maximum(F.z[s], z * f_), F.z[s]); M = np.zeros_like(F.z); M[s] = (m > .5); F.pinta(M, BRC, 1, .34, 1)
    al_ = F.z - borra(F.z, .010 * F.px, False, False); F.c += (lin(hexa(OU)) - F.c) * (np.clip(al_ / .0020, 0, 1) * M * .55)[..., None]   # (the crests of the mane keep their gilding)
    P_ = lambda u, v: (cx + u * AL, cy + (v - .535) * AL)   # (u, v: the bust's own measure)
    ln = lambda pts, w: F.mascara(lambda c, p: [c.drawPath(mo.fita(np.array([P_(u * k_, v) for u, v in mo.curva(pts, 8)]), np.interp(np.linspace(0, 1, (len(pts) - 1) * 8 + 1), [0, .5, 1], [w * .5, w, w * .3])), p) for k_ in (1, -1)]); ESC = '#3a2314'
    na = F.mascara(lambda c, p: c.drawPath(mo.via([P_(*q_) for q_ in mo.curva([(0, .546), (.050, .552), (.060, .530), (.030, .508), (0, .498), (-.030, .508), (-.060, .530), (-.050, .552), (0, .546)], 6)], True), p)); F.poe(na, .006, 'redondo', .012, 'soma'); F.pinta(na, '#6d4526', .8, .36, 1); q = ln([(.018, .522), (.036, .528), (.044, .520)], .010); F.cava(q, .004, 'redondo', .004); F.pinta(q, ESC, .9, .5, 1)
    q = ln([(0, .500), (.002, .470), (.028, .452), (.066, .446), (.100, .428)], .011); F.cava(q, .008, 'redondo', .004); F.pinta(q, ESC, .9, .5, 1)
    ol = F.mascara(lambda c, p: [mo.oval(c, p, *P_(k_ * .104, .648), .0215, .0125, -k_ * .32) for k_ in (1, -1)]); F.cava(ol, .004, 'redondo', .006); F.pinta(ol, OU, 1, .28, 1); q = ds([P_(k_ * .100, .650) for k_ in (1, -1)], .0088); F.pinta(q, '#1b120c', 1, .3, 1); F.poe(q, .003, 'redondo', .008, 'soma')
    q = ln([(.062, .640), (.090, .668), (.128, .666), (.146, .650)], .012); F.poe(q, .008, 'redondo', .005, 'soma')
    q = ds([P_(k_ * (.062 + .018 * i), .492 - .014 * j + .004 * i) for k_ in (1, -1) for i in range(3) for j in range(2)], .0028); F.cava(q, .0025, 'redondo', .003); F.pinta(q, ESC, .9, .5, 1)
    yy = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; yb = P_(0, .425)[1]; an_ = np.hypot(((np.arange(F.nx) + .5) / F.px)[None] - cx, yy - (yb - .074)); k = np.sqrt(np.clip(1 - ((an_ - .086) / .0130) ** 2, 0, 1)) * (yy < yb - .002); F.z = np.where(k > .05, np.maximum(.092 + .014 * k, F.z * (k < .2)), F.z); F.pinta((k > .12).astype(np.float32), OU, 1, .28, 1)
    for a in (45, 135, 225, 315): x, y = cx + .455 * math.cos(math.radians(a)), cy + .48 * math.sin(math.radians(a)); q = F.mascara(lambda c, p: mo.palmeta(c, p, x, y, .105, 9, math.radians(a - 90), 2.6, .8, .2)); oc(q, .010, .008, BRC, .36, 'folha')
    # time: the hollows dark, the edges rubbed, green where the damp sits
    fu = F.fundos(.016); F.c *= (1 - .60 * fu)[..., None]; F.r = np.clip(F.r + fu * .25, .05, 1); qu = F.quinas(.005) * .45; F.c = F.c + (np.minimum(F.c * 1.6, 1) - F.c) * qu[..., None]; F.pinta(np.clip(fu * 1.3 - .7, 0, .30) * F.m, '#4f6f5c', .45)
    mp = mapas(F, .008); uv = (.5 / 512, .5 / H_, (W_ - .5) / 512, 1 - .5 / H_); near = pano_(F, .008, .014, uv, None, 3400, meio=False); mp = [np.concatenate([q, np.repeat(q[:, -1:], 512 - W_, 1)], 1) for q in mp]
    guarda('porta', {'porta-forte': dict(t=leves(*mp, .5, 1.2))}, {'folha-tesouro': dict(lods=[near, longe(near, 560)], anc=None, set='porta-forte')}); pickle.dump({'folha-tesouro': [((.6, 1.72, .05), 1.3, 18, 0), ((.6, .8, .05), 1.4, -20, 8)]}, open(A.em('porta.perto'), 'wb')); print('porta-forte: z de %.3f a %.3f' % (near[0][:, 2].min(), near[0][:, 2].max()), [len(near[3])], flush=True)


A.feito(porta)


# ------------------------------ sculpt, bake, paint ------------------------------
def _assa(fns, tam):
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
    m = f.grava(L, tam, MASC, ao=20 if FINO == 1 else 8, ao_longe=.30, ao_perto=.02); uv = {p.nome: p.leve for p in L}
    for ps in b.montas.values():
        for p in ps: p.leve = uv[p.nome]
    return b.montas, m, dens, b.anc, b.perto


def _sem(m, k):
    """The leaf m without the faces that k (of their normals) leaves out."""
    F = m.tri(); a, b, c = (m.V[F[:, i]] for i in range(3)); n = np.cross(b - a, c - a); n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; return f.enxuga(f.Malha(m.V, F[k(n)], uv=m.uv, N=m.N))


def _anel(m):
    """Of a round pigeonhole, from afar, its board alone, the hole an octagon: behind it stands the archive's own back."""
    q = _sem(m, lambda n: n[:, 2] > .97); X, Y = (q.V[:, i] - (q.V[:, i].max() + q.V[:, i].min()) / 2 for i in (0, 1)); e = np.maximum(np.abs(X), np.abs(Y)); fo = e > e.max() - 1e-4; I = []
    for lado in (fo, ~fo):
        k = np.nonzero(lado)[0]; I += [k[np.argmax((X[k] * math.sin(a) + Y[k] * math.cos(a)) / np.hypot(X[k], Y[k]))] for a in np.arange(8) * TAU / 8]
    F = np.array([t_ for j in range(8) for t_ in ((j, 8 + j, 8 + (j + 1) % 8), (j, 8 + (j + 1) % 8, (j + 1) % 8))]); V = q.V[I]; n = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]])
    return f.Malha(V, F if n[2] > 0 else F[:, ::-1], uv=q.uv[I], N=np.tile((0., 0, 1), (16, 1)))


# (the far level part by part: the sculptor's quadrics, given the whole at once, weld two mirrored halves where they meet — and
#  their drawings run into each other — and eat the thin boards. A flat part stays as it is; only the rich ones are thinned.)
LONGE = {'t-grade': lambda m: _sem(m, lambda n: n[:, 2] > .97), 't-prateleira': lambda m: _sem(m, lambda n: n[:, 1] > -.97), 'a-redonda': _anel, 'a-redonda2': _anel, 'a-quadra': lambda m: _sem(m, lambda n: n[:, 2] > .97)}
INTEIRA = ('soco', 'cornija', 'arquitrave', 'teto')


def _ao_longe(ps, tri=None):
    """Its far leaf to each part of a model: a quarter of the triangles in all (or tri)."""
    n = lambda m: len(m.tri()); rica = []
    for p in ps:
        if p.nome in LONGE: p.longe = LONGE[p.nome](p.leve)
        elif n(p.leve) <= 18 or p.nome.split('-')[-1] in INTEIRA: p.longe = p.leve
        else: rica.append(p)
    if not rica: return
    resto = (tri or .246 * sum(n(p.leve) * len(p.vezes) for p in ps)) - sum(n(p.longe) * len(p.vezes) for p in ps if p not in rica); k = resto / sum(n(p.leve) * len(p.vezes) for p in rica); assert k > .05, 'nada sobra para as partes ricas'
    for p in rica: m = p.leve; p.longe = f.fecha_normais(f.decima(f.Malha(m.V, m.tri(), uv=m.uv), max(8, int(n(m) * k)), uv='mantem'), 70)


def _guarda(set_, r, tex):
    M, _, _, anc, perto = r
    for k, ps in M.items(): _ao_longe(ps, anc[k][1])
    guarda(set_, {set_: dict(t=tex)}, {k: dict(lods=f.lods(v, anc[k][1]), anc={a: [round(float(q), 4) for q in c] for a, c in anc[k][0].items()} or None) for k, v in M.items()}); pickle.dump(perto, open(A.em(set_ + '.perto'), 'wb'))


CEDRO, CEDRO_E, EBANO, EBANO_E = '#7d4522', '#2f170b', '#4a2816', '#170b06'
def madeiras(T_):
    """The two woods, each along its own piece: ebony in the frames, cedar in the fields."""
    for ids, e, cl, es in ((None, (0, 1, 0), EBANO, EBANO_E), ((3,), (1, 0, 0), EBANO, EBANO_E), ((8,), (0, 0, 1), EBANO, EBANO_E), ((4,), (1, 0, 0), CEDRO, CEDRO_E), ((11,), (0, 1, 0), '#83492a', '#4c2613')): T_.poe(t.madeira(T_, e, cl, es, rug=.36), 1.0 if ids is None else T_.id(*ids))


def incrusta(T_, fundo_azul='#1a3f74'):
    """The inlay over the wood: the blue ground, the ebony strip, the bone, the bronze, the gold last."""
    ou, mf, az, es, br, ru = T_['ouro'], T_['marfim'], T_['azul'], T_['escuro'], T_['bronze'], T_['rubro']
    T_.poe(t.madeira(T_, (1, 0, 0), '#3a2014', '#120905', rug=.34), T_.sob(es, ou, mf)); T_.poe(t.tinta_terra(T_, fundo_azul, .46, .10, '#0c1a30', brilho=.05), T_.sob(az, ou, mf) * (mf < .5)); T_.poe(t.tinta_terra(T_, '#8f3a28', .5, .10, '#3a160e', brilho=.05), T_.sob(ru, ou, mf) * (mf < .5))
    T_.poe(t.marfim(T_, '#e9dcbd'), np.maximum(mf, T_.id(6) * (es < .5))); T_.suja('#2a1a0e', .6, .12, np.where(ou > .5, .25, 1)); T_.gasta(.35, 1.2); T_.poe(t.bronze(T_), np.maximum(br, T_.id(10))); T_.poe(t.ouro(T_, rug=.28, falha=.03), np.maximum(ou, T_.id(5)))


@feito
def estado(tam=TAM):
    r = assado('estado', lambda: _assa((gabinete, mapa, arquivo, escriba), tam)); T_ = t.Tela(r[1], r[2]); madeiras(T_); incrusta(T_); _guarda('estado', r, T_.fim(ao=.92))


def _pinta(set_, r):
    """The chamber's and the treasury's paint: marble, oak, wool and paper beside the two woods."""
    T_ = t.Tela(r[1], r[2]); madeiras(T_); ou, mf, az, ru, es = T_['ouro'], T_['marfim'], T_['azul'], T_['rubro'], T_['escuro']; pa = T_.id(7)
    T_.poe(t.madeira(T_, (1, 0, 0), '#80603d', '#3f2a14', rug=.55), T_.id(9)); T_.poe(t.marmore(T_), T_.id(2)); incrusta(T_)
    for m_, c_ in ((mf, '#e6dabe'), (ru, '#7c2417'), (az, '#1d3f72')): T_.poe(t.pano(T_, c_), pa * m_ * (ou < .5))
    T_.poe(t.tinta_terra(T_, '#e2d3ae', .62, .10, '#b99f6c', brilho=0), T_.id(12) * (es < .5) * (az < .5)); _guarda(set_, r, T_.fim(ao=.92))


@feito
def camara(tam=TAM): _pinta('camara', assado('camara', lambda: _assa((cama, oratorio), tam)))


@feito
def cofres(tam=TAM): _pinta('cofres', assado('cofres', lambda: _assa((cofre, tesouro, miudos), tam)))


def olha(set_, lado=640):
    """A sheet of each model of a set: from both sides, and close."""
    import ver as w; d = A.abre(set_); a, n, o = next(iter(d['tex'].values()))['t']; perto = pickle.load(open(A.em(set_ + '.perto'), 'rb'))
    for k, x in d['modelos'].items(): print(k, [len(q[3]) for q in x['lods']], '%.0f s' % w.folha(A.em('ver-%s.png' % k), x['lods'][0], a, n, o, vistas=((28, 14, 1.0), (200, 12, 1.0)), perto=perto.get(k), lado=lado, colunas=3, legenda=k), flush=True)


if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if k != 'ver']; A.main(a) if a else None
    if 'ver' in sys.argv: [olha(k) for k in A.FEITO if k in a]
