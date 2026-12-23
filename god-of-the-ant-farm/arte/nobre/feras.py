# feras: the drawn half of the great beasts, as gente.py is of the people — the lion's head and mane, the griffin's head, crest,
# breast of feathers and wing, the hound's head — as layers of line and shape in metres, to be painted (Quadro.desenha) over the
# clay of figura.py, whose body, legs and paws keep their muscles. All look to the right; gente.poe_camadas turns and sizes them.
#   q = feras.cabeca_leao(boca=1.);  Q.desenha(gente.poe_camadas(q, x, y, g, k, vira), CORES)
import numpy as np
from math import pi, sin, cos, atan2
import motivos as mo

V = lambda *a: np.array(a, np.float64)
cur = lambda p, m=6, f=False: mo.curva(np.asarray(p, float), m, f)


def chama(o, a, L, w, s=1, onda=.5):
    """One lock, a flame: from o along a, L long, w wide, its tip curling to one side. → outline, and its ridge."""
    t = np.linspace(0, 1, 16); b = a + s * (onda * np.sin(t * 4.4) * .9 - .25 * t + 1.1 * np.maximum(t - .62, 0) * 2.0); P = np.vstack([[o], o + np.cumsum(np.stack([np.cos(b), np.sin(b)], 1) * L / 16, 0)]); T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); W = np.interp(np.linspace(0, 1, 17), [0, .25, .55, .85, 1], [.62, 1, .86, .42, .0]) * w / 2; return np.vstack([P + N * W[:, None], (P - N * W[:, None])[::-1]]), P


# ------------------------------ the lion ------------------------------
def cabeca_leao(boca=1., seed=1, peito=1., costas=1.):
    """The head in profile, its mouth open by `boca`; the mane in rings of flames about it, falling to the breast (peito) and the withers (costas)."""
    r = np.random.default_rng(seed); q = []; j = -.34 * boca
    # the mane, from the farthest ring to the nearest, each lying over the roots of the one behind: a lock leaves the face, bends to the neck and hangs
    G = [(.30, .235, 15, .098, 1.72, 4.92), (.235, .225, 16, .090, 1.52, 5.06), (.175, .200, 16, .080, 1.34, 5.16), (.118, .165, 15, .066, 1.08, 5.08)]; fu = lambda a: 1 + .30 * peito * np.exp(-((a - 4.35) / .55) ** 2) + .16 * costas * np.exp(-((a - 3.1) / .55) ** 2); a = np.linspace(1.5, 5.1, 40); q.append(('jubaf', np.stack([-.045 + np.cos(a) * .36 * fu(a), -.005 + np.sin(a) * .34 * fu(a)], 1), None))
    for fila, (R0, L, n, w, a0, a1) in enumerate(G):
        for i in range(n):
            f = (i + .5 * (fila % 2) + .25) / n; a = a0 + (a1 - a0) * f + r.uniform(-.03, .03); k = fu(a) if fila < 2 else 1 + (fu(a) - 1) * .5; o = V(-.045 + cos(a) * R0 * 1.02 * k, -.005 + sin(a) * R0 * .97 * k); d = a + .45 * np.exp(-((a - 2.2) / .6) ** 2) - .10 * np.exp(-((a - 4.9) / .4) ** 2); P, C = chama(o, d, L * r.uniform(.92, 1.10), w * r.uniform(.94, 1.10), 1 if a > 3.3 else -1, .62); q.append(('juba%d' % ((i * 2 + fila) % 3), P, None)); q.append(('jubal', C[1:-3], [.0040, .0085, .0060, .0020])); q.append(('jubas', C[2:-4] + V(-sin(d), cos(d)) * w * .24, [.0030, .0060, .0020]))
    q.append(('juba1', cur([(-.10, .13), (-.02, .165), (.045, .14), (.03, .02), (.0, -.10), (-.06, -.13), (-.15, -.08), (-.17, .04)], 6, True), None))
    # the ear, the skull, the muzzle; the jaw hung from its corner
    q.append(('orelha', cur([(-.030, .100), (-.068, .140), (-.070, .190), (-.030, .205), (.012, .178), (.022, .130)], 6, True), None)); q.append(('orelhad', cur([(-.030, .120), (-.050, .150), (-.046, .182), (-.022, .186), (.002, .164), (.004, .134)], 6, True), None))
    J = lambda p: mo.poe(np.asarray(p, float) - [.045, -.055], .045, -.055, j)
    q.append(('boca', np.vstack([[(.050, -.050)], [(.225, -.022)], J([(.190, -.060)]), J([(.09, -.085)])]), None)); q.append(('lingua', J(cur([(.070, -.062), (.120, -.048), (.165, -.050), (.182, -.062), (.160, -.074), (.100, -.078)], 6, True)), None))
    q.append(('caraq', J(np.vstack([cur([(.052, -.060), (.090, -.076), (.140, -.080), (.178, -.074), (.202, -.080), (.206, -.104), (.184, -.128), (.130, -.132), (.060, -.128), (-.020, -.120)], 6), [(-.060, -.06), (.02, -.03)]])), None)); q.append(('dente', J([(.172, -.078), (.182, -.026), (.192, -.078)]), None)); [q.append(('dente', J([(x, -.078), (x + .005, -.062), (x + .011, -.079)]), None)) for x in (.110, .124, .138, .152)]
    F = np.vstack([cur([(-.062, .105), (-.020, .140), (.030, .138), (.066, .122), (.092, .102), (.120, .088), (.176, .082), (.224, .078), (.246, .062), (.252, .038), (.246, .010), (.236, -.020), (.214, -.040), (.190, -.036), (.160, -.026), (.118, -.028), (.080, -.042), (.052, -.056), (.030, -.074), (-.010, -.092), (-.060, -.080), (-.088, -.020), (-.086, .050), (-.062, .105)], 5)]); q.append(('cara', F, None))
    q.append(('dente', [(.206, -.030), (.200, -.092), (.226, -.028)], None)); [q.append(('dente', [(x, -.034), (x + .006, -.050), (x + .012, -.034)], None)) for x in (.120, .136, .152)]
    q.append(('caram', np.vstack([cur([(.052, -.054), (.080, -.041), (.118, -.027), (.160, -.025), (.190, -.035), (.214, -.040), (.232, -.026), (.212, -.012), (.176, .000), (.140, .002), (.100, -.008), (.060, -.026)], 5)]), None)); q.append(('caram', cur([(.128, .078), (.170, .072), (.216, .068), (.200, .050), (.160, .046), (.124, .052)], 6, True), None)); q.append(('carae', cur([(-.080, .020), (-.050, -.012), (-.006, -.034), (.030, -.066), (-.010, -.090), (-.060, -.078), (-.086, -.030)], 6, True), None)); q.append(('carac', cur([(-.010, .118), (.034, .122), (.062, .108), (.050, .092), (.010, .092)], 6, True), None)); q.append(('carac', cur([(.010, .010), (.050, .018), (.078, -.002), (.050, -.022), (.014, -.014)], 6, True), None))
    q.append(('nariz', cur([(.212, .079), (.236, .074), (.252, .052), (.250, .030), (.238, .022), (.226, .040), (.214, .058)], 5, True), None)); q.append(('linha', cur([(.238, .022), (.222, .004), (.204, -.010), (.180, -.014)]), .0055)); [q.append(('linha', cur([(.118 + i * .024, .066 + .002 * i), (.128 + i * .024, .046 + .002 * i), (.122 + i * .022, .026 + .002 * i)]), .0042)) for i in range(3)]; [q.append(('ponto', (.162 + .016 * i, -.002 - .011 * k_ + .002 * i, .0030), None)) for i in range(3) for k_ in range(2)]
    # the eye under its heavy brow
    q.append(('olho', np.vstack([cur([(.050, .064), (.068, .078), (.090, .078), (.112, .058)], 6), cur([(.110, .054), (.086, .048), (.062, .052)], 5)]), None)); q.append(('iris', (.086, .0640, .0105), None)); q.append(('linha', cur([(.036, .056), (.052, .068), (.070, .081), (.092, .080), (.120, .054)]), .0095)); q.append(('linha', cur([(.056, .054), (.084, .046), (.114, .052), (.128, .040)]), .0055)); q.append(('linha', cur([(.034, .094), (.060, .108), (.092, .100), (.114, .084)]), .0075)); q.append(('linha', cur([(.052, -.056), (.036, -.040), (.034, -.018)]), .0055)); return q


# ------------------------------ the griffin ------------------------------
def penas(contorno, ang, r=.040, nomes=('pena', 'penac'), seed=1):
    """Feathers like scales over a region (a closed line), pointing along `ang` (a number, or f(x, y)): the lower laid first, each with its light and its quill."""
    from skimage.measure import points_in_poly
    C = np.asarray(contorno, float); f = ang if callable(ang) else (lambda x, y: ang); m = C.mean(0); a = f(*m); d, w = V(cos(a), sin(a)), V(-sin(a), cos(a)); P = C - m; u0, u1, v0, v1 = (P @ d).min(), (P @ d).max(), (P @ w).min(), (P @ w).max(); q = []; ny = int((u1 - u0) / (r * .92)) + 2; g = np.random.default_rng(seed)
    for i in range(ny, -2, -1):
        for j in range(int((v1 - v0) / (r * 1.06)) + 3):
            c = m + d * (u0 + i * r * .92) + w * (v0 + (j + .5 * (i % 2) - .5) * r * 1.06)
            if not points_in_poly([c], C)[0]: continue
            b = f(*c) + g.normal(0, .05); e = V(cos(b), sin(b)); L = r * g.uniform(1.45, 1.62); O = c - e * r * .55; T = np.linspace(0, 1, 12); W = np.interp(T, [0, .35, .7, .9, 1], [.75, 1.06, 1.02, .66, .10]) * r / 2; X = np.stack([T * L, W], 1); poly = mo.poe(np.vstack([X, X[::-1] * [1, -1]]), O[0], O[1], b); q.append((nomes[0], poly, None)); q.append((nomes[1], mo.poe(np.vstack([X[2:9] * [1, .5], (X[2:9] * [1, -.5])[::-1]]), O[0], O[1], b), None)); q.append(('fina', mo.poe([(L * .30, 0), (L * .86, 0)], O[0], O[1], b), r * .07))
    return q


def cabeca_grifo(boca=.5, pescoco=((-.02, -.02), (-.075, -.20), (-.10, -.42), (-.04, -.62)), largo=(.105, .118, .160, .235), seed=1, crista=13):
    """The eagle's head with its horse's ears, a knot of hair on the brow, the comb of flames down the nape, the neck and the breast in feathers.
    pescoco: the neck's middle line from the skull down; largo: half its width along it."""
    q = []; N = cur(pescoco, 10); T = np.gradient(N, axis=0); T /= np.hypot(*T.T)[:, None]; n = np.stack([-T[:, 1], T[:, 0]], 1); W = np.interp(np.linspace(0, 1, len(N)), np.linspace(0, 1, len(largo)), largo)[:, None]; fr, tr = N + n * W, N - n * W; fr, tr = (fr, tr) if fr[:, 0].mean() > tr[:, 0].mean() else (tr, fr)
    for i in range(crista): f = (i + .5) / crista; j = int((1 - f) * (len(tr) - 1) * .92); o = tr[j] + V(.012, 0); a = atan2(*(tr[max(j - 2, 0)] - tr[min(j + 2, len(tr) - 1)])[::-1]) + 1.02; P, C = chama(o, a, .105 - .030 * abs(f - .5), .050, 1, .25); q.append(('crista', P, None)); q.append(('cristal', C[1:-4], .0050))
    q.append(('orelha', cur([(-.066, .070), (-.110, .150), (-.112, .235), (-.070, .190), (-.030, .110), (-.030, .070)], 6, True), None))
    q.append(('pescoco', np.vstack([fr, tr[::-1]]), None)); corpo_ = np.vstack([fr[3:], tr[3:][::-1]]); c0 = np.interp
    q += penas(corpo_, lambda x, y: atan2(*T[np.argmin(np.hypot(N[:, 0] - x, N[:, 1] - y))][::-1]) , .044, seed=seed)
    q.append(('cabecag', np.vstack([cur([(-.105, -.075), (-.112, -.010), (-.090, .060), (-.040, .100), (.020, .102), (.066, .084), (.094, .066)], 6), cur([(.094, .066), (.086, .020), (.070, -.030)], 4), cur([(.050, -.062), (.010, -.092), (-.050, -.100), (-.105, -.075)], 5)]), None)); q += penas(cur([(-.100, -.080), (-.106, -.010), (-.070, .030), (-.030, .0), (-.020, -.060), (.020, -.090), (-.050, -.100)], 5, True), lambda x, y: -2.0 - .3 * x / .1, .026, seed=seed + 1)
    q.append(('orelha', cur([(-.040, .080), (-.066, .165), (-.054, .252), (-.012, .200), (.016, .130), (.016, .086)], 6, True), None)); q.append(('orelhad', cur([(-.022, .096), (-.044, .165), (-.040, .222), (-.012, .180), (.002, .128)], 6, True), None))
    q.append(('crista', cur([(.030, .096), (.036, .130), (.064, .148), (.090, .132), (.086, .108), (.066, .108), (.068, .120), (.060, .124), (.052, .110), (.060, .088)], 5, True), None))
    # the beak: its hook, its corner, the tongue
    b = .030 * boca; q.append(('boca', np.vstack([[(.040, -.030)], cur([(.10, -.012), (.17, -.010), (.215, -.030)], 4), [(.180, -.056 - b), (.10, -.052 - b)]]), None)); q.append(('lingua', cur([(.080, -.034 - b * .5), (.130, -.026 - b * .4), (.168, -.034 - b * .5), (.130, -.044 - b * .8)], 5, True), None))
    q.append(('bico', np.vstack([cur([(.036, -.038), (.080, -.044 - b * .6), (.130, -.046 - b), (.184, -.050 - b * 1.2), (.176, -.070 - b * 1.2), (.140, -.082 - b), (.090, -.082 - b * .6), (.046, -.070)], 6)]), None))
    q.append(('bico', np.vstack([cur([(.092, .068), (.130, .072), (.176, .060), (.214, .028), (.232, -.018), (.228, -.074)], 7), cur([(.228, -.074), (.208, -.034), (.180, -.016), (.130, -.018), (.080, -.028), (.034, -.040), (.056, -.010), (.078, .030), (.092, .068)], 6)]), None)); q.append(('bicoc', np.vstack([cur([(.104, .058), (.140, .058), (.180, .044), (.208, .016), (.222, -.020)], 6), cur([(.196, .004), (.160, .026), (.116, .034), (.104, .058)], 5)]), None)); q.append(('linha', cur([(.034, -.040), (.080, -.028), (.130, -.018), (.180, -.016), (.208, -.034)]), .0060)); q.append(('linha', cur([(.126, .036), (.138, .042), (.150, .036)]), .0070)); q.append(('linha', cur([(.092, .068), (.078, .030), (.056, -.010), (.034, -.040)]), .0048))
    # the eye: long, under a brow like a ledge
    q.append(('olho', np.vstack([cur([(-.008, .026), (.014, .044), (.040, .046), (.068, .028)], 6), cur([(.064, .022), (.038, .012), (.010, .016)], 5)]), None)); q.append(('iris', (.038, .0300, .0125), None)); q.append(('brilho', (.042, .0345, .0036), None)); q.append(('linha', cur([(-.022, .016), (-.006, .030), (.014, .047), (.042, .049), (.076, .026)]), .0088)); q.append(('linha', cur([(.004, .016), (.038, .009), (.068, .018), (.082, .006)]), .0052)); q.append(('linha', cur([(-.040, .050), (-.006, .070), (.038, .070), (.084, .046)]), .0095)); return q


def asa(alta=1.18, seed=1, n=11, tres=('q0', 'q1', 'q2'), abre=1.):
    """A wing raised, its long quills sweeping up and back and curling over at their tips, each with its shaft; a row of coverts, a row of
    small ones, the arm in scales: from the shoulder (0, 0), the wing going up and back (−x); abre: how wide the fan."""
    q = []; r = np.random.default_rng(seed)
    def pena(o, a, L, w, enrola, nome, m=26):
        t = np.linspace(0, 1, m); b = a + .42 * t - enrola * np.maximum(t - .46, 0) ** 1.5 * 3.4; P = np.vstack([[o], o + np.cumsum(np.stack([np.cos(b), np.sin(b)], 1) * L / m, 0)]); Tg = np.gradient(P, axis=0); Tg /= np.hypot(*Tg.T)[:, None]; N = np.stack([-Tg[:, 1], Tg[:, 0]], 1); W = np.interp(np.linspace(0, 1, m + 1), [0, .2, .55, .82, .95, 1], [.55, .8, 1, .92, .55, .05])[:, None] * w / 2; q.append((nome, np.vstack([P + N * W, (P - N * W)[::-1]]), None)); q.append((nome + 'c', np.vstack([P[2:-2] + N[2:-2] * W[2:-2] * .80, (P[2:-2] + N[2:-2] * W[2:-2] * .14)[::-1]]), None)); q.append(('haste', P[:-2], [.0085, .0070, .0040]))
        for k in range(6, m - 3, 3): q.append(('fina', [tuple(P[k]), tuple(P[k] + Tg[k] * w * .34 - N[k] * W[k] * .92)], .0030))
    for i in range(n):   # (from the last, low over the back, to the foremost and longest: each laid over the one behind it)
        f = 1 - i / (n - 1); a = 1.80 + f * 1.04 * abre; o = V(-.075 - .165 * f, .175 - .085 * f); pena(o, a, alta * (1 - .52 * f ** 1.15), .098 - .018 * f, .95 - .25 * f, tres[(i + 1) % 3])
    for i in range(9): f = 1 - i / 8; a = 1.86 + f * 1.08 * abre; o = V(-.035 - .135 * f, .125 - .095 * f); pena(o, a, .50 * (1 - .34 * f), .084, .30, 'cob', 14)
    for i in range(8): f = 1 - i / 7; a = 1.92 + f * 1.10 * abre; o = V(-.005 - .110 * f, .080 - .085 * f); pena(o, a, .30 * (1 - .22 * f), .078, .0, 'cob2', 12)
    B = cur([(.075, -.075), (.088, .010), (.052, .115), (-.030, .205), (-.105, .175), (-.150, .080), (-.150, -.030), (-.085, -.115), (.010, -.125)], 6, True); q.append(('braco', B, None)); q += penas(cur([(.050, -.055), (.062, .010), (.034, .096), (-.032, .170), (-.090, .145), (-.126, .070), (-.124, -.022), (-.074, -.090), (.004, -.098)], 6, True), 2.45, .036, ('braco', 'bracoc'), seed); return q


# ------------------------------ the hound ------------------------------
def cabeca_cao(boca=.5):
    """A lean hound's head, its ear thrown back, a collar."""
    q = [('cara', np.vstack([cur([(-.050, .046), (-.016, .060), (.020, .050), (.044, .032), (.100, .020), (.140, .012), (.150, -.004), (.138, -.018), (.090, -.020), (.050, -.026), (.028, -.034)], 5), mo.poe(cur([(0, 0), (.040, -.004), (.090, -.002), (.098, -.012), (.060, -.022), (.010, -.026)], 5), .028, -.030, -.34 * boca), [(-.02, -.066), (-.075, -.040), (-.075, .015)]]), None)]
    q.append(('nariz', (.146, .002, .0095), None)); q.append(('orelha', cur([(-.030, .056), (-.060, .078), (-.112, .072), (-.128, .040), (-.092, .036), (-.040, .024)], 6, True), None)); q.append(('olho', cur([(.012, .026), (.026, .034), (.040, .024), (.026, .018)], 5, True), None)); q.append(('iris', (.028, .0260, .0062), None)); q.append(('linha', cur([(.004, .026), (.024, .038), (.046, .024)]), .0050)); return q
