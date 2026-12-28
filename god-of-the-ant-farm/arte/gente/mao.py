# mao: the master arm and its hand. One solid (mao.c: the flesh round a posed skeleton of nineteen bones a hand) and the numbers that make a
# person of it: the sex, the YEARS, the work; the gesture is other angles in the same bones. Millimetres; a LEFT arm in its person's own frame
# (+y up, the face toward +z, the middle of the eyes at y = 1700) — a right one is made in a mirror. The models go out in metres.
#   python arte/gente/mao.py caneca|dado|pousada|solto|aberta-um|aberta-dois OUT.npz [MUG.npz [HELD.npz]]      one arm (his with the mug, his given, hers laid on it, hers that hangs) or one open hand; HELD: the mug where he holds it
#   python arte/gente/mao.py junta OUT.npz A.npz B.npz      two arms in one file        ... confere A.npz ...      a kept model opened again, what is wrong with it said        ... mede      the measures of the two hands
import ctypes, hashlib, math, os, re, subprocess, sys, tempfile, time
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
AQUI = os.path.dirname(os.path.abspath(__file__)); F32 = np.float32; sys.path.insert(0, AQUI)
import cabeca
_p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
_l, _f = ctypes.c_long, ctypes.c_float
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
rad = math.radians
FONTE = open(os.path.join(AQUI, 'mao.c')).read()
NOMES = sorted(set(re.findall(r'\bP\((\w+)\)', FONTE)) - {'n'}); TABS = sorted(set(re.findall(r'\bT_(\w+)', FONTE)))
MAO, ANTE, BRACO = 20, 21, 22
COMPRIDO = dict(ded=([-1, 0, 1, 2, 3], [-74, 0, 46, 73, 97.5]), pol=([0, 1, 2, 3], [0, 46, 80, 108.5]))                                     # (how long the bones of a finger are, one after another)
_LIB = None


def lib():
    """The solid, compiled once: the names of the numbers are written before it."""
    global _LIB
    if _LIB is None:
        c = 'enum {%s, P_FIM};\nenum {%s, T_FIM};\n' % (', '.join('P_' + n for n in NOMES), ', '.join('T_' + n for n in TABS)) + FONTE; base = os.path.join(tempfile.gettempdir(), 'mao-' + hashlib.md5(c.encode()).hexdigest()[:10])
        if not os.path.exists(base + '.so'): meu = '%s.%d' % (base, os.getpid()); open(meu + '.c', 'w').write(c); subprocess.run(['cc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', meu + '.c', '-o', meu + '.t', '-lm'], check=True); os.remove(meu + '.c'); os.replace(meu + '.t', base + '.so')      # (each under its own name: two that start together never spoil each other's)
        _LIB = ctypes.CDLL(base + '.so'); _LIB.malha.restype = _l
    return _LIB


# ------------------------------------------------------------------ the numbers of the master ------------------------------------------------------------------
def mestra(mulher=0.):
    """The hand of thirty years, a man's or a woman's (or between): P the numbers, T the tables along each bone (in halves of the finger's breadth), the skeleton, the lumps and the lines.
    The hand's frame: x toward the thumb, y toward the fingers, z out of the back, the middle of the wrist at 0."""
    m = lambda h, w: h + (w - h) * mulher; cx, cy, cz = m(1, .874), m(1, .906), m(1, .86)
    G = dict(  # the skeleton: where each palm bone starts and ends, the lengths of the three bones of each finger, the half breadth at the middle joint, the turn of its back
        base=np.array([[19, 13, -7], [13, 14, 4], [3, 12, 6.5], [-7, 13, 5], [-16, 15, .5]], float) * [cx, cy, cz], junta=np.array([[0, 0, 0], [30.8, 86, 4], [7.8, 88, 7], [-13.6, 82.5, 4.5], [-32.6, 74, 1]], float) * [cx, cy, cz],
        dedos=np.array([[46, 34, 28.5], [45.5, 26, 23], [49.5, 30, 24.5], [47, 29, 24.5], [39.5, 22.2, 22.8]], float) * m(1, .912), b=np.array([m(11.4, 9.55), m(9.35, 8.3), m(9.4, 8.3), m(8.95, 7.85), m(7.95, 6.85)]), abre=[0, 3.5, 0, -4, -9], rola=[0, 7, 1, -6, -15])
    P = dict(giro=0, costas_n=2.35, barriga_n=2.1, ponta_n=2.15, junta_k=.36, arco_raiz=m(1.35, 1.95), arco_junta=m(.92, 1.15), arco_pulso=36, costas_ponta=2.0, rebordo=.16, cede=.9, prega_incha=m(1.1, .8), ponta_c=m(.92, 1.0), polegar_c=1., palma_junta=m(13, 13), no_junta=m(7, 7), vale_4=m(2.2, 2.1), vale_f=m(1.2, .7), vale_l=m(9, 8), ponta_nb=2.9, reto_k=m(1.17, 1.), reto_ruga=m(.5, .32), punho_de=12, punho_ate=46, palma_carne=28, 
        carpo_x=m(1, 1), carpo_y=m(14, 12.5), carpo_z=m(-3.4, -3.6), carpo_a=m(28, 23), carpo_b=m(32, 30), carpo_c=m(17.4, 13.6), carpo_k=16, pulso_k=m(23, 22),
        hipo_x=m(-24.6, -21.8), hipo_y=m(44, 39), hipo_z=m(-7, -6.4), hipo_a=m(12.2, 10.6), hipo_b=m(50, 43), hipo_c=m(13.6, 11.8), hipo_k=20,
        tenar_a=m(16.5, 15), tenar_b=m(36, 32.5), tenar_c=m(15, 13.6), tenar_x=m(-7, -6), tenar_y=.42, tenar_z=m(7, 6), tenar_k=16, tenar_junta=17, garfo_x=m(4, 3.4), garfo_z=m(-3, -2.5), garfo_i=m(4, 3.4), garfo_j=m(-5, -4.4), garfo_r=m(8.6, 7.4), garfo_k=16,
        teia_k=14, teia_fora=0, teia_baixa=0, teia_y=.36, teia_z=m(-3.5, -3), teia_r=m(5.2, 4.4), teia_kk=13, raiz_de=6, raiz_ate=m(24, 22), encosta_k=5.0,
        cot_osso=m(1, .6), braco_sulco=m(2.6, 1.3), braco_ventre=m(4.2, 2.8), corte=.45,
        nos_prega=m(.26, .12), nos_larga=.70, nos_fofo=m(.30, .18), prega_dedo=m(.52, .40), prega_larga=m(1.35, 1.15),
        unha_l=m(.665, .62), unha_pol=1.0, unha_c=m(1.40, 1.55), unha_sai=m(.11, .10), unha_oval=m(.44, .52), unha_dobra=m(.34, .26), unha_e=m(.42, .34), unha_meio=m(.12, .10), unha_baixa=m(.12, .09), unha_risca=0, unha_onda=0,
        pele_larga=m(.14, .08), pele_fina=.012, incha=.45, aperta=.15)
    T = dict(
        giro={-.25: 0, 0: 0, .2: .08, .45: .34, .7: .70, .9: .95, 1: 1, 1.24: 1},
        # the forearm from the elbow (0) to the wrist (1): toward the thumb, toward the little finger, the back, the inside
        ante_r={-.25: m(37, 31), 0: m(42, 35), .15: m(47, 39.5), .33: m(47, 39.5), .5: m(41, 34), .7: m(33.5, 27.5), .85: m(29.8, 25.2), 1: m(28., 23.8), 1.1: m(27.6, 23.7), 1.24: m(24, 20.6)},
        ante_u={-.25: m(35, 30), 0: m(41, 34.5), .15: m(46.5, 39), .33: m(46.5, 39), .5: m(40.5, 34), .7: m(33, 27.5), .85: m(31.6, 25.8), 1: m(29., 24.7), 1.1: m(28.3, 24.4), 1.24: m(24, 20.8)},
        ante_d={-.25: m(30, 26), 0: m(34, 29), .15: m(37, 31.5), .33: m(37.5, 31.5), .5: m(33, 28), .7: m(26, 22.3), .85: m(20.6, 17.8), 1: m(16.2, 13.6), 1.1: m(14.7, 11.8), 1.24: m(12.2, 9.8)},
        ante_v={-.25: m(33, 28), 0: m(39, 33), .15: m(43, 36.5), .33: m(43, 36.5), .5: m(37, 31), .7: m(28, 23.5), .85: m(22, 18.5), 1: m(20.3, 16.8), 1.1: m(19.6, 16.2), 1.24: m(15.6, 12.8)},
        # the upper arm from the shoulder (0) to the elbow (1): the outside, the inside, the front, the back
        braco_l={0: m(46, 40), .45: m(43, 36.5), .7: m(40, 34), .88: m(39, 33), 1: m(37, 31.5), 1.12: m(33, 28)}, braco_m={0: m(46, 40), .45: m(43, 37), .7: m(39, 34), .88: m(37, 32.5), 1: m(37, 32), 1.12: m(33, 28)},
        braco_f={0: m(50, 42), .45: m(49, 40.5), .7: m(45, 37.5), .88: m(37, 31.5), 1: m(31, 27), 1.12: m(28, 24)}, braco_t={0: m(50, 43), .45: m(46, 39.5), .7: m(41, 35), .88: m(34, 29.5), 1: m(29, 25), 1.12: m(26, 22)},
        # a finger with its bone of the palm: -1 the wrist, 0 the knuckle, 1 the middle joint, 2 the last one, 3 the tip
        ded_w={-1: .84, -.7: .96, -.4: 1.08, -.15: 1.17, 0: 1.19, .15: 1.11, .35: .95, .55: .875, .75: .91, .92: .985, 1.03: .99, 1.2: .93, 1.5: .835, 1.72: .84, 1.92: .865, 2.05: .86, 2.25: .835, 2.5: .795, 2.75: .69, 3: .54},
        ded_d={-1: 0.90, -.7: .98, -.4: .90, -.15: .90, 0: .93, .15: .86, .4: .765, .65: .765, .88: .84, 1: .86, 1.15: .80, 1.5: .665, 1.8: .675, 1.97: .69, 2.2: .635, 2.5: .565, 2.75: .50, 3: .41},
        ded_p={-1: 1.2, -.7: 1.15, -.4: 1.42, -.15: 1.86, 0: 1.90, .2: 1.50, .38: 1.27, .55: 1.20, .7: 1.17, .85: 1.05, 1: .90, 1.2: .99, 1.48: 1.09, 1.75: .97, 2: .83, 2.2: .90, 2.42: .975, 2.64: .99, 2.82: .88, 3: .67},
        # the thumb: 0 the wrist, 1 its knuckle, 2 its joint, 3 its tip
        pol_w={0: .80, .4: .86, .8: .93, 1: .96, 1.2: .94, 1.45: .89, 1.7: .91, 1.95: .97, 2.2: .99, 2.45: 1.0, 2.7: .92, 3: .72}, pol_d={0: .8, .4: .78, .8: .86, 1: .88, 1.4: .78, 1.75: .76, 2: .76, 2.3: .64, 2.6: .54, 3: .42}, pol_p={0: .9, .4: 1.0, .8: 1.02, 1: .94, 1.3: 1.02, 1.65: .94, 2: .76, 2.2: .92, 2.5: 1.06, 2.75: .94, 3: .64})
    B = [  # lumps and hollows: the bone they are of, where in it (across, the part of its length, out of the back), how wide each way, how high
        ['concavo', MAO, (m(-1, -3), m(48, 51) * cy, m(-17, -15)), (17 * cx, 28 * cy, 13), m(-3.6, -2.2)],
        ['coxim1', MAO, (17.5 * cx, 97 * cy, m(-13, -11)), (6.5 * cx, 9 * cy, 9), m(1.9, 2.0)], ['coxim2', MAO, (-2.5 * cx, 96 * cy, m(-12.5, -10.5)), (6.5 * cx, 9 * cy, 9), m(2.2, 2.2)], ['coxim3', MAO, (-21 * cx, 90 * cy, m(-14, -12)), (6.5 * cx, 9 * cy, 9), m(2.2, 2.2)]]
    return dict(P=P, T=T, G=G, B=B, L=[], m=mulher)


def bola(H, nome, osso, c, r, h, curva=None):
    """A lump (or a hollow) put in a bone's frame. curva: (finger, joint, how high when the joint is bent a radian more) — flesh that changes with the bending."""
    H['B'].append([nome, osso, c, r, h, curva])


def linha(H, nome, pts, a, w, costas=True, e=0., alc=7., raio=0.):
    """A line of the skin: (bone, across, part of its length) from place to place — on the forearm and the upper arm `across` is the angle round it (0 the thumb's side, 90 the back, 180 the little
    finger's, 270 the inside) —, its height (negative: a fold) and its width at each (raio: how far from the bone its way is measured, for one that goes round the arm: on the bone itself it goes nowhere)."""
    H['L'].append(dict(p=pts, a=a, w=w, costas=costas, e=e, alc=alc, raio=raio))


def formas(H, osso=1., veia=1.):
    """What lies under the skin and shows: the heads of the bones, the tendons of the back, the veins that cross over them, the cords of the wrist, the edge of the ulna."""
    m = H['m']; cx, cy = 1 + (.874 - 1) * m, 1 + (.906 - 1) * m; J = H['G']['junta']; b = H['G']['b']; M = lambda x, y: (MAO, x * cx, y * cy)
    for f in range(1, 5):  # (a knuckle is a wedge drawn out toward the wrist under its tendon, not a ball: nearly nothing in the open hand, an edge in the closed one)
        bola(H, 'no%d' % f, 4 * f, (0, .93, .82 * b[f]), (.62 * b[f], 1.15 * b[f], .8 * b[f]), -.25 + .30 * osso, (4 * f + 1, (.9 + .9 * osso) * (1, 1.1, .5, .35)[f - 1]))
        x = .16 * J[f][0]; linha(H, 'tendao%d' % f, [M(x / cx + 1.5, 4), (4 * f, .10 * b[f] if f == 4 else 0, .34), (4 * f, 0, .64), (4 * f, 0, .86), (4 * f, 0, .99)], [q * osso * (1, 1, 1, .5)[f - 1] for q in (0, .25, .85, 1.1, .5)], [3.0, 2.5, 2.1, 2.0, 2.4], e=.7, alc=9)
        for l in (-1, 1): bola(H, 'condilo%d' % f, 4 * f + 1, (l * .50 * b[f], .99, .52 * b[f]), (.42 * b[f], .55 * b[f], .5 * b[f]), 0, (4 * f + 2, .55 + .25 * osso)); bola(H, 'lado%d' % f, 4 * f + 1, (l * .92 * b[f], 1.0, .10 * b[f]), (.40 * b[f], .85 * b[f], .55 * b[f]), (.08 + .28 * osso) * (.9, 1.35, 1., .55)[f - 1])
    for f in range(1, 4): i, j = J[f], J[f + 1]; c = (i + j) / 2; bola(H, 'vale%d' % f, MAO, (c[0], c[1] - 3 * cy, c[2] + 9 * cx), (6.5 * cx, 14 * cy, 8), -.12 - .20 * osso)
    bola(H, 'no0', 0, (0, 1., .8 * b[0]), (.7 * b[0], .8 * b[0], .7 * b[0]), .25 + .5 * osso, (1, .8)); [bola(H, 'condilo0', 1, (l * .5 * b[0], .99, .5 * b[0]), (.42 * b[0], .5 * b[0], .5 * b[0]), 0, (2, .7)) for l in (-1, 1)]
    # the thumb's two cords and the hollow between them; the muscle that fills the web's back
    linha(H, 'longo', [M(4, -10), M(13, 8), (0, -.35 * b[0], .55), (0, -.1 * b[0], .92), (1, 0, .8)], [0, .30 * osso + .02, .42 * osso + .04, .40 * osso, 0], [3.2, 3.0, 2.6, 2.0, 1.6], e=.9); linha(H, 'curto', [(ANTE, 28, .93), (0, .28 * b[0], .12), (0, .22 * b[0], .55), (0, 0, .95)], [0, .35 * osso + .08, .45 * osso, 0], [3.4, 3.0, 2.5, 2.0], e=.8)
    bola(H, 'tabaqueira', 0, (-.30 * b[0], .10, .95 * b[0]), (6.5 * cx, 11 * cy, 7), -.35 - 1.4 * osso); bola(H, 'primeiro', 4, (.95 * b[1], .45, .25 * b[1]), (6 * cx, 17 * cy, 8 * cx), 1.2)
    # the wrist: the ulna's knob, the thumb side's bone, the cords of the inside, the little hard hill at the palm's corner
    bola(H, 'cabeca_ulna', ANTE, (128, .945, 'fora'), (8.5 * cx, 9.5 * cy, 8), 2.0 + 1.6 * osso); bola(H, 'radio', ANTE, (6, .985, 'fora'), (9 * cx, 10, 8), .8 + .5 * osso); linha(H, 'palmar', [(ANTE, 268, .62), (ANTE, 270, .8), (ANTE, 270, .96), M(1, 6)], [0, .5 * osso + .1, .85 * osso + .15, 0], [3, 2.6, 2.3, 2.3], costas=False, e=.5); linha(H, 'flexor', [(ANTE, 296, .60), (ANTE, 300, .8), (ANTE, 304, .97)], [0, .7 * osso + .1, .3 * osso], [3, 2.6, 2.4], e=.5)
    bola(H, 'pisiforme', MAO, (-21 * cx, 11 * cy, -14 * cx), (6 * cx, 7 * cy, 7), 1.5)
    # the forearm: the edge of the ulna, the long furrow before the outer muscles, the thumb's muscle coming off the arm
    linha(H, 'ulna', [(ANTE, 118, .06), (ANTE, 142, .3), (ANTE, 150, .6), (ANTE, 138, .88)], [.6 * osso, 1.2 * osso + .2, 1.0 * osso + .15, 0], [6, 5.5, 5, 5], e=1.5, alc=14); linha(H, 'rego', [(ANTE, 104, .10), (ANTE, 122, .3), (ANTE, 126, .55)], [0, -1.1 * osso - .2, 0], [6, 6, 5], e=1, alc=14)
    linha(H, 'rego2', [(ANTE, 52, .12), (ANTE, 50, .34), (ANTE, 40, .6)], [0, -1.2 * osso - .2, 0], [7, 6, 5], e=1, alc=14); linha(H, 'rego3', [(ANTE, 322, .02), (ANTE, 316, .22), (ANTE, 318, .5)], [0, -1.6 * osso - .4, 0], [8, 7, 6], e=1, alc=14)
    linha(H, 'abdutor', [(ANTE, 62, .58), (ANTE, 42, .70), (ANTE, 22, .82), (ANTE, 4, .95), (0, .1 * b[0], .10)], [0, .5 + .9 * osso, .6 + 1. * osso, .3 + .5 * osso, 0], [6, 7, 6, 4.5, 3.5], e=1.2, alc=12)
    if veia:
        V = lambda n, pts, a, w=1.55: linha(H, n, pts, [a[k] * veia for k in range(len(pts))], w, e=.5, alc=5.)
        # (two, that come up from between the knuckles, cross over the tendons in a bow and meet in a Y before the thumb's side of the wrist; there they dive, and come up again on the arm)
        V('v1', [M(-25, 71), M(-22.5, 62), M(-17, 54), M(-10.5, 49), M(-4, 47.5), M(2.5, 44), M(8, 37), M(14, 31.5), M(18.5, 21), (ANTE, 44, .985), (ANTE, 32, .86), (ANTE, 38, .72), (ANTE, 22, .52), (ANTE, 8, .3)], [0, .30, .56, .66, .62, .70, .80, .78, .50, .1, .55, .95, .7, 0], [1.6, 1.7, 1.9, 2.1, 2.1, 2.2, 2.4, 2.4, 2.2, 1.8, 1.8, 2.0, 1.8, 1.4])
        V('v2', [M(-3, 70), M(-1, 62), M(1.5, 55), M(4.5, 47), M(8, 38)], [0, .34, .52, .52, .10], [1.5, 1.7, 1.9, 2.0, 2.1]); V('v2b', [(ANTE, 108, .90), (ANTE, 100, .80), (ANTE, 84, .66), (ANTE, 90, .5)], [0, .6, .8, 0], [1.4, 1.7, 1.9, 1.5])

def palmares(H, q=1.):
    """The lines of the palm, where two cushions meet: under the fingers, across the middle, round the thumb's mound; those of the wrist; the root of each finger. His and hers are drawn apart."""
    m = H['m']; cx, cy = 1 + (.874 - 1) * m, 1 + (.906 - 1) * m; M = lambda x, y: (MAO, x * cx, y * cy); L = lambda n, p, a, w=1.5: linha(H, n, [M(*v) for v in p], [-v * q for v in a], w, costas=False, e=.1, alc=6.)
    if m < .5: L('vida', [(29, 68), (22, 65), (13, 52), (8, 35), (8, 18), (11, 7)], [0, .55, .8, .8, .5, 0], 1.7); L('cabeca', [(27, 69.5), (19, 65.5), (4, 57), (-13, 48), (-27, 37)], [0, .5, .7, .5, 0]); L('coracao', [(-35, 65), (-27, 67), (-10, 72), (6, 80), (12, 91)], [0, .6, .7, .5, 0], 1.6); L('meio', [(-1, 26), (-3, 44), (-6, 61)], [0, .28, 0], 1.3)
    else: L('vida', [(28, 64), (22, 61.5), (15, 53), (9.5, 38), (10, 20), (15, 9)], [0, .5, .8, .75, .45, 0], 1.6); L('cabeca', [(24, 65), (15, 62), (2, 58), (-12, 54), (-22, 50)], [0, .5, .6, .4, 0], 1.4); L('coracao', [(-34, 66), (-26, 68.5), (-13, 71), (-2, 74), (7, 78)], [0, .5, .62, .4, 0], 1.7)
    if m < .5:  # (a palm that worked: hard skin where the tool lay, under each finger and on the thumb's mound; and the small lines that cross the great ones)
        for f in range(1, 5): j = H['G']['junta'][f]; bola(H, 'calo%d' % f, MAO, (j[0] + (1, 0, -.5, -1.5)[f - 1], j[1] + (7, 8, 7, 5)[f - 1], j[2] - 1.75 * H['G']['b'][f]), (5.5, 3.8, 6), (.75, .9, .8, .6)[f - 1])
        for n, q_, a in (('f4', [(-34, 56), (-25, 50), (-18, 40)], .26), ('f5', [(20, 52), (27, 44), (25, 34)], .28), ('f6', [(17, 40), (25, 33), (28, 24)], .24), ('f7', [(-6, 38), (4, 30), (6, 20)], .24), ('f8', [(-30, 34), (-20, 30), (-14, 22)], .22), ('f9', [(-12, 84), (-3, 80), (3, 83)], .28)): L(n, q_, [0] + [a] * (len(q_) - 2) + [0] if len(q_) > 2 else [.1, a], .95)
    L('punho1', [(-24, 0), (-9, 3), (9, 2.4), (23, -1)], [0, .6, .55, 0], 1.6); L('punho2', [(-19, -8), (0, -5.5), (18, -8.5)], [0, .28, 0], 1.6)
    for f in range(1, 5): l = H['G']['b'][f] * .80; y = (.40, .40, .38, .42)[f - 1]; [linha(H, 'raiz%d' % f, [(4 * f + 1, -l, y + d + .03), (4 * f + 1, -.3 * l, y + d + .005 * f), (4 * f + 1, .35 * l, y + d), (4 * f + 1, l, y + d + .025)], [0, -.55 * q * k, -.5 * q * k, 0], 1.15 + .5 * m, costas=False, e=.1) for d, k in ((0, 1.), (-.085, .4))]
    linha(H, 'raiz0', [(1, -8 * cx, .16), (1, 0, .12), (1, 8 * cx, .18)], [0, -.45 * q, 0], 1.3, costas=False)


def anos(H, a):
    """Sixty summers of work (a: 0 none, 1 all): the joints thick, the flesh between them gone, the skin loose, the nails thick and ridged."""
    P, T = H['P'], H['T']; s = lambda t, d: H['T'].__setitem__(t, {k: v * (1 + a * float(np.interp(k, sorted(d), [d[q] for q in sorted(d)]))) for k, v in T[t].items()})
    s('ded_w', {-1: 0, 0: 0, .55: .032, .85: .02, 1: .022, 1.15: .02, 1.5: .035, 1.8: .03, 2: .03, 2.2: .02, 3: 0}); s('ded_d', {-1: 0, -.5: -.08, -.15: -.01, 0: .02, .5: -.02, .85: .02, 1: .05, 1.2: .01, 1.5: -.015, 1.85: .025, 2: .05, 2.25: 0, 3: 0}); s('pol_w', {1: .02, 1.4: -.01, 1.95: .03, 2.1: .02, 2.4: 0}); b = H['G']['b']
    P['nos_prega'] += .22 * a; P['nos_fofo'] += .30 * a; P['prega_dedo'] += .10 * a; P['unha_e'] += .10 * a; P['unha_risca'] = .012 * a; P['unha_onda'] = .010 * a; P['pele_larga'] += .03 * a; P['pele_fina'] += .012 * a
    # (what sixty summers did to each joint, and not the same to any two: a knot on one side of the index's last joint, the ring finger's a little, the thumb's knuckle squared)
    bola(H, 'artrose', 6, (.80 * b[1], 1.0, .35 * b[1]), (.36 * b[1], .46 * b[1], .45 * b[1]), .6 * a); [bola(H, 'grao%d%d' % (i, s), i, (s * .40 * b[f], 1. + .03 * s, .58 * b[f]), (.25 * b[f], .27 * b[f], .34 * b[f]), h * a) for i, f, u, v in ((6, 1, 1., .6), (10, 2, .5, .8), (14, 3, .5, .3)) for s, h in ((1, u), (-1, v))]; bola(H, 'artrose', 10, (-.75 * b[2], .99, .40 * b[2]), (.38 * b[2], .45 * b[2], .45 * b[2]), .6 * a); bola(H, 'artrose', 14, (.75 * b[3], 1.0, .40 * b[3]), (.36 * b[3], .42 * b[3], .45 * b[3]), .45 * a); bola(H, 'artrose', 0, (-.70 * b[0], .99, .35 * b[0]), (.5 * b[0], .6 * b[0], .55 * b[0]), .8 * a)
    for i in (4, 8, 12): bola(H, 'seco', MAO, tuple((H['G']['base'][i // 4] * .45 + H['G']['junta'][i // 4] * .55 + H['G']['base'][i // 4 + 1] * .45 + H['G']['junta'][i // 4 + 1] * .55) / 2 + [0, 2, 8.5]), (7, 28, 8), -.45 * a)  # (the hollows between the bones of the back)


# ------------------------------------------------------------------ the skeleton posed ------------------------------------------------------------------
def quadro(y, z):
    """A bone's axes (rows): along y, its back as near z as it can."""
    y = nrm(np.asarray(y, float)); z = np.asarray(z, float); z = nrm(z - y * (z @ y)); return np.stack([np.cross(y, z), y, z])
def dobra(R, a, lado=0.):
    """The frame of the next bone: bent a toward the belly, then swung to the side (degrees; + toward the thumb)."""
    a, s = rad(a), rad(lado); x, y, z = R; y, x = y * math.cos(s) + x * math.sin(s), x * math.cos(s) - y * math.sin(s); return np.stack([x, y * math.cos(a) - z * math.sin(a), z * math.cos(a) + y * math.sin(a)])


ABERTA = dict(dedos=[None, (1.5, 2, 3, 2), (0, 1, 3, 2), (0, 2, 4, 2), (-2, 3, 5, 3)], polegar=dict(fora=36, palma=20, rola=62, mcp=4, ip=-4), concha=0.)
def aberta(nome):
    """The hand laid open as it lies when nobody holds it flat: each finger bent a little more than its neighbour toward the little one, their ends leaning to the middle one."""
    return dict(ABERTA, dedos=[None, (2, 3, 5, 3), (0, 4, 8, 4), (-.5, 5, 11, 5), (-1.5, 8, 14, 6)] if nome == 'dois' else [None, (2, 1, 5, 3), (0, 2, 7, 3), (-1, 3, 9, 4), (-3, 6, 11, 5)], polegar=dict(ABERTA['polegar'], ip=4, mcp=6))
# how far each joint of the living hand goes: (from, to), degrees
LIMITES = dict(lado=(-16, 16), mcp=(-22, 88), pip=(-2, 108), dip=(-6, 75), fora=(8, 58), palma=(-5, 62), rola=(45, 135), pmcp=(-8, 58), pip1=(-22, 78))


def esqueleto(H, pose):
    """The bones in the hand's frame: (24, 13) — the start, the axes, the length — and how far each joint is bent."""
    G = H['G']; O = np.zeros((23, 13)); D = np.zeros(20); O[:, 3:12] = np.eye(3).ravel(); c = pose.get('concha', 0.)
    def poe(i, o, R, L): O[i, :3] = o; O[i, 3:12] = R.ravel(); O[i, 12] = L
    for f in range(1, 5):
        r = rad(G['rola'][f]); b, j = G['base'][f], G['junta'][f]; R = quadro(j - b, [math.sin(r), 0, math.cos(r)]); L = np.linalg.norm(j - b)
        if f > 2: R = dobra(R, (0, 0, 0, 4, 7.5)[f] * c)                                   # (the cup: the two outer bones come forward)
        poe(4 * f, b, R, L); o = b + R[1] * L; lado, a1, a2, a3 = pose['dedos'][f]; a = rad(G['abre'][f]); y = R @ np.array([math.sin(a), math.cos(a), 0]); base = quadro(np.array([math.sin(a), math.cos(a), 0]), R[2]) if c == 0 else quadro(R[1] * y[1] + R[0] * y[0], R[2])
        Q = dobra(base, a1, lado); L1, L2, L3 = G['dedos'][f]; poe(4 * f + 1, o, Q, L1); o = o + Q[1] * L1; D[4 * f + 1] = rad(a1); Q = dobra(Q, a2, (0, -1.4, 0, 1., 3.2)[f]); poe(4 * f + 2, o, Q, L2); o = o + Q[1] * L2; D[4 * f + 2] = rad(a2); Q = dobra(Q, a3, (0, -3.2, -.4, 2.8, 4.2)[f]); poe(4 * f + 3, o, Q, L3); D[4 * f + 3] = rad(a3)
    t = pose['polegar']; a, g, r = rad(t['fora']), rad(t['palma']), rad(t['rola']); y = np.array([math.sin(a) * math.cos(g), math.cos(a) * math.cos(g), -math.sin(g)]); R = quadro(y, [math.sin(r), 0, math.cos(r)]); o = G['base'][0]; L0, L1, L2 = G['dedos'][0]
    poe(0, o, R, L0); o = o + R[1] * L0; R = dobra(R, t['mcp'], t.get('lado', 0)); poe(1, o, R, L1); D[1] = rad(t['mcp']); o = o + R[1] * L1; R = dobra(R, t['ip']); poe(2, o, R, L2); D[2] = rad(t['ip']); return O, D


class Braco:
    """An arm ready to be asked. ombro, cotovelo, pulso: its places (mm, a left arm's); mao: the hand's axes there (rows: toward the thumb, the fingers, the back)."""
    def __init__(s, H, pose, ombro=None, cotovelo=None, pulso=None, mao=None, fora=None):
        s.H = H; s.pose = pose; P = dict(H['P'])
        if pulso is None: pulso, mao, cotovelo, ombro, fora = np.zeros(3), np.eye(3), np.array([0, -H['P'].get('ante_L', 250.), 0]), np.array([0, -H['P'].get('ante_L', 250.) - 150, -250.]), None
        s.S, s.E, s.W, s.R = [np.asarray(v, float) for v in (ombro, cotovelo, pulso, mao)]; s.ori = s.W.copy(); O, D = esqueleto(H, pose); O[MAO, 3:12] = np.eye(3).ravel(); O[MAO, 12] = 1.; R = s.R
        for i in range(21): O[i, :3] = O[i, :3] @ R; O[i, 3:12] = (O[i, 3:12].reshape(3, 3) @ R).ravel()
        f, u = nrm(s.W - s.E), nrm(s.E - s.S); L = np.cross(f, u) if fora is None else np.asarray(fora, float); L = nrm(L - f * (L @ f)); A = np.stack([L, f, np.cross(L, f)]); O[ANTE] = np.r_[s.E - s.ori, A.ravel(), np.linalg.norm(s.W - s.E)]
        L2 = nrm(L - u * (L @ u)); O[BRACO] = np.r_[s.S - s.ori, np.stack([L2, u, np.cross(u, L2)]).ravel(), np.linalg.norm(s.E - s.S)]
        g = math.atan2(R[0] @ A[2], R[0] @ A[0]); P['giro'] = g if g < rad(60) else g - 2 * math.pi; s.O, s.D, s.P = O, D, P; s.toques = []; s.liga()

    def liga(s):
        """This arm is the one the field speaks of now."""
        L = lib(); q = np.array([s.P.get(n, 0) for n in NOMES], F32); L.poe_par(_p(q), _l(len(q))); falta = [n for n in NOMES if n not in s.P]
        if falta: print('without a number:', falta)
        for i, n in enumerate(TABS):
            k = s.H['T'][n]; x = np.array(sorted(k), float); q = np.linspace(x[0], x[-1], 600); y = [k[v] for v in sorted(k)]
            if n[:3] in COMPRIDO: c = COMPRIDO[n[:3]]; mm = lambda t: np.interp(t, *c); fn = CubicSpline(mm(x), y, bc_type='natural'); y = fn(mm(q))                 # (smooth along the finger itself, not along the numbers: bones of unequal length would kink at each joint)
            else: y = (PchipInterpolator(x, y) if n == 'giro' else CubicSpline(x, y, bc_type='natural'))(q)
            y = np.ascontiguousarray(y, F32); L.poe_tab(_l(i), _f(q[0]), _f(q[1] - q[0]), _l(600), _p(y))
        o, b, d = [np.ascontiguousarray(v, F32) for v in (s.O, s.H['G']['b'], s.D)]; L.poe_ossos(_p(o), _p(b), _p(d)); s.teia(); L.tira_toques(); L.poe_linhas(_l(0)); s.bolas()
        if not hasattr(s, 'prontas'): s.prontas = s.linhas()
        L.poe_linhas(_l(len(s.prontas)))
        for i, (c, n, a, w, e, alc) in enumerate(s.prontas): c, n, a, w = [np.ascontiguousarray(v, F32) for v in (c, n, a, w)]; L.poe_linha(_l(i), _l(len(c)), _p(c), _p(n), _p(a), _p(w), _f(e), _f(alc))
        for g, o, h, mole, *u in s.toques: g, *u = [np.ascontiguousarray(q, F32) for q in (g, *u)]; L.poe_toque(_p(g), _p(u[0]) if u else None, _f(o[0] - s.ori[0]), _f(o[1] - s.ori[1]), _f(o[2] - s.ori[2]), _f(h), _l(g.shape[2]), _l(g.shape[1]), _l(g.shape[0]), _f(mole))

    def osso(s, i): return s.O[i, :3], s.O[i, 3:12].reshape(3, 3), s.O[i, 12]
    def no(s, i, x, y, z):
        """A place in a bone's own frame (y in parts of its length), in the arm's."""
        o, R, L = s.osso(i); return o + np.array([x, y * L, z]) @ R

    def teia(s):
        """The free edge of the skin from the thumb to the index: it hangs between the two, the slacker the nearer they are."""
        k = s.H['P'].get('teia_t', 1.); m = s.H['m']; a = s.no(1, 0, .10, -2.); b = s.no(5, 3, .02, -4); c = s.no(MAO, 14 - 2 * m, 0, 0) + s.osso(MAO)[1][1] * (30 - 3 * m) + s.osso(MAO)[1][2] * -4; t = np.linspace(0, 1, 21)[:, None]
        fundo = c + .62 * ((a + b) / 2 - c); g = s.osso(MAO)[1]; w = nrm((a + b) / 2 - c) * s.H['P']['teia_fora'] - g[2] * s.H['P']['teia_baixa']; fundo = fundo + 2 * w; q = (1 - t) ** 2 * a + 2 * t * (1 - t) * fundo + t ** 2 * b; r = np.interp(t[:, 0], [0, .25, .5, .8, 1], [6.5, 4.6, 3.8, 4.6, 6.5]) * k * (1 - .14 * m); T = np.ascontiguousarray(np.r_[np.c_[q, r], [np.r_[c, 9.5 * k * (1 - .14 * m)]]], F32); lib().poe_teia(_p(T))

    def volta(s, ang, y):
        """A place on the forearm's axis and the way out of it at an angle of its turned section."""
        o, R, L = s.osso(ANTE); k = s.H['T']['giro']; x = sorted(k); g = s.P['giro'] * float(PchipInterpolator(x, [k[v] for v in x])(y)) + rad(ang); return o + R[1] * y * L, R[0] * math.cos(g) + R[2] * math.sin(g)

    def bolas(s):
        lib().poe_bolas(_p(np.zeros(13, F32)), _l(0)); r = []
        for nome, i, c, raios, h, *k in s.H['B']:
            if k and k[0]: h = h + k[0][1] * max(0., s.D[k[0][0]])
            o, R, L = s.osso(i)
            if c[2] == 'fora':  # (on the forearm, by the angle: put on the skin)
                p, d = s.volta(c[0], c[1]); z = np.linspace(4, 60, 225); q, _ = s.campo(p + d * z[:, None] + s.ori); p = p + d * z[np.argmax(q > 0)]; R = quadro(R[1], d); r.append(np.r_[p, (R / np.array(raios, float)[:, None]).ravel(), h]); continue
            r.append(np.r_[s.no(i, *c), (R / np.array(raios, float)[:, None]).ravel(), h])
        r = np.array(r, F32).reshape(-1, 13); lib().poe_bolas(_p(r), _l(len(r)))

    def linhas(s):
        """The lines of the skin: drawn on the bones, dropped on the flesh."""
        prontas = []
        for l in s.H['L']:
            p, lado = [], []
            for i, x, y in l['p']: q, d = s.volta(x, y) if i == ANTE else (s.no(i, x, y, 0), s.osso(i)[1][2] * (1 if l['costas'] else -1)); p.append(q); lado.append(d)
            p, lado = np.array(p), np.array(lado)
            t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p + lado * l.get('raio', 0), axis=0), axis=1))]; k = min(40, max(6, int(t[-1] / 3) + 2)); q = np.linspace(0, t[-1], k); fn = (lambda A: CubicSpline(t, A)(q)) if len(t) > 2 else (lambda A: np.stack([np.interp(q, t, A[:, j]) for j in range(3)], 1)); c, d = fn(p), nrm(fn(lado)); at = lambda v: PchipInterpolator(t, v)(q) if np.ndim(v) else np.full(k, float(v)) * np.sin(np.pi * np.linspace(0, 1, k)) ** .6
            z = np.linspace(-12, 60, 145); g = (c[:, None] + d[:, None] * z[None, :, None]).reshape(-1, 3); v = s.campo(g + s.ori)[0].reshape(k, -1); dentro = v < 0; ult = np.array([np.flatnonzero(dentro[j, :-1] & ~dentro[j, 1:]) for j in range(k)], dtype=object); esc = np.array([z[u[0]] if len(u) else 0 for u in ult]); c = c + d * esc[:, None]; c, n = s.pousa(c + s.ori, 4); c = c - s.ori
            for _ in range(2): c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4; n[1:-1] = (n[:-2] + 2 * n[1:-1] + n[2:]) / 4
            prontas.append((c, nrm(n), at(l['a']), at(l['w']) if np.ndim(l['w']) else np.full(k, float(l['w'])), l.get('e', 0.), l.get('alc', 7.)))
        return prontas

    def campo(s, p): q = np.ascontiguousarray(np.asarray(p, float) - s.ori, F32); d = np.zeros(len(q), F32); m = np.zeros(len(q), np.int32); lib().campo(_p(q), _l(len(q)), _p(d), _p(m)); return d, m
    def pousa(s, p, voltas=6, h=.35): q = np.ascontiguousarray(np.asarray(p, float) - s.ori, F32); n = np.zeros_like(q); lib().assenta(_p(q), _l(len(q)), _p(n), _l(voltas), _f(h)); return q.astype(float) + s.ori, n.astype(float)

    def caixa(s, so_mao=False, folga=24.):
        q = [s.no(i, 0, y, 0) for i in range(20) if s.O[i, 12] > 0 for y in (0, 1)]
        if not so_mao: q += [s.no(ANTE, 0, 0, 0)] + [s.no(BRACO, 0, y, 0) for y in (s.P['corte'], 1.)]
        q = np.array(q) ; f = 30 if so_mao else 62; e = np.array([f if so_mao else 58] * 3); return q.min(0) - np.maximum(folga, e), q.max(0) + np.maximum(folga, e)

    def malha(s, passo=.9, so_mao=False, voltas=3, onde=None):
        """The skin as a net: v (mm, the person's frame), f (quads), n, m (0 the skin, 1 a nail, 2 its moon)."""
        a, b = onde or s.caixa(so_mao); X, Y, Z = [np.ascontiguousarray(np.arange(a[k], b[k] + passo, passo), F32) for k in range(3)]; nf = _l(0); nv = lib().malha(_p(X), _l(len(X)), _p(Y), _l(len(Y)), _p(Z), _l(len(Z)), ctypes.byref(nf)); v = np.zeros((nv, 3), F32); n = np.zeros((nv, 3), F32); m = np.zeros(nv, np.int32); f = np.zeros((nf.value, 4), np.int32); lib().toma(_p(v), _p(n), _p(m), _p(f), _f(1.2 * passo), _l(voltas))
        return dict(v=v + s.ori, f=f, n=n, m=m)


# ------------------------------------------------------------------ the net ------------------------------------------------------------------
def parte(v, T, corta):
    """Threads cut in two at their middle (corta: a yes or no for each thread a-b, asked of (a, b)); each triangle becomes two, three or four."""
    E = np.sort(np.stack([T, np.roll(T, -1, 1)], -1).reshape(-1, 2), 1); u, inv = np.unique(E[:, 0].astype(np.int64) * len(v) + E[:, 1], return_inverse=True); a, b = u // len(v), u % len(v); sim = corta(a, b); novo = np.full(len(u), -1); novo[sim] = len(v) + np.arange(sim.sum()); M = novo[inv].reshape(-1, 3); v2 = np.concatenate([v, (v[a[sim]] + v[b[sim]]) / 2]); q = (M >= 0).sum(1); r = [T[q == 0]]
    A, m = T[q == 3], M[q == 3]; r += [np.stack(k, 1) for k in ((A[:, 0], m[:, 0], m[:, 2]), (m[:, 0], A[:, 1], m[:, 1]), (m[:, 2], m[:, 1], A[:, 2]), (m[:, 0], m[:, 1], m[:, 2]))]
    for n in (1, 2):
        A, m = T[q == n], M[q == n]; k = np.argmax(m >= 0, 1) if n == 1 else (np.argmin(m >= 0, 1) + 1) % 3; i = np.arange(len(A)); A = np.stack([A[i, (k + j) % 3] for j in range(3)], 1); m = np.stack([m[i, (k + j) % 3] for j in range(3)], 1)
        r += [np.stack([A[:, 0], m[:, 0], A[:, 2]], 1), np.stack([m[:, 0], A[:, 1], A[:, 2]], 1)] if n == 1 else [np.stack([m[:, 0], A[:, 1], m[:, 1]], 1), np.stack([A[:, 0], m[:, 0], m[:, 1]], 1), np.stack([A[:, 0], m[:, 1], A[:, 2]], 1)]
    return v2, np.concatenate(r)


def manga(B, p, de=45):
    """What a sleeve covers: the upper arm from so many mm above the elbow (by its own bone: a hand that is lifted lies as high, and is not under it)."""
    y = nrm(B.S - B.E); k = (p - B.E) @ y; return (k > de) & (np.linalg.norm(p - B.E - k[:, None] * y, axis=1) < 80)


def fio(B, p):
    """How long a thread of the net may be at each place (mm), where the skin is plain: short at a nail and at a joint's folds, long up the arm. (What turns asks for more by itself: `curva`.)"""
    q = (p - B.W) @ B.R.T; L = np.interp(q[:, 1], [-150, -60, -20, 10], [3.4, 2.4, 1.7, 1.6]); L = np.where(np.linalg.norm(q - [0, 90, -30], axis=1) > 230, 4., L)
    L = np.where(manga(B, p), 5.5, L)                                                                                          # (the arm that lies under the sleeve pays for the rest)
    for f in range(5):
        n = 3 if f else 2; b = B.H['G']['b'][f]
        for j in range(2 if f else 1, n + 1): c = B.no(4 * f + j, 0, 0, .4 * b) + B.ori * 0; L = np.minimum(L, .9 + .5 * np.clip(np.linalg.norm(p - B.ori - c, axis=1) / b - 1., 0, None))
        o, R, l = B.osso(4 * f + n); k = (p - B.ori - o) @ R.T; d = np.sqrt((k[:, 0] / (.85 * b)) ** 2 + ((k[:, 1] - l + .55 * b) / (.95 * b)) ** 2 + (np.minimum(k[:, 2] + .1 * b, 0) / (.5 * b)) ** 2); L = np.minimum(L, .42 + .6 * np.clip(d - 1, 0, None))
    return L


def curva(B, v, T, L, corda=(.2, .25)):
    """The threads shorter where the skin turns quickly (a vein, a fold, the side of a finger against its neighbour): as long as the turn lets them (corda: how much of its radius, on the forearm and on the hand), and changing little by little."""
    n = B.pousa(v, 0, .3)[1]; a = np.concatenate([T[:, 0], T[:, 1], T[:, 2]]); b = np.concatenate([T[:, 1], T[:, 2], T[:, 0]]); l = np.maximum(np.linalg.norm(v[a] - v[b], axis=1), .2); k = np.linalg.norm(n[a] - n[b], axis=1) / l; K = np.zeros(len(v)); np.maximum.at(K, a, k); np.maximum.at(K, b, k); S = np.zeros(len(v)); np.maximum.at(S, a, K[b]); np.maximum.at(S, b, K[a])
    c = np.interp((v - B.W) @ B.R[1], [-60, -20], corda); L = np.minimum(L, np.clip(c / np.maximum(.35 * K + .65 * S, 1e-3), .34, 9))      # (the forearm is plain and its threads are long: a vein there has to ask for its own, or it comes out with teeth)
    L = np.where(manga(B, v), np.maximum(L, 1.5), L)                                                                           # (and the edge of the cut, that nobody sees, may not spend them)
    for _ in range(8): q = L.copy(); np.minimum.at(q, a, L[b] + .4 * l); np.minimum.at(q, b, L[a] + .4 * l); L = q
    return L


def deita(B, v, T, n, voltas=6):
    """The threads laid along the form: of the two ways to cross a pair of triangles, the one whose middle lies nearer the true skin (across a ridge they made a saw of a vein and of a nail's edge)."""
    T = T.copy()
    for k in range(voltas):
        t = len(T); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); O = np.concatenate([T[:, 2], T[:, 0], T[:, 1]]); I = np.tile(np.arange(t), 3); ch = np.sort(E, 1); ch = ch[:, 0].astype(np.int64) * len(v) + ch[:, 1]; o = np.argsort(ch, kind='stable'); s = ch[o]; g = np.flatnonzero((s[1:] == s[:-1])); i, j = o[g], o[g + 1]
        a, b, c, d = E[i, 0], E[i, 1], O[i], O[j]; bom = (E[j, 0] == b) & (E[j, 1] == a) & (c != d); i, j = I[i], I[j]; i, j, a, b, c, d = [x[bom] for x in (i, j, a, b, c, d)]
        ja = np.isin(np.minimum(c, d).astype(np.int64) * len(v) + np.maximum(c, d), s); N = nrm(n[a] + n[b] + n[c] + n[d]); u1, u2 = np.cross(v[a] - v[c], v[d] - v[c]), np.cross(v[d] - v[c], v[b] - v[c]); s1, s2 = (u1 * N).sum(1), (u2 * N).sum(1); lado = np.maximum.reduce([np.linalg.norm(v[x] - v[y], axis=1) for x, y in ((a, c), (a, d), (b, c), (b, d), (c, d))])
        pode = ~ja & (s1 > .16 * lado ** 2) & (s2 > .16 * lado ** 2) & (s1 > .5 * np.linalg.norm(u1, axis=1)) & (s2 > .5 * np.linalg.norm(u2, axis=1)); i, j, a, b, c, d = [x[pode] for x in (i, j, a, b, c, d)]
        ha, hb = np.abs(B.campo((v[a] + v[b]) / 2)[0]), np.abs(B.campo((v[c] + v[d]) / 2)[0]); ganho = ha - hb; w = np.flatnonzero(ganho > .004); w = w[np.argsort(-ganho[w])]; vez = np.full(t, len(w) + 1); r = np.arange(len(w)); np.minimum.at(vez, i[w], r); np.minimum.at(vez, j[w], r); w = w[(vez[i[w]] == r) & (vez[j[w]] == r)]
        T[i[w]] = np.stack([c[w], a[w], d[w]], 1); T[j[w]] = np.stack([c[w], d[w], b[w]], 1)
        if len(w) < 60: break
    return T


def tece(B, M, teto, voltas=7):
    """The net woven again: fine where the form is small, and every point laid on the true skin."""
    W = cabeca.trama(); v = M['v'].astype(float); T = np.concatenate([M['f'][:, [0, 1, 2]], M['f'][:, [0, 2, 3]]]); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; L = curva(B, v, T, fio(B, v)); ar = .5 * np.linalg.norm(np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]), axis=1); quantos = (ar / (.433 * L[T].mean(1) ** 2)).sum(); esc = max(1., math.sqrt(quantos / teto))
    for _ in range(3):
        l = curva(B, v, T, fio(B, v)) * esc; n0 = len(v); v, T = parte(v, T, lambda a, b: np.linalg.norm(v[a] - v[b], axis=1) > 1.0 * (l[a] + l[b]) / 2); v[n0:] = B.pousa(v[n0:], 2, .2)[0]
        if len(v) - n0 < 500: break
    q = np.ascontiguousarray(v - B.ori, F32); T = np.ascontiguousarray(T, np.int32); L = np.ascontiguousarray(curva(B, v, T, fio(B, v)) * esc * .97, F32); W.trama_poe(_p(q), _p(L), _l(len(q)), _p(T), _l(len(T)))
    for i in range(voltas):
        for _ in range(3 if i < 3 else 1): W.trama_junta(_f((.6, .74)[i] if i < 2 else .8))
        W.trama_vira(); W.trama_troca(_p(q), _l(0)); vivos = np.unique(cabeca.tri(W, T)); r, n = B.pousa(q[vivos] + B.ori, 1, .2); passo = np.linalg.norm(r - B.ori - q[vivos], axis=1, keepdims=True); r = q[vivos] + (r - B.ori - q[vivos]) * np.minimum(1, .8 / np.maximum(passo, 1e-6)); nn = np.zeros_like(q); nn[vivos] = n; q[vivos] = r; W.trama_troca(_p(q), _l(1)); W.trama_alisa(_p(nn), _f(.5 if i < voltas - 1 else .25))
    W.trama_troca(_p(q), _l(0)); W.trama_da(_p(T)); T = T[T[:, 0] >= 0]; u, inv = np.unique(T, return_inverse=True); q = q[u] + B.ori; r, _ = B.pousa(q, 2, .2); longe = np.linalg.norm(r - q, axis=1) > .5; r[longe] = q[longe]; _, n = B.pousa(r, 0, .3); _, m = B.campo(r); return dict(v=r, f=deita(B, r, inv.reshape(-1, 3).astype(np.int32), n), n=n, m=m)


def remenda(B, M, voltas=8):
    """The last faults of the weave, mended. Where threads ran over one another (at the end of the gap between two fingers, under the edge of a nail) the few triangles round the place are taken out and the
    small hole is closed again on one new point of the true skin; where that will not lie flat, a wider hole; a neck or a tunnel thinner than the threads is cut, and closed at both its ends. What is only
    folded, its threads whole, is drawn open: each point to the middle of its neighbours."""
    from collections import Counter; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; v, n, m, T = [np.array(M[k]) for k in 'vnmf']; T = T.astype(np.int64); feitos = 0
    _, c = connected_components(coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 0]], np.r_[T[:, 1], T[:, 2]])), shape=(len(v),) * 2), directed=False); T = T[np.bincount(c[T[:, 0]], minlength=c.max() + 1)[c[T[:, 0]]] > 400]      # (a crumb: a few faces that came loose)
    def ruins(v, n, T):
        c = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); _, i, q = np.unique(e[:, 0] * len(v) + e[:, 1], return_inverse=True, return_counts=True)
        return ((nrm(c) * nrm(n[T].sum(1))).sum(1) < .17) | (np.linalg.norm(c, axis=1) < 4e-3) | (q[i] > 1).reshape(3, -1).any(0)
    def lacos(borda):
        """The borders of a hole, one by one (each a ring of points gone round once), or None."""
        vai = dict(borda); r = []
        if len(vai) != len(borda) or len(borda) < 3: return None
        while vai:
            a = next(iter(vai)); l = [a]; b = vai.pop(a)
            while b != a:
                if b not in vai: return None
                l.append(b); b = vai.pop(b)
            if len(l) < 3: return None
            r.append(np.array(l))
        return r
    def tampa(l):
        """One new point that closes a ring: the place, its way out, and whether every face lies flat."""
        meio = v[l].mean(0); s = n[l].sum(0); a, b = v[l], v[np.roll(l, -1)]; p, g = B.pousa(meio[None], 6, .2); p = p[0] if np.linalg.norm(p[0] - meio) < 1.2 else meio; g = nrm(g[0]) if g[0] @ s > 0 else nrm(s); w = nrm(n[l] + n[np.roll(l, -1)] + g)
        for q in (p, (p + meio) / 2, meio):
            c = np.cross(b - a, q - a)
            if ((nrm(c) * w).sum(1) > .25).all() and (np.linalg.norm(c, axis=1) > 8e-3).all(): return q, g
    for vez in range(voltas):
        mau, N = ruins(v, n, T), len(v)
        if not mau.any(): break
        o = np.argsort(T.ravel(), kind='stable'); ini = np.searchsorted(T.ravel()[o], np.arange(N + 1)); de = lambda p: o[ini[p]:ini[p + 1]] // 3; falta, morto, novas = set(np.flatnonzero(mau).tolist()), np.zeros(len(T), bool), []; pv, pn = [], []; mexido = set()
        while falta:
            R, fila = set(), [min(falta)]      # (one place: the bad faces that touch one another)
            while fila:
                t = fila.pop()
                if t in R: continue
                R.add(t); fila += [int(u) for p in T[t] for u in de(p) if mau[u] and u not in R]
            falta -= R
            for anel in range(6):
                if anel or vez > 3: R |= {int(u) for t in list(R) for p in T[t] for u in de(p)}
                if any(morto[t] for t in R) or mexido & {int(p) for t in R for p in T[t]}: break      # (a neighbour was mended just now: next time)
                ar = Counter((int(T[t][j]), int(T[t][(j + 1) % 3])) for t in R for j in range(3)); L = lacos([x for x, k in ar.items() for _ in range(k - ar.get((x[1], x[0]), 0))])
                if L is None or len(L) > 1 and max(len(l) for l in L) > 16: continue
                P = [tampa(l) for l in L]
                if any(p is None for p in P): continue
                for l, (p, g) in zip(L, P): j = N + len(pv); pv.append(p); pn.append(g); novas += [(x, y, j) for x, y in zip(l.tolist(), np.roll(l, -1).tolist())]; mexido |= set(l.tolist())
                morto[list(R)] = True; feitos += 1; break
        if not pv: break
        v, n = np.concatenate([v, pv]), np.concatenate([n, pn]); m = np.r_[m, B.campo(np.array(pv))[1]]; T = np.concatenate([T[~morto], np.array(novas, np.int64)])
    for anel in range(1, 5):
        mau = ruins(v, n, T)
        if not mau.any(): break
        p = np.unique(T[mau]); feitos += anel == 1
        for _ in range(anel): p = np.unique(T[np.isin(T, p).any(1)])
        t = T[np.isin(T, p).any(1)]; a, b = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]], t[:, [1, 0]], t[:, [2, 1]], t[:, [0, 2]]]).T; k = np.isin(a, p); lugar = np.searchsorted(p, a[k]); b = b[k]; w = v.copy(); quantos = np.bincount(lugar, minlength=len(p))[:, None]
        for _ in range(60): w[p] = np.stack([np.bincount(lugar, w[b, x], len(p)) for x in range(3)], 1) / quantos
        c = np.cross(w[t[:, 1]] - w[t[:, 0]], w[t[:, 2]] - w[t[:, 0]]); g = np.zeros_like(v); [np.add.at(g, t[:, x], c) for x in range(3)]; g = nrm(g[p]); f = B.pousa(w[p], 0, .3)[1]; no = np.where((f * g).sum(1, keepdims=True) > .6, f, g); q = n.copy(); q[p] = no      # (its way out is the field's, but where the two walls stand so near that the field speaks for the other one)
        r, _ = B.pousa(w[p], 2, .15); z = w.copy(); z[p] += no * np.clip(((r - w[p]) * no).sum(1, keepdims=True), -.2, .2); ruim = np.unique(T[ruins(z, q, T)]); z[ruim] = w[ruim]; v, n = z, q
    T, de = leques(T, len(v)); u, i = np.unique(T, return_inverse=True); de = de[u]; return dict(v=v[de], n=n[de], m=m[de], f=i.reshape(-1, 3).astype(np.int32)), feitos


def leques(T, N):
    """Each point with one fan of faces only: where two sheets touch at a single point, each its own. The faces with their new points, and which old point each new one was."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k = len(T); c = np.arange(3 * k).reshape(k, 3); a, b, ca, cb = [np.concatenate([q[:, [0, 1, 2][x]] for x in y]) for q, y in ((T, (0, 1, 2)), (T, (1, 2, 0)), (c, (0, 1, 2)), (c, (1, 2, 0)))]; vai, volta = a * N + b, b * N + a; o = np.argsort(vai); j = o[np.minimum(np.searchsorted(vai[o], volta), len(o) - 1)]; par = vai[j] == volta      # (an edge gone the other way by the neighbour: its corners are the same corners)
    i = np.concatenate([ca[par], cb[par]]); j = np.concatenate([cb[j[par]], ca[j[par]]]); q, peca = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(3 * k, 3 * k)), directed=False); de = np.zeros(q, np.int64); de[peca] = T.ravel(); return peca.reshape(k, 3), de


def espelho(M):
    """The right arm, from the left one."""
    M = dict(M); M['v'] = M['v'] * [-1, 1, 1]; M['n'] = M['n'] * [-1, 1, 1]; M['f'] = M['f'][:, ::-1]; return M


# ------------------------------------------------------------------ the mug, and a hand that closes on it ------------------------------------------------------------------
class Caneca:
    """The game's own mug, asked how far a place is from its clay (mm; negative inside). Its own frame: +y up, the handle toward -x."""
    def __init__(s, arq, h=1.):
        from scipy.spatial import cKDTree
        z = np.load(arq); s.v = z['v'].astype(float); s.f = z['f'].astype(np.int32); v = s.v * 1000; T = v[s.f]; guarda = os.path.join(tempfile.gettempdir(), 'caneca-%s.npz' % hashlib.md5(v.tobytes() + bytes(str(h), 'ascii')).hexdigest()[:10]); s.h = h; s.o = v.min(0) - 14
        if os.path.exists(guarda): s.g = np.load(guarda)['g']; s.cheia(); return
        N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(N, axis=1) / 2; N = nrm(N); r = np.random.default_rng(1); i = np.repeat(np.arange(len(T)), np.maximum(2, (ar * 4).astype(int))); u = r.random((len(i), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); q = T[i, 0] + u[:, :1] * (T[i, 1] - T[i, 0]) + u[:, 1:] * (T[i, 2] - T[i, 0]); arv = cKDTree(q)
        n = ((v.max(0) + 14 - s.o) / h).astype(int) + 2; p = np.stack(np.meshgrid(*[s.o[k] + h * np.arange(n[k]) for k in range(3)], indexing='ij'), -1).reshape(-1, 3); g_ = np.stack(np.meshgrid(*[np.arange(0, k, 5) for k in n], indexing='ij'), -1); d5, _ = arv.query((s.o + h * g_).reshape(-1, 3)); d5 = d5.reshape(g_.shape[:3]); from scipy.ndimage import map_coordinates; ix = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), 0) / 5.; longe = map_coordinates(d5, ix.reshape(3, -1), order=1, mode='nearest'); perto = np.flatnonzero(longe < 16); D = longe.astype(F32); p = p[perto]  # (far away, roughly)
        d, j = arv.query(p, workers=2); pl = ((p - q[j]) * N[i[j]]).sum(1); d = np.where(d < 1.2, np.abs(pl), d)
        D[perto] = np.where(pl < 0, -d, d); s.g = D.reshape(n).astype(F32); np.savez_compressed(guarda, g=s.g); s.cheia()

    def cheia(s):
        """For a hand it is full: nothing goes through its wall into its hollow."""
        x, y, z = [s.o[k] + s.h * np.arange(s.g.shape[k]) for k in range(3)]; r = np.hypot(x[:, None, None] - 58, z[None, None, :]) - np.interp(y, [-50, -36, 38, 58], [36, 38, 40.5, 40.5])[None, :, None]; s.g = np.minimum(s.g, np.maximum(r + 1.2, np.maximum(y - 57, -49 - y)[None, :, None])).astype(F32)

    def poe(s, centro, eixo, alca, espelho=True):
        """Set it down: the middle of its body, the way its mouth looks, the way its handle points — in the arm's (mirrored) frame."""
        y = nrm(np.asarray(eixo, float)); x = np.asarray(alca, float); x = -nrm(x - y * (x @ y)); z = np.cross(x, y) * (-1 if espelho else 1); s.R = np.stack([x, y, z]); s.c = np.asarray(centro, float) - np.array([58., 4, 0]) @ s.R; return s
    def longe(s, p):
        from scipy.ndimage import map_coordinates
        q = ((np.asarray(p, float) - s.c) @ s.R.T - s.o) / s.h; return map_coordinates(s.g, q.T, order=1, mode='nearest')
    def rede(s, h=1.):
        """Its distances on a net along the person's axes, for the field."""
        k = np.array([[a, b, c] for a in (0, 1) for b in (0, 1) for c in (0, 1)]) * (np.array(s.g.shape) * s.h) + s.o; k = k @ s.R + s.c; a, b = k.min(0), k.max(0); n = ((b - a) / h).astype(int) + 1; p = np.stack(np.meshgrid(*[a[j] + h * np.arange(n[j]) for j in (2, 1, 0)], indexing='ij'), -1)[..., ::-1]; return s.longe(p.reshape(-1, 3)).reshape(p.shape[:3]).astype(F32), a, h, 0.
    def modelo(s, espelho=True, vezes=4):
        """The mug where he holds it: the game's own planes, not one of them moved, only cut into smaller triangles that lie on them, so that the light goes round it and does not stop at each of its few corners."""
        from barro import normais
        v, f = s.v * 1000, s.f; n = normais(v, f); k = vezes; g = [(i, j) for i in range(k + 1) for j in range(k + 1 - i)]; onde = {p: q for q, p in enumerate(g)}; w = np.array([(k - i - j, i, j) for i, j in g]) / k
        t = [(onde[i, j], onde[i + 1, j], onde[i, j + 1]) for i in range(k) for j in range(k - i)] + [(onde[i + 1, j], onde[i + 1, j + 1], onde[i, j + 1]) for i in range(k) for j in range(k - 1 - i)]
        V = np.einsum('ab,cbk->cak', w, v[f]).reshape(-1, 3) @ s.R + s.c; N = nrm(np.einsum('ab,cbk->cak', w, n[f]).reshape(-1, 3)) @ s.R; F = (np.arange(len(f))[:, None, None] * len(g) + np.array(t)).reshape(-1, 3)
        q = np.repeat(nrm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])), len(g), 0) @ s.R; N = nrm(N + np.maximum(.2 - (N * q).sum(1), 0)[:, None] * q)    # (the game's own handle is wrung a quarter of a turn at both its ends: no point there may look into its own face)
        if espelho: V, N = V * [-1, 1, 1], N * [-1, 1, 1]
        return dict(v=(V / 1000).astype(F32), f=F.astype(np.int32), n=N.astype(F32), c=np.tile(F32([[.36, .30, .25]]), (len(V), 1)))


def polpas(H, O, f):
    """The places of a finger's belly that look for what it holds, and the way each looks: (n, 3), (n, 3)."""
    T, b = H['T'], H['G']['b'][f]; tp = T['ded_p'] if f else T['pol_p']; at = lambda q: np.interp(q, sorted(tp), [tp[k] for k in sorted(tp)]) * b; r, d = [], []
    for j, t in ((1, .55), (1, .85), (2, .3), (2, .7), (3, .3), (3, .62)) if f else ((1, .5), (1, .85), (2, .3), (2, .62)):
        i = 4 * f + j; o, R, L = O[i, :3], O[i, 3:12].reshape(3, 3), O[i, 12]; r.append(o + np.array([0, t * L, -at((j - 1 if f else j) + t)]) @ R); d.append(-R[2])
    return np.array(r), np.array(d)


def resolve(erro, x0, lo_, hi, h):
    """The least of erro near x0, each unknown tried by a step it can feel (h): from nought, a step in parts of itself would be no step at all."""
    from scipy.optimize import least_squares
    h = np.broadcast_to(np.asarray(h, float), np.shape(x0)); lo_, hi = np.asarray(lo_, float), np.asarray(hi, float); m = 1000.; return least_squares(lambda y: erro((y - m) * h), np.clip(x0, lo_ + .01 * h, hi - .01 * h) / h + m, bounds=(lo_ / h + m, hi / h + m), diff_step=1. / m, xtol=1e-6, ftol=1e-5).x * h - m * h


def fecha(H, pose, poe, longe, aperto=.7, polegar_em=None, quieto=.02, junto=None, peso=(.5, .8, .9, .9, 1, 1.2), lado_a_lado=.25, calmo=.5, puxa=.12, firme=1.):
    """Each finger closed until its belly lies on the thing: poe(O) sets the bones in the arm's frame, longe(p) is the distance to the thing; aperto: how deep the flesh is pressed. The joints stay in
    what a hand can do and near what they were (quieto). junto: the space between a finger and its neighbour, {finger: (neighbour, mm; None: as it falls)}, solved in that order."""
    L = LIMITES; junto = junto or {1: None, 2: None, 3: None, 4: None}; b = H['G']['b']; pesos = peso if isinstance(peso, dict) else {f: peso for f in range(1, 5)}
    for f, viz in junto.items():
        ps = np.array(pesos[f]); x0 = np.array(pose['dedos'][f], float); abre = x0 * [1, .5, .7, .7]; lo_, hi = np.array([[L['lado'][0], L['mcp'][0], L['pip'][0], L['dip'][0]], [L['lado'][1], L['mcp'][1], L['pip'][1], L['dip'][1]]], float)
        def erro(x):
            pose['dedos'][f] = tuple(x); O, _ = esqueleto(H, pose); O = poe(O); p, d = polpas(H, O, f); e = longe(p) + aperto; dobra = O[4 * f + 2, :3] - nrm(O[4 * f + 1, 9:12] + O[4 * f + 2, 9:12]) * H['T']['ded_p'][1] * b[f]; r = np.r_[1.5 * np.minimum(longe(dobra[None]) + 1.2, 0), np.where(e < 0, 1.6, 1.) * e * ps, (x - x0) * quieto * [9 if viz is None else 2, 1, 1, 1], .12 * (x[3] - .6 * x[2])]
            if viz is not None:                                                                        # (how far it is from its neighbour's own line, at the middle joint and near the end)
                g, mm = viz; q = O[4 * g + 1:4 * g + 4]; fim = O[4 * f + 3, :3] + O[4 * f + 3, 6:9] * O[4 * f + 3, 12] * .4; ln = []
                for c in (O[4 * f + 2, :3], O[4 * f + 3, :3], fim): t = np.clip(((c - q[:, :3]) * q[:, 6:9]).sum(1), 0, q[:, 12]); ln.append(np.linalg.norm(q[:, :3] + q[:, 6:9] * t[:, None] - c, axis=1).min())
                r = np.r_[r, lado_a_lado * (np.array(ln) - np.array([.97, .93, .88]) * (b[f] + b[g]) - mm)]
            return r
        x = resolve(erro, np.clip(abre, lo_ + .1, hi - .1), lo_, hi, .1); pose['dedos'][f] = tuple(np.round(x, 2))
    n = ('fora', 'palma', 'rola', 'mcp', 'ip'); t = pose['polegar']; x0 = np.array([t[k] for k in n], float); lim = [L['fora'], L['palma'], L['rola'], L['pmcp'], L['pip1']]
    def erro(x):
        t.update(zip(n, x)); O, _ = esqueleto(H, pose); O = poe(O); p, d = polpas(H, O, 0); e = longe(p) + aperto; r = [e[0] * .4 if e[0] > 0 else e[0], e[1] * .7 if e[1] > 0 else e[1], e[2], 1.2 * e[3]]
        h = 1.; g = np.array([(longe(p[3:4] + h * k) - longe(p[3:4] - h * k))[0] for k in np.eye(3)]) / (2 * h); r += list(4 * (nrm(g) + d[3]))                                              # (the pad faces the wall)
        if polegar_em is not None: r += list(puxa * (O[2, :3] + O[2, 6:9] * O[2, 12] - polegar_em))
        return np.r_[r, (x - x0) * quieto * calmo * [1, 1, 1, firme, firme], .06 * max(0., x[4] - 36.)]
    lo_, hi = np.array(lim, float).T; x = resolve(erro, np.clip(x0, lo_ + .1, hi - .1), lo_, hi, .1); t.update(zip(n, np.round(x, 2))); return pose


def poe_ossos(O, R, ori=np.zeros(3)):
    """The hand's bones in the arm's frame."""
    O = O.copy()
    for i in range(20): O[i, :3] = O[i, :3] @ R + ori; O[i, 3:12] = (O[i, 3:12].reshape(3, 3) @ R).ravel()
    return O


# ------------------------------------------------------------------ the two, and what their hands do ------------------------------------------------------------------
LUGAR = dict(um=(-260., .16), dois=(260., -.16))
def ao_mundo(p, quem, vetor=False):
    """From a person's own frame to the room of the pair (mm)."""
    x, a = LUGAR[quem]; c, s = math.cos(a), math.sin(a); p = np.asarray(p, float); q = p @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]); return q if vetor else q + [x, 0, 0]
def do_mundo(p, quem, vetor=False):
    x, a = LUGAR[quem]; c, s = math.cos(a), math.sin(a); p = np.asarray(p, float); return (p if vetor else p - [x, 0, 0]) @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
ESP = np.array([-1., 1, 1])
def cotovelo(S, W, a, b, polo):
    """Where the elbow goes between a shoulder and a wrist: the two bones keep their lengths, it hangs toward polo."""
    S, W = np.asarray(S, float), np.asarray(W, float); d = np.linalg.norm(W - S); u = (W - S) / d; x = (a * a - b * b + d * d) / (2 * d); h = math.sqrt(max(a * a - x * x, 0)); p = np.asarray(polo, float); p = nrm(p - u * (p @ u)); return S + u * x + p * h


def pessoa(nome):
    H = mestra(0. if nome == 'um' else 1.); H['P']['ante_L'] = 262. if nome == 'um' else 238.; H['P']['braco_L'] = 305. if nome == 'um' else 283.; H['nome'] = nome
    if nome == 'um': anos(H, 1.); formas(H, 1., .78); palmares(H, .95)
    else:
        lisa = lambda t, xs, ys, a: H['T'].__setitem__(t, {k: (1 - a) * v + a * float(np.interp(k, xs, ys)) for k, v in H['T'][t].items()})   # (hers: the joints hardly wider than the bones, the knuckles in a level with the back)
        lisa('ded_w', [-1, -.6, -.15, 0, .3, .55, .8, 1, 1.25, 1.5, 1.8, 2, 2.45, 3], [.80, .98, 1.05, 1.05, .95, .885, .92, .985, .91, .82, .84, .86, .79, .50], .6); lisa('ded_d', [-1, -.7, -.15, 0, .5, .85, 1, 1.5, 2, 2.5, 3], [.84, .93, .88, .88, .74, .81, .83, .65, .69, .57, .40], .6); formas(H, .14, .16); palmares(H, .62)
    return H


def mao_da_caneca(H, can, C=(5, 80, -52.5), inclina=0., alca=(0, .12, -1.)):
    """His right hand closed round the mug (in the mirror: a left one): the wall lies in the fork of the thumb and against the root of the index, the fingers go round it to their pads."""
    S = np.array([186., 1424, -20]); W = np.array([92., 1198, 212]); E = cotovelo(S, W, H['P']['braco_L'], H['P']['ante_L'], (.45, -1, -.25)); i = rad(inclina); X = nrm(np.array([0, 1., 0]) * math.cos(i) - nrm(np.array([-.55, 0, .835])) * math.sin(i)); Y = np.array([-.55, 0, .835]); Y = nrm(Y - X * (Y @ X)); R = np.stack([X, Y, np.cross(X, Y)])
    corte = lambda n, p, a, w: linha(H, n, [(9, x * 9.4, y) for x, y in p], a, w, e=.25, alc=4); corte('cicatriz', [(-.75, .47), (-.25, .56), (.25, .60), (.75, .70)], [0, .12, .11, 0], [.8, 1., 1., .8]); corte('cicatriz2', [(-.65, .43), (-.2, .51), (.2, .545), (.7, .63)], [0, -.16, -.16, 0], [.9, 1., 1., .9])  # (an old cut across a finger: a smooth low seam, the skin a little drawn beside it)
    centro = W + np.array(C, float) @ R; can.poe(centro, [0, 1., 0], np.array(alca, float) @ R)
    pose = dict(dedos=[None, (2, 40, 36, 18), (0, 46, 44, 22), (0, 48, 46, 23), (-2, 46, 44, 22)], polegar=dict(fora=42, palma=50, rola=92, mcp=24, ip=30), concha=.7); fecha(H, pose, lambda O: poe_ossos(O, R, W), can.longe, aperto=1.3, polegar_em=centro + np.array([24., -18, -35]) @ R, lado_a_lado=.5, junto={2: None, 3: (2, -1.5), 4: (3, .5), 1: (2, np.array([5., 2.6, 0.]))})      # (the middle and the ring finger press on each other; between the index and the middle one gap, a wedge that closes at the end)
    return Braco(H, pose, S, E, W, R)


def braco_dado(H, W=(60., 1104, 275), dorso=(0, .95, .32), polo=(.35, -1, -.35)):
    """His left forearm, given: bent across the waist with its back upward and a little to who looks, a broad flat place to lean on; the hand at its end at rest, palm to his body, half closed."""
    S = np.array([186., 1424, -20]); W = np.array(W, float); E = cotovelo(S, W, H['P']['braco_L'], H['P']['ante_L'], polo); f = nrm(W - E); Y = nrm(f + [.04, .06, -.30]); R = quadro(Y, dorso)
    return Braco(H, dict(dedos=[None, (-1, 38, 34, 14), (0, 48, 38, 16), (3.4, 53, 41, 17), (8, 55, 40, 17)], polegar=dict(fora=16, palma=40, rola=92, mcp=14, ip=16), concha=.6), S, E, W, R)


def assento(H, pose):
    """Where a hand's palm meets what it is laid on: points of its skin, in the hand's frame, and how much each counts."""
    B = Braco(H, pose); p, k = [], []
    for i, x, y, q in ((4, 0, .97, 1.8), (8, 0, .97, 1.), (12, 0, .97, .6), (16, 0, .97, .2), (4, 2, .62, .9), (8, 0, .6, .5), (12, 0, .6, .4), (0, 2, .55, .7), (0, 0, .9, .5), (MAO, -20, 26, .4)):
        o = B.no(i, x, y, 0); z = np.arange(0, 45, .1); d = -B.R[2] if i else nrm(-B.R[2] * .9 + B.osso(0)[1][2] * -.4); p.append(o + d * z[np.argmax(B.campo(o + d * z[:, None])[0] > 0)]); k.append(q)
    return np.array(p), np.array(k)


def mao_pousada(H, dele, t=.58, cruza=27., tomba=24., polo=(-38., -280, 5), so_lugar=False, voltas=3, vira=4., alvo=(57., 18.)):
    """Her right hand laid on his left forearm (dele). t: where along it; cruza: how much its fingers go over the top to the inner side (degrees), the thumb staying in front; tomba: how far to the front of its top;
    polo: where her elbow goes, in her own frame. The palm is seated first (it sinks and leans until its cushions lie on him), then the fingers go down as one wave, then both again."""
    A = ao_mundo(nrm(dele.W - dele.E), 'um', True); cima = nrm(np.array([0, 1., 0]) - A * A[1]); fora = nrm(np.cross(cima, A)); fora = fora if fora[2] > 0 else -fora; n = cima * math.cos(rad(tomba)) + fora * math.sin(rad(tomba))
    no = do_mundo(n, 'um', True); z = np.linspace(10, 80, 281); eixo = lambda t: dele.E + (dele.W - dele.E) * t; pose = dict(dedos=[None, (-1, 20, 13, 8), (0, 24, 20, 9), (1, 30, 27, 10), (2, 38, 32, 10)], polegar=dict(fora=20, palma=34, rola=74, mcp=15, ip=10), concha=.45)
    H['P'].update(teia_fora=9., teia_baixa=7.)                                                                                                       # (the thumb lies near the index: the skin between them is slack and hangs further out and lower, a saddle and not a pit)
    if not so_lugar: P, kp = assento(H, pose)
    dele.liga(); pele = lambda t: eixo(t) + no * z[np.argmax(dele.campo(eixo(t) + no * z[:, None])[0] > 0)]
    a, K, b = pele(t - .14), ao_mundo(pele(t), 'um'), pele(t + .14); A = ao_mundo(nrm(b - a), 'um', True); n = nrm(n - A * (n @ A))                    # (it lies along the slope of the arm, not along its bone)
    lado = np.cross(A, n); lado = lado if lado[2] < 0 else -lado; Y = A * math.cos(rad(cruza)) + lado * math.sin(rad(cruza)); m = lambda v: do_mundo(v, 'dois', True) * ESP; Y, Z = nrm(m(Y)), nrm(m(n)); R0 = np.stack([np.cross(Y, Z), Y, Z]); K = do_mundo(K, 'dois') * ESP
    S = np.array([158., 1434, -20]); perto = lambda p: dele.campo(do_mundo(ao_mundo(np.asarray(p) * ESP, 'dois'), 'um'))[0]; x = np.zeros(3)
    def poe(x):  # (the hand sinks x0 mm, nods x1 degrees, leans x2)
        a, b = rad(x[1]), rad(x[2]); r = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); q = np.array([[math.cos(b), 0, -math.sin(b)], [0, 1, 0], [math.sin(b), 0, math.cos(b)]]); R = q @ r @ R0; return R, K - np.array([4., 62, -15.5 + x[0]]) @ R
    def feito(x): R, W = poe(x); return Braco(H, pose, S, cotovelo(S, W, H['P']['braco_L'], H['P']['ante_L'], np.array(polo, float) * ESP), W, R)
    if so_lugar: return feito(x)
    antes = [None if q is None else list(q) for q in pose['dedos']], dict(pose['polegar'])
    for v in range(voltas):
        def erro(x):
            R, W = poe(x); e = perto(P @ R + W) + .3; O = poe_ossos(esqueleto(H, pose)[0], R, W); q = [np.maximum(-(perto(polpas(H, O, f)[0][2:]) + 2), 0) for f in range(1, 5)] if v else [np.zeros(1)]
            return np.r_[np.where(e < 0, 1.6 * e, .7 * e) * kp, np.concatenate(q), .05 * x[0], .06 * x[1], .45 * (x[2] - vira)]
        x = resolve(erro, x, [-9, -22, -26], [14, 22, 26], [.1, .3, .3]); R, W = poe(x)
        pose['dedos'] = [None if q is None else tuple(q) for q in antes[0]]; pose['polegar'] = dict(antes[1]); O = poe_ossos(esqueleto(H, pose)[0], R, W); q = O[1, :3] + m(A) * alvo[0] - m(cima) * alvo[1]                            # (where the thumb's end goes: along his arm to his hand, on the skin of its front)
        for _ in range(6): g = nrm(np.array([(perto((q + k)[None]) - perto((q - k)[None]))[0] for k in np.eye(3)])); q = q - g * (perto(q[None])[0] - 7.5) * .8
        fecha(H, pose, lambda O: poe_ossos(O, R, W), perto, aperto=.5, quieto=.1, peso={1: (.7, .8, .8, .9, 1, 1.2), 2: (.4, .5, .6, .8, 1, 1.2), 3: (.2, .35, .5, .8, 1, 1.2), 4: (.2, .35, .5, .8, 1, 1.2)}, junto={2: None, 1: (2, 2.), 3: (2, .4), 4: (3, 1.)}, lado_a_lado=.6, calmo=2.6, polegar_em=q, puxa=.6, firme=2.2)
    B = feito(x); B.assento = x; return B


def pontos(B):
    """Where the bones of the hand and of the forearm begin and end."""
    return np.array([B.no(i, 0, y, 0) for i in range(20) if B.O[i, 12] > 0 for y in (0, 1)] + [B.no(ANTE, 0, 0, 0)]) + B.ori


def rede_de(outro, qo, eo, B, q, e, mole, h=1.4, folga=26, onde=None):
    """The arm `outro` (of person qo; eo: it is a right one, held in the mirror) as distances on a net round a part of the arm B, in B's own frame: what B's flesh gives way to.
    mole: how much B's flesh keeps its own form (the other keeps the rest)."""
    k = onde if onde is not None else pontos(B); a, b = k.min(0) - folga, k.max(0) + folga; n = ((b - a) / h).astype(int) + 2
    p = np.stack(np.meshgrid(*[a[j] + h * np.arange(n[j]) for j in (2, 1, 0)], indexing='ij'), -1)[..., ::-1].reshape(-1, 3); w = do_mundo(ao_mundo(p * ESP if e else p, q), qo); w = w * ESP if eo else w; t = outro.toques; outro.toques = []; outro.liga(); d, _ = outro.campo(w); outro.toques = t
    from scipy.ndimage import gaussian_filter, maximum_filter; t, B.toques = B.toques, []; B.liga(); pele = np.abs(B.campo(p)[0]) < 1.2 * h; B.toques = t; d = d.reshape(n[::-1]).astype(F32)
    return d, a, h, mole, gaussian_filter(maximum_filter(np.where(pele.reshape(d.shape), np.maximum(-d, 0), 0), int(9 / h) | 1), 3.5 / h).astype(F32)     # (the last: how deep the deepest place near each one is)


def braco_solto(H):
    """Her left arm, that hangs: the hand a little closed, the thumb to the front."""
    S = np.array([158., 1434, -20]); E = np.array([194., 1155., -4.]); E = S + nrm(E - S) * H['P']['braco_L']; W = E + nrm(np.array([-8., -232, 50])) * H['P']['ante_L']; f = nrm(W - E); Y = nrm(f + [-.02, 0, .03]); X = nrm(np.array([-.45, 0, .9]) - Y * (np.array([-.45, 0, .9]) @ Y)); R = np.stack([X, Y, np.cross(X, Y)])
    return Braco(H, dict(dedos=[None, (-2, 16, 25, 12), (0, 21, 32, 15), (1, 25, 38, 19), (1, 29, 42, 21)], polegar=dict(fora=11, palma=21, rola=78, mcp=6, ip=10), concha=.35), S, E, W, R, fora=(1, 0, -.05))


def mede(H):
    """The numbers of a hand held open, on its own skin (mm)."""
    fechado = dict(ABERTA, polegar=dict(ABERTA['polegar'], fora=25, palma=16)); B = Braco(H, ABERTA); z = np.arange(0, 75, .05); r = {}
    def ate(p, d): d_, _ = B.campo(p + B.ori + np.outer(z, d)); return z[np.argmax(d_ > 0)]
    def corte(p, d): return ate(p, d) + ate(p, -d)
    X, Y, Z = B.R; o, _, _ = B.osso(8); ponta = B.no(11, 0, .4, 0); d3 = B.osso(11)[1][1]; topo = ponta + d3 * ate(ponta, d3); crista = B.no(9, 0, .38, 0); y = lambda p: p @ Y; c = B.no(8, 0, 1, 0)
    r['punho a ponta'] = y(topo) ; r['palma'] = y(crista); r['medio da prega'] = np.linalg.norm(topo - crista); r['medio do no'] = np.linalg.norm(topo - c)
    a, b = B.no(4, 0, 1, 0), B.no(16, 0, 1, 0); r['nos'] = (a + X * ate(a, X)) @ X - (b - X * ate(b, -X)) @ X; r['grossura nos nos'] = corte(c, Z)
    for f, n in ((1, 'indicador'), (2, 'medio'), (3, 'anelar'), (4, 'minimo'), (0, 'polegar')): i = 4 * f + 2; r[n] = corte(B.no(i, 0, 0, 0), B.osso(i)[1][0])
    w = B.no(MAO, 0, -4, 0); r['pulso largo'], r['pulso alto'] = corte(w, X), corte(w, Z)
    t = [max(corte(B.volta(g, .33)[0], B.volta(g, .33)[1]) for g in range(0, 180, 10)), min(corte(B.volta(g, .33)[0], B.volta(g, .33)[1]) for g in range(0, 180, 10))]; r['antebraco largo'], r['antebraco alto'] = t
    tips = {f: y(B.no(4 * f + 3, 0, 1, 0)) for f in range(1, 5)}; r['indicador abaixo do anelar'] = tips[3] - tips[1]; r['minimo contra a junta do anelar'] = tips[4] - y(B.no(15, 0, 0, 0))
    B = Braco(H, fechado); X = B.R[0]; b = B.no(16, 0, 1, 0); r['com o polegar'] = max((a + X * ate(a, X)) @ X for a in (B.no(1, 0, 0, 0), B.no(1, 0, .5, 0), B.no(2, 0, 0, 0))) - (b - X * ate(b, -X)) @ X; return r


QUER = {'punho a ponta': (192, 174), 'nos': (87, 76), 'com o polegar': (104, 90), 'palma': (107, 98), 'medio da prega': (83, 76), 'medio do no': (104, 95), 'grossura nos nos': (29, 25), 'indicador': (20, 17), 'medio': (20, 17), 'anelar': (19, 16), 'minimo': (17, 14), 'polegar': (23, 19), 'pulso largo': (62, 53), 'pulso alto': (42, 35), 'antebraco largo': (95, 80), 'antebraco alto': (82, 69)}


# ------------------------------------------------------------------ the cloth that waits: a plain body and two sleeves, only so that the pair can be looked at whole ------------------------------------------------------------------
def espera(quem, bracos):
    """A stand-in for the tunic below the bust (its own maker does it): a trunk and two short sleeves with a few falls of cloth. bracos: [(shoulder, elbow)] in the person's frame, mm."""
    from scipy.ndimage import gaussian_filter
    def tubo(anel, n, m, topo=False): v = np.array([[anel(i / (n - 1), 2 * math.pi * j / m) for j in range(m)] for i in range(n)]); i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); a = i * m + j; b = i * m + (j + 1) % m; return v.reshape(-1, 3), np.concatenate([np.stack([a, b, b + m], -1).reshape(-1, 3), np.stack([a, b + m, a + m], -1).reshape(-1, 3)])
    k = 1. if quem == 'um' else .88; r = np.random.default_rng(3 if quem == 'um' else 8); fase = r.uniform(0, 6.28, 6); ms = []
    def dobras(u, a, f, forca): return forca * sum(math.sin(q * a + fase[i] + 1.3 * math.sin(2.1 * u + fase[i])) / (1 + .35 * i) for i, q in enumerate(f)) / 2
    Y = [1440, 1405, 1360, 1300, 1230, 1150, 1070, 990, 930]; A = np.array([120, 172, 184, 182, 172, 162, 166, 180, 190]) * k; F = np.array([70, 96, 112, 118, 112, 108, 112, 120, 126]) * k; T = np.array([70, 96, 104, 104, 98, 94, 100, 112, 118]) * k; s = np.linspace(0, 1, len(Y))
    fy, fa, ff, ft = [PchipInterpolator(s, q) for q in (Y, A, F, T)]
    def tronco(u, a): c, z = math.cos(a), math.sin(a); d = dobras(6 * u, a, (7, 11, 17), 5 * min(1, 3 * u)); w = float(fa(u)) + d; h = float((ff if z > 0 else ft)(u)) + d; return [math.copysign(abs(c) ** .86, c) * w, float(fy(u)), -12 + math.copysign(abs(z) ** .9, z) * h]
    v, f = tubo(tronco, 90, 220); ms.append((v, f[:, ::-1]))
    for S, E in bracos:
        S, E = np.array(S, float), np.array(E, float); y = nrm(E - S); x = nrm(np.cross(y, [0, 0, 1.])); R = np.stack([x, y, np.cross(x, y)]); L = np.linalg.norm(E - S); S = S - [math.copysign(8, S[0]), 0, 0]
        def manga(u, a):
            if u > .86: t = (u - .86) / .14; q = .80 * L; ra = (66 + 6) * k - 5 * t; u2 = 1.; q = .80 * L - 22 * t  # (the hem turns in)
            else: u2 = u / .86; q = -.12 * L + .92 * L * u2; ra = np.interp(u2, [0, .03, .08, .16, .3, .6, 1], [3, 28, 45, 56, 61, 63, 72]) * k
            ra += dobras(5 * u2, a, (3, 5, 9), 3.6 * min(1, 2 * u2)) * k; return S + np.array([math.cos(a) * ra, q, math.sin(a) * ra]) @ R
        ms.append(tubo(manga, 60, 120))
    v, f, n = [], [], 0
    for q, t in ms: v.append(q); f.append(t + n); n += len(q)
    return dict(v=np.concatenate(v), f=np.concatenate(f)[:, ::-1])


# ------------------------------------------------------------------ the four arms, made ------------------------------------------------------------------
QUEM = dict(caneca='um', dado='um', pousada='dois', solto='dois'); DIREITO = ('caneca', 'pousada')                                       # whose arm each is; the right ones are made in the mirror
COR = np.array([(.40, .375, .35), (.43, .405, .375), (.455, .43, .40)])                                                                 # the clay: the skin, a nail, its moon


def braco(nome, caneca=None, toca=True):
    """One arm of the four with what it touches: (the arm, the thing or the arm it touches)."""
    if nome == 'caneca': can = Caneca(caneca); B = mao_da_caneca(pessoa('um'), can); B.toques = [can.rede()]; return B, can
    if nome == 'solto': return braco_solto(pessoa('dois')), None
    dele = braco_dado(pessoa('um')); dela = mao_pousada(pessoa('dois'), dele)
    if nome == 'dado': H = pessoa('um'); rugas(H, dele, dela); dele = braco_dado(H)
    if nome == 'pousada': dela.toques = [rede_de(dele, 'um', False, dela, 'dois', True, .45)] if toca else []; return dela, dele
    onde = do_mundo(ao_mundo(pontos(dela) * ESP, 'dois'), 'um'); dele.toques = [rede_de(dela, 'dois', True, dele, 'um', False, .55, onde=onde)] if toca else []; return dele, dela


def rugas(H, dele, dela):
    """The skin of his arm before her thumb: pushed a little toward his hand, it stands in two fine folds."""
    p = do_mundo(ao_mundo((dela.no(2, 0, .62, 0) + dela.ori) * ESP, 'dois'), 'um') - dele.ori; o, R, L = dele.osso(ANTE); y = (p - o) @ R[1] / L; k = dele.H['T']['giro']; x = sorted(k)
    a = lambda y: math.degrees(math.atan2((p - o) @ R[2], (p - o) @ R[0]) - dele.P['giro'] * float(PchipInterpolator(x, [k[v] for v in x])(y)))
    for d, h, s in ((13.5, -.42, 0), (18., -.26, 5)): c = y + d / L; linha(H, 'ruga', [(ANTE, a(c) + s + g, c + q / L) for g, q in ((-20, -2.6), (-7, .3), (7, .4), (20, -2.4))], [0, h, h, 0], 1.05, e=.1, raio=25)


def lugares(nome, B):
    e = ESP if nome in DIREITO else 1; return {k: np.round(p * e / 1000, 3).tolist() for k, p in (('ombro', B.S), ('cotovelo', B.E), ('pulso', B.W))}


def confere(arq):
    """A kept model opened again. What is wrong with it, in words: a hole, a turned face, an empty one, a point without a true normal, a point of no face, two points in one place."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    z = np.load(arq); v, f, n = z['v'].astype(float) * 1000, z['f'].astype(np.int64), z['n'].astype(float); mal = []; diz = lambda k, s: mal.append('%d %s' % (k, s)) if k else None
    diz((~np.isfinite(v)).sum() + (~np.isfinite(n)).sum(), 'numbers that are none'); g = np.linalg.norm(n, axis=1); diz((np.abs(g - 1) > 2e-3).sum(), 'points without a true normal'); diz(len(v) - len(np.unique(f)), 'points of no face')
    _, lugar = np.unique(np.round(v * 1e4).astype(np.int64), axis=0, return_inverse=True); lugar = lugar.ravel(); solto = len(v) - lugar.max() - 1; w = lugar[f]      # (a thing of flat planes keeps its corners apart: it is closed by the places, not by the numbers)
    A = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); area = np.linalg.norm(A, axis=1) / 2; diz((area < 1e-4).sum(), 'empty faces'); lado = (nrm(A) * nrm(n[f].sum(1))).sum(1); diz((lado <= 0).sum(), 'faces turned against their normals')
    N = lugar.max() + 1; e = np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]]); vai, volta = e[:, 0] * N + e[:, 1], e[:, 1] * N + e[:, 0]; u, k = np.unique(vai, return_counts=True); diz((k > 1).sum(), 'edges gone over twice the same way'); diz((~np.isin(volta, u)).sum(), 'edges with a face on one side only: holes')
    _, peca = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(N, N)), directed=False); vol = np.bincount(peca[w[:, 0]], (v[f[:, 0]] * A).sum(1) / 6000.); diz((vol <= 0).sum(), 'bodies inside out')
    T2, _ = leques(w, N); furos = (2 * len(vol) - (T2.max() + 1 - len(f) // 2)) // 2; diz(T2.max() + 1 - N, 'points where two sheets touch')
    return dict(pontos=len(v), triangulos=len(f), corpos=len(vol), furos=int(furos), cm3=np.round(vol, 1).tolist(), fio=[round(float(q), 2) for q in np.percentile(np.linalg.norm(v[f[:, 0]] - v[f[:, 1]], axis=1), [1, 50, 99])], pontos_no_mesmo_lugar=int(solto), pior_face=round(float(np.degrees(np.arccos(np.clip(lado.min(), -1, 1)))), 1)), mal


def barro_de(nome, B, passo=1.1, teto=145000):
    """The arm's net as it is kept: metres, its person's own frame, triangles, the clay of each point."""
    B.liga(); M, k = remenda(B, tece(B, B.malha(passo, voltas=2), teto)); print(nome, 'places mended', k); M = espelho(M) if nome in DIREITO else M; return dict(v=(M['v'] / 1000).astype(F32), f=M['f'].astype(np.int32), n=M['n'].astype(F32), c=COR[M['m']].astype(F32))


if __name__ == '__main__':  # mao.py ARM OUT.npz [MUG.npz [HELD.npz]] makes one arm; mao.py mede prints the numbers; mao.py junta OUT.npz A.npz B.npz puts two arms in one file
    a = sys.argv[1:]
    if a[0] == 'mede':
        for i, q in enumerate(('um', 'dois')):
            for k, v in mede(pessoa(q)).items(): w = QUER.get(k); print(q, k, round(float(v), 1), '' if not w else '(%d: %+.1f%%)' % (w[i], 100 * (v / w[i] - 1)))
    elif a[0].startswith('aberta-'):  # (the open hand of um or dois, alone)
        B = Braco(pessoa(a[0][7:]), aberta(a[0][7:])); M, _ = remenda(B, tece(B, B.malha(1.0, True, voltas=2), 110000)); np.savez(a[1], v=(M['v'] / 1000).astype(F32), f=M['f'], n=M['n'].astype(F32), c=COR[M['m']].astype(F32)); print(a[1], len(M['v']))
    elif a[0] == 'junta':
        Z = [np.load(q) for q in a[2:]]; k = np.cumsum([0] + [len(z['v']) for z in Z]); np.savez_compressed(a[1], f=np.concatenate([z['f'] + q for z, q in zip(Z, k)]).astype(np.int32), **{q: np.concatenate([z[q] for z in Z]).astype(F32) for q in 'vcn'}); print(a[1], k.tolist(), sum(len(z['f']) for z in Z))
    elif a[0] == 'confere':
        r = [(q, *confere(q)) for q in a[1:]]; [print(os.path.basename(q), s, 'nothing wrong' if not mal else mal) for q, s, mal in r]; sys.exit(any(mal for _, _, mal in r))
    else:
        B, coisa = braco(a[0], a[2] if len(a) > 2 else None); print(a[0], lugares(a[0], B)); print('gesto', {k: [None if x is None else [round(float(y), 1) for y in x] for x in v] if k == 'dedos' else {i: round(float(j), 1) for i, j in v.items()} if k == 'polegar' else v for k, v in B.pose.items()})
        if a[0] == 'caneca' and len(a) > 3: m = coisa.modelo(); np.savez_compressed(a[3], **m); print('caneca: centro', np.round(coisa.c * ESP / 1000, 4).tolist(), 'alca para', np.round(-coisa.R[0] * ESP, 3).tolist(), 'eixo', np.round(coisa.R[1] * ESP, 3).tolist())
        M = barro_de(a[0], B); np.savez(a[1], **M); print(a[1], len(M['v']), len(M['f']))
