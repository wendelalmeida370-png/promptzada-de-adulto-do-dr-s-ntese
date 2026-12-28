# romano_moldura: the frame, the back and the medallion of the Romans — white marble veined with grey, a laurel climbing a groove of porphyry,
# beads and leaves, rosettes of gold; the back: the eagle in its wreath on a disc of porphyry; the medallion: a coin's rim of laurel round wine.
#   py.sh oficina/povos/romano_moldura.py moldura verso medalha       (each writes its files and its look)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
os.environ.setdefault('NOBRE_RASCUNHO', os.path.join(RASCUNHO, 'romano', 'oficina'))
from romano_plano import (lasca, haste, dourado, acanto, flor, torno, festao, fitas, aguia, talha, deita, mo_fita, nuv, marmore, rocha, veios,
                          MARMORE, PORF, SERP, AMAR, OURO, PURP, OURO_ASP)
from scipy import ndimage as nd

BRANCO, VEIO, NUVEM = '#e3e5e6', '#474c57', '#bfc3c9'
via = lambda P: mo.via(P, True)


def lamina(w, h, W, H, seed=1, passo=.55, forca=.75, ss=2, cor=BRANCO, asp=.36):
    """A slab of the white marble, bare, ready for the chisel (relevo.Folha, nothing wraps round)."""
    F = Folha(w, h, W / w, ss, False, False, cor, asp, seed, W=W, H=H)
    c, r = marmore(H, W, W / w, cor, VEIO, NUVEM, seed, passo, forca, .024, asp=asp, nuv=.75)
    F.c, F.r = np.clip(up2(F, c), 0, .80), up2(F, r)
    return talha(F)


def em_metal(F, desenha, cor=OURO, asp=OURO_ASP):
    """What is carved by `desenha` in the bare stone comes out of gold instead."""
    nua, U = F.nua, F.U; F.nua = np.broadcast_to(lin(hexa(cor)), nua.shape); F.U = np.zeros_like(U); desenha()
    m = F.U > .5; ouro = m & (np.abs(F.c - lin(hexa(cor))).max(-1) < .30); F.m = np.where(m, ouro * 1., F.m); F.r = np.where(ouro, asp, F.r)
    F.nua = nua; F.U = np.maximum(F.U, U)


def corre(P, passo):
    """Points every `passo` metres along a line: [(point, its angle)]."""
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(2, int(round(s[-1] / passo)))
    o = []
    for i in range(n):
        u = (i + .5) / n * s[-1]; q = np.array([np.interp(u, s, P[:, k]) for k in (0, 1)]); e = np.array([np.interp(u + .002, s, P[:, k]) for k in (0, 1)]) - np.array([np.interp(u - .002, s, P[:, k]) for k in (0, 1)])
        o.append((q, atan2(e[1], e[0])))
    return o


def contas(F, P, r, passo, base=0., cor=None, metal=0, par=1):
    """Bead and reel along a line."""
    for i, (q, a) in enumerate(corre(P, passo)):
        if par and i % 2: [lasca(F, mo.poe([(-r * .22, -r), (r * .22, -r), (r * .22, r), (-r * .22, r)], *(q + np.array([cos(a), sin(a)]) * r * k), a), r * .7, r * .3, cor, base, 'redondo', metal=metal, tom=.02, fresta=.0008) for k in (-.55, .55)]
        else: lasca(F, mo.poe(mo.poe([(r * 1.5 * cos(t), r * sin(t)) for t in np.linspace(0, 2 * pi, 20, endpoint=False)]), *q, a), r, r, cor, base, 'redondo', metal=metal, tom=.02, fresta=.001)


def folhas(F, P, larg, passo, base=0., lado=1, cor=None, metal=0):
    """A run of water leaves with their darts, their feet on the line P, pointing to `lado`."""
    for q, a in corre(P, passo): 
        g = a + lado * pi / 2; w = passo * .46
        D = [(0, 0), (larg * .95, 0)]; D = mo.poe(D, *(q + np.array([cos(a), sin(a)]) * passo / 2), g); haste(F, D, [passo * .16, passo * .05], None, cor, base - .0006, metal, tom=.02, fresta=.001)
        L = mo.poe(mo.curva([(0, -w * .7), (larg * .35, -w), (larg * .72, -w * .72), (larg, 0), (larg * .72, w * .72), (larg * .35, w), (0, w * .7)], 5), *q, g)
        lasca(F, L, larg * .22, w * .8, cor, base, 'folha', [(mo.poe([(larg * .05, 0), (larg * .85, 0)], *q, g), [w * .30, w * .05])], .7, metal=metal, tom=.04, fresta=.0014)


def ramo_louro(F, P, L, base=0., cor=None, passo=.62, abre=.50, talo=.0045, bagas=OURO, metal=0, tons=None, larg=.36, seed=4):
    """A branch of laurel along a line: its stem, leaves by pairs lapping the next, berries of gold in their axils."""
    r = np.random.default_rng(seed); N = corre(P, L * passo); haste(F, P, talo, None, cor, base + .001, metal)
    for i, (q, a) in enumerate(N):
        for l in (1, -1):
            g = a + l * abre * r.uniform(.85, 1.15); e = L * r.uniform(.92, 1.08); c = mo.poe(mo.bez((0, 0), (e * .3, -l * e * .05), (e * .7, l * e * .02), (e, l * e * .10), 14), *q, g)
            w = np.interp(np.linspace(0, 1, 14), [0, .18, .5, .8, 1], [.12, .62, 1., .62, .02]) * e * larg
            lasca(F, mo_fita(c, w), .0042, e * .13, tons[r.integers(len(tons))] if tons else cor, base + .002 + .0008 * (l > 0), 'folha', [(c[1:-2], [e * .05, e * .02])], .55, metal=metal, tom=.03 if metal else .07, fresta=.0014, sombra=.55)
        if bagas and i % 2 == 0: [lasca(F, (*(q + mo.poe([(L * .10, l * L * .20)], g=a)[0]), L * .075), L * .07, L * .07, bagas, base + .005, 'redondo', metal=1, tom=.02, fresta=.001) for l in (1, -1)]


def roseta(F, x, y, R, base=0., tipo=0, g=.2):
    em_metal(F, lambda: flor(F, x, y, R, tipo, g, base, R * .30))


def degrau(F, forma, dz):
    """The area of a shape raised or sunk whole, a hair of slope at its lip."""
    m = F.mascara(lambda c, p: c.drawPath(forma, p)); F.z += borra(m, .0008 * F.px, False, False) * dz; return m


def filete(F, forma, w, alto, cor=None, metal=0, base=None):
    """A half-round moulding along an outline."""
    s = traco(w); m = F.mascara(lambda c, p: c.drawPath(forma, s)); d = np.clip(F.dist(m, teto=w) / (w / 2), 0, 1); b = m > .5
    F.z = np.where(b, (0 if base is None else base) + np.sqrt(np.maximum(1 - (1 - d) ** 2, 0)) * alto, F.z); F.U = np.maximum(F.U, m)
    if cor: F.c += (lin(hexa(cor)) - F.c) * m[..., None]
    else: F.c += (F.nua - F.c) * m[..., None]
    F.m = np.where(b, metal, F.m); F.r = np.where(b, OURO_ASP if metal else .34, F.r); return m


def porfiro(F, m, calmo=.0, seed=5, asp=.24):
    """Porphyry laid where m is; calmo: how much its crystals are quietened (letters stand on it)."""
    c0 = F.c.copy(); deita(F, m, 'porfiro', seed, asp=asp)
    if calmo: F.c += (lin(hexa(PORF)) * 1.0 - F.c) * (m * calmo)[..., None]


def fecha(F, po=.42, qu=.16, raios=(.003, .008, .022, .05)):
    """The hand and the dust, then the pictures."""
    F.mao(.00025, .03); F.gasta('#5d5248', po, qu, .010); F.c = np.clip(F.c, 0, .82); a, n, o = F.assa(raios=raios); z = F.z.reshape(F.H, F.ss, F.W, F.ss).mean((1, 3)); return [a, n, o, z]


# ------------------------------ the frame ------------------------------
W0, W1, V0, V1 = .0635, .9365, .3535, 1.3365                          # (the window, a hair inside JANELA)


def janela_(e=0., r=.050):
    """The window: a rectangle whose four corners are bitten by a quarter of a circle, where the rosettes sit. e: grown by so much."""
    x0, y0, x1, y1 = W0 - e, V0 - e, W1 + e, V1 + e; r = r - e * .4; q = np.linspace(0, pi / 2, 14); P = []
    for cx, cy, a in ((x0, y0, pi / 2), (x1, y0, pi), (x1, y1, 3 * pi / 2), (x0, y1, 0)): P += [(cx + r * cos(a - t), cy + r * sin(a - t)) for t in q]
    return P


def placa(x0, y0, x1, y1, r=.012): p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r); return p


def moldura():
    F = lamina(1., 1.4, 800, 1120, 11, .34, 1.); X = ((np.arange(F.nx) + .5) / F.px)[None]; Y = (F.ny - .5 - np.arange(F.ny))[:, None] / F.py
    de = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1.4 - Y))
    F.z += np.interp(de, [0, .002, .005, .009, .0095, .0125, .013], [-.006, .001, .004, .003, -.003, -.003, .0015]).astype(np.float32)   # (the outer round and its quirk)
    jan = via(janela_()); J = F.mascara(lambda c, p: c.drawPath(jan, p)); arde = []
    # the two channels of porphyry, and the laurel that climbs each
    canais = [placa(a, .072, b, 1.328, .003) for a, b in ((.0145, .0435), (.9565, .9855))]
    for c_ in canais: m = degrau(F, c_, -.0045); F.U = np.maximum(F.U, 0); porfiro(F, m, .25)
    U0 = F.U.copy(); F.U[:] = 0
    for x, s in ((.029, 1), (.971, 2)): ramo_louro(F, [(x, .078), (x, .70), (x, 1.318)], .036, -.0035, None, .68, .42, seed=s, larg=.31)
    folha_ = F.U.copy(); F.U = np.maximum(F.U, U0)
    # the bead round the window and the fillet of metal within it
    porta = janela_(.0135); contas(F, [(W0 - .0135, V0 + .06), (W0 - .0135, V1 - .06)], .0030, .0142, .0015); contas(F, [(W1 + .0135, V0 + .06), (W1 + .0135, V1 - .06)], .0030, .0142, .0015)
    # above: leaves under a round, and the foot
    folhas(F, [(.93, 1.3865 - .0010), (.07, 1.3865 - .0010)], .0245, .0215, .0015, 1); contas(F, [(.11, 1.3515), (.89, 1.3515)], .0030, .0142, .0015)
    fil = filete(F, via(janela_(.0035)), .0080, .0065, OURO, 1, .001)
    # the plates
    n0, n1 = placa(.0665, .2320, .9335, .3400, .010), placa(.0665, .0720, .9335, .2050, .010)
    for p, dz in ((n0, -.0025), (n1, -.0030)):
        m = degrau(F, p, dz)
        if p is n0: F.c += (lin(hexa('#ece9e2')) - F.c) * (m * .82)[..., None]; F.r += (.30 - F.r) * m
        else: porfiro(F, m, .84, 7, .26)
    filete(F, placa(.0620, .2275, .9380, .3445, .013), .0060, .0042, None, 0, .0010); filete(F, placa(.0620, .0675, .9380, .2095, .013), .0060, .0042, None, 0, .0010)
    filete(F, placa(.0725, .0780, .9275, .1990, .006), .0022, .0014, OURO, 1, -.0030); filete(F, placa(.0725, .2380, .9275, .3340, .006), .0020, .0010, '#8a2b2f', 0, -.0025)
    # corners: blocks with their rosettes; the bitten corners of the window with a smaller one
    for x in (.030, .970):
        for y in (.0365, 1.3635): roseta(F, x, y, .0225, .0015, 0)
    for x, y in ((W0 + .010, V0 + .010), (W1 - .010, V0 + .010), (W0 + .010, V1 - .010), (W1 - .010, V1 - .010)): roseta(F, x, y, .0205, .001, 1, .3)
    # the setting of the gem, between two sprigs
    gx, gy, gr = PEDRA_RARA; U0 = F.U.copy()
    for l in (1, -1): ramo_louro(F, mo.curva([(gx + l * .040, gy), (gx + l * .12, gy + .003), (gx + l * .22, gy - .001)], 10), .034, .0005, None, .62, .42, seed=8 + l)
    [contas(F, [(gx + l * .265, gy), (gx + l * .435, gy)], .0036, .0170, .0015) for l in (1, -1)]
    dourado(F, (gx, gy, gr + .0055), .0075, .006, .000); lasca(F, (gx, gy, gr - .0015), .004, .006, '#3a1418', -.0045, 'concha')
    [dourado(F, (gx + (gr + .0048) * cos(a), gy + (gr + .0048) * sin(a), .0030), .003, .003, .0060) for a in np.linspace(0, 2 * pi, 8, endpoint=False) + pi / 8]
    # what glows: the porphyry behind the laurel, the quirk outside the fillet, the thread of the lower plate, the hearts of the rosettes
    m = folha_ > .35; arde += canais
    q = fecha(F); return q, jan, arde, folha_


def faz_moldura():
    q, jan, arde, folha_ = moldura(); fio = skia.Path()
    s = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=.0035)
    for p in (via(janela_(.0095)), placa(.0725, .0780, .9275, .1990, .006), placa(.0665, .2320, .9335, .3400, .010)): o = skia.Path(); s.getFillPath(p, o); arde.append(o)
    arde += [bola(x, y, .0055) for x in (.030, .970) for y in (.0365, 1.3635)] + [bola(*PEDRA_RARA)]
    p = grava_moldura(q, 'romano', jan, arde)
    # (the leaves stand before the fire: they are taken out of the glow)
    f = os.path.join(JOGO, 'arte', 'molduras', 'romano-m.png'); a = np.asarray(Image.open(f)).copy(); k = folha_.reshape(1120, 2, 800, 2).mean((1, 3))
    a[..., 1] = np.uint8(a[..., 1] * (1 - np.clip(k, 0, 1))); Image.fromarray(a).save(f, optimize=True)
    return p


# ------------------------------ the back ------------------------------
def verso():
    F = lamina(1., 1.4, 800, 1120, 23, .34, 1.); cx, cy = .5, .7; X = ((np.arange(F.nx) + .5) / F.px)[None]; Y = (F.ny - .5 - np.arange(F.ny))[:, None] / F.py
    de = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1.4 - Y)); F.z += np.interp(de, [0, .002, .005, .009, .0095, .0125, .013], [-.006, .001, .004, .003, -.003, -.003, .0015]).astype(np.float32)
    # stones let into the slab: green for the field, giallo for the four corners, porphyry for the great disc
    campo = skia.Path(placa(.052, .052, .948, 1.348, .004)); disco = lambda r: via(bola(cx, cy, r, n=160))
    m = degrau(F, campo, -.0030); deita(F, m, 'serpentina', 3, asp=.22)
    for x, y, a in ((.052, .052, 0), (.948, .052, pi / 2), (.948, 1.348, pi), (.052, 1.348, 3 * pi / 2)):
        q = via([(x, y)] + [(x + .30 * cos(t), y + .30 * sin(t)) for t in np.linspace(a, a + pi / 2, 40)]); m = F.mascara(lambda c, p: c.drawPath(q, p)); deita(F, m, 'amarelo', 4, asp=.22)
        filete(F, via([(x + .30 * cos(t), y + .30 * sin(t)) for t in np.linspace(a, a + pi / 2, 40)] + [(x + .299 * cos(t), y + .299 * sin(t)) for t in np.linspace(a + pi / 2, a, 40)]), .012, .0040, None, 0, -.003)
        s = np.array([1 if x < .5 else -1, 1 if y < .7 else -1])
        em_metal(F, lambda: acanto(F, x + s[0] * .012, y + s[1] * .012, .235, atan2(s[1], s[0]) - pi / 2, .40, lob=3, dedos=5, base=-.002, alto=.007, ponta=1.0))
        roseta(F, x + s[0] * .030, y + s[1] * .030, .030, .006, 0)
    filete(F, campo, .010, .0050, OURO, 1, 0.)
    contas(F, [(.031, .06), (.031, 1.34)], .0052, .0245, .001); contas(F, [(.969, .06), (.969, 1.34)], .0052, .0245, .001); contas(F, [(.06, .031), (.94, .031)], .0052, .0245, .001); contas(F, [(.06, 1.369), (.94, 1.369)], .0052, .0245, .001)
    m = F.mascara(lambda c, p: c.drawPath(disco(.430), p)); F.c += (F.nua - F.c) * m[..., None]; F.z = np.where(m > .5, .001, F.z); F.m[m > .5] = 0; F.r += (.34 - F.r) * m
    t = np.linspace(0, 2 * pi, 200); folhas(F, np.stack([cx + .398 * np.cos(t), cy + .398 * np.sin(t)], 1), .026, .0357, .001, -1)
    filete(F, disco(.430), .009, .0075, OURO, 1, .001); m = degrau(F, disco(.386), -.0050); porfiro(F, m, .15, 5, .20); filete(F, disco(.388), .008, .0060, OURO, 1, -.001)
    # the wreath, tied below, and the eagle upon the thunderbolt
    for l in (1, -1): em_metal(F, lambda: ramo_louro(F, [(cx + l * .318 * sin(a), cy - .318 * cos(a)) for a in np.linspace(.10, pi - .16, 60)], .088, -.004, None, .40, .46, .008, None, larg=.40, seed=5 + l))
    [lasca(F, (cx + l * .318 * sin(a) + .02 * cos(3 * a), cy - .318 * cos(a), .0085), .008, .008, '#8d2030', .004, 'redondo') for l in (1, -1) for a in np.linspace(.4, 2.8, 8)]
    fitas(F, cx, cy - .318, .10, .001, '#8d2030'); dourado(F, (cx, cy + .322, .017), .012, .016, .002)
    y0 = cy - .205
    for l in (1, -1):
        for a in (-.42, 0, .42): P = mo.bez((cx, y0), (cx + l * .055, y0 + a * .07), (cx + l * .13, y0 + a * .20), (cx + l * (.205 if a else .235), y0 + a * .13), 14); em_metal(F, lambda: haste(F, P, [.034, .026, .019, .003], .012, None, -.003))
    em_metal(F, lambda: aguia(F, cx, y0 + .006, .470, .001, False, False)); return fecha(F, .5, .16, (.004, .010, .028, .06))


# ------------------------------ the medallion ------------------------------
def medalha():
    F = talha(Folha(.24, .24, 256 / .24, 4, False, False, OURO, OURO_ASP, 3, W=256, H=256)); F.m[:] = 1; c0 = .12; X = ((np.arange(F.nx) + .5) / F.px - c0)[None]; Y = (c0 - (np.arange(F.ny) + .5) / F.py)[:, None]; R = np.hypot(X, Y)
    F.z += np.interp(R, [0, .0775, .0778, .0822, .0830, .0840, .1045, .1055, .1092, .1120, .1125], [-.0060, -.0060, -.001, .0050, .0040, .0000, .0000, .0050, .0060, .000, -.004]).astype(np.float32)
    m = np.clip((.0782 - R) * F.px + .5, 0, 1); F.c += (lin(hexa('#5a1420')) - F.c) * m[..., None]; F.r += (.30 - F.r) * m; F.m[m > .5] = 0; F.z += (m * np.clip(R / .078, 0, 1) ** 3 * .0022)
    s = np.clip(1 - np.abs(R - .0943) / .0110, 0, 1); F.c *= (1 - .55 * np.clip(s * 4, 0, 1) * (m < .5))[..., None]   # (the bed of the laurel, dark)
    for l in (1, -1): em_metal(F, lambda: ramo_louro(F, [(c0 + l * .0943 * sin(a), c0 - .0943 * cos(a)) for a in np.linspace(.12, pi - .07, 50)], .0245, .0005, None, .46, .42, .0035, None, larg=.42, seed=2 + l))
    [lasca(F, (c0 + .0943 * sin(a), c0 - .0943 * cos(a), .0066), .006, .006, '#9c2433', .004, 'redondo', fresta=.0015) for a in (0, pi)]
    F.mao(.0002, .02); F.gasta('#4a3a26', .55, .20, .006); F.c = np.clip(F.c, 0, .85); a, n, o = F.assa(raios=(.002, .005, .012)); return [a, n, o, F.z.reshape(256, 4, 256, 4).mean((1, 3))]


if __name__ == '__main__':
    quais = [a for a in sys.argv[1:] if not a.startswith('--')] or ['moldura', 'verso', 'medalha']; import time as tm
    for k in quais: t = tm.time(); print(k, faz_moldura() if k == 'moldura' else grava_verso(verso(), 'romano') and 'ok' if k == 'verso' else grava_medalha(medalha(), 'romano') and 'ok', '%.0f s' % (tm.time() - t), flush=True)
