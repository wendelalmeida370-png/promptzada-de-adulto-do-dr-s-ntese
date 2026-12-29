# pano: the whole tunics of the father and of the daughter, cut and sewn as they were — two cloths of wool joined along the shoulders and the sides, a slit
# for the neck, the ends of the cloth for sleeves, a cord —, let fall by their own weight (pano.c) on a tailor's dummy that stands as people stand by a fire
# (a smooth volume to carry the cloth and nothing else: in no pack, never drawn), and finished for the game: three light nets, and for every point of
# the cloth how the true one is turned, how much sky it sees, its dye, its thread, the woven border.
#   python arte/gente/pano.py PASTA --pele PAC --bracos MAOS [pai] [filha] [so=cai|veste|ver|conta] [mais=1] [chave=valor …]
#     PAC: where malha.py left assado-<quem>.npz (the skin: its neck and its shoulders); MAOS: where mao.py left um-bracos.npz, dois-bracos.npz and caneca-posta.npz (they shade the cloth, and stand in the pictures)
#     cai: only the settling, kept in PASTA/caimento-<quem>.npz and used again while it is there; veste: only the finish, PASTA/pano-<quem>.js; ver: the clay, PASTA/barro-<quem>.jpg; conta: what is still wrong with it, in numbers; mais: threads twice as fine at the end (four times as long)
# Metres, the frame of the stage: the face to +z, the middle of the eyes at y = 1.700, the ground at y = 0; the person's left is +x.
import base64, ctypes, io, json, os, subprocess, sys, time
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
AQUI = os.path.dirname(os.path.abspath(__file__)); F32 = np.float32; ONDE = dict(pasta='.', pele='.', bracos='.')
_p = lambda a: a.ctypes.data_as(ctypes.c_void_p); _l = ctypes.c_long; _f = ctypes.c_float
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
S = lambda u: u * u * (3 - 2 * u)
class _Lib:
    """pano.c, built the first time somebody asks for it."""
    so = None
    def __getattr__(s, nome):
        if _Lib.so is None:
            a = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'pano-{os.getpid()}.so'); subprocess.check_call(['cc', '-O3', '-march=native', '-ffast-math', '-fopenmp-simd', '-shared', '-fPIC', os.path.join(AQUI, 'pano.c'), '-o', a, '-lm']); _Lib.so = ctypes.CDLL(a); os.unlink(a); _Lib.so.enxuga.restype = _Lib.so.desata.restype = ctypes.c_long
        return getattr(_Lib.so, nome)
L = _Lib()

# ------------------------------------------------------------------ the body that carries the cloth ------------------------------------------------------------------
# braco: shoulder, elbow, wrist of the right (-x) and of the left, as the sculptor of the hands set them; r: the arm's four radii; massas: the trunk (middle, half sizes, lean in degrees, how softly it joins); pernas: hip, knee, ankle, where the
# foot points; the weight is on the right leg, the other knee a little forward, the hips lean one way and the shoulders the other; rp, pe: the legs' radii, the shoe
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
GENTE = dict(
    pai=dict(
        braco=[[(-.186, 1.424, -.020), (-.247, 1.127, .013), (-.092, 1.198, .212)], [(.186, 1.424, -.020), (.189, 1.127, .048), (.060, 1.104, .275)]], r=(.052, .046, .043, .029),
        massas=[((-.002, 1.31, -.022), (.130, .175, .112), 0, 0), ((-.014, 1.10, -.004), (.116, .17, .112), 0, .05), ((-.020, .955, -.012), (.170, .125, .122), 3.5, .09), ((-.082, .902, -.058), (.086, .086, .076), 0, .07), ((.042, .892, -.056), (.086, .086, .076), 0, .07), ((-.010, 1.025, .040), (.112, .10, .080), 0, .09), ((.070, 1.335, .040), (.075, .062, .040), 0, .045), ((-.070, 1.335, .040), (.075, .062, .040), 0, .045)],
        pernas=[((-.098, .945, -.012), (-.079, .505, -.008), (-.088, .098, -.028), -9), ((.062, .925, -.010), (.096, .498, .086), (.104, .098, .030), 19)], rp=(.084, .062, .070, .044), pe=(.275, .100)),
    filha=dict(
        braco=[[(-.158, 1.434, -.020), (-.189, 1.153, -.030), (-.291, 1.171, .184)], [(.158, 1.434, -.020), (.194, 1.154, -.004), (.186, .921, .046)]], r=(.046, .040, .036, .026),
        massas=[((.002, 1.32, -.022), (.114, .165, .096), 0, 0), ((.002, 1.13, -.006), (.102, .16, .088), 0, .05), ((-.024, .945, -.014), (.170, .135, .116), 4.5, .09), ((-.086, .902, -.052), (.088, .090, .078), 0, .07), ((.038, .884, -.050), (.088, .090, .078), 0, .07), ((-.016, 1.03, .026), (.108, .10, .074), 0, .09), ((.066, 1.300, .048), (.058, .058, .046), 0, .045), ((-.066, 1.300, .048), (.058, .058, .046), 0, .045)],
        pernas=[((-.100, .945, -.012), (-.080, .508, .034), (-.062, .087, .022), -13), ((.056, .918, -.008), (.076, .496, .072), (.066, .087, -.022), 8)], rp=(.086, .053, .054, .033), pe=(.250, .092)),
)
def capsula(p, a, b, r0, r1):
    a = np.array(a, F32); u = np.array(b, F32) - a; d = p - a; t = np.clip((d @ u) / (u @ u), 0, 1); return np.linalg.norm(d - t[..., None] * u, axis=-1) - (r0 + (r1 - r0) * t)
def elipse(p, c, r, giro=0):
    q = p - np.array(c, F32)
    if giro: g = np.radians(giro); q = np.stack([q[..., 0] * np.cos(g) - q[..., 1] * np.sin(g), q[..., 0] * np.sin(g) + q[..., 1] * np.cos(g), q[..., 2]], -1)
    a = q / np.array(r, F32); b = a / np.array(r, F32); k0 = np.linalg.norm(a, axis=-1); return k0 * (k0 - 1) / np.maximum(np.linalg.norm(b, axis=-1), 1e-6)
def pe_de(perna, pe):
    """A foot in its shoe, flat on the ground: the heel, the ball, the toes, the instep."""
    A = np.array(perna[2]); f = np.radians(perna[3]); d = np.array([np.sin(f), 0, np.cos(f)]); n = np.array([np.cos(f), 0, -np.sin(f)]); L, W = pe; C = A * [1, 0, 1]; at = lambda z, x, y: C + d * z + n * x + [0, y, 0]
    s = np.sign(perna[3])   # (the outer side of the foot)
    return dict(calcanhar=at(-.045, 0, .036), bola_d=at(L * .50, W * .16, .031), bola_e=at(L * .47, -W * .16, .029), dedos=at(L * .70, -s * W * .05, .024), peito=at(.035, 0, .078), dir=d, lado=n)
def corpo(quem, assado, passo=.006):
    """The dummy as a grid of distances: the trunk, the legs, the feet; the neck and the shoulders are the sculpture's own."""
    P = GENTE[quem]; lo = np.array([-.42, -.03, -.27], F32); hi = np.array([.42, 1.635, .33]); n = np.ceil((hi - lo) / passo).astype(int) + 1; eixo = [(lo[k] + passo * np.arange(n[k])).astype(F32) for k in range(3)]; D = np.full(n, .5, F32)
    def poe(f, c0, c1, k):
        """f: a volume, asked only where it can matter (its own box and the breadth of the joint)."""
        i0 = [max(0, int((c0[a] - .06 - lo[a]) / passo)) for a in range(3)]; i1 = [min(n[a], int((c1[a] + .06 - lo[a]) / passo) + 2) for a in range(3)]; s = tuple(slice(a, b) for a, b in zip(i0, i1)); g = np.stack(np.meshgrid(*[eixo[a][s[a]] for a in range(3)], indexing='ij'), -1); d = f(g).astype(F32); D[s] = smin(D[s], d, k) if k else np.minimum(D[s], d)
    cap = lambda a, b, r0, r1, k: poe(lambda g: capsula(g, a, b, r0, r1), np.minimum(a, b) - max(r0, r1), np.maximum(a, b) + max(r0, r1), k)
    for c, r, giro, k in P['massas']: poe(lambda g: elipse(g, c, r, giro), np.array(c) - max(r), np.array(c) + max(r), k)
    for q in P['pernas']:
        H, K, A = [np.array(a) for a in q[:3]]; r = P['rp']; m = K + (A - K) * .30 + [0, 0, -.012]; cap(H, K, r[0], r[1], .06); cap(K, m, r[1] * .96, r[2], .03); cap(m, A, r[2], r[3], .02); e = pe_de(q, P['pe'])
        cap(A, e['calcanhar'], r[3], .037, .02); cap(e['calcanhar'], e['bola_d'], .035, .031, .02); cap(e['calcanhar'], e['bola_e'], .035, .029, .02); cap(e['peito'], (e['bola_d'] + e['bola_e']) / 2, .036, .028, .03); cap(e['bola_d'], e['dedos'], .030, .024, .015); cap(e['bola_e'], e['dedos'], .028, .024, .015)
    # the neck and the shoulders are the sculpture's: the near points of its skin, the side by their way out; where it was cut the dummy goes on
    z = np.load(assado); v = z['v'].astype(np.float64) / 1000 + [0, 1.7, 0]; f = z['f']; a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; ar = np.cross(b - a, c - a); m = np.minimum(np.minimum(a[:, 1], b[:, 1]), c[:, 1]) < 1.63; a, b, c, ar = a[m], b[m], c[m], ar[m]
    U = [(i / 4, j / 4) for i in range(5) for j in range(5 - i)]; pts = np.concatenate([a + u * (b - a) + w * (c - a) for u, w in U]); fn = np.tile(nrm(ar), (len(U), 1)); arv = cKDTree(pts)
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); e, ne = np.unique(e, axis=0, return_counts=True); e = e[ne == 1]; e = e[v[e].mean(1)[:, 1] < 1.60]; borda = cKDTree(np.concatenate([v[e[:, 0]] * (1 - k) + v[e[:, 1]] * k for k in (0, .33, .67)]))
    cap((0, 1.42, -.030), (0, 1.62, -.008), .040, .040, 0)
    for l in range(2):   # (the shoulder: from the root of the neck to the arm in one slope, and the arm's first hand's breadth)
        S, E, W = [np.array(k) for k in P['braco'][l]]; r = P['r'][0]; cap(S * [.52, 1, 1] + [0, .046, -.014], S * [.94, 1, 1] + [0, .004, -.004], .056, r + .004, .035); cap(S, S + (E - S) * .20, r + .003, r - .002, .022)
    j0 = int((1.40 - lo[1]) / passo); g = np.stack(np.meshgrid(eixo[0], eixo[1][j0:], eixo[2], indexing='ij'), -1); q = g.reshape(-1, 3); d, _ = arv.query(q, distance_upper_bound=.034); perto = np.where(np.isfinite(d))[0]; d, i = arv.query(q[perto], k=6)
    w = 1 / (d + 5e-4) ** 2; s = ((q[perto][:, None] - pts[i]) * fn[i]).sum(-1); s = (s * w).sum(1) / w.sum(1); B = np.full(len(q), .5, F32); r = np.where(d[:, 0] < .004, s, np.sign(s) * d[:, 0])
    longe = borda.query(pts[i[:, 0]], distance_upper_bound=.02)[0]; B[perto] = np.where(longe > np.maximum(.004, .35 * np.abs(r)), r, np.maximum(r, .003 + .5 * np.abs(r))); B = B.reshape(g.shape[:3]); T = D[:, j0:]; D[:, j0:] = np.where(g[..., 1] > 1.56, np.minimum(T, B), smin(T, B, .034))
    return np.ascontiguousarray(D), n.astype(np.int64), lo, passo
def fontes(quem): return os.path.join(ONDE['pele'], f'assado-{quem}.npz'), os.path.join(ONDE['bracos'], '%s-bracos.npz' % ('um' if quem == 'pai' else 'dois'))
def velho(arq, *de):
    """Is it missing, or older than what it is made from? (a head made again, and the cloth kept the shade of the old one)"""
    return not os.path.exists(arq) or os.path.getmtime(arq) < max(os.path.getmtime(f) for f in de)
def manequim(quem):
    """The dummy, made once a folder: its grid, and its net for the shade and the pictures."""
    arq = os.path.join(ONDE['pasta'], f'manequim-{quem}.npz'); pele = fontes(quem)[0]
    if velho(arq, pele):
        from skimage.measure import marching_cubes
        D, n, lo, p = corpo(quem, pele); v, f, _, _ = marching_cubes(D, 0.); np.savez(arq, D=D, n=n, lo=lo, p=p, v=(v * p + lo).astype(F32), f=f.astype(np.int32))
    return np.load(arq)

# ------------------------------------------------------------------ the cloth: its cut, its threads, its fall ------------------------------------------------------------------
KN = ['h', 'grav', 'damp', 'est', 'comp', 'cis', 'dob', 'gap', 'mu', 'auto', 'muc', 'vmax', 'cinto_y', 'cinto_r', 'cinto_l', 'cinto_tilt', 'cinto_z', 'sela', 'cola', 'corda', 'chao', 'dens', 'colax']
# larg: the whole width (the sleeves are its ends); corpo: half the width under the sleeves; manga: how deep the sleeve; cava: how far the underarm slants; desce: from the shoulder to the hem, before the cord takes its share
PANO = dict(
    pai=dict(semente=11, larg=1.25, corpo=.45, manga=.210, cava=.08, nesga=.065, desce=1.375, fenda=.200, meio=.114, dens=.33, dobra=1.5e-5, cinto=1.035, bojo=.085, corda=.0050, topo=1.55, frente=1.458, nuca=1.500, corte=((.064, .17, 2), (.027, .20, 1)), mescla=.030, bainha=1.6),
    filha=dict(semente=23, larg=1.18, corpo=.43, manga=.200, cava=.08, nesga=.065, desce=1.575, fenda=.186, avante=.012, meio=.106, dens=.24, dobra=7e-6, cinto=1.135, bojo=.070, corda=.0045, topo=1.56, frente=1.447, nuca=1.499, corte=((.026, .186, 1), (.028, .186, 1)), bainha=1.6))
# fenda: half the slit of the neck; meio: where its ends lie on the shoulder; frente, nuca: how low its edge may fall; franzido on the shoulder; dens: kg/m2; dobra: how stiff (N m); cinto: the height of the cord, bojo: how much cloth is drawn up over it, corda: how thick it is
class Pano:
    def __init__(s, quem, **k):
        s.quem = quem; s.P = dict(PANO[quem], **k); s.C = GENTE[quem]; z = manequim(quem); s.G, s.gn, s.g0, s.gs = np.ascontiguousarray(z['D'], F32), z['n'].astype(np.int64), z['lo'].astype(F32), float(z['p']); L.corpo(_p(s.G), _p(s.gn), _p(s.g0), _f(s.gs)); s.Ba = None; s.braco(0, 0)
    def braco(s, k, q=0, on=1):
        """The arms: k 0 out to the sides, 1 as the upper arm stands; q 0 straight, 1 with the elbow bent as it stands."""
        B = np.array(s.C['braco'], float); o = np.zeros_like(B)
        def gira(a, b, t): an = np.arccos(np.clip(a @ b, -1, 1)); return a if an < 1e-4 else (np.sin((1 - t) * an) * a + np.sin(t * an) * b) / np.sin(an)
        for l in range(2):
            S, E, W = B[l]; lado = 1 if l else -1; u1, c1 = nrm(E - S), np.linalg.norm(E - S); u2, c2 = nrm(W - E), np.linalg.norm(W - E); a0 = nrm(np.array([lado, -.06, 0.])); d1 = gira(a0, u1, k); d2 = gira(d1, u2, q); o[l] = [S, S + d1 * c1, S + d1 * c1 + d2 * (c2 + .075)]   # (and the hand)
        novo = np.ascontiguousarray(o, F32); velho = novo if s.Ba is None else s.Ba; s.B = novo; s.Ba = novo; r = s.C['r']; return novo, velho
    def poe_bracos(s, a, b, on=1): L.bracos(_p(b), _p(a), _p(np.array([*s.C['r'], .02], F32)), ctypes.c_int(on))
    def dist(s, p, so=False):
        p = np.ascontiguousarray(p, F32); d = np.zeros(len(p), F32); g = np.zeros((len(p), 3), F32); (L.solido if so else L.distancia)(_p(p), _l(len(p)), _p(d), _p(g)); return d, g
    def corte(s, sp, n=1):
        """The cloth on the table: which points are cloth, the length of each thread, where it is sewn. sp: the coarsest net; n: into how many each of its threads is parted."""
        P = s.P; fios = lambda k: int(round(P[k] / sp)) * n; m = int(round(P['larg'] / 2 / sp)) * n; H = fios('desce') + 1; jm, cb, cv, fe, ca = fios('manga'), fios('corpo'), fios('cava'), fios('fenda'), int(round(P.get('nesga', .055) / sp)) * n; sp = sp / n; W = 2 * m + 1; Xc = (np.arange(W) - m) * sp; J = np.arange(H) * sp; ax = np.abs(Xc)
        jc = jm + cv; jb = np.full(W, H - 1); d = np.abs(np.arange(W) - m) - cb; fora = d > 0
        jb[fora] = np.maximum(jm, np.round(jc - d[fora] * (jc - jm) / max(1, ca))).astype(int); cose = (np.abs(np.arange(W) - m) >= fe).astype(np.int32)
        ok = np.arange(H)[:, None] <= jb[None]; idx = lambda l, j, i: (l * H + j) * W + i; par = [(idx(0, 0, i), idx(1, 0, i)) for i in range(W) if cose[i]]; par += [(idx(0, jb[i], i), idx(1, jb[i], i)) for i in range(W) if fora[i]]; par += [(idx(0, j, i), idx(1, j, i)) for i in (m - cb, m + cb) for j in range(jc, H)]
        # (where the outline of the underarm steps, the threads between two steps are sewn too)
        for i in range(W):
            if fora[i]:
                v = i - 1 if i > m else i + 1
                for j in range(jb[i] + 1, min(jb[v], jc) + 1):
                    if j <= jb[v]: par.append((idx(0, j, v), idx(1, j, v)))
        par = np.unique(np.array(par, np.int32), axis=0); sew = np.zeros((2, H, W), bool); sew.reshape(-1)[par.ravel()] = True; perto = np.minimum(ndi.distance_transform_cdt(~sew[0], 'chessboard'), 99).astype(np.int32); perto = np.stack([perto] * 2)
        ru = np.where(ok[:, :-1] & ok[:, 1:], sp, 0); ru = np.pad(ru, ((0, 0), (0, 1))); rv = np.where(ok[:-1] & ok[1:], sp, 0); rv = np.pad(rv, ((0, 1), (0, 0))); ru, rv = [np.stack([a, a]).astype(F32) for a in (ru, rv)]
        meia = np.ones((H, W)); meia[0] *= .5; meia[jb, np.arange(W)] *= .5; meia[:, m - cb][jc:] *= .5; meia[:, m + cb][jc:] *= .5; mas = np.stack([meia, meia]) * P['dens'] * sp * sp
        XX, JJ = np.meshgrid(Xc, J); dur = np.ones((2, H, W), F32); gr = np.ones((2, H, W), F32); hem = np.exp(-((P['desce'] - JJ) / .012) ** 2); mang = np.exp(-((P['larg'] / 2 - np.abs(XX)) / .010) ** 2); gola = np.exp(-(JJ / .010) ** 2) * (np.abs(XX) < P['fenda']); dur += 2.0 * (hem + mang + gola)[None]; mas *= 1 + (P['bainha'] * (np.exp(-((P['desce'] - JJ) / .010) ** 2) + np.exp(-((P['larg'] / 2 - np.abs(XX)) / .010) ** 2)) + 1.2 * np.exp(-(JJ / .010) ** 2) * (np.abs(XX) < P['fenda']))[None]
        pes = 1 / (1 + P.get('inercia', 9) * np.exp(-(JJ / .085) ** 2) * (np.abs(XX) < P['corpo'])); pes = np.stack([pes, pes]).astype(F32); mas = mas / pes
        return dict(n=n, fe=fe, ca=ca, pes=pes, W=W, H=H, sp=sp, m=m, cb=cb, jm=jm, jc=jc, jb=jb.astype(np.int32), cose=cose, ok=ok, par=par, perto=perto, ru=ru, rv=rv, mas=mas.astype(F32), dur=dur.astype(F32), gr=gr, X=XX, J=JJ)
    def monta(s, sp, n=1):
        s.sp0 = sp; P = s.P; M = s.M = s.corte(sp, n); sp = M['sp']; c = lambda a: _p(np.ascontiguousarray(a)); L.novo(_l(M['W']), _l(M['H']), _f(sp), c(M['jb']), c(M['cose']), c(M['ru']), c(M['rv']), c(M['mas']), c(M['pes']), c(M['dur']), c(M['gr']), c(M['par']), _l(len(M['par'])), c(M['perto'])); r = M['J'] > P['manga'] + P['cava'] + .05; L.rotulo(c(np.stack([r, r]).astype(np.uint8))); return M
    def fina(s):
        """The same cloth with twice the threads: a point between every two, on the curve of its neighbours."""
        A = s.M; x = s.le().astype(float); M = s.monta(s.sp0, A['n'] * 2); ok = A['ok']; H, W = ok.shape; y = np.zeros((2, M['H'], M['W'], 3))
        def estende(v, ok):
            v = v.copy(); ok = ok.copy()
            for _ in range(4):
                soma = np.zeros_like(v); q = np.zeros(ok.shape); 
                for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    a = np.roll(v, d, (0, 1)); oa = np.roll(ok, d, (0, 1)); b = np.roll(v, (2 * d[0], 2 * d[1]), (0, 1)); ob = np.roll(ok, (2 * d[0], 2 * d[1]), (0, 1)); lim = np.ones(ok.shape, bool)
                    if d[0] == 1: lim[:2] = False
                    if d[0] == -1: lim[-2:] = False
                    if d[1] == 1: lim[:, :2] = False
                    if d[1] == -1: lim[:, -2:] = False
                    g = oa & ob & lim; soma += np.where(g[..., None], 2 * a - b, 0); q += g
                n = ~ok & (q > 0); v[n] = soma[n] / q[n][:, None]; ok |= n
            return v
        e = [estende(x[l], ok) for l in (0, 1)]; c = A['cose'].astype(bool)
        def meio(v, eixo, antes, depois):
            v = np.moveaxis(v, eixo, 0); p = np.concatenate([antes[None], v, depois[None]]); r = np.zeros((2 * len(v) - 1,) + v.shape[1:]); r[::2] = v; r[1::2] = .5625 * (v[:-1] + v[1:]) - .0625 * (p[:-3] + p[3:]); return np.moveaxis(r, 0, eixo)
        for l in (0, 1):
            v = e[l]; cima = np.where(c[:, None], e[1 - l][1], 2 * v[0] - v[1]); a = meio(v, 0, cima, 2 * v[-1] - v[-2]); y[l] = meio(a, 1, 2 * a[:, 0] - a[:, 1], 2 * a[:, -1] - a[:, -2])
        i = M['par']; f = y.reshape(-1, 3); m = (f[i[:, 0]] + f[i[:, 1]]) / 2; f[i[:, 0]] = m; f[i[:, 1]] = m; y = y.astype(F32); L.entra(_p(np.ascontiguousarray(y)), None); return y
    def comeco(s, M):
        P = s.P; X, J = M['X'], M['J']; ax = np.abs(X); b = P['corpo'] + np.clip(1 - (J - P['manga']) / P['cava'], 0, 1) * P.get('nesga', .055)
        d_ombro = np.hypot(np.maximum(P['fenda'] - ax, 0), J); d_lado = np.where(ax < P['corpo'], np.where(J > P['manga'] + P['cava'], P['corpo'] - ax, np.hypot(P['corpo'] - ax, P['manga'] + P['cava'] - J)), 9); d_manga = np.where(ax > P['corpo'] - .06, np.hypot(np.maximum(P['corpo'] - ax, 0), np.maximum(P['manga'] + np.clip(P['corpo'] + P.get('nesga', .055) - ax, 0, P.get('nesga', .055)) * P['cava'] / P.get('nesga', .055) - J, 0)), 9)
        perto = np.minimum(np.minimum(d_ombro, d_lado), d_manga); f = np.clip(perto / .085, 0, 1) ** .7; am = .165 + .075 * np.clip((J - .55) / .7, 0, 1); x = np.zeros((2, M['H'], M['W'], 3), F32)
        for l in range(2): x[l, ..., 0] = X; x[l, ..., 1] = P['topo'] - J; x[l, ..., 2] = -.02 + (1 if l == 0 else -1) * (am if l == 0 else .165) * f
        x += np.random.default_rng(P['semente']).normal(0, .0005, x.shape); x[1] = np.where((d_ombro < 1e-6)[..., None] | (perto < 1e-6)[..., None], x[0], x[1]); return x
    def K(s, **k):
        P = s.P; b = dict(h=1 / 480, grav=9.81, damp=2.5, est=700., comp=60., cis=34., dob=P['dobra'] * P.get('duro', 4.) ** (1 - np.log2(s.M['n']) / 2), gap=.0048, mu=.45, auto=P.get('grosso', .0060) / s.M['n'] ** .62, muc=.35, vmax=1.0, cinto_y=9, cinto_r=9, cinto_l=.008, cinto_tilt=-.06, cinto_z=.15, sela=0, cola=0, corda=0, chao=-9, dens=P['dens'], colax=0); b.update(k); return np.array([b[n] for n in KN], F32)
    def anda(s, sub, K, pin=None):
        d = np.zeros(3, F32); i, x = pin if pin is not None and len(pin[0]) else (np.zeros(1, np.int32), np.zeros((1, 4), F32)); L.passo(_l(sub), _p(K), _p(np.ascontiguousarray(i, np.int32)), _p(np.ascontiguousarray(x, F32)), _l(len(i) if pin is not None else 0), _p(d)); return d
    def le(s, v=False):
        M = s.M; x = np.zeros((2, M['H'], M['W'], 3), F32); u = np.zeros_like(x); e = np.zeros((2, M['H'], M['W']), np.uint8); L.sai(_p(x), _p(u), _p(e)); s.est = e; return (x, u) if v else x
    def altura(s, x, z):
        """How high the shoulder's top is there."""
        y = np.linspace(1.62, 1.36, 260); x = np.atleast_1d(x); z = np.atleast_1d(z); n = len(x); d, _ = s.dist(np.stack([np.repeat(x, 260), np.tile(y, n), np.repeat(z, 260)], 1), True); m = d.reshape(n, 260) < .0052; return np.where(m.any(1), y[np.argmax(m, 1)], -9.)
def faces(M, l):
    H, W = M['H'], M['W']; ok = M['ok']; q = (ok[:-1, :-1] & ok[:-1, 1:] & ok[1:, :-1] & ok[1:, 1:]).ravel(); i = (np.arange(H - 1)[:, None] * W + np.arange(W - 1)[None]).ravel()[q] + l * W * H; a = [np.stack([i, i + W, i + 1, i + 1, i + W, i + W + 1], 1).reshape(-1, 3)]
    # (where the cut slants, half a square)
    c = [ok[:-1, :-1], ok[:-1, 1:], ok[1:, :-1], ok[1:, 1:]]; b = (np.arange(H - 1)[:, None] * W + np.arange(W - 1)[None]) + l * W * H; e = [0, 1, W, W + 1]
    for f, (p, q_, r) in enumerate(((2, 3, 1), (0, 2, 3), (0, 3, 1), (0, 2, 1))): m = c[p] & c[q_] & c[r] & ~c[f]; a.append(np.stack([b[m] + e[p], b[m] + e[q_], b[m] + e[r]], 1))
    a = np.concatenate(a); return a if l == 0 else a[:, [0, 2, 1]]
def junta(x, M):
    """The two sheets as one net: sewn points are one point. Its points, its triangles, and of each point of the two sheets which one it became."""
    n = x.reshape(-1, 3).shape[0]; pr = M['par']; _, k = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), (n, n)), False); f = np.concatenate([faces(M, 0), faces(M, 1)]); _, prim = np.unique(k, return_index=True); return x.reshape(-1, 3)[prim], k[f], k
def normais_de(v, f):
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); return nrm(np.stack([np.bincount(f.ravel(), np.repeat(c[:, k], 3), len(v)) for k in range(3)], 1))
def aperta(v, f, cel):
    """A net made light: one point a cell."""
    k = np.floor(v / cel).astype(np.int64); k -= k.min(0); m = k.max(0) + 1; u, inv = np.unique(k[:, 0] * m[1] * m[2] + k[:, 1] * m[2] + k[:, 2], return_inverse=True); inv = inv.ravel(); n = np.bincount(inv); w = np.stack([np.bincount(inv, v[:, c]) / n for c in range(3)], 1); g = inv[f]; g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]; return w, g
def figura_de(quem, corpo_=False):
    """What stands round the cloth, in a picture and in its sky: the sculpture's head, the arms, the mug, the feet (and, only for the shade it makes, the dummy)."""
    arq = os.path.join(ONDE['pasta'], f'gente-{quem}.npz')
    if velho(arq, *fontes(quem)):
        z, a = map(np.load, fontes(quem)); va, fa = aperta(a['v'].astype(float), a['f'], .0035); np.savez(arq, v=z['v'] / 1000 + [0, 1.7, 0], f=z['f'], va=va, fa=fa)
    z = np.load(arq); o = [(z['v'], z['f'], [.50, .36, .28]), (z['va'], z['fa'], [.50, .36, .28])]; caneca = os.path.join(ONDE['bracos'], 'caneca-posta.npz')
    if quem == 'pai' and os.path.exists(caneca): c = np.load(caneca); o.append((c['v'].astype(float), c['f'], [.30, .22, .16]))
    c = manequim(quem); v, f = c['v'].astype(float), c['f']; o.append((v, f, [.30, .30, .31]) if corpo_ else (v, f[(v[f][..., 1] < .42).all(1)], [.36, .30, .26])); return o
def retrato(partes, arq, vistas=((0, 0),), alto=1.95, centro=(0, .92, 0), px=520, dirs=40, sol=(-.62, .50, .60), forma=1.0, sola=1.0):
    from PIL import Image
    V, Fc, Nn, Co = [], [], [], []; b = 0
    for v, f, cor in partes: V.append(v); Fc.append(f + b); Nn.append(normais_de(v, f)); Co.append(np.broadcast_to(cor, (len(v), 3))); b += len(v)
    V = np.ascontiguousarray(np.concatenate(V), F32); Fc = np.ascontiguousarray(np.concatenate(Fc), np.int32); Nn = np.ascontiguousarray(np.concatenate(Nn), F32); Co = np.concatenate(Co); c = np.array(centro, F32); cg = np.array([0, .92, 0], F32)
    cru = dirs == 0; nd = max(dirs, 1); k = np.arange(nd) + .5; y = 1 - 1.6 * k / nd; a = np.sqrt(1 - y * y); D = np.stack([np.cos(k * 2.39996) * a, y, np.sin(k * 2.39996) * a], 1).astype(F32); O = np.ones(len(V), F32); s = nrm(np.array(sol, float)).astype(F32); sh = np.ones(len(V), F32)
    L.ceu(_p(V), _l(len(V)), _p(Fc), _l(len(Fc)), _p(V), _p(Nn), _l(len(V)), _p(D), _p((.6 + .4 * D[:, 1]).astype(F32)), _l(nd), _l(900), _p(cg), _f(.98), _f(.004), _p(O)); L.ceu(_p(V), _l(len(V)), _p(Fc), _l(len(Fc)), _p(V), _p(Nn), _l(len(V)), _p(np.ascontiguousarray(s[None])), _p(np.ones(1, F32)), _l(1), _l(2400), _p(cg), _f(.98), _f(.0030), _p(sh)); sair = []
    if cru: O[:] = 1; sh[:] = .5   # (to see what is where, without light)
    for gr, tomba in vistas:
        a, t = np.radians(gr), np.radians(tomba); d = np.array([np.sin(a) * np.cos(t), np.sin(t), np.cos(a) * np.cos(t)], F32); rx, ry = px, int(px * forma); Z = np.zeros(rx * ry, F32); T = np.zeros(rx * ry, np.int32); S = np.zeros((len(V), 3), F32); L.vista(_p(V), _l(len(V)), _p(Fc), _l(len(Fc)), _p(d), _p(c), _f(alto), _l(rx), _l(ry), _p(Z), _p(T), _p(S))
        im = np.full((ry * rx, 3), .055); m = T >= 0; tr = Fc[T[m]]; yy, xx = np.divmod(np.where(m)[0], rx); A, B, Q = S[tr[:, 0]], S[tr[:, 1]], S[tr[:, 2]]; den = (B[:, 0] - A[:, 0]) * (Q[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (Q[:, 0] - A[:, 0]); den = np.where(np.abs(den) < 1e-9, 1, den); dx, dy = xx + .5 - A[:, 0], yy + .5 - A[:, 1]; u = (dx * (Q[:, 1] - A[:, 1]) - dy * (Q[:, 0] - A[:, 0])) / den; w = ((B[:, 0] - A[:, 0]) * dy - (B[:, 1] - A[:, 1]) * dx) / den
        ip = lambda q: q[tr[:, 0]] * (1 - u - w)[:, None] + q[tr[:, 1]] * u[:, None] + q[tr[:, 2]] * w[:, None]; n = nrm(ip(Nn)); vira = (n @ d) < 0; n[vira] *= -1; cor_ = ip(Co); cor_[vira] = cor_[vira] * [.35, .55, 1.1] + [0, .02, .10]; o = ip(O[:, None])[:, 0] * np.where(vira, .8, 1); l = np.clip((n @ s + .08) / 1.08, 0, 1) * ip(sh[:, None])[:, 0] * np.where(vira, .25, 1); im[m] = cor_ * (np.array([.40, .44, .50]) * (o ** 1.3 * (.72 + .28 * n[:, 1]))[:, None] + np.array([1.18, 1.06, .92]) * (sola * l)[:, None]); sair.append((np.clip(im.reshape(ry, rx, 3), 0, 1) ** .4545 * 255).astype(np.uint8))
    Image.fromarray(np.concatenate(sair, 1)).save(arq, quality=92)
def ver(p, x, arq, **k):
    M = p.M; v = x.reshape(-1, 3).astype(float); f = np.concatenate([faces(M, 0), faces(M, 1)]); u = np.unique(f); r = np.zeros(len(v), int); r[u] = np.arange(len(u)); retrato([(v[u], r[f], [.62, .57, .50] if p.quem == 'pai' else [.56, .30, .26])] + figura_de(p.quem), arq, **k)

# ------------------------------------------------------------------ the hands that dress ------------------------------------------------------------------
class Cai(Pano):
    on = 1
    def __init__(s, quem, **k): super().__init__(quem, **k); s.nos_ = 0; s.T = 0.; s.t0 = time.time(); s.hz = 480; s.r = np.random.default_rng(s.P['semente']); s.franzido = s.r.normal(0, .010, 25); s.nos = s.r.uniform(-1, 1, (2, 14)); s.dedos = s.r.uniform(.045, .080, (2, 9)); s.pregas = [s.prega() for _ in (0, 1)]
    def prega(s):
        """The gathers a hand makes under a cord: each takes its own width of cloth, 3 to 7 cm, and here and there none. Gives, along the cloth, the phase and how deep."""
        P = s.P; x, f, a = [-P['corpo'] - .05], [0.], [1.]
        while x[-1] < P['corpo'] + .05: w = float(np.clip(np.exp(s.r.normal(np.log(P.get('prega', .042)), .38)), .028, .085)); x.append(x[-1] + w); f.append(f[-1] + 2 * np.pi); a.append(float(np.clip(w / .045, .55, 1.15)) * (.25 if s.r.random() < .16 else 1))
        return np.array(x), np.array(f), np.array(a)
    def serra(s, xs):
        """The ridge of the shoulder: its height and its place, for each distance from the middle."""
        z = np.linspace(-.10, .05, 31); Y = np.array([s.altura(np.full(31, x), z) for x in xs]); k = Y.argmax(1); return Y.max(1), z[k]
    def fase(s, nome, seg, kk, arm=None, maos=None, quadro=1 / 60):
        s.hz = 480 * s.M['n']; L.contato(_f(.42), ctypes.c_int(1 if s.M['n'] == 1 else 2)); n = max(1, round(seg / quadro)); sub = max(1, round(s.hz * quadro)); h = 1 / s.hz; d = None
        for i in range(n):
            u = (i + 1) / n; ks = kk(u) if callable(kk) else kk; pin = None
            if maos: x = s.le(); q = [m(u, x) for m in maos]; pin = (np.concatenate([a for a, _ in q]).astype(np.int32), np.concatenate([b for _, b in q]).astype(F32)); pin[1][:, 3] /= s.M['n']
            if arm:
                B, A = s.braco(*arm(u)); A = A.copy()
                for q in range(sub): s.poe_bracos(np.ascontiguousarray(A + (B - A) * (q / sub), F32), np.ascontiguousarray(A + (B - A) * ((q + 1) / sub), F32)); d = s.anda(1, s.K(h=h, **ks), pin)
            else: s.poe_bracos(s.B, s.B, s.on); d = s.anda(sub, s.K(h=h, **ks), pin)
            s.nos_ = L.desata(_l(1 if s.nos_ < 4 and i % 3 else 6 if i < n - 1 else 40), _f(.0025 / s.M['n']), _f(.05))
        s.T += seg; print(f'{nome:8s} {s.T:.2f}s estica {d[0]*100:.1f}% pior {d[1]*100:.0f}% anda {d[2]*1000:.0f} mm/s, {s.nos_} fios cruzados  [{time.time()-s.t0:.0f} s]', flush=True)
    idx = lambda s, l, j, i: (l * s.M['H'] + j) * s.M['W'] + i
    def ombros(s, w, ate=.6):
        """The hands on the shoulders: the two ends of the neck are brought in, so that its front falls in a curve; the rest of the shoulder is gathered a little."""
        M, P = s.M, s.P; Xc = M['X'][0]; ax = np.abs(Xc); sp = M['sp']; nos = np.concatenate([sg * (P['fenda'] + np.r_[-.6 * sp, .6 * sp, np.cumsum(k)]) for sg, k in zip((-1, 1), s.dedos)]); nos = nos[np.abs(nos) < min(P['larg'] / 2 - .03, P['fenda'] + ate)]; c = np.unique([np.argmin(np.abs(Xc - n)) for n in nos]); f = np.clip((ax[c] - P['fenda']) / .06, 0, 1)   # (a finger here and a finger there, so that the wool between them may rise in a fold)
        tx = np.sign(Xc[c]) * (P['meio'] + P.get('franze', .80) * (ax[c] - P['fenda'])) + np.interp(Xc[c], np.linspace(-.6, .6, 25), s.franzido) * f; ty, tz = s.serra(tx); tz = tz + P.get('avante', .018); cv = np.abs(tx) > .19; ty = np.where(cv, 1.47 - .06 * (np.abs(tx) - .19), ty + .005); tz = np.where(cv, -.02, tz)
        t = np.stack([tx, ty, tz], 1); cz = M['cose'][c] == 1; ip = np.concatenate([s.idx(0, 0, c), s.idx(1, 0, c[cz])]); al = np.concatenate([t, t[cz]]); return lambda u, x: (ip, np.concatenate([al, np.full((len(al), 1), w(u))], 1))
    def pele(s, x, y, lado, folga):
        """Where the cloth's own middle is when it lies on the breast (lado 1) or on the back (-1), at those heights."""
        z = np.linspace(.30, -.04, 171) * lado - .01; n = len(x); d, _ = s.dist(np.stack([np.repeat(x, 171), np.repeat(y, 171), np.tile(z, n)], 1), True); d = d.reshape(n, 171); k = np.maximum(np.argmax(d < folga, 1), 1); i = np.arange(n); a, b = d[i, k - 1], d[i, k]; t = np.clip((a - folga) / np.maximum(a - b, 1e-6), 0, 1); return z[k - 1] + (z[k] - z[k - 1]) * t
    def curva(s, ym, lado, n=70):
        """The edge of the neck, from its middle to the end of the slit, lying on the body: hung from the two shoulders, not cut with a compass."""
        P = s.P; xe = P['meio']; ye, ze = s.serra(np.array([xe])); t = np.linspace(0, 1, n); x = xe * t; y = ym + (ye[0] + .004 - ym) * t ** P.get('redondo', 1.75); z = s.pele(x, y, lado, .0062); ze = ze[0] + P.get('avante', .018); f = sst(.70, 1, t); z = z * (1 - f) + ze * f; q = np.stack([x, y, z], 1); return q, np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    def gola(s, w):
        """The hand that settles the neck once the tunic is on: the front falls to where its own length lets it, the back lies on the nape."""
        M, P = s.M, s.P; Xc = M['X'][0]; ax = np.abs(Xc); c = np.where(ax < P['fenda'] - .4 * M['sp'])[0]; ids, alvo = [], []
        if not hasattr(s, 'gola_'):
            s.gola_ = []
            for l, lim in ((0, P['frente']), (1, P['nuca'])):
                ym = lim
                for y in np.arange(1.545, lim - 1e-6, -.004):
                    if s.curva(y, 1 - 2 * l)[1][-1] > .97 * P['fenda']: ym = y; break
                s.gola_.append(s.curva(ym, 1 - 2 * l)); print(f'   a gola, {"atras" if l else "a frente"}: desce a {ym:.3f}; a curva mede {s.gola_[-1][1][-1]*1000:.0f} mm, o pano {P["fenda"]*1000:.0f}', flush=True)
        for l in (0, 1):
            q, S_ = s.gola_[l]; k = ax[c] / P['fenda'] * S_[-1]; t = np.stack([np.interp(k, S_, q[:, e]) for e in range(3)], 1); t[:, 0] *= np.sign(Xc[c]); ids.append(s.idx(l, 0, c)); alvo.append(t)
        ip = np.concatenate(ids); al = np.concatenate(alvo); return lambda u, x: (ip, np.concatenate([al, np.full((len(al), 1), w(u))], 1))
    def quieta(s, w):
        """What has fallen well is held where it is, while the hands are busy elsewhere: the neck, down to a palm below its edge."""
        M, P = s.M, s.P; x0 = s.le().astype(float); m = (np.abs(M['X']) < P['fenda'] + .02) & (M['J'] < .105) & M['ok']; j, i = np.where(m); ip = np.concatenate([s.idx(l, j, i) for l in (0, 1)]); al = np.concatenate([x0[l][m] for l in (0, 1)]); f = np.tile(sst(.105, .070, M['J'][m]) * sst(P['fenda'] + .02, P['fenda'], np.abs(M['X'][m])), 2); return lambda u, x: (ip, np.concatenate([al, (w(u) * f)[:, None]], 1))
    def cintura(s, w):
        """The hands round the waist: the fullness is shared by the whole cord, not left at the two sides."""
        M, P = s.M, s.P; Xc = M['X'][0]; ax = np.abs(Xc); yc = P['cinto']; cx, cz = P.get('eixo', (-.008, 0)); on = [np.interp(np.arange(M['W']), np.linspace(0, M['W'] - 1, 14), s.nos[l]) for l in (0, 1)]
        def f(u, x):
            ids, alvo = [], []
            for l in (0, 1):
                y = np.where(M['ok'], x[l, ..., 1], 9); j = np.argmin(np.abs(y - yc), 0); i = np.where((np.abs(y[j, np.arange(M['W'])] - yc) < .03) & (ax < P['corpo'] + 1e-6))[0]; i = np.concatenate([i, i, i]); j = np.clip(np.concatenate([j[i[:len(i) // 3]] + k for k in (-1, 0, 1)]), 0, M['H'] - 1); q = x[l, j, i]; lado = 1 if l == 0 else -1; a1 = np.pi / 2 * np.clip(Xc[i] / P['corpo'] + on[l][i] * P.get('solto', .07), -1, 1)
                a = np.arctan2(q[:, 0] - cx, (q[:, 2] - cz) * 1.25 * lado); b = a + np.clip(a1 - a, -.30, .30); rx = np.hypot(q[:, 0] - cx, (q[:, 2] - cz) * 1.25); fx, ff, fa = s.pregas[l]; d, _ = s.dist(q, True); quer = .0092 + .0046 * np.interp(Xc[i], fx, fa) * np.cos(np.interp(Xc[i], fx, ff)); rx = rx + np.clip(quer - d, -.02, .02) * sst(.03, .012, d - quer); ids.append(s.idx(l, j, i)); alvo.append(np.stack([cx + rx * np.sin(b), q[:, 1], cz + lado * rx * np.cos(b) / 1.25, np.full(len(i), w(u))], 1))
            return np.concatenate(ids), np.concatenate(alvo)
        return f
    def mangas(s, w):
        """The hand that draws the sleeves down by the arm: their upper line, that stood off it like the eaves of a roof, is laid on it, and the width goes into folds before and behind."""
        M = s.M; Xc = M['X'][0]
        def f(u, x):
            ids, alvo = [], []
            for l, sg in ((0, -1), (1, 1)):
                S0, E = [np.array(k, float) for k in s.C['braco'][l][:2]]; L_ = np.linalg.norm(E - S0); d = (E - S0) / L_; n = np.array([sg, 0, 0.]) - d * sg * d[0]; n /= np.linalg.norm(n); i = np.where(Xc * sg > .28)[0]; t = (x[0, 0, i] - S0) @ d; k = (t > .30 * L_) & (t < 1.1 * L_); i, t = i[k], t[k]
                if len(i) < 2: continue
                r = np.linspace(.015, .125, 56); a = S0 + d * t[:, None]; D, _ = s.dist((a[:, None] + n * r[None, :, None]).reshape(-1, 3)); m = D.reshape(len(i), -1) > .0070; r = r[np.where(m.any(1), m.argmax(1), 0)]; q = a + n * r[:, None]; p = np.concatenate([q, np.where(m.any(1), w(u) * np.clip((t / L_ - .30) / .2, 0, 1), 0)[:, None]], 1); ids += [s.idx(0, 0, i), s.idx(1, 0, i)]; alvo += [p, p]
            return np.concatenate(ids), np.concatenate(alvo)
        return f
    def passa(s, voltas=40):
        """The last ironing: where the cloth still goes through itself (under the cord, deep in an armpit) the threads round it are drawn smooth and untangled, by turns, until it does not."""
        M = s.M; x = s.le(); q, f, k = junta(x.astype(float), M); m = len(q); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; A = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (m, m)).tocsr(); A.data[:] = 1; g = np.maximum(np.asarray(A.sum(1)).ravel(), 1); usa = np.zeros(m, bool); usa[f.ravel()] = True; _, prim = np.unique(k, return_index=True); fl = np.zeros(len(k), np.uint8); L.solta(); n = [L.desata(_l(1), _f(0.), _f(1.))]
        for _ in range(voltas):
            n.append(L.desata(_l(6), _f(.0025 / M['n']), _f(.05)))
            if not n[-1]: break
            L.enleio(_p(fl)); q = s.le().astype(float).reshape(-1, 3)[prim]; w = np.zeros(m); w[k[fl > 0]] = 1
            for r in range(3): w = np.maximum(w, .72 ** (r + 1) * (A @ (w > 0).astype(float) > 0))
            i = np.where((w > 0) & usa)[0]
            for r in range(3): q[i] += .6 * w[i, None] * ((A[i] @ q) / g[i, None] - q[i])
            d, para = s.dist(q[i], True); q[i] += np.maximum(.0045 - d, 0)[:, None] * para; L.entra(_p(np.ascontiguousarray(q[k].reshape(x.shape), F32)), None)
        print(f'passada  {n[0]} fios cruzados; no fim {n[-1]}, em {len(n) - 1} voltas  [{time.time()-s.t0:.0f} s]', flush=True)
    def inteira(s, sp=.0115, mais=1):
        P, C = s.P, s.C; M = s.monta(sp); x = s.comeco(M); L.entra(_p(x), None); print(s.quem, M['W'], M['H'], 2 * M['ok'].sum(), 'pontos', flush=True); L.dbg(ctypes.c_int(0), _f(2.5), _f(.5)); g = P.get('segura', .25)
        s.fase('cai', .45, dict(vmax=.8, mu=.3), maos=[s.ombros(lambda u: .3)]); s.fase('dobra', .40, dict(vmax=1.4, mu=.3), arm=lambda u: (0, S(u)), maos=[s.ombros(lambda u: .25)]); s.fase('desce', 1.5, dict(vmax=1.4, mu=.35), arm=lambda u: (S(u), 1), maos=[s.ombros(lambda u: .25, .05), s.gola(lambda u: .05 * S(np.clip(2 * u - .6, 0, 1)))])
        s.fase('assenta', .30, dict(mu=.45), maos=[s.ombros(lambda u: g, .04), s.gola(lambda u: .06)]); s.fina(); rc = P.get('rc', .012); yc = P['cinto']; ci = dict(cinto_y=yc, cinto_l=.010)
        s.fase('aperta', .60, lambda u: dict(ci, cinto_r=.15 + (rc - .15) * S(u), mu=.2), maos=[s.cintura(lambda u: .06 * min(1, 4 * u) + .20 * S(np.clip(2 * u - 1, 0, 1))), s.ombros(lambda u: g, .04), s.gola(lambda u: .06)]); ci.update(cinto_r=rc, sela=1, corda=P['corda'])
        s.fase('puxa', .45, dict(ci, cola=P['bojo'] / .45, colax=P.get('lado', 0), mu=.35), maos=[s.ombros(lambda u: g, .04), s.gola(lambda u: .05)]); s.fase('fim', .6, dict(ci, damp=4, chao=0.), maos=[s.ombros(lambda u: g, .04), s.gola(lambda u: .05 * (1 - .8 * u))])
        if mais: s.fina(); s.fase('fino', .3, dict(ci, damp=5, chao=0.), maos=[s.ombros(lambda u: g, .04), s.gola(lambda u: .01)])
        s.passa(); s.punho(); return s.le()
    def punho(s):
        """The last hand: the sleeves laid by the arm, let go, and the iron once more."""
        P = s.P; ci = dict(cinto_y=P['cinto'], cinto_l=.010, cinto_r=P.get('rc', .012), sela=1, corda=P['corda'], chao=0.); g = P.get('segura', .25); m = [s.ombros(lambda u: g, .04), s.quieta(lambda u: .05)]; s.fase('mangas', .30, dict(ci, damp=3), maos=m + [s.mangas(lambda u: .05 * S(min(1, 2 * u)))]); s.fase('solta', .20, dict(ci, damp=5), maos=m + [s.mangas(lambda u: .05 * (1 - .75 * S(u)))]); s.passa()   # (the shoulders and the neck are held meanwhile: the weight of the sleeves drew a deep neck into a straight one. And the line of the sleeve is not let go altogether: wool that a hand has smoothed keeps the fold it was given, and this cloth, that knows no such thing, would stand off the arm again)

# ------------------------------------------------------------------ the finish ------------------------------------------------------------------
LX, LY, MARG = 1536, 1088, 12
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def figura(a, q=None):
    from PIL import Image
    f = io.BytesIO(); im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im.save(f, 'PNG', optimize=True) if q is None else im.save(f, 'JPEG', quality=q, subsampling=0); return ('data:image/png;base64,' if q is None else 'data:image/jpeg;base64,') + base64.b64encode(f.getvalue()).decode()
def liso(r, L, forma):
    """A quiet field of chance, L points wide its hills, 0 in the middle and about 1 its swing."""
    a = ndi.gaussian_filter(r.normal(size=forma), L, mode='wrap'); return a / a.std()

def trama(n, mm, r, torto=.16, grosso=.20, pelos=700, N=1024):
    """A square of plain weave of n by n threads mm apart, hand spun: each thread of its own width, that swells and thins along the way, wanders a little, and is made of twisted hair. Its slopes, its height, its tone (each repeats)."""
    p = N / n; y, x = np.mgrid[0:N, 0:N] + .5; onda = lambda L: (lambda a: a / a.std())(ndi.gaussian_filter1d(r.normal(size=(n, N)), L, axis=1, mode='wrap')); H = np.full((N, N), -9.); T = np.zeros((N, N))
    for eixo in range(2):
        a, b = (x, y) if eixo == 0 else (y, x); wob = onda(p * 1.3) * torto * .45 + onda(p * 6) * torto * .5; lar = .54 * (1 + grosso * (.55 * onda(p * 2.2) + .75 * onda(p * 9)) + .10 * r.normal(size=(n, 1))); lar = np.clip(lar, .30, .82); tm = .8 * onda(p * 5) + .35 * r.normal(size=(n, 1)); fa = r.uniform(0, 1, n); bi = np.minimum(b.astype(int), N - 1); i0 = np.floor(a / p).astype(int)
        for d in (-1, 0, 1):
            i = i0 + d; k = i % n; u = (a / p - i - .5) - wob[k, bi]; w = lar[k, bi]; q = 1 - (u / w) ** 2; cima = np.cos(np.pi * (b / p - .5)) * np.where((k + eixo) % 2 == 0, 1, -1); h = np.sqrt(np.maximum(q, 0)) * .52 * (w / .54) ** .7 + .30 * cima + .035 * np.sin(2 * np.pi * (b / p * .95 + u * 1.15 + fa[k])) + .02 * np.sin(2 * np.pi * (b / p * 2.3 + u * 2.4 + fa[k] * 7)); h = np.where(q > 0, h, -9); m = h > H; H = np.where(m, h, H); T = np.where(m, tm[k, bi], T)
    H = np.maximum(H, -.26)
    # (loose hairs that lie over the weave)
    from PIL import Image, ImageDraw
    im = Image.new('F', (N, N), 0); dr = ImageDraw.Draw(im)
    for _ in range(pelos):
        q = r.uniform(0, N, 2); a = r.uniform(0, 2 * np.pi); k = r.normal(0, .05); L = []
        for s in range(int(r.uniform(6, 22))): L.append(tuple(q)); q = q + 4 * np.array([np.cos(a), np.sin(a)]); a += k + r.normal(0, .09)
        v = float(r.uniform(.4, 1))
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if any(-9 < c[0] + ox < N + 9 and -9 < c[1] + oy < N + 9 for c in L): dr.line([(c[0] + ox, c[1] + oy) for c in L], fill=v, width=1)
    pe = ndi.gaussian_filter(np.asarray(im), .6, mode='wrap'); H = ndi.gaussian_filter(H, .8, mode='wrap') + .16 * pe; T = T + 1.4 * pe
    alt = H * mm; gx = 1.3 * np.tanh(1 / 1.3 * (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)) / (2 * n * mm / N)); gy = 1.3 * np.tanh(1 / 1.3 * (np.roll(alt, -1, 0) - np.roll(alt, 1, 0)) / (2 * n * mm / N)); return gx, gy, H, T
def tramas(q):
    r = np.random.default_rng(PANO[q]['semente'] + 40); n, mm, torto, grosso, pelos, mescla, vao = (64, 1.25, .22, .26, 1100, .31, .74) if q == 'pai' else (96, .85, .15, .17, 700, .20, .62); gx, gy, H, T = trama(n, mm, r, torto, grosso, pelos)
    l = 1 / np.sqrt(1 + gx * gx + gy * gy); T = np.tanh(T / T.std() * .7); Hn = (H - H.min()) / (H.max() - H.min()); cav = vao + (1.17 - vao) * sst(.0, .85, Hn);   # (vao: how dark it is between two threads: pale wool well trodden closes over itself, and dark gaps in it are a sack's)
    tom = cav * (1 + .30 * mescla * T); tom = tom / tom.mean()
    d = dict(tramaMM=n * mm); fig = figura(np.stack([-gx * l * .5 + .5, -gy * l * .5 + .5, np.clip(tom * .5, 0, 1)], -1), 94)
    if q == 'filha':
        # (the border, woven on tablets: thread by thread, a row of lozenges between two pale cords, in the madder's deep bath, the wool undyed and a little weld)
        a, b = 40, 48; j, i = np.mgrid[0:a, 0:b]; F = np.zeros((a, b), int); v = np.abs(j - (a - 1) / 2); F[(v > 17.5)] = 1; F[(v > 14.4) & (v < 16)] = 2; m = np.abs((i % 24) - 11.5); los = v / 11.5 + m / 11.5; F[(los < 1.02) & (los > .80)] = 1; F[(los < .52)] = 2; F[(los < .22)] = 0; F[(los > 1.42) & (v < 13)] = 1
        cor = np.array([[.150, .032, .030], [.42, .335, .245], [.33, .185, .075]]); E = 12; C = np.kron(cor[F], np.ones((E, E, 1))); y, x = np.mgrid[0:a * E, 0:b * E]; tr = (x / E + (np.where((y // E) % 2 == 0, 1, -1)) * (y % E) / E * .55) % 1; som = .62 + .5 * np.sin(np.pi * tr) ** .8 * np.sin(np.pi * ((y % E) + .5) / E) ** .5; som *= 1 + .15 * np.kron(r.normal(size=(a, b)), np.ones((E, E))) + .10 * np.kron(r.normal(size=(a, 1)), np.ones((E, E * b))); d['barra'] = figura(np.clip(ndi.gaussian_filter(C * som[..., None], (1.1, 1.1, 0), mode='wrap'), 0, 1) ** .4545, 93); d['barraMM'] = [34, 34 * b / a]
    return fig, d

class Folha:
    """The pattern on the picture: the front upright at the left, the back turned half round at the right, so that the sleeves of each lie beside the skirt of the other. X across from the middle, J down from the shoulder, in metres."""
    def __init__(s, M):
        sp = M['sp']; s.M, s.C, s.D, s.jm, s.jc, s.g, s.a = M['m'] * sp, M['cb'] * sp, (M['H'] - 1) * sp, M['jm'] * sp, M['jc'] * sp, M['fe'] * sp, M['ca'] * sp   # (as the threads fell: the whole of the pattern is a count of threads)
        s.S = min((LX - 4 * MARG) / (3 * s.M + s.C), (LY - 2 * MARG) / s.D); w = (3 * s.M + s.C) * s.S + 2 * MARG; a = (LX - w) / 2 + s.M * s.S; t = (LY - s.D * s.S) / 2; s.o = np.array([[a, t], [LX - a, LY - t]])
    def ponto(s, l, X, J): g = 1 - 2 * np.asarray(l); return np.stack([s.o[l, 0] + g * np.asarray(X) * s.S, s.o[l, 1] + g * np.asarray(J) * s.S], -1)
    def uv(s, l, X, J): return s.ponto(l, X, J) / [LX, LY]
    def quadro(s):
        """For every point of the picture: of which sheet it is, and where on the pattern (kept inside the cloth)."""
        y, x = np.mgrid[0:LY, 0:LX] + .5; o = []
        for l in (0, 1):
            g = 1 - 2 * l; X, J = (x - s.o[l, 0]) * g / s.S, (y - s.o[l, 1]) * g / s.S; m = np.where(J < s.jm, s.M, np.where(J < s.jc, s.C + s.a * np.clip((s.jc - J) / (s.jc - s.jm), 0, 1), s.C)); fora = np.hypot(np.maximum(np.abs(X) - m, 0), np.maximum(np.maximum(-J, J - s.D), 0)); o.append((fora, np.clip(X, -m, m), np.clip(J, 0, s.D)))
        k = o[1][0] < o[0][0]; return k.astype(int), np.where(k, o[1][1], o[0][1]), np.where(k, o[1][2], o[0][2]), np.minimum(o[0][0], o[1][0])

def estende(v, ok, n=10):
    """The net carried on past its own edge, so that a reading at the edge finds something beyond."""
    v = v.copy(); ok = ok.copy(); v[~ok] = 0; k = ok.astype(float)
    for _ in range(n):
        a = np.stack([ndi.uniform_filter(v[..., c] * k, 3) for c in range(v.shape[-1])], -1); b = ndi.uniform_filter(k, 3); m = (k < .5) & (b > 1e-6); v[m] = a[m] / b[m][:, None]; k[m] = 1
    return v

def tesoura(x, M, P):
    """The scissors, once it is on: a straight slit hangs with its edge turned in behind the first fold, or out over it; cut along the crest of that fold, before and behind, and the edge is the uppermost line all round. (corte: for each sheet how deep at the middle, how far to each side, how soon it dies. The rows below come up to fill the place, less and less, down to the knee: the drawing on the cloth needs to know nothing.)"""
    x = x.copy(); y = x.copy(); ax = np.abs(M['X'][0]); J = M['J'][:, 0]
    for l, (c, b, e) in enumerate(P.get('corte', ())):
        for i in np.where(ax < b)[0]:
            r = (J + c * (1 - (ax[i] / b) ** 2) ** e * np.clip(1 - J / .9, 0, 1)) / M['sp']; k = np.minimum(r.astype(int), len(J) - 2); t = (r - k)[:, None]; y[l, :, i] = x[l, k, i] * (1 - t) + x[l, k + 1, i] * t
    return y
class Veste:
    def __init__(s, quem, x, sp0, n, **k):
        s.q = quem; s.p = Pano(quem, **k); s.P = s.p.P; s.M = s.p.M = s.p.corte(sp0, n); s.sp0, s.n = sp0, n; s.x = tesoura(x.astype(np.float64), s.M, s.P); s.t0 = time.time(); M = s.M; s.F = Folha(M); s.p.braco(1, 1); s.p.braco(1, 1); s.p.poe_bracos(s.p.B, s.p.B)
        v, f, s.dono = junta(s.x, M); s.vj, s.fj = v, f; nn = normais_de(v, f); s.N = nn[s.dono].reshape(s.x.shape); s.N[:, ~M['ok']] = 0
        ok = np.stack([M['ok']] * 2); s.xe = np.stack([estende(s.x[l], M['ok']) for l in (0, 1)]); s.Ne = np.stack([estende(s.N[l], M['ok']) for l in (0, 1)])
    def fala(s, *a): print(f'  {s.q}:', *a, f'[{time.time() - s.t0:.0f} s]', flush=True)
    def le(s, A, l, X, J, ordem=1):
        """A thing of the net read anywhere on the pattern."""
        sp = s.M['sp']; j, i = np.asarray(J, float) / sp, np.asarray(X, float) / sp + s.M['m']; return np.stack([ndi.map_coordinates(A[l, ..., c], [j, i], order=ordem, mode='nearest') for c in range(A.shape[-1])], -1)
    # ---- the light net
    def malha(s, alvo, peso, afasta=0):
        """The net with few triangles: first every second thread, then the points whose loss is least seen go one by one; a point of a seam or of an edge walks along it only."""
        k = max(1, s.n // 2); M = s.p.corte(s.sp0, s.n // k); x = s.x[:, ::k, ::k]; v, f, dono = junta(x, M); fl = np.concatenate([np.zeros(len(faces(M, 0)), np.uint8), np.ones(len(faces(M, 1)), np.uint8)]); n = x.shape[1] * x.shape[2]; XX = np.concatenate([M['X'].ravel()] * 2); JJ = np.concatenate([M['J'].ravel()] * 2); folha = np.repeat([0, 1], n); _, prim = np.unique(dono, return_index=True); uv = np.ascontiguousarray(np.stack([XX, JJ], 1)[prim], F32); w = np.ascontiguousarray(peso(v, uv[:, 0], uv[:, 1], folha[prim]), F32); V = np.ascontiguousarray(v, F32); f = np.ascontiguousarray(f, np.int32); fl = np.ascontiguousarray(fl)
        m = L.enxuga(_p(V), _p(uv), _l(len(V)), _p(f), _p(fl), _l(len(f)), _p(w), _l(alvo), _f(s.P.get('borda', 1.)), _f(s.P.get('barato', .1))); f, fl = f[:m].astype(int), fl[:m]
        # (a point of a seam is two on the picture, one a sheet)
        ch = f + fl[:, None].astype(int) * len(V); u, inv = np.unique(ch, return_inverse=True); vi = u % len(V); l = u // len(V); return dict(v=v[vi].copy(), junto=vi, l=l, X=uv[vi, 0].astype(float), J=uv[vi, 1].astype(float), f=inv.reshape(-1, 3))
    def afasta(s, A, minimo, voltas=14):
        """Between two points of a light net the cloth is a straight line, and a shoulder is round: what cuts into the body is moved out of it, sewn points together. (No further out than the true cloth is there: pressed between an arm and a hip it lies on itself in three layers, and the inner one, pushed, came out through the others.)"""
        g = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3, 1 / 3, 1 / 3], [.67, .165, .165], [.165, .67, .165], [.165, .165, .67]]); n = A['junto'].max() + 1; f = A['f']; l = np.repeat(A['l'][f[:, 0]], len(g)); X, J = ((g @ A[k][f].T).T.ravel() for k in ('X', 'J')); q = np.zeros((len(X), 3))
        for k in (0, 1): m = l == k; q[m] = s.le(s.xe, k, X[m], J[m])
        minimo = np.minimum(minimo, s.p.dist(q)[0])
        for _ in range(voltas):
            P = np.einsum('gk,tkc->tgc', g, A['v'][A['f']]); d, gr = s.p.dist(P.reshape(-1, 3)); fal = np.maximum(minimo - d, 0); 
            if fal.max() < 1e-4: break
            mv = (fal[:, None] * gr).reshape(P.shape); som = np.zeros((n, 3)); pes = np.zeros(n)
            for k in range(3): w = g[None, :, k] * (np.linalg.norm(mv, axis=-1) > 0); np.add.at(som, A['junto'][A['f'][:, k]], (mv * g[None, :, k, None]).sum(1)); np.add.at(pes, A['junto'][A['f'][:, k]], w.sum(1))
            A['v'] = A['v'] + (som / np.maximum(pes, 1e-6)[:, None])[A['junto']] * 1.35
        return fal.max()
    # ---- the edges
    def arredonda(s, A, passos):
        """An edge is what is looked at beside a face and round an arm, and those are round: between two of its points the true line is put back, a finger's breadth at a time, and the triangle behind it opens like a fan."""
        for nome, l, quem, _, _ in s.voltas():
            if nome not in passos: continue
            X, J, v, f = A['X'], A['J'], A['v'], A['f']; na = (A['l'] == l) & quem(X, J); meu = na[f].sum(1) == 2; T, novos, b = [f[~meu]], [], len(v)
            for t in f[meu]:
                k = [i for i in range(3) if na[t[i]] and na[t[(i + 1) % 3]]][0]; a, c, o = (t[(k + i) % 3] for i in range(3)); em = lambda m: (X[a] + (X[c] - X[a]) * m, J[a] + (J[c] - J[a]) * m); m = np.linspace(0, 1, 33); r = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.le(s.xe, l, *em(m)), axis=0), axis=1))]; n = int(np.ceil(r[-1] / passos[nome]))
                if n < 2: T.append(t[None]); continue
                m = np.interp(np.arange(1, n) / n * r[-1], r, m); x, y = em(m); fora = v[[a, c]] - s.le(s.xe, l, X[[a, c]], J[[a, c]]); novos.append((x, y, s.le(s.xe, l, x, y) + (1 - m)[:, None] * fora[0] + m[:, None] * fora[1])); i = np.r_[a, b + np.arange(n - 1), c]; b += n - 1; T.append(np.stack([i[:-1], i[1:], np.full(n, o)], 1))
            if novos: x, y, q = (np.concatenate([a[i] for a in novos]) for i in range(3)); A.update(X=np.r_[X, x], J=np.r_[J, y], l=np.r_[A['l'], np.full(len(x), l)], v=np.concatenate([v, q]), junto=np.r_[A['junto'], A['junto'].max() + 1 + np.arange(len(x))], f=np.concatenate(T))
        return A
    def voltas(s):
        """The arcs of the edges: the neck, the two sleeves, the hem, each once a sheet; of each its way out on the pattern."""
        g, M, jm, D, C = s.F.g, s.F.M, s.F.jm, s.F.D, s.F.C; e = 1e-5; r = []
        for l in (0, 1): r += [('gola', l, lambda X, J: (J < e) & (np.abs(X) < g + e), lambda X, J: X, (0, -1)), ('manga', l, lambda X, J: (X < -M + e) & (J < jm + e), lambda X, J: J, (-1, 0)), ('manga', l, lambda X, J: (X > M - e) & (J < jm + e), lambda X, J: J, (1, 0)), ('barra', l, lambda X, J: J > D - e, lambda X, J: X, (0, 1))]
        return r
    def leve(s, A, l, X, J):
        """Where a place of the pattern lies on the light net: what is under the cloth must be under the cloth that is drawn, not under the true one."""
        f = A['f'][A['l'][A['f'][:, 0]] == l]; P = np.stack([A['X'], A['J']], 1)[f]; f, P = (a[P[..., 1].min(1) < J.max() + .01] if J.max() < .1 else a for a in (f, P)); u, w, q = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], np.stack([X, J], 1)[:, None] - P[None, :, 0]; det = u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)
        b = (q[..., 0] * w[:, 1] - q[..., 1] * w[:, 0]) / det; c = (u[:, 0] * q[..., 1] - u[:, 1] * q[..., 0]) / det; g = np.stack([1 - b - c, b, c], -1); k = g.min(-1).argmax(1); g = np.clip(g[np.arange(len(k)), k], 0, 1); return ((g / g.sum(1, keepdims=True))[..., None] * A['v'][f[k]]).sum(1)
    def beira(s, A, ni):
        """The rolled edge: from the cloth's last thread round a finger-thin roll and back inside, where the turned hem follows the cloth it is sewn to."""
        o = []; fundo = {'gola': .009, 'manga': .010, 'barra': .013}
        for nome, l, quem, ordem, (dx, dj) in s.voltas():
            i = np.where((A['l'] == l) & quem(A['X'], A['J']))[0]; i = i[np.argsort(ordem(A['X'][i], A['J'][i]))]; X, J = A['X'][i], A['J'][i]; p = A['v'][i]; n = nrm(s.le(s.Ne, l, X, J)); r = s.P.get('beira', .0017) * (.25 + .75 * sst(0, .014, s.F.g - np.abs(X)) if nome == 'gola' else 1 + 0 * X); R = r[:, None]; q = lambda d: s.leve(A, l, X - dx * d, J - dj * d); nq = lambda d: nrm(s.le(s.Ne, l, X - dx * d, J - dj * d)); e = p - q(.004); e = nrm(e - (e * n).sum(1, keepdims=True) * n); c = p - n * R; h = fundo[nome]; a = np.pi * r; longe = nome == 'barra'   # (the ends of the slit are sewn to a point; the hem, by the feet, has fewer sides)
            if ni == 0: per = [(p, n, 0, 1)] + [(c + R * (np.cos(t) * n + np.sin(t) * e), np.cos(t) * n + np.sin(t) * e, t * r, 1) for t in np.radians((55, 125) if longe else (42, 90, 138))] + [(p - 2 * R * n, -n, a, 1)] + [(q(h * k) - nq(h * k) * (2 * R + .0002), -nq(h * k), a + h * k, 1) for k in (1,)] + [(q(h + .0012) - nq(h) * .0003, -nq(h), a + h + 2 * r, 1)]
            elif ni == 1: per = [(p, n, 0, 1), (c + R * 1.1 * e, e, a / 2, 1), (q(h) - nq(h) * (2 * R + .0004), -nq(h), a + h, 1)]
            else: return []
            m = len(i); k = len(per); P = np.concatenate([a_[0] for a_ in per]); Nn = np.concatenate([a_[1] for a_ in per]); Xp = np.concatenate([X + dx * a_[2] for a_ in per]); Jp = np.concatenate([J + dj * a_[2] for a_ in per]); g, w = np.meshgrid(np.arange(k - 1), np.arange(m - 1), indexing='ij'); b = (g * m + w).ravel(); T = np.concatenate([np.stack([b, b + 1, b + m + 1], 1), np.stack([b, b + m + 1, b + m], 1)]); cr = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T = T if (cr * Nn[T].sum(1)).sum() > 0 else T[:, ::-1]; o.append(dict(v=P, n=Nn, X=Xp, J=Jp, l=np.full(m * k, l), f=T, b=np.full(m * k, 1)))
        return o
    # ---- the cord
    def anel(s, n, dr=0.):
        """The line of the cord round the body: where the solver held it."""
        P = s.P; rc, R = P.get('rc', .012), P['corda']; a = np.arange(n) / n * 2 * np.pi; c = np.array([-.008, 0.]); r = np.linspace(.06, .30, 481); x, z = c[0] + np.sin(a)[:, None] * r, c[1] + np.cos(a)[:, None] * r; y = P['cinto'] - .06 * z - .15 * x ** 2; d, _ = s.p.dist(np.stack([x, y, z], -1).reshape(-1, 3), True); d = d.reshape(n, -1); k = np.argmax(d > rc + R * .8 + dr, 1); return np.stack([x[np.arange(n), k], y[np.arange(n), k], z[np.arange(n), k]], 1)
    def corda(s, ni):
        P = s.P; R = P['corda']; an = s.anel(360); an = np.stack([ndi.gaussian_filter1d(an[:, c], 4, mode='wrap') for c in range(3)], 1); tn = P.get('no', -.30); k0 = int(tn / (2 * np.pi) * 360) % 360; C0 = an[k0]; fr = nrm((C0 - [-.008, C0[1], 0])); lad = nrm(np.cross([0, 1, 0], fr)); up = np.array([0, 1, 0.]); o = []
        w = s.M['ok'] & (s.M['J'] < P['desce']); pts = np.concatenate([s.x[l][w][::3] for l in (0, 1)]); pts = pts[(pts[:, 1] < C0[1] + .02) & (pts[:, 1] > C0[1] - .40) & (np.abs((pts - C0) @ lad) < .09) & ((pts - C0) @ fr > -.08)]
        def tubo(c, raios, lados, fechado):
            n = len(c); t = nrm(np.roll(c, -1, 0) - np.roll(c, 1, 0)) if fechado else nrm(np.gradient(c, axis=0)); e = np.zeros_like(c); u = np.array([0, 1, 0.]) if abs(t[0][1]) < .9 else np.array([0, 0, 1.])
            for k in range(n): u = u - (u @ t[k]) * t[k]; u /= np.linalg.norm(u); e[k] = u
            b_ = np.cross(t, e); comp = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); m = n + (1 if fechado else 0); if_ = np.arange(m) % n; comp = np.append(comp, comp[-1] + np.linalg.norm(c[0] - c[-1])) if fechado else comp; f = np.arange(lados + 1) / lados * 2 * np.pi; rad = np.asarray(raios) * np.ones(n); dirs = np.cos(f)[None, :, None] * e[if_][:, None] + np.sin(f)[None, :, None] * b_[if_][:, None]; p_ = c[if_][:, None] + dirs * rad[if_][:, None, None]; X_, J_ = np.broadcast_arrays(comp[:, None], f[None] / (2 * np.pi)); L_ = lados + 1; i, j = np.meshgrid(np.arange(m - 1), np.arange(lados), indexing='ij'); q = (i * L_ + j).ravel(); T = np.concatenate([np.stack([q, q + L_, q + 1], 1), np.stack([q + 1, q + L_, q + L_ + 1], 1)])
            P_ = p_.reshape(-1, 3); D_ = dirs.reshape(-1, 3); cr = np.cross(P_[T[:, 1]] - P_[T[:, 0]], P_[T[:, 2]] - P_[T[:, 0]]); T = T if (cr * D_[T[:, 0]]).sum() > 0 else T[:, ::-1]; o.append(dict(v=P_, n=D_, X=X_.ravel().copy(), J=J_.ravel().copy(), l=np.zeros(len(P_), int), f=T, b=np.full(len(P_), 2)))
        def ponta(lado, comp, n, abre):
            c = [C0 + fr * R * 1.2 + lad * lado * R * .9 - up * R * .8]; v = lad * lado * abre - up; arv = cKDTree(np.stack([pts @ lad, pts[:, 1]], 1))
            for k in range(n - 1):
                q = c[-1] + nrm(v) * comp / (n - 1); i = arv.query_ball_point([q @ lad, q[1]], .009); fora = max([(pts[j] @ fr) for j in i], default=q @ fr - .01) + R * 1.0; q = q + fr * np.clip(fora - q @ fr, -.012, .03); c.append(q); v = nrm(v) * .55 - up * .75
            c = np.array(c); return np.concatenate([c[:1], np.stack([ndi.gaussian_filter1d(c[:, k], .8, mode='nearest') for k in range(3)], 1)[1:]])
        nr, ld = ((72, 6), (44, 4), (18, 3))[ni]; tubo(an[(np.arange(nr) * 360 // nr)], R, ld, True)
        if ni < 2:
            g = np.linspace(0, 2 * np.pi, 13 if ni == 0 else 7)[:-1]; tubo(C0 + fr[None] * (R * 1.0 + R * .8 * np.sin(g))[:, None] + lad[None] * (R * 1.25 * np.cos(g))[:, None] + up[None] * (R * 1.35 * np.sin(g))[:, None], R * .92, 6 if ni == 0 else 4, True); compr = P.get('pontas', (.235, .190))
            for lado, comp, ab in ((-1, compr[0], .32), (1, compr[1], .42)): n = 17 if ni == 0 else 7; c = ponta(lado, comp, n, ab); r_ = np.full(n, R * .86); r_[-2:] = R * 1.45, R * .55; r_[-3] = R * 1.0; tubo(c, r_, 6 if ni == 0 else 3, False)
        return o
    # ---- how each point moves
    def pesos(s, v, X, J, b):
        """What each point goes with: the right arm, the left arm, and how freely it hangs (the rest is the trunk's)."""
        P = s.P; ax = np.abs(X); br = sst(P['corpo'] * .42, P['corpo'] * .98, ax) * (J < P['manga'] + P['cava']) * (b != 2); r = nrm(np.stack([0 * X, 0 * X], -1) + 1) if False else None; pende = sst(P['cinto'] - .02, .10, v[:, 1]) * (b != 2); return np.stack([br * (X < 0), br * (X > 0), pende], 1)
    # ---- all of a level
    def nivel(s, ni, alvo):
        P = s.P; cn = np.array([0, 1.33, .05])
        def peso(v, X, J, l): perto = np.exp(-((v - cn) ** 2 / np.array([.30, .21, .24]) ** 2).sum(1)); cinto = np.exp(-((v[:, 1] - P['cinto']) / .07) ** 2) * (np.abs(X) < P['corpo']); return (1 + 2.2 * perto + .8 * cinto) * (1 - .35 * sst(.55, .25, v[:, 1])) * np.where(l == 1, .8, 1) * np.where((ni == 0) & (J < .003) & (np.abs(X) < P['fenda']), 6., 1)   # (the edge of the neck is what is looked at beside a face: it may not go round in six straight pieces)
        A = s.malha(alvo, peso); pior = s.afasta(A, (.0040, .0050, .0060)[ni]); A = s.arredonda(A, (dict(gola=.009, manga=.012), dict(gola=.018, manga=.024), {})[ni]); A['n'] = np.zeros((len(A['v']), 3))
        for l in (0, 1): m = A['l'] == l; A['n'][m] = nrm(s.le(s.Ne, l, A['X'][m], A['J'][m]))
        A['b'] = np.zeros(len(A['v']), int); A['u'] = np.zeros((len(A['v']), 2)); be, co = s.beira(A, ni), s.corda(ni); partes = [A] + be + co; base = 0; r = {k: [] for k in ('v', 'n', 'uv', 'b', 'w', 'f', 'l', 'X', 'J')}
        for q in partes:
            uv = np.zeros((len(q['v']), 2)); 
            for l in (0, 1): m = q['l'] == l; uv[m] = s.F.uv(l, q['X'][m], q['J'][m])
            if q['b'][0] == 2: uv = np.stack([q['X'], q['J']], 1)
            r['v'].append(q['v']); r['n'].append(q['n']); r['uv'].append(uv); r['b'].append(q['b']); r['l'].append(q['l']); r['X'].append(q['X']); r['J'].append(q['J']); r['w'].append(s.pesos(q['v'], q['X'], q['J'], q['b'][0])); r['f'].append(q['f'] + base); base += len(q['v'])
        r = {k: np.concatenate(a) for k, a in r.items()}; s.fala(f'nível {ni}: {len(r["f"])} triângulos ({len(A["f"])} do pano, {sum(len(q["f"]) for q in be)} da beira, {sum(len(q["f"]) for q in co)} da corda), {base} pontos; dentro do corpo no pior {pior * 1000:.1f} mm'); return r
    # ---- the pictures: how the true cloth is turned, how much sky it sees, the dyer and the years
    def ceu(s):
        """The sky each thread's point sees, past the cloth's own folds, the cord, the arms, the head and the trunk."""
        k = max(1, s.n // 2); M = s.p.corte(s.sp0, s.n // k); v, f, _ = junta(s.x[:, ::k, ::k], M); pt = [(v, f)] + [(a[0], a[1]) for a in figura_de(s.q, True)] + [(q['v'], q['f']) for q in s.corda(0)]; b = 0; V, Fc = [], []
        for v, f in pt: V.append(v); Fc.append(f + b); b += len(v)
        V = np.ascontiguousarray(np.concatenate(V), F32); Fc = np.ascontiguousarray(np.concatenate(Fc), np.int32); ok = np.stack([s.M['ok']] * 2); P = np.ascontiguousarray(s.x[ok], F32); Nn = np.ascontiguousarray(s.N[ok], F32); nd = 150; k = np.arange(nd) + .5; y = 1 - 1.72 * k / nd; a = np.sqrt(1 - y * y); D = np.ascontiguousarray(np.stack([np.cos(k * 2.399963) * a, y, np.sin(k * 2.399963) * a], 1), F32); O = np.zeros(len(P), F32)
        L.ceu(_p(V), _l(len(V)), _p(Fc), _l(len(Fc)), _p(P), _p(Nn), _l(len(P)), _p(D), _p((.62 + .38 * D[:, 1]).astype(F32)), _l(nd), _l(1500), _p(np.array([0, .87, 0], F32)), _f(.96), _f(.0026), _p(O)); r = np.zeros(s.x.shape[:3]); r[ok] = O; return r
    def quadros(s):
        P, M, F = s.P, s.M, s.F; sp = M['sp']; ok = M['ok']; r = np.random.default_rng(P['semente'] + 5); l, X, J, fora = F.quadro(); O = s.ceu(); s.fala('o céu')
        # (+ on a crest, - in the bottom of a fold, about a unit a sharp one)
        liso3 = lambda a, k: np.stack([ndi.gaussian_filter(a[..., c], k / sp, mode='nearest') for c in range(3)], -1); cr = np.stack([((s.xe[q] - liso3(s.xe[q], .011)) * s.Ne[q]).sum(-1) / .0016 for q in (0, 1)]); cr = np.where(np.stack([ok] * 2), cr, 0)
        j, i = J / sp, X / sp + M['m']
        def quadro(A, ordem=1): B = np.stack([estende(A[q][..., None], ok)[..., 0] for q in (0, 1)]); return np.where(l == 1, ndi.map_coordinates(B[1], [j, i], order=ordem, mode='nearest'), ndi.map_coordinates(B[0], [j, i], order=ordem, mode='nearest'))
        N = nrm(np.stack([quadro(s.N[..., c]) for c in range(3)], -1)); ceu = np.clip(quadro(O), 0, 1); crista = np.clip(quadro(cr), -1.2, 1.2); y = quadro(s.x[..., 1])
        # (the way the threads run there: the weft, across; the warp, down)
        tx, tj = [nrm(np.stack([quadro(np.stack([np.gradient(s.xe[q][..., c], axis=e) for q in (0, 1)])) for c in range(3)], -1)) for e in (1, 0)]
        # (what a hem sewn by hand does to the cloth beside it: it draws in, a finger to a pucker; and no wool that has been worn is flat)
        g = F.g; fio = lambda k: int(round(k * F.S)); beira = lambda d, c: np.exp(-(d / .0085) ** 2) * (d < .06); on = lambda L_, m: (lambda a: a / a.std())(ndi.gaussian_filter1d(r.normal(size=m), L_, mode='wrap')); K = 4096; prega = np.cumsum(.5 + .22 * on(40, K)) / K * 2 * np.pi * 34 * 2; der = lambda t: np.cos(np.interp((t / .8) % 1 * K, np.arange(K), prega)); dg = np.where(np.abs(X) < g, J, 9); dm = np.where(J < F.jm, F.M - np.abs(X), 9); db = F.D - J; forca = .5 + .5 * np.clip(on(60, K), -1, 1); q_ = lambda t: np.interp((t / .8) % 1 * K, np.arange(K), forca)
        inc_x = .17 * (der(X + 3.1) * q_(X) * beira(dg - .008, 0) * (0 if s.q == 'filha' else 1) + der(X + 9.7) * q_(X + 1) * beira(db - .013, 0)); inc_j = .15 * der(J + 5.3 + np.sign(X)) * beira(dm - .010, 0); h = sum(a * liso(r, L_ * F.S, X.shape) * L_ for a, L_ in ((.050, .0045), (.055, .011), (.045, .026))) * F.S; gy, gx = np.gradient(h); gx, gy = gx * (1 - 2 * l), gy * (1 - 2 * l); calmo = P.get('amassado', .62) * (1 - .5 * np.clip(np.abs(crista), 0, 1)); N = nrm(N - tx * (inc_x + gx * calmo)[..., None] - tj * (inc_j + gy * calmo)[..., None])
        # ---- the bath (long clouds), the wool of many fleeces (short streaks, a finger long, along both threads: what the eye still calls wool at three metres), what the sun and the wash took, what the street gave
        banho = liso(r, .050 * F.S, X.shape) * .36 + liso(r, .017 * F.S, X.shape) * .18 + liso(r, .006 * F.S, X.shape) * .15; tr = lambda ax, L_, w: (lambda a: a / a.std())(ndi.gaussian_filter1d(ndi.gaussian_filter1d(r.normal(size=X.shape), L_ * F.S, axis=1 - ax, mode='wrap'), w * F.S, axis=ax, mode='wrap')); barras = .52 * tr(0, .012, .0011) + .46 * tr(1, .012, .0011) + .24 * tr(0, .050, .0014) + .10 * tr(1, .050, .0014) + .34 * liso(r, .0011 * F.S, X.shape); rua = sst(P.get('sujo', .34), .06, y) * (.55 + .45 * np.clip(liso(r, .03 * F.S, X.shape), -1, 1)); tom = .5 + .11 * banho + P.get('mescla', .052) * barras - .10 * rua
        cima = np.clip(N[..., 1], 0, 1); sol = sst(.15, .95, cima) * sst(1.22, 1.50, y); pal = np.clip((np.clip(crista, 0, 1) * .55 + sol * .50) * (1 + .25 * liso(r, .010 * F.S, X.shape)), 0, 1)
        rel = N * .5 + .5; tm = np.stack([ceu, pal, np.clip(tom, 0, 1)], -1); s.fala('os quadros'); return rel, tm
    def pacote(s, pasta, alvos=(9150, 3640, 1480)):
        rel, tm = s.quadros(); F = s.F; P = s.P; d = dict(S=F.S, lados=[LX, LY], o=F.o.ravel().tolist(), larg=2 * F.M, corpo=F.C, desce=F.D, fenda=F.g, manga=F.jm, cinto=P['cinto'], relevo=figura(rel, 95), tom=figura(tm, 93), niveis=[]); s.saida = []
        for ni, alvo in enumerate(alvos):
            A = s.nivel(ni, alvo); demais = len(A['f']) - (14000, 5000, 1600)[ni]; A = s.nivel(ni, alvo - demais - 60) if demais > 0 else A; s.saida.append(A)   # (the edges of a tunic cost what they cost: the cloth pays)
            lo, hi = A['v'].min(0), A['v'].max(0); b = np.where(A['b'] == 2, 4, A['b'] * 2 + A['l']); d['niveis'].append(dict(nv=len(A['v']), caixa=[float(k) for k in (*lo, *hi)], v=b64(np.round((A['v'] - lo) / (hi - lo) * 65535).astype('<u2')), n=b64(np.round(A['n'] * 32767).astype('<i2')), uv=b64(A['uv'].astype('<f4')), b=b64(b.astype(np.uint8)), w=b64(np.round(np.clip(A['w'], 0, 1) * 255).astype(np.uint8)), i=b64(A['f'].astype('<u4'))))
        k, w = tramas(s.q); d['trama'] = k; d.update(w); arq = os.path.join(pasta, f'pano-{s.q}.js'); t = f'window.__GP.pacote("pano:{s.q}", {json.dumps(d)});\n'; open(arq + '.novo', 'w').write(t); os.replace(arq + '.novo', arq); s.fala(f'{arq} {len(t) / 1048576:.1f} MiB'); s.medidas(pasta); return d
    def medidas(s, pasta):
        """For the other hands: where the cloth ends, where the cord runs (metres, the person's own frame), and its near net in clay — for who asks what it hides, or shades."""
        M = s.M; r = lambda a: np.round(a, 4).tolist(); W = np.arange(M['W']); g, c = [np.where(np.abs(M['X'][0]) <= M[k] * M['sp'] + 1e-6)[0] for k in ('fe', 'cb')]; j = np.arange(M['jm'] + 1); volta = lambda i: np.concatenate([s.x[0, j, i], s.x[1, j[::-1], i]])[::3]
        d = dict(gola_frente=r(s.x[0, 0, g]), gola_nuca=r(s.x[1, 0, g]), manga_direita=r(volta(0)), manga_esquerda=r(volta(M['W'] - 1)), barra_frente=r(s.x[0, M['jb'][c], c][::4]), barra_costas=r(s.x[1, M['jb'][c], c][::4]), corda=r(s.anel(36)), corda_grossa=s.P['corda']); json.dump(d, open(os.path.join(pasta, f'medidas-{s.q}.json'), 'w')); A = s.saida[0]; np.savez_compressed(os.path.join(pasta, f'barro-pano-{s.q}.npz'), v=A['v'].astype(F32), f=A['f'].astype(np.int32))

def conta(quem, x, sp, n, **k):
    """What is still wrong, in numbers: threads that go through the cloth, threads pulled, cloth inside the body, seams, how high the edges stand."""
    p = Pano(quem, **k); M = p.monta(sp, n); x = np.ascontiguousarray(x, F32); L.entra(_p(x), None); cr = L.desata(_l(1), _f(0.), _f(1.)); p.braco(1, 1); p.braco(1, 1); p.poe_bracos(p.B, p.B); ok = M['ok']; v = np.stack([x[l][ok] for l in (0, 1)]).reshape(-1, 3); d, _ = p.dist(v); f = x.reshape(-1, 3); par = M['par']
    e = [np.linalg.norm(np.diff(x[l], axis=a), axis=-1)[(ok[1:] & ok[:-1]) if a == 0 else (ok[:, 1:] & ok[:, :-1])] / M['sp'] - 1 for l in (0, 1) for a in (0, 1)]; e = np.concatenate(e); m = np.abs(M['X'][0]) < M['fe'] * M['sp']; b = M['jb']; i = np.arange(M['W']); s_ = np.abs(M['X'][0]) <= M['cb'] * M['sp'] + 1e-6
    manga = []
    for l, k in ((0, 0), (1, M['W'] - 1)): S0, E = [np.array(q) for q in p.C['braco'][l][:2]]; u = nrm(E - S0); j = np.arange(M['jm'] + 1); t = np.concatenate([(x[q, j, k] - S0) @ u for q in (0, 1)]); manga.append([int(1000 * q) for q in (t.min(), t.max(), np.linalg.norm(E - S0))])   # (how far down the upper arm each sleeve ends, at its highest and at its lowest; how long that arm is)
    r = dict(cruzados=int(cr), estica=float(np.abs(e).mean()), pior=float(e.max()), dentro_mm=float(max(0, -d.min()) * 1000), costura_mm=float(np.linalg.norm(f[par[:, 0]] - f[par[:, 1]], axis=1).max() * 1000), mangas_mm=manga, gola_frente=float(x[0, 0, m, 1].min()), gola_nuca=float(x[1, 0, m, 1].min()), barra=[round(float(q), 3) for l in (0, 1) for q in (x[l, b[s_], i[s_], 1].min(), x[l, b[s_], i[s_], 1].max())]); print('  ', quem, r, flush=True); return r

if __name__ == '__main__':
    a = sys.argv[1:]; op = {}
    for k in ('--pele', '--bracos'):
        if k in a: i = a.index(k); ONDE[k[2:]] = a[i + 1]; del a[i:i + 2]
    k = dict(q.split('=') for q in a if '=' in q); a = [q for q in a if '=' not in q]; ONDE['pasta'] = pasta = a[0]; so = k.pop('so', ''); mais = int(k.pop('mais', 0)); sp = float(k.pop('sp', .0115)); k = {q: float(v) for q, v in k.items()}; os.makedirs(pasta, exist_ok=True)
    for q in a[1:] or ['pai', 'filha']:
        t = time.time(); arq = os.path.join(pasta, f'caimento-{q}.npz')
        if so == 'cai' or (so in ('', 'veste') and not os.path.exists(arq)): p = Cai(q, **k); x = p.inteira(sp, mais); np.savez(arq + '.novo.npz', x=x, sp=p.sp0, n=p.M['n'], est=p.est); os.replace(arq + '.novo.npz', arq)
        if so == 'cai': continue
        if velho(arq, *fontes(q)): print(f'{q}: a cabeça ou os braços foram refeitos depois de o pano cair. Se mudou o pescoço, o ombro ou um braço, apague {arq}, e ele cai outra vez', flush=True)
        z = np.load(arq)
        if so in ('', 'veste'): Veste(q, z['x'], float(z['sp']), int(z['n']), **k).pacote(pasta)
        if so in ('', 'ver'): p = Pano(q, **k); p.M = p.corte(float(z['sp']), int(z['n'])); ver(p, z['x'], os.path.join(pasta, f'barro-{q}.jpg'), vistas=((0, 0), (45, 5), (-45, 5), (90, 0), (180, 0)), px=420, forma=1.24); ver(p, z['x'], os.path.join(pasta, f'barro-{q}-perto.jpg'), vistas=((0, 0), (50, 5), (-50, 5), (180, 0)), px=500, forma=1.35, alto=.95, centro=(0, 1.22, 0))
        if so in ('', 'conta'): conta(q, z['x'], float(z['sp']), int(z['n']), **k)
        print(f'{q}: {time.time() - t:.0f} s', flush=True)
