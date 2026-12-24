# nordico_rostos: the faces of the north — `Cara`, a head carved on the oak that may be turned to either side (its features are points on a round
# head, so they foreshorten by themselves), with its beards, braids and hoods — and the four players of the Norse taverns, made with it.
#   VENV/bin/python oficina/povos/nordico_rostos.py orm gudrun ulf ragna        (→ arte/gente/nordico/; the bust inside the circle of radius .375 m at (.40, .4875))
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from nordico_moldura import *

PELE, PELE_F, PELE_V = '#e0a97e', '#eebf98', '#cf9870'
LARGURA = ((-.50, .060), (-.475, .115), (-.40, .195), (-.30, .262), (-.18, .312), (-.04, .338), (.10, .345), (.25, .325), (.38, .262), (.46, .160), (.50, .015))
FRENTE = ((-.50, .30), (-.42, .355), (-.30, .345), (-.20, .355), (-.05, .355), (.08, .350), (.22, .355), (.36, .285), (.46, .160), (.50, .02))
ATRAS = ((-.50, -.10), (-.30, .02), (-.18, .20), (.0, .36), (.20, .42), (.36, .34), (.46, .18), (.50, .02))


class Cara:
    """A head, its height 1 in its own measures (chin at −.5, crown at +.5, the eyes at v = .02), k metres tall at (x, y). giro: turned to the right
    (radians; minus, to the left); queda: looking down; largo, queixo: how broad, how strong the jaw; every feature is told as (u, v, out of the skin)."""
    def __init__(self, E, x, y, k, giro=0., queda=0., g=0., pele=PELE, largo=1., queixo=1., nariz=1., z=.012, alto=.016, sombra='#8e4a30'):
        self.E, self.L, self.k = E, E.em(x, y, k, g), k
        self.g, self.q, self.pele, self.z, self.nz, self.somb = giro, queda, pele, z, nariz, sombra
        v = np.array([a for a, _ in LARGURA])
        f = np.where(v < -.12, 1 + (queixo - 1) * np.clip((-.12 - v) / .15, 0, 1), 1.)
        self.w = lambda t: np.interp(t, v, np.array([b for _, b in LARGURA]) * largo * f)
        self.fr = lambda t: np.interp(t, *zip(*FRENTE))
        self.at = lambda t: np.interp(t, *zip(*ATRAS))
        self.alto = alto
        vs = np.linspace(-.5, .5, 41)
        a = np.linspace(0, 2 * pi, 48)
        D, E_ = [], []
        for t in vs:
            c, s = np.cos(a), np.sin(a)
            zz = np.where(s > 0, self.fr(t), self.at(t)) * np.sign(s) * np.abs(s) ** .85
            X, Y = self._gira(c * self.w(t), t, zz)
            D.append((X.max(), Y[X.argmax()]))
            E_.append((X.min(), Y[X.argmin()]))
        self.contorno = np.array(D + E_[::-1]); self.t = -.150 - .035 * (nariz - 1)

    def _gira(self, u, v, z): X = u * cos(self.g) + z * sin(self.g); Z = -u * sin(self.g) + z * cos(self.g); return X, v * cos(self.q) - Z * sin(self.q) + .0 * v
    def P(self, pts):
        """Points of the skin (u, v[, out]) → where they fall in the head's own flat measures."""
        q = np.array([(*p, 0.)[:3] for p in pts], float)
        w = np.maximum(self.w(q[:, 1]), 1e-3)
        z = self.fr(q[:, 1]) * np.maximum(1 - np.abs(q[:, 0] / w) ** 2.4, 0) ** .5 + q[:, 2]
        return np.stack(self._gira(q[:, 0], q[:, 1], z), 1)
    def vis(self, u, v): w = float(self.w(v)); a = np.arcsin(np.clip(u / w, -1, 1)); return cos(a - self.g)     # (how much a point of the skin faces us: below .15, no more)
    def c(self, pts, n=6): return mo.curva(self.P(pts), n, True)
    def a(self, pts, n=6): return mo.curva(self.P(pts), n)

    def cranio(self, orelhas=True, cor2=None, brinco=None):
        L = self.L
        if orelhas:
            for s in (-1, 1):
                if s * self.g > .35: continue                         # (the ear of the side that is turned away)
                x, y = self._gira(s * self.w(0.) * 1.02, -.02, -.06)
                L.forma(cv([(x - s * .02, y + .10), (x + s * .055, y + .12), (x + s * .085, y + .05), (x + s * .055, y - .04), (x + s * .02, y - .10),
                        (x - s * .03, y - .08)], 6), self.pele, self.z - .002, .008, .05)
                L.risco(ab([(x + s * .055, y + .085), (x + s * .055, y + .03), (x + s * .015, y - .01), (x + s * .025, y - .055)], 5), .012, self.somb, .0016, .7)
                if brinco: L.forma(bola(x + s * .02, y - .13, .028), brinco, self.z, .006, .02, metal=1, asp=.32)
        L.forma(self.contorno, self.pele, self.z, self.alto, .26); L.mancha(np.array(self.contorno), self.somb, .0)
        with L.dentro(self.contorno):                                  # (the planes: the sockets, the hollow of the cheeks, the side in shade)
            for s in (-1, 1):
                L.mancha(self.c([(s * .06, .075), (s * .16, .10), (s * .26, .06), (s * .25, -.03), (s * .14, -.05), (s * .06, -.01)]), self.somb, .55, .022)
                L.incha(self.c([(s * .05, .07), (s * .16, .09), (s * .25, .05), (s * .23, -.02), (s * .13, -.035), (s * .06, .0)]), -.0050, .020)
                L.incha(self.c([(s * .13, -.05), (s * .24, -.03), (s * .28, -.10), (s * .20, -.16), (s * .12, -.13)]), .0045, .025)
                L.mancha(self.c([(s * .13, -.07), (s * .22, -.05), (s * .25, -.11), (s * .18, -.16), (s * .12, -.13)]), '#d2694a', .32, .030)
                L.mancha(self.c([(s * .20, -.19), (s * .27, -.14), (s * .30, -.24), (s * .24, -.33), (s * .17, -.29)]), self.somb, .30, .030)
            d = -1 if self.g >= 0 else 1
            x = self.contorno[:, 0]
            b = x.min() if d < 0 else x.max()
            L.mancha([(b, -.6), (b - d * .10, -.6), (b - d * .10, .6), (b, .6)], self.somb, .34, .05)
            L.incha(self.c([(-.20, .22), (0, .27), (.20, .22), (.16, .12), (0, .11), (-.16, .12)]), .0030, .03)
        return self

    def nariz(self, comp=1., largo=1., curva_=.0, cor=None, ponta=None):
        """comp: how long; largo: its wings; curva_: a hump on its bridge."""
        n, w, L = self.nz * comp, largo, self.L
        cor = cor or self.pele
        t = -.150 - .035 * (n - 1)
        corpo = self.P([(-.030, .075, .02), (.030, .075, .02), (.040, .0, .045 + curva_), (.047 * w, -.06, .06 + curva_), (.060 * w, -.110, .07),
                (.088 * w, t + .010, .045), (.080 * w, t - .022, .040), (.035 * w, t - .034, .085), (0, t - .042, .11), (-.035 * w, t - .034, .085),
                (-.080 * w, t - .022, .040), (-.088 * w, t + .010, .045), (-.060 * w, -.110, .07), (-.047 * w, -.06, .06 + curva_), (-.040, .0, .045 + curva_)])
        bico = self.P([(0, .075, .03), (0, .0, .070 + curva_), (0, -.06, .100 + curva_), (0, t + .030, .155 * n), (0, t - .012, .160 * n), (0, t - .036, .115 * n), (.03, -.08, .05), (.02, .04, .03)])
        f = une(mo.curva(corpo, 5, True), mo.curva(bico, 5, True))
        L.forma(f, cor, self.z + self.alto * .92, .010, .060, 'suave', .50, cai=.0045)
        s = -1 if self.g >= 0 else 1
        with L.dentro(f):
            L.mancha(self.c([(s * .005, .08, .03), (s * .06, .07, 0), (s * .10, -.05, 0), (s * .12, -.19, 0), (s * .012, -.20, .10), (s * .008, -.05, .09)]), self.somb, .42, .012)
            L.mancha(self.c([(-.05, t + .03, .09), (.05, t + .03, .09), (.05, t - .04, .09), (-.05, t - .04, .09)]), ponta or '#d2694a', .38 if not ponta else .7, .018)
        for q in (-1, 1):
            L.risco(self.a([(q * .030 * w, t - .030, .10), (q * .055 * w, t - .020, .075), (q * .066 * w, t - .034, .05)], 5), .018, '#4a1c14', .0022, .85)
            L.risco(self.a([(q * .068 * w, t + .034, .045), (q * .098 * w, t + .020, .030), (q * .100 * w, t - .012, .020), (q * .084 * w, t - .030, .020)], 5), .010, self.somb, .0016, .75)
        self.t = t; return self

    def olhos(self, iris='#4a7a94', abre=1., olhar=(0., 0.), r=.052, palpebra=.35, bolsa=.0, caido=.0, larg=1., x=.150, y=.022, cilio='#2a140e', so=None, branco='#f0e6d2'):
        """abre: how open; olhar: where it looks (parts of the eye); palpebra: how much the upper lid covers of the iris; bolsa: the bags; caido: the outer corner down; so: one side winks (its opening)."""
        L = self.L
        for s in (-1, 1):
            if self.vis(s * x, y) < .18: continue
            ab_ = abre * (so[0 if s < 0 else 1] if so else 1)
            h = .046 * ab_
            W = .078 * larg
            q = lambda p: [(s * (x + a * W), y + b - (caido * a if a > 0 else 0), .005) for a, b in p]
            if bolsa:
                L.incha(self.c(q([(-.7, -.045), (.0, -.060), (.8, -.045), (.6, -.095), (.0, -.110), (-.6, -.085)])), .0026 * bolsa, .010)
                L.mancha(self.c(q([(-.8, -.035), (.0, -.050), (.9, -.030), (.7, -.095), (.0, -.110), (-.7, -.085)])), '#6d4a5a', .42 * bolsa, .014)
                L.risco(self.a(q([(-.75, -.060), (-.3, -.095), (.3, -.098), (.85, -.060)])), .009, self.somb, .0014, .7)
            olho = self.c(q([(-1.05, -.010), (-.55, h * .72), (.05, h), (.65, h * .66), (1.05, .004), (.55, -h * .62), (-.05, -h * .78), (-.62, -h * .55)]), 6)
            palp = self.c(q([(-1.22, -.008), (-.70, h * .95 + .018), (.05, h + .034), (.78, h * .9 + .022), (1.26, .004), (.70, -h * .75 - .012), (.0, -h * .90 - .020), (-.70, -h * .65 - .014)]), 6)
            L.forma(palp, mix(self.pele, self.somb, .22), self.z + self.alto * .74, .0050, .020, 'redondo', .35, cai=.003)
            L.forma(olho, branco, self.z + self.alto * .74, .0034, .050, 'redondo', 0, asp=.30, veia=.2)
            if ab_ < .25: L.risco(self.a(q([(-1.05, -.006), (-.5, -.022), (.1, -.028), (.6, -.020), (1.05, .004)])), .018, cilio, .0024, .95); continue
            cx, cy = self.P([(s * x + olhar[0] * W, y + h * (.5 - palpebra) * .55 + olhar[1] * h, .012)])[0]; e = max(.55, self.vis(s * x, y)) ** .5
            with L.dentro(olho):
                L.forma(bola(cx, cy, r * e, r), (mix(iris, '#ffffff', .30), mix(iris, '#000000', .35), (cx, cy - r * .5), r * 1.3), self.z + self.alto * .74 + .003,
                        .0022, .04, 'redondo', .25, asp=.25, veia=0, cai=.002, linha=.008)
                L.mancha(bola(cx, cy, r * .47 * e, r * .47), '#0e0806')
                L.mancha(self.c(q([(-1.1, h * .3), (0, h * .62), (1.1, h * .3), (1.1, h * 1.6), (-1.1, h * 1.6)])), '#3a1a12', .45, .008)
            L.mancha(bola(cx - r * .34, cy + r * .36, r * .20), '#fffdf4', .96); L.mancha(bola(cx + r * .34, cy - r * .36, r * .11), '#fff6e0', .55)
            L.risco(self.a(q([(-1.10, -.012), (-.58, h * .74), (.05, h * 1.02), (.66, h * .68), (1.16, -.002)])), [.008, .017, .020, .018, .006], cilio, .0022, .95)
            L.risco(self.a(q([(-.80, -h * .45), (-.05, -h * .80), (.60, -h * .62), (1.02, .0)])), .0075, mix(self.somb, '#1a0a06', .4), .0012, .8)
            L.risco(self.a(q([(-.95, h * .75 + .022), (0, h + .042), (.85, h * .75 + .026)])), .008, self.somb, .0014, .7)
        return self

    def sobrancelhas(self, cor, larg=.034, ergue=0., franze=0., alto=.105, x=(.045, .16, .275), tufos=9, arco=.022, lados=(0., 0.)):
        """ergue: raised; franze: drawn together and down in the middle; lados: each side raised by itself."""
        L = self.L
        for i, s in enumerate((-1, 1)):
            if self.vis(s * x[1], .1) < .15: continue
            y = alto + ergue + lados[i]
            P = self.a([(s * (x[0] - franze * .2), y - franze, .03), (s * x[1], y + arco - franze * .2, .03), (s * x[2], y - .018, .012)], 8)
            L.incha(mo.fita(P, larg * 1.8), .0030, .012)
            L.forma(mo.fita(P, [larg * .8, larg * 1.1, larg * .9, larg * .25]), cor, self.z + self.alto * .95, .0050, larg * .5, 'quilha', .4, cai=.003)
            T = np.gradient(P, axis=0)
            a = np.arctan2(T[:, 1], T[:, 0])
            L.risco([np.stack([P[j] + larg * .42 * np.array([cos(a[j] - s * 1.0), sin(a[j] - s * 1.0)]) * (1 if s > 0 else 1),
                    P[j] - larg * .42 * np.array([cos(a[j] - s * 1.0), sin(a[j] - s * 1.0)])]) for j in np.linspace(1, len(P) - 3, tufos).astype(int)], larg * .13, mix(cor, '#000000', .55), .0010, .6)
        return self

    def boca(self, riso=.02, larg=.105, labio='#b5563f', grosso=1., y=None, aberta=0., torta=0., dentes=True):
        """riso: the corners up; torta: one corner higher (+ the right); aberta: how open."""
        L = self.L
        y = self.t - .100 if y is None else y
        c = lambda u: riso * (abs(u) ** 1.6) + torta * u
        q = lambda p: [(u * larg, y + b + c(u), .02 - .02 * abs(u)) for u, b in p]
        h = .026 * grosso
        if aberta:
            L.forma(self.c(q([(-1, .004), (-.5, .012), (0, .008), (.5, .012), (1, .004), (.6, -aberta * .7), (0, -aberta), (-.6, -aberta * .7)])), '#3a0f0c',
                    self.z + self.alto * .8, .0005, .02, 'reto', 0)
        if aberta and dentes:
            L.forma(self.c(q([(-.78, .006), (0, .008), (.78, .006), (.60, -aberta * .34), (0, -aberta * .42), (-.60, -aberta * .34)])), '#efe4c8', self.z + self.alto * .82, .002, .012, sombra=0)
            L.risco([self.a(q([(u, .008), (u * .95, -aberta * .40)])) for u in (-.45, -.18, .10, .38)], .006, '#6d4a34', .001, .7)
        b0 = -aberta
        L.forma(self.c(q([(-1.0, .002), (-.45, h * .75), (-.12, h * 1.05), (0, h * .75), (.12, h * 1.05), (.45, h * .75), (1.0, .002), (.5, -.004), (0, -.006),
                (-.5, -.004)])), labio, self.z + self.alto * .92, .0045, .018, sombra=.2, cai=.003)
        L.forma(self.c(q([(-.86, b0 * .5 - .004), (0, b0 - .006), (.86, b0 * .5 - .004), (.45, b0 - h * 1.15), (0, b0 - h * 1.45), (-.45, b0 - h * 1.15)])),
                mix(labio, '#ffffff', .10), self.z + self.alto * .92, .0052, .020, sombra=.3, cai=.003)
        if not aberta: L.risco(self.a(q([(-1.08, .006), (-.5, -.002), (0, .000), (.5, -.002), (1.08, .006)])), [.006, .012, .012, .012, .006], '#4a150e', .0022, .95)
        for s in (-1, 1): L.risco(self.a(q([(s * 1.02, .012), (s * 1.16, .0), (s * 1.14, -.018)])), .009, self.somb, .0014, .7)
        L.mancha(self.c(q([(-.5, b0 - h * 1.7), (.5, b0 - h * 1.7), (.35, b0 - h * 2.7), (-.35, b0 - h * 2.7)])), self.somb, .35, .012); return self

    def rugas(self, testa=0, canto=0, face=0, seca=0., cor=None):
        """testa: how many furrows; canto: crow's feet; face: the fold from nose to mouth (its depth); seca: hollow cheeks."""
        L = self.L; cor = cor or self.somb
        for i in range(testa):
            L.risco(self.a([(-.17 + i * .012, .185 + i * .045), (-.06, .200 + i * .045), (.05, .190 + i * .045), (.17 - i * .012, .200 + i * .045)]), [.003, .010, .008, .010, .003], cor, .0018, .65)
        for s in (-1, 1):
            if self.vis(s * .22, 0) < .2: continue
            for j in range(canto): L.risco(self.a([(s * .245, .018 - j * .018, .0), (s * .285, .030 - j * .032, .0), (s * .315, .035 - j * .045, .0)]), [.008, .007, .002], cor, .0015, .6)
            if face:
                L.risco(self.a([(s * .092, self.t + .030, .02), (s * .135, self.t - .03, .01), (s * .155, self.t - .10, .01), (s * .140, self.t - .16, .01)]),
                        [.004, .013 * face, .012 * face, .003], cor, .0022, .75)
                L.incha(self.c([(s * .12, self.t + .05), (s * .20, self.t + .02), (s * .20, self.t - .06), (s * .16, self.t - .06)]), .0028 * face, .016)
            if seca:
                L.mancha(self.c([(s * .17, -.16), (s * .25, -.13), (s * .25, -.26), (s * .19, -.31)]), cor, .5 * seca, .022)
                L.incha(self.c([(s * .17, -.16), (s * .25, -.13), (s * .25, -.26), (s * .19, -.31)]), -.0040 * seca, .020)
        return self

    # -- the hair of the face
    def bigode(self, cor, comp=1., cai_=.10, larg=.060, enrola=0., escuro=None, fios=3, z=.0):
        """A moustache of two great locks from under the nose: comp: how long; cai_: how it hangs; enrola: its ends curl up."""
        t = self.t - .045
        for s in (-1, 1):
            p = [(s * .010, t, .06), (s * .075, t - .006, .055), (s * .165 * (.6 + .4 * comp), t - .055 - cai_ * .4, .035)]
            Q = list(self.P(p))
            d = Q[-1]
            f = .55 + .45 * max(0., self.vis(s * .16, -.2))
            Q += [d + np.array([s * .055 * f, -.055 - cai_ * .7]) * comp, d + np.array([s * (.075 + enrola * .06) * f, -.10 - cai_ * 1.4 + enrola * .10]) * comp]
            if enrola: Q += [d + np.array([s * (.09 + enrola * .10) * f, -.075 - cai_ * 1.2 + enrola * .16]) * comp]
            mecha(self.L, Q, [larg * .55, larg, larg * 1.05, larg * .8, larg * .45, larg * .08], cor, self.z + self.alto + .006 + z, .009, fios, escuro or mix(cor, '#000000', .6), 8)
        return self

    def barba(self, cor, comp=.35, filas=4, n=13, larg=.052, escuro=None, abre=.5, seed=3, sobe=0., cor2=None, de=.30, y0=None, onda=.02):
        """A beard: rows of locks from the jaw, the lowest first; comp: how long below the chin."""
        r = np.random.default_rng(seed); escuro = escuro or mix(cor, '#000000', .6); y0 = self.t - .085 if y0 is None else y0
        for f in range(filas):
            q = f / max(filas - 1, 1); m = n - f
            for i in list(range(0, m, 2)) + list(range(1, m, 2)):
                a = (i + .5) / m * 2 - 1
                a += r.normal(0, .02)
                u = a * (de - .05 * q)
                v = -.44 + (abs(a) ** 2.2) * (.40 + sobe) + q * (y0 + .44) * (1 - abs(a) ** 2 * .75) - .02
                if self.vis(u, max(v, -.45)) < .05: continue
                A = self.P([(np.clip(u, -self.w(v) * .99, self.w(v) * .99), v, .01)])[0]
                L_ = comp * (1 - .42 * q) * (1 - .45 * abs(a) ** 1.5) * r.uniform(.88, 1.10) + .06
                d = np.array([a * abre * .55, -1.])
                d /= np.hypot(*d)
                w = np.array([-d[1], d[0]]) * onda * r.choice((-1, 1))
                c_ = cor if r.random() < .6 else (cor2 or mix(cor, '#ffffff', .14))
                mecha(self.L, [A + [0, .02], A + d * L_ * .35 + w, A + d * L_ * .70 - w * .6, A + d * L_ + w * .8], larg * (1.1 - .15 * q) * r.uniform(.85, 1.15),
                        c_, self.z + self.alto * .35 + f * .0032 + (.001 if i % 2 else 0), .007, 2, escuro, 7)
        return self

    def cabelo(self, cor, risca_=0., n=9, larg=.075, comp=.30, escuro=None, seed=5, volume=.06, tras=False, cor2=None, onda=.015, testa=.36, desce=.0):
        """Hair combed down from a parting at u = risca_; comp: how far below the temple; tras: only what hangs behind the head (draw it before the skull)."""
        r = np.random.default_rng(seed)
        escuro = escuro or mix(cor, '#000000', .6)
        L = self.L
        x0, x1 = self.contorno[:, 0].min(), self.contorno[:, 0].max()
        if tras:
            for s in (-1, 1):
                for i in range(n):
                    b = x0 if s < 0 else x1
                    q = i / n
                    X = b * (1 - q * .7) + s * volume * (1 - q)
                    mecha(L, [(X * .80, .30 - q * .05), (X + s * .02, .08), (X + s * (.03 + r.normal(0, onda)), -.20),
                            (X + s * (.02 + r.normal(0, onda)), -.20 - comp * r.uniform(.8, 1.1))], larg * 1.15,
                            cor if r.random() < .6 else (cor2 or mix(cor, '#000000', .22)), .006 + (n - i) * .0006, .007, 2, escuro)
            return self
        topo = self.P([(risca_, .47, .03)])[0] + [0, .02]; P0 = self.P([(risca_, testa, .02)])[0]
        for s in (-1, 1):
            b = x0 if s < 0 else x1
            for i in range(n):
                q = i / (n - 1)
                A = topo + (P0 - topo) * q
                X = b + s * volume * (1 - q * .7) - s * .10 * q
                f = max(.35, .5 + .5 * np.sign(s) * np.sin(self.g) * -1 + .3)
                Y = .16 - q * .10 - desce
                mecha(L, [A + [s * .012, 0], A * .45 + np.array([X, Y + .22]) * .55 + [0, .10 * (1 - q)], (X, Y + .02),
                        (X + s * (.012 + r.normal(0, onda)), Y - comp * r.uniform(.85, 1.1))], [larg * .45, larg, larg * 1.05, larg * .75, larg * .12],
                        cor if r.random() < .6 else (cor2 or mix(cor, '#ffffff', .12)), self.z + self.alto * .55 + (1 - q) * .004 + i * .0008, .008, 2, escuro)
        return self


# ------------------------------ what they wear ------------------------------
def pelo_(L, pts, larg, comp, cor, cor2=None, z=.014, n=26, filas=3, seed=7, lado=1, dobra=.35, gordo=.30):
    """A collar of fur along a line: rows of pointed tufts lying over one another, outward (lado)."""
    r = np.random.default_rng(seed)
    P = liso(pts, .004)
    T = np.gradient(P, axis=0)
    T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9)
    N = np.stack([-T[:, 1], T[:, 0]], 1) * lado
    L.forma(mo.fita(P, larg * 1.5), mix(cor, '#000000', .35), z - .004, .006, larg * .6)
    for f in range(filas):
        for i in range(n):
            j = int((i + .5 * (f % 2) + r.uniform(-.2, .2)) / n * (len(P) - 1))
            j = min(max(j, 0), len(P) - 1)
            A = P[j] + N[j] * larg * (.55 - f * .48)
            d = N[j] + T[j] * (dobra + r.normal(0, .18))
            d /= np.hypot(*d)
            c = comp * r.uniform(.8, 1.2)
            w = T[j] * c * .10
            mecha(L, [A - N[j] * comp * .2, A + d * c * .45 + w, A + d * c * .8 + w * .6, A + d * c * 1.08], [comp * gordo * .30, comp * gordo * 1.1, comp * gordo * .66, comp * .012],
                    cor if r.random() < .6 else (cor2 or mix(cor, '#ffffff', .2)), z + f * .003, .006, 1, mix(cor, '#000000', .65), 5, sombra=.35)


def ombros(L, y=.0, larg=.62, cor=VERM_, pesc=.16, alto=.60, z=.004, gola=None, cai=.12, alt=.020):
    """Shoulders and chest of a tunic, a bust: y the pit of the neck, larg half its width."""
    p = np.vstack([ab([(-larg, y - alto), (-larg * .98, y - cai * 1.6), (-larg * .72, y - cai * .55), (-pesc * 1.2, y + .02), (0, y - .03), (pesc * 1.2, y + .02),
            (larg * .72, y - cai * .55), (larg * .98, y - cai * 1.6), (larg, y - alto)], 10)])
    L.forma(p, cor, z, alt, .20)
    return p


def pesco(C_, larg=.40, cor=None):
    """The neck under a head, with its two cords."""
    x = float((C_.contorno[:, 0].min() + C_.contorno[:, 0].max()) / 2) * .6
    L = C_.L
    P = [(-.50, -.18), (-.46, -.45), (-.48, -.58), (-.30, -.70)]; L.forma([(x + a * larg, y) for a, y in P] + [(x - a * larg, y) for a, y in P[::-1]], cor or mix(C_.pele, C_.somb, .30), C_.z - .006, .010, .14)
    L.mancha([(x - larg / 2, -.30), (x + larg / 2, -.30), (x + larg / 2, -.58), (x - larg / 2, -.58)], '#4a2014', .45, .05)
    for s in (-1, 1): L.risco(ab([(x + s * larg * .34, -.48), (x + s * larg * .20, -.64), (x + s * .04, -.78)]), .012, C_.somb, .0016, .55)


def gola(c, cor, larg=.13, w=.25, desce=.20, y=-.56):
    """The neck of the garment: a band that comes from behind the neck on both sides (its ends go up under the jaw), hanging in front; a zigzag sewn on it, a hem."""
    x = float((c.contorno[:, 0].min() + c.contorno[:, 0].max()) / 2) * .6; a = np.linspace(pi * 1.02, pi * 1.98, 60); P = np.stack([x + w * np.cos(a), y + .02 + desce * np.sin(a)], 1)
    c.L.forma(mo.fita(P + [0, .004], [larg * .5, larg * .95, larg * 1.12, larg * 1.18, larg * 1.12, larg * .95, larg * .5]), mix(cor, '#000000', .45), c.z + .002, .006, larg * .3)
    f = mo.fita(P, [larg * .38, larg * .74, larg * .92, larg, larg * .92, larg * .74, larg * .38]); c.L.forma(f, cor, c.z + .006, .012, larg * .5, linha=larg * .08); T = np.linspace(5, 54, 21).astype(int)
    N = lambda i: np.array([np.cos(a[i]), np.sin(a[i])]) * larg * .24 * np.sin(a[i] - pi)
    c.L.risco([np.stack([P[i] + N(i) * (-1) ** q, P[k] - N(k) * (-1) ** q]) for q, (i, k) in enumerate(zip(T[:-1], T[1:]))], larg * .10, '#f0d9a0', .0016, .85)


def fundo_(cor, seed, luz=None, lx=.40, ly=.55, r=.36, tabuas=(.135, .29, .455, .61, .72), escuro=.55):
    E = Entalhe(cor, seed, tabuas=tabuas)
    E.luz(lx, ly, r, luz or mix(cor, '#ffffff', .35), .55, 'cobre')
    F = E.F
    X = (np.arange(F.nx) + .5) / F.px - .4
    Y = ((F.ny - np.arange(F.ny) - .5) / F.py - .4875)[:, None]
    F.c *= (1 - escuro * np.clip((np.hypot(X, Y) - .24) / .30, 0, 1))[..., None].astype(np.float32)
    return E


# ------------------------------ her tales: small figures, lighter than their board ------------------------------
CONTO = '#d2693a'


def _fig(L, *Ps, cor=CONTO):
    for P in Ps: L.forma(P, cor, .003, .005, .25, sombra=.6, linha=.06)


def _navio(L):
    _fig(L, mo.fita([(0, 0), (0, .95)], .10), cv([(-.55, .30), (-.50, .85), (.50, .85), (.58, .30), (0, .42)], 5),
        cv([(-1.05, .55), (-.85, -.10), (-.4, -.42), (.4, -.42), (.85, -.10), (1.05, .55), (.60, .02), (0, -.10), (-.60, .02)], 6))
    L.risco([[(x, .36), (x, .84)] for x in (-.25, .02, .28)], .06)


def _lobo(L):
    _fig(L, cv([(-.95, -.55), (-.75, .15), (-.45, .50), (-.38, .95), (-.12, .58), (.20, .50), (.55, .28), (1.0, .15), (.98, -.05), (.55, -.08), (.85, -.40), (.45, -.42), (.05, -.30), (-.20, -.70)], 5))
    L.risco(bola(.12, .26, .06), .08)


def _sol(L):
    _fig(L, *[mo.poe([(.50, -.13), (.98, 0), (.50, .13)], 0, 0, g) for g in np.arange(8) * pi / 4], bola(0, 0, .44, n=30)); L.risco(mo.espiral(0, 0, .30, .04, 0, 1.6), .07)


def _arvore(L):
    _fig(L, mo.fita(ab([(0, -.95), (.02, -.2), (0, .5)]), [.26, .15, .10]), *[mo.fita(ab([(0, y), (s * .35, y + .10), (s * l, y + .42)]), [.13, .10, .04]) for y, l in ((-.10, .85), (.25, .62)) for s in (-1, 1)],
         *[bola(x, y, .15, n=16) for x, y in ((-.85, .40), (.85, .40), (-.60, .74), (.60, .74), (0, .72))])


def _corvo(L):
    _fig(L, cv([(-1.0, -.60), (-.45, -.30), (.10, -.42), (.50, -.12), (.62, .22), (1.02, .20), (.66, .48), (.38, .56), (.10, .20), (-.30, .10)], 6), cv([(.15, .10), (-.25, .85), (-.70, .95), (-.62, .45), (-.45, -.02)], 5))
    L.risco(bola(.47, .36, .05), .07)


def _serpe(L):
    _fig(L, mo.fita(ab([(-1.0, -.45), (-.62, .15), (-.25, -.38), (.12, .18), (.45, -.25), (.62, .25), (.92, .38)], 9), [.05, .16, .20, .22, .22, .22, .26, .10])); L.risco(bola(.74, .33, .045), .06)


def _veado(L):
    _fig(L, *[mo.fita([(x, -.05), (x + d, -.85)], [.17, .09]) for x, d in ((-.55, -.08), (-.38, .10), (.22, -.06), (.38, .14))], cv([(-.72, .18), (-.30, .26), (.20, .20), (.42, .70), (.80, .62), (.62, .30), (.50, -.10), (0, -.16), (-.62, -.12)], 6),
         *[mo.fita(ab(P), [.09, .07, .03]) for P in ([(.44, .66), (.30, .95), (.02, 1.08)], [(.52, .68), (.62, 1.0), (.88, 1.10)])])


# ------------------------------ the four of the taverns ------------------------------
def orm():
    """The boatman: sixty winters of wind, broad, a cap of blue wool, two braids in a beard gone from red to ash, one eye half shut against the spray."""
    E = fundo_('#2f5d6e', 11, '#7fb0b4'); LN = '#e9efe6'
    for i in range(5): y = .16 + i * .165; E.risco([ab([(x0 + j * .055, y + .022 * sin((x0 + j * .055) * 24 + i * 2)) for j in range(16)], 5) for x0 in (-.02,)], .0045, '#1c3a48', .002, .6)
    T = E.em(.40, .49, 1.)                                              # (the oar over his shoulder)
    T.forma(mo.fita([(.235, -.44), (.300, .16)], .040), '#a8743f', .006, .012, .018)
    T.forma(cv([(.268, .15), (.250, .24), (.262, .40), (.330, .42), (.352, .26), (.330, .15)], 8), '#b9824a', .008, .008, .03, linha=.006)
    T.risco(ab([(.300, .16), (.308, .38)]), .005)
    L = E.em(.395, .30, .56)
    ombros(L, .02, .60, '#7d5a34', .20)
    L.risco([ab([(x, -.42), (x * .86, -.24), (x * .60, -.10)]) for x in (-.50, -.40, -.30, .36, .45, .54)], [.004, .018, .004], '#3a2410', .0040, .75)
    [L.incha(mo.fita(ab([(x, -.42), (x * .86, -.24), (x * .60, -.10)]), .05), .0055, .016) for x in (-.45, -.35, .405, .495)]
    L.forma(mo.fita(ab([(-.40, -.02), (-.10, -.29), (.28, -.62)], 6), .085), '#5a2f1c', .020, .008, .02, linha=.006)              # (the strap, its stitches, the brooch)
    L.risco([ab([(-.40 + a, -.02 + b), (-.10 + a, -.29 + b), (.28 + a, -.62 + b)], 6) for a, b in ((.022, .024), (-.022, -.024))], .006, '#d8b070', .0010, .8)
    pelo_(L, [(-.52, -.16), (-.34, -.07), (-.18, -.03), (.0, -.10), (.18, -.03), (.34, -.07), (.52, -.16)], .09, .105, '#9c8a70', '#d2c3a4', .012, 40, 3, 5, -1, gordo=.26)
    u = L.em(-.215, -.205, .068)
    u.forma(bola(0, 0, 1.), '#2a1a12', .030, .003, .2)
    u.ouro(mo.fita(bola(0, 0, .82, n=40), .26), .032, .006, .1, cor=PRATA)
    u.ouro(mo.fita([(-1.15, -.62), (1.15, .62)], [.16, .10]), .038, .004, .06, cor=PRATA)
    u.forma(bola(0, 0, .30), '#b03524', .034, .006, .2, asp=.25)
    c = Cara(E, .385, .545, .395, .30, .02, -.03, '#d38f64', 1.10, 1.06, 1.15)
    c.cabelo('#b98a63', tras=True, comp=.16, n=4, cor2='#e0d4bc')
    pesco(c, .48)
    gola(c, '#8f3324', .13, .29, .20, -.54)
    c.cranio(brinco='#c9ced0')
    c.rugas(3, 3, 1.1, .5)
    c.nariz(1.05, 1.25, .02, ponta='#c0472f').olhos('#5f97a8', .95, (.10, .02), palpebra=.42, bolsa=.8, caido=.012, so=(1, .52))
    c.boca(.030, .10, torta=.012)
    c.barba('#b0623a', .40, 4, 12, .066, cor2='#e6dac2', abre=.55, sobe=-.16); c.sobrancelhas('#e6dac2', .050, .0, .006, arco=.030, lados=(.018, -.016)); c.bigode('#bd6f42', 1.15, .10, .078, .35)
    for s in (-1, 1): a = c.P([(s * .10, -.42, .05)])[0]; tranca_(c.L, [a, a + [s * .045, -.16], a + [s * .035, -.32], a + [s * .06, -.45]], .115, '#b86a3e', c.z + .026, .009, ponta='#c9ced0')
    G = c.L
    g0, g1 = c.contorno[:, 0].min(), c.contorno[:, 0].max()
    G.forma(cv([(g0 - .04, .22), (g0 - .02, .42), (g0 + .16, .60), (.06, .68), (g1 - .10, .60), (g1 + .03, .42), (g1 + .03, .22), (.05, .27)], 10), '#2d4a68', c.z + .010, .016, .16)
    with G.dentro(cv([(g0 - .04, .22), (g0 - .02, .42), (g0 + .16, .60), (.06, .68), (g1 - .10, .60), (g1 + .03, .42), (g1 + .03, .22), (.05, .27)], 10)):
        G.risco([ab([(g0 + .02 + i * .10, .26), (g0 + .05 + i * .092, .46), (g0 + .12 + i * .075, .70)]) for i in range(8)], .012, '#152636', .0024, .7)
    aba = [(g0 - .055, .20), (g0 + .12, .245), (.06, .262), (g1 - .10, .245), (g1 + .045, .20), (g1 + .045, .31), (g1 - .10, .355), (.06, .372), (g0 + .12, .355), (g0 - .055, .31)]
    G.forma(cv(aba, 6), '#8f3324', c.z + .020, .010, .05)
    G.risco([ab([(g0 - .02 + i * .064, .225 + .035 * sin(pi * i / 12)), (g0 + .005 + i * .064, .345 + .012 * sin(pi * i / 12))]) for i in range(13)], .012, '#3a120c', .002, .6)
    G.forma(bola(.07, .70, .070), '#c9b08e', c.z + .012, .014, .06)
    G.risco([[(.07, .70), (.07 + .062 * cos(a), .70 + .062 * sin(a))] for a in np.arange(9) * .7], .010, '#6d5434', .0016, .7)
    return E.fim(.35)


def gudrun():
    """The smith: forty, broad jaw, arms of a rower; the red braid wound round her head, soot on her cheek, the hammer on her shoulder, the forge behind."""
    E = fundo_('#7d3a1c', 21, '#e9953f', .40, .40, .34, escuro=.62); FOGO = ('#f2b14a', '#d9622b', '#a8321f')
    for i, (x, h, w) in enumerate(((.10, .34, .10), (.19, .50, .11), (.68, .44, .12), (.60, .60, .10), (.74, .30, .09), (.03, .24, .09))):
        P = ab([(x, .02), (x + .03, h * .35), (x - .03, h * .7), (x + .02, h)], 8)
        E.forma(mo.fita(P, [w, w * .95, w * .55, .004]), FOGO[1 + i % 2], .002, .006, .03)
        E.forma(mo.fita(P[:-6] - [0, .02], [w * .5, w * .45, w * .2, .003]), FOGO[0], .006, .005, .02, sombra=.2)
    r = np.random.default_rng(4)                                          # (the sparks fly up from the forge: short strokes, white at the head)
    for _ in range(34):
        x, y = r.uniform(.52, .79), r.uniform(.36, .88)
        g = 1.57 + (x - .62) * -1.6 + r.normal(0, .30)
        l = r.uniform(.012, .034)
        u = np.array([cos(g), sin(g)]) * l
        E.forma(mo.fita([(x, y), (x + u[0], y + u[1])], [.0012, .0052]), '#f28a2a', .004, .002, .003, sombra=.1)
        E.forma(mo.fita([(x + u[0] * .5, y + u[1] * .5), (x + u[0], y + u[1])], [.0008, .0030]), '#fff0b8', .006, .001, .002, sombra=0)
    T = E.em(.40, .49, 1.)
    T.forma(mo.fita([(-.29, -.34), (-.225, .17)], .042), '#a8743f', .010, .012, .02)
    T.risco([ab([(-.285 + i * .012, -.30), (-.222 + i * .010, .10)]) for i in (0, 1)], .003)
    m = T.em(-.222, .215, 1, -.12)
    m.forma([(-.135, -.055), (-.135, .045), (-.115, .058), (.070, .058), (.150, .030), (.150, -.012), (.070, -.055)], '#7d8084', .016, .014, .018, 'chanfro', .7, asp=.36, veia=0)
    m.risco([[(-.105, -.054), (-.105, .056)], [(.062, -.054), (.062, .056)]], .005, '#2a2a2c', .002)
    m.fio([(-.095, .0), (.052, .0)], .006)
    L = E.em(.41, .30, .56)
    ombros(L, .0, .64, '#3f5a48', .20, cai=.10)
    L.risco([ab([(s * .54, -.42), (s * .50, -.22), (s * .40, -.09)]) for s in (-1, 1)], .012)
    tz = [ab([(.315, -.42), (.295, -.24), (.330, -.10), (.300, .02), (.325, .10)], 8), ab([(.355, -.42), (.370, -.24), (.325, -.10), (.385, .0), (.395, .09)], 8)]     # (the tongs in the apron's side)
    [L.forma(mo.fita(P, [.030, .034, .040, .032, .026]), '#8b8e93', .018 + .004 * i, .009, .012, asp=.36, veia=0) for i, P in enumerate(tz)]; L.forma(bola(.327, -.10, .026), '#c9ced0', .030, .005, .02, metal=1, asp=.34)
    L.forma(cv([(-.31, -.46), (-.29, -.20), (-.20, -.115), (0, -.165), (.20, -.115), (.29, -.20), (.31, -.46)], 8), '#8a5228', .022, .012, .05, linha=.012)
    L.risco(ab([(-.265, -.44), (-.250, -.215), (-.18, -.155), (0, -.205), (.18, -.155), (.250, -.215), (.265, -.44)], 6), .010, '#e0b070', .0014, .8)
    L.risco([ab([(-.10, -.42), (-.085, -.33), (-.12, -.27)]), ab([(.12, -.43), (.10, -.35), (.13, -.29)])], [.003, .012, .003], '#3a2110', .0026, .65)
    for s in (-1, 1):
        L.forma(mo.fita(ab([(s * .205, -.150), (s * .250, -.02), (s * .20, .09)]), .066), '#6d4222', .026, .008, .03, linha=.008)
        L.ouro(mo.fita(cv([(s * .222 - .050, -.155), (s * .222 + .050, -.155), (s * .222 + .050, -.075), (s * .222 - .050, -.075), (s * .222 - .050, -.155)], 3), .020), .036, .006, .014, cor=PRATA)
        L.ouro(mo.fita([(s * .222 - .004, -.150), (s * .222 + .006, -.082)], .012), .042, .004, .010, cor=PRATA)
    c = Cara(E, .425, .555, .385, -.24, .01, .03, '#dc9c70', 1.03, 1.12, .98)
    CR = '#b04a24'
    c.cabelo(CR, tras=True, comp=.04, n=3, volume=.02)
    pesco(c, .44)
    c.cranio(brinco='#e0b45e')
    c.rugas(1, 2, .55)
    c.nariz(.95, 1.10).olhos('#5d8a5a', 1.02, (-.02, .0), palpebra=.40, larg=1.02)
    c.boca(.034, .108, '#b34a38', 1.15, torta=-.016)
    with c.L.dentro(c.contorno):
        for d, k in ((0, .78), (-.062, .62)):                               # (two fingers of soot drawn over the cheekbone to the nose)
            P = c.a([(.31, -.02 + d, .0), (.23, -.055 + d, .0), (.13, -.085 + d, .01), (.055, -.080 + d, .06)], 8); c.L.mancha(mo.fita(P, [.030, .044, .040, .012]), '#241612', k, .006)
        c.L.luz(.36, -.02, .22, '#ff9a3c', .34, 'soma', 0, .55)             # (the forge on this side of her face)
    gola(c, '#c98a3e', .12, .265, .19, -.54)
    c.cabelo(CR, .05, 8, .085, .02, seed=9, volume=.03, testa=.33, cor2='#c9622f', desce=-.02)
    c.sobrancelhas('#8f3a1c', .040, .0, .010, lados=(.022, .0))
    G = c.L
    g0, g1 = c.contorno[:, 0].min(), c.contorno[:, 0].max()
    arco = [(g0 - .02, .15), (g0 + .01, .33), (g0 + .16, .47), (-.04, .52), (g1 - .16, .47), (g1 - .01, .33), (g1 + .02, .15)]
    tranca_(G, arco, .15, '#bd5228', c.z + .024, .010, .50, fim=False); E.luz(.745, .30, .20, '#ff8a2c', .22, 'soma', 0, .34)
    return E.fim(.35)


def ulf():
    """Sleepless Ulf: thin as an oar, black hair on end, eyes too wide with a week of nights under them, a long moustache, a wolf's pelt on his shoulders, the moon."""
    E = fundo_('#233f3c', 31, '#4f8078', .52, .60, .30, escuro=.6)
    E.forma(bola(.625, .685, .110, n=50), '#dcdcc4', .003, .006, .08, sombra=.0)
    [E.mancha(bola(.625 + a, .685 + b, r_), '#a9ab96', .5, .006) for a, b, r_ in ((-.03, .03, .022), (.035, -.02, .030), (.02, .055, .012))]
    E.luz(.625, .685, .20, '#c9d6b8', .16)
    for x, h, w in ((.05, .62, .09), (.15, .46, .08), (.74, .50, .09), (.66, .36, .07)):
        for i in range(6):
            y = h * (1 - i / 7.)
            E.forma(cv([(x, y + .05), (x + w * (.35 + i * .13), y - .055), (x, y - .035), (x - w * (.35 + i * .13), y - .055)], 5),
                    '#1a2e2a' if i % 2 else '#213a34', .002 + (6 - i) * .0006, .004, .02, cai=.004)
    L = E.em(.40, .29, .56); ombros(L, .0, .58, '#4d4152', .18, cai=.13); L.risco([ab([(x, -.44), (x * .85, -.20), (x * .6, -.06)]) for x in (-.40, -.2, .2, .40)], .010)
    pelo_(L, [(-.60, -.28), (-.42, -.09), (-.22, .03), (.0, -.10), (.22, .03), (.42, -.09), (.60, -.28)], .125, .125, '#73766f', '#b9b9ac', .012, 34, 4, 8, -1, gordo=.27); PR = '#26222a'
    c = Cara(E, .395, .560, .395, .10, -.03, -.05, '#cfa386', .90, .84, 1.12)
    G = c.L
    r = np.random.default_rng(12)
    escuro = '#0c0a0e'
    for i in range(17):
        a = pi * (1.18 - 1.36 * i / 16)
        q = np.array([cos(a) * .30, .10 + sin(a) * .36])
        d = np.array([cos(a + r.normal(0, .18)), sin(a + r.normal(0, .18)) * 1.05])
        l = r.uniform(.17, .32)
        # (the moon rims it on her side)
        mecha(G, [q * .8, q + d * l * .4, q + d * l * .8 + [d[1] * .03, -d[0] * .03], q + d * l * 1.05 + [d[1] * .08, -d[0] * .06]], .085,
                (PR if i % 3 else '#3a3540') if i < 9 else mix(PR, '#c9d6c0', (.12, .42, .30)[i % 3]), .008 + (i % 2) * .002, .008, 2, escuro)
    for s in (-1, 1): [mecha(G, [(s * .27, .20), (s * (.36 + j * .03), .0), (s * (.34 + j * .035), -.22), (s * (.40 + j * .03), -.42 + j * .05)], .075, PR, .008, .007, 2, escuro) for j in (1, 0)]
    pesco(c, .36)
    gola(c, '#8a3a34', .13, .225, .18, -.56)
    c.cranio()
    c.rugas(2, 0, 1.2, 1.3)
    c.nariz(1.25, .85, .015).olhos('#b98a2e', 1.42, (.0, .06), r=.047, palpebra=.10, bolsa=1.7, larg=1.05, y=.018)
    c.L.mancha(c.c([(-.10, -.02), (-.24, .0), (-.24, -.10), (-.12, -.11)]), '#5d3f5a', .30, .02)
    c.L.mancha(c.c([(.10, -.02), (.24, .0), (.24, -.10), (.12, -.11)]), '#5d3f5a', .30, .02)
    c.boca(-.004, .085, '#a35a48', .8, torta=.008, y=c.t - .115)
    for i in range(9):
        u = -.24 + i * .06
        A = c.P([(u, .37 - abs(u) * .20, .02)])[0]
        mecha(G, [A + [0, .11], A + [.03 * (-1) ** i, .02], A + [.045 * (-1) ** i + u * .15, -.09 - .05 * ((i * 7) % 3)]], .080, PR if i % 2 else '#3a3540', c.z + .017, .007, 2, escuro)
    c.sobrancelhas('#1f1b22', .036, .040, -.030, arco=.030, lados=(.012, .0)); c.bigode('#2f2b36', 1.0, .13, .064, .75, fios=2, escuro=escuro)
    c.barba('#2f2b36', .10, 2, 6, .060, de=.12, abre=.3, escuro=escuro, y0=-.40, onda=.008); E.luz(.555, .62, .055, '#dfe8cf', .16, 'soma', 0, .11); return E.fim(.14)


def ragna():
    """The teller of tales, the champion: eighty, every line of her face a story; white braids, a blue hood edged with fur, one brow up, the smile of who has heard this one before."""
    E = fundo_('#8a2c22', 41, '#d8703c', .33, .52, .32, escuro=.60)
    a = np.linspace(-.35, pi + .35, 90); E.risco([np.stack([.40 + R * np.cos(a), .50 + R * np.sin(a)], 1) for R in (.292, .372)], .0045, '#4a120d', .002, .75)
    for i, f in enumerate((_navio, _lobo, _sol, _arvore, _corvo, _serpe, _veado)):                    # (her tales go round her, small)
        t = pi * 1.04 - i * pi * 1.08 / 6; f(E.em(.40 + .332 * cos(t), .50 + .332 * sin(t), .036, (t - pi / 2) * .55))
    AZ = '#b07a2c'
    L = E.em(.40, .275, .56)
    ombros(L, .02, .62, AZ, .24, cai=.10)
    L.risco([ab([(x, -.46), (x * .82, -.20), (x * .50, -.02)]) for x in (-.50, -.37, -.25, .25, .37, .50)], .011, '#4a2c0c')
    c = Cara(E, .400, .515, .375, -.16, .06, .05, '#dba888', .97, .92, 1.10, sombra='#96513a'); G = c.L; g0, g1 = c.contorno[:, 0].min(), c.contorno[:, 0].max()
    cap = cv([(g0 - .22, -.62), (g0 - .21, -.20), (g0 - .17, .20), (g0 + .02, .56), (-.02, .74), (g1 - .02, .56), (g1 + .17, .20), (g1 + .21, -.20), (g1 + .22, -.62), (.0, -.80)], 10)
    G.forma(cap, AZ, .006, .018, .16, linha=.012)
    G.risco([ab([(s * (.46 + j * .06), -.55), (s * (.45 + j * .055), -.10), (s * (.36 + j * .05), .30), (s * (.12 + j * .04), .60)]) for s in (-1, 1) for j in range(2)], .012, '#4a2c0c', .0022, .6)
    G.forma(cv([(g0 - .06, -.60), (g0 - .055, .10), (g0 + .08, .42), (-.02, .56), (g1 - .08, .42), (g1 + .055, .10), (g1 + .06, -.60), (0, -.66)], 8), '#160f14', .010, .002, .05, sombra=0)
    pesco(c, .36)
    gola(c, '#7a2a30', .13, .225, .18, -.56)
    c.cranio(orelhas=False)
    c.rugas(4, 4, 1.35, 1.0)
    G.risco([c.a([(s * (.10 + j * .035), -.235 - j * .03, .01), (s * (.13 + j * .035), -.30, .01), (s * (.12 + j * .035), -.36, .01)]) for s in (-1,
            1) for j in range(2)], [.003, .008, .003], '#96513a', .0014, .55)
    G.risco([c.a([(u, c.fr(0) * 0 - .295, .03), (u * 1.06, -.325, .03)]) for u in (-.05, -.018, .018, .05)], .006, '#96513a', .0012, .5)
    c.nariz(1.25, .98, .028, ponta='#c25a40').olhos('#3f86b0', .88, (-.10, .0), palpebra=.40, bolsa=1.1, caido=.016, so=(1.10, .86)); c.boca(.050, .100, '#a8503f', .72, torta=-.014, y=c.t - .105)
    c.cabelo('#e4dfd0', .0, 7, .080, .02, seed=3, volume=-.01, testa=.31, escuro='#8d8676', cor2='#cfc9b8', desce=-.04)
    c.sobrancelhas('#e8e3d5', .042, .004, .0, arco=.030, lados=(.038, -.006), tufos=11)
    for s in (-1, 1):
        x = (g0 if s < 0 else g1)
        tranca_(G, [(x + s * .005, .12), (x + s * .045, -.14), (x + s * .010, -.40), (x - s * .02, -.70), (x - s * .01, -.98)], .125, '#e4dfd0', c.z + .014, .010, ponta='#c9983f', escuro='#7d7666')
    pelo_(G, [(g0 - .06, -.62), (g0 - .085, -.15), (g0 - .05, .20), (g0 + .08, .47), (-.02, .60), (g1 - .08, .47), (g1 + .05, .20), (g1 + .085, -.15),
            (g1 + .06, -.62)], .070, .085, '#cfc4ae', '#f0e8d6', .018, 52, 4, 9, 1, .7, .56)
    L.ouro(bola(.0, -.20, .070), .024, .008, .05, linha=.0)
    L.forma(bola(.0, -.20, .034), '#a5281f', .034, .008, .03, asp=.2, veia=0)
    L.risco(mo.espiral(0, -.20, .058, .040, 0, 1.), .006, '#5a3a12', .001, .7)
    return E.fim(.35)


FAZ = dict(orm=orm, gudrun=gudrun, ulf=ulf, ragna=ragna)
if __name__ == '__main__':
    import carta
    carta.grava.__defaults__ = (84, 74)                                 # (small on the page: the relief of the grain need not weigh so much)
    banca('nordico', FAZ, onde='gente')
