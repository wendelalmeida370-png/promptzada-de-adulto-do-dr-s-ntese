# relevo: from a drawing to carved stone. A Folha is a sheet of wall in metres; what is drawn on it — vector shapes, in
# layers, each with its own section (round, chamfered, hollow…), or the game's own beasts and people flattened into a
# bas-relief — becomes a height in metres, and the height becomes what the game reads: the relief (true: the slope of the
# stone), the contact shade by the horizon, the colour with its worn edges and its dust in the hollows, the roughness, the metal.
#
#   from relevo import *;  import motivos as mo
#   F = Folha(2.56, .32, 800)                    # 2.56 m of a strip .32 m high, 800 pixels a metre; it runs on without a seam
#   m = F.mascara(lambda c, p: mo.meandro(c, p, F.w, .06, .26, 6))      # drawn in metres, y UP from the foot of the sheet
#   F.poe(m, .012, 'redondo', .006)              # raised 12 mm, its shoulder 6 mm wide
#   F.pinta(m, '#d9a441', metal=1, asp=.34)      # gold
#   a, n, o = F.assa()                           # colour, relief, AO/roughness/metal: numpy (h, w, 3), ready for pacote.py
#   ver([a, n, o], 'folha.png')                  # an honest look: lit from the side, by a fire and by the sky
#
# Everything a sheet does wraps round in x (and in y with em_y=True): nothing drawn near an end is cut there.
import json, os, subprocess, tempfile
import numpy as np, skia
from scipy import ndimage as nd, fft as sf

AQUI = os.path.dirname(os.path.abspath(__file__))


def hexa(c):
    """'#rrggbb' (or three numbers) → sRGB 0..1."""
    if isinstance(c, str): c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
    return np.asarray(c, np.float32)


lin = lambda s: np.where(s <= .04045, s / 12.92, ((np.maximum(s, 0) + .055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - .055)
suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
misto = lambda a, b, k: a + (b - a) * k


def borra(a, s, wx=True, wy=False):
    return a if s <= 0 else nd.gaussian_filter(a, s, mode=('wrap' if wy else 'nearest', 'wrap' if wx else 'nearest') + (('nearest',) if a.ndim == 3 else ()))


def ruido(h, w, passo, seed, oit=4, wx=True, wy=True, k=.5):
    """A smooth noise of −1..1 (std ≈ .35), its largest grain `passo` pixels, tiling where told."""
    r = np.random.default_rng(seed); s = np.zeros((h, w), np.float32); amp = 1.; tot = 0.
    for _ in range(oit):
        if passo < 1.5: break
        ny, nx = max(2, int(round(h / passo))), max(2, int(round(w / passo))); g = r.standard_normal((ny, nx)).astype(np.float32)
        g = np.pad(g, 3, mode='wrap'); y = (np.arange(h) + .5) * ny / h + 2.5; x = (np.arange(w) + .5) * nx / w + 2.5
        z = nd.map_coordinates(nd.spline_filter(g, 3), np.meshgrid(y, x, indexing='ij', sparse=False), order=3, prefilter=False, mode='nearest') if h * w < 4e5 else _spl(g, y, x)
        s += z * amp; tot += amp * amp; amp *= k; passo = passo / 2
    return s / np.sqrt(tot or 1) * .55  # (a grain finer than a pixel is no grain, not a hole in the picture)


def _spl(g, y, x):
    """A cubic noise by rows then columns: the same surface at a tenth of the time."""
    def w(t):
        f = t - np.floor(t); i = np.floor(t).astype(int); return i, np.stack([(1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6, (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6])
    iy, wy = w(y); ix, wx = w(x); a = sum(wy[k][:, None] * g[np.clip(iy - 1 + k, 0, g.shape[0] - 1)] for k in range(4))
    return sum(wx[k][None] * a[:, np.clip(ix - 1 + k, 0, g.shape[1] - 1)] for k in range(4)).astype(np.float32) * 1.6


# ------------------------------ the pen ------------------------------
def tinta(**k): return skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, **k)


def traco(w, ponta='round', canto='round'):
    return tinta(Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap={'round': skia.Paint.kRound_Cap, 'butt': skia.Paint.kButt_Cap, 'square': skia.Paint.kSquare_Cap}[ponta],
                 StrokeJoin={'round': skia.Paint.kRound_Join, 'miter': skia.Paint.kMiter_Join, 'bevel': skia.Paint.kBevel_Join}[canto])


class Folha:
    def __init__(self, w, h, ppm, ss=2, em_x=True, em_y=False, cor='#e9e2d4', asp=.55, seed=1, H=None, W=None):
        """w × h metres at ppm pixels a metre (W, H: the pixels said, when a power of two must be met: then x and y may differ a little)."""
        self.w, self.h, self.ss, self.em_x, self.em_y, self.seed = w, h, ss, em_x, em_y, seed
        self.W = (W or int(round(w * ppm))); self.H = (H or int(round(h * ppm))); self.nx, self.ny = self.W * ss, self.H * ss; self.px, self.py = self.nx / w, self.ny / h  # (samples a metre)
        self.z = np.zeros((self.ny, self.nx), np.float32); self.c = np.broadcast_to(lin(hexa(cor)), (self.ny, self.nx, 3)).astype(np.float32).copy()
        self.r = np.full((self.ny, self.nx), asp, np.float32); self.m = np.zeros((self.ny, self.nx), np.float32); self.rng = np.random.default_rng(seed)

    # -- drawing: a function of (canvas, paint) in metres, x to the right, y UP
    def mascara(self, desenha, cor=False):
        s = skia.Surface(self.nx, self.ny); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT if cor else skia.ColorBLACK)
        for dx in ((-1, 0, 1) if self.em_x else (0,)):
            for dy in ((-1, 0, 1) if self.em_y else (0,)):
                c.save(); c.translate(dx * self.nx, dy * self.ny); c.translate(0, self.ny); c.scale(self.px, -self.py); desenha(c, tinta()); c.restore()
        a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
        return a.astype(np.float32) / 255 if cor else a[..., 0].astype(np.float32) / 255

    def faixa(self, y0, y1):
        """The whole length between two heights, its edges true to a part of a pixel."""
        y = self.ny - np.arange(self.ny + 1) ; a = np.clip(np.minimum(y[:-1], y1 * self.py) - np.maximum(y[1:], y0 * self.py), 0, 1)
        return np.repeat(a[:, None].astype(np.float32), self.nx, 1)

    def dist(self, m, fora=False, teto=None):
        """Metres from the edge, inside a mask (outside: fora); no further than teto is asked: only then is it quick."""
        b = (m < .5) if fora else (m >= .5); mx = int((teto or .08) * self.px) + 2; px = min(mx, self.nx) if self.em_x else 0; py = min(mx, self.ny) if self.em_y else 0
        if not b.any(): return np.zeros_like(m)
        linhas = np.where(b.any(1))[0]; y0, y1 = max(0, linhas[0] - 1), min(self.ny, linhas[-1] + 2)
        if self.em_y: y0, y1 = 0, self.ny
        q = np.pad(b[y0:y1], ((py, py), (px, px)), mode='wrap') if px or py else b[y0:y1]
        d = nd.distance_transform_edt(q, sampling=(1 / self.py, 1 / self.px)); d = d[py:py + y1 - y0, px:px + self.nx]; o = np.zeros_like(m); o[y0:y1] = np.maximum(d - .5 / self.px, 0); return o

    def secao(self, m, jeito='redondo', larg=.01):
        """0..1 across a shape from its edge inward: how the chisel left it."""
        if jeito == 'reto': return m
        d = self.dist(m, teto=larg); t = np.clip(d / larg, 0, 1)
        if jeito == 'redondo': return np.sqrt(np.maximum(1 - (1 - t) ** 2, 0))
        if jeito == 'chanfro': return t
        if jeito == 'cova': return 1 - np.sin(t * np.pi / 2) * .75  # (a rim, and the middle scooped out)
        if jeito == 'suave': return t * t * (3 - 2 * t)
        if jeito == 'folha': return .35 + .65 * np.sin(t * np.pi / 2)                                                        # (a step, then swelling to the vein)
        if jeito == 'cordao': return np.clip(t * 3, 0, 1) * (.55 + .45 * np.sin(np.clip(t, 0, 1) * np.pi / 2))
        raise ValueError(jeito)

    def poe(self, m, alto, jeito='redondo', larg=.01, modo='max', base=None):
        """A shape raised `alto` metres over the sheet (or over `base`): max — it stands beside what is there —, soma — on top of it —, sobre — in front, cutting what it covers."""
        s = self.secao(m, jeito, larg) * alto
        if modo == 'soma': self.z += s
        elif modo == 'sobre': b = (0 if base is None else base); self.z = np.where(m > .5, b + s, self.z)
        else: self.z = np.where(m > .02, np.maximum(self.z, (0 if base is None else base) + s), self.z)
        return self

    def cava(self, m, fundo, jeito='redondo', larg=.01): self.z -= self.secao(m, jeito, larg) * fundo; return self

    def perfil(self, pts):
        """A moulding run along the sheet: its section as [(height, out) …] from the foot up, metres; steps where two heights are the same."""
        y = (self.ny - .5 - np.arange(self.ny)) / self.py; p = np.array(pts, float); yy = p[:, 0] + np.arange(len(p)) * 1e-7; self.z += np.interp(y, yy, p[:, 1]).astype(np.float32)[:, None]; return self

    def pinta(self, m, cor, k=1., asp=None, metal=None):
        """Paint over what m covers. Paint is not metal: where it hides gold the gold is gone (and its polish), unless metal says otherwise."""
        a = np.clip(m * k, 0, 1); self.c += (lin(hexa(cor)) - self.c) * a[..., None]; d = a > .5
        if asp is not None: self.r += (asp - self.r) * a
        elif metal is None: self.r = np.where(d & (self.m > .5), np.maximum(self.r, .5), self.r)
        self.m = np.where(d, float(metal or 0), self.m)
        return self

    def mao(self, k=.0004, passo=.03):
        """The chisel's hand: nothing by hand is flat."""
        self.z += ruido(self.ny, self.nx, passo * self.px, self.seed + 91, 3, wy=self.em_y) * k * 2.2; return self

    # -- what the height says of itself
    def fundos(self, r=.01): d = borra(self.z, r * self.px, self.em_x, self.em_y) - self.z; return np.clip(d / (.25 * r), 0, 1)
    def quinas(self, r=.004): d = self.z - borra(self.z, r * self.px, self.em_x, self.em_y); return np.clip(d / (.22 * r), 0, 1)

    def gasta(self, poeira='#6d5f4c', k_po=.5, k_qu=.25, r=.012):
        """Time: dust and old varnish in the hollows, the edges rubbed clean."""
        f = np.clip(self.fundos(r) + .6 * self.fundos(r * 3), 0, 1); q = self.quinas(r * .4); d = lin(hexa(poeira)); d = d / d.max() * .30
        self.c *= 1 - (1 - d) * (f * k_po)[..., None]; self.c *= (1 + q * k_qu)[..., None]
        self.r = np.clip(self.r + f * .22 - q * .06, .05, 1); return self

    def assa(self, forca=1., ao=1., raios=(.004, .012, .035, .09)):
        """→ colour (sRGB), relief (unit vectors, +y up), AO/roughness/metal: at the sheet's own pixels."""
        ss, H, W = self.ss, self.H, self.W; dn = lambda a: a.reshape(H, ss, W, ss, *a.shape[2:]).mean((1, 3)); z = self.z
        gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) * .5 * self.px; gy = (np.roll(z, -1, 0) - np.roll(z, 1, 0)) * .5 * self.py
        if not self.em_x: gx[:, 0], gx[:, -1] = 0, 0
        if not self.em_y: gy[0], gy[-1] = 0, 0
        n = np.stack([-gx * forca, gy * forca, np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); n = dn(n); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        zz = dn(z); A = horizonte(zz * forca, self.W / self.w, self.H / self.h, raios, self.em_x, self.em_y); A = np.clip(1 - (1 - A) * ao, 0, 1)
        m = dn(self.m); a = np.clip(srgb(np.clip(dn(self.c), 0, 1)), 0, 1)
        return a.astype(np.float32), n.astype(np.float32), np.stack([A, np.clip(dn(self.r), .04, 1), (m > .5).astype(np.float32)], -1).astype(np.float32)


def horizonte(z, px, py, raios=(.004, .012, .035, .09), wx=True, wy=False, dirs=12):
    """How much of the sky each point of a height sees: in each direction the steepest thing in its way (metres; px, py samples a metre)."""
    s = np.zeros_like(z); H, W = z.shape
    for k in range(dirs):
        a = 2 * np.pi * (k + .5) / dirs; alto = np.zeros_like(z)
        for r in raios:
            dx, dy = int(round(np.cos(a) * r * px)), int(round(np.sin(a) * r * py))
            if not dx and not dy: continue
            d = np.hypot(dx / px, dy / py); q = np.roll(z, (dy, dx), (0, 1))
            if not wy and dy: q[(slice(0, dy) if dy > 0 else slice(dy, None))] = z[(slice(0, dy) if dy > 0 else slice(dy, None))]
            if not wx and dx: q[:, (slice(0, dx) if dx > 0 else slice(dx, None))] = z[:, (slice(0, dx) if dx > 0 else slice(dx, None))]
            alto = np.maximum(alto, (q - z) / d)
        s += alto / np.sqrt(1 + alto * alto)
    return 1 - s / dirs


# ------------------------------ the figures: the game's beasts and people as bas-relief ------------------------------
class Figura:
    """A posed figure of arte/nobre/figuras.js: its parts as meshes, the front to +Z; and how it is laid on a sheet."""
    def __init__(self, d, buf):
        self.id, self.juntas, self.mats = d['id'], d['juntas'], d.get('mats'); self.partes = {}
        for p in d['partes']:
            g = lambda o, n, t: np.frombuffer(buf, t, n, o).copy()
            self.partes[p['nome']] = dict(P=g(p['p'], p['n'] * 3, '<f4').reshape(-1, 3), F=g(p['i'], p['tris'] * 3, '<u4').reshape(-1, 3), Z=g(p['z'], p['n'], 'u1'), R=g(p['r'], p['n'] * 4, 'u1').reshape(-1, 4) if p['r'] >= 0 else None)

    def tudo(self): return [(k, p['P'], p['F'], p['Z']) for k, p in self.partes.items()]


def figuras(pedido, guarda=None):
    """Asks the game for posed figures (a list, see figuras.js) → { id: Figura }."""
    d = guarda or tempfile.mkdtemp(); os.makedirs(d, exist_ok=True); f = os.path.join(d, 'pedido.json'); o = os.path.join(d, 'figuras')
    txt = json.dumps(pedido)
    if not (os.path.exists(o + '.json') and os.path.exists(f) and open(f).read() == txt):
        open(f, 'w').write(txt); subprocess.run(['node', os.path.join(AQUI, 'figuras.js'), f, o], check=True)
    buf = open(o + '.bin', 'rb').read(); return {d['id']: Figura(d, buf) for d in json.load(open(o + '.json'))}


def subdivide(P, F, n=1):
    """Each triangle in four, the new points on a smooth surface (the points' own normals bend the edges): a low mesh made round."""
    for _ in range(n):
        N = normais(P, F); E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); U, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.reshape(3, -1)
        a, b = P[U[:, 0]], P[U[:, 1]]; na, nb = N[U[:, 0]], N[U[:, 1]]; d = b - a; mid = (a + b) / 2 + ((d * nb).sum(1, keepdims=True) * nb - (d * na).sum(1, keepdims=True) * na) / 8 * (np.sum(na * nb, 1, keepdims=True) > .3)
        k = len(P) + inv; P = np.concatenate([P, mid]); F = np.concatenate([np.stack([F[:, 0], k[0], k[2]], 1), np.stack([F[:, 1], k[1], k[0]], 1), np.stack([F[:, 2], k[2], k[1]], 1), np.stack([k[0], k[1], k[2]], 1)])
    return P, F


def normais(P, F):
    q = np.round(P, 5); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(-1); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros((inv.max() + 1, 3))
    for k in range(3): np.add.at(N, inv[F[:, k]], f)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); return N[inv]


def tubo(a, b, r0, r1=None, n=10):
    """A rod between two points (a spear, a rein, a wheel's spoke): points and triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float); r1 = r0 if r1 is None else r1; d = b - a; d /= np.linalg.norm(d); u = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
    t = np.arange(n) * 2 * np.pi / n; ring = np.cos(t)[:, None] * u + np.sin(t)[:, None] * v; P = np.concatenate([a + ring * r0, b + ring * r1, a[None], b[None]]); i = np.arange(n); j = (i + 1) % n
    return P, np.concatenate([np.stack([i, j, n + i], 1), np.stack([j, n + j, n + i], 1), np.stack([j, i, 0 * i + 2 * n], 1), np.stack([n + i, n + j, 0 * i + 2 * n + 1], 1)])


def caminho(pts, r, n=8):
    """A rod along points (a rein, a strap)."""
    V, F = [], []; o = 0; pts = np.asarray(pts, float)
    for a, b in zip(pts[:-1], pts[1:]): p, f = tubo(a, b, r, n=n); V.append(p); F.append(f + o); o += len(p)
    return np.concatenate(V), np.concatenate(F)


def raster(P, F, nx, ny, px, x0, y0, extra=None):
    """The nearest thing in each pixel seen along −z (x right, y up, z to the eye): depth (−inf where nothing), and `extra`'s value there. By rows of samples: quick for small triangles."""
    A, B, C = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; S = lambda Q: np.stack([(Q[:, 0] - x0) * px, ny - (Q[:, 1] - y0) * px, Q[:, 2]], 1); a, b, c = S(A), S(B), S(C)
    lado = np.maximum.reduce([np.abs(b[:, :2] - a[:, :2]).max(1), np.abs(c[:, :2] - a[:, :2]).max(1), np.abs(c[:, :2] - b[:, :2]).max(1)]); n = np.clip(np.ceil(lado * 1.5), 1, 400).astype(int); D = np.full(nx * ny, -np.inf); I = np.full(nx * ny, -1, np.int64)
    ordem = []
    for q in np.unique(n):
        k = np.where(n == q)[0]; ii, jj = np.meshgrid(np.arange(q + 1), np.arange(q + 1), indexing='ij'); g = ii + jj <= q; u, v = ii[g] / q, jj[g] / q; w = 1 - u - v
        for part in np.array_split(k, max(1, len(k) * len(u) // 2000000 + 1)):
            p = a[part][:, None] * w[None, :, None] + b[part][:, None] * u[None, :, None] + c[part][:, None] * v[None, :, None]
            X = np.floor(p[..., 0]).astype(np.int64); Y = np.floor(p[..., 1]).astype(np.int64); ok = (X >= 0) & (X < nx) & (Y >= 0) & (Y < ny); id = (Y * nx + X)[ok]; z = p[..., 2][ok]; t = np.broadcast_to(part[:, None], X.shape)[ok]
            ordem.append((id, z, t))
    id = np.concatenate([o[0] for o in ordem]); z = np.concatenate([o[1] for o in ordem]); t = np.concatenate([o[2] for o in ordem]); s = np.argsort(z, kind='stable'); D[id[s]] = z[s]; I[id[s]] = t[s]
    D, I = D.reshape(ny, nx), I.reshape(ny, nx); return (D, None) if extra is None else (D, np.where(I >= 0, extra[np.maximum(I, 0)], -1))


def achata(D, px, alfa=2.2, corta=3.0, forma=1.):
    """A depth seen (−inf where nothing) made shallow as a sculptor does: the great slopes pressed, the small ones kept, no cliff
    inside the figure deeper than a chisel's cut. → a height in the depth's own metres, ≈ 0 at the figure's lowest."""
    m = np.isfinite(D); d = np.where(m, D, 0.); gx = np.zeros_like(d); gy = np.zeros_like(d); mx = m[:, 1:] & m[:, :-1]; my = m[1:] & m[:-1]
    gx[:, :-1] = np.where(mx, d[:, 1:] - d[:, :-1], 0) * px; gy[:-1] = np.where(my, d[1:] - d[:-1], 0) * px; g = np.hypot(gx, gy)
    k = np.log1p(alfa * np.minimum(g, corta)) / (alfa * np.maximum(g, 1e-6)); k = np.where(g < 1e-6, 1, k); gx *= k * forma; gy *= k * forma
    div = np.zeros_like(d); div[:, 0] += gx[:, 0]; div[:, 1:] += gx[:, 1:] - gx[:, :-1]; div[0] += gy[0]; div[1:] += gy[1:] - gy[:-1]
    # (outside, the ground is held near zero by a soft spring, so that each piece of a figure comes to its own level)
    H, W = d.shape; ly = 2 - 2 * np.cos(np.pi * np.arange(H) / H); lx = 2 - 2 * np.cos(np.pi * np.arange(W) / W); L = ly[:, None] + lx[None]; L[0, 0] = 1; h = sf.idctn(-sf.dctn(div, norm='ortho', workers=2) / L, norm='ortho', workers=2) / px
    if m.any(): h -= np.percentile(h[m], 2)
    return np.where(m, np.maximum(h, 0), 0.), m


# ------------------------------ an honest look ------------------------------
def ver(ano, arq=None, luz=((-.55, .5, .62), 1.0, '#fff2dc'), ceu=.30, fogo=((.75, -.35, .45), .35, '#ff9a4a'), rep=1, tam=None, exp=1.):
    """The three pictures lit as the game lights them (no shadow cast by the relief: the game casts none): a lamp from one side, a fire from the other, the sky."""
    a, n, o = ano; a = lin(a); A, R, M = o[..., 0:1], o[..., 1:2], o[..., 2:3]; v = np.array([0, 0, 1.]); out = np.zeros_like(a); f0 = .04 * (1 - M) + a * M; dif = a * (1 - M)
    for (d, k, cor) in (luz, fogo):
        l = np.array(d, float); l /= np.linalg.norm(l); nl = np.clip((n * l).sum(-1, keepdims=True), 0, 1); h = l + v; h /= np.linalg.norm(h); nh = np.clip((n * h).sum(-1, keepdims=True), 0, 1); al = np.maximum(R, .08) ** 2; D = al ** 2 / (np.pi * ((nh * nh * (al ** 2 - 1) + 1) ** 2)); vh = float(v @ h); F = f0 + (1 - f0) * (1 - vh) ** 5
        out += (dif / np.pi + F * D / (4 * np.maximum(.25 + .75 * nl, .2))) * nl * lin(hexa(cor)) * k * 3.1 * (.55 + .45 * A)
    r = 2 * n[..., 2:3] * n - v; up = np.clip(r[..., 1:2] * .5 + .5, 0, 1); janela = np.exp(-((r[..., 0:1] - .35) ** 2 + (r[..., 1:2] - .45) ** 2) / (.02 + R * R * .5)) / (1 + 8 * R * R) * 3; env = (.25 + .5 * up + janela)
    out += (dif * (.6 + .4 * n[..., 1:2]) + f0 * env * 1.2) * ceu * 2 * A
    p = np.clip(srgb(np.clip(out * exp, 0, 1)), 0, 1); p = np.uint8(p * 255 + .5); p = np.tile(p, (1, rep, 1)) if np.ndim(rep) == 0 else np.tile(p, (rep[0], rep[1], 1))
    if arq:
        from PIL import Image
        im = Image.fromarray(p)
        if tam: im = im.resize((tam, int(im.height * tam / im.width)), Image.LANCZOS)
        im.save(arq)
    return p
