# nordico_pano_plano: the soft things of the northern halls — the ship's sail that hangs behind the high seat (madder and undyed wool in
# cloths a foot wide, tarred ropes crossed over it), the red blanket of banded wool (twill, madder with
# woad, weld and undyed bands) and the fur (locks laid one way, one over another; pale: the recipe tints it, bear or wolf).
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/nordico_pano_plano.py [name…] [--pesa | --grava]     (→ js/nobre-nordico-5.js; see oficina.banca)
import os, sys
import numpy as np, skia
from math import pi, sin, cos
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import motivos as mo
from relevo import Folha, hexa, lin, ruido, borra
from oficina import Oficina
from cores import NORDICO as C
of = Oficina('nordico', pedra=C['pedra'], fundo=C['vermelho'], ouro='#e0b45e', aspero=.36, volta=4.2)


def la(P):
    """The blanket: across it the bands, its threads each of a tone of its own, a diamond twill raised in it, two bands of lozenges."""
    l, n = 1.2, 512; F = Folha(l, l, n / l, 2, True, True, '#8e3022', .93, 71, W=n, H=n); r = np.random.default_rng(72)
    for y, h, c in [(.0, .05, '#2c4462'), (.05, .014, '#d8c7a0'), (.064, .02, '#c08f34'), (.084, .014, '#d8c7a0'), (.098, .05, '#2c4462'), (.36, .012, '#d8c7a0'), (.40, .012, '#c08f34'), (.60, .11, '#2a2220'), (.585, .013, '#c08f34'), (.712, .013, '#c08f34'), (.92, .012, '#c08f34'), (.96, .012, '#d8c7a0')]: F.pinta(F.faixa(y, y + h), c)
    def los(c, p):
        for i in range(12): x = (i + .5) * l / 12; q = skia.Path(); q.moveTo(x - .042, .655); q.lineTo(x, .697); q.lineTo(x + .042, .655); q.lineTo(x, .613); q.close(); c.drawPath(q, p)
    def miolo(c, p):
        for i in range(12): x = (i + .5) * l / 12; q = skia.Path(); q.moveTo(x - .018, .655); q.lineTo(x, .673); q.lineTo(x + .018, .655); q.lineTo(x, .637); q.close(); c.drawPath(q, p)
    F.pinta(F.mascara(los), '#a23a26'); F.pinta(F.mascara(miolo), '#d8c7a0')
    ny, nx = F.z.shape; yy, xx = np.mgrid[0:ny, 0:nx]; k = nx / 192; losa = np.abs(((xx / k) % 32) - 16) + np.abs(((yy / k) % 32) - 16); tw = np.sin(losa * pi / 2.) * .5 + .5; fio = np.repeat(r.standard_normal((int(np.ceil(ny / 4)), 1)), 4, 0)[:ny] * .06 + r.standard_normal((1, nx)) * .02
    F.c *= (1 + fio + (tw - .5) * .22 + ruido(ny, nx, .3 * F.px, 73, 3) * .10)[..., None]; F.c = np.clip(F.c, 0, 1).astype(np.float32); F.z = (F.z + tw * .0011 + ruido(ny, nx, .25 * F.px, 74, 3) * .004).astype(np.float32); F.r[:] = .93; P.tile('la', 'la', (l, l)); return F.assa(ao=.6, raios=(.004, .012))


def pele(P):
    """The fur: ten coats of locks, all falling down the picture, each a little to its side; the undercoat dark between them, their tips pale."""
    l, n = 1.2, 512; F = Folha(l, l, n / l, 3, True, True, '#4a3d31', .92, 81, W=n, H=n); r = np.random.default_rng(82); CO = [hexa(q) for q in ('#a8957c', '#92806a', '#b8a78e', '#7f6d59', '#9d8a70', '#c4b49c')]
    gira = ruido(64, 64, 24, 84, 3) * .55
    for cam in range(9):
        J = []
        for _ in range(560):
            o = r.uniform(0, l, 2); a = -pi / 2 + gira[int(o[1] / l * 64) % 64, int(o[0] / l * 64) % 64] + r.normal(0, .13); Lh = r.uniform(.09, .17); d = np.array([cos(a), sin(a)]); q = np.array([-d[1], d[0]]); cu = r.normal(0, .16) * Lh; co = CO[int(r.integers(0, 6))] * r.uniform(.84, 1.06)
            for j in range(4): e = (j - 1.5) * r.uniform(.0025, .0055); J.append((mo.bez(o + q * e * 1.6, o + q * e * 1.4 + d * Lh * .33 + q * cu * .4, o + q * e * .8 + d * Lh * .7 + q * cu, o + d * Lh * r.uniform(.9, 1.1) + q * (cu * 1.25 + e * .1), 12), r.uniform(.0030, .0050), np.clip(co * r.uniform(.92, 1.08), 0, 1)))
        def cor(c, p):
            for Q, w_, co in J: p.setColor(skia.Color(*(int(v * 255) for v in co))); c.drawPath(mo.fita(Q, [w_ * .5, w_, w_ * .8, w_ * .12], (0, 0)), p)
        A = F.mascara(cor, cor=True); m = A[..., 3]; som = np.clip(borra(m, .006 * F.px, True, True) * 1.4, 0, 1) * (1 - m); F.c *= (1 - som * .22)[..., None]; F.c += (lin(A[..., :3]) - F.c) * m[..., None] * .92; F.c *= .955 + .012 * cam; F.z = F.z * (1 - m * .3) + m * .0016 + .0010 * borra(m, .003 * F.px, True, True)
    F.c *= (1 + ruido(F.ny, F.nx, .35 * F.px, 83, 3) * .22)[..., None]; F.c = np.clip(F.c, 0, 1).astype(np.float32); F.r[:] = .9; P.tile('pele', 'pele', (l, l)); return F.assa()


def vela(P):
    """The sail: eight cloths, madder and undyed, sewn edge to edge; the ropes that keep a woollen sail whole crossed over it, stitched at each meeting; smoke and salt in it."""
    l, n = 2.4, 1024; F = Folha(l, l, n / l, 2, True, True, '#cdbb98', .93, 91, W=n, H=n); r = np.random.default_rng(92); w = l / 8
    ny, nx = F.z.shape; yy, xx = np.mgrid[0:ny, 0:nx] / F.px
    for i in range(4): F.pinta(F.mascara(lambda c, p, i=i: c.drawRect(skia.Rect.MakeLTRB(w * 2 * i, -.1, w * (2 * i + 1), l + .1), p)), ['#8a2c1d', '#7f2719', '#913222', '#84291b'][i])
    d = np.abs((xx / w + .5) % 1 - .5) * w; F.z += (.0022 * np.exp(-(d / .008) ** 2)).astype(np.float32); F.c *= (1 - .30 * np.exp(-((d - .010) / .003) ** 2))[..., None]
    for s_ in (-1, 1):
        q = ((xx + s_ * yy) / (w * 4) + .5) % 1 - .5; e = np.abs(q) * w * 4 * .7071; m = np.clip((.0095 - e) * F.px * .7, 0, 1); t = .5 + .5 * np.sin((xx - s_ * yy) * 2 * pi * 40 + q * 120)
        F.c *= (1 - .38 * np.exp(-((e - .011) / .008) ** 2) * (1 - m))[..., None]; F.c += (lin(hexa('#6b4a2c')) * (.55 + .6 * t)[..., None] - F.c) * m[..., None]; F.z += (m * np.sqrt(np.clip(1 - (e / .0095) ** 2, 0, 1)) * .008 * (.8 + .2 * t)).astype(np.float32)
    fio = np.repeat(np.repeat(r.standard_normal((ny // 6 + 1, nx // 6 + 1)), 6, 0), 6, 1)[:ny, :nx]; tw = np.sin((xx + yy) * 2 * pi * 64)
    F.c *= (1 + fio * .035 + tw * .05 + ruido(ny, nx, .5 * F.px, 93, 4) * .16)[..., None]; F.c = np.clip(F.c, 0, 1).astype(np.float32); F.z = (F.z + tw * .0004 + ruido(ny, nx, .4 * F.px, 94, 3) * .010).astype(np.float32); F.r[:] = .92; P.tile('vela', 'vela', (l, l)); return F.assa(ao=.6)


FAZ = {'vela': vela, 'la': la, 'pele': pele}
GUARDA = {'vela': dict(a=('webp', 78), n=('jpeg', 88), o=('webp', 34, 2)), 'la': dict(a=('webp', 78), n=('jpeg', 74), o=('webp', 34, 2)), 'pele': dict(a=('webp', 74), n=('jpeg', 74), o=('webp', 34, 2))}   # (threads and hairs: their relief in JPEG, as the rushes')
if __name__ == '__main__': of.banca(FAZ, GUARDA, '-5')
