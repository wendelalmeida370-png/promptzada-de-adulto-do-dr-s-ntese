# romano_b: ten tablets of Rome cut like great cameos — the she-wolf, the faun, the geese, Romulus, Remus, the gladiator, the legionary, the
# praetorian, the triumph, the Ides. Each scene is modelled whole in clay (romano_b_barro), seen by an eye that stands in it, and pressed into the stone.
from romano_b_coisas import *
from romano_b_coisas import _casco
from romano_b_corpo import _rx, _ry, _rz
from romano_b_feras import *

MARFIM, MEL = '#f3e2c8', '#d9a866'
def pedras(**k):
    """The stones every scene shares; a scene changes what is its own."""
    P = dict(pele=Pedra('#f0d9ba'), labio=Pedra('#cf8f72'), boca=Pedra('#4a1814'), dente=Pedra('#fff4de'), olho=Pedra('#f8eed8'), iris=Pedra('#5a3a22'), pupila=Pedra('#1a100c'), cabelo=Pedra('#9a6232'), barba=Pedra('#9a6232'),
             tunica=Pedra(MARFIM), cinto=Pedra('#7a4526'), manto=Pedra('#a3242c'), sola=Pedra('#74452a'), couro=Pedra('#9c3a28'), madeira=Pedra('#8f6238'), ouro=Pedra(FOLHA_OURO, metal=1, asp=.32), bronze=Pedra('#b87a34', metal=1,
                     asp=.38), ferro=Pedra('#aeb4be', metal=1, asp=.34),
             couraca=Pedra('#d29a42', metal=1, asp=.34), pluma=Pedra('#fbf3e4'), breu=Pedra('#120c0a'), escudo=Pedra('#a8281e'), emblema=Pedra(FOLHA_OURO, metal=1,
                     asp=.33), chifre=Pedra('#b48c58'), casco=Pedra('#5c4230'), luz=Pedra('#ffffff'), folha=Pedra('#6f9a5c'), ramo=Pedra('#6a4a30'))
    P['*'] = Pedra(MARFIM); P['arreio'] = Pedra('#8c2030', '#3a1020')
    for n, v in k.items(): P[n.replace('_', '-')] = v if isinstance(v, Pedra) else Pedra(v)
    return P


# ------------------------------ the she-wolf ------------------------------
def bebe(Q, seed=1, braco=False, acorda=True, vira=0.):
    """A child in swaddling: y from the feet to the head, z up out of the bundle; one small arm free."""
    Q.grupo(); Q.elip((0, .20, 0), (.105, .150, .092), k=.05, tag='pano'); Q.elip((0, .045, 0), (.075, .10, .068), k=.05, tag='pano'); Q.elip((0, .315, -.01), (.088, .055, .075), k=.04, tag='pano')
    raio = lambda y: np.interp(y, [-.05, .05, .20, .33, .38], [.050, .078, .106, .090, .070])
    volta = lambda y, s, w, r, f, tag: Q.fio([(cos(a) * raio(y) * w, y + s * .036 * cos(a), sin(a) * raio(y) * .90 * w) for a in np.linspace(-.25, pi + .25, 17)], r, .003, tag, (0, .0, 1), f)
    for i in range(15): Q.grupo(); volta(-.035 + i * .0275, 1, 1.0, .0205, .42, 'pano')                                      # (bound round and round, and the red ribbon crossed over it)
    Q.grupo(); [volta(y, s, 1.125, .0085, 1., 'faixa') for y in (.03, .13, .23) for s in (-1.3, 1.3)]
    H = Q.em((0, .425, .015), gira(vira, -.05), .80); H.grupo(); H.elip((0, .02, 0), (.098, .100, .105), k=.02, tag='bebe'); H.elip((0, -.045, .030), (.076, .058, .068), k=.03, tag='bebe')
    H.elip((0, -.085, .060), (.026, .020, .022), k=.02, tag='bebe')
    for s in (-1, 1): H.elip((s * .046, -.046, .066), (.034, .032, .030), k=.02, tag='bebe'); H.elip((s * .038, .004, .096), (.022, .014, .016), k=.014, tira=True); H.elip((s * .096, -.012, -.004), (.010, .025, .017), k=.006, tag='bebe')
    H.elip((0, -.024, .106), (.0125, .0105, .012), k=.012, tag='bebe'); H.elip((0, -.056, .088), (.018, .011, .012), k=.006, tag='labio')
    H.fio([(-.020, -.055, .092), (0, -.058, .101), (.020, -.055, .092)], [.001, .0022, .001], .003, tira=True); O = H.em(); O.grupo()
    for s in (-1, 1):
        c = v3(s * .038, .000, .080); O.elip(c, .0165, k=.001, tag='olho' if acorda else 'bebe')
        if acorda: O.elip(c + v3(s * .001, .003, .0135), .0078, k=.001, tag='iris'); O.elip(c + v3(s * .001, .003, .0195), .0040, k=.001, tag='pupila')
        O.fio([c + (-s * .016, -.004, .010), c + (0, .0095 if acorda else -.006, .0165), c + (s * .018, -.003, .006)], [.0016, .0036, .0016], .004, 'bebe')
    H.grupo(); g = np.random.default_rng(seed)
    [H.fio([v3(x, .100 - x * x * 5, .045 + g.normal(0, .01)), v3(x * 1.2 + .012, .108 - x * x * 5, .072), v3(x * 1.2 - .004, .086 - x * x * 5, .092)], [.007, .008, .002], .004, 'cabelo') for x in np.linspace(-.05, .05, 6)]
    if braco:
        Q.grupo(); a, c = v3(.085, .30, .05), v3(.13, .37, .13); m = v3(braco); Q.cap(a, c, .032, .027, .02, 'bebe'); Q.cap(c, m, .028, .020, .02, 'bebe'); d = un(m - c)
        Q.elip(m + d * .022, (.022, .022, .018), k=.012, tag='bebe'); [Q.cap(m + d * .03, m + d * .058 + v3((i - 1.5) * .013, abs(i - 1.5) * -.003, 0), .0080, .0065, .006, 'bebe') for i in range(4)]
    return Q


def figueira(Q, p, d, comp, seed=1, tag='figo'):
    """A fig leaf: five lobes round a stalk."""
    d = un(d); b = un(np.cross(d, (0, 0, 1))); p = v3(p)
    for a, l, w in ((-1.55, .52, .15), (-.74, .86, .165), (0, 1.08, .18), (.74, .86, .165), (1.55, .52, .15)):
        e = d * cos(a) + b * sin(a); n = v3(0, 0, 1) - e * .12; C = [p + d * comp * .10 + e * comp * l * .74 * t - v3(0, 0, comp * .10 * t * t) for t in np.linspace(0, 1, 10)]
        Q.fio(C, [comp * w * q for q in (.45, .52, .62, .78, .92, .95, .84, .50)], comp * .03, tag, n, .15)
        Q.fio([c + n * comp * w * .105 for c in C], [comp * .016, comp * .012, comp * .006], comp * .02, tira=True)
    Q.cap(p - d * comp * .25, p + d * comp * .12, comp * .028, comp * .022, .004, 'ramo')


def lupa():
    F = folha_nova('#0d2f3a', '#0a1f2a', 11, '#12424c', (.52, .60, .24, '#5fb0b4')); cam = Camera((.30, .95, 6.2), (.0, .66, 0), 14.6)
    # the river outside, its far bank, the falling water of light
    M = Massa(); Q = M.raiz; Q.grupo(.05, (3, 9, 3), 3); [Q.elip((x, y, -4.2), (w, h, .3), k=.2, tag='longe') for x, y, w, h in ((-.6, 1.05, .8, .28), (.7, 1.10, .9, .36), (1.6, 1.2, .6, .5))]
    Q.grupo(.10, (5, 5, 5), 4); [Q.elip((x, 1.40 + h * .5, -4.0), (w, h, .2), k=.06, tag='longe') for x, w, h in ((-.1, .16, .20), (.18, .20, .34), (.50, .17, .26), (.80, .24, .40), (1.15, .2, .3))]
    halo(F, .50, .62, .17, '#9fe0d8', .55, 1.7); borrao(F, M, cam, {'*': Pedra('#7cc0bc')}, '#0f424e', z=.0006, alto=.004, lava=.55, sombras=False)
    M = Massa(); Q = M.raiz; g = np.random.default_rng(5); Q.grupo()
    for i in range(30):
        z = 1.0 - 4.6 * (i / 30) ** .8; x = g.uniform(-1.1, 1.1); L = g.uniform(.18, .55)
        Q.curva([(x - L, .02, z), (x - L * .3, .02 + g.uniform(-.01, .01), z + .02), (x + L * .4, .02, z), (x + L, .02, z)], [.002, .012, .012, .002], k=.004, tag='agua', n=(0, 1, .3), f=.6)
    borrao(F, M, cam, {'*': Pedra('#a9dcd6')}, '#155058', z=.001, alto=.004, sombras=False, lava=.25)
    # the grotto: great stones leaning over
    M = Massa(); Q = M.raiz; Q.grupo(.075, (3.2, 5.5, 3.2), 4)
    for x, y, z, a, b, c, t in ((-1.02, .55, -.9, .30, .75, .5, .1), (-.86, 1.22, -.9, .36, .44, .5, -.5), (-.36, 1.52, -.8, .60, .22, .5, .15), (.30, 1.60, -.8, .55, .19, .5, -.1), (.88, 1.45, -.8, .34, .32, .5, -.5),
            (1.08, .85, -.8, .22, .62, .5, 0)):
        Q.elip((x, y, z), (a, b, c), _rz(t), .10, 'rocha')
    borrao(F, M, cam, {'*': Pedra('#4d8286', '#123c46')}, '#0c2c36', z=.002, alto=.011, luz=(-.3, .7, .6), escuro=.25)
    # the wolf over the two
    M = Massa(); Q = M.raiz; T = _ry(-.62); L = Q.em((-.04, .12, -.10), T, 1.); dir_ = (-.40, -.46, .80); loba(L, cab=(.70, .72, .34), olha=T.T @ mira(dir_, (0.05, 1, .3)), pelos=2600, boca=.0, orelhas=.25)
    Q.grupo(.03, (6, 6, 6), 3); Q.elip((-.05, -.04, .0), (1.15, .17, .62), k=.05, tag='chao'); Q.elip((.62, .0, .35), (.30, .15, .30), k=.08, tag='chao'); Q.elip((-.72, .0, .2), (.35, .16, .30), k=.08, tag='chao')
    for p, y, z, k, b, ac, vi, e_ in (((-.53, .19, .42), (.52, .66, -.10), (.10, .25, 1), 1, (.17, .50, .20), True, .30, .98), ((.53, .18, .46), (-.52, .58, -.10), (-.10, .25, 1), 2, False, True, -.35, .94)):
        bebe(Q.em(p, eixo_y(y, z), e_), k, braco=b, acorda=ac, vira=vi)
    Q.grupo(); [folha3(Q, (g.uniform(-.9, .9), .12, g.uniform(.45, .62)), (g.normal(), .25, g.normal() * .3), .10, .035, (0, 1, .7), 'figo') for _ in range(16)]
    V = Vista(M, cam)
    poe(F, V, pedras(lobo=Pedra('#f6ddb0', '#7c6a58'), bebe='#f6dcc0', pano=Pedra('#fbf1de', '#8c9488'), faixa=Pedra('#b8343c', '#5a2430'), chao=Pedra('#3f7074', '#123840'), figo='#7fa86a', nariz='#2c1c18', pupila='#1a100c', unha='#3a2a20',
            olho_lobo=Pedra(FOLHA_OURO), orelha_dentro='#b87a5c', cabelo='#b07a40'), (-.45, .62, .64), .004, .024, campo='#0f3440', contra=((.8, .5, -.1), '#7fd6d8', .30), escuro=.30)
    # the fig tree that hangs over the mouth of the cave
    M = Massa(); Q = M.raiz; Q.grupo(); Q.curva([(1.00, .45, .55), (.90, 1.00, .5), (.80, 1.38, .5), (.40, 1.58, .55), (-.12, 1.62, .6)], [.085, .070, .052, .034, .016], tag='ramo')
    Q.curva([(.82, 1.32, .5), (.70, 1.24, .6), (.60, 1.22, .65)], [.03, .02, .012], tag='ramo'); Q.grupo()
    for i, (x, y) in enumerate(((.72, 1.50), (.55, 1.46), (.38, 1.52), (.20, 1.48), (.02, 1.54), (-.14, 1.52), (.78, 1.26), (.60, 1.20), (.82, 1.42), (.66, 1.36), (.30, 1.60))):
        figueira(Q, (x, y, .64 + .03 * (i % 3)), (g.normal(0, .5), -1, .1), .25 + .05 * (i % 3), i)
    [Q.elip((x, y, .74), (.032, .042, .032), k=.004, tag='fruto') for x, y in ((.52, 1.30), (.44, 1.36), (.12, 1.40))]
    borrao(F, M, cam, pedras(figo=Pedra('#86b070', '#2c5c4c'), fruto='#8a4a6a', ramo=Pedra('#8a6c4c', '#2c4440')), '#0f3440', z=.010, alto=.014, luz=(-.45, .62, .64)); return pronta(F, gasto=.25)


# ------------------------------ the faun ------------------------------
def fauno():
    F = folha_nova('#0e2a1c', '#0a1c16', 21, '#164028', (.44, .56, .30, '#3f7a46')); cam = Camera((.25, 1.25, 6.4), (.05, .80, 0), 15.4); g = np.random.default_rng(3)
    M = Massa(); Q = M.raiz
    for x, r, z in ((-1.5, .13, -4), (-.85, .10, -4.6), (.95, .15, -3.6), (1.7, .12, -4.5), (.25, .07, -5.2)):
        Q.grupo(.03, (6, 2, 6), 3); Q.curva([(x, -.5, z), (x + .05, 1, z), (x - .06, 2, z), (x + .10, 3.4, z)], [r * 1.3, r, r * .9, r * .7], tag='longe', m=4)
        Q.curva([(x, 1.7, z), (x + .3, 2.1, z), (x + .55, 2.6, z)], [r * .5, r * .35, r * .15], tag='longe')
    for i in range(90): x = g.uniform(-2.0, 2.2); y = g.uniform(1.75 + .35 * (abs(x - .1) < .9), 2.8); folha3(Q, (x, y, -3.6), (g.normal(), -1, 0), .20, .085, (0, 0, 1), 'longe')
    borrao(F, M, cam, {'*': Pedra('#6fa468')}, '#14381f', z=.0006, alto=.006, lava=.42, luz=(.3, .6, .6))
    M = Massa(); Q = M.raiz
    for i in range(26):
        x = g.uniform(-1.2, 1.3); z = g.uniform(-1.0, -.4); h = g.uniform(.5, 1.0) * (1.3 if abs(x) > .7 else .7); s = g.normal(0, .18); Q.grupo()
        Q.curva([(x, -.1, z), (x + s * .3, h * .5, z), (x + s, h, z)], [.012, .009, .003], tag='junco')
        [folha3(Q, (x + s * .2 * j, h * .22 * j, z), (g.choice((-1, 1)) * .8, 1, 0), .36, .035, (0, 0, 1), 'junco', .5) for j in (1, 2, 3)]
    borrao(F, M, cam, {'*': Pedra('#7fb060', '#1f5030')}, '#123420', z=.0015, alto=.008, lava=.2, luz=(.3, .6, .6))
    M = Massa(); Q = M.raiz; Q.grupo(.028, (3, 16, 16), 4); Q.curva([(-1.4, .30, -.12), (-.6, .36, -.05), (.3, .33, -.02), (1.35, .20, -.1)], [.24, .235, .22, .19], tag='tronco')
    Q.curva([(-.62, .5, -.1), (-.72, .72, -.15), (-.70, .86, -.15)], [.07, .05, .036], k=.05, tag='tronco'); Q.grupo(.03, (6, 6, 6), 3); Q.elip((0, -.06, .15), (1.5, .15, .7), tag='chao')
    G = Gente(Q, (-.16, .66, .02), (.15, 1, .16), (.50, 0, 1), maoE=(.265, 1.10, .44), maoD=(.085, 1.07, .52), peE=(.44, .20, .46), peD=(-.16, .20, .34), joE=(.35, .5, 1), joD=(-.3, .5, 1), cotE=(1, -.9, .1), cotD=(-1, -.6, .1),
            cabeca=gira(.50, .20, -.22), forte=.95)
    veste(G, 'tunica', 2, ate=.38, manga=.35, n=12, arcos=1); Q.grupo(); G.bracos(); H = G.C; Q.grupo(); rosto(H, nariz=-.4, gordo=.55, ri=.6, olha=(.25, -.35), abre=.35, bravo=-.5, orelha=False)
    cabelo(H, 'crespo', 4, n=300); barba(H, .034, 3, n=70, bigode=False, r=.0068)
    for s in (-1, 1):
        E = H.em(); E.grupo(); a = v3(s * .070, .006, -.010); d = un((s, .42, -.12)); E.cap(a, a + d * .045, .014, .024, .01, 'pele', (0, .1, 1), .45)
        E.cap(a + d * .045, a + d * .115, .024, .003, .01, 'pele', (0, .1, 1), .45); E.cap(a + d * .025 + v3(0, 0, .010), a + d * .085 + v3(0, 0, .008), .012, .003, .004, tira=True)
        E.grupo(); C = curva3([(s * .040, .105, .045), (s * .060, .160, .050), (s * .092, .205, .020), (s * .100, .215, -.030)], 6); E.fio(C, [.021, .018, .013, .004], .004, 'chifre')
        [E.anel(C[i], .0205 - .0008 * i, .0040, mira(C[i + 1] - C[i]), .003, 'chifre') for i in range(1, 14, 2)]
    # the goat's legs
    K = Couro(Q.em(tag='pelo'), 'pelo', .04); K.Q.grupo()
    for l, dz in (('E', 1), ('D', -1)):
        h, j, p = G.cx[l], G.j[l], G.p[l]; t = j + v3(-.04 if l == 'D' else .03, -.225, -.06 if l == 'D' else .0); pe = v3(p[0], .135, t[2] + .12); K.cap(h - (0, .015, 0), j, .078, .060); K.cap(j, t, .062, .034); K.cap(t, pe, .031, .027, .02); f = pe
        for s in (-1, 1): K.Q.cap(f + v3(s * .015, -.012, .010), f + v3(s * .020, -.058, .034), .021, .029, .003, 'casco')
    P_, N_ = K.semeia(620, 4, lambda p: p[:, 1] > .17, (0, 0, 1), .8); K.pelo(P_, N_, lambda p: (v3(.05, -1, .15), 1. if p[1] > .3 else .7), .062, .0095, 5, f=.6, torce=.4)
    # the syrinx, the hands that hold it, its mouth at the lip
    b = H.p((0, -.080, .118)); fr = un(G.Rc @ v3(0, -.25, 1)); x = un(G.Rc @ v3(1, 0, 0)); d = un(v3(0, -1, 0) + fr * .42); Q.grupo()
    for i in range(8): L = .19 - .0145 * i; q = b + x * (i - 3.5) * .0195; Q.cil(q + d * L / 2, .0098, L / 2, eixo_y(-d, fr), .002, tag='cana'); Q.cil(q, .0062, .012, eixo_y(-d, fr), .001, tag='breu')
    for f in (.045, .085): Q.fio([b + d * f + x * -.082 + fr * .010, b + d * f + x * .082 + fr * .010], .0068, .002, 'ouro')
    for l, s in (('E', 1), ('D', -1)): alvo = b + d * .085 + x * s * .098 - fr * .010; vem = un(alvo - G.c[l]); w = alvo - vem * .06; Q.grupo(); Q.cap(G.m[l], w, .0265, .0265, .02, 'pele'); mao(Q.em(), w, vem, eixo=-d, lado=s, k=.92)
    # the kid that listens
    cabrito(Q.em((.62, .10, .62), _ry(-2.55), 1.15), cab=(.25, .61, .0), olha=gira(pi / 2, -.42, .12), seed=3)
    Q.grupo(); [folha3(Q, (g.uniform(-1.1, 1.1), .08, g.uniform(.55, .8)), (g.normal(0, .6), 1, .2), g.uniform(.10, .22), .030, (0, .2, 1), 'folha') for _ in range(46)]
    V = Vista(M, cam)
    poe(F, V, pedras(tunica=Pedra('#f0dcae', '#5c6434'), tronco=Pedra('#7c6c48', '#1c3420'), chao=Pedra('#3a6a3a', '#12301e'), pelo=Pedra('#b88448', '#3c3420'), cabelo='#7a4422', barba='#7a4422', cana=Pedra('#ecca78'),
            cabrito=Pedra('#fdf2d8', '#9a9c68'), folha=Pedra('#6c9c4c', '#1e4a2a'), olho_boi='#2a1810', nariz='#6a4038', orelha_dentro='#d89a80'), (.42, .60, .66), .003, .026, campo='#123420', contra=((-.8, .4, -.1), '#8fe070', .28), escuro=.32)
    for i in range(40):   # (the fireflies: gold grains, each with its breath of light)
        x, y = g.uniform(.05, .76), g.uniform(.10, .86); r = g.choice((.0032, .0045, .006))
        if V.ok[int((.9 - y) * F.py), int(x * F.px)] and g.random() < .7: continue
        halo(F, x, y, r * 6, '#ffe27a', .60); halo(F, x, y, r * 1.1, '#fffbe0', 1., 3)
    return pronta(F)


# ------------------------------ the geese of the hill ------------------------------
def gansos():
    F = folha_nova('#0c1150', '#080a26', 31, '#141c5c', (.52, .56, .30, '#26348a')); cam = Camera((.1, .55, 6.2), (.05, .98, 0), 19.); g = np.random.default_rng(8)
    lua(F, .50, .575, .235, brilho='#8c90cc', claro=.6); estrelas(F, 26, 3, lambda x, y: y > .35 and hypot(x - .5, y - .575) > .28)
    nuvens(F, [(.14, .40, .34, .045), (.70, .34, .30, .040), (.66, .80, .26, .030)], '#8a8cc4', '#25265a', 4, z=.003, k=.55)
    M = Massa(); Q = M.raiz                                                                                                       # (the city's roofs below, and the hill)
    Q.grupo(.02, (9, 9, 9), 2); Q.elip((0, -.55, -4), (3.2, .75, .5), tag='longe')
    for x, w, h in ((-1.7, .28, .30), (-1.2, .22, .42), (1.35, .30, .36), (1.85, .24, .24)):
        Q.grupo(); Q.caixa((x, .15 + h / 2, -3.6), (w, h, .3), tag='longe'); [Q.caixa((x + s * w * .5, .15 + h * 1.5 + w * .22, -3.4), (w * .62, .025, .4), _rz(-s * .42), tag='longe') for s in (-1, 1)]
    borrao(F, M, cam, {'*': Pedra('#7c7cb4')}, '#1c1c44', z=.0005, alto=.004, lava=.5)
    muro = pedras(pedra=Pedra('#6e6c9c', '#25244c'), madeira=Pedra('#a47a54', '#3c2c3c'), pele='#e8c4a0', cabelo='#d08a3c', barba='#d08a3c', bico=Pedra('#f09a3c'), pena=Pedra('#cfcde4', '#5a5a92'), pena2=Pedra('#e6e2ee', '#6c6ca0'),
            pena3=Pedra('#f6f0f0', '#7c7cac'), pluma=Pedra('#fdf7ee', '#7e80b4'), olho='#f0b040', pupila='#140c10', lingua='#d8504a')
    # the two behind, each crying its own way
    M = Massa(); Q = M.raiz
    abre_ = lambda k, a=0.: (lambda q: [asa3(q, (.08, .40, z * .10), (-.06, .60, z * .26), (.02, .84, z * .40), (-.12 + a, 1.02, z * .60), (-1, -.3, z * .3), (-.8, .2, z * .6), (-.45, 1, z * .55), (.24, .34, .40), (.2, -.1, 1), nr=16) for z in k])
    ganso(Q.em((-.72, .42, -.75), _ry(pi - .35), .86), pesc=((.22, .44, 0), (.30, .60, 0), (.30, .76, 0), (.40, .86, 0)), bico=(1, .10, 0), asas=abre_((-1, 1)), lado=-1, seed=3)
    ganso(Q.em((.62, .42, -.9), _ry(.25), .80), pesc=((.18, .44, 0), (.24, .60, 0), (.22, .76, 0), (.30, .88, 0)), bico=(.8, .6, .2), asas=abre_((-1, 1), .1), seed=4)
    borrao(F, M, cam, muro, '#1e1e4a', z=.003, alto=.012, lava=.30, luz=(-.35, .65, .62))
    # the battlement
    M = Massa(); Q = M.raiz
    for j, y in enumerate((.33, .19, .05, -.09, -.23)):
        for i in range(-4, 5): x = i * .42 + (.21 if j % 2 else 0) + g.normal(0, .01); Q.grupo(.010, (14, 14, 14), 3); Q.caixa((x, y, .05 + g.normal(0, .012)), (.203, .064, .30), q=.018, tag='pedra')
    for x in (-1.10, .98): Q.grupo(.010, (14, 14, 14), 3); Q.caixa((x, .53, .05), (.22, .14, .28), q=.02, tag='pedra'); Q.caixa((x, .70, .05), (.25, .04, .31), q=.02, tag='pedra')
    # the ladders and the Gauls that came up in the dark
    for x, t in ((.62, -.16), (-.66, .13)):
        Q.grupo(); d = un((t, 1, -.35)); a = v3(x, -.5, .95); [Q.cap(a + v3(s * .15, 0, 0), a + v3(s * .15, 0, 0) + d * 1.12, .026, .024, tag='madeira') for s in (-1, 1)]
        [Q.cap(a + v3(-.17, 0, 0) + d * (.16 + .19 * i), a + v3(.17, 0, 0) + d * (.16 + .19 * i), .018, tag='madeira') for i in range(6)]
    for x, y, z, yaw, s in ((.52, .06, .98, -2.6, 3), (-.55, -.02, .98, 2.75, 5)):
        G = Gente(Q, (x, y - .62, z), (0, 1, -.12), (sin(yaw), 0, cos(yaw)), maoE=(x - .16, y + .10, z - .22), maoD=(x + .16, y + .02, z - .20), cabeca=gira(-.9 if x > 0 else .9, -.35), forte=1.05)
        veste(G, 'manto2', s, saia=False, manga=.4); Q.grupo(); G.bracos(); Q.grupo(); rosto(G.C, bravo=-.8, boca=.45, abre=1.3, olha=(-.2, .5)); cabelo(G.C, 'longo', s); barba(G.C, .05, s, n=60)
        H = _casco(G.C, 'bronze', corte=.030); [H.curva([(q * .085, .075, -.01), (q * .130, .120, -.01), (q * .150, .185, -.01), (q * .125, .240, -.01)], [.018, .016, .011, .003], tag='chifre') for q in (-1, 1)]
        [mao(Q.em(), G.m[l], (0, 1, -.1), eixo=(1, 0, 0), lado=1 if l == 'E' else -1) for l in 'ED']
    borrao(F, M, cam, dict(muro, manto2=Pedra('#4c7c84', '#22244a')), '#1a1a40', z=.004, alto=.016, luz=(-.35, .65, .62), escuro=.26)
    # the great one
    M = Massa(); Q = M.raiz
    def asas(q):
        asa3(q, (.06, .42, -.10), (.02, .66, -.26), (.22, .92, -.38), (.34, 1.20, -.50), (-.6, .1, -.2), (.1, .9, -.4), (.55, 1, -.2), (.20, .40, .46), (-.1, -.2, 1), nr=20)
        asa3(q, (.06, .42, .10), (-.16, .62, .26), (-.18, .92, .36), (-.42, 1.18, .44), (-1, -.35, .3), (-1, .22, .3), (-.75, .9, .2), (.26, .46, .52), (.25, -.15, 1), nr=22)
    ganso(Q.em((-.08, .42, .10), _ry(-.42), 1.08), pesc=((.22, .42, .02), (.33, .55, .03), (.33, .72, .03), (.44, .85, .05)), bico=(1, .34, .30), asas=asas, seed=2, incl=.42, grita=1.5)
    borrao(F, M, cam, muro, '#24245a', z=.008, alto=.026, luz=(-.42, .60, .66), contra=((.7, .5, -.2), '#ffe9b8', .30), escuro=.36, fina=.30); return pronta(F)


# ------------------------------ Romulus ------------------------------
def abutre(Q, p, e, bate, vira=0., seed=1):
    """A vulture on the wing: broad wings, fingered ends."""
    B = Q.em(p, _rz(vira), e); B.grupo(); B.cap((-.0, 0, 0), (.0, -.20, 0), .07, .035, .04, 'ave'); B.cap((0, .02, 0), (.03, .13, .03), .040, .026, .03, 'ave2')
    B.cap((.03, .13, .03), (.05, .17, .05), .016, .006, .01, 'ave2'); [B.cap((0, -.18, 0), (x, -.34, 0), .025, .030, .01, 'ave', (0, 0, 1), .3) for x in (-.05, 0, .05)]
    for s in (-1, 1):
        a = [v3(0, .02, 0), v3(s * .25, .10 + bate * .5, 0), v3(s * .55, .05 + bate, .0)]; B.fio(curva3(a, 4), [.05, .035, .02], .02, 'ave', (0, 0, 1), .5); L = curva3(a, 6)
        for i in range(11): u = (i + .5) / 11; q = ao_longo(L, u); d = un((s * (-.15 + 1.1 * u ** 3), -1 + 1.0 * u ** 4 + bate * u, 0)); B.cap(q, q + d * (.24 + .08 * u), .030, .017, .004, 'ave', (0, 0, 1), .25)


def romulo():
    F = folha_nova('#3a0c1e', '#a85a38', 41, '#701c2c', (.40, .47, .27, '#f0a850')); cam = Camera((.55, 2.15, 9.2), (.36, 1.20, 0), 17.2); g = np.random.default_rng(9); halo(F, .40, .50, .13, '#ffe0a0', .75, 1.5)
    nuvens(F, [(.62, .66, .40, .040), (.12, .62, .26, .030), (.40, .70, .30, .026)], '#f0b088', '#70202c', 5, z=.001, k=.55)
    M = Massa(); Q = M.raiz; Q.grupo(.05, (2, 5, 2), 3)
    for x, y, w, h in ((-3, .5, 2.2, .75), (.4, .35, 2.0, .60), (3.2, .55, 2.0, .9), (1.6, .5, 1.2, .66)): Q.elip((x, y - .6, -9), (w, h, .6), k=.1, tag='longe')
    borrao(F, M, cam, {'*': Pedra('#c87c58')}, '#7a2c30', z=.001, alto=.005, lava=.35)
    M = Massa(); Q = M.raiz; V12 = [(-.95, 2.28), (-.52, 2.50), (-.10, 2.30), (.30, 2.52), (.66, 2.28), (1.02, 2.50), (.46, 2.10), (.86, 2.04), (1.14, 2.22), (.16, 2.14), (-.62, 2.12), (.98, 1.84)]
    for i, (x, y) in enumerate(V12): abutre(Q, cam.raio(.4 + x * .335, .45 + (y - 1.25) * .335, 8.0), .19 + .05 * (i % 3), .10 + .16 * ((i * 7) % 5) / 4 - .06, g.normal(0, .25), i)
    borrao(F, M, cam, dict(ave=Pedra('#e2b48c', '#4a1420'), ave2=Pedra('#fff0d8')) | {'*': Pedra('#e2b48c')}, '#4a1420', z=.004, alto=.008, escuro=.3)
    # the earth, and the furrow that opens behind him
    M = Massa(); Q = M.raiz; Q.grupo(.05, (4, 4, 4), 4); Q.caixa((0, -.10, -2), (6, .10, 6), q=.02, tag='terra'); T = _ry(-.80); q = Q.em((-.12, 0, -.35), T); w = lambda x, z=0.: (x, .02, z)
    q.grupo(.03, (9, 9, 9), 3); q.cap((-5, .02, 0), (.62, .02, 0), .10, .10, .03, tira=False, tag='sulco')
    for i in range(60): x = -4.6 + 5.2 * i / 60; s = g.choice((-1, 1)); q.elip((x, .06 + g.uniform(0, .05), s * g.uniform(.13, .25)), g.uniform(.05, .11, 3), gira(*g.uniform(0, 3, 3)), .03, 'sulco')
    borrao(F, M, cam, dict(terra=Pedra('#8a4430', '#4a1a20'), sulco=Pedra('#d08848', '#4a1a1c')), '#6a2424', z=.002, alto=.010, luz=(-.35, .45, .5), escuro=.22)
    M = Massa(); Q = M.raiz; q = Q.em((-.12, 0, -.35), T)
    for z, s, y in ((.33, 1, .30), (-.33, 2, .10)): boi(q.em((1.42, 0, z), None, .76), cab=(1.00, 1.20, .02 * z), olha=gira(pi / 2 - .45 * (z > 0), y, .05 * np.sign(z)), seed=s, cauda=False)
    q.grupo(); q.curva([(1.92, 1.10, -.60), (1.92, 1.15, -.33), (1.92, 1.09, 0), (1.92, 1.15, .33), (1.92, 1.10, .60)], [.024, .036, .040, .036, .024], tag='madeira')
    q.curva([(1.95, 1.08, 0), (1.3, .66, 0), (.75, .32, 0)], [.034, .038, .045], tag='madeira'); q.curva([(.92, .36, 0), (.60, .10, 0), (.30, .06, 0)], [.055, .060, .05], tag='madeira')
    q.cap((.62, .05, 0), (.84, -.02, 0), .055, .010, .01, 'bronze', (0, 1, 0), .5); q.curva([(.42, .10, 0), (.16, .50, 0), (-.06, .92, 0), (-.14, .98, 0)], [.040, .034, .028, .024], tag='madeira')
    q.cap((-.14, .98, -.16), (-.14, .98, .16), .021, tag='madeira')
    [q.anel((1.92, 1.13, z), .050, .011, _ry(pi / 2), tag='ouro') for z in (-.33, .33)]
    f = q.d((1, 0, 0)); lado = q.d((0, 0, 1)); hx = q.p((-.66, 0, 0)); e = 1.20; W = Q.em(hx, None, e); loc = lambda p: (q.p(p) - hx) / e
    G = Gente(W, (0, .88, 0), f * .42 + v3(0, 1, 0), f + v3(.0, 0, .30), maoE=loc((-.16, .98, -.125)), maoD=loc((-.16, .98, .125)), peE=f * .34 - lado * .10 + v3(0, .09, 0), peD=-f * .46 + lado * .10 + v3(0, .14, 0),
            cabeca=gira(.62, -.22, -.10), cotE=(.8, -1, -.5), cotD=(-.8, -1, -.5), forte=1.12)
    # (what he wears: the short tunic, the cloak thrown back from the shoulder)
    veste(G, 'tunica', 3, ate=.42, manga=.42); W.grupo(); G.bracos(); G.pernas(); G.pes(dirE=f, dirD=f + v3(0, -.35, 0), cano=5, sola='sola'); W.grupo(); rosto(G.C, bravo=.2, olha=(.3, .5), nariz=.3, queixo=.8)
    cabelo(G.C, 'curto', 6); barba(G.C, .032, 6, n=110, r=.0066); louro(G.C) if False else None
    [mao(W.em(), G.m[l], G.m[l] - G.c[l], eixo=lado * (-1 if l == 'E' else 1), lado=1 if l == 'E' else -1) for l in 'ED']; a, b = G.gola + G.x * .17, G.gola - G.x * .17; cos_ = -f
    W.grupo(); W.malha(capa(G, 1.7, 1.12, de=cos_ * .9 + v3(0, -.5, 0), vento=cos_ * 7 + v3(0, 1.5, 0), seed=4), .023 * e, 'manto', 'ouro', .018)
    W.grupo(); W.elip(b + G.z * .09, .028, k=.004, tag='ouro')
    V = Vista(M, cam)
    poe(F, V, pedras(boi=Pedra('#efe0c8', '#8c5a50'), focinho='#d8a08c', manto=Pedra('#b02440', '#4a1020'), olho_boi='#24140e', orelha_dentro='#d8a08c', cabelo='#6a3a1c', barba='#6a3a1c', chifre='#8a6a48'), (-.62, .52, .58), .006, .026,
            campo='#6a2424', contra=((-.7, .4, -.4), '#ffd890', .45), escuro=.30)
    return pronta(F)


# ------------------------------ Remus ------------------------------
def remo():
    F = folha_nova('#0a3c4c', '#2f8488', 51, '#17606c', (.56, .60, .28, '#62b8b4')); cam = Camera((-.3, .72, 7.6), (-.06, 1.12, 0), 17.4); g = np.random.default_rng(4)
    nuvens(F, [(.20, .50, .42, .05), (.62, .42, .44, .05), (.60, .80, .34, .040), (.26, .72, .24, .028)], '#c4e4dc', '#2c747c', 6, z=.001, k=.62)
    M = Massa(); Q = M.raiz; Q.grupo(.06, (2, 4, 2), 3); [Q.elip((x, y, -9), (w, h, .6), k=.1, tag='longe') for x, y, w, h in ((-2.6, .1, 1.8, .8), (.2, -.05, 1.7, .62), (2.6, .15, 1.7, .95))]
    borrao(F, M, cam, {'*': Pedra('#6cb0a0')}, '#2c7c80', z=.001, alto=.005, lava=.3)
    # the brother beyond, his back turned, the spade in his hand
    M = Massa(); Q = M.raiz; G = Gente(Q.em((.80, -.10, -1.7), None, 1.02), (0, .95, 0), (0, 1, .02), (-.25, 0, -1), maoE=(-.36, 1.02, -.10), maoD=(.34, 1.0, -.12), cabeca=gira(pi + .55, .10)); K = G.Q
    veste(G, 'tunica2', 5, ate=.44); K.grupo(); G.bracos(); G.pernas(); K.grupo(); rosto(G.C); cabelo(G.C, 'curto', 7)
    [mao(K.em(), G.m[l], G.m[l] - G.c[l], eixo=(0, 1, 0), lado=1 if l == 'E' else -1) for l in 'ED']; K.grupo(); K.cap(G.m['E'] + v3(0, .55, .02), G.m['E'] + v3(-.02, -.95, .02), .018, tag='madeira')
    K.grupo(); K.malha(capa(G, 1.35, 1.15, de=(.1, -1, .5), seed=7, vento=(-1.5, 0, 1)), .024, 'manto', 'ouro', .018)
    Q.grupo(.05, (4, 4, 4), 3); Q.caixa((0, -.30, -2.2), (5, .24, 1.8), tag='chao')
    borrao(F, M, cam, pedras(tunica2='#e8dcc0', manto=Pedra('#8a3440', '#2c5c68'), chao=Pedra('#8cb878', '#2c7468'), cabelo='#6a3a1c'), '#2c7c80', z=.003, alto=.011, lava=.24, luz=(.5, .6, .6))
    # the low new wall that crosses the sheet
    M = Massa(); Q = M.raiz; W = Q.em((0, 0, 0), _ry(.30))
    for j in range(5):
        x = -2.2 + g.uniform(0, .2)
        while x < 2.2:
            w = g.uniform(.13, .24); y = -.12 + j * .125
            if j < 4 or g.random() < .72: W.grupo(.014, (12, 12, 12), 3); W.caixa((x + w, y, g.normal(0, .015)), (w - .008, .058, .17), _rz(g.normal(0, .02)), .026, tag='pedra')
            x += 2 * w
    Q.grupo(); [folha3(Q, (g.uniform(-1.1, 1.1), -.18, g.uniform(.3, .6)), (g.normal(0, .4), 1, .1), g.uniform(.12, .30), .032, (0, .2, 1), 'folha', .5) for _ in range(60)]; Q.grupo(.03, (6, 6, 6), 3)
    Q.elip((0, -.36, .5), (2.4, .20, .7), tag='chao')
    # the leap
    G = Gente(Q, (-.02, 1.18, .12), (.42, 1, .06), (.75, 0, .75), maoE=(.60, 1.98, .24), maoD=(-.62, 1.52, .42), peE=(.62, .84, .42), peD=(-.86, .82, .02), joE=(.4, .9, 1), joD=(.1, -.6, .8), cabeca=gira(.30, .0, -.16), cotE=(.7, -.6, -.4),
            cotD=(-.6, -.8, -.6), forte=1.02, bacia=(.9, 0, .5))
    veste(G, 'tunica', 8, ate=.36, manga=.40, vento=(-9, 3, 0)); Q.grupo(); G.bracos(); G.pernas(); d = lambda l: un(np.cross(np.cross(un(G.p[l] - G.j[l]), (0, 0, 1)) * -1, (0, 0, 1)))
    G.pes(dirE=(.90, .30, .35), dirD=(-.10, -1, .15), cano=5, sola='sola')
    Q.grupo(); rosto(G.C, boca=.70, ri=1.5, gordo=.35, olha=(-.35, -.10), bravo=.0, abre=.70); cabelo(G.C, 'crespo', 9, testa=.46); mao(Q.em(), G.m['E'], G.m['E'] - G.c['E'], palma=(.3, 0, 1), lado=1, abre=.12)
    mao(Q.em(), G.m['D'], G.m['D'] - G.c['D'], palma=(0, -.5, 1), lado=-1, abre=.25)
    a, b = G.gola + G.x * .15, G.gola - G.x * .17; Q.grupo()
    Q.malha(capa(G, 1.55, 1.12, [a + G.z * .05 + G.y * .03, a - G.z * .05 + G.y * .04, G.gola - G.z * .09 + G.y * .02, b - G.z * .06 + G.y * .02, b + G.z * .06], de=(-1, .50, -.10), vento=(-13, 10.5, 1.5), seed=9, passos=70, nu=56, nv=48,
            onda=.17, abre=1.0, franze=.055, dobra=.10), .017, 'manto', 'ouro', .016)
    Q.grupo(); Q.elip(b + G.z * .08 + G.y * .0, .024, k=.003, tag='ouro')
    V = Vista(M, cam)
    poe(F, V, pedras(manto=Pedra('#e0702c', '#7c3428'), pedra=Pedra('#eadcc0', '#6a8c84'), chao=Pedra('#6ca468', '#1f6460'), folha=Pedra('#a4c870', '#2c7464'), cabelo='#5a3018'), (.50, .62, .60), .005, .026, campo='#1f6c74',
            contra=((-.8, .3, -.2), '#c8fff0', .28), escuro=.34)
    return pronta(F)


# ------------------------------ the arena ------------------------------
def multidao(Q, filas, seed=1, tags=('povo',), mao_=.45):
    """People on the tiers, on their feet. filas: [(points of a line, how many, size)]."""
    g = np.random.default_rng(seed)
    for L, n, e in filas:
        P = curva3(L, 8); Q.grupo()
        for i in range(n):
            p = ao_longo(P, (i + .5 + g.uniform(-.2, .2)) / n); t = tags[int(g.integers(len(tags)))]; h = e * g.uniform(.92, 1.08); q = p + v3(0, h * .62, 0)
            Q.elip(p + v3(0, h * .26, 0), (h * .13, h * .34, h * .11), k=h * .03, tag=t); Q.elip(p + v3(0, h * .50, 0), (h * .165, h * .075, h * .10), k=h * .06, tag=t)
            Q.elip(q + v3(0, h * .08, h * .01), (h * .078, h * .094, h * .080), k=h * .01, tag='rostos'); Q.elip(q + v3(0, h * .115, -h * .012), (h * .086, h * .078, h * .084), k=h * .004, tag='cabelos')
            for s in (-1, 1):
                if g.random() < mao_:
                    a = q + v3(s * h * .12, -h * .06, 0); c = a + v3(s * h * .12, h * .06 * g.uniform(.2, 1.6), h * .06); m = c + v3(s * h * g.uniform(-.06, .06), h * .20, h * .03)
                    Q.fio([a, c, m], [h * .042, h * .034, h * .026], h * .02, 'rostos')
                else: Q.cap(q + v3(s * h * .13, -h * .07, 0), q + v3(s * h * .10, -h * .28, h * .10), h * .040, h * .030, h * .02, t)


def gladiador():
    F = folha_nova('#3c0c18', '#4a2010', 61, '#6a3018', (.42, .50, .30, '#c07838')); cam = Camera((-.35, .62, 6.6), (.04, .90, 0), 17.6); g = np.random.default_rng(12)
    M = Massa(); Q = M.raiz                                                                                                       # (the awning, its ropes; the tiers full of people)
    for i in range(9):
        x = -2.6 + .65 * i; Q.grupo()
        panejado(Q.em(), [(x, 3.05, -6), (x + .65, 3.05, -6)], [(x * .8, 2.42 + .05 * (i % 2), -5.4), (x * .8 + .52, 2.42 + .05 * ((i + 1) % 2), -5.4)], 4, (.05, .06), [(.6, (0, -.10, 0))], ('toldo', 'toldo2')[i % 2], i, bainha='ouro')
    borrao(F, M, cam, dict(toldo=Pedra('#a02430'), toldo2=Pedra('#e8c48a'), ouro=Pedra('#e0a850')) | {'*': Pedra('#a02430')}, '#30101c', z=.001, alto=.006, lava=.66)
    M = Massa(); Q = M.raiz
    for j in range(5): y = .98 + j * .30; z = -4.4 - j * .42; Q.grupo(); Q.fio([(x, y - .02, z + .10 - (x * .30) ** 2 * -.5) for x in np.linspace(-2.6, 2.6, 13)], .055, .01, 'degrau')
    multidao(Q, [([(-2.6, .98 + j * .30, -4.0 - j * .42), (0, .98 + j * .30, -4.5 - j * .42), (2.6, .98 + j * .30, -4.0 - j * .42)], 19 + j * 2, .54) for j in range(5)], 3, ('povo', 'povo2', 'povo3'))
    Q.grupo(); Q.fio([(x, .72, -3.9 + (x * .3) ** 2 * .5) for x in np.linspace(-2.6, 2.6, 13)], .16, .01, 'parede', (0, 0, 1), .4); Q.fio([(x, .93, -3.75 + (x * .3) ** 2 * .5) for x in np.linspace(-2.6, 2.6, 13)], .035, .01, 'ouro')
    borrao(F, M, cam, dict(povo=Pedra('#e0b078'), povo2=Pedra('#f0d8a8'), povo3=Pedra('#b86848'), rostos=Pedra('#e8b88c'), cabelos=Pedra('#6a3420'), degrau=Pedra('#b87c48'), parede=Pedra('#8a2c28'),
            ouro=Pedra('#d8a048')) | {'*': Pedra('#c89058')}, '#421618', z=.002, alto=.007, lava=.74, luz=(.4, .7, .5), escuro=.2)
    # the sand, and he who gets up out of it
    M = Massa(); Q = M.raiz; Q.grupo(.035, (3, 6, 6), 4); Q.caixa((0, -.12, -1.2), (4, .12, 2.7), q=.02, tag='areia'); Q.elip((-.1, -.02, .3), (.9, .10, .5), k=.1, tag='areia')
    for i in range(40): Q.elip((g.uniform(-1.1, 1.1), .02, g.uniform(-.2, .9)), g.uniform(.012, .04, 3), k=.03, tag='areia')
    G = Gente(Q, (-.10, .60, .0), (-.10, 1, .26), (.30, 0, 1), maoE=(.56, 1.14, .30), maoD=(-.62, .74, .40), peE=(.17, .11, .52), peD=(-.30, .10, -.44), joE=(.3, .8, 1), joD=(-.35, -.2, 1), cabeca=gira(.22, -.10, -.05), cotE=(1, -.3, -.4),
            cotD=(-1, -.2, -.5), forte=1.20)
    veste(G, 'tunica', 5, ate=.40, manga=.30, cinto=None, folga=.010, arcos=2); R = np.stack([G.x, G.y, G.z], 1); Q.grupo()
    Q.fio([G.h + R @ v3(cos(a) * .168, .130, .010 + sin(a) * .130) for a in np.linspace(0, 2 * pi, 25)], .050, .004, 'couro', None)
    [Q.fio([G.h + R @ v3(cos(a) * .188, .130 + s * .048, .010 + sin(a) * .150) for a in np.linspace(0, 2 * pi, 25)], .009, .003, 'ouro') for s in (-1, 1)]
    [Q.elip(G.h + R @ v3(cos(a) * .200, .130, .010 + sin(a) * .162), .015, k=.002, tag='ouro') for a in np.linspace(.25, pi - .25, 8)]
    Q.grupo(); G.bracos(); G.pernas(); Q.grupo(); G.pes(dirE=(.35, 0, 1), dirD=(-.1, -.95, .4), cano=0, sola='sola')
    o, c, m = G.o['D'], G.c['D'], G.m['D']; Q.grupo()                                                                              # (the padded sleeve of the sword arm, its straps)
    for a, b, r0, r1, n in ((o * .6 + c * .4, c, .064, .054, 5), (c, m, .056, .038, 7)): d = un(b - a); [Q.anel(a + (b - a) * (i + .5) / n, (r0 + (r1 - r0) * i / n) * .80, .0190, mira(d), .006, 'manica') for i in range(n)]
    for a, b in ((c, m),): Q.fio([a + un(b - a) * .02 + G.z * .062, b + G.z * .046], .006, .003, 'couro')
    j, p = G.j['E'], G.p['E']; Q.grupo(); n = un(G.z + v3(0, .2, 0)); Q.cap(j + n * .022, p + n * .012 + v3(0, .02, 0), .060, .043, .03, 'bronze'); Q.elip(j + n * .034, (.058, .064, .046), k=.02, tag='bronze')
    Q.fio([j + n * .084 + v3(0, .03, 0), (j + p) / 2 + n * .080, p + n * .058 + v3(0, .03, 0)], .008, .004, 'ouro'); Q.anel(j - v3(0, .06, 0) + n * .02, .056, .0090, _rx(pi / 2), .003, 'ouro')
    Q.grupo()
    Q.fio(curva3([G.o['D'] * .75 + G.gola * .25 + G.z * .02 + G.y * .05, G.o['D'] * .6 + G.gola * .4 + G.z * .13 - G.y * .04, G.h + G.y * .36 + G.z * .185 + G.x * .02, G.h + G.y * .20 + G.z * .165 + G.x * .13], 6), .019, .003, 'couro', G.z, .45)
    Q.grupo(); rosto(G.C, olhos=True); murmilo(G.C, 'bronze', 'ouro', 'pluma')
    S = scutum(Q, (.70, .54, .36), gira(.30, .02, -.12), .36, .56, seed=2); mao(Q.em(), G.m['E'], un(G.m['E'] - G.c['E']), eixo=S.d((1, 0, 0)), lado=1, k=1.1)
    h = mao(Q.em(), m, m - c, eixo=(.10, .35, 1), lado=-1, k=1.05); d = un((-.35, -.55, .75)); d = un((.10, .35, 1)); d = v3(-.10, .30, .95); d = un(d)
    Q.grupo(); Q.cap(h - d * .10, h + d * .07, .017, tag='madeira'); Q.elip(h - d * .115, .030, k=.004, tag='ouro'); Q.elip(h + d * .075, (.052, .020, .024), mira(d) @ _rx(0), .004, 'ouro')
    Q.cap(h + d * .08, h + d * .44, .030, .028, .003, 'ferro', un(np.cross(d, (0, 1, .2))), .24); Q.cap(h + d * .44, h + d * .55, .028, .003, .003, 'ferro', un(np.cross(d, (0, 1, .2))), .24)
    petalas(Q, cam, 26, ('petala', 'petala2'), 5, (5.2, 6.2), .019, lambda x, y: y < .30 or hypot(x - .40, y - .55) > .22)
    V = Vista(M, cam)
    poe(F, V, pedras(areia=Pedra('#dca058', '#5c2c1c'), tunica=Pedra('#f6e8d0', '#b07a5c'), manica=Pedra('#d8b88c', '#7a4a30'), couro=Pedra('#6a2c1c'), escudo=Pedra('#1f5a68', '#143440'), petala=Pedra('#e0405a'), petala2=Pedra('#ffd8d0'),
            pele='#d8a078'), (-.50, .66, .56), .005, .027, campo='#6a3420', contra=((.8, .4, -.2), '#ffc870', .35), escuro=.30)
    return pronta(F)


# ------------------------------ the tortoise ------------------------------
def legionario():
    F = folha_nova('#16303a', '#0c1a20', 71, '#24505a', (.40, .80, .34, '#6fa0a0')); cam = Camera((.25, 2.30, 5.2), (.02, 1.30, 0), 18.2); g = np.random.default_rng(2)
    M = Massa(); Q = M.raiz                                                                                                       # (the roof of shields going back, spears beyond it)
    for i in range(15): x = -1.5 + .22 * i + g.normal(0, .04); lanca(Q, (x, .8, -5.4), (x + g.normal(0, .05), 1.95 + g.uniform(-.2, .2), -5.4), .016)
    borrao(F, M, cam, {'*': Pedra('#a8c4c0')}, '#24505a', z=.0008, alto=.005, lava=.45, sombras=False)
    M = Massa(); Q = M.raiz
    for j in (4, 3, 2, 1):
        for i in range(-3, 4): x = i * .80 + (.40 if j % 2 else 0); scutum(Q, (x + g.normal(0, .02), 1.76 + .085 * j + g.normal(0, .012), -.66 * j - .30), gira(g.normal(0, .05), -1.12 + g.normal(0, .05), g.normal(0, .035)), .385, .52, seed=j * 7 + i)
    borrao(F, M, cam, pedras(escudo=Pedra('#b02c20', '#3c161c')), '#16303a', z=.002, alto=.015, luz=(-.35, .75, .55), lava=.08, escuro=.22, nevoa=(5.6, 8.2, '#1c3c48', .60))
    M = Massa(); Q = M.raiz                                                                                                       # (the roof's edge, the wall, and one face in the dark between)
    Q.grupo(); Q.caixa((0, 1.3, -.55), (2, .7, .1), tag='escuro-')
    for i in (-1, 0, 1): scutum(Q, (i * .80 + .02, 1.745 + .03 * (i == 0), .02 + .03 * abs(i)), gira(.03 * i, -.98, .035 * i), .390, .52, seed=20 + i)
    for i in (-1, 0, 1): scutum(Q, (i * .795 - .02, .80 + (.0 if i else -.13), .50 - .02 * abs(i)), gira(-.07 * i, -.04, -.03 * i), .392, .56, seed=30 + i)
    C = Q.em((.02, 1.375, .16), gira(.16, .02, .03), 1.46); C.grupo(); rosto(C, bravo=1.15, velho=.55, olha=(-.30, -.02), queixo=1.0, nariz=.55, gordo=.1, abre=.88, ri=-.4, pescoco=False); galea(C, 'ferro', 'ouro'); C.grupo()
    C.fio([(sin(t) * .085, -.145 - .012 * cos(t), .0 + cos(t) * .085) for t in np.linspace(-2, 2, 15)], [.026, .034, .036, .034, .026], .02, 'lenco')
    C.fio([(sin(t) * .100, -.175 - .012 * cos(t), .0 + cos(t) * .098) for t in np.linspace(-2, 2, 15)], .030, .02, 'lenco')
    for a, d in (((.34, 1.02, .55), (.50, .62, .62)), ((-.52, 1.86, .12), (-.35, .86, .40)), ((.62, 1.92, -.20), (.25, .90, .36))):   # (the arrows that came to nothing)
        a, d = v3(a), un(d); Q.grupo(); Q.cap(a, a + d * .56, .0110, tag='madeira'); u, w = un(np.cross(d, (0, 0, 1))), un(np.cross(d, np.cross(d, (0, 0, 1))))
        for t in (0, 2.1, 4.2): o = u * cos(t) + w * sin(t); Q.fio([a + d * .40 + o * .010, a + d * .44 + o * .030, a + d * .54 + o * .032], [.006, .020, .012], .003, 'pena', np.cross(d, o), .25)
    V = Vista(M, cam)
    poe(F, V, pedras(escudo=Pedra('#c0301f', '#5a1a1c'), escuro_=Pedra('#1c1418', '#140e14'), lenco=Pedra('#8a6a34', '#2c1c18'), pena='#fbf0dc', cabelo='#4a2c18', pele='#fbdcb4'), (-.66, .46, .56), .006, .027, campo='#1a2c34',
            contra=((.8, .3, 0), '#7fc4cc', .34), escuro=.24)
    return pronta(F)


# ------------------------------ the guard ------------------------------
def guarda(Q, p, yaw, seed=1, e=1., olha=(0, 0)):
    """A praetorian at his post: the muscled cuirass, the cloak from the shoulders, the oval shield, the spear."""
    K = Q.em(p, _ry(yaw), e); G = Gente(K, (0, .95, 0), (0, 1, 0), (0, 0, 1), maoE=(.33, .92, .20), maoD=(-.40, 1.34, .24), peE=(.13, .09, .04), peD=(-.13, .09, .0), cotE=(1, -1, -.3), cotD=(-1, -1, -.1), forte=1.10); a = G.gola
    K.grupo(); K.malha(capa(G, 1.9, 1.28, de=(0, -1, -.35), seed=seed), .025 * e, 'manto', 'ouro', .018 * e)
    veste(G, 'tunica', seed, ate=.50, tronco=False, folga=.002, abre=.5, pregas=True); couraca(G); K.grupo(); G.bracos(); G.pernas(); G.pes(cano=6, sola='sola'); K.grupo()
    rosto(G.C, bravo=.35, queixo=.6, olha=olha, abre=.82); galea(G.C, 'couraca', 'ouro', 'plumas')
    K.grupo(); [K.fio([a + G.x * s * .19 + (0, -.02, .02), a + G.x * s * .13 + (0, -.05, .13), a + G.x * s * .02 + (0, -.10, .155)], [.040, .034, .020], .02, 'manto', (0, .3, 1), .6) for s in (-1, 1)]
    K.elip(a + (0, -.105, .175), (.030, .030, .012), k=.004, tag='ouro')
    h = mao(K.em(), G.m['D'], G.m['D'] - G.c['D'], eixo=(0, 1, 0), lado=-1); lanca(K, (h[0], .02, h[2]), (h[0], 2.16, h[2]), .015) if False else lanca(K, K.dentro(h) * (1, 0, 1) + (0, .02, 0), K.dentro(h) * (1, 0, 1) + (0, 2.12, 0), .014)
    S = K.em((.36, .60, .28), gira(.22, .0, -.03)); S.grupo(); S.elip((0, 0, -.02), (.255, .47, .075), k=.004, tag='escudo'); S.elip((0, 0, -.075), (.30, .54, .072), k=.004, tira=True)
    t = np.linspace(0, 2 * pi, 41); S.fio([(cos(x) * .252, sin(x) * .465, -.012) for x in t], .0145, .003, 'ouro'); S.fio([(cos(x) * .205, sin(x) * .38, .022) for x in t], .0050, .003, 'ouro')
    S.elip((0, 0, .055), (.070, .070, .045), k=.01, tag='ouro')
    for sy in (-1, 1):   # (its device: a moon, a star, the wings)
        S.anel((0, sy * .20, .048), .042, .0095, _rx(sy * .16), .002, 'ouro'); S.elip((0, sy * .20, .050), .014, k=.002, tag='ouro')
        for sx in (-1, 1): [pena3(S, (sx * (.050 + .012 * i), sy * (.060 + .012 * i), .066 - .003 * i), (sx * (1 - .16 * i), sy * (.35 + .28 * i), -.13), .125 - .008 * i, .017, (0, 0, 1), 'ouro', seg=2) for i in range(5)]
    return G


def pretoriano():
    F = folha_nova('#1c0e2a', '#120918', 81, '#2a1638', (.40, .50, .30, '#4a2858')); cam = Camera((.0, 1.15, 7.2), (.04, 1.40, 0), 16.4); g = np.random.default_rng(6)
    M = Massa(); Q = M.raiz                                                                                                       # (the door of bronze: its leaves, studs, lions' rings; a line of lamplight between)
    for s in (-1, 1):
        Q.grupo(); Q.caixa((s * .535, 1.3, -1.6), (.52, 1.75, .06), q=.01, tag='porta')
        for j, (y, h) in enumerate(((.10, .34), (.98, .46), (1.98, .46), (2.72, .22))):
            Q.caixa((s * .535, y, -1.54), (.40, h, .05), q=.02, tag='porta', tira=True, k=.01); Q.grupo(); Q.caixa((s * .535, y, -1.56), (.34, h - .06, .035), q=.02, tag='porta'); Q.grupo()
            for x, d in ((-.45, 0), (.45, 0), (-.225, 1), (.225, 1), (0, 1)): Q.elip((s * .535 + x, y + h + .058, -1.52), .030, k=.004, tag='cravo')
        Q.grupo(); c = v3(s * .42, 1.02, -1.48); Q.elip(c, (.105, .115, .06), k=.02, tag='cravo')
        [Q.elip(c + v3(cos(a) * .115, sin(a) * .125, 0), (.040, .040, .035), k=.012, tag='cravo') for a in np.linspace(0, 2 * pi, 13)[:-1]]; Q.elip(c + v3(0, -.02, .06), (.040, .034, .04), k=.02, tag='cravo')
        [Q.elip(c + v3(q * .040, .035, .058), (.018, .012, .012), k=.006, tag='porta', tira=True) for q in (-1, 1)]; Q.anel(c + v3(0, -.12, .07), .090, .014, None, .004, 'cravo')
        Q.grupo(); Q.caixa((s * 1.22, 1.4, -1.55), (.15, 1.9, .10), q=.02, tag='marmore'); Q.caixa((s * 1.17, 1.4, -1.44), (.035, 1.9, .03), q=.01, tag='marmore')
    borrao(F, M, cam, dict(porta=Pedra('#4c2c38', '#170b20'), cravo=Pedra('#b87c44', '#2c142c'), marmore=Pedra('#7c6494', '#2a1638')) | {'*': Pedra('#a890b8')}, '#2a1638', z=.001, alto=.011, luz=(-.5, .55, .55), escuro=.22, lava=.12)
    X, Y = grade(F); q = np.exp(-(np.abs(X - .40) / .0035) ** 2)[..., None] * .9; F.c += (lin(hexa('#ffc860')) - F.c) * q; halo(F, .40, .45, .10, '#c07848', .35)
    M = Massa(); Q = M.raiz; guarda(Q, (-.86, .0, -.95), .22, 3, .98); guarda(Q, (.80, .0, -.95), -.18, 4, .98); Q.grupo(.01, (3, 3, 3)); Q.caixa((0, -.10, -.6), (3, .10, 1.1), tag='marmore')
    cores = pedras(manto=Pedra('#5c2a86', '#26123c'), escudo=Pedra('#4a1c60', '#1e0e2c'), tunica=Pedra('#efe4e4', '#7a5c8c'), couro=Pedra('#f0dcc0', '#7a5878'), pluma=Pedra('#fffcf6', '#d4c4dc'), marmore=Pedra('#6c5488', '#26163a'),
            pele='#ecc8a4', couraca=Pedra('#c88c3c', metal=1, asp=.34))
    borrao(F, M, cam, cores, '#24122f', z=.003, alto=.013, luz=(-.5, .55, .60), lava=.42, escuro=.22)
    M = Massa(); Q = M.raiz; guarda(Q, (-.03, .0, .30), .0, 1, 1.10, (0, 0)); Q.grupo(.01, (3, 3, 3)); Q.caixa((0, -.13, .5), (3, .12, .9), q=.02, tag='marmore')
    borrao(F, M, cam, cores, '#2a1638', z=.006, alto=.027, luz=(-.50, .58, .62), contra=((.8, .4, -.1), '#a07ae0', .35), escuro=.20); return pronta(F)


# ------------------------------ the triumph ------------------------------
def triunfo():
    F = folha_nova('#3a1450', '#4c1a3c', 91, '#6c2c64', (.40, .60, .26, '#e8a870')); cam = Camera((.15, 1.72, 9.6), (.0, 1.93, 0), 15.4); g = np.random.default_rng(7); halo(F, .40, .60, .16, '#ffe2a8', .7, 1.6)
    M = Massa(); Q = M.raiz                                                                                                       # (the arch, its coffers, its victories told small)
    Q.grupo(); Q.caixa((0, 2.0, -2.4), (2.6, 2.6, .5), q=.02, tag='arco'); Q.caixa((0, 1.2, -2.4), (1.02, 1.35, 1.), q=.0, k=.002, tira=True); Q.cil((0, 2.55, -2.4), 1.02, 1., _rx(pi / 2), .0, .002, tira=True)
    A = [(cos(a) * 1.10, 2.55 + sin(a) * 1.10, -1.88) for a in np.linspace(0, pi, 25)]
    for r in (1.08, 1.20): Q.grupo(); Q.fio([(cos(a) * r, 2.55 + sin(a) * r, -1.86) for a in np.linspace(0, pi, 25)], .030, .004, 'ouro' if r > 1.1 else 'arco')
    Q.grupo(); Q.caixa((0, 3.70, -1.82), (.12, .17, .10), q=.03, tag='arco'); [Q.caixa((s * 1.34, 2.50, -1.85), (.34, .05, .10), q=.01, tag='arco') for s in (-1, 1)]
    borrao(F, M, cam, dict(arco=Pedra('#8a5a80', '#2c1038'), ouro=Pedra('#c8904c')) | {'*': Pedra('#8a5a80')}, '#2e0f3c', z=.001, alto=.012, luz=(-.5, .6, .55), lava=.25, escuro=.22)
    M = Massa(); Q = M.raiz; multidao(Q, [([(s * 1.05, .75 + j * .24, -1.2 - j * .4), (s * 2.0, .75 + j * .24, -.9 - j * .4)], 6, .72) for s in (-1, 1) for j in range(3)], 8, ('povo', 'povo2'), .75)
    for i in range(10): s = 1 if i % 2 else -1; x = s * g.uniform(.95, 1.6); ramada(Q, [(x, 1.4, -.8), (x + g.normal(0, .06), 1.8, -.8), (x + g.normal(0, .14), 2.2, -.8)], [.014, .010, .004], 'palma', 'palma', 14, .15, .04, i)
    borrao(F, M, cam, dict(povo=Pedra('#d89a88'), povo2=Pedra('#eccab0'), rostos=Pedra('#e8b898'), cabelos=Pedra('#5a2838'), palma=Pedra('#90944c')) | {'*': Pedra('#d89a88')}, '#3a1444', z=.003, alto=.010, lava=.40, escuro=.25)
    # she who stands behind him in the car, winged: her two hands hold the wreath in the light over his head
    e = 1.42; base = v3(-.10, .34, -.55); cr = base + v3(.0, 1.875, .05) * e
    cores = pedras(purpura=Pedra('#5a1c80', '#2a0e3c', .62), toga=Pedra('#7a30a0', '#30103f', .62), veu=Pedra('#fbf0e0', '#a07a94'), pena=Pedra('#e4ccd4', '#7a5080'), pena2=Pedra('#f4e4e0', '#8a5c86'), pena3=Pedra('#fdf3ea', '#a07898'),
            pluma=Pedra('#fff8ec', '#a888a0'), marfim='#f8ecd0', louro=Pedra('#9ab458', '#4a4438'), carro=Pedra('#a02638', '#3c1030'), cabelo='#8a6a50', cabelo2='#b8803c')
    M = Massa(); Q = M.raiz; B = Q.em((.46, .93, -1.10), None, 1.26); loc = lambda p: B.dentro(p)
    H = Gente(B, (0, .95, 0), (-.16, 1, .12), (-.32, 0, 1), maoE=loc(cr + (.23, .0, -.06)), maoD=loc(cr + (-.21, -.02, .02)), cabeca=gira(-.42, .30, .16), cotE=(1, -.5, .2), cotD=(-1, .3, .3), forte=.86)
    for s, L in ((-1, [(-.10, 1.36, -.12), (-.46, 1.62, -.22), (-.78, 1.52, -.22), (-1.12, 1.84, -.20)]), (1, [(.10, 1.36, -.12), (.30, 1.62, -.22), (.42, 1.66, -.22), (.66, 2.05, -.20)])):
        asa3(B, *L, (s * .20, -1, 0), (s * .50, -1, 0), (s * 1, -.10 + .2 * (s > 0), 0), (.36, .54, .58), (0, 0, 1), nr=20)
    veste(H, 'veu', 6, ate=.6, manga=.45); B.grupo(); H.bracos(); B.grupo(); rosto(H.C, olha=(-.2, -.5), queixo=-.6, nariz=-.3, abre=.8, ri=.5); cabelo(H.C, 'longo', 8, tag='cabelo2'); H.C.grupo()
    H.C.fio([(sin(a) * .088, .070, -.014 + cos(a) * .112) for a in np.linspace(-pi, pi, 25)], .0075, .003, 'ouro')
    borrao(F, M, cam, cores, '#3c1644', z=.004, alto=.018, luz=(-.5, .62, .60), escuro=.28, lava=.08)
    # the victor, his face to the people
    M = Massa(); Q = M.raiz; K = Q.em(base, None, e); G = Gente(K, (0, .95, 0), (0, 1, 0), (0, 0, 1), maoE=(.42, 1.26, .30), maoD=(-.37, 1.10, .34), cabeca=gira(.12, -.04), cotE=(1, -1, 0), cotD=(-1, -1, .1), forte=1.08)
    veste(G, 'purpura', 3, ate=.7, manga=.62, cinto=None)
    feixe(K, [(.20, 1.42, -.06), (.17, 1.44, .10), (.06, 1.24, .175), (-.12, 1.02, .175), (-.22, .92, .06)], [(.6, .4, .3), (.9, .1, .1), (.7, .6, 0), (.5, .8, 0), (.3, 1, 0)], [.13, .17, .22, .22, .14], 7, .015, 'toga', 2, barra='ouro',
            frente=(0, 0, 1))
    feixe(K, [(.24, 1.40, .02), (.30, 1.18, .12), (.34, .95, .20), (.36, .62, .20)], (.8, 0, .4), [.12, .18, .24, .30], 7, .018, 'toga', 4, barra='ouro', frente=(.2, 0, 1))
    K.grupo(); G.bracos(); K.grupo(); rosto(G.C, gordo=.45, queixo=.7, nariz=.6, ri=1.1, olha=(0, .1), abre=.9); cabelo(G.C, 'curto', 5); louro(G.C, folha=.036, n=12)
    h = mao(K.em(), G.m['E'], G.m['E'] - G.c['E'], eixo=(.1, 1, .1), lado=1); h = K.dentro(h); K.grupo(); K.cap(h - (.03, .16, .01), h + (.03, .16, .02), .013, tag='marfim'); p = h + v3(.035, .19, .025)
    K.elip(p, .030, k=.006, tag='ouro'); [pena3(K, p + (s * .01, .03, 0), (s * 1, .55 + .2 * i, 0), .085 - .012 * i, .020, (0, 0, 1), 'ouro', seg=2) for s in (-1, 1) for i in range(3)]
    K.elip(p + (0, .055, .01), (.018, .026, .018), k=.01, tag='ouro')
    h = mao(K.em(), G.m['D'], G.m['D'] - G.c['D'], eixo=(-.25, 1, .15), lado=-1); h = K.dentro(h); ramada(K, [h - (0, .10, 0), h + (-.05, .14, .03), h + (-.10, .30, .05)], [.009, .007, .003], 'louro', 'louro', 14, .085, .030, 3)
    Q.grupo(); t = np.linspace(0, 2 * pi, 27); an = lambda a: cr + v3(cos(a) * .20, .045 * sin(a), sin(a) * .13)
    [folha3(Q, an(a), (-sin(a) + .5 * cos(a) * s, .34 * s, cos(a) * .9), .120, .055, (cos(a) * .4, .4, 1), 'ouro', .2) for a in t for s in (-1, 1)]; Q.fio([an(a) for a in t], .012, .002, 'ouro')
    B = Q.em((.46, .93, -1.10), None, 1.26); [mao(B.em(), H.m[l], H.m[l] - H.c[l], eixo=(0, .2, 1), lado=1 if l == 'E' else -1, k=.95) for l in 'ED']
    # (the car's round front)
    c = base + (.0, .62 * e, .10); Q.grupo(); Q.cil(c, .62, .34, None, .02, tag='carro', r1=.66); Q.cil(c + (0, .08, -.03), .57, .38, None, .01, tag='carro', tira=True)
    Q.caixa(c + (0, 0, -.6), (.8, .5, .45), tag='carro', tira=True)
    [Q.fio([(c[0] + sin(a) * r, y + c[1], c[2] + cos(a) * r) for a in np.linspace(-1.55, 1.55, 21)], .026, .004, 'ouro') for y, r in ((.34, .665), (-.30, .625))]; D = Q.em(c + (0, .14, .60))
    D.anel((0, 0, .05), .085, .013, None, .002, 'ouro')
    [pena3(D, (s * .09, .02 - .012 * i, .05), (s * 1, .75 - .26 * i, -.12 - .05 * i), .26 - .02 * i, .030, (s * .15, 0, 1), 'ouro', seg=3) for s in (-1, 1) for i in range(6)]
    D.elip((0, 0, .055), (.034, .040, .026), k=.004, tag='ouro')
    borrao(F, M, cam, cores, '#3c1644', z=.008, alto=.024, luz=(-.5, .62, .60), contra=((.7, .5, -.3), '#ffd890', .30), escuro=.26)
    # the four white horses, coming at the eye
    M = Massa(); Q = M.raiz
    for x, z, yaw, s, er, cb in ((-.80, .0, -1.90, 1, 1, gira(pi / 2 + .55, .60)), (.84, .0, -1.24, 2, -1, gira(pi / 2 - .60, .55)), (-.36, .55, -1.76, 3, -1, gira(pi / 2 - .42, .80)), (.36, .55, -1.38, 4, 1, gira(pi / 2 + .46, .72))):
        corcel(Q.em((x, -.02 + .10 * (abs(x) > .5), z), _ry(yaw), .88), cb, er, s, lado=1 if x < 0 else -1, cauda=False, boca=.6 * (s == 2))
    pp = dict(petala='#f0506c', petala2='#ffe0d8'); V = Vista(M, cam)
    poe(F, V, pedras(cavalo=Pedra('#fdf4e6', '#a88898'), focinho=Pedra('#d8b0a8', '#8a6478'), crina=Pedra('#fffaf0', '#b89cac'), orelha_dentro='#d8a8a0', olho_boi='#1c1010'), (-.5, .62, .60), .012, .024, campo='#4a1c50',
            contra=((.7, .5, -.3), '#ffd890', .30), escuro=.24)
    M = Massa(); petalas(M.raiz, cam, 34, ('petala', 'petala2', 'ouro'), 6, (7.4, 9.), .020, lambda x, y: hypot((x - .42) / 1.25, y - .66) > .17)
    borrao(F, M, cam, pedras(**pp), '#4a1c50', z=.020, alto=.006, sombras=False); return pronta(F, alisa=.55)


# ------------------------------ the Ides ------------------------------
def raiada(F, V, cols, zc, r, luz, *nomes, escuro=.30, cor='#c4dcff', mole=.05):
    """The long shadows of a row of round columns, laid over what V saw of `nomes`; between them, the moon (cor)."""
    P = V.mundo(); l = v3(luz); x = P[..., 0] + l[0] / l[2] * (zc - P[..., 2]); d = np.min([np.abs(x - c) for c in cols], 0) - r; s = np.clip(d / mole + .5, 0, 1)
    s = (s * s * (3 - 2 * s))[..., None] * (V.e(*nomes) & V.ok)[..., None]; k = (V.e(*nomes) & V.ok)[..., None]
    F.c[...] = np.where(k, F.c * (escuro + (1 - escuro) * s) * (1 + .30 * s * (cor is not None)) + (lin(hexa(cor)) * .10 * s if cor else 0), F.c); return F


def idos():
    F = folha_nova('#0f1c38', '#0c1526', 101, '#152a4c', (.50, .74, .22, '#34558c')); cam = Camera((-.42, 2.55, 6.4), (.04, 1.05, -.75), 22.); lua(F, .505, .742, .098, brilho='#7ea4d8', claro=.55)
    nuvens(F, [(.40, .705, .34, .026), (.68, .790, .30, .022)], '#6c88b4', '#1c3050', 3, z=.004, k=.6)
    luz = (.10, .33, -.60); M = Massa(); O = Massa(); n = 7; alt = .17; fun = .38; z0 = .80                                               # (the steps go up and away; the moon stands behind the columns)
    for q in (M.raiz, O.raiz):
        for i in range(n): q.grupo(.004 if q is M.raiz else 0, (5, 9, 9), 3); y = (i + 1) * alt; q.caixa((0, y - alt / 2 - .3, z0 - fun * i - 3), (4, alt / 2 + .3, 3), q=.012, tag='degrau')
    top = n * alt; zc = z0 - fun * n - .30
    cols = (-1.90, -1.12, -.36, .92, 1.68, 2.44); [coluna(M.raiz, (x, top, zc), 3.4, .150, 16, 'coluna') for x in cols]
    V = Vista(M, cam)
    poe(F, V, dict(degrau=Pedra('#a8c8ee', '#1c3862'), coluna=Pedra('#6c8cc0', '#0c1c38')) | {'*': Pedra('#a8c8ee')}, luz, .002, .015, campo='#12264a', escuro=.12, claro=1.35, contra=((-.4, .5, .5), '#2c5890', .12), fina=.15)
    raiada(F, V, cols, zc, .165, (.13, .5, -1), 'degrau')
    # the toga: a man's length of crimson let fall on the steps, with nobody in it (it is really let fall: solta)
    s = un((0, -alt, fun)); up = un((0, fun, alt)); g = np.random.default_rng(3); M = Massa(); Q = M.raiz; T0 = v3(.0, 6.6 * alt, z0 - fun * 5.9)
    def pano(nu, nv, larg, comp, a, giro, junta, onda, h, seed):
        """A sheet held over the steps in folds, gathered at its top, let go."""
        u = np.linspace(-.5, .5, nu)[None, :, None]; f = np.linspace(0, 1, nv)[:, None, None]; x = v3(1, 0, 0) * cos(giro) + s * sin(giro); y = s * cos(giro) - v3(1, 0, 0) * sin(giro)
        k = junta[0] + (junta[1] - junta[0]) * f ** .8; fa = seed * 1.7; dobra_ = np.sin(u * 2 * pi * onda[0] + fa + f * 1.2) + .5 * np.sin(u * 2 * pi * onda[0] * 1.7 + 2 * fa)
        return solta(a + x * u * larg * k + y * f * comp + up * (h + dobra_ * onda[1] * (.6 + .4 * f)), O, None, larg / nu, comp / nv, 330, 24, esp=.024, dobra=.35, atrito=.55, freio=.97)
    P = pano(84, 74, 2.35, 2.0, T0, .10, (.26, .52), (7, .085), .30, 1); Q.malha(P, .0215, 'toga', 'barra', .016, 2)
    O.raiz.grupo(); [O.raiz.fio(P[::4, i], .036, .02) for i in range(0, 84, 4)]
    P = pano(48, 72, 1.25, 1.9, T0 + v3(-.24, .10, -.02), -.62, (.30, .46), (4, .075), .34, 2); Q.grupo(); Q.malha(P, .0215, 'toga', 'barra', .016, 2)
    L = Q.em((.98, 5 * alt + .05, z0 - fun * 4 - .16), _ry(.4) @ _rx(-1.05), 1.35); L.grupo(); t = np.linspace(.25, 2 * pi - .25, 17); L.fio([(cos(a) * .115, sin(a) * .13, 0) for a in t], .0055, .002, 'ouro')
    [folha3(L, (cos(a) * .115, sin(a) * .13, .004), (-sin(a) + cos(a) * .6 * q, cos(a) + sin(a) * .6 * q, .30), .090, .036, (0, 0, 1), 'ouro', .2) for a in t for q in (-1, 1)]
    V = Vista(M, cam); poe(F, V, pedras(toga=Pedra('#d01c2c', '#3c0818'), barra=Pedra('#f0d8a0', '#6a3a28')), (-.35, .70, .45), .008, .026, campo='#220c20', contra=((.4, .7, -.4), '#b8d4f8', .45), escuro=.16)
    raiada(F, V, cols, zc, .165, (.13, .5, -1), 'toga', 'barra', escuro=.50, cor=None); return pronta(F, gasto=.2)


FAZ = dict(lupa=lupa, fauno=fauno, gansos=gansos, romulo=romulo, remo=remo, gladiador=gladiador, legionario=legionario, pretoriano=pretoriano, triunfo=triunfo, idos=idos)
if __name__ == '__main__': banca('romano', FAZ)
