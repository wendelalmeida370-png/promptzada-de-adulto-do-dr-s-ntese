# nordico_talha: the Norse carvers' board — beasts drawn as ribbons that pass over and under one another, as a picture of height with
# its colours: what every carved thing of the forest halls takes (the posts, the throne, the prow, the portal, a painted board).
#   T = Talha(w, h, ppm, roda=True)            metres; points a metre; roda: the drawing closes on itself along x (a post)
#   T.fio(points, half-width, cor=…, enche=…)  a ribbon: its body's contour, what fills it; the crossings find themselves and alternate
#   T.forma(outline, …), T.voluta(x, y, r), T.cabeca(x, y, ang, k), T.pata(…)       a hip, a head, a paw, laid at a level of its own
#   c = T.campos()                             dict(h metres, r, g, b (linear) and pt: the paint, ouro: the metal, corpo: where a beast is)
#   le(c, x, y)                                 the same read at (x, y) metres from the lower left corner: (h, masks), for a relief of forma.py
# The Norse way of a line: it swells and thins, never runs even; a loop is an ellipse, never a circle; the ground shows in small dark
# lights. Levels: 0 passes under, 1 over, a head 1.3. Pure: the same call, the same board.
import math, os, sys
import numpy as np
from scipy import ndimage as nd, spatial
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.dirname(AQUI)) if p not in sys.path]
import forma as f
from tinta import lin
from cores import NORDICO as COR
TAU = 2 * math.pi
passo = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class Talha:
    def __init__(self, w, h, ppm=1000, roda=False, fundo=None, fundo_cor=COR['vermelho'], alto=.020, vao=.0028):
        """alto: the relief's whole height; vao: the dark line an upper ribbon leaves round itself; fundo(x, y) → the ground's own height."""
        self.w, self.h, self.ppm, self.roda, self.alto, self.vao = w, h, ppm, roda, alto, vao; self.n, self.m = int(round(h * ppm)), int(round(w * ppm)); s = (self.n, self.m)
        self.Z = np.full(s, -1., np.float32); self.H = np.zeros(s, np.float32); self.cor = np.broadcast_to(lin(fundo_cor), (*s, 3)).astype(np.float32).copy(); self.pt = np.ones(s, np.float32); self.ou = np.zeros(s, np.float32); self.fios, self.formas = [], []; self.recheio = None

    # ------------------------------ what is drawn ------------------------------
    def fio(self, pts, larg, cor=None, enche='perola', fecha=False, nivel=None, solto=False, liso=True):
        """A ribbon along pts, larg its half-width (a number, or one a point of any count, spread along it). cor: the paint of its inner field (None: bare
        wood). enche: 'perola' | 'risca' | 'escama' | 'veio' (a groove down the middle) | 'quilha' (a keel, bare). nivel: a level it keeps (else it weaves)."""
        P = f.suave(pts, 400, fecha) if liso else np.asarray(pts, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = max(12, int(L / .0016)); P = f.reparte(P, n); l = np.atleast_1d(np.asarray(larg, float)); l = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(l)), l); l = nd.gaussian_filter1d(l, max(1, n * .02), mode='nearest')
        self.fios.append(dict(P=P, l=l, cor=cor, enche=enche, nivel=nivel, solto=solto, L=L)); return self

    def forma(self, pts, cor=None, nivel=1.2, grosso=.011, ombro=.010, contorno=.0, sulcos=(), ouro=False, liso=True, campo=.008, gordo=1.):
        """A flat shape by its outline, a round shoulder at its rim; contorno: a line engraved that far inside it; sulcos: [(points, half-width, depth in 0..1)]."""
        self.formas.append(dict(P=f.suave(pts, 220, True) if liso else np.asarray(pts, float), cor=cor, nivel=nivel, grosso=grosso, ombro=ombro, contorno=contorno, sulcos=sulcos, ouro=ouro, campo=campo)); return self

    def voluta(self, x, y, r, gira=1, ang=0., cor=None, nivel=.9, voltas=1.5, ouro=False):
        """The spiral of a hip or a shoulder."""
        a = np.linspace(0, TAU, 40, endpoint=False); e, q = f.espiral(r * .86, voltas, .20, 90, gira); c, s = math.cos(ang), math.sin(ang); e = e @ np.array([[c, s], [-s, c]]) + [x, y]
        self.forma(np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1), cor, nivel, .013, r * .5, 0, [(e, np.interp(np.linspace(0, 1, 90), [0, 1], [r * .10, r * .07]), .6)]); return self.forma(np.stack([x + r * .20 * np.cos(a), y + r * .20 * np.sin(a)], 1), None, nivel + .1, .014, r * .18, ouro=ouro)

    def cabeca(self, x, y, ang=0., k=.2, vira=False, cor=COR['amarelo'], nivel=1.35, boca=.35, trave=True, lingua=True, ouro=True, orelha=True):
        """A beast's head in profile, k long from its nape (at x, y) to its nose, looking along ang; vira: its jaw on the other side."""
        c, s = math.cos(ang), math.sin(ang); R = lambda q: (np.asarray(q, float) * [1, -1 if vira else 1]) @ np.array([[c, s], [-s, c]]) * k + [x, y]; J = lambda q: (lambda p: np.stack([.36 + (p[:, 0] - .36) * math.cos(boca) + (p[:, 1] + .02) * math.sin(boca), -.02 - (p[:, 0] - .36) * math.sin(boca) + (p[:, 1] + .02) * math.cos(boca)], 1))(np.asarray(q, float))
        g = lambda *q: [(R(p), l * k, d) for p, l, d in q]
        if lingua: self.fio(R(J([(.44, -.06), (.66, -.03), (.90, -.10), (1.08, .02), (1.20, -.12), (1.12, -.22)])), np.array([.040, .036, .034, .036, .024, .004]) * k, COR['vermelho'], 'quilha', nivel=nivel - .15, solto=True)
        if orelha: self.fio(R([(.02, .10), (-.16, .24), (-.36, .24), (-.42, .10), (-.31, .05), (-.26, .13)]), np.array([.075, .080, .060, .045, .030, .012]) * k, cor, 'veio', nivel=nivel + .05, solto=True)
        self.forma(R(J([(.02, -.05), (.30, -.03), (.58, -.045), (.74, -.055), (.84, .015), (.94, .02), (.96, -.07), (.86, -.155), (.62, -.185), (.34, -.215), (.10, -.215), (-.04, -.15)])), None, nivel - .05, .011, .030 * k / .2 * .2 + .004, 0, g((J(f.suave([(.22, -.13), (.44, -.135), (.66, -.125), (.80, -.10)], 40)), .010, .5)))
        for a, h, sg in ((.80, .15, -1), (.68, .09, -1)): self.forma(R([(a - .03, .055), (a + .035, .055), (a + .012, .055 + sg * h)]), '#e8dcc0', nivel + .02, .012, .02 * k, liso=False)
        for a, h in ((.70, .10), (.58, .07)): self.forma(R(J([(a - .025, -.055), (a + .03, -.055), (a - .005, -.055 + h)])), '#e8dcc0', nivel + .02, .012, .02 * k, liso=False)
        cr = f.suave([(-.02, .115), (.10, .155), (.24, .20), (.40, .235), (.52, .17), (.70, .125), (.86, .125)], 60); fo = f.suave([(.90, .165), (.985, .175), (1.0, .11), (.93, .095), (.915, .135)], 30)
        self.forma(R([(-.07, -.10), (-.08, .06), (-.02, .175), (.14, .245), (.30, .30), (.43, .285), (.54, .215), (.70, .185), (.83, .215), (.95, .245), (1.055, .195), (1.06, .10), (.98, .035), (.84, .045), (.66, .035), (.50, .015), (.38, -.035), (.22, -.10), (.06, -.13)]), None, nivel, .014, .065 * k, 0, g((cr, np.interp(np.linspace(0, 1, 60), [0, .5, 1], [.006, .014, .006]), .55), (fo, .011, .7), (f.suave([(.40, -.015), (.56, .055), (.74, .075), (.88, .068)], 40), .009, .5), (f.suave([(.04, -.10), (.10, .0), (.06, .10)], 30), .012, .6)))
        ol = f.suave([(.20, .125), (.29, .185), (.40, .175), (.50, .115), (.38, .085), (.27, .085)], 60, True); self.forma(R(ol), cor, nivel + .1, .0155, .02 * k); a = np.linspace(0, TAU, 24, endpoint=False); self.forma(R(np.stack([.335 + .040 * np.cos(a), .132 + .040 * np.sin(a)], 1)), COR['preto'], nivel + .2, .018, .035 * k, ouro=False); return self

    def pata(self, x, y, ang, k=.05, vira=False, cor=None, nivel=1.05):
        """A paw of three long toes, gripping."""
        c, s = math.cos(ang), math.sin(ang); R = lambda q: (np.asarray(q, float) * [1, -1 if vira else 1]) @ np.array([[c, s], [-s, c]]) * k + [x, y]
        for i, (a, l) in enumerate(((.42, 1.5), (.02, 1.75), (-.42, 1.5))): self.fio(R([(-.15, a * .3), (.45, a * .75), (l * .72, a * 1.05), (l, a * 1.0 - .34), (l * .90, a - .62)]), np.array([.20, .235, .21, .15, .02]) * k, cor, 'quilha', nivel=nivel + .02 * i, solto=True)
        return self

    # ------------------------------ over and under ------------------------------
    def _trama(self):
        F = [q for q in self.fios if q['nivel'] is None]; X = []; w = self.w
        if F:
            A = np.concatenate([q['P'] for q in F]); fi = np.concatenate([np.full(len(q['P']), i) for i, q in enumerate(F)]); j = np.concatenate([np.arange(len(q['P'])) for q in F]); E = np.stack([np.cos(A[:, 0] / w * TAU) * w / TAU, np.sin(A[:, 0] / w * TAU) * w / TAU, A[:, 1]], 1) if self.roda else np.concatenate([A, 0 * A[:, :1]], 1)
            pr = spatial.cKDTree(E).query_pairs(.0026, output_type='ndarray'); pr = pr[(fi[pr[:, 0]] != fi[pr[:, 1]]) | (np.abs(j[pr[:, 0]] - j[pr[:, 1]]) > 14)]; d = np.linalg.norm(E[pr[:, 0]] - E[pr[:, 1]], axis=1); ok = []
            for p, q in pr[np.argsort(d, kind='stable')]:
                a, b, ja, jb = fi[p], fi[q], j[p], j[q]; r = int((F[a]['l'][ja] + F[b]['l'][jb]) / .0016 * .8) + 6
                if any((a == c[0] and b == c[2] and abs(ja - c[1]) < r and abs(jb - c[3]) < r) or (a == c[2] and b == c[0] and abs(ja - c[3]) < r and abs(jb - c[1]) < r) for c in ok): continue
                # (a true crossing: the second goes from one side of the first to the other)
                Pa, Pb = F[a]['P'], F[b]['P']; ta = Pa[min(ja + 3, len(Pa) - 1)] - Pa[max(ja - 3, 0)]; g = 5; q0, q1 = Pb[max(jb - g, 0)], Pb[min(jb + g, len(Pb) - 1)]; o = Pa[ja].copy()
                if self.roda: o[0] += round((Pb[jb][0] - o[0]) / w) * w
                l = [ta[0] * (z[1] - o[1]) - ta[1] * (z[0] - o[0]) for z in (q0, q1)]
                if l[0] * l[1] < 0: ok.append((a, ja, b, jb))
            X = ok
        V = [[] for _ in F]  # (the visits of each ribbon: (where, crossing, which side of it))
        for c, (a, ja, b, jb) in enumerate(X): V[a].append((ja, c, 0)); V[b].append((jb, c, 1))
        [v.sort() for v in V]; viz = [[] for _ in X]
        for v in V:
            for (j0, c0, s0), (j1, c1, s1) in zip(v[:-1], v[1:]): k = 1 if s0 == s1 else 0; viz[c0].append((c1, k)); viz[c1].append((c0, k))  # (alternate: the level at the next visit is the other one)
        cima = [None] * len(X)
        for c in range(len(X)):
            if cima[c] is not None: continue
            cima[c] = 0; fila = [c]
            while fila:
                q = fila.pop(0)
                for o, k in viz[q]:
                    if cima[o] is None: cima[o] = cima[q] ^ k; fila.append(o)
        for q, v in zip(F, V):
            n = len(q['P']); z = np.full(n, .5); js, zs = [], []
            for jj, c, s in v: js.append(jj); zs.append(1. if cima[c] == s else 0.)
            if js:
                x = np.arange(n); js2 = np.array([-1e6] + js + [1e6]); zs2 = np.array([zs[0]] + zs + [zs[-1]]); i = np.clip(np.searchsorted(js2, x) - 1, 0, len(js2) - 2); t = (x - js2[i]) / np.maximum(js2[i + 1] - js2[i], 1); z = zs2[i] + (zs2[i + 1] - zs2[i]) * passo(.25, .75, t)
            q['z'] = z; q['cruz'] = js
        for q in self.fios:
            if q['nivel'] is not None: q['z'] = np.full(len(q['P']), float(q['nivel'])); q['cruz'] = []
        self.X = X; return self

    # ------------------------------ the picture ------------------------------
    def _janela(self, lo, hi):
        p = self.ppm; x0, x1 = int(math.floor(lo[0] * p)), int(math.ceil(hi[0] * p)) + 1; y0, y1 = max(0, int(math.floor(lo[1] * p))), min(self.n, int(math.ceil(hi[1] * p)) + 1)
        if not self.roda: x0, x1 = max(0, x0), min(self.m, x1)
        if x1 <= x0 or y1 <= y0: return None
        x, y = np.arange(x0, x1), np.arange(y0, y1); X, Y = np.meshgrid((x + .5) / p, (y + .5) / p); return X, Y, np.ix_(self.n - 1 - y, x % self.m)

    def _poe(self, I, zb, h, dentro, cor, pt, ou, gap):
        """One thing laid where its level is the highest; round it, a line cut (gap) in what is under."""
        Z = self.Z[I]; g = gap & (zb > Z + .02) & (Z > -.5); H = self.H[I]; H[g] = np.minimum(H[g], self.alto * .10); self.pt[I] = np.where(g, 0, self.pt[I]); self.ou[I] = np.where(g, 0, self.ou[I]); k = dentro & (zb > Z); self.H[I] = np.where(k, h, H); self.Z[I] = np.where(k, zb, np.where(g, np.maximum(Z, zb - .01), Z)); C = self.cor[I]; C[k] = cor[k] if np.ndim(cor) == 3 else cor; self.cor[I] = C; self.pt[I] = np.where(k, pt, self.pt[I]); self.ou[I] = np.where(k, ou, self.ou[I])

    def _pinta_fio(self, q):
        P, l, z = q['P'], q['l'], q['z']; n = len(P); T = f.nrm(np.gradient(P, axis=0)); c = [0]; px = 1.0 / self.ppm; passo_ = max(30, int(.09 / .0016))
        while c[-1] < n - 1: c.append(min(n - 1, c[-1] + passo_))
        cor = lin(q['cor']) if q['cor'] is not None else None; A = self.alto; s = np.arange(n) * q['L'] / (n - 1); fase = np.cumsum(q['L'] / (n - 1) / np.maximum(l, .004))  # (the beads grow and shrink with the ribbon)
        for a, b in zip(c[:-1], c[1:]):
            w = l[a:b + 1].max() + self.vao; r = self._janela(P[a:b + 1].min(0) - w, P[a:b + 1].max(0) + w)
            if r is None: continue
            X, Y, I = r; Q = np.stack([X.ravel(), Y.ravel()], 1); d, i = spatial.cKDTree(P[a:b + 1]).query(Q, distance_upper_bound=w + px); m = np.isfinite(d); i = np.where(m, i, 0) + a; o = Q - P[i]; t = (o * T[i]).sum(1); m &= ~(((i == a) & (a > 0) & (t < -.002)) | ((i == b) & (b < n - 1) & (t > .002))); dd = T[i, 0] * o[:, 1] - T[i, 1] * o[:, 0]; li = np.maximum(l[i], 1e-4); rr = np.where(m, d, 9) / li; qx = dd / li; si = s[i] + t; W = li; fi = fase[i] + t / np.maximum(li, .004); e = q['enche']; dom = np.sqrt(np.clip(1 - rr ** 2, 0, 1)); ouro = np.zeros(len(d)); campo = np.zeros(len(d), bool); g = min(1., float(l.max()) / .022)
            if e == 'quilha': h = .30 + .70 * np.clip(1 - rr, 0, 1) ** .75
            elif e == 'veio': h = .25 + .75 * dom ** .8 - .55 * np.exp(-(qx / .17) ** 2) * passo(.004, .010, W); campo = np.abs(qx) < .15 + 0 * W
            else:
                bor = np.sqrt(np.clip(1 - ((rr - .84) / .17) ** 2, 0, 1)); dentro_ = passo(.72, .60, rr); h = np.maximum(.50 + .45 * bor * (rr > .66), 0) * (rr <= 1.02); base = .42 + .30 * dom; campo = rr < .655
                if e == 'perola': u = fi / 1.25; uu = (u % 1 - .5) * 1.25; k = np.clip(1 - np.hypot(uu, qx) / .43, 0, 1); pe = np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)); base = base - .16 + .55 * pe * (k > 0); ouro = (k > .06).astype(float)
                elif e == 'risca': u = si / .0085 + qx * 1.1 * np.sign(np.sin(fi / 6.0 * math.pi)); base = base - .24 * np.abs(np.sin(u * math.pi)) ** .6 + .12
                elif e == 'escama': u = fi / .95; lin_ = np.floor(u); v = u - lin_; esc = v - .55 * (1 - np.clip(np.abs((qx / .66 * 1.5 + .5 * (lin_ % 2)) % 1 - .5) * 2, 0, 1) ** 2) ; base = base + .16 - .34 * ((esc % 1)) ** 1.6
                h = np.where(campo, base * dentro_ + .20 * (1 - dentro_), h)
            zi = z[i]; H = A * (.12 + .42 * zi) + A * .46 * h * (.55 + .45 * g); sh = X.shape; de = m & (rr <= 1); ga = m & (rr > 1) & (d < li + self.vao); wood = np.zeros((len(d), 3), np.float32)
            C = wood if cor is None else np.broadcast_to(cor, wood.shape).copy(); pt = (campo & (cor is not None)).astype(np.float32) * (1 - ouro); self._poe(I, zi.reshape(sh), H.reshape(sh), de.reshape(sh), C.reshape(*sh, 3), pt.reshape(sh), (ouro * (W > .012) * passo(.0, .1, h)).reshape(sh), ga.reshape(sh))

    def _pinta_forma(self, q):
        from skimage.draw import polygon2mask
        P = q['P']; r = self._janela(P.min(0) - .008, P.max(0) + .008)
        if r is None: return
        X, Y, I = r; p = self.ppm; M = polygon2mask(X.shape, np.stack([(P[:, 1] - Y[0, 0]) * p, (P[:, 0] - X[0, 0]) * p], 1)); D = np.where(M, nd.distance_transform_edt(M), -nd.distance_transform_edt(~M)) / p; h = .30 + .70 * f.domo(D, q['ombro']); su = np.zeros_like(h)
        if q['contorno']: su = np.maximum(su, np.exp(-((D - q['contorno']) / .0016) ** 2) * .6)
        for L, w, k in q['sulcos']: su = np.maximum(su, f.risco(X, Y, L, np.maximum(w, .0011)) * k)
        z = q['nivel']; H = self.alto * (.12 + .42 * min(z, 1.35)) + q['grosso'] * h - q['grosso'] * .8 * su; C = lin(q['cor']) if q['cor'] is not None else np.zeros(3, np.float32); pt = np.full(X.shape, 0. if q['cor'] is None else 1., np.float32); self._poe(I, np.full(X.shape, z, np.float32), H.astype(np.float32), M, C, pt, np.full(X.shape, float(q['ouro'])), (D <= 0) & (D > -self.vao))

    def _enche(self, r0, l, cor):
        """The empty grounds: in each hole wider than r0 a tendril curls, low, under everything: no two the same hand."""
        V = self.Z < -.5; m = self.m; x0 = m // 3; V = np.concatenate([V[:, m - x0:], V, V[:, :x0]], 1) if self.roda else np.pad(V, ((0, 0), (x0, x0))); k = 0
        for _ in range(60):
            D = nd.distance_transform_edt(V) / self.ppm; D2 = D[:, x0:x0 + m]; i, j = np.unravel_index(D2.argmax(), D2.shape); r = float(D2[i, j])
            if r < r0: break
            x, y = (j + .5) / self.ppm, self.h - (i + .5) / self.ppm; R = min(r * .90, .075); a = (x * 37.7 + y * 23.1 + k) % TAU; sg = 1 if k % 2 else -1; e, _q = f.espiral(R - l, 1.35, .24, 60, sg); c, s = math.cos(a), math.sin(a); e = e @ np.array([[c, s], [-s, c]]) + [x, y]
            q = dict(P=f.reparte(e, max(12, int(R * 7 / .0016))), cor=cor, enche='quilha', nivel=.02); n = len(q['P']); u_ = np.linspace(0, 1, n); g = min(1., R / .05); q['l'] = l * g * np.interp(u_, [0, .12, .5, .86, .97, 1], [.15, .8, 1, 1.05, 1.9, .5]); q['z'] = np.full(n, .02); q['L'] = np.linalg.norm(np.diff(q['P'], axis=0), axis=1).sum(); self._pinta_fio(q); k += 1
            yy, xx = np.ogrid[:V.shape[0], :V.shape[1]]
            for sh in ((-m, 0, m) if self.roda else (0,)): V &= (yy - i) ** 2 + (xx - x0 - j - sh) ** 2 > (r * .98 * self.ppm) ** 2

    def campos(self):
        self._trama()
        for q in self.fios: self._pinta_fio(q)
        for q in sorted(self.formas, key=lambda q: q['nivel']): self._pinta_forma(q)
        for q in self.fios:  # (what stands over a shape: an ear, a tongue, a toe)
            if q['nivel'] is not None: self._pinta_fio(q)
        grande = (self.Z > -.5).astype(np.float32)  # (what was drawn, without the tendrils that fill)
        if self.recheio: self._enche(*self.recheio)
        c = self.cor * 1; return dict(grande=grande, h=nd.gaussian_filter(self.H, .55), r=c[..., 0], g=c[..., 1], b=c[..., 2], pt=self.pt, ouro=self.ou, corpo=(self.Z > -.5).astype(np.float32), w=self.w, alt=self.h, roda=self.roda)


# ------------------------------ the beasts whole ------------------------------
def fera(T, x, y, k=1., vira=False, gira=0., cor=COR['amarelo'], pele='escama', cauda=None, cabeca=1., olha=-.25, patas=(1, 1, 1, 1), boca=.38, voltas=COR['amarelo'], mole=1.):
    """The great beast climbing, about .95 wide and 1.35 tall at k = 1, its middle at (x, y): a slender body in an S, the spirals of its hip and its shoulder, its
    long legs that grip, its tail thinned to a tendril that comes back over the body and the neck. vira: looks to the left. cauda: another way for the tail (points in its own frame)."""
    c, s = math.cos(gira), math.sin(gira); sg = -1 if vira else 1; R = lambda q: (np.asarray(q, float) - [.43, .70]) * k @ np.array([[c, s], [-s, c]]) * [sg, 1] + [x, y]; g = lambda l: np.array(l) * k * mole; an = lambda a: math.pi - (a + gira) if vira else a + gira
    T.fio(R([(.60, 1.24), (.44, 1.26), (.29, 1.12), (.26, .92), (.34, .74), (.50, .58), (.56, .40), (.46, .26)]), g([.036, .042, .056, .070, .070, .052, .060, .050]), cor if pele != 'veio' else None, pele)
    pe = [([(.47, .28), (.66, .30), (.76, .18), (.68, .06), (.84, .03)], [.056, .044, .026, .021, .019], -.1, 0), ([(.44, .26), (.26, .22), (.17, .10), (.03, .09)], [.050, .036, .023, .020], 3.1, 1), ([(.31, .86), (.54, .92), (.72, .82), (.74, .66), (.86, .60)], [.052, .040, .025, .021, .019], -.3, 0), ([(.30, .86), (.10, .90), (-.03, .80), (-.01, .64), (-.12, .56)], [.050, .036, .023, .020, .018], 3.7, 1)]
    for ok, (p, l, a, v) in zip(patas, pe):
        if ok: T.fio(R(p), g(l), None, 'veio'); q = R(p)[-1]; T.pata(*q, an(a), .048 * k, bool(v) != vira)
    cd = cauda or [(.45, .24), (.33, .38), (.14, .44), (.08, .60), (.24, .70), (.50, .76), (.66, .62), (.60, .48), (.40, .46), (.22, .56), (.14, .76), (.10, 1.02), (.30, 1.30), (.56, 1.42), (.80, 1.32), (.84, 1.10), (.74, 1.02), (.70, 1.10)]; T.fio(R(cd), g([.036, .030, .026, .023, .021, .019, .018, .017, .017, .017, .017, .017, .016, .015, .014, .012, .010, .003]), None, 'quilha')
    T.voluta(*R([(.47, .27)])[0], .080 * k, -sg, 0, voltas, 1.12, ouro=True); T.voluta(*R([(.305, .86)])[0], .084 * k, sg, 2., voltas, 1.12, ouro=True); T.cabeca(*R([(.60, 1.24)])[0], an(olha), .26 * k * cabeca, vira, boca=boca); return T


def serpe(T, pts, l=.026, cor=COR['amarelo'], enche='perola', k=.15, vira=False, ang=None, boca=.3, ponta=.004):
    """A serpent: from the tip of its tail to its head, that bites; pts its way."""
    P = f.suave(pts, 300); d = P[-1] - P[-8]; T.fio(P, np.concatenate([[ponta, l * .55, l * .8], np.full(8, l), [l * .9]]), cor, enche, liso=False); T.cabeca(*P[-1], math.atan2(d[1], d[0]) if ang is None else ang, k, vira, boca=boca, lingua=False, orelha=True); return T


def corrente(T, x, y0, y1, amp, voltas, l=.02, cores=(COR['azul'], COR['amarelo']), enche=('perola', 'risca'), cabecas=.12, anel=True):
    """Two serpents climbing one round the other from y0 to y1, voltas half turns, their heads apart at the top; anel: a ring held in every loop."""
    n = max(3, int(voltas * 8)); u_ = np.linspace(0, 1, n * 4); L = y1 - y0
    for s, c, e in ((1, cores[0], enche[0]), (-1, cores[1], enche[1])):
        q = np.stack([x + s * amp * np.sin(u_ * math.pi * voltas) * passo(-.02, .06, u_), y0 + u_ * L], 1); q[:, 1] += .16 * L / voltas * np.sin(u_ * TAU * voltas) * .35
        serpe(T, q, l, c, e, cabecas, vira=(s * math.cos(math.pi * voltas)) > 0) if cabecas else T.fio(q, l, c, e, liso=False)
    if anel:
        for i in range(int(voltas)): yc = y0 + (i + .5) / voltas * L; a = np.linspace(0, TAU, 40, endpoint=False); r = min(amp * .95, .30 * L / voltas); T.fio(np.stack([x + r * 1.05 * np.cos(a), yc + r * .80 * np.sin(a)], 1), l * .42, None, 'quilha', fecha=True)
    return T


def gavinha(T, pts, l=.012, folha_=1.6, nivel=None):
    """A tendril: thin, swelling to a lobe at its curled end."""
    return T.fio(pts, np.array([l * .8, l, l, l * .9, l * .9, l * folha_, l * .4]), None, 'quilha', nivel=nivel)


MASC = ('r', 'g', 'b', 'pt', 'ouro')
def le(c, x, y, mascaras=MASC):
    return f.le_img(c['h'], x, y, c['w'], c['alt'], c['roda']), {k: f.le_img(c[k], x, y, c['w'], c['alt'], c['roda']) for k in mascaras}


def folha(c, saida, luz=(-.5, .62, .6), k=1.0, madeira='#8a5a30'):
    """The board under a raking light: to look at before it goes on a shape."""
    from PIL import Image
    H = c['h']; p = H.shape[0] / c['alt']; gy, gx = np.gradient(H * p * 1.); N = f.nrm(np.stack([-gx, gy, np.ones_like(H)], -1)); L = f.nrm(np.array(luz)); s = np.clip(N @ L, 0, 1); oc = np.clip(1 - (nd.gaussian_filter(H, p * .006) - H) / .008, .25, 1); C = lin(madeira) * (1 - c['pt'][..., None]) + np.stack([c['r'], c['g'], c['b']], -1) * c['pt'][..., None]; C = C + (np.array([.85, .55, .16]) - C) * c['ouro'][..., None]; I = C * (.28 + 1.5 * s[..., None]) * oc[..., None]
    from tinta import srgb
    im = Image.fromarray(np.uint8(srgb(I) * 255)); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS) if k != 1 else im; im.save(saida)


# ------------------------------ the war band's shields ------------------------------
def escudo(k, x, y, px, R=.45):
    """The painted face of a shield, by its point (x, y) from the boss, y up: the linear colour [.., 3]. Four, one hand — 0 red and yellow, each
    half turning into the other; 1 a white wave across black, a thin one on each side of it; 2 a white serpent coiled round the boss on blue; 3 boards painted by turns
    yellow and red. No arm in threes, no cross in the round, no swept rays about a disc: signs that later hands made theirs (D-1094). px: a point's half side [m]."""
    from scipy.spatial import cKDTree
    x, y = np.asarray(x, np.float32) * .45 / R, np.asarray(y, np.float32) * .45 / R; r = np.hypot(x, y); fx = lambda v: passo(-px, px, v)
    cor = np.zeros(x.shape + (3,), np.float32); L = {q: lin(c) for q, c in dict(v=COR['vermelho'], a=COR['amarelo'], p=COR['preto'], z=COR['azul'], b='#cbbd9f').items()}
    def f_(c, m): cor[:] = cor + (L[c] - cor) * np.asarray(m, np.float32)[..., None]
    if k == 0:
        a = np.arctan2(y, x); tw = np.sin(a + 2.7 * (r / .45 - .5)) * r; f_('v', 1); f_('a', fx(tw)); f_('p', fx(.0055 - np.abs(tw)))
    elif k == 1:
        f_('p', 1); w = .046 * np.sin(x * 2 * np.pi / .36 + .6); f_('b', fx(.092 - np.abs(y - w))); f_('v', fx(.020 - np.abs(y - w))); f_('b', fx(.013 - np.abs(np.abs(y - w) - .150))); f_('b', fx(.0085 - np.abs(np.abs(y - w) - .205)))
    elif k == 2:
        f_('z', 1); q = np.linspace(0, 1, 700); th = -.4 - q * 2 * np.pi * 1.52; ra = .185 + .165 * q ** .9 + .012 * np.sin(q * 30); P = np.stack([np.cos(th) * ra, np.sin(th) * ra], 1); W_ = .040 * np.clip(q / .55, 0, 1) ** .7 * (1 - .25 * passo(.90, .96, q)) + .0015
        d, i = cKDTree(P).query(np.stack([x, y], -1).reshape(-1, 2), workers=1); d, i = d.reshape(x.shape), i.reshape(x.shape); o = W_[i]; T_ = P[-1] - P[-12]; T_ = T_ / np.hypot(*T_); N_ = np.array([-T_[1], T_[0]]); H = P[-1] + T_ * .030; u, v = (x - H[0]) * T_[0] + (y - H[1]) * T_[1], (x - H[0]) * N_[0] + (y - H[1]) * N_[1]
        cab = np.minimum(.054 * (1 - (u / .078) ** 2 * np.where(u > 0, .55, 1.0)) - np.abs(v - .006 * np.sign(u)) - .010, .066 - u); bocal_ = np.maximum(np.abs(v) - .0035 - .10 * np.clip(u - .012, 0, 1), .010 - u); f_('p', fx(np.maximum(o - d, cab) + .0065)); f_('b', fx(np.maximum(o - d, cab)))
        s_ = q[i] * 2 * np.pi * 1.52 * .27; f_('v', fx(.0052 - np.abs(np.abs(d) - o * .56)) * (q[i] > .10) * (q[i] < .975)); f_('v', fx(.0095 - np.hypot((s_ + .035) % .070 - .035, d)) * (q[i] > .30) * (q[i] < .92)); f_('v', fx(-bocal_) * fx(cab)); f_('p', fx(.0085 - np.hypot(u + .012, np.abs(v) - .022))); f_('a', fx(.0062 - np.abs(r - .408)))
    else:
        b = np.floor((x + 9.0575) / .115); f_('a', 1); f_('v', (b.astype(int) % 2 == 0) * 1.); e = np.abs((x + 9.0575) / .115 - np.round((x + 9.0575) / .115)) * .115; f_('p', fx(.0048 - e)); f_('p', fx(np.abs(r - .392) * -1 + .0055)); f_('p', fx(r - .392)); f_('a', fx(.0085 - np.abs(r - .418)))
    return cor
