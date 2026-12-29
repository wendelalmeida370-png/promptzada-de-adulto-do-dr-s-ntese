# bens_armas: the arms of each people, in the pack every people shares (js/nobre-bens-armas.js, its group «armas»; D-1105b) — the shields with their
# painted faces, the helmets, the spears, the swords, the bow, the club. Each the twin of an arm of the hands' catalogue (it:escudo.bronze…), and in up to
# three shapes laid one on another: the arm as wood, hide and leather make it; '-cor', what is painted or dyed in the people's colour (neutral: the game
# lays the colour over it); '-m', what is of metal (neutral: the metal is the arm's own), or '-r', the same in rawhide where the people has no metal for it.
# Beasts, waves, feathers, a thunderbolt: nothing written, no sign.
# A shield stands on its foot at 0, its back at z = 0, its face to +Z; a helmet sits at 0, its brow to +Z; a spear stands on its foot, a sword on its pommel, a club on its
# butt, a bow on its lower tip, all along Y and broad along Z, as the catalogue's do. Where a peg holds a thing is its anchor «pende», where a post does, «copa».
#   python povos/bens_armas.py escudos ver   |   python povos/bens_armas.py pacote          (the drafts: NOBRE_RASCUNHO)
import functools, math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
from scipy import ndimage as nd
import bens as B, forma as f, motivos as mo, tinta as t
from banca import Des, T, FINO, TAM, assa
from forma import ESPELHO, TAU, junta, le_img, passo
from atelie import Atelie
from bens import RNG
from bens_casa import F32, corda, fora, liso, n_, via
from bens_mesa import I, rd
from scipy.interpolate import PchipInterpolator as PchipI

A = Atelie('bens', Q0=dict(a=56, n=58, o=70), grupo='armas'); feito = A.feito; PI = math.pi
gau = lambda d, w: np.exp(-(d / w) ** 2)
dom = lambda d, r: np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))   # (a small dome r wide)
SAI = lambda x=0, y=0, z=0: T(x, y, z, 0, PI / 2)             # (a turned thing laid to look out: its axis to +Z)


# ------------------------------ a face, an edge ------------------------------
ys = lambda h, n, y0=0.0: y0 + h / 2 * (1 - np.cos(np.linspace(0, PI, n)))   # (heights, closer together at both ends: a round shape keeps its round)
ss = lambda n: np.sin(np.linspace(-1, 1, n) * PI / 2)
nf = lambda m: max(9, int(m / .00118 / FINO))
def roda(R, cy=None): c = R if cy is None else cy; return lambda y: np.sqrt(np.clip(R * R - (np.asarray(y, float) - c) ** 2, 0, None))
def cont(w, y): y = np.asarray(y, float); return np.concatenate([np.stack([w(y), y], 1), np.stack([-w(y), y], 1)[-2 if w(y[-1:])[0] < 1e-9 else -1:0 if w(y[:1])[0] < 1e-9 else None:-1]])   # (the outline, from the foot up the right side, over and down)
def face(w, y, s, z, D=None, cy=0.0, rel=None):
    """A shield's face: w(y) half as wide as it is there, s the steps across, z(x, y) how far out; its drawing D read flat, its middle at cy."""
    y, s = np.asarray(y, float), np.asarray(s, float); S, Y = np.meshgrid(s, y, indexing='ij'); X = S * w(y)[None]; d, M = D.le(X, Y - cy) if D is not None else (0 * X, {})
    if rel is not None: d = d + rel(X, Y)
    return f.limpa(f.grade(np.stack([X, Y, z(X, Y) + d], -1), uv=np.stack([X, Y], -1), A={k: q.ravel() for k, q in M.items()}))
def tira(C, sec, n, m=None, z=None, rel=None, fecha=True, partes=1):
    """A strip along the line C: sec its section [(how far in from the line, how far out)], over the surface z(x, y); its picture unrolled, in so many parts. n steps along,
    m across (None: the section's own corners); n None: the line's own points, its corners mitred. rel(s, v, x, y) → metres, or (metres, {mask}): s along the line, v along the section."""
    c = np.concatenate([C, C[:1]]) if fecha else np.asarray(C, float); c = c if n is None else f.reparte(c, n + 1); g = f.nrm(np.diff(c, axis=0)); a, e = (np.concatenate([g[-1:], g]), np.concatenate([g, g[:1]])) if fecha else (np.concatenate([g[:1], g]), np.concatenate([g, g[-1:]])); g = f.nrm(a + e); N = np.stack([-g[:, 1], g[:, 0]], 1) / np.maximum((g * a).sum(1), .5)[:, None]; n = len(c) - 1; s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; q = np.asarray(sec, float); v = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    if m: q = liso(q, m); v = np.linspace(0, v[-1], m)
    X, Y = (c[:, None, i] + N[:, None, i] * q[:, 0] for i in (0, 1)); S, V = np.meshgrid(s, v, indexing='ij'); d, M = 0, {}
    if rel is not None:
        d = rel(S, V, X, Y)
        if isinstance(d, tuple): d, M = d
    P = np.stack([X, Y, np.broadcast_to(q[:, 1] + (z(X, Y) if z else 0) + d, X.shape)], -1); U = np.stack([S, V], -1); L = []
    if m and fecha: return f.grade(P[:-1], fecha_u=True, uv=U[:-1], A={i: np.broadcast_to(j, S.shape)[:-1].ravel() for i, j in M.items()})   # (the sculpted one is a ring with no ends: at an end the wear took the last row for an edge, and a pale stitch crossed the painted band)
    cortes = [int(np.argmin(np.abs(s - s[-1] * k / partes))) for k in range(partes + 1)]
    for k in range(partes): a, e = cortes[k], cortes[k + 1] + 1; L.append(f.grade(P[a:e], uv=U[a:e] - [s[a], 0] + [0, k * (v[-1] + .02)], A={i: np.broadcast_to(j, S.shape)[a:e].ravel() for i, j in M.items()}))
    return L[0] if partes == 1 else junta(*L)
def coord(D, cy=0.0):   # (metres of each point of a drawing: x from its middle, y from its middle + cy)
    Y, X = np.mgrid[0:D.F.ny, 0:D.F.nx].astype(F32); return (X + .5) / D.F.px - D.w / 2, D.h / 2 - (Y + .5) / D.F.py + cy
comprido = lambda C: float(np.hypot(*np.diff(np.concatenate([C, C[:1]]), axis=0).T).sum())
def beira(D, C, cy=0.0):
    """How far each point of a drawing is from the outline C, and where along it."""
    from scipy.spatial import cKDTree
    c = f.reparte(np.concatenate([C, C[:1]]), 5001); x, y = coord(D, cy); d, i = cKDTree(c[:-1]).query(np.stack([x.ravel(), y.ravel()], 1)); L = np.hypot(*np.diff(c, axis=0).T).sum(); return d.reshape(x.shape).astype(F32), (i.reshape(x.shape) / 5000 * L).astype(F32), L
def raio_(P): q = np.asarray(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; return lambda v: np.interp(v, s, q[:, 0])   # (how far from its axis a turned thing is, v along its profile: what is beaten into a boss closes up at its pole)
def costas(b, n, w, y, z=.004, m=2):
    """Its back: boards, that only the wall sees; bent with the shield where it is a bent one (z a function; m steps across: a flat one behind a bent face showed over its head, L-2340b)."""
    zf = z if callable(z) else (lambda x, y_: 0 * x + z); g = lambda k, m_: (lambda q: (setattr(q, 'F', q.F[:, ::-1]), q)[1])(face(w, y(k), np.linspace(-1, 1, m_), zf)); return b.poe(n, g(30, 24), g(13, m), id=10, gaiola=.006, peso=.16)
def par(b, n, al, le, peso, **k):
    """A part in metal, and the same in rawhide."""
    b.poe(n + '-m', al.copia(), le.copia(), id=6, peso=peso, **k); b.poe(n + '-r', al, le, id=7, peso=peso * .7, **k)


# ------------------------------ what is drawn on them ------------------------------
# (a drawing is read twice: by the sculptor, for its relief, and by the painter, at the very place of each point of the picture — a graver's line a
# millimetre wide would be lost between two points of the sculpture)
uma = functools.lru_cache(None); NITIDO = {}
def nitido(m):
    for k, le in NITIDO.items():
        q = m['id'] == k
        if q.any(): P = m['P'][q].astype(np.float64); M = le(P[:, 0], P[:, 1]); [m[n].__setitem__(q, np.broadcast_to(np.asarray(M.get(n, 0), F32), (len(P),))) for n in MASC]
    return m
def lido(d, cy): return lambda x, y: d().le(x, y - cy)[1]
def pelo(D, ang, seed, n=9, p=.0015):
    """Short hair lying along ang (radians, a picture): noise drawn out along it. 0..1"""
    r = RNG(seed).random((D.F.ny, D.F.nx), F32); Y, X = np.mgrid[0:D.F.ny, 0:D.F.nx].astype(F32); dx, dy = np.cos(ang) * p * D.F.px, -np.sin(ang) * p * D.F.py; ac = sum(nd.map_coordinates(r, [Y + dy * k, X + dx * k], order=1, mode='wrap') for k in range(-n, n + 1)); return np.clip(.5 + (ac - ac.mean()) / ac.std() * .24, 0, 1)
def malhado(D, x, y, seed, esc, quanto, hair):
    """A beast's dapples: great ones with round hems, a few small ones by them, the hem lost among the hairs."""
    n = rd(x, y * .92, 0 * x + seed * .37, esc, seed, 2) + .30 * rd(x, y, 0 * x + 3 + seed, esc * .42, seed + 3, 2) + .035 * (hair - .5); q = np.quantile(n, 1 - quanto); return passo(q - .006, q + .010, n).astype(F32)
def tranca_(s, v, L, n, yc, a, w):
    """The plait: how high it stands (0..1) at s along a band L long and v across."""
    k = TAU * n / L; h = np.zeros(np.broadcast(s, v).shape)
    for q in (0, PI): c = np.cos(k * s + q); d = (v - yc - a * np.sin(k * s + q)) / np.sqrt(1 + (a * k * c) ** 2); h = np.maximum(h, dom(d, w) * (.66 + .34 * c))
    return np.maximum(h, .55 * dom(np.hypot((s * 2 * n / L + .5) % 1 * L / n / 2 - L / n / 4, v - yc), w * .55))
contas_ = lambda s, v, p, yc, r: dom(np.hypot((s / p) % 1 * p - p / 2, v - yc), r)
def penas_(x, y, dx, dy):
    """Small feathers laid like tiles, their ends down: → (how high, their rib, how near its end, which)."""
    best = np.full(x.shape, -9.0); rib, fim, qual = (np.zeros(x.shape) for _ in range(3)); f0 = np.floor(y / dy)
    for k in (1, 0, -1):   # (the row over it, its own, the one under)
        r = f0 + k; ax = x / dx + .5 * (r % 2); i = np.floor(ax); u = (ax - i - .5) * 2; topo = (r + 1) * dy; v = (topo - y) / (dy * 1.9); e = 1.0 - .34 * np.abs(u) ** 2.2; d = (e - v) * dy * 1.9; ok = (d > 0) & (v > -.6); h = .0011 * v + .0007 * np.sqrt(np.clip(d / .0030, 0, 1)) - .0004 * u * u + r * 1e-6; m = ok & (h + .0012 * k > best)
        best = np.where(m, h + .0012 * k, best); rib = np.where(m, gau(u, .10), rib); fim = np.where(m, np.clip(v / np.maximum(e, .1), 0, 1), fim); qual = np.where(m, ((i * 7.31 + r * 3.17) % 1), qual)
    return np.where(best > -8, best, 0), rib, fim, qual
def pena_leve(L, w, curva, arco, ts):
    """The light one of forma.pena: at so many places along it."""
    tt = np.asarray(ts, float); T_, S = np.meshgrid(tt, (-1.0, 0.0, 1.0), indexing='ij'); la = np.sqrt(np.clip(1 - (np.clip(tt - .80, 0, 1) / .20) ** 2, 0, 1)) * (.55 + .45 * passo(0, .35, tt)); g = f.grade(np.stack([S * la[:, None] * w / 2 + curva * L * T_ ** 2, T_ * L * (1 - .15 * abs(curva)), -arco * L * T_ ** 2 + w * (.17 * (S == 0) - .13 * S ** 2) * la[:, None]], -1), vira=True); g.uv = g.V[:, :2].copy(); return g
def tinta_(D, m, nome, alto=.00035, larg=.0016): return D.poe(np.asarray(m, F32), alto, nome, larg)


# ------------------------------ the Greeks' ------------------------------
@uma
def d_grego():
    q = .394; D = Des(2 * q, 2 * q, 2300); x, y = coord(D); r = np.hypot(x, y)
    meio = lambda fn: D.m(lambda c, p: (c.translate(q, q), fn(c, p)))
    corpo = mo.curva([(.262, -.052), (.222, .004), (.165, .055), (.080, .094), (-.015, .098), (-.105, .060), (-.172, -.012), (-.204, -.092)], 30); larg = lambda t_: float(np.interp(t_, [0, .055, .085, .125, .20, .34, .48, .64, .80, .92, 1], [.007, .017, .021, .058, .086, .112, .110, .078, .042, .022, .020]))
    def bicho(c, p):
        c.drawPath(mo.fita(corpo, larg), p)
        c.drawPath(mo.via(np.concatenate([mo.bez((.030, .140), (.012, .178), (-.020, .200), (-.062, .212)), mo.bez((-.062, .212), (-.044, .180), (-.046, .158), (-.060, .126))]), True), p)
        c.drawPath(mo.via(np.concatenate([mo.bez((.118, .040), (.112, -.004), (.088, -.040), (.040, -.062)), mo.bez((.040, -.062), (.050, -.026), (.056, .000), (.060, .044))]), True), p)
        for P_, W_ in (([(-.200, -.080), (-.232, -.098), (-.268, -.094), (-.300, -.064)], [.018, .038, .034, .002]), ([(-.203, -.084), (-.208, -.120), (-.194, -.154), (-.158, -.182)], [.018, .038, .034, .002])): c.drawPath(mo.fita(mo.curva(P_, 14), W_), p)
    mar = passo(-.168, -.171, y) * (r < q); on = D.m(lambda c, p: mo.onda(c, p, 2 * q, q - .172, q - .108, 10)); preto = np.clip(meio(bicho) + mar + on, 0, 1) * (r < .366); tinta_(D, preto, 'preto', .0005)
    N_ = lambda k, d: corpo + np.stack([-np.gradient(corpo, axis=0)[:, 1], np.gradient(corpo, axis=0)[:, 0]], 1) / np.maximum(np.hypot(*np.gradient(corpo, axis=0).T)[:, None], 1e-9) * np.array([larg(q_) * k + d for q_ in np.linspace(0, 1, len(corpo))])[:, None]
    def risco(c, p):   # (what the graver cut out of the black: the belly's line, the gill, the eye, the fins' ribs)
        n = len(corpo); c.drawPath(mo.via(N_(.17, 0)[int(n * .13):int(n * .93)]), mo.traca(p, .0042)); c.drawPath(mo.via(N_(.30, 0)[int(n * .20):int(n * .80)]), mo.traca(p, .0022)); g = corpo[int(n * .235)]; c.drawPath(mo.via(mo.bez((g[0] + .010, g[1] + .034), (g[0] - .012, g[1] + .016), (g[0] - .012, g[1] - .006), (g[0] + .006, g[1] - .024))), mo.traca(p, .0036))
        for k in range(4): c.drawPath(mo.via([(.020 - .017 * k, .148 + .003 * k), (-.018 - .010 * k, .184 + .004 * k)]), mo.traca(p, .0018)); c.drawPath(mo.via([(.108 - .013 * k, .026 - .002 * k), (.084 - .010 * k, -.018 - .008 * k)]), mo.traca(p, .0018))
        c.drawPath(mo.via(mo.curva([(.255, -.047), (.214, .003), (.176, .034)], 12)), mo.traca(p, .0022))
    olho = lambda R_: (lambda c, p: mo.disco(c, p, .186, .049, R_)); linha = lambda R_, e: passo(e, e * .6, np.abs(r - R_)); agua = D.m(lambda c, p: [mo.agua(c, p, 2 * q, q - .190 - .052 * k, q - .190 - .052 * (k + 1), 9 + k, 1, .0044 - .0004 * k) for k in range(4)])
    claro = np.clip(meio(risco) + np.clip(meio(olho(.0115)) - meio(olho(.0085)), 0, 1) + meio(olho(.0036)) + agua * mar * (r < .352), 0, 1); tinta_(D, claro, 'claro', -.0003); tinta_(D, linha(.3725, .0042), 'claro', .0003); tinta_(D, passo(.3800, .3812, r), 'preto', .0003)
    D.F.z += .0007 * rd(x, y, 0 * x, .07, 3, 3) + .00012 * rd(x, y, 0 * x, .004, 7); D.M['tom'] = np.clip(.5 + 1.2 * rd(x, y, 0 * x, .09, 5, 3), 0, 1)
    return D
NITIDO[1] = lido(d_grego, .44)
def grego(b):
    """The aspis: a deep bowl of wood under painted hide, a dolphin leaping from a dark sea; its broad rim plaited."""
    R, q = .44, .394; w = roda(q, R); z = lambda x, y: .019 + .082 * np.sqrt(np.clip(1 - (x * x + (y - R) ** 2) / (q * 1.010) ** 2, 0, 1)); D = d_grego()
    b.poe('aspis-campo', face(w, ys(2 * q, nf(2 * q * 1.4), R - q), ss(nf(2 * q * 1.2)), z, D, R), f.fecha_normais(face(w, ys(2 * q, 17, R - q), ss(10), z), 80), id=1, gaiola=.0105, peso=1.0)
    K = 10; arc = lambda n: np.stack([np.sin(np.linspace(-PI / K, PI / K, n)) * R, R - np.cos(np.linspace(-PI / K, PI / K, n)) * R], 1); sec = [(.0004, .0), (.0, .0130), (.0018, .0185), (.0070, .0222), (.0400, .0238), (.0465, .0215), (.0490, .0150)]; L = TAU * R / K
    rel = lambda s, v, X, Y: (.0030 * tranca_(s, v, L, 3, .0400, .0092, .0046) + .0013 * contas_(s, v, L / 24, .0245, .0032) + .0011 * contas_(s, v, L / 24, .0555, .0030) - .0006 * (gau(v - .0282, .0007) + gau(v - .0518, .0007)), dict(tom=np.clip(.5 + 1.2 * rd(X, Y, v, .06, 3, 2), 0, 1)))
    V = [T(0, R, 0, 0, 0, TAU * k / K) @ T(0, -R, 0) for k in range(K)]; par(b, 'aspis-aro', tira(arc(400), sec, nf(L), nf(.075), rel=rel, fecha=False), f.fecha_normais(tira(arc(400), [sec[i] for i in (0, 1, 3, 4, 6)], 3, fecha=False), 66), 1.05, gaiola=.0060)
    costas(b, 'aspis-costas', roda(R), lambda n: ys(2 * R, n)); b.monta('escudo-grego', ('aspis-costas', I), lod=0); b.monta('escudo-grego-cor', ('aspis-campo', I), lod=96); b.monta('escudo-grego-m', ('aspis-aro-m', *V), lod=100); b.monta('escudo-grego-r', ('aspis-aro-r', *V), lod=100); b.perto['escudo-grego-cor'] = [((.06, .50, .1), .40, 20, 8)]


# ------------------------------ the Nile's ------------------------------
EGI = dict(H=.98, W=.27, yo=.70, y0=.405, hb=.118)
def w_egi(y): y = np.asarray(y, float); H, W, yo = EGI['H'], EGI['W'], EGI['yo']; return np.where(y > yo, W * np.sqrt(np.clip(1 - ((y - yo) / (H - yo)) ** 2, 0, 1)), W * (.945 + .055 * y / yo)) - .030 * (1 - np.sqrt(np.clip(1 - np.clip(1 - y / .030, 0, 1) ** 2, 0, 1)))
def y_egi(n, m): return np.r_[np.linspace(0, .030, max(3, n // 9))[:-1], np.linspace(.030, .70, n)[:-1], .70 + .28 * np.sin(np.linspace(0, PI / 2, m))]
@uma
def d_egipcio():
    H, w = EGI['H'], w_egi; C = cont(w, y_egi(60, 90)); D = Des(.54, H, 2100); x, y = coord(D, H / 2); d, s, L = beira(D, C, H / 2); dentro = np.abs(x) < w(y)
    ha = pelo(D, -PI / 2 + x * 2.4 + .5 * rd(x, y, 0 * x, .20, 3, 2), 5); ma = malhado(D, x, y, 11, .23, .40, ha); D.F.z += .0011 * (ha - .5) + .0016 * rd(x, y, 0 * x, .10, 6, 2); D.M['mancha'] = ma; D.M['pelo'] = ha
    be = passo(.0245, .0238, d) * dentro; D.F.z += be * (.0024 * np.clip(np.sin(np.clip(d / .024, 0, 1) * PI), 0, 1) ** .4 + .0006); po = passo(.0010, .0006, np.abs(d - .0188)) * (np.abs((s / .0105) % 1 - .5) < .31); D.F.z += .0010 * po; D.cor(be.astype(F32), 'couro'); D.M['ponto'] = po.astype(F32); D.M['tom'] = np.clip(.5 + 1.2 * rd(x, y, 0 * x, .07, 5, 3), 0, 1); return D
@uma
def d_petalas():   # (the band: petals of the river's lily between two lines)
    hb = EGI['hb']; Db = Des(.50, hb, 2300); xb, yb = coord(Db); n = 9; pet = Db.m(lambda c, p: [c.drawPath(mo.fita([((k + .5) * .50 / n, .020), ((k + .5) * .50 / n, .052), ((k + .5) * .50 / n, .100)], [.012, .034, .002]), p) for k in range(-1, n + 1)]); mio = Db.m(lambda c, p: [c.drawPath(mo.fita([((k + .5) * .50 / n, .022), ((k + .5) * .50 / n, .046), ((k + .5) * .50 / n, .078)], [.004, .015, .001]), p) for k in range(-1, n + 1)]); vao = Db.m(lambda c, p: [c.drawPath(mo.fita([(k * .50 / n, .060), (k * .50 / n, .084), (k * .50 / n, .1005)], [.002, .017, .017]), p) for k in range(n + 1)])
    tinta_(Db, pet, 'claro', .0005); tinta_(Db, mio, 'preto', .0002); tinta_(Db, vao, 'preto', .0002); tinta_(Db, np.maximum(gau(yb + .0445, .0028) > .5, gau(yb - .0465, .0028) > .5) * 1.0, 'preto', .0003); tinta_(Db, np.maximum(gau(yb + .0500, .0022) > .5, gau(yb - .0520, .0022) > .5) * 1.0, 'claro', .0003); Db.M['tom'] = np.clip(.5 + 1.2 * rd(xb, yb, 0 * xb, .06, 9, 3), 0, 1); Db.F.z += .0005 * rd(xb, yb, 0 * xb, .03, 4, 3); return Db
NITIDO[3] = lido(d_egipcio, EGI['H'] / 2); NITIDO[12] = lido(d_petalas, EGI['y0'] + EGI['hb'] / 2)
def egipcio(b):
    """A tall board round at its head under a dappled cow's hide, bound at its edge with leather; across it a painted band of petals, over that a round plate with its studs."""
    H, W, yo, y0, hb = (EGI[k] for k in ('H', 'W', 'yo', 'y0', 'hb')); w = w_egi; z = lambda x, y: .012 + .034 * np.clip(1 - (x / .272) ** 2, 0, 1); D, Db = d_egipcio(), d_petalas()
    b.poe('alto-couro', face(w, y_egi(nf(yo), nf(.42)), np.linspace(-1, 1, nf(2 * W)), z, D, H / 2), f.fecha_normais(face(w, np.r_[0, .012, .030, .36, yo, yo + (H - yo) * np.sin(np.linspace(0, PI / 2, 9))[1:]], np.linspace(-1, 1, 6), z), 80), id=3, gaiola=.0085, peso=.92)
    def fa(ny, xs, det): X, Y = np.meshgrid(xs, np.linspace(0, hb, ny), indexing='ij'); d, M = Db.le(X, Y - hb / 2) if det else (0, {}); return f.grade(np.stack([X, Y + y0, z(X, Y) + .0022 + d], -1), uv=np.stack([X, Y], -1), A={k: q.ravel() for k, q in M.items()})
    b.poe('alto-faixa', fa(nf(hb), np.linspace(-.2465, .2465, nf(.493)), True), f.fecha_normais(fa(2, np.array([-.2465, -.1589, -.0530, .0530, .1589, .2465]), False), 80), id=12, gaiola=.0050, peso=1.05)
    P = [(.0585, .0), (.0580, .0026), (.0520, .0042), (.0470, .0040), (.0440, .0062), (.0300, .0128), (.0140, .0160), (.0, .0168)]; rr = raio_(P); rel = lambda u, v, a, y_: (.0012 * dom((np.abs((a * 16 / TAU) % 1 - .5) * TAU / 16 * .0495), .0040) * gau(v - .0095, .0035) + .0004 * rd(np.sin(a) * rr(v), v, np.cos(a) * rr(v), .012, 4, 2), dict(tom=np.clip(.5 + 1.2 * rd(np.sin(a) * rr(v), v, np.cos(a) * rr(v), .03, 5, 2), 0, 1)))
    par(b, 'alto-umbo', f.torno(liso(P, n_(340, 60)), n_(620, 90), rel), f.torneado([P[i] for i in (0, 1, 3, 5, 7)], 14, quina=80), 1.0, gaiola=.0045); cr = f.torno(liso([(.0092, .0), (.0088, .0030), (.0060, .0064), (.0, .0076)], n_(60, 14)), n_(110, 24), lambda u, v, a, y_: (0 * v, dict(tom=0 * v + .55))); par(b, 'alto-cravo', cr, f.torneado([(.0094, .0), (.0072, .0058), (.0, .0078)], 8, quina=85), 1.0, gaiola=.0030)
    yu = .735; zu = z(0, yu) + .0004; cra = [SAI(sx * .205, yv, float(z(.205, yv)) - .0004) for sx in (1, -1) for yv in (.125, .315, .610)] + [SAI(math.sin(k) * .108, yu + math.cos(k) * .108, float(z(math.sin(k) * .108, 0)) - .0004) for k in np.arange(8) * TAU / 8 + TAU / 16]
    # (the leather goes round its edge, a finger thick; the back is bent with the board)
    ly = np.r_[0, .012, .030, .36, yo, yo + (H - yo) * np.sin(np.linspace(0, PI / 2, 9))[1:]]; lx = np.linspace(-1, 1, 6)[1:-1] * float(w(0)); orla = np.concatenate([np.stack([lx, 0 * lx], 1), cont(w, ly)[:2 * len(ly) - 1]]); C = cont(w, y_egi(60, 60))
    b.poe('alto-beira', tira(C, [(.0014, -.0118), (.0002, -.0085), (.0, -.0040), (.0012, .0004)], nf(comprido(C)), 12, z, lambda s, v, X, Y: .0003 * rd(X, Y, v, .010, 4, 2), partes=4), f.fecha_normais(tira(orla, [(.0002, -.0118), (.0002, .0002)], None, z=z, partes=4), 60), id=3, gaiola=.0040, peso=.75)
    costas(b, 'alto-costas', w, lambda n: np.r_[0, .030, .70, .70 + .28 * np.sin([.35, .80, 1.20, PI / 2])], lambda x, y: z(x, y) - .0115, 4); b.monta('escudo-egipcio', ('alto-couro', I), ('alto-beira', I), ('alto-costas', I), lod=90); b.monta('escudo-egipcio-cor', ('alto-faixa', I), lod=0)
    for k in 'mr': b.monta('escudo-egipcio-' + k, ('alto-umbo-' + k, SAI(0, yu, zu)), ('alto-cravo-' + k, *cra), lod=90)
    b.perto['escudo-egipcio'] = [((0, .62, .05), .46, 20, 8)]


# ------------------------------ the Romans' ------------------------------
ROM = dict(H=1.04, W=.32, rc=.052)
def w_rom(y): H, W, rc = ROM['H'], ROM['W'], ROM['rc']; q = np.minimum(np.asarray(y, float), H - np.asarray(y, float)).clip(0); return W - rc + np.sqrt(np.clip(rc * rc - np.clip(rc - q, 0, None) ** 2, 0, None))
@uma
def d_romano():
    H, W, rc = ROM['H'], ROM['W'], ROM['rc']; w = w_rom; yy = lambda n, m: np.r_[rc * (1 - np.cos(np.linspace(0, PI / 2, m)))[:-1], np.linspace(rc, H - rc, n)[:-1], H - rc * (1 - np.cos(np.linspace(PI / 2, 0, m)))]; C = cont(w, yy(40, 40)); D = Des(2 * W, H, 2000); x, y = coord(D, H / 2); d, s, L = beira(D, C, H / 2)
    ln = lambda e, k: passo(k, k * .6, np.abs(d - e)); tinta_(D, ln(.0420, .0036), 'claro', .0004); tinta_(D, ln(.0510, .0014), 'claro', .0003); tinta_(D, ln(.0350, .0022), 'preto', .0002)
    ca = D.m(lambda c, p: [(mo.palmeta(c, p, W + sx * (W - .118), H / 2 + sy * (H / 2 - .118), .060, 7, -math.atan2(sx, sy), 2.3, .7, .22), c.drawPath(mo.via(mo.bez(*[(W + sx * (W - .118) + u * .7071 * sx + v * .7071 * sx, H / 2 + sy * (H / 2 - .118) + u * .7071 * sy - v * .7071 * sy) for u, v in ((.012, -.050), (-.016, -.030), (-.016, .030), (.012, .050))])), mo.traca(p, .0042, 1))) for sx in (1, -1) for sy in (1, -1)])   # (in each corner a palm leaf on its stem)
    tinta_(D, ca, 'claro', .0004); D.F.z += .0009 * rd(x, y, 0 * x, .08, 3, 3) + .00014 * rd(x, y, 0 * x, .004, 7); D.M['tom'] = np.clip(.5 + 1.2 * rd(x, y, 0 * x, .10, 5, 3), 0, 1); return D
NITIDO[11] = lido(d_romano, ROM['H'] / 2)
ASA = (.286, .478); E0 = .004   # (E0: what each quarter takes of its neighbour's, or one saw the seam down the middle of the bolt)
@uma
def d_asa():
    # (a quarter of the emblem, the same turned over four times: the wing's three rows of feathers, half the bolt, a dart of lightning between them)
    w4, h4 = ASA; Q = Des(w4 + E0, h4, 1700); m_ = lambda fn: Q.m(lambda c, p: (c.translate(E0, 0), fn(c, p))); Hq = np.zeros((Q.F.ny, Q.F.nx), F32); M_ = np.zeros_like(Hq); ner = np.zeros_like(Hq)
    def pluma(p0, g, l, lw, cu, alto, k):
        nonlocal Hq, M_, ner
        t_ = np.linspace(0, 1, 26); gg = g + cu * t_; P_ = np.asarray(p0) + np.stack([np.r_[0, np.cumsum(np.cos(gg[:-1]) * l / 25)], np.r_[0, np.cumsum(np.sin(gg[:-1]) * l / 25)]], 1); m = m_(lambda c, p: c.drawPath(mo.fita(P_, lambda u: lw * min(1, .45 + u * 2.2) * math.sqrt(max(0, 1 - max(0, (u - .72) / .28) ** 2))), p)); s_ = Q.F.secao(m, 'suave', lw * .46); Hq = np.where(m > .5, alto + .0016 * s_, Hq); M_ = np.maximum(M_, m); ra = m_(lambda c, p: c.drawPath(mo.via(P_[:-2]), mo.traca(p, .0016))); bor = np.clip(1 - Q.F.dist(m, teto=.004) / .0016, 0, 1) * (m > .5); ner = np.where(m > .5, np.maximum(ra, bor * .9), ner)
    for i in range(7): pluma((.070 - .0030 * i, .018 + .0140 * i), .02 + .205 * i, (.205, .214, .212, .202, .186, .166, .142)[i], .034, .30, .0004 + .0001 * i, i)
    for i in range(6): pluma((.064 - .0028 * i, .016 + .0135 * i), .04 + .225 * i, (.128, .130, .126, .116, .104, .090)[i], .026, .22, .0014 + .0001 * i, i)
    for i in range(5): pluma((.056 - .0025 * i, .014 + .0130 * i), .06 + .24 * i, .070 - .003 * i, .021, .15, .0024 + .0001 * i, i)
    bolt = np.array([(-.001, .092), (.020, .100), (.034, .132), (.017, .166), (.012, .178), (.030, .206), (.037, .240), (.019, .286), (.012, .300), (.022, .330), (.024, .356), (.010, .412), (-.001, .462)]); raio = m_(lambda c, p: [c.drawPath(mo.via(bolt * [k, 1], True), p) for k in (1, -1)]); s_ = Q.F.secao(raio, 'suave', .016); Hq = np.where(raio > .5, .0010 + .0040 * s_, Hq); M_ = np.maximum(M_, raio); ner = np.where(raio > .5, np.maximum.reduce([m_(lambda c, p, k=k: c.drawPath(mo.via(mo.bez((0, .104 + .085 * k), (.012, .118 + .085 * k), (.020, .148 + .080 * k), (.010 + .003 * k, .180 + .080 * k))), mo.traca(p, .0020))) for k in range(4)]), ner)
    zz = [(.060, .118), (.098, .196), (.078, .204), (.122, .288), (.102, .296), (.140, .372)]; dardo = m_(lambda c, p: (c.drawPath(mo.via(zz), mo.traca(p, .0105, 1, 1)), c.drawPath(mo.via([(.158, .424), (.117, .378), (.139, .381), (.156, .357)], True), p))); livre = (M_ < .5) & (dardo > .5); Hq = np.where(livre, .0006 + .0016 * Q.F.secao(dardo, 'suave', .005), Hq); M_ = np.maximum(M_, dardo)
    Y, X = np.mgrid[0:Q.F.ny, 0:Q.F.nx].astype(F32); so_ = ((X + .5) / Q.F.px - E0 > .096) | (h4 - (Y + .5) / Q.F.py > .128); return Hq * so_, M_ * so_, ner * so_
NITIDO[8] = lambda x, y: dict(preto=le_img(d_asa()[2], x + E0, y - ROM['H'] / 2, ASA[0] + E0, ASA[1], False))
def romano(b):
    """The scutum, bent round the body: painted leather over ply, bound at its edge; wings and the bolt of heaven spread from its boss."""
    H, W, rc = ROM['H'], ROM['W'], ROM['rc']; Rz = .50; w = w_rom; zc = lambda x: np.sqrt(Rz * Rz - np.clip(np.abs(x), 0, W + .02) ** 2) - math.sqrt(Rz * Rz - W * W); z = lambda x, y: .012 + zc(x)
    yy = lambda n, m: np.r_[rc * (1 - np.cos(np.linspace(0, PI / 2, m)))[:-1], np.linspace(rc, H - rc, n)[:-1], H - rc * (1 - np.cos(np.linspace(PI / 2, 0, m)))]; D = d_romano(); C = cont(w, yy(40, 40)); L = comprido(C)
    b.poe('scutum-campo', face(w, yy(nf(H), 40), np.linspace(-1, 1, nf(2 * W)), z, D, H / 2), f.fecha_normais(face(w, np.r_[0, rc * .30, rc, H - rc, H - rc * .30, H], np.linspace(-1, 1, 9), z), 80), id=11, gaiola=.0070, peso=.92)
    w4, h4 = ASA; Hq, M_, ner = d_asa()
    Di = f.distancia(M_ > .5, w4 + E0); fr = lambda D_: f.recorte(Hq, D_, w4 + E0, h4, .0026, quinas=92, miolo=9, passo_=.0010 * FINO, verso=False, mascaras=dict(preto=ner)); al, le = fr(Di)[0], fr(f.distancia(np.pad(M_ > .5, 1), (w4 + E0) * (M_.shape[1] + 2) / M_.shape[1])[1:-1, 1:-1])[1]; # (the light one ends at the cut: a point set there at the height of the bolt stood up as a fin along the middle)
    dob = lambda m: (lambda V: (setattr(m, 'V', V), m)[1])(np.stack([m.V[:, 0] + (w4 - E0) / 2, m.V[:, 1] + H / 2, m.V[:, 2] + z(m.V[:, 0] + (w4 - E0) / 2, 0)], 1))
    b.poe('scutum-asa', dob(al), f.fecha_normais(dob(le), 70), id=8, gaiola=.0060, peso=1.0); quatro = [T(0, 0, 0), ESPELHO, T(0, H / 2, 0) @ np.diag([1.0, -1, 1, 1]) @ T(0, -H / 2, 0), T(0, H / 2, 0) @ np.diag([-1.0, -1, 1, 1]) @ T(0, -H / 2, 0)]
    # (its binding, in four lengths, nailed; the plate of the boss and its dome)
    sec = [(.0, .0), (-.0022, .0090), (.0010, .0165), (.0080, .0180), (.0142, .0135)]; zb = lambda x, y: zc(np.clip(x, -W, W)); rb = lambda s, v, X, Y: (-.0012 * gau((v / .0290 - .5) * 2, .10) * 0 + .0013 * contas_(s, v, .058, .0232, .0036) + .0004 * rd(X, Y, v, .016, 4, 2), dict(tom=np.clip(.5 + 1.2 * rd(X, Y, v, .05, 3, 2), 0, 1)))
    xs = (W - rc) * np.linspace(-1, 1, 9); k3 = [(float(w(rc * .3)), rc * .3), (W, rc), (W, H - rc), (float(w(rc * .3)), H - rc * .3)]; quina_ = np.concatenate([np.stack([xs, 0 * xs], 1), k3, np.stack([xs[::-1], 0 * xs + H], 1), np.array(k3)[::-1] * [-1, 1]])   # (the corners of the face's own light shape)
    par(b, 'scutum-aro', tira(C, sec, nf(L), nf(.036), zb, rb, partes=4), f.fecha_normais(tira(quina_, [sec[i] for i in (0, 1, 3, 4)], None, z=zb, partes=4), 70), .80, gaiola=.0060)
    P = [(.0740, .0), (.0735, .0032), (.0700, .0080), (.0660, .0250), (.0530, .0450), (.0300, .0580), (.0110, .0630), (.0100, .0665), (.0060, .0720), (.0, .0735)]; rr = raio_(P); zu = float(zc(0)) + .0125
    def chapa(nx, ny, det):
        xs, yv = np.linspace(-.105, .105, nx), np.linspace(-.138, .138, ny); xs, yv = np.r_[xs[0], xs, xs[-1]], np.r_[yv[0], yv, yv[-1]]; X, Y = np.meshgrid(xs, yv, indexing='ij'); k = np.zeros(X.shape); k[[0, -1]] = 1; k[:, [0, -1]] = 1; d_ = 0 * X
        if det: r_ = np.hypot(X, Y); bx = np.minimum(.105 - np.abs(X), .138 - np.abs(Y)); d_ = (1 - k) * (.0012 * passo(.0075, .0055, np.abs(bx - .0120)) + .0010 * gau(r_ - .0800, .0014) + .0017 * np.maximum.reduce([dom(np.hypot(np.abs(X) - .0905, np.abs(Y) - q_), .0056) for q_ in (.1235, .041)]) + .0004 * rd(X, Y, 0 * X, .013, 4, 2))
        g = f.grade(np.stack([X, Y, zc(X) - float(zc(0)) + .0045 * (1 - k) - .0010 * k + d_], -1), uv=np.stack([X + (X > .1) * k * .005 - (X < -.1) * k * .005, Y + (Y > .13) * k * .005 - (Y < -.13) * k * .005], -1), A=dict(tom=np.clip(.5 + 1.2 * rd(X, Y, 0 * X, .05, 5, 2), 0, 1).ravel()) if det else None); return g
    um = f.torno(liso(P, n_(420, 70)), n_(620, 90), lambda u, v, a, y_: (.0004 * rd(np.sin(a) * rr(v), v, np.cos(a) * rr(v), .012, 4, 2) + .0014 * passo(.35, .8, np.abs(np.cos(a * 9))) * gau(v - .0480, .0090), dict(tom=np.clip(.5 + 1.2 * rd(np.sin(a) * rr(v), v, np.cos(a) * rr(v), .04, 5, 2), 0, 1)))).move(SAI(0, 0, .0040)); par(b, 'scutum-umbo', junta(chapa(nf(.21), nf(.276), True), um), f.fecha_normais(junta(chapa(5, 2, False), f.torneado([P[i] for i in (0, 2, 3, 4, 5, 9)], 14, quina=80).move(SAI(0, 0, .0040))), 62), 1.0, gaiola=.0065)
    costas(b, 'scutum-costas', w, lambda n: np.r_[0, rc, H - rc, H], lambda x, y: zc(x) + .0010, 5); b.monta('escudo-romano', ('scutum-asa', *quatro), ('scutum-costas', I), lod=188); b.monta('escudo-romano-cor', ('scutum-campo', I), lod=0)
    for k in 'mr': b.monta('escudo-romano-' + k, ('scutum-aro-' + k, I), ('scutum-umbo-' + k, T(0, H / 2, zu)), lod=150)
    b.perto['escudo-romano'] = [((.10, .70, .1), .42, 20, 8)]


# ------------------------------ the Aztecs' ------------------------------
AST = dict(R=.262, cy=.490, q=.268)
@uma
def d_asteca():   # (the fret: a stair climbing to a hook that turns in on itself, one line from its foot to its end, in squares of 37 mm; every feather is of one colour, so the line runs among them)
    q = AST['q']; D = Des(2 * q, 2 * q, 2600); x, y = coord(D); r = np.hypot(x, y); c0 = .0370; G = np.array([[k == '#' for k in l] for l in ('...........', '..########.', '..#......#.', '..#.####.#.', '..#.#..#.#.', '..#....#.#.', '..######.#.', '.........#.', '......####.', '....######.', '..########.')])
    h, rib, fim, qual = penas_(x, y, .0150, .0170); xq, yq = x + (qual - .5) * .0040, y + (qual * 7 % 1 - .5) * .0040; gi = np.floor(xq / c0 + 5.5).astype(int), np.floor(5.5 - yq / c0).astype(int); ok = (gi[0] >= 0) & (gi[0] < 11) & (gi[1] >= 0) & (gi[1] < 11); gr = np.where(ok, G[gi[1].clip(0, 10), gi[0].clip(0, 10)], 0) * (r < .222)
    D.F.z += h - .0008 * gau(r - .2265, .0020); D.M['preto'] = gr.astype(F32); D.M['claro'] = (r > .228).astype(F32); D.M['ponto'] = rib.astype(F32); D.M['mancha'] = fim.astype(F32); D.M['tom'] = np.clip(.5 + .8 * (qual - .5), 0, 1).astype(F32); return D
PENA = dict(curta=(.078, .054, .0, -.06), longa=(.232, .034, .035, .02))
def barbas(nome):   # (of a feather, at a place of it: its rib, how near its end, the lines of its barbs)
    l, lw, cu, _ = PENA[nome]
    def le(x, y): U = np.clip(y / l, 0, 1); sx = np.abs(x - cu * l * U ** 2) / lw * 2; g = y - sx * .012; return dict(ponto=passo(.095, .060, sx), mancha=U, tom=np.clip(.5 + .34 * np.sin(g * 1500) + .24 * rd(g * 9, 0 * g, 0 * g + l, .008, 3, 2), 0, 1) * (1 - .35 * passo(.8, 1.0, sx)))
    return le
NITIDO[9] = lido(d_asteca, AST['cy']); NITIDO[2] = barbas('curta'); NITIDO[22] = barbas('longa')
def asteca(b):
    """The chimalli: a wheel of cane under a mosaic of feathers, one great stepped fret in it; feathers all round its edge, long ones hanging from it."""
    R, cy, q = (AST[k] for k in ('R', 'cy', 'q')); w = roda(q, cy); z = lambda x, y: .012 + .020 * np.clip(1 - (x * x + (y - cy) ** 2) / (q * q), 0, 1); D = d_asteca()
    b.poe('chimalli-campo', face(w, ys(2 * q, nf(2 * q * 1.5), cy - q), ss(nf(2 * q * 1.3)), z, D, cy), f.fecha_normais(face(w, ys(2 * q, 14, cy - q), ss(7), z), 80), id=9, gaiola=.0070, peso=1.10)
    # (a feather of the great bird, short and long: its rib, its barbs, its end round; every one of them stands on its own)
    for nome, i, ts in (('curta', 2, (0, .34, .86, .985)), ('longa', 22, (0, .20, .55, .86, .985))):
        l, lw, cu, ar = PENA[nome]; al = f.pena(l, lw, cu, ar, (nf(l * 1.1), max(15, nf(lw * 1.4)))); al.V[:, 2] *= .5; le_ = pena_leve(l, lw, cu, ar, ts); le_.V[:, 2] *= .5; U = al.V[:, 1] / l; sx = np.abs(al.V[:, 0] - cu * l * U ** 2) / lw * 2; al.V[:, 2] += .00040 * np.sin((al.V[:, 1] - sx * .012) * 1500) * (sx > .10); b.poe('chimalli-' + nome, al, f.fecha_normais(le_, 80), id=i, gaiola=.0050, peso=1.0)
    r_ = RNG(5); K = 32; cur = [T(0, cy, .0052 + .0030 * (k % 2), 0, 0, -TAU * k / K + r_.uniform(-.03, .03)) @ T(0, R - .004, 0) for k in range(K)]; lon = [T(math.sin(a) * .250, cy - math.cos(a) * .250, .0018 + .0022 * (i % 2), 0, 0, PI + a * .42 + r_.uniform(-.035, .035)) @ f.mat(np.eye(3), s=float(r_.uniform(.90, 1.04) * (1 - .30 * abs(a / 1.02) ** 2))) for i, a in enumerate(np.linspace(-1.02, 1.02, 17))]
    b.monta('escudo-asteca-cor', ('chimalli-longa', *lon), ('chimalli-curta', *cur), lod=170); costas(b, 'chimalli-costas', w, lambda n: ys(2 * q, n, cy - q)); volta_ = lambda n: np.stack([np.sin(np.linspace(0, TAU, n)[:-1]) * (q + .004), cy - np.cos(np.linspace(0, TAU, n)[:-1]) * (q + .004)], 1); sec = [(.0, .0), (-.0010, .0100), (.0030, .0150), (.0100, .0155), (.0130, .0110)]
    b.poe('chimalli-aro', tira(volta_(400), sec, nf(TAU * q), nf(.034), rel=lambda s, v, X, Y: (.0012 * np.abs(np.sin(s * TAU / .012 + v * 260)) ** .6, dict(tom=np.clip(.5 + 1.2 * rd(X, Y, v, .03, 3, 2), 0, 1))), partes=3), f.fecha_normais(tira(volta_(121), [sec[0], sec[1], (.0050, .0160), sec[4]], 27, partes=3), 80), id=4, gaiola=.0055, peso=.8); b.monta('escudo-asteca', ('chimalli-campo', I), ('chimalli-aro', I), ('chimalli-costas', I), lod=110)
    gz = f.torno(liso([(.0145, .0), (.0143, .0030), (.0110, .0062), (.0060, .0070), (.0040, .0100), (.0, .0112)], n_(110, 20)), n_(180, 34), lambda u, v, a, y_: (.0003 * rd(np.sin(a) * .01, v, np.cos(a) * .01, .006, 4, 2), dict(tom=0 * v + .55))); b.poe('chimalli-disco', gz, f.torneado([(.0147, .0), (.0110, .0066), (.0, .0114)], 7, quina=85), id=6, gaiola=.0035, peso=1.1); b.monta('escudo-asteca-m', ('chimalli-disco', *[SAI(math.sin(a) * .243, cy + math.cos(a) * .243, .0150) for a in np.arange(14) * TAU / 14 + TAU / 28]), lod=84); b.perto['escudo-asteca'] = [((0, .47, .05), .42, 20, 8)]; b.perto['escudo-asteca-cor'] = [((0, .16, .05), .40, 20, 8)]


# ------------------------------ the North's ------------------------------
NOR = dict(R=.43, q=.408, ri=.288); JUNTAS = np.array([-.336, -.214, -.098, .022, .138, .252, .350])
def tabuas(x, y): k = np.searchsorted(JUNTAS, x); d = np.min(np.abs(x[..., None] - JUNTAS), -1); return .0008 * ((k * .618) % 1 - .5) - .0026 * gau(d, .0016) + .00028 * rd(x * 1.0 + k, y * .05, 0 * x, .0045, 6, 2) + .0005 * rd(x + k, y, 0 * x, .05, 3, 2), k, d
@uma
def d_nordico():   # (the worm in its ring, on the boards)
    R, ri = NOR['R'], NOR['ri']
    D = Des(2 * ri, 2 * ri, 2400); x, y = coord(D); r, a = np.hypot(x, y), np.arctan2(x, y); h, k, dj = tabuas(x, y + R); D.F.z += h; av = np.linspace(.20, TAU - .02, 420); cr = .186 + .024 * np.sin(5 * av + .4); C_ = np.stack([np.sin(av) * cr, np.cos(av) * cr], 1); lw = lambda u: .046 * min(1, .55 + u * 2.4) * (1 if u < .62 else max(.10, 1 - ((u - .62) / .38) ** 1.4 * .92))
    meio = lambda fn: D.m(lambda c, p: (c.translate(ri, ri), fn(c, p))); g0 = math.atan2(C_[0, 1] - C_[6, 1], C_[0, 0] - C_[6, 0]); cab = lambda P_: mo.poe(P_, C_[0, 0], C_[0, 1], g0)
    def verme(c, p):
        c.drawPath(mo.fita(C_, lw), p); c.drawPath(mo.via(cab(np.concatenate([mo.bez((-.030, .014), (-.006, .034), (.022, .032), (.040, .020)), mo.bez((.040, .020), (.062, .022), (.074, .014), (.078, .003)), mo.bez((.078, .003), (.056, .006), (.040, .003), (.030, -.002)), mo.bez((.030, -.002), (.044, -.010), (.056, -.018), (.060, -.030)), mo.bez((.060, -.030), (.036, -.028), (.004, -.030), (-.030, -.014))])), True), p)
        c.drawPath(mo.fita(cab(mo.curva([(-.010, .026), (-.030, .044), (-.058, .046), (-.074, .034)], 12)), [.012, .013, .009, .002]), p)
    def dentro_(c, p):   # (left light in the black: the eye, the line along its back, the rings of its body)
        n = len(C_); g = np.gradient(C_, axis=0); N = np.stack([-g[:, 1], g[:, 0]], 1) / np.hypot(*g.T)[:, None]; U = np.linspace(0, 1, n); q_ = mo.traca(p, .0022)
        for sg in (1, -1): c.drawPath(mo.via((C_ + N * np.array([lw(u) * .34 * sg for u in U])[:, None])[14:int(n * .90)]), q_)
        for i in range(24, int(n * .86), 13): mo.disco(c, p, *C_[i], lw(U[i]) * .13)
        e = cab([(.022, .017)])[0]; mo.disco(c, p, *e, .0062)
    D.poe(meio(verme), .0004, 'preto', .002); D.poe(meio(dentro_), -.0002, 'claro', .001); D.cor(meio(lambda c, p: mo.disco(c, p, *cab([(.024, .017)])[0], .0028)), 'preto'); D.cor(np.maximum(passo(.0046, .0034, np.abs(r - .2795)), passo(.0030, .0022, np.abs(r - .1070))).astype(F32), 'preto')
    D.M['tom'] = np.clip(.5 + .55 * ((k * .377) % 1 - .5) + 1.0 * rd(x + k, y * .3, 0 * x, .05, 5, 3), 0, 1); D.M['mancha'] = np.clip(gau(dj, .0030) + passo(.10, .22, rd(x + k, y * .25, 0 * x, .020, 8, 3)), 0, 1).astype(F32); return D
def anel_(s, v, X, Y):   # (the band about it, plaited: s round it, v in from its edge)
    h, k, dj = tabuas(X, Y); L = TAU * NOR['q']; tr = tranca_(s, v, L, 13, .060, .0185, .0080); oc = np.clip(tranca_(s, v, L, 13, .060, .0185, .0118) * 3, 0, 1); cl = passo(.30, .42, tr); li = np.maximum(passo(.0028, .0020, np.abs(v - .0155)), passo(.0028, .0020, np.abs(v - .1040)))
    return h + .0003 * cl, dict(claro=np.maximum(cl, li), preto=np.clip(oc - cl - li, 0, 1), tom=np.clip(.5 + .55 * ((k * .377) % 1 - .5) + 1.0 * rd(X + k, Y * .3, 0 * X, .05, 5, 3), 0, 1), mancha=np.clip(gau(dj, .0030) + passo(.10, .22, rd(X + k, Y * .25, 0 * X, .020, 8, 3)), 0, 1))
NITIDO[5] = lido(d_nordico, NOR['R']); NITIDO[13] = lambda x, y: anel_((np.arctan2(x, NOR['R'] - y) % TAU) * NOR['q'], NOR['q'] - np.hypot(x, y - NOR['R']), x, y)[1]
def nordico(b):
    """Seven boards of lime edge to edge, limed white, a worm that lies in a ring round the boss; the painted band about it plaited; rawhide or iron at its edge."""
    R, q, ri = (NOR[k] for k in ('R', 'q', 'ri')); z = lambda x, y: .012 + .012 * np.clip(1 - (x * x + (y - R) ** 2) / (R * R), 0, 1); D = d_nordico(); w = roda(ri, R)
    b.poe('tabuas-meio', face(w, ys(2 * ri, nf(2 * ri * 1.5), R - ri), ss(nf(2 * ri * 1.3)), z, D, R), f.fecha_normais(face(w, ys(2 * ri, 17, R - ri), (-1, 0, 1), z), 80), id=5, gaiola=.0062, peso=1.0)
    aro = lambda R_, n: np.stack([np.sin(np.linspace(0, TAU, n + 1)[:-1]) * R_, R - np.cos(np.linspace(0, TAU, n + 1)[:-1]) * R_], 1)[::1]
    sa = [(.0, .0), (q - ri, .0), (q - ri + .0060, -.0016)]; b.poe('tabuas-faixa', tira(aro(q, 900), sa, nf(TAU * q), nf(.120), z, anel_, partes=4), f.fecha_normais(tira(aro(q, 180), sa, 32, z=z, partes=4), 80), id=13, gaiola=.0062, peso=.95)
    K = 8; arc = lambda n: np.stack([np.sin(np.linspace(-PI / K, PI / K, n)) * R, R - np.cos(np.linspace(-PI / K, PI / K, n)) * R], 1); sec = [(.0, .0), (-.0025, .0080), (.0005, .0150), (.0090, .0178), (.0225, .0165), (.0250, .0128)]; L = TAU * R / K
    V = [T(0, R, 0, 0, 0, TAU * k / K) @ T(0, -R, 0) for k in range(K)]; lev = f.fecha_normais(tira(arc(300), [sec[i] for i in (0, 1, 3, 4, 5)], 4, fecha=False), 70)
    b.poe('tabuas-aro-m', tira(arc(300), sec, nf(L), nf(.046), rel=lambda s, v, X, Y: (.0015 * contas_(s, v, L / 5, .0300, .0044) - .0009 * gau(v - .0390, .0008) + .0005 * rd(X, Y, v, .012, 4, 2), dict(tom=np.clip(.5 + 1.2 * rd(X, Y, v, .04, 3, 2), 0, 1))), fecha=False), lev.copia(), id=6, gaiola=.0058, peso=.95)
    def couro(s, v, X, Y): u = (s / (L / 14)) % 1; po = passo(.18, .12, np.abs(u - .5 - (v - .034) * 14)) * passo(.0085, .0070, np.abs(v - .0335)); return .0016 * po - .0010 * passo(.0026, .0016, np.hypot((u - .5) * L / 14 + .0035, v - .0415)) + .0010 * rd(X, Y, v, .020, 4, 3), dict(ponto=po, tom=np.clip(.5 + 1.2 * rd(X, Y, v, .04, 3, 2), 0, 1))
    b.poe('tabuas-aro-r', tira(arc(300), sec, nf(L), nf(.046), rel=couro, fecha=False), lev, id=7, gaiola=.0058, peso=.8)
    P = [(.0880, .0), (.0875, .0030), (.0820, .0046), (.0660, .0060), (.0615, .0120), (.0600, .0230), (.0500, .0430), (.0280, .0580), (.0100, .0625), (.0085, .0660), (.0, .0685)]; rr = raio_(P); par(b, 'tabuas-umbo', f.torno(liso(P, n_(520, 80)), n_(720, 100), lambda u, v, a, y_: (.0018 * dom(np.hypot(np.abs((a * 6 / TAU) % 1 - .5) * TAU / 6 * .0755, v - .0165), .0058) + .0005 * rd(np.sin(a) * rr(v), v, np.cos(a) * rr(v), .013, 4, 2) - .0008 * gau(v - .0360, .0008), dict(tom=np.clip(.5 + 1.2 * rd(np.sin(a) * rr(v), v, np.cos(a) * rr(v), .04, 5, 2), 0, 1)))), f.torneado([P[i] for i in (0, 1, 3, 5, 6, 7, 10)], 14, quina=80), 1.0, gaiola=.0055)
    costas(b, 'tabuas-costas', roda(R), lambda n: ys(2 * R, n)); b.monta('escudo-nordico', ('tabuas-meio', I), ('tabuas-costas', I), lod=60); b.monta('escudo-nordico-cor', ('tabuas-faixa', I), lod=0)
    for k in 'mr': b.monta('escudo-nordico-' + k, ('tabuas-aro-' + k, *V), ('tabuas-umbo-' + k, SAI(0, R, float(z(0, R)) - .0006)), lod=150)
    b.perto['escudo-nordico'] = [((.02, .52, .05), .44, 20, 8)]


# ------------------------------ the first cities' ------------------------------
CLA = dict(H=1.16)
def w_cla(y): y = np.asarray(y, float); return (np.clip(1 - ((y - .335) / .335) ** 2, 0, None) ** 1.5 * .370 ** 3 + np.clip(1 - ((y - .845) / .315) ** 2, 0, None) ** 1.5 * .320 ** 3) ** (1 / 3)
def z_cla(x, y): H = CLA['H']; return .010 + .118 * np.clip(1 - (np.abs(x) / np.maximum(w_cla(y), 1e-3)) ** 2.0, 0, 1) ** .62 * (.55 + .45 * w_cla(y) / .37) * passo(.0, .085, y) ** .5 * passo(H, H - .085, y) ** .5
C_cla = uma(lambda: cont(w_cla, ys(CLA['H'], 700)))
@uma
def d_classico():
    H = CLA['H']; D = Des(.76, H, 2000); x, y = coord(D, H / 2); d, s, L = beira(D, C_cla(), H / 2); ha = pelo(D, np.where(x > 0, -.9, PI + .9) + .7 * rd(x, y, 0 * x, .22, 3, 2), 8); ma = malhado(D, np.abs(x) + .11 * rd(x, y, 0 * x, .5, 4, 1), y, 5, .20, .46, ha); D.F.z += .0011 * (ha - .5) + .0018 * rd(x, y, 0 * x, .11, 6, 2); D.M['mancha'] = ma; D.M['pelo'] = ha
    D.M['tom'] = np.clip(.5 + 1.2 * rd(x, y, 0 * x, .07, 5, 3), 0, 1); fi = passo(.0022, .0014, np.abs(d - .0730)); D.F.z += .0009 * fi; D.M['ponto'] = fi.astype(F32); return D
SEC_CLA = [(-.0010, -.0100), (-.0040, .0), (.0000, .0080), (.0080, .0085), (.0300, .0052), (.0600, .0008)]
def dentes(s, e, X, Y):   # (the edge, s along it and e in from it: teeth of colour and of white hide, a line of each side; the hem laced over)
    L = comprido(C_cla()); n = round(L / .048); tr = np.abs((s * n / L) % 1 - .5) * 2; m = passo(-.03, .03, (e - .0085) / .036 - tr) * (e > .0085) * (e < .0445); li = np.maximum(passo(.0021, .0014, np.abs(e - .0065)), passo(.0021, .0014, np.abs(e - .0465))); co = np.abs(np.sin(s * TAU / .015 + e * 170)) ** .7 * (e < .0045)
    return .0016 * co + .0003 * m + .0004 * rd(X, Y, 0 * X, .02, 4, 3), dict(claro=m * 1.0, preto=li, tom=np.clip(.5 + 1.2 * rd(X, Y, 0 * X, .05, 3, 2), 0, 1), couro=(e < .0045) * 1.0)
def na_orla(x, y):
    from scipy.spatial import cKDTree
    c = f.reparte(np.concatenate([C_cla(), C_cla()[:1]]), 9001); d, i = cKDTree(c[:-1]).query(np.stack([x, y], 1)); return dentes(i / 9000 * comprido(C_cla()), d * np.where(np.abs(x) < w_cla(y), 1, -1), x, y)[1]
NITIDO[31] = lido(d_classico, CLA['H'] / 2); NITIDO[14] = na_orla
def classico(b):
    """The shield like two moons joined: a dappled ox's hide stretched over withies, deep as a boat; its painted edge toothed, a bound spine down its middle, studs."""
    H = CLA['H']; w, z = w_cla, z_cla; y_ = lambda n: ys(H, n); C = C_cla(); D = d_classico(); L = comprido(C)
    b.poe('oito-couro', face(w, y_(nf(H * 1.45)), ss(nf(.95)), z, D, H / 2), f.fecha_normais(face(w, y_(23), ss(10), z), 80), id=31, gaiola=.0125, peso=.90)
    zs = lambda X, Y: z(np.clip(X, -w(Y) * .999, w(Y) * .999), np.clip(Y, .004, H - .004)); Cs = f.reparte(np.concatenate([C, C[:1]]), 1400)[:-1]; q_ = np.array(SEC_CLA); vv = np.r_[0, np.cumsum(np.hypot(*np.diff(q_, axis=0).T))]; e_ = lambda v: np.interp(v, vv, q_[:, 0])
    b.poe('oito-orla', tira(Cs, SEC_CLA, nf(L), nf(.082), zs, lambda s, v, X, Y: dentes(s, e_(v), X, Y), partes=6), f.fecha_normais(tira(Cs, [SEC_CLA[i] for i in (0, 1, 3, 4, 5)], 48, z=zs, partes=6), 76), id=14, gaiola=.0130, peso=.92)
    def lombo(ny, nx, det):   # (its spine: a rod of ash under a sewn sleeve, thickest at the waist)
        yv = np.linspace(.150, 1.010, ny); u = np.linspace(-1, 1, nx); U, Y = np.meshgrid(u, yv, indexing='ij'); e = np.sin(np.clip((Y - .150) / .86, 0, 1) * PI) ** .45; X = U * (.0085 + .0230 * e); hh = (.006 + .026 * e) * np.sqrt(np.clip(1 - U * U, 0, 1)); dd = 0 * X
        if det: po = passo(.20, .14, np.abs((Y / .021) % 1 - .5)) * passo(.26, .18, np.abs(U)); dd = .0011 * po + .0008 * rd(X, Y, 0 * X, .018, 4, 3); return f.grade(np.stack([X, Y, z(X, Y) - .002 + hh + dd], -1), uv=np.stack([U * .036, Y], -1), A=dict(ponto=po.ravel(), tom=np.clip(.5 + 1.2 * rd(X, Y, 0 * X, .05, 3, 2), 0, 1).ravel()))
        return f.grade(np.stack([X, Y, z(X, Y) - .002 + hh], -1), uv=np.stack([U * .036, Y], -1))
    b.poe('oito-lombo', lombo(nf(.86), nf(.09), True), f.fecha_normais(lombo(9, 5, False), 80), id=4, gaiola=.0080, peso=.85)
    cr = f.torno(liso([(.0125, .0), (.0122, .0030), (.0095, .0082), (.0050, .0112), (.0, .0120)], n_(90, 18)), n_(150, 28), lambda u, v, a, y__: (.0002 * rd(np.sin(a) * .01, v, np.cos(a) * .01, .005, 4, 2), dict(tom=0 * v + .55))); par(b, 'oito-cravo', cr, f.torneado([(.0128, .0), (.0092, .0088), (.0, .0122)], 8, quina=85), 1.0, gaiola=.0034)
    onde = []; qs = f.reparte(np.concatenate([C, C[:1]]), 19)[:-1]; g = f.nrm(np.roll(qs, -1, 0) - np.roll(qs, 1, 0)); nn = np.stack([-g[:, 1], g[:, 0]], 1)
    for p_, n__ in zip(qs, nn):
        X, Y = p_ + n__ * .094; e = 1e-3; no = f.nrm(np.array([-(z(X + e, Y) - z(X - e, Y)) / (2 * e), -(z(X, Y + e) - z(X, Y - e)) / (2 * e), 1.0]).ravel()); eu = f.nrm(np.cross([0, 1.0, 0], no)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = eu, no, np.cross(eu, no); M[:3, 3] = [X, Y, float(z(X, Y)) - .0006]; onde.append(M)   # (square to the hide where it stands)
    costas(b, 'oito-costas', lambda y: w(y) * .965, lambda n: y_(n + 6)); b.monta('escudo-classico', ('oito-couro', I), ('oito-lombo', I), ('oito-costas', I), lod=150); b.monta('escudo-classico-cor', ('oito-orla', I), lod=0)
    for k in 'mr': b.monta('escudo-classico-' + k, ('oito-cravo-' + k, *onde), lod=176)
    b.perto['escudo-classico'] = [((0, .62, .1), .50, 20, 8)]


# ------------------------------ the paint of the shields ------------------------------
MASC = ('preto', 'claro', 'mancha', 'pelo', 'couro', 'ponto', 'tom')
def pele_de_boi(T_, K, i, seed=0):
    """A hide with its hair: cream, its dapples dark and red-brown, lighter where it has been handled."""
    P = T_.P; n = t.ruido(P, .10, 3 + seed, 3)[..., None]; h = K('pelo'); c = t.mist(t.lin('#e9dcc0'), t.lin('#c9ad82'), np.clip(n[..., 0] * 1.5 - .35, 0, 1)) * (.80 + .40 * h); e = t.mist(t.lin('#2a1a12'), t.lin('#6e3a20'), np.clip(t.ruido(P, .16, 9 + seed, 2) * 2 - .55, 0, 1)) * (.62 + .85 * h); return t.mist(c, e, T_['mancha']), .62 + .16 * h[..., 0], 0.0, (h[..., 0] - .5) * F32(.0004)
def curtido(T_, K, cor, seed=0):
    """Worked leather: dark in its hollows, its thread pale."""
    P = T_.P; n = t.ruido(P, .030, 5 + seed, 3)[..., None]; g = t.ruido(P, .0016, 7 + seed, 1); c = t.lin(cor) * (.62 + .76 * n) * (1 + (g[..., None] - .5) * .25) * (1 + .35 * T_.aresta[..., None]); c = t.mist(c, t.lin('#cdb489') * (.8 + .4 * n), np.clip(K('ponto')[..., 0] * .95, 0, 1)); return c, .52 + .22 * n[..., 0], 0.0, (g - .5) * F32(.00022)
def pintado(T_, K, seed=0, polido=.50):
    """A field in the people's colour — neutral, .50 of the light —, its figure in black and in white: lime and soot in glue, over hide; rubbed at the edges and where it knocks."""
    P = T_.P; n = t.ruido(P, .060, 2 + seed, 4)[..., None]; b_ = t.ruido(P, .0045, 4 + seed, 1, estica=((1, .25, 0), 8))[..., None]; c = F32(.52) * (1 + (n - .5) * .50) * (1 + (b_ - .5) * .22) * (.86 + .28 * K('tom')) * np.ones(3, F32); c = t.mist(c, F32(.032) * (.7 + .9 * n) * np.ones(3, F32), np.clip(K('preto')[..., 0], 0, 1)); c = t.mist(c, F32(.98) * (.80 + .26 * n) * np.ones(3, F32), np.clip(K('claro')[..., 0], 0, 1))
    w = np.clip(T_.aresta * 1.1 + passo(.70, .80, t.ruido(P, .026, 6 + seed, 4)) * .9, 0, 1) * passo(.50, .72, t.ruido(P, .17, 8 + seed, 2) + .06); c = t.mist(c, F32(.34) * (.6 + .9 * n) * np.ones(3, F32), np.clip(w, 0, 1) * .55); return c, polido + .16 * n[..., 0] + .22 * w, 0.0, (b_[..., 0] - .5) * F32(.00012) - w * F32(.0002)
def metal_(T_): return B.prata(T_, rug=.34, cav=1.2)

@feito
def escudos(tam=TAM or 2048):
    r = A.assado('escudos', lambda: assa((grego, egipcio, romano, asteca, nordico, classico), tam, MASC)); T_ = B.limpo(t.Tela(nitido(r[1]), r[2])); P = T_.P; i = T_.id; K = lambda k: T_[k][..., None]; L = t.lin; n = t.ruido(P, .030, 3, 3)[..., None]; fi = t.ruido(P, .0030, 6, 1)[..., None]
    cor = i(1, 11, 12, 13, 14); T_.poe(pintado(T_, K), cor); T_.poe(pele_de_boi(T_, K, i), i(3, 31)); T_.poe(curtido(T_, K, '#6a3c20'), i(3) * T_['couro']); T_.poe(curtido(T_, K, '#5a3420', 3), i(4)); T_.poe(metal_(T_), i(6)); T_.poe(curtido(T_, K, '#8a6a40', 5), i(7))
    T_.poe((L('#6b3a22') * (.55 + .8 * n), .7, 0.0, 0.0), i(14) * T_['couro'])
    # (the Aztec field: feathers of gold and of a deep red, a hem of black ones, each with its pale rib; the great bird's, neutral, dark at the root and bright at the end)
    ti = K('tom'); fe = T_['mancha'][..., None]; am = L('#e8a52a') * (.55 + .75 * fe) * (.72 + .56 * ti); ver = L('#8c1f16') * (.50 + .85 * fe) * (.72 + .56 * ti); esc = L('#241712') * (.6 + .9 * fe); c = t.mist(t.mist(am, ver, T_['preto']), esc, T_['claro']); c = t.mist(c, c * 1.5 + F32(.03), K('ponto')[..., 0] * .8); T_.poe((c * (1 + (fi - .5) * .35), .46 + .14 * n[..., 0], 0.0, 0.0), i(9))
    q = F32(.40) + F32(.62) * passo(.05, .95, fe[..., 0])[..., None]; c = q * (.70 + .60 * ti) * np.array([.94, 1.0, 1.02], F32); c = t.mist(c, np.array([.34, .30, .26], F32), K('ponto')[..., 0] * .9); T_.poe((c, .36 + .12 * n[..., 0], 0.0, 0.0), i(2, 22))
    # (the North's boards: lime wash thin on the wood, gone along the joints; the worm in soot)
    tb = L('#8a5f38') * (.60 + .60 * n) * (.8 + .4 * ti); cal = L('#e6dac0') * (.78 + .30 * n) * (.86 + .26 * ti); c = t.mist(cal, tb, np.clip(K('mancha')[..., 0] * .85, 0, 1)); c = t.mist(c, L('#17100c') * (.8 + .8 * n), T_['preto'] * (1 - .35 * T_['mancha'])); c = t.mist(c, cal * 1.05, T_['claro']); T_.poe((c, .66 + .14 * n[..., 0], 0.0, (fi[..., 0] - .5) * F32(.0002)), i(5))
    c = L('#e4c98a') * (.80 + .36 * n); c = t.mist(c, L('#3a1f10') * (.8 + .5 * n), np.clip(K('preto')[..., 0] * .85 + T_.fundo * .35, 0, 1)); T_.poe((c, .50 + .16 * n[..., 0], 0.0, 0.0), i(8)); T_.poe(t.madeira(T_, (0, 1, 0), '#8a5f38', '#4a2c18', rug=.62, cera=.1), i(10))
    T_.suja('#1c120b', .55, .10, 1 - .5 * i(6)); T_.gasta(.30, 1.25, -.05, 1 - i(6)); B.guarda_('escudos', r, T_.fim(ao=.95), A)



# ------------------------------ a helmet's skin ------------------------------
# (half of it, from the brow round to the nape; the other is the same turned over. segs: [(the angles, the lower edge there: fn(angle))…], 0 the brow;
# forma(angle, height) → (x, y, z); y1: the height where the edge is past everywhere; topo: the crown's)
MR = .110
# (half of a thing that is mirrored: its sculpted one goes a little past the middle, as the other half does — else the wear took the middle for an edge, and a
# pale line ran down every brow —, and its light one's light at the middle is the whole's)
dobra_ = lambda a: np.where(a < 0, -a, np.where(a > PI, TAU - a, a))
def alem(a): k = np.arange(1, 5) * .010 * FINO; return np.r_[-k[::-1] if a[0] < 1e-6 else [], a, PI + k if a[-1] > PI - 1e-6 else []]
def emenda(m): k = np.abs(m.V[:, 0]) < 2e-5; m.V[k, 0] = 0; m.N[k, 0] = 0; m.N[k] = f.nrm(m.N[k]); return m
def meia(segs, forma, y1, topo, baixo, cima, rel=None, uv0=0.0):
    L = []; arc = None
    for k, (a, ye) in enumerate(segs):
        a = np.asarray(a, float); A_, V = np.meshgrid(a, np.asarray(baixo[k], float), indexing='ij'); Y0 = ye(dobra_(a))[:, None]; Y = Y0 + (y1 - Y0) * V; L.append(_pele(forma, A_, Y, np.stack([A_ * MR + uv0 + k * .012, Y], -1), rel))
    a = np.unique(np.concatenate([np.asarray(q[0], float) for q in segs])); a = a[np.r_[True, np.diff(a) > 1e-6]]; y = y1 + (topo - y1) * np.sin(np.asarray(cima, float)); yd = np.linspace(y1, topo, 200); Pd = np.stack(forma(np.full(200, PI / 2), yd), -1); sd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pd, axis=0), axis=1))]; s_ = sd[-1] - np.interp(y, yd, sd)
    A_, Y = np.meshgrid(a, y, indexing='ij'); S_ = np.broadcast_to(s_, A_.shape); L.append(_pele(forma, A_, Y, np.stack([np.sin(A_) * S_ + uv0, np.cos(A_) * S_ - 1.0], -1), rel)); return f.limpa(junta(*L))
def _pele(forma, A_, Y, U, rel):
    Af = dobra_(A_); P = np.stack(np.broadcast_arrays(*forma(Af, Y)), -1); P[..., 0] = np.where(np.sin(Af) < 1e-9, 0, P[..., 0]) * np.where((A_ < 0) | (A_ > PI), -1, 1); m = f.grade(P, uv=U)
    if rel is not None: h, M = rel(Af, Y); m = m.desloca(np.broadcast_to(h, A_.shape).ravel(), m.normais()); m.A.update({k: np.broadcast_to(np.asarray(q, F32), A_.shape).ravel() for k, q in M.items()})
    return m
def bojo(ax, az, y0, topo, solta=None):   # (a bowl: straight up to y0, round over it; solta(a, y) → (how much wider, how far forward))
    def forma(a, y):
        a, y = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float)); q = np.sqrt(np.clip(1 - np.clip((y - y0) / (topo - y0), 0, 1) ** 2, 0, 1)); g, z = solta(a, y) if solta else (0, 0); return ax * q * (1 + g) * np.sin(a), y, az * q * (1 + g) * np.cos(a) + z
    return forma
dens = lambda a, m: np.concatenate([np.linspace(p_, q_, max(2, int(abs(q_ - p_) * MR / .0011 / FINO) + 1))[(1 if i else 0):] for i, (p_, q_) in enumerate(zip(a[:-1], a[1:]))]) if m else np.asarray(a, float)
dv = lambda h: np.linspace(0, 1, max(8, int(h / .0011 / FINO)))
beb = lambda P_: (lambda q: (lambda a: PchipI(q[:, 0], q[:, 1])(np.clip(a, q[0, 0], q[-1, 0]))))(np.asarray(P_, float))   # (a smooth lower edge through its points)
def elmo(b, n, id, segs, forma, y1, topo, vs, cima, rel, peso=1.0, gaiola=.0060, forro=.962, vf=None):
    """Its skin, high and light, both halves; its lining, seen through its openings (vf: its rows, where the skin opens out at the neck and a straight one came through it)."""
    alto_ = [dv(y1 - float(np.min(ye(np.asarray(a, float))))) for a, ye in segs]; al = meia([(alem(dens(a, 1)), ye) for a, ye in segs], forma, y1, topo, alto_, np.linspace(0, PI / 2, max(30, int(.17 / .0011 / FINO))), rel); le = emenda(f.fecha_normais(meia(segs, forma, y1, topo, vs, cima), 64)); b.poe(n, al, le, id=id, gaiola=gaiola, peso=peso)
    dentro = lambda a, y: (lambda P: (P[0] * forro, P[1] - .0012 * (P[1] > y1), P[2] * forro))(forma(a, y)); fo = lambda k, c: (lambda m: (setattr(m, 'F', m.F[:, ::-1]), m)[1])(meia([(a if k else dens(a, 1)[::3], ye) for a, ye in segs], dentro, y1, topo, (vf or [(0, 1)] * len(segs)) if k else [np.linspace(0, 1, 24)] * len(segs), c)); b.poe(n + '-forro', fo(0, np.linspace(0, PI / 2, 40)), emenda(f.fecha_normais(fo(1, (0, .55, 1.1, PI / 2)), 80)), id=40, gaiola=.0050, peso=.34); return [(n, I, ESPELHO), (n + '-forro', I, ESPELHO)]
def cinta(b, n, id, segs, forma, larg, fora_, le_=None, rel=None, peso=1.0):
    """A band along its lower edge, so wide."""
    def g(m):
        L = []
        for k, (a, ye) in enumerate(segs): a = alem(dens(a, m)) if m else dens(a, m); A_, V = np.meshgrid(a, np.linspace(0, 1, max(8, int(larg / .0011 / FINO)) if m else 2), indexing='ij'); Y = ye(dobra_(a))[:, None] + larg * V; q = _pele(forma, A_, Y, np.stack([A_ * MR + k * .012, V * larg], -1), rel if m else None); q.V = q.V + q.normais() * fora_; q.V[(np.sin(dobra_(A_)) < 1e-9).ravel(), 0] = 0; L.append(q)
        return junta(*L)
    b.poe(n, g(1), emenda(f.fecha_normais(g(0), 64)), id=id, gaiola=.0045, peso=peso); return (n, I, ESPELHO)
def fio_de_crina(s, v, seed, L=.06): return .5 + .5 * np.sin(s * 2600 + 9 * rd(s, v * .10, 0 * s, .010, seed, 2) + 2.2 * np.sin(v * 40 + seed)) * .5 + .9 * rd(s, v * .06, 0 * s, .0035, seed + 1, 2)
def crina(b, n, C, alto, larg, cx=.0110, lod_n=9, tomba=0.0, seed=1):
    """A brush of horsehair along the line C (y, z) over a crown, alto(t) long, larg wide; under it the painted box that holds it."""
    C = np.asarray(C, float); cam = via(np.stack([0 * C[:, 0], C[:, 0], C[:, 1]], 1), 400)
    def g(nt, det, v0, v1, w0, w1, nv, topo_):
        t_ = np.linspace(0, 1, nt); P = np.stack([np.interp(t_, np.linspace(0, 1, 400), cam[:, i]) for i in range(3)], 1); tc = f.nrm(np.gradient(cam, axis=0)); tg = f.nrm(np.stack([np.interp(t_, np.linspace(0, 1, 400), tc[:, i]) for i in range(3)], 1)); nn = np.stack([0 * t_, -tg[:, 2], tg[:, 1]], 1); nn = nn * np.sign((nn * (P - [0, .16, 0])).sum(1).mean()); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; h = alto(t_) if callable(alto) else np.full(nt, alto)
        vv = np.linspace(0, 1, nv); L_, V = np.meshgrid(t_, vv, indexing='ij'); H = v0 + (v1 * h[:, None] - v0) * V if callable(alto) and topo_ else v0 + (v1 - v0) * V; Q = P[:, None] + nn[:, None] * H[..., None] + tg[:, None] * (tomba * H * V)[..., None]; X = w0 + (w1 - w0) * V; d = 0; M = {}
        if det and topo_: S = s_[:, None] + 0 * V; q = fio_de_crina(S, H, seed); d = .0018 * (q - .5) + .0016 * rd(S, 0 * H, 0 * S, .012, seed + 4, 2); M = dict(tom=np.clip(.5 + .9 * (q - .5) + .8 * rd(S, 0 * H, 0 * S, .010, seed + 2, 2), 0, 1), mancha=V)
        elif det: S = s_[:, None] + 0 * V; M = dict(preto=(np.floor(S / .0125) % 2 == 0) * 1.0, claro=(np.floor(S / .0125) % 2 == 1) * 1.0, tom=0 * V + .5)
        Q[..., 0] = X + d; U = np.stack([s_[:, None] + 0 * V, H], -1); m = [f.grade(Q, uv=U, A={k: z.ravel() for k, z in M.items()})]
        if topo_:   # (its cut top, up to the middle)
            e = Q[:, -1]; m.append(f.grade(np.stack([e, e * [0, 1, 1] + nn * .0022], 1), uv=np.stack([np.stack([s_, 0 * s_ + 1.0], 1), np.stack([s_, 0 * s_ + 1.0 + X[:, -1]], 1)], 1), A={k: np.stack([z[:, -1], z[:, -1]], 1).ravel() for k, z in M.items()}))
        m = junta(*m); m = m if (m.normais()[:, 0]).sum() > 0 else (setattr(m, 'F', m.F[:, ::-1]), m)[1]; p_ = []
        for i, z in ((0, -1), (-1, 1)): e = Q[i]; q = f.grade(np.stack([e, e * [0, 1, 1]], 1), uv=np.stack([np.stack([H[i], 0 * vv + 2.0 + i], 1), np.stack([H[i], 0 * vv + 2.0 + i + X[i]], 1)], 1), A={k: np.stack([w_[i], w_[i]], 1).ravel() for k, w_ in M.items()}); p_.append(q if (q.normais() @ tg[i]).sum() * z > 0 else (setattr(q, 'F', q.F[:, ::-1]), q)[1])   # (its two ends: open, one looked into it)
        return junta(m, *p_)
    nt = max(60, int(np.linalg.norm(np.diff(cam, axis=0), axis=1).sum() / .0009 / FINO)); b.poe(n, g(nt, True, cx, 1.0, larg * .42, larg * .62, max(24, int(.07 / .0016 / FINO)), True), f.fecha_normais(g(lod_n + 1, False, cx, 1.0, larg * .42, larg * .62, 2, True), 70), id=15, gaiola=.0060, peso=.95); b.poe(n + '-caixa', g(nt, True, .0, cx + .0010, larg * .38, larg * .44, 8, False), f.fecha_normais(g(lod_n + 1, False, .0, cx + .0010, larg * .38, larg * .44, 2, False), 70), id=41, gaiola=.0040, peso=1.0)



# ------------------------------ the helmets ------------------------------
CIMA = (0, .38, .76, 1.14, PI / 2); tom_ = lambda x, y, z, e=.04, s=5: np.clip(.5 + 1.2 * rd(x, y, z, e, s, 2), 0, 1)
def martelado(P): return .00045 * rd(P[0], P[1], P[2], .014, 4, 2) + .00025 * rd(P[0], P[1], P[2], .005, 9, 1)
def elmo_grego(b):
    """One sheet of bronze down to the jaw: the nose's guard, the eyes, the long cheeks; a brush of horsehair from the brow to the back."""
    def solta(a, y): return np.where(a > 1.6, .17 * passo(.075, .0, y) * passo(1.7, 2.4, a), 0) - .05 * passo(.15, .0, y) * (a < 1.2), .014 * np.clip((.15 - y) / .15, 0, 1) * (a < 1.3) * np.cos(np.minimum(a, 1.3)) + .010 * np.clip((.17 - y) / .11, 0, 1) * (a < .1101)
    base = bojo(.100, .120, .150, .278, solta)
    def forma(a, y): a, y = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float)); return base(np.where(a > .40, a - .24 * np.clip((.15 - y) / .15, 0, 1) ** 1.2 * np.clip(1 - (a - .40) / .55, 0, 1), a), y)
    segs = [((0, .11), lambda a: .060 + .010 * (a / .11) ** 2), ((.11001, .20, .31, .39999), lambda a: .150 + .018 * np.sin(PI * np.clip((a - .11) / .29, 0, 1)) ** .8), ((.40, .60, .90, 1.25, 1.70, 2.30, PI), beb([(.40, .012), (.52, .000), (.75, .004), (1.0, .030), (1.25, .061), (1.45, .065), (1.7, .042), (2.2, .022), (PI, .016)]))]
    def rel(a, y):
        P = forma(a, y); d = np.minimum.reduce([np.where(a < .1100, np.minimum(y - segs[0][1](a), np.where(y < .152, (.11 - a) * MR, 9)), 9), np.where((a > .1100) & (a < .40), y - segs[1][1](a), 9), np.where(a >= .3999, np.minimum(y - segs[2][1](a), np.where(y < .152, (a - .40) * MR, 9)), 9)])
        so = .186 + .017 * np.sin(PI * np.clip(a / .84, 0, 1)) - .010 * np.clip(a / .84, 0, 1); h = .0015 * passo(.0072, .0058, d) - .0008 * gau(d - .0098, .0011) + .0034 * gau(y - so, .0042) * passo(.92, .80, a) + .0030 * gau(P[0], .0052) * passo(.175, .195, y)
        r = np.hypot((a - .72) * MR, y - .092); h = h + .0012 * gau(((np.arctan2(y - .092, (a - .72) * MR) / TAU - np.log(np.maximum(r, 1e-4) / .004) * .42) % 1 - .5) * r * 1.9, .0016) * passo(.023, .020, r) * passo(.002, .004, r); return h + martelado(P), dict(tom=tom_(*P))
    C = [(.236, .094), (.264, .062), (.278, .015), (.274, -.038), (.248, -.088), (.200, -.122), (.140, -.136), (.080, -.146), (.030, -.156)]; ms = elmo(b, 'corinto', 6, segs, forma, .186, .278, [(0, .5, 1), (0, 1), (0, .35, .70, 1)], CIMA, rel, vf=[(0, 1), (0, 1), (0, .35, .70, 1)])
    crina(b, 'corinto-crina', C, lambda u: .030 + .058 * np.sin(PI * np.clip(u * 1.02 + .10, 0, 1)) ** .75, .0245, seed=3, tomba=-.30); b.monta('elmo-grego-m', ms[0], anc=dict(copa=(0, 0.268, 0)), lod=70); b.monta('elmo-grego', ms[1], ('corinto-crina-caixa', I, ESPELHO), lod=0); b.monta('elmo-grego-cor', ('corinto-crina', I, ESPELHO), lod=0); b.perto['elmo-grego-m'] = [((0, .13, .05), .30, 30, 6)]
def bochecha(b, n, id, az0, topo, seed, larg=.70, fundo=0.0):
    """A cheek-piece hung from the rim: its front edge cut in two scallops, a boss beaten up in it, its edge raised."""
    fr = lambda y: .40 + .17 * np.abs(np.sin(PI * np.clip((topo - y) / topo, 0, 1) * 1.6)) * passo(topo, topo * .6, y) ; tr = lambda y: .40 + larg * (1 - .55 * np.clip(1 - y / topo, 0, 1) ** 2.2)
    def g(na, ny, det, k=1.0):
        v = np.linspace(0, 1, ny) if np.isscalar(ny) else np.asarray(ny, float); y = fundo + (topo - fundo) * np.sin(v * PI / 2) ** 1.0; U, Y = np.meshgrid(np.linspace(0, 1, na), y, indexing='ij'); yy = np.broadcast_to(y, U.shape); s_ = (yy - fundo) / (topo - fundo); fe = np.sqrt(np.clip(1 - np.clip(1 - s_ / .16, 0, 1) ** 2, 0, 1)); a0, a1 = fr(yy), tr(yy); m_ = (a0 + a1) / 2; A_ = m_ + (U - .5) * (a1 - a0) * (.25 + .75 * fe); q = 1 - .16 * (1 - s_) ** 1.5
        X, Z = .101 * q * np.sin(A_) * k, az0 * (1 - .06 * (1 - s_)) * np.cos(A_) * k; m = f.grade(np.stack([X, yy, Z], -1), uv=np.stack([A_ * MR, yy], -1))
        if det: d = np.minimum.reduce([(A_ - (m_ - (a1 - a0) / 2 * (.25 + .75 * fe))) * MR, ((m_ + (a1 - a0) / 2 * (.25 + .75 * fe)) - A_) * MR, yy - fundo]); r = np.hypot((A_ - m_) * MR, yy - topo * .56); h = .0013 * passo(.0060, .0048, d) + .0032 * dom(r, .0135) + .0008 * gau(r - .0180, .0012) + .0006 * gau(yy - topo * .90, .0010); m = m.desloca((h + .0004 * rd(X, yy, Z, .012, seed, 2)).ravel(), m.normais()); m.A.update(tom=tom_(X, yy, Z).ravel().astype(F32))
        return m
    b.poe(n, g(max(16, int(.08 / .0011 / FINO)), max(24, int(topo / .0011 / FINO)), True), f.fecha_normais(g(4, (0, .10, .38, .68, 1.0), False), 70), id=id, gaiola=.0050, peso=.95); tras = lambda m: (setattr(m, 'F', m.F[:, ::-1]), m)[1]; b.poe(n + '-dentro', tras(g(14, 24, False, .972)), f.fecha_normais(tras(g(3, (0, .12, .55, 1.0), False, .972)), 80), id=40, gaiola=.0050, peso=.30); return [(n, I, ESPELHO), (n + '-dentro', I, ESPELHO)]
def elmo_romano(b):
    """The legion's: a bowl with beaten brows, a bar across its front, a broad guard for the neck, hinged cheeks; the brush of hair set across it, from ear to ear."""
    forma = bojo(.101, .121, .137, .262); segs = [((0, .38, .76, 1.15), lambda a: .123 + 0 * a), ((1.15001, 1.40, 1.64999), lambda a: .123 + .024 * np.sin(PI * np.clip((a - 1.15) / .5, 0, 1)) ** .7), ((1.65, 2.10, 2.60, PI), beb([(1.65, .120), (1.80, .078), (2.0, .064), (2.4, .060), (PI, .058)]))]
    def rel(a, y):
        P = forma(a, y); so = np.stack([gau(y - (.158 + .020 * np.sin(PI * np.clip((a - .10) / .95, 0, 1)) + .0065 * k), .0021) for k in range(3)], 0).max(0) * passo(.08, .16, a) * passo(1.12, .95, a); nu = np.stack([gau(y - q, .0024) for q in (.088, .101, .114, .127)], 0).max(0) * passo(1.95, 2.15, a); r = np.hypot((a - 1.22) * MR, y - .178); return .0021 * so + .0019 * nu + .0024 * dom(r, .0085) + .0010 * gau(r - .0118, .0010) - .0007 * gau(y - .206, .0010) + .0014 * passo(.0052, .0042, y - segs[0][1](a)) * (a < 1.15) + martelado(P), dict(tom=tom_(*P))
    ms = elmo(b, 'legiao', 6, segs, forma, .150, .262, [(0, 1), (0, 1), (0, .5, 1)], CIMA, rel); bo = bochecha(b, 'legiao-face', 6, .119, .126, 6)
    def aba(na, nr, det, baixo=0):
        a = np.linspace(1.72, PI, na); r = np.linspace(0, 1, nr); A_, R_ = np.meshgrid(a, r, indexing='ij'); w = .064 * passo(1.72, 2.25, a)[:, None] ** .55 + .004; q = 1 + R_ * w / .115; X, Z = .101 * q * np.sin(A_), .121 * q * np.cos(A_); Y = .060 - .012 * R_ ** 1.6 - baixo * .0026; m = f.grade(np.stack([X, Y, Z], -1), uv=np.stack([X, Z - baixo * .3], -1))
        if (m.normais()[:, 1].mean() > 0) == bool(baixo): m.F = m.F[:, ::-1]
        if det: h = .0014 * passo(.90, .93, R_) + .0016 * gau(R_ - .45, .035) + .0012 * gau(R_ - .60, .03) + .0022 * dom(np.hypot((A_ - 2.62) * .15, (R_ - .30) * .064), .0060); m = m.desloca((h + .0004 * rd(X, Y, Z, .012, 6, 2)).ravel(), m.normais()); m.A.update(tom=tom_(X, Y, Z).ravel().astype(F32))
        return m
    b.poe('legiao-aba', aba(nf(.20), nf(.07), True), f.fecha_normais(aba(6, 3, False), 70), id=6, gaiola=.0050, peso=.95); b.poe('legiao-aba-b', aba(12, 5, False, 1), f.fecha_normais(aba(5, 2, False, 1), 70), id=6, gaiola=.0050, peso=.30)
    barra = lambda n: (lambda a: np.stack([.1055 * np.sin(a), .151 + .004 * np.cos(a), .1255 * np.cos(a)], 1))(np.linspace(0, 1.32, n)); sec = lambda k: f.redonda(k, 1.0) * [.0085, .0062]; bv = f.varre(sec(n_(44, 12)), barra(n_(260, 40)), up=(0, 1, 0)); bv.A['tom'] = np.full(len(bv.V), .6, F32); b.poe('legiao-barra', bv, f.vara(sec(4) * 1.08, barra(5), up=(0, 1, 0), pontas=True), id=6, gaiola=.0040, peso=.9)
    # (the brush: from ear to ear; its line lies in the plane of the ears)
    U_ = np.linspace(0, 1.50, 200); Cx = np.stack([.1035 * np.sin(U_), .137 + .1275 * np.cos(U_)], 1); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(Cx, axis=0).T))]
    def leque(nt, nv, det, caixa=False):
        t_ = np.linspace(0, 1, nt); P = np.stack([np.interp(t_ * s_[-1], s_, Cx[:, k]) for k in (0, 1)], 1); g = np.gradient(Cx, s_, axis=0); g = np.stack([np.interp(t_ * s_[-1], s_, g[:, k]) for k in (0, 1)], 1); nn = f.nrm(np.stack([-g[:, 1], g[:, 0]], 1)); nn *= np.sign((nn * (P - [0, .14])).sum(1))[:, None]; nn[0] = (0, 1); P[0, 0] = 0; h = (.030 + .046 * np.cos(t_ * PI / 2) ** .6) if not caixa else np.full(nt, .0125); L = []
        for sg in (1, -1):
            V = np.linspace(0, 1, nv); T_, V_ = np.meshgrid(t_, V, indexing='ij'); H = (.0118 + (h[:, None] - .0118) * V_) if not caixa else (-.004 + (h[:, None] + .004) * V_); z = (.0085 + .0050 * V_) if not caixa else (.0082 + 0 * V_); S = T_ * s_[-1]; M = {}; d = 0
            if det and not caixa: q = fio_de_crina(S * 1.0, H, 5 + sg); d = .0018 * (q - .5) + .0016 * rd(S, 0 * H, 0 * S, .012, 6 + sg, 2); M = dict(tom=np.clip(.5 + .9 * (q - .5) + .8 * rd(S, 0 * H, 0 * S, .010, 8 + sg, 2), 0, 1), mancha=V_)
            elif det: M = dict(preto=(np.floor(S / .0125) % 2 == 0) * 1.0, claro=(np.floor(S / .0125) % 2 == 1) * 1.0, tom=0 * V_ + .5)
            Q = np.stack([P[:, None, 0] + nn[:, None, 0] * H, P[:, None, 1] + nn[:, None, 1] * H, sg * (z + d)], -1); m = f.grade(Q, uv=np.stack([S, H + sg * .2], -1), A={k: x.ravel() for k, x in M.items()}); m = m if m.normais()[:, 2].sum() * sg > 0 else (setattr(m, 'F', m.F[:, ::-1]), m)[1]; L.append(m)
            if not caixa: e = Q[:, -1]; cc = np.stack([e, e * [1, 1, 0] + np.stack([nn[:, 0], nn[:, 1], 0 * t_], 1) * .002], 1); m = f.grade(cc, uv=np.stack([np.stack([t_ * s_[-1], 0 * t_ + 1.0 + sg * .1], 1), np.stack([t_ * s_[-1], 0 * t_ + 1.013 + sg * .1], 1)], 1), A={k: np.stack([x[:, -1], x[:, -1]], 1).ravel() for k, x in M.items()}); m = m if (m.normais() * (m.V - [0, .14, 0])).sum() > 0 else (setattr(m, 'F', m.F[:, ::-1]), m)[1]; L.append(m)
            e = Q[-1]; m = f.grade(np.stack([e, e * [1, 1, 0]], 1), uv=np.stack([np.stack([H[-1], 0 * V + 3.0 + sg * .1], 1), np.stack([H[-1], 0 * V + 3.0 + sg * .1 + np.abs(Q[-1, :, 2])], 1)], 1), A={k: np.stack([x[-1], x[-1]], 1).ravel() for k, x in M.items()}); L.append(m if (m.normais()[:, 1]).sum() < 0 else (setattr(m, 'F', m.F[:, ::-1]), m)[1])   # (its end, at the ear)
        return junta(*L)
    b.poe('legiao-crina', leque(max(60, int(s_[-1] / .0009 / FINO)), 30, True), f.fecha_normais(leque(7, 2, False), 60), id=15, gaiola=.0060, peso=.95); b.poe('legiao-caixa', leque(max(60, int(s_[-1] / .0012 / FINO)), 8, True, True), f.fecha_normais(leque(7, 2, False, True), 60), id=41, gaiola=.0040, peso=1.0)
    b.monta('elmo-romano-m', ms[0], bo[0], ('legiao-aba', I, ESPELHO), ('legiao-aba-b', I, ESPELHO), ('legiao-barra', I, ESPELHO), anc=dict(copa=(0, 0.252, 0)), lod=130); b.monta('elmo-romano', ms[1], bo[1], ('legiao-caixa', I, ESPELHO), lod=0); b.monta('elmo-romano-cor', ('legiao-crina', I, ESPELHO), lod=0); b.perto['elmo-romano-m'] = [((0, .13, .05), .30, 30, 6)]
def escamado(a, s, na, ds):
    """Scales in rows that lie one over the next downwards, na round the half, a row every ds: (how high, their rib)."""
    r0 = np.floor(s / ds); best = np.full(a.shape, -9.0); rb = np.zeros(a.shape)
    for k in (1, 0, -1): r = r0 + k; u = (a / PI * na + .5 * (r % 2)) % 1 * 2 - 1; v = ((r + 1) * ds - s) / (ds * 1.75); e = 1 - .30 * np.abs(u) ** 2.4; ok = (v < e) & (v > -.8); h = .0014 * v + .0005 * np.sqrt(np.clip((e - v) * ds * 1.75 / .0016, 0, 1)) - .0003 * u * u + .0010 * k; m = ok & (h > best); best = np.where(m, h, best); rb = np.where(m, gau(u, .09), rb)
    return np.where(best > -8, best, 0), rb
def elmo_egipcio(b):
    """A close cap that goes down to the nape, small scales sewn on quilted linen; a dyed band at its brow, its two ends hanging behind."""
    forma = bojo(.099, .121, .112, .250, lambda a, y: (.05 * passo(.10, .02, y) * passo(1.8, 2.6, a), 0)); ye = beb([(0, .122), (.55, .120), (.95, .108), (1.25, .086), (1.6, .062), (2.0, .038), (2.5, .024), (PI, .020)]); segs = [((0, .45, .90, 1.30, 1.75, 2.35, PI), ye)]
    def rel(a, y): P = forma(a, y); s_ = np.where(y > .112, .112 + .150 * np.arcsin(np.clip((y - .112) / .138, 0, 1)) / (PI / 2) * 1.10, y); h, r = escamado(a, s_, 17, .0145); return h * passo(.0245, .0260, y - ye(a)) + .0002 * rd(*P, .004, 3, 1), dict(tom=np.clip(.55 + .8 * rd(*P, .016, 5, 1), 0, 1))
    ms = elmo(b, 'nilo', 6, segs, forma, .136, .250, [(0, .5, 1)], CIMA, rel); fa = cinta(b, 'nilo-faixa', 1, segs, forma, .0250, .0022, rel=lambda a, y: (.0007 * np.abs(np.sin((y - ye(a)) * TAU / .0062)) ** .7, dict(claro=passo(.0032, .0024, np.abs(y - ye(a) - .0125)) * 1.0, preto=passo(.0014, .0009, np.abs(np.abs(y - ye(a) - .0125) - .0052)) * 1.0, tom=.5 + 0 * a)))
    def ponta(n, m, det): t_, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, m), indexing='ij'); w = .0095 + .0030 * t_; X = .012 + .016 * t_ + V * w; Y = .044 - .036 * t_ ** 1.1; Z = -.1285 - .012 * t_ - .004 * np.sin(t_ * 5); g = f.grade(np.stack([X, Y, Z], -1), uv=np.stack([V * w, t_ * .045], -1), A=dict(claro=(passo(.30, .22, np.abs(V)) * 1.0).ravel(), preto=(passo(.10, .06, np.abs(np.abs(V) - .48))).ravel(), tom=(.5 + 0 * V).ravel()) if det else None); return g if g.normais()[:, 2].mean() < 0 else (setattr(g, 'F', g.F[:, ::-1]), g)[1]
    b.poe('nilo-ponta', ponta(30, 16, True), f.fecha_normais(ponta(3, 2, False), 80), id=1, gaiola=.0040, peso=1.0); b.monta('elmo-egipcio-m', ms[0], anc=dict(copa=(0, 0.240, 0)), lod=70); b.monta('elmo-egipcio', ms[1], lod=0); b.monta('elmo-egipcio-cor', fa, ('nilo-ponta', I, ESPELHO), lod=0); b.perto['elmo-egipcio-m'] = [((0, .13, .05), .30, 30, 6)]
def pluma_(b, n, L, w, curva, id, ts=(0, .22, .58, .86, .985)):
    """A feather that is seen from both its sides."""
    al = f.pena(L, w, curva, .16, (nf(L * 1.1), max(15, nf(w * 1.4)))); al.V[:, 2] *= .5; U = al.V[:, 1] / L; sx = np.abs(al.V[:, 0] - curva * L * U ** 2) / w * 2; g = al.V[:, 1] - sx * .012; al.V[:, 2] += .0004 * np.sin(g * 1500) * (sx > .10); al.A = dict(ponto=passo(.095, .060, sx).astype(F32), mancha=U.astype(F32), tom=np.clip(.5 + .34 * np.sin(g * 1500), 0, 1).astype(F32)); vi = lambda m: (lambda q: (setattr(q, 'F', q.F[:, ::-1]), setattr(q, 'V', q.V - [0, 0, .0012]), q)[2])(m.copia())
    le = pena_leve(L, w, curva, .16, ts); le.V[:, 2] *= .5; b.poe(n, al, f.fecha_normais(le, 80), id=id, gaiola=.0060, peso=1.0); b.poe(n + '-v', vi(al), f.fecha_normais(vi(le), 80), id=id, gaiola=.0060, peso=.6)
def elmo_asteca(b):
    """The eagle: a head of carved wood under small feathers, the face looks out of its open beak; long feathers fall back from the crown."""
    forma = bojo(.106, .124, .160, .272, lambda a, y: (.06 * np.sin(PI * np.clip(y / .16, 0, 1)) * passo(.7, 1.3, a), .010 * passo(.15, .0, y) * (a < 1.4))); ye = beb([(0, .176), (.55, .172), (.72, .150), (.86, .090), (.98, .030), (1.15, .004), (1.5, .0), (2.1, .012), (PI, .020)]); segs = [((0, .35, .66, .80, .92, 1.15, 1.60, 2.30, PI), ye)]
    def rel(a, y): P = forma(a, y); s_ = np.where(y > .160, .160 + .135 * np.arcsin(np.clip((y - .160) / .112, 0, 1)) / (PI / 2) * 1.15, y); h, r = escamado(a, s_, 14, .0190); return h * 1.25, dict(ponto=r, tom=np.clip(.5 + 1.1 * rd(*P, .013, 5, 1), 0, 1), mancha=np.clip(.5 + 1.4 * rd(*P, .05, 8, 2) + .5 * passo(.02, .0, y - ye(a)), 0, 1))
    ms = elmo(b, 'aguia', 42, segs, forma, .182, .272, [(0, .33, .66, 1)], CIMA, rel)
    def bico(C, w, h, nt, na, det, k=1.0):   # (half a beak along C (y, z): an arch over it)
        cam = via(np.array([(0, y_, z_) for y_, z_ in C], float), 300); t_ = np.linspace(0, 1, nt); P = np.stack([np.interp(t_, np.linspace(0, 1, 300), cam[:, i]) for i in range(3)], 1); tg = f.nrm(np.gradient(P, axis=0)); nn = np.stack([0 * t_, tg[:, 2], -tg[:, 1]], 1) * k; W_, H_ = np.interp(t_, np.linspace(0, 1, len(w)), w), np.interp(t_, np.linspace(0, 1, len(h)), h); a = np.linspace(0, PI / 2, na); X = W_[:, None] * np.sin(a) ** .8; Q = P[:, None] + nn[:, None] * (H_[:, None] * np.cos(a) ** .9)[..., None]; Q[..., 0] = X; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        m = f.grade(Q, uv=np.stack([np.broadcast_to(s_[:, None], X.shape), a * .045 + 0 * X], -1)); m = m if (m.normais() * (m.V - P.mean(0) + [0, .02 * k, 0])).sum() > 0 else (setattr(m, 'F', m.F[:, ::-1]), m)[1]; m = f.limpa(m)
        if det: q = m.V; d = np.abs(q[:, 0]); m = m.desloca(.0009 * np.sin(np.linalg.norm(q - [0, .20, .02], axis=1) * 420) * .4 + .0004 * rd(q[:, 0], q[:, 1], q[:, 2], .010, 3, 2) + .0012 * gau(d - .004, .003), m.normais()); m.A.update(tom=tom_(q[:, 0], q[:, 1], q[:, 2], .03).astype(F32))
        return m
    BC = [(.206, .080), (.216, .118), (.210, .158), (.188, .192), (.150, .208), (.112, .204)]; bw, bh = [.070, .064, .052, .038, .020, .003], [.026, .032, .032, .028, .018, .004]; b.poe('aguia-bico', bico(BC, bw, bh, 160, 60, True), emenda(f.fecha_normais(bico(BC, bw, bh, 7, 4, False), 75)), id=6, gaiola=.0060, peso=1.1)
    BB = [(.046, .066), (.024, .104), (.017, .140), (.026, .168)]; cw, ch = [.088, .066, .036, .003], [.026, .024, .015, .003]; dv_ = lambda m: (setattr(m, 'F', m.F[:, ::-1]), m)[1]; BD = [(.0475, .066), (.0262, .104), (.0195, .1385), (.0268, .1635)]; b.poe('aguia-bico-d', dv_(bico(BD, [q - .0030 for q in cw[:3]] + [.002], [q - .0034 for q in ch[:3]] + [.001], 60, 30, False, -1)), emenda(f.fecha_normais(dv_(bico(BD, [q - .0030 for q in cw[:3]] + [.002], [q - .0034 for q in ch[:3]] + [.001], 5, 4, False, -1)), 75)), id=43, gaiola=.0050, peso=.5); b.poe('aguia-bico-b', bico(BB, cw, ch, 90, 50, True, -1), emenda(f.fecha_normais(bico(BB, cw, ch, 5, 4, False, -1), 75)), id=6, gaiola=.0060, peso=1.0)
    boca = lambda C, w, n, k: (lambda cam: (lambda W_: f.grade(np.stack([np.stack([0 * W_, cam[:, 1] - .001 * k, cam[:, 2]], 1), np.stack([W_ * .97, cam[:, 1] - .001 * k, cam[:, 2]], 1)], 1), uv=np.stack([np.stack([cam[:, 2], 0 * W_ + k], 1), np.stack([cam[:, 2], W_ + k], 1)], 1), vira=k > 0))(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)))(via(np.array([(0, y_, z_) for y_, z_ in C], float), n)); vira_ = lambda m, k: m if (m.normais()[:, 1].sum() < 0) == (k > 0) else (setattr(m, 'F', m.F[:, ::-1]), m)[1]
    b.poe('aguia-boca', vira_(boca(BC, bw, 60, 1), 1), f.fecha_normais(vira_(boca(BC, bw, 7, 1), 1), 80), id=43, gaiola=.0050, peso=.5)
    OL = [(.0190, .0), (.0190, .0026), (.0168, .0046), (.0136, .0042), (.0100, .0060), (.0050, .0076), (.0, .0080)]; ro = raio_(OL); ol = f.torno(liso(OL, n_(120, 24)), n_(260, 40), lambda u, v, a, y: (.0004 * np.sin(a * 24) ** 2 * (ro(v) > .0148), dict(preto=passo(.0062, .0056, ro(v)) * 1.0 + gau(ro(v) - .0124, .0010), claro=0 * v, tom=0 * v + .5))); po = np.array(forma(.80, .214)).ravel(); no = f.nrm(np.array([.80, .22, .52])); eu = f.nrm(np.cross([0, 1.0, 0], no)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = eu, no, np.cross(eu, no); M[:3, 3] = po - no * .004; b.poe('aguia-olho', ol, f.torneado([(.0193, .0), (.0170, .0046), (.0100, .0060), (.0, .0082)], 9, quina=80), id=44, gaiola=.0040, peso=1.2)
    pluma_(b, 'aguia-pluma', .215, .044, .10, 2); r_ = RNG(9); pl = [T(math.sin(g) * .030, .252 - .010 * abs(g), -.030 - .020 * abs(math.cos(g)), 0, 0, 0) @ f.mat(f.rot_y(g + PI)) @ f.mat(f.rot_x(-.62 - .30 * abs(g) + r_.uniform(-.06, .06))) @ f.mat(np.eye(3), s=float(1 - .16 * abs(g))) for g in np.linspace(-1.05, 1.05, 7)]
    b.monta('elmo-asteca', *ms, ('aguia-boca', I, ESPELHO), ('aguia-bico-d', I, ESPELHO), ('aguia-olho', M, ESPELHO @ M), anc=dict(copa=(0, 0.262, 0)), lod=200); b.monta('elmo-asteca-m', ('aguia-bico', I, ESPELHO), ('aguia-bico-b', I, ESPELHO), lod=0); b.monta('elmo-asteca-cor', ('aguia-pluma', *pl), ('aguia-pluma-v', *pl), lod=0); b.perto['elmo-asteca'] = [((0, .15, .05), .34, 30, 6)]
def elmo_nordico(b):
    """Four plates of iron riveted under bands, a guard round the eyes like a mask, a curtain of mail about the neck."""
    forma = bojo(.099, .119, .150, .266); segs = [((0, .40, .80, 1.25, 1.75, 2.40, PI), lambda a: .128 + 0 * a)]
    def rel(a, y):
        P = forma(a, y); rx, rz = np.abs(P[0]), np.abs(P[2]); ba = np.maximum.reduce([passo(.0135, .0122, rx), passo(.0135, .0122, rz) * (y > .150), passo(.152, .1508, y)]); re = np.maximum.reduce([dom(np.hypot(np.abs(rx - .0092), (np.arctan2(P[2], y - .13) / .16 % 1 - .5) * .020), .0024) * (rx < .0135), dom(np.hypot(np.abs(rz - .0092), (np.arctan2(P[0], y - .13) / .18 % 1 - .5) * .020), .0024) * (rz < .0135) * (y > .155), dom(np.hypot((a * MR / .0230 % 1 - .5) * .0230, y - .140), .0030)])
        return .0022 * ba + .0015 * re + .0004 * gau(y - .1475, .0008) + .0006 * rd(*P, .012, 6, 2) * (1 - ba), dict(tom=np.clip(.42 + .30 * ba + .9 * rd(*P, .04, 5, 2), 0, 1))
    ms = elmo(b, 'norte', 6, segs, forma, .152, .266, [(0, 1)], CIMA, rel, gaiola=.0060)
    # (the mask: two rings and the nose between them, cut from a plate and bent to the brow)
    w0, h0 = .172, .098; D = Des(w0, h0, 3000); x, y = coord(D, h0 / 2); ce = [np.hypot((np.abs(x) - .0365) / 1.12, y - .046)]; fora_ = np.maximum.reduce([passo(.0330, .0322, ce[0]), passo(.0012, -.0004, np.maximum(np.abs(x) - .0125 + (.074 - y) * .055, np.abs(y - .044) - .044)), passo(.0012, -.0004, np.maximum(np.abs(x) - .080 * np.sqrt(np.clip(1 - (np.clip(y - .066, 0, 1) / .040) ** 2, 0, 1)), np.abs(y - .080) - .014))]); furo = passo(.0212, .0220, ce[0]); mk = (fora_ > .5) & (furo > .5); so = gau(ce[0] - .0268, .0036); H = .0018 * so + .0010 * gau(np.abs(x) - .0, .0030) * (y < .066) + .0007 * np.abs(np.sin(np.arctan2(y - .046, np.abs(x) - .0365) * 13)) ** .6 * so + .0012 * gau(y - .079, .0045); Di = f.distancia(mk, w0); al, le = f.recorte(H.astype(F32), Di, w0, h0, .0036, quinas=84, miolo=14, passo_=.0009 * FINO, verso=False)
    dob = lambda m: (lambda V: (setattr(m, 'V', V), m)[1])((lambda a: np.stack([(.1035 + m.V[:, 2]) * np.sin(a), m.V[:, 1] + .062, (.1235 + m.V[:, 2]) * np.cos(a) + .010 * np.clip((.128 - m.V[:, 1] - .062) / .06, 0, 1)], 1))(m.V[:, 0] / .108)); al.A['tom'] = np.full(len(al.V), .62, F32); b.poe('norte-mascara', dob(al), f.fecha_normais(dob(le), 60), id=6, gaiola=.0050, peso=1.05); ma = dob(le.copia()) if False else None
    def malha(na, nv, det, k=1.0):
        a = np.linspace(.66, PI, na); V = np.linspace(0, 1, nv); A_, V_ = np.meshgrid(a, V, indexing='ij'); yb = .020 + .016 * passo(1.1, .66, a)[:, None]; Y = yb + (.1300 - yb) * V_; q = (1.0 + .11 * (1 - V_) + .010 * np.sin(A_ * 9 + 1) * (1 - V_)) * k; X, Z = .0985 * q * np.sin(A_), .1185 * q * np.cos(A_); m = f.grade(np.stack([X, Y, Z], -1), uv=np.stack([A_ * .115, Y], -1))
        if det: p_ = .0068; r = np.floor(Y / (p_ * .62)); u = (A_ * .115 / p_ + .5 * (r % 2)) % 1 - .5; w = (Y / (p_ * .62) - r - .5) * .62; d1 = np.abs(np.hypot(u, w * 1.05) - .40); u2 = (A_ * .115 / p_ + .5 * ((r + 1) % 2)) % 1 - .5; d2 = np.abs(np.hypot(u2, (w + .62 * np.where(w < 0, 1, -1)) * 1.05) - .40); h = np.maximum(dom(d1, .15), .85 * dom(d2, .15)); m = m.desloca((.0014 * h - .0007).ravel(), m.normais()); m.A.update(tom=np.clip(.30 + .55 * h + .4 * rd(X, Y, Z, .03, 4, 2), 0, 1).ravel().astype(F32))
        return m
    ma, ml = malha(max(200, int(.29 / .0008 / FINO)), max(90, int(.11 / .0008 / FINO)), True), f.fecha_normais(malha(8, 3, False), 80); b.poe('norte-malha', ma, ml, id=6, gaiola=.0050, peso=1.15); de = lambda m: (setattr(m, 'F', m.F[:, ::-1]), m)[1]; b.poe('norte-malha-v', de(malha(40, 20, False, .985)), f.fecha_normais(de(malha(7, 2, False, .985)), 80), id=40, gaiola=.0050, peso=.35)
    bt = f.torno(liso([(.0125, .0), (.0118, .0040), (.0070, .0075), (.0052, .0130), (.0082, .0180), (.0070, .0232), (.0, .0262)], n_(110, 24)), n_(160, 30), lambda u, v, a, y_: (0 * v, dict(tom=0 * v + .62))); b.poe('norte-botao', bt, f.torneado([(.0128, .0), (.0060, .0095), (.0084, .0185), (.0, .0264)], 7, quina=80), id=6, gaiola=.0040, peso=1.0)
    b.monta('elmo-nordico-m', ms[0], ('norte-mascara', I), ('norte-malha', I, ESPELHO), ('norte-botao', T(0, .264, 0)), anc=dict(copa=(0, 0.256, 0)), lod=170); b.monta('elmo-nordico', ms[1], ('norte-malha-v', I, ESPELHO), lod=0); b.perto['elmo-nordico-m'] = [((0, .13, .05), .30, 30, 6)]
def elmo_classico(b):
    """The first cities': rings of bronze one on another up to a knob, cheeks of the same; a long tail of hair runs from the knob down the back."""
    y0, tp = .122, .292; N = 6
    def forma(a, y): a, y = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float)); u = np.clip((y - y0) / (tp - y0), 0, 1); q = (1 - u ** 1.45 * .86) * np.where(u >= 1, 0, 1); g = 1 + .055 * np.abs(np.sin(PI * u * N)) ** .8 * (1 - .35 * u); return .097 * q * g * np.sin(a), y, .117 * q * g * np.cos(a)
    ye = beb([(0, .122), (1.1, .122), (1.45, .116), (1.9, .104), (2.5, .098), (PI, .096)]); a_ = (0, .45, .90, 1.35, 1.85, 2.45, PI); rows = np.r_[[y0 + (tp - y0) * (k / 2) / N for k in range(2 * N)], tp - .002]
    def g(A0, Y0, det): A_, Y = np.meshgrid(A0, Y0, indexing='ij'); s_ = np.r_[0, np.cumsum(np.hypot(np.diff(forma(PI / 2, Y0)[0]), np.diff(Y0)))]; return _pele(forma, A_, Y, np.stack([A_ * MR * (1 - .55 * (Y - y0) / (tp - y0)), np.broadcast_to(s_, Y.shape)], -1), rel if det else None)
    def rel(a, y): P = forma(a, y); u = np.clip((y - y0) / (tp - y0), 0, 1); f_ = (u * N) % 1; return .0010 * np.abs(np.sin(a * 46 + np.floor(u * N) * 1.6 + f_ * 3)) ** .8 * np.sin(PI * f_) - .0014 * gau(f_ - .0, .03) - .0014 * gau(f_ - 1.0, .03) + martelado(P), dict(tom=np.clip(.5 + .22 * (np.floor(u * N) % 2 - .5) + .9 * rd(*P, .04, 5, 2), 0, 1))
    ga = lambda na, nv, det: (lambda A_, V: _pele(forma, A_, ye(dobra_(A_[:, 0]))[:, None] + (y0 - ye(dobra_(A_[:, 0]))[:, None]) * V, np.stack([A_ * MR, V * .026 - .2], -1), (lambda a, y: (.0012 * passo(.006, .0045, y - ye(a)) + martelado(forma(a, y)), dict(tom=tom_(*forma(a, y))))) if det else None))(*np.meshgrid(alem(dens((1.1, 1.35, 1.85, 2.45, PI), 1)) if det else np.array([1.1, 1.35, 1.85, 2.45, PI]), np.linspace(0, 1, nv), indexing='ij'))
    b.poe('aneis-casco', junta(g(alem(dens(a_, 1)), np.linspace(y0, tp - .002, max(120, int(.20 / .0011 / FINO))), True), f.limpa(ga(0, 24, True))), emenda(f.fecha_normais(junta(g(np.array(a_), rows, False), f.limpa(ga(0, 2, False))), 75)), id=6, gaiola=.0065, peso=1.0)
    fo = lambda A0, Y0: (lambda m: (setattr(m, 'F', m.F[:, ::-1]), m)[1])((lambda A_, V: f.grade(np.stack([.092 * (1 - V ** 1.45 * .9) * np.sin(A_), np.where(V > 0, y0 + (tp - .02 - y0) * V, ye(A_)), .112 * (1 - V ** 1.45 * .9) * np.cos(A_)], -1), uv=np.stack([A_ * .08, V * .15], -1)))(*np.meshgrid(A0, Y0, indexing='ij'))); b.poe('aneis-forro', fo(np.linspace(0, PI, 40), np.linspace(0, 1, 30)), f.fecha_normais(fo(np.array(a_), np.array([0, .25, .7, 1.0])), 80), id=40, gaiola=.0050, peso=.34)
    bo = bochecha(b, 'aneis-face', 6, .114, .126, 7, larg=.78); bt = f.torno(liso([(.0160, .0), (.0165, .0050), (.0100, .0100), (.0090, .0160), (.0150, .0230), (.0150, .0310), (.0070, .0370), (.0, .0380)], n_(160, 30)), n_(200, 36), lambda u, v, a, y_: (.0006 * np.abs(np.sin(a * 6)) * gau(y_ - .027, .008), dict(tom=0 * v + .62))); b.poe('aneis-botao', bt, f.torneado([(.0165, .0), (.0105, .0110), (.0155, .0250), (.0080, .0370), (.0, .0385)], 9, quina=80), id=6, gaiola=.0040, peso=1.0)
    C = np.array([(0, .324, .004), (0, .360, -.022), (0, .366, -.066), (0, .334, -.108), (0, .270, -.136), (0, .196, -.150), (0, .128, -.164), (0, .078, -.182)], float); es = lambda n: np.interp(np.linspace(0, 1, n), [0, .10, .32, .62, .88, 1], [.0050, .0100, .0190, .0205, .0150, .0020]); sec = lambda k: f.redonda(k, 1.0) * [.62, 1.12]
    def cauda(n, k): m = f.varre(sec(k), via(C, n), escala=es(n), up=(1, 0, 0), tampas=False); V = m.V.reshape(n, k, 3); s_ = np.linspace(0, .42, n)[:, None] + np.zeros((1, k)); a = np.arange(k)[None] * TAU / k + np.zeros((n, 1)); q = .5 + .5 * np.sin(a * 23 + 5 * rd(np.cos(a), np.sin(a), s_ * 3, .5, 3, 2) + s_ * 20); m = m.desloca((.0016 * (q - .5) * passo(0, .1, s_)).ravel(), m.normais()); m.A.update(tom=np.clip(.5 + .8 * (q - .5) + .8 * rd(np.cos(a) * .02, np.sin(a) * .02, s_, .03, 5, 2), 0, 1).ravel().astype(F32), mancha=(s_ / .42).ravel().astype(F32)); return m
    b.poe('aneis-cauda', cauda(n_(560, 120), n_(200, 60)), f.vara(sec(6) * 1.04, via(C, 9), escala=es(9) + .0004, up=(1, 0, 0), pontas=True), id=15, gaiola=.0070, peso=.95)
    b.monta('elmo-classico-m', ('aneis-casco', I, ESPELHO), bo[0], ('aneis-botao', T(0, .286, 0)), anc=dict(copa=(0, 0.262, 0)), lod=170); b.monta('elmo-classico', ('aneis-forro', I, ESPELHO), bo[1], lod=0); b.monta('elmo-classico-cor', ('aneis-cauda', I), lod=0); b.perto['elmo-classico-m'] = [((0, .16, .05), .34, 30, 6)]
def elmo_couro(b):
    """Of boiled hide, for whoever has no metal to beat: six gores laced under welts, flaps over the ears, a dyed band at the brow."""
    forma = bojo(.099, .119, .124, .248, lambda a, y: (.03 * passo(.10, .02, y) * passo(.9, 1.3, a), 0)); ye = beb([(0, .124), (.80, .122), (1.02, .092), (1.18, .040), (1.45, .022), (1.72, .040), (1.90, .078), (2.3, .088), (PI, .088)]); segs = [((0, .45, .85, 1.05, 1.20, 1.45, 1.72, 1.92, 2.45, PI), ye)]
    def rel(a, y): P = forma(a, y); u = (a / (PI / 3) + .5) % 1 - .5; d = np.abs(u) * PI / 3 * np.maximum(np.hypot(P[0], P[2]), .004); w = passo(.0085, .0070, d) * (y > ye(a) + .024); po = passo(.0010, .0006, np.abs(d - .0052)) * (np.abs((y * 1.0 / .0070) % 1 - .5) < .30) * w; bo = y - ye(a); lb = passo(.0066, .0056, bo); return .0016 * w + .0009 * po + .0011 * lb + .0011 * rd(*P, .028, 6, 3) + .0003 * rd(*P, .003, 8, 1), dict(ponto=po, tom=tom_(*P))
    ms = elmo(b, 'gomos', 4, segs, forma, .140, .248, [(0, .5, 1)], CIMA, rel, peso=.95); fa = cinta(b, 'gomos-faixa', 1, [((0, .45, .85), lambda a: .1275 + 0 * a)], forma, .0190, .0024, rel=lambda a, y: (.0006 * np.abs(np.sin(a * 60)) ** .7, dict(claro=passo(.30, .42, 1 - np.abs((a * MR / .0110) % 1 - .5) * 2 - np.abs(y - .137) / .0095) * 1.0, tom=.5 + 0 * a)))
    b.monta('elmo-couro', *ms, anc=dict(copa=(0, 0.238, 0)), lod=150); b.monta('elmo-couro-cor', fa, lod=0); b.perto['elmo-couro'] = [((0, .13, .05), .30, 30, 6)]



# ------------------------------ a haft, a blade ------------------------------
GIRA = f.mat(f.rot_y(PI / 2)); VOLTA = f.mat(f.rot_y(PI)); AVESSO = np.diag([1.0, 1, -1, 1]); DE_FIO = (GIRA, GIRA @ AVESSO); NOS_DOIS = DE_FIO + tuple(M @ ESPELHO for M in DE_FIO)   # (sculpted broad along X, laid broad along Z; a blade's two faces are one, and so are the two edges set with blades)
def cabo(b, n, P, id=10, lados=7, peso=.62, seed=1, rel=None, m=None, gaiola=.0032):
    """A turned haft or grip: its profile [(r, y)]."""
    r_ = float(np.mean([q[0] for q in P])); L = float(P[-1][1] - P[0][1]); gr = lambda u, v, a, y: (.00045 * rd(np.cos(a) * .015, v * .07, np.sin(a) * .015, .0045, seed, 2) + .0006 * rd(np.cos(a) * .015, v, np.sin(a) * .015, .09, seed + 2, 2), dict(tom=np.clip(.5 + 1.2 * rd(np.cos(a) * .01, v * .3, np.sin(a) * .01, .05, seed + 4, 2), 0, 1)))
    b.poe(n, f.torno(liso(P, m or max(40, int(L / .0011 / FINO))), max(30, int(TAU * r_ / .0009 / FINO)), rel or gr), f.torneado(P, lados, quina=80), id=id, gaiola=gaiola, peso=peso)
def enrola(b, n, r, L, passo_, id=4, lados=7, peso=.9, seed=1, cruz=False, r1=None):
    """A thong wound round and round."""
    def rel(u, v, a, y): k = v / passo_ + a / TAU; h = np.abs(np.sin(PI * k)) ** .55; e = np.minimum(v, L - v); return .0015 * h * passo(0, .002, e) + .0003 * rd(np.cos(a) * r, v, np.sin(a) * r, .006, seed, 2), dict(tom=np.clip(.35 + .4 * h + .7 * rd(np.floor(k) * .37, 0 * v, 0 * v + seed, .5, seed + 1, 1), 0, 1), preto=0 * v)
    cabo(b, n, [(r, .0), ((r1 or r), L)], id=id, lados=lados, peso=peso, rel=rel)
def lamina(b, n, W, esp, L, rows, id=6, peso=1.25, gaiola=.0030, cam=None, rel=None, y0=0.0, u_=(-1.0, 0.0, 1.0), quina=70):
    """One face of a blade that rises from y0 (its other is the same, turned about): W(t) half as wide, esp(|u|, t) how thick out of its middle plane; cam(t) → (x, y), its middle's way, when it is crooked."""
    cam = cam or (lambda t_: (0 * t_, y0 + L * t_)); tt = np.linspace(0, 1, 401); Cx, Cy = (np.asarray(q, float) for q in cam(tt)); s_ = np.r_[0, np.cumsum(np.hypot(np.diff(Cx), np.diff(Cy)))]; tg = f.nrm(np.stack([np.gradient(Cx), np.gradient(Cy)], 1)); wm = float(np.max(W(tt)))
    def g(t_, u, det):
        T_, U = np.meshgrid(np.asarray(t_, float), np.asarray(u, float), indexing='ij'); le = lambda q: np.interp(T_, tt, q); w = W(T_); X, Y = le(Cx) + le(tg[:, 1]) * U * w, le(Cy) - le(tg[:, 0]) * U * w; Z = esp(np.abs(U), T_); d, M = rel(U, T_, X, Y) if det and rel else (0, {}); M = dict(dict(tom=np.clip(.5 + 1.0 * rd(X, Y, 0 * X, .05, 5, 2), 0, 1)), **M) if det else {}
        m = f.grade(np.stack([X, Y, Z + d], -1), uv=np.stack([U * wm, le(s_)], -1), A={k: np.broadcast_to(q, X.shape).ravel() for k, q in M.items()}); return m if m.normais()[:, 2].mean() > 0 else (setattr(m, 'F', m.F[:, ::-1]), m)[1]
    b.poe(n, g(np.linspace(0, 1, max(60, int(s_[-1] / .0010 / FINO))), np.linspace(-1, 1, max(25, int(2 * wm / .0008 / FINO))), True), f.fecha_normais(f.limpa(g(rows, u_, False)), quina), id=id, gaiola=gaiola, peso=peso)
fio = lambda e, q=.30, k=.55: (lambda u, t_: (e if np.isscalar(e) else e(t_)) * (k * (1 - u) + (1 - k) * np.exp(-(u / q) ** 2)))   # (a blade's thickness: its midrib, and thin to its edge)
def alca(b, n, C, r, id=4, lados=4, k=9, peso=.7): C = np.asarray(C, float); b.poe(n, f.varre(f.redonda(12, r), via(C, 160)), f.fecha_normais(f.vara(f.redonda(lados, r * 1.05), via(C, k)), 80), id=id, gaiola=.0030, peso=peso)
torce_ = lambda u, v, a, y: (.0006 * rd(np.cos(a) * .02, v, np.sin(a) * .02, .010, 5, 2), dict(tom=np.clip(.5 + 1.1 * rd(np.cos(a) * .02, v, np.sin(a) * .02, .04, 6, 2), 0, 1)))


# ------------------------------ the spears ------------------------------
def lancas(b):
    """Six heads on one ash shaft: the leaf and the spike under it, the Nile's long one, the legion's shank, the Aztecs' of wood set with blades, the North's with its wings, the first cities' with its ridge; and a flint for who has no metal."""
    cabo(b, 'freixo', [(.0150, .0), (.0156, .55), (.0148, 1.30), (.0128, 1.95)], seed=2, peso=.50); enrola(b, 'freixo-punho', .0166, .150, .0125, seed=3); enrola(b, 'lanca-fio', .0152, .046, .0046, id=1, seed=4, peso=1.1); FP = ('freixo-punho', T(0, .98, 0)); b.monta('lanca-cor', ('lanca-fio', GIRA), lod=0)
    b.monta('lanca', ('freixo', GIRA), FP, lod=0)
    # the Greeks': a leaf with its rib; the foot shod with a four-sided spike
    cabo(b, 'grega-alvado', [(.0152, .0), (.0165, .004), (.0152, .012), (.0125, .066), (.0070, .100)], id=6, peso=1.2, rel=torce_); lamina(b, 'grega-folha', beb([(0, .0070), (.10, .0150), (.30, .0265), (.52, .0232), (.78, .0130), (.94, .0048), (1, .0008)]), fio(lambda t_: .0062 - .0045 * t_, .16, .30), .245, (0, .12, .30, .60, .85, 1.0), y0=.070)
    cabo(b, 'grega-pe', [(.0012, .0), (.0080, .110), (.0098, .125), (.0110, .134), (.0172, .140), (.0172, .188), (.0160, .196)], id=6, lados=4, peso=1.0, rel=torce_); b.monta('lanca-grego', ('freixo', T(0, .150, 0) @ GIRA), ('freixo-punho', T(0, 1.10, 0)), lod=0); b.monta('lanca-grego-m', ('grega-alvado', T(0, 2.075, 0) @ GIRA), ('grega-folha', *[T(0, 2.075, 0) @ q for q in DE_FIO]), ('grega-pe', GIRA), lod=70)
    # the Nile's: long and narrow, its rib from end to end
    cabo(b, 'nilo-alvado', [(.0150, .0), (.0158, .006), (.0135, .052), (.0075, .082)], id=6, peso=1.1, rel=torce_); lamina(b, 'nilo-folha', beb([(0, .0065), (.06, .0145), (.16, .0180), (.55, .0165), (.84, .0110), (.96, .0050), (1, .0008)]), fio(lambda t_: .0056 - .0036 * t_, .20, .25), .330, (0, .08, .20, .60, .88, 1.0), y0=.050); b.monta('lanca-egipcio-m', ('nilo-alvado', T(0, 1.930, 0) @ GIRA), ('nilo-folha', *[T(0, 1.930, 0) @ q for q in DE_FIO]), lod=60)
    # the legion's: a long thin shank out of a block of wood, a small head that bites
    P = [(.0140, .0), (.0250, .030), (.0262, .080), (.0215, .118), (.0150, .128)]; b.poe('pilo-bloco', f.torno(liso(P, n_(140, 30)), 4 * n_(60, 12), lambda u, v, a, y: ((np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))) ** -1 - 1.12) * .020 + .0004 * rd(np.cos(a) * .02, v * .1, np.sin(a) * .02, .005, 3, 2) + .0022 * dom(np.hypot(((a / (PI / 2) + .5) % 1 - .5) * .034, v - .062), .0058), dict(claro=0 * v, tom=np.clip(.5 + rd(np.cos(a) * .02, v, np.sin(a) * .02, .05, 6, 2), 0, 1)))), f.torneado([(r * 1.12, y) for r, y in P], 8, quina=80), id=10, gaiola=.0060, peso=.8)
    cabo(b, 'pilo-haste', [(.0098, .0), (.0100, .012), (.0062, .020), (.0052, .30), (.0046, .560)], id=6, lados=6, peso=.85, rel=torce_); cabo(b, 'pilo-ponta', [(.0046, .0), (.0100, .008), (.0092, .016), (.0010, .082)], id=6, lados=4, peso=1.3, rel=torce_); cabo(b, 'freixo-curto', [(.0150, .0), (.0156, .50), (.0146, 1.56)], seed=5, peso=.50); b.monta('lanca-romano', ('freixo-curto', GIRA), ('pilo-bloco', T(0, 1.520, 0)), ('freixo-punho', T(0, .86, 0)), lod=0); b.monta('lanca-romano-m', ('pilo-haste', T(0, 1.642, 0)), ('pilo-ponta', T(0, 2.196, 0)), lod=40)
    # the Aztecs': the whole head of wood, broad, blades set edge to edge along it, a stepped fret cut down its middle
    wa = beb([(0, .0135), (.10, .0300), (.24, .0460), (.45, .0500), (.70, .0400), (.90, .0190), (1, .0030)]); degrau = lambda U, T_, X, Y: (lambda q: (-.0014 * q, dict(preto=q * 1.0, tom=.5 + 0 * q)))((passo(.0034, .0026, np.abs(np.abs(X) - .0040 - .0085 * np.abs((np.floor(Y / .0115) % 6) - 2.5) / 2.5)) * (Y > .075) * (Y < .355)))
    lamina(b, 'asteca-pa', wa, lambda u, t_: .0088 * np.sqrt(np.clip(1 - u ** 4, 0, 1)) * (1 - .55 * t_) + .0008, .440, (0, .10, .26, .48, .74, 1.0), id=48, rel=degrau, peso=1.05, u_=(-1.0, -.62, .62, 1.0)); cabo(b, 'asteca-haste', [(.0155, .0), (.0160, .60), (.0140, 1.86)], seed=6, peso=.50)
    def dentada(sg): c = lambda t_: (sg * (wa(.10 + .82 * t_) + .0040), .440 * (.10 + .82 * t_)); return c
    lamina(b, 'asteca-gume', lambda t_: .0036 + .0072 * np.abs(np.sin(t_ * PI * 7)) ** .45, lambda u, t_: .0026 * (1 - u) + .0002, .36, np.r_[[k / 14 for k in range(15)]], cam=dentada(1), peso=1.3, rel=lambda U, T_, X, Y: (-.0012 * gau(np.sin(T_ * PI * 7), .16), {})); b.monta('lanca-asteca', ('asteca-haste', GIRA), ('asteca-pa', *[T(0, 1.800, 0) @ q for q in DE_FIO]), ('freixo-punho', T(0, .92, 0)), lod=0); b.monta('lanca-asteca-m', ('asteca-gume', *[T(0, 1.800, 0) @ q for q in NOS_DOIS]), lod=72)
    # the North's: a long socket with two wings, a broad blade, its middle of twisted rods
    cabo(b, 'norte-alvado', [(.0152, .0), (.0162, .005), (.0140, .070), (.0110, .130), (.0070, .160)], id=6, peso=1.1, rel=torce_); lamina(b, 'norte-folha', beb([(0, .0075), (.08, .0170), (.22, .0250), (.60, .0200), (.86, .0115), (1, .0008)]), fio(lambda t_: .0052 - .0034 * t_, .45, .45), .300, (0, .10, .24, .62, .88, 1.0), y0=.125, rel=lambda U, T_, X, Y: (.00022 * np.sin((Y + np.abs(X) * 1.6) * 900) * passo(.42, .34, np.abs(U)), dict(tom=np.clip(.5 + .42 * np.sign(np.sin((Y + np.abs(X) * 1.6) * 900)) * passo(.42, .34, np.abs(U)), 0, 1))))
    b.poe('norte-asa', f.varre(f.redonda(28, 1.0) * [.0042, .0030], via([(.008, .075, 0), (.022, .078, 0), (.036, .086, 0)], 60), escala=np.linspace(1.15, .55, 60), up=(0, 0, 1)), f.fecha_normais(f.vara(f.redonda(4, 1.0) * [.0046, .0032], via([(.008, .075, 0), (.022, .078, 0), (.036, .086, 0)], 3), escala=np.linspace(1.15, .55, 3), up=(0, 0, 1), pontas=True), 60), id=6, gaiola=.0030, peso=1.0); b.monta('lanca-nordico-m', ('norte-alvado', T(0, 1.885, 0) @ GIRA), ('norte-folha', *[T(0, 1.885, 0) @ q for q in DE_FIO]), ('norte-asa', T(0, 1.885, 0) @ GIRA, T(0, 1.885, 0) @ GIRA @ VOLTA), lod=80)
    # the first cities': widest at its shoulders, a high ridge, rings about the socket
    P = [(.0152, .0), (.0170, .004), (.0170, .010), (.0148, .014), (.0148, .040), (.0166, .044), (.0166, .050), (.0140, .054), (.0108, .118), (.0096, .150)]; cabo(b, 'velha-alvado', P, id=6, peso=1.1, rel=torce_); lamina(b, 'velha-folha', beb([(0, .0080), (.05, .0240), (.11, .0310), (.35, .0260), (.70, .0150), (.93, .0055), (1, .0008)]), fio(lambda t_: .0085 - .0062 * t_, .13, .22), .270, (0, .06, .13, .42, .76, 1.0), y0=.105); b.monta('lanca-classico-m', ('velha-alvado', T(0, 1.905, 0) @ GIRA), ('velha-folha', *[T(0, 1.905, 0) @ q for q in DE_FIO]), lod=90)
    # of stone: a leaf struck from flint, bound with sinew
    def lascas(U, T_, X, Y):   # (what the antler struck off it: shells that meet along its middle)
        p_ = np.stack([X, Y], -1); k = (np.floor(Y / .0125) + (X > 0) * .5); c = np.stack([np.sign(X + 1e-9) * wl(T_) * .62, (k + .5 - (X > 0) * .5) * .0125 + .003 * np.sin(k * 7.7)], -1); d = np.hypot((p_ - c)[..., 0] * .72, (p_ - c)[..., 1]); return -.0017 * np.sqrt(np.clip(1 - (d / .0088) ** 2, 0, 1)) + .0005 * rd(X, Y, 0 * X, .004, 4, 2), dict(tom=np.clip(.5 + 1.4 * rd(X, Y, 0 * X, .022, 7, 3), 0, 1))
    wl = beb([(0, .0120), (.12, .0200), (.34, .0280), (.62, .0230), (.86, .0120), (1, .0010)]); lamina(b, 'silex-folha', wl, lambda u, t_: .0092 * (1 - .75 * u ** 1.4) * (1 - .55 * t_), .185, (0, .16, .38, .66, .88, 1.0), id=45, rel=lascas, peso=1.35); enrola(b, 'silex-nervo', .0158, .058, .0034, id=46, seed=6, r1=.0168); b.monta('lanca-pedra', ('silex-folha', *[T(0, 1.905, 0) @ q for q in DE_FIO]), ('silex-nervo', T(0, 1.895, 0)), lod=70)
    b.perto['lanca-grego-m'] = [((0, 2.24, 0), .38, 60, 4)]; b.perto['lanca-asteca'] = [((0, 2.02, 0), .50, 60, 4)]; b.perto['lanca-pedra'] = [((0, 2.00, 0), .26, 60, 4)]; b.perto['lanca-nordico-m'] = [((0, 2.10, 0), .42, 60, 4)]; b.perto['lanca-classico-m'] = [((0, 2.08, 0), .40, 60, 4)]


# ------------------------------ the swords ------------------------------
# (the pommel's end at 0, the guard's upper side at .172; each hangs point down by a dyed cord tied round its grip, a loop over the pommel — «espada-cor» —, the Aztecs' by the thong of its own handle)
GU = .172
def guarda(b, n, C, esc, sec=(1.0, .62), k=5, peso=1.0, id=6): C = np.asarray(C, float); es = lambda m: np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(esc)), esc); b.poe(n, f.varre(f.redonda(40, 1.0) * sec, via(C, 200), escala=es(200), up=(0, 0, 1), A=dict(tom=np.full(200, .58))), f.fecha_normais(f.vara(f.redonda(6, 1.03) * sec, via(C, k), escala=es(k), up=(0, 0, 1), pontas=True), 55), id=id, gaiola=.0034, peso=peso)
def espadas(b):
    """The Greeks' leaf, the Nile's sickle, the legion's, the Aztecs' paddle set with blades, the North's, the first cities' long one with its horned guard."""
    PD = dict(pende=(0, -.048, 0)); LA = [(.0130, .050, 0), (.0225, .034, 0), (.0310, .012, 0), (.0250, -.020, 0), (.0110, -.045, 0), (0, -.0505, 0), (-.0110, -.045, 0), (-.0250, -.020, 0), (-.0310, .012, 0), (-.0225, .034, 0), (-.0130, .050, 0)]; alca(b, 'laco-espada', LA, .0024, id=1, k=13, peso=.9); enrola(b, 'laco-volta', .0168, .016, .0045, id=1, seed=21, peso=1.1); b.monta('espada-cor', ('laco-espada', GIRA), ('laco-volta', T(0, .046, 0)), lod=0)
    # the Greeks'
    lamina(b, 'xifo-folha', beb([(0, .0215), (.10, .0190), (.30, .0170), (.55, .0218), (.72, .0245), (.88, .0170), (.97, .0065), (1, .0010)]), fio(lambda t_: .0050 - .0020 * t_, .14, .35), .540, (0, .28, .56, .74, .90, 1.0), y0=GU - .004); cabo(b, 'xifo-punho', [(.0125, .038), (.0150, .060), (.0138, .090), (.0152, .120), (.0128, .152)], id=47, rel=lambda u, v, a, y: (.0008 * np.abs(np.sin((y - .038) * PI / .0190)) ** .5 + .0002 * rd(np.cos(a) * .014, v, np.sin(a) * .014, .008, 4, 2), dict(ponto=gau((((y - .038) / .0190 + .5) % 1 - .5) * .0190, .0011), tom=np.clip(.5 + rd(np.cos(a) * .01, v, np.sin(a) * .01, .03, 4, 2), 0, 1))), peso=1.0)
    cabo(b, 'xifo-pomo', [(.0040, .0), (.0150, .004), (.0205, .014), (.0190, .026), (.0118, .034), (.0122, .040)], id=6, lados=9, peso=1.1, rel=torce_); guarda(b, 'xifo-guarda', [(-.0400, .1700, 0), (-.0300, .1660, 0), (0, .1590, 0), (.0300, .1660, 0), (.0400, .1700, 0)], (.0062, .0086, .0120, .0086, .0062), sec=(.95, 1.15), k=7); b.monta('espada-grego-m', ('xifo-folha', *DE_FIO), ('xifo-pomo', I), ('xifo-guarda', GIRA), anc=PD, lod=80); b.monta('espada-grego', ('xifo-punho', I), lod=0)
    # the Nile's: straight, then a crescent sharp on its outer side, a hook at its end
    KC = via([(0, .160, 0), (0, .240, 0), (.002, .320, 0), (.022, .392, 0), (.050, .450, 0), (.066, .520, 0), (.056, .590, 0), (.022, .646, 0), (-.012, .668, 0)], 401)[:, :2]; kcam = lambda t_: tuple(np.interp(t_, np.linspace(0, 1, 401), KC[:, k]) for k in (0, 1))
    lamina(b, 'foice-folha', beb([(0, .0105), (.24, .0100), (.40, .0118), (.56, .0190), (.74, .0225), (.90, .0140), (1, .0030)]), fio(lambda t_: .0052 - .0022 * t_, .30, .55), .60, (0, .28, .42, .54, .66, .78, .90, 1.0), cam=kcam, rel=lambda U, T_, X, Y: (.0007 * (gau(U + .45, .06) + gau(U - .05, .05)) * passo(.30, .42, T_), {}), peso=1.2)
    cabo(b, 'foice-punho', [(.0118, .030), (.0152, .058), (.0132, .096), (.0140, .130), (.0128, .160)], id=10, rel=lambda u, v, a, y: (.0010 * (gau(y - .044, .0016) + gau(y - .148, .0016)) + .0003 * rd(np.cos(a) * .014, v * .1, np.sin(a) * .014, .004, 4, 2), dict(preto=0 * v + 1.0, tom=0 * v + .4)), peso=.9); cabo(b, 'foice-pomo', [(.0020, .0), (.0195, .003), (.0200, .010), (.0140, .024), (.0120, .034)], id=6, lados=8, peso=1.0, rel=torce_); cabo(b, 'foice-anel', [(.0136, .0), (.0215, .004), (.0215, .010), (.0125, .016)], id=6, lados=8, peso=1.0, rel=torce_); b.monta('espada-egipcio-m', ('foice-folha', *DE_FIO), ('foice-pomo', I), ('foice-anel', T(0, .156, 0)), anc=PD, lod=80); b.monta('espada-egipcio', ('foice-punho', I), lod=0)
    # the legion's: short and broad, a grip of bone cut for the four fingers, pommel and guard of wood
    lamina(b, 'gladio-folha', beb([(0, .0260), (.30, .0238), (.62, .0245), (.76, .0258), (.88, .0170), (.97, .0050), (1, .0008)]), fio(lambda t_: .0048 - .0014 * t_, .34, .85), .540, (0, .40, .76, .90, 1.0), y0=GU); cabo(b, 'gladio-punho', [(.0120, .044), (.0142, .052), (.0142, .134), (.0125, .142)], id=47, rel=lambda u, v, a, y: (.0016 * np.abs(np.sin(np.clip((y - .052) / .082, 0, 1) * PI * 4)) ** .8 * passo(.048, .054, y) * passo(.138, .132, y), dict(ponto=gau((((y - .052) / .0205 + .5) % 1 - .5) * .0205, .0010), tom=0 * v + .55)), peso=1.0)
    cabo(b, 'gladio-pomo', [(.0030, .0), (.0190, .006), (.0255, .020), (.0205, .036), (.0120, .045)], id=10, lados=9, peso=.9, rel=None, m=60); cabo(b, 'gladio-guarda', [(.0125, .140), (.0225, .143), (.0290, .152), (.0300, .164), (.0290, .1680)], id=10, lados=10, peso=.9, m=60); cabo(b, 'gladio-chapa', [(.0300, .1665), (.0310, .1690), (.0300, .1720), (.0200, .1724)], id=6, lados=10, peso=1.0, rel=torce_, m=40); b.monta('espada-romano-m', ('gladio-folha', *DE_FIO), ('gladio-chapa', f.mat(np.diag([.62, 1.0, 1.0]))), anc=PD, lod=60); b.monta('espada-romano', ('gladio-punho', I), ('gladio-pomo', I), ('gladio-guarda', f.mat(np.diag([.62, 1.0, 1.0]))), lod=0)
    # the Aztecs': a paddle of oak, blades of metal set in the groove along its two edges
    wp = beb([(0, .0150), (.06, .0200), (.13, .0360), (.50, .0385), (.94, .0400), (1, .0380)]); meand = lambda U, T_, X, Y: (lambda q: (-.0013 * q, dict(preto=q * 1.0)))(passo(.0032, .0024, np.abs(np.abs(X) - .0050 - .0110 * np.abs((np.floor((Y - .20) / .0150) % 6) - 2.5) / 2.5)) * (Y > .265) * (Y < .745))
    lamina(b, 'maca-pa', wp, lambda u, t_: .0092 * np.sqrt(np.clip(1 - u ** 5, 0, 1)) * passo(1.004, .985, t_) + .0006, .600, (0, .06, .14, .55, .97, 1.0), id=48, y0=.190, rel=meand, peso=1.0, u_=(-1.0, -.66, .66, 1.0)); cabo(b, 'maca-punho', [(.0205, .0), (.0215, .010), (.0145, .024), (.0150, .100), (.0162, .200)], id=48, peso=.85, seed=7); enrola(b, 'maca-couro', .0160, .110, .0110, seed=8)
    lamina(b, 'maca-gume', lambda t_: .0040 + .0082 * np.abs(np.sin(t_ * PI * 6)) ** .38, lambda u, t_: .0030 * (1 - u) + .0002, .46, np.r_[[k / 12 for k in range(13)]], cam=lambda t_: (wp((.075 + .47 * t_ - 0) / .600 + .06) + .0052, .190 + .110 + .470 * t_), peso=1.25, rel=lambda U, T_, X, Y: (-.0014 * gau(np.sin(T_ * PI * 6), .14), {})); alca(b, 'maca-alca', [(.004, .006, .014), (.030, -.030, .020), (.026, -.082, .004), (-.004, -.104, -.004), (-.030, -.078, .004), (-.024, -.026, .016), (-.004, .006, .014)], .0028)
    b.monta('espada-asteca', ('maca-pa', *DE_FIO), ('maca-punho', I), ('maca-couro', T(0, .045, 0)), ('maca-alca', GIRA), anc=dict(pende=(0, -.100, 0)), lod=130); b.monta('espada-asteca-m', ('maca-gume', *NOS_DOIS), lod=96)
    # the North's: long, a groove down each face, a straight guard, three lobes for a pommel
    lamina(b, 'norte-lamina', beb([(0, .0262), (.40, .0242), (.80, .0205), (.93, .0135), (.985, .0055), (1, .0012)]), lambda u, t_: (.0046 - .0018 * t_) * (np.clip((1 - u) / .30, 0, 1) - .55 * np.exp(-(u / .30) ** 4) * passo(.86, .74, t_)) + .0003, .745, (0, .45, .82, .94, 1.0), y0=GU, rel=lambda U, T_, X, Y: (.00020 * np.sin((Y + np.abs(X) * 1.8) * 780) * passo(.34, .26, np.abs(U)) * passo(.86, .74, T_), dict(tom=np.clip(.55 + .40 * np.sign(np.sin((Y + np.abs(X) * 1.8) * 780)) * passo(.34, .26, np.abs(U)) * passo(.86, .74, T_), 0, 1))))
    guarda(b, 'norte-guarda', [(-.0500, .1650, 0), (-.0250, .1648, 0), (0, .1646, 0), (.0250, .1648, 0), (.0500, .1650, 0)], (.0068, .0082, .0086, .0082, .0068), sec=(.92, 1.10), k=3); guarda(b, 'norte-barra', [(-.0330, .0420, 0), (0, .0412, 0), (.0330, .0420, 0)], (.0062, .0078, .0062), sec=(.88, 1.15), k=3); lob = f.torno(liso([(.0148, .0), (.0150, .0070), (.0118, .0160), (.0, .0215)], n_(70, 16)), n_(110, 24), torce_); b.poe('norte-lobo', lob, f.torneado([(.0150, .0), (.0142, .0095), (.0, .0217)], 7, quina=80), id=6, gaiola=.0034, peso=1.0); VI = f.mat(f.rot_x(PI)); enrola(b, 'norte-couro', .0135, .112, .0095, seed=9, peso=1.0)
    b.monta('espada-nordico-m', ('norte-lamina', *DE_FIO), ('norte-guarda', GIRA), ('norte-barra', GIRA), ('norte-lobo', T(0, .0360, 0) @ VI @ f.mat(np.diag([.80, 1.25, 1.10])), *[T(0, .0360, k * .0205) @ VI @ f.mat(np.diag([.72, .85, .80])) for k in (1, -1)]), anc=PD, lod=90); b.monta('espada-nordico', ('norte-couro', T(0, .046, 0)), lod=0)
    # the first cities': long and narrow behind a high ridge, two horns that catch the other's blade, a great round pommel of bone
    lamina(b, 'velha-lamina', beb([(0, .0290), (.05, .0215), (.16, .0170), (.55, .0132), (.88, .0080), (1, .0010)]), fio(lambda t_: .0082 - .0050 * t_, .22, .22), .745, (0, .05, .17, .58, .90, 1.0), y0=GU, rel=lambda U, T_, X, Y: (.0005 * gau(np.abs(U) - .42, .05) * passo(.92, .80, T_), {})); guarda(b, 'velha-cornos', [(-.0560, .2120, 0), (-.0545, .1880, 0), (-.0400, .1700, 0), (-.0180, .1645, 0), (0, .1640, 0), (.0180, .1645, 0), (.0400, .1700, 0), (.0545, .1880, 0), (.0560, .2120, 0)], (.0030, .0062, .0080, .0092, .0098, .0092, .0080, .0062, .0030), sec=(.90, .95), k=11)
    cabo(b, 'velha-punho', [(.0128, .044), (.0152, .070), (.0140, .100), (.0150, .130), (.0130, .158)], id=47, rel=lambda u, v, a, y: (.0014 * np.maximum.reduce([dom(np.hypot(((a / PI + .5) % 1 - .5) * PI * .014, y - q), .0042) for q in (.072, .100, .128)]) + .0002 * rd(np.cos(a) * .014, v, np.sin(a) * .014, .007, 4, 2), dict(claro=np.maximum.reduce([(np.hypot(((a / PI + .5) % 1 - .5) * PI * .014, y - q) < .0040) * 1.0 for q in (.072, .100, .128)]), tom=np.clip(.45 + rd(np.cos(a) * .01, v, np.sin(a) * .01, .03, 5, 2), 0, 1))), peso=1.1); cabo(b, 'velha-pomo', [(.0030, .0), (.0190, .004), (.0268, .018), (.0245, .032), (.0135, .042), (.0128, .046)], id=47, lados=10, peso=1.0, m=70, rel=lambda u, v, a, y: (.0007 * np.abs(np.sin(a * 8)) ** .7 * passo(.004, .010, y) * passo(.036, .026, y), dict(ponto=gau(np.sin(a * 8), .10) * passo(.004, .010, y) * passo(.036, .026, y) * .7, tom=0 * v + .6)))
    b.monta('espada-classico-m', ('velha-lamina', *DE_FIO), ('velha-cornos', GIRA), anc=PD, lod=70); b.monta('espada-classico', ('velha-punho', I), ('velha-pomo', I), lod=0)
    for k, (y, d) in dict(grego=(.12, .34), egipcio=(.45, .56), romano=(.12, .34), asteca=(.45, .60), nordico=(.12, .34), classico=(.14, .36)).items(): b.perto['espada-%s%s' % (k, '' if k == 'asteca' else '-m')] = [((0, y, 0), d, 64, 4)]


# ------------------------------ the bows, the club ------------------------------
def arcos(b):
    """Two bows and a club: the one of yew, pale on its back; the one that bends back at its tips, of horn and sinew on wood; a root with its knots."""
    def arco(n, C, wd, th, m):   # (wd: half its breadth, th: half its depth from the string to the back, from tip to tip; m rings, closer together where it bends)
        cam = via(np.asarray(C, float), 401); U = np.linspace(0, 1, 401); sc = lambda q, t_: np.interp(t_, np.linspace(0, 1, len(q)), q); pt = lambda t_: np.stack([np.interp(t_, U, cam[:, i]) for i in range(3)], 1); d = np.diff(cam, axis=0); ds = np.linalg.norm(d, axis=1); g_ = d / ds[:, None]; vi_ = np.r_[0, np.arccos(np.clip((g_[1:] * g_[:-1]).sum(1), -1, 1))]; cu = np.r_[0, np.cumsum(ds / ds.sum() * .45 + vi_ / vi_.sum() * .55)]; cu = (cu + cu[-1] - cu[::-1]) / 2
        def g(t_, k, det): return (f.varre if det else f.vara)(f.redonda(k, 1.0), pt(t_), escala=np.stack([sc(th, t_), sc(wd, t_)], 1), up=(0, 0, 1), **({} if det else dict(pontas=True)))
        al = g(np.linspace(0, 1, max(200, int(1.55 / .0012 / FINO))), 40, True); N = al.normais(); al.A.update(claro=passo(-.10, .20, N[:, 2]).astype(F32), tom=np.clip(.5 + 1.1 * rd(al.V[:, 0], al.V[:, 1] * .15, al.V[:, 2], .02, 5, 2), 0, 1).astype(F32)); al = al.desloca((.00045 * rd(al.V[:, 0], al.V[:, 1] * .06, al.V[:, 2], .005, 3, 2)).astype(float), al.normais())
        def fio(nome, y, L, passo_, seed):   # (a dyed thread wound on it, about y, so long: it takes the limb's own bend and breadth)
            i = np.interp([y - L / 2, y + L / 2], cam[:, 1], U); e = lambda t_: np.stack([sc(th, t_), sc(wd, t_)], 1) + .0011; t0, t1 = np.linspace(*i, max(24, int(L / .0007 / FINO))), np.linspace(*i, 3); u, v = np.meshgrid(np.linspace(0, L, len(t0)), np.arange(36) * TAU / 36, indexing='ij'); h = np.abs(np.sin(PI * (u / passo_ + v / TAU))) ** .55
            b.poe(nome, f.varre(f.redonda(36, 1.0), pt(t0), escala=e(t0), up=(0, 0, 1), relevo=lambda *_: .0013 * h * passo(0, .002, np.minimum(u, L - u)), A=dict(tom=np.clip(.35 + .4 * h + .7 * rd(np.floor(u / passo_ + v / TAU) * .37, 0 * v, 0 * v + seed, .5, seed + 1, 1), 0, 1)), tampas=False), f.fecha_normais(f.vara(f.redonda(6, 1.0), pt(t1), escala=e(t1) + .0006, up=(0, 0, 1)), 75), id=1, gaiola=.0036, peso=1.1)
        b.poe(n, al, f.fecha_normais(g(np.interp(np.linspace(0, cu[-1], m), cu, U), 5, False), 75), id=49 if n == 'teixo' else 50, gaiola=.0040, peso=.80); return cam, sc(th, U), fio
    y_ = lambda C: [(0, y + .742, z + .075) for y, z in C]; meia_ = lambda H: H + [(-y, z) for y, z in H[::-1] if y]; OUTRA = T(0, 1.484, 0) @ f.mat(f.rot_z(PI))   # (the lower limb: the upper one turned about its hand)
    def corda_(n, Q): b.poe(n, f.varre(f.redonda(8, .0015), np.asarray(Q, float)), f.fecha_normais(f.vara(f.redonda(3, .0019), np.asarray(Q, float)), 80), id=46, gaiola=.0020, peso=.5)
    def onde(cam, w, zc, ate=400):   # (where a peg goes in, between the string and the limb, as high as it can: the top of the peg)
        k = np.arange(200, ate); v = (cam[k, 2] - w[k]) - (zc + .0019); i = k[np.nonzero(v >= .0150)[0].max()]; return (0, round(float(cam[i, 1]) + .0040, 4), round(float(zc + .0019 + .0075), 4))
    # (yew: the arc of a circle, thick at the hand)
    H = [(-.742, -.165), (-.60, -.114), (-.42, -.061), (-.22, -.020), (-.07, -.002), (0, 0)]; cam, w, fio = arco('teixo', y_(meia_(H)), (.0070, .0135, .0175, .0165, .0150, .0165, .0175, .0135, .0070), (.0050, .0085, .0108, .0125, .0150, .0125, .0108, .0085, .0050), 13); ZC = -.0885; corda_('teixo-corda', [(0, .012, ZC), (0, .742, ZC), (0, 1.472, ZC)]); enrola(b, 'arco-punho', .0168, .112, .0090, seed=11, lados=6)
    no = f.torno(liso([(.0072, .0), (.0085, .006), (.0068, .016), (.0, .026)], n_(60, 14)), n_(80, 18), torce_); b.poe('arco-chifre', no, f.torneado([(.0078, .0), (.0082, .007), (.0, .027)], 5, quina=80), id=47, gaiola=.0030, peso=.9); cima, baixo = T(0, 1.470, -.0850), T(0, .014, -.0850) @ f.mat(f.rot_x(PI)); fio('arco-fio', 1.150, .034, .0042, 12)
    PA = onde(cam, w, ZC); b.monta('arco', ('teixo', I), ('teixo-corda', I), ('arco-punho', T(0, .686, .0745)), ('arco-chifre', cima, baixo), anc=dict(pende=PA), lod=0); b.monta('arco-cor', ('arco-fio', I, OUTRA), lod=0)
    # (bent back: set in at the hand, its tips turned away from the string, which lies on them)
    H = [(-.716, -.096), (-.700, -.121), (-.671, -.146), (-.632, -.160), (-.584, -.157), (-.500, -.130), (-.360, -.070), (-.200, -.014), (-.090, -.003), (0, -.012)]; cam, w, fio = arco('dobrado', y_(meia_(H)), (.0080, .0088, .0112, .0155, .0185, .0165, .0140, .0165, .0185, .0155, .0112, .0088, .0080), (.0062, .0068, .0078, .0090, .0100, .0120, .0150, .0120, .0100, .0090, .0078, .0068, .0062), 21)
    tr_ = cam[:, 2] - w - .0016; k1 = 200 + int(np.argmin(tr_[200:])); k2 = 394; km = (k1 + k2) // 2; Q = [(0, cam[k, 1], tr_[k]) for k in (k2, km, k1)]; corda_('dobrado-corda', Q + [(0, 1.484 - y, z) for _, y, z in Q[::-1]]); fio('dobrado-fio', 1.075, .050, .0046, 13)
    PD_ = onde(cam, w, float(tr_[k1]), k1); b.monta('arco-dobrado', ('dobrado', I), ('dobrado-corda', I), ('arco-punho', T(0, .686, .0645)), anc=dict(pende=PD_), lod=0); b.monta('arco-dobrado-cor', ('dobrado-fio', I, OUTRA), lod=0)
    # (the club)
    P = [(.0165, .0), (.0195, .012), (.0150, .032), (.0152, .24), (.0215, .42), (.0340, .575), (.0440, .670), (.0435, .735), (.0300, .785), (.0, .802)]; nos = [(k * 2.4, .47 + .034 * k + .010 * math.sin(k * 5)) for k in range(9)]
    def raiz(u, v, a, y): r = np.interp(y, [q[1] for q in P], [q[0] for q in P]); k = np.zeros(np.broadcast(a, y).shape); [np.maximum(k, dom(np.hypot(((a - g + PI) % TAU - PI) * np.maximum(r, .01), y - h), .0175 + .0035 * math.sin(i * 3)), out=k) for i, (g, h) in enumerate(nos)]; return .0088 * k + .0009 * rd(np.cos(a) * r, v * .10, np.sin(a) * r, .006, 3, 2) + .0020 * rd(np.cos(a) * r, v, np.sin(a) * r, .05, 5, 2), dict(ponto=passo(.72, .90, k), tom=np.clip(.45 + 1.1 * rd(np.cos(a) * r, v * .3, np.sin(a) * r, .05, 6, 2), 0, 1))
    b.poe('raiz', f.torno(liso(P, max(200, int(.90 / .0011 / FINO))), n_(300, 60), raiz), f.torneado([(P[i][0] * (1.10 if i > 3 else 1.03), P[i][1]) for i in (0, 2, 3, 4, 5, 6, 7, 8, 9)], 9, quina=85), id=10, gaiola=.0110, peso=.85); enrola(b, 'raiz-couro', .0162, .130, .0115, seed=14); alca(b, 'raiz-alca', [(.004, .020, .015), (.028, -.012, .022), (.026, -.070, .004), (-.004, -.092, -.004), (-.028, -.066, .004), (-.024, -.010, .018), (-.004, .020, .015)], .0028); enrola(b, 'raiz-fio', .0166, .026, .0042, id=1, seed=15, peso=1.1)
    b.monta('clava', ('raiz', I), ('raiz-couro', T(0, .050, 0)), ('raiz-alca', GIRA), anc=dict(pende=(0, -.088, 0)), lod=110); b.monta('clava-cor', ('raiz-fio', T(0, .186, 0)), lod=0); b.perto['clava'] = [((0, .62, 0), .42, 30, 6)]; b.perto['arco'] = [((0, .742, 0), .40, 66, 6)]; b.perto['arco-dobrado'] = [((0, .742, 0), .40, 66, 6)]



# ------------------------------ the paint of the rest ------------------------------
@feito
def armas(tam=TAM or 2048):
    r = A.assado('armas', lambda: assa((elmo_grego, elmo_romano, elmo_egipcio, elmo_asteca, elmo_nordico, elmo_classico, elmo_couro, lancas, espadas, arcos), tam, MASC)); T_ = B.limpo(t.Tela(r[1], r[2])); P = T_.P; i = T_.id; K = lambda k: T_[k][..., None]; L = t.lin; n = t.ruido(P, .030, 3, 3)[..., None]; fi = t.ruido(P, .0030, 6, 1)[..., None]; ti = K('tom'); um = np.ones(3, F32)
    T_.poe(pintado(T_, K, 1), i(1)); T_.poe(curtido(T_, K, '#5a3420', 3), i(4)); T_.poe(metal_(T_), i(6)); fresno = t.madeira(T_, (0, 1, 0), '#b08a58', '#6d4728', rug=.50, cera=.35); T_.poe(fresno, i(10)); T_.poe(t.madeira(T_, (0, 1, 0), '#2c1c14', '#120a07', rug=.34, cera=.6, s=4), i(10) * T_['preto'])
    # (hair, neutral: dark at the root, each lock its own light)
    c = F32(.60) * (.30 + 1.05 * ti) * (.62 + .50 * K('mancha')) * um; T_.poe((c, .40 + .16 * n[..., 0], 0.0, 0.0), i(15))
    # (the lining, stitched; the crest's box, in black and white)
    T_.poe(curtido(T_, K, '#7a6444', 5), i(40)); c = L('#8a6a44') * (.7 + .6 * n); c = t.mist(c, F32(.030) * um, K('preto')[..., 0] * .95); c = t.mist(c, L('#e8dcc2') * (.8 + .3 * n), K('claro')[..., 0] * .95); T_.poe((c, .50 + .14 * n[..., 0], 0.0, 0.0), i(41))
    # (the eagle: brown feathers with pale ribs, paler about the face; its mouth, its eye of shell and dark stone; the great bird's feathers, neutral)
    c = t.mist(L('#24140c'), L('#7d5630'), np.clip(T_['tom'] * 1.1 - .05, 0, 1)) * (.75 + .5 * n); c = t.mist(c, L('#d9c49c') * (.7 + .5 * n), np.clip(T_['mancha'] * 1.1 - .45, 0, .85)); c = t.mist(c, L('#c9b084'), K('ponto')[..., 0] * .55); T_.poe((c * (1 + (fi - .5) * .3), .54 + .14 * n[..., 0], 0.0, 0.0), i(42)); T_.poe((L('#4a1a14') * (.55 + .7 * n), .46, 0.0, 0.0), i(43))
    c = L('#d08a1c') * (.75 + .5 * n); c = t.mist(c, L('#0c0a0a'), np.clip(T_['preto'], 0, 1)); T_.poe((c, np.where(T_['preto'] > .5, .10, .30), 0.0, 0.0), i(44)); q = F32(.40) + F32(.62) * passo(.05, .95, T_['mancha'])[..., None]; c = q * (.70 + .60 * ti) * np.array([.94, 1.0, 1.02], F32); c = t.mist(c, np.array([.34, .30, .26], F32), K('ponto')[..., 0] * .9); T_.poe((c, .36 + .12 * n[..., 0], 0.0, 0.0), i(2))
    # (flint, sinew, bone with what its lines hold, oak cut with a fret, yew pale on its back, horn and sinew)
    v = t.ruido(P, .012, 8, 3); c = t.mist(L('#3a332c'), L('#8d8272'), np.clip(v * 1.5 - .35 + .35 * (T_['tom'] - .5), 0, 1)) * (.8 + .4 * n) * (1 + .5 * K('tom') * T_.aresta[..., None]); T_.poe((c, .22 + .16 * v, 0.0, 0.0), i(45)); T_.poe((L('#cbb489') * (.55 + .7 * n) * (.8 + .4 * ti), .56, 0.0, 0.0), i(46))
    m = t.marfim(T_, '#e6d6b2', '#8a5a2c', rug=.32); c = t.mist(m[0], L('#2a170c'), np.clip(K('ponto')[..., 0] * .85, 0, 1)); T_.poe((c, *m[1:]), i(47)); T_.poe((L('#c98f45') * (.8 + .4 * n), .30, 1.0, 0.0), i(47) * T_['claro']); cv = t.madeira(T_, (0, 1, 0), '#7b532f', '#2f1b0f', rug=.46, cera=.45, s=2); T_.poe((t.mist(cv[0], L('#1c0f08'), T_['preto'] * .85), *cv[1:]), i(48))
    tx = t.madeira(T_, (0, 1, 0), '#a8602e', '#5c2c14', rug=.36, cera=.6, s=6); al = t.madeira(T_, (0, 1, 0), '#e2c48c', '#b88f56', rug=.40, cera=.5, s=7); T_.poe((t.mist(tx[0], al[0], T_['claro']), tx[1], 0.0, tx[3]), i(49)); ch = t.mist(L('#1d1511'), L('#6a4a30'), np.clip(t.ruido(P * np.array([1, .12, 1], F32), .010, 9, 3) * 1.6 - .5, 0, 1)); ne = t.madeira(T_, (0, 1, 0), '#b5793a', '#6e3f1c', rug=.42, cera=.6, s=8); T_.poe((t.mist(ch, ne[0], T_['claro']), .26 + .14 * n[..., 0], 0.0, 0.0), i(50))
    T_.suja('#1c120b', .50, .10, 1 - .5 * i(6)); T_.gasta(.30, 1.25, -.05, 1 - i(6, 45)); B.guarda_('armas', r, T_.fim(ao=.95), A)


if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if k != 'ver']; A.main(a) if a else None
    if 'ver' in sys.argv: [B.olha(k, A=A) for k in A.FEITO if k in a]
