# motivos: the vocabulary of ornament, for any people — each motif a function of (canvas, paint, …) that draws in metres, y UP,
# on a skia canvas: a mask to be carved (relevo.Folha.mascara), an area to be painted or laid in pebbles, all from the same
# line. Curves are true spirals and Béziers; what swells and thins is a ribbon (fita). A motif of several depths gives them
# by `parte` (its leaves behind and in front, its egg and its shell), so that each is carved on its own.
# What repeats is asked by how many (n) along a length (L): it closes on itself.
import numpy as np, skia
from math import pi, cos, sin, exp, sqrt, atan2, tau, hypot, degrees


def via(pts, fecha=False):
    p = skia.Path(); pts = np.asarray(pts, float); p.moveTo(*map(float, pts[0]))
    for q in pts[1:]: p.lineTo(float(q[0]), float(q[1]))
    if fecha: p.close()
    return p


def curva(pts, n=24, fecha=False):
    """A smooth line through points (Catmull–Rom, centripetal enough for a hand's line)."""
    P = np.asarray(pts, float); P = np.vstack([P[-1], P, P[0], P[1]]) if fecha else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []; t = np.linspace(0, 1, n, endpoint=False)[:, None]
    for a, b, c, d in zip(P[:-3], P[1:-2], P[2:-1], P[3:]): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.concatenate(out); return out if fecha else np.vstack([out, P[-2]])


def fita(pts, larg, pontas=(1, 1)):
    """A ribbon along a line, as wide at each step as told: a number, a list, or a function of 0..1 — its ends rounded where they are wide."""
    P = np.asarray(pts, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); s /= max(s[-1], 1e-9)
    w = np.array([larg(t) for t in s]) if callable(larg) else np.asarray(larg, float) if np.ndim(larg) and len(larg) == len(P) else np.interp(s, np.linspace(0, 1, len(larg)), larg) if np.ndim(larg) else np.full(len(P), float(larg))
    T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(T[:, 0], T[:, 1])[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); A, B = P + N * w[:, None] / 2, P - N * w[:, None] / 2
    def tampa(c, a, r, liga):
        if r < 1e-5 or not liga: return np.zeros((0, 2))
        q = np.linspace(pi / 2, -pi / 2, 9)[1:-1]; return c + r * np.stack([np.cos(a + q), np.sin(a + q)], 1)
    a1, a0 = atan2(T[-1, 1], T[-1, 0]), atan2(-T[0, 1], -T[0, 0]); return via(np.concatenate([A, tampa(P[-1], a1, w[-1] / 2, pontas[1]), B[::-1], tampa(P[0], a0, w[0] / 2, pontas[0])]), True)


def espiral(cx, cy, r0, r1, a0, voltas, n=None):
    """A true (equal-angle) spiral from radius r0 at angle a0 inward to r1, turning `voltas` (+ counter-clockwise)."""
    n = n or int(40 * abs(voltas)) + 8; t = np.linspace(0, 1, n); r = r0 * (r1 / r0) ** t; a = a0 + tau * voltas * t; return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)


def bez(a, b, c, d, n=24):
    t = np.linspace(0, 1, n)[:, None]; a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d)); return a * (1 - t) ** 3 + 3 * b * t * (1 - t) ** 2 + 3 * c * t * t * (1 - t) + d * t ** 3


def poe(pts, x=0, y=0, g=0, k=1, vira=False):
    P = np.asarray(pts, float).copy()
    if vira: P[:, 0] = -P[:, 0]
    ca, sa = cos(g), sin(g); return np.stack([x + k * (P[:, 0] * ca - P[:, 1] * sa), y + k * (P[:, 0] * sa + P[:, 1] * ca)], 1)


def traca(p, w, ponta=0, canto=0):
    q = skia.Paint(p); q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(w); q.setStrokeCap([skia.Paint.kRound_Cap, skia.Paint.kButt_Cap, skia.Paint.kSquare_Cap][ponta]); q.setStrokeJoin([skia.Paint.kRound_Join, skia.Paint.kMiter_Join][canto]); q.setStrokeMiter(8); return q


def disco(c, p, x, y, r): c.drawCircle(float(x), float(y), float(r), p)
def ret(c, p, x0, y0, x1, y1): c.drawRect(skia.Rect.MakeLTRB(float(x0), float(min(y0, y1)), float(x1), float(max(y0, y1))), p)
def oval(c, p, x, y, a, b, g=0): c.save(); c.translate(float(x), float(y)); c.rotate(degrees(g)); c.drawOval(skia.Rect.MakeLTRB(-a, -b, a, b), p); c.restore()


# ------------------------------ straight lines ------------------------------
def meandro(c, p, L, y0, y1, n, cada=3, parte=0):
    """The key: n places along L, every `cada`+1th a square with its cross (parte 0 the key's line, 1 the squares' ground, 2 the crosses)."""
    u = L / n; h = y1 - y0; g = h / 5; w = g * .62  # (five rows: the bar and its space)
    q = traca(p, w, 1, 1)
    for i in range(n):
        x = i * u; sq = cada and i % (cada + 1) == cada
        if sq:
            s = h * .5; X = x + u / 2; Y = (y0 + y1) / 2
            if parte == 1: ret(c, p, X - s + w * .6, Y - s + w * .6, X + s - w * .6, Y + s - w * .6)
            if parte == 2:
                r = s * .52
                for a in range(4): b = pi / 4 + a * pi / 2; c.drawPath(fita([(X + cos(b) * r * .16, Y + sin(b) * r * .16), (X + cos(b) * r * 1.25, Y + sin(b) * r * 1.25)], [r * .1, r * .5]), p)
                for a in range(4): b = a * pi / 2; disco(c, p, X + cos(b) * r * .98, Y + sin(b) * r * .98, r * .17)
                disco(c, p, X, Y, r * .16)
            if parte == 0: # (its frame: the line runs round it, so the key never breaks)
                a = w / 2; c.drawPath(via([(x + a + (u - h) / 2, y0 + a), (x + u - a - (u - h) / 2, y0 + a), (x + u - a - (u - h) / 2, y1 - a), (x + a + (u - h) / 2, y1 - a)], True), q); ret(c, p, x - .001, y0, x + u + .001, y0 + w)
        elif parte == 0:
            a = w / 2; K = u - (h - w) / 4 + w; f = lambda i, j: (x + a + i * (K - w) / 4, y0 + a + j * (h - w) / 4)  # (the space after a key is the space inside it)
            c.drawPath(via([f(0, 0), f(0, 4), f(4, 4), f(4, 1), f(1.33, 1), f(1.33, 2.7), f(2.7, 2.7), f(2.7, 1.9)]), q); ret(c, p, x - .001, y0, x + u + .001, y0 + w)


def greca(c, p, L, y0, y1, n):
    """The stepped fret: a stair of four steps, and the hook that runs out of its top."""
    u = L / n; h = y1 - y0; w = h / 5 * .9
    for i in range(n):
        x = i * u
        for k in range(4): ret(c, p, x + k * u * .11, y0, x + (k + 1) * u * .11 + .001, y0 + (k + 1) * h / 5)
        c.drawPath(via([(x + u * .44 + w / 2, y0), (x + u * .44 + w / 2, y1 - w / 2), (x + u * .9, y1 - w / 2), (x + u * .9, y0 + h * .36), (x + u * .66, y0 + h * .36), (x + u * .66, y0 + h * .62)]), traca(p, w, 1, 1))


# ------------------------------ waves, braids, spirals ------------------------------
def onda(c, p, L, y0, y1, n, gordo=.34):
    """The running wave: each crest a true spiral thrown forward, its body thick at the root and thin at the eye."""
    u = L / n; h = y1 - y0; r = h * .40
    for i in range(-1, n + 1):
        x = i * u; cx, cy = x + u * .60, y1 - r * 1.02
        sobe = bez((x - u * .42, y0 + h * .05), (x - u * .02, y0 + h * .02), (cx - r * 1.62, cy - r * .18), (cx - r * .72, cy + r * .72), 30); esp = espiral(cx, cy, hypot(.72, .72) * r, r * .16, 3 * pi / 4, -1.62, 90)
        P = np.vstack([sobe[:-1], esp]); k = len(sobe) / len(P); c.drawPath(fita(P, lambda t: h * gordo * (.25 + .75 * min(1, t / (k * .55))) * (1 if t < k * .8 else max(.20, 1 - (t - k * .8) / (1 - k * .8) * .92))), p)
    ret(c, p, -u, y0, L + u, y0 + h * .13)


def tranca(L, y, a, n, fios=2, passo=200):
    """The braid (guilloche): each strand a line, and how far it stands to the front at each step (1 over, −1 under)."""
    x = np.linspace(-L / n, L + L / n, (n + 2) * passo); k = tau * n / L
    return [(np.stack([x, y + a * np.sin(k * x + tau * f / fios)], 1), np.cos(k * x + tau * f / fios) * (1 if fios != 2 or f == 0 else 1)) for f in range(fios)]


def espirais(c, p, L, y0, y1, n, w=None, volta=1.55):
    """Spirals running hand in hand: an S between each eye and the next."""
    u = L / n; h = y1 - y0; r = min(u * .46, h * .47); w = w or r * .2; cy = (y0 + y1) / 2; q = traca(p, w)
    for i in range(-1, n + 1):
        cx = i * u + u / 2; A = espiral(cx, cy, r, w * .7, -pi / 2, -volta); B = espiral(cx + u, cy, r, w * .7, pi / 2, -volta) ; S = bez((cx, cy - r), (cx + u * .52, cy - r), (cx + u * .48, cy + r), (cx + u, cy + r), 24)
        c.drawPath(via(np.vstack([A[::-1], S[1:-1], B])), q)


def agua(c, p, L, y0, y1, n, linhas=3, w=.006):
    """Water: lines of small waves, each row a half step from the last."""
    for k in range(linhas):
        y = y0 + (k + .5) * (y1 - y0) / linhas; x = np.linspace(-L * .05, L * 1.05, 40 * n); a = (y1 - y0) / linhas * .28; c.drawPath(via(np.stack([x, y + a * np.sin(tau * n * x / L + pi * (k % 2)) + a * .35 * np.sin(2 * tau * n * x / L + pi * (k % 2) + .6)], 1)), traca(p, w))


# ------------------------------ mouldings ------------------------------
def ovos(c, p, L, y0, y1, n, parte='ovo'):
    """The egg and the dart (partes: ovo, casca, dardo): the egg's fat end up, cut by the fillet above it."""
    u = L / n; h = y1 - y0
    for i in range(-1, n + 1):
        x = (i + .5) * u
        def ov(a, b, top):
            t = np.linspace(0, tau, 72, endpoint=False); cy = top - b * .86; yy = np.sin(t); return np.stack([x + a * np.cos(t) * (1 + .10 * yy), cy + b * yy], 1)
        if parte == 'ovo': c.drawPath(via(ov(u * .275, h * .50, y1), True), p)
        if parte == 'casca':
            a = via(ov(u * .425, h * .565, y1 + h * .015), True); b = via(ov(u * .33, h * .53, y1), True); a.addPath(b); a.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(a, p)
        if parte == 'dardo':
            X = i * u; w = u * .055; c.drawPath(via([(X - w * .5, y1), (X + w * .5, y1), (X + w * .45, y0 + h * .40), (X + w * 1.7, y0 + h * .30), (X, y0 + h * .015), (X - w * 1.7, y0 + h * .30), (X - w * .45, y0 + h * .40)], True), p)


def contas(c, p, L, y, r, n, parte='conta'):
    """Bead and reel: a long bead, two thin discs."""
    u = L / n
    for i in range(-1, n + 1):
        x = (i + .5) * u
        if parte == 'conta': oval(c, p, x, y, u * .29, r)
        else:
            for s in (-1, 1): oval(c, p, x + s * u * .425, y, u * .055, r)


def denticulos(c, p, L, y0, y1, n, cheio=.62):
    u = L / n
    for i in range(-1, n + 1): ret(c, p, (i + .5 - cheio / 2) * u, y0, (i + .5 + cheio / 2) * u, y1)


def folhas_agua(c, p, L, y0, y1, n, parte='folha'):
    """The heart leaf of the Lesbian moulding (partes: folha, veio, dardo): point down."""
    u = L / n; h = y1 - y0
    for i in range(-1, n + 1):
        x = (i + .5) * u
        if parte == 'folha':
            m = np.vstack([bez((0, h * .92), (.12 * u, h * 1.1), (.47 * u, h * 1.08), (.46 * u, h * .66), 16), bez((.46 * u, h * .66), (.45 * u, h * .32), (.12 * u, h * .30), (0, 0), 20)]); m = np.vstack([m, m[::-1] * [-1, 1]]); c.drawPath(via(m + [x, y0], True), p)
        if parte == 'veio': c.drawPath(fita([(x, y0 + h * .86), (x, y0 + h * .10)], [u * .10, u * .02]), p)
        if parte == 'dardo': c.drawPath(fita([(x + u / 2, y0 + h * .50), (x + u / 2, y0 + h * .02)], [u * .02, u * .16]), p); 


# ------------------------------ leaves and flowers ------------------------------
def petala(L, abre=0., w=.2, cheia=.72, n=40):
    """A petal's spine and width: from the root (0,0) up, its tip thrown outward by `abre` radians; fullest at `cheia` of its length."""
    t = 1 - np.linspace(1, 0, n) ** 1.8; a = pi / 2 - abre * t ** 1.7; d = np.diff(t) * L; x = np.concatenate([[0], np.cumsum(np.cos(a[:-1]) * d)]); y = np.concatenate([[0], np.cumsum(np.sin(a[:-1]) * d)]); f = np.where(t < cheia, np.sin(np.clip(t / cheia, 0, 1) * pi / 2) ** .8, np.sqrt(np.maximum(1 - ((t - cheia) / (1 - cheia)) ** 2, 0)))
    return np.stack([x, y], 1), np.maximum(L * w * (.16 + .84 * f), 1e-5)


def palmeta(c, p, x, y, R, n=11, g=0., leque=2.35, curva_=.9, w=.17, parte=None, nervura=False):
    """The palmette: n leaves (odd) from one heart, the middle the tallest, the tips turned back; parte 0 the leaves behind, 1 those in front, 2 the heart. nervura: only the veins."""
    m = n // 2
    for i in range(n):
        k = i - m; camada = (abs(k) % 2)
        if parte in (0, 1) and camada != 1 - parte: continue
        if parte == 2: break
        f = abs(k) / max(m, 1); a = -k / max(m, 1) * leque / 2; L = R * (1 - .40 * f ** 1.6); P, W = petala(L * .97, (curva_ * f ** 1.1) * (1 if k > 0 else -1 if k < 0 else 0), w * (1 + .10 * f))
        Q = poe(P + [0, R * .05], x, y, g + a)
        if nervura: c.drawPath(fita(Q[4:-5], [R * .012, R * .022, R * .008]), p)
        else: c.drawPath(fita(Q, W, (0, 0)), p)
    if parte in (None, 2) and not nervura:
        h = np.array([(-.13, .02), (0, -.03), (.13, .02), (.10, .13), (0, .19), (-.10, .13)]) * R; c.drawPath(via(poe(curva(h, 8, True), x, y, g), True), p)


def lotus(c, p, x, y, R, g=0., parte=None):
    """The lotus: two sepals that open like horns, the bud between, three thin petals (parte 0 the petals, 1 the sepals and the cup)."""
    if parte in (None, 0):
        for a, l, ab in ((-.44, .86, .34), (.44, .86, -.34), (-.21, .95, .14), (.21, .95, -.14), (0, 1.0, 0)): P, W = petala(R * l * .92, ab, 1, .5); t = np.linspace(1, 0, len(P)) ** 1.8; t = 1 - t; c.drawPath(fita(poe(P + [0, R * .08], x, y, g + a), R * .135 * np.sin(np.pi * np.clip(t, 0, 1) ** .75) ** .9 + 1e-5, (0, 0)), p)
    if parte in (None, 1):
        for s in (-1, 1): P = poe(bez((0, 0), (.30 * R, .06 * R), (.34 * R, .52 * R), (.70 * R, .84 * R), 26), x, y, g, 1, s < 0); c.drawPath(fita(P, [R * .10, R * .24, R * .20, R * .10, R * .01], (1, 0)), p)
        c.drawPath(via(poe(curva(np.array([(-.12, 0), (0, -.05), (.12, 0), (.15, .13), (0, .20), (-.15, .13)]) * R, 8, True), x, y, g), True), p)


def acanto(c, p, x, y, R, g=0., lob=4, vira=False, parte=None, larg=.42, cai=.0, dedos=5):
    """The acanthus leaf from its root up: on both sides of the rib lobes, each a hand of pointed fingers on a narrow wrist, so that between
    one lobe and the next stays a drop-shaped eye down by the rib; a crown at the tip; the whole bends with its rib (cai).
    parte: 0 the lobes that lie behind, 1 those before them and the crown, 2 the rib; 'veio0', 'veio1' the grooves of each of the two
    layers — one down the axis of every finger, gathered at the wrist —; 'veio2' those that run down the rib. None: the whole outline.
    (oficina.folhagem carves it whole.)"""
    veio = isinstance(parte, str); cam = int(parte[4]) if veio else parte
    n = 60; t = np.linspace(0, 1, n); a = pi / 2 - cai * t ** 1.6; d = R / (n - 1); S = np.stack([np.concatenate([[0], np.cumsum(np.cos(a[:-1]) * d)]), np.concatenate([[0], np.cumsum(np.sin(a[:-1]) * d)])], 1); r = lambda q: np.interp(np.clip(q, 0, 1), t, S[:, 0]), lambda q: np.interp(np.clip(q, 0, 1), t, S[:, 1]), lambda q: np.interp(np.clip(q, 0, 1), t, a)
    def pin(P, W):
        """A stroke given along (y) and across (x) the straight leaf, 0..1, bent with the rib."""
        P = np.asarray(P, float); A = r[2](P[:, 1]); fora = np.maximum(P[:, 1] - 1, 0) * R; Q = np.stack([r[0](P[:, 1]) + np.sin(A) * P[:, 0] * R + np.cos(A) * fora, r[1](P[:, 1]) - np.cos(A) * P[:, 0] * R + np.sin(A) * fora], 1); c.drawPath(fita(poe(Q, x, y, g, 1, vira), np.asarray(W) * R, (0, 0)), p)
    def mao(o, eixo, L, abre, m, s):
        """A hand of m fingers from the wrist o, about the angle eixo (from the rib)."""
        for q in range(m):
            u = q / (m - 1) * 2 - 1; b = eixo + u * abre; l = L * (1 - .30 * abs(u) ** 1.5 - (.10 if u * s > 0 else 0)); k = np.linspace(0, 1, 15); curva_ = -.10 * u * l * np.sin(pi * k); P = np.stack([o[0] + np.sin(b) * l * k + np.cos(b) * curva_, o[1] + np.cos(b) * l * k - np.sin(b) * curva_], 1); w = L * 2 * abre / m * 1.02
            if veio: pin(P[2:12], np.linspace(.010, .004, 10) * (1.3 if abs(u) < .1 else 1))
            else: pin(P, w * np.interp(k, [0, .25, .60, .80, .93, 1], [.42, .72, 1., .80, .34, .02]))
    for k in range(lob - 1, -1, -1):
        f = k / max(1, lob - 1); s0 = .07 + .56 * k / lob * 1.28; L = larg * (.78 + .30 * sin(pi * (.22 + .60 * f))) * (1 - .22 * f); e = 1.22 - .55 * f
        if cam in (None, (k + 1) % 2):
            for s in (1, -1): mao((s * .030, s0), s * e, L, .66, dedos, s)
    if cam in (None, 1): mao((0, .66), 0, .36, .80, dedos + 2, 0)
    if parte in (None, 2): pin([(0, 0), (0, .3), (0, .72), (0, .92)], [.150, .108, .046, .008])
    if parte == 'veio2': [pin([(X, 0), (X * .75, .3), (X * .2, .70)], [.012, .010, .002]) for X in (-.036, .036)]


def ramada(c, p, x0, x1, y, h, passo, estacao, L=None, abre=.30, filas=3):
    """One station of a bound wreath running along +x or −x from x0 to x1: leaves abreast (filas), the middle one ahead, those beside it
    turned a little out. Laid from the last station to the first, each leaf's tip lies on the next one's foot. → False when there is none."""
    s = 1 if x1 > x0 else -1; L = L or passo * 1.7; x = x0 + s * passo * estacao
    if abs(x - x0) + L * .72 > abs(x1 - x0): return False
    for i in range(filas): u = (i - (filas - 1) / 2) * 2 / max(1, filas - 1); w = h / filas * 1.30; X = x + s * (passo * .5 if filas % 2 and i == filas // 2 else 0); P = poe(bez((0, 0), (L * .3, 0), (L * .7, 0), (L, u * L * .05), 12), X, y + u * h * (.5 - .5 / filas) * .96, (0 if s > 0 else pi) + s * u * abre * .5); c.drawPath(fita(P, [w * .22, w * .86, w, w * .72, w * .03], (0, 0)), p)
    return True


def roseta(c, p, x, y, R, n=8, g=0., parte=None, funda=.18):
    """The rosette: a wheel of petals notched at the tip, a second behind between them, the heart (parte 0 behind, 1 in front, 2 the heart, 3 the veins)."""
    def roda(r, a0, k):
        for i in range(n):
            a = a0 + tau * i / n; w = pi / n * k; P = [(cos(a) * r * .12, sin(a) * r * .12)]
            q = np.concatenate([bez((r * .12, 0), (r * .42, -r * w * .92), (r * .86, -r * w * 1.05), (r * .985, -r * w * .50), 14), bez((r * .985, -r * w * .5), (r * 1.03, -r * w * .2), (r * 1.0, -r * w * .08), (r * (1 - funda * .55), 0), 8)]); q = np.vstack([q, q[::-1] * [1, -1]]); c.drawPath(via(poe(q, x, y, a), True), p)
    if parte in (None, 0): roda(R, g + pi / n, .92)
    if parte in (None, 1): roda(R * .86, g, .90)
    if parte in (None, 2): disco(c, p, x, y, R * .17)
    if parte == 3:
        for i in range(n): a = g + tau * i / n; c.drawPath(fita([(x + cos(a) * R * .22, y + sin(a) * R * .22), (x + cos(a) * R * .70, y + sin(a) * R * .70)], [R * .012, R * .045]), p)


def sol(c, p, x, y, R, n=16, g=0., parte=None, r0=.34, w=.80):
    """The sun of n rays: long and short in turn when parte is None (parte 0 the long, 1 the short, 2 the heart, 3 the ridges)."""
    for i in range(n * 2):
        curto = i % 2
        if parte in (0, 1) and curto != parte or parte == 2 or (parte == 3 and curto): continue
        a = g + tau * i / (2 * n) + pi / 2; L = R * (.80 if curto else 1); b = tau / (2 * n) * r0 * R * w
        if parte == 3: c.drawPath(fita([(x + cos(a) * r0 * R, y + sin(a) * r0 * R), (x + cos(a) * L * .97, y + sin(a) * L * .97)], [R * .012, R * .002]), p); continue
        q = np.array([(r0 * R * .96, -b), (L, 0), (r0 * R * .96, b)]); c.drawPath(via(poe(q, x, y, a), True), p)
    if parte in (None, 2): disco(c, p, x, y, R * r0 * .80)


def louro(c, p, pts, w, passo=None, parte=None, bagas=True):
    """A branch of laurel along a line: leaves in pairs that lie along it, a berry now and then (parte 0 the leaves, 1 the stem, 2 the berries)."""
    P = np.asarray(pts, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); passo = passo or w * .62; n = max(1, int(s[-1] / passo)); passo = s[-1] / n
    at = lambda d: np.array([np.interp(d, s, P[:, 0]), np.interp(d, s, P[:, 1])])
    if parte in (None, 1): c.drawPath(fita(P, w * .07), p)
    for k in range(n):
        d = (k + .2) * passo; a = at(d); b = at(min(d + passo * .3, s[-1])); g = atan2(*(b - a)[::-1]) if np.hypot(*(b - a)) > 1e-9 else 0
        for sd in (-1, 1):
            if parte in (None, 0):
                f = .5 + (0 if sd > 0 else .08); Q = bez((0, 0), (w * .28, w * .10 * sd), (w * .55, w * .30 * sd), (w * .92, w * .34 * sd), 14); c.drawPath(fita(poe(Q, a[0], a[1], g), [w * .03, w * .22 * f * 2, w * .24 * f * 2, w * .10, w * .005], (0, 0)), p)
            if bagas and parte in (None, 2) and (k * 2 + (sd > 0)) % 3 == 0: q = poe([(w * .30, w * .36 * sd)], a[0], a[1], g)[0]; disco(c, p, q[0], q[1], w * .075)


def escamas(c, p, x0, y0, x1, y1, r, parte=None):
    """Scales in rows, each lying on the seam of two below (drawn from the top row down: parte None fills them, 'linha' draws their edge)."""
    ny = int((y1 - y0) / (r * .9)) + 2; nx = int(round((x1 - x0) / (2 * r))); u = (x1 - x0) / nx
    for j in range(ny):
        for i in range(-1, nx + 1):
            x = x0 + (i + (.5 if j % 2 else 0)) * u; y = y1 - j * r * .9; c.drawArc(skia.Rect.MakeLTRB(x, y - u * .55, x + u, y + u * .55), 180, 180, False, traca(p, r * .12) if parte == 'linha' else p)


def guirlanda(c, p, x0, x1, y, cai, w, parte=None, rng=None):
    """A garland hung between two points: leaves lying along it, fruit in its fat middle, the ribbons at its ends (parte 0 the leaves behind, 1 those in front, 2 the fruit, 3 the ribbons)."""
    rng = rng or np.random.default_rng(3); t = np.linspace(0, 1, 60); X = x0 + (x1 - x0) * t; Y = y - cai * (1 - (2 * t - 1) ** 2); P = np.stack([X, Y], 1); g = w * (.45 + .55 * np.sin(pi * t) ** .8); T = np.gradient(P, axis=0); A = np.arctan2(T[:, 1], T[:, 0])
    for cam in (0, 1):
        n = 26 + cam * 6; r2 = np.random.default_rng(11 + cam)
        for k in range(n):
            f = (k + .5) / n; i = int(f * 59); m = 1 if f < .5 else -1; off = r2.uniform(-.42, .42); b = P[i] + g[i] * off * np.array([-sin(A[i]), cos(A[i])]); a = A[i] + (0 if m > 0 else pi) + off * 1.1 * m + pi * 0; L = w * r2.uniform(.55, .8)
            if parte in (None, cam): c.drawPath(fita(poe(bez((-L * .3, 0), (L * .1, L * .05), (L * .4, L * .04), (L * .72, 0), 10), b[0], b[1], a), [L * .05, L * .34, L * .30, L * .01], (0, 0)), p)
    if parte in (None, 2):
        for k in range(15): f = .5 + rng.uniform(-.34, .34); i = int(f * 59); q = P[i] + g[i] * rng.uniform(-.34, .34) * np.array([-sin(A[i]), cos(A[i])]); disco(c, p, q[0], q[1], w * rng.uniform(.10, .16))
    if parte in (None, 3):
        for X0, s in ((x0, -1), (x1, 1)):
            for q in (0, 1): c.drawPath(fita(curva([(X0, y), (X0 + s * w * (.15 + .25 * q), y - w * .5), (X0 - s * w * .05 * (1 - q), y - w * 1.0), (X0 + s * w * (.2 + .35 * q), y - w * 1.55)], 10), [w * .06, w * .15, w * .12, w * .2], (0, 0)), p)


# ------------------------------ the vine ------------------------------
def gavinha(L, y0, y1, n, seed=5, tipos=('roseta', 'lirio', 'sino', 'margarida', 'palmeta', 'tulipa'), flor_=1., cheia=False):
    """The scrolling vine with flowers: a stem that swings between two heights, n half turns along L; in each a branch winds into a
    spiral and ends in a flower, no two alike; small curls fill what is left. → a list of (what, data) to draw in any material:
    'caule' (line, widths), 'bainha' (x, y, angle, size, mirrored), 'flor' (kind, x, y, angle, R), 'folha' (line, widths), 'broto' (x, y, r), 'botao' (x, y, r, which)."""
    u = L / n; h = y1 - y0; ym = (y0 + y1) / 2; A = h * .36; out = []; x = np.linspace(-u, L + u, 60 * (n + 2)); f = lambda q: ym - A * np.cos(pi * q / u); stem = np.stack([x, f(x)], 1);
    for i in range(-1, n + 1):
        xa = i * u + u * .30; cx = (i + 1) * u; k = i % n  # (the branch leaves the stem where it climbs, turns the way the stem bends, and winds in the hollow of the next swing)
        d = 1 if i % 2 == 0 else -1; cy = ym - d * h * .11; R = min(u * .42, h * .345); r = np.random.default_rng(seed * 97 + k)
        a0 = pi - d * .10; giro = -d * ((1.30 if flor_ <= 1 else .98) + .14 * r.random()); E = espiral(cx, cy, R, R * (.47 if flor_ <= 1 else .74), a0, giro, 80); p0 = np.array([xa - u * .02, f(xa - u * .02)]); t0 = np.array([1, (f(xa + .001) - f(xa - .001)) / .002]); t0 /= np.hypot(*t0); e0 = E[1] - E[0]; e0 /= np.hypot(*e0); dd = np.hypot(*(E[0] - p0)); B = bez(p0, p0 + t0 * dd * .45, E[0] - e0 * dd * .45, E[0], 20)
        P = np.vstack([B[:-1], E]); out.append(('caule', P, [h * .030, h * .024, h * .017, h * .012])); out.append(('bainha', p0[0], p0[1], atan2(t0[1], t0[0]), h * .20, d < 0))
        tp = tipos[k % len(tipos)]; ang = atan2(*(E[-1] - E[-3])[::-1]); out.append(('flor', tp, cx, cy, ang, R * flor_ * (.50 if tp in ('roseta', 'margarida') else .56)))
        # (small curls thrown off the spiral, outward, to the corners the scroll leaves)
        for q, gi, tam in ((.30, d, .20), (.52, d, .24), (.72, d, .17)):
            j = int(q * (len(P) - 1)); T = P[j + 1] - P[j - 1]; T /= np.hypot(*T); g = atan2(T[1], T[0]); r0 = h * tam * .36; C = P[j]; W = np.array([cos(g + d * .9), sin(g + d * .9)]); ce = C + W * h * tam * .62; S = espiral(ce[0], ce[1], r0, r0 * .2, atan2(*(C - ce)[::-1]) + d * .7, d * .95, 36); e1 = S[1] - S[0]; e1 /= np.hypot(*e1); ds = np.hypot(*(S[0] - C)); K = bez(C, C + T * ds * .6, S[0] - e1 * ds * .4, S[0], 12); out.append(('caule', np.vstack([K[:-1], S]), [h * .013, h * .012, h * .008, h * .006])); out.append(('broto', S[-1][0], S[-1][1], h * .012))
        for q, sd, tam in ((.22, 1, .15), (.42, -1, .13), (.62, 1, .12)):
            j = int(q * (len(P) - 1)); T = P[j + 1] - P[j - 1]; g = atan2(T[1], T[0]) - sd * d * .75; l = h * tam; out.append(('folha', poe(bez((0, 0), (l * .3, l * .10 * d * sd), (l * .7, l * .12 * d * sd), (l, -l * .05 * d * sd), 14), P[j][0], P[j][1], g), [l * .05, l * .34, l * .30, l * .01]))
        if cheia:  # (and from the stem itself, tendrils thrown outward to the corners, each with a bud of its own)
            for qx, sg, tam in ((1.30, 1, .20), (1.66, 1, .15)):
                xs = (i + qx) * u; C = np.array([xs, f(xs)]); fora = d if qx > 1 else -d; T = np.array([sg * -1., (f(xs + .001) - f(xs - .001)) / .002 * -sg]); T /= np.hypot(*T); N = np.array([0, float(fora)]); lim = (y1 if fora > 0 else y0); r0 = min(h * tam * .55, abs(lim - C[1]) * .36)
                if r0 < h * .045: continue
                ce = C + T * r0 * 1.9 + N * (abs(lim - C[1]) - r0 * 1.25); lado_ = np.sign(T[0] * N[1]); S = espiral(ce[0], ce[1], r0, r0 * .30, atan2(-N[1], 0.) , lado_ * 1.25, 44); e1 = S[1] - S[0]; e1 /= np.hypot(*e1); ds = np.hypot(*(S[0] - C)); K = bez(C, C + T * ds * .5, S[0] - e1 * ds * .5, S[0], 14); out.append(('caule', np.vstack([K[:-1], S]), [h * .020, h * .017, h * .013, h * .010])); out.append(('botao', ce[0], ce[1], r0 * .52, k))
                for qq, tm in ((.55, .11), (1.1, .10)): j = min(int(qq * 14), 40); PP = np.vstack([K[:-1], S]); Tt = PP[j + 1] - PP[j]; g = atan2(Tt[1], Tt[0]) - lado_ * .8; l = h * tm; out.append(('folha', poe(bez((0, 0), (l * .3, l * .08), (l * .7, l * .08), (l, 0), 12), PP[j][0], PP[j][1], g), [l * .05, l * .36, l * .30, l * .01]))
    return [('caule', stem, h * .036)] + out


def flor(c, p, tipo, x, y, g, R, parte=None):
    """The flowers of the vine (parte 0 the petals behind, 1 those in front, 2 the heart)."""
    if tipo == 'roseta': roseta(c, p, x, y, R, 8, g, parte)
    elif tipo == 'margarida':
        for i in range(12):
            if parte in (None, i % 2): a = tau * i / 12; P, W = petala(R * .98, 0, .24, .75); c.drawPath(fita(poe(P, x, y, a), W, (0, 0)), p)
        if parte in (None, 2): disco(c, p, x, y, R * .24)
    elif tipo == 'palmeta': palmeta(c, p, x - cos(g) * R * .55, y - sin(g) * R * .55, R * 1.35, 9, g - pi / 2, 2.6, .8, .2, parte)
    elif tipo == 'lirio': lotus(c, p, x - cos(g) * R * .5, y - sin(g) * R * .5, R * 1.35, g - pi / 2, None if parte is None else 0 if parte == 0 else 1 if parte == 1 else 9)
    elif tipo == 'sino':
        B = np.array([(-.10, 0), (-.30, .28), (-.34, .68), (-.62, 1.12), (-.28, 1.02), (0, 1.16), (.28, 1.02), (.62, 1.12), (.34, .68), (.30, .28), (.10, 0)]) * R * 1.15
        if parte in (None, 1): c.drawPath(via(poe(curva(B, 8, True), x - cos(g) * R * .6, y - sin(g) * R * .6, g - pi / 2), True), p)
        if parte in (None, 0):
            for a in (-.16, 0, .16): c.drawPath(fita(poe([(sin(a) * R * .9, R * .9), (sin(a) * R * 1.7, R * 1.55)], x - cos(g) * R * .6, y - sin(g) * R * .6, g - pi / 2), [R * .05, R * .08]), p)
    elif tipo == 'tulipa':
        for a, k in ((-.62, 0), (.62, 0), (0, 1)):
            if parte in (None, k): P, W = petala(R * 1.35, -a * .9, .34, .55); c.drawPath(fita(poe(P, x - cos(g) * R * .55, y - sin(g) * R * .55, g - pi / 2 - a), W, (0, 0)), p)
