# cavalo: a light riding horse of the ancient world, a stallion of eight years, 1.48 m at the withers — the bones, the masses that hang from them, the
# skin over all. Metres, +y up, the head toward +z, the animal's left at +x, the ground at y = 0. The numbers are ours, written from the published
# proportions (the head's length, 0.58, is the measure); medidas.py holds them against the ruler.
#   python arte/gente/cavalo/cavalo.py SAIDA.npz [h=.003] [pose=repouso|quadrado] [crina=1] [pele=290000 (triangles of the skin; 0: as it was made)] [m=30 so=13 (the hair: strands to a lock, stations to a strand)]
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
    'escapula': (.085, 1.40, .385), 'umero': (.150, .985, .655), 'antebraco': (.142, .815, .478), 'canela': (.116, .446, .492), 'quartela': (.112, .180, .490), 'casco': (.112, .086, .560), 'ponta': (.112, .0, .664),
    'femur': (.125, 1.165, -.575), 'tibia': (.178, .872, -.402), 'canelaT': (.118, .522, -.640), 'quartelaT': (.118, .187, -.645), 'cascoT': (.120, .086, -.577), 'pontaT': (.120, .0, -.476)}

RABO = [(0, 1.345, -.655), (0, 1.300, -.745), (0, 1.160, -.797), (0, .950, -.806), (0, .720, -.808), (0, .490, -.806), (0, .245, -.800)]  # (the dock is the first two and a half; the rest is hair, that swings by itself)
PENDE = [('torax2', (-.036, 1.515, .387)), ('pescoco2', (-.055, 1.745, .658)), ('pescoco4', (-.050, 1.970, .967)), ('pescoco2', (.055, 1.700, .621))]  # (where the mane is hung: three places on the right, each in two reaches, crina1 to 3 and 4 to 6; one on the left, crinaE)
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
    pai = 'bacia'
    for i in range(6): o.append(('cauda%d' % (i + 1), pai, RABO[i], RABO[i + 1])); pai = 'cauda%d' % (i + 1)
    o += [('barriga', 'lombar3', (0, .95, 0), (0, .82, 0)), ('costelas', 'torax1', (0, 1.1, .1), (0, 1.1, -.1)), ('papada', 'pescoco2', (0, 1.4, .8), (0, 1.3, .8)), ('corcova', 'torax2', (0, 1.4, .4), (0, 1.48, .4)), ('ubere', 'bacia', (0, .98, -.42), (0, .9, -.4)),
          ('flancoE', 'lombar2', (.2, 1.1, -.28), (.2, 1., -.3)), ('flancoD', 'lombar2', (-.2, 1.1, -.28), (-.2, 1., -.3)), ('ombroE', 'umeroE', (.17, 1.05, .42), (.17, .9, .45)), ('ombroD', 'umeroD', (-.17, 1.05, .42), (-.17, .9, .45)), ('coxaE', 'femurE', (.19, 1.1, -.55), (.18, .95, -.5)), ('coxaD', 'femurD', (-.19, 1.1, -.55), (-.18, .95, -.5))]
    cai = lambda p, d: (p[0] * (1 + .5 * d), p[1] - d, p[2])
    for i in range(6): b, p = PENDE[i % 3]; o.append(('crina%d' % (i + 1), b, p, cai(p, .24 if i > 2 else .11)))
    o += [('topete1', 'cabeca', H(.02, .02), H(.12, .03)), ('topete2', 'topete1', H(.12, .03), H(.22, .03)), ('sela', 'torax1', (0, 1.41, .12), (0, 1.41, 0)), ('arreio', 'torax2', (0, 1.0, .7), (0, .95, .7)), ('crinaE', PENDE[3][0], PENDE[3][1], cai(PENDE[3][1], .24))]
    return o
OSSOS = _ossos(); assert len(OSSOS) == 72, len(OSSOS); ESQ = Esqueleto(OSSOS)
ANCORAS = {'boca': ('cabeca', H(.47, -.128)), 'garganta': ('pescoco4', (0, 1.66, .95)), 'nuca': ('cabeca', H(0, .01)), 'cernelha': ('torax2', (0, 1.48, .42)), 'dorso': ('torax1', (0, 1.40, .0)), 'garupa': ('bacia', (0, 1.47, -.36)), 'sela': ('sela', (0, 1.41, .1)), 'peitoral': ('torax2', (0, 1.03, .72)), 'canga': ('torax2', (0, 1.50, .47)),
           'coleira': ('pescoco2', (0, 1.5, .73)), 'solaFE': ('cascoE', (.112, 0, .625)), 'solaFD': ('cascoD', (-.112, 0, .625)), 'solaTE': ('cascoTE', (.12, 0, -.505)), 'solaTD': ('cascoTD', (-.12, 0, -.505)), 'olhoE': ('cabeca', H(.245, -.058, .098)), 'olhoD': ('cabeca', H(.245, -.058, -.098))}

# the moment: at rest, the weight on three legs, the left hind foot on its toe, the head a little to the left, the left ear back
POSES = {'quadrado': {}, 'repouso': {
    'pescoco1': (1.5, 3, 0), 'pescoco2': (1, 4, 0), 'pescoco3': (1, 5, 0), 'pescoco4': (0, 5, 0), 'cabeca': (4, 7, -4), 'orelhaE1': (-14, 95, 0), 'orelhaD1': (2, 6, -4),
    # (trunk and legs as passo.js has them when it rests: the left haunch let go, that hoof on its toe a hand's breadth ahead, the weight on the right)
    'raiz': {'giro': (-1, 0, 2.1), 'leva': (-0.03, -0.007, 0)}, 'bacia': (0, 0, 6.5), 'lombar1': (0, 0, -3.4), 'lombar2': (0, 0, -1.7), 'lombar3': (0, 0, -0.9), 'torax1': (0, 0, -0.4), 'escapulaE': (-0.1, 0, 0), 'umeroE': (0.4, 0, 8.4),
    'antebracoE': (-3, 0, 0), 'quartelaE': (-0.9, 0, 0), 'cascoE': (4.6, 0, -4.1), 'escapulaD': {'giro': (1.7, 0, 0), 'leva': (0, 0.002, 0.004)}, 'umeroD': (-5.2, -0.6, 8.3), 'antebracoD': (8, 0, 0), 'quartelaD': (-0.9, 0, 0), 'cascoD': (-2.6, 0, -4),
    'femurE': (-15.3, 2.4, -9.2), 'tibiaE': (11.4, 0, 0), 'canelaTE': (-12.2, 0, 0), 'quartelaTE': (39.8, 0, 0), 'cascoTE': (10.4, 0.1, 0.2), 'femurD': (-1.2, 0.1, -7.6), 'tibiaD': (7.3, 0, 0), 'canelaTD': (-7.5, 0, 0), 'quartelaTD': (-0.2, 0, 0),
    'cascoTD': (2.6, 0, -1), 'cauda1': (0, 0, -3.6), 'cauda2': (0, 0, -5)}}  # (the haunch drops, the tail hangs plumb)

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
    est = [corpo(.665, 1.27, .90, .115, 1.05, 1.8, 2), corpo(.60, 1.42, .85, .150, 1.03, 1.6, 2), corpo(.50, 1.480, .822, .172, 1.02, 1.35, 1.9), corpo(.42, 1.512, .813, .186, 1.02, 1.15, 1.8), corpo(.31, 1.529, .807, .220, 1.04, 1.18, 1.8), corpo(.22, 1.528, .806, .240, 1.05, 1.27, 1.85), corpo(.12, 1.506, .810, .254, 1.07, 1.5, 1.9), corpo(.0, 1.473, .826, .265, 1.08, 1.85, 1.95),
           corpo(-.11, 1.452, .856, .266, 1.09, 2.1, 2), corpo(-.22, 1.456, .920, .248, 1.13, 2.15, 2), corpo(-.32, 1.465, .985, .225, 1.18, 2.05, 2), corpo(-.42, 1.466, 1.00, .210, 1.22, 1.85, 2), corpo(-.54, 1.434, 1.06, .172, 1.24, 1.85, 2), corpo(-.64, 1.368, 1.12, .11, 1.25, 2, 2), corpo(-.705, 1.30, 1.18, .05, 1.24, 2, 2)]
    ch = lambda z: 'torax2' if z > .4 else 'torax2:%.2f torax1:%.2f' % ((z - .1) / .3, (.4 - z) / .3) if z > .1 else 'torax1' if z > 0 else 'lombar3:%.2f torax1:%.2f' % (-z / .12, 1 + z / .12) if z > -.12 else 'lombar2' if z > -.24 else 'lombar1:.6 bacia:.4' if z > -.33 else 'bacia'
    return loft('tronco', est, [ch(e[0][2]) for e in est])

PESCOCO = [(0, 1), (.17, .985), (.28, .90), (.44, .62), (.69, .22), (.92, -.16), (1, -.42), (.94, -.66), (.73, -.85), (.42, -.965), (0, -1)]
def pescoco():
    est = [ombro_a_ombro((1.476, .33), (1.004, .686), PESCOCO, .146), ombro_a_ombro((1.500, .44), (1.128, .745), PESCOCO, .114), ombro_a_ombro((1.554, .530), (1.262, .768), PESCOCO, .090), ombro_a_ombro((1.706, .614), (1.393, .811), PESCOCO, .077), ombro_a_ombro((1.846, .727), (1.514, .850), PESCOCO, .073),
           ombro_a_ombro((1.944, .852), (1.646, .892), PESCOCO, .067), ombro_a_ombro((1.982, .950), (1.752, .920), PESCOCO, .064), ombro_a_ombro((1.968, 1.014), (1.775, .974), PESCOCO, .058)]
    return loft('pescoco', est, ['torax2', 'torax2:.6 pescoco1:.4', 'pescoco1', 'pescoco2', 'pescoco3', 'pescoco4', 'pescoco4:.5 cabeca:.5', 'cabeca'], k=.085)

def tronco_massas():
    """What lies on the trunk and the neck: the left side, mirrored."""
    m = []; a = m.append
    # the neck: the splenius and the rhomboid above, the long arm-to-head band, the breast-to-jaw band under it (between the two, the vein's furrow), the serratus before the blade
    a(musculo('esplenio', [(.016, 1.455, .455, .010, .035), (.030, 1.555, .555, .018, .065), (.037, 1.655, .645, .022, .082), (.037, 1.76, .738, .022, .085), (.034, 1.87, .850, .018, .07), (.034, 1.93, .95, .010, .040)], ['torax2', 'pescoco1', 'pescoco1:.5 pescoco2:.5', 'pescoco2:.5 pescoco3:.5', 'pescoco3:.5 pescoco4:.5', 'pescoco4'], k=.10))
    a(musculo('serratil-cervical', [(.090, 1.30, .53, .02, .07), (.070, 1.42, .62, .026, .080), (.052, 1.55, .715, .020, .062), (.045, 1.66, .80, .012, .04)], ['torax2', 'pescoco1', 'pescoco2', 'pescoco3'], k=.10))
    a(musculo('braquiocefalico', [(.056, 1.86, .985, .010, .022), (.055, 1.72, .915, .013, .040), (.057, 1.56, .848, .014, .052), (.072, 1.39, .785, .018, .060), (.100, 1.22, .740, .024, .066), (.130, 1.09, .698, .024, .060), (.140, .98, .656, .014, .044)], ['cabeca', 'pescoco4', 'pescoco3', 'pescoco2', 'pescoco1', 'torax2', 'umeroE'], fora=(1, 0, .45), k=.055))
    a(musculo('esternocefalico', [(.044, 1.735, .968, .007, .014), (.036, 1.635, .917, .013, .028), (.034, 1.475, .869, .020, .042), (.031, 1.32, .820, .022, .044), (.025, 1.17, .766, .016, .034), (.014, 1.08, .722, .008, .020)], ['cabeca', 'pescoco4', 'pescoco3', 'pescoco2', 'pescoco1', 'torax2'], fora=(.7, 0, .7), k=.055))
    a(relevo('sulco-da-jugular', [(.056, 1.68, .930, -.0004, .010), (.056, 1.59, .893, -.0045, .011), (.056, 1.47, .850, -.0070, .012), (.062, 1.35, .812, -.0060, .012), (.075, 1.22, .772, -.0006, .012)], ['pescoco4', 'pescoco3', 'pescoco2', 'pescoco1', 'torax2'], proj=(-1, 0, -.5)))
    a(corda('traqueia', [(0, 1.755, .928, .025), (0, 1.635, .884, .028), (0, 1.485, .838, .029), (0, 1.33, .786, .030), (0, 1.18, .724, .030), (0, 1.07, .655, .027)], ['pescoco4', 'pescoco4', 'pescoco3', 'pescoco2', 'pescoco1', 'torax2'], k=.045))
    a(musculo('parotida', [(.052, 1.880, .978, .008, .026), (.050, 1.81, .964, .013, .038), (.042, 1.735, .955, .014, .038), (.028, 1.67, .940, .010, .030)], 'cabeca:.5 pescoco4:.5', k=.04))
    a(musculo('asa-do-atlas', [(.040, 1.945, 1.005, .006, .016), (.052, 1.915, .985, .013, .020), (.055, 1.880, .968, .012, .018), (.046, 1.850, .955, .004, .012)], 'cabeca:.4 pescoco4:.6', k=.035))
    a(ovo('peito-base', (0, 1.02, .612), (.135, .150, .090), 'torax2', k=.05))
    # the breast: two masses, a furrow between them
    a(ovo('manubrio', (0, 1.075, .698), (.016, .030, .016), 'torax2', k=.030))
    a(ovo('fossa-da-jugular', (.060, 1.155, .682), (.036, .062, .034), 'torax2', k=.050))  # (where the vein goes into the breast, a hollow and not a pit)
    a(musculo('peitoral', [(.030, 1.140, .674, .016, .030), (.058, 1.070, .688, .042, .054), (.086, .990, .675, .046, .058), (.108, .910, .634, .038, .054), (.118, .835, .575, .024, .042), (.116, .76, .540, .010, .026)], ['torax2', 'torax2', 'torax2:.85 umeroE:.15', 'torax2:.65 umeroE:.35', 'torax2:.35 umeroE:.3 antebracoE:.35', 'antebracoE'], fora=(.25, 0, 1), k=.040))
    a(relevo('sulco-do-peito', [(.0, 1.10, .74, -.0010, .013), (.0, 1.04, .74, -.0090, .015), (.0, .96, .71, -.0120, .016), (.0, .88, .65, -.0040, .016)], 'torax2', proj=(0, 0, -1)))
    a(relevo('prega-do-braco', [(.112, 1.02, .72, -.0002, .014), (.126, .955, .69, -.0008, .015), (.139, .895, .64, -.0028, .013), (.146, .85, .60, -.0005, .010)], 'umeroE', proj=(0, 0, -1)))
    # the shoulder: the blade under two muscles, its spine between them, the point, the arm's three heads
    a(musculo('espadua', [(.066, 1.395, .372, .016, .05), (.090, 1.33, .392, .038, .10), (.122, 1.22, .430, .058, .14), (.140, 1.06, .510, .064, .150), (.142, .94, .520, .056, .115)], ['escapulaE', 'escapulaE', 'escapulaE', 'escapulaE:.5 umeroE:.5', 'umeroE'], k=.085))
    a(musculo('supraespinal', [(.062, 1.42, .405, .008, .022), (.094, 1.33, .480, .020, .040), (.120, 1.21, .560, .030, .050), (.136, 1.10, .628, .032, .050), (.140, 1.03, .672, .022, .038)], 'escapulaE', fora=(1, .15, .35), k=.040))
    a(musculo('infraespinal', [(.056, 1.405, .330, .008, .035), (.114, 1.31, .388, .024, .054), (.150, 1.20, .450, .030, .056), (.158, 1.09, .540, .028, .038), (.156, 1.01, .610, .014, .028)], 'escapulaE', fora=(1, .2, 0), k=.055))
    a(ovo('ponta-do-ombro', (.145, 1.036, .671), (.040, .056, .044), 'umeroE', k=.060))
    a(musculo('deltoide', [(.150, 1.22, .400, .008, .022), (.170, 1.13, .450, .016, .036), (.182, 1.04, .515, .017, .036), (.178, .95, .570, .010, .022)], ['escapulaE', 'escapulaE:.7 ombroE:.3', 'umeroE:.6 ombroE:.4', 'umeroE'], k=.035))
    a(musculo('triceps-longo', [(.100, 1.33, .275, .006, .035), (.146, 1.23, .300, .028, .066), (.170, 1.11, .350, .040, .078), (.174, .99, .396, .034, .062), (.160, .885, .420, .014, .026)], ['escapulaE', 'escapulaE', 'escapulaE:.45 ombroE:.2 antebracoE:.35', 'escapulaE:.2 umeroE:.15 ombroE:.25 antebracoE:.4', 'antebracoE'], k=.085))
    a(musculo('triceps-lateral', [(.168, 1.10, .455, .010, .030), (.180, 1.03, .470, .020, .050), (.180, .95, .462, .021, .046), (.164, .880, .432, .010, .022)], ['umeroE', 'umeroE', 'umeroE', 'antebracoE'], k=.040))
    a(musculo('braquial', [(.148, 1.02, .635, .034, .046), (.150, .95, .612, .040, .054), (.150, .87, .565, .034, .048), (.146, .80, .54, .014, .024)], ['umeroE', 'umeroE', 'antebracoE', 'antebracoE'], fora=(.5, 0, 1), k=.05))
    # the back: the long muscle beside the spine, the haunch's hump, the hip's point and the hollow before it
    a(musculo('longuissimo', [(.045, 1.27, .40, .006, .03), (.055, 1.35, .28, .012, .05), (.080, 1.370, .12, .030, .065), (.090, 1.358, -.04, .040, .068), (.095, 1.372, -.18, .044, .070), (.095, 1.400, -.30, .042, .066), (.085, 1.41, -.42, .03, .05)], ['torax2', 'torax2', 'torax1', 'lombar3', 'lombar2', 'lombar1', 'bacia'], fora=(.25, 1, 0), k=0.12))
    # (the broad flat one from the back to the arm: it bridges the step under the back's long muscle behind the blade)
    # the round of the upper ribs, one long quiet mass from the hip point to behind the blade: without it the back ends in a ledge, the hip stands beside a pit and the shoulder beside a hole
    a(musculo('arco-alto', [(.200, 1.32, -.29, .010, .050), (.184, 1.335, -.225, .020, .070), (.186, 1.300, -.14, .020, .075), (.186, 1.275, -.06, .018, .078), (.178, 1.245, .04, .016, .075), (.168, 1.225, .14, .016, .070), (.166, 1.19, .22, .013, .056), (.172, 1.14, .28, .007, .040)], ['bacia:.6 lombar1:.4', 'lombar1:.5 lombar2:.5', 'lombar3', 'torax1', 'torax1', 'torax2', 'torax2', 'torax2'], k=.11))
    a(musculo('gluteo', [(.105, 1.385, -.20, .020, .05), (.125, 1.375, -.31, .058, .085), (.140, 1.335, -.42, .078, .105), (.152, 1.265, -.52, .074, .095), (.165, 1.19, -.585, .040, .055)], ['lombar1', 'bacia', 'bacia', 'bacia', 'femurE'], fora=(.75, .75, -.1), k=0.07))
    a(ovo('ponta-da-anca', (.202, 1.322, -.312), (.018, .066, .050), 'bacia', eixos=nrm(np.array([[.86, .35, .36], [-.35, .93, -.1], [-.36, -.03, .93]])), k=.095)); a(corda('crista-da-anca', [(.105, 1.415, -.350, .012), (.150, 1.400, -.330, .016), (.188, 1.366, -.314, .018)], 'bacia', k=.095))
    a(musculo('gluteo-de-fora', [(.176, 1.345, -.335, .012, .050), (.186, 1.300, -.395, .026, .070), (.192, 1.235, -.455, .030, .075), (.192, 1.16, -.505, .018, .055)], ['bacia', 'bacia', 'bacia:.7 femurE:.3', 'femurE'], k=.10))
    a(musculo('tensor-da-fascia', [(.200, 1.30, -.300, .020, .040), (.201, 1.20, -.345, .024, .070), (.198, 1.08, -.370, .024, .078), (.192, .97, -.350, .016, .055)], ['bacia', 'bacia:.6 femurE:.4', 'bacia:.25 femurE:.75', 'femurE:.5 tibiaE:.5'], k=.045))
    # (the sheet that comes down from the hip's point and the sacrum over the thigh: it holds the haunch in one piece, whatever the leg does)
    a(musculo('fascia-lata', [(.168, 1.33, -.42, .022, .070), (.196, 1.235, -.435, .034, .095), (.199, 1.12, -.440, .036, .090), (.195, 1.02, -.420, .030, .080), (.186, .94, -.390, .012, .050)], ['bacia', 'bacia:.65 femurE:.35', 'bacia:.4 femurE:.4 coxaE:.2', 'bacia:.1 femurE:.6 coxaE:.2 tibiaE:.1', 'femurE:.4 tibiaE:.6'], k=.055))
    a(musculo('coxa-base', [(.100, 1.27, -.49, .074, .150), (.124, 1.12, -.49, .086, .175), (.138, .99, -.455, .068, .140), (.148, .90, -.415, .046, .090)], ['bacia', 'femurE', 'femurE', 'tibiaE'], k=.05))
    a(ovo('trocanter', (.185, 1.18, -.545), (.045, .085, .085), 'femurE', k=0.07))
    a(musculo('quadriceps', [(.150, 1.18, -.425, .050, .05), (.165, 1.08, -.385, .064, .062), (.172, 1.00, -.352, .052, .056), (.176, .94, -.338, .028, .036)], ['femurE', 'femurE', 'femurE', 'femurE:.5 tibiaE:.5'], fora=(.25, 0, 1), k=.05, passo=.004))
    a(ovo('patela', (.178, .940, -.326), (.031, .042, .032), 'femurE:.5 tibiaE:.5', k=.042))
    for dx, h_ in ((-.017, .0032), (.000, .0042), (.017, .0034)): a(relevo('cordas-da-patela', [(.182 + dx, .945, -.30, .0003, .007), (.178 + dx * .9, .905, -.31, h_, .0062), (.170 + dx * .6, .860, -.335, h_ * .8, .0060), (.162 + dx * .3, .815, -.365, .0003, .006)], ['femurE:.5 tibiaE:.5', 'tibiaE', 'tibiaE', 'tibiaE'], proj=(-.3, -.1, -1)))
    a(musculo('ligamento-da-patela', [(.180, .915, -.322, .010, .020), (.176, .885, -.332, .012, .022), (.168, .845, -.360, .010, .018), (.160, .80, -.392, .004, .010)], ['femurE:.4 tibiaE:.6', 'tibiaE', 'tibiaE', 'tibiaE'], fora=(.3, .2, 1), k=.028))
    # the ribs of a horse in work: none under the shoulder's flesh, one by one towards the loins, and the arch where they end
    for i, (q, w_) in enumerate(((.20, .001), (.42, 0), (.70, .003), (.95, -.002), (1., .002), (.82, -.003), (.50, .002))): zt = .11 - .050 * i + w_; a(relevo('costela', [(.23, 1.325, zt + .022, .0002, .014), (.25, 1.255, zt + .006, .0026 * q, .0155), (.26, 1.17, zt - .018, .0050 * q, .0160), (.265, 1.07, zt - .046, .0066 * q, .0160), (.26, .985, zt - .060, .0050 * q, .0165), (.24, .93, zt - .052, .0002, .018)], 'torax1' if zt > .02 else 'lombar3', proj=(-1, 0, 0)))
    # what holds the chest between the shoulders: its fingers come down over the ribs behind the elbow; and over them the edge of the broad flat one, from the back to the arm
    for i, (y_, z_, dz, q) in enumerate(((1.095, .262, -.034, .75), (1.112, .212, -.048, 1.), (1.132, .162, -.062, .95), (1.156, .110, -.074, .65))): a(relevo('serratil', [(.25, y_, z_, .0002, .011), (.26, y_ - .050, z_ + .42 * dz, .0032 * q, .0125), (.265, y_ - .100, z_ + .80 * dz, .0030 * q, .0125), (.26, y_ - .140, z_ + dz, .0002, .011)], 'torax2' if z_ > .15 else 'torax1', proj=(-1, 0, 0)))
    for dy, q in ((.0, .0026), (-.026, -.0024)): a(relevo('grande-dorsal', [(.20, 1.352 + dy, -.165, .0002 * q / abs(q), .015), (.22, 1.300 + dy, -.050, .8 * q, .0145), (.24, 1.245 + dy, .060, q, .0140), (.25, 1.190 + dy, .165, q, .0135), (.25, 1.135 + dy, .250, .7 * q, .0130), (.24, 1.095 + dy, .300, .0002 * q / abs(q), .013)], ['lombar3', 'torax1', 'torax1', 'torax2', 'torax2', 'torax2'], proj=(-1, 0, 0)))
    a(relevo('vazio-do-flanco', [(.24, 1.27, -.215, -.002, .048), (.25, 1.19, -.240, -.0075, .050), (.25, 1.11, -.255, -.005, .044)], 'lombar2', proj=(-1, 0, 0)))
    a(relevo('arco-das-costelas', [(.25, 1.14, -.268, .003, .022), (.26, 1.03, -.232, .006, .022), (.24, .945, -.135, .006, .024), (.18, .875, -.01, .004, .026)], 'lombar3', proj=(-1, .1, 0)))
    a(relevo('espinha-da-espadua', [(.09, 1.40, .380, .0005, .012), (.13, 1.30, .440, .0060, .010), (.15, 1.20, .508, .0072, .010), (.16, 1.11, .575, .0040, .011), (.16, 1.05, .620, .0004, .012)], 'escapulaE', proj=(-1, 0, 0)))
    a(relevo('borda-da-espadua', [(.11, 1.40, .285, .0005, .013), (.14, 1.32, .318, .0045, .012), (.16, 1.23, .362, .0045, .012), (.17, 1.15, .415, .0025, .012), (.17, 1.08, .470, .0004, .012)], 'escapulaE', proj=(-1, 0, 0))); a(relevo('cartilagem', [(.06, 1.445, .40, .0005, .018), (.07, 1.450, .345, .0050, .020), (.08, 1.430, .290, .0004, .018)], 'escapulaE', proj=(-1, -.6, 0)))
    a(relevo('sulco-do-triceps', [(.16, 1.24, .375, -.0005, .014), (.17, 1.15, .400, -.0035, .013), (.18, 1.06, .445, -.0035, .013), (.18, .97, .520, -.0030, .012), (.17, .90, .555, -.0005, .012)], ['escapulaE', 'escapulaE', 'escapulaE:.5 umeroE:.5', 'umeroE', 'umeroE'], proj=(-1, 0, 0)))
    a(relevo('sulco-da-coxa', [(.11, 1.32, -.665, -.0005, .010), (.15, 1.22, -.700, -.0050, .009), (.17, 1.10, -.690, -.0060, .009), (.18, .99, -.635, -.0050, .009), (.17, .90, -.565, -.0010, .009)], ['bacia', 'bacia', 'femurE', 'femurE', 'tibiaE'], proj=(-1, 0, .5)))
    a(relevo('sulco-do-gluteo', [(.14, 1.37, -.565, -.0005, .013), (.18, 1.27, -.555, -.0028, .016), (.20, 1.16, -.500, -.0036, .017), (.21, 1.06, -.440, -.0032, .016), (.20, .97, -.395, -.0008, .012)], ['bacia', 'bacia', 'femurE', 'femurE', 'femurE'], proj=(-1, 0, 0)))
    a(relevo('veia-do-flanco', [(.25, 1.02, .36, .0003, .005), (.26, .985, .26, .0022, .0066), (.27, .962, .15, .0029, .0066), (.27, .945, .04, .0027, .0064), (.26, .915, -.06, .0020, .0062), (.24, .895, -.13, .0003, .005)], 'torax1', proj=(-1, .15, 0)))
    a(relevo('ramo-do-flanco', [(.27, .955, .095, .0004, .005), (.27, .985, .035, .0018, .0050), (.27, 1.010, -.030, .0017, .0046), (.26, 1.022, -.100, .0002, .004)], 'torax1', proj=(-1, .15, 0)))
    a(relevo('veia-do-ombro', [(.17, 1.085, .70, .0003, .005), (.17, 1.03, .69, .0022, .0045), (.17, .965, .665, .0026, .0045), (.17, .90, .625, .0018, .0045), (.17, .855, .59, .0003, .005)], 'umeroE', proj=(-.8, 0, -.6)))
    a(relevo('dobra-do-cotovelo', [(.21, .94, .330, -.0002, .010), (.21, .89, .342, -.0026, .010), (.20, .845, .362, -.0022, .010), (.18, .82, .385, -.0003, .010)], 'umeroE:.5 torax2:.5', proj=(-1, 0, 0)))
    # the thigh behind: the biceps, the two that make the horse's trousers, the furrow between them
    a(musculo('biceps-femoral', [(.095, 1.375, -.545, .020, .035), (.150, 1.27, -.632, .048, .062), (.180, 1.14, -.622, .050, .085), (.190, 1.02, -.565, .044, .088), (.186, .92, -.515, .040, .082), (.177, .835, -.500, .034, .070), (.162, .75, -.516, .025, .056), (.146, .67, -.552, .013, .036), (.132, .60, -.600, .004, .016)], ['bacia', 'bacia:.85 femurE:.15', 'bacia:.34 femurE:.32 coxaE:.28 tibiaE:.06', 'bacia:.15 femurE:.22 coxaE:.28 tibiaE:.35', 'femurE:.3 tibiaE:.7', 'tibiaE', 'tibiaE', 'tibiaE', 'tibiaE'], fora=(1, .1, -.25), k=.050))
    a(musculo('semitendinoso', [(.052, 1.355, -.655, .022, .026), (.085, 1.255, -.706, .034, .044), (.108, 1.14, -.698, .036, .052), (.120, 1.02, -.655, .035, .052), (.126, .91, -.617, .035, .052), (.127, .82, -.598, .033, .048), (.123, .74, -.602, .026, .040), (.118, .66, -.628, .015, .027), (.116, .59, -.664, .004, .013)], ['bacia', 'bacia:.9 femurE:.1', 'bacia:.52 femurE:.16 coxaE:.2 tibiaE:.12', 'bacia:.28 femurE:.07 coxaE:.2 tibiaE:.45', 'bacia:.08 tibiaE:.92', 'tibiaE', 'tibiaE', 'tibiaE', 'tibiaE'], fora=(.45, 0, -1), k=.045))
    a(musculo('semimembranoso', [(.050, 1.25, -.695, .03, .035), (.062, 1.13, -.680, .042, .055), (.075, 1.0, -.60, .045, .06), (.10, .89, -.52, .025, .04)], ['bacia', 'bacia:.6 femurE:.4', 'bacia:.2 femurE:.6 tibiaE:.2', 'tibiaE'], fora=(-.2, 0, -1), k=.03))
    # (the flat strap inside the thigh, from the pelvis to the head of the shin: one sheet over what lies there)
    a(musculo('gracil', [(.040, 1.07, -.50, .018, .080), (.054, .985, -.485, .020, .088), (.082, .90, -.475, .019, .080), (.104, .82, -.500, .014, .054), (.112, .74, -.545, .006, .030)], ['bacia', 'bacia:.45 femurE:.45 tibiaE:.1', 'femurE:.4 tibiaE:.6', 'tibiaE', 'tibiaE'], fora=(-1, 0, 0), k=.055))
    a(musculo('coxa-dentro', [(.075, 1.12, -.50, .06, .10), (.090, 1.0, -.46, .055, .10), (.115, .90, -.43, .040, .075)], ['femurE', 'femurE', 'tibiaE'], k=0.05))
    a(musculo('dobra-do-flanco', [(.205, 1.13, -.175, .010, .050), (.200, 1.07, -.225, .020, .070), (.192, 1.00, -.280, .023, .070), (.180, .940, -.328, .016, .044)], ['lombar2', 'flancoE:.8 femurE:.2', 'flancoE:.45 femurE:.55', 'femurE:.7 tibiaE:.3'], k=.085))
    # (its lower edge, a rolled hem a thumb and a half thick: from the knee-cap to the belly a hand before it)
    a(musculo('prega-da-soldra', [(.182, .925, -.330, .014, .026), (.184, .958, -.282, .0150, .034), (.180, .962, -.235, .0150, .036), (.168, .945, -.185, .0140, .034), (.145, .915, -.130, .008, .026)], ['femurE:.6 tibiaE:.4', 'femurE:.62 flancoE:.38', 'flancoE:.7 femurE:.3', 'flancoE:.6 lombar2:.4', 'lombar3'], k=.060))
    return m

def acerta(m, de, para, tras=None):
    """The parts of a leg written for one set of joint heights carried to another; tras (z of the bone's back, share, y from, y to): what lies behind the cannon drawn nearer to it."""
    for q in m:
        if q.P is None: continue
        y = q.P[:, 1] = np.interp(q.P[:, 1], de, para)
        if tras is not None: zb, k, a, b = tras; w = np.clip((y - a) / .035, 0, 1) * np.clip((b - y) / .045, 0, 1); d = np.minimum(q.P[:, 2] - zb, 0); q.P[:, 2] -= d * w * (1 - k)
    return m

def perna_frente():
    m = []; a = m.append
    f = lambda y, x, z, F, B, L, M, e=2.: (x, y, z, F, B, L, M, e)
    a(musculo('antebraco', mergulho=0, pts=[f(.905, .142, .490, .066, .070, .040, .045), f(.84, .142, .492, .068, .066, .046, .045), f(.76, .136, .494, .060, .054, .042, .040), f(.67, .128, .494, .047, .042, .034, .032), f(.58, .121, .493, .036, .034, .028, .027), f(.52, .117, .492, .032, .031, .027, .026, 2.2), f(.490, .116, .492, .026, .024, .024, .024, 2.2)], osso='antebracoE', fora=(0, 0, 1), k=0.05, passo=.006))
    a(musculo('extensor-radial', [(.158, .915, .560, .018, .024), (.156, .83, .550, .026, .034), (.144, .73, .536, .024, .030), (.130, .63, .523, .015, .020), (.120, .53, .514, .007, .012), (.116, .455, .508, .002, .012)], ['umeroE'] + ['antebracoE'] * 5, fora=(.35, 0, 1), k=0.022, passo=.004))
    a(musculo('extensor-dos-dedos', [(.180, .875, .520, .012, .018), (.176, .79, .512, .018, .024), (.160, .69, .505, .013, .019), (.146, .58, .502, .007, .011), (.146, .50, .502, .005, .008)], 'antebracoE', k=0.016, passo=.004))
    a(musculo('ulnar', [(.166, .855, .440, .016, .022), (.164, .77, .452, .020, .026), (.148, .66, .456, .013, .020), (.132, .56, .452, .008, .013), (.124, .50, .448, .006, .010)], 'antebracoE', fora=(1, 0, -.5), k=0.018, passo=.004))
    a(musculo('flexores', [(.130, .86, .425, .024, .032), (.128, .77, .444, .024, .032), (.122, .66, .452, .015, .024), (.117, .56, .454, .010, .017), (.116, .50, .450, .008, .013)], 'antebracoE', fora=(-.2, 0, -1), k=0.022, passo=.004))
    a(ovo('olecrano', (.154, .876, .402), (.021, .036, .031), 'antebracoE', k=.060))
    # the knee: one flat shield from the end of the forearm to the head of the cannon, wide above, drawn in below; the pisiform behind, the canal of the tendons
    a(musculo('joelho', mergulho=0, tampa=0, pts=[f(.560, .119, .492, .020, .018, .018, .018, 2.), f(.525, .118, .492, .030, .026, .029, .028, 2.3), f(.495, .117, .492, .0310, .028, .0355, .0350, 2.6), f(.465, .116, .492, .0318, .028, .0395, .0385, 2.8), f(.440, .1155, .493, .0318, .028, .0395, .0380, 2.9), f(.415, .115, .494, .0312, .027, .0365, .0355, 2.8), f(.392, .1145, .495, .0285, .024, .0315, .0310, 2.6), f(.370, .114, .497, .0262, .020, .0262, .0262, 2.3), f(.348, .1135, .498, .0180, .014, .0175, .0180, 2.1), f(.326, .113, .498, .010, .008, .009, .009, 2.)],
        osso=['antebracoE'] * 4 + ['antebracoE:.5 canelaE:.5'] + ['canelaE'] * 5, fora=(0, 0, 1), k=.012, passo=.005))
    a(relevo('sulco-do-joelho', [(.138, .445, .530, -.0002, .010), (.116, .443, .536, -.0012, .010), (.094, .445, .530, -.0002, .010)], 'antebracoE:.5 canelaE:.5', proj=(0, 0, -1)))
    a(musculo('atras-do-joelho', [(.117, .51, .458, .020, .022), (.117, .47, .455, .023, .024), (.116, .43, .456, .020, .022), (.115, .40, .460, .016, .02)], ['antebracoE', 'antebracoE:.5 canelaE:.5', 'canelaE', 'canelaE'], k=.016))
    a(corda('pisiforme', [(.121, .488, .448, .010), (.122, .468, .4345, .0130), (.119, .446, .438, .0105)], 'antebracoE:.5 canelaE:.5', k=0.036))
    # the cannon: the bone, the two splints, the suspensory, the tendons standing off behind it
    a(musculo('canela', mergulho=0, pts=[f(.385, .114, .498, .016, .012, .018, .018), f(.35, .113, .499, .020, .015, .0215, .0215), f(.29, .112, .499, .0195, .015, .0212, .0212), f(.25, .112, .498, .021, .017, .025, .025), f(.215, .112, .494, .027, .022, .031, .031, 2.3), f(.195, .112, .500, .022, .02, .026, .026)], osso=['canelaE'] * 5 + ['quartelaE'], fora=(0, 0, 1), k=0.02))
    a(corda('estilo', [(.130, .42, .484, .009), (.1295, .37, .482, .007), (.128, .31, .482, .0045), (.124, .27, .484, .002)], 'canelaE', k=.010)); a(corda('estilo-dentro', [(.098, .42, .484, .009), (.0985, .37, .482, .007), (.100, .31, .482, .0045), (.104, .27, .484, .002)], 'canelaE', k=.010))
    a(musculo('veu-da-canela', [(.115, .47, .476, .012, .020), (.113, .41, .474, .0130, .028), (.112, .33, .472, .0122, .028), (.112, .26, .472, .0135, .028), (.112, .222, .474, .020, .028)], ['canelaE'] * 4 + ['canelaE:.5 quartelaE:.5'], k=.008))
    a(musculo('suspensor', [(.113, .39, .470, .013, .014), (.112, .33, .467, .012, .010), (.112, .27, .467, .013, .010), (.112, .235, .468, .018, .012)], 'canelaE', k=0.02))
    a(musculo('tendoes', [(.114, .455, .446, .015, .012), (.113, .40, .449, .0155, .012), (.112, .34, .4505, .0145, .0125), (.112, .28, .449, .0155, .0125), (.112, .235, .448, .020, .013), (.112, .203, .464, .018, .012), (.112, .175, .492, .012, .008)], ['antebracoE:.5 canelaE:.5', 'canelaE', 'canelaE', 'canelaE', 'canelaE', 'quartelaE', 'quartelaE'], k=0.012))
    a(ovo('boleto', (.112, .220, .488), (.0345, .033, .031), 'canelaE:.5 quartelaE:.5', k=.024))
    a(ovo('sesamoide', (.128, .222, .462), (.014, .020, .017), 'canelaE:.5 quartelaE:.5', k=.010)); a(ovo('sesamoide-dentro', (.096, .222, .462), (.014, .020, .017), 'canelaE:.5 quartelaE:.5', k=.010)); a(ovo('esporao', (.112, .197, .456), (.010, .012, .008), 'quartelaE', k=.010))
    a(relevo('veia-da-perna', [(.07, .74, .52, .0003, .004), (.07, .66, .518, .0020, .0038), (.07, .58, .505, .0022, .0036), (.07, .52, .488, .0014, .0036), (.07, .47, .470, .0003, .004)], 'antebracoE', proj=(1, 0, 0)))
    acerta(m, [0, .088, .217, .452, .86, 3], [0, .088, .180, .446, .86, 3], (.486, .62, .188, .440)); m += pe('F'); return m

PAREDE = [(0., .035, .073, .066, .0625, .061, 2.15), (.03, .025, .059, .060, .0575, .056, 2.15)]  # (the hoof's wall at the ground and three centimetres up: height, how far before the coffin joint its middle is, four half-breadths, how square)
def pe(q):
    """The pastern and the hoof, fore (F) or hind (T)."""
    T = q == 'T'; A = ARTIC; suf = 'TE' if T else 'E'; b, c = np.array(A['quartela' + ('T' if T else '')]), np.array(A['casco' + ('T' if T else '')]); m = []; a = m.append; d = c - b; at = lambda t, dz=0., dy=0.: tuple(b + d * t + (0, dy, dz)); q1, q2 = 'quartela' + suf, 'casco' + suf; n = nrm((0, -d[2], d[1])) * -1
    a(musculo('quartela', mergulho=0, pts=[(*at(.0), .027, .030, .030, .030), (*at(.22), .025, .0315, .0290, .0290), (*at(.5), .0255, .0315, .0305, .0305), (*at(.75), .028, .033, .0355, .0355), (*at(1.0), .031, .032, .040, .040)], osso=[q1, q1, q1, q1, q2], fora=(0, .8, .6), k=0.024))
    z, x = c[2], c[0]; w = .94 if T else 1.
    est = [PAREDE[0], PAREDE[1], (.06, .014, .047, .050, .052, .051, 2.1), (.080, .006, .038, .040, .0475, .0465, 2.1), (.089, .002, .030, .032, .040, .040, 2.)]; Zf = (0, 0, 1)
    a(loft('casco', [((x, y, z + dz), X, Zf, quadrantes(F, B, L * w, M * w, e)) for y, dz, F, B, L, M, e in est], q2, k=.006, passo=.006))
    a(ovo('talao', (x + .021 * w, .052, z - .012), (.022, .030, .024), q2, k=.034)); a(ovo('talao-dentro', (x - .021 * w, .052, z - .012), (.022, .030, .024), q2, k=.034))
    # under it: the sole hollow, the frog a wedge with its cleft
    a(loft('sola', [((x, y, z + dz), X, Zf, quadrantes(F, B, L * w, L * w, 2.1)) for y, dz, F, B, L in ((-.02, .033, .062, .046, .052), (.0, .033, .060, .044, .050), (.006, .031, .048, .036, .040), (.010, .030, .020, .016, .016))], q2, k=.003, sinal=-1, passo=.003))
    a(corda('ranilha', [(x + .016, .010, z - .006, .010), (x + .007, .007, z + .01, .008), (x, .006, z + .045, .004)], q2, k=.004)); a(corda('ranilha-dentro', [(x - .016, .010, z - .006, .010), (x - .007, .007, z + .01, .008), (x, .006, z + .045, .004)], q2, k=.004))
    return m

def perna_tras():
    m = []; a = m.append
    f = lambda y, x, z, F, B, L, M, e=2.: (x, y, z, F, B, L, M, e)
    a(musculo('perna', mergulho=0, pts=[f(.945, .165, -.385, .070, .100, .046, .055), f(.87, .162, -.425, .062, .092, .050, .050), f(.79, .150, -.475, .050, .072, .046, .042), f(.71, .136, -.525, .040, .050, .036, .034), f(.64, .125, -.572, .034, .036, .030, .029), f(.585, .119, -.607, .032, .028, .030, .030, 2.2), f(.55, .118, -.628, .034, .024, .034, .035, 2.4)], osso=['tibiaE'] * 7, fora=(0, .55, .8), k=0.05, passo=.005))
    a(musculo('extensor-longo', [(.196, .90, -.335, .012, .022), (.190, .82, -.385, .022, .034), (.168, .73, -.450, .018, .028), (.142, .64, -.522, .010, .016), (.124, .57, -.578, .006, .010), (.118, .50, -.603, .004, .009)], ['tibiaE'] * 5 + ['canelaTE'], fora=(.6, .3, .7), k=0.022, passo=.004))
    a(musculo('flexor-da-perna', [(.192, .85, -.470, .014, .026), (.180, .77, -.520, .016, .028), (.156, .68, -.575, .010, .020), (.136, .60, -.622, .006, .012)], 'tibiaE', k=0.024, passo=.004))
    a(musculo('gastrocnemio', [(.150, .93, -.52, .026, .050), (.146, .84, -.556, .031, .052), (.134, .755, -.598, .022, .036), (.122, .68, -.642, .012, .016)], 'tibiaE', fora=(1, 0, -.3), k=0.03, passo=.004))
    a(corda('aquiles', [(.130, .74, -.606, .014), (.122, .68, -.642, .0115), (.118, .62, -.678, .0105), (.117, .575, -.702, .0125), (.117, .550, -.708, .014)], ['tibiaE', 'tibiaE', 'tibiaE', 'canelaTE', 'canelaTE'], k=0.016))
    a(musculo('veu-do-jarrete', [(.124, .70, -.590, .018, .034), (.121, .63, -.630, .013, .038), (.118, .575, -.662, .015, .038), (.118, .53, -.668, .018, .034)], ['tibiaE', 'tibiaE', 'tibiaE:.5 canelaTE:.5', 'canelaTE'], k=0.028))
    # the hock: the heel bone and its point, the pulley in front, the flat bones under
    a(musculo('calcaneo', [(.117, .562, -.706, .0145, .016), (.118, .53, -.694, .0155, .020), (.119, .49, -.678, .017, .020), (.118, .45, -.672, .015, .016)], 'canelaTE', k=0.022))
    a(musculo('jarrete', mergulho=0, tampa=0, pts=[f(.610, .119, -.598, .018, .016, .016, .016), f(.575, .118, -.616, .029, .022, .028, .028), f(.54, .118, -.628, .036, .026, .036, .037, 2.4), f(.505, .118, -.636, .037, .034, .037, .039, 2.6), f(.47, .118, -.642, .0345, .034, .0355, .0365, 2.6), f(.435, .118, -.645, .029, .027, .031, .031, 2.4), f(.395, .118, -.645, .023, .020, .025, .025, 2.2), f(.350, .118, -.645, .012, .010, .013, .013, 2.)], osso=['tibiaE', 'tibiaE:.5 canelaTE:.5'] + ['canelaTE'] * 6, fora=(0, 0, 1), k=0.026))
    a(ovo('maleolo', (.146, .548, -.628), (.012, .020, .017), 'canelaTE', k=.012)); a(ovo('maleolo-dentro', (.090, .548, -.624), (.012, .022, .018), 'canelaTE', k=.012))
    a(musculo('canela-de-tras', mergulho=0, pts=[f(.50, .118, -.642, .015, .012, .014, .014), f(.42, .118, -.645, .023, .018, .024, .024), f(.36, .118, -.645, .0215, .017, .0225, .0225), f(.29, .118, -.645, .0205, .017, .022, .022), f(.255, .118, -.645, .022, .018, .025, .025), f(.224, .118, -.643, .027, .022, .031, .031, 2.3), f(.204, .118, -.638, .022, .02, .026, .026)], osso=['canelaTE'] * 6 + ['quartelaTE'], fora=(0, 0, 1), k=0.02))
    a(corda('estilo-tras', [(.137, .43, -.658, .010), (.136, .37, -.661, .0075), (.134, .31, -.661, .005), (.130, .265, -.658, .002)], 'canelaTE', k=.010)); a(corda('estilo-tras-dentro', [(.099, .43, -.658, .009), (.100, .37, -.661, .007), (.102, .31, -.661, .0045), (.106, .265, -.658, .002)], 'canelaTE', k=.010))
    a(musculo('veu-da-canela-de-tras', [(.118, .50, -.664, .012, .020), (.118, .43, -.668, .0165, .028), (.118, .34, -.671, .0172, .029), (.118, .265, -.671, .0178, .029), (.118, .230, -.668, .020, .028)], ['canelaTE'] * 4 + ['canelaTE:.5 quartelaTE:.5'], k=.008))
    a(musculo('suspensor-tras', [(.118, .41, -.672, .013, .013), (.118, .34, -.676, .012, .010), (.118, .28, -.676, .013, .010), (.118, .245, -.674, .018, .012)], 'canelaTE', k=0.02))
    a(musculo('tendoes-tras', [(.118, .47, -.690, .015, .012), (.118, .41, -.695, .0155, .012), (.118, .35, -.696, .0145, .0125), (.118, .29, -.696, .0155, .0125), (.118, .245, -.693, .020, .013), (.118, .212, -.676, .018, .012), (.118, .183, -.646, .012, .008)], ['canelaTE'] * 5 + ['quartelaTE'] * 2, k=0.012))
    a(ovo('boleto-tras', (.118, .230, -.647), (.0330, .038, .031), 'canelaTE:.5 quartelaTE:.5', k=.036))
    a(ovo('sesamoide-tras', (.134, .231, -.678), (.014, .020, .017), 'canelaTE:.5 quartelaTE:.5', k=.010)); a(ovo('sesamoide-tras-dentro', (.102, .231, -.678), (.014, .020, .017), 'canelaTE:.5 quartelaTE:.5', k=.010)); a(ovo('esporao-tras', (.118, .206, -.684), (.010, .012, .008), 'quartelaTE', k=.010))
    a(relevo('veia-safena', [(.08, .86, -.40, .0003, .005), (.08, .78, -.435, .0026, .0045), (.08, .70, -.490, .0030, .0042), (.08, .62, -.550, .0028, .004), (.08, .55, -.592, .0018, .004), (.08, .50, -.612, .0003, .004)], 'tibiaE', proj=(1, 0, 0)))
    acerta(m, [0, .088, .226, .525, .86, 3], [0, .088, .187, .522, .86, 3], (-.660, .70, .196, .500)); m += pe('T'); return m

def cabeca():
    m = []; a = m.append
    a(loft('cranio', [cab(-.018, -.10, [(0, -.020), (.022, -.024), (.040, -.048), (.047, -.10), (.040, -.15), (.022, -.185), (0, -.19)]), cab(.05, -.10, [(0, .010), (.030, .006), (.054, -.018), (.063, -.06), (.066, -.11), (.062, -.165), (.050, -.205), (0, -.215)]),
        cab(.12, -.11, [(0, .020), (.036, .015), (.060, -.006), (.072, -.040), (.073, -.09), (.073, -.16), (.068, -.224), (.048, -.254), (0, -.23)]), cab(.18, -.11, [(0, .021), (.043, .016), (.072, -.004), (.083, -.030), (.080, -.075), (.077, -.15), (.071, -.215), (.050, -.257), (0, -.222)]),
        cab(.24, -.10, [(0, .017), (.046, .012), (.074, -.006), (.083, -.032), (.079, -.075), (.074, -.12), (.070, -.175), (.057, -.222), (.038, -.238), (0, -.205)]), cab(.30, -.09, [(0, .007), (.038, .003), (.060, -.014), (.070, -.045), (.071, -.078), (.064, -.12), (.057, -.160), (.041, -.194), (0, -.182)]),
        cab(.36, -.08, [(0, -.002), (.029, -.005), (.046, -.022), (.055, -.052), (.058, -.082), (.052, -.112), (.045, -.146), (.032, -.168), (0, -.160)]), cab(.42, -.07, [(0, -.010), (.023, -.012), (.038, -.026), (.047, -.056), (.050, -.084), (.045, -.112), (.035, -.128), (0, -.132)]),
        cab(.465, -.07, [(0, -.018), (.021, -.020), (.037, -.033), (.046, -.060), (.0485, -.088), (.043, -.110), (.033, -.121), (0, -.124)]), cab(.505, -.072, [(0, -.026), (.020, -.028), (.036, -.040), (.045, -.062), (.046, -.090), (.041, -.109), (.031, -.119), (0, -.122)]),
        cab(.535, -.08, [(0, -.040), (.021, -.042), (.036, -.052), (.042, -.071), (.043, -.093), (.037, -.108), (.027, -.117), (0, -.120)]), cab(.558, -.086, [(0, -.057), (.021, -.059), (.032, -.067), (.036, -.083), (.036, -.101), (.026, -.113), (0, -.118)]),
        cab(.574, -.092, [(0, -.066), (.019, -.068), (.029, -.079), (.031, -.094), (.025, -.108), (0, -.115)]), cab(.584, -.097, [(0, -.082), (.012, -.084), (.019, -.092), (.019, -.101), (.012, -.109), (0, -.112)]), cab(.5885, -.099, [(0, -.095), (.003, -.096), (.005, -.100), (.003, -.103), (0, -.104)])],
        ['cabeca'] * 9 + ['cabeca:.4 focinho:.6'] + ['focinho'] * 5, k=.03, passo=.010))
    a(abre('queixada'))
    a(loft('queixo', [cab(.30, -.14, [(0, -.10), (.030, -.105), (.043, -.142), (.036, -.180), (0, -.180)]), cab(.36, -.14, [(0, -.095), (.034, -.105), (.043, -.138), (.036, -.172), (.016, -.180), (0, -.170)]), cab(.42, -.14, [(0, -.095), (.033, -.103), (.039, -.133), (.031, -.162), (.014, -.170), (0, -.164)]), cab(.465, -.136, [(0, -.10), (.029, -.106), (.035, -.130), (.027, -.152), (0, -.158)]),
        cab(.495, -.133, [(0, -.10), (.027, -.106), (.033, -.128), (.026, -.146), (0, -.152)]), cab(.525, -.134, [(0, -.103), (.026, -.109), (.032, -.130), (.028, -.148), (0, -.156)]), cab(.548, -.134, [(0, -.108), (.023, -.112), (.029, -.129), (.024, -.145), (0, -.151)]), cab(.566, -.130, [(0, -.112), (.016, -.114), (.021, -.126), (.016, -.137), (0, -.141)]), cab(.575, -.126, [(0, -.118), (.006, -.119), (.010, -.125), (.007, -.131), (0, -.133)])], ['mandibula'] * 9, k=.01, passo=.010))
    a(fecha('queixada', k=.006)); a(relevo('filtro', [(*H(.548, -.036, 0), -.0002, .005), (*H(.568, -.055, 0), -.0030, .0046), (*H(.586, -.085, 0), -.0034, .0042), (*H(.590, -.100, 0), -.0010, .004)], 'focinho', proj=-Hn - .6 * Hd))
    return m

OLHO = dict(s=.246, t=-.056, x=.0770, r=.0251)  # (the globe: its centre in the head's frame, its radius)
OE1, OE2 = .848 * Hd + .530 * Hn, -.530 * Hd + .848 * Hn  # (the eye's own axes: toward its inner corner, low and forward, eighteen degrees under the level; and up across the opening)
def cabeca_lados():
    m = []; a = m.append; G = H(OLHO['s'], OLHO['t'], OLHO['x']); lado = -np.array(X, float); E = lambda i, j, x=0.: G + OE1 * i + OE2 * j + np.array([x, 0, 0])
    a(ovo('masseter', H(.195, -.150, .043), (.100, .100, .040), 'cabeca:.5 mandibula:.5', eixos=[Hd, Hn, X], k=.028))
    # the arch of the cheek: a straight bar from the eye's outer corner to under the ear, the jaw's joint at its end; over it the hollow of the temple
    a(corda('zigoma', [(*H(.088, -.076, .058), .009), (*H(.130, -.067, .0665), .0095), (*H(.172, -.057, .0725), .010), (*H(.212, -.047, .0745), .011)], 'cabeca', k=.036)); a(ovo('junta-da-queixada', H(.088, -.080, .058), (.017, .016, .014), 'cabeca', eixos=[Hd, Hn, X], k=.034))
    a(relevo('oco-do-olho', [H(.158, -.014, .066), H(.182, -.012, .070), H(.200, -.010, .070)], 'cabeca', h=-.0042, w=.018, proj=-Hn - 1.2 * np.array(X)))
    # the eye: a shell over the globe, cut open as an almond — the lids are what the cut leaves —; the brow's bone only above and behind; a fold over the upper lid, a small flesh in the inner corner
    a(ovo('orbita', E(0, .004, -.0115), (.048, .040, .0325), 'cabeca', eixos=[OE1, OE2, X], k=.020))
    a(ovo('palpebras', E(.001, .0022, .0016), (.0290, .0278, .0272), 'palpebraE', eixos=[OE1, OE2, X], k=.010))
    a(corda('palpebra-de-cima', [(*E(-.0250, -.0004, .0118), .0030), (*E(-.0195, .0118, .0157), .0042), (*E(-.0072, .0184, .0198), .0048), (*E(.0052, .0186, .0204), .0046), (*E(.0178, .0122, .0176), .0038), (*E(.0272, -.0012, .0100), .0024)], 'palpebraE', k=.006))
    a(corda('palpebra-de-baixo', [(*E(-.0255, -.0018, .0110), .0026), (*E(-.0182, -.0112, .0172), .0034), (*E(-.0064, -.0162, .0216), .0038), (*E(.0060, -.0163, .0217), .0038), (*E(.0168, -.0116, .0186), .0034), (*E(.0255, -.0028, .0120), .0026)], 'palpebraE', k=.006))  # (the lower lid's rim: without it the lid is thinner than the net and the globe breaks through)
    a(relevo('dobra-da-palpebra', [(*E(-.026, .0115, .03), -.0004, .004), (*E(-.0152, .0254, .03), -.0024, .0044), (*E(.001, .0304, .03), -.0029, .0048), (*E(.0172, .0246, .03), -.0022, .0044), (*E(.0284, .0112, .03), -.0004, .004)], 'cabeca', proj=lado))
    a(relevo('dobra-de-baixo', [(*E(-.019, -.0208, .03), -.0002, .003), (*E(.000, -.0258, .03), -.0018, .0032), (*E(.019, -.0202, .03), -.0002, .003)], 'cabeca', proj=lado))
    a(musculo('fenda-do-olho', [(*E(.0005, 0, .002), .0163, .0139, .0240, .0230, (1.8, 1.8, 1.9, 2.0)), (*E(.0005, 0, .012), .0163, .0139, .0240, .0230, (1.8, 1.8, 1.9, 2.0)), (*E(.0005, 0, .040), .0175, .0151, .0255, .0244, (1.8, 1.8, 1.9, 2.0))], 'palpebraE', fora=OE2, lat=OE1, tampa=0, k=.0022, sinal=-1, passo=.004))
    a(ovo('soquete', G, (OLHO['r'] - .0004,) * 3, 'cabeca', k=.0015, sinal=-1)); a(ovo('caruncula', E(.0216, -.0012, .0118), (.0040, .0030, .0036), 'cabeca', eixos=[OE1, OE2, X], k=.002))
    a(relevo('arcada', [(*E(.027, .025, .02), .0010, .010), (*E(.008, .0395, .02), .0055, .0095), (*E(-.014, .0395, .02), .0070, .0095), (*E(-.035, .0235, .02), .0060, .010), (*E(-.0445, .003, .02), .0025, .010)], 'cabeca', proj=-Hn - 1.6 * np.array(X)))
    a(relevo('lagrimal', [(*E(.0288, -.0044, .02), -.0022, .0040), (*E(.0372, -.0104, .02), -.0030, .0048), (*E(.051, -.018, .02), -.0003, .006)], 'cabeca', proj=lado))
    # the crest of the face, straight and hard, side by side with the line of the nose; the cheek hollow under it; the veins, low
    a(relevo('crista-facial', [(*H(.262, -.099, .078), .0016, .0100), (*H(.300, -.096, .072), .0060, .0086), (*H(.345, -.092, .064), .0072, .0078), (*H(.385, -.088, .056), .0052, .0078), (*H(.415, -.085, .05), .0003, .009)], 'cabeca', proj=lado))
    a(relevo('sob-a-crista', [(*H(.300, -.118, .07), -.001, .014), (*H(.345, -.114, .06), -.0042, .015), (*H(.40, -.110, .05), -.002, .015)], 'cabeca', proj=lado))
    a(relevo('veia-da-face', [(*H(.302, -.188, .05), .0001, .005), (*H(.308, -.160, .06), .0018, .0042), (*H(.318, -.130, .065), .0025, .0040), (*H(.334, -.100, .06), .0021, .0038), (*H(.350, -.078, .06), .0024, .0036), (*H(.362, -.048, .055), .0002, .0034)], 'cabeca', proj=lado)); a(relevo('veia-da-face-alta', [(*H(.352, -.074, .06), .0014, .0032), (*H(.392, -.062, .05), .0021, .0034), (*H(.430, -.060, .045), .0002, .003)], 'cabeca', proj=lado))
    a(relevo('osso-do-nariz', [(*H(.25, .001, .052), .001, .008), (*H(.32, -.004, .038), .0040, .0066), (*H(.40, -.012, .027), .0044, .0062), (*H(.462, -.024, .022), .0024, .006), (*H(.485, -.030, .020), .0002, .006)], 'cabeca', proj=-Hn - .6 * np.array(X))); a(relevo('fim-do-osso', [(*H(.492, -.01, .0), -.0014, .013), (*H(.496, -.02, .020), -.0012, .012), (*H(.498, -.03, .034), -.0003, .010)], 'cabeca:.5 focinho:.5', proj=-Hn))
    a(relevo('linha-da-testa', [(*H(.075, .012, .018), .0004, .009), (*H(.120, .016, .035), .0028, .0085), (*H(.165, .012, .055), .0034, .0085), (*H(.200, .002, .072), .0010, .009)], 'cabeca', proj=-Hn - .3 * np.array(X))); a(relevo('entre-os-olhos', [(*H(.17, .02, .0), -.0004, .02), (*H(.235, .017, .0), -.0022, .02), (*H(.30, .007, .0), -.0004, .02)], 'cabeca', proj=-Hn))
    a(relevo('ao-lado-do-nariz', [(*H(.31, -.042, .063), -.001, .013), (*H(.38, -.042, .045), -.0038, .014), (*H(.44, -.044, .040), -.0025, .012)], 'cabeca', proj=lado))
    a(relevo('beira-da-queixada', [(*H(.105, -.095, .076), .001, .012), (*H(.094, -.150, .074), .0055, .011), (*H(.104, -.205, .066), .0060, .011), (*H(.142, -.242, .055), .0055, .011), (*H(.195, -.246, .050), .0035, .010), (*H(.26, -.222, .046), .0020, .010), (*H(.32, -.186, .040), .0008, .009)], 'cabeca:.5 mandibula:.5', proj=-.8 * np.array(X) + .4 * Hn))
    a(relevo('atras-da-queixada', [(*H(.074, -.085, .070), -.0015, .018), (*H(.062, -.140, .072), -.0048, .021), (*H(.066, -.198, .064), -.0042, .022), (*H(.092, -.245, .050), -.004, .020)], 'cabeca:.6 pescoco4:.4', proj=lado))
    # the nostril: a comma — wide and round below and before, its tail going up and back into the false nostril; the inner wing a roll, the outer one thin
    u = np.array([0, 1., 0]); w = np.array([0, 0, -1.]); b = H(.530, -.072, .0); p = lambda i, j, x=.05: b + u * i + w * j + np.array([x, 0, 0])
    a(musculo('asa', [(*p(-.026, -.001, .036), .007, .010), (*p(-.012, -.002, .041), .012, .017), (*p(.006, -.001, .042), .012, .018), (*p(.024, .006, .040), .008, .013), (*p(.040, .016, .038), .003, .007)], 'focinho', k=.012, passo=.004))
    a(corda('narina', [(*p(-.0165, -.0035, .0515), .0070), (*p(-.0060, -.0040, .0530), .0100), (*p(.0060, -.0015, .0530), .0092), (*p(.0170, .0040, .0515), .0066), (*p(.0265, .0110, .0490), .0040), (*p(.0320, .0180, .0475), .0018)], 'focinho', k=.0035, sinal=-1)); a(corda('fundo-da-narina', [(*p(-.005, -.003, .050), .0098), (*p(.004, .004, .036), .0100), (*p(.014, .016, .022), .0060)], 'focinho', k=.004, sinal=-1))
    a(relevo('asa-da-narina', [(*p(-.029, .000), .0010, .005), (*p(-.018, .0130), .0046, .0046), (*p(.000, .0170), .0058, .0044), (*p(.016, .0170), .0048, .0044), (*p(.030, .0240), .0008, .005)], 'focinho', proj=lado))
    a(relevo('asa-de-dentro', [(*p(-.028, -.006), .0020, .006), (*p(-.010, -.0190), .0056, .0066), (*p(.010, -.0145), .0060, .0066), (*p(.024, -.004), .0040, .0060), (*p(.036, .008), .0008, .006)], 'focinho', proj=nrm(-np.array(X) - .8 * Hd)))
    a(relevo('falsa-narina', [(*p(.036, .020), -.0012, .006), (*p(.056, .024), -.0040, .009), (*p(.082, .026), -.0030, .010), (*p(.102, .026), -.0003, .011)], 'cabeca:.5 focinho:.5', proj=lado))
    # the mouth: one line from the front of the lips to a corner under the nostril, a fold behind it
    a(relevo('fenda-da-boca', [(*H(.470, -.1215, .04), -.0006, .0036), (*H(.482, -.1200, .04), -.0046, .0036), (*H(.510, -.1150, .04), -.0046, .0032), (*H(.540, -.1125, .04), -.0044, .0030), (*H(.566, -.1115, .03), -.0036, .0030)], 'cabeca:.3 mandibula:.7', proj=lado)); a(relevo('canto-da-boca', [(*H(.462, -.112, .04), -.0004, .004), (*H(.462, -.122, .04), -.0032, .0062), (*H(.470, -.133, .04), -.0004, .004)], 'cabeca:.5 mandibula:.5', proj=lado))
    return m

def orelha():
    """A leaf rolled into a horn: the shell, and what is taken out of it."""
    b = H(.052, -.002, .046); up = nrm(-.50 * Hd + .80 * Hn + np.array([.16, 0, 0])); fr = nrm(np.array([.55, .0, .85])); fr = nrm(fr - up * (fr @ up)); la = np.cross(up, fr); la *= np.sign(la[0]); m = []
    P = lambda l, f=0., s=0.: b + up * l * .93 + fr * f + la * s; os = ['cabeca', 'cabeca:.5 orelhaE1:.5', 'orelhaE1', 'orelhaE1', 'orelhaE1:.5 orelhaE2:.5', 'orelhaE2', 'orelhaE2', 'orelhaE2']
    m.append(abre('orelha')); m.append(musculo('concha', mergulho=0, tampa=.4, pts=[(*P(-.030, .0), .018, .018, .018, .018), (*P(-.010, .0), .022, .023, .022, .022), (*P(.015, .0), .023, .024, .0255, .0255), (*P(.040, -.001), .022, .024, .0340, .0330), (*P(.070, -.002, .002), .019, .022, .0382, .0368), (*P(.098, -.001, .003), .014, .017, .0322, .0312), (*P(.122, .001, .002), .009, .010, .0202, .0197), (*P(.138, .003, .000), .0050, .0052, .0085, .0085), (*P(.146, .0045, -.002), .0025, .0025, .003, .003)], osso=['cabeca', 'cabeca:.5 orelhaE1:.5', 'orelhaE1', 'orelhaE1', 'orelhaE1', 'orelhaE1:.5 orelhaE2:.5', 'orelhaE2', 'orelhaE2', 'orelhaE2'], fora=fr, lat=la, k=.01, passo=.005))
    m.append(musculo('vao-da-orelha', mergulho=0, tampa=.4, pts=[(*P(.022, .012), .010, .010, .010, .010), (*P(.042, .010), .024, .016, .0240, .0230), (*P(.070, .009, .002), .026, .017, .0302, .0288), (*P(.098, .007, .003), .020, .0125, .0245, .0237), (*P(.122, .007, .002), .013, .0065, .0130, .0125), (*P(.137, .007, .000), .006, .0025, .0045, .0045)], osso=['orelhaE1', 'orelhaE1', 'orelhaE1', 'orelhaE1:.5 orelhaE2:.5', 'orelhaE2', 'orelhaE2'], fora=fr, lat=la, k=.0075, sinal=-1, passo=.004))
    # (the rim: a cord of gristle a finger's edge thick on each side, from the notch to the tip; without it the shell ends in a blade no net can follow)
    for sx in (1, -1): m.append(corda('beira-da-orelha', [(*P(.020, .016, .012 * sx), .0040), (*P(.034, .0130, .0240 * sx), .0046), (*P(.052, .0100, .0310 * sx + .001), .0046), (*P(.074, .0076, .0330 * sx + .002), .0045), (*P(.098, .0058, .0275 * sx + .003), .0043), (*P(.120, .0048, .0170 * sx + .002), .0041), (*P(.136, .0042, .0062 * sx), .0038), (*P(.144, .0040, .0005 * sx - .001), .0032)], ['orelhaE1'] * 4 + ['orelhaE1:.5 orelhaE2:.5'] + ['orelhaE2'] * 3, k=.0045))
    m.append(fecha('orelha', k=.030)); return m

def masculino():
    return [musculo('prepucio', [(0, .872, -.02, .014, .03), (0, .884, -.10, .028, .042), (0, .912, -.18, .034, .044), (0, .950, -.26, .028, .042)], ['barriga', 'barriga', 'ubere', 'ubere'], fora=(0, -1, 0), k=.035), ovo('bolsa', (.030, .945, -.455), (.040, .050, .062), 'ubere', k=.016), ovo('bolsa-direita', (-.030, .952, -.448), (.040, .050, .062), 'ubere', k=.016), ovo('nuca', (0, 1.958, 1.0), (.036, .030, .055), 'cabeca', k=.05), ovo('sacro', (0, 1.350, -.585), (.105, .055, .105), 'bacia', k=.06), ovo('raiz-da-cauda', (0, 1.345, -.668), (.034, .036, .060), 'bacia', k=.03)]

def massas(relevos=True):
    """All of them, in the order the skin takes them."""
    lados = lambda L: L + [m.espelho() for m in L]; r = [tronco(), pescoco()] + lados(tronco_massas())
    r += [q for p in (perna_frente(), perna_tras()) for q in lados(p)]; r += masculino(); r += cabeca() + lados(cabeca_lados()); o = orelha(); r += o + [m.espelho() for m in o]
    if not relevos: r = [m for m in r if m.tipo != RELEVO]
    return assenta(r)


SECO = {'antebraco', 'joelho', 'pisiforme', 'canela', 'estilo', 'suspensor', 'tendoes', 'sesamoide', 'quartela', 'casco', 'talao', 'ranilha', 'jarrete', 'calcaneo', 'aquiles', 'canela-de-tras', 'tendoes-tras', 'sesamoide-tras', 'cranio', 'queixo', 'zigoma', 'orbita', 'palpebras', 'palpebra-de-cima', 'palpebra-de-baixo', 'caruncula', 'asa', 'junta-da-queixada', 'concha'}
def seco(L, M, v):
    """How near the skin is to bone and tendon: 0 on them, 1 on the flesh."""
    S = [m for m in L if m.nome.rstrip("'").replace('-dentro', '') in SECO and m.sinal > 0 and m.tipo not in (ABRE, FECHA)]; d = Campo(S, M).mede(v); t = np.clip((d - .002) / .030, 0, 1); return t * t * (3 - 2 * t)


def _nas_orelhas(v, M):
    """1 on the ears, 0 off them."""
    w = np.zeros(len(v))
    for o in ('orelhaE1', 'orelhaD1'): R, t = M[o]; q = (v - t) @ R - ESQ.cab[o]; w = np.maximum(w, np.clip((.17 - np.linalg.norm(q, axis=1)) / .02, 0, 1) * np.clip((q[:, 1] - .004) / .02, 0, 1))
    return w
def _orelhas(v, f, M, h):
    """The ears' rims, thin as the net's own step, evened (Taubin's two strokes, which do not shrink) over some five millimetres."""
    w = _nas_orelhas(v, M)
    F = np.asarray(f); F = F[w[F].max(1) > 0]  # (only the ears are worked: it takes hundreds of strokes to quiet a rim that runs aslant of the net)
    if not len(F): return v
    u, i = np.unique(F, return_inverse=True); i = i.reshape(F.shape); a = i.ravel(); b = np.roll(i, -1, 1).ravel(); a, b = np.r_[a, b], np.r_[b, a]; g = np.maximum(np.bincount(a, minlength=len(u)), 1)[:, None]; x = np.array(v[u], float); w = w[u][:, None]
    for i in range(2 * int(np.clip((.0075 / h) ** 2 * 45, 30, 420))): x += (np.stack([np.bincount(a, x[b, k], len(u)) for k in range(3)], 1) / g - x) * w * (.5 if i % 2 == 0 else -.52)
    v = np.array(v, float); v[u] = x; return v


def onde_couro(q):
    """Where that hide lies, in the ribs' own frame: 1 on it, 0 off it."""
    s = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; return s(z, -.37, -.25) * (1 - s(z, .27, .40)) * s(y, 1.13, 1.22) * s(x, .05, .11)
def _couro(v, f, M, h, L=.042):
    """The hide of the upper ribs: thick, tight, with its own flat muscle under it, it bridges what lies beneath. From the hip point to the back of the blade it is drawn over L metres, at rest and in every pose — so the back does not end in a ledge, nor the shoulder leave a hole when the blade swings away."""
    R, t = M['torax1']; w = onde_couro((v - t) @ R); g = w[f].max(1) > 0; u, i = np.unique(f[g], return_inverse=True)
    if not len(u): return v
    v = v.copy(); v[u] = tensiona(v[u], i.reshape(-1, 4), w[u], L, h); return v
ENTRE = [(o + l, (sx * c[0], c[1], c[2]), r, L) for o, c, r, L in (('cabeca', (.060, 1.885, .985), .115, .016), ('antebraco', (.108, .765, .530), .075, .015)) for l, sx in (('E', 1), ('D', -1))]
def _entre(v, f, M, h, w_):
    """Where thin sheets of flesh end one upon another (behind the jaw, inside the elbow) the hide passes from one to the next without a wrinkle."""
    v = v.copy()
    for o, c, r, L in ENTRE:
        R, t = M[o if o in M else o[:-1]]; w = np.clip((r - np.linalg.norm((v - t) @ R - c, axis=1)) / (.4 * r), 0, 1) * w_; g = w[f].max(1) > 0; u, i = np.unique(f[g], return_inverse=True)
        if len(u): v[u] = tensiona(v[u], i.reshape(-1, 4), w[u], L, h)
    return v


def borda_do_olho(p):
    """1 on the lids' rims, 0 off them, along the almond of the opening (p: in the head's frame at the bind)."""
    G = H(OLHO['s'], OLHO['t'], OLHO['x']); q = np.c_[np.abs(p[:, 0]), p[:, 1:]] - G
    r = np.sqrt((q @ OE1 / .0246) ** 2 + ((q @ OE2 - .0012) / .0190) ** 2); return np.clip((1.40 - r) / .36, 0, 1) * (np.linalg.norm(q, axis=1) < .047)
CASCOS = ('cascoE', 'cascoD', 'cascoTE', 'cascoTD')
def _chifre(v, M, larga=.010):
    """How much of each point is horn (0..1), darker, under the coronet: high before, low at the heels. The short hair of the pastern goes into it within a finger's breadth."""
    w = np.zeros(len(v))
    for o in CASCOS: R, t = M[o]; q = (v - t) @ R - ESQ.cab[o]; b = (np.linalg.norm(q * (1, 0, 1), axis=1) < .13) & (np.abs(q[:, 1]) < .1); w = np.maximum(w, b * np.clip((-.008 + .42 * (q[:, 2] - .040) - q[:, 1]) / larga + .5, 0, 1))
    return w * w * (3 - 2 * w)


def esculpe(h=.004, pose='repouso', regiao=None, relevos=True, tensao=.010, M=None):
    """The horse as a model of the studio: v, f, n, c. regiao: (lo, hi) for a part alone, finer; M: the bones' frames, where they are already made."""
    M = M or ESQ.quadros(POSES[pose] if isinstance(pose, str) else pose); L = massas(relevos); c = Campo(L, M); v, f, n = c.pele(h, *(regiao or (None, None)))
    import barro; w = seco(L, M, v); f3 = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); acordo = (barro.normais(v, f3, 0) * n).sum(1); aneis = max(int(.016 / h), 2)
    # where two masses meet at a cusp the net and the field disagree: there the skin is drawn as over flesh; an edge as sharp as the net (the sole's, the ear's) is only made even
    ruim = ((acordo < .8) & (w > .1)).astype(float); beira = ((acordo < .93) & (w <= .1)).astype(float)
    for m, n_, q in ((ruim, aneis, .93), (beira, 2, .85)):
        for _ in range(n_): np.maximum.at(m, f.ravel(), np.repeat(m[f].max(1), 4) * q)
    v = tensiona(v, f, ruim, .022, h); v = tensiona(v, f, beira, 1.4 * h, h); v = tensiona(v, f, .02 + .98 * w, tensao, h); v = _orelhas(_entre(_couro(v, f, M, h), f, M, h, np.clip(w * 3, 0, 1)), f, M, h)
    # a knot the net still ties here and there in the middle of flesh, a point or two against all about: undone by itself
    a_, b_ = f.ravel(), np.roll(f, -1, 1).ravel(); n1 = barro.normais(v, f3, 0); r_ = np.ones(len(v)); q_ = (n1[a_] * n1[b_]).sum(1); np.minimum.at(r_, a_, q_); np.minimum.at(r_, b_, q_); no = ((r_ < .6) & (w > .6)).astype(float)
    if no.any():
        for _ in range(5): np.maximum.at(no, f.ravel(), np.repeat(no[f].max(1), 4) * .97)
        v = tensiona(v, f, no, .016, h)
    ruim = np.maximum(ruim, beira); n2 = barro.normais(v, f3, 0); a = np.maximum(.85 - w, 0) * (1 - ruim); n = nrm(n2 * (1 - a)[:, None] + n * a[:, None])
    cor = np.tile((.40, .375, .35), (len(v), 1)); casco = _chifre(v, M)
    # (and the bare skin of the lids' rims, darker as in every horse: without it the eye reads round and startled from ten paces)
    R, t = M['cabeca']; casco = np.maximum(casco, 1.8 * borda_do_olho((v - t) @ R))
    cor = cor * (1 - .34 * casco[:, None])
    # (the short dark hair the mane is born in, a hand down the side it falls on: when the mane lifts in the gallop no bare neck shows between the locks)
    from scipy.spatial import cKDTree; Q = _posa(np.array([e[0] for e in CRISTA], float), pesos([e[1] for e in CRISTA], len(CRISTA)), M); u = np.linspace(0, 1, 160); x = np.linspace(0, 1, len(Q)); Q = np.stack([np.interp(u, x, Q[:, a]) for a in range(3)], 1); perto = np.flatnonzero((v[:, 1] > 1.40) & (v[:, 2] > .28)); d, i = cKDTree(Q).query(v[perto]); lado = v[perto, 0] - Q[i, 0]; vai = np.clip((np.where(lado < 0, .085, .022) - d) / np.where(lado < 0, .045, .014), 0, 1) * np.clip((u[i] - .02) / .05, 0, 1) * np.clip((.99 - u[i]) / .03, 0, 1)
    cor[perto] += (np.array([.190, .174, .160]) - cor[perto]) * (vai * vai * (3 - 2 * vai) * .92)[:, None]; return dict(v=v, f=f, n=n, c=cor), M, c


def _cor_do_olho(x, y, fibra=1.):
    """The colours of the globe, seen from before it: x along the lying pupil, y up (1: its radius)."""
    s = lambda a, m, l: np.clip((a - m) / l + .5, 0, 1)[:, None]; e, iris = np.hypot(x / .42, y / .19), np.hypot(x, y); fundo = s(-y, .08, .95)
    castanho = (np.array([.030, .019, .013]) * (1 - fundo) + np.array([.078, .043, .022]) * fundo) * fibra * (1 - .62 * s(iris, .74, .16)); return np.array([.30, .275, .25]) * s(iris, .82, .08) + (1 - s(iris, .82, .08)) * (np.array([.008, .008, .009]) * (1 - s(e, 1, .14)) + castanho * s(e, 1, .14))  # (the light comes in from above, goes through the water and strikes the iris below: there it is amber)
def globos(M, poucos=0):
    """The two eyes: a wet ball, the iris dark, the pupil a lying oval (it lies level with the ground, not with the face). The rings of the net lie where the colours change, so the pupil keeps its line from as near as one looks; the back, which nobody sees, is left out. poucos: for a page, so many meridians and few rings."""
    out = []; ax = nrm(np.array([1, .02, .12])); up = nrm(np.array([0, 1, 0]) - ax * ax[1]); fr = np.cross(ax, up) * -1; w = poucos or 160; b = np.linspace(0, 2 * math.pi, w, endpoint=False); r = np.stack([np.cos(b), np.sin(b)], 1); o = r * (.42, .19)
    pupila, liga, iris = ((0, .93, 1.07), (.5,), (.78, .86, .969)) if poucos else ((0, .3, .6, .8, .93, 1.07), (.2, .4, .6, .8), (.66, .70, .74, .78, .82, .86, .92, .969, .995))
    P = np.stack([o * e for e in pupila] + [o * 1.07 * (1 - u) + r * iris[0] * u for u in liga] + [r * i for i in iris] + [r * .984]); z = np.sqrt(1 - (P ** 2).sum(2)); z[-1] *= -1; n = len(P); fibra = 1. if poucos else 1 + .10 * np.sin(np.tile(b, n) * 19 + 2 * np.sin(np.tile(b, n) * 5))[:, None]
    q = (z[..., None] * ax + P[..., :1] * fr + P[..., 1:] * up).reshape(-1, 3); i = (np.arange(n - 1)[:, None] * w + np.arange(w)).ravel(); j = np.where((i + 1) % w == 0, i + 1 - w, i + 1); cor = _cor_do_olho(q @ fr, q @ up, fibra); R, t = M['cabeca']
    for sx in (1, -1): out.append(dict(v=(H(OLHO['s'], OLHO['t'], OLHO['x']) + q * OLHO['r']) * (sx, 1, 1) @ R.T + t, n=q * (sx, 1, 1) @ R.T, f=np.stack([i, i + w, j + w, j], 1)[:, ::sx], c=cor, k=np.full(len(q), .16)))
    return out


CRISTA = list(zip([(0, 1.524, .335), (0, 1.528, .425), (0, 1.572, .518), (0, 1.700, .608), (0, 1.842, .722), (0, 1.942, .848), (0, 1.983, .945), (0, 1.990, 1.010)], ['torax2', 'torax2', 'pescoco1', 'pescoco2', 'pescoco3', 'pescoco4', 'pescoco4:.5 cabeca:.5', 'cabeca']))
def pelos(c, M, **k):
    """The mane (with the forelock) and the tail. k: m, n, q — strands to a mass, points down a strand, sides of a strand."""
    import crina as cr; cab = {o[0]: o[2] for o in OSSOS}; G = H(OLHO['s'], OLHO['t'], OLHO['x']); return [cr.crina(c, M, CRISTA, H, olho=lambda i, j, x: G + OE1 * i + OE2 * j + np.array([x, 0, 0]), **k), cr.cauda(c, M, [('cauda%d' % i, cab['cauda%d' % i]) for i in range(1, 7)], **k)]


def de_pelo(g):
    """The hair as the studio wants it: its normals, each strand in its own tone, and what its light needs (tg, lg)."""
    import barro, crina as cr; f = g['f']; return dict(g, n=barro.normais(g['v'], np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])), c=np.asarray(cr.COR) * g['tom'][:, None])


def modelo(h=.004, pose='repouso', regiao=None, crina=True, **k):
    """Every body of the horse, for the studio. k: how fine the hair (m, n, q, so)."""
    m, M, c = esculpe(h, pose, regiao); return [m] + globos(M) + ([de_pelo(g) for g in pelos(c, M, **k)] if crina else [])


# ================================================================================================================ looking
VER = {'perfil': dict(giro=90, alto=0, campo=2.32, alvo=(0, 1.03, .22), w=1000, h=940), 'outro-perfil': dict(giro=-90, alto=0, campo=2.32, alvo=(0, 1.03, .22), w=1000, h=940), 'tres-quartos': dict(giro=48, alto=4, campo=2.32, alvo=(0, 1.02, .15), w=940, h=940), 'frente': dict(giro=0, alto=2, campo=2.25, alvo=(0, 1.02, .2), w=640, h=940), 'costas': dict(giro=180, alto=4, campo=2.25, alvo=(0, 1.02, 0), w=640, h=940),
       'costas-meia': dict(giro=140, alto=6, campo=2.32, alvo=(0, 1.02, .1), w=940, h=940), 'de-cima': dict(giro=90, alto=75, campo=2.0, alvo=(0, 1.2, .2), w=1100, h=700), 'cabeca': dict(giro=58, alto=2, campo=.86, alvo=(.06, 1.76, 1.16), w=900, h=900), 'cabeca-perfil': dict(giro=90, alto=0, campo=.86, alvo=(.06, 1.76, 1.16), w=900, h=900), 'cabeca-frente': dict(giro=15, alto=-4, campo=.86, alvo=(.06, 1.78, 1.16), w=700, h=900),
       'pernas': dict(giro=62, alto=2, campo=1.02, alvo=(0, .45, .0), w=1300, h=860), 'pernas-perfil': dict(giro=90, alto=0, campo=1.02, alvo=(0, .45, .0), w=1400, h=860)}
def reduz(m, alvo, fino=None):
    """The same skin with fewer triangles, where the form is quiet (Blender's collapse); normals and colours come from the fine one. fino: 0..1 at each point, how much it is spared."""
    import bpy; from scipy.spatial import cKDTree
    f = np.asarray(m['f']); f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f
    if len(f) <= alvo: return dict(m, f=f)
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('pele'); me.from_pydata(m['v'].tolist(), [], f.tolist()); o = bpy.data.objects.new('pele', me); bpy.context.collection.objects.link(o); d = o.modifiers.new('reduz', 'DECIMATE'); d.ratio = alvo / len(f)
    if fino is not None:
        g = o.vertex_groups.new(name='quieto'); w = np.round((1 - fino) * 20).astype(int)
        for k in range(21): g.add(np.flatnonzero(w == k).tolist(), k / 20, 'REPLACE')
        d.vertex_group = 'quieto'; d.vertex_group_factor = 1.0
    r = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); r.calc_loop_triangles(); v = np.zeros(3 * len(r.vertices)); r.vertices.foreach_get('co', v); v = v.reshape(-1, 3); t = np.zeros(3 * len(r.loop_triangles), np.int32); r.loop_triangles.foreach_get('vertices', t)
    D, i = cKDTree(m['v']).query(v, k=4); p = 1 / (D + 1e-6); p /= p.sum(1, keepdims=True); return dict(v=v, f=t.reshape(-1, 3), n=nrm((m['n'][i] * p[..., None]).sum(1)), c=m['c'][i[:, 0]])


def poupa(m, M, piso=.03, passo=.080):
    """Where the skin turns fast (0..1): the collapse takes the shortest edges first, each weighed by this, so the edges come out long on the flanks and short on the lids, the ears, the tendons."""
    f = np.asarray(m['f']); a = f.ravel(); b = np.roll(f, -1, 1).ravel(); d = np.linalg.norm(m['v'][a] - m['v'][b], axis=1) + 1e-6; q = np.linalg.norm(m['n'][a] - m['n'][b], axis=1) / d; k = np.zeros(len(m['v'])); g = np.zeros(len(k)); np.add.at(k, a, q); np.add.at(g, a, 1); k /= np.maximum(g, 1)
    for _ in range(4): t = np.zeros(len(k)); np.add.at(t, a, k[b]); k = .5 * k + .5 * t / np.maximum(g, 1)
    R, t = M['cabeca']; c = np.linalg.norm(m['v'] - R @ np.array(H(.28, -.08, 0)) - t, axis=1); return np.clip(piso + passo * np.sqrt(k) + .16 * np.clip((.46 - c) / .10, 0, 1), 0, 1)  # (and the head, which is looked at from near)


def _miuda(v, f, n, quais):
    """The triangles that are asked for cut in four, and their neighbours in two or three so that no edge is left open. Returns v, f, n."""
    f = np.asarray(f); q = np.flatnonzero(quais); e = np.sort(np.concatenate([f[q][:, [0, 1]], f[q][:, [1, 2]], f[q][:, [2, 0]]]), 1); N = len(v); u = np.unique(e[:, 0].astype(np.int64) * N + e[:, 1]); i, j = u // N, u % N; m = nrm(n[i] + n[j])
    V = np.concatenate([v, (v[i] + v[j]) / 2]); F, resto = [], f; meio = []
    for k in range(3): c = np.sort(f[:, [k, (k + 1) % 3]], 1); c = c[:, 0].astype(np.int64) * N + c[:, 1]; p = np.minimum(np.searchsorted(u, c), len(u) - 1); meio.append(np.where(u[p] == c, p + N, -1))
    M_ = np.stack(meio, 1); s = (M_ >= 0).sum(1); F = [f[s == 0]]; a, b, c = f[s == 3].T; x, y, z = M_[s == 3].T; F += [np.stack(t, 1) for t in ((a, x, z), (x, b, y), (z, y, c), (x, y, z))]
    for k in range(3):
        r = lambda A, w: A[w][:, [k, (k + 1) % 3, (k + 2) % 3]]; w = (s == 1) & (M_[:, k] >= 0); a, b, c = r(f, w).T; x = r(M_, w)[:, 0]; F += [np.stack(t, 1) for t in ((a, x, c), (x, b, c))]
        w = (s == 2) & (M_[:, k] < 0); a, b, c = r(f, w).T; _, y, z = r(M_, w).T; F += [np.stack(t, 1) for t in ((a, b, y), (a, y, z), (z, y, c))]
    return V, np.concatenate(F).astype(np.int32), np.concatenate([n, m])
def _concorda(n, a, b):
    """A lone point whose way out leaves its neighbours', while they agree among themselves (a sliver of the collapse): it takes theirs, or it is seen as a black grain."""
    g = np.maximum(np.bincount(a, minlength=len(n)), 1)[:, None]; q = np.stack([np.bincount(a, n[b, k], len(n)) for k in range(3)], 1) / g; c = np.linalg.norm(q, axis=1); q /= np.maximum(c, 1e-9)[:, None]; so = ((q * n).sum(1) < .955) & (c > .975); return np.where(so[:, None], q, n)


def _ao_longo(v, n, w, longe=.009, perto=.0022):
    """Evens a rim along itself and never across: each point goes to a bent sheet laid over its neighbours, seen far along the way the skin turns least, near across it."""
    from scipy.spatial import cKDTree; q = np.flatnonzero(w > 0); d, j = cKDTree(v[q]).query(v[q], min(220, len(q))); x = v[q][j] - v[q][:, None]; N = n[q]; Nj = N[j]; ig = (Nj * N[:, None]).sum(2); p = np.exp(-(d / .005) ** 2) * (ig > .3)
    dn = Nj - ig[..., None] * N[:, None]; C = np.einsum('nk,nki,nkj->nij', p, dn, dn) + 1e3 * np.einsum('ni,nj->nij', N, N); t = np.linalg.eigh(C)[1][:, :, 0]; u = np.cross(N, t)  # (the least turning of the normals: the way of the rim)
    a, b, h = (np.einsum('nki,ni->nk', x, e) for e in (t, u, N)); p = np.exp(-(a / longe) ** 2 - (b / perto) ** 2 - (h / .004) ** 2) * (ig > .2); B = np.stack([np.ones_like(a), a / longe, b / perto, (a / longe) ** 2, (b / perto) ** 2, a * b / longe / perto], 2); A = np.einsum('nk,nki,nkj->nij', p, B, B) + 1e-3 * np.eye(6); y = np.linalg.solve(A, np.einsum('nk,nki,nk->ni', p, B, h)[..., None])[:, 0, 0]
    v = v.copy(); v[q] += N * (np.clip(y, -.002, .002) * w[q])[:, None]; return v


def _desvira(v, f, n):
    """The slivers that the collapse folded over (a grain of black in the middle of the neck): their shortest edge is welded, and they are nothing."""
    for _ in range(8):
        a, b, c = f.T; x = np.cross(v[b] - v[a], v[c] - v[a]); A = np.linalg.norm(x, axis=1); mau = np.flatnonzero((A > 1e-12) & ((x * (n[a] + n[b] + n[c])).sum(1) < .25 * A * np.linalg.norm(n[a] + n[b] + n[c], axis=1)))
        if not len(mau): break
        e = f[mau][:, [[0, 1], [1, 2], [2, 0]]]; k = np.argmin(np.linalg.norm(v[e[..., 0]] - v[e[..., 1]], axis=2) + 9 * (e[..., 0] == e[..., 1]), 1); i, j = e[np.arange(len(mau)), k].T; m = (v[i] + v[j]) / 2; v[i] = m; v[j] = m
    return v


def _beira_fina(m, M, corta=True):
    """The rims of the ears: a cord of four millimetres on triangles of four is a saw. They are cut twice as small and evened along themselves."""
    import barro; v, f, n = np.array(m['v'], float), np.asarray(m['f']), np.array(m['n'], float); c = np.asarray(m['c'], float); w = _nas_orelhas(v, M)
    for _ in range(2): v = _ao_longo(v, barro.normais(v, f, 0), w)
    if not corta: n[w > 0] = barro.normais(v, f, 0)[w > 0]; return dict(m, v=v, n=n)
    g = barro.normais(v, f, 0); viva = np.minimum(np.minimum((g[f[:, 0]] * g[f[:, 1]]).sum(1), (g[f[:, 1]] * g[f[:, 2]]).sum(1)), (g[f[:, 2]] * g[f[:, 0]]).sum(1)) < .80; q = viva & (w[f].min(1) > .02); v, f, n = _miuda(v, f, n, q); w = _nas_orelhas(v, M)
    for _ in range(3): v = _ao_longo(v, barro.normais(v, f, 0), w)
    w = w > 0; n[w] = barro.normais(v, f, 0)[w]; from scipy.spatial import cKDTree; j = cKDTree(m['v']).query(v)[1]; k = m.get('k'); return dict(m, v=v, f=f, n=n, c=c[j], **({} if k is None else dict(k=np.asarray(k)[j])))


def _no_anel(v, f, n, mede, raio, lado):
    """The net cut along a ring (mede: how far each point is from its middle, and which way that grows); what is kept is what lies outside it (lado 1) or inside (-1). A point nearer the ring than a third of an edge is moved on to it: no sliver is born. Returns v, f and, for each new point, the two old ones it lies between and the share of the second."""
    v = v.copy(); r, g = mede(v); s = r - raio; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); L = np.full(len(v), 9.); c = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); np.minimum.at(L, e[:, 0], c); np.minimum.at(L, e[:, 1], c)
    g = g - n * (g * n).sum(1, keepdims=True); q = np.abs(s) < .33 * L; v[q] -= (g * (s / np.maximum((g * g).sum(1), .1))[:, None])[q]; s[q] = 0; s = s * lado; A, B, U, onde, T = [], [], [], {}, []
    def novo(a, b):
        k = min(a, b), max(a, b)
        if k not in onde: onde[k] = len(v) + len(A); A.append(k[0]); B.append(k[1]); U.append(s[k[0]] / (s[k[0]] - s[k[1]]))
        return onde[k]
    for t in f[(s[f] < 0).any(1) & (s[f] > 0).any(1)]:
        P = []
        for a, b in zip(t, np.roll(t, -1)):
            if s[a] >= 0: P.append(a)
            if s[a] * s[b] < 0: P.append(novo(a, b))
        T += [(P[0], P[i], P[i + 1]) for i in range(1, len(P) - 1)]
    return v, np.concatenate([f[(s[f] >= 0).all(1) & (s[f] > 0).any(1)], np.array(T, int).reshape(-1, 3)]), (np.array(A, int), np.array(B, int), np.array(U, float))
def _lacos(f):
    """The open edges of a net, chained into loops, each running as its own triangles do."""
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]).astype(np.int64); N = e.max() + 1; vai = dict(e[~np.isin(e[:, 0] * N + e[:, 1], e[:, 1] * N + e[:, 0])].tolist()); L = []
    while vai:
        a = next(iter(vai)); l = []
        while a in vai: l.append(a); a = vai.pop(a)
        L.append(l)
    return L
def _cose(v, A, B):
    """Two loops that run side by side (A about a hole, B about the patch) sewn with the shortest stitches."""
    A = A[::-1]; k = int(np.argmin(np.linalg.norm(v[B] - v[A[0]], axis=1))); B = B[k:] + B[:k]; A, B = A + A[:1], B + B[:1]; i = j = 0; T = []; d = lambda a, b: np.linalg.norm(v[a] - v[b])
    while i < len(A) - 1 or j < len(B) - 1:
        if j == len(B) - 1 or (i < len(A) - 1 and d(A[i + 1], B[j]) <= d(A[i], B[j + 1])): T.append((A[i], A[i + 1], B[j])); i += 1
        else: T.append((B[j + 1], B[j], A[i])); j += 1
    return np.array(T)


def _voltas(q, P, fim, m, k, sob=.0022):
    """A page's net about an eye, laid as a modeller lays it: m meridians and k loops that run round the opening and along the folds, close where the form turns, wide where it is quiet (a collapse leaves teeth in the folds). q: the fine patch; P: its points seen from the side, from the globe's centre; fim: the ring where the loops end; sob: how far the first one lies under the lid."""
    f = q['f']; Y = np.hstack([q['v'], q['n'], q['c'], np.zeros((len(P), 1))])
    def perfil(te):
        """The skin along one meridian, from under the lid, round its rim, out to the ring: how far before the ring each place lies, and there the point, the normal, the colour and the way from the middle."""
        s, t = P @ (-math.sin(te), math.cos(te)), P @ (math.cos(te), math.sin(te)); g = f[(s[f] > 0).any(1) & (s[f] <= 0).any(1) & (t[f] > 0).any(1)]; e = np.stack([g, np.roll(g, -1, 1)], 2); z = s[e] > 0; e = np.sort(e[z[..., 0] != z[..., 1]].reshape(-1, 2, 2), 2); u, i = np.unique(e.reshape(-1, 2), axis=0, return_inverse=True); L = [[] for _ in u]; a, b = u.T; Y[:, 9] = t; w = (s[a] / (s[a] - s[b]))[:, None]; X = Y[a] * (1 - w) + Y[b] * w; fio = []
        for a, b in i.reshape(-1, 2).tolist(): L[a].append(b); L[b].append(a)
        for a in [a for a in range(len(u)) if len(L[a]) == 1]:  # (the longest thread from one edge of the patch to the other)
            l, de = [a], -1
            while (b := [b for b in L[l[-1]] if b != de]): de = l[-1]; l.append(b[0])
            if X[l[0], 9] < X[l[-1], 9] and len(l) > len(fio): fio = l
        X = X[fio]; j = int(np.flatnonzero(X[:, 9] < fim)[-1]); a, b = X[j], X[j + 1]; X = np.vstack([X[:j + 1], a + (b - a) * (fim - a[9]) / (b[9] - a[9])]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[:, :3], axis=0), axis=1))]; s -= s[-1]; return s, X
    vira = lambda x, k0: (x ** 2 + k0 ** 2) ** .25; volta = lambda x: .5 * x + .25 * (np.roll(x, 1, 0) + np.roll(x, -1, 0)); soma = lambda x: np.concatenate([np.zeros((len(x), 1)), np.cumsum(x, 1)], 1)
    # the meridians: closer where the line of the opening turns, at its corners
    te = np.linspace(0, 2 * math.pi, 97); r0 = np.array([perfil(a + 1e-5)[1][:, 9].min() for a in te[:-1]]); r = volta(r0); c = np.r_[r, r[0]][:, None] * np.stack([np.cos(te), np.sin(te)], 1); d = np.diff(c, axis=0); l = np.linalg.norm(d, axis=1); d /= l[:, None]; w = soma((l * vira(volta(np.arccos(np.clip((d * np.roll(d, 1, 0)).sum(1), -1, 1)) / l), 40.))[None])[0]; tm = np.interp(np.arange(m) / m * w[-1], w, te); Q = [perfil(a + 1e-5) for a in tm]
    # the loops: as many to the inch as the form asks along each meridian, and evened round the eye. They are counted from the rim, and the rim passes behind the small flesh of the inner corner, which juts out of its line
    vizinhos = lambda x: np.stack([np.roll(x, i) for i in range(-4, 5)]); linha = vizinhos(vizinhos(r0).max(0)).min(0); e = volta(np.array([s[np.flatnonzero(X[:, 9] <= max(X[:, 9].min(), l - .0004))[-1]] for l, (s, X) in zip(np.interp(tm, te, np.r_[linha, linha[0]]), Q)]))
    r = np.array([np.linspace(max(o - sob, s[0]), 0, 240) for o, (s, _) in zip(e, Q)]); X = np.array([[np.interp(a, s, x) for x in X.T[:9]] for a, (s, X) in zip(r, Q)]).transpose(0, 2, 1); d = np.array([np.convolve(np.pad(np.linalg.norm(np.gradient(nrm(x[:, 3:6]), axis=0), axis=1) / np.gradient(a), 3, 'edge'), np.ones(7) / 7, 'valid') for a, x in zip(r, X)]); d = volta(vira(d, 33.)); w = soma((d[:, 1:] + d[:, :-1]) / 2 * np.diff(r, axis=1)); K = np.array([np.interp(np.linspace(0, 1, k) * w[-1], w, a) for a, w in zip(r, w)])
    for _ in range(3): K = np.maximum(volta(K), r[:, :1])
    X = np.array([[np.interp(a, b, x) for x in y.T] for a, b, y in zip(K, r, X)]).transpose(0, 2, 1).reshape(-1, 9); v, n = X[:, :3], nrm(X[:, 3:6]); a = (np.arange(m)[:, None] * k + np.arange(k - 1)).ravel(); d = (a + k) % (m * k); b, c = a + 1, d + 1; reto = ((n[a] * n[c]).sum(1) >= (n[b] * n[d]).sum(1))[:, None]  # (each square is cut between the two corners that look the same way)
    f = np.concatenate([np.where(reto, np.stack([a, b, c], 1), np.stack([a, b, d], 1)), np.where(reto, np.stack([a, c, d], 1), np.stack([b, c, d], 1))]); w = (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * n[f].sum(1)).sum() < 0; return dict(v=v, n=n, c=X[:, 6:], f=f[:, ::-1] if w else f)


def _divide(X, f, onde, l):
    """Every edge longer than l between two points of onde halved, again and again, on both its sides: a finer net without a crack."""
    while True:
        v = X['v']; u, i = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0, return_inverse=True); i = i.reshape(3, -1).T; c = (np.linalg.norm(v[u[:, 0]] - v[u[:, 1]], axis=1) > l) & onde[u].all(1)
        if not c.any(): return X, f
        novo = np.full(len(u), -1); novo[c] = len(v) + np.arange(c.sum()); a, b = u[c].T; X = {k: np.concatenate([x, (x[a] + x[b]) / 2]) for k, x in X.items()}; onde = np.concatenate([onde, np.ones(len(a), bool)]); v = X['v']; g = novo[i]; q = (g >= 0).sum(1); F = [f[q == 0]]
        for k in range(3):  # (the triangle turned so that what is cut stands first: one side, two, all three)
            a, b, c = f[:, k], f[:, (k + 1) % 3], f[:, (k + 2) % 3]; ab, bc, ca = g[:, k], g[:, (k + 1) % 3], g[:, (k + 2) % 3]; T = lambda s, *t: F.extend(np.stack([x[s] for x in y], 1) for y in t); T((q == 1) & (ab >= 0), (a, ab, c), (ab, b, c)); s = (q == 2) & (ca < 0); T(s, (ab, b, bc)); s1 = s.copy(); s1[s] = np.linalg.norm(v[ab[s]] - v[c[s]], axis=1) < np.linalg.norm(v[a[s]] - v[bc[s]], axis=1); T(s1, (a, ab, c), (ab, bc, c)); T(s & ~s1, (a, ab, bc), (a, bc, c))
            if k == 0: T(q == 3, (a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))
        f = np.concatenate(F)
def _palpebra_fina(m, M, voltas=None, h=.0014, raio=.051, roda=0):
    """The lids are three millimetres of flesh, and the body's net is as coarse as that: it tore the lower one in two. Round each eye the skin is cut out and laid in again on a fine net of its own, straight from the masses (voltas: for a page, a net of so many meridians and loops), without the back of the socket, which nobody sees; the body's skin comes to meet it over a finger's breadth, and the two are sewn along a ring. roda: so far out from it the body's own net is halved down to a like fineness, and laid on the masses too (for the portrait that looks from a palm away)."""
    from scipy.spatial import cKDTree; R, t = M['cabeca']; X = {a: np.array(m[a], float) for a in ('v', 'n', 'c', 'k') if m.get(a) is not None}; f = np.asarray(m['f']); vem = raio + roda + .011; lado = raio + .011 + .004 + h * math.ceil(roda / h); tri = lambda f: np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    for sx in (1, -1):
        g = H(OLHO['s'], OLHO['t'], sx * OLHO['x']); G = R @ g + t
        def mede(v): q = (v - t) @ R - g; i, j = q @ OE1, q @ OE2; r = np.hypot(i, j); return np.where(q[:, 0] * sx > -.045, r, 9.), (i[:, None] * OE1 + j[:, None] * OE2) / np.maximum(r, 1e-9)[:, None] @ R.T  # (seen from the side: so the ring is one ring, whatever the brow does)
        q, _, _ = esculpe(h, regiao=(G - lado, G + lado), M=M); fq = tri(q['f']); fora = np.flatnonzero(np.linalg.norm(q['v'] - G, axis=1) > OLHO['r'] - .00015); T = cKDTree(q['v'][fora]); fundo = T.query(q['v'])[0] > .004; fq = fq[~fundo[fq].any(1) & (mede(q['v'])[0][fq] < raio + .003).any(1)]
        if roda: X, f = _divide(X, f, mede(X['v'])[0] < raio + roda, .0026)
        v = X['v']; d = mede(v)[0]; a = np.flatnonzero((d < vem) & (d > raio - .012)); D, j = T.query(v[a], k=6); p = 1 / (D + 1e-5) ** 2; p /= p.sum(1, keepdims=True); j = fora[j]; w = np.clip((vem - d[a]) / (vem - raio - roda), 0, 1); w = (w * w * (3 - 2 * w))[:, None]; nq = nrm(np.einsum('nk,nkj->nj', p, q['n'][j])); v[a] += nq * ((np.einsum('nk,nkj->nj', p, q['v'][j]) - v[a]) * nq).sum(1, keepdims=True) * w; X['n'][a] = nrm(X['n'][a] * (1 - w) + nq * w)
        u, fq = np.unique(fq, return_inverse=True); q = dict({k: q[k][u] for k in 'vnc'}, f=fq.reshape(-1, 3))
        e = np.median(np.linalg.norm(v[f] - v[np.roll(f, -1, 1)], axis=2)[(d < raio)[f].any(1) & (d > raio)[f].any(1)]); dentro = raio - .55 * e; p = (q['v'] - t) @ R - g; q = _voltas(q, np.stack([p @ OE1, p @ OE2], 1), dentro, *voltas) if voltas else q; vq, fq, sq = _no_anel(q['v'], q['f'], q['n'], mede, dentro, -1); v, f, sv = _no_anel(v, f, X['n'], mede, raio, 1); mais = lambda x, s: np.concatenate([x, x[s[0]] + (x[s[1]] - x[s[0]]) * (s[2][:, None] if x.ndim == 2 else s[2])])
        q = {k: mais(vq if k == 'v' else np.asarray(q[k], float) if k in q else np.full(len(vq), .55), sq) for k in X}; X = {k: mais(v if k == 'v' else x, sv) for k, x in X.items()}; fq = fq + len(X['v']); X = {k: np.concatenate([x, q[k]]) for k, x in X.items()}; v = X['v']; d = mede(v)[0]
        A, B = [[l for l in _lacos(g_) if .032 < d[l].min() and d[l].max() < vem] for g_ in (f, fq)]; assert len(A) == 1 and len(B) == 1, 'the ring about the eye is not one ring: %s, %s' % ([len(l) for l in A], [len(l) for l in B]); f = np.concatenate([f, fq, _cose(v, A[0], B[0])]); u, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); X = {k: x[u] for k, x in X.items()}; v = X['v']; n = X['n'] = nrm(X['n'])
        # (the triangles of the seam evened, within the skin)
        l = min(2 * e, .009); w = np.clip(1 - np.abs(mede(v)[0] - (raio + dentro) / 2) / l, 0, 1); q, i = np.unique(f[w[f].max(1) > 0], return_inverse=True); i = i.reshape(-1, 3); e = np.concatenate([i[:, [0, 1]], i[:, [1, 2]], i[:, [2, 0]]]); a, b = np.concatenate([e, e[:, ::-1]]).T; c = np.maximum(np.bincount(a, minlength=len(q)), 1)[:, None]; x, n = v[q], n[q]
        for _ in range(10): z = np.stack([np.bincount(a, x[b, k], len(q)) for k in range(3)], 1) / c - x; x = x + (z - n * (z * n).sum(1, keepdims=True)) * .5 * w[q][:, None]
        v[q] = x
    X['k'] = X.get('k', np.full(len(v), .55)) - .27 * np.clip(2 * borda_do_olho((v - t) @ R) - 1, 0, 1); return dict(m, f=f.astype(np.int32), **X)  # (the lids' rims are wet: a line of light runs along the lower one)


def _pousa(P, N, v, f, k=10, vira=.0025):
    """The points of a fine net laid on a coarse one: the triangle each falls on (near it, and looking the same way), its three shares there, how far it is (9: nowhere)."""
    from scipy.spatial import cKDTree; a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; fn = nrm(np.cross(b - a, c - a)); T = cKDTree(np.concatenate([a * x + b * y + c * z for x, y, z in ((1 / 3, 1 / 3, 1 / 3), (.66, .17, .17), (.17, .66, .17), (.17, .17, .66), (.46, .46, .08), (.08, .46, .46), (.46, .08, .46))])); Q = []
    for i in range(0, len(P), 16000):
        p, n = P[i:i + 16000], N[i:i + 16000]; t = T.query(p, k=k)[1] % len(f); x = p[:, None] - a[t]; e1, e2 = (b - a)[t], (c - a)[t]; e3 = e2 - e1; d11, d12, d22, x1, x2, x3, d33 = [(i * j).sum(2) for i, j in ((e1, e1), (e1, e2), (e2, e2), (x, e1), (x, e2), (x - e1, e3), (e3, e3))]; det = np.maximum(d11 * d22 - d12 ** 2, 1e-18); u, w = (d22 * x1 - d12 * x2) / det, (d11 * x2 - d12 * x1) / det
        s1, s2, s3 = [np.clip(i / np.maximum(j, 1e-18), 0, 1) for i, j in ((x1, d11), (x2, d22), (x3, d33))]; L = np.stack([np.stack([s1, 0 * s1], 2), np.stack([0 * s2, s2], 2), np.stack([1 - s3, s3], 2)], 2); j = np.linalg.norm(x[:, :, None] - L[..., :1] * e1[:, :, None] - L[..., 1:] * e2[:, :, None], axis=3).argmin(2); L = np.take_along_axis(L, j[..., None, None], 2)[:, :, 0]; dentro = ((u >= 0) & (w >= 0) & (u + w <= 1))[..., None]; u, w = np.where(dentro, np.stack([u, w], 2), L).transpose(2, 0, 1)  # (off the triangle: the nearest point of its sides)
        d = np.linalg.norm(x - u[..., None] * e1 - w[..., None] * e2, axis=2); lado = (fn[t] * n[:, None]).sum(2); j = (d + vira * (1 - lado)).argmin(1); r = np.arange(len(p)); Q.append((t[r, j], np.stack([1 - u - w, u, w], 2)[r, j], np.where(lado[r, j] > .1, d[r, j], 9.)))
    return [np.concatenate(q) for q in zip(*Q)]
def _dos_olhos(v, M): R, t = M['cabeca']; return np.min([np.linalg.norm(v - R @ H(OLHO['s'], OLHO['t'], s * OLHO['x']) - t, axis=1) for s in (1, -1)], 0)
def arestas_do_fino(m, fino, M, poses=(), menos=6e-5):
    """A page's net has few triangles, and what they show depends on the way their edges run. Each edge between two of them is turned to the other diagonal of their square where that one lies nearer the fine skin: along the ridges and the furrows, not across them (the crest of the face was a string of beads, the hoof's line on the ground a saw). The eyes' loops stay as they were laid. poses: the same points, and their ways out, in moments of the gaits — a fold that shuts must not turn a triangle over because its edge was turned (a third of a millimetre is worth a triangle that no longer does)."""
    from scipy.spatial import cKDTree; v, n, f, P, N = m['v'], m['n'], np.array(m['f']), fino['v'], fino['n']; T = cKDTree(P); K = len(v); onde = _dos_olhos(v, M) > .050
    def longe(a, b):
        r = 0
        for u in (.25, .5, .75): x = v[a] * (1 - u) + v[b] * u; d, i = T.query(x, k=6); i = i[np.arange(len(x)), np.where((N[i] * (n[a] * (1 - u) + n[b] * u)[:, None]).sum(2) > .3, d, 9.).argmin(1)]; r = r + np.abs(((x - P[i]) * N[i]).sum(1))
        return r / 3
    canto = lambda a, b, c: np.arccos(np.clip((nrm(v[b] - v[a]) * nrm(v[c] - v[a])).sum(1), -1, 1)); agudo = lambda a, b, c: np.minimum(np.minimum(canto(a, b, c), canto(b, c, a)), canto(c, a, b)); concorda = lambda a, b, c, v=v, n=n: (nrm(np.cross(v[b] - v[a], v[c] - v[a])) * nrm(n[a] + n[b] + n[c])).sum(1)
    def pior(a, b, c):
        r = np.full(len(a), .3)
        for V, W in poses: r = np.minimum(r, concorda(a, b, c, V, W))
        return r
    for _ in range(12):
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]).astype(np.int64); o = np.concatenate([f[:, 2], f[:, 0], f[:, 1]]); t = np.tile(np.arange(len(f)), 3); k = e.min(1) * K + e.max(1); s = np.argsort(k, kind='stable'); u, i, q = np.unique(k[s], return_index=True, return_counts=True); i = i[q == 2]; A, B = s[i], s[i + 1]; a, b, c, d = e[A, 0], e[A, 1], o[A], o[B]; j = onde[a] & onde[b] & onde[c] & onde[d] & (e[B, 0] == b) & ~np.isin(np.minimum(c, d) * K + np.maximum(c, d), u) & (concorda(c, a, d) > .55) & (concorda(d, b, c) > .55); novo = np.minimum(agudo(c, a, d), agudo(d, b, c)); j = np.flatnonzero(j & ((novo > .19) | (novo > np.minimum(agudo(a, b, c), agudo(b, a, d))))); a, b, c, d = a[j], b[j], c[j], d[j]; g, antes, novo = longe(a, b) - longe(c, d), np.minimum(pior(a, b, c), pior(b, a, d)), np.minimum(pior(c, a, d), pior(d, b, c)); g = np.where((novo >= .3) | (novo > antes), g + 4e-4 * (novo - antes), -1); usado = set(); feitas = set()
        for x in np.argsort(-g):
            t1, t2 = int(t[A[j[x]]]), int(t[B[j[x]]]); k = min(c[x], d[x]), max(c[x], d[x])
            if g[x] < menos: break
            if t1 not in usado and t2 not in usado and k not in feitas: f[t1], f[t2] = (c[x], a[x], d[x]), (d[x], b[x], c[x]); usado |= {t1, t2}; feitas.add(k)
        if len(feitas) < 3: break
    return dict(m, f=f)
def luz_do_fino(m, fino, M, solto=.3, macio=.15):
    """The fine skin's light on a page's: the normals which, spread over its triangles, come nearest to the fine one's everywhere (least squares), and not only at the points, where a muscle narrower than a triangle is lost. solto, macio: how much of its own and of its neighbours' each point keeps (with less, every triangle shows its creases). The hooves and the eyes keep theirs."""
    from scipy.sparse import coo_matrix, diags; from scipy.sparse.linalg import splu; v, f, n0 = m['v'], np.asarray(m['f']), nrm(m['n']); P, N, g = fino['v'], nrm(fino['n']), np.asarray(fino['f']); K = len(v); a = np.bincount(g.ravel(), np.repeat(np.linalg.norm(np.cross(P[g[:, 1]] - P[g[:, 0]], P[g[:, 2]] - P[g[:, 0]]), axis=1), 3), len(P)); t, u, d = _pousa(P, N, v, f); q = np.flatnonzero((d < .006) & (a > 0)); B = coo_matrix((u[q].ravel(), (np.repeat(np.arange(len(q)), 3), f[t[q]].ravel())), (len(q), K)).tocsr(); w = np.asarray(B.T @ a[q]); w = np.maximum(w, 1e-3 * np.median(w))
    e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); i, j = e.T; k = macio * np.minimum(w[i], w[j]) / 3; L = coo_matrix((np.concatenate([k, k, -k, -k]), (np.concatenate([i, j, i, j]), np.concatenate([i, j, j, i]))), (K, K)); n = nrm(splu((B.T @ diags(a[q]) @ B + L + diags(solto * w)).tocsc()).solve(np.asarray(B.T @ (a[q][:, None] * N[q])) + solto * w[:, None] * n0)); seu = (_chifre(v, M) > .02) | (_dos_olhos(v, M) < .040); n[seu] = n0[seu]; return dict(m, n=n)


def _parede(o, M):
    """The wall of a hoof, unrolled. Returns three functions: a point to (angle about the wall's middle, height, how far outside the wall, whether it is of this foot) in the standing square; back again; and the wall's way out there."""
    R, t = M[o]; T = 'T' in o; sx = np.array([-1. if o.endswith('D') else 1., 1, 1]); w = .94 if T else 1.; c = np.array(ARTIC['cascoT' if T else 'casco'], float); P, Q = PAREDE
    def raio(g, e): s, k = np.sin(g), np.cos(g); return (np.abs(k / np.where(k >= 0, e[2], e[3])) ** e[6] + np.abs(s / np.where(s >= 0, e[4] * w, e[5] * w)) ** e[6]) ** (-1 / e[6])
    meio = lambda y: P[1] + (Q[1] - P[1]) * np.clip(y / Q[0], 0, 1); ate = lambda g, y: raio(g, P) + (raio(g, Q) - raio(g, P)) * np.clip(y / Q[0], 0, 1)
    def vai(p): q = (p - t) @ R * sx - c * (1, 0, 1); z = q[:, 2] - meio(q[:, 1]); g = np.arctan2(q[:, 0], z); return g, q[:, 1], np.hypot(q[:, 0], z) - ate(g, q[:, 1]), (np.hypot(q[:, 0], q[:, 2]) < .13) & (np.abs(q[:, 1]) < .1)
    def volta(g, y, d): r = ate(g, y) + d; return (np.stack([r * np.sin(g), y, meio(y) + r * np.cos(g)], 1) + c * (1, 0, 1)) * sx @ R.T + t
    def fora(g, y): e = 1e-4; a, b = volta(g + e, y, 0 * g) - volta(g - e, y, 0 * g), volta(g, y + e, 0 * g) - volta(g, y, 0 * g); return nrm(nrm(np.cross(a, b)) * sx[0] - R[:, 1] * (.45 * np.clip(1 - y / .004, 0, 1))[:, None])  # (worn round where it treads)
    return vai, volta, fora


def _cascos_de_novo(m, M, K=28, alto=.024):
    """A page's hooves, laid by hand: the wall in bands of K places round, straight on its own surface, and a plate where it treads. The collapse had bitten pieces out of the line on the ground, and spent on the sole, which nobody sees, more than on the wall. alto: how high above the ground they are sewn to the net that is there."""
    X = {a: np.array(m[a], float) for a in ('v', 'n', 'c', 'k') if m.get(a) is not None}; f = np.asarray(m['f'])
    for o in CASCOS:
        vai, volta, fora = _parede(o, M); R = M[o][0]; q = np.linspace(-math.pi, math.pi, 721); p = volta(q, 0 * q, 0 * q); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; g = np.interp(np.arange(K) / K * s[-1], s, q)
        def mede(v): _, y, _, b = vai(v); return np.where(b, y, 9.), np.tile(R[:, 1], (len(v), 1))
        v, f, (a, b, u) = _no_anel(X['v'], f, X['n'], mede, alto, 1); X['v'] = v; X = {k: np.concatenate([x, x[a] + (x[b] - x[a]) * (u[:, None] if x.ndim == 2 else u)]) for k, x in X.items()}; i, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); X = {k: x[i] for k, x in X.items()}; N = len(X['v'])
        L = [l for l in _lacos(f) if np.abs(mede(X['v'][l])[0] - alto).max() < .004]; assert len(L) == 1, 'the ring about the hoof is not one ring: %s' % [len(l) for l in L]
        h = g[::2] + (g[1] - g[0]) / 2; um = np.ones(K); faixa = [volta(g, y * um, 0 * um) for y in (0, .0045, .014)]; sola = [volta(h, .0015 + 0 * h, -.011 + 0 * h), volta(h[:1] * 0, h[:1] * 0 + .004, h[:1] * 0 - .06)]; V = np.concatenate(faixa + sola); w = np.concatenate([fora(g, y * um) for y in (0, .0045, .014)] + [np.tile(-R[:, 1], (K // 2 + 1, 1))]); k = np.arange(K); d = (k + 1) % K; F = [np.stack(t, 1) for r in (0, K) for t in ((r + k, r + d, r + K + d), (r + k, r + K + d, r + K + k))]; j = k // 2; e = (j + 1) % (K // 2); par = k % 2 == 0; S = 3 * K
        F += [np.stack([k, S + j, d], 1), np.stack([d, S + j, S + e], 1)[~par], np.stack([S + np.arange(K // 2), np.full(K // 2, S + K // 2), S + (np.arange(K // 2) + 1) % (K // 2)], 1)]; F = np.concatenate(F); x = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vira = (x * w[F].sum(1)).sum(1) < 0; assert vira.all() or not vira.any(), 'the hoof is laid inside out in part'; F = F[:, ::-1] if vira[0] else F; novo = dict(v=V, n=w, c=np.tile(X['c'][L[0]].mean(0), (len(V), 1)), k=np.full(len(V), .55)); X = {a: np.concatenate([x, novo[a]]) for a, x in X.items()}
        B = [l for l in _lacos(F) if vai(V[l])[1].min() > .010]; assert len(B) == 1, len(B); f = np.concatenate([f, F + N, _cose(X['v'], L[0], [N + a for a in B[0]])])
    return dict(m, f=f.astype(np.int32), **X)


def _casco(m, M, corta=True):
    """The hooves: the wall meets the ground in one clean line, where the net left a saw of two millimetres. What lies about that line goes to the wall, to the ground, or (what stands between them) to the line itself; corta: with the triangles there, and those of the coronet, cut twice as small first."""
    from scipy.spatial import cKDTree; v, f, n = np.array(m['v'], float), np.asarray(m['f']), np.array(m['n'], float); velho = v.copy(); pes = [_parede(o, M) for o in CASCOS]
    if corta:
        h = _chifre(v, M); quer = (h[f].min(1) < .97) & (h[f].max(1) > .03)
        for vai, _, _ in pes: g, y, d, b = vai(v); quer |= (b & (np.hypot(np.maximum(y, 0), d) < .008))[f].any(1)
        v, f, n = _miuda(v, f, n, quer)
    seu = np.zeros(len(v), bool)
    for vai, volta, fora in pes:
        g, y, d, b = vai(v); seu |= b; larga = .0022 if corta else .0035; q = np.flatnonzero(b & (y < .012) & (d > -.012)); g, y, d = g[q], np.maximum(y[q], 0), np.minimum(d[q], 0); perto = lambda x: np.clip((.012 - x) / .007, 0, 1); linha = (np.abs(y + d) < larga) & (y < .007)
        parede = ~linha & (y > -d); Y, D = np.where(parede, y, y * (1 - perto(-d))), np.where(parede, d * (1 - perto(y)), d); Y[linha] = D[linha] = 0; v[q] = volta(g, Y, D); a = np.where(linha, 1, parede * perto(y))[:, None]; n[q] = nrm(n[q] * (1 - a) + a * fora(g, Y))
    j = cKDTree(velho).query(v)[1]; cor = np.asarray(m['c'], float)[j]; cor[seu] = np.array([.40, .375, .35]) * (1 - .34 * _chifre(v[seu], M)[:, None]); h = m.get('k'); return dict(m, v=v, f=f, n=n, c=cor, **({} if h is None else dict(k=np.asarray(h)[j])))


def alisa(m, M, n=10, fina=None, olho=None, roda=0):
    """After the collapse: evens the teeth it leaves on the thin edges (Taubin's two strokes, which do not shrink) — whole on the head, half on the body, nothing on the hooves, whose edges are sharp. fina: with the ears', the hooves' and the eyes' own finer nets; olho: the eyes' alone, so many meridians and loops each (a page's); roda: how far about the eyes the body's net is made fine too (a portrait's)."""
    import barro; f = np.asarray(m['f']); a = f.ravel(); b = np.roll(f, -1, 1).ravel(); a, b = np.concatenate([a, b]), np.concatenate([b, a]); v = np.array(m['v'], float); g = np.maximum(np.bincount(a, minlength=len(v)), 1)[:, None]
    R, t = M['cabeca']; c = np.linalg.norm(v - R @ np.array(H(.28, -.08, 0)) - t, axis=1); w = np.maximum(np.clip((.46 - c) / .10, 0, 1), .5 * np.clip((v[:, 1] - .10) / .05, 0, 1))[:, None]
    for i in range(2 * n): v += (np.stack([np.bincount(a, v[b, k], len(v)) for k in range(3)], 1) / g - v) * w * (.5 if i % 2 == 0 else -.52)
    # (where the collapse folded the net over itself, a point or two that look away from what the fine skin says: they go back among their neighbours and keep the fine skin's way out)
    g2 = barro.normais(v, f); no = ((g2 * m['n']).sum(1) < .7).astype(float)[:, None]; quieto = np.stack([np.bincount(a, m['n'][b, k], len(v)) for k in range(3)], 1) / g; no *= np.linalg.norm(quieto, axis=1)[:, None] > .93; torto = no[:, 0] > 0
    for _ in range(2): np.maximum.at(no, a, no[b] * .8)
    for _ in range(12): v += (np.stack([np.bincount(a, v[b, k], len(v)) for k in range(3)], 1) / g - v) * no * .8
    g2 = barro.normais(v, f); torto |= (no[:, 0] > 0) & ((g2 * m['n']).sum(1) < .93); v = _desvira(v, f, m['n']); n = _concorda(np.where((w > 0) & ~torto[:, None], g2, m['n']), a, b); m = dict(m, v=v, f=f, n=n)
    if fina == 'corta' or olho: m = _palpebra_fina(m, M, olho, roda=roda)
    if olho: m = _cascos_de_novo(m, M)
    if fina: m = _beira_fina(m, M, fina == 'corta')
    return _casco(m, M, fina == 'corta')


def junta_corpos(L):
    """One model of many bodies: v, f, n, c, k, and what the light of the hair needs (tg, lg: nothing where there is no hair)."""
    V, F, o = [], [], 0; q = lambda a, nada: np.concatenate([np.asarray(m[a]) if m.get(a) is not None else nada(len(m['v'])) for m in L]).astype(np.float32); zero = lambda n: np.zeros((n, 3))
    for m in L: f = np.asarray(m['f']); F.append((np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f) + o); o += len(m['v'])
    return dict(v=q('v', zero), f=np.concatenate(F).astype(np.int32), n=q('n', zero), c=q('c', zero), k=q('k', lambda n: np.full(n, .55)), tg=q('tg', zero), lg=q('lg', zero))


if __name__ == '__main__':
    k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); r = [a for a in sys.argv[1:] if '=' not in a]; t = time.time(); L = modelo(float(k.get('h', .003)), k.get('pose', 'repouso'), crina=k.get('crina', '1') != '0', m=int(k.get('m', 30)), so=int(k.get('so', 13)), q=3); t1 = time.time() - t
    if int(k.get('pele', 290000)): M = ESQ.quadros(POSES[k.get('pose', 'repouso')]); L[0] = alisa(reduz(L[0], int(k.get('pele', 290000)), poupa(L[0], M)), M, fina='corta', roda=.026)
    m = junta_corpos(L); np.savez_compressed(r[0], **m); print('%d points, %d triangles; %.1f s the sculpture, %.1f s in all' % (len(m['v']), len(m['f']), t1, time.time() - t))
