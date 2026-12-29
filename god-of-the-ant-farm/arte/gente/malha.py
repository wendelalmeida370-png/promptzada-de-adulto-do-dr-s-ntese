# malha: from the sculpture (cabeca.py: a solid field) to the mesh the game draws. ONE cage of quads for every person — the corner of the lid is
# the same vertex in him and in her —, woven once on a quiet head (the master between the man and the woman), carried to each by the lines of the
# face, laid on the field, and dressed with what the field knows: the relief, the sky, the hollows, the curvature, the flesh, the zones.
#   python arte/gente/malha.py PASTA [pai] [filha] [px=1024]        writes PASTA/pele-<quem>.js, assado-<quem>.npz, linhas-<quem>.json (and gaiola.npz: the net and its uv, once for everybody)
#   python arte/gente/malha.py PASTA mede [pai] [filha]             the packs in PASTA against the clay: the outline from eight sides, the degrees of the skin, by place of the head
#   python arte/gente/malha.py PASTA sob PANO.js… [pai] [filha]     takes off the far levels the skin that from no side is seen past the clothes: the last thing of all, for it only takes away
# In here everything is in millimetres of the world, the origin between the eyes; the packs go out in the game's frame (metres, the eyes at 1.700).
import ctypes, json, math, os, sys, time
import numpy as np
from scipy.sparse import coo_matrix, csr_matrix, diags, hstack, vstack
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
    troca('if (y < -112) { F de, co;', 'if (!SO_PELE && y < -112) { F de, co;')
    # (the fold over the lid went out at a wall thirty millimetres up: a scratch across the forehead)
    troca('y > -62 && y < 40;', 'y > -62 && y < 52;'); troca('y > -26 && y < 30 && z > 45', 'y > -26 && y < 46 && z > 45'); troca('F m = sst(0, 7, ez) * sst(36, 26, fabsf(ex));', 'F m = sst(0, 7, ez) * sst(36, 26, fabsf(ex)) * sst(46, 30, y);')
    troca('if (y > -50 && y < 20 && X > 8', 'if (y > -50 && y < 38 && X > 8')  # (and the ridge of the cheekbone at another, across the temple)
    # (her brow: in the clay hairs are cut that say «woman» to who has no colour; on the table true hairs grow there, and under them the cuts read as two ruled lines)
    troca('d -= P(sobr_h) * env * (1 + .15f * sinf(fio)', 'd -= P(sobr_h) * env * (SO_PELE ? .5f : 1) * (1 + (SO_PELE ? 0 : .15f) * sinf(fio)')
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
    def retrato(s, olho, eixos, foco, w, h, luz=(-.62, .30, .72), mole=.16, perto=60., longe=4000.):
        """The clay through a lens, no mesh between: a dict of pictures — t (the way of the ray, mm; -1 where there is nothing), n, lampada, aberto. olho in mm; eixos: the camera's right, up, back; foco in points."""
        S = np.zeros((h, w, 6), F32); a, b, c = (np.ascontiguousarray(x, F32) for x in (olho, eixos, nrm(np.asarray(luz, float)))); cb.lib().retrato(_p(a), _p(b), _f(foco), _l(w), _l(h), _f(perto), _f(longe), _p(c), _f(mole), _p(S)); return dict(t=S[..., 0], n=S[..., 1:4], lampada=S[..., 4], aberto=S[..., 5])
    def T(s, nome, x): x = np.ascontiguousarray(np.atleast_1d(x), F32); y = np.zeros_like(x); cb.lib().tabela(_l(cb.TABS.index(nome)), _p(x), _l(len(x)), _p(y)); return y.astype(float)


sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# ------------------------------------------------------------------ the cage ------------------------------------------------------------------
# Half a head, column by column from the middle of the face (0) to the middle of the nape (H), row by row from under the collar (0) to the edge of the cap (J); in it
# the holes where the rings of the eye, the mouth, the nostril and the ear are set; over it the cap of the skull.
H, J, CAPF = 35, 68, 10
OLHO, BOCA, NARINA, ORELHA = (3, 17, 48, 58), (-9, 9, 22, 30), (1, 5, 34, 37), (23, 29, 36, 56)  # the holes: columns, rows
RO, RB, RN, RE = 12, 7, 3, 11  # how many rings each has
CAPL = (H - CAPF) - CAPF  # the depth of the cap


class Gaiola:
    """Names and numbers of the cage: at(('g', c, j)) the vertex; quads; zones; the rings, k by k."""
    def __init__(s, fina=True):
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
        s.F = np.array(s.q, np.int32); s.Z = np.array(s.zq, np.uint8); s.espelho = s._espelho(); s.n0 = s.n; s.fios, s.finos = np.zeros((0, 2), int), np.zeros(0, int)
        if fina: s._fina()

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
        a = np.r_[s.F.ravel(), s.fios.ravel(), s.F[s.finos].ravel()]; b = np.r_[np.roll(s.F, -1, 1).ravel(), s.n0 + np.repeat(np.arange(len(s.fios)), 2), s.n0 + len(s.fios) + np.repeat(np.arange(len(s.finos)), 4)]; A = coo_matrix((np.ones(2 * len(a)), (np.r_[a, b], np.r_[b, a])), shape=(s.n, s.n)).tocsr(); A.data[:] = 1; return A
    def g(s, c, j): return s.id['g', c if c != -H else H, j]
    def _fina(s):
        """The ball of the nose, its wings and the sill between the nostrils: nowhere does the outline of a face turn so fast, and with threads of five millimetres it was a polygon. There a quad has a point in its middle and one in the
        middle of each of its threads. They are of the near net alone and come after all the others: the woven cage, its rings and its names do not know them."""
        b = np.array([(k[0] == 'g' and abs(k[1]) <= 6 and 33 <= k[2] <= 43) or (k[0] == 'narina' and k[2] == 1) for k in s.nomes]); s.finos = np.flatnonzero(b[s.F].all(1)); q = s.F[s.finos]
        s.fios = np.unique(np.sort(np.stack([q, np.roll(q, -1, 1)], 2).reshape(-1, 2), axis=1), axis=0).astype(int); s.n = s.n0 + len(s.fios) + len(s.finos)
    def entre(s, V):
        """What the fine points take from the woven ones round them (a place, or a move)."""
        return np.concatenate([V, V[s.fios].mean(1), V[s.F[s.finos]].mean(1)])


# ------------------------------------------------------------------ the lines of a face, from its own numbers ------------------------------------------------------------------
class Linhas:
    """Where the lines of this person run, in the frame of the numbers — the lids, the mouth, the nostrils, the ear — and from there in the world."""
    def __init__(s, C): s.C, s.P = C, C.P
    # the eye: k goes round the opening as the ring does — 0 the inner end of the lower side; 43 the inner corner, 19 the outer
    def olho(s, sg):
        C, P = s.C, s.P; R, g, ci, co = P['olho_r'], P['palpebra_e'], P['canto_i'], P['canto_o']; k = np.arange(48); u = ((k - 43) % 48) / 24.; baixo = u <= 1; t = np.where(baixo, u, 2 - u)  # t 0 inner corner … 1 outer
        base = np.array([sg * P['olho_x'], sg * P['olho_torto'], P['olho_z']])
        def por(q, z): x, y = q[:, 0], q[:, 1]; return np.stack([base[0] + sg * x, base[1] + y + P['olho_inclina'] * x / 15.5, base[2] + z], 1)
        s.por = por; yu, yl, ci, co = s.fenda(sg); s.ci, s.co, s.yu, s.yl = ci, co, yu, yl
        s_ = .55 * t + .45 * (1 - np.cos(np.pi * t)) / 2; dens = np.linspace(-ci, co, 400)
        # (evenly along each lid, a little closer at the corners)
        def anda(f, s_): y = f(dens); a = np.r_[0, np.cumsum(np.hypot(np.diff(dens), np.diff(y)))]; return np.interp(s_ * a[-1], a, dens)
        ex = np.where(baixo, anda(yl, s_), anda(yu, s_)); yy = np.where(baixo, yl(ex), yu(ex)); meio = (yu(ex) + yl(ex)) / 2; canto = (t < 1e-6) | (t > 1 - 1e-6); yy = np.where(canto, meio, yy)
        # the way out of the opening, seen from the front: across the lid, turning to the side at the corners
        q = np.stack([ex, yy], 1); ta = np.roll(q, -1, 0) - np.roll(q, 1, 0); fora = np.stack([ta[:, 1], -ta[:, 0]], 1); fora /= np.maximum(np.linalg.norm(fora, axis=1, keepdims=True), 1e-9)
        for _ in range(2): fora = np.roll(fora, 1, 0) + 2 * fora + np.roll(fora, -1, 0); fora /= np.linalg.norm(fora, axis=1, keepdims=True)
        s.ex, s.t, s.baixo = ex, t, baixo
        def casca(q, r): """The shell of the lid (r beyond the globe) over a place."""; x, y = q[:, 0], q[:, 1]; a, b = co + P['olho_canto'] + (r - g), R + r + .4 * r / g; return (R + r) * np.sqrt(np.maximum(1 - (x / a) ** 2 - (y / b) ** 2, .05)) - .12 * np.maximum(x, 0)
        s.casca = casca; return q, fora
    def fenda(s, sg):
        """The opening of the eye as it is seen: rays from the front that find no lid. The two edges (functions of x) and where they meet."""
        from scipy.interpolate import PchipInterpolator
        from scipy.ndimage import gaussian_filter1d
        C, P = s.C, s.P; r, rec, (ea, eb, ec) = esfera(P); x = np.linspace(-P['canto_i'] - 1, P['canto_o'] + 1, 75); y = np.linspace(-9, 8, 171); g = np.stack(np.meshgrid(x, y, indexing='ij'), -1).reshape(-1, 2); q0, q1 = s.por(g, 0 * g[:, 0] + P['olho_r'] + 16), s.por(g, 0 * g[:, 0])
        a = C.mundo(q0); d = C.mundo(q1) - a; l = np.linalg.norm(d, axis=1); t = C.raio(a, nrm(d), 45, .15); z = (P['olho_r'] + 16) * (1 - np.where(t < 0, 99, t) / l); ovo = ec * np.sqrt(np.maximum(1 - ((g[:, 0] - .3) / ea) ** 2 - (g[:, 1] / eb) ** 2, .02)); ab = (z < ovo - .9).reshape(len(x), len(y))
        cen = (C.T('palpebra_c', x) + C.T('palpebra_b', x)) / 2; ic = np.array([np.argmin(np.where(ab[i], np.abs(y - cen[i]), 99)) for i in range(len(x))]); hi = lo = None; U, B = np.full(len(x), np.nan), np.full(len(x), np.nan)
        for i in range(len(x)):
            if ab[i].any():
                j = ic[i]; k = j
                while k + 1 < len(y) and ab[i, k + 1]: k += 1
                while j > 0 and ab[i, j - 1]: j -= 1
                U[i], B[i] = y[k] + .05, y[j] - .05
        ok = np.isfinite(U) & (U - B > .35); m = np.argmin(np.abs(x)); i0 = m
        while i0 > 0 and ok[i0 - 1]: i0 -= 1
        i1 = m
        while i1 + 1 < len(x) and ok[i1 + 1]: i1 += 1
        X, U, B = x[i0:i1 + 1], U[i0:i1 + 1], B[i0:i1 + 1]
        # (the ends: the two edges go on until they meet, half a millimetre on)
        U, B = gaussian_filter1d(U, 1.3, mode='nearest'), gaussian_filter1d(B, 1.3, mode='nearest'); a, b = X[0] - .5, X[-1] + .5; mi, mo = (U[0] + B[0]) / 2, (U[-1] + B[-1]) / 2; k = np.r_[a, X, b]; return PchipInterpolator(k, np.r_[mi, U, mo]), PchipInterpolator(k, np.r_[mi, B, mo]), -a, b
    def vinco(s, sg):
        """How far over the upper lid (and under the lower) the crease (and the fold of the bag) runs, along the way out at each k."""
        C, P = s.C, s.P; yc = np.maximum(C.T('prega_y', s.ex) - .3 - s.yu(np.clip(s.ex, -s.ci, s.co)), 1.8); return np.where(s.baixo, 7.5, yc)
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
    R = P['olho_r']; r = 1.20 * R; return r, R - r, (P['canto_o'] + P['olho_canto'] - 1.4, R + .3, R)


def frente(C, xy, z0=132.):
    """The skin met from the front (of the head, not of the world) at places of the frame of the numbers."""
    q = np.stack([xy[:, 0], xy[:, 1], np.full(len(xy), z0)], 1); p = C.mundo(q); u = nrm(C.mundo(q - [0, 0, 60]) - p); t = C.raio(p, u, 90, .15); return p + np.maximum(t, 0)[:, None] * u


def poe_olho(C, L, G, X, sg):
    P = C.P; q, fora = L.olho(sg); A = G.aneis['olho', sg]; cv = L.vinco(sg); b = L.baixo; r, rec, (ea, eb, ec) = esfera(P); g = P['palpebra_e']; ax = np.abs(L.ex)
    bola = lambda k: rec + np.sqrt(np.maximum(r * r - k[:, 0] ** 2 - k[:, 1] ** 2, 1.)); na = lambda k: frente(C, L.por(k, 0 * k[:, 0])[:, :2], P['olho_z'] + P['olho_r'] + 16); fz = lambda p: C.dobra(p)[:, 2] - P['olho_z']
    for i, (cima, baixo) in {3: (cv + 1.9, 10.2), 4: (cv, 7.6), 5: (.70 * cv, 5.3), 6: (.46 * cv, 3.3), 7: (np.minimum(1.15, .28 * cv), 1.5), 8: (np.full(48, .28), .30)}.items():
        o = np.where(b, baixo, cima); o = np.minimum(o, {3: 4.6, 4: 3.7, 5: 2.8, 6: 1.9}.get(i, 9) + 11 * sst(-L.ci, -L.ci + 9, L.ex)); o = np.minimum(o, {3: 8.2, 4: 6.4, 5: 4.6, 6: 2.8}.get(i, 9) + 11 * sst(L.co, L.co - 9, L.ex)); o = (np.roll(o, 1) + 2 * o + np.roll(o, -1)) / 4 if i in (3, 4, 5, 6) else o; k = q + fora * o[:, None]; X[A[i]] = na(k)
    # the edge itself has a thickness: from the lashes (8, never less than half a millimetre over the globe) by its middle (9) to the globe (10)
    k8 = q + fora * .28; z8 = np.maximum(fz(X[A[8]]), bola(k8) + .7); z7 = np.maximum(fz(X[A[7]]), bola(q + fora * 1.3) + 1.); X[A[8]] = C.mundo(L.por(k8, z8)); X[A[7]] = X[A[7]] + (C.mundo(L.por(q + fora * 1.15, z7)) - C.mundo(L.por(q + fora * 1.15, fz(X[A[7]]))))
    z10 = np.maximum(bola(q) - .06, z8 - 1.9 + 1.1 * sst(12, 15, ax)); X[A[10]] = C.mundo(L.por(q, z10)); X[A[9]] = C.mundo(L.por(q + fora * .04, .55 * z8 + .45 * z10))
    # (behind the lid the strip goes up a hair under the globe; toward the corners, where a ball leaves the lids and the sculpture's egg does not, it comes in instead, a little full, and dives under the ball:
    # what is seen there is the wet pink of the corner, and never the dark behind it)
    w = sst(5., 9., ax)[:, None]; x12 = np.minimum(ax - 1.6 * sst(6, 11, ax), np.where(L.ex < 0, 9.4, 9.9)); d12 = q * (x12 / np.maximum(ax, 1e-6))[:, None]; d11 = .5 * (q + d12); z12 = bola(d12) - .35
    cheio = np.minimum(1.2, .17 * np.linalg.norm(q - d12, axis=1)); z11 = np.maximum(.5 * (z10 + z12) + cheio, bola(d11) - .25 + .4 * sst(8.5, 12, ax))
    for i, (off, d, zd) in {11: (1.9, d11, z11), 12: (4.6, d12, z12)}.items():
        atras = q + fora * off; X[A[i]] = C.mundo(L.por(atras * (1 - w) + d * w, (bola(atras) - .18) * (1 - w[:, 0]) + w[:, 0] * zd))
    return [A[i] for i in (3, 4, 5, 6, 7, 8)], [A[i] for i in (9, 10, 11, 12)]


def poe_boca(C, L, G, X):
    A = G.aneis['boca', 1]; t, b = L.boca(); s = np.where(b, -1, 1)
    # (by the corners the red is thinner than a thread of the net: the rings keep a way of their own there, or they climb over one another)
    canto = np.abs(t) > .999
    for i, (h, k, m) in {3: (1., 1.04, 1.7), 4: (.74, 1.0, 1.15), 5: (.46, .975, .7), 6: (.21, .955, .36), 7: (.07, .94, .16)}.items():
        ti = np.where(canto, np.sign(t) * k, t * (1 - (1 - min(k, 1)) * np.abs(t) ** 3)); q, l = L.boca_em(ti, s * h), L.boca_em(ti, 0. * h * s); dy = s * (q[:, 1] - l[:, 1]); q[:, 1] = np.where(canto, l[:, 1], l[:, 1] + s * np.maximum(dy, m)); X[A[i]] = frente(C, q)
    M = G.aneis['linha', 1]; k0 = 48; tl = np.array([.5 * (t[(k0 + i) % 52] + t[(k0 - i) % 52]) for i in range(1, 26)]); tl = tl * (1 - .075 * np.abs(tl) ** 3); X[M] = frente(C, L.boca_em(tl, np.zeros(25)))
    # (and round each corner the first ring of skin goes outside them, or the net pulls it in and the corner folds over)
    k = np.abs(t) > .92; ti = np.sign(t) * np.where(canto, 1.085, np.abs(t) + .045); l = L.boca_em(ti, 0. * t); q3 = L.boca_em(t, s * 1.); l3 = L.boca_em(t, 0. * t); q = l.copy(); q[:, 1] += np.where(canto, 0, s * (np.maximum(s * (q3[:, 1] - l3[:, 1]), 1.7) + .5)); X[A[2][k]] = frente(C, q[k])
    return [A[i] for i in (3, 4, 5, 6, 7)] + [A[2][k]], [M]


def poe_narina(C, L, G, X, sg):
    A = G.aneis['narina', sg]; em = L.narina(sg); f = np.interp(np.arange(14), [0, 4, 7, 11, 14], np.radians([-135, -45, 45, 135, 225])); P = C.P
    # the rim: from the wall met going out of the middle of the drop, a little out and under it, and the loop made even; the ring of skin round it, by hand
    y = 1.1 + 1.5 * np.sin(f); c, w = C.mundo(em(f, y, .12)), C.mundo(em(f, y, 1.)); u = nrm(w - c); t = C.raio(c, u, 12, .12); r = np.where((t > 0)[:, None], c + np.minimum(t, 9)[:, None] * u, w) + u * .75 - np.array([0, 1.5, 0]); r = C.pousa(r, 6, .25)[0]
    for _ in range(2): r = C.pousa(.5 * r + .25 * (np.roll(r, 1, 0) + np.roll(r, -1, 0)), 4, .25)[0]
    X[A[1]] = r; m = r.mean(0); sobe = nrm(C.mundo(em(np.zeros(1), 5., 0.)) - C.mundo(em(np.zeros(1), 0., 0.)))[0]; X[A[2]] = m + (r - m) * .84 + sobe * 1.7; X[A[3]] = m + (r - m) * .66 + sobe * 4.2  # (the dark tube: a little inside the true walls, so that no back of it shows)
    dx, dz = P['narina_x'] - 6.7, P['nariz_sub_z'] - 97.8; roda = np.array([(2.7, -46.2, 98.6), (5.6, -47.2, 96.8), (8.8, -47.6, 96.2), (11.8, -47.6, 96.), (14.4, -46.8, 97.2), (15.2, -46.2, 101), (14.2, -45., 105), (11.6, -43.6, 108.6), (9.4, -42.8, 110.4), (7.2, -42.4, 111.2), (5., -42.6, 111), (3., -43.2, 109.6), (2.6, -44.4, 106), (2.5, -45.4, 102)])
    X[A[0]] = C.pousa(C.mundo((roda + [dx, 0, dz]) * [sg, 1, 1]), 8, .3)[0]
    M = G.aneis['narina_c', sg]; i, j = np.meshgrid(np.linspace(-1, 1, M.shape[0])[1:-1], np.linspace(-1, 1, M.shape[1])[1:-1], indexing='ij'); u, v = .5 * i.ravel(), .5 * j.ravel(); g = np.arctan2(v, u) % (2 * np.pi); fi = np.r_[f, f[0] + 2 * np.pi]; g = np.where(g < fi[0], g + 2 * np.pi, g); g = np.where(g >= fi[-1], g - 2 * np.pi, g); q = np.stack([np.interp(g, fi, np.r_[r, r[:1]][:, k]) for k in range(3)], 1); X[M[1:-1, 1:-1].ravel()] = m + (q - m) * (.66 * np.hypot(u, v))[:, None] * 1.3 + sobe * 5.6; return [A[0], A[1]], [A[2], A[3], M[1:-1, 1:-1].ravel()]


# the ear, in its own frame (v back, u up): its outline, the crest of the inner fold and of the tragus, k by k of the ring of 52 (0 the front of the lobe, 6 its back, 26 the top behind, 32 the top before)
ORL_FORA = {0: (-7.4, -25.2), 3: (-1.2, -28.7), 6: (5.0, -25.4), 10: (12.3, -15.8), 16: (17.7, -2.6), 22: (19.3, 12.5), 26: (15.2, 26.2), 29: (4.4, 33.4), 32: (-7.6, 31.2), 35: (-15.6, 21.4), 38: (-17.8, 11.6), 42: (-19.3, 2), 46: (-18.8, -8), 49: (-14.8, -17.8)}
ORL_CRISTA = {0: (-5.0, -15.8), 3: (-.6, -15.9), 6: (4.0, -13.6), 10: (8.0, -8.6), 16: (9.8, -.4), 22: (8.5, 8.2), 26: (5.2, 14.2), 29: (-1.2, 15.9), 32: (-7.0, 15.0), 35: (-10.8, 11.2), 38: (-11.6, 5.0), 42: (-11.6, -1.6), 46: (-11.2, -6.6), 49: (-8.6, -13)}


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
    f = {4: .90, 5: .77, 6: .57, 7: .38, 8: .17, 9: 0.}; tras = np.interp(k, [0, 3, 32, 35.5, 49, 52], [.5, 1, 1, 0, 0, .5])[:, None]
    for i, e in f.items(): X[A[i]] = de_frente(K + (O - K) * e)[0]
    X[A[10]] = de_frente(K + (N - K) * .5)[0]; X[A[11]] = de_frente(N)[0]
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
    for _ in range(16): ie = np.minimum(ie, (np.roll(ie, 1) + 2 * ie + np.roll(ie, -1)) / 4 + .012)   # (an even line: where it jumped from the free shell to the root of the bowl, the back of the ear had steps)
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
    X[M[1:-1, 1:-1].ravel()] = de_frente(Q[1:-1, 1:-1].reshape(-1, 2))[0]; return [A[i] for i in range(12)] + [M[1:-1, 1:-1].ravel()]


# the few places that hold the rest of the head, (column, row): (x, y, z) of the quiet head, in the frame of the numbers; each falls on the skin where it is nearest. Half a head: the other is its mirror.
GUIAS = {
    # the middle, from under the collar to the edge of the cap (the border well down the chest and the back: a collar that opens shows skin, never a hole)
    (0, 0): (0, -300, 66), (0, 3): (0, -212, 42), (0, 5): (0, -186, 30), (0, 8): (0, -152, 36), (0, 11): (0, -124, 45), (0, 13): (0, -119, 60), (0, 15): (0, -114, 76), (0, 17): (0, -106, 90), (0, 19): (0, -96, 93), (0, 22): (0, -83, 91),
    (0, 30): (0, -56.5, 99), (0, 33): (0, -46.5, 98), (0, 34): (0, -45.4, 101), (0, 36): (0, -44, 107), (0, 38): (0, -42.4, 112), (0, 40): (0, -36.5, 116), (0, 42): (0, -30, 113), (0, 45): (0, -20, 106), (0, 48): (0, -11, 98), (0, 53): (0, 3, 90), (0, 58): (0, 16, 89), (0, 63): (0, 46, 92), (0, 68): (0, 80, 80),
    # the wing of the nose: its groove, its crest
    (9, 30): (34, -57, 80), (9, 33): (20.5, -48, 88), (9, 35): (19, -43.5, 90), (9, 37): (19, -39, 90), (9, 39): (18.3, -34.5, 90), (9, 41): (16.5, -30.5, 92), (9, 44): (19, -24, 86), (6, 33): (11, -47.5, 95), (6, 35): (13.6, -44.6, 96), (6, 37): (14.6, -40.5, 99), (6, 39): (13.8, -35, 100), (6, 41): (11.5, -30.5, 101), (3, 33): (6, -47, 97), (3, 38): (6.5, -40, 109), (3, 40): (7, -36, 110), (3, 42): (6.6, -30, 107), (1, 34): (3, -45.6, 100), (1, 37): (3.6, -43.4, 109),
    # the socket
    (3, 48): (13, -15, 84), (3, 53): (9, 1, 86), (3, 58): (11, 16, 86), (10, 48): (32, -18, 82), (17, 48): (52, -17, 66), (17, 53): (56.5, 1, 60), (17, 58): (52, 17, 68), (10, 58): (31, 19, 86),
    # the mouth's block, the cheek, the jaw
    (9, 22): (31, -84, 80), (9, 26): (36, -70, 80), (17, 30): (57, -52, 55), (17, 22): (50, -80, 45), (17, 17): (40, -104, 48), (17, 13): (34, -114, 30), (17, 36): (60, -40, 55), (17, 42): (59, -28, 58), (9, 17): (24, -106, 80), (9, 13): (20, -119, 52),
    # the neck
    (17, 11): (42, -124, 12), (17, 8): (52, -145, 2), (17, 5): (66, -176, -10), (17, 3): (92, -190, -20), (17, 0): (150, -240, -22), (9, 8): (24, -150, 28), (9, 5): (34, -184, 20), (9, 0): (84, -292, 50),
    (26, 0): (120, -238, -92), (26, 5): (66, -166, -52), (26, 8): (62, -142, -40), (26, 11): (62, -120, -34), (26, 17): (62, -92, -28), (26, 22): (64, -72, -24), (26, 30): (68, -58, -14),
    (35, 0): (0, -250, -124), (35, 5): (0, -166, -92), (35, 8): (0, -142, -84), (35, 11): (0, -122, -78), (35, 17): (0, -98, -74), (35, 22): (0, -82, -73), (35, 30): (0, -62, -76), (35, 36): (0, -46, -84), (35, 46): (0, -14, -100), (35, 56): (0, 24, -103), (35, 68): (0, 72, -88),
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
    for sg in (1, -1): orl[G.aneis['orelha', sg][[0, 1, 2]].ravel()] = True; orl[G.aneis['orelha', sg][[5, 6, 8, 10, 11]].ravel()] = True; orl[G.aneis['orelha', sg][3:, list(range(35, 52)) + [0]].ravel()] = True; orl[G.aneis['orelha_c', sg].ravel()] = True
    nariz = np.array([k[0] == 'g' and abs(k[1]) <= 9 and 33 <= k[2] <= 46 for k in G.nomes]); borda = np.array([k[0] == 'g' and k[2] == 0 for k in G.nomes])
    for i in range(80):
        solta = ~fino & ~borda & ~(nariz & fixo) if i > 25 else ~fixo; Y = X + .55 * (W @ X - X); X[solta] = Y[solta]
        if i > 60: Y = X + .4 * (W @ X - X); X[orl] = C.pousa(Y[orl], 1, .3)[0]
        if i % 2 or i > 70: q, _ = C.pousa(X[~fino], 1, .5); X[~fino] = q
        X = (X + X[m] * [-1, 1, 1]) / 2; X[meio, 0] = 0
    X[~fino] = C.pousa(X[~fino], 3, .3)[0]; dentro = np.zeros(n, bool)
    for sg in (1, -1): dentro[G.aneis['olho', sg][3:].ravel()] = True; dentro[G.aneis['orelha', sg][3:8, 1:34].ravel()] = True; dentro[G.aneis['narina', sg][2:].ravel()] = True; dentro[G.aneis['narina_c', sg].ravel()] = True
    dentro[G.aneis['linha', 1]] = True; dentro[G.aneis['boca', 1][3:].ravel()] = True; conta('  avessos', desfaz(G, C, X, dentro, 60)); X = (X + X[m] * [-1, 1, 1]) / 2; return X


# ------------------------------------------------------------------ from the quiet head to a person ------------------------------------------------------------------
def marcos(C):
    """Places every face has, straight from its numbers: what the lines of the eyes, the mouth, the nostrils and the ears do not say."""
    P = C.P; M = [(0, P['ponta_y'], P['ponta_z']), (0, P['nariz_sub_y'], P['nariz_sub_z']), (0, P['glabela_y'], P['glabela_z']), (0, P['queixo_y'], P['queixo_z'] + 14), (0, P['queixo_y'] - 14, P['queixo_z']), (0, P['laringe_y'], P['laringe_z'] + 8), (0, P['fossa_y'], P['fossa_z'])]
    for y in (-30, -18, -6, 4): M.append((0, y + (P['ponta_y'] + 37.45) * min(1, max(0, (4 - y) / 34)), C.T('nariz_z', y)[0]))
    for sg in (1, -1):
        M += [(sg * P['asa_x'], P['asa_y'], P['asa_z']), (sg * (P['asa_x'] + 7.4), P['asa_y'] - .4, P['asa_z'] - 7), (sg * (P['asa_x'] + 5.2), P['asa_y'] + 7.6, P['asa_z'] - 4), (sg * P['maca_x'], P['maca_y'], P['maca_z'] + P['maca_r'])]
        for z in (8, 25, 45, 65): M.append((sg * (46 - .3 * z), C.T('mandibula', z)[0], z))
        for y in (-98, -65, -25, 10, 40): z = float(C.T('rosto_z', y)[0]); M.append((sg * float(C.T('rosto_l', y)[0]), y, z))
        for x in (14, 30, 46): M.append((sg * x, P['arcada_y'] - .1 * (x - 30), P['arcada_z'] + 4 - .012 * x * x))
        for y in (-204, -174, -145, -115): M += [(sg * float(C.T('tronco_l', y)[0]), y, float(C.T('tronco_z', y)[0]))]
        M += [(sg * P['cranio_l'], P['cranio_y'], P['cranio_z'])]
    for y in (-204, -174, -145, -115): M += [(0, y, float(C.T('tronco_b', y)[0]))]
    return np.array(M + [(0, P['cranio_y'], P['cranio_z'] - P['cranio_b']), (0, P['cranio_y'] + P['cranio_a'], P['cranio_z']), (0, P['cranio_y'], P['cranio_z'] + P['cranio_f'])], float)


def quadro_orelha(L, sg):
    em = L.orelha(sg); o = em(0., 0., 0.); return np.stack([em(1., 0., 0.) - o, em(0., 1., 0.) - o, em(0., 0., 1.) - o], 1), o


def leva(G, X0, C0, C, conta=print):
    """The cage carried from the quiet head to a person: its lines go to that person's lines, the ear by its own frame, the rest by the smoothest way between; then it settles into the shape it was woven in,
    turned and stretched as little as may be, on this skin."""
    from scipy.interpolate import RBFInterpolator
    n = G.n; L0, L1 = Linhas(C0), Linhas(C); D0, D1 = np.full((n, 3), np.nan), np.full((n, 3), np.nan); C0.poe(); U0 = C0.dobra(X0); m0 = marcos(C0); fixa = np.zeros(n, bool); junto = np.zeros(n, bool)
    for sg in (1, -1): poe_olho(C0, L0, G, D0, sg); poe_narina(C0, L0, G, D0, sg)
    poe_boca(C0, L0, G, D0); A0 = [quadro_orelha(L0, sg) for sg in (1, -1)]
    C.poe(); m1 = marcos(C)
    for sg in (1, -1): poe_olho(C, L1, G, D1, sg); poe_narina(C, L1, G, D1, sg)
    poe_boca(C, L1, G, D1); T = np.full((n, 3), np.nan); lo = C.P['orelha_lobulo']; orl = []
    for sg, (A, o) in zip((1, -1), A0):
        ids = np.unique(np.r_[G.aneis['orelha', sg][3:].ravel(), G.aneis['orelha', sg][1:3, 3:33].ravel(), G.aneis['orelha_c', sg].ravel()]); f = np.linalg.solve(A, (U0[ids] - o).T).T; f[:, 1] -= 1.1 * lo * sst(-17, -28, f[:, 1]); B, p = quadro_orelha(L1, sg); T[ids] = f @ B.T + p; orl.append(ids)
    # (the shell of the ear is a line too: left to the net alone its rim shrinks, and the lobe with it)
    k_ = np.arange(1, 34)
    for sg in (1, -1): E1 = np.full((n, 3), np.nan); poe_orelha(C, L1, G, E1, sg); ids = G.aneis['orelha', sg][3:12][:, k_].ravel(); D1[ids] = E1[ids]
    orl = np.concatenate(orl); fixa[np.isfinite(D1[:, 0])] = True
    for sg in (1, -1): fixa[G.aneis['narina', sg][0]] = False; D1[G.aneis['narina', sg][0]] = np.nan
    d = np.where(fixa)[0]; T[d] = C.dobra(D1[d])
    # the smoothest way between: the displacement in the frame of the numbers
    amostra = np.r_[d[::3], orl[::4]]; amostra = amostra[np.linalg.norm(T[amostra] - U0[amostra], axis=1) < 30]; Q = np.r_[U0[amostra], m0]; V = np.r_[T[amostra] - U0[amostra], m1 - m0]; Q, iu = np.unique(np.round(Q, 2), axis=0, return_index=True); V = V[iu]
    W = U0 + RBFInterpolator(Q, V, kernel='linear', smoothing=.5, neighbors=None)(U0); W[orl] = T[orl]; W[d] = T[d]; X = C.mundo(W); X[d] = D1[d]; livre = ~fixa
    # settled: every point's star of threads wants to be the woven one, turned (and, whole, as big as this head)
    F = G.F; a = np.r_[F.ravel(), F[:, 0], F[:, 1]]; b = np.r_[np.roll(F, -1, 1).ravel(), F[:, 2], F[:, 3]]; w = np.r_[np.ones(4 * len(F)) * .5, np.ones(2 * len(F)) * .35]; i, j, w = np.r_[a, b], np.r_[b, a], np.r_[w, w]; esc = C.e / C0.e; l0 = np.linalg.norm(X0[i] - X0[j], axis=1); w = w / np.maximum(l0, .3)
    K = coo_matrix((w, (i, j)), shape=(n, n)).tocsr(); Lp = (diags(np.asarray(K.sum(1)).ravel()) - K).tocsr(); S = splu((Lp[livre][:, livre] + diags(np.full(livre.sum(), .06))).tocsc()); e0 = (X0[i] - X0[j]) * esc
    X[livre] = C.pousa(X[livre], 4, .5)[0]; X[orl] = C.mundo(T[orl]) if 0 else X[orl]
    for it in range(14):
        e1 = X[i] - X[j]; cov = np.zeros((n, 3, 3)); np.add.at(cov, i, w[:, None, None] * e1[:, :, None] * e0[:, None, :]); U, s_, Vt = np.linalg.svd(cov); dt = np.linalg.det(U @ Vt); U[:, :, 2] *= np.sign(dt)[:, None]; R = U @ Vt
        r = .5 * np.einsum('ijk,ik->ij', R[i] + R[j], e0) * w[:, None]; B = np.zeros((n, 3)); np.add.at(B, i, r); Y = S.solve((B[livre] - Lp[livre][:, fixa] @ X[fixa]) + .06 * X[livre]); X[livre] = C.pousa(Y, 3, .3)[0]
    preso = fixa.copy()
    for sg in (1, -1): preso[G.aneis['orelha', sg][3:8, 1:34].ravel()] = True
    conta('  avessos', desfaz(G, C, X, preso, 60)); return X


# ------------------------------------------------------------------ the unfolded skin ------------------------------------------------------------------
CORTE_Q = 6  # how far over the crown the seam comes: from the nape (CAPL) to here


def costura(G):
    """The cage cut into three skins — the head with the neck, and each ear — along a line that goes up the nape to the crown, under the hair, and round the root of each ear. Returns the quads by the split
    points (wedges), and each wedge's point of the cage."""
    linha_ = [G.g(H, j) for j in range(J + 1)] + [G.capa(CAPF, q) for q in range(CAPL - 1, CORTE_Q - 1, -1)]; corte = set()
    for a, b in zip(linha_, linha_[1:]): corte.add((a, b)); corte.add((b, a))
    for sg in (1, -1):
        r = G.aneis['orelha', sg][1]
        for a, b in zip(r, np.roll(r, -1)): corte.add((a, b)); corte.add((b, a))
    F = G.F; n = len(F); dono = {}; pai = list(range(4 * n))
    def raiz(i):
        while pai[i] != i: pai[i] = pai[pai[i]]; i = pai[i]
        return i
    for f in range(n):
        for k in range(4): dono[int(F[f, k]), int(F[f, (k + 1) % 4])] = (f, k)
    for (a, b), (f, k) in dono.items():
        o = dono.get((b, a))
        if o and (a, b) not in corte: g, m = o; pai[raiz(4 * f + k)] = raiz(4 * g + (m + 1) % 4); pai[raiz(4 * f + (k + 1) % 4)] = raiz(4 * g + m)
    r = np.array([raiz(i) for i in range(4 * n)]); u, inv = np.unique(r, return_inverse=True); return inv.reshape(n, 4).astype(np.int32), F.ravel()[u]


def desdobra(X, T, escala, voltas=60, conta_=None):
    """A piece of skin laid flat as rigidly as may be (each triangle turned, none pulled more than its neighbours ask), each as big as escala says. T: triangles, over the points X; the longest border goes
    first to a circle, so that nothing starts folded."""
    n = len(X); e = {}; 
    for t in T:
        for k in range(3): e[int(t[k]), int(t[(k + 1) % 3])] = 1
    prox = {a: b for a, b in e if (b, a) not in e}; laços = []; vis = set()
    for s in list(prox):
        if s in vis: continue
        l = [s]; vis.add(s); p = prox[s]
        while p != s: l.append(p); vis.add(p); p = prox[p]
        laços.append(l)
    comp = lambda l: np.linalg.norm(X[l] - X[np.roll(l, -1)], axis=1).sum(); laços.sort(key=comp, reverse=True); fora = np.array(laços[0]); c = np.r_[0, np.cumsum(np.linalg.norm(X[fora] - X[np.roll(fora, -1)], axis=1))]; f = 2 * np.pi * c[:-1] / c[-1]
    # nothing folded: the other holes closed by a point, every point at the middle of its neighbours
    m = n + len(laços) - 1; I, J_ = np.array(list(e)).T; ex = [(a, n + i) for i, l in enumerate(laços[1:]) for a in l]; I = np.r_[I, J_, [a for a, _ in ex], [b for _, b in ex]].astype(int); J_ = np.r_[J_, np.array(list(e)).T[0], [b for _, b in ex], [a for a, _ in ex]].astype(int)
    A = coo_matrix((np.ones(len(I)), (I, J_)), shape=(m, m)).tocsr(); A.data[:] = 1; Lp = (diags(np.asarray(A.sum(1)).ravel()) - A).tocsr(); fx = np.zeros(m, bool); fx[fora] = True; U = np.zeros((m, 2)); R0 = c[-1] / 6.28; U[fora] = R0 * np.stack([np.cos(f), np.sin(f)], 1); U[~fx] = splu(Lp[~fx][:, ~fx].tocsc()).solve(-Lp[~fx][:, fx] @ U[fx]); UC = U[n:]; U = U[:n]
    # (the holes stay closed by a loose sheet all along: without it the two sides of the ear's slit slide one over the other, with no triangle folded)
    nr, tr = n, len(T); conta_ = np.ones(n) if conta_ is None else conta_
    if len(laços) > 1:
        folha = np.array([(b, a, n + i) for i, l in enumerate(laços[1:]) for a, b in zip(l, np.roll(l, -1))]); X = np.r_[X, [X[l].mean(0) for l in laços[1:]]]; escala = np.r_[escala, [escala[l].mean() for l in laços[1:]]]; T = np.r_[T, folha]; U = np.r_[U, UC]; n = len(X); conta_ = np.r_[conta_, np.full(len(laços) - 1, .01)]
    # each triangle in its own plane, at its size
    a, b, c3 = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]; sx = nrm(b - a); nz = nrm(np.cross(b - a, c3 - a)); sy = np.cross(nz, sx); es = escala[T].mean(1); loc = np.zeros((len(T), 3, 2)); loc[:, 1, 0] = np.linalg.norm(b - a, axis=1); loc[:, 2, 0] = ((c3 - a) * sx).sum(1); loc[:, 2, 1] = ((c3 - a) * sy).sum(1); loc *= es[:, None, None]
    A2 = loc[:, 1, 0] * loc[:, 2, 1]; peso = np.abs(A2) / 2 / es ** 2 * conta_[T].mean(1); peso[tr:] *= .02; peso /= peso.sum(); Li = np.linalg.inv(np.stack([loc[:, 1], loc[:, 2]], 2)); nt = len(T)
    # the slope of the map in each triangle, from the points: J = sum U_k g_k
    g = np.stack([-(Li[:, 0] + Li[:, 1]), Li[:, 0], Li[:, 1]], 1)  # (t, k, 2)
    li = np.repeat(np.arange(nt), 3); Dx = coo_matrix((g[:, :, 0].ravel(), (li, T.ravel())), shape=(nt, n)).tocsr(); Dy = coo_matrix((g[:, :, 1].ravel(), (li, T.ravel())), shape=(nt, n)).tocsr()
    jac = lambda U: np.stack([Dx @ U, Dy @ U], 2)
    def energia(U): Jc = jac(U); d = Jc[:, 0, 0] * Jc[:, 1, 1] - Jc[:, 0, 1] * Jc[:, 1, 0]; q = (Jc ** 2).sum((1, 2)); return np.inf if (d <= 1e-12).any() else float((peso * (q + q / d ** 2)).sum())
    if (np.linalg.det(jac(U)) < 0).mean() > .5: U = U * [1, -1]
    U = U * math.sqrt(np.abs(A2).sum() / max(1e-9, np.abs(np.linalg.det(jac(U)) * A2).sum())); E = energia(U)
    # step by step to the least pull (the symmetric energy: squeezed costs as much as stretched), never through a folded triangle
    cara = conta_[T].mean(1) > 1; cara[tr:] = False
    for it in range(voltas):
        if it in (30, 50, 70):  # (whoever is pulled out of shape on the face speaks louder: the pull goes where nobody looks)
            sv = np.linalg.svd(jac(U), compute_uv=False); peso = peso * np.where(cara, np.clip((sv[:, 0] / sv[:, 1] / 1.3) ** 3, 1, 5), 1); peso /= peso.sum(); E = energia(U)
        Q, sv, Vt = np.linalg.svd(jac(U)); sv = np.maximum(sv, 1e-6); sw = np.sqrt(np.where(np.abs(sv - 1) < 1e-4, 4, (sv - sv ** -3) / np.where(np.abs(sv - 1) < 1e-4, 1, sv - 1))); sw = np.minimum(sw, 1e4); W = np.einsum('tij,tj,tkj->tik', Q, sw, Q); R = Q @ Vt; r = np.sqrt(peso)
        d = lambda i, k: diags(W[:, i, k] * r)
        M_ = vstack([hstack([d(i, 0) @ D, d(i, 1) @ D]) for i in (0, 1) for D in (Dx, Dy)]).tocsr(); WR = W @ R; rhs = np.concatenate([WR[:, i, c] * r for i in (0, 1) for c in (0, 1)])
        N = (M_.T @ M_).tocsc(); lam = 1e-9 * N.diagonal().mean() + 1e-10; u = U.T.ravel(); V = splu((N + diags(np.full(2 * n, lam))).tocsc()).solve(M_.T @ rhs + lam * u).reshape(2, n).T; P_ = V - U
        # how far before a triangle dies
        a0, b0 = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]; a1, b1 = P_[T[:, 1]] - P_[T[:, 0]], P_[T[:, 2]] - P_[T[:, 0]]; cz = lambda p, q: p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]; A_, B_, C_ = cz(a1, b1), cz(a0, b1) + cz(a1, b0), cz(a0, b0); D_ = np.sqrt(np.maximum(B_ ** 2 - 4 * A_ * C_, 0)); ok = B_ ** 2 - 4 * A_ * C_ >= 0
        qq = -.5 * (B_ + np.where(B_ >= 0, 1, -1) * D_); r1, r2 = qq / np.where(np.abs(A_) < 1e-14, np.nan, A_), C_ / np.where(np.abs(qq) < 1e-14, np.nan, qq); rr = np.concatenate([r1[ok], r2[ok]]); rr = rr[np.isfinite(rr) & (rr > 0)]; h = min(1., .8 * rr.min()) if len(rr) else 1.; ant = E
        for _ in range(14):
            E1 = energia(U + h * P_)
            if E1 < E: U = U + h * P_; E = E1; break
            h *= .6
        if ant - E < 2e-6 * ant and it > 72: break
    Jc = jac(U)[:tr]; return U[:nr], np.linalg.svd(Jc, compute_uv=False), int((np.linalg.det(Jc) <= 0).sum())


def uv_da_gaiola(G, X, conta=print):
    """The uv, once for everybody. A wedge is a point of one skin; returns the quads by wedges, the wedge's point, its uv (0 … 1, v up), and the stretch of each triangle."""
    Fw, dono = costura(G); nw = len(dono); T = np.concatenate([Fw[:, [0, 1, 2]], Fw[:, [0, 2, 3]]]); Xw = X[dono]; pai = np.arange(nw)
    from scipy.sparse.csgraph import connected_components
    k, rot = connected_components(coo_matrix((np.ones(3 * len(T)), (T.ravel(), np.roll(T, -1, 1).ravel())), shape=(nw, nw)), directed=False); tam = np.bincount(rot); cab = np.argmax(tam)
    # how dense: the face three times the skull; the eyes and the lips a little more; what is never seen, little
    y, z, x = Xw[:, 1], Xw[:, 2], np.abs(Xw[:, 0]); frente_ = sst(-5, 45, z) * sst(82, 40, y) * sst(-128, -112, y); d = .40 + .60 * frente_; olho = np.exp(-(((x - 31) / 20) ** 2 + ((y - 0) / 12) ** 2) ** 2); boca = np.exp(-((x / 30) ** 2 + ((y + 68) / 14) ** 2) ** 2) * sst(60, 80, z); nariz = np.exp(-((x / 18) ** 2 + ((y + 36) / 20) ** 2) ** 2) * sst(80, 95, z)
    d = np.maximum(d, .40 + .28 * sst(-175, -130, y) * sst(-60, 20, z) * (y < -100)); d *= 1 + .22 * np.maximum(np.maximum(olho * sst(35, 60, z), boca), nariz); d *= 1 - .55 * sst(-185, -215, y); 
    buraco = np.zeros(nw, bool)
    for nome, sg in G.aneis:
        A = G.aneis[nome, sg]
        if nome == 'olho': buraco |= np.isin(dono, A[11:].ravel())
        if nome == 'narina': buraco |= np.isin(dono, A[3:].ravel())
        if nome == 'narina_c': buraco |= np.isin(dono, A[1:-1, 1:-1].ravel())
    U = np.zeros((nw, 2)); esticado = np.ones((len(T), 2))
    A_ = coo_matrix((np.ones(6 * len(T)), (np.r_[T.ravel(), np.roll(T, -1, 1).ravel()], np.r_[np.roll(T, -1, 1).ravel(), T.ravel()])), shape=(nw, nw)).tocsr(); A_.data[:] = 1
    for i in range(6): d = .5 * d + .5 * (A_ @ d) / np.maximum(np.asarray(A_.sum(1)).ravel(), 1)
    d[buraco] *= .45; conta_ = np.where(buraco, .02, .35 + 1.4 * frente_); ilhas = []
    for c in np.argsort(-tam):
        if tam[c] < 50: continue
        t = np.where(rot[T[:, 0]] == c)[0]; ids = np.unique(T[t]); m = np.full(nw, -1); m[ids] = np.arange(len(ids)); u, s, vir = desdobra(Xw[ids], m[T[t]], d[ids] if c == cab else np.full(len(ids), .74), 90, conta_[ids]); esticado[t] = s; f = t[~buraco[T[t]].any(1) & ((frente_[T[t]].mean(1) > .7) | (c != cab))]; an = esticado[f, 0] / np.maximum(esticado[f, 1], 1e-6); conta('  ilha', len(ids), 'viradas', vir, 'torta p50 p95 p99 max', np.round(np.percentile(an, [50, 95, 99, 100]), 2))
        # upright: what is up on the skin is up in the picture
        p = u - u.mean(0); q = Xw[ids]; w = np.where(q[:, 2] > 40, 1., .02) if c == cab else np.ones(len(ids)); w /= w.sum(); p = u - w @ u; h = q[:, 1] - w @ q[:, 1]; g = np.linalg.lstsq(p * w[:, None] ** .5, h * w ** .5, rcond=None)[0]; a = math.atan2(g[0], g[1]); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); U[ids] = p @ R.T; ilhas.append((c, ids))
    U = arruma(U, T, rot, ilhas); k = tinta(U, T, 1024)[0].sum(); p = U[T]; p, q = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; ar = np.abs(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]).sum() / 2; conta('  o quadrado: %.1f%% cheio; pele sobre pele %.2f%%' % (100 * ar, 100 * (1 - k / (ar * 1024 ** 2))))
    return Fw, dono, U, T, esticado, d, buraco, rot


def arruma(U, T, rot, ilhas, r=256, borda=5):
    """The three skins in the square, the head as big as the ears let it be (found by trying: each ear, turned every way, in the first free corner)."""
    from scipy.signal import fftconvolve
    from scipy.ndimage import binary_dilation
    def mancha(u, t, k): T_, B = np.zeros(r * r, np.int32), np.zeros(r * r * 2, F32); p = np.ascontiguousarray(u * k * r, F32); cb.lib().tinta(_p(p), _p(np.ascontiguousarray(t.astype(np.int32))), _l(len(t)), _l(r), _p(T_), _p(B)); return binary_dilation(T_.reshape(r, r) >= 0, iterations=2)
    cab = ilhas[0]; u0 = U[cab[1]] - U[cab[1]].min(0); lado = u0.max(0); m = np.full(len(U), -1); melhor = None
    for esc in np.arange(1., .7, -.02):
        k = esc / lado.max() * (1 - 2 * borda / 1024); base = np.zeros((len(U), 2)); 
        for dx in (0, .5, 1):
            for dy in (0, 1):
                V = np.full((len(U), 2), 0.); livre = 1 - lado * k - 2 * borda / 1024
                if (livre < -1e-6).any(): continue
                V[cab[1]] = u0 * k + borda / 1024 + livre * [dx, dy]; m[cab[1]] = np.arange(len(cab[1])); occ = mancha(V, T[rot[T[:, 0]] == cab[0]], 1.); ok = True
                for c, ids in ilhas[1:]:
                    t = T[rot[T[:, 0]] == c]; achou = None
                    for a in np.arange(0, 2 * np.pi, np.pi / 10):
                        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); q = U[ids] @ R.T; q = (q - q.min(0)) * k; W = np.zeros((len(U), 2)); W[ids] = q + 3 / r; im = mancha(W, t, 1.); hh = np.where(im.any(1))[0].max() + 2; ww = np.where(im.any(0))[0].max() + 2; ker = im[:hh, :ww]; cv = fftconvolve(occ.astype(float), ker[::-1, ::-1].astype(float), mode='valid'); y, x = np.where(cv < .5)
                        if len(y): achou = (q + 3 / r + np.array([x[0], y[0]]) / r); break
                    if achou is None: ok = False; break
                    V[ids] = achou; occ |= mancha(V, t, 1.)
                if ok: return V
    raise SystemExit('malha.py: as orelhas não couberam ao lado da cabeça')


# ------------------------------------------------------------------ triangles, levels, normals ------------------------------------------------------------------
NIVEIS = (5000, 1200)


def triangula(Fw, dono, XS):
    """Each quad cut by the thread that folds least, over all the heads."""
    a = 0.; 
    for X in XS:
        q = X[dono[Fw]]; n = lambda i, j, k: nrm(np.cross(q[:, j] - q[:, i], q[:, k] - q[:, i])); a = a + (n(0, 1, 2) * n(0, 2, 3)).sum(1) - (n(1, 2, 3) * n(1, 3, 0)).sum(1)
    A = a >= -.02; T = np.empty((2 * len(Fw), 3), np.int32); T[0::2] = np.where(A[:, None], Fw[:, [0, 1, 2]], Fw[:, [1, 2, 3]]); T[1::2] = np.where(A[:, None], Fw[:, [0, 2, 3]], Fw[:, [1, 3, 0]]); return T


def afina(G, T, Fw, dono, U):
    """The fine points enter the near net: a quad that has a middle opens in eight round it, and a neighbour is cut where its thread is. Gives the triangles, the quad of each, and the points and the uv with the new ones at their end."""
    fio = {tuple(p): G.n0 + i for i, p in enumerate(G.fios.tolist())}; meio = {k: G.n0 + len(G.fios) + i for i, k in enumerate(G.finos.tolist())}; dono, U, novo, S, de = dono.tolist(), list(U), {}, [], []
    def no(a, b):
        p = fio.get((min(dono[a], dono[b]), max(dono[a], dono[b]))); k = (min(a, b), max(a, b))
        if p is None: return None
        if k not in novo: novo[k] = len(dono); dono.append(p); U.append((U[a] + U[b]) / 2)
        return novo[k]
    for k, q in enumerate(Fw.tolist()):
        if k in meio:
            c = sum(U[i] for i in q) / 4; l = [np.linalg.det(np.stack([U[q[i]] - c, U[q[(i + 1) % 4]] - c])) for i in range(4)]
            if min(l) * max(l) <= 0: c = sum(U[i] for i in set(T[2 * k].tolist()) & set(T[2 * k + 1].tolist())) / 2   # (a quad like an arrowhead: its middle is outside, the middle of its own diagonal is not)
            v = [x for i in range(4) for x in (q[i], no(q[i], q[(i + 1) % 4]))]; o = len(dono); dono.append(meio[k]); U.append(c); t = [(o, v[i], v[(i + 1) % 8]) for i in range(8)]
        else:
            t = []
            for a, b, c in T[2 * k:2 * k + 2].tolist():
                m = [no(a, b), no(b, c), no(c, a)]; n = sum(x is not None for x in m)
                while n and not (m[0] is not None and (n != 2 or m[1] is not None)): a, b, c = b, c, a; m = m[1:] + m[:1]
                t += [[(a, b, c)], [(a, m[0], c), (m[0], b, c)], [(m[0], b, m[1]), (a, m[0], m[1]), (a, m[1], c)], [(a, m[0], m[2]), (m[0], b, m[1]), (m[2], m[1], c), (m[0], m[1], m[2])]][n]
        S += t; de += [k] * len(t)
    return np.array(S, np.int32), np.array(de, np.int32), np.array(dono, np.int64), np.array(U)


def escondidos(G):
    """The points nobody sees: inside the lids, the nostrils, the line of the mouth."""
    e = np.zeros(G.n, bool)
    for sg in (1, -1): e[G.aneis['olho', sg][11:].ravel()] = True; e[G.aneis['narina', sg][2:].ravel()] = True; e[G.aneis['narina_c', sg].ravel()] = True
    e[G.aneis['linha', 1]] = True; return e


def niveis(G, T, dono, U, XS):
    """The coarser levels: the same points, fewer of them, chosen for every head at once (malha.c, reduz)."""
    n = G.n; peso = np.ones(n, F32); Y = np.mean(XS, axis=0); x, y, z = Y.T
    peso *= 1 + 3 * np.exp(-((x / 20) ** 2 + ((y + 33) / 22) ** 2)) * (z > 70) + 2 * np.exp(-((x / 32) ** 2 + ((y + 68) / 13) ** 2)) * (z > 60) + 2.5 * np.exp(-((x / 30) ** 2 + ((y + 100) / 14) ** 2)) * (z > 50); peso *= 1 - .75 * sst(-160, -200, y); peso *= 1 - .4 * sst(55, 90, y)
    for sg in (1, -1): A = G.aneis['olho', sg]; peso[A[4:8].ravel()] = 5; peso[A[8:11].ravel()] = 9; A = G.aneis['orelha', sg]; peso[A[2:].ravel()] = 1.3; peso[A[3:6].ravel()] = 3
    peso[G.aneis['boca', 1][3:].ravel()] = 4; peso[escondidos(G)] = .03; V = np.ascontiguousarray(np.stack(XS), F32); f = np.ascontiguousarray(dono[T].astype(np.int32)); w = np.ascontiguousarray(T.astype(np.int32)); alvo = np.array(NIVEIS, np.int64); S = np.zeros((sum(NIVEIS) + 64, 3), np.int32); SN = np.zeros(2, np.int64); trava = np.zeros(n, np.uint8)
    k = cb.lib().reduz(_p(V), _l(len(XS)), _l(n), _p(np.ascontiguousarray(U * 1024, F32)), _p(f), _p(w), _l(len(T)), _p(peso), _p(trava), _p(alvo), _l(2), _p(S), _p(SN)); 
    if k != 2: raise SystemExit('malha.py: os níveis pararam no meio (%d, %s)' % (k, SN))
    return [T, S[:SN[0]].copy(), S[SN[0]:SN[0] + SN[1]].copy()]


def normais(X, F, dono=None):
    """The mesh's own soft normals (by angle and area), a point of the cage each."""
    n = np.zeros_like(X); f = dono[F] if dono is not None else F
    for k in range(3): a, b, c = X[f[:, k]], X[f[:, (k + 1) % 3]], X[f[:, (k + 2) % 3]]; u, v = b - a, c - a; w = np.cross(u, v); ang = np.arctan2(np.linalg.norm(w, axis=1), (u * v).sum(1)); np.add.at(n, f[:, k], nrm(w) * ang[:, None])
    return nrm(n)


def macia(G, N, L):
    """At the corners of the mouth the rings close to nothing: there one soft normal for them all, or each little facet is a glint."""
    t = np.abs(L.boca()[0]); A = G.aneis['boca', 1]; m = np.zeros(G.n); m[A[4:].ravel()] = np.tile(sst(.86, .95, t), len(A) - 4); m[G.aneis['linha', 1][[0, 1, 2, -3, -2, -1]]] = (1, 1, .5, .5, 1, 1); W = G.viz(); W = diags(1 / np.asarray(W.sum(1)).ravel()) @ W; Y = N.copy()
    for _ in range(14): Y = np.where(m[:, None] > 0, nrm(.3 * Y + .7 * (W @ Y)), Y)
    return nrm(N * (1 - m[:, None]) + Y * m[:, None])


def macia_orelha(G, X, N, f, voltas=5):
    """In the shell of the ear the net's own ways out jumped from thread to thread (folds of two millimetres on threads of three), and the relief, read between two texels that spoke in two different frames, came out in scratches: there the ways
    out are softened, and the relief says the rest."""
    o = np.zeros(G.n, bool)
    for sg in (1, -1): o[G.aneis['orelha', sg][2:].ravel()] = True; o[G.aneis['orelha_c', sg].ravel()] = True
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.r_[e, e[:, ::-1]]; w = 1 / (np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) + .5); A = coo_matrix((w, (e[:, 0], e[:, 1])), shape=(G.n, G.n)).tocsr(); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1e-9)) @ A; N = N.copy()
    for _ in range(voltas): N[o] = nrm(.4 * N + .6 * (A @ N))[o]
    return N


SULCO = dict(pai=((21, -120, 46), (20, -160, 38)))  # beside his larynx the clay fell eleven millimetres in eight; the new one is a slope already, and half of the easing does (from, to; in the head's own numbers, with its scale)


def alisa(X, N, T, q, e=1., s=6.):
    """That wall was an edge: by the fire it parted the neck with a black hook, hard on both its sides, and a shade may be hard toward the light, never on both. There the skin takes the mean height of what lies round it and the wall becomes a slope.
    X, N, T: points, their ways out, triangles; q: who. Gives the points, and how much each was eased."""
    if q not in SULCO: return X, np.zeros(len(X))
    from scipy.spatial import cKDTree
    a, b = np.array(SULCO[q], float) / e; u = np.clip((X - a) @ (b - a) / ((b - a) ** 2).sum(), 0, 1); w = .5 * sst(25, 11, np.linalg.norm(X - a - u[:, None] * (b - a), axis=1)) * sst(-.75, -.55, N[:, 1]); ar = np.zeros(len(X)); f = np.linalg.norm(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), axis=1)
    for k in range(3): np.add.at(ar, T[:, k], f)
    Y = X.copy(); perto = [(i, np.array(v)) for i, v in zip(np.where(w > .01)[0], cKDTree(X).query_ball_point(X[w > .01], 3 * s))]; perto = [(i, v[(N[v] @ N[i] > .1) & (N[v, 1] > -.78)]) for i, v in perto]
    for _ in range(2):
        Z = Y.copy()
        for i, v in perto: g = ar[v] * np.exp(-.5 * ((X[v] - X[i]) ** 2).sum(1) / s ** 2); n = nrm(g @ N[v]); Z[i] = Y[i] + n * (((g @ Y[v]) / g.sum() - Y[i]) @ n) * w[i]
        Y = Z
    return Y, w


def morre(X, N, cantos):
    """Past each corner of the mouth its crease ran on for four or five millimetres, a cut with a pale rim, as a scar: there a point takes the mean way out of the skin within three millimetres of it, and the line dies in its dimple."""
    from scipy.spatial import cKDTree
    t = cKDTree(X); Y = N.copy()
    for c, k in zip(cantos, (1, -1)):
        d, e = (X[:, 0] - c[0]) * k, X[:, 1] - c[1] - .5; w = sst(-.4, 1.2, d) * sst(12, 7, d) * np.exp(-(e / 4.5) ** 4) * (X[:, 2] > c[2] - 22) * (N[:, 2] > -.2)
        for i in np.where(w > .01)[0]:
            j = np.array(t.query_ball_point(X[i], 9.)); g = np.exp(-.5 * (((X[j] - X[i]) / 3.) ** 2).sum(1)) * np.clip(N[j, 2], 0, 1) ** 2 * (X[j, 0] * k > c[0] * k - 1.5); Y[i] = nrm(N[i] * (1 - w[i]) + w[i] * nrm(g @ N[j]))
    return Y


def tangentes(X, N, T, dono, U):
    """Along u, on the skin; w: which way v goes. (three.js: the third axis is cross(n, t) · w)"""
    x, u = X[dono[T]], U[T]; e1, e2, d1, d2 = x[:, 1] - x[:, 0], x[:, 2] - x[:, 0], u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; r = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; s = np.sign(r)[:, None]; t = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * s; b = (e2 * d1[:, :1] - e1 * d2[:, :1]) * s; A = np.zeros((len(dono), 3)); B = A.copy()
    for k in range(3): np.add.at(A, T[:, k], t); np.add.at(B, T[:, k], b)
    n = N[dono]; A = nrm(A - n * (A * n).sum(1, keepdims=True)); w = np.where((np.cross(n, A) * B).sum(1) < 0, -1., 1.); return np.c_[A, w]


# ------------------------------------------------------------------ the net finds the folds ------------------------------------------------------------------
def vincos(G, C, X, T, dono, voltas=24, conta=print):
    """Under the jaw, where the net bridges the crease of the neck and cuts the jaw's edge: its points slide along the skin toward the crease and the edge, by what their triangles are short of there."""
    f = dono[T]; m = (X[:, 1] < -78) & (X[:, 1] > -158) & (X[:, 2] > -45); livre = np.zeros(G.n, bool); livre[f[m[f].all(1)].ravel()] = True; livre &= m
    for k in (('boca', 1), ('linha', 1)): livre[G.aneis[k].ravel()] = False
    for sg in (1, -1): livre[G.aneis['orelha', sg].ravel()] = False
    t = f[livre[f].any(1)]; A = G.viz(); W = diags(1 / np.asarray(A.sum(1)).ravel()) @ A; b = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (1, 1, 0), (0, 1, 1), (1, 0, 1)], float); b /= b.sum(1, keepdims=True); melhor, X = (np.inf, X), X.copy(); C.globo(False)
    for it in range(voltas + 1):
        p = np.einsum('bk,tkc->tbc', b, X[t]).reshape(-1, 3); q = C.pousa(p, 2, .3)[0]; e = (q - p).reshape(len(t), -1, 3); l = np.linalg.norm(e, axis=2); custo = np.percentile(l, 97)
        if it in (0, voltas): conta('  debaixo do maxilar, a malha longe da pele (mm): p50 %.2f p90 %.2f p97 %.2f max %.2f' % tuple(np.percentile(l, [50, 90, 97, 100])))
        if custo < melhor[0]: melhor = (custo, X.copy())
        if it == voltas: break
        e *= sst(.15, .8, l)[..., None]; s, w = np.zeros((G.n, 3)), np.full(G.n, 1e-9)
        for k in range(3): np.add.at(s, t[:, k], (e * b[:, k][None, :, None]).sum(1)); np.add.at(w, t[:, k], b[:, k].sum() * .6)
        Y = X + 1.6 * s / w[:, None]; Y = Y + .10 * (W @ Y - Y); X[livre] = C.pousa(Y[livre], 3, .3)[0]
    X = melhor[1]; pr = ~livre; conta('  avessos', desfaz(G, C, X, pr, 30)); return X


_AMOSTRA, _PESO = np.array([(2, 1, 0), (1, 2, 0), (0, 2, 1), (0, 1, 2), (1, 0, 2), (2, 0, 1), (1, 1, 1)], float) / 3., np.array([.15] * 6 + [.1])


def custo(C, P):
    """What each flat triangle costs: how far from the clay its edges and its middle run, by its size; a thread that keeps the net even; a fine on slivers (where the threads crowd together, the light on the skin breaks in cracks); and a great deal if it shows its back."""
    p = np.einsum('gk,mkc->mgc', _AMOSTRA, P); d = C.d(p.reshape(-1, 3)).reshape(len(P), 7); a, b = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; n = np.cross(a, b); s = np.linalg.norm(n, axis=1); v = (n * C.pousa(p[:, 6], 0, .3)[1]).sum(1) / np.maximum(s, 1e-6); e = (a * a).sum(1) + (b * b).sum(1) + ((a - b) ** 2).sum(1)
    return (.5 * s + .6) * (d * d * _PESO).sum(1) + .004 * e + .02 * np.clip(e / np.maximum(3.464 * s, 1e-6) - 4, 0, 40) + (2 + s) * np.clip(.15 - v, 0, 1), d


def dobrados(G, C, X):
    """Where the skin folds tighter than the net can guess: the foot of the nose, and the shell of the ear."""
    p = X / C.e; nariz = (np.abs(p[:, 0]) < 23) & (p[:, 1] > -60) & (p[:, 1] < -35) & (p[:, 2] > 78); o = np.zeros(G.n, bool)
    for sg in (1, -1): nariz[G.aneis['narina', sg][1:].ravel()] = False; nariz[G.aneis['narina_c', sg].ravel()] = False; o[G.aneis['orelha', sg][4:].ravel()] = True; o[G.aneis['orelha_c', sg].ravel()] = True
    for k in ('boca', 'linha'): nariz[G.aneis[k, 1].ravel()] = False
    if len(p) > G.n0: nariz[G.n0:] &= np.r_[nariz[G.fios].any(1), nariz[G.F[G.finos]].any(1)]   # (a fine point between two that are held is held: let go, the rim of the nostril came out in rags)
    return nariz, o


def procura(C, X, f, livre, passos, voltas, conta=print, nome=''):
    """The net looks for the folds of the skin by itself: each point tries eight steps along it, and goes where its triangles run nearest the clay — so its threads come to lie in the creases and on the edges.
    (To carry each point to the nearest crease left them in teeth: two rows fought for one line.)"""
    X = X.copy(); t = f[livre[f].any(1)]; ids = np.flatnonzero(livre); ids = ids[np.isin(ids, t)]; onde = {v: [] for v in ids}; rng = np.random.default_rng(1); C.globo(False)
    for i, r in enumerate(t):
        for v in r:
            if livre[v]: onde[v].append(i)
    # (no two of one triangle move at once)
    viz = {v: set(t[onde[v]].ravel().tolist()) - {v} for v in ids}; cor = {}
    for v in sorted(ids, key=lambda v: -len(viz[v])): u = {cor[w] for w in viz[v] if w in cor}; cor[v] = next(k for k in range(99) if k not in u)
    lotes = [np.array([v for v in ids if cor[v] == k]) for k in range(max(cor.values()) + 1)]; d0 = custo(C, X[t])[1]
    for passo in np.repeat(passos, voltas):
        for L in lotes:
            n = C.pousa(X[L], 0, .3)[1]; u = nrm(np.cross(n, np.where(np.abs(n[:, :1]) < .8, [[1., 0, 0]], [[0., 1, 0]]))); w = np.cross(n, u); a = rng.uniform(0, np.pi / 4) + np.arange(8) * np.pi / 4; c = X[L][:, None] + passo * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])
            c = np.concatenate([X[L][:, None], C.pousa(c.reshape(-1, 3), 3, .3)[0].reshape(len(L), 8, 3)], 1); qt = np.concatenate([onde[v] for v in L]); de = np.repeat(np.arange(len(L)), [len(onde[v]) for v in L]); P = np.repeat(X[t[qt]][:, None], 9, 1); i, j = np.nonzero(t[qt] == L[de][:, None]); P[i, :, j] = c[de[i]]
            s = np.zeros((len(L), 9)); np.add.at(s, de, custo(C, P.reshape(-1, 3, 3))[0].reshape(-1, 9)); b = s.argmin(1); ok = np.flatnonzero(s[np.arange(len(L)), b] < s[:, 0] - 1e-4); X[L[ok]] = c[ok, b[ok]]
    pc = lambda d: 'p50 %.2f p90 %.2f p97 %.2f' % tuple(np.percentile(np.abs(d), [50, 90, 97])); conta('  %s, longe da pele (mm): %s -> %s' % (nome, pc(d0), pc(custo(C, X[t])[1]))); return X


def nas_dobras(G, C, X, T, dono, conta=print):
    X = vincos(G, C, X, T, dono, conta=conta); a, b = dobrados(G, C, X); f = dono[T]; X = procura(C, X, f, a, (2., 1.2, .7, .4, .25), 3, conta, 'o pé do nariz'); return procura(C, X, f, b, (1.4, .8, .4, .2), 2, conta, 'a orelha')


def diagonais(G, Cs, Xs, T, Fw, dono, conta=print):
    """There, of each quad, the thread across it that keeps nearer the clay, over the heads."""
    q = dono[Fw]; m = np.zeros(G.n, bool)
    for C, X in zip(Cs, Xs): a, b = dobrados(G, C, X); m |= a | b
    k = np.flatnonzero(m[q].any(1)); q = q[k]; a, b = np.zeros(len(k)), np.zeros(len(k)); T = T.copy()
    for C, X in zip(Cs, Xs):
        C.poe(); C.globo(False)
        for i, s in (((0, 1, 2), a), ((0, 2, 3), a), ((1, 2, 3), b), ((1, 3, 0), b)): s += custo(C, X[q[:, list(i)]])[0]
    A = (a <= b)[:, None]; F = Fw[k]; era = (T[2 * k] == F[:, [0, 1, 2]]).all(1); T[2 * k] = np.where(A, F[:, [0, 1, 2]], F[:, [1, 2, 3]]); T[2 * k + 1] = np.where(A, F[:, [0, 2, 3]], F[:, [1, 3, 0]]); conta('  diagonais viradas nas dobras: %d de %d' % ((era != A[:, 0]).sum(), len(k))); return T


# ------------------------------------------------------------------ the bakes ------------------------------------------------------------------
def tinta(U, T, r):
    """The uv as a picture of r × r (the row 0 is v = 0: a picture written row by row is read by a texture that is not flipped): the triangle under each point and its weights there."""
    I, B = np.zeros(r * r, np.int32), np.zeros(2 * r * r, F32); cb.lib().tinta(_p(np.ascontiguousarray(U * r, F32)), _p(np.ascontiguousarray(T.astype(np.int32))), _l(len(T)), _l(r), _p(I), _p(B)); k = I >= 0; b = B.reshape(-1, 2)[k]; return k, I[k], np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1).astype(float)


def alarga(A, cheio, voltas=8):
    """What is written spreads past its edge (or a coarse step of the texture would bring the background in)."""
    from scipy.ndimage import distance_transform_edt
    d, (i, j) = distance_transform_edt(~cheio, return_indices=True); m = d > 0; A = A.copy(); A[m] = A[i[m], j[m]]; return A


def fina(X, N, T, dono, C, n=4):
    """The near mesh cut finer and laid on the skin: what the sky is measured with."""
    x, nn = X[dono[T]], N[dono[T]]; P_, Nn, F = [], [], []; g = [(i, j) for i in range(n + 1) for j in range(n + 1 - i)]; id_ = {q: k for k, q in enumerate(g)}; w = np.array([(1 - (i + j) / n, i / n, j / n) for i, j in g]); p = np.einsum('gk,tkc->tgc', w, x).reshape(-1, 3); m = nrm(np.einsum('gk,tkc->tgc', w, nn).reshape(-1, 3))
    f = [(id_[i, j], id_[i + 1, j], id_[i, j + 1]) for i in range(n) for j in range(n - i)] + [(id_[i + 1, j], id_[i + 1, j + 1], id_[i, j + 1]) for i in range(n) for j in range(n - i - 1)]; F = (np.array(f)[None] + (np.arange(len(T)) * len(g))[:, None, None]).reshape(-1, 3); q, h, ok = prumo(C, p, m, 2.2); return q, h, F


def prumo(C, p, n, ate=2.5):
    """Points laid on the skin along their way n, and the skin's own way there; ok False where it is not found."""
    q, g = np.ascontiguousarray(p, F32).copy(), np.zeros((len(p), 3), F32); cb.lib().prumo(_p(q), _p(np.ascontiguousarray(n, F32)), _l(len(q)), _f(ate), _p(g)); ok = np.isfinite(g[:, 0]) & (np.linalg.norm(np.nan_to_num(g), axis=1) > .05); g = np.where(ok[:, None], np.nan_to_num(g), n); return q.astype(float), nrm(g.astype(float)), ok


def bola_malha(c, r, n=24):
    a, b = np.meshgrid(np.linspace(0, np.pi, n + 1), np.linspace(0, 2 * np.pi, 2 * n, endpoint=False), indexing='ij'); V = c + r * np.stack([np.sin(a) * np.cos(b), np.cos(a), np.sin(a) * np.sin(b)], -1).reshape(-1, 3); m = 2 * n; i, j = np.meshgrid(np.arange(n), np.arange(m), indexing='ij'); a, b, c_, d = i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j; return V, np.concatenate([np.stack([a, b, c_], -1).reshape(-1, 3), np.stack([a, c_, d], -1).reshape(-1, 3)])


def sem_dobra(G, C, X, f):
    """At the rim of a nostril the skin turns within a millimetre, and a fine point laid on it could fall to the other side: its triangle showed its back, a slit of light under the wing. Such a point goes back toward its thread, by halves."""
    f = f[(f >= G.n0).any(1)]; R = G.entre(X[:G.n0]); t = np.ones(G.n); Y = X
    for _ in range(5):
        a = Y[f]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); s = np.linalg.norm(n, axis=1); q = np.unique(f[((n * C.pousa(a.mean(1), 0, .2)[1]).sum(1) < .1 * s) & (s > .04)]); q = q[q >= G.n0]
        if not len(q): break
        t[q] = np.where(t[q] > .3, t[q] / 2, 0); Y = R + t[:, None] * (X - R)
    return Y


def casca(G, C, X, T, dono, conta=print, folga=.35):
    """The ear is a thin shell: the flat back of the net cut through it, and the bottom of the furrow before it came out behind (slits of light in the back of the ear). The back goes out by what it lacks."""
    f = dono[T]; g = np.array([(a, b, 3 - a - b) for a in range(4) for b in range(4 - a)]) / 3.; X = X.copy(); L = Linhas(C); conta_ = []
    for sg in (1, -1):
        A = G.aneis['orelha', sg]; em = L.orelha(sg); wd = nrm(em([0], [0], [1.]) - em([0], [0], [0]))[0]; fr, tr, solto = np.zeros(G.n, bool), np.zeros(G.n, bool), np.zeros(G.n, bool); fr[A[3:10, 1:35].ravel()] = True; tr[A[:4, 1:35].ravel()] = True; solto[A[1:3, 1:35].ravel()] = True
        a, b = f[fr[f].all(1)], f[tr[f].all(1)]; ex = nrm(np.cross(wd, [0, 1, 0])); ey = np.cross(wd, ex); n_ = []
        for it in range(7):
            p = np.einsum('gk,tkc->tgc', g, X[a]).reshape(-1, 3); q = X[b]; P2, Q2 = np.stack([p @ ex, p @ ey], 1), np.stack([q @ ex, q @ ey], 2); e1, e2 = Q2[:, 1] - Q2[:, 0], Q2[:, 2] - Q2[:, 0]; de = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; de = np.where(np.abs(de) < 1e-6, 1e-6, de)
            d = P2[:, None] - Q2[None, :, 0]; u = (d[..., 0] * e2[:, 1] - d[..., 1] * e2[:, 0]) / de; v = (e1[:, 0] * d[..., 1] - e1[:, 1] * d[..., 0]) / de; w = np.stack([1 - u - v, u, v], 2); s = (p @ wd)[:, None] - (w * (q @ wd)[None]).sum(2); m = (w > -.02).all(2) & (s < folga) & (s > -3); n_.append(int(((w > 0).all(2) & (s < -.02) & (s > -3)).any(1).sum()))
            if it == 6 or not m.any(): break
            i, j = np.where(m); l = solto[b[j]]; w_ = w[i, j] * l; falta = (folga - s[i, j])[:, None] * w_ / np.maximum((w_ ** 2).sum(1), .2)[:, None]; D = np.zeros(G.n); np.maximum.at(D, b[j].ravel(), falta.ravel()); X -= np.minimum(D, 1.2)[:, None] * wd
        conta_.append('%d -> %d' % (n_[0], n_[-1]))
    conta('  a casca da orelha furada por trás em %s lugares' % ' e '.join(conta_)); return X


def encosta(G, C, X, T, dono, voltas=5, conta=print):
    """The flat triangles as near the round skin as they can be: each point goes a hair in or out, by what its triangles are short of (a net whose points all lie ON a ball lies inside it)."""
    f = dono[T]; b = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (1, 1, 0), (0, 1, 1), (1, 0, 1)], float); b /= b.sum(1, keepdims=True); esc = escondidos(G); lim = np.full(G.n, .45); X0 = X.copy()
    for sg in (1, -1): lim[G.aneis['olho', sg][7:].ravel()] = .05; lim[G.aneis['narina', sg][2:].ravel()] = .05; lim[G.aneis['orelha', sg][2:].ravel()] = .25
    lim[G.aneis['boca', 1][5:].ravel()] = .1; lim[esc] = 0; N0 = normais(X, T, dono); C.globo(False); f = f[~esc[f].any(1)]; ac = np.zeros(G.n)
    for it in range(voltas):
        p = np.einsum('bk,tkc->tbc', b, X[f]); n = nrm(np.einsum('bk,tkc->tbc', b, N0[f])).reshape(-1, 3); q, g, ok = prumo(C, p.reshape(-1, 3), n, 1.6); d = ((q - p.reshape(-1, 3)) * n).sum(1) * ok * ((g * n).sum(1) > .2); d = np.clip(d, -.8, .8).reshape(len(f), -1)
        if it in (0, voltas - 1): conta('  a malha longe da pele no rosto (mm): p50 %.3f p95 %.3f p99 %.3f' % tuple(np.percentile(np.abs(d[X[f].mean(1)[:, 2] > 40]), [50, 95, 99])))
        if it == voltas - 1: return X
        ar = np.linalg.norm(np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]), axis=1); s, w = np.zeros(G.n), np.zeros(G.n) + 1e-9
        for k in range(3): np.add.at(s, f[:, k], (d * b[:, k] ** 2).sum(1) * ar); np.add.at(w, f[:, k], (b[:, k] ** 2).sum() * ar)
        ac = np.clip(ac + 1.1 * s / w, -lim, lim); X = X0 + N0 * ac[:, None]


def olhos(C, L):
    """The numbers of each globe, in millimetres of the world: the middle, the radius, the way it looks at rest, the iris, the dome before it."""
    P = C.P; r, rec, _ = esfera(P); o = {}
    for sg in (1, -1):
        L.olho(sg); c = C.mundo(L.por(np.zeros((1, 2)), np.array([rec])))[0]; f = nrm(C.mundo(L.por(np.zeros((1, 2)), np.array([rec + 20.])))[0] - c); a, b = P['olhar_x'] * sg + P['olhar_l'], P['olhar_y']; o[sg] = dict(c=c, r=r * C.e, eixo=f, iris_r=P['iris_r'] * C.e, cornea_r=1.32 * P['iris_r'] * C.e, olhar=[math.degrees(a), math.degrees(b)])
    return o


def descansa(G, C, X):
    """The lids lie ON the globe: where the ring that touches it was left a hair's breadth off, the edge of the lid is let down the rest of the way (a sliver of light under the iris is the look of a doll)."""
    X = X.copy(); o = olhos(C, Linhas(C))
    for sg in (1, -1):
        A = G.aneis['olho', sg]; v = X[A[10]] - o[sg]['c']; d = np.linalg.norm(v, axis=1); g = d - o[sg]['r'] - .02; m = -(v / d[:, None]) * (g * sst(1.2, .6, g) * (g > 0))[:, None]
        for k, p in ((8, .2), (9, .65), (10, 1.), (11, 1.), (12, 1.)): X[A[k]] += p * m
    return X


def assa(G, C, X, N, Nr, tan, T, dono, U, zonat, cabelo_, r=1024, conta=print, manso=None):
    """The bakes of a person, straight from the field. (N: the ways out the pack is lit with; Nr: the net's own, along which the skin is sought; zonat: what each triangle is)"""
    k, tr, w = tinta(U, T, r); f = T[tr]; p = (X[dono[f]] * w[..., None]).sum(1); nn = nrm((Nr[dono[f]] * w[..., None]).sum(1)); esc = escondidos(G); fundo = esc[dono[f]].any(1); C.globo(False); q, g, ok = prumo(C, p, nn, .7); m = ~ok & ~fundo
    # (under the jaw and behind the ear the flat triangles bridge a deep crease: there the way out may be long, for the light to fall as it does in the crease)
    orl = np.zeros(G.n, bool)
    for sg in (1, -1): orl[G.aneis['orelha', sg][1:].ravel()] = True; orl[G.aneis['orelha_c', sg].ravel()] = True
    largo = m & ~orl[dono[f]].any(1) & ((p[:, 1] < -90) | (p[:, 2] < 10)); j = np.where(largo)[0]; a, b, o_ = prumo(C, p[j], nn[j], 7.); o_ &= (b * nn[j]).sum(1) > .1; j = j[o_]; q[j], g[j], ok[j] = a[o_], b[o_], True; m = ~ok & ~fundo
    # (where the way out finds nothing near — the bottom of a fold —: the nearest skin, not the next one along the way)
    if m.any(): a, b = C.pousa(p[m], 5, .16); perto = (np.linalg.norm(a - p[m], axis=1) < .9) & ((b * nn[m]).sum(1) > 0); j = np.where(m)[0][perto]; q[j], g[j], ok[j] = a[perto], nrm(b[perto]), True
    # (a point laid against the skin's back, or not laid at all — inside the lids, the nostrils —: the mesh speaks for itself, a little by little)
    frouxo = ~ok | ((g * nn).sum(1) < .15) | fundo; q[frouxo] = p[frouxo]; g[frouxo] = nn[frouxo]
    imgs = {}; vaz = np.zeros((r, r), bool); vaz.reshape(-1)[k] = True
    def poe(v, tipo=F32): A = np.zeros((r * r,) + v.shape[1:], tipo); A[k] = v; return alarga(A.reshape((r, r) + v.shape[1:]), vaz)
    # the relief in the very axes three.js will rebuild
    t = nrm((tan[f, :3] * w[..., None]).sum(1)); b = nrm((np.cross(N[dono[f]], tan[f, :3]) * tan[f, 3:] * w[..., None]).sum(1)); M = np.stack([t, b, nrm((N[dono[f]] * w[..., None]).sum(1))], 2)
    def nos_eixos(g): v = nrm(np.linalg.solve(M, g[..., None])[..., 0]); v[:, 2] = np.maximum(v[:, 2], .12); return nrm(v)
    rel, rede = nos_eixos(g), nos_eixos(nn)
    # (where the mesh begins to speak for the skin the relief dies in a feather, not in rags; and in the crease of the upper lid, which opens like a drawer when the eye shuts, it is smooth)
    from scipy.ndimage import gaussian_filter as gau
    L_ = Linhas(C); qi = np.zeros(G.n, bool)
    for sg in (1, -1): L_.olho(sg); A = G.aneis['olho', sg]; qi[A[7:][:, np.minimum(L_.t, 1 - L_.t) < .10].ravel()] = True
    for sg in (1, -1): qi[G.aneis['narina', sg][1:].ravel()] = True
    t_ = np.abs(L_.boca()[0]); A = G.aneis['boca', 1]; qi[A[5:][:, t_ > .93].ravel()] = True; qi[G.aneis['linha', 1][[0, 1, -2, -1]]] = True
    if manso is not None: rel = nrm(rel * np.stack([1 - .7 * (manso[dono[f]] * w).sum(1)] * 2 + [np.ones(len(rel))], 1))   # (what was eased in the mesh is not to come back in the relief)
    R_ = poe(rel.astype(F32)); W_ = np.clip(1.7 * gau(poe(((frouxo & ~fundo) | qi[dono[f]].all(1)).astype(F32)), 2.2), 0, 1); R_ = R_ * (1 - W_[..., None]) + poe(rede.astype(F32)) * W_[..., None]
    pr = np.zeros(G.n, bool)
    for sg in (1, -1): L_.olho(sg); A = G.aneis['olho', sg]; pr[A[3:7][:, ~L_.baixo].ravel()] = True
    W_ = .8 * np.clip(1.4 * gau(poe(pr[dono[f]].all(1).astype(F32)), 1.6), 0, 1)[..., None]; R_ = nrm(R_ * (1 - W_) + gau(R_, (1.1, 1.1, 0)) * W_).astype(F32)   # (softened a little and no more: smoothed away, the lid lost its fold, and he with it the weight of his eyes)
    R_ = nrm(gau(R_, (.65, .65, 0))).astype(F32)   # (one sample a texel is a picture in stairs: the edge of his lip came out in teeth, the folds of the ear in scratches. Eased by two thirds of a texel it is nearer the clay too)
    imgs['lugar'] = poe(q.astype(F32)); imgs['normal'] = poe(g.astype(F32)); imgs['relevo'] = R_; d = ((q - p) * nn).sum(1); rosto = ~frouxo & (q[:, 2] > 40) & (q[:, 1] > -110); conta('  longe do campo no rosto (mm): p50 %.3f p95 %.3f p99 %.3f max %.2f; sem chão %.2f%%' % (*np.percentile(np.abs(d[rosto]), [50, 95, 99, 100]), 100 * (frouxo & ~fundo).mean()))
    # the slow numbers at half the size
    h = r // 2; s = np.zeros(r * r, bool); s.reshape(r, r)[::2, ::2] = True; m = s[k]; o = np.zeros((m.sum(), 3), F32); cb.lib().medidas(_p(np.ascontiguousarray(q[m], F32)), _p(np.ascontiguousarray(g[m], F32)), _l(int(m.sum())), _p(o)); o[~np.isfinite(o)] = 0; o[:, 2] = np.clip(o[:, 2], .3, 45)
    V, H_, F = fina(X, Nr, T, dono, C); ol = olhos(C, Linhas(C)); Vs, Fs, nv = [V], [F], len(V)
    for sg in (1, -1): bv, bf = bola_malha(ol[sg]['c'], ol[sg]['r']); Vs.append(bv); Fs.append(bf + nv); nv += len(bv)
    V = np.concatenate(Vs); F = np.concatenate(Fs).astype(np.int32); D = np.array([[math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)] for y, a in ((1 - 2 * (i + .5) / 220, 2.399963 * i) for i in range(220))]); D = D[D[:, 1] > -.95]
    def ceu(P_, N_): O = np.zeros(len(P_), F32); cen = np.array([0, -70., -10], F32); cb.lib().ceu(_p(np.ascontiguousarray(V, F32)), _l(len(V)), _p(F), _l(len(F)), _p(np.ascontiguousarray(P_, F32)), _p(np.ascontiguousarray(N_, F32)), _l(len(P_)), _p(np.ascontiguousarray(D, F32)), _l(len(D)), _l(1100), _p(cen), _f(215.), _f(.45), _p(O)); return O
    from scipy.ndimage import map_coordinates
    def dobro(v, ruim=None):
        A = np.zeros((h * h,) + v.shape[1:], F32); km = np.zeros(h * h, bool); km[np.where(k.reshape(r, r)[::2, ::2].ravel())[0]] = True; A[km] = v
        if ruim is not None: a_ = np.where(km)[0]; km[a_[ruim]] = False
        A = alarga(A.reshape((h, h) + v.shape[1:]), km.reshape(h, h)); g_ = (np.arange(r)) / 2.; y, x = np.meshgrid(g_, g_, indexing='ij'); A = A.reshape(h, h, -1); O = np.stack([map_coordinates(A[..., i], [y, x], order=1, mode='nearest') for i in range(A.shape[2])], -1); return O if v.ndim > 1 else O[..., 0]
    # (a number that is not the skin's — inside a fold, where the flesh behind is the air of the next — takes its neighbour's)
    zt = zonat[tr[m]]; ruim = (frouxo & ~fundo)[m] | ((zt != 6) & (zt != 4) & (zt != 2) & (zt != 1) & (o[:, 2] < 2.2)); o[:, 0] = np.clip(o[:, 0], -1.5, 1.5)
    o = dobro(np.c_[o, ceu((q + np.maximum(-d, 0)[:, None] * nn)[m], nrm(g + .35 * nn)[m])], ruim); imgs['curva'], imgs['cavo'], imgs['esp'], imgs['ceu'] = [o[..., i] for i in range(4)]
    # what each point is
    z = zonat[tr].astype(np.uint8); y = cabelo_(q / C.e); z[(z != 6) & (z != 7) & (y > 0) & (z != 2)] = 5; z[(z == 5) & (y <= 0) & (q[:, 1] > -125)] = 0; z[(z == 7) & (y > 0) & (q[:, 2] < 0)] = 5
    for sg in (1, -1):
        L = Linhas(C); L.olho(sg); A = G.aneis['olho', sg]; canto = np.zeros(G.n, bool); m43 = np.abs((np.arange(48) - 43 + 24) % 48 - 24) <= 4; canto[A[10:, m43].ravel()] = True; z[canto[dono[f]].all(1)] = 3
    imgs['zona'] = poe(z, np.uint8); return imgs


# ------------------------------------------------------------------ the forms: what the face does ------------------------------------------------------------------
def quadro_olho(C, L, sg, X):
    """Points of the world in the eye's own frame (x out, y up off the line of its corners, z ahead of the globe's middle), and the way back."""
    P = C.P; L.olho(sg); r, rec, _ = esfera(P); b = np.array([sg * P['olho_x'], sg * P['olho_torto'], P['olho_z']]); q = C.dobra(X) - b; x = sg * q[:, 0]; e = np.stack([x, q[:, 1] - P['olho_inclina'] * x / 15.5, q[:, 2] - rec], 1); return e, (lambda e: C.mundo(L.por(e[:, :2], e[:, 2] + rec))), r


def palpebra(G, C, X, fecho, desce=0.):
    """The lids moved: the upper one slides over the globe toward the lower (fecho 1: they meet), its skin unfolding from the crease; the lower rises a little. desce: how far the lower goes down with the
    eye (part of the opening)."""
    Y = X.copy(); L = Linhas(C); peso = {8: 1, 9: 1, 10: 1, 11: 1, 12: 1, 7: 1., 6: .97, 5: .90, 4: .62, 3: .30, 2: .13, 1: .05}
    for sg in (1, -1):
        A = G.aneis['olho', sg]; ids = A[1:].ravel(); e, volta, r = quadro_olho(C, L, sg, X[ids]); e = e.reshape(len(A) - 1, 48, 3); th = np.arctan2(e[..., 1], e[..., 2]); rho = np.hypot(e[..., 1], e[..., 2]); b = L.baixo; o = np.argsort(e[7][b][:, 0]); lx = e[7][b][o, 0]; th = th.copy(); rn = rho.copy(); novo = th.copy(); fim = sst(0, .10, np.minimum(L.t, 1 - L.t))
        abre = np.interp(e[7, :, 0], lx, th[7][b][o]); vao = np.maximum(th[7] - abre, 0) * np.where(b, 0, 1); sobe = .10 * fecho - desce; ref = np.where(b, np.interp(e[7, :, 0], np.sort(e[7][~b][:, 0]), th[7][~b][np.argsort(e[7][~b][:, 0])]) - th[7], 0)
        for i in range(1, 13):
            j = i - 1; fio = np.clip(i, 8, 10) - 1; alvo = np.interp(e[7, :, 0], lx, th[fio][b][o]); w = peso[i]; cima = -(np.maximum(th[fio] - alvo, 0) * fecho * (1 - .10)) * w - (desce * vao * w * .5 if desce else 0); novo[j] = th[j] + np.where(b, ref * sobe * {1: .02, 2: .06, 3: .14, 4: .3, 5: .55, 6: .8}.get(i, 1), cima)
            if 4 <= i <= 8:  # (never through the globe: a lid is two millimetres of flesh)
                rn[j] = np.where(b, rho[j], np.maximum(rho[j], np.sqrt(np.maximum(r * r - e[j, :, 0] ** 2, 0)) + (1.55 if i < 8 else .75) * fim))
        y = np.stack([e[..., 0], rn * np.sin(novo), rn * np.cos(novo)], -1); Y[ids] = X[ids] + (volta(y.reshape(-1, 3)) - volta(e.reshape(-1, 3)))
    return Y


def respira(X, e):
    """The breath: the breast forward and up, the shoulders up, the hollow of the throat deeper."""
    y, z = X[:, 1] / e, X[:, 2] / e; s = sst(-125, -215, y); return X + np.stack([0 * y, 1.9 * s * (1 - .3 * sst(-20, 40, z)), 1.5 * s * sst(-40, 40, z) - .5 * np.exp(-(((y + 176) / 9) ** 2 + (X[:, 0] / e / 9) ** 2)) * (z > 0)], 1) * e


# ------------------------------------------------------------------ the lines ------------------------------------------------------------------
# what the sculpture writes inside its own functions (cabeca.py, veste): where the middle of each brow runs, how wide it is, and where the hair begins
SOBRANCELHA = {'um': ([(9.5, 10.5), (17, 12.6), (27, 14.8), (37, 15.2), (46, 11.8), (53, 6)], 1.12), 'dois': ([(10.5, 16.8), (18, 18.9), (28, 21.0), (38, 22.2), (46.5, 20.1), (53, 15.6)], .72)}


def raiz_do_cabelo(quem):
    """How far above the hairline a place is (numbers of the clay: mm / escala)."""
    if quem == 'um': return lambda p: cb.linha_do_cabelo(p, cb.BORDA_DELE)
    g = np.array(cb.GUIAS[0], float); a = np.degrees(np.arctan2(g[:, 0], g[:, 2] + 10)); d = {float(x): float(y) for x, y in zip(a, g[:, 1])}; d[0.] = float(g[0, 1]); d[180.] = float(g[-1, 1]) - 1; ks = sorted(d); d = {k: d[k] for i, k in enumerate(ks) if i == 0 or k - ks[i - 1] > .6}; return lambda p: cb.linha_do_cabelo(p, d)


def linhas(G, C, X, quem, arcos=None):
    """The lines the other hands follow, in metres of the stage, each point with its way out."""
    C.poe(); C.globo(False); L = Linhas(C); P = C.P; e = C.e; m = lambda p: [round(float(v), 6) for v in (p[0] / 1000, p[1] / 1000 + cb.OLHOS_Y, p[2] / 1000)]; J_ = {}
    def poe(nome, p, n=None, **k): p = np.asarray(p, float); n = prumo(C, p, nrm(C.pousa(p, 1, .3)[1]), .6)[1] if n is None else n; J_[nome] = dict(p=[m(q) for q in p], n=[[round(float(v), 4) for v in q] for q in n], **k)
    ol = olhos(C, L)
    for sg, s in ((1, 'e'), (-1, 'd')):
        L.olho(sg); A = G.aneis['olho', sg]; ex = L.ex; b = L.baixo; N = None
        for nome, q in (('cilio_cima_', ~b), ('cilio_baixo_', b)):
            k = np.where(q)[0]; k = k[np.argsort(ex[k])]; p = X[A[8, k]]; fora = nrm(X[A[8, k]] - X[A[10, k]]) * .5 + nrm(X[A[7, k]] - ol[sg]['c']) * .5; poe(nome + s, p, nrm(fora))
        eixo, g = SOBRANCELHA[quem]; from scipy.interpolate import CubicSpline
        ax = np.array(eixo, float); x = np.linspace(ax[0, 0], ax[-1, 0], 32); y = CubicSpline(ax[:, 0], ax[:, 1])(x); t = np.linspace(0, 1, 32); H = cb.Cabeca(C.H); cb.lib().modos(_l(1), _l(1)); p = H.frente(np.stack([x * sg, y + sg * .4], 1)) * e; p, n = C.pousa(p, 4, .4); poe('sobrancelha_' + s, p, n, largura=[round(float(v), 6) for v in np.interp(t, [0, .12, .45, .8, 1], [2.6, 3.6, 3.1, 1.7, .4]) * g * e / 1000 * 2])
        o = ol[sg]; J_['olho_' + s] = dict(c=m(o['c']), r=round(o['r'] / 1000, 6), eixo=[round(float(v), 5) for v in o['eixo']], iris_r=round(o['iris_r'] / 1000, 6), cornea_r=round(o['cornea_r'] / 1000, 6), olhar=[round(v, 2) for v in o['olhar']])
    # from the axis of the head outwards: the first skin met is the skull's, not the ear's
    def sai(f, y, z=-10.): f, y = np.asarray(f, float), np.asarray(y, float); a = np.stack([0 * f, y, z + 0 * f], 1) * e; u = np.stack([np.sin(f), 0 * f, np.cos(f)], 1); t = C.raio(a, u, 170, .4, -1); p = a + t[:, None] * u; return C.pousa(p, 3, .4)
    h = raiz_do_cabelo(quem); f = np.radians(np.linspace(-180, 180, 145)[:-1]); q0 = np.stack([np.sin(f), 0 * f, np.cos(f) - .1], 1); y = -h(np.stack([np.sin(f) * 90, 0 * f, np.cos(f) * 90 - 10], 1)); p, n = sai(f, y); poe('cabelo', p, n, fechada=True)
    A = G.aneis['boca', 1]; poe('labio', X[A[3]], None, fechada=True); C.globo(False); poe('boca', X[G.aneis['linha', 1]], np.tile(nrm(C.mundo(np.array([[0, 0, 90.]])) - C.mundo(np.array([[0, 0, 0.]]))), (25, 1)))
    if quem == 'um':
        # where a beard would grow: from before the ear, along the cheek to the corner of the lip, round it, and under the jaw — half a contour, then its mirror
        cont = np.array([(0, -52, 100), (12, -52, 98), (24, -57, 90), (33, -62, 84), (44, -56, 70), (56, -46, 52), (64, -28, 34), (68, -8, 24), (68, -8, 14), (62, -40, 8), (56, -66, 12), (48, -92, 30), (34, -118, 44), (18, -128, 48), (0, -130, 50.)]); ds = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cont, axis=0), axis=1))]; c = np.stack([np.interp(np.linspace(0, ds[-1], 60), ds, cont[:, i]) for i in range(3)], 1); c = np.r_[c, (c * [-1, 1, 1])[-2:0:-1]]; p, n = C.pousa(C.mundo(c), 10, .8); poe('barba', p, n, fechada=True)
    else: J_['barba'] = dict(p=[], n=[], fechada=True)
    # the hem of the cloth round the neck: where the cloth's own opening meets the skin
    f = np.radians(np.linspace(-180, 180, 97)[:-1]); ys = np.linspace(P['gola_y'] + 14, P['gola_y'] - 84, 99); pts = np.stack([np.repeat(np.sin(f), 99), np.tile(ys, 96), np.repeat(np.cos(f), 99)], 1); a = np.stack([0 * pts[:, 0] + 2, pts[:, 1], 0 * pts[:, 0] + P['gola_z']], 1); W0 = C.mundo(a); W1 = C.mundo(a + np.stack([pts[:, 0], 0 * pts[:, 0], pts[:, 2]], 1) * 60); u = nrm(W1 - W0); t = C.raio(W0, u, 230, .6, -1); q = C.dobra(W0 + t[:, None] * u); E = (((q[:, 0] - 2) / P['gola_l']) ** 2 + (np.minimum(q[:, 1] - P['gola_y'] + .05 * (q[:, 0] - 2), 0) / P['gola_a']) ** 2 + ((q[:, 2] - P['gola_z']) / P['gola_f']) ** 2).reshape(96, 99); i = np.argmax(E > 1, 1); p = (W0 + t[:, None] * u).reshape(96, 99, 3)[np.arange(96), i]; p, n = C.pousa(p, 3, .5); poe('gola', p, n, fechada=True)
    J_['unidade'] = 'metros; cada linha é { p: [[x, y, z]…], n: [[…]…] } no quadro do palco (os olhos em y = 1.700); _e é o lado +x'; return J_


# ------------------------------------------------------------------ the packs ------------------------------------------------------------------
def b64(a): return __import__('base64').b64encode(np.ascontiguousarray(a).tobytes()).decode()


def png(A): import io; from PIL import Image; f = io.BytesIO(); Image.fromarray(A).save(f, 'PNG', optimize=True); return 'data:image/png;base64,' + __import__('base64').b64encode(f.getvalue()).decode()


def grava(caminho, dados):
    with open(caminho + '.tmp', 'wb') as f: f.write(dados)
    os.replace(caminho + '.tmp', caminho)


def pacote(nome, X, dono, U, N, tan, zw, niv, formas, imgs, L):
    V = X[dono] / 1000 + [0, cb.OLHOS_Y, 0]; lo, hi = V.min(0), V.max(0)
    d = dict(nv=len(dono), caixa=[round(float(v), 7) for v in (*lo, *hi)], v=b64(np.round((V - lo) / (hi - lo) * 65535).astype('<u2')), uv=b64(np.round(np.clip(U, 0, 1) * 65535).astype('<u2')), n=b64(np.round(N[dono] * 32767).astype('<i2')), t=b64(np.round(tan * 32767).astype('<i2')), zona=b64(zw.astype('u1')), niveis=[dict(i=b64(n.astype('<u4')), n=len(n)) for n in niv], formas={}, relevo=png(np.round((imgs['relevo'] * .5 + .5) * 255).astype(np.uint8)))
    def forma(Y): D = (Y[dono] - X[dono]) / 1000; k = np.where(np.abs(D).max(1) > 1.5e-5)[0]; D = D[k]; s = max(float(np.abs(D).max()), 1e-6) if len(k) else 1e-6; return dict(k=b64(k.astype('<u4')), d=b64(np.round(D / s * 32767).astype('<i2')), e=s / 32767)
    d['olho'] = dict(e=L['olho_e'], d=L['olho_d'])
    for k, Y in formas.items(): d['formas'][k] = [forma(y) for y in Y] if isinstance(Y, list) else forma(Y)
    return ('window.__GP.pacote(%s, %s);\n' % (json.dumps('pele:' + nome), json.dumps(d))).encode()


def gaiola_pronta(pasta, conta=print):
    """What is of the cage and not of a person — how it lies on the quiet head, its uv, its triangles and its levels — written once for everybody; made again when the sculptor's numbers or this file's first half change (its heading apart: a word there is not another net)."""
    import hashlib
    selo = hashlib.sha1((cb.FONTE + open(os.path.join(AQUI, 'cabeca.py')).read() + open(os.path.join(AQUI, 'malha.py')).read().split('# ------------------------------------------------------------------ the bakes')[0].split('# ------------------------------------------------------------------ the field, with the skin alone')[1]).encode()).hexdigest()[:12]; arq = os.path.join(pasta, 'gaiola.npz'); G = Gaiola(False)
    if os.path.exists(arq) and (z := np.load(arq))['selo'] == selo: conta('a gaiola: a de antes,', arq); return G, {k: z[k] for k in z.files}, arq
    C0 = Campo(quieta()); X0 = tece(G, C0, conta); ata = hashlib.sha1(np.ascontiguousarray(G.F).tobytes()).hexdigest()[:12]
    # (the uv is written once: other hands paint on it. New clay moves the cage and leaves the uv, while the quads are the same; to unfold it again, take gaiola.npz away)
    if os.path.exists(arq) and str(z['ata'] if 'ata' in z.files else ata) == ata: conta('a uv: a de antes'); w = z['Fw'].max() + 1; return G, dict(selo=selo, ata=ata, X0=X0, Fw=z['Fw'], dono=z['dono'][:w], U=z['U'][:w]), arq
    Fw, dono, U, T, _, _, _, _ = uv_da_gaiola(G, X0, conta); return G, dict(selo=selo, ata=ata, X0=X0, Fw=Fw, dono=dono, U=np.stack([U[:, 0], 1 - U[:, 1]], 1)), arq


def faz(pasta, quem=('pai', 'filha'), px=1024, conta=print):
    import time
    t0 = time.time(); os.makedirs(pasta, exist_ok=True); relogio = lambda s: conta('%5.0f s  %s' % (time.time() - t0, s)); G, g, arq = gaiola_pronta(pasta, conta); C0 = Campo(quieta()); Xs = {}; Gf = Gaiola()
    for q in QUEM:
        if q in quem or 'niv0' not in g: C = Campo(cb.pessoa(QUEM[q])); Xs[q] = (C, leva(G, g['X0'], C0, C, conta)); relogio(q + ': a gaiola na pessoa')
    if 'niv0' not in g:
        XS = [g['X0']] + [Xs[q][1] for q in QUEM]; T = triangula(g['Fw'], g['dono'], XS); Cs = [Xs[q][0] for q in QUEM]; XS = [XS[0]] + [nas_dobras(G, C.poe(), X, T, g['dono'], conta) for C, X in zip(Cs, XS[1:])]; T = diagonais(G, Cs, XS[1:], T, g['Fw'], g['dono'], conta); _, g['niv1'], g['niv2'] = niveis(G, T, g['dono'], g['U'], XS); g['niv0'], g['quad0'], g['dono'], g['U'] = afina(Gf, T, g['Fw'], g['dono'], g['U']); np.savez_compressed(arq[:-4] + '.tmp.npz', **g); os.replace(arq[:-4] + '.tmp.npz', arq); relogio('os níveis: ' + ', '.join(str(len(g['niv%d' % i])) for i in range(3)))
    dono, U, T = g['dono'], g['U'], g['niv0']; niv = [g['niv%d' % i] for i in range(3)]; G0, G = G, Gf   # (woven and carried by the coarse cage; from here on, the near net)
    for q in quem:
        C, X = Xs[q]; C.poe(); X = G.entre(X); X[G.n0:] = C.pousa(X[G.n0:], 3, .4)[0]; X = nas_dobras(G, C, X, T, dono, conta); X = casca(G, C, descansa(G, C, encosta(G, C, X, T, dono, conta=conta)), T, dono, conta); X = sem_dobra(G, C, X, dono[T]); X, manso = alisa(X, normais(X, T, dono), dono[T], q, C.e); L_ = Linhas(C); b_ = X[G.aneis['linha', 1]]; Nr = morre(X, macia(G, normais(X, T, dono), L_), [b_[np.argmax(b_[:, 0])], b_[np.argmin(b_[:, 0])]]); N = macia_orelha(G, X, Nr, dono[T]); tan = tangentes(X, N, T, dono, U); cab = raiz_do_cabelo(QUEM[q]); imgs = assa(G, C, X, N, Nr, tan, T, dono, U, G.Z[g['quad0']], cab, px, conta, manso); relogio(q + ': os assados')
        # the globe never through a lid, at any level
        ol = olhos(C, Linhas(C)); confere_globo(G, C, X, dono, niv, ol, conta)
        formas = dict(pisca=[palpebra(G, C, X, f) for f in (1 / 3, 2 / 3, 1.)], olha_baixo=palpebra(G, C, X, .52, .45), respira=respira(X, C.e)); H2 = cb.pessoa(QUEM[q]); cb.sorriso(H2, 2.4); C2 = Campo(H2); Y = leva(G0, X[:G0.n], C, C2, conta); C.poe(); D = G.entre(Y - X[:G0.n]); D -= D * sst(-105, -135, X[:, 1])[:, None]; D *= sst(6, 20, X[:, 2])[:, None]; D[np.linalg.norm(D, axis=1) < .03] = 0; formas['sorriso'] = X + D; relogio(q + ': as formas')
        zw = imgs['zona'][np.clip((U[:, 1] * px).astype(int), 0, px - 1), np.clip((U[:, 0] * px).astype(int), 0, px - 1)]; zc = np.zeros(G.n, np.uint8); zc[G.F.ravel()] = np.repeat(G.Z, 4); zw = np.where(zc[dono] == 2, np.where(zw == 3, 3, 2), zw)
        L = linhas(G, C, X, QUEM[q]); grava(os.path.join(pasta, 'pele-%s.js' % q), pacote(q, X, dono, U, N, tan, zw, niv, formas, imgs, L)); grava(os.path.join(pasta, 'linhas-%s.json' % q), json.dumps(L, ensure_ascii=False).encode())
        np.savez_compressed(os.path.join(pasta, 'assado-%s.tmp.npz' % q), **{k: (v if k == 'zona' else v.astype(np.float16) if k not in ('lugar', 'normal', 'relevo') else v) for k, v in imgs.items()}, v=X[dono].astype(F32), n=N[dono].astype(F32), f=T, f1=niv[1], f2=niv[2], uv=U.astype(F32), t=tan.astype(F32)); os.replace(os.path.join(pasta, 'assado-%s.tmp.npz' % q), os.path.join(pasta, 'assado-%s.npz' % q)); relogio(q + ': pronto, em ' + pasta)


def confere_globo(G, C, X, dono, niv, ol, conta=print):
    """The globe never through a lid, at any level: along the way it looks, the skin of each lid (down to its edge) stands before it."""
    w = np.array([(a / 6, b / 6, 1 - (a + b) / 6) for a in range(7) for b in range(7 - a)])
    for sg in (1, -1):
        A = G.aneis['olho', sg]; m = np.zeros(G.n, bool); m[A[4:11].ravel()] = True; c, r = ol[sg]['c'], ol[sg]['r']; r_ = []
        for n in niv: f = dono[n]; t = X[f[m[f].all(1)]]; d = np.linalg.norm(np.einsum('gk,tkc->tgc', w, t).reshape(-1, 3) - c, axis=1) - r; r_.append('%.2f (%.1f%% atrás)' % (d.min(), 100 * (d < -.12).mean()))
        conta('  a pálpebra sobre o globo, lado %+d, por nível: %s mm' % (sg, ', '.join(r_)))


# ------------------------------------------------------------------ under the wool ------------------------------------------------------------------
def pacotes(arq):
    """The packs written in a file: name -> what each holds."""
    import re
    t = open(arq, encoding='utf-8').read(); D = json.JSONDecoder(); return {m[1]: D.raw_decode(t, m.end())[0] for m in re.finditer(r'\.pacote\(\s*"([^"]+)"\s*,\s*', t)}


def sob(pasta, panos, quem=('pai', 'filha'), conta=print):
    """What the clothes hide of the far skin is taken off it, so that it can never come through them: a triangle goes when from no side at all is any of it seen past the wool. panos: the files of the clothes,
    as they are worn. Rewrites the levels 1 and 2 of pele-*.js and bracos-*.js in the folder, each against the clothes of its own level; the near level stays whole (it moves, and a collar opens)."""
    de = lambda s, t: np.frombuffer(__import__('base64').b64decode(s), t); y = 1 - 2 * (np.arange(300) + .5) / 300; a = 2.399963 * np.arange(300); D = np.ascontiguousarray(np.stack([np.cos(a) * np.sqrt(1 - y * y), y, np.sin(a) * np.sqrt(1 - y * y)], 1), F32)
    def pontos(d): c = np.array(d['caixa'], float); return (de(d['v'], '<u2').reshape(-1, 3) / 65535. * (c[3:] - c[:3]) + c[:3]) * 1000
    for q in quem:
        # (each far skin against the wool of its own level: a farther sleeve ends a finger higher than the near one, and the skin the near one hid was a hole at the elbow)
        def pano(nivel):
            V, F, n = [], [], 0
            for arq in panos:
                for nome, d in pacotes(arq).items():
                    L = d.get('niveis') or [{}]; k = L[min(nivel, len(L) - 1)]; k = k if 'caixa' in k else dict(d, i=k.get('i')) if 'caixa' in d else {}
                    if not nome.endswith(':' + q) or 'v' not in k or nome.split(':')[0] in ('pele', 'bracos', 'olho'): continue
                    V.append(pontos(k)); F.append(de(k['i'], '<u4').reshape(-1, 3).astype(np.int32) + n); n += len(V[-1]); conta('  %s, nível %d: %d triângulos de pano' % (nome, nivel, len(F[-1])))
            if not V: return None
            V, F = np.ascontiguousarray(np.concatenate(V), F32), np.ascontiguousarray(np.concatenate(F)); return V, F, np.ascontiguousarray((V.min(0) + V.max(0)) / 2, F32), float(np.linalg.norm(V.max(0) - V.min(0)) / 2 + 20)
        P = [None, pano(1), pano(2)]
        if not P[1]: conta('  %s: nenhum pano' % q); continue
        for nome in ('pele', 'bracos'):
            arq = os.path.join(pasta, '%s-%s.js' % (nome, q))
            if not os.path.exists(arq): continue
            chave, d = next(iter(pacotes(arq).items())); X = pontos(d); N = nrm(de(d['n'], '<i2').reshape(-1, 3) / 32767.); antes = [k['n'] for k in d['niveis']]
            for nivel, k in enumerate(d['niveis'][1:3], 1):
                V, F, m, raio = P[nivel]; T = de(k['i'], '<u4').reshape(-1, 3); w = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1 / 3] * 3, [.5, .5, 0], [0, .5, .5], [.5, 0, .5]]); p = np.einsum('gk,tkc->tgc', w, X[T]).reshape(-1, 3); g = nrm(np.einsum('gk,tkc->tgc', w, N[T]).reshape(-1, 3)); O = np.zeros(len(p), F32)
                cb.lib().ceu(_p(V), _l(len(V)), _p(F), _l(len(F)), _p(np.ascontiguousarray(p, F32)), _p(np.ascontiguousarray(g, F32)), _l(len(p)), _p(D), _l(len(D)), _l(1400), _p(m), _f(raio), _f(1.), _p(O)); fica = O.reshape(-1, 7).max(1) > .004
                if 'bracos' in k: k['bracos'] = (lambda c: [[3 * int(c[a // 3]), 3 * int(c[(a + b) // 3] - c[a // 3])] for a, b in k['bracos']])(np.r_[0, np.cumsum(fica)])
                k.update(i=b64(T[fica].astype('<u4')), n=int(3 * fica.sum()) if k['n'] == 3 * len(T) else int(fica.sum()))
            conta('  %s: %s -> %s' % (chave, antes, [k['n'] for k in d['niveis']])); grava(arq, ('window.__GP.pacote(%s, %s);\n' % (json.dumps(chave), json.dumps(d))).encode())


# ------------------------------------------------------------------ what the cut loses ------------------------------------------------------------------
LUGARES = ('nariz', 'pálpebra', 'boca', 'orelha', 'testa', 'maçã', 'queixada', 'pescoço', 'crânio')


def lugar_de(p, zona=None, e=1.):
    """Which part of the head a place (mm of the world) is on: an index of LUGARES."""
    x, y, z = np.abs(p[:, 0]) / e, p[:, 1] / e, p[:, 2] / e; r = np.full(len(p), 5); r[y > 12] = 4; r[(y > 50) | (z < 12)] = 8; r[(y < -56)] = 6; r[(y < -112 + .45 * np.maximum(40 - z, 0)) | ((z < -14) & (y < -30))] = 7
    r[(np.hypot(x - 31, y * 1.15) < 21) & (z > 40)] = 1; r[(x < 27) & (y < -55) & (y > -82) & (z > 70)] = 2; r[(x < 19) & (y > -52) & (y < 8) & (z > 84)] = 0; r[(x > 60) & (np.abs(y + 14) < 40) & (z < 16) & (z > -36)] = 3
    if zona is not None: r[zona == 6] = 3; r[(zona == 2) | (zona == 3)] = 1; r[zona == 1] = 2; r[zona == 4] = 0; r[(zona == 5) & (r != 3)] = 8
    return r


def contorno(C, V, F, giro, alto=0., longe=1600., campo=330., h=900):
    """The outline of a net from one side, point by point (mm of the world), and how far outside it (+) or inside it (-) the clay's own outline passes."""
    import barro; from skimage.measure import find_contours; from scipy.ndimage import gaussian_filter1d as g1
    e = C.e; a, b = math.radians(giro), math.radians(alto); tras = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]); dx = nrm(np.cross([0, 1, 0], tras)); dy = np.cross(tras, dx); alvo = np.array([0, -40, 0]) * e; olho = alvo + longe * tras; w = int(h * .8); foc = h * longe / (campo * e)
    v = V - olho; d = np.maximum(-(v @ tras), 1); S = np.ascontiguousarray(np.stack([w / 2 + (v @ dx) / d * foc, h / 2 - (v @ dy) / d * foc, -1 / d], 1), F32); Z, T, B = np.full(w * h, 1e30, F32), np.full(w * h, -1, np.int32), np.zeros((w * h, 2), F32); barro.lib().traca(_p(S), _p(np.ascontiguousarray(F, np.int32)), _l(len(F)), _l(w), _l(h), _p(Z), _p(T), _p(B)); m = (T >= 0).reshape(h, w); pts, nor = [], []
    for c in find_contours(np.pad(m, 1).astype(float), .5):
        c = c - 1
        if len(c) < 60: continue
        q = np.stack([g1(c[:, k], 1.6, mode='nearest') for k in (0, 1)], 1); t = np.stack([g1(c[:, k], 3., order=1, mode='nearest') for k in (0, 1)], 1); n = nrm(np.stack([t[:, 1], -t[:, 0]], 1)); pts.append(q[::4]); nor.append(n[::4])
    p, n = np.concatenate(pts), np.concatenate(nor); i, j = np.clip(np.round(p - 2 * n).astype(int), 0, [h - 1, w - 1]).T; n = np.where(m[i, j][:, None], n, -n); i, j = np.clip(np.round(p - 2 * n).astype(int), 0, [h - 1, w - 1]).T; k = i * w + j; ok = (T[k] >= 0) & (p[:, 0] < h * .97); p, n, k = p[ok], n[ok], k[ok]; bb = np.stack([1 - B[k].sum(1), B[k, 0], B[k, 1]], 1); onde = (V[F[T[k]]] * bb[..., None]).sum(1); mm = foc / longe
    def bate(o): r = p + n * (o * mm)[:, None]; u = nrm(np.stack([(r[:, 1] + .5 - w / 2) / foc, (h / 2 - r[:, 0] - .5) / foc, -np.ones(len(r))], 1) @ np.stack([dx, dy, tras])); return C.raio(olho + (longe - 260) * u, u, 520, .12) >= 0
    os_ = np.arange(-4, 4.1, .5); H = np.array([bate(np.full(len(p), o)) for o in os_]); fora = len(os_) - 1 - np.argmax(H[::-1], 0); nada = ~H.any(0); lo = os_[fora]; hi = lo + .5
    for _ in range(3): me = (lo + hi) / 2; b_ = bate(me); lo = np.where(b_, me, lo); hi = np.where(b_, hi, me)
    o = (lo + hi) / 2; o[nada] = -4; o[H[-1]] = 4; return onde, o


def mede(pasta, quem=('pai', 'filha'), conta=print, lados=8):
    """The net against the clay it was cut from, as a lens sees them: how far its outline lies from the clay's, from eight sides, at each level (mm); and the skin it shows — the net alone, with its relief, and
    with the relief one and two steps down the picture's ladder — against the field's (degrees). Both by place of the head."""
    def linha(nome, v, r, u): conta('  %-34s ' % nome + '  '.join('%s %s' % (LUGARES[k], u % tuple(np.percentile(v[r == k], [50, 95, 99]))) for k in range(len(LUGARES)) if (r == k).sum() > 20))
    for q in quem:
        z = np.load(os.path.join(pasta, 'assado-%s.npz' % q)); C = Campo(cb.pessoa(QUEM[q])); C.globo(False); V = z['v'].astype(float); conta(q)
        for i, F in enumerate((z['f'], z['f1'], z['f2'])): R = [contorno(C, V, F, a) for a in np.arange(lados) * 360 / lados]; p, o = np.concatenate([a for a, _ in R]), np.concatenate([b for _, b in R]); r = lugar_de(p, None, C.e); m = (p[:, 1] > -150 * C.e) & (np.abs(o) < 3.99); linha('nível %d, o contorno (mm)' % i, np.abs(o[m]), r[m], '%.2f/%.2f/%.2f'); conta('    p50 %.2f p95 %.2f p99 %.2f; a malha por dentro do barro em média %+.2f' % (*np.percentile(np.abs(o[m]), [50, 95, 99]), o[m].mean()))
        U, T, N, tan = z['uv'], z['f'], z['n'].astype(float), z['t'].astype(float); lado = z['relevo'].shape[0]; k, tr, w = tinta(U, T, lado); k = np.flatnonzero(k); rng = np.random.default_rng(3); s_ = rng.choice(len(k), min(len(k), 150000), replace=False); k, tr, w = k[s_], tr[s_], w[s_]; f = T[tr]; de = lambda v: (v[f] * w[..., None]).sum(1); n = nrm(de(N)); t = nrm(de(tan[:, :3])); b = nrm((np.cross(N[f], tan[f, :3]) * tan[f, 3:] * w[..., None]).sum(1)); r = lugar_de(z['lugar'].reshape(-1, 3)[k], z['zona'].ravel()[k], C.e); g = z['normal'].reshape(-1, 3)[k]; graus = lambda a: np.degrees(np.arccos(np.clip((nrm(a) * g).sum(1), -1, 1)))
        linha('a pele: só a malha (graus)', graus(n), r, '%.0f/%.0f/%.0f'); im = np.round((z['relevo'] * .5 + .5) * 255) / 255 * 2 - 1
        for d in (1, 2, 4): c = im[:lado // d * d, :lado // d * d].reshape(lado // d, d, lado // d, d, 3).mean((1, 3)); e = c[(k // lado) // d, (k % lado) // d]; linha('  com o relevo, um ponto em %d' % d ** 2, graus(t * e[:, :1] + b * e[:, 1:2] + n * e[:, 2:]), r, '%.0f/%.0f/%.0f')


if __name__ == '__main__':
    a = sys.argv[1:]; quem = tuple(x for x in a[1:] if x in QUEM) or tuple(QUEM); mede(a[0], quem) if 'mede' in a else sob(a[0], [x for x in a[2:] if x.endswith('.js')], quem) if 'sob' in a else faz(a[0], quem, next((int(x[3:]) for x in a if x.startswith('px=')), 1024))
