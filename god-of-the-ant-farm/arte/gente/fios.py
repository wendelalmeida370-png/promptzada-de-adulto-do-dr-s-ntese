# fios: the hair. A lock of hair is a ribbon that lies where the sculptor's lock lay (cabeca.py: the guides, the comma locks, the strokes of the brow), and
# on it the picture of twenty to forty strands, drawn here one by one. Three things go out:
#   fios-album.js           the album: one picture of strands for everybody — how much of each point a strand covers, how deep it lies in its lock, a
#                           number of its own, which way it leans —, with its smaller versions made here (a lock never thins as one walks away)
#   fios-<pessoa>.js        her ribbons in three levels (near, street, square), the lashes, brows and beard that follow the skin's own forms, and the
#                           roots painted on the skin (in the skin's uv)
#   python arte/gente/fios.py PASTA MALHA [pai] [filha] [album]       MALHA: the folder of the skin's packs (malha.py: pele-, assado-, linhas-)
# In here everything is in millimetres of the world, the origin between the eyes; the packs go out in metres, the eyes at 1.700.
import base64, json, math, os, sys, time, zlib
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
F32 = np.float32
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
z64 = lambda a: base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(), 9)).decode()
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))

# ------------------------------------------------------------------ the album ------------------------------------------------------------------
# name: (x, y, width, height in the album; how many ribbons' pictures side by side; what the picture is of, in mm: across, along)
LARGO, ALTO = 2048, 1024
CELAS = {
    'cheia': (0, 0, 128, 1024, 3, 13, 230), 'media': (384, 0, 128, 1024, 2, 12, 230), 'rala': (640, 0, 128, 1024, 1, 12, 230), 'solta': (768, 0, 128, 1024, 2, 9, 200),
    'curta': (1024, 0, 128, 512, 3, 9, 32), 'curta_rala': (1408, 0, 128, 512, 3, 9, 32), 'curta_solta': (1792, 0, 128, 512, 2, 7, 30),
    'barba': (1024, 512, 256, 256, 2, 11, 11), 'sobrancelha': (1536, 512, 64, 256, 4, 2.6, 9), 'cilio': (1792, 512, 64, 256, 4, 1.6, 9.5),
    'penugem': (1024, 768, 128, 256, 4, 8, 26), 'esparsa': (1536, 768, 128, 256, 4, 13, 30)}
SX, SY = 4, 2  # how many times finer a picture is drawn before it is reduced


class Tela:
    """A cell drawn finer than it will be kept: the strand in front wins, with its number, its depth and its lean."""
    def __init__(s, w, h, mmx, mmy): s.w, s.h = w * SX, h * SY; s.mx, s.my = mmx / s.w, mmy / s.h; s.z = np.full((s.h, s.w), -9., F32); s.i = np.zeros((s.h, s.w), F32); s.k = np.zeros((s.h, s.w), F32)
    def fio(s, x, larg, fundo, num, ini=0., fim=1.):
        """x: where its middle runs (mm from the middle of the cell) at each row; larg: its width (mm); fundo 0 … 1: how deep (1 = on top); it begins and ends at ini and fim of the height."""
        a, b = int(max(0, ini) * s.h), int(min(1, fim) * s.h); r = np.arange(a, b)
        if len(r) < 2: return
        x = x[r]; k = np.gradient(x) / s.my; larg = np.broadcast_to(larg, (s.h,))[r]; fundo = np.broadcast_to(fundo, (s.h,))[r]; c = x / s.mx + s.w / 2; m = larg / s.mx / 2; M = int(math.ceil(m.max())) + 1; o = np.arange(-M, M + 1); ci = np.floor(c).astype(int); u = (ci[:, None] + o + .5 - c[:, None]) / np.maximum(m, 1e-3)[:, None]; X = ci[:, None] + o; ok = (np.abs(u) < 1) & (X >= 0) & (X < s.w); R = np.repeat(r[:, None], len(o), 1); z = fundo[:, None] + .10 * np.sqrt(np.maximum(1 - u * u, 0)); R, X, z = R[ok], X[ok], z[ok]; frente = z > s.z[R, X]; R, X = R[frente], X[frente]; s.z[R, X] = z[frente]; s.i[R, X] = num; s.k[R, X] = np.repeat(k[:, None], len(o), 1)[ok][frente]
    def reduz(s):
        q = lambda a: a.reshape(s.h // SY, SY, s.w // SX, SX).mean((1, 3)); c = (s.z > -5).astype(F32); C = q(c); d = np.maximum(C, 1e-6); return np.stack([np.clip(q(np.where(c > 0, s.z, 0)) / d, 0, 1), q(s.i * c) / d, np.clip(q(s.k * c) / d / 1.2 * .5 + .5, 0, 1), C], -1)


def lento(r, h, n, forca, base=None):
    """A slow wandering, n knots along h rows, that begins at nothing."""
    from scipy.interpolate import CubicSpline
    k = r.normal(0, 1, n + 1); k[0] = 0; return CubicSpline(np.linspace(0, 1, n + 1), k)(np.linspace(0, 1, h)) * forca


def mecha(r, w, h, mmx, mmy, fios, espalha, larg, tufos=4, junta=.55, ponta=(.72, 1.), some=.9, raiz=0., anda=.5, vira=0., pontudo=.6):
    """A lock: strands born side by side, drawn into a few tufts that close toward the tip, each strand ending where it ends. espalha: how wide of the cell (root, middle, tip); junta: how much a
    tuft holds its strands at the tip; vira: how much the whole leans at the end (mm)."""
    T = Tela(w, h, mmx, mmy); H = T.h; v = np.linspace(0, 1, H); ab = np.interp(v, [0, .5, 1], espalha) * mmx / 2; ct = np.sort(r.uniform(-1, 1, tufos)) * .75; ct = ct * .5 + np.linspace(-.8, .8, tufos) * .5; wt = [lento(r, H, 4, anda * 1.1) for _ in ct]; geral = vira * v ** 2; zt = r.uniform(-.12, .12, tufos)
    x0 = (np.arange(fios) + r.uniform(.1, .9, fios)) / fios * 2 - 1; ordem = r.permutation(fios)
    for j in ordem:
        i = int(np.argmin(np.abs(ct + r.normal(0, .18, tufos) - x0[j]))); alvo = ct[i]; q = junta * sst(.05, .95, v) ** .8; pos = (x0[j] * (1 - q) + (alvo + (x0[j] - alvo) * .22) * q) * ab + wt[i] * (.4 + .6 * q) + lento(r, H, 6, anda * .45) + lento(r, H, 15, anda * .10) + geral
        fundo = .16 + .62 * r.random() ** .8 + zt[i] - .22 * np.abs(x0[j]) ** 2.5; f = r.uniform(*ponta); f = f if r.random() > .3 else f * r.uniform(.8, 1); ini = raiz * r.random(); l = larg * r.uniform(.75, 1.25) * np.clip((f - v) / (.30 * pontudo + .02), .18, 1) ** .7; l = l * np.clip((v - ini) / (.45 * raiz), .30, 1) if raiz else l; T.fio(pos, l, np.clip(fundo, 0, .9), r.uniform(.02, .98), ini, f)
    return T.reduz()


def ralos(r, w, h, mmx, mmy, n, compr, larg, inclina=.35):
    """Short hairs strewn over a square, all going down, each a millimetre or two of a curve: three days of beard. What leaves the square at one side comes in at the other."""
    T = Tela(w, h, mmx, mmy); H = T.h; v = np.arange(H) / H * mmy
    for j in range(n):
        y0 = r.uniform(0, mmy - compr * .6); x0 = r.uniform(-.5, .5) * mmx; L = compr * r.uniform(.6, 1.3); a = r.normal(0, inclina); c = r.normal(0, .25); t = np.clip((v - y0) / L, 0, 1); l = larg * r.uniform(.8, 1.25) * (1 - .55 * t); T.fio(x0 + (a * t + c * t * t) * L * .6, l, r.uniform(.3, .9), r.uniform(.02, .98), y0 / mmy, (y0 + L) / mmy)
    return T.reduz()


def esparsos(r, w, h, mmx, mmy, n, compr, larg):
    """What is left on a thin crown: hairs that no longer hold together, each born where it is and going its own way for a centimetre or two."""
    T = Tela(w, h, mmx, mmy); H = T.h; v = np.arange(H) / H * mmy; xs = ((np.arange(n) + r.uniform(0, 1, n)) / n - .5) * mmx * .86
    for j in r.permutation(n):
        L = r.uniform(*compr); y0 = r.uniform(0, mmy - L); t = np.clip((v - y0) / L, 0, 1); a, c = r.normal(0, .10), r.normal(0, .12); x = xs[j] + (a * t + c * t * t) * L + lento(r, H, 5, .16); T.fio(np.clip(x, -.47 * mmx, .47 * mmx), larg * r.uniform(.75, 1.25) * np.clip((1 - t) / .5, .3, 1) ** .7, r.uniform(.4, .9), r.uniform(.02, .98), y0 / mmy, (y0 + L) / mmy)
    return T.reduz()


def desenha_celas():
    A = np.zeros((ALTO, LARGO, 4), F32)
    def poe(nome, i, C): x, y, w, h = CELAS[nome][:4]; A[y:y + h, x + i * w:x + (i + 1) * w] = C
    d = lambda nome: CELAS[nome][2:4] + CELAS[nome][5:7]
    for i in range(3): poe('cheia', i, mecha(np.random.default_rng(100 + i), *d('cheia'), 74, (.92, .95, .6), .235, 6, .45, (.72, 1.), raiz=.03, anda=.55))
    for i in range(2): poe('media', i, mecha(np.random.default_rng(110 + i), *d('media'), 36, (.9, .92, .5), .20, 5, .62, (.55, 1.), raiz=.04, anda=.7))
    poe('rala', 0, mecha(np.random.default_rng(120), *d('rala'), 13, (.9, .92, .6), .21, 4, .7, (.6, 1.), raiz=.05, anda=.9))
    for i in range(2): poe('solta', i, mecha(np.random.default_rng(130 + i), *d('solta'), (5, 3)[i], (.6, .8, .8), .17, 3, .5, (.6, 1.), anda=1.2))
    for i in range(3): poe('curta', i, mecha(np.random.default_rng(140 + i), *d('curta'), 44, (.78, .95, .62), .165, 6, .5, (.42, 1.), raiz=.36, anda=.45, pontudo=.9))
    for i in range(3): poe('curta_rala', i, mecha(np.random.default_rng(150 + i), *d('curta_rala'), (22, 17, 13)[i], (.85, .95, .8), .15, 5, .5, (.45, 1.), raiz=.12, anda=.6, pontudo=.9))
    for i in range(2): poe('curta_solta', i, mecha(np.random.default_rng(160 + i), *d('curta_solta'), (6, 4)[i], (.8, .9, .8), .15, 3, .4, (.6, 1.), raiz=.2, anda=.6))
    for i in range(2): poe('barba', i, ralos(np.random.default_rng(170 + i), *d('barba'), (54, 36)[i], 1.5, .115))
    for i in range(4): poe('sobrancelha', i, mecha(np.random.default_rng(180 + i), *d('sobrancelha'), (7, 6, 5, 4)[i], (.75, .85, .35), .105, 2, .55, (.7, 1.), raiz=.35, anda=.16, pontudo=1.6))
    for i in range(4): poe('cilio', i, mecha(np.random.default_rng(190 + i), *d('cilio'), (3, 4, 2, 3)[i], (.8, .55, .30), .125, 1, .85, (.80, 1.), anda=.05, pontudo=2.6))
    for i in range(4): poe('penugem', i, mecha(np.random.default_rng(200 + i), *d('penugem'), (9, 7, 5, 11)[i], (.7, .95, .9), .085, 4, .35, (.40, 1.), raiz=.22, anda=1.1, pontudo=1.4))
    for i in range(4): poe('esparsa', i, esparsos(np.random.default_rng(210 + i), *d('esparsa'), (15, 12, 17, 10)[i], (12, 20), .10))
    return A


def menores(A):
    """The smaller versions: what a strand covers is a mean (it never thins), and its depth, number and lean are weighed by what it covers; the empty takes the colour of what is beside it."""
    N = []; A = A.copy()
    while True:
        c = A[..., 3:]; N.append(A)
        if A.shape[0] <= 4: break
        h, w = A.shape[:2]; q = lambda a: a.reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3)); C = q(c); V = q(A[..., :3] * c) / np.maximum(C, 1e-6); V = np.where(C > 1e-4, V, q(A[..., :3])); A = np.concatenate([V, C], -1)
    # (from the smallest up: what no strand touches takes the colour of the level below it)
    for i in range(len(N) - 2, -1, -1): a, b = N[i], N[i + 1]; g = np.repeat(np.repeat(b[..., :3], 2, 0), 2, 1); k = np.clip(a[..., 3:] * 6, 0, 1); a[..., :3] = a[..., :3] * k + g * (1 - k)
    return N


def album(pasta):
    N = [np.round(np.clip(a, 0, 1) * 255).astype(np.uint8) for a in menores(desenha_celas())]; d = dict(largo=LARGO, alto=ALTO, niveis=[dict(w=a.shape[1], h=a.shape[0], z=z64(a)) for a in N])
    grava(os.path.join(pasta, 'fios-album.js'), 'window.__GP.pacote("fios:album", %s);\n' % json.dumps(d)); return N[0]


def grava(c, s):
    with open(c + '.tmp', 'w') as f: f.write(s)
    os.replace(c + '.tmp', c)


# ------------------------------------------------------------------ the ribbons ------------------------------------------------------------------
FITA, CASCO, CILIO, PELO = range(4)  # what a point is of: a ribbon, the closed layer under them, a lash, a hair of the brow or of the beard


class Fitas:
    """Ribbons gathered into one mesh."""
    def __init__(s, leve=True): s.leve = Fitas(False) if leve else None; s.ord = []; s.p, s.n, s.t, s.uv, s.f, s.g, s.i, s.raiz = [], [], [], [], [], [], [], []; s.nv = 0; s.conta = 0
    def _poe(s, P, N, T, UV, F, G, I, o=0.): s.ord.append(o); k = len(P); s.p.append(P); s.n.append(N); s.t.append(T); s.uv.append(UV); s.f.append(F); s.g.append(G); s.i.append(I + s.nv); s.nv += k; s.conta += 1
    def fita(s, P, N, larg, cela, i=0, col=2, arco=.22, v=(0., 1.), fundo=1., num=.5, branco=0., gira=0., ao_longo=(0., 1.), tipo=FITA, espelha=False, u=(0., 1.), o=0.):
        """P, N: the middle of the lock and the way out of the mass, (k, 3); larg: how wide its picture lies on it (k); arco: how much it bends across, as a part of its width; fundo (k): how much light
        comes to it (1 = on top); gira (k): rolled round its own way (radians)."""
        P, N = np.asarray(P, float), np.asarray(N, float); k = len(P); larg, fundo, branco, gira = [np.broadcast_to(np.asarray(a, float), (k,)) for a in (larg, fundo, branco, gira)]
        T = nrm(np.gradient(P, axis=0)); N = nrm(N - T * (N * T).sum(1, keepdims=True)); B = np.cross(N, T); cg, sg = np.cos(gira)[:, None], np.sin(gira)[:, None]; B, Nr = B * cg + N * sg, N * cg - B * sg; c = np.linspace(-1, 1, col + 1); x, y, w, h = CELAS[cela][:4]; mmx, mmy = CELAS[cela][5:7]; i = i % CELAS[cela][4]
        pos = P[:, None] + B[:, None] * (c * .5)[None, :, None] * larg[:, None, None] + Nr[:, None] * ((.5 - c * c) * arco)[None, :, None] * larg[:, None, None]; nor = nrm(Nr[:, None] + B[:, None] * (c * min(.9, 3.2 * arco))[None, :, None]); tan = np.repeat(T[:, None], col + 1, 1)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = d / d[-1]; uu = u[0] + (u[1] - u[0]) * (c * .5 + .5); uu = 1 - uu if espelha else uu; vv = v[0] + (v[1] - v[0]) * q if len(v) == 2 else np.asarray(v, float); m = .75
        UV = np.stack(np.broadcast_arrays((x + (i + 0) * w + m + uu[None] * (w - 2 * m)) / LARGO, ((y + m + vv * (h - 2 * m)) / ALTO)[:, None]), -1)
        al = ao_longo[0] + (ao_longo[1] - ao_longo[0]) * q; F = np.stack(np.broadcast_arrays(fundo[:, None], num, branco[:, None], al[:, None] + 0 * c[None]), -1)
        inclina = (larg / mmx) / max(d[-1] / max(abs(v[-1] - v[0]), 1e-3) / mmy, 1e-3) * (-1 if espelha else 1); G = np.stack(np.broadcast_arrays(np.full((k, 1), tipo / 3.), np.clip(inclina[:, None] * .25 + .5, 0, 1), np.clip(larg / 25, 0, 1)[:, None], 0 * c[None]), -1)
        a = (np.arange(k - 1)[:, None] * (col + 1) + np.arange(col)).ravel(); I = np.concatenate([np.stack([a, a + col + 1, a + 1], 1), np.stack([a + 1, a + col + 1, a + col + 2], 1)]); r = lambda A: A.reshape(-1, A.shape[-1]); s._poe(r(pos), r(nor), r(tan), r(UV), r(F), r(G), I, o)
    def pele(s, P, N, T, cela, i, fundo, num, branco, al, uv, fecha=False):
        """A closed layer: a net of points (a, b, 3), the strands along b."""
        a, b = P.shape[:2]; x, y, w, h = CELAS[cela][:4]; full = lambda z: np.broadcast_to(z, (a, b)); u, v = uv; m = 3
        UV = np.stack([(x + i * w + m + u * (w - 2 * m)) / LARGO, (y + m + v * (h - 2 * m)) / ALTO], -1); F = np.stack([full(fundo), full(num), full(branco), full(al)], -1); G = np.stack([full(CASCO / 3.), full(.5), full(.5), full(0.)], -1)
        j = np.arange((a - 1) * b).reshape(a - 1, b)[:, :-1].ravel(); I = np.concatenate([np.stack([j, j + 1, j + b], 1), np.stack([j + 1, j + b + 1, j + b], 1)]); r = lambda A: A.reshape(-1, A.shape[-1]); s._poe(r(P), r(N), r(T), r(UV), r(F), r(G), I)
    def junta(s):
        """The fine ones are blended in the order they are written: from the skin outward (o)."""
        s.i = [s.i[k] for k in np.argsort(s.ord, kind='stable')]; return dict(p=np.concatenate(s.p), n=np.concatenate(s.n), t=np.concatenate(s.t), uv=np.concatenate(s.uv), f=np.concatenate(s.f), g=np.concatenate(s.g), i=np.concatenate(s.i))


NIVEIS = [dict(q=1., larg=1., seg=1.), dict(q=.38, larg=1.5, seg=.6), dict(q=.115, larg=2.7, seg=.4)]  # how many of the ribbons, how much wider, in how many pieces


# ------------------------------------------------------------------ hers: parted, waved, gathered at the nape ------------------------------------------------------------------
class Preso:
    """The sheet of hair over the skull, by its own plan: s, from the hairline to the parting's far end; t, along the strand, from the parting to the knot."""
    def __init__(s, C, sg, H):
        import cabeca as cb
        from scipy.interpolate import CubicSpline, RectBivariateSpline as RB
        from scipy.ndimage import gaussian_filter
        s.sg, s.e, s.H = sg, C.e, H; G = np.array([cb.fita(g, 3, 60) for g in cb.GUIAS]) * [sg, 1, 1]; gs = np.linspace(0, 1, len(G)); liso = CubicSpline(gs, G); a, b = np.linspace(-.08, 1, 110), np.linspace(0, 1, 70); P = np.where(a[:, None, None] >= 0, liso(np.maximum(a, 0)), liso(0.) + a[:, None, None] * (liso(.03) - liso(0.)) / .03); P = np.stack([np.stack([np.interp(b, np.linspace(0, 1, 60), P[i, :, k]) for k in range(3)], 1) for i in range(len(a))])
        with cb.SemOrelha(C): q, n = C.pousa(P.reshape(-1, 3), 8)
        q, n = q.reshape(P.shape) * s.e, n.reshape(P.shape); n = nrm(np.stack([gaussian_filter(n[..., k], 1.5, mode='nearest') for k in range(3)], -1)); s.Q = [RB(a, b, q[..., k], kx=3, ky=3, s=0) for k in range(3)]; s.N = [RB(a, b, n[..., k], kx=2, ky=2, s=0) for k in range(3)]
        s.mm = RB(a, b, gaussian_filter(np.linalg.norm(np.gradient(q, a, axis=0), axis=-1), (3, 2)), kx=2, ky=2); D = np.cumsum(np.where(a[:, None] >= 0, np.linalg.norm(np.gradient(q, a, axis=0), axis=-1), 0), 0) * (a[1] - a[0]); s.D = RB(a, b, np.where(a[:, None] < 0, a[:, None] * 170, D), kx=2, ky=2)
    def fase(s, S, T): return 2 * np.pi * (s.H['ondas'] * T ** .94 + .55 * S + .09 * np.sin(9 * T + (0 if s.sg > 0 else 2)) + (0 if s.sg > 0 else .17))
    def onda(s, S, T): return np.interp(T, [0, .07, .22, .52, .74, 1], [0, .25, 1, .85, .25, 0]) * np.interp(S, [0, .25, .7, .9], [1, .85, .45, .1]) * (1 - .85 * sst(.31, .43, T) * sst(.17, .05, S))  # (over the ear the edge lies quiet)
    def altura(s, S, T):
        """How far the top of the mass stands from the skull (mm)."""
        c = np.interp(T, [0, .05, .16, .34, .55, .78, 1], [2.2, 5.6, 8.6, 9.6, 7.6, 7.0, 6.]) + np.interp(S, [0, .10, .22, .5, .8, 1], [-1.6, -.6, .8, 1.8, .8, 0]) * np.interp(T, [0, .1, .4, .8], [.2, 1, .8, 0]); D = s.D.ev(S, T); nasce = np.interp(T, [0, .22, .36, .46, .6, 1], [11, 9, 6, 4.5, 5.5, 5])
        f = 11.5 * S + .35 * np.sin(7 * T + 9 * S) + (0 if s.sg > 0 else .37); mechas = np.abs(np.sin(np.pi * f)) ** .6 - .7 + .22 * (np.abs(np.sin(np.pi * (2.3 * f + .6 * T))) ** .7 - .7); c = c + s.H['mechas'] * mechas * np.interp(T, [0, .08, .3, .9, 1], [.1, .5, 1, 1, .7])
        return (c + 3.1 * s.onda(S, T) * np.cos(s.fase(S, T) + .5)) * s.H['volume'] * (1 - np.exp(-np.maximum(D + 1.5, 0) / nasce))
    def ponto(s, S, T, alt):
        S, T = np.broadcast_arrays(np.asarray(S, float), np.asarray(T, float)); ev = lambda R: np.stack([r.ev(S, T) for r in R], -1); n = nrm(ev(s.N)); return ev(s.Q) + n * np.asarray(alt, float)[..., None], n
    def junto(s, P, S, T):
        x = -s.sg * 6. * sst(.80, 1, S) * sst(.02, .14, T) + (1.1 * np.sin(13 * S + 1) + .7 * np.sin(29 * S) - s.sg * (.75 + .5 * np.sin(47 * S + s.sg) + 1.5 * sst(.055, .09, S))) * np.exp(-T / .05); return P + np.stack([x, 0 * x, 0 * x], -1)
    def massa(s, S, T, forca=1.):
        """The way out of the mass itself: its waves and its swellings, not the skull's."""
        S, T = np.broadcast_arrays(np.asarray(S, float), np.asarray(T, float)); d = .012; f = lambda a, b: s.ponto(a, b, s.altura(np.clip(a, 0, 1), np.clip(b, 0, 1)))[0]; u = f(S + d, T) - f(S - d, T); v = f(S, np.minimum(T + d, 1)) - f(S, np.maximum(T - d, 0)); n = nrm(np.cross(u, v)) ; n0 = s.ponto(S, T, 0 * S)[1]; n = n * np.sign((n * n0).sum(-1, keepdims=True)); return nrm(n0 * (1 - forca) + n * forca)
    def caminho(s, S0, T, amp=1.):
        """The strand that is S0 of the way back: it goes to and fro with the wave."""
        S = S0 + 0 * T
        for _ in range(3): S = S0 + amp * s.H['balanco'] * s.onda(S0, T) * np.sin(s.fase(S, T)) / np.maximum(s.mm.ev(np.clip(S, 0, 1), T), 40)
        return S


class Grade:
    """How far each place is from the skin, asked once on a lattice and kept on the disk (the field itself is slow, and the ribbons ask it a hundred thousand times)."""
    def __init__(s, C, nome, lado=2., pasta=None):
        import hashlib, tempfile, cabeca as cb
        lo, hi = np.array([-104., -190., -160.]), np.array([104., 138., 124.]); n = ((hi - lo) / lado).astype(int) + 1; selo = hashlib.md5((cb.FONTE + repr(sorted(C.P.items())) + repr((lo, hi, lado))).encode()).hexdigest()[:10]; arq = os.path.join(pasta or tempfile.gettempdir(), 'grade-%s-%s.npy' % (nome, selo)); s.lo, s.lado = lo, lado
        if os.path.exists(arq): s.d = np.load(arq)
        else: g = np.stack(np.meshgrid(*[lo[k] + lado * np.arange(n[k]) for k in range(3)], indexing='ij'), -1); s.d = np.concatenate([C.d(q.reshape(-1, 3)).reshape(q.shape[:-1]) for q in g[:, None]]).astype(F32); np.save(arq, s.d)
        from scipy.ndimage import spline_filter
        s.c = spline_filter(np.clip(s.d, -30, 40), 2, mode='nearest', output=F32)
    def __call__(s, p): from scipy.ndimage import map_coordinates; return map_coordinates(s.c, ((p - s.lo) / s.lado).T, order=2, mode='nearest', prefilter=False)
    def fora(s, P, folga):
        """What went into the skin (or an ear) comes out of it, as far as folga."""
        q = np.array(P, float).reshape(-1, 3); g = np.broadcast_to(folga, P.shape[:-1]).ravel()
        for _ in range(3):
            d = s(q); r = d < g
            if not r.any(): break
            h = .8; n = nrm(np.stack([s(q[r] + np.eye(3)[k] * h) - s(q[r] - np.eye(3)[k] * h) for k in range(3)], 1)); q[r] += n * (g[r] - d[r])[:, None]
        return q.reshape(P.shape)
    def sobe(s, P, N, folga, teto=2.6):
        """The same, but only outward: pushed the other way by the under side of an ear, a strand would come down in a point."""
        d = s.fora(P, folga) - P; return P + N * np.clip((d * N).sum(-1), 0, teto)[..., None]


def flecha(P, base):
    """How far a strand's points must stand off the skull so that the straight piece between two of them does not cut through it."""
    d = np.linalg.norm(np.diff(P, axis=0), axis=1); m = np.maximum(np.r_[d, 0], np.r_[0, d]); return base + m * m / (8 * 72)


def dela(Cp, H, nv, seed=8):
    """Her hair at a level. Cp: her skin (malha.Campo); H: her numbers."""
    r = np.random.default_rng(seed); A = Fitas(); perdidos = Fitas(); C = Cp.C; e = Cp.e; q, L, sg_ = nv['q'], nv['larg'], nv['seg']; n = lambda k: max(3, int(round(k * q))); seg = lambda k: max(4, int(round(k * sg_))); cor = dict(branco=H['branco'])
    for sg in (1, -1):
        M = Cp.pl[sg] = Cp.pl.get(sg) or Preso(C, sg, H); brilho = lambda S, t: np.interp(t, [0, .05, .14, .85, 1], [.50, .8, 1, .95, .6]) * (1 + H['fundura'] * M.onda(S, t) * np.cos(M.fase(S, t) + .5)) * np.interp(M.altura(S, t) - .5 * (M.altura(np.clip(S + .03, 0, 1), t) + M.altura(np.clip(S - .03, 0, 1), t)), [-1.2, 0, 1.2], [.72, .96, 1.06])
        # the closed layer: no hole ever shows skin where hair is thick; at the edges it goes down into the skin
        a, b = seg(18), seg(21); S = .052 + .948 * np.linspace(0, 1.0, a) ** 1.2; T = np.interp(np.linspace(0, 1, b), [0, .24, .82, 1], [0, .11, .74, 1]); S, T = np.meshgrid(S, T, indexing='ij'); h = M.altura(S, T); W = M.caminho(S, T); W += (.052 - W[:1]) * np.exp(-(S - .052) / .08); D = M.D.ev(S, T) - M.D.ev(S[:1], T[:1]); P, N = M.ponto(W, T, h * (.62 if q > .2 else .9) - 3.4 * np.exp(-D / 2.4) - .8 * np.exp(-T / .02)); P = M.junto(P, S, T); P[1:] = Cp.g.sobe(P[1:], N[1:], -.3 if q > .2 else 0.); N = M.massa(W, T, .8); tg = nrm(np.gradient(P, axis=1))
        A.pele(P[::sg], N[::sg], tg[::sg], 'cheia', 0, .34 if q > .2 else .62, .5, H['branco'], T, (np.abs((S * 9) % 2 - 1), T * .8))
        # beds of ribbons, each finer than the one below it: (how many, how high in the mass, the picture, how lit, how wide, from where on, columns, pieces)
        for camada, (N_, frac, cela, fundo, larga, s1, col, sgs) in enumerate(((28, .90, 'cheia', .80, 2.4, .058, 2, 18), (34, 1.03, 'media', 1., 2.3, .046, 1, 21), (15, 1.12, 'rala', 1.05, 2.6, .052, 1, 19))):
            N_ = n(N_); S0 = s1 + (1 - s1) * ((np.arange(N_) + r.uniform(.1, .9, N_)) / N_) ** 1.12
            for j, s0 in enumerate(S0):
                t = np.interp(np.linspace(0., 1., seg(sgs)), [0, .24, .82, 1], [0, .11, .74, 1]); t = t if camada < 1 else r.uniform(0, .02) + (r.uniform(.86, 1.) - .02) * t; borda = np.exp(-max(s0, 0) / .03); S = np.clip(M.caminho(s0, t, r.uniform(.8, 1.2)) + np.interp(t, [0, .5, 1], [0, r.normal(0, .010), 0]) + borda * r.uniform(-.018, .012) * np.sin(np.pi * t * r.uniform(1, 3)), -.03, 1); larg = np.clip(M.mm.ev(S, t) / N_ * larga * L, 3.0, 13 * L); alt = M.altura(np.maximum(S, 0), t) * frac * r.uniform(.94, 1.06) + np.interp(t, [0, .06, .2], [-.5, 0, .1]) + r.normal(0, .25)
                P, N = M.ponto(S, t, alt); P = M.junto(P, S, t); P = Cp.g.sobe(P, N, .6 + .35 * camada); N = M.massa(S, t, .9); (A if camada < 2 else A.leve).fita(P, N, larg, cela, r.integers(3), col=col, arco=r.uniform(.12, .22), v=(0, r.uniform(.72, .84)) if camada < 1 else (0, .94), fundo=np.clip(fundo * brilho(S, t) / 1.15, 0, 1), num=r.random(), gira=r.normal(0, .12) + .10 * np.sin(6 * t + j), espelha=r.random() < .5, **cor)
        # the edge of the forehead: hairs born one by one in a band, rising back from the skin and only then lying down along the others. The long ones first, the down before them
        for j in range(n(172)):
            longo = j % 4 < 3; t0 = (r.uniform(0, .56), r.uniform(0, .20), r.uniform(0, .56), r.uniform(0, .56))[j % 4] if j % 3 else .003 + .075 * r.random() ** 1.6; k = seg(6) if longo else seg(5); u = np.r_[0, .12, np.linspace(.32, 1, k - 2)] if longo else np.r_[0, .22, np.linspace(.48, 1, k - 2)]; c = (r.uniform(50, 105) if longo else r.uniform(14, 40)) / 230; q0 = np.interp(t0, [0, .3, .5], [1, 1, .5]); alem = .018 * max(0, 1 - t0 / .15); s0 = (-.006 - alem + ((.054 if j % 3 else .085) + alem) * r.random() ** .8 if longo else r.uniform(-.018, .018) - alem) * q0; S = s0 + (r.uniform(.05, .12) if longo else r.uniform(.03, .13)) * q0 * u ** r.uniform(.55, 1.1); T = np.clip(t0 + c * (u ** 1.35 if longo else u), 0, 1); al = np.maximum(M.altura(np.maximum(S, 0), T) * 1.05 * sst(.0, .62, u) + .2 + .5 * u, 0) ; P, N = M.ponto(S, T, al); P = M.junto(P, S, T); P = Cp.g.sobe(P, N, np.where(u < .01, .12, flecha(P, .25))); N = nrm(N + M.massa(np.maximum(S, 0), T) * u[:, None])
            risco = not longo and abs(P[0, 0]) < 36 and P[0, 2] > 60 and P[-1, 1] - P[0, 1] > 4   # (over the forehead the mass runs outwards and down: a down that climbs on it lay across it like a scratch, a light one by the fire: it goes)
            (perdidos if risco else A.leve).fita(P, N, (r.uniform(6, 10) * (1.35 if j % 3 == 0 else 1) if longo else r.uniform(5, 10)) * L * np.interp(u, [0, .3, 1], [.8, 1, .9]), ('curta_rala' if j % 3 else 'esparsa') if longo else 'penugem', r.integers(4 if j % 3 == 0 or not longo else 3), arco=.12, fundo=np.interp(u, [0, .5], [.7, .95]), num=r.random(), col=1, ao_longo=(.0, .3) if longo else (.3, .7), espelha=r.random() < .5, v=np.interp(u, [0, 1], [0, r.uniform(.8, 1)]), o=1 if longo else 2, **cor)
        # and that of the nape: short, going up into the knot
        for j in range(n(26)):
            t0 = r.uniform(.56, .86); u = np.linspace(0, 1, 4); S = -r.uniform(.0, .045) + r.uniform(.04, .07) * u; T = np.clip(t0 + r.uniform(16, 36) / 230 * u, 0, 1); P, N = M.ponto(S, T, np.maximum(M.altura(np.maximum(S, 0), T) * sst(.1, .9, u), 0) + .2 ); P = Cp.g.fora(P, np.where(u < .01, .12, flecha(P, .25))); A.leve.fita(P, N, r.uniform(5, 9) * L, 'penugem', r.integers(4), arco=.1, fundo=.85, num=r.random(), col=1, ao_longo=(.2, .6), o=2, **cor)
        # over the top of the ear the mass does not end in one cut: some locks leave its edge before the ear, lie across the rim and go in again behind it
        for j in range(n(17)):
            t0 = r.uniform(.20, .37); u = np.linspace(0, 1, seg(9)); desce = r.uniform(.03, .10) if j % 3 else r.uniform(.08, .125); s0 = r.uniform(.012, .05); S = np.maximum(s0 - desce * np.sin(np.pi * np.clip(u * r.uniform(.72, 1.), 0, 1)) ** 1.2, -.075); T = np.clip(t0 + r.uniform(48, 92) / 230 * u, 0, 1); P, N = M.ponto(S, T, M.altura(np.maximum(S, 0), T) * (.55 + .5 * sst(-.02, .03, S)) + .9); P = Cp.g.fora(P, .5 + r.uniform(.3, 1.4) * np.sin(np.pi * u))
            A.leve.fita(P, N, r.uniform(4.5, 8.5) * L * np.interp(u, [0, .2, .8, 1], [.7, 1, 1, .7]), ('curta_rala', 'curta_solta', 'curta_rala', 'solta')[j % 4], j, arco=.12, col=1, fundo=.92, num=r.random(), ao_longo=(.2, .7), espelha=r.random() < .5, v=(0, r.uniform(.85, 1)), o=2, **cor)
        # and what stands out of the outline
        for j in range(n(H['soltos'])):
            s0 = r.uniform(.02, 1); a0 = r.uniform(0, .55); a1 = min(1, a0 + r.uniform(.25, .6)); t = np.linspace(a0, a1, seg(11)); u = np.linspace(0, 1, len(t)); S = np.clip(M.caminho(s0, t, r.uniform(.5, 1.6)) + r.normal(0, .06) * u ** 1.5, 0, 1.02); P, N = M.ponto(S, t, M.altura(S, t) + .3 + r.uniform(1., 6.) * np.sin(np.pi * np.minimum(u * r.uniform(.55, 1), 1)) ** 1.3 + r.normal(0, .6) * np.sin(u * 9)); P = Cp.g.fora(P, .5); A.leve.fita(P, N, r.uniform(4, 8), 'solta', r.integers(2), col=1, arco=0, fundo=1., num=r.random(), gira=r.uniform(-1.2, 1.2), v=(0, r.uniform(.8, 1)), **cor)
    no(A, Cp, H, nv, r); escapa(A, Cp, H, nv, r); return A


def no(A, Cp, H, nv, r):
    """The knot: a rope of two strands, twisted, wound once and a half on itself, its end tucked under."""
    import cabeca as cb
    C = Cp.C; e = Cp.e; q_, L, sg_ = nv['q'], nv['larg'], nv['seg']
    with cb.SemOrelha(C): q, n = C.pousa(np.array([[1.5, -33., -125.]]), 9)
    ez = nrm(np.array([.04, -.34, -1.])); c = q[0] + ez * 6; ex = nrm(np.cross([0, 1., 0], ez)); ey = np.cross(ez, ex); m = 90; t = np.linspace(0, 1, m); a = 2.6 + 2 * math.pi * 1.72 * t; R = (np.interp(t, [0, .5, .8, 1], [20.5, 18.6, 9.5, 3.4]) + .8 * np.sin(5.1 * t + 1)) * H['no']; z = np.interp(t, [0, .10, .45, .62, .85, 1], [-7, 0, 1.6, 4.0, 5.2, 1.0]) * H['no']
    e1 = ex * (np.cos(a) * 1.04)[:, None] + ey * (np.sin(a) * .96)[:, None]; eixo = c + e1 * R[:, None] + ez * z[:, None]; centro = c - ez * 6
    for j in range(2):
        b = a * 1.9 + j * math.pi; g = np.interp(t, [0, .1, .7, 1], [.7, 1, .9, .55]) * H['no']; Q = eixo + (e1 * np.cos(b)[:, None] + ez * np.sin(b)[:, None]) * (4.4 * g)[:, None]; T = nrm(np.gradient(Q, axis=0)); n0 = nrm(Q - eixo + ez * 2.2); n0 = nrm(n0 - T * (n0 * T).sum(1, keepdims=True)); b0 = np.cross(T, n0); raio = 6.9 * g * (1, .92)[j]
        def volta(fi, k, r_, ti): i = lambda V: np.stack([np.interp(ti, t, V[:, x]) for x in range(3)], -1); nn = nrm(i(n0) * np.cos(fi)[..., None] + i(b0) * np.sin(fi)[..., None]); return (i(Q) + nn * (np.interp(ti, t, raio) * r_)[..., None]) * e, nn, nrm(i(T))
        ti, fi = np.meshgrid(np.linspace(0, 1, max(9, int(26 * sg_))), np.linspace(0, 2 * np.pi, max(6, int(9 * sg_ + .5))), indexing='xy'); P, N, Tg = volta(fi + 2.2 * ti, 0, .80, ti); luz = lambda P_, N_: np.clip(.52 + .48 * sst(-4, 9, ((P_ / e - centro) * ez).sum(-1)) + .0 * N_[..., 0], 0, 1); A.pele(P, N, Tg, 'cheia', j, .30, .5, H['branco'], .7 + .3 * ti, (np.abs((fi / 2.1) % 2 - 1), ti))
        for k in range(max(5, int(31 * q_))):
            t0 = r.uniform(-.12, .86); d = r.uniform(.22, .42); u = np.linspace(0, 1, max(5, int(9 * sg_))); ti = np.clip(t0 + d * u, 0, 1); f0 = r.uniform(-1.9, 1.9) if k % 4 else r.uniform(0, 6.28); fi = f0 + 2.4 * d * u * 1.0 + r.normal(0, .15) * u; P, N, _ = volta(fi, 0, .90 + .16 * np.sin(np.pi * u) ** .5 * r.uniform(.5, 1.1), ti)
            if np.linalg.norm(np.diff(P, axis=0), axis=1).min() < .2: continue
            cela = ('cheia', 'cheia', 'media', 'cheia', 'rala')[k % 5]; vv = r.uniform(0, .5); A.fita(P, N, r.uniform(9, 13) * L ** .7 * np.interp(u, [0, .2, .8, 1], [.7, 1, 1, .6]), cela, r.integers(3), arco=.24, v=(vv, vv + .42), fundo=np.clip(luz(P, N) * r.uniform(.8, 1.05), 0, 1), num=r.random(), branco=H['branco'], ao_longo=(.7, 1.), espelha=r.random() < .5)
    for k in range(max(2, int(16 * q_))):  # (hairs that slipped out of the knot)
        a0 = r.uniform(0, 6.28); u = np.linspace(0, 1, 8); d = ex * math.cos(a0) + ey * math.sin(a0); P = c + d * (H['no'] * 22 * (1 - .25 * u)[:, None]) * 1 + np.outer(np.sin(u * np.pi), ez + d * .4) * r.uniform(4, 9) + np.cross(ez, d) * (u * r.uniform(-26, 26))[:, None] + np.array([0, -1., 0]) * (u ** 2 * r.uniform(0, 12))[:, None]; A.leve.fita(P * e, np.tile(d + ez, (8, 1)), r.uniform(4, 8), 'solta', k, col=1, arco=0, num=r.random(), branco=H['branco'], fundo=.95, gira=r.uniform(-1, 1), ao_longo=(.8, 1))


def escapa(A, Cp, H, nv, r):
    """What escaped: at each temple a curl that leaves the edge and comes down in a long S before the ear; at the nape the down that never reaches the knot."""
    import cabeca as cb
    e = Cp.e; q_, sg_ = nv['q'], nv['seg']
    def cacho(base, sg, compr, raio, voltas, larg, celas, afasta, seed, desce=(0, -1., .02), fio=0.):
        rr = np.random.default_rng(seed); p, n = Cp.pousa(np.array([base], float) * [sg, 1, 1] * e, 8); p, n = p[0], n[0]; d = nrm(np.array(desce, float)); b = nrm(np.cross(d, n)); n = np.cross(b, d); k = max(7, int(22 * sg_)); u = np.linspace(0, 1, k)
        for j, ce in enumerate(celas[:max(1, int(round(len(celas) * max(q_, .3))))]):
            f = 2 * np.pi * voltas * u * (1 + .25 * u) + rr.normal(0, .25) + .5 * j / len(celas); R = raio * np.interp(u, [0, .2, .8, 1], [.1, .7, 1, .75]) * (1 + rr.normal(0, .12)); L = compr * rr.uniform(.82, 1.06); P = p - n * 1. + d * (L * u)[:, None] + n * (np.interp(u, [0, .12, 1], [0, 1.9, 2.8 + afasta]) + R * (1 - np.cos(f)) * .9)[:, None] + b * (R * np.sin(f) * 1.1 * sg + rr.normal(0, .6) * u + fio * u ** 2)[:, None]; P = Cp.g.fora(P, np.where(u < .06, -1., .6)); N = nrm(n * np.cos(f * .5)[:, None] * .4 + n + b * (np.sin(f) * .5 * sg)[:, None]); A.leve.fita(P, N, larg * rr.uniform(.8, 1.15) * np.interp(u, [0, .15, .7, 1], [.8, 1, .85, .5]), ce, rr.integers(4), arco=.2, v=(0, .98), num=rr.random(), branco=H['branco'], fundo=.85 + .1 * j / len(celas), gira=rr.normal(0, .3), col=2 if ce != 'solta' else 1, ao_longo=(.2, 1))
    cacho((69, 15, 27), 1, 62, 3.6, 1.35, 5.2, ('curta', 'curta', 'media', 'solta', 'solta'), 2., 31); cacho((68, 15, 28), -1, 54, 3.2, 1.2, 4.8, ('curta', 'media', 'curta_rala', 'solta', 'solta'), 1.6, 47)
    cacho((66, 20, 36), 1, 40, 2.2, .8, 4.5, ('curta_solta', 'curta_solta'), 3.5, 5); cacho((66, 20, 37), -1, 46, 2.4, .9, 4.5, ('curta_solta', 'curta_solta'), 3., 6)
    for i, (x, y, z, sg, c, R, v, w, ce) in enumerate(((33, -31, -80, 1, 34, 2.6, 1.0, 4.5, ('curta_rala', 'curta_solta', 'curta_rala')), (24, -36, -86, 1, 24, 2.0, .8, 4., ('curta_rala', 'curta_solta')), (31, -32, -81, -1, 38, 3.0, 1.1, 4.6, ('curta_rala', 'curta_rala', 'curta_solta')), (18, -37, -88, -1, 22, 1.8, .7, 4., ('curta_solta', 'curta_rala')), (6, -39, -90, 1, 20, 1.6, .6, 4.2, ('curta_solta', 'curta_rala')), (44, -26, -72, 1, 22, 1.6, .7, 3.6, ('curta_solta',)), (45, -26, -71, -1, 26, 1.8, .7, 3.6, ('curta_solta',)))): cacho((x, y, z), sg, c, R, v, w, ce, 1.2, 60 + i, (0, -1., .1))


# ------------------------------------------------------------------ his: short, thin on top, combed forward by the years ------------------------------------------------------------------
REDEMOINHO = np.array([-9., 104, -58])  # the whorl of the crown (numbers of the clay)


def rumo_dele(curva, forte):
    """The way his hair lies: out of one whorl, forward over the skull, down the sides and forward again at the temples, down at the nape. Points and normals of the clay's numbers."""
    def rumo(q, n, t):
        d = nrm(q - REDEMOINHO); lado = np.clip((78 - q[:, 1]) / 50, 0, 1) * np.clip((q[:, 2] + 45) / 50, 0, 1); atras = np.clip((-q[:, 2] - 20) / 40, 0, 1); d = d + np.stack([0 * lado, -.35 * lado, .85 * lado], 1) + np.array([0, -.9, 0]) * atras[:, None] * .8; topo = sst(70, 95, q[:, 1]) * sst(-50, -10, q[:, 2]); d = d + np.stack([.18 * topo, 0 * topo, .8 * topo], 1); d = nrm(d - n * (d * n).sum(1, keepdims=True)); w = np.cross(n, d); a = curva * (.25 + forte * t ** 1.3); return d * np.cos(a)[:, None] + w * np.sin(a)[:, None]
    return rumo


def ralo_dele(p, H):
    """How much hair is left in a place, 0 … 1: gone first at the temples and on the crown, never at the sides nor at the nape."""
    y, z = p[:, 1], p[:, 2]; topo = sst(56, 98, y) * sst(-88, -46, z); frente = topo * sst(20, 60, z); return np.clip(1 - H['ralo'] * topo * (1 - .35 * frente), 0, 1)


def mechas_dele(Cp, H, seed):
    """The locks once for every level: where each is born and the way it goes, on the skull."""
    import cabeca as cb
    r = np.random.default_rng(seed); C = Cp.C; n = H['mechas']; D = nrm(np.array([[math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)] for y, a in ((1 - 1.75 * (i + .5) / n, 2.399963 * i) for i in range(n))])); p = D * np.array([84, 96, 106]) + np.array([0, 26, -8])
    with cb.SemOrelha(C):
        p, nn = C.pousa(p + r.normal(0, 1.6, p.shape), 8); h = cb.linha_do_cabelo(p, cb.BORDA_DELE) + cb.ruido(p, 26, 5) * 2.5 + r.normal(0, 1.2, len(p)); ok = h > 0; p, h = p[ok], h[ok]; dens = ralo_dele(p, H); m = len(p); curva = cb.ruido(p, 46, 11) * .6 + cb.ruido(p, 16, 12) * .6 + r.normal(0, .16, m); atras = sst(-20, -60, p[:, 2]); baixo = sst(0, 18, h); L = H['compr'] * (.55 + .95 * r.random(m) ** 1.4) * (.55 + .45 * baixo) * (1 - .25 * atras) * (1 - .30 * atras * sst(12, 0, h)) * (1 + .10 * sst(60, 95, p[:, 1]) * sst(0, 40, p[:, 2])); Q, N = cb.anda(C, p, rumo_dele(curva, 1.0), L, 9)
    return Q, N, h, dens, curva


def dele(Cp, H, nv, seed=3):
    r = np.random.default_rng(seed); A = Fitas(); e = Cp.e; q_, L, sg_ = nv['q'], nv['larg'], nv['seg']; Cp.ms = Q, N, h, dens, curva = getattr(Cp, 'ms', None) or mechas_dele(Cp, H, seed); k = max(4, int(round(5 * sg_))); u = np.linspace(0, 1, k); ub = u if k < 5 else np.array([0, .3, .65, 1]); c0 = r.random(Q.shape[1]); ordem = r.permutation(Q.shape[1])[:int(Q.shape[1] * q_)]; at = lambda V, u=u: np.stack([np.interp(u, np.linspace(0, 1, len(V)), V[:, j]) for j in range(3)], 1)
    for i in ordem:
        d = dens[i]; b = r.random(); cheio = d + r.normal(0, .10) > .74 and c0[i] < .5 and h[i] > 11; nuca = Q[0, i, 2] < -25 and h[i] < 10; fino = not cheio and (d + r.normal(0, .06) < .80 or nuca) and c0[i] > .10
        if b > .42 + .58 * d: continue
        if d < .72 and not fino: continue  # (no tuft stays alone on the thin top)
        w = ub if fino else u; baixo = float(sst(0, 16, h[i])); vol = H['volume'] * (.35 + .65 * baixo) * (.45 + .55 * d); c = c0[i]; al = vol * (np.interp(w, [0, .3, .65, 1], [-.2, .42, .75, .72]) * (.55 + .75 * c)) ; P = at(Q[:, i], w) * e; n = at(N[:, i], w); P = Cp.g.fora(P + n * al[:, None], np.where(w < .01, .1, flecha(P, .25))); p0 = Q[0, i]
        branco = np.clip(H['branco'] + .34 * sst(62, 25, p0[1]) * sst(-45, 25, p0[2]) - .14 * sst(-20, -80, p0[2]) + .12 * fino + r.normal(0, .04), 0, 1); cela = 'curta' if cheio else 'esparsa' if fino else 'curta_rala'
        (A if cheio else A.leve).fita(P, n, r.uniform(4.2, 9.) * L * (1.35 if cheio else 1.9 if fino else 1) * (.8 + .2 * baixo), cela, r.integers(4 if fino else 3), col=1, arco=.0, v=(0, 1.) if fino else (0, r.uniform(.88, 1)), o=c, fundo=np.clip((.74 + .28 * c) * np.interp(w, [0, .35, 1], [.72, .94, 1.04]), 0, 1), num=r.random(), branco=branco, gira=r.normal(0, .22), espelha=r.random() < .5)
    # the few that will not lie down
    for j in range(int(H['soltos'] * q_)):
        i = r.integers(Q.shape[1]); al = np.interp(u, [0, .4, 1], [-.4, 3, r.uniform(3.5, 7)]) * (.4 + .6 * dens[i]); n = at(N[:, i]); A.leve.fita(at(Q[:, i]) * e + n * al[:, None], n, r.uniform(5, 8), 'curta_solta', j, col=1, arco=0, num=r.random(), branco=float(np.clip(H['branco'] + .15, 0, 1)), fundo=1., gira=r.uniform(-1, 1), o=2)
    return A


# ------------------------------------------------------------------ the brow, the lashes, the beard: what moves with the face ------------------------------------------------------------------
def pele_do_pacote(malhas, q):
    s = open(os.path.join(malhas, 'pele-%s.js' % q)).read(); d = json.loads(s[s.index('{'):s.rindex(')')]); B = lambda x, t: np.frombuffer(base64.b64decode(x), t); lo, hi = np.array(d['caixa'][:3]), np.array(d['caixa'][3:]); v = lo + B(d['v'], '<u2').reshape(-1, 3) / 65535. * (hi - lo); F = {}
    for k, f in d['formas'].items():
        for i, g in enumerate(f if isinstance(f, list) else [f]): D = np.zeros_like(v); D[B(g['k'], '<u4')] = B(g['d'], '<i2').reshape(-1, 3) * g['e'] * 1000; F[('pisca%d' % (i + 1)) if k == 'pisca' else k] = D
    return dict(v=(v - [0, 1.7, 0]) * 1000, n=B(d['n'], '<i2').reshape(-1, 3) / 32767., zona=B(d['zona'], 'u1'), f=B(d['niveis'][0]['i'], '<u4').reshape(-1, 3), F={k: F[k] for k in ('pisca1', 'pisca2', 'pisca3', 'olha_baixo', 'sorriso', 'respira')})


def leva(S, p, raiz=None, cima=0):
    """How far each point goes in every form of the face. On the skin: as the skin beside it; a lash (raiz: where it is born; cima: +1 the upper lid's): turned with its lid, whole."""
    from scipy.spatial import cKDTree
    if raiz is None: t = cKDTree(S['v']); d, i = t.query(p, k=4); w = 1 / (d + .15) ** 2; w /= w.sum(1, keepdims=True); return {k: (D[i] * w[..., None]).sum(1) for k, D in S['F'].items()}
    d = np.linalg.norm(S['v'] - raiz, axis=1); k = np.where((d < 4.5) & np.isin(S['zona'], (0, 2)) & ((S['v'][:, 1] - raiz[1]) * cima > -.25))[0]; w = np.exp(-(d[k] / 1.7) ** 2) + 1e-9; w /= w.sum(); a = S['v'][k]; ca = w @ a; O = {}
    for nome, D in S['F'].items():
        b = a + D[k]; cb_ = w @ b; U, _, Vt = np.linalg.svd(((a - ca) * w[:, None]).T @ (b - cb_)); R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T; O[nome] = (p - ca) @ R.T + cb_ - p
    return O


def cilios(H, S, lin, nv, A, F, r):
    """The lashes: born on the edge of the lid, they leave it forward, a little down, and only the last third of them turns up: from before one sees a dark line along the root and the finest tips over it, never a comb on the lid. In tufts
    of two or three that lean to one tip, no two as long; short ones fill the root; longest past the middle, toward the outer corner. Below, a few, thin, and none by the nose — or none at all: hers, at a yard, were specks of dirt."""
    q_, L, C = nv['q'], nv['larg'], H['cilios']; mm = lambda k, c='p': (np.array(lin[k][c]) - ([0, 1.7, 0] if c == 'p' else 0)) * (1000 if c == 'p' else 1)
    for lado, sg in (('e', 1), ('d', -1)):
        for nome, cima, nn, comp, curtos, larg, de in (('cilio_cima_', 1, C[0], C[2], C[4], C[5], .025), ('cilio_baixo_', -1, C[1], C[3], 0, C[5] * .55, .58)):
            p, n = mm(nome + lado), mm(nome + lado, 'n'); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; comprida = s[-1]; s /= s[-1]; nn, curtos = (int(k * (1 if q_ > .9 else .5)) for k in (nn, curtos)); k = 5 if q_ > .9 else 4; u = np.linspace(0, 1, k)
            if nn < 1: continue
            g = np.repeat(np.arange(nn), r.integers(2, 4, nn))[:nn]; passo = r.uniform(.6, 1.2, nn) + np.r_[0, (np.diff(g) > 0) * r.uniform(.1, 1.1, nn - 1)]; x1 = de + (.985 - de) * (np.cumsum(passo) - passo[0] / 2) / passo.sum(); meio = np.array([x1[g == a].mean() for a in g])
            T = [(x, r.uniform(.62, 1.10), (m - x) * comprida * .75, 1.) for x, m in zip(x1, meio)] + [(x, r.uniform(.24, .46), r.normal(0, .5), .9) for x in r.uniform(.03, .98, curtos)]
            for x, cc, junta_, lg in T:
                at = lambda V: np.array([np.interp(x, s, V[:, k]) for k in range(3)]); p0, n0 = at(p), nrm(at(n)); c = comp * cc * np.interp(x, [0, .15, .45, .75, .93, 1], [.50, .60, .84, 1.06, 1., .74])
                frente = nrm(np.array([n0[0] * .55, 0, 1.0])); lateral = np.array([sg, 0, 0]) * (np.interp(x, [0, .3, .6, 1], [-.40, -.08, .24, .80]) + junta_ / c + r.normal(0, .06)); alto = np.array([0, 1., 0]) * cima; sobe = r.uniform(.40, .62)
                P = p0 + c * (np.outer(u - .16 * u ** 3, nrm(frente + lateral)) + np.outer((-.24 * u + sobe * u ** 3.) if cima > 0 else (.42 * u - .16 * u ** 2), alto)) - n0 * .25 * (1 - u[:, None]); ng = nrm(np.cross(np.gradient(P, axis=0), np.array([1., 0, 0]))) * -cima; b = len(A.p)
                A.fita(P, ng, larg * lg * r.uniform(.75, 1.25) * L ** .5, 'cilio', r.integers(4), col=1, arco=0, v=(0, 1), num=r.random(), branco=H['branco_cilio'], tipo=CILIO, gira=r.normal(0, .25), espelha=r.random() < .5, ao_longo=(0, .3)); F.append(leva(S, A.p[b], p0, cima))


def rosto(Cp, H, S, lin, bar, nv, seed=5):
    """The brows, the lashes and the beard at a level, with their forms."""
    import cabeca as cb, malha as mh
    r = np.random.default_rng(seed); A = Fitas(); F = []; e = Cp.e; q_, L, sg_ = nv['q'], nv['larg'], nv['seg']; mm = lambda k, c='p': (np.array(lin[k][c]) - ([0, 1.7, 0] if c == 'p' else 0)) * (1000 if c == 'p' else 1)
    # the brow: the sculptor's own strokes, each two to seven hairs
    if q_ > .2:
        for m in cb.sobrancelha(Cp.C, 2, *H['sobrancelha']):
            p, n, w = [np.asarray(m[k], float) for k in 'pnr']
            if r.random() > q_ ** .5: continue
            k = 4 if q_ > .9 else 3; u = np.linspace(0, 1, k); at = lambda V: np.stack([np.interp(u, np.linspace(0, 1, len(V)), V[:, j]) for j in range(3)], 1); P, n = at(p) * e, at(n); vivo = H['rebelde'] * r.random() ** 2; P = P + n * (np.interp(u, [0, .3, 1], [-.35, .35, .35 + 1.6 * vivo]) * (.6 + .8 * r.random()))[:, None]; b = len(A.p); A.fita(P, n, 2.5 * L * r.uniform(.8, 1.2), 'sobrancelha', r.integers(4), col=1, arco=0, v=(0, 1), fundo=r.uniform(.6, .95), num=r.random(), branco=H['branco_sobrancelha'], tipo=PELO, gira=r.normal(0, .35), ao_longo=(.3, .9)); F.append(leva(S, A.p[b]))
    # the lashes
    if q_ > .2: cilios(H, S, lin, nv, A, F, np.random.default_rng(seed + 100))
    # three days of beard: squares of short hairs laid like shingles, their tips a millimetre out
    if bar is not None:
        for p, n, d, w in zip(*bar(r, int(H['barba'] * (1 if q_ > .9 else .45 if q_ > .2 else 0)))):
            t = 10.5 * L ** .5; u = np.array([-.5, 0, .5]); P = p + np.outer(u * t, d); g = Cp.g(P); P = P - n * (g - np.array([.10, .40, .85]))[:, None]; b = len(A.p); A.fita(P, n, t, 'barba', r.integers(2) if w > .6 else 1, col=1, arco=0, v=(0, 1), num=r.random(), branco=float(np.clip(H['branco'] - .02 + r.normal(0, .05), 0, 1)), fundo=.95, tipo=PELO, espelha=r.random() < .5, ao_longo=(.3, .8)); F.append(leva(S, A.p[b]))
    if not A.p: return None
    M = A.junta(); M['formas'] = {k: np.concatenate([f[k] for f in F]) for k in F[0]}; return M


# ------------------------------------------------------------------ the roots, painted on the skin ------------------------------------------------------------------
def plano(p): return np.stack([np.degrees(np.arctan2(p[..., 0], p[..., 2] + 12)) * 1.35, p[..., 1]], -1)  # (round the head, in about millimetres; up)


def dentro_de(lin, p):
    """How far inside a closed line a place is (mm, on the head unrolled)."""
    from skimage.draw import polygon2mask
    from scipy.ndimage import distance_transform_edt as edt, map_coordinates
    c = plano((np.array(lin['p']) - [0, 1.7, 0]) * 1000); lo = np.array([-170., -170.]); P = polygon2mask((680, 520), (c - lo) * 2); D = (edt(P) - edt(~P)) / 2; return map_coordinates(D, ((plano(p) - lo) * 2).reshape(-1, 2).T, order=1, mode='nearest').reshape(p.shape[:-1])


def raizes(Cp, H, q, malhas, lin, S, seed=11):
    """The picture of the roots in the skin's own uv: R how much of the point a hair covers, G the number of that hair, B the shadow of the ones still under the skin. And, for the beard, where its squares go."""
    import cabeca as cb, malha as mh
    from scipy.ndimage import gaussian_filter, zoom
    r = np.random.default_rng(seed); Z = np.load(os.path.join(malhas, 'assado-%s.npz' % q)); P = Z['lugar'].astype(float); N = Z['normal'].astype(float); zona = Z['zona']; e = Cp.e; px = P.shape[0]; vale = np.zeros((px, px), bool)
    from skimage.draw import polygon as pol
    U = Z['uv'] * px
    for t in Z['f']: a = U[t]; rr, cc = pol(a[:, 1], a[:, 0], (px, px)); vale[rr, cc] = True
    h = mh.raiz_do_cabelo(H['quem'])(P.reshape(-1, 3) / e).reshape(px, px) + (cb.ruido(P.reshape(-1, 3), 30, 5) * 2.).reshape(px, px); couro = np.isin(zona, (0, 5, 7)) & vale & (P[..., 1] > -75); den = np.where(couro, sst(-1, H['nasce'], h), 0); 
    if q == 'pai': den = den * (.12 + .88 * ralo_dele(P.reshape(-1, 3) / e, H).reshape(px, px) ** 1.5)
    barba = np.zeros_like(den)
    if lin['barba']['p'] and H['barba']:
        d = dentro_de(lin['barba'], P); la = dentro_de(lin['labio'], P); y, z, x = P[..., 1], P[..., 2], np.abs(P[..., 0]); b = sst(-3, 13, d) * sst(-1., -4.5, la) * np.isin(zona, (0, 7)) * vale; bigode = np.exp(-((y + 62 * e) / 9) ** 2) * sst(34, 18, x) * (z > 60); queixo = np.exp(-(((y + 104 * e) / 17) ** 2 + (x / 26) ** 2)) * (z > 40); b *= .52 + .55 * bigode + .55 * queixo; b *= 1 - .4 * sst(-96 * e, -118 * e, y); barba = np.clip(b * (1 + .25 * cb.ruido(P.reshape(-1, 3), 17, 9).reshape(px, px)), 0, 1)
    # the brow under its hairs
    cenho = np.zeros_like(den); pp = P / e
    for sg in (1, -1):
        c = np.array(H['sobrancelha'][0], float); xs = np.abs(pp[..., 0]); yc = np.interp(xs, c[:, 0], c[:, 1]); la = np.interp(xs, [c[0, 0] - 2, c[0, 0] + 3, c[2, 0], c[-1, 0]], [2., 4.2, 3.6, 1.2]) * (1.25 if q == 'pai' else 1); cenho = np.maximum(cenho, np.exp(-((pp[..., 1] - yc) / la) ** 2) * sst(c[0, 0] - 3, c[0, 0] + 4, xs) * sst(c[-1, 0] + 2, c[-1, 0] - 5, xs) * (pp[..., 0] * sg > 0) * (pp[..., 2] > -20) * vale * np.isin(zona, (0,)))
    # how much skin a point of the picture is
    gx, gy = np.gradient(P, axis=1), np.gradient(P, axis=0); area = np.linalg.norm(np.cross(gx, gy), axis=-1); area[~vale | (area > .8)] = 0; K = 2; R = np.zeros((px * K, px * K), F32); G_ = np.full((px * K, px * K), .5, F32)
    def risca(den, por_cm2, compr, larg, rumo, forca, soma=False):
        w = (den * area).ravel(); tot = w.sum(); nn = int(tot / 100 * por_cm2); livre = np.ones_like(R) if soma else None   # (soma: hairs that lie over one another cover more than one alone)
        if nn < 1: return
        k = r.choice(len(w), nn, p=w / tot); i, j = np.divmod(k, px); p, n = P[i, j], nrm(N[i, j]); d = rumo(p, n); d = nrm(d - n * (d * n).sum(1, keepdims=True)); Jx, Jy = gx[i, j], gy[i, j]; a, b_, c = (Jx * Jx).sum(1), (Jx * Jy).sum(1), (Jy * Jy).sum(1); det = np.maximum(a * c - b_ * b_, 1e-9); dx, dy = (d * Jx).sum(1), (d * Jy).sum(1); ux, uy = (c * dx - b_ * dy) / det, (a * dy - b_ * dx) / det; L = compr * r.uniform(.6, 1.3, nn); num = r.random(nn); mmpx = np.sqrt(area[i, j]); s = np.maximum(larg / mmpx * K / 2, .62); peso = np.minimum(larg / mmpx * K / 2 / .62, 1) * forca
        passos = 14; x0, y0 = (j + r.random(nn)) * K, (i + r.random(nn)) * K
        for t in np.linspace(0, 1, passos):
            x, y = x0 + ux * L * t * K, y0 + uy * L * t * K; xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
            for ax in (-1, 0, 1):
                for ay in (-1, 0, 1): X, Y = np.clip(xi + ax, 0, px * K - 1), np.clip(yi + ay, 0, px * K - 1); v = np.exp(-(((X + .5 - x) ** 2 + (Y + .5 - y) ** 2) / (2 * (s * .8) ** 2))) * peso * (1 - .5 * t); m = v > (.12 if soma else R[Y, X]); G_[Y[m], X[m]] = num[m]; (np.multiply.at(livre, (Y, X), 1 - v) if soma else R.__setitem__((Y[m], X[m]), v[m]))
        if soma: np.maximum(R, 1 - livre, out=R)
    M1 = Preso_rumo(Cp, H, q)
    risca(den, H['fios_cm2'], H['raiz_mm'], .10, M1, .85)
    risca(barba, 60, 1.0, .12, lambda p, n: rumo_barba(p, e) + r.normal(0, .3, p.shape), .9)
    # the parting is a line of two to three millimetres as far as the brow: where the closed layer opens in a wedge, the short hairs of its two sides fill it, combed away from the line
    longe = np.abs(P[..., 0]) / e; cunha = den * sst(1., 1.9, longe) * sst(13, 7, longe) * sst(48, 60, P[..., 2] / e) * (P[..., 1] / e > 45) if q == 'filha' else np.zeros_like(den)
    risca(cunha, 230, 5.4, .13, lambda p, n: np.stack([np.sign(p[:, 0]), -.10 + 0 * p[:, 0], -.45 + 0 * p[:, 0]], 1) + r.normal(0, .13, p.shape), .95, soma=True)
    risca(np.where(cenho > .08, cenho, 0), 420, 4.5, .11, lambda p, n: np.stack([np.sign(p[:, 0]) * 1., .55 - .02 * (np.abs(p[:, 0]) - 10) * 1.3, 0 * p[:, 0]], 1) + r.normal(0, .15, p.shape), .75)
    red = lambda a: a.reshape(px, K, px, K).mean((1, 3)); som = gaussian_filter(np.clip(np.maximum(den * H['sombra_couro'], cunha * .52) + barba * .30 + cenho * .11, 0, 1), 1.2); img = np.stack([red(R), red(G_), som], -1)
    def quadros(rg, n):
        w = (np.maximum(barba - .06, 0) ** .7 * area).ravel(); k = rg.choice(len(w), n * 5, p=w / w.sum()); i, j = np.divmod(k, px); p = P[i, j]; fica = []; lado = 5.6
        for a in range(len(p)):
            if len(fica) >= n: break
            if not fica or np.min(np.linalg.norm(p[fica] - p[a], axis=1)) > lado: fica.append(a)
        p, nn = p[fica], nrm(N[i[fica], j[fica]]); d = rumo_barba(p, e) + rg.normal(0, .14, p.shape); d = nrm(d - nn * (d * nn).sum(1, keepdims=True)); return p, nn, d, barba[i[fica], j[fica]]
    vi = np.clip((S['uv'][:, 1] * px).astype(int), 0, px - 1), np.clip((S['uv'][:, 0] * px).astype(int), 0, px - 1); dv = gaussian_filter(np.maximum(np.maximum(den, barba), cenho), 4)[vi]; tri = np.where(dv[S['f']].max(1) > .035)[0]
    if q == 'filha':  # (hers is seen only at the edges and in the parting: the rest is under the closed layer)
        c = S['v'][S['f']].mean(1); hh = mh.raiz_do_cabelo(H['quem'])(c / e); tri = tri[(hh[tri] < 17) | ((hh[tri] < 40) & (np.abs(c[tri, 0]) < 34)) | (np.abs(c[tri, 0]) < 9) | (c[tri, 1] < 40)]
    return img, S['f'][tri], (quadros if barba.any() else None)


def rumo_barba(p, e): lado = np.clip(np.abs(p[:, 0]) / 60, 0, 1); return np.stack([-np.sign(p[:, 0]) * .25 * lado, -1. + 0 * lado, .35 * lado + .15], 1)
def Preso_rumo(Cp, H, q):
    if q == 'pai': return lambda p, n: rumo_dele(np.zeros(len(p)), 0.)(p / Cp.e, n, 0.)
    return lambda p, n: np.stack([np.sign(p[:, 0]) * .9 * np.exp(-np.abs(p[:, 0]) / 40), -.35 + .5 * sst(40, 90, p[:, 1]), -1. + 0 * p[:, 0]], 1)


PESSOAS = {  # the line of numbers of a person's hair
    'filha': dict(quem='dois', faz=dela, ondas=3.5, balanco=9.5, fundura=.30, mechas=1.5, volume=1., no=1., soltos=13, branco=.0, raiz=[.049, .029, .0195], ponta=[.130, .078, .049], alvo=[.62, .56, .48], nasce=12, fios_cm2=230, raiz_mm=5.5, sombra_couro=.34,
                  sobrancelha=([(10.5, 15.4), (18, 17.6), (28, 20.6), (38, 22.3), (46.5, 20.2), (53, 15.4)], .72, .55, 80, .8), rebelde=.2, branco_sobrancelha=0., branco_cilio=0., cilios=(84, 0, 9., 3.6, 28, .82), barba=0),
    'pai': dict(quem='um', faz=dele, mechas=3750, compr=25, volume=4.6, soltos=60, ralo=.80, branco=.50, raiz=[.066, .044, .027], ponta=[.088, .060, .037], alvo=[.62, .53, .41], nasce=10, fios_cm2=150, raiz_mm=3.2, sombra_couro=.80,
                sobrancelha=([(9.5, 10.5), (17, 12.6), (27, 14.8), (37, 15.2), (46, 11.8), (53, 6)], 1.12, .85, 100, 1.6), rebelde=1.6, branco_sobrancelha=.32, branco_cilio=.55, cilios=(24, 5, 4.4, 1.8, 0, 1.1), barba=250)}


def malha64(M):
    p = M['p'] / 1000 + [0, 1.7, 0]; lo, hi = p.min(0), p.max(0); i8 = lambda a: np.round(np.clip(a, -1, 1) * 127).astype('i1'); u8 = lambda a: np.round(np.clip(a, 0, 1) * 255).astype('u1'); d = dict(nv=len(p), nt=len(M['i']), caixa=[round(float(x), 7) for x in (*lo, *hi)], v=b64(np.round((p - lo) / np.maximum(hi - lo, 1e-9) * 65535).astype('<u2')), n=b64(i8(M['n'])), t=b64(i8(M['t'])), uv=b64(np.round(M['uv'] * 65535).astype('<u2')), f=b64(u8(M['f'])), g=b64(u8(M['g'])), i=b64(M['i'].astype('<u4')))
    if 'formas' in M: d['formas'] = {k: dict(d=b64(np.round(v / 1000 / (s := max(float(np.abs(v).max()) / 1000, 1e-6)) * 32767).astype('<i2')), e=s / 32767) for k, v in M['formas'].items()}
    return d


def junta(a, b):
    """The fine hairs of the head and those of the face in one mesh: the first do not move with it."""
    if not b: return a
    M = {k: np.concatenate([a[k], b[k]]) for k in ('p', 'n', 't', 'uv', 'f', 'g')}; M['i'] = np.concatenate([a['i'], b['i'] + len(a['p'])]); M['formas'] = {k: np.concatenate([np.zeros_like(a['p']), v]) for k, v in b['formas'].items()}; return M


def png(A): import io; from PIL import Image; f = io.BytesIO(); Image.fromarray(A).save(f, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(f.getvalue()).decode()


def faz(pasta, malhas, quem=('pai', 'filha'), conta=print):
    import cabeca as cb, malha as mh
    os.makedirs(pasta, exist_ok=True)
    for q in quem:
        t = time.time(); H = PESSOAS[q]; Cp = mh.Campo(cb.pessoa(H['quem'])); Cp.g = Grade(Cp, q); Cp.pl = {}; cab, ros = [], []; conta('%s: a grade, %.0f s' % (q, time.time() - t)); S = pele_do_pacote(malhas, q); S['uv'] = np.load(os.path.join(malhas, 'assado-%s.npz' % q))['uv']; lin = json.load(open(os.path.join(malhas, 'linhas-%s.json' % q)))
        img, tri, bar = raizes(Cp, H, q, malhas, lin, S); conta('%s: as raízes, %.0f s, %d triângulos' % (q, time.time() - t, len(tri)))
        for k, nv in enumerate(NIVEIS):
            A = H['faz'](Cp, H, nv); M = A.junta(); cab.append(malha64(M)); F = junta(A.leve.junta(), rosto(Cp, H, S, lin, bar, nv)); ros.append(malha64(F) if F else None); conta('%s, nível %d: %d triângulos no cabelo, %d no rosto' % (q, k, len(M['i']), len(F['i']) if F else 0))
        d = dict(cabelo=cab, rosto=ros, raiz=dict(img=png(np.round(np.clip(img, 0, 1) * 255).astype(np.uint8)), i=b64(tri.astype('<u4'))), cor={k: H[k] for k in ('raiz', 'ponta', 'alvo', 'branco')}); grava(os.path.join(pasta, 'fios-%s.js' % q), 'window.__GP.pacote("fios:%s", %s);\n' % (q, json.dumps(d))); conta('%s: %.0f s' % (q, time.time() - t))


if __name__ == '__main__':
    if len(sys.argv) < 3: print('uso: python arte/gente/fios.py PASTA MALHA [pai] [filha] [album]'); sys.exit(2)
    ar = sys.argv[3:]; quem = [a for a in ar if a in PESSOAS] or ([] if 'album' in ar else ['pai', 'filha'])
    if 'album' in ar or not os.path.exists(os.path.join(sys.argv[1], 'fios-album.js')): os.makedirs(sys.argv[1], exist_ok=True); album(sys.argv[1])
    faz(sys.argv[1], sys.argv[2], quem)
