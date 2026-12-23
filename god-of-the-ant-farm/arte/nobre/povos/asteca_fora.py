# asteca_fora: what the Aztec palace wears outside — «o jaguar e as plumas» (planos/vitrine.md §9): the warriors of the eagle and of the
# jaguar who march to the gate, the plumed serpent among flowers, the sun over the door between two serpents, the leaves of carved cedar, the
# stepped fret, the cut-shell merlon, the banner of plumes, the great serpent heads of the flight, the studded brazier, the stucco of the walls.
#   VENV/bin/python arte/nobre/povos/asteca_fora.py [what …] [--rasc] [--pesa | --grava]
# what: aguia onca pilar serpente sol porta ameia greca estandarte faixas reboco pedra cabeca braseiro (all by default). Each is made and kept in
# $NOBRE_RASCUNHO; --rasc: a quarter of the points, only to look; --grava writes js/nobre-asteca-3.js with what is there; --pesa writes it
# beside them, only to weigh it. A relief is drawn once as heights (relevo.py): its large forms go into the mesh, the fine stay in the normal map.
import os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import grego_fora as gf
from grego_fora import f, mo, nd, np, skia, Folha, Pacote, ruido, lin, hexa, ver, mapas, pano_, recorte, longe, leves, tempfile
from cores import ASTECA as C_
from pacote import vetores; gf.vetores = vetores  # (its leves() asks for it)

DIR = os.path.join(os.environ.get('NOBRE_RASCUNHO') or os.path.join(tempfile.gettempdir(), 'nobre-asteca'), 'fora')
VERM, REB, TURQ, OCRE, VERDE, AZUL, PRETO, CEDRO, PEDRA, ROSA, BARRO = (C_[k] for k in ('vermelho', 'reboco', 'turquesa', 'ocre', 'pluma', 'azul', 'preto', 'cedro', 'pedra', 'rosa', 'barro'))
OURO, OURO_ASP, PELE, FUNDO, LINHA, BRANCO = '#e9bb62', .36, '#9c5c3a', '#8c2a1f', '#2a1511', '#eadfc6'
via, cur, bez, fita = mo.via, mo.curva, mo.bez, mo.fita
RASC = '--rasc' in sys.argv


# ------------------------------ the codex's hand: every part a flat shape raised over what lies behind it, a dark line round it ------------------------------
class Cod:
    """The panel's draughtsman: parts laid from the back to the front, each at its level (metres over the ground), swelling to its middle, its colour
    moving as earth paint does, cut round by a dark groove. em(…): the same hand in another place, turned, larger, or in a glass."""
    def __init__(self, F, M=None): self.F = F; self.M = M or (0, 0, 0, 1, False); self.n1 = ruido(F.ny, F.nx, .09 * F.px, 71, 4); self.n2 = ruido(F.ny, F.nx, max(3, .010 * F.px), 73, 3); self.acc = None  # (acc: everything laid, gathered: the outline of a thing cut out)
    def em(self, x=0, y=0, g=0, k=1, vira=False): o = object.__new__(Cod); o.__dict__.update(self.__dict__); o.M = (x, y, g, k, vira); o.pai = self; return o
    def pt(self, P):
        P = np.asarray(P, float); q = self
        while q is not None: x, y, g, k, v = q.M; P = mo.poe(P, x, y, g, k, v); q = getattr(q, 'pai', None)
        return P
    def larga(self):
        k = 1; q = self
        while q is not None: k *= q.M[3]; q = getattr(q, 'pai', None)
        return k
    def loc(self, ds, folga=0.):
        """Closed outlines of points in this hand's place, or (line, widths): (where on the sheet, their mask there) — only their own corner is drawn."""
        F = self.F; k = self.larga(); Q = [(self.pt(q[0]), np.asarray(q[1]) * k, q[2] if len(q) > 2 else (1, 1)) if isinstance(q, tuple) else self.pt(q) for q in ds]; lo, hi = np.full(2, 1e9), np.full(2, -1e9)
        for q in Q: P, w = (q[0], float(np.max(q[1]))) if isinstance(q, tuple) else (q, 0.); lo = np.minimum(lo, P.min(0) - w); hi = np.maximum(hi, P.max(0) + w)
        e = int(folga * F.px) + 4; x0, x1 = max(0, int(lo[0] * F.px) - e), min(F.nx, int(hi[0] * F.px) + e); y0, y1 = max(0, int(F.ny - hi[1] * F.py) - e), min(F.ny, int(F.ny - lo[1] * F.py) + e)
        if x1 - x0 < 2 or y1 - y0 < 2: return None
        S = skia.Surface(x1 - x0, y1 - y0); c = S.getCanvas(); c.clear(skia.ColorBLACK); c.translate(-x0, F.ny - y0); c.scale(F.px, -F.py); t = skia.Paint(Color=skia.ColorWHITE, AntiAlias=True)
        for q in Q: c.drawPath(fita(*q) if isinstance(q, tuple) else via(q, True), t)
        return np.s_[y0:y1, x0:x1], S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255
    def mask(self, *ds):
        m = np.zeros(self.F.z.shape, np.float32); q = self.loc(ds)
        if q: m[q[0]] = q[1]
        return m
    def poe(self, m, cor, n=.0, alto=.012, larg=.03, linha=.006, ouro=False, dentro=None, asp=.74, vario=.16):
        """m: its mask (or shapes for mask()). n: the level it lies at; alto: how much it swells over it, larg: over how wide a shoulder."""
        F = self.F
        if isinstance(m, np.ndarray) and m.shape == F.z.shape:
            b = m > .02; L, C = np.where(b.any(1))[0], np.where(b.any(0))[0]
            if not len(L): return m
            e = int(linha * F.px * 1.5) + 4; g = np.s_[max(0, L[0] - e):L[-1] + e, max(0, C[0] - e):C[-1] + e]; q = m[g]
        else:
            o = self.loc(m if isinstance(m, list) else [m], linha * 1.5); m = np.zeros(F.z.shape, np.float32)
            if o is None: return m
            g, q = o; m[g] = q
        if self.acc is not None: np.maximum(self.acc[g], q, out=self.acc[g])
        if dentro is not None: q = q * (dentro[g] > .5); m[g] = q
        if linha:
            d = nd.distance_transform_edt(q < .5) / F.px; r = np.clip((linha - d) / (.5 / F.px * F.ss) + .5, 0, 1) * (q < .98) * (F.z[g] < n + alto + .004); F.c[g] += (lin(hexa(LINHA)) - F.c[g]) * (r * .80)[..., None]; F.m[g] = np.where(r > .5, 0, F.m[g]); F.r[g] += (.8 - F.r[g]) * r; F.z[g] -= r * .004
        d = np.maximum(nd.distance_transform_edt(np.pad(q > .5, 1))[1:-1, 1:-1] - .5, 0) / F.px; t = np.clip(d / larg, 0, 1); s = np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)); F.z[g] = np.where(q > .5, n + (.25 + .75 * s) * alto, F.z[g])
        c = lin(hexa(OURO if ouro else cor)); k = np.clip(q, 0, 1)[..., None]; t = c if ouro else c * (1 + self.n1[g] * vario + self.n2[g] * .07)[..., None]; F.c[g] = F.c[g] * (1 - k) + t * k; F.r[g] += ((OURO_ASP if ouro else asp) - F.r[g]) * k[..., 0]; F.m[g] = np.where(q > .5, float(ouro), F.m[g]); return m
    def risca(self, linhas, w=.005, cor=LINHA, fundo=.003, dentro=None, k=.75):
        o = self.loc([(l, w) if not isinstance(l, tuple) else l for l in linhas]) if linhas else None
        if o is None: return self
        g, m = o; F = self.F; m = m if dentro is None else m * (dentro[g] > .5); F.z[g] -= m * fundo; d = m * k; F.c[g] += (lin(hexa(cor)) - F.c[g]) * d[..., None]; F.m[g] = np.where(d > .4, 0, F.m[g]); F.r[g] += (.75 - F.r[g]) * d; return self
    # -- the words of the language
    def pena(self, P, w, cor, n=.0, alto=.010, ponta=None, corta=.86, nerv=True, gume=None):
        """A plume along a line: narrow at its root, full to its rounded end; ponta: another colour at its tip; its quill, its barbs."""
        P = np.asarray(P, float); P = cur(P, 8) if len(P) > 2 else np.linspace(P[0], P[1], 14); L = np.linspace(0, 1, len(P)); W = w * np.interp(L, [0, .25, .7, .93, 1], [.45, .72, 1, .86, .55]); m = self.poe([(P, W, (0, 1))], cor, n, alto, w * .42 * self.larga(), .0045)
        if ponta:
            i = max(0, int(len(P) * corta) - 1); o = self.loc([(P[i:], W[i:], (0, 1))])
            if o: g, q = o; self.F.c[g] += (lin(hexa(ponta)) - self.F.c[g]) * (q * (m[g] > .5) * .95)[..., None]
        if nerv:
            T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); b = [np.array([P[i], P[i] + (T[i] * .55 + s * N[i]) * W[i] * .62]) for i in range(2, len(P) - 1, 1) for s in (-1, 1)]; self.risca(b, w * .055, LINHA, .0012, m, .35); self.risca([P[1:-1]], w * .10, '#f0e2c0', -.002, m, .55)
        return m
    def disco(self, x, y, R, cores, n=.0, alto=.012, ouro=()):
        """Rings one within the other: [(share of the radius, colour)] from the rim in."""
        a = np.linspace(0, 2 * np.pi, 48, endpoint=False); q = np.stack([np.cos(a), np.sin(a)], 1)
        for i, (r, c) in enumerate(cores): self.poe(q * R * r + [x, y], c, n + alto * i * .55, alto, max(.004, R * r * .35), .004 if i else .006, i in ouro)
    def voluta(self, x, y, R, cor, n=.0, g=0, vira=False, alto=.010, w=.30, cauda=.9, lin_=.005):
        """A scroll of speech, of smoke, of water: it rises and curls on itself."""
        s = -1 if vira else 1; S = mo.espiral(0, 0, R, R * .16, -np.pi / 2, 1.35 * s); S = np.concatenate([bez((-s * R * cauda * 1.5, -R * 1.25), (-s * R * .9, -R * 1.35), (-s * R * .4, -R), (0, -R), 12)[:-1], S]); return self.poe([(mo.poe(S, x, y, g), [R * w * .55, R * w * 1.25, R * w, R * w * .7])], cor, n, alto, R * w * .5, lin_)
    def flor(self, x, y, R, cor, n=.0, g=0, meio=OCRE, petalas=4):
        for i in range(petalas): a = g + i * 2 * np.pi / petalas + np.pi / 4; self.poe(mo.poe(cur([(0, 0), (.42, .34), (.86, .30), (1.0, 0), (.86, -.30), (.42, -.34)], 6, True), x, y, a, R), cor, n, .008, R * .3, .004)
        self.disco(x, y, R * .36, [(1, meio), (.5, VERM)], n + .006, .006)


def moldura_(F, cor=TURQ, b=.075, disco=.12):
    """The panel's frame: a raised band between two fillets, the jewels in it."""
    X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; d = np.minimum(np.minimum(X, F.w - X)[None], np.minimum(Y, F.h - Y)); K = Cod(F); K.poe((d < b).astype(np.float32), BRANCO, .034, .010, .008); K.poe(((d > .014) & (d < b - .014)).astype(np.float32), cor, .028, .008, .008, .0035)
    c = b / 2; nx, ny = int(round((F.w - b) / disco)), int(round((F.h - b) / disco)); q = [(c + (F.w - b) * i / nx, y) for i in range(nx + 1) for y in (c, F.h - c)] + [(x, c + (F.h - b) * i / ny) for i in range(1, ny) for x in (c, F.w - c)]
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False); o = np.stack([np.cos(a), np.sin(a)], 1)
    for r, cc, n in ((.50, BRANCO, .032), (.24, VERM, .038)): K.poe([o * b * r * .72 + p for p in q], cc, n, .008, .008, .003)
    return K


def fundo_(w, h, W, H, seed, cor=FUNDO, asp=.78):
    if RASC: W, H = W // 2, H // 2
    F = Folha(w, h, W / w, 2, em_x=False, W=W, H=H, seed=seed, cor=cor, asp=asp); n = ruido(F.ny, F.nx, .25 * F.px, seed, 5); g = ruido(F.ny, F.nx, max(3, .008 * F.px), seed + 4, 3); F.c *= (1 + n * .22 + g * .08)[..., None]; F.z += g * .0008; return F


def acaba(F, forte=1.25, po=.60, qu=.28):
    """The end of a panel: its reliefs as deep as they stand, dust in the hollows, the paint rubbed off the edges down to the stucco."""
    F.z *= forte; F.mao(.0004, .03); q = np.clip(F.quinas(.006) * .8, 0, 1) * np.clip(ruido(F.ny, F.nx, .05 * F.px, 9, 4) * 1.3 + .45, 0, 1) * (F.m < .5); F.c += (lin(hexa(BRANCO)) - F.c) * (q * .45)[..., None]; F.gasta('#5a4a38', po, qu); return F


def grecas(K, x0, x1, y0, y1, n, cor, fundo, nivel=.01, alto=.012):
    """The stepped fret along a foot: the stair that climbs and its hook, n of them."""
    w = (x1 - x0) / n; h = y1 - y0; X = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); K.poe(X, fundo, nivel, .003, .004, 0); esc = [(0, 0), (1, 0), (1, .22), (.80, .22), (.80, .44), (.60, .44), (.60, .66), (.40, .66), (.40, .88), (.94, .88), (.94, .56), (.80, .56), (.80, .72), (.66, .72), (.66, .55), (.80, .55)]
    q = np.array([(0, 0), (1, 0), (1, .20), (.72, .20), (.72, .40), (.50, .40), (.50, .60), (.30, .60), (.30, .84), (.86, .84), (.86, .52), (.66, .52), (.66, .68), (.55, .68), (.55, .50 - .06), (.78, .44), (.96, .44), (.96, 1.0), (.14, 1.0), (.14, .40), (0, .40)])
    for i in range(n): K.poe(q * [w * .94, h * .9] + [x0 + w * (i + .03), y0 + h * .05], cor, nivel + .003, alto, .008, .004)


def faixa_agua(K, x0, x1, y0, y1, n=.0):
    """The ground they walk on: the band of water, its waves, its shells."""
    h = y1 - y0; K.poe(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), TURQ, n, .008, .010, .005); xs = np.linspace(x0, x1, 60)
    K.risca([np.stack([xs, y0 + h * t + h * .09 * np.sin(xs * 2 * np.pi / .16 + i)], 1) for i, t in enumerate((.25, .5, .75))], h * .07, '#d5e6d4', -.003, None, .8); m = max(2, int((x1 - x0) / .32))
    for i in range(m): x = x0 + (x1 - x0) * (i + .5) / m; K.disco(x, y0 + h * .52, h * .30, [(1, BRANCO), (.6, VERM), (.28, BRANCO)], n + .008, .007)


# ------------------------------ the warriors ------------------------------
def guerreiro(F, tipo, ox, oy, k):
    """A warrior in the dress of his order, walking to the right with his shield before him and the pouch of copal behind: dressed from head to foot in
    the eagle's feathers or the jaguar's skin, his face in its open jaws, plumes down his back, his speech a flowered scroll."""
    K = Cod(F).em(ox, oy, 0, k); ag = tipo == 'aguia'; R = np.random.default_rng(5); base = BRANCO if ag else OCRE; esc = '#6b4a30'
    def traje(m, n=.0, seed=1, cor2=None):
        """The dress' own surface: short feathers in rows, or the rosettes of the skin."""
        b = np.nonzero(m > .5)
        if not len(b[0]): return
        y0, y1, x0, x1 = (F.ny - b[0].max()) / F.py, (F.ny - b[0].min()) / F.py, b[1].min() / F.px, b[1].max() / F.px; G = Cod(F); r = .030 * k
        if ag:
            L = []
            for j in range(int((y1 - y0) / (r * 1.15)) + 2):
                for i in range(int((x1 - x0) / (r * 1.5)) + 2): x = x0 + (i + .5 * (j % 2)) * r * 1.5; y = y1 - j * r * 1.15; a = np.linspace(np.pi, 2 * np.pi, 9); L.append(np.stack([x + np.cos(a) * r * .75, y + np.sin(a) * r * .95], 1))
            G.risca(L, r * .16, esc, .0035, m, .75)
        else:
            q = np.random.default_rng(seed); P = []; t = 0
            while t < 900 and len(P) < 80:
                t += 1; p = np.array([q.uniform(x0, x1), q.uniform(y0, y1)]); iy, ix = min(F.ny - 1, max(0, int(F.ny - p[1] * F.py))), min(F.nx - 1, max(0, int(p[0] * F.px)))
                if m[iy, ix] > .5 and all(np.hypot(*(p - o)) > r * 1.9 for o in P): P.append(p)
            L = []
            for p in P:
                a0 = q.uniform(0, 6.28)
                for s in range(3): a = a0 + s * 2.09 + np.linspace(0, 1.45, 7); L.append(np.stack([p[0] + np.cos(a) * r * .60, p[1] + np.sin(a) * r * .60], 1))
            G.risca(L, r * .36, '#33190f', .002, m, .9)
            if P: a = np.linspace(0, 6.28, 10); G.risca([np.stack([p[0] + np.cos(a) * r * .15, p[1] + np.sin(a) * r * .15], 1) for p in P], r * .28, '#8a4a1c', .0, m, .7)
    # the plumes down his back: long green ones that arch, red under them, white at their root, a gilt boss
    for i, (a, L) in enumerate([(1.62, .74), (1.83, .78), (2.04, .82), (2.25, .84), (2.46, .84), (2.67, .84), (2.88, .80), (3.09, .78), (3.30, .76)]):
        o = np.array([.60, 2.02]); d = np.array([np.cos(a), np.sin(a)]); t = np.linspace(0, 1, 6)[:, None]; P = o + d * t * L * .62 + np.array([-.03, -.42]) * t ** 2.2 * (.25 + .14 * i); K.pena(P, .105, VERDE if i % 2 else '#2a8f63', .004 + .0012 * i, .012, '#123f33', .9)
    for i, a in enumerate(np.linspace(1.7, 3.5, 8)): o = np.array([.60, 2.0]); d = np.array([np.cos(a), np.sin(a)]); K.pena([o, o + d * .16, o + d * .30 + [0, -.04]], .075, VERM, .016, .010, OCRE, .8)
    if not ag:  # (the tail)
        T = cur([(.60, 1.22), (.42, 1.12), (.30, 1.30), (.24, 1.55), (.32, 1.66)], 10); m = K.poe([(T, [.10, .085, .075, .07, .06])], OCRE, .018, .014, .03); K.risca([(T[i:i + 3], .07) for i in range(4, len(T) - 3, 6)], .07, '#33190f', .001, m, .85)
    # the far leg, the near one
    def perna(hip, joelho, torn, bico, n):
        L = cur([hip, joelho, torn], 10); m = K.poe([(L, [.25, .235, .19, .165, .14, .10], (1, 0))], base, n, .024, .07); traje(m, n, int(n * 1000)); j = np.array(joelho)
        if ag: [K.poe([(cur([j + [.02 + .0, -.035 + d], j + [.12, -.05 + d], j + [.15, -.115 + d]], 5), [.034, .028, .006])], OCRE, n + .020, .008, .012, .004) for d in (.05, .01, -.03)]  # (the claws at his knee)
        K.poe([(L[-5:-3], [.125, .125], (0, 0))], VERM, n + .016, .010, .02); K.disco(*(L[-4] + [.0, 0]), .032, [(1, OURO), (.5, TURQ)], n + .024, .006, (0,))
        t = np.array(torn); K.poe(cur([t + [-.065, .02], t + [-.075, -.055], t + [.03, -.062], t + [.20, -.062], t + [.235, -.035], t + [.16, .0], t + [.055, .05]], 6, True), PELE, n + .002, .018, .03); K.poe(np.array([t + [-.085, -.066], t + [.245, -.066], t + [.245, -.045], t + [-.085, -.045]]), '#d9c08a', n + .012, .010, .008, .005); K.poe(cur([t + [-.085, -.05], t + [-.085, .05], t + [-.03, .07], t + [-.01, -.045]], 5, True), VERM, n + .016, .008, .015, .004); K.poe([(np.array([t + [.02, -.04], t + [.075, .03]]), .024), (np.array([t + [.12, -.045], t + [.11, .0]]), .022)], BRANCO, n + .018, .006, .01, .003)
        K.risca([np.array([t + [.19 + i * .016, -.03], t + [.165 + i * .02, -.012]]) for i in range(2)], .004, LINHA, .001, None, .7)
    perna((.70, 1.16), (.60, .82), (.43, .48), 0, .010); perna((.86, 1.16), (1.08, .88), (1.02, .47), 0, .020)
    # the arm behind, with the wing's feathers, the pouch of copal
    A = cur([(.62, 1.74), (.46, 1.50), (.46, 1.24)], 10)
    if ag:
        for i in range(8): j = 2 + i * 2; p = A[min(j, len(A) - 1)]; K.pena([p, p + [-.09 - .008 * i, -.14], p + [-.12, -.30 - .012 * i]], .078, BRANCO if i % 2 else '#c9b48c', .024 + .001 * i, .010, '#3a2417', .72)
    K.poe(cur([(.36, 1.12), (.355, .96), (.40, .90), (.53, .90), (.575, .96), (.565, 1.12)], 6, True), TURQ, .030, .020, .04); K.poe(np.array([(.352, 1.08), (.57, 1.08), (.565, 1.13), (.36, 1.13)]), VERM, .044, .008, .012); K.flor(.465, .99, .055, BRANCO, .046); K.poe([(np.array([(x, .905), (x, .83)]), .026) for x in np.linspace(.39, .54, 5)], OCRE, .028, .008, .012, .004)
    m = K.poe([(A, [.155, .14, .12, .09])], base, .036, .020, .05); traje(m, .036, 7); K.poe([(bez((.42, 1.13), (.42, 1.24), (.51, 1.24), (.51, 1.13), 10), .022)], VERM, .046, .008, .01); K.poe([cur([(.415, 1.25), (.41, 1.18), (.44, 1.145), (.50, 1.15), (.515, 1.20), (.505, 1.26)], 5, True)], PELE, .050, .012, .03); K.poe([(np.array([(.405, 1.28), (.515, 1.28)]), .040)], OURO, .056, .008, .012, .005, True)
    # the body: the dress, the short feathers over the hips, the belt, the cloth before and its fringe
    m = K.poe(cur([(.54, 1.72), (.66, 1.85), (.94, 1.85), (1.05, 1.72), (1.00, 1.48), (.97, 1.18), (.59, 1.18), (.58, 1.48)], 8, True), base, .034, .034, .13); traje(m, .034, 3)
    for i, x in enumerate(np.linspace(.60, .97, 8)): K.pena([(x, 1.22), (x - .01 + .006 * (i - 3), 1.12), (x - .02 + .012 * (i - 3), 1.0)], .070, (TURQ, VERM, BRANCO)[i % 3], .046 + .0008 * i, .010, OCRE, .82)
    K.poe(cur([(.72, 1.20), (.90, 1.20), (.945, .95), (.93, .76), (.76, .74), (.74, .96)], 8, True), BRANCO, .058, .012, .03); K.poe([(np.array([(.755, .80), (.935, .82)]), .045)], VERM, .066, .006, .01); K.poe([(np.array([(.752, .87), (.94, .885)]), .018)], AZUL, .066, .006, .008, .003); K.poe([(np.array([(x, .755 + (x - .76) * .1), (x + .004, .69)]), .020) for x in np.linspace(.775, .915, 7)], OCRE, .058, .008, .01, .003)
    K.poe([(cur([(.57, 1.215), (.78, 1.20), (.99, 1.215)], 8), .085, (0, 0))], VERM, .064, .012, .02); [K.disco(x, 1.21, .034, [(1, OURO if i % 2 else TURQ), (.45, BRANCO)], .074, .007, (0,) if i % 2 else ()) for i, x in enumerate(np.linspace(.61, .95, 6))]
    # the collar: a row of plumes' tips, of jade, of gold bells
    for r, w, cor in ((.30, .060, VERM), (.245, .050, TURQ), (.195, .045, BRANCO)): a = np.linspace(np.pi * 1.05, np.pi * 1.95, 22); K.poe([(np.stack([.80 + np.cos(a) * r * .86, 1.90 + np.sin(a) * r * .92], 1), w)], cor, .066, .010, .015, .004)
    a = np.linspace(np.pi * 1.10, np.pi * 1.90, 13); [K.disco(.80 + np.cos(t) * .335 * .86, 1.90 + np.sin(t) * .335 * .92, .019, [(1, OURO)], .070, .010, (0,)) for t in a]; [K.disco(.80 + np.cos(t) * .245 * .86, 1.90 + np.sin(t) * .245 * .92, .017, [(1, BRANCO)], .078, .005) for t in a[1:-1]]
    # the head in the beast's jaws
    H = K.em(.80, 1.86, 0, 1.20); H = H.em(-.84, -1.84); boca = H.poe(cur([(.74, 1.84), (.78, 2.12), (1.02, 2.10), (1.14, 1.98), (1.12, 1.80), (.92, 1.74)], 6, True), '#3a120e', .070, .004, .02)
    H.poe(np.array([(.85, 2.08), (1.00, 2.08), (1.018, 2.02), (1.072, 1.958), (1.062, 1.934), (1.030, 1.930), (1.052, 1.908), (1.036, 1.892), (1.048, 1.872), (1.022, 1.854), (1.018, 1.826), (.975, 1.796), (.85, 1.79)]), PELE, .074, .022, .045, .005)
    H.poe(cur([(.948, 2.004), (.972, 2.020), (1.000, 2.004), (.974, 1.990)], 6, True), '#f4ecd8', .092, .004, .008, .003); H.poe([(np.array([(.980, 2.0045), (.981, 2.0045)]), .020)], PRETO, .095, .002, .006, 0); H.risca([bez((.935, 2.030), (.965, 2.050), (.99, 2.045), (1.012, 2.030), 8)], .008, LINHA, .001); H.risca([np.array([(1.036, 1.910), (1.000, 1.906)])], .006, '#5a1a12', .002); H.poe([(np.array([(.90, 1.935), (.99, 1.925)]), .022)], VERM, .093, .003, .01, .002)
    H.disco(.885, 1.945, .044, [(1, OURO), (.72, TURQ), (.32, BRANCO)], .096, .008, (0,)); H.poe([(np.array([(.885, 1.90), (.885, 1.84)]), .018)], VERM, .094, .006, .008, .003)
    def dentes(P, h, n):
        for a, b in zip(P[:-1], P[1:]): H.poe(np.array([a, b, (np.asarray(a) + b) / 2 + [0, h]]), '#f4ecd8', n, .010, .012, .003)
    if ag:
        for i in range(5): H.pena([(.66 + i * .05, 2.20 + .012 * i), (.60 + i * .055, 2.32 + .02 * i), (.50 + i * .07, 2.40 + .025 * i)], .058, (VERDE, TURQ)[i % 2], .070 + .002 * i, .010, OCRE, .82)
        m = H.poe(cur([(.70, 1.76), (.60, 1.92), (.59, 2.10), (.68, 2.25), (.85, 2.31), (1.00, 2.28), (1.08, 2.20), (1.02, 2.12), (.92, 2.10), (.82, 2.09), (.79, 1.96), (.80, 1.80)], 8, True), base, .084, .030, .07); traje(m, .084, 11)
        H.poe(cur([(1.00, 2.285), (1.13, 2.25), (1.235, 2.14), (1.245, 1.995), (1.205, 1.93), (1.180, 2.02), (1.09, 2.085), (.99, 2.10)], 8, True), OCRE, .096, .024, .045); H.risca([bez((1.02, 2.15), (1.10, 2.13), (1.18, 2.08), (1.21, 2.00), 10)], .008, '#5a2e10', .003); H.poe([(np.array([(1.09, 2.205), (1.115, 2.19)]), .016)], '#3a1c0c', .112, .001, .006, 0)
        H.poe(cur([(.96, 1.745), (1.08, 1.735), (1.165, 1.785), (1.10, 1.800), (.98, 1.812)], 7, True), OCRE, .088, .018, .025); H.poe([(bez((.90, 2.215), (.95, 2.275), (1.01, 2.265), (1.05, 2.21), 10), [.02, .045, .02])], VERM, .112, .008, .012, .004); H.disco(.965, 2.195, .036, [(1, '#f4ecd8'), (.60, OCRE), (.34, PRETO)], .110, .007)
    else:
        H.poe(cur([(.63, 2.20), (.61, 2.36), (.70, 2.41), (.78, 2.36), (.80, 2.24)], 7, True), OCRE, .076, .016, .03); H.poe(cur([(.665, 2.25), (.66, 2.33), (.70, 2.36), (.735, 2.32), (.74, 2.25)], 6, True), ROSA, .086, .004, .02, .003)
        m = H.poe(cur([(.70, 1.76), (.60, 1.92), (.59, 2.10), (.66, 2.24), (.82, 2.30), (.98, 2.29), (1.12, 2.24), (1.24, 2.19), (1.275, 2.10), (1.25, 2.035), (1.14, 2.035), (1.00, 2.085), (.84, 2.09), (.79, 1.96), (.80, 1.80)], 8, True), OCRE, .084, .032, .07); traje(m * (m > .5), .084, 13)
        H.poe(cur([(1.20, 2.20), (1.285, 2.17), (1.29, 2.105), (1.235, 2.10)], 6, True), '#3a1c14', .110, .012, .02, .004); H.poe(cur([(1.03, 2.115), (1.12, 2.15), (1.24, 2.10), (1.25, 2.035), (1.14, 2.035)], 6, True), BRANCO, .104, .014, .03, .004); H.risca([np.array([(1.10 + .03 * i, 2.075 + .008 * i), (1.115 + .03 * i, 2.085 + .008 * i)]) for i in range(4)], .010, PRETO, .001)
        dentes([(1.245, 2.040), (1.205, 2.036), (1.155, 2.038), (1.115, 2.045), (1.075, 2.058), (1.035, 2.074)], -.042, .100); H.poe([(cur([(1.225, 2.035), (1.215, 1.985), (1.195, 1.955)], 5), [.036, .024, .004])], '#f4ecd8', .106, .012, .012, .004)
        m = H.poe(cur([(.94, 1.735), (1.08, 1.715), (1.185, 1.755), (1.18, 1.80), (1.08, 1.795), (.97, 1.815)], 7, True), OCRE, .088, .020, .03); dentes([(1.165, 1.795), (1.130, 1.795), (1.095, 1.793), (1.060, 1.797)], .034, .098)
        H.poe([(bez((.90, 2.225), (.95, 2.285), (1.02, 2.275), (1.06, 2.215), 10), [.02, .045, .02])], VERM, .112, .008, .012, .004); H.disco(.975, 2.195, .036, [(1, '#f4ecd8'), (.60, VERDE), (.34, PRETO)], .110, .007)
    # the shield before him: the gilt rim, its field, the hanging plumes; the arm that holds it
    m = K.poe([(cur([(.98, 1.74), (1.10, 1.56), (1.24, 1.53)], 8), [.155, .13, .10])], base, .060, .018, .05); traje(m, .06, 17); cx, cy, r = 1.29, 1.50, .255
    for i, x in enumerate(np.linspace(-.88, .88, 11)): y = -np.sqrt(1 - x * x) * r; K.pena([(cx + x * r, cy + y + .03), (cx + x * r * 1.04, cy + y - .12), (cx + x * r * 1.0 - .01, cy + y - .25 + abs(x) * .06)], .060, (VERDE, '#2a8f63')[i % 2], .066 + .0006 * i, .010, VERM, .84)
    K.disco(cx, cy, r, [(1, OURO), (.90, VERM), (.78, BRANCO), (.70, TURQ if ag else AZUL)], .078, .010, (0,))
    if ag: q = np.array([(-.52, -.40), (.10, -.40), (.10, -.14), (.32, -.14), (.32, .12), (.52, .12), (.52, .42), (-.10, .42), (-.10, .18), (.10, .18), (.10, .12), (-.32, .12), (-.32, -.14), (-.52, -.14)]) * r; K.poe(q + [cx, cy], BRANCO, .098, .010, .012); K.disco(cx - .30 * r, cy + .34 * r, .030, [(1, OURO)], .098, .010, (0,)); K.disco(cx + .30 * r, cy - .32 * r, .030, [(1, OURO)], .098, .010, (0,))
    else: [K.disco(cx + x * r, cy + y * r, .042, [(1, BRANCO), (.55, VERM)], .098, .008) for x, y in ((-.36, .36), (.36, .36), (-.36, -.36), (.36, -.36))]; K.disco(cx, cy, .055, [(1, OURO), (.5, VERM)], .098, .010, (0,))
    # his speech: two scrolls, a flower on each
    K.voluta(1.40, 2.02, .085, BRANCO, .010); K.voluta(1.47, 2.24, .070, TURQ, .008, .25); K.flor(1.50, 1.90, .055, ROSA, .012); K.flor(1.375, 2.27, .045, OCRE, .012, .3, VERM)
    return K


LUG = dict(aguia=(0, 0, 512, 864), onca=(512, 0, 512, 864), porta=(1024, 0, 292, 1020), pilar=(1316, 0, 252, 864), pilar2=(1568, 0, 252, 864), estandarte=(1820, 0, 228, 1020), serpente=(0, 1024, 1024, 456), sol=(1024, 1024, 1024, 440), ameia=(0, 1480, 400, 480), greca=(400, 1480, 420, 332), disco=(820, 1480, 256, 256))
W = H = 2048
def uvde(n): x, y, w, h = LUG[n]; return ((x + .8) / W, 1 - (y + h - .8) / H, (x + w - .8) / W, 1 - (y + .8) / H)


def _painel(F, nome, tri, passo=.022, r=.010, duplo=True):
    """The panel as a skin over its wall, a frame's thickness out; the same in a glass (its walker comes from the other side)."""
    mp = mapas(F, r); A = pano_(F, r, passo, uvde(nome), None, tri); B = longe(A, int(tri * .22)); out = {'painel-' + nome: [A, B]}
    if duplo: V = lambda M: (M[0] * [-1, 1, 1], M[1] * [-1, 1, 1], M[2], M[3][:, ::-1]); out['painel-%s-2' % nome] = [V(A), V(B)]
    return dict(mapa=mp, modelos=out)


def ceu_(K, x0, x1, y, h, n):
    """The band of the sky over a scene: half-suns hanging from it, a drop between them."""
    K.poe(np.array([(x0, y), (x1, y), (x1, y + h), (x0, y + h)]), BRANCO, .0, .010, .012, .005); K.poe(np.array([(x0, y + h * .55), (x1, y + h * .55), (x1, y + h * .86), (x0, y + h * .86)]), VERM, .008, .006, .010, .004); w = (x1 - x0) / n; a = np.linspace(np.pi, 2 * np.pi, 16)
    for i in range(n):
        x = x0 + w * (i + .5)
        for r, c, z in ((.42, TURQ, .006), (.27, OCRE, .012), (.13, VERM, .018)): K.poe(np.stack([x + np.cos(a) * w * r, y + h * .55 + np.sin(a) * w * r * 1.1], 1), c, z, .008, .012, .004)
        if i: K.poe([(np.array([(x - w / 2, y + h * .50), (x - w / 2, y - h * .10)]), [.018, .046])], OURO, .012, .012, .02, .004, True)


def faz_guerreiro(tipo):
    F = fundo_(1.72, 2.90, 512, 864, 11 if tipo == 'aguia' else 12); K = moldura_(F); faixa_agua(K, .075, 1.645, .075, .30, .0); ceu_(K, .075, 1.645, 2.62, .205, 6); guerreiro(F, tipo, .04, -.075, 1.03); acaba(F); return _painel(F, tipo, 2900)


def cabeca_cobra(K, n=.05, boca=1.):
    """A plumed serpent's head seen from the side, facing right, its neck at (0, 0), 1 long: the brow that curls back, the eye, the fangs, the forked
    tongue, the ruff of plumes behind it."""
    for i, a in enumerate(np.linspace(1.75, 4.35, 13)):
        o = np.array([.02 + .10 * np.cos(a), .02 + .20 * np.sin(a)]); d = np.array([np.cos(a), np.sin(a)]); L = .50 + .08 * (i % 2); K.pena([o, o + d * L * .6 + [-.03, 0], o + d * L + [-.05, -.05]], .115, (VERDE, '#2a8f63', TURQ)[i % 3], n + .001 * i, .012, (VERM, OCRE)[i % 2], .80)
    K.poe(cur([(.10, .04), (.42, -.03), (.92, .06), (.84, -.10), (.42, -.17), (.12, -.14)], 8, True), '#7a1a14', n + .010, .006, .02)  # (the mouth's hollow)
    for q in (-1, 1): K.poe([(bez((.70, -.06), (.95, -.06), (1.08, -.12 + q * .02), (1.20, -.14 + q * .10), 12), [.050, .045, .034, .010])], VERM, n + .016, .010, .02, .005)
    m = K.poe(cur([(-.06, .20), (.14, .31), (.38, .30), (.62, .245), (.86, .235), (.985, .27), (1.03, .18), (.97, .075), (.80, .045), (.58, .060), (.36, .055), (.12, -.02), (-.08, -.03)], 8, True), VERDE, n + .016, .040, .09, .008)  # (the upper jaw)
    K.poe(cur([(-.06, -.03), (.12, -.05), (.34, -.155), (.60, -.205), (.82, -.165), (.86, -.225), (.66, -.300), (.36, -.285), (.08, -.225), (-.08, -.17)], 8, True), VERDE, n + .014, .034, .07, .008)
    K.poe([(cur([(.13, .005), (.36, .080), (.58, .085), (.80, .070), (.965, .098)], 8), .040)], BRANCO, n + .046, .010, .02, .005); K.poe([(cur([(.13, -.085), (.36, -.180), (.60, -.230), (.82, -.190)], 8), .036)], BRANCO, n + .040, .010, .02, .005)
    K.poe([(mo.espiral(.955, .335, .105, .022, -2.2, 1.25), [.075, .065, .04])], VERDE, n + .036, .020, .03, .006); K.poe([(np.array([(.935, .165), (.975, .160)]), .032)], LINHA, n + .055, .002, .01, 0)  # (the snout's curl, the nostril)
    for x, h in ((.90, -.17), (.76, -.10), (.64, -.10), (.52, -.10), (.40, -.09)): K.poe(cur([(x - .045, .072), (x + .045, .072), (x + .020, .072 + h * .6), (x - .022, .072 + h)], 5, True), '#f6eedb', n + .044, .016, .02, .005)
    for x in (.74, .60, .46): K.poe(cur([(x - .035, -.200), (x + .035, -.200), (x + .012, -.125)], 4, True), '#f6eedb', n + .038, .012, .016, .005)
    K.poe([(cur([(.16, .20), (.24, .33), (.42, .36), (.56, .27)], 10), [.05, .085, .085, .04])], TURQ, n + .050, .018, .03, .006); K.poe([(mo.espiral(.135, .235, .085, .02, 0, 1.2), [.05, .04, .03])], TURQ, n + .052, .014, .02, .005); K.disco(.375, .205, .078, [(1, '#f6eedb'), (.70, OCRE), (.42, PRETO)], n + .050, .012)
    K.disco(.0, .06, .095, [(1, OURO), (.70, TURQ), (.36, BRANCO)], n + .050, .012, (0,)); return m


def corpo_cobra(K, P, w, n=.02, penas=1, cor=VERDE):
    """Its body along a line: the short plumes over its back, the plates of its belly, the jewels along its side."""
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1) * penas; L = s[-1]; e = lambda d: np.array([np.interp(d, s, P[:, 0]), np.interp(d, s, P[:, 1])]); en = lambda d: np.array([np.interp(d, s, N[:, 0]), np.interp(d, s, N[:, 1])]); et = lambda d: np.array([np.interp(d, s, T[:, 0]), np.interp(d, s, T[:, 1])])
    for i, d in enumerate(np.arange(w * .2, L - w * .1, w * .36)): o, nn, tt = e(d), en(d), et(d); K.pena([o + nn * w * .30, o + nn * w * .85 - tt * w * .20, o + nn * w * 1.22 - tt * w * .55], w * .40, (VERDE, '#2a8f63')[i % 2], n + .0006 * (i % 5), .012, (OCRE, VERM)[i % 2], .80)
    m = K.poe([(P, w, (1, 1))], cor, n + .008, .034, w * .5, .008); q = [np.stack([e(d) - en(d) * w * t for t in np.linspace(.18, .50, 6)]) for d in np.arange(w * .3, L, w * .22)]; b = K.mask((P - N * w * .335, np.full(len(P), w * .33))) * (m > .5); K.F.c += (lin(hexa(OCRE)) - K.F.c) * (b * .95)[..., None]; K.risca([P - N * w * .17], w * .045, LINHA, .004, m); K.risca(q, w * .045, '#6b3a1c', .004, m)
    for d in np.arange(w * .5, L - w * .3, w * .72): o = e(d) + en(d) * w * .15; K.disco(*o, w * .175, [(1, BRANCO), (.66, VERM), (.30, BRANCO)], n + .040, .007)
    return m


def faz_serpente():
    F = fundo_(4.40, 1.9594, 1024, 456, 21); K = moldura_(F, VERM, .085, .147); K.poe(np.array([(.085, .085), (4.315, .085), (4.315, 1.874), (.085, 1.874)]), '#e4d3b2', -.002, .004, .004, 0); F.c *= (1 + ruido(F.ny, F.nx, 30, 5, 4) * .12)[..., None]; grecas(K, .085, 4.315, .085, .37, 12, TURQ, FUNDO, .002, .014)
    x = np.linspace(.62, 3.02, 90); y = 1.10 + .30 * np.sin((x - .62) * 2 * np.pi / 1.52 + 2.6) * np.interp(x, [.62, 1.0, 3.02], [.6, 1, 1])
    for x_, y_, r, c in ((.42, 1.55, .15, ROSA), (1.62, .60, .13, OCRE), (2.98, .62, .15, ROSA), (2.42, 1.62, .13, VERM), (.95, .55, .12, VERM), (4.06, 1.60, .15, OCRE), (3.62, .60, .12, VERM)): K.flor(x_, y_, r, c, .004, .2, BRANCO)
    for i, a in enumerate(np.linspace(2.1, 4.1, 8)): o = np.array([.64, y[0]]); d = np.array([np.cos(a), np.sin(a)]); K.pena([o, o + d * .26, o + d * .46 + [0, -.03]], .12, (VERDE, TURQ)[i % 2], .010 + .001 * i, .014, VERM, .8)
    corpo_cobra(K, np.stack([x, y], 1), .30, .020); H_ = K.em(3.02, y[-1] + .02, -.05, .86); cabeca_cobra(H_, .058); K.voluta(4.06, .98, .10, TURQ, .010, .1, False, .012); acaba(F, 1.5); return _painel(F, 'serpente', 1500, .026, .012)


def faz_sol():
    F = fundo_(5.0, 2.1484, 1024, 440, 22, '#8c2a1f'); K = moldura_(F, TURQ, .085, .147); cx, cy = 2.5, 1.14; a = np.linspace(0, 2 * np.pi, 72, endpoint=False); C = np.stack([np.cos(a), np.sin(a)], 1)
    grecas(K, .085, 2.02, .085, .33, 6, OCRE, FUNDO, .002, .014); grecas(K.em(5.0, 0, 0, 1, True), .085, 2.02, .085, .33, 6, OCRE, FUNDO, .002, .014)
    for v in (False, True):
        G = K.em(5.06 if v else -.06, 0, 0, 1, v); P = cur([(.40, .62), (.30, .98), (.42, 1.42), (.74, 1.62), (1.02, 1.36), (.98, 1.02), (1.12, .80), (1.30, .82)], 14); [G.pena([P[0], P[0] + [np.cos(t) * .16, np.sin(t) * .16], P[0] + [np.cos(t) * .28, np.sin(t) * .28]], .085, (VERDE, TURQ)[i % 2], .010 + .001 * i, .012, VERM, .8) for i, t in enumerate(np.linspace(-2.6, -.6, 6))]
        corpo_cobra(G, P, .235, .018, 1); cabeca_cobra(G.em(1.27, .86, .30, .60), .056); G.flor(.66, 1.12, .13, ROSA, .006, .2, BRANCO); G.flor(1.42, 1.72, .14, OCRE, .006, 0, BRANCO); G.flor(1.62, .52, .10, ROSA, .006, .3)
    for i in range(24): t = i * np.pi / 12; K.pena([(cx + np.cos(t) * .60, cy + np.sin(t) * .60), (cx + np.cos(t) * .76, cy + np.sin(t) * .76), (cx + np.cos(t) * .90, cy + np.sin(t) * .90)], .19, (VERDE, '#2a8f63')[i % 2], .030 + .001 * (i % 2), .014, VERM, .78)
    for r, c, n, au in ((.72, OURO, .050, True), (.675, VERM, .060, False), (.57, BRANCO, .068, False), (.54, TURQ, .072, False), (.41, OURO, .082, True), (.375, VERM, .090, False)): K.poe(C * r + [cx, cy], c, n, .014, .03, .007, au)
    for i in range(8):
        t = i * np.pi / 4; q = mo.poe([(.0, -.095), (.30, 0), (.0, .095)], cx + np.cos(t) * .38, cy + np.sin(t) * .38, t); K.poe(q, OCRE if i % 2 else BRANCO, .092, .018, .05, .006)
    for i in range(24): t = (i + .5) * np.pi / 12; K.disco(cx + np.cos(t) * .622, cy + np.sin(t) * .622, .034, [(1, BRANCO), (.5, TURQ)], .070, .008)
    for i in range(16): t = (i + .5) * np.pi / 8; K.disco(cx + np.cos(t) * .475, cy + np.sin(t) * .475, .030, [(1, VERM)], .084, .008)
    for i in range(4): t = i * np.pi / 2 + np.pi / 4; K.poe(mo.poe(cur([(.03, .02), (.13, .12), (.27, .11), (.31, 0), (.27, -.11), (.13, -.12), (.03, -.02)], 6, True), cx, cy, t), TURQ, .104, .016, .05, .006); K.disco(cx + np.cos(t) * .21, cy + np.sin(t) * .21, .046, [(1, BRANCO), (.5, VERM)], .118, .008)
    K.disco(cx, cy, .125, [(1, OURO), (.78, VERM), (.5, OURO)], .118, .012, (0, 2)); acaba(F, 1.6); return _painel(F, 'sol', 4000, .028, .012, False)


def faz_pilar(qual):
    """The pillar's faces, .85 × 2.90: the plumed serpent that comes down among flowers; the jaguar's mask, the eagle's, over the fret and the sun."""
    F = fundo_(.85, 2.90, 252, 864, 31 + qual); K = moldura_(F, OCRE if qual else TURQ, .060, .10)
    if qual == 0:
        t = np.linspace(0, 1, 90); P = np.stack([.43 + .175 * np.sin(t * 2 * np.pi * 1.55 + .3) * np.interp(t, [0, .15, 1], [.4, 1, .75]), 2.52 - t * 1.62], 1)
        for x, y, r, c in ((.17, 2.62, .075, ROSA), (.68, 2.64, .075, OCRE), (.18, 1.88, .085, OCRE), (.69, 1.36, .085, ROSA), (.19, .92, .085, ROSA)): K.flor(x, y, r, c, .004, .2, BRANCO)
        for i, a in enumerate(np.linspace(.5, 2.7, 8)): d = np.array([np.cos(a), np.sin(a)]); K.pena([P[0], P[0] + d * .14, P[0] + d * .25], .075, (VERDE, TURQ)[i % 2], .008 + .001 * i, .012, VERM, .8)
        corpo_cobra(K, P, .20, .016); cabeca_cobra(K.em(P[-1][0] - .02, P[-1][1], -1.25, .52), .05); grecas(K, .06, .79, .06, .27, 3, OCRE, FUNDO, .0, .012)
    else:
        grecas(K, .06, .79, .06, .27, 3, TURQ, FUNDO, .0, .012); C = np.stack([np.cos(np.linspace(0, 6.283, 40)), np.sin(np.linspace(0, 6.283, 40))], 1)
        for i in range(16): t = i * np.pi / 8; o = np.array([.425, .66]); d = np.array([np.cos(t), np.sin(t)]); K.pena([o + d * .18, o + d * .25, o + d * .32], .10, (VERDE, TURQ)[i % 2], .010, .010, OCRE, .8)
        K.disco(.425, .66, .22, [(1, OURO), (.86, VERM), (.62, BRANCO), (.52, TURQ), (.24, OURO)], .020, .010, (0, 4))
        G = K.em(.425, 1.50, 0, 1)  # (the jaguar, face on)
        for i, x in enumerate(np.linspace(-.24, .24, 9)): G.pena([(x * .8, .20), (x * 1.05, .34), (x * 1.35, .47 - abs(x) * .4)], .075, (VERDE, TURQ, VERM)[i % 3], .012, .012, OCRE, .82)
        for v in (0, 1): V = G.em(0, 0, 0, 1, bool(v)); V.poe(cur([(.13, .16), (.16, .30), (.26, .30), (.30, .20), (.25, .10)], 7, True), OCRE, .020, .016, .03); V.poe(cur([(.175, .19), (.19, .26), (.24, .26), (.255, .19)], 6, True), ROSA, .032, .004, .02, .003)
        m = G.poe(cur([(0, .22), (.16, .21), (.265, .10), (.285, -.04), (.23, -.16), (.13, -.24), (0, -.26), (-.13, -.24), (-.23, -.16), (-.285, -.04), (-.265, .10), (-.16, .21)], 8, True), OCRE, .030, .045, .14)
        G.risca([(C * .017 + p, .010) for p in ((0, .15), (.08, .17), (-.08, .17), (.17, .13), (-.17, .13), (.23, .05), (-.23, .05), (.245, -.05), (-.245, -.05), (.20, -.13), (-.20, -.13), (.045, .10), (-.045, .10))], .010, '#33190f', .003, m, .9)
        G.poe(cur([(-.175, -.055), (0, -.030), (.175, -.055), (.150, -.175), (0, -.215), (-.150, -.175)], 7, True), '#5a130f', .072, .004, .02); G.poe([(bez((-.05, -.150), (-.045, -.27), (.045, -.27), (.05, -.150), 12), .07)], VERM, .074, .014, .03, .005)
        for x, h in ((-.135, -.085), (.135, -.085), (-.07, -.040), (-.025, -.040), (.025, -.040), (.07, -.040)): G.poe(cur([(x - .022, -.060), (x + .022, -.060), (x, -.060 + h)], 4, True), '#f6eedb', .078, .014, .015, .004)
        for v in (0, 1): V = G.em(0, 0, 0, 1, bool(v)); V.poe(cur([(.0, .015), (.075, .010), (.165, -.015), (.180, -.055), (.095, -.075), (.0, -.050)], 7, True), BRANCO, .080, .020, .04, .005); V.disco(.125, .070, .042, [(1, '#f6eedb'), (.64, VERDE), (.34, PRETO)], .072, .010); V.poe([(cur([(.045, .085), (.11, .135), (.20, .105)], 8), [.02, .036, .012])], VERM, .076, .012, .015, .004); V.risca([np.array([(.06 + .03 * i, -.032 - .006 * i), (.072 + .03 * i, -.034 - .006 * i)]) for i in range(3)], .009, PRETO, .001)
        G.poe(cur([(-.05, .035), (.05, .035), (.022, -.018), (-.022, -.018)], 5, True), '#3a1c14', .096, .010, .015, .004); K.poe([(np.array([(.10, 1.13), (.75, 1.13)]), .05)], TURQ, .010, .012, .02); [K.disco(x, 1.13, .030, [(1, BRANCO), (.5, VERM)], .020, .008) for x in np.linspace(.14, .71, 7)]
        q = K.em(.425, 2.38, 0, 1)  # (the eagle, wings open)
        for v in (0, 1):
            V = q.em(0, 0, 0, 1, bool(v))
            for i in range(7): o = np.array([.10 + .022 * i, .08 - .004 * i]); V.pena([o, o + [.06 + .008 * i, -.12 + .012 * i], o + [.075 + .010 * i, -.30 + .030 * i]], .075, BRANCO if i % 2 else '#cdb78e', .012 + .001 * i, .012, '#3a2417', .72)
            V.poe([(cur([(.06, .06), (.18, .14), (.29, .06)], 8), [.09, .10, .06])], VERM, .026, .016, .03); V.poe([(np.array([(.045, -.20), (.075, -.33)]), .030)], OCRE, .012, .012, .015)
        for x in (-.05, 0, .05): q.pena([(x * .5, -.14), (x, -.25), (x * 1.7, -.36)], .07, BRANCO, .010, .012, '#3a2417', .70)
        q.poe(cur([(0, .16), (.10, .08), (.095, -.08), (0, -.20), (-.095, -.08), (-.10, .08)], 7, True), BRANCO, .028, .034, .07); q.risca([np.stack([x + np.cos(np.linspace(np.pi, 6.283, 7)) * .018, y + np.sin(np.linspace(np.pi, 6.283, 7)) * .022], 1) for y in np.linspace(-.12, .06, 6) for x in (-.05, -.015, .02, .055)], .006, '#6b4a30', .002)
        q.poe(cur([(-.02, .13), (.02, .245), (.10, .25), (.125, .20), (.07, .12)], 7, True), BRANCO, .050, .026, .04); q.poe(cur([(.10, .245), (.19, .215), (.205, .125), (.165, .165), (.10, .180)], 6, True), OCRE, .056, .018, .025, .005); q.disco(.075, .213, .020, [(1, OCRE), (.5, PRETO)], .076, .006)
    acaba(F, 1.35); return _painel(F, 'pilar' + ('2' if qual else ''), 1500, .024, .010)


def faz_porta():
    """The great leaf: planks of cedar in their frame, studded; the serpent that climbs to the half sun at the leaves' meeting; the jaguar whose jaws hold the ring."""
    w, h = 1.2, 4.2; F = fundo_(w, h, 292, 1020, 41, '#6b3a20', .58); g = ruido(F.ny, F.nx, 40, 8, 4); X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; v = np.sin(X[None] * 95 + g * 5) * .5 + .5; F.c *= (.80 + .34 * v)[..., None]; t = np.abs((X + .10) % .20 - .10); F.z -= np.clip(1 - np.abs(t - .10) / .006, 0, 1)[None] * .006; K = Cod(F)
    d = np.minimum(np.minimum(X, w - X)[None], np.minimum(Y, h - Y)); qd = lambda y: np.abs(Y - y) < .055; mm = ((d < .11) | qd(.98) | qd(1.80)).astype(np.float32); K.poe(mm * np.ones_like(F.z), '#54291a', .022, .012, .012, .007); K.poe(((np.abs(d - .055) < .020) | (np.abs(Y - .98) < .018) | (np.abs(Y - 1.80) < .018)).astype(np.float32) * (mm > .5), VERM, .034, .004, .006, .004)
    for y in np.linspace(.055, h - .055, 22):
        for x in (.055, w - .055): K.disco(x, y, .026, [(1, OURO)], .036, .016, (0,))
    for y in (.055, .98, 1.80, h - .055):
        for x in np.linspace(.055, w - .055, 7)[1:-1]: K.disco(x, y, .026, [(1, OURO)], .036, .016, (0,))
    grecas(K, .115, 1.085, .115, .42, 3, OCRE, '#5c2015', .0, .018); K.disco(.60, .68, .20, [(1, OURO), (.88, TURQ), (.66, BRANCO), (.54, VERM), (.26, OURO)], .004, .012, (0, 4)); [K.flor(x, y, .075, ROSA, .004, 0, BRANCO) for x in (.23, .97) for y in (.53, .84)]
    G = K.em(.60, 1.40, 0, .98)
    for v_ in (0, 1): V = G.em(0, 0, 0, 1, bool(v_)); V.poe(cur([(.13, .16), (.16, .30), (.26, .30), (.30, .20), (.25, .10)], 7, True), OURO, .010, .020, .03, .006, True); [V.pena([(.26, .02 - .05 * i), (.36, .02 - .07 * i), (.46, .03 - .10 * i)], .085, (VERDE, TURQ)[i % 2], .004, .012, VERM, .8) for i in range(-2, 3)]
    G.poe(cur([(0, .23), (.16, .21), (.265, .10), (.285, -.04), (.23, -.17), (.13, -.26), (0, -.28), (-.13, -.26), (-.23, -.17), (-.285, -.04), (-.265, .10), (-.16, .21)], 8, True), OURO, .012, .050, .14, .008, True)
    G.poe(cur([(-.165, -.065), (0, -.045), (.165, -.065), (.140, -.185), (0, -.225), (-.140, -.185)], 7, True), '#3a0d0a', .055, .003, .02)
    for x, hh in ((-.125, -.085), (.125, -.085), (-.065, -.040), (-.022, -.040), (.022, -.040), (.065, -.040)): G.poe(cur([(x - .022, -.066), (x + .022, -.066), (x, -.066 + hh)], 4, True), '#f6eedb', .060, .012, .015, .004)
    for v_ in (0, 1): V = G.em(0, 0, 0, 1, bool(v_)); V.poe(cur([(.0, .015), (.075, .010), (.165, -.015), (.180, -.055), (.095, -.080), (.0, -.055)], 7, True), OURO, .060, .022, .04, .005, True); V.disco(.125, .072, .044, [(1, BRANCO), (.64, VERM), (.34, PRETO)], .055, .010); V.poe([(cur([(.045, .090), (.11, .145), (.20, .115)], 8), [.02, .040, .012])], OURO, .058, .016, .02, .005, True)
    G.poe(cur([(-.05, .035), (.05, .035), (.022, -.018), (-.022, -.018)], 5, True), '#3a1c14', .076, .010, .015, .004)
    sx, sy = w - .11, 3.28; ca = np.linspace(np.pi / 2, 3 * np.pi / 2, 50); den = (np.broadcast_to(X[None], F.z.shape) < w - .11).astype(np.float32)
    for i in range(13): a = np.pi / 2 + (i + .5) * np.pi / 13; o = np.array([sx, sy]); q = np.array([np.cos(a), np.sin(a)]); K.pena([o + q * .44, o + q * .58, o + q * .71], .145, (VERDE, TURQ)[i % 2], .008, .014, VERM, .78)
    for r, c, n, au in ((.50, OURO, .018, 1), (.455, VERM, .026, 0), (.355, OURO, .034, 1), (.325, TURQ, .040, 0), (.19, OURO, .048, 1), (.155, VERM, .054, 0)): K.poe(np.stack([sx + np.cos(ca) * r, sy + np.sin(ca) * r], 1), c, n, .012, .025, .006, bool(au))
    for i in range(7): a = np.pi / 2 + (i + .5) * np.pi / 7; K.disco(sx + np.cos(a) * .405, sy + np.sin(a) * .405, .030, [(1, BRANCO), (.5, TURQ)], .034, .008); K.poe(mo.poe([(0, -.045), (.13, 0), (0, .045)], sx + np.cos(a) * .19, sy + np.sin(a) * .19, a), BRANCO, .050, .010, .02, .004)
    P = cur([(.30, 3.86), (.20, 3.52), (.34, 3.18), (.25, 2.82), (.46, 2.52), (.44, 2.20), (.60, 2.04)], 14); [K.pena([P[0], P[0] + [np.cos(t) * .11, np.sin(t) * .11], P[0] + [np.cos(t) * .19, np.sin(t) * .19]], .07, (VERDE, TURQ)[i % 2], .006 + .001 * i, .012, VERM, .8) for i, t in enumerate(np.linspace(.2, 2.6, 7))]
    corpo_cobra(K, P, .185, .010, -1); cabeca_cobra(K.em(.60, 2.12, .38, .42), .044); K.flor(.90, 2.46, .09, ROSA, .004, 0, BRANCO); K.flor(.28, 2.02, .075, OCRE, .004, .3, BRANCO); acaba(F, 1.0, .5, .1)
    A = pano_(F, .012, .03, uvde('porta'), None, 1900, False); A[0][:, 2] = np.minimum(A[0][:, 2], .072) + .028
    # the ring of bronze the beast bites, and the leaf's edge
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 21), np.linspace(0, 2 * np.pi, 7)); rx, r = .105, .014; V = np.stack([.60 + (rx + r * np.cos(b)) * np.sin(a), 1.125 + (rx + r * np.cos(b)) * np.cos(a), .098 + r * np.sin(b)], -1).reshape(-1, 3); N = np.stack([np.cos(b) * np.sin(a), np.cos(b) * np.cos(a), np.sin(b)], -1).reshape(-1, 3); T = np.array([t for j in range(6) for i in range(20) for t in ((j * 21 + i, j * 21 + i + 1, j * 21 + i + 22), (j * 21 + i, j * 21 + i + 22, j * 21 + i + 21))]); c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (c * N[T[:, 0]]).sum() < 0: T = T[:, ::-1]
    x0, y0, x1, y1 = uvde('porta'); U = np.tile([x0 + (x1 - x0) * .60 / w, y0 + (y1 - y0) * (1.40 + .17) / h], (len(V), 1)) + np.random.default_rng(2).normal(0, .0006, (len(V), 2))
    bd = []  # (the edge: the frame's thickness down to the leaf)
    for (ax, ay), (bx, by), nn in (((0, 0), (w, 0), (0, -1, 0)), ((w, 0), (w, h), (1, 0, 0)), ((w, h), (0, h), (0, 1, 0)), ((0, h), (0, 0), (-1, 0, 0))):
        q = np.array([(ax, ay, 0), (bx, by, 0), (bx, by, .031), (ax, ay, .031)], float); uq = np.array([[x0 + (x1 - x0) * np.clip(abs(px_ - (.02 if nn[0] == 0 else .03)), .01, w - .01) / w, y0 + (y1 - y0) * np.clip(py_, .03, h - .03) / h] for px_, py_, _ in q]); bd.append((q, np.tile(np.array(nn, float), (4, 1)), uq, np.array([(0, 1, 2), (0, 2, 3)])))
    junta = lambda Ms: tuple(np.concatenate(z) for z in zip(*[(m[0], m[1], m[2], m[3] + sum(len(q[0]) for q in Ms[:i])) for i, m in enumerate(Ms)])); L2 = longe(A, 420); return dict(mapa=mapas(F, .012), modelos={'porta-folha': [junta([A, (V, N, U, T)] + bd), junta([L2] + bd)]})


def _corta(F, K_, nome, chave, tri, **k):
    A = recorte(F, K_, uvde(nome), tri=tri, **k); return dict(mapa=mapas(F, .008), modelos={chave: [A, longe(A, max(60, int(tri * dict(ameia=.13, disco=.12, estandarte=.15).get(nome, .22))))]})


def faz_ameia():
    """The merlon: a great shell sawn through, standing on its stair — the spurs of its rim, the turn cut deep and dark within."""
    F = fundo_(1.0, 1.2, 400, 480, 51, REB); K = Cod(F); a = np.linspace(-.20 * np.pi, 1.20 * np.pi, 7); fora = []
    for i, t in enumerate(a):
        fora.append((.50 + np.cos(t) * .490, .665 + np.sin(t) * .515))
        if i < 6: q = (t + a[i + 1]) / 2; fora += [(.50 + np.cos(q - .09) * .375, .665 + np.sin(q - .09) * .395), (.50 + np.cos(q + .09) * .375, .665 + np.sin(q + .09) * .395)]
    P = np.array([(.98, .0), (.98, .13), (.86, .13), (.86, .26)] + fora + [(.14, .26), (.14, .13), (.02, .13), (.02, .0)][0:]); m = K.mask(P); F.z[:] = 0; K.poe(m, REB, .0, .030, .035, 0); S = mo.espiral(.50, .665, .255, .040, -.42 * np.pi, 1.6); q = K.poe([(S, [.085, .075, .055, .030])], '#b4553c', .030, .004, .02, .008); F.z -= q * .060
    d = nd.distance_transform_edt(m > .5) / F.px; F.pinta(((d > .018) & (d < .062)).astype(np.float32), TURQ, .92, .75); K.poe(np.array([(.10, .025), (.90, .025), (.90, .105), (.10, .105)]), TURQ, .030, .012, .02, .006); acaba(F, 1.2, .5, .2); return _corta(F, m, 'ameia', 'ameia', 800, frente=.10, dupla=True, voxel=.014, borda=.02)


def faz_greca():
    """One turn of the great stepped fret that crowns the walls: a real stair of stucco, standing a hand out of its red ground."""
    w, h = 1.05, .83; F = fundo_(w, h, 420, 332, 52, REB); q = np.array([(0, 0), (1, 0), (1, .19), (.74, .19), (.74, .37), (.53, .37), (.53, .55), (.32, .55), (.32, .80), (.84, .80), (.84, .56), (.66, .56), (.66, .38), (1.0, .38), (1.0, 1.0), (.13, 1.0), (.13, .37), (0, .37)]) * [w * .93, h * .94] + [w * .035, h * .03]; K = Cod(F); m = K.mask(q); K.poe(m, REB, 0, .010, .02, 0)
    d = nd.distance_transform_edt(m > .5) / F.px; b = ((d > .022) & (d < .034)).astype(np.float32); F.pinta(b, TURQ, .9, .7); F.z -= b * .004; acaba(F, 1., .5, .2)
    P = q - [w / 2, 0]; E = .115; V, N, U, T = [], [], [], []; x0, y0, x1, y1 = uvde('greca'); uv = lambda p: [x0 + np.clip((p[0] + w / 2) / w, .01, .99) * (x1 - x0), y0 + np.clip(p[1] / h, .01, .99) * (y1 - y0)]; ce = P.mean(0)
    xs, ys = np.unique(P[:, 0]), np.unique(P[:, 1]); den = lambda x, y: sum(((a[1] > y) != (b[1] > y)) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, np.roll(P, -1, 0))) % 2; s = 1 if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() > 0 else -1
    for y0_, y1_ in zip(ys[:-1], ys[1:]):  # (its face: in every course of heights, the runs of cells within)
        j = 0
        while j < len(xs) - 1:
            if not den((xs[j] + xs[j + 1]) / 2, (y0_ + y1_) / 2): j += 1; continue
            k = j
            while k < len(xs) - 1 and den((xs[k] + xs[k + 1]) / 2, (y0_ + y1_) / 2): k += 1
            i = len(V); c = [(xs[j], y0_), (xs[k], y0_), (xs[k], y1_), (xs[j], y1_)]; V += [[*q, E] for q in c]; N += [[0, 0, 1]] * 4; U += [uv(q) for q in c]; T += [[i, i + 1, i + 2], [i, i + 2, i + 3]]; j = k
    for a, b in zip(P, np.roll(P, -1, 0)):
        d = (b - a) / np.hypot(*(b - a)); n = [d[1] * s, -d[0] * s, 0]; i = len(V); dn = -np.array(n[:2]) * .012; V += [[*a, 0], [*b, 0], [*b, E], [*a, E]]; N += [n] * 4; U += [uv(a + dn), uv(b + dn), uv(b + dn * 1.7), uv(a + dn * 1.7)]; T += [[i, i + 1, i + 2], [i, i + 2, i + 3]] if s > 0 else [[i, i + 2, i + 1], [i, i + 3, i + 2]]
    M = tuple(np.array(z) for z in (V, N, U, T)); return dict(mapa=mapas(F, .008), modelos={'greca-coroa': [M]})


def faz_disco():
    F = fundo_(1.40, 1.40, 256, 256, 53); K = Cod(F); a = np.linspace(0, 6.2832, 64, endpoint=False); C = np.stack([np.cos(a), np.sin(a)], 1); m = K.mask(C * .69 + .70)
    for i in range(20): t = i * np.pi / 10; d = np.array([np.cos(t), np.sin(t)]); K.pena([d * .42 + .7, d * .56 + .7, d * .685 + .7], .20, (VERDE, '#2a8f63')[i % 2], .010, .014, OCRE, .78)
    for r, c, n, au in ((.52, BRANCO, .030, 0), (.485, VERM, .036, 0), (.375, BRANCO, .046, 0), (.345, TURQ, .050, 0), (.20, OURO, .060, 1), (.165, VERM, .066, 0)): K.poe(C * r + .7, c, n, .016, .03, .010, bool(au))
    for i in range(12): t = i * np.pi / 6; K.disco(.7 + np.cos(t) * .43, .7 + np.sin(t) * .43, .034, [(1, BRANCO)], .046, .010)
    K.disco(.7, .7, .075, [(1, OURO)], .072, .02, (0,)); acaba(F, 1.7); A = recorte(F, m, uvde('disco'), tri=1000, frente=.012, atras=.0, voxel=.022, borda=.012); return dict(mapa=mapas(F, .012), modelos={'disco-fora': [A, longe(A, 120)]})


def faz_estandarte():
    """The banner of plumes: the fan over its jewel, the long cloth with the serpent's sign, its fringe of plumes. Its foot is at 0; the pole passes behind."""
    F = fundo_(1.0, 4.4737, 228, 1020, 54, VERM); K = Cod(F); K.acc = tudo = np.zeros(F.z.shape, np.float32)
    for i, a in enumerate(np.linspace(-.05, np.pi + .05, 15)): L = .70 + .10 * np.sin(a); o = np.array([.5, 3.42]); d = np.array([np.cos(a), np.sin(a)]); L = min(L * 1.18, .485 / max(abs(d[0]), .01)) if abs(d[0]) > .55 else L * 1.18; K.pena([o + d * .1, o + d * L * .6, o + d * L + [0, -.05 * abs(d[0])]], .165, (VERDE, '#2a8f63')[i % 2], .010 + .001 * (i % 3), .014, '#123f33', .9)
    for i, a in enumerate(np.linspace(-.05, np.pi + .05, 13)): o = np.array([.5, 3.42]); d = np.array([np.cos(a), np.sin(a)]); K.pena([o + d * .12, o + d * .28, o + d * .43], .12, VERM, .024, .012, OCRE, .74)
    for i, x in enumerate(np.linspace(.18, .82, 9)): K.pena([(x, 1.02), (x, .62), (x + .01, .10 + .10 * abs(x - .5))], .092, (VERDE, TURQ)[i % 2], .006, .014, VERM, .84)
    K.poe(np.array([(.13, .95), (.87, .95), (.87, 3.22), (.13, 3.22)]), VERM, .010, .012, .05); K.poe(np.array([(.17, 1.02), (.83, 1.02), (.83, 3.14), (.17, 3.14)]), BRANCO, .018, .004, .02, .005); K.poe(np.array([(.20, 1.06), (.80, 1.06), (.80, 3.10), (.20, 3.10)]), VERM, .022, .004, .02, .005)
    grecas(K, .20, .80, 1.06, 1.32, 2, TURQ, '#6e1f17', .024, .010); grecas(K, .20, .80, 2.84, 3.10, 2, TURQ, '#6e1f17', .024, .010); P = cur([(.42, 1.42), (.64, 1.56), (.60, 1.84), (.36, 2.02), (.32, 2.28), (.42, 2.44)], 12); corpo_cobra(K, P, .155, .026); cabeca_cobra(K.em(.40, 2.46, .10, .40), .05); K.flor(.33, 1.62, .07, ROSA, .026, 0, BRANCO); K.flor(.66, 2.10, .075, OCRE, .026, .3, BRANCO)
    K.poe(np.array([(.06, 3.18), (.94, 3.18), (.94, 3.27), (.06, 3.27)]), OURO, .030, .030, .04, .006, True); [K.disco(x, 3.225, .062, [(1, OURO), (.5, TURQ)], .040, .020, (0,)) for x in (.07, .93)]; K.disco(.5, 3.42, .20, [(1, OURO), (.86, TURQ), (.62, BRANCO), (.50, VERM), (.24, OURO)], .040, .014, (0, 4)); acaba(F, 1.2, .4, .1); A = recorte(F, tudo, uvde('estandarte'), tri=1900, frente=.012, dupla=True, voxel=.016, borda=.014); return dict(mapa=mapas(F, .008), modelos={'estandarte': [A, longe(A, 520)]})


# ------------------------------ the running bands: 4 m that repeat, 512 points a metre ------------------------------
FAIXAS = dict(discos=.42, grega=.40, cobra=.34, plumas=.34, contas=.10, cordao=.10, listra=.20)
def faz_faixas():
    L = 4.0; W_, H_ = (1024, 512) if RASC else (2048, 1024); F = Folha(L, 2.0, W_ / L, 2, em_x=True, W=W_, H=H_, seed=61, cor=FUNDO, asp=.76); K = Cod(F); K.n1 = ruido(F.ny, F.nx, .09 * F.px, 71, 4); y = 2.0 - .006; tr = {}; volta = lambda x: (x, x - L, x + L)
    def abre(n): nonlocal y; h = FAIXAS[n]; y -= h; tr[n] = (y / 2.0, (y + h) / 2.0, h); y0 = y; y -= .012; return y0, h
    R4 = lambda a, b: np.array([(-.1, a), (L + .1, a), (L + .1, b), (-.1, b)])
    y0, h = abre('discos'); K.poe(R4(y0 - .004, y0 + h + .004), FUNDO, 0, .002, .01, 0)
    for a, b, c in ((0, .055, REB), (.055, .080, TURQ), (h - .080, h - .055, TURQ), (h - .055, h, REB)): K.poe(R4(y0 + a, y0 + b), c, .016, .012, .012, .004)
    for i in range(12): K.disco((i + .5) * L / 12, y0 + h / 2, .128, [(1, REB), (.80, TURQ), (.58, REB), (.44, OCRE), (.20, VERM)], .006, .014)
    for i in range(12):
        for x in volta(i * L / 12): K.poe([(np.array([(x, y0 + .10), (x, y0 + h - .10)]), .040)], OCRE, .004, .012, .02, .005)
    y0, h = abre('grega'); K.poe(R4(y0 - .004, y0 + h + .004), FUNDO, 0, .002, .01, 0); grecas(K, 0, L, y0 + .035, y0 + h - .035, 8, REB, VERM, .0, .022)
    for a, b in ((0, .030), (h - .030, h)): K.poe(R4(y0 + a, y0 + b), OCRE, .012, .010, .010, .004)
    y0, h = abre('cobra'); K.poe(R4(y0 - .004, y0 + h + .004), VERM, 0, .002, .01, 0)
    for a, b in ((0, .030), (h - .030, h)): K.poe(R4(y0 + a, y0 + b), REB, .012, .010, .010, .004)
    x = np.linspace(-.5, L + .5, 400); corpo_cobra(K, np.stack([x, y0 + h * .44 + .022 * np.sin(x * 2 * np.pi)], 1), .125, .004)
    y0, h = abre('plumas'); K.poe(R4(y0 - .004, y0 + h + .004), FUNDO, 0, .002, .01, 0)
    for i in range(41): x = i * .1; K.pena([(x, y0 + h - .06), (x, y0 + h * .4), (x, y0 + .015)], .104, (VERDE, '#2a8f63')[i % 2], .006 + .003 * (i % 2), .014, (VERM, OCRE)[i % 2], .74)
    K.poe(R4(y0 + h - .085, y0 + h), REB, .020, .012, .012, .005); [K.disco(x, y0 + h - .042, .026, [(1, VERM), (.45, OCRE)], .030, .008) for i in range(33) for x in [i * .125]]
    y0, h = abre('contas'); K.poe(R4(y0 - .004, y0 + h + .004), TURQ, 0, .002, .01, 0); [K.disco(x, y0 + h / 2, .038, [(1, REB), (.45, VERM)], .004, .014) for i in range(41) for x in [i * .1]]
    y0, h = abre('cordao'); K.poe(R4(y0 - .004, y0 + h + .004), VERM, 0, .002, .01, 0); [K.poe([(cur([(i * .08 - .05, y0 + .016), (i * .08, y0 + h / 2), (i * .08 + .05, y0 + h - .016)], 5), [.02, .05, .02])], OCRE if i % 2 else REB, .004, .018, .02, .004) for i in range(-1, 52)]
    y0, h = abre('listra'); [K.poe(R4(y0 + a * h, y0 + b * h), c, .002, .006, .012, .003) for a, b, c in ((-.02, .24, REB), (.24, .42, TURQ), (.42, .82, VERM), (.82, 1.02, REB))]
    acaba(F, 1.5, .55, .22); return dict(mapa=mapas(F, .004), trims=tr)


def faz_reboco():
    """Stucco rubbed with a stone: near white, to be tinted; the hand's strokes, hair cracks, a few places where it was mended."""
    n = 256 if RASC else 512; F = Folha(2., 2., n / 2., 2, em_x=True, em_y=True, W=n, H=n, seed=81, cor='#efe8da', asp=.60); a, b, c = ruido(F.ny, F.nx, 90, 1, 4), ruido(F.ny, F.nx, 16, 2, 4), ruido(F.ny, F.nx, 4, 3, 2); F.z += a * .0030 + b * .0009 + c * .0002; r = np.abs(ruido(F.ny, F.nx, 60, 9, 4)); q = np.clip(1 - r / .012, 0, 1) * np.clip(ruido(F.ny, F.nx, 90, 12, 3) * 2, 0, 1); F.z -= q * .0010; F.c *= (1 + a * .16 + b * .07 - q * .22)[..., None]; F.r += b * .10; F.gasta('#a08a6a', .30, .15); return dict(mapa=F.assa())


def faz_pedra():
    """The talud's skin: small dark stones set in the mortar, the row not quite level."""
    n = 256 if RASC else 512; F = Folha(2., 2., n / 2., 2, em_x=True, em_y=True, W=n, H=n, seed=82, cor='#d2c6b0', asp=.84); g = np.random.default_rng(6); Y, X = np.mgrid[0:F.ny, 0:F.nx].astype(float); D = np.full(F.z.shape, 9.); I = np.zeros(F.z.shape); fl = 8
    P = [((i + .5 * (j % 2) + g.uniform(-.13, .13)) / fl % 1, (j + .5 + g.uniform(-.10, .10)) / fl) for j in range(fl) for i in range(fl)]; d1 = np.full(F.z.shape, 9.)
    for k, (x, y) in enumerate(P):
        dx = np.abs(X / F.nx - x); dx = np.minimum(dx, 1 - dx) * .86; dy = np.abs(Y / F.ny - y); dy = np.minimum(dy, 1 - dy); d = (dx ** 3 + dy ** 3) ** (1 / 3); m = d < D; d1 = np.where(m, D, np.minimum(d1, d)); I = np.where(m, k, I); D = np.where(m, d, D)
    j = np.clip((d1 - D) * 2.0 / .034, 0, 1) ** .5; F.z += j * .034 + ruido(F.ny, F.nx, 10, 5, 4) * .004 * j; tom = g.uniform(.62, 1.15, len(P))[I.astype(int)]; q = g.uniform(0, 1, len(P))[I.astype(int)]; pe = lin(hexa('#b9ac9c')) * tom[..., None] * (1 + ruido(F.ny, F.nx, 14, 7, 4) * .30)[..., None]; pe = np.where((q > .90)[..., None], lin(hexa('#a5705c')) * tom[..., None], pe); k = np.clip((j - .35) * 4, 0, 1)[..., None]; F.c = F.c * (1 - k) + pe * k; F.gasta('#7d6c5a', .35, .2); return dict(mapa=F.assa())


# ------------------------------ in the round: the serpent's head at the foot of the flight, the brazier ------------------------------
def liso_(prims, h):
    """The same clay by marching cubes: every edge between two faces and no more, or the thinning stops where three meet (L-2579)."""
    from skimage import measure
    b = [p.bbox() for p in prims if p.op == 'u']; lo = np.min([q[0] for q in b], 0) - 3 * h; hi = np.max([q[1] for q in b], 0) + 3 * h; g = [np.arange(a, c, h) for a, c in zip(lo, hi)]; X = np.stack(np.meshgrid(*g, indexing='ij'), -1); D = f.campo(prims, X.reshape(-1, 3)).reshape(X.shape[:3]); D = np.where(np.abs(D) < h * .02, h * .02, D)
    V, T, _, _ = measure.marching_cubes(D, 0.); P = V * h + lo; c = (P[T].mean(1) * np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])).sum(); return inteira(f.Malha(P, T if c > 0 else T[:, ::-1]))


def pinta_(m, lado, tri, dens_id, faz, gaiola=.03, claro=None, **k):
    from tinta import Tela
    import tinta as t
    leve = f.decima(m if claro is None else claro, tri, uv=True, angulo=60); pc = [f.Peca(dens_id, m, leve, gaiola=gaiola, id=1)]; dens = f.empacota(pc, lado, 4); nomes = tuple(q for q in m.A if q != 'x'); T = Tela(f.grava(pc, lado, nomes, ao=14, ao_longe=1.0, ao_perto=.06), dens if np.isscalar(dens) else 300); g = t.ruido(T.P, .05, 3, 3); T.poe((lin(hexa(REB)) * (1 + (g[..., None] - .5) * .25), .66, 0., (g - .5) * .003)); faz(T, t); T.suja('#3a281c', .75, .12, longe=.45); T.gasta(.45, 1.25); a, n, o = T.fim(); return dict(mapa=[a, n, o], lods=f.lods(pc, None, .16), visto=1)


def inteira(m):
    """The clay without its crumbs: the pieces smaller than a fiftieth of it fall."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    F = np.asarray(m.F); n = len(m.V); a = np.repeat(F[:, :1], F.shape[1] - 1, 1).ravel(); b = F[:, 1:].ravel(); k = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), False)[1]; q = np.bincount(k); bom = q[k] > n / 50; print('  crumbs', int((~bom).sum()), 'of', n, flush=True); return f.enxuga(f.Malha(m.V, F[bom[F[:, 0]]]))


def terra(T, t, cor, m, asp=.70, falha=.55, s=0):
    """Earth paint over stucco: it wears to the white where hands and rain reach it."""
    n = t.ruido(T.P, .04, 11 + s, 4); T.poe((lin(hexa(cor)) * (1 + (t.ruido(T.P, .12, 4 + s, 3)[..., None] - .5) * .45), asp, 0., 0.), m * (1 - falha * .8 * t.passo(.66, .86, n)))


def faz_cabeca():
    """The serpent's head at the foot of the balustrade: the jaws open on the way, the brows that curl, the fangs, the split tongue, the ruff of plumes. 1.20 wide, 1.60 high, 1.75 long; its back (z 0) in the balustrade, +z forward."""
    import ver as w
    from forma import Ellipsoid, RoundCone, RBox, Tubo, u, tira, rot_x, rot_z
    E = lambda c, r, k=.05, R=None: u(Ellipsoid(c, r, R), k); C = lambda a, b, ra, rb, k=.03, **q: u(RoundCone(a, b, ra, rb, **q), k); X = lambda c, h, r=.02, k=0., R=None: u(RBox(c, h, r, R), k); T_ = lambda p, r, k=.01, **q: u(Tubo(p, r, **q), k)
    base = [X((0, .06, .80), (.46, .045, .74), .015)]
    crista = [E((0, .93, .52), (.29, .22, .34), .05), C((0, .93, .62), (0, .925, 1.24), .255, .215, .08, flat=((0, 1, 0), .74)), E((0, .97, 1.32), (.215, .125, .15), .07)]  # (the skull, the muzzle that rises to the nostrils)
    queixo = [C((0, .36, .46), (0, .290, 1.16), .235, .165, .06, flat=((0, 1, 0), .66)), E((0, .275, 1.24), (.175, .085, .13), .05)]
    nuca = [E((0, .66, .34), (.27, .40, .24), .08)]
    boca = [tira(RBox((0, .585, 1.00), (.50, .070, .56), .03, rot_x(-.12)), .05), tira(Ellipsoid((0, .60, .86), (.215, .19, .46)), .04)]
    labio = [T_([(-.27, .665, .50), (-.285, .735, .84), (-.225, .790, 1.20), (-.10, .815, 1.41), (.10, .815, 1.41), (.225, .790, 1.20), (.285, .735, .84), (.27, .665, .50)], [.034, .042, .044, .044, .044, .044, .042, .034], .012), T_([(-.265, .505, .50), (-.265, .455, .84), (-.200, .400, 1.16), (-.09, .372, 1.33), (.09, .372, 1.33), (.200, .400, 1.16), (.265, .455, .84), (.265, .505, .50)], [.032, .038, .040, .040, .040, .040, .038, .032], .012)]
    nariz = [T_([(0, 1.02, 1.26), (0, 1.13, 1.42), (0, 1.26, 1.45), (0, 1.35, 1.35), (0, 1.31, 1.25), (0, 1.25, 1.27)], [.105, .076, .062, .052, .042, .032], .03, achata=((1, 0, 0), 1.25))]; ouro, olho, pup, sobr, penas, penas2, dente = [], [], [], [], [], [], []
    for s in (-1, 1):
        nariz.append(E((s * .115, 1.00, 1.425), (.072, .062, .060), .03)); boca.append(tira(Ellipsoid((s * .125, .995, 1.480), (.032, .028, .045)), .012))
        olho.append(E((s * .268, .985, .80), (.082, .115, .120), .010)); pup.append(E((s * .325, .975, .830), (.040, .058, .062), .004)); sobr.append(T_([(s * .285, .985 + np.sin(a) * .140, .80 + np.cos(a) * .150) for a in np.linspace(np.pi * 1.02, np.pi * 1.98, 9)], [.022] * 9, .008))
        esp = mo.espiral(.50, 1.235, .150, .035, -.55, 1.35)[::4]; sobr.append(T_([(s * .20, 1.045, 1.16), (s * .275, 1.105, 1.02), (s * .315, 1.150, .84)] + [(s * (.325 + .003 * i), y, z) for i, (z, y) in enumerate(esp)], [.038, .062, .076] + list(np.linspace(.070, .030, len(esp))), .012))
        for z, h, r in ((1.24, .30, .050), (1.05, .15, .042), (.90, .145, .040), (.76, .13, .036)): x = s * np.interp(z, [.76, 1.24], [.268, .200]); y = np.interp(z, [.76, 1.24], [.725, .790]); dente.append(T_([(x, y + .02, z), (x * 1.02, y - h * .55, z + .015), (x * .98, y - h, z - (.075 if h > .2 else .015))], [r, r * .72, .010], .004))
        for z, h, r in ((1.17, .19, .040), (.98, .11, .034), (.83, .10, .032)): x = s * np.interp(z, [.76, 1.24], [.250, .175]); y = np.interp(z, [.76, 1.24], [.470, .390]); dente.append(T_([(x, y - .02, z), (x, y + h * .6, z), (x * .98, y + h, z - .02)], [r, r * .7, .010], .004))
        for x in (.045, .125): dente.append(C((s * x, .80, 1.405 - x * .2), (s * x, .690, 1.385 - x * .2), .036, .016, .004))
        ouro.append(u(CS_Torus((s * .305, .63, .42), .092, .030, rot_z(np.pi / 2)), .004)); pup.append(E((s * .300, .63, .42), (.036, .055, .055), .004))
        for j, (n, r0, r1, z0, z1, w0, L_) in enumerate(((9, .27, .72, .30, .00, .088, penas), (8, .24, .53, .40, .22, .072, penas2))):  # (the ruff: two rows of plumes that open like a flower behind the jaws)
            for i in range(n):
                a = -1.02 + (i + (.5 if j else 0)) * (np.pi / 2 + 1.02) / (n - (1 if j == 0 else .5)); d = np.array([np.cos(a), np.sin(a)]); ex = .80 if j == 0 else .84
                if j == 0 and i == n - 1 and s > 0: continue
                R = lambda r, z: (s * d[0] * r * ex, max(.12, .68 + d[1] * r * 1.20), z); L_.append(T_([R(r0, z0), R(r0 + (r1 - r0) * .35, z0 - .02), R(r0 + (r1 - r0) * .75, (z0 + z1) / 2), R(r1, z1)], [w0 * .55, w0 * .90, w0, w0 * .50], .006, achata=((s * d[0] * .5, d[1] * .5, .85), .34)))
    lingua = [T_([(s * .02, .50, .80), (s * .035, .515, 1.20), (s * .05, .500, 1.44), (s * .075, .40, 1.61), (s * .10, .24, 1.66), (s * .15, .135, 1.70)], [.050, .054, .050, .044, .038, .020], .02, achata=((0, 1, 0), .6)) for s in (-1, 1)]
    cam = [X((0, .60, .00), (.34, .48, .14), .04, .04)]
    tudo = base + cam + nuca + crista + queixo + nariz + boca + penas + penas2 + labio + sobr + olho + pup + dente + lingua + ouro; m = inteira(f.barro(tudo, .026 if RASC else .013)); V = m.V; pe = lambda q, r=.012: f.perto(q, V, r)
    m.marca(verde=pe(crista + queixo + nariz + nuca + cam, .02), labio=pe(labio), sobr=pe(sobr), olho=pe(olho), pup=pe(pup, .008), dente=pe(dente), lingua=pe(lingua), pena=pe(penas), pena2=pe(penas2), ouro=pe(ouro, .008), base=pe(base)); r = np.hypot(V[:, 0] / .80, (V[:, 1] - .68) / 1.2); m.marca(ponta=t_(.555, .575, r), ponta2=t_(.42, .435, r))
    if '--argila' in sys.argv: w.argila(os.path.join(DIR, 'cabeca-argila.png'), m, vistas=((0, 8, 1), (35, 14, 1), (90, 5, 1), (20, 45, 1)), lado=460, colunas=2); return None
    def faz(T, t):
        fora_ = np.maximum.reduce([T[k] for k in ('labio', 'sobr', 'olho', 'pup', 'dente', 'lingua', 'pena', 'pena2', 'ouro', 'base')]); bo = (1 - np.maximum(fora_, T['verde'])); terra(T, t, '#7d1d16', bo, .78, .1); P = T.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
        # (its scales, laid like tiles from the brow to the snout: drawn in the paint, a hair deep; each its own shade)
        e_ = .078; lin_ = z / e_; fl = np.floor(lin_); c_ = (np.arctan2(np.abs(x), np.abs(y - .62) + .06) * .30 + .02) / e_ * 1.15 + fl % 2 * .5; dx, dz = c_ % 1 - .5, lin_ % 1; d = np.sqrt((dx * 1.0) ** 2 + np.maximum(dz - .45, 0) ** 2 * 1.2 + np.maximum(.45 - dz, 0) ** 2 * .1); esc = t.passo(.52, .36, d); sh = (np.sin(fl * 12.9 + np.floor(c_) * 78.2) * 43758.5) % 1; ve = np.clip(T['verde'] - fora_, 0, 1) * t.passo(.16, .22, z)
        tom_ = lin(hexa('#1f7f74')) * (.62 + .55 * sh[..., None]) + lin(hexa(VERDE)) * .22 * (sh[..., None] > .7); terra(T, t, '#176058', T['verde'], .74, .25); T.poe((tom_ * (.42 + .72 * esc[..., None]), .66 + .12 * (sh - .5), 0., esc * .006), ve * .96)
        terra(T, t, OCRE, T['labio'], .70, .35, 1); terra(T, t, VERM, T['sobr'], .70, .30, 2); T.poe((lin(hexa('#efe3c8')) * (.86 + .25 * t.ruido(P, .03, 9, 3)[..., None]), .58, 0., 0.), np.maximum(T['olho'], T['dente'])); terra(T, t, PRETO, T['pup'], .5, .0); terra(T, t, '#b23a2a', T['lingua'], .62, .3, 3)
        barba = (np.sin((np.hypot(x / .8, (y - .68) / 1.2) - np.abs(np.sin(np.arctan2(y - .68, np.abs(x)) * 14.6)) * .02) * 300) * .5 + .5); pena = np.maximum(T['pena'], T['pena2']); terra(T, t, VERDE, T['pena'], .74, .3, 4); terra(T, t, '#e6d8b8', T['pena2'], .74, .3, 5); terra(T, t, VERM, T['pena'] * T['ponta'], .74, .3, 6); terra(T, t, OCRE, T['pena2'] * T['ponta2'], .74, .3, 7); T.poe((T.cor * (.74 + .30 * barba[..., None]), .76, 0., barba * .0025), pena * .9)
        terra(T, t, OCRE, T['ouro'], .62, .2, 7); terra(T, t, PEDRA, T['base'], .84, .1)
    d = pinta_(m, 512 if RASC else 1024, 4700, 'cabeca', faz, claro=liso_(tudo, .026 if RASC else .016)); w.folha(os.path.join(DIR, 'cabeca.png'), d['lods'][0], *d['mapa'], vistas=((0, 8, 1), (35, 14, 1), (90, 5, 1), (20, 45, 1)), lado=480, colunas=2, legenda='cabeca'); return d


def CS_Torus(c, R0, r, R): import corpo_sdf as CS; return CS.Torus(c, R0, r, R)
def t_(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def faz_braseiro():
    """The brazier of stone: two cups foot to foot, studded, a rosette of folded paper at its waist, black drops on it, its bowl full of ash. 1.25 high, its rim 1.0 across."""
    import ver as w
    from forma import Ellipsoid, RBox, Tubo, u, tira, rot_z, rot_y
    n = 48; pf = np.array([(.0, 0), (.44, 0), (.44, .10), (.40, .13), (.34, .40), (.265, .56), (.265, .68), (.33, .80), (.44, 1.00), (.50, 1.04), (.50, 1.22), (.42, 1.25), (.36, 1.13), (0, 1.09)])
    import corpo_sdf as CS
    def sd(P):
        r = np.hypot(P[:, 0], P[:, 2]); q = np.stack([r, P[:, 1]], 1); d = np.full(len(q), 1e3); ins = np.zeros(len(q), bool)
        for a, b in zip(pf, np.roll(pf, -1, 0)):
            e = b - a; k = np.clip(((q - a) @ e) / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, np.hypot(*(q - a - k[:, None] * e).T)); c = (a[1] > q[:, 1]) != (b[1] > q[:, 1]); ins ^= c & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] if b[1] != a[1] else 1e-12) + a[0])
        return np.where(ins, -d, d) - .004
    corpo = [u(CS.Custom(sd, ((-.52, -.02, -.52), (.52, 1.28, .52))))]; bot = [u(Ellipsoid((np.sin(a) * R, y, np.cos(a) * R), (r, r, r)), .006) for y, R, r, k, o in ((.235, .378, .040, 18, 0), (.90, .385, .040, 18, .5), (1.13, .50, .034, 24, 0)) for i in range(k) for a in [(i + o) * 2 * np.pi / k]]
    # (the rosette of folded paper that is tied to what belongs to the rain: pleats round a knob, two pleated ends hanging)
    laco = [u(CS.Torus((0, .62, 0), .262, .030, sy=1.7), .006)]
    for g in (0, np.pi):
        M = lambda x, y, z: (np.cos(g) * x + np.sin(g) * z, y, -np.sin(g) * x + np.cos(g) * z); n_ = 18; d_ = lambda x, y, z: np.array(M(x, y, z)) - np.array(M(0, 0, 0))
        for i in range(n_): a = 2 * np.pi * i / n_; c, s_ = np.cos(a), np.sin(a); laco.append(u(Tubo([M(c * .045, .64 + s_ * .045, .345), M(c * .13, .64 + s_ * .13, .350 + .010 * (i % 2)), M(c * .215, .64 + s_ * .215, .362 + .016 * (i % 2))], [.014, .024, .034]), .003))
        for s_ in (-1, 1): laco += [u(Tubo([M(s_ * (.030 + .030 * k), .46, .352 + .012 * (k % 2)), M(s_ * (.050 + .038 * k), .30, .385 + .012 * (k % 2)), M(s_ * (.062 + .044 * k), .17, .415 + .012 * (k % 2))], [.018, .021, .024]), .003) for k in range(3)]
        laco.append(u(Ellipsoid(M(0, .64, .362), (.062, .062, .036)), .004))
    m = inteira(f.barro(corpo + bot + laco, .022 if RASC else .012)); V = m.V; r = np.hypot(V[:, 0], V[:, 2]); m.marca(bot=f.perto(bot, V, .012), laco=f.perto(laco, V, .012), cinza=(t_(1.06, 1.08, V[:, 1]) * (1 - t_(.37, .40, r))), aro=t_(1.02, 1.03, V[:, 1]) * t_(.40, .42, r), pe=1 - t_(.115, .125, V[:, 1]))
    def faz(T, t):
        g = t.ruido(T.P, .012, 5, 3); T.poe((lin(hexa('#8d7a68')) * (1 + (g[..., None] - .5) * .5), .82, 0., g * .001)); terra(T, t, VERM, np.maximum(T['aro'], T['pe']), .80, .9, 1); terra(T, t, OCRE, T['bot'], .78, .8, 2); gota = t.passo(.68, .72, t.ruido(T.P, .026, 21, 2)); terra(T, t, REB, T['laco'], .84, .25, 3); terra(T, t, '#2b2622', T['laco'] * gota, .80, .3, 4); c = t.ruido(T.P, .03, 8, 3); T.poe((lin(hexa('#2a2522')) * (.6 + c[..., None] * 1.3), .95, 0., c * .01), T['cinza']); T.poe((lin(hexa('#1d1815')), .9, 0., 0.), t.passo(1.10, 1.25, T.P[..., 1]) * t.passo(.50, .40, np.hypot(T.P[..., 0], T.P[..., 2])) * .7)
    d = pinta_(m, 256 if RASC else 512, 2000, 'braseiro', faz, .02, claro=liso_(corpo + bot + laco, .022 if RASC else .014)); w.folha(os.path.join(DIR, 'braseiro.png'), d['lods'][0], *d['mapa'], vistas=((0, 8, 1), (90, 25, 1)), lado=460, legenda='braseiro'); return d


FAZ = dict(aguia=lambda: faz_guerreiro('aguia'), onca=lambda: faz_guerreiro('onca'), serpente=faz_serpente, sol=faz_sol, pilar=lambda: faz_pilar(0), pilar2=lambda: faz_pilar(1), porta=faz_porta, ameia=faz_ameia, greca=faz_greca, disco=faz_disco, estandarte=faz_estandarte, faixas=faz_faixas, reboco=faz_reboco, pedra=faz_pedra, cabeca=faz_cabeca, braseiro=faz_braseiro)


def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ if os.path.exists(os.path.join(DIR, k + '.pkl'))}; A = np.zeros((H, W, 3), np.float32) + .4; N = np.zeros((H, W, 3), np.float32) + [0, 0, 1]; O = np.zeros((H, W, 3), np.float32) + [1, .7, 0]
    for k in LUG:
        if k in d: x, y, w, h = LUG[k]; g = np.s_[y:y + h, x:x + w]; A[g], N[g], O[g] = d[k]['mapa']
    P.tex('fora', *leves(A, N, O, .8, 1.6), heroi=True, leve=True, q=dict(a=30, n=14, o=28))
    for k in LUG:
        for n, l in d.get(k, {}).get('modelos', {}).items(): P.modelo(n, 'fora', l)
    for k, w, h in (('aguia', 1.72, 2.9), ('onca', 1.72, 2.9), ('serpente', 4.4, 1.96), ('pilar', .85, 2.9), ('pilar2', .85, 2.9)): P.mural(k + '-fora', 'fora', uvde(k), (w, h))  # (from afar, the same pictures flat)
    if 'faixas' in d:
        P.tex('faixa-fora', *leves(*d['faixas']['mapa'], .8, 1.6), heroi=True, leve=True, q=dict(a=38, n=18, o=34))
        for n, (a, b, h) in d['faixas']['trims'].items(): P.trim(n + '-fora', 'faixa-fora', (a, b), h, 4.0)
    for n, m in (('reboco', (2., 2.)), ('pedra', (2., 2.))):
        if n in d: P.tex(n + '-fora', *leves(*d[n]['mapa']), leve=True, q=dict(a=50, n=26, o=32)); P.tile(n + '-fora', n + '-fora', m)
    for n, q in (('cabeca', 'cabeca-serpente'), ('braseiro', 'braseiro-fora')):
        if n in d: P.tex(q, *leves(*d[n]['mapa'], 1.0, 1.6), leve=True, q=dict(a=40, n=18, o=36)); P.modelo(q, q, d[n]['lods'])


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); leva = '--grava' in sys.argv or '--pesa' in sys.argv
    for nome in args or ([] if leva else list(FAZ)):
        t = time.time(); d = FAZ[nome]()
        if d is None: continue
        if not RASC: pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb'))
        print('%s: %.0f s' % (nome, time.time() - t), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True)
        if 'mapa' in d and not d.get('visto'): ver(d['mapa'], os.path.join(DIR, nome + '.png'))
    if leva: P = Pacote('asteca'); monta(P); P.grava(sufixo='-3', pasta=None if '--grava' in sys.argv else DIR)
