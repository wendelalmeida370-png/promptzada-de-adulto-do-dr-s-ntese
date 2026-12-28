# classico_moldura: the inlayer's bench of the First Cities (shell, lapis, carnelian, gold in bitumen: Embutido), and with it the three
# things every tablet of this people wears: the frame (clay, cone mosaic, gold rosettes), the back (a clay tablet), the medallion of the force.
#   bash …/tab/py.sh oficina/povos/classico_moldura.py moldura verso medalha
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
from classico_comum import acalma

CONCHA, CONCHA2, NACAR, LAPIS, LAPIS2, CORNAL, CORNAL2 = '#efe2c6', '#d9c39a', '#e6dcd2', '#23418a', '#152a5e', '#b23a1e', '#7c2214'
BETUME, BARRO, BARRO2, FAIANCA, TURQUESA, MALAQ = '#17120f', '#bd9257', '#94693a', '#3d8fa8', '#4fb0ae', '#3f7a58'
FIO = '#2a1c13'                                                      # (the bitumen rubbed into an engraved line)
MATS = ('', 'concha', 'lapis', 'pedra', 'ouro', 'barro', 'tecido', 'bronze')


# ------------------------------ the inlayer's bench ------------------------------
class Embutido(Tela):
    """A Tela whose shapes are pieces set in bitumen: each has a substance (its bands, clouds, flecks), its own small tilt, a dark seam round it.
    `peca` sets one; `incha` swells or hollows what is already there (a cheek, a fold, a muscle), softly; `sombra` breathes a colour on it."""
    def __init__(self, fundo=BETUME, seed=1, w=LARG, h=ALTO, W=PX, H=PY, ss=2, asp=.62):
        super().__init__(w, h, W, H, fundo, ss, False, False, seed, asp); self.mat, self.cx, self.cy, self.tx, self.ty, self.ang = [0], [0.], [0.], [0.], [0.], [0.]; self.inchos, self.chao, self.calma = [], [], (.60, .50)

    def forma(self, a, cor, z=0., red=.0022, omb=.014, asp=None, metal=0, linha=None, cava=.6, tom=None, mat='', tomba=0., ang=None):
        p = super().forma(a, cor, z, red, omb, asp, metal, linha, cava, tom); b = p.getBounds(); r = self.rng
        self.mat.append(MATS.index(mat)); self.cx.append(b.centerX()); self.cy.append(b.centerY()); self.tx.append(r.normal(0, tomba)); self.ty.append(r.normal(0, tomba))
        self.ang.append(r.uniform(0, pi) if ang is None else ang); return p

    def peca(self, a, cor=CONCHA, z=.004, mat='concha', fio=.0042, tomba=.035, red=.0030, omb=.012, **k):
        """One piece of the inlay with its seam."""
        if mat == 'ouro': k.setdefault('metal', 1); k.setdefault('asp', OURO_ASP); cor = cor if cor not in (CONCHA, None) else FOLHA_OURO
        return self.forma(a, cor, z, red, omb, linha=(fio, BETUME) if fio else None, cava=1., mat=mat, tomba=tomba, **k)

    def incha(self, a, h, r, k=1.):
        """Swells (h > 0) or hollows (h < 0) what is there now by h metres, its edge soft over r metres; what is laid over it later is not touched."""
        self.inchos.append((self._p(a), h, r, len(self.niv)))

    def sombra(self, a, cor, alfa=.4, r=.02):
        q = self._tinta(cor); q.setAlphaf(float(alfa)); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r)); self._d(0, self._p(a), q)

    def em(self, x, y, k=1., g=0., vira=False): return Canto(self, x, y, k, g, vira)

    def folha(self, **k):
        k.setdefault('corte', .0022); F = super().folha(**k); n = len(self.niv) - 1; ids = F.ids; s = F.seed; px = F.px
        g = lambda v: np.array(v, np.float32)[ids]; Y, X = np.mgrid[0:F.ny, 0:F.nx].astype(np.float32); X /= px; Y = (F.ny - Y) / F.py
        for path, h, r, ate in self.inchos: self._sopra(F, ids, path, h, r, ate)
        F.z += (X - g(self.cx)) * g(self.tx) + (Y - g(self.cy)) * g(self.ty)
        M = np.array(self.mat, np.int8)[ids]; R = lambda passo, d, oit=4: up2(F, ruido(F.H, F.W, passo * F.W / F.w, s + d, oit, False, False))
        sorte = np.random.default_rng(s + 5).random(len(self.niv)).astype(np.float32)[ids]; pig = F.m < .5
        a = g(self.ang); nuv = R(.09, 201); fin = R(.010, 202, 3)
        # shell and mother-of-pearl: the bands of its growth, a breath of rose and of green where it turns
        m = (M == 1) & pig; fase = (X * np.cos(a) + Y * np.sin(a)) * 330 + nuv * 7 + sorte * 40; f2 = fase * .29 + nuv * 3
        F.c *= np.where(m[..., None], 1 + (np.sin(fase) * .030 + np.sin(fase * 2.7) * .014 + fin * .05)[..., None] + np.stack([np.sin(f2) * .045, np.sin(f2 + 2.2) * .030, np.sin(f2 + 4.0) * .070],
                -1), 1)
        F.z += np.where(m, np.sin(fase) * .00006, 0)
        # lapis: clouds of paler blue, white threads, flecks of gold
        m = (M == 2) & pig; w = 1 + nuv * .42 + (sorte - .5) * .55 + fin * .22; F.c *= np.where(m, np.clip(w, .45, 1.9), 1)[..., None]
        v = np.clip(1 - np.abs(R(.05, 203)) / .05, 0, 1) * np.clip(nuv * 1.4, 0, 1); F.c += np.where(m, v * .10, 0)[..., None] * np.array([.8, .9, 1.])
        o = m & (R(.0045, 204, 2) > 1.18 - .30 * np.clip(nuv, -1, 1)); F.c = np.where(o[..., None], lin(hexa('#e8bd62')), F.c); F.m = np.where(o, 1., F.m); F.r = np.where(o, .35, F.r)
        # the other stones: dark at the rim, light in the middle, in slow bands
        m = (M == 3) & pig; F.c *= np.where(m, 1 + np.sin(fase * .35) * .13 + nuv * .26 + (sorte - .5) * .28, 1)[..., None]
        # leaf over a core: the burnisher's small dents, a warm and a pale leaf
        m = (M == 4); F.z += np.where(m, R(.022, 205, 2) * .00022 + fin * .00006, 0)
        F.c = np.where((m & (F.m > .5))[..., None], F.c * (1 + (sorte - .5) * .12 + nuv * .06)[..., None] * np.array([1.06, .92, .66]), F.c)
        # clay and cloth
        m = (M == 5); F.c *= np.where(m, 1 + nuv * .14 + R(.004, 206, 2) * .06, 1)[..., None]; F.z += np.where(m, R(.004, 206, 2) * .00016 + R(.03, 207) * .0004, 0)
        # bronze: metal wherever it is not a dark line, with a little green in its hollows
        m = (M == 7); F.c = np.where(m[..., None], F.c * (1 + (sorte - .5) * .16 + nuv * .10)[..., None], F.c); v = np.clip(nuv * 1.5 - .35, 0, 1) * np.clip(.6 + fin, 0, 1) * m * .30
        F.c += (lin(hexa('#5f7f5a')) - F.c) * v[..., None]
        k = m & (F.c.max(-1) > .10); F.m = np.where(k, 1., F.m); F.r = np.where(k, .36, F.r); F.z += np.where(m, R(.030, 208, 2) * .0003, 0)
        F.c = np.clip(F.c, 0, .86); return acalma(F, self.chao, *self.calma)

    def _sopra(self, F, ids, path, h, r, ate):
        b = path.getBounds(); f = r * 2.4; x0, x1 = max(0, int((b.left() - f) * F.px)), min(F.nx, int((b.right() + f) * F.px) + 1)
        y0, y1 = max(0, int(F.ny - (b.bottom() + f) * F.py)), min(F.ny, int(F.ny - (b.top() - f) * F.py) + 1)
        if x1 - x0 < 2 or y1 - y0 < 2: return
        p = 2; w, a = (x1 - x0) // p + 1, (y1 - y0) // p + 1; s = skia.Surface(w, a); c = s.getCanvas(); c.clear(skia.ColorBLACK); c.scale(1 / p, 1 / p); c.translate(-x0, F.ny - y0)
        c.scale(F.px, -F.py); c.drawPath(path, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
        q = nd.gaussian_filter(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255, r * F.px / p * .8); q = nd.zoom(q, p, order=1)[:y1 - y0, :x1 - x0]
        t = ids[y0:y1, x0:x1]; F.z[y0:y1, x0:x1][:q.shape[0], :q.shape[1]] += q * h * (t[:q.shape[0], :q.shape[1]] < ate)


class Canto(Lugar):
    """A figure's place on an Embutido, with its doors: every measure in the figure's own units — the heights and the seams (fio) in metres;
    f: how much thinner this figure's seams and lines are."""
    f = 1.
    def forma(self, a, cor, z=.004, red=.0022, omb=.014, linha=None, **q): return self.T.forma(self.p(a), self._cor(cor), z + self.z0, red, omb, linha=linha and (linha[0] * self.k, linha[1]), **q)
    def peca(self, a, cor=CONCHA, z=.004, mat='concha', fio=.0042, **q): return self.T.peca(self.p(a), self._cor(cor), z + self.z0, mat, min(fio, .0048) * self.f, **q)
    def ouro(self, a, z=.004, fio=.0036, **q): return self.T.peca(self.p(a), FOLHA_OURO, z + self.z0, 'ouro', min(fio, .0048) * self.f, **q)
    def incha(self, a, h, r): self.T.incha(self.p(a), h, r * self.k)
    def sombra(self, a, cor, alfa=.4, r=.02): self.T.sombra(self.p(a), self._cor(cor), alfa, r * self.k)
    def risca(self, pts, w=.004, cor=FIO, cava=.8): self.T.linha(self.p(pts), np.asarray(w) * self.k if np.ndim(w) else w * self.k, cor, cava)
    def em(self, x, y, k=1., g=0., vira=False):
        q = self.p([(x, y)])[0]; L = Canto(self.T, q[0], q[1], self.k * k, self.g + (-g if self.v else g), self.v ^ vira); L.z0, L.f = self.z0, self.f; return L


def pronta(T, sujo=.30, forca=1., raios=(.003, .008, .022, .05), **k):
    """acaba, for the inlay: the stones have their own hand; only a little dust in the seams, the edges rubbed clean, no paint to chip."""
    for n, v in dict(vario=.035, grao=.012, corte=.0022, mao=.0004).items(): k.setdefault(n, v)
    F = T.folha(**k); F.gasta('#6d5a40', sujo, .12); F.c = np.clip(F.c, 0, .84); a, n, o = F.assa(forca=forca, raios=raios); return [a, n, o, F.z.reshape(F.H, F.ss, F.W, F.ss).mean((1, 3))]


def losangos(T, pts, passo, larg, cores=(CONCHA, CORNAL), z=.003, ouro=None):
    """A border of small lozenges along a line."""
    P = np.asarray(pts, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(1, int(round(s[-1] / passo))); e = s[-1] / n
    at = lambda u: np.array([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])])
    for i in range(n):
        c = at((i + .5) * e); d = at((i + .75) * e) - at((i + .25) * e); a = atan2(d[1], d[0]); q = mo.poe([(-e * .5, 0), (0, larg / 2), (e * .5, 0), (0, -larg / 2)], c[0], c[1], a)
        cr = cores[i % len(cores)]
        T.peca(q, cr, z, 'ouro' if cr == ouro else 'lapis' if cr in (LAPIS, LAPIS2) else 'concha' if cr in (CONCHA, NACAR, CONCHA2) else 'pedra', .0022, .05, .0018, .005)


def tesselas(T, x0, y0, x1, y1, passo=.020, cor=LAPIS, z=.0, centro=None, vario=.0, troca=None, folga=.90, mat='lapis', red=.0016, pula=None):
    """A ground of small stones: level courses, or rings round a centre. troca(x, y) → another colour (and its substance) for a stone, or None."""
    r = T.rng
    def poe_(x, y, w, h, a):
        if pula and pula(x, y): return
        c, m = cor, mat; t = troca(x, y) if troca else None
        if t: c, m = t if isinstance(t, tuple) else (t, 'concha' if t in (CONCHA, NACAR, CONCHA2) else 'pedra')
        q = np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]) * folga + r.normal(0, passo * .035, (4, 2))
        T.forma(mo.poe(q, x, y, a + r.normal(0, .02)), mix(c, '#000000', max(0, r.normal(0, .08) + vario)) if m != 'ouro' else FOLHA_OURO, z, red, passo * .28, mat=m, tomba=.07,
                metal=int(m == 'ouro'), asp=OURO_ASP if m == 'ouro' else None); T.chao.append(len(T.niv) - 1)
    if centro is None:
        ny = int(np.ceil((y1 - y0) / passo))
        for j in range(ny):
            x = x0 - r.uniform(0, passo)
            while x < x1 + passo: w = passo * r.uniform(.85, 1.35); poe_(x + w / 2, y0 + (j + .5) * passo, w, passo, 0); x += w
    else:
        cx, cy = centro; R = max(hypot(x - cx, y - cy) for x in (x0, x1) for y in (y0, y1)); j = 0
        while j * passo < R:
            ra = (j + .5) * passo; m = max(5, int(2 * pi * ra / (passo * 1.1)))
            for i in range(m):
                a = 2 * pi * (i + .5 * (j % 2)) / m; x, y = cx + cos(a) * ra, cy + sin(a) * ra
                if x0 - passo < x < x1 + passo and y0 - passo < y < y1 + passo: poe_(x, y, 2 * pi * ra / m, passo, a + pi / 2)
            j += 1


def roseta_(T, x, y, R, n=8, cor=None, z=.004, miolo=CORNAL, g=0., mat='ouro', fio=.0022):
    """A rosette of n petals round its jewel."""
    for i in range(n):
        a = g + 2 * pi * i / n; w = R * sin(pi / n) * .95
        T.peca(mo.poe(cv([(R * .20, 0), (R * .62, w * .86), (R * .92, w * .52), (R, 0), (R * .92, -w * .52), (R * .62, -w * .86)], 5), x, y, a), cor or CONCHA, z, mat, fio, .05, R * .07, R * .20)
    T.peca(bola(x, y, R * .27), miolo, z + R * .05, 'pedra', fio, 0, R * .10, R * .24)


# ------------------------------ the frame ------------------------------
def moldura():
    T = Embutido(BARRO, 7, 1.0, 1.4, 800, 1120); arde = []; VER, PRE, CRE = '#a8321d', '#221c18', '#eddcb8'
    T.forma(caixa(-.1, -.1, 1.1, 1.5), BARRO, 0, .006, .012, mat='barro'); X0, X1, Y0, Y1 = .064, .936, .380, 1.338
    # the opening: its lower corners rise in the steps of a ziggurat, the upper ones are cut
    q = [(.026, 0), (.026, .013), (.013, .013), (.013, .026), (0, .026)]
    J = [(X0 + a, Y0 + b) for a, b in q[::-1]] + [(X1 - a, Y0 + b) for a, b in q] + [(X1 - a, Y1 - b) for a, b in q[::-1]] + [(X0 + a, Y1 - b) for a, b in q]
    J = [(X0, Y0 + .026)] + [(X0 + a, Y0 + b) for a, b in q[::-1][1:]] + [(X1 - a, Y0 + b) for a, b in q] + [(X1 - a, Y1 - b) for a, b in q[::-1]] + [(X0 + a, Y1 - b) for a, b in q]
    # the bed of the cones, dark, and the cones: teeth of red from the outer side, of cream from the inner, a black zigzag between them
    p = .0094; r = p * .50; W = 5
    def cones(comeca, vai, lado, n, per=12):
        """n rows of cones from `comeca` along `vai`, W of them across toward `lado`."""
        o, d, e = (np.array(v, float) for v in (comeca, vai, lado))
        for j in range(n):
            t = abs((j % per) / per * 2 - 1) * (W + .4) - .7
            for i in range(W):
                k = i + .5 * (j % 2) * .0; c = VER if k < t - .75 else PRE if k < t + 1.05 else CRE
                P = o + d * (j * p * .955) + e * ((k + .5 + (.5 if j % 2 else 0) - .25) * p) + T.rng.normal(0, .0003, 2)
                T.forma(bola(P[0], P[1], r * T.rng.uniform(.93, 1.02), n=14), mix(c, '#5a3a20', abs(T.rng.normal(0, .10))), .0015, .0034, r, mat='pedra', tomba=.05)
                if c == VER: arde.append(bola(P[0], P[1], r * .8, n=10))
    for a in (caixa(.0085, .060, .0570, 1.392), caixa(.943, .060, .9915, 1.392), caixa(.0085, 1.3445, .9915, 1.392)): T.forma(a, '#3a2415', -.003, .0, .004)
    n = int((1.340 - .070) / (p * .955)); cones((.0100, .070), (0, 1), (1, 0), n); cones((.9900, .070), (0, 1), (-1, 0), n); m = int(.872 / (p * .955)); cones((.0655, 1.3905), (1, 0), (0, -1), m)
    # the lapis band of the gold rosettes, over the name
    T.forma(caixa(X0, .3385, X1, Y0 + .001), LAPIS2, .001, .001, .004, mat='lapis')
    ys = .3600; n = 21; e = (X1 - X0) / n
    for i in range(n):
        x = X0 + (i + .5) * e; roseta_(T, x, ys, .0168, 8, z=.003, miolo=CORNAL)
        if i: T.peca(bola(x - e / 2, ys, .0034, n=12), CORNAL, .003, 'pedra', .0018, 0, .003, .003); arde.append(bola(x - e / 2, ys, .0040, n=12))
        arde.append(bola(x, ys, .0045, n=12))
    # the two plates: the name on shell, the power on lapis; nothing on them
    T.peca(_canto(.0660, .2290, .9340, .3330, .012), '#ead9b4', .004, 'barro', .005, 0, .003, .010); T.peca(_canto(.0660, .0700, .9340, .2110, .012), '#142c70', .004, 'barro', .005, 0, .003, .010)
    for j in range(4):                                                 # (the waves of the lower sea, so low in the lapis that only a tilt finds them)
        x = np.linspace(.080, .920, 90); q = np.stack([x, .098 + .029 * j + .0045 * np.sin(x * 58 + j * 1.6)], 1); T.incha(mo.fita(q, .0085, (0, 0)), .0016, .004)
    # the fillets of metal: round the window, round the plates
    def aro(P, w, z, cor=None):
        q = mo.traca(skia.Paint(), w, 0, 1); f = skia.Path(); q.setStyle(skia.Paint.kStroke_Style); q.getFillPath(mo.via(P, True), f); T.peca(f, FOLHA_OURO, z, 'ouro', .0022, 0, .0034, .0034, tom=0)
    aro(J, .0180, .006); aro(_canto(.0690, .2320, .9310, .3300, .010), .0050, .006); aro(_canto(.0690, .0730, .9310, .2080, .010), .0050, .006)
    arde.append(_anel(J, .0036, .0088)); [arde.append(_anel(_canto(a, b, c, d, .012), .0026, 0)) for a, b, c, d in ((.0640, .2268, .9360, .3352), (.0640, .0680, .9360, .2130))]
    # the four corners, a rosette on lapis; the foot: clay, impressed; the setting of the gem
    for x, y in ((.0335, .0335), (.9665, .0335), (.9665, 1.3665), (.0335, 1.3665)):
        T.peca(bola(x, y, .0290, n=40), LAPIS, .002, 'lapis', .003, 0, .002, .006); roseta_(T, x, y, .0265, 8, z=.005, miolo=CORNAL); arde.append(bola(x, y, .0066, n=16))
    for s in (-1, 1):
        for i in range(13): x = .5 + s * (.056 + i * .0305); cunha(T, x, .0330, .021, -pi / 2 if i % 3 else (0 if s > 0 else pi)); i % 3 == 0 and cunha(T, x, .0225, .013, 0 if s > 0 else pi)
    T.peca(bola(.5, .032, .0315, n=48), FOLHA_OURO, .005, 'ouro', .0026, 0, .004, .006); T.forma(bola(.5, .032, .0235, n=40), '#1a120c', -.002, -.002, .012)
    arde.append(_anel(bola(.5, .032, .0228, n=40), .003, 0))
    # the outer edge falls away
    T.incha(_anel(caixa(0, 0, 1, 1.4), .010, 0), -.006, .006)
    q = pronta(T); print(grava_moldura(q, 'classico', J, arde)); m = q[2][..., 2]; J_ = _masc_(J); print('metal na moldura: %.3f' % ((m * (1 - J_)).sum() / (1 - J_).sum()))


def _masc_(J):
    s = skia.Surface(800, 1120); c = s.getCanvas(); c.clear(skia.ColorBLACK); c.translate(0, 1120); c.scale(800, -800); c.drawPath(mo.via(J, True), skia.Paint(Color=skia.ColorWHITE))
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0] / 255.


def _canto(x0, y0, x1, y1, r):
    """A plate whose corners are scooped, as an ingot's or a tablet's."""
    q = []
    for cx, cy, a in ((x0, y0, pi / 2), (x1, y0, pi), (x1, y1, 3 * pi / 2), (x0, y1, 2 * pi)): t = np.linspace(a, a - pi / 2, 6); q += [(cx + cos(u) * r, cy + sin(u) * r) for u in t]
    return q


def _anel(P, w, fora=0.):
    """The outline of a line of width w along a closed figure (fora: swollen outward by so much)."""
    path = P if isinstance(P, skia.Path) else mo.via(P, True)
    if fora:
        q = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=2 * fora, StrokeJoin=skia.Paint.kMiter_Join); f = skia.Path(); q.getFillPath(path, f)
        path = skia.Op(path, f, skia.PathOp.kUnion_PathOp)
    q = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeJoin=skia.Paint.kMiter_Join); f = skia.Path(); q.getFillPath(path, f); return f


def cunha(T, x, y, c, g=0., fundo=.0030):
    """One invented wedge pressed into clay: its head broad and deep, its tail thin."""
    P = [(0, -c * .30), (c * .16, 0), (0, c * .30), (c * .30, c * .055), (c, .0), (c * .30, -c * .055)]
    P = [(-c * .06, -c * .30), (-c * .06, c * .30), (c * .26, c * .07), (c, 0), (c * .26, -c * .07)]
    p = mo.poe(P, x, y, g); T.mancha(p, '#4a2a12', .55); T.incha(p, -fundo, c * .045); T.incha(mo.poe([(0, -c * .22), (0, c * .22), (c * .20, 0)], x, y, g), -fundo * .7, c * .05)


# ------------------------------ the back ------------------------------
def verso():
    T = Embutido(BARRO, 11, 1.0, 1.4, 800, 1120); r = T.rng; T.forma(caixa(-.1, -.1, 1.1, 1.5), BARRO, 0, 0, .012, mat='barro'); cx, cy, R = .5, .7, .300
    # the pillow of the clay, a thumb's marks
    T.incha(cv([(.05, .06), (.5, .035), (.95, .06), (.965, .7), (.95, 1.34), (.5, 1.365), (.05, 1.34), (.035, .7)], 10), .010, .022)
    # a seal was rolled over it, band after band, before the clay dried: beasts, stars, a boat, no word at all
    from classico_c import _deuses
    class Selo:                                                       # (what the drawings of the gods cut in gold, here is only raised in the clay)
        def __init__(K, x, y, k):
            def v(a):
                if not isinstance(a, skia.Path): return mo.via([(x + p[0] * k, y + p[1] * k) for p in a], True)
                q = skia.Path(); m = skia.Matrix(); m.setScale(k, k); m.postTranslate(x, y); a.transform(m, q); return q
            K.v, K.k, K.o = v, k, (x, y)
        def ouro(K, a, *_, **o): q = K.v(a); T.mancha(_anel(q, .0050), '#6a3c1a', .55); T.incha(q, .0050, .0045)
        def linha(K, a, *_, **o): T.mancha(mo.fita([(x_ * K.k + K.o[0], y_ * K.k + K.o[1]) for x_, y_ in a], .0024), '#6a3c1a', .6)
        def peca(K, a, *_, **o): K.ouro(a)
    N_ = {f.__name__: f for f in _deuses()}; R = .330; faixa = (('touro', 'estrela_'), ('aguia', 'grao'), ('leao', 'lua'), ('serpente', 'sol'))
    for j in range(9):
        y = .700 + (j - 4) * .1390; par = faixa[j % 4]
        for i in range(8):
            x = .5 + (i - 3.5) * .1075
            if hypot(x - cx, y - cy) > R + .088: N_[par[(i + j) % 2]](Selo(x, y, .043 if par[(i + j) % 2] not in ('estrela_', 'lua', 'sol', 'grao') else .034))
    for j in range(10): y = .700 + (j - 4.5) * .1390; T.linha([(.075, y), (.925, y)], .0034, '#5a3416', .8); T.incha(mo.fita([(.075, y), (.925, y)], .010), .0022, .003)
    # the border of cones, as on the walls of the first temples
    p = .0125
    def cones(o, d, e, n):
        for j in range(n):
            for i in range(3):
                P = np.array(o, float) + np.array(d) * (j + .5) * p + np.array(e) * (i + .5) * p; t = abs((j % 8) / 4 - 1) * 3 - .5
                T.forma(bola(P[0], P[1], p * .47, n=14), '#a8321d' if i < t - .5 else '#221c18' if i < t + .6 else '#eddcb8', .004, .0040, p * .45, mat='pedra', tomba=.05)
    for a in (caixa(.020, .020, .0575, 1.380), caixa(.9425, .020, .980, 1.380), caixa(.020, .020, .980, .0575), caixa(.020, 1.3425, .980, 1.380)): T.forma(a, '#3a2415', -.002, 0, .004)
    cones((.020, .0575), (0, 1), (1, 0), 102); cones((.980, .0575), (0, 1), (-1, 0), 102); cones((.0575, .020), (1, 0), (0, 1), 71); cones((.0575, 1.380), (1, 0), (0, -1), 71)
    for x in (.0388, .9612):
        for y in (.0388, 1.3612): T.peca(bola(x, y, .0188, n=30), FOLHA_OURO, .004, 'ouro', .003, 0, .005, .008); T.peca(bola(x, y, .0075, n=20), CORNAL, .009, 'pedra', .002, 0, .003, .004)
    # round the roundel: a rope of clay, a ring of cones, gold beads; within, the lapis and the star of eight points
    T.peca(bola(cx, cy, R + .034, n=96), '#3a2415', .002, '', .004, 0, .004, .010)
    for k, (ra, cor) in enumerate(((R + .0240, '#a8321d'), (R + .0135, '#eddcb8'))):
        n = int(2 * pi * ra / .0108)
        [T.forma(bola(cx + cos(a) * ra, cy + sin(a) * ra, .0050, n=14), cor if (i // 6) % 2 == 0 else '#221c18' if k else '#eddcb8', .005, .0036, .005, mat='pedra', tomba=.05) for i,
                a in enumerate(np.arange(n) * 2 * pi / n)]
    T.peca(bola(cx, cy, R + .006, n=96), FOLHA_OURO, .007, 'ouro', .003, 0, .003, .006); T.forma(bola(cx, cy, R - .006, n=96), BETUME, .003, 0, .004)
    sem = lambda x, y: hypot(x - cx, y - cy) > R - .016
    tesselas(T, cx - R, cy - R, cx + R, cy + R, .0195, LAPIS, .003, (cx, cy), pula=sem, troca=lambda x, y: (LAPIS2, 'lapis') if hypot(x - cx, y - cy) > R - .05 else None)
    n = 48; [T.peca(bola(cx + cos(a) * (R - .012), cy + sin(a) * (R - .012), .0068, n=16), FOLHA_OURO, .006, 'ouro', .002, 0, .005, .0068) for a in np.arange(n) * 2 * pi / n]
    for i in range(8):  # (the rays between the points: three waves of light)
        a = pi / 8 + i * pi / 4
        for s in (-1, 0, 1):
            L = np.linspace(.105, .222, 14); q = np.stack([L, s * (.004 + L * .105) + np.sin((L - .105) * 105) * .0052], 1)
            T.peca(mo.fita(mo.poe(q, cx, cy, a), [.011, .0105, .008]), CORNAL if s else CONCHA, .007, 'pedra' if s else 'concha', .0026, .02, .002, .005)
    for i in range(8):
        a = i * pi / 4; Rp = R - .036
        for s in (1, -1):
            q = [(.050, 0), (.108, s * .0405), (Rp, 0)]; T.peca(mo.poe(q, cx, cy, a), FOLHA_OURO, .013, 'ouro', .003, 0, .004, .020, tom=.02 * s)
            T.incha(mo.poe([(.05, 0), (.10, s * .028), (Rp - .02, 0)], cx, cy, a), .003, .010)
    T.peca(bola(cx, cy, .070, n=64), FOLHA_OURO, .016, 'ouro', .0034, 0, .005, .012); T.peca(bola(cx, cy, .055, n=64), LAPIS, .014, 'lapis', .003, 0, .002, .01)
    roseta_(T, cx, cy, .048, 12, z=.017, mat='concha'); T.peca(bola(cx, cy, .0135, n=32), CORNAL, .022, 'pedra', .002, 0, .006, .013)
    # a thumb's border at the edge, and the edge that falls away
    T.incha(_anel(caixa(0, 0, 1, 1.4), .014, 0), -.008, .008)
    q = pronta(T); grava_verso(q, 'classico')


# ------------------------------ the medallion ------------------------------
def medalha():
    T = Embutido('#8a5a1c', 3, .24, .24, 256, 256, 3); c = .12
    T.peca(bola(c, c, .1125, n=120), FOLHA_OURO, .000, 'ouro', 0, 0, .006, .010); T.forma(bola(c, c, .1015, n=96), BETUME, -.001, 0, .004)
    n = 30
    [T.peca(bola(c + cos(a) * .0965, c + sin(a) * .0965, .0088, n=20), (FOLHA_OURO, FOLHA_OURO, CORNAL, FOLHA_OURO, FOLHA_OURO, CONCHA)[i % 6], .003, ('ouro', 'ouro', 'pedra', 'ouro', 'ouro', 'concha')[i % 6], .0014, 0, .0085, .0088,
            tom=0) for i, a in enumerate((np.arange(n) + .5) * 2 * pi / n)]
    T.peca(bola(c, c, .0865, n=96), FOLHA_OURO, .005, 'ouro', .0024, 0, .003, .004, tom=0)
    T.peca(bola(c, c, .0795, n=96), ('#26458f', '#122454', (c - .01, c + .02), .10), .002, 'barro', .0026, 0, -.0028, .016, tom=0)
    q = pronta(T); grava_medalha(q, 'classico')


if __name__ == '__main__':
    for k in sys.argv[1:]:
        if k in ('moldura', 'verso', 'medalha'): globals()[k]()
