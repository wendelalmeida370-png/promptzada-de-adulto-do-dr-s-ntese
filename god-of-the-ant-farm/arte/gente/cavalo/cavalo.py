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
    'bacia': {'giro': (0, 0, 2.6), 'leva': (-.012, .004, 0)}, 'pescoco1': (1.5, 3, 0), 'pescoco2': (1, 4, 0), 'pescoco3': (1, 5, 0), 'pescoco4': (0, 5, 0), 'cabeca': (4, 7, -4),
    'orelhaE1': (-14, 95, 0), 'orelhaD1': (2, 6, -4), 'femurE': (-14, 6, -1), 'tibiaE': (24, 0, 0), 'canelaTE': (-22, 0, 0), 'quartelaTE': (46, 0, 0), 'cascoTE': (18, 0, 0),
    'escapulaD': (0, 0, 0), 'umeroD': (3, 0, 0), 'antebracoD': (-7.5, 0, 0), 'canelaD': (.6, 0, 0), 'quartelaD': (3.4, 0, 0), 'cascoD': (.4, 0, 0)}}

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
    est = [ombro_a_ombro((1.455, .33), (.99, .715), PESCOCO, .150), ombro_a_ombro((1.492, .43), (1.11, .768), PESCOCO, .132), ombro_a_ombro((1.568, .520), (1.235, .795), PESCOCO, .112), ombro_a_ombro((1.690, .620), (1.36, .834), PESCOCO, .097), ombro_a_ombro((1.820, .736), (1.475, .880), PESCOCO, .087),
           ombro_a_ombro((1.924, .858), (1.578, .928), PESCOCO, .080), ombro_a_ombro((1.974, .955), (1.648, .958), PESCOCO, .077), ombro_a_ombro((1.995, 1.03), (1.705, .985), PESCOCO, .066)]
    return loft('pescoco', est, ['torax2', 'torax2:.6 pescoco1:.4', 'pescoco1', 'pescoco2', 'pescoco3', 'pescoco4', 'pescoco4:.5 cabeca:.5', 'cabeca'], k=.05)

def tronco_massas():
    """What lies on the trunk and the neck: the left side, mirrored."""
    m = []; a = m.append
    # the neck: the splenius and the rhomboid above, the long arm-to-head band, the breast-to-jaw band under it (between the two, the vein's furrow), the serratus before the blade
    a(musculo('esplenio', [(.030, 1.52, .50, .012, .04), (.052, 1.62, .635, .022, .07), (.055, 1.74, .745, .024, .075), (.050, 1.85, .855, .020, .06), (.045, 1.92, .95, .012, .035)], ['pescoco1', 'pescoco1', 'pescoco2', 'pescoco3', 'pescoco4'], k=0.06))
    a(musculo('serratil-cervical', [(.095, 1.30, .53, .02, .07), (.092, 1.42, .62, .028, .075), (.080, 1.55, .715, .022, .055), (.068, 1.66, .80, .012, .03)], ['torax2', 'pescoco1', 'pescoco2', 'pescoco3'], k=0.06))
    a(musculo('braquiocefalico', [(.064, 1.80, .955, .010, .026), (.074, 1.70, .910, .013, .042), (.084, 1.55, .845, .016, .054), (.102, 1.38, .785, .020, .064), (.126, 1.22, .742, .025, .072), (.146, 1.08, .705, .024, .066), (.146, .97, .665, .014, .045)], ['cabeca', 'pescoco4', 'pescoco3', 'pescoco2', 'pescoco1', 'torax2', 'umeroE'], fora=(1, 0, .45), k=.035))
    a(musculo('esternocefalico', [(.046, 1.70, .985, .008, .018), (.042, 1.60, .940, .012, .028), (.040, 1.45, .890, .015, .036), (.042, 1.30, .842, .018, .042), (.036, 1.16, .784, .018, .044), (.02, 1.08, .735, .012, .03)], ['cabeca', 'pescoco4', 'pescoco3', 'pescoco2', 'pescoco1', 'torax2'], fora=(.7, 0, .7), k=.03))
    # the breast: two masses, a furrow between them
    a(musculo('peitoral', [(.026, 1.15, .705, .02, .032), (.052, 1.06, .706, .038, .058), (.078, .97, .680, .044, .064), (.100, .89, .622, .034, .054), (.116, .82, .555, .014, .030)], ['torax2', 'torax2', 'torax2:.6 umeroE:.4', 'umeroE', 'antebracoE'], fora=(.25, 0, 1), k=.03))
    a(musculo('peitoral-fundo', [(.050, .87, .58, .03, .05), (.070, .842, .44, .028, .06), (.082, .838, .28, .020, .060), (.09, .845, .12, .008, .04)], 'torax2', fora=(.35, -1, 0), k=.05, lat=(1, 0, 0)))
    # the shoulder: the blade under two muscles, its spine between them, the point, the arm's three heads
    a(musculo('espadua', [(.092, 1.36, .385, .046, .10), (.122, 1.22, .430, .058, .14), (.140, 1.06, .510, .064, .150), (.142, .94, .520, .056, .115)], ['escapulaE', 'escapulaE', 'escapulaE:.5 umeroE:.5', 'umeroE'], k=.06))
    a(musculo('supraespinal', [(.085, 1.40, .445, .010, .022), (.112, 1.30, .505, .024, .038), (.136, 1.18, .575, .030, .042), (.152, 1.07, .650, .028, .038), (.158, 1.00, .695, .018, .028)], 'escapulaE', fora=(1, .15, .25), k=0.04))
    a(musculo('infraespinal', [(.098, 1.40, .355, .010, .030), (.128, 1.30, .400, .026, .046), (.152, 1.18, .470, .032, .046), (.172, 1.07, .560, .028, .036), (.178, 1.00, .635, .016, .026)], 'escapulaE', fora=(1, .2, 0), k=0.035))
    a(ovo('ponta-do-ombro', (.150, 1.005, .688), (.036, .050, .040), 'umeroE', k=.05))
    a(musculo('deltoide', [(.158, 1.24, .425, .010, .018), (.178, 1.14, .465, .020, .034), (.192, 1.04, .520, .022, .034), (.190, .95, .570, .012, .022)], ['escapulaE', 'escapulaE', 'umeroE', 'umeroE'], k=0.03))
    a(musculo('triceps-longo', [(.128, 1.335, .285, .012, .035), (.160, 1.22, .325, .036, .072), (.180, 1.08, .385, .046, .078), (.178, .96, .425, .038, .056), (.160, .865, .432, .018, .026)], ['escapulaE', 'escapulaE', 'escapulaE:.5 umeroE:.5', 'umeroE', 'antebracoE'], k=0.04))
    a(musculo('triceps-lateral', [(.186, 1.045, .555, .010, .020), (.198, .985, .510, .026, .040), (.192, .92, .468, .026, .036), (.170, .862, .440, .014, .020)], ['umeroE', 'umeroE', 'umeroE', 'antebracoE'], k=0.025))
    a(musculo('braquial', [(.165, .985, .655, .03, .042), (.160, .92, .610, .034, .044), (.150, .86, .565, .026, .038), (.145, .80, .54, .012, .02)], ['umeroE', 'umeroE', 'antebracoE', 'antebracoE'], fora=(.5, 0, 1), k=0.04))
    # the back: the long muscle beside the spine, the haunch's hump, the hip's point and the hollow before it
    a(musculo('longuissimo', [(.075, 1.405, .24, .018, .05), (.085, 1.368, .10, .034, .065), (.090, 1.358, -.04, .040, .068), (.095, 1.372, -.18, .044, .070), (.095, 1.400, -.30, .042, .066), (.085, 1.41, -.42, .03, .05)], ['torax2', 'torax1', 'lombar3', 'lombar2', 'lombar1', 'bacia'], fora=(.25, 1, 0), k=0.08))
    a(musculo('gluteo', [(.105, 1.385, -.20, .020, .05), (.125, 1.375, -.31, .058, .085), (.140, 1.335, -.42, .078, .105), (.152, 1.265, -.52, .074, .095), (.165, 1.19, -.585, .040, .055)], ['lombar1', 'bacia', 'bacia', 'bacia', 'femurE'], fora=(.75, .75, -.1), k=0.07))
    a(corda('ponta-da-anca', [(.170, 1.392, -.318, .020), (.214, 1.352, -.296, .025), (.232, 1.318, -.284, .023), (.226, 1.288, -.286, .018)], 'bacia', k=0.05))
    a(musculo('tensor-da-fascia', [(.220, 1.29, -.295, .014, .030), (.214, 1.19, -.325, .024, .062), (.206, 1.07, -.348, .024, .072), (.198, .97, -.345, .014, .050)], ['bacia', 'femurE', 'femurE', 'tibiaE'], k=.045))
    a(musculo('coxa-base', [(.100, 1.27, -.49, .074, .150), (.124, 1.12, -.49, .086, .175), (.138, .99, -.455, .068, .140), (.148, .90, -.415, .046, .090)], ['bacia', 'femurE', 'femurE', 'tibiaE'], k=.05))
    a(ovo('trocanter', (.200, 1.19, -.560), (.030, .045, .045), 'femurE', k=0.06))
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
    a(musculo('joelho', mergulho=0, pts=[f(.500, .116, .492, .034, .030, .036, .034, 2.6), f(.475, .116, .493, .039, .030, .040, .038, 3.), f(.450, .115, .493, .040, .029, .039, .037, 3.2), f(.425, .115, .494, .037, .028, .038, .036, 3.), f(.402, .114, .496, .028, .022, .030, .029, 2.5), f(.375, .113, .498, .016, .013, .018, .018, 2.1)], osso=['antebracoE', 'antebracoE:.5 canelaE:.5', 'canelaE', 'canelaE', 'canelaE', 'canelaE'], fora=(0, 0, 1), k=0.022))
    a(musculo('atras-do-joelho', [(.117, .51, .458, .020, .022), (.117, .47, .455, .023, .024), (.116, .43, .456, .020, .022), (.115, .40, .460, .016, .02)], ['antebracoE', 'antebracoE:.5 canelaE:.5', 'canelaE', 'canelaE'], k=.016))
    a(corda('pisiforme', [(.121, .482, .447, .011), (.123, .468, .432, .0145), (.120, .450, .434, .012)], 'antebracoE:.5 canelaE:.5', k=0.028))
    # the cannon: the bone, the two splints, the suspensory, the tendons standing off behind it
    a(musculo('canela', mergulho=0, pts=[f(.40, .114, .498, .023, .017, .025, .025), f(.35, .113, .499, .020, .015, .0215, .0215), f(.29, .112, .499, .0195, .015, .0215, .0215), f(.25, .112, .498, .021, .017, .025, .025), f(.215, .112, .494, .027, .022, .031, .031, 2.3), f(.195, .112, .500, .022, .02, .026, .026)], osso=['canelaE'] * 5 + ['quartelaE'], fora=(0, 0, 1), k=0.02))
    a(corda('estilo', [(.130, .42, .484, .009), (.1295, .37, .482, .007), (.128, .31, .482, .0045), (.124, .27, .484, .002)], 'canelaE', k=.010)); a(corda('estilo-dentro', [(.098, .42, .484, .009), (.0985, .37, .482, .007), (.100, .31, .482, .0045), (.104, .27, .484, .002)], 'canelaE', k=.010))
    a(musculo('veu-da-canela', [(.113, .40, .474, .0165, .030), (.112, .33, .472, .0145, .028), (.112, .26, .472, .0155, .028), (.112, .222, .474, .020, .028)], ['canelaE'] * 3 + ['canelaE:.5 quartelaE:.5'], k=.008))
    a(musculo('suspensor', [(.113, .39, .470, .013, .014), (.112, .33, .467, .012, .010), (.112, .27, .467, .013, .010), (.112, .235, .468, .018, .012)], 'canelaE', k=0.02))
    a(musculo('tendoes', [(.114, .455, .446, .015, .012), (.113, .40, .447, .0155, .012), (.112, .34, .447, .0145, .0125), (.112, .28, .446, .0155, .0125), (.112, .235, .448, .020, .013), (.112, .203, .464, .018, .012), (.112, .175, .492, .012, .008)], ['antebracoE:.5 canelaE:.5', 'canelaE', 'canelaE', 'canelaE', 'canelaE', 'quartelaE', 'quartelaE'], k=0.012))
    a(ovo('boleto', (.112, .220, .488), (.0345, .033, .031), 'canelaE:.5 quartelaE:.5', k=.024))
    a(ovo('sesamoide', (.128, .222, .462), (.014, .020, .017), 'canelaE:.5 quartelaE:.5', k=.010)); a(ovo('sesamoide-dentro', (.096, .222, .462), (.014, .020, .017), 'canelaE:.5 quartelaE:.5', k=.010)); a(ovo('esporao', (.112, .193, .452), (.012, .013, .010), 'quartelaE', k=.010))
    m += pe('F'); return m

def pe(q):
    """The pastern and the hoof, fore (F) or hind (T)."""
    T = q == 'T'; A = ARTIC; suf = 'TE' if T else 'E'; b, c = np.array(A['quartela' + ('T' if T else '')]), np.array(A['casco' + ('T' if T else '')]); m = []; a = m.append; d = c - b; at = lambda t, dz=0., dy=0.: tuple(b + d * t + (0, dy, dz)); q1, q2 = 'quartela' + suf, 'casco' + suf; n = nrm((0, -d[2], d[1])) * -1
    a(musculo('quartela', mergulho=0, pts=[(*at(.0), .027, .028, .030, .030), (*at(.22), .026, .0275, .0290, .0290), (*at(.5), .0255, .026, .0300, .0300), (*at(.75), .028, .029, .035, .035), (*at(1.0), .031, .032, .040, .040)], osso=[q1, q1, q1, q1, q2], fora=(0, .8, .6), k=0.024))
    z, x = c[2], c[0]; w = .94 if T else 1.
    est = [(0., .035, .073, .066, .0625, .061, 2.15), (.03, .025, .059, .060, .0575, .056, 2.15), (.06, .014, .047, .050, .052, .051, 2.1), (.080, .006, .038, .040, .0475, .0465, 2.1), (.089, .002, .030, .032, .040, .040, 2.)]; Zf = (0, 0, 1)
    a(loft('casco', [((x, y, z + dz), X, Zf, quadrantes(F, B, L * w, M * w, e)) for y, dz, F, B, L, M, e in est], q2, k=.006, passo=.006))
    a(ovo('talao', (x + .022 * w, .050, z - .016), (.022, .030, .024), q2, k=.024)); a(ovo('talao-dentro', (x - .022 * w, .050, z - .016), (.022, .030, .024), q2, k=.024))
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
    a(musculo('veu-da-canela-de-tras', [(.118, .42, -.670, .018, .032), (.118, .34, -.671, .015, .029), (.118, .265, -.671, .016, .029), (.118, .230, -.668, .020, .028)], ['canelaTE'] * 3 + ['canelaTE:.5 quartelaTE:.5'], k=.008))
    a(musculo('suspensor-tras', [(.118, .41, -.672, .013, .013), (.118, .34, -.676, .012, .010), (.118, .28, -.676, .013, .010), (.118, .245, -.674, .018, .012)], 'canelaTE', k=0.02))
    a(musculo('tendoes-tras', [(.118, .47, -.690, .015, .012), (.118, .41, -.695, .0155, .012), (.118, .35, -.696, .0145, .0125), (.118, .29, -.696, .0155, .0125), (.118, .245, -.693, .020, .013), (.118, .212, -.676, .018, .012), (.118, .183, -.646, .012, .008)], ['canelaTE'] * 5 + ['quartelaTE'] * 2, k=0.012))
    a(ovo('boleto-tras', (.118, .230, -.646), (.0345, .034, .032), 'canelaTE:.5 quartelaTE:.5', k=.024))
    a(ovo('sesamoide-tras', (.134, .231, -.678), (.014, .020, .017), 'canelaTE:.5 quartelaTE:.5', k=.010)); a(ovo('sesamoide-tras-dentro', (.102, .231, -.678), (.014, .020, .017), 'canelaTE:.5 quartelaTE:.5', k=.010)); a(ovo('esporao-tras', (.118, .202, -.688), (.012, .013, .010), 'quartelaTE', k=.010))
    m += pe('T'); return m

def cabeca():
    m = []; a = m.append
    a(loft('cranio', [cab(-.018, -.10, [(0, -.012), (.022, -.016), (.040, -.045), (.047, -.10), (.040, -.15), (.022, -.185), (0, -.19)]), cab(.05, -.10, [(0, .012), (.030, .007), (.054, -.018), (.065, -.06), (.068, -.11), (.064, -.165), (.050, -.205), (0, -.215)]),
        cab(.12, -.11, [(0, .020), (.034, .014), (.060, -.006), (.074, -.040), (.076, -.09), (.076, -.16), (.070, -.215), (.050, -.245), (0, -.23)]), cab(.18, -.11, [(0, .021), (.040, .015), (.072, -.006), (.088, -.032), (.084, -.075), (.080, -.15), (.074, -.21), (.052, -.25), (0, -.222)]),
        cab(.24, -.10, [(0, .018), (.044, .011), (.080, -.010), (.092, -.036), (.084, -.075), (.077, -.12), (.074, -.175), (.062, -.222), (.042, -.240), (0, -.205)]), cab(.30, -.09, [(0, .012), (.038, .003), (.066, -.018), (.079, -.045), (.078, -.078), (.068, -.12), (.062, -.165), (.046, -.205), (0, -.185)]),
        cab(.36, -.08, [(0, .005), (.031, -.003), (.052, -.024), (.063, -.052), (.064, -.082), (.053, -.112), (.047, -.150), (.034, -.175), (0, -.165)]), cab(.42, -.07, [(0, .0), (.025, -.008), (.041, -.028), (.049, -.056), (.051, -.084), (.045, -.112), (.038, -.130), (0, -.136)]),
        cab(.47, -.07, [(0, -.004), (.021, -.012), (.035, -.033), (.043, -.062), (.046, -.090), (.043, -.114), (.034, -.127), (0, -.130)]), cab(.515, -.075, [(0, -.011), (.022, -.018), (.040, -.040), (.050, -.068), (.050, -.094), (.044, -.114), (.032, -.126), (0, -.129)]),
        cab(.55, -.08, [(0, -.027), (.022, -.034), (.041, -.054), (.047, -.077), (.045, -.099), (.037, -.115), (.025, -.123), (0, -.126)]), cab(.572, -.09, [(0, -.050), (.020, -.055), (.033, -.071), (.037, -.090), (.033, -.106), (.022, -.117), (0, -.121)]), cab(.586, -.096, [(0, -.078), (.010, -.080), (.017, -.090), (.016, -.103), (.009, -.110), (0, -.112)])],
        ['cabeca'] * 9 + ['cabeca:.4 focinho:.6'] + ['focinho'] * 3, k=.022, passo=.010))
    a(abre('queixada'))
    a(loft('queixo', [cab(.30, -.14, [(0, -.10), (.030, -.105), (.045, -.145), (.038, -.188), (0, -.186)]), cab(.36, -.14, [(0, -.095), (.034, -.105), (.045, -.142), (.038, -.182), (.016, -.192), (0, -.176)]), cab(.42, -.14, [(0, -.095), (.033, -.103), (.040, -.137), (.032, -.172), (.014, -.180), (0, -.172)]), cab(.47, -.138, [(0, -.10), (.029, -.108), (.036, -.135), (.028, -.160), (0, -.167)]),
        cab(.503, -.135, [(0, -.10), (.026, -.108), (.033, -.133), (.027, -.152), (0, -.158)]), cab(.53, -.138, [(0, -.105), (.026, -.112), (.034, -.136), (.029, -.158), (0, -.168)]), cab(.553, -.137, [(0, -.111), (.022, -.116), (.029, -.135), (.024, -.154), (0, -.161)]), cab(.569, -.134, [(0, -.118), (.012, -.121), (.018, -.133), (.012, -.145), (0, -.148)])], ['mandibula'] * 8, k=.01, passo=.010))
    a(fecha('queixada', k=.005))
    return m

def cabeca_lados():
    m = []; a = m.append; G = H(.247, -.057, .077)
    a(ovo('masseter', H(.215, -.150, .044), (.105, .088, .050), 'cabeca:.5 mandibula:.5', eixos=[Hd, Hn, X], k=0.035))
    a(corda('zigoma', [(*H(.085, -.052, .068), .010), (*H(.13, -.046, .082), .0105), (*H(.18, -.038, .091), .0105), (*H(.215, -.026, .090), .0115), (*H(.250, -.024, .087), .011), (*H(.285, -.038, .080), .010)], 'cabeca', k=0.03))
    a(corda('zigoma-baixo', [(*H(.18, -.050, .090), .010), (*H(.22, -.084, .087), .010), (*H(.26, -.092, .083), .010), (*H(.30, -.086, .076), .009)], 'cabeca', k=0.03))
    a(relevo('oco-do-olho', [H(.155, -.012, .07), H(.185, -.012, .072)], 'cabeca', h=-.009, w=.018, proj=-Hn - .7 * np.array(X)))
    # the eye: the socket, the lids over the globe (the globe itself is a body apart), the opening between them
    a(ovo('palpebras', G, (.0262, .0250, .0250), 'palpebraE', eixos=[Hd, Hn, X], k=0.014))
    a(relevo('crista-facial', [(*H(.285, -.082, .075), .002, .008), (*H(.32, -.086, .07), .0055, .008), (*H(.365, -.088, .064), .0060, .008), (*H(.40, -.088, .055), .001, .009)], 'cabeca', proj=-np.array(X)))
    return m

def orelha():
    """A leaf rolled into a horn: the shell, and what is taken out of it."""
    b = H(.052, -.002, .046); up = nrm(-.50 * Hd + .80 * Hn + np.array([.16, 0, 0])); fr = nrm(np.array([.55, .0, .85])); fr = nrm(fr - up * (fr @ up)); la = np.cross(up, fr); la *= np.sign(la[0]); m = []
    P = lambda l, f=0., s=0.: b + up * l + fr * f + la * s; os = ['cabeca:.5 orelhaE1:.5', 'orelhaE1', 'orelhaE1', 'orelhaE1:.5 orelhaE2:.5', 'orelhaE2', 'orelhaE2', 'orelhaE2']
    m.append(abre('orelha')); m.append(musculo('concha', mergulho=0, tampa=.4, pts=[(*P(-.012, .0), .024, .024, .024, .024), (*P(.015, .0), .024, .025, .026, .026), (*P(.045, -.002), .022, .024, .0315, .0305), (*P(.080, -.003, .002), .018, .021, .0325, .031), (*P(.115, -.002, .003), .012, .015, .0245, .024), (*P(.142, .003, .001), .007, .008, .0125, .0125), (*P(.158, .008, -.003), .003, .003, .004, .004)], osso=os, fora=fr, lat=la, k=.01, passo=.006))
    m.append(musculo('vao-da-orelha', mergulho=0, tampa=.4, pts=[(*P(.018, .014), .010, .010, .010, .010), (*P(.045, .010), .024, .016, .0225, .0215), (*P(.080, .008, .002), .026, .016, .0265, .025), (*P(.115, .006, .003), .020, .011, .0200, .0195), (*P(.142, .008, .001), .012, .0055, .0095, .0095), (*P(.156, .011, -.003), .004, .002, .002, .002)], osso=os[1:], fora=fr, lat=la, k=.005, sinal=-1, passo=.006))
    m.append(fecha('orelha', k=.016)); return m

def masculino():
    return [musculo('prepucio', [(0, .835, -.02, .02, .03), (0, .838, -.10, .040, .045), (0, .868, -.18, .044, .046), (0, .92, -.26, .032, .042)], ['barriga', 'barriga', 'ubere', 'ubere'], fora=(0, -1, 0), k=.035), ovo('bolsa', (.030, .945, -.455), (.040, .050, .062), 'ubere', k=.016), ovo('bolsa-direita', (-.030, .952, -.448), (.040, .050, .062), 'ubere', k=.016), ovo('raiz-da-cauda', (0, 1.345, -.668), (.034, .036, .060), 'bacia', k=.03)]

def massas(relevos=True):
    """All of them, in the order the skin takes them."""
    lados = lambda L: L + [m.espelho() for m in L]; r = [tronco(), pescoco()] + lados(tronco_massas())
    r += [q for p in (perna_frente(), perna_tras()) for q in lados(p)]; r += masculino(); r += cabeca() + lados(cabeca_lados()); o = orelha(); r += o + [m.espelho() for m in o]
    if not relevos: r = [m for m in r if m.tipo != RELEVO]
    return assenta(r)


SECO = {'antebraco', 'joelho', 'pisiforme', 'canela', 'estilo', 'suspensor', 'tendoes', 'sesamoide', 'quartela', 'casco', 'talao', 'ranilha', 'jarrete', 'calcaneo', 'aquiles', 'canela-de-tras', 'tendoes-tras', 'sesamoide-tras', 'cranio', 'queixo', 'zigoma', 'palpebras', 'concha', 'ponta-da-anca', 'patela'}
def seco(L, M, v):
    """How near the skin is to bone and tendon: 0 on them, 1 on the flesh."""
    S = [m for m in L if m.nome.rstrip("'").replace('-dentro', '') in SECO and m.sinal > 0 and m.tipo not in (ABRE, FECHA)]; d = Campo(S, M).mede(v); t = np.clip((d - .002) / .030, 0, 1); return t * t * (3 - 2 * t)


def esculpe(h=.004, pose='repouso', regiao=None, relevos=True, tensao=.013):
    """The horse as a model of the studio: v, f, n, c. regiao: (lo, hi) for a part alone, finer."""
    M = ESQ.quadros(POSES[pose] if isinstance(pose, str) else pose); L = massas(relevos); c = Campo(L, M); v, f, n = c.pele(h, *(regiao or (None, None)))
    w = seco(L, M, v); f3 = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); v = tensiona(v, f, .02 + .98 * w, tensao, h)
    import barro; n2 = barro.normais(v, f3, 0); n = nrm(n2 * np.minimum(w + .15, 1)[:, None] + n * np.maximum(.85 - w, 0)[:, None])
    cor = np.tile((.40, .375, .35), (len(v), 1)); return dict(v=v, f=f, n=n, c=cor), M, c


# ================================================================================================================ looking
VER = {'perfil': dict(giro=90, alto=0, campo=2.32, alvo=(0, 1.03, .22), w=1000, h=940), 'outro-perfil': dict(giro=-90, alto=0, campo=2.32, alvo=(0, 1.03, .22), w=1000, h=940), 'tres-quartos': dict(giro=48, alto=4, campo=2.32, alvo=(0, 1.02, .15), w=940, h=940), 'frente': dict(giro=0, alto=2, campo=2.25, alvo=(0, 1.02, .2), w=640, h=940), 'costas': dict(giro=180, alto=4, campo=2.25, alvo=(0, 1.02, 0), w=640, h=940),
       'costas-meia': dict(giro=140, alto=6, campo=2.32, alvo=(0, 1.02, .1), w=940, h=940), 'de-cima': dict(giro=90, alto=75, campo=2.0, alvo=(0, 1.2, .2), w=1100, h=700), 'cabeca': dict(giro=58, alto=2, campo=.86, alvo=(.06, 1.76, 1.16), w=900, h=900), 'cabeca-perfil': dict(giro=90, alto=0, campo=.86, alvo=(.06, 1.76, 1.16), w=900, h=900), 'cabeca-frente': dict(giro=15, alto=-4, campo=.86, alvo=(.06, 1.78, 1.16), w=700, h=900),
       'pernas': dict(giro=62, alto=2, campo=1.02, alvo=(0, .45, .0), w=1300, h=860), 'pernas-perfil': dict(giro=90, alto=0, campo=1.02, alvo=(0, .45, .0), w=1400, h=860)}
if __name__ == '__main__':
    k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); r = [a for a in sys.argv[1:] if '=' not in a]; t = time.time(); m, M, c = esculpe(float(k.get('h', .004)), k.get('pose', 'repouso')); print('%d points, %d quads, %.1f s' % (len(m['v']), len(m['f']), time.time() - t)); np.savez_compressed(r[0], **m)
