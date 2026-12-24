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
A = Atelie('nordico', grupo='corte', herois=('cama-corte',), Q={'fogo-corte': dict(a=34, n=26, o=26), 'cama-corte': dict(a=23, n=16, o=22), 'festa-corte': dict(a=36, n=30, o=36), 'miudos-corte': dict(a=32, n=23, o=28)}, relevo={'fogo-corte': .5, 'cama-corte': .6, 'festa-corte': .5, 'miudos-corte': .4}); feito, assado = A.feito, A.assado
def guarda(s, tex, modelos): A.guarda(s, tex, {n: dict(x, set=next(iter(tex))) for n, x in modelos.items()})   # (the picture's name in the pack is not the set's: the first file has its own 'cama')
TAM = int(os.environ.get('NOBRE_TAM', 0))      # (a draft's side; 0: each set's own)
PPM = 1000 if TAM in (0, 2048) else 600
FINO = 1 / PPM * 1.05                           # (the high one's step)
VERM, AMAR, AZUL, PRETO, LA, VERDE = '#8a2a1c', '#c8923c', '#2f4a66', COR['preto'], '#d6c7a4', '#48603c'
def torneado(p, n, quina=42): return f.torno_leve(p, n, quina=quina)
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


def volta(T, L, sobra):
    """A band drawn longer than its turn at both ends, cut to it: no ribbon ends at the joint."""
    c = T.campos(); m = c['h'].shape[1]; k = m / T.w; a, n = int(round(sobra * k)), int(round(L * k)); return {q: (x[:, a:a + n] if isinstance(x, np.ndarray) else x) for q, x in c.items()} | dict(w=L, roda=True)


def d_faixa(cores=(AMAR, LA), fundo=VERM, h=.110, L=.60):
    """A running band: one broad ribbon that waves, a beaded one round it, small leaves in the bays (it closes on itself)."""
    so = .10; T = nt.Talha(L + 2 * so, h, PPM, fundo_cor=fundo, alto=.012); x = np.linspace(-.05, L + 2 * so + .05, 320); n = 3
    for a, q, l, c, e in ((.27, 0, h * .135, cores[0], 'veio'), (.27, PI, h * .105, cores[1], 'perola')): T.fio(np.stack([x, h / 2 + a * h * np.sin((x - so) / L * TAU * n + q)], 1), l, c, e, liso=False)
    T.recheio = (.010, .0032, None); return volta(T, L, so)


def d_empena():
    """A bench's end: two serpents climbing, a ring in each loop, their heads side by side under the plank."""
    w, h = .340, .400; T = nt.Talha(w, h, PPM, fundo_cor=VERM, alto=.013); T.recheio = (.013, .0036, None); nt.corrente(T, w / 2, .150, h - .045, .092, 1.5, .021, (AMAR, LA), ('escama', 'perola'), .115, True)
    for s in (-1, 1): T.fio([(w / 2 + s * .020, .185), (w / 2 + s * .075, .150), (w / 2 + s * .118, .100), (w / 2 + s * .100, .055), (w / 2 + s * .128, .022)], np.array([.012, .016, .015, .012, .005]), AMAR if s > 0 else LA, 'veio')
    return T.campos()


def d_ombro():
    """The field of a stave cup and of a horn's collar: small serpents run round."""
    L, h, so = .36, .050, .045; T = nt.Talha(L + 2 * so, h, PPM * 2, fundo_cor=PRETO, alto=.004); x = np.linspace(-.02, L + 2 * so + .02, 260)
    for q, l, c, e in ((0, .0085, AMAR, 'veio'), (PI, .0070, VERM, 'perola')): T.fio(np.stack([x, h / 2 + .013 * np.sin((x - so) / L * TAU * 4 + q)], 1), l, c, e, liso=False)
    return volta(T, L, so)


DES = dict(porta_a=d_porta_a, porta_b=d_porta_b, soleira=d_soleira, verga=d_verga, poste=d_poste, faixa=d_faixa, empena=d_empena, ombro=d_ombro); _FEITO = {}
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
    return Peca(nome, f.caixa_alta(w, h, d, r, p, fn, 1500), f.caixa(w, h, d, r * 1.0, faces=faces), vezes, id=id_, gaiola=g, **k)   # (each face 4 × 4 points: cantos() takes its corners for afar)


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
    # the two doors, folded back along the bed's sides, each on its hinge behind its post (half shut they stood where a sleeper's feet lie: D-1094): the same pair for each bed, mirrored; an edge to take hold of
    wd, hd = .386, .970; DOBRA = T4(-.628, 0, .872, math.radians(82)) @ T4(.655, 0, -.900)
    for nome, q in (('a', 'porta_a'), ('b', 'porta_b')):
        c = des(q); fd = quadro(c, wd, hd, .036, moldura=VERM if nome == 'a' else AMAR); V_ = [E @ DOBRA @ T4(-.462, .468, ZF - .040) for E in dois]; L.append(talha_('porta-' + nome, fd, wd, hd, c, 400, V_, 1, peso=1.20, modelo='' if nome == 'a' else 'b', sombra=nome == 'a')); 
    L.append(pau('canto-porta', .030, hd, .036, [E @ DOBRA @ T4(-.275, .468 + hd / 2, ZF - .036) for E in dois], 1, .008, lambda q, a, b: -.005 * np.exp(-((b if q in 'zZ' else a) / .055) ** 2), peso=.8)); L.append(pau('porta-tras', wd, hd, .006, [E @ DOBRA @ T4(-.462, .468 + hd / 2, ZF - .042) for E in dois], 1, .0008, peso=.30, faces='z', g=.006))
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


def cantos(l):
    """A box from afar: of each face's 4 × 4 points its four corners, flat (its place in the picture the same)."""
    n = len(l.V) // 16; k = (np.arange(n)[:, None] * 16 + [0, 3, 12, 15]).ravel(); V, N, U = l.V[k], np.repeat(l.N[np.arange(n) * 16 + 5], 4, 0), l.uv[k]; q = np.arange(n)[:, None] * 4; T = np.concatenate([q + [0, 2, 3], q + [0, 3, 1]]); c = np.einsum('ij,ij->i', np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), N[T[:, 0]]) < 0; T[c] = T[c][:, ::-1]; return f.Malha(V, T, uv=U, N=N)


# From afar, by hand: a decimation cannot go under the seams of a picture, and crushes what it takes there.
def solido(l, quads, P):
    """Flat faces (four points each, counter-clockwise from outside) that wear the colour the piece has at P: a small square of its picture inside the triangle there."""
    T = l.tri(); c = l.V[T].mean(1); u_, v_ = l.uv[T[:, 1]] - l.uv[T[:, 0]], l.uv[T[:, 2]] - l.uv[T[:, 0]]; ar = np.abs(u_[:, 0] * v_[:, 1] - u_[:, 1] * v_[:, 0]) / 2; ok = ar >= np.median(ar) * .8; i = np.nonzero(ok)[0][np.linalg.norm(c[ok] - P, axis=1).argmin()]; e = .22 * math.sqrt(ar[i]); Q = np.asarray(quads, float)
    n = nrm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0])); U = l.uv[T[i]].mean(0) + e * np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]); k = np.arange(len(Q))[:, None] * 4; return f.Malha(Q.reshape(-1, 3), np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), uv=np.tile(U, (len(Q), 1)), N=np.repeat(n, 4, 0))


def prisma(a, b, tampas=True):
    """The faces between two rectangles of four points (each counter-clockwise seen from b's side), b in front."""
    a, b = [np.asarray(q, float) for q in (a, b)]; q = [(a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]) for i in range(4)]; return q + ([tuple(b), tuple(a[::-1])] if tampas else [])


def cabeca_longe(l):
    R = lambda x, y0, y1, z: [(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)]; H = [q for s in (1, -1) for q in prisma([(s * .10 + a * .035, .245 + b * .035, -.16) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(s * .09 + a * .040, .140 + b * .035, .38) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], False)]
    return f.junta([solido(l, prisma(R(.135, -.19, .17, -.07), R(.075, -.13, .06, .70)), v3(.13, .0, .12)), solido(l, H, v3(.10, .26, .0))])


def empena_longe(l):
    T = l.tri(); out = []; w, h = np.abs(l.V[:, 0]).max(), l.V[:, 1].max()
    for s in (1, -1):
        t_ = T[(l.V[T][:, :, 2] * s > 0).all(1)]; i = np.unique(t_[np.abs(l.V[t_][:, :, 2]).min(1) > .010]); M = np.linalg.lstsq(np.c_[l.V[i][:, :2], np.ones(len(i))], l.uv[i], rcond=None)[0]; z = s * .023; q = [[(-w * .98, 0), (-.085, 0), (-.060, .115), (-w * .86, .20)], [(.085, 0), (w * .98, 0), (w * .86, .20), (.060, .115)], [(-w * .86, .20), (-.060, .115), (.060, .115), (w * .86, .20)], [(-w * .86, .20), (w * .86, .20), (w * .97, h), (-w * .97, h)]]
        V = np.array([(x, y, z) for g in (q if s > 0 else [g[::-1] for g in q]) for x, y in g]); k = np.arange(4)[:, None] * 4; out.append(f.Malha(V, np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), uv=np.c_[V[:, :2], np.ones(16)] @ M, N=np.broadcast_to(np.float64([0, 0, s]), V.shape).copy()))
    B = [[(s * w * a, y0, -s * .023), (s * w * a, y0, s * .023), (s * w * b, y1, s * .023), (s * w * b, y1, -s * .023)][::-1] for s in (1, -1) for a, y0, b, y1 in ((.98, 0, .86, .20), (.86, .20, .97, h))]; return f.junta(out + [solido(l, B, v3(w, .2, 0))])


def anel_longe(l):
    R, h = np.abs(l.V[:, 0]).max() * .88, np.abs(l.V[:, 1]).max(); return solido(l, [[(-R, h, R), (R, h, R), (R, h, -R), (-R, h, -R)], [(-R, -h, -R), (R, -h, -R), (R, -h, R), (-R, -h, R)]], v3(0, h, R * .7))


VIVA = ('tabua', 'assento', 'peitoril', 'tampa', 'tabua-c', 'capitel')   # (the timbers seen from a hand's breadth keep their round arrises; the others are square from near too, the relief rounds them)
def niveis(ps, longe=None, frac=.20):
    """The two levels. From afar each piece is cut by itself, never through its neighbour: a box to its corners, the rest to longe[name] triangles (0: it goes) or to frac of them."""
    caixa_ = lambda l: l.N is not None and len(l.V) * 18 == len(l.tri()) * 16; perto = lambda p: cantos(p.leve) if p.nome not in VIVA and caixa_(p.leve) else p.leve
    a = f.lods([SN(leve=perto(p), vezes=p.vezes, longe=None) for p in ps], 40)[0]; b = []; longe = longe or {}
    for p in ps:
        n = longe.get(p.nome); t0 = len(p.leve.tri())
        if n == 0: continue
        if callable(n): l = n(p.leve)
        elif n is None and caixa_(p.leve): l = cantos(p.leve)
        else:
            n = n or max(8, int(t0 * frac)); l = p.leve if t0 <= n else f.fecha_normais(f.decima(f.Malha(p.leve.V, p.leve.tri(), uv=p.leve.uv), n, uv='mantem'), 80)
        b += [f.Malha(q.V, q.tri(), uv=q.uv, N=q.N) for q in (l.move(M) for M in p.vezes)]
    b = f.junta(b); return [a, (b.V, b.N, b.uv, b.tri())]


# ------------------------------ the boards of the feast, the benches, the loom ------------------------------
def velha(s, w, d, faca=1.):
    """A plank's top after a thousand suppers: hollowed, scored by knives, its arris nibbled, a wooden key let in across the joint."""
    rs = np.random.default_rng(s); C = [(rs.uniform(-w / 2, w / 2), rs.uniform(-d / 2, d / 2), rs.uniform(0, PI), rs.uniform(.03, .09)) for _ in range(int(30 * faca))]
    def fn(q, a, b):
        P = np.stack([a * .35, b, 0 * a + s], -1); z = -.0022 * t.ruido(P, .10, s, 3) - .0009 * passo(.55, .95, t.ruido(np.stack([a * .02, b, 0 * a + s], -1), .020, s + 1, 3))
        if q in 'YZ':
            for x, y, g, l in C: u_ = (a - x) * math.cos(g) + (b - y) * math.sin(g); v_ = -(a - x) * math.sin(g) + (b - y) * math.cos(g); z = z - .0013 * np.exp(-(v_ / .0011) ** 2) * (np.abs(u_) < l)
        return z
    return fn


def saia(nome, w, h, vezes, id_=1, **k):
    """An apron: the running band, once; its back plain."""
    c = des('faixa'); kx, ky = c['w'] / w, c['alt'] / h
    def fn(a, v, fino=1.):
        H, M = nt.le(c, a * kx, v * ky); b = np.minimum(v, h - v); on = passo(.006, .008, b); z = .010 + (H * .62 - .004) * on + (1 - on) * .004; return np.stack([a - w / 2, v, z], -1), _z({q: x * (on > .5) for q, x in M.items()}, a.shape)
    al = no.casca(fn, np.linspace(0, w, int(w / FINO)), np.linspace(0, h, int(h / FINO)), uv2); le = f.placa(w, h, 2, 2); le = f.Malha(le.V + [0, h / 2, .013], le.tri(), uv=le.uv); tr = f.caixa(w, h, .020, 0, faces='zy'); at = pau(nome + '-tras', w, h, .020, [M @ T4(0, h / 2, 0) for M in vezes], id_, .0008, faces='zyY', peso=.30, g=.006); return [Peca(nome, al, le, vezes, id=id_, gaiola=.012, **k), at]


def empena(nome, w, h, esp, vezes, **k):
    c = des('empena'); PP = PPM; n, m = int(h * PP), int(w * PP); X, Y = np.meshgrid((np.arange(m) + .5) / PP - w / 2, h - (np.arange(n) + .5) / PP); x = np.abs(X); me = w / 2 - .004 - .030 * np.sin(np.clip(Y / h, 0, 1) * PI) ** 2 - .012 * np.exp(-((Y - h * .30) / .02) ** 2)
    D = f.distancia((x < me) & ~((Y < .115) & (x < .085 * np.sqrt(np.clip(1 - (Y / .115) ** 2, 0, 1)) + .0)), w); H0, M = nt.le(c, X * c['w'] / w + c['w'] / 2, Y); on = passo(.013, .016, D); H = np.where(D > 0, H0 * on + (1 - on) * .0095 - .003 * np.exp(-((D - .006) / .0022) ** 2), 0); al, le = f.recorte(H.astype(F32), D, w, h, esp, 40, 11, .0013 if PP >= 1000 else .003, True, _z({q: z * (on > .5) for q, z in M.items()}, H.shape)); return Peca(nome, zz(al), le, vezes, id=2, gaiola=.016, **k)


NAU = ['.........................', '...........#.............', '......#####################'[:25], '......#+++##+++##+++#....', '......#+++##+++##+++#....', '......#+++##+++##+++#....', '......###############....', '...........#.............', '.##........#.........##..', '#.#..o.o.o.#.o.o.o...#.#.', '..##################.#...', '...##################....', '....################.....', '.........................']
def bordado(a, v, x0, y0, fio, cores):
    """A picture woven in: NAU's stitches from (x0, y0) up, over and over along the cloth. → (where, colour)."""
    G = np.array([[' .#+o'.index(q) for q in l.ljust(25, '.')] for l in NAU])[::-1]; i, j = np.floor((a - x0) / fio).astype(int) % 25, np.floor((v - y0) / fio).astype(int); ok = (j >= 0) & (j < len(G)); g = np.where(ok, G[np.clip(j, 0, len(G) - 1), i], 0); C = np.zeros((*a.shape, 3), F32)
    for k, c in ((2, cores[0]), (3, cores[1]), (4, cores[2])): C[g == k] = lin(c)
    return g > 1, C


def _festa(tam):
    L = []; k = 1. if PPM >= 1000 else .6; F_ = .0040 / k; giro = T4(ry=PI)
    # the table: three planks in two lengths, butted over the middle trestle; three trestles, a beast looking out of each end
    TB = [T4(sx * .750, .7275, (j - 1) * .2660) @ (giro if (sx > 0) ^ (j == 1) else I4) for j in range(3) for sx in (1, -1)]; L.append(pau('tabua', 1.498, .045, .2620, TB, 1, .009, velha(3, 1.5, .26), F_, peso=1.0)); X3 = (-1.17, 0, 1.17)
    CV = [T4(x) for x in X3]; L.append(pau('viga', .078, .072, .560, [M @ T4(0, .667, 0) for M in CV], 3, .012, None, F_, peso=.6)); a, l = cabeca(1., 410, .0085, .12); KB = .255; CB = [T4(0, .614, s_ * .165, 0 if s_ > 0 else PI, .06, s=KB) for s_ in (1, -1)]; L.append(Peca('fera', a, l, [M @ q for M in CV for q in CB], id=4, gaiola=.022, peso=.33))
    def ferida(q, a, b):   # (a leg: a painted sleeve between two cut rings, its zigzag, a tarred foot)
        z = -.0014 * t.ruido(np.stack([a, b * .3, 0 * a], -1), .04, 5, 3); on = (b > -.060) & (b < .150); an = sum(np.exp(-((b - y) / .0035) ** 2) for y in (-.066, .156, -.215)); zg = np.abs(np.mod(b / .035, 1) - .5) * 2 * .034 - .017; M = cor_({}, VERM, on * 1.); M = cor_(M, AMAR, on * (np.abs(a - zg) < .0042)); M = cor_(M, AMAR, ((np.abs(b + .066) < .010) | (np.abs(b - .156) < .010)) * 1.); return z - .0028 * an - .0012 * on * (np.abs(a - zg) < .0042), cor_(M, PRETO, passo(-.219, -.225, b))
    PN = [(sx, sz) for sx in (1, -1) for sz in (1, -1)]; perna = lambda sx, sz: T4(sx * .098, .333, sz * .202, 0, -sz * .16, sx * .205); L.append(pau('perna', .050, .676, .044, [M @ perna(*q) for M in CV for q in PN], 2, .009, ferida, F_, peso=.75)); L.append(pau('trava', .030, .046, .520, [M @ T4(sx * .126, .190, 0) for M in CV for sx in (1, -1)], 3, .006, lambda q, a, b: (0 * a, cor_({}, VERM, (np.abs(b if q in 'xX' else a) < 9) * 1.)), F_, peso=.5))
    sm = [T4(sx * (.585 + sj * .2620), .626, sz * .300, 0 if sz > 0 else PI) for sx in (1, -1) for sj in (.99, -.99) for sz in (1, -1)]; sb = lambda x0, n, w_, y, z: [T4(x0 + (i - (n - 1) / 2) * w_, y, sz * z, 0 if sz > 0 else PI) @ np.diag([w_ / .524, 1, 1, 1]) for i in range(n) for sz in (1, -1)]
    BF, BA = sb(0, 5, .560, .322, .138), sb(0, 2, .500, .322, .138); L += saia('saia', .524, .078, sm + BF + BA, peso=1.2)
    # put by, on the wall: the planks on edge, the beams and the legs at their foot, tied in a row
    en = [T4(M[0, 3], .137 + j * .2640, -.040 - .010 * j, 0, PI / 2 - .038) @ (giro if (M[0, 3] > 0) ^ (j == 1) else I4) for j, sx in ((j, sx) for j in range(3) for sx in (1, -1)) for M in (T4(sx * .750),)]; vg = [T4((i - 1) * .92, .112, .036, PI / 2) for i in range(3)]
    G = dict(tabua=en, viga=vg, fera=[M @ T4(0, -.046, s_ * .200, 0 if s_ > 0 else PI, .06, s=KB * .74) for M in vg for s_ in (1, -1)], perna=[T4((i - 1) * .92 + (.04 if j % 2 else -.04), .174 + .052 * (j // 2), .036 - .044 * (j % 2) - .010 * (j // 2), 0, 0, PI / 2) for i in range(3) for j in range(4)], saia=[T4((i - 2) * .56, .560, .008, 0, -.038) @ np.diag([.56 / .524, 1, 1, 1]) for i in range(5)])
    G['saia-tras'] = [M @ T4(0, .039, 0) for M in G['saia']]
    # the long bench, and the short one: the same ends (it is not in the oven: standing in the other's place, it shaded half its plank)
    PF = [T4(sx * .750, .424, 0) @ (giro if sx > 0 else I4) for sx in (1, -1)]; PB = [T4(0, .424, 0) @ np.diag([1.1 / 1.498, 1, 1, 1])]; L.append(pau('assento', 1.498, .052, .346, PF, 1, .012, velha(8, 1.5, .34, .4), F_, peso=1.0)); xe = lambda x: [T4(s_ * x, 0, 0, s_ * PI / 2) for s_ in (1, -1)]; L.append(empena('empena', .336, .400, .046, xe(1.430), peso=1.15)); L.append(pau('meio', .044, .400, .250, [T4(0, .200, 0)], 2, .008, None, F_, peso=.5))
    # ---- the loom: it leans on the wall, the web grows from the top down, the warp hangs taut by rings of baked clay
    inc = .335; TR = T4(0, 0, .285, 0, -inc); al_ = 1.560; L.append(pau('prumo', .074, al_, .058, [TR @ T4(s_ * .575, al_ / 2 + .01, 0) for s_ in (1, -1)], 2, .009, None, F_, peso=.62)); FB = [TR @ T4(s_ * .575, al_ - .014, .010, 0, inc - .1, s=.190) for s_ in (1, -1)]; [p for p in L if p.nome == 'fera'][0].vezes += FB
    def vara(nome, L0, r, y, z, n=8, peso=.6):
        C = [(0, -L0 / 2), (r, -L0 / 2), (r, L0 / 2), (0, L0 / 2)]; fi = f.torno(np.array([(0, -L0 / 2), (r * .8, -L0 / 2), (r, -L0 / 2 + r * .3)] + [(r, q) for q in np.linspace(-L0 / 2 + r * .4, L0 / 2 - r * .4, 200)] + [(r, L0 / 2 - r * .3), (r * .8, L0 / 2), (0, L0 / 2)]), 60, lambda U, V, A_, Y: -.0012 * t.ruido(np.stack([np.sin(A_) * r, Y * .3, np.cos(A_) * r], -1), .03, 3, 2)); return Peca(nome, zz(fi), torneado(C, n, 42), [TR @ T4(0, y, z, 0, 0, PI / 2)], id=3, gaiola=.006, peso=peso)
    L += [vara('rolo', 1.290, .036, 1.500, .060, 10), vara('lico', 1.180, .015, .880, .130, 6), vara('calca', 1.180, .017, .420, .055, 6)]; L.append(pau('gancho', .030, .034, .135, [TR @ T4(s_ * .575, .855, .078) for s_ in (1, -1)], 3, .006, None, F_, peso=.6))
    def teia(a, v, fino):   # (v from its last weft up to the beam)
        w, h = .96, .560; x = a - w / 2; borda = .010 * np.sin(x * 31) * passo(.03, 0, v); C = tecido(a, v + .055, [(.150, '#d9caa6', None, '', 1), (.012, '#8f2c1d', None, '', 1), (.050, '#2c4a69', '#d9caa6', 'losango', .053), (.012, '#8f2c1d', None, '', 1), (.030, '#d9caa6', '#cf9a36', 'onda', .044), (.105, '#8f2c1d', None, '', 1), (.030, '#d9caa6', '#2c4a69', 'xadrez', .030)]); on, B = bordado(a, v, .0, .000, .0068, ('#7a2316', '#cf9a36', '#2c4a69')); C = np.where((on & (v < .1))[..., None], B, C); z = .002 * np.sin(x * 24) + fino * .0009 * np.sin(v / .0034 * TAU) * np.sign(np.sin(a / .0068 * TAU)); return np.stack([x, v + borda, z], -1), pano_(a, v, C)
    WT = TR @ T4(0, .925, .098); L.append(grelha(teia, int(560 * k), int(330 * k), .96, .560, None, 'teia', [WT], 6, g=.010, mu=5, mv=3, peso=1.25)); L.append(grelha(teia, 120, 80, .96, .560, None, 'teia-tras', [WT @ T4(0, 0, -.006) @ np.diag([-1, 1, -1, 1.])], 6, g=.010, mu=3, mv=2, peso=.25))
    def urdume(a, v, fino): e = np.abs(np.mod(a / .0045, 1) - .5) * 2; C = np.broadcast_to(lin('#cdbd98'), (*a.shape, 3)) * (.55 + .45 * (e < .72))[..., None]; w_ = .0165; u_ = a / w_ - .5; z = .0045 * np.cos(u_ * PI) + fino * .0012 * np.cos(e * PI); return np.stack([u_ * w_ * (1 - .55 * passo(.20, .0, v)), v * 1.0, z], -1), pano_(a, v, C)
    nf_ = 24; xs = (np.arange(nf_) - (nf_ - 1) / 2) * .0400; fr = np.arange(nf_) % 2; UR = [WT @ T4(x, -.70 + .0, -.004 - .036 * q) @ T4(0, 0, 0, 0, .045 - .05 * q) for x, q in zip(xs, fr)]; L.append(grelha(urdume, 24, 400, .0165, .700, None, 'urdume', UR, 6, g=.008, mu=2, mv=3, peso=.9))
    pr = [(.014 + .019 * (1 - math.cos(a_)), .0175 * math.sin(a_)) for a_ in np.linspace(0, TAU, 40)]; al = f.torno(np.array(pr)[::-1], 90, lambda U, V, A_, Y: -.0022 * (np.abs(np.mod(A_ / TAU * 9, 1) - .5) < .10) * (np.abs(Y) > .012) + .0010 * t.ruido(np.stack([np.sin(A_), np.cos(A_), Y * 30], -1), .3, 5, 2)); al.marca(**dict(zip('rgb', lin('#9a6240'))), pt=1.); le = torneado(np.array([pr[i] for i in (0, 8, 16, 24, 32, 39)])[::-1], 9, 180); PS = [M @ T4(0, -.036, 0, PI / 2 * 0 + .25 * math.sin(i * 7), PI / 2) for i, M in enumerate(UR) if i % 1 == 0]; L.append(Peca('peso', zz(al), le, PS[::2] + PS[1::2], id=9, gaiola=.006, peso=.9))
    for p in L: p.modelo = {'assento': 'b', 'empena': 'b', 'meio': 'b'}.get(p.nome, 't' if p.nome in ('prumo', 'rolo', 'lico', 'calca', 'gancho', 'teia', 'teia-tras', 'urdume', 'peso') else 'm')   # (they stand in one place: each shaded by its own only)
    dens = f.empacota(L, tam, 5); print('  festa: %.0f pontos/m, %s' % (dens, {p.nome: (len(p.leve.tri()), len(p.vezes)) for p in L}), flush=True); P = {p.nome: p for p in L}; V = lambda n, a_, b_: SN(nome=n, leve=P[n].leve, longe=None, vezes=P[n].vezes[a_:b_]); W = lambda n, M: SN(nome=n, leve=P[n].leve, longe=None, vezes=M)
    st = P['saia-tras'].vezes; n0, n1 = len(sm), len(sm) + len(BF); M_ = {'mesa-cavalete': [V('tabua', 0, 6), V('viga', 0, 3), V('fera', 0, 6), V('perna', 0, 12), V('trava', 0, 6), V('saia', 0, n0), W('saia-tras', st[:n0])], 'mesa-cavalete-guardada': [W(n, q) for n, q in G.items()], 'banco-festa': [V('assento', 0, 2), V('empena', 0, 2), V('meio', 0, 1), V('saia', n0, n1), W('saia-tras', st[n0:n1])], 'banco': [W('assento', PB), W('empena', xe(.492)), V('saia', n1, 99), W('saia-tras', st[n1:])], 'tear': [V('fera', 6, 8)] + [W(n, P[n].vezes) for n in ('prumo', 'rolo', 'lico', 'calca', 'gancho', 'teia', 'teia-tras', 'urdume', 'peso')]}
    return L, f.grava(L, tam, MASC, ao_longe=.35, ao_perto=.03), dens, M_
# ------------------------------ the ale tub, and what goes on a board ------------------------------
def disco(r, y, n):
    """A flat round seen from above, its picture not pinched to a point."""
    a = np.arange(n) * TAU / n; V = np.concatenate([[(0, y, 0)], np.stack([np.sin(a) * r, 0 * a + y, np.cos(a) * r], 1)]); i = np.arange(n); m = f.Malha(V, np.stack([0 * i, i + 1, (i + 1) % n + 1], 1), uv=np.stack([V[:, 0], -V[:, 2]], 1) + [3., .5]); m.N = np.broadcast_to(np.float64([0, 1, 0]), V.shape).copy(); return m


def aduelas(A_, r, n, fundo=.0016):
    """Staves: a dark joint between each two, every one a little flat."""
    q = np.mod(A_ / TAU * n, 1) - .5; return -fundo * passo(.46, .50, np.abs(q)) - r * .10 * (TAU / n) ** 2 * (np.abs(q) * 2) ** 2 * .5


def vime(Y, A_, ys, l, r, n=26):
    """Hoops of split withy, two rods twisted: at the heights ys, l wide."""
    z = 0 * Y
    for y in ys: d = (Y - y) / l; e = np.sqrt(np.clip(1 - d ** 2, 0, 1)); z = np.maximum(z, r * e * (.72 + .28 * np.abs(np.cos((A_ * n + d * 1.4) / 2))))
    return z


def _miudos(tam):
    L = []; k = 1. if PPM >= 1000 else .6; F_ = .0022 / k
    # ---- the tub: staves, four hoops, a painted belt, a lid with its peg, a tap; two rockers that end in beasts bear it
    y0, y1 = .235, .830; RB = lambda y: .238 + .022 * np.sin(np.clip((y - y0) / (y1 - y0), 0, 1) * PI); ys = np.linspace(y0, y1, 420); c = des('faixa'); B0, B1 = .478, .588; giro_ = 2 * PI * .26 / 3
    def tonel(U, V, A_, Y):
        z = aduelas(A_, .25, 19); h = vime(Y, A_, (.262, .292, .440, .626, .770, .800), .0135, .0105); on = (Y > B0) & (Y < B1); H, M = nt.le(c, A_ * .26 * .6 * 3 / giro_ / 3, (Y - B0) * c['alt'] / (B1 - B0)); f_ = on * passo(.0, .004, np.minimum(Y - B0, B1 - Y)); z = z * (1 - f_) + (.003 + H * .55) * f_ + h; am = passo(.001, .004, h); return z, _z({**{q: x * (f_ > .5) for q, x in M.items()}, 'gasto': am}, U.shape)
    co = [y0, .30, .44, .533, .626, .765, y1]; hi = f.torno(np.stack([RB(ys), ys], 1), int(1500 * k), tonel); L.append(Peca('tonel', hi, torneado(np.array([(RB(y) + .003, y) for y in co]), 26, 60), id=1, gaiola=.014, peso=.80, modelo='b'))
    def tampa_(q, r_, ang): x = r_ * np.cos(ang); return -.0030 * passo(.0045, .0005, np.abs(np.mod(x / .098 + .5, 1) - .5) * .098)
    pt = np.array([(.240, .822), (.2455, .826), (.2465, .838), (.2430, .845)] + [(q, .846) for q in np.linspace(.238, .002, 90)]); hi = f.torno(pt, int(900 * k), lambda U, V, A_, Y: tampa_(0, np.broadcast_to(np.interp(V, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pt, axis=0), axis=1))]), pt[:, 0]), U.shape), A_)); lo_ = torneado(np.array([(.240, .822), (.2465, .832), (.2430, .8455)]), 26, 50); lo_ = f.junta([lo_, disco(.2430, .8455, 26)])
    L.append(Peca('tampo', hi, lo_, id=3, gaiola=.008, peso=.75, modelo='b')); L.append(pau('pega', .200, .034, .036, [T4(0, .866, -.02, .5)], 2, .010, lambda q, a, b: -.006 * np.exp(-(a / .05) ** 2) * (q in 'Yzy'), F_, peso=.8, modelo='b'))
    pi_ = [(.0, 0), (.017, 0), (.017, .045), (.013, .055), (.013, .085), (.022, .090), (.022, .108), (.0, .110)]; hi = f.torno(np.array([pi_[0]] + [q for a_, b_ in zip(pi_[1:-1], pi_[2:]) for q in np.stack([np.linspace(a_[0], b_[0], 12), np.linspace(a_[1], b_[1], 12)], 1)]), 60); L.append(Peca('torneira', hi, torneado(np.array(pi_), 8, 40), [T4(0, .325, .235, 0, PI / 2)], id=2, gaiola=.005, peso=.8, modelo='b')); L.append(pau('chave', .016, .060, .012, [T4(0, .352, .318)], 3, .004, None, F_, peso=.7, modelo='b'))
    L.append(pau('berco', .062, .072, .460, [T4(sx * .160, .190, 0) for sx in (1, -1)], 3, .012, None, F_, peso=.7, modelo='b')); L.append(pau('pe', .050, .172, .050, [T4(sx * .160, .088, sz * .170, 0, sz * .06, sx * -.05) for sx in (1, -1) for sz in (1, -1)], 3, .010, None, F_, peso=.6, modelo='b')); L.append(pau('liga', .300, .040, .034, [T4(0, .100, sz * .170) for sz in (1, -1)], 3, .007, None, F_, peso=.6, modelo='b'))
    a, l = cabeca(1., 520, .0085, .12); L.append(Peca('fera', a, l, [T4(sx * .160, .196, .205, 0, .05, s=.120) for sx in (1, -1)], id=4, gaiola=.022, peso=.30, modelo='b'))
    # the ladle, hung by its hook from the rim
    cc = [(.004, -.034), (.030, -.026), (.044, .0), (.046, .020), (.043, .021), (.040, .0), (.026, -.020), (.002, -.026)]; hi = f.torno(np.array([q for a_, b_ in zip(cc[:-1], cc[1:]) for q in np.stack([np.linspace(a_[0], b_[0], 14), np.linspace(a_[1], b_[1], 14)], 1)]), 120); CO = T4(.150, .640, .268, .50); L.append(Peca('concha', hi, torneado(np.array([cc[i] for i in (0, 1, 2, 3, 6, 7)]), 10, 75), [CO], id=5, gaiola=.006, peso=.9, modelo='b')); ca = f.suave(np.array([(0, .012, -.040), (0, .10, -.046), (0, .20, -.040), (0, .232, -.048), (0, .226, -.068), (0, .205, -.072)]), 60); s_ = lambda n: f.redonda(n, .009, .0065); hi, lo_ = f.varre(s_(24), f.reparte(ca, 160), up=(1, 0, 0)), f.varre(s_(5), f.reparte(ca, 9), up=(1, 0, 0)); L.append(Peca('cabo', zz(hi), f.fecha_normais(lo_, 80), [CO], id=5, gaiola=.004, peso=.8, modelo='b'))
    # ---- the horn: long, turned up at its point, two bronze mounts and a beast at the tip; it lies in a little cradle of wood
    C = f.reparte(f.suave(np.array([(-.150, .118, .0), (-.105, .098, .0), (-.045, .083, .0), (.025, .083, .0), (.085, .108, .0), (.126, .155, .0), (.140, .200, .0)]), 80), 260); s_ = np.linspace(0, 1, 260); R_ = .0312 * (1 - s_) ** .72 + .0055; T_ = lambda n, m, rel: f.varre(f.redonda(m), f.reparte(C, n), np.interp(np.linspace(0, 1, n), s_, R_), up=(0, 0, 1), relevo=rel, tampas=False); Lc = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
    hi = T_(420, 120, lambda U, V: .0016 * (t.ruido(np.stack([U * .8, np.cos(V) * .06, np.sin(V) * .06], -1), .05, 7, 4) - .5) - .0009 * np.abs(np.sin(U * 150 + 1.2 * np.sin(V * 2))) * passo(.5, .9, U / Lc)); lo_ = T_(13, 11, None); lo_.uv = lo_.uv * [1, .030]; L.append(Peca('corno', zz(hi), f.fecha_normais(lo_, 100), id=10, gaiola=.005, peso=2.0, modelo='h'))
    d0 = nrm(C[0] - C[3]); M0 = f.mat(rot_z(math.atan2(d0[1], d0[0]) - PI / 2), C[0]); b_ = [(.0365, -.050), (.0385, -.050), (.0400, -.046), (.0385, -.041), (.0382, -.008), (.0402, -.004), (.0410, .003), (.0385, .006), (.0355, .004), (.0325, -.012), (.0150, -.050)]; co_ = des('ombro')
    def boca(U, V, A_, Y): on = (Y > -.039) & (Y < -.010) & (V < .06); H, M = nt.le(co_, A_ / TAU * .36, np.clip((Y + .039) / .029, 0, 1) * .050); return H * .45 * on, _z({'ouro': 1. * (V < .062)}, U.shape)
    fino_ = lambda P, n: np.array([q for a_, b2 in zip(P[:-1], P[1:]) for q in np.stack([np.linspace(a_[0], b2[0], n), np.linspace(a_[1], b2[1], n)], 1)[:-1]] + [P[-1]]); L.append(Peca('bocal', f.torno(fino_(b_, 14), 260, boca), torneado(np.array([b_[i] for i in (0, 2, 3, 4, 6, 8, 9, 10)]), 14, 60), [M0], id=11, gaiola=.005, peso=2.2, modelo='h'))
    d1 = nrm(C[-1] - C[-6]); M1 = f.mat(rot_z(math.atan2(d1[1], d1[0]) - PI / 2), C[-1]); pp = [(.0065, -.030), (.0085, -.030), (.0088, -.024), (.0068, -.020), (.0066, -.004), (.0095, .001), (.0100, .009), (.0060, .016), (.0001, .018)]; hi = f.torno(fino_(pp, 8), 90); hi.marca(ouro=1.); L.append(Peca('ponta', hi, torneado(np.array([pp[i] for i in (0, 2, 3, 4, 6, 8)]), 8, 60), [M1], id=11, gaiola=.004, peso=1.8, modelo='h'))
    for nm, x, y in (('a', -.078, .052), ('b', .058, .058)): L.append(pau('forca-' + nm, .014, y - .0, .076, [T4(x, .012 + y / 2, 0)], 2, .004, lambda q, a, b, y=y: -.010 * np.exp(-(b / .018) ** 2) * (q == 'Y'), .0012, peso=1.2, modelo='h'))
    L.append(pau('base-h', .220, .016, .082, [T4(-.010, .008, 0)], 2, .005, lambda q, a, b: -.0016 * (np.abs(np.mod(a / .014 + b / .014, 1) - .5) < .12) * (q in 'Zz'), .0011, peso=1.2, modelo='h'))
    # ---- the tankard: ten staves, two withies, a handle grown in one of them, a painted belt burnt round it
    rc = lambda y: .0560 - .0115 * y / .165; yy = np.linspace(0, .165, 200); po = np.concatenate([np.stack([np.linspace(.002, rc(0), 12), 0 * np.arange(12)], 1), np.stack([rc(yy), yy], 1)[1:], [(rc(.165) - .002, .1675), (rc(.165) - .006, .1665)], np.stack([rc(yy[::-1]) - .0075, yy[::-1]], 1)[2:-14:3], np.stack([np.linspace(rc(.01) - .009, .002, 12), 0 * np.arange(12) + .012], 1)])
    def cane(U, V, A_, Y): fo = V < .235; y = np.broadcast_to(Y, U.shape); z = aduelas(A_, .055, 10, .0009); h = vime(y, A_, (.024, .036, .128, .140), .0062, .0040, 20) * fo; on = fo * (y > .056) * (y < .106); H, M = nt.le(co_, A_ / TAU * .36, y - .056); f_ = on * 1.; return z * (1 - f_) + h + (H * .5) * f_, _z({**{q: x * (f_ > .5) for q, x in M.items()}, 'gasto': passo(.0005, .002, h)}, U.shape)
    lc = np.array([(.002, 0), (rc(0) + .001, 0), (rc(.03) + .003, .030), (rc(.134) + .003, .134), (rc(.165), .1665), (rc(.165) - .0070, .1665), (rc(.01) - .008, .012), (.002, .012)]); L.append(Peca('caneco', f.torno(po, 420, cane), torneado(lc, 22, 42), id=1, gaiola=.006, peso=2.0, modelo='c')); ca = f.suave(np.array([(.048, .138, 0), (.080, .143, 0), (.099, .122, 0), (.099, .078, 0), (.084, .044, 0), (.052, .036, 0)]), 50); s_ = lambda n: f.redonda(n, .0068, .0095); hi, lo_ = f.varre(s_(30), f.reparte(ca, 160), up=(0, 0, 1), relevo=lambda U, V: -.0010 * np.abs(np.sin(U * 90)) ** 6), f.varre(s_(7), f.reparte(ca, 13), up=(0, 0, 1), tampas=False); L.append(Peca('asa', zz(hi), f.fecha_normais(lo_, 80), id=3, gaiola=.004, peso=1.6, modelo='c'))
    # ---- the trencher: turned, its rim cut with a cord; and the carving board, a beast's head for its handle, a gutter round it
    pp = [(.002, 0), (.078, 0), (.108, .012), (.1295, .0225), (.1300, .0255), (.1270, .0262), (.1080, .0215), (.0980, .0135), (.0850, .0105), (.002, .0100)]
    def pra(U, V, A_, Y): q = np.interp(V, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(pp), axis=0), axis=1))]), np.array(pp)[:, 0]) * (V > .13); a_ = (q > .110) & (q < .126); z = -.0011 * np.abs(np.sin(A_ * 36 + q * 160)) ** 3 * a_ - .0004 * np.abs(np.sin(q * 900)) * (q < .098) * (q > 0); X_, Z_ = q * np.sin(A_), q * np.cos(A_); cu = sum(np.exp(-((X_ * math.cos(g) + Z_ * math.sin(g) - o) / .0006) ** 2) * (np.abs(-X_ * math.sin(g) + Z_ * math.cos(g) - o2) < .035) for g, o, o2 in ((.3, .02, .01), (.5, -.03, 0), (1.2, .01, -.02), (.2, .045, .02), (2.1, -.01, .02), (2.4, .03, -.01))) * (q > 0) * (q < .084); return z - .0007 * cu, cor_(cor_(_z({}, U.shape) | {}, VERM, a_ * 1.), AMAR, a_ * (np.abs(np.mod(A_ / TAU * 30, 1) - .5) * 2 * .013 > np.abs(q - .118) + .0025) * 1.)
    lo_ = torneado(np.array([pp[i] for i in (0, 1, 4, 6, 8)]), 30, 38); lo_ = f.junta([lo_, disco(.0850, .0104, 30)]); L.append(Peca('prato', zz(f.torno(fino_(pp, 26), 420, pra)), lo_, id=5, gaiola=.005, peso=1.5, modelo='p'))
    def tab(q, a, b):
        z = 0 * a
        if q == 'Y': d = np.minimum(.250 - np.abs(a), .150 - np.abs(b)); z = -.0045 * np.exp(-((d - .024) / .0050) ** 2) + velha(31, .44, .24, 1.2)(q, a, b) * (d > .032)
        if q in 'Zz': z = -.0022 * (np.abs(np.mod(a / .026, 1) - .5) * 2 > .55 + np.abs(b) / .03)
        return z
    L.append(pau('tabua-c', .500, .030, .300, [T4(-.055, .021, 0)], 5, .008, tab, .0014 / k, peso=1.0, modelo='t')); L.append(pau('pes-t', .030, .012, .250, [T4(-.055 + sx * .19, .006, 0) for sx in (1, -1)], 3, .003, None, .003, peso=.5, modelo='t')); a, l = cabeca(1., 420, .0085, .06, chifre=False); L.append(Peca('fera-t', a, l, [T4(.200, .034, 0, PI / 2, 0, s=.115)], id=4, gaiola=.022, peso=.22, modelo='t'))
    L = [q if q.alta.A.keys() >= set(MASC) else (zz(q.alta), q)[1] for q in L]; dens = f.empacota(L, tam, 4); print('  miudos: %.0f pontos/m, %s' % (dens, {p.nome: (len(p.leve.tri()), len(p.vezes)) for p in L}), flush=True); return L, f.grava(L, tam, MASC, ao_longe=.12, ao_perto=.02), dens


def leva(p, *n): return [q for q in p if q.nome in n]


def tinge(T, panos, peles=(), palha=(), s=0, rubra=None):
    """Everything painted: the oak and its paint, the beasts, the smoke of years, the hands' polish, the gold; then the cloth, the hides, the straw."""
    if rubra: n = t.ruido(T.P, .02, s + 7, 3)[..., None]; T.poe((lin('#9a2f1e') * (.62 + .6 * n) * (1 - .5 * T.fundo[..., None]), .48, 0., .0002), T.id(rubra) * (1 - .55 * T.aresta))   # (the small beasts: red skulls, or they are lost among the oak)
    ou = np.maximum(no.pinta(T, .20, s), no.bicho(T)); mole = np.maximum(T.id(*panos, *peles, *palha), 0); T.suja('#160d07', .55, .10, (1 - .7 * ou) * (1 - mole), longe=.38); T.gasta(.5, 1.45, mask=1 - mole); T.poe(t.ouro(T, rug=.30), ou * (1 - mole)); M = T
    C = np.clip(np.stack([T['r'], T['g'], T['b']], -1) / np.maximum(T['pt'], .25)[..., None], 0, 1); n = t.ruido(T.P, .16, s + 5, 3)[..., None]; q = t.ruido(T.P, .004, s + 6, 2)[..., None]; sombra = 1 - .55 * T.fundo[..., None]
    if panos: T.poe((C * (.74 + .40 * n) * (.80 + .40 * q) * sombra, .93, 0., .0004), T.id(*panos))
    if palha: T.poe((C * (.70 + .5 * n) * (.6 + .8 * q) * sombra, .80, 0., .0004), T.id(*palha))
    return ou


def faixas(m, dens, pinta, n=8, b=8):
    """A picture painted in n strips, a few points over each edge: every matter is told by the place in metres, so the strips meet exactly — and the hand holds an eighth of it at a time."""
    H = m['id'].shape[0]; out = []
    for i in range(n):
        y0, y1 = H * i // n, H * (i + 1) // n; a, c = max(0, y0 - b), min(H, y1 + b); q = pinta(t.Tela({k: v[a:c] for k, v in m.items()}, dens)); out.append([x[y0 - a:y1 - a].astype(np.float32) for x in q])
    return tuple(np.concatenate(x) for x in zip(*out))


@feito
def cama(tam=0):
    p, m, dens = assado('cama', lambda: _cama(tam or TAM or 2048))

    def pinta(T):
        no.carvalhos(T, (2, 3)); T.alt = T.alt * .5; T.cor = T.cor * (1 + .25 * T.id(3)[..., None]); tinge(T, (6,), (8,), (7,), 11); T.poe(no.pelo(T, '#94683f', '#1c0f07', 41, .05), T.id(8)); return T.fim(ao=.95)
    tex = faixas(m, dens, pinta)
    fe, = leva(p, 'fera'); b = f.fecha_normais(f.decima(f.Malha(fe.leve.V, fe.leve.tri(), uv=fe.leve.uv), 400, uv='mantem'), 100); p = p + [SN(nome='atras', leve=b, longe=None, vezes=[np.diag([1., 1, -1, 1]) @ M for M in fe.vezes])]   # (the two that look at the wall: the same head, fewer cuts)
    pau_ = ('poste', 'soleira', 'peitoril', 'rodape', 'verga', 'verga-tras', 'canto-porta', 'porta-tras', 'lado', 'fundo', 'tampa', 'fera', 'atras', 'capitel', 'gola', 'esteira'); roupa = ('fronha', 'cortina', 'urso'); lo = lambda *n: niveis(leva(p, *n), {'fera': 340, 'atras': cabeca_longe, 'soleira': 90, 'verga': 90, 'verga-tras': 30, 'gola': 14, 'manta-vermelha': 60, 'manta-azul': 60, 'cortina': 60, 'urso': 80, 'porta-a': 70, 'porta-b': 70, 'fronha': 24, 'esteira': 24, 'poste': 8, 'capitel': 0, 'canto-porta': 0}); anc = dict(deita1=(-.33, .62, -.35), deita2=(.33, .62, -.35), beira=(0, .56, .90))
    q = next(x for x in p if x.nome == 'verga-tras'); q.leve = f.fecha_normais(f.decima(f.Malha(q.leve.V, q.leve.tri(), uv=q.leve.uv), 90, uv='mantem'), 80)   # (its flat back)
    # (the box and its straw; the wool and the fur apart, on the same foot, in two colours: laid only where the people has them, D-1094. 'porta-b', the green serpents, is in the picture too: a second box weighs 256 KB)
    guarda('cama', {'cama-corte': dict(t=tex)}, {'cama-fechada': dict(lods=lo(*pau_, 'porta-a'), anc=anc), **{'cama-roupa' + k: dict(lods=lo(c, *roupa)) for k, c in (('', 'manta-vermelha'), ('-2', 'manta-azul'))}})


@feito
def festa(tam=0):
    p, m, dens, M_ = assado('festa', lambda: _festa(tam or (TAM or 2048))); T = t.Tela(m, dens); no.carvalhos(T, (1, ), (3,)); T.alt = T.alt * .35; c = T.id(1) * (1 - passo(.05, .30, T['pt'])); T.cor = T.cor * (1 + .50 * c[..., None]); T.rug = T.rug - .10 * c   # (the tops: pale with scrubbing, polished by sleeves)
    tinge(T, (6,), (), (9,), 23, 4); tex = T.fim(ao=.95); tex = no.meia(tex) if tex[0].shape[0] > 1024 else tex; lg = {'fera': cabeca_longe, 'urdume': 2, 'peso': anel_longe, 'rolo': 16, 'lico': 8, 'calca': 0, 'gancho': 0, 'trava': 0, 'empena': empena_longe, 'saia-tras': 0, 'teia': 4, 'teia-tras': 2}
    anc = {'mesa-cavalete': dict(apoio1=(0, .750, 0, 2.90, .72)), 'banco-festa': dict(assento=(0, .450, 0)), 'banco': dict(assento=(0, .450, 0)), 'tear': dict(gancho1=(.575, .87, .16), teia=(0, 1.10, .02)), 'mesa-cavalete-guardada': {}}
    guarda('festa', {'festa-corte': dict(t=tex)}, {n: dict(lods=niveis(q, lg), anc=anc[n]) for n, q in M_.items()})


@feito
def miudos(tam=0):
    p, m, dens = assado('miudos', lambda: _miudos(tam or (TAM or 2048))); T = t.Tela(m, dens); no.carvalhos(T, (3, 5), ()); cl = T.id(5) * 1.; T.alt = T.alt * .3; T.poe(t.madeira(T, (1, 0, 0), '#b98a55', '#7a4f28', esc=.0030, rug=.50, s=63), cl); T.alt = T.alt * (1 - .8 * cl); T.poe(t.madeira(T, (0, 1, 0), '#c79a5c', '#7d5630', esc=.004, rug=.55, s=61), T['gasto'] * .9)   # (what touches food is maple, scrubbed; the withies, peeled)
    tinge(T, (), (), (), 37, 4); n = t.ruido(T.P * [1, 1, 1], .030, 71, 4)[..., None]; x = t.passo(-.12, .10, T.P[..., 0:1] + .06 * (n - .5)); ch = t.mist(t.lin('#cdb58a') * (.75 + .5 * n), t.lin('#2a1a12') * (.7 + .7 * n), x[..., 0]); T.poe((ch, .24, 0., 0.), T.id(10)); T.poe(t.bronze(T, rug=.28, quanto=.40, s=5), T.id(11)); T.suja('#1c120a', .5, .05, T.id(10, 11), longe=.1); tex = T.fim(ao=.95); tex = no.meia(tex) if tex[0].shape[0] > 1024 else tex
    L_ = lambda q: [x for x in p if x.modelo == q]; lg = dict(tonel=80, tampo=52, pega=0, torneira=0, chave=0, liga=0, fera=cabeca_longe, concha=0, cabo=0, corno=44, bocal=26, ponta=6, caneco=52, asa=14, prato=40, **{'forca-a': 6, 'forca-b': 6, 'pes-t': 0, 'fera-t': cabeca_longe})
    guarda('miudos', {'miudos-corte': dict(t=tex)}, {n: dict(lods=niveis(L_(q), lg), anc=a) for n, q, a in (('barril', 'b', dict(apoio1=(0, .850, .09, .20, .12), torneira=(0, .32, .345))), ('chifre', 'h', {}), ('caneca', 'c', {}), ('prato', 'p', dict(apoio1=(0, .011, 0, .16, .16))), ('tabua-carne', 't', dict(apoio1=(-.055, .036, 0, .42, .22))))})



# ------------------------------ by the feast's fire ------------------------------
def _fogo(tam):
    """What serves the hall: the cauldron on its chain over the long fire, the stave pail, the rack the horns stand in — all of them empty."""
    L = []; k = .6; F_ = .0036; fino_ = lambda P, n: np.array([q for a_, b2 in zip(P[:-1], P[1:]) for q in np.stack([np.linspace(a_[0], b2[0], n), np.linspace(a_[1], b2[1], n)], 1)[:-1]] + [P[-1]])
    # ---- the cauldron: beaten sheets, a row of rivets at each seam, a thick rim turned out, two eared plates, the bail and its hook
    B = f.suave(np.array([(.004, .000, 0), (.120, .012, 0), (.235, .062, 0), (.318, .160, 0), (.340, .265, 0), (.318, .345, 0), (.302, .385, 0)]), 60)[:, :2]; fora = [tuple(q) for q in B]; aba = [(.318, .400), (.340, .412), (.345, .424), (.332, .430), (.300, .420), (.288, .400)]; dentro = [(.292, .385), (.322, .330), (.328, .262), (.300, .165), (.225, .078), (.115, .028), (.004, .016)]
    def panela(U, V, A_, Y):
        lado = V < 1.02; reb = 0 * Y + 0 * A_
        for y in (.150, .325): reb = np.maximum(reb, np.sqrt(np.clip(1 - ((Y - y) / .0075) ** 2 - ((np.mod(A_ / TAU * 40, 1) - .5) * TAU / 40 * .33 / .0075) ** 2, 0, 1)))
        g = t.ruido(np.stack([np.sin(A_) * .33, Y + 0 * A_, np.cos(A_) * .33], -1).astype(F32), .045, 81, 3) - .5; return (reb * .0045 + .0010 * passo(.140, .143, Y) + .0010 * passo(.337, .334, Y)) * lado + g * .0060, _z({'gasto': reb * lado}, U.shape)
    pf = np.array(fora + aba + dentro); L.append(Peca('panela', f.torno(np.concatenate([fino_([tuple(q) for q in B], 6), fino_(aba, 8)[:], fino_(dentro, 14)]), 520, panela), torneado(np.array([fora[i] for i in (0, 12, 24, 34, 44, 52, 59)] + [aba[1], aba[3], aba[5]] + dentro[1:]), 30, 50), id=1, gaiola=.012, peso=1.0, modelo='c'))
    ar = lambda n: np.stack([np.cos(np.linspace(0, PI, n)) * .322, .440 + np.sin(np.linspace(0, PI, n)) * .345, 0 * np.linspace(0, 1, n)], 1); q_ = lambda n, r: f.redonda(n, r)
    def barra(nm, C, r, n0, n1, m0, peso=.7, mod='c', vezes=None, fecha=False): hi, lo_ = f.varre(q_(18, r), f.reparte(C, n0), up=(0, 0, 1), fecha=fecha), f.varre(q_(m0, r), f.reparte(C, n1), up=(0, 0, 1), fecha=fecha); L.append(Peca(nm, zz(hi), f.fecha_normais(lo_, 80), vezes or [I4], id=2, gaiola=.004, peso=peso, modelo=mod))
    barra('arco', ar(120), .0095, 200, 17, 6); L.append(pau('orelha', .020, .115, .062, [T4(sx * .322, .405, 0) for sx in (1, -1)], 2, .006, None, F_, peso=.7, modelo='c'))
    a = np.linspace(-.35 * PI, 1.25 * PI, 60); barra('gancho', np.concatenate([np.stack([np.cos(a) * -.030, .797 + np.sin(a) * -.030, 0 * a], 1), [(.0, .860, 0), (0, .930, 0)]]), .0085, 120, 12, 5)
    # ---- a metre of its chain: long links, each turned a quarter from the one before
    a = np.linspace(0, TAU, 80, endpoint=False); elo = np.stack([np.cos(a) * .020, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .75 * .062, 0 * a], 1); barra('elo', elo, .0062, 90, 8, 4, 1.0, 'e', [T4(0, .05 + i * .10, 0, PI / 2 * (i % 2)) for i in range(10)], True)
    # ---- the pail: staves of pine, three withies, two of them longer for the bail
    y1 = .300; R = lambda y: .142 + .030 * y / y1; yy = np.linspace(0, y1, 160); pr = np.concatenate([fino_([(.002, 0), (R(0), 0)], 14), np.stack([R(yy), yy], 1)[1:], [(R(y1) - .003, y1 + .003), (R(y1) - .012, y1 + .003)], fino_([(R(y1) - .015, y1), (R(.03) - .014, .030), (.002, .030)], 30)])
    def balde(U, V, A_, Y): fo = V < .455; h = vime(Y, A_, (.040, .150, .262), .0125, .0085, 22) * fo; return aduelas(A_, .16, 13, .0022) + h, _z({'gasto': passo(.001, .004, h)}, U.shape)
    L.append(Peca('balde', f.torno(pr, 520, balde), torneado(np.array([(.002, 0), (R(0) + .002, 0), (R(.150) + .004, .150), (R(y1) + .002, y1 + .003), (R(y1) - .014, y1 + .003), (R(.03) - .014, .030), (.002, .030)]), 24, 42), id=5, gaiola=.010, peso=1.1, modelo='b'))
    L.append(pau('aba', .016, .105, .060, [T4(sx * (R(y1) - .006), y1 + .030, 0) for sx in (1, -1)], 5, .006, lambda q, a, b: -.006 * (np.hypot(a, b - .022) < .010) * (q in 'xX'), F_, peso=.8, modelo='b')); b_ = np.linspace(0, PI, 60); barra('alca', np.stack([np.cos(b_) * (R(y1) + .012), y1 + .052 + np.sin(b_) * .155, 0 * b_], 1), .0085, 120, 13, 6, .9, 'b'); L[-1].id = 3
    # ---- the rack: two boards on a foot, a rail with six hollows where a horn's belly rests, a lower one for its point
    def calha(p_): return lambda q, a, b: -.030 * passo(.046, .030, np.abs(np.mod(a / .130, 1) - .5) * .130) * (q == 'Y') * (np.abs(a) < .39) + velha(41, .8, .06, .6)(q, a, b)
    L.append(pau('pe-r', .040, .860, .150, [T4(sx * .415, .445, 0) for sx in (1, -1)], 3, .010, lambda q, a, b: velha(43, .86, .15, .8)(q, a, b) - .0050 * (np.abs(np.abs(a if q in 'zZ' else b) - .052) < .004) * (q in 'xX'), F_, peso=.7, modelo='r')); L.append(pau('base-r', .062, .050, .340, [T4(sx * .415, .025, 0) for sx in (1, -1)], 3, .012, None, F_, peso=.6, modelo='r'))
    L.append(pau('calha', .800, .055, .110, [T4(0, .800, 0), T4(0, .330, 0)], 3, .010, calha(0), F_, peso=.9, modelo='r')); a, l = cabeca(1., 420, .0085, .12); L.append(Peca('fera-r', a, l, [T4(sx * .415, .860, 0, sx * PI / 2, .12, s=.150) for sx in (1, -1)], id=4, gaiola=.022, peso=.45, modelo='r'))
    L = [q if q.alta.A.keys() >= set(MASC) else (zz(q.alta), q)[1] for q in L]; dens = f.empacota(L, tam, 3); print('  fogo: %.0f pontos/m, %s' % (dens, {p.nome: (len(p.leve.tri()), len(p.vezes)) for p in L}), flush=True); return L, f.grava(L, tam, MASC, ao_longe=.12, ao_perto=.02), dens


@feito
def fogo(tam=0):
    p, m, dens = assado('fogo', lambda: _fogo(tam or (TAM or 1024))); T = t.Tela(m, dens); no.carvalhos(T, (3,), ()); T.poe(t.madeira(T, (0, 1, 0), '#b98d58', '#7a5530', esc=.0045, rug=.62, s=83), T.id(5) * 1.); T.poe(t.madeira(T, (0, 1, 0), '#c79a5c', '#7d5630', esc=.004, rug=.55, s=61), T.id(5) * T['gasto'] * .9); tinge(T, (), (), (), 47, 4)
    fe = T.id(1, 2); T.poe(t.ferro(T, (.155, .145, .135), .50, 7), fe); n = t.ruido(T.P, .09, 85, 3); T.cor = t.mist(T.cor, T.cor * np.float32((.42, .40, .38)), T.id(1) * passo(.34, .08, T.P[..., 1]) * (.6 + .5 * n)); a = passo(.25, 1.25, T.aresta) * fe; T.cor = t.mist(T.cor, np.float32((.44, .41, .38)), a * .7); T.rug = t.mist(T.rug, .30 + 0 * T.rug, a)   # (soot under it, the rim and the rivets rubbed bright)
    L_ = lambda q: [x for x in p if x.modelo == q]; lg = {'panela': 150, 'arco': 34, 'orelha': 0, 'gancho': 0, 'elo': 8, 'balde': 60, 'aba': 0, 'alca': 16, 'pe-r': 12, 'base-r': 12, 'calha': 12, 'fera-r': cabeca_longe}
    guarda('fogo', {'fogo-corte': dict(t=no.meia(T.fim(ao=.95)))}, {n: dict(lods=niveis(L_(q), lg), anc=a) for n, q, a in (('caldeirao', 'c', dict(gancho1=(0, .930, 0), nicho1=(0, .030, 0, .52, .34, .52))), ('corrente', 'e', {}), ('balde', 'b', dict(nicho1=(0, .032, 0, .24, .24, .24))), ('porta-cornos', 'r', {'gancho%d' % (i + 1): ((i - 2.5) * .130, .800, 0) for i in range(6)}))})


if __name__ == '__main__': A.main()
