# egipcio_vivido: the finishing hand of the Egyptian lived palace (the group 'corte'; its pictures go into js/nobre-egipcio-corte-2.js) —
#   videira        the vine in the round: its leaves, its grapes with the bloom on them, its bark; and the shapes that wear it: the bunches that
#                  hang under the arbour (cacho, cacho-2), the shoots with their leaves (ramo, ramo-2)
#   pomar          the orchard by the canal, that runs on (4.0 × 2.0): the banquet's end, the guests' room
#   jogo           the family at its ease over the game board (2.4 × 1.5)
#   chacais        the two who watch over the treasury, on either side of the sealed chest (2.0 × 1.0)
#   esteira-junco  the mats of rush, rush by rush (1.2 × 1.2)
#   manta          the blankets of undyed wool, with their coloured end (1.2 × 1.2)
#   VENV/bin/python arte/nobre/povos/egipcio_vivido.py [what …] [--cru] | --troca [set …]   (--troca: over what the file has, and only that; --acerta: see there)
import os, sys, json
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
import egipcio_corte_plano as cp
from egipcio_corte_plano import *
from egipcio_plano import _olho
from pacote import Pacote
from oficina import inclina
import pacote

CRU = '--cru' in sys.argv
LN = '#1b1410'


# ------------------------------ the vine in the round ------------------------------
# (the sheet, a unit a side: two leaves above, their stalks down, .23 from stalk to tip; four grapes along the foot at the left; the bark, the green stalk at the right)
FOLHA2 = ((.25, .735, 5, .225), (.75, .735, 12, .225)); BAGO = [(.0625 + .125 * i, .30, .055) for i in range(4)] + [(.0625 + .125 * i, .14, .055) for i in range(4)]; CASCA = (.55, .95, .28, .38); TALO = (.55, .95, .05, .15)


def contorno2(i): g = np.random.default_rng(FOLHA2[i][2]); return contorno_folha(g, 1.)


def videira(P):
    T = Tela(1., 1., 512, 512, '#5d8a48', 2, False, False, 7, .74); g = np.random.default_rng(3)
    T.mancha(caixa(.5, .5, 1, 1), '#86a04c'); T.mancha(caixa(0, 0, .5, .40), '#3a3a66')
    for i, (x, y, s, r) in enumerate(FOLHA2):
        L = T.em(x, y, r, 0); folha_videira(L, np.random.default_rng(s), *(('#7fa254', '#3f6e3c', '#d6dea0'), ('#a9b458', '#6f8a3c', '#eee8b4'))[i], linha=.030, z=.004); P_, pontas = contorno2(i)
        with L.dentro(P_):
            for k in range(34): q = pontas[k % 5] * g.uniform(.25, .95); a = g.uniform(-pi, pi); L.linha([q, q + np.array([cos(a), sin(a)]) * g.uniform(.05, .13)], [.012, .004], '#dfe2a8', .15, alfa=.40)
            for k in range(9): q = pontas[k % 5] * g.uniform(.5, 1.0); L.mancha(bola(q[0], q[1], g.uniform(.02, .06)), ('#c9a24a', '#8a6a34')[k % 2], .30)
    # a grape as it is seen from the side: almost black below, the bloom like a breath upon its shoulder, a thumb's rub in it
    for i, (x, y, r) in enumerate(BAGO):
        c = ('#3b3a72', '#463a74', '#5a3466', '#34406f')[i % 4]; T.mancha(caixa(x - .0625, y - .08, x + .0625, y + .08), c); T.mancha(bola(x, y - .02, r * 1.05), (c, '#1f1c40', (x, y + r * .5), (x, y - r * 1.1)), .9)
        T.mancha(bola(x, y + r * .46, r * .80, r * .52), '#8d94bd', .50); T.mancha(bola(x + r * .1, y + r * .55, r * .55, r * .34), '#b4bad4', .42); T.mancha(bola(x + r * g.uniform(-.4, .4), y + r * .25, r * .16, r * .36, .5), c, .55); T.mancha(bola(x, y + r * .98, r * .10), '#6d5a34')
    x0, x1, y0, y1 = CASCA; T.forma(caixa(x0 - .05, y0 - .04, 1.1, y1 + .04), '#7a5636', .002, .0, .01)
    for k in range(46): y = g.uniform(y0 - .04, y1 + .04); T.linha([(x0 - .06, y), (.75, y + g.normal(0, .006)), (1.05, y + g.normal(0, .008))], g.uniform(.001, .004), ('#4a3018', '#a5805a', '#5e4026')[k % 3], .5, alfa=.8)
    x0, x1, y0, y1 = TALO; T.forma(caixa(x0 - .05, y0 - .06, 1.1, y1 + .05), '#8a9a4c', .002, .0, .01); [T.linha([(x0 - .06, y), (1.05, y + .004)], .005, ('#6b7d38', '#b4bd70')[k % 2], .2, alfa=.6) for k, y in enumerate(np.linspace(y0 - .04, y1 + .04, 9))]
    if CRU: return cru(T, 'videira')
    F = T.folha(corte=.0010, vario=.08); return F.assa(raios=(.003, .01, .03))


def _une(L):
    n = 0; V, N, U, F = [], [], [], []
    for v, m, t, f in L: V.append(v); N.append(m); U.append(t); F.append(np.asarray(f) + n); n += len(v)
    V, N, U, F = np.vstack(V), np.vstack(N), np.vstack(U), np.vstack(F); c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); k = (c * N[F].sum(1)).sum(1) < 0; F[k] = F[k][:, ::-1]; return V, N, U, F


def _folha(p, frente, r, i, longe=False, g=None):
    """A leaf in the round hung by its stalk at p, its face to `frente` [a turn about the upright, how far it looks down]: creased along the ribs, the lobes let fall."""
    C, tp = contorno2(i); n = len(C); lob = 14; k = [0, 3, 7, 11] if not longe else [0, 7]; idx = [a * lob + b for a in range(n // lob) for b in k]; Q = C[idx]; m = len(Q); g = g or np.random.default_rng(0); d = np.hypot(*Q.T); ponta = np.array([b == 7 for a in range(n // lob) for b in k]); z = -.30 * d ** 2 + np.where(ponta, .06, -.05) + g.normal(0, .03, m)
    P = np.vstack([[0, 0, .02], np.stack([Q[:, 0], Q[:, 1], z], 1)]); P[:, 1] *= -1; N = np.vstack([[0, 0, 1], np.stack([Q[:, 0] * .55, -Q[:, 1] * .45, np.ones(m)], 1)]); N /= np.linalg.norm(N, axis=1)[:, None]
    giro, baixa = frente; R1 = np.array([[1, 0, 0], [0, cos(baixa), -sin(baixa)], [0, sin(baixa), cos(baixa)]]); R2 = np.array([[cos(giro), 0, sin(giro)], [0, 1, 0], [-sin(giro), 0, cos(giro)]]); M = (R2 @ R1).T
    x, y, _, e = FOLHA2[i]; T_ = np.vstack([[x, y], np.stack([x + Q[:, 0] * e * .97, y + Q[:, 1] * e * .97], 1)]); return (P * r) @ M + p, N @ M, T_, [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)]


def _vara(pts, r0, r1, faixa, lados=5):
    pts = np.asarray(pts, float); n = len(pts); d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; a = np.cross(d, [.31, .2, .93]); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(d, a); V, N, U = [], [], []; x0, x1, y0, y1 = faixa
    for i in range(n):
        r = r0 + (r1 - r0) * i / (n - 1)
        for j in range(lados): t = 2 * pi * j / lados; o = a[i] * cos(t) + b[i] * sin(t); V.append(pts[i] + o * r); N.append(o); U.append((x0 + (x1 - x0) * i / (n - 1), y0 + (y1 - y0) * abs(j / lados * 2 - 1)))
    return np.array(V), np.array(N), np.array(U), [f for i in range(n - 1) for j in range(lados) for f in ((i * lados + j, i * lados + (j + 1) % lados, (i + 1) * lados + j), (i * lados + (j + 1) % lados, (i + 1) * lados + (j + 1) % lados, (i + 1) * lados + j))]


F_ = (1 + 5 ** .5) / 2; ICO = np.array([(-1, F_, 0), (1, F_, 0), (-1, -F_, 0), (1, -F_, 0), (0, -1, F_), (0, 1, F_), (0, -1, -F_), (0, 1, -F_), (F_, 0, -1), (F_, 0, 1), (-F_, 0, -1), (-F_, 0, 1)]); ICO /= np.linalg.norm(ICO[0])
TRI = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])


def cacho3(seed, comp=.31, gordo=.078, ala=.05, r=.0190, m=64):
    """A heavy bunch, a hand and a half long: shouldered, a wing to one side, a point below. Of each grape only what looks outward is kept. y = 0 is where the stalk leaves the cane."""
    g = np.random.default_rng(seed); B = []
    largo = lambda t: gordo * min(1, .50 + t * 3.2) * (1 - max(0, t - .20) / .80) ** .60 + .003
    for _ in range(16000):
        t = g.uniform(0, 1) ** 1.1; R = largo(t); a = g.uniform(0, 2 * pi); q = g.uniform(.94, 1.0); asa = ala * max(0, 1 - t / .30) * (1 if cos(a) > 0 else .2); p = np.array([R * q * cos(a) + asa, -.085 - comp * t, R * q * sin(a)]); s = r * g.uniform(.86, 1.12)
        if all(np.sum((p - b) ** 2) > (1.62 * r) ** 2 for b, _, _ in B): B.append((p, s, t))
        if len(B) >= m: break
    out = []
    for i, (p, s, t) in enumerate(B):
        fora = np.array([p[0] - ala * max(0, 1 - t / .30) * .5, 0, p[2]]); fora = fora / max(np.linalg.norm(fora), 1e-6); fora = fora + [0, .35 - 1.2 * max(0, t - .7) + (.5 if t < .12 else 0), 0]; fora /= np.linalg.norm(fora)
        a = g.uniform(0, 2 * pi); c, w = cos(a), sin(a); E = ICO @ np.array([[c, 0, -w], [0, 1, 0], [w, 0, c]]); mn = E[TRI].mean(1) @ fora; F = TRI[mn > -.02]; u, inv = np.unique(F, return_inverse=True); E = E[u]; lado = np.cross([0, 1, 0], fora); lado /= np.linalg.norm(lado); x, y, k = BAGO[int(g.integers(8))]
        T_ = np.stack([x + E @ lado * k * .95, y + E[:, 1] * k * .95], 1); N = E * .8 + fora * .32; N /= np.linalg.norm(N, axis=1)[:, None]; out.append((E * s + p, N, T_, inv.reshape(-1, 3)))
    # from afar: one dark drop
    S = [(0, .35), (.08, .92), (.24, 1.), (.55, .78), (.85, .46), (1., .03)]; V, N, T_ = [], [], []; x, y, k = BAGO[0]
    for t, q in S:
        for j in range(8): a = j * pi / 4; V.append((gordo * 1.16 * q * cos(a) + ala * max(0, 1 - t / .3) * (.6 + .4 * cos(a)), -.070 - (comp + .03) * t, gordo * 1.16 * q * sin(a))); N.append((cos(a), .35 - .5 * t, sin(a))); T_.append((x + (abs(j / 4 - 1) - .5) * k, y + (.5 - t) * k * 1.4))
    N = np.array(N); N /= np.linalg.norm(N, axis=1)[:, None]; gota = (np.array(V), N, np.array(T_), [f for i in range(5) for j in range(8) for f in ((i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + j), (i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j))])
    talo = _vara([(0, .015, 0), (.004, -.04, 0), (0, -.10, .002)], .0050, .0034, TALO, 4); fo = lambda longe: [_folha(np.array([.030 * sin(a), -.010 - .014 * k, .030 * cos(a)]), (a, -b), s, k % 2, longe, np.random.default_rng(seed * 9 + k)) for k, (a, b, s) in enumerate(((.5, .85, .125), (2.7, 1.05, .108), (4.6, .70, .098))[:2 if longe else 3])]
    print('  %d bagos' % len(B)); return _une(out + [talo] + fo(False)), _une([gota] + fo(True))


def ramo(seed, comp, n, vao):
    """A shoot that springs from the pole, bows and hangs `comp` down: `n` leaves turn and turn about on their stalks, the small ones last, a tendril. y = 0 on the pole."""
    g = np.random.default_rng(seed); t = np.linspace(0, 1, 9); C = np.stack([vao * np.sin(t * pi * .62) + .030 * np.sin(t * 7), .03 * np.sin(t * pi) - comp * t ** 1.35, .035 * np.sin(t * 4.2 + seed)], 1); at = lambda s: np.array([np.interp(s, t, C[:, j]) for j in range(3)])
    P = [_vara(C, .0075, .0030, CASCA, 4)]; L = [_vara(C[::4], .0080, .0040, CASCA, 3)]
    for k in range(n):
        s = (k + .4) / n; p = at(s); a = k * 2.55 + g.normal(0, .3); r = (.118 - .052 * s) * g.uniform(.90, 1.12); q = p + np.array([sin(a), -.25, cos(a)]) * r * .62; b = -g.uniform(.25, .95)
        P.append(_vara([p, (p + q) / 2 + [0, .008, 0], q], .0026, .0018, TALO, 3)); P.append(_folha(q, (a, b), r, int(g.random() < .28), False, g))
        if k % 2 == 0: L.append(_folha(q, (a, b), r * 1.12, int(k % 6 == 4), True, np.random.default_rng(k)))
    for s, l in ((.55, .11), (.93, .09)):   # (the tendrils: out, and round upon themselves)
        p = at(s); q = np.linspace(0, 1, 13); an = q ** 1.8 * 9.5; P.append(_vara(np.stack([p[0] + np.cumsum(np.cos(an) * (1 - .75 * q)) * l / 6, p[1] - np.cumsum(np.sin(an) * (1 - .75 * q)) * l / 6 - q * .02, p[2] + q * .03], 1), .0020, .0010, TALO, 3))
    return _une(P), _une(L)


MODELOS = {'cacho': lambda: cacho3(3), 'cacho-2': lambda: cacho3(8, .25, .070, -.055, .0188, 54), 'ramo': lambda: ramo(2, .46, 9, .24), 'ramo-2': lambda: ramo(6, .92, 14, .16)}


# ------------------------------ the orchard ------------------------------
def palmeira(L, seed=1, tam=1., nova=False):
    """A date palm a unit high: the trunk in its scales, sixteen fronds that spring and bow, the dates in their two heavy hanks."""
    g = np.random.default_rng(seed); ln = (.0055, RUBRO); x = lambda y: .030 * sin(y * 2.6 + seed); H = .62
    yy = np.linspace(0, H, 9); f = np.vstack([np.stack([[x(y) - .034 + .010 * y - (.014 if y == 0 else 0) for y in yy], yy], 1), np.stack([[x(y) + .034 - .010 * y + (.014 if y == 0 else 0) for y in yy], yy], 1)[::-1]]); L.forma(f, ('#b98a52', '#8a5c34', (-.03, .3), (.04, .3)), .006, .006, .03, linha=ln)
    with L.dentro(f):
        for i in range(17): y = .018 + i * .037; L.linha(ab([(x(y) - .045, y + .016), (x(y), y - .010), (x(y) + .045, y + .016)], 5), .0050, '#5e3a20', .5); L.linha(ab([(x(y) - .040, y + .022), (x(y), y - .003), (x(y) + .040, y + .022)], 5), .0030, '#dcb680', alfa=.8)
    c = (x(H), H); A = np.radians([-136, 136, -116, 116, -96, 96, -78, 78, -60, 60, -43, 43, -27, 27, -11, 12])
    def fronde(a, R, z, k):
        s = sin(a); q = np.linspace(0, 1, 12); X = c[0] + s * R * q; Y = c[1] + cos(a) * R * q * .95 - .23 * abs(s) ** .8 * q ** 2.4 + (.05 if abs(s) > .8 else 0) * np.sin(q * pi); b = np.stack([X, Y], 1); d = np.gradient(b, axis=0); d /= np.hypot(*d.T)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); w = .036 * np.sin(np.clip(q * .98 + .06, 0, 1) * pi) ** .6
        pol = np.vstack([b + nn * w[:, None], (b - nn * w[:, None])[::-1]]); C = (('#6f9a4c', '#35653c'), ('#87a956', '#4a7a42'), ('#5c8c4c', '#2c5a3c'))[k % 3]; [L.linha([p, p + n_ * e * .058 * sin(pi * min(1, i * .9 + .12)) ** .5 + dd * .050], [.0085, .0014], C[(j + (e > 0)) % 2], .35) for j in range(30) for i in [.06 + .94 * j / 30] for p, dd in [(np.array([np.interp(i, q, b[:, m]) for m in (0, 1)]), np.array([np.interp(i, q, d[:, m]) for m in (0, 1)]))] for n_ in [np.array([-dd[1], dd[0]])] for e in (-1, 1)]
        L.forma(pol, (C[0], C[1], tuple(b[2]), tuple(b[-1])), z, .003, .02)
        with L.dentro(pol):
            for j in range(26): i = .05 + .95 * j / 26; p = np.array([np.interp(i, q, b[:, m]) for m in (0, 1)]); dd = np.array([np.interp(i, q, d[:, m]) for m in (0, 1)]); n_ = np.array([-dd[1], dd[0]]); [L.linha([p, p + n_ * e * .08 + dd * .045], [.0042, .0020], '#22452e', .3, alfa=.85) for e in (-1, 1)]; [L.linha([p + dd * .008, p + n_ * e * .07 + dd * .052], [.0024, .0012], '#c9d488', alfa=.55) for e in (-1, 1)]
        L.linha(b, [.0085, .0060, .0020], '#c4b868', .3)
    for k, a in enumerate(A[:6]): fronde(a + g.normal(0, .03), .36, .007 + k * .0004, k)
    for s in (-1, 1):       # (the dates)
        o = (c[0] + s * .078, c[1] - .055); L.linha(ab([c, (c[0] + s * .05, c[1] + .012), o]), .007, '#d9a441', .4)
        for i in range(26): q = g.normal(0, 1, 2); L.forma(bola(o[0] + q[0] * .020, o[1] - .035 + q[1] * .026, .0088, .0125, g.normal(0, .3), n=12), ('#a8482c', '#c0703a', '#8a3324')[i % 3], .011, .002, .006, linha=(.0026, RUBRO))
    for k, a in enumerate(A[6:]): fronde(a + g.normal(0, .03), .35 - .02 * (k > 7), .013 + k * .0004, k + 1)


def fruteira(L, seed=1, fruta='#b5432c', folhas=('#5c8c4c', '#7fa254', '#3f7244'), copa=.27, coroa=True):
    """A garden tree a unit high, its crown one round of leaves in rows, its fruit among them: the pomegranate with its little crown, the fig without."""
    g = np.random.default_rng(seed); ln = (.0055, RUBRO); y0 = .66
    L.forma(cv([(-.045, 0), (-.022, .08), (-.026, .24), (-.018, .40), (-.09, .56), (-.06, .58), (.0, .46), (.07, .60), (.10, .57), (.022, .38), (.026, .22), (.024, .08), (.050, 0)], 6), ('#a97a48', '#7a4e2c', (-.02, .2), (.03, .2)), .005, .006, .03, linha=ln); [L.linha(ab([(d, .03), (d * .6, .2), (d * .9, .36)]), .0028, '#5a3820', .4, alfa=.8) for d in (-.014, .002, .014)]
    c = cv([(copa * (1 + .06 * sin(5 * t + seed)) * cos(t), y0 + copa * 1.05 * (1 + .05 * cos(4 * t)) * sin(t)) for t in np.arange(12) * 2 * pi / 12], 5); L.forma(c, ('#4f7d44', '#2e5a3a', (-.08, y0 + .1), copa * 1.5), .006, .010, .08, linha=(.0050, '#22382a'))
    P = []
    for _ in range(4000):
        a, q = g.uniform(0, 2 * pi), copa * g.uniform(0, 1.02) ** .5; p = (cos(a) * q, sin(a) * q * 1.05)
        if all(hypot(p[0] - u[0], p[1] - u[1]) > .042 for u in P): P.append(p)
    P.sort(key=lambda p: -p[1])
    for i, p in enumerate(P): a = atan2(p[0], p[1] + .12) * -1 + g.normal(0, .35); q = L.em(p[0], y0 + p[1], .062, a); k = folhas[int(g.integers(3))]; q.forma(cv([(0, -.45), (.30, .0), (.0, .80), (-.30, .0)], 5), (mix(k, '#e2e0a0', .22), mix(k, '#1f3a2a', .18), (-.2, .3), (.3, -.1)), .010 + i * .00002, .0022, .010, linha=(.055, '#22382a')); q.linha([(0, -.4), (0, .6)], [.07, .03], '#cfd894', .3, alfa=.8)
    m = [p for i, p in enumerate(P) if i % 7 == 3 and hypot(*p) < copa * .92]
    for p in m:
        q = L.em(p[0], y0 + p[1], .036, g.normal(0, .25))
        if coroa: q.forma([(-.32, -.8), (-.45, -1.42), (-.16, -1.12), (0, -1.46), (.16, -1.12), (.45, -1.42), (.32, -.8)], mix(fruta, '#5a1c14', .3), .014, .002, .005, linha=(.11, RUBRO))
        q.forma(bola(0, 0, 1.0, .98), (mix(fruta, '#ffdca0', .35), mix(fruta, '#5a1c14', .22), (-.3, .35), 1.5), .015, .005, .02, linha=(.12, RUBRO))


def pomar(P):
    """4.0 × 2.0, and it runs on: the canal with its lotus, the palms and the pomegranates along it, and what lives there. The air is wide between them."""
    w, h = 4.0, 2.0; T = Tela(w, h, 1024, 512, '#d8dcc4', 2, True, False, 55, .78); g = np.random.default_rng(12); AG = .30
    T.mancha(caixa(-1, AG, 9, h), ('#e6dcb8', '#c2d3cc', (0, AG), (0, h * .8))); T.forma(caixa(-1, -.1, 9, AG), ('#2a6c84', '#4f9a9c', (0, 0), (0, AG)), -.001, .001, .01, tom=0); ziguezague(T, 0, w, .05, AG - .03, .062, .111, .013, .0065, '#1b4160', 3, .75)
    T.forma(caixa(-1, AG - .012, 9, AG + .050), '#7d5a34', .004, .004, .012, tom=0, linha=(.005, RUBRO)); T.linha([(-1, AG + .030), (9, AG + .030)], .010, '#b98f52')
    for i in range(46): x = i * w / 46 + g.uniform(-.03, .03); [T.linha(ab([(x + d * .3, AG + .045), (x + d * .7, AG + .09), (x + d, AG + .12 + g.uniform(0, .05))]), [.008, .006, .001], ('#4f7a45', '#7fa254', '#3a6b45')[(i + k) % 3], .2) for k, d in enumerate((-.03, .004, .035))]
    for x, y, k, c in ((.42, .10, .085, 'azul'), (1.30, .12, .080, 'branco'), (2.18, .09, .085, 'azul'), (3.10, .12, .08, 'rosa'), (3.72, .10, .075, 'azul')): L = T.em(x, y, k); L.z0 = .004; L.forma(cv([(-1.9, -.25), (-.9, -.05), (0, -.12), (-.4, -.45), (-1.3, -.5)], 5), '#4f8a56', .002, .002, .01, linha=(.05, '#22382a')); lotus(L, c, 9, .92, False)
    B = lambda x, k: T.em(x, AG + .040, k)
    palmeira(B(.50, 1.62), 1); fruteira(B(1.36, 1.22), 2); palmeira(B(2.24, 1.46), 4); fruteira(B(3.18, 1.28), 5, '#7a4a78', ('#6f9a4c', '#8fb25c', '#4c7d48'), .29, False)
    for x, k, s in ((.95, .42, 7), (1.82, .36, 8), (2.72, .44, 9), (3.70, .40, 3)): q = B(x, k); q.z0 = -.001; [papiro(T, x + d * k * .5, AG + .03, AG + k * e, .075, d * .05, seed=s + i) for i, (d, e) in enumerate(((-.3, .85), (.0, 1.15), (.34, .95)))]
    L = T.em(1.80, 1.66, .24); L.z0 = .012; voa(L, 'arrabio', 'sobe'); L = T.em(2.78, 1.80, .19, 0, True); L.z0 = .012; voa(L, 'arrabio', 'sobe'); L = T.em(.95, .358, .30); L.z0 = .014; pousa(L, 'ganso', 'anda'); L = T.em(2.80, .352, .26, 0, True); L.z0 = .014; pousa(L, 'ganso', 'anda')
    L = T.em(1.02, 1.62, .075, .5); L.z0 = .012; borboleta(L); L = T.em(3.72, 1.45, .070, -.4); L.z0 = .012; borboleta(L, '#4d74a8', '#e6c27a')
    if CRU: return cru(T, 'pomar')
    T.niv = [v * 1.5 for v in T.niv]; F = T.folha(corte=.0012, vario=.08); return cp.eg._sai(P, 'pomar', tempo(F, .14, .02, .05, '#d6caa6', .32, .10), w, h)


# ------------------------------ the family ------------------------------
def tabuleiro(L):
    """The game box on its stand: thirty squares along its side, a drawer, the pieces — spools and cones — in mid-play upon it."""
    ln = (.0055, RUBRO); L.forma(une(caixa(-.150, .0, -.118, .285), caixa(.118, .0, .150, .285), caixa(-.150, .055, .150, .078)), '#5a3420', .006, .004, .01, linha=ln); L.forma(caixa(-.215, .285, .215, .375), '#7a4a2a', .010, .004, .01, linha=ln)
    for i in range(10):
        for j in range(2): L.forma(caixa(-.198 + i * .040, .297 + j * .034, -.166 + i * .040, .325 + j * .034), ('#e8dcc0', '#3f6f9a', '#e8dcc0', '#a4452c')[(i + j * 2) % 4], .0105, .001, .004, linha=(.0030, RUBRO))
    for i, (x, c) in enumerate(((-.165, 0), (-.115, 1), (-.045, 0), (.005, 1), (.055, 1), (.150, 0))): k = ('#efe6d0', '#2f6f8e')[c]; L.forma([(x - .013, .375), (x + .013, .375), (x + (.004 if c else .010), .408), (x + .010, .424), (x - .010, .424), (x - (.004 if c else .010), .408)] if not c else [(x - .015, .375), (x + .015, .375), (x + .004, .418), (x - .004, .418)], k, .012, .003, .006, linha=(.0035, RUBRO))


def jogo(P):
    """2.4 × 1.5: he has just moved, she leans to answer; behind her chair the boy and the goose; under his, the cat. A trellis of vine over them."""
    w, h = 2.4, 1.5; T = Tela(w, h, 1024, 512, '#cfd3bd', 2, False, False, 66, .78); T.pena = .30; g = np.random.default_rng(66)
    T.mancha(caixa(0, 0, w, h), ('#bfcab6', '#d8dac4', (0, .1), (0, 1.3))); T.forma(caixa(-.1, -.1, w + .1, .072), '#7d3324', .010, .003, .010, tom=0); T.forma(caixa(-.1, .072, w + .1, .085), '#eadfc5', .009, .002, .005, tom=0); T.linha([(-.1, .030), (w + .1, .030)], .006, OCRE2)
    X = np.linspace(-.1, w + .1, 90); b = np.stack([X, 1.34 + .030 * np.sin(X * 5.2)], 1); T.forma(mo.fita(b, .018, (0, 0)), '#8a6a3a', .006, .006, .008, linha=(.0040, RUBRO))
    for i in range(17):
        x = .07 + i * .142; y = float(np.interp(x, X, b[:, 1])); q = np.random.default_rng(700 + i); s = 1 if i % 2 else -1
        if i % 4 == 2: L = T.em(x, y - .012, .165, g.normal(0, .06)); L.z0 = .006; cp.cacho(L, q, cp.UVA if i % 8 == 2 else cp.UVA2, 1., .36, .008, .105)
        else: L = T.em(x + s * .010, y + (.010 if i % 2 else -.010), g.uniform(.075, .095), s * .5 if i % 2 else pi - s * .5); L.z0 = .010; folha_videira(L, q, *VERDES[int(g.integers(5))], linha=.045, z=.003)
    for x in (.012, w - .012): T.forma(caixa(x - .012, .085, x + .012, h + .1), '#7d3324', .010, .002, .006, tom=0)
    E = lambda x, k=1.22, v=False: T.em(x, .085, k, 0, v)
    sentada(E(.80, 1.22), False, ((.405, .500), (.215, .420)), ('punho', 'aberta'), (-.55, -.1), (-1, -1), (1, 1), (None, None), None, TURQ, VERM, trelica=False, antes=lambda L: gato_sentado(L.em(.045, .002, .215)))
    sentada(E(1.86, 1.20, True), True, ((.390, .545), (.225, .440)), ('oferta', 'aberta'), (.05, -.1), (-1, -1), (1, 1), (None, None), 'azul', VERM, '#2f6f8e', robe=ACAFRAO, tomba=-.05)
    tabuleiro(E(1.335, 1.18))
    # the boy, half their height, a reed in her hand, and the goose that follows it
    de_pe(E(.235, .70), False, ((.250, .640), (.130, .505)), ('punho', 'aberta'), (.7, -.4), (-1, -1), (1, 1), (lambda q, G: flor_na_mao(q, G, .17, .9, 'rosa', .20, .03), None), None, VERM, .05)
    L = T.em(2.22, .088, .27, 0, True); L.z0 = .010; pousa(L, 'ganso', 'anda')
    if CRU: return cru(T, 'jogo')
    T.niv = [v * 1.6 for v in T.niv]; F = T.folha(corte=.0012, vario=.07); return cp.eg._sai(P, 'jogo', tempo(F, .12, .018, .05, '#d6caa6', .35), w, h)


# ------------------------------ the two who watch ------------------------------
def chacal(L):
    """He lies and does not sleep: a unit long, his chest at the right. Lean, the flank hollow under the ribs, tall ears, a long muzzle, the tail hanging down the chest's side."""
    ln = (.0085, '#0c0a0c'); C, S = '#3b3a48', '#16141c'
    T_ = ab([(-.43, .19), (-.50, .12), (-.515, -.02), (-.50, -.16), (-.505, -.27)], 8); L.forma(mo.fita(T_, [.034, .046, .070, .066, .020], (0, 1)), (C, S, (-.53, 0), (-.46, 0)), .006, .010, .03, linha=ln); [L.linha(T_ + [d, 0], [.003, .006, .002], '#6d7088', .3, alfa=.6) for d in (-.012, .010)]
    L.forma(cv([(.10, .055), (.30, .060), (.46, .058), (.545, .052), (.555, .020), (.52, .002), (.30, .0), (.08, .0)], 6), (mix(C, S, .4), S, (.2, .06), (.2, 0)), .006, .008, .02, linha=ln)      # (the far foreleg)
    corpo = cv([(-.46, .02), (-.475, .12), (-.43, .215), (-.33, .262), (-.20, .245), (-.05, .232), (.06, .262), (.14, .345), (.195, .455), (.262, .530), (.335, .470), (.325, .360), (.315, .230), (.285, .110), (.22, .035), (.05, .055), (-.08, .070), (-.18, .045), (-.30, .010)], 7); L.forma(corpo, (C, S, (-.05, .30), (.0, .02)), .010, .026, .10, linha=ln)
    with L.dentro(corpo):
        for i in range(6): x = -.045 + i * .042; L.linha(ab([(x + .035, .215 + i * .008), (x + .010, .150), (x + .030, .085)]), [.002, .009, .002], '#5d6078', .5, alfa=.55)
        L.linha(ab([(.10, .285), (.165, .21), (.20, .10)]), [.003, .012, .003], '#6d7088', .4, alfa=.6); L.linha(ab([(-.44, .16), (-.36, .235), (-.24, .225)]), [.003, .012, .003], '#787c94', alfa=.6); L.linha(ab([(.215, .47), (.245, .40), (.245, .30)]), [.002, .010, .002], '#6d7088', alfa=.5)
    # the haunch, its long foot; the near foreleg laid along the lid
    L.forma(cv([(-.44, .10), (-.40, .195), (-.29, .215), (-.19, .155), (-.17, .080), (-.23, .038), (-.10, .034), (-.02, .030), (-.005, .008), (-.05, .0), (-.30, .0), (-.42, .02)], 7), (mix(C, '#8a8ea8', .12), S, (-.30, .19), (-.25, .01)), .018, .018, .05, linha=ln); L.linha(ab([(-.40, .15), (-.32, .185), (-.23, .150)]), [.003, .010, .003], '#787c94', alfa=.6)
    L.forma(cv([(.205, .165), (.285, .150), (.315, .095), (.42, .070), (.56, .066), (.605, .048), (.612, .018), (.58, .0), (.36, .0), (.22, .010), (.175, .080)], 7), (mix(C, '#8a8ea8', .12), S, (.35, .10), (.35, 0)), .020, .014, .035, linha=ln); [L.linha(ab([(.560 + i * .018, .010), (.566 + i * .018, .030), (.556 + i * .018, .046)]), .005, '#0c0a0c', .7) for i in range(3)]
    # the ears, the head: the brow's break, the muzzle long and fine, the mouth's line
    L.forma(cv([(.222, .575), (.205, .70), (.232, .800), (.275, .720), (.292, .600)], 6), (mix(C, S, .4), S, (.2, .7), (.3, .6)), .014, .008, .02, linha=ln)
    cb = cv([(.190, .520), (.205, .600), (.262, .640), (.330, .622), (.372, .585), (.470, .545), (.538, .520), (.552, .492), (.530, .470), (.440, .462), (.365, .452), (.300, .440), (.235, .450)], 7); L.forma(cb, (mix(C, '#8a8ea8', .10), S, (.28, .63), (.34, .45)), .022, .020, .05, linha=ln)
    L.forma(cv([(.262, .600), (.255, .720), (.292, .835), (.340, .740), (.345, .615)], 6), (C, S, (.26, .7), (.35, .7)), .026, .010, .025, linha=ln); L.forma(cv([(.283, .625), (.280, .710), (.297, .780), (.318, .715), (.322, .630)], 5), '#8a4a3c', .024, .002, .01, linha=(.004, '#0c0a0c'))
    L.linha(ab([(.548, .488), (.47, .488), (.395, .478), (.355, .492)]), [.004, .007, .004], '#0c0a0c', .8); L.mancha(bola(.541, .512, .013, .010), '#0a080a'); L.linha(ab([(.355, .565), (.43, .540), (.51, .518)]), [.002, .008, .002], '#787c94', alfa=.6); [L.mancha(bola(.47 + i * .018, .500, .0030), '#0c0a0c') for i in range(3)]
    _olho(L, .345, .572, .024, '#d9a441', '#efe3c4')
    # the ribbon about his neck, its ends down the breast
    b = ab([(.175, .485), (.235, .420), (.335, .405)], 7); L.linha(b, .046, '#0c0a0c'); L.linha(b, .034, '#a4452c'); L.linha(b + [0, .009], .006, '#d9886a', alfa=.8); L.forma(cv([(.315, .41), (.345, .40), (.372, .30), (.350, .19), (.322, .20), (.332, .30)], 6), ('#b5523a', '#7d2f20', (.32, .3), (.37, .3)), .024, .005, .012, linha=(.006, '#0c0a0c'))


def chacais(P):
    """2.0 × 1.0: on the lid of the house's own chest, face to face over the seal — between them the sun in its boat of wings. Night behind."""
    w, h = 2.0, 1.0; T = Tela(w, h, 1024, 512, '#24406e', 2, False, False, 71, .72); g = np.random.default_rng(71)
    T.mancha(caixa(0, 0, w, h), ('#1c3158', '#2f5488', (0, h), (0, .3)))
    for i in range(38):
        x, y = g.uniform(.05, w - .05), g.uniform(.40, h - .07); r = g.uniform(.012, .020); T.linha([(x, y), (x, y)], .001, '#e3c675'); [T.linha([(x, y), (x + cos(a) * r, y + sin(a) * r)], [.0060, .0010], '#e3c675', .3) for a in np.arange(5) * 2 * pi / 5 + pi / 2]
    # the chest: a cavetto of painted leaves, its side in doors and columns
    T.forma(caixa(.10, -.05, w - .10, .235), '#efe0b8', .006, .006, .012, linha=(.006, LN)); [T.forma(caixa(.115 + i * .0885, .030, .115 + i * .0885 + .074, .175), ('#2f6f8e', '#efe6d0', '#a4452c', '#efe6d0', '#3f7d4e', '#efe6d0')[i % 6], .008, .003, .008, linha=(.0045, LN)) for i in range(20)]; [T.forma(caixa(.115 + i * .0885 + .022, .040, .115 + i * .0885 + .052, .150), ('#d9a441', '#a4452c', '#e8dcc0', '#2f6f8e')[i % 4], .009, -.002, .006, linha=(.0035, LN)) for i in range(20)]
    T.forma(caixa(.07, .235, w - .07, .262), '#d9a441', .012, .006, .012, linha=(.005, LN)); T.forma([(.075, .262), (.066, .285), (.030, .318), (w - .030, .318), (w - .066, .285), (w - .075, .262)], '#efe0b8', .012, .008, .02, linha=(.005, LN))
    for i in range(46): x = .072 + i * (w - .144) / 45.; T.forma(cv([(x - .015, .266), (x + .015, .266), (x + .017, .296), (x, .312), (x - .017, .296)], 4), ('#2f6f8e', '#a4452c', '#3f7d4e')[i % 3], .015, .003, .008, linha=(.0032, LN))
    T.forma(caixa(.02, .316, w - .02, .345), '#c08a42', .020, .005, .010, linha=(.005, LN)); T.linha([(.03, .337), (w - .03, .337)], .004, '#f0d79a')
    # between them: the sun on a lotus, its rays ending in buds
    c = (1., .665); [T.linha([(c[0] + cos(a) * .125, c[1] + sin(a) * .125), (c[0] + cos(a) * .200, c[1] + sin(a) * .200)], [.011, .004], '#e3b85c', .4) for a in np.linspace(.12, pi - .12, 13)]; [T.forma(bola(c[0] + cos(a) * .215, c[1] + sin(a) * .215, .012, .017, a - pi / 2, n=12), '#a4452c', .006, .003, .006, linha=(.0035, LN)) for a in np.linspace(.12, pi - .12, 13)]
    T.linha([(1., .345), (1., .50)], .020, LN); T.linha([(1., .345), (1., .50)], .012, '#3f7a45', .4); L = T.em(1., .465, .145); L.z0 = .008; lotus(L, 'azul', 11, .92, True); T.forma(bola(*c, .108), ('#d9694a', '#9a3222', (c[0] - .03, c[1] + .04), .16), .014, .016, .05, linha=(.006, LN)); T.linha(np.stack([c[0] + np.cos(np.linspace(0, 2 * pi, 40)) * .092, c[1] + np.sin(np.linspace(0, 2 * pi, 40)) * .092], 1), .005, '#e3b85c', .4)
    L = T.em(.470, .345, .66); L.z0 = .010; chacal(L); L = T.em(w - .470, .345, .66, 0, True); L.z0 = .010; chacal(L)
    if CRU: return cru(T, 'chacais')
    T.niv = [v * 1.7 for v in T.niv]; T.red = [v * 1.6 for v in T.red]; F = T.folha(corte=.0014, vario=.08); return cp.eg._sai(P, 'chacais', tempo(F, .12, .02, .05, '#d6caa6', .30, .10), w, h)


# ------------------------------ what is woven ------------------------------
def _fios(F, w, h, nx, ny, fundo=.0011):
    """Rushes laid across, ny of them, bound by nx threads: over one, under the next. → their round, for the relief and the shade."""
    Y, X = np.mgrid[0:F.ny, 0:F.nx].astype(np.float32); y, x = (Y + .5) / F.ny * ny, (X + .5) / F.nx * nx; par = np.where(y.astype(int) % 2 == 0, 0, .5); c = np.abs(np.sin(pi * y)) ** .6; s = np.sin(2 * pi * (x / 2 + par)); return c * (.72 + .28 * np.abs(s) ** .5), s


def esteira_junco(P):
    """1.2 × 1.2, and it closes both ways: undyed rush, a band of open lotus and buds between stripes, the plain between; colours that have seen the sun, no two rushes dyed alike."""
    w = 1.2; T = Tela(w, w, 512, 512, '#d9c490', 2, True, True, 31, .86); AZ, VM, VD, OC, CT = '#4c6b86', '#9a5540', '#6f8558', '#c99a52', '#6b4a30'
    for y, e, c in ((.055, .022, CT), (.080, .014, OC), (.105, .030, VM), (.140, .010, OC), (.460, .010, OC), (.495, .030, AZ), (.520, .014, OC), (.545, .022, CT), (.70, .008, VD), (.725, .008, VM), (.85, .012, AZ), (.872, .006, OC), (.894, .012, AZ), (1.02, .008, VM), (1.045, .008, VD)): T.forma(caixa(-1, y - e / 2, 3, y + e / 2), c, .0004, 0, .004, tom=0)
    for i in range(6):
        x = .1 + i * .2; T.linha(ab([(x - .1, .215), (x - .05, .172), (x, .160), (x + .05, .172), (x + .1, .215)]), .011, VD); L = T.em(x, .205, .20 if i % 2 == 0 else .15)
        if i % 2 == 0: [L.forma(cv([(0, 0), (.16 * cos(a) + .55 * sin(a), .55 * cos(a) - .16 * sin(a)), (sin(a), cos(a)), (-.16 * cos(a) + .55 * sin(a), .55 * cos(a) + .16 * sin(a))], 5), (AZ, OC, VM, OC, AZ)[k], .0006, 0, .004, linha=(.045, CT)) for k, a in ((0, -.95), (4, .95), (1, -.5), (3, .5), (2, 0))]
        else: L.linha([(0, -.3), (0, .5)], .07, VD); L.forma(cv([(0, .30), (.24, .70), (0, 1.35), (-.24, .70)], 6), VM, .0006, 0, .004, linha=(.06, CT))
    if CRU: return cru(T, 'esteira-junco')
    F = T.folha(corte=0, vario=.10); n = 168; a, s = _fios(F, w, w, 60, n); g = np.random.default_rng(6); q = g.normal(0, 1, (n, 3)); lin_ = np.minimum((np.arange(F.ny) + .5) / F.ny * n, n - 1).astype(int); tom = (1 + q[lin_, 0] * .085)[:, None]; quente = q[lin_, 1][:, None] * .03
    F.c = F.c * (tom * (.62 + .42 * a) * (1 + .05 * s))[..., None] * np.stack([1 + quente, np.ones_like(quente), 1 - quente * 1.5], -1); F.z = F.z + .0021 * a + .0004 * s; F.c = np.clip(F.c, 0, .8); return cp.eg._ladrilho(P, 'esteira-junco', tempo(F, 0, .05, .05, '#c9b98e', .25), (w, w))


def manta(P):
    """1.2 × 1.2: wool as the ewe gave it, a slant twill, nubs in the yarn; along the foot of the picture its coloured end — madder, indigo, weld, a chain of small lozenges (v below .36)."""
    w = 1.2; T = Tela(w, w, 512, 512, '#e4d2ab', 2, True, True, 33, .92); AZ, VM, OC, CT = '#3f5f86', '#a34a35', '#c9963f', '#5a3526'
    for y, e, c in ((.030, .030, VM), (.060, .010, OC), (.085, .022, AZ), (.112, .008, OC), (.250, .008, OC), (.277, .022, AZ), (.302, .010, OC), (.332, .030, VM), (.392, .010, AZ), (.412, .006, VM)): T.forma(caixa(-1, y - e / 2, 3, y + e / 2), c, .0006, 0, .004, tom=0)
    for i in range(12): x = .05 + i * .1; T.forma([(x - .044, .181), (x, .235), (x + .044, .181), (x, .127)], (VM, AZ)[i % 2], .0006, 0, .004, linha=(.006, CT)); T.forma([(x - .018, .181), (x, .203), (x + .018, .181), (x, .159)], OC, .0008, 0, .004)
    if CRU: return cru(T, 'manta')
    F = T.folha(corte=0, vario=.10); Y, X = np.mgrid[0:F.ny, 0:F.nx].astype(np.float32); u, v = (X + .5) / F.nx, (Y + .5) / F.ny; sarja = np.abs(np.sin(pi * (u * 132 + v * 132))) ** .7; fio = np.abs(np.sin(pi * v * 132)) ** .5; no = ruido(F.H, F.W, 5, 9, 3); no = up2(F, no); pelo = up2(F, ruido(F.H, F.W, 60, 19, 4))
    F.c = np.clip(F.c * (.74 + .20 * sarja + .10 * fio + .07 * no + .06 * pelo)[..., None], 0, .8); F.z = F.z + .0013 * sarja + .0006 * fio + .0009 * no + .0020 * pelo; return cp.eg._ladrilho(P, 'manta', tempo(F, 0, .03, .04, '#cdb98e', .20), (w, w))


# ------------------------------ the shapes of afar ------------------------------
def longe(m, teto=.24):
    """A second level that keeps the piece whole: its boards as they are, each turned post, foot or carved thing the box that holds it — thinning one mesh by its corners ate the small boards one by one (the study's table came to four tenths of its shadow)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    V, N, U, F = pacote.forma(m, 0); _, w = np.unique(np.round(V / 3e-4).astype(int), axis=0, return_inverse=True); f = w.ravel()[F]; e = np.vstack([f[:, :2], f[:, 1:]]); c, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(f.max() + 1,) * 2)); l = l[f[:, 0]]; L = []; resta = teto * len(F) + 50; P = []
    for i in range(c):
        q = F[l == i]
        if not len(q): continue
        v = V[q.ravel()]; lo, hi = v.min(0), v.max(0); d = np.sort(hi - lo); P.append((d[2] * d[1], q, lo, hi))
    P.sort(key=lambda p: -p[0]); caixa_ = lambda lo, hi: 2 if (hi - lo).min() < .008 else 10 * (4 if (hi - lo).max() > .8 and np.sort(hi - lo)[1] < .15 else 1)
    minimo = sum(min(len(q), caixa_(lo, hi)) for a, q, lo, hi in P if a > 8e-4)
    for a, q, lo, hi in P:
        n = min(len(q), caixa_(lo, hi))
        if a <= 8e-4 or n > resta: continue
        minimo -= n
        if len(q) == n or (len(q) <= 110 and len(q) + minimo <= resta): u, k = np.unique(q, return_inverse=True); L.append((V[u], N[u], U[u], k.reshape(-1, 3))); resta -= len(q); continue
        resta -= n; u = np.unique(q); v, nn, t = V[u], N[u], U[u]; D = hi - lo; eixo = int(np.argmax(D)); fatias = 4 if n == 40 else 1; faces = [(j, s) for j in range(3) for s in (1, -1) if D[j] >= .008 or (n == 2 and j == int(np.argmin(D)) and s == 1)]
        for j, s in faces:
            if j == 1 and s < 0 and n > 2: continue
            o = [k for k in range(3) if k != j]
            for b in range(fatias if eixo in o else 1):
                A, B = lo.copy(), hi.copy()
                if eixo in o: A[eixo], B[eixo] = lo[eixo] + D[eixo] * b / fatias, lo[eixo] + D[eixo] * (b + 1) / fatias
                x = np.array([[A[o[0]], A[o[1]]], [B[o[0]], A[o[1]]], [B[o[0]], B[o[1]]], [A[o[0]], B[o[1]]]]); p = np.zeros((4, 3)); p[:, o] = x; p[:, j] = hi[j] if s > 0 else lo[j]
                olha = nn[:, j] * s > .5; olha = olha if olha.sum() > 3 else np.ones(len(u), bool); G_ = np.c_[v[olha][:, o], np.ones(olha.sum())]; sol = np.linalg.lstsq(G_, t[olha], rcond=None)[0]; erro = np.abs(G_ @ sol - t[olha]).max()
                if erro < .004: uv = np.c_[x, np.ones(4)] @ sol
                else: uv = np.repeat(t[olha][np.argmin(((v[olha] - p.mean(0)) ** 2).sum(1))][None], 4, 0)   # (a round thing: the colour of its middle)
                nv = np.zeros((4, 3)); nv[:, j] = s; L.append((p, nv, uv, [(0, 1, 2), (0, 2, 3)]))
    return _une(L)


def sombra(lod, eixo, r, lado=160):
    """Which points of a square a shape covers, seen along an axis, whichever way its faces look."""
    from PIL import Image, ImageDraw
    V, F = lod[0], np.asarray(lod[3]).reshape(-1, 3); o = [k for k in range(3) if k != eixo]; im = Image.new('1', (lado, lado)); d = ImageDraw.Draw(im); q = (V[:, o] - r[0][o]) / max((r[1] - r[0]).max(), 1e-6) * (lado - 3) + 1; [d.polygon([tuple(q[k]) for k in t], fill=1) for t in F]; return np.asarray(im)


def iguais(a, b): r = (a[0].min(0), a[0].max(0)); return min(float((x & y).sum() / max(1, (x | y).sum())) for x, y in ((sombra(a, k, r), sombra(b, k, r)) for k in range(3)))


FAZ = {'videira': videira, 'pomar': pomar, 'jogo': jogo, 'chacais': chacais, 'esteira-junco': esteira_junco, 'manta': manta}
GUARDA = {'videira': dict(a=w_(88), n=w_(70), o=w_(30)), 'pomar': dict(a=w_(68), n=w_(44), o=w_(26)), 'jogo': dict(a=w_(74), n=w_(48), o=w_(28)), 'chacais': dict(a=w_(74), n=w_(52), o=w_(30)), 'esteira-junco': dict(a=w_(62), n=w_(52), o=w_(24)), 'manta': dict(a=w_(58), n=w_(82), o=w_(24))}


def troca(quais, fora=()):
    P = Pacote('egipcio', 'corte')
    for q in quais: of.guarda(P, q, (GUARDA if q in GUARDA else cp.GUARDA)[q], *([.7] if q == 'manta' else []))   # (the wool's nap is finer than a point of the picture: what is lost of it nobody sees)
    if 'videira' in quais:
        for n, f in MODELOS.items(): m = P.modelo(n, 'videira', f(), duplo=True); print(n, m['box'], [L['nt'] for L in m['lod']], '%.0f KB' % (sum(len(L[k]) for L in m['lod'] for k in 'pnti') / 1024))
    P.troca('-2', fora)


def acerta():
    """Over the files as they are, once: the holes' anchors at their floors (as egipcio_estado.py now says them), the second level of the pieces that fell apart, and the relief of the furniture out of JPEG — the same slope for half the weight."""
    nichos = {'estante-tesouro': lambda i, a: [a[0], (.090, .520, .930, 1.300)[i - 1], *a[2:]], 'estante-arquivo': lambda i, a: [a[0], (1.110, 1.346, 1.577)[(i - 1) // 7], *a[2:]], 'oratorio': lambda i, a: [a[0], .6705, a[2], a[3], .53, a[5]]}
    for suf in ('', '-2', '-3'):
        d = pacote._json(os.path.join(pacote.JS, 'nobre-egipcio-corte%s.js' % suf)); P = Pacote('egipcio', 'corte')
        for n, m in d.get('modelos', {}).items():
            if n not in ('mesa-gabinete', 'mesa-escriba', 'oratorio', 'estante-tesouro', 'estante-arquivo'): continue
            a = pacote.forma(m, 0); l = longe(m); m = dict(m); m['lod'] = [m['lod'][0], Pacote('egipcio', 'corte').modelo('x', 'x', [a, l])['lod'][1]]; print('%-16s %d -> %d, sombra %.2f' % (n, len(a[3]), len(l[3]), iguais(a, l)))
            if n in nichos: m['anc'] = {k: (nichos[n](int(k[5:]), v) if k.startswith('nicho') else v) for k, v in m['anc'].items()}
            P.d['modelos'][n] = m
        for n, t in d.get('tex', {}).items():
            if not t['n'].startswith('data:image/jpeg'): continue
            im = pacote.figura(t['n']); i0 = inclina(im)
            for q in (55, 65, 75, 85):
                u, volta = of.comprime(im, ('webp', q), 'n')
                if inclina(volta) >= .86 * i0: break   # (some of the slope a JPEG has is its own squares')
            if len(u) < .85 * len(t['n']): print('%-14s relevo %d -> %d KB (q %d)' % (n, len(t['n']) / 1024, len(u) / 1024, q)); t = dict(t, n=u); o, _ = of.comprime(pacote.figura(t['o']), ('webp', 45), 'o'); P.d['tex'][n] = dict(t, o=o) if len(o) < .9 * len(t['o']) else t
        P.troca(suf)


if __name__ == '__main__':
    nomes = [a for a in sys.argv[1:] if not a.startswith('--')]
    if CRU: [FAZ[a](Pacote('egipcio', 'corte')) for a in nomes or FAZ]
    elif '--acerta' in sys.argv: acerta()
    elif '--troca' in sys.argv: troca(nomes or [*FAZ, 'parreira'])
    else: of.banca(FAZ, GUARDA, '-2', args=nomes)
