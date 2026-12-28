# barro: the clay studio of the people and the beasts — a model without paint, in a sculptor's light: the same eight turns and the same
# three lights for every head, body and horse, so that a work is judged by its form and two works by nothing else. No Blender and no
# graphics card: what every point sees of five hundred directions of the sky is found once (barro.c), and any light is then a sum over
# them — soft shadows, the dark of the hollows, the light that the clay itself gives back.
#   python arte/gente/barro.py SAIDA.png MODELO.npz [MODELO.npz …] [vistas=frente,perfil…] [luzes=atelie,fogo,sol] [lado=420] [dirs=512]
#   a model: v (n, 3) in metres, +y up, the face toward +z; f (m, 3) or (m, 4); optional n (normals), c (n, 3: linear colour), k (n: roughness)
# from a script: import barro; barro.folha(saida, [('dele', modelo), …]); barro.Cena([modelo, …]).foto(giro, alto, …) for one picture;
# barro.filme(saida, quadros, …) for a clip (quadros: a list, or a function of the frame's number that gives the models of that frame).
import ctypes, hashlib, math, os, subprocess, sys, tempfile, time
import numpy as np
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); F32 = np.float32
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
BARRO = (.40, .375, .35)
# the eight turns: (the camera's turn round the model, its height — degrees)
VISTAS = {'frente': (0, 2), 'meia': (36, 3), 'perfil': (90, 0), 'costas-meia': (142, 6), 'costas': (180, 4), 'outra-meia': (-42, 0), 'de-baixo': (18, -30), 'de-cima': (24, 38)}
LUZES = ('atelie', 'fogo', 'sol')

_LIB = None
def lib():
    global _LIB
    if _LIB is None:
        c = open(os.path.join(AQUI, 'barro.c')).read(); so = os.path.join(tempfile.gettempdir(), 'barro-%s.so' % hashlib.md5(c.encode()).hexdigest()[:10])
        if not os.path.exists(so): t = '%s.%d' % (so, os.getpid()); subprocess.run(['cc', '-O3', '-ffast-math', '-fopenmp', '-shared', '-fPIC', os.path.join(AQUI, 'barro.c'), '-o', t, '-lm'], check=True); os.replace(t, so)
        _LIB = ctypes.CDLL(so)
    return _LIB
_p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)
_l, _f = ctypes.c_long, ctypes.c_float


def triangulos(f):
    f = np.asarray(f)
    if f.ndim == 1: f = f.reshape(-1, 3)
    if f.shape[1] == 3: return f.astype(np.int32)
    q = f[f[:, 3] >= 0]; t = f[f[:, 3] < 0][:, :3]; return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]], t]).astype(np.int32)  # (a quad whose fourth is -1 is a triangle)


def normais(v, f, junta=1e-6):
    """Smooth normals by the angles; the points at the same place (a seam) share theirs."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; fn = nrm(np.cross(b - a, c - a)); N = np.zeros_like(v, dtype=float)
    for p, q, r, k in ((a, b, c, 0), (b, c, a, 1), (c, a, b, 2)): w = np.arccos(np.clip((nrm(q - p) * nrm(r - p)).sum(1), -1, 1)); np.add.at(N, f[:, k], fn * w[:, None])
    if junta: _, i = np.unique(np.round(v / junta).astype(np.int64), axis=0, return_inverse=True); i = i.ravel(); S = np.zeros((i.max() + 1, 3)); np.add.at(S, i, N); N = S[i]
    return nrm(N)


def leva(m):
    """A model as the studio wants it, from a dict or an .npz."""
    if isinstance(m, str): z = np.load(m); m = {k: z[k] for k in z.files}
    v = np.asarray(m['v'], float); f = triangulos(m['f']); n = np.asarray(m['n'], float) if m.get('n') is not None else normais(v, f); c = m.get('c'); c = np.broadcast_to(np.asarray(BARRO if c is None else c, float), v.shape); k = m.get('k'); k = np.broadcast_to(np.asarray(.55 if k is None else k, float), v.shape[:1])
    return v, f, n, c, k


def chao(x0, x1, z0, z1, passo=.02, y=0., cor=(.30, .29, .28)):
    """A floor to stand on, fine enough to take the contact's shadow."""
    x, z = np.arange(x0, x1 + passo, passo), np.arange(z0, z1 + passo, passo); X, Z = np.meshgrid(x, z); v = np.stack([X.ravel(), np.full(X.size, y), Z.ravel()], 1); w = len(x); i = (np.arange(len(z) - 1)[:, None] * w + np.arange(w - 1)).ravel()
    return {'v': v, 'f': np.stack([i, i + w, i + w + 1, i + 1], 1), 'n': np.tile([0., 1, 0], (len(v), 1)), 'c': cor, 'k': .9}


def esfera(n):
    i = np.arange(n) + .5; y = 1 - 2 * i / n; a = math.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - y * y); return np.stack([r * np.cos(a), y, r * np.sin(a)], 1).astype(F32)


def _disco(D, d, raio, cor):
    """A round lamp: the same light whatever the number of directions that fall in it."""
    d = nrm(np.asarray(d, float)); c = D @ d; w = np.clip((c - math.cos(math.radians(raio * 1.25))) / (math.cos(math.radians(raio * .75)) - math.cos(math.radians(raio * 1.25))), 0, 1)
    if w.sum() < 1: w = np.maximum(w, (c == c.max()).astype(float))
    return (w / w.sum())[:, None] * np.asarray(cor, float)


def luz(nome, D, R):
    """The light that comes from each direction D (the share of the sphere already in it) but the key lamp's, and of this the direction, the strength and how wide it is (degrees): it is
    looked at apart, with directions of its own. R: the camera's axes (right, up, back): the studio's lamps go with the camera, the sun does not."""
    L = D @ R.T; dw = 4 * math.pi / len(D); y = D[:, 1]; de = lambda az, el: np.array([math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el))])
    if nome == 'fogo':  # a fire low at the right, the night behind
        k = de(52, -14); return (.045 + .03 * np.maximum(y, 0))[:, None] * np.array([.62, .75, 1.]) * dw + _disco(L, de(-150, 25), 18, (.22, .30, .42)), R.T @ k, (2.5, 1.34, .62), 11
    if nome == 'sol':  # noon in the street: a hard sun, a blue sky, the pale ground
        k = nrm(np.array([-.42, 1.55, .62])); return np.where(y[:, None] > 0, np.array([.20, .245, .31]) * (.75 + .5 * np.maximum(y, 0)[:, None]), np.array([.17, .15, .12])) * dw, k, (2.15, 2.02, 1.8), 4
    k = de(-44, 40); return (.055 + .07 * np.maximum(y, 0) + .03 * np.maximum(L[:, 0], 0))[:, None] * np.array([.92, 1., 1.12]) * dw + _disco(L, de(148, 22), 12, (.55, .61, .72)), R.T @ k, (1.62, 1.56, 1.46), 13


FUNDO = {'atelie': ((.105, .11, .12), (.035, .036, .04)), 'fogo': ((.030, .026, .028), (.008, .008, .010)), 'sol': ((.40, .45, .52), (.30, .29, .27))}
def tom(x): x = np.maximum(x, 0); y = 1 - np.exp(-1.15 * x); y = np.where(y <= .0031308, y * 12.92, 1.055 * y ** (1 / 2.4) - .055); return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)


def feixe(k, raio, n):
    """n directions that fill a round lamp evenly."""
    k = nrm(np.asarray(k, float)); a = nrm(np.cross(k, [0, 1, 0] if abs(k[1]) < .9 else [1, 0, 0])); b = np.cross(k, a); i = np.arange(n) + .5; r = np.tan(np.radians(raio)) * np.sqrt(i / n); t = i * 2.399963; return nrm(k + (r * np.cos(t))[:, None] * a + (r * np.sin(t))[:, None] * b).astype(F32)


class Cena:
    """The models of one picture, together (one shades the other)."""
    LAMPADA = 40  # directions given to the key lamp alone: with the three or four of the sky's that fell in it, every cast shadow had steps and a saw's edge that were the photographer's, not the form's
    def __init__(s, modelos, dirs=512, res=900, folga=None):
        V, F, N, C, K, k = [], [], [], [], [], 0
        for m in modelos: v, f, n, c, r = leva(m); V.append(v); F.append(f + k); N.append(n); C.append(c); K.append(r); k += len(v)
        s.v = np.concatenate(V); s.f = np.ascontiguousarray(np.concatenate(F), np.int32); s.n = np.concatenate(N); s.c = np.concatenate(C); s.k = np.concatenate(K); s.meio = (s.v.min(0) + s.v.max(0)) / 2; s.R = float(np.linalg.norm(s.v - s.meio, axis=1).max()) * 1.01; s.D = esfera(dirs); s.lampadas = {}
        q = np.ascontiguousarray(s.v - s.meio, F32); n = np.ascontiguousarray(s.n, F32); s.O = np.zeros((len(q), dirs), np.uint8); fo = folga or max(2.2 * s.R / res, .0006)
        lib().veus(_p(q), _p(n), _l(len(q)), _p(s.f), _l(len(s.f)), _p(s.D), _l(dirs), _l(res), _f(s.R), _f(fo), _p(s.O)); s.fo, s.res = fo, res; s.ao = np.clip(s.O.sum(1, dtype=np.int64) / 255. * (4 / dirs), 0, 1)

    def lampada(s, k, raio):
        """How much of the key lamp each point receives (seen, times the cosine)."""
        c = tuple(np.round(k, 4)) + (raio,)
        if c not in s.lampadas:
            D = feixe(k, raio, s.LAMPADA); O = np.zeros((len(s.v), len(D)), np.uint8); q = np.ascontiguousarray(s.v - s.meio, F32); n = np.ascontiguousarray(s.n, F32)
            lib().veus(_p(q), _p(n), _l(len(q)), _p(s.f), _l(len(s.f)), _p(D), _l(len(D)), _l(s.res), _f(s.R), _f(s.fo), _p(O)); s.lampadas = {c: O.mean(1) / 255.}  # (one is kept: the sun is the same from every side)
        return s.lampadas[c]

    def foto(s, giro=0., alto=0., nome='atelie', w=420, h=520, alvo=None, campo=None, fov=16., ss=2, olho=None, fundo=None):
        """giro, alto: where the camera stands (degrees; 0 before the face, 90 at its left cheek… seen from +x). campo: how many metres the picture's height covers."""
        W, H = w * ss, h * ss; alvo = s.meio if alvo is None else np.asarray(alvo, float); campo = campo or 2 * s.R; a, e = math.radians(giro), math.radians(alto)
        if olho is None: d = campo / 2 / math.tan(math.radians(fov) / 2); olho = alvo + d * np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
        olho = np.asarray(olho, float); z = nrm(olho - alvo); x = nrm(np.cross([0, 1, 0], z)); y = np.cross(z, x); R = np.stack([x, y, z]); foc = H / 2 / math.tan(math.radians(fov) / 2)
        q = s.v - olho; d = -(q @ z); ok = d > .02; d1 = np.where(ok, d, 1.); S = np.stack([W / 2 + (q @ x) / d1 * foc, H / 2 - (q @ y) / d1 * foc, -1 / d1], 1).astype(F32); S[~ok] = -1e6
        Z = np.full(W * H, 1e30, F32); T = np.full(W * H, -1, np.int32); B = np.zeros((W * H, 2), F32); lib().traca(_p(np.ascontiguousarray(S)), _p(s.f), _l(len(s.f)), _l(W), _l(H), _p(Z), _p(T), _p(B))
        L, k, forca, raio = luz(nome, s.D, R); E = np.zeros_like(s.v)
        for i in range(0, len(E), 20000): E[i:i + 20000] = s.O[i:i + 20000].astype(F32) @ (L / 255.).astype(F32)
        lamp = s.lampada(k, raio); E += lamp[:, None] * np.asarray(forca, float); nk = np.maximum(s.n @ k, 0); vk = np.clip(lamp / np.maximum(nk, .06), 0, 1)  # (how much of the lamp a point sees: for its sheen)
        media = (E * s.ao[:, None]).mean(0); E = E + (1 - s.ao)[:, None] * s.c * (media * .55 + E * .55)
        c0, c1 = [np.array(v) for v in (fundo or FUNDO[nome])]; img = (c0 + (c1 - c0) * np.linspace(0, 1, H)[:, None, None]) * np.ones((H, W, 1)); img = img.reshape(-1, 3); g = np.flatnonzero(T >= 0); t = s.f[T[g]]; b = np.stack([1 - B[g, 0] - B[g, 1], B[g, 0], B[g, 1]], 1) / d1[t]; b /= b.sum(1, keepdims=True); mix = lambda A: (A[t] * (b[..., None] if A.ndim > 1 else b)).sum(1)
        n = nrm(mix(s.n)); P = mix(s.v); v = nrm(olho - P); n = np.where(((n * v).sum(1) < 0)[:, None], nrm(n - v * (n * v).sum(1, keepdims=True) * 1.001), n); hh = nrm(v + k); nh = np.clip((n * hh).sum(1), 0, 1); r2 = np.clip(mix(s.k), .2, 1) ** 4; g_ = r2 / (math.pi * (nh * nh * (r2 - 1) + 1) ** 2); fr = .04 + .96 * (1 - np.clip((v * hh).sum(1), 0, 1)) ** 5
        img[g] = mix(E) * mix(s.c) + (np.clip((n @ k), 0, 1) * mix(vk) * g_ * fr * .25)[:, None] * np.asarray(forca); im = tom(img.reshape(H, W, 3)); return Image.fromarray(im).resize((w, h), Image.LANCZOS) if ss > 1 else Image.fromarray(im)


def _escreve(im, xy, t, cor=(225, 220, 210), tam=15):
    from PIL import ImageFont
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', tam)
    except OSError: f = None
    d.text(xy, t, fill=cor, font=f)


def folha(saida, modelos, vistas=None, luzes=LUZES, lado=420, dirs=512, campo=None, alvo=None, prop=1.24, legenda=True):
    """One sheet: for each model (a name and a model, or a list of models seen together) a row for each light, a column for each turn. Returns the seconds it took."""
    t0 = time.time(); vistas = vistas or list(VISTAS); w, h = lado, int(lado * prop); im = Image.new('RGB', (w * len(vistas), h * len(luzes) * len(modelos)), (12, 12, 14))
    for a, (nome, m) in enumerate(modelos):
        c = Cena(m if isinstance(m, (list, tuple)) else [m], dirs)
        for i, l in enumerate(luzes):
            for j, v in enumerate(vistas): g, e = VISTAS[v] if isinstance(v, str) else v; im.paste(c.foto(g, e, l, w, h, alvo=alvo, campo=campo), (j * w, (a * len(luzes) + i) * h))
        if legenda and nome: _escreve(im, (10, a * len(luzes) * h + 8), nome)
    im.save(saida, **({'quality': 92} if saida.lower().endswith(('jpg', 'jpeg')) else {})); return round(time.time() - t0, 1)


def filme(saida, quadros, n=None, fps=24, w=1280, h=440, dirs=128, res=700, pinta=None, legenda='', **foto):
    """A clip in clay: quadros a list of lists of models, or a function of the frame's number (then n). foto: what Cena.foto takes (or a function of the number); pinta(im, i): the last touch."""
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (w, h), '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', saida], stdin=subprocess.PIPE)
    for i in range(n or len(quadros)):
        ms = quadros(i) if callable(quadros) else quadros[i]; k = foto['foto'](i) if callable(foto.get('foto')) else foto; im = Cena(ms, dirs, res).foto(w=w, h=h, **k)
        if legenda: _escreve(im, (12, 10), legenda, tam=17)
        if pinta: im = pinta(im, i) or im
        p.stdin.write(im.convert('RGB').tobytes())
    p.stdin.close(); return p.wait()


if __name__ == '__main__':
    k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a and not a.endswith('.npz')); r = [a for a in sys.argv[1:] if a.split('=', 1)[0] not in k]
    print('%s s' % folha(r[0], [(os.path.basename(m)[:-4], m) for m in r[1:]], vistas=k['vistas'].split(',') if 'vistas' in k else None, luzes=k['luzes'].split(',') if 'luzes' in k else LUZES, lado=int(k.get('lado', 420)), dirs=int(k.get('dirs', 512))))
