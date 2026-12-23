# cavalo: a light riding horse of the ancient world, a stallion of eight years, 1.48 m at the withers — the bones, the masses that hang from them, the
# skin over all. Metres, +y up, the head toward +z, the animal's left at +x, the ground at y = 0. The numbers are ours, written from the published
# proportions (the head's length, 0.58, is the measure); medidas.py holds them against the ruler.
#   python arte/gente/cavalo/cavalo.py SAIDA.npz [h=.004] [pose=repouso|quadrado] [crina=1]
import math, os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
from massa import *
from massa import _posa, _p

# ================================================================================================================ the bones (the contract's 72 places, § 4.2)
POLL = np.array([0, 2.0, 1.035]); FACE = math.radians(50)  # (the poll, and how far below the level the line of the face falls)
Hd = np.array([0, -math.sin(FACE), math.cos(FACE)]); Hn = np.array([0, math.cos(FACE), math.sin(FACE)])
def H(s, t, x=0.): return POLL + Hd * s + Hn * t + np.array([x, 0, 0])  # (a place of the head: s down the face from the poll, t out from the line of the face, x to the side)

ARTIC = {  # the joints of the left legs: before — the blade's top, the shoulder, elbow, knee, fetlock, coffin joint, toe; behind — hip, stifle, hock, fetlock, coffin joint, toe
    'escapula': (.085, 1.40, .385), 'umero': (.150, .985, .655), 'antebraco': (.142, .815, .478), 'canela': (.116, .452, .492), 'quartela': (.112, .217, .490), 'casco': (.112, .088, .592), 'ponta': (.112, .0, .700),
    'femur': (.125, 1.165, -.575), 'tibia': (.178, .872, -.402), 'canelaT': (.118, .525, -.640), 'quartelaT': (.118, .226, -.645), 'cascoT': (.120, .088, -.540), 'pontaT': (.120, .0, -.435)}

def _ossos():
    o = [('raiz', None, (0, 1.2, -.05), (0, 1.3, -.05)), ('bacia', 'raiz', (0, 1.36, -.36), (0, 1.33, -.64)), ('lombar1', 'raiz', (0, 1.36, -.36), (0, 1.35, -.24)), ('lombar2', 'lombar1', (0, 1.35, -.24), (0, 1.335, -.12)), ('lombar3', 'lombar2', (0, 1.335, -.12), (0, 1.325, 0)),
         ('torax1', 'lombar3', (0, 1.325, 0), (0, 1.33, .22)), ('torax2', 'torax1', (0, 1.33, .22), (0, 1.28, .54)),
         ('pescoco1', 'torax2', (0, 1.28, .54), (0, 1.42, .68)), ('pescoco2', 'pescoco1', (0, 1.42, .68), (0, 1.58, .775)), ('pescoco3', 'pescoco2', (0, 1.58, .775), (0, 1.74, .86)), ('pescoco4', 'pescoco3', (0, 1.74, .86), (0, 1.90, .965)), ('cabeca', 'pescoco4', (0, 1.90, .965), H(.58, -.1)), ('mandibula', 'cabeca', H(.125, -.075), H(.55, -.14)),
         ('lingua1', 'mandibula', H(.36, -.13), H(.45, -.12)), ('lingua2', 'lingua1', H(.45, -.12), H(.53, -.115)), ('palpebraE', 'cabeca', H(.245, -.058, .078), H(.245, -.05, .1)), ('palpebraD', 'cabeca', H(.245, -.058, -.078), H(.245, -.05, -.1)),
         ('orelhaE1', 'cabeca', H(.05, .0, .045), H(.0, .07, .055)), ('orelhaE2', 'orelhaE1', H(.0, .07, .055), H(-.05, .14, .06)), ('orelhaD1', 'cabeca', H(.05, .0, -.045), H(.0, .07, -.055)), ('orelhaD2', 'orelhaD1', H(.0, .07, -.055), H(-.05, .14, -.06)), ('focinho', 'cabeca', H(.47, -.07), H(.58, -.09))]
    A = ARTIC
    for L, sx in (('E', 1), ('D', -1)):
        q = lambda n: tuple(np.array(A[n]) * (sx, 1, 1)); c = ['escapula', 'umero', 'antebraco', 'canela', 'quartela', 'casco', 'ponta']; pai = 'torax2'
        for a, b in zip(c, c[1:]): o.append((a + L, pai, q(a), q(b))); pai = a + L
    for L, sx in (('E', 1), ('D', -1)):
        q = lambda n: tuple(np.array(A[n]) * (sx, 1, 1)); c = ['femur', 'tibia', 'canelaT', 'quartelaT', 'cascoT', 'pontaT']; pai = 'bacia'
        for a, b in zip(c, c[1:]): o.append((a + L, pai, q(a), q(b))); pai = a + L
    c = [(0, 1.365, -.655), (0, 1.325, -.725), (0, 1.26, -.765), (0, 1.17, -.785), (0, 1.07, -.79), (0, .97, -.79), (0, .87, -.785)]; pai = 'bacia'
    for i in range(6): o.append(('cauda%d' % (i + 1), pai, c[i], c[i + 1])); pai = 'cauda%d' % (i + 1)
    o += [('barriga', 'lombar3', (0, .95, 0), (0, .82, 0)), ('costelas', 'torax1', (0, 1.1, .1), (0, 1.1, -.1)), ('papada', 'pescoco2', (0, 1.4, .8), (0, 1.3, .8)), ('corcova', 'torax2', (0, 1.4, .4), (0, 1.48, .4)), ('ubere', 'bacia', (0, .98, -.42), (0, .9, -.4)),
          ('flancoE', 'lombar2', (.2, 1.1, -.28), (.2, 1., -.3)), ('flancoD', 'lombar2', (-.2, 1.1, -.28), (-.2, 1., -.3)), ('ombroE', 'umeroE', (.17, 1.05, .42), (.17, .9, .45)), ('ombroD', 'umeroD', (-.17, 1.05, .42), (-.17, .9, .45)), ('coxaE', 'femurE', (.19, 1.1, -.55), (.18, .95, -.5)), ('coxaD', 'femurD', (-.19, 1.1, -.55), (-.18, .95, -.5))]
    cr = [(0, 1.5, .47), (0, 1.60, .575), (0, 1.71, .665), (0, 1.81, .75), (0, 1.91, .86), (0, 1.975, .955), (0, 2.0, 1.03)]; dono = ['torax2', 'pescoco1', 'pescoco2', 'pescoco3', 'pescoco4', 'cabeca']
    for i in range(6): o.append(('crina%d' % (i + 1), dono[i], cr[i], (-.08, cr[i][1] - .12, cr[i][2])))
    o += [('topete1', 'cabeca', H(.02, .02), H(.12, .03)), ('topete2', 'topete1', H(.12, .03), H(.22, .03)), ('sela', 'torax1', (0, 1.41, .12), (0, 1.41, 0)), ('arreio', 'torax2', (0, 1.0, .7), (0, .95, .7)), ('livre', 'raiz', (0, 1.2, -.05), (0, 1.2, -.04))]
    return o
OSSOS = _ossos(); assert len(OSSOS) == 72, len(OSSOS); ESQ = Esqueleto(OSSOS)
ANCORAS = {'boca': ('cabeca', H(.47, -.128)), 'garganta': ('pescoco4', (0, 1.66, .95)), 'nuca': ('cabeca', H(0, .01)), 'cernelha': ('torax2', (0, 1.48, .42)), 'dorso': ('torax1', (0, 1.40, .0)), 'garupa': ('bacia', (0, 1.47, -.36)), 'sela': ('sela', (0, 1.41, .1)), 'peitoral': ('torax2', (0, 1.03, .72)), 'canga': ('torax2', (0, 1.50, .47)),
           'coleira': ('pescoco2', (0, 1.5, .73)), 'solaFE': ('cascoE', (.112, 0, .625)), 'solaFD': ('cascoD', (-.112, 0, .625)), 'solaTE': ('cascoTE', (.12, 0, -.505)), 'solaTD': ('cascoTD', (-.12, 0, -.505)), 'olhoE': ('cabeca', H(.245, -.058, .098)), 'olhoD': ('cabeca', H(.245, -.058, -.098))}

# the moment: at rest, the weight on three legs, the left hind foot on its toe, the head a little to the left, the left ear back
POSES = {'quadrado': {}, 'repouso': {
    'bacia': {'giro': (0, 1, -3), 'leva': (-.014, .002, 0)}, 'pescoco1': (1.5, 3, 0), 'pescoco2': (1, 4, 0), 'pescoco3': (1, 5, 0), 'pescoco4': (0, 5, 0), 'cabeca': (4, 7, -4), 'orelhaE1': (-14, 95, 0), 'orelhaD1': (2, 6, -4),
    'femurE': (-24.84, 0, 4.19), 'tibiaE': (18.11, 0, 0), 'canelaTE': (-6.2, 0, 0), 'quartelaTE': (41.71, 0, 0), 'cascoTE': (7.91, 0, 4.58), 'femurD': (2.64, 0, 5.14), 'tibiaD': (-3.26, 0, 0), 'canelaTD': (2, 0, 0), 'quartelaTD': (-1.47, 0, 0), 'cascoTD': (.04, 0, -1.25),
    'umeroE': (.36, 0, 0), 'antebracoE': (.48, 0, -.32), 'canelaE': (-.31, 0, 0), 'cascoE': (-.35, 0, -.98), 'umeroD': (-.68, 0, 0), 'antebracoD': (-2.48, 0, .44), 'canelaD': (.07, 0, 0), 'quartelaD': (2.98, 0, 0), 'cascoD': (.09, 0, -.23)}}

# ================================================================================================================ the masses
Y, X = (0, 1, 0), (1, 0, 0)
def corpo(z, alto, baixo, w, yw, e1, e2, wt=0.):
    """A station of the trunk: the top, the bottom, the half breadth and where it is, how full above and below."""
    a = np.linspace(0, math.pi / 2, 9); c = (alto + baixo) / 2; up = [(w * math.sin(t) ** (2 / e1), yw + (alto - yw) * math.cos(t) ** (2 / e1) - c) for t in a]; dn = [(w * math.cos(t) ** (2 / e2), yw - (yw - baixo) * math.sin(t) ** (2 / e2) - c) for t in a[1:]]
    return (0, c, z), X, Y, secao(up + dn)
def ombro_a_ombro(alto, baixo, pts, w):
    """A station of the neck: the crest, the throat, the half section in shares (of the breadth, of the half depth)."""
    a, b = np.array([0, *alto], float), np.array([0, *baixo], float); c = (a + b) / 2; v = nrm(a - b); d = np.linalg.norm(a - b) / 2; return c, X, v, secao([(x * w, y * d) for x, y in pts])
def cab(s, tc, pts): return H(s, tc), X, Hn, secao([(x, t - tc) for x, t in pts])

def tronco():
    est = [corpo(.665, 1.27, .90, .115, 1.05, 1.8, 2), corpo(.60, 1.40, .85, .150, 1.03, 1.6, 2), corpo(.50, 1.474, .818, .172, 1.02, 1.4, 1.9), corpo(.42, 1.478, .810, .188, 1.02, 1.3, 1.8), corpo(.30, 1.462, .808, .226, 1.04, 1.5, 1.8), corpo(.15, 1.420, .806, .262, 1.07, 1.9, 1.9), corpo(.0, 1.402, .806, .279, 1.08, 2.15, 1.95),
           corpo(-.11, 1.402, .836, .279, 1.09, 2.25, 2), corpo(-.22, 1.425, .890, .262, 1.13, 2.3, 2), corpo(-.32, 1.458, .955, .232, 1.18, 2.2, 2), corpo(-.42, 1.464, 1.00, .205, 1.22, 2, 2), corpo(-.54, 1.428, 1.06, .17, 1.24, 2, 2), corpo(-.64, 1.365, 1.12, .11, 1.25, 2, 2), corpo(-.705, 1.30, 1.18, .05, 1.24, 2, 2)]
    ch = lambda z: 'torax2' if z > .4 else 'torax2:%.2f torax1:%.2f' % ((z - .1) / .3, (.4 - z) / .3) if z > .1 else 'torax1' if z > 0 else 'lombar3:%.2f torax1:%.2f' % (-z / .12, 1 + z / .12) if z > -.12 else 'lombar2' if z > -.24 else 'lombar1:.6 bacia:.4' if z > -.33 else 'bacia'
    return loft('tronco', est, [ch(e[0][2]) for e in est])

PESCOCO = [(0, 1), (.20, .985), (.33, .90), (.47, .66), (.70, .30), (.92, -.08), (1, -.36), (.95, -.62), (.74, -.84), (.42, -.965), (0, -1)]
def pescoco():
    est = [ombro_a_ombro((1.455, .33), (.99, .715), PESCOCO, .150), ombro_a_ombro((1.492, .43), (1.11, .768), PESCOCO, .132), ombro_a_ombro((1.568, .520), (1.235, .795), PESCOCO, .112), ombro_a_ombro((1.690, .620), (1.36, .834), PESCOCO, .097), ombro_a_ombro((1.820, .736), (1.480, .868), PESCOCO, .087),
           ombro_a_ombro((1.924, .858), (1.600, .908), PESCOCO, .080), ombro_a_ombro((1.972, .953), (1.698, .938), PESCOCO, .077), ombro_a_ombro((1.968, 1.014), (1.755, .972), PESCOCO, .066)]
    return loft('pescoco', est, ['torax2', 'torax2:.6 pescoco1:.4', 'pescoco1', 'pescoco2', 'pescoco3', 'pescoco4', 'pescoco4:.5 cabeca:.5', 'cabeca'], k=.05)

def tronco_massas():
    """What lies on the trunk and the neck: the left side, mirrored."""
    m = []; a = m.append
    # the neck: the splenius and the rhomboid above, the long arm-to-head band, the breast-to-jaw band under it (between the two, the vein's furrow), the serratus before the blade
    a(musculo('esplenio', [(.030, 1.52, .50, .012, .04), (.052, 1.62, .635, .022, .07), (.055, 1.74, .745, .024, .075), (.050, 1.85, .855, .020, .06), (.045, 1.92, .95, .012, .035)], ['pescoco1', 'pescoco1', 'pescoco2', 'pescoco3', 'pescoco4'], k=0.06))
    a(musculo('serratil-cervical', [(.095, 1.30, .53, .02, .07), (.092, 1.42, .62, .028, .075), (.080, 1.55, .715, .022, .055), (.068, 1.66, .80, .012, .03)], ['torax2', 'pescoco1', 'pescoco2', 'pescoco3'], k=0.06))
    a(musculo('braquiocefalico', [(.062, 1.80, .955, .010, .026), (.070, 1.70, .910, .013, .045), (.079, 1.55, .842, .016, .060), (.096, 1.38, .780, .021, .070), (.118, 1.22, .735, .027, .078), (.136, 1.08, .695, .028, .070), (.140, .97, .660, .016, .048)], ['cabeca', 'pescoco4', 'pescoco3', 'pescoco2', 'pescoco1', 'torax2', 'umeroE'], fora=(1, 0, .45), k=.045))
    a(musculo('esternocefalico', [(.046, 1.70, .985, .008, .018), (.042, 1.60, .940, .012, .028), (.040, 1.45, .890, .015, .036), (.042, 1.30, .842, .018, .042), (.036, 1.16, .784, .018, .044), (.02, 1.08, .735, .012, .03)], ['cabeca', 'pescoco4', 'pescoco3', 'pescoco2', 'pescoco1', 'torax2'], fora=(.7, 0, .7), k=.03))
    a(corda('traqueia', [(0, 1.72, .945, .028), (0, 1.60, .905, .034), (0, 1.45, .862, .037), (0, 1.30, .815, .038), (0, 1.17, .755, .036), (0, 1.07, .690, .030)], ['pescoco4', 'pescoco4', 'pescoco3', 'pescoco2', 'pescoco1', 'torax2'], k=.045))
    a(musculo('parotida', [(.062, 1.875, .975, .012, .030), (.060, 1.80, .965, .018, .042), (.050, 1.72, .955, .020, .042), (.034, 1.655, .945, .016, .030)], 'cabeca:.5 pescoco4:.5', k=.04))
    a(ovo('peito-base', (0, 1.02, .625), (.135, .150, .090), 'torax2', k=.05))
    # the breast: two masses, a furrow between them
    a(musculo('peitoral', [(.020, 1.14, .700, .024, .040), (.044, 1.06, .700, .044, .066), (.072, .97, .672, .048, .070), (.098, .89, .618, .036, .056), (.116, .82, .555, .014, .030)], ['torax2', 'torax2', 'torax2:.6 umeroE:.4', 'umeroE', 'antebracoE'], fora=(.25, 0, 1), k=.03))
    a(musculo('peitoral-fundo', [(.040, .90, .58, .04, .07), (.050, .872, .44, .040, .09), (.055, .858, .28, .030, .09), (.06, .858, .12, .012, .06)], 'torax2', fora=(.2, -1, 0), k=.09, lat=(1, 0, 0)))
    # the shoulder: the blade under two muscles, its spine between them, the point, the arm's three heads
    a(musculo('espadua', [(.092, 1.36, .385, .046, .10), (.122, 1.22, .430, .058, .14), (.140, 1.06, .510, .064, .150), (.142, .94, .520, .056, .115)], ['escapulaE', 'escapulaE', 'escapulaE:.5 umeroE:.5', 'umeroE'], k=.06))
    a(musculo('supraespinal', [(.085, 1.40, .445, .010, .022), (.112, 1.30, .505, .024, .042), (.134, 1.18, .575, .030, .050), (.148, 1.07, .640, .030, .050), (.154, .99, .680, .022, .040)], 'escapulaE', fora=(1, .15, .25), k=0.05))
    a(musculo('infraespinal', [(.098, 1.40, .355, .010, .030), (.128, 1.30, .400, .026, .046), (.152, 1.18, .470, .032, .046), (.172, 1.07, .560, .028, .036), (.178, 1.00, .635, .016, .026)], 'escapulaE', fora=(1, .2, 0), k=0.035))
    a(ovo('ponta-do-ombro', (.138, 1.000, .658), (.044, .070, .050), 'umeroE', k=.08))
    a(musculo('deltoide', [(.158, 1.24, .425, .010, .018), (.178, 1.14, .465, .020, .034), (.192, 1.04, .520, .022, .034), (.190, .95, .570, .012, .022)], ['escapulaE', 'escapulaE', 'umeroE', 'umeroE'], k=0.03))
    a(musculo('triceps-longo', [(.128, 1.335, .285, .012, .035), (.160, 1.22, .325, .036, .072), (.180, 1.08, .385, .046, .078), (.178, .96, .425, .038, .056), (.160, .865, .432, .018, .026)], ['escapulaE', 'escapulaE', 'escapulaE:.5 umeroE:.5', 'umeroE', 'antebracoE'], k=0.04))
    a(musculo('triceps-lateral', [(.186, 1.045, .555, .010, .020), (.198, .985, .510, .026, .040), (.192, .92, .468, .026, .036), (.170, .862, .440, .014, .020)], ['umeroE', 'umeroE', 'umeroE', 'antebracoE'], k=0.025))
    a(musculo('braquial', [(.160, 1.00, .625, .04, .055), (.158, .93, .610, .044, .056), (.150, .86, .565, .034, .046), (.145, .80, .54, .014, .024)], ['umeroE', 'umeroE', 'antebracoE', 'antebracoE'], fora=(.5, 0, 1), k=0.05))
    # the back: the long muscle beside the spine, the haunch's hump, the hip's point and the hollow before it
    a(musculo('longuissimo', [(.075, 1.405, .24, .018, .05), (.085, 1.368, .10, .034, .065), (.090, 1.358, -.04, .040, .068), (.095, 1.372, -.18, .044, .070), (.095, 1.400, -.30, .042, .066), (.085, 1.41, -.42, .03, .05)], ['torax2', 'torax1', 'lombar3', 'lombar2', 'lombar1', 'bacia'], fora=(.25, 1, 0), k=0.08))
    a(musculo('gluteo', [(.105, 1.385, -.20, .020, .05), (.125, 1.375, -.31, .058, .085), (.140, 1.335, -.42, .078, .105), (.152, 1.265, -.52, .074, .095), (.165, 1.19, -.585, .040, .055)], ['lombar1', 'bacia', 'bacia', 'bacia', 'femurE'], fora=(.75, .75, -.1), k=0.07))
    a(corda('ponta-da-anca', [(.165, 1.392, -.320, .022), (.200, 1.352, -.300, .028), (.216, 1.312, -.290, .027), (.208, 1.270, -.292, .020)], 'bacia', k=0.075))
    a(musculo('tensor-da-fascia', [(.200, 1.30, -.300, .022, .040), (.206, 1.19, -.345, .030, .080), (.200, 1.07, -.365, .030, .085), (.192, .97, -.350, .018, .055)], ['bacia', 'femurE', 'femurE', 'tibiaE'], k=.06))
    a(musculo('coxa-base', [(.100, 1.27, -.49, .074, .150), (.124, 1.12, -.49, .086, .175), (.138, .99, -.455, .068, .140), (.148, .90, -.415, .046, .090)], ['bacia', 'femurE', 'femurE', 'tibiaE'], k=.05))
    a(ovo('trocanter', (.185, 1.18, -.545), (.045, .085, .085), 'femurE', k=0.07))
    a(musculo('quadriceps', [(.150, 1.16, -.425, .055, .05), (.165, 1.06, -.380, .066, .062), (.172, .97, -.335, .046, .055), (.177, .915, -.316, .022, .034)], ['femurE', 'femurE', 'femurE', 'femurE:.5 tibiaE:.5'], fora=(.25, 0, 1), k=.05))
    a(ovo('patela', (.182, .912, -.306), (.024, .034, .020), 'femurE:.5 tibiaE:.5', k=.03))
    # the last ribs, faint, and the arch where they end
    for i, q in enumerate((.10, .28, .5, .75, 1., .9, .55)): zt = .145 - .0545 * i; a(relevo('costela', [(.24, 1.25, zt, .0, .016), (.27, 1.15, zt - .022, .0018 * q, .016), (.28, 1.05, zt - .040, .0036 * q, .016), (.27, .97, zt - .042, .0034 * q, .017), (.25, .92, zt - .025, .0, .018)], 'torax1' if zt > .02 else 'lombar3', proj=(-1, 0, 0)))
    a(relevo('arco-das-costelas', [(.25, 1.14, -.268, .003, .022), (.26, 1.03, -.232, .006, .022), (.24, .945, -.135, .006, .024), (.18, .875, -.01, .004, .026)], 'lombar3', proj=(-1, .1, 0)))
    # the thigh behind: the biceps, the two that make the horse's trousers, the furrow between them
    a(musculo('biceps-femoral', [(.095, 1.375, -.545, .020, .035), (.150, 1.27, -.640, .050, .062), (.180, 1.14, -.635, .056, .085), (.196, 1.02, -.560, .046, .090), (.196, .92, -.470, .032, .070), (.186, .845, -.415, .012, .035)], ['bacia', 'bacia', 'femurE', 'femurE', 'tibiaE', 'tibiaE'], fora=(1, .1, -.25), k=0.035))
    a(musculo('semitendinoso', [(.052, 1.355, -.655, .022, .026), (.085, 1.255, -.712, .034, .044), (.110, 1.12, -.706, .040, .052), (.124, .99, -.648, .036, .050), (.126, .87, -.575, .024, .040), (.120, .79, -.530, .010, .020)], ['bacia', 'bacia', 'femurE', 'femurE', 'tibiaE', 'tibiaE'], fora=(.45, 0, -1), k=.028))
    a(musculo('semimembranoso', [(.050, 1.25, -.695, .03, .035), (.062, 1.13, -.680, .042, .055), (.075, 1.0, -.60, .045, .06), (.10, .89, -.52, .025, .04)], ['bacia', 'femurE', 'femurE', 'tibiaE'], fora=(-.2, 0, -1), k=.03))
    a(musculo('coxa-dentro', [(.075, 1.12, -.50, .06, .10), (.090, 1.0, -.46, .055, .10), (.115, .90, -.43, .040, .075)], ['femurE', 'femurE', 'tibiaE'], k=0.05))
    a(musculo('dobra-do-flanco', [(.196, 1.10, -.19, .014, .05), (.188, 1.02, -.245, .020, .060), (.180, .955, -.290, .018, .045), (.176, .90, -.335, .012, .030)], ['lombar2', 'flancoE', 'tibiaE:.5 femurE:.5', 'tibiaE'], k=.05))
    return m

def perna_frente():
    m = []; a = m.append
    f = lambda y, x, z, F, B, L, M, e=2.: (x, y, z, F, B, L, M, e)
    a(musculo('antebraco', mergulho=0, pts=[f(.905, .142, .490, .066, .070, .040, .045), f(.84, .142, .492, .068, .066, .046, .045), f(.76, .136, .494, .060, .054, .042, .040), f(.67, .128, .494, .047, .042, .034, .032), f(.58, .121, .493, .036, .034, .028, .027), f(.52, .117, .492, .034, .032, .030, .029, 2.3), f(.485, .116, .492, .036, .032, .036, .034, 2.7)], osso='antebracoE', fora=(0, 0, 1), k=0.05))
    a(musculo('extensor-radial', [(.158, .915, .560, .018, .024), (.156, .83, .550, .026, .034), (.144, .73, .536, .024, .030), (.130, .63, .523, .015, .020), (.120, .53, .516, .008, .012), (.116, .47, .522, .005, .010)], ['umeroE'] + ['antebracoE'] * 5, fora=(.35, 0, 1), k=0.022))
    a(musculo('extensor-dos-dedos', [(.180, .875, .520, .012, .018), (.176, .79, .512, .018, .024), (.160, .69, .505, .013, .019), (.146, .58, .502, .007, .011), (.146, .50, .502, .005, .008)], 'antebracoE', k=0.016))
    a(musculo('ulnar', [(.166, .855, .440, .016, .022), (.164, .77, .452, .020, .026), (.148, .66, .456, .013, .020), (.132, .56, .452, .008, .013), (.124, .50, .448, .006, .010)], 'antebracoE', fora=(1, 0, -.5), k=0.018))
    a(musculo('flexores', [(.130, .86, .425, .024, .032), (.128, .77, .444, .024, .032), (.122, .66, .452, .015, .024), (.117, .56, .454, .010, .017), (.116, .50, .450, .008, .013)], 'antebracoE', fora=(-.2, 0, -1), k=0.022))
    a(ovo('olecrano', (.150, .868, .405), (.018, .036, .022), 'antebracoE', k=.02))
    # the knee: a flat front with its corners, the pisiform behind, the canal of the tendons
    a(musculo('joelho', mergulho=0, pts=[f(.500, .116, .492, .034, .030, .036, .034, 2.6), f(.475, .116, .493, .039, .030, .040, .038, 3.), f(.450, .115, .493, .040, .029, .039, .037, 3.2), f(.425, .115, .494, .037, .028, .038, .036, 3.), f(.402, .114, .496, .028, .022, .030, .029, 2.5), f(.375, .113, .498, .016, .013, .018, .018, 2.1)], osso=['antebracoE', 'antebracoE:.5 canelaE:.5', 'canelaE', 'canelaE', 'canelaE', 'canelaE'], fora=(0, 0, 1), k=0.034))
    a(musculo('atras-do-joelho', [(.117, .51, .458, .020, .022), (.117, .47, .455, .023, .024), (.116, .43, .456, .020, .022), (.115, .40, .460, .016, .02)], ['antebracoE', 'antebracoE:.5 canelaE:.5', 'canelaE', 'canelaE'], k=.016))
    a(corda('pisiforme', [(.121, .482, .447, .011), (.123, .468, .432, .0145), (.120, .450, .434, .012)], 'antebracoE:.5 canelaE:.5', k=0.028))
    # the cannon: the bone, the two splints, the suspensory, the tendons standing off behind it
    a(musculo('canela', mergulho=0, pts=[f(.40, .114, .498, .023, .017, .025, .025), f(.35, .113, .499, .020, .015, .0215, .0215), f(.29, .112, .499, .0195, .015, .0215, .0215), f(.25, .112, .498, .021, .017, .025, .025), f(.215, .112, .494, .027, .022, .031, .031, 2.3), f(.195, .112, .500, .022, .02, .026, .026)], osso=['canelaE'] * 5 + ['quartelaE'], fora=(0, 0, 1), k=0.02))
    a(corda('estilo', [(.130, .42, .484, .009), (.1295, .37, .482, .007), (.128, .31, .482, .0045), (.124, .27, .484, .002)], 'canelaE', k=.010)); a(corda('estilo-dentro', [(.098, .42, .484, .009), (.0985, .37, .482, .007), (.100, .31, .482, .0045), (.104, .27, .484, .002)], 'canelaE', k=.010))
    a(musculo('veu-da-canela', [(.113, .40, .474, .0185, .030), (.112, .33, .472, .0170, .028), (.112, .26, .472, .0175, .028), (.112, .222, .474, .020, .028)], ['canelaE'] * 3 + ['canelaE:.5 quartelaE:.5'], k=.008))
    a(musculo('suspensor', [(.113, .39, .470, .013, .014), (.112, .33, .467, .012, .010), (.112, .27, .467, .013, .010), (.112, .235, .468, .018, .012)], 'canelaE', k=0.02))
    a(musculo('tendoes', [(.114, .455, .446, .015, .012), (.113, .40, .447, .0155, .012), (.112, .34, .447, .0145, .0125), (.112, .28, .446, .0155, .0125), (.112, .235, .448, .020, .013), (.112, .203, .464, .018, .012), (.112, .175, .492, .012, .008)], ['antebracoE:.5 canelaE:.5', 'canelaE', 'canelaE', 'canelaE', 'canelaE', 'quartelaE', 'quartelaE'], k=0.012))
    a(ovo('boleto', (.112, .220, .488), (.0345, .033, .031), 'canelaE:.5 quartelaE:.5', k=.024))
    a(ovo('sesamoide', (.128, .222, .462), (.014, .020, .017), 'canelaE:.5 quartelaE:.5', k=.010)); a(ovo('sesamoide-dentro', (.096, .222, .462), (.014, .020, .017), 'canelaE:.5 quartelaE:.5', k=.010)); a(ovo('esporao', (.112, .193, .452), (.012, .013, .010), 'quartelaE', k=.010))
    m += pe('F'); return m

def pe(q):
    """The pastern and the hoof, fore (F) or hind (T)."""
    T = q == 'T'; A = ARTIC; suf = 'TE' if T else 'E'; b, c = np.array(A['quartela' + ('T' if T else '')]), np.array(A['casco' + ('T' if T else '')]); m = []; a = m.append; d = c - b; at = lambda t, dz=0., dy=0.: tuple(b + d * t + (0, dy, dz)); q1, q2 = 'quartela' + suf, 'casco' + suf; n = nrm((0, -d[2], d[1])) * -1
    a(musculo('quartela', mergulho=0, pts=[(*at(.0), .027, .030, .030, .030), (*at(.22), .025, .0315, .0290, .0290), (*at(.5), .0255, .0315, .0305, .0305), (*at(.75), .028, .033, .0355, .0355), (*at(1.0), .031, .032, .040, .040)], osso=[q1, q1, q1, q1, q2], fora=(0, .8, .6), k=0.024))
    z, x = c[2], c[0]; w = .94 if T else 1.
    est = [(0., .035, .073, .066, .0625, .061, 2.15), (.03, .025, .059, .060, .0575, .056, 2.15), (.06, .014, .047, .050, .052, .051, 2.1), (.080, .006, .038, .040, .0475, .0465, 2.1), (.089, .002, .030, .032, .040, .040, 2.)]; Zf = (0, 0, 1)
    a(loft('casco', [((x, y, z + dz), X, Zf, quadrantes(F, B, L * w, M * w, e)) for y, dz, F, B, L, M, e in est], q2, k=.006, passo=.006))
    a(ovo('talao', (x + .021 * w, .052, z - .012), (.022, .030, .024), q2, k=.034)); a(ovo('talao-dentro', (x - .021 * w, .052, z - .012), (.022, .030, .024), q2, k=.034))
    # under it: the sole hollow, the frog a wedge with its cleft
    a(loft('sola', [((x, y, z + dz), X, Zf, quadrantes(F, B, L * w, L * w, 2.1)) for y, dz, F, B, L in ((-.02, .033, .062, .046, .052), (.0, .033, .060, .044, .050), (.006, .031, .048, .036, .040), (.010, .030, .020, .016, .016))], q2, k=.003, sinal=-1, passo=.003))
    a(corda('ranilha', [(x + .016, .010, z - .024, .012), (x + .007, .007, z + .01, .008), (x, .006, z + .045, .004)], q2, k=.004)); a(corda('ranilha-dentro', [(x - .016, .010, z - .024, .012), (x - .007, .007, z + .01, .008), (x, .006, z + .045, .004)], q2, k=.004))
    return m

def perna_tras():
    m = []; a = m.append
    f = lambda y, x, z, F, B, L, M, e=2.: (x, y, z, F, B, L, M, e)
    a(musculo('perna', mergulho=0, pts=[f(.945, .165, -.385, .070, .100, .046, .055), f(.87, .162, -.425, .062, .092, .050, .050), f(.79, .150, -.475, .050, .072, .046, .042), f(.71, .136, -.525, .040, .050, .036, .034), f(.64, .125, -.572, .034, .036, .030, .029), f(.585, .119, -.607, .032, .028, .030, .030, 2.2), f(.55, .118, -.628, .034, .024, .034, .035, 2.4)], osso=['tibiaE'] * 7, fora=(0, .55, .8), k=0.05))
    a(musculo('extensor-longo', [(.196, .90, -.335, .012, .022), (.190, .82, -.385, .022, .034), (.168, .73, -.450, .018, .028), (.142, .64, -.522, .010, .016), (.124, .57, -.578, .006, .010), (.118, .50, -.603, .004, .009)], ['tibiaE'] * 5 + ['canelaTE'], fora=(.6, .3, .7), k=0.022))
    a(musculo('flexor-da-perna', [(.192, .85, -.470, .014, .026), (.180, .77, -.520, .016, .028), (.156, .68, -.575, .010, .020), (.136, .60, -.622, .006, .012)], 'tibiaE', k=0.024))
    a(musculo('gastrocnemio', [(.150, .93, -.50, .022, .045), (.146, .84, -.548, .026, .044), (.134, .755, -.594, .018, .030), (.122, .68, -.640, .012, .015)], 'tibiaE', fora=(1, 0, -.3), k=0.03))
    a(corda('aquiles', [(.130, .74, -.606, .014), (.122, .68, -.642, .0115), (.118, .62, -.678, .0105), (.117, .575, -.702, .0125), (.117, .550, -.708, .014)], ['tibiaE', 'tibiaE', 'tibiaE', 'canelaTE', 'canelaTE'], k=0.016))
    a(musculo('veu-do-jarrete', [(.124, .70, -.590, .018, .034), (.121, .63, -.630, .013, .038), (.118, .575, -.662, .015, .038), (.118, .53, -.668, .018, .034)], ['tibiaE', 'tibiaE', 'tibiaE:.5 canelaTE:.5', 'canelaTE'], k=0.028))
    # the hock: the heel bone and its point, the pulley in front, the flat bones under
    a(musculo('calcaneo', [(.117, .562, -.706, .0145, .016), (.118, .53, -.694, .0155, .020), (.119, .49, -.678, .017, .020), (.118, .45, -.672, .015, .016)], 'canelaTE', k=0.022))
    a(musculo('jarrete', mergulho=0, pts=[f(.565, .118, -.622, .026, .020, .030, .030), f(.54, .118, -.628, .036, .026, .036, .037, 2.4), f(.505, .118, -.636, .037, .034, .037, .039, 2.6), f(.47, .118, -.642, .035, .034, .036, .037, 2.6), f(.435, .118, -.645, .029, .026, .031, .031, 2.4), f(.395, .118, -.645, .016, .013, .018, .018, 2.1)], osso=['tibiaE:.5 canelaTE:.5'] + ['canelaTE'] * 5, fora=(0, 0, 1), k=0.024))
    a(ovo('maleolo', (.146, .548, -.628), (.012, .020, .017), 'canelaTE', k=.012)); a(ovo('maleolo-dentro', (.090, .548, -.624), (.012, .022, .018), 'canelaTE', k=.012))
    a(musculo('canela-de-tras', mergulho=0, pts=[f(.42, .118, -.645, .025, .020, .026, .026), f(.36, .118, -.645, .0215, .017, .0225, .0225), f(.29, .118, -.645, .0205, .017, .022, .022), f(.255, .118, -.645, .022, .018, .025, .025), f(.224, .118, -.643, .027, .022, .031, .031, 2.3), f(.204, .118, -.638, .022, .02, .026, .026)], osso=['canelaTE'] * 5 + ['quartelaTE'], fora=(0, 0, 1), k=0.02))
    a(corda('estilo-tras', [(.137, .43, -.658, .010), (.136, .37, -.661, .0075), (.134, .31, -.661, .005), (.130, .265, -.658, .002)], 'canelaTE', k=.010)); a(corda('estilo-tras-dentro', [(.099, .43, -.658, .009), (.100, .37, -.661, .007), (.102, .31, -.661, .0045), (.106, .265, -.658, .002)], 'canelaTE', k=.010))
    a(musculo('veu-da-canela-de-tras', [(.118, .42, -.670, .019, .032), (.118, .34, -.671, .0172, .029), (.118, .265, -.671, .0178, .029), (.118, .230, -.668, .020, .028)], ['canelaTE'] * 3 + ['canelaTE:.5 quartelaTE:.5'], k=.008))
    a(musculo('suspensor-tras', [(.118, .41, -.672, .013, .013), (.118, .34, -.676, .012, .010), (.118, .28, -.676, .013, .010), (.118, .245, -.674, .018, .012)], 'canelaTE', k=0.02))
    a(musculo('tendoes-tras', [(.118, .47, -.690, .015, .012), (.118, .41, -.695, .0155, .012), (.118, .35, -.696, .0145, .0125), (.118, .29, -.696, .0155, .0125), (.118, .245, -.693, .020, .013), (.118, .212, -.676, .018, .012), (.118, .183, -.646, .012, .008)], ['canelaTE'] * 5 + ['quartelaTE'] * 2, k=0.012))
    a(ovo('boleto-tras', (.118, .230, -.646), (.0345, .034, .032), 'canelaTE:.5 quartelaTE:.5', k=.024))
    a(ovo('sesamoide-tras', (.134, .231, -.678), (.014, .020, .017), 'canelaTE:.5 quartelaTE:.5', k=.010)); a(ovo('sesamoide-tras-dentro', (.102, .231, -.678), (.014, .020, .017), 'canelaTE:.5 quartelaTE:.5', k=.010)); a(ovo('esporao-tras', (.118, .202, -.688), (.012, .013, .010), 'quartelaTE', k=.010))
    m += pe('T'); return m

def cabeca():
    m = []; a = m.append
    a(loft('cranio', [cab(-.018, -.10, [(0, -.020), (.022, -.024), (.040, -.048), (.047, -.10), (.040, -.15), (.022, -.185), (0, -.19)]), cab(.05, -.10, [(0, .010), (.030, .006), (.054, -.018), (.065, -.06), (.068, -.11), (.064, -.165), (.050, -.205), (0, -.215)]),
        cab(.12, -.11, [(0, .020), (.036, .015), (.062, -.006), (.076, -.040), (.076, -.09), (.076, -.16), (.070, -.222), (.050, -.252), (0, -.23)]), cab(.18, -.11, [(0, .021), (.043, .016), (.074, -.004), (.088, -.030), (.083, -.075), (.079, -.15), (.073, -.215), (.052, -.258), (0, -.222)]),
        cab(.24, -.10, [(0, .017), (.046, .011), (.078, -.008), (.088, -.032), (.080, -.075), (.075, -.12), (.072, -.175), (.060, -.225), (.041, -.244), (0, -.205)]), cab(.30, -.09, [(0, .007), (.039, .002), (.063, -.016), (.074, -.045), (.074, -.078), (.066, -.12), (.060, -.165), (.045, -.206), (0, -.185)]),
        cab(.36, -.08, [(0, -.002), (.030, -.006), (.047, -.024), (.057, -.052), (.060, -.082), (.052, -.112), (.046, -.150), (.034, -.175), (0, -.165)]), cab(.42, -.07, [(0, -.008), (.024, -.012), (.037, -.029), (.045, -.056), (.047, -.084), (.043, -.112), (.036, -.130), (0, -.136)]),
        cab(.465, -.07, [(0, -.011), (.021, -.016), (.035, -.032), (.043, -.060), (.045, -.088), (.042, -.112), (.034, -.126), (0, -.130)]), cab(.505, -.072, [(0, -.017), (.022, -.021), (.041, -.036), (.052, -.060), (.049, -.090), (.043, -.111), (.032, -.124), (0, -.128)]),
        cab(.535, -.08, [(0, -.029), (.021, -.033), (.041, -.048), (.051, -.070), (.044, -.096), (.038, -.112), (.026, -.123), (0, -.127)]), cab(.560, -.092, [(0, -.054), (.018, -.057), (.032, -.071), (.038, -.090), (.036, -.106), (.024, -.119), (0, -.124)]),
        cab(.576, -.102, [(0, -.081), (.014, -.083), (.024, -.093), (.026, -.104), (.018, -.115), (0, -.119)]), cab(.583, -.107, [(0, -.097), (.008, -.0985), (.014, -.105), (.011, -.111), (0, -.115)]), cab(.5865, -.106, [(0, -.1035), (.002, -.104), (.003, -.106), (.002, -.108), (0, -.1085)])],
        ['cabeca'] * 9 + ['cabeca:.4 focinho:.6'] + ['focinho'] * 5, k=.03, passo=.010))
    a(abre('queixada'))
    a(loft('queixo', [cab(.30, -.14, [(0, -.10), (.030, -.105), (.045, -.145), (.038, -.188), (0, -.186)]), cab(.36, -.14, [(0, -.095), (.034, -.105), (.045, -.142), (.038, -.182), (.016, -.192), (0, -.176)]), cab(.42, -.14, [(0, -.095), (.033, -.103), (.040, -.137), (.032, -.172), (.014, -.180), (0, -.172)]), cab(.465, -.138, [(0, -.10), (.029, -.108), (.036, -.135), (.028, -.160), (0, -.167)]),
        cab(.495, -.135, [(0, -.10), (.026, -.108), (.033, -.133), (.027, -.153), (0, -.160)]), cab(.520, -.138, [(0, -.105), (.026, -.112), (.034, -.136), (.030, -.158), (0, -.169)]), cab(.541, -.139, [(0, -.112), (.023, -.117), (.030, -.135), (.026, -.155), (0, -.163)]), cab(.557, -.136, [(0, -.120), (.015, -.122), (.022, -.133), (.017, -.146), (0, -.151)]), cab(.564, -.134, [(0, -.126), (.006, -.127), (.010, -.133), (.007, -.140), (0, -.142)])], ['mandibula'] * 9, k=.01, passo=.010))
    a(fecha('queixada', k=.006))
    return m

OLHO = dict(s=.246, t=-.056, x=.0790, r=.0218)  # (the globe: its centre in the head's frame, its radius)
def cabeca_lados():
    m = []; a = m.append; G = H(OLHO['s'], OLHO['t'], OLHO['x']); lado = -np.array(X, float)
    a(ovo('masseter', H(.200, -.152, .044), (.104, .096, .042), 'cabeca:.5 mandibula:.5', eixos=[Hd, Hn, X], k=.03))
    a(corda('zigoma', [(*H(.085, -.074, .062), .009), (*H(.125, -.070, .075), .010), (*H(.165, -.060, .083), .0105), (*H(.198, -.042, .087), .012), (*H(.232, -.023, .086), .0135), (*H(.268, -.027, .075), .0125)], 'cabeca', k=.034))
    a(relevo('oco-do-olho', [H(.150, -.004, .062), H(.185, -.002, .066)], 'cabeca', h=-.010, w=.019, proj=-Hn - .7 * np.array(X)))
    # the eye: the bed of the globe (a body apart) with its socket, a heavy upper lid with its fold, a thin lower one; the lids are written about the globe's centre: along the face, out of it, to the side
    a(ovo('orbita', H(OLHO['s'], OLHO['t'] + .002, OLHO['x'] - .008), (.040, .034, .0185), 'cabeca', eixos=[Hd, Hn, X], k=.022))
    a(ovo('soquete', G, (OLHO['r'] - .0006,) * 3, 'cabeca', k=.002, sinal=-1))
    L_ = lambda q: [(*H(OLHO['s'] + s, OLHO['t'] + t, OLHO['x'] + x), w) for s, t, x, w in q]
    a(corda('palpebra-de-cima', L_([(-.0265, -.0010, .0055, .0032), (-.0215, .0070, .0105, .0046), (-.0120, .0132, .0142, .0056), (-.001, .0152, .0152, .0060), (.0110, .0128, .0144, .0056), (.0210, .0050, .0110, .0044), (.0285, -.0050, .0060, .0032)]), 'palpebraE', k=.009))
    a(corda('palpebra-de-baixo', L_([(-.0265, -.0010, .0055, .0030), (-.0205, -.0082, .0098, .0034), (-.0110, -.0134, .0122, .0036), (.0, -.0152, .0128, .0036), (.0115, -.0140, .0122, .0036), (.0210, -.0100, .0095, .0034), (.0285, -.0050, .0060, .0030)]), 'palpebraE', k=.016))
    a(relevo('dobra-da-palpebra', [H(.220, -.044, .09), H(.230, -.0345, .09), H(.245, -.0305, .09), H(.260, -.0345, .09), H(.273, -.046, .085)], 'cabeca', h=-.0020, w=.0034, proj=lado))
    a(relevo('lagrimal', [H(.279, -.064, .075), H(.300, -.074, .070)], 'cabeca', h=-.0035, w=.006, proj=lado))
    a(relevo('crista-facial', [(*H(.275, -.090, .075), .001, .009), (*H(.31, -.090, .07), .0060, .0085), (*H(.355, -.089, .062), .0070, .008), (*H(.385, -.088, .055), .002, .009)], 'cabeca', proj=lado))
    a(relevo('sob-a-crista', [(*H(.300, -.112, .07), -.001, .013), (*H(.345, -.112, .06), -.0045, .014), (*H(.40, -.112, .05), -.002, .014)], 'cabeca', proj=lado))
    a(relevo('osso-do-nariz', [(*H(.27, -.004, .050), .001, .008), (*H(.33, -.006, .036), .0030, .008), (*H(.40, -.010, .028), .0034, .0075), (*H(.455, -.014, .023), .001, .008)], 'cabeca', proj=-Hn - .6 * np.array(X)))
    a(relevo('ao-lado-do-nariz', [(*H(.31, -.040, .063), -.001, .013), (*H(.38, -.040, .045), -.0040, .014), (*H(.45, -.040, .040), -.003, .012)], 'cabeca', proj=lado))
    a(relevo('beira-da-queixada', [(*H(.115, -.10, .076), .001, .012), (*H(.108, -.165, .074), .005, .012), (*H(.128, -.218, .066), .004, .012), (*H(.175, -.246, .055), .003, .011), (*H(.24, -.236, .046), .004, .010), (*H(.32, -.196, .040), .002, .009)], 'cabeca:.5 mandibula:.5', proj=-.8 * np.array(X) + .4 * Hn))
    a(relevo('atras-da-queixada', [(*H(.080, -.09, .070), -.004, .014), (*H(.074, -.160, .072), -.008, .015), (*H(.084, -.205, .064), -.004, .016)], 'cabeca:.6 pescoco4:.4', proj=lado))
    # the nostril: a comma, its tail up and back; the wing's rim, the fold of the false nostril above it
    u = nrm(-.78 * Hd + .62 * Hn); b = H(.532, -.070, .0); v = np.array(X, float)
    a(musculo('narina', [(*(b + v * .070 + u * .002), .0140, .0260), (*(b + v * .050 + u * .001), .0112, .0225), (*(b + v * .036 - Hd * .010), .0085, .0170), (*(b + v * .018 - Hd * .028), .0050, .0110)], 'focinho', fora=nrm(np.cross(u, v)), lat=u, k=.005, sinal=-1, tampa=.5, mergulho=0, passo=.004))
    p = lambda i, j: b + u * i + nrm(np.cross(u, v)) * j + v * .045; q = np.sign(nrm(np.cross(u, v)) @ Hd)
    a(relevo('asa-da-narina', [(*p(-.026, .003 * q), .0020, .006), (*p(-.021, -.0125 * q), .0050, .0065), (*p(-.002, -.0175 * q), .0062, .0068), (*p(.016, -.0135 * q), .0055, .0065), (*p(.028, .000 * q), .0025, .006)], 'focinho', proj=lado))
    a(relevo('asa-de-dentro', [(*p(-.022, .012 * q), .0030, .006), (*p(-.004, .0175 * q), .0055, .007), (*p(.014, .0155 * q), .0060, .007), (*p(.027, .008 * q), .002, .006)], 'focinho', proj=nrm(-np.array(X) - .8 * Hd)))
    a(relevo('falsa-narina', [(*p(.030, -.001 * q), -.0040, .007), (*p(.048, -.004 * q), -.0040, .009), (*p(.068, -.008 * q), -.0005, .010)], 'cabeca:.5 focinho:.5', proj=lado))
    a(relevo('canto-da-boca', [(*H(.445, -.128, .04), -.001, .006), (*H(.462, -.129, .04), -.0045, .005), (*H(.485, -.127, .04), -.002, .004)], 'cabeca:.5 mandibula:.5', proj=lado))
    return m

def orelha():
    """A leaf rolled into a horn: the shell, and what is taken out of it."""
    b = H(.052, -.002, .046); up = nrm(-.50 * Hd + .80 * Hn + np.array([.16, 0, 0])); fr = nrm(np.array([.55, .0, .85])); fr = nrm(fr - up * (fr @ up)); la = np.cross(up, fr); la *= np.sign(la[0]); m = []
    P = lambda l, f=0., s=0.: b + up * l * .93 + fr * f + la * s; os = ['cabeca', 'cabeca:.5 orelhaE1:.5', 'orelhaE1', 'orelhaE1', 'orelhaE1:.5 orelhaE2:.5', 'orelhaE2', 'orelhaE2', 'orelhaE2']
    m.append(abre('orelha')); m.append(musculo('concha', mergulho=0, tampa=.4, pts=[(*P(-.030, .0), .018, .018, .018, .018), (*P(-.010, .0), .023, .024, .023, .023), (*P(.015, .0), .024, .025, .026, .026), (*P(.045, -.002), .022, .024, .0315, .0305), (*P(.080, -.003, .002), .018, .021, .0325, .031), (*P(.115, -.002, .003), .012, .015, .0245, .024), (*P(.142, .003, .001), .007, .008, .0125, .0125), (*P(.158, .008, -.003), .003, .003, .004, .004)], osso=os, fora=fr, lat=la, k=.01, passo=.006))
    m.append(musculo('vao-da-orelha', mergulho=0, tampa=.4, pts=[(*P(.018, .014), .010, .010, .010, .010), (*P(.045, .010), .024, .016, .0225, .0215), (*P(.080, .008, .002), .026, .016, .0265, .025), (*P(.115, .006, .003), .020, .011, .0200, .0195), (*P(.142, .008, .001), .012, .0055, .0095, .0095), (*P(.156, .011, -.003), .004, .002, .002, .002)], osso=os[2:], fora=fr, lat=la, k=.005, sinal=-1, passo=.006))
    m.append(fecha('orelha', k=.030)); return m

def masculino():
    return [musculo('prepucio', [(0, .835, -.02, .02, .03), (0, .838, -.10, .040, .045), (0, .868, -.18, .044, .046), (0, .92, -.26, .032, .042)], ['barriga', 'barriga', 'ubere', 'ubere'], fora=(0, -1, 0), k=.035), ovo('bolsa', (.030, .945, -.455), (.040, .050, .062), 'ubere', k=.016), ovo('bolsa-direita', (-.030, .952, -.448), (.040, .050, .062), 'ubere', k=.016), ovo('nuca', (0, 1.958, 1.0), (.036, .030, .055), 'cabeca', k=.05), ovo('raiz-da-cauda', (0, 1.345, -.668), (.034, .036, .060), 'bacia', k=.03)]

def massas(relevos=True):
    """All of them, in the order the skin takes them."""
    lados = lambda L: L + [m.espelho() for m in L]; r = [tronco(), pescoco()] + lados(tronco_massas())
    r += [q for p in (perna_frente(), perna_tras()) for q in lados(p)]; r += masculino(); r += cabeca() + lados(cabeca_lados()); o = orelha(); r += o + [m.espelho() for m in o]
    if not relevos: r = [m for m in r if m.tipo != RELEVO]
    return assenta(r)


SECO = {'antebraco', 'joelho', 'pisiforme', 'canela', 'estilo', 'suspensor', 'tendoes', 'sesamoide', 'quartela', 'casco', 'talao', 'ranilha', 'jarrete', 'calcaneo', 'aquiles', 'canela-de-tras', 'tendoes-tras', 'sesamoide-tras', 'cranio', 'queixo', 'zigoma', 'orbita', 'palpebra-de-cima', 'palpebra-de-baixo', 'concha'}
def seco(L, M, v):
    """How near the skin is to bone and tendon: 0 on them, 1 on the flesh."""
    S = [m for m in L if m.nome.rstrip("'").replace('-dentro', '') in SECO and m.sinal > 0 and m.tipo not in (ABRE, FECHA)]; d = Campo(S, M).mede(v); t = np.clip((d - .002) / .030, 0, 1); return t * t * (3 - 2 * t)


def esculpe(h=.004, pose='repouso', regiao=None, relevos=True, tensao=.013):
    """The horse as a model of the studio: v, f, n, c. regiao: (lo, hi) for a part alone, finer."""
    M = ESQ.quadros(POSES[pose] if isinstance(pose, str) else pose); L = massas(relevos); c = Campo(L, M); v, f, n = c.pele(h, *(regiao or (None, None)))
    w = seco(L, M, v); f3 = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); v = tensiona(v, f, .02 + .98 * w, tensao, h)
    import barro; n2 = barro.normais(v, f3, 0); n = nrm(n2 * np.minimum(w + .15, 1)[:, None] + n * np.maximum(.85 - w, 0)[:, None])
    cor = np.tile((.40, .375, .35), (len(v), 1)); casco = np.zeros(len(v))  # (the horn, darker, under the coronet: high before, low at the heels)
    for o in ('cascoE', 'cascoD', 'cascoTE', 'cascoTD'): R, t = M[o]; q = (v - t) @ R - ESQ.cab[o]; b = (np.linalg.norm(q * (1, 0, 1), axis=1) < .13) & (np.abs(q[:, 1]) < .1); casco = np.maximum(casco, b * np.clip((-.008 + .42 * (q[:, 2] - .040) - q[:, 1]) / .004 + .5, 0, 1))
    cor = cor * (1 - .34 * casco[:, None]); return dict(v=v, f=f, n=n, c=cor), M, c


def globos(M):
    """The two eyes: a wet ball, the iris dark, the pupil a lying oval (it lies level with the ground, not with the face)."""
    out = []
    for sx, nome in ((1, 'cabeca'), (-1, 'cabeca')):
        a = np.concatenate([np.linspace(0, 1.1, 90, endpoint=False), np.linspace(1.1, math.pi, 14)]); b = np.linspace(0, 2 * math.pi, 96, endpoint=False); A, B = np.meshgrid(a, b, indexing='ij'); ax = nrm(np.array([1, .02, .12])); up = nrm(np.array([0, 1, 0]) - ax * ax[1]); fr = np.cross(ax, up) * -1
        d = np.cos(A)[..., None] * ax + np.sin(A)[..., None] * (np.cos(B)[..., None] * fr + np.sin(B)[..., None] * up); q = d.reshape(-1, 3); o = OLHO; v = H(o['s'], o['t'], o['x']) + q * o['r']; w = len(b); i = (np.arange(len(a) - 1)[:, None] * w + np.arange(w)).ravel(); j = np.where((i + 1) % w == 0, i + 1 - w, i + 1); f = np.stack([i, i + w, j + w, j], 1)
        e = np.hypot((q @ fr) / .42, (q @ up) / .19); iris = np.hypot(q @ fr, q @ up); s = lambda x, m, l: np.clip((x - m) / l + .5, 0, 1)[:, None]; cor = np.array([.30, .275, .25]) * s(iris, .80, .1) + (1 - s(iris, .80, .1)) * (np.array([.022, .020, .018]) * (1 - s(e, 1, .12)) + np.array([.085, .072, .060]) * s(e, 1, .12)); n = q.copy()
        if sx < 0: v = v * (-1, 1, 1); n = n * (-1, 1, 1); f = f[:, ::-1]
        R, t = M[nome]; out.append(dict(v=v @ R.T + t, n=n @ R.T, f=f, c=cor, k=np.full(len(v), .16)))
    return out


def modelo(h=.004, pose='repouso', regiao=None, crina=True):
    """Every body of the horse, for the studio."""
    import barro; m, M, c = esculpe(h, pose, regiao); out = [m] + globos(M)
    if crina:
        import crina as cr; dono = ['torax2', 'pescoco1', 'pescoco2', 'pescoco3', 'pescoco4', 'pescoco4:.5 cabeca:.5', 'cabeca']; est = list(zip([(0, 1.480, .455), (0, 1.568, .520), (0, 1.690, .620), (0, 1.820, .736), (0, 1.924, .858), (0, 1.972, .953), (0, 1.985, 1.015)], dono)); cab = {o[0]: o[2] for o in OSSOS}
        P = cr.crina(c, M, est, H) + cr.cauda(c, M, [('cauda%d' % i, cab['cauda%d' % i]) for i in range(1, 6)])
        for v, f in P: f3 = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); out.append(dict(v=v, f=f, n=barro.normais(v, f3), c=np.tile(cr.COR, (len(v), 1))))
    return out


# ================================================================================================================ looking
VER = {'perfil': dict(giro=90, alto=0, campo=2.32, alvo=(0, 1.03, .22), w=1000, h=940), 'outro-perfil': dict(giro=-90, alto=0, campo=2.32, alvo=(0, 1.03, .22), w=1000, h=940), 'tres-quartos': dict(giro=48, alto=4, campo=2.32, alvo=(0, 1.02, .15), w=940, h=940), 'frente': dict(giro=0, alto=2, campo=2.25, alvo=(0, 1.02, .2), w=640, h=940), 'costas': dict(giro=180, alto=4, campo=2.25, alvo=(0, 1.02, 0), w=640, h=940),
       'costas-meia': dict(giro=140, alto=6, campo=2.32, alvo=(0, 1.02, .1), w=940, h=940), 'de-cima': dict(giro=90, alto=75, campo=2.0, alvo=(0, 1.2, .2), w=1100, h=700), 'cabeca': dict(giro=58, alto=2, campo=.86, alvo=(.06, 1.76, 1.16), w=900, h=900), 'cabeca-perfil': dict(giro=90, alto=0, campo=.86, alvo=(.06, 1.76, 1.16), w=900, h=900), 'cabeca-frente': dict(giro=15, alto=-4, campo=.86, alvo=(.06, 1.78, 1.16), w=700, h=900),
       'pernas': dict(giro=62, alto=2, campo=1.02, alvo=(0, .45, .0), w=1300, h=860), 'pernas-perfil': dict(giro=90, alto=0, campo=1.02, alvo=(0, .45, .0), w=1400, h=860)}
if __name__ == '__main__':
    k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); r = [a for a in sys.argv[1:] if '=' not in a]; t = time.time(); m, M, c = esculpe(float(k.get('h', .004)), k.get('pose', 'repouso')); print('%d points, %d quads, %.1f s' % (len(m['v']), len(m['f']), time.time() - t)); np.savez_compressed(r[0], **m)
