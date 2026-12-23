# nordico_fora: what the Norse hall wears outside — «a floresta entalhada» (planos/vitrine.md §9): the carved boards either side of its
# doors, a great beast among serpents; the gables, two beasts at the tree; the dragons that end the ridges and the barge boards; the
# openwork comb of the ridge; the doors with their iron; the round shields; two picture stones; the staves, the shingles, the strips.
#   VENV/bin/python arte/nobre/povos/nordico_fora.py [what …] [--rapido] [--pesa | --grava]
# what: painel porta empena escudos dragao crista pedra faixas prancha telha base liso (all by default). Each is made and kept in
# $NOBRE_RASCUNHO/fora; --rapido draws at half the points (a draft); --grava writes js/nobre-nordico-3.js with what is there.
# What weaves is drawn by `trama`: each ribbon a line with its width, its crossings found and laid over and under by turns, the higher
# one hiding the lower — a true relief, never a pattern.
import os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import grego_fora as gf
from grego_fora import f, mo, nd, np, skia, Folha, Pacote, ruido, lin, hexa, ver, mapas, pano_, recorte, longe, leves, tempfile
from scipy.spatial import cKDTree
from cores import NORDICO as C_

DIR = os.path.join(os.environ.get('NOBRE_RASCUNHO') or os.path.join(tempfile.gettempdir(), 'nobre-nordico'), 'fora')
CARV, PINHO, VERM, AMAR, PRETO, AZUL, LA, VERDE, PEDRA = (C_[k] for k in ('carvalho', 'pinho', 'vermelho', 'amarelo', 'preto', 'azul', 'la', 'verde', 'pedra'))
# (outside, under the northern sky and in its long shade, the woods and the earths go a step paler than in the hall: from the square
# the carving has to stand out of its dark ground)
VERM, AMAR, VERDE = '#b5432c', '#dca94c', '#648560'
MEL, DRG, FERRO, OURO, OURO_ASP, FUNDO = '#d2a267', '#ad7038', '#3d3b3a', '#e2b45c', .36, '#1a0f0a'
RAP = '--rapido' in sys.argv; SS = 1 if RAP else 2
via, cur, bez, fita = mo.via, mo.curva, mo.bez, mo.fita
P_ = lambda pts: (lambda c, p: c.drawPath(via(np.asarray(pts, float), True), p))
S_ = lambda pts, n=10: (lambda c, p: c.drawPath(via(cur(np.asarray(pts, float), n, True), True), p))


# ------------------------------ wood ------------------------------
def lenho(F, cor, seed=1, ao_longo='y', k=.34, tabuas=None):
    """Timber: a fine grain the way of the board, a slow cloud, the axe's facets. tabuas: the boards' edges across the grain (metres), each its own tone and its joint."""
    ny, nx = F.ny, F.nx; y = ao_longo == 'y'; e = 18
    a = ruido(max(16, ny // e), nx, max(3, .006 * F.px), seed, 4, F.em_x, F.em_y) if y else ruido(ny, max(16, nx // e), max(3, .006 * F.px), seed, 4, F.em_x, F.em_y)
    g = nd.zoom(a, (ny / a.shape[0], nx / a.shape[1]), order=1)[:ny, :nx]; n = ruido(ny, nx, .16 * F.px, seed + 3, 4, F.em_x, F.em_y); F.c[:] = lin(hexa(cor)); F.c *= (1 + g * k + n * .22)[..., None]; F.r[:] = np.clip(.62 + g * .10 + n * .06, .35, .95); F.z += g * .0011 + n * .0008
    if tabuas is not None:
        X = (np.arange(nx) + .5) / F.px if y else (np.arange(ny)[::-1] + .5) / F.py; r = np.random.default_rng(seed); T = np.asarray(tabuas, float); i = np.clip(np.searchsorted(T, X, 'right') - 1, 0, len(T) - 2); d = np.minimum(X - T[i], T[i + 1] - X); tom = (1 + r.uniform(-.20, .20, len(T)))[i]; dz = -np.clip(1 - d / .007, 0, 1) * .010 + r.uniform(-.0025, .0025, len(T))[i]
        s = (lambda v: v[None, :]) if y else (lambda v: v[:, None]); F.c *= s(tom)[..., None]; F.z += s(dz).astype(np.float32); F.c *= (1 - .75 * s(np.clip(1 - d / .006, 0, 1)))[..., None]
    return F


def acaba(F, po=.55, qu=.35, r=.012, fundo=.60):
    """The carver's hand, soot in the hollows, the edges rubbed pale by weather."""
    F.mao(.0008, .04); fu = F.fundos(.016); F.c *= (1 - fundo * fu)[..., None]; F.gasta(poeira='#5b4634', k_po=po, k_qu=qu, r=r); q = np.clip(F.quinas(.007) * 1.1, 0, .55) * (F.m < .5); F.c += (lin(hexa('#c7a57a')) * .8 - F.c) * (q * .45)[..., None]; w = np.clip(ruido(F.ny, F.nx, .22 * F.px, F.seed + 41, 5, F.em_x, F.em_y) * 1.3 - .30, 0, .5); F.c *= (1 - w * .35)[..., None]


# ------------------------------ ribbons that weave ------------------------------
def fio(pts, w, alto=.02, cor=MEL, n=24, tipo='cobra', fecha=False, liso=False):
    """A ribbon: its line through pts (smoothed), its half width — a number or a list along it —, how high its back stands, its paint; tipo: how its skin is cut."""
    P = np.asarray(pts, float) if liso else cur(pts, n, fecha); P = np.vstack([P, P[:1]]) if fecha else P; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); m = max(8, int(s[-1] / .004)); q = np.linspace(0, s[-1], m + 1); P = np.stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])], 1)
    W = np.interp(q / s[-1], np.linspace(0, 1, len(w)), w) if np.ndim(w) else np.full(m + 1, float(w)); return dict(P=P, w=W, s=q, alto=alto, cor=cor, tipo=tipo, fecha=fecha)


def espelha(fs, x):
    out = []
    for q in fs: q = dict(q); q['P'] = q['P'] * [-1, 1] + [2 * x, 0]; out.append(q)
    return out


def cruza(A, B, eu):
    """Where two lines cross: (index on A, index on B)."""
    k = 3; a, b = A[::k], B[::k]; d1, d2 = np.diff(a, axis=0), np.diff(b, axis=0); r = b[None, :-1] - a[:-1, None]; den = d1[:, None, 0] * d2[None, :, 1] - d1[:, None, 1] * d2[None, :, 0]
    with np.errstate(divide='ignore', invalid='ignore'): t = (r[..., 0] * d2[None, :, 1] - r[..., 1] * d2[None, :, 0]) / den; u = (r[..., 0] * d1[:, None, 1] - r[..., 1] * d1[:, None, 0]) / den
    i, j = np.nonzero((t >= 0) & (t < 1) & (u >= 0) & (u < 1)); o = [((p + t[p, q]) * k, (q + u[p, q]) * k) for p, q in zip(i, j)]
    return [(p, q) for p, q in o if not eu or q - p > 12]


def trama(F, fios, amp=.012, base=0., volta=None, quina=.75):
    """The ribbons laid on the sheet, over and under by turns. volta: the sheet repeats at this length (its copies either side weave too). → which ribbon shows (−1: none), its height."""
    fios = list(fios); n0 = len(fios)
    if volta: fios = fios + [dict(q, P=q['P'] + [s * volta, 0], de=i) for s in (-1, 1) for i, q in enumerate(fios)]
    X = [[] for _ in fios]; pares = []
    for a in range(len(fios)):
        for b in range(a, len(fios)):
            A, B = fios[a]['P'], fios[b]['P']
            if a != b and ((A.max(0) < B.min(0)).any() or (B.max(0) < A.min(0)).any()): continue
            for p, q in cruza(A, B, a == b): k = len(pares); pares.append([(a, p), (b, q)]); X[a].append((p, k, 0)); X[b].append((q, k, 1))
    viz = {}  # (over and under: the two at a crossing differ, and so do two crossings that follow each other on a ribbon)
    liga = lambda u, v: (viz.setdefault(u, []).append(v), viz.setdefault(v, []).append(u))
    for k in range(len(pares)): liga((k, 0), (k, 1))
    for x in X:
        x.sort()
        for (_, k, l), (_, k2, l2) in zip(x[:-1], x[1:]): liga((k, l), (k2, l2))
    lado = {}
    for u in viz:
        if u in lado: continue
        lado[u] = 1; fila = [u]
        while fila:
            v = fila.pop()
            for w in viz[v]:
                if w not in lado: lado[w] = -lado[v]; fila.append(w)
    for k in range(len(pares)):
        if lado[(k, 0)] == lado[(k, 1)]: lado[(k, 1)] = -lado[(k, 0)]
    Z = np.full(F.z.shape, -9., np.float32); ID = np.full(F.z.shape, -1, np.int16); Q = np.zeros_like(Z); S = np.zeros_like(Z); L = np.zeros_like(Z)
    for i, q in enumerate(fios):
        P, W = q['P'], q['w']; n = len(P); x = X[i]
        if volta and (P[:, 0].max() < -.1 or P[:, 0].min() > volta + .1): continue
        E = np.zeros(n)
        if x:
            t = np.array([p for p, _, _ in x]); v = np.array([lado[(k, l)] for _, k, l in x], float); g = np.arange(n); j = np.clip(np.searchsorted(t, g) - 1, 0, max(0, len(t) - 2))
            if len(t) > 1: u = np.clip((g - t[j]) / np.maximum(t[j + 1] - t[j], 1), 0, 1); u = np.clip(u * 1.5 - .25, 0, 1); u = u * u * (3 - 2 * u); E = v[j] * (1 - u) + v[j + 1] * u
            else: E[:] = v[0]
        cortes = [0] + [int((a[0] + b[0]) / 2) for a, b in zip(x[:-1], x[1:])] + [n - 1]
        for a, b in zip(cortes[:-1], cortes[1:]):
            a, b = max(0, a - 3), min(n, b + 4); C = P[a:b]; r = W[a:b].max() + 2 / F.px; x0, x1 = (C[:, 0].min() - r) * F.px, (C[:, 0].max() + r) * F.px; y0, y1 = F.ny - (C[:, 1].max() + r) * F.py, F.ny - (C[:, 1].min() - r) * F.py; x0, x1, y0, y1 = max(0, int(x0)), min(F.nx, int(x1) + 1), max(0, int(y0)), min(F.ny, int(y1) + 1)
            if x1 <= x0 or y1 <= y0: continue
            gx, gy = np.meshgrid((np.arange(x0, x1) + .5) / F.px, (F.ny - np.arange(y0, y1) - .5) / F.py); d, k = cKDTree(C).query(np.stack([gx.ravel(), gy.ravel()], 1), distance_upper_bound=r); m = np.isfinite(d); k = k[m] + a; d = d[m]; w = W[k]; ok = d < w; k, d, w = k[ok], d[ok], w[ok]; idx = np.flatnonzero(m)[ok]; yy, xx = np.divmod(idx, x1 - x0); yy += y0; xx += x0
            t = np.clip((w - d) / (w * quina), 0, 1); h = base + E[k] * amp + q['alto'] * np.minimum(1, w / W.max() * 1.15) * (.30 + .70 * np.sqrt(np.maximum(1 - (1 - t) ** 2, 0))); v = h > Z[yy, xx]; yy, xx, k = yy[v], xx[v], k[v]
            Z[yy, xx] = h[v]; ID[yy, xx] = q.get('de', i); Q[yy, xx] = d[v] / w[v]; S[yy, xx] = q['s'][k]; L[yy, xx] = w[v]
    dentro = ID >= 0; F.z = np.where(dentro, np.maximum(F.z, Z), F.z).astype(np.float32); dentro &= F.z <= Z + 1e-5; ID = np.where(dentro, ID, -1)
    borda = np.clip(nd.gaussian_filter((~dentro).astype(np.float32), 1.0 * F.ss), 0, 1)
    for i in range(n0):
        q = fios[i]; m = (ID == i).astype(np.float32)
        if not m.any(): continue
        F.pinta(m, q['cor'], .92, .55 if q['tipo'] != 'ferro' else .42, 1 if q['tipo'] in ('ferro', 'ouro') else 0)
        if q['tipo'] in ('cobra', 'fera'):
            t = Q; v = m * np.exp(-((t - .60) / .085) ** 2) * (L > .012); F.z -= (v * np.minimum(.0045, L * .12)).astype(np.float32); F.c *= (1 - .62 * v)[..., None]   # (the double line that follows a body)
            p = .034 if q['tipo'] == 'cobra' else .052; w = np.clip(np.cos((S / p + (Q if q['tipo'] == 'cobra' else Q * Q) * .9) * 2 * np.pi) * 3 - 1.9, 0, 1) * m * (Q < .47) * (L > .016); F.z -= (w * .0032).astype(np.float32); F.c *= (1 - .50 * w)[..., None]
        F.c *= (1 - .35 * borda * m)[..., None]
    return ID, Z


def tira_fundo(F, m, fundo, cor=FUNDO, larg=.008):
    """A field sunk between its frames, sooted; its floor left by the gouge."""
    F.z -= F.secao(m, 'chanfro', larg) * fundo; n = ruido(F.ny, F.nx, .018 * F.px, 9, 3, F.em_x, F.em_y); F.z += n * .0016 * (m > .5); F.pinta(m, cor, .92, .85); F.c *= (1 + n * .20 * m)[..., None]


def cabeca(F, x, y, g, k=1., vira=False, cor=MEL, base=.05, jub=VERM, olho=AMAR, ouro=False):
    """The head of a beast in profile, its neck coming from behind (−x), looking along g: the long lip curled up, the round snout, the almond eye that fills the cheek, the lappet thrown back."""
    g = g + np.pi if vira else g; T = lambda pts: mo.poe(pts, x, y, g, k, vira); C = lambda pts, n=8: T(cur(pts, n, True))
    fo = [([(-.10, .035), (-.20, .115), (-.33, .150), (-.44, .110), (-.46, .050), (-.40, .040), (-.36, .085), (-.27, .085), (-.17, .035), (-.12, -.02)], jub, .75),  # (the lappet)
          ([(-.02, -.055), (.10, -.085), (.22, -.115), (.33, -.110), (.38, -.075), (.33, -.075), (.22, -.070), (.10, -.035), (.0, -.01)], cor, .8),  # (the lower jaw)
          ([(-.13, -.055), (-.12, .050), (-.03, .105), (.09, .092), (.20, .062), (.30, .070), (.37, .115), (.40, .175), (.45, .165), (.45, .085), (.39, .010), (.29, -.020), (.17, -.022), (.06, -.040), (-.03, -.085)], cor, 1.)]
    tudo = np.zeros_like(F.z)
    for pts, c, h in fo:
        m = F.mascara(lambda cv, p: cv.drawPath(via(C(pts), True), p)); F.z = np.where(m > .5, base + F.secao(m, 'redondo', .035 * k) * .026 * h * k ** .5, F.z).astype(np.float32); F.pinta(m, c, .94, .5); q = np.exp(-((F.dist(m, teto=.04 * k) - .012 * k) / (.0032 * k)) ** 2) * (m > .5); F.z -= (q * .0035).astype(np.float32); F.c *= (1 - .6 * q)[..., None]; tudo = np.maximum(tudo, m)
    e = F.mascara(lambda cv, p: cv.drawPath(via(C([(-.055, .030), (.010, .070), (.090, .055), (.140, .030), (.080, .012), (.005, .006)]), True), p)); F.poe(e, .007 * k, 'redondo', .018 * k, 'soma'); F.pinta(e, OURO if ouro else olho, .97, OURO_ASP if ouro else .5, 1 if ouro else 0)
    e = F.mascara(lambda cv, p: mo.disco(cv, p, *T([(.035, .036)])[0], .020 * k)); F.pinta(e, PRETO, .95, .3, 0)
    e = F.mascara(lambda cv, p: [mo.disco(cv, p, *T([(.36, .055)])[0], .012 * k)] + [cv.drawPath(via(T([(a, -.022), (a + .028, -.026), (a + .012, -.062)]), True), p) for a in (.09, .15, .21, .27)]); F.pinta(e, LA, .8, .5, 0)
    return tudo


def pata(F, x, y, g, k=1., cor=MEL, base=.030):
    """A foot that grips: the pad and three claws curled round what they hold."""
    T = lambda pts: mo.poe(pts, x, y, g, k); m = F.mascara(lambda c, p: [c.drawPath(fita(T(bez((-.02, 0), (.05, a), (.11, a * 1.9), (.135, a * 2.2 - .055), 12)), [.052 * k, .044 * k, .034 * k, .008 * k]), p) for a in (-.045, .0, .045)] + [mo.disco(c, p, x, y, .050 * k)]); F.z = np.where(m > .5, base + F.secao(m, 'redondo', .02 * k) * .020, F.z).astype(np.float32); F.pinta(m, cor, .94, .5)
    u = F.mascara(lambda c, p: [c.drawPath(fita(T(bez((.09, a * 1.7), (.12, a * 2.0), (.13, a * 2.1 - .02), (.14, a * 2.2 - .065), 8)), [.030 * k, .006 * k]), p) for a in (-.045, .0, .045)]); F.poe(u, .006, 'redondo', .01, 'soma'); F.pinta(u, LA, .92, .5)


def espir(x, y, r, a0, v=1.4): return mo.espiral(x, y, r, r * .16, a0, v)


# ------------------------------ the sheets ------------------------------
W, H = 2048, 1024
LUG = {'painel': (0, 0, 694, 1024), 'porta': (700, 0, 292, 1024), 'empena': (1000, 0, 1048, 766), 'escudos': (1000, 772, 1048, 252)}
W2, H2 = 1024, 1024
LUG2 = {'dragao': (0, 0, 560, 664), 'crista': (0, 672, 560, 280), 'pedra': (568, 0, 456, 850)}
def uvde(L, n, W=W, H=H): x, y, w, h = L[n]; return ((x + .6) / W, 1 - (y + h - .6) / H, (x + w - .6) / W, 1 - (y + .6) / H)
def folha(L, n, w, h, seed, cor=CARV, **k): x, y, a, b = L[n]; r = 2 if RAP else 1; return Folha(w, h, a / w / r, SS, em_x=False, W=a // r, H=b // r, seed=seed, cor=cor, **k)


def quadro(F, b=.075, cor=CARV, linha=VERM):
    """The border of a carved board: a raised frame with a painted line and a row of bosses."""
    w, h = F.w, F.h; q = F.mascara(lambda c, p: mo.ret(c, p, 0, 0, w, h)) - F.mascara(lambda c, p: mo.ret(c, p, b, b, w - b, h - b)); F.poe(np.clip(q, 0, 1), .050, 'chanfro', .010); l = F.mascara(lambda c, p: c.drawRect(skia.Rect.MakeLTRB(b * .5, b * .5, w - b * .5, h - b * .5), mo.traca(p, b * .30))); F.cava(l, .008, 'chanfro', .006); F.pinta(l, linha, .9, .6)


PW, PH = 1.9, 2.8
def painel():
    """The board by the door: the great beast climbs, a hip in a whorl, its head bent back over its own neck, and three serpents hold it."""
    F = folha(LUG, 'painel', PW, PH, 7); lenho(F, '#8a5a33', 3, 'y', .30); F.z += .0; m = F.mascara(lambda c, p: mo.ret(c, p, .075, .075, PW - .075, PH - .075)); tira_fundo(F, m, .012); quadro(F)
    corpo = fio([(.50, .62), (.33, .98), (.52, 1.36), (.98, 1.50), (1.40, 1.66), (1.58, 2.02), (1.36, 2.42), (.92, 2.50), (.62, 2.26), (.66, 1.98)], [.075, .135, .110, .085, .105, .118, .085, .066, .058, .056], .040, MEL, tipo='fera')
    cauda = fio([(.50, .66), (.70, .36), (1.12, .26), (1.52, .42), (1.58, .80), (1.24, .98), (.90, .82), (.98, .56), (1.20, .56)], [.060, .046, .040, .036, .032, .028, .024, .018, .010], .026, MEL, tipo='fera')
    perna = fio([(1.46, 1.74), (1.68, 1.46), (1.64, 1.14), (1.30, 1.10), (1.02, 1.24), (.74, 1.12), (.66, .92)], [.080, .046, .036, .034, .032, .030, .046], .028, MEL, tipo='fera')
    coxa = fio([(.36, 1.02), (.20, .70), (.24, .34), (.56, .19), (.86, .18)], [.080, .048, .036, .032, .046], .028, MEL, tipo='fera')
    A = fio([(.18, .16), (.36, .46), (.86, .62), (1.38, .62), (1.70, .94), (1.50, 1.36), (1.02, 1.74), (.46, 1.70), (.20, 2.02), (.34, 2.48), (.82, 2.66), (1.34, 2.62), (1.72, 2.36), (1.70, 1.94), (1.34, 1.88)], [.012, .024, .027, .028, .028, .028, .028, .028, .028, .028, .028, .028, .028, .030, .034], .019, VERM)
    B = fio([(1.72, .16), (1.40, .18), (1.02, .44), (.54, .44), (.18, .50), (.16, 1.18), (.34, 1.56), (.78, 1.62), (1.20, 1.32), (1.72, 1.66), (1.74, 2.10), (1.40, 2.20), (1.06, 2.22), (.94, 2.60), (.52, 2.62), (.18, 2.30), (.26, 1.92)], [.010, .022, .025, .026, .026, .026, .026, .026, .026, .026, .026, .026, .026, .026, .026, .028, .032], .017, AMAR)
    C = fio([(.86, 1.02), (1.10, .76), (1.42, .24), (1.74, .56), (1.40, .84), (1.12, 1.10), (.78, 1.34), (.60, 1.78), (.86, 2.06), (1.22, 2.02), (1.30, 1.50), (.98, 1.12), (.42, 1.20), (.20, 1.36)], [.010, .018, .020, .021, .021, .021, .021, .021, .021, .021, .021, .021, .022, .026], .014, VERDE)
    D = fio([(1.12, 2.60), (1.30, 2.30), (1.10, 1.96), (.80, 1.74), (.50, 1.90), (.44, 2.30), (.70, 2.44), (1.10, 2.36), (1.56, 2.46), (1.62, 2.16)], [.026, .021, .021, .021, .021, .021, .021, .021, .018, .008], .014, AMAR)
    E = fio([(1.02, 1.00), (1.22, 1.24), (1.54, 1.22), (1.74, 1.44), (1.44, 1.52), (1.16, 1.36), (.98, 1.16), (.74, .92), (.62, .74), (.40, .80), (.30, .56), (.44, .30), (.68, .22)], [.010, .018, .020, .020, .020, .020, .020, .020, .020, .020, .020, .020, .026], .014, VERM)
    ID, Z = trama(F, [corpo, cauda, perna, coxa, A, B, C, D, E], .013, .012)
    for x, y, r, a in ((.345, .965, .105, 1.2), (1.50, 1.86, .092, 3.4)):  # (the whorls of the hip and the shoulder)
        s = F.mascara(lambda c, p: c.drawPath(fita(espir(x, y, r, a, 1.7), [r * .30, r * .14]), p)); F.poe(s, .010, 'redondo', r * .12, 'soma'); F.pinta(s, OURO, .95, OURO_ASP, 1)
    pata(F, .66, .94, -1.9); pata(F, .84, .19, .75, .9); pata(F, .92, 1.235, 2.7, .9)
    cabeca(F, .665, 1.90, -1.42, 1.12, True, MEL, .056, VERM, ouro=True); cabeca(F, 1.29, 1.875, np.pi - .15, .40, False, VERM, .046, AMAR, LA); cabeca(F, .275, 1.87, -1.2, .38, True, AMAR, .046, VERM, LA); cabeca(F, .185, 1.40, 1.9, .30, False, VERDE, .042, AMAR, LA)
    acaba(F); mp = mapas(F, .010); A_ = pano_(F, .010, .022, uvde(LUG, 'painel'), None, 5600); L_ = longe(A_, 700); return dict(mapa=mp, modelos={'painel-fora': [A_, L_], 'painel-fora-2': [vidro(A_), vidro(L_)]})


def vidro(M):
    """The same skin seen in a glass (the other side of the door)."""
    V, N, U, T = M; k = np.array([-1., 1, 1]); return V * k, N * k, U, np.asarray(T)[:, ::-1]


EW, EH = 4.5, 3.3
def empena():
    """The gable: the tree, a beast on either side of it with its neck thrown over the other's, serpents in the corners."""
    F = folha(LUG, 'empena', EW, EH, 11); m = EW / 2; lenho(F, '#8a5a33', 5, 'y', .30); teto = lambda x: EH * np.clip(1 - np.abs(x - m) / m, 0, 1); b = .16
    tri = F.mascara(P_([(b * 1.6, b * .8), (EW - b * 1.6, b * .8), (m, EH - b * 1.35)])); tira_fundo(F, tri, .012); fora = F.mascara(P_([(0, 0), (EW, 0), (m, EH)])) - tri; F.poe(np.clip(fora, 0, 1), .045, 'chanfro', .012)
    l = F.mascara(lambda c, p: c.drawPath(via([(b * .95, b * .42), (EW - b * .95, b * .42), (m, EH - b * .85)], True), mo.traca(p, .035))); F.cava(l, .008, 'chanfro', .008); F.pinta(l, VERM, .92, .6)
    corpo = fio([(.92, .42), (.80, .72), (1.10, .98), (1.50, 1.00), (1.86, 1.16), (2.00, 1.52), (2.24, 1.86), (2.44, 2.16), (2.28, 2.44), (2.12, 2.36)], [.050, .130, .110, .095, .125, .115, .085, .066, .056, .054], .040, MEL, tipo='fera')
    cauda = fio([(.94, .46), (1.22, .26), (1.70, .26), (1.96, .52), (1.66, .72), (1.36, .56), (1.02, .30), (.62, .28)], [.050, .040, .034, .030, .028, .026, .022, .012], .026, MEL, tipo='fera')
    perna = fio([(1.88, 1.26), (2.08, .98), (1.94, .70), (1.58, .56), (1.40, .34)], [.080, .046, .036, .034, .050], .028, MEL, tipo='fera')
    coxa = fio([(.82, .78), (.60, .56), (.70, .34), (1.02, .22)], [.078, .044, .034, .046], .028, MEL, tipo='fera')
    A = fio([(.42, .24), (.80, .40), (1.18, .70), (1.30, 1.16), (1.62, 1.44), (1.92, 1.26), (1.78, .92), (1.36, .84), (1.02, 1.12), (.90, .98)], [.010, .024, .027, .028, .028, .028, .028, .028, .028, .034], .019, VERM)
    B = fio([(1.60, .22), (1.86, .40), (1.78, .84), (1.40, 1.20), (1.62, 1.68), (1.98, 1.72), (2.08, 2.10), (2.02, 2.52)], [.010, .022, .025, .026, .026, .026, .026, .032], .017, AMAR)
    D = fio([(.60, .20), (.40, .30), (.70, .58), (1.00, .60), (1.22, .36), (1.50, .40), (1.52, .80), (1.24, 1.06), (1.36, 1.44), (1.70, 1.60), (1.86, 1.96), (1.76, 2.16)], [.026, .021, .021, .021, .021, .021, .021, .021, .021, .021, .018, .008], .014, VERDE)
    E = fio([(m - .16, .22), (1.98, .30), (1.52, .20), (1.30, .50), (1.70, .98), (2.06, 1.10), (2.10, 1.60), (1.86, 1.86), (1.98, 2.20), (m - .10, 2.62)], [.008, .018, .020, .020, .020, .020, .020, .020, .020, .026], .014, VERM)
    meio = [corpo, cauda, perna, coxa, A, B, D, E]; tronco = fio([(m, .20), (m, .80), (m, 1.40), (m, 2.0), (m, 2.86)], [.085, .055, .050, .042, .018], .030, VERDE, tipo='cobra')
    ID, Z = trama(F, meio + espelha(meio, m) + [tronco], .013, .012)
    for s in (0, 1):
        for x, y, r, a in ((.815, .745, .100, 1.2), (1.945, 1.36, .092, 3.4)): x = EW - x if s else x; q = F.mascara(lambda c, p: c.drawPath(fita(espir(x, y, r, a, -1.7 if s else 1.7), [r * .30, r * .14]), p)); F.poe(q, .010, 'redondo', r * .12, 'soma'); F.pinta(q, OURO, .95, OURO_ASP, 1)
        X = lambda x: EW - x if s else x; G = lambda g: np.pi - g if s else g
        pata(F, X(1.42), .36, G(-2.0)); pata(F, X(1.00), .25, G(.85), .9)
        cabeca(F, X(2.03), 2.27, G(np.pi + .75), .98, not bool(s), MEL, .056, VERM, ouro=True); cabeca(F, X(.875), .93, G(np.pi + .8), .36, not bool(s), VERM, .046, AMAR, LA); cabeca(F, X(2.00), 2.56, G(1.75), .34, bool(s), AMAR, .046, VERM, LA)
    for y, r in ((.36, .30), (.62, .20)):  # (roots, a pair of leaves)
        q = F.mascara(lambda c, p: [c.drawPath(fita(bez((m, y), (m + s * r * .4, y - .02), (m + s * r * .9, y - .10), (m + s * r, y - .20), 14), [.05, .02]), p) for s in (-1, 1)]); F.poe(q, .030, 'redondo', .02); F.pinta(q, VERDE, .9)
    q = F.mascara(lambda c, p: [c.drawPath(fita(espir(m + s * .07, 2.80 - j * .15, .06 + j * .02, np.pi / 2 - s * 1.3, 1.2 * s), [.034, .012]), p) for s in (-1, 1) for j in range(2)]); F.poe(q, .045, 'redondo', .014); F.pinta(q, VERDE, .92)
    acaba(F); mp = mapas(F, .012); A_ = pano_(F, .012, .040, uvde(LUG, 'empena'), teto, 5800); return dict(mapa=mp, modelos={'empena-fora': [A_, longe(A_, 700)]})


def porta():
    """A leaf of four tarred boards in a carved frame; three straps of iron from the hinge, each opening in horns; between them a ring knotted with a four-lobed band; the ring in a beast's mouth."""
    w, h = 1.2, 4.2; F = folha(LUG, 'porta', w, h, 31); lenho(F, '#a06c3c', 8, 'y', .42, np.linspace(0, w, 5) + [0, .02, -.015, .02, 0]); F.z += .018
    q = np.clip(F.mascara(lambda c, p: mo.ret(c, p, 0, 0, w, h)) - F.mascara(lambda c, p: mo.ret(c, p, .10, .10, w - .10, h - .10)), 0, 1); F.poe(q, .014, 'chanfro', .008, 'soma'); F.pinta(q, '#6e4224', .85); l = F.mascara(lambda c, p: c.drawRect(skia.Rect.MakeLTRB(.05, .05, w - .05, h - .05), mo.traca(p, .026))); F.pinta(l, VERM, .9, .6); F.cava(l, .005, 'chanfro', .006)
    ferro = lambda pts, k, a=.016: fio(pts, k, a, FERRO, tipo='ferro'); I = []
    for y in (.62, 2.10, 3.58):
        I.append(ferro([(.0, y), (.35, y), (.70, y), (1.02, y)], [.050, .044, .036, .020], .020))
        for s in (-1, 1): I.append(ferro([(.16, y), (.20, y + s * .18), (.38, y + s * .30), (.58, y + s * .26), (.64, y + s * .14), (.52, y + s * .10)], [.030, .032, .028, .024, .020, .010])); I.append(ferro([(.72, y), (.80, y + s * .12), (.94, y + s * .20), (1.04, y + s * .14), (.98, y + s * .08)], [.020, .022, .020, .015, .008]))
    for y in (1.36, 2.84):
        t = np.linspace(0, 2 * np.pi, 240, endpoint=False); I.append(fio(np.stack([.60 + .235 * np.cos(t), y + .235 * np.sin(t)], 1), .021, .014, FERRO, tipo='ferro', fecha=True, liso=True)); r = .215 + .115 * np.cos(4 * t); I.append(fio(np.stack([.60 + r * np.cos(t), y + r * np.sin(t)], 1), .019, .014, FERRO, tipo='ferro', fecha=True, liso=True))
    trama(F, I, .006, float(np.median(F.z)))
    for y in (.62, 2.10, 3.58): e = F.mascara(lambda c, p: [mo.disco(c, p, x, y, .017) for x in (.05, .24, .43, .62, .82)]); F.poe(e, .012, 'redondo', .015, 'soma'); F.pinta(e, '#55524e', 1, .4, 1)
    e = F.mascara(lambda c, p: [mo.disco(c, p, x, y, .014) for x in (.05, w - .05) for y in np.arange(.25, h - .2, .37)]); F.poe(e, .012, 'redondo', .012, 'soma'); F.pinta(e, FERRO, 1, .4, 1)
    X, Y = .90, 1.72; e = F.mascara(lambda c, p: mo.disco(c, p, X, Y, .115)); F.z = np.where(e > .5, .036 + F.secao(e, 'redondo', .05) * .018, F.z).astype(np.float32); F.pinta(e, FERRO, 1, .42, 1); e = F.mascara(lambda c, p: [c.drawPath(fita([(X + np.cos(a) * .045, Y + np.sin(a) * .045), (X + np.cos(a) * .10, Y + np.sin(a) * .10)], [.010, .022]), p) for a in np.arange(12) * np.pi / 6]); F.cava(e, .006, 'redondo', .006); e = F.mascara(lambda c, p: mo.disco(c, mo.traca(p, .034), X, Y - .12, .115)); F.z = np.where(e > .5, .062 + F.secao(e, 'redondo', .017) * .030, F.z).astype(np.float32); F.pinta(e, '#5a5651', 1, .34, 1)
    acaba(F, .5, .25, .010, .5); mp = mapas(F, .008); A_ = pano_(F, .009, .024, uvde(LUG, 'porta'), None, 2900); return dict(mapa=mp, modelos={'porta-folha': [A_, longe(A_, 600)]})


def escudos():
    """Four round shields of painted boards, an iron boss, a rim of rawhide stitched and nailed."""
    x, y, a, b = LUG['escudos']; s = .92; F = folha(LUG, 'escudos', s * 1048 / 252, s, 41); lenho(F, '#8a5a30', 12, 'x', .3); mods = {}; c0 = [(i + .5) * F.w / 4 for i in range(4)]; R = .43
    X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py)
    for i, cx in enumerate(c0):
        dx, dy = X - cx, Y - s / 2; r = np.hypot(dx, dy); an = np.arctan2(dy, dx); den = (r < R + .02).astype(np.float32); cs = [(VERM, LA), (AZUL, AMAR), (LA, PRETO), (AMAR, VERM)][i]
        if i == 0: g = np.sin(an * 2 - 0) > 0
        elif i == 1: g = np.sin((an + (r / R) * 2.2) * 4) > 0
        elif i == 2: g = (np.abs(dx) < .075) | (np.abs(dy) < .075)
        else: g = np.sin((an - (r / R) * 1.5) * 3) > 0
        F.pinta(den, cs[0], .92, .62); F.pinta(den * g, cs[1], .92, .62); F.c *= (1 + ruido(F.ny, F.nx, .03 * F.px, 60 + i, 4) * .28 * den)[..., None]
        F.z = np.where(den > .5, .010 + .045 * np.clip(1 - (r / R) ** 2, 0, 1), F.z); F.z -= (np.clip(1 - np.abs(((dx + 9) % .115) - .0575) / .004, 0, 1) * .005 * (r < R * .95)).astype(np.float32); fr = np.clip(1 - np.abs(((dx + 9) % .115) - .0575) / .003, 0, 1) * (r < R * .95); F.c *= (1 - .7 * fr)[..., None]
        aro = ((r > R - .045) & (r < R + .02)).astype(np.float32); F.poe(aro, .014, 'redondo', .02, 'soma'); F.pinta(aro, '#4a3424', .95, .6); pr = F.mascara(lambda c, p: [mo.disco(c, p, cx + np.cos(q) * (R - .015), s / 2 + np.sin(q) * (R - .015), .010) for q in np.arange(20) * np.pi / 10]); F.poe(pr, .008, 'redondo', .008, 'soma'); F.pinta(pr, '#6a655f', 1, .4, 1)
        F.pinta((r < .145).astype(np.float32), FERRO, 1, .42, 1); F.z = np.where(r < .145, .058, F.z); F.z = np.where(r < .098, .058 + .075 * np.sqrt(np.clip(1 - (r / .098) ** 2, 0, 1)), F.z).astype(np.float32); pr = F.mascara(lambda c, p: [mo.disco(c, p, cx + np.cos(q) * .122, s / 2 + np.sin(q) * .122, .011) for q in np.arange(8) * np.pi / 4]); F.poe(pr, .008, 'redondo', .008, 'soma'); F.pinta(pr, '#7a746c', 1, .36, 1)
        if i == 2: q = F.mascara(lambda c, p: [c.drawPath(fita(espir(cx + a * .22, s / 2 + b_ * .22, .085, np.arctan2(-b_, -a), 1.4), [.030, .012]), p) for a in (-1, 1) for b_ in (-1, 1)]); F.pinta(q, VERM, .92, .6)
    acaba(F, .4, .25, .010, .35); mp = mapas(F, .010); uv = uvde(LUG, 'escudos'); q = nd.gaussian_filter(F.z, .010 * F.px)
    def disco(cx, aneis, lados):  # (rings of points, the back a plain cone behind)
        V, U = [], []; 
        for r in aneis:
            for k in range(lados): a = 2 * np.pi * k / lados; px, py = cx + np.cos(a) * r, s / 2 + np.sin(a) * r; z = float(q[min(F.ny - 1, int(F.ny - py * F.py)), min(F.nx - 1, int(px * F.px))]) if r < R else .004; V.append((np.cos(a) * r, np.sin(a) * r, z)); U.append((uv[0] + px / F.w * (uv[2] - uv[0]), uv[1] + py / F.h * (uv[3] - uv[1])))
        T = [(i * lados + k, i * lados + (k + 1) % lados, (i + 1) * lados + (k + 1) % lados) for i in range(len(aneis) - 1) for k in range(lados)] + [(i * lados + k, (i + 1) * lados + (k + 1) % lados, (i + 1) * lados + k) for i in range(len(aneis) - 1) for k in range(lados)]; T = [(a, c, b) for a, b, c in T]
        V, U, T = np.array(V), np.array(U), np.array(T); mm = f.fecha_normais(f.Malha(V, T, uv=U), 50); return mm.V, mm.N, mm.uv, mm.tri()
    for i, cx in enumerate(c0): mods['escudo-fora-%d' % (i + 1)] = [disco(cx, (.004, .06, .092, .105, .145, .28, R - .01, R + .012), 24), disco(cx, (.004, .1, R + .01), 10)]
    return dict(mapa=mp, modelos=mods)


# ---- what is cut out: the dragon, the comb, the stone
DW, DH = 1.62, 1.92
def dragao():
    """A dragon's neck and head cut from a thick plank, in relief on both its faces: the jaws open, the tongue curled, a mane of whorls down the neck, gold on the edges."""
    F = folha(LUG2, 'dragao', DW, DH, 51); lenho(F, '#936030', 9, 'y', .30)
    pesc = cur([(.10, .0), (.13, .40), (.26, .78), (.30, 1.10), (.40, 1.42), (.62, 1.60), (.82, 1.565), (.98, 1.465), (1.14, 1.455), (1.28, 1.535), (1.33, 1.69), (1.45, 1.775), (1.55, 1.69), (1.53, 1.50), (1.40, 1.36), (1.18, 1.305), (.96, 1.25), (.78, 1.18), (.70, 1.04), (.70, .78), (.66, .46), (.56, .20), (.52, .0)], 10, False)
    mand = cur([(.72, 1.14), (.92, 1.12), (1.14, 1.085), (1.32, 1.04), (1.46, 1.06), (1.40, .95), (1.26, .92), (1.06, .93), (.98, .78), (.90, .92), (.70, .92)], 8, True); lin_ = cur([(.86, 1.17), (1.10, 1.22), (1.30, 1.20), (1.46, 1.24), (1.56, 1.16), (1.50, 1.06), (1.44, 1.12)], 10)
    cr = [(x, y, r, a) for x, y, r, a in ((.13, .60, .105, .2), (.20, .98, .11, .2), (.265, 1.28, .110, .0), (.41, 1.545, .100, -.3))]
    ling = F.mascara(lambda c, p: c.drawPath(fita(lin_, [.05, .055, .05, .045, .035, .02]), p)); mm = F.mascara(P_(mand)); mp_ = F.mascara(P_(pesc)); mj = F.mascara(lambda c, p: [c.drawPath(fita(espir(x, y, r, a, 1.35), [r * .62, r * .34]), p) for x, y, r, a in cr] + [mo.disco(c, p, x, y, r * .55) for x, y, r, a in cr])
    dn = F.mascara(lambda c, p: [c.drawPath(via([(x, 1.345 + (x - 1.0) * .10), (x + .062, 1.350 + (x - 1.0) * .10), (x + .015, 1.255 - g + (x - 1) * .05)], True), p) for x, g in ((.98, .0), (1.08, .0), (1.18, .02), (1.30, .085))] + [c.drawPath(via([(x, 1.10 - (x - .9) * .10), (x + .05, 1.10 - (x - .9) * .12), (x + .010, 1.170 + g - (x - .9) * .10)], True), p) for x, g in ((.95, .0), (1.05, .0), (1.14, .01), (1.27, .075))])
    ch = F.mascara(lambda c, p: c.drawPath(fita(bez((.74, 1.50), (.62, 1.74), (.36, 1.89), (.17, 1.83), 14), [.090, .070, .040]), p))  # (a horn swept back)
    tudo = np.maximum.reduce([ling, mm, mp_, mj, dn, ch])
    for m, b, a, l, cor in ((mj, .0, .030, .035, VERM), (dn, .0, .018, .012, LA), (ling, .0, .024, .02, VERM), (mm, .004, .036, .045, DRG), (mp_, .010, .046, .070, DRG)):
        F.z = np.where(m > .5, b + F.secao(m, 'redondo', l) * a, F.z).astype(np.float32); F.pinta(m, cor, .93, .5)
        if cor == DRG: q = np.exp(-((F.dist(m, teto=.08) - .026) / .0055) ** 2) * (m > .5); F.z -= (q * .010).astype(np.float32); F.pinta(np.clip(q * 1.4, 0, 1), PRETO, .8)
    F.z = np.where(ch > .5, .034 + F.secao(ch, 'redondo', .03) * .034, F.z).astype(np.float32); F.pinta(ch, AMAR, .93, .45)
    su = F.mascara(lambda c, p: [c.drawPath(fita(bez((x, 1.33 + d), (x + .05, 1.41 + d), (x + .11, 1.41 + d), (x + .15, 1.35 + d), 10), [.004, .013, .004]), p) for x, d in ((1.08, .0), (1.17, .025), (1.26, .07))] + [c.drawPath(fita(bez((.82, 1.02), (1.0, 1.0), (1.16, 1.01), (1.32, .985), 10), [.004, .012, .004]), p)])  # (the wrinkles of its muzzle, its cheek, its jaw)
    F.poe(su, -.012, 'redondo', .008, 'soma'); F.pinta(su, PRETO, .75)
    # (down the neck a sunken field, three cords plaited in it)
    es = (F.dist(mp_, teto=.09) > .046) * (mp_ > .5) * (np.arange(F.ny)[::-1, None] / F.py < 1.17); es = es.astype(np.float32); F.z = np.where(es > .5, .026, F.z).astype(np.float32); F.pinta(es, FUNDO, .85, .85)
    ei = cur([(.325, -.06), (.375, .20), (.455, .52), (.490, .80), (.500, 1.02), (.545, 1.20)], 40, False); t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ei, axis=0).T))]); d_ = np.gradient(ei, axis=0); d_ /= np.hypot(*d_.T)[:, None]; lado = np.stack([d_[:, 1], -d_[:, 0]], 1); amp = np.interp(t, [0, t[-1] * .75, t[-1]], [.128, .098, .060])
    z0 = F.z.copy(); c0 = F.c.copy(); r0 = F.r.copy() if hasattr(F, 'r') else None; trama(F, [fio(ei + lado * (np.sin(t * 2 * np.pi / .54 + k * 2 * np.pi / 3) * amp)[:, None], .034, .022, c, liso=True) for k, c in enumerate((AMAR, VERM, LA))], .010, .030); fora = es < .5; F.z = np.where(fora, z0, F.z).astype(np.float32); F.c = np.where(fora[..., None], c0, F.c)
    ou = lambda m, a, l: (F.poe(m, a, 'redondo', l, 'soma'), F.pinta(m, OURO, 1, OURO_ASP, 1))
    e = F.mascara(S_([(.64, 1.420), (.76, 1.475), (.90, 1.420), (1.02, 1.330), (.90, 1.325), (.76, 1.345)])); ou(e, .018, .03); e = F.mascara(S_([(.71, 1.405), (.78, 1.438), (.88, 1.400), (.955, 1.345), (.88, 1.348), (.78, 1.366)])); F.pinta(e, LA, .95, .4, 0); e = F.mascara(lambda c, p: mo.disco(c, p, .840, 1.385, .025)); F.poe(e, .008, 'redondo', .02, 'soma'); F.pinta(e, PRETO, .97, .25, 0)
    e = F.mascara(lambda c, p: [c.drawPath(fita(bez((.54, 1.50), (.70, 1.575), (.90, 1.50), (1.12, 1.345), 14), [.02, .070, .030]), p), c.drawPath(fita(espir(1.435, 1.625, .080, 2.2, 1.3), [.032, .013]), p), c.drawPath(fita(espir(.595, 1.290, .085, .6, -1.5), [.034, .013]), p), mo.disco(c, p, 1.44, 1.47, .020), c.drawPath(fita(bez((.355, 1.185), (.46, 1.160), (.58, 1.160), (.715, 1.150), 10), [.046, .046]), p)]); ou(e, .014, .018)
    e = F.mascara(lambda c, p: [c.drawPath(fita(espir(x, y, r * .80, a, 1.25), [r * .16, r * .08]), p) for x, y, r, a in cr]); F.poe(e, .010, 'redondo', .01, 'soma'); F.pinta(e, OURO, 1, OURO_ASP, 1)
    acaba(F, .5, .3, .012, .5); uv = uvde(LUG2, 'dragao', W2, H2); A_ = recorte(F, np.where(np.arange(F.ny)[:, None] > F.ny - .01 * F.py, 0, tudo), uv, .055, .055, .014, 2900, .010, True, .045); L_ = longe(A_, 430); mp = mapas(F, .010); return dict(mapa=mp, modelos={'dragao-fora': [A_, L_]})


KW, KH = 1.3, .65
def crista():
    """A length of the ridge's comb, cut through: two serpents that loop and cross, a leaf between."""
    F = folha(LUG2, 'crista', KW, KH, 53); lenho(F, '#936030', 10, 'x', .3); u = KW / 2; fs = []
    for i in range(-1, 3): x = i * u; fs.append(fio([(x - .02, .08), (x + .10, .30), (x + .30, .46), (x + .44, .36), (x + .34, .22), (x + .20, .34), (x + .18, .50), (x + .30, .60)], [.030, .034, .034, .032, .030, .028, .024, .012], .022, VERM if i % 2 else MEL)); fs.append(fio([(u - x + .02, .08), (u - x - .10, .30), (u - x - .30, .46), (u - x - .44, .36), (u - x - .34, .22), (u - x - .20, .34), (u - x - .18, .50), (u - x - .30, .60)], [.030, .034, .034, .032, .030, .028, .024, .012], .022, MEL if i % 2 else VERM))
    ID, Z = trama(F, fs, .008, .010); g = F.faixa(0, .11); F.z = np.where(g > .5, .035, F.z).astype(np.float32); F.pinta(g, CARV, .9); g2 = F.faixa(.035, .075); F.pinta(g2, AMAR, .85); F.z -= g2 * .005
    m = np.maximum((ID >= 0).astype(np.float32), g)
    for i in range(-1, 3):
        for x, v, c in ((i * u + .30, False, VERM if i % 2 else MEL), (u - i * u - .30, True, MEL if i % 2 else VERM)): m = np.maximum(m, cabeca(F, x + (.02 if v else -.02), .545, np.pi - .35 if not v else .35, .30, v if v else False, c, .020, AMAR, LA) if -.2 < x < KW + .2 else 0)
    acaba(F, .5, .3, .012, .45); m[:, :2] = 0; m[:, -2:] = 0; A_ = recorte(F, m, uvde(LUG2, 'crista', W2, H2), .030, .030, .012, 600, .008, True, .022); return dict(mapa=mapas(F, .008), modelos={'crista-fora': [A_, longe(A_, 150)]})


TW, TH = 1.18, 2.2
def cavalo_(x, y, k, vira):
    """A horse and its rider in the flat way of the picture stones."""
    T = lambda p: mo.poe(np.asarray(p, float), x, y, 0, k, vira); q = []
    q.append(('claro', T(cur([(.30, .62), (.40, .78), (.50, .92), (.60, .96), (.72, .86), (.70, .80), (.58, .82), (.56, .66), (.52, .50), (.30, .44), (.0, .44), (-.20, .48), (-.34, .46), (-.40, .60), (-.28, .68), (.0, .62)], 6, True))))
    for a, b, c in ((-.34, -.42, .06), (-.24, -.16, .0), (.34, .52, .06), (.44, .36, .0), (-.28, -.30, .0), (.40, .44, .02)): q.append(('claro', fita([(a, .52), (a + (b - a) * .4 + .04, .28), (b, c + .02)] if False else T([(a, .52), (a + (b - a) * .4 + .04, .28), (b, c + .02), (b + .06, c)]), [.10 * k, .055 * k, .04 * k, .04 * k])))
    q.append(('claro', fita(T(bez((-.36, .60), (-.56, .62), (-.60, .40), (-.54, .18), 12)), [.05 * k, .08 * k, .02 * k]))); q.append(('verm', T(cur([(-.10, .60), (-.12, .86), (-.02, 1.02), (.10, 1.00), (.14, .84), (.10, .60), (.14, .36), (.04, .34)], 6, True)))); q.append(('claro', T(cur([(-.03, 1.02), (-.04, 1.14), (.02, 1.22), (.08, 1.16), (.12, 1.10), (.08, 1.02)], 5, True)))); q.append(('verm', T([(-.08, 1.14), (.02, 1.30), (.11, 1.14)])))
    q.append(('claro', fita(T([(.06, .90), (.26, .82), (.42, .86)]), .045 * k))); q.append(('claro', fita(T([(-.20, .60), (.66, 1.30)]), .022 * k))); return q


def pedra():
    """A picture stone: under its rounded head the sun's wheel between two serpents, a ship under a chequered sail with its shields, the sea, a rider welcomed with a horn. No writing on it."""
    F = folha(LUG2, 'pedra', TW, TH, 61, PEDRA, asp=.82); n = ruido(F.ny, F.nx, .10 * F.px, 3, 6, False); g = ruido(F.ny, F.nx, 4, 5, 3, False); F.c[:] = lin(hexa('#8f887c')); F.c *= (1 + n * .22 + g * .16)[..., None]; F.z += n * .006 + g * .0010; m = TW / 2
    con = np.concatenate([[(.10, 0), (.10, .5), (.15, 1.0), (.19, 1.42), (.15, 1.55)], cur([(.05, 1.66), (.08, 1.92), (.28, 2.12), (m, 2.185), (TW - .28, 2.12), (TW - .08, 1.92), (TW - .05, 1.66)], 8), [(TW - .15, 1.55), (TW - .19, 1.42), (TW - .15, 1.0), (TW - .10, .5), (TW - .10, 0)]]); M = F.mascara(P_(con)); d = F.dist(M, teto=.2)
    cores = dict(claro='#c9bda4', verm='#a23c28', preto='#2a2522', am='#c08f3c'); campo = (d > .085) & (np.arange(F.ny)[::-1, None] / F.py > .30); F.z -= nd.gaussian_filter(campo.astype(np.float32), .004 * F.px) * .018; F.pinta(campo.astype(np.float32), '#5d2a20', .70, .85); F.c *= (1 + n * .4 * campo)[..., None]
    def poe(tipo, quem, a=.016, l=.012):
        k = F.mascara(lambda c, p: [quem(c, p)] if callable(quem) else [c.drawPath(q if isinstance(q, skia.Path) else via(q, True), p) for q in quem]) * campo; F.poe(k, a, 'chanfro', l, 'soma'); F.pinta(k, cores[tipo], .85, .75)
    orla = np.exp(-((d - .045) / .010) ** 2) * (np.arange(F.ny)[::-1, None] / F.py > .28); F.z -= (orla * .010).astype(np.float32); F.pinta(np.clip(orla, 0, 1), cores['verm'], .85, .8)
    poe('claro', lambda c, p: [mo.disco(c, mo.traca(p, .020), m, 1.86, .17)]); poe('am', lambda c, p: [c.drawPath(fita(bez((m, 1.86), (m + np.cos(a) * .07, 1.86 + np.sin(a) * .07), (m + np.cos(a + .7) * .13, 1.86 + np.sin(a + .7) * .13), (m + np.cos(a + 1.3) * .15, 1.86 + np.sin(a + 1.3) * .15), 12), [.012, .045, .020]), p) for a in np.arange(6) * np.pi / 3])
    for s in (-1, 1): poe('claro', [fita([(m + s * a, b) for a, b in cur([(.20, 1.64), (.30, 1.68), (.36, 1.80), (.30, 1.92), (.24, 1.86), (.27, 1.80)], 8)], [.012, .030, .030, .026, .022, .012])])
    y = 1.02; casco = cur([(.24, y + .20), (.30, y + .06), (.46, y), (m, y - .015), (TW - .46, y), (TW - .30, y + .06), (TW - .24, y + .20)], 8); poe('preto', [fita(casco, [.022, .050, .070, .075, .070, .050, .022])]); poe('claro', [fita(espir(.255 if s < 0 else TW - .255, y + .235, .045, -np.pi / 2, 1.3 * s), [.026, .010]) for s in (-1, 1)])
    poe('claro', [fita([(m, y + .05), (m, y + .58)], .018)]); vx = [(m - .27 + i * .09, y + .24 + j * .075) for i in range(6) for j in range(4)]
    for t in (0, 1): poe(('verm', 'claro')[t], lambda c, p: [c.drawPath(via(mo.poe([(.045, 0), (0, .037), (-.045, 0), (0, -.037)], a + .045, b + .037), True), p) for i, (a, b) in enumerate(vx) if (i + i // 4) % 2 == t], .012, .008)
    poe('claro', [fita([(m - .30, y + .56), (m + .30, y + .56)], .018), fita([(m - .29, y + .56), (.30, y + .14)], .008), fita([(m + .29, y + .56), (TW - .30, y + .14)], .008)]); poe('am', lambda c, p: [mo.disco(c, p, m - .24 + i * .08, y + .055, .030) for i in range(7)]); poe('claro', lambda c, p: [(mo.disco(c, p, m - .20 + i * .08, y + .135, .020), c.drawPath(fita([(m - .20 + i * .08, y + .09), (m - .20 + i * .08, y + .12)], .03), p)) for i in range(6) if i not in (2, 3)])
    poe('claro', lambda c, p: [c.drawPath(fita([(X, .90 - j * .035 + .012 * np.sin((X * 9 + j * .5) * 2 * np.pi)) for X in np.linspace(.18, TW - .18, 60)], .012), p) for j in range(2)], .010, .005)
    for t, q in cavalo_(.45, .38, .34, False): poe(t, [q])
    dx = .88; poe('verm', [cur([(dx - .09, .39), (dx - .05, .60), (dx - .035, .70), (dx + .035, .70), (dx + .06, .56), (dx + .10, .39)], 5, True)]); poe('claro', lambda c, p: [mo.disco(c, p, dx, .745, .032), c.drawPath(fita([(dx - .02, .67), (dx - .10, .66), (dx - .135, .72)], .020), p), c.drawPath(fita(bez((dx - .135, .70), (dx - .16, .74), (dx - .155, .78), (dx - .125, .80), 8), [.012, .028]), p), c.drawPath(fita(bez((dx + .02, .76), (dx + .08, .72), (dx + .07, .62), (dx + .09, .54), 8), [.02, .012]), p)])
    v = np.clip(ruido(F.ny, F.nx, .13 * F.px, 71, 5, False) * 1.8 - .5, 0, .8); F.pinta(v, '#a3a58a', .55, .9); v = np.clip(ruido(F.ny, F.nx, .06 * F.px, 73, 5, False) * 2 - .9, 0, .8) * np.clip(1.2 - np.arange(F.ny)[::-1, None] / F.py / .8, 0, 1); F.pinta(v, '#4d5a35', .7, .95); F.gasta(k_po=.5, k_qu=.35, r=.012); fu = F.fundos(.014); F.c *= (1 - .45 * fu)[..., None]
    uv = uvde(LUG2, 'pedra', W2, H2); A_ = recorte(F, M, uv, .115, .115, .016, 2600, .012, False, .06); return dict(mapa=mapas(F, .012), modelos={'pedra-runas': [A_, longe(A_, 420)]})


# ------------------------------ what runs along a wall (2048 × 512, 4.8 m round) and what covers it ------------------------------
FL = 4.8
ALT = [('entalhe-fora', .46), ('batente-fora', .22), ('cordao-fora', .11), ('viga-fora', .38)]
def faixas():
    r = 2 if RAP else 1; WW, HH = 2048 // r, 512 // r; tot = sum(h for _, h in ALT); out = []; tr = {}; y = 0
    for i, (n, h) in enumerate(ALT):
        v0, v1 = round(y / tot * HH), round((y + h) / tot * HH); y += h; F = Folha(FL, h, WW / FL, SS, em_x=True, W=WW, H=v1 - v0, seed=70 + i, cor=CARV); lenho(F, '#805230', 20 + i, 'x', .32)
        if n == 'entalhe-fora':  # (four beasts in a chain, each biting the next one's back, two serpents through them all)
            tira_fundo(F, F.faixa(.045, .415), .008); F.poe(np.clip(1 - F.faixa(.045, .415), 0, 1), .026, 'chanfro', .008); 
            for a in (.012, .426): g = F.faixa(a, a + .022); F.pinta(g, VERM, .9, .6); F.cava(g, .005, 'chanfro', .005)
            u = FL / 4; fs = []
            for k in range(4): x = k * u; fs.append(fio([(x + .02, .10), (x + .16, .30), (x + .40, .36), (x + .60, .22), (x + .84, .10), (x + 1.06, .18), (x + 1.16, .32), (x + 1.02, .375)], [.012, .034, .046, .040, .042, .038, .030, .026], .022, MEL, tipo='fera'))
            t = np.linspace(0, FL, 481); fs.append(fio(np.stack([t + .10 * np.sin(t * 2 * np.pi / u * 2 + .6), .23 + .125 * np.sin(t * 2 * np.pi / u * 2 + 2.2)], 1), .017, .013, VERM, liso=True)); fs.append(fio(np.stack([t + .07 * np.sin(t * 2 * np.pi / u * 2 + 2.6), .23 - .12 * np.sin(t * 2 * np.pi / u + .4)], 1), .015, .011, AMAR, liso=True)); trama(F, fs, .008, .008, FL)
            for k in range(4): 
                for d in (-FL, 0, FL): x = k * u + .97 + d; (cabeca(F, x, .372, np.pi + .25, .30, True, MEL, .034, VERM, AMAR) if -.3 < x < FL + .3 else None)
        elif n == 'batente-fora':
            tira_fundo(F, F.faixa(.028, .192), .006); F.poe(np.clip(1 - F.faixa(.028, .192), 0, 1), .020, 'chanfro', .006); t = np.linspace(0, FL, 481); trama(F, [fio(np.stack([t, .11 + .052 * np.sin(t * 2 * np.pi / .48 + a)], 1), .021, .013, c, liso=True) for a, c in ((0, MEL), (2.094, VERM), (4.189, AMAR))], .007, .006, FL)
        elif n == 'cordao-fora': F.perfil([(.055 + .055 * np.sin(a), .020 * np.cos(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 16)]); m = F.mascara(lambda c, p: [c.drawPath(fita([(j * .08 - .035, -.01), (j * .08 + .035, .12)], .012), p) for j in range(-1, 62)]); F.cava(m, .010, 'redondo', .006); k = F.mascara(lambda c, p: [c.drawPath(fita([(j * .24 - .035 + .04, -.01), (j * .24 + .075, .12)], .066), p) for j in range(-1, 21)]); F.pinta(k, VERM, .85)
        else:  # (a beam: chamfers stopped by lambs' tongues, a row of cut teeth, painted by turns)
            F.perfil([(0, -.012), (.03, .012), (.35, .012), (.38, -.012)]); g = F.mascara(lambda c, p: [c.drawPath(via([(j * .16 + .008, .10), (j * .16 + .152, .10), (j * .16 + .08, .215)], True), p) for j in range(30)]); F.cava(g, .014, 'chanfro', .010); F.pinta(g, VERM, .92, .6); g = F.mascara(lambda c, p: [c.drawPath(via([(j * .16 + .088, .230), (j * .16 + .232, .230), (j * .16 + .16, .115)], True), p) for j in range(-1, 30)]); F.cava(g, .014, 'chanfro', .010); F.pinta(g, AMAR, .85, .6)
            for a in (.055, .262): g = F.faixa(a, a + .018); F.cava(g, .007, 'chanfro', .005); F.pinta(g, PRETO, .8)
        acaba(F, .5, .32, .010, .5); out.insert(0, F.assa()); tr[n] = (v0 / HH, v1 / HH, h)
    return dict(mapa=[np.concatenate([o[i] for o in out]) for i in range(3)], trims=tr)


def prancha():
    """The wall of staves: upright oak trunks split and let one into the other, tarred, silvered where the rain runs, their treenails in rows."""
    N = 512 if RAP else 1024; F = Folha(1.8, 1.8, N / 1.8, SS, em_x=True, em_y=True, W=N, H=N, seed=21, cor=CARV); xs = np.array([0, .27, .50, .79, 1.03, 1.30, 1.53, 1.8]); lenho(F, '#9a6c42', 31, 'y', .55, xs); X = (np.arange(F.nx) + .5) / F.px; i = np.clip(np.searchsorted(xs, X, 'right') - 1, 0, 6); d = np.minimum(X - xs[i], xs[i + 1] - X); F.z += (np.where(i % 2 == 0, .016, 0) + np.sqrt(np.clip(1 - (1 - np.clip(d / .10, 0, 1)) ** 2, 0, 1)) * .022).astype(np.float32)[None]
    n = np.clip(nd.zoom(ruido(max(32, F.ny // 10), F.nx, .035 * F.px, 33, 5, True, True), (10 if F.ny % 10 == 0 else F.ny / max(32, F.ny // 10), 1), order=1)[:F.ny] * 1.5, -1, 1); F.pinta(np.clip(n, 0, .8), '#8d7a63', .50, .8); F.pinta(np.clip(-n - .15, 0, .8), '#24140c', .65, .5)
    r = np.random.default_rng(5); no = [(xs[k] + (xs[k + 1] - xs[k]) * r.uniform(.3, .7), r.uniform(.1, 1.7), r.uniform(.014, .026)) for k in range(7)]; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]
    for a, b, k in no: q = np.hypot((X[None] - a) / k, (Y - b) / (k * 1.7)); F.c *= (1 - .55 * np.exp(-((q - 1) / .35) ** 2) - .35 * np.exp(-(q / .7) ** 2))[..., None]; F.z -= (np.exp(-((q - 1) / .3) ** 2) * .003).astype(np.float32)
    e = F.mascara(lambda c, p: [mo.disco(c, p, (xs[k] + xs[k + 1]) / 2 + s * .05, y, .013) for k in range(7) for y in (.16, 1.06) for s in ((-1, 1) if k % 2 == 0 else (0,))]); F.poe(e, .010, 'redondo', .010, 'soma'); F.pinta(e, '#94683c', .8); acaba(F, .5, .28, .012, .55); return dict(mapa=F.assa())


def telha():
    """Shingles of split pine, their ends cut to a tongue, five courses to the metre and six: tar in the laps, silver on the backs, here and there a new one, moss."""
    N = 512 if RAP else 1024; F = Folha(1.6, 1.6, N / 1.6, SS, em_x=True, em_y=True, W=N, H=N, seed=23, cor=CARV); lenho(F, '#7d6a55', 41, 'y', .45); r = np.random.default_rng(6); nc, nt = 5, 9; hc = 1.6 / nc; z0 = F.z.copy(); base = F.c.copy(); X = (np.arange(F.nx) + .5) / F.px; Y = (F.ny - np.arange(F.ny) - .5) / F.py; F.z[:] = -1; tom = np.ones_like(F.z); cor = np.zeros_like(F.z)
    for j in range(nc):  # (each course: from its tip y0 up under the next; what is nearer the tip lies higher)
        y0 = j * hc; v = ((Y - y0 + .10) % 1.6) - .10; w = r.uniform(.8, 1.2, nt); xs = np.concatenate([[0], np.cumsum(w / w.sum() * 1.6)]) + (j % 2) * .09; Xm = (X - xs[0]) % 1.6 + xs[0]; i = np.clip(np.searchsorted(xs, Xm, 'right') - 1, 0, nt - 1); L = xs[i + 1] - xs[i]; q = np.abs((Xm - xs[i]) / L - .5) * 2; cai = r.uniform(-.012, .012, nt)[i]
        ponta = cai + .085 * (1 - np.sqrt(np.clip(1 - q ** 2.4, 0, 1))); vv = v[:, None]; m = (vv > ponta[None]) & (vv < hc * 1.35) & (q[None] < .955); h = .030 - vv * .070 + r.uniform(-.003, .003, nt)[i][None] - np.clip(1 - (vv - ponta[None]) / .010, 0, 1) * .005 - np.clip((q[None] - .86) / .10, 0, 1) * .004
        s = m & (h > F.z); F.z = np.where(s, h, F.z).astype(np.float32); tom = np.where(s, (1 + r.uniform(-.24, .24, nt))[i][None], tom); cor = np.where(s, (r.uniform(0, 1, nt) > .88)[i][None] * 1., cor)
    vao = F.z < -.5; F.z = np.where(vao, -.012, F.z).astype(np.float32) + (z0 * .8).astype(np.float32); F.c = base * tom[..., None]; F.pinta(cor.astype(np.float32), '#a77a49', .55); F.pinta(vao.astype(np.float32), '#120b07', .9); b = np.clip((nd.maximum_filter1d(F.z, int(.02 * F.py), axis=0, origin=int(.02 * F.py) // 2 - 1) - F.z - .006) / .012, 0, 1); F.c *= (1 - .70 * nd.gaussian_filter(b, 1.5))[..., None]
    n = np.clip(ruido(F.ny, F.nx, .20 * F.px, 45, 5, True, True) * 1.8 - .55, 0, .8); F.pinta(n * np.clip(F.fundos(.02) + .35, 0, 1), '#56613a', .65, .95); acaba(F, .4, .3, .012, .35); return dict(mapa=F.assa())


def base():
    """The dry-laid footing: split boulders in two courses, small ones wedged between, moss in the joints."""
    r = 2 if RAP else 1; F = Folha(2.4, .6, 1024 / 2.4 / r, SS, em_x=True, em_y=True, W=1024 // r, H=256 // r, seed=25, cor=PEDRA, asp=.85); g = np.random.default_rng(8); pts = []
    for j, (y, n) in enumerate(((.13, 5), (.31, 9), (.47, 5))): pts += [((i + .5 + g.uniform(-.25, .25)) * 2.4 / n + j * .2, y + g.uniform(-.03, .03)) for i in range(n)]
    P = np.array(pts); P[:, 0] %= 2.4; Q = np.concatenate([P + [a, b] for a in (-2.4, 0, 2.4) for b in (-.6, 0, .6)]); X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py); n1 = ruido(F.ny, F.nx, .06 * F.px, 3, 4, True, True) * .035; d, k = cKDTree(Q * [1, 1.5]).query(np.stack([(X + n1).ravel(), ((Y + n1 * .6) * 1.5).ravel()], 1), k=2); k = k[:, 0].reshape(X.shape) % len(P); e = ((d[:, 1] - d[:, 0]) / 2).reshape(X.shape); t = np.clip(e / .055, 0, 1); n = ruido(F.ny, F.nx, .03 * F.px, 7, 5, True, True)
    F.z = (np.sqrt(1 - (1 - t) ** 2) * .060 + n * .006 + g.uniform(-.012, .012, len(P))[k]).astype(np.float32); F.c[:] = lin(hexa('#8b857a')); F.c *= (1 + g.uniform(-.24, .20, len(P))[k] + n * .30)[..., None]; F.c *= np.where((k % 4 == 0)[..., None], np.array([1.08, 1, .90]), 1); F.pinta(np.clip(1 - e / .012, 0, 1), '#1c1a16', .85, .95); v = np.clip(1 - e / .030, 0, 1) * np.clip(ruido(F.ny, F.nx, .15 * F.px, 9, 4, True, True) * 2, 0, 1); F.pinta(v, '#4f5b33', .75, .95); F.gasta(k_po=.4, k_qu=.35); return dict(mapa=F.assa())


def liso():
    """Hewn timber without a joint, near white, its grain along u: any beam, post or rail (its colour takes any tint)."""
    F = Folha(1.6, .4, 320, 2, em_x=True, em_y=True, W=512, H=128, seed=27, cor='#d9c7ac'); lenho(F, '#dcc9ae', 51, 'x', .42); F.z += ruido(F.ny, F.nx, .05 * F.px, 3, 3, True, True) * .0018; F.gasta(k_po=.35, k_qu=.2, r=.008); return dict(mapa=F.assa())


FAZ = dict(painel=painel, porta=porta, empena=empena, escudos=escudos, dragao=dragao, crista=crista, pedra=pedra, faixas=faixas, prancha=prancha, telha=telha, base=base, liso=liso)
def cola(d, L, W, H, cor):
    A = [np.zeros((H, W, 3), np.float32) + c for c in (cor, [0, 0, 1], [1, .7, 0])]
    for k, (x, y, w, h) in L.items():
        if k not in d: continue
        for a, b in zip(A, d[k]['mapa']): b = np.asarray(b, np.float32); a[y:y + h, x:x + w] = b if b.shape[:2] == (h, w) else np.repeat(np.repeat(b, 2, 0), 2, 1)[:h, :w]
    return A


def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ if os.path.exists(os.path.join(DIR, k + '.pkl'))}
    P.tex('fora', *leves(*cola(d, LUG, W, H, [.25, .15, .09])), heroi=True, q=dict(a=54, n=29, o=20), leve=True); P.tex('peca-fora', *leves(*cola(d, LUG2, W2, H2, [.25, .15, .09])), q=dict(a=54, n=28, o=20), leve=True)
    for k in d:
        for n, l in d[k].get('modelos', {}).items(): P.modelo(n, 'fora' if k in LUG else 'peca-fora', l)
    if 'faixas' in d:
        P.tex('faixa-fora', *leves(*d['faixas']['mapa']), heroi=True, q=dict(a=56, n=32, o=22))
        for n, (a, b, h) in d['faixas']['trims'].items(): P.trim(n, 'faixa-fora', (a, b), h, FL)
    for n, q, m in (('prancha', dict(a=52, n=28, o=20), (1.8, 1.8)), ('telha', dict(a=54, n=30, o=22), (1.6, 1.6)), ('base', dict(a=56, n=34, o=24), (2.4, .6)), ('liso', dict(a=66, n=40, o=30), (1.6, .4))):
        if n in d: P.tex(n + '-fora', *leves(*d[n]['mapa']), q=q); P.tile(n + '-fora', n + '-fora', m)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); leva = '--grava' in sys.argv or '--pesa' in sys.argv
    for nome in args or ([] if leva else list(FAZ)):
        t = time.time(); d = FAZ[nome](); pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb')); print('%s: %.0f s' % (nome, time.time() - t), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True); ver(d['mapa'], os.path.join(DIR, nome + '.png'))
    if leva: P = Pacote('nordico'); monta(P); P.grava(sufixo='-3', pasta=None if '--grava' in sys.argv else DIR)
