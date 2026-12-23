# malha: from the sculpture (cabeca.py: a solid field) to the mesh the game draws. ONE cage of quads for every person — the corner of the lid is
# the same vertex in him and in her —, woven once on a quiet head (the master between the man and the woman), carried to each by the lines of the
# face, laid on the field, and dressed with what the field knows: the relief, the sky, the hollows, the curvature, the flesh, the zones.
#   python arte/gente/malha.py PASTA [pai] [filha] [px=1024] [so=malha|assa]       writes PASTA/pele-<quem>.js, assado-<quem>.npz, linhas-<quem>.json
# In here everything is in millimetres of the world, the origin between the eyes; the packs go out in the game's frame (metres, the eyes at 1.700).
import ctypes, json, math, os, sys, time
import numpy as np
from scipy.sparse import coo_matrix, csr_matrix, diags, vstack
from scipy.sparse.linalg import splu, factorized
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import cabeca as cb
from cabeca import _p, _l, _f, F32, nrm
QUEM = {'pai': 'um', 'filha': 'dois'}

# ------------------------------------------------------------------ the field, with the skin alone ------------------------------------------------------------------
def _remenda():
    """The sculpture's own text, with four doors in it (each found, or said out loud): no cloth, no globe, the bent frame, and the bowl of the ear closed."""
    s = cb.FONTE
    def troca(a, b, falta=True):
        nonlocal s
        if s.count(a) != 1:
            if falta: raise SystemExit('malha.py: o cabeca.c mudou e uma porta não achou o seu lugar: ' + a)
            return False
        s = s.replace(a, b); return True
    troca('typedef float F;', 'typedef float F;\nstatic int SO_PELE = 0, SEM_GLOBO = 0; static F *DOBRA = 0;')
    troca('d = smin(d, gl, .35f);', 'if (!SEM_GLOBO) d = smin(d, gl, .35f);')
    troca('int m; F d = pele(x, y, z, o, &m, &ox);', 'if (DOBRA) { DOBRA[0] = x; DOBRA[1] = y; DOBRA[2] = z; return 0; }\n  int m; F d = pele(x, y, z, o, &m, &ox);')
    troca('if (y < -122) {', 'if (!SO_PELE && y < -122) {')
    # (the ear of the first clay is pierced: a bowl of cartilage two millimetres thick behind the hollow. A clay whose ear is mended keeps its own)
    troca('d = smax(d, -o, 2.0f); o = smin(o, elip(v + 6.5f, u + 5.f, w + 4.f, 3.4f, 4.2f, 7.f), 1.5f);',
          'd = smin(d, smax(o - 2.4f, w - 1.5f, 2.f), 2.5f); d = smax(d, -o, 2.0f); { F ca = elip(v + 6.5f, u + 5.f, w + 4.f, 3.4f, 4.2f, 7.f); d = smax(d, -ca, 1.5f); o = smin(o, ca, 1.5f); }', falta=False)
    cb.FONTE = s + '\n' + open(os.path.join(AQUI, 'malha.c')).read(); cb._LIB = None
_remenda()


class Campo:
    """A person's skin: asked in millimetres of the world."""
    def __init__(s, H): s.H, s.P = H, H['P']; s.e = H['P']['escala']; s.poe()
    def poe(s): s.C = cb.Cabeca(s.H); cb.lib().modos(_l(1), _l(1)); return s
    def globo(s, sim): cb.lib().modos(_l(1), _l(0 if sim else 1))
    def d(s, p): p = np.ascontiguousarray(p, F32); d = np.zeros(len(p), F32); m = np.zeros(len(p), np.int32); cb.lib().campo(_p(p), _l(len(p)), _p(d), _p(m)); return d
    def pousa(s, p, voltas=6, h=.5): q = np.array(p, F32, order='C'); n = np.zeros_like(q); cb.lib().assenta(_p(q), _l(len(q)), _p(n), _l(voltas), _f(h)); return q.astype(float), n.astype(float)
    def dobra(s, p): p = np.ascontiguousarray(p, F32); o = np.zeros_like(p); cb.lib().dobra(_p(p), _l(len(p)), _p(o)); return o.astype(float)
    def mundo(s, q, voltas=9):
        """From the frame of the numbers to the world."""
        q = np.asarray(q, float); p = q * s.e
        for _ in range(voltas): p = p + (q - s.dobra(p)) * s.e
        return p
    def raio(s, p, u, ate=60., passo=.15, sinal=1): p, u = np.ascontiguousarray(p, F32), np.ascontiguousarray(np.broadcast_to(u, np.shape(p)), F32); t = np.zeros(len(p), F32); cb.lib().raios(_p(p), _p(u), _l(len(p)), _f(ate), _f(passo), _l(sinal), _p(t)); return t.astype(float)
    def T(s, nome, x): x = np.ascontiguousarray(np.atleast_1d(x), F32); y = np.zeros_like(x); cb.lib().tabela(_l(cb.TABS.index(nome)), _p(x), _l(len(x)), _p(y)); return y.astype(float)


sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# ------------------------------------------------------------------ the cage ------------------------------------------------------------------
# Half a head, column by column from the middle of the face (0) to the middle of the nape (H), row by row from under the collar (0) to the edge of the cap (J); in it
# the holes where the rings of the eye, the mouth, the nostril and the ear are set; over it the cap of the skull.
H, J, CAPF = 35, 68, 10
OLHO, BOCA, NARINA, ORELHA = (3, 17, 48, 58), (-9, 9, 22, 30), (1, 5, 34, 37), (23, 29, 36, 56)  # the holes: columns, rows
RO, RB, RN, RE = 12, 7, 3, 10  # how many rings each has
CAPL = (H - CAPF) - CAPF  # the depth of the cap


class Gaiola:
    """Names and numbers of the cage: at(('g', c, j)) the vertex; quads; zones; the rings, k by k."""
    def __init__(s):
        s.n, s.id, s.q, s.zq = 0, {}, [], []; s.nomes = []
        buraco = [(sg, h) for h in (OLHO, NARINA, ORELHA) for sg in (1, -1)] + [(1, BOCA)]
        def dentro(c, j):
            for sg, (a, b, lo, hi) in buraco:
                x = c if sg > 0 else -c - 1
                if a <= x < b and lo <= j < hi: return True
            return False
        zona = lambda j, c: 7 if j < 13 else 0
        for j in range(J):
            for c in range(-H, H):
                if not dentro(c, j): s.quad([s.at(('g', c, j)), s.at(('g', c + 1, j)), s.at(('g', c + 1, j + 1)), s.at(('g', c, j + 1))], zona(j, c))
        for q in range(CAPL):
            for p in range(2 * CAPF): s.quad([s.capa(p, q), s.capa(p + 1, q), s.capa(p + 1, q + 1), s.capa(p, q + 1)], 5)
        s.aneis = {}
        for sg in (1, -1):
            s.anel('olho', sg, OLHO, RO); s.anel('narina', sg, NARINA, RN); s.anel('orelha', sg, ORELHA, RE); s.tampa('narina', sg, NARINA); s.tampa('orelha', sg, ORELHA)
        s.anel('boca', 1, BOCA, RB); s.fecha_boca()
        s.F = np.array(s.q, np.int32); s.Z = np.array(s.zq, np.uint8); s.espelho = s._espelho()

    def at(s, k):
        if k[0] == 'g' and k[1] == -H: k = ('g', H, k[2])
        if k not in s.id: s.id[k] = s.n; s.n += 1; s.nomes.append(k)
        return s.id[k]
    def quad(s, q, z): s.q.append(q); s.zq.append(z)
    def capa(s, p, q):
        if q == 0: return s.at(('g', p - CAPF, J))
        if p == 2 * CAPF: return s.at(('g', CAPF + q, J))
        if p == 0: return s.at(('g', -CAPF - q, J))
        if q == CAPL: c = (H - CAPF) + (2 * CAPF - p) if p >= CAPF else -(H - CAPF) - p; return s.at(('g', c, J))
        return s.at(('c', p, q))
    def volta(s, b, sg):
        a, z, lo, hi = b; L = [(c, lo) for c in range(a, z)] + [(z, j) for j in range(lo, hi)] + [(c, hi) for c in range(z, a, -1)] + [(a, j) for j in range(hi, lo, -1)]; return [s.at(('g', sg * c, j)) for c, j in L]
    def anel(s, nome, sg, b, n):
        fora = s.volta(b, sg); m = len(fora); A = [fora]
        for r in range(1, n + 1): A.append([s.at((nome, sg, r, k)) for k in range(m)])
        for r in range(n):
            for k in range(m): q = [A[r][k], A[r][(k + 1) % m], A[r + 1][(k + 1) % m], A[r + 1][k]]; s.quad(q if sg > 0 else q[::-1], s.zona(nome, r, k))
        s.aneis[nome, sg] = np.array(A)
    def zona(s, nome, r, k): return dict(olho=0 if r < 8 else 2, boca=1 if r >= 3 else 0, narina=4 if r >= 1 else 0, orelha=6)[nome]
    def tampa(s, nome, sg, b):
        """The last ring closed by the same block of quads as its hole."""
        A = s.aneis[nome, sg][-1]; w, h = b[1] - b[0], b[3] - b[2]
        def g(i, j):
            if j == 0: return A[i]
            if i == w: return A[w + j]
            if j == h: return A[2 * w + h - i]
            if i == 0: return A[2 * w + 2 * h - j]
            return s.at((nome, sg, 'c', i, j))
        M = np.array([[g(i, j) for j in range(h + 1)] for i in range(w + 1)]); s.aneis[nome + '_c', sg] = M
        for i in range(w):
            for j in range(h): q = [M[i, j], M[i + 1, j], M[i + 1, j + 1], M[i, j + 1]]; s.quad(q if sg > 0 else q[::-1], 4 if nome == 'narina' else 6)
    def fecha_boca(s):
        A = s.aneis['boca', 1][-1]; m = len(A); half = m // 2; k0 = 48; L = [s.at(('boca', 'linha', i)) for i in range(1, half)]; baixo = [A[(k0 + i) % m] for i in range(half + 1)]; cima = [A[(k0 - i) % m] for i in range(half + 1)]
        s.quad([baixo[0], baixo[1], L[0], cima[1]], 1); s.quad([baixo[-2], baixo[-1], cima[-2], L[-1]], 1)
        for i in range(half - 2): s.quad([baixo[i + 1], baixo[i + 2], L[i + 1], L[i]], 1); s.quad([L[i], L[i + 1], cima[i + 2], cima[i + 1]], 1)
        s.aneis['linha', 1] = np.array(L)
    def _espelho(s):
        m = np.zeros(s.n, int)
        for k, i in s.id.items():
            if k[0] == 'g': o = ('g', -k[1], k[2])
            elif k[0] == 'c': o = ('c', 2 * CAPF - k[1], k[2])
            elif k[0] == 'boca': o = ('boca', 'linha', 26 - k[2]) if k[1] == 'linha' else ('boca', 1, k[2], (18 - k[3]) % 52)
            else: o = (k[0], -k[1]) + k[2:]
            m[i] = s.at(o)
        return m
    def viz(s):
        """The neighbours by the threads of the cage, a matrix of ones."""
        a = s.F.ravel(); b = np.roll(s.F, -1, 1).ravel(); A = coo_matrix((np.ones(2 * len(a)), (np.r_[a, b], np.r_[b, a])), shape=(s.n, s.n)).tocsr(); A.data[:] = 1; return A
    def g(s, c, j): return s.id['g', c if c != -H else H, j]


# ------------------------------------------------------------------ the lines of a face, from its own numbers ------------------------------------------------------------------
class Linhas:
    """Where the lines of this person run, in the frame of the numbers — the lids, the mouth, the nostrils, the ear — and from there in the world."""
    def __init__(s, C): s.C, s.P = C, C.P
    # the eye: k goes round the opening as the ring does — 0 the inner end of the lower side; 43 the inner corner, 19 the outer
    def olho(s, sg):
        C, P = s.C, s.P; R, g, ci, co = P['olho_r'], P['palpebra_e'], P['canto_i'], P['canto_o']; k = np.arange(48); u = ((k - 43) % 48) / 24.; baixo = u <= 1; t = np.where(baixo, u, 2 - u)  # t 0 inner corner … 1 outer
        s_ = .55 * t + .45 * (1 - np.cos(np.pi * t)) / 2; ex = -ci + (ci + co) * s_; dens = np.linspace(-ci, co, 400)
        yu = lambda x: C.T('palpebra_c', x) - sg * P['olho_desigual'] * sst(17, 8, np.abs(x)); yl = lambda x: C.T('palpebra_b', x)
        # (evenly along each lid, a little closer at the corners)
        def anda(f, s_): y = f(dens); a = np.r_[0, np.cumsum(np.hypot(np.diff(dens), np.diff(y)))]; return np.interp(s_ * a[-1], a, dens)
        ex = np.where(baixo, anda(yl, s_), anda(yu, s_)); yy = np.where(baixo, yl(ex), yu(ex)); meio = (yu(ex) + yl(ex)) / 2; canto = (t < 1e-6) | (t > 1 - 1e-6); yy = np.where(canto, meio, yy)
        # the way out of the opening, seen from the front: across the lid, turning to the side at the corners
        q = np.stack([ex, yy], 1); ta = np.roll(q, -1, 0) - np.roll(q, 1, 0); fora = np.stack([ta[:, 1], -ta[:, 0]], 1); fora /= np.maximum(np.linalg.norm(fora, axis=1, keepdims=True), 1e-9)
        for _ in range(2): fora = np.roll(fora, 1, 0) + 2 * fora + np.roll(fora, -1, 0); fora /= np.linalg.norm(fora, axis=1, keepdims=True)
        s.ex, s.t, s.baixo = ex, t, baixo; base = np.array([sg * P['olho_x'], sg * P['olho_torto'], P['olho_z']])
        def por(q, z): x, y = q[:, 0], q[:, 1]; return np.stack([base[0] + sg * x, base[1] + y + P['olho_inclina'] * x / 15.5, base[2] + z], 1)
        def casca(q, r): """The shell of the lid (r beyond the globe) over a place."""; x, y = q[:, 0], q[:, 1]; a, b = co + P['olho_canto'] + (r - g), R + r + .4 * r / g; return (R + r) * np.sqrt(np.maximum(1 - (x / a) ** 2 - (y / b) ** 2, .05)) - .12 * np.maximum(x, 0)
        s.por, s.casca = por, casca; return q, fora
    def vinco(s, sg):
        """How far over the upper lid (and under the lower) the crease (and the fold of the bag) runs, along the way out at each k."""
        C, P = s.C, s.P; yc = C.T('prega_y', s.ex) - .3 - C.T('palpebra_c', s.ex); return np.where(s.baixo, 7.5, yc)
    def boca(s):
        C, P = s.C, s.P; k = np.arange(52); u = ((k - 48) % 52) / 26.; baixo = u <= 1; v = np.where(baixo, u, 2 - u) * 2 - 1; t = np.sign(v) * (.72 * np.abs(v) + .28 * np.sin(np.abs(v) * np.pi / 2)); s.bt, s.bb = t, baixo; return t, baixo
    def boca_em(s, t, h, z=None):
        """A place of the mouth: t across (-1 … 1), h: 0 the line, 1 the border of the red above, -1 below."""
        P, T = s.P, s.C.T; sg = np.sign(t + 1e-9); a = np.abs(t); W = P['boca_l'] + sg * P['boca_torta']; ys = T('boca_meio', a) + P['boca_y'] + sg * P['boca_sobe'] * a; yu, yl = T('boca_cima', a) + P['boca_y'], T('boca_baixo', a) + P['boca_y']
        return np.stack([t * W, np.where(h >= 0, ys + (yu - ys) * h, ys + (yl - ys) * -h)], 1)
    def narina(s, sg):
        """The drop of the nostril: a place on it (f round, h down 0 … 1 up into the nose)."""
        P = s.P; c = np.array([P['narina_x'], P['nariz_sub_y'] - .4, P['nariz_sub_z'] + P['narina_z']]); ca, sa = math.cos(P['narina_giro']), math.sin(P['narina_giro'])
        def em(f, y, e=1.): u = P['narina_e'] * np.cos(f) * e; v = P['narina_l'] * np.sin(f) * e; q = np.stack([c[0] + (u * ca - v * sa), np.full(len(f), 0.) + c[1] + y - .10 * v, c[2] + (u * sa + v * ca)], 1); q[:, 0] += .22 * y; q[:, 0] *= sg; return q
        return em
    def orelha(s, sg):
        """From the ear's own frame (v back, u up, w out; millimetres of the ear) to the frame of the numbers."""
        P = s.P; S = P['orelha_t']; ab = P['orelha_abre'] + sg * .03; c1, s1, ct, st = math.cos(ab), math.sin(ab), math.cos(P['orelha_tomba']), math.sin(P['orelha_tomba'])
        def em(v, u, w):
            v, u, w = np.asarray(v) * S * P['orelha_l'], np.asarray(u) * S, np.asarray(w) * S; v1 = v * ct + u * st; py = -v * st + u * ct; v1 = v1 + 11 * S; px = w * c1 + v1 * s1; v0 = -w * s1 + v1 * c1; return np.stack([sg * (px + P['orelha_x']), py + P['orelha_y'] + sg * .8, -v0 + P['orelha_z']], -1)
        return em


def fecha(pts, m, x):
    """A closed smooth line through control points {k: (a, b)} of a ring of m."""
    from scipy.interpolate import CubicSpline
    ks = sorted(pts); q = np.array([pts[k] for k in ks] + [pts[ks[0]]], float); return CubicSpline(ks + [ks[0] + m], q, bc_type='periodic')(np.asarray(x, float))


def esfera(P):
    """The globe the game draws, in the frame of the numbers: the sculpture's is an egg lying on its side (a, b, c); a ball that turns must be a ball. Returns the ball's radius and how far behind the egg's
    middle its own middle is, and the egg."""
    R = P['olho_r']; r = 1.10 * R; return r, R - r, (P['canto_o'] + P['olho_canto'] - 1.4, R + .3, R)


def poe_olho(C, L, G, X, sg):
    P = C.P; q, fora = L.olho(sg); A = G.aneis['olho', sg]; cv = L.vinco(sg); b = L.baixo; r, rec, (ea, eb, ec) = esfera(P); g = P['palpebra_e']; ax = np.abs(L.ex)
    pele = {}
    for i, (cima, baixo) in {3: (cv + 1.9, 10.2), 4: (cv, 7.6), 5: (.68 * cv, 5.3), 6: (.38 * cv, 3.3), 7: (np.full(48, 1.15), 1.5), 8: (np.full(48, .28), .30)}.items():
        o = np.where(b, baixo, cima); o = (np.roll(o, 1) + 2 * o + np.roll(o, -1)) / 4 if i in (3, 4, 5, 6) else o; k = q + fora * o[:, None]; X[A[i]] = C.mundo(L.por(k, L.casca(k, g))); pele[i] = A[i]
    ovo = lambda k: ec * np.sqrt(np.maximum(1 - ((k[:, 0] - .3) / ea) ** 2 - (k[:, 1] / eb) ** 2, .02)); bola = lambda k: rec + np.sqrt(np.maximum(r * r - k[:, 0] ** 2 - k[:, 1] ** 2, 1.))
    X[A[9]] = C.mundo(L.por(q, (L.casca(q, g) * .5 + ovo(q) * .5))); X[A[10]] = C.mundo(L.por(q, ovo(q) - .10))
    # (behind the lid the strip goes up along the globe; at the corners it comes in under the globe's edge: what is seen there is the pink of the corner)
    w = sst(7.5, 10.5, ax)[:, None]; e = lambda x: np.where(ax > x, x / np.maximum(ax, 1e-6), 1)[:, None]
    for i, (off, x, desce) in {11: (1.9, 10.6, .18), 12: (4.6, 7.4, .55)}.items():
        atras = q + fora * off; dentro = q * e(x); k = atras * (1 - w) + dentro * w; z = (ovo(atras) + .12) * (1 - w[:, 0]) + w[:, 0] * ((ovo(dentro) if i == 11 else np.minimum(bola(dentro), ovo(dentro))) - desce); X[A[i]] = C.mundo(L.por(k, z))
    return [A[i] for i in (3, 4, 5, 6, 7, 8)], [A[i] for i in (9, 10, 11, 12)]


def frente(C, xy, z0=132.):
    """The skin met from the front at places of the frame of the numbers."""
    p = C.mundo(np.stack([xy[:, 0], xy[:, 1], np.full(len(xy), z0)], 1)); u = np.array([0, 0, -1.]); t = C.raio(p, u, 140, .2); return p + np.maximum(t, 0)[:, None] * u


def poe_boca(C, L, G, X):
    A = G.aneis['boca', 1]; t, b = L.boca(); s = np.where(b, -1, 1)
    for i, (h, k) in {3: (1., 1.035), 4: (.74, 1.0), 5: (.46, .975), 6: (.21, .95), 7: (.07, .93)}.items(): X[A[i]] = frente(C, L.boca_em(np.where(np.abs(t) > .999, np.sign(t) * k, t * (1 - (1 - min(k, 1)) * np.abs(t) ** 3)), s * h))
    M = G.aneis['linha', 1]; k0 = 48; tl = np.array([.5 * (t[(k0 + i) % 52] + t[(k0 - i) % 52]) for i in range(1, 26)]) * .985; X[M] = frente(C, L.boca_em(tl, np.zeros(25))); return [A[i] for i in (3, 4, 5, 6, 7)], [M]


def poe_narina(C, L, G, X, sg):
    A = G.aneis['narina', sg]; em = L.narina(sg); f = np.interp(np.arange(14), [0, 4, 7, 11, 14], np.radians([-135, -45, 45, 135, 225])); P = C.P
    # the walls: met from the middle of the drop, going out; the rim: a little out and under them; the ring of skin round it, by hand
    alto = lambda f: .3 + 1.5 * np.sin(f)
    for i, y, e in ((1, alto(f) + .8, 1.), (2, alto(f) + 1.9, .96), (3, alto(f) * .4 + 3.8, .80)):
        c, w = em(f, y, .12), em(f, y, 1.); c, w = C.mundo(c), C.mundo(w); u = nrm(w - c); t = C.raio(c, u, 12, .12); X[A[i]] = np.where((t > 0)[:, None], c + np.minimum(t, 9)[:, None] * u, w)
        if i == 1: X[A[1]] = C.pousa(X[A[1]] + u * .75 - np.array([0, 1.5, 0]), 6, .25)[0]
    dx, dz = P['narina_x'] - 6.7, P['nariz_sub_z'] - 97.8; roda = np.array([(2.7, -46.2, 98.6), (5.6, -47.2, 96.8), (8.8, -47.6, 96.2), (11.8, -47.6, 96.), (14.4, -46.8, 97.2), (15.2, -46.2, 101), (14.2, -45., 105), (11.6, -43.6, 108.6), (9.4, -42.8, 110.4), (7.2, -42.4, 111.2), (5., -42.6, 111), (3., -43.2, 109.6), (2.6, -44.4, 106), (2.5, -45.4, 102)])
    X[A[0]] = C.pousa(C.mundo((roda + [dx, 0, dz]) * [sg, 1, 1]), 8, .3)[0]
    M = G.aneis['narina_c', sg]; i, j = np.meshgrid(np.linspace(-1, 1, M.shape[0])[1:-1], np.linspace(-1, 1, M.shape[1])[1:-1], indexing='ij'); u, v = .5 * i.ravel(), .5 * j.ravel(); X[M[1:-1, 1:-1].ravel()] = C.pousa(C.mundo(em(np.arctan2(v, u), 5.6, np.hypot(u, v))), 6, .25)[0]; return [A[0], A[1]], [A[2], A[3], M[1:-1, 1:-1].ravel()]


# the ear, in its own frame (v back, u up): its outline, the crest of the inner fold and of the tragus, k by k of the ring of 52 (0 the front of the lobe, 6 its back, 26 the top behind, 32 the top before)
ORL_FORA = {0: (-8.8, -25.5), 3: (-2, -30.6), 6: (5.4, -26.5), 10: (11.6, -17), 16: (17.4, -3), 22: (18.8, 13), 26: (14.4, 25.5), 29: (4.5, 32.6), 32: (-7, 30.4), 35: (-15.4, 21), 38: (-18.4, 11.5), 42: (-19.5, 2), 46: (-19, -8), 49: (-15.5, -18)}
ORL_CRISTA = {0: (-5.6, -17), 3: (-.8, -15.8), 6: (3.6, -13.6), 10: (7.6, -9), 16: (9.7, -.5), 22: (8.2, 8), 26: (4.4, 13), 29: (-1.2, 14.6), 32: (-6.2, 12.4), 35: (-9.4, 7.6), 38: (-11.4, 2.8), 42: (-11.6, -2), 46: (-11.2, -7.2), 49: (-9, -13)}


def poe_orelha(C, L, G, X, sg):
    k = np.arange(52); A = G.aneis['orelha', sg]; em = L.orelha(sg); lo = C.P['orelha_lobulo']; O, K = fecha(ORL_FORA, 52, k), fecha(ORL_CRISTA, 52, k); O[:, 1] -= 1.1 * lo * sst(-17, -28, O[:, 1]); c = np.array([-.6, -3.6]); N = c + .60 * (K - c)
    w0 = em([0], [0], [0]); wd = nrm(em([0], [0], [1.]) - w0)[0]
    def cai(q, z=30.):
        """The first skin met coming at the ear from its side."""
        p = C.mundo(em(q[:, 0], q[:, 1], np.full(len(q), z))); t = C.raio(p, -wd, 70, .12); return p, t
    def de_frente(q): p, t = cai(q); return p - np.maximum(t, 0)[:, None] * wd, t
    # the real edge of this ear, k by k: going out from the crest, the first place where the shell ends and the way falls on the head behind
    es = np.arange(.55, 1.22, .02); t = cai((K[None] + (O - K)[None] * es[:, None, None]).reshape(-1, 2))[1].reshape(len(es), 52); cai_ = np.diff(np.where(t < 0, 99, t), axis=0) > 1.6; ee = np.where(cai_.any(0), es[np.argmax(cai_, 0)], np.nan); ee[33:50] = np.nan
    ok = np.isfinite(ee); med = np.median(ee[ok]) if ok.any() else 1.; ee = np.interp(np.arange(52), np.r_[np.where(ok)[0], 60], np.r_[ee[ok], 1.]) if ok.any() else np.ones(52); ee[34:49] = 1.
    for _ in range(2): ee = np.minimum(ee, (np.roll(ee, 1) + 2 * ee + np.roll(ee, -1)) / 4)
    O = K + (O - K) * ee[:, None]
    f = {4: .87, 5: .70, 6: .50, 7: .24, 8: 0.}; tras = np.interp(k, [0, 3, 32, 35.5, 49, 52], [.5, 1, 1, 0, 0, .5])[:, None]
    for i, e in f.items(): X[A[i]] = de_frente(K + (O - K) * e)[0]
    X[A[9]] = de_frente(K + (N - K) * .5)[0]; X[A[10]] = de_frente(N)[0]
    dir_ = nrm(O - c)
    # the rim: the outline itself, at the height where the shell turns
    p, t = cai(K + (O - K) * .93); p = p - np.maximum(t, 0)[:, None] * wd; q = p - 1.6 * wd + (C.mundo(em(O[:, 0], O[:, 1], np.zeros(52))) - C.mundo(em(*(K + (O - K) * .93).T, np.zeros(52)))); fr = de_frente(O)[0]; X[A[3]] = C.pousa(q * tras + fr * (1 - tras), 8, .3)[0]
    # behind: in through the shell and out at its back; then on to the head
    def por_tras(q):
        p, t = de_frente(q); a = p - .25 * wd; s = C.raio(a, -wd, 14, .12, -1); ok = (t > 0) & (s > 0); b = a - (np.where(ok, s, 0) + .05)[:, None] * wd; h = C.raio(b - .1 * wd, -wd, 40, .15); return b, np.where(ok & (h >= 0), h, np.nan)
    fr2, fr1, fr0 = [de_frente(O + dir_ * x)[0] for x in (2.6, 5.4, 8.6)]
    # where the shell takes root: from the rim inwards, k by k, the first place where hardly any air is left between it and the head
    alvo = np.stack([np.interp(k, [0, 6, 16, 26, 32, 40, 52], [-10, -9, -8, -9, -14, -18, -10]), np.clip(O[:, 1] * .62, -20, 21)], 1); e = np.linspace(.12, 1, 23); pts = O[None] + (alvo - O)[None] * e[:, None, None]; bb, hh = por_tras(pts.reshape(-1, 2)); hh = hh.reshape(23, 52)
    perto = np.where(np.isnan(hh), 9, hh) < 2.2; perto[:3] = False; perto[-1] = True; ie = e[np.argmax(perto, 0)]
    for _ in range(4): ie = np.minimum(ie, (np.roll(ie, 1) + 2 * ie + np.roll(ie, -1)) / 4 + .03)
    ie = (np.roll(ie, 1) + ie + np.roll(ie, -1)) / 3
    RZ = O + (alvo - O) * ie[:, None]; b2, _ = por_tras(O + (alvo - O) * np.maximum(ie[:, None] * .5, .14)); b1, h1 = por_tras(RZ); h1 = np.where(np.isnan(h1), 2, np.minimum(h1, 4.))[:, None]; m = C.mundo(em(RZ[:, 0], RZ[:, 1], np.zeros(52))); saida = nrm(C.mundo(em(O[:, 0], O[:, 1], np.zeros(52))) - m)
    mis = lambda a, b, v=8: C.pousa(a * tras + b * (1 - tras), v, .3)[0]
    X[A[2]] = mis(b2, fr2); X[A[1]] = mis(b1 - .5 * h1 * wd, fr1); X[A[0]] = mis(b1 - (h1 + 1.) * wd + 5.5 * saida, fr0)
    # where the helix lies down on the head (30 … 36): down its side, then out over the temple, by the length of the way
    rim = X[A[3]]; d3 = nrm(C.mundo(em(*(O + dir_).T, np.zeros(52))) - C.mundo(em(*O.T, np.zeros(52)))); a = rim + .7 * d3; h = C.raio(a, -wd, 14, .12); h = np.where(h < 0, 8, h)[:, None]; pw = np.interp(k, [28, 30, 36, 38], [0, 1, 1, 0])[:, None]
    for i, l in ((2, 2.3), (1, 4.8), (0, 8.)): q = a - wd * np.minimum(l, h) + d3 * np.maximum(l - h, 0); X[A[i]] = np.where(pw > 0, C.pousa(X[A[i]] * (1 - pw) + q * pw, 6, .3)[0], X[A[i]])
    M = G.aneis['orelha_c', sg]; w, h = M.shape[0] - 1, M.shape[1] - 1; b = np.zeros((w + 1, h + 1, 2)); 
    for i in range(w + 1): b[i, 0] = N[i]; b[i, h] = N[(2 * w + h - i) % 52]
    for j in range(h + 1): b[w, j] = N[w + j]; b[0, j] = N[(2 * w + 2 * h - j) % 52]
    u, v = np.linspace(0, 1, w + 1)[:, None, None], np.linspace(0, 1, h + 1)[None, :, None]; Q = (1 - v) * b[:, :1] + v * b[:, -1:] + (1 - u) * b[:1] + u * b[-1:] - (1 - u) * (1 - v) * b[0, 0] - u * (1 - v) * b[-1, 0] - (1 - u) * v * b[0, -1] - u * v * b[-1, -1]
    X[M[1:-1, 1:-1].ravel()] = de_frente(Q[1:-1, 1:-1].reshape(-1, 2))[0]; return [A[i] for i in range(11)] + [M[1:-1, 1:-1].ravel()]


# the few places that hold the rest of the head, (column, row): (x, y, z) of the quiet head, in the frame of the numbers; each falls on the skin where it is nearest. Half a head: the other is its mirror.
GUIAS = {
    # the middle, from under the collar to the edge of the cap
    (0, 0): (0, -252, 58), (0, 3): (0, -212, 42), (0, 5): (0, -186, 30), (0, 8): (0, -152, 36), (0, 11): (0, -124, 45), (0, 13): (0, -119, 60), (0, 15): (0, -114, 76), (0, 17): (0, -106, 90), (0, 19): (0, -96, 93), (0, 22): (0, -83, 91),
    (0, 30): (0, -56.5, 99), (0, 33): (0, -46.5, 98), (0, 34): (0, -45.4, 101), (0, 36): (0, -44, 107), (0, 38): (0, -42.4, 112), (0, 40): (0, -36.5, 116), (0, 42): (0, -30, 113), (0, 45): (0, -20, 106), (0, 48): (0, -11, 98), (0, 53): (0, 3, 90), (0, 58): (0, 16, 89), (0, 63): (0, 46, 92), (0, 68): (0, 80, 80),
    # the wing of the nose: its groove, its crest
    (9, 30): (34, -57, 80), (9, 33): (20.5, -48, 88), (9, 35): (19, -43.5, 90), (9, 37): (19, -39, 90), (9, 39): (18.3, -34.5, 90), (9, 41): (16.5, -30.5, 92), (9, 44): (19, -24, 86), (6, 33): (11, -47.5, 95), (6, 35): (13.6, -44.6, 96), (6, 37): (14.6, -40.5, 99), (6, 39): (13.8, -35, 100), (6, 41): (11.5, -30.5, 101), (3, 33): (6, -47, 97), (3, 38): (6.5, -40, 109), (3, 40): (7, -36, 110), (3, 42): (6.6, -30, 107), (1, 34): (3, -45.6, 100), (1, 37): (3.6, -43.4, 109),
    # the socket
    (3, 48): (13, -15, 84), (3, 53): (9, 1, 86), (3, 58): (11, 16, 86), (10, 48): (32, -18, 82), (17, 48): (52, -17, 66), (17, 53): (56.5, 1, 60), (17, 58): (52, 17, 68), (10, 58): (31, 19, 86),
    # the mouth's block, the cheek, the jaw
    (9, 22): (31, -84, 80), (9, 26): (36, -70, 80), (17, 30): (57, -52, 55), (17, 22): (50, -80, 45), (17, 17): (40, -104, 48), (17, 13): (34, -114, 30), (17, 36): (60, -40, 55), (17, 42): (59, -28, 58), (9, 17): (24, -106, 80), (9, 13): (20, -119, 52),
    # the neck
    (17, 11): (42, -124, 12), (17, 8): (52, -145, 2), (17, 5): (66, -176, -10), (17, 3): (92, -190, -20), (17, 0): (140, -222, -20), (9, 8): (24, -150, 28), (9, 5): (34, -184, 20), (9, 0): (72, -250, 40),
    (26, 0): (110, -212, -80), (26, 5): (66, -166, -52), (26, 8): (62, -142, -40), (26, 11): (62, -120, -34), (26, 17): (62, -92, -28), (26, 22): (64, -72, -24), (26, 30): (68, -58, -14),
    (35, 0): (0, -218, -116), (35, 5): (0, -166, -92), (35, 8): (0, -142, -84), (35, 11): (0, -122, -78), (35, 17): (0, -98, -74), (35, 22): (0, -82, -73), (35, 30): (0, -62, -76), (35, 36): (0, -46, -84), (35, 46): (0, -14, -100), (35, 56): (0, 24, -103), (35, 68): (0, 72, -88),
    # the skull
    (23, 58): (73, 24, 16), (29, 58): (76, 26, -24), (25, 68): (62, 72, -46), (10, 68): (42, 78, 58), (17, 68): (68, 62, 14), (17, 63): (62, 40, 44), (30, 46): (62, -12, -62), (31, 36): (50, -44, -62)}


def desfaz(G, C, X, preso=None, voltas=40, W=None):
    """Quads that lie on their backs (the field says which way is out) are smoothed until they turn; returns how many are left."""
    F = G.F; A = G.viz(); W = diags(1 / np.asarray(A.sum(1)).ravel()) @ A if W is None else W
    for i in range(voltas + 1):
        # each corner of each quad against the way out there
        n = C.pousa(X, 0, .3)[1]; mau = np.zeros(len(X), bool); q = X[F]; w = n[F].mean(1)
        for k in range(4): a = q[:, (k + 1) % 4] - q[:, k]; b = q[:, (k - 1) % 4] - q[:, k]; c = np.cross(a, b); r = np.einsum('ij,ij->i', c, w); mau[F[r < -.02 * np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)].ravel()] = True
        if preso is not None: mau &= ~preso
        if i == voltas or not mau.any(): return int(mau.sum())
        m = mau | (A @ mau > 0) if i % 3 == 2 else mau
        if preso is not None: m &= ~preso
        X[m] = C.pousa((.6 * (W @ X) + .4 * X)[m], 2, .3)[0]


def quieta():
    """The head the cage is woven on: the master between the two, unbent, the same on both sides, without the folds of a life."""
    H = cb.mestra(.5); cb.familia(H, .5); cb.anos(H, 25); cb.cordoes(H, 1.); cb.sulcos_asa(H, .8); H['P'].update(torto_x=0, torto_y=0, giro=0, tomba=0, boca_torta=0, boca_sobe=0, olho_torto=0, olho_desigual=0, bolsa_torta=0, olhar_x=0, pele_fina=0, pele_larga=0); H['lado'] = {}; H['T']['prega_frente'] = H['T']['prega_costas'] = {-20.: 0., 420.: 0.}; return H


def tece(G, C, conta=print):
    """The cage woven on the quiet head: the lines of the face and a few places hold it, the rest spreads evenly between them, always on the skin."""
    n = G.n; X = np.full((n, 3), np.nan); L = Linhas(C); preso, solto = [], []
    for sg in (1, -1):
        a, b = poe_olho(C, L, G, X, sg); preso += a + b; a, b = poe_narina(C, L, G, X, sg); preso += a + b; preso += poe_orelha(C, L, G, X, sg)
    a, b = poe_boca(C, L, G, X); preso += a + b; preso = np.unique(np.concatenate(preso)); gi = []; gp = []
    for (c, j), p in GUIAS.items():
        for sg in ((1, -1) if 0 < c < H else (1,)): gi.append(G.g(sg * c, j)); gp.append((sg * p[0], p[1], p[2]))
    gi = np.array(gi); gx, _ = C.pousa(C.mundo(np.array(gp, float)), 14, .8); X[gi] = gx; A = G.viz(); W = diags(1 / np.asarray(A.sum(1)).ravel()) @ A; Lap = (diags(np.ones(n)) - W).tocsr(); fixo = np.zeros(n, bool); fixo[preso] = True; fixo[gi] = True
    # (under the collar the border is one even line through its places)
    from scipy.interpolate import CubicSpline
    q = sorted((c, p) for (c, j), p in GUIAS.items() if j == 0); q = [(-c, (-p[0], p[1], p[2])) for c, p in q[::-1] if 0 < c < H] + q; q = q + [(q[0][0] + 2 * H, q[0][1])]; cs = np.arange(-H + 1, H + 1); cc = np.where(cs < q[0][0], cs + 2 * H, cs); bi = np.array([G.g(c, 0) for c in cs]); X[bi] = C.pousa(C.mundo(CubicSpline([a for a, _ in q], [b for _, b in q], bc_type='periodic')(cc)), 14, .8)[0]; fixo[bi] = True
    livre = ~fixo; r = splu(Lap[livre][:, livre].tocsc()).solve(-Lap[livre][:, fixo] @ X[fixo]); X[livre] = r; meio = np.array([k[0] == 'g' and k[1] in (0, H) for k in G.nomes]); m = G.espelho
    for i in range(6): q, _ = C.pousa(X[livre], 2, .8); X[livre] = q; X[livre] = (.5 * (W @ X) + .5 * X)[livre]
    # slid along the skin: the places that held it let go little by little; the lines of the face do not
    fino = np.zeros(n, bool); fino[preso] = True; orl = np.zeros(n, bool)
    for sg in (1, -1): orl[G.aneis['orelha', sg][[0, 1, 2]].ravel()] = True; orl[G.aneis['orelha', sg][[5, 6, 7, 9, 10]].ravel()] = True; orl[G.aneis['orelha', sg][3:, list(range(35, 52)) + [0]].ravel()] = True; orl[G.aneis['orelha_c', sg].ravel()] = True
    nariz = np.array([k[0] == 'g' and abs(k[1]) <= 9 and 33 <= k[2] <= 46 for k in G.nomes]); borda = np.array([k[0] == 'g' and k[2] == 0 for k in G.nomes])
    for i in range(80):
        solta = ~fino & ~borda & ~(nariz & fixo) if i > 25 else ~fixo; Y = X + .55 * (W @ X - X); X[solta] = Y[solta]
        if i > 60: Y = X + .4 * (W @ X - X); X[orl] = C.pousa(Y[orl], 1, .3)[0]
        if i % 2 or i > 70: q, _ = C.pousa(X[~fino], 1, .5); X[~fino] = q
        X = (X + X[m] * [-1, 1, 1]) / 2; X[meio, 0] = 0
    X[~fino] = C.pousa(X[~fino], 3, .3)[0]; dentro = np.zeros(n, bool)
    for sg in (1, -1): dentro[G.aneis['olho', sg][3:].ravel()] = True; dentro[G.aneis['orelha', sg][3:7, 1:34].ravel()] = True; dentro[G.aneis['narina', sg][2:].ravel()] = True; dentro[G.aneis['narina_c', sg].ravel()] = True
    dentro[G.aneis['linha', 1]] = True; dentro[G.aneis['boca', 1][3:].ravel()] = True; conta('  avessos', desfaz(G, C, X, dentro, 60)); X = (X + X[m] * [-1, 1, 1]) / 2; return X
