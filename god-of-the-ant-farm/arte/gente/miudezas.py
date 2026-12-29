# miudezas: what the two of the gate wear and carry beside the wool — his boots, the bands of his shins, his ring; her shoes, her hairpin, her
# earrings, her beads. Each is carved whole (the high), dressed in a light mesh of the same plan (so every level reads the same picture), baked by
# the palaces' oven and painted with the palaces' brushes (../nobre: forma, forno, tinta). Nothing here is drawn by chance: a seed for each foot.
#   python arte/gente/miudezas.py lugares PASTA                    asks the clay where the ring, the lobes, the knot and the neck are → PASTA/lugares.json
#   python arte/gente/miudezas.py barro PASTA [pai|filha]          the high models alone, to judge the form in the clay studio (barro.py) → PASTA/barro-*.npz
#   python arte/gente/miudezas.py faz PASTA [pai|filha] [lado=2048] [ns=1]   the whole: carve (ns: how finely), bake, paint → PASTA/miudezas-<quem>.js (three levels, three pictures).
#       saia=ARQUIVO-{quem}.npz: the true tunic makes the shade of the hem · guarda=1: the oven's work kept, and so=tinta paints again from it · ver=1: the pictures side by side, and the painted clay
#   python arte/gente/miudezas.py medidas PASTA                    each foot, each sole's outline, each shin by its height, for who dresses them → PASTA/medidas.json
# The stance is the clothes' hand's: PASTA/../roupa/postura.json when it is there (each ankle, where each foot points, the ground), else POSTURA below.
import base64, io, json, math, os, pickle, sys, time
import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import CubicSpline
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), 'nobre')]
os.environ.setdefault('FORNO_FIOS', '2')
import forma as fo
from forma import Malha, Peca, grade, junta, nrm
TAU = 2 * math.pi; F32 = np.float32
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
sino = lambda x, w: np.exp(-(np.asarray(x, float) / w) ** 2)


# ------------------------------------------------------------------ the stance ------------------------------------------------------------------
# metres, each person's own frame (+x their left, the face to +z, the eyes at y 1.700). chao: the ground; for each foot: the ankle's middle (tornozelo),
# where the toes point (rumo: degrees outward from +z) and the shin's way up (canela: from the ankle toward the knee).
POSTURA = dict(
    pai=dict(chao=0., d=dict(tornozelo=(-.088, .098, -.028), rumo=9., canela=(.018, 1., .035)), e=dict(tornozelo=(.104, .098, .030), rumo=19., canela=(-.01, 1., .115))),
    filha=dict(chao=0., d=dict(tornozelo=(-.062, .087, .022), rumo=13., canela=(-.04, 1., .03)), e=dict(tornozelo=(.066, .087, -.022), rumo=8., canela=(.025, 1., .23))))


def postura(quem, pasta=None):
    """The stance of one of them: the clothes' hand's numbers over our own guess, whichever of them it has written. Its list of legs says each ankle, each knee and the foot's way (degrees about y, + to the person's left)."""
    P = json.loads(json.dumps(POSTURA[quem])); arq = [q for q in (os.path.join(pasta or '', '..', 'roupa', n) for n in ('postura.json', 'corpo-do-pano.json')) if pasta and os.path.exists(q)]
    if not arq: return P
    J = json.load(open(arq[0])); J = J.get(quem, {}); P['chao'] = float(J.get('chao', P['chao']))
    for k in 'de': P[k].update({a: b for a, b in (J.get(k) or {}).items() if a in P[k]})
    for p in J.get('pernas', []):
        q = P[p['lado'][0]]; q['tornozelo'] = p['tornozelo']
        if 'rumo' in p: q['rumo'] = float(p['rumo']) * (1 if p['lado'][0] == 'e' else -1)
        if 'joelho' in p: q['canela'] = [a - b for a, b in zip(p['joelho'], p['tornozelo'])]
    return P


def quadro_do_pe(P, k):
    """The foot's frame in the person's (4 × 4, from the mm of a LEFT foot: x outward, y up from the ground, z to the toes): the right one is mirrored."""
    p = P[k]; s = 1 if k == 'e' else -1; a = math.radians(p['rumo']) * s; c, n = math.cos(a), math.sin(a); M = np.eye(4); M[:3, 0] = np.array([c, 0, -n]) * s; M[:3, 1] = (0, 1, 0); M[:3, 2] = (n, 0, c); M[:3, :3] *= .001; t = p['tornozelo']; M[:3, 3] = (t[0], P['chao'], t[2]); return M


def canela_no_pe(P, k):
    """The shin's way up in the foot's own frame."""
    M = quadro_do_pe(P, k); v = np.linalg.solve(M[:3, :3], np.array(P[k]['canela'], float)); return v / v[1]


# ------------------------------------------------------------------ small tools ------------------------------------------------------------------
class Onda:
    """A slow wandering along a line or over a sheet, from a seed: about −1 to 1."""
    def __init__(s, semente): s.r = np.random.default_rng(semente)
    def linha(s, passo, volta=None):
        """f(x): a wandering whose features are passo long; volta: it closes there."""
        n = 64 if volta is None else max(3, int(round(volta / passo))); k = s.r.normal(size=n)
        if volta is None: k = np.concatenate([k, k[:1]]); f = CubicSpline(np.arange(n + 1), k, bc_type='periodic'); return lambda x: np.clip(f((np.asarray(x, float) / passo) % n) * .62, -1.2, 1.2)
        f = CubicSpline(np.arange(n + 1) * volta / n, np.append(k, k[0]), bc_type='periodic'); return lambda x: np.clip(f(np.asarray(x, float) % volta) * .62, -1.2, 1.2)
    def folha(s, pu, pv, volta_u=None):
        """f(u, v): the same over a sheet; volta_u: it closes along u."""
        n = 32 if volta_u is None else max(3, int(round(volta_u / pu))); T = nd.spline_filter(s.r.normal(size=(n, 32)), mode='grid-wrap'); e = pu if volta_u is None else volta_u / n
        return lambda u, v: np.clip(nd.map_coordinates(T, [np.ravel(np.broadcast_to(np.asarray(u, float) / e, np.broadcast_shapes(np.shape(u), np.shape(v)))), np.ravel(np.broadcast_to(np.asarray(v, float) / pv, np.broadcast_shapes(np.shape(u), np.shape(v))))], order=3, mode='grid-wrap', prefilter=False).reshape(np.broadcast_shapes(np.shape(u), np.shape(v))) * .72, -1.3, 1.3)


def une(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def elip(p, c, r): q = (p - np.asarray(c, float)) / r; a = np.linalg.norm(q, axis=1); b = np.linalg.norm(q / r, axis=1); return a * (a - 1) / np.maximum(b, 1e-9)
def cone(p, a, b, ra, rb): a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; t = np.clip((p - a) @ d / (d @ d), 0, 1.35); return np.linalg.norm(p - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)
def arco(P): return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


# ------------------------------------------------------------------ a shod foot ------------------------------------------------------------------
# The clay of the foot in its leather (mm, a left foot): a few masses melted together. e: lengths, l: breadths — hers is his smaller and finer.
def massa_dele(p, sobe):
    p = p * [1, 1, 1]; k = np.interp(p[:, 2], (60, 150), (24, 19)); p[:, 1] = np.maximum(p[:, 1], k + .25 * (p[:, 1] - k))   # (under the bulge of the foot the leather goes down straight to the welt)
    d = elip(p, (0, 37, -28), (33, 43, 37.5)); d = une(d, cone(p, (0, 74, -7), sobe, 37.5, 39.5), 24)
    d = une(d, cone(p, (-3, 61, 15), (-5, 29, 108), 33.5, 22), 18); d = une(d, elip(p, (0, 25, 108), (48.5, 23, 50)), 16)
    d = une(d, elip(p, (-4, 19, 155), (39.5, 16.5, 51)), 14); d = une(d, elip(p, (-22, 20, 166), (19, 17.5, 39)), 15)   # (the toes; and the great one, that an old shoe shows)
    d = une(d, elip(p, (20, 24, 46), (22, 24, 62)), 16); d = une(d, elip(p, (-14, 33, 46), (22, 30, 56)), 16); d = une(d, elip(p, (-40.5, 21, 121), (12, 14, 21)), 16)   # (the outer edge, the arch filled, the joint of the great toe: it swells sideways, never above the instep)
    for x, y, z in ((33, 88, -6), (-34, 94, 0)): d = une(d, elip(p, (x, y, z), (10, 14, 13)), 15)   # (the two bones of the ankle)
    return d


def massa_dela(p, sobe):
    p = p * [1, 1, 1]; k = np.interp(p[:, 2], (50, 140), (19, 13)); p[:, 1] = np.maximum(p[:, 1], k + .25 * (p[:, 1] - k))
    d = elip(p, (0, 34, -26), (28.5, 39, 33.5)); d = une(d, cone(p, (0, 70, -6), sobe, 31.5, 34), 20)
    d = une(d, cone(p, (-2, 56, 15), (-4, 24, 100), 28, 18.5), 17); d = une(d, elip(p, (0, 21, 100), (41, 19.5, 46)), 14)
    d = une(d, elip(p, (-4, 16, 145), (31.5, 14.5, 47)), 13); d = une(d, elip(p, (-10, 15, 163), (16.5, 13, 37)), 14)   # (it runs to a soft point)
    d = une(d, elip(p, (16, 20, 44), (19, 19, 56)), 14); d = une(d, elip(p, (-11, 27, 43), (18, 25, 50)), 14)
    for x, y, z in ((27.5, 84, -5), (-28, 89, 0)): d = une(d, elip(p, (x, y, z), (8, 11, 11)), 13)
    return d


# the rings of the plan, from the welt to the collar: where twelve places round the foot are (from the heel's back, by the outer side, to the toes, and back by the inner one)
ANEIS = [
    [(0, 12, -64), (21, 12, -56), (32, 12, -30), (36, 12, 32), (47, 12, 96), (32, 12, 163), (-13, 12, 206), (-40, 12, 172), (-47, 12, 120), (-31, 12, 42), (-31, 12, -30), (-21, 12, -56)],
    [(0, 32, -67), (22, 32, -58), (34, 32, -30), (38, 29, 32), (49, 26, 96), (32, 23, 162), (-13, 22, 205), (-40, 24, 171), (-49, 28, 119), (-33, 33, 42), (-33, 32, -30), (-22, 32, -58)],
    [(0, 60, -64), (21, 60, -55), (33, 58, -28), (33, 56, 32), (35, 41, 92), (20, 33, 146), (-12, 32, 180), (-29, 35, 152), (-36, 44, 110), (-29, 60, 44), (-32, 61, -28), (-21, 60, -55)],
    [(0, 86, -52), (20, 86, -45), (33, 85, -20), (29, 80, 27), (18, 74, 64), (8, 69, 86), (-3, 67, 95), (-13, 70, 86), (-21, 76, 64), (-29, 84, 28), (-33, 87, -18), (-20, 86, -45)],
    [(0, 107, -44), (20, 107, -38), (35, 106, -18), (35, 105, 12), (23, 104, 32), (9, 103, 41), (-1, 103, 43), (-11, 103, 41), (-24, 104, 32), (-36, 106, 12), (-36, 107, -18), (-20, 107, -38)],
    [(0, 138, -46), (21, 138, -40), (37, 137, -20), (39, 136, 4), (29, 135, 26), (13, 134, 37), (0, 134, 39), (-13, 134, 37), (-29, 135, 26), (-39, 136, 4), (-37, 137, -20), (-21, 138, -40)]]


class Pe:
    """The leather over a foot as a sheet: s goes round it (0 the heel, by the outer side, .5 the toes), t from the welt (0) to the collar (1). The plan is
    laid on the clay and slides on it until its rows lie even; then any net — the carver's, the game's — is a choice of rows and columns of the one sheet."""
    NS, NT = 160, 61
    def __init__(p, massa, escala, gola, sobe, sola=12., mola=8.):
        e = np.asarray(escala, float); R = np.array(ANEIS, float) * e; R[0, :, 1] = sola; R[5, :, 1] *= gola / R[5, :, 1].mean(); R[4, :, 1] *= .5 * (1 + gola / (136 * e[1])); p.sola, p.mola, p.gola = sola, mola, gola; p.sobe = np.asarray(sobe, float); topo = np.array([sobe[0] * 150 , 150 * e[1], sobe[2] * 150 - 5]); f = lambda q: massa(q, topo)
        for i in (4, 5): R[i] += p.sobe * [1, 0, 1] * (R[i, :, 1:2] - 74 * e[1])   # (the shaft goes with the shin)
        du = np.linalg.norm(np.diff(np.concatenate([R, R[:, :1]], 1), axis=1), axis=2)[:4].mean(0); ks = np.concatenate([[0], np.cumsum(du)]) / du.sum(); ks[:] = ks + (.5 - ks[6]) * np.sin(np.pi * ks); dv = np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1); kt = np.concatenate([[0], np.cumsum(dv)]) / dv.sum()
        S, T = np.arange(p.NS) / p.NS, np.linspace(0, 1, p.NT); A = CubicSpline(ks, np.concatenate([R, R[:, :1]], 1), axis=1, bc_type='periodic')(S); P = CubicSpline(kt, A, axis=0)(T).transpose(1, 0, 2)   # (ns, nt, 3)
        def grad(q): d = f(q); h = .4; return d, nrm(np.stack([f(q + np.eye(3)[k] * h) - d for k in range(3)], 1))
        for v in range(12):
            q = P.reshape(-1, 3); d, n = grad(q); n = n.reshape(P.shape); d = d.reshape(P.shape[:2]); n[:, 0, 1] = 0; n[:, -1, 1] = 0; g = np.maximum(np.linalg.norm(n, axis=2), .35); P = P - n * (d / g ** 2)[..., None]
            if v < 9: L = (np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 2; P[:, 1:-1] += .45 * ((P[:, 2:] + P[:, :-2]) / 2 - P[:, 1:-1]) + .25 * (L - P)[:, 1:-1]
        p.P = P; P[..., 1] += p.salto(P[..., 2]) ; p.C = [nd.spline_filter(np.concatenate([P[-8:, :, k], P[:, :, k], P[:9, :, k]], 0), order=3, mode='nearest') for k in range(3)]
        p.volta = np.linalg.norm(np.diff(np.concatenate([P, P[:1]]), axis=0), axis=2).sum(0); p.alto = np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0); p.v = np.concatenate([[0], np.cumsum(p.alto)])
    def salto(p, z): """How much the toe of an old sole stands off the ground."""; return p.mola * np.clip((np.asarray(z, float) - 108) / 97, 0, 1.2) ** 1.8
    def em(p, s, t):
        """The place of (s, t) on the sheet (mm)."""
        s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); c = [((s % 1) * p.NS + 8).ravel(), (np.clip(t, 0, 1) * (p.NT - 1)).ravel()]; return np.stack([nd.map_coordinates(k, c, order=3, mode='nearest', prefilter=False) for k in p.C], -1).reshape(*s.shape, 3)
    def normal(p, s, t):
        h = .004; a = p.em(np.asarray(s) + h, t) - p.em(np.asarray(s) - h, t); lo, hi = np.maximum(np.asarray(t, float) - .012, 0), np.minimum(np.asarray(t, float) + .012, 1); b = p.em(s, hi) - p.em(s, lo); return nrm(np.cross(b, a))
    def t_da_altura(p, s, y):
        """The row that stands at the height y over the place s."""
        s, y = np.broadcast_arrays(np.asarray(s, float), np.asarray(y, float)); T = np.linspace(.45, 1, 90); Y = p.em(s.ravel()[:, None], T[None])[..., 1]; return np.array([np.interp(b, np.maximum.accumulate(a), T) for a, b in zip(Y, y.ravel())]).reshape(s.shape)
    def uv(p, s, t):
        """The sheet laid flat (metres): each row as long as it is, open at the heel."""
        t = np.asarray(t, float); w = np.interp(t, np.linspace(0, 1, p.NT), p.volta); return np.stack(np.broadcast_arrays((np.asarray(s, float) - .5) * w, np.interp(t, np.linspace(0, 1, p.NT), p.v)), -1) * .001


def tira(C, N, sec, uv0=0., A=None, vira=False, ponta=False):
    """A strip along the line C (n, 3) lying on a skin whose normals are N: sec (n or 1, k, 2) its section — across and out, mm —; its uv in metres (along, round the section)."""
    C, N = np.asarray(C, float), nrm(np.asarray(N, float)); T = nrm(np.gradient(C, axis=0)); N = nrm(N - T * (N * T).sum(1, keepdims=True)); B = np.cross(T, N); sec = np.broadcast_to(np.asarray(sec, float), (len(C), *np.shape(sec)[-2:])); P = C[:, None] + B[:, None] * sec[..., :1] + N[:, None] * sec[..., 1:]
    u = arco(C) * .001 + uv0; v = np.concatenate([np.zeros((len(C), 1)), np.cumsum(np.linalg.norm(np.diff(sec, axis=1), axis=2), axis=1)], 1).mean(0) * .001; m = grade(P, vira=not vira, uv=np.stack(np.broadcast_arrays(u[:, None], v[None]), -1), A=A)
    if ponta:   # (its two ends closed)
        k = sec.shape[1]; n = len(C); i = np.arange(k); F = [np.stack([np.full(k - 2, j * k), j * k + i[1:-1], j * k + i[2:]], 1)[:, ::1 if (j == 0) == vira else -1] for j in (0, n - 1)]; m = Malha(m.V, np.concatenate([m.tri(), *F]), m.A, m.uv)
    return m


def em_metros(m):
    """(the flat plan of a strip swept in mm)"""
    m.uv = m.uv * .001; return m


def bola(c, eixos, r, nu, nv, sulco=None):
    """A ball drawn out along its axes (rows), its uv round it; the light one of a knot, of a berry."""
    u, v = np.meshgrid(np.linspace(0, TAU, nu + 1), np.linspace(0, np.pi, nv + 1), indexing='ij'); d = np.stack([np.sin(v) * np.sin(u), -np.cos(v), np.sin(v) * np.cos(u)], -1); E = np.asarray(eixos, float); P = np.asarray(c, float) + (d * r) @ E; m = grade(P, uv=np.stack([u * np.mean([r[0], r[2]]), v * r[1] * 1.1], -1) * .001); m.N = nrm((d / r) @ E).reshape(-1, 3)
    t = m.tri(); V = m.V[t]; s_ = np.einsum('ij,ij->i', np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), m.N[t].sum(1)); m.F = t if s_.sum() > 0 else t[:, ::-1]; return fo.limpa(m)


def no_cego(c, eixos, r, g, n=150, k=12):
    """A tight knot of a strip: a trefoil pressed flat, r its breadth, g its thickness (mm)."""
    f = np.linspace(0, TAU, n, endpoint=False); C = np.stack([(2 + np.cos(3 * f)) * np.cos(2 * f), (2 + np.cos(3 * f)) * np.sin(2 * f), 1.25 * np.sin(3 * f)], 1) / 3 * [r, r * .86, r * .62]; m = fo.varre(fo.redonda(k, g * 1.25, g * .85), C @ np.asarray(eixos, float) + c, fecha=True); m.uv = None; return m


# ------------------------------------------------------------------ his boot ------------------------------------------------------------------
COURO, SOLA, CORREIA, LA, FERRO, PEDRA, OSSO, BRONZE, CABRA, SOLINHA, CORDAO, MEIA, VIDRO = range(1, 14)   # (the painter's numbers)


class Bota:
    """An old man's boot (mm, a left one): the upper cut in one piece and lapped in front, a thong twice round the ankle, a sole of three leathers on its nails.
    remendo: the thong broke once and was knotted. gasto: how the heel wore, outward."""
    ESP, VAO = 2.2, (14., 22.)      # (how thick the leather is at the rim; how far in and down its lining goes, to the leg)
    def __init__(b, sobe, semente, remendo=False):
        b.pe = p = Pe(massa_dele, (1, 1, 1), 134, sobe); b.o = o = Onda(semente); b.remendo = remendo; p1 = lambda q, v=1.: o.linha(q, v)
        b.borda, b.abre, b.vinco_, b.lap, b.larga, b.torce = p1(.17), p1(.25), [(o.linha(24.), o.linha(17.)) for _ in range(5)], o.linha(.11), o.linha(31.), o.linha(23.); b.mole, b.mole2, b.preg, b.pregas_a = o.folha(.09, .22, 1.), o.folha(.035, .09, 1.), o.linha(.05, 1.), o.linha(.03, 1.)
        b.yc = lambda s: 101.5 + 5.5 * np.cos(TAU * np.asarray(s, float)) + 1.2 * np.sin(2 * TAU * np.asarray(s, float) + 1)      # (the thong sits higher at the heel, lower at the bend of the foot)
    def fundo(b, s, t, y):
        """The great forms, that the light mesh has too: the leather drawn in by the thong and swelling on both sides, the slack collar (mm outward)."""
        d = np.abs(y - b.yc(s)); c = sst(.93, 1, t); fr = sino(((s - .5 + .5) % 1 - .5), .10); return -3.4 * (1 - sst(8, 16, d)) + 1.9 * sino(d - 20, 7.5) * (.65 + .35 * b.abre(s)) + c * (.4 + 1.7 * b.abre(s + .3) + 2.8 * fr)
    def sup(b, s, t):
        """The boot's skin at (s, t): the places and the outward normals of the sheet."""
        p = b.pe; P = p.em(s, t); N = p.normal(s, t); P = P + N * b.fundo(s, t, P[..., 1])[..., None]; P[..., 1] += (4.6 * b.borda(s) - 5. * sino(((s - .53 + .5) % 1) - .5, .045)) * sst(.84, 1, t); return P, N
    def couro(b, s, t, P, N, fino=1.):
        """What the carver cuts in it (mm outward) and the painter's marks: where it folds, where it is cut, the thread. fino: how much of the creases and the stitches (a light net is fitted to the great forms: a corner that ran up a crease was a spike)."""
        p = b.pe; x, y, z = P[..., 0], P[..., 1], P[..., 2]; w = np.interp(t, np.linspace(0, 1, p.NT), p.volta); d = np.zeros_like(x); dobra = np.zeros_like(x); de = lambda c: ((s - c + .5) % 1) - .5; cima = sst(.25, .72, N[..., 1])
        # the foot's own bend: four creases across the ball, from the great toe's joint back to the little one's
        for (o1, o2), z0, f, l in zip(b.vinco_, (92, 103, 116, 129), (1.0, 2.5, 3.1, 1.6), (2.4, 3.0, 3.6, 2.8)):
            q = z - (z0 - .26 * x + 3.0 * o1(x + z0)); a = cima * (1 - sst(28, 54, np.abs(x + 9 + 6 * o2(z0)))) * np.clip(.72 + .45 * o2(x), .1, 1.1); d += f * a * (-sino(q, l) + .62 * sino(np.abs(q) - 2.4 * l, 1.5 * l)); dobra += a * sino(q, l * .55) * min(1, f / 2)
        # the bend of the ankle: soft rolls across the instep, that die at the two bones; and two behind, over the heel
        for k, (dy, f) in enumerate(((-37, 1.5), (-27, 2.6), (-17.5, 1.2))): q = y - (b.yc(.5) + dy + 1.6 * b.lap(s * 1.2 + k) + 60 * de(.5) ** 2); a = np.clip(1 - np.abs(de(.5)) / .24, 0, 1) ** .7 * cima ** .3; d += f * a * (-sino(q, 2.4) + .8 * sino(q - 5.2, 3.0)); dobra += .8 * a * sino(q, 1.5)
        for dy, f in ((-21, 1.5), (-30, .9)): q = y - (b.yc(0) + dy + 1.4 * b.lap(s + dy)); a = np.clip(1 - np.abs(de(0.)) / .16, 0, 1); d += f * a * (-sino(q, 2.2) + .7 * sino(np.abs(q) - 5, 3)); dobra += .6 * a * sino(q, 1.4)
        # gathered: where the thong draws it in, and round the toes where it was turned under the sole
        dt = y - b.yc(s); g = sst(5, 11, np.abs(dt)) * (1 - sst(13, 25 + 7 * b.preg(s * 1.0), np.abs(dt))); f = s * 17 + .26 * b.preg(s) + .10 * b.pregas_a(s + .4); d += g * np.maximum(.75 + .95 * b.pregas_a(s), 0) * (np.sin(np.pi * f) ** 2 - .5) * 1.35; h = np.clip(1 - np.abs(de(.5)) / .19, 0, 1) ** .6 * np.clip(1 - t / .13, 0, 1) ** 1.4; f = s * 54 + .62 * b.preg(s + .2) + .3 * b.pregas_a(s); d += h * (1.5 + .7 * b.pregas_a(s + .1)) * (np.abs(np.sin(np.pi * f)) ** .6 - .7)
        dobra += .5 * h * (1 - np.abs(np.sin(np.pi * f)) ** .4)
        # the lap: the outer side of the front laid over the inner one, its cut edge standing
        lp = .5 + .036 - .115 * (1 - t) + .006 * b.lap(t * 1.7); q = de(lp) * w; f = sst(.44, .52, t); gr = f * 2.7 * sst(.5, -.5, q) * np.exp(np.minimum(q, 0) / 26); d += gr + f * .7 * sino(q + 2.2, 1.6); corte = .45 * f * sino(q - .1, .75); d -= f * .5 * sino(q - 1.6, 1.1)
        # the one seam of a boot cut in one piece: up its inner side, two edges drawn together by a waxed thread
        q = de(.795 + .012 * b.lap(t + 5)) * w; f = sst(.012, .03, t) * (1 - sst(.965, .985, t)); d += f * (-1.0 * sino(q, .75) + .62 * sino(np.abs(q) - 2.0, 1.5)); v = np.interp(t, np.linspace(0, 1, p.NT), p.v); k = (v / 5.2 + .10 * q) % 1 - .5; fio = f * (1 - sst(2.6, 3.4, np.abs(q))) * (1 - sst(.11, .19, np.abs(k))); d += .75 * fio; d -= f * .8 * sino(np.abs(q) - 3.3, .8) * (1 - sst(.12, .22, np.abs(k)))
        # the stitches of the welt pull it down; the slack of years
        k = (s * w / 6.4 + .3 * b.preg(s)) % 1 - .5; a = np.clip(1 - v / 6.5, 0, 1) * (.6 + .5 * b.pregas_a(s)); d += a * (-.7 * sino(k, .17) + .1); gr = gr + .95 * b.mole(s, t); d += .95 * b.mole(s, t) + .42 * b.mole2(s, t); return (gr + fino * (d - gr)) * (.1 + .9 * sst(9.5, 14, np.abs(dt))), dict(dobra=np.clip(dobra, 0, 1), corte=np.clip(corte + sst(.988, .998, t), 0, 1), fio=fio)

    def colunas(b, n, cortes=None, de=None): return colunas(b.pe, n, cortes, de)
    def cabedal(b, ns=1000, nt=380, leve=None, fino=1.):
        """The upper: the carver's (leve None) or a light one of these columns and rows (the last ones over the rim and in). The lining goes down with the leather: hung straight, it came out through the hollow of the thong."""
        p = b.pe
        if leve is None: s, t = np.meshgrid(np.arange(ns + 1) / ns, np.linspace(0, 1, nt), indexing='ij'); P, N = b.sup(s, t); d, A = b.couro(s, t, P, N, fino); P = P + N * d[..., None]; esp = 2.3; e = P[:, -1:]; n = nrm(N[:, -1:] * [1, .25, 1]); a = np.linspace(0, np.pi, 10)[1:][None, :, None]; aro = e - n * esp / 2 * (1 - np.cos(a)) + np.array([0, 1., 0]) * np.sin(a) * esp / 2; j = nt - 1 - np.round(np.linspace(0, .13 * nt, 12)[1:]).astype(int); dentro = P[:, j] - nrm(N[:, j]) * (esp + .25); P = np.concatenate([P, aro, dentro], 1); k = P.shape[1] - nt; A = dict(A, s=s, t=t); A = {q: np.pad(v, ((0, 0), (0, k)), mode='edge') for q, v in A.items()}; A['corte'][:, nt + 7:] = 0; A['forro'] = np.pad(np.zeros_like(s), ((0, 0), (0, k)), constant_values=1.); A['forro'][:, :nt + 5] = 0; return grade(P, vira=True, A={q: v.ravel() for q, v in A.items()})
        S, linhas = leve; i = next((i for i, v in enumerate(linhas) if isinstance(v, tuple)), 0); alt = [p.t_da_altura(S, b.yc(S) + v[0]) if isinstance(v, tuple) else np.full(len(S), v) for v in linhas]; ate = np.minimum(1, (alt[i] - .055) / linhas[i - 1]) if i else 1; T = np.stack([v * ate if j < i else v for j, v in enumerate(alt)], 1);      # (at the heel the thong comes down: a row of the sheet that stood over the thong's own folded the leather on itself)
        S = np.broadcast_to(S[:, None], T.shape); P, N = b.sup(S, T); uv = p.uv(S, T); perto_ = len(linhas) > 9; e = [P[:, -1:] - N[:, -1:] * b.ESP + np.array([0, .9, 0])] * perto_ + [P[:, -1:] - N[:, -1:] * b.VAO[0] - np.array([0, b.VAO[1], 0])]; du = [.0024, .0024 + b.VAO[1] * .0011] if perto_ else [b.VAO[1] * .0011]
        return grade(np.concatenate([P, *e], 1), vira=True, uv=np.concatenate([uv, *(uv[:, -1:] + [0, d] for d in du)], 1), A=dict(forro=np.tile(np.arange(P.shape[1] + len(e)) >= P.shape[1], len(P)).astype(float)))

    # ---- the sole: three leathers cut together with the knife, on nails whose heads the road has worn
    def planta(b, s, fora=0.):
        """The sole's outline (mm), fora outside the foot of the upper."""
        p = b.pe; P = p.em(s, 0 * np.asarray(s)); q = p.em(np.asarray(s) + .004, 0 * np.asarray(s)) - p.em(np.asarray(s) - .004, 0 * np.asarray(s)); n = nrm(np.stack([-q[..., 2], 0 * q[..., 0], q[..., 0]], -1)); return P + n * np.asarray(fora, float)[..., None] * (1 if ((P - P.mean(0)) * n).sum() > 0 else -1)
    def sola(b, ns=1300, leve=None, dentro=-3.6):
        p = b.pe; o = b.o; H = p.sola + .4; f4 = 4.4
        if leve is not None:
            S = leve; Q = [b.planta(S, np.full(len(S), f)) for f in (f4 + .25, f4 + .1, dentro)]; Y = (0., H, H - .1); P = np.stack([q * [1, 0, 1] + np.array([0, 1., 0]) * (y + p.salto(q[:, 2:3])) for q, y in zip(Q, Y)], 1); a = arco(Q[0]); v = np.array([0, H, H + 8.]); return grade(P, vira=True, uv=np.stack(np.broadcast_arrays(a[:, None], v[None]), -1) * .001)
        s = np.arange(ns + 1) / ns; ond = [(o.linha(.03, 1.), o.linha(.011, 1.), o.linha(.09, 1.)) for _ in range(3)]; per = []; A = []; y0 = 2.5
        per += [(-6.5, H * .5, 0, 0), (-6.5, 3.0, 0, 0), (-1.5, 2.6, 0, 0)]
        for k, (a, c) in enumerate(((2.5, 5.7), (5.9, 9.0), (9.2, H))):
            for u in np.linspace(0, 1, 9): q = 2 * u - 1; per.append((f4 - .55 * abs(q) ** 5 - (.55 if k < 2 else .25) * (u in (0, 1)), a + (c - a) * u, k + 1, 1))
            if k < 2: per.append((f4 - 1.5, c + .1, 0, 0))
        per += [(f4 - .9, H + .25, 3, 0), (f4 - 2.2, H + .3, 3, 0), (1.2, H + .1, 3, 0), (-.4, H - .3, 0, 0), (-2.4, H - .5, 0, 0)]; P = []; gast = 1 - .30 * np.exp(-((s - .13) / .10) ** 2) - .12 * np.exp(-((s - .47) / .07) ** 2)      # (worn down at the outer side of the heel, and at the toes)
        for f, y, k, m in per:
            d = np.zeros(ns + 1)
            if k: a, c, e = ond[k - 1]; d = .55 * a(s) + .22 * c(s) + .35 * e(s)
            q = b.planta(s, f + d); yy = y * (gast if y < H * .8 else 1 + 0 * gast) if y <= 9.1 else np.full(ns + 1, float(y)); q[:, 1] = yy + p.salto(q[:, 2]); P.append(q); A.append(np.full(ns + 1, float(k > 0)))
        P = np.stack(P, 1); k = (s * p.volta[0] / 6.4) % 1 - .5; j = [i for i, q in enumerate(per) if q[2] == 3 and not q[3]]; furo = sino(k, .16); P[:, j[1]:j[2] + 1, 1] -= (.75 * (1 - .4 * furo))[:, None]; m = grade(P, vira=True, A=dict(corte=np.stack(A, 1).ravel(), fio=np.stack([(i in j[1:3]) * (1 - furo) for i in range(len(per))], 1).ravel()))
        cab = [];                                                                                                        # (the nails: a head as broad as a fingernail, worn flat, no two alike)
        for i in range(50): u = (i + .28 * o.r.uniform(-1, 1)) / 50; c = b.planta(np.array([u]), np.array([-.6 + .6 * o.r.uniform(-1, 1)]))[0]; r = 3.9 * o.r.uniform(.86, 1.1); g = 2.7 * float(np.interp(u, s, gast)) ; k = fo.torno([(.01, 0), (r * .55, .05), (r * .86, .5), (r, 1.5), (r * .9, g), (r * .5, g + .4)], 14); k.V = k.V + [c[0], float(p.salto(c[2])), c[2]]; k.uv = None; cab.append(k.marca(prego=1.))
        return junta(m, *cab)

    # ---- the thong
    def correia(b, n):
        """Its way: from the knot at the outer front, twice round (the second turn over the first), to the knot; the places, the normals, how far along."""
        t = np.linspace(0, 1, n); s = .452 - 2 * t; e = sst(0, .035, t) * sst(1, .965, t); f = -5.0 + 10.0 * sst(.40, .60, t); y = b.yc(s) + f * e + .7 * b.torce(t * 520); T = b.pe.t_da_altura(s, y); P, N = b.sup(s, T); L = arco(P); sobe = 1.4 * sino((t - .5) * 620, 9.); return P + N * (.15 + sobe)[:, None], N, L
    def tiras(b, S, n=760):
        """The thong's turns, its knot, its two ends, and — if it broke once — the knot that mends it: [(name, the high, the light)]. S: the columns of the light leather, that are the thong's too (between two of them both are straight: neither comes out through the other)."""
        out = []; C, N, L = b.correia(n); w = 4.0 * (1 + .10 * b.larga(L)); q = np.linspace(-1, 1, 25); arco_ = 2.75 * (1 - np.abs(q) ** 5) ** .6; o = b.o; sec = np.stack([w[:, None] * (q * (1 + .04 * np.cos(q * 3)))[None], arco_[None] * np.ones((n, 1)) - .5 + .15 * o.folha(11., 1.6)(L[:, None], q[None] * 3) + .06 * o.folha(3., .8)(L[:, None], q[None] * 3)], -1); corte = np.broadcast_to(sst(.80, .95, np.abs(q)), (n, 25)); alta = tira(C, N, sec, A=dict(corte=corte.ravel()))
        k = passos(.452, 2., S, n); sl = np.array([(-4.25, -.35), (-2.7, 2.3), (2.7, 2.3), (4.25, -.35)]); lv = tira(C[k], N[k], sl); lv.s, lv.nor = (.452 - 2. * k / (n - 1)) % 1, N[k]; out.append(('correia', alta, lv))
        K, Nk = b.sup(np.array([.452]), b.pe.t_da_altura(np.array([.452]), b.yc(np.array([.452])))); K, Nk = K[0], Nk[0]; up = nrm(np.array([0, 1., 0]) - Nk * Nk[1]); la = np.cross(up, Nk); E = np.stack([la, up, Nk]); c = K + Nk * 3.6; lv = bola(c, E, np.array([9.3, 8.3, 5.7]), 9, 4); lv.longe = bola(c, E, np.array([9.8, 8.8, 6.]), 5, 2); out.append(('no', no_cego(c, E, 7.6, 2.3).marca(corte=.15), lv))
        for i, (ds, comp, cai, vira) in enumerate(((-.050, 60., 1., .95), (.034, 43., .85, -1.0))):      # (the two ends hang from it over the instep, each its own way)
            u = np.linspace(0, 1, 60); s = .452 + ds * (.25 + 1.0 * u ** .8) + .008 * np.sin(u * 5 + i); T0 = float(b.pe.t_da_altura(np.array([.452]), b.yc(np.array([.452])) - 4)[0]); dT = comp / b.pe.v[-1] * cai; P, Nn = b.sup(s, T0 - dT * u); D = np.max([b.couro(s + v, T0 - dT * u, *b.sup(s + v, T0 - dT * u))[0] for v in (-.012, -.005, .005, .012)], 0); D = nd.gaussian_filter1d(nd.maximum_filter1d(np.maximum(D, 0), 7), 3.5); P = P + Nn * (D + 2.6 + 3.2 * np.sin(np.pi * u) * (1 - .4 * u) + 2.2 * u ** 3)[:, None]; g = arco(P); m_ = 1 - sst(.93, 1.0, u) * .55; la_ = 3.15 * m_ * (1 + .12 * o.linha(14.)(g)); Tn = nrm(np.gradient(P, axis=0)); Bn = np.cross(Tn, Nn); an = vira * np.sin(u * 2.6); Ng = Nn * np.cos(an)[:, None] + Bn * np.sin(an)[:, None]
            q = np.concatenate([np.linspace(-1, 1, 13), np.linspace(1, -1, 13)]); h = np.concatenate([.95 * (1 - np.abs(q[:13]) ** 6) ** .5, -.95 * (1 - np.abs(q[13:]) ** 6) ** .5]); se = np.stack([la_[:, None] * q[None], h[None] * np.ones((60, 1)) + .15 * o.folha(7., 1.2)(g[:, None], q[None] * 2)], -1); al = tira(P, Ng, se, A=dict(corte=np.broadcast_to(np.maximum(sst(.8, .95, np.abs(q))[None], sst(.985, 1, u)[:, None]), (60, 26)).ravel()), ponta=True); al.uv = None
            k = np.round(np.linspace(0, 59, 7)).astype(int); sl = np.stack([np.stack([la_[k] * a, np.full(7, h_)], -1) for a, h_ in ((-1.05, -.35), (0, 1.25), (1.05, -.35), (0, -1.0), (-1.05, -.35))], 1); out.append(('ponta%d' % i, al, tira(P[k], Ng[k], sl)))
        if b.remendo:
            j = int(np.argmin(np.abs(((.452 - 2 * np.linspace(0, 1, n)) - (-.355))))); c = C[j] + N[j] * 3.0; T = nrm(C[j + 3] - C[j - 3]); E = np.stack([T, np.cross(N[j], T), N[j]]); al = [no_cego(c, E, 6.4, 2.15).marca(corte=.2)]; lv = [bola(c, E, np.array([7.8, 7.2, 4.9]), 7, 4)]
            for g, a in ((1, .7), (-1, -.55)):
                u = np.linspace(0, 1, 16)[:, None]; P = c + (T * g * .55 + np.cross(N[j], T) * a) * (4 + 11 * u) + N[j] * (1.2 + 3.4 * u - 2.4 * u ** 2); q = np.concatenate([np.linspace(-1, 1, 9), np.linspace(1, -1, 9)]); h = np.concatenate([.95 * (1 - np.abs(q[:9]) ** 6) ** .5, -.95 * (1 - np.abs(q[9:]) ** 6) ** .5]); x = tira(P, np.repeat(N[j][None], 16, 0), np.stack([3.0 * q, h], -1), A=dict(corte=np.broadcast_to(sst(.9, 1, u), (16, 18)).ravel()), ponta=True); x.uv = None; al.append(x); k = [0, 8, 15]; lv.append(tira(P[k], np.repeat(N[j][None], 3, 0), np.array([(-3.1, -.3), (0, 1.15), (3.1, -.3), (0, -.9), (-3.1, -.3)])))
            out.append(('remendo', junta(*al), lv))
        return out


def passos(s0, voltas, S, n):
    """Which of the n places of a thong that starts at s0 and goes `voltas` times round (backwards) lie on the columns S; with its two ends."""
    s = s0 - voltas * np.linspace(0, 1, n); q = np.round((s0 - (np.asarray(S)[1:, None] - np.arange(4.))) / voltas * (n - 1)).ravel(); q = np.unique(np.concatenate([[0, n - 1], q[(q > 0) & (q < n - 1)]])).astype(int); L = s[q[:-1]] - s[q[1:]] > .012; L[-1] = True; return np.concatenate([[0], q[1:][L]])


def colunas(p, n, cortes=None, de=None):
    """n columns round the foot, the first and the last the same, set where the eye would miss them: the n chords that stand the least away from the welt, the instep and the collar (each goes as far as an error lets it; the error is halved until they are n).
    cortes: the places where the strip is cut in islands: as many columns in each — a coarser level cut elsewhere would read its neighbour's picture. de: the only places they may be chosen from (the columns of the finer level: what is laid on one lies on the other)."""
    if cortes is not None: L = [colunas(p, n // (len(cortes) - 1), c) for c in zip(cortes[:-1], cortes[1:])] if np.ndim(cortes) == 1 and len(cortes) > 2 else None
    if cortes is not None and L: return np.concatenate([L[0]] + [q[1:] for q in L[1:]])
    k = 480 if cortes is None else 160; s = np.linspace(*(cortes or (0, 1)), k + 1) if de is None else np.asarray(de, float); k = len(s) - 1; R = [p.em(s, 0 * s + t) * g for t, g in ((.02, 1.), (.12, 1.), (.45, 1.1), (.985, 1.6))]; lo, hi, c = 0., 40., [0, k]
    def erra(i, j): return max(np.linalg.norm(q - np.clip(q @ d / max(d @ d, 1e-9), 0, 1)[:, None] * d, axis=1).max() for q, d in ((X[i:j + 1] - X[i], X[j] - X[i]) for X in R))
    for _ in range(13):
        m, v = (lo + hi) / 2, [0]
        while v[-1] < k and len(v) <= n:
            a, b = v[-1] + 1, min(v[-1] + (k if cortes else k // 5), k)
            while a < b: q = (a + b + 1) // 2; a, b = (q, b) if erra(v[-1], q) <= m else (a, q - 1)
            v.append(a)
        if v[-1] == k: hi, c = m, v
        else: lo = m
    while len(c) <= n: i = int(np.argmax(np.diff(c))); c.insert(i + 1, (c[i] + c[i + 1]) // 2)
    return s[c]


LINHAS = [0, .045, .125, .24, .37, .51, .65, (-16,), (-8.9,), (8.9,), (16,), .985]      # (the rows of the near mesh: along the sheet; and by the height over the thong's middle, mm)


# ------------------------------------------------------------------ the bands of his shins ------------------------------------------------------------------
class Faixa:
    """A long band of undyed wool wound from inside the boot to under the knee (mm, the foot's frame): each turn lies over the edge of the one below, its own lower
    edge a true ledge. th: how far round (a whole turn is 2π, 0 in front, first toward the outer side); q: from the edge (0) to where the next turn covers it (1)."""
    LARG, PASSO, R = 65., 42., 45.
    def __init__(f, sobe, semente, bota=None, de=70., ate=436.):
        o = Onda(semente); f.meio = np.zeros(3) if bota is None else (bota.pe.P[:, -1].max(0) + bota.pe.P[:, -1].min(0)) / 2 * [1, 0, 1] - np.asarray(sobe, float) * [1, 0, 1] * (bota.pe.gola - 74.) + [0, 0, 1.2]; f.sobe, f.de, f.voltas = np.asarray(sobe, float), de, (ate - de) / f.PASSO; f.sobra, f.solta, f.inc = o.linha(4.1), o.linha(1.3), o.linha(9.); f.ruga, f.ruga2, f.fibra = o.folha(1.1, .5), o.folha(.42, .22), o.folha(.12, .06); f.n = semente % 7; f.gola = 128. if bota is None else float(bota.pe.P[:, -1, 1].mean())
    def perna(f, a, y):
        """The leg under the wool: a shin nearly straight in front, a calf behind it that begins above the hand's breadth that is seen."""
        k = (100, 130, 170, 210, 250, 300, 340, 380, 420, 460); la = np.interp(y, k, (33, 33.5, 35.5, 40, 45.5, 50.5, 51.5, 50, 47.5, 47)); fr = np.interp(y, k, (37, 37.5, 39.5, 42, 45, 48, 49, 49, 50, 50)); tr = np.interp(y, k, (41, 41.5, 46, 55, 64, 71, 71, 66, 60, 57)); c, n = np.cos(a), np.sin(a); z = np.where(c > 0, fr, tr); return 1 / np.sqrt((n / la) ** 2 + (c / z) ** 2) + 1.2 * np.maximum(c, 0) ** 6
    def aresta(f, th): return f.de + f.PASSO * th / TAU + 2.6 * f.sobra(th) * sst(0, 4, th)
    def em(f, th, q, fora=0.):
        """The wool's face: two layers thick over the lower edge, one above it; slack here and there."""
        a, b = f.aresta(th), f.aresta(th + TAU); y = a + (b - a) * q; r = f.perna(th, y) + 2.1 + 2.3 * (1 - sst(.22, .62, q)) + (.6 + 1.1 * np.maximum(f.solta(th), 0)) * np.exp(-np.maximum(q, 0) / .09) + fora - 10.5 * sst(f.gola + 13, f.gola - 10, y); e = f.sobe * (y - 74.)[..., None]; return np.stack([np.sin(th) * r + e[..., 0], y, np.cos(th) * r + e[..., 2]], -1) + f.meio * [1, 0, 1]
    def malha(f, leve=None, de=0., ate=None, nt=520, nq=34, vis=99.):
        """The carver's (leve None) or the light one (leve: columns a turn), from the turn `de` to the turn `ate`: a list, a turn each — cut behind, on the inner side; None for a light one that is all in the boot."""
        ate = f.voltas if ate is None else ate; corta = np.arange(math.floor(de) - 1, math.ceil(ate)) + .42; out = []
        for k in corta:
            t0, t1 = max(k, de), min(k + 1, ate)
            if t1 - t0 < .02: continue
            if leve:
                n = max(1, int(round((leve if k < vis else 5) * (t1 - t0)))); th = np.linspace(t0, t1, n + 1) * TAU; u = np.ones(n + 1); a, b = f.aresta(th), f.aresta(th + TAU); some, boca = f.gola - 13, f.gola + 5
                if b.max() < some: out.append(None); continue      # (wholly in the boot)
                q0 = np.clip((some - a) / (b - a), 0, .88); qs = [q0, q0 + .02, 1.06 * u]
                if a.min() < boca: qs.insert(2, np.clip((boca - a) / (b - a), q0 + .05, .97))      # (a chord from the ledge to the top passed outside of the leather)
                P = np.stack([f.em(th, q, 0. if i_ else -4.6) for i_, q in enumerate(qs)], 1); v = np.stack([4.8 * (i_ > 0) + f.PASSO * q * (i_ > 1) for i_, q in enumerate(qs)], 1); m = grade(P, uv=np.stack([np.broadcast_to((th * f.R)[:, None], v.shape), v], -1) * .001); m.filas = len(qs)
            else:
                n = int(nt * (t1 - t0)) + 1; th = np.linspace(t0, t1, n) * TAU; q = np.concatenate([[-.02, -.03, -.03, -.02, .0], np.linspace(.02, 1.10, nq)]); fo_ = np.concatenate([[-4.4, -2.6, -1.4, -.5, -.1], np.zeros(nq)]); T, Q = np.meshgrid(th, q, indexing='ij'); d = np.broadcast_to(fo_, T.shape).copy(); m0 = sst(.0, .08, Q); w = (Q * f.PASSO)
                x = f.ruga(T * 1.0 - Q * .9, Q * .7) ; d += m0 * (.95 * x + .5 * f.ruga2(T * 1.0 - Q * 1.6, Q)) + .22 * f.fibra(T, Q); vin = np.zeros_like(T)
                rk = np.random.default_rng(977 + 31 * f.n + int(k * 10))
                for i in range(4): t9 = (k + (i + rk.uniform(.1, .9)) / 4) * TAU; g = T - t9 - (Q - .5) * rk.uniform(.5, 1.5); a = np.exp(-((Q - rk.uniform(.25, .8)) / rk.uniform(.22, .5)) ** 2) * rk.uniform(.25, 1.) * m0; l = rk.uniform(.035, .07); d += 1.25 * a * (-sino(g, l) + .7 * sino(np.abs(g) - 2.2 * l, 1.4 * l)); vin += a * sino(g, l * .6)       # (pulled tight on a cone, the cloth creases aslant)
                P = f.em(T, Q, d); m = grade(P, A=dict(vinco=np.clip(vin, 0, 1).ravel(), ourela=np.exp(-np.maximum(w, 0) / 2.2).ravel(), s=(T / TAU).ravel(), t=np.clip(Q, 0, 1).ravel()))
            out.append(m)
        return out
    def cano(f, i, ate, n=8):
        """The shin from afar: one plain tube from the boot to under the hem, in the picture of the turn i (without it the boots stood by themselves)."""
        th = np.linspace(i - .58, i + .42, n + 1) * TAU; y = np.broadcast_to([[f.gola - 16., ate]], (n + 1, 2)); r = f.perna(th[:, None], y) + [-5., 5.]; e = f.sobe * (y - 74.)[..., None]; v = np.broadcast_to([[4.8 + .1 * f.PASSO, 4.8 + .95 * f.PASSO]], y.shape); return grade(np.stack([np.sin(th)[:, None] * r + e[..., 0], y, np.cos(th)[:, None] * r + e[..., 2]], -1) + f.meio * [1, 0, 1], uv=np.stack([np.broadcast_to((th * f.R)[:, None], y.shape), v], -1) * .001)


# ------------------------------------------------------------------ her shoe ------------------------------------------------------------------
class Sapato(Bota):
    """Her soft closed shoe (mm, a left one): goat turned outside in, one fine seam from the point over the instep to the opening, a lace round the ankle tied in a small bow; a sock of wool goes up from it into the dark of the hem."""
    ESP, VAO = 1.3, (10., 16.)
    def __init__(b, sobe, semente):
        b.pe = p = Pe(massa_dela, (.86, .94, .915), 98, sobe, sola=6., mola=5.); b.o = o = Onda(semente); b.remendo = False
        b.borda, b.abre, b.vinco_, b.lap, b.larga, b.torce = o.linha(.17, 1.), o.linha(.25, 1.), [(o.linha(20.), o.linha(15.)) for _ in range(4)], o.linha(.11), o.linha(31.), o.linha(23.); b.mole, b.mole2, b.preg, b.pregas_a = o.folha(.09, .22, 1.), o.folha(.035, .09, 1.), o.linha(.05, 1.), o.linha(.03, 1.); b.yc = lambda s: 78. + 4.5 * np.cos(TAU * np.asarray(s, float))
    def fundo(b, s, t, y): d = np.abs(y - b.yc(s)); return -1.7 * (1 - sst(2.6, 8, d)) + 1.0 * sino(d - 11, 5) * (.65 + .35 * b.abre(s)) + sst(.90, 1, t) * (.8 + .9 * b.abre(s + .3))
    def couro(b, s, t, P, N, fino=1.):
        p = b.pe; x, y, z = P[..., 0], P[..., 1], P[..., 2]; w = np.interp(t, np.linspace(0, 1, p.NT), p.volta); v = np.interp(t, np.linspace(0, 1, p.NT), p.v); d = np.zeros_like(x); dobra = np.zeros_like(x); de = lambda c: ((s - c + .5) % 1) - .5; cima = sst(.25, .72, N[..., 1])
        for (o1, o2), z0, f, l in zip(b.vinco_, (84, 95, 106), (.7, 1.25, .8), (1.7, 2.1, 1.9)): q = z - (z0 - .24 * x + 2.2 * o1(x + z0)); a = cima * (1 - sst(20, 38, np.abs(x + 2 + 4 * o2(z0)))) * np.clip(.72 + .45 * o2(x), .1, 1.1); d += f * a * (-sino(q, l) + .62 * sino(np.abs(q) - 2.4 * l, 1.5 * l)); dobra += a * sino(q, l * .55) * f / 1.6
        for k, (dy, f) in enumerate(((-24, .9), (-16, 1.3))): q = y - (b.yc(.5) + dy + 1.2 * b.lap(s * 1.2 + k) + 50 * de(.5) ** 2); a = np.clip(1 - np.abs(de(.5)) / .24, 0, 1) ** .7 * cima ** .3; d += f * a * (-sino(q, 1.7) + .8 * sino(q - 3.8, 2.2)); dobra += .7 * a * sino(q, 1.1)
        dt = y - b.yc(s); g = sst(3, 6, np.abs(dt)) * (1 - sst(9, 20, np.abs(dt))); f = s * 30 + .34 * b.preg(s); d += g * (.62 + .3 * b.pregas_a(s)) * (np.sin(np.pi * f) ** 2 - .5) * 1.1
        q = de(.5) * w + .8 * b.lap(t); a = sst(.05, .12, t) * (1 - sst(.93, .97, t)); d += a * (-.75 * sino(q, .55) + .55 * sino(np.abs(q) - 1.35, 1.0)); k = (v / 3.1) % 1 - .5; fio = a * sino(np.abs(q) - 1.9, .42) * (1 - sst(.24, .34, np.abs(k))); d += .42 * fio - .5 * a * sino(np.abs(q) - 1.9, .5) * sst(.34, .44, np.abs(k)); h = a * np.exp(-np.abs(q) / 9.) * (1 - sst(.55, .75, t)); d += .55 * h * (np.abs(np.sin(np.pi * v / 6.1 + b.preg(t))) ** .7 - .6)      # (the one seam, two rows of small stitches, the skin gathered a little on each side)
        k = (s * w / 4.6) % 1 - .5; a = np.clip(1 - v / 4.5, 0, 1); d += a * (-.6 * sino(k, .17) + .1); gr = .62 * b.mole(s, t); d += gr + .30 * b.mole2(s, t); return (gr + fino * (d - gr)) * (.1 + .9 * sst(2.4, 5, np.abs(dt))), dict(dobra=np.clip(dobra, 0, 1), corte=np.clip(sst(.988, .998, t), 0, 1), fio=fio)
    def sola(b, ns=1100, leve=None, dentro=-3.6):
        p = b.pe; o = b.o; H = p.sola + .3; f4 = 2.4
        if leve is not None: S = leve; Q = [b.planta(S, np.full(len(S), f)) for f in (f4 - .4, f4, dentro + .8)]; P = np.stack([q * [1, 0, 1] + np.array([0, 1., 0]) * (y + p.salto(q[:, 2:3])) for q, y in zip(Q, (0., H, H - .1))], 1); return grade(P, vira=True, uv=np.stack(np.broadcast_arrays(arco(Q[0])[:, None], np.array([0, H, H + 5.2])[None]), -1) * .001)
        s = np.arange(ns + 1) / ns; a, c, e = o.linha(.03, 1.), o.linha(.011, 1.), o.linha(.09, 1.); P = []; A = []
        for f, y, k in [(-5, H * .5, 0), (-3.5, .8, 0), (f4 - 1.3, .15, 1)] + [(f4 - .8 * abs(2 * u - 1) ** 4, .3 + (H - .5) * u, 1) for u in np.linspace(0, 1, 10)] + [(f4 - 1.2, H + .1, 1), (.6, H, 1), (-.4, H - .3, 0), (-2., H - .4, 0)]: q = b.planta(s, f + k * (.35 * a(s) + .15 * c(s) + .25 * e(s))); q[:, 1] = y + p.salto(q[:, 2]); P.append(q); A.append(np.full(ns + 1, float(k)))
        return grade(np.stack(P, 1), vira=True, A=dict(corte=np.stack(A, 1).ravel()))
    def tiras(b, S, n=700):
        """The lace: once round, tied in front in a small bow, two loops and two ends; all of it round cord."""
        out = []; t = np.linspace(0, 1, n); s = .487 - .974 * t; y = b.yc(s) + .5 * b.torce(t * 260); P, N = b.sup(s, b.pe.t_da_altura(s, y)); q = np.linspace(-.25, 1.25, 15) * np.pi; r = 1.45; L = arco(P); tor = .16 * np.cos((q[None] * 2 - L[:, None] * 2.4)); sec = np.stack([np.cos(np.pi - q)[None] * (r + tor), np.sin(q)[None] * (r + tor) + .5], -1); alta = tira(P, N, sec); k = passos(.487, .974, S, n); lv = tira(P[k], N[k], np.array([(-1.75, -.4), (0, 2.1), (1.75, -.4)])); lv.s, lv.nor = (.487 - .974 * k / (n - 1)) % 1, N[k]; out.append(('cordao', alta, lv))
        s0 = np.array([.5]); K, Nk = b.sup(s0, b.pe.t_da_altura(s0, b.yc(s0))); K, Nk = K[0], Nk[0]; up = nrm(np.array([0, 1., 0]) - Nk * Nk[1]); la = np.cross(up, Nk); E = np.stack([la, up, Nk]); c = K + Nk * 2.3; out.append(('no', no_cego(c, E, 3.6, 1.5), bola(c, E, np.array([4.6, 4.0, 3.2]), 6, 3)))
        for i, g in enumerate((1, -1)):
            u = np.linspace(0, 1, 60)[:, None]; w = 2 * np.pi * u; laco = c + la * g * (13.5 * np.sin(w / 2) ** 1.0 * (1 + .06 * i)) + up * (-7.5 * np.sin(w / 2) ** 2 + 4.0 * np.sin(w)) + Nk * (.4 + 3.0 * np.sin(w / 2)); out.append(('laco%d' % i, fo.varre(fo.redonda(9, 1.35), laco), em_metros(fo.varre(fo.redonda(3, 1.7), laco[::7][:9], tampas=False))))
            v = np.linspace(0, 1, 40); s9 = .5 + g * (-.012 - .035 * v); T0 = float(b.pe.t_da_altura(np.array([.5]), b.yc(np.array([.5])) - 2)[0]); Q, Nn = b.sup(s9, T0 - (.17 + .03 * i) * v); Q = Q + Nn * (1.4 + 1.6 * np.sin(np.pi * v))[:, None]; out.append(('ponta%d' % i, fo.varre(fo.redonda(9, 1.3), Q, escala=np.where(v > .93, 1.35, 1.)), em_metros(fo.varre(fo.redonda(3, 1.65), Q[[0, 10, 20, 30, 39]], tampas=False))))
        for _, a, _ in out[1:]: a.uv = None
        return out
    def meia(b, leve=None, ate=235.):
        """The sock: knitted on one needle, from inside the shoe up into the dark."""
        n, m = (14, 3) if leve else (300, 90); a = np.linspace(0, TAU, n + 1); y = np.linspace(82, ate, m + 1); A, Y = np.meshgrid(a, y, indexing='ij'); k = (80, 100, 140, 180, 240); la = np.interp(Y, k, (28, 28.5, 31, 36, 44)); fr = np.interp(Y, k, (31, 31.5, 33, 36, 42)); tr = np.interp(Y, k, (34, 35, 40, 49, 60)); r = 1 / np.sqrt((np.sin(A) / la) ** 2 + (np.cos(A) / np.where(np.cos(A) > 0, fr, tr)) ** 2); rel = 0 if leve else .45 * np.abs(np.sin(A * 38)) ** .7 + .9 * np.sin(Y / 7 + 1.5 * np.sin(A * 2)) * sst(125, 90, Y); r = r + rel - 5. * (1 - sst(98, 122, Y)); e = b.pe.sobe * (Y - 74 * .94)[..., None]
        return grade(np.stack([np.sin(A) * r + e[..., 0], Y, np.cos(A) * r + e[..., 2] - 4], -1), uv=np.stack([A * 33, Y], -1) * .001)


# ------------------------------------------------------------------ where the small things go: the clay is asked ------------------------------------------------------------------
CONTAS = dict(volta=392., raio=(2.35, 3.25))     # her beads: how long the string is (mm of the world), how thick they are


def pousa_fio(C, volta, rb, n=120, N=300, atrito=.30):
    """A thread of a true length let down round the neck until it rests (all in the clay's millimetres): each point sinks a little less each time and slides only where the slope is steeper than its friction; one tension runs through the whole thread (it is found by what the
    thread has stretched, and shared by solving the ring at once: pulled point by point, the thread grew by a sixth and hung a finger too low); then the skin pushes it out. → its points, the skin's way out at each, which of them touch, how much it still moves."""
    t = np.arange(n) / n * TAU; r = volta / TAU; P = np.stack([np.sin(t) * r, -116 - 14 * np.cos(t), np.cos(t) * r - 15], 1); lam = 2 - 2 * np.cos(TAU * np.arange(n // 2 + 1) / n); h = .6; E = np.eye(3) * h; G = np.zeros_like(P); toca = np.zeros(n, bool); I = mexe = 0.; elos = lambda P: np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    for k in range(N):
        s = .9 * (1 - k / N) ** 2 + .012; d = np.zeros_like(P); d[:, 1] = -s; g = np.where(toca, np.minimum((d * G).sum(1), 0), 0)[:, None]; dt = d - G * g; dt = dt * np.maximum(1 + atrito * g / np.maximum(np.linalg.norm(dt, axis=1, keepdims=True), 1e-9), 0); Q = P + np.where(toca[:, None], dt, d)
        for _ in range(3):
            er = elos(Q).sum() - volta; I = max(I + .012 * er, 0); T = max(I + .40 * er, 0); Q = np.fft.irfft(np.fft.rfft(Q, axis=0) / (1 + T / (volta / n) * lam)[:, None], n, axis=0)
            f = C.campo(np.concatenate([Q, *(Q + v for v in E)]))[0].reshape(4, n); G = nrm(((f[1:] - f[0]) / h).T); Q = Q + G * np.maximum(rb - f[0], 0)[:, None]; toca = f[0] < rb + .10
        if k % 4 == 0 and k < N - 40: a = np.r_[0, np.cumsum(elos(Q))]; q = np.concatenate([Q, Q[:1]]); u = np.arange(n) / n * a[-1]; Q = np.stack([np.interp(u, a, q[:, i]) for i in range(3)], 1)      # (the points stay evenly apart)
        mexe = np.abs(Q - P).max(); P = Q
    return P, G, toca, mexe


def lugares(pasta=None):
    """The ring's way round his finger, the holes of her lobes, the knot and the pin through it, her string of beads lying on her neck: metres, each person's own frame. Kept in PASTA/lugares.json."""
    arq = os.path.join(pasta, 'lugares.json') if pasta else None
    if arq and os.path.exists(arq): return json.load(open(arq))
    import mao, cabeca as cb; J = {}
    # the ring: on the ring finger of the hand he gives, past the web, where the bone is slimmest
    B = mao.braco_dado(mao.pessoa('um')); B.liga(); o, R, L = B.osso(13); o = o + B.ori; a = np.linspace(0, TAU, 72, endpoint=False); r = np.arange(3, 17, .05); d = np.cos(a)[:, None] * R[0] + np.sin(a)[:, None] * R[2]; V = []
    for y in (.585, .62, .655): v = B.campo(((o + R[1] * y * L) + d[:, None] * r[None, :, None]).reshape(-1, 3))[0].reshape(72, -1); V.append(np.where((v > 0).any(1), r[np.argmax(v > 0, 1)], np.nan))
    V = np.array(V); V[V > 11.8] = np.nan; q = np.nanmax(V, 0); ok = np.isfinite(q); q = np.interp(np.arange(72), np.where(ok)[0], q[ok], period=72); f = np.fft.rfft(q); f[4:] = 0; q = np.fft.irfft(f, 72); J['anel'] = dict(centro=((o + R[1] * .62 * L) / 1000).tolist(), dedo=R[1].tolist(), lado=R[0].tolist(), costas=R[2].tolist(), raio=(q / 1000).round(6).tolist())
    # her head: the lobes, the knot, the neck
    C = cb.Cabeca(cb.pessoa('dois')); e = C.e; mundo = lambda p: (np.asarray(p, float) * e / 1000 + [0, 1.7, 0]); J['e'] = e; J['brinco'] = {}
    for k, s in (('e', 1), ('d', -1)):
        x = np.arange(84, 60, -.2); z = np.arange(-20, 2, 1.); y = np.arange(-46, -34, .5); Y, Z, X = np.meshgrid(y, z, x, indexing='ij'); v = C.campo(np.stack([s * X, Y, Z], -1).reshape(-1, 3))[0].reshape(X.shape); X1 = np.where((v < 0).any(2), x[np.argmax(v < 0, 2)], 0)      # (the outermost skin at each height and depth)
        lob = X1 > 64.5; ys = y[lob.any(1)]; baixo = ys.min(); i = np.argmin(np.abs(y - (baixo + 6.2))); zs = z[lob[i]]; zc = zs.mean(); xf = float(np.interp(zc, z, X1[i])); p, n = C.pousa(np.array([[s * xf, y[i], zc]])); J['brinco'][k] = dict(furo=mundo(p[0]).tolist(), fora=n[0].tolist(), baixo=float(mundo([0, baixo, 0])[1]))
    with cb.SemOrelha(C): q, n = C.pousa(np.array([[1.5, -33., -125.]]), 9)
    ez = nrm(np.array([.04, -.34, -1.])); ex = nrm(np.cross([0, 1., 0], ez)); ey = np.cross(ez, ex); c = q[0] + ez * 6; an = math.radians(27.); ax = nrm(ex * math.cos(an) - ey * math.sin(an)); ax = ax if ax[1] < 0 else -ax; ax = ax if ax[0] < 0 else ax * [-1, 1, 1]; m = c + ez * 2.5
    J['coque'] = dict(centro=mundo(c).tolist(), para_fora=ez.tolist(), raio=32 * e / 1000, meia_altura=11 * e / 1000); J['alfinete'] = dict(meio=mundo(m).tolist(), eixo=ax.tolist())      # (its head up and to her left, its point down and to her right)
    # the beads: a string let down on the neck, that lies where it comes to rest
    P, G, toca, mexe = pousa_fio(C, CONTAS['volta'] / e, 2.7 / e); P = mundo(P)
    J['contas'] = dict(volta=P.tolist(), normal=G.tolist()); print('contas: frente %.3f, costas %.3f, fio %.1f mm, toca em %d de %d pontos, mexe %.3f mm' % (P[np.argmax(P[:, 2])][1], P[np.argmin(P[:, 2])][1], 1000 * np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum(), toca.sum(), len(P), mexe * e))
    if arq: json.dump(J, open(arq + '.t', 'w')); os.replace(arq + '.t', arq)
    return J


# ------------------------------------------------------------------ the small things (metres, the person's frame) ------------------------------------------------------------------
def anel(J):
    """An iron signet worn thin: a hoop that broadens slowly to its shoulders and to an oval face, filed flat once and rounded by forty years of the other fingers, with a small red stone that nearly fills it (in a broad face the stone looked back like an eye), its cutting worn until nothing is read. → (high, near, from the street)."""
    q = np.asarray(J['raio'], float); f = CubicSpline(np.linspace(0, TAU, 73), np.append(q, q[0]), bc_type='periodic'); m = q.mean(); c, y, x, z = (np.asarray(J[k], float) for k in ('centro', 'dedo', 'lado', 'costas')); o = Onda(23); on = o.linha(.7, TAU)
    def faz(a, u, alta=False):
        """a: round the finger; u: across the band, -1 to 1 (beyond it, the wall that goes down to the skin)."""
        g = np.abs((a - np.pi / 2 + np.pi) % TAU - np.pi); omb = 1 - sst(.35, 1.75, g); face = 1 - sst(.36, 1.0, g); aro = .00125 + .0019 * omb ** 1.4; ov = .0045 * np.sqrt(np.clip(1 - (g / .66) ** 2, 0, 1)); w = (aro ** 6 + ov ** 6) ** (1 / 6); esp = .00088 + .00045 * omb + .00165 * face; r0 = (.55 * m + .45 * f(a)) + .00012
        if alta: esp = esp * (1 + .10 * on(a) * (1 - face)); w = w * (1 + .05 * on(a + 2) * (1 - .7 * face))
        v = np.abs(np.asarray(u, float)); h = np.where(v > 1, -.08, .30 + .70 * np.clip(1 - np.minimum(v, 1) ** 3.2, 0, 1) ** .55); p = np.clip(u, -1, 1)[None] * w[:, None]; r = r0[:, None] + h[None] * esp[:, None]
        plano = (m + .0021) / np.maximum(np.sin(a), .5)[:, None]; k = .00022; t = np.clip(.5 + .5 * (plano - r) / k, 0, 1); liso = plano * (1 - t) + r * t - k * t * (1 - t); r = np.where(np.sin(a)[:, None] > .6, liso, r)      # (the file's plane cuts the round of the face, and wear has softened its edge)
        return p, c + (np.cos(a)[:, None] * r)[..., None] * x + (np.sin(a)[:, None] * r)[..., None] * z + p[..., None] * y
    e = 1 - np.linspace(0, 1, 26)[1:] ** 1.8; u = np.concatenate([[-1.01, -1], -e[::-1][::-1][:-1], np.linspace(-.02, .02, 3)[1:2], e[::-1][1:], [1, 1.01]]); u = np.unique(np.concatenate([u, np.linspace(-.72, .72, 75)])); volta = np.concatenate([np.linspace(0, np.pi / 2 - .62, 90)[:-1], np.linspace(np.pi / 2 - .62, np.pi / 2 + .62, 281), np.linspace(np.pi / 2 + .62, TAU, 270)[1:]])
    p, P = faz(volta, u, True); g = ((volta - np.pi / 2 + np.pi) % TAU - np.pi)[:, None] * (m + .0021); d = np.hypot(g / .0036, p / .0028); ped = (d < 1) & (np.sin(volta)[:, None] > .6); fora = nrm(P - (c + p[..., None] * y)); k = -.00020 * sino(d - 1.0, .06) * (np.sin(volta)[:, None] > .6); k = k + ped * (.00026 * np.sqrt(np.clip(1 - d ** 2 * .9, 0, 1)) * 1.5); X, Y = g / .0036, p / .0028
    gr = sum(q * np.exp(-((X - x0) / rx) ** 2 - ((Y - y0) / ry) ** 2) for x0, y0, rx, ry, q in ((-.05, -.12, .30, .42, 1.), (.10, .44, .17, .17, .8), (.34, -.30, .20, .13, .6)))      # (what was once somebody: a body, a head, something at the feet)
    k -= ped * .00013 * gr; P = P + fora * k[..., None]; m_a = vira_fora(grade(P, A=dict(pedra=((1 - sst(.985, 1.015, d)) * (np.sin(volta)[:, None] > .6)).ravel())), c)
    def rede(a, u, v): return vira_fora(grade(faz(a, np.asarray(u, float))[1], uv=np.stack(np.broadcast_arrays(((a - a[0]) * m)[:, None], np.asarray(v, float)[None] * .001), -1)), c)
    a = np.concatenate([np.linspace(-np.pi / 2, np.pi / 2 - .95, 13)[:-1], np.linspace(np.pi / 2 - .95, np.pi / 2 + .95, 25), np.linspace(np.pi / 2 + .95, 1.5 * np.pi, 13)[1:]])
    return m_a, rede(a, [-1.01, -1, -.93, -.78, -.52, .52, .78, .93, 1, 1.01], [0, .7, 1.4, 2.3, 3.5, 8.5, 9.7, 10.6, 11.3, 12]), rede(np.linspace(-np.pi / 2, 1.5 * np.pi, 12), [-1.01, 0, 1.01], [0, 6, 12])


def vira_fora(m, c):
    """The faces turned away from the point c."""
    t = m.tri(); V = m.V[t]; n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])
    if (n * (V.mean(1) - c)).sum() < 0: m.F = m.F[:, ::-1]
    return m


def eixo(a, b): """The frame (rows) of something that stands along a → b: its side, its way, its front."""; y = nrm(np.asarray(b, float) - a); x = nrm(np.cross(y, [0, 0, 1.] if abs(y[2]) < .9 else [1., 0, 0])); return np.stack([x, y, np.cross(x, y)])


def torneado(prof, n, a, R, arqueia=0., relevo=None, leve=False):
    """A turned thing [(r, y)…] (metres) stood at a along the rows of R, a little bowed."""
    m = fo.torno_leve(prof, n) if leve else fo.torno(prof, n, relevo); y = m.V[:, 1]; L = max(q[1] for q in prof); m.V = m.V + np.outer(arqueia * np.sin(np.pi * np.clip(y / L, 0, 1)), [0, 0, 1.]); m.V = np.asarray(a, float) + m.V @ R
    if m.N is not None: m.N = nrm(m.N @ R)
    return m


PINO, FORA = .088, .007     # the hairpin's length, without its head; how much of its point is seen past the knot (as long as a hand, both its ends stood out: from the side, a stick behind her ear)
def alfinete(J):
    """A pin of bone: a shaft swelling a little below its middle, the point polished by the hair, three turned rings, a small pomegranate with its crown. → (high, near, from the street)."""
    m, ax = np.asarray(J['meio'], float), np.asarray(J['eixo'], float); a = m + ax * (.032 + FORA); R = eixo(a, m); D = .122 - PINO; curto = lambda q: [(x, y * (.1125 - D) / .1125 if y <= .1125 else y - D) for x, y in q]; r = [(.00045, 0), (.00085, .002), (.00135, .010), (.00185, .030), (.00205, .050), (.0019, .080), (.00165, .104), (.0016, .1125)]; anel_ = [(.0024, .1135), (.0026, .1143), (.0024, .1151), (.0018, .1156), (.0027, .1166), (.0030, .1176), (.0027, .1186), (.0019, .1192), (.0021, .1200)]
    b = [(.0046 * math.sin(t) ** .92, .1245 - .0047 * math.cos(t)) for t in np.linspace(.32, 2.62, 26)]; coroa = [(.0021, .1287), (.0017, .1296), (.0022, .1306), (.0030, .1319), (.0026, .1319), (.0012, .1304), (.00002, .1302)]; r, anel_, b, coroa = map(curto, (r, anel_, b, coroa)); d = fo.reparte(np.array(r), 160); prof = np.concatenate([d, fo.suave(np.array(anel_), 60), np.array(b), fo.suave(np.array(coroa), 40)]); o = Onda(31); og = o.folha(.0016, .009); oc = o.folha(.9, .0035, TAU)
    def rel(u, v, an, y): d = .00005 * og(u, v) + .00010 * oc(an, y); y = y + D; g = sst(.1200, .1215, y) * sst(.1290, .1280, y); d = d + g * .00030 * (np.abs(np.cos(3 * an)) ** .5 - .8); c = sst(.1298, .1306, y); d = d - c * .0011 * (np.abs(np.sin(3 * an)) ** 1.6) * (y > .1299); return d, dict(corte=np.zeros_like(d))
    alta = torneado(prof, 120, a, R, .0011, rel); sh = [(.0006, 0), (.00190, .034), (.00200, .060), (.0016, .1130)]; ca = [(.0016, .1130), (.0031, .1175), (.0020, .1203), (.0044, .1226), (.0047, .1250), (.0021, .1288), (.0030, .1316), (.00002, .1308)]; sh, ca = curto(sh), curto(ca)
    return alta, [torneado(sh, 6, a, R, .0011, leve=True), torneado(ca, 9, a, R, .0011, leve=True)], [torneado(sh[::3], 3, a, R, .0011, leve=True), torneado([ca[0], ca[3], ca[5], ca[7]], 6, a, R, .0011, leve=True)]


GOTA = dict(alto=.0128, raio=.0038, bico=.0008)      # (the drop, metres: its length, its ball, the small ball of its neck: the shader makes it of these three, without a net)
def brinco(J, lado):
    """An earring: a hook of bronze wire through the lobe, its little cap, the drop of green glass (the shader's: here only a skin for the clay). → [(name, high or None, light, the light one of the street)], the hole it swings from, the drop's middle."""
    s = 1 if lado == 'e' else -1; f = np.asarray(J[lado]['furo'], float); b = J[lado]['baixo']; x = np.array([s, 0, 0.]); y = np.array([0, 1., 0]); z = np.array([0, 0, 1.]); h = f[1] - b; gan = np.array([f - x * .0048 - y * .0004 - z * .0003, f - x * .0012, f + x * .0010, f + x * .0027 - y * .0013, f + x * .0031 - y * (h * .62), f + x * .0018 - y * (h + .0008), f + x * .0004 - y * (h + .0021)]); C = fo.suave(gan, 70); p = f + x * .0004 - y * (h + .0024)
    fio = fo.varre(fo.redonda(10, .00042), C); fio.uv = None; vol = fo.varre(fo.redonda(8, .00036), p + np.stack([np.sin(np.linspace(0, TAU, 40, endpoint=False)) * .0013, np.cos(np.linspace(0, TAU, 40, endpoint=False)) * .0013 - .0002, 0 * np.linspace(0, 1, 40)], 1), fecha=True); vol.uv = None; t = p - y * .0016; R = np.stack([x, -y, np.cross(x, -y)])
    cap = [(.00002, 0), (.0009, .0001), (.0011, .0006), (.0007, .0010), (.0010, .0015), (.0020, .0026), (.0023, .0034), (.0021, .0037)]; ca = torneado(np.array(cap), 40, t, R, 0, lambda u, v, an, y: .00012 * np.cos(an * 8) * sst(.0014, .0026, y)); G = GOTA; H = G['alto'] - G['raio'] - G['bico']; b_ = math.asin((G['raio'] - G['bico']) / H); u = np.concatenate([np.linspace(0, np.pi / 2 - b_, 5), np.linspace(np.pi / 2 - b_, np.pi, 12)]); k = np.arange(17) >= 5
    gota = torneado(np.stack([np.maximum(np.sin(u) * np.where(k, G['raio'], G['bico']), .00002), .0026 + np.where(k, G['alto'] - G['raio'], G['bico']) - np.cos(u) * np.where(k, G['raio'], G['bico'])], 1), 16, t, R, leve=True); lf = fo.varre(fo.redonda(3, .00052), np.concatenate([fo.reparte(C, 14), [p - y * .0021]]), tampas=False); lv, l1 = (torneado(q, k, t, R, leve=True) for q, k in (([(.0012, .0002), (.0010, .0013), (.0024, .0036)], 6), ([(.0010, -.0016), (.0024, .0036)], 4)))
    return [('gancho', junta(fio, vol), lf, None), ('capa', ca, lv, l1), ('gota', None, gota, None)], f, t - y * (.0026 + G['alto'] / 2)


def contas(J, semente=4):
    """Her string: for each bead its middle, the way of the thread, half its length and its breadth (metres), its colour's number (0 blue, 1 white, 2 a paler blue), and a number of its own. It begins and ends at the nape, where the thread is knotted. The string was let fall as a thread with a mean bead on it: here each one stands on the skin by its own thickness (and a hair more: the skin's net lies as much over the clay)."""
    P = np.asarray(J['volta'], float); i0 = -int(np.argmin(P[:, 2])); P = np.roll(P, i0, 0); N = np.roll(np.asarray(J['normal'], float), i0, 0); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([P, P[:1]]), axis=0), axis=1))]); f, fn = (CubicSpline(L, np.concatenate([q, q[:1]]), bc_type='periodic') for q in (P, N)); r = np.random.default_rng(semente); B = []; s = .0012; ordem = [0, 0, 1, 0, 2, 0, 1, 0, 0, 0, 1, 2, 0, 1, 0]
    while True:
        k = ordem[(len(B) + int(r.integers(0, 2))) % len(ordem)]; b = r.uniform(*CONTAS['raio']) / 1000 * (1.04 if k == 1 else 1.); h = b * r.uniform(.70, .96); v = r.uniform(.00005, .0004)
        if s + 2 * h + v > L[-1] - .0012: break
        B.append((s + h, h, b, k, r.random())); s += 2 * h + v
    sobra = (L[-1] - .0012 - s) / len(B); return np.array([[*(f(c + sobra * i) + nrm(fn(c + sobra * i)) * (b - .0027 + .00045)), *nrm(f(c + sobra * i + .0004) - f(c + sobra * i - .0004)), h, b, k, q] for i, (c, h, b, k, q) in enumerate(B)])


def rala(m, nu, us, vs):
    """A strip with only some of its columns and rows (the level from afar: the same places of the same picture; (a, b): the row between those two)."""
    pega = lambda a: a[:, vs] if not isinstance(vs, list) else np.stack([a[:, v].mean(1) if isinstance(v, tuple) else a[:, v] for v in vs], 1); return grade(pega(m.V.reshape(nu, -1, 3)[us]), vira=m.F[0, 0] != 0, uv=pega(m.uv.reshape(nu, -1, 2)[us]))


def fatias(m, nu, k):
    """A light strip (a grid of nu columns) cut in k islands along it."""
    nv = len(m.V) // nu; V, U = m.V.reshape(nu, nv, 3), m.uv.reshape(nu, nv, 2); c = np.round(np.linspace(0, nu - 1, k + 1)).astype(int); F = m.F.reshape(nu - 1, nv - 1, 4) if m.F.shape[1] == 4 else None; out = []
    for a, b in zip(c[:-1], c[1:]): ref = np.arange((b - a + 1) * nv).reshape(b - a + 1, nv); f = np.where(F[a:b] >= 0, F[a:b] - a * nv, 0).reshape(-1, 4); out.append(Malha(V[a:b + 1].reshape(-1, 3), f, uv=U[a:b + 1].reshape(-1, 2) + [0, 0]))
    return out


# ------------------------------------------------------------------ the shod legs of each one, on their ground ------------------------------------------------------------------
SEMENTE = dict(pai=dict(d=7, e=12), filha=dict(d=5, e=9)); BAINHA = dict(pai=.235, filha=.055)     # (and how high over the ground the hem of the tunic is, when the clothes' hand has not said it)


def pes(quem, pasta=None):
    """Both feet of one of them: {'d' | 'e': (the shoe, its bands or None, the frame that takes the foot's mm to the person's metres)}."""
    P = postura(quem, pasta); o = {}
    for k in 'de':
        sobe = canela_no_pe(P, k)
        if quem == 'pai': b = Bota(sobe, SEMENTE[quem][k], remendo=k == 'd'); f = Faixa(sobe, SEMENTE[quem][k] + 4, b)
        else: b = Sapato(sobe, SEMENTE[quem][k]); f = None
        o[k] = (b, f, quadro_do_pe(P, k))
    return o, P


def alto_do_peito(b, poe):
    """How far behind its point, and how high there, the shoe stands: [metres behind, the place]. A hem that hangs before it shows of the shoe what is lower than the line from the eye to the hem."""
    s, t = np.meshgrid(np.arange(80) / 80, np.linspace(0, .985, 60), indexing='ij'); p = b.sup(s, t)[0].reshape(-1, 3); z = p[:, 2].max(); out = []
    for d in (8., 20., 35., 50., 65., 80., 100.): q = p[np.abs(p[:, 2] - (z - d)) < 4]; q = q[q[:, 1].argmax()]; out.append([d / 1000, poe(q)])
    return out


def bainha(quem, J, pasta):
    """Against the true tunic, when the clothes' hand has laid its clay on the table: how high its hem hangs, and how much of each shoe is seen under it by one who stands before them (3.4 m, eyes at 1.70)."""
    a = [q for q in (os.path.join(pasta, '..', 'roupa', p, 'medidas-%s.json' % quem) for p in ('', 'barro')) if os.path.exists(q)]
    if not a: return None
    m = json.load(open(a[0])); h = np.concatenate([np.array(m['barra_frente']), np.array(m['barra_costas'])]); f = np.array(m['barra_frente']); r = dict(alto=[round(float(h[:, 1].min()), 3), round(float(h[:, 1].max()), 3)])
    for k in 'de':
        v = 0.; sobe = 0.
        for d, p in J[k]['peito']:
            c = f[np.abs(f[:, 0] - p[0]) < .045]; q = c[c[:, 2].argmax()] if len(c) else f[f[:, 2].argmax()]; linha = q[1] - (1.70 - q[1]) / 3.4 * (q[2] - p[2])      # (where the look that grazes the hem passes over that place)
            if p[1] <= linha: v = d
            if d <= .065: sobe = max(sobe, p[1] - linha)
        r[k] = dict(ve_se=round(v, 3), falta_subir=round(float(sobe), 3))      # (metres of the shoe seen from its point; how much the hem would have to rise before it to show six centimetres)
    return r


def medidas(quem, O, P):
    """What the hand of the clothes and that of the light may want to know: where the soles touch, how high the leather comes, how thick the bound shin is at each height."""
    J = dict(chao=P['chao'])
    for k, (b, f, M) in O.items():
        poe = lambda q: (np.asarray(q, float) @ M[:3, :3].T + M[:3, 3]).round(4).tolist(); s = np.arange(40) / 40; sola = b.planta(s, np.full(40, 4.4 if f else 2.4)); sola[:, 1] = 0; gola = b.sup(s, np.ones(40))[0]; J[k] = dict(tornozelo=P[k]['tornozelo'], rumo=P[k]['rumo'], sola=poe(sola), gola=poe(gola), peito=alto_do_peito(b, poe)); y = np.arange(120, 440, 20.) if f else np.arange(100, 240, 20.); an = np.arange(24) / 24 * TAU; J[k]['perna'] = []
        for h in y:
            if f: th = an + TAU * np.floor((h - f.de) / f.PASSO); q = np.clip((h - f.aresta(th)) / f.PASSO, 0, 1); c = f.em(th, q)
            else: r = np.interp(h, (80, 100, 140, 180, 240), (31, 32, 35, 40, 49)); c = np.stack([np.sin(an) * r, 0 * an + h, np.cos(an) * r], 1) + b.pe.sobe * [1, 0, 1] * (h - 70)
            m = c.mean(0); J[k]['perna'].append(dict(meio=poe(m), raio=round(float(np.linalg.norm((c - m)[:, [0, 2]], axis=1).max()) / 1000, 4)))
    return J


# ------------------------------------------------------------------ everything of one of them, piece by piece ------------------------------------------------------------------
MASC = ('m1', 'm2', 'm3', 's', 't')      # (what the carver tells the painter: leather — its folds, its cut edges, its thread (and −1 the lining), where on the sheet; wool — its creases, its selvedge, the turn, how far from the edge; iron — the stone; a sole — a nail, the cut, the thread)
TROCA = dict(dobra='m1', corte='m2', fio='m3', vinco='m1', ourela='m2', pedra='m1', prego='m1', s='s', t='t')
def marcas(m):
    """The high model's own marks under the names the oven carries."""
    A = {}
    for k, v in m.A.items():
        if k == 'forro': continue
        q = TROCA.get(k); A[q] = np.maximum(A[q], v) if q in A else v
    if 'forro' in m.A: A['m3'] = np.where(m.A['forro'] > .5, -1., A.get('m3', 0.))
    m.A = {k: np.asarray(v, F32) for k, v in A.items()}; return m


def perto(alta, leve, folga=.007):
    """The part of a high model that stands about a light one (a long thing cut in islands is not carried whole into each)."""
    a, b = leve.V.min(0) - folga, leve.V.max(0) + folga; d = ((alta.V > a) & (alta.V < b)).all(1); F = alta.F[d[alta.F].any(1)]; return fo.enxuga(Malha(alta.V, F, alta.A))


_W7 = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)], float) / 6
def veste(l, a, ate=.005, solto=.05, liso=.22):
    """A light net drawn onto its high: each corner goes along its own way out by what brings the flat faces nearest to what was carved (least squares; a corner alone is held back a little, and never far from its neighbours: a spike on the instep was one that ran up a fold)."""
    from scipy import sparse as sp; from scipy.sparse.linalg import lsqr; from scipy.spatial import cKDTree; l = l if l.N is not None else fo.fecha_normais(l, 60); ok = a.A['m3'] > -.5 if 'm3' in a.A else np.ones(len(a.V), bool); T = l.tri(); k, t = np.meshgrid(np.arange(len(_W7)), np.arange(len(T)), indexing='ij'); k, t = k.ravel(), t.ravel(); w = _W7[k]; _, u = np.unique(np.round(l.V, 6), axis=0, return_inverse=True); u = u.ravel(); m = u.max() + 1; Nm = np.zeros((m, 3)); np.add.at(Nm, u, l.N); Nm = nrm(Nm)[u]; p = (w[..., None] * l.V[T[t]]).sum(1); fora = (l.A['forro'][T].max(1) < .5)[t] if 'forro' in l.A else True; n = nrm((w[..., None] * Nm[T[t]]).sum(1)); v = a.V[ok]; _, i = cKDTree(v).query(p, 16); e = v[i] - p[:, None]; al = (e * n[:, None]).sum(2); la = np.linalg.norm(e - al[..., None] * n[:, None], axis=2); j = la.argmin(1); r = np.arange(len(j)); al = np.where(la[r, j] < .0018, al[r, j], np.inf); b = np.isfinite(al) & (np.abs(al) < .010) & fora
    q = np.arange(b.sum()); M = sp.csr_matrix((w[b].ravel(), (np.repeat(q, 3), u[T[t[b]]].ravel())), (len(q), m)); E = np.unique(np.sort(np.concatenate([u[T[:, [0, 1]]], u[T[:, [1, 2]]], u[T[:, [2, 0]]]]), 1), axis=0); n_ = len(E); L = sp.csr_matrix((np.tile([1., -1.], n_), (np.repeat(np.arange(n_), 2), E.ravel())), (n_, m)); d = lsqr(sp.vstack([M, sp.identity(m) * solto * math.sqrt(len(q) / m), L * liso * math.sqrt(len(q) / n_)]), np.concatenate([al[b], np.zeros(m + n_)]))[0]; r = l.copia(); r.V = l.V + Nm * np.clip(d, -ate, ate)[u][:, None]; r.N = None; r.A = {}; return r


class Coisa:
    """One island or a few of the picture: its high, its light one at each level, whose matter it is, in which mesh of the pack it goes. mm: the way of its thread (the wool's: along, across, in mm: from its own flat plan)."""
    def __init__(c, nome, id, alta, niveis, malha='pes', peso=1., gaiola=.004, angulo=60, sombra=True, fio=False, justa=None):
        if justa is not None: a = marcas(justa); niveis = [fo.fecha_normais(veste(m, a), angulo) for m in niveis]
        c.nome, c.id, c.niveis, c.malha, c.fio = nome, id, niveis, malha, fio; c.peca = Peca(nome, marcas(alta), niveis[0].copia() if niveis[0].N is not None else Malha(niveis[0].V, niveis[0].tri(), uv=niveis[0].uv), peso=peso, gaiola=gaiola, id=id, angulo=angulo, sombra=sombra)


def sino_da_saia(quem, P):
    """The tunic as the light feels it, where nothing else is known of it: the middle of its hem, how far out it hangs (x, z), how high over the ground."""
    c = (np.array(P['d']['tornozelo'], float) + P['e']['tornozelo']) / 2; r = (.215, .185) if quem == 'pai' else (.235, .205); return dict(c=[float(c[0] * .7), float(c[2] * .5)], r=list(r), y=float(P['chao'] + BAINHA[quem]))


SAIA = ''      # (the true tunic, when the clothes' hand has one: an .npz of v and f, metres, her own frame; {quem} in its name)


def tunica(quem):
    """The true tunic below the waist, or None."""
    a = SAIA.format(quem=quem)
    if not a: return None
    z = np.load(a); v, f = z['v'].astype(float), z['f'].astype(int); return fo.enxuga(Malha(v, f[(v[f][:, :, 1] < 1.).all(1)]))


def saia(quem, P):
    """That bell as a net, from the hem up. Only its shade is asked for."""
    h = sino_da_saia(quem, P); a = np.linspace(0, TAU, 33); y = np.array([0, .12, .55 - BAINHA[quem], .95 - BAINHA[quem]]) + h['y']; r = np.array([1., .98, .86, .68]); return grade(np.stack([h['c'][0] + np.sin(a)[:, None] * h['r'][0] * r, np.broadcast_to(y, (33, 4)), h['c'][1] + np.cos(a)[:, None] * h['r'][1] * r], -1), uv=np.stack(np.broadcast_arrays(a[:, None] * .02, (y * .1)[None]), -1))


def terreno(quem, O, P):
    """The ground close round the soles (it takes the light from under the welt), as an occluder only."""
    out = []
    for b, f, M in O.values(): s = np.linspace(0, 1, 33); q = [b.planta(s, np.full(33, float(d))) for d in (-14., 26.)]; out.append(grade(np.stack([v * [1, 0, 1] - [0, .15, 0] for v in q], 1), vira=True, uv=np.stack(np.broadcast_arrays(s[:, None] * .02, np.array([0, .004])[None]), -1)).move(M))
    return junta(out)


def coisas(quem, pasta, J, ns=1.):
    """All the pieces of one of them (the person's frame, metres). ns: how fine the carver works."""
    O, P = pes(quem, pasta); C = []; dele = quem == 'pai'; n = lambda v: max(24, int(v * ns))
    for k, (b, f, M) in O.items():
        mv = lambda m: m.move(M); tr = lambda m: Malha(m.V, m.tri(), uv=m.uv, N=m.N); id = COURO if dele else CABRA; nc = 30 if dele else 40
        L0 = LINHAS if dele else [0, .06, .16, .28, .42, .55, .66, (-9.,), (-3.2,), (3.2,), .985]; L1 = [0, .13, .34, .58, (-8.9,), (8.9,), .985] if dele else [0, .16, .42, .66, (0.,), .985]
        S0 = SC = b.colunas(nc); Ss = b.colunas(36); S1, S2 = b.colunas(12, de=S0), b.colunas(8, Ss[::9]); Sr = S1; cab = b.cabedal(n(1000), n(380)) ; C.append(Coisa('cabedal-' + k, id, mv(cab), [mv(b.cabedal(leve=(S0, L0))), mv(b.cabedal(leve=(S1, L1))), mv(b.cabedal(leve=(S2, [0, .18, .60, .985])))], gaiola=.008, justa=mv(b.cabedal(n(560), n(250), fino=.22))))
        S1 = b.colunas(16, Ss[::9]); so = mv(b.sola(n(1300))); l0, l1, l2 = (fatias(b.sola(leve=q, dentro=d), len(q), 4) for q, d in ((Ss, -3.6), (S1, -8.), (S2, -4.6))); l2 = [rala(m, len(m.V) // 3, slice(None), [0, 2]) for m in l2]      # (from afar the sole reaches further under the upper: between two chords no crack is seen; at the square its edge and its top are one slope)
        for i in range(4): C.append(Coisa('sola-%s%d' % (k, i), SOLA if dele else SOLINHA, perto(so, mv(l0[i])), [mv(q[i]) for q in (l0, l1, l2)], peso=.85 if dele else .7, gaiola=.0042, angulo=40))
        for nome, al, lv in b.tiras(SC):
            al = mv(al)
            if nome in ('correia', 'cordao'):
                nl, q = len(lv.s), 4 if dele else 2; m0 = fatias(lv, nl, q); c = np.round(np.linspace(0, nl - 1, q + 1)).astype(int); us = np.unique(np.concatenate([c, np.nonzero(np.abs((lv.s[:, None] - Sr + .5) % 1 - .5).min(1) < .003)[0]])); m1 = []
                for m, a, b_ in zip(m0, c[:-1], c[1:]): u = us[(us >= a) & (us <= b_)]; m = rala(m, len(m.V) // (4 if dele else 3), u - a, [0, (1, 2), 3] if dele else [0, 1, 2]); m.V = m.V + np.repeat(lv.nor[u], 3, 0) * 1.4; m1.append(m)      # (from afar too the thong bends where the leather bends, and stands a little prouder: the leather's few rows pass over its hollow)
                for i in range(q): C.append(Coisa('%s-%s%d' % (nome, k, i), CORREIA if dele else CORDAO, perto(al, mv(m0[i])), [mv(m0[i]), mv(m1[i])], peso=1.1, gaiola=.0028, angulo=70))
            elif isinstance(lv, list):
                for i, l in enumerate(lv): C.append(Coisa('%s-%s%d' % (nome, k, i), CORREIA, al.copia(), [mv(l)], peso=1.1, gaiola=.0035, angulo=75))
            else:
                C.append(Coisa('%s-%s' % (nome, k), CORREIA if dele else CORDAO, al, [mv(lv)] + ([mv(lv.longe if nome == 'no' else rala(lv, len(lv.V) // 5, slice(None, None, 2), [0, 1, 2, 4]))] if dele else []), peso=1.1, gaiola=.0030, angulo=80))
        if f:
            vis = (BAINHA[quem] * 1000 + 30 - f.de) / f.PASSO; al = [mv(m) for m in f.malha(nt=n(520), nq=n(34))]; l0 = f.malha(leve=17, vis=vis); l1 = f.malha(leve=8)
            for i, (a, x, y) in enumerate(zip(al, l0, l1)):
                if x is None: continue
                x, y = mv(x), mv(rala(y, len(y.V) // y.filas, slice(None), range(1, y.filas))); C.append(Coisa('faixa-%s%d' % (k, i), LA, a, [x] + ([y] if 0 < i < vis + (0 if i != 3 else 1) else []) + ([mv(f.cano(i, BAINHA[quem] * 1000 + 45.))] if i == 3 else []), peso=.62 if i < vis + .6 else .22, gaiola=.0045, angulo=50, fio=True))
        else: C.append(Coisa('meia-' + k, MEIA, mv(b.meia()), [mv(b.meia(leve=True))], peso=.35, gaiola=.004, fio=True))
    if dele: a, l, l1 = anel(J['anel']); C.append(Coisa('anel', FERRO, a, [l, l1], malha='anel', peso=4.6, gaiola=.0012, angulo=50, sombra=False))
    else:
        a, l, l1 = alfinete(J['alfinete']); C += [Coisa('alfinete%d' % i, OSSO, a.copia(), [q, q1], malha='cabeca', peso=w, gaiola=.0012, angulo=70, sombra=False) for i, (q, q1, w) in enumerate(zip(l, l1, (1.5, 3.4)))]
        for k in 'ed':
            for nome, a, l, l1 in brinco(J['brinco'], k)[0]:
                if a is not None: C.append(Coisa('%s-%s' % (nome, k), BRONZE, a, [l] + ([l1] if l1 is not None else []), malha='brinco-' + k, peso=2.2, gaiola=.0009, angulo=80, sombra=False))
    return C, O, P


# ------------------------------------------------------------------ the picture: baked, and painted ------------------------------------------------------------------
class Tinta:
    """The painter's place on one matter: its points of the picture in a row (P the place, metres; N the way out; C the curvature; the shades; the carver's marks), and how high over the ground."""
    def __init__(t, m, id, chao):
        t.i = np.nonzero((m['ok'] & (m['id'] == id)).ravel())[0]; q = lambda k: m[k].reshape(m['id'].size, -1)[t.i].squeeze().astype(F32); t.P, t.N, t.C, t.AO, t.AOP = (q(k) for k in ('P', 'NO', 'C', 'AO', 'AOP')); t.m1, t.m2, t.m3, t.s, t.t = (q(k) for k in MASC); t.y = t.P[:, 1] - F32(chao) if len(t.i) else t.C
        t.fundo = np.clip(np.maximum(sst(.0, -.55, t.C) * .8, sst(.88, .3, t.AOP)), 0, 1).astype(F32); t.aresta = sst(.12, .65, t.C).astype(F32)
    def r(t, esc, s=0, oit=1, estica=None): return ti.ruido(t.P, esc, s, oit, estica=estica)


mist = lambda a, b, k: a + (b - a) * np.clip(np.asarray(k, F32), 0, 1)[:, None]
L_ = lambda h: np.asarray(ti.lin(h), F32)
POEIRA = '#a3947c'      # (the dust of the yard: the same on everything that walks)


def pinta_couro(t, dela=False):
    """Leather that was worn: the tan of the bark, darker and shining where fingers and grease go (the thong, the opening), pale and rough where the road scrapes (the toes, the joint, the heel), cracked along its folds, a line where old rain dried, dust at the welt."""
    f = t.m3 < -.5; d5 = np.abs(((t.s - .5 + .5) % 1) - .5); n1, n2, n3 = t.r(.045, 1, 3), t.r(.012, 2, 2), t.r(.0017, 3, 2); quente, fria, clara, escura = (L_('#725745'), L_('#645341'), L_('#a9927a'), L_('#33261d')) if not dela else (L_('#8d674b'), L_('#7d604a'), L_('#b3967a'), L_('#4a3427'))
    c = mist(quente, fria, sst(.3, .7, t.r(.075, 5, 2))) * (1 + .55 * (n1 - .5) + .22 * (n2 - .5))[:, None]; r = .74 + .14 * (n1 - .5) + .10 * (n2 - .5); h = (n3 - .5) * F32(.00012); pelo = np.zeros_like(n1)
    # the hand: round the thong and at the opening, and what the leg's grease did from inside
    mao = np.clip(sst(.70, .84, t.t) * (.75 + .5 * (n1 - .3)), 0, 1); c = mist(c, c * .52 + escura * .28, mao * (.80 if not dela else .5)); r = r - .13 * mao * (1 - .5 * n2)
    # polished along the top of the foot, scraped at its ends
    lustro = sst(.35, .85, t.N[:, 1]) * sst(.25, .6, t.t) * (1 - mao); c = c * (1 - .16 * lustro)[:, None]; r = r - .06 * lustro; bico = np.clip(1 - d5 / .15, 0, 1) * (1 - sst(.16, .40, t.t)); tac = np.clip(1 - np.abs(((t.s + .5) % 1) - .5) / .07, 0, 1) * (1 - sst(.22, .42, t.t)); junta_ = np.exp(-((t.s - .655) / .035) ** 2) * (1 - sst(.16, .32, t.t)); ras = sst(.40 if not dela else .30, .86 if not dela else 1.05, (bico * .62 + tac * .62 + junta_ * .62) * (.30 + 1.3 * t.r(.006, 8, 3 if not dela else 2) * t.r(.021, 9, 2) * 1.8) + .30 * t.aresta); c = mist(c, clara * (.80 + .3 * n2)[:, None], ras * (.58 if not dela else .34)); r = r + .18 * ras
    risc = sst(.82, .97, ti.ruido(t.P, .0016, 11, 1, estica=((.8, .25, .5), 20))) * (bico + tac * .6 + .10); c = mist(c, clara, risc * .26); h = h - risc * F32(.00005)
    # the folds: dark in their bottom, the skin broken paler on their backs
    c = mist(c, escura * .8, np.clip(t.m1 * 1.0 + t.fundo * .55, 0, 1) * .72); cr = np.clip(t.aresta * sst(.05, .5, ndborda(t, t.m1)), 0, 1); c = mist(c, clara, cr * .4); c = mist(c, clara * 1.05, t.aresta * .22)
    rac = sst(.70, .84, ti.ruido(t.P, .0016, 21, 2, estica=((1., .1, .15), 6))) * np.clip(t.m1 * 1.4 + .30 * sst(.55, .75, t.r(.014, 22, 2)) * sst(.08, .2, t.t) * (1 - sst(.45, .62, t.t)), 0, 1); c = mist(c, escura * .9, rac * .55); h = h - rac * F32(.00012); r = r + .10 * rac
    # an old wetting: a wavering line, paler above, two fingers over the welt
    yw = t.y - (.034 + .010 * (t.r(.05, 14, 2) - .5) * 2); li = np.exp(-(yw / .0017) ** 2) * sst(.46, .72, t.r(.022, 15, 2)); c = mist(c, clara, li * .13); c = c * (1 - .13 * sst(.004, -.012, yw))[:, None]
    # cut edges: the raw leather; the thread, waxed
    c = mist(c, (L_('#9a7a5c') if not dela else L_('#c9a988')) * (.8 + .4 * n2)[:, None], np.clip(t.m2, 0, 1) * (1 - .6 * mao) * .85); r = r + .18 * np.clip(t.m2, 0, 1); fi = np.clip(t.m3, 0, 1); c = mist(c, L_('#8d7a5e') * (.7 + .6 * n2)[:, None] * (1 if not dela else 1.35), fi * .9); r = r + (.72 - r) * fi
    # dust: at the welt, in what looks up near the ground, in the hollows of the folds of the toes
    po = np.clip((1 - sst(.010, .046, t.y - .010 * (n1 - .5))) * (.34 + .5 * n1) + .55 * (1 - sst(.012, .022, t.y)) + .22 * sst(.5, .95, t.N[:, 1]) * (1 - sst(.05, .09, t.y)) * sst(.35, .7, t.r(.02, 17, 3)), 0, .9) * (1 - .5 * fi); c = mist(c, L_(POEIRA) * (.72 + .4 * n2)[:, None], po * (.62 if not dela else .30)); r = r + (.93 - r) * po * .8; pelo = po
    # inside: undyed, dark
    c = np.where(f[:, None], L_('#4a392b') * (.7 + .5 * n1)[:, None], c); r = np.where(f, .85, r); return c, r, 0 * r, h, pelo


def ndborda(t, m): """(where a mark is near, for the paler back of a fold)"""; return np.clip(m * 3, 0, 1)


def pinta_sola(t):
    """Three leathers cut together: the knife's burnish on the edge, dust in the grooves, the nails' heads worn bright where they touch, rust round them."""
    n1, n2 = t.r(.02, 21, 3), t.r(.0022, 22, 2, estica=((0, 1, 0), .5)); c = L_('#4b382b') * (.75 + .6 * n1)[:, None]; r = .62 + .2 * (n1 - .5); h = (n2 - .5) * F32(.00016); m = np.zeros_like(n1); c = mist(c, L_('#80664c'), np.clip(t.m2, 0, 1) * (.25 + .5 * n2) * .6 + t.aresta * .35); c = mist(c, L_('#1c1511'), t.fundo * .8); po = np.clip(.30 + .55 * (n1 - .3) + .35 * t.fundo, 0, .8) * (1 - .5 * t.aresta); c = mist(c, L_(POEIRA) * (.7 + .4 * n2)[:, None], po * .55); r = r + (.93 - r) * po * .7
    fi = np.clip(t.m3, 0, 1); c = mist(c, L_('#93805f') * (.7 + .5 * n2)[:, None], fi * .8); g = t.m1 > .5; br = sst(.0035, .0008, t.y); c = np.where(g[:, None], mist(L_('#4a3a30') * 1., np.array([.40, .385, .37], F32), br * (.4 + .6 * n2)), c); r = np.where(g, .62 - .30 * br, r); m = np.where(g & (br > .3), 1., 0.); return c, r, m, h, po * (~g)


def pinta_correia(t, dela=False):
    """The thong: greased by the fingers that tie it every morning, dark, its edges paler, cracked where it turns; dustier at the ends that trail."""
    n1, n2 = t.r(.016, 31, 3), t.r(.0026, 32, 2); c = (L_('#4c382b') if not dela else L_('#5c3c30')) * (.74 + .62 * n1)[:, None]; r = .72 + .16 * (n1 - .4); h = (n2 - .5) * F32(.00005); c = mist(c, L_('#927559') if not dela else L_('#97705a'), np.clip(t.m2 * .42 + t.aresta * .5, 0, 1) * (.4 + .8 * n2)); c = mist(c, L_('#1d1511'), t.fundo * .6); po = np.clip((1 - sst(.055, .10, t.y)) * (.25 + .5 * n1), 0, .7); c = mist(c, L_(POEIRA) * .8, po * .4); r = np.minimum(r + .30 * po, .95); return c, r, 0 * r, h, po


def pinta_la(t, meia=False):
    """Wool as the sheep wore it: a cream with grey hairs spun in, darker at the edge that rubs, the yard's dust and the splashes of old puddles rising from the boot, paler where the washing board beat the folds."""
    n1, n2, n3 = t.r(.05, 41, 3), t.r(.006, 42, 2), t.r(.018, 43, 2); fio = ti.ruido(np.stack([t.s * .283, t.t * .042, t.s * 0], -1).astype(F32), .0032, 45, 2, estica=((1, 0, 0), 9)); c = mist(L_('#b3a596'), L_('#968879'), sst(.3, .7, n1)) * (.86 + .30 * fio + .16 * (n2 - .5))[:, None]; c = mist(c, L_('#5d5145'), sst(.66, .86, fio) * .30); c = mist(c, L_('#c8bbaa'), t.aresta * .35 + sst(.6, .9, n3) * .12); su = np.clip((1 - sst(.13, .23, t.y - .05 * (n1 - .5))) * (.35 + .6 * n3), 0, .85); c = mist(c, L_('#80705f') * (.8 + .4 * n2)[:, None], su * .62); pin = sst(.66, .90, t.r(.0042, 47, 2)) * (1 - sst(.15, .27, t.y)) * sst(.4, .7, n3); c = mist(c, L_('#66564a'), pin * .38); c = mist(c, c * .62, np.clip(t.m1, 0, 1) * .55); c = mist(c, L_('#8f7f6d'), np.clip(t.m2, 0, 1) * .28)
    if meia: c = c * F32(.62)
    return c * (1 - .34 * t.fundo)[:, None], .93 + 0 * n1, 0 * n1, (n2 - .5) * F32(.00025), 0 * n1 + .6


def pinta_ferro(t):
    """Iron worn on a hand for forty years: grey and bright where the other fingers rub, brown-black in every corner; and the stone, a red that is nearly black until a light goes through it."""
    n1, n2 = t.r(.004, 51, 3), t.r(.0012, 52, 2); lum = np.clip(.66 + .5 * t.aresta - .8 * t.fundo + .42 * (n1 - .5), 0, 1); c = mist(np.array([.085, .072, .064], F32), np.array([.49, .475, .455], F32), lum); r = .66 - .18 * lum + .10 * (n2 - .5); fer = sst(.58, .85, t.fundo * .7 + n1 * .5); c = mist(c, L_('#3d2418'), fer * .6); m = np.where(fer > .7, 0., 1.); h = (n2 - .5) * F32(.00004); p = t.m1 > .5; c = np.where(p[:, None], L_('#8e2a1c') * (.55 + .5 * n1)[:, None], c); r = np.where(p, .20 + .12 * t.fundo + .06 * n2, r); m = np.where(p, 0., m); return c, r, m, np.where(p, 0, h), np.where(p, 1., 0.)


def pinta_osso(t):
    """Bone that a head of hair has oiled: ivory gone to honey in every groove, its long pores dark, the point and the head shining."""
    e = nrm(t.P.max(0) - t.P.min(0)) * [1, 1, -1]; po = ti.ruido(t.P, .00055, 61, 1, estica=(e, 14)); n1 = t.r(.008, 62, 3); c = L_('#dcc7a0') * (.84 + .30 * n1)[:, None]; c = mist(c, L_('#8a5f34'), np.clip(t.fundo * .95 + sst(.70, .84, po) * .45 + (1 - t.AOP) * .2, 0, 1)); c = mist(c, L_('#efe0c2'), t.aresta * .4); return c, .34 + .16 * (n1 - .5) + .25 * t.fundo, 0 * n1, -sst(.70, .84, po) * F32(.00003), 0 * n1


def pinta_bronze(t):
    n1 = t.r(.003, 71, 3); lum = np.clip(.45 + .6 * t.aresta - .6 * t.fundo + .6 * (n1 - .5), 0, 1); c = mist(np.array([.16, .085, .045], F32), np.array([.60, .38, .19], F32), lum); return c, .42 - .14 * lum, np.ones_like(n1), 0 * n1, 0 * n1


PINTOR = {COURO: pinta_couro, SOLA: pinta_sola, CORREIA: pinta_correia, LA: pinta_la, FERRO: pinta_ferro, OSSO: pinta_osso, BRONZE: pinta_bronze, CABRA: lambda t: pinta_couro(t, True), SOLINHA: pinta_sola, CORDAO: lambda t: pinta_correia(t, True), MEIA: lambda t: pinta_la(t, True)}


def pinta(m, dens, chao):
    """The three pictures: the colour (linear); the relief (its two slopes, and the shade of the sky); the matter (roughness, metal, and how dusty or woolly: what gives its light back at the edge)."""
    S = m['id'].shape; N = m['id'].size; cor = np.full((N, 3), .2, F32); mat = np.zeros((N, 3), F32); mat[:, 0] = .7; h = np.zeros(N, F32)
    for id, f in PINTOR.items():
        t = Tinta(m, id, chao)
        if not len(t.i): continue
        c, r, k, a, p = f(t); cor[t.i] = np.clip(c, .004, .95); mat[t.i] = np.stack([np.clip(r, .08, 1), k, np.clip(p, 0, 1)], 1); h[t.i] = a
    ench = fo_dilata(m['ok']); cor, mat = (ench(q.reshape(*S, 3)) for q in (cor, mat)); h = ench(h.reshape(S)) * F32(dens); gy, gx = np.gradient(h); n = m['N']; n = np.stack([n[..., 0] - gx * n[..., 2], n[..., 1] + gy * n[..., 2], n[..., 2]], -1); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); ao = np.where(m['ok'], m['AO'], 0).astype(F32); pe_ = m['ok'].astype(F32); ao = np.where(m['ok'], nd.gaussian_filter(ao, .8) / np.maximum(nd.gaussian_filter(pe_, .8), .05), m['AO']); A = np.clip(.16 + .84 * np.clip(ao, 0, 1) ** .62 * (.55 + .45 * m['AOP']), 0, 1); return cor, np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, A], -1).astype(F32), mat


def figura(a, q=None):
    """A picture of 0..1 as a data URL: WebP, whole (q None) or nearly."""
    from PIL import Image; f = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f, 'WEBP', **(dict(lossless=True, quality=40, method=2) if q is None else dict(quality=q, method=4))); return 'data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode()


b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def segue(antes, F, depois, m):
    """A coarser net of the same flat plan put in the picture where the near one went: each face with the island its middle lies in."""
    from scipy.spatial import cKDTree; k = fo.ilhas(antes, F)[F[:, 0]]; T = m.tri(); w = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)], float); w /= w.sum(1)[:, None]; arv = cKDTree(np.einsum('pj,ijk->ipk', w, antes[F]).reshape(-1, 2)); _, i = arv.query(m.uv[T].mean(1)); kt = k[i // 4]; V, U, N, G, n = [], [], [], [], 0
    for q in np.unique(kt):
        f = T[kt == q]; p = np.unique(F[k == q]); A = np.concatenate([antes[p], np.ones((len(p), 1))], 1); X, *_ = np.linalg.lstsq(A, depois[p], rcond=None); u = np.unique(f); r = np.full(len(m.V), -1); r[u] = np.arange(len(u)) + n; V.append(m.V[u]); U.append(np.concatenate([m.uv[u], np.ones((len(u), 1))], 1) @ X); N.append(m.N[u]); G.append(r[f]); n += len(u)
    return Malha(np.concatenate(V), np.concatenate(G), uv=np.concatenate(U), N=np.concatenate(N))


def em_barro(m, cor, mat):
    """The picture itself as a model (each of its points in its place in the world, with its colour): the painting judged in the clay studio, without the browser."""
    ok, P = m['ok'] & (m['id'] > 0), m['P']; I = np.full(ok.shape, -1); I[ok] = np.arange(ok.sum()); q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); q = q[(q >= 0).all(1)]; V = P[ok]; d = np.max([np.linalg.norm(V[q[:, a]] - V[q[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))], 0); q = q[d < 6 * np.median(d)]; N = m['NO'][ok]; f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    g = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); f = np.where(((g * N[f[:, 0]]).sum(1) < 0)[:, None], f[:, ::-1], f); return dict(v=V, f=f, n=N, c=cor[ok], k=mat[ok][:, 0])


from forno import dilata as fo_dilata  # noqa: E402
import tinta as ti  # noqa: E402


def feixe(L):
    """[(a light mesh in its place in the picture, whose matter, its thread's coordinates or None)] → a level of the pack."""
    V = np.concatenate([m.V for m, _, _ in L]); lo, hi = V.min(0), V.max(0); hi = np.maximum(hi, lo + 1e-6); N = np.concatenate([m.N for m, _, _ in L]); U = np.concatenate([m.uv for m, _, _ in L]); I = np.concatenate([np.full(len(m.V), k) for m, k, _ in L]); T = np.concatenate([np.zeros((len(m.V), 2)) if t is None else t for m, _, t in L]); n = np.cumsum([0] + [len(m.V) for m, _, _ in L]); F = np.concatenate([m.tri() + a for (m, _, _), a in zip(L, n)])
    return dict(nv=len(V), nt=len(F), caixa=[float(v) for v in (*lo, *hi)], v=b64(np.round((V - lo) / (hi - lo) * 65535).astype('<u2')), n=b64(np.round(nrm(N) * 32767).astype('<i2')), uv=b64(np.round(np.clip(U, 0, 1) * 65535).astype('<u2')), k=b64(I.astype(np.uint8)), t=b64(np.round(T * 10).astype('<i2')), i=b64(F.astype('<u2')))


def sombra_do_chao(C, P, quem, lado=128, meio=.36):
    """What the ground under them sees of the sky, with the two feet on it and the tunic over it: a picture of the square round their feet, 1 where all of it is seen."""
    import forno; c = (np.array(P['d']['tornozelo']) + P['e']['tornozelo']) / 2; oc = [c_.niveis[0] for c_ in C if c_.malha == 'pes'] + [tunica(quem) or saia(quem, P)]; V = junta([Malha(m.V, m.tri()) for m in oc]); t = V.tri(); V.F = np.concatenate([t, t[:, ::-1]]); A = forno.Arvore(V.V, V.F); g = (np.arange(lado) + .5) / lado * 2 * meio - meio; X, Z = np.meshgrid(g, g); n = lado * lado
    p = np.ascontiguousarray(np.stack([c[0] + X.ravel(), np.full(n, P['chao'] + .0006), c[2] + .03 + Z.ravel()], 1) - A.c, F32); N = np.ascontiguousarray(np.tile([0, 1, 0], (n, 1)), F32); s_ = np.empty(n, F32); forno.lib().sombra(A.h, forno._p(np.eye(4)[:3].copy()), None, None, forno._p(p), forno._p(N), forno._p(N), forno._p(np.ones(n, np.int32)), forno._l(n), forno._i(320), forno._d(.9), forno._d(2e-4), forno.ctypes.c_uint(5), forno._p(s_), forno._i(forno.FIOS)); s_ = nd.gaussian_filter(s_.reshape(lado, lado), .7)
    r = np.hypot(X, Z) / meio; s_ = 1 - (1 - s_) * (1 - sst(.72, .99, r)); return dict(img=figura(np.repeat(s_[..., None], 3, 2), 95), caixa=[float(c[0] - meio), float(c[2] + .03 - meio), float(c[0] + meio), float(c[2] + .03 + meio)], y=float(P['chao']) + .0012)


def colo(J, larg=.0055):
    """The skin under the string: a ribbon that lies on it, for the shade between the beads and the neck → [[x, y, z of one edge, x, y, z of the other], …]."""
    V, N = np.asarray(J['volta'], float), nrm(np.asarray(J['normal'], float)); V, N = V[::2], N[::2]; T = nrm(np.roll(V, -1, 0) - np.roll(V, 1, 0)); L = nrm(np.cross(T, N)); p = V - N * .0021; o = []
    for s_ in (-1, 1): o.append(p + L * larg * s_ - N * .0002)
    return np.round(np.concatenate(o, 1), 5).tolist()


def cozinha(quem, pasta, lado, ns):
    """Carved, laid in the picture, baked: what the painter needs. Kept in PASTA/forno-<quem>.pkl (so=tinta paints again without carving)."""
    t0 = time.time(); J = lugares(pasta); C, O, P = coisas(quem, pasta, J, ns); print('%s: %d peças, %.1f M faces altas, %.0f s' % (quem, len(C), sum(len(c.peca.alta.tri()) for c in C) / 1e6, time.time() - t0), flush=True)
    s_ = saia(quem, P); g = terreno(quem, O, P); extra = [Peca('saia', tunica(quem) or s_, Malha(s_.V, s_.tri(), uv=s_.uv), peso=.02, gaiola=.001), Peca('chao', g, Malha(g.V, g.tri(), uv=g.uv), peso=.02, gaiola=.001)]
    antes = [c.peca.leve.uv.copy() for c in C]; dens = fo.empacota([c.peca for c in C] + extra, lado, 5); print('  quadro: %d pontos por metro, %.0f s' % (dens, time.time() - t0), flush=True); m = fo.grava([c.peca for c in C] + extra, lado, MASC, ao=24, ao_longe=.5, ao_perto=.012, diz=lambda s: print(s, flush=True))
    for c in C: c.peca.alta = None
    return dict(C=C, P=P, J=J, antes=antes, dens=dens, lado=lado, m={k: v.astype(np.float16) if v.dtype == F32 and k != 'P' else v for k, v in m.items()})


def faz(quem, pasta, lado=2048, ns=1., ver=False, so='', guarda=False):
    """The whole of one of them: carved, laid in the picture, baked, painted, put in its pack."""
    t0 = time.time(); arq = os.path.join(pasta, 'forno-%s.pkl' % quem)
    if so == 'tinta': K = pickle.load(open(arq, 'rb'))
    else:
        K = cozinha(quem, pasta, lado, ns)
        if guarda: pickle.dump(K, open(arq, 'wb'), protocol=4)
    C, P, J, antes, dens, lado = (K[k] for k in ('C', 'P', 'J', 'antes', 'dens', 'lado')); m = {k: v.astype(F32) if v.dtype == np.float16 else v for k, v in K.pop('m').items()}; cor, rel, mat = pinta(m, dens, P['chao']); print('  pintado, %.0f s' % (time.time() - t0), flush=True)
    if ver: np.savez(os.path.join(pasta, 'pintado-%s.npz' % quem), **em_barro(m, cor, mat))
    D = dict(cor=figura(ti.srgb(cor), 93), relevo=figura(rel), materia=figura(mat, 92), lado=lado, dens=dens, malhas={})
    for n_ in dict.fromkeys(c.malha for c in C):
        N = []
        for k in range(3):
            L = []
            for c, u0 in zip(C, antes):
                if c.malha != n_ or k >= len(c.niveis): continue
                p = c.peca.leve
                if k == 0: x = p; plano = u0
                else: y = c.niveis[k]; y = y if y.N is not None else fo.fecha_normais(Malha(y.V, y.tri(), uv=y.uv), 60); x = segue(u0, p.tri(), p.uv, y); plano = segue(u0, p.tri(), u0, y).uv
                L.append((x, c.id, plano * 1000 if c.fio else None))
            if L: N.append(feixe(L))
        D['malhas'][n_] = N
    if quem == 'filha':
        D['contas'] = np.round(contas(J['contas']), 6).tolist(); D['brincos'] = {}; D['colo'] = colo(J['contas'])
        G = GOTA; m_ = G['alto'] / 2; D['gota'] = [G['raio'], G['raio'] - m_, G['bico'], m_ - G['bico']]
        for k in 'ed': _, f, b = brinco(J['brinco'], k); D['brincos'][k] = dict(furo=f.tolist(), meio=b.tolist(), raio=[G['raio'], m_])
    D['hem'] = sino_da_saia(quem, P); D['chao'] = sombra_do_chao(C, P, quem); arq = os.path.join(pasta, 'miudezas-%s.js' % quem); s = 'window.__GP.pacote("miudezas:%s", %s);\n' % (quem, json.dumps(D)); open(arq + '.t', 'w').write(s); os.replace(arq + '.t', arq); print('  %s: %.1f MB, %s, %.0f s' % (arq, len(s) / 1e6, {k: [q['nt'] for q in v] for k, v in D['malhas'].items()}, time.time() - t0), flush=True)
    if ver: from PIL import Image; f8 = lambda a: (np.clip(a, 0, 1) * 255).astype(np.uint8); Image.fromarray(np.hstack([f8(ti.srgb(cor)), f8(rel), f8(mat)])).save(os.path.join(pasta, 'ver-%s.png' % quem))


if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if '=' not in k]; op = dict(k.split('=', 1) for k in sys.argv[1:] if '=' in k); t0 = time.time(); SAIA = op.get('saia', '')
    if a[0] == 'faz':
        for q in a[2:] or ['pai', 'filha']: faz(q, a[1], int(op.get('lado', 2048 if q == 'pai' else 1536)), float(op.get('ns', 1)), 'ver' in op, op.get('so', ''), 'guarda' in op)
    if a[0] == 'barro':
        for q in a[2:] or ['pai', 'filha']:
            L = [Malha(c.peca.alta.V, c.peca.alta.tri()) for c in coisas(q, a[1], lugares(a[1]), float(op.get('ns', .3)))[0]]
            if q == 'filha': B = contas(lugares(a[1])['contas']); e = fo.torno([(math.sin(t), -math.cos(t)) for t in np.linspace(0, np.pi, 9)], 12); L += [Malha(b[:3] + (e.V * [b[7], b[6], b[7]]) @ eixo(np.zeros(3), b[3:6]), e.tri()) for b in B] + [Malha(l.V, l.tri()) for k in 'ed' for n_, _, l, _ in brinco(lugares(a[1])['brinco'], k)[0] if n_ == 'gota']
            m = junta(L); np.savez_compressed(os.path.join(a[1], 'barro-%s.npz' % q), v=m.V.astype(F32), f=m.tri().astype(np.int32), n=m.normais().astype(F32)); print(q, len(m.tri()), 'faces', '%.0f s' % (time.time() - t0), flush=True)
    if a[0] == 'medidas':
        J = dict(unidade='metros, no quadro de cada pessoa (+x a esquerda dela, +y para cima, o rosto para +z, os olhos em y 1.700)', lugares=lugares(a[1]))
        for q in ('pai', 'filha'): O, P = pes(q, a[1]); J[q] = medidas(q, O, P); J[q]['bainha'] = bainha(q, J[q], a[1]); print(q, 'a bainha:', J[q]['bainha'])
        json.dump(J, open(os.path.join(a[1], 'medidas.json'), 'w')); print({q: {k: J[q][k]['perna'][5] for k in 'de'} for q in ('pai', 'filha')}, '%.0f s' % (time.time() - t0))
    if a[0] == 'lugares': J = lugares(a[1]); print(json.dumps({k: J[k] for k in ('brinco', 'coque', 'alfinete')}, indent=0)); print('%.0f s' % (time.time() - t0))
