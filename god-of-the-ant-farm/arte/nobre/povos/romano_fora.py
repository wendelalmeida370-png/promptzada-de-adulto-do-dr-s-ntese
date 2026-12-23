# romano_fora: what the Roman palace wears outside — «a aula do mármore» (planos/vitrine.md §9): the pediment with the eagle in its
# wreath between arms, the scrolled frieze, the mouldings, the pilasters' capitals, the panels of arms and of torches, the bronze door
# with its lions' heads; and, in the round and gilt, the horses, the chariot and the Victory of the quadriga, the eagle of the flight
# and the trophy of the corners; the drafted blocks, the plain marble and the tiles.
#   VENV/bin/python arte/nobre/povos/romano_fora.py [what …] [--pesa | --grava]
# what: faixas timpano placas porta vulto bloco liso telha (all of them by default). Each is made and kept in $NOBRE_RASCUNHO; --grava
# writes js/nobre-romano-3.js with what is there; --pesa writes it beside them, only to weigh it (the bench is grego_fora.py's).
import math, os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import grego_fora as gf
from grego_fora import f, fg, mo, nd, np, skia, Folha, Pacote, ruido, lin, hexa, ver, mapas, pano_, recorte, longe, leves, tempfile
from oficina import Oficina, folhagem, camadas
from cores import ROMANO as C_

DIR = os.path.join(os.environ.get('NOBRE_RASCUNHO') or os.path.join(tempfile.gettempdir(), 'nobre-romano'), 'fora')
MARM, PORF, SERP, BRONZE, OURO, ASP = '#ebe4d6', C_['porfiro'], C_['serpentina'], '#7a5530', '#e6b352', .34
PORF_F = '#7a2f33'  # (porphyry in the open light: paler, or from the street it is only a dark hole)
of = Oficina('romano', pedra=MARM, veio='#a89f97', nuvem='#dccfb8', fundo=PORF_F, ouro=OURO, aspero=ASP, volta=3.2)
M = lambda F, g, *a, **k: F.mascara(lambda c, p: g(c, p, *a, **k))
fita = lambda F, pts, w, pontas=(1, 1): F.mascara(lambda c, p: [c.drawPath(mo.fita(q, w, pontas), p) for q in (pts if isinstance(pts, list) else [pts])])


def fundo(F, m, cor, k=.93, asp=.5):
    """A field of coloured stone behind a relief: its tone moves."""
    F.pinta(m, cor, k, asp, 0); F.c *= (1 + ruido(F.ny, F.nx, .12 * F.px, 71, 4, F.em_x) * .22 * m + ruido(F.ny, F.nx, max(3, .006 * F.px), 73, 2, F.em_x) * .10 * m)[..., None]; return F


def fim(F, po=.42, qu=.22): F.mao(.0004, .03); F.gasta(k_po=po, k_qu=qu); return F
def our(F, q, a=0, l=.01, jeito='redondo'):
    if a: F.poe(q, a, jeito, l, 'soma')
    F.pinta(q, OURO, 1, ASP, 1)


# ------------------------------ the mouldings: a length of 3.2 m that closes on itself ------------------------------
L = 3.2
def _tira(h, seed, linhas): F = Folha(L, h, linhas / h, 2, seed=seed, W=1024, H=linhas); return of.pedra(F, seed, .22)


def arquitrave(ppm, h=.44):
    F = _tira(h, 2, round(ppm * h)); F.perfil([(0, 0), (.098, 0), (.098, .010), (.116, .010), (.116, .018), (.218, .018), (.218, .028), (.238, .028), (.238, .038), (.340, .038), (.340, .050), (.360, .056), (.395, .078), (.400, .088), (.44, .088)])
    for y, n in ((.107, 80), (.228, 80)): of.contas(F, y, .0085, n, .008, False)
    q = M(F, mo.folhas_agua, L, .345, .398, 48); F.poe(q, .010, 'folha', .010, 'soma'); our(F, F.faixa(.405, .420)); return fim(F)


def friso(ppm, h=.56):
    """The running scroll of acanthus: a stem that swings from edge to edge, in each hollow a spiral that ends in a flower, leaves thrown off all along; marble on porphyry."""
    F = _tira(h, 3, round(ppm * h)); F.perfil([(0, .022), (.022, .022), (.034, 0), (h - .034, 0), (h - .022, .022), (h, .022)]); dentro = F.faixa(.032, h - .032); fundo(F, F.faixa(.030, h - .030), PORF_F, .93); n = 6; u = L / n; ym = h / 2; A = .185; fol, esp, flo = [], [], []
    X = np.linspace(-u, L + u, 900); onda = np.stack([X, ym - A * np.cos(np.pi * (X / u - .5))], 1); g_ = lambda T: math.atan2(T[1], T[0]) - np.pi / 2
    for i in range(-1, n + 1):
        d = 1 if i % 2 == 0 else -1; cx = (i + .5) * u; E = mo.espiral(cx, ym, .186, .070, -d * 1.05, d * 1.20, 90); esp.append(E); flo.append((cx, ym))
        for q, sd, R in ((.14, -1, .135), (.30, -1, .125), (.44, 1, .080), (.52, -1, .110), (.66, 1, .070), (.80, -1, .080)): k = int(q * 88); fol.append((*E[k], g_(E[k + 1] - E[k]) + sd * d * .72, R))
        k = np.searchsorted(X, (i + 1) * u); T = onda[min(k + 1, 899)] - onda[k - 1]
        for sd in (-1, 1): fol.append((*onda[k - 6], g_(T) + sd * .55, .165))
        for t, sd in ((.22, d), (.78, -d)): k = np.searchsorted(X, (i + t) * u); fol.append((*onda[min(k, 898)], g_(onda[min(k + 1, 899)] - onda[min(k, 898)]) - sd * .5, .085))
    q = F.mascara(lambda c, p: [c.drawPath(mo.fita(P, w), p) for P, w in [(onda, .032)] + [(E, [.034, .030, .018]) for E in esp]]); F.poe(q * dentro, .024, 'redondo', .015, 'soma'); F.pinta(q * dentro, MARM, .97, .5); F.c *= (1 - .3 * np.clip(F.fundos(.012), 0, 1) * dentro)[..., None]
    z0, c0 = F.z.copy(), F.c.copy()
    for R in sorted({r for *_, r in fol}): folhagem(F, 0, 0, R, MARM, .014, onde=[(x, y, g) for x, y, g, r in fol if r == R], larg=.50, lob=3, dedos=3)
    F.z = np.where(dentro > .5, F.z, z0); F.c = np.where(dentro[..., None] > .5, F.c, c0)
    for par, a in ((0, .018), (1, .028)): q = F.mascara(lambda c, p: [mo.roseta(c, p, x, y, .088, 8, .2, par) for x, y in flo]); F.z = np.where(q > .5, .012 + F.secao(q, 'folha', .02) * a, F.z); F.pinta(q, MARM, .97, .5)
    our(F, F.mascara(lambda c, p: [mo.roseta(c, p, x, y, .088, 8, .2, 2) for x, y in flo]), .024, .012); F.z *= 1.45; F.pinta(F.fundos(.010) * dentro, '#3a1518', .55); return fim(F, .25)


def coroa(ppm, h=.30):
    """Dentils, a fillet, eggs and darts: what stands under the corona."""
    F = _tira(h, 4, round(ppm * h)); F.perfil([(0, 0), (.022, .010), (.030, .014), (.030, .006), (.135, .006), (.135, .070), (.152, .070), (.156, .074), (.262, .104), (.262, .112), (h, .112)])
    q = M(F, mo.denticulos, L, .036, .132, 32, .62); F.poe(q, .060, 'reto', modo='soma'); of.ovo_dardo(F, .158, .260, 32, .022, fundo='#b7a58a'); our(F, F.faixa(.268, .284)); F.pinta(F.faixa(.034, .134) * (1 - q), '#5d3a34', .45); return fim(F, .5)


def sima(ppm, h=.40):
    """The corona with its flutes and the gutter over it: palmettes and acanthus on the swelling."""
    F = _tira(h, 5, round(ppm * h)); F.perfil([(0, 0), (.004, .02), (.118, .02), (.118, .032), (.138, .036), (.150, .036), (.152, .044), (.20, .050), (.27, .075), (.335, .112), (.340, .120), (h, .120)]); q = F.mascara(lambda c, p: [mo.oval(c, p, (i + .5) * L / 64, .062, .0165, .046) for i in range(64)]); F.cava(q, .012, 'redondo', .016)
    of.contas(F, .128, .0085, 96, .008, False); n = 8; u = L / n
    folhagem(F, 0, 0, .165, None, .012, onde=[(i * u, .160, 0) for i in range(n)], larg=.44, lob=4, dedos=3)
    for par in (0, 1, 2): q = F.mascara(lambda c, p: [mo.palmeta(c, p, (i + .5) * u, .180, .140, 9, 0, 2.1, .9, .19, par) for i in range(n)]); F.poe(q, .010 + .003 * par, 'redondo', .009, 'soma'); par == 2 and F.pinta(q, OURO, 1, ASP, 1)
    q = F.mascara(lambda c, p: [c.drawPath(mo.fita(np.concatenate([mo.bez(((i + .5) * u, .168), ((i + .5) * u + s * .05, .155), ((i + .5) * u + s * .11, .160), ((i + .5) * u + s * .145, .205), 16), mo.espiral((i + .5) * u + s * .118, .212, .028, .007, 0 if s > 0 else np.pi, 1.3 * s)[1:]]), [.013, .009]), p) for i in range(n) for s in (-1, 1)]); F.poe(q, .010, 'redondo', .006, 'soma'); our(F, F.faixa(.352, .372)); return fim(F)


def base(ppm, h=.24):
    F = _tira(h, 6, round(ppm * h)); F.perfil([(0, .075), (.075, .075), (.078, .060)]); y = (F.ny - .5 - np.arange(F.ny)) / F.py; toro = lambda y0, y1, a, b: np.where((y > y0) & (y < y1), a + b * np.sqrt(np.clip(1 - ((y - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2, 0, 1)), -9); s = np.maximum.reduce([toro(.075, .150, .050, .032), toro(.186, .222, .022, .020), np.interp(y, [0, .075, .0751, .150, .155, .170, .183, .190, .222, .24], [.075, .075, .045, .045, .034, .022, .026, .026, .012, .012])]); F.z = np.repeat(s[:, None].astype(np.float32), F.nx, 1)
    for i in range(3): S_ = mo.tranca(L, .1125, .026, 32, 3)[i][0]; q = F.mascara(lambda c, p: c.drawPath(mo.fita(S_, .012), p)); F.poe(q, .008, 'redondo', .006, 'soma')
    return fim(F, .6)


def batente(ppm, h=.36):
    """The frame of a door or a window (y 0 at the opening): three fasciae, gilded beads, the laurel, a cyma of leaves."""
    F = _tira(h, 7, round(ppm * h)); F.perfil([(0, .012), (.012, .018), (.070, .018), (.070, .030), (.088, .030), (.088, .034), (.150, .034), (.150, .046), (.160, .046), (.162, .036), (.262, .036), (.264, .050), (.280, .056), (.325, .086), (.330, .094), (h, .094)]); a, _ = of.contas(F, .079, .0085, 80, .008, True)
    q = M(F, mo.folhas_agua, L, .268, .328, 40); F.poe(q, .010, 'folha', .010, 'soma'); g, r = of.grinalda(F, .211, .080, 4, None, .034, .010, .026); our(F, r); return fim(F)


def cara_leao():
    """A lion's head from the front: the long flat nose, the small eyes set wide under the brow, the heavy pads, the great locks swept back."""
    B = fg.Barro(); g = np.random.default_rng(3)
    for R, L_, z, n, w in ((.52, .50, -.12, 21, .070), (.42, .42, .00, 17, .068), (.34, .28, .09, 13, .058)):
        for i in range(n):
            a = 2 * np.pi * (i + .5 * (n % 2)) / n; p = lambda q, b, zz: (np.cos(a + b) * q * .94, np.sin(a + b) * q * 1.04, zz); t = (1 if np.cos(a) > 0 else -1) * g.uniform(.7, 1.2) * -.42
            C = mo.curva([p(R * .70, 0, z), p(R * .70 + L_ * .35, t * .10, z + .05), p(R * .70 + L_ * .72, t * .55, z + .02), p(R * .70 + L_, t * 1.05, z - .05)], 3); B.fio([tuple(q) for q in C], list(np.interp(np.linspace(0, 1, len(C)), [0, .35, .72, 1], [w * .8, w, w * .84, .012])), .006, 'juba')
    B.elip((0, .10, .14), (.37, .33, .28), 0, .05, 'cara'); B.elip((0, -.14, .20), (.27, .24, .28), 0, .06, 'cara'); B.cap((0, .27, .30), (0, .06, .47), .105, .085, .05, 'cara'); B.cap((0, .06, .47), (0, -.08, .55), .080, .092, .04, 'cara')
    for s in (-1, 1):
        B.elip((s * .100, -.165, .47), (.128, .100, .13), s * -.12, .025, 'cara'); B.elip((s * .205, .105, .345), (.052, .027, .05), s * .32, .008, 'olho'); B.cap((s * .075, .145, .415), (s * .29, .235, .30), .042, .030, .020, 'cara'); B.cap((s * .11, .055, .40), (s * .27, .070, .30), .024, .018, .015, 'cara')
        B.elip((s * .27, -.04, .22), (.11, .14, .11), 0, .04, 'cara'); B.elip((s * .345, .335, .10), (.105, .115, .08), s * -.6, .02, 'cara'); B.tira((s * .345, .345, .20), (.055, .065, .07), s * -.6, .02)
        for k in range(3): B.tira((s * (.12 + k * .045), -.14 - .03 * k, .590 - k * .022), (.030, .007, .02), s * -.35, .006)
    B.elip((0, -.075, .625), (.098, .046, .045), 0, .012, 'cara'); B.tira((0, -.130, .595), (.012, .05, .02), 0, .010); B.tira((0, -.262, .47), (.16, .040, .12), 0, .03); B.elip((0, -.335, .33), (.125, .078, .13), 0, .03, 'cara')
    for k in range(5): B.fio([((k - 2) * .055, -.36, .36), ((k - 2) * .07, -.46, .34), ((k - 2) * .06, -.56, .24)], [.034, .030, .006], .010, 'juba')
    return B


def guirlanda(ppm, h=.86):
    """Under the eaves: garlands of leaves and fruit hung from ribbons, over each a rose, between marble fillets."""
    F = _tira(h, 8, round(ppm * h)); F.perfil([(0, .020), (.03, .020), (.045, .006), (.06, 0), (h - .07, 0), (h - .055, .008), (h - .04, .024), (h, .024)]); n = 2; u = L / n; y0 = h - .235; fundo(F, F.faixa(.058, h - .062), '#c9b7a2', .55)
    for i in range(n):
        x0, x1 = i * u + .10, (i + 1) * u - .10
        for dy, dz, w, k in ((-.035, 0, .21, 3), (.045, .008, .20, 7), (.004, .026, .25, 5)):
            for par, a, cor in ((0, .030, None), (1, .046, None), (2, .056, '#c08a3c')):
                q = F.mascara(lambda c, p: mo.guirlanda(c, p, x0, x1, y0 + dy, .27, w, par, np.random.default_rng(k + i))); F.poe(q, a + dz, 'folha' if par < 2 else 'redondo', .022, 'max'); cor and F.pinta(q, cor, .55)
        cx = (x0 + x1) / 2
        for par, a in ((0, .014), (1, .024)): q = M(F, mo.roseta, cx, y0 + .015, .115, 8, .2, par); F.poe(q, a, 'folha', .022, 'soma')
        our(F, M(F, mo.roseta, cx, y0 + .015, .115, 8, .2, 2), .034, .014)
    # the ribbons' knots, and what they hang from: a lion's head
    q = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.curva([(i * u + s * .06, y0 + .03), (i * u + s * .13, y0 - .16), (i * u + s * .07, y0 - .30), (i * u + s * .15, y0 - .47)], 14), [.03, .036, .030, .05], (0, 0)), p) for i in range(n) for s in (-1, 1)]); F.poe(q, .022, 'cordao', .010, 'max')
    P = fg.molda(cara_leao(), F.px * .20); cn = fg.Cena(F); [cn.por(P, i * u if i else 0, y0 + .05, .20, .075, .02, {'juba': (MARM, .2, .5), '*': (MARM, .2, .5)}) for i in range(n)]
    F.z *= 1.25; return fim(F, .55)


def louro(ppm, h=.16):
    """A torus bound with laurel."""
    F = _tira(h, 9, round(ppm * h)); F.perfil([(0, .010), (.016, .010), (.018, .0), (h - .018, 0), (h - .016, .010), (h, .010)]); y = (F.ny - .5 - np.arange(F.ny)) / F.py; F.z += (np.sqrt(np.clip(1 - ((y - h / 2) / (h * .39)) ** 2, 0, 1)) * .034).astype(np.float32)[:, None]; g, r = of.grinalda(F, h / 2, h * .74, 4, None, .038, .010, .030); our(F, r); return fim(F)


def faixas():
    P = Pacote('romano'); t = of.empilha([('friso-fora', .56, friso), ('guirlanda-fora', .86, guirlanda), ('arquitrave-fora', .44, arquitrave), ('sima-fora', .40, sima), ('batente-fora', .36, batente), ('coroa-fora', .30, coroa), ('base-fora', .24, base), ('louro-fora', .16, louro)], 1024, L, 'romano-faixa', P); return dict(mapa=t, trims=P.d['trims'])


# ------------------------------ clay: the eagle, the arms ------------------------------
def aguia(asa=0.):
    """The eagle seen from before, its wings spread, its head turned to its right hand: 1 m from its claws to its crown. asa: how high the wings are lifted."""
    B = fg.Barro(); g = np.random.default_rng(4); cs, sn = np.cos, np.sin
    for t in range(-3, 4): a = -np.pi / 2 + t * .17; B.cap((t * .018, .22, -.05), (cs(a) * .34 + t * .018, .24 + sn(a) * .34, -.07 + .01 * (t % 2)), .034, .030, .006, 'cauda%d' % (t % 2), .35)
    for s in (-1, 1):
        om, pu = np.array([s * .13, .66]), np.array([s * (.40 - .06 * asa), .80 + .16 * asa]); po = np.array([s * (.58 - .10 * asa), .77 + .26 * asa])
        for i in range(9):  # the long feathers, fanned from the wrist down to the flank
            q = i / 8; b = pu + (po - pu) * (1 - q); a = np.interp(q, [0, 1], [-.02 + 1.0 * asa, -1.35 + .35 * asa]); l = np.interp(q, [0, .3, 1], [.46, .52, .44]); e = b + l * np.array([s * cs(a), sn(a)]); m = b * .45 + e * .55 + np.array([s * .012, .012]); B.fio([(*b, -.02 - .003 * i), (*m, -.01 - .003 * i), (*e, -.03 - .003 * i)], [.028, .040, .020], .004, 'pena%d' % (i % 2), .40)
        for i in range(7):  # those of the arm
            q = i / 6; b = pu + (om - pu) * q * .95; a = np.interp(q, [0, 1], [-1.30 + .3 * asa, -1.52]); l = np.interp(q, [0, 1], [.40, .30]); e = b + l * np.array([s * cs(a), sn(a)]); B.fio([(*b, .005), (*(b * .45 + e * .55), .012 - .002 * i), (*e, -.005)], [.030, .038, .018], .004, 'pena%d' % (i % 2), .40)
        for fila, (l, z, n) in enumerate(((.20, .035, 10), (.115, .058, 11), (.065, .075, 12))):  # three rows of coverts
            for i in range(n): q = (i + .5 * (fila % 2)) / n; b = (po + (pu - po) * q * 3) if q < .33 else pu + (om - pu) * (q - .33) / .67; a = np.interp(q, [0, 1], [-.35 + .8 * asa, -1.5]); e = b + l * np.array([s * cs(a), sn(a)]); B.cap((*b, z), (*e, z - .015), .026, .024, .004, 'cob%d' % (fila % 2), .5)
        B.fio([(*om, .06), (*((om + pu) / 2 + [0, .005]), .075), (*pu, .075), (*po, .05)], [.055, .046, .040, .024], .010, 'braco')
        B.cap((s * .075, .30, .05), (s * .105, .13, .06), .072, .034, .03, 'coxa'); B.cap((s * .105, .13, .06), (s * .11, .055, .07), .022, .020, .008, 'pata')
        for t in (-1, 0, 1): B.fio([(s * .11, .055, .07), (s * .11 + t * .045, .035, .13), (s * .11 + t * .055, .0, .145)], [.018, .016, .006], .004, 'pata')
        for i in range(3): B.cap((s * (.07 + .02 * i), .30 - .035 * i, .115 - .01 * i), (s * (.085 + .02 * i), .20 - .035 * i, .105), .020, .012, .005, 'cob%d' % (i % 2), .6)
    B.elip((0, .50, .02), (.145, .27, .125), 0, .04, 'corpo'); B.elip((0, .62, .05), (.135, .14, .115), 0, .04, 'corpo'); B.cap((0, .68, .04), (-.02, .86, .06), .098, .066, .05, 'corpo')
    for j in range(7):
        n = 4 if j % 2 else 5
        for i in range(n): x = (i - (n - 1) / 2) * .052 * (1 - .04 * abs(j - 2)); y = .74 - j * .062; B.cap((x, y + .02, .135 - abs(x) * .35 - abs(j - 2) * .004), (x, y - .035, .150 - abs(x) * .38 - abs(j - 2) * .006), .026, .016, .003, 'cob%d' % ((i + j) % 2), .6)
    B.elip((-.035, .905, .065), (.078, .062, .060), .1, .03, 'cabeca'); B.fio([(-.095, .915, .068), (-.150, .912, .068), (-.176, .880, .068), (-.170, .850, .068)], [.034, .029, .018, .004], .010, 'bico'); B.elip((-.062, .925, .112), (.013, .011, .012), 0, .002, 'olho'); B.cap((-.095, .945, .105), (-.030, .940, .118), .012, .010, .006, 'cabeca'); B.tira((-.066, .925, .118), (.020, .014, .012), 0, .006); B.elip((-.066, .924, .108), (.012, .011, .012), 0, .002, 'olho')
    for i in range(9): a = .2 + i * .30; B.cap((-.02 + cs(a) * .055, .88 + sn(a) * .035, .09), (.0 + cs(a - .9) * .105, .80 + sn(a) * .035, .085), .017, .007, .004, 'cob%d' % (i % 2), .7)
    return B


def elmo():
    """A helmet to its left: the bowl, its brow and neck guards, the cheek piece, the great crest. 1 m tall."""
    B = fg.Barro(); B.elip((0, .46, 0), (.31, .29, .24), 0, .004, 'aco'); B.elip((.22, .34, 0), (.17, .16, .17), 0, .06, 'aco'); B.cap((-.30, .42, .0), (-.44, .38, 0), .11, .05, .05, 'ouro', .9); B.fio([(-.30, .47, .10), (-.05, .40, .245), (.20, .30, .205), (.40, .17, .06)], .022, .006, 'ouro'); B.cap((.30, .22, .02), (.46, .10, .0), .11, .045, .04, 'aco', .8)
    B.elip((-.06, .22, .17), (.115, .19, .055), .15, .015, 'ouro'); B.elip((-.08, .04, .15), (.06, .06, .04), 0, .03, 'ouro'); B.elip((0, .52, .22), (.07, .07, .035), 0, .006, 'ouro')
    for i in range(20): a = np.pi * (1.02 - i / 19 * 1.12); p = np.array([np.cos(a) * .33, .46 + np.sin(a) * .31]); d = np.array([np.cos(a), np.sin(a)]); r = .22 + .03 * (i % 2); w = p + d * r + np.array([.05, .02]); B.fio([(*p, 0), (*(p + d * r * .55), .01), (*w, 0)], [.030, .038, .018], .008, 'crista%d' % (i % 2), .75)
    B.fio([(np.cos(a) * .325, .46 + np.sin(a) * .305, 0) for a in np.linspace(np.pi * 1.02, -.25, 14)], .030, .006, 'ouro'); return B


def couraca():
    """A cuirass from before: its muscles, its shoulder pieces, the head on its breast, two rows of straps. 1 m tall."""
    B = fg.Barro(); B.elip((0, .70, 0), (.30, .24, .18), 0, .004, 'aco'); B.elip((0, .48, .01), (.235, .24, .165), 0, .08, 'aco')
    for i in range(11): x = (i - 5) * .056; B.cap((x, .32, .13 - abs(i - 5) * .014), (x * 1.18, .10, .14 - abs(i - 5) * .016), .030, .030, .004, 'tira%d' % (i % 2), .45); B.elip((x * 1.18, .085, .145 - abs(i - 5) * .016), (.024, .030, .016), 0, .003, 'ouro')
    for i in range(10): x = (i - 4.5) * .058; B.cap((x, .36, .15 - abs(i - 4.5) * .014), (x * 1.12, .24, .165 - abs(i - 4.5) * .016), .031, .030, .004, 'tira%d' % ((i + 1) % 2), .45)
    for s in (-1, 1):
        B.elip((s * .125, .74, .125), (.125, .092, .060), s * -.12, .03, 'aco'); B.cap((s * .17, .93, .02), (s * .12, .76, .17), .050, .038, .012, 'ouro', .6); B.elip((s * .30, .82, .0), (.10, .11, .11), s * .5, .04, 'aco')
        for i in range(5): a = -.9 + i * .28; B.cap((s * .33, .80, .02), (s * (.33 + .17 * np.cos(a)), .80 + .17 * np.sin(a), .03), .026, .028, .004, 'tira%d' % (i % 2), .5)
        for y, w in ((.58, .058), (.50, .055), (.43, .050)): B.elip((s * .058, y, .158), (w, .036, .026), 0, .012, 'aco')
        B.fio([(s * .02, .40, .165), (s * .10, .385, .155), (s * .20, .43, .11)], .016, .006, 'ouro')
    B.elip((0, .79, .165), (.052, .056, .030), 0, .006, 'ouro'); B.fio([(-.22, .365, .12), (-.10, .335, .160), (0, .33, .172), (.10, .335, .160), (.22, .365, .12)], .022, .004, 'ouro'); B.elip((0, .33, .18), (.050, .030, .022), 0, .003, 'ouro'); B.anel((0, .955, .0), .105, .026, .01, 'ouro', 1.); return B


def escudo(redondo=False):
    """An oval shield, its rim, its boss, the winged bolt: 1 m tall."""
    B = fg.Barro(); a, b = (.5, .5) if redondo else (.30, .5); B.elip((0, .5, 0), (a, b, .10), 0, .004, 'campo'); n = 40; B.fio([(np.cos(t) * a * .96, .5 + np.sin(t) * b * .97, .030) for t in np.linspace(0, 2 * np.pi, n + 1)], .024, .004, 'ouro'); B.elip((0, .5, .10), (.085, .085, .06), 0, .010, 'ouro')
    for s in (-1, 1):
        B.fio([(0, .5 + s * .08, .10), (0, .5 + s * .22, .095), (0, .5 + s * .38, .06)], [.030, .036, .006], .006, 'ouro')
        for t in (-1, 1): B.fio([(t * .03, .5 + s * .10, .098), (t * .10, .5 + s * .19, .088), (t * .07, .5 + s * .27, .078), (t * .13, .5 + s * .36, .045)], [.016, .016, .014, .005], .004, 'ouro')
        for i in range(4): B.cap((s * .07, .5 + .01, .10), (s * (a * (.72 - .05 * i)), .5 + .13 - i * .075, .055), .018, .020, .004, 'pena%d' % (i % 2), .6)
    return B


def trofeu(partes=False):
    """Arms hung on a post: the cuirass, the helmet over it, two shields behind, spears and a trumpet: 1.75 m tall."""
    A = fg.Barro(); B = fg.Barro(); B.cap((0, .02, -.02), (0, 1.55, -.02), .045, .038, .004, 'haste'); B.cap((-.42, 1.14, -.02), (.42, 1.14, -.02), .030, .030, .01, 'haste')
    for s, z in ((-1, -.15), (1, -.17)): A.cap((s * -.34, .10, z), (s * .52, 1.70, z), .016, .015, .002, 'haste'); u = np.array([.86, 1.60]) / np.hypot(.86, 1.60); p = np.array([s * .52, 1.70]); A.fio([(*p, z), (*(p + u * [s, 1] * .07), z), (*(p + u * [s, 1] * .19), z)], [.018, .040, .004], .004, 'ouro', .5)
    A.junta(escudo(), -.34, .28, -.10, .84, .42); A.junta(escudo(), .34, .28, -.10, .84, -.42); B.junta(couraca(), 0, .56, .0, .74); B.junta(elmo(), .0, 1.24, .0, .46)
    for s in (-1, 1): B.fio([(s * .10, .06, .10), (s * .13, .30, .12), (s * .12, .50, .10)], [.052, .072, .062], .02, 'aco', .8); B.elip((s * .12, .50, .14), (.05, .05, .04), 0, .01, 'ouro')
    return (B, A) if partes else B.junta(A, 0, 0, 0, 1.)


# ------------------------------ the sheet of the front ------------------------------
W, H = 2048, 1024
LUG = dict(timpano=(0, 0, 2048, 456), armas=(0, 456, 420, 568), lumes=(420, 456, 420, 568), capitel=(840, 456, 330, 340), clipeo=(1170, 456, 330, 330), acroterio=(1500, 456, 330, 330), leao=(1830, 456, 218, 218), folhao=(1830, 674, 109, 200), folha=(1939, 674, 109, 200), marmore=(1170, 786, 330, 238), flama=(1500, 786, 218, 238), topo=(840, 796, 330, 228))
def uvde(n): x, y, w, h = LUG[n]; return ((x + .6) / W, 1 - (y + h - .6) / H, (x + w - .6) / W, 1 - (y + .6) / H)
AG = {'bico': (OURO, 1, ASP, 1), 'pata': (OURO, 1, ASP, 1), 'braco': (OURO, .9, ASP, 1), 'pena1': ('#d9c08a', .5, .5), 'olho': ('#2a1a10', .9, .3), '*': (MARM, .25, .5)}
AR = {'ouro': (OURO, 1, ASP, 1), 'crista': ('#8e3a34', .75, .6), 'campo': ('#7d3338', .85, .5), 'haste': (OURO, .8, ASP, 1), 'tira1': ('#d8c39a', .5, .5), '*': (MARM, .25, .48)}


def timpano():
    """Nine metres of pediment: the eagle over the wreath and its ribbons, the arms of the beaten laid down to the corners."""
    F = Folha(8.96, 2.0, 228, 2, em_x=False, W=2048, H=456, seed=7); of.pedra(F, 5, .2); nua = F.c.copy(); fundo(F, np.ones_like(F.z), PORF_F, .92, .6); g = F.faixa(0, .07); F.c += (nua - F.c) * g[..., None]; F.z += g * .014; m = 4.48; cn = fg.Cena(F, nua)
    po = lambda B, x, y, e, cores, alto, k=1.: cn.por(fg.molda(B, F.px * e), x, y, e, alto, .008, cores)
    def vira(B, a, e=1.): return fg.Barro().junta(B, 0, 0, 0, 1., a)
    # the banners and the spears, behind; then the shields, the cuirasses, the helmets, smaller toward the corners
    for s in (-1, 1):
        for x0, y0, a, l in ((1.02, .10, .20, 1.36), (1.42, .10, .52, 1.42), (2.30, .08, .75, 1.22), (3.0, .05, 1.02, 1.05)):
            u_ = np.array([s * np.sin(a), np.cos(a)]); p = np.array([m + s * x0, y0]); q = p + u_ * l; h_ = fita(F, np.array([p, q]), .036); F.poe(h_, .014, 'redondo', .018, 'soma'); F.pinta(h_, OURO, 1, ASP, 1); h_ = fita(F, mo.poe([(0, 0), (.05, 0), (.22, 0)], *q, math.atan2(u_[1], u_[0])), [.03, .10, .004], (0, 0)); our(F, h_, .016, .02)
    escd, escr, cou, elm = escudo(), escudo(True), couraca(), elmo(); e2 = fg.Barro()
    for s in (-1, 1):
        po(vira(escd, s * -.55), m + s * 1.52, .22, 1.02, AR, .036); po(vira(escr, 0), m + s * 2.36, .10, .66, AR, .034); po(vira(escd, s * -1.12), m + s * 3.02, .22, .74, AR, .030)
    esp = fg.Barro()
    for s in (-1, 1): po(cou, m + s * 1.22, .075, .84, AR, .052); po(vira(cou, s * -.25), m + s * 2.72, .08, .50, AR, .042)
    def elmos(): po(elm, m - 1.80, .07, .56, AR, .050); po(elm, m - 3.32, .06, .33, AR, .036)
    elmos(); gf.espelhada(F, elmos)
    for s in (-1, 1):  # (a sheaf of laurel and the ribbon's end, down to the very corner)
        l_ = mo.bez((m + s * 3.45, .13), (m + s * 3.7, .16), (m + s * 3.9, .09), (m + s * 4.22, .075), 30)
        for par, a in ((1, .012), (0, .016)): q = F.mascara(lambda c, p: mo.louro(c, p, l_, .17, None, par)); F.poe(q, a, 'folha', .012, 'soma'); F.pinta(q, MARM if par == 0 else OURO, .9)
    # the wreath and the eagle in it
    c0 = (m, .86); an = np.linspace(-np.pi / 2 + .10, np.pi * 1.5 - .10, 160); R0 = .70
    for par, a in ((1, .020), (0, .040), (2, .050)): q = F.mascara(lambda c, p: [mo.louro(c, p, [(c0[0] + s * np.cos(t) * R0, c0[1] + np.sin(t) * R0) for t in np.linspace(-np.pi / 2 + .08, np.pi / 2 - .02, 90)], .30, None, par) for s in (-1, 1)]); F.poe(q, a, 'folha' if par == 0 else 'redondo', .022, 'sobre', F.z * .6); F.pinta(q, OURO, 1, ASP, 1)
    q = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.curva([(m + s * .03, .17), (m + s * .30, .20), (m + s * .52, .10), (m + s * .80, .14)], 14), [.05, .085, .06, .10], (0, 0)), p) for s in (-1, 1)] + [mo.disco(c, p, m, .165, .062)]); F.poe(q, .034, 'cordao', .016, 'sobre', F.z * .6); F.pinta(q, '#8e3a34', .85, .6)
    po(aguia(.55), m, .24, 1.42, AG, .105); F.z *= 2.1; fim(F, .35, .25); F.pinta(F.fundos(.03) * .6, '#2e1012', .5); mp = mapas(F, .022); teto = lambda x: 2.0 * np.clip(1 - np.abs(x - 4.48) / 4.48, 0, 1); A = pano_(F, .016, .024, uvde('timpano'), teto, 5900); return dict(mapas=dict(timpano=mp), modelos={'timpano-fora': [A, longe(A, 1300)]})


def moldurada(F, cor, w=.10):
    """A panel's frame: marble, a gilded line, the field sunk."""
    d = np.minimum.outer(np.minimum(np.arange(F.ny) + .5, F.ny - np.arange(F.ny) - .5) / F.py, np.minimum(np.arange(F.nx) + .5, F.nx - np.arange(F.nx) - .5) / F.px).astype(np.float32); F.z += np.interp(d, [0, .012, .03, .045, .062, .075, w - .012, w], [0, .040, .046, .036, .036, .044, .030, 0]).astype(np.float32); fundo(F, (d > w).astype(np.float32), cor, .93); our(F, ((d > .046) & (d < .060)).astype(np.float32)); return d


def misula(perf, w, uf, ul, topo=True):
    """A bracket: its outline from the side [(out, y) … from its foot up its face], w wide, its back on the wall; the face shows one picture, its sides another."""
    P = np.asarray(perf, float); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s_ /= s_[-1]; V, N, U, T = [], [], [], []
    d = np.gradient(P, axis=0); n = np.stack([d[:, 1], -d[:, 0]], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); k = len(P)
    for x, u_ in ((-w / 2, uf[0]), (w / 2, uf[2])): V += [(x, y, z) for z, y in P]; N += [(0, b, a) for a, b in n]; U += [(u_, uf[1] + (uf[3] - uf[1]) * q) for q in s_]
    T += [t for i in range(k - 1) for t in ((i, i + k, i + k + 1), (i, i + k + 1, i + 1))]; mz, my = P[:, 0].max(), P[:, 1]; hh = my.max() - my.min(); e = max(hh, mz)
    for x, nx in ((-w / 2, -1), (w / 2, 1)):
        b = len(V); V += [(x, y, z) for z, y in P] + [(x, y, 0) for z, y in P]; N += [(nx, 0, 0)] * (2 * k); g = lambda z, y: (ul[0] + (ul[2] - ul[0]) * z / e, ul[1] + (ul[3] - ul[1]) * (y - my.min()) / e); U += [g(z, y) for z, y in P] + [g(0, y) for z, y in P]
        for i in range(k - 1): q = ((b + i, b + i + 1, b + k + i + 1), (b + i, b + k + i + 1, b + k + i)); T += [t[::-1] for t in q] if nx > 0 else q  # (each side looks out: L-2572)
    return np.array(V, float), np.array(N, float), np.array(U, float), np.array(T)


def placas():
    """What is laid on the walls and the cornices: two panels, the pilaster's capital, the roundel, the palmette, the lion's head, the brackets."""
    out, mod = {}, {}
    F = Folha(1.2, 1.62, 350, 2, em_x=False, W=420, H=568, seed=11); of.pedra(F, 11, .2); nua = F.c.copy(); moldurada(F, PORF_F); cn = fg.Cena(F, nua); cn.por(fg.molda(trofeu(), F.px * .78), .60, .135, .78, .062, .012, AR); F.z *= 1.35; fim(F, .35, .25); F.pinta(F.fundos(.02) * .6, '#2e1012', .4); out['armas'] = mapas(F, .012); A = pano_(F, .010, .02, uvde('armas'), None, 2600); mod['painel-armas-fora'] = [A, longe(A, 420)]
    F = Folha(1.2, 1.62, 350, 2, em_x=False, W=420, H=568, seed=12); of.pedra(F, 12, .2); nua = F.c.copy(); moldurada(F, '#3d6a56')
    for s in (-1, 1):  # two torches crossed, bound; the wreath over them
        B = fg.Barro(); a, b = np.array([.60 - s * .24, .20]), np.array([.60 + s * .27, 1.08]); u_ = (b - a) / np.hypot(*(b - a)); q = fita(F, np.array([a, b]), [.026, .060]); F.poe(q, .034, 'redondo', .026, 'sobre', F.z * .5 + .008); F.c += (nua - F.c) * q[..., None]
        for t in np.linspace(.12, .92, 7): c_ = a + (b - a) * t; q = fita(F, np.array([c_ + [-u_[1] * .045, u_[0] * .045], c_ - [-u_[1] * .045, u_[0] * .045]]), .022); our(F, q, .012, .01)
        for k, (da, l) in enumerate(((-.5, .20), (.5, .20), (-.22, .29), (.22, .27), (0, .33))): g = math.atan2(u_[1], u_[0]) + da; q = fita(F, mo.poe(mo.bez((0, 0), (l * .4, -.05 * np.sign(da or 1)), (l * .7, .05 * np.sign(da or 1)), (l, 0), 14), *b, g), [.05, .075, .045, .004], (0, 0)); F.poe(q, .026 + .004 * k, 'folha', .02, 'sobre', F.z * .4 + .006); F.pinta(q, OURO, 1, ASP, 1)
    for par, a in ((1, .016), (0, .034), (2, .044)): q = F.mascara(lambda c, p: [mo.louro(c, p, [(.60 + s * np.cos(t) * .275, .74 + np.sin(t) * .285) for t in np.linspace(-np.pi / 2 + .1, np.pi / 2 - .12, 60)], .175, None, par) for s in (-1, 1)]); F.poe(q, a, 'folha' if par == 0 else 'redondo', .014, 'sobre', F.z * .55 + .008); (F.pinta(q, OURO, 1, ASP, 1) if par else F.pinta(q, MARM, .95, .5))
    q = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.curva([(.60, .455), (.60 + s * .12, .40), (.60 + s * .22, .43), (.60 + s * .30, .33), (.60 + s * .26, .24), (.60 + s * .33, .17)], 12), [.03, .05, .04, .05, .04, .06], (0, 0)), p) for s in (-1, 1)]); F.poe(q, .024, 'cordao', .010, 'sobre', F.z * .4 + .008); F.pinta(q, '#b45a4c', .8, .6)
    for par, a in ((0, .018), (1, .028)): q = M(F, mo.roseta, .60, .74, .115, 8, .2, par); F.poe(q, a, 'folha', .02, 'soma'); F.pinta(q, MARM, .95, .5)
    our(F, M(F, mo.roseta, .60, .74, .115, 8, .2, 2), .036, .014); F.z *= 1.35; fim(F, .35, .25); out['lumes'] = mapas(F, .012); A = pano_(F, .010, .02, uvde('lumes'), None, 2400); mod['painel-lumes-fora'] = [A, longe(A, 400)]
    # the pilaster's Corinthian capital (.62 at its foot, .80 at the abacus, .82 tall)
    F = Folha(.84, .866, 393, 2, em_x=False, W=330, H=340, seed=13); of.pedra(F, 13, .2); cx = .42; corpo = F.mascara(lambda c, p: c.drawPath(mo.via(np.concatenate([mo.bez((cx - .25, 0), (cx - .25, .35), (cx - .27, .55), (cx - .40, .735), 20), [(cx - .40, .866), (cx + .40, .866)], mo.bez((cx + .40, .735), (cx + .27, .55), (cx + .25, .35), (cx + .25, 0), 20)]), True), p)); tudo = corpo.copy()
    q = F.faixa(0, .05); F.poe(q, .030, 'redondo', .025, 'max')
    nua = F.c.copy()
    def fl(R, x, g, alto, larg):  # (what is under a leaf is smoothed away first: no vein shows through another leaf)
        m = np.maximum.reduce([F.mascara(lambda c, p: mo.acanto(c, p, x, .03, R, g, parte=q, larg=larg, lob=3, dedos=3)) for q in (0, 1, 2)]) > .5; F.z = np.where(m, nd.gaussian_filter(F.z, .022 * F.px), F.z); F.c = np.where(m[..., None], nua, F.c); np.maximum(tudo, folhagem(F, x, .03, R, None, alto, g=g, larg=larg, lob=3, dedos=3), out=tudo)
    for s in (-1, 1):
        S_ = np.concatenate([mo.bez((cx + s * .07, .34), (cx + s * .10, .56), (cx + s * .20, .69), (cx + s * .325, .70), 24), mo.espiral(cx + s * .325, .630, .070, .014, np.pi / 2, -1.7 * s)[1:]]); q = F.mascara(lambda c, p: c.drawPath(mo.fita(S_, [.034, .040, .028, .020]), p)); np.maximum(tudo, q, out=tudo); F.poe(q, .050, 'redondo', .016, 'max', F.z * .4 + .02); S2 = np.concatenate([mo.bez((cx + s * .05, .36), (cx + s * .04, .50), (cx + s * .03, .60), (cx + s * .055, .655), 18), mo.espiral(cx + s * .070, .62, .038, .008, np.pi / 2 + .4 * s, -1.4 * s)[1:]]); q = F.mascara(lambda c, p: c.drawPath(mo.fita(S2, [.020, .022, .014]), p)); F.poe(q, .030, 'redondo', .010, 'max', F.z * .4 + .016)
    [fl(R_, cx + x_, g_, a_, l_) for R_, x_, g_, a_, l_ in ((.60, -.20, .10, .012, .36), (.60, .20, -.10, .012, .36), (.52, 0, 0, .014, .38), (.32, -.18, .05, .016, .48), (.32, .18, -.05, .016, .48), (.35, 0, 0, .018, .48))]
    y_ = (F.ny - .5 - np.arange(F.ny)) / F.py; ab = F.faixa(.728, .866) * corpo; tudo = np.maximum(tudo, ab); F.z = np.where(ab > .5, np.interp(y_, [.728, .745, .770, .790, .80, .83, .866], [.060, .068, .060, .062, .075, .088, .088])[:, None], F.z).astype(np.float32); our(F, F.faixa(.792, .806) * ab)
    for par, a in ((0, .030), (1, .044)): q = M(F, mo.roseta, cx, .795, .075, 8, .2, par); F.poe(q, a, 'folha', .016, 'sobre', .07 * np.ones_like(F.z)); np.maximum(tudo, q, out=tudo)
    our(F, M(F, mo.roseta, cx, .795, .075, 8, .2, 2), .05, .012); fim(F, .5, .25); F.c *= (1 - .35 * F.fundos(.014))[..., None]; out['capitel'] = mapas(F, .009); A = recorte(F, nd.binary_closing(tudo > .5, iterations=5).astype(np.float32), uvde('capitel'), .055, .012, .0085, 2600, .006, borda=.012); mod['capitel-pilastra-fora'] = [A, longe(A, 460)]
    # the roundel: the winged bolt on porphyry in a ring of laurel
    F = Folha(1.1, 1.1, 300, 2, em_x=False, W=330, H=330, seed=14); of.pedra(F, 14, .2); nua = F.c.copy(); d = np.hypot((np.arange(F.nx) + .5) / F.px - .55, ((F.ny - np.arange(F.ny) - .5) / F.py - .55)[:, None]); disco = (d < .54).astype(np.float32); fundo(F, (d < .375).astype(np.float32), PORF_F, .93); F.z += np.interp(d, [0, .35, .375, .385, .40, .50, .52, .54], [.03, .0, .0, .05, .045, .045, .055, .0]).astype(np.float32)
    A_ = lambda R, w, **k: F.mascara(lambda c, p: [mo.louro(c, p, [(.55 + s * np.cos(t) * R, .55 + np.sin(t) * R) for t in np.linspace(-np.pi / 2 + .04, np.pi / 2 - .04, 90)], w, None, k['parte'], k['parte'] == 2) for s in (-1, 1)])
    for par, a in ((1, .010), (0, .024)): q = A_(.452, .105, parte=par); F.poe(q, a, 'folha', .012, 'soma')
    our(F, ((d > .384) & (d < .400) | (d > .508) & (d < .524)).astype(np.float32)); cn = fg.Cena(F, nua); cn.por(fg.molda(aguia(.35), F.px * .62), .55, .235, .62, .060, .012, AG); F.z *= 1.2; fim(F, .35, .25); out['clipeo'] = mapas(F, .012); A = recorte(F, disco, uvde('clipeo'), .02, .02, .016, 1500, .010, borda=.025); mod['clipeo-fora'] = [A, longe(A, 260)]
    # the palmette of the eaves and of the bowls
    F = Folha(.50, .50, 660, 2, em_x=False, W=330, H=330, seed=15); of.pedra(F, 15, .2); cam = []
    for par, al in ((0, .016), (1, .026), (2, .032)): q = F.mascara(lambda c, p: mo.palmeta(c, p, .25, .155, .325, 9, 0, 2.2, .9, .20, par)); cam.append(q); F.poe(q, al, 'redondo', .014, 'sobre', F.z * .5); par == 2 and F.pinta(q, OURO, 1, ASP, 1)
    for s in (-1, 1): S_ = np.concatenate([mo.bez((.25, .03), (.25 + s * .10, .02), (.25 + s * .20, .04), (.25 + s * .205, .10), 18), mo.espiral(.25 + s * .135, .10, .070, .012, 0 if s > 0 else np.pi, 1.6 * s)[1:]]); q = F.mascara(lambda c, p: c.drawPath(mo.fita(S_, [.050, .034, .022]), p)); cam.append(q); F.poe(q, .022, 'redondo', .012, 'sobre', F.z * .5)
    q = F.mascara(lambda c, p: mo.ret(c, p, .13, 0, .37, .045)); cam.append(q); F.poe(q, .022, 'redondo', .012, 'max'); fim(F, .45, .25); m = nd.binary_dilation(nd.binary_closing(np.maximum.reduce(cam) > .5, iterations=int(.012 * F.px)), iterations=int(.004 * F.px)); out['acroterio'] = mapas(F, .008); A = recorte(F, m.astype(np.float32), uvde('acroterio'), .016, .016, .0070, 700, .005); mod['palmeta-fora'] = [A, longe(A, 120)]
    # the lion's head that spouts
    F = Folha(.40, .40, 545, 2, em_x=False, W=218, H=218, seed=16); of.pedra(F, 16, .2); P = fg.molda(cara_leao(), F.px * .185); cn = fg.Cena(F); cn.por(P, .20, .205, .185, .115, .004, {'olho': ('#4a3426', .8, .5), 'juba': ('#dcc79a', .35, .55), '*': (MARM, .3, .5)}); m = nd.binary_closing(cn.cheio, iterations=4).astype(np.float32); fim(F, .5, .2); out['leao'] = mapas(F, .008); A = recorte(F, m, uvde('leao'), .015, .010, .0065, 1100, .005, borda=.012); mod['carranca-fora'] = [A, longe(A, 180)]
    # the leaf on the brackets' faces, the plain patches
    F = Folha(.20, .367, 545, 2, em_x=False, W=109, H=200, seed=17); of.pedra(F, 17, .2); folhagem(F, .10, .36, .33, None, .012, g=np.pi, larg=.42, lob=4, dedos=3); [our(F, fita(F, np.array([(x, 0), (x, .367)]), .010), .006, .005) for x in (.008, .192)]; fim(F, .5); out['folhao'] = F.assa()
    F = Folha(.3, .55, 363, 2, W=109, H=200, seed=9); gf.dourado(F, .3); out['folha'] = F.assa(); F = Folha(.9, .65, 366, 2, W=330, H=238, seed=9); of.pedra(F, 19, .3); F.mao(.0008, .02); out['marmore'] = F.assa()
    ul = uvde('marmore'); S1 = [(.03, 0), (.075, .012), (.105, .045), (.110, .075), (.150, .092), (.23, .105), (.30, .120), (.345, .150), (.350, .185)]; A = misula(S1, .15, uvde('folhao'), ul); B = misula([S1[0], S1[3], S1[5], S1[-1]], .15, uvde('folhao'), ul); mod['modilhao-fora'] = [A, B]
    S2 = [(.02, 0), (.09, .015), (.125, .06), (.115, .12), (.085, .19), (.080, .30), (.110, .42), (.175, .52), (.245, .57), (.285, .63), (.285, .69), (.25, .74)]; A = misula(S2, .24, uvde('folhao'), ul); mod['misula-fora'] = [A, misula(S2[::3] + [S2[-1]], .24, uvde('folhao'), ul)]
    return dict(mapas=out, modelos=mod)


# ------------------------------ the door ------------------------------
def porta():
    """One leaf of the bronze door, 1.2 × 4.2 m: four framed panels, great studs on the rails, two lions' heads with their rings."""
    F = Folha(1.2, 4.2, 244, 3, em_x=False, W=292, H=1024, seed=31, cor=BRONZE, asp=.42); F.m[:] = 1.; n = ruido(F.ny, F.nx, 110, 3, 5); F.c *= (1 + n * .30)[..., None]; F.r = np.clip(F.r + n * .14, .2, 1); cl = '#a97a45'; pain = [(.17, 1.02), (1.19, 2.04), (2.21, 2.55), (2.72, 3.57), (3.74, 4.05)]; F.z += .030
    for a, b in pain: q = M(F, mo.ret, .165, a, 1.035, b); d = F.dist(q); F.z -= np.interp(d, [0, .010, .018, .030, .044, .052], [0, .005, .018, .008, .026, .032]) * (q > .5); F.pinta(q * (d > .018) * (d < .030), OURO, .9, ASP, 1)
    our(F, F.mascara(lambda c, p: [mo.disco(c, p, x, y, .030) for y in (.085, 1.105, 2.125, 2.635, 3.655, 4.125) for x in (.085, .285, .495, .705, .915, 1.115)] + [mo.disco(c, p, x, y, .022) for a, b in pain if b - a > .5 for y in np.linspace(a + .12, b - .12, 4) for x in (.083, 1.117)]), .034, .030)
    # the lowest: an acanthus rose with four leaves to its corners; the fourth: the wreath and the bolt; between, scrolls; atop, palmettes
    a, b = pain[0]; y = (a + b) / 2; q = folhagem(F, 0, 0, .40, cl, .014, onde=[(.60 + sx * .06, y + sy * .06, math.atan2(sy * .30, sx * .34) - np.pi / 2) for sx in (-1, 1) for sy in (-1, 1)], larg=.40, lob=3, dedos=3)
    for par, al in ((0, .016), (1, .026)): q = M(F, mo.roseta, .6, y, .19, 8, .2, par); F.poe(q, al, 'folha', .03, 'sobre', F.z * .4 + .008); F.pinta(q, cl, .8, .36, 1)
    our(F, M(F, mo.roseta, .6, y, .19, 8, .2, 2), .036, .02)
    for i in (1, 3):
        a, b = pain[i]; y = (a + b) / 2 + .03; e = .285
        for par, al in ((1, .010), (0, .018), (2, .024)): q = F.mascara(lambda c, p: [mo.louro(c, p, [(.60 + s * np.cos(t) * .335, y - .03 + np.sin(t) * .345) for t in np.linspace(-np.pi / 2 + .05, np.pi / 2 - .05, 60)], .13, None, par) for s in (-1, 1)]); F.poe(q, al, 'folha' if par == 0 else 'redondo', .012, 'soma'); F.pinta(q, cl if par < 2 else OURO, .9, .36, 1)
        P = fg.molda(cara_leao(), F.px * e); fg.Cena(F).por(P, .6, y, e, .088, .010, {'juba': ('#d29c4a', 1, .36, 1), 'olho': ('#2a1a10', .9, .3, 0), '*': (OURO, 1, .33, 1)}, ref=np.percentile(P.h[P.m], 99))
        an = fita(F, mo.espiral(.6, y - .150, .108, .1079, 0, 1.0), .027, (0, 0)) * (((F.ny - np.arange(F.ny) - .5) / F.py)[:, None] < y - .070); F.poe(an, .034, 'redondo', .015, 'soma'); F.pinta(an, OURO, 1, .3, 1)
    a, b = pain[2]; y = (a + b) / 2
    for s in (-1, 1): S_ = np.concatenate([mo.bez((.60, y - .09), (.60 + s * .10, y - .10), (.60 + s * .33, y - .10), (.60 + s * .34, y + .01), 20), mo.espiral(.60 + s * .235, y + .01, .105, .018, 0 if s > 0 else np.pi, 1.7 * s)[1:]]); our(F, F.mascara(lambda c, p: c.drawPath(mo.fita(S_, [.034, .024, .014]), p)), .018, .012)
    q = M(F, mo.palmeta, .60, y - .08, .20, 9, 0, 2.2, .9, .19); F.poe(q, .018, 'redondo', .012, 'soma'); F.pinta(q, cl, .9, .36, 1); a, b = pain[4]
    for x in (.34, .60, .86):
        for par in (0, 1, 2): q = M(F, mo.palmeta, x, a + .085, .185, 9, 0, 2.2, .9, .19, par); F.poe(q, .012 + .004 * par, 'redondo', .012, 'soma'); F.pinta(q, cl if par < 2 else OURO, .9, .36, 1)
    fu = F.fundos(.02); F.c *= (1 - .64 * fu)[..., None]; F.r = np.clip(F.r + fu * .3, 0, 1); qu = F.quinas(.006) * .5; F.c = F.c + (np.minimum(F.c * 1.7, 1) - F.c) * qu[..., None]; F.pinta(np.clip(fu * 1.2 - .55, 0, .4), '#4f6f5c', .5); mp = mapas(F, .012); uv = (.5 / 1024, .5 / 1024, 291.5 / 1024, 1 - .5 / 1024); A = pano_(F, .010, .020, uv, None, 4600); return dict(mapa=mp, modelos={'porta-folha': [A, longe(A, 700)]})


# ------------------------------ in the round: the quadriga, the eagle, the trophy ------------------------------
def redondos(B, espelha=(), giro=True):
    """A heap of clay for reliefs as true shapes: what faces the eye is said again behind (all but the tags in `espelha`, which have their own other side)."""
    from forma import Ellipsoid, RoundCone, Torus, u, tira, rot_x, rot_z
    out = []
    def um(q, z):
        c = lambda p: np.array([p[0], p[1], p[2] * z]); k = q[5]
        if q[0] == 'cap':
            a, b = c(q[1]), c(q[2])
            if np.linalg.norm(a - b) < abs(q[3] - q[4]) + 1e-3: return u(Ellipsoid((a + b) / 2, (max(q[3], q[4]),) * 3), k)
            return u(RoundCone(a, b, q[3], q[4], None if q[7] == 1 else ((0, 0, 1), q[7])), k)
        if q[0] == 'anel': return u(Torus(c(q[1]), q[2], q[3], rot_x(np.pi / 2), q[7]), k)
        return (tira if q[0] == 'fora' else u)(Ellipsoid(c(q[1]), q[2], rot_z(q[3])), k)
    for q in B.p:
        out.append((q[6], um(q, 1)))
        z = q[1][2] if q[0] != 'cap' else (q[1][2] + q[2][2]) / 2
        if not q[6].startswith(tuple(espelha) or ('#',)) and abs(z) > .012: out.append((q[6], um(q, -1)))
    return out


def _cav(passo, seed, vira, **k):
    """One horse of the team, facing +z, its feet on the ground: → (high, light)."""
    B = fg.cavalo(passo, seed=seed, crina='curta', **k); R = redondos(B, ('perna', 'casco')); m = f.barro([p for _, p in R], .0125, it=2); V = m.V; ouro = f.perto([p for t, p in R if t.startswith(('crina', 'cauda', 'casco'))], V, .012)
    e = B.eixo; X = V[:, 0] * np.cos(e) + (V[:, 1] - 1.1) * np.sin(e); Y = -V[:, 0] * np.sin(e) + (V[:, 1] - 1.1) * np.cos(e); n0 = B.pontos['crista3']; a = B.pontos['crista1'] - n0; a = a / np.hypot(*a[:2]); s = (V[:, 0] - n0[0]) * a[0] + (V[:, 1] - n0[1]) * a[1]
    faixa = lambda q, c, w: f.passo(w, w * .75, np.abs(q - c)); arreio = np.maximum(faixa(X, .16, .036) * (Y > -.42) * (Y < .45), faixa(s, -.10, .032) * (V[:, 1] > 1.0)) * (1 - f.perto([p for t, p in R if t.startswith(('perna', 'crina'))], V, .01)); m = m.desloca(.014 * arreio); m.marca(ouro=np.maximum(ouro, arreio))
    V = m.V.copy(); w = f.passo(.45, 1.15, V[:, 0]) * vira; c, s = np.cos(w), np.sin(w); x, z = V[:, 0] - .45, V[:, 2]; V[:, 0], V[:, 2] = .45 + x * c - z * s, x * s + z * c; m.V = np.stack([-V[:, 2], V[:, 1] - np.percentile(V[:, 1], .02), V[:, 0]], 1); m.N = None; return m, f.decima(m, 3600, angulo=60)


def _vitoria():
    """The Victory who drives: 1.72 m, dressed to her feet, a wreath held up before her, the reins in the other hand, her wings lifted. → pieces' (high, light) by name."""
    import grego as gr
    from forma import Ellipsoid, RoundCone, RBox, Tubo, u, tira, rot_x, rot_y, rot_z, mat
    from scipy.ndimage import gaussian_filter1d as g1
    TAU = 2 * np.pi; ys = np.concatenate([np.linspace(0, .78, 170), np.linspace(.785, 1.32, 120)]); t = lambda *q: g1(np.interp(ys, [a for a, _ in q], [b for _, b in q]), 9, mode='nearest'); rx = t((0, .30), (.12, .255), (.45, .20), (.72, .180), (.90, .135), (1.04, .150), (1.16, .158), (1.24, .140), (1.29, .085), (1.32, .058)); rz = t((0, .33), (.12, .26), (.45, .175), (.72, .145), (.90, .105), (1.04, .120), (1.16, .118), (1.24, .095), (1.29, .068), (1.32, .054)); cz = t((0, -.12), (.2, -.07), (.5, -.02), (1.32, 0))
    def rel(an, y, w):
        b = f.passo(.85, .0, y); D = f.dobras(an + .32 * np.sin(y * 5 + an), 15); D2 = f.dobras(an + .4 + .2 * np.sin(y * 9), 24, fase=.4); per = np.exp(-((an + .40) / .42) ** 2) * f.passo(.90, .6, y) * f.passo(.06, .25, y); d = D * (.016 + .058 * b) * (1 - .80 * per) + per * .055 * np.exp(-((y - .47) / .20) ** 2) + (y > .86) * D2 * .015 * f.passo(1.31, 1.18, y) + .040 * np.sin(an * 4 + 1) * f.passo(.22, .0, y); d = d + .034 * np.exp(-((y - 1.085) / .075) ** 2) * (np.exp(-((an - .55) / .33) ** 2) + np.exp(-((an + .55) / .33) ** 2)); return d - .013 * np.exp(-((y - .915) / .018) ** 2), dict(pano=np.ones_like(an))
    corpo = f.veste(ys, 0, cz, rx, rz, 640, rel, tampa=True); yo = np.linspace(.60, .945, 80); r2 = lambda a: np.interp(yo, ys, a)
    so = f.veste(yo, 0, r2(cz), r2(rx), r2(rz), 560, lambda an, y, w: (.020 + f.dobras(an + .15, 14, fase=.2) * .048 * f.passo(.945, .65, y) + .028 * f.passo(.75, .60, y), dict(pano=np.ones_like(an))), tampa=True); an = np.arctan2(so.V[:, 0], so.V[:, 2]); k = f.passo(.76, .60, so.V[:, 1]); so.V[:, 1] += k * (.055 * (np.abs(((an * 14 / TAU + .3) % 1) - .5) * 2 - .5) - .045 * np.cos(an)); an = np.linspace(0, TAU, 70, endpoint=False)
    cinto = f.varre(f.redonda(10, .015, .011), np.stack([np.sin(an) * .149, 0 * an + .92, np.cos(an) * .118], 1), fecha=True, up=(0, 1, 0)).marca(ouro=1); E = lambda c, r, k=.02, R=None: u(Ellipsoid(c, r, R), k); C = lambda a, b, ra, rb, k=.02: u(RoundCone(a, b, ra, rb), k)
    P = [C((0, 1.17, -.015), (0, 1.41, .01), .070, .054, 0), E((0, 1.20, -.015), (.150, .058, .070), .05)]; br = {1: ((.155, 1.195, -.01), (.235, 1.03, .11), (.175, 1.09, .36)), -1: ((-.155, 1.20, -.01), (-.27, 1.30, .16), (-.225, 1.52, .33))}
    for s, (o, c, m) in br.items(): P += [E(o, (.054, .054, .052), .04), C(o, c, .045, .037, .025), C(c, m, .037, .026, .012), E(tuple(np.array(m) + [0, .02 * (s < 0), .03 * (s > 0)]), (.026, .030, .036), .012)]
    pele = f.barro(P, .006, it=2); mg = [f.varre(f.redonda(80, .062), f.suave([tuple(np.array(o) + [0, .012, 0]), tuple((np.array(o) + c) / 2), tuple(np.array(o) * .25 + np.array(c) * .75)], 36), escala=np.stack([np.linspace(.92, 1.18, 36)] * 2, 1), relevo=lambda U, V: .009 * f.dobras(V / .062, 9)).marca(pano=1) for o, c, _ in br.values()]
    M_ = mat(rot_x(.04), (0, 1.335, .012), 1.18); cb = gr.rosto(M_); hs = [q.move(M_) for q in gr.cabelo(.0035)]; co = np.array([-.225, 1.66, .36]); ra = .115; a = np.linspace(0, TAU, 80, endpoint=False); cor = [f.varre(f.redonda(8, .012), np.stack([co[0] + ra * np.cos(a), co[1] + ra * np.sin(a), co[2] + 0 * a], 1), fecha=True).marca(ouro=1)]
    for k in range(28): q = k * TAU / 28; m = f.folha(.078, .036, lambda t: (t, -.12 * t * t), n=(8, 5)).r(rot_y((k % 3 - 1) * .8)); m = m.r(rot_z(-.5 if k % 2 else .5)); cor.append(m.r(rot_z(q)).t(co[0] + ra * math.cos(q), co[1] + ra * math.sin(q), co[2]).marca(ouro=1))
    red = f.barro([u(Tubo([(.175 + d, 1.09, .39), (.10 + d * 2, 1.02, .70), (.02 + d * 5, 1.00, 1.05)], .009)) for d in (-.02, .02)], .006, it=1).marca(ouro=1); aa, al = gr.asa_plana(1.06, 9, 7, esp=.030, quinas=70, miolo=8, curva=.10, larga=1.2, px=.0016); R = mat(rot_x(-.22), (.045, 1.02, -.10)) @ mat(rot_y(math.radians(30)))
    al = al.move(R); esp = np.diag([-1., 1, 1, 1]); tudo = f.junta(corpo, so, cinto, pele, *mg, *cor, red); lt = f.decima(f.leve_de(f.junta(corpo, so, pele, *mg, *[q for q in cor[:1]]), 5200, voxel=.012), 3600, angulo=62); cab = f.junta(cb, *hs); return dict(corpo=(tudo, lt), cabeca=(cab, f.leve_de(cab, 900, voxel=.006)), asa=(aa.marca(ouro=1).move(R), al, [np.eye(4), esp]))


def _carro():
    """The chariot of the triumph: its curved front to +z, its floor .62 up, the axle at the origin, the pole running out before it."""
    from forma import RBox, RoundCone, Torus, Custom, Ellipsoid, Tubo, u, rot_z
    R0, y0 = .50, .60; cs, sn = np.cos, np.sin; topo = lambda a: y0 + .78 - .34 * f.passo(.7, 1.9, np.abs(a))
    def casca(P):
        x, y, z = P.T; r = np.hypot(x, z * .92 - 0); a = np.arctan2(x, z); return np.maximum.reduce([np.abs(r - R0 - .05 * (y - y0)) - .022, y0 - y, y - topo(a), (np.abs(a) - 1.95) * r])
    P = [u(Custom(casca, ((-.62, y0 - .02, -.62), (.62, y0 + .82, .66)))), u(RBox((0, y0, -.02), (.47, .028, .40), .02), .02)]; a = np.linspace(-1.95, 1.95, 40); rr = lambda y: R0 + .05 * (y - y0); O = [u(Tubo([(sn(t) * rr(topo(t)), topo(t), cs(t) * rr(topo(t)) / .92) for t in a], .034), .006), u(Tubo([(sn(t) * (R0 + .012), y0 + .03, cs(t) * (R0 + .012) / .92) for t in a], .030), .006)]
    for t in np.linspace(-1.6, 1.6, 9): O.append(u(Ellipsoid((sn(t) * (rr(y0 + .2)), y0 + .14, cs(t) * rr(y0 + .2) / .92), (.034, .034, .034)), .004))
    L_ = lambda s: [(sn(t) * (rr(y) + .012), y, cs(t) * (rr(y) + .012) / .92) for k in range(18) for t, y in [(s * .52 * sn(k / 17 * np.pi), y0 + .24 + .46 * (1 - cs(k / 17 * np.pi)) / 2)]]
    for s in (-1, 1):
        c = np.array(L_(s)); O.append(u(Tubo(c, .012), .004))
        for k in range(1, 17):
            for q in (-1, 1): d = c[min(17, k + 1)] - c[k - 1]; d = d / np.linalg.norm(d); n = np.array([c[k][0], 0, c[k][2]]); n /= np.linalg.norm(n); la = np.cross(n, d); O.append(u(RoundCone(tuple(c[k]), tuple(c[k] + d * .055 + la * q * .040 + n * .012), .013, .005), .003))
    O += [u(Ellipsoid((0, y0 + .47, rr(y0 + .47) / .92), (.075, .075, .05)), .01)] + [u(RoundCone((0, y0 + .47, .57), (sn(t) * .16, y0 + .47 + cs(t) * .16, .565 - abs(sn(t)) * .02), .020, .006), .004) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
    for s in (-1, 1):
        x = s * .66; O.append(u(Torus((x, .46, -.05), .425, .036, rot_z(np.pi / 2)), 0)); O.append(u(Ellipsoid((x, .46, -.05), (.095, .085, .085)), .01))
        for k in range(8): t = k * np.pi / 4; O.append(u(RoundCone((x, .46 + cs(t) * .07, -.05 + sn(t) * .07), (x, .46 + cs(t) * .42, -.05 + sn(t) * .42), .026, .018), .008))
    P += [u(RoundCone((-.66, .46, -.05), (.66, .46, -.05), .040, .040), .01), u(Tubo([(0, .56, .40), (0, .62, .95), (0, .95, 1.55), (0, 1.12, 2.0)], .036), .01), u(Tubo([(-1.05, 1.20, 1.98), (0, 1.13, 2.0), (1.05, 1.20, 1.98)], .030), .01), u(RBox((0, .53, .1), (.10, .06, .34), .03), .02)]
    m = f.barro(P + O, .0095, it=2); m.marca(ouro=f.perto(O, m.V, .01)); return m, f.decima(m, 2800, angulo=55)


def _aguia():
    from forma import Ellipsoid, RBox, Torus, RoundCone, u
    B = aguia(.62); R = redondos(B); d = np.array([0, .40, 0]); g = [u(Ellipsoid((0, .235, 0), (.215, .215, .215))), u(RBox((0, .025, 0), (.24, .030, .24), .012), .0), u(Torus((0, .235, 0), .212, .014), .006)]; m = f.barro([p for _, p in R], .0075, it=2); m.marca(ouro=f.perto([p for t, p in R if t.startswith(('bico', 'pata', 'cob1', 'pena1'))], m.V, .008)); m = m.t(0, .43, 0); b = f.barro(g, .0085, it=2).marca(globo=1); m = f.junta(m, b); return m, f.decima(m, 4200, angulo=60)


def _trofeu():
    from forma import RBox, u
    B, A = trofeu(True); R = redondos(B, ('haste',)) + redondos(A, ('',)); m = f.barro([p for _, p in R] + [u(RBox((0, .03, 0), (.30, .035, .22), .012), 0)], .0085, it=2); m.marca(ouro=f.perto([p for t, p in R if t.startswith(('ouro', 'haste', 'pena'))], m.V, .008), rubro=f.perto([p for t, p in R if t.startswith(('campo', 'crista'))], m.V, .008)); return m, f.decima(m, 3200, angulo=60)


ANC = {}
def vulto(tam=1024):
    from tinta import Tela, bronze, ouro
    import tinta as t, ver as w
    t0 = time.time(); diz = lambda s: print('  %s %.0f s' % (s, time.time() - t0), flush=True)
    def guarda(k, faz):  # (a clay takes minutes: kept beside, made again only when its file is taken away)
        a = os.path.join(DIR, 'barro-%s.pkl' % k)
        if not os.path.exists(a): r = faz(); pickle.dump(r, open(a, 'wb')); diz(k)
        return pickle.load(open(a, 'rb'))
    so = [q.split('=')[1] for q in sys.argv if q.startswith('--so=')]; FZ = {'quadriga-cavalo-a': lambda: _cav('canter', 3, .42, pescoco=.10, cabeca=-.15), 'quadriga-cavalo-b': lambda: _cav('empina', 6, -.22, ergue=20, pescoco=.16, cabeca=-.30), 'quadriga-carro': _carro, 'aguia-fora': _aguia, 'trofeu-fora': _trofeu, 'vitoria': _vitoria}
    olha = lambda k, r: w.argila(os.path.join(DIR, 'argila-%s.png' % k), r[0] if k != 'vitoria' else f.junta(r['corpo'][0], r['cabeca'][0], *[r['asa'][0].move(q) for q in r['asa'][2]]))
    if so: [olha(k, guarda(k, FZ[k])) for q in so for k in q.split(',')]; sys.exit()
    X = {k: guarda(k, q) for k, q in FZ.items()}; V_ = X.pop('vitoria')
    # (they stand high: no picture of their own — the form is in their points, each with the clay's own normal, and what a picture would tell, the
    # dark of the hollows and the metal, is the place of the point in one ramp: across, how open it lies; up, red enamel, bronze, gilding)
    f.bl(); from mathutils.bvhtree import BVHTree; from mathutils import Vector; from scipy.spatial import cKDTree
    PE = {'quadriga-cavalo-a': 2300, 'quadriga-cavalo-b': 2300, 'quadriga-carro': 2200, 'aguia-fora': 3600, 'trofeu-fora': 2700, 'estatua-vitoria-fora': 4600}; X['estatua-vitoria-fora'] = tuple(f.junta(V_['corpo'][i], V_['cabeca'][i], *[V_['asa'][i].move(q) for q in V_['asa'][2]]) for i in (0, 1)); g = np.random.default_rng(3); R_ = g.normal(size=(72, 3)); R_ /= np.linalg.norm(R_, axis=1)[:, None]
    def veste(V, F, alta, kt, na):
        d, i = kt.query(V, k=12); w = 1 / (d + 1e-4); N = (na[i] * w[..., None]).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); c /= np.maximum(np.linalg.norm(c, axis=1), 1e-12)[:, None] ** .5; M = np.zeros_like(V); [np.add.at(M, F[:, q], c) for q in range(3)]; N = N * .12 + M / np.maximum(np.linalg.norm(M, axis=1), 1e-12)[:, None]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; mk = lambda n: (alta.A[n][i] * w).sum(1) / w.sum(1) if n in alta.A else np.zeros(len(V)); bv = BVHTree.FromPolygons(V.tolist(), F.tolist()); e = np.ptp(V, 0).max(); ab = np.empty(len(V))
        for j, (p, n) in enumerate(zip(V, N)): r = R_[R_ @ n > .12]; o = Vector(p + n * .006 * e); q = [bv.ray_cast(o, Vector(x), .35 * e)[3] for x in r]; c = r @ n; ab[j] = sum(k * (1 if t is None else min(1, t / (.35 * e))) for k, t in zip(c, q)) / c.sum()
        y = np.clip(.5 + .5 * (.35 + .65 * mk('ouro')) * (1 - mk('rubro')) - .5 * mk('rubro'), 0, 1); return V, N, np.stack([(312 + np.clip(ab, 0, 1) * 700) / 1024, .1 + .8 * y], 1), F
    def pele(m, n):  # (one skin over all the pieces of a clay, its folds finer than a grain closed: over the clay itself the reduction keeps every feather's root and eats the horse's flank)
        V, F, _ = f.solda_lugar(m); o = f.para_bl(f.Malha(V, F)); d = o.modifiers.new('r', 'REMESH'); d.mode = 'VOXEL'; d.voxel_size = float(np.ptp(V, 0).max() / n); f._so_um(o); import bpy; bpy.ops.object.modifier_apply(modifier='r'); r = f.de_bl(o, False); f._fora(o); return f.Malha(r.V, r.F)
    tira_uv = lambda m: f.Malha(*f.solda_lugar(m)[:2]); asa = guarda('asa-leve', lambda: f.decima(tira_uv(V_['asa'][0]), 760, uv=False)); vit = f.junta(f.decima(tira_uv(V_['corpo'][1]), 2500, uv=False), f.decima(tira_uv(V_['cabeca'][1]), 560, uv=False), *[asa.move(q) for q in V_['asa'][2]])
    mod = {}
    for k, (a, b) in X.items():
        gd = os.path.join(DIR, 'leve-%s.pkl' % k)
        if os.path.exists(gd): mod[k] = pickle.load(open(gd, 'rb')); continue
        kt, na = cKDTree(a.V), a.normais(); mod[k] = []; q = vit if k.startswith('estatua') else f.decima(tira_uv(b) if k.endswith('carro') else pele(a, 190), PE[k], uv=False)
        for n in (PE[k], int(PE[k] * (.15 if k[:3] in ('agu', 'tro') else .20))): q = q if n == PE[k] else f.decima(q, n, uv=False); V, F, _ = f.solda_lugar(q); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; mod[k].append(veste(V, F, a, kt, na))
        pickle.dump(mod[k], open(gd, 'wb')); diz(k)
    x = np.clip((np.arange(724) + .5 - 12) / 700, 0, 1)[None, :, None]; y = np.clip(((1023.5 - np.arange(1024)) / 1024 - .1) / .8, 0, 1)[:, None, None]; cor = [lin(hexa(c)) for c in ('#6d2024', '#a0692c', '#e2ab4c')]; u = np.clip(y * 2, 0, 1); v = np.clip(y * 2 - 1, 0, 1); base = cor[0] * (1 - u) + cor[1] * (u - v) + cor[2] * v; t_ = np.clip((x - .18) / .62, 0, 1); t_ = t_ * t_ * (3 - 2 * t_)
    c = lin(hexa('#2b1b10')) * (1 - t_) + base * t_; c = c + (np.minimum(base * 1.35, 1) - c) * np.clip((x - .82) / .18, 0, 1) * .6; a = np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055) ; o = np.concatenate([np.broadcast_to(.45 + .55 * t_, (1024, 724, 1)), np.broadcast_to(.72 - .24 * t_ * np.clip(y * 2, 0, 1), (1024, 724, 1)), np.broadcast_to((y > .22) * 1.0, (1024, 724, 1))], 2)
    nm = np.zeros((1024, 724, 3)) + [0, 0, 1]; m3 = [np.broadcast_to(a, (1024, 724, 3)).astype(np.float32), nm.astype(np.float32), o.astype(np.float32)]
    for k, l in mod.items(): w.folha(os.path.join(DIR, 'ver-%s.png' % k), l[0], *[np.concatenate([np.zeros((1024, 300, 3), np.float32) + z, q], 1) for z, q in zip(([.5, .4, .3], [0, 0, 1], [1, .6, 0]), m3)], legenda='%s %s' % (k, [len(q[3]) for q in l]))
    diz('folhas'); return dict(mapa=m3, modelos=mod)


# ------------------------------ what repeats ------------------------------
def _marmore(F, s): of.pedra(F, s, .30)
def bloco():
    """The facing: courses of long blocks and of headers in turn, a sunk joint round each, the face dressed smooth."""
    F = Folha(3.2, 1.6, 320, 2, em_x=True, em_y=True, W=1024, H=512, seed=21); _marmore(F, 6); r = np.random.default_rng(4); X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py); cor = np.ones_like(F.z); alt = [(0, .56), (.56, .24), (.80, .56), (1.36, .24)]
    for j, (y0, h) in enumerate(alt):
        xs = np.array([(0, 1.06, 2.13), (.35, 1.42, 2.48), (.53, 1.60, 2.66), (.10, 1.16, 2.24)][j])
        for a, b in zip(xs, np.append(xs[1:], xs[0] + 3.2)): u = (X - a) % 3.2; L_ = b - a; d = np.minimum(np.minimum(u, L_ - u), np.minimum(Y - y0, y0 + h - Y)); m = (u < L_) & (Y >= y0) & (Y < y0 + h); F.z = np.where(m, np.interp(d, [0, .006, .014, .034, .044], [-.016, -.010, 0, 0, .006 if h > .3 else 0]), F.z).astype(np.float32); cor = np.where(m, 1 + r.uniform(-.085, .05), cor)
    F.c *= cor[..., None] * np.array([1.0, .99, .965]); fu = F.fundos(.012); F.c *= (1 - .50 * fu)[..., None]; F.gasta(k_po=.45, k_qu=.2); F.r = np.clip(F.r + .10, 0, 1); return dict(mapa=F.assa())


def liso():
    F = Folha(1.6, 1.6, 320, 2, em_x=True, em_y=True, W=512, H=512, seed=23); of.pedra(F, 4, .26); F.z = F.z * .25 + ruido(F.ny, F.nx, 5, 3, 5) * .0004; F.gasta(k_po=.3, k_qu=.1); F.r = np.clip(F.r + .04, 0, 1); return dict(mapa=F.assa())


def telha():
    d = gf.telha(); a, n, o = d['mapa']; d['mapa'] = (np.clip(a * np.array([1.02, 1.04, 1.0]), 0, 1).astype(np.float32), n, o); return d


def escama():
    """The dome's plates: gilt bronze leaves laid one over another in rows, the green of the rain in their joints (1.6 m, eight to a row)."""
    F = Folha(1.6, 1.6, 320, 2, em_x=True, em_y=True, W=512, H=512, seed=41, cor='#a8782e', asp=.42); F.m[:] = 1.; X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py); n, a, b = 8, .20, .20; r = np.random.default_rng(12); alt = np.full(F.z.shape, -1., np.float32); tom = np.ones_like(F.z)
    for j in range(8, -3, -1):  # (from the top down: each row laid under the one above it — its tips over the row below)
        for i in range(-1, n + 1):
            cx, y1 = (i + .5 * (j % 2) + .5) * a, (j + 1) * b + .13; u = np.abs(X - cx) / (a * .5); t = (y1 - Y) / .34; w = np.where(t < .55, 1., np.sqrt(np.clip(1 - ((t - .55) / .45) ** 2, 0, 1))); m = (u < w) & (t > 0) & (t < 1); bo = np.minimum((w - u) * a * .5, (1 - t) * .34); h = .010 + .030 * t + np.interp(bo, [0, .006, .014, .022], [-.012, .0, .002, -.002]) + .006 * np.exp(-(u / .09) ** 2) * (t < .93); q = m & (h > alt); k = r.uniform(.86, 1.10); alt = np.where(q, h, alt); tom = np.where(q, k, tom)
    F.z = np.maximum(alt, 0).astype(np.float32); F.c *= (tom * (1 + ruido(F.ny, F.nx, 60, 42, 4) * .18))[..., None]; fu = F.fundos(.016); F.c *= (1 - .55 * fu)[..., None]; qu = F.quinas(.006) * .5; F.c = F.c + (np.minimum(F.c * 1.6, 1) - F.c) * qu[..., None]; ve = np.clip(fu * 1.3 - .55 + ruido(F.ny, F.nx, 40, 43, 3) * .25, 0, .45); F.pinta(ve, '#5d7f69', .6); F.r = np.clip(F.r + fu * .3, 0, 1); return dict(mapa=F.assa())


FAZ = dict(escama=escama, faixas=faixas, timpano=timpano, placas=placas, porta=porta, vulto=vulto, bloco=bloco, liso=liso, telha=telha)


LEVE = {'painel-armas-fora': (1800, 380), 'painel-lumes-fora': (1600, 340), 'capitel-pilastra-fora': (1100, 200), 'timpano-fora': (4400, 1200), 'porta-folha': (2700, 560), 'clipeo-fora': (700, 200), 'palmeta-fora': (420, 68), 'carranca-fora': (600, 170)}  # (what the whole front can afford of each, near and far: 160 thousand triangles)
magra = lambda n, l: [longe(l[0], q) for q in LEVE[n]] if n in LEVE else l


def faces(l):
    """Where the reduction folds a feather thinner than its step, a triangle looks against its points' normals: it gets points of its own, its own normal (L-2572)."""
    V, N, U, F = [np.asarray(q) for q in l]; c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); mal = np.flatnonzero((c * N[F].sum(1)).sum(1) <= 0)
    if not len(mal): return l
    q = F[mal].reshape(-1); n = np.repeat(c[mal] / np.maximum(np.linalg.norm(c[mal], axis=1), 1e-12)[:, None], 3, 0); F = F.copy(); F[mal] = len(V) + np.arange(len(q)).reshape(-1, 3); return np.concatenate([V, V[q]]), np.concatenate([N, n]), np.concatenate([U, U[q]]), F


def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ if os.path.exists(os.path.join(DIR, k + '.pkl'))}; A = np.zeros((H, W, 3), np.float32) + .5; N = np.zeros((H, W, 3), np.float32) + [0, 0, 1]; O = np.zeros((H, W, 3), np.float32) + [1, .6, 0]
    if 'faixas' in d: P.tex('romano-faixa', *leves(*d['faixas']['mapa'], .6, 1.4), heroi=True, q=dict(a=68, n=46, o=34)); P.d['trims'].update(d['faixas']['trims'])
    for k in ('timpano', 'placas'):
        for n, m in d.get(k, {}).get('mapas', {}).items(): x, y, w, h = LUG[n]; g = np.s_[y:y + h, x:x + w]; A[g], N[g], O[g] = m
        for n, l in d.get(k, {}).get('modelos', {}).items(): P.modelo(n, 'romano-fora', magra(n, l))
    P.tex('romano-fora', *leves(A, N, O), heroi=True, q=dict(a=68, n=44, o=32))
    for n, q, t in (('bloco', dict(a=68, n=44, o=30), (3.2, 1.6)), ('liso', dict(a=68, n=40, o=30), (1.6, 1.6)), ('telha', dict(a=66, n=46, o=34), (1.68, 1.65)), ('escama', dict(a=66, n=44, o=34), (1.6, 1.6))):
        if n in d: P.tex('romano-' + n, *leves(*d[n]['mapa']), q=q); P.tile(n + '-fora', 'romano-' + n, t)
    g = [np.zeros((1024, 1024, 3), np.float32) + c for c in ([.5, .4, .3], [0, 0, 1], [1, .6, 0])]
    for k, x0, x1 in (('porta', 0, 292), ('vulto', 300, 1024)):
        if k in d:
            for a, b in zip(g, d[k]['mapa']): a[:, x0:x1] = b
            for n, l in d[k]['modelos'].items(): P.modelo(n, 'romano-guarda', [faces(q) for q in magra(n, l)])
    P.tex('romano-guarda', *leves(*g, .9, 1.6), heroi=True, q=dict(a=64, n=44, o=32))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); troca = [n for a in sys.argv if a.startswith('--troca=') for n in a[8:].split(',')]; leva = '--grava' in sys.argv or '--pesa' in sys.argv or troca  # (--troca=a,b: only these models into the pack that is there)
    for nome in args or ([] if leva else list(FAZ)):
        t = time.time(); d = FAZ[nome](); pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb')); print('%s: %.0f s' % (nome, time.time() - t), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True)
        for k, v in ([(nome, d['mapa'])] if 'mapa' in d else list(d.get('mapas', {}).items())): ver(v, os.path.join(DIR, k + '.png'))
    if troca: P = Pacote('romano'); monta(P); P.d = {k: {n: v for n, v in x.items() if k == 'modelos' and n in troca} for k, x in P.d.items()}; assert len(P.d['modelos']) == len(troca), 'falta uma peça'; P.troca('-3')
    elif leva: P = Pacote('romano'); monta(P); P.grava(sufixo='-3', pasta=None if '--grava' in sys.argv else DIR)
