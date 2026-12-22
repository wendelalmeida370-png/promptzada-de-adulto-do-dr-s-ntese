# grego_porta: the leaf of the Greek hall's inner doors — «o marfim e o mar» (planos/vitrine.md §9): dark cypress in two framed
# panels bound with bronze; above, the sun coming out of the sea and an ivory dolphin leaping over it; below, the deep and its octopus.
#   VENV/bin/python arte/nobre/povos/grego_porta.py [--pesa | --grava]
# One face, 1.2 × 2.6 m, the hinge at x = 0, all of it on +z from the middle of the leaf: the engine makes the back and the edge (D-1283).
# Kept in $NOBRE_RASCUNHO (or the machine's scratch folder); --grava writes js/nobre-grego-4.js; --pesa writes it beside the draft.
import os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
from grego_plano import *
from grego_fora import pano_, longe, mapas, leves
import figura as fg

DIR = os.path.join(os.environ.get('NOBRE_RASCUNHO') or os.path.join(tempfile.gettempdir(), 'nobre-grego'), 'porta')
L, A, W, H = 1.2, 2.6, 472, 1024                      # (the leaf in metres and in pixels: 394 a metre)
CIPRESTE, BRONZE, BRONZE_C, MARFIM = '#4d2e1d', '#80552f', '#b07a45', '#eadcbd'
BAIXO, ALTO = (.15, .17, 1.05, .93), (.15, 1.21, 1.05, 2.43)   # (the two panels: x0, y0, x1, y1)


def tabua(F, m, deita, seed, cor=CIPRESTE):
    """Cypress inside a mask: growth lines that waver along the board, pores, a board's own tone. → its grain, a height for where the wood stays bare."""
    y, x = np.mgrid[0:F.ny, 0:F.nx].astype(np.float32); y, x = (F.ny - .5 - y) / F.py, (x + .5) / F.px; a, l = (y, x) if deita else (x, y)  # (a across the grain, l along it)
    def fio(passo, estica, s):  # (a noise drawn out along the grain)
        g = ruido(max(8, F.ny // (1 if deita else estica)), max(8, F.nx // (estica if deita else 1)), max(1.6, passo * F.px), s, 3, wx=False, wy=False); return nd.zoom(g, (F.ny / g.shape[0], F.nx / g.shape[1]), order=1)
    t = fio(.10, 12, seed); v = a * 62 + t * 5.5 + .35 * np.sin(l * 2.1 + seed); anel = (v % 1.); anel = np.where(anel < .82, anel / .82, (1 - anel) / .18)  # (a slow swelling, a quick dark line)
    p = fio(.0022, 26, seed + 5); k = 1 + .34 * (anel - .55) + .17 * p + .16 * fio(.05, 20, seed + 9); F.c += (lin(hexa(cor)) * k[..., None] - F.c) * m[..., None]; F.r += (.46 - .07 * anel + .04 * p - F.r) * m; return (-.0009 * (1 - anel) - .0006 * np.maximum(-p, 0)) * m


def golfinho():
    """A dolphin at the top of its leap, 1 m from the beak to the flukes, turned to the right."""
    B = fg.Barro(); E = mo.bez((-.44, -.17), (-.27, .17), (.06, .23), (.30, .035), 22); r = np.interp(np.linspace(0, 1, 22), [0, .12, .30, .52, .72, .88, 1], [.017, .026, .056, .083, .082, .068, .050]); B.fio([(x, y, 0) for x, y in E], list(r), .030, 'corpo')
    B.elip((.265, .085, .005), (.083, .068, .060), -.62, .030, 'corpo')                                                                      # (the melon of its brow)
    B.cap((.325, .020, .008), (.435, -.075, .010), .030, .0135, .014, 'corpo'); B.cap((.300, -.002, .006), (.408, -.090, .008), .022, .0105, .010, 'corpo')   # (the beak: two jaws)
    B.tira((.352, -.041, .034), (.080, .0030, .020), -.74, .004)                                                                             # (its smile)
    B.tira((.258, .050, .066), (.0235, .0185, .010), -.3, .008); B.elip((.258, .050, .056), (.0125, .0115, .0100), 0, .0015, 'olho')
    asa = lambda pts, r, ch, k=.012: B.fio([(x, y, z) for (x, y), z in zip(mo.curva([q[:2] for q in pts], 6), np.interp(np.linspace(0, 1, 6 * (len(pts) - 1) + 1), np.linspace(0, 1, len(pts)), [q[2] for q in pts]))], r, k, 'nadadeira', ch)
    asa([(.020, .170, 0), (-.030, .238, 0), (-.090, .280, 0), (-.150, .285, 0)], [.050, .034, .017, .003], .40)                                       # (the fin of the back, swept)
    asa([(.170, .030, .056), (.140, -.050, .078), (.085, -.112, .086), (.020, -.145, .080)], [.030, .030, .018, .003], .34)                          # (the one before us)
    asa([(-.425, -.150, 0), (-.485, -.118, .010), (-.535, -.060, .012), (-.560, .010, .006)], [.016, .030, .019, .003], .36); asa([(-.430, -.160, 0), (-.452, -.222, .010), (-.440, -.285, .010), (-.405, -.335, .004)], [.016, .030, .019, .003], .36)   # (the flukes, one sickle)
    return B


def polvo():
    """An octopus that fills 0.84 × 0.70 m: the mantle leaning, two eyes that look, eight arms that wind, their suckers in rows."""
    B = fg.Barro(); B.elip((-.022, .185, .012), (.098, .128, .078), .16, .05, 'corpo'); B.elip((0, .070, .022), (.070, .062, .066), 0, .05, 'corpo'); g = np.random.default_rng(6)
    for s in (-1, 1): B.elip((s * .050, .062, .066), (.032, .030, .024), 0, .016, 'corpo'); B.elip((s * .053, .060, .087), (.0165, .0125, .0085), s * -.25, .002, 'olho')
    bracos = [((.05, .045), (.16, .035), (.23, .10), (.262, .185), .062, 1.45, 1), ((.055, .010), (.18, -.045), (.26, -.03), (.322, .010), .060, 1.35, 1), ((.045, -.020), (.14, -.10), (.21, -.17), (.292, -.170), .066, 1.40, -1), ((.018, -.030), (.030, -.13), (.055, -.20), (.108, -.255), .052, 1.30, -1)]
    for s in (1, -1):
        for i, (a, b, c, d, R, volta, gira) in enumerate(bracos):
            j = lambda q, k=.012: (q[0] * s + g.uniform(-k, k), q[1] + g.uniform(-k, k)); R_ = R * g.uniform(.90, 1.08); d_ = j(d); t0 = np.array([d_[0] - c[0] * s, d_[1] - c[1]]); t0 = t0 / np.hypot(*t0); lado = gira * s   # (the spiral takes the line up where the arm leaves it, turning to one side)
            n = np.array([-t0[1], t0[0]]) * lado; ce = np.array(d_) + n * R_; a0 = np.arctan2(*(np.array(d_) - ce)[::-1]); esp = mo.espiral(ce[0], ce[1], R_, R_ * .16, a0, volta * lado, 46); P = np.vstack([mo.bez(j(a, .003), j(b), np.array(d_) - t0 * .075, d_, 18)[:-1], esp]); q = np.linspace(0, 1, len(P)); w = .031 * (1 - q) ** .85 + .0055; z = .030 + .022 * np.sin(q * np.pi * 2.2 + i) ** 2 * (1 - q)
            B.fio([(x, y, zz) for (x, y), zz in zip(P, z)], list(w), .010, 'braco'); arco = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); u = .055
            while u < arco[-1] - .012:  # (the suckers, on the inner side of the turn, smaller to the tip)
                x, y = np.interp(u, arco, P[:, 0]), np.interp(u, arco, P[:, 1]); ww = np.interp(u, arco, w); e = 1e-3; T = np.array([np.interp(u + e, arco, P[:, 0]) - x, np.interp(u + e, arco, P[:, 1]) - y]); T /= max(np.hypot(*T), 1e-9); c_ = np.array([x, y]) + np.array([-T[1], T[0]]) * lado * ww * .42; rr = ww * .34
                B.elip((c_[0], c_[1], np.interp(u, arco, z) + ww * .86), (rr, rr, rr * .55), 0, .0015, 'ventosa'); u += max(.0115, ww * .86)
    return B


def redondo(B, px, folga=.02, cinzel=None):
    """A heap of clay → Peca with its true roundness (fg.molda presses it flat, as a frieze wants: here one is close enough to touch it)."""
    C = [B._caixa(q) for q in B.p if q[0] != 'fora']; lo = np.min([c[0] for c in C], 0) - folga; hi = np.max([c[1] for c in C], 0) + folga; D, T = B.ver(px, lo[0], lo[1], int((hi[0] - lo[0]) * px), int((hi[1] - lo[1]) * px)); m = np.isfinite(D); h = np.where(m, D - np.percentile(D[m], .5), 0)
    tags = B.tags(T)
    if cinzel is not None:  # (what the chisel writes on the bronze: metres over the clay, and where the gold goes)
        ys, xs = np.mgrid[0:m.shape[0], 0:m.shape[1]]; add, ouro = cinzel(lo[0] + (xs + .5) / px, lo[1] + (m.shape[0] - ys - .5) / px); so = m & tags.get('corpo', m); h = h + add * so; tags['ouro'] = so & ouro
    return fg.Peca(np.maximum(h, 0).astype(np.float32), m, tags, lo[0], lo[1], px)


def aneis(x, y):
    """The rings of the octopus's skin, chased and gilded, bigger on the crown and smaller toward the eyes; and the folds between them."""
    a = np.zeros(x.shape, np.float32); g = np.zeros(x.shape, bool)
    for cx, cy, r in ((-.024, .232, .0185), (-.066, .206, .0135), (.022, .214, .0145), (-.030, .180, .0125), (.012, .166, .0100), (-.070, .160, .0100), (-.030, .137, .0085), (.042, .172, .0080), (.010, .131, .0070)):
        d = np.hypot(x - cx, y - cy); a += .0034 * np.exp(-((d - r) / (r * .20)) ** 2) - .0022 * np.exp(-(d / (r * .62)) ** 4) + .0030 * np.exp(-(d / (r * .26)) ** 2); g |= (np.abs(d - r) < r * .27) | (d < r * .30)
    return a, g


def folha():
    F = Folha(L, A, 394, 3, em_x=False, W=W, H=H, seed=41, cor=CIPRESTE, asp=.46); R = lambda *b: F.mascara(lambda c, p: mo.ret(c, p, *b)); ou = lambda q, a, l, jeito='redondo', k=1.: (F.poe(q, a, jeito, l, 'soma'), F.pinta(q, OURO, k, OURO_ASP, 1))
    br = lambda q, a, l, jeito='chanfro', cor=BRONZE: (F.poe(q, a, jeito, l, 'soma'), F.pinta(q, cor, 1, .40, 1))
    # the boards: two upright stiles from foot to head, three rails between them
    F.z += .030; montante = np.clip(R(0, 0, .15, A) + R(1.05, 0, L, A), 0, 1); grao = tabua(F, montante, False, 3) + tabua(F, 1 - montante, True, 8); liso = np.clip(R(*ALTO) + R(*BAIXO) + R(.018, .02, L - .018, .135) + R(.018, .965, L - .018, 1.175) + R(.018, 2.465, L - .018, 2.58), 0, 1); F.z += grao * (1 - liso)
    for x in (.15, 1.05): F.cava(R(x - .0016, 0, x + .0016, A), .0035, 'reto')
    # the panels: a step, a gilded cord, a hollow, the ground (never thinner than 1.6 cm: the leaf's own thickness — D-1283)
    chao = {}
    for nome, b, cor in (('alto', ALTO, '#1f4a82'), ('baixo', BAIXO, '#143058')):
        q = R(*b); d = F.dist(q, teto=.07); F.z -= np.interp(d, [0, .010, .018, .030, .046, .052], [0, .003, .013, .008, .010, .014]) * (q > .5); F.pinta(q * (d < .018), BRONZE, 1, .42, 1); g = (q > .5) * (d > .046); chao[nome] = g.astype(np.float32)
        F.pinta(chao[nome], cor, .96, .60); x0, y0, x1, y1 = b; i = .024; nx, ny = int(round((x1 - x0 - 2 * i) / .027)), int(round((y1 - y0 - 2 * i) / .027))
        ou(F.mascara(lambda c, p: [mo.disco(c, p, x, y, .0092) for x in np.linspace(x0 + i, x1 - i, nx + 1) for y in (y0 + i, y1 - i)] + [mo.disco(c, p, x, y, .0092) for y in np.linspace(y0 + i, y1 - i, ny + 1) for x in (x0 + i, x1 - i)]), .0085, .0092)
    F.z += ruido(F.ny, F.nx, .030 * F.px, 71, 3, wx=False, wy=False) * .0007 * liso; n2 = ruido(F.ny, F.nx, .045 * F.px, 72, 4, wx=False, wy=False)  # (gesso and beaten bronze: the hand, not the tree)
    yy = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; n = ruido(F.ny, F.nx, .10 * F.px, 17, 3, wx=False, wy=False)
    # above: the sky clearer toward the sea's edge, the sun half out of it, the water
    mar = ALTO[1] + .315; k = np.clip((yy - mar) / (ALTO[3] - mar), 0, 1); F.pinta(chao['alto'] * (yy > mar) * (1 - k) ** 1.6, '#5f8fb8', .62); F.pinta(chao['alto'] * (yy <= mar), '#10264a', .85, .5); F.c *= (1 + n * .10 * (chao['alto'] + chao['baixo']))[..., None]; ceu = chao['alto'] * (yy > mar)
    for par, al in ((1, .0045), (0, .0075)): ou(F.mascara(lambda c, p: mo.sol(c, p, .60, mar, .52, 18, 0, par, .40, .80)) * ceu, al, .006, 'chanfro')
    ou(F.mascara(lambda c, p: mo.sol(c, p, .60, mar, .52, 18, 0, 3, .40, .80)) * ceu, .002, .002); s = F.mascara(lambda c, p: mo.disco(c, p, .60, mar, .188)) * ceu; ou(s, .016, .070); an = F.mascara(lambda c, p: c.drawCircle(.60, mar, .172, traco(.007))) * ceu; F.cava(an, .0025, 'redondo', .0035)
    def ondas(y0, y1, n_, dx): return F.mascara(lambda c, p: (c.save(), c.translate(ALTO[0] + dx, 0), mo.onda(c, p, ALTO[2] - ALTO[0], y0, y1, n_), c.restore())) * chao['alto']
    a = ondas(mar - .125, mar + .020, 6, .055); F.poe(a, .010, 'redondo', .011, 'soma'); F.pinta(a, '#7fb0c4', .92, .42); b = ondas(mar - .275, mar - .085, 5, -.02); F.z = np.where(b > .5, .0165, F.z); F.poe(b, .018, 'redondo', .014, 'soma'); F.pinta(b, MARFIM, .95, .40)
    e = .78; P = fg.molda(golfinho(), F.px * e); fg.Cena(F).por(P, .632, mar + .395, e, .042, .010, {'corpo': (MARFIM, 1, .34, 0), 'nadadeira': (OURO, 1, .33, 1), 'olho': ('#1d1612', 1, .25, 0)}, ref=P.h[P.m].max())
    for par, cor, al, me in ((0, '#6f7d4e', .006, 0), (1, '#93a06a', .009, 0), (2, OURO, .012, 1), (3, OURO, .006, 1)): q = F.mascara(lambda c, p: mo.guirlanda(c, p, .225, .975, 2.368, .110, .086, par)) * chao['alto'] * (F.z < .040); F.poe(q, al, 'folha' if par < 2 else 'redondo', .010, 'soma'); F.pinta(q, cor, .95, .45 if not me else OURO_ASP, me)
    # below: the deep, the octopus in bronze with ivory suckers, a few bubbles and two shells
    P = redondo(polvo(), F.px, cinzel=aneis); fg.Cena(F).por(P, .60, (BAIXO[1] + BAIXO[3]) / 2 - .005, 1., .052, .002, {'corpo': (BRONZE_C, 1, .36, 1), 'braco': (BRONZE_C, 1, .36, 1), 'ventosa': (MARFIM, 1, .36, 0), 'olho': (MARFIM, 1, .28, 0), 'ouro': (OURO, 1, OURO_ASP, 1)}, ref=P.h[P.m].max())
    pup = F.mascara(lambda c, p: [mo.oval(c, p, .60 + s * .053, (BAIXO[1] + BAIXO[3]) / 2 + .055, .0085, .0038) for s in (-1, 1)]); F.pinta(pup, '#1d1612', 1, .25, 0); F.cava(pup, .002, 'redondo', .003)
    bolhas = F.mascara(lambda c, p: [mo.disco(c, p, x, y, r) for x, y, r in ((.262, .828, .012), (.300, .796, .008), (.266, .762, .006), (.938, .832, .013), (.902, .800, .008), (.940, .770, .006))]) * chao['baixo']; F.poe(bolhas, .007, 'redondo', .011, 'soma'); F.pinta(bolhas, MARFIM, .9, .3)
    # the bronze: a plate on each rail, its nails with gilded heads; on the middle one the running spirals
    trava = [(.02, .135), (.965, 1.175), (2.465, 2.58)]
    for y0, y1 in trava: q = R(.018, y0, L - .018, y1); br(q, .0045, .004); F.c *= (1 + n2 * .30 * q)[..., None]; F.r = np.clip(F.r + n2 * .12 * q, .05, 1)
    for y in (.0775, 2.5225): ou(F.mascara(lambda c, p: [mo.disco(c, p, x, y, .0215) for x in np.linspace(.075, L - .075, 8)]), .017, .0215)
    ou(F.mascara(lambda c, p: (c.save(), c.clipRect(skia.Rect.MakeLTRB(.15, .97, .985, 1.17)), c.translate(.15, 0), mo.espirais(c, p, .84, .990, 1.150, 6, .0105), c.restore())), .0055, .005); ou(F.mascara(lambda c, p: [mo.disco(c, p, .15 + .07 + i * .14, 1.07, .0125) for i in range(6)]), .007, .0125)
    ou(F.mascara(lambda c, p: [mo.disco(c, p, .085, y, .0165) for y in (1.005, 1.135)]), .013, .0165)
    for y in list(np.linspace(.27, .83, 4)) + list(np.linspace(1.32, 2.32, 6)): ou(F.mascara(lambda c, p: [mo.disco(c, p, x, y, .0140) for x in (.072, L - .072)]), .011, .014)
    # the handle: a shell of bronze and its ring, by the free edge
    X, Y = 1.092, 1.082
    for par, al in ((0, .009), (1, .013)): br(F.mascara(lambda c, p: mo.palmeta(c, p, X, Y - .040, .100, 11, 0, 3.2, .5, .22, par)), al, .008, 'folha', BRONZE_C)
    ou(F.mascara(lambda c, p: mo.disco(c, p, X, Y - .020, .023)), .030, .023); an = F.mascara(lambda c, p: c.drawCircle(X, Y - .078, .052, traco(.0165))); F.z = np.where(an > .5, np.maximum(F.z, .052), F.z); F.poe(an, .017, 'redondo', .0083, 'soma'); F.pinta(an, OURO, 1, .28, 1)
    # time: the hollows dark, the edges rubbed, a little green in the bronze's corners
    fu = F.fundos(.016); F.c *= (1 - .60 * fu)[..., None]; F.r = np.clip(F.r + fu * .25, .05, 1); qu = F.quinas(.005) * .45; F.c = F.c + (np.minimum(F.c * 1.6, 1) - F.c) * qu[..., None]; F.pinta(np.clip(fu * 1.3 - .7, 0, .35) * F.m, '#4f6f5c', .45)
    return F


def faz():
    F = folha(); mp = mapas(F, .008); uv = (.5 / 512, .5 / H, (W - .5) / 512, 1 - .5 / H); near = pano_(F, .008, .014, uv, None, 3000, meio=False); return dict(mapa=mp, lods=[near, longe(near, 520)])


if __name__ == '__main__':
    os.makedirs(DIR, exist_ok=True); arq = os.path.join(DIR, 'folha.pkl'); leva = '--grava' in sys.argv or '--pesa' in sys.argv
    if not leva or not os.path.exists(arq): t = time.time(); d = faz(); pickle.dump(d, open(arq, 'wb')); ver(d['mapa'], os.path.join(DIR, 'folha.png')); V = d['lods'][0][0]; print('folha: %.0f s, %s triângulos, z de %.3f a %.3f' % (time.time() - t, [len(l[3]) for l in d['lods']], V[:, 2].min(), V[:, 2].max()), flush=True)
    if leva:
        d = pickle.load(open(arq, 'rb')); P = Pacote('grego'); g = [np.concatenate([q, np.repeat(q[:, -1:], 512 - W, 1)], 1) for q in d['mapa']]; P.tex('porta', *leves(*g, .5, 1.2), q=dict(a=80, n=62, o=46)); P.modelo('folha-dentro', 'porta', d['lods']); P.grava(sufixo='-4', pasta=None if '--grava' in sys.argv else DIR)
