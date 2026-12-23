"""As texturas pequenas dos efeitos, feitas por código (nada baixado):
     py.sh arte/efeitos/faz.py
   graos.webp  8 x 4 grãos de 128: o que voa (faísca, fumaça, pétala, pluma, cinza, ouro…); rgb: a tinta (na fumaça, a normal), alfa: a forma
   ruido.webp  256 x 256 que se repete: vermelho fbm, verde fbm torcido em cristas, azul células
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

AQUI = os.path.dirname(os.path.abspath(__file__))
rs = np.random.RandomState(7)


def perlin(n, cel, r):
    """ruído de gradiente que se repete em n, com cel células de lado"""
    a = r.rand(cel, cel) * 2 * np.pi
    gx, gy = np.cos(a), np.sin(a)
    t = (np.arange(n) + .5) * cel / n
    X, Y = np.meshgrid(t, t)
    x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int)
    fx, fy = X - x0, Y - y0
    s = lambda v: v * v * v * (v * (v * 6 - 15) + 10)
    def g(ix, iy, dx, dy):
        return gx[iy % cel, ix % cel] * dx + gy[iy % cel, ix % cel] * dy
    a00, a10 = g(x0, y0, fx, fy), g(x0 + 1, y0, fx - 1, fy)
    a01, a11 = g(x0, y0 + 1, fx, fy - 1), g(x0 + 1, y0 + 1, fx - 1, fy - 1)
    u, v = s(fx), s(fy)
    return (a00 * (1 - u) + a10 * u) * (1 - v) + (a01 * (1 - u) + a11 * u) * v


def fbm(n, cel, oit, r, cristas=False, ganho=.5):
    o, amp, tot = 0, 1, 0
    for _ in range(oit):
        p = perlin(n, cel, r) * 1.5
        if cristas:
            p = 1 - np.abs(p) * 2
        o = o + p * amp
        tot += amp
        amp *= ganho
        cel *= 2
    return o / tot


def norma(a, p=.3):
    lo, hi = np.percentile(a, p), np.percentile(a, 100 - p)
    return np.clip((a - lo) / (hi - lo), 0, 1)


def celulas(n, k, r):
    pts = r.rand(k, 2) * n
    Y, X = np.mgrid[0:n, 0:n] + .5
    d = np.full((n, n), 1e9)
    for px, py in pts:
        dx = np.abs(X - px); dx = np.minimum(dx, n - dx)
        dy = np.abs(Y - py); dy = np.minimum(dy, n - dy)
        d = np.minimum(d, np.hypot(dx, dy))
    return d


def ruido():
    n = 256
    img = np.dstack([norma(fbm(n, 4, 6, rs)), norma(fbm(n, 4, 5, rs, True)), norma(celulas(n, 60, rs), 0)])
    Image.fromarray((img * 255 + .5).astype(np.uint8)).save(os.path.join(AQUI, 'ruido.webp'), quality=90, method=6)


# ---------------------------------------------------------------- os grãos
C = 128
SS = 3
M = C * SS
YY, XX = np.mgrid[0:M, 0:M]
U = (XX + .5) / M * 2 - 1
V = -((YY + .5) / M * 2 - 1)          # para cima
R = np.hypot(U, V)
TH = np.arctan2(V, U)


def liso(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def borda(d, l=.03):
    """a forma de uma distância com sinal (dentro < 0)"""
    return 1 - liso(-l, l, d)


def nz(cel, oit=4, **k):
    return fbm(M, cel, oit, rs, **k)


def tinta(l, a, tom=(1, 1, 1)):
    l = np.clip(l, 0, 1)
    return np.dstack([l * tom[0], l * tom[1], l * tom[2], np.clip(a, 0, 1)])


def normais(h, forca):
    gy, gx = np.gradient(h)
    nx, ny = -gx * forca, gy * forca
    k = 1 / np.sqrt(nx * nx + ny * ny + 1)
    return nx * k * .5 + .5, ny * k * .5 + .5


def fumaca(sem, dens=1.0, cel=3):
    n1, n2 = nz(cel, 5), nz(cel, 5)
    r = np.hypot(U + n1 * .35, V + n2 * .35)
    puf = np.zeros_like(R)
    for i in range(9):                                  # bolas que se juntam: o volume
        a, q = rs.rand() * 6.28, rs.rand() * .42
        cx, cy, rr = np.cos(a) * q, np.sin(a) * q, .26 + rs.rand() * .2
        d = np.hypot(U + n1 * .22 - cx, V + n2 * .22 - cy) / rr
        puf = np.maximum(puf, np.sqrt(np.clip(1 - d * d, 0, 1)) * rr * 2.2)
    puf = ndi.gaussian_filter(puf, M * .012)
    nx, ny = normais(puf * M * .3 + nz(8, 4) * 5, 1.0)
    a = (1 - liso(.25, .92, r)) * (.55 + .45 * norma(nz(5, 5))) * dens
    return np.dstack([nx, ny, norma(puf + nz(7) * .2), np.clip(a, 0, 1)])


def folha(larg, ponta=1.6, nerv=.5, curva=0.0, dente=0.0, tom=(1, 1, 1), talo=True):
    """uma folha de pé: de V -0,92 a 0,92; larg: a meia largura"""
    v = (V + .92) / 1.84
    u = U - curva * np.sin(np.clip(v, 0, 1) * np.pi) - (.02 * np.sin(v * 9))
    perfil = larg * np.sin(np.clip(v, 0, 1) ** (.72 if ponta > 1 else 1) * np.pi) ** (1 / ponta if ponta < 1 else 1)
    if dente:
        perfil = perfil * (1 + dente * np.abs(np.sin(v * 24)))
    d = np.abs(u) - perfil
    a = borda(d, .02) * (v > 0) * (v < 1)
    veia = np.exp(-(u / .022) ** 2) * .5 + np.exp(-((np.abs(np.sin((v * 7.5 - np.abs(u) * 3.2) * np.pi))) / .13) ** 2) * .22
    lado = .78 + .2 * liso(-.02, .02, u)
    l = lado * (.86 + .14 * nz(6)) - nerv * veia * .35 + .15 * np.exp(-((d + .05) / .03) ** 2)
    return tinta(l, a, tom)


def petala(larg, entalhe=0.0, tom=(1, 1, 1), estria=.12):
    v = (V + .85) / 1.65
    pv = np.clip(v, 0, 1)
    perfil = larg * np.sqrt(np.clip(pv, 0, 1)) * np.sqrt(np.clip(1 - pv ** 4.5, 0, 1))
    topo = 1 - entalhe * np.exp(-(U / .16) ** 2)
    d = np.maximum(np.abs(U + .05 * np.sin(v * 5)) - perfil, (v - topo) * .8)
    a = borda(d, .025) * (v > .0)
    l = .72 + .3 * pv - estria * np.abs(np.sin((U / (perfil + .08)) * 9)) * (1 - pv * .6) + .1 * nz(4)
    l = l + .12 * np.exp(-((d + .05) / .04) ** 2)
    return tinta(l, a, tom)


def pluma():
    v = (V + .95) / 1.9
    eixo = U - .16 * (v - .5) ** 2 * 2 + .06
    perfil = .3 * np.sin(np.clip((v - .14) / .86, 0, 1) ** .8 * np.pi) ** .7
    barb = np.sin((v * 34 - np.abs(eixo) * 26 + nz(5) * 2.0)) * .5 + .5
    corte = nz(9, 3)
    d = np.abs(eixo) - perfil * (1 - .25 * (corte > .28))
    a = borda(d, .035) * (.75 + .25 * barb) * (v < 1)
    raque = np.exp(-(eixo / (.018 + .012 * (1 - v))) ** 2) * (v > 0) * (v < .98)
    a = np.maximum(a, raque)
    l = .62 + .28 * barb - .1 * (eixo > 0) + raque * .4
    return tinta(l, a)


def poligono(pts, l=.02):
    d = np.full((M, M), -9.0)
    n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        ex, ey = x1 - x0, y1 - y0
        k = np.hypot(ex, ey)
        d = np.maximum(d, ((U - x0) * ey - (V - y0) * ex) / k)
    return d


def lasca(n, sem):
    r = np.random.RandomState(sem)
    an = np.sort((np.arange(n) + r.rand(n) * .75) / n * 2 * np.pi)
    pts = [(np.cos(t) * q, np.sin(t) * q) for t, q in zip(an, .5 + r.rand(n) * .4)]
    d = poligono(pts) + nz(8) * .05
    a = borda(d, .02)
    # facetas: o máximo de uns planos
    h = np.min([(U * np.cos(t) + V * np.sin(t)) * (.4 + .5 * r.rand()) + .5 + r.rand() * .2 for t in r.rand(5) * 6.28], axis=0)
    gy, gx = np.gradient(ndi.gaussian_filter(h, 1.5))
    lz = np.clip(.62 + (gx * .7 - gy * .9) * M * .35, .25, 1)
    return tinta(lz * (.88 + .3 * nz(12)), a)


def ouro_folha(sem):
    r = np.random.RandomState(sem)
    d = R - (.62 + .22 * np.sin(TH * 3 + r.rand() * 6) * r.rand() + .2 * nz(4)) + .12 * nz(10)
    a = borda(d, .02)
    amas = nz(5, 4, cristas=True)
    return tinta(.45 + .75 * norma(amas) ** 1.6, a)


def floco():
    a = np.zeros_like(R)
    for i in range(3):
        t = i * np.pi / 3
        x, y = U * np.cos(t) + V * np.sin(t), -U * np.sin(t) + V * np.cos(t)
        a = np.maximum(a, np.exp(-(y / .035) ** 2) * (1 - liso(.75, .9, np.abs(x))))
        for q, m in ((.36, .26), (.58, .2)):
            for s in (1, -1):
                for s2 in (1, -1):
                    X, Y = s * x - q, s2 * y
                    al, pe = X * .5 + Y * .866, -X * .866 + Y * .5
                    a = np.maximum(a, np.exp(-(pe / .03) ** 2) * (al > 0) * (1 - liso(m * .8, m, al)))
    return tinta(np.ones_like(R), np.maximum(a, np.exp(-(R / .16) ** 2)) * .95 + .25 * np.exp(-(R / .5) ** 2))


def cempasuchil():
    a, l = np.zeros_like(R), np.zeros_like(R)
    for an, (n, rr) in enumerate(((13, .88), (11, .7), (9, .52), (7, .34), (5, .2))):
        ond = .5 + .5 * np.cos((TH + an * .37) * n)
        rb = rr * (.82 + .18 * ond ** .5)
        m = borda(R - rb, .02)
        s = .55 + .1 * an + .32 * ond * (R / rr) ** 2 - .28 * np.exp(-((ond) / .1) ** 2)
        l = l * (1 - m) + s * m
        a = np.maximum(a, m)
    return tinta(l * 1.05, a)


def tinta_mancha():
    r = R + .32 * nz(4, 4) + .08 * nz(12, 3)
    a = borda(r - .5, .05)
    for i in range(9):
        t, q = rs.rand() * 6.28, .6 + rs.rand() * .28
        a = np.maximum(a, borda(np.hypot(U - np.cos(t) * q, V - np.sin(t) * q) - .02 - rs.rand() * .06, .02))
    return tinta(.8 + .2 * nz(6), a)


def cunha():
    """a marca da cana no barro: uma cunha com a sua luz"""
    d = np.maximum(np.maximum(-(V - .62) * -1, -V * .28 + np.abs(U) * 1.0 - .19), -V - .85)
    d = np.minimum(d, np.maximum(np.abs(U) - .34 * np.clip((V - .22) / .4, 0, 1), np.maximum(V - .66, .2 - V)))
    a = borda(d, .03)
    return tinta(.7 + .3 * (U < 0) - .2 * np.exp(-(U / .05) ** 2), a)


def gota():
    v = np.clip((V + .8) / 1.6, 0, 1)
    perfil = .42 * np.sqrt(np.clip(v * (1 - v), 0, 1)) * 2 * (1 - v * .72)
    d = np.abs(U) - perfil
    a = borda(d, .03) * (np.abs(V) < .8)
    l = .45 + .55 * np.exp(-((U + .1) ** 2 + (V + .35) ** 2) / .02) + .35 * np.exp(-((d + .06) / .04) ** 2)
    return tinta(l, a * (.55 + .45 * l))


def bolha():
    a = np.exp(-((R - .8) / .05) ** 2) * .9 + .12 * (R < .8) + np.exp(-((U + .35) ** 2 + (V - .4) ** 2) / .012) * .9
    return tinta(np.ones_like(R), a)


def estrela():
    ex = lambda a, b: np.exp(-np.abs(a) / .16) * np.exp(-(b / .022) ** 2)
    a = ex(U, V) + ex(V, U) + .45 * ex((U + V) * .9, (U - V) * .9) + .45 * ex((U - V) * .9, (U + V) * .9) + np.exp(-(R / .1) ** 2)
    a = a * (1 - liso(.7, 1, R))
    return tinta(np.ones_like(R), a)


def brasa():
    r = R + .25 * nz(5, 4)
    a = np.clip(np.exp(-(r / .42) ** 4), 0, 1) * (1 - liso(.75, .98, R))
    return tinta(.55 + .9 * norma(nz(7, 4)) * np.exp(-(R / .5) ** 2), a)


def cinza(sem):
    r = np.random.RandomState(sem)
    d = np.hypot(U * (1 + r.rand() * .7), V) - .6 + .55 * nz(4, 5) + .1
    a = borda(d, .03) * (.6 + .4 * norma(nz(9)))
    return tinta(.35 + .65 * norma(nz(7, 4)), a)


def asa():
    """a sombra de um pássaro de asas abertas (longe)"""
    x = np.abs(U)
    linha = .22 * np.sin(np.clip(x, 0, 1) * 2.6) - .05
    esp = .13 * (1 - x) ** .7 * (1 + .5 * (np.sin(x * 26) > .3) * (x > .45))
    d = np.maximum(np.abs(V - linha) - esp, x - .94)
    corpo = np.hypot(U / .1, (V + .05) / .32) - 1
    return tinta(np.ones_like(R) * .9, np.maximum(borda(d, .03), borda(corpo * .15, .02)))


def graos():
    G = [
        tinta(np.ones_like(R), np.clip(np.exp(-(R / .42) ** 2) - np.exp(-(1 / .42) ** 2), 0, 1)),                                # 0 brilho
        tinta(np.ones_like(R), (np.exp(-(R / .16) ** 2) + .35 * np.exp(-(R / .4) ** 2)) * (1 - liso(.8, 1, R))),                 # 1 faísca
        estrela(), brasa(),                                                                                                     # 2 3
        fumaca(1), fumaca(2), fumaca(3, 1.0, 4), fumaca(4, .8, 6),                                                             # 4 5 6 7 (poeira)
        petala(.62, .12, (1, .96, .95)), petala(.46, 0, (1, .97, .96)), folha(.3), folha(.15, nerv=.3, curva=.12),               # 8 rosa 9 estreita 10 louro 11 oliveira
        pluma(), floco(), gota(), bolha(),                                                                                     # 12 13 14 15
        cinza(3), cinza(5), ouro_folha(2), ouro_folha(9),                                                                      # 16 17 cinza 18 19 folha de ouro
        lasca(5, 4), lasca(7, 11), lasca(4, 21), petala(.34, 0, (.97, .97, 1), .05),                                           # 20 21 22 lascas 23 lótus
        cempasuchil(), tinta_mancha(), cunha(), asa(),                                                                         # 24 25 26 27
        folha(.42, dente=.08, nerv=.9), petala(.8, .3, (1, .97, .92)), lasca(3, 33), ouro_folha(14),                            # 28 parra 29 larga 30 caco 31 ouro
    ]
    folha_ = np.zeros((4 * C, 8 * C, 4))
    for i, g in enumerate(G):
        # a tinta espalhada para fora da forma: sem halo escuro na borda
        a = g[..., 3]
        rgb = g[..., :3]
        w = np.clip(a, 1e-4, 1)
        den = ndi.gaussian_filter(w, SS * 3)
        esp = np.dstack([ndi.gaussian_filter(rgb[..., k] * w, SS * 3) / den for k in range(3)])
        m = np.clip(a * 4, 0, 1)[..., None]
        rgb = np.clip(rgb * m + esp * (1 - m), 0, 1)
        g = np.dstack([rgb, a])
        g = g.reshape(C, SS, C, SS, 4).mean((1, 3))
        g[[0, -1], :, 3] = 0; g[:, [0, -1], 3] = 0
        y, x = divmod(i, 8)
        folha_[y * C:(y + 1) * C, x * C:(x + 1) * C] = g
    im = Image.fromarray((np.clip(folha_, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
    im.save(os.path.join(AQUI, 'graos.webp'), quality=88, method=6, exact=True, alpha_quality=92)
    ver = Image.new('RGB', im.size, (70, 50, 40)); ver.paste(im, (0, 0), im)
    return ver


if __name__ == '__main__':
    ruido()
    v = graos()
    if os.environ.get('VER'):
        v.save(os.environ['VER'])
    print([(f, os.path.getsize(os.path.join(AQUI, f))) for f in ('ruido.webp', 'graos.webp')])
