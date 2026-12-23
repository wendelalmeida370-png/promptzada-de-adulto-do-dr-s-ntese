# tinta: the painter of the noble art — from the maps grava() bakes (forma.py) to the three pictures of a set: colour (sRGB),
# relief, and AO/roughness/metal. Every material is a function of the place in the model (P, metres), never of the uv: a vein
# or a grain runs on over the seams. A material gives a layer: colour (linear 0..1), roughness, metal and a little height of its
# own (metres: the grain, the hammer's marks, the chips), and the layers are laid by masks. No flat colour, no flat roughness.
#
#   T = Tela(maps, dens)                     # dens: points a metre (what grava's atlas has)
#   T.poe(marmore(T, ...), T.id(1))          # a layer where the mask says (0..1)
#   T.suja(...); T.gasta(...)                # the dark of the hollows, the worn edges
#   a, n, o = T.fim()                        # for Pacote.tex
import math
import numpy as np
from scipy import ndimage as nd

F32 = np.float32


def lin(h):
    """'#rrggbb' (or three numbers) → linear."""
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255 if isinstance(h, str) else np.asarray(h, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(F32)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-8), 1 / 2.4) - .055).astype(F32)
def passo(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mist(a, b, t): t = np.asarray(t, F32); return a + (b - a) * (t[..., None] if np.ndim(t) == 2 and (np.ndim(a) in (1, 3) or np.ndim(b) in (1, 3)) else t)


# ------------------------------ noise in space ------------------------------
_TAB = {}
def _tab(s):
    if s not in _TAB: _TAB[s] = np.random.default_rng(1000 + s).random((64, 64, 64), F32)
    return _TAB[s]


def ruido(P, esc, s=0, oit=1, ganho=.5, estica=None):
    """Smooth noise 0..1 at the points P (…, 3) metres, a feature of about esc metres; oit octaves; estica: (axis, factor) longer along an axis."""
    P = np.asarray(P, F32); sh = P.shape[:-1]; q = P.reshape(-1, 3)
    if estica is not None: ax = np.asarray(estica[0], F32); ax = ax / np.linalg.norm(ax); q = q + np.outer(q @ ax, ax) * F32(1 / estica[1] - 1)
    out = np.zeros(len(q), F32); amp = 1.0; tot = 0
    for o in range(oit):
        T = _tab((s + o * 7) % 23); x = q / F32(esc * .5 ** o) + F32(13.7 * (s + 1) + 5.3 * o); i = np.floor(x).astype(np.int32); f = x - i; f = f * f * (3 - 2 * f); i &= 63; j = (i + 1) & 63; fx, fy, fz = f.T
        c = lambda a, b, d: T[a, b, d]
        x0, y0, z0 = i.T; x1, y1, z1 = j.T; v = ((c(x0, y0, z0) * (1 - fx) + c(x1, y0, z0) * fx) * (1 - fy) + (c(x0, y1, z0) * (1 - fx) + c(x1, y1, z0) * fx) * fy) * (1 - fz) + ((c(x0, y0, z1) * (1 - fx) + c(x1, y0, z1) * fx) * (1 - fy) + (c(x0, y1, z1) * (1 - fx) + c(x1, y1, z1) * fx) * fy) * fz
        out += v * amp; tot += amp; amp *= ganho
    return (out / tot).reshape(sh)


def veio(P, esc, s=0, fino=.06, torce=.5):
    """Veins: 1 on the line, 0 away; esc the metres between them, fino their breadth (of esc)."""
    w = np.stack([ruido(P, esc * 1.3, s + 1 + k, 3) for k in range(3)], -1) - .5; n = ruido(P + w * F32(esc * torce * 2), esc, s, 2); return np.clip(1 - np.abs(n - .5) / fino, 0, 1) ** 1.5


# ------------------------------ the canvas ------------------------------
class Tela:
    def __init__(self, m, dens):
        self.m = m; self.P = m['P'].astype(F32); self.NO = m['NO']; self.C = m['C'].astype(F32); self.AO = m['AO'].astype(F32); self.AOP = m['AOP'].astype(F32); self.ids = m['id']; self.dens = float(dens)
        s = self.ids.shape; self.cor = np.full((*s, 3), .5, F32); self.rug = np.full(s, .6, F32); self.met = np.zeros(s, F32); self.alt = np.zeros(s, F32); self.mapa = m['N']
        # the hollows and the edges, each 0..1: what the light, the hand and the dust find
        self.fundo = np.clip(np.maximum(passo(.0, -.55, self.C) * .8, passo(.88, .3, self.AOP)), 0, 1).astype(F32); self.aresta = passo(.12, .65, self.C).astype(F32)
    def id(self, *k): return np.isin(self.ids, k).astype(F32)
    def __getitem__(self, k): return self.m[k].astype(F32)
    def poe(self, camada, mask=1.0):
        c, r, m, h = camada; k = np.broadcast_to(np.asarray(mask, F32), self.rug.shape); self.cor = mist(self.cor, np.broadcast_to(c, self.cor.shape), k); self.rug = self.rug + (r - self.rug) * k; self.met = self.met + (m - self.met) * k; self.alt = self.alt + (h - self.alt) * k; return self
    def sob(self, m, *sobre):
        """A paint's mask carried under the edge of what is laid over it (gold, ivory): else the bare ground shows between the two, a pale stitch."""
        o = np.maximum.reduce(sobre); return np.maximum(m, ((nd.maximum_filter(m, 5) > .5) & (nd.maximum_filter(o, 3) > .04)).astype(F32))
    def suja(self, cor='#2a2118', k=.6, rug=.12, mask=1.0, longe=.35):
        """The dark that gathers in the hollows, and a little under everything that hangs."""
        d = np.clip(self.fundo * k + (1 - self.AO) * longe * k, 0, .95) * mask * (.75 + .5 * (ruido(self.P, .05, 3, 3) - .5)); self.cor = mist(self.cor, self.cor * .35 + lin(cor) * .3, np.clip(d, 0, 1)); self.rug = np.clip(self.rug + rug * d, 0, 1); return self
    def gasta(self, k=.35, claro=1.35, rug=-.08, mask=1.0):
        """The edges the hands have rubbed: lighter, smoother."""
        e = self.aresta * k * mask * passo(.25, .7, ruido(self.P, .06, 5, 3)); self.cor = np.clip(self.cor * (1 + (claro - 1) * e[..., None]), 0, 1); self.rug = np.clip(self.rug + rug * e, .05, 1); return self
    def fim(self, ao=1.0, relevo=1.0, piso=.0):
        """(a, n, o): a sRGB, n the baked relief with the layers' own height in it, o AO, roughness, metal (0 or 1)."""
        n = self.mapa.copy(); h = self.alt * F32(self.dens * relevo); gy, gx = np.gradient(h); n = np.stack([n[..., 0] - gx * n[..., 2], n[..., 1] + gy * n[..., 2], n[..., 2]], -1); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
        A = np.clip(self.AO * (.55 + .45 * self.AOP), 0, 1); A = piso + (1 - piso) * (1 - ao * (1 - A)); return srgb(self.cor), n, np.stack([A, np.clip(self.rug, .04, 1), (self.met > .5).astype(F32)], -1).astype(F32)


# ------------------------------ the materials ------------------------------
# (each → (colour, roughness, metal, height); T the canvas: P, C, AO, the hollows, the edges)
def marmore(T, base='#e9e2d4', veia='#a89c8c', esc=.35, forca=.5, polido=.22, quente=.5, s=0, fino=.05):
    P = T.P; v = np.maximum(veio(P, esc, s, fino), .55 * veio(P, esc * .45, s + 5, fino * .8)) * passo(.35, .65, ruido(P, esc * 1.8, s + 2, 2)); n = ruido(P, esc * .8, s + 3, 4); b = lin(base); c = b * (1 + (n[..., None] - .5) * .22); c = c * (1 + quente * (ruido(P, .5, s + 4, 2)[..., None] - .5) * np.array([.10, .0, -.16], F32))
    c = mist(c, lin(veia), v * forca); c = c * (1 - .10 * (ruido(P, .012, s + 6, 2)[..., None] - .5)); r = polido + .12 * (ruido(P, .09, s + 7, 3) - .4) + .05 * v + .30 * T.fundo; return c, r, 0.0, (ruido(P, .02, s + 8, 2) - .5) * F32(.00015) - v * F32(.0001)


def pedra(T, base='#cfc4ae', escura='#8f826c', esc=.2, rug=.75, grao=.0006, s=0):
    P = T.P; n = ruido(P, esc, s, 5, .6); f = ruido(P, .009, s + 1, 2); c = mist(lin(escura), lin(base), passo(.2, .75, n)) * (1 + (f[..., None] - .5) * .25); return c, rug + (n - .5) * .15, 0.0, (f - .5) * F32(grao)


def ouro(T, tom=(1.0, .68, .27), rug=.30, fundo='#5a2408', folha=.045, falha=.06, s=0, martelo=.0):
    """Gold leaf: its squares barely told apart, the dark glaze in the hollows, a few small breaks showing the red clay under (never metal there)."""
    P = T.P; n = ruido(P, folha, s, 2); c = np.asarray(tom, F32) * (1 + (n[..., None] - .5) * .16); g = np.clip(T.fundo * 1.05 + (1 - T.AO) * .25, 0, 1); c = mist(c, lin(fundo) * 1.8 + c * .16, g * .8); r = rug + .16 * (ruido(P, .03, s + 2, 3) - .45) + .3 * g - .06 * T.aresta
    q = (T.aresta * .5 + .5) * passo(1 - falha * 1.6, 1 - falha * .8, ruido(P, .02, s + 4, 3) * .6 + ruido(P, .16, s + 5, 2) * .4 + .12); h = (ruido(P, .008, s + 3, 2) - .5) * F32(.00012) + martelo * (ruido(P, .022, s + 9, 1) - .5); m = np.where((q > .5), 0.0, 1.0); return np.where(q[..., None] > .5, lin('#7a3420') * (1 + (n[..., None] - .5) * .5), c), np.where(q > .5, .75, r), m, h - np.where(q > .5, F32(.0002), 0)


def bronze(T, tom=(.62, .36, .16), rug=.34, patina='#3f6a58', quanto=.55, s=0, escuro=(.20, .11, .06)):
    """Bronze: brown-gold where the hand and the cloth reach, dark in between, a little green where the damp stays (the green is no metal)."""
    P = T.P; n = ruido(P, .08, s, 4); lum = np.clip(.35 + .5 * T.aresta + .7 * (n - .35) - .6 * T.fundo, 0, 1); c = mist(np.asarray(escuro, F32), np.asarray(tom, F32), lum); c = c * (1 + (ruido(P, .012, s + 1, 2)[..., None] - .5) * .2); g = passo(.55, .95, T.fundo * .75 + ruido(P, .035, s + 2, 4) * .6 * quanto + (1 - T.AO) * .15) * quanto
    k = g > .42; r = rug + .22 * (1 - lum) + .1 * (ruido(P, .02, s + 3, 2) - .5); return np.where(k[..., None], lin(patina) * (.75 + .6 * (n[..., None] - .3)), mist(c, lin(patina) * .5, g * .6)), np.where(k, .82, r), np.where(k, 0.0, 1.0), (ruido(P, .006, s + 4, 2) - .5) * F32(.00012) + np.where(k, F32(.0001), 0)


def madeira(T, eixo=(0, 1, 0), clara='#6a3f22', escura='#24130a', esc=.012, rug=.38, s=0, cera=.5, centro=None):
    """Dark waxed wood: rings drawn long along the piece's own axis (or a picture of axes: (h, w, 3)), its pores, its wax smoother where rubbed."""
    P = T.P; e = np.asarray(eixo, F32)
    if e.ndim == 1: e = np.broadcast_to(e / np.linalg.norm(e), P.shape)
    al = (P * e).sum(-1, keepdims=True); L = P - al * e; q = L + al * e * F32(1 / 14.0); w = ruido(q, .09, s, 3); an = (L[..., 0] * F32(.83) + L[..., 1] * F32(.61) + L[..., 2] * F32(.95)) / F32(esc) + w * 7; f = np.abs((an % 1) * 2 - 1); f = passo(.1, .95, f); po = passo(.70, .86, ruido(L + al * e * F32(1 / 26.0), .0022, s + 3, 1)); fi = ruido(L + al * e * F32(1 / 40.0), .004, s + 4, 2)
    c = mist(lin(escura), lin(clara), np.clip(f * .55 + fi * .35 + (w - .5) * .7, 0, 1)); c = c * (1 - .45 * po[..., None]); c = c * (1 + (ruido(P, .25, s + 5, 2)[..., None] - .5) * .35); r = rug + .16 * (1 - f) * .6 + .22 * po + .12 * (ruido(P, .06, s + 6, 2) - .5) + .18 * T.fundo - .10 * cera * T.aresta; return c, r, 0.0, -(po * F32(.00018)) - (1 - f) * F32(.00008)


def marfim(T, base='#efe3c6', velho='#9a6a34', rug=.30, s=0):
    """Ivory: warm, its fine lines, yellow-brown in every groove."""
    P = T.P; l = ruido(P, .003, s, 1, estica=((0, 1, 0), 12)); n = ruido(P, .05, s + 1, 3); c = lin(base) * (1 + (l[..., None] - .5) * .10) * (1 + (n[..., None] - .5) * .14); g = np.clip(T.fundo * 1.0 + (1 - T.AO) * .3 + .10 * n, 0, 1); c = mist(c, lin(velho), passo(.12, .85, g) * .85); cr = np.clip(1 - np.abs(ruido(P, .03, s + 3, 2, estica=((0, 1, 0), 5)) - .5) / .012, 0, 1) * passo(.55, .7, ruido(P, .1, s + 4)); c = mist(c, lin('#6b4522'), cr * .5)
    return c, rug + .1 * (n - .5) + .25 * g, 0.0, -cr * F32(.0001) + (l - .5) * F32(.00006)


def tinta_terra(T, cor, rug=.72, gasto=.25, sob='#d9cdb5', s=0, brilho=0.0):
    """Mineral paint on stone or wood: a little chalky, uneven from the brush, worn at the edges to what lies under."""
    P = T.P; n = ruido(P, .06, s, 4); b = ruido(P, .006, s + 1, 1, estica=((1, .2, 0), 9)); c = lin(cor) * (1 + (n[..., None] - .5) * .5) * (1 + (b[..., None] - .5) * .16); w = np.clip(T.aresta * 1.2 + passo(.72, .8, ruido(P, .03, s + 2, 4)) * .8, 0, 1) * passo(.35, .65, ruido(P, .2, s + 3, 2) + gasto - .25) * min(1, gasto * 3)
    k = passo(.35, .6, w); return mist(c, lin(sob) * (.8 + .4 * n[..., None]), k), rug - brilho + .1 * (n - .5) + .05 * k, 0.0, (1 - k) * F32(.00025) + (b - .5) * F32(.0001)


def pano(T, cor, rug=.92, fio=.0022, s=0, sombra=.45):
    """Wool: the weave seen near, the folds' hollows deep."""
    P = T.P; q = ruido(P, fio * 2, s, 1); n = ruido(P, .07, s + 1, 3); c = lin(cor) * (1 + (q[..., None] - .5) * .4) * (1 + (n[..., None] - .5) * .25) * (1 - sombra * T.fundo[..., None]); return c, rug + (q - .5) * .06, 0.0, (q - .5) * F32(.0005)


def ferro(T, cor=(.17, .16, .15), rug=.5, s=0):
    P = T.P; n = ruido(P, .02, s, 3); f = passo(.62, .8, ruido(P, .05, s + 1, 4) * .7 + T.fundo * .45); c = np.asarray(cor, F32) * (.8 + .5 * n[..., None]); return mist(c, lin('#5a2f1a'), f * .7), rug + .2 * n + .2 * f, np.where(f > .75, 0.0, 1.0), (n - .5) * F32(.0004)


def pele_dourada(T, **k): return ouro(T, folha=.02, falha=.03, **k)
