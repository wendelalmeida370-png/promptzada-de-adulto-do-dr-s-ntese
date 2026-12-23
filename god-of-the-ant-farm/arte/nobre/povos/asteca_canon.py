# asteca_canon: the drawing hand of the Aztec ateliers — the warriors of the eagle and of the jaguar in their suits, the round
# shield, the plumes of a back device, the stepped fret, the disc of precious stone, the song that leaves a mouth as a scroll.
# Original drawings, inspired by the reliefs and the painted books of that world, copied from none; nothing is written.
# It draws on the sheet of egipcio_canon.py (class Estela: a shape with its colour, how high it stands and how round its shoulder):
#   E = Estela(.9, 3.0, 1000, cor=VERM); guerreiro(E, .45, .3, .175, 'aguia'); z, cor, rug, met, dentro = E.campos(.004)
import math, os, sys
import numpy as np, skia
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.dirname(AQUI)) if p not in sys.path]
import motivos as mo
from motivos import via, curva, fita
from egipcio_canon import Estela
from cores import ASTECA as K
TAU = 2 * math.pi
VERM, REBOCO, TURQ, OURO, OCRE, PLUMA, AZUL, PRETO, CEDRO, PEDRA, ROSA, JUNCO, BARRO = (K[k] for k in ('vermelho', 'reboco', 'turquesa', 'ouro', 'ocre', 'pluma', 'azul', 'preto', 'cedro', 'pedra', 'rosa', 'junco', 'barro'))
PELE, TRACO, OSSO, ONCA, PARDO = '#9c5a36', '#241512', '#eadfc6', '#cf9640', '#6a452a'
arr = lambda *p: np.array(p, float)
c8 = lambda p, m=8, f=False: curva(np.asarray(p, float), m, f)


class dentro:
    """What is drawn while it lasts stays inside the shape p (its spots, its feathers, its stripes)."""
    def __init__(s, E, p): s.E = E; s.p = p if isinstance(p, skia.Path) else via(p, True)
    def __enter__(s): [(c.save(), c.clipPath(s.p, skia.ClipOp.kIntersect, True)) for c in s.E.cv]
    def __exit__(s, *a): [c.restore() for c in s.E.cv]


def disco(E, x, y, r, alto=.006, cores=(TURQ, VERM, OURO), metal=1, furo=True):
    """The disc of precious stone: a ring, a ring, a boss."""
    q = lambda k: skia.Path().addCircle(float(x), float(y), float(r * k)); E.forma(q(1), cores[1], alto, .003, .006 * E.k if E.k < .5 else .006); E.forma(q(.80), cores[2], alto + .0012, .002, .004, .32, metal); E.forma(q(.66), cores[0], alto + .0020, .004, .012, .5)
    if furo: E.forma(q(.28), cores[2], alto + .0034, .004, .012, .32, metal)


def greca(E, x, y, w, h, alto=.004, cor=OCRE, vira=False, degraus=3, traco=None):
    """The stepped fret, one repeat in the box (x, y, w, h): a stair that climbs, and the hook that turns in on itself."""
    t = traco or h * .15
    with E.em(x + (w if vira else 0), y, 1, vira=vira):
        a = w * .46; P = [(0, 0)]
        for i in range(degraus): P += [(a * i / degraus, h * (i + 1) / degraus * .92), (a * (i + 1) / degraus, h * (i + 1) / degraus * .92)]
        P += [(a, 0)]; E.forma(np.array([(px, py) for px, py in P[:-1]] + [P[-1]]), cor, alto, .003, .006)
        b = w * .53; e = w * .97 - t / 2; L = [(a * .9, t / 2), (e, t / 2), (e, h * .92 - t / 2), (b + t / 2, h * .92 - t / 2), (b + t / 2, h * .36), (e - t * 1.75, h * .36), (e - t * 1.75, h * .62)]; E.forma(L, cor, alto + .0001, .003, .006, w=t, seco=True)


def pena(E, p, a, l, w, cores=(PLUMA, TURQ), alto=.004, curva_=0.0, n=0, fio='#0d2f22'):
    """A plume from p toward the angle a (from +x), l long, w wide: vane, end, rib, a few partings. curva_: how it bends."""
    t = np.linspace(0, 1, 22); L = np.stack([t * l, curva_ * l * t ** 2], 1); c, s = math.cos(a), math.sin(a); M = np.array([[c, s], [-s, c]]); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn = np.stack([-T[:, 1], T[:, 0]], 1); la = w / 2 * (.5 + .5 * np.clip(t / .4, 0, 1)) * np.clip(1 - (np.clip(t - .74, 0, 1) / .26) ** 2, 0, 1)
    cont = lambda i0: np.concatenate([L[i0:] + Nn[i0:] * la[i0:, None], (L[i0:] - Nn[i0:] * la[i0:, None])[::-1]]) @ M + p
    E.forma(cont(0), cores[0], alto, .0035, .010)
    if cores[1] != cores[0]: E.forma(cont(16), cores[1], alto + .00012, .0035, .010)
    E.risca(L[:20] @ M + p, w * .07, .0012, fio, .9)
    for i in range(4, 15, 2):
        for sg in (-1, 1): E.risca(np.array([L[i], L[min(i + 2, 21)] + Nn[i] * sg * la[i] * .92]) @ M + p, w * .035, .0007, fio, .5)


def roseta(E, x, y, r, g, alto, cor=PRETO):
    """One spot of the jaguar: three or four dabs round a darker heart."""
    n = g.integers(3, 5); a0 = g.uniform(0, TAU); E.forma(skia.Path().addCircle(float(x), float(y), float(r * .55)), '#b8742c', alto, .0004, .002)
    for i in range(n): a = np.linspace(a0 + TAU * i / n, a0 + TAU * (i + .68) / n, 6); E.forma(np.stack([x + np.cos(a) * r * .8, y + np.sin(a) * r * .72], 1), cor, alto + .0002, .0006, .002, w=r * .42)


def manchas(E, p, caixa, passo, r, alto, seed=1):
    """A hide's spots over the shape p: a slanting lattice, no two alike."""
    g = np.random.default_rng(seed); x0, y0, x1, y1 = caixa
    with dentro(E, p):
        for j in range(int((y1 - y0) / passo) + 2):
            for i in range(int((x1 - x0) / passo) + 2): roseta(E, x0 + (i + .5 * (j % 2) + g.uniform(-.16, .16)) * passo, y0 + (j + g.uniform(-.14, .14)) * passo * .86, r * g.uniform(.8, 1.12), g, alto)


def plumas_corpo(E, p, caixa, passo, alto, cores=(PARDO, OSSO), cai=-math.pi / 2):
    """A suit of small feathers over the shape p: rows that lie one over the next, each with its pale edge."""
    x0, y0, x1, y1 = caixa
    with dentro(E, p):
        for k, j in enumerate(range(int((y1 - y0) / (passo * .72)) + 2)):
            y = y0 + j * passo * .72
            for i in range(int((x1 - x0) / passo) + 2):
                x = x0 + (i + .5 * (j % 2)) * passo; q = c8([(x - passo * .54, y + passo * .75), (x - passo * .50, y + passo * .15), (x, y - passo * .32), (x + passo * .50, y + passo * .15), (x + passo * .54, y + passo * .75)], 6); E.forma(q, cores[1], alto + .0004 * (j % 2) + .0001 * (i % 2), .0016, .005); E.forma((q - [x, y + passo * .3]) * [.70, .74] + [x, y + passo * .36], cores[0], alto + .0008 + .0004 * (j % 2), .0014, .005); E.risca([(x, y - passo * .1), (x, y + passo * .6)], passo * .07, .0008, TRACO, .5)


def guerreiro(E, x, y, u, quem='aguia', vira=False, a=.0, seed=3):
    """A warrior of the eagle ('aguia') or of the jaguar ('onca') walking to the right, dressed in his suit from the wrists to the ankles: the
    sole at (x, y), u metres the unit — ten of them to his crown, thirteen and a half with the plumes, about five across."""
    ag = quem == 'aguia'; g = np.random.default_rng(seed); base = OSSO if ag else ONCA
    with E.em(x, y, u, vira=vira):
        f = lambda p, cor, al, d=.005, r=.013, **k: E.forma(p, cor, a + al, d, r, **k); l = lambda p, w=.05, d=.0012, cor=TRACO, k=.85: E.risca(p, w, d, cor, k)
        def pele(p, al, s=.44):
            b = np.asarray(p if not isinstance(p, skia.Path) else [(p.getBounds().fLeft, p.getBounds().fTop), (p.getBounds().fRight, p.getBounds().fBottom)], float); cx = (b[:, 0].min() - .2, b[:, 1].min() - .2, b[:, 0].max() + .2, b[:, 1].max() + .2)
            plumas_corpo(E, p, cx, s * .92, a + al + .0048) if ag else manchas(E, p, cx, s, .165, a + al + .0050, int(g.integers(1, 99)))
        # --- the back device: long plumes that rise from behind the helmet and bend back
        R0 = arr(-.55, 9.7)
        for i, (an, L) in enumerate(zip(np.linspace(2.30, 1.18, 9), (2.3, 2.75, 3.1, 3.4, 3.6, 3.65, 3.5, 3.2, 2.7))): pena(E, R0 + arr(.10 * i - .2, .05 * i - .1), an, L, .52, (PLUMA, TURQ if i % 2 else AZUL), a + .0030 + .00025 * (i % 2) + .0002 * min(i, 8 - i), .22 + .05 * (4 - i) / 4)
        for i, an in enumerate(np.linspace(2.62, 1.30, 8)): pena(E, R0 + arr(.08 * i, .04 * i), an, 1.45, .42, (VERM if ag else '#d9b45a', OCRE if ag else VERM), a + .0062 + .0002 * (i % 2), .16, fio=TRACO)
        # --- the club, its handle bound, its two rows of stone teeth
        A, B = arr(-.62, 4.75), arr(-2.12, 8.55); d = (B - A) / np.linalg.norm(B - A); nn = arr(-d[1], d[0]); at = lambda s, w=0: A + d * s + nn * w; Lc = np.linalg.norm(B - A)
        for i in range(6):
            for sg in (-1, 1): s0 = 1.45 + i * .43; f([at(s0, sg * .20), at(s0 + .36, sg * .20), at(s0 + .33, sg * .43), at(s0 + .04, sg * .43)], '#3b4742', .0058, .002, .005)
        f([at(1.25, -.16), at(1.38, -.27), at(Lc, -.27), at(Lc + .12, 0), at(Lc, .27), at(1.38, .27), at(1.25, .16)], CEDRO, .0068); f([at(0, -.10), at(1.3, -.13), at(1.3, .13), at(0, .10)], '#5c3420', .0066); [l([at(1.6 + i * .43, 0), at(1.82 + i * .43, 0)], .10, .0012, OCRE, 1) for i in range(5)]; f(skia.Path().addCircle(*map(float, at(-.02))), CEDRO, .0070) if 0 else None
        # --- the far leg, the near one: the suit to the ankle, the sandal
        def pe(ax, al):
            f(np.concatenate([c8([(ax - .26, .10), (ax - .30, .42), (ax - .16, .74)], 6), c8([(ax + .22, .74), (ax + .42, .50), (ax + .84, .34), (ax + 1.10, .18), (ax + 1.04, .06)], 8)]), PELE, al); f([(ax - .32, .05), (ax + 1.08, .05)], REBOCO, al + .001, .002, .006, w=.13, seco=True); f(np.concatenate([c8([(ax - .34, .08), (ax - .38, .5), (ax - .24, .86)], 6), c8([(ax - .02, .80), (ax - .08, .4), (ax - .02, .08)], 6)]), REBOCO, al + .0014, .002, .006); f([(ax + .30, .56), (ax + .52, .08)], VERM, al + .0018, .002, .006, w=.11); [l([(ax + .86 + i * .09, .20), (ax + .92 + i * .09, .10)], .03, .0008) for i in range(2)]
        def perna(q, al):
            c = fita(c8(q, 12), [1.22, 1.06, .84, .90, .68, .54]); f(c, base, al, .008, .040); pele(c, al); ax, ay = q[-1]; f([(ax - .30, ay + .22), (ax + .28, ay + .22)], VERM, al + .0080, .003, .008, w=.20, seco=True); f([(ax - .30, ay + .04), (ax + .28, ay + .04)], OCRE, al + .0082, .003, .008, w=.13, seco=True); pe(ax, al)
        perna([(.30, 5.0), (.72, 3.9), (.86, 3.0), (.72, 1.9), (.62, .92)], .0060); perna([(-.32, 5.0), (-.42, 3.9), (-.62, 3.05), (-1.02, 1.95), (-1.16, .92)], .0095)
        # --- the far arm behind the shield; the trunk; the feathered skirt; the loincloth with its knot
        c = fita(c8([(.55, 7.55), (1.05, 6.9), (1.55, 6.55)], 10), [.62, .56, .42]); f(c, base, .0080, .006, .03); pele(c, .0080)
        T = np.concatenate([c8([(-.70, 5.0), (-.72, 6.0), (-.98, 7.1), (-1.02, 7.75), (-.55, 8.12)], 8), c8([(.55, 8.12), (.98, 7.7), (.98, 7.0), (.74, 6.0), (.74, 5.0)], 8)]); f(T, base, .0110, .010, .060); pele(T, .0110, .46)
        for j, (k0, k1, yy, ll) in enumerate(((TURQ, REBOCO, 5.55, 1.30), (VERM, OCRE, 5.62, .86))):
            for i in range(9): xx = -.78 + i * .195; pena(E, arr(xx, yy), -math.pi / 2 + (i - 4) * .055, ll, .29, (k0, k1), a + .0172 + .0014 * j + .0002 * (i % 2), 0, fio=TRACO)
        f([(-.84, 5.66), (.86, 5.66)], VERM, .0205, .003, .008, w=.34, seco=True); [f(skia.Path().addCircle(-.66 + i * .33, 5.66, .11), OURO if i % 2 else TURQ, .0216, .002, .005, metal=i % 2, rug=.34) for i in range(5)]
        F = arr((.26, 5.5), (.72, 5.5), (.86, 3.75), (.30, 3.65)); f(F, REBOCO, .0208, .003, .008); f([(.32, 4.02), (.84, 4.10)], VERM, .0216, .002, .005, w=.20, seco=True); f([(.32, 3.80), (.85, 3.86)], TURQ, .0217, .002, .005, w=.14, seco=True); greca(E, .34, 4.35, .40, .55, a + .0216, AZUL, traco=.075); f(fita(c8([(.12, 5.58), (.48, 5.78), (.86, 5.54)], 6), [.18, .34, .18]), REBOCO, .0222, .003, .010)
        # --- the near arm back with the club: shoulder, elbow, the hand closed
        c = fita(c8([(-.62, 7.55), (-1.22, 6.75), (-1.36, 6.25), (-1.12, 5.75), (-.95, 5.55)], 12), [.74, .66, .58, .46, .38]); f(c, base, .0200, .008, .040); pele(c, .0200); f([(-1.24, 5.86), (-.86, 5.62)], OURO, .0290, .003, .006, metal=1, rug=.32, w=.16, seco=True); f([(-1.14, 5.70), (-.78, 5.46)], TURQ, .0288, .003, .006, w=.12, seco=True)
        f(c8([(-1.10, 5.52), (-1.16, 5.22), (-.92, 5.00), (-.60, 5.10), (-.56, 5.38), (-.78, 5.56)], 8, True), PELE, .0215, .006, .020); [l([(-1.08 + i * .13, 5.16 - .04 * i + .03), (-.86 + i * .11, 5.34 - .02 * i)], .04, .0012) for i in range(3)]
        # --- the collar of beads and shells, over the shoulders
        for i, (k, r) in enumerate(((VERM, .98), (TURQ, .78), (OURO, .60))): an = np.linspace(-math.pi * .93, -math.pi * .07, 24); P = np.stack([.02 + np.cos(an) * r * 1.02, 8.20 + np.sin(an) * r * .72], 1); f(P, k, .0215 + .0012 * i, .003, .008, w=.21, seco=True, metal=int(k == OURO), rug=.34 if k == OURO else .6); [l([P[j] * 1.0 + arr(0, .09), P[j] - arr(0, .09)], .028, .0009, TRACO, .8) for j in range(1, 24, 2)]
        for i in range(8): an = -math.pi * (.90 - .114 * i); P = arr(.02 + math.cos(an) * 1.12, 8.18 + math.sin(an) * .86); f(c8([P + (-.08, .06), P + (0, -.20), P + (.08, .06)], 6), OSSO, .0222, .003, .008)
        # --- the shield: its fringe, its rim, what it bears
        S = arr(1.42, 6.45); rS = 1.10
        for i in range(9): an = -math.pi / 2 + (i - 4) * .20; pena(E, S + arr(math.cos(an), math.sin(an)) * rS * .88, -math.pi / 2 + (i - 4) * .10, 1.05 - .05 * abs(i - 4), .33, ((PLUMA, TURQ) if i % 2 else (VERM, OCRE)), a + .0228 + .0002 * (i % 2), 0, fio=TRACO)
        ci = lambda r: skia.Path().addCircle(float(S[0]), float(S[1]), float(r)); f(ci(rS), VERM, .0270, .003, .010); f(ci(rS * .90), OURO, .0282, .003, .006, metal=1, rug=.32); f(ci(rS * .80), REBOCO if ag else TURQ, .0284, .008, .10)
        with dentro(E, ci(rS * .79)):
            if ag: greca(E, S[0] - .86, S[1] - .60, 1.72, 1.20, a + .0365, VERM, traco=.17); [f(c8([(S[0] + dx - .1, S[1] + dy), (S[0] + dx, S[1] + dy + .12), (S[0] + dx + .1, S[1] + dy), (S[0] + dx, S[1] + dy - .12)], 4, True), AZUL, .0365, .002, .006) for dx, dy in ((-.45, .70), (.20, .74), (.52, -.72))]
            else:
                for k in range(4): an = TAU * k / 4 + .6; f(fita(c8([S + arr(math.cos(an), math.sin(an)) * .30, S + arr(math.cos(an + .5), math.sin(an + .5)) * .66, S + arr(math.cos(an + 1.0), math.sin(an + 1.0)) * .98], 8), [.10, .22, .30]), REBOCO, .0366, .003, .008)
        disco(E, *S, .30, a + .0385, (AZUL if ag else VERM, TURQ if ag else OCRE, OURO))
        # --- the face in the beast's mouth
        f(np.concatenate([c8([(-.42, 8.0), (-.40, 9.2), (.10, 9.75), (.72, 9.62)], 8), c8([(.72, 9.62), (.83, 9.38), (.84, 9.24), (.95, 9.02), (1.13, 8.84), (1.08, 8.76), (.92, 8.74)], 6), c8([(.92, 8.74), (1.03, 8.66), (.99, 8.57), (.91, 8.55), (1.00, 8.47), (.95, 8.36), (.87, 8.32), (.89, 8.16), (.72, 8.02), (.36, 8.06), (.10, 8.0)], 6)]), PELE, .0215, .008, .035)
        f(c8([(.42, 9.10), (.58, 9.21), (.76, 9.13), (.60, 9.04)], 6, True), OSSO, .0300, .001, .004); f(skia.Path().addCircle(.645, 9.125, .070), TRACO, .0306, .001, .003); l(c8([(.36, 9.12), (.57, 9.25), (.80, 9.15)], 6), .055, .0012); l(c8([(.38, 9.34), (.60, 9.43), (.82, 9.34)], 6), .075, .0010); l([(.72, 8.58), (.93, 8.555)], .04, .0012); l(c8([(.86, 8.82), (.94, 8.80), (.92, 8.88)], 4), .035, .0010); f([(.28, 8.86), (.86, 8.80)], VERM if ag else TRACO, .0296, .0005, .003, w=.13, seco=True) if 1 else None
        disco(E, .10, 8.86, .23, a + .0305, (TURQ, OURO, OURO)); f(skia.Path().addCircle(.965, 8.33, .075), OURO, .0310, .003, .006, metal=1, rug=.3)
        if ag:  # the eagle: the hood of feathers, the open beak over the brow and under the chin
            H = np.concatenate([c8([(-.62, 7.95), (-.98, 8.9), (-1.0, 9.9), (-.50, 10.75), (.28, 10.98), (.92, 10.72)], 10), c8([(.92, 10.72), (1.05, 10.35), (.92, 9.92), (.62, 9.62), (.16, 9.52), (-.16, 9.05), (-.16, 8.35), (.02, 7.90)], 8)]); f(H, OSSO, .0300, .010, .050); plumas_corpo(E, H, (-1.2, 7.8, 1.2, 11.1), .34, a + .0350)
            f(np.concatenate([c8([(.66, 10.68), (1.18, 10.60), (1.66, 10.20), (1.80, 9.72), (1.68, 9.38)], 8), c8([(1.68, 9.38), (1.52, 9.72), (1.22, 9.86), (.80, 9.70), (.60, 9.66)], 8)]), OCRE, .0372, .009, .034); l(c8([(.72, 10.02), (1.18, 10.12), (1.58, 9.82)], 8), .05, .0014); f(c8([(.92, 10.30), (1.05, 10.40), (1.14, 10.28)], 4, True), TRACO, .0440, .001, .004)
            f(np.concatenate([c8([(-.10, 7.92), (.42, 7.80), (.98, 7.82), (1.42, 8.12)], 8), c8([(1.42, 8.12), (1.02, 8.10), (.62, 8.04), (.10, 8.12)], 8)]), OCRE, .0345, .007, .026); f(c8([(-.28, 7.74), (.30, 7.62), (.52, 7.86), (.0, 8.06), (-.34, 8.0)], 8, True), OSSO, .0335, .006, .03)
            f(skia.Path().addCircle(.36, 10.30, .25), OCRE, .0430, .004, .012); f(skia.Path().addCircle(.40, 10.30, .125), TRACO, .0462, .002, .006); l(c8([(.02, 10.52), (.38, 10.64), (.78, 10.46)], 8), .11, .0022)
            for i in range(6): pena(E, arr(-.16 - .16 * i, 10.92 - .06 * i - .015 * i * i), 1.75 + .17 * i, .78 - .03 * i, .30, (PARDO, OSSO), a + .0290 + .0002 * (i % 2), .15, fio=TRACO)
        else:   # the jaguar: the hide's hood with its ear, the muzzle over the brow, the lower jaw under the chin, the teeth
            H = np.concatenate([c8([(-.62, 7.95), (-.98, 8.9), (-.98, 9.9), (-.52, 10.58), (.22, 10.80), (.74, 10.66), (1.20, 10.52), (1.66, 10.44), (1.84, 10.16), (1.78, 9.86), (1.50, 9.70)], 9), c8([(1.50, 9.70), (1.06, 9.66), (.62, 9.62), (.16, 9.52), (-.16, 9.05), (-.16, 8.35), (.02, 7.90)], 8)]); f(H, ONCA, .0300, .011, .055); manchas(E, H, (-1.2, 7.8, .95, 11.0), .42, .150, a + .0405, 5)
            f(np.concatenate([c8([(1.36, 10.52), (1.70, 10.48), (1.90, 10.22), (1.74, 10.12), (1.52, 10.24)], 6)]), '#5a2a20', .0415, .005, .014); f(c8([(.95, 9.98), (1.35, 10.14), (1.78, 10.02), (1.76, 9.80), (1.40, 9.70), (.98, 9.72)], 6, True), OSSO, .0402, .006, .02); [f(skia.Path().addCircle(1.18 + .2 * i, 9.90 + .05 * (i % 2), .035), TRACO, .0462, .001, .002) for i in range(3)]
            for i, (tx, tl) in enumerate(((1.62, .42), (1.38, .20), (1.16, .20), (.94, .18))): f(c8([(tx - .10, 9.76), (tx - .02, 9.76 - tl), (tx + .10, 9.76)], 6), REBOCO, .0385, .004, .012)
            f(np.concatenate([c8([(-.20, 7.92), (.42, 7.70), (1.05, 7.74), (1.44, 8.00), (1.40, 8.20)], 8), c8([(1.40, 8.20), (1.02, 8.10), (.62, 8.04), (.0, 8.14)], 8)]), ONCA, .0345, .008, .030); [f(c8([(tx - .08, 8.10), (tx, 8.10 + tl), (tx + .08, 8.10)], 6), REBOCO, .0385, .004, .010) for tx, tl in ((1.30, .34), (1.10, .16))]; f([(.10, 7.96), (1.30, 7.98)], VERM, .0425, .002, .006, w=.07)
            f(c8([(-.42, 10.50), (-.66, 11.02), (-.20, 11.16), (.10, 10.72)], 7, True), ONCA, .0395, .006, .022); f(c8([(-.36, 10.58), (-.48, 10.90), (-.22, 10.98), (-.06, 10.70)], 7, True), ROSA, .0440, .002, .010); f(c8([(.44, 10.26), (.68, 10.46), (.96, 10.30), (.72, 10.20)], 6, True), REBOCO, .0440, .003, .008); f(skia.Path().addCircle(.74, 10.31, .085), TRACO, .0462, .001, .004); l(c8([(.34, 10.36), (.68, 10.58), (1.06, 10.38)], 8), .09, .0020)
        # --- his song: a scroll of blue breath
        e, r = mo_espiral(.30); P = np.concatenate([c8([(1.28, 8.62), (1.62, 8.66), (1.98, 8.84)], 8)[:-1], arr(1.98, 9.14) + e * [1, -1]]); f(fita(P, [.09, .17, .18, .15, .09]), TURQ, .0060, .004, .010); [f(skia.Path().addCircle(2.02 + .16 * i, 8.52 - .13 * i, .055), REBOCO, .0060, .003, .006) for i in range(2)]


def painel(quem, w=.90, h=2.62, ppm=760):
    """A pillar's panel: the warrior on lime, a border of beads, a ground line, clouds cut in the ground behind him, tone on tone."""
    E = Estela(w, h, ppm, cor='#dccdae'); g = np.random.default_rng(4 if quem == 'aguia' else 8); b = .052
    for j in range(9):  # (tone on tone: the ground is never bare)
        for i in range(4):
            x, y = .06 + (i + .5 * (j % 2)) * .235, .30 + j * .285; e, r = mo_espiral(.062); E.forma(fita(e * [1 if (i + j) % 2 else -1, 1] + [x, y], [.022, .020, .016, .010]), '#cbb890', .0014, .0012, .005); E.forma([(x - .10, y - .085), (x + .10, y - .085)], '#cbb890', .0014, .0010, .004, w=.013)
    guerreiro(E, w / 2 + .012, .155, .1655, quem)
    for x in (0, w - b): E.forma([(x, 0), (x + b, 0), (x + b, h), (x, h)], '#17604f', .010, .002, .006)
    n = int(h / .047)
    for i in range(n):
        for x in (b / 2, w - b / 2): E.forma(skia.Path().addCircle(x, (i + .5) * h / n, .0165), OSSO if i % 4 else OCRE, .0112, .006, .0165)
    E.forma([(b, .115), (w - b, .115), (w - b, .148), (b, .148)], OCRE, .012, .003, .008)
    for i in range(6): greca(E, b + .002 + i * (w - 2 * b - .004) / 6, .008, (w - 2 * b - .004) / 6, .098, .009, '#2a8f8c' if i % 2 else REBOCO, traco=.016)
    return E


def faixa(qual, w=.95, h=.42, ppm=760):
    """A pillar's band: 'greca', the stepped fret; 'discos', the discs of precious stone hung with plumes."""
    E = Estela(w, h, ppm, cor='#1a5f58' if qual == 'greca' else '#7d2219')
    for y, c in ((0, OCRE), (h - .036, OCRE), (.036, '#96291f' if qual == 'greca' else '#17604f'), (h - .064, '#96291f' if qual == 'greca' else '#17604f')): E.forma([(0, y), (w, y), (w, y + (.036 if c == OCRE else .028)), (0, y + (.036 if c == OCRE else .028))], c, .010 if c == OCRE else .006, .004, .010)
    if qual == 'greca':
        for i in range(3): greca(E, .012 + i * (w - .024) / 3, .072, (w - .024) / 3 - .010, h - .148, .012, REBOCO, traco=.040, degraus=4); greca(E, .012 + i * (w - .024) / 3 + .004, .072, (w - .024) / 3 * .40, .10, .0165, '#b5382a', traco=.012, degraus=2)
    else:
        for i in range(3):
            x = (i + .5) * w / 3
            for k in range(7): pena(E, arr(x + (k - 3) * .026, .19), -math.pi / 2 + (k - 3) * .10, .115, .036, ((PLUMA, TURQ) if k % 2 else (OCRE, VERM)), .007 + .0002 * (k % 2), 0, fio=TRACO)
            disco(E, x, .245, .098, .013, (TURQ, '#96291f', OURO))
        for i in range(4): x = i * w / 3; E.forma([(x - .010, .085), (x + .010, .085), (x + .010, h - .075), (x - .010, h - .075)], OCRE, .010, .003, .006)
    return E


def mo_espiral(R, voltas=1.5, fim=.18, n=50):
    a = np.linspace(0, voltas * TAU, n); r = R * np.exp(-math.log(1 / fim) / (voltas * TAU) * a); return np.stack([np.sin(a) * r, np.cos(a) * r], 1), r
