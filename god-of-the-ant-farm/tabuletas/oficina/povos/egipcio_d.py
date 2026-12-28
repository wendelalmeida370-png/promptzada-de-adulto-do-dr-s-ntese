# egipcio_d: the Egyptian tablets thought anew by the hand that joins the three others (the flood, Imhotep, and those that follow), with the hand of egipcio_a.
# First what they share — little people an inch high who still have hands and a shirt, palms, houses, water in bands —, then each picture, one function each.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
from egipcio_fim import acaba
import egipcio_a as _a
from egipcio_a import (f, ou, l, ct, ao_longo, pregas, braco, mao, perna, pe, linho, colar, faixa, tronco, cabeca, manga, folha_nova, ankh, estrelas, asa3, cetro,
    cabeca_falcao, coroa_dupla, hipopotamo, garca_voa, feixe, folha_arvore, babuino, olho, aro, mx, LN, LF, LA, PREGA, HOMEM, MULHER, NEGRO, VELHO)
import egipcio_c as _c
from egipcio_c import sopro, faixa_cor, membro, nuca, fogo, joia
from egipcio_plano import AZUL, GESSO, VERM, OURO, TURQ, OCRE, VERDE, TINTA, SANG, VERDE2, AZUL2, OCRE2, VERM2, lotus, botao, umbela, papiro, ziguezague, vaso, borboleta
import egipcio_plano as ep
NOITE, LAPIS, LINHO = '#0f1a3c', '#22407f', '#f3ecda'


# ------------------------------ what they share ------------------------------
def gentinha(T, x, y, u, faz='puxa', i=0, z=.02, vira=False, alto=1.):
    """A person two inches high, drawn as the great ones are: head in profile, a shirt to the knee, hands. puxa (leans on a rope), verte (pours a jar), festa (both arms up), anda."""
    L = T.em(x, y, u, 0, vira); L.v = vira; P = ('#8f4d2c', '#b06a3e', '#6f3f28', '#9c5630', '#c08650')[i % 5]; ln = .0016; g = dict(puxa=-.40, verte=-.10, festa=0., anda=0.)[faz]
    pes = dict(puxa=[((-.3, 8.6), (-1.5, 4.7), (-4.4, 1.0)), ((.4, 8.6), (2.6, 5.4), (1.7, .9))], verte=[((-.3, 8.6), (-.9, 4.7), (-1.4, .9)), ((.4, 8.6), (1.2, 4.7), (1.2, .9))],
        festa=[((-.3, 8.6), (-.7, 4.7), (-.9, .9)), ((.4, 8.6), (.8, 4.7), (.9, .9))], anda=[((-.3, 8.6), (-1.1, 4.7), (-2.6, .9)), ((.4, 8.6), (1.6, 4.9), (2.0, .9))])[faz]
    for a, b, c in pes:
        f(L, membro([(*a, 1.35, 1.35), (*b, .85, .85), ((b[0] + c[0]) / 2 - .1, (b[1] + c[1]) / 2, .85, .75), (*c, .50, .50)], 5), P, z, .003, .005, ln)
        f(L, ct([(c[0] - .8, .75), (c[0] - .75, .05, 1), (c[0] + 2.3, .05, 1), (c[0] + 2.2, .55), (c[0] + .6, 1.3)], 4), P, z, .002, .004, ln)
    M = L.em(0, 9., 1., g); M.v = vira; cor = (LINHO, '#f6e3bd', '#efe6d6', LINHO)[i % 4]
    f(L, ct([(-1.7, 9.8, 1), (1.7, 9.8, 1), (3.0 if faz in ('puxa', 'anda') else 2.2, 4.9, 1), (-2.7 if faz in ('puxa', 'anda') else -2.2, 4.9, 1)], 3), cor, z + .002, .004, .006, ln)
    t = ct([(-1.55, -.3, 1), (-1.7, 2.4), (-2.5, 4.6), (-1.7, 5.6), (-.6, 6.0, 1), (.7, 6.0, 1), (1.8, 5.6), (2.5, 4.6), (1.7, 2.4), (1.55, -.3, 1)], 4)
    bracos = dict(puxa=[[(-1.9, 4.9), (.6, 2.9), (3.6, 3.4)], [(1.9, 4.9), (3.4, 3.2), (6.2, 4.2)]], verte=[[(-1.9, 4.9), (.2, 2.8), (3.0, 3.2)], [(1.9, 4.9), (3.6, 4.0), (4.6, 5.0)]],
        festa=[[(-1.9, 4.9), (-4.3, 5.9), (-4.6, 9.2)], [(1.9, 4.9), (4.3, 5.9), (4.6, 9.2)]], anda=[[(-1.9, 4.9), (-2.6, 2.4), (-1.6, .2)], [(1.9, 4.9), (2.8, 2.6), (4.8, 2.2)]])[faz]
    bra = lambda b, zz: (f(M, membro([(*b[0], .95, .95), (*b[1], .72, .72), (*b[2], .50, .50)], 5), P, zz, .003, .005, ln), f(M, bola(*b[2], .72), P, zz + .0005, .003, .004, ln))
    bra(bracos[1], z + .003); f(M, t, cor, z + .004, .005, .010, ln)
    with M.dentro(t): [l(M, [(-.4 + k * .55, 6), (-1.4 + k * .62, -.3)], .0010, PREGA, .4) for k in range(5)]
    f(M, mo.fita([(-1.7, .0), (1.7, .0)], .9), (VERM, AZUL2, TURQ, VERM2)[i % 4], z + .005, .002, .003, ln)
    H = M.em(.2, 7.7, 1., -g * .55); f(H, ct([(-.75, -2.0, 1), (.75, -2.0, 1), (.8, -1.0), (-.7, -.8)], 3), P, z + .0045, .003, .005, None)
    f(H, ct([(1.55, 1.15), (1.72, .45), (2.25, -.05, 1), (1.72, -.35), (1.80, -.75), (1.60, -1.25), (.6, -1.5), (-1.2, -.6), (-1.6, .8), (-.2, 1.9)], 5), P, z + .005, .005, .010, ln)
    f(H, ct([(1.55, 1.10, 1), (.55, .85), (.30, -.10), (-.35, -.75), (-1.55, -1.0), (-2.05, .2), (-1.5, 1.8), (.1, 2.35), (1.25, 1.9)], 5), '#211817', z + .0055, .004, .006, ln)
    H.mancha(bola(1.12, .28, .36, .20), '#fbf3e2'); H.mancha(bola(1.20, .28, .17), TINTA); bra(bracos[0], z + .007)
    return M, bracos


def palmeira(T, x, y0, y1, r, z=.004, tomba=0., seed=0, cor=('#4f8a4a', '#2c5f3c'), tronco='#8a5f3a'):
    """A date palm: the trunk ring over ring, the fronds leaflet by leaflet, two bunches of dates."""
    g = np.random.default_rng(seed); P = ab([(x, y0), (x + tomba * .35, (y0 + y1) / 2), (x + tomba, y1)], 12); w = r * .16
    T.forma(mo.fita(P, [w * 1.25, w, w * .9], (0, 0)), (tronco, mix(tronco, '#3a2418', .5), (x - w, y0), (x + w * 1.4, y0)), z, .005, w * .5, linha=(LF, TINTA))
    n = int((y1 - y0) / (w * .62))
    for i in range(n): q = P[int((i + .5) / n * (len(P) - 1))]; T.linha([(q[0] - w * .5, q[1] + w * .16), (q[0], q[1] - w * .14), (q[0] + w * .5, q[1] + w * .16)], .0016, '#3a2418', .6)
    c = P[-1]
    for a, k in sorted(((a, g.uniform(.86, 1.08)) for a in np.linspace(-.42, pi + .42, 11)), key=lambda q: -abs(q[0] - pi / 2)):
        t = np.linspace(0, 1, 14); s = -1 if a > pi / 2 else 1; an = a - s * t * (1.15 - .25 * sin(a))
        q = c + np.stack([np.concatenate([[0], np.cumsum(np.cos(an[1:]))]), np.concatenate([[0], np.cumsum(np.sin(an[1:]))])], 1) * r * k / 13
        m = np.stack([-np.sin(an), np.cos(an)], 1); lado = []
        for f in (1, -1):
            for i in range(1, 14): lado.append((i, f))
        fo = [q[0]] + [q[i] + m[i] * r * .15 * sin(min(1., i / 13 * 1.15) * pi * .92) ** .6 for i in range(1,
                14)] + [q[i] - m[i] * r * .15 * sin(min(1., i / 13 * 1.15) * pi * .92) ** .6 for i in range(13, 0, -1)]
        T.forma(fo, (cor[0], cor[1], tuple(c), tuple(q[-1])), z + .002 + .0002 * k, .004, .008, linha=(LF * .8, '#17301f'))
        for i, f in lado: T.linha([q[i] - (q[i] - q[i - 1]) * .8, q[i] + m[i] * f * r * .125 * sin(min(1., i / 13 * 1.15) * pi * .92) ** .6 + (q[i] - q[i - 1]) * .3], .0013, '#17301f', .4)
        T.linha(q, .0024, '#b9c972', .2)
    for s in (-1, 1):
        for i in range(12): u = i / 11; T.forma(bola(c[0] + s * r * (.12 + .05 * (i % 3 - 1)), c[1] - r * (.08 + .30 * u), r * .036), '#a8452a', z + .006, .003, .004, linha=(LF * .5, TINTA))


def casa(T, x, y, w, h, z, gente_=0, cor='#efe2c2'):
    """A house of mud brick, whitewashed, the water already at its door; those who live there are on the roof, and glad."""
    T.forma([(x - w / 2, y - .10), (x + w / 2, y - .10), (x + w * .46, y + h), (x - w * .46, y + h)], (cor, '#c9b184', (x - w * .3, y + h), (x + w * .5, y)), z, .003, .01, linha=(LN * .8, TINTA))
    T.forma(caixa(x - w * .50, y + h - .003, x + w * .50, y + h + .012), '#f8efd6', z + .002, .002, .005, linha=(LF, TINTA))
    for i in range(3): u = x - w * .28 + i * w * .28; T.forma(caixa(u - .010, y + h * .52, u + .010, y + h * .78), '#4a3430', z + .001, -.001, .004,
            linha=(LF * .8, '#a8652b')); T.linha([(u, y + h * .52), (u, y + h * .78)], .0014, '#d9c08a')
    T.linha([(x - w * .47, y + h * .34), (x + w * .47, y + h * .34)], .004, VERM, .3); T.linha([(x - w * .47, y + h * .26), (x + w * .47, y + h * .26)], .003, AZUL2, .3)
    for i in range(gente_): gentinha(T, x + (i - (gente_ - 1) / 2) * w * .36, y + h + .011, .0046, 'festa', i + int(x * 40), z + .004)


# ------------------------------ the Nile in flood ------------------------------
def nilo():
    """The broad lord of the flood walks in his own water; he has the whole river in one jar, and he is pouring it out over the foot of the world."""
    T = folha_nova('#d9d49a', 93); O = T.em(0, 0); g = np.random.default_rng(17); PELE = '#3a7fb4'
    faixa_cor(T, [(0, '#f7e3a0'), (.40, '#e3dc9c'), (.75, '#a9cda0'), (1, '#6fb09c')], 0, .30, 0, .9); sopro(T, '#fff6cc', .60, .60, .34, .9)
    # the star that comes back with the water
    for i in range(16): a = 2 * pi * i / 16; T.linha([(.612 + r * cos(a), .752 + r * sin(a)) for r in (.040, .070, .105 if i % 2 else .080)], [.0006, .0040, .0006], '#fff3b8', alfa=.9)
    estrelas(T, [(.612, .752, .044, 0)], .004)
    # the far shore: palms and houses, the water at their doors
    T.forma(ct([(-.1, .405, 1), (.10, .420), (.35, .412), (.62, .422), (.9, .410, 1), (.9, .2, 1), (-.1, .2, 1)], 6), ('#7fae58', '#4c8450', (0, .42), (0, .34)), .001, .002, .02, linha=(LF, '#2c5a38'), tom=0)
    for x, y0, y1, r, t, k in ((.055, .36, .640, .125, .014, 3), (.150, .38, .535, .075, -.006, 5), (.622, .37, .575, .075, .004, 6), (.785, .36, .655, .110, -.010, 4)): palmeira(T, x, y0, y1, r, .0025, t, k)
    casa(T, .703, .400, .120, .085, .005, 2); casa(T, .060, .395, .125, .075, .005, 2)
    T.forma(caixa(-.1, -.1, .9, .392), ('#58b3a4', '#1f6f78', (0, .39), (0, .12)), .003, .002, .008, linha=(LF, '#12404c'), tom=0); ziguezague(T, -.05, .85, .10, .384, .021, .046, .0050, .0026, '#c9efdc', 7, .75)
    for x, y, r, k in ((.655, .325, .034, 'azul'), (.050, .285, .038, 'rosa')): q = T.em(x, y, r); q.z0 = .004; lotus(q, k, 7, 1.05)
    # the god
    u = .0475; L = T.em(.300, .330, u); escuro = mx(PELE, TINTA, .14)
    perna(L, (.7, -.6), (1.9, -3.9), (1.2, -8), escuro, .010, 1, 1.15, 0., None); perna(L, (-.7, -.6), (-1.0, -4.4), (-2.4, -8), PELE, .011, 1, 1.15, 0., None)
    s_ = ct([(-1.90, .2, 1), (-2.35, -1.0), (-2.70, -4.9, 1), (3.35, -4.7, 1), (2.75, -1.0), (1.95, .2, 1)], 6)
    linho(L, s_, [(-1.7, 0), (-2.2, -1.6), (-2.6, -4.9)], [(1.8, 0), (2.6, -1.6), (3.3, -4.7)], 19, z=.014, carnes=(ct([(-1.9, -.4), (-.2, -.6), (.3, -5), (-2.3, -5)]), ct([(.1, -.5), (2.1, -.4), (3.2, -5), (.9, -5)])), pele=PELE,
        barra=([(-3, -4.2), (0, -4.45), (3.6, -4.0)], LAPIS), red=.009, omb=.05, alfa=.30)
    av = ct([(-.85, .1, 1), (1.05, .1, 1), (1.30, -3.9, 1), (-.95, -4.0, 1)], 3); f(L, av, LAPIS, .021, .003, .010)
    with L.dentro(av):
        for j in range(12):
            for i in range(-3, 5): f(L, caixa(i * .40 - .19 + j * .012, -.18 - j * .34 - .27, i * .40 + .16 + j * .012, -.18 - j * .34), (OCRE2, TURQ, VERM, TURQ)[(i + j) % 4], .0215, .002, .004, None)
    ombro = (2.95, 3.72)
    braco(L, ombro, (4.75, 4.55), (6.55, 3.35), escuro, None, .020, -1, esc=1.12, pulso=None)              # (the far arm, over the jar: its hand comes after)
    B = tronco(L, 0, 0, 0, 'tunica', cint=1.95, larg=1.16, cinta=OURO, z=.018); T.__dict__.setdefault('montes', []).append((*B.p([(.1, 1.25)])[0], .085, .055, 0., .006, len(T.niv) - 2))
    l(B, ab([(-1.5, 1.2), (.1, .72), (1.7, 1.25)], 6), [.0006, .0026, .0006], PREGA, .5); [l(B, [(k * .9 - .2, -.3), (k * 1.1 - .2, -1.5)], .0034, VERM, .4) for k in ()]
    # the jar, as long as his trunk
    ang = -.50; J = T.em(.520, .462, .365, ang + pi / 2 - pi)
    jar = ct([(-.105, .52, 1), (-.070, .44), (-.090, .375), (-.200, .255), (-.240, .07), (-.180, -.18), (-.095, -.36), (-.110, -.43, 1), (.110, -.43, 1), (.095, -.36), (.180, -.18), (.240, .07), (.200, .255), (.090, .375), (.070, .44), (.105, .52, 1)], 7)
    # (the river first: it leaves the jar's mouth in one fall, turns under it and runs away over the whole foot of the picture)
    fora = ab([(.700, .418), (.756, .392), (.798, .300), (.822, .190), (.835, .060), (.760, -.030), (.480, -.050), (.250, -.050), (-.06, -.050)], 10)
    dentro = ab([(.668, .334), (.700, .290), (.702, .226), (.668, .176), (.580, .150), (.440, .156), (.300, .148), (.140, .160), (-.06, .150)], 10)
    rio = np.vstack([fora, dentro[::-1]]); lodo = np.vstack([dentro + [0, .0], (dentro + np.stack([np.interp(np.arange(len(dentro)), [0, 18, 34, 80], [-.004, -.006, -.018, -.004]),
        np.interp(np.arange(len(dentro)), [0, 24, 38, 80], [0, .014, .034, .036])], 1))[::-1]])
    T.forma(lodo, ('#4a3428', '#2a1c18', (0, .20), (0, .14)), .026, .006, .014, linha=(LN, TINTA), tom=0)
    for i in range(27):                                              # (the black silt, and in it, already, the green)
        q = dentro[int(26 + i / 26 * (len(dentro) - 32))]; h = .030 + .024 * g.random(); x, y = q[0], q[1] + .024
        for d in (-1, 0, 1): c = ct([(x - .003, y, 1), (x + d * h * .22 - .0030, y + h * .55), (x + d * h * .55, y + h * (1 - .22 * abs(d)), 1), (x + d * h * .22 + .0044, y + h * .50), (x + .003, y, 1)], 5); T.forma(c,
            ('#8fc254', '#4f8f3c')[(i + d) % 2], .029, .003, .005, linha=(.0013, '#1d3a22'), tom=0)
    T.forma(rio, ('#3fb0b2', '#146078', (.70, .36), (.35, -.02)), .030, .012, .040, linha=(LN * 1.1, '#0c3646'), tom=0)
    with T.dentro(rio):
        for i, k in enumerate(np.linspace(.07, .93, 12)):
            P = fora + (dentro - fora) * k; t = np.arange(len(P)); d = np.gradient(P, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); P = P + np.stack([-d[:, 1], d[:, 0]], 1) * (np.sin(t * 1.25 + i * 1.7) * .0030)[:, None]
            T.linha(P, [.0030, .0052 if i % 3 == 0 else .0036, .0050 if i % 3 == 0 else .0030], ('#f2fff0', '#0e4a62', '#9fe6d4')[i % 3], .5, alfa=.95)
        sopro(T, '#eafff2', .715, .30, .055, .55, .10)
    for x, y, k, a, v, q in ((.175, .070, .185, .05, True, 'tilapia'), (.415, .062, .165, -.06, True, 'tainha'), (.610, .088, .140, -.35, True, 'tilapia')): E_ = T.em(x, y, k, a, v); E_.z0 = .036; ep.peixe(E_, q)
    J.forma(jar, ('#d67a42', '#7e3220', (-.12, .1), (.25, -.05)), .036, .020, .060, linha=(LN / J.k, TINTA), tom=0)
    with J.dentro(jar):
        for y, c, e in ((.215, OCRE2, .022), (.165, LAPIS, .050), (.115, OCRE2, .022), (-.215, OCRE2, .018), (-.250, LAPIS, .030)): J.linha(ab([(-.3, y + .03), (0, y - .015), (.3, y + .03)]), e, c, .3)
        for i in range(9): x = -.235 + i * .059; J.forma(ct([(x, .085, 1), (x + .026, -.02), (x, -.175, 1), (x - .026, -.02)], 5), (LAPIS, TURQ, VERM)[i % 3], .0365, .019, .060, linha=(LF * .7 / J.k, TINTA), tom=0)
    J.ouro(mo.fita([(-.120, .505), (.120, .505)], .050, (0, 0)), .050, .006, .010, linha=(LF / J.k, TINTA)); J.mancha(bola(-.12, .0, .018, .12), '#f2b483', .55)
    # the hands: one closed over the neck, one under the belly of the jar with all its weight on it
    h = L.em(6.55, 3.35, 1.12, -.55); f(h, ct([(-.9, .55), (.0, .62), (.55, .50), (.62, -.55), (-.1, -.62), (-.95, -.50)]), escuro, .051, .004, .012)
    for i in range(4): x = .40 - i * .34; f(h, ct([(x - .17, .55), (x + .17, .52), (x + .20, -.55), (x + .06, -1.25), (x - .15, -1.22), (x - .20, -.4)], 6), escuro, .054 + .0004 * i, .004, .007,
        LF); h.mancha(ct([(x - .08, -.95), (x + .10, -.97), (x + .05, -1.18), (x - .09, -1.16)], 4), mx(escuro, '#e8f4ff', .55))
    ou(L, mo.fita([(5.62, 4.40), (5.30, 3.55)], .30, (0, 0)), .031, .003, .006); f(L, mo.fita([(5.88, 4.22), (5.56, 3.42)], .16, (0, 0)), VERM, .0305, .003, .006, LF)
    braco(L, (-2.95, 3.72), (-2.35, .55), (2.05, .60), PELE, None, .044, -1, esc=1.14, pulso=OURO, alto=LAPIS); manga(L, (-2.95, 3.72), (-2.35, .55), .46, z=.049)
    h = L.em(2.05, .60, 1.22, .10); f(h, ct([(-.15, .30), (.40, .42), (1.0, .60), (1.75, .95), (2.20, 1.32), (2.42, 1.22), (2.20, .72), (1.50, .10), (.80, -.36), (.25, -.42), (-.15, -.30)]), PELE, .052, .006, .016)
    for a, b in (((1.05, .30), (2.30, 1.12)), ((1.0, .08), (2.28, .92)), ((.95, -.12), (1.95, .50))): l(h, ab([a, ((a[0] + b[0]) / 2 + .06, (a[1] + b[1]) / 2 - .06), b], 4), [.0008, .0018, .0008], mx(PELE, TINTA, .62), .5)
    f(h, ct([(.20, .30), (.55, .72), (.98, 1.28), (1.20, 1.24), (1.10, .86), (.80, .40)]), PELE, .054, .003, .008, LF)
    colar(L, 0, 4.72, [(1.40, [VERM]), (1.85, [LAPIS, TURQ]), (2.30, [OCRE, VERM]), (2.75, [TURQ, LAPIS, GESSO])], z=.0505)
    H = cabeca(L, .10, 5.15, 3.75, PELE, 'longa', z=.053, idade=.45, papada=.9, nariz=1.05, barba='real', cor_cab='#1c2546', fita_=OURO, labio='#8a4a5c', iris='#5a3018', pescoco=(0, 4.2, .95), sorri=.6)
    # the papyrus that grows on his head
    c = H.p([(-.08, 1.0)])[0]
    for x1, y1, r, a, z in ((-.082, .036, .046, .70, .060), (.082, .036, .046, -.70, .060), (-.045, .056, .052, .34, .063), (.045, .056, .052, -.34, .063), (.0, .066, .058, 0, .066)):
        b = ab([(c[0] + x1 * .15, c[1] - .012), (c[0] + x1 * .5, c[1] + y1 * .55), (c[0] + x1, c[1] + y1)], 8); T.forma(mo.fita(b, [.012, .010]), '#4f8a4a', z, .003, .005, linha=(LF, '#17301f')); umbela(T, b[-1][0], b[-1][1], r, a, 1., 1.0, z + .001)
    T.ouro(mo.fita(ab([(c[0] - .036, c[1] - .010), (c[0], c[1] + .001), (c[0] + .036, c[1] - .010)]), .018), .072, .004, .008, linha=(LF, TINTA))
    return acaba(T)


# ------------------------------ Imhotep ------------------------------
def imhotep():
    """Old, dark and sure, he lifts his square against the morning, and in its corner stands what nobody had ever seen: a mountain made by hand."""
    T = folha_nova('#1f9db0', 49); O = T.em(0, 0); g = np.random.default_rng(7); P = '#6f3f28'
    faixa_cor(T, [(0, '#c4efd8'), (.30, '#5cc3bf'), (.70, '#1f93ab'), (1, '#0f6a90')], 0, .25, 0, .9); sopro(T, '#f2ffe6', .60, .40, .42, .75)
    for x, y, r in ((.63, .575, .11), (.09, .640, .08)): [T.linha(ab([(x - r + i * .02, y + i * .013), (x, y + .006 + i * .013), (x + r - i * .03, y + i * .013)]), [.0008, .0070, .0008], '#eafff2', alfa=.55) for i in range(3)]
    # six tables of white stone
    cx, y0 = .678, .200; w, y = .246, y0; hs = (.096, .090, .085, .079, .073, .067)
    for i, h in enumerate(hs):
        w1 = w * .945; q = [(cx - w, y), (cx + w, y), (cx + w1, y + h), (cx - w1, y + h)]; T.forma(q, ('#fffaea', '#e9d9b4', (cx - w * .7, y + h), (cx + w * .4, y)), .004 + i * .0006, .005, .016, linha=(LN, '#4a3a30'), tom=0)
        with T.dentro(q):
            for j in range(1, 4): T.linha([(cx - w, y + h * j / 4), (cx + w, y + h * j / 4)], .0013, '#b79a68', .5, alfa=.8)
            for j in range(4): [T.linha([(x, y + h * j / 4), (x, y + h * (j + 1) / 4)], .0011, '#b79a68', .5, alfa=.7) for x in np.arange(cx - w + (.012 if j % 2 else .032) + i * .007, cx + w, .041)]
            T.mancha([(cx + w * .36, y), (cx + w * 1.1, y), (cx + w * 1.1, y + h), (cx + w * .36, y + h)], '#6f8f94', .30)
        T.linha([(cx - w1, y + h), (cx + w1, y + h)], .0044, '#ffffff', .2); y += h; w -= .0375
    # the register of those who pull, whole, at his feet
    T.forma(caixa(-.1, -.1, .9, .212), ('#e8a95a', '#c07a3a', (0, .21), (0, .02)), .020, .004, .010, linha=(LN, TINTA), tom=0); T.forma(caixa(-.1, .200, .9, .216), LAPIS, .024, .003, .005, linha=(LF, TINTA), tom=0)
    [T.forma(bola(.012 + i * .0305, .208, .0048), OCRE2, .0255, .002, .003, tom=0) for i in range(27)]; T.forma(caixa(-.1, -.1, .9, .036), '#8a4a2a', .023, .003, .006, linha=(LF, TINTA), tom=0)
    [T.linha(ab([(x, y), (x + .02, y + .003), (x + .05, y)]), [.0006, .0022, .0006], '#9c5a2a', .3, alfa=.6) for x, y in zip(g.uniform(.02, .75, 18), g.uniform(.045, .185, 18))]
    y = .044; f(O, ct([(.030, y + .018, 1), (.034, y, 1), (.205, y, 1), (.236, y + .020, 1), (.225, y + .022), (.200, y + .014, 1), (.044, y + .014, 1)], 4), '#6a3a20', .026, .004, .006, LF)
    f(O, caixa(.048, y + .014, .186, y + .092), ('#fffaea', '#dcc698', (.05, .14), (.18, .05)), .028, .010, .016); [T.linha([(.048, y + k), (.186, y + k)], .0024, '#7a4a2a', .5) for k in (.040, .066)]
    T.linha(ab([(.226, y + .020), (.30, .100), (.372, .125), (.50, .121), (.62, .125), (.752, .122)]), .0048, '#5a3418', .6)
    for i, x in enumerate((.330, .452, .574, .696)): gentinha(T, x, y - .002, .0078, 'puxa', i, .031 + i * .001)
    # he
    u = .0545; L = T.em(.235, .250, u)
    v = ct([(-1.5, 1.0, 1), (-1.95, -.62, 1), (2.0, -.62, 1), (1.5, 1.0, 1)], 4); linho(L, v, [(-1.2, 1), (-1.8, -.7)], [(1.2, 1), (1.9, -.7)], 14, z=.0195, red=.004, omb=.05)
    braco(L, (2.55, 3.72), (4.55, 2.55), (5.95, 4.95), mx(P, TINTA, .12), None, .032, -1, pulso=OURO, g=0); manga(L, (2.55, 3.72), (4.55, 2.55), .50, z=.036)
    B = tronco(L, 0, .15, 0, 'tunica', cint=1.5, z=.034, larg=1.02)
    pl = ct([(-2.65, 4.05), (-1.5, 4.45), (.2, 4.0), (1.35, 2.7), (1.75, 1.0), (1.85, -.75, 1), (-.45, -.75, 1), (-.6, .2), (-1.0, 1.5), (-2.4, 2.5)], 8); f(L, pl, ('#efbc5c', '#c27a2c', (-.5, 4.0), (1.2, -1)), .040, .006, .02)
    with L.dentro(pl):
        for i in range(60): x, y_ = -2.6 + 4.7 * ((i * .7549) % 1), -.8 + 5.4 * ((i * .5698) % 1); [L.mancha(bola(x + .14 * cos(a), y_ + .14 * sin(a), .066, .052, a), '#4a2412') for a in np.arange(0, 6, 1.6) + i]; L.mancha(bola(x, y_, .06), '#a8601e', .8)
    L.risco(pl, LN / u, TINTA); faixa(L, [(-1.62, .10), (0, -.05), (1.68, .10)], .55, AZUL, .046, OCRE2)
    colar(L, 0, 4.70, [(1.30, [VERM]), (1.72, [TURQ, AZUL]), (2.14, [OCRE, VERM]), (2.56, [AZUL, TURQ])], z=.0485, fio=OCRE)
    nuca(L, L.em(.02, 4.95, 4.05), 0, 4.0, 1.06, P, .049); H = cabeca(L, .02, 4.95, 4.05, P, 'calva', z=.052, idade=.95, brinco=OURO, iris='#4a2a18', nariz=1.14, queixo=1.02, sorri=.35, labio='#7a3a30')
    # the roll, tight under his arm
    R_ = L.em(1.35, 1.62, 1., .06); f(R_, [(-3.1, -.52), (2.2, -.52), (2.2, .52), (-3.1, .52)], ('#fbeec6', '#cfae72', (0, .5), (0, -.5)), .052, .012, .028)
    for x in (-2.2, -.2, 1.5): f(R_, mo.fita([(x, -.55), (x, .55)], .24, (0, 0)), VERM, .053, .012, .028, LF)
    f(R_, bola(2.2, 0, .20, .54), '#fff6da', .055, .003, .008, LF); l(R_, mo.espiral(0, 0, .40, .05, 0, 2.2) * [.36, 1.] + [2.2, 0], .0014, '#8a6d38')
    braco(L, (-2.55, 3.72), (-3.05, .85), (.62, 1.18), P, None, .058, -1, pulso=OURO); manga(L, (-2.55, 3.72), (-3.05, .85), .52, z=.062)
    h = L.em(.62, 1.18, 1.12, .10); f(h, ct([(-.15, .30), (.35, .52), (.95, .62), (1.12, .10), (.90, -.44), (.35, -.46), (-.15, -.30)]), P, .064, .005, .014)
    for i in range(4): y_ = .46 - i * .29; f(h, ct([(.70, y_ + .15), (1.30, y_ + .17), (1.66 - .06 * abs(i - 1), y_ + .04), (1.60 - .06 * abs(i - 1), y_ - .12), (1.2, y_ - .15), (.70, y_ - .13)], 6), P, .066 + .0003 * i, .004,
        .007, LF); h.mancha(bola(1.52 - .06 * abs(i - 1), y_ + .02, .085, .070), mx(P, '#f6e2c4', .6))
    # the square, held up by its long arm: its corner is the frame of the thing
    q = L.p([(6.22, 5.35)])[0]; E = T.em(q[0], q[1], 1., .0)
    T.forma(E.p(caixa(-.0145, -.060, .0145, .262)), ('#c8834a', '#7a4422', (q[0] - .01, .7), (q[0] + .02, .55)), .050, .007, .009, linha=(LN, TINTA), tom=0)
    T.forma(E.p(caixa(-.0145, .234, .205, .262)), ('#d99a5c', '#8a4e28', (.6, q[1] + .262), (.6, q[1] + .234)), .051, .007, .009, linha=(LN, TINTA), tom=0)
    for p in ((0, .248), (.186, .248), (0, -.044)): ou(E, bola(*p, .0068), .059, .003, .004)
    [E.linha([(.004, .0 + i * .018), (.0145, .0 + i * .018)], .0020, OCRE2, .4) for i in range(13)]; [E.linha([(.03 + i * .018, .234), (.03 + i * .018, .244)], .0020, OCRE2, .4) for i in range(9)]
    mao(L, 5.95, 4.95, 1.02, 'punho', mx(P, TINTA, .12), .060, k=1.05)
    return acaba(T)


# ------------------------------ Horus ------------------------------
def horus():
    """He leans his whole weight on the shaft: from the tip of the double crown to the jaws of the river-horse there is one line, and it is the harpoon."""
    T = folha_nova('#f4c94e', 81); O = T.em(0, 0); T.mancha(caixa(0, 0, .8, .9), ('#ffe58c', '#efb73a', (.42, .40), .62)); g = np.random.default_rng(7); pele = '#a9532f'
    for i in g.permutation(17): x = (i + .5) / 17 * .90 - .05; ep.papiro(T, x, .10, .33 + .13 * abs(sin(i * 2.3)) + .20 * max(0, x - .42) + g.uniform(-.03, .03), g.uniform(.046, .062), g.normal(0, .03), .30, .95, int(i) + 5, .001)
    for x, y, k, a, v, q in ((.600, .640, .165, .30, False, 'branca'), (.700, .505, .130, .20, False, 'cinza'), (.500, .500, .110, .42, False, 'branca')): garca_voa(T.em(x, y, k, a, v), q, .003)
    T.forma(caixa(-.1, -.1, .9, .235), ('#2f9aa0', '#164a63', (0, .23), (0, 0)), .004, .001, .01, tom=0, linha=(LF, TINTA)); ziguezague(T, -.05, .85, .012, .226, .020, .048, .0048, .0026, '#a9e4da', 5, .75)
    # the beast of disorder, come up under the prow with its mouth open
    hipopotamo(T.em(.738, .150, .205, -.20, True), .010); alvo = np.array([.572, .236])
    with T.dentro(caixa(0, -.1, .8, .118)):
        T.forma(caixa(-.1, -.1, .9, .30), ('#2a8492', '#164a63', (0, .12), (0, 0)), .034, .001, .01, tom=0); ziguezague(T, -.05, .85, .012, .112, .020, .048, .0048, .0026, '#a9e4da', 5, .75)
        for x, y, k, q in ((.150, .058, .19, 'tilapia'), (.440, .050, .165, 'tainha')): E_ = T.em(x, y, k); E_.z0 = .036; ep.peixe(E_, q)
    topo = [(-.03, .385), (.020, .300), (.10, .232), (.22, .206), (.33, .220), (.405, .290), (.432, .400)]; base = [(-.06, .365), (-.010, .250), (.08, .152), (.22, .118), (.36, .142), (.444, .255), (.462, .390)]
    feixe(T, topo, base, 5, .036, '#8fb35a', '#4f8048', (.14, .26, .42, .58, .72, .86)); umbela(T, .449, .400, .070, -.22, 1., .95, .035)
    u = .0395; L = T.em(.198, .366, u, -.13); inv = lambda p: tuple(np.array([[cos(.13), -sin(.13)], [sin(.13), cos(.13)]]) @ (np.asarray(p) - [.198, .366]) / u)
    P1 = alvo; mt = L.p([(-3.35, 7.0)])[0]; d = (P1 - mt) / np.hypot(*(P1 - mt)); N_ = np.array([-d[1], d[0]]); P0 = mt - d * .095
    # legs braced, the arms before the trunk: their shoulders go in under it
    perna(L, (-.6, .2), (-2.15, -2.3), (-3.5, -4.30), pele, .040, 1, .98); perna(L, (.7, .2), (3.45, -1.05), (2.70, -4.05), pele, .042, 1, .98)
    f(L, mo.fita(ab([(-1.4, .1), (-2.9, -1.4), (-4.3, -2.4)], 6), [.30, .28, .50, .10]), '#c98f3f', .0415, .004, .010)
    m2 = mt + d * .310; e2 = inv(m2); braco(L, (2.35, 3.62), (4.15, 2.20), (e2[0] - .55, e2[1] + .62), mx(pele, TINTA, .12), None, .0415, -1, esc=1.05, alto=OURO)
    braco(L, (-2.45, 3.60), (-4.75, 4.75), (-3.55, 6.25), pele, None, .0415, 1, esc=1.05, alto=OURO)
    k = ct([(-1.40, .15, 1), (-1.75, -.9), (-2.35, -2.35, 1), (.6, -2.65), (3.35, -1.95, 1), (2.95, -.6), (1.45, .15, 1)])
    linho(L, k, [(-1.2, 0), (-1.6, -1.2), (-1.9, -2.7)], [(1.3, 0), (2.5, -1.0), (3.1, -2.6)], 15, z=.044, carnes=[membro([(-.4, .2, .9, .9), (-2.35, -2.4, .8, .8)]), membro([(.7, .2, .9, .9), (3.7, -1.2, .8, .8)])], pele=pele,
        barra=([(-2.4, -2.10), (.6, -2.38), (3.4, -1.75)], AZUL2))
    faixa(L, [(.5, -.1), (.95, -1.5), (1.25, -3.2)], [.8, .9, 1.1], AZUL, .0475, OCRE2)
    tronco(L, 0, 0, 0, 'escamas', cinta=OURO, z=.045, cores=(TURQ, AZUL2, VERM, AZUL2)); [ou(L, mo.fita(ab([(s * 1.05, 4.4), (s * 1.0, 3.0)], 4), .42, (0, 0)), .0535, .003, .006) for s in (-1, 1)]
    colar(L, 0, 4.72, [(1.35, [VERM]), (1.78, [AZUL, TURQ]), (2.18, ['ouro', VERM]), (2.60, [TURQ, AZUL, GESSO])], z=.0535)
    # the shaft: over the breast, under the hands; its head of gold, broader than any tooth
    T.forma(mo.fita([P0, P1 - d * .02], .0115), '#8a4a2c', .058, .005, .008, linha=(LN * .9, TINTA), tom=0)
    for t in (.10, .62, .655, .69, .90): q = P0 + (P1 - P0) * t; T.ouro(mo.fita([q - d * .007, q + d * .007], .0165, (0, 0)), .059, .004, .005, linha=(LF, TINTA))
    p = lambda a, b: tuple(P1 + d * a + N_ * b); T.ouro(ct([(*p(-.050, .008), 1), p(-.030, .012), (*p(-.040, .034), 1), p(-.002, .021), (*p(.052, 0), 1), p(-.002, -.021), (*p(-.040, -.034), 1), p(-.030, -.012),
        (*p(-.050, -.008), 1)], 5), .060, .006, .010, linha=(LN, TINTA)); T.linha([p(-.030, 0), p(.040, 0)], .0020, '#7a4a14', .5)
    cabeca_falcao(L, .02, 4.98, 3.80, .056, g=.06, comp=.42); coroa_dupla(L, .10, 8.28, 2.62, .0575, -.02)
    G_ = L.em(-3.35, 7.0, 1.12, atan2(d[1], d[0]) + .13 + pi / 2 + .10); mao(G_, -.80, 0, 0, 'punho', pele, .061, k=1.)
    H_ = L.em(e2[0], e2[1], 1.12, atan2(d[1], d[0]) + .13 + .75); mao(H_, -.80, 0, 0, 'punho', mx(pele, TINTA, .12), .061, k=1.)
    # the white water it threw up
    for i, (x, y, h, a) in enumerate(((.470, .118, .080, .55), (.500, .110, .110, .30), (.535, .106, .085, .05), (.575, .104, .060, -.15), (.635, .104, .070, .12), (.690, .108, .100, -.10), (.735, .112, .080, -.35), (.775, .115, .060, -.55))):
        q = T.em(x, y, h, a); T.forma(q.p(ct([(-.26, -.10, 1), (-.20, .45), (-.02, .86), (.16, .98), (.26, .88), (.17, .80), (.13, .62), (.22, .30), (.28, -.10, 1)], 7)), ('#f4fffc', '#74c4c6', (x, y + h * .8), (x, y)),
            .062 + .0004 * (i % 3), .004, .012, linha=(LF, '#17506a'), tom=0)
        for a_, b_, r in ((.42, 1.08, .055), (-.10, 1.16, .040)): T.forma(q.p(bola(a_, b_, r, r * 1.3)), '#f4fffb', .062, .003, .004, linha=(.0013, '#17506a'), tom=0)
    T.linha(ab([(.42, .112), (.52, .102), (.62, .106), (.72, .100), (.83, .108)], 8), [.002, .0085, .0085, .0085, .002], '#eafff8', .3)
    return acaba(T)


# ------------------------------ Thoth ------------------------------
def thoth():
    """By moonlight, under the tree of time: every leaf is a life, one of them shines, and the ibis has just set down its last mark. The baboon holds up the ink."""
    T = folha_nova('#a9b4d6', 41); O = T.em(0, 0); T.mancha(caixa(0, 0, .8, .9), ('#cdd5ec', '#6a78ad', (.56, .62), .66)); g = np.random.default_rng(3); pele = '#8c4a30'
    tr = ct([(-.05, -.02, 1), (.100, -.02, 1), (.066, .16), (.052, .34), (.060, .50), (.13, .62, 1), (.06, .60), (.0, .74, 1), (-.05, .74, 1)]); T.forma(tr, ('#4d4a6c', '#302e4c', (.0, .3), (.09, .3)), .003, .010, .05, linha=(LN, TINTA), tom=0)
    with T.dentro(tr): [l(T, ab([(-.02 + i * .022, -.02), (-.03 + i * .020 + .008 * sin(i), .3), (-.02 + i * .024, .7)], 8), [.0008, .0022, .0006], '#1f1d36', .6) for i in range(5)]
    gal = [[(.05, .56), (.15, .68), (.30, .755), (.50, .815), (.80, .845)], [(.70, .60), (.755, .50), (.82, .44)], [(.02, .66), (.06, .78), (.16, .90)], [(.66, .81), (.735, .72), (.82, .665)]]
    for P in gal: q = ab(P, 10); T.forma(mo.fita(q, [.024, .014, .006]), '#4d4a6c', .003, .005, .010, linha=(LF, TINTA), tom=0)
    V = ['#4d6d92', '#5f86a0', '#43608a', '#6d93a6']
    for P in gal:                                                    # (the other lives, asleep: bunches of three, blue as the night)
        q = ao_longo(P, int(np.hypot(*np.diff(np.asarray(P, float), axis=0).T).sum() / .040)); d = np.gradient(q, axis=0)
        for i in range(1, len(q)):
            a = atan2(d[i][1], d[i][0])
            for s in (-1, 1): folha_arvore(T, q[i][0], q[i][1], g.uniform(.074, .094), a + s * g.uniform(.80, 1.20), V[int(g.integers(4))], .004 + .0004 * (i % 4), '#26375c', .40)
            if i % 4 == 2: f(T, ct([(q[i][0], q[i][1] - .004), (q[i][0] + .014, q[i][1] - .016), (q[i][0], q[i][1] - .040), (q[i][0] - .014, q[i][1] - .016)], 5), '#d9a64a', .0070, .005, .012, LF)
    # the god, looking to the left
    u = .0560; L = T.em(.560, .128, u, 0, True); escuro = mx(pele, TINTA, .12)
    s_ = ct([(-1.55, .2, 1), (-2.1, -1.2), (-2.5, -3.2, 1), (2.7, -3.2, 1), (2.2, -1.2), (1.55, .2, 1)]); linho(L, s_, [(-1.3, 0), (-1.9, -1.2), (-2.4, -3.2)], [(1.3, 0), (2.0, -1.2), (2.6, -3.2)], 15, z=.013, red=.008, omb=.05)
    faixa(L, [(.4, -.1), (.55, -1.4), (.65, -3.2)], [1.1, 1.2, 1.4], VERM, .0195, OCRE2)
    # the one leaf that shines
    F0 = (.052, .300); sopro(T, '#fff6b8', .165, .420, .235, .95, meio=.25); T.linha(ab([(.028, .262), (.040, .280), F0], 5), .0085, '#6b6a3c', .5)
    F_ = folha_arvore(T, *F0, .335, .86, '#e6e07a', .012, '#7a7a2c', .62, LN); M = F_.em(0, 0, .1)
    for j in range(2):
        for s in (-1, 1):
            for i in range(6):
                if abs(.45 + j * .75) > 2.3 - .32 * abs(i - 2.2) or (j == 1 and s < 0 and i > 2) or (j == 0 and s < 0 and i > 4): continue
                x, y = 2.1 + i * 1.02, s * (.62 + j * .80); c = VERM if i == 0 else '#2a211c'; k = (i * 2 + j + (s > 0)) % 5
                for P in ([bola(.2, 0, .19, n=14), bola(.2, 0, .03, n=6)], [ab([(0, -.05), (.10, .14), (.21, -.05), (.32, .14), (.43, -.05)], 4)],
                    [bola(.06, -.10, .035, n=6), bola(.36, -.10, .035, n=6), bola(.21, .14, .035, n=6)], [mo.espiral(.2, 0, .20, .04, 0, 1.4, 16)],
                    [ab([(0, .14), (.21, .05), (.42, .14)], 4), ab([(0, -.10), (.21, -.19), (.42, -.10)], 4)])[k]: l(M, np.asarray(P) + [x, y], .0036, c, .5)
    braco(L, (2.35, 3.62), (3.95, .95), (5.05, 3.55), escuro, None, .016, -1, esc=1.05, alto=OURO)
    B = tronco(L, 0, 0, 0, 'tunica', cint=1.5, z=.0225, cinta=TURQ)
    # (the leopard skin of those who serve, a band of it across the breast)
    faixa(L, [(-1.75, 3.95), (.2, 1.9), (1.45, .35)], 1.0, '#e2b45c', .0320, None); [L.mancha(bola(-1.55 + i * .23 + .10 * (j % 2), 3.62 + j * .30 - i * .262, .075, .055), '#5b3a22') for i in range(13) for j in range(3)]
    manga(L, (2.35, 3.62), (3.95, .95), .52, z=.0330, barra=TURQ)
    # the hand that writes: thumb and two fingers on the reed, its point on the last mark
    ponta = np.array([.163, .362]); cabo = np.array([.300, .478]); mao(L, 5.05, 3.55, .52, 'pena', escuro, .036, k=1.18)
    T.forma(mo.fita([cabo, ponta], [.0100, .0115, .004]), '#c98f42', .0425, .004, .005, linha=(LF, TINTA), tom=0); T.forma(mo.fita([ponta + (cabo - ponta) * .17, ponta], [.0110, .002]), TINTA, .043, .002, .003, tom=0)
    H_ = L.em(5.05, 3.55, 1.18, .52); H_.v = L.v; v_ = atan2(3.55 - .95, 5.05 - 3.95); H_ = L.em(5.05, 3.55, 1.18, .52); f(H_, ct([(.62, .34), (1.02, .52), (1.42, .42), (1.58, .22), (1.44, .10), (1.10, .18), (.70, .10)]), escuro, .0445, .003, .008, LF)
    colar(L, 0, 4.72, [(1.35, [VERM]), (1.78, [TURQ, AZUL]), (2.18, ['ouro', AZUL]), (2.60, [TURQ, VERM, TURQ, GESSO])], z=.0345)
    cabeca_ibis(L, .05, 4.95, 4.15, .036)
    # the palette of the scribe, in the crook of the other arm
    P = L.em(1.25, 1.75, 1., -.16); f(P, caixa(-.40, -2.2, .40, 2.35), '#a3683a', .0425, .005, .010); [f(P, bola(0, y, .22), q, .0430, .0015, .004, LF) for y, q in ((1.85, TINTA), (1.30, VERM))]
    f(P, caixa(-.13, -1.9, .13, .9), '#5a3518', .0428, -.001, .003, LF)
    braco(L, (-2.40, 3.60), (-3.25, .95), (.35, 1.45), pele, 'punho', .044, -1, esc=1.05, alto=OURO, kmao=1.08); manga(L, (-2.40, 3.60), (-3.25, .95), .52, z=.0495, barra=TURQ)
    babuino(T.em(.150, .018, .262), .030)
    return acaba(T)


def cabeca_ibis(L, x, y, k, z):
    """The ibis under the wig of the gods, the full moon over him in its boat of light."""
    H = L.em(x, y, k); az = '#2d5b8e'; tras = ct([(.05, .96, 1), (-.20, .95), (-.44, .78), (-.54, .45), (-.58, .0), (-.64, -.62, 1), (-.16, -.66, 1), (-.08, -.2), (.02, .3, 1)]); f(H, tras, az, z, .008, .03)
    with H.dentro(tras): pregas(H, [(.05, 1.0), (-.14, .75), (-.16, .2), (-.14, -.66)], [(.0, 1.02), (-.46, .74), (-.58, .2), (-.66, -.66)], 8, .0026, OCRE2, .6)
    H.risco(tras, LN / H.k, TINTA); pt = '#262a38'
    cab = ct([(-.14, .93), (.06, 1.02), (.27, .975), (.42, .85), (.455, .70), (.42, .55), (.33, .42), (.30, .22), (.34, .0), (.36, -.22), (-.14, -.22), (-.16, .3), (-.20, .66)]); f(H, cab, (pt, '#465067', (.1, .3), (.1, 1.05)), z + .002, .010, .045)
    with H.dentro(cab):
        [l(H, ab([(-.16, .36 - i * .075), (.08, .30 - i * .075), (.36, .38 - i * .075)], 5), [.0006, .0018, .0006], '#7d8aa3', .5) for i in range(7)]
        [l(H, ab([(-.05 + i * .07, .90 + .02 * i), (.0 + i * .07, .97), (.06 + i * .07, 1.0)], 4), .0010, '#7d8aa3', .4) for i in range(4)]
    bico = ct([(.385, .895, 1), (.62, .880), (.86, .775), (1.05, .585), (1.165, .34), (1.215, .06), (1.215, -.10, 1), (1.150, .06), (1.045, .30), (.90, .475), (.70, .575), (.40, .590, 1)], 8)
    f(H, bico, ('#3a4052', '#14161e', (.4, .8), (1.2, .0)), z + .012, .0085, .024)
    l(H, ab([(.42, .725), (.66, .715), (.89, .60), (1.07, .39), (1.17, .14), (1.205, -.06)], 8), [.0026, .0022, .0008], '#aab2c2', .7); l(H, ab([(.47, .815), (.58, .805)], 4), [.0030, .0010], TINTA, .5)
    e = (.225, .765); f(H, bola(*e, .118, .108), '#b4452f', z + .005, .003, .008, LF); f(H, bola(*e, .080), '#f0b040', z + .006, .004, .012, LF); H.mancha(bola(e[0] + .01, e[1], .043), '#0f0b0b'); H.mancha(bola(e[0] - .012, e[1] + .026, .014), '#fff6e0')
    l(H, ab([(e[0] - .10, e[1] + .04), (-.02, .73), (-.12, .72)], 5), [.0038, .0030, .0010], '#e9d9a8', .4)
    fr = ct([(.02, .22, 1), (.16, .10), (.35, .06, 1), (.38, -.2), (.38, -.66, 1), (-.04, -.66, 1), (.0, -.2)]); f(H, fr, az, z + .004, .007, .02)
    with H.dentro(fr): pregas(H, [(.10, .22), (.04, -.2), (.0, -.66)], [(.34, .2), (.34, -.2), (.34, -.66)], 5, .0026, OCRE2, .6)
    H.risco(fr, LN / H.k, TINTA); [ou(H, mo.fita([a, b], .085, (0, 0)), z + .011, .003, .008) for a, b in (((-.06, -.58), (.395, -.58)), ((-.66, -.54), (-.145, -.58)))]
    m = (.02, 1.36); sopro(L.T, '#ffffff', *H.p([m])[0], .13, .75, meio=.4); f(H, bola(*m, .285, n=50), ('#ffffff', '#d3dcec', (-.08, 1.45), .45), z - .001, .010, .07)
    [H.mancha(bola(m[0] + a, m[1] + b, r), '#b7c3d6', .5) for a, b, r in ((.08, .05, .07), (-.06, -.10, .05), (.12, -.12, .035), (-.10, .11, .03))]
    a_ = np.linspace(pi * 1.03, pi * 1.97, 24); cr = [(m[0] + cos(t) * .41, m[1] + .04 + sin(t) * .41) for t in a_] + [(m[0] + cos(t) * .335, m[1] + .16 + sin(t) * .345) for t in a_[::-1]]; ou(H, cr, z + .003, .005, .012, LN); return H


# ------------------------------ Ptah ------------------------------
def ptah():
    """His foot turns the stone below, the table turns above, and what was a heap of wet rings a moment ago has shoulders, a shirt, a face — and looks up."""
    T = folha_nova('#33241c', 48); O = T.em(0, 0); g = np.random.default_rng(5); X = .605; W = (X, .53); V = '#5f9a68'; V2 = mx(V, TINTA, .16)
    faixa_cor(T, [(0, '#24130f'), (.4, '#6a3c22'), (.75, '#6e3f26'), (1, '#2c1712')], 0, 0, 0, .9); sopro(T, '#ffb85a', *W, .52, .62); sopro(T, '#ffe9b0', *W, .26, .6)
    for i, a in enumerate(np.arange(.06, 6.28, 2 * pi / 26)): r = .95 if i % 2 else .62; T.mancha([(W[0] + .20 * cos(a - .010), W[1] + .20 * sin(a - .010)), (W[0] + r * cos(a - .042), W[1] + r * sin(a - .042)),
        (W[0] + r * cos(a + .042), W[1] + r * sin(a + .042)), (W[0] + .20 * cos(a + .010), W[1] + .20 * sin(a + .010))], '#ffc56a', .13)
    # the night it stands in, already made: a doorway of stars, the sun and the moon in it
    R = .185; cen = (X, .505); arco = lambda r, b=.36: np.array([(X + r, b)] + [(X + r * cos(a), cen[1] + r * sin(a)) for a in np.linspace(0, pi, 50)] + [(X - r, b)]); sopro(T, '#ffd98a', X, .53, .27, .55)
    T.ouro(arco(R + .012), .006, .005, .008, linha=(LF, TINTA)); T.forma(arco(R), ('#f3a94e', '#152460', (X, .38), .27), .009, .002, .010, linha=(LF, TINTA), tom=0)
    estrelas(T, [(X + (R - .022) * cos(a), cen[1] + (R - .022) * sin(a), .0095 if i % 2 else .0068) for i, a in enumerate(np.linspace(.05, pi - .05, 15))] + [(X + (R - .056) * cos(a), cen[1] + (R - .056) * sin(a),
        .0052) for a in np.linspace(.35, pi - .35, 9)], .011)
    # the floor; the seat
    T.forma(caixa(-.1, -.1, .9, .040), '#3a1f16', .003, .002, .008, linha=(LF, TINTA), tom=0); u = .0545; L = T.em(.235, .300, u)
    s_ = [(-2.6, -4.9), (1.6, -4.9), (1.6, -1.55), (-2.6, -1.55)]; f(L, s_, '#e2c078', .012, .006, .012)
    with L.dentro(s_): [f(L, ct([(x, y, 1), (x + .58, y, 1), (x + .58, y + .32), (x + .29, y + .55), (x, y + .32)], 4), (AZUL, TURQ, VERM, TURQ)[(i + j) % 4], .014, .003, .006, LF * .8) for j,
        y in enumerate(np.arange(-4.75, -1.9, .64)) for i, x in enumerate(np.arange(-2.45, 1.3, .68))]
    L.risco(s_, LN / u, TINTA); f(L, ct([(-2.9, -1.65, 1), (1.7, -1.65, 1), (1.75, -1.05), (-2.6, -1.0), (-3.0, .3), (-3.4, .25), (-3.2, -.9)], 6), VERM, .015, .006, .012)
    # the wheel: the kick-stone and the shaft
    f(O, mo.fita([(X, .02), (X, .350)], [.040, .032]), ('#8a5530', '#4a2a18', (X - .01, .2), (X + .02, .2)), .012, .006, .010)
    f(O, ct([(X - .165, .075, 1), (X - .165, .042), (X - .09, .020), (X, .014), (X + .09, .020), (X + .165, .042), (X + .165, .075, 1)], 7), '#7d7468', .015, .006, .012)
    f(O, bola(X, .075, .165, .034, n=50), ('#c9bda6', '#8d8271', (X - .06, .09), .2), .016, .004, .012); f(O, bola(X, .078, .028, .010), '#4a2a18', .018, .002, .004, LF)
    for a0, r in ((.25, .135), (2.3, .110), (4.2, .135)): T.linha([(X + r * cos(a), .076 + r * .20 * sin(a)) for a in np.linspace(a0, a0 + 1.3, 14)], [.0006, .0046, .0006], '#fff3d6', .2, alfa=.85)
    # his leg and the lap in white linen; the foot that drives the stone
    perna(L, (2.4, -1.2), (3.35, -1.5), (3.75, -3.95), V2, .0205, 1, 1.05, 0., None)
    m = ct([(-1.65, .3, 1), (-2.15, -.7), (-1.95, -1.65, 1), (1.6, -1.75), (2.15, -2.3), (2.25, -3.35, 1), (4.55, -3.25, 1), (4.75, -1.4), (4.55, -.15), (3.6, .30), (1.65, .35, 1)], 7)
    linho(L, m, None, None, 0, z=.023, red=.011, omb=.05, cor=('#fbf5e6', '#d3c19a', (1.6, .4), (1.0, -2.6)))
    with L.dentro(m):
        pregas(L, [(-1.5, .2), (.8, -1.6), (2.35, -2.2), (2.5, -3.4)], [(1.7, .3), (3.7, .15), (4.6, -.8), (4.4, -3.4)], 11, .0017); [l(L, ab([(2.1, y), (3.4, y - .10), (4.8, y + .06)], 5), .0085, c, .4) for y, c in ((-2.98, TURQ), (-2.72, OCRE2))]
        l(L, ab([(2.2, -2.2), (2.35, -1.45), (3.0, -1.0)], 5), [.0030, .0030, .0008], PREGA, .6)
    # the table that turns, wet
    f(O, ct([(X - .150, .352, 1), (X - .150, .318), (X - .08, .298), (X, .292), (X + .08, .298), (X + .150, .318), (X + .150, .352, 1)], 7), ('#a86c3e', '#5e361f', (X - .1, .34), (X + .15, .3)), .026, .006, .012)
    f(O, bola(X, .352, .150, .030, n=50), ('#e2b27a', '#a56a40', (X - .05, .365), .2), .027, .004, .010)
    for r, a0 in ((.128, .3), (.128, 3.4), (.105, 1.6), (.105, 4.9)): T.linha([(X + r * cos(a), .352 + r * .19 * sin(a)) for a in np.linspace(a0, a0 + 1.5, 14)], [.0006, .0042, .0006], '#7a4424', .4)
    for s in (-1, 1): [T.linha(ab([(X + s * (.166 + k), .325 - k * .2), (X + s * (.180 + k), .350), (X + s * (.166 + k), .374 + k * .2)]), [.0006, .0040, .0006], '#ffe9b8', .2, alfa=.9) for k in (0, .016)]
    # the arm that goes behind: its hand on the new shoulder
    braco(L, (2.42, 3.62), (4.15, 2.15), (5.05, 4.30), V2, None, .0290, -1, pulso=None, esc=.98); manga(L, (2.42, 3.62), (4.15, 2.15), .50, z=.0335)
    # the man of clay: rings still, below; above the belt a person
    c0, c1, c2 = '#eba574', '#d07c4a', '#8f4526'
    for i, (w, y) in enumerate(((.094, .370), (.087, .394), (.079, .417), (.072, .439), (.067, .460))): f(O, ct([(X - w, y), (X - w * .92, y + .0135), (X, y + .0165), (X + w * .92, y + .0135), (X + w, y), (X + w * .92, y - .012),
        (X, y - .018), (X - w * .92, y - .012)], 6), (c0, c2, (X - .05, y + .01), (X + .09, y - .02)), .030 + .0006 * i, .010, .016, LF)
    N = T.em(X, .462, .0238); N.v = False
    braco(N, (2.40, 3.62), (3.15, 1.0), (1.4, .55), c1, None, .036, -1, pulso=None, esc=1.05, linha_=LF)
    t = ct([(-1.55, -.2, 1), (-1.65, 1.0), (-2.05, 2.4), (-2.9, 3.3), (-2.55, 4.1), (-1.1, 4.45), (1.1, 4.45), (2.55, 4.1), (2.9, 3.3), (2.05, 2.4), (1.65, 1.0), (1.55, -.2, 1)], 7); f(N, t, (c0, c2, (-1.6, 3.6), (2.4, .2)), .038, .010, .030, LF)
    with N.dentro(t):
        [l(N, [(-1.6 + i * .53, 3.0), (-1.3 + i * .43, -.2)], .0014, c2, .6, alfa=.7) for i in range(7)]
        for r in (1.35, 1.80, 2.25): l(N, [(r * 1.05 * cos(a), 4.55 + r * .82 * sin(a)) for a in np.linspace(pi, 2 * pi, 20)], .0022, c2, .7)
    f(N, mo.fita(ab([(-1.62, .12), (0, -.08), (1.62, .12)], 5), .58), c0, .041, .004, .008, LF); braco(N, (-2.40, 3.62), (-3.10, .95), (-.6, 1.25), c1, 'punho', .043, -1, pulso=None, esc=1.05, linha_=LF)
    [f(N, ct([(s * 1.6, 4.25), (s * 2.7, 3.95), (s * 3.15, 3.1), (s * 3.10, 2.35, 1), (s * 1.95, 2.25, 1), (s * 1.8, 3.2)], 6), (c0, c1, (s * 2, 4), (s * 2.6, 2.4)), .046, .006, .012, LF) for s in (-1, 1)]
    f(N, mo.fita([(0, 4.2), (.05, 5.6)], [1.5, 1.35]), c1, .042, .005, .012, LF); cabeca(N, .05, 5.0, 4.30, c1, 'curta', z=.050, idade=0, cor_cab='#a85a34', labio='#a4502c', iris='#5a2414', sorri=.8, brinco=None)
    for x, y in ((X + .088, .402), (X - .060, .425), (X + .020, .378)): T.linha(ab([(x - .022, y), (x, y - .003), (x + .022, y)]), [.0004, .0026, .0004], '#ffe0b8', .2)
    # the breast, the collar, the arm in front: its palm on the wet flank
    tronco(L, 0, 0, 0, 'tunica', cint=1.5, larg=1.02, cinta=TURQ, z=.038); h = L.em(5.02, 4.32, .92, .18); f(h, ct([(-.3, .42), (.4, .55), (.9, .46), (1.0, -.34), (.4, -.50), (-.3, -.42)]), V2, .052, .004, .012)
    ou(L, mo.fita([(4.62, 4.26), (5.24, 3.98)], .30, (0, 0)), .0515, .003, .006)
    for i in range(4): y = .40 - i * .25; f(h, ct([(.70, y + .13), (1.35, y + .15), (1.86 - .07 * abs(i - 1), y + .02), (1.80 - .07 * abs(i - 1), y - .10), (1.3, y - .13), (.70, y - .12)], 6), V2, .054 + .0003 * i, .004, .007,
        LF); h.mancha(bola(1.70 - .07 * abs(i - 1), y + .02, .10, .07), mx(V, '#f6f2d4', .6))
    braco(L, (-2.42, 3.62), (-.75, .70), (3.70, 2.05), V, None, .045, -1, pulso=OURO, esc=1.10); manga(L, (-2.42, 3.62), (-.75, .70), .48, z=.050)
    h = L.em(3.70, 2.05, 1.12, .28); f(h, ct([(-.15, .30), (.40, .44), (.95, .52), (1.70, .50), (2.28, .36), (2.42, .20), (2.20, .08), (2.34, -.08), (2.18, -.24), (1.95, -.30), (1.9, -.44), (1.2, -.52), (.4, -.46), (-.15, -.30)], 6), V, .053, .006, .016)
    for a, b in (((1.05, .14), (2.22, .08)), ((1.0, -.10), (2.0, -.28)), ((1.0, -.30), (1.7, -.44))): l(h, ab([a, b], 4), [.0008, .0018, .0008], mx(V, TINTA, .62), .5)
    f(h, ct([(.25, .34), (.62, .74), (1.10, 1.16), (1.32, 1.08), (1.18, .74), (.85, .38)]), V, .055, .003, .008, LF)
    colar(L, 0, 4.72, [(1.32, [VERM]), (1.76, [TURQ, AZUL]), (2.18, ['ouro', VERM]), (2.62, [AZUL, TURQ, GESSO])], z=.054)
    H = cabeca(L, .02, 4.95, 4.05, V, 'calva', z=.056, brinco=None, iris='#5a3018', labio='#3f6a48', sorri=.6, pescoco=(0, 4.0, 1.0))
    c = ct([(.345, .840), (.20, .790), (.075, .740), (-.02, .665), (-.075, .625), (-.175, .600), (-.20, .46), (-.27, .36), (-.40, .42), (-.475, .66), (-.38, .92), (-.08, 1.06), (.20, 1.0), (.33, .90)], 8)
    f(H, c, ('#3f6fc0', '#1b2f78', (.0, .95), .75), .064, .012, .040, asp=.35); l(H, ab([(.345, .855), (.19, .805), (.06, .755), (-.04, .68), (-.10, .64), (-.19, .618)], 7), .0062, FOLHA_OURO, .3)
    b = ct([(.30, .03, 1), (.40, .03, 1), (.45, -.42, 1), (.30, -.42, 1)], 4); H.ouro(b, .058, .005, .008, linha=(LF / H.k, TINTA)); [l(H, [(.30, y), (.45, y - .01)], .0016, '#6b3c16', .6) for y in np.arange(-.38, .0, .055)]
    return acaba(T)


# ------------------------------ the boat of the night ------------------------------
def barca():
    """The twelve hours under the world: the old sun stands ram-headed in his boat, and those who love him haul it by a rope of gold through the gate of fire."""
    T = folha_nova('#1d1236', 44); O = T.em(0, 0); g = np.random.default_rng(8); P = '#3f74c0'; P2 = mx(P, TINTA, .22)
    faixa_cor(T, [(0, '#2c1a4c'), (.45, '#33205c'), (1, '#0f0a24')], 0, .25, 0, .9)
    estrelas(T, [(x, y, r) for x, y, r in zip(g.uniform(.02, .60, 46), g.uniform(.42, .88, 46), g.uniform(.0035, .0085, 46)) if hypot(x - .33, y - .70) > .17], .002)
    sopro(T, '#8f6fd0', .335, .690, .24, .75); sopro(T, '#ff7a24', .74, .60, .36, .85); sopro(T, '#ffc45a', .76, .66, .20, .6)
    # the gate: one black tower, and all the fire there is
    tr = [(.640, .20), (.662, .640), (.95, .640), (.95, .20)]; T.forma(tr, ('#4a1c30', '#180a1e', (.66, .64), (.72, .3)), .003, .008, .02, linha=(LN, TINTA), tom=0)
    with T.dentro(tr):
        for i, y in enumerate(np.arange(.20, .66, .052)): T.linha([(.6, y), (.9, y)], .0024, '#12060f', .5); [T.linha([(.60 + j * .062 + .031 * (i % 2), y), (.60 + j * .062 + .031 * (i % 2), y + .052)], .0020, '#12060f', .5) for j in range(6)]
        for y in (.570, .440): T.forma([(.6, y - .019), (.9, y - .019), (.9, y + .019), (.6, y + .019)], '#12060f', .006, .001, .003, tom=0); [T.forma(bola(.672 + i * .036, y, .0135), ('#d8481f', OCRE)[i % 2], .008, .004, .006,
            linha=(.0014, TINTA), tom=0) for i in range(5)]
        faixa_cor(T, [(0, '#ff8a2a', .8), (.55, '#ff6a1a', .15), (1, '#ff6a1a', 0)], 0, .64, 0, .30)
    T.forma([(.636, .634), (.622, .676), (.95, .676), (.95, .634)], ('#8a2f1e', '#3a1218', (0, .68), (0, .64)), .009, .004, .008, linha=(LN, TINTA), tom=0)
    for i, (d, h) in enumerate(((.648, .150), (.695, .205), (.748, .165), (.795, .215))): fogo(O, d, .678, h, .46, 12 + i, .011)
    # the black river, with the fire on it only where the fire is
    T.forma(caixa(-.1, .10, .9, .345), ('#3a2466', '#120b2a', (0, .34), (0, .18)), .010, .001, .006, tom=0, linha=(LF, TINTA)); ziguezague(T, -.05, .85, .20, .335, .021, .050, .0050, .0026, '#7a5cb8', 9, .8)
    with T.dentro(caixa(-.1, .10, .9, .345)): sopro(T, '#ff8a2a', .78, .31, .24, .75, .09); [T.linha(ab([(x - .03, y), (x, y + .004), (x + .03, y)]), [.0006, .0050, .0006], '#ffd27a', .2) for x, y in ((.74, .325), (.70, .300), (.78, .285), (.72, .262))]
    # the god, from the thigh up, as tall as the gate
    u = .0405; L = T.em(.325, .425, u); cx_ = L.em(3.55, 0, 1.)
    s_ = ct([(-1.55, .2, 1), (-2.05, -1.2), (-2.3, -3.4, 1), (2.5, -3.4, 1), (2.15, -1.2), (1.55, .2, 1)])
    linho(L, s_, [(-1.3, 0), (-1.9, -1.2), (-2.2, -3.4)], [(1.3, 0), (2.0, -1.2), (2.4, -3.4)], 14, z=.020, red=.008, omb=.05); faixa(L, [(.2, -.1), (.3, -3.2)], 1.05, VERM, .026, OCRE2)
    braco(L, (2.45, 3.62), (4.15, 1.75), (4.65, 3.75), P2, None, .022, -1, pulso=OURO, alto=OURO); tronco(L, 0, 0, 0, 'tunica', cint=1.5, cinta=OURO, z=.027)
    faixa(L, [(-1.9, 4.0), (.1, 2.0), (1.5, .35)], .62, TURQ, .034, OCRE2); faixa(L, [(1.9, 4.0), (-.1, 2.0), (-1.5, .35)], .62, VERM, .0345, OCRE2)
    C_ = L.em(4.72, 0, 1.); f(C_, caixa(-.14, -3.4, .14, 7.8), 'ouro', .036, .003, .005, LF)
    f(C_, ct([(-.14, 7.6, 1), (-.25, 8.3), (-.6, 9.2, 1), (-.1, 8.85), (.25, 8.55), (.85, 8.3), (1.5, 7.7), (1.55, 7.4, 1), (.8, 7.6), (.14, 7.5, 1)], 6), 'ouro', .037, .004, .008, LF); mao(L, 4.65, 3.75, .15, 'punho', P2, .040)
    braco(L, (-2.45, 3.62), (-3.35, .75), (-1.55, -1.55), P, 'punho', .038, -1, pulso=OURO, alto=OURO); manga(L, (-2.45, 3.62), (-3.35, .75), .46, z=.042); ankh(L, -1.35, -2.15, 1.5, .0405) if 0 else None
    colar(L, 0, 4.72, [(1.35, [VERM]), (1.80, [TURQ, AZUL]), (2.25, ['ouro', VERM]), (2.70, [AZUL, TURQ, GESSO])], z=.043); carneiro(L.em(-.10, 5.05, 4.05), .046, P)
    d = L.em(.25, 9.65); sopro(T, '#ffb04a', *d.p([(0, 0)])[0], .085, .6); d.ouro(bola(0, 0, 1.12), .046, .005, .014, linha=(LN / u, TINTA)); d.forma(bola(0, 0, .86), ('#ff7a36', '#b32c1c', (0, .3), 1.1), .049, .005, .014, asp=.4)
    # the boat: longer than the picture
    topo = [(-.14, .560), (-.08, .465), (.02, .402), (.16, .372), (.33, .362), (.50, .372), (.62, .402), (.715, .470), (.760, .560)]
    base = [(-.17, .520), (-.10, .390), (.00, .312), (.15, .268), (.33, .256), (.51, .268), (.660, .320), (.765, .430), (.800, .540)]
    for x in (.055, .108): T.forma(mo.fita([(x + .045, .505), (x - .042, .195)], .0125), '#9a5530', .049, .004, .006, linha=(LF, TINTA), tom=0); q = T.em(x - .044, .195, 1.25, -.25); f(q,
        ct([(0, .07, 1), (-.022, .02), (-.018, -.045), (.018, -.045), (.022, .02)]), OCRE2, .050, .004, .008); [l(q, [(k, .035 - abs(k)), (k, -.04)], .0016, VERM) for k in (-.008, .0, .008)]
    casco = ct([(*topo[0], 1), *topo[1:-1], (*topo[-1], 1), (*base[-1], 1), *base[-2:0:-1], (*base[0], 1)], 9); T.ouro(casco, .048, .014, .034, linha=(LN * 1.2, TINTA)); t_, b_ = ao_longo(topo, 60), ao_longo(base, 60)
    with T.dentro(casco):
        for k, w, c in ((.17, .0115, '#27457f'), (.84, .0110, '#a8351f')): T.linha(t_ + (b_ - t_) * k, w, c, .5)
        for i in range(2, 59, 2): T.linha([t_[i] + (b_[i] - t_[i]) * .30, t_[i] + (b_[i] - t_[i]) * .72], .0034, '#6b3c16', .6)
        for i in (17, 47): T.forma(mo.fita([t_[i], b_[i]], .040, (0, 0)), '#27457f', .063, .003, .006, linha=(LF, TINTA), tom=0); T.forma(mo.fita([t_[i], b_[i]], .014, (0, 0)), TURQ, .065, .002, .004, tom=0)
    umbela(T, .772, .548, .095, -.45, 1., .95, .066)
    E = T.em(.570, .335, .042, .20); f(E, ct([(-1.0, .02, 1), (-.4, .42), (.3, .44), (1.0, -.08, 1), (.3, -.32), (-.4, -.28)], 6), GESSO, .064, .002, .005, LF); E.mancha(bola(.05, .06, .34), '#2a1512')
    l(E, ab([(-1.5, .05), (-.5, .55), (.3, .58), (1.15, -.1)], 6), .0044, TINTA, .4)
    # the shore of the dead, and those who haul
    T.forma(ct([(-.1, .190, 1), (.10, .200), (.35, .192), (.60, .200), (.9, .190, 1), (.9, -.1, 1), (-.1, -.1, 1)], 6), ('#4c3272', '#1b1136', (0, .20), (0, .01)), .060, .004, .012, linha=(LN, '#0a0616'), tom=0)
    [T.linha(ab([(x, y), (x + .02, y + .003), (x + .05, y)]), [.0006, .0022, .0006], '#7a5cb0', .3, alfa=.6) for x, y in zip(g.uniform(.0, .75, 16), g.uniform(.012, .17, 16))]
    y0, uu = .018, .0131; H_ = []
    for i, x in enumerate((.165, .400, .635)): M, br = gentinha(T, x, y0, uu, 'puxa', (0, 1, 4)[i], .064 + .002 * i); H_ += [M.p([br[0][2]])[0], M.p([br[1][2]])[0]]
    c = [(.100, .335), (.030, .262), (.055, .185), H_[0], H_[1], (.33, H_[1][1] - .004), H_[2], H_[3], (.56, H_[3][1] - .004), H_[4], H_[5], (.80, H_[5][1] + .010), (.86, H_[5][1] + .020)]; r_ = ao_longo(c, 70)
    T.ouro(mo.fita(r_, .0165, (0, 0)), .086, .007, .008, linha=(LF, TINTA))
    d = np.gradient(r_, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); [T.linha([p - t * .006 - m * .008, p + t * .006 + m * .008], .0022, '#6b3c16', .7) for p, t, m in zip(r_[1:-1], d[1:-1], n[1:-1])]
    for i, p in enumerate(H_): T.forma(bola(*p, .0112), ('#8f4d2c', '#b06a3e', '#c08650')[i // 2], .092, .004, .006, linha=(LF, TINTA), tom=0)
    T.ouro(bola(.100, .335, .0185), .090, .006, .010, linha=(LF, TINTA))
    return acaba(T)


def carneiro(H, z, pele):
    """The ram's head of the sun by night, looking right, a unit high: the long bowed nose, the slit nostril, the great horn that goes round the ear, the beard."""
    w = ct([(.10, 1.0), (-.22, .98), (-.44, .78), (-.50, .30), (-.56, -.30), (-.54, -.62, 1), (-.02, -.64, 1), (.08, -.30), (.14, .05), (.14, .5)], 8); f(H, w, '#27457f', z, .006, .02); e = mx(pele, TINTA, .35)
    with H.dentro(w): [H.linha(ab([(-.62, y + .10), (-.2, y), (.2, y + .06)], 5), .040, OCRE2, .3) for y in np.arange(-.72, 1.0, .125)]
    H.risco(w, LN / H.k, TINTA); f(H, ct([(.0, .15), (.02, -.4), (.0, -.66, 1), (.34, -.66, 1), (.34, -.30), (.42, .10)], 6), pele, z + .0015, .006, .02)
    c = ct([(-.06, .92), (.12, 1.00), (.32, .97), (.52, .85), (.70, .67), (.85, .46), (.93, .30), (.94, .20), (.88, .13), (.80, .115), (.79, .06), (.70, .02), (.52, .03), (.34, .00), (.16, -.04), (.0, .06), (-.12, .30), (-.14, .68)], 8)
    f(H, c, (mix(pele, '#ffffff', .22), pele, (.35, .85), .7), z + .003, .010, .05); H.mancha(ct([(.62, .74), (.80, .50), (.92, .28), (.94, .20), (.86, .13), (.74, .20), (.66, .44)], 6), mix(pele, '#ffffff', .38), .55)
    l(H, ab([(.88, .13), (.74, .150), (.60, .200)], 5), [.0030, .0030, .0010], TINTA, .5); l(H, ab([(.905, .285), (.850, .270), (.828, .225)], 5), [.0014, .0040, .0014], TINTA, .5)
    for i in range(5): l(H, ab([(.40 + i * .075, .845 - i * .070), (.42 + i * .07, .78 - i * .068), (.41 + i * .065, .72 - i * .066)], 4), [.0004, .0014, .0004], e, .5)
    f(H, mo.fita(ab([(.58, .04), (.60, -.12), (.66, -.28), (.76, -.34)], 6), [.16, .14, .10, .04]), '#1f2c52', z + .001, .004, .008, LF)
    [l(H, ab([(.55 + i * .05, .0), (.58 + i * .05, -.14), (.66 + i * .035, -.27)], 5), .0012, OCRE2, .4) for i in range(3)]
    q = ct([(.22, .66, 1), (.31, .75), (.43, .74), (.53, .62, 1), (.38, .59)], 6); f(H, q, '#fbf2dc', z + .012, .003, .008, LF); H.mancha(bola(.375, .668, .068), '#e0902c'); H.mancha(bola(.375, .668, .058, .026), '#120c0c')
    H.mancha(bola(.350, .700, .018), '#fffdf0')
    l(H, ab([(.12, .63), (.22, .665), (.32, .765), (.44, .755), (.56, .60)], 6), [.0016, .0040, .0050, .0044, .0014], TINTA, .4); l(H, ab([(.24, .88), (.38, .86), (.50, .76)], 5), [.0010, .0034, .0010], e, .4)
    f(H, ct([(-.02, .40), (-.24, .46), (-.52, .36), (-.66, .20, 1), (-.40, .18), (-.10, .24)], 6), pele, z + .011, .005, .010, LF); H.mancha(ct([(-.12, .37), (-.34, .38), (-.54, .24), (-.30, .26)], 5), '#d08f86', .8)
    t = np.linspace(0, 1, 46); R = .47 - .33 * t; a = 1.25 + t * 6.1; q = np.stack([-.06 + R * np.cos(a), .52 + R * np.sin(a)], 1); H.ouro(mo.fita(q, np.interp(t, [0, .15, 1], [.20, .215, .055]), (0, 1)), z + .018, .010, .018, linha=(LN / H.k, TINTA))
    d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); wd = np.interp(t, [0, .15, 1], [.20, .215, .055])
    [l(H, ab([q[i] + n[i] * wd[i] * .46, q[i] + d[i] * .03, q[i] - n[i] * wd[i] * .46], 4), .0018, '#7a4a12', .6) for i in range(2, 42, 3)]


FAZ = dict(nilo=nilo, imhotep=imhotep, horus=horus, thoth=thoth, ptah=ptah, barca=barca)
if __name__ == '__main__': banca('egipcio', FAZ)
