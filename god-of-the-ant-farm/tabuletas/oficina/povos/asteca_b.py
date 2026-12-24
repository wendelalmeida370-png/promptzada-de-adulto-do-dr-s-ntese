# asteca_b: ten tablets of the Aztec codex — the beasts, the heroes and the omens: Quetzalcoatl, Tonatiuh, Xolotl, the Jaguar warrior, the priest,
# Ahuizotl, Cipactli, Xiuhcoatl, the New Fire, the Eclipse. All drawn here, over the hand of the hall's mural; no codex and no stone is copied.
#   bash …/py.sh oficina/povos/asteca_b.py [key …] [--meio] [--folha]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import carta
from asteca_liso import *
from asteca_figuras import *
from asteca_gente import rosto, anda, escudo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asteca_a import fumaca, cravo, colar_, mao as mao_, cabelo as cabelo_

LN = .0036                                                            # (the brush's line, in the sheet's metres)
NOITE, INDIGO, AMEIXA, MILHO, FOGO, FOGO2, CAL = '#14283f', '#26365f', '#4b2446', '#f0bd3e', '#e2622a', '#f6a63a', '#f3ead4'
V = np.array


# ------------------------------ the hand ------------------------------
def direcao(P):
    """The way of a line at each of its points."""
    d = np.gradient(np.asarray(P, float), axis=0)
    return d / np.maximum(np.hypot(*d.T)[:, None], 1e-9)


def corpo(L, a, cor, z=.006, red=.008, omb=.03, ln=LN, som=None, luz=None, w=.02, dx=(-.5, .5), **k):
    """A flat colour shut in its line, with the scribe's second tone along the side away from the light, and a paler one toward it."""
    P = np.asarray(a, float); L.forma(P, cor, z, red, omb, linha=None, **k); F_ = np.vstack([P, P[:2]])
    with L.dentro(P):
        if som: L.mancha(mo.fita(F_ + V(dx) * w, w * 1.5, (0, 0)), som)
        if luz: L.mancha(mo.fita(F_ - V(dx) * w * .6, w * .7, (0, 0)), luz)
    if ln: L.risco(P, ln, TINTA)
    return P


def mosaico(L, a, box, passo, cores, z=.01, ln=LN * .45, seed=1, g=.0, alto=.0025):
    """Little stones set side by side inside an outline, no two of one tone."""
    r = np.random.default_rng(seed); x0, y0, x1, y1 = box
    with L.dentro(a):
        for j in range(int((y1 - y0) / passo) + 1):
            for i in range(int((x1 - x0) / passo) + 2):
                x = x0 + (i + .5 * (j % 2)) * passo; y = y0 + (j + .5) * passo; h = passo * .47; q = r.uniform(-.13, .13, (4, 2)) * passo
                L.forma(mo.poe(V([(-h, -h), (h, -h), (h, h), (-h, h)]) + q, x, y, g), cores[int(r.integers(len(cores)))], z, alto, passo * .25, linha=(ln, TINTA))


def franja(L, P, comp, larg, cores, z, lado=1, n=None, ang=0., ln=LN * .8, ponta=None, raque=None, curva_=0., cresce=None):
    """Feathers side by side along a line, square to it (lado: +1 to its left)."""
    P = np.asarray(P, float); D = direcao(P); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = n or int(s[-1] / (larg * .72))
    for i in list(range(0, n, 2)) + list(range(1, n, 2)):
        u = (i + .5) / n * s[-1]; b = V([np.interp(u, s, P[:, k]) for k in (0, 1)]); a = atan2(np.interp(u, s, D[:, 1]), np.interp(u, s, D[:, 0])) + lado * (pi / 2 + ang)
        K = comp * (cresce(i / max(n - 1, 1)) if cresce else 1); c = cores[i % len(cores)]
        pena(L, b, a, K, larg, c, z + .0008 * (i % 2), curva_, (ln, TINTA), ponta[i % len(ponta)] if ponta else None, raque or mix(c, TINTA, .45), .72, red=.004, omb=larg * .4)


def roda(L, x, y, r, n, comp, larg, cores, z, ln=LN * .8, ponta=None, raque=None, a0=0., arco=2 * pi, curva_=0., pd=.72):
    """A ring of plumes about a point, every other one under its neighbours."""
    ordem = list(range(0, n, 2)) + list(range(1, n, 2))
    for i in ordem:
        a = a0 + arco * i / (n if arco > 6.28 else n - 1); c = cores[i % len(cores)]
        pena(L, (x + cos(a) * r, y + sin(a) * r), a, comp * (1, .93)[i % 2], larg, c, z + .001 * (i % 2), curva_, (ln, TINTA), ponta[i % len(ponta)] if ponta else None,
             raque or mix(c, TINTA, .45), pd, red=.004, omb=larg * .4)


def lingua(L, b, a, comp, larg, cor, z, s=1, ln=LN, miolo=None, volta=.95):
    """A tongue of fire: broad at its root, it leans and its end rolls up."""
    t = np.linspace(0, 1, 16); an = a - s * .55 * np.sin(t * pi * .9); d = comp / 15
    P = np.stack([b[0] + np.concatenate([[0], np.cumsum(np.cos(an[1:]))]) * d, b[1] + np.concatenate([[0], np.cumsum(np.sin(an[1:]))]) * d], 1)
    r = larg * .42; e = P[-1] - P[-2]; g = atan2(e[1], e[0]); c = P[-1] + r * V([cos(g + s * pi / 2), sin(g + s * pi / 2)])
    E = mo.espiral(c[0], c[1], r, r * .25, g - s * pi / 2, s * volta, 30); Q = np.vstack([P[:-1], E])
    f = mo.fita(Q, lambda u: larg * (.62 + .38 * sin(pi * min(1, u * 2.4)) if u < .21 else max(.10, 1 - (u - .21) * 1.18)), (1, 1)); L.forma(f, cor, z, .006, larg * .4, linha=(ln, TINTA))
    if miolo: L.linha(Q[2:-6], [larg * .34, larg * .30, larg * .16, larg * .05], miolo)
    return Q


# ------------------------------ a serpent that is a round thing ------------------------------
def cobra(L, P, w, s=1, z=.004, cores=(TURQ, '#2f8f98', '#48b0a6'), ventre=(OCRE, VERM, OCRE2), penas=(PLUMA, PLUMA2), pontas=(OCRE2, CREME), pl=1.7, ln=LN, joias=0, vulto=.012, borda=None):
    """A serpent along P from the tail to the neck; w(t) its half width; s: the side its back is on. Every scale and shield is a thing of its own, and
    they rise with the round of the body; what is counted along it goes by the width it has there."""
    P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); C = d[-1]; ww = V([w(u) for u in d / C]); D = direcao(P)
    def em(u): return V([np.interp(u, d, P[:, k]) for k in (0, 1)]), atan2(np.interp(u, d, D[:, 1]), np.interp(u, d, D[:, 0])), float(np.interp(u, d, ww))
    def passos(k):
        u = 0.; o = []
        while u < C: h = float(np.interp(u, d, ww)); o.append(u); u += max(h * k, .002)
        return o
    lado = lambda p, a, h, q: p + V([-sin(a), cos(a)]) * s * q * h
    if penas:
        for fila, (cor, K, W, inc, ps) in enumerate(((penas[0], pl * 1.25, .60, .62, 1.02), (penas[1], pl * .85, .54, .48, .80), (borda or VERM2, pl * .45, .46, .36, .62))):
            for i, u in enumerate(passos(ps)):
                p, a, h = em(u); o = lado(p, a, h, .74)
                pena(L, o, a + pi - s * inc, h * K, h * W, cor, z - .003 + fila * .003, s * .5, (min(ln, h * .10), TINTA), pontas[fila % len(pontas)], (VERM, PLUMA3, None)[fila], .72, red=.004,
                    omb=h * .2)
    F_ = fio(P, ww, -1, 1); L.forma(F_, mix(cores[0], TINTA, .25), z + .004, .006, float(ww.max()) * .5, linha=(ln * 1.3, TINTA)); alto = lambda q: z + .006 + vulto * max(0, 1 - q * q) ** .5
    with L.dentro(F_):
        r = np.random.default_rng(7)
        for i, u in enumerate(passos(.30)):                           # (the scales, from the tail to the neck)
            p, a, h = em(u)
            for j in range(-1, 5):
                q = -.16 + (j + .5 * (i % 2)) * .27
                if q > 1.1: continue
                o = lado(p, a, h, q); c = cores[int(r.integers(len(cores)))]
                c = mix(c, TINTA, .30) if q > .82 else mix(c, CREME, .16) if .10 < q < .45 else c; t = np.linspace(pi * .42, pi * 1.58, 9)
                e = V([cos(a), sin(a)]) * h * .20
                f = np.vstack([mo.poe(np.stack([np.cos(t) * .24 * h, np.sin(t) * .165 * h], 1), o[0], o[1], a), [o + e]])
                L.forma(f, c, alto(q) + .0004 * (i % 2), .0022, h * .12, linha=(min(ln * .55, h * .06), TINTA))
        us = passos(.44) + [C]
        for i, (u, v) in enumerate(zip(us[:-1], us[1:])):             # (the shields of the belly)
            (p, a, h), (p2, a2, h2) = em(u), em(v); m = V([cos(a), sin(a)]) * h * .12
            g = [lado(p, a, h, -1.04), lado(p, a, h, -.66) + m, lado(p, a, h, -.30), lado(p2, a2, h2, -.30), lado(p2, a2, h2, -.66) + m, lado(p2, a2, h2, -1.04)]
            L.forma(g, ventre[(0, 0, 1, 0, 2)[i % 5] % len(ventre)], z + .010 + vulto * .4, .004, h * .18, linha=(min(ln * .8, h * .08), TINTA))
    L.risco(F_, ln, TINTA)
    for i in range(joias): p, a, h = em((i + .75) / (joias + .5) * C); o = lado(p, a, h, .30); joia(L, o[0], o[1], h * .46, z + .010 + vulto, (VERM, CREME, TURQ), True, 1, min(ln, h * .07))
    return em


def cabeca_emplumada(L, k, z=.022, ln=LN):
    """The head of the feathered serpent, 1.1 from the nape to the nose along +x, the neck at the origin: k is its size, so its line stays the sheet's."""
    n = ln / k; l = (n, TINTA); E = lambda x: x                       # (all below in the head's own measures)
    roda(L, -.02, .02, .30, 25, .60, .150, ('#1c6f4e', '#2f9063'), z - .020, n * .9, (OCRE2, MILHO), '#a9d68c', .74, 2 * pi - 1.76, .0, .80)
    roda(L, -.02, .02, .28, 21, .43, .145, (VERM, '#c2472f'), z - .015, n * .9, (CREME,), VINHO, .84, 2 * pi - 1.92)
    roda(L, -.02, .02, .26, 21, .27, .125, (TURQ, OCRE), z - .011, n * .8, (CREME, VERM), None, .84, 2 * pi - 1.92)
    B = V([(-.02 + cos(a) * .36, .02 + sin(a) * .36) for a in np.linspace(.95, 2 * pi - 1.10, 15)])
    for i, b in enumerate(B): joia(L, b[0], b[1], .058, z - .004, (OCRE, CREME, VERM) if i % 2 else (TURQ, CREME, OCRE), i % 2 == 0, .8, n * .7)
    # the dark of the mouth, its palate, the tongue that speaks
    L.forma(cv([(-.10, .06), (.30, .08), (.72, .10), (1.00, .04), (.92, -.40), (.62, -.46), (.20, -.34), (-.10, -.20)], 8), '#4a1016', z - .002, .002, .05, linha=l)
    for y in (.02, -.05): L.linha(ab([(.10, y - .06), (.40, y - .02), (.86, y - .01)]), .018, '#7a2220', .4)
    T1 = ab([(.02, -.17), (.30, -.21), (.62, -.24), (.94, -.17), (1.16, -.20)], 12); L.forma(mo.fita(T1, [.13, .15, .12, .10]), '#d2503c', z + .004, .010, .05, linha=l)
    for s, q in ((1, [(1.12, -.19), (1.26, -.16), (1.36, -.05), (1.33, .05)]), (-1, [(1.12, -.21), (1.24, -.28), (1.30, -.42), (1.24, -.52)])):
        L.forma(mo.fita(ab(q, 8), [.085, .070, .045, .014], (0, 1)), '#d2503c', z + .004, .008, .04, linha=l)
    L.linha(T1, [.02, .040, .02], '#f0a48a')
    # the lower jaw
    for x, y, h, w in ((.26, -.27, .09, .040), (.36, -.31, .10, .042), (.46, -.345, .10, .042), (.56, -.37, .10, .040)):
        L.forma(cv([(x - w, y - .04), (x + w, y - .04), (x + .012, y + h)], 5), CAL, z + .006, .008, .03, linha=(n * .8, TINTA))
    L.forma(mo.fita(ab([(.66, -.42), (.70, -.31), (.665, -.20)]), [.105, .080, .012], (0, 0)), CAL, z + .008, .012, .05, linha=l)
    J = cv([(-.18, -.10), (-.02, -.17), (.20, -.27), (.44, -.36), (.64, -.41), (.80, -.38), (.91, -.42), (.90, -.53), (.72, -.61), (.46, -.60), (.20, -.51), (-.02, -.40), (-.20, -.26)], 9)
    corpo(L, J, OCRE, z + .012, .020, .12, n, '#c27a24', OCRE2, .07); L.linha(ab([(.06, -.24), (.28, -.335), (.52, -.415), (.74, -.445)]), [.030, .050, .045, .03], VERM, .4)
    for x, y in ((.10, -.40), (.22, -.46), (.34, -.505), (.46, -.535), (.58, -.555), (.70, -.555)): L.linha(ab([(x - .02, y - .07), (x + .02, y - .02), (x + .015, y + .03)]), n * .8, TINTA, .5)
    joia(L, .82, -.485, .045, z + .030, (TURQ, CREME, VERM), False, 1, n * .7)
    # the teeth above, then the skull over them
    for x, h, w in ((.28, .12, .045), (.38, .13, .045), (.48, .13, .045), (.58, .13, .045), (.68, .13, .045)):
        L.forma(cv([(x - w, .06), (x + w, .06), (x + .004, .02 - h)], 5), CAL, z + .010, .008, .03, linha=(n * .8, TINTA))
    L.forma(mo.fita(ab([(.90, .06), (.945, -.08), (.90, -.23), (.80, -.33)]), [.15, .125, .080, .010], (0, 0)), CAL, z + .014, .014, .05, linha=l)
    L.linha(ab([(.925, .0), (.945, -.08), (.905, -.20)]), [.01, .022, .006], '#d9c49a')
    U = cv([(-.17, -.08), (-.19, .16), (-.08, .36), (.12, .45), (.30, .42), (.44, .34), (.62, .30), (.82, .33), (1.00, .31), (1.10, .19), (1.07, .05), (.95, -.01), (.78, .02), (.60, .04), (.42, .01),
        (.24, -.05), (.06, -.12), (-.08, -.14)], 10)
    corpo(L, U, TURQ, z + .018, .034, .20, n * 1.2, '#1c6d74', None, .10)
    with L.dentro(U):
        mosaico(L, cv([(-.2, -.2), (-.2, .5), (.10, .5), (.06, .30), (.02, .10), (.20, .04), (.44, .07), (.44, -.1), (.1, -.2)], 7), (-.22, -.2, .46, .5), .072,
            (TURQ, '#33a7a0', '#5dbfb0', '#1f8088', '#7fcfbf'), z + .036, n * .5, 3, .12)
        mosaico(L, cv([(.42, .30), (.62, .22), (.86, .25), (1.06, .22), (1.2, .4), (.8, .5), (.4, .5)], 7), (.40, .16, 1.12, .40), .066, (TURQ, '#33a7a0', '#5dbfb0', '#1f8088'), z + .036, n * .5, 4,
            -.05)
    lb = ab([(.02, -.105), (.22, -.030), (.42, .038), (.60, .070), (.78, .052), (.95, .026), (1.05, .075)], 10)
    L.forma(mo.fita(lb, [.05, .075, .080, .080, .075, .05]), VERM, z + .050, .010, .03, linha=l)
    for i in range(3, len(lb) - 3, 7): L.ouro(bola(lb[i][0], lb[i][1], .021, n=14), z + .056, .006, .02, linha=(n * .6, TINTA))
    L.forma(cv([(.955, .155), (1.015, .150), (1.045, .195), (1.00, .240), (.950, .215)], 6), TINTA, z + .046, .001, .02)
    L.linha(ab([(.93, .13), (.915, .20), (.955, .265), (1.02, .27)]), [.012, .034, .034, .012], '#8fd6c6')
    voluta(L, ab([(.74, .30), (.86, .40), (.92, .52)]), .150, OCRE, 1.25, .115, 1, z + .040, n, VERM); voluta(L, ab([(.60, .30), (.66, .40), (.68, .48)]), .100, CREME, 1.2, .070, 1, z + .036, n, TURQ)
    # the eye under its brow
    for i in range(6):
        a = 1.95 + i * .30
        pena(L, (.20 + cos(a) * .13, .22 + sin(a) * .10), a, .26 + .03 * (i % 2), .085, (AZUL, CREME)[i % 2], z + .046 + .001 * i, .15, (n * .8, TINTA), VERM if i % 2 else OCRE2, None, red=.005)
    L.ouro(bola(.235, .185, .148, .140, n=36), z + .048, .012, .04, linha=l)
    L.forma(bola(.240, .180, .112, .105, n=32), CAL, z + .054, .014, .09, linha=(n * .9, TINTA))
    L.forma(bola(.262, .172, .080, .082, n=26), '#e8952a', z + .062, .006, .05, linha=(n * .6, TINTA))
    L.mancha(bola(.274, .168, .036, .064, n=20), '#120d0c'); L.mancha(bola(.246, .200, .019, n=12), '#fff6dc')
    corpo(L, cv([(.02, .20), (.08, .33), (.24, .385), (.40, .33), (.51, .19), (.42, .205), (.24, .245), (.10, .235)], 8), AZUL, z + .068, .012, .05, n, None, AZUL2, .03)
    for x, y in ((.10, .290), (.19, .325), (.29, .325), (.38, .285)): L.mancha(bola(x, y, .016, n=12), CREME)


def quetzalcoatl():
    T = nova('#8e1f1a', 5); T.pena = .30
    T.mancha(caixa(-1, -1, 2, 2), ('#c2452c', '#6d1519', (.46, .70), .72)); T.mancha(bola(.47, .67, .335, n=90), '#d9642c')
    for i in range(32): a = 2 * pi * i / 32; T.mancha(mo.poe([(.335, -.016), (.335 + (.055, .034)[i % 2], 0), (.335, .016)], .47, .67, a), (MILHO, '#d9642c')[i % 2])
    T.ouro(bola(.47, .67, .285, n=90), .001, .003, .01, linha=(LN, TINTA)); T.forma(bola(.47, .67, .262, n=90), '#f3c65a', .002, .002, .01, linha=(LN * .7, TINTA))
    # the pyramid of the equinox: nine steps, the side in the light, the side that is not, the stair and the triangles the sun lets fall
    cx, y0, hh = .47, .10, .068
    for i in range(8, -1, -1):
        y = y0 + i * hh; w = .60 - i * .058
        T.forma([(cx - w, y - .01), (cx + w, y - .01), (cx + w - .020, y + hh), (cx - w + .020, y + hh)], '#d99a52' if i % 2 else '#e2aa62', .003 + i * .0004, .004, .010, linha=(LN * .8, TINTA))
        T.mancha([(cx + .075, y), (cx + w, y), (cx + w - .02, y + hh), (cx + .075, y + hh)], '#9c4a34', .62)
        T.forma(caixa(cx - w - .006, y + hh - .013, cx + w + .006, y + hh), CREME if i % 3 else TURQ, .006 + i * .0004, .003, .006, linha=(LN * .7, TINTA))
        for q in np.arange(-w + .045, w - .03, .060):
            if abs(q) > .10: T.forma(caixa(cx + q - .014, y + .014, cx + q + .014, y + .040), '#7a2a22' if q > 0 else '#c4683a', .003, .001, .005, linha=(LN * .5, TINTA))
    st = [(cx - .092, y0 - .01), (cx + .092, y0 - .01), (cx + .060, y0 + 9 * hh), (cx - .060, y0 + 9 * hh)]; T.forma(st, '#efdcae', .009, .004, .01, linha=(LN, TINTA))
    with T.dentro(st): [T.linha([(cx - .1, y), (cx + .1, y)], .0030, '#a8743f', .7) for y in np.arange(y0, .75, .013)]
    yt = y0 + 9 * hh; T.forma(caixa(cx - .082, yt, cx + .082, yt + .062), CREME, .008, .006, .012, linha=(LN, TINTA))
    T.forma(caixa(cx - .026, yt, cx + .026, yt + .044), '#3a1210', .006, .001, .01, linha=(LN * .8, TINTA))
    T.forma(caixa(cx - .094, yt + .058, cx + .094, yt + .082), VERM, .012, .004, .01, linha=(LN, TINTA))
    [T.ouro(bola(cx + q, yt + .070, .007, n=14), .015, .003, .005, linha=(LN * .5, TINTA)) for q in (-.07, -.035, 0, .035, .07)]
    # the ground at its foot
    x = np.linspace(-.1, .9, 60); T.forma(np.vstack([np.stack([x, .098 + .010 * np.sin(x * 9)], 1), [(.9, -.1), (-.1, -.1)]]), '#5a1a1c', .010, .010, .03, linha=(LN, TINTA))
    # it comes down, and grows as it comes
    P = ab([(.470, .728), (.492, .700), (.545, .690), (.578, .660), (.550, .625), (.460, .612), (.330, .605), (.200, .575), (.150, .505), (.215, .450), (.350, .468),
            (.500, .520), (.630, .515), (.715, .430), (.725, .300), (.690, .170), (.600, .105), (.500, .145), (.430, .215)], 26)
    cobra(T, P, lambda t: .010 + .052 * t ** .95, -1, .016, joias=7, pl=1.6)
    k = .315; H = T.em(.425, .235, k, .16, True); cabeca_emplumada(H, k, .036)
    return acaba(T)


# ------------------------------ a face that looks at whoever holds the tablet ------------------------------
def esp(pts): P = np.asarray(pts, float); return np.vstack([P, (P * [-1, 1])[::-1]])   # (a half, and its mirror)


def rosto_frente(L, k, pele='#b5673a', z=.02, ln=LN, pint=(), olho='#a8641e', som=None, boca='#8a2f26', severo=.5, velho=False):
    """A face from the front, 1 from the chin to the brow's edge, its middle at the origin; k: its size. pint: painted parts (an outline, a colour). severo: how hard the brow."""
    n = ln / k; l = (n, TINTA); som = som or mix(pele, '#4a1c14', .42)
    F_ = cv(esp([(0, .52), (.17, .50), (.29, .40), (.35, .22), (.365, .02), (.35, -.17), (.285, -.35), (.17, -.475), (.0, -.515)][:-1] + [(.06, -.512)]), 7)
    L.forma(F_, pele, z, .034, .20, linha=None)
    with L.dentro(F_):
        L.mancha(cv([(.40, .5), (.24, .30), (.255, .02), (.20, -.22), (.06, -.44), (.1, -.6), (.5, -.5)], 7), mix(pele, som, .55))
        for a, c in pint: L.mancha(a, c)
    L.risco(F_, n * 1.25, TINTA)
    # the nose: its ridge, its broad wings
    N_ = cv([(-.040, .13), (.040, .13), (.050, .00), (.088, -.085), (.092, -.135), (.055, -.160), (.0, -.172), (-.055, -.160), (-.092, -.135), (-.088, -.085), (-.050, .00)], 7)
    L.forma(N_, pele, z + .034, .016, .05)
    with L.dentro(N_): [L.mancha(a, c) for a, c in pint]
    with L.dentro(N_):
        L.mancha([(.012, .2), (.2, .2), (.2, -.3), (.030, -.3), (.022, -.05)], som)
        L.mancha(mo.fita(ab([(-.008, .10), (-.006, -.04), (-.010, -.11)]), [.016, .024, .030]), mix(pele, CREME, .42))
    L.linha(ab([(-.052, .10), (-.052, .00), (-.090, -.080), (-.098, -.130), (-.060, -.163), (-.030, -.150)]), [n * .4, n * .8, n * .9, n * 1.2, n * 1.1, n * .6], TINTA, .5)
    L.linha(ab([(.052, .10), (.052, .00), (.090, -.080), (.098, -.130), (.060, -.163), (.030, -.150)]), [n * .4, n * .8, n * .9, n * 1.2, n * 1.1, n * .6], TINTA, .5)
    L.linha(ab([(-.036, -.158), (0, -.176), (.036, -.158)]), n, TINTA, .5)
    # the mouth
    L.linha([(-.020, -.205), (-.024, -.235)], n * .6, som); L.linha([(.020, -.205), (.024, -.235)], n * .6, som)
    L.forma(cv([(-.128, -.302), (-.060, -.262), (-.020, -.250), (0, -.258), (.020, -.250), (.060, -.262), (.128, -.302), (.05, -.300), (-.05, -.300)], 6), boca, z + .034, .012, .03,
        linha=(n * .6, TINTA))
    L.forma(cv([(-.112, -.306), (-.05, -.300), (.05, -.300), (.112, -.306), (.055, -.352), (0, -.360), (-.055, -.352)], 6), mix(boca, '#e08a68', .40), z + .034, .009, .03, linha=(n * .6, TINTA))
    L.linha(ab([(-.138, -.300), (-.05, -.300), (0, -.306), (.05, -.300), (.138, -.300)]), [n * .7, n * 1.2, n, n * 1.2, n * .7], TINTA, .8)
    L.linha(ab([(-.055, -.398), (0, -.408), (.055, -.398)]), n * .7, som, .4)
    for s in (-1, 1):
        O = V([s * .163, .045]); E_ = cv([(s * .066, .022), (s * .115, .080), (s * .175, .098), (s * .235, .080), (s * .268, .038), (s * .205, .004), (s * .130, -.002)], 7)
        L.forma(cv([(s * .055, .02), (s * .11, .10), (s * .18, .125), (s * .25, .10), (s * .285, .035), (s * .21, -.025), (s * .12, -.028)], 7), None, z + .024, .004, .03)
        L.forma(E_, CAL, z + .026, .010, .05, linha=(n * .7, TINTA))
        with L.dentro(E_):
            L.mancha(bola(O[0], O[1], .053, n=24), olho); L.mancha(bola(O[0], O[1], .053, .053, n=24), olho)
            L.risco(bola(O[0], O[1], .053, n=24), n * .7, TINTA, 0); L.mancha(bola(O[0], O[1], .027, n=18), '#0f0b0a')
            L.mancha(caixa(s * .05, .080, s * .30, .12), mix(CAL, TINTA, .4))
        L.mancha(bola(O[0] - .018, O[1] + .020, .0105, n=10), '#fffaf0')
        L.linha(ab([(s * .056, .018), (s * .112, .084), (s * .175, .103), (s * .238, .084), (s * .290, .026)]), [n * 1.2, n * 2.0, n * 2.4, n * 2.2, n * .8], TINTA, .6)
        L.linha(ab([(s * .062, .135 - severo * .025), (s * .14, .190), (s * .22, .200), (s * .30, .150 + severo * .01)]), [n * 2.8, n * 3.6, n * 3.0, n * .8], '#1a1110', .5)
        if velho:
            [L.linha(ab(q), n * .6, som, .6) for q in ([(s * .10, -.05), (s * .16, -.07), (s * .22, -.05)], [(s * .125, -.13), (s * .175, -.22), (s * .17, -.30)], [(s * .28, .06), (s * .32, .08)],
                [(s * .28, .02), (s * .325, .01)])]
    return F_


# ------------------------------ the eagle ------------------------------
def aguia_de_lado(L, k, z=.012, ln=LN, seed=1):
    """An eagle that stands looking up along +x, 1 to its brow, its wing raised behind it; k: its size."""
    n = ln / k; l = (n, TINTA); PD, PD2, PD3 = '#5a3522', '#7d5030', '#a6723f'
    for i, a in enumerate((-2.60, -2.42, -2.24, -2.08)): pena(L, (-.14, .16), a, .42, .13, (PD, PD2)[i % 2], z - .004 + .001 * i, 0, l, CREME, OCRE, .78)
    asa(L, (-.06, .62), (-.30, .98), (-.24, 1.46), (3.35, 1.66), (.36, .56, .62), (6, 7),
        dict(rem=[PD, PD2], ponta=CREME, cob=[PD3, PD2], ponta1=OCRE2, cob2=[OCRE, OCRE2], braco=PD2, fio=OCRE2, raque=OCRE), z + .002, 1.05, (n * .8, TINTA))
    for x, s in ((.02, 0), (.13, 1)):                                 # (the feathered legs, the claws round the stone)
        L.forma(cv([(x - .09, .34), (x + .08, .32), (x + .055, .13), (x - .02, .10), (x - .07, .18)], 7), PD2 if s else PD, z + .010 + .004 * s, .014, .05, linha=l)
        for d in (-.055, .015, .080):
            L.forma(mo.fita(ab([(x + .01, .10), (x + d, .055), (x + d * 1.35, .010)]), [.055, .050, .038]), OCRE, z + .014 + .004 * s, .010, .02, linha=(n * .8, TINTA))
            L.forma(mo.fita(ab([(x + d * 1.35, .015), (x + d * 1.6 + .01, -.02), (x + d * 1.5, -.055)]), [.034, .024, .004], (0, 0)), '#221a18', z + .015 + .004 * s, .008, .012, linha=(n * .5, TINTA))
    B = cv([(-.16, .22), (-.02, .20), (.14, .26), (.235, .42), (.235, .60), (.17, .76), (.02, .84), (-.10, .74), (-.17, .56), (-.20, .38)], 9); L.forma(B, PD2, z + .016, .040, .16, linha=l)
    with L.dentro(B):
        for j in range(8, -1, -1):
            for i in range(-5, 7):
                x = (i + .5 * (j % 2)) * .062; y = .26 + j * .072
                pena(L, (x + .02, y + .03), -pi / 2 - .15 + x * .7, .125, .070, (PD2, PD3, '#8c5a34')[(i + 2 * j) % 3], z + .036 - j * .0006 + .010 * max(0, 1 - (x - .03) ** 2 / .05), 0,
                    (n * .6, TINTA), CREME if x > .02 else OCRE2, None, .60, red=.003, omb=.03)
    # the head thrown back to the light
    H = L.em(.115, .80, 1, .52)
    for i in range(7): pena(H, (-.10 + i * .012, -.06 + i * .036), pi + .75 - i * .27, .24, .075, (PD, PD2)[i % 2], z + .040 + .001 * (i % 2), .1, (n * .8, TINTA), CREME, None, .68, red=.004)
    C = cv([(-.14, -.13), (-.15, .06), (-.06, .165), (.07, .170), (.165, .105), (.19, .02), (.13, -.07), (.04, -.12)], 9); L_ = H; corpo(L_, C, CAL, z + .046, .034, .12, n, '#d6bf92', None, .05)
    for x, y in ((-.09, .02), (-.05, .08), (-.04, -.03), (.0, .12), (-.08, -.07), (.0, -.075)): H.linha(ab([(x + .02, y + .02), (x - .02, y), (x + .012, y - .025)]), n * .8, '#8a6a40', .5)
    H.forma(cv([(.10, -.05), (.20, -.075), (.29, -.085), (.255, -.125), (.15, -.125), (.07, -.10)], 6), '#d98a1e', z + .044, .014, .03, linha=l)
    H.forma(cv([(.115, .115), (.20, .120), (.30, .080), (.365, -.005), (.360, -.115), (.315, -.060), (.255, -.040), (.16, -.040), (.105, .0)], 8), MILHO, z + .054, .028, .07, linha=l)
    H.linha(ab([(.10, -.035), (.18, -.045), (.26, -.045)]), n * .8, TINTA, .5); H.mancha(bola(.185, .050, .016, .010, .4, 10), TINTA)
    H.forma(bola(.062, .052, .042, n=20), '#e8952a', z + .060, .010, .03, linha=(n * .9, TINTA)); H.mancha(bola(.070, .054, .021, n=14), '#0f0b0a')
    H.mancha(bola(.060, .066, .008, n=8), '#fffaf0')
    H.linha(ab([(-.005, .088), (.06, .112), (.135, .072)]), [n * .8, n * 2.4, n * 1.4], TINTA, .6)


def tonatiuh():
    T = nova('#3aa3ac', 11); T.pena = .30; cx, cy = .40, .520; O = T.em(cx, cy, 1.07)
    T.mancha(caixa(-1, -1, 2, 2), ('#9fe0d2', '#2a93a3', (cx, cy), .62))
    for i in range(48): a = 2 * pi * (i + .5) / 48; T.mancha(mo.poe([(.30, -.008), (.95, -.030), (.95, .030), (.30, .008)], cx, cy, a), ('#a6e0d2', '#57b6b6')[i % 2], .35)
    disco = lambda r, c, z, red=.006, omb=.012: O.forma(bola(0, 0, r, n=140), c, z, red, omb, linha=(LN, TINTA), tom=0); gi = lambda a, r, k=1.: O.em(-sin(a) * r, cos(a) * r, k, a)
    # the great rays of gold, between them the plumes and the wind
    for i in range(8):
        q = gi((i + .5) * pi / 4, .300)
        for a, c in ((-.30, '#1c6f4e'), (.30, '#1c6f4e'), (-.15, PLUMA2), (.15, PLUMA2), (0, '#1c6f4e')):
            pena(q, (a * .10, -.01), pi / 2 - a, .135 - abs(a) * .07, .034, c, .004 + .002 * (a == 0), 0, (LN * .8, TINTA), MILHO, '#a9d68c', .74)
    for i in range(8):
        q = gi(i * pi / 4, .285); f = [(-.056, -.01), (-.040, .055), (0, .150), (.040, .055), (.056, -.01)]
        for s in (-1, 1): voluta(q, ab([(s * .040, .0), (s * .066, .030), (s * .070, .060)]), .030, VERM, 1.1, .020, -s, .008, LN, OCRE2)
        q.ouro(f, .012, .010, .024, linha=(LN, TINTA))
        q.forma([(x * .52, .008 + y * .66) for x, y in f], VERM, .020, .005, .010, linha=(LN * .8, TINTA))
        joia(q, 0, .024, .0125, .026, (TURQ, CREME, OCRE), w=LN * .6)
    disco(.300, REB, .010); disco(.290, '#7a1c18', .008); n = 40
    for i in range(n): a = 2 * pi * i / n; joia(O, cos(a) * .2755, sin(a) * .2755, .0125, .012, ((TURQ, CREME, VERM), (OCRE, CREME, TURQ))[i % 2], i % 2 == 0, .7, LN * .55)
    disco(.260, OCRE, .016, .006); disco(.253, '#f2d59a', .018, .003)
    # the ring of the gifts of the light, carved in the stone
    for i in range(12):
        a = 2 * pi * i / 12 + pi / 12; q = gi(a, .2245); b = a + pi / 12; O.linha([(-sin(b) * .196, cos(b) * .196), (-sin(b) * .253, cos(b) * .253)], LN * .9, TINTA, .8); j = i % 4
        if j == 0: borboleta(q.em(0, .002, .054), OCRE, VERM, TURQ, LN * .55 / .054)
        elif j == 1: concha(q.em(0, -.002, .027), 1, .020, LN * .6 / .027)
        elif j == 2: flor(q.em(0, -.014, .028), 1, VERM2, OCRE2, CREME, .020, LN * .6 / .028)
        else:
            folha(q, (0, -.018), pi / 2 - .3, .042, .016, PLUMA2, .022, .5, LN * .6)
            folha(q, (0, -.018), pi / 2 + .9, .032, .013, PLUMA2, .021, .4, LN * .6)
            q.forma(bola(.010, -.010, .008, n=12), OCRE, .024, .004, .006, linha=(LN * .5, TINTA))
    O.ouro(bola(0, 0, .197, n=120), .022, .008, .014, linha=(LN, TINTA)); disco(.184, '#7a1c18', .018, .004)
    for i in range(30): a = 2 * pi * i / 30; pena(O, (cos(a) * .125, sin(a) * .125), a, .056, .026, (VERM2, '#e8892e')[i % 2], .020 + .001 * (i % 2), 0, (LN * .7, TINTA), CREME, None, .70)
    # the face: young and grave, gold in the ears and across the nose
    k = .325; H = O.em(0, -.002, k); n = LN / k
    for s in (-1, 1):
        H.forma(cv([(s * .33, .14), (s * .42, .13), (s * .45, .0), (s * .40, -.14), (s * .33, -.12)], 6), '#c9713a', .026, .014, .05, linha=(n, TINTA))
        joia(H, s * .445, -.115, .105, .036, (TURQ, CREME, VERM), True, 1.3, n * .9)
        for d in (-.05, 0, .05): H.ouro(mo.fita([(s * .445 + d, -.215), (s * .445 + d, -.31 - .03 * (d == 0))], [.030, .042]), .034, .008, .015, linha=(n * .7, TINTA))
    cab = cv(esp([(0, .62), (.22, .59), (.37, .44), (.41, .22), (.33, .14)]), 7); H.forma(cab, '#1a1312', .026, .020, .08, linha=(n, TINTA))
    faixa = [(caixa(-.5, .155, .5, .60), '#e0a32e'), (caixa(-.5, -.245, .5, -.185), '#8e231a'), (caixa(-.5, -.60, .5, -.425), '#8e231a')]
    rosto_frente(H, k, '#c8703a', .034, LN, faixa, '#e8a028', None, '#7a1c18', .9)
    B = ab([(-.40, .30), (-.22, .385), (0, .41), (.22, .385), (.40, .30)], 10); H.forma(mo.fita(B, .125), TURQ, .058, .016, .04, linha=(n, TINTA))
    [joia(H, B[i][0], B[i][1], .050 + .040 * (i == 20), .070, (VERM, CREME, OCRE), True, 1, n * .8) for i in (3, 12, 20, 28, 37)]
    for i in range(9):
        a = pi / 2 + (i - 4) * .20
        pena(H, (cos(a) * .42, .02 + sin(a) * .42), a, .27 - .015 * abs(i - 4), .105, (PLUMA, CREME, VERM2)[i % 3], .046 + .001 * (i % 2), 0, (n * .8, TINTA), MILHO, None, .70)
    joia(H, 0, -.415, .042, .072, (OCRE, CREME, TURQ), True, 1, n * .8)
    # the stones they stand on, the eagles
    for s in (-1, 1):
        L = T.em(.40 + s * .292, .058, .325, 0, s > 0); L.z0 = .010
        L.forma(cv([(-.6, -.2), (-.6, .02), (-.30, .055), (.10, .045), (.40, .03), (.52, -.06), (.54, -.2)], 6), '#8c5a4a', .004, .020, .05, linha=(LN / .33, TINTA)); aguia_de_lado(L, .330, .016)
    for i in range(3):
        x = .36 + i * .040; T.forma(bola(x, .035 + .006 * (i % 2), .026, .022, n=20), (OCRE, TURQ, VERM)[i % 3], .010, .010, .02, linha=(LN, TINTA))
        T.mancha(bola(x, .035 + .006 * (i % 2), .009, n=12), CREME)
    return acaba(T)


def estacoes(P, w):
    """What is needed to lay things along a body: (where(u) → point, angle, half width; its length; steps(k) → places k half-widths apart)."""
    P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); C = d[-1]; ww = V([w(u) for u in d / C]); D = direcao(P)
    def em(u): return V([np.interp(u, d, P[:, k]) for k in (0, 1)]), atan2(np.interp(u, d, D[:, 1]), np.interp(u, d, D[:, 0])), float(np.interp(u, d, ww))
    def passos(k):
        u = 0.; o = []
        while u < C: o.append(u); u += max(float(np.interp(u, d, ww)) * k, .002)
        return o
    return em, C, passos, ww


def lado(e, s, q, f=0.): p, a, h = e; return p + V([-sin(a), cos(a)]) * s * q * h + V([cos(a), sin(a)]) * f * h
def raio_canto(pts, r=.05, n=9):
    """A broken line whose corners are only just rounded."""
    P = np.asarray(pts, float); o = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u, v = (a - b) / hypot(*(a - b)), (c - b) / hypot(*(c - b)); t = np.linspace(0, 1, n)[:, None]; A, B = b + u * r, b + v * r; o.extend(A * (1 - t) ** 2 + 2 * b * t * (1 - t) + B * t ** 2)
    o.append(P[-1]); Q = V(o); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); u = np.linspace(0, s[-1], 260); return np.stack([np.interp(u, s, Q[:, k]) for k in (0, 1)], 1)


def estrela(L, x, y, r, z=.02, ln=LN * .7, cor=CREME):
    """A star, as the scribe writes it: an eye that looks down, half of it red under its lid."""
    L.forma(bola(x, y, r, n=26), cor, z, .005, r * .5, linha=(ln, TINTA)); f = bola(x, y, r * .97, n=26)
    with L.dentro(f): L.mancha(caixa(x - r, y + r * .15, x + r, y + r), VERM2)
    L.linha([(x - r, y + r * .15), (x + r, y + r * .15)], ln, TINTA, .5); L.mancha(bola(x, y - r * .12, r * .34, n=14), TINTA)


# ------------------------------ the serpent of fire ------------------------------
def cabeca_de_fogo(L, k, z=.022, ln=LN):
    """The head of the fire serpent along +x, 1.1 to the lip, the neck at the origin: its snout is a horn that rolls back over its own brow, studded with stars."""
    n = ln / k; l = (n, TINTA)
    for i, a in enumerate(np.linspace(1.35, 3.75, 8)):
        lingua(L, (cos(a) * .24 - .02, .08 + sin(a) * .26), a, .46 + .12 * (i % 2), .20, ('#d8431f', MILHO)[i % 2], z - .012 + .001 * (i % 2), -1, n, ('#f7a72e', VERM)[i % 2], .8)
    for i, a in enumerate(np.linspace(3.9, 5.1, 4)):
        lingua(L, (cos(a) * .24 - .02, .02 + sin(a) * .28), a, .34, .17, (MILHO, '#d8431f')[i % 2], z - .012 + .001 * (i % 2), 1, n, (VERM, '#f7a72e')[i % 2], .8)
    L.forma(cv([(-.10, .10), (.40, .16), (.92, .16), (.98, -.10), (.74, -.42), (.30, -.42), (-.08, -.22)], 8), '#3c0d10', z - .002, .002, .05, linha=l)
    # the breath of fire
    for b, a, K, W, c, m, s in (((.30, -.16), -.62, 1.10, .20, MILHO, VERM, 1), ((.26, -.10), .02, 1.22, .24, '#e2622a', MILHO, -1), ((.26, -.12), -.30, .98, .19, '#f7a72e', CAL, 1)):
        lingua(L, b, a, K, W, c, z + .002, s, n, m, .9)
    for x, y, h, w in ((.24, -.33, .11, .042), (.35, -.38, .12, .042), (.46, -.42, .12, .042)):
        L.forma(cv([(x - w, y - .04), (x + w, y - .04), (x + .014, y + h)], 5), CAL, z + .008, .008, .03, linha=(n * .8, TINTA))
    L.forma(mo.fita(ab([(.60, -.46), (.655, -.34), (.63, -.20)]), [.115, .085, .012], (0, 0)), CAL, z + .010, .012, .05, linha=l)
    J = cv([(-.20, -.08), (-.02, -.20), (.18, -.31), (.40, -.40), (.58, -.45), (.70, -.42), (.80, -.46), (.78, -.58), (.60, -.65), (.36, -.62), (.12, -.52), (-.08, -.38), (-.22, -.24)], 9)
    corpo(L, J, '#c8371f', z + .012, .022, .12, n, '#8a1d16', '#e8702f', .07); L.linha(ab([(.02, -.27), (.22, -.38), (.44, -.47), (.64, -.49)]), [.03, .055, .05, .03], MILHO, .4)
    for x, h, w in ((.30, .12, .045), (.41, .13, .045), (.52, .13, .045), (.63, .13, .045), (.74, .12, .042)):
        L.forma(cv([(x - w, .11), (x + w, .11), (x + .004, .07 - h)], 5), CAL, z + .010, .008, .03, linha=(n * .8, TINTA))
    L.forma(mo.fita(ab([(.90, .12), (.95, -.02), (.91, -.17), (.82, -.27)]), [.15, .125, .080, .010], (0, 0)), CAL, z + .014, .014, .05, linha=l)
    # the horn of the snout, up and back, and the seven stars on it
    N_ = ab([(.66, .24), (.90, .27), (1.09, .42), (1.13, .66), (1.00, .87), (.76, .92), (.60, .80), (.62, .65), (.74, .61)], 12)
    f = mo.fita(N_, [.30, .30, .27, .245, .225, .20, .165, .115, .05]); L.forma(f, '#b02a1c', z + .016, .022, .10, linha=(n * 1.2, TINTA))
    with L.dentro(f): L.linha(fio(N_, np.full(len(N_), .12), -.55), [.07, .07, .05, .02], '#e8702f'); L.linha(fio(N_, np.full(len(N_), .12), .9), [.04, .05, .04, .02], '#7a1712')
    for i, u in enumerate((.12, .23, .34, .45, .56, .67)): q = N_[int(u * (len(N_) - 1))]; estrela(L, q[0], q[1], .062 - .005 * i, z + .040, n * .7)
    U = cv([(-.18, -.06), (-.20, .16), (-.10, .36), (.10, .46), (.30, .44), (.46, .38), (.62, .37), (.80, .40), (.98, .36), (1.06, .24), (1.03, .11), (.90, .06), (.74, .09), (.58, .11), (.40, .08),
        (.22, .02), (.04, -.07), (-.08, -.12)], 10)
    corpo(L, U, '#d8431f', z + .022, .034, .20, n * 1.2, '#9c2417', '#ef7a35', .10)
    lb = ab([(.02, -.065), (.20, .030), (.40, .100), (.58, .132), (.74, .115), (.90, .082), (1.01, .125)], 10)
    L.forma(mo.fita(lb, [.05, .078, .085, .085, .080, .05]), MILHO, z + .054, .010, .03, linha=l)
    for i in range(3, len(lb) - 3, 6): L.forma(bola(lb[i][0], lb[i][1], .019, n=12), VERM, z + .060, .005, .02, linha=(n * .5, TINTA))
    for q in ([(-.10, .02), (-.02, .12), (-.07, .24)], [(-.02, -.02), (.06, .08), (.03, .20)]): L.linha(ab(q), n, TINTA, .6)
    voluta(L, ab([(.36, .40), (.20, .53), (.0, .52)]), .130, OCRE, 1.1, .085, 1, z + .050, n, VERM); voluta(L, ab([(.46, .37), (.50, .47), (.45, .56)]), .10, CREME, 1.1, .065, 1, z + .048, n, TURQ)
    L.ouro(bola(.235, .215, .138, .130, n=36), z + .054, .012, .04, linha=l)
    L.forma(bola(.242, .210, .104, .098, n=32), CAL, z + .060, .014, .09, linha=(n * .9, TINTA))
    L.forma(bola(.262, .202, .070, .072, n=26), TURQ, z + .068, .006, .05, linha=(n * .6, TINTA))
    L.mancha(bola(.272, .200, .032, .056, n=20), '#120d0c'); L.mancha(bola(.246, .230, .017, n=12), '#fff6dc')
    corpo(L, cv([(.04, .24), (.10, .36), (.25, .405), (.40, .35), (.50, .215), (.41, .235), (.25, .275), (.12, .265)], 8), '#7a1712', z + .072, .012, .05, n)


def xiuhcoatl():
    T = nova('#f3bf3f', 21); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#ffe08a', '#b93a22', (.30, .66), .74)); O = T.em(.44, .56)
    for i in range(18): a = 2 * pi * i / 18; O.mancha(mo.poe([(.05, -.004), (1.2, -.10), (1.2, .10), (.05, .004)], 0, 0, a), '#ffe9a0', .20)
    cantos = [(.760, .078), (.105, .128), (.690, .272), (.125, .425), (.250, .560), (.285, .580)]; P = raio_canto(cantos, .058)
    w = lambda t: .017 + .049 * min(1, t * 1.12) ** 1.05; em, C, passos, ww = estacoes(P, w)
    # what burns along it: tongues of fire that rise from its back
    for fila, (K, W, c, m, ps, z) in enumerate(((1.95, 1.05, ('#e8662a', '#f08a34'), '#ffd46a', 1.30, .004), (1.15, .80, ('#f7b04a', '#f39a3a'), '#fff0b0', 1.10, .007))):
        for i, u in enumerate(passos(ps)):
            e = em(u); s = 1 if cos(e[1]) > 0 else -1; b = lado(e, s, .70)
            if abs(cos(e[1])) > .5 and u < C * .86: lingua(T, b, pi / 2 + .32, e[2] * K, e[2] * W, c[i % 2], z, -1, LN * .85, m, .8)
    F_ = fio(P, ww, -1, 1); T.forma(F_, '#a3281a', .012, .006, .03, linha=(LN * 1.3, TINTA)); us = passos(1.02) + [C]
    for i, (u, v) in enumerate(zip(us[:-1], us[1:])):                 # (its rings, one behind the other, on each the sign of the flame)
        a, b = em(u), em(v); g = .06
        q = [lado(a, 1, -.96, g), lado(a, 1, 0, g + .22), lado(a, 1, .96, g), lado(b, 1, .96, -g), lado(b, 1, 0, -g + .22), lado(b, 1, -.96, -g)]
        c = ('#d8431f', '#b9301c')[i % 2]
        T.forma(q, c, .018, .014, .026, linha=(LN * .9, TINTA)); m = em((u + v) / 2); o = lado(m, 1, 0, .05); G = T.em(o[0], o[1], m[2], m[1])
        if i < 7: estrela(G, 0, 0, .46, .034, LN * .7 / m[2])
        else:
            G.forma([(-.34, -.62), (.0, -.62), (.0, -.30), (.34, 0), (.0, .30), (.0, .62), (-.34, .62), (-.34, .30), (-.10, 0), (-.34, -.30)], MILHO, .032, .005, .1, linha=(LN * .8 / m[2], TINTA))
            G.forma(bola(-.30, 0, .13, n=14), CREME, .036, .004, .06, linha=(LN * .6 / m[2], TINTA))
    # the tail: the knot of the years, its two paper bows, the point like a ray
    e = em(0); G = T.em(e[0][0], e[0][1], .036, e[1] + pi); n = LN / .036
    for s in (-1, 1):
        G.forma(cv([(0, 0), (.4 * s * 0 + .3, s * .9), (.1, s * 1.7), (-.7, s * 1.6), (-.6, s * .7)], 6), (CREME, TURQ)[s > 0], .020, .010, .3, linha=(n, TINTA))
        G.linha(ab([(-.1, s * .3), (-.2, s * 1.4)]), n, VERM)
    G.forma([(.1, -.75), (2.1, 0), (.1, .75)], OCRE, .022, .010, .3, linha=(n, TINTA))
    G.forma([(.2, -.38), (1.3, 0), (.2, .38)], VERM, .028, .005, .2, linha=(n * .8, TINTA))
    G.forma(caixa(-.35, -.85, .25, .85), TURQ, .030, .008, .2, linha=(n, TINTA)); [G.mancha(bola(-.05, y, .13, n=10), CREME) for y in (-.5, 0, .5)]
    k = .325; H = T.em(.265, .555, k, .06); cabeca_de_fogo(H, k, .044)
    return acaba(T)


# ------------------------------ the crocodile that is the earth ------------------------------
def cabeca_jacare(L, k, z=.02, ln=LN, cor='#3d8a55', esc='#1f5f42', cl='#7cb56a'):
    """The head of the first crocodile, 1 long from the jaw's joint along +x, its mouth open."""
    n = ln / k; l = (n, TINTA)
    L.forma(cv([(-.12, -.02), (.5, .06), (.98, .08), (.98, -.20), (.5, -.22), (-.1, -.16)], 6), '#6b1c20', z - .002, .002, .05, linha=l)
    L.forma(mo.fita(ab([(.02, -.11), (.35, -.12), (.70, -.13), (.84, -.10)]), [.07, .10, .09, .04]), '#d2604a', z + .003, .008, .04, linha=(n * .8, TINTA))
    for i, x in enumerate(np.linspace(.20, .93, 11)):
        h = (.075, .115, .085)[i % 3]; y = -.155 - .02 * sin((x - .2) * 4)
        L.forma(cv([(x - .028, y - .04), (x + .028, y - .04), (x + .006, y + h)], 5), CAL, z + .008, .008, .02, linha=(n * .7, TINTA))
    J = cv([(-.26, -.10), (-.02, -.12), (.20, -.155), (.42, -.185), (.64, -.200), (.84, -.180), (.97, -.180), (1.02, -.235), (.95, -.300), (.70, -.330), (.40, -.335), (.10, -.320), (-.20, -.300)], 8)
    corpo(L, J, '#d9c06a', z + .012, .022, .10, n, '#a98a3c', '#efdf9c', .05)
    for x in np.linspace(.0, .84, 9): L.linha(ab([(x - .02, -.33), (x + .01, -.28), (x + .0, -.235)]), n * .7, TINTA, .5)
    for i, x in enumerate(np.linspace(.26, .97, 11)):
        h = (.12, .085, .10)[i % 3]; y = .015 + .02 * sin(x * 20)
        L.forma(cv([(x - .030, y + .05), (x + .030, y + .05), (x - .004, y - h)], 5), CAL, z + .014, .008, .02, linha=(n * .7, TINTA))
    U = cv([(-.30, -.14), (-.34, .06), (-.24, .22), (-.10, .30), (.02, .355), (.13, .320), (.20, .235), (.34, .185), (.56, .165), (.76, .185), (.88, .245), (.99, .240), (1.055, .160), (1.040, .065),
        (.96, .020), (.86, .045), (.74, .010), (.62, .038), (.50, .000), (.38, .025), (.26, -.020), (.12, -.05), (-.02, -.10), (-.16, -.16)], 9)
    corpo(L, U, cor, z + .020, .034, .16, n * 1.2, esc, None, .07)
    with L.dentro(U):
        r = np.random.default_rng(3)
        for j in range(8):
            for i in range(22):
                x = -.32 + (i + .5 * (j % 2)) * .062 + r.normal(0, .004); y = -.10 + j * .058; q = .030 * r.uniform(.8, 1.1)
                L.forma(bola(x, y, q, q * .82, n=10), (cl, '#5fa063', mix(cor, cl, .4))[int(r.integers(3))], z + .050, .007, .03, linha=(n * .45, TINTA))
        L.linha(ab([(.02, -.055), (.14, -.02), (.27, .012), (.38, .055), (.50, .030), (.62, .068), (.74, .040), (.86, .075), (.96, .050), (1.05, .09)]), .030, '#d9c06a', .3)
    L.forma(cv([(.90, .185), (.955, .205), (.995, .170), (.95, .145)], 6), TINTA, z + .056, .001, .01); L.linha(ab([(.86, .16), (.89, .225), (.97, .240), (1.03, .19)]), [.01, .024, .024, .01], cl, .3)
    corpo(L, cv([(-.12, .20), (-.10, .34), (.03, .415), (.16, .345), (.19, .22), (.05, .16)], 8), cor, z + .052, .020, .07, n, esc, cl, .04)
    L.ouro(bola(.045, .270, .082, .076, n=30), z + .066, .012, .04, linha=(n, TINTA))
    L.forma(bola(.048, .268, .060, .056, n=26), '#f2c84a', z + .074, .012, .05, linha=(n * .7, TINTA))
    L.mancha(bola(.050, .268, .015, .050, n=16), '#120d0c'); L.mancha(bola(.030, .290, .010, n=10), '#fffaf0')
    corpo(L, cv([(-.09, .29), (-.02, .385), (.08, .385), (.17, .29), (.10, .325), (.02, .335)], 7), esc, z + .084, .008, .02, n * .9)


def serra(T, x, y, w, h, cor, z, neve=None, sem=1, ln=LN):
    """A mountain: its two flanks, its folds, a few terraces."""
    g = np.random.default_rng(sem); t = np.linspace(-1, 1, 23); r = g.normal(0, .022, 23)
    f = np.stack([x + t * w * .5, y + h * (1 - np.abs(t)) ** .82 * (1 + r) + .0], 1)
    f = np.vstack([f, [(x + w * .5, y - .06), (x - w * .5, y - .06)]])
    T.forma(f, cor, z, .016, w * .18, linha=(ln, TINTA))
    with T.dentro(f):
        T.mancha(cv([(x + w * .02, y + h * 1.1), (x + w * .10, y + h * .55), (x + w * .04, y + h * .25), (x + w * .12, y - .1), (x + w, y - .1), (x + w, y + h)], 5), mix(cor, '#173a3a', .42))
        for q in (-.30, -.14, .18, .33):
            T.linha(ab([(x + q * w * .25, y + h * (.82 - abs(q) * .5)), (x + q * w * .7, y + h * .38), (x + q * w * 1.0, y - .02)]), [ln * .5, ln, ln * .5], mix(cor, TINTA, .55), .5)
        if neve:
            q = np.linspace(-.5, .5, 13)
            T.forma(np.vstack([np.stack([x + q * w, y + h * (.70 + .07 * np.cos(q * 40))], 1), [(x + w, y + h * 1.2), (x - w, y + h * 1.2)]]), neve, z + .010, .008, .02, linha=(ln * .8, TINTA))
    return f


def cipactli():
    T = nova('#f2e8cf', 31); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#fbf3dc', '#ecc98e', (.40, .60), .62)); w_ = .8
    T.mancha(bola(.42, .60, .285, n=80), '#f3cf7c')
    T.linha(np.vstack([bola(.42, .60, .285, n=80), bola(.42, .60, .285, n=80)[:1]]), LN * .8, '#c9883c')
    T.mancha(bola(.42, .60, .250, n=80), '#f8dfa0')
    # the sea before anything; then what grows on its back, from the farthest: the peaks, the green hills, the maize
    x = np.linspace(-.05, .85, 120); mar = lambda y0, a, f: np.vstack([np.stack([x, y0 + a * np.sin(x * f)], 1), [(.85, -.1), (-.05, -.1)]])
    T.forma(mar(.262, .004, 20), '#5fb8b4', .001, .003, .01, linha=(LN * .8, TINTA), tom=0)
    for y in (.246, .226): T.linha(np.stack([x, y + .003 * np.sin(x * 40 + y * 90)], 1), .003, '#d6efe0')
    serra(T, .475, .40, .44, .400, '#8fb3b4', .004, CAL, 2); serra(T, .655, .36, .32, .255, '#4f8f78', .007, None, 3); serra(T, .355, .37, .23, .200, '#6fb06a', .009, None, 5)
    for P_, s, c in (([(.472, .795), (.475, .835), (.495, .868)], 1, CREME), ([(.482, .795), (.510, .820), (.550, .830)], -1, '#d9c9b0')): voluta(T, ab(P_), .034, c, 1.2, .026, s, .010, LN, TURQ)
    L = T.em(.500, .425, .115); L.z0 = .012                          # (a small house of the gods, already there)
    for i in range(4): L.forma(caixa(-.72 + i * .15, i * .20, .72 - i * .15, i * .20 + .21), (CREME, '#e8c98c')[i % 2], .002 + i * .001, .006, .05, linha=(LN * .8 / .115, TINTA))
    L.forma(caixa(-.13, 0, .13, .82), VERM, .008, .004, .03, linha=(LN * .7 / .115, TINTA))
    L.forma(caixa(-.24, .81, .24, 1.16), CREME, .006, .006, .05, linha=(LN * .8 / .115, TINTA)); L.mancha(caixa(-.08, .81, .08, 1.06), TINTA)
    L.forma(caixa(-.30, 1.14, .30, 1.30), TURQ, .010, .006, .05, linha=(LN * .8 / .115, TINTA))
    for x_, y_, k, v in ((.300, .355, .185, False), (.385, .345, .220, True), (.600, .335, .220, False), (.672, .335, .180, True)): L = T.em(x_, y_, k, 0, v); L.z0 = .014; milho(L, LN * .8 / k)
    for x_, y_, k, c in ((.440, .350, .030, VERM2), (.545, .345, .032, CREME), (.490, .352, .034, ROSA)):
        L = T.em(x_, y_, k); L.linha([(0, -.9), (0, .1)], .12, PLUMA3)
        [folha(L, (0, -.5), pi / 2 + q * .9, 1., .34, PLUMA2, .014, -q * .5, LN * .7 / k) for q in (-1, 1)]
        flor(L, 1, c, OCRE2 if c != CREME else VERM, CREME, .020, LN * .7 / k)
    L = T.em(.268, .328, .108); L.z0 = .016; maguey(L, 2, 7, LN * .8 / .100); L = T.em(.735, .335, .12); L.z0 = .014; nopal(L, LN * .8 / .12)
    # the beast, seen in the mirror: it swims to the left
    X = lambda x: .80 - x
    P = ab([(X(.030), .560), (X(.075), .500), (X(.050), .420), (X(.075), .325), (X(.170), .262), (X(.300), .255), (X(.395), .262), (X(.440), .262)], 26)
    wd = lambda t: .012 + .092 * sin(pi * min(1, t * 1.05) ** 1.25 * .62) ** 1.1
    em, C, passos, ww = estacoes(P, wd); s = -1
    def perna_(x, y, v, z):
        L = T.em(x, y, 1, 0, v)
        corpo(L, cv([(-.055, .07), (.050, .08), (.075, .01), (.050, -.050), (.085, -.085), (.045, -.115), (-.015, -.085), (-.045, -.02)], 7), '#3d8a55', z, .016, .04, LN, '#1f5f42', None, .02)
        for q in (-.35, -.05, .28, .6):
            L.forma(mo.fita(ab([(.050 + q * .02, -.092 + q * .03), (.095 + .010 * q, -.112 + q * .05)]), [.026, .006], (0, 0)), CAL, z + .010, .008, .01, linha=(LN * .8, TINTA))
    for i, u in enumerate(passos(.62)):
        e = em(u); b = lado(e, s, .90); a = e[1] + s * pi / 2; h = max(e[2], .022)
        T.forma(cv([b + V([cos(e[1]), sin(e[1])]) * h * .36, b + V([cos(a + .35), sin(a + .35)]) * h * .62, b - V([cos(e[1]), sin(e[1])]) * h * .36], 5), ('#1f5f42', '#2f7d55')[i % 2], .014, .012,
            .02, linha=(LN, TINTA))
    F_ = fio(P, ww, -1, 1); T.forma(F_, '#3d8a55', .018, .030, .09, linha=(LN * 1.2, TINTA))
    with T.dentro(F_):
        for i, u in enumerate(passos(.30)):
            e = em(u)
            for j in range(5):
                q = -.40 + (j + .5 * (i % 2)) * .30; o = lado(e, s, q); r = e[2] * .155
                T.forma(mo.poe(cv([(-r, 0), (-r * .5, r * .75), (r * .6, r * .7), (r, 0), (r * .6, -r * .7), (-r * .5, -r * .75)], 4), o[0], o[1], e[1]),
                    ('#7cb56a', '#5fa063', '#4d9560')[(i * 2 + j) % 3] if q < .75 else '#2f7d55', .046 + .006 * (1 - q * q), .005, .012, linha=(LN * .5, TINTA))
        us = passos(.40) + [C]
        for u, v in zip(us[:-1], us[1:]):
            a, b = em(u), em(v)
            T.forma([lado(a, s, -1.05), lado(a, s, -.50), lado(b, s, -.50), lado(b, s, -1.05)], ('#e3cf7c', '#d6b95c')[len(us) % 2], .044, .005, .012, linha=(LN * .7, TINTA))
    T.risco(F_, LN, TINTA); perna_(.400, .175, True, .052); perna_(.625, .185, False, .050)
    k = .315; H = T.em(.385, .268, k, .13, True); cabeca_jacare(H, k, .040)
    # the sea covers its belly, and its crests curl
    y = .168 + .010 * np.sin(x * 26); T.mancha(mar(.168, .010, 26), '#1f93a5', .66); T.linha(np.stack([x, y], 1), .0075, '#d6efe0'); T.linha(np.stack([x, y - .006], 1), LN * .8, TINTA, .5)
    for i in range(6): T.linha(np.stack([x, .138 - i * .024 + .005 * np.sin(x * (30 + 3 * i) + i * 1.9)], 1), (.0045, .0030)[i % 2], ('#0f5a70', '#8fcfc2')[i % 2], .3)
    for i in range(6):
        X_ = .06 + i * .145; c = T.em(X_, .168, .30, 0, False)
        voluta(c, ab([(-.16, -.09), (-.06, -.03), (.0, .05), (.015, .10)]), .080, '#8fcfc2', 1.25, .052, 1, .062, LN / .30, '#1c5f6c')
    for x_, y_, k_, v, c1, c2 in ((.135, .062, .105, True, OCRE, VERM), (.470, .050, .115, True, '#efe0b8', TURQ), (.690, .078, .095, False, VERM2, OCRE)):
        peixe(T.em(x_, y_, k_, .1, v), c1, c2, LN / k_, 1)
    return acaba(T)


# ------------------------------ hands, fur, a dog's face ------------------------------
def mao_aberta(L, k, cor, z=.02, ln=LN, abre=1., garra=None, vira=False):
    """An open hand that reaches along +y, 1 from the wrist to the longest finger, its palm to us."""
    n = ln / k; l = (n, TINTA); som = mix(cor, TINTA, .45); luz = mix(cor, CREME, .30); s = -1 if vira else 1
    for x, y, a, K, w, c in ((-.185, .44, .34, .40, .125, .20), (-.070, .50, .10, .50, .130, .12), (.055, .49, -.12, .47, .130, -.12), (.165, .42, -.40, .36, .115, -.24)):
        a = pi / 2 + a * abre * s; x *= s; q = V([[0, 0], [K * .40, .0], [K * .74, c * .10 * s], [K, c * .30 * s]]); P = mo.poe(ab(q, 8), x, y, a)
        f = mo.fita(P, [w * 1.02, w * .96, w, w * .86, w * .80]); L.forma(f, cor, z, .014, w * .5, linha=l)
        with L.dentro(f): L.linha(fio(P, np.full(len(P), w * .5), -.62 * s), [w * .28, w * .30, w * .2], som)
        for u in (.42, .73): j = P[int(u * (len(P) - 1))]; e = V([-sin(a), cos(a)]) * w * .34; L.linha([j - e, j + e], n * .7, TINTA, .6)
        if garra:
            t = P[-1]; g = atan2(*(P[-1] - P[-4])[::-1])
            L.forma(mo.fita(mo.poe(ab([(-.02, 0), (.07, .0), (.14, .035 * s)], 6), t[0], t[1], g), [w * .60, w * .44, .008], (0, 0)), garra, z + .006, .010, .02, linha=(n * .8, TINTA))
    P = ab([(s * -.20, .10), (s * -.36, .26), (s * -.44, .42), (s * -.42, .55)] if 0 else [(s * .17, .12), (s * .33, .24), (s * .42, .38), (s * .41, .52)], 8)
    f = mo.fita(P, [.20, .165, .145, .115]); L.forma(f, cor, z + .004, .016, .06, linha=l)
    L.linha(ab([(s * .33, .37), (s * .45, .33)]), n * .7, TINTA, .6)
    if garra: L.forma(mo.fita(ab([(s * .41, .51), (s * .405, .59), (s * .36, .66)], 6), [.075, .055, .008], (0, 0)), garra, z + .008, .010, .02, linha=(n * .8, TINTA))
    C = cv([(-.15, -.06), (-.20, .10), (-.27, .28), (-.265, .46), (-.13, .54), (.04, .545), (.20, .49), (.255, .34), (.23, .16), (.15, -.06)] if s > 0 else [(.15, -.06), (.20, .10), (.27, .28),
        (.265, .46), (.13, .54), (-.04, .545), (-.20, .49), (-.255, .34), (-.23, .16), (-.15, -.06)], 8)
    corpo(L, C, cor, z + .008, .020, .10, n, som, None, .06)
    [L.linha(ab(q), n * .8, TINTA, .6) for q in ([(s * .19, .40), (s * .04, .36), (s * -.10, .27)], [(s * .21, .33), (s * .02, .24), (s * -.08, .10)],
        [(s * .13, .26), (s * .04, .14), (s * .03, .04)])]
    L.mancha(bola(s * -.13, .20, .06, .08, .2, 14), luz, .45)


def punho_(L, k, cor, z=.03, ln=LN):
    """A fist closed round something that runs along y: .5 wide, .62 high, its back away from us."""
    n = ln / k; corpo(L, cv([(-.30, -.26), (-.33, .0), (-.28, .26), (-.05, .32), (.12, .24), (.14, -.24), (-.05, -.33)], 7), cor, z, .018, .10, n, mix(cor, TINTA, .4), None, .05)
    for i in range(4):
        y = .215 - i * .145; f = mo.fita(ab([(-.10, y + .010), (.10, y + .014), (.255, y - .010), (.235, y - .035)], 6), [.13, .145, .14, .10])
        L.forma(f, cor, z + .010, .016, .06, linha=(n, TINTA))
        L.linha(ab([(.08, y + .05), (.10, y), (.08, y - .045)]), n * .6, mix(cor, TINTA, .55), .5)
    f = mo.fita(ab([(-.22, .16), (-.12, .30), (.04, .335), (.16, .30)], 7), [.15, .15, .135, .11])
    L.forma(f, cor, z + .018, .016, .06, linha=(n, TINTA))
    L.forma(cv([(.10, .345), (.175, .335), (.195, .29), (.12, .285)], 5), mix(cor, CREME, .5), z + .026, .004, .02, linha=(n * .6, TINTA))


def pelo(L, f, box, passo, rumo, cores, z=.03, ln=LN * .5, comp=1.7, seed=2, larg=.62, cede=.35):
    """Fur, tuft over tuft inside an outline; rumo(x, y): the way it lies; cores: its tones, or which tones at (x, y)."""
    r = np.random.default_rng(seed); x0, y0, x1, y1 = box
    pts = [(x0 + (i + .5 * (j % 2)) * passo, y0 + j * passo * .72) for j in range(int((y1 - y0) / passo / .72) + 2) for i in range(int((x1 - x0) / passo) + 2)]
    o = [(p, rumo(*p) + r.normal(0, .13)) for p in pts]; o.sort(key=lambda q: -(q[0][0] * cos(q[1]) + q[0][1] * sin(q[1])) * cede - 0 * q[0][0])
    with L.dentro(f):
        for i, ((x, y), a) in enumerate(o):
            K = passo * comp * r.uniform(.8, 1.2); w = passo * larg
            q = V([(-K * .3, 0), (0, w * .5), (K * .45, w * .38), (K * .8, w * .10), (K * .45, -w * .30), (0, -w * .5)])
            C_ = cores(x, y) if callable(cores) else cores; c = C_[int(r.integers(len(C_)))]; L.forma(cv(mo.poe(q, x, y, a), 4), c, z + .0025 * (i % 3), .004, passo * .3, linha=(ln, TINTA if not callable(cores) else mix(c, '#101c2a', .55)))


def cabeca_cao(L, k, cor, z=.02, ln=LN, orelha='alta', focinho='#1d1517', olho='#f0b63a', dentes=True, rugas=True, claro=None, aberta=.0, calmo=False):
    """A dog's head along +x, 1 from the nape to the nose. orelha: 'alta' (the bare dog's great ears), 'curta' (the water beast's)."""
    n = ln / k; l = (n, TINTA); som = mix(cor, TINTA, .42); luz = mix(cor, CREME, .28); claro = claro or luz
    def orelha_(x, y, g, zz, c, dentro_):
        q = [(-.13, -.12), (-.17, .14), (-.10, .42), (.03, .60), (.11, .38), (.15, .12), (.12, -.10)] if orelha == 'alta' else [(-.12, -.10), (-.14, .08), (-.05, .26), (.06, .20), (.11, .02),
            (.10, -.10)]
        f = cv(mo.poe(q, x, y, g), 7); L.forma(f, c, zz, .018, .07, linha=l); L.forma(cv(mo.poe(V(q) * [.55, .76] + [.01, .02], x, y, g), 6), dentro_, zz + .012, .001, .03)
    orelha_(.06, .32, -.28, z - .004, som, mix(som, '#7a2f3a', .4))
    if dentes: L.forma(cv([(.20, -.06), (.70, -.02), (.72, -.20), (.24, -.30 - aberta)], 5), '#4a1218', z + .002, .001, .03)
    J = cv([(-.30, -.20), (-.06, -.27), (.16, -.27 - aberta * .5), (.40, -.24 - aberta), (.58, -.19 - aberta), (.67, -.18 - aberta), (.68, -.25 - aberta), (.58, -.33 - aberta), (.36, -.38 - aberta),
        (.08, -.40 - aberta * .5), (-.20, -.40), (-.36, -.34)], 8) + V([0, .088 if calmo else 0])
    if dentes:
        [L.forma(cv([(x - .024, y - aberta - .03), (x + .024, y - aberta - .03), (x + .006, y - aberta + h)], 4), CAL, z + .006, .006, .02, linha=(n * .7, TINTA)) for x, y,
            h in ((.28, -.255, .06), (.37, -.245, .06), (.46, -.23, .06), (.58, -.20, .14))]
    corpo(L, J, claro, z + .008, .018, .10, n, mix(claro, TINTA, .35), None, .05)
    if dentes:
        [L.forma(cv([(x - .026, y + .03), (x + .026, y + .03), (x, y - h)], 4), CAL, z + .010, .006, .02, linha=(n * .7, TINTA)) for x, y,
            h in ((.30, -.11, .06), (.39, -.105, .06), (.48, -.095, .06), (.64, -.075, .15))]
    C = cv([(-.42, -.30), (-.46, -.02), (-.38, .24), (-.18, .39), (.04, .40), (.20, .31), (.31, .20), (.46, .155), (.64, .150), (.77, .125), (.81, .04), (.775, -.055), (.66, -.100), (.48, -.120),
        (.32, -.140), (.18, -.185), (.02, -.24), (-.18, -.34)], 9)
    corpo(L, C, cor, z + .014, .034, .18, n * 1.2, som, None, .08)
    with L.dentro(C):
        L.mancha(cv([(.36, .06), (.62, .09), (.80, .02), (.80, -.2), (.4, -.2), (.22, -.12)], 6), claro)
        if rugas:
            [L.linha(ab(q), [n * .5, n * 1.1, n * .5], som, .6) for q in ([(.08, .36), (.12, .27), (.09, .20)], [(.16, .33), (.20, .25), (.18, .19)], [(.36, .16), (.40, .08), (.36, .0)],
                [(.44, .15), (.48, .08), (.45, .01)], [(-.10, -.02), (.0, -.10), (.10, -.12)], [(-.16, -.08), (-.04, -.17), (.08, -.19)], [(-.34, -.06), (-.22, -.18), (-.10, -.26)])]
        L.linha(ab([(-.30, .24), (-.14, .33), (.04, .33), (.18, .25)]), [.02, .05, .05, .01], luz)
    orelha_(-.17, .34, .12, z + .030, cor, '#8c4a52' if orelha == 'alta' else som)
    corpo(L, cv([(.68, .150), (.80, .145), (.875, .085), (.855, .005), (.77, -.010), (.70, .055)], 7), focinho, z + .046, .018, .05, n, None, '#5a4a4e', .03)
    L.mancha(bola(.815, .035, .024, .016, .2, 12), '#000000'); L.linha(ab([(.80, -.01), (.785, -.075)]), n, TINTA, .6)
    L.linha(ab([(.80, -.085), (.66, -.118), (.48, -.135), (.32, -.155), (.20, -.205), (.17, -.155)]), [.012, .026, .030, .026, .018, .008], TINTA, .7)
    [L.mancha(bola(x, y, .012, n=8), TINTA) for x, y in ((.50, -.03), (.57, -.05), (.64, -.03), (.55, .01))]
    if calmo: L.linha(ab([(.10, .115), (.17, .075), (.26, .075), (.33, .115)]), [n, n * 2.6, n * 2.4, n], TINTA, .6)
    E_ = cv([(.10, .105), (.155, .185), (.25, .185), (.335, .095), (.25, .060), (.165, .062)], 7)
    L.forma(cv([(.06, .10), (.15, .225), (.27, .215), (.38, .08), (.25, .025), (.13, .03)], 7), som, z + .046, .006, .03)
    L.forma(E_, olho, z + .052, .012, .05, linha=l); L.mancha(bola(.232, .125, .040, .046, n=16), '#0f0b0a')
    L.mancha(bola(.212, .150, .014, n=10), '#fffaf0')
    L.linha(ab([(.07, .125), (.15, .215), (.26, .205), (.36, .090)]), [n, n * 2.6, n * 2.6, n], TINTA, .6)


# ------------------------------ the beast of the water ------------------------------
def ahuizotl():
    T = nova('#3fb0b0', 41); T.pena = .30; x = np.linspace(-.05, .85, 160); sup = .715 + .007 * np.sin(x * 34); P2, P3, P4 = '#55748e', '#6d8ea8', '#3b566e'; CL, MD, ES = ('#7fa3bb', '#94b7ca', '#6c90aa'), ('#54748e', '#64859e', '#48667f'), ('#2c4056', '#36506a', '#26384c')
    T.mancha(caixa(-1, -1, 2, 2), ('#6fd0c0', '#145566', (.3, .74), (.45, .02))); g = np.random.default_rng(8)
    for a, w in ((.10, .05), (.24, .08), (.45, .06), (.62, .09)): T.mancha([(a, .72), (a + w, .72), (a + w * 2.4 + .10, -.05), (a + .02, -.05)], '#c4f0d8', .16)
    # the far bottom: weeds, the piles of a floating garden
    for X_, h, c in ((.045, .46, '#2f8f7a'), (.095, .34, '#247a6c'), (.735, .52, '#2f8f7a'), (.775, .40, '#247a6c'), (.69, .33, '#247a6c')):
        S = ab([(X_, -.02), (X_ + .02, h * .3), (X_ - .015, h * .65), (X_ + .012, h)], 10); T.linha(S, [.010, .007, .004], c, .3)
        for i in range(4, len(S) - 1, 3): folha(T, S[i], pi / 2 + (1, -1)[i % 2] * .85, .070 - .02 * i / len(S), .018, c, .003, -(1, -1)[i % 2] * .7, LN * .7)
    # above: the morning, the canoe, he who fishes and has not looked down
    T.forma(np.vstack([np.stack([x, sup], 1), [(.85, 1), (-.05, 1)]]), '#fbe3b6', .002, .002, .01, tom=0)
    T.mancha(np.vstack([np.stack([x, sup], 1), [(.85, 1), (-.05, 1)]]), ('#fff0cf', '#f0a878', (.45, .72), (.45, .90)))
    q = np.linspace(-.05, .85, 40); T.mancha(np.vstack([np.stack([q, .775 + .018 * np.sin(q * 11) + .008 * np.sin(q * 27)], 1), [(.85, .72), (-.05, .72)]]), '#d98f74', .7)
    M = T.em(.52, .748, .150); n = LN / .150                            # (the fisherman: hat, cloak, the net he lets down)
    corpo(M, cv([(-.30, -.10), (-.26, .30), (-.10, .52), (.10, .52), (.26, .28), (.34, -.10)], 7), '#d9c79c', .014, .020, .15, n, '#a88a5a', None, .07)
    [M.linha(ab([(a, .48), (a * 1.6, .2), (a * 2.2, -.1)]), n * .7, '#8a6a40', .5) for a in (-.08, .04, .13)]
    M.forma(caixa(-.32, .06, .36, .13), VERM, .034, .003, .03, linha=(n * .7, TINTA)); H = M.em(-.03, .50, .42, .20, True)
    rosto(H, PELE, None, n / .42, True, None)
    M.forma(cv([(-.46, .80), (-.14, .92), (-.02, 1.13), (.10, 1.12), (.20, .94), (.40, .76), (.0, .80)], 6), OCRE, .060, .016, .06, linha=(n, TINTA))
    M.linha(ab([(-.20, .87), (.0, .90), (.22, .86)]), .035, VERM)
    M.linha(ab([(-.45, .33), (-.60, .36)]), .01, TINTA)
    M.forma(mo.fita(ab([(-.10, .40), (-.30, .27), (-.52, .36)]), [.14, .11, .08]), PELE, .040, .012, .05, linha=(n, TINTA))
    M.forma(bola(-.55, .37, .06, n=14), PELE, .044, .008, .03, linha=(n, TINTA))
    T.linha(ab([(.437, .803), (.330, .795), (.268, .760)]), .004, '#6b4a2a', .3)
    B = cv([(.150, .775), (.185, .742), (.270, .748), (.450, .745), (.640, .752), (.700, .792), (.712, .765), (.672, .690), (.560, .655), (.400, .650), (.260, .665), (.180, .710)], 9)
    corpo(T, B, '#8a4f2b', .020, .020, .05, LN * 1.2, '#5a2e1a', '#c07a45', .014)
    with T.dentro(B): [T.linha(ab([(.15, y + .02), (.42, y), (.70, y + .02)]), LN * .8, '#4a2414', .5) for y in (.700, .678)]
    for i in range(9): joia(T, .235 + i * .050, .728 + .002 * (i % 2), .0105, .036, ((TURQ, CREME, VERM), (OCRE, CREME, TURQ))[i % 2], False, .7, LN * .5)
    # the net it lets down, the line of the water
    T.linha(np.stack([x, sup], 1), .0085, '#eafbe8'); T.linha(np.stack([x, sup - .007], 1), LN * .9, TINTA, .5)
    T.mancha(np.vstack([np.stack([x, np.minimum(sup, 9)], 1), [(.85, .60), (-.05, .60)]]), '#6fd0c0', .16)
    for i in range(4): T.linha(ab([(.05 + i * .2, .690 - .01 * (i % 2)), (.10 + i * .2, .696), (.16 + i * .2, .688)]), [.001, .005, .001], '#d6f6e2')
    # the tail that comes round, and the hand at its end
    C = ab([(.560, .170), (.690, .170), (.755, .270), (.730, .400), (.620, .455), (.490, .430), (.405, .435), (.386, .494)], 16)
    W = np.linspace(.115, .056, len(C)); f = mo.fita(C, W); T.forma(f, P2, .014, .022, .05, linha=(LN * 1.2, TINTA)); D = direcao(C)
    def ao_longo(X, Y): i = int(np.argmin(np.hypot(C[:, 0] - X, C[:, 1] - Y))); return atan2(D[i][1], D[i][0])
    pelo(T, f, (.36, .10, .80, .52), .021, ao_longo, lambda X, Y: MD if Y < .24 else CL, .036, LN * .45, 2.5, 7, .46)
    for i in range(3, len(C) - 6, 4):
        a = atan2(D[i][1], D[i][0]) - pi / 2; b = C[i] + V([cos(a), sin(a)]) * W[i] * .42
        T.forma(mo.fita(ab([b, b + V([cos(a + .5), sin(a + .5)]) * .018, b + V([cos(a + .9), sin(a + .9)]) * .036]), [.018, .012, .001], (0, 0)), P4, .010, .006, .01, linha=(LN * .8, TINTA))
    for q, c in ((-6, OCRE), (-10, TURQ)):
        e = C[q]; a = atan2(D[q][1], D[q][0])
        T.forma(mo.fita([e - V([-sin(a), cos(a)]) * .036, e + V([-sin(a), cos(a)]) * .036], .015, (0, 0)), c, .044, .008, .008, linha=(LN, TINTA))
    k = .162; mao_aberta(T.em(.386, .494, k, .05), k, '#c4e8ef', .034, LN, 1.15, None)
    # its body: the haunch, the chest, the paws on the stone
    T.forma(cv([(-.05, -.05), (-.05, .075), (.12, .095), (.34, .080), (.58, .100), (.85, .070), (.85, -.05)], 7), '#2c5f66', .008, .020, .05, linha=(LN, TINTA))
    for X_, r_, c in ((.70, .030, CREME), (.765, .022, ROSA), (.045, .024, OCRE2)): concha(T.em(X_, .070, r_, .4), 1, .024, LN / r_)
    rumo = lambda X, Y: 2.9 + (.36 - X) * 1.2 if 0 else -.35 - (Y - .2) * 2.2 + (X - .3) * .4; tons = lambda X, Y: CL if Y > .262 else MD if Y > .170 else ES
    def pata(x_, y_, cor, z):
        f = mo.fita(ab([(x_ + .055, y_ + .15), (x_ + .035, y_ + .07), (x_, y_ + .018)], 8), [.095, .075, .060]); T.forma(f, cor, z, .018, .03, linha=(LN, TINTA)); pelo(T, f, (x_ - .05, y_ + .03, x_ + .12, y_ + .17), .020, lambda X, Y: -1.75, ES if cor == P4 else MD, z + .016, LN * .45, 2.4, 3, .46)
        for d in (-.030, 0, .030):
            T.forma(cv([(x_ + d - .022, y_ - .004), (x_ + d - .018, y_ + .022), (x_ + d + .010, y_ + .026), (x_ + d + .018, y_), (x_ + d - .004, y_ - .014)], 5), cor, z + .008, .010, .015,
                linha=(LN * .9, TINTA))
            T.forma(mo.fita(ab([(x_ + d - .012, y_), (x_ + d - .028, y_ - .006), (x_ + d - .036, y_ - .022)]), [.012, .010, .001], (0, 0)), CAL, z + .010, .006, .006, linha=(LN * .7, TINTA))
    pata(.375, .072, P4, .012)
    Cc = cv([(.205, .285), (.300, .330), (.420, .335), (.540, .310), (.650, .240), (.685, .150), (.650, .085), (.540, .075), (.420, .105), (.330, .110), (.250, .130), (.195, .200)], 10)
    T.forma(Cc, P2, .018, .040, .11, linha=(LN * 1.2, TINTA)); pelo(T, Cc, (.18, .06, .70, .35), .022, rumo, tons, .054, LN * .45, 2.6, 2, .46)
    H2 = cv([(.500, .235), (.580, .265), (.665, .215), (.690, .130), (.640, .070), (.545, .062), (.480, .105), (.470, .175)], 9)
    T.forma(H2, P2, .050, .026, .07, linha=(LN * 1.1, TINTA)); pelo(T, H2, (.45, .05, .70, .28), .021, lambda X, Y: -.9, lambda X, Y: CL if Y > .215 else MD if Y > .13 else ES, .070, LN * .45, 2.6, 4, .46)
    pata(.470, .068, P2, .060); pata(.230, .070, P2, .060)
    T.risco(Cc, LN, TINTA, 0) if 0 else None; pt = cv([(.200, .270), (.275, .285), (.320, .215), (.300, .130), (.225, .125), (.185, .190)], 8)
    T.forma(pt, '#9fc3bf', .060, .018, .05, linha=(LN, TINTA))
    pelo(T, pt, (.18, .12, .33, .29), .024, lambda X, Y: -1.5, ('#9fc3bf', '#b9d8cc', '#86adb0'), .072, LN * .5, 1.8, 5)
    # the head, up to where the light comes from
    k = .300; H = T.em(.268, .345, k, .46, True); nn = LN / k
    for i, a in enumerate(np.linspace(2.2, 4.6, 9)):
        H.forma(mo.fita(ab([(cos(a) * .30 - .06, sin(a) * .28), (cos(a) * .46 - .06, sin(a) * .42), (cos(a - .2) * .62 - .06, sin(a - .2) * .56)]), [.17, .13, .008], (0, 0)), (P2, P3)[i % 2], .062,
            .012, .05, linha=(nn, TINTA))
    cabeca_cao(H, k, P3, .066, LN, 'curta', '#1d1517', '#ffc23e', True, False, '#9fc3bf', .08)
    C2 = cv([(-.44, -.26), (-.45, .0), (-.36, .24), (-.18, .36), (.02, .37), (.08, .26), (.02, .08), (.06, -.10), (-.02, -.22), (-.2, -.32)], 7)
    pelo(H, C2, (-.5, -.36, .12, .40), .080, lambda X, Y: pi + .2 - Y * 1.4, lambda X, Y: CL if Y > .12 else MD, .102, nn * .45, 2.5, 6, .46)
    joia(H, -.10, -.06, .075, .118, (TURQ, CREME, OCRE), True, 1, nn * .8)
    for d in (.05, -.06, -.17): H.linha(ab([(.52, -.03), (.74, .02 + d * 1.6), (.98, .08 + d * 2.6)]), [.016, .012, .003], CAL)
    # fish that go; its breath
    for x_, y_, k_, v, c1, c2, a in ((.130, .585, .085, True, OCRE, VERM, -.5), (.215, .620, .065, True, '#efe0b8', TURQ, -.4), (.640, .575, .080, False, VERM2, OCRE, .4),
            (.560, .605, .060, False, OCRE2, VERM, .3)):
        peixe(T.em(x_, y_, k_, a, v), c1, c2, LN * .9 / k_, 1)
    for x_, y_, r_ in ((.075, .515, .010), (.095, .555, .007), (.060, .580, .012), (.090, .625, .008), (.290, .560, .007), (.500, .560, .009), (.515, .600, .006)):
        T.forma(bola(x_, y_, r_, n=18), '#a6e6d8', .012, .006, .008, linha=(LN * .6, '#145566'))
        T.mancha(bola(x_ - r_ * .3, y_ + r_ * .3, r_ * .3, n=8), '#ffffff')
    return acaba(T)


# ------------------------------ the warrior of the night ------------------------------
def elmo_onca(L, k, z=.03, ln=LN):
    """The jaguar's head worn as a helmet, from the front, 1 wide at the cheeks, its brow at the origin; its jaws stand open round the face."""
    n = ln / k; l = (n, TINTA); P1, P2 = '#d8963c', '#b8742c'
    for s in (-1, 1):
        L.forma(cv([(s * .20, .30), (s * .22, .50), (s * .36, .58), (s * .48, .48), (s * .50, .30), (s * .42, .18)], 8), P1, z + .002, .020, .08, linha=l)
        L.forma(cv([(s * .28, .34), (s * .29, .46), (s * .37, .50), (s * .44, .42), (s * .44, .30), (s * .37, .25)], 7), '#7a3a34', z + .006, .001, .03)
        for q in range(4): L.linha(ab([(s * (.31 + q * .025), .28), (s * (.32 + q * .03), .36), (s * (.31 + q * .035), .43)]), [.022, .014, .002], CREME, .4)
    # the mouth's dark, the lower jaw under his chin
    L.forma(cv(esp([(0, -.16), (.26, -.20), (.36, -.44), (.36, -.80), (.27, -1.04), (.06, -1.13)]), 8), '#1c0c0e', z - .006, .001, .05, linha=l)
    G_ = cv(esp([(0, .47), (.17, .45), (.33, .34), (.43, .16), (.47, -.08), (.46, -.36), (.44, -.66), (.36, -.92), (.28, -1.03), (.27, -.86), (.325, -.62), (.315, -.42), (.25, -.27), (.10, -.21),
        (.02, -.215)]), 8)
    L.forma(G_, P1, z + .010, .034, .16, linha=(n * 1.2, TINTA))
    with L.dentro(G_):
        L.mancha(cv([(.52, .4), (.33, .20), (.38, -.10), (.36, -.45), (.40, -.7), (.30, -1.1), (.6, -1.1)], 6), P2)
        for s in (-1, 1):
            L.mancha(cv([(s * .10, .02), (s * .26, -.05), (s * .40, -.06), (s * .44, -.30), (s * .42, -.60), (s * .34, -.70), (s * .30, -.40), (s * .20, -.24), (s * .05, -.2)], 6), CREME)
            L.mancha(cv([(s * .10, .20), (s * .20, .25), (s * .31, .20), (s * .22, .30)], 5), CREME)
        r = np.random.default_rng(5)
        for x, y, q in ((0, .39, .035), (.09, .35, .040), (.05, .27, .030), (.17, .39, .038), (.25, .31, .040), (.14, .28, .026), (.34, .22, .036), (.40, .06, .040), (.36, -.03, .024),
                (.43, -.10, .034), (.40, -.22, .036), (.45, -.34, .036), (.38, -.40, .026), (.42, -.50, .034), (.38, -.62, .026), (.41, -.74, .032), (.34, -.80, .024), (.35, -.92, .028)):
            for s in (-1, 1) if x else (1,): L.mancha(bola(s * x + r.normal(0, .006), y + r.normal(0, .006), q * 1.12, q * .74, s * (.9 - x), 12), MANCHA)
        for s in (-1, 1): [L.mancha(bola(s * x, y, .011, n=8), TINTA) for x, y in ((.13, -.10), (.18, -.12), (.23, -.12), (.14, -.15), (.20, -.17))]
    # the muzzle: two pads, the nose, the fangs over his brow
    for x, h, w in ((.045, .06, .024), (.095, .06, .024)):
        for s in (-1, 1): L.forma(cv([(s * x - w, -.17), (s * x + w, -.17), (s * x, -.21 - h)], 4), CAL, z + .040, .008, .02, linha=(n * .7, TINTA))
    for s in (-1, 1):
        L.forma(mo.fita(ab([(s * .195, -.19), (s * .215, -.32), (s * .195, -.46)]), [.095, .072, .008], (0, 0)), CAL, z + .044, .016, .04, linha=l)
        L.linha(ab([(s * .205, -.22), (s * .222, -.32), (s * .205, -.40)]), [.02, .016, .004], '#d8c08c')
        corpo(L, cv([(s * .005, -.03), (s * .10, .01), (s * .21, -.04), (s * .265, -.14), (s * .22, -.225), (s * .11, -.230), (s * .010, -.190)], 8), CREME, z + .050, .022, .07, n, '#d9b98a', None,
            .035)
        [L.mancha(bola(s * x, y, .012, n=8), TINTA) for x, y in ((.10, -.07), (.16, -.09), (.21, -.12), (.10, -.13), (.16, -.155))]
        for q in (.05, -.03, -.11): L.linha(ab([(s * .17, -.10 + q * .3), (s * .36, -.06 + q * 1.2), (s * .60, -.04 + q * 2.4)]), [.014, .010, .002], CAL)
    N_ = cv([(-.105, .070), (0, .090), (.105, .070), (.075, .0), (.018, -.050), (-.018, -.050), (-.075, .0)], 6)
    corpo(L, N_, '#a8493f', z + .066, .020, .04, n, '#6e2a28', '#d9826a', .025)
    [L.mancha(bola(s * .045, .012, .020, .013, s * .5, 12), '#1a0808') for s in (-1, 1)]; L.linha([(0, -.05), (0, -.17)], n * 1.2, TINTA, .6)
    # its eyes, that are awake
    for s in (-1, 1):
        L.forma(cv([(s * .085, .075), (s * .14, .19), (s * .25, .225), (s * .345, .165), (s * .30, .070), (s * .18, .045)], 7), TINTA, z + .046, .004, .03)
        E_ = cv([(s * .105, .085), (s * .155, .170), (s * .245, .195), (s * .320, .150), (s * .275, .085), (s * .185, .065)], 7)
        L.forma(E_, '#ffc93c', z + .052, .016, .06, linha=(n * .8, TINTA))
        with L.dentro(E_):
            L.mancha(bola(s * .212, .130, .070, n=22), ('#e2dd5a', '#e88a1e', (s * .212, .115), .075))
            L.mancha(bola(s * .212, .132, .034, .044, n=18), '#0c0908'); L.mancha(caixa(-.4, .172, .4, .3), '#8a5a1a')
        L.mancha(bola(s * .212 - .020, .154, .013, n=10), '#fffdf0')
        L.linha(ab([(s * .055, .030), (s * .10, .085), (s * .155, .182), (s * .25, .208), (s * .350, .150)]), [.012, .030, .034, .034, .010], TINTA, .6)
        L.linha(ab([(s * .10, .06), (s * .075, .0), (s * .10, -.05)]), [.03, .026, .008], TINTA)
    # the jaw below
    J = cv(esp([(0, -1.05), (.14, -1.04), (.26, -.97), (.35, -.93), (.38, -1.00), (.30, -1.14), (.15, -1.22), (.02, -1.235)]), 8)
    [L.forma(cv([(s * x - .024, -1.07 + x * .3), (s * x + .024, -1.07 + x * .3), (s * x, -.99 + x * .3 + h)], 4), CAL, z + .046, .008, .02, linha=(n * .7, TINTA)) for s in (-1, 1) for x,
        h in ((.05, .0), (.11, .0), (.17, .01))]
    [L.forma(mo.fita(ab([(s * .265, -.96), (s * .275, -.86), (s * .250, -.76)]), [.075, .055, .006], (0, 0)), CAL, z + .048, .014, .03, linha=l) for s in (-1, 1)]
    corpo(L, J, P1, z + .052, .026, .07, n * 1.1, P2, None, .04)
    [L.mancha(bola(s * x, y, .028, .018, s * .4, 10), MANCHA) for s in (-1, 1) for x, y in ((.10, -1.15), (.20, -1.10), (.30, -1.02))]


def jaguar():
    T = nova('#123c3a', 51); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#2f7f68', '#0b2430', (.40, .62), .60)); r = np.random.default_rng(4)
    V1, V2, V3, V4 = '#1a5a48', '#247a58', '#2f9668', '#123f38'
    T.forma(bola(.610, .735, .105, n=60), '#f3e7b8', .001, .006, .03, linha=(LN, TINTA)); T.mancha(bola(.650, .755, .092, n=50), '#d9cf96', .6)
    [T.mancha(bola(.610, .735, q, n=60), '#bfe0b0', a) for q, a in ((.150, .13), (.190, .09))]
    for i in range(16): x, y = r.uniform(.2, .8), r.uniform(.62, .89); hypot(x - .61, y - .735) > .13 and T.mancha(bola(x, y, r.uniform(.002, .0045), n=8), '#dff0c0')
    # the wood behind: great leaves, and in the dark between them the others of his band
    for i in range(26):
        s = (-1, 1)[i % 2]; y = .02 + .80 * (i / 26); b = (.40 + s * (.43 + .02 * r.normal()), y); a = (pi if s > 0 else 0) - s * r.uniform(-.1, .9)
        folha(T, b, a, r.uniform(.22, .32), r.uniform(.055, .085), (V4, V1, V2)[int(r.integers(3))], .003 + .0006 * (i % 5), s * r.uniform(.2, .7), LN)
    for x, y, q, a in ((.095, .640, .017, .1), (.715, .560, .016, -.1), (.075, .395, .013, .12)):
        T.forma(bola(x, y, q * 3.2, q * 2.0, a, 24), '#0a1c22', .008, .001, .02)
        for s in (-1, 1):
            E_ = mo.poe(cv([(-.9, 0), (-.2, .62), (.75, .45), (.95, -.1), (.1, -.5)], 6) * [s, 1], x + s * q * 1.35, y, a, q)
            T.forma(E_, '#ffd24a', .012, .006, .01, linha=(LN * .8, TINTA))
            T.mancha(bola(x + s * q * 1.30, y + q * .05, q * .20, q * .46, n=12), '#0c0908')
    # the shoulders and arms in the pelt, low to the ground
    for s in (-1, 1):
        A = cv([(.40 + s * .06, .38), (.40 + s * .16, .372), (.40 + s * .270, .318), (.40 + s * .335, .220), (.40 + s * .335, .110), (.40 + s * .300, -.03), (.40 + s * .10, -.03),
            (.40 + s * .06, .12)], 9)
        T.forma(A, '#cf8c36' if s < 0 else '#b8742c', .012, .040, .10, linha=(LN * 1.2, TINTA))
        manchas(T, A, (.40 + min(0, s * .36), -.03, .40 + max(0, s * .36), .44), .066, .028, 5 + s, a=1.2 * s)
        with T.dentro(A): T.linha(ab([(.40 + s * .19, .02), (.40 + s * .205, .14), (.40 + s * .18, .25)]), [.004, .009, .003], '#6e3f18', .8)
    pt = cv([(.29, .24), (.51, .24), (.55, .10), (.52, -.05), (.28, -.05), (.25, .10)], 7); T.forma(pt, '#b8742c', .030, .020, .06, linha=(LN, TINTA))
    manchas(T, pt, (.24, -.05, .56, .25), .060, .025, 9)
    # the collar, then his head within the jaguar's
    for i, a in enumerate(np.linspace(-2.75, -.39, 15)):
        pena(T, (.40 + cos(a) * .135, .240 + sin(a) * .085), a, .088, .036, (VERM2, PLUMA2, OCRE)[i % 3], .046 + .001 * (i % 2), 0, (LN * .8, TINTA), CREME, None, .72)
    B = ab([(.265, .215), (.32, .160), (.40, .140), (.48, .160), (.535, .215)], 10)
    T.forma(mo.fita(B, .042), TURQ, .056, .012, .018, linha=(LN, TINTA))
    [joia(T, B[i][0], B[i][1], .0135, .066, (CREME, VERM, OCRE), i % 2 == 0, .8, LN * .6) for i in range(3, len(B) - 2, 6)]
    k = .385; E = T.em(.40, .660, k); elmo_ = [None]
    for i in list(range(0, 11, 2)) + list(range(1, 11, 2)):
        a = pi / 2 + (i - 5) * .20
        pena(E, (cos(a) * .30, .10 + sin(a) * .28), a, .62 - .035 * abs(i - 5), .135, (PLUMA, PLUMA2)[i % 2], .020 + .001 * (i % 2), 0, (LN * .8 / k, TINTA), VERM2 if i % 2 else OCRE2, None, .80)
    elmo_onca(E, k, .062); kk = k * .66; H = E.em(0, -.660, .66); H.z0 = .034
    rosto_frente(H, kk, '#a5603a', .034, LN, [(caixa(-.5, .0, .5, .115), '#1f1716'), (caixa(-.5, -.60, .5, -.40), '#a12d22')], '#c98a2a', None, '#7a2a22', 1.4)
    # the wooden sword with its dark stones, held across, the fist closed on it
    S = T.em(.215, .085, 1, -1.02); S.z0 = .078
    for y in np.linspace(.145, .525, 7):
        for s in (-1, 1):
            S.forma([(s * .026, y - .031), (s * .070, y - .029), (s * .092, y - .004), (s * .076, y + .026), (s * .026, y + .031)], '#1c1d28', .002, .008, .016, linha=(LN * .9, TINTA), asp=.22)
            S.mancha([(s * .044, y + .024), (s * .072, y + .021), (s * .086, y - .003), (s * .062, y + .002)], '#9db4d8', .9); S.linha([(s * .064, y + .018), (s * .078, y + .002)], .004, '#ffffff', alfa=.9)
    f = cv([(-.018, -.13), (.018, -.13), (.020, .06), (.040, .115), (.044, .555), (0, .585), (-.044, .555), (-.040, .115), (-.020, .06)], 6)
    corpo(S, f, '#c08048', .006, .014, .024, LN * 1.1, '#8a4f2b', '#e0ab72', .008)
    for y in (.17, .29, .41): S.forma([(-.036, y), (0, y + .035), (.036, y), (.036, y + .022), (0, y + .057), (-.036, y + .022)], VERM, .020, .003, .006, linha=(LN * .7, TINTA))
    a_ = pi / 2 - 1.02                                                 # (the fist closed on the handle, the forearm that comes up to it from the elbow, its cuff of hide)
    g_ = mo.fita(ab([(-.045, .165), (.040, .085), (.135, .070), (.205, .092)], 8), [.120, .112, .094, .078], (0, 0)); T.forma(g_, '#cf8c36', .094, .022, .04, linha=(LN * 1.1, TINTA))
    with T.dentro(g_): [T.risco(bola(x, y, r, r * .8, .4, 14), .0055, MANCHA) for x, y, r in ((.0, .165, .013), (.022, .108, .012), (.060, .126, .012), (.070, .070, .011), (.105, .100, .012), (.140, .052, .009))]
    T.forma(mo.fita([(.158, .118), (.166, .030)], .026, (0, 0)), OCRE, .108, .008, .010, linha=(LN, TINTA)); [T.mancha(bola(.158 + .008 * q, .118 - .088 * q, .0055, n=10), VERM) for q in (.18, .5, .82)]
    mao_(T.em(.222, .090, .150, a_ - pi / 2 + .42), 'punho', '#a5603a', LN * 1.1, .110)
    # the leaves he looks through
    for b, a, K, w, c, cu in (((-.02, .30), -.55, .23, .085, V2, -.5), ((-.03, .12), .35, .17, .07, V3, -.6), ((.83, .33), pi + .55, .22, .085, V2, .5), ((.83, .10), pi - .40, .26, .090, V3, .5),
            ((.60, -.05), pi / 2 + .25, .19, .080, V2, .5), ((.72, -.05), pi / 2 + .05, .25, .085, V3, .4), ((.44, -.05), pi / 2 + .1, .10, .065, V1, -.3)):
        folha(T, b, a, K, w, c, .104, cu, LN * 1.1, '#0f3a30')
    for b, a, K, w, c, cu in (((.83, .42), pi + .62, .24, .080, V3, .5), ((.84, .24), pi - .05, .19, .075, V1, -.4)): folha(T, b, a, K, w, c, .106, cu, LN * 1.1, '#0f3a30')
    return acaba(T, .5)


# ------------------------------ the omens ------------------------------
def aranha(L, k, z=.03, ln=LN, abre=1., gira=0.):
    """A star that comes down as a spider: an eye of light in the middle of eight jointed legs; 1 is its reach."""
    n = min(ln, k * .030) / k; l = (n, TINTA)
    for i in range(12, 0, -1): L.mancha(bola(0, 0, .85 * i / 12, n=40), '#ffd9a0', .035)
    for s in (-1, 1):
        for i, (a, K) in enumerate(((1.12, 1.0), (.50, .92), (-.16, .90), (-.78, 1.0))):
            a1 = a + .42 * abre; j = V([cos(a1) * .46 * s, sin(a1) * .46]); j2 = j + V([cos(a - .55) * .44 * K * s, sin(a - .55) * .44 * K]); f = j2 + V([cos(a - 1.35) * .20 * s, sin(a - 1.35) * .20])
            q = mo.fita(raio_canto([(0, 0), j, j2, f], .06), [.115, .100, .088, .072, .046, .012])
            L.linha(raio_canto([(0, 0), j, j2, f], .06), [.105 + 1.5 * n, .085 + 1.5 * n, .070 + 1.5 * n, .055 + 1.4 * n, .030 + 1.2 * n, n], TINTA, .3)
            L.forma(q, ('#fff3d2', '#f0d8f0')[i % 2], z - .002 * i, .006, .04)
            L.forma(bola(j[0], j[1], .052, n=14), '#c9a6d0', z + .004, .008, .03, linha=(n * .8, TINTA))
    roda(L, 0, 0, .20, 12, .16, .105, ('#f4ecd2', '#c9a6d0'), z + .006, n * .8, (MILHO,), None, .1); L.forma(bola(0, 0, .235, n=34), CAL, z + .012, .022, .14, linha=l); f = bola(0, 0, .232, n=34)
    with L.dentro(f): L.forma(caixa(-.3, .055, .3, .3), VERM2, z + .024, .008, .08, linha=(n, TINTA))
    L.forma(bola(0, -.030, .088, n=22), TINTA, z + .036, .010, .05); L.mancha(bola(-.03, .0, .024, n=10), '#fffdf0')
    L.linha(ab([(-.15, -.115), (0, -.165), (.15, -.115)]), [n * .5, n * 1.2, n * .5], VERM, .4)


def eclipse():
    T = nova('#5c2c58', 61); T.pena = .30; cx, cy = .415, .545; O = T.em(cx, cy); T.mancha(caixa(-1, -1, 2, 2), ('#b04c9c', '#2c1650', (cx, cy), .60)); g = np.random.default_rng(6)
    for i in range(40): a = 2 * pi * i / 40; T.mancha(mo.poe([(.20, -.004), (1., -.030), (1., .030), (.20, .004)], cx, cy, a), ('#d98aa0', '#3a1c48')[i % 2], .20)
    for i in range(44): x, y = g.uniform(.02, .78), g.uniform(.17, .89); hypot(x - cx, y - cy) > .33 and T.mancha(bola(x, y, g.uniform(.0018, .0045), n=8), '#f0e2d8')
    desce = ((.668, .285, .165, .10), (.105, .425, .135, -.14), (.252, .235, .098, .1), (.735, .590, .090, .16), (.108, .665, .075, -.1), (.560, .180, .076, -.12), (.655, .800, .062, .0))
    for X, Y, k, g_ in desce: T.linha(ab([(X, Y), (X + g_ * .04, (Y + .93) / 2), (X, .93)]), .0020 + k * .006, '#efe2f0', alfa=.85)
    # the sun of plumes, and what is left of its gold
    roda(O, 0, 0, .180, 40, .170, .040, ('#8e2320', '#b0342a'), .004, LN * .8, (MILHO, '#e2622a'), OCRE2, .0, pd=.76)
    roda(O, 0, 0, .180, 40, .112, .036, ('#e2622a', MILHO), .008, LN * .8, (CREME,), VERM, pi / 40, pd=.70)
    for i in range(8):
        q = O.em(cos(i * pi / 4) * .205, sin(i * pi / 4) * .205, 1, i * pi / 4 - pi / 2)
        f = [(-.034, 0), (-.022, .050), (0, .118), (.022, .050), (.034, 0)]; q.ouro(f, .014, .010, .018, linha=(LN, TINTA))
        q.forma([(x * .48, .006 + y * .60) for x, y in f], VERM, .022, .004, .008, linha=(LN * .7, TINTA))
    O.ouro(bola(0, 0, .218, n=120), .018, .012, .022, linha=(LN * 1.1, TINTA))
    [O.linha([(cos(a) * .196, sin(a) * .196), (cos(a) * .212, sin(a) * .212)], LN, '#7a4a14', .6) for a in np.arange(60) * pi / 30]
    # the black disc over it: obsidian, its edge bitten by the light, its smoke
    d = V([.012, .010]); D = O.em(d[0], d[1])
    for i, a in enumerate(np.linspace(.3, 2 * pi + .3, 9)[:-1]):
        lingua(D, (cos(a) * .180, sin(a) * .180), a + .5, .115 + .03 * (i % 2), .034, ('#2a1a30', '#43284a')[i % 2], .030, -1, LN * .9, '#7a5a86', 1.0)
    D.forma(bola(0, 0, .198, n=120), '#07050a', .040, .022, .11, linha=(LN * 1.2, '#0a070c'), tom=0)
    with D.dentro(bola(0, 0, .197, n=120)):
        for r_, c in ((.178, '#120c18'), (.140, '#0a070e'), (.100, '#150e1c'), (.060, '#0a070e')): D.mancha(bola(-.02, -.02, r_, n=80), c, .75)
        D.linha(ab([(-.150, .040), (-.118, .098), (-.060, .140), (.0, .154)]), [.002, .016, .013, .002], '#8a7aa8', alfa=.75)
        D.linha(ab([(-.128, .020), (-.108, .062), (-.075, .092)]), [.001, .006, .001], '#c9bfe0', alfa=.7)
        D.linha(ab([(.060, -.150), (.115, -.110), (.150, -.050)]), [.002, .010, .002], '#5a3a6a', alfa=.8)
    # a face in the dark, that is only two lids and a line
    for s in (-1, 1):
        D.linha(ab([(s * .035, .012), (s * .070, -.010), (s * .108, .014)]), [.002, .0065, .002], '#6a5080', .8)
        D.linha(ab([(s * .030, .050), (s * .070, .066), (s * .115, .044)]), [.002, .006, .002], '#43305a', .5)
    D.linha(ab([(-.045, -.082), (0, -.072), (.045, -.082)]), [.002, .006, .002], '#6a5080', .8); D.linha(ab([(.0, .02), (-.010, -.030), (.010, -.040)]), [.002, .004, .002], '#43305a', .5)
    # the city under it, its people out on the steps
    x = np.linspace(-.05, .85, 80)
    T.forma(np.vstack([np.stack([x, .150 + .022 * np.sin(x * 9 + 1) + .008 * np.sin(x * 23)], 1), [(.85, -.1), (-.05, -.1)]]), '#3a1c3c', .004, .006, .02, linha=(LN * .8, TINTA), tom=0)
    def templo(X, Y, w, h, c, z):
        for i in range(4):
            u = w * (1 - i * .21) / 2
            T.forma(caixa(X - u, Y + i * h * .19, X + u, Y + (i + 1) * h * .19), mix(c, '#d98aa0', .10 * i), z + i * .001, .004, .008, linha=(LN * .8, TINTA))
            T.linha([(X - u, Y + (i + 1) * h * .19 - .003), (X + u, Y + (i + 1) * h * .19 - .003)], .003, '#e8a07a', alfa=.8)
        T.forma(caixa(X - w * .055, Y, X + w * .055, Y + h * .76), '#8a4a5c', z + .006, .002, .005, linha=(LN * .7, TINTA))
        [T.linha([(X - w * .05, y), (X + w * .05, y)], .0018, TINTA, .4) for y in np.arange(Y + .008, Y + h * .74, .009)]
        T.forma(caixa(X - w * .12, Y + h * .76, X + w * .12, Y + h * .94), mix(c, '#d98aa0', .3), z + .006, .004, .008, linha=(LN * .8, TINTA))
        T.forma(caixa(X - w * .15, Y + h * .92, X + w * .15, Y + h * 1.02), '#8e2a2c', z + .008, .004, .006, linha=(LN * .8, TINTA))
        T.mancha(caixa(X - w * .035, Y + h * .77, X + w * .035, Y + h * .87), '#ffb84a')
    templo(.200, .060, .260, .165, '#5a3050', .008); templo(.655, .070, .200, .125, '#4d2a48', .007)
    T.forma(np.vstack([np.stack([x, .062 + .008 * np.sin(x * 14)], 1), [(.85, -.1), (-.05, -.1)]]), '#24122a', .014, .008, .02, linha=(LN, TINTA), tom=0)
    for i, (X, h, c, up) in enumerate(((.325, .100, '#c9836a', 1), (.375, .088, '#8a5a78', 0), (.425, .108, '#d9a86a', 1), (.480, .084, '#a8566a', 1), (.525, .098, '#7a6a98', 0),
            (.065, .082, '#a8566a', 0), (.030, .094, '#c9836a', 1), (.760, .092, '#d9a86a', 1))):
        G = T.em(X, .018, h); n = LN * .8 / h
        G.forma(cv([(-.24, -.2), (-.20, .40), (-.10, .62), (.10, .62), (.20, .40), (.24, -.2)], 6), c, .020, .014, .12, linha=(n, TINTA))
        G.forma(bola(.02, .78, .155, .17, n=20), PELE2, .024, .012, .1, linha=(n, TINTA))
        G.forma(cv([(-.16, .72), (-.16, .92), (.02, .99), (.17, .90), (.12, .84), (-.04, .84)], 6), '#1a1016', .030, .008, .06, linha=(n * .7, TINTA))
        for q in ((-1, 1) if up else (1,)):
            f = mo.fita(ab([(q * .17, .50), (q * .36, .62), (q * .33, .98)] if up else [(.14, .50), (.30, .56), (.17, .74)]), [.12, .10, .08])
            G.forma(f, PELE2, .026, .010, .05, linha=(n, TINTA))
    # the stars come down, each on its thread
    for X, Y, k, g_ in desce: aranha(T.em(X, Y, k, g_), k, .052)
    return acaba(T, anos=.45)


def brasa(T, x, y, r, cor='#ffb84a', n=5, k=.16):
    """Light round a flame, laid as the scribe lays it: rings, one over the other."""
    n *= 4
    for i in range(n, 0, -1): T.mancha(bola(x, y, r * (i / n) ** .8, n=60), cor, k * .34)


def fogonovo():
    T = nova('#0f2342', 71); T.pena = .30; g = np.random.default_rng(9); cx = .425; T.mancha(caixa(-1, -1, 2, 2), ('#2f62b0', '#0b1d48', (cx, .60), .62)); brasa(T, cx, .60, .33, '#f0803a', 5, .11)
    for i in range(60):
        x, y = g.uniform(.02, .78), g.uniform(.42, .89)
        if hypot(x - cx, y - .6) > .23: T.mancha(bola(x, y, g.uniform(.0018, .005), n=8), '#f0e2c0')
    for x, y, r in ((.560, .835, .019), (.600, .800, .015), (.612, .848, .014), (.645, .815, .017), (.655, .770, .013), (.582, .765, .012), (.690, .790, .012), (.285, .775, .013), (.150, .640, .015),
            (.700, .610, .014), (.090, .545, .010)):
        estrela(T, x, y, r, .010)
    # the valley: the far mountains, the lake, the towns with no light in them
    x = np.linspace(-.05, .85, 160); terra_ = lambda f, c, z, lin=LN: T.forma(np.vstack([np.stack([x, f], 1), [(.85, -.1), (-.05, -.1)]]), c, z, .008, .02, linha=(lin, TINTA), tom=0)
    terra_(.470 + .040 * np.abs(np.sin(x * 9 + .4)) + .018 * np.sin(x * 21), '#1c3a62', .002); terra_(.425 + .010 * np.sin(x * 13), '#1a3350', .003)
    T.forma(caixa(-.05, .285, .85, .405), '#234d78', .001, .001, .01, linha=(LN * .8, TINTA), tom=0)
    for y in np.arange(.300, .400, .016): T.linha(np.stack([x, y + .003 * np.sin(x * 50 + y * 200)], 1), .0026, '#3d6f9a', alfa=.8)
    for s in (-1, 1): T.mancha([(cx - .02, .40), (cx + .02, .40), (cx + s * .02 + .05, .29), (cx + s * .02 - .05, .29)], '#f0a050', .30)
    for X, Y, w in ((.060, .392, .05), (.125, .384, .036), (.700, .390, .052), (.765, .380, .040), (.640, .384, .032)):
        T.forma(caixa(X - w / 2, Y, X + w / 2, Y + .024), '#152a44', .006, .004, .006, linha=(LN * .8, TINTA))
        T.forma([(X - w * .62, Y + .022), (X + w * .62, Y + .022), (X, Y + .050)], '#0f2036', .008, .004, .006, linha=(LN * .8, TINTA))
        T.mancha(caixa(X - .005, Y + .002, X + .005, Y + .015), '#070d18')
    # the hill, its road that winds down, its faces lit from above
    M = np.vstack([ab([(-.06, .150), (.08, .215), (.20, .300), (.290, .392), (.345, .428)], 10), ab([(.505, .428), (.560, .392), (.650, .300), (.76, .215), (.88, .150)], 10),
        [(.88, -.1), (-.06, -.1)]])
    T.forma(M, '#2a3f52', .014, .020, .08, linha=(LN * 1.2, TINTA))
    with T.dentro(M):
        T.mancha(bola(cx, .46, .34, .30, n=60), '#5a4a4c', .55); T.mancha(bola(cx, .46, .22, .19, n=60), '#a86238', .55); T.mancha(bola(cx, .46, .12, .10, n=60), '#e8924a', .55)
        R_ = ab([(.425, .430), (.385, .392), (.470, .352), (.590, .318), (.585, .268), (.400, .238), (.215, .205), (.205, .135), (.400, .095), (.62, .060), (.72, -.03)], 16)
        T.forma(mo.fita(R_, np.linspace(.020, .072, len(R_))), '#caa070', .034, .003, .01, linha=(LN, TINTA))
        T.linha(R_, np.linspace(.004, .020, len(R_)), '#e8c48c', alfa=.6)
        for q in ((.17, .235), (.30, .335), (.76, .262), (.55, .365), (.10, .13), (.74, .14)):
            L = T.em(q[0], q[1], .055 + .05 * (.4 - q[1])); L.z0 = .03
            (nopal if q[0] < .2 or q[0] > .7 else maguey)(L, **dict(ln=LN * .7 / (.055 + .05 * (.4 - q[1]))))
    # the platform, the two old ones who drew the fire, the fire
    for i, (w, h) in enumerate(((.112, .030), (.090, .026), (.070, .022))):
        y = .420 + sum((.030, .026, .022)[:i])
        T.forma(caixa(cx - w, y, cx + w, y + h), ('#b8683a', '#d9884a', '#efb06a')[i], .040 + .004 * i, .006, .010, linha=(LN, TINTA))
        T.linha([(cx - w, y + h - .004), (cx + w, y + h - .004)], .004, '#ffe0a0')
    yb = .498; brasa(T, cx, yb + .10, .20, '#ffc85a', 4, .20)
    for x_, a, K, W, c, m, sg, z in ((-.055, 2.05, .165, .050, '#c8341f', '#f08a2e', -1, .046), (.055, 1.09, .165, .050, '#c8341f', '#f08a2e', 1, .046),
            (-.030, 1.85, .225, .064, '#d8431f', '#ffb84a', 1, .050), (.032, 1.29, .225, .064, '#d8431f', '#ffb84a', -1, .050), (.000, 1.68, .300, .078, '#e8702a', '#ffd46a', 1, .056),
            (-.014, 1.80, .165, .052, '#f7a32e', '#fff0b0', -1, .064), (.018, 1.36, .175, .050, '#f7a32e', '#fff0b0', 1, .064), (.002, 1.58, .110, .040, '#ffe08a', '#ffffff', 1, .070)):
        lingua(T, (cx + x_, yb), a, K, W, c, z, sg, LN, m, .9)
    for i in range(3):
        T.forma(mo.fita([(cx - .062 + i * .008, yb + .002 + i * .012), (cx + .062 - i * .008, yb + .010 - i * .006 + .008)], .015), ('#6b3a22', '#8a4f2b', '#7a4426')[i], .074 + .002 * i, .008, .008,
            linha=(LN, TINTA))
    for s in (-1, 1):
        G = T.em(cx + s * .118, .444, .118, 0, s > 0); n = LN / .118
        corpo(G, cv([(-.36, .0), (-.34, .34), (-.20, .66), (.02, .72), (.16, .56), (.22, .30), (.44, .18), (.46, .0)], 8), ('#f0e0c0', '#a12d22')[s > 0], .056, .020, .14, n,
            ('#a87a5a', '#5a1614')[s > 0], None, .08)
        G.forma(mo.fita(ab([(.02, .52), (.26, .44), (.50, .58)]), [.13, .11, .08]), PELE, .078, .012, .05, linha=(n, TINTA))
        H = G.em(.02, .70, .44, -.12); H.z0 = .040; rosto(H, PELE, None, n / .44, True, TURQ)
        H.forma(mo.fita(ab([(-.45, .62), (-.24, .80), (.04, .83), (.285, .77)]), .12), (TURQ, OCRE)[s > 0], .034, .012, .05, linha=(n / .44, TINTA))
        [pena(H, (-.18, .90), pi / 2 + a, .55, .14, c, .030, .2, (n / .44, TINTA), CREME) for a, c in ((.9, PLUMA), (.5, VERM2))]
    # the runners: each took his torch from that one fire
    def tocha(G, a, f=1.):
        G.forma(mo.fita([(-.01, -.16), (.02, .15)], [.024, .040]), '#8a4f2b', .036, .008, .01, linha=(.012, TINTA))
        [lingua(G, (.02 + d, .13), pi / 2 + a_, K * f, W, c, .040 + .003 * i, sg, .011, m, .8) for i,
            (d, a_, K, W, c, m, sg) in enumerate(((-.03, .7, .21, .066, '#d8431f', '#f7a32e', 1), (.03, .1, .22, .066, '#d8431f', '#f7a32e', -1), (.0, .45, .26, .080, '#f08a2e', '#ffe08a', 1)))]
    def corre(X, Y, k, vira, traje, cor, cor2, cocar):
        G0 = T.em(X, Y, k, -.10 if not vira else .10, vira); G0.z0 = .046; t = G0.p([(.31, 1.02)])[0]
        brasa(T, t[0], t[1] + k * .1, k * .42, '#ffb84a', 4, .22)
        anda(G0, traje, cor, cor2, PELE, None, cocar, ((.29, .92), (.20, .56)), (-1, -1), meio=lambda G, a: tocha(G, a), passo=1.45, joelho=.07, perneira=(OCRE, (VERM2, CREME)))
    corre(.500, .338, .085, False, 'acolchoado', CREME, VERM, 'simples'); corre(.672, .262, .118, True, 'acolchoado', TURQ, CREME, 'simples')
    corre(.255, .190, .155, True, 'plumas', VERM2, OCRE, 'simples'); corre(.462, .052, .245, False, 'acolchoado', CREME, VERM, 'coluna')
    return acaba(T, anos=.45)


# ------------------------------ a face from the side, close to ------------------------------
def perfil(L, k, pele='#a5603a', z=.02, ln=LN, velho=True, olho='#6e3a16', pint=(), boca='#7e332b'):
    """A face in profile looking along +x, 1 from the chin to the hair, its middle at the origin: big enough for its lids, its lines, its years."""
    n = ln / k; l = (n, TINTA); som = mix(pele, '#3a1610', .45); luz = mix(pele, CREME, .30)
    F_ = cv([(.14, .54), (.27, .43), (.335, .29), (.335, .20), (.350, .145), (.415, .060), (.490, -.045), (.515, -.105), (.470, -.150), (.395, -.150), (.405, -.195), (.430, -.232), (.385, -.255),
        (.420, -.290), (.405, -.330), (.350, -.350), (.375, -.405), (.350, -.475), (.255, -.515), (.10, -.475), (-.07, -.37), (-.17, -.22), (-.20, .10), (-.15, .38), (-.01, .52)], 6)
    corpo(L, F_, pele, z, .036, .20, n * 1.2, som, None, .07); zz = z + .034
    with L.dentro(F_):
        [L.mancha(a, c, .85) for a, c in pint]
        L.mancha(cv([(.12, .02), (.27, -.03), (.30, -.14), (.18, -.22), (.05, -.16), (.03, -.04)], 7), luz, .30)
        L.mancha(cv([(.02, -.24), (.16, -.30), (.22, -.40), (.10, -.44), (-.04, -.34)], 6), som, .45)
        L.linha(ab([(.31, .30), (.345, .17), (.42, .07), (.485, -.03)]), [.01, .035, .040, .03], luz, .4)
        L.mancha(cv([(.13, .18), (.24, .20), (.33, .13), (.30, .05), (.18, .03), (.10, .08)], 7), som, .55)
        if velho:
            [L.linha(ab(q), [n * .4, n * w, n * .4], som, .6) for q, w in (([(.02, .43), (.15, .45), (.27, .39)], 1.3), ([(.00, .355), (.15, .375), (.31, .32)], 1.5),
                ([(.06, .285), (.18, .30), (.32, .255)], 1.2), ([(.08, .13), (-.01, .17), (-.07, .19)], 1.1), ([(.08, .10), (-.01, .10), (-.08, .09)], 1.1),
                ([(.09, .07), (.01, .035), (-.05, .0)], 1.1), ([(.14, .015), (.21, -.015), (.28, .0)], 1.2), ([(.16, -.03), (.22, -.055), (.28, -.045)], 1.),
                ([(.16, -.15), (.10, -.25), (.12, -.35)], 1.5), ([(.30, -.38), (.32, -.41), (.35, -.40)], 1.))]
        L.linha(ab([(.36, -.105), (.315, -.17), (.285, -.26), (.295, -.33)]), [n * .5, n * 1.6, n * 1.4, n * .4], som, .7)
    L.linha(ab([(.385, -.150), (.350, -.125), (.350, -.080), (.390, -.050)]), [n, n * 1.3, n, n * .5], TINTA, .6); L.mancha(cv([(.395, -.140), (.43, -.115), (.46, -.135)], 4), '#3a1610')
    L.mancha(cv([(.315, -.250), (.36, -.215), (.415, -.205), (.430, -.232), (.385, -.256)], 5), boca)
    L.mancha(cv([(.315, -.252), (.385, -.258), (.420, -.290), (.395, -.320), (.345, -.305)], 5), mix(boca, pele, .35))
    L.linha(ab([(.275, -.262), (.33, -.248), (.40, -.256)]), [n * .6, n * 1.6, n], TINTA, .6)
    E = cv([(.135, .110), (.190, .150), (.265, .145), (.305, .105), (.295, .070), (.215, .060)], 7); L.forma(E, '#f4ead6', zz, .010, .05, linha=(n * .7, TINTA))
    with L.dentro(E):
        L.mancha(bola(.265, .112, .034, .044, n=20), olho); L.mancha(bola(.272, .114, .016, .024, n=14), '#0c0807')
        L.mancha(bola(.256, .134, .010, n=8), '#ffffff'); L.mancha(caixa(.1, .135, .32, .2), mix(pele, som, .5), .7)
    L.linha(ab([(.105, .095), (.165, .152), (.245, .162), (.318, .108)]), [n * .6, n * 2., n * 2., n * .8], TINTA, .6)
    L.linha(ab([(.110, .150), (.18, .195), (.26, .195), (.315, .155)]), n * .8, som, .7)
    L.forma(mo.fita(ab([(.085, .205), (.18, .262), (.27, .255), (.340, .205)]), [.010, .040, .048, .020], (0, 0)), '#d9d2c4' if velho else '#1a1210', zz, .006, .02, linha=(n * .7, TINTA))
    corpo(L, cv([(-.11, .13), (-.05, .14), (-.015, .06), (-.03, -.04), (-.06, -.12), (-.105, -.10), (-.13, .0)], 7), pele, zz - .006, .014, .04, n, som, None, .02)
    L.linha(ab([(-.10, .09), (-.05, .10), (-.04, .03), (-.075, -.03)]), n, som, .6)
    return zz


def penteado(L, k, cor, z, ln, mechas, raiz=(.10, .52)):
    """Long hair combed from the brow to the back: a mass, and its strands."""
    n = ln / k; M = cv(mechas, 9); L.forma(M, cor, z, .030, .16, linha=(n * 1.2, TINTA)); return M


# ------------------------------ he who feeds the sun with smoke ------------------------------
def sacerdote():
    T = nova('#f4b9a0', 81); T.pena = .30; sx, sy = .628, .608; T.mancha(caixa(-1, -1, 2, 2), ('#ffe6bd', '#e0808a', (sx, sy), .62))
    for i in range(26): a = 2 * pi * (i + .5) / 26; T.mancha(mo.poe([(.18, -.006), (1.1, -.055), (1.1, .055), (.18, .006)], sx, sy, a), '#fff2d0', .40)
    x = np.linspace(-.05, .85, 140); serra(T, .300, .33, .50, .200, '#b8748c', .003, None, 11); serra(T, .640, .30, .52, .150, '#a05f80', .005, None, 12)
    # the sun as it comes up
    S = T.em(sx, sy)
    [S.forma([(cos(a - .085) * .170, sin(a - .085) * .170), (cos(a) * .262, sin(a) * .262), (cos(a + .085) * .170, sin(a + .085) * .170)], (VERM, OCRE)[i % 2], .010, .008, .02,
        linha=(LN, TINTA)) for i, a in enumerate(np.arange(16) * pi / 8 + pi / 16) if not 2.75 < a < 3.9]
    S.ouro(bola(0, 0, .180, n=100), .014, .012, .02, linha=(LN * 1.1, TINTA))
    S.forma(bola(0, 0, .158, n=90), '#e0502c', .020, .012, .05, linha=(LN, TINTA))
    [S.forma(bola(cos(a) * .137, sin(a) * .137, .0095, n=14), CREME, .032, .004, .006, linha=(LN * .7, TINTA)) for a in np.arange(24) * pi / 12]
    S.linha(np.vstack([bola(0, 0, .118, n=80), bola(0, 0, .118, n=80)[:1]]), LN, '#ffd27a'); S.mancha(bola(0, 0, .112, n=80), '#f2913a')
    # below: the city he watches over, far down, waking
    T.forma(np.vstack([np.stack([x, .275 + .006 * np.sin(x * 20)], 1), [(.85, -.1), (-.05, -.1)]]), '#c98a6a', .008, .004, .02, linha=(LN * .8, TINTA), tom=0)
    T.forma(cv([(.40, .262), (.56, .270), (.86, .262), (.86, .222), (.60, .214), (.42, .226)], 7), '#7fc4bd', .010, .003, .01, linha=(LN * .8, TINTA), tom=0)
    [T.linha(ab([(X, Y), (X + .03, Y + .003), (X + .06, Y)]), [.001, .003, .001], '#e8f4e4') for X, Y in ((.47, .245), (.60, .238), (.70, .252))]
    for X, Y, w in ((.555, .180, .110), (.735, .175, .100)):
        for i in range(4): u = w * (.5 - .10 * i); T.forma(caixa(X - u, Y + i * .021, X + u, Y + i * .021 + .022), (CREME, '#f0cf9a')[i % 2], .016 + .001 * i, .004, .006, linha=(LN * .8, TINTA))
        T.forma(caixa(X - .009, Y, X + .009, Y + .084), VERM2, .022, .003, .004, linha=(LN * .7, TINTA))
        T.forma(caixa(X - .017, Y + .084, X + .017, Y + .108), CREME, .020, .004, .006, linha=(LN * .8, TINTA))
        T.mancha(caixa(X - .006, Y + .084, X + .006, Y + .100), '#5a2a2a')
        T.forma(caixa(X - .021, Y + .104, X + .021, Y + .116), TURQ, .022, .004, .005, linha=(LN * .8, TINTA))
    for X, Y, w in ((.470, .165, .06), (.640, .172, .06), (.455, .115, .07), (.545, .120, .07), (.640, .114, .07), (.730, .120, .07), (.790, .170, .04)):
        T.forma(caixa(X - w / 2, Y - .02, X + w / 2, Y + .018), CREME, .024, .004, .008, linha=(LN * .8, TINTA))
        T.forma(caixa(X - w * .56, Y + .014, X + w * .56, Y + .026), VERM2, .026, .004, .006, linha=(LN * .7, TINTA))
        T.mancha(caixa(X - .007, Y - .02, X + .007, Y + .006), '#5a2a2a')
    # the smoke: one breath that rises, rolls, and lays its great scroll on the sun
    def fumo(P, w, r, v, s, z, c, li, gom=0): voluta(T, ab(P), w, c, v, r, s, z, LN * 1.1, li, gom)
    fumaca(T, [(.505, .530), (.440, .620), (.425, .725), (.500, .800), (.610, .780), (.680, .690)], .078, .078, -1, '#fff6e4', TURQ, .044, 1.45)
    fumaca(T, [(.495, .540), (.425, .590), (.372, .680), (.340, .770)], .046, .042, 1, '#e6d3d0', '#a05f80', .042, 1.3)
    # the temple's edge, its merlons like cut shells
    T.forma(caixa(-.05, -.05, .85, .085), CREME, .050, .010, .02, linha=(LN * 1.1, TINTA))
    T.forma(caixa(-.05, .060, .85, .092), VERM2, .056, .008, .012, linha=(LN, TINTA))
    [T.forma(bola(X, .076, .0095, n=16), CREME, .064, .004, .006, linha=(LN * .7, TINTA)) for X in np.arange(.02, .82, .040)]
    for X in np.arange(.045, .80, .102):
        T.forma([(X - .040, -.02), (X - .040, .016), (X - .024, .016), (X - .024, .034), (X - .008, .034), (X - .008, .050), (X + .008, .050), (X + .008, .034), (X + .024, .034), (X + .024, .016),
            (X + .040, .016), (X + .040, -.02)], TURQ, .060, .006, .010, linha=(LN * .9, TINTA))
        T.forma(bola(X, .016, .0105, n=16), CREME, .068, .004, .006, linha=(LN * .7, TINTA)); T.mancha(bola(X, .016, .0045, n=10), VERM)
    # he: the black robe with the night's stars, the gourd at his back
    G = cv([(.030, .420), (.110, .455), (.235, .440), (.330, .385), (.385, .290), (.400, .160), (.415, .075), (-.05, .075), (-.05, .330)], 9)
    corpo(T, G, '#2b2940', .066, .034, .055, LN * 1.3, '#14131f', '#4a4866', .03)
    with T.dentro(G):
        for X, Y, r in ((.060, .330, .021), (.045, .215, .019), (.135, .255, .021), (.090, .140, .020), (.155, .345, .017), (.215, .190, .019), (.270, .125, .018)): estrela(T, X, Y, r, .100, LN * .8)
        for q in ([(.150, .43), (.120, .32), (.110, .20), (.120, .09)], [(.255, .39), (.255, .28), (.245, .18), (.260, .09)], [(.020, .40), (.0, .28), (-.01, .12)]):
            T.linha(ab(q), [.002, .006, .003], '#0c0b14', .5)
        bd = ab([(.340, .372), (.368, .290), (.372, .180), (.385, .070)], 12); T.forma(mo.fita(bd, .030), VERM2, .100, .006, .01, linha=(LN, TINTA))
        [T.forma(bola(bd[i][0], bd[i][1], .0085, n=14), CREME, .106, .004, .006, linha=(LN * .7, TINTA)) for i in range(3, len(bd), 5)]
    # the farther arm, the vessel, the nearer arm
    PL = '#8f5234'; PS = mix(PL, '#2a100c', .4)
    f = mo.fita(ab([(.335, .345), (.445, .345), (.530, .420), (.560, .462)], 9), [.085, .074, .056, .046])
    T.forma(f, PS, .062, .018, .03, linha=(LN, TINTA))
    [T.forma(mo.fita(ab([(.555 + .010 * i, .455 + .005 * i), (.578 + .009 * i, .478 + .004 * i), (.576 + .008 * i, .506)]), [.019, .018, .014]), PS, .066 + .001 * i, .008, .012,
        linha=(LN * .9, TINTA)) for i in range(3)]
    B = T.em(.505, .470, .170); n = LN / .170; B.z0 = .070
    B.forma(cv(esp([(0, -.36), (.30, -.36), (.32, -.29), (.14, -.16), (.16, -.06), (.44, .10), (.52, .33), (0, .33)]), 7), '#c0562c', .0, .034, .22, linha=(n * 1.2, TINTA))
    B.forma(cv([(-.56, .30), (.56, .30), (.56, .44), (-.56, .44)], 3), OCRE, .020, .016, .06, linha=(n, TINTA))
    for i in range(7): a_ = (i - 3) * .155; B.forma([(a_ - .06, .12 + abs(i - 3) * .02), (a_ + .06, .12 + abs(i - 3) * .02), (a_, .27)], (CREME, TURQ)[i % 2], .036, .004, .02, linha=(n * .7, TINTA))
    [B.forma(bola(a_, .37, .038, n=14), (VERM, TURQ)[i % 2], .038, .008, .02, linha=(n * .7, TINTA)) for i, a_ in enumerate(np.linspace(-.46, .46, 9))]
    B.forma(caixa(-.16, -.16, .16, -.08), TURQ, .036, .008, .03, linha=(n * .8, TINTA))
    for i, a_ in enumerate(np.linspace(-.40, .40, 7)):
        B.forma(bola(a_, .47 + .04 * (i % 2), .085, .07, n=16), ('#ffb84a', '#e8502a', '#fff0b8')[i % 3], .012 + .002 * (i % 2), .012, .05, linha=(n * .8, TINTA))
    for i, (a_, K) in enumerate(((-.26, .34), (.22, .36), (-.02, .46))):
        lingua(B, (a_, .48), pi / 2 + (.2, -.2, .05)[i], K, .16, ('#e8502a', '#e8502a', '#ffb84a')[i], .008, (1, -1, 1)[i], n, ('#ffd27a', '#ffd27a', '#fff6d8')[i], .8)
    br = mo.fita(ab([(.300, .300), (.385, .300), (.440, .365), (.462, .420)], 9), [.105, .088, .062, .050])
    T.forma(br, PL, .100, .026, .04, linha=(LN * 1.2, TINTA)); T.linha(ab([(.40, .290), (.450, .350), (.475, .400)]), [.004, .012, .006], PS, .6)
    M_ = np.vstack([ab([(.185, .400), (.270, .425), (.345, .392), (.412, .372)], 8), ab([(.412, .372), (.416, .300), (.385, .215), (.352, .128)], 8),
        ab([(.352, .128), (.285, .185), (.225, .270), (.185, .400)], 8)])
    T.forma(M_, '#34324a', .112, .014, .030, linha=(LN * 1.2, TINTA)); bo = ab([(.404, .374), (.407, .300), (.375, .215), (.346, .142)], 14)
    with T.dentro(M_):
        T.mancha(cv([(.18, .36), (.26, .30), (.33, .20), (.36, .12), (.25, .12), (.16, .3)], 6), '#1c1b2a', .8)
        [T.linha(ab(q), [.001, .006, .002], '#14131f', .5) for q in ([(.235, .395), (.300, .330), (.360, .225)], [(.290, .405), (.345, .350), (.385, .270)],
            [(.215, .345), (.265, .265), (.335, .170)])]
        T.linha(ab([(.235, .412), (.300, .408), (.375, .378)]), [.002, .009, .002], '#6a6890', .5)
        T.forma(mo.fita(bo, .028, (0, 0)), VERM2, .126, .006, .01, linha=(LN, TINTA))
        [T.forma(bola(q[0], q[1], .0078, n=14), CREME, .133, .004, .006, linha=(LN * .7, TINTA)) for q in bo[2::5]]
    T.risco(M_, LN * 1.2, TINTA); estrela(T, .285, .345, .020, .128, LN * .8); estrela(T, .325, .245, .017, .128, LN * .8)
    T.forma(mo.fita([(.428, .392), (.478, .372)], .024, (0, 0)), TURQ, .130, .010, .012, linha=(LN, TINTA))
    [T.forma(bola(.428 + .05 * q, .392 - .02 * q, .0065, n=12), CREME, .140, .004, .005, linha=(LN * .6, TINTA)) for q in (.2, .5, .8)]
    corpo(T, cv([(.440, .405), (.482, .392), (.505, .415), (.508, .455), (.470, .468), (.440, .445)], 7), PL, .122, .016, .025, LN, PS, None, .008)
    for i in range(4):
        q = V([.466 + .012 * i, .452 - .013 * i])
        T.forma(mo.fita(ab([q, q + [.030, .010 + .003 * i], q + [.056, .004 + .004 * i]]), [.0200, .0190, .0145]), PL, .130 + .001 * i, .010, .012, linha=(LN * .9, TINTA))
        T.forma(bola(q[0] + .056, q[1] + .004 + .004 * i, .0052, .0042, n=10), mix(PL, CREME, .45), .143, .002, .003)
    T.forma(mo.fita(ab([(.447, .440), (.440, .478), (.455, .508)]), [.026, .023, .016]), PL, .134, .012, .014, linha=(LN, TINTA))
    # his head, thrown back to the smoke; the grey hair bound with white, the gourd of the priest
    C = T.em(.205, .555, .300, .30); n = LN / .300; C.z0 = .070
    C.forma(cv([(-.18, -.16), (.16, -.42), (.18, -.72), (-.36, -.70), (-.40, -.34)], 6), PS, .0, .030, .14, linha=(n, TINTA))
    CB = cv([(.12, .56), (-.06, .60), (-.30, .52), (-.47, .28), (-.52, .0), (-.47, -.30), (-.50, -.62), (-.42, -.95), (-.24, -.98), (-.14, -.70), (-.12, -.36), (-.16, -.10), (-.10, .20), (.02, .42)],
        9)
    C.forma(CB, '#a9a6a6', .030, .036, .16, linha=(n * 1.2, TINTA))
    with C.dentro(CB):
        for i in range(11):
            u = i / 10
            C.linha(ab([(.10 - u * .05, .54 - u * .03), (-.10 - .22 * u + .06, .52 - .20 * u), (-.12 - .38 * u + .02, .18 - .10 * u), (-.14 - .34 * u, -.25), (-.16 - .30 * u, -.60),
                (-.24 - .14 * u, -.95)]), [n * .5, n * (.8 + .5 * (i % 2)), n * .5], ('#5e5a60', '#e2dfd8')[i % 3 == 1], .5)
    perfil(C, .300, PL, .036, LN, True, '#5a2e12', [(caixa(-.4, -.02, .10, .06), '#2a2030')])
    for q, w in (([(.17, .475), (.02, .455), (-.22, .33), (-.52, .13)], .115),):
        b_ = ab(q, 10); C.forma(mo.fita(b_, w), CREME, .070, .016, .05, linha=(n, TINTA))
        [C.forma(bola(b_[i][0], b_[i][1], .034, n=16), (VERM, TURQ)[(i // 5) % 2], .082, .008, .02, linha=(n * .8, TINTA)) for i in range(4, len(b_) - 2, 5)]
    C.forma(cv([(-.45, .16), (-.64, .34), (-.80, .28), (-.70, .12), (-.52, .06)], 6), CREME, .060, .014, .06, linha=(n, TINTA))
    C.forma(cv([(-.47, .10), (-.70, .02), (-.82, -.14), (-.66, -.16), (-.50, .0)], 6), '#e6d3b8', .058, .014, .06, linha=(n, TINTA))
    [pena(C, (-.40, .34), 2.2 + a, .60, .15, c, .052, .15, (n, TINTA), CREME, OCRE2) for a, c in ((.32, PLUMA), (-.05, VERM2))]
    joia(C, -.075, -.165, .098, .078, (TURQ, CREME, VERM), True, 1.2, n * .9)
    [C.forma(mo.fita([(-.075 + d, -.27), (-.075 + d * 1.4, -.40)], [.030, .040]), (CREME, VERM, CREME)[i], .080, .006, .02, linha=(n * .7, TINTA)) for i, d in enumerate((-.045, 0, .045))]
    co = ab([(.130, .432), (.190, .392), (.270, .400), (.325, .420)], 10)
    [joia(T, q[0], q[1], .0165, .122, ((TURQ, CREME, VERM), (OCRE, VERM, CREME))[i % 2], i % 2 == 1, .8, LN * .7) for i, q in enumerate(co[1::4])]
    return acaba(T, anos=.6)


# ------------------------------ the dog who takes them over ------------------------------
def xolotl():
    T = nova('#2c2f6b', 91); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#e08a8c', '#232a63', (.12, .40), .60)); x = np.linspace(-.05, .85, 140); g = np.random.default_rng(4)
    for i in range(34): X, Y = g.uniform(.02, .78), g.uniform(.52, .89); T.mancha(bola(X, Y, g.uniform(.0018, .0042), n=8), '#f0e2d0', .9)
    # the evening star
    E = T.em(.095, .480)
    [E.forma([(cos(a - .16) * .030, sin(a - .16) * .030), (cos(a) * (.098, .062)[i % 2], sin(a) * (.098, .062)[i % 2]), (cos(a + .16) * .030, sin(a + .16) * .030)], (CAL, '#ffd98a')[i % 2], .010,
        .006, .010, linha=(LN * .9, TINTA)) for i, a in enumerate(np.arange(8) * pi / 4 + pi / 2)]
    brasa(T, .095, .480, .15, '#ffe6b8', 3, .10); estrela(E, 0, 0, .036, .018, LN * .9)
    # the far shore, and the black river
    serra(T, .16, .345, .40, .085, '#7a4a7c', .003, None, 21); serra(T, .66, .345, .46, .105, '#553a72', .004, None, 22)
    T.forma(caixa(-.05, -.05, .85, .350), '#1d2350', .006, .002, .01, linha=(LN, TINTA), tom=0)
    for i in range(13): Y = .335 - i * .012 - i * i * .0012; T.linha(np.stack([x, Y + .003 * np.sin(x * (44 - 2 * i) + i * 2)], 1), .0026 + .0003 * i, ('#4a5a9a', '#34407c')[i % 2], .3)
    for i in range(9): Y = .335 - i * .030; w = .012 + .006 * i; T.linha(ab([(.095 - w, Y), (.095, Y + .004), (.095 + w, Y)]), [.001, .007, .001], '#ffd98a', .5, alfa=.9)
    PL = '#7b5672'; PS = '#45304c'; L = T.em(.408, 0, 1, 0, True)
    # his mantle behind, his plumes
    M = cv([(-.060, .520), (.030, .530), (.060, .30), (.020, .12), (-.110, .085), (-.205, .120), (-.185, .30), (-.120, .45)], 9)
    corpo(L, M, '#a12d3a', .016, .024, .08, LN * 1.2, '#6a1a30', None, .02)
    with L.dentro(M):
        [L.linha(ab([(-.06 - .02 * i, .50), (-.09 - .03 * i, .30), (-.10 - .03 * i, .10)]), LN, '#5a1428', .5) for i in range(4)]
        bd = ab([(.02, .125), (-.105, .092), (-.205, .126)], 12); L.forma(mo.fita(bd, .034), TURQ, .042, .006, .01, linha=(LN, TINTA))
        [L.forma(bola(q[0], q[1], .0085, n=12), CREME, .048, .004, .005, linha=(LN * .7, TINTA)) for q in bd[1::4]]
    # the soul: small, pale, wrapped, its eyes shut, a green bead at its lips
    A = T.em(.712, .046, .375, .04, True); n = LN / .375; AP = '#dfe6ea'
    for q, al in ((1.25, .10), (1.12, .14)):
        A.mancha(cv([(-.26 * q, -.05), (-.24 * q, .5), (-.20 * q, .95 * q ** .3), (.02, 1.10 * q ** .4), (.24 * q, .95 * q ** .3), (.26 * q, .5), (.26 * q, -.05)], 7), '#cfe6f0', al)
    corpo(A, cv([(-.22, -.05), (-.215, .30), (-.15, .56), (.0, .64), (.14, .56), (.215, .30), (.24, -.05)], 8), AP, .030, .030, .16, n * 1.2, '#9fb0c4', None, .07)
    for i in range(6): y = .04 + i * .088; A.linha(ab([(-.24, y + .035 * (-1) ** i), (.0, y), (.24, y + .04 * (-1) ** i)]), n, '#7a8aa4', .6)
    H = A.em(.015, .60, .46, -.10); H.z0 = .034; nn = n / .46; rosto(H, '#e6dcd6', None, nn, True, TURQ)
    H.mancha(cv([(.10, .53), (.12, .625), (.34, .61), (.375, .53), (.24, .49)], 5), '#e6dcd6')
    H.linha(ab([(.10, .56), (.21, .52), (.35, .555)]), [nn * .8, nn * 1.7, nn * .8], TINTA, .6)
    H.forma(bola(.47, .225, .050, n=14), PLUMA2, .060, .010, .03, linha=(nn * .8, TINTA))
    H.forma(mo.fita(ab([(-.45, .62), (-.24, .80), (.04, .83), (.285, .77)]), .12), CREME, .040, .014, .05, linha=(nn, TINTA))
    # his legs in the water, the kilt, the breast
    for x0, xk, xa, c, z in ((-.045, -.070, -.110, PS, .034), (.045, .115, .085, PL, .044)):
        f = mo.fita(ab([(x0, .270), (xk, .165), (xa, .030)], 9), [.105, .090, .066, .058]); L.forma(f, c, z, .022, .04, linha=(LN * 1.1, TINTA))
        q = V([xk * .45 + xa * .55, .108])
        L.forma(mo.fita([q + [-.040, .006], q + [.040, -.004]], .026, (0, 0)), OCRE, z + .020, .008, .012, linha=(LN, TINTA))
        [L.forma(bola(q[0] + d, q[1] - .022, .010, .013, n=12), CREME, z + .018, .006, .008, linha=(LN * .8, TINTA)) for d in (-.026, 0, .026)]
    TR = cv([(-.085, .490), (.0, .520), (.080, .490), (.110, .410), (.090, .320), (.085, .270), (-.090, .270), (-.090, .340), (-.110, .420)], 9)
    corpo(L, TR, PL, .050, .024, .06, LN * 1.2, PS, None, .025)
    [L.linha(ab([(.030, y), (.070, y + .006), (.095, y + .018)]), [.002, .005, .002], PS, .6) for y in (.375, .355, .335)]
    KI = cv([(-.100, .300), (.0, .290), (.105, .300), (.150, .185), (.060, .160), (-.060, .160), (-.150, .185)], 8); corpo(L, KI, CREME, .070, .020, .05, LN * 1.2, '#c9b08a', None, .02)
    with L.dentro(KI):
        [L.forma(mo.poe([(-.018, 0), (0, .018), (.018, 0), (0, -.018)], X, Y, .1), (VERM2, TURQ)[(i + j) % 2], .092, .003, .006, linha=(LN * .7, TINTA)) for i,
            X in enumerate(np.arange(-.12, .14, .043)) for j, Y in enumerate((.265, .225))]
        L.forma(caixa(-.2, .150, .2, .198), VERM2, .090, .005, .01, linha=(LN, TINTA))
    franja(L, ab([(-.150, .186), (-.060, .160), (.060, .160), (.150, .186)], 9), .042, .021, (PLUMA2, OCRE, VERM2), .068, -1, 17, 0, LN * .8, (CREME,))
    L.forma(mo.fita(ab([(-.104, .305), (.0, .294), (.108, .305)]), .036), OCRE, .096, .010, .016, linha=(LN, TINTA))
    [L.forma(bola(X, .298 + .06 * X * X * 12, .0095, n=14), (VERM, TURQ)[i % 2], .106, .004, .006, linha=(LN * .7, TINTA)) for i, X in enumerate(np.linspace(-.085, .088, 7))]
    L.forma(cv([(-.030, .300), (.030, .300), (.040, .170), (.0, .125), (-.040, .170)], 5), VERM2, .098, .010, .02, linha=(LN, TINTA))
    [L.forma(mo.fita([(-.034, Y), (.034, Y)], .012, (0, 0)), (CREME, OCRE)[i % 2], .108, .003, .005, linha=(LN * .7, TINTA)) for i, Y in enumerate((.255, .220, .185))]
    # the arm that leads, the arm that lifts the staff
    def braco_(S, E_, M_, c, z, w=(.082, .070, .054, .044)): f = mo.fita(ab([S, E_, M_], 10), w); L.forma(f, c, z, .022, .035, linha=(LN * 1.1, TINTA)); return f
    braco_((-.078, .455), (-.138, .358), (-.205, .285), PL, .074); q = V([-.195, .302]); L.forma(mo.fita([q + [-.030, 0], q + [.030, .004]], .026, (0, 0)), TURQ, .098, .008, .012, linha=(LN, TINTA))
    AM = T.em(.712, .046, .375, .04, True)
    f = mo.fita(ab([(.10, .47), (.13, .42), (.115, .47)]) if 0 else ab([(.02, .46), (.12, .44), (.20, .53)]), [.11, .10, .075])
    AM.forma(f, '#cdd8e0', .078, .012, .05, linha=(n, TINTA))
    P_ = L.em(-.214, .262, .105, -.45); P_.z0 = .092; nk = LN / .105
    corpo(P_, cv([(-.24, .28), (.24, .28), (.34, -.02), (.26, -.30), (-.20, -.34), (-.34, -.05)], 7), PL, .0, .014, .1, nk, PS, None, .06)
    [P_.forma(mo.fita(ab([(-.24 + i * .16, .0), (-.27 + i * .16, -.26), (-.16 + i * .14, -.44)]), [.17, .16, .13]), PL, .008 + .001 * i, .012, .06, linha=(nk, TINTA)) for i in range(4)]
    st = [(.232, .060), (.206, .560)]; L.forma(mo.fita(st, .020), '#8a4f2b', .084, .012, .010, linha=(LN, TINTA))
    [L.forma(mo.fita([V(st[0]) + (V(st[1]) - st[0]) * u + [-.013, 0], V(st[0]) + (V(st[1]) - st[0]) * u + [.013, 0]], .014, (0, 0)), c, .094, .005, .006, linha=(LN * .8, TINTA)) for u,
        c in ((.34, OCRE), (.42, TURQ), (.86, OCRE))]
    braco_((.070, .455), (.140, .360), (.212, .400), PL, .082); q = V([.186, .388])
    L.forma(mo.fita([q + [-.012, .028], q + [.014, -.028]], .024, (0, 0)), TURQ, .106, .008, .012, linha=(LN, TINTA))
    P_ = L.em(.214, .404, .105, .05); P_.z0 = .100; punho_(P_, .105, PL, .0)
    # the breast jewel: the shell cut like the wind; the collar of plumes
    roda(L, .010, .500, .070, 15, .064, .030, (PLUMA, VERM2, PLUMA2), .090, LN * .8, (CREME, OCRE), None, -2.95, 2.75)
    cl = ab([(-.080, .470), (-.030, .425), (.030, .420), (.092, .460)], 10)
    [joia(L, q[0], q[1], .0155, .112, ((TURQ, CREME, VERM), (OCRE, VERM, CREME))[i % 2], i % 2 == 0, .8, LN * .7) for i, q in enumerate(cl[1::4])]
    W_ = L.em(.022, .372, .044, .1); W_.z0 = .110
    r5 = [(cos(a) * (1.0 if i % 2 == 0 else .72), sin(a) * (1.0 if i % 2 == 0 else .72)) for i, a in enumerate(np.arange(10) * pi / 5 + pi / 2)]
    W_.forma(cv(r5, 4), CAL, .0, .012, .2, linha=(LN / .044, TINTA))
    voluta(W_, ab([(.05, -.55), (.40, -.10), (.18, .32)]), .20, VERM2, 1.4, .28, 1, .012, LN * .7 / .044)
    # his head: the bare dog, wrinkled, kind, the ears of the listener
    k = .300; H = L.em(.022, .612, k, .02); nn = LN / k
    for i in list(range(0, 9, 2)) + list(range(1, 9, 2)):
        a = 2.52 + (i - 4) * .175
        pena(H, (cos(a) * .22 - .14, .02 + sin(a) * .22), a, .74 - .035 * abs(i - 4), .165, (PLUMA, VERM2, PLUMA2)[i % 3], .040 + .001 * (i % 2), .15, (nn * .9, TINTA), CREME if i % 3 != 1 else OCRE,
            None, .78)
    cabeca_cao(H, k, PL, .112, LN, 'alta', '#1d1517', '#f0a63a', False, True, '#9a828c', .0, True)
    H.forma(mo.fita(ab([(-.42, .10), (-.30, .31), (-.10, .425), (.10, .41), (.24, .31)], 9), .10), TURQ, .176, .012, .04, linha=(nn, TINTA))
    [H.forma(bola(X, Y, .036, n=16), c, .188, .008, .02, linha=(nn * .8, TINTA)) for X, Y, c in ((-.33, .27, CREME), (-.17, .395, VERM), (.02, .43, CREME), (.17, .365, VERM))]
    joia(H, -.27, -.07, .100, .172, (OCRE, CREME, TURQ), True, 1.3, nn * .9)
    H.forma(mo.fita(ab([(-.27, -.17), (-.28, -.32), (-.24, -.46)]), [.05, .06, .075]), CAL, .160, .008, .02, linha=(nn * .8, TINTA))
    # the river over their feet, the flowers that show the way
    y = .118 + .006 * np.sin(x * 34); T.mancha(np.vstack([np.stack([x, y], 1), [(.85, -.1), (-.05, -.1)]]), '#1d2350', .78); T.linha(np.stack([x, y], 1), .0060, '#8a9ad0', alfa=.9)
    for cx_, w in ((.33, .075), (.50, .050), (.712, .095)): T.linha(ab([(cx_ - w, .117), (cx_ - w * .4, .108), (cx_ + w * .4, .108), (cx_ + w, .117)]), [.001, .007, .007, .001], '#dfe6f4')
    for X, Y, r in ((.060, .078, .030), (.150, .038, .034), (.255, .075, .024), (.300, .024, .030), (.440, .050, .026), (.560, .028, .032), (.700, .046, .028), (.045, .015, .024), (.165, .140, .021),
            (.060, .170, .019), (.125, .215, .016), (.070, .250, .013)):
        c = T.em(X, Y, r, X * 9); c.z0 = .070
        [c.forma(cv([q for i in range(n_) for q in ((cos(i * 2 * pi / n_ - .16) * R, sin(i * 2 * pi / n_ - .16) * R), (cos(i * 2 * pi / n_ + .16) * R, sin(i * 2 * pi / n_ + .16) * R),
            (cos((i + .5) * 2 * pi / n_) * R * .82, sin((i + .5) * 2 * pi / n_) * R * .82))], 3), cc, .0 + .006 * j, .008, .12, linha=(min(LN * .8 / r, .09), TINTA)) for j,
            (R, n_, cc) in enumerate(((1, 11, '#e2702a'), (.70, 9, '#f29a35'), (.40, 6, '#ffc85a')))]
    return acaba(T, anos=.6)


FAZ = dict(quetzalcoatl=quetzalcoatl, tonatiuh=tonatiuh, xolotl=xolotl, jaguar=jaguar, sacerdote=sacerdote, ahuizotl=ahuizotl, cipactli=cipactli, xiuhcoatl=xiuhcoatl, fogonovo=fogonovo,
    eclipse=eclipse)


if __name__ == '__main__': banca('asteca', FAZ)
