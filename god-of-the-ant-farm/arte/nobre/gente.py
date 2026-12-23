# gente: drawn people for the flat arts — a head in profile as a draughtsman gives it (the straight brow and nose, the lids, the
# lips, the ear, hair in locks), a hand closed on a shaft, and cloth cut and hung as cloth is: a tunic pinned and girt, a long
# gown with its overfold, a mantle over a shoulder, a cape in the wind. The body under it all, its stance and its proportions are
# the game's own (relevo.figuras): the clay's head is taken off and the drawn one set on the same neck.
#   V, J = gente.vulto(fig, px, veste=[('tunica', {}), ('manto', {})], vista='tres')      → a figura.Peca and its joints
#   for q in gente.cabeca(cabelo='curto', barba=True): …   # what to paint or to carve: Quadro.cabeca (afresco), Cena.cabeca (figura)
# Metres of the model; the figure looks to the right (vira: to the left); y up, z to the eye.
import numpy as np
from math import pi, sin, cos, atan2
import motivos as mo

V = lambda *a: np.array(a, np.float64)


# ------------------------------ the head, in profile ------------------------------
# (x forward and y up from the middle of the skull, where the eyes are 0; one head is .25 from chin to crown)
def cabeca(cabelo='curto', barba=False, fita=None, veu=False, chapeu=False, elmo=False, nariz=0., queixo=0., testa=0., olha=0., boca=0., crianca=False, seed=1):
    """The layers of a head, the farthest first: [(what, points | (x, y, r), width or None)]. what: pele sombra corado cabelo mecha claro
    barba olho iris linha labio orelha fita veu chapeu aba elmo penacho. cabelo: curto crespo longo coque trancas preso calvo."""
    r = np.random.default_rng(seed); q = []; n, k, t = nariz * .010, queixo * .008, testa * .006; b = boca * .010
    if crianca: n, k, t = n - .010, k - .006, t + .008
    cur = lambda p, m=6, f=True: mo.curva(np.asarray(p, float), m, f)
    # the face: brow and nose in one line, the lips, the chin; the neck's root under it
    frente = [(.076 + t, .094), (.094 + t, .060), (.1005 + t * .5, .030), (.103, .012)]; nz = [(.1165 + n * .6, -.018), (.1290 + n, -.0385), (.1255 + n, -.0465), (.1090, -.0500)]
    labio = [(.1105, -.0565), (.1150, -.0635), (.1075, -.0695), (.1055, -.0705 - b * .5), (.1120 - b * .2, -.0775 - b), (.1070, -.0860 - b)]; qx = [(.1020 + k * .5, -.0920 - b), (.1060 + k, -.1040 - b), (.0990 + k, -.1190 - b), (.0820, -.1270 - b)]
    P = np.vstack([mo.curva(frente, 6), mo.curva(nz, 5), mo.curva(labio, 5), mo.curva(qx, 6), mo.curva([(.0820, -.1270 - b), (.056, -.121), (.036, -.128), (.026, -.150), (.028, -.188)], 6), [(-.064, -.188)], mo.curva([(-.064, -.150), (-.070, -.070), (-.097, -.010), (-.100, .050), (-.072, .100), (-.015, .127), (.040, .120), (.076 + t, .094)], 6)]); q.append(('pele', P, None))
    q.append(('base', [(-.070, -.182), (.036, -.182)], None))        # (where the neck melts into the body)
    q.append(('sombra', np.vstack([mo.curva([(.088, -.1255 - b), (.056, -.119), (.018, -.098), (-.004, -.066), (-.012, -.050)], 6), mo.curva([(-.040, -.055), (-.050, -.120), (-.046, -.188)], 4), [(-.010, -.188)], mo.curva([(-.004, -.165), (.016, -.138), (.046, -.134), (.088, -.1255 - b)], 5)]), None))      # (under the jaw)
    q.append(('corado', np.vstack([mo.curva([(.004, -.044), (.030, -.040), (.056, -.054), (.074, -.082), (.090, -.106)], 6), mo.curva([(.086, -.122), (.058, -.114), (.028, -.096), (.006, -.070)], 6)]), None))               # (the cheek turning under, to the jaw)
    q.append(('corado', cur([(.098, .026), (.086, .030), (.078, .012), (.090, -.012), (.104, -.036), (.108, -.044), (.098, -.030), (.0965, -.004)], 4), None))     # (the side of the nose, under the brow)
    if barba:
        a = 1 + .5 * (barba if barba is not True else .6); B = np.vstack([mo.curva([(.014, -.010), (.026, -.050), (.050, -.060), (.074, -.056), (.092, -.050), (.112, -.054), (.108, -.0635), (.099, -.0675), (.107, -.082 - b)], 5), mo.curva([(.112, -.094 - b), (.121, -.118), (.112, -.150 * a), (.086, -.185 * a), (.062, -.170 * a), (.030, -.140), (.002, -.100), (-.012, -.040), (-.004, -.008)], 6)]); q.append(('barba', B, None))
        for i in range(9): f = i / 8; o = V(.012 + .092 * f, -.052 - .030 * sin(pi * f) - .02 * f); c = V(.030 + .070 * f, -.100 - .075 * a * (sin(pi * (.22 + .60 * f)))); d = c - o; w = V(-d[1], d[0]) * .16 * (1 if i % 2 else -1); q.append(('mecha', mo.bez(o, o + d * .33 + w, o + d * .66 - w, c, 12), .0042))
    # the ear
    q.append(('orelha', cur([(-.004, .016), (-.020, .018), (-.027, .004), (-.020, -.018), (-.008, -.034), (-.001, -.026), (.001, -.006)]), None)); q.append(('linha', mo.curva([(-.006, .008), (-.017, .009), (-.018, -.004), (-.011, -.016)], 5), .0032))
    # the hair
    cab = 'mecha'
    if cabelo != 'calvo':
        linha_ = [(.084 + t, .078), (.066, .070), (.046, .052), (.030, .028), (.018, .008), (.004, .020), (-.020, .026), (-.034, .008), (-.032, -.022), (-.042, -.052)]
        if cabelo in ('longo', 'trancas'): H = np.vstack([mo.curva(linha_[:9], 5), mo.curva([(-.030, -.070), (-.030, -.130), (-.036, -.200), (-.050, -.262), (-.086, -.270), (-.112, -.240), (-.118, -.150), (-.118, -.050), (-.120, .030), (-.100, .100), (-.052, .138), (.006, .147), (.052, .133), (.078 + t, .110), (.086 + t, .086)], 6)])
        else: H = np.vstack([mo.curva(linha_, 5), mo.curva([(-.066, -.074), (-.092, -.052), (-.112, -.008), (-.116, .048), (-.094, .104), (-.050, .138), (.004, .147), (.050, .134), (.078 + t, .110), (.086 + t, .086)], 6)])
        q.append(('cabelo', H, None)); C0 = V(-.030, .070)  # (the crown from which it falls)
        if cabelo in ('curto', 'crespo'):  # (locks that wave out from the crown and end in curls: the outline is theirs, never a cap's)
            borda_ = mo.curva(np.vstack([mo.curva([(-.066, -.074), (-.092, -.052), (-.112, -.008), (-.116, .048), (-.094, .104), (-.050, .137), (.004, .145), (.054, .130), (.088 + t, .098)], 4), [(.070, .070), (.048, .050), (.030, .030), (-.038, -.026), (-.048, -.058)]]), 3); borda_ = borda_[np.hypot(borda_[:, 0] + .008, borda_[:, 1] + .002) > .036]; m = 17 if cabelo == 'curto' else 23; R_ = .0135 if cabelo == 'curto' else .0115
            for i in range(m):
                p = borda_[int((i + .5) / m * (len(borda_) - 1))]; d = p - C0; L = np.hypot(*d); d = d / L; w = V(-d[1], d[0]); s = 1 if i % 2 else -1; q.append(('cacho', (p[0], p[1], R_ * r.uniform(.9, 1.15)), None)); u = np.linspace(.16 + .22 * (i % 2), .96, 14)
                if cabelo == 'curto': o = np.sin(u * 7 + i * 1.3) * .0075; P_ = C0 + d * (u * L)[:, None] + w * o[:, None]; q.append(('mecha', P_, .0044)); q.append(('claro', P_[2:-2] + w * .0062, .0036))
                q.append(('mecha', mo.espiral(p[0], p[1], R_ * .95, .0030, i * 1.7, 1.1 * s, 16), .0032)); q.append(('claro', mo.espiral(p[0] + .001, p[1] + .002, R_ * .55, .0025, i * 1.7 + 2.4, .6 * s, 10), .0030))
            if cabelo == 'crespo':
                for fila, (R0, m) in enumerate(((.0, 1), (.030, 6), (.060, 11), (.088, 15))):
                    for i in range(m): a = 2 * pi * (i + .5 * (fila % 2)) / m; p = C0 + V(cos(a) * R0 * 1.05, sin(a) * R0 * .92); s = 1 if (i + fila) % 2 else -1; q.append(('mecha', mo.espiral(p[0], p[1], .0125, .0030, a * 3, 1.15 * s, 18), .0036)); q.append(('claro', mo.espiral(p[0] + .001, p[1] + .002, .0070, .003, a * 3 + 2.4, .6 * s, 10), .0030))
        else:
            fim = {'longo': None, 'trancas': None}.get(cabelo, V(-.108, .016))
            for i in range(11):
                f = i / 10; o = V(np.interp(f, [0, .4, .7, 1], [.086 + t, .034, -.032, -.110]), np.interp(f, [0, .4, .7, 1], [.088, .034, .012, .080 if fim is not None else .06])); alto = V(np.interp(f, [0, 1], [.050, -.060]), .128 - .070 * abs(f - .5)); e = fim if fim is not None else V(-.036 - .076 * f, -.245 + .012 * (i % 3)); q.append(('mecha', mo.bez(o, o * .55 + alto * .45, e * .6 + alto * .4 + V(0, .012 * (1 - 2 * f)), e, 22) if fim is not None else mo.curva([o, o * .6 + V(-.060, .040) * .4, V(-.044 - .058 * f, -.035), V(-.034 - .070 * f, -.110), V(-.044 - .066 * f, -.175), e], 6), .0042))
                if i % 2: q.append(('claro', (mo.bez(o, o * .55 + alto * .45, e * .6 + alto * .4 + V(0, .012 * (1 - 2 * f)), e, 22) if fim is not None else mo.curva([o, o * .6 + V(-.060, .040) * .4, V(-.044 - .058 * f, -.035), V(-.034 - .070 * f, -.110), V(-.044 - .066 * f, -.175), e], 6)) + [.005, .003], .0032))
            for i in range(6): f = i / 5; q.append(('mecha', mo.bez((.080 + t - .012 * f, .096 + .006 * f), (.050 - .03 * f, .122 + .014 * f), (-.030 - .02 * f, .130 - .010 * f), (-.112 + .010 * f, .050 + .022 * f), 18), .0036)); i % 2 and q.append(('claro', mo.bez((.078 + t - .012 * f, .101 + .006 * f), (.050 - .03 * f, .127 + .014 * f), (-.030 - .02 * f, .134 - .010 * f), (-.110 + .010 * f, .056 + .022 * f), 18), .0028))
            if cabelo == 'coque': q.append(('cabelo', cur([(-.108, .046), (-.142, .052), (-.166, .026), (-.158, -.010), (-.126, -.020), (-.104, .000)]), None)); [q.append(('mecha', mo.espiral(-.136, .017, R_, .004, 1.0, 1.4, 26), .0040)) for R_ in (.026,)]; q.append(('fita', mo.curva([(-.104, .050), (-.112, .022), (-.103, -.004)], 5), .0110))
            if cabelo == 'preso':  # (gathered in a cloth)
                q.append(('fita', np.vstack([mo.curva([(-.040, .128), (-.096, .110), (-.140, .062), (-.146, .008), (-.112, -.034), (-.072, -.034)], 6), mo.curva([(-.066, .020), (-.050, .070), (-.040, .128)], 5)]), None)); [q.append(('linha', mo.bez((-.046 - .02 * i, .118 - .012 * i), (-.090 - .01 * i, .080 - .02 * i), (-.110, .03 - .012 * i), (-.082, -.026 + .006 * i), 14), .0032)) for i in range(4)]
            if cabelo == 'trancas': [q.append(('mecha', mo.bez((-.036 - .012 * (j % 2), -.04 - j * .026), (-.070, -.052 - j * .026), (-.090, -.052 - j * .026), (-.112, -.036 - j * .026), 8), .0036)) for j in range(8)]
    # the eye in its socket, long and open; the lids, the brow, the nostril, the mouth
    ox, oy = olha * .002, 0; O = np.vstack([mo.curva([(.050, .0045), (.062, .0145), (.077, .0165), (.0905, .0090)], 6), mo.curva([(.0885, .0010), (.076, -.0060), (.060, -.0030)], 5)]); q.append(('olho', O, None)); q.append(('iris', (.0795 + ox, .0055, .0092), None)); q.append(('linha', mo.curva([(.043, .0010), (.050, .0060), (.062, .0160), (.077, .0180), (.0925, .0100)], 6), .0060)); q.append(('linha', mo.curva([(.056, -.0030), (.074, -.0072), (.089, .0000)], 6), .0032))
    q.append(('linha', mo.curva([(.036, .0290), (.056, .0400), (.078, .0405), (.0975, .0320)], 6), .0066)); q.append(('linha', mo.curva([(.101 + n * .5, -.034), (.104 + n * .5, -.0435), (.114 + n * .7, -.0445)], 5), .0036)); q.append(('labio', mo.curva([(.0800, -.0705), (.0940, -.0690), (.1080, -.0700)], 5), .0048)); q.append(('linha', mo.curva([(.0905, -.0900 - b), (.1000, -.0900 - b)], 4), .0030))
    # what is worn
    if fita: q.append(('fita', mo.curva([(.0905 + t, .0640), (.060, .0840), (.000, .0860), (-.060, .0660), (-.115, .0260)], 6), .0135 if fita != 'louro' else .0050))
    if fita == 'louro':
        L = mo.curva([(.094 + t, .066), (.060, .088), (.000, .092), (-.060, .070), (-.112, .026)], 6)
        for i in range(8): j = int((i + .3) / 8 * (len(L) - 2)); d = L[j] - L[j + 1]; a = atan2(d[1], d[0]); [q.append(('fita', mo.poe(np.vstack([mo.bez((0, 0), (.010, .007), (.024, .008), (.036, .001), 8), mo.bez((.036, .001), (.026, -.004), (.012, -.004), (0, 0), 8)]), L[j][0], L[j][1], a + s * .55), None)) for s in (1, -1)]
    if veu:
        q.append(('veu', np.vstack([mo.curva([(.060, .126), (.052, .080), (.018, .050), (-.018, .010), (-.030, -.060), (-.010, -.130), (.014, -.235)], 6), [(-.150, -.235)], mo.curva([(-.152, -.140), (-.140, -.020), (-.136, .060), (-.104, .126), (-.046, .160), (.020, .160), (.060, .126)], 6)]), None)); [q.append(('linha', mo.bez((.040 - .036 * i, .130 - .004 * i * i), (-.02 - .03 * i, .080 - .02 * i), (-.050 - .024 * i, -.03), (-.030 - .034 * i, -.225), 16), .0040)) for i in range(4)]
    if elmo:  # (a helmet that leaves the face free: the bowl, a guard for the neck, a peak over the brow, the crest of horsehair)
        q.append(('penacho', np.vstack([mo.curva([(.070, .150), (.050, .205), (-.020, .228), (-.100, .196), (-.158, .120), (-.176, .020), (-.168, -.060), (-.150, -.105)], 6), mo.curva([(-.128, -.060), (-.132, .020), (-.112, .092), (-.060, .146), (.000, .162), (.070, .150)], 6)]), None)); [q.append(('linha', [(np.interp(f, [0, .5, 1], [.030, -.080, -.138]), np.interp(f, [0, .5, 1], [.160, .140, -.020])), (np.interp(f, [0, .5, 1], [.034, -.110, -.172]), np.interp(f, [0, .5, 1], [.212, .188, -.030]))], .0040)) for f in np.linspace(0, 1, 9)]
        q.append(('elmo', np.vstack([mo.curva([(.106 + t, .068), (.088, .112), (.040, .146), (-.030, .152), (-.092, .118), (-.124, .050), (-.122, -.020), (-.106, -.070), (-.122, -.098)], 6), mo.curva([(-.086, -.094), (-.052, -.074), (-.036, -.030), (-.030, .018), (.008, .044), (.058, .054), (.106 + t, .068)], 6)]), None)); q.append(('linha', mo.curva([(.098, .080), (.040, .072), (-.010, .056), (-.046, .020), (-.060, -.040), (-.086, -.080)], 6), .0050))
    if chapeu:  # (a traveller's hat: a low crown, a broad brim)
        q.append(('chapeu', cur([(.068, .092), (.050, .140), (-.004, .166), (-.062, .150), (-.094, .090), (-.02, .074)]), None)); q.append(('aba', cur([(.168, .070), (.110, .098), (.020, .106), (-.080, .092), (-.150, .054), (-.120, .052), (-.030, .070), (.070, .070)]), None)); q.append(('linha', mo.curva([(.076, .102), (-.004, .116), (-.094, .098)], 6), .0060))
    return q


def janela(F, q, margem=.03):
    """Only the piece of the sheet the layers fall on: → (a small Folha of it, the rows and columns it came from, the layers in its metres)."""
    from relevo import Folha
    P = np.vstack([np.array([[a[0] - a[2], a[1] - a[2]], [a[0] + a[2], a[1] + a[2]]]) if isinstance(a, tuple) and len(a) == 3 and np.isscalar(a[0]) else np.asarray(a, float) for _, a, _ in q]); (x0, y0), (x1, y1) = P.min(0) - margem, P.max(0) + margem
    i0, i1 = int(np.floor(x0 * F.px)), int(np.ceil(x1 * F.px)); j0, j1 = int(np.floor(y0 * F.py)), int(np.ceil(y1 * F.py)); i0, i1 = (i0, i1) if F.em_x else (max(0, i0), min(F.nx, i1)); j0, j1 = max(0, j0), min(F.ny, j1); W, H = max(1, i1 - i0), max(1, j1 - j0)
    G = Folha(W / F.px, H / F.py, F.px, 1, False, False, W=W, H=H); g = np.ix_(np.arange(F.ny - j1, F.ny - j0), np.arange(i0, i1) % F.nx); G.z, G.c, G.r, G.m = F.z[g].copy(), F.c[g].copy(), F.r[g].copy(), F.m[g].copy(); d = np.array([i0 / F.px, j0 / F.py])
    return G, g, [(n, (a[0] - d[0], a[1] - d[1], a[2]) if isinstance(a, tuple) and len(a) == 3 and np.isscalar(a[0]) else np.asarray(a, float) - d, w) for n, a, w in q]


def marca(G, P, w):
    """A layer as a mask."""
    if isinstance(P, tuple): return G.mascara(lambda c, p: mo.disco(c, p, *P))
    return G.mascara((lambda c, p: c.drawPath(mo.via(P, True), p)) if w is None else (lambda c, p: c.drawPath(mo.fita(P, w), p)))


def funde(G, q, larg=.035):
    """0..1: how much of a head is there, from the neck's root up."""
    b = next((P for n, P, _ in q if n == 'base'), None)
    if b is None: return np.ones_like(G.z)
    d = np.asarray(b[1]) - np.asarray(b[0]); d = d / np.hypot(*d); up = np.array([-d[1], d[0]]); pele = next(P for n, P, _ in q if n == 'pele'); up = up if (np.mean(pele, 0) - b[0]) @ up > 0 else -up
    x = (np.arange(G.nx) + .5) / G.px; y = (G.ny - np.arange(G.ny) - .5) / G.py; X, Y = np.meshgrid(x, y); t = np.clip(((X - b[0][0]) * up[0] + (Y - b[0][1]) * up[1]) / larg, 0, 1); return t * t * (3 - 2 * t)


def dentro_do_cabelo(q):
    """The shapes that hold the locks: a lock is drawn only inside them."""
    return [(n, P) for n, P, w in q if n in ('cabelo', 'barba', 'cacho')]


def punho(ang_braco, ang_haste, perto=True, k=1.):
    """A hand closed on a shaft: from the wrist (0, 0), the arm coming from behind along ang_braco, the shaft at ang_haste (radians).
    → layers like the head's (pele, dedo, linha) and the middle of the fist, where the shaft passes."""
    d = V(cos(ang_braco), sin(ang_braco)); c = d * .052 * k; h = V(cos(ang_haste), sin(ang_haste)); w = V(-h[1], h[0]); w = w if w @ d > 0 else -w; q = [('pele', mo.poe(mo.curva([(-.034, -.026), (-.026, .024), (.014, .040), (.046, .034), (.056, .0), (.044, -.036), (.010, -.042)], 6, True), c[0], c[1], ang_braco, k), None)]
    if perto:  # (the fingers come over the shaft toward the eye)
        for i in range(4): p = c + h * (.0315 - .021 * i) * k; q.append(('dedo', [tuple(p - w * .016 * k), tuple(p + w * .010 * k), tuple(p + w * .024 * k)], .0205 * k))
        for i in range(3): p = c + h * (.021 - .021 * i) * k; q.append(('linha', [tuple(p - w * .024 * k), tuple(p + w * .030 * k)], .0036 * k))
        p = c + h * .040 * k; q.append(('dedo', [tuple(c + h * .020 * k - w * .030 * k), tuple(p - w * .012 * k), tuple(p + w * .010 * k)], .0185 * k))
    return q, c


def folha(pts, larg):
    """A ribbon as wide as told along a line, as an outline (a leaf, a petal, a twig)."""
    P = np.asarray(pts, float); T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); W = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(larg)), larg)[:, None] / 2; N = np.stack([-T[:, 1], T[:, 0]], 1); return np.vstack([P + N * W, (P - N * W)[::-1]])


def poe_camadas(q, x, y, g=0., k=1., vira=False):
    """The layers set at a place: turned by g, sized by k, looking left if vira."""
    out = []
    for nome, P, w in q:
        if isinstance(P, tuple) and len(P) == 3 and np.isscalar(P[0]): c = mo.poe([(P[0], P[1])], 0, 0, g, k)[0]; out.append((nome, (x + (-c[0] if vira else c[0]), y + c[1], P[2] * k), None)); continue
        Q = mo.poe(P, 0, 0, g, k); Q[:, 0] *= -1 if vira else 1; out.append((nome, Q + [x, y], None if w is None else w * k if np.isscalar(w) else [v * k for v in w]))
    return out


# ------------------------------ cloth ------------------------------
def _dobra(x, afia=.62): return np.abs(np.sin(x * pi)) ** afia   # (round backs, sharp furrows)


def _solta(u, n, r, vario=.55):
    """0..1 → fold count, unevenly: some wide, some narrow, all the way monotone."""
    k = np.cumsum(np.concatenate([[0], np.exp(r.normal(0, vario, n))])); k *= n / k[-1]; return np.interp(u, np.linspace(0, 1, n + 1), k)


def _malha(P):
    n, k = P.shape[:2]; I = np.arange(n * k).reshape(n, k); a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); return P.reshape(-1, 3), np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])


def _seg(X, Y, a, b):
    """How near each point is to a bone, seen from the front, and the bone's own depth there."""
    ba = b[:2] - a[:2]; t = np.clip(((X - a[0]) * ba[0] + (Y - a[1]) * ba[1]) / (ba @ ba + 1e-9), 0, 1); return np.hypot(X - a[0] - t * ba[0], Y - a[1] - t * ba[1]), a[2] + (b[2] - a[2]) * t


def _osso(P, a, b): d = b - a; t = np.clip((P - a) @ d / (d @ d + 1e-9), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1)


def tubo(esq, dir, fundo, n=9, amp=.022, bainha=.016, seed=1, alto=.0, pernas=(), solta=0., ziguezague=0., nu=150, nv=90, junta=.35, cai=0., estica=.86):
    """Cloth all round something, hanging: esq and dir are its two outlines from the top down [(x, y) …]; fundo: how far it stands to the eye
    in its middle [from the top down]; n folds, their depth growing downward from `junta` of it; pernas: [(a, b, radius)] what pushes it out
    from within and stretches it smooth; ziguezague: the hem broken in points; cai: the folds' lean."""
    r = np.random.default_rng(seed); v = np.linspace(0, 1, nv); u = np.linspace(0, 1, nu); f = lambda C: np.stack([np.interp(v, np.linspace(0, 1, len(C)), np.asarray(C, float)[:, i]) for i in (0, 1)], 1)
    A, B = f(mo.curva(esq, 12)), f(mo.curva(dir, 12)); Z0 = np.interp(v, np.linspace(0, 1, len(np.atleast_1d(fundo))), np.atleast_1d(fundo)); F = _solta(u, n, r); fase = r.uniform(0, 1); U = np.broadcast_to(u, (nv, nu)); W = np.broadcast_to(v[:, None], (nv, nu)); FF = F[None] + fase + cai * W * n + .10 * np.sin(W * 4.2 + F[None] * 2.1)
    uu = .5 - .5 * np.cos(np.pi * U)      # (more of it seen near the sides)
    X = A[:, None, 0] + (B[:, None, 0] - A[:, None, 0]) * uu; Y = A[:, None, 1] + (B[:, None, 1] - A[:, None, 1]) * uu; d = _dobra(FF); k = amp * (junta + (1 - junta) * W ** .8) * (.75 + .5 * _dobra(FF * .37 + 2.1)); k = k * r.uniform(.22, 1.30, n + 6)[np.floor(FF).astype(int) % (n + 6)]; roda = np.sqrt(np.clip(1 - (2 * uu - 1) ** 2, 0, 1)); liso = np.ones_like(X); Z = alto + Z0[:, None] * roda
    for a, b, raio in pernas:   # (past the knee the cloth hangs on from it: the limb's end is drawn out downward, and its bulge dies away with no rim)
        e = (b - a)[:2] / max(np.linalg.norm((b - a)[:2]), 1e-6); fora = np.maximum((X - b[0]) * e[0] + (Y - b[1]) * e[1], 0); q, z = _seg(X - e[0] * fora * .72, Y - e[1] * fora * .72, a, b); t = np.exp(-(q / (raio * 1.05)) ** 2); liso = np.minimum(liso, 1 - estica * t); P_ = z + raio * (1.1 - 1.1 * np.minimum((q / (raio * 1.6)) ** 2, 9)); Z = .035 * np.logaddexp(Z / .035, P_ / .035)
    Z = Z + d * k * liso; X = X + .30 * k * np.sin(FF * 2 * pi) * roda * liso + solta * W ** 2 * .02 * np.sin(F[None] * 2 + W * 5); fim = W ** 6; tri = 2 * np.abs((FF * .5) % 1 - .5) if ziguezague else 0; Y = Y - fim * bainha * (1 - d) - (fim * ziguezague * tri if ziguezague else 0)
    return _malha(np.stack([X, Y, Z], -1))


def faixa(meio, larg, n=5, amp=.018, seed=1, ziguezague=0., nu=60, nv=140, curvo=.03, aperta=None):
    """A length of cloth along a line [(x, y, z) …], as wide as told along it, its folds running with it: a mantle's roll, an end that
    hangs, a cape in the wind. curvo: how much its middle stands out; ziguezague: its end broken in points."""
    r = np.random.default_rng(seed); C = np.asarray(meio, float); v = np.linspace(0, 1, nv); c2 = mo.curva(C[:, :2], 14); z = np.interp(np.linspace(0, 1, len(c2)), np.linspace(0, 1, len(C)), C[:, 2]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c2, axis=0).T))]); s /= s[-1]; M = np.stack([np.interp(v, s, c2[:, 0]), np.interp(v, s, c2[:, 1]), np.interp(v, s, z)], 1)
    T = np.gradient(M[:, :2], axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); L = np.interp(v, np.linspace(0, 1, len(np.atleast_1d(larg))), np.atleast_1d(larg)); u = np.linspace(-1, 1, nu); F = _solta((u + 1) / 2, n, r)[None] + r.uniform(0, 1) + .22 * np.sin(v[:, None] * 5 + r.uniform(0, 6)); d = _dobra(F); W = v[:, None]
    q = u[None] * L[:, None] / 2 + .012 * np.sin(F * 2 * pi); X = M[:, None, 0] + N[:, None, 0] * q; Y = M[:, None, 1] + N[:, None, 1] * q; fim = W ** 5; tri = 2 * np.abs((F * .5) % 1 - .5); e = fim * ziguezague * (tri - .3); X = X + T[:, None, 0] * e; Y = Y + T[:, None, 1] * e
    k = amp * (.55 + .45 * np.interp(v, np.linspace(0, 1, len(np.atleast_1d(larg))), np.atleast_1d(larg))[:, None] / max(np.max(larg), 1e-6)); k = k * r.uniform(.40, 1.25, n + 6)[np.floor(F).astype(int) % (n + 6)]; Z = M[:, None, 2] + d * k + curvo * np.sqrt(np.clip(1 - u[None] ** 2, 0, 1)); return _malha(np.stack([X, Y, Z], -1))


# (what is worn: each from the joints as they are seen, → [(name, points, triangles)])
def _tronco(J):
    """The outline of the chest from the shoulders' line to the girdle: back and front, and its depth."""
    a, b = J['ombroE'], J['ombroD']; pe, hp = J['pescoco'], J['quadril']; m = (a + b) / 2; x0, x1 = min(a[0], b[0], m[0] - .085), max(a[0], b[0], m[0] + .080); return a, b, pe, hp, m, x0, x1


def _cintura(J, sobe=.115): hp, pe = J['quadril'], J['pescoco']; d = pe - hp; return hp + d * (sobe / max(np.linalg.norm(d[:2]), .1))


def tunica(J, ate=.52, manga=.40, n=9, seed=1, largo=1., cinto=True, folga=1., nome='tunica', solta=.6):
    """A short tunic of one cloth pinned on the shoulders and girt: it blouses a little over the girdle, its skirt opens with the step.
    ate: down to which part of the way hip → ankle."""
    a, b, pe, hp, m, x0, x1 = _tronco(J); c = _cintura(J); h = .118 * largo; za = max(a[2], b[2]); r = np.random.default_rng(seed); out = []
    topo = max(a[1], b[1]) + .040; esq = [(x0 - .030, topo - .030), (x0 - .048, topo - .110), (min(x0 + .02, c[0] - h) - .030, (m[1] + c[1]) / 2), (c[0] - h - .014, c[1] - .012)]; dir = [(x1 + .026, topo - .030), (x1 + .046, topo - .110), (max(x1 - .02, c[0] + h) + .034, (m[1] + c[1]) / 2), (c[0] + h + .020, c[1] - .012)]
    out.append((nome, *tubo(esq, dir, [.150, .185, .175, .160], max(5, n - 2), .017, .010, seed + 5, 0, (), junta=.8, cai=r.uniform(-.05, .05))))
    q = [(pe[0] - .062, pe[1] + .012), (pe[0] + .050, pe[1] + .004)]; out.append((nome, *tubo([q[0], (x0 - .030, topo - .034)], [q[1], (x1 + .026, topo - .034)], [.075, .150], max(5, n - 2), .010, 0, seed + 5, 0, (), junta=.6, nv=24)))   # (up over the shoulders to the neck)
    if manga:
        for l in ('E', 'D'):
            o, k = J['ombro' + l], J['cot' + l]; d = k - o; L = np.linalg.norm(d); d = d / L; w = V(-d[1], d[0], 0); w = w / max(np.linalg.norm(w), 1e-6); f = o + d * L * manga; g = o - d * .030
            out.append((nome, *tubo([(g - d * .012 + w * .020)[:2], (g + w * .052)[:2], (o + w * .070)[:2], (f + w * .072)[:2]], [(g - d * .012 - w * .020)[:2], (g - w * .052)[:2], (o - w * .070)[:2], (f - w * .080)[:2]], [.080, .080], 4, .012, .010, seed + 9, 0, (), nv=30, nu=70, ziguezague=.010, junta=.2))); P = out[-1][1]; t = np.clip(((P[:, :2] - o[:2]) @ d[:2]) / max(L * (d[:2] @ d[:2]), 1e-3), -.2, 1.2); P[:, 2] += o[2] + (k[2] - o[2]) * t * .9
    out += saia(J, c, ate, n, seed, h, nome, solta); 
    if cinto: out.append(('cinto', *faixa([(c[0] - h - .022, c[1] + .004, .12), (c[0], c[1] - .010, .215), (c[0] + h + .024, c[1] + .002, .12)], [.034, .036, .034], 2, .006, seed, nv=50, nu=16, curvo=.012)))
    return out


def saia(J, c, ate=.52, n=9, seed=1, h=.118, nome='tunica', solta=.6, abre=1., amp=.034):
    """The skirt from the girdle: it lies on the thigh that goes forward, falls from the knee, and its hem swings back."""
    hE, kE, pE, hD, kD, pD = (J[q] for q in ('coxaE', 'joelhoE', 'peE', 'coxaD', 'joelhoD', 'peD')); at = lambda H, K, P, f: H + (K - H) * min(f / .5, 1) if f <= .5 else K + (P - K) * ((f - .5) / .5); hy = min(hE[1], hD[1]); esq, dir = [(c[0] - h - .012, c[1])], [(c[0] + h + .018, c[1])]
    y1 = np.mean([at(hE, kE, pE, ate)[1], at(hD, kD, pD, ate)[1]])
    for f in np.linspace(0, ate, 6):
        q = [at(hE, kE, pE, f), at(hD, kD, pD, f)]; g = f / max(ate, 1e-6); raio = np.interp(f, [0, .25, .5, .8, 1], [.125, .110, .078, .070, .065]) + (.018 + .040 * g) * abre; y = hy + (y1 - hy) * g; esq.append((min(p[0] for p in q) - raio * (1 + .10 * g) - .02 * solta * g, y)); dir.append((max(p[0] for p in q) + raio * .92, y + .015 * g))
    # (the outline never comes back in below the widest it was: cloth hangs)
    for i in range(2, len(esq)): esq[i] = (min(esq[i][0], esq[i - 1][0] + .012), esq[i][1]); dir[i] = (max(dir[i][0], dir[i - 1][0] - .012), dir[i][1])
    per = [];
    for H, K, P in ((hE, kE, pE), (hD, kD, pD)): per.append((H, K, .088)); (ate > .6) and per.append((K, P, .052))
    return [(nome, *tubo(esq, dir, [.165, .175, .165, .150, .140], n, amp, .020, seed + 1, 0, per, solta, ziguezague=.016))]


def peplo(J, n=10, seed=1, nome='tunica', manga=.30, dobrado=.34, largo=1.):
    """The long gown: to the feet, girt, and its upper edge folded down to the hips over the girdle, that hem broken in points."""
    out = tunica(J, .93, manga, n, seed, largo, False, nome=nome, solta=1.); a, b, pe, hp, m, x0, x1 = _tronco(J); c = _cintura(J); h = .130 * largo; yb = hp[1] - (dobrado - .30); topo = max(a[1], b[1]) + .010; hE, hD = J['coxaE'], J['coxaD']
    esq = [(x0 - .032, topo - .040), (x0 - .056, topo - .130), (c[0] - h - .030, c[1] + .03), (min(hE[0], hD[0], c[0]) - .172, yb)]; dir = [(x1 + .030, topo - .040), (x1 + .056, topo - .130), (c[0] + h + .036, c[1] + .03), (max(hE[0], hD[0], c[0]) + .166, yb + .012)]
    out.append(('dobrado', *tubo(esq, dir, [.165, .205, .205, .225], max(6, n - 2), .024, .012, seed + 21, 0.012, (), .4, ziguezague=.040, junta=.45))); return out


def manto(J, lado='E', seed=1, ate=.70, ponta=True, ombro=True, nome='manto'):
    """The mantle: from behind over one shoulder, across under the other arm, round the hips, an end thrown over the forearm."""
    a, b, pe, hp, m, x0, x1 = _tronco(J); o = J['ombro' + lado]; c = _cintura(J, .06); out = []; per = [(J['coxa' + l], J['joelho' + l], .088) for l in 'ED']; hE, hD, pE, pD = J['coxaE'], J['coxaD'], J['peE'], J['peD']; yh = min(hE[1], hD[1]); y1 = yh + (min(pE[1], pD[1]) - yh) * ate; ks = [J['joelhoE'][0], J['joelhoD'][0]]
    out.append((nome, *tubo([(c[0] - .150, c[1] + .02), (min(hE[0], hD[0]) - .168, yh - .04), (min(ks) - .110, (yh + y1) / 2), (min(ks + [hE[0], hD[0]]) - .130, y1 + .02)], [(c[0] + .150, c[1] - .02), (max(hE[0], hD[0]) + .160, yh - .05), (max(ks) + .100, (yh + y1) / 2 + .02), (max(ks) + .060, y1 + .11)], [.185, .200, .185, .170], 8, .036, .018, seed + 2, .014, per, .6, cai=-.34, junta=.7, estica=.55)))
    out.append((nome, *faixa([(c[0] - .165, c[1] - .030, .13), (c[0] - .05, c[1] - .050, .225), (c[0] + .08, c[1] - .015, .225), (c[0] + .170, c[1] + .050, .14)], [.085, .105, .100, .080], 4, .020, seed + 3, curvo=.030, nv=80)))            # (its rolled edge round the waist)
    if ombro: out.append((nome, *faixa([(o[0] - .05, o[1] + .055, o[2] - .02), (o[0] - .02, o[1] + .045, o[2] + .085), (o[0] - .005, o[1] - .12, max(o[2], 0) + .13), (c[0] - .06, (o[1] + c[1]) / 2 - .05, .205), (c[0] - .10, c[1] - .05, .20)], [.13, .15, .16, .14, .11], 5, .022, seed + 4, curvo=.028)))
    if ponta: k, w = J['cot' + lado], J['punho' + lado]; q = k * .45 + w * .55; out.append((nome, *faixa([(q[0] - .03, q[1] + .045, q[2] + .02), (q[0], q[1] + .030, q[2] + .055), (q[0] - .005, q[1] - .20, q[2] + .060), (q[0] - .02, q[1] - .48, q[2] + .050)], [.10, .13, .15, .17], 4, .022, seed + 6, ziguezague=.06, curvo=.018)))
    return out


def capa(J, vento=.6, comp=.75, seed=1, largo=.40, sobe=.0, nome='capa', onda=.05):
    """A cape pinned at the throat and blown back from the shoulders."""
    o = J['pescoco'] + V(-.045, -.045, 0); r = np.random.default_rng(seed); f = r.uniform(0, 6); u = np.linspace(0, 1, 7); X = o[0] - comp * u * (.55 + .45 * vento); Y = o[1] - comp * (1 - vento) * .75 * u ** 1.3 + comp * vento * .20 * np.sin(u * 2.6) + onda * np.sin(u * 5.5 + f) * u + sobe * u; Z = np.full(7, -.10); L = largo * np.interp(u, [0, .15, .4, .75, 1], [.35, .62, .95, 1.05, .95])
    return [(nome, *faixa(np.stack([X, Y, Z], 1), L, 6, .040, seed, ziguezague=.10, curvo=.02, nu=90))]


VESTES = dict(tunica=tunica, peplo=peplo, manto=manto, capa=capa)


def vulto(fig, px, veste=(('tunica', {}),), onde=(0, 0), gira=0., e=1., vista='tres', vira=False, sub=1, folga=.35, forma=1., cabeca_=True, calca=(), punhos=''):
    """A person of the game, dressed here: → Peca (what is where: 'corpo', and each cloth by its name) and the joints as they are
    seen, with J['cab'] = (x, y, turn, size): where to set a drawn head. calca: parts of the game's own wardrobe kept (a shoe…);
    punhos: which hands ('E', 'D') are left out, to be drawn closed on something (Pessoa.mao)."""
    from relevo import subdivide, raster, achata
    from figura import Peca
    olha = (lambda P: np.stack([P[:, 2], P[:, 1], -P[:, 0]], 1)) if vista == 'lado' else (lambda P: np.stack([P[:, 0], P[:, 1], P[:, 2]], 1)) if vista == 'frente' else (lambda P: np.stack([P[:, 2] * .82 + P[:, 0] * .57, P[:, 1], -P[:, 0] * .82 + P[:, 2] * .57], 1))
    M = np.array(fig.mats['head']).reshape(3, 4); Mi = np.linalg.inv(M[:, :3]); J = {k: olha(np.array([q]))[0] for k, q in fig.juntas.items()}; pecas = []
    for nome, P, F, Z in fig.tudo():
        if not nome.startswith('corpo') and nome not in calca: continue
        if nome.startswith('corpo'):
            nome = 'corpo'
            if cabeca_: R = (P - M[:, 3]) @ Mi.T; c = (np.abs(R[:, 0]) < .13) & (R[:, 1] > 1.545) & (R[:, 1] < 1.95) & (np.abs(R[:, 2]) < .19); F = F[~c[F].all(1)]
            A = olha(P); K = np.full(len(A), 9.); [K.__setitem__(slice(None), np.minimum(K, _osso(A, J[a], J[b_]))) for l in 'ED' for a, b_ in (('ombro' + l, 'cot' + l), ('cot' + l, 'punho' + l))]; bainha = min((J['quadril'][1] + (min(J['peE'][1], J['peD'][1]) - J['quadril'][1]) * (q[1].get('ate', .93 if q[0] == 'peplo' else .52) - .10) for q in veste if q[0] in ('tunica', 'peplo')), default=9.)
            for l in punhos: w_, k_ = J['punho' + l], J['cot' + l]; d_ = (w_ - k_) / np.linalg.norm(w_ - k_); F = F[~(((A - w_) @ d_ > .012) & (np.linalg.norm(A - w_, axis=1) < .26))[F].any(1)]
            c = (K > .085) & (A[:, 1] > bainha) & (A[:, 1] < J['pescoco'][1] - .02); F = F[~c[F].any(1)]   # (what the cloth covers is not there: it never comes through it)
        P, F = subdivide(P, F, sub); pecas.append((nome, olha(P), F))
    for q in veste: pecas += VESTES[q[0]](J, **q[1])
    o = J['quadril'].copy(); s = -1 if vira else 1; cg, sg = cos(gira), sin(gira)
    def leva(P): Q = (np.atleast_2d(P) - o) * e; X, Y = Q[:, 0] * cg - Q[:, 1] * sg, Q[:, 0] * sg + Q[:, 1] * cg; return np.stack([X * s + onde[0], Y + onde[1], Q[:, 2]], 1)
    Vs, Fs, Ts, nomes, k = [], [], [], [], 0
    for i, (nome, P, F) in enumerate(pecas): Vs.append(leva(P)); Fs.append(F + k); Ts.append(np.full(len(F), i, np.int16)); nomes.append(nome); k += len(P)
    Q = np.concatenate(Vs); x0, y0 = Q[:, 0].min() - .04, Q[:, 1].min() - .02; nx, ny = int((Q[:, 0].max() - x0 + .04) * px), int((Q[:, 1].max() - y0 + .02) * px); D, I = raster(Q, np.concatenate(Fs), nx, ny, px, x0, y0, np.concatenate(Ts)); h, m = achata(D, px, forma=forma); tags = {}
    for i, n in enumerate(nomes): t = I == i; tags[n] = tags[n] | t if n in tags else t
    # the neck's place and how the head is held (its own up, seen from the side)
    c = M[:, :3] @ V(0, 1.70, 0) + M[:, 3]; up = M[:, :3] @ V(0, 1, 0); g = atan2(-up[2], up[1]); C = leva(olha(c[None]))[0]; J2 = {k: leva(q)[0] for k, q in J.items()}; J2['cab'] = (C[0], C[1], g + gira, e); return Peca(h, m, tags, x0, y0, px), J2


class Pessoa:
    """A dressed person of the game set in a picture (afresco.Quadro) or a relief (figura.Cena), with a drawn head, and hands closed on what they hold.
      p = Pessoa(Q, fig, x, chao, e, veste, cores, cab=dict(cabelo='curto', barba=True), cores_cab=…, vira=False, punhos='D')
      (draw the shaft through p.punho('D', ang))   p.mao('D', ang)      # then the fist over it
    chao: where its lowest sole stands. k: how much greater the head is than life (a small figure's is, a little)."""
    def __init__(self, Q, fig, x, chao, e, veste, cores, cab=None, cores_cab=None, vira=False, vista='tres', gira=0., punhos='', k=1.06, forma=1., adia=False, **por):
        self.Q, self.x, self.e, self.vira, self.k, self.cc, self.cores, self.arg = Q, x, e, vira, k, cores_cab, cores, por; self.px = Q.F.px * e; self.P, self.J = vulto(fig, self.px, veste, (0, 0), gira, 1., vista, vira, punhos=punhos, forma=forma); self.y = chao - self.P.y0 * e - .02 * e; self.cab = cab
        if not adia: self.poe()
    def pt(self, n): return np.array([self.x + self.J[n][0] * self.e, self.y + self.J[n][1] * self.e])
    def poe(self, so=None):
        """Lays it (so: only these tags — a cape first, the rest after something else)."""
        P, Q = self.P, self.Q
        if so is not None: from figura import Peca; t = {k: v for k, v in P.tags.items() if so(k)}; P = Peca(P.h, P.m & np.any(list(t.values()), 0), t, P.x0, P.y0, P.px)
        Q.por(P, self.x, self.y, self.e, cores=self.cores, **self.arg); return self
    def rosto(self):
        if self.cab is None: return self
        x, y, g, _ = self.J['cab']; q = poe_camadas(cabeca(**self.cab), self.x + x * self.e, self.y + y * self.e, g + self.cab_gira if hasattr(self, 'cab_gira') else g, self.e * self.k, self.vira)
        if hasattr(self.Q, 'desenha'): self.Q.desenha(q, self.cc, k=self.e)
        else: self.Q.cabeca(q, self.cc, self.e)
        return self
    def braco(self, l): d = self.pt('punho' + l) - self.pt('cot' + l); return atan2(d[1], d[0])
    def punho(self, l, ang): return self.pt('punho' + l) + punho(self.braco(l), ang)[1] * self.e
    def mao(self, l, ang, perto=True):
        q = poe_camadas(punho(self.braco(l), ang, perto)[0], *self.pt('punho' + l), 0, self.e)
        if hasattr(self.Q, 'desenha'): self.Q.desenha(q, self.cc, k=self.e)
        else: self.Q.cabeca(q, self.cc, self.e)
        return self
