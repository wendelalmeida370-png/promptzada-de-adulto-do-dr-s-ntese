# asteca_plano: the flat art of the Aztec hall — «o jaguar e as plumas» (planos/vitrine.md §9, vitrine-pecas.md §3): the march of the
# warriors, the serpents' cornice, the discs, the stepped fret, the cedar beam, the jewels of the door; the burnished lime of the floor, the
# painted boards, the mat; the wall of the codex, the disc of the sun, the fan of plumes.
#   VENV/bin/python arte/nobre/povos/asteca_plano.py [what …] [--meio] [--pesa | --grava]
# what: see FAZ (all of them by default). Each is made and kept in $NOBRE_RASCUNHO as numbers and as a lit look at it; --meio: at half its
# pixels, only to look; --grava makes what is still missing there and writes js/nobre-asteca-2.js; --pesa only weighs it.
#
# The hand is the painter-scribe's: a thing is a flat colour shut in a black line, that line drawn with a brush held aslant (it swells to one
# side), every part counted — each plume its shaft, each scale its edge —, and what is precious said by its own sign: the ringed disc, the
# shell, the flower, the scroll that is a voice. The same drawing is carved low (Tela), so a lamp from the side finds it. All of it
# is drawn here, for these halls: no codex and no stone is copied.
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
from relevo import *
from tela import *
from pacote import Pacote
from oficina import Oficina
from cores import ASTECA as C

of = Oficina('asteca'); DIR = of.dir
VERM, REB, TURQ, OURO, OCRE, PLUMA, AZUL, PRETO, CEDRO, PEDRA, ROSA, JUNCO, BARRO = (C[k] for k in ('vermelho', 'reboco', 'turquesa', 'ouro', 'ocre', 'pluma', 'azul', 'preto', 'cedro', 'pedra', 'rosa', 'junco', 'barro'))
TINTA = '#1d1715'                                                    # (soot, the line of all of it)
CREME, VERM2, TURQ2, PLUMA2, PLUMA3, AZUL2, OCRE2, VINHO = '#ecdfc0', '#c4523a', '#6fbfb2', '#3f9a68', '#124a38', '#5f8fb8', '#edc878', '#6b1c18'
PELE, PELE2 = '#a5613c', '#8a4c2f'                                   # (skin as they painted it: red-brown)
L_BAIXO, L_ALTO, L_MARCHA = 5.4, 5.4, 6.4
R = lambda T, y0, y1, cor, z=.002, red=.0016, omb=.006, **k: T.forma(caixa(-T.w * 1.5, y0, T.w * 2.5, y1), cor, z, red, omb, tom=0, **k)   # (a fillet the whole length)


# ------------------------------ the signs that everything is made of ------------------------------
def joia(L, x, y, r, z=.008, cores=(TURQ, CREME, VERM), ouro=False, k=1., w=None):
    """The ringed disc, the sign of what is precious: a thick ring, a paler one, a round heart (of gold when told)."""
    w = w or r * .10; L.forma(bola(x, y, r, n=44), cores[0], z, .006 * k, r * .30, linha=(w, TINTA)); L.forma(bola(x, y, r * .66, n=40), cores[1], z + .003 * k, .002 * k, r * .12, linha=(w * .8, TINTA))
    (L.ouro if ouro else lambda a, *q, **e: L.forma(a, cores[2], *q, **e))(bola(x, y, r * .40, n=32), z + .004 * k, .006 * k, r * .34, linha=(w * .8, TINTA))


def voluta(L, P, w, cor=CREME, volta=1.25, r=None, lado=1, z=.006, linha=.007, borda=None, gomos=0):
    """A scroll: a stem along P that ends rolled up (volta turns, to the left for lado 1). A voice, a sound, smoke, foam, the edge of a cloud."""
    P = np.asarray(P, float); d = P[-1] - P[-2]; a = atan2(d[1], d[0]); r = r or w * 1.5; c = P[-1] + r * np.array([cos(a + lado * pi / 2), sin(a + lado * pi / 2)]); E = mo.espiral(c[0], c[1], r, r * .22, a - lado * pi / 2, lado * volta, 60); Q = np.vstack([P[:-1], E]); n = len(P) / len(Q)
    f = mo.fita(Q, lambda t: w * (min(1, .45 + t / max(n, .05) * .55) if t < n else 1 - .72 * (t - n) / (1 - n)), (1, 1)); L.forma(f, cor, z, .004, w * .45, linha=(linha, TINTA))
    if borda: L.linha(Q[:int(len(Q) * .8)], [w * .10, w * .30, w * .22, w * .08], borda)
    for i in range(gomos): q = Q[int(len(P) * (i + .7) / (gomos + .6)) % len(Q)]; L.mancha(bola(q[0], q[1], w * .16), VERM)
    return f


def flor(L, r=1., cor=VERM2, cor2=OCRE, miolo=CREME, z=.006, linha=.05):
    """A flower open, from the side, as the scribe writes it: its cup, three petals that turn back at the tip, the stamens with their pollen."""
    ln = (linha, TINTA)
    for b, c in ((-.34, .95), (0, 1.12), (.34, .95)): L.linha(ab([(0, .25), (sin(b) * .5, .25 + c * .45), (sin(b) * c, .15 + cos(b) * c)]), .05, OCRE2); L.forma(bola(sin(b) * c, .15 + cos(b) * c, .085), OCRE, z + .002, .003, .05, linha=(linha * .8, TINTA))
    for s in (-1, 1): L.forma(cv([(0, .02), (s * .30, .10), (s * .58, .42), (s * .92, .50), (s * .98, .74), (s * .72, .82), (s * .42, .70), (s * .14, .46)], 7), cor, z + .003, .005, .16, linha=ln); L.linha(ab([(s * .12, .16), (s * .40, .46), (s * .74, .66)]), [.03, .09, .03], cor2)
    L.forma(cv([(0, .0), (.26, .22), (.20, .60), (0, .84), (-.20, .60), (-.26, .22)], 7), mix(cor, CREME, .22), z + .005, .005, .16, linha=ln); L.linha([(0, .14), (0, .62)], [.10, .05], cor2)
    L.forma(cv([(-.05, -.16), (.05, -.16), (.24, .06), (.20, .24), (0, .15), (-.20, .24), (-.24, .06)], 6), PLUMA2, z + .008, .005, .1, linha=ln)


def roseta(L, x, y, r, n=8, c0=CREME, c1=VERM, z=.004, w=None, meio=OCRE):
    """A flower seen from above."""
    w = w or r * .10
    for k in (0, 1):
        for i in range(k, n * (1 if k else 1), 1 if n % 2 else 2) if n % 2 == 0 else (range(n) if not k else ()): a = 2 * pi * i / n + pi / 2; L.forma(cv(mo.poe([(r * .12, 0), (r * .55, r * .30), (r * .92, r * .26), (r * .84, 0), (r * .92, -r * .26), (r * .55, -r * .30)], x, y, a), 6), c0, z + k * .002, .004, r * .24, linha=(w, TINTA)); L.linha(mo.poe([(r * .34, 0), (r * .70, 0)], x, y, a), [r * .05, r * .16, r * .03], c1)
    L.forma(bola(x, y, r * .27), meio, z + .006, .005, r * .2, linha=(w, TINTA)); L.mancha(bola(x, y, r * .11), VERM)


def concha(L, r=1., z=.006, linha=.05):
    """A shell, its flutes and its red heart."""
    L.forma(cv([(-.30, -.55), (.30, -.55), (.62, .10), (.50, .62), (0, .82), (-.50, .62), (-.62, .10)], 7), CREME, z, .006, .3, linha=(linha, TINTA)); [L.linha(ab([(sin(a) * .16, -.40), (sin(a) * .50, .16), (sin(a) * .78, .18 + cos(a) * .52)]), [.03, .06, .03], '#c98f6a', .3) for a in (-.95, -.48, 0, .48, .95)]; L.forma(cv([(-.34, -.62), (.34, -.62), (.26, -.38), (-.26, -.38)], 5), VERM2, z + .004, .004, .1, linha=(linha, TINTA))


def fio(P, W, a, b=None):
    """The edge of a band along a line: P the middle, W the half width at each point, a (and b): how far to each side (−1 … 1) → an outline, or a line."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); W = np.broadcast_to(W, len(P))[:, None]; A = P + N * W * a; return A if b is None else np.vstack([A, (P + N * W * b)[::-1]])


# ------------------------------ the feathered serpent ------------------------------
def serpente(L, P, W, s=1, z=.006, cor=TURQ, cor2=TURQ2, ventre=(OCRE, VERM), penas=(PLUMA, PLUMA2), ponta=CREME, pl=1.6, passo=.42, ln=.010, cabeca_=True, kc=3.6, guizo=True, lingua=True, joias=0, espinha=True):
    """A serpent along P from the tail to the neck, W its half width; s: the side its back is on (+1 left of its way). Its plumes lie back
    toward the tail, one row over the other, the belly is counted in shields, the back in scales, the rattle ends it."""
    P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); Lg = d[-1]; w = W if callable(W) else (lambda t: W * min(1, .30 + t * 4.2) * (1 - .12 * max(0, t - .85) / .15)); t = d / Lg; ww = np.array([w(u) for u in t]); T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); at = lambda u: (np.array([np.interp(u, d, P[:, k]) for k in (0, 1)]), atan2(np.interp(u, d, T[:, 1]), np.interp(u, d, T[:, 0])), float(np.interp(u, d, ww))); M = float(np.max(ww))
    if guizo:
        p, a, h = at(0); G = L.em(p[0], p[1], h * 1.5, a + pi, s < 0)
        for i in range(3, -1, -1): G.forma(bola(.25 + i * .46, 0, .34, .62 - i * .09, n=20), (OCRE, OCRE2)[i % 2], z + .001 * (4 - i), .004, .2, linha=(.10, TINTA))
        G.forma(cv([(1.8, .22), (2.5, .10), (2.6, 0), (2.5, -.10), (1.8, -.22)], 5), CREME, z, .003, .2, linha=(.10, TINTA))
    if espinha:                                                       # (the plumes of the back, far row then near row, laid from the neck to the tail so each covers the root of the next)
        for fila, (fc, comp, larg, inc) in enumerate(((penas[0], pl * 1.18, .62, .66), (penas[1], pl * .78, .56, .50))):
            n = int(Lg / (M * passo * (1.25, 1.)[fila])); 
            for i in range(n): u = (i + .5 * fila + .2) / n * Lg; p, a, h = at(min(u, Lg * .999)); o = p + np.array([-sin(a), cos(a)]) * s * h * .72; k = min(1, h / M + .1); pena(L, o, a + pi - s * inc, M * comp * k, M * larg * k, fc, z - .003 + fila * .002, s * .55, (ln * .8, TINTA), ponta if fila else OCRE, VERM if fila == 0 else PLUMA3, .72)
    L.forma(fio(P, ww, -1, 1), cor, z + .002, .012, M * .8, linha=(ln, TINTA)); b0, b1 = (-s * 1., -s * .34)
    L.forma(fio(P, ww, b0, b1), ventre[0], z + .004, .006, M * .3, linha=(ln * .8, TINTA)); n = int(Lg / (M * .42)); lad = lambda p, a, h, q: p + np.array([-sin(a), cos(a)]) * q * h
    for i in range(1, n):
        u = i / n * Lg; p, a, h = at(u); q = [lad(p, a, h, b0), lad(p, a, h, (b0 + b1) / 2) + np.array([cos(a), sin(a)]) * h * .10, lad(p, a, h, b1)]; L.linha(q, ln * .8, TINTA, .7)
        if i % 3 == 0 and i < n - 1: p2, a2, h2 = at((i + 1) / n * Lg); L.mancha([lad(p, a, h, b0 * .96), lad(p, a, h, b1 * 1.06), lad(p2, a2, h2, b1 * 1.06), lad(p2, a2, h2, b0 * .96)], ventre[1])
    with L.dentro(fio(P, ww, -s * .32, s * .97)):                     # (scales, their open side to the tail)
        m = int(Lg / (M * .30)); q = np.linspace(-1.45, 1.45, 8)
        for i in range(m):
            p, a, h = at((i + .5) / m * Lg)
            for j in range(-1, 4): o = lad(p, a, h, s * (-.20 + (j + .5 * (i % 2)) * .34)); L.linha(np.stack([o[0] - np.cos(q + a) * h * .17, o[1] - np.sin(q + a) * h * .17], 1), ln * .55, mix(cor, TINTA, .62), .3); (i + j) % 3 or L.mancha(bola(o[0] - cos(a) * h * .04, o[1] - sin(a) * h * .04, h * .07), cor2)
    for i in range(joias): p, a, h = at((i + .8) / (joias + .6) * Lg); o = lad(p, a, h, s * .32); joia(L, o[0], o[1], h * .46, z + .012, (VERM, CREME, TURQ), w=ln * .7)
    if cabeca_: p, a, h = at(Lg); cabeca_serpente(L.em(p[0], p[1], h * kc, a, s < 0), z + .010, cor, penas, ln / (h * kc), lingua)


def cabeca_serpente(L, z=.016, cor=TURQ, penas=(PLUMA, PLUMA2), ln=.016, lingua=True):
    """Its head, looking along +x, the neck at the origin (.55 thick): the ruff of plumes, the snout rolled up, the great fangs, the brow that is a scroll, the forked tongue."""
    l = (ln, TINTA)
    for fila, (c, K, W, n, z_) in enumerate(((penas[0], .66, .15, 13, -.008), (penas[1], .46, .13, 12, -.006), (OCRE, .30, .11, 11, -.004))):
        for i in list(range(0, n, 2)) + list(range(1, n, 2)): a = .62 + (2 * pi - 1.42) * (i + .5) / n; pena(L, (cos(a) * .20 - .04, sin(a) * .25), a, K * (1 + .10 * cos(a * 2)), W, c, z + z_, .22 * (1 if a < pi else -1), l, (OCRE2, CREME, VERM)[fila], (PLUMA3, PLUMA3, None)[fila], .70)
    L.forma(cv([(-.14, .25), (.10, .20), (.50, .05), (.74, .06), (.70, -.24), (.40, -.36), (.05, -.30), (-.16, -.22)], 7), VINHO, z, .002, .05, linha=l)                                        # (the mouth)
    if lingua:
        T1 = mo.bez((.30, -.10), (.62, -.12), (.86, -.12), (1.02, -.26), 16); L.forma(mo.fita(T1, [.10, .12, .10]), VERM2, z + .005, .004, .04, linha=l)
        for s, e in ((1, (1.30, -.20)), (-1, (1.10, -.54))): L.forma(mo.fita(ab([(1.0, -.24), (1.12, -.28 - s * .02 if s < 0 else -.24), e]), [.09, .07, .012], (0, 0)), VERM2, z + .005, .004, .04, linha=l)
        L.linha(T1, [.02, .035, .02], '#e79a80')
    # the lower jaw, its gum, its teeth
    J = cv([(-.16, -.12), (.10, -.18), (.36, -.24), (.58, -.23), (.70, -.17), (.78, -.24), (.74, -.36), (.56, -.42), (.28, -.42), (.02, -.37), (-.18, -.27)], 8)
    for x, y, h in ((.30, -.225, .07), (.40, -.235, .08), (.50, -.23, .08), (.62, -.20, .15)): L.forma(cv([(x - .035, y - .03), (x + .035, y - .03), (x + .012, y + h)], 4), CREME, z + .004, .003, .02, linha=(ln * .8, TINTA))
    L.forma(J, OCRE, z + .008, .012, .12, linha=l); L.linha(ab([(.0, -.235), (.30, -.30), (.60, -.29), (.70, -.23)]), .035, VERM); [L.linha(ab([(x, -.40), (x + .03, -.36), (x + .03, -.32)]), ln * .7, TINTA) for x in (.06, .18, .30, .42, .54)]
    # the upper: fangs, then the skull over them
    for x, h, w in ((.30, .10, .035), (.40, .12, .035), (.50, .12, .035)): L.forma(cv([(x - w, .02), (x + w, .02), (x - .01, .02 - h)], 4), CREME, z + .010, .003, .02, linha=(ln * .8, TINTA))
    L.forma(mo.fita(ab([(.66, .08), (.70, -.06), (.64, -.20), (.52, -.27)]), [.12, .10, .06, .008], (0, 0)), CREME, z + .011, .006, .03, linha=l)
    L.forma(cv([(-.18, .25), (-.02, .36), (.16, .38), (.34, .30), (.52, .27), (.66, .32), (.72, .46), (.64, .56), (.70, .64), (.84, .60), (.92, .44), (.90, .22), (.82, .08), (.70, .03), (.52, .04), (.34, .02), (.14, -.05), (-.02, -.12), (-.20, -.10)], 8), cor, z + .014, .016, .14, linha=l)
    L.linha(ab([(.02, -.075), (.16, -.02), (.34, .055), (.54, .080), (.70, .075), (.82, .13)]), [.02, .05, .055, .04], VERM); L.forma(cv([(.76, .22), (.86, .24), (.85, .34), (.76, .32)], 5), TINTA, z + .012, .001, .01)
    for q in ([(-.10, .06), (-.02, .14), (-.06, .22)], [(-.02, .0), (.06, .08), (.04, .18)]): L.linha(ab(q), ln * .8, TINTA, .5)
    # the eye under its scroll
    L.forma(bola(.24, .165, .105, .098), CREME, z + .022, .010, .08, linha=l); L.mancha(bola(.255, .16, .060), OCRE); L.mancha(bola(.265, .157, .034), TINTA)
    voluta(L, ab([(.46, .20), (.38, .29), (.22, .325), (.06, .27)]), .085, AZUL2, 1.05, .075, 1, z + .024, ln, CREME)


def _so(T, *q): return T.folha(**dict(dict(vario=.10, mao=.0005, corte=.0014), **(q[0] if q else {})))
def pronto(T, trincas=.12, gasto=.018, sujo=.08, poeira=.5, quina=.17, **k): return tempo(_so(T, k), trincas, gasto, sujo, '#b59a6c', poeira, quina)


# ------------------------------ the strips ------------------------------
def _tira(h, L, ppm, seed, fundo=REB, W=2048, k=1): return Tela(L, h, W, int(round(ppm * h)) * (2 if MEIO else 1), fundo, 2, True, False, seed)


def rodape(ppm):
    """The foot of the wall: black stone rubbed smooth, pecked, over it the red line and the white."""
    T = _tira(.25, L_BAIXO, ppm, 11, '#29211e'); T.pena = .15; R(T, .200, .25, REB, .004); R(T, .212, .238, VERM, .005, linha=(.004, TINTA)); u = L_BAIXO / 9
    for i in range(9): T.forma(une(*[caixa(i * u + .035 + k * .022, .022 + k * .030, (i + 1) * u - .035 - k * .022, .052 + k * .030) for k in range(4)]), '#3a302b', .006, .004, .010, linha=(.004, '#120e0d'))
    F = pronto(T, .05, .06, .05, .3, .16); n = up2(F, ruido(F.H, F.W, .008 * F.W / F.w, 5, 3)); m = F.faixa(0, .198); F.c *= (1 + n * .5 * m)[..., None]; F.r = np.where(m > .5, .38 + n * .10, F.r); return F


def serpentes(ppm):
    """The cornice: serpents that swim one behind the other, no two of a colour, in the dark of the water."""
    h = .36; T = _tira(h, L_BAIXO, ppm, 12, '#33201c'); T.pena = .2; R(T, 0, .030, REB, .020, .006, .012, linha=(.004, TINTA)); R(T, .325, h, REB, .020, .006, .012, linha=(.004, TINTA)); R(T, .030, .040, TURQ, .010); R(T, .315, .325, TURQ, .010); u = L_BAIXO / 3
    for i, (c, c2, ve, pn) in enumerate(((TURQ, TURQ2, (OCRE, VERM), (PLUMA, PLUMA2)), (OCRE, OCRE2, (CREME, VERM), (VERM2, OCRE)), (AZUL2, '#a9c6d6', (CREME, OCRE), (PLUMA, TURQ)))):
        x = np.linspace(0, 1, 160); X = i * u + .10 + x * (u - .31); Y = .168 + .058 * np.sin(x * 2 * pi * 3.5 + .6) * np.clip(x * 6, .2, 1) * np.clip((1 - x) * 5, 0, 1) + .012 * x; serpente(T, np.stack([X, Y], 1), .050, 1, .006, c, c2, ve, pn, CREME, 1.55, .62, .0055, kc=3.3)
    return pronto(T, corte=.0018)


def discos(ppm):
    """The ringed discs in their row, each in a square of its own, and between them the pair of tied reeds."""
    h = .50; T = _tira(h, L_ALTO, ppm, 13, '#4f1712'); T.pena = .15; n = 9; u = L_ALTO / n
    for y0, y1, c in ((0, .045, REB), (.455, .5, REB)): R(T, y0, y1, c, .018, .006, .016, linha=(.005, TINTA))
    R(T, .045, .062, OCRE, .012); R(T, .438, .455, OCRE, .012)
    for i in range(n):
        x = (i + .5) * u; joia(T, x, .25, .165, .010, (TURQ, CREME, VERM), i % 3 == 1, 2.2, .010); [T.forma(bola(x + cos(a) * .138, .25 + sin(a) * .138, .013), CREME, .026, .003, .010, linha=(.003, TINTA)) for a in np.arange(12) * pi / 6]
        for s in (-1, 1): X = i * u + s * .032; T.forma(caixa(X - .021, .070, X + .021, .430), OCRE2 if s < 0 else REB, .012, .010, .020, linha=(.005, TINTA))
        for y in (.13, .25, .37): T.forma(caixa(i * u - .064, y - .017, i * u + .064, y + .017), VERM, .022, .004, .010, linha=(.005, TINTA)); T.linha([(i * u - .055, y), (i * u + .055, y)], .006, OCRE2)
    return pronto(T, corte=.0018)


def greca(ppm):
    """The stepped fret: the stair that climbs and the hook that comes out of it, cream over a black bed three fingers deep, its lip painted; in what is left open, a smaller stair in blue."""
    h = .90; T = _tira(h, L_ALTO, ppm, 14, '#2a1d1a'); T.pena = .15; n = 5; u = L_ALTO / n; gx, y0 = u / 9, .075; gy = (h - .15) / 7
    R(T, 0, y0 - .012, REB, .034, .008, .018, linha=(.006, TINTA)); R(T, h - .063, h, REB, .034, .008, .018, linha=(.006, TINTA)); R(T, y0 - .012, y0, OCRE, .026)
    for i in range(n):
        q = lambda a, b, c, d: caixa(i * u + a * gx, y0 + b * gy, i * u + c * gx, y0 + d * gy); f = une(q(0, 0, 1.02, 1), q(1, 0, 2.02, 2), q(2, 0, 3.02, 3), q(3, 0, 4, 6.6), q(3, 5.6, 8, 6.6), q(7, 1.9, 8, 6.6), q(5, 1.9, 8, 2.9), q(5, 1.9, 6, 4.5))
        T.forma(f, REB, .034, .007, .016, linha=(.009, TINTA))
        with T.dentro(f): T.risco(f, .052, VERM2, .25); T.risco(f, .034, REB, 0)
        g_ = une(q(4.35, 0, 8.65, .45), q(4.95, .45, 8.05, .90), q(5.55, .90, 7.45, 1.35)); T.forma(g_, TURQ, .014, .006, .012, linha=(.007, TINTA)); joia(T, i * u + 6.5 * gx, y0 + .46 * gy, .024, .018, (CREME, VERM, OCRE), w=.005)
        joia(T, i * u + 1.45 * gx, y0 + 4.7 * gy, .085, .010, (OCRE, VERM, CREME), i % 2 == 0, 1.6, .007)
    return pronto(T, corte=.0020, luva=.004)


def madeira(F, m, cor=CEDRO, seed=3, claro=.35):
    """Wood into a sheet where m is: the grain runs along x, with its slow swells."""
    n = up2(F, ruido(F.H, F.W, .30 * F.W / F.w, seed, 3)); y = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; a = up2(F, _fibra(F.H, F.W, seed)); v = .5 + .5 * np.sin(y * 260 + n * 9); c = lin(hexa(cor)) * (1 + a * .42 + (v - .5) * claro)[..., None]; F.c += (c - F.c) * m[..., None]; F.z += (a * .0006 + v * .0004) * m; F.r += (.58 + a * .06 - F.r) * m; return F


def _fibra(h, w, seed): r = np.random.default_rng(seed); g = nd.gaussian_filter(r.standard_normal((h, w)).astype(np.float32), (.7, w * .012), mode='wrap'); return g / (g.std() + 1e-9) * .4


def viga(ppm):
    """The beam: cedar left bare, two grooves run along it, between them the twisted rope; at every yard and more one ringed disc, its colour in the cut. Light, for a ceiling is seen from below and lit by little."""
    h = .40; T = _tira(h, L_ALTO, ppm, 15, '#c48a55'); T.pena = .15; n = 4; u = L_ALTO / n; pau = '#c48a55'
    for a, b in ((0, .045), (.355, .40)): R(T, a, b, pau, .016, .012, .024, linha=(.004, '#3a1f12'))
    for a, b in ((.075, .087), (.313, .325)): R(T, a, b, '#8a3426', -.006)
    m = 54; v = L_ALTO / m
    for i in range(m):
        x = (i + .5) * v
        if min(abs((x % u) - u / 2), u) > .19: T.forma(cv(mo.poe([(-.075, -.030), (-.03, -.046), (.05, .010), (.075, .030), (.03, .046), (-.05, -.010)], x, .20), 6), pau, .010, .012, .024, linha=(.004, '#5a3319'))
    for i in range(n):
        x = (i + .5) * u; T.forma(bola(x, .20, .135, n=48), pau, .008, .012, .030, linha=(.005, '#3a1f12'))
        for k in range(12): a = k * pi / 6; T.mancha(bola(x + cos(a) * .112, .20 + sin(a) * .112, .010), '#8a3426')
        joia(T, x, .20, .082, .018, (TURQ, CREME, VERM), False, 1.4, .006)
    F = _so(T, dict(corte=.0018, vario=.14)); c = np.abs(F.c - lin(hexa(pau))).max(-1) < .10; madeira(F, borra(c.astype(np.float32), 1.), '#c68d58'); return tempo(F, 0, .04, .05, '#a9774a', .5, .28)


def batente(ppm):
    """What runs round a door: a cord of two strands, cotton and red, on the burnt oxide, a ball of eagle's down tied to it at every foot; on each side the little stair, a white fillet out of all."""
    h = .30; T = _tira(h, L_BAIXO, ppm, 16, '#6e2018'); T.pena = .15; n = 9; u = L_BAIXO / n; g = np.random.default_rng(6)
    for a, b, c, z in ((0, .034, REB, .020), (.266, .30, REB, .020), (.034, .044, TINTA, .006), (.256, .266, TINTA, .006)): R(T, a, b, c, z, .006, .014)
    k = 54; e = L_BAIXO / k
    for i in range(k):
        x = i * e
        for y, s in ((.044, 1), (.256, -1)): T.forma([(x + .006, y), (x + e - .006, y), (x + e - .006, y + s * .014), (x + e * .74, y + s * .014), (x + e * .74, y + s * .028), (x + e * .26, y + s * .028), (x + e * .26, y + s * .014), (x + .006, y + s * .014)], ('#d9c79c', '#2f7d78')[i % 2], .006, .003, .008, linha=(.003, TINTA))
    m = 108; v = L_BAIXO / m
    for i in range(m): T.forma(cv(mo.poe([(-.042, -.016), (-.016, -.025), (.028, .006), (.042, .016), (.016, .025), (-.028, -.006)], (i + .5) * v, .150), 5), (CREME, '#9c3a2a')[i % 4 == 1], .012, .010, .016, linha=(.003, TINTA))
    for i in range(n):
        x = (i + .5) * u; L = T.em(x, .150)
        for r, q, z in ((.066, 15, .016), (.047, 11, .022), (.027, 7, .028)):    # (the down: tuft over tuft, each its own way)
            for j in range(q): a = 2 * pi * (j + g.uniform(-.2, .2)) / q; L.forma(bola(cos(a) * r * .62, sin(a) * r * .62, r * .46, r * .40, n=12), (CREME, '#f3ead6', '#e3d6b8')[j % 3], z, .010, .020, linha=(.0022, '#8c7c60'))
        L.forma(bola(0, 0, .020, n=14), '#f3ead6', .034, .008, .016)
    return pronto(T, corte=.0016)


def degrau(ppm):
    """The riser of the dais: a small stepped fret, cream and red, under a rounded lip."""
    h = .15; T = _tira(h, L_BAIXO, ppm, 17, '#7d2119'); T.pena = .1; R(T, .118, .15, REB, .012, .010, .016, linha=(.004, TINTA)); R(T, 0, .016, REB, .006, linha=(.004, TINTA)); n = 24; u = L_BAIXO / n
    for i in range(n): q = lambda a, b, c, d: caixa((i + a / 6) * u, .016 + b * .0245, (i + c / 6) * u, .016 + d * .0245); f = une(q(0, 0, 1.02, 1.1), q(1, 0, 2.02, 2.2), q(2, 0, 3, 3.6), q(2, 2.7, 5, 3.6), q(4.1, 1.2, 5, 3.6)); T.forma(f, CREME, .009, .003, .007, linha=(.004, TINTA)); T.forma(bola((i + .60) * u, .040, .010), TURQ, .006, .004, .009, linha=(.003, TINTA))
    return pronto(T, .06, corte=.0014)


def borda_piso(ppm):
    """The border of the floor, painted and burnished with it: a stem of flowers and shells in turn between lines of black and ochre."""
    h = .40; T = _tira(h, L_BAIXO, ppm, 18, '#7a221b'); T.pena = .15; R(T, 0, .4, None, 0); T.mancha(caixa(-1, 0, 7, .4), '#2b1f1c'); T.mancha(caixa(-1, .022, 7, .378), OCRE); T.mancha(caixa(-1, .040, 7, .360), '#2b1f1c'); T.mancha(caixa(-1, .048, 7, .352), '#ead9b2'); n = 6; u = L_BAIXO / n; x = np.linspace(-1, L_BAIXO + 1, 900); T.linha(np.stack([x, .20 + .070 * np.sin(2 * pi * x / u)], 1), .013, PLUMA3)
    for i in range(n):
        x = i * u; L = T.em(x + u * .25, .247, .122, pi * .98); L.z0 = -.005; flor(L, 1, (VERM, TURQ, VERM2)[i % 3], OCRE2, z=.001, linha=.055); L = T.em(x + u * .75, .153, .122, -.02); L.z0 = -.005; (concha(L, 1, .001, .055) if i % 2 else flor(L, 1, (TURQ, OCRE, VERM)[i // 2], CREME, z=.001, linha=.055))
        for a, y, g in ((.02, .20, 1.0), (.48, .20, -1.0), (.55, .16, -2.2), (.95, .24, 2.2)): p = np.array([x + a * u, .20 + .070 * sin(2 * pi * a)]); q = p + np.array([cos(g), sin(g)]) * .085; T.forma(mo.fita(ab([p, (p + q) / 2 + [.012, 0], q]), lambda t: .044 * sin(pi * min(1, .06 + t * .94)) + .002, (0, 0)), PLUMA2, .001, .0008, .01, linha=(.005, TINTA))
    F = pronto(T, .2, .10, .06, .15, .05, corte=.0006, mao=.0002); F.z *= .35; F.r = F.r * .4 + .10; return F


def baixas(P): return empilha([('borda-piso', .40, borda_piso), ('serpentes', .36, serpentes), ('batente', .30, batente), ('rodape', .25, rodape), ('degrau', .15, degrau)], 1024, L_BAIXO, 'baixas', P)
def altas(P): return empilha([('ondas', 1.0, lambda ppm: getattr(__import__('asteca_camaras'), 'ondas')(ppm)), ('greca', .90, greca), ('discos', .50, discos), ('viga', .40, viga)], 768, L_ALTO, 'altas', P)


def empilha(nomes, H, L, set_, P):
    """(the bench's own; at half the pixels each strip is made whole and halved, only to look)"""
    if not MEIO: return of.empilha([(n, h, lambda p, f=f: f(p).assa(raios=(.004, .012, .035))) for n, h, f in nomes], H, L, set_, P)
    out = [[], [], []]
    for n, h, f in nomes: a = f(H * h / sum(q[1] for q in nomes) / h).assa(raios=(.004, .012, .035)); [o.append(q) for o, q in zip(out, a)]
    return [np.concatenate(o, 0) for o in out]


def alto_(faz, H):
    """The same sheet H points high: a card wants powers of two for its lesser pictures, and a strip is told by its share of the height, so the drawing stays where it is (the slopes are of the metres, not of the points)."""
    def f(P):
        a = faz(P); h = a[0].shape[0]; y = np.clip((np.arange(H) + .5) * h / H - .5, 0, h - 1); i = np.minimum(y.astype(int), h - 2); k = (y - i)[:, None, None].astype(np.float32); return [(q[i] * (1 - k) + q[i + 1] * k).astype(q.dtype) if h < H else np.stack([q[int(b):max(int(b) + 1, int(np.ceil(c)))].mean(0) for b, c in ((j * h / H, (j + 1) * h / H) for j in range(H))]).astype(q.dtype) for q in a]
    return f


def _de(modulo, nome): return lambda P: getattr(__import__(modulo), nome)(P)   # (the great pictures have files of their own: asteca_codice, asteca_gente, asteca_salas)


FAZ = dict(codice=_de('asteca_codice', 'codice'), marcha=_de('asteca_gente', 'marcha'), jardim=_de('asteca_codice', 'jardim'), baixas=baixas, altas=alto_(altas, 1024), sol=_de('asteca_salas', 'sol'), reboco_polido=_de('asteca_salas', 'reboco_polido'), reboco_claro=_de('asteca_salas', 'reboco_claro'), reboco_branco=_de('asteca_salas', 'reboco_branco'), tabuas=_de('asteca_salas', 'tabuas'), esteira=_de('asteca_salas', 'esteira'), tributos=_de('asteca_camaras', 'tributos'), noite=alto_(_de('asteca_camaras', 'noite'), 512), estrelas=_de('asteca_camaras', 'estrelas'))
w = lambda q, *f: ('webp', q, *f)
GUARDA = dict(codice=dict(a=w(76), n=w(42), o=w(24), heroi=1), marcha=dict(a=w(78), n=w(48), o=w(28)), jardim=dict(a=w(72), n=w(42), o=w(26)), baixas=dict(a=w(72), n=w(50), o=w(28)), altas=dict(a=w(66), n=w(38), o=w(24)), sol=dict(a=w(64), n=w(38), o=w(22), heroi=1),
              reboco_polido=dict(a=w(80), n=w(80), o=w(66), set='reboco-polido'), reboco_claro=dict(a=w(66), n=w(66), o=w(40), set='reboco-claro'), reboco_branco=dict(a=w(80), n=w(80), o=w(66), set='reboco-branco'), tabuas=dict(a=w(62), n=w(78), o=w(26)), esteira=dict(a=w(56), n=w(58), o=w(24)), tributos=dict(a=w(74), n=w(42), o=w(24)), noite=dict(a=w(74), n=w(40), o=w(22)), estrelas=dict(a=w(66), n=w(60), o=w(24)))


if __name__ == '__main__':
    if MEIO:                                            # (a quick look at half the size: nothing kept)
        os.makedirs(DIR, exist_ok=True)
        for nome in [a for a in sys.argv[1:] if not a.startswith('--')] or FAZ: t = time.time(); a = FAZ[nome](Pacote('asteca')); ver(a, os.path.join(DIR, nome + '-meio.png')); print('%s: %s, %.1f s' % (nome, a[0].shape, time.time() - t), flush=True)
    else: of.banca(FAZ, GUARDA, sufixo='-2')
