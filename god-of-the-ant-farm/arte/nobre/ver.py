# ver: a quick, honest look at a model of the pack — its light shape with its baked pictures (never the high one), shaded the way
# the game shades it (a physical material, the tangent frame from the uv's slopes as three.js takes it, the AO on what the room
# gives, the room reflected by roughness), under a hall's light: a high window with its shadow, a warm fire, a pale floor. No
# Blender: a page of C (ver.c, built once in the temporary folder: it needs cc) — a second a view, on a busy machine too.
#   ver.folha('trono.png', lod, a, n, o)                 lod = (V, N, UV, F); a, n, o as Pacote.tex takes them
#   ver.folha(saida, [(lod, (a, n, o)), …], …)           several models at once, each with its pictures (a scene)
#   python arte/nobre/ver.py grego trono saida.png [noite] [longe]      a model as the pack has it
import ctypes, hashlib, math, os, subprocess, sys, tempfile, time
import numpy as np
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
F32 = np.float32
VISTAS = ((28, 8, 1.0), (-62, 5, 1.0), (180, 10, 1.0))  # (turn, height — degrees —, how near)
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


_LIB = None
def lib():
    global _LIB
    if _LIB is None:
        c = open(os.path.join(AQUI, 'ver.c')).read(); so = os.path.join(tempfile.gettempdir(), 'nobre-ver-%s.so' % hashlib.md5(c.encode()).hexdigest()[:10])
        if not os.path.exists(so): tmp = '%s.%d' % (so, os.getpid()); subprocess.run(['cc', '-O3', '-ffast-math', '-fno-finite-math-only', '-shared', '-fPIC', os.path.join(AQUI, 'ver.c'), '-o', tmp, '-lm'], check=True); os.replace(tmp, so)
        _LIB = ctypes.CDLL(so)
    return _LIB
_p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)
_l, _d = ctypes.c_long, ctypes.c_double


def raster(S, F, w, h, bar=True):
    T = np.full(w * h, -1, np.int64); B1, B2 = (np.zeros(w * h, F32), np.zeros(w * h, F32)) if bar else (None, None); Z = np.full(w * h, 1e300 if bar else 1e299); S = np.ascontiguousarray(S, np.float64); F = np.ascontiguousarray(F, np.int64); lib().raster(_p(S), _p(F), _l(len(F)), _l(w), _l(h), _p(T), _p(B1), _p(B2), _p(Z)); return T, B1, B2, Z


# ------------------------------ the hall ------------------------------
_AMB = {}
def ambiente(noite):
    """The room as the surfaces see it: its diffuse light by the normal, its reflection by the roughness (a table of directions blurred)."""
    if noite in _AMB: return _AMB[noite]
    H, W = 48, 96; th = (np.arange(H) + .5) / H * math.pi; ph = (np.arange(W) + .5) / W * 2 * math.pi; T, Pp = np.meshgrid(th, ph, indexing='ij'); D = np.stack([np.sin(T) * np.sin(Pp), np.cos(T), np.sin(T) * np.cos(Pp)], -1).reshape(-1, 3); da = (np.sin(T) * (math.pi / H) * (2 * math.pi / W)).ravel(); L = np.zeros((len(D), 3)); y = D[:, 1]
    L += np.where(y[:, None] < -.25, np.array([.30, .26, .20]), np.array([.17, .135, .10])) * (.12 if noite else 1); L += np.maximum(y, 0)[:, None] * np.array([-.06, -.04, -.03]) * (.1 if noite else 1)
    def caixa(az, el, waz, wel, cor): a = (np.degrees(Pp.ravel()) - az + 180) % 360 - 180; e = 90 - np.degrees(T.ravel()); L[(np.abs(a) < waz) & (np.abs(e - el) < wel)] = cor
    if noite: caixa(48, -4, 6, 8, (14, 6.4, 2.1)); caixa(-52, -6, 6, 8, (12, 5.4, 1.7)); caixa(170, 5, 5, 6, (5, 2.3, .8))
    else:
        for a in (-70, -46, -22, 150, 176, 202): caixa(a, 36, 7, 17, (5.2, 5.4, 5.6) if a < 100 else (3.2, 3.6, 4.2))
        caixa(62, 0, 6, 8, (7, 3.2, 1.1))
    cos = D @ D.T; dif = (np.clip(cos, 0, 1) * da) @ L / math.pi; tab = [L.copy()]
    for r in (.12, .25, .4, .55, .75, 1.0): a = max(r * r, .015); hz = np.clip((1 + cos) / 2, 0, 1); p = a * a / np.maximum((hz * (a * a - 1) + 1) ** 2, 1e-9) * np.clip(cos, 0, 1) * da; tab.append((p @ L) / p.sum(1, keepdims=True))
    _AMB[noite] = (dif.reshape(H, W, 3).astype(F32), np.stack(tab).reshape(7, H, W, 3).astype(F32)); return _AMB[noite]


# ------------------------------ a sheet ------------------------------
def _prep(t):
    a, n, o = [np.asarray(x) for x in t]; f = lambda x: x.astype(F32) / 255 if x.dtype == np.uint8 else x.astype(F32); a, o = f(a), f(o); n = f(n) * 2 - 1 if n.dtype == np.uint8 or n.min() >= -1e-3 else n.astype(F32)
    M = np.concatenate([lin(a[..., :3]).astype(F32), n[..., :3], o[..., :3]], -1); mips = [M]
    while min(mips[-1].shape[:2]) > 8: q = mips[-1]; mips.append((q[0::2, 0::2] + q[1::2, 0::2] + q[0::2, 1::2] + q[1::2, 1::2]) / 4)
    return mips


def quadro(cena, olho, alvo, w, h, fov, noite, y0, luz, ss, S):
    W, H = w * ss, h * ss; V, N, UV, F, qual, mips = cena; olho = np.asarray(olho, float); z = nrm(olho - alvo); x = nrm(np.cross([0, 1, 0], z)); y = np.cross(z, x); foc = H / 2 / math.tan(math.radians(fov) / 2); q = V - olho; d = -(q @ z); d = np.where(d < .02, np.nan, d); sc = np.stack([W / 2 + (q @ x) / d * foc, H / 2 - (q @ y) / d * foc, -1 / d], 1); T, B1, B2, _ = raster(np.nan_to_num(sc, nan=1.0), F, W, H); K = np.nan_to_num(1 / d, nan=1.0)
    amb, tab = ambiente(noite); Lz = np.array([[*p, *c, sh] for p, c, sh in LUZES(noite, S, luz)], F32); lz = nrm(Lz[0, :3].astype(float)); lx = nrm(np.cross([0, 1, 0], lz)); ly = np.cross(lz, lx); R = S * 1.5; res = 1100
    Zs = raster(np.stack([((V @ lx) / R * .5 + .5) * res, ((V @ ly) / R * .5 + .5) * res, -(V @ lz)], 1), F, res, res, False)[3]; fl = [m for ms in mips for m in ms]; m0 = np.cumsum([0] + [len(ms) for ms in mips]).astype(np.int64); mp = (ctypes.c_void_p * len(fl))(*[m.ctypes.data for m in fl]); mh, mw = [np.array([m.shape[k] for m in fl], np.int64) for k in (0, 1)]; out = np.zeros((H, W, 3), F32); cam = np.concatenate([olho, x, y, z]); sol = np.concatenate([lx, ly, lz])
    lib().pinta(_p(V), _p(N), _p(UV), _p(F), _l(len(F)), _p(qual), mp, _p(mw), _p(mh), _p(m0), _p(T), _p(B1), _p(B2), _p(K), _l(W), _l(H), _p(cam), _d(foc), _p(amb), _p(tab), _p(Lz), _l(len(Lz)), _p(Zs), _l(res), _p(sol), _d(R), _d(S), _d(y0), _p(out)); return out


def LUZES(noite, S, k):
    if noite: return [(np.array([1.5, .9, 1.9]) * S, np.array([1, .50, .19]) * 5.5 * k, 1), (np.array([-1.9, .5, 1.2]) * S, np.array([1, .48, .17]) * 4 * k, 0)]
    return [(np.array([-2.0, 3.1, 2.3]) * S, np.array([1, .95, .86]) * 34 * k, 1), (np.array([2.4, .8, 1.0]) * S, np.array([1, .58, .26]) * 2.0 * k, 0), (np.array([.6, 2.6, -2.8]) * S, np.array([.72, .84, 1]) * 9 * k, 0)]


def folha(saida, modelo, a=None, n=None, o=None, vistas=VISTAS, perto=None, lado=560, noite=False, legenda='', luz=1.0, escala=None, colunas=4, ss=2, **_):
    """One sheet; perto: [((x, y, z) looked at, distance, turn, height), …] close-ups. Returns the seconds it took."""
    t0 = time.time(); ms = modelo if a is None else [(modelo, (a, n, o))]; V, N, U, F, q, mips = [], [], [], [], [], []; k = 0
    for i, (l, t) in enumerate(ms): v, nn, uv, f = [np.asarray(x) for x in l]; V.append(v); N.append(nn); U.append(uv); F.append(f.reshape(-1, 3) + k); q.append(np.full(len(F[-1]), i)); k += len(v); mips.append(_prep(t))
    V = np.concatenate(V).astype(float); cena = [V, np.ascontiguousarray(np.concatenate(N), np.float64), np.ascontiguousarray(np.concatenate(U), np.float64), np.ascontiguousarray(np.concatenate(F), np.int64), np.concatenate(q).astype(np.int32), [[np.ascontiguousarray(m, F32) for m in ms] for ms in mips]]; lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; R = np.linalg.norm(hi - lo) / 2; S = escala or R; cena[0] = np.ascontiguousarray(V - c); tiles = []; asp = np.clip((hi[1] - lo[1]) / max(np.hypot(hi[0] - lo[0], hi[2] - lo[2]), .01), .5, 1.5); h = int(lado * asp)
    def tira(alvo, dist, g, e, fov): g, e = math.radians(g), math.radians(e); D = np.array([math.sin(g) * math.cos(e), math.sin(e), math.cos(g) * math.cos(e)]); alvo = np.asarray(alvo, float) - c; I = quadro(cena, alvo + D * dist, alvo, lado, h, fov, noite, lo[1] - c[1], luz, ss, S); I = I.reshape(h, ss, lado, ss, 3).mean((1, 3)); I = np.clip(I, 0, 1); I = np.where(I <= .0031308, I * 12.92, 1.055 * np.maximum(I, 1e-8) ** (1 / 2.4) - .055); tiles.append(Image.fromarray(np.uint8(I * 255 + .5)))
    for g, e, z in vistas: tira(c, R / math.sin(math.radians(15)) * .93 / z / min(1, max(asp, .75)) ** .3, g, e, 30)
    for p in perto or []: tira(p[0], p[1], p[2], p[3], 34)
    W = min(len(tiles), colunas); L = -(-len(tiles) // W); im = Image.new('RGB', (W * lado, L * h), (20, 18, 16)); [im.paste(t, ((i % W) * lado, (i // W) * h)) for i, t in enumerate(tiles)]; ImageDraw.Draw(im).text((8, 6), legenda, fill=(255, 240, 210)); im.save(saida); return time.time() - t0


def argila(saida, malha, vistas=VISTAS, cor=(.62, .57, .50), rug=.6, **kw):
    """A sheet of a high shape in plain clay, before any bake: is it well sculpted?"""
    import forma as f; ms = malha if isinstance(malha, (list, tuple)) else [malha]; c = np.zeros((16, 16, 3), F32); n = c.copy(); n[..., 2] = 1; o = c + np.array([1, rug, 0], F32); return folha(saida, [((m.V, m.normais(), np.zeros((len(m.V), 2)), m.tri()), (c + np.array(cor, F32), n, o)) for m in ms], vistas=vistas, **kw)


def do_pacote(povo, nome, saida, noite=False, k=0, pasta=None, **kw):
    import pacote as p; d = p.le(povo, pasta); m = d['modelos'][nome]; t = d['tex'][m['set']]; return folha(saida, p.forma(m, k), *[p.figura(t[q]) for q in 'ano'], noite=noite, legenda='%s@%d  %d tri  %s %d' % (nome, k, m['lod'][min(k, len(m['lod']) - 1)]['nt'], m['set'], t['w']), **kw)


if __name__ == '__main__':
    a = sys.argv[1:]; print('%.0f s' % do_pacote(a[0], a[1], os.path.abspath(a[2]), 'noite' in a, 1 if 'longe' in a else 0))
