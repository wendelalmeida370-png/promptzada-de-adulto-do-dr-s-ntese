# romano_plano: the flat art of the Roman hall — «a aula do mármore» (planos/vitrine.md §9): the entablature with its garlands, ox skulls
# and eagles, the mouldings, the four marbles, the octagonal coffer, the opus sectile, the candelabrum in relief, the great wheel of
# porphyry, the painted garden.
#   VENV/bin/python arte/nobre/povos/romano_plano.py [what …] [--pesa | --grava]
# what: altas baixas porfiro serpentina amarelo pavonazzetto caixao-oito piso candelabro emblema jardim (all of them by default).
# NOBRE_ESCALA=.5 makes them at half their pixels, for a quick look (in a draft folder of its own: never written to the game).
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
from relevo import *
import skia
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import motivos as mo, gente as ge
from afresco import marmore, veios, rumo, Mural, Quadro
from oficina import Oficina, M, volta

MARMORE, PORF, SERP, AMAR, OURO, PURP, LOURO = '#e6dfd2', '#5d1f26', '#2f5a45', '#d8a64a', '#f0c674', '#5a1f3c', '#4f6b3f'
OURO_ASP, L_FAIXA, ESC = .33, 4.0, float(os.environ.get('NOBRE_ESCALA') or 1)
PX = lambda n: int(n * ESC)
nuv = lambda h, w, p, *a, **k: ruido(h, w, max(p, 1.6), *a, **k)   # (a noise that never asks for less than a pixel)
of = Oficina('romano', MARMORE, '#a59a90', '#d6cab9', PORF, OURO, OURO_ASP, L_FAIXA); of.colunas = PX(2048); DIR = of.dir; ouro, contas, ovo_dardo, acaba = of.ouro, of.contas, of.ovo_dardo, of.acaba


# ------------------------------ the stones ------------------------------
def brecha(h, w, px, passo, seed, cores, massa, larg=.05, torce=.25, estica=1.8, ang=.5, tinge=None, vario=.14, fecha=.5, alem=.0, raio=.35):
    """A breccia: broken pieces of stone in their cement. passo: metres between pieces; cores: [(hex, share), …] of the pieces; massa: the cement's; larg: its
    width, a part of passo; estica, ang: how the bed pressed them; fecha: how much of the seams healed; tinge: (hex, k, reach) — the stain the cement
    leaves in the pieces —; raio: how unequal they are. → the colour (linear), the seam 0..1, the pieces' numbers. It tiles."""
    r = np.random.default_rng(seed); W, H = w / px, h / px; n = max(4, int(W * H / passo ** 2)); S = np.stack([r.uniform(0, W, n), r.uniform(0, H, n)], 1); R = passo * raio * r.uniform(-1, 1, n) ** 3
    A = np.array([[np.cos(ang), np.sin(ang)], [-np.sin(ang) * estica, np.cos(ang) * estica]]) / np.sqrt(estica); D = np.array([(i * W, j * H) for i in (-1, 0, 1) for j in (-1, 0, 1)]); T = np.concatenate([S + d for d in D]); RT = np.tile(R, 9); ids = np.tile(np.arange(n), 9)
    p = passo * px; X = (np.arange(w) + .5)[None] / px + (nuv(h, w, p * .9, seed + 1, 5, k=.6) * torce * passo); Y = (np.arange(h) + .5)[:, None] / px + (nuv(h, w, p * .9, seed + 2, 5, k=.6) * torce * passo); Q = np.stack([X, Y], -1).reshape(-1, 2) @ A.T
    d, i = cKDTree(T @ A.T).query(Q, k=6, workers=2); e = d - RT[i]; o = np.argsort(e, 1)[:, :2]; L = np.arange(len(e)); e0, e1 = e[L, o[:, 0]], e[L, o[:, 1]]; dono = ids[i[L, o[:, 0]]].reshape(h, w); beira = ((e1 - e0) * .5).reshape(h, w).astype(np.float32)
    f = np.array([k for _, k in cores], float); q = r.choice(len(cores), n, p=f / f.sum()); base = np.stack([lin(hexa(c)) for c, _ in cores])[q] * r.uniform(1 - vario, 1 + vario, n)[:, None]; c = base[dono].astype(np.float32); c *= (1 + nuv(h, w, p * .35, seed + 3, 4) * .16 + rumo(h, w, p * .5, p * .05, -ang, seed + 4) * .05)[..., None]
    lw = larg * passo * np.clip(1 + nuv(h, w, p * 1.3, seed + 5, 3) * 1.9 - fecha * .8, .04, 3); s = 1 - suave(lw * .45, lw * 1.15 + 1.2 / px, beira); s = s * np.clip(1.15 - fecha * suave(-.1, .5, nuv(h, w, p * 1.7, seed + 6, 3)) * 1.1, .0, 1)
    if tinge: cor, k, alc = tinge; m = np.exp(-beira / (alc * passo)) * k * np.clip(.7 + nuv(h, w, p * .6, seed + 7, 4) * 1.1, 0, 1.3); c += (lin(hexa(cor)) - c) * np.clip(m, 0, 1)[..., None]
    cm = lin(hexa(massa)) * (1 + nuv(h, w, p * .12, seed + 8, 3) * .35 + alem)[..., None]; c += (cm - c) * s[..., None]; return c, s, dono


def _risca(c, h, w, px, passo, seed, cor, k, larg=.012, inclina=1, redes=((1., 1.), (.45, .6), (.2, .35)), torto=1., falha=.7): v = veios(h, w, passo * px, seed, larg, inclina, torto, redes, falha) * k; c += (lin(hexa(cor)) - c) * v[..., None]; return v


def _cristais(h, w, px, n_m2, tam, seed, cores, alongado=(1., 1.8), k=(.55, 1.)):
    """The pale crystals of a porphyry, each a small broken lozenge. → a colour sheet and how much it covers."""
    s = skia.Surface(w, h); cv = s.getCanvas(); cv.clear(skia.ColorTRANSPARENT); r = np.random.default_rng(seed); n = int(n_m2 * h * w / px ** 2); q = skia.Paint(AntiAlias=True)
    for _ in range(n):
        x, y = r.uniform(0, w), r.uniform(0, h); t = tam[0] + (tam[1] - tam[0]) * r.random() ** 2.6; a, b, g = t * px / 2 * r.uniform(*alongado), t * px / 2, r.uniform(0, np.pi); m = r.integers(5, 8); u = np.sort(r.uniform(0, 2 * np.pi, m)); P = np.stack([a * np.cos(u), b * np.sin(u)], 1); P = P @ np.array([[np.cos(g), np.sin(g)], [-np.sin(g), np.cos(g)]]) + [x, y]; c = hexa(cores[r.integers(len(cores))]); q.setColor4f(skia.Color4f(*(float(v) for v in c), float(r.uniform(*k))))
        for ox in ((0, w) if x < a else (0, -w) if x > w - a else (0,)):
            for oy in ((0, h) if y < a else (0, -h) if y > h - a else (0,)): cv.drawPath(mo.via(P + [ox, oy], True), q)
    a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType).astype(np.float32) / 255; return lin(a[..., :3]), a[..., 3]


def rocha(nome, h, w, px, seed=1):
    """One of the hall's marbles, h × w pixels at px a metre: → its colour (linear) and its roughness. All of them tile."""
    n = lambda m, s, o=4: nuv(h, w, max(2, m * px), seed * 7 + s, o)
    if nome == 'porfiro':   # (wine-dark paste, crowded with small pale crystals, here and there a cloud, a healed crack)
        c = lin(hexa(PORF)) * (1 + n(.45, 1) * .30 + n(.016, 2, 2) * .22)[..., None]; c = c.astype(np.float32); c[..., 0] *= 1 + n(.30, 3) * .14; e, a = _cristais(h, w, px, 9500, (.0020, .0066), seed, ('#c79a94', '#b98480', '#d8b9ae', '#a5636a', '#c48f86')); e2, a2 = _cristais(h, w, px, 9000, (.0016, .0040), seed + 1, ('#2c0f16', '#3a141c'), k=(.4, .8)); c += (e2 - c) * a2[..., None]; c += (e - c) * (a * (.80 + n(.20, 4) * .3))[..., None]; v = _risca(c, h, w, px, .7, seed, '#8d4a4c', .35, .006); return np.clip(c, 0, 1), np.clip(.15 + a * .04 + n(.3, 5) * .03, .08, 1)
    if nome == 'serpentina':  # (verde antico: dark broken serpentine in a paler green cement, a few white pieces)
        c, s, _ = brecha(h, w, px, .115, seed, (('#1d3f30', 5), ('#2c5a44', 5), ('#173227', 3), ('#3f7258', 2), ('#5f856c', .6)), '#4a755c', .11, .36, 1.6, .62, ('#3a6a52', .35, .10), .22, .5, raio=.6); c2, s2, _ = brecha(h, w, px, .030, seed + 5, (('#234a38', 5), ('#366650', 4), ('#17322a', 3), ('#8fa892', .6)), '#4c7760', .12, .5, 1.5, .62, raio=.6); k = np.clip(suave(.0, .45, n(.35, 6)) * .8 + s * .7, 0, 1) * .60; c += (c2 - c) * k[..., None]
        v = _risca(c, h, w, px, .42, seed, '#b9c7b4', .62, .007, 1, ((1., .8), (.5, 1.), (.22, .7)), 1.5, .85); c *= (.86 + n(.6, 8) * .22)[..., None]; c = c * .80 + c.mean(-1, keepdims=True) * .18; return np.clip(c, 0, 1), np.clip(.14 + v * .07 + s * .03 + n(.3, 7) * .03, .08, 1)
    if nome == 'amarelo':   # (giallo antico: warm yellow, breathing from cream to orange, pieces that hardly part, wine-red threads in the seams)
        c, s, _ = brecha(h, w, px, .27, seed, (('#dcae58', 5), ('#d29a42', 4), ('#dfb768', 3), ('#cb8f3e', 1.6)), '#8a4631', .015, .32, 1.7, .45, ('#bd7434', .55, .10), .06, .72, raio=.5); c *= (1 + n(.55, 1) * .20)[..., None]; k = suave(.05, .8, n(.30, 2, 7)) * .40; c += (lin(hexa('#e8cb92')) - c) * k[..., None]; k = suave(.1, .8, n(.4, 3, 7)) * .40; c += (lin(hexa('#b8742c')) - c) * k[..., None]
        v = _risca(c, h, w, px, .60, seed, '#7a3530', .62, .007, 1, torto=1.3); v2 = _risca(c, h, w, px, .22, seed + 3, '#f0ddb4', .45, .010, -1); return np.clip(c, 0, .80), np.clip(.17 + v * .06 + n(.4, 4) * .035, .08, 1)
    if nome == 'pavonazzetto':  # (white Phrygian marble broken and healed with violet: veins that pool, a rose stain about them)
        c, s, _ = brecha(h, w, px, .30, seed, (('#e6e0da', 6), ('#dcd4cf', 3), ('#e8e2d8', 3), ('#d6cccb', .8)), '#6d4b66', .024, .36, 2.2, .72, ('#a78a9a', .55, .060), .04, .62, raio=.7); c2, s2, _ = brecha(h, w, px, .085, seed + 4, (('#e2dbd5', 5), ('#d6cbc8', 3), ('#b9a5ae', 1)), '#6d4a63', .05, .42, 2., .72, ('#a78a9a', .5, .09), .05, .5, raio=.7); k = suave(.10, .55, n(.45, 2, 4)); c += (c2 - c) * (k * .9)[..., None]
        v = _risca(c, h, w, px, .50, seed, '#6a4860', .60, .008, 1, torto=1.4); return np.clip(c, 0, .80), np.clip(.16 + (s + v) * .06 + n(.4, 4) * .035, .08, 1)
    if nome == 'branco':    # (the quiet white of the fillets: grey breath, hardly a vein, so that a narrow line stays a line)
        c, r = marmore(h, w, px, '#e8e1d5', '#b9b2aa', '#dad1c4', seed, .6, .35, .012, asp=.17, nuv=.4); return np.clip(c, 0, .80), r
    raise ValueError(nome)


_LAGE = {}
def deita(F, m, nome, seed=1, dx=0., dy=0., gira=0, asp=None, k=1., canto=(0, 0)):
    """Lays one of the marbles where m is: cut from another place of the block for each (dx, dy, gira). The block is a whole part of the sheet's length, so that what closes stays closed."""
    s = F.ss; alvo = 1. if nome == 'porfiro' else 1.8; L = F.w / max(1, round(F.w / alvo)); n = int(round(L * F.px / s)); kk = (nome, n, seed)
    if kk not in _LAGE:
        f = os.path.join(DIR, 'laje-%s-%d-%d.npz' % kk)      # (kept beside the drafts: the same block serves every piece)
        if os.path.exists(f): z = np.load(f); _LAGE[kk] = (z['c'], z['r'])
        else: c, r = rocha(nome, n, n, n / L, seed); _LAGE[kk] = (c.astype(np.float32), r.astype(np.float32)); os.makedirs(DIR, exist_ok=True); np.savez(f, c=_LAGE[kk][0], r=_LAGE[kk][1])
    c, r = _LAGE[kk]; A, B = np.any(m > 0, 1).nonzero()[0], np.any(m > 0, 0).nonzero()[0]
    if not len(A): return F
    m = m[A[0]:A[-1] + 1, B[0]:B[-1] + 1]; J, I = np.arange(A[0], A[-1] + 1) + canto[0], np.arange(B[0], B[-1] + 1) + canto[1]; jj, ii = (J // s + int(dy * n)) % n, (I // s + int(dx * n)) % n; jj = n - 1 - jj if gira & 1 else jj; ii = n - 1 - ii if gira & 2 else ii; q = np.ix_(jj, ii) if not gira & 4 else np.ix_(ii, jj); c, r = c[q], r[q]
    if gira & 4: c, r = c.transpose(1, 0, 2), r.T
    g = (slice(J[0], J[-1] + 1), slice(I[0], I[-1] + 1)); w = m; F.c[g] += (c * k - F.c[g]) * w[..., None]; F.r[g] += ((r if asp is None else asp) - F.r[g]) * w; F.m[g] = np.where(w > .5, 0, F.m[g]); return F


def assenta_(F, J, desenha, nome, seed, larg=.0015, **k):
    """A piece of coloured stone let into the floor: cut, laid, and the hair of a joint round it kept in J (what it covers loses its own). It is drawn only within its own box, found on a sheet eight times smaller."""
    if isinstance(desenha, np.ndarray): m = desenha
    else: G = lambda: None; G.nx, G.ny, G.px, G.py, G.em_x, G.em_y = F.nx // 8, F.ny // 8, F.px / 8, F.py / 8, F.em_x, F.em_y; m = Folha.mascara(G, desenha)
    q = 1 if isinstance(desenha, np.ndarray) else 8; A, B = np.any(m > 0, 1).nonzero()[0], np.any(m > 0, 0).nonzero()[0]; e = int(larg * F.px * 3) + 2 + q
    if not len(A): return
    a0, a1, b0, b1 = max(0, A[0] * q - e), min(F.ny, (A[-1] + 1) * q + e), max(0, B[0] * q - e), min(F.nx, (B[-1] + 1) * q + e)
    if q == 1: m = m[a0:a1, b0:b1]
    else:
        sf = skia.Surface(int(b1 - b0), int(a1 - a0)); c = sf.getCanvas(); c.clear(skia.ColorBLACK)
        for dx in ((-1, 0, 1) if F.em_x else (0,)):
            for dy in ((-1, 0, 1) if F.em_y else (0,)): c.save(); c.translate(float(dx * F.nx - b0), float(dy * F.ny - a0 + F.ny)); c.scale(F.px, -F.py); desenha(c, tinta()); c.restore()
        m = sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255
    deita(F, m, nome, seed, canto=(int(a0), int(b0)), **k); b = nd.gaussian_filter(m, larg * F.px * .6); g = (slice(a0, a1), slice(b0, b1)); J[g] = np.maximum(J[g] * (1 - m), 4 * b * (1 - b))


def junta(F, J, seed=1): F.c *= (1 - J * .50)[..., None]; F.r = np.clip(F.r + J * .22, .06, 1); F.z -= J * .0009; F.z += nuv(F.ny, F.nx, .30 * F.px, seed + 60, 3, wy=F.em_y) * .0008; return F


# ------------------------------ the chisel ------------------------------
# Every leaf, feather and fruit is a chip of its own (lasca): laid over what is there, with its own section, its vein and the dark gap round it.
def talha(F):
    """A sheet made ready for the chisel: its bare stone remembered, and what will have been carved (F.U)."""
    F.nua = F.c.copy(); F.U = np.zeros_like(F.z); F.dado = np.random.default_rng(F.seed + 5); return F


def _janela(F, x0, y0, x1, y1):
    i0, i1, j0, j1 = int(np.floor(x0 * F.px)), int(np.ceil(x1 * F.px)) + 1, int(np.floor(F.ny - y1 * F.py)), int(np.ceil(F.ny - y0 * F.py)) + 1; J0, J1 = (j0, j1) if F.em_y else (max(j0, 0), min(j1, F.ny)); I = np.arange(i0, i1)
    if not F.em_x: I = I[(I >= 0) & (I < F.nx)]
    return None if J1 <= J0 or not len(I) else (np.arange(J0, J1), I)


def lasca(F, P, alto=.006, larg=.01, cor=None, base=0., jeito='folha', nervo=(), corte=.35, metal=0, tom=.07, fresta=.0025, sombra=.5, luz=0):
    """One piece in its place: P a closed line, or (x, y, r); base: the height it lies at (a number, or f(X, Y)); nervo: [(line, widths), …] grooved in it."""
    P = mo.poe([(P[2] * np.cos(a), P[2] * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 40, endpoint=False)], P[0], P[1]) if isinstance(P, tuple) else np.asarray(P, float); g = fresta * 2.5 + 2 / F.px; q = _janela(F, P[:, 0].min() - g, P[:, 1].min() - g, P[:, 0].max() + g, P[:, 1].max() + g)
    if q is None: return
    J, I = q; h, w = len(J), len(I); s = skia.Surface(w, h); cv = s.getCanvas(); T = lambda A: np.stack([np.asarray(A, float)[:, 0] * F.px - I[0], F.ny - np.asarray(A, float)[:, 1] * F.py - J[0]], 1); le = lambda: s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255
    cv.clear(skia.ColorBLACK); cv.drawPath(mo.via(T(P), True), tinta()); a = le(); b = a > .5
    if not b.any(): return
    t = np.clip(nd.distance_transform_edt(np.pad(b, 1))[1:-1, 1:-1] / F.px / larg, 0, 1); S = dict(redondo=lambda: np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)), chanfro=lambda: t, reto=lambda: b * 1., folha=lambda: .35 + .65 * np.sin(t * np.pi / 2), cordao=lambda: np.clip(t * 3, 0, 1) * (.55 + .45 * np.sin(t * np.pi / 2)), concha=lambda: 1 - .55 * np.sin(t * np.pi / 2))[jeito](); W = F.dado.uniform(1 - tom, 1 + tom) * np.ones((h, w), np.float32)
    if luz: xx, yy = np.linspace(-1, 1, w)[None], np.linspace(1, -1, h)[:, None]; W *= 1 + luz * np.clip(yy * .75 - xx * .55, -1, 1) + F.brocha[np.ix_(J % F.ny, I % F.nx)] * luz * .55
    if nervo:
        cv.clear(skia.ColorBLACK); [cv.drawPath(mo.via(T(mo_fita(L, wl)), True), tinta()) for L, wl in nervo]; v = nd.gaussian_filter(le(), max(.4, .0006 * F.px)); S = S - v * corte; W *= 1 - v * .30
    ix = np.ix_(J % F.ny, I % F.nx); B = base(I[None] / F.px, (F.ny - J)[:, None] / F.py) if callable(base) else base; F.z[ix] = np.where(b, B + S * alto, F.z[ix]); roda = np.clip(nd.gaussian_filter(a, fresta * F.px) * 2, 0, 1) * (1 - a) * sombra; col = lin(hexa(cor)) if cor else F.nua[ix]; c = F.c[ix] * (1 - roda)[..., None]; F.c[ix] = c + (np.clip(col * W[..., None], 0, 1) - c) * a[..., None]
    F.m[ix] = np.where(b, metal, F.m[ix]); F.r[ix] = np.where(b, OURO_ASP if metal else .46, F.r[ix]); F.U[ix] = np.maximum(F.U[ix], a)


def mo_fita(L, larg): return ge.folha(L, larg if np.ndim(larg) else [larg, larg])
def haste(F, P, larg, alto=None, cor=None, base=0., metal=0, **k): w = max(larg) if np.ndim(larg) else larg; lasca(F, mo_fita(P, larg), alto or w * .5, w * .5, cor, base, 'redondo', metal=metal, **k)
def dourado(F, P, alto=.005, larg=.006, base=0., jeito='redondo', **k): lasca(F, P, alto, larg, OURO, base, jeito, metal=1, tom=.02, **k)


def acanto(F, x, y, R, g=0., larg=.44, cai=0., lob=4, dedos=5, base=0., alto=.010, cor=None, vira=False, ponta=.8, orla=0, metal=0):
    """An acanthus leaf carved whole: a rib, on each side its lobes — each a hand of pointed fingers with its groove, the lower lapping the one above, a dark eye
    between —, the tip that turns out to the eye (ponta: how much higher). orla: 1 — its tip in gold."""
    n = 50; t = np.linspace(0, 1, n); a = np.pi / 2 - cai * t ** 1.6; d = R / (n - 1); S = np.stack([np.concatenate([[0], np.cumsum(np.cos(a[:-1]) * d)]), np.concatenate([[0], np.cumsum(np.sin(a[:-1]) * d)])], 1); em = lambda q: (np.interp(q, t, S[:, 0]), np.interp(q, t, S[:, 1]), np.interp(q, t, a))
    def pin(P): P = np.asarray(P, float); u = np.clip(P[:, 1], 0, 1); X, Y, A = em(u); f = np.where(P[:, 1] > 1, P[:, 1] - 1, np.minimum(P[:, 1], 0)) * R; return mo.poe(np.stack([X + np.sin(A) * P[:, 0] * R + np.cos(A) * f, Y - np.cos(A) * P[:, 0] * R + np.sin(A) * f], 1), x, y, g, 1, vira)
    def mao(o, eixo, L, abre, m, s, h, ou=0):
        for q in sorted(range(m), key=lambda q: -abs(q - (m - 1) / 2)):
            u = q / (m - 1) * 2 - 1; b = eixo + u * abre; l = L * (1 - .32 * abs(u) ** 1.5 - (.10 if u * s > 0 else 0)); k = np.linspace(0, 1, 14); cu = -.10 * u * l * np.sin(np.pi * k); P = np.stack([o[0] + np.sin(b) * l * k + np.cos(b) * cu, o[1] + np.cos(b) * l * k - np.sin(b) * cu], 1); w = L * R * 2 * abre / m * 1.10; lasca(F, mo_fita(pin(P), np.array([.42, .74, 1., .92, .58, .04]) * w), alto * .62, w * .5, OURO if ou or metal else cor, base + h * alto + (1 - abs(u)) * alto * .16, 'folha', [(pin(P[1:-2]), [w * .20, w * .24, w * .05])], .55, metal=ou or metal, tom=.03 if ou or metal else .05, fresta=max(.0012, R * .008), sombra=.45)
    mao((0, .66), 0, .36, .80, dedos + 2, 0, .75 + ponta, orla)
    for k in range(lob - 1, -1, -1):
        f = k / max(1, lob - 1); s0 = .05 + .56 * k / lob * 1.28; L = larg * (.78 + .30 * np.sin(np.pi * (.22 + .60 * f))) * (1 - .22 * f); e = 1.22 - .55 * f
        for s in (1, -1): mao((s * .030, s0), s * e, L, .66, dedos, s, .35 + ponta * f * f * .6)
    q = [(0, 0), (0, .3), (0, .72), (0, .95)]; lasca(F, mo_fita(pin(mo.curva(q, 8)), [.15 * R, .11 * R, .05 * R, .008 * R]), alto * .5, .05 * R, cor, base + alto * (.75 + ponta * .4), 'redondo', [(pin([(X, .02), (X * .7, .35), (X * .1, .74)]), [.012 * R, .010 * R, .003 * R]) for X in (-.036, .036)], .5, metal=metal, tom=.03, fresta=max(.001, R * .006))


def flor(F, x, y, R, tipo=0, g=0., base=0., alto=.012, cor=None, miolo=1):
    """A flower of the marble: wheels of petals, each lying on the one behind; its heart gilded. tipo picks its petals."""
    rodas = [((1., 8, .92, .30), (.74, 8, .85, .30), (.46, 6, .9, .25)), ((1., 5, 1.15, .42), (.62, 5, 1.05, .35)), ((1., 12, .80, .10), (.66, 12, .75, .10)), ((1., 6, .74, -.10), (.80, 6, .78, -.10), (.46, 6, .9, 0))][tipo % 4]
    for i, (r, n, w, funda) in enumerate(rodas):
        for j in [*range(0, n, 2), *range(1, n, 2)]:
            a = g + 2 * np.pi * (j + .5 * (i % 2)) / n; q = np.array([(.10, 0), (.40, .62), (.78, 1.), (.97, .55), (1 - funda * .5 if funda > 0 else 1.05 - funda, .0)]) * [r * R, np.pi / n * w * r * R]; q = mo.curva(q, 6); P = np.vstack([q, q[::-1] * [1, -1]]); L = np.array([(.16, 0), (.5, 0), (.84, 0)]) * r * R; lasca(F, mo.poe(P, x, y, a), alto * .5, R * .16, cor, base + alto * i * .42, 'folha', [(mo.poe(L, x, y, a), [R * .03, R * .05, R * .01])], .5, tom=.05, fresta=max(.001, R * .02))
    k = R * (.17 if tipo % 4 else .15)
    if miolo: dourado(F, (x, y, k), k * .6, k, base + alto * (len(rodas) * .42 + .15)); [dourado(F, (x + k * 1.35 * np.cos(a), y + k * 1.35 * np.sin(a), k * .30), k * .25, k * .3, base + alto * (len(rodas) * .42 + .1)) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)]


def torno(F, x, perf, alto=.45, base=0., cor=None, gomos=0, fundo=.0, metal=0, y0=0., asp=None):
    """A turned thing (a stem, a vase) in half relief: perf [(height, radius), …]; gomos: how many gadroons go round it."""
    p = np.array(perf, float); R = p[:, 1].max(); q = _janela(F, x - R - .01, y0 + p[0, 0], x + R + .01, y0 + p[-1, 0])
    J, I = q; X = (I[None] + .5) / F.px - x; Y = (F.ny - J - .5)[:, None] / F.py - y0; yy = np.arange(p[0, 0], p[-1, 0], .001); r = np.interp(Y, yy, nd.gaussian_filter1d(np.interp(yy, p[:, 0] + np.arange(len(p)) * 1e-7, p[:, 1]), 4.5, mode='nearest')); d = (r - np.abs(X)) * F.px; a = np.clip(d + .5, 0, 1); b = a > .5; t = np.clip(np.abs(X) / np.maximum(r, 1e-6), 0, 1); h = np.minimum(r, .16) * alto * np.sqrt(np.maximum(1 - t * t, 0)) + .003
    if gomos: v = np.abs(np.cos(np.arcsin(t) * gomos * .5 * np.sign(X))); h = h - fundo * (1 - v) ** 1.2 * np.sqrt(np.maximum(1 - t * t, .05))
    ix = np.ix_(J, I % F.nx); F.z[ix] = np.where(b, base + h, F.z[ix]); roda = np.clip(nd.gaussian_filter(a, .003 * F.px) * 2, 0, 1) * (1 - a) * .5; c = F.c[ix] * (1 - roda)[..., None]; col = lin(hexa(cor)) if cor else F.nua[ix]; F.c[ix] = c + (col - c) * a[..., None]; F.m[ix] = np.where(b, metal, F.m[ix]); F.r[ix] = np.where(b, asp or (OURO_ASP if metal else .44), F.r[ix]); F.U[ix] = np.maximum(F.U[ix], a)


def fundo_de(F, nome, g=None, seed=1, prof=.0): m = np.clip((F.faixa(*g) if g else 1.) * (1 - F.U), 0, 1); s = np.clip(nd.gaussian_filter(F.U, .006 * F.px, mode=('nearest', 'wrap')) * 1.6, 0, 1); deita(F, m, nome, seed, asp=.38); F.c *= (1 - m * s * .45)[..., None]; F.z -= m * prof; return F


def _pedra(P, nome, L, lado, asp=None, seed=3):
    """A marble as a tile: polished, a breath of unevenness in the plane, the softer cement a hair lower."""
    F = Folha(L, L, lado / L, 1, True, True, seed=seed, W=lado, H=lado); F.c, F.r = rocha(nome, lado, lado, F.px, seed); F.c = F.c.astype(np.float32); F.z = (nuv(lado, lado, .35 * F.px, seed + 50, 3) * .0008).astype(np.float32); F.r = np.clip(F.r + nuv(lado, lado, .5 * F.px, seed + 51, 3) * .05, .07, 1); P.tile(nome, nome, (L, L)); return F.assa()


# ------------------------------ the entablature: what runs high on the wall ------------------------------
def aguia(F, x, y, e, base=0., vira=False, ouro_=True):
    """An eagle to the front, its wings open, the head turned: e its height in metres from claw to crown; what the claws hold is at y."""
    s = -1 if vira else 1; T = lambda P: mo.poe(np.asarray(P, float) * [s, 1], x, y, 0, e); pena = lambda a, b, w, h, cor=None, al=.012, cu=.10: (lambda A, B: (lambda N: lasca(F, mo_fita(T(mo.bez(A, A + (B - A) * .35 + N * cu * .6, A + (B - A) * .7 + N * cu, B, 12)), np.array([.55, .95, 1., .86, .08]) * w * e), al * e * 2, w * e * .5, cor, base + h * e, 'folha', [(T(mo.bez(A, A + (B - A) * .35 + N * cu * .6, A + (B - A) * .7 + N * cu, B, 12)[1:-1]), [w * e * .16, w * e * .10])], .5, fresta=.0014))(np.array([-(B - A)[1], (B - A)[0]])))(np.array(a, float), np.array(b, float))
    for w in range(9): f = w / 8 * 2 - 1; pena((f * .06, .26), (f * .20, -.10 - .05 * (1 - abs(f))), .075, .02 + .02 * (1 - abs(f)), al=.010, cu=0)          # (the tail)
    for l in (1, -1):
        arco = mo.curva([(.10 * l, .66), (.26 * l, .86), (.46 * l, .92), (.62 * l, .80)], 8); at = lambda t: arco[int(np.clip(t, 0, 1) * (len(arco) - 1))]
        for i in range(12): t = i / 11; a = at(.25 + .75 * t); g = -np.pi / 2 + l * (.05 + .62 * t ** 1.5); L = .52 + .16 * np.sin(np.pi * t * .8) - .10 * t; pena(a, a + L * np.array([np.cos(g), np.sin(g)]), .082, .035 + .01 * (i % 2), cu=.06 * l)      # (the quills)
        for i in range(10): t = i / 9; a = at(.12 + .86 * t); g = -np.pi / 2 + l * (.02 + .62 * t ** 1.4); pena(a, a + .30 * np.array([np.cos(g), np.sin(g)]), .080, .075, cu=.05 * l)
        for i in range(9): t = i / 8; a = at(.06 + .92 * t); g = -np.pi / 2 + l * (.0 + .60 * t ** 1.4); pena(a, a + .15 * np.array([np.cos(g), np.sin(g)]), .072, .105, cu=.0)
        haste(F, T(arco), [.05 * e, .075 * e, .06 * e, .02 * e], .03 * e, None, base + .10 * e)
    lasca(F, T(mo.curva([(-.115, .62), (-.13, .44), (-.08, .22), (0, .17), (.08, .22), (.13, .44), (.115, .62), (.05, .70), (-.05, .70)], 6, True)), .075 * e, .11 * e, None, base + .09 * e, 'redondo')
    for j in range(6):
        for i in range(-2, 3): X = (i + .5 * (j % 2)) * .048; Y = .30 + j * .070; abs(X) < .108 and pena((X, Y + .05), (X * 1.02, Y - .035), .050, .135 + .02 * (1 - (X / .1) ** 2), al=.006, cu=0)
    for l in (1, -1):
        for i in range(3): pena((l * (.055 + .018 * i), .30 - .01 * i), (l * (.085 + .03 * i), .11), .055, .13, al=.010, cu=.03 * l)
        [haste(F, T(mo.bez((l * .10, .10), (l * (.10 + q), .085), (l * (.10 + q * 1.3), .05), (l * (.10 + q * 1.35), .0), 8)), [.030 * e, .026 * e, .010 * e], .018 * e, OURO if ouro_ else None, base + .11 * e, 1 if ouro_ else 0) for q in (-.055, 0, .055)]
    # (the neck in long feathers, the head to one side, its hooked beak)
    lasca(F, T(mo.curva([(-.07, .60), (-.055, .76), (-.02, .84), (.05, .84), (.085, .74), (.08, .60)], 6, True)), .06 * e, .06 * e, None, base + .13 * e, 'redondo')
    for j, n in ((0, 5), (1, 4), (2, 4)):
        for i in range(n): X = (i - (n - 1) / 2) * .036; pena((X * .8 + .01, .76 - j * .055), (X * 1.25 + .004, .65 - j * .055), .042, .175 + .004 * j, al=.006, cu=0)
    lasca(F, T(mo.curva([(-.045, .80), (-.040, .875), (.015, .915), (.075, .895), (.095, .845), (.060, .800), (.0, .775)], 6, True)), .05 * e, .05 * e, None, base + .185 * e, 'redondo')
    lasca(F, T(mo.curva([(.075, .890), (.125, .880), (.158, .840), (.150, .795), (.128, .822), (.085, .820), (.070, .850)], 5, True)), .035 * e, .025 * e, OURO if ouro_ else None, base + .19 * e, 'redondo', metal=1 if ouro_ else 0); lasca(F, (*T([(.052, .864)])[0], .011 * e), .006 * e, .008 * e, '#2a1a14', base + .232 * e, 'redondo'); haste(F, T([(.015, .888), (.055, .885), (.090, .868)]), .014 * e, .010 * e, None, base + .232 * e)


def bucranio(F, x, y, e, base=0.):
    """The skull of an ox, garlanded for the altar: horns, brow, the hollow eyes, the long nose; e its height; its crown at y."""
    T = lambda P, l=1: mo.poe(np.asarray(P, float) * [l, 1], x, y, 0, e)
    for l in (1, -1): haste(F, T(mo.curva([(.15, -.10), (.34, -.06), (.47, .06), (.44, .24), (.36, .33)], 8), l), [.115 * e, .11 * e, .085 * e, .05 * e, .008 * e], .055 * e, None, base + .03 * e); lasca(F, T(mo.curva([(.20, -.15), (.33, -.14), (.44, -.21), (.32, -.25), (.20, -.22)], 6, True), l), .03 * e, .03 * e, None, base + .02 * e, 'concha')
    lasca(F, T(mo.curva([(0, .02), (.12, .0), (.20, -.07), (.215, -.18), (.185, -.30), (.125, -.44), (.10, -.62), (.115, -.80), (.105, -.92), (.05, -.985), (0, -.99), (-.05, -.985), (-.105, -.92), (-.115, -.80), (-.10, -.62), (-.125, -.44), (-.185, -.30), (-.215, -.18), (-.20, -.07), (-.12, .0)], 6, True)), .11 * e, .13 * e, None, base + .02 * e, 'redondo')
    for l in (1, -1):
        for P, cor, h, w in (([(.070, -.20), (.13, -.160), (.190, -.20), (.185, -.280), (.12, -.31), (.075, -.268)], '#94806f', .062, .03), ([(.090, -.215), (.13, -.185), (.168, -.21), (.165, -.262), (.12, -.285), (.092, -.255)], '#41312b', .048, .03), ([(.022, -.69), (.060, -.67), (.078, -.76), (.060, -.87), (.022, -.89)], '#7a6557', .068, .02), ([(.030, -.73), (.052, -.72), (.062, -.77), (.050, -.84), (.030, -.86)], '#3c2d27', .055, .02)): lasca(F, T(mo.curva(P, 6, True), l), .014 * e, w * e, cor, base + h * e, 'concha', fresta=.001, sombra=.25)
        haste(F, T(mo.curva([(.06, -.19), (.12, -.145), (.19, -.18), (.205, -.24)], 6), l), [.02 * e, .035 * e, .02 * e], .022 * e, None, base + .10 * e); haste(F, T(mo.curva([(.155, -.33), (.105, -.45), (.085, -.62)], 6), l), [.02 * e, .016 * e, .004 * e], .012 * e, None, base + .095 * e)
    haste(F, T([(0, -.20), (0, -.40), (0, -.66)]), [.004 * e, .055 * e, .006 * e], .010 * e, None, base + .124 * e); flor(F, *T([(0, -.09)])[0], .062 * e, 1, .3, base + .13 * e, .03 * e, OURO)


FRUTAS = [[('#bd7a3c', .036), ('#a84e3a', .030), ('#d9a94c', .032), ('#7d3340', .017)], [('#6e2f45', .018), ('#8a4152', .018), ('#c08a3e', .030), ('#7a3a4c', .019)], [('#9f4334', .037), ('#d2a04a', .026), ('#b5653e', .030), ('#93a05c', .022)], [('#c89a4c', .024), ('#a8763c', .020), ('#d8b468', .028), ('#8a3a34', .020)]]
FOLHAS = [('#6f8450', '#8c9c62', '#55693f'), ('#61794c', '#7f925a', '#4c6240'), ('#7a8a55', '#98a56c', '#5c6c42'), ('#6a7f55', '#8a9b6a', '#536846')]


def festao(F, x0, x1, y, cai, w, qual=0, base=0., bulbo=.030):
    """A garland hung from two points: laurel and oak bound thick in the middle, its fruit — each garland its own —, laid leaf on leaf from the ends to the heart."""
    r = np.random.default_rng(40 + qual); t = np.linspace(0, 1, 200); P = np.stack([x0 + (x1 - x0) * t, y - cai * (1 - np.abs(2 * t - 1) ** 2.2)], 1); T = np.gradient(P, axis=0); A = np.arctan2(T[:, 1], T[:, 0]); g = w * (.34 + .66 * np.sin(np.pi * t) ** .75); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); s /= s[-1]
    haste(F, P, g * .82, bulbo * .7, FOLHAS[qual][2], base); pecas = []
    for k in range(int(330 * (x1 - x0))):
        f = r.random(); f = f if f < .5 else f; pecas.append((abs(f - .5) * -1 + r.uniform(-.03, .03), 'f', f, r.uniform(-1, 1)))
    for k in range(int(62 * (x1 - x0))): f = .5 + r.uniform(-.40, .40); pecas.append((-abs(f - .5) + r.uniform(.0, .06), 'b', f, r.uniform(-.72, .72)))
    for _, tipo, f, u in sorted(pecas, key=lambda p: p[0]):
        i = int(np.searchsorted(s, f).clip(0, 199)); n = np.array([-np.sin(A[i]), np.cos(A[i])]); o = P[i] + n * g[i] * .5 * u; h = base + bulbo * (g[i] / w) * np.sqrt(max(0, 1 - (u * .9) ** 2)); m = 1 if f < .5 else -1
        if tipo == 'f':
            a = A[i] + (0 if m > 0 else np.pi) + m * u * .95 + r.uniform(-.25, .25); L = .072 * r.uniform(.75, 1.15) * (.7 + .3 * g[i] / w); L *= w / .115; c = mo.poe(mo.bez((-L * .35, 0), (0, L * .06), (L * .3, L * .05 * r.choice((-1, 1))), (L * .65, 0), 12), *o, a); lasca(F, mo_fita(c, np.array([.10, .30, .36, .24, .02]) * L), .0055, L * .16, FOLHAS[qual][r.integers(3)], h, 'folha', [(c[1:-1], [L * .05, L * .02])], .45, tom=.14, fresta=.0014, sombra=.55)
        else:
            cor, R = FRUTAS[qual][r.integers(4)]; R *= .52 * w / .115 * r.uniform(.85, 1.12); lasca(F, (*o, R), R * .8, R, cor, h + .002, 'redondo', tom=.10, fresta=.002, sombra=.6); R > .010 and lasca(F, (*(o + n * R * .1), R * .16), R * .1, R * .1, '#3f2a1c', h + .002 + R * .8, 'redondo', fresta=.0008, sombra=.2)


def fitas(F, x, y, e, base=0., cor=PURP, ms=(-1, 1)):
    """The ribbon that ties a garland: a bow, two tails that fall in folds."""
    for l in ms:
        for q, (dx, L) in enumerate(((.16, .95), (.42, .70))): P = mo.curva([(x, y), (x + l * e * dx * .8, y - e * .22 * L), (x + l * e * dx * .35, y - e * .50 * L), (x + l * e * dx * 1.05, y - e * .78 * L), (x + l * e * dx * .75, y - e * L)], 8); haste(F, P, [.05 * e, .10 * e, .085 * e, .115 * e, .13 * e], .012 * e + .003, cor, base + .004 * q, nervo=[(P[3:-1] + [.018 * e, 0], [.012 * e, .02 * e])], corte=.4)
        P = mo.curva([(x, y), (x + l * e * .16, y + e * .10), (x + l * e * .30, y + e * .02), (x + l * e * .17, y - e * .06), (x, y)], 7, False); haste(F, P, .06 * e, .010, cor, base + .012)
    dourado(F, (x, y, .05 * e), .008, .05 * e, base + .018)


def friso(ppm):
    """Garlands hung from ox skulls and from the claws of eagles; four garlands, each of its own fruits, and over each a thing of the altar."""
    h = .46; F = talha(of.tira(h, 60, ppm)); f0 = -.022; fu = lambda X, Y: f0; y0, y1 = .030, .425; c = [i * 1.0 for i in range(4)]
    F.perfil([(0, .004), (.022, .004), (.028, f0), (.432, f0), (.436, .004), (.46, .004)]); F.nua = F.c.copy()
    for i in range(4): festao(F, i + .10, i + .90, .335, .165, .118, i, f0)
    for i in (0, 2): X = c[i]; fitas(F, X - .115, .335, .27, f0 + .012, ms=(1,)); fitas(F, X + .115, .335, .27, f0 + .012, ms=(-1,)); bucranio(F, X, .342, .262, f0)
    for i in (1, 3): aguia(F, c[i], .085, .345, f0 + .004, i == 3)
    # (over the swags: a dish, a jug, the thunderbolt, a crown of laurel)
    x, y = .5, .355; dourado(F, (x, y, .058), .012, .010, f0); flor(F, x, y, .050, 0, 0, f0 + .010, .008, OURO); [dourado(F, (x + .046 * np.cos(a), y + .046 * np.sin(a), .0045), .004, .004, f0 + .012) for a in np.linspace(0, 6.283, 22, endpoint=False)]
    torno(F, 2.5, [(.285, .024), (.292, .026), (.296, .014), (.306, .014), (.322, .036), (.345, .046), (.366, .040), (.380, .020), (.396, .015), (.408, .018), (.414, .026), (.418, .024)], .5, f0, None, 9, .003); haste(F, mo.curva([(2.515, .408), (2.555, .418), (2.568, .385), (2.540, .350)], 8), [.010, .012, .010, .008], .010, None, f0 + .010); dourado(F, mo_fita([(2.462, .376), (2.538, .376)], .006), .004, .003, f0 + .020)
    for l in (1, -1):
        for a in (-.42, 0, .42): P = mo.bez((1.5, .355), (1.5 + l * .035, .355 + a * .03), (1.5 + l * .075, .355 + a * .12), (1.5 + l * (.125 if a else .15), .355 + a * .085), 12); haste(F, P, [.020, .016, .012, .003], .008, OURO, f0 + .004, 1)
        for a in (.75, -.75): P = mo.poe(mo.bez((0, 0), (.02, .012), (.045, .010), (.07, 0), 10), 1.5 + l * .008, .355, a if l > 0 else np.pi - a); lasca(F, mo_fita(P, [.008, .026, .022, .002]), .006, .012, None, f0 + .003, nervo=[(P[1:-1], [.004, .002])])
    dourado(F, (1.5, .355, .017), .014, .016, f0 + .008)
    for a in np.linspace(.30, 2 * np.pi - .30, 26): s = 1 if a < np.pi else -1; o = (3.5 + .052 * np.sin(a), .355 - .052 * np.cos(a)); [lasca(F, mo_fita(mo.poe([(0, 0), (.012, .001), (.026, 0)], *o, a * 1. + (0 if s > 0 else np.pi) + q * .5 * s), [.003, .012, .001]), .005, .005, OURO, f0 + .004 + .002 * (q > 0), metal=1, tom=.02, fresta=.001) for q in (-1, 1)]
    fundo_de(F, 'porfiro', (.026, .434), 5); contas(F, .013, .0075, 100, .007); contas(F, .447, .0075, 100, .007); return F


def arquitrave(ppm):
    """Three broad polished bands, each stepping out over the last, a gilded bead between them, a small crown of leaves: the calm under the frieze."""
    F = of.tira(.24, 61, ppm); F.perfil([(0, -.012), (.052, -.010), (.052, -.006), (.062, -.006), (.062, -.004), (.122, -.002), (.122, .002), (.132, .002), (.132, .004), (.196, .006), (.196, .010), (.204, .010), (.204, .004), (.230, .014), (.230, .020), (.24, .020)]); contas(F, .057, .0046, 140, .005, True); contas(F, .127, .0046, 140, .005, True); g = (.204, .230); n = 100; f = M(F, mo.folhas_agua, F.w, *g, n); F.pinta(np.clip(F.faixa(*g) - f, 0, 1), PORF, .9); F.poe(f, .006, 'folha', .010, 'soma'); F.cava(M(F, mo.folhas_agua, F.w, *g, n, 'veio'), .003, 'redondo', .003); return F


def modilhao(ppm):
    """The cornice unrolled: dentils, eggs, the soffit with its brackets — an acanthus leaf under each — and a gilded rose in the sunk square between two, the corona, the gutter with palmettes."""
    h = .46; F = talha(of.tira(h, 62, ppm)); n = 16; u = F.w / n; s0, s1 = .125, .295
    F.perfil([(0, 0), (.006, 0), (.006, -.022), (.058, -.022), (.058, 0), (.066, 0), (.066, -.008), (.116, .0), (.116, .008), (s0, .008), (s0, -.004), (s1, -.004), (s1, .010), (.306, .010), (.306, .0), (.362, .0), (.362, .008), (.370, .008), (.370, -.002), (.440, -.012), (.448, .006), (.46, .006)]); F.nua = F.c.copy(); F.pinta(F.faixa(.006, .058), PORF, .9, .7)
    d = M(F, mo.denticulos, F.w, .010, .058, 80); F.c = F.c + (F.nua - F.c) * d[..., None]; F.poe(d, .024, 'chanfro', .003, 'soma'); ovo_dardo(F, .069, .114, 80, .011, PORF); X = (np.arange(F.nx) + .5) / F.px; Y = (F.ny - np.arange(F.ny) - .5) / F.py; ym = (s0 + s1) / 2
    for i in range(n):
        x = i * u + u / 2; d = np.maximum(np.abs(X - x)[None] - .046, np.abs(Y - ym)[:, None] - .058) * -1; q = np.abs(X - x) < .11; k = np.interp(d[:, q], [-.006, 0, .0001, .004, .0041, .014], [0, 0, .006, .006, -.022, -.026]); F.z[:, q] += k.astype(np.float32); m = (d > .0041).astype(np.float32); F.pinta(m, PORF, .95, .6); flor(F, x, ym, (.041, .038)[i % 2], (0, 1)[i % 2], i * .4, -.030, .015, OURO, 1)   # (the coffer and its rose)
        xb = i * u; lasca(F, mo.curva([(xb - .044, s0 + .004), (xb + .044, s0 + .004), (xb + .044, s1 - .03), (xb + .038, s1 - .006), (xb - .038, s1 - .006), (xb - .044, s1 - .03)], 1, True), .030, .006, None, -.004, 'redondo'); acanto(F, xb, s0 + .006, .150, 0, .25, lob=4, dedos=4, base=.026, alto=.010, ponta=1.1)
    f = M(F, mo.palmeta, 0, 0, 1) * 0; m2 = 48; v = F.w / m2; g = F.faixa(.371, .447) * (1 - F.U); F.pinta(g, PORF, .92, .66)
    for par, alto in ((0, .006), (1, .009), (2, .011)): q = F.mascara(lambda c, p: [mo.palmeta(c, p, (i + .5) * v, .380, .062, 7, 0, 2.4, 1., .19, par) if i % 2 else mo.lotus(c, p, (i + .5) * v, .376, .064, 0, par) for i in range(m2) if par < 2 or i % 2]); F.poe(q, alto, 'folha', .006, 'soma'); F.pinta(q, '#e6dfd2', 1, .45); par and ouro(F, q)
    # (the corona's flutes: short round-headed hollows)
    q = F.mascara(lambda c, p: [c.drawRoundRect(skia.Rect.MakeLTRB((i + .5) * F.w / 96 - .0125, .314, (i + .5) * F.w / 96 + .0125, .356), .0125, .0125, p) for i in range(-1, 97)]); F.cava(q, .007, 'redondo', .011); F.c *= (1 - q * .12)[..., None]; contas(F, .301, .0042, 160, .004); return F


def altas(P): G = lambda f: lambda ppm: acaba(f(ppm)); return of.empilha([('modilhao', .46, G(modilhao)), ('friso', .46, G(friso)), ('arquitrave', .24, G(arquitrave))], PX(512), L_FAIXA, 'altas', P, 6)


# ------------------------------ the mouldings at the height of the hand ------------------------------
def rodape(ppm):
    """A plinth of porphyry; over it a crown of upright acanthus leaves in marble, a gilded bead, a fillet."""
    F = talha(of.tira(.30, 63, ppm)); F.perfil([(0, 0), (.168, 0), (.168, -.006), (.174, -.006), (.174, .006), (.190, .006), (.190, -.012), (.262, .002), (.262, -.004), (.268, -.004), (.268, -.002), (.282, -.002), (.282, .006), (.30, .006)]); F.nua = F.c.copy(); deita(F, F.faixa(0, .169), 'porfiro', 5, asp=.17); n = 40; u = F.w / n; g = F.faixa(.190, .262); F.pinta(g, PORF, .88, .6)
    for i in range(n): lasca(F, mo_fita(np.stack([np.full(14, (i + .5) * u), np.linspace(.191, .254, 14)], 1), [.024, .034, .036, .026, .012, .001]), .007, .016, None, -.006, nervo=[([((i + .5) * u, .195), ((i + .5) * u, .245)], [.005, .002])])
    for i in range(n): acanto(F, i * u, .188, .074, 0, .46, lob=3, dedos=5, base=-.008, alto=.0065, ponta=1.2)
    contas(F, .275, .0062, 120, .006); return F


def moldura(ppm):
    """The cap of the dado: a bead, a crown of water leaves with gilded darts, a small braid of two bands."""
    F = talha(of.tira(.14, 64, ppm)); F.perfil([(0, 0), (.006, 0), (.006, -.004), (.020, -.004), (.020, -.014), (.060, .002), (.060, .008), (.068, .008), (.068, .002), (.108, .002), (.108, .010), (.124, .012), (.124, .006), (.14, .006)]); F.nua = F.c.copy(); contas(F, .013, .0062, 120, .006); g = (.020, .061); n = 64; f = M(F, mo.folhas_agua, F.w, *g, n); F.pinta(np.clip(F.faixa(*g) - f, 0, 1), PORF, .92); F.poe(f, .008, 'folha', .013, 'soma'); F.cava(M(F, mo.folhas_agua, F.w, *g, n, 'veio'), .004, 'redondo', .0035); d = M(F, mo.folhas_agua, F.w, *g, n, 'dardo') * (1 - f); F.poe(d, .006, 'chanfro', .004, 'soma'); ouro(F, d); trancado(F, .088, .0125, 50, (.069, .107), .0105, SERP); return F


def trancado(F, y, a, n, g, w, fundo, cores=(None, OURO), alto=.007):
    """The braid of two bands in relief: over, under, an eye of marble in each loop."""
    F.pinta(F.faixa(*g), fundo, .93, .6); u = F.w / n; k = 24
    x = lambda t: t * u / 2
    for cam in (0, 1):
        for i in range(2 * n + 1):
            for f in (0, 1):
                if (i + f) % 2 != cam: continue
                t = np.linspace(i - .5, i + .5, k) if cam else np.linspace(i - .62, i + .62, k); P = np.stack([x(t), y + a * np.sin(np.pi * t + np.pi * f)], 1); c = cores[f]; haste(F, P, w, alto * .7, c, .002 + alto * .45 * cam, 1 if c == OURO else 0, nervo=[(P + [0, w * .24], w * .06), (P - [0, w * .24], w * .06)], corte=.35, fresta=.0014)
    for i in range(2 * n): lasca(F, ((i + .5) * u / 2, y, a * .30), a * .28, a * .3, None, .002, 'redondo', fresta=.001)


def ovos(ppm):
    """Bead and reel, then the great egg and dart, the shells gilded."""
    F = of.tira(.12, 65, ppm); F.perfil([(0, 0), (.004, 0), (.004, -.004), (.026, -.004), (.026, -.014), (.030, -.014), (.104, -.004), (.104, .008), (.12, .008)]); contas(F, .015, .0088, 80, .009); o, cs, d = ovo_dardo(F, .030, .104, 56, .018, PORF); ouro(F, cs); return F


def _rama(F, y0, y1, n, base=0., cor=None, flores=(0, 1, 2, 3), grosso=.055, aves=()):
    """The great scroll: a stem that swings the length of the strip and at every swing throws a branch that winds up on a flower; a sheath of acanthus where each is born, leaves on its back, tendrils in the corners."""
    L = F.w; u = L / n; h = y1 - y0; ym = (y0 + y1) / 2; A = h * .31; f = lambda q: ym - A * np.cos(np.pi * q / u); R = min(u * .47, h * .39)
    fo = lambda P, w, b=.004, al=None: lasca(F, mo_fita(P, np.array([.18, .86, 1., .55, .03]) * w), al or w * .35, w * .5, cor, base + b, 'folha', [(P[1:-1], [w * .10, w * .04])], .5, fresta=max(.0014, h * .005))
    partes = []
    for i in range(-1, n + 1):
        d = 1 if i % 2 == 0 else -1; cx, cy = (i + 1) * u, ym - d * h * .055; xa = i * u + u * .28; E = mo.espiral(cx, cy, R, R * .50, np.pi - d * .10, -d * 1.18, 90); p0 = np.array([xa, f(xa)]); t0 = np.array([1, (f(xa + .001) - f(xa - .001)) / .002]); t0 /= np.hypot(*t0); e0 = E[1] - E[0]; e0 /= np.hypot(*e0); dd = np.hypot(*(E[0] - p0)); B = mo.bez(p0, p0 + t0 * dd * .45, E[0] - e0 * dd * .45, E[0], 20); partes.append((i, d, cx, cy, p0, t0, np.vstack([B[:-1], E])))
    for i, d, cx, cy, p0, t0, P in partes:                               # (tendrils thrown to the corners, behind all)
        for q, tam in ((.34, .30), (.60, .24)):
            j = int(q * (len(P) - 1)); T = P[j + 1] - P[j - 1]; T /= np.hypot(*T); N = np.array([-T[1], T[0]]) * d; r0 = h * tam * .30; C = P[j]; ce = C + N * r0 * 1.9 + T * r0 * 1.2; S = mo.espiral(ce[0], ce[1], r0, r0 * .22, np.arctan2(*(-N)[::-1]), d * 1.15, 40); K = mo.bez(C, C + T * r0 * .8, S[0] - (S[1] - S[0]) / np.hypot(*(S[1] - S[0])) * r0 * .8, S[0], 12); haste(F, np.vstack([K[:-1], S]), [h * grosso * .55, h * grosso * .45, h * grosso * .30], None, cor, base, fresta=.0014); lasca(F, (*S[-1], h * .022), h * .018, h * .022, cor, base + .002, 'redondo', fresta=.001)
    x = np.linspace(-u, L + u, 40 * (n + 2)); haste(F, np.stack([x, f(x)], 1), h * grosso * 1.15, None, cor, base + .001, nervo=[(np.stack([x, f(x) + h * grosso * .22], 1), h * .006)], corte=.3)
    for i, d, cx, cy, p0, t0, P in partes:
        haste(F, P, [h * grosso * 1.0, h * grosso * .9, h * grosso * .7, h * grosso * .5], None, cor, base + .002)
        for q, sd, tam in ((.16, -1, .26), (.24, 1, .30), (.34, 1, .32), (.45, 1, .31), (.56, 1, .28), (.67, 1, .23), (.50, -1, .15), (.72, -1, .12), (.86, 1, .13)):  # (the leaves on its back, each a flame turned with it)
            j = int(q * (len(P) - 1)); T = P[min(j + 1, len(P) - 1)] - P[j - 1]; g = np.arctan2(T[1], T[0]); l = h * tam; s = sd * d; Q = mo.poe(mo.bez((0, 0), (l * .35, l * .10 * s), (l * .75, l * .22 * s), (l * 1.0, l * .62 * s), 14), *P[j], g); fo(Q, l * .42, .004); sd > 0 and fo(mo.poe(mo.bez((0, 0), (l * .3, 0), (l * .6, -l * .02 * s), (l * .85, l * .16 * s), 12), *P[j], g), l * .28, .006)
        g = np.arctan2(t0[1], t0[0])
        for a, l, w in ((.95, .20, .085), (-.95, .20, .085), (.50, .27, .10), (-.50, .27, .10), (0, .30, .085)): l *= h; fo(mo.poe(mo.bez((0, 0), (l * .3, a * l * .06), (l * .7, a * l * .30), (l, a * l * .85), 14), *(p0 - t0 * h * .045), g), w * h, .007 + .003 * (a == 0))
        lasca(F, mo_fita([p0 - t0 * h * .075, p0 - t0 * h * .03], [h * .085, h * .095]), h * .035, h * .04, cor, base + .008, 'redondo')
        k = i % n; flor(F, cx, cy, R * .46, flores[k % len(flores)], k * .7, base + .003, h * .045, cor)
    return F


def acantos(ppm):
    """The great scroll of acanthus on porphyry, between two gilded beads: for an arch's face, a band under a ceiling, a bench."""
    F = talha(of.tira(.36, 66, ppm)); f0 = -.016; F.perfil([(0, .004), (.020, .004), (.024, f0), (.336, f0), (.340, .004), (.36, .004)]); F.nua = F.c.copy(); _rama(F, .032, .328, 12, f0); fundo_de(F, 'porfiro', (.022, .338), 5); contas(F, .012, .0066, 110, .006); contas(F, .348, .0066, 110, .006); return F


def batente(ppm):
    """The frame of an opening, from its inner edge out: a bead, a plain fascia, the running scroll on green stone, a fascia, eggs, the outer fillet."""
    F = talha(of.tira(.28, 67, ppm)); f0 = -.008; F.perfil([(0, -.006), (.004, -.006), (.004, -.002), (.018, -.002), (.018, -.006), (.050, -.005), (.050, 0), (.056, 0), (.060, f0), (.160, f0), (.164, 0), (.172, 0), (.172, .004), (.206, .006), (.206, .002), (.212, 0), (.248, .010), (.248, .016), (.28, .016)]); F.nua = F.c.copy(); _rama(F, .064, .156, 40, f0, grosso=.07); fundo_de(F, 'serpentina', (.058, .162), 6); contas(F, .011, .0058, 130, .006); ovo_dardo(F, .210, .248, 110, .010, PORF); return F


def degrau(ppm):
    """A step's face: porphyry set between a foot and a round nosing of marble, a thread of gilded bronze let into the stone."""
    F = of.tira(.15, 68, ppm); F.perfil([(0, 0), (.016, 0), (.016, -.006), (.020, -.008), (.108, -.008), (.112, -.006), (.112, 0)] + [(.131 + .019 * np.sin(a), .014 * np.cos(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 14)]); deita(F, F.faixa(.018, .110), 'porfiro', 5, dx=.3, asp=.16)
    for y in (.030, .098): q = F.faixa(y - .0016, y + .0016); ouro(F, q); F.z += q * .0010
    o = F.mascara(lambda c, p: [c.drawPath(mo.via([(x + .060, .064), (x, .082), (x - .060, .064), (x, .046)], True), p) for i in range(17) for x in (i * .25,)]); deita(F, o, 'serpentina', 6, asp=.16); q = np.clip(nd.binary_dilation(o > .5, iterations=max(1, int(.0022 * F.px))) & (o < .5), 0, 1).astype(np.float32); F.pinta(q, '#d9d0c0', 1, .3); return F


def borda_piso(ppm):
    """The border of the floor: a broad braid cut from three marbles, its eyes discs of porphyry, between bands of white and saw teeth."""
    h = .40; F = Folha(of.volta, h, ppm, 2, seed=69, W=of.colunas); deita(F, np.ones_like(F.z), 'branco', 4, asp=.15); J = np.zeros_like(F.z)
    poe = lambda m, nome, seed, **k: assenta_(F, J, m, nome, seed, **k)
    poe(F.faixa(.062, .338), 'serpentina', 6); n = 80; u = F.w / n
    for y0, y1 in ((.024, .054), (.376, .346)): poe(F.mascara(lambda c, p: [c.drawPath(mo.via([(i * u, y0), ((i + 1) * u, y0), ((i + .5) * u, y1)], True), p) for i in range(-1, n + 1)]), 'porfiro', 5)
    n = 10; a, w = .074, .058; u = F.w / n; X = (np.arange(F.nx) + .5) / F.px
    for i in range(2 * n): m = F.mascara(lambda c, p: mo.disco(c, p, (i + .5) * u / 2, .20, .036)); poe(m, 'porfiro', 5); q = F.mascara(lambda c, p: mo.disco(c, p, (i + .5) * u / 2, .20, .017)); poe(q, 'amarelo', 7)
    for cam in (0, 1):
        for i in range(2 * n + 1):
            for f in (0, 1):
                if (i + f) % 2 != cam: continue
                t = np.linspace(i - .5, i + .5, 30); P = np.stack([t * u / 2, .20 + a * np.sin(np.pi * t + np.pi * f)], 1)
                for ww, nome in ((w, 'branco'), (w - .014, 'amarelo' if f else 'porfiro'), (.014, 'branco')): poe(F.mascara(lambda c, p: c.drawPath(mo.fita(P, ww, (0, 0)), p)), nome, {'branco': 4, 'amarelo': 7, 'porfiro': 5}[nome], dx=.37 * f + .11 * i)
    return junta(F, J)


def louro(ppm):
    """A torus of bay leaves in gold, bound with ribbons of purple."""
    F = of.tira(.12, 70, ppm); y, t = .060, .044; F.perfil([(0, 0), (.012, 0), (.012, -.010)] + [(y + t * np.sin(a), -.014 + .034 * np.cos(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 24)] + [(.108, -.010), (.108, 0), (.12, 0)]); f, q = of.grinalda(F, y, 2 * t, 5, passo=.040, laco=.026); ouro(F, f); F.pinta(q, PURP, 1, .5); return F


def baixas(P):
    G = lambda f: lambda ppm: acaba(f(ppm)); return of.empilha([('acantos', .36, G(acantos)), ('rodape', .30, G(rodape)), ('batente', .28, G(batente)), ('borda-piso', .40, borda_piso), ('degrau', .15, G(degrau)), ('moldura', .14, G(moldura)), ('ovos', .12, G(ovos)), ('louro', .12, G(louro))], PX(1024), L_FAIXA, 'baixas', P)


# ------------------------------ the vault's coffer ------------------------------
def caixao_oito(P):
    """The octagonal coffer of the vault, 1.36 × 1.36 (it tiles: at its corners the quarters of a small lozenge coffer): ribs of white stucco with a gilded
    braid, two stepped frames — eggs, then leaves —, the wine-red ground, a gilded rose of acanthus. Real depths: rib 0, first frame −30 to −55 mm, second −60 to −95, ground −110, the rose's heart −35."""
    L = 1.36; n = PX(1024); F = talha(of.pedra(Folha(L, L, n / L, 2, True, True, seed=71, W=n, H=n), 7, .25)); c0 = L / 2; X = ((np.arange(F.nx) + .5) / F.px - c0)[None]; Y = (c0 - (np.arange(F.ny) + .5) / F.py)[:, None]; ap = .612; R2 = np.sqrt(2.)
    oit = lambda x, y: np.maximum(np.maximum(np.abs(x), np.abs(y)), (np.abs(x) + np.abs(y)) / R2); d = ap - oit(X, Y); lx, ly = c0 - np.abs(X), c0 - np.abs(Y); dl = .222 - (lx + ly) / R2
    F.z += np.where(d > 0, np.interp(d, [0, .012, .0121, .026, .030, .032, .078, .082, .092, .094, .1000, .150, .154, .166, .170], [.006, .004, -.002, -.004, -.030, -.032, -.055, -.055, -.055, -.060, -.062, -.095, -.095, -.095, -.110]), np.where(dl > 0, np.interp(dl, [0, .010, .0101, .022, .026, .028, .062, .066, .076, .080], [.006, .004, -.002, -.004, -.026, -.028, -.048, -.048, -.048, -.060]), 0)).astype(np.float32); F.nua = F.c.copy()
    q = lambda a, b, e=d: ((e >= a) & (e < b)).astype(np.float32); F.pinta(np.maximum(q(.170, 9), 0), PORF, .97, .62); F.pinta(q(.032, .078), PORF, .93, .65); F.pinta(q(.100, .150), SERP, .93, .65); F.pinta(np.broadcast_to(q(.080, 9, dl), F.z.shape), SERP, .97, .62); F.pinta(q(.028, .062, dl), PORF, .93, .65); lam = nuv(F.ny, F.nx, .2 * F.px, 9, 4); F.c *= (1 + lam * .16 * np.maximum(q(.170, 9), q(.08, 9, dl)))[..., None]
    def oitavado(desenha, a, b, m, *k, ap=ap, cx=(c0, c0), lados=8, giro=0.):
        """A straight run turned round the sides of the frame, mitred at its corners."""
        t = np.tan(np.pi / lados); la = 2 * (ap - a) * t
        def f(c, p):
            for i in range(lados): c.save(); c.translate(*cx); c.rotate(360 / lados * i + giro); c.translate(-la / 2, -(ap - a)); c.clipPath(mo.via([(0, 0), (la, 0), (la - (b - a) * t, b - a), ((b - a) * t, b - a)], True), skia.ClipOp.kIntersect, True); desenha(c, p, la, 0, b - a, m, *k); c.restore()
        return F.mascara(f)
    o, cs, dd = (oitavado(mo.ovos, .032, .078, 9, k) for k in ('ovo', 'casca', 'dardo')); F.poe(o, .014, 'redondo', .012, 'soma'); F.poe(cs, .010, 'cordao', .003, 'soma'); F.poe(dd, .008, 'chanfro', .003, 'soma'); F.pinta(np.maximum(o, dd), MARMORE, .96, .45); ouro(F, cs)
    f = oitavado(mo.folhas_agua, .100, .150, 7); F.poe(f, .010, 'folha', .015, 'soma'); F.pinta(f, MARMORE, .96, .45); F.cava(oitavado(mo.folhas_agua, .100, .150, 7, 'veio'), .005, 'redondo', .004); v = oitavado(mo.folhas_agua, .100, .150, 7, 'dardo') * (1 - f); F.poe(v, .008, 'chanfro', .005, 'soma'); ouro(F, v)
    f = oitavado(mo.folhas_agua, .028, .062, 6, ap=.222, cx=(0, 0), lados=4, giro=45); F.poe(f, .008, 'folha', .012, 'soma'); F.pinta(f, MARMORE, .96, .45); F.cava(oitavado(mo.folhas_agua, .028, .062, 6, 'veio', ap=.222, cx=(0, 0), lados=4, giro=45), .004, 'redondo', .003)
    for a, b, e, r_ in ((.0121, .028, d, .0), (.082, .092, d, 0), (.154, .166, d, 0), (.0101, .024, dl, 0), (.066, .076, dl, 0)): m = np.broadcast_to(q(a, b, e), F.z.shape); w = (b - a) / 2; F.z += (np.sqrt(np.maximum(1 - ((e - (a + b) / 2) / w) ** 2, 0)) * w * 1.1 * m).astype(np.float32); ouro(F, m)  # (gilded rods)
    for i in range(8):  # (a gilded leaf over each mitre)
        a = np.pi / 8 + i * np.pi / 4; e, k = np.array([np.cos(a), np.sin(a)]), 1 / np.cos(np.pi / 8)
        for a0, a1, wd, bs in ((.158, .094, .050, -.080), (.086, .026, .044, -.040)): q = np.stack([c0 + e * (ap - (a0 + (a1 - a0) * v)) * k for v in np.linspace(0, 1, 12)]); lasca(F, mo_fita(q, np.interp(np.linspace(0, 1, 12), [0, .35, .7, 1], [.5, 1., .7, .06]) * wd), .012, .016, OURO, bs, 'folha', [(q[1:-2], [.007, .003])], .5, metal=1, tom=.02, fresta=.002)
    # the rose: eight leaves of acanthus, eight petals between them, a second crown, the heart
    ouro_ = dict(cor=OURO, metal=1); f0 = -.110
    for i in range(8): acanto(F, c0, c0, .420, i * np.pi / 4, .40, lob=4, dedos=5, base=f0 + .008, alto=.022, ponta=1.2, **ouro_)
    for R, nn, giro, h, w in ((.235, 8, np.pi / 8, .040, .60), (.165, 8, 0, .056, .62), (.105, 8, np.pi / 8, .068, .62)):
        for i in [*range(0, nn, 2), *range(1, nn, 2)]:
            a = giro + 2 * np.pi * i / nn; t = np.linspace(0, 1, 16); W = np.interp(t, [0, .25, .6, .85, 1], [.25, .70, 1., .75, .12]) * R * w; Pq = np.stack([t * R, 0 * t], 1); Q = mo.poe(Pq, c0, c0, a); lasca(F, mo_fita(Q, W), .016, R * .22, base=lambda XX, YY, R=R, h=h: f0 + h * (.35 + .75 * np.clip(np.hypot(XX - c0, YY - c0) / R, 0, 1) ** 1.6), jeito='folha', nervo=[(Q[4:-2], [.006, .010, .003])] + [(mo.poe(np.stack([t[4:-3] * R, s * W[4:-3] * .26], 1), c0, c0, a), .004) for s in (1, -1)], corte=.35, fresta=.004, **ouro_)
    dourado(F, (c0, c0, .046), .030, .046, f0 + .062); [dourado(F, (c0 + r * np.cos(a), c0 + r * np.sin(a), .0085), .008, .0085, f0 + .062 + .030 * np.sqrt(1 - (r / .05) ** 2)) for r, k in ((.036, 13), (.020, 7), (0, 1)) for a in np.linspace(0, 2 * np.pi, k, endpoint=False)]
    for i in range(4): acanto(F, 0., 0., .128, i * np.pi / 2, .74, lob=3, dedos=5, base=-.055, alto=.010, ponta=1., **ouro_)
    flor(F, 0., 0., .066, 0, .2, -.044, .016, OURO)
    for i in range(16): a = np.pi / 8 * i; x, y = c0 + .425 * np.cos(a + np.pi / 8 * 0), c0 + .425 * np.sin(a); i % 2 and dourado(F, (x, y, .012), .010, .012, f0)
    F.mao(.0003, .03); F.gasta(k_po=.5, k_qu=.15); P.tile('caixao-oito', 'caixao-oito', (L, L)); return F.assa(raios=(.004, .012, .035, .10, .20))


# ------------------------------ the floors ------------------------------
def piso(P):
    """Opus sectile, 2.4 × 2.4: bands of white Phrygian marble; in the squares, by turns, a disc of porphyry in yellow, and a yellow lozenge with its green disc in porphyry. Polished."""
    L, n = 2.4, PX(1024); F = Folha(L, L, n / L, 2, True, True, seed=72, W=n, H=n); J = np.zeros_like(F.z); u = L / 2; deita(F, np.ones_like(F.z), 'pavonazzetto', 8, asp=None); q = lambda x, y, a, g=0.: lambda c, p: (c.save(), c.translate(x, y), c.rotate(g), c.drawRect(skia.Rect.MakeLTRB(-a, -a, a, a), p), c.restore()); D = lambda x, y, r: lambda c, p: mo.disco(c, p, x, y, r); poe = lambda *a, **k: assenta_(F, J, *a, **k); r = np.random.default_rng(3); al = lambda: dict(dx=r.random(), dy=r.random(), gira=int(r.integers(0, 8))); PV, AM, PO, SE, BR = ('pavonazzetto', 8), ('amarelo', 7), ('porfiro', 5), ('serpentina', 6), ('branco', 4)
    for i in range(2):  # (the bands, slab by slab; a small dark square where two cross)
        for j in range(2):
            x, y = i * u, j * u
            for a in (-1, 1): poe(lambda c, p: mo.ret(c, p, x + .09, y - .09, x + u - .09, y + .09), *PV, **al()) if a < 0 else poe(lambda c, p: mo.ret(c, p, x - .09, y + .09, x + .09, y + u - .09), *PV, **al())
            poe(q(x, y, .09), *(PO if (i + j) % 2 else SE), **al()); poe(q(x, y, .045, 45), *AM, **al())
    for i in range(2):
        for j in range(2):
            x, y = (i + .5) * u, (j + .5) * u; par = (i + j) % 2
            if par: poe(q(x, y, .51), *BR, **al()); poe(q(x, y, .488), *AM, **al()); poe(D(x, y, .425), *BR, **al()); poe(D(x, y, .400), *PO, **al())
            else: poe(q(x, y, .51), *BR, **al()); poe(q(x, y, .488), *PO, **al()); poe(q(x, y, .345, 45), *BR, **al()); poe(q(x, y, .323, 45), *AM, **al()); poe(D(x, y, .222), *BR, **al()); poe(D(x, y, .200), *SE, **al())
    junta(F, J); F.r = np.clip(F.r + nuv(F.ny, F.nx, .5 * F.px, 77, 4) * .06, .07, 1); P.tile('piso', 'piso', (L, L)); return F.assa()


def emblema(P):
    """The great wheel before the throne, 3.2 × 3.2: a disc of porphyry, about it a shield of eleven rings of curved scales in four stones that open outward as they turn, a braid, and in the corners four discs between sprays of white leaves."""
    L, n = 3.2, PX(2048); F = Folha(L, L, n / L, 2, False, False, seed=73, W=n, H=n); J = np.zeros_like(F.z); c0 = L / 2; deita(F, np.ones_like(F.z), 'branco', 4); poe = lambda m, nome, **k: assenta_(F, J, m, nome, dict(branco=4, pavonazzetto=4, amarelo=7, porfiro=5, serpentina=6)[nome], **k); D = lambda r, x=c0, y=c0: lambda c, p: mo.disco(c, p, x, y, r); Q = lambda a: lambda c, p: mo.ret(c, p, c0 - a, c0 - a, c0 + a, c0 + a); r = np.random.default_rng(8); al = lambda: dict(dx=r.random(), dy=r.random(), gira=int(r.integers(0, 8)))
    poe(Q(1.585), 'porfiro', dx=.4); poe(Q(1.505), 'branco', dx=.2); poe(Q(1.480), 'amarelo', dx=.1)
    for i in range(-14, 15, 2):  # (lozenges of white along the porphyry border)
        for k in range(4): a, b = [(i * .1, 1.545), (1.545, i * .1), (i * .1, -1.545), (-1.545, i * .1)][k]; poe(lambda c, p: c.drawPath(mo.via([(c0 + a - .026 - .024 * (k % 2 == 0), c0 + b), (c0 + a, c0 + b + .026 + .024 * (k % 2)), (c0 + a + .026 + .024 * (k % 2 == 0), c0 + b), (c0 + a, c0 + b - .026 - .024 * (k % 2))], True), p), 'branco' if (i + 14) // 2 % 2 else 'serpentina', **al())
    for sx in (-1, 1):   # (the corners)
        for sy in (-1, 1):
            for a, cor in ((.040, 'branco'), (.032, 'amarelo'), (.013, 'serpentina')): poe(lambda c, p: mo.ret(c, p, c0 + sx * 1.545 - a, c0 + sy * 1.545 - a, c0 + sx * 1.545 + a, c0 + sy * 1.545 + a), cor)
            x, y = c0 + sx * 1.225, c0 + sy * 1.225; poe(D(.205, x, y), 'branco', **al()); poe(D(.185, x, y), 'serpentina', **al()); poe(D(.105, x, y), 'branco', **al()); poe(D(.090, x, y), 'porfiro', **al())
            for k in range(2):
                e = np.array([sx, 0.]) if k else np.array([0., sy]); o = np.array([x, y]) - e * .215; n_ = np.array([sx, sy]) - np.abs(e) * [sx, sy]; est = mo.bez(o, o - e * .16 + n_ * .02, o - e * .33 + n_ * .09, o - e * .53 + n_ * .165, 40); poe(lambda c, p: c.drawPath(mo.fita(est, [.016, .012, .006]), p), 'serpentina')
                for t in np.linspace(.06, .97, 9):
                    i = int(t * 39); T = est[min(i + 1, 39)] - est[max(i - 1, 0)]; g = np.arctan2(T[1], T[0])
                    for s in (-1, 1): l = .130 * (1 - .60 * t); f = mo.poe(mo.bez((0, 0), (l * .3, s * l * .10), (l * .7, s * l * .30), (l, s * l * .30), 14), *est[i], g + s * .30); poe(lambda c, p: c.drawPath(mo.fita(f, np.array([.10, .30, .34, .20, .01]) * l, (0, 0)), p), 'branco' if s > 0 else 'porfiro', larg=.0011, **al())
    poe(D(1.415), 'branco', dx=.5); poe(D(1.390), 'serpentina', dx=.3)
    # (the braid in the ring)
    nb, rb, a, w = 40, 1.300, .044, .038; V = lambda t, f, o=0.: (lambda R, th: np.stack([c0 + R * np.cos(th), c0 + R * np.sin(th)], 1))(rb + a * np.sin(np.pi * t + np.pi * f) + o, t * np.pi / nb)
    for i in range(2 * nb): th = (i + .5) * np.pi / nb * 1.; poe(D(.018, c0 + rb * np.cos(th), c0 + rb * np.sin(th)), 'porfiro', larg=.001)
    for cam in (0, 1):
        for i in range(2 * nb):
            for f in (0, 1):
                if (i + f) % 2 == cam: t = np.linspace(i - .5, i + .5, 20); PP = V(t, f); poe(lambda c, p: c.drawPath(mo.fita(PP, w, (0, 0)), p), 'branco', larg=.0011, dx=.07 * i, dy=.03 * i); poe(lambda c, p: c.drawPath(mo.fita(PP, w - .014, (0, 0)), p), 'amarelo' if f else 'porfiro', larg=.0009, dx=.13 * i, dy=.05 * i)
    poe(D(1.212), 'branco', dx=.7); R0, R1, na, ns = .375, 1.188, 11, 36; poe(D(R1), 'branco', dx=.3, dy=.4); q = (R1 / R0) ** (1 / na)
    for k in range(na):  # (the shield: each scale a curved triangle, its colour stepping round as the rings climb: great spirals turn out of it)
        ra, rb_ = R0 * q ** k, R0 * q ** (k + 1); u = 2 * np.pi / ns
        for i in range(ns):
            th = (i + .5 * k) * u; t = np.linspace(0, 1, 9); esq = lambda s: np.stack([(ra + (rb_ - ra) * t) * np.cos(th + s * u * .5 * t ** 1.25), (ra + (rb_ - ra) * t) * np.sin(th + s * u * .5 * t ** 1.25)], 1); topo = np.stack([(rb_ - (rb_ - ra) * .16 * np.cos(np.linspace(-np.pi / 2, np.pi / 2, 9))) * np.cos(th + np.linspace(-.5, .5, 9) * u), (rb_ - (rb_ - ra) * .16 * np.cos(np.linspace(-np.pi / 2, np.pi / 2, 9))) * np.sin(th + np.linspace(-.5, .5, 9) * u)], 1); P_ = np.vstack([esq(-1), topo, esq(1)[::-1]]) + c0
            poe(lambda c, p: c.drawPath(mo.via(P_, True), p), ('porfiro', 'porfiro', 'amarelo', 'serpentina', 'serpentina', 'amarelo')[(i + k * 0 + (k + 1) // 2 * 1) % 6], larg=.0011, **al())
    poe(D(.372), 'branco', dx=.1); poe(D(.350), 'serpentina', dx=.6); poe(D(.292), 'branco'); poe(D(.272), 'porfiro', dx=.2)
    for i in range(16): th = i * np.pi / 8; poe(D(.020, c0 + .321 * np.cos(th), c0 + .321 * np.sin(th)), 'amarelo', larg=.001, **al())
    for par, cor in ((0, 'branco'), (1, 'amarelo')):  # (at its heart a star of eight)
        for i in range(8): th = i * np.pi / 4 + (np.pi / 8 if par == 0 else 0); R = .225 if par else .165; e, n_ = np.array([np.cos(th), np.sin(th)]), np.array([-np.sin(th), np.cos(th)]); [poe(lambda c, p: c.drawPath(mo.via([c0 + e * .02, c0 + e * R * .38 + s * n_ * .036, c0 + e * R], True), p), cor if s > 0 else ('serpentina' if par == 0 else 'branco'), larg=.0009, **al()) for s in (1, -1)]
    poe(D(.052), 'branco'); poe(D(.042), 'porfiro'); junta(F, J); F.r = np.clip(F.r + nuv(F.ny, F.nx, .5 * F.px, 78, 4) * .06, .07, 1); P.mural('emblema', 'emblema', (0, 0, 1, 1), (L, L)); return F.assa()


# ------------------------------ the pilaster ------------------------------
def ramo(F, p0, centro, R, l, h, base=0., cor=None, tipo=0, grosso=.05, voltas=1.12, a0=-1.95, forca=.5, k=.004):
    """A branch thrown from p0 that passes under its centre, rises on the outer side and winds in upon a flower; l: +1 to the right, −1 to the left; h: the size its leaves are drawn to."""
    d = -l; a = a0 if l > 0 else np.pi - a0; E = mo.espiral(centro[0], centro[1], R, R * .50, a, l * voltas, 90); p0 = np.asarray(p0, float); e0 = E[1] - E[0]; e0 /= np.hypot(*e0); dd = np.hypot(*(E[0] - p0)); t0 = np.array([l * .75, .66]); B = mo.bez(p0, p0 + t0 * dd * forca, E[0] - e0 * dd * .5, E[0], 20); P = np.vstack([B[:-1], E])
    fo = lambda Q, w, b=.004: lasca(F, mo_fita(Q, np.array([.18, .86, 1., .55, .03]) * w), w * .35, w * .5, cor, base + b, 'folha', [(Q[1:-1], [w * .10, w * .04])], .5, fresta=max(.0014, h * .005))
    for q, tam in ((.36, .30), (.62, .24)):   # (tendrils)
        j = int(q * (len(P) - 1)); T = P[j + 1] - P[j - 1]; T /= np.hypot(*T); N = np.array([-T[1], T[0]]) * d; r0 = h * tam * .30; C = P[j]; ce = C + N * r0 * 1.9 + T * r0 * 1.2; S = mo.espiral(ce[0], ce[1], r0, r0 * .22, np.arctan2(*(-N)[::-1]), d * 1.15, 40); K = mo.bez(C, C + T * r0 * .8, S[0] - (S[1] - S[0]) / np.hypot(*(S[1] - S[0])) * r0 * .8, S[0], 12); haste(F, np.vstack([K[:-1], S]), [h * grosso * .55, h * grosso * .45, h * grosso * .30], None, cor, base, fresta=.0014); lasca(F, (*S[-1], h * .022), h * .018, h * .022, OURO, base + .002, 'redondo', metal=1, fresta=.001)
    haste(F, P, [h * grosso * 1.1, h * grosso, h * grosso * .75, h * grosso * .5], None, cor, base + k * .5, nervo=[(P[4:-8], h * .004)], corte=.3)
    for q, sd, tam in ((.18, 1, .24), (.30, -1, .16), (.33, 1, .30), (.47, 1, .30), (.60, 1, .27), (.74, 1, .20), (.52, -1, .13), (.86, 1, .13)):
        j = int(q * (len(P) - 1)); T = P[min(j + 1, len(P) - 1)] - P[j - 1]; g = np.arctan2(T[1], T[0]); m = h * tam; s = sd * d; Q = mo.poe(mo.bez((0, 0), (m * .35, m * .10 * s), (m * .75, m * .22 * s), (m * 1.0, m * .62 * s), 14), *P[j], g); fo(Q, m * .34, .004); sd > 0 and fo(mo.poe(mo.bez((0, 0), (m * .3, 0), (m * .6, -m * .02 * s), (m * .85, m * .16 * s), 12), *P[j], g), m * .22, .006)
    flor(F, *centro, R * .50, tipo, .3, base + .003, h * .045, cor); return P


def ave(F, x, y, e, vira=False, base=0., cor=None, bico=0, tons=None, g=0.):
    """A small bird standing, seen from the side, e from beak to tail; its feet at (x, y). tons: (back, wing, tail, breast, beak) for a painted one; bico: how far it bends to peck."""
    A, As, Ca, Pe, Bi = tons or (cor,) * 4 + (OURO,); ou = 0 if tons else 1; T = lambda P: mo.poe(np.asarray(P, float), x, y, g, e, vira); al = e * .10
    pena = lambda a, b, w, h, c, cu=.0: (lambda q: lasca(F, mo_fita(q, np.array([.45, .95, 1., .72, .08]) * w * e), al * .20, w * e * .5, c, base + h * al, 'folha', [(q[1:-1], [w * e * .12, w * e * .06])], .45, fresta=max(.0009, e * .006)))(T(mo.bez(a, np.array(a) + (np.array(b) - a) * .35 + [0, cu], np.array(a) + (np.array(b) - a) * .7 + [0, cu], b, 10)))
    for q in (-.02, .06): haste(F, T([(q, .24), (q + .015, .12), (q + .005, .015)]), [.030 * e, .020 * e, .018 * e], None, Bi, base, ou); [haste(F, T([(q + .005, .015), (q + dx, -.004)]), [.018 * e, .008 * e], None, Bi, base + .001, ou) for dx in (.075, .045, -.045)]
    for i in range(5): pena((-.15, .33 + .012 * i), (-.55 + .025 * i, .165 + .030 * i), .060, .1 + .05 * i, Ca)
    lasca(F, T(mo.curva([(-.22, .31), (-.08, .205), (.10, .215), (.22, .32), (.255, .44), (.22, .53), (.10, .52), (-.06, .45), (-.20, .37)], 7, True)), al, e * .16, Pe, base, 'redondo', tom=.03)
    for k in range(9): a = (.06 + .035 * (k % 3), .25 + .075 * (k // 3) + .02 * (k % 2)); pena(a, (a[0] - .07, a[1] - .035), .045, .78 + .04 * (k // 3), Pe)
    hx, hy = .285 + .09 * bico, .565 - .24 * bico; lasca(F, T(mo.curva([(.08, .50), (.17, .555), (hx - .075, hy + .045), (hx, hy + .085), (hx + .075, hy + .03), (hx + .07, hy - .035), (hx - .005, hy - .085), (.235, .41), (.12, .40)], 7, True)), al * .95, e * .11, A, base + al * .12, 'redondo', tom=.03)
    b = -.55 * bico - .05; lasca(F, T(mo.poe([(.0, .030), (.075, .010), (.125, -.012), (.070, -.016), (.0, -.024)], hx + .055, hy, b)), al * .5, e * .02, Bi, base + al * .45, 'redondo', metal=ou, tom=.02, fresta=.001)
    q = T([(hx + .022, hy + .022)])[0]; lasca(F, (*q, e * .017), al * .1, e * .016, '#2a1c16', base + al * 1.05, 'redondo', fresta=e * .008)
    for i in range(6): pena((.02 - .035 * i, .355 - .004 * i), (-.36 + .035 * i, .235 + .010 * i), .055, .75 + .06 * i, As)      # (the folded wing, three rows)
    for i in range(6): pena((.09 - .035 * i, .43 - .012 * i), (-.13 - .015 * i, .305 + .008 * i), .055, 1.0 + .05 * i, As)
    for j in range(3):
        for i in range(4): a = (.15 - .055 * i - .02 * j, .475 - .038 * j - .010 * i); pena(a, (a[0] - .085, a[1] - .045), .055, 1.2 + .04 * (3 - j), As)


def pata(F, P, w, l, base):
    """A lion's leg and paw under a stand."""
    haste(F, P, w, w[0] * .55, None, base); x, y = P[-1]
    for q in (-.9, .9, 0): lasca(F, mo.poe(mo.curva([(-.016, .020), (.0, .030), (.016, .020), (.018, .0), (.0, -.008), (-.018, .0)], 6, True), x + l * .012 + q * .017, y - .004 - .003 * (q == 0), 0, 1.15), .016, .014, None, base + .010 + .004 * (q == 0), 'redondo', fresta=.0016); dourado(F, (x + l * .012 + q * .017, y - .010, .0045), .005, .004, base + .022)


def candelabro(P):
    """The tall panel of the pilaster, 0.8 × 4.0: on porphyry, between two carved borders, a marble candelabrum grown over by its own scrolls, with birds, a garland, a lyre, and a gilded flame."""
    W, H, n = .8, 4., PX(512); F = talha(of.pedra(Folha(W, H, n / W, 2, seed=81, W=n, H=PX(2048)), 3, .3)); X = (np.arange(F.nx) + .5)[None] / F.px; Y = (F.ny - np.arange(F.ny) - .5)[:, None] / F.py; d = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)); f0 = -.026; cx = W / 2; r = np.random.default_rng(5)
    F.z += np.interp(d, [0, .004, .006, .034, .036, .040, .043, .074, .078, .084, .086, .090], [-.006, 0, .002, .002, -.003, -.003, .004, -.010, -.010, -.010, f0, f0]).astype(np.float32); F.nua = F.c.copy()
    # (the borders: a gilded rod, a crown of little leaves turned to the field)
    m = ((d > .036) & (d < .041)).astype(np.float32); ouro(F, m)
    for l in (0, 1):
        for i in range(98): y = .058 + (i + .5) * (H - .116) / 98; x = .044 if l == 0 else W - .044; s = 1 if l == 0 else -1; lasca(F, mo_fita([(x, y), (x + s * .008, y), (x + s * .022, y), (x + s * .032, y)], [.022, .034, .028, .003]), .006, .012, None, -.006, nervo=[([(x, y), (x + s * .024, y)], [.004, .001])], corte=.6)
        for i in range(17): x = .058 + (i + .5) * (W - .116) / 17; y = .044 if l == 0 else H - .044; s = 1 if l == 0 else -1; lasca(F, mo_fita([(x, y), (x, y + s * .008), (x, y + s * .022), (x, y + s * .032)], [.022, .034, .028, .003]), .006, .012, None, -.006, nervo=[([(x, y), (x, y + s * .024)], [.004, .001])], corte=.6)
    T = lambda *a, **k: torno(F, cx, *a, **k); fr = lambda x, y, R, c=None, b=0.: (lasca(F, (x, y, R), R * .7, R, c, f0 + b, 'redondo', tom=.08, fresta=.0016, sombra=.6))
    # the stem, whole, behind everything: reeds, rings, beads
    T([(.60, .020), (3.42, .013)], .9, f0, gomos=5, fundo=.004)
    # the foot: three lion's legs, a plate with a flower between them
    [lasca(F, mo.curva([(cx - w, a), (cx + w, a), (cx + w, b), (cx - w, b)], 1, True), h, .005, None, f0, 'redondo', fresta=.0015) for w, a, b, h in ((.250, .088, .108, .016), (.226, .107, .136, .024))]
    for l in (-1, 1): pata(F, mo.curva([(cx + l * .035, .395), (cx + l * .105, .365), (cx + l * .120, .280), (cx + l * .085, .210), (cx + l * .155, .150)], 8), [.050, .062, .050, .032, .040], l, f0)
    lasca(F, mo.curva([(cx - .06, .36), (cx, .385), (cx + .06, .36), (cx + .055, .26), (cx, .215), (cx - .055, .26)], 7, True), .012, .012, None, f0 + .002, 'redondo'); flor(F, cx, .305, .040, 1, .3, f0 + .014, .008, OURO); pata(F, mo.curva([(cx, .225), (cx, .185), (cx, .150)], 8), [.030, .034, .042], 0, f0 + .006)
    for l in (-1, 1): acanto(F, cx + l * .115, .330, .120, -l * 1.05, .42, cai=-l * .9 * l * l, lob=3, base=f0 + .010, alto=.010, vira=l < 0, ponta=1.)
    T([(.385, .030), (.398, .046), (.412, .030), (.425, .024), (.448, .058), (.462, .060), (.470, .040)], .6, f0 + .010); dourado(F, mo_fita([(cx - .060, .455), (cx + .060, .455)], .009), .010, .005, f0 + .034)
    # the first cup: leaves; and the gadrooned vase in it
    T([(.470, .035), (.520, .060), (.580, .118), (.660, .138), (.715, .120), (.735, .072), (.760, .050), (.800, .047), (.822, .062), (.836, .098), (.848, .102), (.856, .088)], .62, f0 + .004, gomos=11, fundo=.010)
    for l, R, b in ((-1, .165, .020), (1, .165, .020), (0, .180, .034)): acanto(F, cx + l * .022, .465, R, -l * .62, .44, cai=l * .0, lob=4, base=f0 + b, alto=.012, ponta=1.)
    dourado(F, mo_fita([(cx - .118, .716), (cx + .118, .716)], .012), .010, .006, f0 + .052); dourado(F, mo_fita([(cx - .100, .845), (cx + .100, .845)], .012), .010, .006, f0 + .042)
    for l in (-1, 1): haste(F, mo.curva([(cx + l * .058, .800), (cx + l * .125, .845), (cx + l * .175, .800), (cx + l * .150, .725), (cx + l * .110, .690)], 8), [.018, .022, .020, .014], .012, None, f0 + .010); fr(cx + l * .110, .690, .012, OURO, .016)
    # the first scrolls spring out of the vase, two birds upon them at the berries
    for l in (-1, 1):
        ramo(F, (cx + l * .012, .860), (cx + l * .142, 1.090), .098, l, .32, f0, tipo=1, grosso=.055)
        haste(F, mo.bez((cx + l * .010, 1.02), (cx + l * .03, 1.16), (cx + l * .09, 1.33), (cx + l * .105, 1.455), 20), [.012, .010, .006], None, None, f0)
        for i, (dx, dy) in enumerate(((.105, 1.455), (.085, 1.425), (.122, 1.425), (.100, 1.400), (.080, 1.392), (.118, 1.392))): fr(cx + l * dx, dy, .013, '#7c3038' if i % 2 else '#93434a', .004)
        for q, a in ((1.20, 1.1), (1.27, -.7), (1.33, 1.0)): k = (q - 1.02) / .43; o = (cx + l * (.012 + .10 * k ** 1.2), q); L = mo.poe(mo.bez((0, 0), (.02, .006), (.045, .008), (.07, -.004), 10), *o, np.pi / 2 - l * a, 1, l > 0); lasca(F, mo_fita(L, [.004, .020, .024, .012, .001]), .006, .010, None, f0 + .003, nervo=[(L[1:-1], [.004, .001])])
        ave(F, cx + l * .195, 1.222, .235, l > 0, f0 + .006, bico=.0 if l < 0 else .55, g=l * .10)
    # rings, the second cup: a shallow dish heaped with fruit, its leaves falling over the rim
    for y in (1.52, 2.62, 3.22): T([(y - .022, .018), (y - .014, .034), (y, .040), (y + .014, .034), (y + .022, .018)], .8, f0 + .004, cor=OURO, metal=1)
    for l in (-1, 1): acanto(F, cx + l * .010, 1.560, .150, -l * .85, .42, lob=3, base=f0 + .004, alto=.010, ponta=1.)
    for x, y, R, c in sorted([(cx + a, 1.800 + b, R, c) for a, b, R, c in ((-.12, .0, .032, '#a8503f'), (-.065, .022, .036, '#c89a4c'), (0, .036, .040, '#a34a40'), (.065, .020, .034, '#8f9c5c'), (.122, .0, .031, '#c89a4c'), (-.03, .068, .030, '#8a4152'), (.035, .074, .028, '#c08a3e'), (-.09, .050, .024, '#7a3a4c'), (.09, .050, .024, '#7a3a4c'), (0, .102, .022, '#a8503f'))], key=lambda q: -q[1]): fr(x, y, R, c, .012); R > .029 and lasca(F, (x + R * .15, y + R * .25, R * .13), R * .08, R * .1, '#4a3122', f0 + .012 + R * .62, 'redondo', fresta=.001, sombra=.2)
    for x, y, g in ((-.150, .018, 2.6), (.150, .018, .5), (-.105, .075, 2.2), (.110, .072, .9), (-.045, .118, 1.9), (.050, .118, 1.2), (.032, .035, .4), (-.035, .032, 2.7)): L = mo.poe(mo.bez((0, 0), (.02, .008), (.045, .010), (.068, .0), 12), cx + x, 1.795 + y, g); lasca(F, mo_fita(L, [.006, .024, .028, .014, .001]), .008, .012, FOLHAS[0][int(abs(x) * 1000) % 3], f0 + .024, nervo=[(L[1:-1], [.004, .001])], fresta=.0014)
    T([(1.640, .030), (1.672, .050), (1.720, .118), (1.760, .172), (1.780, .182), (1.794, .178)], .45, f0 + .008, gomos=17, fundo=.008); dourado(F, mo_fita([(cx - .180, 1.784), (cx + .180, 1.784)], .014), .010, .007, f0 + .036); acanto(F, cx, 1.600, .150, 0, .46, lob=4, base=f0 + .040, alto=.011, ponta=1.1)
    for l in (-1, 1): haste(F, mo.bez((cx + l * .165, 1.780), (cx + l * .235, 1.80), (cx + l * .235, 1.70), (cx + l * .185, 1.690), 14), [.014, .012, .008], None, OURO, f0 + .010, 1)
    # the garland, tied to the frame with ribbons, a lyre over it
    festao(F, .135, .665, 2.360, .175, .085, 1, f0, .024)
    for x in (.135, .665): fitas(F, x, 2.360, .26, f0 + .010, ms=(1 if x < .4 else -1,)); dourado(F, (x, 2.360, .020), .012, .018, f0 + .022)
    y = 2.355; g = np.pi / 2
    for l in (-1, 1): haste(F, mo.curva([(cx + l * .030, y), (cx + l * .085, y + .035), (cx + l * .080, y + .110), (cx + l * .050, y + .160), (cx + l * .080, y + .215)], 8), [.024, .030, .022, .016, .020], .016, None, f0 + .012); lasca(F, (cx + l * .083, y + .220, .013), .010, .012, OURO, f0 + .016, 'redondo', metal=1)
    [haste(F, [(cx + q * .012, y + .02), (cx + q * .012, y + .185)], .0035, .003, OURO, f0 + .022, 1) for q in (-1.5, -.5, .5, 1.5)]; haste(F, [(cx - .085, y + .185), (cx + .085, y + .185)], .015, .010, None, f0 + .022); lasca(F, mo.curva([(cx - .062, y + .03), (cx, y + .045), (cx + .062, y + .03), (cx + .040, y - .030), (cx, y - .042), (cx - .040, y - .030)], 7, True), .018, .022, None, f0 + .014, 'redondo'); flor(F, cx, y + .004, .020, 1, 0, f0 + .032, .004, OURO, 0)
    # the second scrolls, with other flowers, a third, small pair that opens like a lily
    for l in (-1, 1): ramo(F, (cx + l * .012, 2.650), (cx + l * .142, 2.880), .098, l, .31, f0, tipo=2, grosso=.055); acanto(F, cx + l * .008, 2.640, .105, -l * .95, .44, lob=3, base=f0 + .010, alto=.009, ponta=1.)
    acanto(F, cx, 2.640, .130, 0, .44, lob=3, base=f0 + .020, alto=.010, ponta=1.); contas_ = [dourado(F, (cx, yy, .010 + .004 * (i % 3 == 0)), .010, .010, f0 + .016) for i, yy in enumerate(np.arange(2.82, 3.18, .030))]
    for l in (-1, 1): P_ = mo.bez((cx + l * .010, 3.075), (cx + l * .06, 3.16), (cx + l * .14, 3.15), (cx + l * .185, 3.245), 24); haste(F, P_, [.014, .011, .007], None, None, f0); [lasca(F, mo_fita(mo.poe(mo.bez((0, 0), (.02, .004), (.05, .002), (.072, -.016 * q), 10), *P_[-1], np.pi / 2 - l * .35 + q * .55), [.004, .022, .020, .002]), .008, .010, None, f0 + .004 + .003 * (q == 0)) for q in (-1, 1, 0)]; dourado(F, (P_[-1][0], P_[-1][1] + .012, .009), .008, .008, f0 + .012)
    # the dish on top and its flame
    for l in (-1, 0, 1): acanto(F, cx + l * .012, 3.260, .125, -l * .75, .44, lob=3, base=f0 + .008 + .010 * (l == 0), alto=.010, ponta=1.)
    T([(3.355, .026), (3.375, .050), (3.415, .108), (3.445, .152), (3.462, .160), (3.474, .156)], .5, f0 + .012, gomos=15, fundo=.007); dourado(F, mo_fita([(cx - .160, 3.464), (cx + .160, 3.464)], .014), .010, .007, f0 + .042)
    for a, hh, w, b in ((-.085, .115, .038, 0), (.085, .125, .038, 0), (-.050, .205, .050, .004), (.054, .185, .050, .004), (.0, .300, .066, .010)): s = np.sign(a) or 1; L = mo.bez((cx + a, 3.474), (cx + a + s * .035, 3.474 + hh * .35), (cx + a - s * .035, 3.474 + hh * .65), (cx + a + s * .008, 3.474 + hh), 20); lasca(F, mo_fita(L, np.array([.55, 1., .86, .5, .02]) * w), .012, w * .5, OURO, f0 + .004 + b, 'folha', [(L[2:-5], [w * .16, w * .10, w * .03])], .5, metal=1, tom=.03)
    fundo_de(F, 'porfiro', None, 5) if 0 else None; m = (d > .0845).astype(np.float32) * (1 - F.U); deita(F, m, 'porfiro', 5, dx=.2, asp=.36); s_ = np.clip(nd.gaussian_filter(F.U, .006 * F.px) * 1.6, 0, 1); F.c *= (1 - m * s_ * .45)[..., None]
    P.mural('candelabro', 'candelabro', (0, 0, 1, 1), (W, H)); return acaba(F).assa()



# ------------------------------ the painted garden ------------------------------
def mistura(a, b, k): A, B = hexa(a), hexa(b); return '#%02x%02x%02x' % tuple(int(np.clip(x + (y - x) * k, 0, 1) * 255 + .5) for x, y in zip(A, B))


def pincelada(F, P, cor, nervo=(), vario=.10, luz=.26): lasca(F, P, .0005, .006, cor, 0., 'folha', nervo, .25, tom=vario, fresta=.0035, sombra=.20, luz=luz)


def copa(F, x, y, a, b, r, n, L, larg, cores, longe=.0, sobe=.5, fora=1.):
    """A mass of foliage: n leaves from the dark heart out to the lit rim, each turned outward; cores dark → light; longe: how much the air takes of it."""
    q = []
    for _ in range(n): t = r.uniform(0, 2 * np.pi); d = r.random() ** .55; q.append((d, t))
    for d, t in sorted(q, key=lambda v: v[0] * .75 + r.random() * .25 - .22 * np.sin(v[1]) * 0):
        px, py = x + a * d * np.cos(t), y + b * d * np.sin(t); luz = np.clip(.30 + .38 * d * np.sin(t) - .18 * d * np.cos(t) + r.uniform(-.24, .30), 0, .999); c = mistura(cores[int(luz * len(cores))], '#9dbab0', longe); g = np.arctan2(np.sin(t) * fora + sobe, np.cos(t) * fora) + r.uniform(-.75, .75); l = L * r.uniform(.7, 1.2)
        e = mo.poe(mo.bez((0, 0), (l * .3, l * .06), (l * .65, l * .08), (l, -l * r.uniform(.0, .16)), 9), px, py, g, 1, r.random() < .5); pincelada(F, mo_fita(e, np.array([.10, .75, 1., .6, .05]) * l * larg), c, [(e[1:-1], [l * larg * .12, l * larg * .05])] if l * F.px > 14 else ())


def fruta(F, x, y, R, cor, tipo=0):
    """A fruit painted round: its shade, its body, the light on it; 0 quince, 1 pomegranate."""
    pincelada(F, (x, y, R), mistura(cor, '#3a2418', .45), vario=.02); pincelada(F, (x - R * .10, y + R * .12, R * .82), cor, vario=.05); pincelada(F, (x - R * .24, y + R * .30, R * .42), mistura(cor, '#f6e2b0', .45), vario=.03)
    if tipo == 1: [pincelada(F, mo_fita([(x, y - R * .85), (x + q * R * .30, y - R * 1.40)], [R * .34, R * .08]), mistura(cor, '#5a1f1c', .3)) for q in (-1, 0, 1)]


def florida(F, x, y, R, cor, miolo, n=6, g=0.):
    for i in range(n): a = g + 2 * np.pi * i / n; e = np.array([(0, 0), (R * .5, 0), (R, 0)]); pincelada(F, mo_fita(mo.poe(e, x, y, a), [R * .25, R * .85, R * .30]), mistura(cor, '#fff4dc' if np.sin(a) > 0 else '#4a2a2a', .16), vario=.08)
    pincelada(F, (x, y, R * .26), miolo)


def jardim(P):
    """A garden painted on the wall, 6 × 3 m, closing on itself: beyond a cane fence and a marble parapet, quinces, pomegranates, laurels and cypresses in flower and in fruit together, birds among them, the air blue-green behind."""
    W, H, n = 6., 3., PX(2048); F = talha(Folha(W, H, n / W, 2, True, False, '#a9c4ba', .72, 91, W=n, H=PX(1024))); F.brocha = np.clip(rumo(F.ny, F.nx, .045 * F.px, max(1.6, .0045 * F.px), 1.1, 30, 2) + rumo(F.ny, F.nx, .05 * F.px, max(1.6, .006 * F.px), -.5, 31, 2) * .7, -1.6, 1.6).astype(np.float32); r = np.random.default_rng(12); Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]
    k = np.clip((Y - .9) / 2.1, 0, 1); F.c = (lin(hexa('#c3d3c2')) * (1 - k)[..., None] + lin(hexa('#6fa3a4')) * k[..., None]) * np.ones((1, F.nx, 1), np.float32); nu = nuv(F.ny, F.nx, .9 * F.px, 3, 5); F.c *= (1 + nu * .10 + nuv(F.ny, F.nx, .03 * F.px, 4, 3) * .05)[..., None]; F.c = F.c.astype(np.float32); V = ['#26392a', '#35503a', '#4a6a48', '#648455', '#84a066', '#a3b87c']
    for i in range(26): x = i * W / 26 + r.uniform(-.1, .1); copa(F, x, 1.02 + .20 * np.sin(i * 1.9) + r.uniform(0, .14), .26, .46 + r.uniform(0, .22), r, 70, .10, .34, V[1:], .62)                                   # (far trees lost in the air)
    def tronco(x, y1, w, dx=.0, longe=.15): c = mistura('#5b4634', '#9dbab0', longe); L = mo.curva([(x, .55), (x + dx * .5 + .02, .55 + (y1 - .55) * .45), (x + dx, y1)], 14); pincelada(F, mo_fita(L, [w * 1.25, w, w * .55]), c); pincelada(F, mo_fita(L + [-w * .22, 0], [w * .22, w * .18, w * .08]), mistura(c, '#d9c39a', .35)); return L[-1]
    for x, h, w in ((.05, 2.74, .19), (3.72, 2.62, .17), (2.18, 2.30, .13)): copa(F, x, 1.62, w, h - 1.62, r, int(1500 * w * 3.2), .085, .24, V[:4], .18, 1.6, .5)            # (cypresses)
    so = np.clip((1.22 + .10 * np.sin(np.arange(F.nx) / F.nx * 2 * np.pi * 9)[None] + nuv(F.ny, F.nx, .3 * F.px, 35, 4) * .10 - Y) / .30, 0, 1) * .82; F.c += (lin(hexa('#2f4a36')) * (1 + F.brocha * .16)[..., None] - F.c) * so[..., None]   # (the dark of the thicket's heart)
    for q in range(17): x = q * W / 17 + r.uniform(-.08, .08); copa(F, x, .92 + r.uniform(-.04, .12), .27, .36, r, 95, .125, .30, V[:5], .22)                                                              # (the thicket)
    arv = [(.92, 1.78, .54, .46, 'marmelo'), (2.92, 1.82, .58, .48, 'roma'), (4.62, 1.80, .52, .46, 'marmelo'), (5.46, 1.62, .36, .56, 'louro'), (1.88, 1.40, .30, .44, 'loendro'), (3.86, 1.34, .30, .42, 'loendro')]
    for x, y, a, b, tipo in arv:
        for q in ((0,) if tipo == 'louro' else (-.12, .10)): tronco(x + q * .25, y + b * .1, .045 if tipo != 'loendro' else .024, q)
        lg = {'marmelo': .52, 'roma': .30, 'louro': .27, 'loendro': .17}[tipo]; L = {'marmelo': .105, 'roma': .100, 'louro': .125, 'loendro': .135}[tipo]
        for i in range(8 if a > .4 else 5): t = i * 2.4; copa(F, x + a * .60 * np.cos(t) * (i > 0), y + b * .58 * np.sin(t) * (i > 0), a * .52, b * .50, r, 90, L, lg, V[:6], .05)
        copa(F, x, y + .02, a, b, r, 150, L, lg, V[1:6], .03)
        for i in range({'marmelo': 13, 'roma': 12, 'louro': 0, 'loendro': 30}[tipo]):
            t, d = r.uniform(0, 6.283), r.random() ** .6 * .86; X, Yy = x + a * d * np.cos(t), y + b * d * np.sin(t)
            if tipo == 'loendro': florida(F, X, Yy, .030, '#d98f93', '#e8c878', 5, t)
            else: fruta(F, X, Yy, .050 if tipo == 'marmelo' else .046, '#d6a43c' if tipo == 'marmelo' else '#b5503a', tipo == 'roma'); [copa(F, X + .03 * s, Yy + .045, .03, .02, r, 3, L, lg, V[2:5], 0) for s in (1,)]
    for q in range(120):  # (flowers against the thicket: poppies, white daisies, violet)
        x = r.uniform(0, W); y = r.uniform(.70, 1.12); c, m, k_, R = [('#c0503a', '#2c1c18', 5, .034), ('#efe6cf', '#d6a43c', 9, .028), ('#8a6796', '#e8c878', 5, .024), ('#e0b050', '#7a4a20', 7, .026)][r.integers(4)]; e = mo.bez((x + r.uniform(-.05, .05), y - .22), (x, y - .15), (x, y - .06), (x, y), 10); pincelada(F, mo_fita(e, .006), V[3]); florida(F, x, y, R, c, m, k_, r.uniform(0, 1))
    # (the parapet of marble: a foot, panels of pierced lattice by turns with plain ones, a coping)
    M_, S1, S2 = '#e4dbc8', '#b9ad98', '#8d8371'; ret = lambda x0, y0, x1, y1, c, v=.02: [pincelada(F, mo.curva([(a, y0), (b, y0), (b, y1), (a, y1)], 1, True), c, vario=v if x1 - x0 < W * .9 else 0, luz=.26 if x1 - x0 < W * .9 else .02) for a, b in ([(x0, x1)] if x1 - x0 < W * .9 else [(-.05, W * .51), (W * .49, W)])]   # (a course all round goes in two lengths: one longer than the wall would cover its own seam)
    ret(-.01, .36, W + .01, .74, '#d2c7b2')
    for i in range(6):
        x0 = i * 1. + .06; x1 = x0 + .88; ret(x0, .43, x1, .67, S1); ret(x0 + .012, .43, x1, .658, '#4e6350' if i % 2 == 0 else '#dcd2be')
        if i % 2 == 0:
            for j in range(12):   # (the marble lattice, cut at the frame, and the frame over its ends)
                a = x0 - .228 + .044 + j * .092; u, v = max(a, x0), min(a + .228, x1)
                for s, c in ((1, M_), (-1, '#cfc4ae')): yy = lambda x: .43 + (x - a if s > 0 else a + .228 - x); pincelada(F, mo_fita([(u, yy(u)), (v, yy(v))], .015), c, vario=.02)
            ret(x0, .424, x1, .440, M_); ret(x0, .652, x1, .674, M_); ret(x0, .652, x1, .657, S1); ret(x1 - .014, .43, x1, .66, M_)
        else: ret(x0 + .05, .47, x1 - .05, .62, S1); ret(x0 + .060, .47, x1 - .05, .61, '#8d3a36'); florida(F, (x0 + x1) / 2, .54, .050, '#e4dbc8', '#d6a43c', 8); [pincelada(F, mo_fita(mo.bez(((x0 + x1) / 2 + s * .06, .54), ((x0 + x1) / 2 + s * .16, .60), ((x0 + x1) / 2 + s * .22, .48), ((x0 + x1) / 2 + s * .32, .54), 16), [.004, .012, .004]), '#e4dbc8') for s in (1, -1)]
        ret(i - .035, .40, i + .035, .70, M_); ret(i + .018, .40, i + .035, .70, S1)
    ret(-.02, .355, W + .02, .405, M_); ret(-.02, .355, W + .02, .366, S2); ret(-.02, .690, W + .02, .755, '#ece4d3'); ret(-.02, .690, W + .02, .703, S2); ret(-.02, .733, W + .02, .738, S1)
    # (a marble basin on the parapet, water at its brim)
    bx = 3.5; ret(bx - .07, .752, bx + .07, .78, M_); ret(bx + .03, .752, bx + .07, .78, S1); pincelada(F, mo_fita([(bx, .775), (bx, .90)], [.075, .040, .060]), M_); pincelada(F, mo.curva([(bx - .27, 1.03), (bx + .27, 1.03), (bx + .20, .95), (bx + .06, .895), (bx - .06, .895), (bx - .20, .95)], 5, True), M_); pincelada(F, mo.curva([(bx + .02, 1.02), (bx + .265, 1.02), (bx + .20, .95), (bx + .06, .897), (bx + .03, .90)], 4, True), S1); pincelada(F, mo_fita([(bx - .285, 1.035), (bx + .285, 1.035)], .026), '#f0e8d6'); pincelada(F, mo_fita([(bx - .25, 1.048), (bx, 1.056), (bx + .25, 1.048)], [.004, .016, .004]), '#79a7a4')
    # (the walk of pale earth, tufts of iris, fern and ivy, then a fence of canes before all)
    m = F.faixa(0, .357); F.c += (lin(hexa('#b59c74')) * (1 + nuv(F.ny, F.nx, .25 * F.px, 8, 5) * .16)[..., None] - F.c) * m[..., None]; F.c *= (1 - m * np.clip((Y - .30) / .057, 0, 1) * .35)[..., None]
    for i in range(12):
        x = (i + .5) * .5 + r.uniform(-.07, .07); t = i % 4
        if t in (0, 2):
            for j in range(26): a = np.pi / 2 + r.uniform(-.85, .85); l = r.uniform(.16, .30); e = mo.bez((x + r.uniform(-.03, .03), .10), (x + np.cos(a) * l * .3, .10 + np.sin(a) * l * .5), (x + np.cos(a) * l * .8, .10 + np.sin(a) * l * .9), (x + np.cos(a) * l * 1.25, .10 + np.sin(a) * l * .92), 10); pincelada(F, mo_fita(e, [.008, .016, .012, .001]), V[r.integers(1, 6)])
            for j in range(4): X, Yy = x + r.uniform(-.12, .12), r.uniform(.29, .38); florida(F, X, Yy, .034, '#7d6aa0' if t else '#efe6cf', '#e0b050', 6, j)
        elif t == 1:
            for j in range(11): a = np.pi / 2 + (j - 5) * .21; l = .25 - .008 * abs(j - 5); e = mo.bez((x, .09), (x + np.cos(a) * l * .4, .09 + np.sin(a) * l * .5), (x + np.cos(a) * l * .8, .09 + np.sin(a) * l * .85), (x + np.cos(a) * l * 1.2, .09 + np.sin(a) * l * .84), 16); pincelada(F, mo_fita(e, .005), V[2]); [pincelada(F, mo_fita(mo.poe([(0, 0), (.02, .0), (.045 * (1.1 - q / 16), 0)], *e[q], np.arctan2(*(e[min(q + 1, 15)] - e[q - 1])[::-1]) + s * 1.1), [.003, .009, .001]), V[3 + (s > 0)]) for q in range(3, 16) for s in (1, -1)]
        else: copa(F, x, .17, .20, .10, r, 95, .055, .75, V[1:6], 0); [florida(F, x + r.uniform(-.16, .16), r.uniform(.12, .26), .022, '#c0503a', '#2c1c18', 5) for _ in range(5)]
    for i in range(48):   # (the canes)
        x = i * .125; [pincelada(F, mo_fita([(x + (0 if s > 0 else .25), -.01), (x + (.25 if s > 0 else 0), .20)], .010), '#b08c50' if s > 0 else '#94713c', vario=.06) for s in (1, -1)]
    for y in (.012, .20): ret(0, y - .009, W, y + .009, '#a8844a'); ret(0, y + .0015, W, y + .0065, '#d3b47a')
    # (the birds, each its own: colours of the back, the wing, the tail, the breast, the beak)
    B = dict(tordo=('#7a5a3c', '#6b4c32', '#5a4030', '#e2cfa4', '#c98f3a'), papafigo=('#d9a83a', '#3f3a34', '#4a4238', '#e2b84c', '#a5503c'), pomba=('#b9b6b0', '#9a9aa0', '#7c7f8a', '#cfc3bd', '#a5503c'), pega=('#2f3238', '#2c3c48', '#26323e', '#ece4d3', '#3a302a'), perdiz=('#a07a52', '#8a6a4a', '#8c4a34', '#c9b79a', '#b04a34'))
    for x, y, e, b, v, q in ((.52, .756, .24, 'pomba', 0, 0), (.80, .756, .24, 'pomba', 1, .5), (2.36, .756, .27, 'pega', 0, .2), (3.30, 1.052, .20, 'tordo', 0, .9), (4.30, .756, .22, 'papafigo', 1, 0), (5.72, .756, .23, 'tordo', 1, .1), (1.42, .10, .30, 'perdiz', 0, .7), (5.00, .09, .30, 'perdiz', 1, .1), (1.22, 2.04, .22, 'papafigo', 0, .3), (3.30, 2.12, .22, 'tordo', 1, .3), (4.36, 2.08, .21, 'pega', 0, .1), (2.70, 1.52, .20, 'papafigo', 1, .6)):
        if y > 1.3: L = mo.bez((x - .26, y - .05), (x - .1, y - .015), (x + .1, y - .01), (x + .24, y + .03), 14); pincelada(F, mo_fita(L, [.018, .014, .005]), '#5b4634')
        ave(F, x, y, e, bool(v), .0005, None, q, B[b])
    # (time and the brush: a breath of dust, the wall under the paint, worn where it shows)
    F.c *= (1 + F.brocha * .055)[..., None]; g = suave(.30, .95, nuv(F.ny, F.nx, .40 * F.px, 36, 6)) * np.clip(.55 + F.brocha * .35, 0, 1) * .15; F.c += (lin(hexa('#cfc6ac')) - F.c) * g[..., None]
    F.z = (np.clip(F.z, 0, .0012) * .5 + nuv(F.ny, F.nx, .12 * F.px, 21, 4) * .0007).astype(np.float32); F.c *= (1 + nuv(F.ny, F.nx, .010 * F.px, 22, 3) * .05 + nuv(F.ny, F.nx, 1.2 * F.px, 23, 4) * .05)[..., None]; F.m[:] = 0; F.r = np.clip(.62 + nuv(F.ny, F.nx, .3 * F.px, 24, 4) * .06, .5, .85).astype(np.float32); P.mural('jardim', 'jardim', (0, 0, 1, 1), (W, H)); return F.assa()


FAZ = {'altas': altas, 'baixas': baixas, 'porfiro': lambda P: _pedra(P, 'porfiro', .8, PX(512), seed=5), 'serpentina': lambda P: _pedra(P, 'serpentina', 1.6, PX(1024), seed=6), 'amarelo': lambda P: _pedra(P, 'amarelo', 2.0, PX(1024), seed=7), 'pavonazzetto': lambda P: _pedra(P, 'pavonazzetto', 2.0, PX(1024), seed=8), 'caixao-oito': caixao_oito, 'piso': piso, 'emblema': emblema, 'candelabro': candelabro, 'jardim': jardim}
faixa_ = lambda **k: dict(dict(heroi=1, a=('webp', 58), n=('webp', 50), o=('webp', 30)), **k); pedra_ = dict(a=('webp', 80), n=('webp', 60), o=('webp', 40))
GUARDA = {'altas': faixa_(), 'baixas': faixa_(), 'porfiro': pedra_, 'serpentina': pedra_, 'amarelo': pedra_, 'pavonazzetto': pedra_, 'caixao-oito': dict(a=('webp', 72), n=('webp', 45), o=('webp', 30)), 'piso': dict(a=('webp', 74), n=('webp', 40), o=('webp', 40)), 'emblema': dict(heroi=1, a=('webp', 50), n=('jpeg', 36), o=('webp', 30, 3)), 'candelabro': dict(heroi=1, a=('webp', 72), n=('webp', 62), o=('webp', 40)), 'jardim': dict(heroi=1, a=('webp', 62), n=('webp', 30), o=('webp', 26))}
if __name__ == '__main__': of.banca(FAZ, GUARDA, '-2')
