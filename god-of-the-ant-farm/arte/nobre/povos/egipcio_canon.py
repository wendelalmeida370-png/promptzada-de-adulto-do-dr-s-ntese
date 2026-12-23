# egipcio_canon: the drawing hand of the Egyptian ateliers — what is carved and painted on the columns, hammered on the throne, run
# along the canopy: dressed people by the canon (eighteen squares from the sole to the brow, the head in profile, the shoulders
# square), a falcon-headed and a horned one, wings, rearing cobras, the beetle, plants, invented signs. Original drawings.
#   E = Estela(1.65, 3.25, 1240)                       # metres, and points a metre; y up from the foot
#   E.forma(path, '#1f3a7a', alto=.004, r=.01)          # a shape: its colour, how high, how wide its round shoulder; metal=1 gold
#   E.risca(path, .002, .001, '#1c1a18')                # a line cut in (and painted)
#   z, cor, rug, met, dentro = E.campos()               # metres, linear colour, roughness, metal, 1 where anything is drawn
# All the shapes are drawn once, on three canvases at the same time (the colour, whose each point is, the cut lines): a sheet of a
# thousand shapes costs one distance map, not a thousand.
import math, os, sys
import numpy as np, skia
from scipy import ndimage as nd
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.dirname(AQUI)) if p not in sys.path]
import motivos as mo
from motivos import via, curva, fita
from cores import EGIPCIO as K
from tinta import lin
TAU = 2 * math.pi
OURO, AZUL, TURQ, VERM, OCRE, VERDE, PRETO, GESSO = K['ouro'], K['azul'], K['turquesa'], K['vermelho'], K['ocre'], K['verde'], K['preto'], K['gesso']
PELE_H, PELE_M = '#9a4a2c', '#cf9148'  # (a man's skin, a woman's: the old convention of the painters)


class Estela:
    def __init__(self, w, h, ppm, cor=GESSO, rug=.72, fundo=0.0):
        self.w, self.h, self.ppm = w, h, ppm; self.W, self.H = int(round(w * ppm)), int(round(h * ppm)); self.sup = [skia.Surface(self.W, self.H) for _ in range(3)]; self.cv = [s.getCanvas() for s in self.sup]
        self.cv[0].clear(self._c(cor)); self.cv[1].clear(skia.ColorBLACK); self.cv[2].clear(skia.ColorBLACK); self.ids = [(fundo, 0.0, .01, rug, 0.0)]
        for c in self.cv: c.translate(0, self.H); c.scale(self.W / w, -self.H / h)
    def _c(self, h): return skia.Color(*(int(h[i:i + 2], 16) for i in (1, 3, 5)))
    def em(self, x=0, y=0, k=1, vira=False, g=0):
        """The pen's place: with E.em(x, y, k): … — moved, sized, mirrored, turned (radians)."""
        E = self
        class _:
            def __enter__(s):
                for c in E.cv: c.save(); c.translate(x, y); c.rotate(math.degrees(g)); c.scale(-k if vira else k, k)
                E.k = getattr(E, 'k', 1.0) * k; s.k = k
            def __exit__(s, *a):
                for c in E.cv: c.restore()
                E.k /= s.k
        return _()
    k = 1.0
    def _id(self, alto, dom, r, rug, met):
        q = (alto, dom, r, rug, met)
        if q in self.ids[-60:]: return len(self.ids) - 1 - self.ids[::-1].index(q)  # (the same make, the same number: but then two that touch are one — vary alto a hair to part them)
        self.ids.append(q); return len(self.ids) - 1
    def forma(self, p, cor, alto=.004, dom=.004, r=.008, rug=.68, metal=0, w=None, seco=False):
        """A shape at `alto` metres with a dome of `dom` over its shoulder r; w: drawn as a stroke that wide (seco: its ends cut straight)."""
        p = p if isinstance(p, skia.Path) else via(p, w is None); i = self._id(round(alto, 5), dom, r, rug, metal); a = skia.Paint(AntiAlias=True, Color=self._c(cor)); b = skia.Paint(AntiAlias=False, Color=skia.Color(i & 255, i >> 8, 0)); pr = skia.Paint(AntiAlias=True, Color=skia.ColorBLACK)
        if w: a, b, pr = (mo.traca(q, w, int(seco)) for q in (a, b, pr))
        for c, q in zip(self.cv, (a, b, pr)): c.drawPath(p, q)
        return self
    def risca(self, p, w, fundo=.001, cor=None, k=1.0):
        """A line cut `fundo` metres deep, painted cor."""
        p = p if isinstance(p, skia.Path) else via(p); g = int(np.clip(fundo / .004, 0, 1) * 255); self.cv[2].drawPath(p, mo.traca(skia.Paint(AntiAlias=True, Color=skia.Color(g, g, g)), w))
        if cor: c = self._c(cor); self.cv[0].drawPath(p, mo.traca(skia.Paint(AntiAlias=True, Color=skia.ColorSetA(c, int(255 * k))), w))
        return self
    def campos(self, incha=.0, ri=.05, beira=0.0, rb=.007):
        """The sheet's fields: z, colour, roughness, metal, 1 where drawn. incha: every figure swells that much toward its middle; beira: the ground's lip cut down that much beside a figure (sunk relief)."""
        A = [s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType) for s in self.sup]; I = A[1][..., 0].astype(np.int32) + (A[1][..., 1].astype(np.int32) << 8); T = np.array(self.ids, np.float32); I = np.minimum(I, len(T) - 1)
        b = np.zeros(I.shape, bool); b[:, 1:] |= I[:, 1:] != I[:, :-1]; b[1:] |= I[1:] != I[:-1]; b[:, :-1] |= b[:, 1:]; d = nd.distance_transform_edt(~b).astype(np.float32) / self.ppm; q = np.clip(d / T[I, 2], 0, 1); z = T[I, 0] + T[I, 1] * np.sqrt(1 - (1 - q) ** 2) * (I > 0)
        if beira: z -= beira * np.clip(1 - d / rb, 0, 1) ** 1.5 * (I == 0)
        if incha: di = nd.distance_transform_edt(I > 0).astype(np.float32) / self.ppm; q = np.clip(di / ri, 0, 1); z += incha * np.sqrt(1 - (1 - q) ** 2)
        L = A[2][..., 0].astype(np.float32) / 255; z -= L * .004; c = A[0][..., :3].astype(np.float32) / 255; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); return z, c.astype(np.float32), T[I, 3], T[I, 4], (I > 0).astype(np.float32)


# ------------------------------ plants, signs ------------------------------
def papiro(E, x, y, R, alto=.004, cores=(VERDE, TURQ, OCRE), metal=0, abre=1.0):
    """An open umbel, its foot at (x, y), R tall: the fan, its rays, its sepals."""
    with E.em(x, y, R):
        f = [(-.09, 0), (-.16, .35), (-.42 * abre, .72), (-.74 * abre, .97), (-.40 * abre, 1.03), (0, 1.05), (.40 * abre, 1.03), (.74 * abre, .97), (.42 * abre, .72), (.16, .35), (.09, 0)]; E.forma(np.concatenate([curva(f[:4], 10), curva(f[3:8], 8), curva(f[7:], 10)]), cores[0], alto, .003, .010, metal=metal)
        for i in range(-5, 6): a = i / 5; E.risca(curva([(a * .06, .10), (a * .20 * abre, .5), (a * .66 * abre, 1.0)], 10), .022, .0010, cores[1] if not metal else None)
        for a, h in ((-1, .55), (1, .55), (0, .66)): E.forma(curva([(a * .02 - .05, 0), (a * .16 - .09, h * .5), (a * .30, h), (a * .16 + .09, h * .5), (a * .02 + .05, 0)], 10), cores[2], alto + .0012 + .0001 * a, .002, .006, metal=metal)


def lotus(E, x, y, R, alto=.004, cores=(AZUL, GESSO, VERDE), metal=0, g=0):
    """A lotus in flower: its petals behind and in front, its sepals."""
    with E.em(x, y, R, g=g):
        def pt(a, L, w): q = np.array([(0, 0), (-w * .8, .30 * L), (-w, .55 * L), (0, L), (w, .55 * L), (w * .8, .30 * L)]); c = np.concatenate([curva(q[:4], 8), curva(q[3:].tolist() + [(0, 0)], 8)]); s, k = math.sin(a), math.cos(a); return np.stack([c[:, 0] * k + c[:, 1] * s, -c[:, 0] * s + c[:, 1] * k], 1)
        for i, a in enumerate((-.62, .62, -.36, .36, -.12, .12)): E.forma(pt(a, .98, .10), cores[1], alto + .0001 * i, .002, .006, metal=metal)
        for i, a in enumerate((-.80, .80, -.27, .27)): E.forma(pt(a, 1.02, .13), cores[0], alto + .0012 + .0001 * i, .002, .007, metal=metal)
        E.forma(pt(0, 1.04, .15), cores[0], alto + .002, .002, .007, metal=metal)
        for i, a in enumerate((-1.02, 1.02)): E.forma(pt(a, .92, .12), cores[2], alto + .0025 + .0001 * i, .002, .007, metal=metal)


def botao(E, x, y, R, alto=.004, cores=(AZUL, GESSO, VERDE), metal=0, g=0):
    with E.em(x, y, R, g=g):
        E.forma(np.concatenate([curva([(0, 0), (-.17, .22), (-.17, .55), (0, 1)], 10), curva([(0, 1), (.17, .55), (.17, .22), (0, 0)], 10)]), cores[1], alto, .003, .010, metal=metal)
        for s in (-1, 1): E.forma(np.concatenate([curva([(0, 0), (s * .19, .20), (s * .17, .50), (s * .05, .80)], 10), curva([(s * .05, .80), (s * .03, .4), (0, 0)], 6)]), cores[2], alto + .0010 + .0001 * s, .002, .006, metal=metal)


def cobra(E, x, y, H, alto=.004, cores=(OCRE, VERM, AZUL, TURQ), metal=0, disco=True, vira=False, coroa=None, cauda=True):
    """A cobra reared, its hood spread to the eye, its head to the side, its tail in waves behind: H tall to the top of its head."""
    with E.em(x, y, H, vira=vira):
        if cauda: E.forma(fita(curva([(.02, .10), (-.16, .05), (-.30, .16), (-.44, .05), (-.60, .08), (-.72, .03)], 14), [.10, .10, .09, .08, .05, .02]), cores[0], alto, .004, .012, metal=metal)
        E.forma(np.concatenate([curva([(-.10, .0), (-.13, .16), (-.205, .40), (-.20, .62), (-.11, .80), (-.045, .90)], 12), curva([(.075, .90), (.11, .80), (.185, .62), (.19, .40), (.13, .16), (.12, 0)], 12)]), cores[0], alto + .0005, .005, .020, metal=metal)
        for i, yy in enumerate(np.linspace(.12, .74, 9)): m = .055 + .03 * math.sin((yy - .1) * 4.4); E.forma([(-m, yy), (m, yy), (m * .96, yy + .048), (-m * .96, yy + .048)], cores[1 + i % 3], alto + .0045 + .0001 * (i % 2), .001, .004)
        for s in (-1, 1): E.forma(mo.curva([(s * .115, .40), (s * .165, .48), (s * .155, .58), (s * .105, .62), (s * .085, .50)], 8, True), cores[2], alto + .0046 + .00005 * s, .001, .004)
        E.forma(np.concatenate([curva([(-.075, .86), (-.085, .95), (-.03, 1.0), (.06, .995), (.17, .955), (.215, .915)], 10), curva([(.215, .915), (.19, .885), (.10, .875), (.04, .855)], 8)]), cores[0], alto + .0055, .004, .014, metal=metal)
        E.forma(via(curva([(.055, .950), (.085, .966), (.12, .948), (.085, .938)], 6, True), True), PRETO, alto + .009, .0005, .003); E.risca([(.20, .912), (.11, .902), (.06, .905)], .008, .0008)
        if disco: E.forma(skia.Path().addCircle(.0, 1.155, .145), VERM if not metal else OURO, alto + .002, .006, .025, metal=metal and 1); E.risca(skia.Path().addCircle(.0, 1.155, .118), .010, .0008)


def oval_real(E, x, y, w, h, alto=.003, ouro=0, seed=0, fundo=None):
    """The rope ring round a name: invented signs in it, one over the other."""
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w / 2, y, x + w / 2, y + h), w / 2, w / 2); p = skia.Path().addRRect(r); E.forma(skia.Path().addRect(skia.Rect.MakeLTRB(x - w * .55, y - h * .055, x + w * .55, y - h * .005)), OCRE, alto + .001, .002, .006, metal=ouro); E.forma(p, OCRE, alto + .001, .002, .006, metal=ouro); q = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w * .40, y + w * .10, x + w * .40, y + h - w * .10), w * .4, w * .4)); E.forma(q, fundo or GESSO, alto - .001, 0, .004)
    n = max(2, int(round(h / w * 1.05))); c = [VERM, AZUL, VERDE, PRETO, TURQ]
    for i in range(n): sinal(E, x, y + w * .32 + (h - w * .64) * (i + .5) / n, min(w * .52, (h - w * .64) / n * .86), (seed * 5 + i * 3) % 9, c[(seed + i) % 5], alto + .001)


def sinal(E, x, y, s, k, cor, alto=.003, metal=0):
    """An invented sign, s wide, its middle at (x, y): a bird, a reed, an eye, water, a hill, a feather, a basket, a star, a bud. (Nothing is written.)"""
    f = lambda p, c=cor, a=0.0, **q: E.forma(p, c, alto + a, .0015, .004, metal=metal, **q)
    with E.em(x, y, s):
        if k == 0:  # (a bird at rest)
            f(np.concatenate([curva([(.50, .28), (.34, .34), (.26, .46), (.10, .44), (.04, .30), (-.10, .10), (-.34, -.10), (-.52, -.30)], 8), curva([(-.52, -.30), (-.28, -.27), (0, -.28), (.20, -.10), (.28, .12), (.32, .24), (.50, .28)], 8)])); f([(-.02, -.26), (.02, -.50), (.12, -.50)], w=.05); E.risca(curva([(.10, .12), (-.06, -.06), (-.36, -.20)], 8), .035, .0012)
        elif k == 1: f(fita(curva([(0, -.5), (0, .1), (.10, .42)], 10), [.07, .10, .03])); f(np.concatenate([curva([(0, -.05), (.24, .16), (.28, .40), (.10, .5)], 8), [(0, -.05)]]), a=.0004)
        elif k == 2: f(np.concatenate([curva([(-.52, 0), (-.18, .22), (.18, .20), (.52, -.02)], 10), curva([(.52, -.02), (.12, -.14), (-.22, -.12), (-.52, 0)], 10)])); f(skia.Path().addCircle(0, .04, .13), GESSO, .001); f(skia.Path().addCircle(0, .04, .075), PRETO, .002); f(fita(curva([(-.02, -.12), (-.10, -.34), (-.26, -.40)], 8), [.07, .05, .06]), a=.0003); f(fita(curva([(-.5, .22), (0, .38), (.5, .18)], 10), [.03, .07, .03]), a=.0003)
        elif k == 3:
            for j in (-.22, 0, .22): f([(-.5 + i / 8, j + (.07 if i % 2 else -.07)) for i in range(9)], w=.075, a=.0001 * (j > 0))
        elif k == 4: f(np.concatenate([[(-.5, -.25)], curva([(-.5, -.05), (-.28, .28), (-.04, -.06), (.04, -.06), (.28, .28), (.5, -.05)], 8), [(.5, -.25)]]))
        elif k == 5: f(np.concatenate([curva([(-.06, -.5), (-.20, 0), (-.16, .34), (.10, .5)], 10), curva([(.24, .34), (.20, .0), (.06, -.5)], 10)])); E.risca(curva([(0, -.48), (.0, 0), (.06, .42)], 8), .04, .0012)
        elif k == 6: f(np.concatenate([[(-.5, .16)], curva([(-.42, -.10), (0, -.30), (.42, -.10)], 10), [(.5, .16)]])); E.risca([(-.42, .06), (.42, .06)], .035, .001)
        elif k == 7: f(via([(.5 * (1 if i % 2 == 0 else .30) * math.sin(TAU * i / 10), .5 * (1 if i % 2 == 0 else .30) * math.cos(TAU * i / 10)) for i in range(10)], True))
        else: botao(E, 0, -.5, 1.0, alto, (cor, cor, cor), metal)


def estrela(E, x, y, r, cor=OCRE, alto=.002, metal=0): E.forma(via([(x + r * (1 if i % 2 == 0 else .26) * math.sin(TAU * i / 10), y + r * (1 if i % 2 == 0 else .26) * math.cos(TAU * i / 10)) for i in range(10)], True), cor, alto, .0015, .004, metal=metal)


# ------------------------------ wings ------------------------------
def asa(E, x, y, L, H, alto=.004, vira=False, cores=(AZUL, TURQ, VERM, GESSO), metal=0, n=15, cai=1.22, sobe=.10):
    """A wing stretched to the side from (x, y), L long, its feathers hanging H at the root: the long ones, the short ones, the scales of the arm.
    metal: each feather a coloured stone in its gold cell. sobe: how much the arm rises toward its tip (of L)."""
    a0, a1, b0, b1 = -math.pi / 2 - .04, -math.pi / 2 + cai, .60 * L, H; braco = curva([(0, 0), (.22, sobe * .8), (.50, sobe * 1.05), (.66, sobe * .75)], 20) * [L, L]; at = lambda t: np.array([np.interp(t, np.linspace(0, 1, len(braco)), braco[:, k]) for k in (0, 1)])
    def pena(p, a, l, w, cor, cor2, al):
        s = np.array([(-.38, 0), (-.5, .35), (-.52, .78), (-.36, .94), (0, 1.0), (.36, .94), (.52, .78), (.5, .35), (.38, 0)]); q = curva(s, 6) * [w, l]; d = np.array([math.cos(a), math.sin(a)]); nn = np.array([-d[1], d[0]]); P = p + np.outer(q[:, 1], d) + np.outer(q[:, 0], nn)
        if metal:
            E.forma(P, OURO, al + .0010, .0008, .0016, .30, 1); qi = curva(s, 6) * [w * .72, l * .93]; E.forma(p + np.outer(qi[:, 1], d) + np.outer(qi[:, 0], nn), cor, al + .0004, .0012, .004, .42); qp = curva(np.array([(-.46, .74), (-.50, .80), (-.36, .94), (0, 1), (.36, .94), (.50, .80), (.46, .74), (0, .68)]), 5, True) * [w * .72, l * .93]; E.forma(p + np.outer(qp[:, 1], d) + np.outer(qp[:, 0], nn), cor2, al + .0005, .0012, .004, .42)
        else:
            E.forma(P, cor, al, .0022, .007); qp = curva(np.array([(-.46, .74), (-.52, .80), (-.36, .94), (0, 1), (.36, .94), (.52, .80), (.46, .74), (0, .70)]), 5, True) * [w, l]; E.forma(p + np.outer(qp[:, 1], d) + np.outer(qp[:, 0], nn), cor2, al + .0001, .0022, .007)
        E.risca([p + d * l * .10, p + d * l * .97], w * .10, .0012, None if metal else PRETO, .55)
    with E.em(x, y, 1, vira=vira):
        for fila, (m, ta, tb, la, lb, wk, c, c2) in enumerate(((n, .0, 1, 1.0, None, 1.0, cores[0], cores[2]), (n - 1, .0, .97, .62, .42, .98, cores[1], cores[0]), (n - 2, .0, .93, .34, .24, .95, cores[2], cores[3]))):
            for i in range(m)[::-1]:
                t = i / (m - 1); p = at(ta + (tb - ta) * t); a = a0 + (a1 - a0) * t ** 1.15; l = (H * (1 - t ** 2) + (L * .52) * t ** 1.3 * 1.0 + H * .35 * t * (1 - t)) if lb is None else (H * la * (1 - t) + L * .52 * lb * 1.25 * t); w = (L * .70 / m * 1.12 * wk) * (1 - .1 * t) + .0; pena(p, a, l, w, c, c2, alto + .0016 * fila + .00012 * (i % 3))
        for r in range(3):  # (the scales of the arm)
            for i in range(m := n + 4):
                t = (i + .5 * (r % 2)) / m; p = at(min(t, 1)) + [0, -H * (.10 - .055 * r)]; a = a0 + (a1 - a0) * t ** 1.15; pena(p, a, H * .15 * (1 - .35 * t), L * .66 / m * 1.25, cores[(i + r) % 2 * 3], cores[2] if r else cores[1], alto + .0052 + .0008 * r + .0001 * (i % 2))
        E.forma(fita(np.concatenate([[(-.0, .006 * L)], braco + [0, H * .03]]), [H * .11, H * .10, H * .06]), OURO if metal else OCRE, alto + .0082, .0015, .006, .32 if metal else .68, 1 if metal else 0)


def sol(E, x, y, r, alto=.006, metal=0, cor=VERM): E.forma(skia.Path().addCircle(x, y, r), OURO if metal else OCRE, alto, .003, .008, .3 if metal else .68, metal); E.forma(skia.Path().addCircle(x, y, r * .86), cor, alto + .0005, .006, r * .7, .4 if metal else .6)


def escaravelho(E, x, y, H, alto=.005):
    """The beetle that rolls the sun: H tall from its hind feet to its horns."""
    with E.em(x, y, H):
        for s in (-1, 1):
            for q, ww in (([(s * .16, .55), (s * .33, .66), (s * .27, .84), (s * .16, .98)], .05), ([(s * .18, .40), (s * .40, .42), (s * .42, .26)], .045), ([(s * .15, .24), (s * .32, .20), (s * .24, .04), (s * .13, -.05)], .05)): E.forma(fita(curva(q, 10), [ww, ww * .9, ww * .7]), AZUL, alto, .003, .010)
        E.forma(np.concatenate([curva([(0, .0), (-.17, .07), (-.235, .28), (-.215, .50), (0, .54)], 10), curva([(0, .54), (.215, .50), (.235, .28), (.17, .07), (0, 0)], 10)]), AZUL, alto + .002, .008, .045)
        for s in (-1, 0, 1): E.risca(curva([(s * .02, .51), (s * .10, .28), (s * .04, .03)], 10), .014, .0016, OCRE)
        E.forma(np.concatenate([curva([(-.21, .53), (-.20, .68), (0, .735), (.20, .68), (.21, .53)], 10), [(0, .555)]]), TURQ, alto + .003, .007, .035); E.forma(np.concatenate([curva([(-.115, .72), (-.12, .82), (-.05, .86), (0, .83), (.05, .86), (.12, .82), (.115, .72)], 8)]), AZUL, alto + .0035, .005, .02)


# ------------------------------ people by the canon (facing right; units: squares, the sole at 0, the brow at 18) ------------------------------
class Gente:
    """One dressed person drawn at (x, y), h metres from the sole to the brow. par: the arms, each [shoulder, elbow, wrist] in squares; veste 'rei' | 'deus' | 'rainha' | 'deusa';
    cabeca 'coroa-azul' | 'dupla' | 'falcao' | 'chifres' | 'plumas' | 'peruca'; senta: seated on a block throne. metal: on gold — the flesh is gold leaf, the cloth and the stones colour."""
    def __init__(self, E, x, y, h, vira=False, veste='rei', cabeca='coroa-azul', bracos=None, maos=(), senta=False, alto=.0, metal=0):
        self.E, self.a, self.m = E, alto, metal; self.pele = PELE_M if veste in ('rainha', 'deusa') else PELE_H; self.mul = veste in ('rainha', 'deusa'); u = h / 18; self.senta = senta
        with E.em(x, y, u, vira=vira):
            self.u = u
            if senta: self.pernas_sentado(veste)
            for q in E.cv: q.save(); q.translate(0, -3.4 if senta else 0)  # (a seated one's trunk stands on the seat, not on the legs)
            b = bracos or [[(2.5, 15.1), (3.9, 12.8), (6.5, 13.9)], [(-2.4, 15.0), (.5, 12.5), (5.2, 13.0)]]
            if len(b) > 0: self.braco(b[0], 0, *(maos[0] if len(maos) > 0 else ('aberta',)))
            if not senta: self.pernas(veste)
            self.tronco(veste); self.colar(); self.cabeca(cabeca)
            self.cinto() if senta else None
            if len(b) > 1: self.braco(b[1], 1, *(maos[1] if len(maos) > 1 else ('aberta',)))
            for q in E.cv: q.restore()
    def f(self, p, cor, a, d=.004, r=.10, rug=.68, metal=None, w=None, seco=False): self.E.forma(p, cor, self.a + a, d, r * self.u, .30 if cor == OURO and self.m else rug, (1 if cor == OURO and self.m else 0) if metal is None else metal, w=w, seco=seco); return self
    def l(self, p, w=.07, f=.0010, cor=None, k=.6): self.E.risca(p, w, f, cor, k); return self
    def pe(self, x):  # (a foot, its heel at x: sandals of gold)
        self.f(np.concatenate([curva([(x - .10, .12), (x - .16, .55), (x + .22, 1.25)], 8), curva([(x + 1.32, 1.35), (x + 1.75, .92), (x + 2.7, .55), (x + 3.35, .42), (x + 3.5, .18), (x + 3.4, .06)], 8), [(x + .05, .04)]]), self.pele, .0021, .004, .45); self.f([(x - .10, .03), (x + 3.5, .03)], OURO if self.m else GESSO, .0026, .001, .06, w=.16)
        for i in range(3): self.l([(x + 2.75 + i * .22, .42), (x + 2.95 + i * .22, .14)], .05, .0008)
    def canela(self, x0, x1, y1):  # (the shin from the ankle over x0 to the hem at x1, y1)
        d = x1 - x0; self.f(np.concatenate([curva([(x0 + .20, .9), (x0 + .16 + d * .15, 2.0), (x0 - .28 + d * .5, 3.6), (x0 - .20 + d, y1)], 8), curva([(x0 + 1.75 + d, y1), (x0 + 1.50 + d * .5, 3.4), (x0 + 1.22 + d * .15, 2.0), (x0 + 1.34, .9)], 8)]), self.pele, .0021, .004, .45)
    def pernas(self, veste):
        E, L = self.E, self.l
        if self.mul:  # (a long sheath, the feet close)
            self.canela(-1.5, -1.5, 2.4); self.canela(-.1, -.3, 2.4); self.pe(-1.5); self.pe(-.1); c = VERM if veste == 'deusa' else GESSO; P = np.concatenate([curva([(-1.15, 11.6), (-1.95, 9.9), (-1.85, 8.2), (-1.55, 5.5), (-1.55, 1.7)], 10), curva([(1.75, 1.7), (1.55, 5.4), (1.62, 8.4), (1.55, 9.8), (1.10, 11.6)], 10)]); self.f(P, c, .0040, .005, 1.1)
            if veste == 'deusa':
                for y in np.arange(2.3, 11.4, .62):  # (a net of beads)
                    for k in range(-3, 4): self.l([(k * .55 - .28, y), (k * .55, y + .31), (k * .55 + .28, y)], .075, .0009, OCRE, .9)
                self.f([(-1.55, 1.75), (1.75, 1.75)], TURQ, .0048, .0015, .2, w=.42, seco=True)
            else:
                for k in np.linspace(-1, 1, 13): L(curva([(k * .75, 11.4), (k * 1.35 - .1, 8.5), (k * 1.45 + .05, 1.8)], 10), .07, .0012, OCRE, .45)
                self.f([(.35, 11.2), (.75, 7.0), (.55, 4.6)], VERM, .0050, .0015, .16, w=.44); self.f([(.05, 11.2), (.15, 7.4), (-.15, 5.4)], VERM, .0049, .0015, .16, w=.44)
        else:
            alto_ = veste == 'deus'; h0 = 6.4 if alto_ else 3.1; self.canela(1.5, .55, h0 + .5); self.pe(1.5); self.canela(-2.4, -1.5, h0 + .5); self.pe(-2.4)
            if alto_:  # (the short kilt of a god over the knees, its bull's tail behind; the legs full)
                self.f(np.concatenate([curva([(-1.25, 11.5), (-2.0, 9.9), (-2.25, 8.4), (-2.55, 6.1)], 10), curva([(2.75, 6.0), (2.55, 8.2), (1.75, 10.2), (1.30, 11.5)], 10)]), OCRE if not self.m else GESSO, .0040, .005, .9)
                for k in np.linspace(-.95, 1, 15): L(curva([(k * .5 + .55, 11.2), (k * 1.7 + .3, 8.8), (k * 2.5 + .1, 6.1)], 8), .07, .0011, VERM, .55)
                self.f([(-1.5, 11.0), (-2.7, 8.6), (-2.9, 5.0), (-2.75, 2.6)], AZUL, .0030, .002, .15, w=.34); self.f(np.array([(.35, 11.0), (1.35, 11.0), (1.75, 7.2), (.9, 7.0)]), AZUL, .0052, .002, .2); [self.f([(.52 + .02 * i, 10.4 - i * .62), (1.42 + .05 * i, 10.4 - i * .62)], (TURQ, VERM, OCRE)[i % 3], .0060, .001, .1, w=.26, seco=True) for i in range(6)]
            else:  # (the king's long pleated robe, the apron with its two cobras)
                self.f(np.concatenate([curva([(-1.25, 11.5), (-2.05, 9.8), (-2.2, 7.8), (-2.75, 5.2), (-3.35, 3.0)], 10), curva([(3.65, 2.75), (3.0, 5.4), (2.55, 8.0), (1.75, 10.2), (1.32, 11.5)], 10)]), GESSO, .0036, .005, 1.0)
                for k in np.linspace(-1, 1, 21): L(curva([(k * .55 + .25, 11.2), (k * 1.6 + .2, 8.4), (k * 3.2 + .15, 3.05)], 10), .07, .0013, OCRE, .5)
                self.f(np.array([(.10, 11.2), (1.25, 11.2), (1.95, 6.3), (.35, 6.1)]), OCRE if not self.m else OURO, .0055, .002, .2)
                for i in range(8): self.f([(.27 + .02 * i, 10.75 - i * .60), (1.20 + .085 * i, 10.75 - i * .60)], (AZUL, VERM, TURQ)[i % 3], .0064, .001, .1, w=.30, seco=True)
                for s in (.45, 1.85): self.f(fita(curva([(s, 6.2), (s + .05, 5.6), (s + .25, 5.4)], 6), [.30, .34, .22]), VERM, .0066, .002, .1)
                self.f([(1.35, 11.0), (2.6, 8.0), (3.0, 5.6)], VERM, .0050, .0015, .12, w=.34); self.f([(1.35, 11.1), (2.15, 8.4), (2.3, 6.2)], AZUL, .0052, .0015, .12, w=.30)
        self.cinto()
    def cinto(self): self.f([(-1.3, 11.45), (0, 11.32), (1.35, 11.45)], OURO if self.m else OCRE, .0070, .002, .18, w=.52, seco=True); self.l([(-1.2, 11.45), (0, 11.32), (1.3, 11.45)], .09, .001, AZUL, 1)
    def pernas_sentado(self, veste):
        """Seated: the seat at 4.3 squares, the knee at 5.8; the hem at the shin."""
        self.canela(4.1, 4.0, 2.6); self.pe(4.1); self.canela(3.2, 3.1, 2.6); self.pe(3.2); c = GESSO if veste in ('rei', 'rainha') else (VERM if veste == 'deusa' else OCRE)
        self.f(np.concatenate([curva([(-1.25, 8.3), (-2.0, 6.9), (-2.3, 5.4), (-1.95, 4.25)], 10), curva([(2.4, 4.15), (3.2, 3.6), (3.0, 1.75)], 8), curva([(5.95, 1.65), (6.15, 3.6), (6.05, 5.2), (5.3, 6.25), (3.2, 6.65), (1.7, 7.2), (1.32, 8.3)], 10)]), c, .0038, .006, 1.2)
        for k in np.linspace(0, 1, 14): self.l(curva([(-1.0 + k * 2.1, 8.0), (-1.7 + k * 3.7, 6.6 - .1 * k), (1.2 + k * 3.6, 4.75 + 1.1 * k), (3.2 + k * 2.6, 3.7 + k * 1.1), (3.0 + k * 2.75, 1.8)], 8), .07, .0012, OCRE, .5)
        self.f(curva([(1.0, 7.9), (2.4, 6.4), (4.1, 5.9), (4.7, 5.0), (4.6, 2.6)], 8), VERM, .0050, .0015, .14, w=.42, seco=True); self.f(curva([(1.1, 8.0), (2.8, 6.3), (4.8, 5.8), (5.4, 4.9), (5.3, 2.9)], 8), AZUL, .0052, .0015, .14, w=.36, seco=True)
    def tronco(self, veste):
        w = .82 if self.mul else 1.0; c = {'rei': GESSO, 'rainha': GESSO, 'deus': TURQ, 'deusa': VERM}[veste]
        self.f(np.concatenate([curva([(-1.24, 11.4), (-1.55 * w, 12.7), (-2.1 * w, 13.9), (-3.0 * w, 15.0), (-2.75 * w, 15.65), (-1.5 * w, 16.15), (-.55, 16.45)], 10), curva([(.72, 16.45), (1.6 * w, 16.15), (2.75 * w, 15.65), (3.0 * w, 15.0), (2.2 * w, 13.9), (1.70 * (w if not self.mul else 1.05), 12.8), (1.32, 11.4)], 10)]), c, .0040, .006, 1.1)
        if veste == 'deus':
            for j in range(9):
                for k in range(-4, 5):
                    x_, y_ = k * .52 + .26 * (j % 2), 11.9 + j * .40
                    if abs(x_) < 1.35 + (y_ - 11.9) * .30: self.l(curva([(x_ - .26, y_ + .2), (x_, y_ - .12), (x_ + .26, y_ + .2)], 5), .07, .001, AZUL, .9)
        elif veste == 'deusa':
            for k in range(-3, 4): self.l([(k * .5, 11.6), (k * .62, 14.4)], .07, .0009, OCRE, .8)
        else:
            for k in np.linspace(-1, 1, 11): self.l(curva([(k * 1.0, 11.6), (k * 1.6 + .1, 13.4), (k * 2.4, 15.2)], 6), .07, .0011, OCRE, .5)
    def colar(self):
        cores = [TURQ, VERM, AZUL, OCRE if not self.m else TURQ, VERM]; w = .86 if self.mul else 1.0
        for i in range(5):  # (the broad collar: rows of beads, from the hem in)
            r = 2.42 - i * .37; a = np.linspace(-math.pi * .97, -math.pi * .03, 26); P = np.stack([.08 + np.cos(a) * r * w, 16.35 + np.sin(a) * r * .86], 1); self.f(P, OURO if self.m else OCRE, .0072 + .0004 * i, .001, .1, w=.42, seco=True); self.f(P, cores[i], .0074 + .0004 * i, .0015, .1, w=.27, seco=True); n = int(18 - i * 2.4)
            for k in range(n): t = a[0] + (a[-1] - a[0]) * (k + .5) / n; self.l([(.08 + math.cos(t) * (r - .14) * w, 16.35 + math.sin(t) * (r - .14) * .86), (.08 + math.cos(t) * (r + .14) * w, 16.35 + math.sin(t) * (r + .14) * .86)], .05, .0009, OCRE, .9)
    def rosto(self):
        """The head in profile: brow, nose, lips, chin; the long painted eye, the ear."""
        f = self.f; f(np.concatenate([curva([(-.62, 15.9), (-.60, 16.8), (-1.15, 17.7), (-1.1, 18.7), (-.1, 19.3), (.85, 18.9), (1.12, 18.25)], 8), curva([(1.12, 18.25), (1.10, 17.98), (1.04, 17.84)], 5), curva([(1.04, 17.84), (1.24, 17.58), (1.44, 17.36), (1.38, 17.24), (1.16, 17.22)], 6), curva([(1.16, 17.22), (1.30, 17.12), (1.30, 17.03), (1.17, 16.98)], 5), curva([(1.17, 16.98), (1.27, 16.93), (1.26, 16.83), (1.10, 16.76)], 5), curva([(1.10, 16.76), (1.18, 16.60), (1.06, 16.44), (.72, 16.40), (.66, 16.2), (.78, 15.8)], 6)]), self.pele, .0085, .006, .55)
        c = [(.30, 17.66), (.52, 17.84), (.78, 17.82), (.96, 17.68), (.70, 17.56), (.48, 17.55)]; f(np.array(curva(c, 6, True)), GESSO, .0150, .0008, .08); f(skia.Path().addCircle(.68, 17.69, .125), PRETO, .0155, .0005, .05); self.l(curva([(-.28, 17.62), (.28, 17.65), (.52, 17.86), (.80, 17.84), (.99, 17.67)], 8), .075, .0008, PRETO, 1); self.l(curva([(.30, 17.65), (.50, 17.53), (.72, 17.54), (.97, 17.66)], 8), .055, .0006, PRETO, 1); self.l(curva([(-.20, 17.96), (.35, 18.04), (.72, 18.08), (1.02, 17.98)], 8), .10, .0006, PRETO, 1); self.l([(1.18, 16.98), (.94, 17.0)], .05, .0010, PRETO, .8); self.l(curva([(1.17, 17.32), (1.12, 17.24), (1.2, 17.22)], 4), .04, .0008)
        f(np.concatenate([curva([(-.36, 17.92), (-.55, 17.72), (-.44, 17.36), (-.26, 17.22), (-.14, 17.44), (-.10, 17.78), (-.20, 17.94)], 8)]), self.pele, .0165, .002, .12); self.l(curva([(-.24, 17.80), (-.40, 17.70), (-.32, 17.40)], 5), .05, .001)
    def peruca(self, cor=AZUL, longa=True):
        f = self.f; f(np.concatenate([curva([(1.10, 18.28), (.92, 18.95), (.1, 19.50), (-.95, 19.25), (-1.52, 18.2), (-1.62, 16.8), (-1.55, 15.0 if longa else 16.4)], 8), curva([(-.62, 14.9 if longa else 16.3), (-.55, 16.2), (-.52, 17.3), (-.30, 18.05), (.30, 18.30), (1.10, 18.28)], 8)]), cor, .0160, .004, .35)
        for k in np.linspace(0, 1, 8): self.l(curva([(1.0 - k * .55, 18.34 + k * .62), (-.35 - k * .65, 18.25 + k * .70), (-.72 - k * .72, 17.0), (-.70 - k * .80, 15.1 if longa else 16.4)], 8), .055, .0011, PRETO, .7)
        if longa: f(np.concatenate([curva([(.30, 16.45), (.35, 15.4), (.40, 14.3)], 6), curva([(1.12, 14.3), (1.05, 15.4), (.66, 16.45)], 6)]), cor, .0120, .003, .25); [self.l([(.42 + k * .17, 16.2), (.50 + k * .17, 14.35)], .05, .0010, PRETO, .7) for k in range(4)]; f([(.40, 14.48), (1.12, 14.48)], OURO if self.m else OCRE, .0128, .001, .08, w=.18)
        f([(1.10, 18.24), (.3, 18.36), (-.6, 18.30), (-1.5, 18.05)], OURO if self.m else OCRE, .0172, .001, .08, w=.24)
    def serpente(self, x=1.28, y=18.3, k=1.0): self.f(fita(np.array([x, y]) + k * curva([(-.12, -.1), (.12, .05), (.22, .35), (.10, .62), (.20, .85), (.42, .86)], 6), [.16 * k, .20 * k, .30 * k, .24 * k, .18 * k, .10 * k]), OURO if self.m else OCRE, .0190, .002, .10)
    def barba(self): self.f([(1.0, 16.46), (1.28, 16.42), (1.42, 15.35), (1.05, 15.25)], AZUL, .0100, .002, .12); [self.l([(1.0, 16.2 - i * .2), (1.36, 16.18 - i * .2)], .05, .0008, OCRE, .7) for i in range(5)]
    def cabeca(self, tipo):
        f = self.f; me = OURO if self.m else OCRE
        if tipo == 'falcao':
            self.peruca(AZUL); f(np.concatenate([curva([(-.52, 16.6), (-.62, 17.7), (-.25, 18.75), (.50, 18.98), (1.12, 18.62), (1.45, 18.18)], 8), curva([(1.45, 18.18), (1.72, 17.92), (1.74, 17.55), (1.52, 17.36)], 6), curva([(1.52, 17.36), (1.30, 17.45), (1.12, 17.38), (.95, 17.0), (1.0, 15.9)], 6), [(-.55, 15.9)]]), GESSO if not self.m else OURO, .0180, .006, .5)
            f(np.concatenate([curva([(1.12, 18.40), (1.45, 18.18), (1.72, 17.92), (1.74, 17.55), (1.52, 17.36)], 6), curva([(1.40, 17.55), (1.12, 17.75), (1.12, 18.40)], 6)]), PRETO, .0205, .003, .2); f(skia.Path().addCircle(.72, 18.12, .24), OCRE, .0232, .001, .1); f(skia.Path().addCircle(.75, 18.12, .15), PRETO, .0236, .0006, .08); self.l(curva([(.15, 18.10), (.45, 18.38), (.80, 18.40), (1.10, 18.2)], 8), .09, .0008, PRETO, 1)
            f(np.concatenate([curva([(.62, 17.92), (.70, 17.4), (.48, 16.9), (.10, 16.75)], 8), curva([(.10, 16.75), (.30, 17.2), (.42, 17.85), (.62, 17.92)], 6)]), PRETO, .0210, .001, .1); [self.l(curva([(-.45 + i * .26, 16.6), (-.38 + i * .28, 17.1)], 4), .05, .0008, AZUL, .8) for i in range(5)]
            f(skia.Path().addCircle(.05, 20.55, 1.45), me, .0060, .003, .3); f(skia.Path().addCircle(.05, 20.55, 1.24), VERM, .0065, .006, .9); self.serpente(1.05, 18.95, 1.15); return
        self.rosto()
        if tipo in ('chifres', 'plumas', 'peruca'):
            self.peruca(PRETO if tipo != 'chifres' else AZUL)
            if tipo == 'peruca': f(fita(curva([(1.0, 18.55), (1.7, 18.7), (2.2, 18.2)], 8), [.12, .12, .10]), VERDE, .0180, .001, .06); lotus(self.E, 2.15, 18.25, .95, self.a + .0185, (AZUL, GESSO, VERDE), g=-2.2); return
            f([(-.95, 19.25), (.75, 19.35), (.75, 19.85), (-.95, 19.75)], me, .0165, .002, .1); f(skia.Path().addCircle(-.10, 21.2, 1.22), VERM, .0065, .006, .8)
            for s in (-1, 1): f(fita(curva([(-.10 + s * .2, 19.85), (-.10 + s * 1.35, 20.35), (-.10 + s * 1.70, 21.5), (-.10 + s * 1.20, 22.75)], 12), [.34, .36, .28, .06]), GESSO if tipo == 'chifres' and not self.m else me, .0110, .004, .16)
            if tipo == 'plumas':
                for s in (-1, 1): f(np.concatenate([curva([(-.10, 21.6), (-.10 + s * .75, 22.4), (-.10 + s * .85, 24.2), (-.10 + s * .35, 25.2)], 8), curva([(-.10 + s * .35, 25.2), (-.10 + s * .04, 24.2), (-.10, 21.6)], 6)]), (AZUL, TURQ)[s > 0], .0062, .003, .2); [self.l([(-.10 + s * .10, 22.3 + i * .32), (-.10 + s * .72, 22.55 + i * .32)], .05, .0009, OCRE, .8) for i in range(7)]
            self.serpente(1.05, 18.35, .8); return
        self.barba()
        if tipo == 'coroa-azul':
            f([(-1.0, 17.5), (-2.4, 15.9), (-2.2, 13.9)], VERM, .0086, .001, .08, w=.30); f([(-1.0, 17.5), (-1.9, 15.6), (-1.6, 13.7)], VERM, .0088, .001, .08, w=.30)
            f(np.concatenate([curva([(1.16, 18.18), (1.42, 18.95), (1.18, 20.2), (.35, 21.15), (-.95, 21.45), (-2.05, 20.95), (-2.35, 19.85), (-1.95, 18.6), (-1.30, 17.45), (-.95, 16.95)], 8), curva([(-.62, 17.35), (-.42, 18.02), (.20, 18.16), (1.16, 18.18)], 6)]), AZUL, .0160, .007, 1.0); self.l(curva([(1.32, 18.85), (.35, 19.05), (-.85, 19.75), (-2.05, 20.85)], 8), .10, .0014, OCRE, 1)
            for i in range(6):
                for j in range(9):
                    p = np.array([-1.95 + j * .40 + .2 * (i % 2), 17.9 + i * .56]); 
                    if ((p - [-.55, 19.75]) / [1.45, 1.35] @ ((p - [-.55, 19.75]) / [1.45, 1.35])) < 1: f(skia.Path().addCircle(*map(float, p), .095), me, .0235, .001, .05)
            f([(1.14, 18.2), (.2, 18.2), (-.5, 18.0), (-1.05, 17.15)], me, .0238, .001, .08, w=.26); self.serpente(1.22, 18.3, 1.1)
        elif tipo == 'dupla':  # (the tall white one in the red one, its curl)
            self.peruca(AZUL, False); f(np.concatenate([curva([(1.02, 18.4), (1.0, 19.8), (.55, 21.3), (.30, 22.3), (-.10, 22.95), (-.55, 22.3), (-.75, 20.9), (-1.25, 19.2)], 8), [(-1.2, 18.4)]]), GESSO, .0190, .008, .9); f(np.concatenate([curva([(1.16, 18.15), (1.45, 19.65)], 4), curva([(1.45, 19.65), (.2, 19.55), (-1.05, 19.85)], 6), curva([(-1.35, 22.3), (-2.0, 22.3)], 3), curva([(-2.0, 20.0), (-1.55, 18.1)], 4)]), VERM, .0215, .005, .5); f(fita(curva([(-.6, 19.9), (.8, 20.9), (1.75, 21.7), (2.05, 21.3), (1.75, 21.1)], 10), [.12, .12, .12, .10, .06]), me, .0225, .001, .06); self.serpente(1.28, 18.3, 1.05)
    def braco(self, p, perto, mao='aberta', *resto):
        """The sleeve to the elbow, the forearm, a bracelet, the hand and what it holds."""
        o, c, q = (np.array(k, float) for k in p); w = .84 if self.mul else 1.0; a = .0125 * perto + .0012 * (1 - perto); f = self.f; d1 = (q - c) / np.linalg.norm(q - c); g = math.atan2(d1[1], d1[0]); m1 = (o + c) / 2 + (np.array([o[1] - c[1], c[0] - o[0]]) * .05)
        self.segura(q, g, mao, a - .0004, resto, True); f(fita(np.array([c - d1 * .1, c + (q - c) * .35, q]), [1.02 * w, .98 * w, .60 * w]), self.pele, a + .0012, .005, .4); f([q - d1 * .62 + [-d1[1] * .32, d1[0] * .32], q - d1 * .62 - [-d1[1] * .32, d1[0] * .32]], OURO if self.m else OCRE, a + .0072, .001, .08, w=.42, seco=True); self.l([q - d1 * .62 + [-d1[1] * .30, d1[0] * .30], q - d1 * .62 - [-d1[1] * .30, d1[0] * .30]], .13, .0006, AZUL, 1)
        cv = curva([o, m1, c], 10); 
        if self.mul: f(fita(cv, [1.15, 1.0, .95]), self.pele, a + .0020, .005, .4); f([o + (c - o) * .55 + [-.42, .1], o + (c - o) * .55 + [.42, -.1]], OURO if self.m else OCRE, a + .0078, .001, .08, w=.34, seco=True)
        else:
            f(fita(cv, [1.35, 1.35, 1.75], (1, 0)), GESSO, a + .0022, .005, .5); n = np.array([(c - o)[1], -(c - o)[0]]); n = n / np.linalg.norm(n)
            for k in np.linspace(-.8, .8, 6): self.l([o + n * k * .55, m1 + n * k * .62, c + n * k * .80], .06, .0011, OCRE, .5)
        self.segura(q, g, mao, a + .0010, resto, False)
    def segura(self, q, g, mao, a, resto, antes):
        f = self.f; me = OURO if self.m else OCRE; E = self.E; ua = lambda x, y: np.array([q[0] + x * math.cos(g) - y * math.sin(g), q[1] + x * math.sin(g) + y * math.cos(g)]); P = lambda L: np.array([ua(*k) for k in L])
        if antes:  # (what passes behind the fist)
            if mao == 'cetro': x = ua(.45, 0)[0]; y1 = resto[0] if resto else 15.5; f([(x, .3), (x, y1)], me, a, .002, .10, w=.26); papiro(E, x, y1 - .1, 1.9, self.a + a + .001, metal=self.m)
            if mao == 'laco': c = ua(.55, 0); f(skia.Path().addOval(skia.Rect.MakeLTRB(c[0] - .48, c[1] - 2.3, c[0] + .48, c[1] - .9)), AZUL, a, .002, .1, w=.26); f([(c[0], c[1] - 2.3), (c[0], c[1] - 3.6)], AZUL, a, .002, .1, w=.32)
            if mao == 'ramo': c = ua(.4, 0); [(f(curva([c + [0, -2.0 - abs(k) * .5], c, c + [k * 1.1 + .2, 2.4 - abs(k) * .5]], 8), VERDE, a + .0001 * k, .001, .08, w=.18), (lotus if k == 0 else botao)(E, c[0] + k * 1.1 + .2, c[1] + 2.3 - abs(k) * .5, 1.55 if k == 0 else 1.15, self.a + a + .0006, g=-k * .35)) for k in (-1, 1, 0)]
            return
        if mao in ('cetro', 'laco', 'ramo', 'punho'): f(curva(P([(-.12, .30), (.35, .46), (.78, .34), (.86, -.12), (.62, -.48), (.12, -.40), (-.12, -.28)]), 6, True), self.pele, a + .0046, .003, .3); [self.l(P([(.30 + i * .0, .30 - i * .21), (.84, .26 - i * .22)]), .05, .0009) for i in range(3)]
        else:
            f(np.concatenate([curva(P([(-.12, .28), (.35, .36), (.9, .30), (1.5, .36), (1.95, .50)]), 6), curva(P([(1.98, .36), (1.5, .08), (.95, -.16), (.40, -.36), (-.12, -.28)]), 6)]), self.pele, a + .0042, .003, .25); f(curva(P([(.30, .20), (.62, .52), (1.02, .62), (1.06, .50), (.72, .28)]), 5, True), self.pele, a + .0050, .002, .12); [self.l(P([(1.0, .20 - i * .10), (1.80, .42 - i * .06)]), .035, .0007) for i in range(3)]
            c = ua(1.15, .30)
            if mao == 'vaso': f(np.concatenate([curva([c + [-.10, .05], c + [-.80, .45], c + [-.70, 1.25], c + [-.28, 1.55], c + [-.42, 1.85]], 8), curva([c + [.42, 1.85], c + [.28, 1.55], c + [.70, 1.25], c + [.80, .45], c + [.10, .05]], 8)]), OURO if self.m else TURQ, a + .0056, .006, .6); self.l(curva([c + [-.68, 1.05], c + [0, .95], c + [.68, 1.05]], 5), .10, .0009, OCRE, 1)
            if mao == 'lotus': lotus(E, c[0] + .1, c[1] + .1, 1.7, self.a + a + .0056)


def mesa(E, x, y, u, alto=.0):
    """The offering stand: bread, fowl, flowers piled on it."""
    f = lambda p, c, a, d=.004, r=.3, **q: E.forma(p, c, alto + a, d, r * u, **q)
    with E.em(x, y, u):
        f(np.concatenate([curva([(-.95, 0), (-.42, 1.2), (-.30, 4.2)], 8), curva([(.30, 4.2), (.42, 1.2), (.95, 0)], 8)]), OCRE, .003, .005, .5); [E.risca([(-.5, h), (.5, h)], .10, .001, VERM) for h in (1.2, 1.5, 3.6, 3.9)]; f([(-1.6, 4.2), (1.6, 4.2), (1.35, 4.65), (-1.35, 4.65)], GESSO, .005, .002, .1)
        for i, (a, b, r_, c) in enumerate(((-.9, 5.15, .5, OCRE), (.1, 5.15, .5, VERM), (1.0, 5.1, .45, OCRE), (-.45, 5.95, .5, OCRE), (.55, 5.9, .5, OCRE))): f(skia.Path().addOval(skia.Rect.MakeLTRB(a - r_, b - r_ * .9, a + r_, b + r_ * .9)), c, .0045 + .0008 * i, .005, .35); E.risca(curva([(a - r_ * .5, b + .15), (a, b + .3), (a + r_ * .5, b + .15)], 5), .06, .0009, VERM)
        f(np.concatenate([curva([(-1.2, 6.6), (-.5, 7.2), (.5, 7.15), (1.0, 6.75), (1.5, 6.95)], 8), curva([(1.5, 6.8), (.9, 6.45), (.3, 6.3), (-.6, 6.3), (-1.2, 6.6)], 8)]), GESSO, .010, .005, .4)
    for k, d in ((-1, 1.35), (1, 1.35), (0, 1.75)): (botao if k else lotus)(E, x + k * .62 * u, y + 7.05 * u, d * u * 1.25, alto + .009 + .001 * (k == 0), g=-k * .3)
