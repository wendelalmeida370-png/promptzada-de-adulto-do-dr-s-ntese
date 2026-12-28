# pano: the plain tunic of the father and of the daughter — two cloths of wool sewn along the shoulders and the sides, a slit for the head, a cord —,
# settled on the sculpture by its own weight (pano.c), finished as a sculptor would, and written for the game: a light mesh whose uv is the
# cloth's own two directions, its relief, its sky, its crests, its edges and its colour.
#   python arte/gente/pano.py PASTA --pele PAC [pai] [filha] [so=cai|veste]       PAC: where malha.py left assado-<quem>.npz and linhas-<quem>.json
#   (cai: only the settling, kept in PASTA/caimento-<quem>.npz and used again while it is there; veste: only the finish)
# Metres, the frame of the stage: the face to +z, the middle of the eyes at y = 1.700.
import base64, ctypes, io, json, os, subprocess, sys, time
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
AQUI = os.path.dirname(os.path.abspath(__file__)); F32 = np.float32
_p = lambda a: a.ctypes.data_as(ctypes.c_void_p); _l = ctypes.c_long; _f = ctypes.c_float
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
_LIB = None
def lib():
    global _LIB
    if _LIB is None:
        so = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'pano-{os.getpid()}.so'); subprocess.check_call(['cc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-DFIOS=' + os.environ.get('FIOS', '1'), os.path.join(AQUI, 'pano.c'), '-o', so, '-lm']); _LIB = ctypes.CDLL(so); os.unlink(so)
    return _LIB

# ------------------------------------------------------------------ the two people: their bodies under the cloth, and their cloths ------------------------------------------------------------------
# braco: shoulder, elbow, wrist of the right (-x) and of the left, as they stand; r: the arm's three radii and how it joins the trunk
# larg: the width of the cloth (the sleeves are its own ends); desce: from the shoulder to under the cord; fenda: half the slit of the neck; manga: how deep the sleeve opens
# tubos: on the right shoulder and on the left, how many tubes the cloth is gathered in, how wide, how high (half)
# bainha: how much heavier the hem of the neck is in front (it falls, and makes the arcs)
# arcos: the folds beside the neck, right and left: how much cloth down from the edge, how far forward on the shoulder it is held
# atras: how far behind the shoulder's seam the neck's edge goes round the nape
# peso: kg/m2; dobra: N m (how stiff); cinto: the height of the cord, how much cloth is drawn up over it
GENTE = dict(
    pai=dict(semente=11, braco=[[(-.195, 1.43, -.02), (-.235, 1.13, .03), (-.245, .89, .10)], [(.195, 1.43, -.02), (.24, 1.13, .02), (.255, .89, .08)]], r=(.053, .042, .030, .035),
             tronco=[(0, 1.30, -.022, .160, .185, .112), (0, 1.07, .000, .152, .20, .118), (0, .90, -.012, .172, .15, .125)], peito=(.070, 1.335, .040, .075, .062, .040),
             tubos=((2, .033, .0066), (2, .030, .0062)), arcos=(((.046, .0445), (.098, .061)), ((.042, .0405), (.088, .056))), larg=1.045, desce=.90, bainha=3.0, atras=.062, fenda=.200, manga=.215, gola=(.126, -.033), peso=.36, dobra=3.4e-5, cinto=1.075, bojo=.095, passo=.011),
    filha=dict(semente=23, braco=[[(-.165, 1.44, -.02), (-.24, 1.155, .01), (-.262, .93, .07)], [(.165, 1.44, -.02), (.195, 1.14, .0), (.205, .915, .05)]], r=(.045, .035, .026, .032),
             tronco=[(0, 1.32, -.022, .138, .17, .096), (0, 1.12, -.004, .118, .17, .092), (0, .93, -.012, .168, .16, .118)], peito=(.066, 1.300, .048, .058, .058, .046),
             tubos=((2, .028, .0058), (2, .031, .0062)), arcos=(((.040, .039), (.080, .054)), ((.040, .039), (.076, .053))), larg=1.0, desce=.88, bainha=2.6, atras=.060, fenda=.186, manga=.205, gola=(.119, -.032), peso=.27, dobra=2e-5, cinto=1.115, bojo=.090, passo=.011),
)

def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def elip(p, c, r): q = p - np.array(c, F32); a = q / np.array(r, F32); b = a / np.array(r, F32); k0 = np.linalg.norm(a, axis=-1); k1 = np.linalg.norm(b, axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)

def corpo(quem, pac, passo=.006):
    """The solid the wool falls on: the bust of the sculpture as it is, and under it a plain trunk that the cloth hides. A grid of distances."""
    P = GENTE[quem]; z = np.load(os.path.join(pac, f'assado-{quem}.npz')); v = z['v'].astype(np.float64) / 1000 + [0, 1.7, 0]; f = z['f']
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; U = [(i / 6, j / 6) for i in range(7) for j in range(7 - i)]; pts = np.concatenate([a + u * (b - a) + w * (c - a) for u, w in U]); ar = np.cross(b - a, c - a); fn = np.tile(nrm(ar), (len(U), 1)); m = pts[:, 1] < 1.62; pts, fn = pts[m], fn[m]
    lo = np.array([-.45, .74, -.34], F32); n = np.array([int(.90 / passo) + 1, int(.90 / passo) + 1, int(.70 / passo) + 1]); g = np.stack(np.meshgrid(*[lo[k] + passo * np.arange(n[k]) for k in range(3)], indexing='ij'), -1).astype(F32)
    T = np.full(g.shape[:3], 9., F32)
    for e in P['tronco']: T = smin(T, elip(g, e[:3], e[3:]), .10)
    p = np.array(P['peito']); q = g.copy(); q[..., 0] = np.abs(q[..., 0]); T = smin(T, elip(q, p[:3], p[3:]), .045)
    # (the bust: the near points of its skin, its sign by their normal; and it ends where the sculpture was cut)
    fn = np.nan_to_num(fn); B = np.full(T.shape, .5, F32); perto = g[..., 1] > 1.38; d, i = cKDTree(pts).query(g[perto], k=6, distance_upper_bound=.12, workers=2); ok = np.isfinite(d[:, 0]); i = np.where(np.isfinite(d), i, 0); w = np.where(np.isfinite(d), 1 / (np.minimum(d, 1) + 5e-4) ** 2, 0); d = np.minimum(d, 1)
    s = ((g[perto][:, None] - pts[i]) * fn[i]).sum(-1); s = (s * w).sum(1) / np.maximum(w.sum(1), 1e-9); r = np.where(ok, np.where(d[:, 0] < .004, s, np.sign(s) * d[:, 0]), .12); corte = 1.415 + .050 * (g[perto][:, 0] / .155) ** 2; r = np.maximum(r, corte - g[perto][:, 1]); B[perto] = r
    D = smin(T, B, .030); D = np.where(g[..., 1] > 1.56, np.minimum(D, B), D)
    return np.ascontiguousarray(D, F32), n, lo, passo

class Pano:
    def __init__(s, quem, pac, pasta=None):
        s.quem = quem; s.P = GENTE[quem]; arq = os.path.join(pasta, f'corpo-{quem}.npz') if pasta else None; selo = repr([s.P[k] for k in ('tronco', 'peito')]) + str(os.path.getmtime(os.path.join(pac, f'assado-{quem}.npz'))); z = np.load(arq) if arq and os.path.exists(arq) else None
        if z is None or str(z['selo']) != selo:
            z = dict(zip('Gnlp', corpo(quem, pac)))
            if arq: np.savez(arq, selo=selo, **z)
        s.G, s.gn, s.g0, s.gs = z['G'], z['n'], z['l'], float(z['p']); L = lib(); L.corpo(_p(s.G), _p(s.gn.astype(np.int64)), _p(s.g0), _f(s.gs)); s.braco(0)
        s.lin = json.load(open(os.path.join(pac, f'linhas-{quem}.json')))
    def braco(s, k):
        """The arms: 0 out to the sides, 1 as they stand; the shoulder does not leave its place."""
        B = np.array(s.P['braco'], np.float64); o = np.zeros_like(B)
        for l in range(2):
            S, E, W = B[l]; lado = 1 if l else -1; alvo = [(E - S), (W - E)]; o[l, 0] = S; q = S
            for t, u in enumerate(alvo):
                c = np.linalg.norm(u); u = u / c; a0 = np.array([lado * .995, -.10, 0]); an = np.arccos(np.clip(a0 @ u, -1, 1)); w = (np.sin((1 - k) * an) * a0 + np.sin(k * an) * u) / np.sin(an); q = q + c * w; o[l, t + 1] = q
        s.B = np.ascontiguousarray(o, F32); lib().bracos(_p(s.B), _p(np.array(s.P['r'], F32)))
    def dist(s, p):
        p = np.ascontiguousarray(p, F32); d = np.zeros(len(p), F32); g = np.zeros((len(p), 3), F32); lib().distancia(_p(p), _l(len(p)), _p(d), _p(g)); return d, g

    # ---------------- the settling ----------------
    def cai(s, fina=2, ver=None, de=None):
        """de: a cloth already settled at the coarse step (x, its step), to be made finer only."""
        P = s.P; sp = P['passo']; W = int(round(P['larg'] / sp)); W += 1 - W % 2; H = int(round(P['desce'] / sp)) + 1; r = np.random.default_rng(P['semente'])
        i, j = np.meshgrid(np.arange(W), np.arange(H)); X = (i - W // 2) * sp; x = np.zeros((2, H, W, 3), F32)
        g = P['fenda']; perto = np.hypot(np.maximum(g - np.abs(X), 0), j * sp); perto = np.minimum(perto, np.where(j * sp > P['manga'], P['larg'] / 2 - np.abs(X), np.hypot(P['larg'] / 2 - np.abs(X), P['manga'] - j * sp)))  # (how far the nearest seam is: a tent, open at the neck and at the sleeves)
        for l in range(2): x[l, ..., 0] = X; x[l, ..., 1] = 1.575 - j * sp; x[l, ..., 2] = -.02 + (.165 if l == 0 else -.165) * np.clip(perto / .085, 0, 1) ** .7
        x += r.normal(0, .0006, x.shape); v = np.zeros_like(x); s.t0 = time.time()
        quadros = [('costura', .5), ('cai', .6), ('braco', 1.5), ('assenta', .6), ('cinto', .9), ('puxa', .7), ('fim', 1.6)]; fase = {}; t = 0
        for n, d in quadros: fase[n] = (t, t + d); t += d
        s.sp, s.W, s.H = sp, W, H
        if de is None: x = s.anda(x, v, fase, 0, t, ver=ver, fps=60, sub=14)
        else: x, s.sp = de; _, s.H, s.W, _ = x.shape
        for e in range(fina):
            x = np.stack([np.stack([ndi.zoom(x[l, ..., k], ((2 * s.H - 1) / s.H, (2 * s.W - 1) / s.W), order=3, mode='nearest', grid_mode=False) for k in range(3)], -1) for l in range(2)]).astype(F32); s.sp /= 2; s.W = 2 * s.W - 1; s.H = 2 * s.H - 1; v = np.zeros_like(x)
            x = s.anda(x, v, fase, t, t + (.9 if e == 0 else .4), ver=ver, fps=60, sub=(26 if e == 0 else 44)); t += .9 if e == 0 else .4
        return x
    def anda(s, x, v, fase, t0, t1, ver, fps, sub):
        P = s.P; W, H, sp = s.W, s.H, s.sp; x = np.ascontiguousarray(x, F32); v = np.ascontiguousarray(v, F32); h = 1 / fps / sub; k = lambda n, t: float(np.clip((t - fase[n][0]) / (fase[n][1] - fase[n][0]), 0, 1)); suave = lambda u: u * u * (3 - 2 * u)
        atr = np.ones((2, H, W), F32) + 5 * (sst(P['fenda'] - .03, P['fenda'], np.abs((np.arange(W) - W // 2) * sp)) * sst(P['fenda'] + .15, P['fenda'] + .08, np.abs((np.arange(W) - W // 2) * sp)))[None, None] * np.exp(-(np.arange(H) * sp / .045) ** 2)[None, :, None]; atr = np.ascontiguousarray(atr, F32)  # (the top of the shoulder holds the cloth: hence the arcs of the neck, which would be pulled straight)
        pes = np.ones((2, H, W), F32); pes[0] += P['bainha'] * (np.exp(-(np.arange(H) * sp / .018) ** 2)[:, None] * (np.abs(np.arange(W) - W // 2) * sp < P['fenda'])); pes = np.ascontiguousarray(pes, F32)
        LT = np.zeros((2 * H * W, 2), F32); J = np.arange(H) * sp; Xc = (np.arange(W) - W // 2) * sp; dur = np.ones((2, H, W), F32); gol = P['fenda']; dur[:, :, :] *= (1 + 1.2 * np.exp(-(J[:, None] / .014) ** 2) * (np.abs(Xc) < gol + .02)[None, :]); dur[:, :, :] *= 1 + 2 * np.exp(-((P['larg'] / 2 - np.abs(Xc)) / .010) ** 2)[None, None, :]
        pesc = int(round(gol / sp)); manga = int(round(P['manga'] / sp)); mx = np.array([1, 0, 0]); inf = np.zeros(3, F32); nf = int(round((t1 - t0) * fps))
        # (the hands that dress: the cloth drawn together on each shoulder in two or three tubes and laid on its slope — from there they run down the
        # chest and the back, and the front of the neck has cloth to spare, and falls in arcs)
        gx, gz = P['gola']; pin = []; mao = []; solto = []; forca = []; y = np.linspace(1.62, 1.40, 260)
        for l_, (n_, L_, A_) in enumerate(P['tubos']):
            sinal = 2 * l_ - 1; h_ = np.linspace(0, n_ * L_, 400); px = sinal * (gx + h_); pz = gz - .06 * h_; d, _ = s.dist(np.stack([np.repeat(px, 260), np.tile(y, 400), np.repeat(pz, 260)], 1)); py = ndi.gaussian_filter1d(y[np.argmax(d.reshape(400, 260) < .0055, 1)], 8, mode='nearest') + A_ * (1 - np.cos(2 * np.pi * h_ / L_)) * (1 - .35 * h_ / h_[-1])
            c_ = np.concatenate([[0], np.cumsum(np.hypot(np.hypot(np.diff(px), np.diff(py)), np.diff(pz)))])
            for a in range(0, int(c_[-1] / sp) + 1):
                m_ = [np.interp(a * sp, c_, k_) for k_ in (px, py, pz)]
                for l in range(2): pin.append(W // 2 + sinal * (pesc + a) + l * H * W); mao.append(m_); solto.append([sinal * (gol + a * sp), 1.575, -.02]); forca.append(1 - .72 * a * sp / c_[-1])  # (held firm at the neck, less and less towards the arm: nothing pulls on one stitch)
            # (and beside the neck the front drawn up in one or two folds, one under the other: between the two shoulders each of them hangs in an arc below the neck's own)
            for m, (dj, dz) in enumerate(P['arcos'][l_]):
                j0 = P['arcos'][l_][m - 1] if m else (0, 0)
                for a in range(0, max(2, int(round(.016 / sp)))):
                    pX = sinal * (gx + .004 + a * sp * .8); zz = gz + dz - .06 * a * sp; dd, _ = s.dist(np.stack([np.full(260, pX), y, np.full(260, zz)], 1)); yy = y[np.argmax(dd < .0055)]; zm = gz + (dz + j0[1]) / 2; alto = np.sqrt(max((dj - j0[0]) ** 2 - (dz - j0[1]) ** 2, 1e-6)) / 2 * .8
                    dd, _ = s.dist(np.stack([np.full(260, pX), y, np.full(260, zm)], 1)); ym = y[np.argmax(dd < .0055)] + alto
                    for jj, alvo, fo in ((dj, [pX, yy, zz], .45), ((dj + j0[0]) / 2, [pX, ym, zm + .006], .25)): pin.append(W // 2 + sinal * (pesc + a) + int(round(jj / sp)) * W); mao.append(alvo); solto.append([sinal * (gol + a * sp), 1.565 - .5 * jj, .7 * jj]); forca.append(fo)
        # (and the nape: the edge behind laid round the root of the neck, the thread drawn in to what that way measures)
        th = np.linspace(-np.pi / 2, np.pi / 2, 300); px = gx * np.sin(th); pz = gz - P['atras'] * np.cos(th); d, _ = s.dist(np.stack([np.repeat(px, 260), np.tile(y, 300), np.repeat(pz, 260)], 1)); py = ndi.gaussian_filter1d(y[np.argmax(d.reshape(300, 260) < .0055, 1)], 10, mode='nearest'); c_ = np.concatenate([[0], np.cumsum(np.hypot(np.hypot(np.diff(px), np.diff(py)), np.diff(pz)))]); nuca = 1 - c_[-1] / (2 * pesc * sp)
        for a in range(-pesc + 1, pesc): u_ = (a / pesc + 1) / 2 * c_[-1]; pin.append(W // 2 + a + H * W); mao.append([np.interp(u_, c_, k_) for k_ in (px, py, pz)]); solto.append([a * sp, 1.575, -.10]); forca.append(.5)
        enc = np.ones((2, H, W), F32); enc[1] -= nuca * (sst(gol + .03, gol - .03, np.abs(Xc))[None] * np.exp(-(J[:, None] / .10) ** 2)); enc = np.ascontiguousarray(enc, F32)
        pin = np.array(pin, np.int32); mao = np.array(mao); solto = np.array(solto); pos = np.zeros((len(pin), 4), F32); forca = 1 - (1 - np.minimum(np.array(forca), .97)) ** min(1, sp / .012)
        for q in range(nf):
            t = t0 + q / fps; kb = suave(k('braco', t)); s.braco(kb); ka = suave(k('cai', t)); kc = suave(k('cinto', t)); kp = suave(k('puxa', t)); fim = k('fim', t)
            pos[:, :3] = ka * mao + (1 - ka) * solto; pos[:, 3] = forca if t > .3 else .1
            K = np.array([h, 9.81 * (0.15 if t < fase['costura'][1] else 1), 2.2 if fim < .35 else 6., P['peso'], 420., 38., P['dobra'], .0050, P.get('atrito', .55), max(.0042, sp * .95), P['cinto'] - P['bojo'] * (1 - kp), .22 - (.22 - P.get('aperto', .015)) * kc if kc > 0 else 9, max(.007, sp * .7), -.10, .5 if kc > .97 else 0, P['bojo'] / (fase['puxa'][1] - fase['puxa'][0]) if 0 < kp < 1 else 0, 2.5, .25, .25, P.get('quente', .72)], F32)
            lib().passo(_l(W), _l(H), _f(sp), _p(x), _p(v), _l(sub), _p(K), _p(np.ascontiguousarray(dur)), _p(enc), _p(atr), _p(pes), _p(LT), _p(pin), _p(pos), _l(len(pin)), _l(manga), _l(pesc), _p(inf))
            if q % 30 == 29 or q == nf - 1: print(f'  {s.quem} {W}x{H} t={t:.2f} estica {inf[0]*100:.2f} % (pior {inf[1]*100:.1f} %) anda {inf[2]*1000:.0f} mm/s  {time.time()-s.t0:.0f} s', flush=True)
            s.v = v
            if q == nf - 12: soma = np.zeros(x.shape)
            if q >= nf - 12: soma += x / 12
            if ver and q % ver[1] == ver[1] - 1: ver[0](x, t)
        # (the mean of the last fifth of a second — it trembles, the picture does not —; and a breath without weight, so that no thread is left longer than it is)
        x = np.ascontiguousarray(soma, F32); v = np.zeros_like(x); LT[:] = 0; K[1] = 0; K[2] = 150; K[19] = 0; K[15] = 0; K[14] = .05; pos[:, 3] *= .4
        for q in range(8): lib().passo(_l(W), _l(H), _f(sp), _p(x), _p(v), _l(sub), _p(K), _p(np.ascontiguousarray(dur)), _p(enc), _p(atr), _p(pes), _p(LT), _p(pin), _p(pos), _l(len(pin)), _l(manga), _l(pesc), _p(inf))
        print(f'  {s.quem} {W}x{H} em repouso: estica {inf[0]*100:.2f} % (pior {inf[1]*100:.1f} %)  {time.time()-s.t0:.0f} s', flush=True); return s.desata(x, manga, pesc)

    def desata(s, x, manga, pesc):
        """The few stitches where two layers caught each other are let go: there, and four threads around, every thread goes back to its length."""
        x = x.astype(np.float64); sp = s.sp; H, W = s.H, s.W; est = lambda: (np.linalg.norm(np.diff(x, axis=2), axis=-1) / sp - 1, np.linalg.norm(np.diff(x, axis=1), axis=-1) / sp - 1); m = np.zeros((2, H, W), bool); a, b = est()
        m[:, :, 1:] |= a > .10; m[:, :, :-1] |= a > .10; m[:, 1:] |= b > .10; m[:, :-1] |= b > .10; w = np.stack([ndi.gaussian_filter(ndi.binary_dilation(k, iterations=5).astype(float), 1.2) for k in m]); w = np.minimum(w * 1.6, 1); lado = np.arange(H) > manga; topo = np.abs(np.arange(W) - W // 2) > pesc
        for it in range(140):
            for eixo in (2, 1):
                for par in (0, 1):
                    i0 = [slice(None)] * 3; i1 = [slice(None)] * 3; n = x.shape[eixo]; i0[eixo] = slice(par, n - 1, 2); i1[eixo] = slice(par + 1, n, 2); i0 = tuple(i0); i1 = tuple(i1); d = x[i1] - x[i0]; L = np.linalg.norm(d, axis=-1); wa, wb = w[i0], w[i1]; k = ((1 - sp / np.maximum(L, 1e-6)) * (L > sp) / np.maximum(wa + wb, 1e-3) * .9)[..., None] * d; x[i0] += k * wa[..., None]; x[i1] -= k * wb[..., None]
            for c in (0, W - 1): x[:, lado, c] = x[:, lado, c].mean(0)[None]
            x[:, 0, topo] = x[:, 0, topo].mean(0)[None]
            if it % 14 == 13: d, g = s.dist(x.reshape(-1, 3)); x += (np.maximum(.0046 - d, 0)[:, None] * g).reshape(x.shape)  # (never into the skin)
        a, b = est(); print(f'  {s.quem} desatada: {100 * (w > .5).mean():.1f} % dos pontos; estica {100 * np.abs(np.concatenate([a.ravel(), b.ravel()])).mean():.2f} %, um em mil {100 * np.quantile(np.concatenate([a.ravel(), b.ravel()]), .999):.1f} %, o pior {100 * max(a.max(), b.max()):.0f} %', flush=True); return x.astype(F32)

# ------------------------------------------------------------------ a look at the clay, without the studio ------------------------------------------------------------------
def faces(W, H, l=0):
    i = (np.arange(H - 1)[:, None] * W + np.arange(W - 1)[None]).ravel() + l * W * H; a = np.stack([i, i + W, i + 1, i + 1, i + W, i + W + 1], 1).reshape(-1, 3); return a if l == 0 else a[:, [0, 2, 1]]
def normais(x):
    """The normal of each point of the two sheets, outwards; the seams share theirs."""
    du = np.gradient(x, axis=2); dv = np.gradient(x, axis=1); n = np.cross(dv, du); n[1] *= -1; return nrm(n)
def retrato(x, pele, arq, vistas=((0, 0), (40, 0), (90, 0), (180, 0)), alto=.95, y=1.33, px=620, ao=True, sol=(-.55, .6, .55), mais=None):
    from PIL import Image
    L = lib(); _, H, W, _ = x.shape; V = [x.reshape(-1, 3)]; Fc = [faces(W, H, 0), faces(W, H, 1)]; N = [normais(x).reshape(-1, 3)]; C = [np.tile([.62, .58, .52], (2 * H * W, 1))]; b = 2 * H * W
    for (pv, pf, pn, cor) in [pele] + (mais or []): V.append(pv); Fc.append(pf + b); N.append(pn); C.append(np.tile(cor, (len(pv), 1))); b += len(pv)
    V = np.ascontiguousarray(np.concatenate(V), F32); Fc = np.ascontiguousarray(np.concatenate(Fc), np.int32); N = np.ascontiguousarray(np.concatenate(N), F32); C = np.concatenate(C); c = np.array([0, y, 0], F32)
    nd = 48; k = np.arange(nd) + .5; D = np.stack([np.cos(k * 2.39996) * np.sqrt(1 - (1 - 1.5 * k / nd) ** 2), 1 - 1.5 * k / nd, np.sin(k * 2.39996) * np.sqrt(1 - (1 - 1.5 * k / nd) ** 2)], 1).astype(F32); O = np.ones(len(V), F32); s = nrm(np.array(sol, np.float64)).astype(F32); sh = np.ones(len(V), F32)
    if ao: L.ceu(_p(V), _l(len(V)), _p(Fc), _l(len(Fc)), _p(V), _p(N), _l(len(V)), _p(D), _p((.6 + .4 * D[:, 1]).astype(F32)), _l(nd), _l(700), _p(c), _f(.62), _f(.003), _p(O))
    L.ceu(_p(V), _l(len(V)), _p(Fc), _l(len(Fc)), _p(V), _p(N), _l(len(V)), _p(np.ascontiguousarray(s[None])), _p(np.ones(1, F32)), _l(1), _l(2000), _p(c), _f(.62), _f(.0025), _p(sh)); sair = []
    for gr, tomba in vistas:
        a, t = np.radians(gr), np.radians(tomba); d = np.array([np.sin(a) * np.cos(t), np.sin(t), np.cos(a) * np.cos(t)], F32); rx, ry = px, int(px * 1.25); Z = np.zeros(rx * ry, F32); T = np.zeros(rx * ry, np.int32); S = np.zeros((len(V), 3), F32); L.vista(_p(V), _l(len(V)), _p(Fc), _l(len(Fc)), _p(d), _p(c), _f(alto), _l(rx), _l(ry), _p(Z), _p(T), _p(S))
        im = np.full((ry * rx, 3), .10); m = T >= 0; tr = Fc[T[m]]; yy, xx = np.divmod(np.where(m)[0], rx); A, B, Q = S[tr[:, 0]], S[tr[:, 1]], S[tr[:, 2]]; den = (B[:, 0] - A[:, 0]) * (Q[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (Q[:, 0] - A[:, 0]); den = np.where(np.abs(den) < 1e-9, 1, den); dx, dy = xx + .5 - A[:, 0], yy + .5 - A[:, 1]; u = (dx * (Q[:, 1] - A[:, 1]) - dy * (Q[:, 0] - A[:, 0])) / den; w = ((B[:, 0] - A[:, 0]) * dy - (B[:, 1] - A[:, 1]) * dx) / den
        ip = lambda q: q[tr[:, 0]] * (1 - u - w)[:, None] + q[tr[:, 1]] * u[:, None] + q[tr[:, 2]] * w[:, None]; n = nrm(ip(N)); vira = (n @ d) < 0; n[vira] *= -1; o = ip(O[:, None])[:, 0] * np.where(vira, .35, 1); l = np.clip(n @ s, 0, 1) * ip(sh[:, None])[:, 0] * np.where(vira, .2, 1); cor = ip(C) * (.42 * o * (.75 + .25 * n[:, 1]) + 1.0 * l)[:, None]; im[m] = cor; sair.append((np.clip(im.reshape(ry, rx, 3), 0, 1) ** .4545 * 255).astype(np.uint8))
    Image.fromarray(np.concatenate(sair, 1)).save(arq, quality=93); print('  ' + arq, flush=True)
def pele_de(quem, pac):
    z = np.load(os.path.join(pac, f'assado-{quem}.npz')); return (z['v'].astype(np.float64) / 1000 + [0, 1.7, 0], z['f'].astype(np.int32), z['n'].astype(np.float64), [.50, .36, .28])

# ------------------------------------------------------------------ the finish: from the settled cloth to what the game draws ------------------------------------------------------------------
LADO = 1024; MARG = 5  # (the picture: the front in its upper half, the back in its lower one, five points of margin round each)
class Folha:
    """The settled cloth as a picture: each point of it a place of the cloth (metres across and down), at S points a metre."""
    def __init__(s, pano, x, sp):
        P = pano.P; s.pano = pano; s.x = x; s.sp = sp; _, s.H, s.W, _ = x.shape; s.larg = (s.W - 1) * sp
        # (the hem: the thread that lies a hand below the cord)
        yj = np.array([np.median(x[:, j, :, 1]) for j in range(s.H)]); j = np.where(yj < P['cinto'] - .115)[0]; s.jf = int(j[0]) if len(j) else s.H - 1; s.desce = s.jf * sp
        s.S = min((LADO / 2 - 2 * MARG) / s.desce, (LADO - 2 * MARG) / s.larg); s.nc = int(s.larg * s.S) + 1; s.nl = int(s.desce * s.S) + 1
    def lugar(s, l, X, J, ordem=3):
        """The place in the world of points of the cloth: X across from the middle, J down from the shoulder. Past an edge it goes on straight."""
        ci = (np.asarray(X) + s.larg / 2) / s.sp; cj = np.asarray(J) / s.sp; a = np.clip(ci, 0, s.W - 1); b = np.clip(cj, 0, s.H - 1); f = lambda a, b: np.stack([ndi.map_coordinates(s.x[l, ..., k], [b, a], order=ordem, mode='nearest') for k in range(3)], -1); p = f(a, b)
        fora = (a != ci) | (b != cj)
        if fora.any(): a2 = np.where(ci > s.W - 1, s.W - 2, np.where(ci < 0, 1, a)); b2 = np.where(cj > s.H - 1, s.H - 2, np.where(cj < 0, 1, b)); p = p + (f(a, b) - f(a2, b)) * np.abs(ci - a)[..., None] + (f(a, b) - f(a, b2)) * np.abs(cj - b)[..., None]
        return p
    def uv(s, l, X, J): return np.stack([(MARG + (np.asarray(X) + s.larg / 2) * s.S) / LADO, (MARG + l * LADO / 2 + np.asarray(J) * s.S) / LADO], -1)
    def quadro(s, l):
        """The cloth's place of each point of the half l of the picture."""
        c = (np.arange(LADO) + .5 - MARG) / s.S - s.larg / 2; r = (np.arange(LADO // 2) + .5 - MARG) / s.S; return np.meshgrid(c, r)

def poe(D, X, J, pts, tri):
    """Which triangle each place falls in, and where in it."""
    t = D.find_simplex(np.stack([X, J], -1)); T = D.transform[t]; b = np.einsum('nij,nj->ni', T[:, :2], np.stack([X, J], -1) - T[:, 2]); return t, np.concatenate([b, 1 - b.sum(1, keepdims=True)], 1)

def leve(F, alvo, peso):
    """Few triangles where the cloth is flat and many where it folds: points put in one by one where the light cloth is farthest from the true one; the seams' points are the same in the two sheets."""
    from scipy.spatial import Delaunay
    P = F.pano.P; g = P['fenda']; M = F.larg / 2; k = (alvo / 6200) ** -.5
    linha = lambda a, b, e: np.linspace(a, b, max(2, int(round((b - a) / (e * k))) + 1))
    topo = np.unique(np.round(np.concatenate([linha(-M, -g, .022), linha(-g, g, .0125), linha(g, M, .022)]), 5)); lado = np.unique(np.round(np.concatenate([linha(0, P['manga'], .020), linha(P['manga'], F.desce, .024)]), 5)); base = linha(-M, M, .0135)
    B = np.concatenate([np.stack([topo, 0 * topo], 1)] + [np.stack([0 * lado[1:-1] + e, lado[1:-1]], 1) for e in (-M, M)] + [np.stack([base, 0 * base + F.desce], 1)]); saida = []
    cx = np.linspace(-M, M, int(F.larg / .0055)); cj = np.linspace(0, F.desce, int(F.desce / .0055)); CX, CJ = [a.ravel() for a in np.meshgrid(cx[1:-1], cj[1:-1])]
    for l in range(2):
        A = F.lugar(l, CX, CJ, 1); w = peso(l, CX, CJ); rr = np.random.default_rng(3 + l); pts = np.concatenate([B, np.stack([rr.uniform(-M, M, 60), rr.uniform(.02, F.desce - .02, 60)], 1)]); n = int(alvo * (.56 if l == 0 else .44) / 2 + len(B) / 2)
        while len(pts) < n:
            D = Delaunay(pts); t, b = poe(D, CX, CJ, pts, None); V = F.lugar(l, pts[:, 0], pts[:, 1], 1); e = np.linalg.norm(A - (V[D.simplices[t]] * b[..., None]).sum(1), axis=1) * w; o = np.argsort(-e); _, i = np.unique(t[o], return_index=True); c = o[np.sort(i)]; q = min(n - len(pts), max(8, int(len(pts) * .15)), len(c)); pts = np.concatenate([pts, np.stack([CX[c[:q]], CJ[c[:q]]], 1)])
        D = Delaunay(pts); T = D.simplices.copy(); V = F.lugar(l, pts[:, 0], pts[:, 1], 1)
        # (each inner edge turned if its other way lies nearer to the cloth)
        for _ in range(4):
            E = {}; mexe = 0
            for t in range(len(T)):
                for a in range(3): E.setdefault((min(T[t][a], T[t][a - 2]), max(T[t][a], T[t][a - 2])), []).append(t)
            preso = set(); par = [(k, v) for k, v in E.items() if len(v) == 2]; K = np.array([k for k, _ in par]); O = np.array([[[z for z in T[t] if z not in k][0] for t in v] for k, v in par]); er = lambda Q: np.linalg.norm(F.lugar(l, pts[Q].mean(1)[:, 0], pts[Q].mean(1)[:, 1], 1) - V[Q].mean(1), axis=1) + .02 * np.linalg.norm(V[Q[:, 0]] - V[Q[:, 1]], axis=1); gan = er(K) - er(O)
            for q in np.argsort(-gan):
                if gan[q] <= 1e-5: break
                a, b = K[q]; c, d = O[q]; t0, t1 = par[q][1]
                if t0 in preso or t1 in preso: continue
                s2 = lambda i, j, m: (pts[j][0] - pts[i][0]) * (pts[m][1] - pts[i][1]) - (pts[j][1] - pts[i][1]) * (pts[m][0] - pts[i][0]); s1, s3 = s2(c, d, a), s2(c, d, b); 
                if s1 * s3 > -1e-9 or min(abs(s1), abs(s3)) < 6e-6: continue
                T[t0] = [c, d, a]; T[t1] = [c, d, b]; preso |= {t0, t1}; mexe += 1
            if not mexe: break
        ar = (pts[T[:, 1], 0] - pts[T[:, 0], 0]) * (pts[T[:, 2], 1] - pts[T[:, 0], 1]) - (pts[T[:, 1], 1] - pts[T[:, 0], 1]) * (pts[T[:, 2], 0] - pts[T[:, 0], 0]); T = T[np.abs(ar) > 1e-9]; ar = ar[np.abs(ar) > 1e-9]; vira = (ar > 0) if l == 0 else (ar < 0); T[vira] = T[vira][:, ::-1]; saida.append((pts, T))
    return saida

b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def figura(a, q=None):
    from PIL import Image
    f = io.BytesIO(); im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im.save(f, 'PNG', optimize=True) if q is None else im.save(f, 'JPEG', quality=q, subsampling=0); return ('data:image/png;base64,' if q is None else 'data:image/jpeg;base64,') + base64.b64encode(f.getvalue()).decode()
def liso(r, L, lado, per=0):
    """A quiet field of chance, L points wide its hills, 0 in the middle and about 1 its swing."""
    a = ndi.gaussian_filter(r.normal(size=(lado, lado)), L, mode='wrap'); return a / a.std()

def abre(x, sp, g):
    """Beside the end of the neck's slit the front cloth turned under itself from its very edge: on the top of the shoulder one looked up into the fold, a black notch under a black band. There it opens, and is a fold again a hand down.
    x: the two sheets (2, down, across, 3); g: half the slit. Gives the front one."""
    H, W = x.shape[1:3]; J = np.arange(H) * sp; X = (np.arange(W) - (W - 1) / 2) * sp; w = (sst(0, .018, J) * sst(.150, .080, J))[:, None] * sst(-.046, -.020, np.abs(X) - g) * sst(.068, .040, np.abs(X) - g); y = x[0].astype(np.float64); m = (x[0, 0] + x[1, 0]) / 2
    for s in (-1, 1):
        if np.linalg.norm(m[np.argmin(np.abs(X * s - g + .053))] - m[np.argmin(np.abs(X * s - g))]) < .0265: w = w * (X * s < 0)   # (there the neck hangs open, off the shoulder: it is as it fell)
    for _ in range(3): y = y + (np.stack([ndi.gaussian_filter(y[..., c], (.007 / sp, .013 / sp), mode='nearest') for c in range(3)], -1) - y) * w[..., None]
    return y


def alisa(pano, x, sp):
    """The small dents where the cloth was held off the skin, under the yoke, are smoothed (a fold, which is more, stays); then it is put off the skin again, softly."""
    y = x.astype(np.float64).copy(); y[0] = abre(y, sp, pano.P['fenda']); H = y.shape[1]; J = np.arange(H) * sp; mg = pano.P['manga']; pano.braco(1); so = lambda a, k: np.stack([ndi.gaussian_filter(a[..., c], k, mode='nearest') for c in range(3)], -1)
    for l, k, lim, a in ((0, .55, .0028, .03), (1, 1.0, .0085, .012)):
        w = (np.clip((mg * 1.5 - J) / (mg * .5), 0, 1) * np.clip((J - a) / .025, 0, 1))[:, None, None] * k
        for _ in range(4): d = so(y[l], .009 / sp) - y[l]; d[:, 0] = 0; d[:, -1] = 0; y[l] += d * w * np.exp(-((d ** 2).sum(-1, keepdims=True)) / lim ** 2)
    for _ in range(8):
        d, g = pano.dist(y.reshape(-1, 3)); p = (np.maximum(.0042 - d, 0)[:, None] * g).reshape(y.shape); p = np.stack([so(p[l], 1.3) for l in (0, 1)]); m = (p[0, 0] + p[1, 0]) / 2; p[:, 0] = m; y += p * 1.3
    return y

def fecha(pos, nor, uv, bor, idx, d, pele):
    """The shoulder's seam goes on to where the neck begins: past the end of the slit the two edges stood three to five centimetres apart, and one looked into the tunic through a black wedge. The last inch and a half is sewn, on the skin's own round,
    and the cloth beside it follows, less and less, a palm down. d: S, larg, marg, lado, fenda; pele: its points and their ways out."""
    X = (uv[:, 0] * d['lado'] - d['marg']) / d['S'] - d['larg'] / 2; tr = uv[:, 1] >= .5; J = (uv[:, 1] * d['lado'] - d['marg'] - tr * d['lado'] / 2) / d['S']; g = d['fenda']; anda = np.zeros_like(pos); arv = cKDTree(pele[0]); sew = np.zeros(len(pos), bool)
    fn = lambda P: (lambda c: nrm(np.stack([np.bincount(idx.ravel(), np.repeat(c[:, k], 3), len(P)) for k in range(3)], 1)))(np.cross(P[idx[:, 1]] - P[idx[:, 0]], P[idx[:, 2]] - P[idx[:, 0]]))
    for s in (-1, 1):
        a, b = [np.where((bor == 0) & (tr == l) & (np.abs(J) < 1e-3) & (X * s > g - .062) & (X * s < g + .004))[0] for l in (False, True)]; a, b = a[np.argsort(X[a] * s)], b[np.argsort(X[b] * s)]
        if len(a) < 2 or len(a) != len(b): continue
        xs = X[a] * s; m = (pos[a] + pos[b]) / 2
        if np.linalg.norm(m[0] - m[-1]) < .5 * (xs[-1] - xs[0]): continue   # (there the neck hangs open, off the shoulder, and shows skin: nothing to sew)
        _, i = arv.query(m); alto = ((m - pele[0][i]) * pele[1][i]).sum(1); m = m + np.maximum(.0062 - alto, 0)[:, None] * pele[1][i]; k = sst(g - .052, g - .017, xs)[:, None]   # (whole for the last centimetre and a half, and let go little by little)
        for l, e in ((False, a), (True, b)):
            D = (m - pos[e]) * k; w = (bor < 1.5) & (tr == l) & (X * s > xs[0]) & (X * s < g + .030) & (J < .085); q = np.where(w)[0]; anda[q] = np.stack([np.interp(X[q] * s, np.r_[xs, g + .030], np.r_[D[:, c], 0]) for c in range(3)], 1) * (sst(.085, .004, J[q]) ** 1.2)[:, None]; sew[e[k[:, 0] > .99]] = True
    n0 = fn(pos); novo = pos + anda; i = np.where((np.linalg.norm(anda, axis=1) > 2e-5) & (bor < .5))[0]
    if len(i): _, k = arv.query(novo[i]); alto = ((novo[i] - pele[0][k]) * pele[1][k]).sum(1); novo[i] += np.maximum(np.minimum(.0055, ((pos[i] - pele[0][k]) * pele[1][k]).sum(1)) - alto, 0)[:, None] * pele[1][k]   # (and never nearer the skin than it was, or than five millimetres)
    n1 = fn(novo); m = (np.linalg.norm(anda, axis=1) > 2e-5); toca = np.zeros(len(pos), bool); toca[idx[m[idx].any(1)]] = True; n = nor.copy(); f = toca & (bor < .5); n[f] = nrm(nor[f] + n1[f] - n0[f]); r = toca & (bor > .5) & (bor < 1.5); n[r] = nrm(nor[r] + (n1[r] - n0[r]) * .5)
    if sew.any(): par = {}; [par.setdefault((round(float(abs(X[i])), 4), X[i] > 0), []).append(i) for i in np.where(sew)[0]]; [n.__setitem__(v, nrm(n[v].sum(0))) for v in par.values() if len(v) > 1]
    return novo, n


def veste(pano, x, sp, pac, pasta, niveis=(5450, 2300, 760)):
    x = alisa(pano, x, sp); P = pano.P; q = pano.quem; F = Folha(pano, x, sp); L = lib(); r = np.random.default_rng(P['semente'] + 5); LM = LADO // 2; t0 = time.time()
    # ---- the true cloth, point by point of the picture: its place, its way out, its crests and hollows
    X, J = F.quadro(0); Q = np.stack([F.lugar(l, X, J) for l in range(2)]); px = 1 / F.S
    for l in range(2):
        for k in range(3): Q[l, ..., k] = ndi.gaussian_filter(Q[l, ..., k], .0011 / px)
    def normal(Q):
        n = np.stack([np.cross(np.gradient(Q[l], axis=0), np.gradient(Q[l], axis=1)) * (1 if l == 0 else -1) for l in range(2)]); return nrm(n)
    larga = np.stack([np.stack([ndi.gaussian_filter(Q[l, ..., k], .010 / px, truncate=3) for k in range(3)], -1) for l in range(2)]); N0 = normal(Q); crista = ((Q - larga) * N0).sum(-1) / .010  # (+ on a crest, - in a hollow, about a unit a sharp fold)
    vinco = P.get('vinco', .0)
    if vinco: Q = Q + N0 * (np.tanh(crista * 1.2) * .010 * vinco)[..., None]
    N = normal(Q)
    # ---- the sky it sees, past its own folds, the body and the head
    e = 3; g = Q[:, ::e, ::e]; dentro = (np.abs(X[::e, ::e]) <= F.larg / 2 + px) & (J[::e, ::e] <= F.desce + px); gh, gw = dentro.shape; pv, pf, pn, _ = pele_de(q, pac); V = np.concatenate([g.reshape(-1, 3), pv]); fs = [faces(gw, gh, l) for l in range(2)]; ok = np.concatenate([dentro.ravel()] * 2); fs = np.concatenate(fs); fs = fs[ok[fs].all(1)]; Fc = np.concatenate([fs, pf + 2 * gh * gw])
    # (the trunk under it, so that no light comes through from the other side)
    from skimage.measure import marching_cubes
    G2 = pano.G[::2, ::2, ::2]; mv, mf, _, _ = marching_cubes(G2, -.004); mv = mv * pano.gs * 2 + pano.g0; mv = mv.astype(F32); Fc = np.concatenate([Fc, mf + len(V)]); V = np.concatenate([V, mv]); V = np.ascontiguousarray(V, F32); Fc = np.ascontiguousarray(Fc, np.int32)
    nd = 144; k = np.arange(nd) + .5; y = 1 - 1.7 * k / nd; a = np.sqrt(1 - y * y); D = np.ascontiguousarray(np.stack([np.cos(k * 2.399963) * a, y, np.sin(k * 2.399963) * a], 1), F32); Pt = np.ascontiguousarray(Q[:, 1::2, 1::2].reshape(-1, 3), F32); Nt = np.ascontiguousarray(N[:, 1::2, 1::2].reshape(-1, 3), F32); O = np.zeros(len(Pt), F32); c = np.array([0, 1.32, 0], F32)
    L.ceu(_p(V), _l(len(V)), _p(Fc), _l(len(Fc)), _p(Pt), _p(Nt), _l(len(Pt)), _p(D), _p((.65 + .35 * D[:, 1]).astype(F32)), _l(nd), _l(1100), _p(c), _f(.60), _f(.0022), _p(O)); O = O.reshape(2, LM // 2, LADO // 2); ceu = np.stack([np.clip(ndi.zoom(ndi.gaussian_filter(O[l], .7), 2, order=1), 0, 1) for l in range(2)]); print(f'  {q}: o céu {time.time()-t0:.0f} s', flush=True)
    # ---- the light meshes, their edges rolled, the cord
    NL = normal(larga); T0 = np.stack([np.gradient(larga[l], axis=1) for l in range(2)])
    amostra = lambda A, l, x_, j_: np.stack([ndi.map_coordinates(A[l, ..., k], [MARG + np.asarray(j_) * F.S - .5, MARG + (np.asarray(x_) + F.larg / 2) * F.S - .5], order=1, mode='nearest') for k in range(3)], -1)
    peso = lambda l, x_, j_: (1.35 if l == 0 else .8) * (1 + .5 * np.exp(-((j_ - .06) / .10) ** 2) * (np.abs(x_) < .30)) * (1 - .35 * sst(P['desce'] * .62, P['desce'] * .8, j_))
    saida = []; g_ = P['fenda']; M = F.larg / 2; fio = cinto(F, Q, X, J)
    for ni, alvo in enumerate(niveis):
        folhas = leve(F, alvo, peso); pos = []; nor = []; tan = []; uv = []; bor = []; idx = []; base = 0; mapa = []
        for l, (pts, T) in enumerate(folhas):
            x_, j_ = pts.T; n = nrm(amostra(NL, l, x_, j_)); t = amostra(T0, l, x_, j_); mapa.append({(round(a, 5), round(b, 5)): i + base for i, (a, b) in enumerate(pts)}); pos.append(amostra(Q, l, x_, j_) if ni < 2 else amostra(larga, l, x_, j_) * .5 + amostra(Q, l, x_, j_) * .5); nor.append(n); tan.append(t); uv.append(F.uv(l, x_, j_)); bor.append(np.zeros(len(pts))); idx.append(T + base); base += len(pts)
        pos, nor, tan, uv, bor = [np.concatenate(a) for a in (pos, nor, tan, uv, bor)]
        # (the seams: one point of the world and one way out for the two cloths)
        for kx, i in mapa[0].items():
            o = mapa[1].get(kx)
            if o is not None and ((kx[1] == 0 and abs(kx[0]) >= g_ - 1e-4) or (abs(abs(kx[0]) - M) < 1e-4 and kx[1] >= P['manga'] - 1e-4)): pos[i] = pos[o] = (pos[i] + pos[o]) / 2; nor[i] = nor[o] = nrm(nor[i] + nor[o])
        acha = lambda l, f, ordem: sorted([(ordem(k), i, k) for k, i in mapa[l].items() if f(k)], key=lambda a: a[0])
        voltas = [(acha(0, lambda k: k[1] == 0 and abs(k[0]) <= g_ + 1e-4, lambda k: k[0]), acha(1, lambda k: k[1] == 0 and abs(k[0]) <= g_ + 1e-4, lambda k: -k[0]), (0, 1), .026)]
        for s_ in (-1, 1): voltas.append((acha(0, lambda k: abs(k[0] - s_ * M) < 1e-4 and k[1] <= P['manga'] + 1e-4, lambda k: s_ * k[1]), acha(1, lambda k: abs(k[0] - s_ * M) < 1e-4 and k[1] <= P['manga'] + 1e-4, lambda k: -s_ * k[1]), (-s_, 0), .030))
        voltas.append((acha(0, lambda k: abs(k[1] - F.desce) < 1e-4, lambda k: -k[0]), acha(1, lambda k: abs(k[1] - F.desce) < 1e-4, lambda k: k[0]), (0, -1), .020))
        extra = []; R = P.get('beira', .0017)
        for v0, v1, (dx, dj), fundo in voltas:
            anel = [(0, a) for a in v0] + [(1, a) for a in v1]; ids = np.array([a[1][1] for a in anel]); m = len(ids); kk = np.array([a[1][2] for a in anel]); ls = np.array([a[0] for a in anel]); p = pos[ids]; n = nor[ids]
            den = np.zeros_like(p); fun = np.zeros_like(p); nf = np.zeros_like(p)
            for l in range(2): w = ls == l; den[w] = amostra(Q, l, kk[w, 0] + dx * .008, kk[w, 1] + dj * .008); fun[w] = amostra(Q, l, kk[w, 0] + dx * fundo, kk[w, 1] + dj * fundo); nf[w] = nrm(amostra(NL, l, kk[w, 0] + dx * fundo, kk[w, 1] + dj * fundo))
            e_ = p - den; e_ = nrm(e_ - (e_ * n).sum(1, keepdims=True) * n); cc = p - n * R
            # (round the neck the turned-in band follows the cloth it is sewn to: in one flat strip an inch wide the cloth's own swellings came through it, in hooked marks that looked like letters)
            meio = []
            for f_ in (.22, .45, .72) if dj == 1 else ():
                pm = np.zeros_like(p); nm_ = np.zeros_like(p)
                for l in range(2): w = ls == l; pm[w] = amostra(Q, l, kk[w, 0], kk[w, 1] + fundo * f_); nm_[w] = nrm(amostra(NL, l, kk[w, 0], kk[w, 1] + fundo * f_))
                meio.append((pm - nm_ * (2 * R + .0006), -nm_, f_))
            perfil = [(p, n, 0), (cc + R * (.707 * n + .707 * e_), nrm(.7 * n + .7 * e_), 0), (cc + R * (-.707 * n + .707 * e_), nrm(-.7 * n + .7 * e_), 0), (cc - R * n, -n, 0), *meio, (fun - nf * (2 * R + .0006), -nf, 1)] if ni == 0 else [(p, n, 0), (cc + R * e_, e_, 0), *meio, (fun - nf * (2 * R + .001), -nf, 1)] if ni == 1 else []
            if not perfil: continue
            b = base + sum(len(a[0]) for a in extra); k_ = len(perfil); tt = nrm(np.roll(p, -1, 0) - np.roll(p, 1, 0))
            for pp, nn, f_ in perfil: extra.append((pp, nn, tt, uv[ids] + (np.array([dx, dj]) * f_ * fundo * F.S / LADO)[None], np.full(m, 1.0)))
            for w in range(k_ - 1):
                i = np.arange(m); o = (i + 1) % m; a, b1, c1, d1 = b + w * m + i, b + w * m + o, b + (w + 1) * m + i, b + (w + 1) * m + o; f_ = np.concatenate([np.stack([a, b1, d1], 1), np.stack([a, d1, c1], 1)]); 
                A = np.concatenate([perfil[w][0], perfil[w + 1][0]]); loc = f_ - (b + w * m); cr = np.cross(A[loc[:, 1]] - A[loc[:, 0]], A[loc[:, 2]] - A[loc[:, 0]]); nm = np.concatenate([perfil[w][1], perfil[w + 1][1]])[loc].sum(1)
                if np.median((nrm(cr) * nrm(nm)).sum(1)) < 0: f_ = f_[:, ::-1]
                idx.append(f_)
        if extra:
            for a, b in zip(range(5), range(5)): pass
            pos = np.concatenate([pos] + [a[0] for a in extra]); nor = np.concatenate([nor] + [a[1] for a in extra]); tan = np.concatenate([tan] + [a[2] for a in extra]); uv = np.concatenate([uv] + [a[3] for a in extra]); bor = np.concatenate([bor] + [a[4] for a in extra]); base = len(pos)
        if fio and ni < 2:
            for a in fio(ni): pos = np.concatenate([pos, a[0]]); nor = np.concatenate([nor, a[1]]); tan = np.concatenate([tan, a[2]]); uv = np.concatenate([uv, a[3]]); bor = np.concatenate([bor, np.full(len(a[0]), 2.0)]); idx.append(a[4] + base); base = len(pos)
        nor = nrm(nor); pos, nor = fecha(pos, nor, uv, bor, np.concatenate(idx).astype(np.int64), dict(S=F.S, larg=F.larg, marg=MARG, lado=LADO, fenda=g_), (pv, pn)); tan = nrm(tan - (tan * nor).sum(1, keepdims=True) * nor); w4 = np.where(uv[:, 1] < .5, -1., 1.); w4[bor > 1.5] = 1; idx = np.concatenate(idx).astype(np.int64); saida.append(dict(pos=pos, nor=nor, tan=np.concatenate([tan, w4[:, None]], 1), uv=uv, bor=bor, idx=idx)); print(f'  {q}: nível {ni}: {len(idx)} triângulos, {len(pos)} pontos  {time.time()-t0:.0f} s', flush=True)
    # ---- the relief: what the true cloth has and the light mesh of the near level has not, in the mesh's own frame
    A = saida[0]; rel = np.zeros((LADO, LADO, 3)); rel[..., :2] = .5; rel[..., 2] = 1; folga = 0
    f0 = A['idx'][(A['bor'][A['idx']] == 0).all(1)]; f0 = f0[np.ptp(A['uv'][f0][..., 1], axis=1) < .45]; ut = A['uv'][f0]; dono = np.full(LADO * LADO, -1, np.int32); S3 = np.ascontiguousarray(np.concatenate([A['uv'] * LADO, np.zeros((len(A['uv']), 1))], 1), F32); Zb = np.zeros(LADO * LADO, F32); fd = np.ascontiguousarray(f0, np.int32); L.triangulos(_p(S3), _p(fd), _l(len(fd)), _l(LADO), _l(LADO), _p(Zb), _p(dono))
    dono = dono.reshape(LADO, LADO); falta = dono < 0; i2 = ndi.distance_transform_edt(falta, return_distances=False, return_indices=True); dono = dono[i2[0], i2[1]]; tr = f0[dono]; yy, xx = np.mgrid[0:LADO, 0:LADO]; a, b, c = [A['uv'][tr[..., k]] * LADO for k in range(3)]; den = (b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0]); den = np.where(np.abs(den) < 1e-6, 1e-6, den); dx, dy = xx + .5 - a[..., 0], yy + .5 - a[..., 1]; u = (dx * (c[..., 1] - a[..., 1]) - dy * (c[..., 0] - a[..., 0])) / den; v = ((b[..., 0] - a[..., 0]) * dy - (b[..., 1] - a[..., 1]) * dx) / den; u, v = np.clip(u, 0, 1), np.clip(v, 0, 1)
    ip = lambda q_: q_[tr[..., 0]] * (1 - u - v)[..., None] + q_[tr[..., 1]] * u[..., None] + q_[tr[..., 2]] * v[..., None]; n_ = nrm(ip(A['nor'])); t_ = nrm(ip(A['tan'][:, :3])); s_ = np.where(yy < LM, -1., 1.)[..., None]; b_ = nrm(ip(np.cross(A['nor'], A['tan'][:, :3]) * A['tan'][:, 3:])); M3 = np.stack([t_, b_, n_], -1); alvo = N.reshape(LADO, LADO, 3); w = np.linalg.solve(M3, alvo[..., None])[..., 0]; w = nrm(w); w[..., 2] = np.maximum(w[..., 2], .15); w = nrm(w); rel[..., :2] = w[..., :2] * .5 + .5; rel[..., 2] = ceu.reshape(LADO, LADO)
    # ---- the hand of the dyer and the years: the tone of the bath, the paleness of the crests and of the shoulders
    cr = np.clip(crista, -1, 1); cima = np.clip(N[..., 1], 0, 1); tom = np.zeros((LADO, LADO, 3)); banho = liso(r, 44, LADO) * .5 + liso(r, 15, LADO) * .32 + liso(r, 5, LADO) * .18
    fio_u = ndi.gaussian_filter1d(ndi.gaussian_filter1d(r.normal(size=(LADO, LADO)), 40, axis=0, mode='wrap'), .8, axis=1); fio_v = ndi.gaussian_filter1d(ndi.gaussian_filter1d(r.normal(size=(LADO, LADO)), 55, axis=1, mode='wrap'), .8, axis=0); tom[..., 0] = .5 + .16 * banho + .020 * fio_u / fio_u.std() + .024 * fio_v / fio_v.std()
    sol = sst(.15, .95, cima) * sst(1.28, 1.50, Q[..., 1]); tom[..., 1] = (np.clip(cr, 0, 1) * .62 + sol * .55).reshape(LADO, LADO); tom[..., 1] = np.clip(tom[..., 1] * (1 + .25 * liso(r, 9, LADO)), 0, 1); tom[..., 2] = (.5 + .5 * cr).reshape(LADO, LADO)
    # ---- the pack
    d = dict(S=F.S, larg=F.larg, desce=F.desce, marg=MARG, lado=LADO, fenda=g_, manga=P['manga'], relevo=figura(rel), tom=figura(tom, 92), niveis=[])
    for A in saida:
        lo, hi = A['pos'].min(0), A['pos'].max(0); d['niveis'].append(dict(nv=len(A['pos']), caixa=[float(k) for k in (*lo, *hi)], v=b64(np.round((A['pos'] - lo) / (hi - lo) * 65535).astype('<u2')), n=b64(np.round(A['nor'] * 32767).astype('<i2')), t=b64(np.round(A['tan'] * 32767).astype('<i2')), uv=b64(A['uv'].astype('<f4')), b=b64(A['bor'].astype(np.uint8)), i=b64(A['idx'].astype('<u4'))))
    k, w = tramas(q); d['trama'] = k; d.update(w); arq = os.path.join(pasta, f'pano-{q}.js'); s = f'window.__GP.pacote("pano:{q}", {json.dumps(d)});\n'; open(arq + '.novo', 'w').write(s); os.replace(arq + '.novo', arq)
    # (what must hold: no skin through the wool, nor the light mesh into the body)
    A = saida[0]; tr = A['idx'][(A['bor'][A['idx']] < .5).all(1)]; ce = A['pos'][tr].mean(1); pano.braco(1); dd, _ = pano.dist(np.concatenate([A['pos'], ce])); arv = cKDTree(ce); print(f'  {q}: {arq} {len(s)/1048576:.1f} MiB; dentro do corpo: {(dd < 0).sum()} pontos, o pior {dd.min()*1000:.1f} mm  {time.time()-t0:.0f} s', flush=True)
    return F, Q, saida

def cinto(F, Q, X, J):
    """The cord: where the cloth is held, a rope of three strands round it, a knot a little to one side and its two ends that hang."""
    P = F.pano.P; w = (np.abs(X) <= F.larg / 2) & (J <= F.desce); p = Q[np.stack([w, w])]; y = P['cinto'] - .10 * p[:, 2] - .25 * p[:, 0] ** 2; m = np.abs(p[:, 1] - y) < .007; m &= np.abs(p[:, 0]) < .24; p = p[m]
    if len(p) < 50: return None
    a = np.arctan2(p[:, 0], p[:, 2]); rr = np.hypot(p[:, 0], p[:, 2]); nb = 90; b = ((a + np.pi) / (2 * np.pi) * nb).astype(int) % nb; raio = np.array([np.percentile(rr[b == k], 88) if (b == k).any() else np.nan for k in range(nb)]); ok = np.isfinite(raio); raio = np.interp(np.arange(nb), np.where(ok)[0], raio[ok], period=nb); raio = np.maximum(ndi.gaussian_filter1d(raio, 2.2, mode='wrap'), ndi.gaussian_filter1d(raio, .8, mode='wrap') - .001)
    R = P.get('corda', .0048); an = lambda k: (k + .5) / nb * 2 * np.pi - np.pi
    def roda(n, dy=0, dr=0): k = np.arange(n) / n * nb; t = an(k); rq = np.interp(k, np.arange(nb), raio, period=nb) + R * .55 + dr; c = np.stack([np.sin(t) * rq, 0 * t, np.cos(t) * rq], 1); c[:, 1] = P['cinto'] - .10 * c[:, 2] - .25 * c[:, 0] ** 2 + dy; return c
    tn = P.get('no', -.22); k0 = np.argmin(np.abs((roda(360) / np.linalg.norm(roda(360), axis=1, keepdims=True))[:, 0] - np.sin(tn)) + (roda(360)[:, 2] < 0) * 9); C0 = roda(360)[k0]; fr = nrm(C0 * [1, 0, 1]); lad = np.cross([0, 1, 0], fr); up = np.array([0, 1, 0.])
    arv = cKDTree(Q[np.stack([w, w])]); pts = Q[np.stack([w, w])]
    def tubo(c, raios, lados, fechado, giro=0):
        n = len(c); t = nrm(np.roll(c, -1, 0) - np.roll(c, 1, 0)) if fechado else nrm(np.gradient(c, axis=0)); e = np.zeros_like(c); u = np.array([0, 1, 0.]) if abs(t[0][1]) < .9 else np.array([0, 0, 1.])
        for k in range(n): u = u - (u @ t[k]) * t[k]; u /= np.linalg.norm(u); e[k] = u
        b_ = np.cross(t, e); comp = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); m = n + (1 if fechado else 0); if_ = np.arange(m) % n; comp = np.append(comp, comp[-1] + np.linalg.norm(c[0] - c[-1])) if fechado else comp
        f = np.arange(lados + 1) / lados * 2 * np.pi; rad = np.asarray(raios) * np.ones(n); dirs = np.cos(f)[None, :, None] * e[if_][:, None] + np.sin(f)[None, :, None] * b_[if_][:, None]; p_ = c[if_][:, None] + dirs * rad[if_][:, None, None]; uv = np.stack(np.broadcast_arrays(comp[:, None], f[None] / (2 * np.pi)), -1); L_ = lados + 1; i, j = np.meshgrid(np.arange(m - 1), np.arange(lados), indexing='ij'); q = (i * L_ + j).ravel(); T = np.concatenate([np.stack([q, q + L_, q + 1], 1), np.stack([q + 1, q + L_, q + L_ + 1], 1)])
        P_ = p_.reshape(-1, 3); cr = np.cross(P_[T[:, 1]] - P_[T[:, 0]], P_[T[:, 2]] - P_[T[:, 0]]); T = T if (cr * dirs.reshape(-1, 3)[T[:, 0]]).sum() > 0 else T[:, ::-1]; return P_, dirs.reshape(-1, 3), np.repeat(t[if_], L_, 0), uv.reshape(-1, 2), T
    def ponta(lado_, comp, n, abre):
        c = [C0 + fr * R * 1.1 + lad * lado_ * R * .9 - up * R * .8]; v = lad * lado_ * abre - up
        for k in range(n - 1): # (it hangs from the knot and lies on the folds under it)
            p_ = c[-1] + nrm(v) * comp / (n - 1); d, i = arv.query(p_, k=24); fora = (pts[i] @ fr).max(); p_ = p_ + fr * np.clip(fora + R * .9 - p_ @ fr, -.004, .02); c.append(p_); v = nrm(v) * .6 - up * .6
        return np.array(c)
    def fio(ni):
        n, ld = (84, 6) if ni == 0 else (40, 4); o = [tubo(roda(n, 0), R, ld, True)]
        g = np.linspace(0, 2 * np.pi, 13 if ni == 0 else 7)[:-1]; no = C0 + fr[None] * (R * 1.0 + R * .8 * np.sin(g * 1))[:, None] + lad[None] * (R * 1.25 * np.cos(g))[:, None] + up[None] * (R * 1.35 * np.sin(g))[:, None]; o.append(tubo(no, R * .92, 5 if ni == 0 else 4, True))
        if ni == 0:
            for s_, comp, ab in ((-1, .105, .5), (1, .082, .75)): c = ponta(s_, comp, 9, ab); rr_ = np.full(len(c), R * .85); rr_[-1] = R * 1.25; rr_[-2] = R * 1.0; o.append(tubo(c, rr_, 5, False))
        return o
    return fio

# ------------------------------------------------------------------ the thread ------------------------------------------------------------------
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
    r = np.random.default_rng(GENTE[q]['semente'] + 40); n, mm, torto, grosso, pelos, mescla = (64, 1.25, .22, .26, 1100, .62) if q == 'pai' else (96, .85, .15, .17, 700, .20); gx, gy, H, T = trama(n, mm, r, torto, grosso, pelos)
    l = 1 / np.sqrt(1 + gx * gx + gy * gy); T = np.tanh(T / T.std() * .7); Hn = (H - H.min()) / (H.max() - H.min()); cav = .62 + .55 * sst(.0, .85, Hn); tom = cav * (1 + .30 * mescla * T); tom = tom / tom.mean()
    d = dict(tramaMM=n * mm); fig = figura(np.stack([-gx * l * .5 + .5, -gy * l * .5 + .5, np.clip(tom * .5, 0, 1)], -1), 94)
    if q == 'filha':
        # (the border, woven on tablets: thread by thread, a row of lozenges between two pale cords, in the madder's deep bath, the wool undyed and a little weld)
        a, b = 40, 48; j, i = np.mgrid[0:a, 0:b]; F = np.zeros((a, b), int); v = np.abs(j - (a - 1) / 2); F[(v > 17.5)] = 1; F[(v > 14.4) & (v < 16)] = 2; m = np.abs((i % 24) - 11.5); los = v / 11.5 + m / 11.5; F[(los < 1.02) & (los > .80)] = 1; F[(los < .52)] = 2; F[(los < .22)] = 0; F[(los > 1.42) & (v < 13)] = 1
        cor = np.array([[.150, .032, .030], [.42, .335, .245], [.33, .185, .075]]); E = 12; C = np.kron(cor[F], np.ones((E, E, 1))); y, x = np.mgrid[0:a * E, 0:b * E]; tr = (x / E + (np.where((y // E) % 2 == 0, 1, -1)) * (y % E) / E * .55) % 1; som = .62 + .5 * np.sin(np.pi * tr) ** .8 * np.sin(np.pi * ((y % E) + .5) / E) ** .5; som *= 1 + .15 * np.kron(r.normal(size=(a, b)), np.ones((E, E))) + .10 * np.kron(r.normal(size=(a, 1)), np.ones((E, E * b))); d['barra'] = figura(np.clip(ndi.gaussian_filter(C * som[..., None], (1.1, 1.1, 0), mode='wrap'), 0, 1) ** .4545, 93); d['barraMM'] = [34, 34 * b / a]
    return fig, d

if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if '=' not in k and not k.startswith('--')]; pac = sys.argv[sys.argv.index('--pele') + 1]; a.remove(pac); pasta = a[0]; so = dict(k.split('=') for k in sys.argv[1:] if '=' in k).get('so', ''); os.makedirs(pasta, exist_ok=True)
    for q in a[1:] or ['pai', 'filha']:
        t = time.time(); arq = os.path.join(pasta, f'caimento-{q}.npz'); p = Pano(q, pac, pasta)
        if so != 'veste' and not (so == '' and os.path.exists(arq)): x = p.cai(); np.savez(arq, x=x, sp=p.sp)
        if so != 'cai': z = np.load(arq); veste(p, z['x'], float(z['sp']), pac, pasta)
        print(f'{q}: {time.time() - t:.0f} s', flush=True)
