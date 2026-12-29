# fios: the hair. First its form, as a sculptor cuts it — the mass over the skull, the waves that cross it, the locks —, and from that clay two pictures of
# one's own: the strands, drawn here one by one along the locks, and the relief of the clay under them. Then the matter that lies over it: ribbons with
# twenty strands each, the loose ones, the brows, the lashes, the beard. Three things go out:
#   fios-album.js           the album: the ribbons' picture, one for everybody — how deep a strand lies in its lock, a number of its own, which way it leans,
#                           how much of each point it covers —, with its smaller versions made here (a lock never thins as one walks away)
#   fios-<pessoa>.js        the mass and the picture that is the person's own (manto: the strands, unrolled; hers has the clay's slopes beside it, relevo), the ribbons
#                           over it, in three levels (near, street, square); the lashes, the brows, the beard, the hairs of an arm, with the points of the skin each
#                           grows on (segue: they move with it, whatever form it takes); and the roots painted on the skin (in the skin's uv)
#   python arte/gente/fios.py PASTA MALHA [pai] [filha] [album]       MALHA: the folder of the skin's packs (malha.py: pele-, assado-, linhas-)
# In here everything is in millimetres of the world, the origin between the eyes; the packs go out in metres, the eyes at 1.700.
import base64, ctypes, functools, hashlib, json, math, os, subprocess, sys, tempfile, time, zlib
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
F32 = np.float32
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
z64 = lambda a: base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(), 9)).decode()
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
_p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
_l, _f = ctypes.c_long, ctypes.c_float
_LIB = None
def lib():
    global _LIB
    if _LIB is None:
        c = open(os.path.join(AQUI, 'fios.c')).read(); so = os.path.join(tempfile.gettempdir(), 'fios-%s.so' % hashlib.md5(c.encode()).hexdigest()[:10])
        if not os.path.exists(so): t = '%s.%d' % (so, os.getpid()); subprocess.run(['cc', '-O3', '-ffast-math', '-shared', '-fPIC', os.path.join(AQUI, 'fios.c'), '-o', t, '-lm'], check=True); os.replace(t, so)
        _LIB = ctypes.CDLL(so)
    return _LIB

# ------------------------------------------------------------------ the album ------------------------------------------------------------------
# name: (x, y, width, height in the album; how many ribbons' pictures side by side; what the picture is of, in mm: across, along)
LARGO, ALTO = 2048, 1024
CELAS = {
    'cheia': (0, 0, 128, 1024, 3, 13, 230), 'media': (384, 0, 128, 1024, 2, 12, 230), 'rala': (640, 0, 128, 1024, 1, 12, 230), 'solta': (768, 0, 128, 1024, 2, 9, 200),
    'curta': (1024, 0, 128, 512, 3, 9, 32), 'curta_rala': (1408, 0, 128, 512, 3, 9, 32), 'curta_solta': (1792, 0, 128, 512, 2, 7, 30),
    'barba': (1024, 512, 256, 256, 3, 11, 11), 'cilio': (1792, 512, 64, 256, 4, 1.6, 9.5),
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
    poe('rala', 0, mecha(np.random.default_rng(120), *d('rala'), 13, (.9, .92, .6), .21, 4, .7, (.45, 1.), raiz=.24, anda=.9))
    for i in range(2): poe('solta', i, mecha(np.random.default_rng(130 + i), *d('solta'), (5, 3)[i], (.6, .8, .8), .17, 3, .5, (.6, 1.), anda=1.2))
    for i in range(3): poe('curta', i, mecha(np.random.default_rng(140 + i), *d('curta'), 44, (.78, .95, .62), .165, 6, .5, (.42, 1.), raiz=.36, anda=.45, pontudo=.9))
    for i in range(3): poe('curta_rala', i, mecha(np.random.default_rng(150 + i), *d('curta_rala'), (22, 17, 13)[i], (.85, .95, .8), .15, 5, .5, (.45, 1.), raiz=.12, anda=.6, pontudo=.9))
    for i in range(2): poe('curta_solta', i, mecha(np.random.default_rng(160 + i), *d('curta_solta'), (6, 4)[i], (.8, .9, .8), .15, 3, .4, (.6, 1.), raiz=.2, anda=.6))
    for i in range(3): poe('barba', i, ralos(np.random.default_rng(170 + i), *d('barba'), (58, 36, 17)[i], (1.25, 1.15, 1.0)[i], (.105, .092, .076)[i]))
    for i in range(4): poe('cilio', i, mecha(np.random.default_rng(190 + i), *d('cilio'), (3, 4, 2, 3)[i], (.8, .55, .30), .125, 1, .85, (.80, 1.), anda=.05, pontudo=2.6))
    for i in range(4): poe('penugem', i, mecha(np.random.default_rng(200 + i), *d('penugem'), (9, 7, 5, 11)[i], (.7, .95, .9), .085, 4, .35, (.40, 1.), raiz=.22, anda=1.1, pontudo=1.4))
    for i in range(4): poe('esparsa', i, esparsos(np.random.default_rng(210 + i), *d('esparsa'), (15, 12, 18, 10)[i], (9, 19), .072))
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


def figura(N, passos=(31, 31, 63, 31)):
    """A picture for the pack, with the smaller versions given: one channel after the other, each row as what it differs from the one above it (strands run down); and no more steps than strands need
    (a depth, a number, a cover have thirty-two, a lean sixty-four: half the bytes, and nobody sees it)."""
    m = np.array(passos, float); N = [np.round(np.round(np.clip(a, 0, 1) * m) / m * 255).astype(np.uint8) for a in N]; dif = lambda a: np.concatenate([a[:1], a[1:] - a[:-1]]).transpose(2, 0, 1); return dict(largo=N[0].shape[1], alto=N[0].shape[0], niveis=[dict(w=a.shape[1], h=a.shape[0], z=z64(dif(a))) for a in N])


def album(pasta): grava(os.path.join(pasta, 'fios-album.js'), 'window.__GP.pacote("fios:album", %s);\n' % json.dumps(figura(menores(desenha_celas()))))


def grava(c, s):
    with open(c + '.tmp', 'w') as f: f.write(s)
    os.replace(c + '.tmp', c)


# ------------------------------------------------------------------ a person's own pictures ------------------------------------------------------------------
MANTO_L, MANTO_A = 2048, 1024  # the strands of the mass (depth, number, lean, cover); the relief of the clay under them is kept in half


class Quadro:
    """A picture of strands drawn finer than it will be kept: the strand in front wins, with its depth, its number and its lean."""
    def __init__(s, w, h, sx=4, sy=2, volta=False): s.w, s.h, s.sx, s.sy, s.volta = w, h, sx, sy, volta; n = w * sx * h * sy; s.Z = np.full(n, -9, F32); s.I = np.full(n, .5, F32); s.K = np.zeros(n, F32)
    def fios(s, x, y, r, z, k, num):
        """x, y (points of the picture), r (half width), z (depth, 1 on top), k (lean: the tangent of its angle with the way of the hair): all (strands, points); num: a number a strand."""
        P = np.ascontiguousarray(np.stack(np.broadcast_arrays(x, y, r, z, k), -1), F32); lib().risca(_p(P), _p(np.ascontiguousarray(num, F32)), _l(P.shape[0]), _l(P.shape[1]), _l(s.w), _l(s.h), _l(s.sx), _l(s.sy), _l(int(s.volta)), _p(s.Z), _p(s.I), _p(s.K))
    def fecha(s, M):
        """Where the mass is thick (M: h, w; 0 … 1) there is always hair behind the hair, deep and dark."""
        g = (np.repeat(np.repeat(np.asarray(M, F32), s.sy, 0), s.sx, 1).ravel() > np.random.default_rng(1).random(s.Z.size, F32)) & (s.Z < -5); s.Z[g] = 0; s.K[g] = 0
    def reduz(s): O = np.zeros((s.h, s.w, 4), F32); lib().reduz(_p(s.Z), _p(s.I), _p(s.K), _l(s.w), _l(s.h), _l(s.sx), _l(s.sy), _p(O)); O[..., 0] = np.clip(O[..., 0], 0, 1); O[..., 2] = np.clip(O[..., 2] / 2.4 + .5, 0, 1); return O


def curvas(r, n, k, nos, forca):
    """n slow wanderings of k points, nos knots each."""
    from scipy.interpolate import CubicSpline
    return CubicSpline(np.linspace(0, 1, nos + 1), r.normal(0, 1, (nos + 1, n)))(np.linspace(0, 1, k)).T * forca


def le(V, i, j, ordem=1):
    """What a net (a, b[, c]) says between its points."""
    from scipy.ndimage import map_coordinates
    q = [np.asarray(i, float), np.asarray(j, float)]; return map_coordinates(V, q, order=ordem, mode='nearest') if V.ndim == 2 else np.stack([map_coordinates(V[..., k], q, order=ordem, mode='nearest') for k in range(V.shape[-1])], -1)


# ------------------------------------------------------------------ the ribbons ------------------------------------------------------------------
FITA, CASCO, CILIO, PELO = range(4)  # what a point is of: a ribbon, the closed layer under them, a lash, a hair of the brow or of the beard


class Fitas:
    """Ribbons gathered into one mesh."""
    def __init__(s, leve=True): s.leve = Fitas(False) if leve else None; s.ord = []; s.p, s.n, s.t, s.uv, s.f, s.g, s.i, s.raiz = [], [], [], [], [], [], [], []; s.nv = 0; s.conta = 0
    def _poe(s, P, N, T, UV, F, G, I, o=0.): s.ord.append(o); k = len(P); s.p.append(P); s.n.append(N); s.t.append(T); s.uv.append(UV); s.f.append(F); s.g.append(G); s.i.append(I + s.nv); s.nv += k; s.conta += 1
    def fita(s, P, N, larg, cela, i=0, col=2, arco=.22, v=(0., 1.), fundo=1., num=.5, branco=0., gira=0., ao_longo=(0., 1.), tipo=FITA, espelha=False, u=(0., 1.), o=0., leito=None):
        """P, N: the middle of the lock and the way out of the mass, (k, 3); larg: how wide its picture lies on it (k); arco: how much it bends across, as a part of its width; fundo (k): how much light
        comes to it (1 = on top); gira (k): rolled round its own way (radians); leito: the flat pieces it lies on."""
        P, N = np.asarray(P, float), np.asarray(N, float); k = len(P); larg, fundo, branco, gira = [np.broadcast_to(np.asarray(a, float), (k,)) for a in (larg, fundo, branco, gira)]
        T = nrm(np.gradient(P, axis=0)); N = nrm(N - T * (N * T).sum(1, keepdims=True)); B = np.cross(N, T); cg, sg = np.cos(gira)[:, None], np.sin(gira)[:, None]; B, Nr = B * cg + N * sg, N * cg - B * sg; P = P if leito is None else P + N * leito.deita(P, B, N, larg, arco)[:, None]; c = np.linspace(-1, 1, col + 1); x, y, w, h = CELAS[cela][:4]; mmx, mmy = CELAS[cela][5:7]; i = i % CELAS[cela][4]
        pos = P[:, None] + B[:, None] * (c * .5)[None, :, None] * larg[:, None, None] + Nr[:, None] * ((.5 - c * c) * arco)[None, :, None] * larg[:, None, None]; nor = nrm(Nr[:, None] + B[:, None] * (c * min(.9, 3.2 * arco))[None, :, None]); tan = np.repeat(T[:, None], col + 1, 1)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = d / d[-1]; uu = u[0] + (u[1] - u[0]) * (c * .5 + .5); uu = 1 - uu if espelha else uu; vv = v[0] + (v[1] - v[0]) * q if len(v) == 2 else np.asarray(v, float); m = .75
        UV = np.stack(np.broadcast_arrays((x + (i + 0) * w + m + uu[None] * (w - 2 * m)) / LARGO, ((y + m + vv * (h - 2 * m)) / ALTO)[:, None]), -1)
        al = ao_longo[0] + (ao_longo[1] - ao_longo[0]) * q; F = np.stack(np.broadcast_arrays(fundo[:, None], num, branco[:, None], al[:, None] + 0 * c[None]), -1)
        inclina = (larg / mmx) / max(d[-1] / max(abs(v[-1] - v[0]), 1e-3) / mmy, 1e-3) * (-1 if espelha else 1); G = np.stack(np.broadcast_arrays(np.full((k, 1), tipo / 3.), np.clip(inclina[:, None] * .25 + .5, 0, 1), np.clip(larg / 25, 0, 1)[:, None], 0 * c[None]), -1)
        a = (np.arange(k - 1)[:, None] * (col + 1) + np.arange(col)).ravel(); I = np.concatenate([np.stack([a, a + col + 1, a + 1], 1), np.stack([a + 1, a + col + 1, a + col + 2], 1)]); r = lambda A: A.reshape(-1, A.shape[-1]); s._poe(r(pos), r(nor), r(tan), r(UV), r(F), r(G), I, o)
    def manto(s, P, N, T, x, y, fundo=1., num=.5, branco=0., al=.5, o=0., tipo=CASCO):
        """The mass: a net of points (a, b, 3), the strands along b; x, y: where each stands in the person's own picture."""
        a, b = P.shape[:2]; full = lambda z: np.broadcast_to(z, (a, b)); UV = np.stack([full(x) / MANTO_L, full(y) / MANTO_A], -1); F = np.stack([full(fundo), full(num), full(branco), full(al)], -1); G = np.stack([full(tipo / 3.), full(.5), full(.5), full(1.)], -1)
        r = lambda A: A.reshape(-1, A.shape[-1]); s._poe(r(P), r(N), r(T), r(UV), r(F), r(G), pecas(a, b), o)
    def junta(s):
        """The fine ones are blended in the order they are written: from the skin outward (o)."""
        s.i = [s.i[k] for k in np.argsort(s.ord, kind='stable')]; return dict(p=np.concatenate(s.p), n=np.concatenate(s.n), t=np.concatenate(s.t), uv=np.concatenate(s.uv), f=np.concatenate(s.f), g=np.concatenate(s.g), i=np.concatenate(s.i))




# ------------------------------------------------------------------ hers: parted, waved, gathered at the nape ------------------------------------------------------------------
# the edge of the mass (numbers of the clay): from the parting down over the corner of the forehead, over the upper third of the ear and behind it to the nape
FRENTE = [(.3, 57.5, 80), (18, 56, 79), (39, 45, 71.5), (57, 22.5, 57), (68.5, 1.5, 36), (75, -9, 14), (77.5, -11.5, -6), (75, -16, -31), (63.5, -31, -56), (43, -45, -76), (12, -46, -90)]
LADO, MARGEM, FORA = 832, 3, 12.  # the picture of a side: its width in points, the points left free at its edges, the millimetres of skin before the hairline that it keeps


class Penteado:
    """One side of her hair. Its plan: S, from the brow (0) to the parting's far end (1); T, along the strands, from the parting (0) to the knot (1). First the ground: the skull, and the ear, over which the
    hair is a sheet drawn tight. On it the mass, that rises from the skin little by little; the waves, forty millimetres from crest to crest, that swing the strands to and fro and lift them; the locks,
    each lying on the one below it, each a little before or after the wave; and the cuts inside a lock."""
    def __init__(s, Cp, sg, H, pele, seed):
        import cabeca as cb
        from scipy.interpolate import CubicSpline, RectBivariateSpline as RB
        from scipy.ndimage import gaussian_filter
        s.sg, s.H, C, e = sg, H, Cp.C, Cp.e; s.w, s.h = LADO // 2, MANTO_A // 2; G = [FRENTE] + cb.GUIAS[1:]; selo = hashlib.md5((cb.FONTE + repr(sorted(Cp.P.items())) + repr((G, sg, pele['v'].sum(), 11))).encode()).hexdigest()[:10]; arq = os.path.join(tempfile.gettempdir(), 'chao-%s.npz' % selo); A, B = np.linspace(-.07, 1, 268), np.linspace(0, 1, 300)
        if os.path.exists(arq): Z = np.load(arq); Q, N, u = Z['Q'], Z['N'], Z['u']
        else:
            Gm = np.array([cb.fita(g, 3, 80) for g in G]) * [sg, 1, 1]; liso = CubicSpline(np.linspace(0, 1, len(Gm)), Gm); a, b = np.linspace(-.07, 1, 108), np.linspace(0, 1, 90); P = np.where(a[:, None, None] >= 0, liso(np.maximum(a, 0)), liso(0.) + a[:, None, None] * (liso(.03) - liso(0.)) / .03); P = np.stack([np.stack([np.interp(b, np.linspace(0, 1, 80), P[i, :, k]) for k in range(3)], 1) for i in range(len(a))])
            with cb.SemOrelha(C): q, n = C.pousa(P.reshape(-1, 3), 8)
            q, n = q.reshape(P.shape) * e, n.reshape(P.shape); n = nrm(np.stack([gaussian_filter(n[..., k], 1.5, mode='nearest') for k in range(3)], -1)); fino = lambda V: np.stack([RB(a, b, V[..., k], kx=3, ky=3, s=0)(A, B) for k in range(3)], -1); Q, N = fino(q), nrm(fino(n)); u = s.orelha_por_baixo(Q, pele, A, B); np.savez(arq, Q=Q, N=N, u=u)
        # the ground: where the ear lifts it, its own way out
        s.u = u; g = Q + np.array([sg, 0, 0.]) * u[..., None]; k = np.cross(np.gradient(g, axis=0), np.gradient(g, axis=1)); k = nrm(k) * np.sign((k * N).sum(-1, keepdims=True)); w = sst(.5, 4, u)[..., None]; N = nrm(np.stack([gaussian_filter((N * (1 - w) + k * w)[..., i], 3, mode='nearest') for i in range(3)], -1)); falta = np.clip(.12 - Cp.couro(g.reshape(-1, 3)).reshape(u.shape), 0, 1.6) * (1 - w[..., 0]); g = g + N * gaussian_filter(falta, 2.5, mode='nearest')[..., None]
        da = np.linalg.norm(np.gradient(g, A, axis=0), axis=-1); D = np.cumsum(np.where(A[:, None] > 0, da, 0), 0) * (A[1] - A[0]); D = np.where(A[:, None] > 0, D, A[:, None] * 170); L = np.cumsum(np.linalg.norm(np.gradient(g, B, axis=1), axis=-1), 1) * (B[1] - B[0]); mm = gaussian_filter(da, 3); s.mref = D[:, np.argmin(np.abs(B - .33))]; s.A = A; s.tot = float(s.mref[-1])
        # and from here on everything is asked at the points of the picture (half of them)
        s.Sx = np.interp((np.arange(s.w) + .5) * 2, *s.regua()); s.Ty = (np.arange(s.h) + .5) / s.h; i, j = np.meshgrid((s.Sx + .07) / (A[1] - A[0]), s.Ty * (len(B) - 1), indexing='ij'); s.G, s.N, s.D, s.L, s.mm, s.u = le(g, i, j), nrm(le(N, i, j)), le(D, i, j), le(L, i, j), le(mm, i, j), le(u, i, j); s.fL = np.gradient(s.L, s.Ty, axis=1); s.entalha(np.random.default_rng(seed))
    def regua(s): x = MARGEM + (s.mref + FORA) / (s.tot + FORA) * (LADO - 2 * MARGEM); return x, s.A  # where each S stands in the picture
    def px(s, S): x, A = s.regua(); return np.interp(S, A, x)
    def orelha_por_baixo(s, Q, pele, A, B):
        """How far the ear lifts the sheet (mm, sideways): stretched from the temple to behind it, three times tighter along the strands than across."""
        import barro as ba
        from scipy.ndimage import gaussian_filter
        sg, v, f, res, z0, y0, w, h = s.sg, pele['v'], pele['f'], .5, -90, -60, 320, 220; m = (pele['zona'][f] == 6).any(1) & ((v[f][:, :, 0] * sg).min(1) > 20); X = np.ascontiguousarray(np.stack([(v[:, 2] - z0) / res, (v[:, 1] - y0) / res, -v[:, 0] * sg], 1), F32); Z = np.full(w * h, 1e30, F32); f = np.ascontiguousarray(f[m], np.int32); ba.lib().traca(_p(X), _p(f), _l(len(f)), _l(w), _l(h), _p(Z), None, None); X = np.where(Z > 1e20, -60., -Z).reshape(h, w)
        ob = le(X, (Q[..., 1] - y0) / res - .5, (Q[..., 2] - z0) / res - .5) + 1.0 - Q[..., 0] * sg; ob = np.where((ob < -30) | (Q[..., 2] < z0) | (Q[..., 1] < y0), -1., ob); ob[:, B > .8] = -1; da = np.linalg.norm(np.gradient(Q, axis=0), axis=-1); db = np.linalg.norm(np.gradient(Q, axis=1), axis=-1); c = lambda a: np.ascontiguousarray(a, F32); u, ob, wa, wb = c(np.maximum(ob, 0)), c(ob), c(.75 / da ** 2), c(.8 / db ** 2)
        lib().estica(_p(u), _p(ob), _p(wa), _p(wb), _l(u.shape[0]), _l(u.shape[1]), _f(.0005), _l(900)); fim = np.where((ob > 0).any(1), B[ob.shape[1] - 1 - np.argmax(ob[:, ::-1] > 0, 1)], 0); fim = gaussian_filter(np.where(fim > 0, fim, fim.max()), 4, mode='nearest')[:, None]; u = u * (1 - .85 * sst(fim + .005, fim + .085, B[None]))  # (behind the ear it falls back to the head: a sheet of hair does not hang in the air)
        for _ in range(6): u = np.maximum(gaussian_filter(u, (2.2, 2.6), mode='nearest'), ob)
        return gaussian_filter(u, (1.6, 2.0), mode='nearest')
    def entalha(s, r):
        from scipy.ndimage import gaussian_filter as gf
        H, D, L = s.H, s.D, s.L; S, T = np.meshgrid(s.Sx, s.Ty, indexing='ij'); s.orelha = tenso = gf((s.u > 1.5).astype(float), 10)
        # how thick: from nothing at the line of the parting; most over the ears, drawn in to the nape. And over an ear only a thin sheet, so that the outline comes down to it in one curve, without a waist above it
        V = np.interp(T, [0, .010, .03, .09, .20, .40, .55, .78, 1], [.15, 2.2, 4.8, 8.2, 10.4, 11.2, 9.2, 6.5, 5.6]) * np.interp(S, [0, .12, .3, .6, .85, 1], [.86, 1, 1.12, 1.1, 1., .92]) * H['volume']; V = np.where(s.u > .05, 1.2 + 1.6 * np.logaddexp(0, (V - s.u * np.abs(s.N[..., 0]) - 1.2) / 1.6), V); a = np.interp(T, [0, .2, .36, .46, .6, 1], [15, 14, 10, 5, 6, 6]); sobe = 1 - np.exp(-(np.maximum(D, 0) / a) ** 1.25)
        # the wave: its crests run along with the parting and the brow
        lam = H['comprida'] * (1 + .10 * np.sin(5.1 * T + 1 + s.sg)); fase = 2 * np.pi * (L / lam + .55 * S + .09 * np.sin(6 * S + 7 * T + s.sg) + .07 * np.sin(17 * S - 5 * T + 2 * s.sg)) + (0 if s.sg > 0 else 1.1); env = np.interp(T, [0, .04, .12, .45, .62, .8, 1], [0, .30, .9, 1, .6, .25, 0]) * np.interp(S, [-.07, 0, .06, .3, .65, .85, 1], [.5, .6, 1, 1, .8, .4, .1]) * (1 - .55 * tenso); s.balanco = H['balanco'] * env * np.sin(fase) / np.maximum(s.mm, 25)
        # the locks. Their borders wander along the strands; inside each, the borders of the smaller ones
        q = S - (.080 * sst(0, .5, T) + .085 * sst(.40, .97, T)) * np.exp(-np.maximum(S, 0) / .35); s.m = np.where(q > s.A[0], np.interp(q, s.A, s.mref), s.mref[0] + (q - s.A[0]) * 170); n = H['mechas']; tot = s.tot; p = np.cumsum(r.uniform(.55, 1.45, n + 1)); p = np.r_[-34., p[:-1] / p[-1] * (tot - 4) + 4, tot + 14]; bT = p[:, None] + np.concatenate([np.zeros((1, s.h)), curvas(r, n, s.h, 5, 2.6), np.zeros((1, s.h))]); bT = np.sort(bT, 0); sub = [bT[:1]]; dono = []
        for i in range(n + 1): k = max(1, int(round((p[i + 1] - p[i]) / r.uniform(4.6, 7.2)))); q = (np.arange(1, k) + r.uniform(-.28, .28, k - 1)) / k; q = np.sort(q); sub.append(bT[i] + (bT[i + 1] - bT[i]) * (q[:, None] + curvas(r, max(k - 1, 1), s.h, 5, .05)[:k - 1])); sub.append(bT[i + 1:i + 2]); dono += [i] * k
        s.sub = np.sort(np.concatenate(sub), 0); s.dono = np.array(dono); j = np.broadcast_to(np.arange(s.h)[None], s.m.shape)
        def corta(b, larg, forca):
            idx = np.clip((s.m[..., None] >= b.T[None]).sum(-1) - 1, 0, len(b) - 2); lo, hi = b[idx, j], b[idx + 1, j]; x = (s.m - lo) / np.maximum(hi - lo, .4); return idx, x, hi - lo, -(np.exp(-(s.m - lo) / larg) * forca[idx, j] + np.exp(-(hi - s.m) / larg * 1.6) * forca[idx + 1, j])
        i1, x1, l1, v1 = corta(bT, 1.7, np.clip(.62 + curvas(r, n + 2, s.h, 6, .42), .05, 1.15)); i2, x2, l2, v2 = corta(s.sub, .9, np.clip(.60 + curvas(r, len(s.sub), s.h, 6, .45), .03, 1.15)); amp, ph, alto = r.uniform(.55, 1.35, n + 2), r.normal(0, .62, n + 2), r.normal(0, .55, n + 2); a2 = r.normal(0, .28, len(s.sub) + 1)
        corpo = (1 - np.exp(-np.maximum(x1, 0) / .14)) * (1 - .75 * np.clip(x1, 0, 1) ** 1.5); corpo = (corpo - .45) * 1.5 * np.clip(l1 / 16, .3, 1.2); vivo = np.interp(T, [0, .07, .22, .9, 1], [.05, .45, 1, 1, .8]) * (1 - .35 * tenso) * np.clip(s.mm / 120, .22, 1)
        V = V + 1.1 * sst(.18, .50, S) * sst(.045, 0, T); s.liso = sobe * V; h = V + H['onda'] * env * amp[i1] * (np.cos(fase + ph[i1]) + .16 * np.cos(2 * fase + .9)) + vivo * (H['vinco'] * v1 + corpo + alto[i1] + H['sub'] * v2 + a2[i2]); s.alt = sobe * np.maximum(h, .15); s.alt = gf(s.alt, (.8, .8), mode='nearest')
        # where each point of the plan stands: it goes to and fro with the wave
        W = np.clip(S + s.balanco, -.07, 1); s.W = W; iw = np.interp(W, s.Sx, np.arange(s.w)); jw = j.astype(float); s.Gw, s.Nw = le(s.G, iw, jw), nrm(le(s.N, iw, jw)); s.P = s.forma(s.alt)
        # the form without its waves and locks gives the points of the mesh their way out and their way along; what the clay adds to it is a picture: how it leans across, along, the way of the strand, how open the place is
        lb = np.stack([gf((s.G + s.N * s.liso[..., None])[..., k], 4, mode='nearest') for k in range(3)], -1); Ta = nrm(np.gradient(lb, axis=1)); Nb = nrm(np.cross(np.gradient(lb, axis=0), Ta)); Nb *= np.sign((Nb * s.N).sum(-1, keepdims=True)); s.T0 = nrm(le(Ta, iw, jw)); s.N0 = nrm(le(Nb, iw, jw)); s.N0 = nrm(s.N0 - s.T0 * (s.N0 * s.T0).sum(-1, keepdims=True)); Bi = np.cross(s.N0, s.T0)
        manso = s.forma(gf(s.alt, (.6, 3.5), mode='nearest')); ds, dt = np.gradient(manso, axis=0), np.gradient(manso, axis=1); nf = np.cross(ds, dt); nf *= np.sign((nf * s.N0).sum(-1, keepdims=True)); c = np.maximum((nf * s.N0).sum(-1), 1e-9); d = lambda X, Y: (X * Y).sum(-1); tx, ty = d(nf, Bi) / c, d(nf, s.T0) / c; ln = d(dt, Bi) / np.maximum(d(dt, s.T0), 1e-9)
        f = lambda k: gf(s.alt, k, mode='nearest'); s.rel = np.clip((s.alt - f(9)) / 1.3, -1, 1); aberto = 1 + .17 * np.minimum(s.alt - f(9), 0) + .13 * np.minimum(s.alt - f(26), 0) + .05 * np.maximum(s.alt - f(9), 0); aberto = aberto * np.interp(T, [0, .012, .04, .94, 1], [.55, .74, 1, 1, .72]) * (1 - (1 - np.interp(D, [0, 7, 24], [.52, .74, 1])) * (1 - sst(.40, .48, T) * sst(.92, .66, T)));  # (the roots are dark: at the parting, at the brow, at the nape; over the ear there are none)
        s.relevo = np.stack([np.clip(tx / 2.4 + .5, 0, 1), np.clip(ty / 2.4 + .5, 0, 1), np.clip(ln / 2.4 + .5, 0, 1), np.clip(aberto, .12, 1.) ], -1).transpose(1, 0, 2)
        s.lisas = {k: s.forma(s.liso + gf(s.alt - s.liso, k, mode='nearest')) for k in (2.5, 6., 16.)}; m_ = s.lisas[6.]; q = nrm(np.cross(np.gradient(m_, axis=0), np.gradient(m_, axis=1))); s.Nm = q * np.sign((q * s.N0).sum(-1, keepdims=True))
    def forma(s, alt):
        """The points of the clay for a height: the two sides meet at the back under a line that wanders."""
        P = s.Gw + s.Nw * alt[..., None]; T = s.Ty[None]; x = -s.sg * (6.2 * sst(.80, 1, s.W) * sst(.0, .10, T) + 1.3 * sst(.16, .46, s.W) * sst(.05, 0, T)) + 1.3 * np.sin(8.5 * s.W + .3) * sst(0, .10, s.W) * sst(.12, 0, T) + 3.0 * np.sin(5.5 * T + .6) * sst(.72, 1, s.W) * sst(0, .2, T) * sst(1, .8, T); return P + np.stack([x, 0 * x, 0 * x], -1)
    def lugar(s, S, T): return np.interp(S, s.Sx, np.arange(s.w)), np.asarray(T, float) * s.h - .5
    def fio(s, m, T):
        """Where (S) a strand that has m millimetres of hair between itself and the brow stands at each T; both (strands, points)."""
        j = np.clip((T * s.h).astype(int), 0, s.h - 1); R = np.empty(m.shape); [R.__setitem__((slice(None), k), np.interp(m[:, k], s.m[:, j[k]], s.Sx)) for k in range(m.shape[1])]; return R
    def ponto(s, S, T, alto):
        """On the mass, so many millimetres over it: the place and the way out."""
        i, j = s.lugar(S, T); n = nrm(le(s.Nm, i, j)); return le(s.lisas[2.5], i, j) + n * np.asarray(alto, float)[..., None], n


def manto_dela(M, r):
    """The strands of a side, one by one, in its own picture: the long ones, that go with their lock from the parting (or from the brow, where they are born) to the knot; the short fine ones of the brow, the
    temple and the nape, that lose themselves in the skin; and the few that cross the others."""
    q = Quadro(LADO, MANTO_A); K = 100; T = np.linspace(0, 1, K); jt = np.clip((T * M.h).astype(int), 0, M.h - 1); nc = len(M.sub) - 1; pxmm = lambda S, j: (LADO - 2 * MARGEM) / (M.tot + FORA) * np.interp(S, M.A, np.gradient(M.mref, M.A)) / np.maximum(le(M.mm, np.interp(S, M.Sx, np.arange(M.w)), np.broadcast_to(j, S.shape)), 12.)
    def lean(S): i = np.interp(S, M.Sx, np.arange(M.w)); mm = le(M.mm, i, np.broadcast_to(jt[None], S.shape)); fl = le(M.fL, i, np.broadcast_to(jt[None], S.shape)); return np.clip(np.gradient(S, axis=1) * mm / np.maximum(fl / (K - 1), .3), -1.1, 1.1) * M.sg
    def longos(n, raio, z0, z1, anda, parte, cruza=0.):
        larg = np.maximum((M.sub[1:] - M.sub[:-1]), .1)[:, int(.33 * M.h)] * np.interp(.5 * (M.sub[1:] + M.sub[:-1])[:, int(.33 * M.h)], [-30, 0, 16, 30], [2.2, 2.2, 1.6, 1.]); c = r.choice(nc, n, p=larg / larg.sum()); x = r.random(n)[:, None]; lo, hi = M.sub[c][:, jt], M.sub[c + 1][:, jt]; junta = .18 * sst(.1, .9, T)[None]; m = lo + (x * (1 - junta) + .42 * junta) * (hi - lo) + curvas(r, n, K, 5, anda) + curvas(r, n, K, 15, anda * .22) + (curvas(r, n, K, 3, cruza) if cruza else 0); S = M.fio(m, T); i = np.interp(S, M.Sx, np.arange(M.w))
        t0 = np.where(r.random(n) < parte, r.uniform(0, .75, n), r.uniform(0, 1, n) ** 2 * .0034)[:, None]; t1 = np.where(r.random(n) < parte, np.minimum(1, t0[:, 0] + r.uniform(.25, .7, n)), 1.02)[:, None]; nasce = .080 - .062 * r.random(n)[:, None] ** 1.5; vivo = (S > nasce) & (T[None] >= t0) & (T[None] <= t1); ini = np.where(vivo.any(1), np.argmax(vivo, 1), K - 1) / (K - 1); u = np.maximum(T[None] - np.maximum(ini[:, None], t0), 0) * 230; fim = np.maximum(t1 - T[None], 0) * 230
        rr = r.uniform(*raio, n)[:, None] * np.where(vivo, np.clip(np.where(ini[:, None] < .02, .62 + u / 9, .30 + u / 30), 0, 1) * np.clip(.3 + fim / 22, 0, 1), 0) * pxmm(S, jt[None]); rel = le(M.rel, i, np.broadcast_to(jt[None], S.shape)); z = z0 + (z1 - z0) * r.random(n)[:, None] ** .9 + .17 * rel - .12 * sst(.02, 0, T)[None]; cor = r.normal(0, .17, nc + 1)[c]; num = np.clip(.5 + cor + r.uniform(-.34, .34, n), .02, .98); S = np.where(np.arange(K)[None] < np.argmax(vivo, 1)[:, None], np.take_along_axis(S, np.argmax(vivo, 1)[:, None], 1), S); q.fios(M.px(S), T[None] * MANTO_A, rr, np.clip(z, .01, .9), lean(S), num)
    longos(3000, (.070, .105), .08, .50, .8, .2); longos(2300, (.048, .078), .30, .80, 1.3, .5); longos(330, (.040, .062), .66, .88, 1.6, 1., 3.6)
    # the fine ones, each from its own place: x inward from the line of the brow, y along it (mm)
    def curtos(t0, x0, ang0, ang1, compr, raio, z):
        n = len(t0); k = 12; u = np.linspace(0, 1, k); a = np.radians(ang0[:, None] * (1 - u) ** 1.4 + ang1[:, None] * (1 - (1 - u) ** 1.4)) + curvas(r, n, k, 3, .10); d = compr[:, None] / (k - 1); X = x0[:, None] + np.cumsum(np.sin(a), 1) * d; Y = np.cumsum(np.cos(a), 1) * d; j0 = np.clip((t0 * M.h).astype(int), 0, M.h - 1); z_ = np.argmin(np.abs(M.Sx)); mm = M.mm[z_, j0][:, None]; fl = M.fL[z_, j0][:, None]; S = X / mm; Tq = t0[:, None] + Y / fl; j = np.clip(Tq * M.h, 0, M.h - 1); rr = raio[:, None] * np.clip((1 - u) / .55, .22, 1)[None] * np.clip(.6 + u * 4, 0, 1)[None] * (Tq < 1) * pxmm(S, j)
        z = z * np.interp(t0, [0, .025, .080], [.46, .60, 1]); q.fios(M.px(S), Tq * MANTO_A, rr, np.clip(z[:, None] + 0 * u, 0, .9), np.clip(.62 * np.tan(np.clip(a, -.87, .87)), -1.2, 1.2) * M.sg, r.uniform(.25, .98, n))  # (in the light they lean less than they are drawn: strand against strand at forty degrees would shine as a net; and at the corner of the parting they are in its shade, under the long ones)
    ex = lambda n, k: np.minimum(r.exponential(k, n), 9.)
    # (at the brow, in groups of different breadths, none as thick as the next)
    grupos = ((.022, .016, 1.), (.085, .030, .8), (.150, .018, .55), (.215, .034, 1.), (.300, .024, .9), (.360, .020, .6)); peso = np.array([g[1] * g[2] for g in grupos]); g = r.choice(len(grupos), 1000, p=peso / peso.sum()); c, l = np.array([k[:2] for k in grupos])[g].T; t0 = np.clip(np.r_[c + r.normal(0, 1, len(c)) * l, r.uniform(0, .43, 980)], .001, .45); n = len(t0); longe = r.random(n) < .55; vira = np.interp(t0, [0, .07, .17, .30, .45], [1.15, 1.35, 2.1, 2.3, 1.7])  # (vira: seen from before, the temple shows a third of what it has)
    curtos(t0, np.maximum(np.where(longe, r.uniform(-1.5, 4, n) - ex(n, 1.6) * vira, r.uniform(0, 3, n) - ex(n, 2.5) * vira), -11.), r.uniform(20, 74, n), r.uniform(4, 20, n), np.where(longe, r.uniform(16, 42, n), r.uniform(4, 14, n)), r.uniform(.020, .042, n), r.uniform(.55, .85, n))
    # (and the comb of the brow: those that make the line, each born at its own place in the skin and leaning into the mass — the line is where they begin, and nothing else draws it)
    n = 1360; t0 = r.uniform(.0, .44, n) ** 1.05; fora = np.interp(t0, [0, .07, .17, .30, .44], [4.2, 5., 7.5, 8., 5.]); curtos(t0, -fora + (10 + fora) * r.random(n) ** .62 + 1.6 * np.sin(61 * t0 + 2 * np.sin(23 * t0)), r.uniform(34, 62, n) * np.interp(t0, [0, .03, .10, .5], [.45, .6, 1, .72]), r.uniform(8, 22, n), r.uniform(20, 58, n), r.uniform(.055, .092, n), r.uniform(.34, .74, n))
    # (before the ear, a few that go down; at the nape, the down that climbs to the knot)
    n = 70; curtos(r.uniform(.31, .40, n), r.uniform(-1, 3, n), r.uniform(-62, -14, n), r.uniform(-50, 5, n), r.uniform(5, 15, n), r.uniform(.016, .032, n), r.uniform(.5, .8, n)); n = 640; t0 = .985 - .345 * r.uniform(0, 1, n) ** 1.6; curtos(t0, r.uniform(-1, 4, n) - ex(n, 2.4), r.uniform(12, 66, n), r.uniform(0, 16, n), r.uniform(6, 26, n), r.uniform(.016, .034, n), r.uniform(.45, .8, n))
    S, T_ = np.meshgrid(np.interp((np.arange(LADO) + .5), *M.regua()), (np.arange(MANTO_A) + .5) / MANTO_A); q.fecha(sst(.018, .078, S + .010 * np.sin(37 * T_ + 9 * np.sin(11 * T_)) + .006 * np.sin(151 * T_ + 5 * np.sin(23 * T_)) + .030 * sst(.42, .60, T_) + .036 * sst(.13, .02, T_)) * sst(0, .0042, T_ - (.0010 * np.sin(23 * S + 1) + .0008 * np.sin(71 * S) - .001) - .010 * sst(.07, 0, S) + .0044 * sst(.04, .30, S))); return q.reduz()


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


class Couro:
    """How far each place is from the skin as it is drawn (the mesh, without its ears): the field and the mesh differ by a millimetre where the scalp is thick with hair."""
    def __init__(s, S):
        from scipy.spatial import cKDTree
        import barro as ba
        n = ba.normais(S['v'], S['f']); m = S['zona'] != 6; s.v, s.n, s.t = S['v'][m], n[m], cKDTree(S['v'][m]); raiz = np.where(~m)[0]; raiz = raiz[s(S['v'][raiz]) < 3.]; s.v, s.n = np.concatenate([s.v, S['v'][raiz]]), np.concatenate([s.n, n[raiz]]); s.t = cKDTree(s.v)  # (but with the foot of the ear, where it leaves the head)
    def __call__(s, p): d, k = s.t.query(p, k=5); w = 1 / (d + .4) ** 2; return (((p[:, None] - s.v[k]) * s.n[k]).sum(-1) * w).sum(1) / w.sum(1)


def sobre(g, P, N, alto, teto=6.):
    """Points of the skull, along their way out, to so many millimetres over the skin as it is. g: what says how far it is."""
    q, n = np.asarray(P, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3); a = np.broadcast_to(alto, P.shape[:-1]).ravel(); t = np.zeros(len(q))
    for _ in range(6): t = np.clip(t + (a - g(q + n * t[:, None])), -1.5, teto)
    return (q + n * t[:, None]).reshape(P.shape)


class Chapas:
    """Flat pieces as they are drawn (the skin's, those of a mass of hair): how far out of them a point is, along its own way out. Slower than Couro, and exact: in the hollow of a temple they stand before the round form."""
    def __init__(s, v, f, teto=1.5, solto=None): s.a = s.b = s.c = s.n = np.zeros((0, 3)); s.teto, s.solto = teto, solto; s.mais(v, f)
    def mais(s, v, f):
        from scipy.spatial import cKDTree
        a, b, c = (np.asarray(v, float)[f[:, k]] for k in range(3)); s.a, s.b, s.c, s.n = [np.concatenate(x) for x in ((s.a, a), (s.b, b), (s.c, c), (s.n, nrm(np.cross(b - a, c - a))))]; s.t = cKDTree((s.a + s.b + s.c) / 3)
    def junto(s, o): k = len(o.a); s.mais(np.concatenate([o.a, o.b, o.c]), np.arange(3 * k).reshape(3, k).T); return s
    def __call__(s, p, n, longe=4.):
        j = s.t.query(p, k=min(12, len(s.a)))[1]; fora = np.full(len(p), 9.); dot = lambda x, y: (x * y).sum(1)
        for i in j.T: a, b, c, m = s.a[i], s.b[i], s.c[i], s.n[i]; q = dot(n, m); t = dot(p - a, m) / np.where(np.abs(q) < .3, np.nan, q); h = p - n * t[:, None]; ok = (dot(np.cross(b - a, h - a), m) > -1e-6) & (dot(np.cross(c - b, h - b), m) > -1e-6) & (dot(np.cross(a - c, h - c), m) > -1e-6) & (np.abs(t) < longe); fora = np.where(ok, np.minimum(fora, np.nan_to_num(t, nan=9.)), fora)
        return fora
    def deita(s, P, B, N, larg, arco, folga=.08):
        """How much each point of a ribbon rises so that these pieces come through it nowhere: neither at its middle nor at its edges, nor between one point and the next. No more
        than a little (teto): a lock that would have to climb a wall goes into it, as a lock does; and far away, where the mass is smoother than the clay the lock follows, no higher over it than solto."""
        k = len(P); sobe = np.zeros(k); i, t = np.concatenate([np.stack([np.arange(k - 1), np.full(k - 1, x)]) for x in (0., 1 / 3, 2 / 3, 1.)], 1); i = i.astype(int); mix = lambda A: A[i] * (1 - t.reshape((-1,) + (1,) * (A.ndim - 1))) + A[i + 1] * t.reshape((-1,) + (1,) * (A.ndim - 1)); n, b, w = nrm(mix(N)), mix(B), mix(larg); x = np.tile(np.array([-.5, -.25, 0, .25, .5]), len(i)); lado = lambda A: np.repeat(A, 5, 0); n, b, w = lado(n), lado(b), lado(w)
        for _ in range(4):
            p = lado(mix(P + N * sobe[:, None])) + b * (w * x)[:, None] - n * (.5 * arco * w)[:, None]; f = np.clip(folga - s(p, n), 0, 1.5).reshape(-1, 5).max(1); g = np.zeros(k); np.maximum.at(g, i, f * (t < 1)); np.maximum.at(g, i + 1, f * (t > 0))
            if g.max() < .02: break
            sobe = np.minimum(sobe + g, s.teto)
        sobe = ladeira(P, sobe)
        if s.solto: d = s(P + N * sobe[:, None], nrm(N), 7.); sobe = sobe - np.clip(np.where(d < 8, d, 0) - s.solto, 0, 7)
        return sobe


def pecas(a, b): j = np.arange((a - 1) * b).reshape(a - 1, b)[:, :-1].ravel(); return np.concatenate([np.stack([j, j + 1, j + b], 1), np.stack([j + 1, j + b + 1, j + b], 1)])  # a net of points a × b, cut in pieces


def levanta(P, N, mede, W, vezes, minimo):
    """A net raised along its ways out until every piece of it stands clear (mede: how much is missing at so many places)."""
    T = pecas(*P.shape[:2]); p, n = P.reshape(-1, 3).copy(), N.reshape(-1, 3); em = lambda A: np.einsum('ki,tij->tkj', W, A[T]).reshape(-1, 3)
    for _ in range(vezes):
        f = mede(em(p), nrm(em(n))).reshape(len(T), -1); sobe = np.zeros(len(p))
        for i in range(3): np.maximum.at(sobe, T[:, i], (f * np.minimum(W[:, i] * 2.2, 1)).max(1))
        if sobe.max() < minimo: break
        p += n * sobe[:, None]
    return p.reshape(P.shape)


def assenta(g, P, N, folga, chapas=None, folga_c=.12):
    """A net of flat pieces over a round skin: raised where the skin would come through the middle of a piece, until none does; at last (chapas) the exact question, asked closer. Given in the order in which it is drawn: the pieces are
    cut the same way."""
    W = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [1, 1, 0], [0, 1, 1], [1, 0, 1]], float); W /= W.sum(1, keepdims=True)
    if g is not None: P = levanta(P, N, lambda x, n: np.clip(folga - g(x), 0, 1.5), W, 6, .03)
    if chapas is None: return P
    a, b = np.meshgrid(np.arange(7), np.arange(7)); k = a + b < 7; return levanta(P, N, lambda x, n: np.clip(folga_c - chapas(x, n), 0, 1.), np.stack([a[k], b[k], 6 - a[k] - b[k]], 1) / 6., 5, .02)


def ladeira(P, a, passo=.15):
    """What rises along a line rises little by little, so many millimetres a millimetre: where the points of a ribbon stand close, a step between two of them would be a riser that takes the light by itself."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return (a[None] - passo * np.abs(d[:, None] - d[None])).max(1)


def folga_da_corda(P):
    """How far each point must stand off a round head so that the straight piece between it and the next does not cut into it."""
    d = np.linalg.norm(np.diff(P, axis=0), axis=1); m = np.maximum(np.r_[d, 0], np.r_[0, d]); return ladeira(P, m * m / (8 * 72))


def onde_vira(P, mm, graus):
    """Which points of a finely drawn line are enough for it: one every so many millimetres, and one more for every so many degrees that it turns."""
    d = np.diff(P, axis=0); c = np.linalg.norm(d, axis=1); d = d / np.maximum(c[:, None], 1e-9); v = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))); w = np.r_[0, np.cumsum(c / mm + (np.r_[0, v] + np.r_[v, 0]) / 2 / graus)]; return np.unique(np.round(np.interp(np.linspace(0, w[-1], max(3, int(round(w[-1]))) + 1), w, np.arange(len(P)))).astype(int))


# how fine her mass is at each level: where its lines stand across (S), how many along (T); the band at the edge, where the strands are mixed with the skin; the knot's rings; how smooth the clay is taken (mm)
DELA = [dict(S=(0, .022, .048, .080, .118, .16, .21, .265, .325, .39, .46, .535, .615, .70, .79, .89, 1.), T=50, beira=(-.062, -.036, -.012, .014, .056), bT=42, no=(9, 46), liso=2.5),
        dict(S=(0, .035, .09, .16, .25, .36, .49, .64, .81, 1.), T=26, beira=(-.05, -.008, .045), bT=18, no=(8, 28), liso=6.),
        dict(S=(0, .07, .16, .28, .43, .62, .82, 1.), T=17, beira=(), bT=0, no=(6, 18), liso=16.)]


def coque(Cp, H):
    """The knot: a rope of two strands, twisted, wound once and a half on itself, its end tucked under. Its axis, and for each strand its middle, its frame and its thickness, by t (0 … 1)."""
    import cabeca as cb
    C = Cp.C
    with cb.SemOrelha(C): q, n = C.pousa(np.array([[1.5, -33., -125.]]), 9)
    ez = nrm(np.array([.04, -.34, -1.])); c = q[0] + ez * 6; ex = nrm(np.cross([0, 1., 0], ez)); ey = np.cross(ez, ex); t = np.linspace(0, 1, 120); a = 2.6 + 2 * math.pi * 1.72 * t; R = (np.interp(t, [0, .5, .8, 1], [20.5, 18.6, 9.5, 3.4]) + .8 * np.sin(5.1 * t + 1)) * H['no']; z = np.interp(t, [0, .10, .45, .62, .85, 1], [-7, 0, 1.6, 4.0, 5.2, 1.0]) * H['no']
    e1 = ex * (np.cos(a) * 1.04)[:, None] + ey * (np.sin(a) * .96)[:, None]; eixo = c + e1 * R[:, None] + ez * z[:, None]; F = []
    for j in range(2):
        b = a * 1.9 + j * math.pi; g = np.interp(t, [0, .1, .7, 1], [.7, 1, .9, .55]) * H['no']; Q = eixo + (e1 * np.cos(b)[:, None] + ez * np.sin(b)[:, None]) * (4.4 * g)[:, None]; T = nrm(np.gradient(Q, axis=0)); n0 = nrm(Q - eixo + ez * 2.2); n0 = nrm(n0 - T * (n0 * T).sum(1, keepdims=True)); F.append(dict(Q=Q * Cp.e, T=T, n=n0, b=np.cross(T, n0), r=7.3 * g * (1, .92)[j] * Cp.e))
    return dict(t=t, c=c * Cp.e, ez=ez, ex=ex, ey=ey, e=Cp.e, F=F)


def volta(K, j, ti, fi, alto=0.):
    """A point of the rope: strand j, at ti along it and fi round it."""
    F = K['F'][j]; i = lambda V: np.stack([np.interp(ti, K['t'], V[:, x]) for x in range(3)], -1); n = nrm(i(F['n']) * np.cos(fi)[..., None] + i(F['b']) * np.sin(fi)[..., None]); return i(F['Q']) + n * (np.interp(ti, K['t'], F['r']) + alto)[..., None], n, nrm(i(F['T']))


NO_X, NO_L = 1664, 192  # the knot's place in her picture


def manto_coque(r):
    """The strands of the rope and their relief: round it, across the picture (it closes on itself); along it, down."""
    from scipy.ndimage import gaussian_filter as gf
    q = Quadro(NO_L, MANTO_A, volta=True); K = 90; v = np.linspace(-.02, 1.02, K); n = 900; torce = .55 * v + .05 * np.sin(9 * v)  # (the strands of a twisted rope go a little round it)
    b = np.sort((np.arange(7) + r.uniform(-.25, .25, 7)) / 7); bw = b[:, None] + curvas(r, 7, K, 5, .016); i = r.integers(0, 7, n); x = r.random(n)[:, None]; lo, hi = bw[i], np.where((i < 6)[:, None], bw[(i + 1) % 7], bw[0][None] + 1); u = lo + (.08 + .84 * x) * (hi - lo) + curvas(r, n, K, 6, .012) + torce[None]; rr = r.uniform(.09, .14, n)[:, None] * NO_L / 43 * np.clip(.4 + np.minimum(v + .02, 1.02 - v) * 9, 0, 1)[None]; prof = 1 - np.abs(2 * x - 1) ** 2.2
    q.fios(u * NO_L, v[None] * MANTO_A, rr, np.clip(.10 + .40 * r.random((n, 1)) + .36 * prof, 0, .9), -np.gradient(u, axis=1) * 43 / (190 / (K - 1)), np.clip(r.normal(0, .14, 7)[i] + r.uniform(.2, .8, n), .02, .98)); q.fecha(np.ones((MANTO_A, NO_L), F32)); im = q.reduz()
    w, h = NO_L // 2, MANTO_A // 2; X = (np.arange(w) + .5) / w; Y = (np.arange(h) + .5) / h; bj = np.stack([np.interp(Y, v, k) for k in bw]); tq = np.interp(Y, v, torce); d = ((X[None] - tq[:, None])[..., None] - bj.T[:, None] + .5) % 1 - .5; perto = np.sort(np.abs(d), -1)[..., 0] * 43; alt = -.9 * np.exp(-perto / 1.1); alt = gf(alt, (2, 1), mode=('nearest', 'wrap')); tx = np.gradient(np.pad(alt, ((0, 0), (1, 1)), mode='wrap'), axis=1)[:, 1:-1] / (43 / w); ty = -np.gradient(alt, axis=0) / (190 / h)
    f = lambda z: np.clip(z / 2.4 + .5, 0, 1); return im, np.stack([f(tx), f(ty), np.full_like(tx, .5), np.clip(1 + .55 * alt, .2, 1)], -1)


def dela(Cp, H, k, seed=8):
    """Her hair at a level: the mass, its edge, the locks over it, the knot, and what escaped."""
    r = np.random.default_rng(seed); A = Fitas(); lv = DELA[k]; n = lambda a: int(round(a * (1, .32, 0)[k])); L = (1, 1.5, 2.2)[k]; seg = lambda mm: max(5 - k, int(round(mm / (8, 16, 30)[k]))); cor = dict(branco=H['branco']); K = Cp.no = getattr(Cp, 'no', None) or coque(Cp, H)
    leitos = []; reto = lambda N, q: nrm(N * np.stack([1 - .85 * q, 1 + 0 * q, 1 + 0 * q], 1))  # (reto: where the two sides meet a lock lies flat over the line, not leaning into it)
    for sg in (1, -1):
        M = Cp.pl[sg]; X0 = 0 if sg > 0 else LADO; Pl = M.lisas[lv['liso']]
        def rede(S, T, sobre):
            S, T = np.meshgrid(np.asarray(S, float), T, indexing='ij'); i, j = M.lugar(S, T); no_ar = sobre * sst(.10, -.01, S); P = le(Pl, i, j); N = nrm(le(M.N0, i, j)); u = le(M.u, i, j); P = P + N * (.06 + no_ar + (.45, 1.0, 1.8)[k] * sst(1, 6, u))[..., None]; return S, T, P + (assenta(Cp.couro, P[::sg], N[::sg], (.10, .22, .60)[k])[::sg] - P) * sst(2.5, .6, u)[..., None], N, nrm(le(M.T0, i, j))  # (over the ear the sheet is already out of it)
        T = np.interp(np.linspace(0, 1, lv['T']), [0, .06, .12, 1], [0, .022, .075, 1]); S, T, P, N, Tg = rede(lv['S'], T, .22); A.manto(P[::sg], N[::sg], Tg[::sg], (X0 + M.px(S))[::sg], T * MANTO_A, branco=H['branco'], al=T, num=.5, fundo=(1 - .75 * sst(.84, .98, S) * sst(.07, .015, T))[::sg]); leito = Chapas(P[::sg].reshape(-1, 3), pecas(*P.shape[:2]), (1.5, .8, .6)[k], (None, 1.4, 1.2)[k]); leitos.append(leito)
        if lv['beira']: T = np.interp(np.linspace(0, 1, lv['bT']), [0, .5, 1], [0, .42, 1]); S, T, P, N, Tg = rede(lv['beira'], T, .30); A.leve.manto(assenta(None, (P + N * .05)[::sg], N[::sg], 0, leito, .06), N[::sg], Tg[::sg], (X0 + M.px(S))[::sg], T * MANTO_A, branco=H['branco'], al=T, num=.5, o=0)
        abre = lambda S, t: le(M.relevo[..., 3], np.asarray(t) * M.h - .5, np.interp(S, M.Sx, np.arange(M.w))); nc = len(M.sub) - 1; larga = np.maximum(M.sub[1:, int(.33 * M.h)] - M.sub[:-1, int(.33 * M.h)], .1); peso = larga * (np.arange(nc) > 1); peso = peso / peso.sum()
        # the locks that lie on it: each goes with one of the clay's, leaves it by a millimetre or two in the middle and comes down again
        for camada, (q, cela, compr, alto, fundo) in enumerate(((n(19), 'cheia', None, (.10, .80), .95), (n(21), 'media', None, (.30, 1.35), 1.), (n(18), 'rala', (.40, .85), (.55, 2.1), 1.04))):
            for j in range(q):
                c = r.choice(nc, p=peso); d = r.uniform(*compr) if compr else 1.; t0 = r.uniform(.05, 1.02 - d) if compr else .001 + .004 * r.random(); a1 = min(t0 + d, .995); t = np.linspace(t0, a1, 140); u = np.linspace(0, 1, 140); jt = np.clip((t * M.h).astype(int), 0, M.h - 1); m = .5 * (M.sub[c][jt] + M.sub[c + 1][jt]) + r.normal(0, 1.4) + np.interp(t, np.linspace(t0, a1, 4), r.normal(0, (1.8, 2.6, 3.4)[camada], 4)); S = np.maximum(M.fio(m[None], t)[0], .012); P, N = M.ponto(S, t, .14 + (1, .6, .5)[k] * r.uniform(*alto) * np.sin(np.pi * np.clip(u, 0, 1)) ** .8 * sst(0, .14, t)); N = nrm(.35 * N + .65 * nrm(le(M.N0, *M.lugar(S, t)))); N = reto(N, sst(.88, .99, S)); q_ = onde_vira(P, *((18, 24), (26, 40), (40, 70))[k]); S, t, u, jt, P, N = [x[q_] for x in (S, t, u, jt, P, N)]; P = P + N * folga_da_corda(P)[:, None]
                esp = np.clip(le(M.mm, np.interp(S, M.Sx, np.arange(M.w)), jt.astype(float)) / 170, .35, 1); lg = np.clip(larga[c] * r.uniform(1.1, 1.7), 5, 11) * esp * L * np.interp(u, [0, .12, .8, 1], [.75, 1, 1, .7]); canto = sst(.84, .95, S[0]) * sst(.09, .01, t); lg = lg * (1 - .75 * canto)  # (canto: at the crown the valley of the parting opens and would show where each begins: there they begin fine, and in the dark)
                (A if camada < 2 else A.leve).fita(P, N, lg, cela, r.integers(3), col=1, arco=.10, v=(0, min(1, d * 1.05)), fundo=np.clip(fundo * (.35 + .65 * abre(S, t)) * np.interp(t, [0, .04], [.62, 1]) * (1 - .7 * canto), 0, 1), num=r.random(), gira=r.normal(0, .10), espelha=r.random() < .5, ao_longo=(t0, a1), o=1 + camada, leito=leito, **cor)
        # what stands out of the outline, half a dozen; and at the temple three or four that did not go with the others
        for j in range(n(11)):
            c = r.choice(nc, p=peso); d = r.uniform(.25, .60); t0 = r.uniform(.03, .50); t = np.linspace(t0, t0 + d, seg(d * 240)); u = np.linspace(0, 1, len(t)); jt = np.clip((t * M.h).astype(int), 0, M.h - 1); S = np.clip(M.fio((M.sub[c][jt] + r.normal(0, 9) * u ** 1.5)[None], t)[0], .03, 1); P, N = M.ponto(S, t, .4 + r.uniform(3., 9.) * np.sin(np.pi * np.minimum(u * r.uniform(.55, .95), 1)) ** 1.3); A.leve.fita(P, N, r.uniform(3, 5) * L, 'solta', j, col=1, arco=0, fundo=1., num=r.random(), gira=r.uniform(-1.2, 1.2), v=(r.uniform(0, .2), 1), ao_longo=(.2, .9), o=5, **cor)
        # (at the edge, those that did not go in with the others: at the temple, over the ear — whose curve they follow —, behind it. Each leaves the mass, goes a few millimetres out over the skin and comes back or ends)
        for q, de, ate, fora_ in ((9, (.12, .30), (.08, .20), (.016, .058)), (7, (.35, .46), (.12, .24), (.012, .046)), (6, (.56, .68), (.12, .22), (.014, .040))):
            for j in range(n(q)):
                t0 = r.uniform(*de); t = np.linspace(t0, t0 + r.uniform(*ate), seg(72)); u = np.linspace(0, 1, len(t)); S = .016 + r.uniform(-.006, .012) - (r.uniform(*fora_) + .016) * np.sin(np.pi * np.minimum(u * r.uniform(.55, 1.0), 1)) ** 1.3 + .004 * np.sin(9 * u + r.uniform(0, 6)); P, N = M.ponto(S, t, .30 + r.uniform(.5, 1.5) * np.sin(np.pi * u * .9)); P = P + N * np.maximum(0, .30 - Cp.g(P))[:, None]; A.leve.fita(P, N, r.uniform(2.6, 5) * L * np.interp(u, [0, .3, 1], [.8, 1, .75]), ('solta', 'curta_solta')[j % 2], j, col=1, arco=0, fundo=.95, num=r.random(), v=((.62, 0)[j % 2], 1), gira=r.normal(0, .35), ao_longo=(.1, .6), o=5, **cor)
    leito = leitos[0].junto(leitos[1])
    # over the parting a few go from one side to the other
    for j in range(n(24)):
        s0 = r.uniform(.01, .60); ds = r.uniform(-.03, .03); a, b = Cp.pl[1], Cp.pl[-1]; lado = r.random() < .5; a, b = (a, b) if lado else (b, a); P0, N0 = a.ponto(np.array([s0, s0]), np.array([.055, .016]), [.3, .6]); P1, N1 = b.ponto(np.array([s0 + ds, s0 + ds * 1.5]), np.array([.016, .05]), [.6, .2]); A.leve.fita(np.concatenate([P0, P1]), np.concatenate([N0, N1]), r.uniform(2.5, 4) * L, 'curta_solta', j, col=1, arco=0, fundo=np.interp(s0, [0, .10, .3], [.48, .62, .80]), num=r.random(), ao_longo=(.02, .2), o=6, leito=leito, **cor)
    # and down the back, where the two sides meet, some locks from either side lie over the line
    for j in range(max(n(8), 3 * (k < 2))):
        a = Cp.pl[(1, -1)[j % 2]]; t0, t1 = (r.uniform(.02, .12), r.uniform(.80, .97)) if j < 4 else (r.uniform(.05, .45), r.uniform(.60, .97)); t = np.linspace(t0, t1, seg((t1 - t0) * 200)); u = np.linspace(0, 1, len(t)); P, N = a.ponto(np.full(len(t), .985), t, .5 + (1, .4, .3)[k] * r.uniform(.6, 1.3) * np.sin(np.pi * np.clip(u * .92 + .06, 0, 1)) ** .7); x = np.interp(u, [0, .35, .7, 1], a.sg * np.array([r.uniform(1, 6), r.uniform(-2, 4), r.uniform(-4, 2), r.uniform(-5, 1)])); P[:, 0] += (x - P[:, 0]) * sst(1.02, .82, t); N = reto(N, sst(1.02, .82, t))
        A.fita(P, N, r.uniform(4.2, 7.4) * L * np.interp(u, [0, .2, .8, 1], [.45, 1, 1, .7]), ('cheia', 'media')[j % 2], r.integers(3), col=1, arco=.08, v=(0, min(1, (t1 - t0) * 1.1)), fundo=np.interp(t, [.02, .10, .20], [.30, .55, 1]) * np.interp(u, [0, .15, 1], [.66, .92, .86]), num=r.random(), gira=r.normal(0, .08), espelha=r.random() < .5, ao_longo=(t0, t1), o=2, leito=leito, **cor)
    # (and where the parting ends, at the crown, some that began on the other side of it go over the corner)
    for j in range((7, 4, 2)[k]):
        a = Cp.pl[(1, -1)[j % 2]]; s0 = .80 + .185 * (j + r.uniform(.2, .8)) / (7, 4, 2)[k]; t = np.linspace(.003, r.uniform(.24, .46), seg(80)); u = np.linspace(0, 1, len(t)); P, N = a.ponto(np.full(len(t), s0), t, .35 + (1, .4, .3)[k] * r.uniform(.4, .9) * np.sin(np.pi * np.clip(u * .9 + .08, 0, 1))); P[:, 0] -= a.sg * r.uniform(1.8, 3.6) * sst(.075, 0, t); A.fita(P, N, r.uniform(5, 8) * L * np.interp(u, [0, .10, .3, .8, 1], [.2, .55, 1, 1, .7]), ('cheia', 'media')[j % 2], r.integers(3), col=1, arco=.08, v=(0, .5), fundo=np.interp(u, [0, .20, .55, 1], [.22, .42, .82, .92]), num=r.random(), gira=r.normal(0, .08), espelha=r.random() < .5, ao_longo=(0, .4), o=2.5, leito=leito, **cor)
    # (the down of the outline: short, fine, each a little out of the mass, anywhere on it)
    for j in range(n(30)):
        a = Cp.pl[(1, -1)[j % 2]]; d = r.uniform(.07, .16); t0 = r.uniform(.03, .56); t = np.linspace(t0, t0 + d, max(4 - k, 3)); u = np.linspace(0, 1, len(t)); S = np.clip(r.uniform(.05, .95) + r.normal(0, .02) * u, .03, .98); P, N = a.ponto(S, t, .2 + r.uniform(1.6, 4.6) * u ** 1.4); A.leve.fita(P, N, r.uniform(3, 5) * L, 'curta_solta', j, col=1, arco=0, fundo=.95, num=r.random(), v=(r.uniform(0, .3), 1), gira=r.uniform(-1.2, 1.2), ao_longo=(.3, .9), o=5, **cor)
    coque_malha(A, Cp, H, k, r); madeixa(A, Cp, H, k); return A


def coque_malha(A, Cp, H, k, r):
    K = Cp.no; na, nb = DELA[k]['no']; ok = lambda p: ((p - K['c']) * K['ez']).sum(-1)
    for j in range(2):
        ti, fi = np.meshgrid(np.linspace(0, 1, nb), np.linspace(0, 2 * np.pi, na), indexing='xy'); P, N, T = volta(K, j, ti, fi + math.pi * j); B = A if k < 3 else A.leve; n0 = B.nv; luz = np.clip(.50 + .50 * sst(-3, 9, ok(P)), 0, 1); B.manto(P, N, T, NO_X + (.0 + fi / (2 * np.pi)) * NO_L, ti * MANTO_A, fundo=luz, al=.7 + .3 * ti, branco=H['branco'], num=.35 + .3 * j)
        # (what lies inside the rope or under the mass is never seen: it goes)
        p = P.reshape(-1, 3); dentro = ok(p) < -7.5 * K['e']
        for q in range(2):
            F = K['F'][q]; d = np.linalg.norm(p[:, None] - F['Q'][None], axis=-1) - .90 * F['r'][None]
            if q == j: d = np.where(np.abs(ti.ravel()[:, None] - K['t'][None]) < .17, 9, d)
            dentro |= (d < 0).any(1)
        I = B.i[-1]; B.i[-1] = I[~dentro[I - n0].all(1)]; leito = Chapas(p, pecas(*P.shape[:2])) if not j else leito.junto(Chapas(p, pecas(*P.shape[:2])))
    q, L = (9, 3, 0)[k], (1, 1.5, 2)[k]
    for j in range(q):  # (locks of the rope that lie a little out of it)
        t0 = r.uniform(.02, .7); d = r.uniform(.2, .36); u = np.linspace(0, 1, (10, 6, 4)[k]); f0 = r.uniform(-1.6, 1.6); P, N, _ = volta(K, j % 2, t0 + d * u, f0 + 1.3 * d * u + math.pi * 0, .15 + r.uniform(.3, 1.1) * np.sin(np.pi * u)); A.fita(P, N, r.uniform(5, 8) * L * np.interp(u, [0, .2, .8, 1], [.7, 1, 1, .6]), ('media', 'cheia')[j % 2], j, col=1, arco=.16, v=(.1, .6), fundo=np.clip(.55 + .45 * sst(-3, 9, ok(P)), 0, 1), num=r.random(), branco=H['branco'], ao_longo=(.75, 1.), espelha=r.random() < .5, leito=leito)
    for j in range((8, 2, 0)[k]):  # (hairs that slipped out of it)
        a0 = r.uniform(0, 6.28); u = np.linspace(0, 1, (8, 5, 4)[k]); d = K['ex'] * math.cos(a0) + K['ey'] * math.sin(a0); P = K['c'] + K['e'] * (d * (22 * (1 - .25 * u)[:, None]) + np.outer(np.sin(u * np.pi), K['ez'] + d * .4) * r.uniform(4, 8) + np.cross(K['ez'], d) * (u * r.uniform(-26, 26))[:, None] + np.array([0, -1., 0]) * (u ** 2 * r.uniform(0, 12))[:, None]); A.leve.fita(P, np.tile(d + K['ez'], (len(u), 1)), r.uniform(3, 5) * L, 'solta', j, col=1, arco=0, num=r.random(), branco=H['branco'], fundo=.95, gira=r.uniform(-1, 1), ao_longo=(.8, 1), o=5)


def madeixa(A, Cp, H, k):
    """The one lock that escaped, before her left ear: half a dozen strands that leave the edge of the mass together, part from one another on the way down, and end each where it ends. At the nape, a few short ones."""
    r = np.random.default_rng(31); M = Cp.pl[1]; q = (6, 3, 1)[k]; L = (1, 1.5, 3)[k]; u = np.linspace(0, 1, (15, 8, 5)[k]); p0, n0 = M.ponto(np.array([.030]), np.array([.285]), [-.4]); p0, n0 = p0[0], n0[0]; d = nrm(np.array([-.02, -1., -.16])); b = nrm(np.cross(d, n0)); n = np.cross(b, d)
    for j in range(q):
        w = (j - (q - 1) / 2) / max(q - 1, 1) * 2; C = 61 * (1, .86, .93, .72, 1.05, .62)[j]; f = 2 * np.pi * .92 * u ** .9 + .35 + .18 * w; R = 3.6 * np.interp(u, [0, .18, .7, 1], [.0, .75, 1, 1.15]); P = p0 + d * (C * u)[:, None] + b * (R * np.sin(f) - R[0] * math.sin(.35) + 4.6 * w * u ** 2.2 + r.normal(0, .5) * u)[:, None] + n * (1.4 * np.minimum(u * 6, 1) + 6.2 * np.sin(np.pi * np.minimum(u * 1.12, 1)) ** 1.2 + 2.2 * u + 1.7 * (1 - np.cos(f)) * u ** .5 + r.uniform(-1.2, 1.8) * u)[:, None]; P = Cp.g.fora(P, np.where(u < .05, -1.5, .7)); N = nrm(n + b * (np.cos(f) * .35)[:, None])
        A.leve.fita(P, N, (3.4 if j % 2 else 2.6) * L * np.interp(u, [0, .2, .75, 1], [.9, 1, .95, .7]), 'solta', j, col=1, arco=0, v=(.02, 1.), num=r.random(), branco=H['branco'], fundo=np.interp(u, [0, .06, .22], [.38, .50, .95]), gira=r.normal(0, .25), ao_longo=(.15, 1), o=5)
    if k > 1: return
    for i, (x, y, z, C, w) in enumerate(((31, -36, -78, 24, -.5), (17, -41, -85, 18, .3), (-24, -39, -82, 26, .4), (-38, -33, -72, 17, -.3), (5, -43, -88, 15, .1))[:(5, 2)[k]]):
        p, n = Cp.pousa(np.array([[x, y, z]], float) * Cp.e, 8); p, n = p[0], n[0]; d = nrm(np.array([w * .5, -1., .1]) - n * (np.array([w * .5, -1., .1]) @ n)); b = np.cross(d, n); u = np.linspace(0, 1, 7); P = p + d * (C * u)[:, None] + b * (2.2 * w * np.sin(3.4 * u) * 2)[:, None] + n * (.2 + 2.4 * np.sin(2.2 * u))[:, None]; P = Cp.g.fora(P, .3); A.leve.fita(P, np.tile(n, (7, 1)), r.uniform(2.6, 4) * L, 'curta_solta', i, col=1, arco=0, v=(0, 1), num=r.random(), branco=H['branco'], fundo=.9, ao_longo=(.3, .8), o=5)


# ------------------------------------------------------------------ his: short, thin on top, combed forward by the years ------------------------------------------------------------------
REDEMOINHO = np.array([-9., 104, -58])  # the whorl of the crown (numbers of the clay)
# round the head, in degrees from the front: how low his hair comes (mm). Before the ear a tuft of a finger's breadth goes down to meet the beard
BORDA = {0: 77, 9: 80, 20: 90, 33: 89, 46: 74, 56: 48, 62: 26, 67: 5, 71: -4, 76: -5, 80: 6, 85: 17, 93: 19, 108: 16, 122: -14, 138: -42, 160: -60, 180: -63}
CASCA_A, CASCA_Y = (7., 126.), 832  # his picture: round the head from the whorl outward — the angles kept, and its height in points


def rumo_dele(curva, forte):
    """The way his hair lies: out of one whorl, forward over the skull, down the sides and forward again at the temples, down at the nape. Points and normals of the clay's numbers."""
    def rumo(q, n, t):
        d = nrm(q - REDEMOINHO); lado = np.clip((78 - q[:, 1]) / 50, 0, 1) * np.clip((q[:, 2] + 45) / 50, 0, 1); atras = np.clip((-q[:, 2] - 20) / 40, 0, 1); d = d + np.stack([0 * lado, -.35 * lado, .85 * lado], 1) + np.array([0, -.9, 0]) * atras[:, None] * .8; topo = sst(70, 95, q[:, 1]) * sst(-50, -10, q[:, 2]); d = d + np.stack([.18 * topo, 0 * topo, .8 * topo], 1); costeleta = sst(22, 6, q[:, 1]) * sst(-4, 8, q[:, 2]); d = d + np.stack([0 * topo, -2.2 * costeleta, -.7 * costeleta], 1); d = nrm(d - n * (d * n).sum(1, keepdims=True)); w = np.cross(n, d); a = curva * (.25 + forte * t ** 1.3); return d * np.cos(a)[:, None] + w * np.sin(a)[:, None]
    return rumo


def ralo_dele(p, H):
    """How much hair is left in a place, 0 … 1: gone first at the temples and on the crown, never at the sides nor at the nape."""
    y, z = p[:, 1], p[:, 2]; topo = sst(56, 98, y) * sst(-88, -46, z); frente = topo * sst(20, 60, z); return np.clip(1 - H['ralo'] * topo * (1 - .35 * frente), 0, 1)


def borda_dele(p):
    """How far inside the line of his hair a place is (mm, square to the line); and the angle round the head."""
    from scipy.interpolate import PchipInterpolator
    f = np.linspace(0, 180, 721); k = sorted(BORDA); by = PchipInterpolator(k, [BORDA[q] for q in k])(f); inc = np.sqrt(1 + (np.gradient(by, f) / 1.47) ** 2); a = np.degrees(np.arctan2(np.abs(p[..., 0]), p[..., 2] + 10)); return (p[..., 1] - np.interp(a, f, by)) / np.interp(a, f, inc), a


class Curto:
    """His head as a picture: the angle round the whorl (across; the nape in the middle, the forehead at the two ends) and the angle away from it (down). The hair runs down it."""
    R, C = np.array([84., 96, 106]), np.array([0., 26, -8])
    def __init__(s, Cp):
        s.e, s.Cp = Cp.e, Cp; s.w = nrm((REDEMOINHO - s.C) / s.R); f = np.array([0, 0, 1.]); s.x = -nrm(f - s.w * (f @ s.w)); s.y = np.cross(s.w, s.x)
    def uv(s, p):
        """The place (clay's numbers) in the picture: 0 … 1 round, 0 … 1 away from the whorl."""
        d = nrm((p - s.C) / s.R); return np.arctan2(d @ s.y, d @ s.x) / (2 * np.pi) + .5, (np.degrees(np.arccos(np.clip(d @ s.w, -1, 1))) - CASCA_A[0]) / (CASCA_A[1] - CASCA_A[0])
    def ponto(s, u, v):
        import cabeca as cb
        t = (u - .5) * 2 * np.pi; a = np.radians(CASCA_A[0] + v * (CASCA_A[1] - CASCA_A[0])); d = np.cos(a)[..., None] * s.w + np.sin(a)[..., None] * (np.cos(t)[..., None] * s.x + np.sin(t)[..., None] * s.y); D = (d * s.R).reshape(-1, 3); p = s.C + D
        with cb.SemOrelha(s.Cp.C):
            for _ in range(4): q, n = s.Cp.C.pousa(p, 3); k = np.maximum((D * n).sum(1), .2 * np.linalg.norm(D, axis=1)); p = s.C + D * np.clip(((q - s.C) * n).sum(1) / k, .5, 1.9)[:, None]
        return p.reshape(d.shape), n.reshape(d.shape)


def cheio_dele(p, H):
    """How many of the hairs of a full head stand in a place (0 … 1), and how far inside the line it is: over two to three centimetres, fewer and fewer — and before, the first of them stand on the bald skin already:
    they hide where the scalp begins to rise."""
    import cabeca as cb
    h, a = borda_dele(p); h = h + cb.ruido(p, 26, 5) * 2.2 + 6 * sst(104, 138, a) + 6 * sst(67, 54, a); larga = np.interp(a, [0, 50, 60, 66, 78, 86, 110, 130, 180], [37, 35, 28, 10, 7, 6, 9, 15, 16]); return ralo_dele(p, H) * sst(0, 1, h / larga) ** .8, h


def branco_dele(p, H, cheio):
    """How many of the hairs are white: more before than behind, more where few are left."""
    return np.clip(H['branco'] + .24 * sst(74, 30, p[..., 1]) * sst(-40, 25, p[..., 2]) - .08 * sst(-20, -80, p[..., 2]) + .16 * sst(.6, .2, cheio), 0, 1)


def mechas_dele(Cp, H, seed):
    """The locks once for every level: where each is born and the way it goes, on the skull."""
    import cabeca as cb
    r = np.random.default_rng(seed); C = Cp.C; n = H['mechas']; D = nrm(np.array([[math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)] for y, a in ((1 - 1.94 * (i + .5) / n, 2.399963 * i) for i in range(n))])); p = D * Curto.R + Curto.C
    with cb.SemOrelha(C):
        p, nn = C.pousa(p + r.normal(0, 1.6, p.shape), 8); cheio, h = cheio_dele(p, H); ok = (h > .5) & (r.random(len(p)) < np.maximum(cheio, .16 * sst(0, 8, h)) ** .75); p, h, cheio = p[ok], h[ok], cheio[ok]; m = len(p); curva = cb.ruido(p, 46, 11) * .55 + cb.ruido(p, 16, 12) * .55 + r.normal(0, .20, m); atras = sst(-20, -60, p[:, 2]); topo = sst(74, 96, p[:, 1]); L = H['compr'] * r.uniform(.55, 1.15, m) * (.42 + .58 * np.maximum(cheio, topo) ** .7) * (1 - .22 * atras) * np.interp(h, [0, 14], [.55, 1]) * (1 + .5 * atras * sst(10, 3, h)) * (1 + .20 * topo); Q, N = cb.anda(C, p, rumo_dele(curva, 1.0), L, 9)
    return Q, N, h, cheio, curva


def figuras_dele(Cp, H, S):
    """His own picture, what lies nearest the skin: the hairs one by one, lock by lock, and under them the shade of the scalp where hair is thick. The number of a strand says here whether it is white (a half-white point is grey, not a
    white one beside a dark one)."""
    import cabeca as cb
    from scipy.ndimage import zoom
    r = np.random.default_rng(21); s = Cp.cu = Curto(Cp); Cp.ms = Q, N, h, cheio, curva = mechas_dele(Cp, H, 3); m = Q.shape[1]; A = np.zeros((MANTO_A, MANTO_L, 4), F32); A[..., 1:3] = .5; T = nrm(np.gradient(Q, axis=0)); B = np.cross(N, T); br = branco_dele(Q[0], H, cheio)
    ui, vi = s.uv(Q.reshape(-1, 3)); mmx = 2 * np.pi * np.sin(np.radians(np.maximum(CASCA_A[0] + vi * (CASCA_A[1] - CASCA_A[0]), 5))).reshape(9, m) * 92 * Cp.e / MANTO_L; q = Quadro(MANTO_L, CASCA_Y, 4, 2, volta=True); k = 9  # (mmx: how many mm a point is wide)
    for n, (a, b), raio, z in ((8, (0., .62), (.050, .075), (.08, .50)), (9, (.10, 1.), (.045, .075), (.30, .82))):
        w = np.linspace(a, b, k)
        for j in range(n):
            o0 = r.normal(0, 1.25, m); o1 = o0 * .42 + r.normal(0, .55, m); at = r.uniform(-1.5, 1.5, m); L = r.uniform(.62, 1.12, m); vivo = r.random(m) < np.clip(cheio * 1.5 - .14, .04, 1); W = np.clip(w[:, None] * L[None], 0, 1); i = W * 8; i0 = np.minimum(i.astype(int), 7); f = (i - i0)[..., None]; c = np.arange(m)[None]; g = lambda V: V[i0, c] * (1 - f) + V[i0 + 1, c] * f; P = g(Q) + g(B) * (o0 + (o1 - o0) * W ** .7)[..., None] + g(T) * at[None, :, None]
            U, V = s.uv(P.reshape(-1, 3)); U = np.unwrap(U.reshape(k, m) * 2 * np.pi, axis=0) / (2 * np.pi); V = V.reshape(k, m); t_ = g(T); d = np.gradient(P, axis=0); b_ = g(B); lean = (d * b_).sum(-1) / np.maximum((d * t_).sum(-1), 1e-6); longe = np.abs(U - U[:1]).max(0) > .2; u_ = (w - a) / (b - a)
            rr = r.uniform(*raio, m)[None] * (np.clip((1 - u_) / .55, .25, 1) ** .8)[:, None] * (vivo & ~longe)[None] / g(mmx[..., None])[..., 0]; zz = z[0] + (z[1] - z[0]) * r.random(m)[None] + (u_ - .5)[:, None] * .16; num = np.where(r.random(m) < br, .92, .10) + r.uniform(-.07, .07, m); q.fios(U.T * MANTO_L, V.T * CASCA_Y, rr.T, np.clip(zz, .02, .9).T, np.clip(lean, -1.1, 1.1).T, num)
    # (where few are left none goes with another: hundreds, fine and short, each by itself on its own way — it is they that make the top of his head)
    U, V = np.meshgrid((np.arange(MANTO_L // 16) + .5) / (MANTO_L // 16), (np.arange(CASCA_Y // 16) + .5) / (CASCA_Y // 16)); p, nn = s.ponto(U, V); d = cheio_dele(p.reshape(-1, 3), H)[0].reshape(U.shape); a = np.radians(CASCA_A[0] + V * (CASCA_A[1] - CASCA_A[0])); area = 2 * np.pi * np.sin(a) * math.radians(CASCA_A[1] - CASCA_A[0]) * (92 * Cp.e) ** 2 / U.size; w = H['sozinhos'] * sst(.01, .20, d) * sst(1., .55, d) * area / 100
    n = int(w.sum()); i, j = np.divmod(r.choice(w.size, n, p=w.ravel() / w.sum()), U.shape[1]); i, j = i + r.uniform(-.5, .5, n), j + r.uniform(-.5, .5, n); P = le(p, i, j); N_ = nrm(le(nn, i, j)); T_ = rumo_dele(np.zeros(n), 0.)(P, N_, 0.); B_ = np.cross(N_, T_); u_ = np.linspace(0, 1, 7); a = (cb.ruido(P, 40, 17) * .40 + r.normal(0, .26, n))[:, None] + r.normal(0, .42, n)[:, None] * u_; L = r.uniform(4.5, 12.5, n)[:, None] / 6; X = P[:, None] + (np.cumsum(np.cos(a) * L, 1) - np.cos(a[:, :1]) * L)[..., None] * T_[:, None] + (np.cumsum(np.sin(a) * L, 1) - np.sin(a[:, :1]) * L)[..., None] * B_[:, None]
    x, y = s.uv(X.reshape(-1, 3)); x = np.unwrap(x.reshape(n, 7) * 2 * np.pi, axis=1) / (2 * np.pi); y = y.reshape(n, 7); rr = r.uniform(.024, .038, n)[:, None] * (np.clip((1 - u_) / .6, .3, 1) ** .8)[None] / (2 * np.pi * np.sin(np.radians(CASCA_A[0] + np.clip(y, .01, 1) * (CASCA_A[1] - CASCA_A[0]))) * 92 * Cp.e / MANTO_L) * (np.abs(x - x[:, :1]).max(1) < .2)[:, None]
    q.fios(x * MANTO_L, y * CASCA_Y, rr, r.uniform(.25, .75, n)[:, None], np.clip(np.tan(np.clip(a, -.83, .83)), -1.1, 1.1), np.where(r.random(n) < branco_dele(P, H, le(d, i, j)), .92, .10) + r.uniform(-.07, .07, n))
    # (under them the scalp is not bare: the hairs still in the skin, and the shade of the others)
    C = q.reduz(); som = H['sombra_couro'] * d ** .9 * sst(.02, .12, V) * sst(1, .95, V); som = np.clip(zoom(som, 16, order=1, mode='nearest', grid_mode=True), 0, 1); c = C[..., 3]; T_ = 1 - (1 - c) * (1 - som); peso = np.where(T_ > 1e-4, c / np.maximum(T_, 1e-4), 0)
    C[..., 0] = C[..., 0] * peso + .32 * (1 - peso); C[..., 1] = C[..., 1] * peso + .27 * (1 - peso); C[..., 2] = .5 + (C[..., 2] - .5) * peso; C[..., 3] = T_; A[:CASCA_Y] = C; Cp.figura = C[..., 3]; return A, None


# (round, away from the whorl; how many ribbons where the hair is thick, where it is thin; their pieces; those that will not lie down; how high the layer stands, mm)
DELE = [dict(rede=(52, 15), cheias=120, ralas=285, finas=165, coroa=16, nuca=44, seg=4, soltos=34, alto=.42), dict(rede=(28, 8), cheias=60, ralas=120, finas=34, coroa=6, nuca=5, seg=3, soltos=0, alto=.55), dict(rede=(16, 5), cheias=0, ralas=0, finas=0, coroa=0, nuca=0, seg=3, soltos=0, alto=.8)]


def dele(Cp, H, k, seed=3):
    """His hair at a level: the layer that lies on the skin; over it the locks, no two as long; and on the thin top hairs that no longer hold together."""
    import cabeca as cb
    from scipy.ndimage import uniform_filter
    r = np.random.default_rng(seed); A = Fitas(); e = Cp.e; s, lv, L = Cp.cu, DELE[k], (1, 1.7, 2.4)[k]; na, nb = lv['rede']; U, V = np.meshgrid(np.linspace(0, 1, na + 1), np.linspace(0, 1, nb + 1), indexing='ij'); p, n = s.ponto(U, V); u, v = U, V; cheio, h = [x.reshape(U.shape) for x in cheio_dele(p.reshape(-1, 3), H)]; T = rumo_dele(np.zeros(U.size), 0.)(p.reshape(-1, 3), n.reshape(-1, 3), 0.).reshape(p.shape)
    B = A.leve; ang = .16; B.manto(assenta(Cp.couro, sobre(Cp.couro, p * e, n, lv['alto'] + (0, .25, .6)[k] * cheio)[::-1], n[::-1], (.32, .55, .75)[k], Cp.chapas), n[::-1], nrm(T * math.cos(ang) + n * math.sin(ang))[::-1], u[::-1] * (MANTO_L - 1) + .5, .5 + v[::-1] * (CASCA_Y - 1), fundo=(.88, .94, .97)[k], branco=1., num=.5, al=.45, o=0)
    # (what of the net has no hair on it goes)
    c = uniform_filter(Cp.figura, (int(1.6 * CASCA_Y / nb), int(1.6 * MANTO_L / na)), mode=('nearest', 'wrap')); g = c[np.clip((v[::-1] * CASCA_Y).astype(int), 0, CASCA_Y - 1), np.clip((u[::-1] * MANTO_L).astype(int), 0, MANTO_L - 1)].ravel(); I = B.i[-1]; B.i[-1] = I[g[I].max(1) > .010]
    Q, N, hh, ch, curva = Cp.ms; at = lambda V, w: np.stack([np.interp(w, np.linspace(0, 1, len(V)), V[:, j]) for j in range(3)], 1); w = np.linspace(0, 1, lv['seg']); w3 = np.linspace(0, 1, 3); br = branco_dele(Q[0], H, ch); alto_ = Q[0, :, 1]
    def escolhe(n, peso): peso = np.maximum(peso, 0); n = min(n, int((peso > 0).sum())); return r.choice(len(peso), n, replace=False, p=peso / peso.sum()) if n else []
    def fita(i, w, al, larg, cela, v=(0, 1), o=1., gira=.22): P, n_ = at(Q[:, i], w) * e, at(N[:, i], w); luz = r.random(); A.leve.fita(sobre(Cp.couro, P, n_, al), n_, larg * L, cela, r.integers(4), col=1, arco=0, v=v, o=o + luz, fundo=np.clip((.80 + .22 * luz) * np.interp(w, [0, .35, 1], [.76, .95, 1.03]), 0, 1), num=r.random(), branco=float(np.clip(br[i] + r.normal(0, .06), 0, 1)), gira=r.normal(0, gira), espelha=r.random() < .5)
    for i in escolhe(lv['cheias'], (ch > .72) * (hh > 12)): fita(i, w, H['volume'] * np.interp(w, [0, .35, .7, 1], [.05, .5, .8, .8]) * r.uniform(.6, 1.2), r.uniform(6, 11), 'curta', o=1)
    for i in escolhe(lv['ralas'], ch ** .5 * (ch > .52)): fita(i, w, H['volume'] * (.35 + .65 * ch[i]) * np.interp(w, [0, .35, .7, 1], [.08, .62, .95, .95]) * r.uniform(.6, 1.35), r.uniform(5, 9.5), 'curta_rala', (0, r.uniform(.88, 1)), o=1.6, gira=.30)
    for i in escolhe(lv['finas'], np.where(ch < .75, 1., .10) * sst(0, 5, hh) * np.where(alto_ > 60, 1, .6)): fita(i, w3, np.interp(w3, [0, .3, 1], [.1, .8, 1.3]) * r.uniform(.7, 1.6), r.uniform(8, 14), 'esparsa', o=1.3)
    # (over the whorl itself, where all the others go away from, a few that go across; and at the nape those that hang over the line)
    for j in range(lv['coroa']):
        q0 = REDEMOINHO + np.array([r.normal(0, 11), 0, r.normal(0, 11)]); a0 = r.uniform(0, 2 * np.pi); d = np.array([math.cos(a0), 0, math.sin(a0)]); lado_ = np.array([-d[2], 0, d[0]]); P = q0 + np.outer(np.linspace(-13, 13, 4), d) + np.outer(np.array([0, 2.5, 2.5, -1]) * r.normal(0, 1.2), lado_)
        with cb.SemOrelha(Cp.C): P, n_ = Cp.C.pousa(P, 6)
        A.leve.fita(sobre(Cp.couro, P * e, n_, np.array([.2, .9, 1.2, 1.3]) * r.uniform(.7, 1.5)), n_, r.uniform(9, 15) * L, 'esparsa', r.integers(4), col=1, arco=0, v=(0, 1), o=1.4, fundo=1., num=r.random(), branco=float(np.clip(H['branco'] + .25, 0, 1)), espelha=r.random() < .5)
    for i in escolhe(lv['nuca'], (hh > 1.5) * (hh < 10) * (Q[0, :, 2] < -34)): fita(i, w, np.interp(w, [0, .4, 1], [.1, .7, 1.1]) * r.uniform(.6, 1.5), r.uniform(5, 9), 'curta_rala', (0, r.uniform(.7, 1)), o=1.7, gira=.4)
    for j in range(lv['soltos']): i = r.integers(Q.shape[1]); fita(i, w, np.interp(w, [0, .4, 1], [0, 2.4, r.uniform(3., 5.5)]) * (.35 + .65 * ch[i]), r.uniform(4, 6), 'curta_solta', o=4, gira=.9)
    return A


# ------------------------------------------------------------------ the brow, the lashes, the beard: what moves with the face ------------------------------------------------------------------
def pele_do_pacote(malhas, q):
    s = open(os.path.join(malhas, 'pele-%s.js' % q)).read(); d = json.loads(s[s.index('{'):s.rindex(')')]); B = lambda x, t: np.frombuffer(base64.b64decode(x), t); lo, hi = np.array(d['caixa'][:3]), np.array(d['caixa'][3:]); v = lo + B(d['v'], '<u2').reshape(-1, 3) / 65535. * (hi - lo)
    return dict(v=(v - [0, 1.7, 0]) * 1000, n=B(d['n'], '<i2').reshape(-1, 3) / 32767., zona=B(d['zona'], 'u1'), f=B(d['niveis'][0]['i'], '<u4').reshape(-1, 3), niveis=[B(k['i'], '<u4').reshape(-1, 3) for k in d['niveis']])


# the brow: a picture and a small mesh that lies on the skin and moves with it; along it, X of the picture; up, Y
CENHO_L, CENHO_A, CENHO_MM = 512, 192, 19.  # its size in points; how much of the skin it keeps across (mm)


def cenho(H, r):
    """The hairs of one brow, each its own way: beside the nose they stand up, along the arch they lie outward, the upper ones come down to meet the lower. Nothing begins or ends in a line."""
    c = np.array(H['sobrancelha']['linha'], float); K = H['sobrancelha']; a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; comp = a[-1]; n = K['fios']; x = r.random(n * 6); w = np.interp(x, [0, .10, .26, .60, .84, 1], K['peso']); x = x[r.random(len(x)) < w][:n]; n = len(x); o = np.clip(r.normal(0, .46, n), -1.1, 1.1); larg = np.interp(x, [0, .22, .5, .8, 1], K['largura'])
    base = np.interp(x, [0, .10, .24, .5, .8, 1], K['rumo']); eixo = np.interp(x, [0, .3, .7, 1], [52, 16, 6, 2]); ang = base - 24 * o + r.normal(0, K['solto'], n); fim = ang + (eixo - ang) * .55 - 10 * np.maximum(o, 0); L = np.interp(x, [0, .2, .5, .8, 1], K['compr']) * r.uniform(.7, 1.15, n); k = 9; u = np.linspace(0, 1, k); t = np.radians(ang[:, None] + (fim - ang)[:, None] * u); d = L[:, None] / (k - 1); X = (x * comp)[:, None] + np.cumsum(np.cos(t), 1) * d - np.cos(t[:, :1]) * d; Y = (o * larg)[:, None] + np.cumsum(np.sin(t), 1) * d - np.sin(t[:, :1]) * d * 1
    med = np.radians(np.interp(np.clip(X / comp, 0, 1), [0, .10, .24, .5, .8, 1], K['rumo'])); q = Quadro(CENHO_L, CENHO_A, 3, 3); mx = comp + 12; raio = r.uniform(*K['raio'], n)[:, None] * np.clip((1 - u) / .7, .16, 1)[None] ** .8 * np.clip(.55 + u * 3, 0, 1)[None] * CENHO_A / CENHO_MM
    q.fios((X + 5) / mx * CENHO_L, (CENHO_MM / 2 - Y) / CENHO_MM * CENHO_A, raio, np.clip((.25 + .6 * r.random(n))[:, None] + .1 * u, 0, .9), np.clip(np.tan(np.clip(t - med, -.87, .87)), -1.2, 1.2), np.where(r.random(n) < H['branco_sobrancelha'], .92, .10) + r.uniform(-.07, .07, n) if H['branco_sobrancelha'] else r.uniform(.05, .95, n)); return q.reduz()


def cenho_malha(Cp, H, sg, k):
    """Where that picture lies: a net (along, across) on the skin, its way along the hairs, and each point's place in the picture (0 … 1)."""
    import cabeca as cb
    from scipy.interpolate import PchipInterpolator
    c = np.array(H['sobrancelha']['linha'], float); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; comp = a[-1]; na, nb = ((15, 5), (7, 3), (4, 2))[k]; x = np.linspace(-4, comp + 6, na); y = np.linspace(-.43, .43, nb) * CENHO_MM; q = np.linspace(-6, comp + 8, 160); at = lambda i: np.where(q < 0, c[0, i] + q * (c[1, i] - c[0, i]) / a[1], np.where(q > comp, c[-1, i] + (q - comp) * (c[-1, i] - c[-2, i]) / (a[-1] - a[-2]), PchipInterpolator(a, c[:, i])(np.clip(q, 0, comp)))); P = np.stack([at(0), at(1)], 1); t = nrm(np.gradient(P, axis=0)); i2 = lambda V: np.stack([np.interp(x, q, V[:, j]) for j in range(2)], 1)
    P, t = i2(P), nrm(i2(t)); n2 = np.stack([-t[:, 1], t[:, 0]], 1); xy = P[:, None] + n2[:, None] * y[None, :, None]; p = Cp.C.frente((xy * [sg, 1]).reshape(-1, 2)); p, n = Cp.C.pousa(p, 3); p, n = (p * Cp.e).reshape(na, nb, 3), n.reshape(na, nb, 3); r = np.radians(np.interp(np.clip(x / comp, 0, 1), [0, .10, .24, .5, .8, 1], H['sobrancelha']['rumo']))[:, None, None]; T = nrm(np.gradient(p, axis=0)); T = nrm(T - n * (T * n).sum(-1, keepdims=True)); U = nrm(np.gradient(p, axis=1)) if nb > 1 else np.cross(n, T); d = nrm(T * np.cos(r) + U * np.sin(r))
    alto = (.18, .5, .8)[k] + H['sobrancelha']['alto'] * np.clip(1 - np.abs(y / CENHO_MM * 2) ** 1.5, 0, 1)[None] * np.clip(np.minimum(x + 5, comp + 7 - x) / 9, 0, 1)[:, None]; return p + n * alto[..., None], n, d, np.broadcast_to(((x + 5) / (comp + 12))[:, None], (na, nb)), np.broadcast_to((.5 - y / CENHO_MM)[None], (na, nb))


def segue(S, p, raiz=None, cima=0):
    """The four points of the skin that each of these goes with, and how much of each: whatever form the skin takes, now or later, they take it (fios.js). raiz: a lash is held by its root alone, on its own lid (cima: +1 the upper one)."""
    from scipy.spatial import cKDTree
    if raiz is None: d, i = cKDTree(S['v']).query(p, k=4)
    else: ok = np.where(np.isin(S['zona'], (0, 2)) & ((S['v'][:, 1] - raiz[1]) * cima > -.25))[0]; d, i = cKDTree(S['v'][ok]).query(raiz[None], k=4); i = ok[i]
    w = 1 / (d + .15) ** 2; w /= w.sum(1, keepdims=True); return np.broadcast_to(i, (len(p), 4)), np.broadcast_to(w, (len(p), 4))


def cilios(H, S, lin, k, A, F, Q, r):
    """The lashes, in tufts of two to four that close to one tip: born on the very edge of the lid, they go out before they go up; longest past the middle, toward the outer corner; no tuft as long as the next, nor on the same way, and here and
    there a short one between two. The ribbon of a tuft is rolled to one side or the other, so that from before and from beside something of it is seen. Below, few, short, thin, and none beside the nose. Q: which points are of which lash."""
    C = H['cilios']; mm = lambda q, c='p': (np.array(lin[q][c]) - ([0, 1.7, 0] if c == 'p' else 0)) * (1000 if c == 'p' else 1); nq = (5, 4)[k]; quanto = (1, .5)[k]; L = (1, 1.35)[k]
    for lado, sg in (('e', 1), ('d', -1)):
        for nome, cima, n, comp, larg, de in (('cilio_cima_', 1, C['cima'], C['compr'], C['larg'], .03), ('cilio_baixo_', -1, C['baixo'], C['compr_baixo'], C['larg'] * .62, .36)):
            n = int(round(n * quanto)); p, nn = mm(nome + lado), mm(nome + lado, 'n'); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s /= s[-1]; passo = r.uniform(.65, 1.35, n); x = de + (.985 - de) * (np.cumsum(passo) - passo / 2) / passo.sum(); curto = r.random(n) < C['curtos']; at = lambda V, q: np.array([np.interp(q, s, V[:, j]) for j in range(3)])
            for j in range(n):
                p0, n0 = at(p, x[j]), nrm(at(nn, x[j])); c = comp * np.interp(x[j], [0, .15, .4, .72, .92, 1], [.50, .64, .84, 1.04, 1., .72]) * r.uniform(.80, 1.12) * (r.uniform(.42, .62) if curto[j] else 1.)
                frente = nrm(np.array([n0[0] * .5, 0, 1.])); fora = np.array([sg, 0, 0]) * (np.interp(x[j], [0, .28, .6, 1], [-.42, -.06, .30, .92]) + r.normal(0, .12)); f = nrm(frente + fora); u = np.linspace(0, 1, 25); a = np.radians(cima * (C['desce'] if cima > 0 else 4) + (C['sobe'] * r.uniform(.8, 1.15) if cima > 0 else -44 * r.uniform(.7, 1.1)) * u ** 1.35)
                P = p0 - n0 * .22 + np.concatenate([np.zeros((1, 3)), np.cumsum((np.cos(a)[:, None] * f + np.sin(a)[:, None] * [0, 1., 0])[1:], 0)]) * c / 24; P = np.stack([np.interp(np.linspace(0, 1, nq) ** .85, u, P[:, q]) for q in range(3)], 1); ng = nrm(np.cross(np.gradient(P, axis=0), nrm(np.cross(f, [0, 1., 0]))))
                b = len(A.p); A.fita(P, ng, larg * r.uniform(.8, 1.2) * (.8 if curto[j] else 1) * L, 'cilio', r.integers(4), col=1, arco=0, v=(0, 1), num=r.random(), branco=float(np.clip(H['branco_cilio'] + r.normal(0, .1) * (H['branco_cilio'] > 0), 0, 1)), fundo=1. if cima > 0 else .8, tipo=CILIO, gira=(1 if j % 2 else -1) * r.uniform(.35, .8), espelha=r.random() < .5, ao_longo=(0, .3 if cima > 0 else .8))
                F.append(segue(S, A.p[b], p0, cima)); Q.append((sum(len(q) for q in A.p[:b]), len(A.p[b]), 0 if lado == 'e' else 1))


def rosto(Cp, H, S, lin, bar, k, seed=5):
    """The brows, the lashes and the beard at a level, and what of the skin each goes with."""
    r = np.random.default_rng(seed); A = Fitas(); F, Q = [], []; L = (1, 1.5, 2.7)[k]
    for sg in (1, -1):
        P, N, T, u, v = cenho_malha(Cp, H, sg, k); x0, y0, deitado = H['cenho_xy'][sg]; x, y = (x0 + u * CENHO_L, y0 + v * CENHO_A) if deitado else (x0 + v * CENHO_A, y0 + u * CENHO_L); A.manto(P[::-sg], N[::-sg], T[::-sg], x[::-sg], y[::-sg], fundo=1., branco=H['branco_sobrancelha'], num=.5, al=.35, tipo=PELO); F.append(segue(S, A.p[-1]))
    if k < 2: cilios(H, S, lin, k, A, F, Q, np.random.default_rng(seed + 100))
    # three days of beard: squares of short hairs laid like shingles, their tips a millimetre out
    if bar is not None:
        for p, n, d, w in zip(*bar(r, int(H['barba'] * (1, .45, 0)[k]))):
            t = 9.5 * L ** .5; u = np.array([-.5, .5]); P = p + np.outer(u * t, d); P = P - n * (Cp.couro(P) - np.array([.22, .80]))[:, None]; A.fita(P, n, t, 'barba', int(np.clip(2.6 - 3.4 * w + r.normal(0, .3), 0, 2)), col=1, arco=0, v=(0, 1), num=r.random(), branco=float(np.clip(H['branco'] - .02 + r.normal(0, .05), 0, 1)), fundo=.95, tipo=PELO, espelha=r.random() < .5, ao_longo=(.3, .8)); F.append(segue(S, A.p[-1]))
    # (written as they came: a lash is a run of points)
    A.ord = [0.] * len(A.p); M = A.junta(); M['segue'] = dict(de=0, k=np.concatenate([f[0] for f in F]), w=np.concatenate([f[1] for f in F]), cilios=np.array(Q, int).reshape(-1, 3)); return M


def bracos(Cp, H, malhas, q, seed=17):
    """The hairs of a forearm and of the backs of the fingers: few, each on its way toward the little finger's side; a ribbon carries a dozen. What of the arm each goes with, as with the skin of the face."""
    from scipy.spatial import cKDTree
    K = H.get('bracos'); arq = os.path.join(malhas, 'assado-braco-%s.npz' % q)
    if not K or not os.path.exists(arq): return None
    r = np.random.default_rng(seed); Z = np.load(arq); L = json.load(open(os.path.join(malhas, 'linhas-braco-%s.json' % q))); P, N, zona, dedo, ao, palma = [Z[a].reshape(-1, Z[a].shape[-1]).astype(float) if Z[a].ndim > 2 else Z[a].ravel() for a in ('lugar', 'normal', 'zona', 'dedo', 'ao_longo', 'palma')]; qual = Z['braco'].ravel(); vale = (np.abs(N).sum(1) > .5) & (np.abs(P).sum(1) > 1); t = cKDTree(Z['v']); A = Fitas(); F = []
    for i, lado in enumerate('de'):
        g = L[lado]['mao']; costas, polegar = np.array(g['para_as_costas']), np.array(g['para_o_polegar']); co, pu = [(np.array(L[lado]['juntas'][a]) - [0, 1.7, 0]) * 1000 for a in ('cotovelo', 'pulso')]; eixo = nrm(pu - co); comp = np.linalg.norm(pu - co); al = (P - co) @ eixo / comp; meu = vale & (qual == i)
        for onde, n, cela, lg, cc, d0 in ((meu & (dedo == 0) & np.isin(zona, (0, 13)), K['braco'], 'esparsa', 13, 30, eixo * .75 - polegar * .65), (meu & (dedo > 1) & (ao > .12) & (ao < .80) & (palma < .35) & np.isin(zona, (11, 12)), K['dedos'], 'curta_solta', 6, 13, np.array(g['para_os_dedos']) * .9 - polegar * .5)):
            w = sst(-.35, .75, N @ costas - .35 * (N @ polegar)); w = w * (sst(.10, .32, al) * sst(1.02, .90, al) if cela == 'esparsa' else 1); w = np.where(onde, w, 0); c = r.choice(len(w), n * 8, p=w / w.sum()); fica = []
            for a in c:
                if len(fica) >= n: break
                if not fica or np.linalg.norm(P[fica] - P[a], axis=1).min() > lg * .55: fica.append(a)
            for a in fica:
                n0 = nrm(N[a]); d = d0 + r.normal(0, .22, 3); d = nrm(d - n0 * (d @ n0)); X = P[a] + np.outer(np.array([-.5, -.1, .5]) * cc, d); e, j = t.query(X); m = nrm(Z['n'][j].astype(float)); X = X - m * (((X - Z['v'][j]) * m).sum(1) - np.array([.05, .7, 1.7]) * (1 if cela == 'esparsa' else .6))[:, None]; b = len(A.p); A.fita(X, m, lg, cela, r.integers(4), col=1, arco=0, v=(0, 1), num=r.random(), branco=float(np.clip(K['branco'] + r.normal(0, .08), 0, 1)), fundo=K['luz'], tipo=PELO, espelha=r.random() < .5, ao_longo=(.4, 1.)); e, j = t.query(A.p[b], k=4); w_ = 1 / (e + .3) ** 2; F.append((j, w_ / w_.sum(1, keepdims=True)))
    A.ord = [0.] * len(A.p); M = A.junta(); M['segue'] = dict(de=0, k=np.concatenate([f[0] for f in F]), w=np.concatenate([f[1] for f in F]), cilios=np.zeros((0, 3), int)); return M


# ------------------------------------------------------------------ the roots, painted on the skin ------------------------------------------------------------------
def plano(p): return np.stack([np.degrees(np.arctan2(p[..., 0], p[..., 2] + 12)) * 1.35, p[..., 1]], -1)  # (round the head, in about millimetres; up)


def dentro_de(lin, p):
    """How far inside a closed line a place is (mm, on the head unrolled)."""
    from skimage.draw import polygon2mask
    from scipy.ndimage import distance_transform_edt as edt, map_coordinates
    c = plano((np.array(lin['p']) - [0, 1.7, 0]) * 1000); lo = np.array([-170., -170.]); P = polygon2mask((680, 520), (c - lo) * 2); D = (edt(P) - edt(~P)) / 2; return map_coordinates(D, ((plano(p) - lo) * 2).reshape(-1, 2).T, order=1, mode='nearest').reshape(p.shape[:-1])


def quadros(rg, n, barba, area, P, N, e):
    """Where the squares of the beard go: none nearer the next than half a square, thick where the beard is thick. Places, ways out, ways of the hair, how thick."""
    px = P.shape[0]; w = (np.maximum(barba - .06, 0) ** .7 * area).ravel(); k = rg.choice(len(w), n * 5, p=w / w.sum()); i, j = np.divmod(k, px); p = P[i, j]; fica = []
    for a in range(len(p)):
        if len(fica) >= n: break
        if not fica or np.min(np.linalg.norm(p[fica] - p[a], axis=1)) > 5.6: fica.append(a)
    p, nn = p[fica], nrm(N[i[fica], j[fica]]); d = rumo_barba(p, e) + rg.normal(0, .14, p.shape); d = nrm(d - nn * (d * nn).sum(1, keepdims=True)); return p, nn, d, barba[i[fica], j[fica]]


def raizes(Cp, H, q, malhas, lin, S, seed=11):
    """The picture of the roots in the skin's own uv: R how much of the point a hair covers, G the number of that hair, B the shadow of the ones still under the skin. And, for the beard, where its squares go."""
    import cabeca as cb, malha as mh
    from scipy.ndimage import gaussian_filter, zoom
    r = np.random.default_rng(seed); Z = np.load(os.path.join(malhas, 'assado-%s.npz' % q)); P = Z['lugar'].astype(float); N = Z['normal'].astype(float); zona = Z['zona']; e = Cp.e; px = P.shape[0]; vale = np.zeros((px, px), bool)
    from skimage.draw import polygon as pol
    U = Z['uv'] * px
    for t in Z['f']: a = U[t]; rr, cc = pol(a[:, 1], a[:, 0], (px, px)); vale[rr, cc] = True
    h = mh.raiz_do_cabelo(H['quem'])(P.reshape(-1, 3) / e).reshape(px, px) + (cb.ruido(P.reshape(-1, 3), 30, 5) * 2.).reshape(px, px); couro = np.isin(zona, (0, 5, 7)) & vale & (P[..., 1] > -75); den = np.where(couro & (q != 'pai'), sst(-1, H['nasce'], h), 0)  # (his lie in the first layer of his hair)
    barba = np.zeros_like(den)
    if lin['barba']['p'] and H['barba']:
        d = dentro_de(lin['barba'], P); la = dentro_de(lin['labio'], P); y, z, x = P[..., 1], P[..., 2], np.abs(P[..., 0]); b = sst(-5, 19, d + 3.2 * cb.ruido(P.reshape(-1, 3), 24, 31).reshape(px, px)) ** 1.25 * sst(-1., -4.5, la) * np.isin(zona, (0, 7)) * vale; bigode = np.exp(-((y + 62 * e) / 9) ** 2) * sst(34, 18, x) * (z > 60); queixo = np.exp(-(((y + 104 * e) / 17) ** 2 + (x / 26) ** 2)) * (z > 40); b *= .52 + .55 * bigode + .55 * queixo; b *= 1 - .4 * sst(-96 * e, -118 * e, y); g = np.degrees(np.arctan2(x, z + 10)); tira = np.exp(-((g - np.interp(y, [-60, -5], [66, 72.5])) / 6) ** 2) * sst(-72, -42, y) * sst(9, 0, y) * np.isin(zona, (0, 6, 7)) * vale; onde = tira > .02
        with cb.SemOrelha(Cp.C): p = P[onde] / e; tira[onde] *= sst(1.8, .6, np.linalg.norm(Cp.C.pousa(p, 4)[0] - p, axis=1))  # (before the ear, from the tuft down to the beard: on the cheek, not on the ear that stands out of it)
        b = np.maximum(b, .85 * tira); barba = np.clip(b * (1 + .25 * cb.ruido(P.reshape(-1, 3), 17, 9).reshape(px, px)), 0, 1)
    # the brow under its hairs, and among them only: what reached below them was seen as a brown band over the eye
    cenho = np.zeros_like(den); pp = P / e
    for sg in (1, -1):
        c = np.array(H['sobrancelha']['linha'], float); xs = np.abs(pp[..., 0]); yc = np.interp(xs, c[:, 0], c[:, 1]); la = np.interp(xs, [c[0, 0] - 2, c[0, 0] + 3, c[2, 0], c[-1, 0]], [2., 4.2, 3.6, 1.2]) * (1.25 if q == 'pai' else 1); yc = yc + np.interp(xs, c[[0, 2, -1], 0], [1.6, 1., -.1]); la = la * np.where(pp[..., 1] < yc, .5, .66); cenho = np.maximum(cenho, np.exp(-((pp[..., 1] - yc) / la) ** 2) * sst(c[0, 0] - 3, c[0, 0] + 4, xs) * sst(c[-1, 0] + 2, c[-1, 0] - 5, xs) * (pp[..., 0] * sg > 0) * (pp[..., 2] > -20) * vale * np.isin(zona, (0,)))
    # how much skin a point of the picture is
    gx, gy = np.gradient(P, axis=1), np.gradient(P, axis=0); area = np.linalg.norm(np.cross(gx, gy), axis=-1); area[~vale | (area > .8)] = 0; K = 2; R = np.zeros((px * K, px * K), F32); G_ = np.full((px * K, px * K), .5, F32)
    def risca(den, por_cm2, compr, larg, rumo, forca):
        w = (den * area).ravel(); tot = w.sum(); nn = int(tot / 100 * por_cm2)
        if nn < 1: return
        k = r.choice(len(w), nn, p=w / tot); i, j = np.divmod(k, px); p, n = P[i, j], nrm(N[i, j]); d = rumo(p, n); d = nrm(d - n * (d * n).sum(1, keepdims=True)); Jx, Jy = gx[i, j], gy[i, j]; a, b_, c = (Jx * Jx).sum(1), (Jx * Jy).sum(1), (Jy * Jy).sum(1); det = np.maximum(a * c - b_ * b_, 1e-9); dx, dy = (d * Jx).sum(1), (d * Jy).sum(1); ux, uy = (c * dx - b_ * dy) / det, (a * dy - b_ * dx) / det; L = compr * r.uniform(.6, 1.3, nn); num = r.random(nn); mmpx = np.sqrt(area[i, j]); s = np.maximum(larg / mmpx * K / 2, .62); peso = np.minimum(larg / mmpx * K / 2 / .62, 1) * forca
        passos = 14; x0, y0 = (j + r.random(nn)) * K, (i + r.random(nn)) * K
        for t in np.linspace(0, 1, passos):
            x, y = x0 + ux * L * t * K, y0 + uy * L * t * K; xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
            for ax in (-1, 0, 1):
                for ay in (-1, 0, 1): X, Y = np.clip(xi + ax, 0, px * K - 1), np.clip(yi + ay, 0, px * K - 1); v = np.exp(-(((X + .5 - x) ** 2 + (Y + .5 - y) ** 2) / (2 * (s * .8) ** 2))) * peso * (1 - .5 * t); m = v > R[Y, X]; G_[Y[m], X[m]] = num[m]; R[Y[m], X[m]] = v[m]
    M1 = Preso_rumo(Cp, H, q)
    risca(den, H['fios_cm2'], H['raiz_mm'], .10, M1, .85)
    risca(barba, 60, 1.0, .12, lambda p, n: rumo_barba(p, e) + r.normal(0, .3, p.shape), .9)
    risca(np.where(cenho > .08, cenho, 0), 420, 4.5, .11, lambda p, n: np.stack([np.sign(p[:, 0]) * 1., .55 - .02 * (np.abs(p[:, 0]) - 10) * 1.3, 0 * p[:, 0]], 1) + r.normal(0, .15, p.shape), .75)
    red = lambda a: a.reshape(px, K, px, K).mean((1, 3)); som = gaussian_filter(np.clip(den * H['sombra_couro'] + barba * .30 + cenho * .11, 0, 1), 1.2); img = np.stack([red(R), red(G_), som], -1)
    vi = np.clip((S['uv'][:, 1] * px).astype(int), 0, px - 1), np.clip((S['uv'][:, 0] * px).astype(int), 0, px - 1); dv = gaussian_filter(np.maximum(np.maximum(den, barba), cenho), 4)[vi]; tri = [f[dv[f].max(1) > .05] for f in S['niveis']]
    if q == 'filha':  # (hers is seen only at the edges and in the parting: the rest is under the mass)
        c = [S['v'][f].mean(1) for f in tri]; hh = [mh.raiz_do_cabelo(H['quem'])(p / e) for p in c]; tri = [f[(h < 13) | ((np.abs(p[:, 0]) < 7) & (p[:, 1] > 45))] for f, p, h in zip(tri, c, hh)]
    return img, tri, (functools.partial(quadros, barba=barba, area=area, P=P, N=N, e=e) if barba.any() else None)


def rumo_barba(p, e): lado = np.clip(np.abs(p[:, 0]) / 60, 0, 1); return np.stack([-np.sign(p[:, 0]) * .25 * lado, -1. + 0 * lado, .35 * lado + .15], 1)
def Preso_rumo(Cp, H, q):
    if q == 'pai': return lambda p, n: rumo_dele(np.zeros(len(p)), 0.)(p / Cp.e, n, 0.)
    return lambda p, n: np.stack([np.sign(p[:, 0]) * .9 * np.exp(-np.abs(p[:, 0]) / 40), -.35 + .5 * sst(40, 90, p[:, 1]), -1. + 0 * p[:, 0]], 1)


PESSOAS = {  # the line of numbers of a person's hair
    'filha': dict(quem='dois', faz=dela, figuras=lambda Cp, H, S: figuras_dela(Cp, H, S), cenho_xy={1: (1856, 0, False), -1: (1856, 512, False)}, volume=.94, onda=.95, balanco=3.4, comprida=57., vinco=.78, sub=.30, mechas=7, no=1., branco=.0, raiz=[.060, .034, .0212], ponta=[.152, .086, .050], alvo=[.62, .56, .48], nasce=12, fios_cm2=230, raiz_mm=5.5, sombra_couro=.34,
                  sobrancelha=dict(linha=[(9.5, 13.8), (18, 15.9), (28, 18.2), (37, 19.2), (45.5, 17.4), (54, 13.2)], fios=230, peso=(.10, .62, 1, .92, .50, .06), largura=(1.9, 2.7, 2.4, 1.5, .7), rumo=(80, 62, 36, 20, 6, -4), compr=(4.4, 6.4, 7.2, 6.6, 5.0), raio=(.036, .055), solto=8, alto=.45), branco_sobrancelha=0., branco_cilio=0., cilios=dict(cima=46, baixo=13, compr=9.2, compr_baixo=4.6, larg=1.28, desce=-20, sobe=78, curtos=.22), barba=0),
    'pai': dict(quem='um', faz=lambda Cp, H, k: dele(Cp, H, k), figuras=lambda Cp, H, S: figuras_dele(Cp, H, S), cenho_xy={1: (0, 832, True), -1: (512, 832, True)}, mechas=5100, sozinhos=70, compr=21, volume=2.4, ralo=.80, branco=.42, raiz=[.080, .063, .049], ponta=[.128, .105, .085], alvo=[.60, .555, .49], nasce=10, fios_cm2=150, raiz_mm=3.2, sombra_couro=.62,
                sobrancelha=dict(linha=[(9.5, 10.5), (17, 12.6), (27, 14.8), (37, 15.2), (46, 11.8), (53, 6)], fios=250, peso=(.16, .75, 1, .95, .66, .14), largura=(2.8, 4.1, 3.9, 2.9, 1.5), rumo=(84, 64, 38, 20, 0, -18), compr=(5.4, 7.8, 9.2, 9.0, 7.4), raio=(.042, .070), solto=15, alto=.9), branco_sobrancelha=.32, branco_cilio=.45, cilios=dict(cima=27, baixo=8, compr=6.6, compr_baixo=3.6, larg=1.25, desce=-24, sobe=42, curtos=.34), barba=250, bracos=dict(braco=62, dedos=14, branco=.76, luz=.95))}


def malha64(M):
    p = M['p'] / 1000 + [0, 1.7, 0]; lo, hi = p.min(0), p.max(0); i8 = lambda a: np.round(np.clip(a, -1, 1) * 127).astype('i1'); u8 = lambda a: np.round(np.clip(a, 0, 1) * 255).astype('u1'); d = dict(nv=len(p), nt=len(M['i']), caixa=[round(float(x), 7) for x in (*lo, *hi)], v=b64(np.round((p - lo) / np.maximum(hi - lo, 1e-9) * 65535).astype('<u2')), n=b64(i8(M['n'])), t=b64(i8(M['t'])), uv=b64(np.round(M['uv'] * 65535).astype('<u2')), f=b64(u8(M['f'])), g=b64(u8(M['g'])), i=b64(M['i'].astype('<u4')))
    if 'segue' in M: g = M['segue']; w = np.round(g['w'] * 255).astype('u1'); d['segue'] = dict(de=int(g['de']), k=b64(g['k'].astype('<u2')), w=b64(w), cilios=[int(x) for x in g['cilios'].ravel()])
    return d


def junta(a, b):
    """The fine hairs of the head and those of the face in one mesh: the first do not move with it."""
    if not a or not b: return a or b
    M = {k: np.concatenate([a[k], b[k]]) for k in ('p', 'n', 't', 'uv', 'f', 'g')}; M['i'] = np.concatenate([a['i'], b['i'] + len(a['p'])]); M['segue'] = dict(b['segue'], de=b['segue']['de'] + len(a['p'])); return M


def png(A): import io; from PIL import Image; f = io.BytesIO(); Image.fromarray(A).save(f, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(f.getvalue()).decode()


def figuras_dela(Cp, H, S):
    """Her own two pictures, and with them the clay of the two sides of her hair (Cp.pl)."""
    A, R = np.zeros((MANTO_A, MANTO_L, 4), F32), np.zeros((MANTO_A // 2, MANTO_L // 2, 4), F32); A[..., 1:3] = .5; R[...] = .5; R[..., 3] = 1
    for i, sg in enumerate((1, -1)): M = Cp.pl[sg] = Penteado(Cp, sg, H, S, (5, 9)[i]); A[:, i * LADO:(i + 1) * LADO] = manto_dela(M, np.random.default_rng((41, 39)[i])); R[:, i * LADO // 2:(i + 1) * LADO // 2] = M.relevo
    im, rl = manto_coque(np.random.default_rng(77)); A[:, NO_X:NO_X + NO_L] = im; R[:, NO_X // 2:(NO_X + NO_L) // 2] = rl; return A, R


def faz(pasta, malhas, quem=('pai', 'filha'), conta=print):
    import cabeca as cb, malha as mh
    os.makedirs(pasta, exist_ok=True)
    for q in quem:
        t = time.time(); H = PESSOAS[q]; Cp = mh.Campo(cb.pessoa(H['quem'])); Cp.g = Grade(Cp, q); Cp.pl = {}; cab, ros = [], []; S = pele_do_pacote(malhas, q); Cp.couro = Couro(S); Cp.chapas = Chapas(S['v'], S['f'][(S['zona'][S['f']] != 6).all(1)]); S['uv'] = np.load(os.path.join(malhas, 'assado-%s.npz' % q))['uv']; lin = json.load(open(os.path.join(malhas, 'linhas-%s.json' % q))); conta('%s: a grade, %.0f s' % (q, time.time() - t))
        A, R = H['figuras'](Cp, H, S)
        for sg in (1, -1):
            C = cenho(H, np.random.default_rng(60 + sg)); C[..., 2] = C[..., 2] if sg > 0 else 1 - C[..., 2]; x0, y0, deitado = H['cenho_xy'][sg]; C = C if deitado else C.transpose(1, 0, 2); A[y0:y0 + C.shape[0], x0:x0 + C.shape[1]] = C
        conta('%s: as figuras, %.0f s' % (q, time.time() - t)); img, tri, bar = raizes(Cp, H, q, malhas, lin, S); conta('%s: as raízes, %.0f s, %s triângulos' % (q, time.time() - t, [len(k) for k in tri]))
        for k in range(3):
            B = H['faz'](Cp, H, k); M = B.junta() if B.p else None; cab.append(malha64(M) if M else None); F = junta(B.leve.junta() if B.leve.p else None, rosto(Cp, H, S, lin, bar, k)); ros.append(malha64(F) if F else None); conta('%s, nível %d: %d triângulos no cabelo, %d no rosto, %d nas raízes' % (q, k, len(M['i']) if M else 0, len(F['i']) if F else 0, len(tri[k])))
        d = dict(cabelo=cab, rosto=ros, manto=figura(menores(A)), raiz=dict(img=png(np.round(np.clip(img, 0, 1) * 255).astype(np.uint8)), i=[b64(k.astype('<u4')) for k in tri]), cor={k: H[k] for k in ('raiz', 'ponta', 'alvo', 'branco')})
        if R is not None: d['relevo'] = figura([R], (255,) * 4)
        M = bracos(Cp, H, malhas, q)
        if M: d['braco'] = malha64(M); conta('%s: %d triângulos de pelo nos braços' % (q, len(M['i'])))
        grava(os.path.join(pasta, 'fios-%s.js' % q), 'window.__GP.pacote("fios:%s", %s);\n' % (q, json.dumps(d))); conta('%s: %.0f s, %d kB' % (q, time.time() - t, os.path.getsize(os.path.join(pasta, 'fios-%s.js' % q)) // 1024))


if __name__ == '__main__':
    if len(sys.argv) < 3: print('uso: python arte/gente/fios.py PASTA MALHA [pai] [filha] [album]'); sys.exit(2)
    ar = sys.argv[3:]; quem = [a for a in ar if a in PESSOAS] or ([] if 'album' in ar else ['pai', 'filha'])
    if 'album' in ar or not os.path.exists(os.path.join(sys.argv[1], 'fios-album.js')): os.makedirs(sys.argv[1], exist_ok=True); album(sys.argv[1])
    faz(sys.argv[1], sys.argv[2], quem)
