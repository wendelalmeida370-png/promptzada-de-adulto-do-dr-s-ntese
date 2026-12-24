# egipcio_corte_plano: the painter's hand of the Egyptian lived palace — the feast under the arbour (the group 'corte', js/nobre-egipcio-corte-2.js):
# the vine laid over its poles (parreira), the feast in two lengths that are one (festa, festa-2), the pool of the floor (tanque-chao),
# the shelf of the study (gavetas), the baboon over the scribe (babuino).
#   VENV/bin/python arte/nobre/povos/egipcio_corte_plano.py [what …] [--cru] [--pesa | --grava]
# --cru: only the paint, in a second, to look at the drawing. The rest is the bench's (oficina.py).
#
# The hand is that of egipcio_plano.py — the birds, the fish, the lotus and the papyrus are drawn there, once —; what is new here is people at
# their ease: seated, turning to each other, with hands that hold, offer, pluck and clap; fine wool in pleats that fall by its weight.
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
import egipcio_plano as eg
from egipcio_plano import *
from egipcio_plano import _olho
from tela import _c

of = Oficina('egipcio', grupo='corte')
CRU = '--cru' in sys.argv
RUBRO = '#4a2016'                                       # (the line of these figures: the red-brown of the brush, not soot)
UVA, UVA2, FLOR = '#2a2748', '#4d2744', '#7b80a8'       # (black grapes, the red ones among them, the bloom on both)


def cru(T, nome):
    """The paint alone, as it lies on the sheet."""
    a = T.sup[0].makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]; Image.fromarray(a).resize((T.F.W, T.F.H), Image.LANCZOS).save(os.path.join(of.dir, nome + '-cru.png'))


def sombra(L, a, dx, dy, larg, alfa, cor='#1c2416'):
    """The soft shade a thing throws on what lies behind it (only paint)."""
    T, q = (L.T, L.p(a)) if isinstance(L, Lugar) else (L, a); path = skia.Path(T._p(q)); path.offset(float(dx), float(dy)); p = skia.Paint(AntiAlias=True, Color=_c(cor)); p.setAlphaf(float(alfa)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, float(larg))); T._d(0, path, p, larg * 3)


# ------------------------------ the vine ------------------------------
def contorno_folha(g, ax=1.):
    """A vine leaf's edge, a unit from its stalk to its tip: five lobes with teeth, no two alike. → the points, the tips of the lobes."""
    A = np.radians([-128, -58, 0, 58, 128]) + g.normal(0, .05, 5); R = np.array([.60, .88, 1.0, .88, .60]) * g.uniform(.92, 1.07, 5); fundo = [(-168, .16), (-92, .47), (-29, .56), (29, .56), (92, .47), (168, .16)]; pol = lambda a, r: np.array([sin(a) * r, cos(a) * r]); V = [pol(radians(a) + g.normal(0, .03), r * g.uniform(.93, 1.07)) for a, r in fundo]; T_ = [pol(a, r) for a, r in zip(A, R)]; P = []
    for i in range(5):
        for a, b, s in ((V[i], T_[i], 1), (T_[i], V[i + 1], -1)):
            d = b - a; n = np.array([-d[1], d[0]]); n = n if n @ (a + b) > 0 else -n; m = 4; P.append(a)
            for k in range(1, m): t = k / m; base = a + d * t + n * .26 * sin(pi * t) ** .8; u = d / hypot(*d) * s; P += [base - u * .035 + n * .02, base + u * .038 + n * .075] if s > 0 else [base + n * .075 - u * -.038, base + n * .02 + u * -.035]
    return np.array(P) * [ax, 1], [q * [ax, 1] for q in T_]


def folha_videira(L, g, cor, escuro, veia, linha=.030, z=.004, fina=True, ax=1.):
    """A leaf: its two tones — each lobe turns one side to the light —, its ribs, its line."""
    P, pontas = contorno_folha(g, ax); f = L.forma(P, (cor, mix(cor, escuro, .30), (0, .9), (0, -.4)), z, .004, .16 * L.k, linha=None)
    with L.dentro(P):
        for q in pontas: n = np.array([q[1], -q[0]]); n = n * (1 if q[0] >= -.05 else -1) * .5; L.mancha([(0, 0), q * .6 + n * .30, q * 1.3 + n * .5, q * 1.25], escuro, .34)
        for q in pontas:
            L.linha([(0, 0), q * .55 + g.normal(0, .015, 2), q * .95], [.050, .032, .012], veia, .5 if fina else 0, alfa=.95)
            if fina:
                n = np.array([q[1], -q[0]])
                for t, s in ((.30, 1), (.42, -1), (.56, 1), (.70, -1)): a = q * t; L.linha([a, a + q * .20 + n * s * .24], [.022, .007], veia, .25, alfa=.75)
    L.risco(P, linha, '#1f3a26', .4); return f


def cacho(L, g, cor=UVA, comp=1., gordo=.40, z=.012, r=.082, ombro=0):
    """A bunch of black grapes hanging a unit down from its stalk: shouldered above, a point below; the round of each berry, its bloom. ombro: a side that branches (−1, 1)."""
    B = []; y = 0.
    while y < comp - r * .6: t = y / comp; w = gordo * min(1, .62 + t * 2.6) * (1 - max(0, t - .22) / .78) ** .72; n = max(1, int(round(w * 2 / (r * 1.55)))); B += [((i - (n - 1) / 2) * r * 1.55 + g.normal(0, r * .13), -y - r * 1.0 + g.normal(0, r * .16), abs(i - (n - 1) / 2) / max(n, 1)) for i in range(n)]; y += r * 1.28
    if ombro:
        for k, y in enumerate(np.arange(.0, .40, r * 1.28)): n = max(1, int(round(gordo * .85 * min(1, .5 + k * .3) * (1 - y / .46) / (r * 1.5)))); B += [(ombro * (gordo * .62 + y * .20 + i * r * 1.5 + g.normal(0, r * .14)), -y - r - .04 - i * r * .55 + g.normal(0, r * .16), .3 + i / (n + 1)) for i in range(n)]
    env = une(*[bola(x, y, r * 1.12, n=14) for x, y, _ in B]); L.forma(env, '#15132a', z - .003, .004, .02 * L.k, linha=(.026, '#120f20'))
    L.linha(ab([(.01, .16), (.0, .05), (.0, -.06)]), [.040, .045], '#6d5a34', .5)
    for k in np.argsort([b[2] * -1 + g.uniform(0, .5) for b in B]):
        x, y, u = B[k]; q = r * g.uniform(.90, 1.08); c = mix(cor, (UVA2, '#3a3f74', '#1c1a30')[int(g.integers(3))], g.uniform(0, .55)); L.forma(bola(x, y, q, n=18), (mix(c, FLOR, .34), mix(c, '#0f0d1c', .35), (x - q * .25, y + q * .28), q * 1.25), z + .003 * (1 - u), q * L.k * .55, q * L.k, linha=(.013, '#100d1c'), asp=.52); L.linha(ab([(x - q * .62, y + q * .05), (x - q * .48, y + q * .48), (x - q * .05, y + q * .66)], 4), [q * .04, q * .20, q * .04], '#9aa0c0', alfa=.40)


def gavinha_(T, x, y, a, k, g, cor='#7f8f3c', larg=.0055):
    """A tendril: out, and round upon itself."""
    s = 1 if g.random() < .5 else -1; n = 44; t = np.linspace(0, 1, n); an = a + s * (t ** 2.2) * g.uniform(7, 10.5); d = k * (1 - .80 * t) / n * 1.9; P = np.stack([x + np.cumsum(np.cos(an) * d), y + np.cumsum(np.sin(an) * d)], 1); T.linha(P + [.004, -.006], larg, '#2c3a1c', alfa=.35); T.linha(P, [larg, larg * .8, larg * .5], cor, .6)


def solta(g, w, h, n, perto, tenta=60):
    """Places spread evenly over a sheet that closes on itself."""
    P = []
    for _ in range(n * tenta):
        q = g.uniform(0, 1, 2) * (w, h)
        if all(hypot((q[0] - p[0] + w / 2) % w - w / 2, (q[1] - p[1] + h / 2) % h - h / 2) > perto for p in P): P.append(q)
        if len(P) >= n: break
    return np.array(P)


VERDES = (('#8aa858', '#567c42', '#dfe0a0'), ('#6f9a58', '#3c6b41', '#cfd894'), ('#9cb466', '#66894a', '#eae6ae'), ('#5c8a50', '#2f5c3c', '#bccc88'), ('#bdb45c', '#8a8740', '#f0e6b0'), ('#7ea268', '#48704c', '#d8dca4'))


def parreira(P):
    """3.0 × 3.0, closing on every side: the arbour from below. The sky, the leaves the light comes through, the poles and the canes tied to them, the
    vine wound along them, the leaves that hang and the black bunches; the whole of it sags between the poles (they lie at .75 and 2.25)."""
    w = 3.0; T = Tela(w, w, 1024, 1024, '#7fb0c4', 2, True, True, 41, .78); g = np.random.default_rng(77); T.niv[0] = -.030; giro = {}
    for k in range(70): x, y = g.uniform(0, w, 2); sombra(T, bola(x, y, g.uniform(.10, .26), g.uniform(.05, .14)), 0, 0, .06, .22, ('#a9cfd4', '#5f96b4')[k % 2])
    def uma(x, y, r, a, cor, z, fina=True, tomb=.22, somb=.45, ax=None):
        ax = ax or (g.uniform(.42, .70) if g.random() < .28 else g.uniform(.85, 1.05))
        L = T.em(x, y, r, a); L.z0 = z; q = np.random.default_rng(int(g.integers(1 << 30))); est = q.bit_generator.state; c, _ = contorno_folha(q, ax); q.bit_generator.state = est
        if somb: sombra(L, c, .012, -.022, .011, somb)
        i = len(T.niv); folha_videira(L, q, *cor, z=.0, fina=fina, linha=.0042 / r if fina else .0034 / r, ax=ax); m = a + pi / 2 + g.normal(0, .5); giro[i] = (x + cos(a + pi / 2) * r * .3, y + sin(a + pi / 2) * r * .3, cos(m) * tomb, sin(m) * tomb - .05)
    # the leaves above the poles: the light comes through them
    for k, (x, y) in enumerate(np.vstack([solta(g, w, w, 70, .25), solta(g, w, w, 110, .19)])): c = VERDES[int(g.integers(6))]; p = .55 if k < 70 else .30; uma(x, y, g.uniform(.085, .165), g.uniform(-pi, pi), (mix(c[0], '#8fb9a4', p), mix(c[1], '#6fa296', p), mix(c[2], '#c4dcc4', p)), -.024 + .004 * (k >= 70), k >= 70, .12, .14 + .10 * (k >= 70))
    # the canes, thin, and the two poles over them, tied where they cross
    canas = [(.32, .010), (.93, -.012), (1.52, .008), (2.10, -.008), (2.71, .011)]
    for k, (x, d) in enumerate(canas):
        y = np.linspace(-.1, w + .1, 30); b = np.stack([x + d * np.sin(2 * pi * y / w + k), y], 1); f = mo.fita(b, .026, (0, 0)); sombra(T, f, .016, -.012, .012, .40); T.forma(f, ('#d2b06a', '#a57c40')[k % 2], -.012, .007, .013, linha=(.0045, '#4a3420')); T.linha(b - [.006, 0], .004, '#ecd9a0', alfa=.7); [T.linha([(x + d * sin(2 * pi * q / w + k) - .013, q), (x + d * sin(2 * pi * q / w + k) + .013, q)], .006, '#5e4222', .7) for q in np.arange(.13 + .09 * k, w, .31)]
    for k, y0 in enumerate((.12, .42, 1.08, 1.38, 1.62, 1.92, 2.58, 2.88)):   # (the reeds that cross them, tied: the net the vine lies on)
        x = np.linspace(-.1, w + .1, 24); b = np.stack([x, y0 + .009 * np.sin(2 * pi * x / w * 2 + k)], 1); f = mo.fita(b, .017, (0, 0)); sombra(T, f, .012, -.012, .010, .36); T.forma(f, ('#c9ab66', '#b08a4c')[k % 2], -.014, .005, .009, linha=(.0038, '#4a3420')); T.linha(b + [0, .004], .0035, '#ecdcac', alfa=.7)
        for x_, _ in canas: T.forma(mo.fita([(x_ - .020, y0 - .020), (x_ + .020, y0 + .020)], .010), '#e2cd92', -.004, .003, .005, linha=(.003, '#5e4222'))
    for k, y0 in enumerate((.75, 2.25)):
        x = np.linspace(-.1, w + .1, 40); b = np.stack([x, y0 + .010 * np.sin(2 * pi * x / w * 2 + k * 2)], 1); f = mo.fita(b, .066, (0, 0)); sombra(T, f, .012, -.032, .020, .50); T.forma(f, '#8f6238', -.004, .018, .033, linha=(.006, '#3a2416')); T.linha(b + [0, .015], .012, '#c79a5e', alfa=.65); T.linha(b - [0, .020], .014, '#5c3a20', alfa=.55)
        for q in range(30): X = g.uniform(0, w); T.linha([(X, y0 + g.uniform(-.024, .024)), (X + g.uniform(.10, .30), y0 + g.uniform(-.024, .024))], [.001, .0028, .001], '#4a2c18', .35, alfa=.55)
        for x_, _ in canas:
            for s in (-1, 1): T.forma(mo.fita([(x_ - .032, y0 - s * .040), (x_ + .032, y0 + s * .040)], .017), '#e2cd92', .010 + s * .002, .004, .008, linha=(.004, '#5e4222'))
    # the vine: two old stems along the poles, younger ones over the bays
    def rama(b, larg, z=.004, cor='#7a5a34'):
        sombra(T, mo.fita(b, larg), .010, -.016, .010, .38); T.forma(mo.fita(b, larg, (0, 0)), cor, z, larg * .35, larg * .5, linha=(.0045, '#33220f')); T.linha(b + [0, larg * .18], larg * .18, mix(cor, '#e6d09a', .5), alfa=.7); T.linha(b + [0, -larg * .22], larg * .10, '#33220f', .4, alfa=.6)
    R = []; X = np.linspace(-.3, w + .3, 150)
    for y0, A1, f1, A2, f2, l in ((.80, .055, 3, .030, 7, .036), (2.20, .060, 2, .034, 5, .040)): b = np.stack([X, y0 + A1 * np.sin(2 * pi * f1 * X / w) + A2 * np.sin(2 * pi * f2 * X / w + 1)], 1); rama(b, l); R.append(b)
    for x0, A1, f1, A2, f2, l, fa in ((.45, .13, 1, .05, 3, .020, .5), (1.18, .15, 1, .045, 4, .018, 2.4), (1.86, .12, 2, .05, 3, .020, 4.), (2.55, .14, 1, .05, 2, .018, 5.2)): b = np.stack([x0 + A1 * np.sin(2 * pi * f1 * X / w + fa) + A2 * np.sin(2 * pi * f2 * X / w + 1), X], 1); rama(b, l, .006, '#8a7a3e'); R.append(b)
    nos = np.vstack(R)
    def baixo(y):
        """The way to the lowest of the sag — midway between the poles — from here: +1 or −1 along y."""
        return 1 if y % 1.5 > .75 else -1
    def pende(x, y):
        """Which way a thing hangs here: away from the nearest stem, and down the sag."""
        d = np.stack([(x - nos[:, 0] + w / 2) % w - w / 2, (y - nos[:, 1] + w / 2) % w - w / 2], 1); i = np.argmin(np.hypot(*d.T)); v = d[i] / max(hypot(*d[i]), 1e-3) + [0, .45 * baixo(y)]; return (x - d[i, 0], y - d[i, 1]), atan2(v[1], v[0]) - pi / 2
    # the bunches keep their places; the leaves of the middle rank go round them
    # (from each pole they slide down to the middle of the bay: from whichever door one comes, half of them hang toward one)
    C, tam = [], []; volta = lambda d: (d + w / 2) % w - w / 2
    for _ in range(4000):
        x, y, t = g.uniform(0, w), g.uniform(0, w), g.uniform(.27, .37); s = baixo(y); c = (x, y + s * t * .5)
        if abs(y % 1.5 - .75) < .115 or baixo(y + s * t) != s: continue      # (its point stays on its own side of the bay)
        if all(hypot(volta(c[0] - a), volta(c[1] - b) * .92) > .40 for a, b in ((p[0], p[1] + p[2] * q * .5) for p, q in zip(C, tam))): C.append((x, y, s)); tam.append(t)
        if len(C) == 9: break       # (few, and deep among the leaves: the bunches the eye meets are modelled — egipcio_vivido.py)
    meio = lambda x, y: min(hypot(volta(x - c[0]), volta(y - c[1] - c[2] * t * .5) * .8) - t * .30 for c, t in zip(C, tam))
    for x, y in solta(g, w, w, 165, .145):
        if meio(x, y) < .02: continue
        o, a = pende(x, y); r = g.choice([.075, .10, .13, .155, .185], p=[.14, .24, .28, .22, .12]) * g.uniform(.94, 1.06); T.linha(ab([o, ((o[0] + x) / 2 + .02, (o[1] + y) / 2 + .02), (x, y)]), [.008, .006], '#9a8a48', .5); uma(x, y, r, a + g.normal(0, .60), VERDES[int(g.integers(6))], .010 + g.uniform(0, .006))
    for (x, y, s), t in zip(C, tam):
        o, a = pende(x, y); T.linha(ab([o, ((o[0] + x) / 2 + .015, (o[1] + y) / 2 + .03), (x, y - s * .03)]), [.009, .007], '#7a6a38', .5); L = T.em(x, y, t, (pi if s > 0 else 0) + g.normal(0, .30)); L.z0 = .002; sombra(L, cv([(-.34, -.05), (.34, -.05), (.40, -.35), (.05, -.98), (-.05, -.98), (-.40, -.35)]), .022, -.034, .020, .55); cacho(L, g, UVA if g.random() < .8 else UVA2, 1., g.uniform(.30, .44), .012, .0205 / t, int(g.integers(-1, 2)))
        for e in (-1, 1): uma(x + e * g.uniform(.05, .11), y - s * g.uniform(.03, .08), g.uniform(.11, .15), pi - e * g.uniform(1.0, 2.0), VERDES[int(g.integers(6))], .040, True, .24)
    for x, y in solta(g, w, w, 15, .55):
        if meio(x, y) > .04: _, a = pende(x, y); uma(x, y, g.uniform(.13, .17), a + g.normal(0, .5), VERDES[int(g.integers(6))], .044, True, .28)
    for k in range(34): b = R[k % 6]; q = b[int(g.integers(10, 140))]; gavinha_(T, q[0], q[1], g.uniform(-pi, pi), g.uniform(.10, .19), g)
    if CRU: return cru(T, 'parreira')
    F = T.folha(corte=.0010, vario=.07, luva=.003); Y, X = np.mgrid[0:F.ny, 0:F.nx].astype(np.float32); X = (X + .5) / F.px; Y = w - (Y + .5) / F.py; t = np.zeros((len(T.niv), 4), np.float32)
    # (each leaf turned its own way, as leaves are; it takes the light by itself. The lines drawn on it have no level of their own)
    for i, v in giro.items(): t[i] = v
    q = t[F.ids]; F.z += np.clip(((X - q[..., 0] + w / 2) % w - w / 2) * q[..., 2] + ((Y - q[..., 1] + w / 2) % w - w / 2) * q[..., 3], -.045, .045); del q
    F.z += .050 * np.cos(2 * pi * (Y - 0.) / 1.5) * (1 + .25 * np.sin(2 * pi * X / w + 1))        # (the sag: lowest — nearest the eye — midway between the poles; the sheet's height is toward the eye)
    F.z = F.z.astype(np.float32); tempo(F, .10, .02, .03, '#c4d0c4', .22, .06); return eg._ladrilho(P, 'parreira', F, (w, w), raios=(.006, .02, .06))


# ------------------------------ the guests ------------------------------
PELE_H, PELE_M, ALVO, SOMBRA_ALVO, FIO = '#a4552f', '#d29a62', '#f6efdd', '#cdbb98', '#a08a66'
LF = (.0058, RUBRO)                                     # (their line, for a person a unit high)


def dedos(L, A, w, cor=RUBRO): [L.linha(a, w, cor, .4) for a in A]


def mao(L, M, a, jeito, pele, z, lado=1):
    """A hand from the wrist M, pointing along a; lado −1: the thumb below. 'oferta' — the fingers together, a stalk between them and the thumb —, 'aberta', 'punho', 'corda' (plucking), 'sopro' (on a pipe)."""
    H = L.em(M[0], M[1], .092, a + (pi if lado < 0 else 0), lado < 0); ln = (.058, RUBRO); w = [.030, .022]
    if jeito == 'aberta':
        H.forma(cv([(-.06, -.17), (.28, -.24), (.62, -.22), (.95, -.17), (1.22, -.10), (1.27, -.04), (1.20, .0), (.90, .06), (.60, .17), (.30, .22), (-.06, .18)], 5), pele, z, .003, .014, linha=ln); H.forma(cv([(.10, .16), (.30, .32), (.52, .47), (.62, .48), (.63, .40), (.50, .24), (.36, .12)], 5), pele, z + .001, .003, .012, linha=ln)
        dedos(H, [[(.62, -.10), (.95, -.10), (1.20, -.075)], [(.62, .0), (.95, -.04), (1.21, -.035)], [(.62, .09), (.90, .01), (1.12, .0)]], w)
    elif jeito == 'oferta':
        H.forma(cv([(-.06, -.17), (.28, -.24), (.58, -.20), (.86, -.08), (1.06, .10), (1.05, .19), (.95, .18), (.76, .10), (.60, .17), (.30, .22), (-.06, .18)], 5), pele, z, .003, .014, linha=ln); H.forma(cv([(.12, .15), (.34, .30), (.60, .34), (.90, .28), (.95, .20), (.72, .19), (.44, .12)], 5), pele, z + .001, .003, .012, linha=ln)
        dedos(H, [[(.55, -.07), (.80, .02), (1.02, .13)], [(.52, .02), (.72, .07), (.92, .17)]], w)
    elif jeito == 'punho':
        H.forma(cv([(-.06, -.17), (.25, -.27), (.55, -.27), (.70, -.14), (.72, .05), (.62, .20), (.40, .25), (-.06, .18)], 5), pele, z, .004, .018, linha=ln); dedos(H, [[(.42, -.13), (.68, -.12)], [(.40, -.01), (.71, -.0)], [(.40, .10), (.68, .10)]], w); H.forma(cv([(.14, .14), (.34, .24), (.56, .22), (.62, .13), (.50, .06), (.30, .05)], 5), pele, z + .001, .003, .012, linha=ln)
    elif jeito == 'corda':
        H.forma(cv([(-.06, -.17), (.25, -.23), (.52, -.24), (.70, -.33), (.86, -.50), (.95, -.50), (.92, -.34), (.80, -.12), (.62, .12), (.32, .21), (-.06, .18)], 5), pele, z, .003, .014, linha=ln); H.forma(cv([(.10, .10), (.34, .05), (.56, -.16), (.66, -.40), (.58, -.42), (.42, -.24), (.20, -.10)], 5), pele, z + .001, .003, .012, linha=ln); dedos(H, [[(.60, -.10), (.76, -.24), (.89, -.46)]], w)
    else:
        H.forma(cv([(-.06, -.17), (.25, -.22), (.42, -.33), (.70, -.36), (.92, -.26), (.96, -.06), (.88, .10), (.62, .19), (.32, .23), (-.06, .18)], 5), pele, z, .003, .014, linha=ln); dedos(H, [[(.44, -.31), (.48, -.12), (.46, .02)], [(.60, -.35), (.64, -.12), (.61, .04)], [(.77, -.33), (.80, -.10), (.76, .05)]], [.030, .024])


def braco(L, S, M, lado, pele, z, jeito='aberta', a_mao=None, polegar=1, traz=None, moca=True, pano=ALVO):
    """An arm from the shoulder S to the wrist M (lado: which way its elbow goes), the pleated wing of its sleeve, its bracelets, its hand. traz(L, G): what
    the hand closes over at G, drawn before it."""
    S, M = np.array(S, float), np.array(M, float); d = M - S; l = min(hypot(*d), .312); a, b = .160, .156; u = d / max(hypot(*d), 1e-6); h = max(0, a * a - ((l * l + a * a - b * b) / (2 * l)) ** 2) ** .5; E = S + u * (l * l + a * a - b * b) / (2 * l) + np.array([-u[1], u[0]]) * h * lado; M = S + u * l; v = (M - E) / max(hypot(*(M - E)), 1e-6); e = (E - S) / hypot(*(E - S)); g = 1. if not moca else .90; an = atan2(v[1], v[0])
    f = une(mo.fita(np.stack([S, S + (E - S) * .35, S + (E - S) * .7, E]), [.046 * g, .054 * g, .046 * g, .041 * g]), mo.fita(np.stack([E, E + (M - E) * .25, E + (M - E) * .6, M]), [.041 * g, .045 * g, .036 * g, .025 * g], (1, 0))); L.forma(f, (pele, mix(pele, '#5e2f1f', .16), S, M), z, .005, .022, linha=LF); L.linha(ab([E - e * .012 + [v[0] * .004, v[1] * .004], E + e * .004]), .004, RUBRO, .3, alfa=.6)
    h_ = an if a_mao is None else a_mao
    if traz: traz(L, (M[0] + cos(h_) * .080 - sin(h_) * .015 * polegar, M[1] + sin(h_) * .080 + cos(h_) * .015 * polegar))
    mao(L, M, h_, jeito, pele, z + .002, polegar)
    n = np.array([-v[1], v[0]])
    for t, w, c in ((.78, .030 * g, OURO), (.865, .027 * g, AZUL)): p = E + (M - E) * t; q = mo.fita([p - v * .0065, p + v * .0065], w * 1.18, (0, 0)); (L.ouro(q, z + .003, .002, .006, linha=(.0035, RUBRO)) if c == OURO else L.forma(q, c, z + .003, .002, .006, linha=(.0035, RUBRO)))
    # the sleeve: a wing of pleats from the shoulder, hanging from the arm by its own weight
    m = np.array([-e[1], e[0]]); m = m if m[1] > 0 or abs(m[1]) < .15 and m[0] > 0 else -m; caido = e[1] < -.80
    if caido: A, B, C, D = S + m * .040, E * .86 + S * .14 + m * .056, E * .92 + S * .08 - m * .070, S - m * .040; mg = cv([S + [0, .030], A, (A + B) / 2 + m * .006, B, (B + C) / 2 + e * .010, C, (C + D) / 2, D], 5)
    else: A, B, C, D = S + m * .036, E * .88 + S * .12 + m * .034, E * .90 + S * .10 + [-e[0] * .010, -.082], S + [.004, -.088]; mg = cv([S - e * .016 + m * .020, A, (A + B) / 2 + m * .004, B, (B + C) / 2 + e * .012, C, (C + D) / 2 + [0, .016], D, S - e * .024 - [0, .03]], 5)
    L.forma(mg, (pano, mix(pano, SOMBRA_ALVO, .55), A, C), z + .004, .004, .018, linha=LF)
    with L.dentro(mg):
        for i in range(9): t = i / 8; p = B * (1 - t) + C * t; o = S + m * (.026 - .05 * t); L.linha(ab([o, (o + p) / 2 + e * .004, p + e * .01]), [.0016, .0032, .0038], FIO, .3, alfa=.85)
        for t0, c in ((.0, AZUL), (.022, VERM)): L.linha([B - e * t0, (B + C) / 2 + e * (.010 - t0), C - e * t0], .0055 if c == AZUL else .003, c)
    return M, v


def colar(L, pele, x=.004, y=.246, k=1.):
    """The broad collar: bands of beads, the last of hanging petals."""
    P = lambda r, a: (x + r * cos(a) * 1.02 * k, y + r * .80 * sin(a) * k - .004); arc = lambda r: [P(r, a) for a in np.linspace(pi * .97, pi * 2.03, 22)] + [(x, y + .010)]
    for a in np.linspace(pi * 1.02, pi * 1.98, 19): q = L.em(*P(.094, a), .024 * k, a + pi / 2); q.forma(cv([(-.32, .30), (.32, .30), (.36, -.20), (0, -.62), (-.36, -.20)], 4), (AZUL2, '#6f9a58', VERM2)[int(round(a * 6)) % 3], .0205, .002, .006, linha=(.10, RUBRO))
    for i, (r, c) in enumerate(((.093, OCRE2), (.086, AZUL), (.074, TURQ), (.063, GESSO), (.058, VERM), (.048, OCRE2), (.043, AZUL), (.036, pele))): L.forma(arc(r), c, .021 + i * .0005, .002, .007, linha=(.0032, RUBRO))
    for r, n in ((.080, 26), (.068, 22), (.0525, 18)): [L.linha([P(r + .0045, a), P(r - .0045, a)], .0024, '#e9dcc0', .3) for a in np.linspace(pi * 1.0, pi * 2.0, n)]


def cabeca(L, x, y, k, pele, moca, flor=None, tomba=0., tras=False, canta=False):
    """The head from its side, its eye from before: the long wig in its hundred braids, a fillet of petals, a lotus over the brow."""
    c = L.em(x, y, k, tomba, tras); z = .016; ln = (.040, RUBRO); boca = [(.392, -.112), (.418, -.140), (.396, -.158), (.352, -.176), (.392, -.200), (.400, -.222)] if canta else [(.390, -.115), (.416, -.146), (.392, -.174), (.408, -.202)]
    rosto = cv([(.05, .52), (.24, .45), (.322, .33), (.346, .22), (.338, .150), (.372, .075), (.432, -.018), (.424, -.052), (.376, -.072), *boca, (.368, -.238), (.382, -.282), (.362, -.336), (.292, -.366), (.17, -.330), (.03, -.235), (-.10, -.05), (-.20, .25)], 6); c.forma(rosto, (pele, mix(pele, '#6e3420', .14), (.35, .1), (-.05, -.2)), z, .004, .03, linha=ln)
    if moca: c.mancha(bola(.235, -.075, .070, .055), '#b9573a', .22)
    c.linha(ab([(.404, -.052), (.376, -.030), (.384, -.008)], 4), [.010, .018, .004], RUBRO, .3)
    if canta: c.mancha(cv([(.398, -.152), (.350, -.176), (.392, -.206)], 4), '#5a1c18'); c.mancha(cv([(.392, -.112), (.420, -.140), (.396, -.158), (.36, -.150)], 4), '#a03c2e'); c.mancha(cv([(.36, -.190), (.394, -.200), (.400, -.222), (.37, -.225)], 4), '#a03c2e')
    else: c.mancha(cv([(.392, -.120), (.415, -.147), (.390, -.172), (.408, -.202), (.372, -.222), (.335, -.180)], 4), '#a8422f' if moca else '#7e3322', .85); c.linha(ab([(.394, -.173), (.355, -.176), (.318, -.166)], 4), [.012, .014, .005], '#4a1512', .3)
    olho = cv([(.075, .098), (.125, .150), (.205, .165), (.270, .140), (.318, .098), (.255, .068), (.165, .058), (.11, .070)], 6); c.mancha(olho, '#f8f1e0')
    with c.dentro(olho): c.mancha(bola(.208, .114, .052), '#5a2f1a'); c.mancha(bola(.210, .114, .034), '#120c0c')
    c.mancha(bola(.224, .130, .010), '#ffffff'); c.linha(ab([(-.06, .072), (.03, .078), (.075, .098), (.125, .152), (.205, .168), (.272, .142), (.324, .094)], 6), [.030, .034, .030, .032, .022], '#1a1213'); c.linha(ab([(.075, .096), (.11, .068), (.165, .055), (.255, .066), (.318, .094)], 6), .016, '#1a1213'); c.linha(ab([(-.05, .205), (.08, .240), (.20, .248), (.290, .222), (.336, .190)], 6), [.026, .036, .036, .022], '#1a1213')
    # the wig: behind the shoulder and before it, its braids each a fine line, their ends bound
    if moca: pr = cv([(.250, .500), (.318, .375), (.215, .300), (.135, .190), (.098, .04), (.092, -.16), (.120, -.36), (.180, -.58), (.205, -.84), (.115, -.90), (-.02, -.885), (-.08, -.70), (-.10, -.55), (-.15, -.72), (-.20, -.96), (-.36, -1.0), (-.51, -.93), (-.525, -.50), (-.50, -.08), (-.495, .22), (-.41, .46), (-.22, .615), (.02, .640), (.16, .585)], 6)
    else: pr = cv([(.245, .490), (.312, .372), (.205, .300), (.130, .190), (.096, .04), (.092, -.12), (.132, -.30), (.185, -.47), (.060, -.475), (-.06, -.40), (-.22, -.395), (-.37, -.36), (-.475, -.27), (-.505, -.02), (-.490, .22), (-.405, .45), (-.22, .595), (.02, .620), (.16, .570)], 6)
    c.forma(pr, ('#2b2326', '#171214', (-.1, .5), (-.3, -.7)), z + .008, .006, .035, linha=(.034, '#120d0e'), asp=.6)
    with c.dentro(pr):
        fim = -.92 if moca else -.42
        for i in range(17):                                            # (from the parting, over the skull, down)
            t = i / 16; X = -.50 + t * .70; b = ab([(-.06 + X * .35, .66), (X * .80 + .03, .54 - .05 * abs(t - .4)), (X * .95 + .01, .36 - .06 * t), (X + (.0 if t < .7 else -.02), .05), (X + (.02 if t < .7 else (t - .7) * .12), fim * .55), (X * .96 + (.02 if t < .7 else (t - .7) * .30), fim - .06)], 7); c.linha(b, .014, '#6b5c5c', .55, alfa=.75)
        for j in range(20): Y = .44 - j * .070; c.linha(ab([(-.56, Y - .05), (-.20, Y + .015), (.30, Y - .06)]), .007, '#120d0e', .25, alfa=.8)
        for y_ in (fim + .10, fim + .055): c.linha(ab([(-.56, y_ - .03), (-.2, y_), (.26, y_ + .03)]), .022, '#c89a48' if moca else '#6b5c5c')
    f = mo.fita(ab([(-.505, .215), (-.30, .325), (-.02, .385), (.20, .385), (.318, .355)], 6), .066, (0, 0)); c.forma(f, OCRE2, z + .012, .003, .02, linha=(.018, RUBRO)); q = ab([(-.505, .215), (-.30, .325), (-.02, .385), (.20, .385), (.318, .355)], 6)
    for i in range(1, len(q) - 1, 2): c.mancha(bola(q[i, 0], q[i, 1], .017), (AZUL, VERM, '#2f6a48')[i // 2 % 3])
    if moca: c.ouro(bola(.052, -.215, .062), z + .013, .004, .02, linha=(.020, RUBRO)); c.mancha(bola(.052, -.215, .026), TURQ)
    if flor: t = c.em(-.02, .66, 1.); c.linha(ab([(-.22, .60), (.05, .68), (.26, .62), (.40, .48)]), .026, '#4f7a45', .5); q = c.em(.42, .455, .27, -2.35); q.z0 = z + .014; lotus(q, flor, 7, .72, False)


def pes(L, x, y, pele, moca, passo=.055):
    """Two feet in sandals, one before the other."""
    for ax, k, z in ((x + passo, mix(pele, '#5e2f1f', .20), .004), (x, pele, .007)):
        L.forma(cv([(ax - .026, y + .085), (ax + .020, y + .085), (ax + .034, y + .048), (ax + .070, y + .030), (ax + .108, y + .020), (ax + .122, y + .010), (ax + .112, y + .003), (ax + .070, y + .005), (ax + .038, y + .012), (ax + .010, y + .003), (ax - .026, y + .003), (ax - .038, y + .022), (ax - .028, y + .050)], 5), k, z, .003, .014, linha=LF)
        L.linha([(ax - .038, y), (ax + .124, y)], .0085, '#8a5a30', .4); L.linha(ab([(ax - .024, y + .044), (ax + .030, y + .046), (ax + .078, y + .026)]), .0048, '#e9dcc0', .3); L.linha(ab([(ax + .098, y + .018), (ax + .110, y + .011)]), .0028, RUBRO)


def pregas(L, forma_, A, n, w=(.0014, .0032, .0030), cor=FIO, alfa=.85):
    """Pleats inside a cloth: n lines, each through its own share of every pair of points of A (from one edge to the other), where the weight takes them."""
    with L.dentro(forma_):
        for i in range(n): t = (i + .5) / n; b = ab([np.array(p) * (1 - t) + np.array(q) * t for p, q in A], 8); L.linha(b, list(w), cor, .32, alfa=alfa); (i % 3 == 1) and L.linha(b + [.0042, 0], [w[0], w[1] * 1.5], '#fffaf0', alfa=.6)


def tronco(L, pele, faixa=VERM, seios=True, pano=ALVO):
    """The body above the waist (the origin): the neck, the shawl of fine pleats wrapped from the one shoulder, its knot and its fringe."""
    L.forma(mo.fita([(.004, .222), (.010, .305)], [.060, .052]), pele, .011, .004, .02, linha=LF); [L.linha(ab([(-.022, .282 - i * .012), (.010, .276 - i * .012), (.034, .281 - i * .012)]), .0022, RUBRO, .2, alfa=.6) for i in (0, 1)]
    c = cv([(-.030, .246), (-.085, .236), (-.122, .208), (-.122, .166), (-.094, .118), (-.066, .055), (-.060, -.012), (.060, -.012), (.064, .045), (.082, .095), (.114, .134) if seios else (.098, .130), (.118, .160) if seios else (.112, .165), (.122, .204), (.086, .234), (.032, .246)], 6); L.forma(c, (pano, mix(pano, SOMBRA_ALVO, .50), (.08, .20), (-.10, .02)), .010, .006, .035, linha=LF)
    pregas(L, c, [((-.125, .25), (-.02, .27)), ((-.060, .14), (.055, .215)), ((.020, .035), (.110, .135)), ((.055, -.03), (.12, .06))], 9); pregas(L, c, [((-.125, .17), (-.125, .02)), ((-.075, .10), (-.075, .0)), ((.0, .045), (.0, -.02))], 5)
    q = mo.fita(ab([(-.063, .012), (.0, .002), (.063, .012)], 5), .024, (0, 0)); L.forma(q, faixa, .0135, .003, .010, linha=(.0045, RUBRO)); [L.linha([(-.05 + i * .02, .012), (-.05 + i * .02, .0)], .0045, OCRE2) for i in range(6)]
    for d, y in ((.026, -.150), (.0, -.172)):                       # (the two ends of the sash, their stripes, their fringe)
        q = [(.030 + d * .6, .004), (.048 + d * .6, .003), (.054 + d, y), (.030 + d, y + .003)]; L.forma(q, faixa, .0140 + (.026 - d) * .02, .002, .008, linha=(.0042, RUBRO)); [L.linha([(.031 + d, y + .012 + k), (.054 + d, y + .009 + k)], h, OCRE2) for k, h in ((.0, .0050), (.012, .0025), (.034, .0025))]; [L.linha([(.032 + d + k * .0052, y + .001), (.031 + d + k * .0055, y - .013)], .0028, faixa, .3) for k in range(5)]


def cadeira(L, y1=.245, pano=VERM, encosto=True, cor='#5a3420', x1=.205, trelica=True):
    """The lion-footed chair, from its side: paws on their drums, the lattice under the seat, a raked back with its cloth, a cushion."""
    ln = (.0055, '#24130c'); cl = mix(cor, '#c08a52', .45)
    for x in (x1, -.118):
        P = ab([(x - .004, y1 - .010), (x - .012, y1 * .72), (x + .010, y1 * .44), (x + .002, .068)], 6); f = une(mo.fita(P, [.042, .038, .024, .026], (0, 0)), cv([(x - .016, .080), (x + .018, .085), (x + .044, .068), (x + .052, .046), (x + .046, .034), (x - .016, .034)], 5)); L.forma(f, (cl, cor, (x + .02, .2), (x - .03, .05)), .007, .006, .018, linha=ln); [L.linha(ab([(x + .024 + i * .011, .058 - i * .005), (x + .030 + i * .011, .046), (x + .028 + i * .011, .035)]), .0032, '#24130c', .5) for i in range(3)]; L.linha(ab([(x - .014, y1 * .85), (x - .012, y1 * .62), (x - .001, y1 * .46)]), .0035, '#24130c', .4, alfa=.7); L.forma([(x - .018, .0), (x + .048, .0), (x + .043, .034), (x - .013, .034)], '#c9983f', .006, .003, .010, linha=ln); [L.linha([(x - .016, .011 + i * .011), (x + .046, .011 + i * .011)], .0030, '#5e3a1c', .4) for i in (0, 1)]
    L.forma(caixa(-.110, .092, x1 - .005, .106), cor, .005, .003, .006, linha=ln)
    for i in range(5 if trelica else 0): x = -.086 + i * .062; L.linha([(x, .106), (x + .030, y1 - .012)], .0075, '#e0cb9a', .5); L.linha([(x + .030, .106), (x, y1 - .012)], .0075, '#e0cb9a', .5)
    if encosto:
        b = ab([(-.128, y1 + .01), (-.146, y1 + .15), (-.182, y1 + .315)], 6); L.forma(mo.fita(b, [.030, .024, .022]), cor, .006, .005, .012, linha=ln); L.forma(mo.fita([(-.112, y1 + .0), (-.128, y1 + .20)], [.018, .014]), cl, .005, .003, .008, linha=ln)
        q = [(-.204, y1 + .322), (-.188, y1 + .334), (-.170, y1 + .328), (-.140, y1 + .16), (-.124, y1 + .062), (-.166, y1 + .052), (-.184, y1 + .16)]; L.forma(q, (pano, mix(pano, '#2a1410', .25), (-.13, y1 + .2), (-.20, y1 + .2)), .010, .004, .010, linha=ln)
        with L.dentro(q): [L.linha([(-.24, y1 + y + .010), (-.10, y1 + y - .006)], h, c) for y, h, c in ((.080, .010, OCRE2), (.096, .003, GESSO), (.150, .004, GESSO), (.172, .012, OCRE2), (.194, .004, GESSO), (.260, .003, GESSO), (.276, .010, OCRE2), (.292, .003, GESSO))]
        [L.linha([(-.162 + i * .0062, y1 + .054 + i * .0014), (-.161 + i * .0064, y1 + .036 + i * .0014)], .0032, pano, .3) for i in range(7)]
    L.forma(caixa(-.146, y1 - .016, x1 + .031, y1 + .006), cor, .010, .004, .008, linha=ln); L.linha([(-.140, y1 - .002), (x1 + .025, y1 - .002)], .0035, OCRE2); al = cv([(-.135, y1 + .008), (-.140, y1 + .024), (-.09, y1 + .034), (x1 - .075, y1 + .032), (x1 + .017, y1 + .022), (x1 + .013, y1 + .006), (.05, y1 + .005)], 5); L.forma(al, pano, .012, .004, .012, linha=ln); [L.linha([(-.12 + i * .034, y1 + .010), (-.112 + i * .034, y1 + .030)], .0040, OCRE2 if i % 2 else GESSO) for i in range(int((x1 + .13) / .034))]


def sentada(L, moca=True, maos=((.40, .60), (.24, .40)), jeitos=('oferta', 'aberta'), angs=(None, None), dobra=(-1, -1), pol=(1, 1), traz=(None, None), flor='azul', faixa=VERM, pano=VERM, cad=True, tras=False, tomba=0., antes=None, encosto=True, robe=ALVO, x1=.205, trelica=True):
    """A guest at the feast (her measures: a standing person is one), looking right; the chair, the long robe of pleats over the knees, the feet in
    sandals. maos: the farther wrist and the nearer, from the ground; tras: the head turned back to the one behind."""
    pele = PELE_M if moca else PELE_H
    if cad: cadeira(L, pano=pano, encosto=encosto, x1=x1, trelica=trelica)
    if antes: antes(L)
    w = L.em(0, .388); w.z0 = L.z0; pes(L, .262, .0, pele, moca)
    # the robe: from the belt over the thigh, down from the knee; the light goes through its lower half, as wool so fine lets it
    r = cv([(-.056, .405), (.050, .402), (.120, .382), (.215, .366), (.282, .345), (.306, .305), (.304, .22), (.308, .13), (.330, .050), (.262, .038), (.196, .048), (.206, .13), (.205, .215), (.185, .262), (.08, .268), (-.055, .268), (-.108, .282), (-.118, .325), (-.090, .370)], 7); L.forma(r, (robe, mix(robe, SOMBRA_ALVO, .45), (.14, .37), (.10, .27)), .013, .007, .035, linha=LF)
    with L.dentro(r): L.mancha(mo.fita(ab([(.262, .30), (.268, .16), (.262, .06)]), [.055, .048, .032]), pele, .20); L.linha(ab([(.02, .372), (.14, .350), (.246, .322), (.258, .28), (.262, .10)], 8), [.002, .004, .003], mix(pele, SOMBRA_ALVO, .4), .2, alfa=.8)
    pregas(L, r, [((-.02, .42), (.055, .42)), ((.05, .278), (.130, .388)), ((.165, .262), (.262, .366)), ((.202, .200), (.312, .30)), ((.200, .12), (.306, .13)), ((.188, .03), (.336, .03))], 11); pregas(L, r, [((-.075, .41), (-.02, .42)), ((-.13, .33), (-.02, .33)), ((-.11, .265), (.06, .262))], 5)
    with L.dentro(r): [L.linha(ab([(.186, .060 + o), (.258, .050 + o), (.336, .062 + o)]), h, c) for o, h, c in ((.010, .0075, faixa), (.022, .0030, OCRE2))]; [L.linha([(.195 + i * .0115, .055), (.194 + i * .0118, .038)], .0028, FIO, .3) for i in range(13)]
    longe = [np.array(maos[0]) - [0, .388], np.array(maos[1]) - [0, .388]]
    braco(w, (.104, .200), longe[0], dobra[0], mix(pele, '#6e3420', .10), .008, jeitos[0], angs[0], pol[0], traz[0], moca, robe); tronco(w, pele, faixa, moca, robe); colar(w, pele); cabeca(w, .008 if not tras else .000, .352, .142, pele, moca, flor, tomba, tras); braco(w, (-.104, .200), longe[1], dobra[1], pele, .026, jeitos[1], angs[1], pol[1], traz[1], moca, robe)


def de_pe(L, moca=True, maos=((.30, .66), (.20, .60)), jeitos=('aberta', 'aberta'), angs=(None, None), dobra=(-1, -1), pol=(1, 1), traz=(None, None), flor='azul', faixa=VERM, passo=.06, tras=False, tomba=0., canta=False, entre=None, robe=ALVO):
    """One who stands — she serves, she plays —, a unit high, looking right: the robe with its pleats swinging a little to the step."""
    pele = PELE_M if moca else PELE_H; w = L.em(0, .588); w.z0 = L.z0; pes(L, -.045, .0, pele, moca, passo + .055); s = passo
    r = cv([(-.056, .604), (.056, .604), (.074, .55), (.086, .46), (.082, .34), (.092 + s * .4, .20), (.128 + s, .062), (.05 + s * .5, .046), (-.05, .044), (-.122, .058), (-.100, .20), (-.090, .34), (-.104, .46), (-.092, .545)], 7); L.forma(r, (robe, mix(robe, SOMBRA_ALVO, .55), (.05, .4), (-.10, .35)), .009, .008, .04, linha=LF)
    with L.dentro(r): L.mancha(mo.fita(ab([(-.020, .46), (-.024, .28), (-.036, .06)]), [.080, .062, .036]), pele if moca else PELE_M, .15); L.mancha(mo.fita(ab([(.030, .46), (.036, .28), (.045 + s, .06)]), [.070, .056, .034]), pele if moca else PELE_M, .12)
    pregas(L, r, [((-.06, .61), (.06, .61)), ((-.088, .50), (.080, .50)), ((-.094, .33), (.084, .33)), ((-.125, .03), (.134 + s, .03))], 15)
    with L.dentro(r): [L.linha(ab([(-.13, .068 + o), (.0, .054 + o), (.14 + s, .072 + o)]), h, c) for o, h, c in ((.010, .0075, faixa), (.022, .0030, OCRE2))]
    longe = [np.array(m) - [0, .588] for m in maos]
    braco(w, (.104, .200), longe[0], dobra[0], mix(pele, '#6e3420', .10), .008, jeitos[0], angs[0], pol[0], traz[0], moca, robe); tronco(w, pele, faixa, moca, robe); colar(w, pele); cabeca(w, .008 if not tras else .000, .352, .142, pele, moca, flor, tomba, tras, canta)
    if entre: entre(w)
    braco(w, (-.104, .200), longe[1], dobra[1], pele, .026, jeitos[1], angs[1], pol[1], traz[1], moca, robe)


# ------------------------------ what they hold, what stands between them ------------------------------
def flor_na_mao(L, G, k=.12, a=.3, cor='azul', cabo=.17, tomba=.12):
    """An open lotus on its long stalk, that bends from the hand."""
    x, y = G; P = ab([(x - cos(a) * cabo * .75, y - sin(a) * cabo * .75 - tomba * .30), (x, y), (x + cos(a) * cabo, y + sin(a) * cabo + tomba * .10)], 8); L.linha(P, [.010, .009, .010], '#3f7a45', .5); q = L.em(P[-1][0], P[-1][1], k, a - pi / 2 + .1); q.z0 = L.z0 + .016; lotus(q, cor, 9, .95, True)


def alaude(w):
    """The lute held across the body: a long neck, a small sound box of skin and wood, its cord with a tassel."""
    a = .30; c = w.em(-.060, .058, 1., a); ln = (.0050, '#24130c'); c.forma(mo.fita([(.05, .0), (.50, .0)], [.015, .012]), '#6e4226', .022, .004, .007, linha=ln); [c.linha([(.10, d), (.485, d * .7)], .0018, '#f3e8c9', .4) for d in (-.004, .002)]; c.forma(cv([(.085, .0), (.070, .040), (.0, .056), (-.075, .048), (-.105, .0), (-.075, -.048), (.0, -.056), (.070, -.040)], 6), ('#d8a868', '#a86f3a', (-.02, .02), .10), .024, .007, .03, linha=ln); [c.mancha(bola(x, y, .008), '#5a3420') for x, y in ((-.03, .022), (.02, .024), (-.03, -.024), (.02, -.026))]; [c.linha([(-.09, d), (.10, d)], .0018, '#fdf5df', .3) for d in (-.004, .002)]
    for x in (.482, .452): c.linha(ab([(x, -.004), (x + .012, -.05), (x + .002, -.10)]), .0040, VERM, .3); c.forma(cv([(x - .008, -.098), (x + .012, -.098), (x + .010, -.135), (x - .008, -.135)], 3), OCRE, .023, .002, .006, linha=(.0035, RUBRO))


def flauta(w, a1=-.42, a2=-.58):
    """Two reeds from one mouth."""
    o = np.array([.066, .327]); [w.forma(mo.fita([o, o + np.array([cos(a), sin(a)]) * .36], [.0115, .0135]), '#d3a860', .0225, .004, .006, linha=(.0040, '#4a2c18')) for a in (a1, a2)]; [w.linha([o + np.array([cos(a), sin(a)]) * t - np.array([-sin(a), cos(a)]) * .006, o + np.array([cos(a), sin(a)]) * t + np.array([-sin(a), cos(a)]) * .006], .0035, '#7a4a24', .4) for a in (a1, a2) for t in (.10, .17, .24, .31)]


def gato_sentado(L, cor=('#d9b27a', '#f1e2c0'), fita_=VERM):
    """The cat under the chair, sitting, its tail round its feet: long legs, a small head held high."""
    RIS = '#5a3522'; ln = (.022, RUBRO)
    L.forma(mo.fita(ab([(-.26, .10), (-.12, .012), (.10, -.004), (.34, .012), (.47, .055)], 8), [.075, .080, .072, .060, .030]), cor[0], .003, .004, .02 * L.k * 3, linha=ln); [L.linha([(x, -.035), (x + .02, .045)], .022, RIS) for x in (-.05, .07, .19, .31, .41)]
    b = cv([(.165, 1.00), (.205, .915), (.285, .880), (.345, .835), (.418, .775), (.432, .740), (.400, .712), (.335, .692), (.285, .655), (.262, .575), (.290, .480), (.285, .355), (.268, .200), (.278, .085), (.345, .062), (.372, .030), (.355, .004), (.200, .004), (.188, .10), (.172, .25), (.120, .31), (.095, .20), (.150, .085), (.205, .055), (.205, .010), (-.05, .002), (-.215, .015), (-.300, .105), (-.310, .245), (-.255, .410), (-.160, .555), (-.065, .665), (.010, .760), (.040, .850), (.038, 1.005), (.095, .935)], 6); L.forma(b, (*cor, (-.1, .5), (.30, .25)), .008, .006, .05 * L.k * 2, linha=ln)
    with L.dentro(b):
        for P in ([(-.28, .42), (-.17, .40), (-.09, .33)], [(-.33, .32), (-.21, .31), (-.12, .25)], [(-.20, .54), (-.09, .50), (-.02, .43)], [(-.09, .66), (.01, .60), (.06, .53)], [(-.33, .20), (-.24, .20), (-.17, .16)], [(.10, .86), (.15, .82), (.17, .77)], [(.06, .80), (.13, .755), (.17, .71)], [(.30, .42), (.24, .40), (.19, .41)], [(.29, .30), (.24, .28), (.19, .29)], [(.29, .18), (.24, .165), (.19, .17)]): L.linha(ab(P), [.012, .030, .006], RIS)
        L.mancha(cv([(.15, .97), (.155, .90), (.205, .885)], 3), '#c0705c')
    L.linha(ab([(-.10, .34), (.04, .27), (.07, .15), (.0, .07), (-.06, .055)], 7), [.006, .020, .012], RUBRO, .5); L.linha(ab([(.265, .60), (.20, .57), (.09, .625)]), .050, fita_, .5); L.risco(b, *ln); _olho(L, .285, .800, .026, '#7f8f3c', '#efe0a0'); L.linha(ab([(.418, .745), (.375, .735), (.345, .748)]), .012, RUBRO); L.mancha(cv([(.410, .785), (.436, .765), (.415, .752)], 3), '#8f4a38'); [L.linha([(.385, .742), (.53, .755 + d)], [.008, .003], '#6e5a40') for d in (-.05, .0, .04)]; [L.linha([(x, .035), (x + .008, .006)], .010, RUBRO) for x in (.29, .325, .13, .165)]


def anfora(L, tipo=0, x=0.):
    """A tall jar on its ring of reed, its painted petals, a wreath about its shoulder, a bung of clay. A unit high."""
    c = L.em(x, .0); ln = (.014, RUBRO); cor, som = ((ALVO, '#d8c69f'), ('#6d93b4', '#3f6488'), ('#cf8a58', '#9a5230'))[tipo]
    c.forma([(-.16, .0), (.16, .0), (.115, .15), (-.115, .15)], '#b98a4a', .004, .005, .02, linha=ln); [c.linha([(-.15 + i * .05, .0), (-.11 + i * .037, .15)], .008, '#6e4a24', .4) for i in range(7)]
    f = cv([(-.085, .955), (-.070, .900), (-.078, .830), (-.150, .745), (-.215, .610), (-.205, .440), (-.140, .260), (-.070, .115), (.0, .080), (.070, .115), (.140, .260), (.205, .440), (.215, .610), (.150, .745), (.078, .830), (.070, .900), (.085, .955)], 7); c.forma(f, (cor, som, (-.06, .6), (.22, .40)), .008, .010, .09 * L.k, linha=ln)
    with c.dentro(f):
        for y, k in ((.700, AZUL if tipo != 1 else GESSO), (.665, VERM), (.355, AZUL if tipo != 1 else GESSO)): c.linha(ab([(-.24, y + .020), (0, y - .015), (.24, y + .020)]), .016, k)
        for i in range(15): u = -1 + i / 7; X = sin(u * 1.35) * .218; q = c.em(X, .385, .245, -u * .08); q.forma(cv([(0, 1.), (.115 * cos(u), .55), (.085 * cos(u), .04), (-.085 * cos(u), .04), (-.115 * cos(u), .55)], 5), (AZUL2, '#e9dfc6')[i % 2] if tipo != 2 else ('#5a3a2a', '#e6c27a')[i % 2], .0085, .010, .09 * L.k, linha=(.024, RUBRO))
        [c.linha(ab([(-.24, y + .020), (0, y - .015), (.24, y + .020)]), .005, k) for y, k in ((.315, VERM), (.300, AZUL if tipo != 1 else GESSO), (.800, VERM), (.815, AZUL if tipo != 1 else GESSO))]
        c.linha(ab([(-.100, .72), (-.150, .60), (-.140, .47)]), [.004, .040, .004], '#fffaf0', alfa=.28)
    c.forma(cv([(-.098, .950), (.098, .950), (.080, 1.02), (.0, 1.055), (-.080, 1.02)], 5), '#a87850', .012, .008, .03, linha=ln); c.linha([(-.09, .962), (.09, .962)], .014, '#e6d4a4', .4)


def grinalda(L, P, r=.024, cores=('#4f7a45', GESSO, AZUL2, '#6f9a58', VERM2, OCRE2), z=.020):
    """A garland of petals sewn along a line."""
    q = ab(P, 12); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); n = max(3, int(s[-1] / r * 1.45)); d = np.gradient(q, axis=0)
    for i in range(n): u = (i + .5) / n * s[-1]; o = [np.interp(u, s, q[:, j]) for j in (0, 1)]; a = atan2(np.interp(u, s, d[:, 1]), np.interp(u, s, d[:, 0])); h = L.em(o[0], o[1], r, a); h.forma(cv([(-.36, .55), (.36, .55), (.42, -.25), (0, -.85), (-.42, -.25)], 4), cores[i % len(cores)], z, .003, .008, linha=(.13, RUBRO))


def mesa(L, seed=0, alt=.40):
    """The small table heaped for two: bread, figs, a bunch of grapes over the edge, a gourd, lotus laid across the top."""
    g = np.random.default_rng(seed); ln = (.0055, RUBRO); mad = '#7a4a2a'
    L.forma(cv([(-.030, alt), (-.020, alt * .55), (-.028, .10), (-.095, .012), (-.095, .0), (.095, .0), (.095, .012), (.028, .10), (.020, alt * .55), (.030, alt)], 6), (mix(mad, '#c08a52', .35), mad, (-.02, .2), (.05, .2)), .005, .006, .02, linha=ln); L.linha([(-.024, alt * .62), (.024, alt * .62)], .010, OCRE2, .4)
    y = alt + .026; It = []
    fig = lambda x, y, r, c: (L.forma([(x - r * .30, y + r * .8), (x - r * .42, y + r * 1.38), (x - r * .12, y + r * 1.12), (x, y + r * 1.42), (x + r * .12, y + r * 1.12), (x + r * .42, y + r * 1.38), (x + r * .30, y + r * .8)], mix(c, '#5a2a1c', .3), .0135, .002, .006, linha=(.0040, RUBRO)), L.forma(bola(x, y, r * 1.02, r * .96), (mix(c, '#fff0d0', .30), mix(c, '#3a1a18', .22), (x - r * .3, y + r * .4), r * 1.5), .014, .005, .02, linha=(.0045, RUBRO)))
    pao = lambda x, y, a, c='#d39a54': (L.forma(cv([(x - a, y), (x - a * .8, y + a * .55), (x, y + a * .78), (x + a * .8, y + a * .55), (x + a, y), (x, y - a * .12)], 5), ('#ecc889', c, (x - a * .3, y + a * .5), a * 1.4), .013, .006, .025, linha=(.0045, RUBRO)), [L.linha(ab([(x + d * a - a * .12, y + a * .18), (x + d * a + a * .10, y + a * .58)]), .0035, '#8a5a30', .4) for d in (-.4, 0, .4)])
    pao(-.10, y, .060); pao(.03, y, .062, '#c98a48'); fig(.135, y + .030, .034, '#6d3658'); fig(.178, y + .026, .028, '#8a9a4a')
    L.forma(cv([(-.175, y + .050), (-.10, y + .092), (.0, y + .088), (.09, y + .060), (.16, y + .078), (.185, y + .100), (.13, y + .118), (.04, y + .128), (-.08, y + .142), (-.165, y + .110)], 6), ('#9cb466', '#4f7a45', (-.05, y + .14), (.0, y + .06)), .015, .006, .025, linha=ln); [L.linha(ab([(-.165 + 0 * i, y + .070 + i * .014), (-.03, y + .098 + i * .011), (.10, y + .076 + i * .012)]), .003, '#dfe0a0', .3) for i in range(3)]
    for x, c in ((-.115, '#a8432f'), (-.045, '#6d3658'), (.030, '#d9a441'), (.095, '#a8432f')): fig(x, y + .170, .034, c)
    L.forma(caixa(-.200, alt, .200, alt + .024), mix(mad, '#c08a52', .25), .016, .004, .008, linha=ln); L.linha([(-.195, alt + .012), (.195, alt + .012)], .004, OCRE2)
    q = L.em(-.165, alt + .040, .165); q.z0 = L.z0 + .006; cacho(q, g, UVA, 1., .40, .012, .088); q = L.em(-.165, alt + .048, .052, 2.6); q.z0 = L.z0 + .024; folha_videira(q, g, *VERDES[1], linha=.05, fina=False)
    for x, a, c in ((.150, -1.15, 'azul'), (-.02, -1.35, 'rosa')): L.linha(ab([(x - .15, y + .196), (x - .07, y + .214), (x, y + .206)]), .008, '#4f7a45', .5); q = L.em(x, y + .204, .092, a); q.z0 = L.z0 + .016; lotus(q, c, 7, .85, False)


# ------------------------------ the two lengths of the feast ------------------------------
L_FESTA, H_FESTA, CH = 6.4, 1.50, .085


def quadro(ppm, seed):
    """The ground they all share: the cool wall, the red foot and the line they stand on, the ladder above, the vine that runs over the guests."""
    h = H_FESTA; T = Tela(L_FESTA, h, 2048, int(round(ppm * h)) * (2 if MEIO else 1), '#c3ccba', 2, True, False, seed, .76); T.pena = .30; g = np.random.default_rng(seed); w = T.w
    T.mancha(caixa(-1, 0, 9, h), ('#b6c2b0', '#ccd2bd', (0, .1), (0, 1.2))); T.forma(caixa(-1, -.1, 9, CH - .022), '#7d3324', .010, .003, .010, tom=0); T.forma(caixa(-1, CH - .022, 9, CH - .008), '#eadfc5', .009, .002, .005, tom=0); T.linha([(-.1, CH - .004), (9, CH - .004)], .007, RUBRO, .5); T.linha([(-.1, .028), (9, .028)], .006, OCRE2)
    escada(T, h - .062, h - .010, .094, ('#3a5a86', '#a65a40', '#5c8a64', '#d3aa5c'), .006); T.forma(caixa(-1, h - .010, 9, h + .1), '#7d3324', .010, .002, .006, tom=0)
    X = np.linspace(-.4, w + .4, 220); b = np.stack([X, 1.345 + .026 * np.sin(2 * pi * 5 * X / w) + .010 * np.sin(2 * pi * 13 * X / w + 1)], 1); T.forma(mo.fita(b, .017, (0, 0)), '#8a6a3a', .006, .006, .008, linha=(.0040, RUBRO)); T.linha(b + [0, .003], .0035, '#d8bd80', alfa=.8)
    n = 34; Y = lambda x: float(np.interp(x, X, b[:, 1]))
    for i in range(n):
        x = (i + .5) * w / n + g.uniform(-.03, .03); c = i % 3; s = 1 if i % 2 else -1; q = np.random.default_rng(seed * 40 + i)
        if c == 1: k = g.uniform(.135, .165); T.linha(ab([(x - .012, Y(x)), (x, Y(x) - .018)]), .006, '#6d5a34'); L = T.em(x, Y(x) - .012, k, g.normal(0, .06)); L.z0 = .006; cacho(L, q, UVA if i % 4 else UVA2, 1., .36, .008, .105)
        else: L = T.em(x + s * .010, Y(x) + (.012 if c == 0 else -.010), g.uniform(.070, .088), (0 + s * .5) if c == 0 else pi - s * .55); L.z0 = .010; folha_videira(L, q, *VERDES[int(g.integers(5))], linha=.045, z=.003, fina=True)
        if c == 2: gavinha_(T, x, Y(x), -1.2 * s, .10, q, '#6f8a3c', .0042)
    return T, g


ROSA, ACAFRAO, CEU_ = '#eccdb4', '#ecd29a', '#d5dcd2'  # (three robes that are not white: madder, saffron, the palest blue)


def jarros(T, onde):
    """Tall jars in a row, a garland from neck to neck."""
    J = [(T.em(x, CH, k), t) for x, k, t in onde]; [anfora(j, t) for j, t in J]; Q = T.em(0, 0)
    for (a, _), (b, _) in zip(J[:-1], J[1:]): p, q = a.p([(.10, .80)])[0], b.p([(-.10, .80)])[0]; grinalda(Q, [p, (p[0] * .75 + q[0] * .25, min(p[1], q[1]) - .070), ((p[0] + q[0]) / 2, min(p[1], q[1]) - .095), (p[0] * .25 + q[0] * .75, min(p[1], q[1]) - .070), q], .024, z=.022)


def convivas(T):
    """The first length: two on one seat and the cat under it; the girl who brings the wreath; friends who pass each other the lotus over the heaped table."""
    E = lambda x, k=1.30, v=False: T.em(x, CH, k, 0, v); S = lambda x, k=1.14, v=False: T.em(x, CH, k, 0, v)
    # a man and his wife, her hand upon his shoulder
    a, m = E(.36), E(.64); m.z0 = .012; sentada(a, True, ((.120, .545), (.225, .440)), ('punho', 'aberta'), (None, -.1), (-1, -1), (1, 1), (None, None), 'rosa', TURQ, '#2f6f8e', x1=.42, trelica=False, robe=ACAFRAO, antes=lambda L: gato_sentado(L.em(.088, .002, .205)))
    sentada(m, False, ((.330, .620), (.220, .425)), ('oferta', 'aberta'), (1.0, -.15), (-1, -1), (1, 1), (lambda q, G: flor_na_mao(q, G, .130, 1.75, 'azul', .115, .03), None), None, VERM, VERM, False); mao(m, (-.128, .622), -.42, 'aberta', PELE_M, .040)
    mesa(E(1.42, 1.12), 3)
    # the girl who serves, a wreath over her arm, a bowl held out to them
    def tigela(q, G): x, y = G[0] + .012, G[1] - .070; q.forma(cv([(x - .080, y + .075), (x - .053, y + .023), (x, y), (x + .053, y + .023), (x + .080, y + .075), (x, y + .067)], 5), ('#7fa6c0', '#33587f', (x - .04, y + .05), (x + .05, y + .01)), .012, .006, .02, linha=(.005, RUBRO)); q.linha(ab([(x - .077, y + .075), (x, y + .066), (x + .074, y + .075)]), .007, '#e6d4a4', .4); lotus(q.em(x - .022, y + .075, .078, .2), 'azul', 7, .9, False); lotus(q.em(x + .026, y + .075, .070, -.25), 'branco', 7, .9, False)
    de_pe(S(2.12, 1.14, True), True, ((.265, .700), (.140, .505)), ('aberta', 'punho'), (.10, -.35), (-1, -1), (1, 1), (tigela, lambda q, G: grinalda(q, [(G[0] - .02, G[1] + .01), (G[0] - .080, G[1] - .065), (G[0] - .075, G[1] - .165), (G[0] - .015, G[1] - .215), (G[0] + .043, G[1] - .160), (G[0] + .040, G[1] - .060), (G[0] - .01, G[1] + .01)], .024, z=.028)), None, VERM, .03)
    # two friends: one turns with the open flower, the other leans to it
    sentada(E(2.80), True, ((.375, .600), (.215, .420)), ('oferta', 'aberta'), (.45, -.20), (-1, -1), (1, 1), (lambda q, G: flor_na_mao(q, G, .135, .80, 'azul', .12, .03), None), 'azul', VERM, '#a4452c')
    mesa(E(3.52, 1.06), 7, .37)
    sentada(E(4.24, 1.30, True), True, ((.350, .560), (.300, .455)), ('aberta', 'oferta'), (.55, 1.1), (-1, -1), (1, 1), (None, lambda q, G: flor_na_mao(q, G, .115, 1.45, 'branco', .10, .03)), 'rosa', AZUL2, '#3f7d4e', tomba=-.05, robe=ROSA)
    # the one behind looks back, and the wine stands beside
    sentada(E(5.02, 1.30, True), False, ((.310, .470), (-.215, .505)), ('aberta', 'aberta'), (-.1, 2.6), (-1, 1), (1, -1), (None, None), None, TURQ, VERM, tras=True)
    jarros(T, ((5.60, .60, 1), (5.90, .68, 0), (6.20, .60, 2)))


def musica(T):
    """The second: the lute, the two with their pipes, the one who sings and beats the time; the jars; those who listen."""
    E = lambda x, k=1.30, v=False: T.em(x, CH, k, 0, v); S = lambda x, k=1.17, v=False: T.em(x, CH, k, 0, v)
    jarros(T, ((.24, .60, 2), (.55, .68, 1)))
    de_pe(S(1.14), True, ((.246, .700), (-.055, .672)), ('punho', 'corda'), (1.15, -.12), (-1, -1), (1, 1), (None, None), 'azul', VERM, .10, tras=True, entre=alaude, tomba=.04, robe=ACAFRAO)
    de_pe(S(1.88), True, ((.240, .815), (.170, .785)), ('sopro', 'sopro'), (-.15, -.2), (-1, -1), (1, 1), (lambda q, G: flauta(q), None), 'rosa', TURQ, .07)
    de_pe(S(2.42, 1.13), True, ((.235, .820), (.180, .795)), ('sopro', 'sopro'), (-.10, -.12), (-1, -1), (1, 1), (lambda q, G: flauta(q, -.36, -.50), None), 'azul', '#3f7d4e', .10, robe=CEU_)
    de_pe(S(2.98), False, ((.245, .735), (.200, .690)), ('aberta', 'aberta'), (1.05, .80), (-1, -1), (1, -1), (None, None), None, VERM, .04, canta=True, tomba=.06)
    mesa(E(3.64, 1.10), 11)
    sentada(E(4.34, 1.30, True), False, ((.330, .610), (.215, .420)), ('oferta', 'aberta'), (.95, -.2), (-1, -1), (1, 1), (lambda q, G: flor_na_mao(q, G, .125, 1.7, 'azul', .11, .03), None), None, AZUL2, '#2f6f8e', trelica=False, antes=lambda L: pousa(L.em(.045, .045, .235), 'ganso', 'anda'))
    sentada(E(5.08, 1.30, True), True, ((.300, .455), (-.235, .560)), ('aberta', 'oferta'), (-.12, 2.35), (-1, 1), (1, -1), (None, lambda q, G: flor_na_mao(q, G, .125, 2.30, 'rosa', .11, .03)), 'azul', VERM, '#3f7d4e', tras=True)
    sentada(E(5.92, 1.30, True), True, ((.355, .560), (.215, .420)), ('aberta', 'aberta'), (.45, -.2), (-1, -1), (1, 1), (None, None), 'branco', TURQ, VERM, robe=ROSA)


def faixa_(cena, seed):
    def faz(ppm):
        T, g = quadro(ppm, seed); cena(T); T.niv = [v * 1.6 for v in T.niv]; F = T.folha(corte=.0012, vario=.07); return tempo(F, .12, .018, .05, '#d6caa6', .35)
    return faz


def festa(P): return of.empilha([('festa', H_FESTA, faixa_(convivas, 51)), ('festa-2', H_FESTA, faixa_(musica, 58))], 1024, L_FESTA, 'festa', P)


# ------------------------------ the study's shelf ------------------------------
MAD, MAD2, MADL, LN = '#8a5630', '#5a3520', '#b98350', '#24130c'


def _madeira(T, x0, y0, x1, y1, z, cor=MAD, g=None, deitada=True, linha=.004):
    """A board: its grain in long uneven lines with a knot, its edge lit."""
    g = g or np.random.default_rng(3); a = caixa(x0, y0, x1, y1); T.forma(a, cor, z, .006, .010, linha=(linha, LN))
    with T.dentro(a):
        n = max(3, int(((y1 - y0) if deitada else (x1 - x0)) / .0075))
        for i in range(n):
            t = (i + g.uniform(.2, .8)) / n; q = np.linspace(-.02, 1.02, 40); o = np.cumsum(g.normal(0, .0006, 40)); o -= np.linspace(o[0], o[-1], 40); P = np.stack([x0 + (x1 - x0) * q, y0 + (y1 - y0) * t + o], 1) if deitada else np.stack([x0 + (x1 - x0) * t + o, y0 + (y1 - y0) * q], 1); T.linha(P, g.uniform(.0012, .0030), mix(cor, LN, g.uniform(.25, .6)) if i % 3 else mix(cor, '#f0cf9a', .35), .5, alfa=.7)
        T.linha([(x0, y1 - .004), (x1, y1 - .004)] if deitada else [(x0 + .004, y0), (x0 + .004, y1)], .0035, mix(cor, '#f6dcae', .55), alfa=.8)


def rolo_topo(T, x, y, r, g, z=.02, selo=False):
    """A roll of papyrus seen by its end: the coil, the hollow heart."""
    c = T.em(x, y, r, g.uniform(-3, 3)); t = g.uniform(-.12, .12); cor = ('#e6cf9c', '#dcc08a', '#efdcb0', '#d2b27a')[int(g.integers(4))]; c.forma(bola(0, 0, 1., .97 + t * .3), (mix(cor, '#fff4d6', .4), mix(cor, '#7a5a34', .30), (-.3, .4), 1.6), z, .006, .012, linha=(.09, '#4a3018')); a = np.linspace(0, 2 * pi * 3.4, 90); c.linha(np.stack([np.cos(a), np.sin(a)], 1) * (.86 - .62 * a[:, None] / a[-1]), .075, '#7a5a34', .8); c.mancha(bola(.02, 0, .17), '#3a2414')


def rolo(T, x0, x1, y, r, g, z=.02, cor='#e6cf9c', fita_=VERM):
    """A roll lying along the shelf: its lip, its string, its seal of clay."""
    t = np.linspace(pi / 2, -pi / 2, 9); a = np.concatenate([np.stack([x1 + r * .34 * np.cos(t), y + r * np.sin(t)], 1), np.stack([x0 - r * .34 * np.cos(-t), y + r * np.sin(-t)], 1)]); T.forma(a, (mix(cor, '#fff6dc', .45), mix(cor, '#7a5a34', .45), (0, y + r * .6), (0, y - r)), z, .008, .02, linha=(.0038, '#4a3018')); T.linha(ab([(x0 + .004, y + r * .25), ((x0 + x1) / 2, y + r * .32 + g.normal(0, .001)), (x1 - .004, y + r * .22)]), .0030, '#7a5a34', .8); [T.linha([(x0 + .01, y + d * r), (x1 - .01, y + d * r + g.normal(0, .001))], .0014, '#a8864e', .4, alfa=.6) for d in (-.6, -.3, .0, .55, .75)]
    e = T.em(x0, y, r); e.z0 = z; e.forma(bola(0, 0, .36, 1.), '#dcc08a', .001, .003, .006, linha=(.13, '#4a3018')); e.linha(ab([(-.20, 0), (0, .62), (.22, 0), (0, -.56), (-.10, 0), (.04, .24)]), .11, '#7a5a34', .7)
    for u in (x0 + (x1 - x0) * .55,): [T.linha(ab([(u + d, y - r), (u + d + .003, y), (u + d, y + r)]), .0042, fita_, .8) for d in (-.006, .004)]; T.linha(ab([(u, y - r * .1), (u + .012, y - r * .7), (u + .008, y - r * 1.35)]), .0032, fita_, .6); T.forma(bola(u, y - r * .05, .0125, .0105), ('#b0765a', '#7e4a34', (u - .004, y + .004), .016), z + .004, .004, .008, linha=(.0030, LN)); T.linha(ab([(u - .006, y - .002), (u, y + .004), (u + .006, y - .001)]), .0022, '#5e3324', .7)


def arca(T, x, w, h, g, tipo=0, z=.012, y=.045):
    """A little chest on its feet: frame, inlaid panels, a lid (0 gabled, 1 flat with a knob, 2 a rounded one), the string that ties knob to knob."""
    ln = (.0045, LN); c0 = (MADL, '#a4683a', '#d9b27a')[tipo]; hb = h * (.62 if tipo == 0 else .72 if tipo == 2 else .84); x0, x1 = x - w / 2, x + w / 2
    for u in (x0 + .012, x1 - .012): T.forma(caixa(u - .012, y, u + .012, y + .03), MAD2, z, .003, .006, linha=ln)
    _madeira(T, x0, y + .020, x1, y + hb, z + .004, c0, g); n = (3, 1, 2)[tipo]; m = .022; W = (w - m * (n + 1)) / n
    for i in range(n):
        a, b = x0 + m + i * (W + m), y + .020 + m; q = (a, b, a + W, y + hb - m * .9); T.forma(caixa(*q), ('#2f4f7a', '#ecdfc0', '#7d3324')[tipo], z + .002, .004, .006, linha=ln)
        with T.dentro(caixa(*q)):
            hx, hy = (q[0] + q[2]) / 2, (q[1] + q[3]) / 2
            if tipo == 0: L = T.em(hx, q[1] + .010, (q[3] - q[1]) * .86); L.z0 = z + .006; lotus(L, ('branco', 'rosa', 'branco')[i], 7, .95, False)
            elif tipo == 1:
                for k in range(int(W / .034) + 1): u = a + .017 + k * .034; T.mancha(cv([(u, q[1] + .004), (u + .015, hy), (u, q[3] - .004), (u - .015, hy)], 1), (VERM, AZUL, '#3f7d4e')[k % 3]); T.linha([(u + .017, q[1]), (u + .017, q[3])], .0030, MAD2, .5)
            else: [T.linha([(a - .02 + k * .024, q[1]), (a + .03 + k * .024, q[3])], .0055, '#e6d0a0', .6) for k in range(-3, 12)]; [T.linha([(a + .03 + k * .024, q[1]), (a - .02 + k * .024, q[3])], .0055, '#e6d0a0', .6) for k in range(-3, 12)]
    t = y + hb
    if tipo == 0:
        P = [(x0 - .012, t), (x1 + .012, t), (x1 - w * .16, y + h), (x0 + w * .16, y + h)]; T.forma(P, (MADL, MAD, (0, y + h), (0, t)), z + .010, .008, .012, linha=ln)
        with T.dentro(P): [T.linha([(x0 - .02 + d * w * .16 * 1, t + d * (h - hb)), (x1 + .02, t + d * (h - hb))], .004, k, .5) for d, k in ((.22, OCRE2), (.34, AZUL), (.80, OCRE2))]
    elif tipo == 1: _madeira(T, x0 - .008, t, x1 + .008, t + .020, z + .010, mix(c0, '#fff0d0', .15), g)
    else: P = [(x + (w / 2 + .007) * cos(v), t + (h - hb) * sin(v) ** .6) for v in np.linspace(0, pi, 41)]; T.forma(P, (mix(c0, '#fff0d0', .3), c0, (0, y + h), (0, t)), z + .010, .010, .03, linha=ln); T.linha([(x0, t + .008), (x1, t + .008)], .005, VERM, .5)
    k0, k1 = (x, y + hb * .60), (x, t + .012 if tipo else t + (h - hb) * .5)
    for k in (k0, k1): T.forma(bola(*k, .0115, .0105), ('#f0dcb0', '#c08a4a', (k[0] - .004, k[1] + .004), .014), z + .016, .005, .008, linha=(.0032, LN))
    [T.linha(ab([k0, (x + d, (k0[1] + k1[1]) / 2), k1]), .0030, '#efe0bd', .8) for d in (-.007, .006)]


def pote(T, x, w, h, g, tipo=0, z=.012, y=.045):
    """A stoppered jar of the shelf: alabaster with its veins, clay with its painted wreath, a squat one, a tall one with a mouth tied in leather."""
    ln = (.0045, LN); w = w / 2; perfil = ([(.55, 0), (.86, .10), (1., .34), (.96, .62), (.74, .80), (.52, .86), (.50, .95), (.66, 1.)], [(.38, 0), (.70, .12), (1., .42), (.98, .66), (.66, .82), (.46, .88), (.46, .96), (.60, 1.)], [(.62, 0), (.96, .22), (1., .48), (.80, .74), (.58, .84), (.72, 1.)])[tipo % 3]; f = cv([(x + u * w, y + v * h) for u, v in perfil] + [(x - u * w, y + v * h) for u, v in perfil[::-1]], 6); cor = ('#eadcb8', '#c98050', '#5f86a8')[tipo % 3]
    T.forma(f, (mix(cor, '#fff8e6', .35), mix(cor, '#4a3020', .35), (x - w * .4, 0), (x + w, 0)), z, .012, w * .9, linha=ln)
    with T.dentro(f):
        if tipo % 3 == 0: [T.linha(ab([(x - w, y + h * v + g.normal(0, .004)), (x - w * .3, y + h * v + .010 + g.normal(0, .005)), (x + w * .4, y + h * v - .004 + g.normal(0, .005)), (x + w, y + h * v + .008)], 8), g.uniform(.0025, .008), ('#cbb07a', '#f8f0da', '#d9c08c')[i % 3], .2, alfa=.8) for i, v in enumerate(np.linspace(.08, .80, 10))]
        else:
            k = AZUL if tipo % 3 == 1 else GESSO; [T.linha(ab([(x - w * 1.1, y + h * v + .004), (x, y + h * v - .005), (x + w * 1.1, y + h * v + .004)]), o, c, .4) for v, o, c in ((.74, .006, k), (.70, .003, VERM), (.36, .006, k))]
            for i in range(9): u = -1 + i * .25; L = T.em(x + sin(u * 1.3) * w * .98, y + h * .385, h * .29, -u * .08); L.z0 = z + .002; L.forma(cv([(0, 1.), (.17 * cos(u), .5), (.10 * cos(u), .02), (-.10 * cos(u), .02), (-.17 * cos(u), .5)], 4), ((GESSO, AZUL2), ('#3f6488', '#e9dfc6'))[tipo % 3 - 1][i % 2], .001, .003, .01, linha=(.045, LN))
        T.linha(ab([(x - w * .50, y + h * .72), (x - w * .76, y + h * .50), (x - w * .66, y + h * .26)]), [.002, w * .16, .002], '#fffaf0', alfa=.35)
    r = perfil[-1][0] * w
    if tipo % 2: T.forma(cv([(x - r * 1.12, y + h - .012), (x - r * .9, y + h + .012), (x, y + h + .026), (x + r * .9, y + h + .012), (x + r * 1.12, y + h - .012), (x, y + h - .018)], 5), '#b98a5e', z + .008, .006, .012, linha=ln); T.linha(ab([(x - r * 1.05, y + h - .008), (x, y + h - .014), (x + r * 1.05, y + h - .008)]), .0045, '#efe0bd', .8)
    else: T.forma(cv([(x - r * 1.05, y + h - .004), (x - r * .92, y + h + .012), (x - .010, y + h + .016), (x - .008, y + h + .034), (x + .008, y + h + .034), (x + .010, y + h + .016), (x + r * .92, y + h + .012), (x + r * 1.05, y + h - .004)], 4), mix(cor, '#fff8e6', .25), z + .008, .005, .010, linha=ln)


def _gavetas(ppm):
    """4.0 × 0.45: a shelf of the study painted on its wall — chests, rolls, jars, the scribe's things, each with its shadow on the dark behind."""
    W, H = 4.0, .45; T = Tela(W, H, 2048, int(round(ppm * H)) * (2 if MEIO else 1), '#7a5236', 2, True, False, 61, ppm * W / 2048); T.pena = .25; g = np.random.default_rng(8)
    T.mancha(caixa(-1, 0, 5, H), ('#8c6242', '#583722', (0, .10), (0, .42))); [T.linha([(-1, y), (5, y + g.normal(0, .001))], .0022, '#432716', .6, alfa=.7) for y in (.14, .235, .33)]; S = lambda a: sombra(T, a, .022, -.012, .012, .55, '#1e0f08'); y0 = .045
    T.forma(caixa(-1, -.05, 5, y0 - .014), MAD, .012, .003, .006, tom=0); X = np.linspace(-.1, 4.1, 400)
    # the things, bay by bay: (0.05–1.33), (1.41–2.47), (2.55–3.95)
    def pilha(x, n, r, base=y0, ate=9):
        q = [(x + (i - (n - j - 1) / 2) * r * 2.02, base + r + j * r * 1.74) for j in range(min(n, ate)) for i in range(n - j)]; S(une(*[bola(a, b, r * 1.02) for a, b in q])); [rolo_topo(T, a + g.normal(0, .001), b, r * g.uniform(.93, 1.02), g, .010) for a, b in q]
    def poe(faz, x, w, h, t, z=.012): S(caixa(x - w / 2, y0, x + w / 2, y0 + h * .93)); faz(T, x, w, h, g, t, z)
    poe(arca, .29, .37, .275, 0); pilha(.665, 4, .0405); poe(pote, .945, .150, .245, 0); poe(pote, 1.075, .115, .165, 2, .018); S(caixa(1.15, y0, 1.32, .13)); [rolo(T, 1.165 + d, 1.305 + d, y, .0225, g, .012, c, k) for y, d, c, k in ((y0 + .023, .0, '#e6cf9c', VERM), (y0 + .069, -.006, '#d9bd84', TURQ), (y0 + .114, .006, '#efdcb0', VERM))]
    poe(pote, 1.52, .150, .290, 1); poe(pote, 1.665, .130, .200, 0, .018)
    # a basket of palm with its lid, the coils sewn; rolls standing in a case of leather; the palette leaning
    x = 1.90; f = cv([(x - .095, y0), (x - .135, y0 + .07), (x - .125, y0 + .150), (x + .125, y0 + .150), (x + .135, y0 + .07), (x + .095, y0)], 6); S(f); T.forma(f, ('#dcb870', '#a87c3c', (x - .05, 0), (x + .14, 0)), .012, .012, .06, linha=(.0045, LN))
    with T.dentro(f):
        for j in range(8): Y = y0 + .010 + j * .019; T.linha(ab([(x - .15, Y + .003), (x, Y - .005), (x + .15, Y + .003)]), .0035, '#6e4a20', .9); [T.linha([(x - .14 + i * .0135 + (j % 2) * .006, Y + .003), (x - .135 + i * .0135 + (j % 2) * .006, Y + .016)], .0040, (('#e9cf92', '#c59a52', VERM2) if j in (3, 4) else ('#e9cf92', '#c59a52', '#c59a52'))[(i + j) % 3], .5) for i in range(22)]
    f = cv([(x - .140, y0 + .148), (x - .110, y0 + .190), (x, y0 + .222), (x + .110, y0 + .190), (x + .140, y0 + .148), (x, y0 + .140)], 6); T.forma(f, ('#e6c684', '#b08442', (x - .05, y0 + .2), (x + .13, y0 + .15)), .020, .010, .04, linha=(.0045, LN))
    with T.dentro(f): [T.linha(ab([(x - .15, y0 + .150 + j * .017), (x, y0 + .152 + j * .019), (x + .15, y0 + .150 + j * .017)]), .0032, '#6e4a20', .9) for j in range(1, 4)]; [T.linha([(x + d * .5, y0 + .22), (x + d, y0 + .14)], .0030, '#8a6228', .4) for d in np.linspace(-.13, .13, 11)]
    T.forma(bola(x, y0 + .228, .014, .012), '#c59a52', .024, .005, .010, linha=(.004, LN))
    x = 2.17; q = [(x + d, y0 + h_, a) for d, h_, a in ((-.052, .262, .10), (-.020, .300, .03), (.016, .275, -.05), (.050, .305, -.12))]; S(une(*[mo.fita([(u, y0 + .1), (u - sin(a) * .1, h_)], .042) for u, h_, a in q]))
    for u, h_, a in q:
        t = np.array([u - sin(a) * .13, h_]); T.forma(mo.fita([(u, y0 + .05), t], [.040, .040], (0, 0)), ('#efdcb0', '#b8935a', (u - .012, 0), (u + .02, 0)), .010, .008, .02, linha=(.0038, LN)); L = T.em(*t, .0205, a); L.forma(bola(0, 0, 1., .52), '#e6cf9c', .012, .003, .006, linha=(.17, LN)); L.linha(ab([(-.6, .0), (0, .32), (.62, .0), (0, -.26), (-.3, 0), (.2, .08)]), .10, '#7a5a34', .6); T.linha(ab([(t[0] - .022, t[1] - .045), (t[0], t[1] - .050), (t[0] + .022, t[1] - .044)]), .0045, VERM, .7)
    f = cv([(x - .068, y0), (x - .088, y0 + .148), (x, y0 + .140), (x + .088, y0 + .148), (x + .068, y0)], 3); T.forma(f, ('#a8573a', '#6e3020', (x - .03, 0), (x + .09, 0)), .020, .010, .05, linha=(.0048, LN))
    with T.dentro(f): [T.linha(ab([(x - .1, y0 + v + .004), (x, y0 + v - .004), (x + .1, y0 + v + .004)]), o, c, .5) for v, o, c in ((.128, .007, OCRE2), (.112, .003, GESSO), (.030, .007, OCRE2), (.046, .003, GESSO))]; [T.forma(cv([(x + d, y0 + .055), (x + d + .017, y0 + .080), (x + d, y0 + .105), (x + d - .017, y0 + .080)], 1), ('#d9a441', TURQ)[i % 2], .022, .002, .004, linha=(.003, LN)) for i, d in enumerate((-.055, -.018, .019, .056))]
    L = T.em(2.392, y0 + .002, 1., -.17); f = L.p(caixa(-.030, .0, .030, .315)); S(f); c = L; c.forma(caixa(-.030, .0, .030, .315), (MADL, MAD, (-.02, 0), (.03, 0)), .016, .006, .008, linha=(.0045, LN)); c.forma(caixa(-.012, .05, .012, .195), MAD2, .010, .003, .004, linha=(.003, LN)); [c.linha([(d, .058), (d * 1.4, .225 + abs(d) * 3)], .0050, k, .8) for d, k in ((-.005, '#e6cf9c'), (.005, '#d2a860'))]; [c.mancha(bola(0, v, .0145, .013), k) or c.linha(bola(0, v, .0155, .014), .003, LN, .8) for v, k in ((.245, '#1a1213'), (.284, '#a4452c'))]
    # the last bay: the flat chest of diamonds, with rolls on it; a heap of rolls; the lattice chest; the little jars
    poe(arca, 2.79, .39, .165, 1); S(caixa(2.67, .20, 2.87, .29)); rolo(T, 2.665, 2.845, y0 + .159 + .0235, .0235, g, .022, '#efdcb0', TURQ); rolo(T, 2.690, 2.880, y0 + .159 + .068, .0215, g, .020, '#dcc08a', VERM); poe(pote, 3.085, .135, .205, 2); pilha(3.315, 4, .0385, ate=3); poe(arca, 3.62, .30, .245, 2); poe(pote, 3.865, .125, .270, 1)
    # the boards that hold it all
    for u, k in ((1.37, 1), (2.51, 2), (0., 3)): S(caixa(u - .030, 0, u + .030, H)); _madeira(T, u - .030, y0 - .02, u + .030, H, .030, MAD, np.random.default_rng(20 + k), False)
    sombra(T, caixa(0, .405, 4, .47), 0, -.018, .014, .6, '#1e0f08')
    for (a, b), z, c in (((.415, .4715), .036, '#96603a'), ((-.02, y0), .036, '#a06a40')):
        T.forma(caixa(-1, a, 5, b), c, z, .004, .008, tom=0)
        for i in range(int((min(b, H) - max(a, 0)) / .0056)): v = max(a, 0) + .003 + i * .0056; T.linha(np.stack([X, v + .0016 * np.sin(2 * pi * X / 4 * g.integers(1, 4) + g.uniform(0, 6)) + .0007 * np.sin(2 * pi * X / 4 * g.integers(6, 14) + g.uniform(0, 6))], 1), g.uniform(.0014, .0028), (mix(c, LN, .45), mix(c, LN, .25), mix(c, '#f0cf9a', .4))[i % 3], .6, alfa=.75)
        T.linha([(-1, a if a > 0 else b), (5, a if a > 0 else b)], .0050, LN, .5); T.linha([(-1, (a + .006) if a > 0 else b - .006), (5, (a + .006) if a > 0 else b - .006)], .0032, '#e0b47c', alfa=.7)
    if CRU: return cru(T, 'gavetas')
    F = T.folha(corte=.0010, vario=.08); return tempo(F, .06, .012, .06, '#b89468', .30)


def gavetas(P): return _gavetas(566) if CRU else of.empilha([('gavetas', .45, _gavetas)], 256, 4.0, 'gavetas', P)


# ------------------------------ the pool on the floor ------------------------------
def tanque_chao(P):
    """2.2 × 4.4: a long garden pool for the middle of a floor. From either long side the farther half stands upright: the reeds of the far bank, its ducks,
    its fish; in the middle the round leaves and the open flowers, that have no wrong side."""
    w, h = 2.2, 4.4; T = Tela(w, h, 1024, 2048, '#dfc78f', 2, False, False, 71, .62); T.pena = .30; g = np.random.default_rng(31); B = .40; X0, X1, Y0, Y1 = B, w - B, B, h - B
    for a, c in ((0, TINTA), (.012, VERM), (.044, '#efe2c4'), (.056, '#dcc48c')): T.forma(caixa(a, a, w - a, h - a), c, .0004, .0003, .003, tom=0)
    # the banks: clumps of papyrus, the lily and the poppy between, all outward
    bancos = [(w / 2, Y1, h, w, 0.), (w / 2, Y0, h, w, pi), (X1, h / 2, w, h, -pi / 2), (X0, h / 2, w, h, pi / 2)]
    for cx, cy, _, comp, a in bancos:
        n = int(round((comp - 2 * B + .12) / .128)); L0 = T.em(cx, cy, 1., a)
        for i in range(n):
            x = (i - (n - 1) / 2) * .128 + g.normal(0, .008); L = L0.em(x, .03, 1., g.normal(0, .04)); L.z0 = -.002; k = (i * 5 + int(a * 3)) % 7; t = g.uniform(.9, 1.1)
            if k in (0, 2, 4): L.linha(ab([(0, 0), (g.normal(0, .012), .12), (0, .205 * t)]), [.018, .014, .010], VERDE, .4); q = L.p([(0, .195 * t)])[0]; umbela(T, q[0], q[1], .100, a, 1., 1., .002, g)
            elif k in (1, 5): [L.linha(ab([(0, .0), (d * .5, .10), (d, .17)]), [.018, .022, .003], (VERDE2, VERDE)[d > 0], .5) for d in (-.058, .058)]; L.linha(ab([(0, 0), (.008, .12), (0, .205)]), .009, VERDE, .4); L.forma(cv([(0, .195), (.040, .212), (.054, .258), (.034, .279), (.017, .266), (0, .284), (-.017, .266), (-.034, .279), (-.054, .258), (-.040, .212)], 5), VERM2, .003, .001, .01, linha=(.0045, TINTA)); L.mancha(cv([(-.026, .213), (0, .224), (.026, .213), (.012, .201), (-.012, .201)], 4), '#3a1a1c'); [L.linha([(d * .5, .222), (d, .258)], [.003, .001], '#5e1f1a', .4) for d in (-.026, .0, .026)]
            elif k == 3: L.linha(ab([(0, 0), (-.01, .10), (0, .185)]), .010, VERDE, .5); q = L.em(0, .175, .090); q.z0 = .002; lotus(q, ('azul', 'rosa')[i % 2], 7, .95, False)
            else: [L.linha(ab([(0, 0), (d * .4, .12), (d, .235 - abs(d) * .4)]), [.012, .015, .002], VERDE2 if d > 0 else VERDE, .5) for d in (-.07, -.035, .0, .035, .07)]; [L.forma(bola(d, v, .020, .022), (OCRE2, OCRE, (d - .005, v + .006), .024), .004, .002, .012, linha=(.004, TINTA)) for d, v in ((-.030, .10), (.032, .115))]
        c = T.em(*[(X0, Y1), (X1, Y0), (X1, Y1), (X0, Y0)][bancos.index((cx, cy, _, comp, a))], 1., (pi / 4, -3 * pi / 4, -pi / 4, 3 * pi / 4)[bancos.index((cx, cy, _, comp, a))]); [c.linha(ab([(0, .03), (d * .45, .17), (d, .35 - abs(d) * .55)]), [.014, .018, .002], VERDE2 if i_ % 2 else VERDE, .5) for i_, d in enumerate(np.linspace(-.20, .20, 9))]
    # the kerb of pale stones, the water in its waves
    for a, c, z in ((-.075, TINTA, .001), (-.066, '#efe3c8', .003), (-.004, TINTA, .0), (.004, '#3d7f9c', -.004)): T.forma(caixa(X0 + a, Y0 + a, X1 - a, Y1 - a), c, z, .001, .004, tom=0)
    for x in np.arange(X0 - .066, X1 + .07, .152): [T.linha([(x, y - .031), (x, y + .031)], .0035, '#a08a62', .5) for y in (Y0 - .035, Y1 + .035)]
    for y in np.arange(Y0 - .066, Y1 + .07, .1515): [T.linha([(x - .031, y), (x + .031, y)], .0035, '#a08a62', .5) for x in (X0 - .035, X1 + .035)]
    ag = caixa(X0 + .008, Y0 + .008, X1 - .008, Y1 - .008)
    with T.dentro(ag): T.mancha(caixa(X0, Y0, X1, Y1), ('#4f93ac', '#2f6d8e', (w / 2, h / 2), 1.7)); ziguezague(T, X0 - .1, X1 + .1, Y0 + .01, Y1, .066, .115, .012, .0065, '#1f4d6c', 4, .8); ziguezague(T, X0 - .1, X1 + .1, Y0 + .043, Y1, .066, .115, .008, .003, '#9cc4cc', 9, .55)
    # the middle: leaves as round as plates, open flowers seen from above, buds
    def folha_(x, y, r, a): L = T.em(x, y, r, a); L.z0 = -.006; f = [(0, 0)] + [(cos(t) * (1 + .02 * sin(7 * t)), sin(t)) for t in np.linspace(.20, 2 * pi - .20, 34)]; L.forma(f, (('#96b86c', '#4c8a54', (0, 0), 1.), ('#b0bd6c', '#6b9450', (0, 0), 1.))[int(g.integers(2))], .003, .001, .02, linha=(.035, '#1d3a2c')); [L.linha([(.05 * cos(t), .05 * sin(t)), (.86 * cos(t), .86 * sin(t))], [.045, .012], '#d3dd9c', .4) for t in np.linspace(.5, 2 * pi - .5, 10)]
    def aberta(x, y, r, cor, a):
        c0, c1 = dict(azul=('#dfe3e6', '#3b63a0'), rosa=('#f2dcc6', '#b9604e'), branco=('#e2e2b8', '#f6f0de'))[cor]
        for k, (n, R, z, o) in enumerate(((9, 1., .0, 0), (9, .80, .002, .35), (7, .56, .004, .1))):
            for i in range(n): L = T.em(x, y, r * R, a + o + i * 2 * pi / n); L.z0 = z - .002; L.forma(cv([(0, .02), (.17, .40), (.13, .76), (0, 1.), (-.13, .76), (-.17, .40)], 5), ('#8fae6a', '#4f7a45', (0, .1), (0, 1.)) if k == 0 and i % 2 and cor != 'rosa' else (c0, c1, (0, .12), (0, .95)), .002, .002, .02, linha=(.026 / R, TINTA)); L.linha([(0, .3), (0, .85)], [.012, .03, .008], mix(c1, TINTA, .3), .3, alfa=.6)
        T.forma(bola(x, y, r * .17), (OCRE2, OCRE, (x, y), r * .2), .006, .003, .01, linha=(.004, TINTA)); [T.mancha(bola(x + cos(t) * r * .21, y + sin(t) * r * .21, r * .035), '#f0d27a') for t in np.linspace(0, 2 * pi, 13)[:-1]]
    for x, y, r, a in ((.98, 2.62, .175, 1.2), (1.27, 2.42, .150, -.6), (1.18, 2.02, .180, 3.9), (.93, 2.12, .140, 2.4), (1.24, 3.34, .150, .3), (.97, 3.50, .125, 2.6), (.95, 1.10, .155, 4.2), (1.22, .92, .125, -.4)): folha_(x, y, r, a)
    for x, y, r, c, a in ((1.10, 2.24, .195, 'rosa', .1), (1.12, 3.52, .150, 'azul', .2), (1.10, .96, .150, 'branco', .3)): aberta(x, y, r, c, a)
    for x, y, a, c in ((1.02, 1.62, .5, 'azul'), (1.20, 2.98, -2.7, 'rosa')): folha_(x, y, .095, a + 2); L = T.em(x + .02, y + .02, .17, a - 1.1); L.z0 = .002; botao(L, c)
    # fish and ducks along the two sides, each upright for who stands across the water
    D_, E_ = -pi / 2, pi / 2
    def nada(x, y, k, lado, t, v, o=0.): L = T.em(x, y, k, (D_ if lado > 0 else E_) + o, bool(v)); L.z0 = -.003; peixe(L, t)
    def pato(x, y, k, lado, t, v): L = T.em(x, y, k, D_ if lado > 0 else E_, bool(v)); L.z0 = -.003; pousa(L, t)
    pato(1.53, 3.05, .40, 1, 'marreco', 0); pato(1.55, 1.42, .38, 1, 'azul', 1); pato(.67, 1.66, .40, -1, 'arrabio', 0); pato(.65, 3.12, .38, -1, 'ganso', 1)
    for q in ((1.56, 2.36, .42, 1, 'tilapia', 1, .05), (1.60, 3.66, .36, 1, 'tainha', 0, -.05), (1.60, .72, .34, 1, 'tilapia', 0, .08), (1.44, 1.86, .27, 1, 'tainha', 0, .0), (.62, 2.38, .44, -1, 'tilapia', 1, -.05), (.60, .84, .38, -1, 'bagre', 0, .05), (.60, 3.72, .32, -1, 'tilapia', 0, .0), (.78, 2.86, .26, -1, 'tainha', 1, .06), (1.36, 2.80, .24, 1, 'tilapia', 0, .1), (.80, 1.34, .24, -1, 'tainha', 0, -.06)): nada(*q)
    for cx, cy, a in ((1.16, 1.46, 1.9), (1.02, 3.10, -1.2), (1.34, 1.16, 1.4)):       # (the fry, in their little shoals)
        for i in range(6): L = T.em(cx + g.normal(0, .055), cy + (i - 2.5) * .036, .085, a + g.normal(0, .18)); L.z0 = -.003; L.forma(cv([(.5, 0), (.2, .15), (-.25, .08), (-.5, .17), (-.42, 0), (-.5, -.17), (-.25, -.08), (.2, -.15)], 4), ('#e3d2a4', '#c98a3c', (0, -.1), (0, .15)), .002, .001, .004, linha=(.05, TINTA)); L.mancha(bola(.30, .03, .05), TINTA)
    T.niv = [v * .5 for v in T.niv]; T.red = [v * .45 for v in T.red]
    if CRU: return cru(T, 'tanque-chao')
    F = T.folha(corte=.0007, mao=.0002, vario=.10); return eg._sai(P, 'tanque-chao', tempo(F, .30, .035, .07, '#cdb98c', .30, .08), w, h)


# ------------------------------ the baboon of the scribes ------------------------------
def babuino(P):
    """1.16 × 1.16: he sits in the reeds under the full moon and looks over the scribe's shoulder — the mantle of long hair, the hands upon the knees."""
    w = 1.16; T = Tela(w, w, 512, 512, '#223a5c', 2, False, False, 90, .72); g = np.random.default_rng(90); BR, LNB = '#e9dcc0', '#1b1410'
    T.forma([(0, 0), (w, 0), (w, .16), (0, .16)], ('#2f6f7f', '#24506a', (0, .16), (0, 0)), .000, 0, .01)
    for y in (.045, .080, .118): T.linha([(x, y + .009 * (1 if i % 2 else -1)) for i, x in enumerate(np.linspace(-.02, w + .02, 27))], .006, '#8fb7bd', .3, alfa=.8)
    for x, y in ((.13, 1.03), (.27, .90), (.40, 1.06), (.17, .74), (1.00, 1.07), (1.06, .87), (.09, .90), (1.04, .70)): [T.linha([(x - .020 * cos(a), y - .020 * sin(a)), (x + .020 * cos(a), y + .020 * sin(a))], [.002, .006, .002], '#e3c675', .3) for a in np.arange(5) * pi / 5 + .3]
    # the moon, whole, with its bright horn of leaf below
    T.forma(bola(.700, .845, .205), ('#f6efdc', '#dccfa8', (.66, .90), .24), .003, .003, .05, linha=(.005, LNB)); a = np.linspace(-pi * .93, -pi * .07, 30); T.ouro(np.vstack([np.stack([.700 + .205 * np.cos(a), .845 + .205 * np.sin(a)], 1), np.stack([.700 + .205 * np.cos(a[::-1]), .845 + .205 * np.sin(a[::-1]) * .72], 1)]), .006, .003, .02, linha=(.004, LNB))
    for x, h, r, tb, s in ((.10, .60, .085, -.02, 1), (.21, .42, .070, .02, 2), (1.06, .62, .085, .02, 3), (.96, .40, .066, -.02, 4)): papiro(T, x, .05, h, r, tb, seed=s)
    # the plinth: a low painted chest of ebony and white
    T.forma([(.24, .06), (.94, .06), (.94, .20), (.24, .20)], '#2b1c16', .006, .003, .01, linha=(.004, LNB)); T.forma([(.22, .195), (.96, .195), (.96, .235), (.22, .235)], '#3b271c', .010, .003, .01, linha=(.004, LNB)); [T.forma([(x, .083), (x + .070, .083), (x + .070, .175), (x, .175)], (BR, '#a4452c', '#3f7fae')[i % 3], .008, .001, .006, linha=(.003, LNB)) for i, x in enumerate(np.linspace(.258, .852, 7))]
    L = T.em(.585, .235, .60); ln = (.0085, LNB); PL, PE_, MT, CR = ('#9a8a6c', '#6f6048', (0, .6), (0, 0)), '#7d6b50', ('#c9d0c4', '#6f8f98', (-.15, 1.), (-.1, .15)), '#b5614a'
    # the tail round his feet, the seat, the far foot and arm
    L.linha(ab([(-.40, .05), (-.52, .04), (-.58, .14), (-.52, .26), (-.55, .36)], 8), [.050, .044, .040, .036, .044], LNB); L.linha(ab([(-.40, .05), (-.52, .04), (-.58, .14), (-.52, .26), (-.55, .36)], 8), [.036, .030, .026, .022, .030], '#8d7c5e')
    def perna(d, z, k): Q = L.em(d, 0); Q.z0 = z; Q.forma(cv([(-.05, .12), (.06, .34), (.21, .43), (.30, .385), (.29, .27), (.245, .10), (.27, .055), (.40, .045), (.43, .020), (.40, .0), (.14, .0), (.10, .06), (.13, .17), (.06, .10)], 6), (mix('#9a8a6c', LNB, k), mix('#75654b', LNB, k), (0, .4), (0, 0)), .004, .006, .03, linha=ln); [Q.linha([(x, .003), (x + .012, .034)], .006, LNB) for x in (.33, .365, .395)]
    perna(.045, .000, .28)
    # the body under its mantle, falling from the head to the ground in long locks
    L.forma(cv([(-.36, .02), (-.42, .20), (-.36, .45), (-.20, .62), (.10, .60), (.20, .42), (.14, .16), (.10, .0)], 6), PL, .006, .006, .05, linha=ln)
    m = cv([(-.02, 1.02), (-.20, .98), (-.32, .84), (-.41, .62), (-.455, .38), (-.43, .20), (-.30, .235), (-.16, .20), (-.02, .245), (.10, .30), (.165, .44), (.20, .60), (.17, .74), (.10, .86), (.08, .98)], 7); L.forma(m, MT, .012, .010, .07, linha=ln)
    with L.dentro(m):
        for j, (y0, n) in enumerate(((.90, 7), (.77, 9), (.63, 10), (.49, 11), (.35, 11))):
            for i in range(n):
                s = (i + .5 * (j % 2)) / (n - 1); x = -.40 + .60 * s + .05 * (j - 2); q = [(x * .9, y0 + .06), (x + .01 * sin(i * 3), y0 - .05), (x - .02 + .03 * (s - .5), y0 - .15)]; L.linha(ab(q, 5), [.020, .030, .004], ('#e4e6d6', '#a9b9b0', '#5d7f8a')[(i + j) % 3], .35, alfa=.85); L.linha(ab([(a + .020, b) for a, b in q], 5), [.002, .006, .002], '#2c4250', .5, alfa=.8)
    # the near leg, the arm that lies on it
    perna(-.035, .016, 0); A = cv([(-.02, .56), (.09, .57), (.15, .49), (.20, .44), (.33, .455), (.375, .425), (.365, .385), (.31, .375), (.17, .345), (.06, .40), (-.03, .48)], 6); L.forma(A, ('#a5957a', '#7d6d53', (0, .56), (.1, .36)), .022, .006, .03, linha=ln); [L.linha([(.315, .398 + d), (.366, .400 + d)], .005, LNB) for d in (.0, .017, .034)]
    # the collar of the scribes' master, with its writing-board
    L.linha(ab([(-.10, .705), (.02, .655), (.165, .68)], 8), .046, LNB); L.linha(ab([(-.10, .705), (.02, .655), (.165, .68)], 8), .034, '#3f7fae'); L.linha(ab([(-.10, .705), (.02, .655), (.165, .68)], 8), .010, BR); Q = L.em(.075, .53, 1, .04); Q.z0 = .020; Q.forma([(-.040, 0), (.040, 0), (.040, .125), (-.040, .125)], '#c98f4a', .006, .003, .01, linha=(.007, LNB)); [Q.mancha(bola(-.016 + d, .095, .012), c) for d, c in ((0, LNB), (.032, '#a4452c'))]; Q.linha([(0, .012), (0, .070)], .014, '#5a3420')
    # the head: a long dog's muzzle, a brow like an eave, the ear in the hair
    c = cv([(-.09, .97), (-.02, 1.045), (.08, 1.035), (.135, .985), (.20, .945), (.315, .895), (.355, .855), (.35, .805), (.30, .775), (.18, .765), (.07, .775), (-.02, .83), (-.08, .89)], 6); L.forma(c, ('#a89878', '#7a6a50', (0, 1.04), (.05, .78)), .026, .008, .05, linha=ln)
    f = cv([(.10, .955), (.17, .945), (.31, .885), (.345, .853), (.34, .812), (.295, .787), (.19, .79), (.11, .83), (.08, .89)], 6); L.forma(f, (CR, '#8f4636', (.15, .95), (.2, .79)), .030, .004, .03, linha=(.005, LNB)); [L.linha(ab([(.155, .905 + d), (.24, .878 + d), (.305, .850 + d)], 5), [.003, .008, .003], '#d38a6c', .4) for d in (0, -.024)]
    L.linha(ab([(.340, .820), (.27, .812), (.19, .820)], 5), [.004, .010, .004], LNB, .5); L.mancha(bola(.336, .862, .012), LNB); L.linha(ab([(.02, .985), (.09, .985), (.155, .945)], 5), [.010, .030, .012], '#5f5038', .5); _olho(L, .118, .925, .030, '#c9922e', BR)
    L.forma(cv([(-.055, .945), (-.015, .955), (.0, .915), (-.02, .87), (-.055, .885)], 5), '#8f7f62', .032, .003, .015, linha=(.006, LNB)); [L.linha(ab([(.05 + .02 * i, .795 - .004 * i), (.03 + .02 * i, .755), (.0 + .02 * i, .715)], 4), [.016, .018, .003], '#dfe2d2', .4) for i in range(6)]
    if CRU: return cru(T, 'babuino')
    T.niv = [v * 1.5 for v in T.niv]; T.red = [v * 1.4 for v in T.red]; F = T.folha(corte=.0012, vario=.09); return eg._sai(P, 'babuino', tempo(F, .15, .025, .05, '#d6caa6', .30, .1), w, w)


w_ = lambda q, *f: ('webp', q, *f)
FAZ = {'parreira': parreira, 'festa': festa, 'gavetas': gavetas, 'tanque-chao': tanque_chao, 'babuino': babuino}
GUARDA = {'parreira': dict(heroi=1, a=w_(66), n=w_(46), o=w_(30)), 'festa': dict(heroi=1, a=w_(70), n=w_(44), o=w_(28)), 'gavetas': dict(a=w_(66), n=w_(44), o=w_(28)), 'tanque-chao': dict(a=w_(52), n=w_(34, 2), o=w_(26, 2)), 'babuino': dict(a=w_(82), n=w_(62), o=w_(32))}

if __name__ == '__main__':
    if CRU: [FAZ[a](Pacote('egipcio', 'corte')) for a in sys.argv[1:] if a in FAZ]
    else: of.banca(FAZ, GUARDA, '-2')
