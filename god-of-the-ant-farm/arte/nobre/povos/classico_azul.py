# classico_azul: the second part of the first cities' flat art, drawn with the brushes of classico_plano.py — what is blue: the
# sanctuary's two walls (the dance and the gifts before the goddess), the council's fleet between its two towns and the ships' running
# frieze, the octopus that lies along the dais, and two pavements — the sea and the lozenge net. Kept in the file -6.
#   VENV/bin/python arte/nobre/povos/classico_azul.py [what …] [--pesa | --grava]      (CLASSICO_MEIO=1: half the size, a quick look)
from classico_plano import *

CEU, CEU2 = '#86aeb5', '#6196a8'


def terra_azul(F, w, seed=0):
    """The sanctuary's country: a blue that deepens upward in slow bands, and under it one pale hill and one of ochre. It closes at 3.5 m, as the red one does."""
    X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; on = lambda y, A, f, q=.35: y + A * np.sin(tau * X / 3.5 + f) + A * q * np.sin(2 * tau * X / 3.5 + f * 1.7 + .6); q = lambda a, b: np.clip(np.minimum(Y - a, b - Y) * F.py + .5, 0, 1).astype(np.float32); k = dict(cobre=1.08, passo=.012, grosso=.0001)
    F.chapa(np.ones_like(F.z), CEU, .05, vario=.13, **k); y1, y2, y3 = on(.88, .10, 1.9), on(1.30, .11, 4.0), on(3.02, .12, .7); F.chapa(q(y3, 9), CEU2, .05, vario=.13, **k); F.chapa(q(-1, y2), '#efe2c4', .06, vario=.09, **k); F.chapa(q(-1, y1), '#dcab52', .08, vario=.12, **k)
    for y in (y1, y2): F.chapa(q(y - .010, y + .010), PRETO, .05); F.chapa(q(y - .048, y - .030), VERM, .05); F.chapa(q(y - .078, y - .066), AZUL, .05)
    F.chapa(q(y3 - .016, y3 + .016), '#efe2c4', .05); F.chapa(q(y3 + .040, y3 + .052), '#efe2c4', .05); T = Tela(F); r = np.random.default_rng(seed + 5)
    for j in range(5):  # (little marks of the air, in rows: what these people sow in an empty sky)
        for i in range(int(w / .5) + 1): x, y = (i + .5 * (j % 2)) * .5 + r.normal(0, .03), 1.72 + j * .27 + r.normal(0, .02); [T.d(x + cos(a) * .020, y + sin(a) * .020, .0095, '#b9d0cf') for a in (pi / 2, pi / 2 + tau / 3, pi / 2 - tau / 3)]
    T.assenta(ang=.3, seed=7)


def pomba(T, x, y, k, g=0., vira=False, voa=False):
    """A white dove: sitting, or with its wings thrown up."""
    ln = .035
    with T.em(x, y, k, vira, g):
        T.f(np.vstack([curva([(-.50, .06), (-.92, .02), (-1.20, -.10)], 5), curva([(-1.16, -.24), (-.86, -.16), (-.46, -.16)], 5)]), '#e9e0cc', True, ln); [T.l([(-.62, -.02 - .04 * i), (-1.10, -.12 - .04 * i)], .018, AZUL) for i in range(3)]
        T.f(curva([(.62, .38), (.52, .52), (.36, .50), (.24, .30), (-.10, .20), (-.52, .06), (-.44, -.18), (-.05, -.30), (.32, -.20), (.48, .06)], 8, True), '#fff8ea', True, ln); T.f([(.60, .42), (.76, .34), (.58, .33)], OCRE, True, .02); T.d(.50, .41, .035, PRETO)
        A = (((-.02, .10), (.05, .62), (-.22, 1.05), (-.46, .70), (-.38, .10)) if voa else ((.18, .12), (-.20, .16), (-.74, .0), (-.40, -.18), (.05, -.14))); T.f(curva(A, 8, True), '#cfe0e4', True, ln); m = np.mean(A, 0); [T.l(curva([m + (np.array(q) - m) * .2, m + (np.array(q) - m) * .85], 3), [.03, .012], AZUL) for q in A[1:4]]
        T.l(curva([(.22, .30), (.34, .20), (.46, .20)], 5), .035, VERM)
        if not voa: [T.l([(q, -.26), (q + .03, -.46), (q + .12, -.47)], .035, VERM) for q in (.0, .14)]


def oliveira(T, x, y0, H, seed=0):
    """The holy olive: a trunk of three twisted strands, boughs that open like a hand, leaves two by two, blue on their back."""
    r = np.random.default_rng(seed)
    with T.em(x, y0, H):
        tr = [curva([(s * .07, 0), (-s * .035, .16), (s * .045, .32), (-s * .02, .46)], 8) for s in (-1, 1, .1)]
        R = []
        for a, L in ((-1.25, .42), (-.85, .50), (-.42, .54), (0., .55), (.40, .54), (.82, .50), (1.22, .42)): R.append(curva([(0, .40), (sin(a) * L * .45, .44 + cos(a) * L * .42), (sin(a) * L * 1.02, .43 + cos(a) * L * .86)], 14))
        for P in R: T.l(P, [.034, .020, .008], T.linha)
        for P in tr: T.f(fita(P, [.085, .062, .055, .040], (0, 0)), '#b98a52', True, .008); T.l(P[2:-3] + [.012, 0], [.003, .010, .003], '#7a5230')
        for P in R:
            T.l(P, [.024, .012, .005], '#b98a52')
            for j in range(7, len(P), 2):
                t = P[j] - P[j - 1]; an = atan2(t[1], t[0])
                for s in (1, -1): b = an + s * r.uniform(.6, 1.0); l = .105 * r.uniform(.85, 1.15); Q = curva([P[j], P[j] + np.array([cos(b), sin(b)]) * l * .5 + [0, .006], P[j] + np.array([cos(b), sin(b)]) * l], 5); T.f(fita(Q, [.006, .030, .003], (0, 0)), (VERDE, '#41603f', '#7d9a62', '#8fb4a8')[int(r.integers(0, 4))], True, .0045)
                if r.random() < .30: T.d(*(P[j] + [0, -.022]), .013, '#3a2a40', True, .004)


def cerca(T, x, y, w, h):
    """The low wall round what is holy: courses, a band of spirals, the horns on its edge."""
    T.f([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], '#efe2c4', True, .010); T.f([(x, y + h * .30), (x + w, y + h * .30), (x + w, y + h * .74), (x, y + h * .74)], VERM, True, .006); n = max(2, int(round(w / (h * .46)))); [T.l(mo.espiral(x + w * (i + .5) / n, y + h * .52, h * .16, .008, 0, 1.7, 40), h * .055, CREME) for i in range(n)]
    T.f([(x - .03, y + h * .90), (x + w + .03, y + h * .90), (x + w + .03, y + h), (x - .03, y + h)], AZUL, True, .008)
    for i in range(n): c = x + w * (i + .5) / n; chifre(T, c, y + h, h * .42)


def chifre(T, x, y, k, cor='#fff8ea'): T.f(np.vstack([[(-.42, 0)], curva([(-.44, .30), (-.52, .72), (-.40, 1.0)], 6), curva([(-.24, .62), (-.12, .34), (0, .28), (.12, .34), (.24, .62)], 7), curva([(.40, 1.0), (.52, .72), (.44, .30)], 6), [(.42, 0)]]) * k + [x, y], cor, True, .008)


def machado(T, OU, x, y, H, r=.30):
    """The double axe on its banded pole, gold where it cuts."""
    T.l([(x, y), (x, y + H)], .062); T.l([(x, y), (x, y + H)], .044, CREME); [T.l([(x, y + q), (x, y + q + .09)], .044, (AZUL, VERM)[i % 2]) for i, q in enumerate(np.arange(.08, H - .3, .22))]
    for s in (1, -1):
        L = np.vstack([curva([(s * .02, .055), (s * .5, .16), (s * .92, .56)], 7), curva([(s * .92, .56), (s * 1.10, .0), (s * .92, -.56)], 9), curva([(s * .92, -.56), (s * .5, -.16), (s * .02, -.055)], 7)]) * r + [x, y + H]; T.f(L, OCRE, True, .010); OU.f(L * .96 + np.array([x, y + H]) * .04, OURO, None); T.l(curva([(s * .84, .46), (s * .98, 0), (s * .84, -.46)], 8) * r + [x, y + H], .010, '#7a4a20')
    T.f(poe_oval(x, y + H + .02, .05, .12), VERM, True, .008)


def dama(T, paleta, cor, borda, pele, seed, enfeite=None, fita_=VERM, tipo='espiral', bal=.12, vira=False):
    """A woman of the dance, but for her arms."""
    saia(T, paleta, seed, 7, bal); tronco(T, cor, borda, tipo); cinto(T, cor=VERM if cor != VERM else AZUL); colares(T); rosto(T, .02, 6.50, 1.05, pele, vira=vira, seed=seed, enfeite=enfeite, fita_=fita_)


def santuario(P):
    """The wall at the goddess's left hand: they dance to her. The holy olive behind its wall, the priestess who pours, three who dance with their arms to the sky, the pipes."""
    w, h = 7.0, 3.8; F = parede(w, h, 2048, 1024, 41); terra_azul(F, w); T = Tela(F, larg=.009); OU = Tela(F); u, y = .318, .30
    for x, H, s in ((.10, 1.5, 81), (1.55, 1.05, 82), (2.62, 1.2, 83), (3.74, 1.05, 84)): touceira(T, x, .28, H, 2, CREME, seed=s)
    pomba(T, 4.55, 3.10, .27, .15, False, True); pomba(T, 2.36, 3.22, .24, -.05, False, True); andorinha(T, 1.36, 3.22, .24, .2, False, .1); andorinha(T, 3.40, 3.30, .22, -.2, True, 0); T.assenta(ang=.9, seed=1); T = Tela(F, larg=.009)
    oliveira(T, 6.28, .92, 2.55, 3); cerca(T, 5.72, .30, 1.20, .84); pomba(T, 5.88, 1.42, .19); T.assenta(ang=.8, seed=2); T = Tela(F); rochas(T, 0, w, .36, 0, 61, .42, [('#6f9aab', '#2e6c8e'), ('#e6d6b4', '#c98a3c'), ('#8fb0ba', '#2e6c8e'), ('#e0b566', '#a8702c')]); T.assenta(ang=.2, seed=3); T = Tela(F)
    # the great jar on its stand, and she who pours
    with T.em(5.36, y, u): T.f([(-.42, 0), (.42, 0), (.30, .22), (.20, 1.25), (.34, 1.5), (-.34, 1.5), (-.20, 1.25), (-.30, .22)], VERM, True, .026); [T.l([(-.34, q), (.34, q)], .07, OCRE) for q in (.16, 1.42)]; jarro(T, 0, 2.38, 1.35, 0, CREME, 'polvo')
    with T.em(4.52, y, u * .97):
        braco(T, (.82, 6.02), (1.40, 5.20), (1.90, 5.35), PELES[1], AZUL, .6, VERM); mao(T, 1.90, 5.35, .1, PELES[1]); dama(T, PALETA_1, AZUL, CREME, PELES[1], 31, 'lirio', VERM, 'dente'); T.l(curva([(2.62, 5.16), (2.70, 4.7), (2.70, 3.75)], 6), [.05, .09, .05], VERM)
        jarro(T, 2.14, 5.42, .72, -1.05, OCRE, 'espiral'); braco(T, (-.78, 5.98), (.10, 5.02), (1.62, 4.98), PELES[1], AZUL, .6, VERM); mao(T, 1.62, 4.98, .25, PELES[1], 'palma')
    # three who dance: the first with both arms to the sky, the second turned back, the third with a garland
    with T.em(3.32, y, u * .97):
        braco(T, (.82, 6.02), (1.58, 6.18), (1.62, 7.30), PELES[3], VERM, .6, OCRE); mao(T, 1.62, 7.30, 1.45, PELES[3], 'palma'); dama(T, PALETA_2, VERM, AZUL, PELES[3], 32, None, AZUL, bal=.20); braco(T, (-.80, 5.98), (-1.56, 6.10), (-1.52, 7.24), PELES[3], VERM, .6, OCRE); mao(T, -1.52, 7.24, 1.7, PELES[3], 'palma', True)
    with T.em(2.14, y, u * .97, True):
        braco(T, (.82, 6.02), (1.60, 5.90), (1.86, 6.96), PELES[0], OCRE, .6, AZUL); mao(T, 1.86, 6.96, 1.3, PELES[0], 'palma'); dama(T, PALETA_3, OCRE, VERM, PELES[0], 33, 'plumas', AZUL, 'roseta', .22); braco(T, (-.80, 5.98), (-1.42, 5.02), (-2.02, 5.72), PELES[0], OCRE, .6, AZUL); mao(T, -2.02, 5.72, 2.3, PELES[0], 'ponta', False)
    # the player of the pipes, in his long robe
    with T.em(.92, y, u):
        manto(T, CREME, VERM, 'espiral', AZUL, VERM); tronco(T, CREME, VERM, 'espiral'); cinto(T, cor=AZUL); rosto(T, .02, 6.50, 1.05, PELES[2], seed=34, fita_=OCRE); [T.l([(.52, 6.72), e], [.055, .085], c) for e, c in (((1.86, 6.18), T.linha), ((1.72, 5.76), T.linha))]; [T.l([(.52, 6.72), e], [.030, .055], OCRE) for e in ((1.86, 6.18), (1.72, 5.76))]
        braco(T, (.82, 6.02), (1.42, 5.22), (1.36, 6.24), PELES[2], CREME, .6, AZUL); mao(T, 1.30, 6.30, .9, PELES[2], 'ponta', k=.8); braco(T, (-.78, 5.98), (.05, 4.86), (1.02, 5.98), PELES[2], CREME, .6, AZUL); mao(T, 1.00, 5.98, .7, PELES[2], 'ponta', k=.8)
    T.assenta(vario=.11, ang=1.1, seed=4); T = Tela(F); [touceira(T, x, .02, H, 2 + s % 2, VERM, VERDE if s % 2 else '#7d9460', seed=s) for x, H, s in ((.34, .50, 91), (1.52, .42, 92), (2.74, .50, 93), (3.92, .42, 94), (6.72, .46, 95))]
    T.assenta(ang=.9, seed=5); F.tempo(.30, .12, .10, .7); F.r = np.clip(F.r, .5, 1); P.mural('santuario', 'santuario', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012))


def santuario_2(P):
    """The wall at her right hand: they bring her what the island has. The double axe between the horns, he with the lyre, baskets of figs, a dove, two who hold one garland."""
    w, h = 7.0, 3.8; F = parede(w, h, 2048, 1024, 43); terra_azul(F, w, 1); T = Tela(F, larg=.009); OU = Tela(F); u, y = .318, .30; em = lambda x, k: T.em(w - x, y, k, True)
    for x, H, s in ((6.90, 1.45, 101), (5.36, 1.1, 102), (4.14, 1.15, 103), (3.02, 1.0, 104)): papiro(T, x, .28, H, 3, s) if s % 2 else touceira(T, x, .28, H, 2, CREME, seed=s)
    pomba(T, 2.30, 3.16, .26, .1, True, True); andorinha(T, 5.60, 3.20, .24, .3, True, .1); pomba(T, 4.52, 3.26, .23, 0, True, True); T.assenta(ang=.9, seed=1); T = Tela(F, larg=.009)
    # the axes on their stepped foot, a dove on the first
    for x, H in ((.40, 2.55), (1.02, 2.10)): [T.f([(x - a, .28 + b), (x + a, .28 + b), (x + a, .28 + b + .13), (x - a, .28 + b + .13)], c, True, .009) for a, b, c in ((.27, 0, CREME), (.20, .13, VERM), (.13, .26, CREME))]; machado(T, OU, x, .66, H - .36, .27)
    cerca(T, .10, .28, 1.32, .52); pomba(T, 1.02, 2.62, .19, 0, True); T.assenta(ang=.8, seed=2); oira(F, OU); T = Tela(F); rochas(T, 0, w, .36, 0, 67, .42, [('#6f9aab', '#2e6c8e'), ('#e6d6b4', '#c98a3c'), ('#8fb0ba', '#2e6c8e'), ('#e0b566', '#a8702c')]); T.assenta(ang=.2, seed=3); T = Tela(F)
    with em(4.98, u):
        braco(T, (.82, 6.02), (1.20, 5.15), (1.42, 5.95), PELES[0], VERM, .6, OCRE); manto(T, VERM, CREME, 'roseta', OCRE, AZUL); tronco(T, VERM, CREME, 'roseta'); cinto(T, cor=OCRE); rosto(T, .02, 6.50, 1.05, PELES[0], seed=41, barba=True, fita_=CREME); lira(T, 1.42, 5.02, 1.28, -.08); mao(T, 1.42, 5.95, 1.2, PELES[0], 'ponta'); braco(T, (-.78, 5.98), (-.25, 4.88), (.98, 5.32), PELES[0], VERM, .62, OCRE); mao(T, .98, 5.32, .35, PELES[0], 'ponta')
    def cesto(x, y_, k):  # (a basket heaped with figs and grapes)
        with T.em(x, y_, k):
            [T.d(a, b, .17, c, True, .03) for a, b, c in ((-.36, .56, '#5a3040'), (.0, .60, VERM), (.36, .56, '#7d9a62'), (-.18, .80, '#7d9a62'), (.18, .80, '#5a3040'), (0, .98, VERM))]; T.f(curva([(-.62, .52), (-.46, 0), (.46, 0), (.62, .52)], 7), '#c98f52', True, .035); [T.l([(-.58 + .03 * i, .40 - .13 * i), (.58 - .03 * i, .40 - .13 * i)], .035, '#8a5a34') for i in range(3)]; T.l([(-.64, .52), (.64, .52)], .09, OCRE)
    with em(3.86, u * .97):
        braco(T, (.82, 6.02), (1.28, 5.05), (1.72, 5.12), PELES[3], CREME, .6, AZUL); dama(T, PALETA_3, CREME, VERM, PELES[3], 42, 'lirio', AZUL, 'rede'); cesto(1.72, 5.24, .95); mao(T, 1.80, 5.16, .1, PELES[3], 'palma'); braco(T, (-.78, 5.98), (-.20, 4.94), (1.28, 5.04), PELES[3], CREME, .6, AZUL); mao(T, 1.28, 5.04, .05, PELES[3], 'palma')
    with em(2.78, u * .72):  # (a girl with a dove on her hands)
        braco(T, (.80, 6.0), (1.35, 5.3), (1.76, 5.72), PELES[1], OCRE, .6, VERM); saia(T, PALETA_1, 43, 5); tronco(T, OCRE, AZUL, 'dente'); cinto(T, cor=VERM); rosto(T, .02, 6.42, 1.22, PELES[1], seed=43, fita_=VERM); pomba(T, 1.98, 6.20, .72); mao(T, 1.76, 5.72, .3, PELES[1], 'palma'); braco(T, (-.78, 5.98), (.0, 5.1), (1.40, 5.62), PELES[1], OCRE, .6, VERM); mao(T, 1.40, 5.62, .3, PELES[1], 'palma')
    # two who come holding one garland between them
    G_ = np.array([w - .66, y]); a, b = (w - (2.02 + .52), y + 5.0 * u), (w - (.60 - .10), y + 5.05 * u)
    with em(1.86, u * .97):
        dama(T, PALETA_2, AZUL, OCRE, PELES[0], 44, None, OCRE, 'roseta'); braco(T, (.82, 6.02), (1.44, 5.92), (1.50, 7.0), PELES[0], AZUL, .6, CREME); mao(T, 1.50, 7.0, 1.4, PELES[0], 'palma'); braco(T, (-.78, 5.98), (-1.36, 5.10), (-1.52, 4.40), PELES[0], AZUL, .6, CREME); mao(T, -1.52, 4.40, -1.4, PELES[0])
    with em(.62, u * .97):
        dama(T, PALETA_1, VERM, CREME, PELES[2], 45, 'plumas', CREME, 'espiral'); braco(T, (.82, 6.02), (1.34, 5.10), (1.52, 4.40), PELES[2], VERM, .6, AZUL); mao(T, 1.52, 4.40, -1.2, PELES[2]); braco(T, (-.78, 5.98), (-1.05, 4.78), (-.62, 3.72), PELES[2], VERM, .6, AZUL); mao(T, -.62, 3.72, -1.2, PELES[2], 'ponta')
    q0, q1 = np.array([w - 1.86 + 1.52 * u * .97, y + 4.30 * u * .97]), np.array([w - .62 - 1.52 * u * .97, y + 4.30 * u * .97]); g = curva([q0, (q0 + q1) / 2 - [0, .20], q1], 12); T.l(g, .022, '#41603f')
    for i in range(1, len(g) - 1, 2): lirio(T, *g[i], .125, pi + (.5 if i % 4 == 1 else -.5), VERM if i % 4 == 1 else CREME, OCRE, seed=110 + i)
    T.assenta(vario=.11, ang=1.1, seed=4); T = Tela(F); [touceira(T, x, .02, H, 2 + s % 2, VERM, VERDE if s % 2 else '#7d9460', seed=s) for x, H, s in ((.70, .40, 121), (2.62, .44, 122), (3.68, .50, 123), (4.80, .44, 124), (6.10, .40, 125))]
    T.assenta(ang=.9, seed=5); F.tempo(.30, .12, .10, .7); F.r = np.where(F.m > .5, .42, np.clip(F.r, .5, 1)); P.mural('santuario-2', 'santuario-2', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012))


def ondas_azul(P):
    """The blue country with nobody in it: it runs on from the two walls at the same heights, behind the door and round the grotto."""
    w, m = 3.5, 2 if MEIO else 1; F = Mural(w, 3.8, 1024 / m / w, CREME, 1, 47, True, False, W=1024 // m, H=1024 // m); F.alma = np.broadcast_to(lin(hexa('#d6c8ab')), F.c.shape).astype(np.float32); terra_azul(F, w); T = Tela(F)
    def fecha(f):
        for k in (-1, 0, 1):
            with T.em(k * w): f()
    def longe(): touceira(T, .62, .28, 1.35, 3, CREME, seed=131); papiro(T, 2.40, .28, 1.60, 3, 132); touceira(T, 1.62, .28, .95, 2, CREME, seed=133); pomba(T, 1.30, 3.12, .24, .1, False, True); andorinha(T, 2.86, 3.22, .24, .2, False, .1)
    fecha(longe); T.assenta(ang=.9, seed=2); T = Tela(F); r_ = [('#6f9aab', '#2e6c8e'), ('#e6d6b4', '#c98a3c'), ('#8fb0ba', '#2e6c8e'), ('#e0b566', '#a8702c')]
    fecha(lambda: rochas(T, 0, w - .2, .36, 0, 69, .42, r_)); T.assenta(ang=.2, seed=3); F.tempo(.30, .12, .06, .7); F.r = np.clip(F.r, .5, 1); P.tile('ondas-azul', 'ondas-azul', (w, 3.8)); return F.assa(raios=(.004, .012))


# ------------------------------ the fleet ------------------------------
def navio(T, x, y, k, cor=OCRE, faixa=VERM, vira=False, g=0., seed=0, gente=5):
    """A long ship under oars: the hull that rises to its stem, its painted side, the awning with those who sit under it, the mast hung with flowers. 3.6 long."""
    r = np.random.default_rng(seed); ln = .020; cima = curva([(-1.72, .98), (-1.50, .50), (-1.05, .20), (0, .10), (.95, .22), (1.50, .62), (1.86, 1.22)], 9); baixo = curva([(1.74, .98), (1.32, .22), (.80, -.14), (0, -.24), (-.85, -.14), (-1.35, .16), (-1.80, .86)], 9)
    with T.em(x, y, k, vira, g):
        for i in range(11): a = -1.0 + i * .185; T.l([(a, .12), (a - .30, -.52)], .030); T.l([(a, .12), (a - .30, -.52)], .016, '#e9d3a2'); T.f(poe_oval(a - .32, -.56, .055, .022, 1.15), '#e9d3a2', True, .010)
        # those who row: a row of heads over the side
        for i in range(10): a = -.95 + i * .19; T.f(curva([(a - .075, .10), (a - .07, .26), (a, .30), (a + .07, .26), (a + .075, .10)], 4), (CREME, OCRE, '#efe2c4')[i % 3], True, .010); T.d(a + .01, .365, .056, PELES[i % 4][0], True, .010); T.f(curva([(a + .045, .41), (a, .435), (a - .055, .40), (a - .07, .32), (a - .02, .355)], 4, True), '#231c1d', None)
        # the awning on its posts, its fringe, who is under it
        for a in (-.62, 0, .62): T.l([(a, .3), (a, .94)], .034); T.l([(a, .3), (a, .94)], .020, VERM)
        for i in range(gente): a = -.50 + i * 1.0 / max(1, gente - 1); c = (VERM, AZUL, CREME, OCRE, '#7fb0c4')[(i + seed) % 5]; T.f(curva([(a - .10, .42), (a - .085, .60), (a, .66), (a + .085, .60), (a + .10, .42)], 5), c, True, .010); T.d(a + .012, .735, .062, PELES[(i + seed) % 4][0], True, .010); T.f(curva([(a + .05, .79), (a, .81), (a - .06, .77), (a - .085, .64), (a - .02, .72)], 4, True), '#231c1d', None)
        T.f([(-.74, .92), (.74, .92), (.68, 1.08), (-.68, 1.08)], faixa, True, .014); [T.d(-.60 + i * .15, 1.0, .032, CREME) for i in range(9)]; [T.f([(-.74 + i * .1233, .925), (-.62 + i * .1233, .925), (-.68 + i * .1233, .86)], (CREME, AZUL)[i % 2], True, .007) for i in range(12)]
        # the hull and its side: a band of running spirals between two fillets
        P = np.vstack([cima, baixo]); T.f(P, cor, True, ln)
        with T.corte(P):
            M_ = (cima[4:-6][::1] + np.stack([np.interp(cima[4:-6][:, 0], baixo[::-1][:, 0], baixo[::-1][:, k_]) for k_ in (0, 1)], 1)) / 2; T.l(cima - [0, .055], .026, faixa); T.l(baixo + [0, .045], .040, AZUL); s = np.linspace(4, len(M_) - 5, 13).astype(int); [T.l(mo.espiral(*M_[i], .062, .010, 0, 1.5, 24), .017, CREME if cor != CREME else AZUL) for i in s]
        # the stem's flower and the little cabin of the stern, where he steers
        T.f(curva([(1.80, 1.14), (1.70, 1.36), (1.88, 1.52), (2.06, 1.36), (1.92, 1.16)], 6, True), OCRE, True, .014); T.d(1.88, 1.34, .05, VERM)
        T.f([(-1.52, .50), (-1.14, .28), (-1.10, .86), (-1.50, 1.04)], CREME, True, .014); [T.d(*q, .055, VERM) for q in ((-1.38, .78), (-1.22, .60), (-1.24, .80))]; T.l([(-1.62, .92), (-2.02, -.30)], .052); T.l([(-1.62, .92), (-2.02, -.30)], .034, '#c98f52'); T.f(curva([(-1.78, .82), (-1.74, 1.14), (-1.62, 1.18), (-1.52, 1.12), (-1.50, .80)], 5), AZUL, True, .012); T.d(-1.60, 1.27, .070, PELES[0][0], True, .012); T.f(curva([(-1.55, 1.33), (-1.62, 1.36), (-1.69, 1.30), (-1.69, 1.17), (-1.62, 1.26)], 4, True), '#231c1d', None)
        # the mast, its ropes hung with lilies
        T.l([(.0, 1.08), (.0, 2.02)], .040); T.l([(.0, 1.08), (.0, 2.02)], .024, CREME)
        for e in ((1.80, 1.20), (-1.66, 1.06)):
            Q = curva([(0, 1.98), (e[0] * .5, 1.42 - .02), e], 14); T.l(Q, .011, '#5a4636'); [T.f(np.array([(-.035, 0), (.035, 0), (0, -.10)]) + Q[i], (VERM, CREME, AZUL)[i // 2 % 3], True, .006) for i in range(2, len(Q) - 2, 2)]


def casa(T, x, y, w, h, cor, alto=0, porta=False, chif=False):
    T.f([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], cor, True, .007); T.f([(x - .012, y + h - .035), (x + w + .012, y + h - .035), (x + w + .012, y + h), (x - .012, y + h)], (VERM if cor != VERM else OCRE), True, .005)
    n = max(1, int(w / .13)); [T.d(x + w * (i + .5) / n, y + h - .055, .011, PRETO) for i in range(n)]
    for j in range(int((h - .10) / .19)):
        for i in range(max(1, int(w / .17))):
            m = max(1, int(w / .17)); a, b = x + w * (i + .5) / m, y + h - .19 - j * .19
            if porta and j == int((h - .10) / .19) - 1 and i == m // 2: T.f([(a - .045, y), (a + .045, y), (a + .045, y + .15), (a - .045, y + .15)], '#5a2c1c', True, .005); continue
            if b > y + .05: T.f([(a - .035, b - .04), (a + .035, b - .04), (a + .035, b + .045), (a - .035, b + .045)], AZUL if cor != AZUL else CREME, True, .005); T.l([(a, b - .04), (a, b + .045)], .007, CREME if cor != AZUL else VERM)
    if chif: [chifre(T, x + w * (i + .5) / max(1, int(w / .2)), y + h, .085) for i in range(max(1, int(w / .2)))]


def cidade(T, x, y, w, seed, cores):
    """A town heaped on its rock: the houses of the back first, blue and red doors, people on the roofs who look at the ships."""
    r = np.random.default_rng(seed)
    for fila, (dy, hh) in enumerate(((.40, .60), (.20, .55), (0, .44))):
        a = x + r.uniform(0, .08) + fila * .05
        while a < x + w - .22:
            l = r.uniform(.24, .44); H = hh * r.uniform(.78, 1.20); casa(T, a, y + dy, min(l, x + w - a), H, cores[int(r.integers(0, len(cores)))], porta=fila == 2, chif=r.random() < .30)
            if r.random() < .55: c = (a + min(l, x + w - a) / 2, y + dy + H); T.f(curva([(c[0] - .032, c[1]), (c[0] - .024, c[1] + .10), (c[0], c[1] + .12), (c[0] + .024, c[1] + .10), (c[0] + .032, c[1])], 4), (VERM, CREME, OCRE, AZUL)[int(r.integers(0, 4))], True, .005); T.d(c[0], c[1] + .145, .024, PELES[int(r.integers(0, 4))][0], True, .005); T.l([(c[0] + .02, c[1] + .10), (c[0] + .075, c[1] + .16)], .012, PELES[1][0])
            a += l * r.uniform(.94, 1.04)


def agua(F, w, h, faz):
    """The sea seen from a hill: a deep blue under rows of scales, each with its pale crest. faz(f): draws f where the picture closes on itself."""
    F.chapa(np.ones_like(F.z), '#5f98a8', .05, vario=.13, cobre=1.08, passo=.012, grosso=.0001); T = Tela(F); p = .24
    for j in range(int(h / (p * .36)) + 2):
        for i in range(-1, int(w / p) + 2): x, y = (i + .5 * (j % 2)) * p, j * p * .36; T.l(curva([(x - p * .46, y), (x - p * .2, y + p * .13), (x + p * .2, y + p * .13), (x + p * .46, y)], 6), [.003, .011, .003], '#93bcc0' if j % 2 else '#7fadb4')
    T.assenta(ang=.1, seed=9)


def frota(P):
    """The council's wall: the ships come home. Between the town they left and the town that waits, four long ships under their awnings, the dolphins that lead them."""
    w, h = 5.2, 2.6; F = parede(w, h, 2048, 1024, 51); agua(F, w, h, None); T = Tela(F, larg=.008)
    X = np.linspace(-.1, w + .1, 90); serra = lambda b, A, f: np.vstack([np.stack([X, b + A * np.sin(X * 2.2 + f) + A * .5 * np.sin(X * 5.1 + f * 2)], 1), [(w + .1, h + .1), (-.1, h + .1)]])
    T.f(serra(2.02, .055, .4), '#efe2c4', True); T.f(serra(2.18, .05, 1.2), '#dcab52', True); T.f(serra(2.36, .045, 2.6), '#c98f6a', True); T.assenta(ang=.3, seed=1); T = Tela(F, larg=.007)
    for x, y, H, s in ((1.02, 2.10, .34, 1), (1.86, 2.06, .30, 2), (3.10, 2.09, .34, 4), (4.02, 2.08, .30, 5)): oliveira(T, x, y, H, s)
    for x, y, v in ((1.44, 2.10, False), (2.54, 2.16, True), (3.56, 2.14, False)): cabrito(T, x, y, .13, v)
    r_ = [('#e6d6b4', '#c98a3c'), ('#d39a86', '#a63a2a'), ('#e0b566', '#a8702c')]
    rochas(T, -.1, 1.0, .72, 0, 5, .52, r_)
    rochas(T, 4.22, w + .1, .80, 0, 9, .54, r_)
    T.assenta(ang=.2, seed=2); T = Tela(F, larg=.006); cidade(T, .08, .50, .94, 3, (CREME, OCRE, '#e6c9a8', AZUL)); cidade(T, 4.10, .58, 1.04, 8, (CREME, OCRE, VERM, '#efe2c4', AZUL)); T.assenta(ang=.9, vario=.08, seed=3); T = Tela(F, larg=.006)
    navio(T, 1.86, 1.50, .37, OCRE, AZUL, seed=2, gente=4); navio(T, 3.14, 1.58, .37, CREME, VERM, seed=3, gente=4); navio(T, 1.66, .60, .42, CREME, VERM, seed=1); navio(T, 3.44, .54, .44, '#d9a869', AZUL, seed=4)
    T.assenta(ang=.6, vario=.08, seed=4); T = Tela(F, larg=.008); [golfinho(T, x, y, k, g, False, .7) for x, y, k, g in ((2.02, .19, .17, .1), (2.62, .20, .15, -.05), (3.30, .15, .15, .1))]
    [peixe(T, x, y, .085, 0, c, False, CREME, OCRE) for x, y, c in ((1.24, 1.12, VERM), (3.72, 1.20, OCRE), (1.62, .11, VERM), (2.52, .62, OCRE), (3.76, .13, VERM))]; T.assenta(ang=.6, vario=.10, seed=5)
    F.tempo(.28, .12, .08, .7); F.r = np.clip(F.r, .5, 1); P.mural('frota', 'frota', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012))


def friso_navios(P):
    """The council's band: ships under way one behind the other, and between them the dolphins and the birds. It closes on itself."""
    w, h = 4.8, 1.2; F = Mural(w, h, 2048 / (2 if MEIO else 1) / w, CREME, 1, 57, True, False, W=2048 // (2 if MEIO else 1), H=512 // (2 if MEIO else 1)); F.alma = np.broadcast_to(lin(hexa('#d6c8ab')), F.c.shape).astype(np.float32); agua(F, w, h, None)
    X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; q = lambda a, b: np.clip(np.minimum(Y - a, b - Y) * F.py + .5, 0, 1).astype(np.float32); k = dict(cobre=1.08, passo=.012, grosso=.0001); s = .80 + .035 * np.sin(tau * X / 2.4) + .02 * np.sin(tau * X / 1.2 + 1); F.chapa(q(s, 9), '#efe2c4', .06, vario=.08, **k); F.chapa(q(s - .008, s + .008), PRETO, .05); F.chapa(q(s + .024, s + .036), VERM, .05); T = Tela(F, larg=.007)
    def tudo():
        navio(T, .86, .42, .40, CREME, VERM, seed=1); navio(T, 3.26, .42, .40, OCRE, AZUL, seed=6); [golfinho(T, x, y, k_, g, False, .7) for x, y, k_, g in ((2.02, .52, .26, .25), (2.42, .24, .17, -.05), (4.42, .50, .25, .1), (4.72, .22, .16, .2))]; [andorinha(T, x, y, .15, g, v, .1) for x, y, g, v in ((1.98, .98, .2, False), (4.40, 1.0, -.1, False), (2.42, .94, .3, True))]
    for d in (-w, 0, w):
        with T.em(d): tudo()
    T.assenta(ang=.6, vario=.09, seed=4); F.chapa(q(-1, .045), VERM, .05, vario=.1, **k); F.chapa(q(.045, .062), CREME, .05, **k); F.chapa(q(h - .045, 9), VERM, .05, vario=.1, **k); F.chapa(q(h - .062, h - .045), CREME, .05, **k)
    F.tempo(.25, .12, .08, .6); F.r = np.clip(F.r, .5, 1); P.trim('friso-navios', 'friso-navios', (0, 1), h, w); return F.assa(raios=(.004, .012))


# ------------------------------ the pavements ------------------------------
def polvo_largo(P):
    """The octopus that lies along the foot of the dais: its arms drawn out to both sides, each rolled at its end."""
    w, h = 3.2, .8; F = parede(w, h, 2048, 512, 59); mar(F, '#2f6f90', '#5f9ab0', .15, .010, 1); T = Tela(F, larg=.007)
    for x, y, H, a, s_ in ((.16, .12, .30, 1.2, 1), (3.04, .12, .30, 1.9, 2), (.94, .11, .20, 1.7, 3), (2.30, .69, .20, -1.5, 4)): alga(T, x, y, H, a, ('#7fa06a', '#5d8a6a')[s_ % 2], s_)
    concha(T, .24, .62, .075, .5); concha(T, 2.98, .60, .075, 2.6, '#e6c98a'); ourico(T, 2.28, .15, .045); peixe(T, .92, .66, .11, -.1, OCRE, False, CREME, VERM); peixe(T, 2.70, .15, .10, .1, VERM, True, CREME, OCRE); T.assenta(ang=.4, seed=1); T = Tela(F, '#2a1a18', .007); corpo, esc, luz = '#e9b98c', '#a63a2a', '#f8e6c8'; ox, oy = w / 2, .34
    for a0, L, k1, k2, lado in ((.20, 1.10, -.22, -10.5, 1), (.20, 1.10, -.22, -10.5, -1), (.02, 1.62, .06, 11.5, 1), (.02, 1.62, .06, 11.5, -1), (-.20, 1.66, .22, -11.5, 1), (-.20, 1.66, .22, -11.5, -1), (-.34, .98, .52, 10.5, 1), (-.34, .98, .52, 10.5, -1)):
        n = 90; t = np.linspace(0, 1, n); an = a0 + k1 * t + k2 * t ** 6; Q = np.stack([np.cumsum(np.cos(an)) * L / n + .04, np.cumsum(np.sin(an)) * L / n - .02], 1) * [lado, 1] + [ox, oy]; W = .075 * (1 - t) ** .72 + .010; p_ = fita(Q, W); T.f(p_, corpo, True); N = np.stack([-np.gradient(Q[:, 1]), np.gradient(Q[:, 0])], 1); N /= np.hypot(*N.T)[:, None]; s_ = -lado * np.sign(k2)
        with T.corte(p_): T.lava(fita(Q + N * W[:, None] * .34 * s_, W * .34), esc, .75, .010); T.lava(fita(Q - N * W[:, None] * .20 * s_, W * .20), luz, .8, .008)
        j = 14.
        while j < n - 4: i = int(j); c = Q[i] - N[i] * W[i] * .28 * s_; T.d(*c, W[i] * .20, luz, '#7a2c20', .0035); T.d(*c, W[i] * .07, '#7a2c20'); j += max(2.2, W[i] * .50 / (L / n))
    m = curva([(0, .06), (-.10, .09), (-.145, .17), (-.172, .28), (-.160, .39), (-.105, .49), (.0, .54), (.105, .49), (.160, .39), (.172, .28), (.145, .17), (.10, .09)], 9, True) * [.74, .66] + [ox, oy - .03]; T.f(m, corpo, True)
    with T.corte(m): T.lava(m[:len(m) // 2] - [.02, 0], esc, .55, .03); [T.d(ox + a, oy + b, c, esc) for a, b, c in ((-.03, .27, .013), (.05, .24, .015), (-.05, .20, .012), (.02, .17, .010))]
    for sg in (1, -1): x, y = ox + sg * .068, oy + .055; T.d(x, y, .052, corpo, True); T.d(x, y, .038, '#fbf3e2', True, .005); T.d(x, y, .026, '#c98a3c', True, .004); T.f(poe_oval(x, y, .019, .009), PRETO, None)
    T.assenta(vario=.12, ang=1., seed=2); moldura_mar(F, w, h, .085, CREME, AZUL); F.tempo(.22, .10, .0, .6); F.z *= .5; F.r = np.clip(F.r - .32, .30, 1); P.mural('polvo-largo', 'polvo-largo', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012))


def chao_(L, lado, seed): m = 2 if MEIO else 1; F = Mural(L, L, lado / m / L, CREME, 1, seed, True, True, W=lado // m, H=lado // m); F.alma = np.broadcast_to(lin(hexa('#d6c8ab')), F.c.shape).astype(np.float32); return F
def polido(F): F.tempo(.30, .14, .0, .6); F.z *= .4; F.r = np.clip(F.r - .30, .34, 1); return F.assa(raios=(.004, .012))


def mar_chao(P):
    """The sea to walk on: rows of scales in two worn greys of blue, and over them the fish in pairs, a starfish, a shell."""
    L = 2.4; F = chao_(L, 1024, 73); F.chapa(np.ones_like(F.z), '#d9cdb2', .1, vario=.12, cobre=1.08, passo=.012, grosso=.0001); T = Tela(F, larg=.005); p = .30
    for j in range(-1, 18):
        for i in range(-1, 9): x, y = (i + .5 * (j % 2)) * p, j * .15; S = curva([(x - p * .5, y + .09), (x - p * .47, y - p * .22), (x, y - p * .56), (x + p * .47, y - p * .22), (x + p * .5, y + .09)], 7); T.f(S, ('#b9c6c0', '#a3b8b8')[j % 2], '#5f8796', .007); T.l(S[4:-4] * .74 + np.array([x, y]) * .26, [.002, .007, .002], '#e6dcc4')
    T.assenta(ang=.3, treme=.001, seed=1); T = Tela(F, larg=.007)
    def estrela(x, y, k, g): a = np.linspace(0, tau, 11)[:-1] + g; T.f(curva(np.stack([np.cos(a), np.sin(a)], 1) * np.where(np.arange(10) % 2, .42, 1)[:, None] * k + [x, y], 5, True), '#d39a5a', True); [T.d(x + cos(b) * k * q, y + sin(b) * k * q, k * .06, '#f3e6c8') for b in a[::2] for q in (.3, .52, .72)]
    def tudo(): [peixe(T, x, y, .34, g, c, v, '#efe4cc', l_) for x, y, g, c, v, l_ in ((.52, .62, .12, '#4f7f95', False, '#d9a95a'), (.60, .44, .06, '#b0604a', False, '#e6dcc4'), (1.82, 1.72, -.1, '#4f7f95', True, '#d9a95a'), (1.74, 1.90, -.04, '#c98f45', True, '#e6dcc4'), (1.72, .42, .3, '#c98f45', True, '#b0604a'), (.62, 1.86, -.25, '#4f7f95', False, '#b0604a'))]; estrela(1.18, 1.18, .12, .3); estrela(2.28, 1.10, .09, 1.0); concha(T, 1.16, .06, .10, .5, '#d9b0a0'); concha(T, .06, 1.30, .09, 2.4, '#e6c98a')
    for dx in (-L, 0, L):
        for dy in (-L, 0, L):
            with T.em(dx, dy): tudo()
    T.assenta(vario=.14, treme=.0015, ang=.5, seed=2); P.tile('mar-chao', 'mar-chao', (L, L)); return polido(F)


def rede(P):
    """The council's pavement: a net of lozenges, each with its small flower, worn where they walk."""
    L = 1.6; F = chao_(L, 512, 79); T = Tela(F, larg=.004); u = .4; cs = ('#d9c8a4', '#a9bcbc', '#d9c8a4', '#d3a35c')
    for i in range(-1, 6):
        for j in range(-1, 6):
            for k_, (x, y) in enumerate(((i * u, j * u), ((i + .5) * u, (j + .5) * u))): c = cs[(i % 2) * 2 * (k_ == 0) + k_ if k_ == 0 else 1]; L_ = lambda q: [(x, y - u * .5 * q), (x + u * .5 * q, y), (x, y + u * .5 * q), (x - u * .5 * q, y)]; T.f(L_(1), '#efe4cc', None); T.f(L_(.90), c, None); T.f(L_(.62), '#e9dcc0', None); T.f(L_(.52), c, None); [T.d(x + cos(a) * .030, y + sin(a) * .030, .017, '#f3ead6') for a in np.linspace(0, tau, 7)[:-1]]; T.d(x, y, .016, VERM)
    T.assenta(vario=.14, treme=.001, ang=.5, seed=2); P.tile('rede', 'rede', (L, L)); return polido(F)


FAZ = {'santuario': santuario, 'santuario-2': santuario_2, 'ondas-azul': ondas_azul, 'frota': frota, 'friso-navios': friso_navios, 'polvo-largo': polvo_largo, 'mar-chao': mar_chao, 'rede': rede}
mural6 = dict(mural_, a=w_(62), n=w_(56), o=w_(30)); GUARDA = {'santuario': mural6, 'santuario-2': mural6, 'ondas-azul': dict(mural6, a=w_(62), n=w_(50)), 'frota': dict(mural6, a=w_(66)), 'friso-navios': mural6, 'polvo-largo': mural6, 'mar-chao': dict(pedra_, a=w_(68), n=w_(54), o=w_(36)), 'rede': dict(pedra_, a=w_(70), n=w_(54), o=w_(36))}

if __name__ == '__main__':
    if MEIO:                                             # (a quick look at half the size: nothing kept)
        os.makedirs(DIR, exist_ok=True)
        for nome in [a for a in sys.argv[1:] if not a.startswith('--')] or FAZ: t = time.time(); a = FAZ[nome](Pacote('classico')); ver(a, os.path.join(DIR, nome + '-meio.png')); print('%s: %s, %.1f s' % (nome, a[0].shape, time.time() - t), flush=True)
    else: of.banca(FAZ, GUARDA, '-6')
