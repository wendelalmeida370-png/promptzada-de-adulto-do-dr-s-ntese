# nordico_b: the statues, the fires and the furniture of the Norse halls — «a floresta entalhada» (planos/vitrine.md §9): the seated
# wolf of carved oak, its coat of curled locks; the long hearth, the iron basket, the candle stand and the hanging wheel; the bench,
# the council's trestle table, the jarl's chair; the painted shields; the truss; the leaf of the inner doors.
#   VENV/bin/python arte/nobre/povos/nordico_b.py lobo [ferros moveis …] [ver] [tinta] [raso]   sculpts, bakes, paints (kept in NOBRE_RASCUNHO)
#   VENV/bin/python arte/nobre/povos/nordico_b.py pacote [grava]                                  weighs it; «grava» writes js/nobre-nordico-4.js
# Two tools of its own: Trama — ribbons that pass over and under each other, carved as a height —, and caracois — locks that run over
# a skin and wind into a scroll at their tips. How the workshop goes: arte/nobre/LEIA.md.
import copy, math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import forma as f, tinta as t, motivos as mo, relevo as rv
from atelie import Atelie
from cores import NORDICO as COR
from scipy import ndimage as nd, spatial
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z, v3, u, tira, corta, passo

RASO = 'raso' in sys.argv; GRAVA = 'grava' in sys.argv; sys.argv = [a for a in sys.argv if a not in ('raso', 'grava')]        # (raso: a quick bake to look at, a quarter of the points)
A = Atelie('nordico', herois=('lobo',), Q=dict(lobo=dict(a=46, n=46, o=40), ferros=dict(a=34, n=24, o=26), lar=dict(a=50, n=46, o=44), paredes=dict(a=42, n=54, o=40)), Q0=dict(a=40, n=38, o=34)); feito, assado, guarda = A.feito, A.assado, A.guarda
PI = math.pi; I4 = np.eye(4); ES = f.ESPELHO; F32 = np.float32; N_ = f.nrm
T_ = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
C_ = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)
E_ = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, np.eye(3) if R is None else R), k)
lado_ = lambda tam: tam // 2 if RASO else tam


# ------------------------------ the carver's drawing: ribbons over and under ------------------------------
def fita(pts, w, jeito='corpo', raiz=False, fecha=False, liso=True):
    """A ribbon of a Trama: its line (a few points, made smooth), its width in metres (a number, or a list from one end to the other)."""
    p = np.asarray(pts, float); p = f.suave(p, 40 * len(p), fecha) if liso else p; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); q = f.reparte(p, max(8, int(s[-1] / .0025))); return dict(p=q, w=np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, np.size(w)), np.ravel(w)), jeito=jeito, raiz=raiz)   # (raiz: it is born under whatever it starts from — a leg from its body)


def trama(F, fitas, folga=.0030):
    """The ribbons woven: at each crossing the one that went over goes next under. F: the Folha drawn on. → dict(h 0..1 the carved height, on the ribbon's
    mask, u −1..1 across, s metres along, k which ribbon, sulco the cut contour)."""
    # the crossings, found on the lines at a coarse step, and who is over at each: neighbours along a ribbon take turns
    st = 4; P = [q['p'][::st] for q in fitas]; ev = [[] for _ in fitas]; cr = []
    for a in range(len(P)):
        for b in range(a, len(P)):
            A0, A1, B0, B1 = P[a][:-1, None], P[a][1:, None], P[b][None, :-1], P[b][None, 1:]; d1, d2, r = A1 - A0, B1 - B0, B0 - A0; den = d1[..., 0] * d2[..., 1] - d1[..., 1] * d2[..., 0]; den = np.where(np.abs(den) < 1e-12, 1e9, den)
            x = (r[..., 0] * d2[..., 1] - r[..., 1] * d2[..., 0]) / den; y = (r[..., 0] * d1[..., 1] - r[..., 1] * d1[..., 0]) / den; hit = (x >= 0) & (x < 1) & (y >= 0) & (y < 1); I, J = np.nonzero(hit)
            for i, j in zip(I, J):
                if a == b and j < i + 4: continue
                c = len(cr); cr.append(None); ev[a].append(((i + x[i, j]) * st, c, 0)); ev[b].append(((j + y[i, j]) * st, c, 1))
    [e.sort() for e in ev]; viz = {}; par = {}
    for a, e in enumerate(ev):
        for (s0, c0, q0), (s1, c1, q1) in zip(e[:-1], e[1:]): viz.setdefault((c0, q0), []).append((c1, q1)); viz.setdefault((c1, q1), []).append((c0, q0))
    for c in range(len(cr)):
        if (c, 0) in par: continue
        par[(c, 0)] = 1; fila = [(c, 0)]
        while fila:
            k = fila.pop(0); o = (k[0], 1 - k[1])
            for v in [o] + viz.get(k, []):
                if v not in par: par[v] = -par[k]; fila.append(v)
    X = (np.arange(F.nx) + .5) / F.px; Y = (F.ny - .5 - np.arange(F.ny)) / F.py; Z = np.zeros((F.ny, F.nx), F32); U = np.zeros_like(Z); S_ = np.zeros_like(Z); Ni = np.full_like(Z, -9); K = np.full(Z.shape, -1, np.int16); pecas = []
    for a, q in enumerate(fitas):
        e = ev[a]; n = len(q['p']); cor = [0] + [int((x[0] + y[0]) / 2) for x, y in zip(e[:-1], e[1:])] + [n]
        niv = np.interp(np.arange(n), [0] + [x[0] for x in e] + [n], [-1.5 if q['raiz'] else 0] + [par[(x[1], x[2])] for x in e] + [0]) if e else np.interp(np.arange(n), [0, n * .5], [-1.5 if q['raiz'] else 0, 0])
        for j in range(max(1, len(e))): pecas.append((par[(e[j][1], e[j][2])] if e else 0, a, max(0, cor[j] - 2), min(n, cor[j + 1] + 2), niv))
    for sg, a, i0, i1, niv in sorted(pecas, key=lambda q: q[:3]):
        q = fitas[a]; p, w = q['p'][i0:i1], q['w'][i0:i1] / 2
        if len(p) < 2: continue
        m = w.max() + folga; x0, x1 = np.searchsorted(X, [p[:, 0].min() - m, p[:, 0].max() + m]); y1, y0 = F.ny - np.searchsorted(Y[::-1], [p[:, 1].min() - m, p[:, 1].max() + m])
        if x1 <= x0 or y1 <= y0: continue
        gx, gy = np.meshgrid(X[x0:x1], Y[y0:y1]); d, i = spatial.cKDTree(p).query(np.stack([gx.ravel(), gy.ravel()], 1), distance_upper_bound=m); d = d.reshape(gx.shape); i = np.minimum(i, len(p) - 1).reshape(gx.shape); tg = np.gradient(p, axis=0); tg /= np.maximum(np.hypot(*tg.T), 1e-9)[:, None]
        hw = w[i]; uu = ((gx - p[i, 0]) * tg[i, 1] - (gy - p[i, 1]) * tg[i, 0]) / np.maximum(hw, 1e-5); lev = niv[i0:i1][i]; sl = (slice(y0, y1), slice(x0, x1)); lo_ = (gx - p[i, 0]) * tg[i, 0] + (gy - p[i, 1]) * tg[i, 1]; dentro = ((lo_ > -.0040) | (i > 0) | (i0 == 0)) & ((lo_ < .0040) | (i < len(p) - 1) | (i1 == len(q['p']))) ; den = (d < hw) & dentro; borda = (d < hw + folga) & (d >= hw) & dentro; ja = Ni[sl]
        cobre = den & (lev >= ja - .02); corta_ = borda & (lev > ja + .35) & (ja > -5); au = np.clip(np.abs(uu), 0, 1); dome = np.sqrt(1 - au ** 2 * .92)
        if q['jeito'] == 'corpo': g = np.exp(-((au - .60) / .13) ** 2) * np.clip(hw / .010, 0, 1); pr = dome * (1 - .42 * g)
        elif q['jeito'] == 'corda': g = np.abs(np.sin(((i0 + i) * .0025 / np.maximum(hw * 2.4, .003) + uu * .45) * PI)) ** .6; pr = dome * (.62 + .38 * g); g = 1 - g
        else: g = 0 * au; pr = dome
        h = pr * (.74 + .26 * lev); Z[sl] = np.where(cobre, h, np.where(corta_, 0, Z[sl])); U[sl] = np.where(cobre, uu, U[sl]); S_[sl] = np.where(cobre, (i0 + i) * .0025, S_[sl]); Ni[sl] = np.where(cobre, lev, np.where(corta_, -9, ja)); K[sl] = np.where(cobre, a, np.where(corta_, -1, K[sl]))
    return dict(h=Z, on=(K >= 0).astype(F32), u=U, s=S_, k=K, n=len(fitas))


def fera(x, y, g, k, vira=False):
    """A beast's head in profile, k metres long, its neck coming in at (x, y), looking along g: → {part: mask drawer}."""
    P = lambda q, m=8, fe=True: mo.poe(mo.curva(np.asarray(q, float), m, fe) if m else np.asarray(q, float), x, y, g, k, vira)
    cr = P([(-.22, .17), (-.05, .25), (.14, .31), (.30, .25), (.46, .17), (.66, .16), (.82, .20), (.90, .30), (.83, .40), (.73, .36), (.76, .28), (.72, .42), (.86, .48), (1.0, .36), (1.0, .17), (.90, .05), (.70, .015), (.44, .0), (.26, -.05), (.12, -.17), (-.04, -.21), (-.22, -.17)])
    qx = P([(.02, -.10), (.22, -.14), (.42, -.12), (.62, -.10), (.74, -.02), (.84, -.06), (.80, -.17), (.62, -.24), (.36, -.27), (.12, -.27), (-.08, -.21)])
    li = P([(.30, -.09), (.56, -.045), (.80, .0), (1.02, -.07), (1.14, -.24), (1.04, -.36), (.92, -.29)], 8, False); or_ = P([(-.02, .20), (-.18, .40), (-.42, .50), (-.64, .42), (-.66, .24), (-.52, .22), (-.50, .33)], 8, False)
    o = P([(.10, .13), (.20, .205), (.32, .15), (.40, .09), (.26, .055), (.15, .07)]); de = [P(q, 0) for q in ([(.60, .025), (.665, -.115), (.70, .03)], [(.44, .012), (.475, -.075), (.52, .014)], [(.52, -.10), (.555, -.015), (.60, -.09)])]; iris = P([(.225, .125)], 0)[0]
    fecha = lambda q: (lambda c, p: c.drawPath(mo.via(q, True), p)); r = lambda q, w: (lambda c, p: c.drawPath(mo.fita(q, [a * k for a in w]), p))
    return dict(crista=r(or_, [.13, .11, .09, .055, .03]), lingua=r(li, [.03, .055, .05, .035, .02]), queixo=fecha(qx), cranio=fecha(cr), dente=lambda c, p: [c.drawPath(mo.via(q, True), p) for q in de], olho=fecha(o), iris=lambda c, p: mo.disco(c, p, *iris, .040 * k), linha=r(P([(.02, .10), (.14, .17), (.24, .235), (.36, .17), (.50, .085), (.72, .085)], 8, False), [.012, .03, .034, .03, .018]))


class Talha:
    """A carved board: the Folha, its ribbons and its beasts laid, with where the paints and the gold go kept apart for the painter: fundo, corpo,
    fio (the cut contour), boca, ouro, conta."""
    def __init__(self, w, h, ppm, alto=.012, em_x=False, seed=1, conta=.045):
        self.F = rv.Folha(w, h, ppm, 1, em_x=em_x, seed=seed); self.alto, self.conta = alto, conta; self.n, self.em_pe, self.W, self.H = 1, False, w, h; self.M = {k: np.zeros_like(self.F.z) for k in ('corpo', 'fio', 'boca', 'ouro', 'outra')}
    def tece(self, fitas, outra=(), k=1.0):
        F, M = self.F, self.M; T = trama(F, fitas, folga=2.2 / F.px); on = T['on']; F.z = np.where(on > 0, T['h'] * self.alto * k, F.z); au = np.abs(T['u']); M['corpo'] = np.maximum(M['corpo'], on); lar = np.array([q['w'].max() for q in fitas])[np.maximum(T['k'], 0)]; M['fio'] = np.where(on * (lar > .016) > 0, passo(.17, .07, np.abs(au - .60)), M['fio']); M['outra'] = np.where(on > 0, np.isin(T['k'], list(outra)), M['outra'])
        # (a row of beads down the back of the broad ones)
        b = (lar > self.conta) & (on > 0); e = np.hypot(((T['s'] / (lar * .42) + .5) % 1 - .5) * lar * .42, T['u'] * lar / 2); r = lar * .085; c = passo(r * 1.15, r * .75, e) * b; F.z -= c * self.alto * .28; M['ouro'] = np.maximum(M['ouro'], c); return self
    def fera(self, x, y, g, k, vira=False):
        F, M = self.F, self.M; q = fera(x, y, g, k, vira); m = {a: F.mascara(b) for a, b in q.items()}; al = self.alto; tudo = np.maximum.reduce([m[a] for a in ('crista', 'queixo', 'cranio', 'lingua')]); vao = F.dist(tudo, True, 2.5 / F.px) if False else None
        cerca = nd.maximum_filter(tudo, max(3, int(2 * .014 * k * F.px) | 1)) > .5; F.z = np.where(cerca, 0, F.z)
        for a in M: M[a] = np.where(cerca, 0, M[a])
        for a, h, l in (('lingua', .55, .03), ('crista', .85, .05), ('queixo', .95, .06), ('dente', .8, .02), ('cranio', 1.25, .10)): F.poe(m[a], h * al, 'redondo', l * k, 'sobre')
        F.z -= m['linha'] * al * .28; F.z += F.secao(m['olho'], 'redondo', .04 * k) * al * .35 - m['iris'] * al * .3; M['corpo'] = np.maximum(M['corpo'], np.maximum.reduce([m['crista'], m['queixo'], m['cranio']])); M['boca'] = np.maximum(M['boca'], m['lingua'] * (1 - m['cranio'])); M['ouro'] = np.maximum(M['ouro'] * (1 - m['cranio']), np.maximum(m['olho'] * (1 - m['iris']), m['dente'] * (1 - m['cranio']))); M['fio'] = np.maximum(M['fio'], np.maximum(m['linha'], m['iris'])); return self
    def le(self, x, y):
        """Read at metres from its lower left corner: (height, {mask}). (A running one is drawn once and read on for its whole length, W; em_pe: read upward.)"""
        F = self.F; x, y = (y, F.h - x) if self.em_pe else (x, y); x = np.mod(x, F.w) if self.n > 1 else x; g = lambda I: le_img(I, x, y, F.w, F.h, F.em_x); return g(F.z), {k: g(v) for k, v in self.M.items()}


def corre(L, h, n, ppm, alto, conta, em_pe=False, corda=False):
    """A strip L long and h high that runs on, drawn once in n: a waving beast's body with two thin ones about it (corda: a rope)."""
    q = 3.6 * h if corda else L / n; T = Talha(q, h, ppm, alto, True, conta=conta); T.tece([fita([(-3 * q, h / 2), (4 * q, h / 2)], h, 'corda', liso=False)] if corda else corrente(q, h, 1), (1, 2)); T.n = max(n, 2); T.em_pe = em_pe; T.W, T.H = (h, L) if em_pe else (L, h); return T


def grande_bicho(x0=0.0, y0=0.0, k=1.0, vira=False, r=1.0):
    """The great beast, one metre by .42 at k 1: it walks, its neck thrown up, caught in the loops of its own tail and of a thin snake. → (ribbons, heads)."""
    q = lambda P: [((x0 + (1 - a if vira else a) * k), y0 + b * k) for a, b in P]; w = lambda *a: [b * k * r for b in a]
    fs = [fita(q([(.11, .15), (.20, .245), (.33, .275), (.47, .225), (.60, .165), (.695, .19), (.725, .255), (.775, .285)]), w(.046, .094, .088, .064, .078, .080, .064, .056)),
          fita(q([(.20, .27), (.285, .17), (.225, .085), (.27, .032), (.36, .030), (.43, .052)]), w(.066, .056, .034, .030, .038, .012), raiz=True), fita(q([(.60, .20), (.555, .115), (.61, .055), (.70, .035), (.79, .052)]), w(.052, .042, .030, .034, .012), raiz=True),
          fita(q([(.115, .165), (.045, .09), (.09, .025), (.185, .055), (.335, .125), (.425, .29), (.36, .385), (.25, .365), (.15, .385), (.055, .335), (.035, .245), (.09, .235)]), w(.046, .040, .037, .035, .035, .035, .036, .034, .032, .028, .022, .010)),
          fita(q([(.965, .06), (.90, .025), (.835, .115), (.70, .305), (.59, .385), (.505, .33), (.515, .13), (.46, .045), (.52, .015), (.63, .10), (.86, .185), (.965, .165), (.985, .265), (.925, .275)]), w(.010, .022, .028, .031, .031, .031, .029, .029, .029, .029, .028, .025, .022, .010))]
    return fs, [((x0 + (.215 if vira else .785) * k), y0 + .285 * k, (PI + .10 if vira else -.10), .200 * k, vira)]


def corrente(L, h, n, w=.30, fino=.10):
    """A strip that runs on: one broad body that waves, two thin ones that wind about it, n waves in L (it closes on itself)."""
    x = np.linspace(-L * .5, L * 1.5, int(500 * (1 + L / h * .12))); on = lambda a, p, b=.05: np.stack([x - b * h * np.sin(x * TAU * n * 2 / L + 2 * p), h / 2 + a * h * np.sin(x * TAU * n / L + p)], 1)
    return [fita(on(.285, 0, .16), w * h, liso=False), fita(on(.42, PI * .56), fino * h, 'liso', liso=False), fita(on(.42, -PI * .44), fino * h, 'liso', liso=False)]


# ------------------------------ the locks that wind into scrolls ------------------------------
def caracois(base, onde, rumo, passo_, L, w, alt, volta=1.35, reta=.42, semente=1, n=(46, 11), mao=None, sulcos=2, raizes=None):
    """Locks carved over a skin, each running with rumo(V) and winding into a flat scroll at its tip (volta: its turns; reta: the part of its length
    before it turns), laid like shingles: the ones whose roots stand nearer the first direction's end over the others. mao(V) → ±1, to which side
    each turns. passo_, L, w, alt: numbers, or functions of the root. raizes: the roots told, not sown. → [Malha], their masks: fio (the hollows)."""
    V, Nv = base.V, N_(base.normais()); kt = spatial.cKDTree(V); val = lambda q, P: np.asarray(q(P), float) if callable(q) else np.full(len(P), float(q)); rs = np.random.default_rng(semente)
    if raizes is None:
        idx = np.nonzero(onde(V) > .5)[0]; idx = idx[rs.permutation(len(idx))[:40000]]; pas = val(passo_, V[idx]); tom = np.zeros(len(idx), bool); kd = spatial.cKDTree(V[idx]); esc = []
        for i in range(len(idx)):
            if not tom[i]: esc.append(idx[i]); tom[kd.query_ball_point(V[idx[i]], pas[i])] = True
        P0 = V[esc]
    else: P0 = V[kt.query(np.asarray(raizes, float))[1]]
    l, la, al = val(L, P0), val(w, P0), val(alt, P0); m = np.where(np.arange(len(P0)) % 2 > 0, 1.0, -1.0) if mao is None else np.asarray(mao(P0), float); nt, ns = n; tt = np.linspace(0, 1, nt); P = P0.copy(); D = None; Cs, Ns = [], []
    # (the turning: none along the first part, then faster and faster: an equal-angle spiral has its radius fall as the length left)
    k = np.where(tt > reta, 1 / np.maximum(1.10 - tt, .10), .0) * passo(reta - .12, reta + .10, tt); k = k / max(k.sum(), 1e-9) * volta * TAU
    for i in range(nt):
        nn = N_(Nv[kt.query(P, k=6)[1]].mean(1)); r = N_(np.asarray(rumo(P), float) * np.ones_like(P)); D = r if D is None else D + (r * .5 if tt[i] < reta else 0); D = N_(D - nn * np.einsum('ij,ij->i', D, nn)[:, None]); Cs.append(P.copy()); Ns.append(nn); B = np.cross(nn, D); a = (k[i] * m)[:, None]; D = D * np.cos(a) + B * np.sin(a); Q = P + D * (l / nt)[:, None]
        q = kt.query(Q)[1]; Q = Q - nn * np.einsum('ij,ij->i', Q - V[q], Nv[q])[:, None]; P = Q
    out = []; S = np.linspace(-1, 1, ns); Cs, Ns = np.stack(Cs, 1), np.stack(Ns, 1); lar = np.interp(tt, [0, .12, .45, .85, .96, 1], [.55, .85, 1, .52, .46, .30]); sobe = np.interp(tt, [0, .15, .6, 1], [-.35, .15, .75, 1.0])
    for j in range(len(P0)):
        C, N = Cs[j], Ns[j]; T = N_(np.gradient(C, axis=0)); B = np.cross(N, T); s = np.broadcast_to(S, (nt, ns)); g = .5 + .5 * np.cos(s * PI * (sulcos + 1)); dome = np.sqrt(np.clip(1 - s * s, 0, 1)); h = al[j] * (dome * (.62 + .38 * g) * np.interp(tt, [0, .2, 1], [.7, 1, 1.05])[:, None] + sobe[:, None] * .45 - .25 * (1 - dome)); g_ = f.grade(C[:, None] + B[:, None] * (s * lar[:, None] * la[j] / 2)[..., None] + N[:, None] * h[..., None]); g_.marca(fio=((1 - g) * (np.abs(s) < .9)).ravel()); out.append(g_)
    return out


# ------------------------------ the wolf ------------------------------
CAB = mat(rot_x(.13), (0, 1.265, .300), 1.24)            # (the head's frame: the middle of the brain, the muzzle to +Z)
PLY = .27                                               # (the plinth's top)


def cabeca_lobo():
    """The wolf's head: a broad skull, a deep muzzle, the lip lifted on its fangs. → (the skull's clay, the ears', the teeth's, the eyes)."""
    H = [E_((0, 0, 0), (.094, .080, .100)), E_((0, -.034, .075), (.078, .060, .080), .03), C_((0, -.012, .085), (0, -.034, .225), .058, .0400, .030)]
    H += [C_((0, .022, .080), (0, .000, .225), .030, .0225, .020), E_((0, .001, .250), (.0275, .0200, .0205), .014), C_((0, -.084, .050), (0, -.100, .185), .036, .0225, .022)]                                # (the bridge, the nose; the lower jaw)
    for s in (1, -1):
        H += [T_([(.012 * s, .034, .112), (.034 * s, .050, .098), (.060 * s, .056, .070), (.084 * s, .044, .030)], [.007, .0135, .0150, .009], .012)]                                                                    # (the brow, two ledges that meet low between the eyes: a frown)
        H += [E_((.070 * s, -.030, .030), (.040, .044, .056), .028), T_([(.074 * s, -.052, .000), (.086 * s, -.060, -.035)], [.036, .030], .03), E_((.026 * s, -.052, .190), (.0250, .0290, .0520), .014)]                    # (the cheek, the jaw's muscle, the flews)
        H += [tira(f.Ellipsoid(v3(.0520 * s, .0250, .0960), (.0230, .0150, .0230), rot_y(.55 * s)), .012)]
    ol = []
    for s in (1, -1):
        c = v3(.0430 * s, .0235, .0790); r = .0245; ol.append((c, r)); H.append(u(f.Sphere(c, r), .001)); d0 = N_(v3(.52 * s, .10, .85)); lx = N_(np.cross([0, 1, 0], d0)) * s; ly = np.cross(d0, lx * s); no = lambda a, b, e=0.0: c + N_(d0 * math.sqrt(max(1e-3, 1 - a * a - b * b)) + lx * a + ly * b) * (r + e)
        H += [T_([no(-.95, -.40), no(-.45, .16), no(.10, .38), no(.60, .48), no(.93, .32)], [.0024, .0044, .0054, .0048, .0030], .0015, n=30), T_([no(-.95, -.42), no(-.35, -.60), no(.25, -.52), no(.70, -.14), no(.93, .30)], [.0020, .0028, .0030, .0028, .0022], .0015, n=30)]    # (its lids, slanting up and out: a hunter's)
    H0 = [q for q in H if q.op == 'u']
    for s in (1, -1):
        L = f.na_pele(H0, [(x * s, y, z) for x, y, z in ((.001, -.050, .268), (.018, -.062, .250), (.031, -.066, .218), (.041, -.060, .175), (.052, -.056, .130), (.064, -.050, .092))]); H.append(tira(f.Tubo(L, [.0050, .0080, .0102, .0106, .0082, .0030]), .003))                # (the mouth, open by a finger)
        for q in (.0, 1.0): L2 = [(p[0] * (1.02), p[1] + (.0125 if q else -.0125), p[2]) for p in L]; H.append(T_(f.na_pele(H0, L2, .001), [.002, .0036, .0044, .0044, .0036, .002], .004))                                                       # (the lips' two rolls)
        e = mo.espiral(.055, -.028, .003, .024, PI * .95, 1.6, 40); H.append(T_(f.na_pele(H0, [(.09 * s, y, z) for z, y in e], .002), .0042, .002, n=60))                  # (the lips end in a scroll on the cheek)
        H += [tira(f.Tubo([(.0100 * s, -.004, .2710), (.0175 * s, -.004, .2655), (.0225 * s, .0015, .2560)], [.0048, .0052, .0020]), .002)]
        for k in range(4): H.append(tira(f.Tubo(f.na_pele(H0, [(.012 * s, .016 - .004 * k, .214 - .021 * k), (.026 * s, .010 - .003 * k, .206 - .021 * k), (.037 * s, -.010 - .002 * k, .196 - .019 * k)]), [.0006, .0036, .0008]), .003))                                # (the snout's wrinkles, cut with a gouge)
    H.append(tira(f.Tubo([(0, -.018, .2710), (0, -.046, .2640)], .0022), .002));
    D = [u(f.RoundCone(v3(x * s, y, z), v3(x * s * .97, y + d, z + .003), r, .0010)) for s in (1, -1) for x, y, z, d, r in ((.0270, -.052, .2300, -.046, .0092), (.0310, -.088, .2110, .040, .0074), (.0095, -.050, .2480, -.010, .0050), (.0200, -.050, .2430, -.011, .0050), (.0350, -.060, .1960, -.013, .0050), (.0400, -.058, .1720, -.012, .0050), (.0440, -.056, .1480, -.010, .0046))]
    O = []
    for s in (1, -1):  # (an ear: thick, pricked, its hollow forward)
        R = rot_z(-.36 * s) @ rot_y(.34 * s) @ rot_x(-.10); b = v3(.056 * s, .050, -.024); at = lambda q: tuple(b + R @ np.asarray(q, float)); nz = tuple(R @ v3(0, 0, 1))
        O.append([T_([at((0, -.030, 0)), at((0, .022, 0)), at((0, .058, .002)), at((0, .094, .006)), at((0, .120, .010))], [.040, .0480, .0400, .0200, .0040], 80, achata=(nz, .62)), tira(f.Tubo([at((0, .008, .0290)), at((0, .036, .0270)), at((0, .068, .0210)), at((0, .102, .0140))], [.016, .0310, .0230, .0030], 80, achata=(nz, .55)), .004)])
    return H, O, D, ol


def corpo_lobo():
    """The seated body, its soles at y 0: the weight on the haunches, the chest thrown out over two straight legs."""
    P = [E_((0, .690, .075), (.182, .290, .215), 0, rot_x(-.32)), E_((0, .440, -.100), (.165, .230, .230), .09, rot_x(-.55)), E_((0, .245, -.300), (.190, .205, .215), .08), E_((0, .860, .170), (.150, .190, .140), .07)]
    P += [T_([(0, .200, -.500), (0, .400, -.455), (0, .640, -.300), (0, .870, -.110), (0, 1.030, .020)], [.050, .060, .062, .070, .085], .06), C_((0, .900, .100), (0, 1.170, .215), .205, .140, .09), C_((0, .930, .220), (0, 1.090, .320), .125, .090, .07)]
    for s in (1, -1):
        P += [E_((.185 * s, .270, -.225), (.092, .235, .255), .035, rot_x(-.35)), E_((.222 * s, .285, .010), (.070, .098, .100), .045)]                                                                                 # (the haunch, the knee drawn up)
        P += [T_([(.232 * s, .230, .030), (.236 * s, .150, -.130), (.232 * s, .085, -.300)], [.060, .046, .036], .030), T_([(.232 * s, .062, -.320), (.240 * s, .046, -.150), (.246 * s, .050, .020)], [.044, .040, .046], .014), E_((.248 * s, .048, .085), (.062, .048, .080), .014)]   # (the shank, the long foot)
        P += [E_((.140 * s, .770, .150), (.078, .185, .130), .040, rot_x(.18)), T_([(.158 * s, .640, .215), (.156 * s, .480, .225), (.150 * s, .300, .285), (.148 * s, .150, .310)], [.092, .070, .053, .050], .035), E_((.158 * s, .500, .160), (.045, .070, .055), .03)]                       # (the shoulder, the leg, its elbow)
        P += [E_((.148 * s, .125, .318), (.054, .050, .055), .02), E_((.148 * s, .052, .375), (.066, .052, .092), .02), T_([(.150 * s, .420, .275), (.148 * s, .250, .335), (.146 * s, .120, .372)], [.012, .016, .010], .02)]
        for cx, cz, y, e in ((.148, .435, .044, 1.0), (.250, .140, .040, .94)):   # (four toes, parted; a claw to each)
            for k in (-1.5, -.5, .5, 1.5):
                x = (cx + k * .0325 * e) * s; z = cz + (.018 if abs(k) < 1 else 0); P += [T_([(x, y + .030, z - .070), (x, y + .022, z - .010), (x, y - .010, z + .032)], [.0180 * e, .0215 * e, .0175 * e], .006), u(f.RoundCone(v3(x, y - .010, z + .040), v3(x, y - .034, z + .068), .0085, .0030), .003)]
            for k in (-1, 0, 1): x = (cx + k * .0325 * e) * s; P += [tira(f.Tubo([(x, y + .050, cz - .070), (x, y + .038, cz - .010), (x, y - .020, cz + .040)], [.002, .0042, .0042]), .006)]
        P += [tira(f.Tubo([(.215 * s, .470, -.110), (.262 * s, .365, -.085), (.262 * s, .240, -.050), (.262 * s, .175, -.030)], [.006, .012, .012, .004]), .035), tira(f.Tubo([(.185 * s, .860, .020), (.215 * s, .720, .050), (.205 * s, .570, .110)], [.004, .011, .004]), .04)]
    return P


ANCA, OMB = (-.215, .305, .205), (.165, .700, .125)     # (the whorls' eyes, seen from the side: z, y, radius)
CAUDA = [(.02, .150, -.480), (.12, .080, -.560), (.255, .062, -.500), (.335, .062, -.330), (.350, .064, -.110), (.325, .066, .070)]        # (the tail, laid round the right haunch)


def lobo_barro(h=.004):
    c = f.barro(corpo_lobo(), h, it=2, pad=.03); ca = f.barro([T_(CAUDA, [.050, .066, .078, .080, .062, .020], .0, n=60)], h, it=1); H, O, D, ol = cabeca_lobo()
    cab = f.barro([u(f.Movido(H, CAB)), u(f.RoundCone(v3(0, 1.06, .12), v3(0, 1.235, .22), .140, .112), .06)], h * .5, it=2); ore = [f.barro(o, h * .5, it=2).move(CAB) for o in O]; de = f.barro(D, .0016, it=1).move(CAB); return c, ca, cab, ore, de, ol


def pelo_lobo(c, ca, cab):
    """Its coat: scrolls in ranks — the ruff from the cheeks to the breast, the mane down the back, the shoulder's and the haunch's great whorls."""
    lad = lambda V: np.where(V[:, 0] >= 0, 1.0, -1.0); out = []; X = lambda V: np.abs(V[:, 0]); omb = lambda V: (np.hypot(V[:, 1] - OMB[1], V[:, 2] - OMB[0]) < OMB[2] * 1.12) & (X(V) > .13); anc = lambda V: (np.hypot(V[:, 1] - ANCA[1], V[:, 2] - ANCA[0]) < ANCA[2] * 1.06) & (X(V) > .10)
    # (which way the hair lies: down and back over the neck and the back, down over the breast)
    def rumo(V): fr = passo(-.02, .16, V[:, 2] - .10 - .35 * (V[:, 1] - .9)); return np.stack([V[:, 0] * 1.3, -.95 + .15 * fr, -.75 + .95 * fr], 1)
    juba = lambda V: ((V[:, 1] > .60 + .44 * passo(.24, .02, V[:, 2])) & (V[:, 1] < 1.24) & ~omb(V)).astype(float); out += caracois(c, juba, rumo, .070, .215, .064, .0150, 1.25, .46, 3, mao=lambda V: -lad(V))
    gola = lambda V: ((V[:, 2] < .300 - .85 * np.maximum(V[:, 1] - 1.235, 0)) & (V[:, 1] < 1.345) & ((X(V) > .035) | (V[:, 2] < .24)) & (V[:, 1] > 1.02)).astype(float); out += caracois(cab, gola, lambda V: np.stack([V[:, 0] * 3.2, np.full(len(V), -.55), np.full(len(V), -.75)], 1), .058, .180, .054, .0125, 1.2, .46, 5, mao=lambda V: -lad(V))
    dorso = lambda V: ((V[:, 1] > .26) & (V[:, 1] < 1.08) & (V[:, 2] < .06) & ((X(V) < .115) | (V[:, 1] > .58)) & ~anc(V) & ~omb(V)).astype(float); out += caracois(c, dorso, lambda V: np.stack([V[:, 0] * 2.2, np.full(len(V), -1.0), np.full(len(V), -.4)], 1), .072, .210, .062, .0135, 1.2, .46, 7, mao=lambda V: -lad(V))
    # the whorls of the shoulder and of the haunch: three ribs that wind out of one eye, the last running off down the leg — the carver's sign for a joint
    Nv = c.normais()
    for s in (1, -1):
        q = np.nonzero(Nv[:, 0] * s > .10)[0]; kt = spatial.cKDTree(c.V[q][:, [2, 1]])
        for (cz, cy, R), sai, nb in ((ANCA, [(.055, .20), (.060, .13), (-.05, .09)], 3), (OMB, [(.265, .52), (.250, .42), (.262, .30)], 3)):
            for k in range(nb):
                e = mo.espiral(cz, cy, R * .10, R * .96, -PI / 2 + k * TAU / nb, 1.05, 70); L = np.concatenate([e, f.suave(np.array([e[-1], *sai]), 40)[1:]]) if k == 0 else e; L = f.reparte(L, 120 if k == 0 else 80); d, i = kt.query(L, k=8); P = c.V[q][i]; N = N_(Nv[q][i].mean(1)); P = P[np.arange(len(L)), np.argmax(P[..., 0] * s, 1)]; P = np.stack([P[:, 0], L[:, 1], L[:, 0]], 1); P[:, 0] = nd.gaussian_filter1d(P[:, 0], 2)
                n = len(L); t_ = np.linspace(0, 1, n); la = R * .27 * np.interp(t_, [0, .5, .8, 1], [.35, 1, .9, .12]); S = np.linspace(-1, 1, 15); T = N_(np.gradient(P, axis=0)); B = np.cross(N, T); g = np.exp(-((np.abs(S) - .55) / .15) ** 2); h = .021 * np.sqrt(1 - S * S * .96) * (1 - .40 * g); h = h[None] * np.interp(t_, [0, .1, .8, 1], [.9, 1, 1, .3])[:, None] - .003; m = f.grade(P[:, None] + B[:, None] * (S[None] * la[:, None] / 2)[..., None] + N[:, None] * h[..., None]); m.marca(fio=np.broadcast_to(g, h.shape).ravel()); out.append(m if np.einsum('ij,ij', m.normais(), np.repeat(N, 15, 0)) > 0 else f.Malha(m.V, m.F[:, ::-1], m.A))
            d, i = kt.query(np.array([[cz, cy]])); p0 = c.V[q][i[0]]; out.append(f.barro([u(f.Ellipsoid(p0, (.016, R * .13, R * .13)))], .004, it=1).marca(olho=1))
    cd = np.array(CAUDA); lin_ = f.suave(cd, 60); kt = spatial.cKDTree(lin_); tg = np.gradient(lin_, axis=0); out += caracois(ca, lambda V: (V[:, 1] > .02).astype(float) * (kt.query(V)[1] < 54), lambda V: tg[kt.query(V)[1]], .050, .170, .050, .0110, 1.1, .5, 9)
    return out


def torque(c, cab):
    """A twisted ring of gold round its neck, open over the breast between two knobs."""
    a = np.linspace(-PI + .16, PI - .16, 120) + PI; base = f.junta(c, cab); o = v3(0, 1.055, .165); ex, ez = v3(1, 0, 0), N_(v3(0, -.50, .87)); kt = spatial.cKDTree(base.V); C = []
    for q in a: d = ex * math.sin(q) + ez * math.cos(q); r = np.linspace(.05, .40, 90); P = o + d * r[:, None]; on = kt.query(P)[0] < .012; C.append(o + d * ((r[on].max() if on.any() else .2) + .026))
    C = np.array(C); C = np.stack([nd.gaussian_filter1d(C[:, k], 5, mode='nearest') for k in range(3)], 1); C = f.reparte(C, 260); sec = f.redonda(28, .0215); s = np.linspace(0, 1, 260); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); fio_ = lambda U, V: -.0060 * np.abs(np.sin(((V / (TAU * .0215)) * 4 + U / .105 * 1.0) * PI)) ** 1.5
    hi = f.varre(sec, C, relevo=fio_); lv = f.varre(f.redonda(7, .0210), C[np.linspace(0, 259, 40).astype(int)]); pf = [(.0215, -.050), (.0290, -.040), (.0290, -.026), (.0215, -.016), (.0330, .002), (.0370, .020), (.0310, .040), (.0180, .054), (.0130, .068), (.0005, .074)]; M = []
    for p, d in ((C[0], N_(C[0] - C[6])), (C[-1], N_(C[-1] - C[-7]))): x = N_(np.cross(d, [0, 0, 1.0])); M.append(mat(np.stack([x, d, np.cross(x, d)], 1), p))
    return hi, lv, f.torno(f.suave(np.array([(r, 0, y) for r, y in pf]), 160)[:, [0, 2]], 200, lambda U, V, a, y: .0022 * np.cos(a * 10) * passo(-.010, .004, y) * passo(.052, .040, y) - .0016 * passo(.0016, .0004, np.abs(y + .033)) - .0014 * (np.abs(np.sin(a * 12)) < .3) * (np.abs(y + .033) < .006)), f.torno_leve(pf, 12, quina=70), M


# ------------------------------ boards, posts, and how they are painted ------------------------------
def bloco(w, h, d, r=.004, talhas=None, passo_=.0035, veio_=0, faces='xXyYzZ'):
    """A block of joiner's work, its middle at the origin: (high, light). talhas: {face: (Talha, across metres from its middle to the picture's left,
    up from its middle to its foot)} — what is carved on it, let in: the field's ground stands under the block's face."""
    W, H, D = w / 2, h / 2, d / 2
    def rel(q, a, b):
        z = 0 * a; A = dict(corpo=0 * a, fio=0 * a, boca=0 * a, ouro=0 * a, outra=0 * a, campo=0 * a)
        if talhas and q in talhas:
            Ta, x0, y0 = talhas[q]; e = {'Z': (a, b), 'z': (a, b), 'X': (a, b), 'x': (a, b), 'Y': (a, -b), 'y': (a, b)}[q]
            x, y = e[0] - x0, e[1] - y0; F = Ta.F; on = (x > 0) & (x < Ta.W) & (y > 0) & (y < Ta.H); k = np.minimum.reduce([x, Ta.W - x, y, Ta.H - y]); hh, M = Ta.le(np.clip(x, 0, Ta.W - 1e-6), np.clip(y, 0, Ta.H)); z = np.where(on, passo(0, .003, k) * (hh - Ta.alto * .80), 0); A = {n: np.where(on, v, 0) for n, v in M.items()}; A['campo'] = passo(0, .0015, k) * on
        return z, A
    return f.caixa_alta(w, h, d, r, passo_, rel, 1400), f.caixa(w, h, d, r, faces=faces)


MASC = ('corpo', 'fio', 'boca', 'ouro', 'outra', 'campo')
def eixos(p, lista):
    """The grain's way of each point's piece: lista {id: axis}."""
    E = np.zeros((*p.shape, 3), F32); E[..., 1] = 1
    for k, e in lista.items(): E[p == k] = N_(v3(*e))
    return E


def carvalho(T, eixo, clara='#7d4f2b', escura='#2e1a0f', s=0, rug=.46):
    """Oak tarred and rubbed: brown nearly black in the cuts, honey where hands and knees go."""
    T.poe(t.madeira(T, eixo, clara, escura, .024, rug, s, .6)); return T


def pinta_talha(T, chao='vermelho', corpo='#96622f', outra='amarelo', on=1.0):
    """The carved fields: the ground in earth paint, the beasts in worn wood, the thin ribbons in yellow, the cuts black, the eyes and the beads gilt."""
    ca, co, fi, bo, ou, ot = [T[k] for k in ('campo', 'corpo', 'fio', 'boca', 'ouro', 'outra')]; fundo = T.sob(passo(.35, .65, ca) * passo(.55, .35, co), co) * on; T.poe(t.tinta_terra(T, '#74261a' if chao == 'vermelho' else COR[chao], .80, .34, '#3a2114', 3), fundo * .90); T.cor = t.mist(T.cor, T.cor * np.float32((.50, .42, .42)), fundo * (.35 + .65 * passo(.35, .65, t.ruido(T.P, .09, 14, 3)))); g = t.ruido(T.P, .03, 8, 3)
    T.cor = t.mist(T.cor, t.lin(corpo) * (.75 + .5 * g[..., None]), passo(.4, .6, co) * (1 - ot) * .62 * on); T.poe(t.tinta_terra(T, '#b07a2e' if outra == 'amarelo' else COR[outra], .62, .38, '#7a4a24', 5), passo(.45, .6, ot) * passo(.4, .6, co) * on * .85); T.poe(t.tinta_terra(T, COR['preto'], .7, .05, '#2e1a0f', 6), passo(.35, .75, fi) * on * .9); T.poe(t.tinta_terra(T, COR['vermelho'], .6, .1, '#6b4426', 7), passo(.4, .6, bo) * on); return passo(.42, .58, ou) * on


# ------------------------------ the wolf, whole ------------------------------
def _lobo(tam):
    h = .0060 if RASO else .0038; c, ca, cab, ore, de, ol = lobo_barro(h); pe = pelo_lobo(c, ca, cab); th, tl, bh, bl_, bM = torque(c, cab); Z = lambda m, **k: f.Malha(m.V, m.tri(), dict(m.A)).marca(**k); lobo = mat(None, (0, PLY, .045))
    bicho = f.junta(Z(c, dente=0), Z(ca, dente=0), Z(cab, dente=0), *[Z(q, dente=0) for q in pe], *[Z(q, dente=0, orelha=1) for q in ore], Z(de, dente=1)).move(lobo)
    lv = f.leve_de(bicho, 9600, .0056, angulo=64, peso=lambda V: np.where((V[:, 1] > 1.42) & (V[:, 2] > .30), .14, np.where((V[:, 1] < PLY + .11) & (V[:, 2] > .15), .55, 1.0)))
    W, D = .86, 1.56; Tl = corre(1.48, .135, 5, 900, .013, .030); Tf = Talha(.78, .135, 900, .013); fs = []; hs = []
    for v, x in ((True, .39), (False, .39)): a, b = grande_bicho(x if not v else 0, -.008, .39, v, 1.1); fs += a; hs += b
    Tf.tece(fs, (3, 4, 8, 9)); [Tf.fera(*q[:4], q[4]) for q in hs]; Co = corre(1.6, .030, 16, 900, .006, .1, corda=True)
    pl, ll = bloco(W, .165, D, .004, {'X': (Tl, -.74, -.0675), 'x': (Tl, -.74, -.0675), 'Z': (Tf, -.39, -.0675), 'z': (Tf, -.39, -.0675)}, .0032); pb, lb = bloco(W + .04, .050, D + .04, .008, None, .008, faces='xXYzZ'); pt, lt = bloco(W + .04, .055, D + .04, .012, {'X': (Co, -.8, -.017), 'x': (Co, -.8, -.017), 'Z': (Co, -.45, -.017), 'z': (Co, -.45, -.017)}, .0034)
    p = [Peca('lobo', bicho, lv, id=1, gaiola=.022, modelo='e'), Peca('torque', th.move(lobo), tl.move(lobo), id=2, gaiola=.012, peso=1.2, modelo='e'), Peca('botao', bh, bl_, [lobo @ q for q in bM], id=2, gaiola=.008, peso=1.4, modelo='e'), Peca('plinto', pl, ll, [mat(None, (0, .050 + .0825, 0))], id=3, gaiola=.010, peso=1.1, modelo='e'), Peca('pe', pb, lb, [mat(None, (0, .025, 0))], id=4, gaiola=.008, peso=.6, modelo='e'), Peca('tampo', pt, lt, [mat(None, (0, PLY - .0275, 0))], id=5, gaiola=.010, peso=.62, modelo='e')]
    dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) for q in p)), flush=True); return p, f.grava(p, tam, (*MASC, 'olho', 'dente', 'orelha'), ao_longe=.5, ao_perto=.035), dens, ol


def queixo(ls):
    """The far few points under the jaw stood out as a box's corner: drawn up to the round of the chin (its relief stays as it was baked)."""
    for V, *_ in ls: m = (V[:, 1] < 1.388) & (V[:, 1] > 1.33) & (V[:, 2] > .548) & (np.abs(V[:, 0]) < .055); V[m, 1] = 1.388 - (1.388 - V[m, 1]) * .30; V[m, 2] += .006
    return ls


@feito
def lobo(tam=2048):
    p, m, dens, ol = assado('lobo', lambda: _lobo(lado_(tam))); T = t.Tela(m, dens); P = T.P; bi = T.id(1); carvalho(T, eixos(T.ids, {3: (0, 0, 1), 4: (0, 0, 1), 5: (0, 0, 1)}), '#7a5133', '#432a1a'); T.poe(t.madeira(T, (0, 1, 0), '#7a5031', '#5a381f', .013, .44, 0, .6), bi); n = t.ruido(P, .16, 1, 3)
    fi = T['fio'] * bi; T.cor = t.mist(T.cor, T.cor * .30, passo(.25, .8, fi) * .8); T.suja('#120a06', .72, .16); T.gasta(.95, 2.0, -.14, bi); T.gasta(.4, 1.4, mask=1 - bi)
    ou = pinta_talha(T, 'vermelho', on=1 - bi); V = (P - np.float32((0, PLY, .045)) - np.float32(CAB[:3, 3])) @ np.float32(CAB[:3, :3]) / np.float32(1.24 ** 2); Va = V.copy(); Va[..., 0] = np.abs(Va[..., 0]); cab = bi * (np.linalg.norm(V, axis=-1) < .34)
    osso = np.maximum(T['dente'] * bi, 0); T.poe(t.marfim(T, '#d9c7a0', '#7a5226', .42), osso)
    nz = cab * passo(.252, .260, V[..., 2]) * passo(-.022, -.012, V[..., 1]) * (1 - osso); T.poe((t.lin('#120d0b') * np.ones_like(P), .22, 0.0, 0.0), nz)
    gz = np.zeros_like(bi); Q = P - np.float32((0, PLY, .045)); Qa = np.abs(Q[..., 0])
    for cx, cz, y, e in ((.148, .435, .044, 1.0), (.250, .140, .040, .94)): gz = np.maximum(gz, bi * passo(cz + .046 * e, cz + .050 * e, Q[..., 2] - .018 * (np.abs(Qa - cx) < .0325 * e)) * (np.abs(Qa - cx) < .075) * (Q[..., 1] < y + .012) * (Q[..., 2] < cz + .10))
    T.poe(t.marfim(T, '#cdb88e', '#6a4622', .45, 2), gz)
    c, r = ol[0]; d0 = N_(v3(.52, .10, .85)); lx = N_(np.cross([0, 1, 0], d0)); ly = np.cross(d0, lx); e = Va - np.float32(c); q = np.linalg.norm(e, axis=-1) / r; ea, eb = e @ np.float32(lx) / r, e @ np.float32(ly) / r; fr = cab * ((e @ np.float32(d0)) > 0) * passo(1.045, 1.015, q); T.cor = t.mist(T.cor, T.cor * .25, cab * passo(1.0, 1.04, q) * passo(1.30, 1.10, q)); di = np.hypot(ea - .02, eb - .04)
    ou = np.maximum(ou, np.maximum(T.id(2), np.maximum(passo(.4, .6, T['olho']) * bi, fr))); T.poe(t.ouro(T, rug=.30, falha=.02), np.clip(ou, 0, 1)); T.poe((t.lin('#0a0705') * np.ones_like(P), .12, 0.0, 0.0), fr * passo(.34, .29, di))
    guarda('lobo', dict(lobo=dict(t=T.fim(ao=.95))), {'estatua': dict(lods=queixo(f.lods(p, frac=.17)), anc=None)})


# ------------------------------ the beast's head that ends a bar, a post, a foot ------------------------------
OLHO = v3(.122, .110, .195)
def dragao(k=1.0):
    """A dragon's head, clay, one long at k 1: its neck rises to the origin, it looks along +Z; the nose and the lip curled, the crest thrown back."""
    P = [T_([(0, -.56, -.10), (0, -.28, -.13), (0, .00, -.05), (0, .06, .08)], [.128, .132, .145, .155]), C_((0, .055, .12), (0, .070, .50), .128, .080, .05), T_([(0, .080, .46), (0, .13, .60), (0, .235, .655), (0, .315, .590), (0, .285, .510), (0, .230, .520)], [.082, .068, .056, .050, .044, .036], .03)]
    P += [T_([(0, -.080, .04), (0, -.155, .26), (0, -.150, .44), (0, -.215, .56), (0, -.310, .535), (0, -.300, .455)], [.100, .080, .062, .050, .042, .032], .04), tira(f.Tubo([(0, -.050, .60), (0, -.058, .38), (0, -.030, .16)], [.040, .036, .014], 60, achata=((0, 1, 0), .55)), .015)]
    P += [T_([(0, .195, .16), (0, .235, .00), (0, .200, -.17), (0, .060, -.27), (0, -.14, -.275), (0, -.32, -.215)], [.020, .044, .050, .048, .040, .016], .03)]
    for s in (1, -1):
        P += [T_([(.050 * s, .170, .33), (.115 * s, .205, .21), (.150 * s, .225, .04), (.165 * s, .300, -.12), (.150 * s, .415, -.17), (.120 * s, .440, -.08), (.115 * s, .375, -.045)], [.018, .040, .048, .052, .048, .042, .034], .012), tira(f.Sphere((.155 * s, .110, .195), .064), .015), u(f.Sphere(OLHO * [s, 1, 1], .056), .001)]
        P += [T_([(.150 * s, .078, .110), (.162 * s, .052, .19), (.132 * s, .078, .285)], [.012, .018, .010], .004), T_([(.152 * s, .060, .05), (.165 * s, -.02, .02), (.150 * s, -.10, .06), (.130 * s, -.08, .13), (.140 * s, -.03, .10)], [.018, .028, .028, .022, .014], .015)]
        P += [tira(f.Sphere((.052 * s, .155, .560), .020), .01), u(f.RoundCone(v3(.050 * s, .005, .42), v3(.046 * s, -.105, .435), .026, .005), .002), u(f.RoundCone(v3(.046 * s, -.095, .36), v3(.044 * s, .000, .365), .022, .005), .002), u(f.RoundCone(v3(.052 * s, .000, .28), v3(.052 * s, -.055, .285), .018, .005), .002)]
    return [u(f.Movido(P, mat(None, (0, 0, 0), k)))] if k != 1 else P


def cabecinha(k, tri=420, h=.011):
    """→ (high, light) of a head k metres long."""
    a = f.barro(dragao(), h * (1.8 if RASO else 1), it=1); V = np.abs(a.V * [1, 0, 0]) + a.V * [0, 1, 1]; e = np.linalg.norm(V - OLHO, axis=1); a.marca(ouro=passo(.0615, .0585, e) * passo(.018, .022, np.linalg.norm((V - OLHO) * [0, 1, 1], axis=1)), fio=passo(.022, .018, np.linalg.norm((V - OLHO) * [0, 1, 1], axis=1)) * (e < .0615)); M = mat(None, (0, 0, 0), k); l = f.leve_de(a, tri, .016, angulo=125, peso=lambda V: np.where(V[:, 2] > .0, .7, 1.2)); l = l.move(M); l.uv = l.uv * k; return a.move(M), l     # (its picture's metres shrink with it)


# ------------------------------ iron: bars, twisted, their ends rolled ------------------------------
def rala(C, ang=.30, dmax=.14):
    """A path's few points: one at each ang of turning, and none further than dmax from the last."""
    C = np.asarray(C, float); T = N_(np.diff(C, axis=0)); k = [0]; a = d = 0
    for i in range(1, len(C) - 1):
        a += math.acos(np.clip(T[i - 1] @ T[i], -1, 1)); d += np.linalg.norm(C[i] - C[i - 1])
        if a > ang or d > dmax: k.append(i); a = d = 0
    return C[k + [len(C) - 1]]


def barra(C, l, torce=None, fim=None, up=None, chata=1.0, n=5, ang=.32, dmax=.14, liso=True):
    """A wrought bar along C, square, l metres thick (chata: its other side over that): torce (from, to, turns) where it is twisted; fim (from its
    end, thickness there) tapers it. → (high, light)."""
    C = np.asarray(C, float); C = f.suave(C, 30 * len(C)) if liso else C; L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); C = f.reparte(C, max(12, int(L / .0022))); t_ = np.linspace(0, 1, len(C)); a = np.arange(28) * TAU / 28; q = (np.abs(np.cos(a)) ** 5 + np.abs(np.sin(a)) ** 5) ** (-1 / 5); sec = np.stack([np.cos(a) * q, np.sin(a) * q * chata], 1) * l / 2
    e = np.ones(len(C)); g = np.zeros(len(C))
    for i, k in (fim or ()): e *= np.interp(t_, [0, i], [k, 1]) if i < .5 else np.interp(t_, [i, 1], [1, k])
    if torce: x = np.clip((t_ - torce[0]) / (torce[1] - torce[0]), 0, 1); g = x * torce[2] * TAU; e = e * (1 + .10 * passo(0, .04, x) * passo(1, .96, x))
    hi = f.varre(sec, C, e, up=up, giro=g, relevo=lambda U, V: .0006 * np.sin(U * 61 + 2 * np.sin(U * 23)) * np.sin(V * 90)); b = rala(C, ang, dmax); i = spatial.cKDTree(C).query(b)[1]; r = redondo(n, l * (.56 if torce or n > 4 else .70), chata); return hi, f.fecha_normais(f.varre(r, b, e[i], up=up, giro=PI / 4 if n == 4 else None), 125)     # (a round normal on few sides: the relief draws the corners, and the points weigh half)


def redondo(n, r, c=1.0): a = np.arange(n) * TAU / n; return np.stack([np.cos(a) * r, np.sin(a) * r * c], 1)
def rolo(cx, cy, r, a0, voltas, n=60, miolo=.22): return mo.espiral(cx, cy, r, r * miolo, a0, voltas, n)        # (a scroll from its rim to its eye)
def no_plano(q, ang=0.0): q = np.asarray(q, float); return np.stack([q[:, 0] * math.sin(ang), q[:, 1], q[:, 0] * math.cos(ang)], 1)   # ((radius, height) → the plane that stands at ang round the axis)
def par(p): return [q[0] for q in p], f.junta(*[q[1] for q in p])
def anel(r, y, l, chata=1.0, n=5, m=26): a = np.linspace(0, TAU, 220, endpoint=False); at = lambda a: np.stack([np.sin(a) * r, 0 * a + y, np.cos(a) * r], 1); s = redondo(24, 1); q = (np.abs(s[:, 0]) ** 5 + np.abs(s[:, 1]) ** 5) ** (-1 / 5); s = s * q[:, None] * [l / 2 * chata, l / 2]; return f.varre(s, at(a), up=(0, 1, 0), fecha=True), f.varre(redondo(n, l * .56) * [chata, 1], np.concatenate([at(np.linspace(0, TAU, m + 1))]), up=(0, 1, 0), tampas=False)


def carvoes(r, n=70, h=.030, seed=3, w=None):
    """A bed of coals heaped in a dish of radius r (or w × r): (high, light)."""
    rs = np.random.default_rng(seed); P = []
    for i in range(n): a, q = rs.uniform(0, TAU), math.sqrt(rs.uniform(0, 1)); x, z = q * math.sin(a) * (w or r), q * math.cos(a) * r; k = rs.uniform(.020, .040); P.append(u(f.RBox(v3(x, h * (1 - q * q) + rs.uniform(-.006, .008), z), (k, k * .62, k * .75), .008, f.rot_y(rs.uniform(0, TAU)) @ f.rot_x(rs.uniform(-.7, .7)) @ f.rot_z(rs.uniform(-.6, .6))), .003))
    P.append(u(f.Ellipsoid(v3(0, -.012, 0), ((w or r) * 1.04, h + .010, r * 1.04)), .01)); a = f.barro(P, .0035 if not RASO else .006, it=1); return a, f.leve_de(a, 260, .012, angulo=75)


def _braseiro():
    """The twisted basket on four legs: they run in to a bound waist and open again as a tulip; four beasts look out of its rim."""
    p = []; R = f.giros(4, PI / 4); per = np.concatenate([rolo(.285, .052, .040, -PI / 2, -1.35)[::-1], [(.245, .016), (.205, .085), (.150, .230), (.092, .400), (.058, .520), (.070, .610), (.130, .690), (.212, .775), (.256, .860), (.276, .935), (.294, .985)]]); hi, lv = barra(no_plano(per), .026, (.30, .56, 2.4), n=6, ang=.50, dmax=.16, fim=((.08, .55),)); p.append(Peca('perna', hi, lv, R, id=1, gaiola=.010, peso=1.0, modelo='b'))
    cs = np.concatenate([[(.040, .560), (.075, .620), (.150, .672), (.225, .760), (.262, .860), (.272, .945), (.292, 1.010)], rolo(.3185, 1.040, .024, PI * 1.05, 1.2, 40)]); hi, lv = barra(no_plano(cs), .0145, (.22, .66, 2.2), n=5, ang=.74, dmax=.16); V = [mat(rot_y(PI / 4 + k * PI / 8)) for k in range(16) if k % 4]
    p.append(Peca('vara', hi, lv, V, id=1, gaiola=.007, modelo='b'))
    for nome, r, y, l, ch in (('aro1', .272, .930, .022, .55), ('aro2', .205, .735, .020, .6)): a, b = anel(r, y, l, ch); p.append(Peca(nome, a, b, id=1, gaiola=.006, modelo='b'))
    a, b = cabecinha(.155, 400); p.append(Peca('fera', a, b, [mat(rot_y(PI / 4 + k * PI / 2)) @ mat(rot_x(.15), (0, 1.020, .292)) for k in range(4)], id=2, gaiola=.008, peso=1.7, modelo='b'))
    pr = lambda q: [(max(r, .0001), y) for r, y in q]; am = [(.030, .488), (.066, .494), (.078, .512), (.066, .530), (.072, .546), (.060, .560), (.030, .566)]; dn = f.perfil(('p', *am[0]), *[('c', *q) for q in am[1:-1]], ('p', *am[-1])) if False else (f.suave(np.array([(r, 0, y) for r, y in am]), 60)[:, [0, 2]], am); co = lambda U, V, a, y: .0035 * np.abs(np.sin(a * 9 + y * 160)); p.append(Peca('cinta', f.torno(dn[0], 240, co), f.torno_leve(am, 12, quina=60), id=1, gaiola=.006, modelo='b'))
    pt = [(.012, .690), (.120, .700), (.200, .738), (.236, .790), (.244, .800), (.236, .806), (.224, .796)]; p.append(Peca('prato', f.torno(f.suave(np.array([(r, 0, y) for r, y in pt]), 120)[:, [0, 2]], 260, lambda U, V, a, y: .0012 * np.sin(U * 90 + 3 * np.sin(V * 70))), f.torno_leve(pt, 20, quina=70), id=1, gaiola=.006, peso=.6, modelo='b')); a, b = carvoes(.205); M = mat(None, (0, .800, 0)); p.append(Peca('brasa', a.move(M), b.move(M), id=5, gaiola=.012, peso=.9, modelo='b')); return p, dict(fogo=(0, .86, 0))


def vela(h=.13, r=.0175, m='', lados=14):
    """A soapstone cup on its iron plate and the wax candle in it, run down on one side, its wick: (pieces, the wick's tip)."""
    cp = [(.014, -.018), (.030, -.014), (.046, .004), (.051, .026), (.048, .034), (.043, .033), (.038, .018), (.016, .012)]; d = f.suave(np.array([(q, 0, y) for q, y in cp]), 90)[:, [0, 2]]; tr = lambda U, V, a, y: .0016 * np.where(np.abs(y - .012) < .008, np.cos(a * 14), 0) - .0008 * np.abs(np.sin(a * 40 + y * 300))
    y = np.linspace(.010, .010 + h, 90); rs = np.random.default_rng(4); prof = np.stack([r * (1 + .10 * np.exp(-((y - .02) / .014) ** 2)) + 0 * y, y], 1); topo = np.stack([np.linspace(r, .003, 12), .010 + h + .003 - .007 * np.sin(np.linspace(0, PI, 12))], 1); pf = np.concatenate([prof, topo[1:]])
    def cera(U, V, a, yy):
        z = 0 * a
        for k in range(7): c0, l, w = rs.uniform(-PI, PI), rs.uniform(.3, .95) * h, rs.uniform(.12, .22); da = (a - c0 + PI) % TAU - PI; fo = .010 + h - l; b = np.exp(-(da / w) ** 2) * passo(fo - .002, fo + .010, yy) * (1 + 1.0 * np.exp(-((yy - fo - .005) / .006) ** 2)); z = np.maximum(z, b)
        return z * .0038 * (yy < .010 + h + .001)
    lp = [(r * 1.14, .010), (r * 1.06, .010 + h * .5), (r * 1.02, .010 + h - .002), (.003, .010 + h - .001)]; pv = f.varre(redondo(8, .0016), f.suave(np.array([(0, .008 + h, 0), (.0006, .017 + h, 0), (.0022, .024 + h, .0006)]), 14)); pvl = f.varre(redondo(3, .0018), [(0, .008 + h, 0), (.0022, .024 + h, .0006)])
    return [Peca('copo' + m, f.torno(d, 260, tr), f.torno_leve(cp[1:-1], lados, quina=60), id=3, gaiola=.005, peso=1.3), Peca('cera' + m, f.torno(pf, 200, cera), f.torno_leve(lp, 10 if lados < 20 else 16, quina=60), id=4, gaiola=.006, peso=1.2), Peca('pavio' + m, pv, pvl, id=6, gaiola=.003, peso=.8, sombra=False)], v3(.0022, .026 + h, .0006)


def _lampadario(velas, ponta):
    p = []; R = f.giros(3, PI); pe = np.concatenate([rolo(.186, .034, .027, -PI / 2, -1.3, 50)[::-1], [(.160, .020), (.110, .070), (.055, .125), (.014, .175)]]); hi, lv = barra(no_plano(pe), .026, n=6, ang=.32, fim=((.12, .55),)); p.append(Peca('pe', hi, lv, R, id=1, gaiola=.009, modelo='l'))
    hi, lv = barra([(0, .150, 0), (0, .5, 0), (0, .9, 0), (0, 1.330, 0)], .025, (.06, .36, 3.2), n=6, dmax=.7); h2, _ = barra([(0, .150, 0), (0, .5, 0), (0, .9, 0), (0, 1.330, 0)], .025, (.62, .94, 3.2), n=6); C = hi.V; hi = f.junta(*[barra([(0, a, 0), (0, (a + b) / 2, 0), (0, b, 0)], .025, q, n=6)[0] for a, b, q in ((.150, .660, (.08, .92, 4)), (.840, 1.330, (.08, .92, 4)))]); p.append(Peca('haste', hi, f.junta(f.varre(redondo(6, .0150), [(0, .15, 0), (0, .66, 0)]), f.varre(redondo(6, .0150), [(0, .84, 0), (0, 1.33, 0)])), id=1, gaiola=.007, modelo='l'))
    t_ = np.linspace(0, 1, 60); ces = np.stack([(.006 + .046 * np.sin(t_ * PI) ** .8) * np.sin(t_ * TAU * .75), .655 + .190 * t_, (.006 + .046 * np.sin(t_ * PI) ** .8) * np.cos(t_ * TAU * .75)], 1); hi, lv = barra(ces, .0105, n=5, ang=.27, liso=False); p.append(Peca('cesto', hi, lv, f.giros(4), id=1, gaiola=.005, modelo='l'))        # (the smith's basket: four rods let loose and wound)
    no = [(.012, -.014), (.024, -.010), (.027, 0), (.024, .010), (.012, .014)]; p.append(Peca('no', f.torno(f.suave(np.array([(r, 0, y) for r, y in no]), 40)[:, [0, 2]], 120, lambda U, V, a, y: .0014 * np.cos(a * 12)), f.torno_leve(no, 12, quina=70), [mat(None, (0, y, 0)) for y in (.190, .652, .846, 1.285)], id=1, gaiola=.005, modelo='l'))
    br = np.concatenate([[(.010, 1.150), (.050, 1.130), (.105, 1.140), (.146, 1.190), (.163, 1.272)]]); hi, lv = barra(no_plano(br), .0185, (.30, .72, 1.5), n=5, ang=.34, dmax=.09); p.append(Peca('braco', hi, lv, R, id=1, gaiola=.007, modelo='l')); vo = np.concatenate([[(.060, 1.131), (.075, 1.165), (.098, 1.196)], rolo(.0850, 1.222, .024, -.6, 1.3, 40)]); hi, lv = barra(no_plano(vo), .0105, n=5, ang=.38); p.append(Peca('voluta', hi, lv, R, id=1, gaiola=.005, modelo='l'))
    M = [mat(rot_y(PI + k * TAU / 3)) @ mat(None, (0, 1.285, .163)) for k in range(3)]; a, b = cabecinha(.150, 1500); p.append(Peca('fera_l', a, b, [mat(rot_x(.10), (0, 1.415, .012))], id=2, gaiola=.008, peso=1.5, modelo='l')); return p, M, {'bico%d' % (k + 1): tuple((m[:3, :3] @ ponta + m[:3, 3]).round(4)) for k, m in enumerate(M)}


def _roda(velas, ponta):
    """The hanging wheel, ⌀ 1.8: its hoop carved with a running beast, four twisted spokes to an eye, eight candles, four rods up to one ring."""
    p = []; Ra = .860; L = Ra * PI / 4; Tc = corre(L, .104, 3, 1000, .0075, .018); n = 560; a = np.linspace(-PI / 8, PI / 8, n); sec = np.array([(.056, -.007), (.056, .007), (-.056, .007), (-.056, -.007)]); per = f.reparte(np.concatenate([sec, sec[:1]]), 150)
    X = (a / (PI / 4) + .5) * L; A_, V_ = np.meshgrid(a, np.arange(150), indexing='ij'); y = per[V_, 0]; e = per[V_, 1]; x, _ = np.meshgrid(X, np.arange(150), indexing='ij'); hh, M_ = Tc.le(np.clip(x, 0, L - 1e-6), y + .052); fora = (e > .0069) & (np.abs(y) < .0515); dz = np.where(fora, hh - .004, 0) + np.where(np.abs(y) > .0515, .0030, 0) * np.sign(e); r = Ra + e + dz; g = f.grade(np.stack([r * np.sin(A_), y, r * np.cos(A_)], -1), fecha_v=False, A={k: np.where(fora, v, 0).ravel() for k, v in M_.items()}); g = g if np.einsum('ij,ij', g.normais(), g.V * [1, 0, 1]) > 0 else f.Malha(g.V, g.F[:, ::-1], g.A)
    al = np.linspace(-PI / 8, PI / 8, 7); ls = []; u0 = 0
    for k in range(4):
        q0, q1 = [(.056, .010), (-.056, .010), (-.056, -.008), (.056, -.008)][k], [(-.056, .010), (-.056, -.008), (.056, -.008), (.056, .010)][k]; w_ = math.hypot(q1[0] - q0[0], q1[1] - q0[1]); P = np.stack([np.stack([(Ra + q[1]) * np.sin(al), 0 * al + q[0], (Ra + q[1]) * np.cos(al)], 1) for q in (q0, q1)], 1); m = f.grade(P, uv=np.stack(np.meshgrid(al * Ra + 1, [u0, u0 + w_], indexing='ij'), -1)); c = m.V.mean(0); nn = m.normais().mean(0); alvo = v3(0, [0, -1, 0, 1][k], [1, 0, -1, 0][k]); m = m if nn @ alvo > 0 else f.Malha(m.V, m.F[:, ::-1], uv=m.uv); ls.append(f.fecha_normais(m, 30)); u0 += w_ + .01
    p.append(Peca('aro', g, f.junta(*ls), f.giros(8), id=1, gaiola=.007, peso=1.15, modelo='r')); hi, lv = barra([(0, 0, .055), (0, 0, .3), (0, 0, .6), (0, 0, .855)], .022, (.14, .86, 5), n=5, dmax=.9); p.append(Peca('raio', hi, lv, f.giros(4), id=1, gaiola=.007, modelo='r'))
    bo = [(.010, -.085), (.026, -.070), (.030, -.052), (.022, -.040), (.052, -.026), (.066, 0), (.052, .026), (.024, .036), (.010, .044)]; p.append(Peca('olho', f.torno(f.suave(np.array([(r, 0, y) for r, y in bo]), 120)[:, [0, 2]], 260, lambda U, V, a, y: .0030 * np.abs(np.cos(a * 6 + y * 40)) * (np.abs(y) < .024)), f.torno_leve(bo, 14, quina=60), id=1, gaiola=.007, modelo='r'))
    s1 = v3(0, .056, Ra); s2 = v3(0, 1.200, .028); hi, lv = barra([s1, s1 + (s2 - s1) * .33, s1 + (s2 - s1) * .66, s2], .0165, (.10, .90, 9), n=4, dmax=2); G = f.giros(4); p.append(Peca('tirante_r', hi, lv, G, id=1, gaiola=.006, modelo='r')); ar = np.linspace(0, TAU, 60); el = f.varre(redondo(12, .0075), np.stack([0 * ar[:-1], 1.235 + .042 * np.cos(ar[:-1]), .042 * np.sin(ar[:-1])], 1), fecha=True); ell = f.varre(redondo(5, .0078), np.stack([0 * ar[::5], 1.235 + .042 * np.cos(ar[::5]), .042 * np.sin(ar[::5])], 1), tampas=False); p.append(Peca('argola', el, ell, id=1, gaiola=.005, modelo='r'))
    a, b = cabecinha(.165, 520); p.append(Peca('fera_r', a, b, [mat(rot_y(k * PI / 2)) @ mat(None, (0, .080, Ra + .004)) @ mat(rot_x(-.05)) for k in range(4)], id=2, gaiola=.007, peso=1.4, modelo='r'))
    br = barra(no_plano([(.852, -.020), (.815, -.030), (.795, .010), (.800, .046)]), .0140, n=4, ang=.6); G8 = [mat(rot_y(PI / 8 + k * PI / 4)) for k in range(8)]; p.append(Peca('suporte', *br, G8, id=1, gaiola=.005, modelo='r')); M = [g @ mat(None, (0, .062, .800)) for g in G8]
    return p, M, {**{'bico%d' % (k + 1): tuple((m[:3, :3] @ ponta + m[:3, 3]).round(4)) for k, m in enumerate(M)}, 'gancho': (0, 1.277, 0)}


def _ferros(tam):
    b, ab = _braseiro(); vs, po = vela(.165, .0185, '', 22); l, Ml, al = _lampadario(vs, po); vr, pr = vela(.105, .022, 'r'); r, Mr, ar = _roda(vr, pr)
    for q in vs: q.vezes = Ml; q.modelo = 'l'
    for q in vr: q.vezes = Mr; q.modelo = 'r'
    P = dict(braseiro=b, lampadario=l + vs, **{'roda-luz': r + vr}); tudo = [q for v in P.values() for q in v]; dens = f.empacota(tudo, tam, 3); print('  densidade %.0f pontos/m, tri %s' % (dens, {k: sum(len(q.leve.tri()) * len(q.vezes) for q in v) for k, v in P.items()}), flush=True); return P, f.grava(tudo, tam, MASC, ao_longe=.18, ao_perto=.018), dens, {'braseiro': ab, 'lampadario': al, 'roda-luz': ar}


def forjado(T, on, s=0):
    """Wrought iron: blue-black from the fire, scaled, rubbed bright on its edges."""
    T.poe(t.ferro(T, (.120, .114, .108), .46, s), on); n = t.ruido(T.P, .05, 11 + s, 3); T.cor = t.mist(T.cor, T.cor * np.float32((1.25, .86, .62)), on * passo(.55, .8, n) * .5); return on


@feito
def ferros(tam=1024):
    P, m, dens, anc = assado('ferros', lambda: _ferros(lado_(tam))); T = t.Tela(m, dens); fe = T.id(1) + T.id(2); T.poe(t.ferro(T), np.ones_like(fe)); forjado(T, np.ones_like(fe)); T.suja('#0c0908', .55, .10, mask=fe); a = passo(.25, 1.25, T.aresta) * fe; T.cor = t.mist(T.cor, np.float32((.46, .43, .40)), a * .75); T.rug = t.mist(T.rug, .28 + 0 * T.rug, a); T.cor = t.mist(T.cor, T.cor * .35, passo(.4, .7, T['campo']) * passo(.6, .4, T['corpo']) * fe)
    T.poe(t.ouro(T, rug=.32, falha=.03), T.id(2) * passo(.4, .6, T['ouro']))
    T.poe(t.pedra(T, '#7d7a70', '#4c4a44', .03, .62, .0005, 2), T.id(3)); T.suja('#1c1815', .5, .10, mask=T.id(3)); ce = T.id(4); g = t.ruido(T.P, .02, 5, 3); T.poe((t.lin('#d9c08c') * (.86 + .22 * g[..., None]), .42 + .1 * g, 0.0, 0.0), ce); T.suja('#8a5a24', .5, .2, mask=ce); T.poe((t.lin('#15100d') * np.ones_like(T.P), .9, 0.0, 0.0), T.id(6))
    br = T.id(5); n = t.ruido(T.P, .012, 7, 3); T.poe((t.mist(t.lin('#171312') * np.ones_like(T.P), t.lin('#8d8780'), passo(.52, .75, n) * passo(-.1, .8, T.aresta)), .92, 0.0, 0.0), br); T.cor = t.mist(T.cor, t.lin('#a5300c'), br * passo(.55, .15, T.AO) * .85)
    guarda('ferros', dict(ferros=dict(t=T.fim(ao=.9))), {k: dict(lods=f.lods(v, frac=.17), anc=anc[k]) for k, v in P.items()})


# ------------------------------ the long hearth ------------------------------
def _lar(tam):
    """3.2 × 1.0 × .3: a kerb of dressed slabs, the ones in the middle carved; a bed of coals and ash; half-burnt logs on two fire-dogs."""
    p = []; bruto = lambda s: (lambda P: None); rs = np.random.default_rng(5); wL, wE, H = .795, .74, .285
    def laje(w, h, d, talha=None, seed=1):
        def rel(q, a, b):
            c = {'x': 1, 'X': 2, 'y': 3, 'Y': 4, 'z': 5, 'Z': 6}[q]; r = lambda e, k: t.ruido(np.stack([a, b, 0 * a + c + seed * 7], -1).astype(F32), e, k, 3); z = (r(.10, 1) - .5) * .012 + (r(.022, 2) - .5) * .0050; A = {k: 0 * a for k in MASC}
            if talha is not None and q in 'Zz': F = talha; x, y = a + F.W / 2, b + F.H / 2; on = (x > 0) & (x < F.W) & (y > 0) & (y < F.H); k = np.minimum.reduce([x, F.W - x, y, F.H - y]); hh, M = talha.le(np.clip(x, 0, F.W - 1e-6), np.clip(y, 0, F.H)); z = np.where(on, z * passo(.004, 0, k) + z * .3 * passo(0, .004, k) + passo(0, .004, k) * (hh - talha.alto * .85), z); A = {n: np.where(on, v, 0) for n, v in M.items()}; A['campo'] = passo(0, .0015, k) * on
            return z, A
        return f.caixa_alta(w, h, d, .012, .0038, rel, 700), f.caixa(w, h, d, .012, faces='XxYZz')
    Ta = Talha(.70, .20, 800, .017, conta=.030); fs, hs = grande_bicho(.115, .012, .46, False, 1.08); Ta.tece(fs, (3, 4)); [Ta.fera(*q[:4], q[4]) for q in hs]; Tb = corre(.70, .20, 2, 800, .017, .030)
    A1 = laje(wL, H, .155, Ta, 1); A2 = laje(wL, H, .150, Tb, 2); A3 = laje(.66, H, .150, Tb, 3); y = H / 2 - .003
    lad = lambda x, rot: mat(rot_y(rot), (x, y, .421 if not rot else -.421))
    p.append(Peca('laje1', *A1, [lad(-.402, 0), lad(.402, 0) @ ES if False else lad(-1.202 + 1.6, 0), lad(-.402, PI), lad(.402, PI)], id=1, gaiola=.014, modelo='f')); p.append(Peca('laje2', *A2, [lad(-1.200, 0), lad(1.200, 0), lad(-1.200, PI), lad(1.200, PI)], id=1, gaiola=.014, modelo='f')); p.append(Peca('laje3', *A3, [mat(rot_y(PI / 2), (1.522, y - .008, 0)), mat(rot_y(-PI / 2), (-1.522, y - .008, 0))], id=1, gaiola=.014, modelo='f'))
    # the bed: coals thrown, ash between them, higher along the middle
    P = [u(f.RBox(v3(0, .085, 0), (1.448, .045, .348), .01))]; P[0] = u(f.Ellipsoid(v3(0, .055, 0), (1.62, .085, .46)))
    for i in range(330): x, z = rs.uniform(-1.42, 1.42), rs.normal(0, .16); z = np.clip(z, -.32, .32); k = rs.uniform(.022, .048); y0 = .055 + .085 * math.sqrt(max(0, 1 - (x / 1.62) ** 2 - (z / .46) ** 2)); P.append(u(f.RBox(v3(x, y0 + rs.uniform(-.004, .012), z), (k, k * .6, k * .72), .009, f.rot_y(rs.uniform(0, TAU)) @ f.rot_x(rs.uniform(-.7, .7)) @ f.rot_z(rs.uniform(-.6, .6))), .003))
    x = np.linspace(-1.450, 1.450, 420 if RASO else 900); z = np.linspace(-.350, .350, 110 if RASO else 230); X, Z = np.meshgrid(x, z, indexing='ij'); Y = f.altura([f.Movido(P, mat(rot_x(-PI / 2) if False else np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])))], X, -Z if True else Z, .30, 0.0); Y = np.maximum(np.nan_to_num(Y), .05); hi = f.grade(np.stack([X, Y, Z], -1), vira=True); hi = hi if hi.normais()[:, 1].mean() > 0 else f.Malha(hi.V, hi.F[:, ::-1])
    k = 14; j = 7; ix, iz = np.linspace(0, len(x) - 1, k * 2 + 1).astype(int), np.linspace(0, len(z) - 1, j).astype(int); Yl = nd.gaussian_filter(Y, 6)[np.ix_(ix, iz)]; lv = f.grade(np.stack([X[np.ix_(ix, iz)], Yl, Z[np.ix_(ix, iz)]], -1), uv=np.stack([X[np.ix_(ix, iz)], Z[np.ix_(ix, iz)]], -1), vira=True); lv = lv if lv.normais()[:, 1].mean() > 0 else f.Malha(lv.V, lv.F[:, ::-1], uv=lv.uv); p.append(Peca('leito', hi, lv, id=5, gaiola=.035, peso=.62, modelo='f'))
    def tora(L, r, sd):
        q = np.random.default_rng(sd); c = f.suave(np.array([(-L / 2, 0, 0), (-L / 6, q.uniform(-.015, .015), q.uniform(-.02, .02)), (L / 6, q.uniform(-.015, .015), q.uniform(-.02, .02)), (L / 2, 0, 0)]), 260); tt = np.linspace(0, 1, 260); e = (1 - .18 * tt) * (1 - .38 * passo(.30, .0, tt) - .20 * passo(.72, 1, tt)); a = np.arange(96) * TAU / 96
        def rel(U, V): b = V / (TAU * r) * TAU; n = t.ruido(np.stack([U * .28, np.cos(b) * r, np.sin(b) * r], -1).astype(F32), .016, sd, 3); q1 = passo(.35 * L, .0, U); z = (n - .5) * .014 * (1 - q1) ; c2 = np.abs(np.sin(U * 75 + 1.5 * np.sin(b * 2))) * np.abs(np.sin(b * 5 + 1.2 * np.sin(U * 30))); return z - q1 * .010 * passo(.30, .05, c2)
        return f.varre(redondo(96, r), c, e, relevo=rel, A=dict(outra=passo(.42, .05, tt))), f.varre(redondo(8, r), c[[0, 60, 130, 200, 259]], e[[0, 60, 130, 200, 259]])
    T1 = tora(1.05, .058, 1); T2 = tora(.92, .049, 2); T3 = tora(.80, .064, 3); L_ = lambda x, y, z, ry, rz=0, rx=0: mat(rot_y(ry) @ rot_z(rz) @ rot_x(rx), (x, y, z))
    p.append(Peca('tora1', *T1, [L_(-.42, .225, .075, .10, -.03), L_(.52, .235, -.085, PI + .13, .04, 2)], id=3, gaiola=.016, modelo='f')); p.append(Peca('tora2', *T2, [L_(-.55, .215, -.100, -.12, .03), L_(.46, .225, .110, PI - .16, .0, 1)], id=3, gaiola=.016, modelo='f')); p.append(Peca('tora3', *T3, [L_(-.02, .315, .010, .22, .05), L_(-.98, .190, .02, 1.05, .10, 2), L_(1.05, .190, -.01, 2.3, -.08)], id=3, gaiola=.016, modelo='f'))
    # the fire-dogs: a bar across, two necks that rise by the kerb and look along the hall
    ba = barra([(0, .165, -.300), (0, .175, -.12), (0, .175, .12), (0, .165, .300)], .028, (.15, .85, 3), n=5, dmax=.4); pc = barra([(0, .060, .300), (0, .200, .300), (0, .330, .312), (0, .405, .302)], .030, (.20, .72, 1.4), n=6, dmax=.2); D = [mat(rot_y(0), (x, 0, 0)) for x in (-.80, .80)]; p.append(Peca('cao', *ba, D, id=2, gaiola=.008, modelo='f')); p.append(Peca('colo', *pc, [d @ mat(rot_y(r)) for d in D for r in (0, PI)], id=2, gaiola=.008, modelo='f')); a, b = cabecinha(.165, 420); p.append(Peca('fera_f', a, b, [d @ mat(rot_y(r)) @ mat(rot_x(.06), (0, .440, .306)) for d in D for r in (0, PI)], id=2, gaiola=.009, peso=1.5, modelo='f'))
    dens = f.empacota(p, tam, 4); print('  densidade %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) * len(q.vezes) for q in p)), flush=True); return p, f.grava(p, tam, MASC, ao_longe=.35, ao_perto=.03), dens


@feito
def lar(tam=1024):
    p, m, dens = assado('lar', lambda: _lar(lado_(tam))); T = t.Tela(m, dens); P = T.P; pe, fe, to, br = T.id(1), T.id(2), T.id(3), T.id(5); T.poe(t.pedra(T, '#8b867b', '#58554d', .16, .80, .0010, 1), np.ones_like(pe)); n = t.ruido(P, .22, 4, 3)
    ca = T['campo'] * pe; co = T['corpo'] * pe; T.poe(t.tinta_terra(T, COR['vermelho'], .84, .62, '#6a665d', 3), ca * T.sob(passo(.55, .3, co), co) * .72); T.poe(t.tinta_terra(T, '#b3a88f', .84, .55, '#7d776b', 6), np.maximum(co, T['ouro'] * pe) * .80); T.poe(t.tinta_terra(T, COR['preto'], .85, .3, '#5a574f', 5), T['fio'] * pe * .75); T.suja('#1a1613', .75, .12, mask=pe); T.gasta(.5, 1.45, mask=pe)
    dentro = pe * np.maximum(passo(.36, .30, np.abs(P[..., 2])) * passo(1.46, 1.42, np.abs(P[..., 0])), 0); fu = np.clip(dentro + pe * passo(.255, .300, P[..., 1]) * passo(.50, .36, np.abs(P[..., 2])) * passo(.35, .6, n) * .7, 0, 1); T.cor = t.mist(T.cor, t.lin('#171310'), fu * .85)        # (the smoke's black on the inner faces and over the lip)
    q = T['outra'] * to; T.poe(t.madeira(T, eixos(T.ids, {3: (1, 0, 0)}), '#5e4632', '#241a14', .020, .84, 4, .1), to); g = t.ruido(P, .018, 8, 3); T.poe((t.mist(t.lin('#12100f') * np.ones_like(P), t.lin('#a09a90'), passo(.50, .74, g) * passo(-.2, .8, T.aresta) * .8), .9, 0.0, 0.0), passo(.25, .55, q + (g - .5) * .5) * to); T.cor = t.mist(T.cor, t.lin('#7c2407'), passo(.75, 1.0, q) * passo(.55, .2, T.AO) * to * .9)
    g = t.ruido(P, .030, 9, 3); T.poe((t.mist(t.lin('#1a1614') * np.ones_like(P), t.lin('#5c554c'), np.clip(passo(.52, .80, g + .10 * T.aresta) * .75 + passo(.20, .34, np.abs(P[..., 2]) + .10 * (g - .5)) * .7, 0, 1)), .95, 0.0, 0.0), br); T.cor = t.mist(T.cor, t.lin('#7c2407'), br * passo(.60, .25, T.AO) * passo(.24, .08, np.abs(P[..., 2])) * passo(.45, .6, t.ruido(P, .16, 12, 2)) * .9); forjado(T, fe, 2); a = passo(.25, 1.25, T.aresta) * fe; T.cor = t.mist(T.cor, np.float32((.46, .43, .40)), a * .6); T.poe(t.ouro(T, rug=.32, falha=.03), fe * passo(.4, .6, T['ouro']))
    guarda('lar', dict(lar=dict(t=T.fim(ao=.95))), {'lar': dict(lods=f.lods(p, frac=.17), anc=dict(fogo=(0, .20, 0)))})


# ------------------------------ the furniture ------------------------------
def gira(fs, hs, x0, y0, vira=False):
    """A drawing stood on end: its length now up from (x0, y0), its height to the left of x0 (vira: to the right)."""
    e = 1 if vira else -1; o = [{**q, 'p': np.stack([x0 + e * q['p'][:, 1], y0 + q['p'][:, 0]], 1)} for q in fs]
    return o, [(x0 + e * h[1], y0 + h[0], (PI / 2 - h[2] if vira else PI / 2 + h[2]), h[3], h[4] ^ vira) for h in hs]


def prancha(w, h, esp, contorno, talha=None, quinas=60, miolo=14, borda=.012, passo_=.0022):
    """A board cut to an outline (contorno(canvas, paint): metres, from its lower left corner) and carved on both faces: (high, light), its middle at the foot, facing ±Z."""
    F = rv.Folha(w, h, 700, 1); M = nd.binary_closing(F.mascara(contorno) > .5, iterations=2); q, n_ = nd.label(M); M = q == 1 + np.argmax(np.bincount(q.ravel())[1:]); M = nd.gaussian_filter(M.astype(F32), 1.5) > .5; D = f.distancia(M, w); H = np.zeros_like(D); ms = {k: np.zeros_like(D) for k in MASC}
    if talha is not None: T = talha.F; H = nd.zoom(T.z, (D.shape[0] / T.ny, D.shape[1] / T.nx), order=1) if T.z.shape != D.shape else T.z.copy(); c = passo(borda, borda + .003, D); H = np.where(D > 0, c * (H - talha.alto * .8), 0); H += .0025 * np.exp(-((D - borda * .55) / .0022) ** 2) * -1; ms = {k: (nd.zoom(v, (D.shape[0] / T.ny, D.shape[1] / T.nx), order=1) if v.shape != D.shape else v) * c for k, v in talha.M.items()}; ms['campo'] = c
    return f.recorte(H.astype(F32), D, w, h, esp, quinas, miolo, passo_, True, ms)


def cantos(r):   # (a board's outline with its two upper corners round)
    return lambda w, h: (lambda c, p: c.drawPath(mo.via([(0, 0), (w, 0), *[(w - r + r * math.cos(a), h - r + r * math.sin(a)) for a in np.linspace(0, PI / 2, 14)], *[(r - r * math.sin(a), h - r + r * math.cos(a)) for a in np.linspace(0, PI / 2, 14)]], True), p))


def _banco():
    """2.4 × .4 × .45: a thick plank on two gable boards that stand up past it, each cut to two beasts back to back."""
    p = []; a, b = bloco(2.270, .050, .384, .010, None, .0045); p.append(Peca('assento', a, b, [mat(None, (0, .425, 0))], id=1, gaiola=.008, peso=.85, modelo='k')); w, h = .398, .640
    def gume(c, q):
        c.drawPath(mo.via([(.018, 0), (.110, 0), (.122, .090), (.199, .170), (.276, .090), (.288, 0), (.380, 0), (.372, .130), (.352, .300), (.366, .430), (.330, .520), (.258, .560), (.199, .535), (.140, .560), (.068, .520), (.032, .430), (.046, .300), (.026, .130)], True), q)
        for v in (1, -1): [d(c, q) for k, d in fera(.199 + v * .070, .530, 0 if v > 0 else PI, .125, v < 0).items() if k != 'lingua']
    Ta = Talha(w, h, 700, .010, conta=.030); fs, hs = gira(*grande_bicho(0, 0, .80, False, 1.0), .365, .150 - .125); fs = [{**q, 'p': q['p'] * [1, .60] + [0, .160 * 1]} for q in fs]; hs = [(x, y * .60 + .160, g, k * .72, v) for x, y, g, k, v in hs]; Ta.tece(fs, (3, 4)); [Ta.fera(*q[:4], q[4]) for q in hs]
    for v in (1, -1): Ta.fera(.199 + v * .070, .530, 0 if v > 0 else PI, .125, v < 0)
    a, b = prancha(w, h, .046, gume, Ta, 84, 13, .013); p.append(Peca('empena', a, b, [mat(rot_y(PI / 2), (1.165, 0, 0)), mat(rot_y(-PI / 2), (-1.165, 0, 0))], id=2, gaiola=.012, peso=1.1, modelo='k'))
    Tb = corre(2.20, .088, 10, 800, .010, .018); a, b = bloco(2.285, .112, .028, .004, {'Z': (Tb, -1.10, -.044)}, .0030, faces='yZz'); p.append(Peca('saia', a, b, [mat(rot_y(q), (0, .344, .160 if not q else -.160)) for q in (0, PI)], id=1, gaiola=.008, modelo='k')); a, b = bloco(2.30, .060, .040, .006, None, .008); p.append(Peca('trava', a, b, [mat(None, (0, .235, 0))], id=1, gaiola=.006, peso=.35, modelo='k')); return p


def _mesa():
    """4.0 × 1.1 × .76: three planks and two clamped ends — bare, for the map —, on two carved trestles with beasts at their feet, a beam between them."""
    p = []; a, b = bloco(3.780, .052, .3640, .007, None, .0055, faces='xXYyzZ'); p.append(Peca('tabua', a, b, [mat(rot_y(PI if k == 1 else 0), (0, .734, (k - 1) * .3660)) for k in range(3)], id=1, gaiola=.008, peso=.62, modelo='m')); Co = corre(1.08, .034, 9, 900, .006, .1, corda=True); a, b = bloco(.112, .060, 1.100, .008, {'X': (Co, -.54, -.017)}, .0035); p.append(Peca('cabeceira', a, b, [mat(rot_y(q), (1.944 if not q else -1.944, .730, 0)) for q in (0, PI)], id=3, gaiola=.008, peso=.9, modelo='m'))
    w, h = .900, .640; gume = lambda c, q: (c.drawPath(mo.via([(.10, 0), (.32, 0), (.345, .060), (.45, .105), (.555, .060), (.58, 0), (.80, 0), *f.suave(np.array([(.80, 0, .07), (.735, 0, .20), (.745, 0, .36), (.83, 0, .50), (.90, 0, .565)]), 20)[:, [0, 2]], (.90, .64), (0, .64), *f.suave(np.array([(.0, 0, .565), (.07, 0, .50), (.155, 0, .36), (.165, 0, .20), (.10, 0, .07)]), 20)[:, [0, 2]]], True), q))
    Ta = Talha(w, h, 700, .013, conta=.040); fs, hs = grande_bicho(.115, .150, .67, False, 1.12); f2 = [{**q, 'p': q['p'] * [1, 1.35] + [0, -.052]} for q in fs]; Ta.tece(f2, (3, 4)); [Ta.fera(x, y * 1.35 - .052, g, k * 1.12, v) for x, y, g, k, v in hs]; a, b = prancha(w, h, .066, gume, Ta, 70, 14, .018); p.append(Peca('cavalete', a, b, [mat(rot_y(q), (1.300 if q > 0 else -1.300, .066, 0)) for q in (PI / 2, -PI / 2)], id=2, gaiola=.014, modelo='m'))
    a, b = bloco(.120, .070, .880, .008, None, .005); p.append(Peca('sapata', a, b, [mat(rot_y(q), (1.300 if not q else -1.300, .037, 0)) for q in (0, PI)], id=3, gaiola=.007, peso=.6, modelo='m')); a, b = cabecinha(.185, 460); p.append(Peca('fera_m', a, b, [mat(rot_y(q), (x, .134, .440 if not q else -.440)) for x in (1.300, -1.300) for q in (0, PI)], id=4, gaiola=.010, peso=1.4, modelo='m'))
    Tb = corre(2.60, .080, 12, 800, .010, .018); a, b = bloco(2.86, .104, .046, .005, {'Z': (Tb, -1.30, -.040)}, .0032, faces='xXYyZ'); a2 = a; p.append(Peca('travessa', a, b, [mat(rot_y(q), (0, .300, 0)) for q in (0, PI)], id=1, gaiola=.009, modelo='m')); a, b = bloco(.030, .170, .034, .005, None, .004); p.append(Peca('cunha', a, b, [mat(rot_z(.10 * s), (1.362 * s, .300, 0)) for s in (1, -1)], id=2, gaiola=.005, peso=.6, modelo='m')); return p


def _cadeira():
    """.6 × .6 × 1.4: four posts, the back ones carved up to two beasts' heads, a back with the climbing beast, a chest under the seat, a red cushion."""
    p = []; Tp = corre(1.12, .052, 8, 1100, .008, .012, em_pe=True); a, b = bloco(.066, 1.200, .066, .005, {'Z': (Tp, -.026, -.54), 'X': (Tp, -.026, -.54), 'x': (Tp, -.026, -.54)}, .0030); p.append(Peca('poste', a, b, [mat(None, (s * .262, .600, -.262)) for s in (1, -1)], id=2, gaiola=.008, peso=1.05, modelo='c')); a, b = cabecinha(.225, 1240); p.append(Peca('fera_c', a, b, [mat(rot_y(-.0 * s), (s * .262, 1.285, -.240)) for s in (1, -1)], id=4, gaiola=.012, peso=1.7, modelo='c'))
    w, h = .470, .800; gume = lambda c, q: c.drawPath(mo.via([(0, 0), (w, 0), (w, .690), *[(w / 2 + w / 2 * math.cos(a), .690 + .110 * math.sin(a)) for a in np.linspace(.12, PI - .12, 26)], (0, .690)], True), q); Ta = Talha(w, h, 900, .013, conta=.034); fs, hs = gira(*grande_bicho(0, 0, .735, False, 1.15), .392, .035); fs = [{**q, 'p': (q['p'] - [w / 2, 0]) * [1.12, 1] + [w / 2, 0]} for q in fs]; Ta.tece(fs, (3, 4)); [Ta.fera((x - w / 2) * 1.12 + w / 2, y, g, k * 1.1, v) for x, y, g, k, v in hs]; a, b = prancha(w, h, .034, gume, Ta, 44, 13, .020); p.append(Peca('costas', a, b, [mat(None, (0, .420, -.262))], id=2, gaiola=.014, peso=1.25, modelo='c'))
    a, b = bloco(.596, .040, .520, .010, None, .0045); p.append(Peca('tampo_c', a, b, [mat(None, (0, .425, .034))], id=1, gaiola=.007, peso=.7, modelo='c')); a, b = bloco(.060, .660, .060, .006, None, .004); p.append(Peca('perna_c', a, b, [mat(None, (s * .262, .330, .262)) for s in (1, -1)], id=2, gaiola=.007, peso=.8, modelo='c')); Tq = Talha(.44, .30, 900, .011, conta=.030); fs, hs = grande_bicho(.018, .045, .405, False, 1.12); f2 = [{**q, 'p': q['p'] * [1, 1.35] + [0, -.030]} for q in fs]; Tq.tece(f2, (3, 4)); [Tq.fera(x, y * 1.35 - .030, g, k * 1.12, v) for x, y, g, k, v in hs]
    a, b = bloco(.470, .345, .030, .004, {'Z': (Tq, -.22, -.15)}, .0030, faces='yZz'); p.append(Peca('arca', a, b, [mat(rot_y(q), (.262 * math.sin(q), .235, .262 * math.cos(q))) for q in (0, PI / 2, -PI / 2, PI)], id=1, gaiola=.009, peso=1.1, modelo='c')); C = np.array([(s_, y, z) for s_, y, z in [(0, .665, -.240), (0, .668, -.05), (0, .672, .15), (0, .668, .262)]]); a, b = bloco(.058, .044, .500, .012, None, .004); p.append(Peca('braco_c', a, b, [mat(None, (s * .262, .655, .010)) for s in (1, -1)], id=3, gaiola=.007, peso=.8, modelo='c')); a, b = cabecinha(.135, 460); p.append(Peca('fera_b', a, b, [mat(None, (s * .262, .725, .262)) for s in (1, -1)], id=4, gaiola=.008, peso=1.4, modelo='c'))
    alm = f.caixa_alta(.440, .070, .440, .028, .004, lambda q, a, b: ((.030 * (1 - np.clip(np.abs(a) / .22, 0, 1) ** 2.4) * (1 - np.clip(np.abs(b) / .22, 0, 1) ** 2.4) - .010 * np.exp(-(a ** 2 + b ** 2) / .0012) if q == 'Y' else 0 * a) + .0006 * np.sin(a * 900) * np.sin(b * 900), {}), 400); lv = f.decima(f.abre(f.Malha(alm.V, alm.tri())), 220, angulo=60) if False else f.leve_de(f.Malha(alm.V, alm.tri()), 220, .010, angulo=70); p.append(Peca('almofada', alm, lv, [mat(None, (0, .478, .010))], id=5, gaiola=.012, peso=.8, modelo='c')); return p


def _moveis(tam):
    P = {'banco-corte': _banco(), 'mesa-conselho': _mesa(), 'cadeira-alta': _cadeira()}; tudo = [q for v in P.values() for q in v]; dens = f.empacota(tudo, tam, 4); print('  densidade %.0f pontos/m, tri %s' % (dens, {k: sum(len(q.leve.tri()) * len(q.vezes) for q in v) for k, v in P.items()}), flush=True); return P, f.grava(tudo, tam, MASC, ao_longe=.25, ao_perto=.022), dens


def na_caixa(k, ls):
    """The beasts' snouts drawn in to the plan's box (width × depth): the table 1.10 deep, the chair .60 × .60."""
    e, z0 = {'mesa-conselho': ((1, 1, .96), 0), 'cadeira-alta': ((.964, 1, .89), .0225)}.get(k, ((1, 1, 1), 0))
    for V, *_ in ls: V[:] = (V - [0, 0, z0]) * e
    return ls


@feito
def moveis(tam=2048):
    P, m, dens = assado('moveis', lambda: _moveis(lado_(tam))); T = t.Tela(m, dens); carvalho(T, eixos(T.ids, {1: (1, 0, 0), 2: (0, 1, 0), 3: (0, 0, 1), 4: (0, 0, 1)}), '#80502e', '#45291a'); n = t.ruido(T.P, .30, 2, 3); T.cor = T.cor * (.86 + .30 * n[..., None]); la = T.id(5)
    ou = pinta_talha(T, 'vermelho', on=(1 - la) * passo(.80, .55, np.abs(T.NO[..., 1]))); T.suja('#160d08', .55, .12, mask=1 - la); T.gasta(.70, 1.65, -.10, 1 - la); cima = passo(.8, .95, T.NO[..., 1]) * (1 - la) * (1 - passo(.3, .5, T['corpo'])); T.rug = t.mist(T.rug, T.rug * .80, cima); T.cor = t.mist(T.cor, T.cor * np.float32((1.18, 1.14, 1.05)), cima)      # (where hands and sleeves pass: rubbed)
    T.poe(t.pano(T, '#7d2a1d', .94, .0028, 3), la); fx = passo(.55, .75, np.abs(np.sin(T.P[..., 0] * PI / .055))) * passo(.118, .124, np.abs(T.P[..., 0])) * passo(.195, .189, np.abs(T.P[..., 0])); T.poe(t.pano(T, '#b08237', .94, .0028, 4), la * fx); T.poe(t.ouro(T, rug=.32, falha=.05), ou * (1 - la)); T.poe((t.lin('#0d0908') * np.ones_like(T.P), .5, 0.0, 0.0), 0 * la)
    guarda('moveis', dict(moveis=dict(t=T.fim(ao=.95))), {k: dict(lods=na_caixa(k, f.lods(v, frac=.17)), anc=None) for k, v in P.items()})


# ------------------------------ the walls: shields, the truss, the leaf of the inner doors ------------------------------
def navio(x, y, k):
    """A longship in iron line, k metres from stem to stern: [(points, width)] and its discs [(x, y, r)]."""
    q = lambda P, w, liso=True: ((f.suave(np.array(P, float), 60) if liso else np.asarray(P, float)) * k + [x, y], w * k); L = []; D = []
    L += [q([(-.46, .27), (-.44, .16), (-.36, .055), (-.18, .010), (0, 0), (.18, .010), (.36, .055), (.44, .16), (.46, .27)], .034), q([(-.415, .150), (-.30, .092), (0, .070), (.30, .092), (.415, .150)], .020), q([(-.38, .102), (-.2, .045), (0, .034), (.2, .045), (.38, .102)], .012)]
    e = rolo(.500, .275, .042, PI, -1.5, 40); L.append((e * k + [x, y], .026 * k)); e = rolo(-.500, .275, .042, 0, 1.5, 40); L.append((e * k + [x, y], .026 * k)); L += [q([(0, .07), (0, .66)], .020, False), q([(-.27, .60), (.27, .60)], .018, False), q([(-.27, .60), (-.245, .44), (-.275, .27)], .014), q([(.27, .60), (.295, .44), (.265, .27)], .014), q([(-.275, .27), (0, .235), (.265, .27)], .016), q([(0, .66), (-.44, .26)], .007, False), q([(0, .66), (.44, .26)], .007, False)]
    for j in range(-2, 3): L.append(q([(-.26 + .13 * (j + 2) + .0, .60), (-.255 + .1275 * (j + 2), .255)], .008, False))
    for j in range(3): L.append(q([(-.262, .52 - .085 * j), (.278, .52 - .085 * j)], .008, False))
    D += [((-.30 + .10 * j) * k + x, (.104 + .10 * (abs(j - 3) / 3) ** 2 * .22) * k + y, .036 * k) for j in range(7)]; L += [q([(-.24 + .12 * j, .03), (-.29 + .12 * j, -.085)], .009, False) for j in range(5)]; return L, D


def _folha_dentro():
    """The leaf: five tarred boards in a frame; two iron straps that branch in scrolls and end as beasts; between them two ships on the sea; the ring in its pierced boss."""
    W, H = 1.2, 2.6; F = rv.Folha(W, H, 640 if RASO else 900, 1, em_x=False); X = (np.arange(F.nx) + .5) / F.px; Y = (F.ny - .5 - np.arange(F.ny)) / F.py; X, Y = np.meshgrid(X, Y); X = X.astype(F32); Y = Y.astype(F32); q = np.minimum.reduce([X, W - X, Y, H - Y]); m_ = .088; quadro = q < m_
    k = (X - m_) / ((W - 2 * m_) / 5); s_ = np.abs(k - np.round(k)) * (W - 2 * m_) / 5; z = .0175 - .0050 * passo(.0060, .0010, s_) * ~quadro; trv = np.abs(Y - 1.30) < 0; P = np.stack([X, Y, np.round(k - .5) * 3.0], -1).astype(F32); z += ~quadro * (t.veio(np.stack([X * 5 + np.floor(k) * 7, Y * .35, 0 * X], -1).astype(F32), .05, 3) - .5) * .0012; z = np.where(quadro, .0300 - .0030 * passo(.0022, .0004, np.abs(np.abs(q - m_ / 2) - .026)) - .004 * passo(m_ - .006, m_, q), z)
    T = Talha(W, H, 640 if RASO else 900, 1.0, conta=9); Fe = np.zeros_like(z); fio_ = np.zeros_like(z); olho = np.zeros_like(z)
    def ferro_(pts, w, alto=.0085):
        c = np.asarray(pts, float); hw = np.broadcast_to(np.asarray(w, float) / 2 if np.size(w) < 2 else np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, np.size(w)), np.asarray(w, float)) / 2, (len(c),)); m = hw.max() + .004; x0, x1 = np.searchsorted(X[0], [c[:, 0].min() - m, c[:, 0].max() + m]); y1, y0 = F.ny - np.searchsorted(Y[::-1, 0], [c[:, 1].min() - m, c[:, 1].max() + m])
        c2 = f.reparte(np.concatenate([c, hw[:, None]], 1), max(4, int(np.hypot(*np.diff(c, axis=0).T).sum() / .0012))) if len(c) > 1 else np.concatenate([c, hw[:, None]], 1); sl = (slice(y0, y1), slice(x0, x1)); d, i = spatial.cKDTree(c2[:, :2]).query(np.stack([X[sl].ravel(), Y[sl].ravel()], 1), distance_upper_bound=m); i = np.minimum(i, len(c2) - 1); a = (d / np.maximum(c2[i, 2], 1e-4)).reshape(X[sl].shape); on = a < 1; larg = c2[i, 2].reshape(a.shape); sec = np.sqrt(np.clip(1 - np.clip(a, 0, 1) ** 4, 0, 1)); veia = np.where(larg > .009, np.exp(-((a - .52) / .13) ** 2), 0); h = alto * sec - veia * .0026; ganha = on & (h > Fe[sl]); fio_[sl] = np.where(ganha, veia, fio_[sl]); Fe[sl] = np.where(ganha, h, Fe[sl])
    def disco_(x, y, r, alto=.010, furo=0.0): d = np.hypot(X - x, Y - y); on = (d < r) & (d >= furo); h = alto * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) + .002; Fe[on] = np.maximum(Fe[on], h[on])
    def ramo(x, y0, s, r, sent=1, w=.021): e = rolo(x + sent * r * .20, y0 + s * r * 1.75, r, -s * PI * .5 * 1.0 - sent * s * .55, s * sent * 1.75, 70, .20); c = f.suave(np.concatenate([[(x - sent * .07, y0), (x - sent * .015, y0 + s * r * .42)], e[4::6]]), 90); ferro_(c, [w * 1.15, w, w * .85, w * .55]); disco_(*c[-1], w * .52, .0105)
    for y0 in (.545, 2.055):
        cr = [f.suave(np.array([(.030, y0 + s * .010), (.090, y0 + s * .115), (.175, y0 + s * .205), (.300, y0 + s * .260), (.400, y0 + s * .235)]), 90) for s in (1, -1)]; [ferro_(c, [.050, .044, .034, .026]) for c in cr]
        [ramo(x, y0, s, r, sent) for x, r, sent in ((.470, .066, 1), (.700, .058, 1), (.900, .044, 1)) for s in (1, -1)]; ferro_([(.004, y0), (.35, y0), (.70, y0), (1.02, y0)], [.074, .070, .058, .036], .0115)
        for s, c in zip((1, -1), cr):
            for d in fera(c[-1][0], c[-1][1] - 0, -s * .28, .128, s < 0).items(): T.F.z[:] = 0; m = F.mascara(d[1]); sec = F.secao(m, 'redondo', .010); alto = dict(cranio=.012, queixo=.010, crista=.009, lingua=.007, dente=.009, olho=.004, iris=-.004, linha=-.003).get(d[0], .009); Fe[:] = np.where(m > .5, sec * alto + .0012, Fe) if alto > .0045 else Fe + sec * alto
        for d in fera(1.000, y0, 0, .110, False).items(): m = F.mascara(d[1]); sec = F.secao(m, 'redondo', .009); alto = dict(cranio=.0135, queixo=.011, crista=.010, lingua=.007, dente=.009, olho=.004, iris=-.004, linha=-.003).get(d[0], .009); Fe[:] = np.where(m > .5, sec * alto + .0012, Fe) if alto > .0045 else Fe + sec * alto
        for x in (.050, .16, .28, .41, .585, .81, .955): disco_(x, y0, .0125, .0165)
    for x, k_, dy in ((.345, .43, .0), (.760, .37, .035)):
        L, D = navio(x, 1.150 + dy, k_); [ferro_(c, max(w, .0055), .0062) for c, w in L]; [disco_(*d, .0085) for d in D]
    xs = np.linspace(.105, 1.095, 200); [ferro_(np.stack([xs, y + .012 * np.sin(xs * 2 * PI / .132 + a)], 1), .0085, .0055) for y, a in ((1.105, 0), (1.068, 2.0))]
    for y in np.linspace(.044, 2.556, 13): [disco_(x, y, .0090, .0068) for x in (.044, W - .044)]
    for x in np.linspace(.16, 1.04, 7): [disco_(x, y, .0090, .0068) for y in (.044, H - .044)]
    # the boss of the ring: pierced, eight tears about its eye
    bx, by = 1.040, 1.400; d = np.hypot(X - bx, Y - by); a = np.arctan2(Y - by, X - bx); on = d < .072 * (1 + .06 * np.cos(a * 8)); fu = ((np.hypot(((a * 8 / TAU + .5) % 1 - .5) * TAU / 8 * d, d - .046) / (.0075 + .10 * np.clip(d - .034, 0, 1))) < 1); Fe = np.where(on, np.where(fu, 0, .0065 + .004 * passo(.072, .060, d) + .010 * passo(.030, .012, d)), Fe); fe = (Fe > .0008).astype(F32); Z = z + Fe; A = dict(campo=fe, corpo=quadro.astype(F32), fio=fio_, outra=np.floor(k).clip(0, 4).astype(F32) / 8)
    st = 1; nx, ny = F.nx, F.ny; g = f.grade(np.stack([X[::-1].T, Y[::-1].T, Z[::-1].T], -1), uv=np.stack([X[::-1].T, Y[::-1].T], -1), A={q_: v[::-1].T.ravel() for q_, v in A.items()}); g = g if g.normais()[:, 2].mean() > 0 else f.Malha(g.V, g.F[:, ::-1], g.A, g.uv)
    Zs = nd.gaussian_filter(Z, .0030 * F.px); ix = np.unique(np.concatenate([np.linspace(0, nx - 1, 110).astype(int), [int(m_ * F.px) - 3, int(m_ * F.px) + 1, nx - int(m_ * F.px) - 2, nx - int(m_ * F.px) + 2]])); iy = np.unique(np.concatenate([np.linspace(0, ny - 1, 230).astype(int), [int(m_ * F.py) - 3, int(m_ * F.py) + 1, ny - int(m_ * F.py) - 2, ny - int(m_ * F.py) + 2]])); I, J = np.meshgrid(ix, iy, indexing='ij'); Pm = np.stack([(I / (nx - 1)) * W, (J / (ny - 1)) * H, Zs[::-1][J, I]], -1); lv = f.grade(Pm, uv=np.stack([Pm[..., 0], Pm[..., 1]], -1)); lv = lv if lv.normais()[:, 2].mean() > 0 else f.Malha(lv.V, lv.F[:, ::-1], uv=lv.uv); lv = f.decima(f.Malha(lv.V, lv.tri(), uv=lv.uv), 2080, uv='mantem')
    p = [Peca('folha', g, lv, id=1, gaiola=.016, modelo='p', inteira=True)]; zr = .0540; ar = np.linspace(.22, TAU - .22, 200) - PI / 2 + PI; C = np.stack([bx + .066 * np.cos(ar + PI / 2 - PI / 2), by - .058 + .066 * np.sin(ar), zr + 0 * ar], 1); hi, li = barra(np.stack([bx + .064 * np.sin(np.linspace(0, TAU, 160)), by - .060 + .064 * np.cos(np.linspace(0, TAU, 160)), zr + 0 * np.linspace(0, 1, 160)], 1), .0150, (.10, .90, 5), n=6, ang=.40, liso=False); p.append(Peca('aldrava', hi, li, id=2, gaiola=.006, peso=1.2, modelo='p')); a, b = cabecinha(.095, 600); p.append(Peca('fera_p', a, b, [mat(rot_x(.95), (bx, by - .002, .050))], id=2, gaiola=.006, peso=1.5, modelo='p')); return p


def _escudo():
    """A round shield, ⌀ .9: seven boards under a painted hide, a stitched rim, an iron boss. Its back at z 0, its middle at the origin. → (disc, boss), each high and light."""
    R = .450; pf = [(R - .004, .002), (R, .012), (R - .004, .026), (R - .024, .030), (.30, .042), (.105, .050), (.001, .052)]; d = f.suave(np.array([(r, 0, z) for r, z in pf]), 260)[:, [0, 2]]
    def rel(U, V, a, y): r = np.interp(V, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(d, axis=0).T))]), d[:, 0]); x = r * np.sin(a); b = R * 2 / 7; j = np.abs((x / b + .5) % 1 - .5) * b; aro = r > R - .030; z = -.0016 * passo(.0045, .0008, .5 * b - np.abs(j - .0) if False else np.abs(np.abs((x / b) % 1 - .5) - .5) * b) * ~aro; pt = np.abs(r - (R - .030)) < .0022; return z - .0022 * pt + .0016 * aro + .0022 * np.exp(-((r - R + .020) / .0022) ** 2) * (np.sin(a * 150) > -.1), dict(corpo=aro.astype(F32))
    M = mat(rot_x(PI / 2)); ns = 900 if not RASO else 500; tras = lambda U, V, a, y: (-.0022 * passo(.0040, .0008, np.abs(np.abs((V * np.sin(a) / (R * 2 / 7)) % 1 - .5) - .5) * R * 2 / 7), dict(corpo=0 * a))
    a1 = f.junta(f.torno(d, ns, rel), f.torno(np.stack([np.linspace(.0005, R - .004, 200), 0 * np.linspace(0, 1, 200) + .002], 1), ns, tras)).move(M); an = np.linspace(0, TAU, 33); ls = []
    def anilhas(rz, vira, du):   # (its face and its back lie flat in the picture: the painter's circles stay round)
        P = np.stack([np.stack([r * np.sin(an), r * np.cos(an), 0 * an + z], 1) for r, z in rz], 1); m = f.grade(P, uv=P[..., :2] + [du, .5]); m = f.limpa(m); return m if (m.normais()[:, 2].mean() > 0) != vira else f.Malha(m.V, m.F[:, ::-1], uv=m.uv)
    ls += [f.fecha_normais(anilhas([(.100, .050), (.30, .042), (.424, .031), (.446, .026)], False, .5), 60), f.fecha_normais(anilhas([(.446, .002), (.0005, .002)], True, 1.5), 60)]
    for k in range(4):
        b = an[k * 8:k * 8 + 9]; P = np.stack([np.stack([r * np.sin(b), r * np.cos(b), 0 * b + z], 1) for r, z in ((.446, .026), (.450, .012), (.446, .002))], 1); m = f.grade(P, uv=np.stack(np.meshgrid(b * R + 3 + k * .1, [0, .0146, .0254], indexing='ij'), -1)); m = m if np.einsum('ij,ij', m.normais(), m.V * [1, 1, 0]) > 0 else f.Malha(m.V, m.F[:, ::-1], uv=m.uv); ls.append(f.fecha_normais(m, 60))
    l1 = f.junta(*ls)
    bs = [(.112, .040), (.116, .050), (.092, .055), (.078, .062), (.074, .092), (.052, .118), (.018, .130), (.001, .131)]; d2 = f.suave(np.array([(r, 0, z) for r, z in bs]), 120)[:, [0, 2]]
    def re2(U, V, a, y): r = np.interp(V, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(d2, axis=0).T))]), d2[:, 0]); c = np.hypot(((a * 6 / TAU) % 1 - .5) * TAU / 6 * r, r - .101); return .0045 * np.sqrt(np.clip(1 - (c / .0085) ** 2, 0, 1)) + .0022 * np.abs(np.cos(a * 4 + y * 26)) ** 3 * (r < .074) * (r > .016)
    return (a1, l1), (f.torno(d2, 420, re2).move(M), f.torno_leve(bs, 18, quina=48).move(M))


def _tesoura():
    """A truss in its own plane, 8.6 m across, its beam's underside at y 0 and its middle at the origin: a carved tie beam, a king post up to the ridge, two bowed braces, beasts at the beam's ends and two back to back hanging from the post."""
    p = []; Tb = corre(2.15, .225, 4, 500, .022, .040); Tp = corre(2.40, .150, 5, 560, .018, .030, em_pe=True); a, b = bloco(2.15, .340, .270, .014, {'Z': (Tb, -1.075, -.1125), 'z': (Tb, -1.075, -.1125), 'y': (corre(2.15, .160, 5, 500, .018, .030), -1.075, -.080)}, .0055, faces='yYzZ'); p.append(Peca('viga', a, b, [mat(None, (x, .170, 0)) for x in (-3.225, -1.075, 1.075, 3.225)], id=1, gaiola=.016, peso=1.0, modelo='t'))
    a, b = bloco(.220, 2.46, .220, .012, {q: (Tp, -.075, -1.20) for q in 'ZzXx'}, .0055, faces='xXzZ'); p.append(Peca('pendural', a, b, [mat(None, (0, .34 + 1.23 + k * 2.46, 0)) for k in range(2)], id=2, gaiola=.014, peso=.9, modelo='t'))
    C = f.suave(np.array([(2.75, .30, 0), (2.35, 1.25, 0), (1.55, 2.30, 0), (.62, 3.10, 0), (.06, 3.46, 0)]), 160); sec = np.array([(-.105, -.085), (-.105, .085), (.105, .085), (.105, -.085)])[::-1]; per = f.reparte(np.concatenate([sec, sec[:1]]), 120)[:-1]; e = np.interp(np.linspace(0, 1, 160), [0, .5, 1], [1, 1.35, 1]); sulco_ = lambda U, V: -.010 * np.exp(-((np.abs(V - .17 - .105 * 0) - .0) / .010) ** 2); hi = f.varre(per, C, e, up=(0, 0, 1), relevo=lambda U, V: -.009 * sum(np.exp(-((V - c) / .009) ** 2) for c in (.045, .125, .215, .335, .425, .505, .595, .715))); k_ = np.linspace(0, 159, 11).astype(int); lv = f.varre(sec, C[k_], e[k_], up=(0, 0, 1)); p.append(Peca('escora', hi, lv, [I4, ES], id=2, gaiola=.020, peso=.55, modelo='t'))
    a, b = cabecinha(.56, 620, .010); p.append(Peca('fera_t', a, b, [mat(rot_y(s * PI / 2), (s * 4.24, .425, 0)) for s in (1, -1)] + [mat(rot_y(s * PI / 2) @ rot_x(.30), (s * .085, -.085, 0)) for s in (1, -1)], id=3, gaiola=.030, peso=1.1, modelo='t')); a, b = bloco(.250, .470, .250, .020, None, .006, faces='xXyzZ'); p.append(Peca('pingente', a, b, [mat(None, (0, -.220, 0))], id=2, gaiola=.010, peso=.6, modelo='t')); a, b = bloco(.030, .340, .270, .014, None, .006, faces='X'); p.append(Peca('topo', a, b, [mat(rot_y(0 if s > 0 else PI), (s * 4.285, .170, 0)) for s in (1, -1)], id=3, gaiola=.010, peso=.6, modelo='t')); return p


def _paredes(tam):
    fo = _folha_dentro(); (da, dl), (ba, bl_) = _escudo(); es = [[Peca('disco%d' % k, da, copy.deepcopy(dl), id=10 + k, gaiola=.010, peso=.62, modelo='s%d' % k)] for k in range(1, 5)]; bo = Peca('umbo', ba, bl_, id=5, gaiola=.008, peso=.8, modelo='s1'); te = _tesoura()
    for q in te: q.id += 20; q.peso *= .34
    tudo = fo + [q for v in es for q in v] + [bo] + te; dens = f.empacota(tudo, tam, 4); P = {'folha-dentro': fo, **{'escudo-%d' % (k + 1): v + [bo] for k, v in enumerate(es)}, 'tesoura': te}; print('  densidade %.0f pontos/m, tri %s' % (dens, {k: sum(len(q.leve.tri()) * len(q.vezes) for q in v) for k, v in P.items()}), flush=True); return P, f.grava(tudo, tam, MASC, ao_longe=.25, ao_perto=.022), dens


def pinta_escudos(T):
    """Four faces, one hand: quarters that turn, a wheel of swept arms, two ravens' whorl, a cross of beasts — in the hall's red, yellow, black, blue and white clay."""
    x, y = T.P[..., 0], T.P[..., 1]; r = np.hypot(x, y); a = np.arctan2(y, x); n = t.ruido(T.P, .05, 21, 3); r_ = r + (n - .5) * .004; aro = T['corpo']; px = .0016; fx = lambda v, w=px: passo(-w, w, v); cor = np.zeros_like(T.P)
    def f_(c, m, k): cor[:] = t.mist(cor, t.lin(COR.get(c, c)), m.astype(F32))
    branco = '#cbbd9f'
    for k, (c0, c1, c2) in enumerate((('vermelho', 'amarelo', 'preto'), ('preto', branco, 'vermelho'), ('azul', branco, 'amarelo'), ('amarelo', 'vermelho', 'preto'))):
        on = T.id(11 + k); s = r / .45; f_(c0, on, k)
        if k == 0: tw = np.sin(2 * (a + 2.2 * (s - .5))); m = fx(tw * r / 2); f_(c1, on * m, 5); l = np.exp(-(tw * r / 2 / .007) ** 2); f_(c2, on * passo(.45, .6, l), 6)
        elif k == 1: tw = np.cos(8 * (a - 1.3 * (s - .3) ** 1.0)); m = fx((tw - .10) * r / 8) * fx(.385 - r_) * fx(r_ - .150); f_(c1, on * m, 5); f_(c2, on * fx(.0075 - np.abs(r_ - .150)), 6); f_(c2, on * fx(.0075 - np.abs(r_ - .392)), 6)
        elif k == 2: tw = np.sin(3 * (a + 3.0 * (s - .4) ** 1.0)); m = fx((tw - .25 + .5 * (s - .5)) * r / 3) * fx(.395 - r_); f_(c1, on * m, 5); ol = np.zeros_like(m); [ol.__iadd__(fx(.017 - np.hypot(x - .285 * math.cos(b), y - .285 * math.sin(b)))) for b in np.arange(3) * TAU / 3 + .95]; f_(c2, on * np.clip(ol, 0, 1), 6); f_(c2, on * fx(.0070 - np.abs(r_ - .402)), 7)
        else: u_ = np.abs(((a / (TAU / 4) + .5) % 1 - .5) * TAU / 4); cz = fx(.030 + .115 * np.clip(s - .30, 0, 1) ** 1.6 - u_ * r); f_(c1, on * cz * fx(.400 - r_), 5); bd = np.abs(u_ * r - (.030 + .115 * np.clip(s - .30, 0, 1) ** 1.6)); f_(c2, on * fx(.0042 - bd) * fx(.400 - r_), 6); v = np.hypot(x * np.cos(PI / 4) + y * np.sin(PI / 4), 0); q4 = np.hypot(np.abs(x) - .195, np.abs(y) - .195); f_(c2, on * fx(.0055 - np.abs(q4 - .052)), 7); f_(c1, on * fx(.026 - q4), 8)
    di = sum(T.id(11 + k) for k in range(4)); at_ = passo(.0, -.5, T.NO[..., 2]); f_('#6b4a2c', di * at_, 9); gr = t.ruido(np.stack([x * 14, y * 1.2, T.ids * 3.0], -1).astype(F32), .06, 24, 3); gasto_ = passo(.60, .78, gr) * .55 + passo(.5, 1.4, T.aresta) * .6; T.poe((cor * (.56 + .46 * n[..., None]), .66, 0.0, 0.0), di * (1 - np.clip(gasto_, 0, .85))); co = t.lin('#5d3c22') * (.7 + .6 * n[..., None]); T.poe((co, .62, 0.0, 0.0), di * passo(.4, .6, aro)); g = t.ruido(T.P, .20, 23, 4); T.cor = T.cor * (1 - di * .35 * passo(.45, .75, g))[..., None]        # (the hide's rim; smoke and years)
    return di


def polo(n, M):
    """The crown of a shield's iron boss, smooth: where the wedges of the turning meet in a point the picture's frame has no direction (it showed a star), so there the light points' own round speaks."""
    from PIL import Image, ImageDraw
    H, W = n.shape[:2]; im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
    for k, m in M.items():
        if not k.startswith('escudo'): continue
        for i, l in enumerate(m['lods']):
            V, N, uv, F = l[:4]; r = np.hypot(V[:, 0], V[:, 1]); c = (V[:, 2] > .115) & (r < .054); N[c & (r < .003)] = (0, 0, 1)
            if i == 0: [dr.polygon([(float(a) * W, (1 - float(b)) * H) for a, b in uv[q]], fill=1, outline=1) for q in F[c[F].all(1)]]
    n[np.asarray(im) > 0] = (0, 0, 1)


@feito
def paredes(tam=2048):
    P, m, dens = assado('paredes', lambda: _paredes(lado_(tam))); T = t.Tela(m, dens); fo, fe2 = T.id(1), T.id(2); te = T.id(21) + T.id(22) + T.id(23); fe = np.clip(fo * T['campo'] + fe2 + T.id(5), 0, 1); quad = fo * T['corpo']
    carvalho(T, eixos(T.ids, {21: (1, 0, 0), 23: (0, 0, 1)}), '#7a4b2b', '#3e2415', 5); T.poe(t.madeira(T, eixos(T.ids, {}), '#5c3a20', '#331e10', .022, .60, 6, .5), fo); tb = T['outra'] * 8; T.cor = T.cor * (1 + fo * (1 - quad) * (.10 * np.sin(tb * 2.4 + 1) - .05))[..., None]; hz = quad * np.maximum(passo(.088, .080, T.P[..., 1]), passo(2.512, 2.520, T.P[..., 1])); T.cor = t.mist(T.cor, T.cor * np.float32((.74, .70, .66)), quad)
    T.cor = t.mist(T.cor, t.lin('#1d1009'), fo * (1 - fe) * passo(1.1, .0, T.P[..., 1]) * .45); T.suja('#120a06', .6, .10, mask=(fo + te) * (1 - fe)); T.gasta(.55, 1.5, mask=(fo + te) * (1 - fe)); ou = pinta_talha(T, 'vermelho', on=te); T.poe(t.ouro(T, rug=.34, falha=.06), ou * te); pinta_escudos(T)
    forjado(T, fe, 3); T.suja('#0c0908', .5, .10, mask=fe); a = passo(.15, 1.1, T.aresta) * fe; T.cor = t.mist(T.cor, np.float32((.50, .47, .44)), a * .72); T.rug = t.mist(T.rug, .28 + 0 * T.rug, a); mao = fe * np.exp(-(np.hypot(T.P[..., 0] - 1.04, T.P[..., 1] - 1.36) / .10) ** 2) * (fo + fe2); T.cor = t.mist(T.cor, np.float32((.52, .49, .46)), mao * .75); T.rug = t.mist(T.rug, .22 + 0 * T.rug, mao * .8); T.poe(t.ouro(T, rug=.32, falha=.03), fe2 * passo(.4, .6, T['ouro']))        # (the iron, bright where hands have been)
    anc = {'tesoura': dict(cume=(0, 5.26, 0))}; tx = T.fim(ao=.95); M = {k: dict(lods=f.lods(v, frac=.17), anc=anc.get(k)) for k, v in P.items()}; polo(tx[1], M); [np.maximum(l[0][:, 2], 0, out=l[0][:, 2]) for l in M['folha-dentro']['lods']]; guarda('paredes', dict(paredes=dict(t=tx)), M)


if __name__ == '__main__' and 'talha' in sys.argv:
    T = Talha(1.0, .42, 900, .016); fs, hs = grande_bicho(); T.tece(fs, (3, 4)); [T.fera(*h[:4], h[4]) for h in hs]; C = Talha(1.0, .16, 900, .012, True); C.tece(corrente(1.0, .16, 3), (1, 2)); out = []
    for q in (T, C): F = q.F; M = q.M; F.pinta(np.ones_like(F.z), COR['vermelho'], 1, .7); F.pinta(M['corpo'], '#8a5a30', 1, .5); F.pinta(M['corpo'] * M['outra'], COR['amarelo'], .7); F.pinta(M['fio'], COR['preto'], .8); F.pinta(M['boca'], COR['vermelho']); F.pinta(M['ouro'], COR['ouro'], 1, .3, 1); F.gasta(); out.append(F.assa())
    for i, o in enumerate(out): rv.ver(o, A.em('talha-%d.png' % i))
    sys.exit()
if __name__ == '__main__' and 'esboco' in sys.argv:
    import time, ver as w
    t0 = time.time(); c, ca, cab, ore, de, ol = lobo_barro(.007); print('barro', time.time() - t0); ms = [c, ca, cab, *ore, de]; ms += pelo_lobo(c, ca, cab) + [(lambda q: f.junta(q[0], *[q[2].move(M) for M in q[4]]))(torque(c, cab))] if 'pelo' in sys.argv else []; print(len(ms), time.time() - t0)
    m = f.junta(*[f.Malha(q.V, q.tri()) for q in ms]); print(w.argila(A.em('esboco-lobo.png'), m, vistas=((35, 8, 1.1), (90, 6, 1.1), (180, 14, 1.1)), perto=[((0, 1.22, .4), 1.1, 0, 3), ((0, 1.22, .4), 1.1, 40, 5), ((0, 1.22, .3), 1.3, 90, 3)], lado=520, colunas=3, ss=1)); sys.exit()

VISTAS_ = {'lar': ((25, 30, 1.2), (90, 25, 1.2), (0, 60, 1.2)), 'roda-luz': ((20, -25, 1.2), (20, 25, 1.2), (0, 0, 1.2)), 'estatua': ((28, 8, 1.15), (90, 6, 1.1), (205, 16, 1.1)), 'folha-dentro': ((0, 0, 1.5), (35, 5, 1.2))}
PERTO = {'folha-dentro': [((.35, 2.05, .03), .9, 10, 5), ((1.0, 1.36, .05), .55, 25, 10), ((.45, 1.25, .03), .9, -10, 0)], 'escudo-1': [((0, .0, .05), .7, 25, 10), ((.4, 0, .02), .5, 60, 5), ((0, 0, 0), 1.2, 180, 0)], 'tesoura': [((0, 0, 0), 2.6, 30, -25), ((4.0, .2, 0), 2.2, 40, -15), ((-1.2, .2, 0), 2.6, 10, -30)], 'banco-corte': [((1.17, .35, 0), .8, 60, 10), ((.6, .35, .2), .9, 15, 12), ((-1.0, .4, 0), .9, -140, 20)], 'mesa-conselho': [((1.3, .35, 0), 1.2, 60, 5), ((1.3, .15, .45), .7, 40, 12), ((1.2, .76, .2), 1.2, 30, 30)], 'cadeira-alta': [((0, .85, -.2), .95, 0, 5), ((.26, 1.28, -.2), .55, 40, 5), ((0, .35, .26), .8, 25, 12)], 'lar': [((-.4, .2, .5), 1.1, 20, 20), ((.8, .4, .3), .8, 40, 15), ((1.5, .15, 0), 1.0, 80, 20)], 'braseiro': [((0, 1.0, .2), .7, 20, 15), ((0, .5, 0), .8, 30, 10), ((.2, .05, .2), .5, 45, 25)], 'lampadario': [((0, 1.35, 0), .6, 20, 12), ((0, .75, 0), .45, 0, 5), ((0, .08, .1), .5, 20, 25)], 'roda-luz': [((0, .03, .86), .5, 0, -15), ((.33, .03, .8), .5, 20, 20), ((0, 0, 0), .8, 20, -30)], 'estatua': [((0, 1.50, .36), 1.3, 0, 2), ((0, 1.50, .36), 1.3, 40, 4), ((0, .95, .2), 1.7, 70, 5), ((0, .30, .7), 1.2, 25, 14)]}
MEIO = ('lobo', 'moveis', 'paredes', 'lar')        # (baked at twice the side they go out with: each point of the pack is the mean of four, and a ribbon's edge is a clean line)


def metade(a, n, o):
    """The pictures at half their side: metal or paint by the greater part, and the colour only of the points that are of that part."""
    q = lambda x: x.reshape(x.shape[0] // 2, 2, x.shape[1] // 2, 2, -1); a, n, o = (np.asarray(x, F32) for x in (a, n, o)); e = 255. if a.max() > 1.5 else 1.; m = q(o[..., 2] > (127 if o.max() > 1.5 else .5)); mm = m.mean((1, 3), keepdims=True) > .5; w = (m == mm).astype(F32); w /= w.sum((1, 3), keepdims=True); oo = q(o).mean((1, 3)); oo[..., 2] = mm[:, 0, :, 0, 0] * (255. if o.max() > 1.5 else 1.); A_ = (q(a) * w).sum((1, 3))
    return np.round(A_).astype(np.uint8) if e > 1 else A_, q(n).mean((1, 3)), oo


def solda(l, graus):
    """One level's points that are the same place on the piece and in the picture, made one where their normals agree within `graus` (from afar a bar's edge needs no second point)."""
    V, N, uv, F, *re = l; _, g = np.unique(np.c_[V.round(5), uv.round(5)], axis=0, return_inverse=True); g = g.ravel(); M = np.zeros((g.max() + 1, 3)); np.add.at(M, g, N); M /= np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9); ok = np.ones(len(M), bool); np.logical_and.at(ok, g, (N * M[g]).sum(1) > math.cos(math.radians(graus)))
    c = np.where(ok[g], g, len(M) + np.arange(len(V))); _, i, j = np.unique(c, return_index=True, return_inverse=True); return (V[i], np.where(ok[g][i][:, None], M[g][i], N[i]).astype(N.dtype), uv[i], j.ravel()[F].astype(F.dtype), *re)


def pacote(grava_):
    """Every set that is ready, weighed one by one; with «grava», js/nobre-nordico-4.js. (The pictures' names end in -4: the people's five files share one shelf.)"""
    from pacote import Pacote; P = Pacote('nordico'); antes = 0; pasta = None if grava_ else A.em('js')
    if pasta: os.makedirs(pasta, exist_ok=True)
    for s_ in A.FEITO:
        if not os.path.exists(A.em(s_ + '.pkl')): print('  sem', s_); continue
        d = A.abre(s_)
        for n, x in d['tex'].items(): P.tex(n + '-4', *A.leva(n, *(metade(*x['t']) if n in MEIO and x['t'][0].shape[0] > 512 else x['t'])), heroi=n in A.herois, q=A.Q.get(n, A.Q0), leve=True)
        for n, x in d['modelos'].items(): P.modelo(n, x.get('set', s_) + '-4', [solda(l, 85 if i else 8) for i, l in enumerate(x['lods'])], x.get('anc'))
        k = sum(len(v) if isinstance(v, str) else sum(len(q) for q in v.values() if isinstance(q, str)) if isinstance(v, dict) else 0 for g in P.d.values() for v in (g.values() if isinstance(g, dict) else [])); print('  %-9s %5.0f KB' % (s_, (k - antes) / 1024)); antes = k
    print(P.grava(sufixo='-4', pasta=pasta))


if __name__ == '__main__':
    import ver as w
    a = sys.argv[1:]
    if 'pacote' in a: pacote(GRAVA)
    for s_ in A.FEITO:
        if s_ not in a: continue
        import time; t0 = time.time(); A.FEITO[s_](); print('%s: %.0f s' % (s_, time.time() - t0), flush=True)
        if 'ver' in a:
            d = A.abre(s_)
            for k, x in d['modelos'].items(): fo = A.em('ver-%s%s.png' % (k, '-noite' if 'noite' in a else '')); V = np.asarray(x['lods'][0][0]); print(k, [len(q[3]) for q in x['lods']], V.min(0).round(3), V.max(0).round(3), '%.0f s' % w.folha(fo, x['lods'][0], *d['tex'][x.get('set', s_)]['t'], vistas=VISTAS_.get(k, ((25, 12, 1), (90, 8, 1), (200, 14, 1))), perto=PERTO.get(k), lado=560, colunas=3, legenda=k, noite='noite' in a, ss=1 if RASO else 2), flush=True)
