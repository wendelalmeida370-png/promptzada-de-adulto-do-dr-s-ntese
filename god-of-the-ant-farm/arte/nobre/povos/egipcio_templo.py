# egipcio_templo: what the house of the god wears and the palace does not (planos/vitrine.md): two offerings in great sunk relief cut
# straight into the white courses of its towers — the king with the censer before the ibis god of the reckoning moon, the king with the
# tall jar before the lioness of the noon —, the winged sun in gilt bronze, the obelisks of rose granite, the white stone itself.
#   VENV/bin/python arte/nobre/povos/egipcio_templo.py [what …] [--pesa | --grava]
# what: bloco ibis leoa sol obelisco (all by default); --grava writes js/nobre-egipcio-5.js. The drawing hand is egipcio_fora.py's.
# A scene's ground IS the wall's own tile (one seed, one pattern): laid at the tile's scale over it, no edge is seen.
import copy, os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import egipcio_fora as ef
from egipcio_fora import (f, mo, nd, np, Folha, Pacote, ruido, lin, hexa, ver, mapas, pano_, recorte, longe, leves, vidro, deita, tom, tinge, doura, Risco, corpo, braco, bracadeira, olho, signos,
                          bez, cur, via, fita, P_, S_, TRONCO, AZUL, GESSO, VERM, TURQ, OCRE, VERDE, PRETO, OURO)
DIR = os.path.join(os.path.dirname(ef.DIR), 'templo'); PEDRA, TX, TY = '#e6dcc4', 3.0, 1.5


# ------------------------------ the white stone: three courses of half a metre, 3 × 1.5 m round and round ------------------------------
def pedra():
    F = Folha(TX, TY, 341, 2, em_x=True, em_y=True, W=1024, H=512, seed=33, cor=PEDRA, asp=.74); X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py); r = np.random.default_rng(12); cor = np.ones_like(F.z)
    n = ruido(F.ny, F.nx, .30 * F.px, 3, 5, True, True); g = ruido(F.ny, F.nx, .018 * F.px, 8, 3, True, True); veio = ruido(F.ny // 4, F.nx, .05 * F.px, 11, 3, True, True); veio = np.repeat(veio, 4, 0)[:F.ny]; F.c *= (1 + n * .07 + g * .045 + veio * .035)[..., None]; F.r += n * .04 + g * .04; F.z += g * .0007
    for j in range(3):
        xs = np.array([(0, 1.15, 2.05), (.50, 1.60, 2.42), (.24, .98, 2.14)][j]); y0 = j * .5
        for a, b in zip(xs, np.append(xs[1:], xs[0] + TX)): q = (X - a) % TX; L = b - a; d = np.minimum(np.minimum(q, L - q), np.minimum(Y - y0, y0 + .5 - Y)); m = (q < L) & (Y >= y0) & (Y < y0 + .5); F.z = np.where(m, F.z + np.interp(d, [0, .003, .008, .022], [-.0075, -.005, -.0008, 0]), F.z).astype(np.float32); cor = np.where(m, 1 + r.uniform(-.055, .035), cor); F.c = np.where(m[..., None], F.c * (1 + r.uniform(-.012, .012, 3)), F.c).astype(np.float32)
    F.c *= cor[..., None]; fu = F.fundos(.008); F.c *= (1 - .42 * fu)[..., None] * (1 - fu[..., None] * [0, .05, .14]); return F
def bloco(): F = pedra(); return dict(mapa=F.assa())


def chao(F):
    """The sheet's ground: the tile of the wall, point for point."""
    B = pedra(); y = (F.h - (np.arange(F.ny) + .5) / F.py) % TY; x = ((np.arange(F.nx) + .5) / F.px) % TX; Y, X = np.meshgrid(B.ny - y * B.py - .5, x * B.px - .5, indexing='ij'); s = B.px / F.px * .5
    def le(a): a = nd.gaussian_filter(a, s, mode='wrap'); return nd.map_coordinates(a, [Y, X], order=1, mode='grid-wrap')
    F.z = le(B.z).astype(np.float32); F.r = le(B.r).astype(np.float32); F.c = np.stack([le(B.c[..., i]) for i in range(3)], -1).astype(np.float32); return F


# ------------------------------ those who stand and sit in them ------------------------------
PELE = '#a2502f'
def punho(R, x, y, pele=PELE, a=1.02): R.poe(P_(cur(np.add([(-.42, -.30), (.35, -.32), (.62, 0), (.52, .42), (-.1, .48), (-.46, .2)], (x, y)), 6, True)), pele, a, .25); R.risca([[(x + .05, y - .16 + k * .2), (x + .56, y - .06 + k * .2)] for k in range(3)], .05, None, '#6d2f1c', .06)


def rosto(R, coroa):
    """The king's head: the face from the side, the eye from the front, his crown with its cobra."""
    for k in (0, 1): R.poe(P_(np.concatenate([bez((-1.1, 17.6), (-1.9, 17.2), (-1.8 - k * .5, 15.6), (-2.3 - k * .55, 14.2 + k * .5), 14), bez((-1.95 - k * .55, 14.0 + k * .5), (-1.45 - k * .4, 15.4), (-1.5, 16.8), (-.9, 17.2), 14)])), (VERM, GESSO)[k], .50, .12)
    if coroa == 'dupla':  # (the tall white crown in the red one, its curl)
        R.poe(P_(np.concatenate([bez((-1.15, 18.2), (-1.6, 19.6), (-1.75, 21.4), (-2.05, 22.7), 12), bez((-1.35, 22.75), (-1.15, 21.6), (-.9, 20.6), (.2, 20.0), 12), bez((.9, 19.9), (1.3, 19.7), (1.35, 19), (1.15, 18.3), 8)])), VERM, .98, .35)
        R.poe(P_(np.concatenate([bez((-1.0, 19.6), (-1.05, 21.2), (-.65, 22.4), (-.35, 23.2), 14), bez((-.35, 23.2), (-.35, 23.95), (.40, 23.95), (.36, 23.2), 10), bez((.36, 23.2), (.85, 22.2), (1.05, 20.9), (1.12, 19.5), 14)])), GESSO, 1.20, .75); R.poe(lambda c, p: c.drawPath(fita(np.concatenate([bez((-.2, 20.1), (.8, 20.9), (1.5, 21.8), (2.05, 21.7), 12), bez((2.05, 21.7), (2.4, 21.5), (2.2, 21.05), (1.9, 21.25), 8)[1:]]), [.16, .16, .12]), p), OURO, 1.3, .08, ouro=True)
    R.poe(P_(cur([(1.02, 19.1), (1.12, 18.55), (1.10, 18.30), (1.34, 17.95), (1.62, 17.62), (1.52, 17.46), (1.24, 17.42), (1.42, 17.25), (1.36, 17.10), (1.40, 16.95), (1.20, 16.82), (1.20, 16.55), (.95, 16.38), (.35, 16.55), (-.65, 16.7), (-.95, 17.4), (-1.0, 18.6), (-.6, 19.4)], 5, True)), PELE, .95, .55)
    R.poe(P_(np.concatenate([bez((.82, 16.55), (1.0, 16.0), (1.05, 15.5), (1.35, 14.9), 10), bez((1.80, 14.95), (1.6, 15.5), (1.5, 16.1), (1.22, 16.5), 10)])), AZUL, 1.0, .15)
    if coroa == 'azul':
        c = R.poe(P_(cur([(1.16, 18.62), (1.28, 19.3), (1.15, 20.3), (.45, 21.55), (-.35, 21.95), (-1.25, 21.55), (-1.75, 20.55), (-1.55, 19.7), (-1.25, 18.9), (-1.15, 17.5), (-.80, 17.3), (-.55, 17.7), (-.62, 18.25), (-.2, 18.55), (.4, 18.5)], 6, True)), AZUL, 1.15, .7)
        for j in range(8):
            for i in range(8): x, y = -1.6 + i * .42 + .21 * (j % 2), 18.95 + j * .37; R.poe(lambda q, p, x=x, y=y: mo.disco(q, p, x, y, .085), OCRE, 1.28, .08, c, conta=False)
    else: R.poe(P_(cur([(1.18, 18.35), (1.32, 19.2), (1.18, 19.95), (.3, 19.75), (-.9, 19.85), (-1.45, 19.6), (-1.35, 18.6), (-1.1, 17.4), (-.72, 17.4), (-.6, 18.2), (.2, 18.45)], 6, True)), VERM, 1.24, .45)
    R.poe(P_([(1.20, 18.45), (1.30, 18.80), (-.6, 18.55), (-1.22, 18.75), (-1.2, 18.4), (-.6, 18.2)]), OURO, 1.32, .12, ouro=True)
    R.poe(P_(np.concatenate([bez((1.15, 18.6), (1.75, 18.7), (1.7, 19.4), (1.35, 19.55), 10), bez((1.45, 19.95), (2.1, 19.7), (2.05, 18.6), (1.2, 18.35), 10)])), OURO, 1.36, .1, ouro=True)
    olho(R); R.poe(lambda q, p: mo.oval(q, p, -.45, 17.85, .24, .42, .15), PELE, 1.30, .15); R.risca([bez((-.55, 18.1), (-.2, 18.1), (-.25, 17.7), (-.45, 17.6), 8)], .06, None, '#6d2f1c', .06); R.risca([[(1.08, 17.22), (1.40, 17.24)], bez((1.22, 17.62), (1.3, 17.5), (1.42, 17.5), (1.5, 17.52), 6)], .06, None, '#5e2416', .07)


def rei(R, traz):
    """The king who offers: incense on a long golden arm, or the tall jar of cool water."""
    q0, q1 = ((5.7, 15.5), (5.3, 12.8)) if traz == 'incenso' else ((6.5, 15.1), (6.2, 12.7))
    m = R.poe(lambda c, p: c.drawPath(braco((2.75, 15.45), (4.3, 13.6), q0), p), PELE, .40, .5); d = np.subtract(q0, (4.3, 13.6)); bracadeira(R, m, np.subtract(q0, d * .42), np.subtract(q0, d * .22)); punho(R, q0[0] + .25, q0[1] + .1, a=.62)
    corpo(R, PELE, GESSO, AZUL, (TURQ, AZUL, VERDE), (AZUL, TURQ, VERM))
    if traz == 'incenso':
        R.poe(lambda c, p: c.drawPath(fita(bez((4.2, 12.65), (5.4, 12.8), (6.5, 13.0), (7.7, 13.4), 20), [.30, .34, .34, .30, .22]), p), OURO, .80, .16, ouro=True); R.poe(P_(cur([(3.6, 12.85), (4.25, 12.95), (4.4, 12.6), (4.15, 12.35), (3.65, 12.3), (3.25, 12.55)], 6, True)), OURO, .86, .2, ouro=True)  # (its foot a falcon's head)
        R.poe(P_(cur([(7.35, 13.45), (8.85, 13.62), (8.65, 13.12), (8.2, 12.88), (7.75, 12.88), (7.42, 13.1)], 6, True)), OURO, .95, .25, ouro=True); R.poe(P_(cur([(7.7, 13.55), (7.75, 14.05), (8.0, 14.7), (8.2, 14.1), (8.45, 13.65)], 6, True)), VERM, .9, .2)
        for k, (x, L) in enumerate(((7.75, 3.4), (8.05, 4.6), (8.35, 2.8))): R.poe(lambda c, p, x=x, L=L, k=k: c.drawPath(fita([(x + .26 * np.sin(t * 5 + k * 2) * (.4 + t), 14.9 + t * L) for t in np.linspace(0, 1, 30)], [.10, .16, .14, .05]), p), '#9fb3b4', .30, .08)  # (the smoke)
        for k in range(4): R.poe(lambda c, p, k=k: mo.disco(c, p, 6.55 + k * .34, 15.5 - .20 * k * k * .5, .13), VERM, .5, .1)  # (the grains his other hand throws)
    else:
        x, y = 7.35, 12.6; R.poe(P_(np.concatenate([bez((x - .42, y), (x - .55, y + .6), (x - .95, y + 1.6), (x - .85, y + 2.6), 14), bez((x - .85, y + 2.6), (x - .75, y + 3.2), (x - .30, y + 3.3), (x - .30, y + 3.9), 10), bez((x + .30, y + 3.9), (x + .30, y + 3.3), (x + .75, y + 3.2), (x + .85, y + 2.6), 10), bez((x + .85, y + 2.6), (x + .95, y + 1.6), (x + .55, y + .6), (x + .42, y), 14)])), TURQ, .72, .5)
        for a, b, cor, au in ((2.45, 2.75, VERM, 0), (1.25, 1.55, AZUL, 0), (3.8, 4.1, OURO, 1), (-.12, .12, OURO, 1)): w = .98 if 1 < a < 3 else .52; R.poe(P_([(x - w, y + a), (x + w, y + a), (x + w * .97, y + b), (x - w * .97, y + b)]), cor, .92, .1, ouro=bool(au))
        R.risca([bez((x - .8 + i * .32, y + 1.65), (x - .8 + i * .32, y + 2.0), (x - .75 + i * .3, y + 2.2), (x - .75 + i * .3, y + 2.4), 6) for i in range(6)], .08, None, OCRE, .06); R.poe(lambda c, p: mo.lotus(c, p, x, y + 4.0, 1.5, 0, 1), AZUL, .8, .2); R.poe(lambda c, p: mo.lotus(c, p, x, y + 4.0, 1.5, 0, 0), GESSO, .86, .15)
    o = (-2.7, 15.45); c1 = (.4, 12.9); m = R.poe(lambda c, p: c.drawPath(braco(o, c1, q1), p), PELE, .98, .5); d = np.subtract(q1, c1); bracadeira(R, m, np.subtract(q1, d * .26), np.subtract(q1, d * .15)); bracadeira(R, m, (-1.9, 14.75), (-1.4, 14.35), 1.5); punho(R, q1[0] + .2, q1[1] + .05, a=1.08); rosto(R, 'azul' if traz == 'incenso' else 'dupla')


def trono(R):
    """A block with the cloth of the feathers on it, a lotus and a papyrus tied, a low back with a folded cloth."""
    R.poe(P_([(-2.75, 0), (2.35, 0), (2.35, 4.75), (-2.35, 4.75), (-2.35, 6.3), (-2.95, 6.35), (-2.95, 0)]), GESSO, .34, .12); c = R.poe(P_([(-2.62, .32), (2.05, .32), (2.05, 4.42), (-2.62, 4.42)]), AZUL, .38, .08)
    for j in range(7):
        for i in range(9): x, y = -2.55 + i * .56 + .28 * (j % 2), .55 + j * .60; R.poe(lambda q, p, x=x, y=y: mo.oval(q, p, x, y, .24, .33), (TURQ, VERM, VERDE, OCRE)[(i + j * 2) % 4], .44, .16, c, conta=False)
    k = R.poe(P_([(-2.62, .32), (-.55, .32), (-.55, 2.35), (-2.62, 2.35)]), OCRE, .46, .08, conta=False)
    for s in (-1, 1): R.poe(lambda q, p, s=s: q.drawPath(fita(bez((-1.58 + s * .05, .45), (-1.58 + s * .15, 1.3), (-1.58 + s * .7, 1.1), (-1.58 + s * .72, 2.0), 12), [.12, .12, .34]), p), (VERDE, AZUL)[s > 0], .54, .1, k, conta=False)
    R.poe(P_([(-1.68, .4), (-1.48, .4), (-1.48, 2.2), (-1.68, 2.2)]), VERM, .56, .08, k, conta=False); R.poe(P_([(-2.45, 4.75), (2.25, 4.75), (2.30, 5.05), (-2.45, 5.05)]), VERM, .42, .1)


def senta(R, deusa, pele, saia, faixa, peito, colar):
    """A god upon it: the knees square, the feet together on the plinth, one hand on the staff, the other with the sign of life. (R2: the trunk, a belt's height lower than one who stands.)"""
    trono(R); R2 = copy.copy(R); R2.y = R.y - 5.15 * R.u; X = 6.15
    m = R2.poe(lambda c, p: c.drawPath(braco((2.75, 15.45), (4.0, 13.0), (X - .3, 13.7)), p), pele, .40, .5); bracadeira(R2, m, (X - 1.3, 13.35), (X - .85, 13.5))
    for dx in (1.05, 0):  # (the feet and the shins)
        pe = np.add([(3.0, 5.3), (2.95, 3.4), (2.72, 1.5), (2.62, .9), (2.55, .25), (2.75, 0), (5.7, 0), (5.85, .22), (5.2, .55), (4.5, .95), (4.1, 1.4), (4.25, 3.0), (4.75, 5.3)], (dx * .55, 0)); R.poe(S_(pe), pele, .50 + .08 * (dx == 0), .6); R.risca([[(2.7 + dx * .55, .28), (5.6 + dx * .55, .10)]], .14, cor=OURO, fundo=.05)
    if deusa: pano = [(-1.7, 4.95), (-1.75, 6.3), (-.9, 7.0), (1.2, 7.05), (3.6, 6.85), (5.0, 6.45), (5.35, 5.6), (5.2, 3.8), (5.05, 1.55), (2.85, 1.45), (2.85, 3.4), (2.75, 4.7), (1.0, 4.9)]
    else: pano = [(-1.7, 4.95), (-1.75, 6.3), (-.9, 7.0), (1.2, 7.05), (3.6, 6.85), (5.0, 6.40), (5.25, 5.5), (5.05, 4.3), (3.2, 4.15), (2.75, 4.7), (1.0, 4.9)]
    m = R.poe(P_(cur(pano, 6, True)), saia, .74, .8)
    if deusa:
        R.risca([bez((-.8, 5.4 + i * .28), (2 + i * .1, 5.3 + i * .24), (3.2 + i * .30, 5.4 + i * .18), (3.05 + i * .38, 1.5), 14) for i in range(6)], .08, m, OCRE, .06); R.poe(P_([(2.6, 1.45), (5.3, 1.5), (5.3, 2.0), (2.6, 1.95)]), OURO, .82, .1, m, ouro=True, conta=False)
    else: R.risca([bez((-1.1, 5.2 + i * .30), (1.4, 5.2 + i * .27), (3.0, 5.3 + i * .22), (4.9, 4.4 + i * .36), 14) for i in range(6)], .07, m, '#b9a98a', .07); R.poe(P_([(2.8, 6.95), (3.9, 6.75), (4.6, 4.2), (3.3, 4.15)]), faixa, .84, .12, m, conta=False); [R.poe(P_([(2.6, y), (5, y), (5, y - .16), (2.6, y - .16)]), OCRE, .90, .06, m, conta=False) for y in (4.6, 5.2, 5.8)]
    haste = lambda: R.poe(P_([(X - .13, .1), (X + .13, .1), (X + .13, 14.5), (X - .13, 14.5)]), OCRE, .82, .12)  # (the staff: a papyrus for her, for him the forked one with a beast's head)
    if deusa: R.poe(P_(np.add([(-.12, 0), (-.32, .5), (-.95, 1.6), (-.5, 1.82), (0, 1.88), (.5, 1.82), (.95, 1.6), (.32, .5), (.12, 0)], (X, 14.1))), VERDE, .82, .25); R.risca([[(X + k * .05, 14.3), (X + k * .24, 15.8)] for k in range(-3, 4)], .06, None, OCRE, .05)
    else: R.poe(P_(np.concatenate([bez((X - .13, 13.8), (X - .1, 14.6), (X + .1, 14.9), (X + .9, 14.6), 10), bez((X + 1.0, 14.95), (X + .4, 15.35), (X + .2, 15.5), (X - .1, 16.2), 10), [(X - .35, 16.1), (X - .22, 15.2), (X - .4, 14.6)]])), OCRE, .82, .12)
    haste()
    t = R2.poe(P_(cur(TRONCO, 5, True)), pele if not deusa else saia, .70, .9)
    if deusa: q = R2.poe(P_(cur([(.9, 13.2), (2.1, 13.1), (2.45, 13.7), (1.9, 14.4), (.9, 14.4)], 6, True)), saia, .78, .5); [R2.poe(P_(np.add([(-.24, 13.6), (.24, 13.6), (.34, 16.4), (-.34, 16.4)], (s * .95, 0))), GESSO, .80, .12, t, conta=False) for s in (-1, 1)]
    else:
        c = R2.poe(P_([(-1.3, 11), (1.3, 11), (1.75, 13.4), (1.55, 14.5), (.9, 14.7), (-1.0, 14.7), (-1.9, 14.3), (-1.6, 13.4)]), peito[0], .80, .5, t)
        for j in range(9):
            for i in range(9): x, y = -1.85 + i * .44 + .22 * (j % 2), 11.55 + j * .37; R2.poe(lambda q, p, x=x, y=y: mo.oval(q, p, x, y, .20, .30), peito[1 + (i + j) % 2], .90, .16, c, conta=False)
        for s in (-1, 1): R2.poe(P_(np.add([(-.16, 14.5), (.16, 14.5), (.16, 16.4), (-.16, 16.4)], (s * 1.05, 0))), peito[1], .86, .12, t, conta=False)
    b = R2.poe(P_([(-1.36, 11.0), (1.30, 11.0), (1.33, 11.75), (-1.38, 11.75)]), faixa, .95, .2); R2.risca([[(-1.3 + i * .32, 11.05), (-1.3 + i * .32, 11.7)] for i in range(9)], .08, b, OCRE, .05)
    for r, cor, au in ((2.75, colar[0], 0), (2.36, OURO, 1), (2.16, colar[1], 0), (1.76, GESSO, 0), (1.62, colar[2], 0), (1.18, OURO, 1)): R2.poe(lambda q, p, r=r: mo.oval(q, p, -.05, 16.75, r * 1.02, r * .92), cor, .90 + (2.75 - r) * .05, .16, t, ouro=bool(au), conta=False)
    R2.risca([[(-.05 + np.cos(a) * 2.2, 16.75 + np.sin(a) * 2.0), (-.05 + np.cos(a) * 2.72, 16.75 + np.sin(a) * 2.48)] for a in np.linspace(-np.pi + .1, -.1, 26)], .07, t, OURO, .06)
    punho(R2, X - .05, 13.75, pele); m = R2.poe(lambda c, p: c.drawPath(braco((-2.75, 15.4), (-2.2, 12.5), (2.4, 12.35)), p), pele, 1.02, .5); bracadeira(R2, m, (1.0, 12.35), (1.5, 12.35)); bracadeira(R2, m, (-2.75, 14.2), (-2.55, 13.6), 1.5)
    R2.poe(lambda c, p: mo.oval(c, mo.traca(p, .26), 3.35, 13.0, .32, .52), OURO, 1.04, .12, ouro=True); R2.poe(P_([(3.21, 12.5), (3.49, 12.5), (3.60, 10.7), (3.10, 10.7)]), OURO, 1.04, .12, ouro=True); R2.poe(P_([(2.55, 12.50), (4.15, 12.50), (4.15, 12.16), (2.55, 12.16)]), OURO, 1.05, .12, ouro=True); punho(R2, 2.75, 12.35, pele, 1.14); return R2


def peruca(R, cor=AZUL):
    w = R.poe(P_(cur([(.4, 19.35), (-.5, 19.45), (-1.3, 18.9), (-1.6, 17.8), (-1.75, 16.2), (-1.9, 14.7), (-.75, 14.6), (-.5, 16.2), (.35, 16.4), (.55, 15.6), (.35, 14.5), (1.35, 14.45), (1.4, 16.0), (1.05, 17.2)], 6, True)), cor, 1.10, .5); R.risca([bez((.3 - i * .28, 19.4 - i * .06), (-.5 - i * .2, 18.6), (-1.0 - i * .1, 17), (-.85 - i * .13, 14.6), 12) for i in range(8)] + [bez((.62 + i * .2, 17), (.6 + i * .2, 16.2), (.5 + i * .22, 15.4), (.5 + i * .22, 14.5), 8) for i in range(4)], .09, w, OCRE, .06)


def ibis(R):
    peruca(R); R.poe(P_(np.concatenate([bez((.95, 18.9), (2.3, 18.9), (3.6, 17.9), (3.95, 15.9), 18), bez((3.80, 15.85), (3.2, 17.2), (2.2, 17.9), (1.0, 17.75), 18)])), PRETO, 1.10, .22); R.risca([bez((1.1, 18.3), (2.3, 18.35), (3.3, 17.4), (3.85, 16.0), 14)], .07, None, '#6f6a60', .07)
    h = R.poe(P_(cur([(-.2, 19.2), (.5, 19.35), (1.05, 19.05), (1.45, 18.55), (1.40, 18.0), (1.05, 17.6), (.75, 17.0), (.35, 16.3), (-.45, 16.4), (-.65, 17.2), (-.75, 18.4)], 6, True)), GESSO, 1.2, .5); R.poe(P_(cur([(.95, 18.95), (1.45, 18.6), (1.42, 17.95), (1.02, 17.68), (.75, 18.2)], 6, True)), PRETO, 1.26, .2, h, conta=False)
    for r, cor, a in ((.34, PRETO, 1.30), (.24, OURO, 1.34), (.12, PRETO, 1.36)): R.poe(lambda c, p, r=r: mo.disco(c, p, .60, 18.42, r), cor, a, .06, ouro=cor == OURO, conta=False)
    R.risca([bez((-.5, 17.6 - i * .32), (-.1, 17.4 - i * .32), (.3, 17.4 - i * .32), (.6, 17.5 - i * .32), 8) for i in range(4)], .07, h, '#8d8877', .06)
    R.poe(P_(np.concatenate([bez((-2.15, 21.3), (-1.9, 19.35), (1.7, 19.35), (1.95, 21.3), 20), bez((1.70, 21.3), (1.3, 20.05), (-1.5, 20.05), (-1.9, 21.3), 20)])), OURO, 1.15, .15, ouro=True); R.poe(lambda c, p: mo.disco(c, p, -.1, 21.25, 1.30), OURO, 1.12, .8, ouro=True)  # (the moon in its crescent)


def leoa(R):
    pele = '#c08a44'; peruca(R, '#3a5d8f'); m = R.poe(P_(cur([(-1.0, 19.0), (-.2, 19.5), (.55, 19.3), (.95, 18.75), (1.35, 18.55), (1.95, 18.25), (2.22, 17.95), (2.15, 17.6), (1.95, 17.40), (2.0, 17.15), (1.75, 16.85), (1.2, 16.75), (.7, 16.3), (.1, 15.7), (-.9, 15.9), (-1.35, 17.2), (-1.35, 18.4)], 6, True)), pele, 1.2, .6)
    R.risca([bez((-.35 - i * .26, 18.9 - i * .05), (-.6 - i * .22, 18.0), (-.35 - i * .22, 16.9), (.15 - i * .24, 16.0), 12) for i in range(4)], .10, m, '#7a4a1f', .10); R.poe(P_(cur([(-.75, 18.9), (-.95, 19.65), (-.55, 20.0), (-.10, 19.75), (.0, 19.1)], 6, True)), pele, 1.26, .2); R.poe(P_(cur([(-.65, 19.1), (-.75, 19.55), (-.5, 19.72), (-.25, 19.5), (-.2, 19.1)], 6, True)), '#8c5a2c', 1.24, .1, conta=False)
    R.poe(P_(cur([(1.92, 18.25), (2.26, 17.98), (2.15, 17.72), (1.88, 17.80)], 6, True)), PRETO, 1.28, .1, conta=False); R.risca([bez((2.05, 17.70), (1.9, 17.42), (1.6, 17.30), (1.2, 17.42), 10), bez((1.55, 17.9), (1.3, 17.75), (1.2, 17.5), (1.35, 17.2), 8)], .09, None, '#5e3414', .08); [R.poe(lambda c, p, x=x, y=y: mo.disco(c, p, x, y, .05), '#5e3414', 1.24, .05, conta=False) for x, y in ((1.55, 17.72), (1.72, 17.62), (1.5, 17.55))]
    olho(R, .92, 18.28, .8); R.poe(lambda c, p: mo.disco(c, p, -.05, 21.35, 1.62), OURO, 1.1, .3, ouro=True); R.poe(lambda c, p: mo.disco(c, p, -.05, 21.35, 1.34), VERM, 1.3, 1.2, conta=False); R.poe(lambda c, p: c.drawPath(fita(bez((1.30, 20.3), (2.4, 20.4), (1.7, 21.4), (2.05, 22.0), 16), [.2, .3, .42, .5, .2]), p), OURO, 1.2, .15, ouro=True)


PW, PH, U = 5.0, 6.2, .205
def cena(qual):
    F = Folha(PW, PH, 160, 2, em_x=False, W=800, H=1020, seed=7); chao(F); y0 = .30; s = dict(ibis=5, leoa=17)[qual]
    ceu = F.mascara(lambda c, p: c.drawPath(via([(.12, PH - .44), (.12, PH - .10), (PW - .12, PH - .10), (PW - .12, PH - .44), (PW - .24, PH - .30), (.24, PH - .30)], True), p)); tinge(F, ceu, AZUL); F.cava(ceu, .016, 'chanfro', .012); est = F.mascara(lambda c, p: [mo.roseta(c, p, x, PH - .20, .075, 5, .3) for x in np.linspace(.36, PW - .36, 17)]); F.poe(est, .012, 'redondo', .02, 'soma'); doura(F, est)
    ch = F.mascara(lambda c, p: mo.ret(c, p, .12, y0 - .13, PW - .12, y0 - .02)); tinge(F, ch, VERM); F.cava(ch, .012, 'chanfro', .012); xg, e = PW - .93, 1.13; y1 = y0 + 1.25 * U
    pl = Risco(F, 0, y0, 1.); pl.poe(P_([(PW - 2.62, 0), (PW - .10, 0), (PW - .10, 1.20 * U), (PW - 2.44, 1.20 * U), (PW - 2.50, .6 * U)]), GESSO, .10, .03); pl.poe(P_([(PW - 2.55, .75 * U), (PW - .10, .75 * U), (PW - .10, 1.02 * U), (PW - 2.48, 1.02 * U)]), AZUL, .12, .02, conta=False)
    A = Risco(F, .80, y0, U); rei(A, 'incenso' if qual == 'ibis' else 'vaso'); B = Risco(F, xg, y1, U * e, True)
    if qual == 'ibis': R2 = senta(B, False, '#a2562f', GESSO, VERM, (VERDE, TURQ, AZUL), (TURQ, AZUL, VERM)); ibis(R2)
    else: R2 = senta(B, True, '#c08a44', VERM, AZUL, (VERDE, TURQ, AZUL), (AZUL, TURQ, VERM)); leoa(R2)
    M = Risco(F, 2.02, y0, U); M.poe(P_(np.concatenate([bez((-.75, 0), (-.25, .5), (-.18, 2), (-.18, 5.2), 10), bez((.18, 5.2), (.18, 2), (.25, .5), (.75, 0), 10)])), OCRE, .5, .2); M.poe(P_([(-1.05, 5.2), (1.05, 5.2), (.85, 5.6), (-.85, 5.6)]), GESSO, .62, .12)  # (the stand between them: bread, a lotus over it)
    [M.poe(lambda c, p, x=x, y=y, r=r: mo.oval(c, p, x, y, r, r * .8), cor, .7 + .05 * k, .3) for k, (x, y, r, cor) in enumerate(((-.5, 5.95, .42, OCRE), (.42, 5.95, .42, VERM), (0, 6.5, .44, OCRE)))]; M.poe(lambda c, p: mo.lotus(c, p, 0, 6.8, 1.7, 0, 1), AZUL, .95, .2); M.poe(lambda c, p: mo.lotus(c, p, 0, 6.8, 1.7, 0, 0), GESSO, 1.0, .15)
    T = nd.maximum_filter(np.maximum.reduce([A.tudo, B.tudo, M.tudo, pl.tudo]), int(.045 * F.px)).astype(np.float32) / 255; l = .235; cel = []; livre = lambda x, y: T[max(0, int(F.ny - (y + l) * F.py)):int(F.ny - y * F.py), max(0, int(x * F.px)):int((x + l) * F.px)].max(initial=0) < .1
    cols = [.16, .43, 1.50, 1.78, 2.06, 2.34, 2.62, 2.90, 3.18, 4.62]
    for x in cols:
        for j in range(19):
            y = PH - .76 - j * .272
            if y > y0 + .1 and livre(x, y) and (y > 3.4 or (x < .5 and y > 2.0)): cel.append((x, y, l * .92))
    pl.talha(.03); M.talha(.055); A.talha(.085); B.talha(.085); signos(F, cel, .017, s)
    re = F.mascara(lambda c, p: [mo.ret(c, p, x - .026, PH - .52 - n, x - .016, PH - .52) for x, n in ((1.50, .56), (1.78, 1.1), (2.06, 1.1), (2.34, 1.1), (2.62, 1.1), (2.90, .56), (3.18, .56))]) * (T < .3); tinge(F, re, AZUL); F.cava(re, .006, 'redondo', .004)
    fig = np.maximum(T > .3, 0) * 1.; n = np.clip(ruido(F.ny, F.nx, .22 * F.px, 41, 5) * 1.6 - .50, 0, .45) * fig * (F.m < .5); F.pinta(n, PEDRA, .6); fu = F.fundos(.014) * np.clip(nd.gaussian_filter(fig + ceu + ch, 6), 0, 1); F.c *= (1 - .52 * fu)[..., None] * (1 - fu[..., None] * [0, .06, .16])  # (the paint gone in a few places, the dust in the cuts — never out on the bare wall, whose tile has none)
    mp = mapas(F, .045); A = pano_(F, .045, .060, uvde(qual), None, 3400); B = longe(A, 700); n = 'cena-' + qual; return dict(mapa=mp, modelos={n: [A, B], n + '-2': [vidro(A), vidro(B)]})


# ------------------------------ the sun of the gate: gilt bronze, a little stone colour at the feathers' tips ------------------------------
def sol():
    F = Folha(4.4, 1.1, 232, 2, em_x=False, W=1020, H=256, seed=9, cor='#6b4a22', asp=.45); F.m[:] = 1; cx, cy = 2.2, .58; cam = []
    def poe(d, cor, a, l, metal=1, jeito='redondo', asp=.33):
        m = F.mascara(d); cam.append(m); F.poe(m, a, jeito, l, 'sobre', F.z * .35); F.pinta(m, cor, 1, asp, metal); return m
    poe(lambda c, p: [c.drawPath(via(np.concatenate([bez((cx + s * .1, .92), (cx + s * .8, 1.10), (cx + s * 1.7, .95), (cx + s * 2.16, .66), 24), bez((cx + s * 2.10, .56), (cx + s * 1.4, .30), (cx + s * .8, .14), (cx + s * .1, .28), 24)]), True), p) for s in (-1, 1)], '#8a6230', .03, .06)
    def pena(s, i, n, L0, y, fila, w, a, b):
        t = (i + .6) / n; X = .22 + t * (1.70 - fila * .16); y1 = y + .10 * np.sin(t * 2.6) - .13 * t * t * (1.6 - fila * .4); g = .06 + t * (1.02 if fila == 0 else .6); L = L0 * (1 - .40 * t) * (1 if fila else 1.02 - .1 * t); Q = [q for q in bez((0, 0), (.02, -L * .35), (.0, -L * .7), (-.03, -L), 24)][int(a * 24):int(b * 24) + 1]; return np.array([[cx + s * (X + q[0] * np.cos(g) - q[1] * np.sin(g)), y1 + q[0] * np.sin(g) + q[1] * np.cos(g)] for q in Q])
    for fila, (n, L0, y, w) in enumerate(((19, .56, .70, .122), (16, .32, .74, .112), (14, .18, .82, .098))):
        for par in (0, 1): poe(lambda c, p: [c.drawPath(fita(pena(s, i, n, L0, y, fila, w, 0, 1), [w * .7, w, w * .95, w * .55]), p) for s in (-1, 1) for i in range(par, n, 2)], ('#e4b45c', '#c8943f')[par], .040 + .016 * fila + .006 * par, .030)
        q = F.mascara(lambda c, p: [c.drawPath(fita(pena(s, i, n, L0, y, fila, w, .05, .92), .008), p) for s in (-1, 1) for i in range(n)]); F.cava(q, .010, 'redondo', .004); F.pinta(q, '#5a3a16', .8)
        if fila < 2:
            for par in (0, 1): m = F.mascara(lambda c, p: [c.drawPath(fita(pena(s, i, n, L0, y, fila, w, .74, .90), [w * .52, w * .40]), p) for s in (-1, 1) for i in range(par, n, 2)]); F.pinta(m, ((AZUL, VERM), (TURQ, AZUL))[fila][par], 1, .42, 0)
    poe(lambda c, p: [c.drawPath(fita(bez((cx + s * .15, .84), (cx + s * .8, 1.02), (cx + s * 1.6, .92), (cx + s * 2.14, .64), 30), [.09, .08, .065, .03]), p) for s in (-1, 1)], '#e9bb62', .10, .04)
    for s in (-1, 1): poe(lambda c, p: c.drawPath(fita(np.concatenate([bez((cx + s * .10, .30), (cx + s * .30, .20), (cx + s * .46, .28), (cx + s * .40, .42), 14), bez((cx + s * .40, .42), (cx + s * .36, .52), (cx + s * .50, .54), (cx + s * .50, .66), 12)[1:]]), [.05, .07, .08, .12, .16, .13, .05]), p), '#e9bb62', .13, .05)
    poe(lambda c, p: mo.disco(c, p, cx, cy, .345), '#e9bb62', .15, .07); q = poe(lambda c, p: mo.disco(c, p, cx, cy, .285), '#efc36c', .12, .28, asp=.28); [F.cava(F.mascara(lambda c, p, r=r: mo.oval(c, mo.traca(p, .012), cx, cy, r, r)), .008, 'redondo', .005) for r in (.300,)]
    m = nd.binary_dilation(nd.binary_closing(np.maximum.reduce(cam) > .5, iterations=int(.02 * F.px)), iterations=int(.008 * F.px)); fu = F.fundos(.016); F.c *= (1 - .55 * fu)[..., None]; F.r = np.clip(F.r + fu * .3, 0, 1); F.pinta(np.clip(fu * 1.2 - .6, 0, .35), '#4f6f5c', .5); mp = deita(mapas(F, .012)); u0, v0, u1, v1 = uvde('sol-templo'); A = list(recorte(F, m, (0, 0, 1, 1), .035, .02, .014, 5000, .008, borda=.03)); U = A[2]; A[2] = np.stack([u0 + (1 - U[:, 1]) * (u1 - u0), v0 + U[:, 0] * (v1 - v0)], 1); return dict(mapa=mp, modelos={'sol-templo': [tuple(A), longe(tuple(A), 900)]}, ver=F.assa())


# ------------------------------ the needle of rose granite, its point gilt: 8 m on its base of .9 ------------------------------
def obelisco():
    hs, hp, hb, w0, w1 = 6.85, .60, .55, .70, .50; F = Folha(w0, hs + hp, 140, 3, em_x=False, W=164, H=1020, seed=5, cor='#b9826f', asp=.50); g = ruido(F.ny, F.nx, .016 * F.px, 3, 2); g2 = ruido(F.ny, F.nx, .010 * F.px, 9, 2); n = ruido(F.ny, F.nx, .5 * F.px, 4, 4); F.c *= (1 + n * .14)[..., None]
    F.pinta(np.clip(g * 3 - .9, 0, 1), '#c08e78', .55); F.pinta(np.clip(g2 * 3 - 1.1, 0, 1), '#3a2a28', .65); b = F.mascara(lambda c, p: [mo.ret(c, p, x, .35, x + .016, hs - .12) for x in (.060, w0 - .076)] + [mo.ret(c, p, .06, y, w0 - .06, y + .016) for y in (.35, hs - .136)]); F.cava(b, .008, 'redondo', .006); F.pinta(b, '#d9a441', .8)
    m = np.zeros_like(F.z); r = np.random.default_rng(21); ant = -1; y = hs - .25
    while y > .95:  # (one column of great signs, a pair now and then)
        k = int(r.integers(0, 14)); k = (k + 1) % 14 if k == ant else k; ant = k; dup = k in (4, 5, 1, 12); l = .235 if dup else .42; y -= l + .075
        def d(c, p):
            for x in ((.105, .36) if dup else (.14,)): c.save(); c.translate(x, y); c.scale(l, l); ef.signo(k, c, p); c.restore()
        m = np.maximum(m, F.mascara(d))
    e = F.dist(m, teto=.03); F.z = np.where(m > .5, -.020 * (1 - .5 * np.clip(e / .026, 0, 1) ** .7), F.z).astype(np.float32); F.pinta(m, '#d3a04a', .82, .55, 0); fu = F.fundos(.012); F.c *= (1 - .5 * fu)[..., None]
    o = F.faixa(hs, hs + hp); F.pinta(o, OURO, 1, .30, 1); q = F.mascara(lambda c, p: [mo.disco(c, p, w0 / 2, hs + .20, .085), mo.ret(c, p, 0, hs, w0, hs + .03), mo.ret(c, p, 0, hs + .055, w0, hs + .068)]); F.poe(q, .008, 'redondo', .02, 'soma'); mp = mapas(F, 0)
    u0, v0, u1, v1 = uvde('obelisco'); V, N, U, T = [], [], [], []; vy = lambda h: v0 + (v1 - v0) * h / (hs + hp)
    def quad(P, uv):
        P = np.array(P, float); nn = np.cross(P[1] - P[0], P[2] - P[0]); nn /= np.linalg.norm(nn); b_ = len(V); V.extend(P); N.extend([nn] * 4); U.extend(uv); T.extend([(b_, b_ + 1, b_ + 2), (b_, b_ + 2, b_ + 3)])
    def anel(a, ya, b_, yb, fa, fb, meio=False):
        for s, c in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            t = (c, -s); p = lambda r, y, k: (s * r + t[0] * k * r, y, c * r + t[1] * k * r); quad([p(a, ya, -1), p(a, ya, 1), p(b_, yb, 1), p(b_, yb, -1)], [(u0, fa), (u1, fa), ((u0 + u1) / 2 + (u1 - u0) * .02 if meio else u1, fb), ((u0 + u1) / 2 - (u1 - u0) * .02 if meio else u0, fb)])
    pl = (vy(.03), vy(.32)); anel(.45, 0, .45, hb - .12, *pl); anel(.45, hb - .12, .41, hb - .06, *pl); anel(.41, hb - .06, .41, hb, *pl); anel(.41, hb, w0 / 2 - .001, hb + .001, *pl)
    for i in range(3): a, b_ = i / 3, (i + 1) / 3; anel((w0 + (w1 - w0) * a) / 2, hb + hs * a, (w0 + (w1 - w0) * b_) / 2, hb + hs * b_, vy(hs * a + (.33 if i == 0 else 0) * 0), vy(hs * b_))
    anel(w1 / 2, hb + hs, .004, hb + hs + hp, vy(hs + .004), vy(hs + hp - .02), True); M = tuple(np.array(k) for k in (V, N, U, T)); return dict(mapa=mp, modelos={'obelisco': [M, M]})


# ------------------------------ the sheet (2048 × 1024) ------------------------------
W, H = 2048, 1024
LUG = {'ibis': (0, 0, 800, 1020), 'leoa': (808, 0, 800, 1020), 'sol-templo': (1616, 0, 256, 1020), 'obelisco': (1880, 0, 164, 1020)}
def uvde(n): x, y, w, h = LUG[n]; return ((x + .6) / W, 1 - (y + h - .6) / H, (x + w - .6) / W, 1 - (y + .6) / H)
FAZ = dict(bloco=bloco, ibis=lambda: cena('ibis'), leoa=lambda: cena('leoa'), sol=sol, obelisco=obelisco); LUZ = (1.08, 1.03, .96)


def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ}; A = np.zeros((H, W, 3), np.float32) + .4; N = np.zeros((H, W, 3), np.float32) + [0, 0, 1]; O = np.zeros((H, W, 3), np.float32) + [1, .7, 0]
    for k, n in (('ibis', 'ibis'), ('leoa', 'leoa'), ('sol', 'sol-templo'), ('obelisco', 'obelisco')):
        x, y, w, h = LUG[n]; m = d[k]['mapa']; m = tom(m, *LUZ) if k in ('ibis', 'leoa') else m
        # (its last pixels run on past its edge: no seam of grey where the smaller pictures are read)
        for q, (dst, a) in enumerate(zip((A, N, O), m)): x1 = min(W, x + w + 4); y1 = H; dst[y:y1, x:x1] = np.pad(np.asarray(a, np.float32), ((0, y1 - y - h), (0, x1 - x - w), (0, 0)), mode='edge')
    P.tex('templo', *leves(A, N, O), heroi=True, q=dict(a=66, n=34, o=26))
    for k in FAZ:
        for n, l in d[k].get('modelos', {}).items(): P.modelo(n, 'templo', l)
    P.tex('bloco-templo', *leves(*tom(d['bloco']['mapa'], *LUZ)), q=dict(a=74, n=42, o=34)); P.tile('bloco-templo', 'bloco-templo', (TX, TY))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); leva = '--grava' in sys.argv or '--pesa' in sys.argv
    for nome in args or ([] if leva else list(FAZ)):
        t = time.time(); d = FAZ[nome](); pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb')); print('%s: %.0f s' % (nome, time.time() - t), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True); ver(d.get('ver') or d['mapa'], os.path.join(DIR, nome + '.png'))
    if leva: P = Pacote('egipcio'); monta(P); P.grava(sufixo='-5', pasta=None if '--grava' in sys.argv else DIR)
