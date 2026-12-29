# bens: the money of a house of power — the coin in the form each people struck it, or cut it, wound it, counted it (the interiors 3,
# wave A, the front A3: D-1107); the other goods, the bags, the cloth, the writings, are in bens_casa.py. They are the twins of the workshop's
# things (arte/blender/deco_poder.py): the same thing, the same place, the same box — the game lays the workshop's, and where the
# noble material is drawn it shows the twin (js/dentro3d.js, D.gemeo). The metals and the cloths are neutral: the world says the
# colour of a people's coin, of its cloth, and the game lays it over the picture. No writing is anybody's: strokes and blocks.
#   python povos/bens.py moeda_disco ver      sculpts, bakes and paints a set, and a sheet of each model     (the drafts: NOBRE_RASCUNHO)
#   python povos/bens.py pacote              writes js/nobre-bens-<form>.js, a group for each money: a people asks only for its own
import math, os, re, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
from scipy import ndimage as nd
import forma as f, motivos as mo, tinta as t
from banca import Banca, Des, T, FINO, TAM, assa, disco, faces_altas
from forma import TAU, Malha, junta, mat, passo, rot_x, rot_y, rot_z
from atelie import Atelie

A = Atelie('bens', Q0=dict(a=56, n=58, o=70)); feito = A.feito; q90 = math.pi / 2; S2 = (1, -1)
M3 = {'p': (0.13, 0.11, 0.035), 'm': (0.21, 0.18, 0.07), 'g': (0.29, 0.24, 0.115)}   # (the heaps' boxes: deco_poder.py's own)
RNG = np.random.default_rng


# ------------------------------ a heap ------------------------------
def deita(n):
    """The turn that takes the up to n."""
    n = f.nrm(n); v = np.cross([0, 1, 0], n); s, c = np.linalg.norm(v), n[1]
    if s < 1e-9: return np.eye(3)
    v = v / s; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + s * K + (1 - c) * K @ K


def acima(m):
    """Its faces turned to look up, if they look down."""
    if m.copia().normais()[:, 1].mean() < 0: m.F = m.F[:, ::-1]
    return m


def poe(b, n, alta, leve, longe=None, **k):
    """A piece on the bench; longe: its far leaf, some of the light one's own points (the packing gives them the same place in the picture)."""
    k.setdefault('id', 1); b.poe(n, alta, leve, **k)
    if longe is not None: b[n].de_longe(longe)
    return n


class Coisa:
    """One of the things a heap is made of: its high shapes (each lying on its foot, y up from 0), the names of their light ones, and its
    foot: the places it covers, a millimetre apart, and how high it stands on each."""
    def __init__(s, altas, nomes, pe): s.altas, s.nomes, s.pe = altas, nomes, pe; s.teto = float(np.max(pe[2])) * 1.2 + .0022; s.oca = s.pe[0].size and np.hypot(pe[0], pe[1]).min() > .004
def pe_disco(R, alto, oco=0.0, c=.001): U, V = np.meshgrid(np.arange(-R, R + c / 2, c), np.arange(-R, R + c / 2, c), indexing='ij'); r = np.hypot(U, V); q = (r <= R) & (r >= oco); return U[q], V[q], np.broadcast_to(alto(U[q], V[q]) if callable(alto) else alto, U[q].shape)
def pe_ret(a, b, alto, c=.001): U, V = np.meshgrid(np.arange(-a, a + c / 2, c), np.arange(-b, b + c / 2, c), indexing='ij'); return U.ravel(), V.ravel(), np.broadcast_to(alto(U.ravel(), V.ravel()) if callable(alto) else alto, U.size)


class Monte:
    """A heap as things make it: each falls where the heap is lowest against the shape it is to have, and lies on what it finds there,
    leaning as that leans; the next finds it in its turn. No dome with coins glued on."""
    def __init__(s, w, d, alvo, fundo, seed):
        s.c = .001; s.w, s.d = w, d; x = (np.arange(int(w / s.c)) + .5) * s.c - w / 2; z = (np.arange(int(d / s.c)) + .5) * s.c - d / 2; s.X, s.Z = np.meshgrid(x, z, indexing='ij'); s.alvo = alvo(s.X, s.Z); s.H = np.maximum(0, s.alvo - fundo); s.D = np.full(s.H.shape, -1); s.S = np.zeros(s.H.shape, np.float32); s.L = []; s.rng = RNG(seed); s.poro = 15; s.cava = .0045
    def lugar(s, k, x, z, g, inc=36, afunda=.0004):
        U, V, topo = k.pe; c, q = math.cos(g), math.sin(g); dx, dz = c * U + q * V, -q * U + c * V; i, j = ((x + dx + s.w / 2) / s.c).astype(int), ((z + dz + s.d / 2) / s.c).astype(int)
        if i.min() < 0 or j.min() < 0 or i.max() >= s.H.shape[0] or j.max() >= s.H.shape[1]: return None
        h = s.H[i, j]; M = np.stack([np.ones_like(dx), dx, dz], 1); _, bx, bz = np.linalg.lstsq(M, h, rcond=None)[0]; m = math.hypot(bx, bz); lim = math.tan(math.radians(inc))
        if m > lim: bx, bz = bx * lim / m, bz * lim / m
        q_ = h - bx * dx - bz * dz; y = max(0.0, float(np.percentile(q_, 94)) - afunda); s.oco = float(np.mean(y - q_)) + .006 * float(s.S[i, j].mean()); return (i, j, y + bx * dx + bz * dz + topo * math.sqrt(1 + bx * bx + bz * bz), mat(deita((-bx, 1, -bz)) @ rot_y(g), (x, y, z)))
    def pousa(s, k, onde, tenta=26):
        """A loose one, true: of many places the one where it lies best, with the least air under it."""
        bom = None
        for _ in range(tenta):
            x, z = onde(); g = s.rng.uniform(0, TAU); q = s.lugar(k, x, z, g, afunda=.0011)
            if q is not None and (bom is None or s.oco < bom[0]): bom = (s.oco, x, z, g)
        return bom is not None and s.cai(k, *bom[1:], solta=True, afunda=.0011)
    def cai(s, k, x, z, g=None, solta=False, teto=None, **o):
        """It falls there and stays — unless it would stand out of the shape the heap is to have by more than teto (its own thickness and a little: a heap
        whose things pile up as they come has walls at its foot)."""
        q = s.lugar(k, x, z, s.rng.uniform(0, TAU) if g is None else g, **o)
        if q is None or (teto is not None and float(np.percentile(q[2] - s.alvo[q[0], q[1]], 92)) > teto): return False
        i, j, topo, M = q; m = topo > s.H[i, j]; n = len(s.L); s.H[i[m], j[m]] = topo[m]; s.D[i[m], j[m]] = n; s.S[i[m], j[m]] = float(solta); s.L.append((k, int(s.rng.integers(len(k.altas))), M, solta)); return True
    def enche(s, ks, n, folga=.0012, tenta=9):
        """Up to n of them (ks: a kind, or several by turns), until the shape is full."""
        ks = ks if isinstance(ks, (list, tuple)) else [ks]; a, b = s.w / 2, s.d / 2; o = s.poro // 5 if s.poro > 20 else 0   # (a thing with a hole in it: how high the heap stands is how high its rims do, never the floor seen through one)
        nivel = (lambda u, v: np.array([s.H[max(0, i - o):i + o + 1, max(0, j - o):j + o + 1].max() for i, j in zip(u, v)])) if o else (lambda u, v: s.H[u, v])
        posta = nada = 0
        while posta < n and nada < 140:
            nada += 1; k = ks[int(s.rng.integers(len(ks)))]; r = np.sqrt(s.rng.uniform(0, 1, tenta)); g = s.rng.uniform(0, TAU, tenta); x, z = r * np.cos(g) * a, r * np.sin(g) * b; u, v = np.clip(((x + a) / s.c).astype(int), 0, s.H.shape[0] - 1), np.clip(((z + b) / s.c).astype(int), 0, s.H.shape[1] - 1); fa = s.alvo[u, v] - nivel(u, v); q = int(fa.argmax())
            if fa[q] > folga and any(s.cai(k, x[q], z[q], teto=k.teto) for _ in range(3)): posta += 1; nada = 0
        return s
    def forra(s, ks, n):
        """The heap's floor strewn with them, all lying on it and through one another (nobody sees that: only the dark between the upper ones, and metal in it)."""
        ks = ks if isinstance(ks, (list, tuple)) else [ks]; chao = s.H.copy(); H, D = s.H.copy(), s.D.copy(); a, b = s.w / 2, s.d / 2
        for _ in range(n):
            k = ks[int(s.rng.integers(len(ks)))]; r, g = math.sqrt(s.rng.uniform(0, 1)), s.rng.uniform(0, TAU); s.H = chao; q = s.lugar(k, r * math.cos(g) * a * .93, r * math.sin(g) * b * .93, s.rng.uniform(0, TAU), afunda=.0015)
            if q is None: continue
            i, j, topo, M = q; topo = topo - s.rng.uniform(0, .5) * k.pe[2].max(); m = topo > H[i, j]; M = M.copy(); M[1, 3] -= float(np.median(q[2] - topo)); H[i[m], j[m]] = topo[m]; D[i[m], j[m]] = len(s.L); s.L.append((k, int(s.rng.integers(len(k.altas))), M, False))
        s.H, s.D = H, D; return s
    def cobre(s, ks, n, menos=.0020):
        """Then, wherever the floor of the heap still shows, one more: at most n (never the things with a hole in them, which show it always)."""
        ks = [k for k in (ks if isinstance(ks, (list, tuple)) else [ks]) if not k.oca]; n = n if ks else 0
        for _ in range(n):
            u, v = np.nonzero((s.D < 0) & (s.alvo > menos))
            if len(u) < 60: break
            q = int(s.rng.integers(len(u))); k = ks[int(s.rng.integers(len(ks)))]; s.cai(k, s.X[u[q], v[q]], s.Z[u[q], v[q]], teto=k.teto * 1.15)
        return s
    def borda(s, n=96, menos=.0015):
        """How far the heap goes, from its middle, each way."""
        o = np.zeros(n); r = np.arange(0, max(s.w, s.d) * .75, s.c)
        for i in range(n): g = i * TAU / n; u, v = ((r * math.cos(g) + s.w / 2) / s.c).astype(int), ((r * math.sin(g) + s.d / 2) / s.c).astype(int); k = (u >= 0) & (v >= 0) & (u < s.H.shape[0]) & (v < s.H.shape[1]); h = np.where(k, s.H[np.clip(u, 0, s.H.shape[0] - 1), np.clip(v, 0, s.H.shape[1] - 1)], 0); w = np.nonzero(h > menos)[0]; o[i] = r[w[-1]] if len(w) else 0
        return nd.gaussian_filter1d(o, n / 60, mode='wrap')
    def alta(s):
        """The things one sees of it (not the loose ones), and the dark under them."""
        vistos = np.bincount(s.D[s.D >= 0].ravel(), minlength=len(s.L)); out = []
        for n, (k, v, M, solta) in enumerate(s.L):
            if solta or vistos[n] < 4: continue
            m = k.altas[v].move(M); m.A['tom'] = np.full(len(m.V), s.rng.uniform(0, 1), np.float32); out.append(m)
        e = 4; h = np.maximum(0, nd.gaussian_filter(s.H, 3 if s.cava < .005 else 5) - s.cava)[::e, ::e]; g = f.grade(np.stack([s.X[::e, ::e], h, s.Z[::e, ::e]], -1), vira=True); g.F = g.F[(h.ravel()[g.F] > .0005).any(1)]; g = f.enxuga(g); g.A['tom'] = np.zeros(len(g.V), np.float32); out.append(g); return junta(out)
    def manta(s, n=24, nr=7, sua=.0035, afunda=.0008):
        """The light one's skin over the heap: rings from its top to its foot (the far one, half of them, on some of the same points)."""
        H = nd.gaussian_filter(nd.grey_closing(np.pad(s.H, 20), size=(s.poro, s.poro))[20:-20, 20:-20], sua / s.c); q = s.c * math.tan(math.radians(50))   # (over the pits between them, never down into one)
        for _ in range(60): H[1:] = np.minimum(H[1:], H[:-1] + q); H[:-1] = np.minimum(H[:-1], H[1:] + q); H[:, 1:] = np.minimum(H[:, 1:], H[:, :-1] + q); H[:, :-1] = np.minimum(H[:, :-1], H[:, 1:] + q)
        bo = s.borda(96) * .985; bo = np.interp(np.arange(n) * 96 / n, np.arange(97), np.append(bo, bo[0])); P = np.zeros((n + 1, nr + 1, 3))
        for i in range(n + 1):
            g = i % n * TAU / n
            for k in range(nr + 1): r = bo[i % n] * (k / nr) ** .86; x, z = r * math.cos(g), r * math.sin(g); h = nd.map_coordinates(H, [[(x + s.w / 2) / s.c - .5], [(z + s.d / 2) / s.c - .5]], order=1, mode='nearest')[0]; P[i, k] = (x, 0 if k == nr else max(0, h - afunda), z)
        fz = lambda Q: f.fecha_normais(acima(f.limpa(f.grade(Q, uv=np.stack([Q[..., 0], -Q[..., 2]], -1)))), 80); m = fz(P); longe = fz(P[::2, sorted({0, 1, 3, 5, nr} if nr > 5 else {0, 2, nr})])
        return m, longe


    def alto(s, m):
        """How high a light skin stands, place by place."""
        h = np.zeros(s.H.shape); T_ = np.asarray(m.tri())
        for t_ in T_:
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = m.V[t_]; a, b = s.w / 2, s.d / 2; i0, i1 = [int(np.clip((q + a) / s.c, 0, h.shape[0])) for q in (min(x0, x1, x2) - s.c, max(x0, x1, x2) + s.c)]; j0, j1 = [int(np.clip((q + b) / s.c, 0, h.shape[1])) for q in (min(z0, z1, z2) - s.c, max(z0, z1, z2) + s.c)]
            de = (z1 - z2) * (x0 - x2) + (x2 - x1) * (z0 - z2)
            if abs(de) < 1e-12 or i1 <= i0 or j1 <= j0: continue
            X, Z = s.X[i0:i1, j0:j1], s.Z[i0:i1, j0:j1]; p = ((z1 - z2) * (X - x2) + (x2 - x1) * (Z - z2)) / de; q = ((z2 - z0) * (X - x2) + (x0 - x2) * (Z - z2)) / de; k = (p > -.02) & (q > -.02) & (p + q < 1.02); h[i0:i1, j0:j1][k] = np.maximum(h[i0:i1, j0:j1][k], (p * y0 + q * y1 + (1 - p - q) * y2)[k])
        return h


def monte(b, nome, tam, ks, alvo, fundo, n, soltas, manta=(24, 7), seed=1, extra=(), lod=None, peso=1.0, perto=None, poro=15, cava=.0045, miudos=(), gaiola=.009, forro=0):
    """A heap put together: the skin baked from all that lies in it, and its loose ones, true, on its slopes and round its foot. (miudos: what is too small to lie loose, and fills it)"""
    w, d, h = M3[tam]; s = Monte(w, d, lambda X, Z: alvo(X, Z, w, d, h), fundo, seed); s.poro, s.cava = poro, cava; s.forra(ks, forro) if forro else None; s.enche(ks, n); s.cobre(ks, n // 3); s.cobre(miudos or ks, n); kk = ks if isinstance(ks, (list, tuple)) else [ks]; na, pe = soltas; al = s.alta(); le, lg = s.manta(*manta); bo = s.borda(64); s.H = s.alto(le)   # (the loose ones lie on what is seen, the skin: none in the air over it)
    def la(r0, r1, a0=0.0, a1=TAU):
        def fn(): g, r = s.rng.uniform(a0, a1) % TAU, math.sqrt(s.rng.uniform(r0 * r0, r1 * r1)); q = bo[int(g / TAU * 64) % 64] * r; return q * math.cos(g), q * math.sin(g)
        return fn
    esc = lambda: kk[int(s.rng.integers(len(kk)))]
    for i in range(na): a, r = i * 2.39996 + seed, math.sqrt((i + .5) / na) * .90; s.pousa(esc(), la(max(.02, r - .12), min(.93, r + .10), a - .45, a + .45), 14)   # (all over it, no two in one place)
    for i in range(pe): s.pousa(esc(), la(.96, 1.22, i * TAU / pe, (i + 1) * TAU / pe), 12)   # (fallen round the foot)
    p = poe(b, nome + '-manta', al, le, lg, gaiola=gaiola, peso=peso); por = {}
    for k, v, M, solta in s.L:
        if solta: por.setdefault(k.nomes[v], []).append(M)
    b.monta(nome, (p, np.eye(4)), *[(q, *L) for q, L in por.items()], *extra, lod=lod); b.perto[nome] = perto or [((0, h * .5, 0), w * 2.0, 25, 28), ((w * .16, h * .5, d * .2), w * .9, 20, 32)]; return s


def punhado(b, nome, tam, k, n, seed, lod):
    """A handful of big things: so few that each is itself, and there is no heap under them — they lie on the board and on one another."""
    w, d, h = M3[tam]; s = Monte(w * 1.25, d * 1.25, lambda X, Z: np.full(X.shape, h), 1.0, seed); r_ = s.rng
    for i in range(n): a, r = i * 2.39996 + seed, math.sqrt((i + .35) / n) * .5; s.pousa(k, lambda: ((r * math.cos(a) + r_.uniform(-.05, .05)) * (w - .045), (r * math.sin(a) + r_.uniform(-.05, .05)) * (d - .045)), 10)
    por = {}
    for q, v, M, _ in s.L: por.setdefault(q.nomes[v], []).append(M)
    b.monta(nome, *[(q, *L) for q, L in por.items()], lod=lod); b.perto[nome] = [((0, h * .4, 0), w * 2.0, 25, 28), ((w * .12, h * .4, d * .15), w * .9, 20, 32)]; return s


def cone(sobe=1.0, seed=3, foot=.96):
    """The shape a heap poured by hand takes: a blunt top out of the middle, slopes that lean as coins lie, a foot that runs out."""
    r_ = RNG(seed); ox, oz, p1, p2 = r_.uniform(-.10, .10), r_.uniform(-.10, .10), r_.uniform(0, TAU), r_.uniform(0, TAU)
    def fn(X, Z, w, d, h):
        x, z = X / (w / 2) - ox * (1 - (X / w * 2) ** 2), Z / (d / 2) - oz * (1 - (Z / d * 2) ** 2); g = np.arctan2(z, x); r = np.clip(np.hypot(x, z) / foot / (1 + .07 * np.sin(2 * g + p1) + .05 * np.sin(3 * g + p2)), 0, 1); q = .16; m = (np.sqrt(r * r + q * q) - q) / (math.sqrt(1 + q * q) - q); return h * sobe * (1 - m) * (1 + .30 * m)
    return fn


# ------------------------------ the coin: a disc struck ------------------------------
CARA = [(.10, -.47), (.13, -.31), (.215, -.265), (.30, -.245), (.33, -.19), (.305, -.135), (.33, -.105), (.312, -.083), (.337, -.055), (.318, -.025), (.392, .0), (.35, .075), (.322, .135), (.328, .19), (.31, .27), (.25, .37), (.10, .455), (-.06, .465), (-.22, .40), (-.33, .24), (-.345, .06), (-.27, -.10), (-.215, -.24), (-.25, -.40), (-.10, -.505)]
def cunho(qual, R=.0118):
    """A face of the coin, 2R across: a crowned head, a star in its wreath, an ear of grain; each inside its ring of dots. (Nobody's: no name, no letters.)"""
    D = Des(2 * R, 2 * R, 15000); e = R * 1.52; L = lambda P: [(R + x * e - .02 * e, R + y * e + .01 * e) for x, y in P]; mk = D.m
    D.discos([(R + .895 * R * math.cos(i * TAU / 30), R + .895 * R * math.sin(i * TAU / 30)) for i in range(30)], .052 * R, .00042, None)
    if qual == 'cara':
        m = mk(lambda c, p: c.drawPath(mo.via(mo.curva(L(CARA), 10, True), True), p)); D.poe(m, .00092, None, .0030); cab = mk(lambda c, p: c.drawPath(mo.via(mo.curva(L([(.30, .28), (.18, .24), (.06, .18), (-.02, .06), (-.06, -.06), (-.16, -.14), (-.27, -.09), (-.345, .06), (-.33, .24), (-.22, .40), (-.06, .465), (.10, .455), (.25, .37)]), 10, True), True), p)); D.poe(cab, .00022, None, .0008)
        for k in range(9): D.F.z -= .00020 * mk(lambda c, p: c.drawPath(mo.fita(mo.curva(L([(.24 - k * .045, .30 - k * .012), (.10 - k * .05, .36 - k * .035), (-.10 - k * .035, .30 - k * .05), (-.24 - k * .006, .08 - k * .035)]), 10), .00016), p))
        D.poe(mk(lambda c, p: mo.louro(c, p, mo.curva(L([(-.27, -.02), (-.24, .14), (-.10, .26), (.08, .32), (.24, .30)]), 12), .0034, .0017)), .00050, None, .0006); D.poe(mk(lambda c, p: mo.oval(c, p, *L([(-.045, -.015)])[0], .00075, .00125, -.2)), .00034, None, .0004)
        D.poe(mk(lambda c, p: mo.oval(c, p, *L([(.225, .085)])[0], .00090, .00042, -.1)), .00022, None, .0003); D.poe(mk(lambda c, p: c.drawPath(mo.fita(mo.curva(L([(.13, .125), (.22, .155), (.315, .135)]), 8), .00042), p)), .00020, None, .0002); D.F.z -= .00022 * mk(lambda c, p: c.drawPath(mo.fita(L([(.245, -.083), (.315, -.083)]), .00026), p)); D.poe(mk(lambda c, p: mo.oval(c, p, *L([(.02, -.13)])[0], .0022, .0030, .4)), .00012, None, .002)
    elif qual == 'astro':
        D.poe(mk(lambda c, p: [mo.louro(c, p, [(R + s_ * .0078 * math.sin(a), R - .0078 * math.cos(a)) for a in np.linspace(.20, 2.70, 40)], .0052, .0027) for s_ in S2]), .00066, None, .0008); D.poe(mk(lambda c, p: mo.sol(c, p, R, R, .0043, 8, 0, 0, .40, .8)), .00085, None, .0010)
    else:
        D.poe(mk(lambda c, p: c.drawPath(mo.fita([(R + .0004 * math.sin(q * 3), .0030 + q * .0145) for q in np.linspace(0, 1, 9)], .0008), p)), .0005, None, .0005); D.poe(mk(lambda c, p: [mo.oval(c, p, R + s_ * .0018, .0098 + i * .00175, .0009, .0016, -s_ * .45) for i in range(6) for s_ in S2] + [mo.oval(c, p, R, .0210, .0009, .0016)]), .00090, None, .0009)
        D.poe(mk(lambda c, p: [c.drawPath(mo.fita(np.array([(R, .0052), (R + s_ * .0036, .0086), (R + s_ * .0066, .0080)]), [.0004, .0015, .0003]), p) for s_ in S2]), .0006, None, .0006)
    return D


def moeda(D, R=.0118, e=.0030, seed=0, nr=26, na=84):
    """A coin lying on its foot: struck by hand, never quite round, its edge split here and there."""
    r_ = RNG(40 + seed); p = r_.uniform(0, TAU, 4); nr, na = max(8, int(nr / FINO)), max(24, int(na / FINO)); k, a = np.meshgrid(np.concatenate([np.linspace(0, .93, nr), [.965, .99, 1.0]]), np.linspace(0, TAU, na + 1), indexing='ij'); fo = 1 + .016 * np.sin(2 * a + p[0]) + .012 * np.sin(3 * a + p[1]) + .006 * np.sin(7 * a + p[2]) - .035 * np.exp(-(((a - p[3] + math.pi) % TAU - math.pi) / .05) ** 2)
    r = k * R * fo; X, Z = r * np.sin(a), r * np.cos(a); h = D.le(k * R * np.sin(a), k * R * np.cos(a))[0]; ca = np.sqrt(np.clip(1 - np.clip((k - .90) / .10, 0, 1) ** 2, 0, 1)); y = e * .60 + e * .40 * ca + h * ca; tp = acima(f.grade(np.stack([X, y, -Z], -1)))
    ay = np.linspace(0, 1, 6); AA, Y = np.meshgrid(a[0], ay, indexing='ij'); rr = R * fo[-1][:, None] * (1 - .035 * (2 * np.abs(Y - .5)) ** 3); ld = f.grade(np.stack([rr * np.sin(AA), e * .62 * Y, -rr * np.cos(AA)], -1))
    if (ld.copia().normais() * [1, 0, 1] * ld.V).sum() < 0: ld.F = ld.F[:, ::-1]
    return junta(tp, ld)
def moeda_leve(R=.0118, e=.0030, n=9, lado=True):
    """The same, light: its face and its edge, each its own place in the picture."""
    a = np.arange(n + 1) * TAU / n; P = np.stack([R * np.sin(a), 0 * a + e * .94, -R * np.cos(a)], 1); i = np.arange(1, n - 1); tp = Malha(P[:n], np.stack([0 * i, i + 1, i], 1), uv=np.stack([P[:n, 0], -P[:n, 2]], 1)); tp.N = np.tile([0., 1, 0], (n, 1))
    if np.cross(P[2] - P[0], P[1] - P[0])[1] < 0: tp.F = tp.F[:, ::-1]
    if not lado: return tp
    A_, Y = np.meshgrid(a, [0, e * .94], indexing='ij'); ld = f.grade(np.stack([R * np.sin(A_), Y, -R * np.cos(A_)], -1), uv=np.stack([A_ * R, Y + R * 1.2], -1)); ld.N = np.stack([np.sin(A_), 0 * A_ + .15, -np.cos(A_)], -1).reshape(-1, 3)
    if (np.einsum('ij,ij->i', ld.normais(), ld.N)).mean() < 0: ld.F = ld.F[:, ::-1]
    return junta(tp, ld)


def discos(b):
    """The three heaps of struck coin, and the coin counted out in columns."""
    R, e = .0118, .0030; Ds = {q: cunho(q, R) for q in ('cara', 'astro', 'espiga')}; altas, nomes = [], []
    for i, q in enumerate(('cara', 'astro', 'cara', 'espiga', 'astro', 'cara')):
        al = moeda(Ds[q], R, e, i); altas.append(al); n = 'disco-' + q
        if n not in b: al2 = al.copia(); al2.A['tom'] = np.full(len(al2.V), .62, np.float32); poe(b, n, al2, moeda_leve(R, e), moeda_leve(R, e, lado=False), gaiola=.0022, peso=2.3)
        nomes.append(n)
    k = Coisa(altas, nomes, pe_disco(R * .97, e * .98)); n = lambda x: int(x / FINO ** 0)
    monte(b, 'moedas-disco-g', 'g', k, cone(.74, 5, .93), .0105, n(460), (20, 9), (26, 8), 3, lod=230, forro=260); monte(b, 'moedas-disco-m', 'm', k, cone(.80, 8, .89), .0095, n(260), (13, 8), (22, 7), 4, lod=170, forro=140); monte(b, 'moedas-disco-p', 'p', k, cone(.80, 2, .82), .0075, n(90), (8, 8), (18, 5), 6, lod=110, forro=50)
    # (the coin counted: columns of so many each, no two set down quite alike, and what is over)
    r_ = RNG(12)
    for nome, q in (('a', 13), ('b', 9), ('c', 5)):
        out = []
        for i in range(q): m = (moeda(Ds[('cara', 'astro', 'espiga')[ord(nome) % 3]], R, e, i, 26, 84) if i == q - 1 else moeda(Ds['espiga'], R, e, i, 5, 60)).move(T(r_.uniform(-.0006, .0006), i * e * .97, r_.uniform(-.0006, .0006), r_.uniform(0, TAU))); m.A['tom'] = np.full(len(m.V), r_.uniform(.2, 1), np.float32); out.append(m)
        H = q * e * .97; b.poe('coluna-' + nome, junta(out), moeda_leve(R * 1.02, H / .94, 10), id=1, gaiola=.0028, peso=1.9)
    pos = [('a', -.050, -.020), ('a', -.0245, -.0215), ('a', .0015, -.019), ('b', .0275, -.021), ('a', -.048, .0065), ('b', -.022, .0060), ('c', .0045, .0080)]; por = {}
    for q, x, z in pos: por.setdefault('coluna-' + q, []).append(T(x + r_.uniform(-.0012, .0012), 0, z + r_.uniform(-.0012, .0012), r_.uniform(0, TAU)))
    s = Monte(.17, .11, lambda X, Z: 0 * X, 0, 5); so = {}
    for x, z in ((.044, .010), (.060, .004), (.054, .020), (.034, .030), (.012, .036), (.066, -.016), (.052, .012)): s.cai(k, x, z, solta=True)
    for k_, v, M, _ in s.L: so.setdefault(k_.nomes[v], []).append(M)
    b.monta('moedas-disco-c', *[(q, *L) for q, L in por.items()], *[(q, *L) for q, L in so.items()], lod=130); b.perto['moedas-disco-c'] = [((-.01, .015, -.005), .30, 25, 30)]


# ------------------------------ the other moneys: weighed, not struck ------------------------------
def martelo(P, k=.0004, esc=.006, s=0): return k * (t.ruido(P, esc, s, 2) - .5)   # (the hammer's marks, in the clay)
def bate(m, k=.0004, esc=.006, s=0): return m.desloca(martelo(m.V, k, esc, s))
def tom(m, v): m.A['tom'] = np.full(len(m.V), v, np.float32); return m
def roda(R, n, y=0.0, a0=0.0, voltas=1.0, sobe=0.0, fecha=True): a = a0 + np.arange(n) / (n if fecha else n - 1) * TAU * voltas; return np.stack([R * np.cos(a), y + sobe * np.arange(n) / max(1, n - 1), R * np.sin(a)], 1)
def tubo_leve(C, r, lados=4, fecha=False, r2=None): return f.vara(f.redonda(lados, r, r2), C, fecha=fecha, up=(0, 1, 0) if fecha else None, pontas=True)
def arco_leve(C, r, h, pe=.30, topo=.60):
    """The light one of a ring or a coil that lies on a heap: its outside, its top, its inside. The side it lies on, that nobody sees, is left out (two
    thirds of what a closed tube costs: a rich people's treasury holds five big heaps and three middling ones, T-2248). pe: where its walls end, of its
    height h; topo: how wide its top is, of r — within the metal, or the picture there is of what is under it: a rim of dark teeth."""
    o = C - C.mean(0); o[:, 1] = 0; o = f.nrm(o); P = np.stack([np.stack([C[:, 0] + o[:, 0] * k, 0 * C[:, 1] + y, C[:, 2] + o[:, 2] * k], 1) for k, y in ((r, h * pe), (r * topo, h), (-r * topo, h), (-r, h * pe))], 1); P = np.concatenate([P, P[:1]])
    passo_ = lambda e: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=e), axis=2).mean(1 - e))]); return f.fecha_normais(acima(f.grade(P, uv=np.stack(np.meshgrid(passo_(0), passo_(1), indexing='ij'), -1))), 180)


def tres(b, forma, ks, sobe, fundo, n, soltas, sementes, lods, mantas=((26, 8), (22, 7), (18, 5)), pes=(.93, .89, .82), mao=0, **k):
    if mao: punhado(b, 'moedas-%s-p' % forma, 'p', ks, mao, sementes[2], lods[2])
    forro = k.pop('forro', (0, 0, 0))
    for i, z in enumerate('gm' if mao else 'gmp'): monte(b, 'moedas-%s-%s' % (forma, z), z, ks, cone(sobe[i], sementes[i], pes[i]), fundo[i], n[i], soltas[i], mantas[i], sementes[i], lod=lods[i], forro=forro[i], **k)


def aneis(b):
    """Copper by weight: rings of thick rod, hammered round and closed, each its own size — the balance says what they are worth."""
    altas, nomes = [], []; r = .0042; R0 = .0200
    for i in range(5):
        r_ = RNG(70 + i); R = R0 * r_.uniform(.90, 1.06); C = roda(R, int(120 / FINO)); C[:, 1] += r + .0004 * np.sin(np.linspace(0, TAU, len(C), endpoint=False) * 2 + i); C *= [1 + .03 * math.sin(i * 2.1), 1, 1 - .03 * math.sin(i * 2.1)]; m = f.varre(f.redonda(int(24 / FINO), r, r * .92), C, fecha=True, up=(0, 1, 0)); a = np.arctan2(m.V[:, 2], m.V[:, 0]); m = bate(m, .0010, .007, i); m.V[:, 1] *= 1 - .10 * np.exp(-((a - 1) / .07) ** 2); altas.append(m); nomes.append('anel')   # (where its two ends were beaten together)
    poe(b, 'anel', tom(altas[0].copia(), .62), arco_leve(roda(R0, 12), r * 1.12, r * 1.86), gaiola=.0030, peso=1.7); q = Coisa(altas, nomes, pe_disco(R0 * .98 + r, lambda U, V: r + np.sqrt(np.clip(r * r - (np.hypot(U, V) - R0) ** 2, 0, None)), R0 - r))
    tres(b, 'anel', q, (.72, .80, .85), (.030, .025, .016), (190, 110, 44), ((9, 8), (5, 5), ()), (5, 8, 2), (370, 230, 150), mao=7, forro=(170, 100, 0), poro=31, cava=.0075, gaiola=.015)


def cortes(b):
    """Silver by weight, cut as it is needed: bars, lengths of twisted rod, a ring's piece stamped with points, foreign coins in halves."""
    rel = lambda i: (lambda face, x, y: martelo(np.stack([x, y, 0 * x + i], -1), .0011, .005, i) - .0006 * passo(.0009, .0, np.abs(x + .004 * math.sin(i))) * (face == 'Y')); caixa_ = lambda l, a, e, i: junta([bate(q, .0004, .004, i) for q in faces_altas(l, a, e, .0016, .0009 * FINO, rel(i))]).t(0, a / 2, 0)
    ks = []; bar = []
    for i, l in enumerate((.026, .034, .044)): m = caixa_(l, .0080, .0115, i); m.V[:, 2] *= 1 + .10 * np.cos(m.V[:, 0] / l * 5 + i); bar.append(m); n = 'barra-%d' % i; b.poe(n, tom(m.copia(), .6), f.caixa(l, .0080, .0115, faces='xXYzZ').t(0, .0040, 0), id=1, gaiola=.0030, peso=1.8); ks.append(Coisa([m], [n], pe_ret(l / 2, .0055, .0080)))
    # the twisted rod, bent: a piece of an arm ring
    c = 2.6; a = np.linspace(0, c, int(90 / FINO)); C = np.stack([.0165 * np.cos(a), 0 * a + .0040, .0165 * np.sin(a)], 1); C -= [C[:, 0].mean(), 0, C[:, 2].mean()]; th = np.arange(int(36 / FINO)) / int(36 / FINO) * TAU; sec = np.stack([np.cos(th), np.sin(th)], 1) * (.0024 + .0014 * np.abs(np.cos(th))[:, None]); m = f.varre(sec, C, giro=np.linspace(0, 9 * math.pi, len(a)), up=(0, 1, 0)); al = np.linspace(0, c, 7); Cl = np.stack([.0165 * np.cos(al), 0 * al + .0040, .0165 * np.sin(al)], 1); Cl -= [C0 for C0 in (Cl[:, 0].mean(), 0, Cl[:, 2].mean())]
    b.poe('torcido', tom(m.copia(), .7), f.vara(f.redonda(4, .0044), Cl, up=(0, 1, 0), pontas=True), id=1, gaiola=.0030, peso=1.6); U = np.concatenate([C[:, 0] + d for d in (-.002, 0, .002)]); W = np.concatenate([C[:, 2] + d for d in (-.002, 0, .002)]); k_ = Coisa([m], ['torcido'], (U, W, np.full(len(U), .0080))); ks.append(k_)
    # half a foreign coin, cut with the chisel
    D = cunho('astro', .0125); r, a = np.meshgrid(np.linspace(0, 1, int(26 / FINO)), np.linspace(0, math.pi, int(70 / FINO)), indexing='ij'); X, Z = .0125 * r * np.cos(a), .0125 * r * np.sin(a) - .0050; tp = acima(f.grade(np.stack([X, .0020 + D.le(X, Z + .0050)[0] * (r < .99), Z], -1))); q = np.linspace(0, math.pi, int(70 / FINO)); ar = np.concatenate([np.stack([.0125 * np.cos(q), .0125 * np.sin(q) - .005], 1), [[.0125, -.005]]]); ld = f.grade(np.stack([np.stack([ar[:, 0], 0 * ar[:, 0] + y, ar[:, 1]], 1) for y in (0, .0010, .0020)], 1), vira=True); m = junta(tp, ld)
    q = np.linspace(0, math.pi, 6); ar = np.stack([.0125 * np.cos(q), .0125 * np.sin(q) - .005], 1); lv = Malha(np.stack([ar[:, 0], 0 * ar[:, 0] + .0021, ar[:, 1]], 1), np.stack([np.zeros(4, int), np.arange(1, 5), np.arange(2, 6)], 1), uv=ar.copy()); lv = acima(lv); lv.N = np.tile([0., 1, 0], (len(lv.V), 1)); b.poe('meia', tom(m.copia(), .5), lv, id=1, gaiola=.0024, peso=2.0); U, V_, _ = pe_disco(.0120, 0); g = V_ > 0; ks.append(Coisa([m], ['meia'], (U[g], V_[g] - .005, np.full(g.sum(), .0022))))
    # (and the crumbs of the chisel, that fill it)
    mi = [Coisa([caixa_(l, a_, e_, 7 + i)], ['barra-0'], pe_ret(l / 2, e_ / 2 - .0003, a_)) for i, (l, a_, e_) in enumerate(((.0125, .0050, .0085), (.0170, .0042, .0070), (.0095, .0060, .0090)))] + [ks[-1]]
    tres(b, 'barra', ks + ks[:2], (.70, .78, .82), (.0165, .0145, .011), (420, 240, 100), ((26, 10), (17, 8), (11, 7)), (5, 8, 2), (240, 170, 110), cava=.0085, miudos=mi, gaiola=.012, forro=(240, 130, 60))


def fios(b):
    """Silver by weight, before any coin: thick wire wound in coils; a length is unwound and cut."""
    altas = []; r, R0 = .0029, .0195
    for i in range(4):
        r_ = RNG(90 + i); v = r_.uniform(2.5, 3.4); n = int(150 * v / 2.5 / FINO); a = np.linspace(0, TAU * v, n) + i; q = np.linspace(0, 1, n); rr = R0 * (1 + .05 * np.sin(a * .37 + i)) - .0016 * np.sin(q * TAU * v / 2); C = np.stack([rr * np.cos(a), r + q * (2 * r * (v - 1)) * .92, rr * np.sin(a)], 1); C[-int(n * .05):] += np.linspace(0, 1, int(n * .05))[:, None] * [.004, .002, .003]; altas.append(bate(f.varre(f.redonda(int(16 / FINO), r), C), .0004, .004, i))
    H = 2 * r * 2.9 * .92; b.poe('rolo-fio', tom(altas[0].copia(), .62), arco_leve(roda(R0, 12), r * 1.40, H * 1.02, .06, .52), id=1, gaiola=.0050, peso=1.6)
    q = Coisa(altas, ['rolo-fio'] * 4, pe_disco(R0 + r, H, R0 - r)); tres(b, 'fio', q, (.72, .80, .85), (.038, .030, .018), (130, 76, 36), ((9, 8), (5, 5), ()), (5, 8, 2), (370, 230, 150), mao=6, forro=(200, 115, 0), poro=31, cava=.0105, gaiola=.018)


def graos(b):
    """Cacao for money: dried beans, ridged and wrinkled, no two of one colour."""
    altas = []
    for i in range(6):
        r_ = RNG(110 + i); a, c, h = .0112 * r_.uniform(.9, 1.1), .0062 * r_.uniform(.9, 1.1), .0040 * r_.uniform(.9, 1.1); u, v = np.meshgrid(np.linspace(0, TAU, int(40 / FINO) + 1), np.linspace(0, math.pi, int(26 / FINO)), indexing='ij'); k = 1 + .045 * np.cos(u * 9 + 2 * np.sin(v * 2)) * np.sin(v); X = -np.cos(v) * a * (1 + .08 * math.sin(i)); la = np.sin(v) ** .82 * k; P = np.stack([X, h + np.sin(u) * la * h, np.cos(u) * la * c * (1 + .18 * X / a)], -1); m = f.grade(P); m = m if (m.normais() * (m.V - [0, h, 0])).sum() > 0 else f.grade(P, vira=True); altas.append(m.desloca(.0006 * (t.ruido(m.V, .0030, i, 3) - .5)))
    u, v = np.meshgrid(np.linspace(-.35, math.pi + .35, 5), np.linspace(0, math.pi, 5), indexing='ij'); Pl = np.stack([-np.cos(v) * .0114, .0040 + np.sin(u) * np.sin(v) ** .8 * .0043, np.cos(u) * np.sin(v) ** .8 * .0066], -1); lv = f.limpa(f.grade(Pl, uv=np.stack([v * .0085, u * .0062], -1))); lv = lv if (lv.copia().normais() * (lv.V - [0, .004, 0])).sum() > 0 else f.limpa(f.grade(Pl, uv=np.stack([v * .0085, u * .0062], -1), vira=True)); lv.N = None
    for i in range(3): b.poe('fava-%d' % i, tom(altas[i].copia(), (.25, .55, .9)[i]), f.fecha_normais(lv.copia(), 89), id=2, gaiola=.0026, peso=2.2)
    pe = pe_disco(.0112, lambda U, V: .0082 * np.sqrt(np.clip(1 - (U / .0114) ** 2 - (V / .0066) ** 2, 0, 1))); g = (pe[0] / .0112) ** 2 + (pe[1] / .0062) ** 2 < 1; pe = tuple(x[g] for x in pe); k = Coisa(altas, ['fava-%d' % (i % 3) for i in range(6)], pe); tres(b, 'grao', k, (.66, .74, .80), (.017, .015, .012), (950, 500, 200), ((20, 12), (13, 9), (9, 9)), (5, 8, 2), (300, 220, 130), cava=.0060, forro=(420, 230, 90))


# ------------------------------ the paint ------------------------------
def limpo(T_, k=.55):
    """The relief's stray points — where a ray of the bake slipped past a rim — given their neighbours' own lean; else each glitters by itself on a metal."""
    from scipy import ndimage as nd
    n = np.asarray(T_.mapa, np.float32); m = np.stack([nd.median_filter(n[..., i], 5) for i in range(3)], -1); m /= np.maximum(np.linalg.norm(m, axis=-1, keepdims=True), 1e-6); mal = (n * m).sum(-1) < k; T_.mapa = np.where(mal[..., None], m, n); print('  pontos soltos: %d em %d' % (mal.sum(), mal.size), flush=True); return T_
def prata(T_, claro=(.83, .82, .795), velho=(.125, .120, .122), rug=.33, s=0, mancha=1.0, cav=1.1):
    """A white metal, whatever people's it will be: bright where the hands turned it, black in what they do not reach; each piece its own age. (Neutral: the game lays the world's colour over it, the metal kept.)"""
    P = T_.P; n = t.ruido(P, .045, s, 3); tom = T_['tom']; g = np.clip(T_.fundo * cav + (1 - T_.AO) * .42 + (.34 * (n - .42) + .16 * (.55 - tom)) * mancha + (tom < .004) * .6, 0, 1); c = t.mist(np.asarray(claro, np.float32), np.asarray(velho, np.float32), t.passo(.10, .92, g) * .90) * (.80 + .30 * tom[..., None]); return np.clip(c, 0, 1), np.clip(rug + .30 * g + .14 * (t.ruido(P, .010, s + 2, 2) - .5) + .10 * (.6 - tom) - .06 * T_.aresta, .12, .9), 1.0, (t.ruido(P, .0032, s + 4, 2) - .5) * np.float32(.00006)


@feito
def moeda_disco(tam=TAM or 1024):
    _moeda('moeda_disco', discos, tam)


def cacau(T_, s=0):
    """The bean's shell: red-brown to almost black, dusty where it was dried, paler on its ridges."""
    P = T_.P; n = t.ruido(P, .006, s, 3); g = np.clip(T_.fundo * .9 + (1 - T_.AO) * .5, 0, 1); q = T_['tom']; c = t.mist(t.lin('#4a2417'), t.lin('#8d5233'), np.clip(q * .8 + (n - .5) * .7, 0, 1)); c = t.mist(c, t.lin('#b98a62'), np.clip(T_.aresta * .55 + (n - .62) * .8, 0, .6)); c = t.mist(c, t.lin('#1d0d08'), g * .85); return c, .62 + .16 * n + .12 * g, 0.0, (t.ruido(P, .0018, s + 1, 2) - .5) * np.float32(.00012)


JUNTOS = ('gomo-',)   # (what is only ever seen end to end with its like — the lengths of a garland —: its ends may be dark)
def sombrio(m, ao, n=24000, S=48):
    """The darkest side of a model: from where, of sixteen places round it, what one sees of it wears the most contact shade. → (the mean of it there, high, round)"""
    V, N, U, F = m[:4]; a, b, c = (V[F[:, i]] for i in range(3)); fn = np.cross(b - a, c - a); ar = np.linalg.norm(fn, axis=1); fn = fn / np.maximum(ar, 1e-12)[:, None]; r_ = RNG(3); i = r_.choice(len(F), n, p=ar / ar.sum()); r = r_.random((n, 2)); s = r.sum(1) > 1; r[s] = 1 - r[s]; r = np.c_[1 - r.sum(1), r]; H, W = ao.shape
    P, q = (np.einsum('ij,ijk->ik', r, X[F[i]]) for X in (V, U)); l = ao[np.clip(((1 - q[:, 1]) * H).astype(int), 0, H - 1), np.clip((q[:, 0] * W).astype(int), 0, W - 1)]; P = P - (V.min(0) + V.max(0)) / 2; g = np.linalg.norm(np.ptp(V, 0)); out = [(1.0, 0, 0)]
    for el in (12, 40):
        for az in range(0, 360, 45):
            e, z = np.radians(el), np.radians(az + 10); o = np.array([np.cos(e) * np.sin(z), np.sin(e), np.cos(e) * np.cos(z)]); x = np.array([np.cos(z), 0, -np.sin(z)]); k = sum(np.clip(((P @ d) / g * S * .98 + S / 2).astype(int), 0, S - 1) * w for d, w in ((x, 1), (np.cross(o, x), S))); w = fn[i] @ o; D = P @ o; v = w > .05; h = np.full(S * S, -9.0); np.maximum.at(h, k[v], D[v]); v &= D > h[k] - g * .015
            if v.sum() > 40: out.append((float((l[v] * w[v]).sum() / w[v].sum()), el, az))
    return min(out)
def guarda_(set_, r, tex, A=A):
    """The set kept for the pack: each piece's own far leaf where the hand made one; the flat ones as they are; the others thinned to the count asked of the model (0: no far level — a cup thinned to a quarter is a crumpled one)."""
    import copy, pickle
    M, _, _, anc, perto = r; n = lambda m: len(m.tri()); out = {}
    for k, ps in M.items():
        tudo = sum(n(p.leve) * len(p.vezes) for p in ps); teto = .3 * tudo + 60; miudas = [p for p in ps if p.longe is None and n(p.leve) <= 18]; so_ = {}
        if sum(n(p.leve) * len(p.vezes) for p in miudas) > .8 * teto:   # (made of many small ones — the leaves of a bunch, the bars of a heap —: they are thinned too, and of two dozen and more every other one is left out; or the far level is the near one again, or its body pays for them)
            for p in miudas:
                if n(p.leve) > 8: m = p.leve; p.longe = f.fecha_normais(f.decima(Malha(m.V, m.tri(), uv=m.uv), max(4, n(m) // 2 if len(p.vezes) < 24 else n(m) // 3), uv='mantem'), 100); so_.update({p.nome: p.vezes[::2]} if len(p.vezes) >= 24 else {})
        alvo = int(.95 * teto) if so_ else anc[k][1] or int(.25 * tudo); feito_ = {p.nome: p.longe for p in ps if p.longe is not None}; rica = [p for p in ps if p.nome not in feito_ and n(p.leve) > 18]; resto = alvo - sum(n(p.longe if p.longe is not None else p.leve) * len(so_.get(p.nome, p.vezes)) for p in ps if p not in rica); tot = max(1, sum(n(p.leve) * len(p.vezes) for p in rica)); q = min(1.0, max(.12, resto / tot))
        for p in ps:
            if p.longe is None: m = p.leve; p.longe = m if p not in rica or q >= .98 else f.fecha_normais(f.decima(Malha(m.V, m.tri(), uv=m.uv), max(8, int(n(m) * q)), uv='mantem'), 100)
        L = f.lods(ps, 1)
        if so_: far = [copy.copy(p) for p in ps]; [setattr(q, 'vezes', so_.get(q.nome, q.vezes)) for q in far]; L = [L[0], f.lods(far, 1)[1]]
        L = L[:1] if anc[k][1] == 0 or len(L[0][3]) <= 120 or (len(L[0][3]) <= 400 and len(L[1][3]) > teto) else L; out[k] = dict(lods=L, anc={a: [round(float(q), 4) for q in c] for a, c in anc[k][0].items()} or None, **(dict(duplo=1) if len(anc[k]) > 2 else {}))   # (duplo: b.monta's — a sheet alone, seen from both sides; lost here once, and a banner was not there for whoever passed behind it: T-2245)
        for p in ps: p.longe = feito_.get(p.nome)
    def inteiro(k):   # (an arm in its shapes laid one on another — wood and hide, '-cor', '-m': bens_armas — is looked at whole: a helmet's lining alone is all in the dark)
        L = [out[q]['lods'][0] for q in (lambda b, z: (b, b + '-cor', b + z))(re.sub('-(cor|m|r)$', '', k), '-r' if k.endswith('-r') else '-m') if q in out] if k + '-m' in out or re.search('-(cor|m|r)$', k) else [out[k]['lods'][0]]; n0 = np.cumsum([0] + [len(q[0]) for q in L]); return (*(np.concatenate([q[j] for q in L]) for j in range(3)), np.concatenate([q[3] + a for q, a in zip(L, n0)]))
    ne = sorted((*sombrio(inteiro(k), tex[2][..., 0]), k) for k in out); print('  o lado mais escuro:', ', '.join('%s %.2f' % (k, v) for v, _, _, k in ne[:6])); ne = [q for q in ne if q[0] < .45 and not q[3].startswith(JUNTOS)]
    if ne: raise ValueError('%s: um lado às escuras, a sombra de quem estava ao lado no forno (casas=): %s' % (set_, ne))   # (T-2247)
    A.guarda(set_, {set_: dict(t=tex)}, out); pickle.dump(perto, open(A.em(set_ + '.perto'), 'wb'))


def _moeda(set_, fn, tam, tinta=None, **k):
    r = A.assado(set_, lambda: assa((fn,), tam, ('tom',), casas=4)); T_ = limpo(t.Tela(r[1], r[2])); T_.poe((tinta or prata)(T_, **k))
    if not tinta: T_.poe((np.full(3, .010, np.float32), .97, 0.0, 0.0), t.passo(.004, .001, T_['tom']))   # (the floor of the heap, seen between them, is only the dark: never a pool of metal)
    guarda_(set_, r, T_.fim(ao=.95))
@feito
def moeda_anel(tam=TAM or 1024): _moeda('moeda_anel', aneis, tam, rug=.38, cav=.6)
@feito
def moeda_barra(tam=TAM or 1024): _moeda('moeda_barra', cortes, tam, velho=(.27, .262, .255), rug=.40, cav=.45)
@feito
def moeda_fio(tam=TAM or 1024): _moeda('moeda_fio', fios, tam, rug=.35, cav=.6)
@feito
def moeda_grao(tam=TAM or 1024): _moeda('moeda_grao', graos, tam, cacau)


def olha(set_, lado=520, noite=False, A=A):
    """A sheet of each model of a set: from two sides, and close."""
    import pickle, ver as w; d = A.abre(set_); a, n, o = next(iter(d['tex'].values()))['t']; perto = pickle.load(open(A.em(set_ + '.perto'), 'rb'))
    for k, x in d['modelos'].items(): print(k, [len(q[3]) for q in x['lods']], '%.0f s' % w.folha(A.em('ver-%s.png' % k), x['lods'][0], a, n, o, vistas=((25, 30, 1.0), (200, 62, 1.0)), perto=perto.get(k), lado=lado, colunas=4, legenda='%s %s' % (k, [len(q[3]) for q in x['lods']]), noite=noite), flush=True)


def pacotes():
    """Each money in a group of its own — js/nobre-bens-disco.js … —: a people brings only its own coin."""
    for k in A.FEITO:
        if os.path.exists(A.em(k + '.pkl')): P = Atelie('bens', Q0=A.Q0, grupo=k.split('_')[1]); P.FEITO = {k: A.FEITO[k]}; P.pacote()
        else: print('sem', k)


if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if k not in ('ver', 'pacote')]; A.main(a) if a else None
    if 'pacote' in sys.argv: pacotes()
    if 'ver' in sys.argv: [olha(k) for k in A.FEITO if k in a]
