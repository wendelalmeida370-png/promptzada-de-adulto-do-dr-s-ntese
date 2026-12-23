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


# ------------------------------ beasts of the game, carved ------------------------------
def bicho(fig, px, vira=False, pelo=.004, seed=1, vista=.18):
    """A beast of the game seen from the side, a little from before (vista): the depth pressed, the coat cut in. → Peca, its joints."""
    p = fig.partes['corpo']; P, F = rl.subdivide(p['P'], p['F'], 1); c, s = math.cos(vista), math.sin(vista); olha = lambda P: np.stack([(P[:, 2] * c + P[:, 0] * s) * (-1 if vira else 1), P[:, 1], (-P[:, 0] * c + P[:, 2] * s)], 1); Q = olha(P); x0, y0 = Q[:, 0].min() - .03, Q[:, 1].min() - .02; nx, ny = int((Q[:, 0].max() - x0 + .03) * px), int((Q[:, 1].max() - y0 + .03) * px)
    D, I = rl.raster(Q, F, nx, ny, px, x0, y0, np.arange(len(F))); h, m = rl.achata(D, px); m = nd.binary_closing(m, iterations=2); zone = np.where(I >= 0, p['Z'][np.minimum(p['F'][np.maximum(I, 0) % len(p['F'])][..., 0], len(p['Z']) - 1)], 0)
    if pelo: r = np.random.default_rng(seed).standard_normal((ny, nx)); t = nd.gaussian_filter(r, (.010 * px, .040 * px)); t2 = nd.gaussian_filter(r, (.030 * px, .012 * px)); t = t / t.std() + .6 * t2 / t2.std(); h = np.maximum(h + np.tanh(t) * pelo * m * np.clip(nd.distance_transform_edt(m) / (.03 * px), 0, 1), 0)
    return fg.Peca(h, m, {'corpo': m}, x0, y0, px), {k: olha(np.array([q]))[0] for k, q in fig.juntas.items()}, zone


def loba():
    """The she-wolf, on her four feet, her head turned low to who comes: the lean body, the ruff in rows of locks, the crest down her back, the full tail."""
    B = fg.felino('anda', 'grifo', desenhada=True, gordo=.80, borla=False, cauda=2, pescoco=-.62); n = len(B.p); g = np.random.default_rng(9); c = np.array(B.pontos['cab'][:2]); h = -.16; u = np.array([math.cos(h), math.sin(h)]); w = np.array([-u[1], u[0]]); K = 1.36
    at = lambda s, t, z=0.: (*(c + (u * s + w * t) * K), z); r = lambda *q: tuple(v * K for v in q)
    B.elip(at(-.005, .008), r(.092, .076, .075), h, .035, 'corpo'); B.elip(at(.055, -.022, .025), r(.070, .054, .055), h, .03, 'corpo'); B.cap(at(.075, .006, .0), at(.196, -.022, .0), .050 * K, .034 * K, .025, 'corpo'); B.cap(at(.030, -.058, .0), at(.160, -.068, .0), .026 * K, .018 * K, .012, 'corpo'); B.elip(at(.218, -.012, .0), r(.017, .015, .018), h, .004, 'nariz')
    B.cap(at(.035, .052, .055), at(.092, .032, .050), .014 * K, .010 * K, .012, 'corpo'); B.tira(at(.066, .018, .060), r(.026, .015, .014), h + .1, .008); B.elip(at(.066, .018, .054), r(.014, .011, .010), h, .002, 'olho'); B.tira(at(.125, -.046, .045), r(.080, .0045, .020), h + .02, .004)
    for dx, z in ((.012, -.045), (-.030, .035)): B.fio([at(dx, .055, z), at(dx - .020, .115, z + .01), at(dx - .040, .168, z)], [.034 * K, .024 * K, .003], .010, 'corpo', .55); z > 0 and B.tira(at(dx - .012, .105, z + .030), r(.010, .034, .012), h + .30, .006)
    def mecha(o, a, L, q, z, v): P = [(o[0], o[1], z)]; [P.append((P[-1][0] + math.cos(a + v * k / 4) * L / 4, P[-1][1] + math.sin(a + v * k / 4) * L / 4, z - .008 * k)) for k in range(1, 5)]; B.fio(P, [q * .7, q, q * .85, q * .55, .002], .007, 'juba')
    b0, b1 = np.array([.30, .80]), c + np.array([-.03, -.01])   # (the ruff, from the shoulder up to the cheeks: each row lies over the one behind it)
    for k in range(7):
        f_ = k / 6; o = b0 + (b1 - b0) * f_; R = np.interp(f_, [0, 1], [.235, .125]); m = 9; ei = (b1 - b0) / np.hypot(*(b1 - b0)); la = np.array([-ei[1], ei[0]])
        for i in range(m): v = -1 + 2 * (i + .5 * (k % 2) + .25) / m; q = o + la * v * R; mecha(q, math.atan2(-ei[1], -ei[0]) + v * -.75, .135 * g.uniform(.85, 1.15), .021, .15 * math.sqrt(max(0, 1 - v * v)) + .030, g.uniform(-.25, .25) - v * .3)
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
    B.elip((*(q + [.02, .02]), .06), (.20, .165, .15), 0, .05, 'manto')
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
    q = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.curva([(m + s * .03, .19), (m + s * .28, .24), (m + s * .52, .12), (m + s * .80, .17)], 14), [.05, .085, .06, .11], (0, 0)), p) for s in (-1, 1)]); F.poe(q, .034, 'cordao', .016, 'sobre', F.z * .6); F.pinta(q, RUBRO, .85, .6, 0)
    # the rock, and the wolf on it
    r = np.random.default_rng(3); xs = np.linspace(m - .80, m + .80, 26); al = .06 + .24 * np.clip(1 - np.abs((xs - m) / .80) ** 3, 0, 1) + r.uniform(-.018, .018, 26); q = F.mascara(lambda c, p: c.drawPath(mo.via([(xs[0], 0)] + list(zip(xs, al)) + [(xs[-1], 0)], True), p)); F.poe(q, .080, 'redondo', .10, 'sobre', np.zeros_like(F.z)); F.z += q * (ruido(F.ny, F.nx, .10 * F.px, 5, 3) * .030); F.c += (nua - F.c) * q[..., None]; F.pinta(q, '#b7a68d', .55, .7, 0)
    Fs = rl.figuras([dict(id='a', gente='idle', fem=True, chao=0, t=.2, pose=dict(hipL=-.22, knL=.35, hipR=.10, knR=.10, shRp=-1.05, elR=.55, shLp=-.20, elL=.55, neck=-.04, grip=1)),
                     dict(id='b', gente='idle', fem=True, chao=0, t=.8, pose=dict(hipL=.08, knL=.12, hipR=-.20, knR=.34, shRp=-.30, elR=1.75, shLp=-.95, elL=.70, neck=-.04, gripL=1)),
                     dict(id='r', gente='idle', chao=0, t=.4, pose=dict(hipL=-1.50, knL=.22, hipR=-1.95, knR=1.05, anL=.3, lean=-.62, shRp=.75, elR=.85, shLp=-.85, elL=.55, neck=.20, gripL=1)),
                     dict(id='s', gente='idle', chao=0, t=.6, pose=dict(hipL=-1.88, knL=1.00, hipR=-1.48, knR=.20, anL=.3, lean=-.66, shRp=.70, elR=.95, shLp=-1.05, elL=.40, neck=.22, gripL=1))], os.path.join(DIR, 'g-timpano'))
    e = .80; P = fg.molda(loba(), F.px * e); cn.por(P, m - (P.x0 + P.h.shape[1] / P.px / 2) * e, .285, e, .125, .02, {'olho': ('#2e2018', .85, .4), 'nariz': ('#5a463a', .7, .4), 'juba': ('#e6d3a4', .45, .5), '*': (MARM, .3, .45)})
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
        if k == 'b':  # (the horn, behind her shoulder: a gilt curl, fruit at its mouth)
            q0 = pt('punhoE'); C = mo.bez(q0 + [.05, -.13], q0 + [-.05, -.09], q0 + [-.03, .04], q0 + [-.075, .15], 24); q = fita(F, C, [.010, .040, .065, .100], (0, 0)); F.poe(q, .070, 'redondo', .05, 'max'); our(F, q); q = F.mascara(lambda c, p: [mo.disco(c, p, *(C[-1] + [dx * .8, dy * .8]), .029) for dx, dy in ((-.05, .0), (.0, .03), (.05, -.01), (-.02, .06), (.035, .055))]); F.poe(q, .085, 'redondo', .03, 'max'); F.pinta(q, '#b4574a', .8, .5, 0)
        if k == 'a': q0 = pt('punhoD') + [.05, .02]; q = F.mascara(lambda c, p: mo.oval(c, p, *q0, .080, .022)); our(F, q, .035, .012)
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
    if qual == 'A':
        Q = rl.figuras([dict(id='touro', bicho='vaca', passo='walk', fase=.30, cauda=.1, olha=.05)], d + 'b'); e = .60; P, J, _ = bicho(Q['touro'], F.px * e, seed=4, pelo=.005); x = 1.16; y = chao - P.y0 * e - .02 * e; cn.por(P, x, y, e, .070, .012, {'corpo': ('#efe6d6', .5, .5)}); enfeita(F, J, x, y, e, 1)
        # the altar with its fire
        ax = 3.13; B = fg.Barro(); B.cap((0, .03, 0), (0, .05, 0), .25, .24, .02, 'v', 1.); B.cap((0, .10, 0), (0, .52, 0), .19, .18, .03, 'v'); B.cap((0, .56, 0), (0, .60, 0), .22, .245, .02, 'v'); altar(F, cn, ax, chao, nua)
        cena = [('pe', .36, G_(cor='ocre', cor3='verde', veste=[T_(ate=.52, seed=3)], leva='ramo', faz='walk', sp=1.1, t=.3, cab=dict(fita=1))), ('pe', 1.93, G_(cor='marfim', cor3='rubro', veste=[T_(ate=.52, seed=8), K_(vento=.2, comp=.4)], capa='rubro', faz='walk', sp=1.0, t=.9, cab=dict(barba=.3, fita=1), pose=dict(shRp=-.5, elR=.9))), ('pe', 2.28, G_(fem=1, cor='rosa', cor3='ocre', veste=[P_(seed=4)], leva='lira', na='E', t=.4, cab=dict(cabelo='coque'), pose=dict(shLp=-.55, elL=1.35, shRp=-.55, elR=1.25))), ('pe', 2.52, G_(e=.70, cor='verde', veste=[T_(ate=.55, seed=2)], leva='bandeja', t=.2, pose=dict(shRp=-.95, elR=.75, shLp=-.95, elL=.75))), ('pe', 2.80, G_(cor='marfim', cor3='marfim', veste=[T_(ate=.92, seed=5), M_(seed=3)], t=.6, cab=dict(barba=.6, fita=1), pelo='cinza', pose=dict(shRp=-1.10, elR=.45, shLp=-.3, elL=1.1)))]
    else:
        Q = rl.figuras([dict(id='carneiro', bicho='ovelha', passo='walk', fase=.15, cauda=.1), dict(id='javali', bicho='porco', passo='walk', fase=.55, cauda=.3)], d + 'b')
        for k, x, e, pl, cor in (('carneiro', 1.02, .66, .012, '#f1ead9'), ('javali', 2.18, .66, .006, '#d8bfa0')): P, J, _ = bicho(Q[k], F.px * e, True, seed=6, pelo=pl); y = chao - P.y0 * e - .02 * e; cn.por(P, x, y, e, .070, .012, {'corpo': (cor, .55, .55)}); enfeita(F, J, x, y, e, -1)
        cena = [('pe', .40, G_(vira=1, fem=1, cor='marfim', cor3='mar', veste=[P_(seed=2), M_(seed=5)], leva='hidria', faz='walk', sp=.9, t=.2, cab=dict(cabelo='coque'), pose=dict(shRp=-.6, elR=.8))), ('pe', 1.60, G_(vira=1, cor='ocre', veste=[T_(ate=.52, seed=9)], leva='cajado', faz='walk', sp=1.0, t=.5, cab=dict(barba=.2, fita=1), pose=dict(shRp=-.7, elR=.8))), ('pe', 2.72, G_(vira=1, cor='marfim', capa='rubro', veste=[T_(ate=.52, seed=6), K_(vento=.25, comp=.42)], leva='ramo', faz='walk', sp=1.0, t=1.1, cab=dict(barba=.4, fita=1))), ('pe', 3.12, G_(vira=1, fem=1, cor='rosa', cor3='verde', veste=[P_(seed=7)], leva='bandeja', faz='walk', sp=.9, t=.7, cab=dict(cabelo='coque'), pose=dict(shRp=-.95, elR=.75, shLp=-.9, elL=.8)))]
    co.cortejo(cena, F, d, nua, PANOS, chao=chao, EG=.585); F.z *= 1.45; fim(F, .35, .25); F.pinta(F.fundos(.02) * .6, '#16241e', .4); mp = mapas(F, 0 if RASC else .014)
    if RASC: return mp, []
    A = pano_(F, .012, .022, uvde('rito' + qual), None, 3400); return mp, [A, longe(A, 460)]


def altar(F, cn, x, y, nua):
    """A square altar with its wreath, and the fire on it."""
    P = [(.24, 0), (.24, .05), (.20, .09), (.175, .12), (.175, .46), (.20, .49), (.235, .53), (.235, .57)]; q = F.mascara(lambda c, p: c.drawPath(mo.via([(x - w, y + h) for w, h in P] + [(x + w, y + h) for w, h in P[::-1]], True), p)); F.poe(q, .060, 'redondo', .02, 'max'); F.c += (nua - F.c) * q[..., None]; F.pinta(q, MARM, .3, .5, 0); louros(F, x, y + .285, .105, .055, alto=.45); our(F, F.mascara(lambda c, p: [mo.ret(c, p, x - .235, y + .535, x + .235, y + .555), mo.ret(c, p, x - .20, y + .07, x + .20, y + .085)]), .008, .005)
    for s, l in ((-1.6, .17), (1.6, .18), (-.8, .25), (.8, .24), (0, .32)): q = fita(F, mo.poe(mo.bez((0, 0), (.03 * s, l * .35), (-.03 * s, l * .7), (.012 * s, l), 14), x + s * .055, y + .565), [.05, .075, .045, .004], (0, 0)); F.poe(q, .040, 'folha', .02, 'max'); F.pinta(q, OURO, 1, ASP, 1)


def enfeita(F, J, x, y, e, s):
    """What the beast wears to the altar: a red band edged with gold over its back, tassels at its hem; a garland at its neck."""
    at = lambda q: np.array([x + q[0] * e, y + q[1] * e]); a, b = at(J['spine']), at(J['chest']); c = (a + b) / 2; alt = abs(at(J['root'])[1] - (F.h - F.h + .125)); m_ = F.dono if hasattr(F, 'dono') else None; del m_, alt
    n = at(J['neck0']); C = mo.bez(n + [-.02 * s, .13 * e * 1.2], n + [.10 * s * e, .02], n + [.10 * s * e, -.16 * e], n + [-.02 * s, -.30 * e], 24)
    for par, al, cor in ((1, .012, None), (0, .022, '#8fa06a'), (2, .030, RUBRO)): q = F.mascara(lambda c_, p: mo.louro(c_, p, C, .085, None, par)); F.poe(q, al, 'folha' if par == 0 else 'redondo', .010, 'soma'); cor and F.pinta(q, cor, .8, .55, 0)
    h = at(J['head']); q = F.mascara(lambda c_, p: mo.disco(c_, p, *(h + [0, .02]), .018)); our(F, q, .010, .008)
    return c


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
    a, n, o = gf.telha()['mapa']; g = nd.gaussian_filter; lum = a.mean(-1); lum = lum / g(lum, 60, mode='wrap'); H_, W_ = lum.shape; ry = ruido(H_, W_, .16 * W_, 5, 4, True, True) if False else ruido(H_, W_, .10 * W_, 5, 4, True); fio = ruido(H_, W_, .02 * W_, 9, 3, True); s = (1 - o[..., 0]) * 2.2 + .55 * ry + .35 * fio - .42; ve = s > .10
    base_ = np.array([.565, .375, .185]); c = base_ * np.clip(lum * (1 + .14 * ry), .45, 1.45)[..., None]; pat = np.array([.40, .56, .47]) * np.clip(lum * (1 + .20 * fio), .5, 1.35)[..., None]; c = np.where(ve[..., None], pat, c); r = np.where(ve, .72, np.clip(.38 + .16 * ry + .12 * (1 - o[..., 0]), .28, .65)); return dict(mapa=(np.clip(c, 0, 1).astype(np.float32), n, np.stack([o[..., 0], r, 1. - ve], -1).astype(np.float32)))


FAZ = dict(faixas=faixas, timpano=timpano, ritos=ritos, coroa=coroa, telha=telha)


def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ if os.path.exists(os.path.join(DIR, k + '.pkl'))}; A = np.zeros((H, W, 3), np.float32) + .5; N = np.zeros((H, W, 3), np.float32) + [0, 0, 1]; O = np.zeros((H, W, 3), np.float32) + [1, .6, 0]
    if 'faixas' in d: P.tex('romano-rito', *leves(*d['faixas']['mapa'], .7, 1.5), heroi=True, q=dict(a=66, n=42, o=30)); P.d['trims'].update(d['faixas']['trims'])
    for k in ('timpano', 'ritos', 'coroa'):
        for n, m in d.get(k, {}).get('mapas', {}).items(): x, y, w, h = LUG[n]; g = np.s_[y:y + h, x:x + w]; A[g], N[g], O[g] = m
        for n, l in d.get(k, {}).get('modelos', {}).items(): P.modelo(n, 'romano-templo', l)
    P.tex('romano-templo', *leves(A, N, O, .8, 1.5), heroi=True, q=dict(a=62, n=38, o=28))
    if 'telha' in d: P.tex('romano-telha-bronze', *leves(*d['telha']['mapa'], .8, 1.4), q=dict(a=58, n=38, o=28)); P.tile('telha-templo', 'romano-telha-bronze', (1.68, 1.65))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); leva = '--grava' in sys.argv or '--pesa' in sys.argv
    for nome in args or ([] if leva else list(FAZ)):
        t = time.time(); d = FAZ[nome](); RASC or pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb')); print('%s: %.0f s' % (nome, time.time() - t), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True)
        for k, v in ([(nome, d['mapa'])] if 'mapa' in d else list(d.get('mapas', {}).items())): ver(v, os.path.join(DIR, ('r-' if RASC else '') + k + '.png'))
    if leva: P = Pacote('romano'); monta(P); P.grava(sufixo='-5', pasta=None if '--grava' in sys.argv else DIR)
