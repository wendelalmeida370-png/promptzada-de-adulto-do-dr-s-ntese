# nordico_festa: the feast and the bed of the Norse palace (the pack's second group, 'corte', its first file) — «a floresta entalhada» lived in:
# the closed bed, a carved cave with its doors on their rails, and its clothes apart (they need wool: S.tem('la')); the boards on trestles that
# stand by the long fire on a night of feast, and leaning on the wall till then; their benches; the ale tub; the loom hung with its weights;
# horn, tankard, trencher, carving board.
#   VENV/bin/python arte/nobre/povos/nordico_festa.py cama [festa miudos] [tinta] [ver]      sculpts, bakes, paints (kept in NOBRE_RASCUNHO)
#   VENV/bin/python arte/nobre/povos/nordico_festa.py desenhos | pacote                      only the carvers' drawings; js/nobre-nordico-corte.js
# The hand is the one of the posts and of the throne (nordico.py), its board nordico_talha.py. How the workshop goes: arte/nobre/LEIA.md.
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.dirname(AQUI)) if p not in sys.path]
import forma as f, tinta as t, nordico as no, nordico_talha as nt
from atelie import Atelie
from cores import NORDICO as COR
from forma import Peca, mat, rot_x, rot_y, rot_z, v3, u, nrm
from scipy import ndimage as nd
from types import SimpleNamespace as SN
TAU, PI = 2 * math.pi, math.pi; passo = nt.passo; lin = t.lin; F32 = np.float32; ES = f.ESPELHO; I4 = np.eye(4)
A = Atelie('nordico', grupo='corte', herois=('cama',), Q=dict(cama=dict(a=34, n=32, o=44), festa=dict(a=40, n=38, o=48), miudos=dict(a=44, n=40, o=50)), relevo=dict(cama=.6, festa=.5, miudos=.4)); feito, assado, guarda = A.feito, A.assado, A.guarda
TAM = int(os.environ.get('NOBRE_TAM', 0))      # (a draft's side; 0: each set's own)
PPM = 1000 if TAM in (0, 2048) else 600
FINO = 1 / PPM * 1.05                           # (the high one's step)
VERM, AMAR, AZUL, PRETO, LA, VERDE = '#8a2a1c', '#c8923c', '#2f4a66', COR['preto'], '#d6c7a4', '#48603c'
MASC = ('r', 'g', 'b', 'pt', 'ouro', 'dente', 'lingua', 'olho', 'iris', 'boca', 'am', 'gasto')
_z = lambda M, sh: {k: np.broadcast_to(np.asarray(M.get(k, 0.), F32), sh) for k in MASC}
uv2 = lambda a, v: np.stack([a, v], -1)
T4 = lambda x=0, y=0, z=0, ry=0., rx=0., rz=0., s=1.: mat(rot_y(ry) @ rot_x(rx) @ rot_z(rz), (x, y, z), s)


# ------------------------------ the carvers' drawings ------------------------------
def d_porta_a():
    """A door's field: two climbing beasts, one up, one down, each through the other's tail; red and ochre on wool-white."""
    w, h = .318, .900; T = nt.Talha(w, h, PPM, fundo_cor=LA, alto=.017); T.recheio = (.017, .0042, None)
    nt.fera(T, w * .50, .236, .325, cor=VERM, pele='escama', mole=1.10, voltas=AMAR); nt.fera(T, w * .50, .664, .325, True, gira=PI, cor=AMAR, pele='escama', mole=1.10, voltas=VERM)
    return no.filete(T.campos(), .0014, .0032)


def d_porta_b():
    """The other bed's doors: two serpents climbing round one another, a ring in every loop, on a green ground."""
    w, h = .318, .900; T = nt.Talha(w, h, PPM, fundo_cor='#33462f', alto=.017); T.recheio = (.017, .0042, None)
    nt.corrente(T, w / 2, .02, h - .05, .098, 5, .0235, (AMAR, '#a8402c'), ('escama', 'perola'), .125, True); return no.filete(T.campos(), .0014, .0032)


def d_soleira():
    """The board under the opening: two great beasts back to back, looking round at one another, a serpent through both."""
    w, h = 1.20, .340; T = nt.Talha(w, h, PPM, fundo_cor=VERM, alto=.021); T.recheio = (.020, .0055, None)
    for s in (0, 1):
        X = lambda q: [(w - a if s else a, b) for a, b in q]; g = np.array
        T.fio(X([(.455, .175), (.40, .225), (.31, .235), (.22, .195), (.13, .215), (.085, .275), (.125, .300)]), g([.040, .052, .048, .034, .044, .034, .030]), AMAR, 'escama')
        T.fio(X([(.13, .21), (.17, .145), (.115, .105), (.13, .050), (.045, .035)]), g([.044, .028, .019, .017, .015]), None, 'veio'); T.pata(*X([(.045, .035)])[0], 3.3 if not s else -.15, .034, bool(s))
        T.fio(X([(.14, .20), (.235, .120), (.215, .065), (.30, .040)]), g([.040, .026, .018, .015]), None, 'veio'); T.pata(*X([(.30, .040)])[0], .0 if not s else PI, .034, not s)
        T.fio(X([(.43, .19), (.40, .115), (.44, .070), (.385, .040)]), g([.040, .027, .019, .016]), None, 'veio'); T.pata(*X([(.385, .040)])[0], 3.3 if not s else -.15, .034, bool(s))
        T.fio(X([(.455, .19), (.525, .125), (.50, .060), (.572, .034)]), g([.040, .024, .018, .014]), None, 'veio')
        T.fio(X([(.46, .185), (.545, .235), (.56, .300), (.47, .310), (.36, .285), (.28, .150), (.345, .080), (.33, .030)]), g([.026, .021, .019, .017, .015, .014, .012, .004]), None, 'quilha')
        T.voluta(*X([(.445, .185)])[0], .043, 1 if s else -1, 0, VERM, 1.12, ouro=True); T.voluta(*X([(.135, .205)])[0], .040, -1 if s else 1, 2., VERM, 1.12, ouro=True); T.cabeca(*X([(.125, .300)])[0], (-.20 if not s else PI + .20), .135, bool(s), boca=.36)
    x = np.linspace(.03, w - .06, 70); nt.serpe(T, np.stack([x, h * .46 + .115 * np.sin((x - .03) / (w - .09) * PI * 7 + .5)], 1), .0165, AZUL, 'perola', .085); return no.filete(T.campos(), .0016, .0038)


LW, LH = 1.28, .500
def _y_alto(x): return .235 + .215 * np.cos(np.clip(np.abs(x) / (LW / 2), 0, 1) * PI / 2) ** 1.5 + .030 * np.exp(-((np.abs(x) - LW / 2) / .05) ** 2)
def _y_baixo(x): return .150 * (1 - np.clip(np.abs(x) / .40, 0, 1) ** 2.2) ** .5 * (np.abs(x) < .40)
def d_verga():
    """The board over the opening, arched under and gabled over: two serpents come in from the posts, throw a loop each and meet, brow to brow, over a wheel of four curls."""
    T = nt.Talha(LW, LH, PPM, fundo_cor=VERM, alto=.021); T.recheio = (.018, .0050, None); c = LW / 2
    for s in (-1, 1):
        X = lambda q: [(c + s * a, b) for a, b in q]
        nt.serpe(T, X([(.600, .035), (.555, .120), (.605, .195), (.545, .240), (.465, .165), (.475, .085), (.555, .050), (.600, .120), (.52, .205), (.415, .270), (.315, .225), (.300, .160), (.370, .140), (.395, .215), (.330, .315), (.235, .335), (.175, .300)]), .0235, AMAR, 'escama', .150, s > 0, ang=(-.55 if s < 0 else PI + .55), boca=.30)
        T.fio(X([(.02, .200), (.085, .182), (.165, .205), (.225, .262), (.270, .345), (.205, .392), (.115, .385), (.085, .420), (.045, .440)]), np.array([.008, .012, .013, .013, .013, .013, .012, .010, .004]), AZUL, 'perola')
    T.voluta(c, .248, .034, 1, 0, LA, 1.2, 1.4, True); T.voluta(c, .372, .023, -1, 0, None, 1.1, 1.3, True); return no.filete(T.campos(), .0016, .0038)


def d_poste():
    w, h = .098, 1.500; T = nt.Talha(w, h, PPM, fundo_cor=PRETO, alto=.009); nt.corrente(T, w / 2, .015, h - .03, .024, 19, .0140, (AMAR, '#a03a28'), ('veio', 'risca'), .055, False); return T.campos()   # (no gilt here: on ochre and red it only blurred them)


def d_faixa(cores=(AMAR, LA), fundo=VERM, h=.110, L=.60):
    """A running band: one broad ribbon that waves, a beaded one round it, small leaves in the bays (it closes on itself)."""
    T = nt.Talha(L, h, PPM, True, fundo_cor=fundo, alto=.012); x = np.linspace(-.02, L + .02, 240); n = 3
    for a, q, l, c, e in ((.27, 0, h * .135, cores[0], 'veio'), (.27, PI, h * .105, cores[1], 'perola')): T.fio(np.stack([x, h / 2 + a * h * np.sin(x / L * TAU * n + q)], 1), l, c, e, liso=False)
    T.recheio = (.010, .0032, None); return T.campos()


DES = dict(porta_a=d_porta_a, porta_b=d_porta_b, soleira=d_soleira, verga=d_verga, poste=d_poste, faixa=d_faixa); _FEITO = {}
def des(n):
    if n not in _FEITO: _FEITO[n] = DES[n]()
    return _FEITO[n]


# ------------------------------ the joiner's tools ------------------------------
def cor_(M, c, on):
    """A flat paint laid in the masks where `on` (0..1)."""
    c = lin(c)
    for q, w in zip('rgb', c): M[q] = np.asarray(M.get(q, 0.), F32) * (1 - on) + w * on
    M['pt'] = np.maximum(np.asarray(M.get('pt', 0.), F32) * (1 - on), on); return M


def quadro(c, w, h, bor, fundo=0., corda=.0042, moldura=None):
    """A framed field: the drawing c let into a board w × h, its frame bor wide, with a roped fillet, gilt, and the frame's own paint line."""
    def fn(a, v, c=c):
        H, M = nt.le(c, a - bor + (c['w'] - (w - 2 * bor)) / 2, v - bor + (c['alt'] - (h - 2 * bor)) / 2); b = np.minimum(np.minimum(a, w - a), np.minimum(v, h - v)); on = passo(bor, bor + .004, b); r = np.sqrt(np.clip(1 - ((b - bor + .008) / .0062) ** 2, 0, 1)); M = {q: x * (on > .5) for q, x in M.items()}
        z = H * on + (1 - on) * .0165 + r * (.0005 + corda * np.abs(np.sin((a + v) * 210)) ** .6); M['ouro'] = np.maximum(M['ouro'], (r > .25) * 1.)
        if moldura: l = passo(.0030, .0018, np.abs(b - bor * .36)); M = cor_(M, moldura, l * (on < .5)); z = z - .0012 * l
        z = z - .012 * passo(.004, 0, b); return np.stack([a - w / 2, v, z + fundo], -1), _z(M, a.shape)
    return fn


def talha_(nome, fn, w, h, c, tri, vezes, id_=1, g=.014, mac=.005, **k):
    """The carved face as a skin: its high, and its light with the relief's great shapes."""
    n = lambda L, p: max(4, int(L / p)); al = no.casca(fn, np.linspace(0, w, n(w, FINO)), np.linspace(0, h, n(h, FINO)), uv2); m = no.macio(c, mac); le = no.talhado(no.casca(lambda a, v: fn(a, v, m), np.linspace(0, w, max(12, n(w, .009))), np.linspace(0, h, max(12, n(h, .009))), uv2), tri); return Peca(nome, al, le, vezes, id=id_, gaiola=g, **k)


def pau(nome, w, h, d, vezes, id_, r=.006, rel=None, p=.004, faces='xXyYzZ', g=.008, **k):
    """A plain timber: its arrises softened by hands; rel(face, a, b) → metres, or (metres, masks)."""
    def fn(q, a, b):
        e = rel(q, a, b) if rel else 0 * a; e, M = e if isinstance(e, tuple) else (e, {}); return e, _z(M, a.shape)
    return Peca(nome, f.caixa_alta(w, h, d, r, p, fn, 1500), f.caixa(w, h, d, r * 1.0, faces=faces), vezes, id=id_, gaiola=g, **k)


def cabeca(k, tri, h=.0065, abre=.10, lingua=False, chifre=True, op=None):
    """The beast of the posts, k long from nape to nose, calm: → (high, light)."""
    P = no.cabeca_fera(abre, lingua, chifre); a = no.zera(no.esculpe(P, h if PPM >= 1000 else .011)); a.A = {q: a.A[q] for q in MASC if q in a.A} | {q: np.zeros(len(a.V), F32) for q in MASC if q not in a.A}; l = f.leve_de(a, tri, .012, angulo=70); return a, l


def zz(m, **k): m.A = {q: np.broadcast_to(np.asarray(k.get(q, m.A.get(q, 0.)), F32), (len(m.V),)).copy() for q in MASC}; return m


def grelha(fn, nu, nv, lu, lv, tri=None, nome='', vezes=None, id_=6, g=.018, mu=14, mv=10, **k):
    """Cloth, a hide, whatever lies: fn(a, v, fino) → (points, masks) for a in 0..lu, v in 0..lv metres; the light one the same with fewer points."""
    al = no.casca(lambda a, v: fn(a, v, 1.), np.linspace(0, lu, nu), np.linspace(0, lv, nv), uv2); l = no.casca(lambda a, v: fn(a, v, 0.), np.linspace(0, lu, mu), np.linspace(0, lv, mv), uv2); l = f.Malha(l.V, l.tri(), uv=l.uv); l = f.decima(l, tri, uv='mantem') if tri and tri < len(l.F) else l
    return Peca(nome, zz(al), f.fecha_normais(l, 110), vezes, id=id_, gaiola=g, **k)


# ------------------------------ wool: bands woven, a colour a thread ------------------------------
def tecido(a, v, faixas, fio=.0030):
    """The colour at (a, v) metres of a cloth of bands along v: faixas [(height, ground, figure or None, 'losango' | 'onda' | 'xadrez' | 'liso', repeat)], over and over."""
    H = sum(q[0] for q in faixas); y = np.mod(v, H); C = np.zeros((*a.shape, 3), F32); y0 = 0
    a_ = (np.floor(a / fio) + .5) * fio; yq = (np.floor(y / fio) + .5) * fio
    for h, c, fg, tipo, rep in faixas:
        on = (y >= y0) & (y < y0 + h); C[on] = lin(c)
        if fg:
            x = np.abs(np.mod(a_ / rep, 1) - .5) * 2; yy = np.abs((yq - y0) / h - .5) * 2
            m = dict(losango=(np.abs(x + yy - .75) < .20) | (x + yy < .26), onda=np.abs((yq - y0) / h - .5 - .26 * (x * 2 - 1)) < .13, xadrez=((x > .5) ^ (yy > .5)), liso=yy < .34, dente=(1 - (yq - y0) / h) > x)[tipo]; C[on & m] = lin(fg)
        y0 += h
    return C


def pano_(a, v, C, b=None):
    """The masks of a woven colour."""
    M = dict(r=C[..., 0], g=C[..., 1], b=C[..., 2], pt=1.); return _z(M, a.shape)


BANDAS = {'vermelha': [(.105, '#8f2c1d', None, '', 1), (.012, '#d6c39a', None, '', 1), (.058, '#263d57', '#d9c79f', 'losango', .052), (.012, '#d6c39a', None, '', 1), (.030, '#8f2c1d', '#cf9a36', 'onda', .042), (.080, '#8f2c1d', None, '', 1), (.040, '#cf9a36', '#7a2316', 'dente', .034)],
          'azul': [(.110, '#2c4a69', None, '', 1), (.012, '#dccba4', None, '', 1), (.060, '#8f2c1d', '#e0cfa6', 'losango', .056), (.012, '#dccba4', None, '', 1), (.034, '#2c4a69', '#cf9a36', 'onda', .044), (.075, '#2c4a69', None, '', 1), (.036, '#dccba4', '#2c4a69', 'xadrez', .030)],
          'clara': [(.130, '#d9caa6', None, '', 1), (.010, '#8f2c1d', None, '', 1), (.046, '#d9caa6', '#8f2c1d', 'losango', .060), (.010, '#8f2c1d', None, '', 1), (.120, '#d9caa6', None, '', 1), (.030, '#d9caa6', '#2c4a69', 'onda', .046)]}


# ------------------------------ the closed bed ------------------------------
def _cama(tam):
    L = []; k = 1. if PPM >= 1000 else .6; dois = (I4, ES); ZF = .932   # (the front posts' middle: the hide that hangs over the sill stays within the box)
    # the four posts: one carved face, four times round each
    c = des('poste'); wp, hp = .110, 1.560
    def fp(a, v, c=c):
        H, M = nt.le(c, a - .006, v - .030); on = passo(.028, .033, v) * passo(1.531, 1.526, v) * passo(.0065, .0090, np.minimum(a, wp - a)); e = np.minimum(np.minimum(a, wp - a), .004); z = wp / 2 - .0085 + H * on + (1 - on) * .0080 - .0035 * (1 - np.sqrt(np.clip(1 - (1 - e / .004) ** 2, 0, 1))); return np.stack([a - wp / 2, v, z], -1), _z({q: x * (on > .5) for q, x in M.items()}, a.shape)
    M0 = [T4(sx * .695, .0, z_, q * PI / 2) for sx in (1, -1) for z_ in (ZF, -.968) for q in range(4)]; L.append(talha_('poste', fp, wp, hp, c, 34, M0, 1, .010, .02, peso=.95))
    # the board under the opening, the rail over it that hands and knees have polished, the foot
    c = des('soleira'); fs = quadro(c, 1.280, .400, .030, moldura=AMAR); L.append(talha_('soleira', fs, 1.280, .400, c, 420, [T4(0, .058, ZF + .008)], 2, peso=1.12))
    L.append(pau('peitoril', 1.280, .046, .095, [T4(0, .478, ZF)], 2, .012, lambda q, a, b: -.004 * np.exp(-((a - .06) / .20) ** 2) * (q in 'YZ'), peso=.85)); L.append(pau('rodape', 1.280, .062, .070, [T4(0, .031, ZF + .007)], 2, .006, peso=.45))
    # the arched board over it
    n, m = int(LH * PPM), int(LW * PPM); X, Y = np.meshgrid((np.arange(m) + .5) / PPM - LW / 2, LH - (np.arange(n) + .5) / PPM); inside = (Y < _y_alto(X)) & (Y > _y_baixo(X)); D = f.distancia(inside, LW); c = des('verga'); on = passo(.030, .034, D); fi = np.sqrt(np.clip(1 - ((D - .0225) / .0062) ** 2, 0, 1)); H = np.where(D > 0, (c['h'] - .004) * on + (1 - on) * .0105 + fi * (.0005 + .0042 * np.abs(np.sin((X + Y) * 210)) ** .6), 0); Mv = {q: c[q] * (on > .5) for q in nt.MASC}; Mv['ouro'] = np.maximum(Mv['ouro'], (fi > .25) * 1.); Mv = cor_(Mv, PRETO, passo(.0032, .0020, np.abs(D - .0095)) * 1.)
    al, le = f.recorte(H.astype(F32), D, LW, LH, .040, 78, 26, .0013 if k == 1 else .003, False, _z(Mv, H.shape)); L.append(Peca('verga', zz(al), le, [T4(0, 1.380, ZF + .006)], id=2, gaiola=.028, peso=1.12)); L.append(Peca('verga-tras', zz(f.Malha(le.V * [1, 1, .0] + [0, 0, .0], le.tri()[:, ::-1])), f.Malha(le.V * [1, 1, 0], le.tri()[:, ::-1], uv=le.uv), [T4(0, 1.380, ZF + .006)], id=2, gaiola=.010, peso=.25))
    # the two doors, half drawn on their rails: the same pair for each bed, mirrored; an edge to take hold of
    wd, hd = .386, .970
    for nome, q in (('a', 'porta_a'), ('b', 'porta_b')):
        c = des(q); fd = quadro(c, wd, hd, .036, moldura=VERM if nome == 'a' else AMAR); V_ = [E @ T4(-.462, .468, ZF - .040) for E in dois]; L.append(talha_('porta-' + nome, fd, wd, hd, c, 400, V_, 1, peso=1.20, modelo='' if nome == 'a' else 'b', sombra=nome == 'a')); 
    L.append(pau('canto-porta', .030, hd, .036, [E @ T4(-.275, .468 + hd / 2, ZF - .036) for E in dois], 1, .008, lambda q, a, b: -.005 * np.exp(-((b if q in 'zZ' else a) / .055) ** 2), peso=.8)); L.append(pau('porta-tras', wd, hd, .006, [E @ T4(-.462, .468 + hd / 2, ZF - .042) for E in dois], 1, .0008, peso=.30, faces='z', g=.006))
    # the sides: broad boards tongued into one another between two rails, a painted running band under the eaves
    cf = des('faixa'); ws, hs = 1.830, 1.530
    def lado(a, v, c=cf):
        i = np.floor(a / ws * 5); x = (a / ws * 5 - i) * ws / 5; e = np.minimum(x, ws / 5 - x); P = np.stack([i * 3.1 + a * 6, v * .5, 0 * a], -1); z = -.004 * passo(.0060, .0005, e) + .0025 * np.sqrt(np.clip(1 - ((e - .014) / .0045) ** 2, 0, 1)) + (t.ruido(P, .06, 3, 2) - .5) * .0022; M = {}; tr = (v < .110) | (v > 1.490) | ((v > 1.290) & (v < 1.315)); z = np.where(tr, .013, z); H, B = nt.le(c, a, v - 1.340); f_ = (v > 1.340) & (v < 1.450); z = np.where(f_, .001 + H, np.where((v >= 1.315) & (v <= 1.490), .013, z)); [M.__setitem__(q, x_ * f_) for q, x_ in B.items()]; l = passo(.0030, .0018, np.abs(e - .026)) * (v > .135) * (v < 1.265); M = cor_(M, AMAR, l); z = z - .0008 * l; l = passo(.011, .010, np.abs(v - .055)); M = cor_(M, VERM, l * (v < .11)); return np.stack([a - ws / 2, v, z], -1), _z(M, a.shape)
    al = no.casca(lado, np.linspace(0, ws, int(ws * 640 * k)), np.linspace(0, hs, int(hs * 640 * k)), uv2); le = f.placa(ws, hs, 2, 2); le = f.Malha(le.V + [0, hs / 2, .006], le.tri(), uv=le.uv); L.append(Peca('lado', al, le, [E @ T4(.722, .035, 0, PI / 2) for E in dois] + [E @ T4(.690, .035, 0, -PI / 2) for E in dois], id=1, gaiola=.016, peso=.60))
    ff = f.placa(1.30, 1.16, 2, 2); L.append(Peca('fundo', no.casca(lambda a, v: (np.stack([a - .65, v - .58, -.004 * passo(.0060, .0005, np.abs(np.mod(a / .26, 1) - .5) * -.26 + .13)], -1), _z({}, a.shape)), np.linspace(0, 1.3, 400), np.linspace(0, 1.16, 60), uv2), f.Malha(ff.V, ff.tri(), uv=ff.uv), [T4(0, 1.02, -.950), T4(0, 1.02, -1.000, PI)], id=1, gaiola=.010, peso=.30))
    # the lid: boards, a moulded eave with a painted notch
    def beiral(q, a, b):
        if q in 'yY': return -.003 * passo(.004, .0005, np.abs(np.mod(b / .29, 1) - .5) * .29)
        s_ = np.mod(a / .052, 1); tri = (np.abs(s_ - .5) * 2 < .5 - b / .034) ; return -.003 * tri * (np.abs(b) < .017), cor_({}, AMAR, (tri & (np.abs(b) < .017)) * 1.)
    L.append(pau('tampa', 1.500, .046, 1.930, [T4(0, 1.583, -.057)], 3, .010, beiral, .0050 / k, peso=.50))
    # the heads that keep the sleepers: two in front, two behind
    a, l = cabeca(1., 1350); K = .315; Z_ = np.diag([1., 1, -1, 1]); L.append(Peca('fera', a, l, [E @ T4(.655, 1.722, .800, .04, .06, s=K) for E in dois], id=4, gaiola=.022, peso=.56))
    L.append(pau('capitel', .128, .040, .128, [T4(sx * .695, 1.574, z_) for sx in (1, -1) for z_ in (ZF, -.968)], 2, .012, peso=.6))
    C = [(0, 1.575, .925), (-.004, 1.640, .905), (-.018, 1.695, .840), (-.036, 1.728, .760)]; s = lambda n: f.redonda(n, .060, .056)
    def gola(n, m, rel):
        c_ = f.reparte(f.suave(C, 60), n); return f.varre(s(m), c_, np.interp(np.linspace(0, 1, n), [0, .5, 1], [.95, .98, .80]), up=(1, 0, 0), relevo=rel, tampas=False)
    hi = gola(260, 160, lambda U, V: -.0055 * np.mod(U / .020 + .55 * (np.abs(np.mod(V / .0595, 1) - .5) * 2) ** 2, 1) ** 1.5); lo = gola(6, 12, None); L.append(Peca('gola', zz(hi), f.fecha_normais(f.Malha(lo.V, lo.tri(), uv=lo.uv), 80), [E @ g @ T4(.690) for E in dois for g in (I4, Z_)], id=5, gaiola=.010, peso=.75))
    # what fills it before any cloth: the straw tick in its plaited mat
    def esteira(a, v, fino):
        x, y = a - .64, v; b = np.minimum(np.minimum(a, 1.28 - a), np.minimum(v, 1.86 - v)); z = .448 + .028 * passo(0, .05, b) - .06 * passo(.012, 0, b) + .008 * np.sin(x * 5 + 1) * np.sin(y * 4); q = np.floor(a / .030) + np.floor(v / .030); e = np.where(np.mod(q, 2) > 0, np.abs(np.mod(a / .0075, 1) - .5), np.abs(np.mod(v / .0075, 1) - .5)); z = z - fino * .0022 * (e > .36) - fino * .002 * (np.minimum(np.mod(a, .030), np.mod(v, .030)) < .002); return np.stack([x, z, .93 - y], -1), cor_({}, '#a08048', 1.) and _z(cor_({}, '#a98a50', .55 + .45 * (np.mod(q, 2) > 0)), a.shape)
    L.append(grelha(esteira, int(700 * k), int(900 * k), 1.28, 1.86, nome='esteira', id_=7, mu=8, mv=8, peso=.36))
    # ---- the clothes, apart: they need wool ----
    fo = lambda x, y: .010 * np.sin(x * 9 + 1.2 * np.sin(y * 5)) + .007 * np.sin(y * 13 + 2 * np.sin(x * 4)); corpo_ = lambda x, y: .030 * np.exp(-((np.abs(x) - .33) / .20) ** 2) * passo(-.8, -.2, y)
    def manta(cor):
        def fn(a, v, fino):
            x = a - .63; y = v - .52; b = np.minimum(np.minimum(a, 1.26 - a) / 1.0, 1.44 - v); z = .520 + fo(x, y) + corpo_(x, y) - .055 * passo(.045, 0, b); ru = np.exp(-((v - .06) / .035) ** 2); z = z + .040 * ru; r1 = np.sin((x * 1.0 + .35 * y) * 21 + 3 * np.sin(y * 3)) ** 3; z = z + .005 * r1 * passo(.0, .3, v); C = tecido(a, v + .02, BANDAS[cor]); z = z + fino * .0009 * np.sin(a / .0030 * TAU) * np.sin(v / .0030 * TAU); return np.stack([x, z, y], -1), pano_(a, v, C)
        return fn
    for c_ in ('vermelha', 'azul'): L.append(grelha(lambda a, v, fi_, g=manta(c_): g(a, v, fi_), int(620 * k), int(700 * k), 1.26, 1.44, 330, 'manta-' + c_, id_=6, mu=20, mv=18, modelo='r' + c_, peso=.66))
    def fronha(a, v, fino):   # (a pillow: its belly, its seam, the dent of a head)
        w, h = .58, .40; x, y = a / w * 2 - 1, v / h * 2 - 1; r = np.clip(1 - np.abs(x) ** 3.6, 0, 1) ** .5 * np.clip(1 - np.abs(y) ** 3.2, 0, 1) ** .5; z = .125 * r ** .75 - .040 * np.exp(-(x / .42) ** 2 - ((y + .05) / .5) ** 2) + .006 * np.sin(x * 9 + 4 * y) * r * (np.abs(x) > .45); C = tecido(a, v + .05, [(.15, '#dccfae', None, '', 1), (.012, '#8f2c1d', None, '', 1), (.05, '#dccfae', '#8f2c1d', 'losango', .048), (.012, '#8f2c1d', None, '', 1), (.25, '#dccfae', None, '', 1)]); return np.stack([a - w / 2, z + fino * .0007 * np.sin(a / .0034 * TAU) * np.sin(v / .0034 * TAU), h / 2 - v], -1), pano_(a, v, C)
    L.append(grelha(fronha, int(480 * k), int(330 * k), .58, .40, 130, 'fronha', [T4(sg * .315, .485, -.700, sg * .06, .30) for sg in (1, -1)], 6, mu=14, mv=10, modelo='r', peso=.85))
    def cortina(a, v, fino):
        z = .026 * (.5 + .5 * np.sin(a / .118 * TAU + .8 * np.sin(v * 3))) ** 1.4 * (.45 + .55 * passo(1.0, .55, v)); C = tecido(a * 1.18, v + .02, BANDAS['clara']); return np.stack([a - .64, v + .002 * np.sin(a / .118 * TAU), z + fino * .0008 * np.sin(a / .0032 * TAU) * np.sin(v / .0032 * TAU)], -1), pano_(a, v, C)
    L.append(grelha(cortina, int(700 * k), int(500 * k), 1.28, .98, 300, 'cortina', [T4(0, .560, -.935)], 6, mu=45, mv=5, modelo='r', peso=.55))
    al, le = no.pele([(.585, -.30), (.592, .0), (.590, .45), (.578, .78), (.555, .905), (.525, .975), (.44, .998), (.32, 1.002)], lambda s: .36 - .10 * passo(.52, .70, s) + .02 * np.sin(s * 14), (.085, .016, .022), max(k, .5), 11); le = f.fecha_normais(f.decima(f.Malha(le.V, le.tri(), uv=le.uv), 420, uv='mantem'), 110); L.append(Peca('urso', zz(al), le, [T4(.04)], id=8, gaiola=.034, peso=.62, modelo='r'))
    dens = f.empacota(L, tam, 5); print('  cama: %.0f pontos/m, %s' % (dens, {p.nome: len(p.leve.tri()) * len(p.vezes) for p in L}), flush=True); return L, f.grava(L, tam, MASC, ao_longe=.45, ao_perto=.035), dens


def leva(p, *n): return [q for q in p if q.nome in n]


def tinge(T, panos, peles=(), palha=(), s=0):
    """Everything painted: the oak and its paint, the beasts, the smoke of years, the hands' polish, the gold; then the cloth, the hides, the straw."""
    ou = np.maximum(no.pinta(T, .20, s), no.bicho(T)); mole = np.maximum(T.id(*panos, *peles, *palha), 0); T.suja('#160d07', .55, .10, (1 - .7 * ou) * (1 - mole), longe=.38); T.gasta(.5, 1.45, mask=1 - mole); T.poe(t.ouro(T, rug=.30), ou * (1 - mole)); M = T
    C = np.clip(np.stack([T['r'], T['g'], T['b']], -1) / np.maximum(T['pt'], .25)[..., None], 0, 1); n = t.ruido(T.P, .16, s + 5, 3)[..., None]; q = t.ruido(T.P, .004, s + 6, 2)[..., None]; sombra = 1 - .55 * T.fundo[..., None]
    if panos: T.poe((C * (.74 + .40 * n) * (.80 + .40 * q) * sombra, .93, 0., .0004), T.id(*panos))
    if palha: T.poe((C * (.70 + .5 * n) * (.6 + .8 * q) * sombra, .80, 0., .0004), T.id(*palha))
    return ou


@feito
def cama(tam=0):
    p, m, dens = assado('cama', lambda: _cama(tam or TAM or 2048)); T = t.Tela(m, dens); no.carvalhos(T, (2, 3)); L_ = T.id(3); T.cor = T.cor * (1 + .25 * L_[..., None])
    tinge(T, (6,), (8,), (7,), 11); T.poe(no.pelo(T, '#6e4c30', '#170c06', 41, .06), T.id(8)); tex = T.fim(ao=.95)
    fe, = leva(p, 'fera'); b = f.fecha_normais(f.decima(f.Malha(fe.leve.V, fe.leve.tri(), uv=fe.leve.uv), 480, uv='mantem'), 100); p = p + [SN(nome='atras', leve=b, longe=None, vezes=[np.diag([1., 1, -1, 1]) @ M for M in fe.vezes])]   # (the two that look at the wall: the same head, fewer cuts)
    pau_ = ('poste', 'soleira', 'peitoril', 'rodape', 'verga', 'verga-tras', 'canto-porta', 'porta-tras', 'lado', 'fundo', 'tampa', 'fera', 'atras', 'capitel', 'gola', 'esteira'); roupa = ('fronha', 'cortina', 'urso'); anc = dict(deita1=(-.33, .62, -.35), deita2=(.33, .62, -.35), beira=(0, .56, .90)); lo = lambda *n: f.lods(leva(p, *n))
    guarda('cama', {'cama-corte': dict(t=tex)}, {'cama-fechada': dict(lods=lo(*pau_, 'porta-a', 'manta-vermelha', *roupa), anc=anc), 'cama-fechada-2': dict(lods=lo(*pau_, 'porta-b', 'manta-azul', *roupa), anc=anc), 'cama-fechada-nua': dict(lods=lo(*pau_, 'porta-a'), anc=anc)})


if __name__ == '__main__': A.main()
