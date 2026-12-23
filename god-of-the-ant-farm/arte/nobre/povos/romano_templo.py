# romano_templo: what the Roman great temple wears that the palace does not (planos/vitrine.md §9; D-1291): the pediment with the she-wolf
# before the wreath, between two dressed women and the two rivers reclining; the frieze of the rite — garlands from candelabra to the skulls
# of oxen, over each a vessel —; the wall of niches of the precinct; the deep moulding of the podium; the two processions beside the flight
# (the altar and the bull; the ram and the boar); the gilt wreath with its ribbons; the tiles of bronze.
#   VENV/bin/python arte/nobre/povos/romano_templo.py [what …] [--pesa | --grava]
# what: faixas timpano ritos coroa telha (all of them by default), as romano_fora.py: kept in $NOBRE_RASCUNHO/templo; --grava writes js/nobre-romano-5.js.
import math, os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import romano_fora as rf
from romano_fora import gf, f, fg, mo, nd, np, Folha, Pacote, ruido, lin, hexa, ver, mapas, pano_, recorte, longe, leves, tempfile, Oficina, M, fita, fundo, fim, our, OURO, ASP, MARM
import relevo as rl, cortejo as co
from romano_plano import bucranio, talha

DIR = os.path.join(os.environ.get('NOBRE_RASCUNHO') or os.path.join(tempfile.gettempdir(), 'nobre-romano'), 'templo')
VERDE, RUBRO, L = '#35604f', '#9a4038', 3.2   # (the temple's ground is serpentine: the palace's is porphyry)
of = Oficina('romano', pedra=MARM, veio='#a89f97', nuvem='#dccfb8', fundo=VERDE, ouro=OURO, aspero=ASP, volta=L)
_cara0 = co._cara; co._cara = lambda g, T: dict(_cara0(g, T), corado=('#e0bd9c', .25))  # (no rouge in the open air: only the turn of the cheek)
ouro_ = (OURO, 1, ASP, 1); RASC = bool(os.environ.get('RASCUNHO'))  # (a draft: half the samples, no meshes, only to look)
PANOS = dict(co.TINTAS, ouro=OURO, aspero=ASP, panos=dict(marfim=('#f1ecdf', .55), rubro=('#a8513c', .72), mar=('#6f8f94', .62), ocre=('#d2a75e', .66), rosa=('#cf9d84', .62), verde=('#8b9d78', .62)))


def _tira(h, seed, linhas): F = Folha(L, h, linhas / h, 1 if RASC else 2, seed=seed, W=1024, H=linhas); return talha(of.pedra(F, seed, .22))


# ------------------------------ the running lengths (3.2 m) ------------------------------
def candelabro(F, x, y0, h, base=.012):
    """A candelabrum of the rite, drawn turned on the lathe: three feet, a knop, a cup of leaves, the bowl, the flame."""
    P = [(0, .115), (.03, .120), (.045, .060), (.10, .030), (.15, .055), (.19, .062), (.225, .030), (.25, .020), (.42, .017), (.455, .036), (.49, .046), (.52, .024), (.545, .020), (.64, .019), (.67, .040), (.70, .085), (.735, .120), (.755, .125), (.765, .110)]
    q = F.mascara(lambda c, p: c.drawPath(mo.via([(x - w * h, y0 + t * h) for t, w in P] + [(x + w * h, y0 + t * h) for t, w in P[::-1]], True), p)); F.poe(q, .040, 'redondo', .030, 'sobre', F.z * .4 + base); F.c += (F.nua - F.c) * q[..., None]
    our(F, F.mascara(lambda c, p: [mo.ret(c, p, x - w * h, y0 + a * h, x + w * h, y0 + (a + .022) * h) for a, w in ((.178, .070), (.480, .054), (.740, .130), (.030, .125))]), .010, .006)
    q = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.poe(mo.bez((0, 0), (.09 * s, .02), (-.03 * s, .10), (.03 * s, .19 + .05 * (s == 0)), 14), x + s * .045 * h, y0 + .755 * h, 0, h), [.05 * h, .085 * h, .05 * h, .004], (0, 0)), p) for s in (-1, 0, 1)]); our(F, q, .030, .02)


def vaso(F, tipo, x, y, e):
    """A thing of the rite over a garland: a jug, a bowl from above, an incense box, a sprinkler and a ladle crossed."""
    if tipo == 'jarro':
        B = fg.Barro(); B.elip((0, .22, 0), (.17, .19, .15), 0, .05, 'v'); B.cap((0, .02, 0), (0, .07, 0), .09, .055, .02, 'v'); B.cap((0, .38, 0), (0, .52, 0), .070, .055, .03, 'v'); B.cap((-.03, .57, 0), (.10, .60, 0), .065, .035, .02, 'o', .9); B.fio([(-.05, .55, .02), (-.20, .58, .02), (-.24, .42, .02), (-.15, .29, .02)], .020, .01, 'o'); B.anel((0, .37, 0), .072, .016, .01, 'o', 1.); [B.tira((s * .05, .16, .14), (.014, .11, .03), s * .1, .02) for s in (-2, -1, 0, 1, 2)]
        fg.Cena(F, F.nua).por(fg.molda(B, F.px * e * .86), x, y - .32 * e, e * .86, .034, .006, {'o': ouro_, '*': (MARM, .3, .5)})
    if tipo == 'patera':
        for R, a in ((.27, .016), (.215, -.008), (.075, .020)): q = F.mascara(lambda c, p: mo.disco(c, p, x, y, R * e)); F.poe(q, a, 'redondo', .012, 'soma'); F.c += (F.nua - F.c) * q[..., None]
        for par in (0, 1): q = M(F, mo.roseta, x, y, .20 * e, 12, .13, par); F.poe(q, .008, 'folha', .012, 'soma')
        our(F, F.mascara(lambda c, p: mo.disco(c, p, x, y, .062 * e)), .012, .01); d = F.mascara(lambda c, p: mo.disco(c, p, x, y, .272 * e)) - F.mascara(lambda c, p: mo.disco(c, p, x, y, .240 * e)); our(F, d)
    if tipo == 'arca':
        q = M(F, mo.ret, x - .24 * e, y - .20 * e, x + .24 * e, y + .13 * e); F.poe(q, .030, 'redondo', .008, 'max'); F.c += (F.nua - F.c) * q[..., None]; q = F.mascara(lambda c, p: c.drawPath(mo.via([(x - .28 * e, y + .13 * e), (x + .28 * e, y + .13 * e), (x + .20 * e, y + .27 * e), (x - .20 * e, y + .27 * e)], True), p)); F.poe(q, .036, 'redondo', .02, 'max'); F.c += (F.nua - F.c) * q[..., None]
        our(F, F.mascara(lambda c, p: [mo.ret(c, p, x - .28 * e, y + .115 * e, x + .28 * e, y + .150 * e), mo.disco(c, p, x, y - .03 * e, .06 * e)] + [mo.disco(c, p, x + s * .19 * e, y - .235 * e, .042 * e) for s in (-1, 1)]), .012, .006)
    if tipo == 'ramos':
        for s in (-1, 1):
            u = np.array([s * math.sin(.75), math.cos(.75)]); a, b = np.array([x, y]) - u * .30 * e, np.array([x, y]) + u * .18 * e; q = fita(F, np.array([a, b]), .040 * e); F.poe(q, .022, 'redondo', .010, 'soma'); our(F, q)
            if s > 0:
                for k in range(-3, 4): g = math.atan2(u[1], u[0]) + k * .16; q = fita(F, np.array([b, b + .20 * e * np.array([math.cos(g), math.sin(g)])]), [.030 * e, .045 * e, .006 * e], (0, 0)); F.poe(q, .016 + .002 * (k % 2), 'folha', .010, 'max'); F.c += (F.nua - F.c) * q[..., None]
            else: q = F.mascara(lambda c, p: mo.disco(c, p, *(b + u * .05 * e), .095 * e)); F.poe(q, .034, 'redondo', .03, 'max'); F.c += (F.nua - F.c) * q[..., None]; our(F, F.mascara(lambda c, p: mo.disco(c, p, *(b + u * .05 * e), .030 * e)), .006, .005)


def friso(ppm, h=.62):
    """The rite: garlands hung from candelabra to skulls of oxen, ribbons at every knot; over each swag one of the things of the altar."""
    F = _tira(h, 3, round(ppm * h)); F.perfil([(0, .026), (.020, .026), (.034, 0), (h - .034, 0), (h - .020, .026), (h, .026)]); F.nua = F.c.copy(); fundo(F, F.faixa(.030, h - .030), VERDE, .95); u = L / 4; y0 = h - .150
    for i in range(4):
        x0, x1 = i * u + .075, (i + 1) * u - .075; r = np.random.default_rng(5 + i)
        for dy, dz, w, k in ((-.022, 0, .125, 3), (.030, .006, .120, 7), (.002, .018, .150, 5)):
            for par, a, cor in ((0, .022, '#cfd0ae'), (1, .034, None), (2, .042, '#c9964a' if i % 2 else '#b4574a')):
                q = F.mascara(lambda c, p: mo.guirlanda(c, p, x0, x1, y0 + dy, .235, w, par, np.random.default_rng(k + i))); F.poe(q, a + dz, 'folha' if par < 2 else 'redondo', .014, 'max'); F.c += (F.nua - F.c) * (q * .95)[..., None]; cor and F.pinta(q, cor, .62 if par == 2 else .35, .55, 0)
        vaso(F, ('jarro', 'patera', 'ramos', 'arca')[i], (x0 + x1) / 2, y0 - .012, .40)
    q = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.curva([(i * u + s * .03, y0 + .02), (i * u + s * .085, y0 - .10), (i * u + s * .055, y0 - .21), (i * u + s * .105, y0 - .33)], 14), [.016, .026, .020, .034], (0, 0)), p) for i in range(5) for s in (-1, 1)]); F.poe(q, .022, 'cordao', .008, 'max'); F.pinta(q, RUBRO, .85, .6, 0)
    for i in range(4): (candelabro(F, i * u, .040, .53) if i % 2 == 0 else bucranio(F, i * u, h - .135, .375, .016))
    if True:  # (the one that stands on the seam, said again at the far end)
        n = int(.20 * F.px); 
    F.z *= 1.35; F.pinta(F.fundos(.012) * F.faixa(.032, h - .032), '#142a22', .55); return fim(F, .30)


def muro(ppm, h=.72):
    """The precinct's wall: niches under a shell, between little fluted pilasters."""
    F = _tira(h, 4, round(ppm * h)); F.perfil([(0, .05), (.055, .05), (.065, .042), (.080, .030), (h - .075, .030), (h - .070, .042), (h - .035, .055), (h, .055)]); F.nua = F.c.copy(); n = 4; u = L / n; X = (np.arange(F.nx) + .5)[None] / F.px; Y = (F.ny - np.arange(F.ny) - .5)[:, None] / F.py; w = .215; y0, y1 = .110, .400
    for i in range(n):
        cx = (i + .5) * u; arco = lambda c, p, g: c.drawPath(mo.via([(cx - g, y0 - (g - w)), (cx + g, y0 - (g - w))] + [(cx + g * math.cos(t), y1 + g * math.sin(t)) for t in np.linspace(0, math.pi, 40)], True), p)
        q = F.mascara(lambda c, p: arco(c, p, w + .040)); F.poe(q, .022, 'redondo', .012, 'soma'); q = F.mascara(lambda c, p: arco(c, p, w + .020)); our(F, q, -.004, .004); q = F.mascara(lambda c, p: arco(c, p, w)); m = q > .5; dx = np.clip((X - cx) / w, -1, 1); F.z = np.where(m, -.075 * np.sqrt(np.maximum(1 - dx * dx, 0)) + .004, F.z).astype(np.float32); F.c = np.where(m[..., None], F.nua, F.c); F.m = np.where(m, 0, F.m); fundo(F, q, VERDE, .80, .45)
        # (the shell of its head, rayed from the spring of the arch)
        d = np.hypot(X - cx, Y - y1) / w; a = np.arctan2(Y - y1, X - cx); con = (d < .97) & (Y > y1 - .004); g = np.abs(np.sin(a * 5.5)) ** .7; F.z = np.where(con, F.z + (.020 * g + .010) * np.clip((1 - d) * 6, 0, 1) * np.clip(d * 3, .25, 1), F.z); F.c = np.where(con[..., None], F.nua, F.c); our(F, F.mascara(lambda c, p: mo.disco(c, p, cx, y1 + .012, .026)), .020, .015)
        # (what stands in it: a vase of bronze gilt, or a branch of laurel in a tripod)
        B = fg.Barro(); B.cap((0, .01, 0), (0, .04, 0), .10, .05, .02, 'v'); B.elip((0, .22, 0), (.13, .15, .12), 0, .04, 'v'); B.cap((0, .34, 0), (0, .44, 0), .055, .050, .03, 'v'); B.cap((-.05, .47, 0), (.05, .47, 0), .030, .030, .02, 'v', .9); [B.fio([(s * .05, .43, .02), (s * .17, .42, .02), (s * .17, .30, .02), (s * .11, .24, .02)], .016, .01, 'v') for s in (-1, 1)]
        fg.Cena(F, F.nua).por(fg.molda(B, F.px * .60), cx, y0 + .030, .60, .050, .010, {'*': ouro_ if i % 2 == 0 else (MARM, .5, .5)})
        for s in (0,):  # (the little pilaster between two)
            xp = i * u; q = F.mascara(lambda c, p: mo.ret(c, p, xp - .060, .080, xp + .060, h - .075)); F.poe(q, .022, 'reto', modo='soma'); [F.cava(F.mascara(lambda c, p: mo.ret(c, p, xp + k * .032 - .010, .150, xp + k * .032 + .010, h - .185)), .010, 'redondo', .009) for k in (-1, 0, 1)]; q = F.mascara(lambda c, p: [mo.ret(c, p, xp - .072, .080, xp + .072, .125), mo.ret(c, p, xp - .074, h - .098, xp + .074, h - .075)]); F.poe(q, .012, 'redondo', .010, 'soma')
            for par in (0, 1): q = F.mascara(lambda c, p: [mo.palmeta(c, p, xp, h - .170, .075, 7, 0, 2.0, .9, .22, par)]); F.poe(q, .010, 'redondo', .008, 'soma')
    our(F, F.faixa(h - .030, h - .018)); F.z *= 1.15; F.pinta(F.fundos(.014) * F.faixa(.09, h - .08), '#1d2a24', .30); return fim(F, .45)


def base(ppm, h=.26):
    """The podium's own crown and foot: a swelling of acanthus and lotus over a bound torus."""
    F = _tira(h, 6, round(ppm * h)); y = (F.ny - .5 - np.arange(F.ny)) / F.py; F.z += np.interp(y, [0, .012, .013, .095, .096, .110, .130, .205, .228, .230, h], [.004, .004, 0, 0, .012, .012, .014, .052, .064, .074, .074]).astype(np.float32)[:, None]; F.z += (np.sqrt(np.clip(1 - ((y - .054) / .041) ** 2, 0, 1)) * .036).astype(np.float32)[:, None]; g, r = of.grinalda(F, .054, .070, 4, None, .034, .010, .026); our(F, r)
    n = 12; u = L / n
    for par in (0, 1): q = F.mascara(lambda c, p: [mo.acanto(c, p, i * u, .112, .118, 0, parte=par, larg=.62, lob=4, dedos=3) for i in range(n + 1)]); F.poe(q, .016 + .006 * par, 'folha', .010, 'soma')
    for par in (0, 1, 2): q = F.mascara(lambda c, p: [mo.palmeta(c, p, (i + .5) * u, .120, .100, 7, 0, 2.0, .9, .22, par) for i in range(n)]); F.poe(q, .012 + .003 * par, 'redondo', .008, 'soma'); par == 2 and our(F, q)
    return fim(F, .55)


def faixas():
    P = Pacote('romano'); t = of.empilha([('friso-templo', .62, friso), ('muro-templo', .72, muro), ('base-templo', .26, base)], 512, L, 'romano-rito', P); return dict(mapa=t, trims=P.d['trims'])


# ------------------------------ the beasts, in clay ------------------------------
def cinta(B, P, larg, r=.011):
    """The cloth of the rite over a beast's loins: flat, close to the body, in the finest steps; P: (x, y, z) from the back to the belly."""
    Q = mo.curva([(q[1], q[2]) for q in P], 8); X = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(P)), [q[0] for q in P])
    for i in range(11): v = i / 10 - .5; B.fio([(x + v * larg, q[0], q[1] - .010 * abs(v) + .006 * (i % 2)) for x, q in zip(X, Q)], [larg / 10 * .95 + r * .3] * len(Q), .006, 'faixa', .55)


def pernas(B, L, r, casco=.062):
    """Legs, each a line of joints (from the trunk down) and its depth: the thick root, the knee, the cannon, the hoof."""
    for P, z in L:
        n = len(P) - 1; R = np.interp(np.linspace(0, 1, n + 1), [0, .30, .62, 1], [r * 2.3, r * 1.35, r * .82, r * .78])
        for i in range(n): B.cap((*P[i], z * (.7 if i == 0 else 1)), (*P[i + 1], z), R[i], R[i + 1], .05 if i == 0 else .02, 'corpo')
        for q in P[2:-1]: B.elip((*q, z + r * .15), (r * 1.02, r * 1.10, r * .95), 0, .02, 'corpo')
        a = P[-1]; B.cap((a[0] + .005, a[1] - .015, z), (a[0] + .035, a[1] - .060, z), casco * .92, casco * 1.12, .006, 'casco')


def touro():
    """The bull that goes to the altar, white, at a walk: the hump, the dewlap, the curls between its horns; the band over its back, the woollen fillets."""
    B = fg.Barro(); g = np.random.default_rng(5); pernas(B, [([(.44, .92), (.52, .62), (.62, .38), (.60, .13)], -.13), ([(-.66, .92), (-.52, .62), (-.60, .40), (-.50, .13)], -.13), ([(.46, .92), (.44, .62), (.40, .37), (.32, .13)], .13), ([(-.68, .95), (-.66, .64), (-.84, .42), (-.86, .13)], .14)], .070, .066)
    B.elip((-.10, 1.00, 0), (.66, .285, .25), .02, .06, 'corpo'); B.elip((.42, 1.00, 0), (.36, .345, .27), -.1, .10, 'corpo'); B.elip((-.64, 1.03, 0), (.33, .30, .245), .1, .09, 'corpo'); B.elip((.36, 1.27, 0), (.30, .13, .15), -.12, .10, 'corpo'); B.cap((.56, 1.12, 0), (.98, 1.25, 0), .285, .185, .09, 'corpo'); B.elip((-.42, 1.27, 0), (.36, .055, .10), .04, .06, 'corpo')
    B.fio([(1.06, 1.05, 0), (.96, .88, 0), (.84, .74, 0), (.68, .68, 0)], [.070, .095, .095, .05], .06, 'corpo', .5); B.elip((.40, .98, .20), (.17, .26, .09), -.25, .06, 'corpo'); B.elip((-.62, 1.00, .19), (.22, .25, .09), .2, .06, 'corpo'); B.elip((.05, .77, .10), (.34, .09, .12), .03, .06, 'corpo')
    for i in range(5): B.fio([(.74 + i * .055, 1.36 - i * .012, .12), (.80 + i * .050, 1.16 - i * .02, .24 - i * .012), (.82 + i * .040, .94 - i * .02, .17)], [.004, .010, .004], .035, 'corpo', .4)
    for i in range(4): B.tira((.06 - i * .075, .99, .262 - .004 * i), (.010, .17, .018), .12, .030)
    c = (1.07, 1.29); f_ = -.98; u = np.array([math.cos(f_), math.sin(f_)]); w = np.array([-u[1], u[0]]); at = lambda s, t, z=0.: (*(np.array(c) + u * s + w * t), z)
    B.elip(at(.02, .0), (.165, .135, .125), f_, .05, 'corpo'); B.cap(at(.10, .0), at(.33, .012), .118, .082, .05, 'corpo'); B.elip(at(.385, .012), (.075, .090, .085), f_, .03, 'focinho'); B.elip(at(.415, .055, .065), (.020, .015, .015), f_, .006, 'olho'); B.tira(at(.395, -.055, .055), (.060, .006, .02), f_ - .1, .006); B.elip(at(.18, -.085, .03), (.13, .055, .06), f_, .04, 'corpo')
    B.cap(at(.055, .060, .100), at(.135, .055, .095), .026, .020, .02, 'corpo'); B.elip(at(.095, .025, .108), (.030, .021, .020), f_ + .15, .004, 'olho'); B.fio([(c[0] - .07, c[1] + .02, .11), (c[0] - .17, c[1] - .01, .17), (c[0] - .24, c[1] - .07, .16)], [.026, .046, .006], .015, 'corpo', .5)
    for z, dx in ((-.10, .05), (.11, .0)): B.fio([(c[0] - .015 + dx, c[1] + .105, z * .7), (c[0] + .01 + dx, c[1] + .20, z * 1.5), (c[0] + .09 + dx, c[1] + .285, z * 1.7), (c[0] + .19 + dx, c[1] + .335, z * 1.3)], [.048, .042, .030, .004], .012, 'chifre')
    for i in range(16): a = g.uniform(0, 6.28); q = np.array(c) + np.array([.035, .085]) + g.uniform(-1, 1, 2) * [.075, .055]; B.fio([(*q, .105), (q[0] + .030 * math.cos(a), q[1] + .030 * math.sin(a), .125), (q[0] + .035 * math.cos(a + 1.2), q[1] + .035 * math.sin(a + 1.2), .115)], [.012, .015, .004], .004, 'cacho')
    B.fio([(-.93, 1.16, 0), (-1.02, 1.10, .02), (-1.05, .92, .03), (-1.03, .72, .03)], [.040, .030, .022, .020], .02, 'corpo')
    for i in range(6): B.fio([(-1.03, .74, .03), (-1.05 + (i - 2.5) * .020, .62, .05), (-1.03 + (i - 2.5) * .032, .46, .03)], [.016, .024, .003], .006, 'cacho')
    # (the band of the rite: a cloth over its loins with a gilt hem, and fillets of wool that hang from its horns)
    cinta(B, [(-.17, 1.285, .03), (-.17, 1.21, .19), (-.17, 1.00, .262), (-.17, .765, .20)], .27); B.fio([(-.315, .755, .19), (-.17, .735, .23), (-.02, .755, .19)], .020, .004, 'barra'); [B.cap((-.30 + i * .052, .735, .205), (-.30 + i * .052, .675, .20), .013, .017, .003, 'barra') for i in range(6)]
    B.fio([(c[0] - .04, c[1] + .11, .13), (c[0] + .05, c[1] + .06, .15), (c[0] + .125, c[1] + .02, .11)], .017, .004, 'barra'); return B


def carneiro():
    """The ram: his fleece in curls laid row on row, the ribbed horn coiled about the ear."""
    B = fg.Barro(); g = np.random.default_rng(6); pernas(B, [([(.36, .62), (.42, .40), (.46, .26), (.42, .11)], -.09), ([(-.44, .62), (-.36, .42), (-.42, .27), (-.34, .11)], -.09), ([(.36, .62), (.34, .40), (.32, .26), (.25, .11)], .09), ([(-.46, .62), (-.45, .42), (-.55, .28), (-.56, .11)], .09)], .044, .042)
    B.elip((-.05, .70, 0), (.54, .225, .20), .02, .05, 'la'); B.elip((.32, .72, 0), (.25, .245, .20), 0, .06, 'la'); B.cap((.40, .80, 0), (.62, 1.00, 0), .185, .125, .06, 'la'); B.elip((-.58, .66, 0), (.09, .15, .08), .2, .04, 'la')
    for j in range(13):
        for i in range(20):
            x = -.665 + i * .066 + .033 * (j % 2); y = .475 + j * .052; q_ = [((x + .05) / .575) ** 2 + ((y - .70) / .245) ** 2, ((x - .32) / .27) ** 2 + ((y - .72) / .262) ** 2, ((x + .58) / .11) ** 2 + ((y - .66) / .165) ** 2] + [np.hypot(x - .40 - t * .19, y - .80 - t * .17) ** 2 / (.190 - t * .045) ** 2 for t in (0, .33, .66, 1)]; k = min(q_)
            if k > .99: continue
            z = (.205 if q_.index(k) < 3 else .175) * math.sqrt(1 - k) + .010; a = g.uniform(0, 6.28); B.anel((x + g.uniform(-.006, .006), y, z), .019, .0125, .008, 'la'); B.elip((x + .010 * math.cos(a), y + .010 * math.sin(a), z + .004), (.012, .012, .012), 0, .008, 'la')
    c = np.array([.70, 1.06]); f_ = -.62; u = np.array([math.cos(f_), math.sin(f_)]); w = np.array([-u[1], u[0]]); at = lambda s, t, z=0.: (*(c + u * s + w * t), z)
    B.elip(at(.0, .0), (.105, .090, .080), f_, .03, 'corpo'); B.cap(at(.05, .012), at(.20, -.008), .076, .046, .03, 'corpo'); B.elip(at(.095, .038), (.09, .040, .040), f_ - .1, .02, 'corpo'); B.elip(at(.222, -.004, .032), (.010, .007, .01), f_, .003, 'olho'); B.tira(at(.200, -.030, .03), (.030, .004, .012), f_, .004); B.elip(at(.060, .028, .068), (.016, .012, .012), f_, .003, 'olho'); B.fio([at(-.02, -.02, .08), at(-.01, -.09, .13), at(.0, -.15, .12)], [.018, .028, .004], .008, 'corpo', .5)
    e_ = mo.espiral(c[0] - .045, c[1] + .005, .135, .030, 1.35, 1.32)[::3]; n = len(e_); B.fio([(*q, .10 + .05 * i / n) for i, q in enumerate(e_)], list(np.interp(np.linspace(0, 1, n), [0, .7, 1], [.052, .036, .006])), .006, 'chifre')
    for i in range(2, n - 2, 2): q = e_[i]; a = math.atan2(*(e_[i + 1] - e_[i - 1])[::-1]); B.tira((*q, .145 + .05 * i / n), (.006, .050, .030), a, .006)
    cinta(B, [(-.20, .935, .03), (-.20, .86, .16), (-.20, .70, .232), (-.20, .505, .15)], .20, .008); B.fio([(-.31, .505, .13), (-.20, .490, .17), (-.09, .505, .13)], .015, .004, 'barra'); return B


def javali():
    """The boar: the wedge of his body, the crest of bristles, the tusk."""
    B = fg.Barro(); g = np.random.default_rng(7); pernas(B, [([(.34, .58), (.42, .36), (.45, .24), (.41, .10)], -.09), ([(-.46, .56), (-.36, .36), (-.42, .24), (-.34, .10)], -.09), ([(.34, .58), (.32, .36), (.29, .24), (.22, .10)], .10), ([(-.48, .56), (-.48, .37), (-.57, .25), (-.58, .10)], .10)], .046, .040)
    B.elip((-.08, .65, 0), (.54, .215, .19), .06, .05, 'corpo'); B.elip((.28, .70, 0), (.30, .255, .20), .05, .08, 'corpo'); B.elip((-.48, .62, 0), (.22, .205, .18), 0, .07, 'corpo'); B.cap((.46, .70, 0), (.70, .66, 0), .205, .135, .07, 'corpo'); B.cap((.70, .66, 0), (.98, .54, 0), .115, .062, .05, 'corpo'); B.elip((1.02, .525, 0), (.030, .060, .055), .1, .008, 'focinho'); B.elip((1.040, .540, .025), (.008, .012, .010), 0, .003, 'olho')
    B.tira((.90, .525, .062), (.085, .005, .02), -.42, .006); B.elip((.725, .725, .100), (.016, .013, .012), -.4, .003, 'olho'); B.cap((.69, .755, .085), (.765, .735, .080), .015, .010, .010, 'corpo'); B.fio([(.905, .505, .066), (.930, .545, .085), (.920, .600, .080)], [.016, .013, .002], .004, 'dente'); B.fio([(.60, .80, .11), (.56, .90, .14), (.50, .955, .12)], [.050, .046, .003], .010, 'corpo', .5)
    for i in range(34): x = .56 - i * .030; y = .885 - .10 * ((x - .28) / .75) ** 2 + .012 * math.sin(i * 1.7); B.fio([(x, y - .03, .02 + .02 * (i % 2)), (x - .030, y + .045, .03), (x - .080, y + .085 - .02 * (i > 22), .01)], [.016, .016, .002], .004, 'cacho')
    for i in range(46): x, y = .50 - .055 * (i % 12) - .02 * (i // 12), .82 - .055 * (i // 12); B.fio([(x, y, .150), (x - .030, y - .012, .176), (x - .075, y - .040, .150)], [.005, .009, .002], .008, 'corpo')
    B.fio([(-.66, .72, 0), (-.74, .74, .02), (-.77, .67, .03), (-.73, .63, .03), (-.75, .52, .03)], [.020, .016, .014, .012, .016], .01, 'corpo'); cinta(B, [(-.15, .885, .03), (-.15, .80, .16), (-.15, .65, .205), (-.15, .475, .15)], .20, .008); B.fio([(-.26, .465, .13), (-.15, .450, .17), (-.04, .465, .13)], .015, .004, 'barra'); return B


def loba():
    """The she-wolf, on her four feet, her head turned low to who comes: the lean body, the ruff in rows of locks, the crest down her back, the full tail."""
    B = fg.felino('anda', 'grifo', desenhada=True, gordo=.80, borla=False, cauda=2, pescoco=-.62); B.p = [q for q in B.p if not (q[0] == 'cap' and min(q[1][0], q[2][0]) < -.71 and max(q[3], q[4]) < .043 and min(q[1][1], q[2][1]) > .45)]; n = len(B.p); g = np.random.default_rng(9); c = np.array(B.pontos['cab'][:2]); h = -.16; u = np.array([math.cos(h), math.sin(h)]); w = np.array([-u[1], u[0]]); K = 1.36
    at = lambda s, t, z=0.: (*(c + (u * s + w * t) * K), z); r = lambda *q: tuple(v * K for v in q)
    B.elip(at(-.005, .008), r(.092, .076, .075), h, .035, 'corpo'); B.elip(at(.055, -.022, .025), r(.070, .054, .055), h, .03, 'corpo'); B.cap(at(.075, .006, .0), at(.196, -.022, .0), .050 * K, .034 * K, .025, 'corpo'); B.cap(at(.030, -.058, .0), at(.160, -.068, .0), .026 * K, .018 * K, .012, 'corpo'); B.elip(at(.218, -.012, .0), r(.017, .015, .018), h, .004, 'nariz')
    B.cap(at(.035, .052, .055), at(.092, .032, .050), .014 * K, .010 * K, .012, 'corpo'); B.tira(at(.066, .018, .060), r(.026, .015, .014), h + .1, .008); B.elip(at(.066, .018, .054), r(.014, .011, .010), h, .002, 'olho'); B.tira(at(.125, -.046, .045), r(.080, .0045, .020), h + .02, .004)
    for dx, z in ((.012, -.045), (-.030, .035)): B.fio([at(dx, .055, z), at(dx - .020, .115, z + .01), at(dx - .040, .168, z)], [.034 * K, .024 * K, .003], .010, 'corpo', .55); z > 0 and B.tira(at(dx - .012, .105, z + .030), r(.010, .034, .012), h + .30, .006)
    def mecha(o, a, L, q, z, v): P = [(o[0], o[1], z)]; [P.append((P[-1][0] + math.cos(a + v * k / 4) * L / 4, P[-1][1] + math.sin(a + v * k / 4) * L / 4, z - .008 * k)) for k in range(1, 5)]; B.fio(P, [q * .7, q, q * .85, q * .55, .002], .007, 'juba')
    b0, b1 = np.array([.34, .84]), c + np.array([-.045, -.02])   # (the ruff, from the shoulder up to the cheeks: each row lies over the one behind it)
    for k in range(7):
        f_ = k / 6; o = b0 + (b1 - b0) * f_; R = np.interp(f_, [0, 1], [.165, .112]); m = 11; ei = (b1 - b0) / np.hypot(*(b1 - b0)); la = np.array([-ei[1], ei[0]])
        for i in range(m): v = -1 + 2 * (i + .5 * (k % 2) + .25) / m; q = o + la * v * R; mecha(q, math.atan2(-ei[1], -ei[0]) + v * -.75, .085 * g.uniform(.85, 1.15), .0145, .125 * math.sqrt(max(0, 1 - v * v)) + .030, g.uniform(-.25, .25) - v * .3)
    for i in range(16): x = .22 - i * .058; mecha((x, 1.005 + .012 * math.sin(i)), math.pi - .10, .10, .017, .035, g.uniform(-.2, .2))
    for i in range(9): x = .02 - i * .062; mecha((x, .70 + .010 * (i % 2)), math.pi + .55, .075, .013, .10, .2)
    C = np.array([(-.70, .98), (-.80, .90), (-.88, .76), (-.92, .60), (-.93, .46)]); C = mo.curva(C, 5)
    for i in range(len(C) - 3):
        d = C[min(i + 2, len(C) - 1)] - C[i]; a = math.atan2(d[1], d[0])
        for s in (-1, 0, 1): mecha(C[i] + np.array([-math.sin(a), math.cos(a)]) * s * .020, a + s * .38, .12, .024, .03 + .02 * (s == 0), -s * .30)
    B.p = [q for q in B.p[:n]] + B.p[n:]; return B


def saial(J, seed=1):
    """The mantle over the legs of one who sits on the ground: the two legs under it, its folds drawn from the hip down to the hem."""
    B = fg.Barro(); g = np.random.default_rng(seed); q = np.array(J['quadril'][:2]); j = [np.array(J['joelho' + l][:2]) for l in 'ED']; p = [np.array(J['pe' + l][:2]) for l in 'ED']
    if j[0][1] < j[1][1]: j, p = j[::-1], p[::-1]   # (first the raised knee, behind)
    for k in (0, 1): t = p[k] + (j[k] - p[k]) * .16; z = .02 + .06 * k; B.cap((*q, z), (*j[k], z), .150, .098, .05, 'manto'); B.cap((*j[k], z), (*t, z), .094, .078, .05, 'manto')
    B.elip((*(q + [.02, .02]), .06), (.155, .135, .13), 0, .05, 'manto')
    for k in (0, 1):
        t = p[k] + (j[k] - p[k]) * .15
        for i in range(6):
            v = -1 + 2 * (i + .5) / 6; a = q + np.array([.02, .10 * v + .02]); n1 = np.array([-(t - j[k])[1], (t - j[k])[0]]); n1 = n1 / max(np.hypot(*n1), 1e-6); n1 = n1 if n1[1] > 0 else -n1; m = j[k] + n1 * .082 * v * .9 + g.uniform(-.008, .008, 2); e_ = t + n1 * .078 * v; z = .055 + .06 * k + .085 * math.sqrt(1 - v * v)
            B.fio([(*a, z + .05), (*((a + m) / 2 + [0, -.030 * (1 - abs(v))]), z + .035), (*m, z), (*((m + e_) / 2 + [0, -.012]), z - .004), (*e_, z - .012)], [.012, .021, .017, .020, .024], .010, 'manto')
    for i in range(5): v = i / 4; B.fio([(*(q + [-.16 + .05 * v, .13 - .06 * v]), .13), (*(q + [.02, .055 - .055 * v]), .205), (*(q + [.17, .13 - .10 * v]), .13)], [.012, .024, .012], .010, 'manto')
    return B


# ------------------------------ the pediment ------------------------------
W, H = 2048, 1024
LUG = dict(timpano=(0, 0, 2048, 404), ritoA=(0, 404, 1016, 378), ritoB=(1032, 404, 1016, 378), coroa=(0, 784, 240, 240), marmore=(256, 784, 240, 240))
def uvde(n): x, y, w, h = LUG[n]; return ((x + .6) / W, 1 - (y + h - .6) / H, (x + w - .6) / W, 1 - (y + .6) / H)
HT = 8.96 * 404 / 2048


def louros(F, cx, cy, R, w, a0=-math.pi / 2 + .08, a1=math.pi / 2 - .04, metal=True, alto=1., n=90, sx=1.):
    """Two branches of laurel that meet: a wreath."""
    for par, a in ((1, .018), (0, .036), (2, .046)): q = F.mascara(lambda c, p: [mo.louro(c, p, [(cx + s * math.cos(t) * R * sx, cy + math.sin(t) * R) for t in np.linspace(a0, a1, n)], w, None, par) for s in (-1, 1)]); F.poe(q, a * alto, 'folha' if par == 0 else 'redondo', .16 * w * .6, 'sobre', F.z * .5); F.pinta(q, OURO if metal else MARM, 1, ASP if metal else .5, 1 if metal else 0)


def timpano():
    """The she-wolf on her rock before the wreath; a woman with the bowl, a woman with the horn of plenty; the two rivers, dressed, leaning on their jars; reeds and water to the corners."""
    F = Folha(8.96, HT, 228, 1 if RASC else 2, em_x=False, W=2048, H=404, seed=7); of.pedra(F, 5, .2); nua = F.c.copy(); fundo(F, np.ones_like(F.z), VERDE, .94, .6); g = F.faixa(0, .06); F.c += (nua - F.c) * g[..., None]; F.z += g * .014; m = 4.48; chao = .065; cn = fg.Cena(F, nua)
    louros(F, m, .86, .61, .27, alto=1.25)
    # the rock, and the wolf on it
    r = np.random.default_rng(3); xs = np.linspace(m - .80, m + .80, 26); al = .06 + .24 * np.clip(1 - np.abs((xs - m) / .80) ** 3, 0, 1) + r.uniform(-.018, .018, 26); q = F.mascara(lambda c, p: c.drawPath(mo.via([(xs[0], 0)] + list(zip(xs, al)) + [(xs[-1], 0)], True), p)); F.poe(q, .080, 'redondo', .10, 'sobre', np.zeros_like(F.z)); F.z += q * (ruido(F.ny, F.nx, .10 * F.px, 5, 3) * .030); F.c += (nua - F.c) * q[..., None]; F.pinta(q, '#b7a68d', .55, .7, 0)
    Fs = rl.figuras([dict(id='a', gente='idle', fem=True, chao=0, t=.2, pose=dict(hipL=-.22, knL=.35, hipR=.10, knR=.10, shRp=-1.05, elR=.55, shLp=-.20, elL=.55, neck=-.04, grip=1)),
                     dict(id='b', gente='idle', fem=True, chao=0, t=.8, pose=dict(hipL=.08, knL=.12, hipR=-.20, knR=.34, shRp=-.30, elR=1.75, shLp=-.95, elL=.70, neck=-.04, gripL=1)),
                     dict(id='r', gente='idle', chao=0, t=.4, pose=dict(hipL=-1.50, knL=.22, hipR=-1.95, knR=1.05, anL=.3, lean=-.62, shRp=.75, elR=.85, shLp=-.85, elL=.55, neck=.20, gripL=1)),
                     dict(id='s', gente='idle', chao=0, t=.6, pose=dict(hipL=-1.88, knL=1.00, hipR=-1.48, knR=.20, anL=.3, lean=-.66, shRp=.70, elR=.95, shLp=-1.05, elL=.40, neck=.22, gripL=1))], os.path.join(DIR, 'g-timpano'))
    e = .80; P = fg.molda(loba(), F.px * e); cn.por(P, m - (P.x0 + P.h.shape[1] / P.px / 2) * e, .215, e, .125, .02, {'olho': ('#2e2018', .85, .4), 'nariz': ('#5a463a', .7, .4), 'juba': ('#e6d3a4', .45, .5), '*': (MARM, .3, .45)})
    # the rivers: each on the ground, leaning on his elbow, his legs to the corner; the jar that pours, the reeds, the water
    for s, k in ((1, 'r'), (-1, 's')):
        ju = lambda x: m + s * x
        for i, (x, h_, d) in enumerate(((2.92, .62, .10), (3.05, .50, .22), (3.18, .44, .05), (3.42, .34, .20), (3.60, .30, .10), (3.78, .22, .16))):  # (reeds)
            C = mo.bez((ju(x), .06), (ju(x + .01), h_ * .4), (ju(x + d * .3), h_ * .8), (ju(x + d), h_ + .05), 20); q = fita(F, C, [.022, .030, .020, .003], (0, 0)); F.poe(q, .020, 'folha', .01, 'soma'); F.pinta(q, '#c9b878', .8, .55, 0); i < 4 and our(F, F.mascara(lambda c, p: c.drawPath(mo.fita(C[-6:], [.034, .038, .012]), p)), .022, .012)
        e = .92; V, J = co.ge.vulto(Fs[k], F.px * e, [('tunica', dict(ate=.40, seed=5 + s, manga=.40))], (0, 0), 0., 1., 'tres', s < 0); x, y = ju(2.10), chao - V.y0 * e - .01; cn.por(V, x, y, e, .095, .012, {'corpo': ('#e6c9a8', .45, .5), 'tunica': (MARM, .3, .5), 'manto': ('#6f8f94' if s > 0 else '#b06a4c', .62, .6), 'cinto': ouro_}); c = J['cab']; cor_ = '#6f8f94' if s > 0 else '#b06a4c'; S_ = saial(dict({k_: np.array([(v_[0]) * s, v_[1]]) for k_, v_ in J.items() if k_ in ('quadril', 'joelhoE', 'joelhoD', 'peE', 'peD')}), 3 + s); cn.por(fg.molda(S_ if s > 0 else espelho(S_), F.px * e), x, y, e, .085, .010, {'*': (cor_, .62, .6)})
        cn.cabeca(co.ge.poe_camadas(co.ge.cabeca('longo' if s > 0 else 'ondulado', barba=.9, fita=1, seed=4 + s), x + c[0] * e, y + c[1] * e, c[2], e * 1.08, s < 0), CARA_(s), e, alto=.085)
        mx, my = x + J['punhoE'][0] * e, y + J['punhoE'][1] * e; q = fita(F, mo.bez((mx - s * .05, my - .10), (mx, my), (mx + s * .06, my + .16), (mx + s * .16, my + .30), 18), [.020, .024, .003]); our(F, q, .02, .01)
        B = fg.Barro(); B.elip((0, .16, 0), (.24, .15, .14), 0, .04, 'v'); B.cap((.22, .15, 0), (.33, .13, 0), .075, .070, .03, 'v'); B.anel((.345, .125, .0), .065, .020, .01, 'v', .5); [B.tira((-.10 + i * .055, .16, .13), (.010, .13, .02), .0, .012) for i in range(5)]
        PJ = fg.molda(B if s > 0 else espelho(B), F.px * .95); cn.por(PJ, ju(3.13), .06, .95, .070, .012, {'*': ouro_})
        for i in range(4): C = np.array([(ju(3.46 + t * (.86 - i * .10)), .185 - .030 * i - .115 * min(1, t * 2.2) * (1 - i * .16) + .012 * math.sin(t * 17 + i * 1.7)) for t in np.linspace(0, 1, 40)]); q = fita(F, C, [.040, .036, .030, .004], (0, 0)); F.poe(q, .024 + .004 * (i % 2), 'redondo', .012, 'max'); F.pinta(q, ('#cfe0d8', '#8fb3ac')[i % 2], .8, .4, 0)
    # the two women, one on each hand of the wolf
    for s, k in ((-1, 'a'), (1, 'b')):
        e = .635; V, J = co.ge.vulto(Fs[k], F.px * e, [('peplo', dict(seed=6 + s, n=11, manga=.20)), ('manto', dict(seed=9 + s))], (0, 0), 0., 1., 'tres', s > 0); x, y = m + s * 1.27, chao - V.y0 * e - .012; pt = lambda n: np.array([x + J[n][0] * e, y + J[n][1] * e])
        cn.por(V, x, y, e, .085, .012, {'corpo': ('#e6c9a8', .45, .5), 'tunica': (MARM, .25, .5), 'dobrado': (MARM, .25, .5), 'manto': ('#c08a4a' if s < 0 else '#93a080', .60, .6), 'cinto': ouro_}); c = J['cab']; cn.cabeca(co.ge.poe_camadas(co.ge.cabeca('coque', fita=1, seed=3 + s), x + c[0] * e, y + c[1] * e, c[2], e * 1.10, s > 0), CARA_(0), e, alto=.085)
        q0 = pt('punhoD') + [.05, .02] if k == 'a' else pt('punhoE') + [-.045, .035]; q = F.mascara(lambda c, p: mo.oval(c, p, *q0, .080, .022)); our(F, q, .035, .012)  # (the dish of the libation)
    F.z *= 1.9; fim(F, .35, .25); F.pinta(F.fundos(.03) * .6, '#16241e', .5); mp = mapas(F, 0 if RASC else .022)
    if RASC: return dict(mapas=dict(timpano=mp), modelos={})
    teto = lambda x: HT * np.clip(1 - np.abs(x - m) / m, 0, 1); A = pano_(F, .016, .024, uvde('timpano'), teto, 5600); return dict(mapas=dict(timpano=mp), modelos={'timpano-templo': [A, longe(A, 1200)]})


def espelho(B):
    """The clay seen in a glass."""
    C = fg.Barro(); 
    for q in B.p:
        q = list(q); v = lambda p: np.array([-p[0], p[1], p[2]])
        q[1] = v(q[1])
        if q[0] == 'cap': q[2] = v(q[2])
        elif q[0] != 'anel': q[3] = -q[3]
        C.p.append(tuple(q))
    return C


def CARA_(s):
    """The colours of a head: grey hair and beard for the rivers, brown for the women."""
    a, b, c = (('#c9c0b2', '#8f877a', '#e6dfd2') if s else ('#7a4c2a', '#47301e', '#a8743e')); return dict(pele=('#e6c9a8', .50, .5), dedo=('#e6c9a8', .5, .5), orelha=('#dcb089', .5), cabelo=(a, .8, .6), cacho=(a, .8, .6), barba=(a, .8, .6), mecha=(b, .55), claro=(c, .5), fita=ouro_, linha=('#5a3a2a', .7), olho=('#f3ead8', .9), iris=('#33251c', .9), labio=('#9a4a38', .7), veu=(MARM, .5))


# ------------------------------ the processions ------------------------------
def rito(qual):
    """A panel of 3.5 m beside the flight: the priest at the altar, the boy with the box, the piper, the bull in its garland; or, from the other side, the ram and the boar led by their people."""
    w_, h_ = 3.5, 3.5 * 378 / 1016; F = Folha(w_, h_, 290, 1 if RASC else 3, em_x=False, W=1016, H=378, seed=21 + (qual == 'B')); of.pedra(F, 11, .2); nua = F.c.copy(); rf.moldurada(F, VERDE, .085); chao = .125; g = M(F, mo.ret, .085, .085, w_ - .085, chao); F.poe(g, .020, 'redondo', .01, 'max'); F.c += (nua - F.c) * g[..., None]; cn = fg.Cena(F, nua); d = os.path.join(DIR, 'g-rito' + qual)
    G_ = co.gente; T_, P_, M_, K_ = co.T_, co.P_, co.M_, co.K_
    BI = {'olho': ('#2e2018', .8, .4), 'casco': ('#6b5a48', .75, .5), 'chifre': ('#c9b083', .75, .4), 'focinho': ('#c79d86', .55, .4), 'faixa': (RUBRO, .85, .6), 'barra': ouro_, 'dente': ('#f6efdc', .9, .3), 'cacho': ('#e2d2b4', .5, .55), 'la': ('#f2ecdc', .55, .6)}
    def bicho(B, x, e, cor, vira=False): P = fg.molda(espelho(B) if vira else B, F.px * e); cn.por(P, x, chao - P.y0 * e - .03 * e, e, .068, .012, dict(BI, **{'*': (cor, .55, .5)}))
    vai = lambda c, k: co.cortejo(c, F, d + k, nua, PANOS, chao=chao, EG=.585)
    if qual == 'A':
        vai([('pe', 1.42, G_(cor='ocre', cor3='verde', veste=[T_(ate=.52, seed=3)], leva='ramo', faz='walk', sp=1.1, t=.3, cab=dict(barba=.2, fita=1), pose=dict(shRp=-1.0, elR=1.1)))], 'x'); bicho(touro(), 1.18, .585, '#f1eadc'); ax = 3.12; altar(F, cn, ax, chao, nua)
        cena = [('pe', .34, G_(cor='marfim', cor3='rubro', veste=[T_(ate=.52, seed=8)], leva='ramo', faz='walk', sp=1.0, t=.9, cab=dict(fita=1), pose=dict(shRp=-.9, elR=.8))), ('pe', 2.19, G_(fem=1, cor='rosa', cor3='ocre', veste=[P_(seed=4)], leva='lira', na='E', t=.4, cab=dict(cabelo='coque'), pose=dict(shLp=-.55, elL=1.35, shRp=-.55, elR=1.25))), ('pe', 2.46, G_(e=.70, cor='verde', veste=[T_(ate=.55, seed=2)], leva='bandeja', t=.2, pose=dict(shRp=-.95, elR=.75, shLp=-.95, elL=.75))), ('pe', 2.78, G_(cor='marfim', cor3='marfim', veste=[T_(ate=.92, seed=5), M_(seed=3)], t=.6, cab=dict(barba=.6, fita=1), pelo='cinza', pose=dict(shRp=-1.10, elR=.45, shLp=-.3, elL=1.1)))]
    else:
        vai([('pe', 1.05, G_(vira=1, cor='ocre', veste=[T_(ate=.52, seed=9)], leva='cajado', faz='walk', sp=1.0, t=.5, cab=dict(barba=.2, fita=1), pose=dict(shRp=-.7, elR=.8))), ('pe', 2.12, G_(vira=1, cor='verde', veste=[T_(ate=.52, seed=6)], leva='ramo', faz='walk', sp=1.0, t=1.1, cab=dict(fita=1), pose=dict(shRp=-1.0, elR=1.1)))], 'x'); bicho(carneiro(), 1.10, .70, '#f1ead9', True); bicho(javali(), 2.20, .72, '#c7a27c', True)
        cena = [('pe', .36, G_(vira=1, fem=1, cor='marfim', cor3='mar', veste=[P_(seed=2), M_(seed=5)], leva='hidria', faz='walk', sp=.9, t=.2, cab=dict(cabelo='coque'), pose=dict(shRp=-.6, elR=.8))), ('pe', 2.86, G_(vira=1, cor='marfim', capa='rubro', veste=[T_(ate=.52, seed=6), K_(vento=.0, comp=.34)], leva='cajado', faz='walk', sp=1.0, t=.7, cab=dict(barba=.4, fita=1), pose=dict(shRp=-.8, elR=.7))), ('pe', 3.20, G_(vira=1, fem=1, cor='rosa', cor3='verde', veste=[P_(seed=7)], leva='bandeja', faz='walk', sp=.9, t=.7, cab=dict(cabelo='coque'), pose=dict(shRp=-.95, elR=.75, shLp=-.9, elL=.8)))]
    co.cortejo(cena, F, d, nua, PANOS, chao=chao, EG=.585); F.z *= 1.45; fim(F, .35, .25); F.pinta(F.fundos(.02) * .6, '#16241e', .4); mp = mapas(F, 0 if RASC else .014)
    if RASC: return mp, []
    A = pano_(F, .012, .022, uvde('rito' + qual), None, 3400); return mp, [A, longe(A, 460)]


def altar(F, cn, x, y, nua):
    """A square altar with its wreath, and the fire on it."""
    P = [(.24, 0), (.24, .05), (.20, .09), (.175, .12), (.175, .46), (.20, .49), (.235, .53), (.235, .57)]; q = F.mascara(lambda c, p: c.drawPath(mo.via([(x - w, y + h) for w, h in P] + [(x + w, y + h) for w, h in P[::-1]], True), p)); F.poe(q, .060, 'redondo', .02, 'max'); F.c += (nua - F.c) * q[..., None]; F.pinta(q, MARM, .3, .5, 0); louros(F, x, y + .285, .105, .055, alto=.45); our(F, F.mascara(lambda c, p: [mo.ret(c, p, x - .235, y + .535, x + .235, y + .555), mo.ret(c, p, x - .20, y + .07, x + .20, y + .085)]), .008, .005)
    for s, l in ((-1.6, .17), (1.6, .18), (-.8, .25), (.8, .24), (0, .32)): q = fita(F, mo.poe(mo.bez((0, 0), (.03 * s, l * .35), (-.03 * s, l * .7), (.012 * s, l), 14), x + s * .055, y + .565), [.05, .075, .045, .004], (0, 0)); F.poe(q, .040, 'folha', .02, 'max'); F.pinta(q, OURO, 1, ASP, 1)


def ritos():
    a, A = rito('A'); b, B = rito('B'); return dict(mapas=dict(ritoA=a, ritoB=b), modelos={'rito-touro': A, 'rito-carneiro': B})


# ------------------------------ the wreath, the plain marble ------------------------------
def coroa():
    """The gilt wreath with its ribbons, .8 m: over each column, on the altars, on the cheeks of the flight."""
    F = Folha(.8, .8, 300, 3, em_x=False, W=240, H=240, seed=14, cor='#8a5a22', asp=.4); F.m[:] = 1.; c0 = (.40, .43); cam = []
    q = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.curva([(.40, .135), (.40 + s * .10, .10), (.40 + s * .20, .125), (.40 + s * .27, .05), (.40 + s * .33, .06)], 12), [.03, .05, .045, .055, .07], (0, 0)), p) for s in (-1, 1)]); cam.append(q); F.poe(q, .024, 'cordao', .010, 'max'); F.pinta(q, '#c98a3a', 1, .4, 1)
    for par, a in ((1, .014), (0, .032), (2, .042)): q = F.mascara(lambda c, p: [mo.louro(c, p, [(c0[0] + s * math.cos(t) * .275, c0[1] + math.sin(t) * .275) for t in np.linspace(-math.pi / 2 + .08, math.pi / 2 - .06, 70)], .155, None, par, par == 2) for s in (-1, 1)]); cam.append(q); F.poe(q, a, 'folha' if par == 0 else 'redondo', .014, 'sobre', F.z * .5); our(F, q)
    q = F.mascara(lambda c, p: mo.disco(c, p, c0[0], c0[1] + .272, .045)); cam.append(q); our(F, q, .045, .03); q = F.mascara(lambda c, p: mo.disco(c, p, .40, .150, .045)); cam.append(q); our(F, q, .040, .02)
    fu = F.fundos(.012); F.c *= (1 - .55 * fu)[..., None]; F.r = np.clip(F.r + fu * .25, 0, 1); m = nd.binary_closing(np.maximum.reduce(cam) > .5, iterations=int(.010 * F.px)); mp = mapas(F, .010); A = recorte(F, m.astype(np.float32), uvde('coroa'), .012, .010, .0085, 1100, .005, borda=.012)
    F = Folha(.9, .9, 266, 2, W=240, H=240, seed=9); of.pedra(F, 19, .3); F.mao(.0008, .02); return dict(mapas=dict(coroa=mp, marmore=F.assa()), modelos={'coroa-templo': [A, longe(A, 200)]})


def telha():
    """The bronze tiles: the same pans and covers as the palace's, hammered in bronze, green where the rain stands (binary: a point is metal, or it is the green)."""
    a, n, o = gf.telha()['mapa']; g = nd.gaussian_filter; lum = a.mean(-1); lum = lum / g(lum, 60, mode='wrap'); H_, W_ = lum.shape; ry = ruido(H_, W_, .10 * W_, 5, 4, True); fio = ruido(H_, W_, .02 * W_, 9, 3, True); s = (1 - o[..., 0]) * 2.2 + .55 * ry + .35 * fio - .42; ve = s > .10
    base_ = np.array([.565, .375, .185]); c = base_ * np.clip(lum * (1 + .14 * ry), .45, 1.45)[..., None]; pat = np.array([.40, .56, .47]) * np.clip(lum * (1 + .20 * fio), .5, 1.35)[..., None]; c = np.where(ve[..., None], pat, c); r = np.where(ve, .72, np.clip(.38 + .16 * ry + .12 * (1 - o[..., 0]), .28, .65)); return dict(mapa=(np.clip(c, 0, 1).astype(np.float32), n, np.stack([o[..., 0], r, 1. - ve], -1).astype(np.float32)))


def brecha():
    """The marble of the columns: a red breccia, polished — clasts of cream, of rose and of flesh in a red ground, white veins that cut them; a tile of 1.6 m that closes on itself."""
    from scipy.spatial import cKDTree
    n = 512; g = np.random.default_rng(31); dx, dy = ruido(n, n, 90, 3, 4, True), ruido(n, n, 90, 4, 4, True); ex, ey = ruido(n, n, 18, 6, 3, True), ruido(n, n, 18, 7, 3, True); Y, X = np.mgrid[0:n, 0:n].astype(float); X = X + 22 * dx + 5 * ex; Y = Y + 22 * dy + 5 * ey
    def celas(q, sem): P = np.random.default_rng(sem).uniform(0, n, (q, 2)); K = np.concatenate([P + [i * n, j * n] for i in (-1, 0, 1) for j in (-1, 0, 1)]); d, k = cKDTree(K).query(np.stack([X.ravel(), Y.ravel()], 1), k=2); return (d[:, 1] - d[:, 0]).reshape(n, n), (k[:, 0] % q).reshape(n, n)
    b1, k1 = celas(84, 5); b2, k2 = celas(560, 6); passo = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1)); cor = lambda h: lin(hexa(h))
    chao_ = np.array([cor(h) for h in ('#8f3a34', '#a2473c', '#7c2f2e', '#a85548')])[g.integers(0, 4, 560)][k2] * (1 + .25 * dx)[..., None]; pal = np.array([cor(h) for h in ('#ead9c2', '#dcb9a0', '#c98d76', '#b46a58', '#e3c7ae', '#9c4a40', '#8f3a34')])[g.integers(0, 7, 84)][k1] * (1 + .16 * ex + .10 * dy)[..., None]
    c = chao_ + (pal - chao_) * passo(b1, 7, 11)[..., None]; me = np.array([cor(h) for h in ('#d9b49c', '#c07a66', '#e6d2bb')])[g.integers(0, 3, 560)][k2]; q = passo(b2, 3, 5) * (g.uniform(0, 1, 560)[k2] > .70) * (1 - passo(b1, 7, 11)); c = c + (me - c) * q[..., None]
    c = c * .56 + cor('#bb7463') * .44
    v = ruido(n, n, 120, 11, 4, True); v2 = ruido(n, n, 70, 12, 4, True); fio = np.clip(1 - np.abs(v) / .022, 0, 1) * .9 + np.clip(1 - np.abs(v2) / .012, 0, 1) * .5; c = c + (cor('#f0e6d6') - c) * np.clip(fio, 0, 1)[..., None] * .75; c = np.clip(c, 0, 1) ** (1 / 2.2) if c.max() < 1.01 else c
    z = -.0006 * (1 - passo(b1, 1, 5)); gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) * n / 3.2; gy = (np.roll(z, -1, 0) - np.roll(z, 1, 0)) * n / 3.2; N = np.stack([-gx, gy, np.ones_like(z)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); r_ = .30 + .10 * (1 - passo(b1, 5, 11)) + .06 * np.clip(fio, 0, 1)
    return dict(mapa=(c.astype(np.float32), N.astype(np.float32), np.stack([np.ones_like(z), r_, np.zeros_like(z)], -1).astype(np.float32)))


FAZ = dict(brecha=brecha, faixas=faixas, timpano=timpano, ritos=ritos, coroa=coroa, telha=telha)


def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ if os.path.exists(os.path.join(DIR, k + '.pkl'))}; A = np.zeros((H, W, 3), np.float32) + .5; N = np.zeros((H, W, 3), np.float32) + [0, 0, 1]; O = np.zeros((H, W, 3), np.float32) + [1, .6, 0]
    if 'faixas' in d: P.tex('romano-rito', *leves(*d['faixas']['mapa'], .7, 1.5), heroi=True, q=dict(a=66, n=42, o=30)); P.d['trims'].update(d['faixas']['trims'])
    for k in ('timpano', 'ritos', 'coroa'):
        for n, m in d.get(k, {}).get('mapas', {}).items(): x, y, w, h = LUG[n]; g = np.s_[y:y + h, x:x + w]; A[g], N[g], O[g] = m
        for n, l in d.get(k, {}).get('modelos', {}).items(): P.modelo(n, 'romano-templo', l)
    P.tex('romano-templo', *leves(A, N, O, .8, 1.5), heroi=True, q=dict(a=62, n=38, o=28))
    if 'brecha' in d: P.tex('romano-brecha', *leves(*d['brecha']['mapa'], 0, 1.4), q=dict(a=60, n=32, o=26)); P.tile('brecha', 'romano-brecha', (1.6, 1.6))
    if 'telha' in d: P.tex('romano-telha-bronze', *leves(*d['telha']['mapa'], .8, 1.4), q=dict(a=58, n=38, o=28)); P.tile('telha-templo', 'romano-telha-bronze', (1.68, 1.65))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); leva = '--grava' in sys.argv or '--pesa' in sys.argv
    for nome in args or ([] if leva else list(FAZ)):
        t = time.time(); d = FAZ[nome](); RASC or pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb')); print('%s: %.0f s' % (nome, time.time() - t), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True)
        for k, v in ([(nome, d['mapa'])] if 'mapa' in d else list(d.get('mapas', {}).items())): ver(v, os.path.join(DIR, ('r-' if RASC else '') + k + '.png'))
    if leva: P = Pacote('romano'); monta(P); P.grava(sufixo='-5', pasta=None if '--grava' in sys.argv else DIR)
