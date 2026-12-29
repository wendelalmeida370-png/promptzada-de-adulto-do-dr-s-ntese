# classico_fora: the front of the first cities' palace — «o salão do grifo» —, drawn and carved: the strips of the walls (the gypsum slabs, the
# beams with their round ends, the hand-in-hand spirals), the stone, the plaster and the tiles, the two griffins over the porch, the
# leaf of the great door, the shield, the stone horns, and the winged bull of the gate (classico_touro.py). Nobody's: an age of bronze of its own.
#   python povos/classico_fora.py [names …]            makes those (all without a name) in NOBRE_RASCUNHO, each with a lit look
#   python povos/classico_fora.py --pesa | --grava     the pack, beside them or in js/nobre-classico-3.js
import os, pickle, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.dirname(AQUI)) if p not in sys.path]
import skia
from math import cos, pi, sin
from scipy import ndimage as nd
import figura as fg, forma as f, motivos as mo
from cores import CLASSICO as C
from grego_fora import leves, mapas, pano_, recorte
from motivos import bez, curva, fita, via
from pacote import Pacote
from relevo import Folha, borra, hexa, lin, ruido, ver

DIR = os.environ.get('NOBRE_RASCUNHO', '/tmp/nobre-classico-fora'); L = 3.2
W, H = 2048, 1024
LUG = dict(grifos=(0, 0, 1360, 800), porta=(1364, 0, 292, 1024), escudo=(1660, 0, 384, 560), boi=(1660, 564, 384, 384), medalha=(0, 804, 216, 216), laje=(220, 804, 1140, 216))
def uvde(n): x, y, w, h = LUG[n]; return ((x + .6) / W, 1 - (y + h - .6) / H, (x + w - .6) / W, 1 - (y + .6) / H)


# ------------------------------ grounds ------------------------------
def reboco_(F, cor=C['creme'], seed=1, k=.06):
    """Lime plaster, floated by hand: a cloud, the float's drag, nothing even."""
    F.c[:] = lin(hexa(cor)); F.r[:] = .80; a = ruido(F.ny, F.nx, .5 * F.px, seed, 5, F.em_x, F.em_y); b = ruido(F.ny, F.nx, .05 * F.px, seed + 3, 3, F.em_x, F.em_y); F.c *= (1 + a * k * 2.4 + b * k)[..., None] * np.stack([1 + a * .01, 1 + a * 0, 1 - a * .05], -1); F.z += b * .0011 + a * .0012; return F


def tinta_(F, m, cor, k=.95, asp=.74, seed=2, gasto=.55):
    """Earth paint by a hand: thick and thin, worn off along its edges and where the wall stands out."""
    n = ruido(F.ny, F.nx, .16 * F.px, seed + 41, 5, F.em_x, F.em_y); p = ruido(F.ny, F.nx, .02 * F.px, seed + 7, 3, F.em_x, F.em_y); q = np.clip(1.25 - gasto * np.clip(n * 2.0 - .35, 0, 1) - gasto * .5 * np.clip(p * 2 - .7, 0, 1), 0, 1) * k
    F.c += (lin(hexa(cor)) * (1 + (n * .16 + p * .06)[..., None]) - F.c) * (np.clip(m, 0, 1) * q)[..., None]; F.r += (asp - F.r) * m * q; F.m = np.where(m > .5, 0, F.m); return F


def gesso_(F, seed=5, cor=C['gesso'], forca=1.):
    """Gypsum: pale, clouded, thin grey-brown veins, a soft polish."""
    n = ruido(F.ny, F.nx, .55 * F.px, seed, 6, F.em_x, F.em_y); v = np.exp(-(np.abs(ruido(F.ny, F.nx, .8 * F.px, seed + 9, 7, F.em_x, F.em_y)) / .035) ** 1.2); v2 = np.exp(-(np.abs(ruido(F.ny, F.nx, .32 * F.px, seed + 17, 6, F.em_x, F.em_y)) / .03) ** 1.2)
    F.c[:] = lin(hexa(cor)) * (1 + n * .22 * forca)[..., None]; k = np.clip(v * .42 + v2 * .16, 0, 1) * forca; F.c += (lin(hexa('#a08c78')) - F.c) * k[..., None]; F.r[:] = .46 + n * .10; return F


def madeira_(F, m, cor='#6b3a24', seed=3):
    """A beam: its grain along the strip, checks, the paint of red earth rubbed in."""
    y = np.arange(F.ny)[:, None] / F.py; g = ruido(F.ny, F.nx, .9 * F.px, seed, 3, F.em_x, F.em_y); w = np.sin((y * 210 + g * 9)) * .5 + .5; r = ruido(F.ny, max(8, F.nx // 24), .012 * F.px, seed + 5, 3, F.em_x, F.em_y); r = np.repeat(r, 24, 1)[:, :F.nx]; r = np.pad(r, ((0, 0), (0, F.nx - r.shape[1])), mode='wrap'); r = nd.gaussian_filter1d(r, 14, axis=1, mode='wrap')
    t = np.clip(w * .5 + r * .9, 0, 1.4); F.c += (lin(hexa(cor)) * (.62 + .55 * t)[..., None] - F.c) * np.clip(m, 0, 1)[..., None]; F.r += (.66 - F.r) * m; F.z += (t * .0022 - np.clip(r * 3 - 1.1, 0, 1) * .006) * m; return F


def acaba(F, po=.55, qu=.22, chuva=.12):
    F.mao(.0004, .03); F.gasta(poeira='#7a5f45', k_po=po, k_qu=qu)
    if chuva: n = ruido(F.ny, F.nx, .05 * F.px, F.seed + 5, 4, F.em_x, F.em_y); n = nd.gaussian_filter1d(n, .10 * F.py, axis=0); F.c *= (1 - chuva * np.clip(n * 3, 0, 1))[..., None]
    return F


# ------------------------------ the strips ------------------------------
ALT = [('rodape-fora', 1.10), ('vigas-fora', .56), ('espiral-fora', .62), ('rosas-fora', .34), ('meias-fora', .30), ('viga-fora', .24)]
def rodape(F):
    """Slabs of gypsum on edge over a black foot, each its own block; a red band over them between two lines."""
    gesso_(F, 4); X = (np.arange(F.nx) + .5) / F.px; r = np.random.default_rng(3); xs = [0, .86, 1.62, 2.42]; Y = (F.ny - .5 - np.arange(F.ny)) / F.py; XX, YY = np.meshgrid(X, Y)
    for i, a in enumerate(xs): b = (xs + [3.2])[i + 1]; d = np.minimum(np.minimum(XX - a, b - XX), np.minimum(YY - .12, .89 - YY)); m = (XX >= a) & (XX < b) & (YY > .12) & (YY < .89); F.z = np.where(m, np.interp(d, [0, .004, .016, .05], [0, .012, .019, .022]) + (XX - (a + b) / 2) * r.uniform(-.004, .004), F.z); F.c *= np.where(m, r.uniform(.88, 1.10), 1)[..., None] * np.where(m[..., None], np.array([1, r.uniform(.97, 1.01), r.uniform(.92, 1.02)]), 1)
    F.perfil([(0, .030), (.115, .030), (.115, 0), (.89, 0), (.89, .030), (1.10, .030)]); tinta_(F, F.faixa(0, .118), C['preto'], .94); tinta_(F, F.faixa(.895, 1.10), C['vermelho'], .95)
    for y0, y1, c in ((.915, .938, C['creme']), (1.052, 1.075, C['creme']), (.888, .900, C['preto'])): tinta_(F, F.faixa(y0, y1), c, .95, seed=6)
    return F


def vigas(F):
    """The ends of the ceiling's beams, sawn round and painted, in the dark between two timbers: the sign of the house, seen from the plain."""
    F.c[:] = lin(hexa('#2a211c')); F.r[:] = .85; n = 7; u = L / n; R = .182; cy = .280
    F.perfil([(0, .070), (.085, .070), (.085, 0), (.475, 0), (.475, .070), (.56, .070)]); g = np.clip(F.faixa(0, .085) + F.faixa(.475, .56), 0, 1); madeira_(F, g, '#7d3a28'); tinta_(F, g, C['vermelho'], .72, gasto=.9)
    for y0, y1 in ((.066, .080), (.480, .494)): tinta_(F, F.faixa(y0, y1), C['ocre'], .95)
    P = [((i + .5) * u, cy) for i in range(n)]; D = lambda r: F.mascara(lambda c, p: [mo.disco(c, p, x, y, r) for x, y in P])
    F.poe(D(R), .078, 'redondo', .020, 'max'); r = np.random.default_rng(6)
    for q, c, s in ((R, C['creme'], 3), (R * .80, C['vermelho'], 4), (R * .62, C['creme'], 5), (R * .50, C['azul'], 6)): tinta_(F, D(q), c, .97, seed=s, gasto=.35)
    for q in (R * .80, R * .62, R * .50): F.z -= np.clip(D(q + .004) - D(q - .004), 0, 1) * .006
    m = F.mascara(lambda c, p: [mo.roseta(c, p, x, y, R * .47, 8, r.uniform(0, 1), 1) for x, y in P]); F.poe(m, .010, 'redondo', .012, 'soma'); tinta_(F, m, C['creme'], .97, seed=8, gasto=.2); m = D(R * .11); F.poe(m, .012, 'redondo', .015, 'soma'); tinta_(F, m, C['ocre'], 1, gasto=0)
    # (the little struts between the ends)
    m = F.mascara(lambda c, p: [mo.ret(c, p, i * u - .030, .085, i * u + .030, .475) for i in range(n + 1)]); m = m * (1 - D(R + .004)); F.poe(m, .040, 'chanfro', .008, 'max'); tinta_(F, m, C['ocre'], .85, seed=9, gasto=.7); return F


def espiral(F):
    """Spirals hand in hand, blue on cream, a red eye in each, a leaf in the lap between them; red and black at the edges."""
    reboco_(F, C['creme'], 6); n = 6; m = F.mascara(lambda c, p: mo.espirais(c, p, L, .125, .495, n, .034, 1.7)); F.perfil([(0, .020), (.075, .020), (.075, 0), (.545, 0), (.545, .020), (.62, .020)])
    b = F.mascara(lambda c, p: mo.espirais(c, p, L, .125, .495, n, .046, 1.7)); tinta_(F, b, C['preto'], .75, seed=2, gasto=.3); F.poe(m, .015, 'redondo', .014, 'soma'); tinta_(F, m, C['azul'], .97, seed=3, gasto=.45); u = L / n
    o = F.mascara(lambda c, p: [mo.disco(c, p, (i + .5) * u, .31, .036) for i in range(-1, n + 1)]); F.poe(o, .017, 'redondo', .03, 'soma'); tinta_(F, o, C['vermelho'], .97, gasto=.1)
    fo = F.mascara(lambda c, p: [mo.palmeta(c, p, i * u, .31 + s * .078, .085, 5, 0 if s > 0 else pi, 1.6, .5, .26) for i in range(n + 1) for s in (1, -1)]); fo = fo * (1 - b); F.poe(fo, .009, 'redondo', .010, 'soma'); tinta_(F, fo, C['ocre'], .95, seed=5, gasto=.3)
    g = np.clip(F.faixa(0, .062) + F.faixa(.558, .62), 0, 1); tinta_(F, g, C['vermelho'], .95, seed=7); q = np.clip(F.faixa(.062, .078) + F.faixa(.542, .558), 0, 1); tinta_(F, q, C['preto'], .9); return F


def rosas(F):
    """The frame of a door or of a window: a row of rosettes on red between ocre fillets."""
    reboco_(F, C['creme'], 9); F.perfil([(0, .018), (.05, .018), (.05, 0), (.29, 0), (.29, .018), (.34, .018)]); tinta_(F, F.faixa(.05, .29), C['vermelho'], .97, seed=3); n = 14; u = L / n; P = [((i + .5) * u, .17) for i in range(n)]
    m = F.mascara(lambda c, p: [mo.roseta(c, p, x, y, .100, 8, .2, None) for x, y in P]); F.poe(m, .013, 'redondo', .014, 'soma'); tinta_(F, m, C['creme'], .98, seed=5, gasto=.2); v = F.mascara(lambda c, p: [mo.roseta(c, p, x, y, .100, 8, .2, 3) for x, y in P]); F.cava(v, .003); tinta_(F, v, C['rosa'], .7)
    m = F.mascara(lambda c, p: [mo.disco(c, p, x, y, .026) for x, y in P]); F.poe(m, .008, 'redondo', .02, 'soma'); tinta_(F, m, C['ocre'], 1, gasto=0); m = F.mascara(lambda c, p: [mo.disco(c, p, i * u, .17 + s * .085, .014) for i in range(n + 1) for s in (1, -1)]); F.poe(m, .008, 'redondo', .012, 'soma'); tinta_(F, m, C['preto'], .9)
    tinta_(F, np.clip(F.faixa(0, .045) + F.faixa(.295, .34), 0, 1), C['ocre'], .9, seed=8); return F


def meias(F):
    """The cornice's lip: half rosettes back to back with an upright between, on blue."""
    reboco_(F, C['creme'], 12); F.perfil([(0, 0), (.225, 0), (.225, .022), (.30, .022)]); tinta_(F, F.faixa(0, .225), C['azul'], .96, seed=4); n = 7; u = L / n
    def meia(c, p, par): 
        for i in range(n):
            for s in (1, -1): c.save(); x = i * u + u / 2 + s * .045; c.clipRect(skia.Rect.MakeLTRB(min(x, x + s * .18), 0, max(x, x + s * .18), .225)); mo.roseta(c, p, x, .1125, [.100, .100, .100][par], 12, 0, None) if par == 0 else mo.disco(c, p, x, .1125, .045 if par == 1 else .024); c.restore()
    for k, (cor, a) in enumerate(((C['creme'], .013), (C['vermelho'], .006), (C['ocre'], .006))): m = F.mascara(lambda c, p: meia(c, p, k)); F.poe(m, a, 'redondo', .014, 'soma'); tinta_(F, m, cor, .97, seed=5 + k, gasto=.2)
    m = F.mascara(lambda c, p: [mo.ret(c, p, i * u + u / 2 - .030, .0, i * u + u / 2 + .030, .225) for i in range(n)]); F.poe(m, .020, 'chanfro', .008, 'max'); tinta_(F, m, C['ocre'], .95, seed=9); tinta_(F, F.faixa(.228, .30), C['vermelho'], .95, seed=11); tinta_(F, F.faixa(.268, .280), C['creme'], .95); return F


def viga(F): madeira_(F, np.ones_like(F.z), '#7d3a28', 8); tinta_(F, np.ones_like(F.z), C['vermelho'], .55, gasto=1., seed=5); return F


def faixas():
    tot = sum(h for _, h in ALT); out = []; tr = {}; y = 0; fz = dict(zip([n for n, _ in ALT], (rodape, vigas, espiral, rosas, meias, viga)))
    for i, (n, h) in enumerate(ALT):
        v0, v1 = round(y / tot * 1024), round((y + h) / tot * 1024); y += h; F = Folha(L, h, 320, 2, em_x=True, W=1024, H=v1 - v0, seed=10 + i); acaba(fz[n](F), .6, .2, .10); out.insert(0, F.assa()); tr[n] = (v0 / 1024, v1 / 1024, h)
    return dict(mapa=[np.concatenate([o[i] for o in out]) for i in range(3)], trims=tr)


# ------------------------------ the stuffs ------------------------------
def reboco(): F = Folha(2.4, 2.4, 213, 2, em_x=True, em_y=True, W=512, H=512, seed=31); reboco_(F, '#f1e9d8', 21, .07); F.gasta(k_po=.3, k_qu=.1); return dict(mapa=F.assa())


def pedra():
    """The great terrace: blocks of dark blue-grey stone in uneven courses, a drafted edge round a face left rough from the point."""
    F = Folha(3.2, 1.5, 320, 2, em_x=True, em_y=True, W=1024, H=512, seed=33); r = np.random.default_rng(8); X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py); F.c[:] = lin(hexa('#8d8a84')); F.r[:] = .82; b1 = ruido(F.ny, F.nx, .11 * F.px, 5, 5, True, True); b2 = ruido(F.ny, F.nx, .022 * F.px, 9, 3, True, True); cor = np.ones((F.ny, F.nx, 3), np.float32); y0 = 0
    for j, h in enumerate((.56, .44, .50)):
        n = (3, 4, 3)[j]; w = r.uniform(.75, 1.3, n); xs = (np.concatenate([[0], np.cumsum(w / w.sum() * 3.2)[:-1]]) + r.uniform(0, 1)) % 3.2; xs = np.sort(xs)
        for a, b in zip(xs, np.append(xs[1:], xs[0] + 3.2)):
            q = (X - a) % 3.2; Lb = b - a; d = np.minimum(np.minimum(q, Lb - q), np.minimum(Y - y0, y0 + h - Y)); m = (q < Lb) & (Y >= y0) & (Y < y0 + h); dentro = f.passo(.040, .085, d); F.z = np.where(m, np.interp(d, [0, .004, .012, .045], [-.024, -.012, 0, .001]) + dentro * (.016 + b1 * .020 + b2 * .005) + (1 - dentro) * b2 * .0014, F.z); t = r.uniform(.76, 1.16); cor = np.where(m[..., None], t * np.array([1 + r.uniform(-.03, .05), 1, 1 + r.uniform(-.05, .05)]), cor)
        y0 += h
    F.c *= cor * (1 + b1 * .22 + b2 * .12)[..., None]; F.c *= (1 - .5 * F.fundos(.012))[..., None]; F.gasta(poeira='#6b5a48', k_po=.5, k_qu=.3); return dict(mapa=F.assa())


def gesso(): F = Folha(1.6, 1.6, 320, 2, em_x=True, em_y=True, W=512, H=512, seed=35); gesso_(F, 7, '#ebe2d2'); F.z += ruido(F.ny, F.nx, .05 * F.px, 3, 5, True, True) * .0008; F.gasta(k_po=.35, k_qu=.1); return dict(mapa=F.assa())


# ------------------------------ the griffins at the column ------------------------------
def fronte(x, w=5.1, h=3.0):  # (the stone's outline: a corbelled triangle, its sides a little hollow, its head blunt)
    t = np.clip((np.abs(np.asarray(x, float) - w / 2) - .42) / (w / 2 - .42 - .10), 0, 1); return np.where(np.abs(np.asarray(x) - w / 2) < .42, h, np.interp(t, [0, .25, .5, .75, .97, 1], [h, 2.64, 2.12, 1.46, .62, .36]))


def grifos():
    w, h = 5.1, 3.0; F = Folha(w, h, LUG['grifos'][2] / w, 2, em_x=False, W=LUG['grifos'][2], H=LUG['grifos'][3], seed=41); gesso_(F, 8); nua = F.c.copy(); xs = np.linspace(0, w, 121); borda = np.stack([xs, fronte(xs)], 1); P_ = lambda d: via(np.vstack([[(d, d * .9)], [(x, y) for x, y in [(x, min(y, h) - d * 1.15) for x, y in borda] if d <= x <= w - d and y > d * .9], [(w - d, d * .9)]]), True)
    campo = F.mascara(lambda c, p: c.drawPath(P_(.27), p)); F.z += .060 * (1 - campo); tinta_(F, campo, '#24506e', .97, seed=5, gasto=.22); fora = 1 - campo
    aro = F.mascara(lambda c, p: c.drawPath(P_(.05), p)) * fora; tinta_(F, aro, C['vermelho'], .95, seed=6)
    for d, c in ((.075, C['creme']), (.235, C['creme'])): m = F.mascara(lambda q, p: q.drawPath(P_(d), mo.traca(p, .020))); tinta_(F, m, c, .97); F.poe(m, .006, 'redondo', .010, 'soma')
    # (rosettes along the frame, one after another over its length)
    k = P_(.155); ms = skia.PathMeasure(k, True); Lp = ms.getLength(); n = int(Lp / .215); pts = [ms.getPosTan((i + .5) * Lp / n)[0] for i in range(n)]; m = F.mascara(lambda c, p: [mo.roseta(c, p, q.x(), q.y(), .070, 8, .3, None) for q in pts]); F.poe(m, .013, 'redondo', .012, 'soma'); tinta_(F, m, C['creme'], .97, gasto=.15); m = F.mascara(lambda c, p: [mo.disco(c, p, q.x(), q.y(), .018) for q in pts]); F.poe(m, .007, 'redondo', .012, 'soma'); tinta_(F, m, C['ocre'], 1, gasto=0)
    X = w / 2; Q = fg.Cena(F, nua)
    # the altar with its hollow sides, the column that grows upward, the beam and the four round ends it carries
    al = lambda c, p: c.drawPath(via(np.vstack([[(X - .62, .27), (X + .62, .27), (X + .62, .34)], bez((X + .56, .36), (X + .34, .42), (X + .34, .52), (X + .56, .58), 10), [(X + .62, .60), (X + .62, .68), (X - .62, .68), (X - .62, .60)], bez((X - .56, .58), (X - .34, .52), (X - .34, .42), (X - .56, .36), 10), [(X - .62, .34)]]), True), p); m = F.mascara(al); F.poe(m, .062, 'redondo', .03, 'max'); tinta_(F, m, C['creme'], .95, seed=9); [tinta_(F, m * F.faixa(a, b), c, .95, seed=3) for a, b, c in ((.275, .335, C['vermelho']), (.605, .675, C['vermelho']))]
    fu = F.mascara(lambda c, p: c.drawPath(via([(X - .105, .68), (X + .105, .68), (X + .165, 1.90), (X - .165, 1.90)], True), p)); F.poe(fu, .115, 'redondo', .13, 'max'); tinta_(F, fu, C['vermelho'], .97, seed=4)
    for y0, y1, r_, c, a in ((1.90, 1.95, .20, C['ocre'], .115), (1.95, 2.09, .265, C['preto'], .135), (2.09, 2.13, .22, C['ocre'], .110), (2.13, 2.22, .30, C['azul'], .120), (2.22, 2.33, .40, C['creme'], .100)): m = F.mascara(lambda q, p: q.drawRoundRect(skia.Rect.MakeLTRB(X - r_, y0, X + r_, y1), .03 if r_ != .265 else .07, .03 if r_ != .265 else .07, p)); F.poe(m, a, 'redondo', (y1 - y0) * .5, 'max'); tinta_(F, m, c, .97, gasto=.2)
    m = F.mascara(lambda q, p: [mo.disco(q, p, X + (i - 1) * .245, 2.45, .105) for i in range(3)]); F.poe(m, .100, 'redondo', .04, 'max'); tinta_(F, m, C['vermelho'], .97, gasto=.2); m = F.mascara(lambda q, p: [mo.disco(q, p, X + (i - 1) * .245, 2.45, .060) for i in range(3)]); F.poe(m, .014, 'redondo', .02, 'soma'); tinta_(F, m, C['creme'], .97, gasto=.1)
    e = .80; cores = {'pescoco': (C['creme'], .9), 'escama': (C['azul'], .85), 'bico': (C['ocre'], .97), 'lingua': (C['vermelho'], .9), 'crista': (C['azul'], .9), 'olho': (C['preto'], .95), 'asa-p0': (C['azul'], .92), 'asa-p1': (C['creme'], .95), 'asa-p2': (C['vermelho'], .92), 'asa-c': (C['ocre'], .92), 'asa-d': (C['azul'], .9), 'asa-braco': (C['creme'], .95), 'aza': (C['azul'], .75), 'garra': (C['preto'], .9), '*': ('#ead7ae', .92)}
    pose = dict(ergue=40, pf=((40, 88, 70, 86), (22, 74, 58, 80)), ph=((92, -54, 76, 88), (74, -60, 70, 88)))
    for s, sd in ((-1, 3), (1, 8)):
        P = fg.molda(fg.felino(pose, 'grifo', 'alta', seed=sd, cauda=3, boca=.35, gordo=.92, olha=.05), F.px * e); y0 = P.y0 + (P.m.shape[0] - 1 - np.nonzero(P.m.any(1))[0][-1]) / P.px; frente = P.x0 + P.m.shape[1] / P.px
        if s > 0: P = fg.Peca(P.h[:, ::-1], P.m[:, ::-1], {k: v[:, ::-1] for k, v in P.tags.items()}, 0, P.y0, P.px); x = X + .33 - .0
        else: x = X - .33 - frente * e
        Q.por(P, x, .30 - y0 * e, e, .150, .012, cores)
    F.z = np.where((F.mascara(lambda c, p: c.drawPath(via(np.vstack([[(0, 0)], borda, [(w, 0)]]), True), p)) > .5), F.z, F.z); acaba(F, .75, .25, .08); return F


def faz_grifos():
    F = grifos(); u_ = uvde('grifos'); m = pano_(F, .012, .036, u_, lambda x: fronte(x), 5900); m2 = pano_(F, .030, .10, u_, lambda x: fronte(x), 1300); return dict(mapa=mapas(F, .012), ver=F.assa(), modelos={'relevo-porta': [m, m2]})


# ------------------------------ the bull's head, face to face; the shield; the disc ------------------------------
def cabeca_boi(F, x, y, e, ouro=False, cores=None, grosso=1.):
    """The bull seen from before: the long face, the broad brow with its star, wide eyes, the ears, the horns' great crescent, a ring in the muzzle. cores: other paints for its parts; grosso: how much thicker its horns."""
    D = lambda q: F.mascara(lambda c, p: (c.save(), c.translate(x, y), c.scale(e, e), q(c, p), c.restore())); esp = lambda P: np.vstack([P, np.array(P)[::-1] * [-1, 1]]); met = 1 if ouro else None; cor = dict(pelo='#7a2f22', chifre=C['creme'], focinho='#4a2a20', astro=C['creme'], olho=C['preto']) if not ouro else dict(pelo=C['ouro'], chifre=C['ouro'], focinho='#a8762c', astro=C['ouro'], olho=C['preto']); cor.update(cores or {})
    def pinta(m, c, asp=None):
        if ouro: F.pinta(m, c, 1, .36, 1)
        else: tinta_(F, m, c, .96, gasto=.2)
    m = D(lambda c, p: [c.drawPath(fita(np.array(curva([(s * .15, .30), (s * .42, .36), (s * .66, .52), (s * .68, .80), (s * .54, .98)], 12)), list(np.array([.075, .078, .066, .044, .008]) * grosso)), p) for s in (1, -1)]); F.poe(m, .050 * e * grosso ** .5, 'redondo', .06 * e, 'max'); pinta(m, cor['chifre'])
    m = D(lambda c, p: [c.drawPath(via(curva([(s * .20, .20), (s * .34, .28), (s * .56, .20), (s * .60, .08), (s * .42, .08), (s * .24, .10)], 8, True), True), p) for s in (1, -1)]); F.poe(m, .036 * e, 'cova', .06 * e, 'max'); pinta(m, cor['pelo'])
    rosto = esp(curva([(.0, .42), (.16, .40), (.27, .30), (.28, .12), (.21, -.08), (.165, -.30), (.205, -.44), (.19, -.60), (.10, -.68), (0, -.70)], 10)); m = D(lambda c, p: c.drawPath(via(rosto, True), p)); F.poe(m, .095 * e, 'redondo', .20 * e, 'max'); pinta(m, cor['pelo'])
    m = D(lambda c, p: mo.oval(c, p, 0, -.55, .20, .135)); F.poe(m, .030 * e, 'redondo', .10 * e, 'soma'); pinta(m, cor['focinho']); n = D(lambda c, p: [mo.oval(c, p, s * .105, -.53, .042, .030, s * .5) for s in (1, -1)]); F.cava(n, .030 * e, 'redondo', .03 * e); tinta_(F, n, C['preto'], .8, gasto=0); m = D(lambda c, p: c.drawPath(fita([(-.12, -.635), (0, -.625), (.12, -.635)], .012), p)); F.cava(m, .016 * e)
    # (the face's planes: the ridge down its middle, the hollow of the cheek, the bone over the eye; the eye small, at the side, almost all dark)
    m = D(lambda c, p: c.drawPath(fita(np.array(curva([(0, .30), (0, .05), (0, -.22), (0, -.44)], 10)), [.15, .125, .10, .09]), p)); F.poe(m, .022 * e, 'redondo', .10 * e, 'soma'); m = D(lambda c, p: [c.drawPath(fita(np.array(curva([(s * .205, .02), (s * .150, -.16), (s * .120, -.34)], 10)), [.040, .060, .030]), p) for s in (1, -1)]); F.cava(m, .018 * e, 'redondo', .045 * e)
    m = D(lambda c, p: [c.drawPath(fita(np.array(curva([(s * .085, .115), (s * .165, .190), (s * .262, .135), (s * .275, .06)], 10)), [.022, .040, .034, .014]), p) for s in (1, -1)]); F.poe(m, .034 * e, 'redondo', .030 * e, 'soma'); pinta(m, cor['pelo'])
    olho = lambda s, k: via(curva([(s * (.200 - .070 * k), .062), (s * .190, .062 + .044 * k), (s * (.205 + .050 * k), .072), (s * .205, .066 - .034 * k)], 8, True), True)
    m = D(lambda c, p: [c.drawPath(olho(s, 1.0), p) for s in (1, -1)]); F.poe(m, .020 * e, 'redondo', .03 * e, 'soma'); pinta(m, '#e6cfa4' if not ouro else C['ouro']); m = D(lambda c, p: [c.drawPath(olho(s, .78), p) for s in (1, -1)]); F.pinta(m, '#17110e', .97, .30, 0)
    m = D(lambda c, p: [c.drawPath(fita(np.array(curva([(s * .115, .035), (s * .20, .012), (s * .262, .045)], 8)), .012), p) for s in (1, -1)]); F.poe(m, .010 * e, 'redondo', .010 * e, 'soma')
    m = D(lambda c, p: mo.roseta(c, p, 0, .235, .082, 8, 0, None)); F.poe(m, .022 * e, 'redondo', .02 * e, 'soma'); pinta(m, cor['astro']); m = D(lambda c, p: [c.drawPath(mo.via(mo.espiral(-.195 + .078 * i, .372 + .022 * (1 - abs(i - 2.5) / 2.5), .040, .007, 1.2 + (i > 2) * 1.0, 1.35 * (1 if i < 3 else -1), 30)), mo.traca(p, .019)) for i in range(6)]); F.poe(m, .022 * e, 'redondo', .010 * e, 'soma'); pinta(m, cor['pelo'] if ouro else cor.get('crina', '#3a1a14'))


def boi():
    """The bull's head on its own, cut out — for the piers of the porch and between the windows."""
    s = 1.36; F = Folha(s, s, LUG['boi'][2] / s, 2, em_x=False, W=384, H=384, seed=43); F.c[:] = lin(hexa('#7a2f22')); cabeca_boi(F, s / 2, .66, .92); m = (F.z > .0015).astype(np.float32); acaba(F, .7, .3, 0); u_ = uvde('boi'); a = recorte(F, m, u_, .035, .010, .011, 1900, .010, borda=.03); return dict(mapa=mapas(F, .010), ver=F.assa(), modelos={'cabeca-boi': [a, recorte(F, m, u_, .035, .010, .02, 460, .010, borda=.03)]})


def escudo():
    """The great shield, in two lobes, its hide dappled, the seams sewn, the ridge down its middle."""
    w, h = 1.10, 1.604; F = Folha(w, h, 349, 2, em_x=False, W=384, H=560, seed=45); F.c[:] = lin(hexa(C['creme'])); X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py); x = w / 2; q = np.array(curva([(x, 1.56), (x + .27, 1.50), (x + .42, 1.24), (x + .36, .98), (x + .25, .82), (x + .38, .64), (x + .50, .40), (x + .38, .13), (x, .035)], 10)); q = np.vstack([q, (q[::-1] * [-1, 1] + [2 * x, 0])]); m = F.mascara(lambda c, p: c.drawPath(via(q, True), p)); F.poe(m, .120, 'redondo', .30, 'max')
    d = F.dist(m, teto=.2); n = ruido(F.ny, F.nx, .15 * F.px, 4, 3, False, False); man = np.clip((n - .10) * 14, 0, 1) * (d > .075); tinta_(F, man, '#6e2c20', .95, seed=3, gasto=.15); aro = m * (d < .066); F.z += aro * .010; tinta_(F, aro, C['azul'], .95, gasto=.3)
    pt = np.array([q[i] for i in range(0, len(q), 1)]); s_ = np.cumsum(np.r_[0, np.hypot(*np.diff(pt, axis=0).T)]); g = np.linspace(0, s_[-1], 44, endpoint=False); gx, gy = np.interp(g, s_, pt[:, 0]), np.interp(g, s_, pt[:, 1]); cx, cy = x, .8
    pn = [(a + (cx - a) * .078, b + ((1.20 if b > .82 else .42) - b) * .078) for a, b in zip(gx, gy)]; k = F.mascara(lambda c, p: [mo.disco(c, p, a, b, .016) for a, b in pn]); F.poe(k, .010, 'redondo', .012, 'soma'); tinta_(F, k, C['ocre'], 1, gasto=0)
    k = F.mascara(lambda c, p: mo.oval(c, p, x, .80, .050, .56)); F.poe(k, .040, 'redondo', .05, 'soma'); tinta_(F, k, C['vermelho'], .95, gasto=.3); k2 = F.mascara(lambda c, p: [mo.oval(c, p, x, .30 + i * .125, .040, .012) for i in range(9)]) * k; F.cava(k2, .008); tinta_(F, k2, C['creme'], .9); acaba(F, .55, .2, 0); u_ = uvde('escudo'); return dict(mapa=mapas(F, .02), ver=F.assa(), modelos={'escudo-oito': [recorte(F, m, u_, .015, .008, .016, 900, .02, borda=.03), recorte(F, m, u_, .015, .008, .03, 220, .02, borda=.03)]})


def medalha():
    """A disc of the house: spirals round a rosette (the pedestals, the parapets)."""
    s = .80; F = Folha(s, s, 270, 2, em_x=False, W=216, H=216, seed=47); reboco_(F, C['creme'], 3); D = lambda r: F.mascara(lambda c, p: mo.disco(c, p, .4, .4, r)); F.poe(D(.385), .05, 'redondo', .03, 'max'); tinta_(F, D(.385), C['vermelho'], .95); tinta_(F, D(.33), C['creme'], .97, gasto=.2); m = F.mascara(lambda c, p: [c.drawPath(via(mo.espiral(.4 + .235 * cos(a), .4 + .235 * sin(a), .085, .012, a + 2.2, -1.5)), mo.traca(p, .022)) for a in np.arange(8) * pi / 4]); F.poe(m, .010, 'redondo', .010, 'soma'); tinta_(F, m, C['azul'], .97, gasto=.2)
    tinta_(F, D(.135), C['vermelho'], .95, gasto=.1); m = F.mascara(lambda c, p: mo.roseta(c, p, .4, .4, .125, 10, 0, None)); F.poe(m, .016, 'redondo', .014, 'soma'); tinta_(F, m, C['creme'], .97, gasto=.1); m = D(.030); F.poe(m, .010, 'redondo', .02, 'soma'); tinta_(F, m, C['ocre'], 1, gasto=0); acaba(F, .6, .2, 0); u_ = uvde('medalha'); d = D(.385); return dict(mapa=mapas(F, .012), ver=F.assa(), modelos={'medalha': [recorte(F, d, u_, .010, .004, .014, 420, .012, borda=.02), recorte(F, d, u_, .010, .004, .03, 90, .012, borda=.02)]})


def laje():
    """The slab of the parapet: a hollow-sided altar between two bulls' horns, in low relief — 5.25 × 1.0 (its two ends alike)."""
    F = Folha(5.25, 1.0, 217, 2, em_x=False, W=1140, H=216, seed=49); gesso_(F, 11); n = 7; u = 5.25 / n; F.perfil([(0, .02), (.09, .02), (.09, 0), (.90, 0), (.90, .02), (1.0, .02)]); tinta_(F, F.faixa(.09, .90), C['azul'], .93, seed=4)
    ch = lambda c, p: [c.drawPath(via(np.vstack([[((i + .5) * u - .29, .12), ((i + .5) * u + .29, .12)], bez(((i + .5) * u + .30, .40), ((i + .5) * u + .31, .60), ((i + .5) * u + .33, .72), ((i + .5) * u + .315, .84), 8), bez(((i + .5) * u + .24, .70), ((i + .5) * u + .17, .42), ((i + .5) * u + .08, .33), ((i + .5) * u, .33), 8), bez(((i + .5) * u, .33), ((i + .5) * u - .08, .33), ((i + .5) * u - .17, .42), ((i + .5) * u - .24, .70), 8), bez(((i + .5) * u - .315, .84), ((i + .5) * u - .33, .72), ((i + .5) * u - .31, .60), ((i + .5) * u - .30, .40), 8)]), True), p) for i in range(n)]; m = F.mascara(ch); F.poe(m, .035, 'redondo', .03, 'max'); tinta_(F, m, C['creme'], .97, seed=5, gasto=.2)
    m = F.mascara(lambda c, p: [mo.roseta(c, p, (i + .5) * u, .60, .115, 8, .2, None) for i in range(n)]); F.poe(m, .022, 'redondo', .015, 'max'); tinta_(F, m, C['ocre'], .97, gasto=.1); tinta_(F, np.clip(F.faixa(0, .085) + F.faixa(.905, 1), 0, 1), C['vermelho'], .95); acaba(F, .6, .2, .08); return dict(mapa=F.assa(), murais={'laje-fora': (uvde('laje'), (5.25, 1.0)), 'laje-dois': ((lambda q: (q[0], q[1], q[0] + (q[2] - q[0]) * 2 / 7, q[3]))(uvde('laje')), (1.5, 1.0))})


# ------------------------------ the leaf of the great door ------------------------------
def porta():
    """1.2 × 4.2, the hinge at the left: planks behind; two stiles and four rails of red timber; above, the bull's head with the ring in its muzzle;
    in the long panels the running spirals and the shield of rosettes; bronze on the rails, nailed."""
    w, h = 1.2, 4.2; F = Folha(w, h, 243, 2, em_x=False, W=292, H=1024, seed=51); F.c[:] = lin(hexa('#4a2618')); F.r[:] = .62; X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py); g = ruido(F.ny, F.nx, .5 * F.px, 4, 4, False, False); v = np.sin(X * 260 + g * 10) * .5 + .5; F.c *= (.72 + .5 * v)[..., None]; F.z += .020 + v * .0012
    for i in range(1, 5): F.z -= np.exp(-((X - w * i / 5) / .006) ** 2) * .012
    R = lambda a, b, c_, d: F.mascara(lambda c, p: mo.ret(c, p, a, b, c_, d)); tr = [(.0, .24), (1.24, 1.42), (2.42, 2.60), (3.96, 4.2)]; q = np.clip(R(0, 0, .13, h) + R(w - .13, 0, w, h) + sum(R(0, a, w, b) for a, b in tr), 0, 1); F.poe(q, .042, 'chanfro', .012, 'max'); tinta_(F, q, C['vermelho'], .93, seed=5, gasto=.8)
    # the panels: a cream field in a black line, the figure on it
    for a, b in ((.24, 1.24), (1.42, 2.42), (2.60, 3.96)): m = R(.165, a + .035, w - .165, b - .035); F.poe(m, .026, 'chanfro', .006, 'max'); tinta_(F, m, C['azul'], .93, seed=7, gasto=.6); m2 = F.mascara(lambda c, p: c.drawRect(skia.Rect.MakeLTRB(.190, a + .060, w - .190, b - .060), mo.traca(p, .016))); F.poe(m2, .006, 'redondo', .008, 'soma'); tinta_(F, m2, C['creme'], .95)
    def bronze(m, asp=.36): n = ruido(F.ny, F.nx, .04 * F.px, 9, 4, False, False); F.pinta(m, '#c08a4a', 1, asp, 1); F.c *= (1 + (m > .5) * n * .28)[..., None]
    for a, b in tr: y = (a + b) / 2; m = R(.0, y - .058, w, y + .058); F.poe(m, .012, 'chanfro', .006, 'soma'); bronze(m); k = F.mascara(lambda c, p: [mo.disco(c, p, .06 + i * .12, y, .021) for i in range(10)]); F.poe(k, .014, 'redondo', .02, 'soma'); bronze(k, .30)
    for x in (.065, w - .065): k = F.mascara(lambda c, p: [mo.disco(c, p, x, .36 + i * .1475, .015) for i in range(25)]); F.poe(k, .011, 'redondo', .014, 'soma'); bronze(k, .30)
    # low: spirals climbing; middle: the great rosette in its wreath of spirals; high: the head of the bull, gilt bronze, the ring in its muzzle
    def esp(c, p, y0, y1, x, r, lw): 
        n = 3; u = (y1 - y0) / n
        for i in range(n):
            cy = y0 + (i + .5) * u
            for s in (1, -1): c.drawPath(via(mo.espiral(x + s * .165, cy, r, .012, pi / 2 + (0 if s > 0 else 0), s * 1.75)), mo.traca(p, lw)); 
            c.drawPath(via([(x - .02, cy - u / 2), (x - .02, cy + u / 2)]), mo.traca(p, lw * .8)); c.drawPath(via([(x + .02, cy - u / 2), (x + .02, cy + u / 2)]), mo.traca(p, lw * .8))
    m = F.mascara(lambda c, p: esp(c, p, .335, 1.145, w / 2, .125, .026)); F.poe(m, .015, 'redondo', .012, 'soma'); tinta_(F, m, C['creme'], .97, gasto=.2)
    cy = 1.92; m = F.mascara(lambda c, p: mo.disco(c, p, w / 2, cy, .355)); F.poe(m, .024, 'redondo', .05, 'soma'); tinta_(F, m, C['vermelho'], .95, gasto=.4); m = F.mascara(lambda c, p: mo.roseta(c, p, w / 2, cy, .315, 12, 0, None)); F.poe(m, .022, 'redondo', .03, 'soma'); bronze(m); m = F.mascara(lambda c, p: mo.disco(c, p, w / 2, cy, .080)); F.poe(m, .028, 'redondo', .07, 'soma'); bronze(m, .28)
    z = F.z.copy(); F.z[:] = 0; cabeca_boi(F, w / 2, 3.27, .60, True); F.z = np.where(F.z > .001, z + F.z * .85, z); an = F.mascara(lambda c, p: c.drawCircle(w / 2, 2.815, .105, mo.traca(p, .034))); F.poe(an, .034, 'redondo', .017, 'soma'); bronze(an, .28); acaba(F, .75, .3, 0); return F


def faz_porta(): F = porta(); u_ = uvde('porta'); return dict(mapa=mapas(F, .010), ver=F.assa(), modelos={'porta-folha': [pano_(F, .010, .030, u_, None, 2900, meio=False), pano_(F, .02, .10, u_, None, 560, meio=False)]})


# ------------------------------ the horns of stone ------------------------------
def chifres():
    """The horns that crown the roofs: 1.2 wide, 1.0 high, .34 thick, cut from one block; solid, its foot flat. In the gypsum's own picture."""
    from forma import RBox, Custom, u
    out = np.array([(0, 0), (.30, 0), (.50, 0), (.52, .10), (.535, .34), (.565, .60), (.60, .82), (.605, .96), (.585, 1.0), (.555, .985), (.50, .84), (.42, .62), (.30, .46), (.16, .385), (0, .365)]); q = np.array(curva(out[2:], 6)); poly = np.vstack([[(0, 0)], q])
    def d2(X, Y):
        P = np.stack([np.abs(X), Y], 1); A = poly; B = np.roll(poly, -1, 0); D = np.full(len(P), 9.); s = np.zeros(len(P), int)
        for a, b in zip(A, B):
            e = b - a; w = P - a; t = np.clip((w @ e) / max(e @ e, 1e-12), 0, 1); 
            if not (abs(a[0]) < 1e-9 and abs(b[0]) < 1e-9): D = np.minimum(D, np.hypot(*(w - t[:, None] * e).T))
            c = ((a[1] <= P[:, 1]) != (b[1] <= P[:, 1])); x = a[0] + (P[:, 1] - a[1]) * e[0] / (e[1] if abs(e[1]) > 1e-12 else 1e-12); s += c & (P[:, 0] < x)
        return np.where(s % 2 == 1, -D, D)
    def sd(Q): a = d2(Q[:, 0], Q[:, 1]) + .022; b = np.abs(Q[:, 2]) - np.interp(Q[:, 1], [0, .4, 1.], [.17, .155, .085]) + .022; return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - .022
    m = f.barro([u(Custom(sd, ((-.65, -.02, -.20), (.65, 1.04, .20))), 0)], .012, coarse=2)
    def leve(tri): q = f.fecha_normais(f.decima(m, tri, uv=False), 48); T = q.tri(); N = q.N; k = np.abs(N[:, 2]) > .55; k2 = np.abs(N[:, 0]) > np.abs(N[:, 1]); V = q.V; U = np.where(k[:, None], V[:, :2], np.where(k2[:, None], V[:, [2, 1]], V[:, [0, 2]])) / 1.6; return V, N, U, T
    return dict(modelos={'chifres': [leve(760), leve(150)]}, set='gesso-fora')


# ------------------------------ the winged bull ------------------------------
def touro():
    import classico_touro as ct, tinta as t
    from tinta import Tela
    h = float(os.environ.get('PASSO', .0095)); tela = int(os.environ.get('TELA', 2048)); m = ct.molda(h); print('  barro', len(m.F), flush=True); leve = f.decima(m, 11600, uv=True, angulo=60); pc = [f.Peca('touro', m, leve, gaiola=.030, id=1)]; f.empacota(pc, tela, 4); M_ = f.grava(pc, tela, tuple(m.A), ao=14, ao_longe=1.2, ao_perto=.06)
    pickle.dump((pc, M_, f.lods(pc, None, .16)), open(os.path.join(DIR, 'touro.assado'), 'wb')); return pinta_touro()


def pinta_touro():
    """Gypsum gone to old ivory; the colour whole in the hollows and thin on what the wind rubs."""
    import classico_touro as ct, tinta as t
    from tinta import Tela
    pc, M_, lods = pickle.load(open(os.path.join(DIR, 'touro.assado'), 'rb')); T = Tela(M_, 300); P = T.P; ps = t.passo; ru = {}; n = lambda e, s=0, o=3: ru[(e, s, o)] if (e, s, o) in ru else ru.setdefault((e, s, o), t.ruido(P, e, s, o)); X, Y, Z = P[..., 0], P[..., 1], P[..., 2]
    base = lin(hexa('#d9c9ab')) * (1 + (n(.35, 3, 4)[..., None] - .5) * .34); v = ps(.030, .0, np.abs(n(.42, 9, 5) - .5)); base = t.mist(base, lin(hexa('#a98f70')), v * .45); T.poe((base, .50 + .12 * (n(.05, 4) - .5), 0., n(.02, 5) * .0006))
    g = lambda k: np.clip(k * (.70 + .62 * n(.13, 6, 4) + .5 * T.fundo), 0, .97); tin = lambda M, c, k=.9, r=.66: T.poe((lin(hexa(c)) * (1 + (n(.05, 4)[..., None] - .5) * .24), r, 0., 0.), np.clip(M, 0, 1) * g(k)); asa, fila, num = T['asa'], T['fila'], np.round(T['num'])
    corpo = np.clip(1 - asa - T['rosto'] - T['barba'] - T['cabelo'] - T['coroa'] - T['laje'] - T['miolo'], 0, 1); tin(corpo, '#c98f62', .14); tin(corpo * ps(.52, .30, Y), '#a8653f', .30); borda = ps(.62, .86, np.abs(T['ac'])) + ps(.05, .02, T['bs'])
    for k, cs in ((0, (C['azul'], '#e9dcbe', C['vermelho'])), (1, ('#e9dcbe', C['ocre'], '#e9dcbe')), (2, (C['azul'], C['vermelho'], C['azul'])), (3, (C['ocre'],) * 3)):
        for i, c in enumerate(cs): tin(asa * (np.abs(fila - k) < .5) * (np.abs(num - i) < .5), c, .95)
    tin(asa * np.clip(borda, 0, 1), '#efe3c8', .72); tin(asa * ps(.10, .05, np.abs(T['ac'])), '#efe3c8', .6)
    tin(T['cacho'], '#2c5a78', .93); tin(T['cacho'] * ps(.55, .9, T['ch']), '#7fa6b4', .45); tin(T['barba'], '#26394a', .95); tin(T['barba'] * ps(.6, .95, T['hb']), '#5d7f92', .4); tin(T['cabelo'], '#26394a', .95); tin(T['cabelo'] * ps(.6, .95, T['hc']), '#5d7f92', .4); tin(T['tufo'], '#26394a', .9)
    ro = T['rosto'] * (1 - T['barba']); tin(ro, '#d09a72', .42, .58); O, e = ct.O, ct.E_; ex, ey = (np.abs(X) - .092 * e) / e, (Y - O[1] - .050 * e) / e; el = np.hypot(ex / .055, (ey + .002) / np.where(ey > -.002, .0205, .0185)); fr = ro * (Z > O[2] + .10); T.poe((lin(hexa('#efe6d2')) * np.ones_like(P), .30, 0., 0.), fr * ps(1.02, .92, el)); ir = np.hypot(ex, ey - .003); T.poe((lin(hexa('#1a1414')) * np.ones_like(P), .16, 0., 0.), fr * ps(.0245, .0225, ir) * ps(1.02, .92, el))
    kohl = ps(1.62, 1.44, el) * ps(.92, 1.03, el); sob = ps(.0165, .0125, np.abs(ey - np.interp(ex, [-.10, -.02, .05, .115], [.050, .070, .080, .062]))) * ps(-.095, -.088, ex) * ps(.120, .108, ex); T.poe((lin(hexa('#1d2028')) * np.ones_like(P), .45, 0., 0.), fr * np.clip(kohl + sob, 0, 1) * .93); tin(fr * (np.abs(X) < .085 * e) * ps(.030, .022, np.abs(Y - O[1] + .127 * e)), '#8c3f2e', .8)
    co = T['coroa'] * (1 - T['chifre']); tin(co, '#efe3c8', .95); tin(co * ps(2.945, 2.950, Y) * ps(3.045, 3.040, Y), C['vermelho'], .97); tin(T['rosa'], '#efe3c8', 1.2); tin(T['plu'] > .35, C['azul'], .95); tin(co * ps(2.84, 2.83, Y), C['azul'], .9); tin(T['orelha'], '#d09a72', .4); tin(T['casco'], '#2a2320', .95, .5); tin(T['miolo'], '#7a5a48', .55); tin(T['laje'], '#7d7061', .75); tin(T['laje'] * ps(.030, .036, Y) * ps(.090, .084, Y), C['vermelho'], .9)
    T.poe(t.ouro(T, tom=(1.0, .66, .26), rug=.36, falha=.05), np.maximum.reduce([T['chifre'], T['fri'], T['brinco']]) * ps(.35, .42, np.maximum.reduce([T['chifre'], T['fri'], T['brinco']])))
    T.suja('#4a3524', .8, .15, longe=.55); T.gasta(.45, 1.25); ch = ps(.5, .78, n(.09, 9, 4)); T.cor = T.cor * (1 - .14 * ch * (1 - T.met if hasattr(T, 'met') else 1))[..., None]; a, nn, o = T.fim(); return dict(mapa=[a, nn, o], modelos={'estatua-touro': lods})


def clareia_touro():
    """The same colours on the finished pictures (no field of the clay in memory): the flesh back to stone, the slab and the core lighter, the
    red line of the slab's top."""
    from PIL import Image
    d = pickle.load(open(os.path.join(DIR, 'touro.pkl'), 'rb')); a, nn, o = d['mapa']; a = np.array(a, np.float32); g = np.clip(a, 0, 1); mx = g.max(-1); s = 1 - g.min(-1) / np.maximum(mx, 1e-4); q = lambda x, y, v: np.clip((v - x) / (y - x), 0, 1)
    # (hue by the channels' order: red over green over blue, the green a good part of the red — neither the red paint's nor the ochre's)
    gr = g[..., 1] / np.maximum(mx, 1e-4); br = g[..., 2] / np.maximum(mx, 1e-4)
    ref = g[1450, 400]; rg, rb = ref[1] / ref[0], ref[2] / ref[0]; carne = q(.16, .07, np.abs(gr - rg)) * q(.17, .08, np.abs(br - rb)) * (g[..., 0] >= g[..., 1]) * q(.10, .18, mx); lum = g @ np.array([.3, .59, .11], np.float32); lr = float(ref @ np.array([.3, .59, .11]))
    met = np.asarray(o)[..., 2]; carne = carne * q(.30, .10, met if met.max() <= 1.5 else met / 255)  # (the gold keeps its own)
    novo = np.array(hexa('#d8bc98'), np.float32)[:3] * np.clip(lum / lr, .25, 1.35)[..., None] ** 1.15; a = a + (novo - a) * (carne * .80)[..., None]
    # (the slab's and the core's own places in the picture: the hair has greys of its own)
    onde = np.zeros(mx.shape, np.float32)
    for x0, y0, x1, y1 in ((0, 465, 402, 678), (400, 466, 614, 872), (612, 596, 1016, 651), (330, 672, 402, 892), (0, 716, 172, 968), (828, 696, 1003, 968), (268, 150, 443, 224), (722, 268, 877, 324), (468, 400, 622, 472)): onde[y0 * 2:y1 * 2, x0 * 2:x1 * 2] = 1
    pedra = onde * q(.62, .45, s) * q(.17, .24, mx) * q(.66, .54, mx) * (g[..., 0] >= g[..., 2] * .98); a = a * (1 + (np.array([1.62, 1.54, 1.46], np.float32) - 1) * pedra[..., None]); d['mapa'] = [np.clip(a, 0, .92), nn, o]
    return d


FAZ = dict(faixas=faixas, reboco=reboco, pedra=pedra, gesso=gesso, grifos=faz_grifos, porta=faz_porta, boi=boi, escudo=escudo, medalha=medalha, laje=laje, chifres=chifres, touro=touro)
NOME = dict(grifos='grifos', porta='porta', boi='boi', escudo='escudo', medalha='medalha', laje='laje')


def meia(m):
    """The same pictures at half the size (painted at twice what is kept)."""
    r = []
    for k, i in enumerate(m):
        i = np.asarray(i, np.float32); i = (i[::2, ::2] + i[1::2, ::2] + i[::2, 1::2] + i[1::2, 1::2]) / 4; r.append(i / np.maximum(np.linalg.norm(i, axis=-1, keepdims=True), 1e-6) if k == 1 else i)
    r[2][..., 2] = np.where(r[2][..., 2] > .5, 1., 0.); return r


def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ if os.path.exists(os.path.join(DIR, k + '.pkl'))}; A = np.zeros((H, W, 3), np.float32) + .5; N = np.zeros((H, W, 3), np.float32) + [0, 0, 1]; O = np.zeros((H, W, 3), np.float32) + [1, .7, 0]
    for k, n in NOME.items():
        if k in d: x, y, w, h = LUG[n]; g = np.s_[y:y + h, x:x + w]; A[g], N[g], O[g] = d[k]['mapa']
    P.tex('fora', *leves(A, N, O), heroi=True, q=dict(a=60, n=33, o=26), leve=True)
    for k, q in d.items():
        for n, l in q.get('modelos', {}).items(): P.modelo({'escudo-oito': 'escudo-fora'}.get(n, n), q.get('set', 'touro-alado' if k == 'touro' else 'fora'), l)  # (one name, one piece in a people's files: the hall has its own bull and its own shield, L-2577)
        for n, (uv, m) in q.get('murais', {}).items(): P.mural(n, 'fora', uv, m)
    if 'faixas' in d:
        P.tex('faixa-fora', *leves(*d['faixas']['mapa']), heroi=True, q=dict(a=68, n=40, o=28), leve=True)
        for n, (a, b, h) in d['faixas']['trims'].items(): P.trim(n, 'faixa-fora', (a, b), h, L)
    for n, q, m in (('reboco', dict(a=92, n=82, o=60), (2.4, 2.4)), ('pedra', dict(a=62, n=30, o=26), (3.2, 1.5)), ('gesso', dict(a=90, n=78, o=60), (1.6, 1.6))):
        if n in d: P.tex(n + '-fora', *leves(*d[n]['mapa']), q=q, leve=True); P.tile(n + '-fora', n + '-fora', m)
    if 'touro' in d: m = d['touro']['mapa']; P.tex('touro-alado', *leves(*m, .9, 1.6), heroi=True, q=dict(a=36, n=20, o=16), leve=True)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); leva = '--grava' in sys.argv or '--pesa' in sys.argv
    if '--tinta' in sys.argv: FAZ['touro'] = pinta_touro
    if '--clareia' in sys.argv: FAZ['touro'] = clareia_touro
    for nome in args or ([] if leva else list(FAZ)):
        t0 = time.time(); d = FAZ[nome](); pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb')); print('%s: %.0f s' % (nome, time.time() - t0), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True)
        if nome == 'touro': import ver as w; w.folha(os.path.join(DIR, 'touro-ver.png'), d['modelos']['estatua-touro'][0], *d['mapa'], legenda='touro', vistas=((0, 3, 1), (40, 6, 1), (90, 4, 1), (200, 12, 1)), perto=[((0, 2.6, .7), 1.3, 10, 0), ((.4, 2.0, -.2), 2.2, 70, 5), ((0, 1.6, .7), 1.8, 25, 5), ((0, 2.8, .6), 1.1, 60, 12)])
        elif 'mapa' in d: ver(d.get('ver') or d['mapa'], os.path.join(DIR, nome + '.png'))
    if leva: P = Pacote('classico'); monta(P); P.grava(sufixo='-3', pasta=None if '--grava' in sys.argv else DIR)
