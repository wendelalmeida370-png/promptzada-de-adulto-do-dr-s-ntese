# romano_gente: the five who sit at the Roman table — Tita the baker, Gaio the driver of chariots, Severo the banker, Domicia the widow who never
# loses, and the old man of the baths —, busts cut by the same hand as the tablets (romano_a): one deep field each, one thing in the hand.
from romano_d import *
from romano_a import _curva3, _touca, _linha

MATS.update(azul=('#6f93b8', '#1c2c4a', .42, 0, .25), verde2=('#86a468', '#26401e', .42, 0, .25), chumbo=('#8b93a4', '#2a3040', .42, 0, .25), brasao=('#d8623a', '#6a1a10', .42, 0, .25),
    castanho=('#7a4a32', '#24100a', .40, 0, .2), prata=('#c6c2c0', '#545058', .42, 0, .2), pao=('#dc9a4c', '#7a3a12', .52, 0, .3), ruivo=('#c46a34', '#4e1a0a', .38, 0, .22),
    osso=('#f6ecd4', '#a88a5c', .34, 0, .15), perola=('#f6efe6', '#a89aa0', .16, 0, .05))


def busto(o=(.40, -1.50), s=1.22, **k):
    """The stance of a bust: hips far under the window, the head in its upper half. → (where it stands, its scale, the stance)"""
    return (o[0], o[1], 0), s, pose(**dict(dict(q=(0, .95, 0), olha=74, olha_q=74, olha_c=62, inclina=0, cot_d=(-1, -.8, 0), cot_e=(1, -.8, 0)), **k))


def brinco(B, s, desce=.0, r=.055, pingo=None):
    """An earring under the ear of the side s, in the head's measures."""
    c = V(-.045, -.175 - desce, .345 * s); B.novo('ouro'); B.anel(c - V(0, r * .7, 0), r, .013, (1, 0, .35 * s))
    if pingo: B.novo(pingo); B.elip(c - V(0, r * 2.1, 0), (.032, .045, .032)); B.novo('ouro'); B.elip(c - V(0, r * 2.1 + .055, 0), (.014, .014, .014))


def labios(B, sorri, r=1.):
    """A woman's painted lips, a little fuller than the skull's, up to the corners of her smile."""
    B.novo('labio'); w = 1.04 + .1 * sorri; sr = .022 * sorri; x = -.017
    B.fio(_curva3([(.404 + x, -.274 + sr, -.114 * w), (.443 + x, -.259, -.055 * w), (.453 + x, -.264, 0), (.443 + x, -.259, .055 * w), (.404 + x, -.274 + sr, .114 * w)], 15), np.array([.013, .022 * r, .021 * r, .022 * r, .013]), .004)
    B.fio(_curva3([(.402 + x, -.284 + sr, -.104 * w), (.433 + x, -.309, -.052), (.436 + x, -.313, 0), (.433 + x, -.309, .052), (.402 + x, -.284 + sr, .104 * w)], 15), np.array([.010, .023 * r, .027 * r, .023 * r, .010]), .004)


def lenco(B, mat='brasao'):
    """A kerchief bound over the hair, its knot and two ends over the ear."""
    B.novo(mat); K = SK + V(-.07, .055, 0); B.elip(K, SR * V(1.12, 1.10, 1.13), rz(12), .01); B.caixa((.36, -.32, 0), (.52, .60, .7), rz(16), .012, .02, 1)
    L = _curva3([(-.40, -.02, .10), (-.27, -.04, .34), (.02, .17, .40), (.25, .345, .27), (.36, .42, .0), (.25, .345, -.27), (.02, .17, -.40)], 41); B.fio(L, .036, .012); B.fio(L + V(-.03, .06, 0), .014, .012)
    for i in range(6): t = i / 5; B.fio(_curva3([(-.30 + .02 * i, .0 + .03 * i, .36), (-.24 + .07 * i, .28 + .03 * i, .34 - .03 * i), (-.08 + .05 * i, .55, .16 - .05 * i)], 13), [.006, .016, .004], .014, .8, (0, 0, 1))
    n = V(-.30, .02, .40); B.elip(n, (.060, .055, .05), None, .01)
    for d, w in ((V(-.20, -.22, .02), .050), (V(-.05, -.30, .05), .044)): B.fio(_curva3([n, n + d * .5 + V(-.03, .02, .03), n + d], 11), [.022, w, w * .9, .012], .006, .45, (0, 0, 1), sulco=.5)


def pao(B, c, r, R=None):
    """The baker's loaf: round, cut in eight, with a ring pressed round its middle and seeds."""
    g = np.random.default_rng(4)
    with B.em(c, R, r):
        B.novo('pao'); B.tambor((0, 0, -.16), (0, 0, .16), 1.0, .95)
        for i in range(8): a = rad(45 * i + 12); B.elip((cos(a) * .56, sin(a) * .56, .10), (.46, .30, .24), rz(45 * i + 12), .06)
        B.elip((0, 0, .16), (.25, .25, .20), None, .02); [B.cap((cos(a) * .12, sin(a) * .12, .42), (cos(a) * 1.05, sin(a) * 1.05, .26), .035, .05, .05, neg=1) for a in np.arange(8) * pi / 4 + rad(34.5)]
        B.novo('osso')
        for i in range(38): a, d = g.uniform(0, 2 * pi), g.uniform(.38, .84); B.elip((cos(a) * d, sin(a) * d, .39 - .28 * max(0, d - .55)), (.042, .024, .03), rz(g.uniform(0, 180)))


def tita():
    F = campo('#3f7a52', '#0a2016', (.42, .56), .58, 11); B = Barro(); o, s, J = busto(olha_c=58, sobe=3, tomba=4, ombro=1.12, mao_d=(-.075, 1.240, .32), mao_e=(.235, 1.230, .30))
    with B.em(o, None, s):
        pe, M = J['pe'], J['Rp']; B.novo('pele'); [braco(B, J, l, 1.30) for l in 'de']; tunica(B, J, 'leite', .3, (.22, .30), 15, 3, 1.18, manga=.62, cinto=None, fem=True, broche=None)
        c = V(.085, 1.300, .400); pao(B, c, .150, rx(-12)); B.novo('pele')
        [mao(B, J['m' + l], (-.55 * k, .95, .10), (.6 * k, .1, -1), 'aberta', e=1.20, polegar=k) for l, k in (('d', -1), ('e', 1))]
        rosto(B, J, .345, lambda b: (bandos(b, 'castanho', .054, 2), lenco(b), labios(b, 2.2), [brinco(b, k, .02, .060) for k in (1, -1)]), dict(fem=True, cheio=1., sorri=2.2, nariz=-.2, labio=.55),
            dict(aberto=.62, baixa=.15, mira=.1), 'castanho')
    assenta(F, B, dict(labio=('#cf6a50', '#7a2c1c', .32, 0, .1), leite=('#efe0c4', '#8a6a48', .46, 0, .25)), z0=.006, alto=.034, sombra=.6); return fecha(F, foco=(.42, .58), r=.62)


def gaio():
    F = campo('#3a6c98', '#0a1a30', (.46, .56), .58, 12); B = Barro(); o, s, J = busto(olha=66, olha_q=66, olha_c=120, sobe=5, tomba=-5, ombro=1.14, mao_d=(-.27, 1.42, .28), mao_e=(.30, 1.0, .2))
    with B.em(o, None, s):
        B.novo('pele'); [braco(B, J, l, 1.32) for l in 'de']; h_ = un(V(-.14, 1, .10)); e1 = mao(B, J['md'], J['md'] - J['cd'], (.4, .1, 1), 'punho', h_, .015, 1.25)
        tunica(B, J, 'branco', .3, (.22, .28), 15, 6, 1.10, manga=.42, cinto=None, broche=None); B.novo('sarda'); q, pe = J['q'], J['pe']
        [B.fio(roda(q + V(0, .20 + .036 * i, 0), J['Rp'], .200 + .002 * i, .222, 112), .0150, .002, .7, (0, 0, 1)) for i in range(5)]
        [B.fio(_curva3([pe + V(k * .19, .035, .02), pe + V(k * .165, -.06, .16), pe + V(k * .03, -.24, .235)], 13), .021, .003, .5, (0, 0, 1)) for k in (1, -1)]
        B.novo('ouro'); B.anel(pe + V(.004, -.225, .245), .034, .009); B.elip(pe + V(.004, -.225, .245), (.020, .020, .016))
        def cab(b):
            b.novo('castanho'); cachos(b, .064, .025, 200, 3); b.novo('vinho')
            L = _curva3([(-.44, .03, .12), (-.28, .05, .345), (.0, .14, .375), (.24, .23, .27), (.365, .275, .0), (.24, .23, -.27), (.0, .14, -.375), (-.28, .05, -.345), (-.44, .03, -.12)], 61)
            b.fio(L, .050, .004, .55, None)
        n = J['cab'] + J['Rc'] @ V(-.36, .05, .30) * .345; B.novo('vinho')   # (the ends of the band, that fly)
        for d, u in ((V(.34, .10, -.02), .05), (V(.30, -.03, .0), -.05)):
            B.fio(_curva3([n, n + d * .33 + V(0, u, 0), n + d * .66 - V(0, u * .8, 0), n + d], 21), [.010, .026, .029, .030], .004, .30, (0, 0, 1), sulco=.45)
        B.elip(n, (.026, .024, .022), None, .004)
        rosto(B, J, .345, cab, dict(testa=.55, queixo=.7, nariz=.1, corcova=.4, sorri=2.6, boca=.25, labio=.95, pesc=True), dict(aberto=.95, mira=-.2), 'castanho')
        # the whip: its stock in the fist, the lash that goes round behind him
        B.novo('sarda'); B.fio([e1 - h_ * .13, e1 + h_ * .30], [.018, .013]); B.novo('ouro'); [B.anel(e1 + h_ * y, .019, .006, h_) for y in (-.12, -.07, .075, .28)]
        t = e1 + h_ * .30; B.novo('escuro2'); B.fio(_curva3([t, V(-.30, 1.90, .1), V(-.14, 1.925, .0), V(.10, 1.88, -.1), V(.26, 1.915, -.1), V(.31, 1.85, -.1), V(.25, 1.815, -.1), V(.215, 1.855, -.1)], 61), [.011, .008, .004], .002)
    assenta(F, B, dict(pele=('#e2aa78', '#7a3e20', .40, 0, .3)), z0=.006, alto=.034, sombra=.6); return fecha(F, foco=(.44, .58), r=.62)


def severo():
    F = campo('#b98a3a', '#2c1808', (.42, .56), .58, 13); B = Barro(); o, s, J = busto(olha=80, olha_q=80, olha_c=66, sobe=-4, ombro=1.12, mao_d=(-.21, 1.325, .32), mao_e=(.30, 1.05, .2))
    with B.em(o, None, s):
        pe, c, q = J['pe'], J['c'], J['q']; B.novo('pele'); [braco(B, J, l, 1.15) for l in 'de']; h_ = un(V(.10, 1, .05)); e1 = mao(B, J['md'], (.75, .55, .15), (.1, .3, -1), 'punho', h_, .022, 1.22)
        tunica(B, J, 'chumbo', .3, (.22, .28), 15, 8, 1.08, manga=.66, cinto=None, broche=None)
        capa(B, [[pe + V(.30, -.06, -.12), pe + V(.09, .0, -.06)], [pe + V(.27, .035, -.02), pe + V(.095, .075, .03)], [pe + V(.29, .0, .08), pe + V(.085, -.01, .14)],
            [pe + V(.30, -.12, .10), pe + V(.06, -.12, .20)], [pe + V(.30, -.50, .16), pe + V(-.06, -.46, .22)]], 'branco', 13, 7, bainha=0)
        B.novo('vinho'); b = e1 - h_ * .115 + V(0, 0, .015); B.elip(b, (.078, .078, .066), None, .02); B.cap(b + h_ * .06, e1 + h_ * .02, .050, .026, .03)   # (the purse, by its neck; it is heavy)
        g = np.random.default_rng(3)
        [B.fio(_curva3([e1 - h_ * .03 + V(cos(a) * .03, 0, sin(a) * .03), b + V(cos(a) * .075, .03, sin(a) * .062), b + V(cos(a) * .053, -.058, sin(a) * .047)], 9), [.007, .011, .003], .012, .8) for a in np.linspace(.1, 3.04, 9)]
        B.novo('ouro'); B.anel(e1 - h_ * .062, .034, .008, h_); B.novo('vinho'); [B.fio([e1 + h_ * .06, e1 + h_ * .088 + V(k * .026, .0, .01)], [.012, .020], .006, .5, (0, 0, 1)) for k in (-1, 0, 1)]
        rosto(B, J, .345, lambda b_: (b_.novo('prata'), curto(b_, 5, comp=.15, r=.036, n=170)), dict(nariz=.5, corcova=1., testa=1.1, cenho=1., queixo=.6, magro=0, velho=.75, labio=.7),
            dict(cenho=1., aberto=.72, baixa=.1, mira=.1), 'prata')
    assenta(F, B, z0=.006, alto=.034, sombra=.6); return fecha(F, foco=(.42, .58), r=.62)


def torre(B, mat='ruivo'):
    """The great hair of a Roman lady: a diadem of drilled curls that stands over the brow, and the braids wound behind it."""
    B.novo(mat); _touca(B); H = _curva3([(.355, .30, 0), (.30, .21, .20), (.18, .09, .295), (.05, .0, .33), (-.04, -.10, .325)], 21); g = np.random.default_rng(5)
    for j in range(7):   # (row on row, from the brow up)
        al = j / 6; m = int(9 - 4 * al)
        for s in (1, -1):
            for i in range(m + 1):
                if i == 0 and s < 0: continue
                f = i / m; k = H[int(20 * f * (1 - .25 * al))] * V(1, 1, s); up = V(-.05, .56 * cos(f * pi / 2) ** .8 + .03, .10 * s * f) * (.12 + .88 * al); p = k + up
                B.elip(p - V(.05, .0, .02 * s * f), (.075, .070, .075), None, .03)
                caracol(B, p + V(.030, 0, .012 * s * f), un(V(1 - .55 * f, .10, .9 * f * s + 1e-3)), .056 * g.uniform(.92, 1.08), .025, g.uniform(0, 6), 1.2, 1 if (i + j) % 2 else -1, sulco=.3)
    B.cap((.10, .42, 0), (.18, .72, 0), .26, .14, .05)
    for i in range(6): a = 26 * i; n = un(V(-cos(rad(a * .5 - 20)), .35, 0)); B.anel(V(-.26 - .035 * i * (i < 4), .30 - .02 * i, 0), .27 - .035 * i, .045, n, .008)
    [mecha(B, [(-.02, -.10, .33 * s), (.03, -.24, .335 * s), (.0, -.38, .31 * s)], .030, .012, 2, .66, .005, V(.3, 0, s), .040, s, 13) for s in (1, -1)]


def domicia():
    F = campo('#7c3f74', '#1e0a24', (.42, .54), .58, 14); B = Barro(); o, s, J = busto((.38, -1.56), olha=78, olha_q=78, olha_c=116, sobe=6, tomba=2, ombro=1.0, mao_d=(-.33, 1.36, .26), mao_e=(.30, 1.0, .2))
    with B.em(o, None, s):
        pe = J['pe']; B.novo('pele'); [braco(B, J, l, .98) for l in 'de']; f_ = un(V(.30, 1, .12)); mao(B, J['md'], f_, (.7, 0, 1), 'cuia', e=1.12, abre=.8)
        tunica(B, J, 'pano', .3, (.20, .26), 17, 9, 1.0, manga=.5, cinto=None, fem=True, broche=None)
        capa(B, [[pe + V(.27, -.06, -.12), pe + V(.12, .0, -.06)], [pe + V(.25, .035, -.02), pe + V(.12, .065, .03)], [pe + V(.27, .0, .06), pe + V(.13, .0, .12)],
            [pe + V(.29, -.12, .08), pe + V(.13, -.13, .19)], [pe + V(.32, -.46, .14), pe + V(.10, -.46, .22)]], 'azul', 8, 7, bainha=0)
        capa(B, [[pe + V(-.25, -.06, -.12), pe + V(-.12, .0, -.06)], [pe + V(-.23, .035, -.02), pe + V(-.12, .065, .03)], [pe + V(-.25, .0, .06), pe + V(-.13, .0, .12)],
            [pe + V(-.26, -.12, .06), pe + V(-.13, -.13, .18)], [pe + V(-.27, -.46, .10), pe + V(-.08, -.46, .21)]], 'azul', 7, 3, bainha=0)
        N = roda(pe + V(0, .055, 0), J['Rp'], .098, .104, 105, 15); N = N + V(0, 1, 0) * (-.075 * (1 - (np.linspace(-1, 1, 15)) ** 2))[:, None] + V(0, 0, .010)
        for i, p in enumerate(N): B.novo('perola' if i % 2 == 0 else 'vinho'); B.elip(p, (.0165, .0165, .0165) if i % 2 == 0 else (.011, .011, .011))
        def cab(b):
            labios(b, .9, 1.05); torre(b); b.novo('ouro')
            L = _curva3([(-.06, .0, .345), (.07, .08, .345), (.20, .19, .285), (.33, .305, .12), (.372, .335, 0), (.33, .305, -.12), (.20, .19, -.285), (.07, .08, -.345), (-.06, .0, -.345)], 49)
            L = SK + (L - SK) * V(1.17, 1.06, 1.17); b.fio(L, .026, .004, .6)
            b.novo('perola'); [b.elip(L[i] + un(L[i] - SK) * .020, (.024, .024, .024)) for i in range(2, 48, 4)]; [brinco(b, k, .10, .045, 'perola') for k in (1, -1)]
        rosto(B, J, .335, cab, dict(fem=True, nariz=.3, corcova=.35, labio=.55, sorri=.9, queixo=.2), dict(aberto=.70, baixa=.05, mira=-.25), 'castanho')
        # the die, between her fingers
        d = J['md'] + f_ * .212 + V(.050, .0, .065); R = rz(18) @ rx(28) @ ry(-32); B.novo('osso'); B.caixa(d, (.036, .036, .036), R, .008, .004); B.novo('vinho')
        for n, us in ((2, ((0, 0), (1, 1), (-1, -1))), (1, ((0, 0),)), (0, ((1, 1), (-1, -1), (1, -1), (-1, 1), (0, 0)))):
            for a, c in us: v = np.zeros(3); v[n] = .042 * (1 if R[2, n] > 0 else -1); v[(n + 1) % 3], v[(n + 2) % 3] = a * .0175, c * .0175; B.elip(d + R @ v, (.0075, .0075, .0075))
    assenta(F, B, dict(labio=('#c8503c', '#6a1c14', .30, 0, .1), iris=('#5f9a58', '#24482a', .2, 0, 0)), z0=.006, alto=.034, sombra=.6); return fecha(F, foco=(.42, .58), r=.62)


def velho():
    F = campo('#b4582c', '#2e0e08', (.42, .56), .58, 15); B = Barro(); o, s, J = busto(olha=80, olha_q=80, olha_c=112, sobe=6, tomba=4, ombro=1.04, mao_d=(-.34, 1.42, .24), mao_e=(.30, 1.0, .2))
    with B.em(o, None, s):
        pe = J['pe']; B.novo('pele'); [braco(B, J, l, 1.0) for l in 'de']; mao(B, J['md'], (.10, 1, .08), (.5, 0, 1), 'aponta', e=1.18)
        tunica(B, J, 'verde2', .3, (.22, .28), 15, 10, 1.06, manga=.55, cinto=None, broche=None)
        capa(B, [[pe + V(.22, .055, -.08), pe + V(.10, .05, -.06)], [pe + V(.235, .055, .06), pe + V(.105, .035, .10)], [pe + V(.250, -.16, .16), pe + V(.105, -.17, .20)], [pe + V(.255, -.50, .18), pe + V(.095, -.50, .22)]], 'branco', 7, 7, bainha=0)
        def cab(b):
            b.novo('leite'); g = np.random.default_rng(6)   # (bald; the curls left over the ears and at the nape)
            for s_ in (1, -1):
                for i in range(20):
                    p = na_cabeca((-.42 + .034 * (i % 10) + g.normal(0, .008), -.15 + .10 * (i // 10) + .035 * (i % 2), (.30 - .02 * (i // 10)) * s_), .05)
                    caracol(b, p, normal(p), .058, .025, g.uniform(0, 6), 1.2, 1 if i % 2 else -1, sulco=.3)
            b.novo('leite'); barba(b, 1.25, 9, 170, .036, .040)
        rosto(B, J, .340, cab, dict(nariz=.5, corcova=.8, testa=.8, velho=1., cheio=.5, sorri=1.6), dict(aberto=.80, baixa=.0, mira=-.1), 'leite')
    assenta(F, B, dict(pele=('#efc9a0', '#a06640', .38, 0, .3)), z0=.006, alto=.034, sombra=.6); return fecha(F, foco=(.42, .58), r=.62)


FAZ = dict(tita=tita, gaio=gaio, severo=severo, domicia=domicia, velho=velho)
if __name__ == '__main__': banca('romano', FAZ, onde='gente')
