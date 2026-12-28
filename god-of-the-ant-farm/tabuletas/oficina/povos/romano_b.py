# romano_b: the geese of the Capitol, cut like a great cameo — the scene modelled whole in clay (romano_b_barro), seen by an eye that stands in it, and
# pressed into the stone. (The other nine tablets this hand first drew were thought anew in romano_d.)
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


FAZ = dict(gansos=gansos)
if __name__ == '__main__': banca('romano', FAZ)
