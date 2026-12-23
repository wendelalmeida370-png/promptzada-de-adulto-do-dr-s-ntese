# nordico_plano: the flat art of the northern hall, «a floresta entalhada» — the carved bands (beasts that grip one another, the ring chain of
# the wall-plate, the running vine of the door posts), the long woollen tapestry in two lengths that never repeat each other, the tarred
# planks, the boards of floor and roof, the rushes, and the great beast in the coils of a serpent. Everything is of the north's own matter:
# oak and pine, tar, earth paints, wool in madder, woad and weld, stone for the sill. No writing: what looks like runes elsewhere is not here.
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/nordico_plano.py [name…] [--pesa | --grava]     (→ js/nobre-nordico-2.js; see oficina.banca)
#   RAPIDO=.5: every picture at half its pixels, for a look.
import os, sys
import numpy as np, skia
from math import pi, sin, cos, atan2
from scipy import ndimage as nd
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import motivos as mo
from relevo import Folha, hexa, lin, srgb, ruido, borra, suave
from afresco import rumo
from oficina import Oficina, M
from entrelaco import Trama, liso
from cores import NORDICO as C

R = float(os.environ.get('RAPIDO', 1)); px_ = lambda n: int(round(n * R))
of = Oficina('nordico', pedra=C['pedra'], fundo=C['vermelho'], ouro='#e0b45e', aspero=.36, volta=4.2, poeira=(.45, .22)); L = of.volta
OSSO, TREVA, MEL, ROXO = '#d9c9a6', '#1d120d', '#a06c3a', '#5e2a22'
D = lambda F, f: F.mascara(f)


# ------------------------------ wood ------------------------------
def lenho(h, w, px, py, seed, anel=.014, nos=(), forca=1., longo=.55, flor=None):
    """A sawn or split face of a board, its grain along x: how much of each point is late wood (dark, hard), the fibres (−1..1), the knots (0..1) and the ring's phase.
    nos: [(x, y, r)] in metres, the rings bending round each. It runs on in x.
    flor: the board is cut flat from the log: the rings open into long arches about this height."""
    Y = ((np.arange(h) + .5) / py)[:, None].astype(np.float32); X = ((np.arange(w) + .5) / px)[None].astype(np.float32); W = w / px
    Hh = h / py; base = Y / anel if flor is None else np.abs((Y - flor) / Hh) ** 1.5 * Hh * 1.9 / anel
    phi = base + (rumo(h, w, longo * px, .055 * py, 0, seed, 3) * 2.6 + rumo(h, w, longo * .3 * px, .02 * py, 0, seed + 1, 2) * .5) * forca; no = np.zeros((h, w), np.float32)
    for x, y, r in nos:
        dx = (X - x + W / 2) % W - W / 2; d = np.hypot(dx / 1.7, Y - y) / r; a = np.exp(-(np.hypot(dx / 5.5, (Y - y) / 1.5) / r) ** 2 * .6); phi = phi + a * 3.2 * np.sign(Y - y + 1e-6); phi = np.where(d < 1, d * 5 + 40 + np.arctan2(Y - y, dx) * .3, phi); no = np.maximum(no, np.clip((1.12 - d) * 6, 0, 1))
    f = phi % 1; tarde = np.clip(f, 0, 1) ** 2.4 * (1 - suave(.93, 1., f)); fibra = rumo(h, w, .045 * px, .0011 * py, 0, seed + 5, 2); return tarde, fibra, no, phi


def madeira(F, cor, escuro=None, seed=1, anel=.014, nos=(), forca=1., k=.55, z=.0005, asp=.62, em=None, longo=.55):
    """The sheet (or `em`, rows) made of wood, the grain along x."""
    s = F.ss; h, w = F.ny // s, F.nx // s; t, fi, no, _ = lenho(h, w, F.px / s, F.py / s, seed, anel, nos, forca, longo); up = lambda a: np.repeat(np.repeat(a, s, 0), s, 1); n = ruido(h, w, .30 * F.px / s, seed + 9, 3); a, b = lin(hexa(cor)), lin(hexa(escuro or cor)) * (1 if escuro else .38)
    c = a + (b - a) * np.clip(t * k + no * .55 + np.clip(-fi, 0, 1) * .22, 0, 1)[..., None]; c = c * (1 + fi * .10 + n * .16)[..., None]; F.c[:] = up(np.clip(c, 0, 1).astype(np.float32)); F.z += up(t * z + fi * z * .35); F.r[:] = up(np.clip(asp - t * .10 + fi * .05, .2, 1)); return F


def tabua(h, seed, ppm, cor=C['pinho'], **k): F = Folha(L, h, ppm, 2, seed=seed, W=px_(2048)); return madeira(F, cor, seed=seed, **k)


def tinge(F, m, cor, k=.9, asp=.62, seco=.10):
    """Earth paint on wood: thin, the grain through it, a little dry here and there."""
    n = F.__dict__.get('_seco'); n = F._seco = np.clip(ruido(F.ny, F.nx, .05 * F.px, F.seed + 77, 4, wy=F.em_y) * 1.2, 0, 1) if n is None else n; return F.pinta(m * (1 - n * seco * 3), cor, k, asp)


def risca(F, m, fundo=.0018, escuro=.75, cor=TREVA):
    """A cut line, the dark in it."""
    F.z -= m * fundo; F.pinta(m, cor, escuro); return F


# ------------------------------ beasts of ribbon ------------------------------
def cabeca(F, x, y, g, k, cor, vira=False, boca=1., crina=True, olho=OSSO, base=.016, alto=.013, linha=TREVA, lingua=None, dentro=None):
    """The head of a northern beast in profile (it looks to +x at g = 0; k its length; vira: its chin upward), laid over everything: the curled lip, the long
    almond eye, the fang, the ear, a lappet from the nape. (x, y): the middle of the neck where it joins."""
    s = -1 if vira else 1; P = lambda p: mo.poe(np.asarray(p, float) * [1, s], x, y, g, k); cur = lambda p, m=8: mo.curva(np.asarray(p, float), m); b = .10 * (boca - 1)
    sup = np.vstack([[(-.16, -.02), (-.16, .19)], cur([(-.10, .205), (.10, .275), (.30, .295), (.44, .215), (.60, .150), (.78, .150), (.92, .215), (.97, .330), (.90, .420), (.79, .395), (.775, .320), (.835, .295)]), cur([(.86, .33), (.89, .36), (.935, .345), (.925, .27), (.985, .30), (1.06, .22), (1.05, .09), (.95, .02), (.80, .015), (.62, .005), (.46, -.045), (.36, -.10)]), [(.10, -.16)]])
    inf = np.vstack([[(-.16, .02), (-.16, -.19)], cur([(-.05, -.205), (.10, -.27 - b), (.30, -.335 - b), (.52, -.345 - b), (.74, -.330 - b), (.92, -.345 - b), (1.0, -.43 - b), (.93, -.50 - b), (.86, -.455 - b)]), cur([(.90, -.44 - b), (.93, -.40 - b), (.86, -.375 - b)]) , cur([(1.06, -.40 - b), (1.05, -.27 - b), (.95, -.225 - b), (.78, -.215 - b), (.60, -.205 - b), (.46, -.155 - b * .6), (.36, -.10)]), [(.10, -.02)]])
    pre = [(P(cur([(.94, .03), (.905, -.03), (.86, -.12), (.875, -.03), (.85, .02)], 5)), OSSO, .6), (P(cur([(.70, .012), (.675, -.03), (.64, -.09), (.64, -.02), (.62, .01)], 5)), OSSO, .5), (P(cur([(.86, -.22 - b), (.82, -.17 - b), (.80, -.11 - b), (.785, -.17 - b), (.76, -.21 - b)], 5)), OSSO, .55)]
    ore = P(cur([(.10, .20), (.02, .34), (-.16, .44), (-.36, .43), (-.25, .36), (-.17, .27), (-.10, .16)], 6)); lap = P(mo.bez((-.02, .10), (-.22, .30), (-.42, .20), (-.44, .02), 20)); via_ = lambda q: F.mascara(lambda c, p: c.drawPath(mo.via(q, True), p)); z0 = base; tudo = np.zeros_like(F.z)
    if dentro: m = via_(P([(.34, -.10), (.46, -.02), (.92, .04), (.92, -.24 - b), (.46, -.18 - b)])); F.z = np.where(m > .5, z0 * .45, F.z); F.pinta(m, dentro, .95)
    if lingua: m = F.mascara(lambda c, p: c.drawPath(mo.fita(P(lingua), [.07 * k, .055 * k, .03 * k, .008 * k]), p)); F.z = np.where(m > .5, z0 * .7 + F.secao(m, 'redondo', .03 * k) * alto * .5, F.z); F.pinta(m, C['vermelho'], .95, .5); tudo = np.maximum(tudo, m)
    camadas = [(ore, cor, .8)] + pre + [(P(inf), cor, .9), (P(sup), cor, 1.)]
    for q, cc, a in camadas:
        m = via_(q); roda = np.clip(borra(m, .0022 * F.px, F.em_x) * 2.2, 0, 1) * (1 - m); F.c *= (1 - roda * .55)[..., None]; F.z -= roda * .0015; F.z = np.where(m > .5, z0 + F.secao(m, 'folha', .10 * k) * alto * a, F.z); tinge(F, m, cc, .94, .55); tudo = np.maximum(tudo, m)
    ris = lambda pts, w: risca(F, F.mascara(lambda c, p: c.drawPath(mo.fita(P(pts), w * k), p)) * tudo, .0022, .85, linha)
    m = via_(P(cur([(.235, .155), (.33, .225), (.45, .170), (.60, .070), (.46, .062), (.32, .075)], 6))); F.z += F.secao(m, 'redondo', .03 * k) * alto * .35; F.pinta(m, olho, .95, .5); m = F.mascara(lambda c, p: mo.disco(c, p, *P([(.375, .135)])[0], .048 * k)); F.pinta(m, TREVA, 1, .3)
    ris(cur([(.61, .066), (.46, .180), (.33, .238), (.225, .158), (.32, .064), (.47, .050), (.61, .066)]), .020); ris(cur([(.12, .13), (.20, .245), (.36, .272), (.50, .175)]), .018); ris(cur([(.62, .085), (.78, .070), (.94, .100), (.985, .17)]), .018); ris(cur([(.02, -.05), (.12, .04), (.10, .15)]), .020); ris(cur([(.40, -.235 - b), (.62, -.275 - b), (.88, -.275 - b)]), .016); ris(cur([(-.02, .24), (-.12, .34), (-.24, .395)]), .018)
    return tudo


def pata(F, x, y, g, k, cor, vira=False, base=.012, alto=.011):
    """A gripping foot: three long toes and their claws, a spur behind."""
    s = -1 if vira else 1; P = lambda p: mo.poe(np.asarray(p, float) * [1, s], x, y, g, k); tudo = np.zeros_like(F.z)
    for i, (a, b_, c_, d, w) in enumerate([((-.1, .0), (-.10, -.25), (-.30, -.34), (-.42, -.20), (.24, .22, .16, .03)), ((0, .16), (.35, .34), (.72, .30), (.92, .02), (.26, .28, .22, .04)), ((0, .04), (.32, .14), (.62, .08), (.74, -.20), (.26, .28, .22, .04)), ((-.05, -.06), (.22, -.06), (.44, -.14), (.46, -.38), (.28, .28, .20, .04))]):
        m = F.mascara(lambda c, p: c.drawPath(mo.fita(P(mo.bez(a, b_, c_, d, 16)), [v * k for v in w]), p)); roda = np.clip(borra(m, .0018 * F.px, F.em_x) * 2.2, 0, 1) * (1 - m); F.c *= (1 - roda * .5)[..., None]; F.z = np.where(m > .5, base + F.secao(m, 'redondo', .10 * k) * alto, F.z); tinge(F, m, cor, .94, .55); tudo = np.maximum(tudo, m)
    return tudo


def junta(F, x, y, r, a0, voltas=1.6, tudo=None, w=.10):
    """The spiral of a shoulder or a hip, cut."""
    m = F.mascara(lambda c, p: c.drawPath(mo.fita(mo.espiral(x, y, r, r * .16, a0, voltas), [w * r * .8, w * r * 1.3, w * r * 1.6]), p)); m = m if tudo is None else m * tudo; risca(F, m, .0026, .8); return m


def veste(F, T, cores, base, contorno=.70, linha=.0022):
    """Lays a weave on the sheet: each ribbon in its colour (by the beginning of its name), a line cut along both its edges, the dark where one dives."""
    d = T.cheio > .5; F.z = np.where(d, base + T.z, F.z); roda = np.clip(borra(T.cheio, .003 * F.px, F.em_x, F.em_y) * 2, 0, 1) * (1 - T.cheio); F.c *= (1 - roda * .5)[..., None]
    for n, cor in cores.items(): tinge(F, T.m(n), cor, .93, .56)
    W = T.larg(); q = T.sulco(contorno, linha) * (W > .0075); risca(F, q, .0020, .8); F.c *= (1 - T.junta(.004) * .62)[..., None]; F.c *= (1 - np.clip(np.abs(T.t) - .86, 0, 1) * 3.0 * T.cheio)[..., None]; return F


def moldes(F, h, a=.034, cor=MEL, sai=.018):
    """The plain wood left standing at the foot and the head of a carved band, its inner edge rounded."""
    F.perfil([(0, sai * .55), (a * .18, sai), (a * .70, sai), (a, sai * .30), (a, 0), (h - a, 0), (h - a, sai * .30), (h - a * .70, sai), (h - a * .18, sai), (h, sai * .55)]); m = np.maximum(F.faixa(0, a), F.faixa(h - a, h)); return m


# ------------------------------ the strips ------------------------------
def entalhe(ppm):
    """The band of gripping beasts: each long body runs through its own tail and the snake, and its jaws close on the next."""
    h = .40; F = tabua(h, 31, ppm, C['pinho'], nos=()); g = F.faixa(.034, h - .034); n = 4; U = L / n; T = Trama(F); ma = moldes(F, h); tinge(F, g, C['vermelho'], .93, .8); F.c *= (1 - g * .30)[..., None]
    cab, pes, jun = [], [], []; TOM = (C['amarelo'], '#b98a5a')
    for i in range(n):
        s = -1 if i % 2 else 1; Q = lambda p: [(i * U + x * U, h / 2 + s * (y - .20)) for x, y in p]
        corpo = [(.10, .235), (.165, .135), (.285, .100), (.415, .165), (.520, .265), (.655, .285), (.775, .195), (.850, .110), (.955, .105), (1.030, .185), (1.075, .262)]
        T.fio('corpo%d' % i, Q(corpo), [.050, .086, .090, .066, .056, .070, .096, .084, .062, .056, .056])
        T.fio('rabo%d' % i, Q([(.10, .235), (.105, .315), (.20, .338), (.305, .255), (.345, .125), (.440, .072), (.560, .095), (.620, .195), (.560, .325), (.455, .335), (.420, .265)]), [.050, .034, .025, .021, .020, .019, .019, .019, .018, .017, .008])
        T.fio('crina%d' % i, Q([(1.040, .200), (.985, .290), (.905, .338), (.800, .318), (.730, .238), (.690, .160), (.715, .072), (.800, .062), (.822, .130)]), [.034, .024, .019, .018, .017, .016, .015, .013, .006])
        T.fio('mao%d' % i, Q([(.795, .175), (.735, .100), (.640, .075), (.585, .100)]), [.060, .048, .034, .027]); T.fio('pe%d' % i, Q([(.215, .118), (.235, .225), (.330, .325), (.400, .320)]), [.062, .048, .034, .027])
        a = Q([(1.075, .262), (1.115, .300)]); cab.append((*a[0], s * -.42, .185, s < 0, TOM[i % 2])); pes += [(*Q([(.585, .100)])[0], pi - s * .25, .054, s > 0, TOM[i % 2]), (*Q([(.400, .320)])[0], s * .10, .054, s < 0, TOM[i % 2])]; jun += [(*Q([(.205, .128)])[0], .034, 2.2 * s, 1.5 * s, TOM[i % 2]), (*Q([(.800, .172)])[0], .037, .6 * s, -1.5 * s, TOM[i % 2])]
    T.fio('cobra', [(i * U + x * U, h / 2 + (-1 if i % 2 else 1) * (y - .20)) for i in range(n) for x, y in [(0, .075), (.14, .062), (.30, .19), (.46, .200), (.70, .062), (.86, .30), (.95, .335)]] + [(L, .075)], .0200, segue=True)
    T.tece(alto=.013, sobe=.013); veste(F, T, {**{a + str(i): TOM[i % 2] for i in range(n) for a in ('corpo', 'mao', 'pe', 'rabo', 'crina')}, 'cobra': OSSO}, .001)
    b = T.m('corpo'); W = T.larg(); q = np.clip(1.4 - np.hypot((T.s / .017) % 1 - .5, 0 * W) * .017 / .0035, 0, 1) * (np.abs(T.t) < .52) * b * (W > .024); risca(F, q, .0016, .55)       # (the ribs across the thick of the body)
    q = np.clip(1.3 - np.hypot(((T.s / .022) % 1 - .5) * .022, T.t * W) / .0030, 0, 1) * T.m('cobra'); risca(F, q, .0010, .7)
    for x, y, g_, k, v, t in pes: pata(F, x, y, g_, k, t, v)
    for x, y, r, a, v, t in jun:
        m = F.mascara(lambda c, p: mo.disco(c, p, x, y, r * 1.12)); F.z = np.where(m > .5, np.maximum(F.z, .020 + F.secao(m, 'redondo', r) * .007), F.z); tinge(F, m, t, .94, .55); junta(F, x, y, r, a, v, m)
    for x, y, g_, k, v, t in cab: cabeca(F, x, y, g_, k, t, v, base=.019, dentro=ROXO)
    return of.acaba(F, .42, .30)


def frechal(ppm):
    """The wall-plate: the ring chain — two double ribbons that cross inside a ring, again and again, a small mask in every gap."""
    h = .36; F = tabua(h, 41, ppm, C['pinho']); moldes(F, h, .042, sai=.022); g = F.faixa(.042, h - .042); n = 18; U = L / n; c = h / 2; T = Trama(F); tinge(F, g, '#2a1712', .92, .8); A = .104
    for s in (1, -1):
        p = []
        for i in range(n): e = s * (1 if i % 2 == 0 else -1); p += [(i * U, c - e * A * .02), (i * U + U * .20, c + e * A * .66), (i * U + U * .5, c + e * A), (i * U + U * .80, c + e * A * .66)]
        T.fio('fita%d' % (s > 0), p + [(L, p[0][1])], [.042] , segue=True)
    for i in range(n): T.fio('anel%d' % (i % 2), [(i * U + .088 * cos(a), c + .088 * sin(a)) for a in np.arange(12) * pi / 6 + .1], [.031], fecha=True)
    T.tece(alto=.014, sobe=.014); veste(F, T, {'fita': '#ad7c48', 'anel0': C['amarelo'], 'anel1': C['vermelho']}, .001, .74, .0026); W = T.larg(); q = T.sulco(0, .0040) * T.m('fita'); risca(F, q, .0040, .8); q = np.clip(1.3 - np.hypot(((T.s / .0239) % 1 - .5) * .0239, T.t * W) / .0042, 0, 1) * T.m('anel'); F.z += q * .003; F.pinta(q, OSSO, .85, .5)
    for i in range(n):
        for s in (1, -1):  # (a blunt face looks down from each gap, between two lobes)
            x, y = i * U, c + s * .112; P = lambda p: mo.poe(np.asarray(p, float) * [1, s], x, y, 0, .046); m = F.mascara(lambda c_, p: c_.drawPath(mo.via(P(mo.curva([(0, -.72), (.30, -.50), (.42, -.10), (.98, .42), (.55, .62), (0, .56), (-.55, .62), (-.98, .42), (-.42, -.10), (-.30, -.50)], 6, True)), True), p)); m = m * (T.cheio < .5); F.poe(m, .013, 'redondo', .012); tinge(F, m, '#ad7c48', .94, .55)
            m = F.mascara(lambda c_, p: [mo.disco(c_, p, *P([(k * .26, .14)])[0], .0036) for k in (1, -1)] + [c_.drawPath(mo.fita(P([(-.16, -.36), (0, -.42), (.16, -.36)]), .0024), p)]); risca(F, m, .003, .9)
    return of.acaba(F, .42, .32)


def batente(ppm):
    """The door post: a vine that climbs in long bends; from each a branch crosses it and curls in, with its lobes, under a pair of small leaves."""
    h = .26; F = tabua(h, 53, ppm, C['pinho']); moldes(F, h, .030, sai=.018); g = F.faixa(.030, h - .030); n = 14; U = L / n; c = h / 2; T = Trama(F); tinge(F, g, C['verde'], .92, .8); F.c *= (1 - g * .42)[..., None]; A = .070
    T.fio('haste', [(i * U + f * U, c + (1 if i % 2 == 0 else -1) * A * a) for i in range(n) for f, a in ((0, 0), (.22, .72), (.5, 1), (.78, .72))] + [(L, c)], .036, segue=True); pontas = []
    for i in range(n):  # (in the hollow of each bend a branch that leaves the stem, crosses it once and winds inward to a head of three lobes)
        s = 1 if i % 2 == 0 else -1; cx, cy = (i + .5) * U, c - s * .020; t = np.linspace(0, 1, 26); a = pi * 1.02 + t * 2 * pi * 1.30; r_ = 1 - .80 * t ** .85; P = np.stack([cx + U * .46 * r_ * np.cos(a), cy + s * .074 * r_ * np.sin(a)], 1); T.fio('ramo%d' % (i % 2), P, [.022, .030, .028, .024, .020, .016, .012]); pontas.append((*P[-1], s, a[-1]))
        T.fio('broto', [(cx + U * x, c - s * y) for x, y in ((.36, -.035), (.52, .030), (.66, .080), (.83, .078), (.86, .052), (.79, .046))], [.024, .022, .018, .015, .012, .007])
    T.tece(alto=.013, sobe=.012); veste(F, T, {'haste': C['amarelo'], 'ramo': '#c09a68', 'broto': '#c09a68'}, .001, .66, .0024); W = T.larg(); q = np.clip(1.3 - np.hypot(((T.s / .020) % 1 - .5) * .020, T.t * W) / .0036, 0, 1) * T.m('haste'); risca(F, q, .0014, .65)
    for x, y, s, a in pontas:
        for j, g_ in enumerate((-1.25, 1.25, 0)): m = F.mascara(lambda c_, p: c_.drawPath(mo.fita(mo.poe(mo.bez((0, 0), (.010, .004), (.022, .006), (.030, .001 + .010 * np.sign(g_)), 10), x, y, s * (a + pi / 2) + g_, 1.), [.009, .015, .014, .005]), p)); F.z = np.where(m > .5, .014 + F.secao(m, 'folha', .007) * .009, F.z); tinge(F, m, C['vermelho'], .95, .5)
    return of.acaba(F, .42, .30)


def degrau(ppm):
    """The face of a step: a worn lip of oak over a flat plait cut in the pine."""
    h = .15; F = tabua(h, 61, ppm, '#93653a'); F.perfil([(0, .010), (.014, .012), (.020, .004), (.020, 0), (.106, 0), (.106, .006), (.112, .020), (.122, .026), (.136, .026), (.146, .018), (.15, .010)]); g = F.faixa(.020, .106); T = Trama(F); tinge(F, g, C['vermelho'], .90, .8); F.c *= (1 - g * .35)[..., None]; n = 36; U = L / n; c = .063
    for k in range(3): T.fio('t%d' % k, [(j * U / 2, c + .026 * sin(pi * (j / 2 * 2 / 3 + k * 2 / 3))) for j in range(2 * n)] + [(L, c + .026 * sin(pi * k * 2 / 3))], .0185, segue=True)
    T.tece(alto=.009, sobe=.009); veste(F, T, {'t0': C['amarelo'], 't': '#b98a5a'}, .0005, 0, .0022); return of.acaba(F, .45, .36)


def cordao(ppm):
    """A rope of three strands carved round the top of a rail."""
    h = .08; F = tabua(h, 67, ppm, '#a06c3a'); y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; x = ((np.arange(F.nx) + .5) / F.px)[None]; r = .034; t = np.clip((y - h / 2) / r, -1, 1); d = (np.abs(y - h / 2) < r); a = np.arcsin(t); n = 60; f = x * n / L + a / pi * .95; k = np.floor(f * 1.); u = f % 1; b = np.abs(np.sin(u * pi)) ** .55
    F.z += np.where(d, .004 + r * .62 * np.sqrt(np.maximum(1 - t * t, 0)) + b * .0075, 0) + 0 * x; q = np.where(d, 1., 0.) * (k % 3 == 0); tinge(F, (q * np.ones_like(F.z)).astype(np.float32), C['amarelo'], .92, .55); q = (d * (k % 3 == 1) * np.ones_like(F.z)).astype(np.float32); tinge(F, q, C['vermelho'], .88, .58); F.c *= (1 - d * (1 - np.clip(b * 1.35, 0, 1)) * .75 * np.ones_like(F.z))[..., None]
    fi = np.sin((u + .13 * np.sin(k)) * pi * 10) * d; F.z += (fi * .0005).astype(np.float32); F.c *= (1 + .07 * fi)[..., None]; F.c *= (1 - (~d) * .55 * np.ones_like(F.z))[..., None]; return of.acaba(F, .40, .30)


def soleira(ppm):
    """The foot of the wall: rough field stones, each split and dressed its own way, under the oak sill the planks stand in."""
    h = .30; F = Folha(L, h, ppm, 2, seed=71, W=px_(2048), cor=C['pedra'], asp=.82); r = np.random.default_rng(8); y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; x = ((np.arange(F.nx) + .5) / F.px)[None]; topo = .222; ty, tx = ruido(F.ny, F.nx, .10 * F.px, 72, 3) * .011, ruido(F.ny, F.nx, .10 * F.px, 73, 3) * .012; X, Y = x + tx, y + ty; F.c[:] = lin(hexa('#241d18'))
    c = np.cumsum(r.uniform(.30, .74, 9)); c = np.r_[0, c / c[-1] * L]; peds = []
    for a, b in zip(c[:-1], c[1:]):
        if b - a > .52: e = a + (b - a) * r.uniform(.40, .6); yk = r.uniform(.10, .13); peds += [(a, b, 0, yk), (a, e, yk, topo), (e, b, yk, topo)] if r.random() < .5 else [(a, b, yk, topo), (a, e, 0, yk), (e, b, 0, yk)]
        else: peds.append((a, b, 0, topo))
    gr = ruido(F.ny, F.nx, .012 * F.px, 74, 4); lasca = ruido(F.ny, F.nx, .07 * F.px, 75, 4, k=.6); musgo = np.clip(ruido(F.ny, F.nx, .16 * F.px, 76, 4) * 1.6 - .1, 0, 1)
    for i, (a, b, y0, y1) in enumerate(peds):
        m_ = (a + b) / 2; dx = (X - m_ + L / 2) % L - L / 2; hx, hy = (b - a) / 2 - .006, (y1 - y0) / 2 - .005; q = np.stack([hx - np.abs(dx), hy - np.abs(Y - (y0 + y1) / 2)]); k = .022; d = np.where((q < k).all(0), k - np.hypot(np.minimum(q[0] - k, 0), np.minimum(q[1] - k, 0)), q.min(0)); m = np.clip(d * F.px * .5 + .5, 0, 1).astype(np.float32); cor = lin(hexa(['#77736c', '#847b6d', '#6a6a68', '#8b8478', '#716459'][int(r.integers(0, 5))])); g = r.uniform(-.05, .05, 2)
        z = .020 * np.sqrt(np.clip(d / .030, 0, 1)) + (dx * g[0] + (Y - (y0 + y1) / 2) * g[1] * 2) + np.round(lasca * 2.2) * .0007 * (i % 3 != 0) + lasca * .0052 + gr * .0011; F.z = np.where(m > .5, z, F.z); cc = cor * (1 + gr * .20 + lasca * .20)[..., None]; cc = cc + (lin(hexa('#6c6a44')) - cc) * (musgo * .28)[..., None]; F.c += (cc - F.c) * m[..., None]
    F.z = np.where(F.z == 0, -.006, F.z); g = F.faixa(topo, h); v = Folha(L, h - topo, ppm, 2, seed=78, W=F.W, H=int(round((h - topo) * F.H / h))); madeira(v, '#5a3a22', seed=79, anel=.017, z=.0009); n = v.ny; yv = (v.ny - np.arange(v.ny) - .5) / v.py; hv = h - topo; v.z += (.026 * np.minimum(1, np.minimum(yv, hv - yv) / .010) ** .5)[:, None].astype(np.float32); F.z[:n], F.c[:n], F.r[:n] = v.z, v.c, v.r
    m = F.mascara(lambda c_, p: [mo.disco(c_, p, (i + .5) * L / 7 + .03 * (i % 2), topo + hv * .5, .0125) for i in range(7)]); F.poe(m, .005, 'redondo', .006, 'soma'); F.pinta(m, '#7a5230', .8); return of.acaba(F, .5, .25)


def corvos(ppm):
    """The council's band: ravens in pairs, turned to each other, each in the hollow of one bough that runs the whole band; from every crest a branch curls down to its lobes."""
    h = .40; F = tabua(h, 83, ppm, C['pinho'], nos=()); moldes(F, h); g = F.faixa(.034, h - .034); n = 8; U = L / n; T = Trama(F); tinge(F, g, '#27394c', .94, .8); F.c *= (1 - g * .30)[..., None]; pts = []; lob = []
    for i in range(n): x = i * U; pts += [(x, .074), (x + .18 * U, .094), (x + .31 * U, .190), (x + .40 * U, .280), (x + .5 * U, .322), (x + .60 * U, .280), (x + .69 * U, .190), (x + .82 * U, .094)]
    T.fio('galho', pts + [(L, .074)], .042, segue=True)
    for i in range(n):
        x = (i + .5) * U; a = 1 if i % 2 else -1
        T.fio('volta', [(x - a * .060, .300), (x - a * .020, .262), (x + a * .070, .215), (x + a * .072, .145), (x + a * .010, .112), (x - a * .050, .140), (x - a * .038, .190), (x + a * .004, .186)], [.020, .034, .038, .034, .030, .025, .020, .012]); lob.append((x + a * .008, .184, 0 if a > 0 else pi, .046))
        T.fio('volta', [(x - a * .16, .150), (x - a * .11, .075), (x - a * .03, .056), (x + a * .05, .062), (x + a * .075, .085)], [.032, .030, .025, .019, .010]); lob.append((x + a * .075, .083, 1.1 if a > 0 else pi - 1.1, .044))
    T.tece(alto=.014, sobe=.013); veste(F, T, {'galho': '#b98a5a', 'volta': C['amarelo']}, .001, .62, .0026); W = T.larg(); q = np.clip(1.3 - np.hypot(((T.s / .024) % 1 - .5) * .024, T.t * W) / .0038, 0, 1) * T.m('galho'); risca(F, q, .0014, .65)
    for x, y, a, k in lob:
        for j in (-1, 1, 0): m = F.mascara(lambda c_, p: c_.drawPath(mo.fita(mo.poe(mo.bez((-.1, 0), (.35, .04 * j), (.70, .10 * j), (1.0, .34 * j), 12), x, y, a + j * .95, k), [.12 * k, .40 * k, .46 * k, .08 * k]), p)); F.z = np.where(m > .5, .015 + F.secao(m, 'folha', .007) * .009, F.z); tinge(F, m, C['vermelho'], .95, .5)
    for i in range(n): corvo(F, i * U + (.020 if i % 2 else -.020), .090, .262, bool(i % 2), base=.018, alto=.020)
    return of.acaba(F, .42, .30)


FAIXAS = [('corvos', .40, corvos), ('soleira', .30, soleira), ('entalhe', .40, entalhe), ('frechal', .36, frechal), ('batente', .26, batente), ('degrau', .15, degrau), ('cordao', .08, cordao)]
def faixas(P): return of.empilha(FAIXAS, px_(1024), L, 'faixas', P)


# ------------------------------ what tiles ------------------------------
def pranchas(lado, pix, largs, cores, seed, em_pe=False, ripa=0., enxo=0., frincha=.004, tortas=.0012, topo=0, prego=(), polida=0., anel=.013, k=.55, asp=.66, zf=.0009, nos=.8, friso=0.):
    """A square of boards, each its own piece of a tree. largs: their widths (made to fill it); em_pe: upright; ripa: how far each laps the next; enxo: the depth of the adze's bites;
    topo: how many boards end in the sheet (butted); prego: [(how far along, rows)]; friso: a bead run along the edge."""
    F = Folha(lado, lado, pix / lado, 2, True, True, cores[0], asp, seed, W=pix, H=pix); s = 2; N = F.ny // s; px = F.px / s; r = np.random.default_rng(seed); e = np.r_[0, np.cumsum(largs)]; e = np.round(e / e[-1] * N).astype(int); Z, Cc, Rr, Me = np.zeros((N, N), np.float32), np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32), np.zeros((N, N), np.float32); X = (np.arange(N) + .5) / px; cabos = set(r.permutation(len(e) - 1)[:topo].tolist())
    for i, (a, b) in enumerate(zip(e[:-1], e[1:])):
        h = b - a; H = h / px; y = ((np.arange(h) + .5) / px)[:, None]; nn = [(r.uniform(0, lado), r.uniform(.2, .8) * H, r.uniform(.007, .017)) for _ in range(r.poisson(nos))]; t, fi, no, _ = lenho(h, N, px, px, seed * 100 + i, anel * r.uniform(.8, 1.3), nn, r.uniform(.8, 1.5), .75, r.uniform(.25, .75) * H if r.random() < .75 else None); cor = lin(hexa(cores[int(r.integers(0, len(cores)))])) * r.uniform(.86, 1.12); n = ruido(h, N, .25 * px, seed * 100 + i + 50, 3, wy=False)
        c = cor * (1 - np.clip(t * k + no * .60 + np.clip(-fi, 0, 1) * .22, 0, 1) * .66)[..., None] * (1 + fi * .10 + n * .16)[..., None]; bo = ruido(8, N, .14 * px, seed * 100 + i + 60, 3)[4] * tortas; d = np.minimum(y - np.maximum(bo, 0), H - y - np.maximum(-bo, 0)); z = t * zf + fi * zf * .4 - (y / H - .5) ** 2 * .0035 + (ripa * (y / H) if ripa else 0) + r.uniform(-.001, .001)
        if enxo: nf_ = max(2, int(round(H / .085))); v_ = y / H * nf_ + ruido(h, N, .30 * px, seed * 100 + i + 71, 2, wy=False) * .35; fila = np.floor(v_); K_ = round(lado / .105); u = X[None] * K_ / lado + ruido(h, N, .16 * px, seed * 100 + i + 70, 2, wy=False) * .45 + (fila * .618 + i * .37) % 1; w_, vv = u % 1, v_ % 1; fo = np.clip(.55 + n * 1.3, 0, 1); z = z + enxo * ((w_ - .5) ** 2 * 3.2 + (vv - .5) ** 2 * 1.4) * fo; c = c * (1 + .16 * (w_ - .5) * fo)[..., None]
        if friso: q = np.abs(y - friso * 1.9); z = z + np.where(q < friso, np.sqrt(np.maximum(1 - (q / friso) ** 2, 0)) * friso * .75, 0) - np.exp(-((q - friso * 1.2) / (friso * .28)) ** 2) * friso * .45; c = c * (1 - .5 * np.exp(-((q - friso * 1.2) / (friso * .3)) ** 2))[..., None]
        if i in cabos: x0 = r.uniform(.1, .9) * lado; comp = r.uniform(.38, .62) * lado; dx = np.minimum(*(np.abs((X - q + lado / 2) % lado - lado / 2) for q in (x0, x0 + comp)))[None]; d = np.minimum(d, dx + 0 * y); peca = ((X - x0) % lado < comp)[None]; c = np.where(peca[..., None], c, c[::-1] * 1.13); z = np.where(peca, z, z[::-1] + .0008)
        j = 1 - suave(frincha * .35, frincha, d); z = z - j * .010 - np.exp(-d / .006) * .0018; c = c * (1 - j * .93)[..., None] * (1 - np.exp(-d / .012) * .30)[..., None]; rr = asp - t * .10 + fi * .05 + j * .2 - polida * np.clip(.6 + n, 0, 1) * (1 - t * .5); M_ = np.zeros((h, N), np.float32)
        for xp, nf in prego:
            for q in range(nf):
                xx, yy = xp * lado + r.uniform(-.008, .008) + (.016 if (i + q) % 2 else 0), H * (q + 1) / (nf + 1) + r.uniform(-.006, .006); dd = np.hypot((X[None] - xx + lado / 2) % lado - lado / 2, y - yy); m = np.clip((.0085 - dd) * px + .5, 0, 1); z = z + m * .0028 * np.sqrt(np.clip(1 - (dd / .0095) ** 2, 0, 1)) - np.exp(-((dd - .0105) / .003) ** 2) * .0012; u_ = np.exp(-np.maximum(dd - .006, 0) / .010) * .5 * np.exp(-0 * y); c = c * (1 - u_ * (1 - m))[..., None]; c = c + (lin(hexa('#5a5856')) * (1 + n * .4)[..., None] - c) * m[..., None]; rr = rr + (.48 - rr) * m; M_ = np.maximum(M_, m)
        Z[a:b], Cc[a:b], Rr[a:b], Me[a:b] = z, c, rr, M_
    if em_pe: Z, Rr, Me = (np.rot90(q) for q in (Z, Rr, Me)); Cc = np.rot90(Cc)
    up = lambda a: np.repeat(np.repeat(a, s, 0), s, 1); F.z, F.c, F.r, F.m = up(Z).copy(), up(np.clip(Cc, 0, 1)).copy(), up(np.clip(Rr, .12, 1)).copy(), up((Me > .5).astype(np.float32)).copy(); return F


def prancha(P):
    F = pranchas(2.4, px_(1024), [.24, .30, .21, .27, .19, .31, .25, .22, .28, .23], ['#6a4329', '#5a3822', '#764c2e', '#633e26'], 201, True, enxo=.0042, frincha=.005, friso=.007, prego=((.12, 2), (.62, 2)), anel=.012); F.gasta(k_po=.35, k_qu=.22); P.tile('prancha', 'prancha', (2.4, 2.4)); return F.assa()


def tabua_chao(P):
    F = pranchas(2.8, px_(1024), [.38, .30, .43, .34, .40, .29, .36, .42], ['#93714c', '#87653f', '#9c7b55', '#7e5f3e'], 211, frincha=.006, topo=5, prego=((.18, 2), (.68, 2)), polida=.22, anel=.016, asp=.62, nos=1.1); g = np.clip(ruido(F.ny, F.nx, .5 * F.px, 212, 3) + .1, 0, 1); F.c *= (1 + (g - .3) * .16)[..., None]; F.gasta(k_po=.40, k_qu=.18); P.tile('tabua-chao', 'tabua-chao', (2.8, 2.8)); return F.assa()


def tabua_teto(P):
    F = pranchas(2.4, px_(512), [.20, .24, .18, .22, .25, .19, .21, .23, .20, .24], ['#c08f58', '#b98650', '#cb9c66', '#b07d49'], 221, ripa=.012, frincha=.005, topo=3, anel=.015, k=.42, nos=.9, prego=((.3, 1), (.8, 1))); F.gasta(k_po=.30, k_qu=.18); P.tile('tabua-teto', 'tabua-teto', (2.4, 2.4)); return F.assa()


def junco(P):
    """Rushes strewn on the floor: six layers of stems, most of them lying one way, a little green left in some; the dark of the boards far below."""
    l = 1.6; F = Folha(l, l, px_(512) / l, 3, True, True, '#2c2116', .85, 231, W=px_(512), H=px_(512)); r = np.random.default_rng(232); CO = [hexa(q) for q in ('#a8915c', '#b9a26a', '#8f7d4c', '#9a8a52', '#7f7a45', '#c4ad78', '#86703f')]
    for cam in range(7):
        J = []
        for _ in range(210): a = r.normal(.35 + .5 * (cam % 2), .42) + (pi if r.random() < .5 else 0); Lh = r.uniform(.22, .62); x, y = r.uniform(0, l, 2); cu = r.normal(0, .16) * Lh; d = np.array([cos(a), sin(a)]); n = np.array([-d[1], d[0]]); o = np.array([x, y]); J.append((mo.bez(o, o + d * Lh * .33 + n * cu, o + d * Lh * .66 + n * cu * r.uniform(-.5, 1.4), o + d * Lh, 14), r.uniform(.0085, .0150), CO[int(r.integers(0, 7))] * r.uniform(.78, 1.1)))
        def cor(c, p, k=1.):
            for Q, w_, co in J: p.setColor(skia.Color(*(int(min(1, max(0, v)) * 255) for v in co))); c.drawPath(mo.fita(Q, [w_ * k, w_ * k, w_ * .5 * k], (1, 1)), p)
        A = F.mascara(cor, cor=True); m = A[..., 3]; cen = F.mascara(lambda c, p: [c.drawPath(mo.fita(Q, [w_ * .34, w_ * .34, w_ * .16]), p) for Q, w_, _ in J]); som = np.clip(borra(m, .006 * F.px, True, True) * 1.7, 0, 1) * (1 - m); F.c *= (1 - som * .34)[..., None]; F.c += (lin(A[..., :3]) - F.c) * m[..., None]; F.c *= (1 + cen * .16)[..., None]; F.c *= (.90 + .035 * cam); F.z = np.where(m > .5, F.z * .6 + .0022 + .0034 * F.secao(m, 'redondo', .0045), F.z)
    F.r[:] = np.clip(.74 - (F.c.mean(-1) - .2) * .3, .5, .9); F.gasta(k_po=.45, k_qu=.15); P.tile('junco', 'junco', (l, l)); return F.assa()


# ------------------------------ the great beast ------------------------------
LADO, ALTO, MOLD = 2.4, 1.6, .115


def grande_bicho(P):
    """Carved and painted on oak: a great maned beast strides through the coils of a serpent, turns its head on its own back and has the serpent across its jaws; its
    mane and its tail go off in tendrils that end in leaves; a raven has come down on its back, a small green snake threads the whole, and ferns grow at its feet."""
    F = Folha(LADO, ALTO, 853, 2, False, False, C['carvalho'], .6, 301, W=px_(2048), H=px_(1024)); madeira(F, '#5a3a22', seed=302, anel=.019, nos=[(.42, .30, .016), (1.98, .74, .013)], z=.0008); w, h, a = LADO, ALTO, MOLD
    X, Y = (np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py; d = np.minimum.outer(np.minimum(Y, h - Y), np.minimum(X, w - X)); campo = np.clip((d - a) * F.py + .5, 0, 1).astype(np.float32); tinge(F, campo, C['vermelho'], .93, .8); n = ruido(F.ny, F.nx, .30 * F.px, 303, 4, wx=False, wy=False); F.c *= (1 - campo * (.44 + n * .22))[..., None]; F.z += np.where(d < a, .016, 0)
    AM, CO, OUT = '#d19c3c', '#d8cdb0', '#b98a5a'; T = Trama(F)
    # the beast
    T.fio('longeM', [(1.64, .92), (1.86, .90), (2.02, .74), (1.965, .60)], [.20, .150, .092, .070]); T.fio('longeP', [(.66, .82), (.46, .66), (.44, .46), (.345, .285)], [.26, .165, .092, .070])
    T.fio('corpo', [(.60, .74), (.74, .86), (.96, .90), (1.22, .87), (1.45, .885), (1.62, .985), (1.70, 1.150), (1.625, 1.300), (1.470, 1.345), (1.360, 1.325)], [.20, .330, .270, .215, .270, .345, .275, .210, .175, .165])
    T.fio('mao', [(1.60, .92), (1.72, .70), (1.625, .50), (1.686, .310), (1.694, .262)], [.24, .175, .108, .084, .050]); T.fio('pe', [(.70, .80), (.66, .60), (.86, .455), (.800, .285)], [.31, .200, .104, .078])
    T.fio('cauda', [(.56, .80), (.40, .90), (.255, .82), (.20, .64), (.30, .52), (.46, .60), (.56, .76), (.50, 1.00), (.34, 1.10), (.235, 1.02)], [.075, .066, .058, .052, .046, .042, .038, .034, .030, .020])
    # the serpent, from its tail to its head; the mane's tendrils
    T.fio('serpe', [(2.205, .92), (2.165, 1.14), (1.985, 1.235), (1.80, 1.130), (1.60, 1.085), (1.395, 1.080), (1.255, .930), (1.300, .660), (1.480, .455), (1.760, .420), (1.980, .470), (2.120, .365), (2.040, .235), (1.840, .225), (1.500, .325), (1.180, .280), (1.020, .420), (1.050, .700), (1.075, .960), (1.035, 1.180), (1.000, 1.350), (.850, 1.430), (.680, 1.385), (.625, 1.250)], [.016, .040, .056, .066, .074, .080, .084, .086, .086, .084, .080, .078, .078, .080, .084, .088, .090, .088, .084, .080, .076, .072, .066, .062])
    T.fio('crina', [(1.690, 1.240), (1.820, 1.395), (1.980, 1.430), (2.100, 1.350), (2.060, 1.225), (1.940, 1.175)], [.022, .040, .050, .046, .040, .034, .026, .012]); T.fio('crinb', [(1.560, 1.330), (1.500, 1.440), (1.350, 1.462), (1.225, 1.405), (1.215, 1.290), (1.300, 1.180), (1.420, 1.165)], [.050, .040, .032, .028, .025, .022, .010])
    T.fio('fina', [(2.215, .600), (2.160, .780), (2.040, .870), (1.900, .780), (1.820, .600), (1.690, .520), (1.560, .600), (1.500, .690), (1.400, .670), (1.320, .560), (1.220, .480), (1.130, .560), (1.040, .640), (.945, .600), (.830, .520), (.700, .470), (.600, .520), (.540, .420), (.590, .320), (.560, .240)], [.010, .022, .028, .031, .032, .033, .033, .033, .033, .033, .033, .033, .033, .032, .031, .030, .029, .028, .026, .024])
    for i, (x, y, dx, dy) in enumerate(((1.735, .985, .19, .045), (1.760, 1.065, .20, .075), (1.755, 1.150, .19, .115), (1.720, 1.230, .165, .150), (1.655, 1.300, .13, .150))): T.fio('juba', [(x - .05, y - .02), (x + dx * .45, y + dy * .25), (x + dx * .95, y + dy * .75), (x + dx * 1.02, y + dy * 1.25), (x + dx * .80, y + dy * 1.38), (x + dx * .74, y + dy * 1.02)], [.070, .062, .046, .034, .024, .010], cruza=False, nivel=.0005 * (i % 2))
    T.tece(alto=.021, sobe=.026, secao=.60); d0 = T.cheio > .5; F.z = np.where(d0, .002 + T.z, F.z); roda = np.clip(borra(T.cheio, .006 * F.px, False) * 2, 0, 1) * (1 - T.cheio); F.c *= (1 - roda * .55)[..., None]
    CORES = {'corpo': AM, 'longe': '#ab7c36', 'mao': AM, 'pe': AM, 'cauda': AM, 'serpe': '#5d7f8c', 'crin': CO, 'juba': '#b5822f', 'fina': '#8d9660'}
    for n_, c in CORES.items(): tinge(F, T.m(n_), c, .94, .54)
    W = T.larg(); at = np.abs(T.t); mb = np.maximum(np.maximum(T.m('corpo'), T.m('mao')), np.maximum(T.m('pe'), T.m('longe'))); cd = T.m('cauda'); sp = T.m('serpe'); borda = (1 - at) * W       # (metres from the ribbon's edge)
    ris = lambda q, f=.0024, k=.85: risca(F, np.clip(q, 0, 1), f, k); fio_ = lambda x, l: np.clip(1.25 - np.abs(x) / (l * .5), 0, 1)
    ris(fio_(borda - .0125, .0042) * (mb + cd * (W > .016))); ris(fio_(borda - .0200, .0026) * mb * .9, .0016, .7)
    # the body: rows of locks combed back along it, longer on the neck; a string of beads down the back
    u = T.s / .040; dentro = np.clip((borda - .026) / .003, 0, 1); lado = np.sign(T.t); v = (W - borda) / .026; f = np.floor(v + .5); fase = (u + f * .5 + (v - f) * 0 - (np.abs(v - f) * 2) ** 1.6 * .42) % 1; mecha = fio_((fase - .5) * .040, .0040) * dentro; ris(mecha * T.m('corpo') * (f > 0), .0024, .62); F.z += np.clip(fase, 0, 1) * .0030 * dentro * T.m('corpo')
    ris(fio_(((T.s / .034) % 1 - .5) * .034, .0034) * dentro * (T.m('mao') + T.m('pe') + T.m('longe')), .0020, .55)
    q = np.clip(1.3 - np.hypot(((T.s / .030) % 1 - .5) * .030, T.t * W) / .0085, 0, 1) * T.m('corpo'); F.z += q * .0050; F.pinta(q, CO, .92, .5)
    # the serpent's scales, its belly a paler stripe with bars
    e = .030; a1, b1 = T.s / e, T.t * W / (e * .62); fb = np.floor(b1 + .5); x_ = (a1 + (fb % 2) * .5) % 1 - .5; esc = fio_(np.hypot(x_ * e, (b1 - fb) * e * .62) - e * .40, .0040) * (x_ > -.12); costas = np.clip((T.t + .34) * 40, 0, 1); ris(esc * sp * costas * (borda > .007), .0020, .62); ris(fio_((T.t + .36) * W, .0036) * sp, .002, .8); q = sp * (1 - costas); tinge(F, q, CO, .92, .5); ris(fio_(((T.s / .019) % 1 - .5) * .019, .0034) * q, .0016, .6); q = np.clip(1.4 - np.hypot(x_ * e, (b1 - fb) * e * .62) / .0052, 0, 1) * sp * costas * (np.abs(fb) < 1); F.pinta(q, AM, .85, .5)
    ris(fio_(borda - .0075, .0030) * (T.m('crin') + T.m('juba') + T.m('fina')) * (W > .011)); ris(fio_(((T.s / .024) % 1 - .5) * .024, .0040) * T.m('fina') * (at < .45), .0018, .6); ris(fio_(T.t * W, .0030) * T.m('juba') * (W > .014), .0018, .6); F.c *= (1 - T.junta(.006) * .66)[..., None]; F.c *= (1 - np.clip(at - .82, 0, 1) * 2.8 * T.cheio)[..., None]
    # shoulder and hip: a great spiral on a boss, three lobes springing from it
    for x, y, r, a0, v in ((1.600, .925, .118, 2.5, -1.9), (.700, .815, .122, .7, 1.9)):
        m = F.mascara(lambda c, p: mo.disco(c, p, x, y, r)); z0 = F.z.copy(); F.z = np.where(m > .5, .030 + F.secao(m, 'redondo', r * .9) * .016, F.z); tinge(F, m, AM, .95, .52); ro = np.clip(borra(m, .004 * F.px, False) * 2, 0, 1) * (1 - m); F.c *= (1 - ro * .6)[..., None]; junta(F, x, y, r * .90, a0, v, m, .085); ris(fio_(np.hypot(X[None] - x, Y[:, None] - y) - r * .93, .004)); mm = F.mascara(lambda c, p: mo.disco(c, p, x, y, r * .15)); F.z += F.secao(mm, 'redondo', r * .15) * .006; F.pinta(mm, C['vermelho'], .95, .5)
        esp = mo.espiral(x, y, r * .80, r * .22, a0 + v * .28, v * .86, 26); m2 = F.mascara(lambda c, p: [mo.disco(c, p, *q_, .0052) for q_ in esp[1::2]]) * m; F.z += m2 * .003; F.pinta(m2, CO, .9, .5)
    # feet, tail and tendrils end in what they are
    for x, y, g, k, v, c in ((1.965, .612, -1.9, .150, False, '#ab7c36'), (.345, .300, -.25, .150, False, '#ab7c36'), (1.690, .290, -.20, .165, False, AM), (.800, .290, -.20, .165, False, AM)): pata(F, x, y, g, k, c, v, .018, .017)
    def lobos(x, y, g, k, cor, n=3, alto=.012, base=.016):
        for j in range(n): g_ = g + (j - (n - 1) / 2) * .82; m = F.mascara(lambda c, p: c.drawPath(mo.fita(mo.poe(mo.bez((-.1, 0), (.35, .04), (.70, .22 * (j - 1)), (1.0, .34 * (j - 1)), 14), x, y, g_, k), [.20 * k, .42 * k, .46 * k, .10 * k]), p)); ro = np.clip(borra(m, .003 * F.px, False) * 2.2, 0, 1) * (1 - m); F.c *= (1 - ro * .5)[..., None]; F.z = np.where(m > .5, base + F.secao(m, 'folha', .16 * k) * alto, F.z); tinge(F, m, cor, .95, .54); q = F.mascara(lambda c, p: c.drawPath(mo.fita(mo.poe(mo.bez((0, 0), (.35, .04), (.62, .18 * (j - 1)), (.80, .25 * (j - 1)), 12), x, y, g_, k), [.05 * k, .03 * k]), p)); risca(F, q * m, .002, .7)
    lobos(.235, 1.02, -2.2, .115, AM); lobos(1.940, 1.175, 2.9, .080, CO); lobos(1.420, 1.165, -.10, .062, CO)
    # the raven on the beast's back, under the arch of the serpent
    corvo(F, .872, 1.050, .225, True)
    cabeca(F, .560, .250, -pi * .62, .100, '#8d9660', False, 1.2, base=.016, alto=.011)
    for x, k, g in ((.200, .20, .25), (.265, .15, -.35), (2.200, .20, .2), (2.120, .15, .75), (1.350, .13, -.25), (1.405, .16, .15), (1.460, .11, .55), (.985, .10, .3)): samambaia(F, x, a + .010, k, g)
    # the two heads
    cabeca(F, 1.385, 1.330, pi + .10, .335, AM, True, 1.9, base=.028, alto=.024, dentro=ROXO); m = T.m('serpe') * F.mascara(lambda c, p: mo.ret(c, p, .93, 1.20, 1.105, 1.50)); F.z = np.where((m > .5) & (T.s > 0), np.maximum(F.z * .55, .030 + (T.z - .010)), F.z) * 1.
    cabeca(F, .625, 1.262, -pi * .60, .215, '#5d7f8c', False, 1.35, base=.022, alto=.018, dentro=C['vermelho'], lingua=[(.40, -.12), (.80, -.10), (1.15, -.02), (1.40, -.16)])
    # the frame: a plait of three between two fillets, a boss in each corner
    G = Folha(w, h, 853, 2, False, False, '#ffffff', .6, 5, W=F.W, H=F.H); Q = Trama(G); m0 = a * .5
    for eixo, Lg, nn in ((0, w, 26), (1, h, 17)):
        for lado_ in (0, 1):
            for k in range(3):
                t = np.linspace(a * .9, Lg - a * .9, nn * 8); c_ = (m0 if lado_ == 0 else (h if eixo == 0 else w) - m0) + .024 * np.sin((t - a) / (Lg - 2 * a) * nn * 2 * pi / 1.5 + k * 2 * pi / 3); Q.fio('p%d' % k, np.stack([t, c_] if eixo == 0 else [c_, t], 1), .0190, cru=True)
    fm = (d < a).astype(np.float32); fu = ((d > .016) & (d < a - .016)).astype(np.float32); tinge(F, fu, TREVA, .85, .8); F.z -= fu * .010; Q.tece(alto=.010, sobe=.009); e = Q.cheio > .5; F.z = np.where(e, .007 + Q.z, F.z); tinge(F, Q.m('p0'), AM, .93, .55); tinge(F, Q.m('p1') + Q.m('p2'), OUT, .93, .55); risca(F, Q.sulco(0, .0028), .0018, .75); F.c *= (1 - Q.junta(.004) * .6)[..., None]
    for x in (m0, w - m0):
        for y in (m0, h - m0): m = F.mascara(lambda c, p: c.drawRoundRect(skia.Rect.MakeLTRB(x - .056, y - .056, x + .056, y + .056), .014, .014, p)); F.z = np.where(m > .5, .016 + F.secao(m, 'suave', .010) * .008, F.z); tinge(F, m, OUT, .95, .55); m = F.mascara(lambda c, p: mo.disco(c, p, x, y, .036)); F.z += F.secao(m, 'redondo', .036) * .012; tinge(F, m, C['vermelho'], .95, .5); junta(F, x, y, .033, .6, 1.6, m, .16)
    for q0 in (.0, a - .014): m = ((d >= q0) & (d < q0 + .014)).astype(np.float32); F.z += F.secao(m, 'redondo', .006) * .006; tinge(F, m, MEL, .8, .55)
    F.mao(.0004, .03); F.gasta(k_po=.42, k_qu=.34); P.mural('grande-bicho', 'grande-bicho', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012, .035))


def corvo(F, x, y, k, vira=False, base=.012, alto=.016):
    """A raven at rest, k tall: the heavy bill, the shaggy throat, the long folded wing with its quills, the wedge of the tail. Its feet at (x, y)."""
    s = -1 if vira else 1; P = lambda p: mo.poe(np.asarray(p, float) * [s, 1], x, y, 0, k); cur = lambda p, m=8: mo.curva(np.asarray(p, float), m); via_ = lambda q: F.mascara(lambda c, p: c.drawPath(mo.via(P(q), True), p)); fio_ = lambda q, w_: F.mascara(lambda c, p: c.drawPath(mo.fita(P(q), np.multiply(w_, k)), p)); PR, AZ = '#2b2a30', '#4a5566'
    def poe(m, cor, a, sob=True, b=0.):
        if sob: ro = np.clip(borra(m, .003 * F.px, F.em_x) * 2.2, 0, 1) * (1 - m); F.c *= (1 - ro * .5)[..., None]
        F.z = np.where(m > .5, base + b + F.secao(m, 'redondo', .05 * k + .004) * alto * a, F.z); tinge(F, m, cor, .96, .45)
    for q in ([(.02, .30), (.03, .10), (.02, .0)], [(-.07, .30), (-.05, .12), (-.06, .0)]): poe(fio_(q, [.09, .045, .04]), '#3a3230', .5)
    for x0 in (.02, -.06): poe(F.mascara(lambda c, p: [c.drawPath(mo.fita(P([(x0, .02), (x0 + dx, .0 + dy)]), .026 * k), p) for dx, dy in ((.12, -.01), (.09, -.045), (-.08, -.02))]), '#3a3230', .4)
    poe(via_(np.vstack([cur([(-.34, .34), (-.62, .10), (-.74, -.06)]), cur([(-.64, -.10), (-.50, -.02), (-.26, .20)])])), PR, .6)
    poe(via_(np.vstack([cur([(-.30, .38), (-.22, .62), (-.04, .80), (.08, .95), (.20, 1.0), (.33, .95), (.385, .86)]), cur([(.36, .80), (.32, .72), (.30, .52), (.20, .32), (.04, .21), (-.14, .20), (-.30, .30)])])), PR, 1.)
    poe(via_(np.vstack([cur([(.345, .925), (.47, .925), (.58, .860), (.615, .785)]), cur([(.57, .815), (.46, .825), (.36, .815)])])), '#1f1c1c', .8); m = fio_([(.35, .865), (.47, .872), (.58, .820)], .014); risca(F, m, .002, .9, '#6c6a70')
    poe(via_(np.vstack([cur([(.06, .70), (-.10, .66), (-.26, .46), (-.46, .20), (-.64, .0)]), cur([(-.50, .02), (-.30, .14), (-.06, .28), (.08, .44), (.10, .60)])])), '#34353f', .7, b=.006)
    for i in range(6): t = i / 5; m = fio_(mo.bez((-.02 - .05 * t, .60 - .22 * t), (-.16 - .02 * t, .46 - .17 * t), (-.30 + .02 * t, .28 - .10 * t), (-.52 + .13 * t, .08 + .02 * t), 14), [.010, .020, .012]); risca(F, m, .0022, .8, '#121116')
    for i in range(5): m = fio_([(.02 - .055 * i, .62 - .075 * i), (.055 - .055 * i, .56 - .075 * i), (.02 - .055 * i, .50 - .07 * i)], .012); risca(F, m, .0016, .8, AZ)
    for i in range(4): m = fio_([(.315 - .012 * i, .74 - .055 * i), (.27 - .012 * i, .69 - .055 * i), (.28 - .012 * i, .655 - .055 * i)], [.016, .006]); risca(F, m, .0014, .8, AZ)
    m = F.mascara(lambda c, p: mo.disco(c, p, *P([(.255, .885)])[0], .034 * k)); F.pinta(m, '#d8b05a', 1, .4); m = F.mascara(lambda c, p: mo.disco(c, p, *P([(.262, .885)])[0], .019 * k)); F.pinta(m, '#0d0b0b', 1, .3)


def samambaia(F, x, y, k, g=0., cor='#6f8450', base=.004, alto=.010):
    """A fern: a bending stem, its leaflets in pairs, shorter to the tip, which is still rolled."""
    E = mo.poe(mo.bez((0, 0), (.02, .40), (.10, .80), (.36, 1.0), 30), x, y, 0, k); E = mo.poe((E - [x, y]), x, y, -g, 1); D_ = np.gradient(E, axis=0); A_ = np.arctan2(D_[:, 1], D_[:, 0]); L_ = []
    for i in range(3, 28, 2):
        t = i / 29; c_ = .30 * k * (sin(pi * min(1, t * .92 + .16)) ** .8)
        for s in (1, -1): L_.append(mo.fita(mo.poe(mo.bez((0, 0), (.35, .05 * s), (.7, .03 * s), (1, -.06 * s), 8), E[i, 0], E[i, 1], A_[i] + s * 1.12, c_), [.10 * c_, .26 * c_, .22 * c_, .02 * c_]))
    m = F.mascara(lambda c, p: [c.drawPath(q, p) for q in L_]); ro = np.clip(borra(m, .0025 * F.px, F.em_x) * 2, 0, 1) * (1 - m); F.c *= (1 - ro * .4)[..., None]; F.z = np.where(m > .5, np.maximum(F.z, 0) * .3 + base + F.secao(m, 'folha', .006) * alto, F.z); tinge(F, m, cor, .95, .6); q = F.mascara(lambda c, p: [c.drawPath(mo.fita(E, [.05 * k, .03 * k, .02 * k]), p), c.drawPath(mo.fita(mo.espiral(E[-1, 0] + .02 * k, E[-1, 1] - .05 * k, .06 * k, .012 * k, pi / 2 + .4, -1.2), .022 * k), p)]); F.z = np.where(q > .5, base + alto * 1.15, F.z); tinge(F, q, '#a9a862', .95, .6)


# ------------------------------ the long tapestry ------------------------------
import figura as fg, gente as ge
from relevo import figuras
from afresco import Quadro
LA = dict(ground=C['la'], preto='#2a2422', azul='#35557a', claro='#6f8fa8', vermelho='#a03a28', rosa='#c0694c', amarelo='#cf9a36', palha='#e3c37e', verde='#4d6b45', limo='#8a9a5c', branco='#ece2cc', marrom='#6b452b', mel='#a8733f', cinza='#8d8a84', ferro='#aeb0ac', pele='#dcb08a')
_t = lambda a, b, c: (LA.get(a, a), LA.get(b, b), LA.get(c, c))
PELOS = dict(baio=_t('#b97a45', '#96562e', '#6a3a20'), preto=_t('#5a5a66', '#3a3942', '#232127'), tordo=_t('#d8d2c2', '#b3aea2', '#827d74'), amarelo=_t('#e8c67c', '#cf9a4a', '#96672c'), azul=_t('#7f9db2', '#4f7291', '#304d6b'), castanho=_t('#94552f', '#713a20', '#4a2414'), branco=_t('#f4ecd9', '#dccfb4', '#a89a80'))
PANOS = dict(vermelho=_t('#bd5038', '#99321f', '#661f16'), azul=_t('#5f83a3', '#35557a', '#20364f'), amarelo=_t('#e6b957', '#c78f30', '#8b601e'), verde=_t('#7f9560', '#4f6b41', '#304429'), branco=_t('#f2e8d2', '#d5c7a9', '#9a8b70'), marrom=_t('#8f6340', '#6b452b', '#432a1b'), cinza=_t('#a9a59b', '#7f7b74', '#55524e'))


class La:
    """The woollen wall-hanging, a length of it: flat grounds of dyed wool, a dark line laid round every shape as the needle lays it. What is drawn here is cloth from the start: seda()
    turns the drawing into threads."""
    def __init__(s, comp, alt, seed, W, H): s.F = Folha(comp, alt, W / comp, 2, True, False, LA['ground'], .92, seed, W=W, H=H); s.Q = Quadro(s.F); s.rng = np.random.default_rng(seed)
    def via(s, pts, cor, linha='preto', w_=.007, fecha=True):
        F = s.F; pp = mo.via(np.asarray(pts, float), fecha); m = F.mascara(lambda c, p: c.drawPath(pp, p)); F.pinta(m, LA.get(cor, cor))
        if linha: F.pinta(F.mascara(lambda c, p: c.drawPath(pp, mo.traca(p, w_, 1, 1))), LA.get(linha, linha))
        return m
    def fio(s, pts, larg, cor, linha=None, w_=.006):
        F = s.F
        if linha: m = F.mascara(lambda c, p: c.drawPath(mo.fita(np.asarray(pts, float), np.asarray(larg, float) + w_ * 2), p)); F.pinta(m, LA.get(linha, linha))
        m = F.mascara(lambda c, p: c.drawPath(mo.fita(np.asarray(pts, float), larg), p)); F.pinta(m, LA.get(cor, cor)); return m
    def disco(s, x, y, r, cor, linha='preto', w_=.006):
        if linha: s.F.pinta(s.F.mascara(lambda c, p: mo.disco(c, p, x, y, r + w_)), LA.get(linha, linha))
        m = s.F.mascara(lambda c, p: mo.disco(c, p, x, y, r)); s.F.pinta(m, LA.get(cor, cor)); return m


def escudo(T, x, y, r, a, b, tipo=0, ang=0.):
    """A round shield, painted: quarters, whirling arms, rings — an iron boss, a rim."""
    T.disco(x, y, r, a)
    if tipo == 0: T.F.pinta(T.F.mascara(lambda c, p: [c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), float(np.degrees(ang)) + 180 * k, 90, True, p) for k in (0, 1)]), LA.get(b, b))
    elif tipo == 1: [T.fio(mo.bez((x + r * .2 * cos(g), y + r * .2 * sin(g)), (x + r * .6 * cos(g), y + r * .6 * sin(g)), (x + r * .8 * cos(g + .5), y + r * .8 * sin(g + .5)), (x + r * .93 * cos(g + .9), y + r * .93 * sin(g + .9)), 10), [r * .12, r * .26, r * .3], b) for g in np.arange(6) * pi / 3 + ang]
    else: T.F.pinta(T.F.mascara(lambda c, p: c.drawCircle(x, y, r * .68, mo.traca(p, r * .2))), LA.get(b, b))
    T.F.pinta(T.F.mascara(lambda c, p: c.drawCircle(x, y, r * .97, mo.traca(p, .006))), LA['preto']); T.disco(x, y, r * .24, 'ferro')


def heroi(x, chao, e, faz, fem=0, vira=False, pose=None, cor='vermelho', capa=None, calca='marrom', cab=None, elmo=False, cabelo='louro', punhos='', manto=None, vista='lado', t=.3, sp=0., saia=.56, arma=None, esc=None, id_=None):
    return dict(x=x, chao=chao, e=e, faz=faz, fem=fem, vira=vira, pose=pose or {}, cor=cor, capa=capa, calca=calca, cab=cab or {}, elmo=elmo, cabelo=cabelo, punhos=punhos, manto=manto, vista=vista, t=t, sp=sp, saia=saia, arma=arma, esc=esc)


CABELOS = dict(louro=('#c9983f', '#8a5f24', '#e6c273'), ruivo=('#a4522a', '#6b2f18', '#cb7a48'), castanho=('#6b4327', '#402615', '#946442'), grisalho=('#b9b3a4', '#857f73', '#ddd8ca'))


def _pedidos(gs):
    out = []
    for i, g in enumerate(gs):
        q = dict(dict(grip=1, gripL=1), **g['pose']); out.append(dict(id=str(i), gente=g['faz'], t=g['t'] + 2.013, sp=g['sp'], fem=g['fem'], chao=0, pose=q, veste=[]))
    return out


def elmo_(T, x, y, g, k, vira):
    """A northern helmet: a pointed bowl, its band, the guard over the nose and cheeks."""
    s = -1 if vira else 1; P = lambda p: mo.poe(np.asarray(p, float), 0, 0, g, k) * [s, 1] + [x, y]; cur = lambda p: mo.curva(np.asarray(p, float), 7)
    T.via(P(np.vstack([cur([(.116, .040), (.104, .100), (.060, .165), (.000, .222), (-.060, .172), (-.108, .100), (-.122, .030)]), cur([(-.122, .030), (-.02, .052), (.116, .040)])])), 'ferro', w_=.006); T.fio(P(cur([(.118, .046), (-.02, .058), (-.124, .038)])), .024 * k, 'amarelo'); T.fio(P(cur([(.112, .055), (.135, .010), (.138, -.030)])), [.024 * k, .024 * k, .030 * k], 'amarelo'); T.fio(P(cur([(.000, .222), (.006, .140), (.010, .060)])), .014 * k, 'amarelo')


def onda_mar(T, x0, x1, y, amp=.020, passo=.16):
    """The sea as a weaver gives it: bands of blue that climb and fall, a white thread along each crest."""
    for k, (dy, cor) in enumerate(((0, 'claro'), (-.032, 'azul'), (-.064, 'claro'), (-.092, 'azul'))):
        xs = np.linspace(x0, x1, int((x1 - x0) * 90)); ra = np.clip(np.minimum(xs - x0, x1 - xs) / .30, 0, 1); ra = ra * ra * (3 - 2 * ra); ys = .070 + (y + dy + amp * np.sin(xs / passo * 2 * pi + k * 1.9) - .070) * ra; T.via(np.r_[np.stack([xs, ys], 1), [[x1, .055], [x0, .055]]], cor, None); T.fio(np.stack([xs, ys], 1), .008, 'branco' if k % 2 == 0 else 'preto')


def navio(T, x, y, L_, vela=('vermelho', 'branco'), vira=False, gente_=7, sopra=1.):
    """A long ship under sail: the clinker strakes, the stem and the stern curling up into a head and a tail, shields along her side, the striped sail with its ropes, the crew."""
    s = -1 if vira else 1; P = lambda p: np.asarray(p, float) * [s * L_, L_] + [x, y]; cur = lambda p, m=12: mo.curva(np.asarray(p, float), m)
    borda = lambda u: .055 + .20 * abs(u) ** 3.2; casco = lambda u: -.085 + .175 * abs(u) ** 2.6; us = np.linspace(-.92, .92, 60)
    # mast, ropes and sail first
    T.fio(P([(-.02, .04), (-.02, .70)]), .016 * L_ + .004, 'marrom', 'preto'); xs = np.linspace(-.27, .25, 9); top, pe = .665, .235; ba = lambda v: .085 * sopra * sin(pi * (.12 + .80 * v))
    def ponto(i, v): return (xs[i] * (1 + .10 * (1 - v)) + ba(1 - v) + .02, pe + (top - pe) * v - .018 * sin(pi * i / 8) * (1 - v))
    for u in (-.80, .78): T.fio(P([(-.02, .69), (u, borda(u) + .01)]), .0045, 'preto')
    for i in range(8): T.via(P([ponto(i, v) for v in np.linspace(0, 1, 12)] + [ponto(i + 1, v) for v in np.linspace(1, 0, 12)]), vela[i % 2], None)
    for v in (.25, .5, .75): T.fio(P([ponto(i, v) for i in range(9)]), .0045, 'preto')
    T.fio(P([ponto(0, v) for v in np.linspace(0, 1, 14)] + [ponto(i, 1) for i in range(1, 9)] + [ponto(8, v) for v in np.linspace(1, 0, 14)] + [ponto(i, 0) for i in range(7, -1, -1)]), .008, 'preto')
    T.fio(P([(-.335, .672), (.345, .672)]), .020 * L_ + .003, 'mel', 'preto'); [T.fio(P([ponto(i, 0), (-.62 + .04 * i, .10)]), .0040, 'preto') for i in (0, 8)]
    # the crew: heads and shoulders over the shields, one at the steering oar
    r = T.rng
    for i in range(gente_):
        u = -.60 + 1.20 * i / (gente_ - 1); yb = borda(u) + .030; k = L_ * .043; c = P([(u, yb + .058)])[0]; co = ['vermelho', 'verde', 'amarelo', 'azul', 'branco'][int(r.integers(0, 5))]; ca = CABELOS[['louro', 'ruivo', 'castanho', 'grisalho'][int(r.integers(0, 4))]][0]; T.via(np.vstack([mo.curva(np.array([(-1.25, -1.5), (-.95, -.75), (-.25, -.55), (.5, -.55), (1.05, -.8), (1.2, -1.5)]) * k + c, 6)]), co)
        T.via(mo.curva(np.array([(.62, .55), (.72, .1), (.98, -.10), (.70, -.25), (.62, -.9), (.10, -1.15), (-.5, -.6), (-.75, .1), (-.45, .75), (.15, .92)]) * [s * k, k] + c, 5, True), 'pele', w_=.005); T.via(mo.curva(np.array([(.66, -.28), (.80, -1.05), (.42, -1.55), (-.10, -.95), (.12, -.35)]) * [s * k, k] + c, 5, True), ca, None)
        if i % 3 != 1: T.via(np.array([(.85, .25), (.70, .75), (.10, 1.75), (-.60, .85), (-.90, .20)]) * [s * k, k] + c, 'ferro', w_=.005); T.fio(np.array([(.88, .28), (-.92, .22)]) * [s * k, k] + c, .006, 'amarelo')
        else: T.via(mo.curva(np.array([(.70, .50), (.30, 1.05), (-.55, .95), (-1.0, .2), (-.95, -.95), (-.45, -1.05), (-.42, .10)]) * [s * k, k] + c, 5, True), ca, w_=.005)
        T.disco(c[0] + s * .36 * k, c[1] + .02 * k, .0042, 'preto', None)
    # the hull in strakes
    pro = cur([(.86, .150), (.945, .245), (1.0, .36), (1.015, .47), (.985, .56)]); pop = cur([(-.86, .150), (-.95, .25), (-1.0, .37), (-.985, .475), (-.915, .525), (-.855, .485), (-.875, .435), (-.915, .445)]); T.fio(P(pro), np.linspace(.075, .042, len(pro)) * L_, 'mel', 'preto'); T.fio(P(pop), np.linspace(.070, .022, len(pop)) * L_, 'mel', 'preto')
    for q in range(5):
        f0, f1 = q / 5, (q + 1) / 5; T.via(P([(u, borda(u) + (casco(u) - borda(u)) * f0) for u in us] + [(u, borda(u) + (casco(u) - borda(u)) * f1) for u in us[::-1]]), ['amarelo', 'mel', 'marrom', 'mel', 'marrom'][q], w_=.0055)
    cores = [('vermelho', 'branco'), ('amarelo', 'preto'), ('azul', 'branco'), ('branco', 'vermelho'), ('preto', 'amarelo'), ('verde', 'palha')]
    for i in range(9): u = -.66 + 1.32 * i / 8; c = P([(u, borda(u) + .002)])[0]; escudo(T, *c, .062 * L_, *cores[(i * 5 + int(vira)) % 6], tipo=i % 3, ang=i * .7)
    T.fio(P([(-.78, .20), (-.80, .02), (-.84, -.17)]), np.array([.016, .018, .050]) * L_, 'marrom', 'preto')
    # her head
    q0 = P([(.985, .56)])[0]; bicho(T, *q0, (pi - .80 if vira else .80), .165 * L_, vira, 'mel')


def bicho(T, x, y, g, k, vira, cor):
    """A dragon's head in wool, looking along g."""
    s = -1 if vira else 1; g_ = (pi - g) if vira else g; P = lambda p: mo.poe(np.asarray(p, float), 0, 0, g_ - .55, k) * [s, 1] + [x, y]; cur = lambda p: mo.curva(np.asarray(p, float), 7)
    for i in range(4): T.fio(P(mo.bez((-.10 - .16 * i, .12 - .12 * i), (-.36 - .16 * i, .30 - .10 * i), (-.60 - .12 * i, .22 - .12 * i), (-.56 - .12 * i, .02 - .14 * i), 12)), np.array([.12, .09, .05]) * k, 'vermelho', 'preto', .004)
    T.fio(P(cur([(.40, -.10), (.70, -.14), (1.00, -.02), (1.18, -.14)])), np.array([.09, .07, .03]) * k, 'vermelho')
    T.via(P(np.vstack([cur([(-.20, .22), (.10, .30), (.36, .27), (.60, .15), (.86, .17), (1.02, .32), (.94, .46), (.80, .38)]), cur([(.90, .34), (1.12, .22), (1.06, .04), (.80, .0), (.46, -.06), (.30, -.12)]), cur([(.56, -.22), (.80, -.24), (.98, -.16), (1.04, -.30), (.80, -.38), (.46, -.38), (.10, -.34), (-.20, -.22)])])), cor, w_=.006); T.disco(*P([(.36, .11)])[0], .070 * k, 'branco', 'preto', .004); T.disco(*P([(.38, .11)])[0], .030 * k, 'preto', None)


def arvore(T, x, y, h, seed=1, folhas=('verde', 'limo'), largo=.42):
    """The great tree: a braided trunk, the boughs bending out and up in pairs, each carrying its leaves; roots that coil."""
    F = T.F; r = np.random.default_rng(seed); W = Trama(F)
    for k in range(3): W.fio('t%d' % k, [(x + .030 * h * sin(j * 1.25 + k * 2 * pi / 3) * (1 - j / 14), y + h * (.02 + .62 * j / 10)) for j in range(11)], .040 * h)
    for s in (1, -1): W.fio('r', [(x + s * .01, y + .06 * h), (x + s * .07 * h, y + .0 * h), (x + s * .17 * h, y + .01 * h), (x + s * .24 * h, y + .045 * h), (x + s * .19 * h, y + .075 * h)], [.034 * h, .030 * h, .024 * h, .018 * h, .008 * h]); W.fio('r', [(x, y + .10 * h), (x + s * .10 * h, y + .055 * h), (x + s * .20 * h, y - .02 * h), (x + s * .32 * h, y - .012 * h)], [.028 * h, .024 * h, .018 * h, .006 * h])
    gal = []
    for i, (f, L_) in enumerate(((.24, .92), (.36, 1.0), (.48, .92), (.60, .70), (.66, .44))):
        for s in (1, -1): q = [(x, y + h * (f - .05)), (x + s * largo * h * .35 * L_, y + h * (f + .02)), (x + s * largo * h * .72 * L_, y + h * (f + .10)), (x + s * largo * h * .98 * L_, y + h * (f + .23 + .03 * i)), (x + s * largo * h * .80 * L_, y + h * (f + .29 + .02 * i))]; W.fio('g', q, [.026 * h, .020 * h, .015 * h, .011 * h, .006 * h]); gal.append((liso(q, .004), s))
    W.tece(.01, .01); m = W.cheio; F.pinta(F.mascara(lambda c, p: None), '#000000'); ct = np.clip(borra(m, .0035 * F.px) * 3, 0, 1); F.pinta(ct, LA['preto']); F.pinta(m, LA['marrom']); F.pinta(W.m('t1'), LA['mel']); F.pinta(W.m('t2'), LA['amarelo']); F.pinta(W.junta(.004), LA['preto'], .9); q = np.clip((np.abs(W.t) - .70) * 8, 0, 1) * W.m('t'); F.pinta(q, LA['preto'], .8)
    for j, (P, s) in enumerate(gal):
        n = len(P); passos = range(int(n * .30), n - 2, int(.030 * h / .004))
        for i, p0 in enumerate(passos):
            d = P[min(p0 + 3, n - 1)] - P[p0 - 3]; a = atan2(d[1], d[0]) + (1 if i % 2 else -1) * r.uniform(.75, 1.05); lf = h * r.uniform(.050, .066); T.fio(mo.poe(mo.bez((0, 0), (.35, .05), (.7, .05), (1, 0), 10), *P[p0], a, lf), [.10 * lf, .42 * lf, .40 * lf, .05 * lf], folhas[int(r.random() < .45)], 'preto', .0035)
        T.disco(*P[-1], .013 * h, 'vermelho', 'preto', .004)
    return gal


def corvo_la(T, x, y, k, vira=False, voa=False, asa=0.):
    s = -1 if vira else 1; P = lambda p: np.asarray(p, float) * [s * k, k] + [x, y]; cur = lambda p, m=7: mo.curva(np.asarray(p, float), m)
    if voa:  # (on the wing: the near wing up, fingers spread, the far one behind)
        for lado, cor in ((-1, '#3a4452'), (1, 'preto')):
            o = np.array([.02 + .10 * lado, .10]); pen = [np.array([-.20 - .20 * i + .22 * lado, .98 - .135 * i + .0 * lado]) for i in range(6)]; T.via(P(np.vstack([[o + [.10, -.02]], cur([o + [.12, .20], [.10 + .2 * lado, .62], pen[0]])] + [np.vstack([pen[i], pen[i] * .84 + o * .16 + [-.05, -.05], ]) for i in range(1, 6)] + [[o + [-.30, -.04]]])), cor, 'claro' if lado > 0 else 'preto', .004)
        T.via(P(np.vstack([cur([(-.98, -.08), (-.70, .02), (-.30, .12), (.10, .17), (.34, .20), (.48, .14)]), cur([(.52, .10), (.80, .02), (.56, .02), (.44, .0), (.20, -.10), (-.20, -.12), (-.66, -.12), (-1.02, -.22)])])), 'preto', 'claro', .004); T.disco(*P([(.40, .11)])[0], .026 * k, 'amarelo', None); return
    for x0 in (0, -.10): T.fio(P([(x0, .26), (x0 + .02, .0)]), .030 * k, 'amarelo'); T.fio(P([(x0 - .06, .0), (x0 + .12, .0)]), .028 * k, 'amarelo')
    T.via(P(np.vstack([cur([(-.74, -.02), (-.50, .30), (-.28, .60), (-.04, .80), (.08, .95), (.20, 1.0), (.33, .95)]), cur([(.46, .93), (.60, .85), (.62, .78), (.48, .81), (.36, .80)]), cur([(.32, .72), (.30, .52), (.18, .30), (.0, .21), (-.26, .20), (-.52, .02)])])), 'preto', 'claro', .004); T.via(P(np.vstack([cur([(.05, .66), (-.14, .60), (-.34, .34), (-.58, .04)]), cur([(-.30, .18), (.0, .32), (.09, .48)])])), '#3a4a5e', 'claro', .004); T.disco(*P([(.24, .88)])[0], .034 * k, 'amarelo', None)


def fera(T, nome, x, chao, e, vira, tons, pedido, dirr, relevo=2.2):
    """One of the game's own beasts, posed, given to the weaver in three tones."""
    from relevo import subdivide, raster, achata
    B = figuras([dict(id='b', bicho=nome, **pedido)], '%s-%s%d' % (dirr, nome, int(x * 100)))['b']; _, P, F_, _ = B.tudo()[0]; P, F_ = subdivide(P, F_, 1); Q = np.stack([P[:, 2] * (-1 if vira else 1), P[:, 1], -P[:, 0]], 1); px = T.F.px * e; x0, y0 = Q[:, 0].min() - .03, Q[:, 1].min(); D_, _ = raster(Q, F_, int((Q[:, 0].max() - x0 + .03) * px), int((Q[:, 1].max() - y0 + .02) * px), px, x0, y0); h, m = achata(D_, px); T.Q.por(fg.Peca(h, m, {'corpo': m}, x0, y0, px), x, chao - y0 * e, e, {'*': tons}, linha=LA['preto'], larg=.0065, macio=.007, degraus=(.36, .72), relevo=relevo)


def montada(T, x, chao, e, cav, vira=False):
    """A horse of clay given to the weaver. → its clay and where a point of it stands."""
    k = dict(cav); pelo = k.pop('pelo'); cr = k.pop('juba', '#e3c37e'); B = fg.cavalo(**k); P = fg.molda(B, T.F.px * e); s = -1 if vira else 1; T.Q.por(P, x, chao, e, {'crina': (cr,) * 3, 'cauda': (cr,) * 3, 'casco': LA['preto'], 'olho': LA['preto'], '*': PELOS[pelo]}, linha=LA['preto'], larg=.0065, macio=.007, degraus=(.36, .72), vira=vira, relevo=2.); g = lambda n: np.array([x + s * B.pontos[n][0] * e, chao + B.pontos[n][1] * e]); return B, g


def arreio(T, g, mao=None, cor='vermelho'):
    for l in (('boca', 'nuca'), ('focinho', 'queixo'), ('nuca', 'queixo')): T.fio([g(l[0]), g(l[1])], .0075, cor)
    if mao is not None: b = g('boca'); T.fio(mo.bez(b, (b[0] * .7 + mao[0] * .3, b[1] - .03), (b[0] * .4 + mao[0] * .6, min(b[1], mao[1]) - .02), mao, 16), .0070, cor)


SENTA = dict(hipL=-.95, hipR=-.95, knL=1.05, knR=1.05, anL=.3, anR=.3, lean=.06, shRp=-.95, elR=1.15, shLp=-.7, elL=.85)
MARCHA = dict(shRp=-.95, elR=1.15, shLp=-.55, elL=1.0)
PORTA = dict(shRp=-1.15, elR=1.0, shLp=-1.1, elL=1.1)
CHAO = .150


def cena(T, itens, dirr):
    """Lays a list of what stands on the ground line, the farthest first. ('cav', x, horse, person) | ('pe', person) | ('solto', x, horse, hand) | ('fera', name, x, e, left, tones, how)."""
    gs = [q[3] if q[0] == 'cav' else q[1] for q in itens if q[0] in ('cav', 'pe')]; it = {}
    os.makedirs(dirr, exist_ok=True); Fs = figuras(_pedidos(gs), dirr); gi = iter(range(len(gs)))
    for q in itens:
        if q[0] == 'fera': fera(T, q[1], q[2], CHAO, q[3], q[4], q[5], q[6], dirr); continue
        if q[0] == 'solto': B, g = montada(T, q[1], CHAO, .285, q[2]); arreio(T, g, q[3]); continue
        i = next(gi); p = gs[i]; e = p['e']; vira = p['vira']; s = -1 if vira else 1
        a, b, c = CABELOS[p['cabelo']]; pele = _t('#ecc8a2', '#d3a37c', '#9c6a4a'); veste = [('tunica', dict(ate=p['saia'], manga=.97, seed=i + 3, solta=.4))] if not p['fem'] else [('peplo', dict(seed=i + 2, manga=.95))]
        if p['capa']: veste.append(('capa', dict(vento=p['pose'].get('_v', .30), comp=.62, seed=i + 4, largo=.34, onda=.05)))
        cores = {'corpo': PANOS[p['calca']] if not p['fem'] else PANOS['branco'], 'tunica': PANOS[p['cor']], 'dobrado': PANOS[p['manto'] or p['cor']], 'capa': PANOS[p['capa'] or 'azul'], 'cinto': LA['preto'], '*': PANOS[p['cor']]}; cc = dict(pele=pele[0], dedo=pele[0], sombra=pele[1], corado=pele[1], orelha=pele[1], cabelo=a, cacho=a, barba=a, mecha=b, claro=c, fita=LA['vermelho'], veu=LA['branco'], olho=LA['branco'], iris=LA['preto'], linha='#5b3020', labio='#8d3f2c')
        por = dict(linha=LA['preto'], larg=.0065, macio=.007, degraus=(.36, .72), relevo=2.); x, chao = p['x'], CHAO + p.get('sobe', 0)
        if q[0] == 'cav':
            B, g = montada(T, q[1], chao, .285, q[2], vira); sx, sy = g('sela'); T.via(mo.curva(np.array([(-.064, .010), (.0, .018), (.064, .008), (.074, -.088), (.0, -.104), (-.070, -.084)]) + [sx, sy - .005], 6, True), p.get('manta', 'azul')); x = sx - s * .004; Vt, J = ge.vulto(Fs[str(i)], T.F.px * e, veste, (0, 0), 0., 1., 'lado', vira, punhos='ED'); y = sy + .006; pt = lambda n: np.array([x + J[n][0] * e, y + J[n][1] * e])
        else: Vt, J = ge.vulto(Fs[str(i)], T.F.px * e, veste, (0, 0), 0., 1., p['vista'], vira, punhos='ED'); y = chao - Vt.y0 * e - .02 * e; pt = lambda n: np.array([x + J[n][0] * e, y + J[n][1] * e]); g = None
        ang = lambda l: atan2(*(pt('punho' + l) - pt('cot' + l))[::-1]); ma = lambda l, r_: pt('punho' + l) + ge.punho(ang(l), r_, k=1.35)[1] * e
        def punho(l, r_): a0, a1 = pt('cot' + l), pt('punho' + l); T.fio([a0 * .45 + a1 * .55, a1], np.array([.080, .062]) * e, pele[0], '#4a2a1c', .0025); T.Q.desenha(ge.poe_camadas(ge.punho(ang(l), r_, True, 1.35)[0], *pt('punho' + l), 0, e), cc, k=e, linha='#4a2a1c', larg=.011)
        ar = p['arma'] or ''
        if ar in ('lanca', 'estandarte') : r_ = pi / 2 - s * (.10 if q[0] == 'pe' else .22); m = ma('D', r_); d = np.array([cos(r_), sin(r_)]); L1 = min(.40, (.775 - m[1]) / d[1]); L0 = min(.30, (m[1] - CHAO) / d[1]); T.fio([m - d * L0, m + d * L1], .0095, 'mel', 'preto', .003); po = m + d * L1; T.fio([po + d * t for t in np.linspace(-.045, .012, 9)], [.004, .016, .024, .025, .022, .017, .012, .007, .002], 'ferro', 'preto', .003)
        if ar == 'estandarte': o = po - d * .055; T.via(mo.curva(np.array([(0, 0), (-s * .07, .008), (-s * .15, -.006), (-s * .19, .004)]) + o, 6).tolist() + mo.curva(np.array([(-s * .165, -.035), (-s * .19, -.075), (-s * .12, -.10), (-s * .05, -.115), (0, -.125)]) + o - d * 0, 6).tolist(), 'vermelho'); corvo_la(T, o[0] - s * .085, o[1] - .068, .070, vira, True)
        T.Q.por(Vt, x, y, e, cores, **por)
        if ar in ('lanca', 'estandarte'): punho('D', r_)
        elif ar == 'espada': r_ = p['pose'].get('_e', 1.1); r_ = pi - r_ if vira else r_; m = ma('D', r_); d = np.array([cos(r_), sin(r_)]); n = np.array([-d[1], d[0]]); T.fio([m + d * .012, m + d * .20, m + d * .235], [.019, .016, .003], 'ferro', 'preto', .003); T.fio([m + d * .014 - n * .022, m + d * .014 + n * .022], .010, 'amarelo', 'preto', .003); T.disco(*(m - d * .020), .008, 'amarelo', 'preto', .003); punho('D', r_)
        elif ar == 'machado': r_ = p['pose'].get('_e', 1.2); r_ = pi - r_ if vira else r_; m = ma('D', r_); d = np.array([cos(r_), sin(r_)]); n = np.array([d[1], -d[0]]) * s; T.fio([m - d * .06, m + d * .17], .010, 'mel', 'preto', .003); o = m + d * .15; T.via(np.vstack([[o + d * .012], mo.curva(np.array([o + d * .014 + n * .02, o + d * .040 + n * .055, o + n * .070, o - d * .045 + n * .052, o - d * .016 + n * .02]), 5), [o - d * .014]]), 'ferro', w_=.005); punho('D', r_)
        elif ar == 'corno': m = pt('punhoD'); T.via(np.vstack([mo.curva(np.array([(-.005, -.022), (.045, -.016), (.075, .012), (.085, .050)]) * [s, 1] + m, 6), mo.curva(np.array([(.045, .056), (.035, .030), (.010, .012), (-.010, -.008)]) * [s, 1] + m, 6)]), 'palha'); T.fio(np.array([(.085, .050), (.045, .056)]) * [s, 1] + m, .010, 'amarelo', 'preto', .003); punho('D', pi / 2)
        elif ar == 'trompa': m_ = pt('punhoD') + [s * .014, .004]; c0 = np.array([x + J['cab'][0] * e, y + J['cab'][1] * e]) + np.array([s * .036, -.020]); T.fio(mo.curva(np.array([c0, c0 * .5 + m_ * .5 + [0, -.006], m_, m_ + [s * .055, .020], m_ + [s * .085, .085]]), 5), np.linspace(.010, .038, 20), 'palha', 'preto', .004); punho('D', .4)
        elif ar == 'harpa': m = pt('punhoD') + [s * .01, -.03]; T.via(mo.curva(np.array([(-.05, -.09), (-.055, .02), (-.02, .10), (.05, .11), (.065, .06), (.045, -.02), (.02, -.09)]) * [s, 1] + m, 6, True), 'mel'); T.via(mo.curva(np.array([(-.025, -.055), (-.03, .02), (-.005, .075), (.035, .080), (.038, .05), (.022, -.02), (.005, -.055)]) * [s, 1] + m, 6, True), C['la']); [T.fio([m + np.array([s * (-.020 + .011 * j), -.055]), m + np.array([s * (-.012 + .012 * j), .072])], .0035, 'preto') for j in range(5)]; punho('D', pi / 2)
        elif ar: pass
        else: punho('D', pi / 2)
        if p['esc']: m = pt('cotE') * .35 + pt('punhoE') * .65; escudo(T, m[0] + s * .012, m[1] - .01, .098, *p['esc'])
        elif g is not None: arreio(T, g, pt('punhoE')); punho('E', .3)
        else: punho('E', .5)
        if g is not None and p['esc']: arreio(T, g, m)
        cx, cy, cg, _ = J['cab']; nk = pt('pescoco'); T.fio([nk + [-s * .004, -.020], [x + cx * e - s * .012 * e / .3, y + cy * e - .012]], np.array([.135, .105]) * e, pele[1], 'preto', .004); T.Q.desenha(ge.poe_camadas(ge.cabeca(**dict(dict(cabelo='longo', seed=i + 1), **p['cab'])), x + cx * e, y + cy * e, cg, e * 1.24, vira), cc, k=e * 1.1, linha=LA['preto'], larg=.014)
        if p['elmo']: elmo_(T, x + cx * e, y + cy * e, cg, e * 1.24, vira)


def pinheiro(T, x, h, seed=1):
    """A fir as the needle gives it: a stem, the tiers of boughs that droop and lift at the tip."""
    T.fio([(x, CHAO - .004), (x, CHAO + h * .97)], [.020 * h / .5, .008], 'marrom', 'preto')
    for i in range(7):
        f = i / 6; y = CHAO + h * (.16 + .74 * f); l_ = h * .30 * (1 - f * .86)
        for s in (1, -1): T.via(np.vstack([mo.bez((x, y + h * .085), (x + s * l_ * .4, y + h * .05), (x + s * l_ * .8, y - h * .02), (x + s * l_ * 1.06, y + h * .022), 10), mo.bez((x + s * l_ * .98, y - h * .018), (x + s * l_ * .62, y - h * .060), (x + s * l_ * .3, y - h * .012), (x, y), 10)]), 'verde' if i % 2 else 'limo', w_=.0045)


def casa(T, x, L_, h):
    """The hall they sail from: bowed roof of shingles, the beasts' heads crossing at the gables, the door with its light."""
    P = lambda p: np.asarray(p, float) + [x, CHAO]; te = [(-L_ * .56, h * .36), (-L_ * .50, h * .74)] + [(L_ * t, h * (.74 + .10 * (1 - (t / .5) ** 2))) for t in np.linspace(-.46, .46, 9)] + [(L_ * .50, h * .74), (L_ * .56, h * .36)]; be = [(L_ * t, h * .33) for t in np.linspace(.54, -.54, 9)]
    T.via(P([(-L_ * .47, 0), (-L_ * .50, h * .40), (L_ * .50, h * .40), (L_ * .47, 0)]), 'marrom'); [T.fio(P([(L_ * t, .006), (L_ * t, h * .38)]), .0045, 'preto') for t in np.linspace(-.42, .42, 13)]; T.via(P([(-.055, 0), (-.055, h * .28), (0, h * .325), (.055, h * .28), (.055, 0)]), 'amarelo'); T.via(P(te + be), 'azul')
    for j in range(5):
        y = h * (.385 + .082 * j)
        for i in range(24): u = (i + .5 * (j % 2)) / 24 - .5; T.via(P(mo.curva(np.array([(u * L_ * 1.02, y + h * .05), (u * L_ * 1.02 + L_ * .005, y), (u * L_ * 1.02 + L_ * .0205, y - h * .016), (u * L_ * 1.02 + L_ * .036, y), (u * L_ * 1.02 + L_ * .041, y + h * .05)]), 3)), ['azul', 'claro', 'azul', '#46688a'][(i * 3 + j) % 4], w_=.0035, fecha=False) if abs(u) < .47 else None
    T.fio(P(te[1:-1]), .020, 'amarelo', 'preto')
    for s in (1, -1): bicho(T, x + s * L_ * .515, CHAO + h * .80, (.95 if s > 0 else pi - .95), .115, s < 0, 'amarelo'); T.fio(P([(s * L_ * .565, h * .35), (s * L_ * .50, h * .76)]), .018, 'amarelo', 'preto')


def estrela(T, x, y, r, cor='vermelho', c2='amarelo'):
    """The eight-pointed star and the knots that fill the ground between."""
    T.via([(x + r * (1 if i % 2 == 0 else .46) * cos(i * pi / 8), y + r * (1 if i % 2 == 0 else .46) * sin(i * pi / 8)) for i in range(16)], cor, w_=.004); T.disco(x, y, r * .28, c2, 'preto', .003)


def orla(T, h):
    """The borders: tablet-woven lozenges between two cords, a running wave above; the cut ends of the warp, knotted, at the foot."""
    F = T.F; L_ = F.w
    for y0, y1, n, a, b in ((.062, .128, 80, 'vermelho', 'amarelo'), (h - .092, h - .026, 80, 'azul', 'vermelho')):
        F.pinta(F.faixa(y0, y1), LA[a]); u = L_ / n; m = (y0 + y1) / 2; q = (y1 - y0) / 2 - .010
        F.pinta(F.mascara(lambda c, p: [c.drawPath(mo.via([((i + .5) * u - u * .44, m), ((i + .5) * u, m + q), ((i + .5) * u + u * .44, m), ((i + .5) * u, m - q)], True), p) for i in range(-1, n + 1)]), LA[b]); F.pinta(F.mascara(lambda c, p: [c.drawPath(mo.via([((i + .5) * u - u * .24, m), ((i + .5) * u, m + q * .55), ((i + .5) * u + u * .24, m), ((i + .5) * u, m - q * .55)], True), p) for i in range(-1, n + 1)]), LA['preto']); F.pinta(F.mascara(lambda c, p: [mo.disco(c, p, (i + .5) * u, m, .0085) for i in range(-1, n + 1)]), LA['branco'])
        for y in (y0, y1): F.pinta(F.faixa(y - .005, y + .005), LA['preto']); F.pinta(F.faixa(y - .0022, y + .0022), LA['palha'])
    F.pinta(F.faixa(h - .026, h), LA['marrom']); F.pinta(F.faixa(h - .012, h), '#2a1a10'); F.pinta(F.faixa(0, .058), '#1f140d'); n = 160; u = L_ / n; r = np.random.default_rng(4); dx = r.normal(0, .006, n)
    for k, c in enumerate(('palha', 'branco', 'rosa', 'branco')): F.pinta(F.mascara(lambda cv, p: [cv.drawPath(mo.fita(mo.bez((i * u + u * .5, .062), (i * u + u * .5, .040), (i * u + u * .5 + dx[i % n], .025), (i * u + u * .5 + dx[i % n] * 1.3, .003 + .004 * (i % 3)), 8), [.012, .020, .022, .026]), p) for i in range(k, n, 4)]), LA[c])
    F.pinta(F.mascara(lambda cv, p: [mo.disco(cv, p, i * u + u * .5, .048, .0125) for i in range(n)]), LA['palha'], .8); F.pinta(F.mascara(lambda cv, p: [cv.drawPath(mo.fita([(i * u + u * .5 - .012, .040), (i * u + u * .5 + .012, .040)], .005), p) for i in range(n)]), LA['preto'], .8)


COMP, ALTURA = 8., .9
VAOS = {401: (.33, 1.78, 1.86, 2.28, 5.56, 6.08, 6.42, 7.10, 7.66, 7.72), 402: (.28, .86, 1.24, 1.84, 2.10, 2.74, 3.36, 3.44, 4.70, 4.94, 5.06, 5.98, 6.08, 6.62, 7.12, 7.80, 7.86)}


def relva(T, xs):
    """Flowers and tufts on the ground line, in the gaps."""
    r = np.random.default_rng(T.F.seed + 9)
    for i, x in enumerate(xs):
        h = r.uniform(.07, .13); k = i % 3
        for j in (-1, 0, 1):
            q = mo.bez((x, CHAO), (x + j * .006, CHAO + h * .5), (x + j * .024, CHAO + h * .8), (x + j * .036, CHAO + h * (1 if j == 0 else .78)), 10); T.fio(q, .0060, 'verde', 'preto', .0025)
            if k == 0: T.disco(*q[-1], .0115, 'vermelho', 'preto', .003); T.disco(*q[-1], .0040, 'palha', None)
            elif k == 1: [T.fio(mo.poe(mo.bez((0, 0), (.3, .1), (.7, .1), (1, 0), 8), *q[m], 1.57 + s_ * .9, .030), [.004, .012, .010, .002], 'limo', 'preto', .0025) for m in (4, 7) for s_ in (1, -1)]
            else: T.fio([q[-1] - [0, .012], q[-1] + [0, .014]], [.006, .013, .005], 'amarelo', 'preto', .003)


def tear(seed, linhas): T = La(COMP, ALTURA, seed, px_(2048), linhas); T.F.pinta(T.F.faixa(0, ALTURA), LA['ground']); T.F.pinta(T.F.faixa(.128, CHAO), LA['verde']); T.F.pinta(T.F.faixa(CHAO - .003, CHAO + .003), LA['preto']); return T


def viagem(linhas):
    """The first length: the hall they leave, the farewell, the two ships on the sea, the landing, the riders with the raven's banner under the firs."""
    T = tear(401, linhas); d = of.dir + '/g-viagem'
    pinheiro(T, .16, .50); casa(T, .86, .92, .56); corvo_la(T, .95, .655, .11, False)
    onda_mar(T, 2.34, 5.52, .245); navio(T, 3.18, .285, .70, ('vermelho', 'branco'), gente_=8); navio(T, 4.70, .275, .66, ('azul', 'amarelo'), gente_=7)
    for x, y, k, v in ((2.74, .672, .125, False), (4.27, .680, .115, False), (5.06, .705, .085, True)): corvo_la(T, x, y, k, v, True)
    for x, y, r_, a, b in ((1.98, .69, .036, 'azul', 'amarelo'), (6.02, .70, .036, 'vermelho', 'amarelo'), (1.50, .70, .030, 'vermelho', 'palha'), (7.13, .73, .028, 'azul', 'palha'), (7.70, .70, .032, 'vermelho', 'amarelo')): estrela(T, x, y, r_, a, b)
    pinheiro(T, 6.50, .44); pinheiro(T, 7.86, .40)
    cena(T, [('pe', heroi(1.42, 0, .285, 'idle', fem=1, vira=False, cor='vermelho', capa=None, cabelo='louro', cab=dict(cabelo='trancas', veu=False), arma='corno', pose=PORTA)), ('pe', heroi(1.62, 0, .190, 'idle', cor='amarelo', cabelo='louro', cab=dict(cabelo='curto', crianca=True), pose=dict(shRp=-2.2, elR=.6), arma='-')),
        ('pe', heroi(2.12, 0, .295, 'walk', cor='verde', capa='vermelho', cabelo='grisalho', cab=dict(barba=1.), arma='lanca', pose=MARCHA, t=.35, sp=1.2)),
        ('pe', heroi(5.62, 0, .295, 'walk', cor='amarelo', cabelo='ruivo', cab=dict(barba=.6), arma='trompa', pose=dict(shRp=-1.5, elR=1.6, shLp=-.3, elL=.5), t=.1, sp=1.2)), ('pe', heroi(5.92, 0, .295, 'walk', cor='azul', elmo=True, cabelo='castanho', cab=dict(barba=.8), arma='machado', esc=('vermelho', 'branco', 1), pose=MARCHA, t=.6, sp=1.4)), ('pe', heroi(6.24, 0, .295, 'walk', cor='vermelho', elmo=True, cabelo='louro', cab=dict(barba=.5), arma='espada', esc=('amarelo', 'preto', 0), pose=MARCHA, t=.3, sp=1.4)),
        ('cav', 7.42, dict(passo='trote', seed=4, pelo='preto', juba='#8d8a84', cauda=.3), heroi(0, 0, .228, 'idle', cor='branco', capa='azul', elmo=True, cabelo='grisalho', cab=dict(barba=1.), arma='estandarte', pose=SENTA)), ('cav', 6.86, dict(passo='passo', seed=9, pelo='baio', juba='#e3c37e', cauda=.25), heroi(0, 0, .228, 'idle', cor='verde', elmo=True, cabelo='ruivo', cab=dict(barba=.7), arma='lanca', esc=('azul', 'palha', 2), pose=SENTA))], d)
    relva(T, VAOS[T.F.seed]); orla(T, ALTURA); return tece_la(T).assa(ao=.5, raios=(.004, .012))


def grande_arvore(linhas):
    """The second length: the hunt of the boar, the wagon, the great tree with the harts that browse on it and the two ravens, the men at their sword-play, the harper, and the one who sits in the high seat."""
    T = tear(402, linhas); d = of.dir + '/g-arvore'
    pinheiro(T, .14, .46); pinheiro(T, 1.98, .50)
    arvore(T, 4.02, CHAO - .004, .70, 7)
    for x, k, v in ((3.80, .125, False), (4.24, .125, True)): corvo_la(T, x, .655, k, v)
    for x, y, r_, a, b in ((.27, .735, .030, 'vermelho', 'amarelo'), (1.52, .70, .034, 'azul', 'palha'), (2.92, .70, .032, 'vermelho', 'palha'), (5.02, .70, .034, 'azul', 'amarelo'), (5.98, .69, .036, 'vermelho', 'amarelo'), (6.68, .71, .030, 'azul', 'palha')): estrela(T, x, y, r_, a, b)
    # the wagon: a carved body on two wheels, the driver in it
    P = lambda p: np.asarray(p, float) + [2.42, CHAO]
    cena(T, [('pe', heroi(2.40, 0, .270, 'idle', fem=1, cor='azul', capa='vermelho', cabelo='louro', cab=dict(cabelo='trancas'), pose=PORTA) | dict(sobe=.110))], d + '-carro')
    T.via(P(np.vstack([mo.curva(np.array([(-.24, .27), (-.19, .16), (0, .125), (.19, .16), (.24, .27)]), 8), mo.curva(np.array([(.20, .245), (0, .225), (-.20, .245)]), 6)])), 'mel'); [T.fio(P(mo.curva(np.array([(-.215 + .02 * j, .215 - .034 * j), (0, .195 - .034 * j), (.215 - .02 * j, .215 - .034 * j)]), 8)), .006, 'preto') for j in range(2)]
    for x_ in (-.135, .135):
        T.F.pinta(T.F.mascara(lambda c, p: c.drawCircle(2.42 + x_, CHAO + .092, .080, mo.traca(p, .030))), LA['preto']); T.F.pinta(T.F.mascara(lambda c, p: c.drawCircle(2.42 + x_, CHAO + .092, .080, mo.traca(p, .018))), LA['amarelo']); [T.fio([(2.42 + x_ + .015 * cos(g), CHAO + .092 + .015 * sin(g)), (2.42 + x_ + .073 * cos(g), CHAO + .092 + .073 * sin(g))], .011, 'vermelho', 'preto', .003) for g in np.arange(8) * pi / 4 + .2]; T.disco(2.42 + x_, CHAO + .092, .020, 'amarelo')
    T.fio(P([(.22, .19), (.44, .24), (.60, .33)]), .012, 'marrom', 'preto')
    # the high seat
    X = 7.52; T.via([(X + .13, CHAO), (X + .13, CHAO + .47), (X + .095, CHAO + .47), (X + .095, CHAO + .215), (X - .10, CHAO + .215), (X - .10, CHAO)], 'mel'); T.fio([(X + .1125, CHAO), (X + .1125, CHAO + .49)], .032, 'vermelho', 'preto'); bicho(T, X + .1125, CHAO + .495, .75, .10, False, 'amarelo'); [T.disco(X - .055 + .060 * j, CHAO + .118, .020, 'amarelo') for j in range(3)]; T.via([(X - .26, CHAO - .004), (X - .26, CHAO + .035), (X + .15, CHAO + .035), (X + .15, CHAO - .004)], 'marrom')
    cena(T, [('fera', 'boar', 1.50, .30, False, _t('#7a5a44', '#523a2c', '#2f211a'), dict(passo='trot', fase=.15, boca=.5)), ('fera', 'cao', 1.02, .38, False, _t('#9a958a', '#6d6961', '#45423d'), dict(passo='gallop', fase=.55, boca=.6)), ('cav', .56, dict(passo='canter', seed=11, pelo='amarelo', juba='#f0e4c8', cauda=.35), heroi(0, 0, .228, 'idle', cor='vermelho', capa='verde', cabelo='ruivo', cab=dict(barba=.6), arma='lanca', pose=SENTA) | dict(manta='vermelho')),
        ('solto', 3.00, dict(passo='passo', seed=5, pelo='azul', juba='#ece2cc', cauda=.25), (2.565, .675)),
        ('fera', 'deer', 3.56, .25, False, _t('#c98a52', '#a2602f', '#6d3c1d'), dict(passo='stand', olha=0)), ('fera', 'deer', 4.50, .25, True, _t('#e0b06a', '#b97a3a', '#7c4e24'), dict(passo='walk', fase=.3)),
        ('pe', heroi(5.28, 0, .295, 'walk', cor='vermelho', elmo=True, cabelo='louro', cab=dict(barba=.6), arma='espada', esc=('branco', 'vermelho', 1), pose=dict(MARCHA, shRp=-1.45, elR=.75), t=.3, sp=1.4)), ('pe', heroi(5.72, 0, .295, 'walk', vira=True, cor='azul', elmo=True, cabelo='castanho', cab=dict(barba=1.), arma='machado', esc=('amarelo', 'preto', 0), pose=dict(MARCHA, shRp=-1.30, elR=.8), t=.7, sp=1.4)),
        ('pe', heroi(6.34, 0, .285, 'idle', cor='verde', capa='amarelo', cabelo='grisalho', cab=dict(barba=1.2), arma='harpa', pose=dict(shRp=-.8, elR=1.5, shLp=-.7, elL=1.3))), ('pe', heroi(6.92, 0, .285, 'idle', fem=1, cor='amarelo', manto=None, capa='azul', cabelo='louro', cab=dict(cabelo='trancas', fita=1), arma='corno', pose=PORTA)),
        ('pe', heroi(7.46, 0, .300, 'idle', vira=True, cor='azul', capa='vermelho', cabelo='grisalho', cab=dict(barba=1.2, fita=1), arma='lanca', pose=dict(hipL=-1.45, hipR=-1.45, knL=1.5, knR=1.5, shRp=-1.1, elR=1.0, shLp=-.5, elL=.9)) | dict(sobe=.045))], d)
    relva(T, VAOS[T.F.seed]); orla(T, ALTURA); return tece_la(T).assa(ao=.5, raios=(.004, .012))


def tapete(P): return of.empilha([('tapete-longo', ALTURA, lambda ppm: viagem(int(round(ppm * ALTURA)))), ('tapete-longo-2', ALTURA, lambda ppm: grande_arvore(int(round(ppm * ALTURA))))], px_(512), COMP, 'tapete', P)


def tece_la(T, borda=.062):
    """The drawing become wool: threads across it, each picking one tone of its own; the ribs of the warp; the frayed fringe at the foot; and the years."""
    F = T.F; s = F.ss; h, w = F.ny // s, F.nx // s; c = F.c.reshape(h, s, w, s, 3).mean((1, 3)); r = np.random.default_rng(F.seed + 5); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); on = ruido(h, w, 26, F.seed + 6, 3, wy=False) * 1.3; c = np.stack([nd.map_coordinates(c[..., k], [np.clip(yy + on, 0, h - 1), xx], order=1, mode='grid-wrap') for k in range(3)], -1); fio = r.standard_normal((h, w)).astype(np.float32); fio = nd.gaussian_filter1d(fio, 5, axis=1, mode='wrap'); fio /= fio.std(); lote = ruido(h, w, 90, F.seed + 7, 3, wy=False); lin_ = nd.gaussian_filter1d(r.standard_normal((h, 1)), .6, axis=0)
    c = c * (1 + fio * .06 + lote * .12 + lin_ * .035)[..., None]; g = c.mean(-1, keepdims=True); c = g + (c - g) * .94; Y = (h * s - np.arange(h * s) - .5); X = np.arange(w * s) + .5; costela = np.abs(np.sin(X / s * pi / 3.)); trama_ = np.sin((Y[:, None] / s * pi) + (np.floor(X / s / 3.) % 2)[None] * pi / 2) ** 2
    up = lambda a: np.repeat(np.repeat(a, s, 0), s, 1); F.c = up(np.clip(c, 0, 1)).astype(np.float32); F.z = (costela[None] ** .6 * .0014 + trama_ * .0008).astype(np.float32) + up(ruido(h, w, 140, F.seed + 8, 3, wy=False) * .004 + fio * .00022).astype(np.float32); F.c *= (.80 + .22 * costela[None] * (.6 + .4 * trama_))[..., None].astype(np.float32); F.r[:] = .93; F.m[:] = 0; return F

FAZ = {'grande-bicho': grande_bicho, 'tapete': tapete, 'faixas': faixas, 'prancha': prancha, 'tabua-chao': tabua_chao, 'tabua-teto': tabua_teto, 'junco': junco}
w, j = (lambda q, *f: ('webp', q, *f)), (lambda q: ('jpeg', q))
GUARDA = {'grande-bicho': dict(heroi=1, a=w(80), n=w(68), o=w(50)), 'tapete': dict(heroi=1, a=w(80), n=('jpeg', 88), o=w(30, 2)), 'faixas': dict(heroi=1, a=w(80), n=w(68), o=w(50)),
          'prancha': dict(a=w(82), n=('jpeg', 78), o=w(50)), 'tabua-chao': dict(a=w(82), n=w(78), o=w(50)), 'tabua-teto': dict(a=w(82), n=w(78), o=w(50)), 'junco': dict(a=w(74), n=('jpeg', 76), o=w(36, 2))}   # (a weave, a rush, an adze mark are finer than WebP's halved colour can keep: those reliefs go in JPEG)
if __name__ == '__main__': of.banca(FAZ, GUARDA, '-2')
