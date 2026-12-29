# bracos: from the sculptured arms (mao.py: a solid field, four arms in their gesture) to the mesh the game draws. ONE cage of quads for every arm — a left one; a right
# one is the same in a mirror —: ten points round a finger, twelve round the thumb set into the side of the hand, rings close together where a joint bends. It is hung on
# the bones of each gesture, laid on the field, and dressed with what the field knows, as malha.py does with the heads and in the same format. And the mug he holds.
#   python arte/gente/bracos.py PASTA [pai] [filha] caneca=CANECA.npz [guarda=PASTA] [px=1024]      writes PASTA/bracos-<quem>.js, assado-braco-<quem>.npz, linhas-braco-<quem>.json, PASTA/caneca.js
#   …  so=caneca      only the mug, in the hand already cut
# In here everything is in millimetres of the person's own frame, a LEFT arm (+y up, the eyes at 1700); the packs go out in the game's (metres, the right arm on the right).
import ctypes, hashlib, json, math, os, pickle, sys, time
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu
from scipy.spatial.transform import Rotation
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import malha as ml
import mao
from malha import nrm, sst, _p, _l, _f, F32
_le = lambda a: open(os.path.join(AQUI, a)).read()
mao.FONTE = '#define SO_BRACO 1\n' + _le('mao.c') + '\n' + _le('bracos.c') + '\n' + _le('malha.c'); mao._LIB = None
_linha = mao.linha
def _com_nome(H, nome, *a, **k): _linha(H, nome, *a, **k); H['L'][-1]['nome'] = nome
mao.linha = _com_nome                                                            # (the sculpture draws its lines and forgets their names: the painter asks for the veins, the cords, the creases of the palm)
MAO, ANTE, BRACO = mao.MAO, mao.ANTE, mao.BRACO
DE = dict(pai=('caneca', 'dado'), filha=('pousada', 'solto'))                    # whose arms: the right one first
ESP = np.array([-1., 1, 1])


# ------------------------------------------------------------------ an arm in its gesture, asked ------------------------------------------------------------------
def posto(nome, guarda, caneca, conta=print):
    """One of the four in its gesture, with what it touches: solved by mao.py once and kept in `guarda` (solving a grip takes minutes), under a seal of the sculpture's own text."""
    selo = hashlib.md5((_le('mao.py') + _le('mao.c')).encode()).hexdigest()[:12]; arq = lambda n: os.path.join(guarda, 'posto-%s-%s.pkl' % (n, selo))
    def guardar(n, B): pickle.dump(dict(H=B.H, pose=B.pose, l=(B.S, B.E, B.W, B.R), fora=B.O[ANTE, 3:6], toques=B.toques), open(arq(n) + '.t', 'wb'), 4); os.replace(arq(n) + '.t', arq(n))
    if not os.path.exists(arq(nome)):
        t0 = time.time(); os.makedirs(guarda, exist_ok=True)
        if nome in ('caneca', 'solto'): guardar(nome, mao.braco(nome, caneca)[0])
        else:  # (as mao.braco does them, but the two that touch in one go: her hand is laid once and not twice)
            dele = mao.braco_dado(mao.pessoa('um')); dela = mao.mao_pousada(mao.pessoa('dois'), dele); dela.toques = [mao.rede_de(dele, 'um', False, dela, 'dois', True, .45)]; guardar('pousada', dela)
            H = mao.pessoa('um'); mao.rugas(H, dele, dela); dele = mao.braco_dado(H); onde = mao.do_mundo(mao.ao_mundo(mao.pontos(dela) * ESP, 'dois'), 'um'); dele.toques = [mao.rede_de(dela, 'dois', True, dele, 'um', False, .55, onde=onde)]; guardar('dado', dele)
        conta(nome, 'resolvido em %.0f s (%.0f de processador)' % (time.time() - t0, time.process_time()))
    z = pickle.load(open(arq(nome), 'rb')); B = mao.Braco(z['H'], z['pose'], *z['l'], fora=z['fora']); B.toques = z['toques']; B.nome = nome; H = mao.pessoa('um' if nome in DE['pai'] else 'dois'); B.nomes = [l.get('nome') or (H['L'][i]['nome'] if i < len(H['L']) else 'corte') for i, l in enumerate(B.H['L'])]; B.liga(); return B


class Pele:
    """An arm's skin, asked in millimetres of its person's (left) frame. One at a time: the library speaks of the last one made ready (poe)."""
    def __init__(s, B): s.B = B; s.poe()
    def poe(s): s.B.liga(); return s
    def _de(s, p): return np.ascontiguousarray(np.asarray(p, float) - s.B.ori, F32)
    def d(s, p): return s.B.campo(p)[0].astype(float)
    def mat(s, p): return s.B.campo(p)[1]
    def pousa(s, p, voltas=6, h=.35): return s.B.pousa(p, voltas, h)
    def raio(s, p, u, ate=60., passo=.15, sinal=-1): q = s._de(p); u = np.ascontiguousarray(np.broadcast_to(u, q.shape), F32); t = np.zeros(len(q), F32); mao.lib().raios(_p(q), _p(u), _l(len(q)), _f(ate), _f(passo), _l(sinal), _p(t)); return t.astype(float)
    def dedo(s, f, p, u, ate=30.): q = s._de(p); u = np.ascontiguousarray(np.broadcast_to(u, q.shape), F32); t = np.zeros(len(q), F32); mao.lib().raios_dedo(_l(f), _p(q), _p(u), _l(len(q)), _f(ate), _p(t)); return t.astype(float)
    def prumo(s, p, n, ate=2.5):
        q, g = s._de(p), np.zeros((len(p), 3), F32); mao.lib().prumo(_p(q), _p(np.ascontiguousarray(n, F32)), _l(len(q)), _f(ate), _p(g)); ok = np.isfinite(g[:, 0]) & (np.linalg.norm(np.nan_to_num(g), axis=1) > .05); g = np.where(ok[:, None], np.nan_to_num(g), n); return q.astype(float) + s.B.ori, nrm(g.astype(float)), ok
    def medidas(s, p, n): q = s._de(p); o = np.zeros((len(q), 3), F32); mao.lib().medidas(_p(q), _p(np.ascontiguousarray(n, F32)), _l(len(q)), _p(o)); return o
    def retrato(s, olho, eixos, foco, w, h, luz=(-.62, .30, .72), mole=.16, perto=60., longe=4000.):
        """The clay through a lens, straight from the field, as malha.Campo.retrato does with a head."""
        S = np.zeros((h, w, 6), F32); a, b, c = s._de(olho), np.ascontiguousarray(eixos, F32), np.ascontiguousarray(nrm(np.asarray(luz, float)), F32); mao.lib().retrato(_p(a), _p(b), _f(foco), _l(w), _l(h), _f(perto), _f(longe), _p(c), _f(mole), _p(S)); return dict(t=S[..., 0], n=S[..., 1:4], lampada=S[..., 4], aberto=S[..., 5])
    def teia(s): t = np.zeros((22, 4), F32); mao.lib().le_teia(_p(t)); return t.astype(float) + np.r_[s.B.ori, 0]


# ------------------------------------------------------------------ the line inside a limb ------------------------------------------------------------------
def vira(A, B, t):
    """From one bone's axes (rows) to the next one's, t of the way."""
    return A @ Rotation.from_rotvec(Rotation.from_matrix(A.T @ B).as_rotvec() * t).as_matrix()


class Haste:
    """A line of bones in which the turn of each joint is shared out on both sides of it, so that the rings of the cage fan round the bend and none crosses its neighbour. perto: how far on each side (mm)."""
    def __init__(s, O, E, L, perto): s.O, s.E, s.L, s.perto = np.asarray(O, float), np.asarray(E, float), np.asarray(L, float), perto
    def em(s, j, y):
        """The place y mm along bone j, and the axes there."""
        E = s.E[j]; p = s.O[j] + E[1] * y; m = lambda l: math.sin(math.pi / 2 * min(1., max(-1., l)))
        if j > 0 and y < s.perto[j - 1]: E = vira(s.E[j - 1], s.E[j], .5 + .5 * m(y / s.perto[j - 1]))
        elif j + 1 < len(s.L) and y > s.L[j] - s.perto[j]: E = vira(s.E[j], s.E[j + 1], .5 + .5 * m((y - s.L[j]) / s.perto[j]))
        return p, E
    def por(s, q, s0=0.):
        """The same, by the number of the joint: q = s0 at the first bone's start, one more at each joint."""
        k = min(len(s.L) - 1, max(0, int(math.floor(q - s0)))); return s.em(k, (q - s0 - k) * s.L[k])


def hastes(B):
    """The fingers' lines, each from its bone of the palm (0 the thumb)."""
    o = lambda i: (B.O[i, :3] + B.ori, B.O[i, 3:12].reshape(3, 3), B.O[i, 12]); return [Haste(*zip(*[o(4 * f + j) for j in range(4 if f else 3)]), perto=(15, 11, 7.5) if f else (12, 9)) for f in range(5)]


def tronco(B, q, larga=75.):
    """The arm's own line: q mm from the wrist (+ into the hand, - up the forearm, and past the elbow up the arm): the place, and the axes across it — toward the thumb's side, along, out of the back —,
    that turn with the forearm as the radius goes round the ulna, and share out the bends of the wrist and of the elbow."""
    from scipy.interpolate import PchipInterpolator
    o, A, L = B.osso(ANTE); W = B.ori; E = o + W; k = B.H['T']['giro']; x = sorted(k); U = B.osso(BRACO)[1]; U = np.stack([U[0], U[1], np.cross(U[0], U[1])]); m = min(1., B.H['P']['ante_L'] / 262)
    def ante(y): g = B.P['giro'] * float(PchipInterpolator(x, [k[v] for v in x])(np.clip(y, x[0], x[-1]))); return np.stack([A[0] * math.cos(g) + A[2] * math.sin(g), A[1], A[2] * math.cos(g) - A[0] * math.sin(g)])
    if q > -L / 2: t = .5 + .5 * math.sin(math.pi / 2 * min(1., max(-1., q / 20))); return (W + B.R[1] * q if q > 0 else W + A[1] * q), vira(ante(1 + min(q, 0) / L), B.R, t)
    d = -q - L; t = .5 + .5 * min(1., max(-1., d / (larga * m))); return (E - U[1] * d if d > 0 else E - A[1] * d), vira(ante(max(-d, 0) / L), U, t)


# ------------------------------------------------------------------ the cage ------------------------------------------------------------------
NC = 17                                                                          # columns on the back of the hand, and as many in the palm: three to a finger and one to each web
NA = 24                                                                          # points round the forearm
ANEIS = (.58, .76, .90, 1., 1.10, 1.32, 1.58, 1.86, 2., 2.12, 2.35, 2.60, 2.85)      # where a finger's rings are (1 the middle joint, 2 the last one, 3 the tip)
RAIZ = (.38, .30, .26, .30, .38, .42, .42, .42, .42, .42)                          # … and the first of all, that goes up between the fingers
POLEGAR = (1., 1.12, 1.35, 1.62, 1.86, 1.98, 2.10, 2.35, 2.62, 2.86)              # the thumb's (1 its knuckle, 2 its joint, 3 its tip), after four that lean
FILAS = ((.10, .18), (-.02, -.02), (-.14, -.16), (-.30, -.32), (-.48, -.48), (-.66, -.64), (-.82, -.80))      # the rows of the hand, on the back and in the palm: 0 the knuckle, -1 where the bones of the palm begin
VIDA = (.5, .5, .62, .95, .92, .92, .95, 1.)                                      # where the palm's first column runs, row by row, in fingers from the index (1): over that finger's bone, so that the thumb's rings carry the outer half of its mound
PULSO = (12., -3., -18.)                                                         # then across the wrist (mm from it)
PE = {7: ((-80, 14), (-46, 1.5), (-10, 0), (28, 9)), 8: ((-62, 1), (-36, -7), (-9, -8), (17, -3)), 9: ((-38, -11), (-21, -14.5), (-5, -14), (13, -12))}      # round the foot of the thumb, where the rows of the hand meet its first ring: the two last columns of the palm and the two first of the back (degrees round the wrist from the thumb's side, mm of her hand above it)
ANTEB = (34., 52., 74., 100., 128., 156., 182.)                                    # down the forearm from the wrist (mm; those nearer than 58 to the elbow are the elbow's own)
COTOV = (-52., -37., -24., -13., -4., 5., 15., 27., 43.)                           # round the elbow (mm from it, + toward the shoulder): nine, for on the outer side of the bend they stand three times as far apart as on its line
BRACOS = (64., 92., 130.)                                                       # up the arm to where the sleeve has long hidden it


TEIA_ANG = 195.                                                                  # on which side of the thumb the web hangs, in the thumb's own round (degrees), when the hand is at rest


def zipa(a, x, b, y):
    """Triangles between two rings of unequal count, each with its angles going up; the second lies farther along the limb."""
    n, m = len(a), len(b); x, y = np.asarray(x, float), np.asarray(y, float); j0 = int(np.argmin(np.abs((y - x[0] + 180) % 360 - 180))); y = np.r_[y[j0:], y[:j0] + 360]; b = list(b[j0:]) + list(b[:j0]); y = y - 360 * round((y[0] - x[0]) / 360); x = np.r_[x, x[0] + 360]; y = np.r_[y, y[0] + 360]; i = j = 0; T = []
    while i < n or j < m:
        if j == m or (i < n and abs(x[i + 1] - y[j]) <= abs(y[j + 1] - x[i])): T.append((a[(i + 1) % n], a[i], b[j % m])); i += 1
        else: T.append((a[i % n], b[j], b[(j + 1) % m])); j += 1
    return T


def volta_mao(r):
    """The angles of the hand's points across the wrist (degrees, from the thumb's side over the back): in the palm the first ones stand off, for the thumb's mound comes down there."""
    a0, a1 = ((24., 72.), (15., 52.), (8., 26.))[r - len(FILAS) - 1]; c = np.arange(NC); a = np.where(c > 0, a1 + (180 - 90 / NC - a1) * (c - 1) / (NC - 2), a0); return np.r_[(c + .5) * 180 / NC, 360 - a[::-1]]


class Gaiola:
    """The net: q quads, t triangles (where two counts meet), aneis: the rings by name, each a list of points in the order of the angle — from the thumb's side over the back to the little finger's, and home by the belly."""
    def __init__(s):
        s.n = 0; s.q, s.t, s.zq, s.zt = [], [], [], []; s.aneis = {}; novo = s.novo; D = lambda r, c: s.aneis['mao', r][c]; P = lambda r, c: s.aneis['mao', r][2 * NC - 1 - c]
        s.aneis['mao', 0] = novo(2 * NC)
        for f in range(1, 5):
            b = 4 * (f - 1); s.aneis['dedo', f, 0] = [D(0, b + k) for k in range(5)] + [P(0, b + k) for k in range(4, -1, -1)]
            for i in range(len(ANEIS)): s.aneis['dedo', f, i + 1] = novo(10); s.faixa(s.aneis['dedo', f, i], s.aneis['dedo', f, i + 1])
            p = novo(3); s.aneis['ponta', f] = p; s.tri(zipa(s.aneis['dedo', f, len(ANEIS)], 18 + 36. * np.arange(10), [p[0], p[1], p[2], p[1]], [0, 90, 180, 270]))
        nf = len(FILAS) + len(PULSO)
        for r in range(1, nf + 1): s.aneis['mao', r] = novo(2 * NC)
        # (the thumb comes out of a hole in the hand's side: three columns by three rows)
        furo = {(r, c) for r in (4, 5, 6) for c in (2 * NC - 2, 2 * NC - 1, 0)}; [s.faixa(s.aneis['mao', r + 1], s.aneis['mao', r], pula={c for q, c in furo if q == r}) for r in range(nf)]; s.mortos = [q for r in (5, 6) for q in (P(r, 0), D(r, 0))]
        h = [P(4, 1), P(4, 0), D(4, 0), D(4, 1), D(5, 1), D(6, 1), D(7, 1), D(7, 0), P(7, 0), P(7, 1), P(6, 1), P(5, 1)]; s.aneis['furo'] = h[::-1]; ant = h[::-1]
        for i in range(4 + len(POLEGAR)): s.aneis['polegar', i] = novo(12); s.faixa(ant, s.aneis['polegar', i]); ant = s.aneis['polegar', i]
        p = novo(3); s.aneis['ponta', 0] = p; s.tri(zipa(ant, TEIA_ANG + 30. * (np.arange(12) - 9.5), [p[0], p[1], p[2], p[1]], [0, 90, 180, 270]))
        s.aneis['ante', 0] = novo(NA); s.tri(zipa(s.aneis['ante', 0], (np.arange(NA) + .5) * 360 / NA, s.aneis['mao', nf], volta_mao(nf))); m = len(ANTEB) + len(COTOV) + len(BRACOS)
        for i in range(1, m): s.aneis['ante', i] = novo(NA); s.faixa(s.aneis['ante', i], s.aneis['ante', i - 1])
        s.nf, s.m = nf, m
    def novo(s, k): r = list(range(s.n, s.n + k)); s.n += k; return r
    def faixa(s, a, b, pula=()):
        """The quads between two rings of one count, b farther along the limb than a."""
        n = len(a); s.q += [(a[(k + 1) % n], a[k], b[k], b[(k + 1) % n]) for k in range(n) if k not in pula]
    def tri(s, T): s.t += T
    def viz(s):
        if not hasattr(s, '_v'): e = {(a, b) for q in s.q for k in range(4) for a, b in ((q[k], q[(k + 1) % 4]), (q[(k + 1) % 4], q[k]))} | {(a, b) for q in s.t for k in range(3) for a, b in ((q[k], q[(k + 1) % 3]), (q[(k + 1) % 3], q[k]))}; I, J = np.array(sorted(e)).T; s._v = coo_matrix((np.ones(len(I)), (I, J)), shape=(s.n, s.n)).tocsr()
        return s._v
    def confere(s):
        """A net is whole when each of its threads is gone over once each way, but for the arm's cut end."""
        e = [(q[k], q[(k + 1) % len(q)]) for q in s.q + s.t for k in range(len(q))]; v = set(e); return dict(pontos=s.n - len(s.mortos), quadros=len(s.q), triangulos=2 * len(s.q) + len(s.t), dobrados=len(e) - len(v), abertos=sum((b, a) not in v for a, b in e))


# ------------------------------------------------------------------ hung on the bones ------------------------------------------------------------------
def pendura(G, C, tear=False):
    """Every point of the cage put on this arm's skin along a way out from its bone: the fingers each by its own flesh (a neighbour pressed against it does not count), the hand and the arm by the whole
    field, the saddle between thumb and index by its free edge. Gives the points; what moves freely when the net is evened; what each ring's place is along its limb."""
    B = C.B; X = np.zeros((G.n, 3)); H = hastes(B); b = B.H['G']['b']; larga = np.zeros(G.n); S = np.zeros(G.n)
    osso = lambda f, s: H[f].por(s, -1. if f else 0.); gra = lambda R, a: math.cos(math.radians(a)) * R[0] + math.sin(math.radians(a)) * R[2]
    def dedo(ids, f, s, ang):
        P, U = [], []
        for q, a in zip(np.broadcast_to(s, len(ids)), ang): p, R = osso(f, q); P.append(p); U.append(gra(R, a))
        P, U = np.array(P), np.array(U); t = C.dedo(f, P, U); r = np.where(t > 0, t, b[f] * .9); X[ids] = P + U * r[:, None]; S[ids] = s
    def fora(ids, P, U, teto, senao=None):
        """By the whole field; where it goes on farther than flesh does there, at its measure."""
        P, U = np.array(P, float), nrm(np.array(U, float)); t = C.raio(P, U, 70.); teto = np.broadcast_to(teto, len(P)); r = np.where((t > 0) & (t < teto), t, teto if senao is None else senao); X[ids] = P + U * r[:, None]; return t
    # the fingers
    for f in range(1, 5):
        ang = 18 + 36. * np.arange(10)
        for i, s in enumerate(ANEIS): dedo(G.aneis['dedo', f, i + 1], f, s, ang)
        raiz = G.aneis['dedo', f, 0]; k = [0, 1, 2, 3, 6, 7, 8, 9] if f == 1 else [1, 2, 3, 4, 5, 6, 7, 8] if f == 4 else [1, 2, 3, 6, 7, 8]; dedo([raiz[j] for j in k], f, [RAIZ[j] for j in k], ang[k])
        p, R = osso(f, 2.62); L3 = H[f].L[3]; c = math.radians(42); U = [R[1] * math.cos(c) + R[0] * math.sin(c), R[1], R[1] * math.cos(c) - R[0] * math.sin(c)]; t = C.dedo(f, np.array([p] * 3), np.array(U)); X[G.aneis['ponta', f]] = p + np.array(U) * t[:, None]
    p, R = osso(0, 2.60); c = math.radians(42); U = [R[1] * math.cos(c) + R[0] * math.sin(c), R[1], R[1] * math.cos(c) - R[0] * math.sin(c)]; t = C.dedo(0, np.array([p] * 3), np.array(U)); X[G.aneis['ponta', 0]] = p + np.array(U) * t[:, None]
    # between two fingers: the edge of the skin there, a little to the back of it and a little to the palm
    for f in range(1, 4):
        (p, R), (q, Q) = osso(f, .12), osso(f + 1, .12); y, z = nrm(R[1] + Q[1]), nrm(R[2] + Q[2]); z = nrm(z - y * (y @ z)); o = (p + q) / 2 - 3 * z; c = math.radians(36); fim = ((osso(f, .47)[0] + osso(f + 1, .47)[0]) / 2 - o) @ y
        fora([G.aneis['mao', 0][4 * f], G.aneis['mao', 0][2 * NC - 1 - 4 * f]], [o, o], [y * math.cos(c) + z * math.sin(c), y * math.cos(c) - z * math.sin(c)], fim * 1.25, fim)
    # the hand's own rows: out of the back and into the palm, from the four bones
    def base(u, s):
        g = int(np.clip(math.floor(u), 1, 3)); (p, R), (q, Q) = osso(g, s), osso(g + 1, s); t = np.clip(u - g, 0, 1); return p + (q - p) * t, vira(R, Q, t), np.linalg.norm(q - p)
    for r, (sd, sp) in enumerate(FILAS, 1):
        ids, P, U = [], [], []
        for lado, s0 in ((1, sd), (-1, sp)):
            baixa = {6: ((), (0, .05, .035, .02, .01)), 7: ((.16, .10, .04), (0, .15, .105, .07, .04, .02))}.get(r, ((), ()))[lado < 0]
            for c in range(NC):
                if (r in (5, 6) and c == 0) or (r in (3, 4) and c == 0): continue
                s = s0 - (baixa[c] if c < len(baixa) else 0); u = c / 4 + .5
                if lado < 0 and c and r > 1: u = VIDA[r] + (4.5 - VIDA[r]) * (c - 1) / (NC - 2)
                p, R, e = base(u, s); i = G.aneis['mao', r][c if lado > 0 else 2 * NC - 1 - c]; a = 90.
                if u < 1: a = 20 + 70 * (2 * u - 1); p = p + R[0] * e * (.10 if c else 0)
                if u > 4: a = 160 - 76 * (9 - 2 * u); p = p - R[0] * e * (.10 if c < NC - 1 else 0)
                ids.append(i); P.append(p); U.append(gra(R, lado * a)); S[i] = s
        fora(ids, P, U, 44.)
    # the saddle from the thumb to the index
    T = C.teia(); c0 = T[21, :3]; g = lambda t: np.array([np.interp(t, np.linspace(0, 1, 21), T[:21, k]) for k in range(3)])
    def sela(t, ids, a=48.):
        p, tg = g(t), nrm(g(min(t + .06, 1)) - g(max(t - .06, 0))); w = p - c0; w = nrm(w - tg * (w @ tg)); v = np.cross(w, tg); v = v * np.sign(v @ B.R[2]); o = p - 3.2 * w; c = math.radians(a); fora(ids, [o, o], [w * math.cos(c) + v * math.sin(c), w * math.cos(c) - v * math.sin(c)], 16.)
    M = lambda r, c: G.aneis['mao', r][c]; sela(.80, [M(3, 0), M(3, 2 * NC - 1)]); sela(.55, [M(4, 0), M(4, 2 * NC - 1)])
    # the thumb: its root leans — low on the outside, high toward the web — and is turned to where the web is in this gesture; the turn is given back ring by ring
    p, R = osso(0, .62); w = g(.30) - p; vir = (math.degrees(math.atan2(w @ R[2], w @ R[0])) - TEIA_ANG + 180) % 360 - 180; j = np.arange(12); cs = np.cos(np.radians(30 * (j - 9.5)))
    for i, (s, d, q) in enumerate(((.51 + .21 * cs, vir, .36), (.74 + .12 * cs, .5 * vir, .21), (.93 + .055 * cs, .15 * vir, None))):
        ids = G.aneis['polegar', i + 1]; P, U = zip(*[(osso(0, s[k])[0], gra(osso(0, s[k])[1], TEIA_ANG + 30 * (k - 9.5) + d)) for k in j]); fora(ids, P, U, 27. * b[0] / 12)
        if q is not None: sela(q, [ids[9], ids[10]])
        S[ids] = s
    X[G.aneis['polegar', 0]] = (X[G.aneis['furo']] + X[G.aneis['polegar', 1]]) / 2                       # (and one ring more half way, that carries the thumb's mound)
    for i, s in enumerate(POLEGAR):
        ids = G.aneis['polegar', i + 4]
        if tear and i < 4: q = s + (.055, .03, 0, 0)[i] * cs; P, U = zip(*[(osso(0, q[k])[0], gra(osso(0, q[k])[1], TEIA_ANG + 30 * (k - 9.5))) for k in j]); fora(ids, P, U, 27. * b[0] / 12); S[ids] = s
        else: dedo(ids, 0, s, TEIA_ANG + 30. * (j - 9.5))
    # across the wrist, down the forearm, round the elbow, up the arm
    L = B.osso(ANTE)[2]; m = L / 262; tab = lambda n, y: float(np.interp(y, sorted(B.H['T'][n]), [B.H['T'][n][v] for v in sorted(B.H['T'][n])]))
    for r, q in enumerate(PULSO, len(FILAS) + 1):
        dc = np.r_[np.arange(NC) + .5, (np.arange(NC)[::-1] + .5) * .55]; q_ = q * m - (8, 5, 1.6)[r - len(FILAS) - 1] * m * sst(4., .5, dc); th = np.radians(volta_mao(r)); P, U = [], []
        for t, y in zip(th, q_): p, R = tronco(B, y); P.append(p); U.append(R[0] * math.cos(t) * 28 + R[2] * math.sin(t) * 17)
        fora(G.aneis['mao', r], P, U, 48.); S[G.aneis['mao', r]] = 10 - q_
    if tear: k = B.H['G']['junta'][1] / (26.9, 77.9, 1); [fora([G.aneis['mao', r][c]], [np.array([10 * k[0], y * k[1], -6]) @ B.R + B.ori], [gra(B.R, a)], 60.) for r, l in PE.items() for c, (a, y) in zip((-2, -1, 0, 1), l)]
    q = [-a * m for a in ANTEB] + [-L - a * m for a in COTOV + BRACOS]; th = (np.arange(NA) + .5) * 2 * math.pi / NA
    for i, y in enumerate(q): p, R = tronco(B, y); fora(G.aneis['ante', i], [p] * NA, [R[0] * math.cos(t) + R[2] * math.sin(t) for t in th], 75.); S[G.aneis['ante', i]] = -y
    X[G.mortos] = X[G.aneis['mao', 4][0]]; return X, S, H


TEAR = dict(dedos=[None, (5, 1, 2, 1), (1, 1, 2, 1), (-3, 1, 2, 1), (-7, 2, 3, 2)], polegar=dict(fora=54, palma=6, rola=62, mcp=2, ip=2), concha=0.)


def tear(H):
    """The arm on which the net is woven: hand open, the thumb straight out at its side, the elbow all but straight. There every way out of the bones is clear of the others; in a closed hand they cross."""
    a, b = H['P']['ante_L'], H['P']['braco_L']; B = mao.Braco(H, TEAR, np.array([0, -a - b * .999, -b * .05]), np.array([0, -a, 0.]), np.zeros(3), np.eye(3)); return B


def triangulos(G): return np.array([(q[a], q[b], q[c]) for q in G.q for a, b, c in ((0, 1, 2), (0, 2, 3))] + G.t)


def liso(G):
    """The net's own mean: each point's is that of the points it is tied to."""
    A = G.viz(); return diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A


def prega(G, X, peso, dobra=None):
    """The net let go like a cloth between the places that are sure: peso 0 free, 40 nailed, between the two held by a spring."""
    w = np.where(peso < 40, peso, 40.); I = np.flatnonzero(w < 40); R = np.setdiff1d(np.arange(G.n), I); K = (diags(np.ones(G.n)) - liso(G)).tocsr()[I]; b = np.zeros((len(I), X.shape[1])) if dobra is None else dobra[I]; X = X.copy()
    X[I] = splu((K[:, I].T @ K[:, I] + diags(w[I] * .2 + 1e-7)).tocsc()).solve(K[:, I].T @ (b - K[:, R] @ X[R]) + .2 * w[I, None] * X[I]); return X


def tece(G, C):
    """The net on the loom: hung, let go round the thumb's root like a cloth, laid, evened. Gives the points and their places along the limbs."""
    M = G.aneis; X, S, H = pendura(G, C, True); T = triangulos(G); solto = np.zeros(G.n)
    for r in range(1, G.nf + 1): solto[M['mao', r]] = (.1, .2, .5, .7, .8, .8, .8, .8, .6, .3)[r - 1]
    for i, k in enumerate((.8, .8, .5, .25)): solto[M['polegar', i]] = k
    for i, k in ((4, .5), (5, .3)): solto[M['polegar', i][8:12]] = k
    for i in range(G.m): solto[M['ante', i]] = .3
    X = acomoda(G, C, X, T, solto, 20); return X, S, T


def pesos(G):
    """How much each point of the hand goes with the thumb's first bone: all of it past the thumb's root, nothing past the first finger's bone and at the wrist, and in between what a stretched skin does."""
    M = G.aneis; w = np.full(G.n, 40.); u = np.zeros((G.n, 1)); NP = 2 * NC
    for i in range(2, 4 + len(POLEGAR)): u[M['polegar', i]] = 1
    u[M['ponta', 0]] = 1; w[M['polegar', 0]] = 0; w[M['polegar', 1]] = 0; u[M['polegar', 1]] = 1
    for r in range(3, 10): l = M['mao', r]; w[[l[c] for c in (0, 1, 2, 3, NP - 1, NP - 2, NP - 3, NP - 4, NP - 5, NP - 6, NP - 7)]] = 0
    w[G.mortos] = 0; return np.clip(prega(G, u, w)[:, 0], 0, 1)


# ---- the web between the thumb and the first finger is one sheet of skin in every gesture. Carried by the bones its points crowded into the pit of a thumb that closes, and the net had a dark notch there, in the
# very hand that lies on his arm: so they go by their place on the sheet — how far along its edge, how far over the back of the hand (+) or the palm (-)
DORSO = 4.                                                                       # how round the sheet's edge is (mm)


def folha(C):
    """The sheet in this gesture: its edge from the thumb to the finger (mm along it), a line 4 mm within, and the ways out through the edge, out through the back, and along."""
    from scipy.ndimage import gaussian_filter1d as gau
    T = C.teia(); x = np.linspace(0, 1, 121); L = np.stack([np.interp(x, np.linspace(0, 1, 21), T[:21, k]) for k in range(3)], 1); ao = nrm(np.gradient(L, axis=0)); w = L - T[21, :3]; w = nrm(w - ao * (w * ao).sum(1, keepdims=True)); v = np.cross(w, ao); v *= np.sign(v @ C.B.R[2])[:, None]
    w, v = nrm(gau(w, 6, axis=0, mode='nearest')), nrm(gau(v, 6, axis=0, mode='nearest')); return np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))], L - DORSO * w, w, v, ao


def desdobra(X, fl):
    """Points to places on the sheet, and whether they are near it."""
    s, O, w, v, ao = fl; a = X[:, None] - O[None]; l = np.linalg.norm(a, axis=2); i = (l + 2 * np.abs((a * ao).sum(-1))).argmin(1); q = a[np.arange(len(X)), i]; x, y, z = (q * w[i]).sum(1), (q * v[i]).sum(1), (q * ao[i]).sum(1)
    d = np.where(x > 0, DORSO * np.abs(np.arctan2(y, x)), DORSO * math.pi / 2 + np.maximum(-x, 0)); return np.stack([s[i] + z * ((i == 0) | (i == len(s) - 1)), d * np.where(y < 0, -1, 1)], 1), (l.min(1) < 15) & (np.abs(z) < 6)


def dobra(Q, fl, C):
    """Places on the sheet to points of the skin."""
    s, O, w, v, _ = fl; em = lambda A: np.stack([np.interp(Q[:, 0], s, A[:, k]) for k in range(3)], 1); o, W, V = em(O), nrm(em(w)), nrm(em(v)); d = np.abs(Q[:, 1]); a = np.minimum(d / DORSO, math.pi / 2)[:, None]; P = o - W * np.maximum(d - DORSO * math.pi / 2, 0)[:, None]; U = W * np.cos(a) + V * np.sin(a) * np.sign(Q[:, 1:]); r = C.raio(P, U, 25.); return P + U * r[:, None], (r > .2) & (r < 25)


def leva(G, A, XA, C, S):
    """The net of the loom's arm (A) carried to a gesture (C): the fingers, the wrist, the forearm and the elbow hung again on the bones, that are clear in every gesture; the hand and the thumb's root taken there by the bones they
    lie on, as skin goes, and laid down."""
    B, M = C.B, G.aneis; C.poe(); X, S, H = pendura(G, C); T = triangulos(G); w = pesos(G)
    vai = lambda p, i: (p - A.O[i, :3] - A.ori) @ A.O[i, 3:12].reshape(3, 3).T @ B.O[i, 3:12].reshape(3, 3) + B.O[i, :3] + B.ori
    ids = np.array([i for r in range(1, 10) for i in M['mao', r]] + [i for k in range(6) for i in M['polegar', k]] + G.mortos); p = XA[ids]; o = (p - A.ori) @ A.osso(MAO)[1].T; xs = np.array([(A.osso(4 * f)[0] + A.osso(4 * f)[1][1] * A.osso(4 * f)[2] * .6) @ A.osso(MAO)[1][0] for f in range(1, 5)])
    u = np.interp(-o[:, 0], -xs, [0, 1, 2, 3]); Y = np.zeros_like(p)
    for f in range(4): Y += vai(p, 4 * (f + 1)) * np.clip(1 - np.abs(u - f), 0, 1)[:, None]
    q = np.clip((S[ids] - .85) / .3, 0, 1) * np.isin(ids, M['polegar', 4] + M['polegar', 5]); Y = Y + (vai(p, 0) - Y) * w[ids, None]; X[ids] = Y + (vai(p, 1) - Y) * q[:, None]; solto = np.zeros(G.n)
    for r in range(3, G.nf + 1): solto[M['mao', r]] = (.2, .4, .5, .5, .5, .5, .5, .3)[r - 3]
    for i, k in enumerate((.5, .5, .4, .25)): solto[M['polegar', i]] = k
    for i, k in ((4, .4), (5, .25)): solto[M['polegar', i][8:12]] = k
    for i in range(G.m): solto[M['ante', i]] = .6 if len(ANTEB) <= i < len(ANTEB) + len(COTOV) else .3 if i < len(ANTEB) else .2
    e = np.full(G.n, 40.)
    for i in range(len(ANTEB), len(ANTEB) + len(COTOV)): e[M['ante', i]] = .5
    # the web, between the thumb's own ring and the first finger's own row, that the bones give; the skin round it follows like a cloth; the two rings of the thumb that lie by it are the web's too on that side
    fa = folha(Pele(A)); fc = folha(C.poe()); Q, perto = desdobra(XA, fa); lado = (6, 7, 8, 9, 10, 11, 0, 1); beira = [M['polegar', 6][j] for j in (7, 8, 9, 10, 11, 0)] + [M['polegar', 7][j] for j in (8, 9, 10, 11)]; pontas = M['polegar', 6][9:11], [M['mao', 2][0], M['mao', 2][-1]]
    k = [i for i, d in zip(beira, C.d(X[beira])) if -8 < d < 12]; X[k] = C.pousa(X[k], 8)[0]; Z = X.copy(); Z[pontas[1]] = C.pousa(Z[pontas[1]], 8)[0]; (a0, a1), (b0, b1) = [[desdobra(Y_[p], f)[0][:, 0].mean() for p in pontas] for Y_, f in ((XA, fa), (Z, fc))]; Q[:, 0] = b0 + (Q[:, 0] - a0) * (b1 - b0) / (a1 - a0)
    na = np.zeros(G.n, bool); na[[M['mao', r][j] for r in range(3, 7) for j in (0, 1, 2, 3, -1, -2, -3, -4)] + [M['polegar', r][j] for r in range(6) for j in lado]] = True; na[G.mortos] = False; na &= perto & (np.abs(Q[:, 1]) < 5.5) & (Q[:, 0] > min(b0, b1) - 2) & (Q[:, 0] < max(b0, b1) + 2); i = np.flatnonzero(na)
    Q[:, 1] *= .55 + .45 * sst(3., 11., np.abs(Q[:, 1])); P, ok = dobra(Q[i], fc, C); fixo = i[ok]; X[fixo] = P[ok]; viz = G.viz(); um = ((viz @ na.astype(float)) > 0) & ~na; dois = ((viz @ (um | na).astype(float)) > 0) & ~na & ~um; mexe = np.isin(np.arange(G.n), ids) & ~np.isin(np.arange(G.n), M['mao', 1])
    e[um & mexe] = .1; e[dois & mexe] = .6; e[i[~ok]] = 0; e[beira] = 2.; solto[fixo] = np.minimum(solto[fixo], .3); solto[[p for p in [M['mao', r][j] for r in (3, 4) for j in (0, -1)] + [M['polegar', r][j] for r in range(6) for j in (9, 10)] if na[p]]] = .08; solto[beira] = .3
    X = prega(G, X, e); X[fixo] = P[ok]; return acomoda(G, C, X, T, solto, 8, beira + [M['polegar', r][j] for r in (4, 5) for j in lado]), S, T


def acomoda(G, C, X, T, solto, voltas, soltos=()):
    """Laid on the skin and evened there: each free point goes toward the middle of its neighbours without leaving the skin. A point of a finger that lies inside its neighbour's flesh stays there, hidden (`soltos`: the thumb's by the web, that never do)."""
    M = G.aneis; preso = np.zeros(G.n, bool)
    for f in range(5):
        for i in range(4 if f == 0 else 1, 14): preso[M['polegar' if f == 0 else 'dedo', *(() if f == 0 else (f,)), i]] = True
        preso[M['ponta', f]] = True
    preso[list(soltos)] = False
    vivo = np.ones(G.n, bool); vivo[G.mortos] = False; W = liso(G); X = X.copy(); d = C.d(X)
    # (a point of a ring that stands just under its own skin — the root of the little finger, that the bones draw too thin — goes out the way it looks: left there, it took for hidden all the triangles round it, in full sight)
    N = ml.normais(X, T); k = np.flatnonzero(vivo & preso & (d < -.7)); r = C.raio(X[k], N[k], 6.); P = X[k] + N[k] * r[:, None]; o = (r > 0) & (r < 5.5); o[o] = (C.pousa(P[o], 2)[1] * N[k][o]).sum(1) > .8; X[k[o]] = P[o]; d[k[o]] = 0
    i = np.flatnonzero(vivo & np.where(preso, (d > -1.2) & (d < 12), np.abs(d) < 30)); X[i] = C.pousa(X[i], 8)[0]; m = vivo & (solto > 0)
    for it in range(voltas): N = ml.normais(X, T); D = (W @ X - X) * solto[:, None]; D -= N * (D * N).sum(1, keepdims=True); X[m] += D[m]; X[m] = C.pousa(X[m], 3)[0]
    # (a knot left in the deep crease of a closed thumb: its points go toward their neighbours until every triangle looks out)
    X[G.mortos] = X[M['mao', 4][0]]; A = G.viz(); onde = np.flatnonzero(m[T].any(1))
    for it in range(14):
        c, l = avessos(X, T[onde], C); mau = T[onde][(c < .1) & (C.d(X[T[onde]].mean(1)) > -.8)]
        if not len(mau): break
        z = np.zeros(G.n); z[mau.ravel()] = 1; z = np.where(z > 0, 1, .5 * (A @ z > 0)) * m; i = np.flatnonzero(z); X[i] = C.pousa((X + (W @ X - X) * (.7 * z)[:, None])[i], 4)[0]
    return X


def avessos(X, T, C):
    """Triangles that look into the flesh: each one's own way against the skin's at its middle."""
    p = X[T].mean(1); n = nrm(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])); q, g = C.pousa(p, 3); return (n * g).sum(1), np.linalg.norm(q - p, axis=1)


# ------------------------------------------------------------------ laid flat: the uv, once for the four ------------------------------------------------------------------
# ---- laid flat, as a glove is cut: the back, with the sides of the fingers; and the palm, with the inside of the arm


def pecas(G):
    """The points that belong whole to the first piece; and to which piece each quad and each triangle goes (0 the back, 1 the palm)."""
    c = np.zeros(G.n, bool); M = G.aneis
    for f in range(1, 5): c[[M['dedo', f, i][k] for i in range(1, 14) for k in (9, 0, 1, 2, 3, 4, 5)]] = True
    for i in range(4 + len(POLEGAR)): c[M['polegar', i][3:11]] = True
    for f in range(5): c[M['ponta', f]] = True
    for r in range(G.nf + 1): l = M['mao', r]; c[l[:NC + 1] + l[-1:]] = True
    c[[M['mao', 0][2 * NC - 1 - 4 * k] for k in range(5)]] = True
    for i in range(G.m): l = M['ante', i]; c[l[:13] + l[23:]] = True
    return (~c[np.array(G.q)].all(1)).astype(int), (~c[np.array(G.t)].all(1)).astype(int)


def costura(G):
    """The net in wedges, a wedge being a point of one piece: the quads, the triangles, each wedge's point, each wedge's piece."""
    zq, zt = pecas(G); onde, dono, peca = {}, [], []
    def w(p, z):
        if (p, z) not in onde: onde[p, z] = len(dono); dono.append(p); peca.append(z)
        return onde[p, z]
    Q = [[w(p, z) for p in q] for q, z in zip(G.q, zq)]; T = [[w(p, z) for p in t] for t, z in zip(G.t, zt)]; return np.array(Q), np.array(T), np.array(dono), np.array(peca)


def mede_rede(G):
    """What each point is, that the painter and the levels ask: which finger (0 none, 1 the thumb … 5 the little one), its place along it (1, 2, 3: the joints), how much it is of the palm's side
    (0 the back … 1 the palm), how near the back of a joint; how dense the picture is to be there."""
    M = G.aneis; dedo, ao, palma, no, dens = np.zeros(G.n, int), np.zeros(G.n), np.full(G.n, .5), np.zeros(G.n), np.full(G.n, 1.12)
    def anel(ids, f, s, ang):
        ids = np.array(ids); dedo[ids] = f + 1; ao[ids] = s; palma[ids] = sst(.35, -.45, np.sin(np.radians(ang))); no[ids] = max(math.exp(-((s - j) / l) ** 2) for j, l in ((1, .20), (2, .22)) if f or j < 3) * sst(-.1, .5, np.sin(np.radians(ang))); dens[ids] = 1.25
    for f in range(1, 5):
        for i, s in enumerate(ANEIS): anel(M['dedo', f, i + 1], f, s, 18 + 36. * np.arange(10))
        anel(M['ponta', f], f, 3., np.zeros(3))
    for i, s in enumerate((.35, .55, .75, .92) + POLEGAR): anel(M['polegar', i], 0, s, TEIA_ANG + 30. * (np.arange(12) - 9.5))
    anel(M['ponta', 0], 0, 3., np.zeros(3)); dedo[[p for i in range(3) for p in M['polegar', i]]] = 0
    for r in range(G.nf + 1):
        l = M['mao', r]; a = (np.arange(2 * NC) + .5) * 180 / NC; palma[l] = sst(.25, -.35, np.sin(np.radians(a)))
        if r <= 3: no[l] = np.maximum(no[l], np.r_[[max(math.exp(-((c - 4 * f - 1.9) / 1.25) ** 2) for f in range(4)) for c in range(NC)], np.zeros(NC)] * (.55, 1., .7, .15)[r])
        if r >= 7: dens[l] = (1.05, 1., .92, .86)[r - 7]
    alem = [-999.] * len(ANTEB) + list(COTOV + BRACOS)
    for i in range(G.m): l = M['ante', i]; a = (np.arange(NA) + .5) * 360 / NA; palma[l] = sst(.35, -.45, np.sin(np.radians(a))); dens[l] = .80 if i < 2 else .74 if alem[i] < -20 else .70 if alem[i] < 20 else .50 if alem[i] < 60 else .30
    W = liso(G); d = dens.copy()
    for _ in range(4): d = .5 * d + .5 * (W @ d)
    return dict(dedo=dedo, ao=ao, palma=palma, no=no, dens=d)


def arruma(U, T, peca, r=1024, folga=5, voltas=260):
    """The two pieces twice over in the square, one pair an arm: turned any way, each put where it fits against the others (their pictures of 256, one slid over the rest); the square is made to feel bigger and bigger until no throw fits.
    A set of throws from one seed: the same pieces always lie in the same way."""
    from scipy.fft import rfft2, irfft2
    from scipy.ndimage import binary_dilation
    m = 256; rng = np.random.default_rng(5); ang = np.radians(np.arange(0, 360, 15)); P, C = [], []
    for z in (0, 1): u = U[peca == z] * [1, -1]; P.append(u - (u.min(0) + u.max(0)) / 2); novo = np.full(len(U), -1); novo[peca == z] = np.arange(len(u)); C.append(novo[T[peca[T[:, 0]] == z]])
    gira = lambda u, a: u @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    def formas(k):
        S = {}
        for z in (0, 1):
            for i, a in enumerate(ang):
                q = gira(P[z], a) * k; lo = q.min(0); n = np.ceil((q - lo).max(0) * m).astype(int) + 2
                if (n > m).any(): continue
                A = binary_dilation(ml.tinta(q - lo + 1 / m, C[z], m * 4)[0].reshape(m, 4, m, 4).any((1, 3)), np.ones((3, 3)), max(1, round(folga * m / r) - 1)).astype(F32); S[z, i] = (A, n, lo, np.conj(rfft2(A, (2 * m, 2 * m))))
        return S
    def tenta(S):
        O = np.zeros((m, m), F32); L = []
        for z in rng.permutation([0, 0, 1, 1]):
            ks = [i for q, i in S if q == z]
            if not ks: return None
            i = int(rng.choice(ks)); A, n, lo, FA = S[z, i]; y, x = np.nonzero(irfft2(rfft2(O, (2 * m, 2 * m)) * FA)[:m - n[1] + 1, :m - n[0] + 1] < .5)
            if not len(y): return None
            g = rng.normal(size=2); j = np.argmin(g[0] * x + g[1] * y) if rng.random() < .75 else np.argmin(x + y); O[y[j]:, x[j]:] += A[:m - y[j], :m - x[j]]; L.append((int(z), ang[i], np.array([x[j], y[j]]) / m + 1 / m - lo))
        return L
    k = .80 / max(np.ptp(p, axis=0).max() for p in P); bom = None
    while True:
        S = formas(k); ok = None
        for _ in range(voltas):
            ok = tenta(S)
            if ok: break
        if ok: bom = (k, ok); k *= 1.025
        elif bom: break
        else: k *= .95
    k, L = bom; saida = [np.zeros((len(U), 2)), np.zeros((len(U), 2))]; visto = {0: 0, 1: 0}
    for z, a, o in L: saida[visto[z]][peca == z] = gira(P[z], a) * k + o; visto[z] += 1
    return saida, k


def uv_dos_bracos(G, X, r, conta=print):
    """The uv, once for everybody: unfolded from the arm on the loom. Gives the triangles' wedges later cut from (Q, T3), the point and the piece of each wedge, and the uv of the right arm and of the left."""
    Q, T3, dono, peca = costura(G); T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]], T3]); m = mede_rede(G); U = np.zeros((len(dono), 2)); Y = X @ np.eye(3)
    for z in (0, 1):
        ids = np.flatnonzero(peca == z); novo = np.full(len(dono), -1); novo[ids] = np.arange(len(ids)); t = novo[T[peca[T[:, 0]] == z]]; d = m['dens'][dono[ids]]; u, sv, vir = ml.desdobra(Y[dono[ids]], t, d, 110, .3 + d ** 2)
        an = sv[:, 0] / np.maximum(sv[:, 1], 1e-6); conta('  pele %d: %d cunhas, viradas %d, torta p50 p95 p99 max %s, tamanho p5 p95 %s' % (z, len(ids), vir, np.round(np.percentile(an, [50, 95, 99, 100]), 2), np.round(np.percentile(np.sqrt(sv[:, 0] * sv[:, 1]), [5, 95]), 2)))
        p = u - u.mean(0); h = Y[dono[ids], 1] - Y[dono[ids], 1].mean(); g = np.linalg.lstsq(p, h, rcond=None)[0]; a = math.atan2(g[0], g[1]); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); U[ids] = p @ R.T
    Us, k = arruma(U, T, peca, r); n = sum(ml.tinta(u, T, r)[0].sum() for u in Us); junto = np.logical_and(*[ml.tinta(u, T, r)[0].reshape(-1) for u in Us]).sum()
    ar = sum(np.abs(np.linalg.det(np.stack([u[T[:, 1]] - u[T[:, 0]], u[T[:, 2]] - u[T[:, 0]]], 1))).sum() / 2 for u in Us); conta('  o quadrado: %.1f%% cheio, %.2f pontos por mm na palma da mão; braço sobre braço %d; pele sobre pele %.2f%%' % (100 * ar, k * r * 1.12, junto, 100 * (1 - n / (ar * r * r)))); return Q, T3, dono, peca, Us


# ------------------------------------------------------------------ triangles and levels ------------------------------------------------------------------
NIVEIS = (1000, 350)


def niveis(G, T, dono, U, XS, escondido):
    """The coarser levels, chosen for the four arms at once (malha.c, reduz); past the elbow they end 64 mm up the arm, where the sleeve, that comes down to 45, has them well inside."""
    M = G.aneis; m = mede_rede(G); L = len(ANTEB) + len(COTOV); fim = np.zeros(G.n, bool); fim[[p for i in range(L + 1, G.m) for p in M['ante', i]]] = True; T0 = T[~fim[dono[T]].any(1)]
    peso = np.ones(G.n, F32); peso[m['dedo'] > 0] = 1.6; peso *= 1 + 1.2 * m['no']; peso[escondido] = .05
    for f in range(5): peso[M['ponta', f]] = 3; peso[M['dedo', f, 13] if f else M['polegar', 13]] = 2
    for i in range(len(ANTEB) + sum(y < 8 for y in COTOV), G.m): peso[M['ante', i]] = .5
    V = np.ascontiguousarray(np.stack(XS), F32); f = np.ascontiguousarray(dono[T0].astype(np.int32)); w = np.ascontiguousarray(T0.astype(np.int32)); alvo = np.array(NIVEIS, np.int64); S = np.zeros((sum(NIVEIS) + 64, 3), np.int32); SN = np.zeros(2, np.int64); trava = np.zeros(G.n, np.uint8)
    k = ml.cb.lib().reduz(_p(V), _l(len(XS)), _l(G.n), _p(np.ascontiguousarray(U * 1024, F32)), _p(f), _p(w), _l(len(T0)), _p(peso), _p(trava), _p(alvo), _l(2), _p(S), _p(SN))
    if k != 2: raise SystemExit('bracos.py: os níveis pararam no meio (%d, %s)' % (k, SN))
    return [T, S[:SN[0]].copy(), S[SN[0]:SN[0] + SN[1]].copy()]


# ------------------------------------------------------------------ the net against the clay, and one skin against another ------------------------------------------------------------------
def recolhe(G, X):
    """Under the sleeve (its edge is 45 mm above the elbow) the arm draws in, so that at no level and in no gesture does skin come through cloth."""
    X = X.copy(); n = G.m - len(BRACOS)
    for i, k in ((n, .035), (n + 1, .16), (n + 2, .28)): p = G.aneis['ante', i]; c = X[p].mean(0); X[p] = c + (X[p] - c) * (1 - k)
    return X


def escondidos(G, C, X):
    """The points no one sees: those of a finger inside its neighbour's flesh."""
    return C.d(X) < -.7


def encosta(G, C, X, T, esc, voltas=5, conta=print):
    """The flat triangles as near the round skin as they can be: each point goes a hair out or in, by what its triangles are short of."""
    b = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (1, 1, 0), (0, 1, 1), (1, 0, 1)], float); b /= b.sum(1, keepdims=True); M = G.aneis; lim = np.full(G.n, .5); X0 = X.copy(); m = mede_rede(G); lim[m['dedo'] > 0] = .4
    lim[esc] = 0; lim[G.mortos] = 0; N0 = ml.normais(X, T); f = T[~esc[T].any(1)]; ac = np.zeros(G.n)
    for it in range(voltas):
        p = np.einsum('bk,tkc->tbc', b, X[f]).reshape(-1, 3); n = nrm(np.einsum('bk,tkc->tbc', b, N0[f])).reshape(-1, 3); q, g, ok = C.prumo(p, n, 1.8); d = ((q - p) * n).sum(1) * ok * ((g * n).sum(1) > .2); d = np.clip(d, -1., 1.).reshape(len(f), -1)
        if it in (0, voltas - 1): conta('  a rede longe da pele (mm): p50 %.3f p95 %.3f p99 %.3f' % tuple(np.percentile(np.abs(d), [50, 95, 99])))
        if it == voltas - 1: return X
        ar = np.linalg.norm(np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]), axis=1); s, w = np.zeros(G.n), np.zeros(G.n) + 1e-9
        for k in range(3): np.add.at(s, f[:, k], (d * b[:, k] ** 2).sum(1) * ar); np.add.at(w, f[:, k], (b[:, k] ** 2).sum() * ar)
        ac = np.clip(ac + 1.1 * s / w, -lim, lim); X = X0 + N0 * ac[:, None]


def miudos(P, lado=9.):
    """The same flats in small triangles, none longer than this: each cut across its longest side, again and again."""
    while True:
        l = np.linalg.norm(P - np.roll(P, -1, 1), axis=2); m = l.max(1) > lado
        if not m.any(): return P
        Q, k = P[m], l[m].argmax(1); r = np.arange(len(Q)); a, b, c = Q[r, k], Q[r, (k + 1) % 3], Q[r, (k + 2) % 3]; h = (a + b) / 2; P = np.concatenate([P[~m], np.stack([a, h, c], 1), np.stack([h, b, c], 1)])


def perto_de(P, V, F, k=24):
    """The nearest place of a mesh to each point, and how far (mm; negative inside, by the way out of the nearest triangle). It is looked for among the nearest middles, so the long flats go in pieces first
    (the wall of the mug is one flat from foot to lip: his hand was said to be five millimetres off it, and lay on it)."""
    from scipy.spatial import cKDTree
    a, b, c = np.moveaxis(miudos(V[F]), 1, 0); n = nrm(np.cross(b - a, c - a)); arv = cKDTree((a + b + c) / 3); _, j = arv.query(P, k=min(k, len(a))); m, r = len(P), j.shape[1]; p = np.repeat(P, r, 0); j = j.ravel(); A, B, C_ = a[j], b[j], c[j]
    ab, ac, ap = B - A, C_ - A, p - A; d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1); bp = p - B; d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1); cp = p - C_; d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1); va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    e = lambda x: np.where(np.abs(x) < 1e-12, 1e-12, x); den = 1 / e(va + vb + vc); v, w = vb * den, vc * den
    for cond, vv, ww in (((vc <= 0) & (d1 >= 0) & (d3 <= 0), d1 / e(d1 - d3), 0 * v), ((vb <= 0) & (d2 >= 0) & (d6 <= 0), 0 * v, d2 / e(d2 - d6)), ((va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0), 1 - (d4 - d3) / e((d4 - d3) + (d5 - d6)), (d4 - d3) / e((d4 - d3) + (d5 - d6))), ((d1 <= 0) & (d2 <= 0), 0 * v, 0 * v), ((d3 >= 0) & (d4 <= d3), 0 * v + 1, 0 * v), ((d6 >= 0) & (d5 <= d6), 0 * v, 0 * v + 1)): v, w = np.where(cond, vv, v), np.where(cond, ww, w)
    q = A + ab * v[:, None] + ac * w[:, None]; l = np.linalg.norm(p - q, axis=1).reshape(m, r); i = l.argmin(1) + np.arange(m) * r; s = ((p[i] - q[i]) * n[j[i]]).sum(1); return q[i], np.where(s < 0, -1, 1) * l.min(1), n[j[i]]


def toca(X, T, C, outra, V, F, voltas=26, conta=print, nome=''):
    """Where the clay says two skins touch, the two NETS touch. A flat triangle on a round finger lies inside it and a flat one on a mug inside the mug: laid by its corners alone the hand floated half a
    millimetre off what it holds. So each triangle that lies by the other skin is measured at forty-five places, in the clay and in the nets, and its corners go in or out until the gap of the nets is the clay's —
    pressed a tenth of a millimetre in, as flesh is, for a gap lets the light through and a hair's depth is never seen. C: this skin; outra(p): how far a place is from the other's clay; V, F: the other's net."""
    X = X.copy(); f = T[(np.abs(outra(X)) < 6.)[T].any(1)]; b = np.array([(a, c, 8 - a - c) for a in range(9) for c in range(9 - a)], float) / 8; N = ml.normais(X, T); N[~np.isfinite(N).all(1)] = (0, 1, 0); no = lambda v: np.einsum('bk,tkc->tbc', b, v[f]).reshape(-1, 3)
    C.poe(); q, _, ok = C.prumo(no(X), nrm(no(N)), 2.2); h = np.where(ok, outra(q), 9.).reshape(len(f), -1); alvo, peso = np.maximum(h, -.12), sst(1.4, .5, h); i = np.unique(f); ac = np.zeros(len(X)); folga = lambda: perto_de(no(X), V, F)[1].reshape(len(f), -1)
    for it in range(voltas):
        g = folga(); r = (g - alvo) * peso; fundo = np.minimum(g + .22, 0); r = np.where(fundo < 0, np.minimum(r, 1.5 * fundo), r); w = b[None] ** 2 * (peso + 8. * np.minimum(-fundo, 1.5) + .02)[..., None]; s, t = np.zeros(len(X)), np.zeros(len(X)) + 1e-9
        for k in range(3): np.add.at(s, f[:, k], (r * w[..., k]).sum(1)); np.add.at(t, f[:, k], w[..., k].sum(1))
        novo = np.clip(ac - .9 * s / t, -1.1, 3.); X[i] += perto_de(X[i], V, F)[2] * (novo - ac)[i, None]; ac = novo
    g = folga(); m = np.abs(h) < .25; conta('  %s: %d lugares se tocam no barro; ali a folga das malhas p5 %.2f p50 %.2f p95 %.2f p99 %.2f mm, a mais de meio milímetro %.1f%%; o mais fundo em toda a mão %.2f' % (nome, m.sum(), *np.percentile(g[m], [5, 50, 95, 99]), 100 * (np.abs(g[m]) > .5).mean(), g.min())); return X


# ------------------------------------------------------------------ what the field knows, written on the uv ------------------------------------------------------------------
VEIAS, CORDAS, PALMA = ('v1', 'v2', 'v2b'), ('tendao1', 'tendao2', 'tendao3', 'tendao4', 'longo', 'curto', 'palmar', 'flexor'), ('vida', 'cabeca', 'coracao', 'meio', 'punho1', 'punho2')


def direcoes(n=220): D = np.array([[math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)] for y, a in ((1 - 2 * (i + .5) / n, 2.399963 * i) for i in range(n))]); return np.ascontiguousarray(D[D[:, 1] > -.95], F32)


def ceu(V, Fq, P, N, folga=.7, res=1300):
    """How much of the sky each point sees over a mesh."""
    a, b = P.min(0), P.max(0); c = (a + b) / 2; O = np.zeros(len(P), F32); D = direcoes(); V, P, N = [np.ascontiguousarray(x, F32) for x in (V, P, N)]; ml.cb.lib().ceu(_p(V), _l(len(V)), _p(np.ascontiguousarray(Fq, np.int32)), _l(len(Fq)), _p(P), _p(N), _l(len(P)), _p(D), _l(len(D)), _l(res), _p(np.ascontiguousarray(c, F32)), _f(float(np.linalg.norm(b - a) / 2 + 6)), _f(folga), _p(O)); return O


def fina(C, X, N, T, n=3):
    """The near net cut finer and laid on the skin: what the sky is measured with."""
    g = [(i, j) for i in range(n + 1) for j in range(n + 1 - i)]; onde = {q: k for k, q in enumerate(g)}; w = np.array([(n - i - j, i, j) for i, j in g]) / n; p = np.einsum('gk,tkc->tgc', w, X[T]).reshape(-1, 3); m = nrm(np.einsum('gk,tkc->tgc', w, N[T]).reshape(-1, 3))
    f = [(onde[i, j], onde[i + 1, j], onde[i, j + 1]) for i in range(n) for j in range(n - i)] + [(onde[i + 1, j], onde[i + 1, j + 1], onde[i, j + 1]) for i in range(n) for j in range(n - i - 1)]; return C.prumo(p, m, 2.2)[0], (np.array(f)[None] + (np.arange(len(T)) * len(g))[:, None, None]).reshape(-1, 3)


def assa(G, C, X, N, tan, T, dono, U, esc, r, junto=None, conta=print):
    """One arm's pictures, straight from the field (in the left arm's frame, where the field lives): a dict of r × r pictures, and where they are of this arm. junto: the skins and the things that stand by it (V, F), for the sky."""
    from scipy.ndimage import gaussian_filter as gau, map_coordinates
    from scipy.spatial import cKDTree
    # (a triangle with a buried corner is hidden only where there is no skin beside it: the rest of it is seen, and wants its relief and its sky)
    k, tr, w = ml.tinta(U, T, r); f = dono[T[tr]]; fc = T[tr]; de = lambda v: (v[f] * (w if v.ndim == 1 else w[..., None])).sum(1); p, nn = de(X), nrm(de(N)); q, g, ok = C.prumo(p, nn, 1.); fundo = esc[f].any(1) & ~(ok & ((g * nn).sum(1) > .3)); m = np.flatnonzero(~ok & ~fundo)
    # (in the crook of the elbow and in the creases of a closed hand the flat triangles bridge a fold: there the way to the skin may be long; and where it finds nothing, the nearest skin)
    if len(m): a, b, o = C.prumo(p[m], nn[m], 6.); o &= (b * nn[m]).sum(1) > .1; q[m[o]], g[m[o]], ok[m[o]] = a[o], b[o], True; m = np.flatnonzero(~ok & ~fundo)
    if len(m): a, b = C.pousa(p[m], 5, .16); o = (np.linalg.norm(a - p[m], axis=1) < 1.2) & ((b * nn[m]).sum(1) > 0); q[m[o]], g[m[o]], ok[m[o]] = a[o], nrm(b[o]), True
    frouxo = ~ok | ((g * nn).sum(1) < .12) | fundo; q[frouxo] = p[frouxo]; g[frouxo] = nn[frouxo]; cheio = k.reshape(r, r); im = {}
    def poe(v, tipo=F32): A = np.zeros((r * r,) + v.shape[1:], tipo); A[k] = v; return ml.alarga(A.reshape((r, r) + v.shape[1:]), cheio)
    # the relief in the very axes three.js will rebuild; where the net speaks for the skin it dies in a feather
    t = nrm((tan[fc, :3] * w[..., None]).sum(1)); b = nrm((np.cross(N[f], tan[fc, :3]) * tan[fc, 3:] * w[..., None]).sum(1)); rel = nrm(np.linalg.solve(np.stack([t, b, nn], 2), g[..., None])[..., 0]); rel[:, 2] = np.maximum(rel[:, 2], .12); R = poe(nrm(rel).astype(F32)); W = np.clip(1.7 * gau(poe(frouxo.astype(F32)), 2.2), 0, 1)[..., None]; im['relevo'] = ml.nrm(R * (1 - W) + np.array([0, 0, 1], F32) * W).astype(F32)
    im['lugar'], im['normal'] = poe(q.astype(F32)), poe(g.astype(F32)); d = ((q - p) * nn).sum(1); conta('  longe do campo (mm): p50 %.3f p95 %.3f p99 %.3f max %.2f; sem chão %.2f%%; de través (graus entre a malha e a pele) p50 %.1f p95 %.1f p99 %.1f' % (*np.percentile(np.abs(d[~frouxo]), [50, 95, 99, 100]), 100 * (frouxo & ~fundo).mean(), *np.degrees(np.arccos(np.clip(np.percentile((g * nn).sum(1)[~frouxo], [50, 5, 1]), -1, 1)))))
    # the slow numbers at half the size
    h = r // 2; s = np.zeros(r * r, bool); s.reshape(r, r)[::2, ::2] = True; s = s[k]; o = C.medidas(q[s], g[s]); o[~np.isfinite(o)] = 0; o[:, 0] = np.clip(o[:, 0], -1.5, 1.5); o[:, 2] = np.clip(o[:, 2], .3, 45); V, Fq = fina(C, X, N, dono[T]); a, b = (q + np.maximum(-d, 0)[:, None] * nn)[s], nrm(g + .35 * nn)[s]; so = ceu(V, Fq, a, b); com = so
    if junto: Vs, Fs, n = [V], [Fq], len(V); [(Vs.append(v), Fs.append(e + sum(len(x) for x in Vs[:-1]))) for v, e in junto]; com = ceu(np.concatenate(Vs), np.concatenate(Fs), a, b)
    meio = cheio[::2, ::2]; ruim = (frouxo & ~fundo)[s] | (o[:, 2] < .8)
    def dobro(v): A = np.zeros((h * h, v.shape[1]), F32); km = meio.ravel().copy(); A[km] = v; onde = np.flatnonzero(km); km[onde[ruim]] = False; A = ml.alarga(A.reshape(h, h, -1), km.reshape(h, h)); x = np.arange(r) / 2.; y, x = np.meshgrid(x, x, indexing='ij'); return [map_coordinates(A[..., i], [y, x], order=1, mode='nearest') for i in range(A.shape[2])]
    im['curva'], im['cavo'], im['esp'], im['ceu_so'], im['ceu'] = dobro(np.c_[o, so, com])
    # what each point is: hard (zona) and soft
    B, W_ = C.B, C.B.ori; md = mede_rede(G); y = (q - W_) @ B.R[1]; mat = C.mat(q); palma, no = de(md['palma']), de(md['no']); dd = md['dedo'][f]; dedo = np.where(dd[:, 0] == dd[:, 1], dd[:, 0], np.where(dd[:, 2] > 0, dd[:, 2], np.maximum(dd[:, 0], dd[:, 1]))); ao = de(md['ao'])
    veia = np.zeros(len(q)); pv, av = [], []
    for (c, n_, a_, w_, *_), n in zip(B.prontas, B.nomes):
        if n in VEIAS: x = np.linspace(0, len(c) - 1, 12 * len(c)); i = np.arange(len(c)); pv.append(np.stack([np.interp(x, i, c[:, j]) for j in range(3)], 1) + W_); av.append(np.c_[np.interp(x, i, a_) / max(a_.max(), 1e-6), np.interp(x, i, w_)])
    if pv: pv, av = np.concatenate(pv), np.concatenate(av); l, i = cKDTree(pv).query(q, distance_upper_bound=9.); v = np.isfinite(l); veia[v] = np.clip(av[i[v], 0], 0, 1) * np.exp(-(l[v] / (1.5 * av[i[v], 1])) ** 2)
    mao_ = y > -5; z = np.where(mao_, np.where(palma > .5, 10, 11), 0); z[mao_ & (no > .5) & (palma < .5)] = 12; z[(veia > .5) & (palma < .6)] = 13; z[mat == 1] = 8; z[mat == 2] = 9; z[fundo] = 0; im['zona'] = poe(z.astype(np.uint8), np.uint8); im['dedo'] = poe(np.where(mao_, dedo, 0).astype(np.uint8), np.uint8)
    im['palma'], im['no'], im['veia'], im['ao_longo'] = [poe(v.astype(F32)) for v in (palma, no, veia, ao)]; unhas = []
    for f_ in range(5):
        u = (mat > 0) & (dedo == f_ + 1)
        if u.sum() < 30: continue
        e = B.osso(4 * f_ + (3 if f_ else 2))[1]; c, n = q[u].mean(0), nrm(g[u].mean(0)); a = nrm(e[1] - n * (e[1] @ n)); l = np.cross(a, n); x, y_ = (q[u] - c) @ l, (q[u] - c) @ a; unhas.append(dict(dedo=f_ + 1, c=c, n=n, ao=a, meia_largura=float(np.percentile(np.abs(x), 98)), da_raiz=float(-np.percentile(y_, 1)), da_ponta=float(np.percentile(y_, 99))))
    return im, cheio, unhas


def junta(ims, cheios):
    """The two arms' pictures in one: each point from the arm whose skin is nearest."""
    from scipy.ndimage import distance_transform_edt as dte
    a, b = [dte(~c) for c in cheios]; q = a <= b; return {k: np.where(q[..., None] if ims[0][k].ndim > 2 else q, ims[0][k], ims[1][k]).astype(ims[0][k].dtype) for k in ims[0]}, np.where(q, 0, 1).astype(np.uint8)


# ------------------------------------------------------------------ the lines and the packs ------------------------------------------------------------------
def linhas(G, C, X, lado, unhas, toca_=None):
    """What other hands follow, in metres of the person's own frame, the right arm on the right: the joints, the nails, the veins, the cords, the creases, where the arm is cut, where it touches."""
    B = C.B; e = ESP if lado == 'd' else 1; o = lambda i, y: B.no(i, 0, y, 0) + B.ori; P = lambda p: np.round(np.asarray(p, float) * e / 1000, 5).tolist(); D = lambda v: np.round(np.asarray(v, float) * e, 4).tolist()
    r = dict(gesto=B.nome, lado=lado, juntas=dict(ombro=P(B.S), cotovelo=P(B.E), pulso=P(B.W), dedos=[P([o(4 * f + j, 0) for j in ((0, 1, 2) if f == 0 else (0, 1, 2, 3))] + [o(4 * f + (3 if f else 2), 1)]) for f in range(5)]), mao=dict(para_o_polegar=D(B.R[0]), para_os_dedos=D(B.R[1]), para_as_costas=D(B.R[2])),
             unhas=[dict(dedo=u['dedo'], c=P(u['c']), n=D(u['n']), ao=D(u['ao']), **{k: round(u[k] / 1000, 5) for k in ('meia_largura', 'da_raiz', 'da_ponta')}) for u in unhas], corte=dict(p=P(X[G.aneis['ante', G.m - 1]]), n=D(nrm(B.S - B.E))))
    for grupo, nomes in (('veias', VEIAS), ('cordas', CORDAS), ('vincos', PALMA)): r[grupo] = [dict(nome=n, p=P(c + B.ori), n=D(v), altura=np.round(a / 1000, 6).tolist(), largura=np.round(w / 1000, 6).tolist()) for (c, v, a, w, *_), n in zip(B.prontas, B.nomes) if n in nomes]
    if toca_ is not None: r['toca'] = toca_
    return r


def no_mundo(X, N, tan, lado):
    """From the left arm's frame to the game's (metres): a right arm goes back through the mirror, and with it the way its uv turns."""
    if lado == 'e': return X / 1000, N, tan
    return X * ESP / 1000, N * ESP, tan * [-1, 1, 1, -1]


def ceu_leve(ceu):
    """The sky each place of the arms sees past the other hand and the mug, as a small grey picture: the shade in which two skins touch."""
    a = ceu.astype(np.float16).astype(F32); n = a.shape[0] // 2; return ml.png(np.round(255 * np.clip(a.reshape(n, 2, n, 2).mean((1, 3)), 0, 1)).astype(np.uint8))


def pacote(nome, V, U, N, tan, zw, niv, faixas, relevo, bracos_, extra=None):
    """In the head's own format (malha.pacote): the same reader opens it. bracos: which points are whose; faixas: at each level, where each arm's triangles begin and how many numbers they are."""
    lo, hi = V.min(0), V.max(0); b = ml.b64
    d = dict(nv=len(V), caixa=[round(float(v), 7) for v in (*lo, *hi)], v=b(np.round((V - lo) / (hi - lo) * 65535).astype('<u2')), uv=b(np.round(np.clip(U, 0, 1) * 65535).astype('<u2')), n=b(np.round(N * 32767).astype('<i2')), t=b(np.round(tan * 32767).astype('<i2')), zona=b(zw.astype('u1')), niveis=[dict(i=b(n.astype('<u4').ravel()), n=len(n), bracos=f) for n, f in zip(niv, faixas)], formas={}, bracos=bracos_)
    if relevo is not None: d['relevo'] = ml.png(np.round((relevo * .5 + .5) * 255).astype(np.uint8))
    d.update(extra or {}); return ('window.__GP.pacote(%s, %s);\n' % (json.dumps(nome), json.dumps(d))).encode()


# ------------------------------------------------------------------ all of it ------------------------------------------------------------------
def rede(pasta, guarda, caneca, conta=print):
    """The net on the two looms and on the four gestures, its uv, its triangles and its levels: made once for everybody, kept in PASTA/gaiola-braco.npz under a seal of the sculpture and of this file's first half (its heading apart: a word there is not another net)."""
    selo = hashlib.sha1((_le('mao.py') + _le('mao.c') + _le('bracos.c') + _le('bracos.py').split('# ------------------------------------------------------------------ the net against the clay')[0].split('# ------------------------------------------------------------------ an arm in its gesture')[1]).encode()).hexdigest()[:12]; arq = os.path.join(pasta, 'gaiola-braco.npz'); G = Gaiola(); nomes = [n for q in DE for n in DE[q]]; Cs = {n: Pele(posto(n, guarda, caneca, conta)) for n in nomes}
    if os.path.exists(arq) and (z := np.load(arq))['selo'] == selo: conta('a rede: a de antes,', arq); return G, Cs, {k: z[k] for k in z.files}
    conta('a rede: %(pontos)d pontos, %(quadros)d quadros, %(triangulos)d triângulos, %(dobrados)d dobrados, %(abertos)d fios abertos (só o corte do braço)' % G.confere()); g = dict(selo=selo); teares = []
    for q in DE:
        A = tear(mao.pessoa('um' if q == 'pai' else 'dois')); XA, S, _ = tece(G, Pele(A)); teares.append(XA)
        for n in DE[q]: g['X_' + n] = leva(G, A, XA, Cs[n], S)[0]; conta('  %s: na pele' % n)
    k = np.linalg.norm(teares[1][G.aneis['ante', 0]].mean(0) - teares[1][G.aneis['mao', 0]].mean(0)) / np.linalg.norm(teares[0][G.aneis['ante', 0]].mean(0) - teares[0][G.aneis['mao', 0]].mean(0)); g['X0'] = (teares[0] * k + teares[1]) / 2
    Q, T3, dono, peca, Us = uv_dos_bracos(G, g['X0'], 1024, conta); XS = [g['X_' + n] for n in nomes]; esc = np.all([escondidos(G, Cs[n].poe(), g['X_' + n]) for n in nomes], axis=0); T = np.concatenate([ml.triangula(Q, dono, XS), T3]).astype(np.int32); niv = niveis(G, T, dono, Us[0], XS, esc); conta('  os níveis: ' + ', '.join(str(len(n)) for n in niv))
    g.update(dono=dono, peca=peca, U0=Us[0], U1=Us[1], niv0=niv[0], niv1=niv[1], niv2=niv[2]); os.makedirs(pasta, exist_ok=True); np.savez_compressed(arq[:-4] + '.tmp.npz', **g); os.replace(arq[:-4] + '.tmp.npz', arq); return G, Cs, g


# ------------------------------------------------------------------ the mug ------------------------------------------------------------------
PERFIL = ((-48.4, 0), (-48.4, 25.8), (-50, 28.2), (-50, 31.8), (-47.6, 34.4), (-42, 36.1), (46, 41.15), (54.6, 41.45), (57.6, 40.2), (57.4, 38.2), (53, 36.9), (-34, 31.3), (-41, 26), (-42.3, 0))      # (height, radius): from the middle of its foot, up the wall, over the lip, down to the middle of its floor
PERTO = (30, PERFIL, 19, 8)                                                     # the near one: sides, profile, and the handle's pieces along and round (the walls are straight: what they spare goes to the bow of the handle)
EIXO_X = 58.                                                                    # its axis, in its own frame (+y up, the handle toward -x)


def torno(n, pf, secoes, lados, r=512):
    """The game's own mug — its height, its slope, its handle — turned round on a wheel where that one is cut in flats. Gives points, triangles, each wedge's point, the uv, and of each wedge which part it is (0 wall, 1 foot, 2 floor, 3 handle)."""
    P, dono, uv, parte, T = [], [], [], [], []; pf = np.array(pf, float); k = r / (2 * math.pi * 41.45)
    def c(p, u, q): dono.append(p); uv.append(u); parte.append(q); return len(dono) - 1
    th = 2 * math.pi * np.arange(n) / n; base = []
    for y, a in pf: base.append(len(P)); P.extend([(EIXO_X, y, 0.)] if a == 0 else [(EIXO_X + a * math.cos(t), y, a * math.sin(t)) for t in th])
    pe = max(i for i in range(len(pf)) if pf[i, 0] == -50); chao = len(pf) - 2; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pf[pe:chao + 1], axis=0), axis=1))] * k / r
    faixa = [[c(base[i] + j % n, (j / n, s[i - pe] + 2.5 / r), 0) for j in range(n + 1)] for i in range(pe, chao + 1)]
    for a, b in zip(faixa[:-1], faixa[1:]): T += [t for j in range(n) for t in ((a[j], b[j], b[j + 1]), (a[j], b[j + 1], a[j + 1]))]
    def disco(meio, aneis, cx, cy, e, q, sg):
        m = c(base[meio], (cx, cy), q); A = [[c(base[i] + j, (cx + sg * pf[i, 1] * math.cos(th[j]) * e, cy + pf[i, 1] * math.sin(th[j]) * e), q) for j in range(n)] for i in aneis]
        for j in range(n): T.append((m, A[0][j], A[0][(j + 1) % n]) if sg > 0 else (m, A[0][(j + 1) % n], A[0][j]))
        for a, b in zip(A[:-1], A[1:]): T.extend(t for j in range(n) for t in ((a[j], b[j], b[(j + 1) % n]), (a[j], b[(j + 1) % n], a[(j + 1) % n])))
    y0 = s[-1] + 5 / r; alto = 1 - y0 - 3 / r; e = alto / 2 / 32.; disco(0, range(1, pe + 1), .455, y0 + alto / 2, e, 1, 1); disco(len(pf) - 1, [chao], .61, y0 + alto / 2, e, 2, -1)
    # the handle: a strap of clay pulled by a wet hand, with the way of the thumb down its back, broader where it is pressed on the wall
    f = np.radians(np.linspace(78, 284, secoes)); q = 2 * math.pi * np.arange(lados) / lados; A = []
    for i, a in enumerate(f):
        o = np.array([19 + 22.5 * math.cos(a), 4 + 34 * math.sin(a)]); fora = nrm(np.array([math.cos(a) / 22.5, math.sin(a) / 34])); u = 11 * i / (secoes - 1); g = max(0, 1 - u / 2.2) + .8 * max(0, 1 - (11 - u) / 2.2); A.append(len(P))
        for w in q: c_, s_ = math.cos(w), math.sin(w); m = lambda v: math.copysign(abs(v) ** .8, v); d = m(c_) * (5.3 + 1.1 * g) - (.9 if c_ > .99 else 0); P.append((o[0] + fora[0] * d, o[1] + fora[1] * d, m(s_) * (6.3 + 2.2 * g)))
    la, lb = .02, .37; tiras = [[c(A[i] + j % lados, (la + (lb - la) * i / (secoes - 1), y0 + 1 / r + (alto - 2 / r) * j / lados), 3) for j in range(lados + 1)] for i in range(secoes)]
    for a, b in zip(tiras[:-1], tiras[1:]): T += [t for j in range(lados) for t in ((a[j], b[j], b[j + 1]), (a[j], b[j + 1], a[j + 1]))]
    P, T, dono = np.array(P, float), np.array(T), np.array(dono); f = dono[T]; parte = np.array(parte)
    for q in range(4):  # (each part turned to look out of its clay)
        m = parte[T[:, 0]] == q; a, b, c_ = (P[f[m][:, i]] for i in range(3)); cen = (a + b + c_) / 3; nn = np.cross(b - a, c_ - a); eixo = np.c_[np.full(len(cen), EIXO_X), cen[:, 1], np.zeros(len(cen))]
        if q == 1: v = nn[:, 1] < 0
        elif q == 2: v = nn[:, 1] > 0
        elif q == 0: fora = nn * (cen - eixo); y = (T[m] < (faixa[7 if len(pf) > 12 else len(faixa) // 2][0])).any(1); v = np.where(y, fora.sum(1) > 0, fora.sum(1) < 0)
        else: a_ = np.arctan2((cen[:, 1] - 4) / 34, (cen[:, 0] - 19) / 22.5); o = np.c_[19 + 22.5 * np.cos(a_), 4 + 34 * np.sin(a_), np.zeros(len(cen))]; v = (nn * (cen - o)).sum(1) > 0
        if v.mean() < .5: i = np.flatnonzero(m); T[i] = T[i][:, ::-1]
    return P, T, dono, np.array(uv), parte


def ruido(r, passo, semente, roda=True):
    """A soft cloud, -1 to 1, that closes on itself round the wheel."""
    from scipy.ndimage import gaussian_filter
    a = gaussian_filter(np.random.default_rng(semente).standard_normal((r, r)), passo, mode=('nearest', 'wrap' if roda else 'nearest')); return np.clip(a / (2.2 * a.std()), -1, 1)


def pinta_caneca(P, N, T, dono, U, parte, vizinhos, r=512):
    """Its three pictures: the colour, the relief, and sky and roughness. Dark slip over buff clay: dipped by the foot and drawn out, it ran down in three places; worn off the lip where he drinks; the fire of the kiln left a cloud on one side."""
    from scipy.ndimage import gaussian_filter as gau
    k, tr, w = ml.tinta(U, T, r); f = dono[T[tr]]; p = np.zeros((r * r, 3)); p[k] = (P[f] * w[..., None]).sum(1); n = np.zeros((r * r, 3)); n[k] = nrm((N[f] * w[..., None]).sum(1)); q = np.full(r * r, -1); q[k] = parte[T[tr][:, 0]]; cheio = k.reshape(r, r); p, n = [ml.alarga(x.reshape(r, r, 3).astype(F32), cheio) for x in (p, n)]; q = ml.alarga(q.reshape(r, r).astype(F32), cheio).round()
    x, y, z = p[..., 0] - EIXO_X, p[..., 1], p[..., 2]; a = np.arctan2(z, x); R = np.hypot(x, z); dentro = (q == 2) | ((q == 0) & ((n[..., 0] * x + n[..., 2] * z) < 0) & (y < 57)); fora = ~dentro; lin = lambda c: np.array([(v / 255) ** 2.2 for v in c]); gr = lambda d, l: np.exp(-(d / l) ** 2)
    n1, n2, n3, n4 = ruido(r, 26, 1), ruido(r, 9, 2), ruido(r, 2.6, 3), ruido(r, (1.0, 7), 4)
    borda = -21 + 3.2 * np.sin(a + .6) + 1.7 * np.sin(2 * a + 2.1) + 1.2 * n2; d_ = lambda t: (a - t + math.pi) % (2 * math.pi) - math.pi
    for t, l, e in ((.55, 11, 2.3), (2.35, 6, 1.9), (-1.15, 15, 2.6)): u = np.abs(d_(t)) * R / e; borda = borda - l * np.sqrt(np.clip(1 - u ** 2, 0, 1)) * (u < 1) - .22 * l * gr(u, 2.1)      # (where it ran)
    agua = np.where(fora & (q != 1) & (q != 3), sst(-.6, .6, y - borda), np.where(q == 1, 0., 1.)); bebe = .22 + .78 * gr(d_(1.75), .75); beico = sst(5.5, .5, np.abs(y - 58.6) + 1.6 * n2 + .8 * n3) * (q == 0); gasto = np.clip(beico * bebe * 1.15 + .35 * gr(y - 57, 9) * bebe * sst(-.1, .7, n2) * (q == 0), 0, 1); quina = sst(.35, .9, n[..., 0] * -1) * (q == 3)
    h = .085 * np.sin(2 * math.pi * y / 5.2 + 1.1 * np.sin(a) + .7 * n1) * (q == 0) * (.55 + .45 * n1) + .014 * n4 * (q == 0) + .06 * n2; sulcos = sum(gr(y - c, .55) for c in (41.5, 38.9)) + .8 * gr(y + 6.5, .5); h = h - .42 * sulcos * fora * (q == 0) + .16 * agua * (1 - gasto) * fora + .10 * gr(y - borda - 1.0, 1.1) * fora * (q == 0) + .03 * n3 * (1 - .7 * agua)
    lascas = np.zeros((r, r))
    for t, l in ((1.9, 2.4), (-2.5, 1.5)): lascas = np.maximum(lascas, sst(1., .62, np.hypot(d_(t) * R, (y - 57.4) * 1.25) / l + .25 * n3) * (q == 0) * (y > 52))
    h = h - .5 * lascas; crua = np.maximum(1 - agua, lascas); fina = np.clip(.34 * n1 + .16 * n2 + .20 + .26 * sst(-10, 56, y) * fora - .30 * gr(y - borda - 2.2, 3.2) * fora + 1.1 * gasto + .5 * quina + .035 * n4 * (q == 0), 0, 1);  # (thin by the lip, where it drained away; dark where it gathered)
    nuvem = sst(.95, .1, np.abs(d_(-.5)) / 1.1 + .35 * n1) * sst(34, -22, y) * fora
    escura, media, barro_ = lin((58, 43, 37)), lin((112, 66, 45)), lin((181, 143, 108)); c = escura + (media - escura) * fina[..., None]; c = c * (1 - .28 * sulcos * fora * (q == 0))[..., None]; b = barro_ * (1 + .10 * n2 + .07 * n3)[..., None]; b = b * (1 - .55 * nuvem * (1 + .4 * n2))[..., None]
    pintas = np.random.default_rng(7); m = np.zeros((r, r)); i = pintas.integers(0, r, (260, 2)); m[i[:, 0], i[:, 1]] = pintas.uniform(-1, 1, 260); m = gau(m, .8, mode=('nearest', 'wrap')); m = m / np.abs(m).max(); b = b * np.exp(1.3 * np.minimum(m, 0) + .5 * np.maximum(m, 0))[..., None]
    c = c + (b - c) * np.maximum(crua, .55 * gasto)[..., None]; c = c * (1 - .45 * dentro * sst(30, 10, y) - .18 * dentro)[..., None]                           # (inside, what he drinks has left its colour)
    aspera = np.clip(.47 + .10 * n2 + .05 * n3 + .22 * gasto + .10 * fina + .37 * crua + .1 * nuvem - .08 * gr(y - borda - 1, 1.2) * (1 - crua), .3, .95)
    mm = np.where(q == 0, 2 * math.pi * np.maximum(R, 8) / r, 64. / (.13 * r)); mv = np.where(q == 0, 2 * math.pi * 41.45 / r, 64. / (.13 * r)); mm, mv = np.where(q == 3, 105. / (.35 * r), mm), np.where(q == 3, 38. / (.13 * r), mv); hx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mm); hy = np.gradient(h, axis=0) / mv; hx, hy = [np.where(gau((q != np.roll(q, 1, 0)).astype(float), 1) > .02, 0, v) for v in (hx, hy)]; rel = nrm(np.stack([-hx, -hy, np.ones_like(h)], -1))
    O = np.ones(r * r, F32); Vs, Fs, nv = [P], [dono[T]], len(P)
    for v, e in vizinhos: Vs.append(v); Fs.append(e + nv); nv += len(v)
    O[k] = ceu(np.concatenate(Vs), np.concatenate(Fs), p.reshape(-1, 3)[k] + .25 * n.reshape(-1, 3)[k], n.reshape(-1, 3)[k]); O = ml.alarga(O.reshape(r, r), cheio); srgb = lambda v: np.where(v <= .0031308, 12.92 * v, 1.055 * np.maximum(v, 1e-6) ** (1 / 2.4) - .055)
    oito = lambda v: np.round(np.clip(v, 0, 1) * 255).astype(np.uint8); return oito(srgb(c)), oito(rel * .5 + .5), oito(np.stack([O, aspera, np.zeros_like(O)], -1)), sst(.3, .7, crua)


def na_mao(arq, B):
    """Where the mug is in his hand: as the sculptor put it there (mao.mao_da_caneca), without closing the hand again. In the left arm's frame."""
    import inspect; p = inspect.signature(mao.mao_da_caneca).parameters; can = mao.Caneca(arq); return can.poe(B.W + np.array(p['C'].default, float) @ B.R, [0, 1., 0], np.array(p['alca'].default, float) @ B.R)


def faz_caneca(pasta, can, vizinhos, conta=print):
    """The mug's pack: about a thousand triangles, then three hundred, then a hundred; its three pictures of 512. vizinhos: the hand that holds it (points in his own frame, mm; triangles)."""
    V, N, tan, U, I, zona, n0, base = [], [], [], [], [], [], [], 0; perto = None; X = lambda P: (P @ can.R + can.c) * ESP; dir_ = lambda v: v @ can.R * ESP
    for n, pf, sec, lad in (PERTO, (16, [PERFIL[i] for i in (0, 3, 5, 6, 8, 10, 12, 13)], 7, 6), (10, [PERFIL[i] for i in (0, 3, 8, 12, 13)], 5, 4)):
        P, T, dono, uv, parte = torno(n, pf, sec, lad); nn = ml.normais(P, dono[T]); t = ml.tangentes(P, nn, T, dono, uv); perto = perto or (P, nn, T, dono, uv, parte); V.append(X(P[dono])); N.append(dir_(nn[dono])); tan.append(np.c_[dir_(t[:, :3]), t[:, 3]]); U.append(uv); I.append(T + base); zona.append(np.zeros(len(dono), np.uint8)); base += len(dono); n0.append(len(T))
    volta = lambda v: (v * ESP - can.c) @ can.R.T; cor, rel, orm, _ = pinta_caneca(*perto, [(volta(v), f) for v, f in vizinhos]); V, N, tan, U = [np.concatenate(x) for x in (V, N, tan, U)]
    ml.grava(os.path.join(pasta, 'caneca.js'), pacote('caneca', V / 1000, U, N, tan, np.concatenate(zona), I, [[[0, 3 * len(i)]] for i in I], None, [], dict(relevo=ml.png(rel), cor=ml.png(cor), orm=ml.png(orm), centro=np.round(X(np.array([[EIXO_X, 4., 0]]))[0] / 1000, 5).tolist(), eixo=np.round(dir_(np.array([0, 1., 0])), 4).tolist(), alca=np.round(dir_(np.array([-1., 0, 0])), 4).tolist(), raio=.0415, altura=[-.054, .0538])))
    conta('  a caneca: %s triângulos, por nível' % ', '.join(map(str, n0))); return cor, rel, orm


def so_caneca(pasta, guarda, caneca, conta=print):
    """The mug alone, made again in the hand already cut (seconds, where the arms take minutes)."""
    z = np.load(os.path.join(pasta, 'assado-braco-pai.npz')); v, f = z['v'] + np.array([0, 1700, 0]), z['f']; faz_caneca(pasta, na_mao(caneca, posto('caneca', guarda or pasta, caneca, conta)), [(v[:len(v) // 2].astype(float), f[:len(f) // 2])], conta)


# ------------------------------------------------------------------ all of it, baked and written ------------------------------------------------------------------
def faz(pasta, quem=tuple(DE), guarda=None, caneca=None, px=1024, conta=print):
    t0 = time.time(); os.makedirs(pasta, exist_ok=True); relogio = lambda s: conta('%5.0f s (%.0f de processador)  %s' % (time.time() - t0, time.process_time(), s)); G, Cs, g = rede(pasta, guarda or pasta, caneca, conta); relogio('a rede'); dono, niv, Us = g['dono'].astype(int), [g['niv%d' % i] for i in range(3)], (g['U0'], g['U1']); T = niv[0]; F = dono[T]; nomes = [n for q in DE for n in DE[q]]; X, esc = {}, {}
    # the near net on each skin; then one skin on another, and his on the mug
    for n in nomes: C = Cs[n].poe(); esc[n] = escondidos(G, C, g['X_' + n]); conta(' ' + n); X[n] = recolhe(G, encosta(G, C, g['X_' + n], F, esc[n], conta=conta))
    can = na_mao(caneca, Cs['caneca'].B); P, Tc, dc, *_ = torno(*PERTO); Mv, Mf = P @ can.R + can.c, dc[Tc][:, ::-1]; X['caneca'] = toca(X['caneca'], F, Cs['caneca'], can.longe, Mv, Mf, conta=conta, nome='a mão dele na caneca')
    vai, vem = lambda p: mao.do_mundo(mao.ao_mundo(p * ESP, 'dois'), 'um'), lambda p: mao.do_mundo(mao.ao_mundo(p, 'um'), 'dois') * ESP; braco = lambda p: Cs['dado'].poe().d(vai(p)); longe = braco(X['pousada']); X['pousada'] = toca(X['pousada'], F, Cs['pousada'], braco, vem(X['dado']), F[:, ::-1], conta=conta, nome='a mão dela no braço dele'); relogio('o que se toca')
    junto = dict(caneca=[(Mv, Mf)], dado=[(vai(X['pousada']), F)], pousada=[(vem(X['dado']), F)], solto=[]); toque = np.abs(longe) < .4; pal = vai(X['pousada'])[toque] / 1000; tocam = dict(caneca=dict(o_que='caneca', centro=np.round((np.array([EIXO_X, 4, 0]) @ can.R + can.c) * ESP / 1000, 5).tolist(), eixo=np.round(can.R[1] * ESP, 4).tolist(), alca=np.round(-can.R[0] * ESP, 4).tolist()), dado=dict(o_que='a mão dela', centro=np.round(pal.mean(0), 5).tolist(), raio=round(float(np.linalg.norm(pal - pal.mean(0), axis=1).max()), 5)))
    tocam['pousada'] = dict(o_que='o braço dele', centro=np.round(X['pousada'][toque].mean(0) * ESP / 1000, 5).tolist(), raio=tocam['dado']['raio'])
    for q in quem:
        ims, cheios, L, pts = [], [], {}, []
        for i, n in enumerate(DE[q]):
            lado = 'de'[i]; C = Cs[n].poe(); N = ml.normais(X[n], F); N[~np.isfinite(N).all(1)] = (0, 1, 0); tan = ml.tangentes(X[n], N, T, dono, Us[i]); conta(' %s (%s)' % (n, q)); im, ch, unhas = assa(G, C, X[n], N, tan, T, dono, Us[i], esc[n], px, junto[n], conta)
            for k, t_ in enumerate(niv[1:], 1): f = dono[t_]; m = ~esc[n][f].any(1); p = X[n][f[m]].mean(1); nn = nrm(N[f[m]].mean(1)); a, _, o = C.prumo(p, nn, 7.); conta('  o nível %d longe da pele (mm): p50 %.2f p95 %.2f p99 %.2f' % (k, *np.percentile(np.linalg.norm(a - p, axis=1)[o], [50, 95, 99])))
            v, nn, t = no_mundo(X[n][dono], N[dono], tan, lado); e = ESP if lado == 'd' else np.ones(3); im['lugar'] = (im['lugar'] * e - [0, 1700, 0]).astype(F32); im['normal'] = (im['normal'] * e).astype(F32); ims.append(im); cheios.append(ch); pts.append((v, nn, t)); L[lado] = linhas(G, C, X[n], lado, unhas, tocam.get(n)); relogio('%s: os assados' % n)
        im, qual = junta(ims, cheios); V, N, tan, U = [np.concatenate([a, b]) for a, b in ((pts[0][0], pts[1][0]), (pts[0][1], pts[1][1]), (pts[0][2], pts[1][2]), Us)]; nv = len(dono); I = [np.concatenate([t[:, ::-1], t + nv]) for t in niv]; faixas = [[[0, 3 * len(t)], [3 * len(t), 3 * len(t)]] for t in niv]
        zw = im['zona'][np.clip((U[:, 1] * px).astype(int), 0, px - 1), np.clip((U[:, 0] * px).astype(int), 0, px - 1)]; quais = [dict(lado='de'[i], gesto=n, pontos=[i * nv, nv], juntas={k: L['de'[i]]['juntas'][k] for k in ('ombro', 'cotovelo', 'pulso')}) for i, n in enumerate(DE[q])]; ml.grava(os.path.join(pasta, 'bracos-%s.js' % q), pacote('bracos:' + q, V, U, N, tan, zw, I, faixas, im['relevo'], quais, dict(ceu=ceu_leve(im['ceu']))))
        L['unidade'] = 'metros, no quadro da pessoa (os olhos a 1,700); d o braço direito, e o esquerdo; os dedos do polegar (1) ao mindinho (5)'; ml.grava(os.path.join(pasta, 'linhas-braco-%s.json' % q), json.dumps(L, ensure_ascii=False).encode()); cheia = ('lugar', 'normal', 'relevo'); inteira = ('zona', 'dedo'); a = os.path.join(pasta, 'assado-braco-%s' % q)
        np.savez_compressed(a + '.tmp.npz', braco=qual, **{k: v if k in cheia + inteira else v.astype(np.float16) for k, v in im.items()}, v=(V * 1000 - [0, 1700, 0]).astype(F32), n=N.astype(F32), f=I[0].astype(np.int32), uv=U.astype(F32), t=tan.astype(F32)); os.replace(a + '.tmp.npz', a + '.npz'); relogio('%s: pronto, %s triângulos por nível' % (q, ', '.join(str(len(i)) for i in I)))
    if 'pai' in quem: faz_caneca(pasta, can, [(X['caneca'] * ESP, F[:, ::-1])], conta); relogio('a caneca')


if __name__ == '__main__':
    a = sys.argv[1:]; opc = {k: v for k, v in (x.split('=', 1) for x in a if '=' in x)}
    if opc.get('so') == 'caneca': so_caneca(a[0], opc.get('guarda'), opc.get('caneca')); sys.exit()
    faz(a[0], tuple(x for x in a[1:] if x in DE) or tuple(DE), opc.get('guarda'), opc.get('caneca') or sys.exit('bracos.py: caneca=ARQUIVO.npz, a caneca do jogo (empacota.py)'), int(opc.get('px', 1024)))
