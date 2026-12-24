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
    perna(L, (.7, -.6), (1.9, -3.9), (1.2, -8), escuro, .010, 1, 1.15, None); perna(L, (-.7, -.6), (-1.0, -4.4), (-2.4, -8), PELE, .011, 1, 1.15, None)
    s_ = ct([(-1.90, .2, 1), (-2.35, -1.0), (-2.70, -4.9, 1), (3.35, -4.7, 1), (2.75, -1.0), (1.95, .2, 1)], 6)
    linho(L, s_, [(-1.7, 0), (-2.2, -1.6), (-2.6, -4.9)], [(1.8, 0), (2.6, -1.6), (3.3, -4.7)], 19, z=.014, carnes=(ct([(-1.9, -.4), (-.2, -.6), (.3, -5), (-2.3, -5)]), ct([(.1, -.5), (2.1, -.4), (3.2, -5), (.9, -5)])), pele=PELE, barra=([(-3, -4.2), (0, -4.45), (3.6, -4.0)], LAPIS), red=.009, omb=.05, alfa=.30)
    av = ct([(-.85, .1, 1), (1.05, .1, 1), (1.30, -3.9, 1), (-.95, -4.0, 1)], 3); f(L, av, LAPIS, .021, .003, .010)
    with L.dentro(av):
        for j in range(12):
            for i in range(-3, 5): f(L, caixa(i * .40 - .19 + j * .012, -.18 - j * .34 - .27, i * .40 + .16 + j * .012, -.18 - j * .34), (OCRE2, TURQ, VERM, TURQ)[(i + j) % 4], .0215, .002, .004, None)
    ombro = (2.95, 3.72)
    braco(L, ombro, (4.75, 4.55), (6.55, 3.35), escuro, None, .020, -1, esc=1.12, pulso=None)              # (the far arm, over the jar: its hand comes after)
    B = tronco(L, 0, 0, 0, 'tunica', cint=1.95, larg=1.16, cinta=OURO, z=.018); T.__dict__.setdefault('montes', []).append((*B.p([(.1, 1.25)])[0], .085, .055, 0., .006, len(T.niv) - 2))
    l(B, ab([(-1.5, 1.2), (.1, .72), (1.7, 1.25)], 6), [.0006, .0026, .0006], PREGA, .5); [l(B, [(k * .9 - .2, -.3), (k * 1.1 - .2, -1.5)], .0034, VERM, .4) for k in ()]
    # the jar, as long as his trunk
    ang = -.50; J = T.em(.520, .462, .365, ang + pi / 2 - pi); jar = ct([(-.105, .52, 1), (-.070, .44), (-.090, .375), (-.200, .255), (-.240, .07), (-.180, -.18), (-.095, -.36), (-.110, -.43, 1), (.110, -.43, 1), (.095, -.36), (.180, -.18), (.240, .07), (.200, .255), (.090, .375), (.070, .44), (.105, .52, 1)], 7)
    # (the river first: it leaves the jar's mouth in one fall, turns under it and runs away over the whole foot of the picture)
    fora = ab([(.700, .418), (.756, .392), (.798, .300), (.822, .190), (.835, .060), (.760, -.030), (.480, -.050), (.250, -.050), (-.06, -.050)], 10); dentro = ab([(.668, .334), (.700, .290), (.702, .226), (.668, .176), (.580, .150), (.440, .156), (.300, .148), (.140, .160), (-.06, .150)], 10)
    rio = np.vstack([fora, dentro[::-1]]); lodo = np.vstack([dentro + [0, .0], (dentro + np.stack([np.interp(np.arange(len(dentro)), [0, 18, 34, 80], [-.004, -.006, -.018, -.004]), np.interp(np.arange(len(dentro)), [0, 24, 38, 80], [0, .014, .034, .036])], 1))[::-1]])
    T.forma(lodo, ('#4a3428', '#2a1c18', (0, .20), (0, .14)), .026, .006, .014, linha=(LN, TINTA), tom=0)
    for i in range(27):                                              # (the black silt, and in it, already, the green)
        q = dentro[int(26 + i / 26 * (len(dentro) - 32))]; h = .030 + .024 * g.random(); x, y = q[0], q[1] + .024
        for d in (-1, 0, 1): c = ct([(x - .003, y, 1), (x + d * h * .22 - .0030, y + h * .55), (x + d * h * .55, y + h * (1 - .22 * abs(d)), 1), (x + d * h * .22 + .0044, y + h * .50), (x + .003, y, 1)], 5); T.forma(c, ('#8fc254', '#4f8f3c')[(i + d) % 2], .029, .003, .005, linha=(.0013, '#1d3a22'), tom=0)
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
    for i in range(4): x = .40 - i * .34; f(h, ct([(x - .17, .55), (x + .17, .52), (x + .20, -.55), (x + .06, -1.25), (x - .15, -1.22), (x - .20, -.4)], 6), escuro, .054 + .0004 * i, .004, .007, LF); h.mancha(ct([(x - .08, -.95), (x + .10, -.97), (x + .05, -1.18), (x - .09, -1.16)], 4), mx(escuro, '#e8f4ff', .55))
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
    v = ct([(-1.5, 1.0, 1), (-1.95, -.62, 1), (2.0, -.62, 1), (1.5, 1.0, 1)], 4); linho(L, v, [(-1.2, 1), (-1.8, -.7)], [(1.2, 1), (1.9, -.7)], 14, z=.0195, red=.004, omb=.05); braco(L, (2.55, 3.72), (4.55, 2.55), (5.95, 4.95), mx(P, TINTA, .12), None, .032, -1, pulso=OURO, g=0); manga(L, (2.55, 3.72), (4.55, 2.55), .50, z=.036)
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
    for i in range(4): y_ = .46 - i * .29; f(h, ct([(.70, y_ + .15), (1.30, y_ + .17), (1.66 - .06 * abs(i - 1), y_ + .04), (1.60 - .06 * abs(i - 1), y_ - .12), (1.2, y_ - .15), (.70, y_ - .13)], 6), P, .066 + .0003 * i, .004, .007, LF); h.mancha(bola(1.52 - .06 * abs(i - 1), y_ + .02, .085, .070), mx(P, '#f6e2c4', .6))
    # the square, held up by its long arm: its corner is the frame of the thing
    q = L.p([(6.22, 5.35)])[0]; E = T.em(q[0], q[1], 1., .0)
    T.forma(E.p(caixa(-.0145, -.060, .0145, .262)), ('#c8834a', '#7a4422', (q[0] - .01, .7), (q[0] + .02, .55)), .050, .007, .009, linha=(LN, TINTA), tom=0); T.forma(E.p(caixa(-.0145, .234, .205, .262)), ('#d99a5c', '#8a4e28', (.6, q[1] + .262), (.6, q[1] + .234)), .051, .007, .009, linha=(LN, TINTA), tom=0)
    for p in ((0, .248), (.186, .248), (0, -.044)): ou(E, bola(*p, .0068), .059, .003, .004)
    [E.linha([(.004, .0 + i * .018), (.0145, .0 + i * .018)], .0020, OCRE2, .4) for i in range(13)]; [E.linha([(.03 + i * .018, .234), (.03 + i * .018, .244)], .0020, OCRE2, .4) for i in range(9)]
    mao(L, 5.95, 4.95, 1.02, 'punho', mx(P, TINTA, .12), .060, k=1.05)
    return acaba(T)


FAZ = dict(nilo=nilo, imhotep=imhotep)
if __name__ == '__main__': banca('egipcio', FAZ)
