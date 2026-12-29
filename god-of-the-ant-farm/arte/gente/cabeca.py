# cabeca: the master head. One solid (cabeca.c: bone, cartilage, fat, skin, hair, cloth) and the numbers that make a person of it: the sex, the
# LIKENESS (what is of the family and of the one) and the YEARS, each a function of its own that only moves numbers — two people are the
# same sculpture with other numbers. Everything here in millimetres, the origin between the eyes; the model goes out in the game's frame
# (metres, the eyes at y = 1.700).
#   python arte/gente/cabeca.py PASTA [um|dois] [passo=.62] [teto=390000] [cabelo=0]      writes PASTA/um.npz, PASTA/dois.npz (the delivery: passo=.66)
import ctypes, hashlib, itertools, math, os, re, subprocess, sys, tempfile, time
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator, Akima1DInterpolator
AQUI = os.path.dirname(os.path.abspath(__file__)); F32 = np.float32
_p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
_l, _f = ctypes.c_long, ctypes.c_float
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
OLHOS_Y = 1.700
FONTE = open(os.path.join(AQUI, 'cabeca.c')).read()
NOMES = sorted(set(re.findall(r'P\((\w+)\)', FONTE)) - {'n'}); TABS = sorted(set(re.findall(r'\bT_(\w+)', FONTE)) - {'x'})
_LIB = None


def lib():
    """The solid, compiled once: the names of the numbers are written before it."""
    global _LIB
    if _LIB is None:
        c = 'enum {%s, P_FIM};\nenum {%s, T_FIM};\n' % (', '.join('P_' + n for n in NOMES), ', '.join('T_' + n for n in TABS)) + FONTE; base = os.path.join(tempfile.gettempdir(), 'cabeca-' + hashlib.md5(c.encode()).hexdigest()[:10])
        if not os.path.exists(base + '.so'): open(base + '.%d.c' % os.getpid(), 'w').write(c); subprocess.run(['cc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', base + '.%d.c' % os.getpid(), '-o', base + '.%d.t' % os.getpid(), '-lm'], check=True); os.replace(base + '.%d.t' % os.getpid(), base + '.so')
        _LIB = ctypes.CDLL(base + '.so'); _LIB.malha.restype = _l
    return _LIB


# ------------------------------------------------------------------ the numbers of the master ------------------------------------------------------------------
def mestra(mulher=0.):
    """The head of twenty-five: the man's, the woman's, or anything between. P: numbers; T: tables (knots of a smooth line)."""
    m = lambda a, b: a + (b - a) * mulher
    e = m(1., .945)  # (she is the same head a little smaller; what does not shrink with it — the eyes — is given back by hand)
    P = dict(escala=e,
             cranio_y=28, cranio_z=-7, cranio_f=m(92, 92), cranio_b=m(95, 96), cranio_a=m(87.5, 88), cranio_l=m(76.5, 77.5), cranio_ovo=m(.06, .09),
             mandibula_x=.05, mandibula_quina=m(11, 19),
             glabela_y=13, glabela_z=m(82.3, 76.2), arcada_y=m(17, 21.8), arcada_z=m(77.0, 76.5), maca_x=m(44, 43.5), maca_y=m(-20, -18), maca_z=m(60, 60.5), maca_l=m(56, 52.5), maca_r=m(11, 12), maca_junta=m(20, 27), borda_x=m(55, 53), borda_k=m(9, 22),
             queixo_y=m(-99, -92.6), queixo_z=m(78, 72.4), queixo_l=m(22, 12),
             olho_x=32 / m(1, .975), olho_z=m(68.45, 65.95), olho_r=12.4 / m(1, .965), olho_torto=.5, orbita_giro=.30, orbita_l=m(22, 22.5), orbita_a=m(15.5, 15.0), orbita_f=m(15, 10),
             palpebra_giro=.2, palpebra_e=2.0, olho_canto=2.8, olho_inclina=m(.9, 1.5), olho_desigual=.25, prega_some=m(9, 8), prega_corte=.8, canto_i=m(15.6, 16.5), canto_o=m(15.7, 18.3), iris_r=6.0 / m(1, .945), pupila_l=3.05, pupila_a=2.55, pupila_y=1.2, pupila_f=4.6, lume_l=.5, caruncula=m(10.1, 11.6), carunc_x=m(2.2, 2.8), carunc_l=m(2.9, 3.6), nariz_quina=m(5.5, 8.5), ponte=m(.88, .88), ponte_sobe=m(.4, .7), malar_x=m(43, 41.5), malar_y=m(-19, -18.5), malar_z=m(62, 62), malar_h=m(1.0, 2.4), malar_quina=m(1.5, 1.05), malar_sobe=m(9, 11), malar_arco=m(.6, 1.0), olhar_x=.025, olhar_y=m(.0, .035),
             ponta_y=m(-37.4, -35.4), ponta_z=m(113.8, 114.5), ponta_r=m(8.2, 7.0), ponta_l=m(6.5, 5.2), ponta_d=m(3.2, 2.9), ponta_dr=m(5.9, 4.7), nariz_sub_y=m(-45.6, -44.0), nariz_sub_z=m(100.3, 95.5), asa_x=m(12.8, 12.8), asa_y=m(-37.0, -36.1), asa_z=m(97, 95.0), asa_e=m(4.9, 4.2), asa_a=m(6.2, 5.1), narina_x=m(7.4, 6.8), narina_z=m(2.6, 2.6), narina_a=m(3.2, 3.0), narina_giro=.40, narina_e=m(2.9, 2.2), narina_l=m(5.4, 4.5),
             boca_y=m(-68.2, -67.9), boca_l=m(26.5, 25.3), boca_torta=.4, boca_fundo=1.1, boca_fim=.95, boca_folga=m(1., .5), boca_canto=1., boca_sobe=m(.6, .7), sulco_mento=m(10, 9.5),
             orelha_t=1., orelha_l=m(1.12, 1.2), orelha_x=m(70, 69), orelha_y=-15, orelha_z=-1, orelha_abre=.42, orelha_tomba=.30, orelha_lobulo=0,
             laringe_y=-130, laringe_z=m(43, 15), fossa_y=m(-177, -180), fossa_z=m(28, 22.5), clav_mole=m(0, 4), pescoco_junta=m(10, 15), pele_fina=m(.045, .015),
             gola_y=m(-152, -158), gola_z=-28, gola_l=m(92, 95), gola_a=m(56, 66), gola_f=m(78, 82), pano_e=2.4, peito=m(0, 38), ombro_x=m(124, 110), ombro_y=m(-232, -232), prega_xs=132, prega_ys=-176, prega_x=0, prega_ladeira=6, quebra=0, quebra_x=30, prega_vv=0, toga_h=0, toga_x=66, toga_y=-158, toga_barriga=0, busto_y=m(-300, -296), busto_sobe=m(52, 52),
             nariz_rol=m(.05, .11), columela=m(1.6, 1.0), asa_c=m(11.4, 10.8), asa_k=4.6, ponta_sobe=m(4, 5), nariz_desvio=m(.5, -.4), ombros_sobem=m(16, 21), arcada_fz=m(68.2, 65.8), pele_larga=m(.12, .10), palpebra_borda=m(.5, .38), palpebra_quina=.75, palpebra_beira=9., labio_fio=m(.10, 0), ponta_k=m(7, 8.5), columela_l=m(2.5, 2.2), laringe_l=m(11, 8.5), laringe_a=m(18, 15), laringe_k=m(11, 12), iris_risco=.42, iris_fundo=.3, sobr_h=m(0, .62), casaco_h=0, casaco_n=5.5, calvo=0, giro=0, tomba=0, olhar_l=0, bolsa_torta=0,
             torto_x=.9, torto_y=.7, cabelo_junta=.8)
    T = dict(  # y: the front, the back, the half width, where it is widest, how square
        rosto_f={-150: 80, -125: 88, -112: m(91, 87.5), -98: m(93, 89.5), -84: m(91.5, 89), -70: m(94.5, 92.5), -55: m(95, 93.5), -45: 92.5, -30: 87, -15: 84.5, 0: 85, 12: 87, 30: 86, 60: 78, 90: 60},
        rosto_b={-150: -10, -100: -15, -70: -25, 0: -45, 60: -60, 90: -60},
        rosto_l={-150: 40, -118: m(48, 43), -98: m(53, 42), -80: m(55.8, 50.2), -65: m(58, 55.2), -45: m(62, 60), -25: m(65, 61.5), -10: m(66.5, 63.5), 10: m(66, 64.5), 30: 64, 60: 60, 90: 50},
        rosto_z={-150: 5, -100: 10, -70: 11, -40: 10, -10: 6, 20: 0, 60: -10, 90: -10},
        rosto_n={-150: 1.75, -110: 1.75, -90: 1.78, -70: 1.95, -50: 2.1, -30: 2.3, -10: 2.45, 15: 2.6, 40: 2.4, 90: 2.2},
        # z: the lower border of the jaw
        mandibula={-40: -58, -10: -64, 8: m(-74, -74), 25: m(-87, -84.5), 45: m(-100, -93.7), 65: m(-110.5, -101.5), 80: m(-115, -106), 95: m(-115.5, -107), 120: -112},
        # y: the ridge of the nose, half the width of its back, the slope of its sides
        nariz_z={-50: 118, -39: m(114.8, 114.7), -30: m(111.6, 111), -18: m(105, 103), -6: m(96, 93),  # (the profile is the family's: what rounds the bridge never moves it)
 4: m(88.5, 86), 12: m(88.5, 85.5), 20: 84, 27: 74, 40: 50},
        nariz_a={-50: 4, -38: m(4.0, 3.2), -31: m(3.2, 2.0), -23: m(2.7, 1.9), -12: m(4.0, 2.9), -3: m(3.1, 2.4), 4: m(2.8, 2.5), 14: 5.5, 26: 12, 40: 16},
        nariz_s={-50: .62, -36: .60, -18: .58, 0: .62, 10: .8, 26: 1.2, 40: 1.4},
        # t = |x| over half the mouth: the line, the two borders, how full each lip is, how deep the cut
        boca_meio={0: -.7, .12: -.3, .28: .9, .5: .9, .75: .1, .92: .3, 1.05: .5, 1.5: .5},
        boca_cima={0: m(7.2, 8.6), .10: m(7.6, 8.9), .2: m(8.7, 10.0), .3: m(8.8, 10.1), .5: m(7.0, 8.2), .75: m(3.7, 4.6), .95: .6, 1.05: .0, 1.5: 0},
        boca_baixo={0: m(-10.3, -11.6), .25: m(-10.2, -11.5), .5: m(-8.6, -9.9), .75: m(-5.2, -6.2), .95: -1.4, 1.05: -1, 1.5: -1},
        boca_vc={0: m(.92, .90), .3: m(.96, .98), .6: m(.8, .78), .85: m(.42, .38), 1.0: .12, 1.2: 0, 1.5: 0}, boca_vb={0: m(.92, .94), .3: m(.95, 1.0), .6: m(.80, .78), .85: m(.36, .36), 1.0: m(.05, .12), 1.2: 0, 1.5: 0},
        # s: 0 the line, 1 the border of the red, 2 the nose (or the fold of the chin)
        labio_cima={0: 3.5, .10: 4.4, .2: 5.2, .33: 5.8, .55: 6.1, .8: 5.8, 1.0: 5.2, 1.12: 4.3, 1.35: 3.3, 1.7: 1.6, 2: .5, 2.4: 0, 3: 0},
        labio_baixo={0: 2.6, .10: 3.9, .2: 5.1, .33: 6.1, .5: 6.6, .75: 6.1, 1.0: 4.5, 1.15: 3.5, 1.4: 2.0, 1.8: .6, 2.2: 0, 3: 0},
        # across the eye (mm from the pupil, + toward the ear): the two lids, the crease, its fold, the bag
        palpebra_c={-19: -1.2, -15.5: -.7, -13: m(1.1, 1.0), -9: m(3.0, 2.45), -3: m(4.45, 4.2), 2: m(4.35, 4.15), 8: m(3.2, 3.1), 12.5: m(1.4, 1.75), 15.6: m(-.3, .4), 19: m(-2, -1.0)},
        palpebra_b={-19: -1.4, -15.5: -1.7, -12: -2.9, -6: -4.8, 0: m(-5.75, -7.2), 5: m(-5.85, -7.05), 10: m(-4.0, -4.3), 13: m(-2.2, -1.9), 15.6: -.4, 19: 1},
        sobr_y={4: 14.5, 11: 16.4, 18: 18.6, 28: 21.6, 38: 23.2, 46.5: 21.4, 53: 17, 62: 10}, sobr_m={4: 2.8, 12: 3.2, 22: 3.3, 34: 2.7, 46: 1.9, 56: 1.3, 62: 1.2}, sobr_a={4: 0.0, 9: 8.3, 14: 15.3, 22: 22.8, 32: 27.4, 42: 28.1, 50: 26.1, 56: 23.1, 62: 19.4},
        borda={0: 0, 180: 0}, prega_toga={-20: 0, 0: 0, 400: 0}, prega_y={-22: 3, -16: 4.8, -10: 7.8, -3: 9.4, 4: 9.3, 10: 7.6, 16: 4.6, 21: 2.4, 28: 0},
        prega_v={-22: 0, -16: .5, -8: 1.0, 0: 1.2, 8: 1.4, 14: 1.0, 19: m(.4, .2), 24: 0, 30: 0}, prega_c={-22: 0, -17: m(.2, .1), -10: m(.8, .5), 0: m(.9, .65), 8: m(.75, .5), 13: m(.25, .08), 16: 0, 30: 0},
        bolsa_y={-22: -5, -14: -8.5, -5: -13, 5: -14, 14: -11, 22: -6}, bolsa_v={-22: 0, -12: .4, 0: .5, 10: .3, 18: 0, 30: 0}, bolsa_c={-22: 0, -16: .2, -10: .35, -2: .2, 8: .05, 18: 0, 30: 0},
        # the neck and the shoulders
        tronco_f={-500: 60, -345: m(66, 55), -300: m(64, 55), -262: m(55, 48), -230: m(44, 37), -204: m(40, 32), -186: m(38, 27), -174: m(37.5, 28), -160: m(40.5, 32), -145: m(43, 33), -130: m(43, 36), -115: m(45.5, 39), -98: m(47.5, 42), -70: 40, -20: 30, 10: 20},
        tronco_b={-500: -112, -345: m(-124, -112), -250: m(-125, -113), -210: m(-118, -107), -180: m(-93, -86), -160: m(-83.5, -76), -140: m(-79.5, -71.5), -120: m(-78, -69.5), -100: m(-73.5, -66), -80: m(-72, -65), -60: m(-73, -67), -40: -70, 10: -60},
        tronco_l={-500: 170, -345: m(186, 166), -300: m(198, 175), -262: m(199, 175), -230: m(189, 165), -211: m(174, 151), -199: m(159, 138), -188: m(141, 123), -177: m(121, 101), -167: m(103, 87), -157: m(87.5, 76.5), -146: m(76, 68), -132: m(67.4, 60.2), -118: m(62.6, 55.2), -103: m(59, 52.4), -88: m(57, 52.2), -70: m(57, 52.4), -40: 55, 10: 50},
        tronco_z={-500: -30, -292: -32, -232: -42, -192: -42, -162: -34, -140: -26, -100: -20, 10: -16}, tronco_n={-500: 2.3, -252: 2.3, -192: 2.1, -155: 1.95, -120: 1.78, -90: 1.8, 10: 2},
        # the muscle of the neck, from behind the ear to the pit of the throat: where its middle is at each height, how thick
        ecm_x={-30: 44, -46: m(52, 52), -60: m(52.3, 51.5), -75: m(48.6, 46.5), -90: m(44.5, 41), -105: m(39.5, 35.5), -120: m(35, 30.5), -135: m(29.5, 26), -150: m(23, 20.5), -165: m(16, 14.5), -180: m(10.5, 9.5), -195: 8}, ecm_z={-30: -22, -46: -17, -60: m(-10, -10), -75: m(-2, -3), -90: m(5, 3), -105: m(10.5, 8), -120: m(15, 12), -135: m(19, 15.5), -150: m(22.5, 18.5), -165: m(24, 20), -180: m(23, 18.5), -195: 14}, ecm_r={-30: 1, -46: 6.5, -60: m(8.3, 8.2), -90: m(9, 8), -120: m(8.2, 7), -150: m(6.6, 5.6), -168: m(5.2, 4.4), -182: 2.6, -195: 1},
             # the folds of the tunic over the arm, by the angle round the shoulder (before and behind: tunica)
             prega_braco={-1.8: 0, -1.0: .2, -.62: 3.2, -.45: 1.0, -.2: .2, .2: .2, .50: 1.2, .68: 3.6, .86: .6, 1.2: .2, 2: 0})
    B = [  # lumps: (name, centre, half sizes along [dir, across, out], height, dir)
        ('testa', (26, 48, 80), (26, 20, 22), m(1.0, 1.6)), ('testa_meio', (0, 52, 86), (22, 20, 20), m(.4, .8)), ('testa_alta', (0, 66, 74), (52, 30, 26), m(3.5, 5.5)), ('sobre_arcada', (30, 34, 88), (30, 7, 16), m(-1.4, -.5)),
        ('tempora', (66, 27, 36), (27, 24, 17), m(-3.6, -1.0)), ('sob_maca', (m(50, 51), m(-52, -46), m(60, 50)), (20, m(15, 13), 20), m(-3.0, 1.2), (0.2, 1, 0)), ('ao_lado_da_boca', (30, -80, 80), (11, 13, 13), m(0, 1.7)), ('maca_frente', (m(42, 38), m(-20, -22), 74), (m(17, 19), m(12, 14), 18), m(1.6, 1.6), (1, -0.3, 0)), ('ao_lado_da_asa', (26, -36, 86), (10, 13, 12), m(0, 2.2)),
        ('infraorbital', (24, -19, 82), (15, 6, 14), m(-1.2, .9), (1, -.45, -.2)), ('asa_macia', (18, -30, 91), (6, 6, 7), m(2.2, 1.6), (.6, .5, .6)), ('sob_canto', (m(20, 24), m(-13, -15.5), 82), (m(10, 14), m(7, 8), 14), m(0, 3.0), (1, -.4, 0)), ('malar_alto', (49, -18, 72), (17, 9, 16), m(0, 2.2), (1, .28, -1)), ('sob_malar', (47, -43, 68), (14, 11, 16), m(0, 0), (1, .3, -.8)), ('canto_osso', (55, 6, 58), (9, 13, 12), m(0, 2.0)), ('bochecha', (m(47, 38), m(-45, -51), m(62, 73)), (m(27, 23), m(22, 20), 20), m(.8, 5.4), (0.3, 1, 0)), ('meio_do_osso', (40, -90, 48), (19, 11, 18), m(0, 2.3), (-.2, .3, 1)), ('masseter', (56, -56, 20), (24, 14, 14), m(2.0, .6), (-.15, 1, -.2)),
        ('canto_boca', (m(27.4, 26.6), m(-68.2, -67.8), 86), (4.8, 4.2, 9), m(-1.3, -.35)), ('modiolo', (m(34.5, 34), -69.5, 82), (m(9, 9), m(10, 10), 10), m(.3, .2)), ('sob_labio', (0, -85, 95), (12, 7, 11), m(-1.5, -.9)), ('mento_lado', (25, -92, 78), (10, 10, 12), m(0, 1.8)), ('mento_canto', (m(13, 9.5), m(-102, -98.5), 90), (8, 7.5, 10), m(1.2, 1.1)), ('mento_cova', (0, -98, 94), (4.5, 6.5, 9), m(-1.6, -.4)),
        ('covinha_philtro', (0, m(-55, -51.5), 100), (m(3.4, 3.6), m(9, 4.6), 9), m(-1.0, -.62)), ('philtro_borda', (4.6, m(-56, -52.5), 100), (m(8, 6), 2.6, 9), m(.6, .3), (0.12, 1, 0)), ('botao', (0, m(-64, -61.5), 100), (5, 4.5, 8), m(.4, .9)), ('raiz', (0, 7, 92), (9, 7, 9), -.8), ('raiz_lado', (13, 2, 84), (6, 8, 8), m(-2.2, -1.3)),
        ('sob_queixo_mole', (0, m(-122, -112), m(58, 53)), (24, 16, m(22, 20)), m(5.5, 9.3)), ('nuca', (0, -50, -76), (26, 14, 18), -1), ('occipital', (0, 6, -100), (30, 22, 20), 1.5), ('angulo', (52, m(-63, -67), 14), (m(13, 15), m(12, 14), 16), m(.8, 2.4)), ('sob_queixo', (20, -116, 50), (24, 14, 14), m(-1.5, -.5), (0, 0, 1)), ('fossa_ext', (0, m(-178, -181), m(30, 24.5)), (m(9, 12), m(10, 7), 12), m(-5.5, -3.2)), ('supraclav', (46, -168, -6), (24, 10, 16), -4),
        # the neck's own, behind: the two cords and the furrow between them, the last bone
        ('pescoco_corda', (15, -112, m(-76, -70)), (34, 8, 14), m(1.4, 1.5), (0, 1, 0)), ('pescoco_sulco', (0, -106, m(-78, -72)), (26, 6, 14), m(-1.6, -1.6), (0, 1, 0)), ('pescoco_vertebra', (0, -160, m(-85, -78)), (9, 9, 10), m(2.4, 2.2))]  # (his jaw's side is hers with other numbers)
    return dict(P=P, T=T, B=[list(b) + ([(1, 0, 0)] if len(b) < 5 else []) for b in B], L=[], G={}, lado={})


def bola(H, nome, soma=None, **k):
    """Change (or put) a lump by name."""
    for b in H['B']:
        if b[0] == nome:
            if soma is not None: b[3] += soma
            for q, i in (('c', 1), ('r', 2), ('h', 3), ('dir', 4)):
                if q in k: b[i] = k[q]
            return
    H['B'].append([nome, k['c'], k['r'], k.get('h', soma), k.get('dir', (1, 0, 0))])


def linha(H, nome, pts, corte, rolo=0., wv=1.2, wb=6., wt=1.2, e=.35, lado=0):
    """A fold: a line drawn on the face (x, y seen from the front; or x, y, z), the depth of its groove and the height of the roll beside it (at its left; negative at its right), one number a
    point or one for all. lado: 0 the two sides, 1 only its left, -1 only its right, 2 across the middle."""
    H['L'].append(dict(nome=nome, p=pts, a=corte, b=rolo, wv=wv, wb=wb, wt=wt, e=e, lado=lado))


def soma(H, **k):
    """Lift or lower a line round a place: soma(H, nariz_z=[(where, how much, how wide)])."""
    for n, d in k.items(): H['G'].setdefault(n, []).extend(d)


# ------------------------------------------------------------------ building ------------------------------------------------------------------
class Cabeca:
    """A head ready to be asked, in mm of the master: campo(points), pousa(points), malha(step). One at a time: the library keeps the numbers of the last one made, and an older one would answer with them."""
    def __init__(s, H):
        L = lib(); s.H = H; P = np.array([H['P'].get(n, 0) for n in NOMES], F32); L.poe_par(_p(P), _l(len(P))); s.e = H['P']['escala']
        for i, n in enumerate(TABS):
            k = H['T'][n]; x = np.array(sorted(k), float); v = np.array([k[q] for q in sorted(k)], float); fn = PchipInterpolator(x, v) if n.startswith(('labio', 'borda', 'sobr', 'boca_v', 'boca_c', 'bolsa', 'prega', 'palpebra')) else CubicSpline(x, v, bc_type='natural') if len(x) > 2 else PchipInterpolator(x, v); q = np.linspace(x[0], x[-1], 1600)
            if n.startswith(('labio', 'boca', 'palpebra', 'prega', 'bolsa')) and not n.startswith('labio'): fn = Akima1DInterpolator(x, v)
            y = fn(q) + sum(a * np.exp(-((q - c) / w) ** 2) for c, a, w in H['G'].get(n, []))
            if n.startswith('labio'): w = 24; y = np.convolve(np.pad(y, w, mode='edge'), np.hanning(2 * w + 1) / np.hanning(2 * w + 1).sum(), 'valid')
            y = y.astype(F32); L.poe_tab(_l(i), _f(q[0]), _f(q[1] - q[0]), _l(len(q)), _p(y))
        s.bolas(H['B']); L.poe_linhas(_l(0)); L.poe_relevo(None, _f(0), _f(0), _f(1), _l(0), _l(0)); L.poe_manto(None, _f(0), _f(0), _f(0), _f(0), _l(0), _l(0), _l(0), None, _l(0), _l(0), _f(0), _f(0)); s.mechas([])
        if H.get('secoes'): s.talha(H['secoes'])
        s.linhas(H['L']); [L.poe_pregas(_l(g), _p(np.array(H.get('pregas', [[], []])[g], F32).reshape(-1, 8)), _l(len(H.get('pregas', [[], []])[g]))) for g in (0, 1)]

    def bolas(s, B):
        r = []
        for nome, c, raios, h, d in B:
            c = np.array(c, float); out = nrm(np.array([c[0], c[1] * .5, c[2]])) if abs(c[0]) + abs(c[2]) > 1 else np.array([0, 1., 0]); a = np.array(d, float); a = nrm(a - out * (a @ out)); b = np.cross(out, a); M = np.stack([a / raios[0], b / raios[1], out / raios[2]]); k = s.H['lado'].get(nome, 0.); meio = .5 if abs(c[0]) < 1e-6 else 1.; r.append(np.r_[c, M.ravel(), h * meio * (1 + k), h * meio * (1 - k)])
        o = [i for i, b in enumerate(B) if not b[0].startswith('pescoco_')] + [i for i, b in enumerate(B) if b[0].startswith('pescoco_')]; r = np.array(r, F32).reshape(-1, 14)[o]; lib().poe_bolas(_p(r), _l(len(r)), _l(sum(b[0].startswith('pescoco_') for b in B)))

    def talha(s, S, passo=4., voltas=5):
        """Cut the flesh to the sections wanted, as a sculptor does with his templates: S = dict(x=…, y=…, z=rows (one a height), peso=f(x, y) in 0…1). What is missing is laid on by the two sides' mean."""
        from scipy.interpolate import RectBivariateSpline; from scipy.ndimage import gaussian_filter
        x, y, Z = [np.array(S[k], float) for k in 'xyz']; quer = RectBivariateSpline(-y, x, Z, kx=3, ky=3); gx, gy = np.arange(4., 84, passo), np.arange(-116., 24, passo); X, Y = np.meshgrid(gx, gy); w = S['peso'](X, Y); ok = w > 0; xs, ys = X[ok], Y[ok]
        zq = quer.ev(-ys, xs); nz = 1 / np.sqrt(1 + quer.ev(-ys, xs, dy=1) ** 2 + quer.ev(-ys, xs, dx=1) ** 2); R = np.zeros(X.shape); W = w * 0; W[ok] = w[ok] * _degrau(.3, .6, nz); macio = lambda a: gaussian_filter(a, 1.15)  # (where the skin turns to the side a section from the front says nothing: a hair's breadth there is a wave)
        for i in range(voltas):
            q = np.ascontiguousarray(R, F32); lib().poe_relevo(_p(q), _f(gx[0]), _f(gy[0]), _f(passo), _l(len(gx)), _l(len(gy))); z = .5 * sum(s.frente(np.stack([l * xs, ys], 1))[:, 2] for l in (1, -1)); falta = np.where(z > 125, 0, np.clip(zq - z, -5, 5)); A = X * 0; A[ok] = falta * nz * W[ok]; R += macio(A)
            s.falta = float(np.sqrt((W[ok] * falta ** 2).sum() / W[ok].sum()))
        q = np.ascontiguousarray(R, F32); lib().poe_relevo(_p(q), _f(gx[0]), _f(gy[0]), _f(passo), _l(len(gx)), _l(len(gy)))

    def pousa(s, p, voltas=6, regua=.8):
        """Points (mm of the master) onto the skin along the way they are nearest; with the way out."""
        q = np.ascontiguousarray(np.asarray(p, float) * s.e, F32); n = np.zeros_like(q); lib().assenta(_p(q), _l(len(q)), _p(n), _l(voltas), _f(regua)); return q.astype(float) / s.e, n.astype(float)

    def deita(s, p, voltas=1):
        """The same for the points of the net. Between the lips, and between two locks, the walls stand nearer than the ruler is wide: it reads both at once and throws the point about (the line of the
        mouth was all teeth). What does not settle is laid again with a ruler of a quarter."""
        q, n = s.pousa(p, voltas); d = np.abs(s.campo(q)[0]); k = np.flatnonzero(d > .02); r, m = s.pousa(p[k], 3, .2); b = (np.abs(s.campo(r)[0]) < d[k]) & (np.linalg.norm(r - p[k], axis=1) < 1.2); q[k[b]], n[k[b]] = r[b], m[b]; return q, n

    def frente(s, xy, z0=130., z1=20.):
        """The first skin met coming from the front at (x, y)."""
        xy = np.asarray(xy, float); z = np.linspace(z0, z1, int((z0 - z1) / .5) + 1); q = np.stack([np.repeat(xy[:, 0], len(z)), np.repeat(xy[:, 1], len(z)), np.tile(z, len(xy))], 1); d = s.campo(q)[0].reshape(len(xy), -1); i = np.maximum(np.argmax(d < 0, 1), 1); k = np.arange(len(xy)); a, b = d[k, i - 1], d[k, i]; return np.stack([xy[:, 0], xy[:, 1], z[i - 1] - .5 * np.clip(a / np.maximum(a - b, 1e-6), 0, 1)], 1)

    def campo(s, p):
        q = np.ascontiguousarray(np.asarray(p, float) * s.e, F32); d = np.zeros(len(q), F32); m = np.zeros(len(q), np.int32); lib().campo(_p(q), _l(len(q)), _p(d), _p(m)); return d / s.e, m

    def linhas(s, L):
        prontas = []
        for l in L:
            p = np.array(l['p'], float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; k = min(28, max(6, int(t[-1] / 2.2) + 2)); q = np.linspace(0, t[-1], k); at = lambda v: np.interp(q, t, np.broadcast_to(np.asarray(v, float), t.shape)) if np.ndim(v) else np.full(k, float(v)) * np.sin(np.pi * np.clip(np.linspace(.0, 1., k), 0, 1)) ** .6
            c = (CubicSpline(t, p) if len(t) > 2 else (lambda z: np.stack([np.interp(z, t, p[:, i]) for i in range(p.shape[1])], 1)))(q)
            if c.shape[1] == 2: c = s.frente(c)
            c, n = s.pousa(c, 3)
            for i in range(9): c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4 if i < 3 else c[1:-1]; n[1:-1] = (n[:-2] + 2 * n[1:-1] + n[2:]) / 4
            prontas.append((c, n, at(l['a']), at(l['b']), l))
        lib().poe_linhas(_l(len(prontas)))
        for i, (c, n, a, b, l) in enumerate(prontas): c, n, a, b = [np.ascontiguousarray(v, F32) for v in (c, n, a, b)]; lib().poe_linha(_l(i), _l(len(c)), _p(c), _p(n), _p(a), _p(b), _f(l['wv']), _f(l['wb']), _f(l['wt']), _f(l['e']), _l(l['lado']))

    def mechas(s, ms, folga=9.):
        """Locks: each a dict p (n, 3), n (n, 3), r, h (n) half width and thickness, sulcos, fundo, fase, k."""
        S, M = [], []
        for i, m in enumerate(ms):
            p, n, r, h = [np.asarray(m[k], float) for k in 'pnrh']; k = len(p); t = np.linspace(0, 1, k)
            for _ in range(3): p, n = p.copy(), n.copy(); p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4; n[1:-1] = (n[:-2] + 2 * n[1:-1] + n[2:]) / 4
            u = nrm(np.gradient(p, axis=0)); S.append(np.concatenate([p[:-1], p[1:], n[:-1], n[1:], u[:-1], u[1:], r[:-1, None], r[1:, None], h[:-1, None], h[1:, None], t[:-1, None], t[1:, None], np.full((k - 1, 1), i)], 1)); M.append([m.get('sulcos', 0), m.get('fundo', .5), m.get('fase', 0), m.get('k', .8), m.get('cai', 0)])
        S = np.ascontiguousarray(np.concatenate(S) if S else np.zeros((0, 25)), F32); M = np.ascontiguousarray(np.array(M).reshape(-1, 5), F32); lib().poe_mechas(_p(S), _l(len(S)), _p(M), _l(len(M)), _f(folga))

    def malha(s, passo=.8, baixo=-318, largo=222, tras=1.5, fino=.62, olho=.42, voltas=6, caixa=None):
        """The skin as a mesh in the game's frame: v (metres), f (quads), n, m (what each point is)."""
        def eixo(trechos):
            r = [trechos[0][0]]
            for a, b, h in trechos: k = max(1, int(round((b - a) / h))); r += list(np.linspace(a, b, k + 1)[1:])
            return np.ascontiguousarray(r, F32)
        g = passo; X = eixo([(-largo, -96, 3.2 * g), (-96, -54, g), (-54, -39, fino * g), (-39, -25, olho * g), (-25, -9, .5 * g), (-9, 9, .5 * g), (9, 25, .5 * g), (25, 39, olho * g), (39, 54, fino * g), (54, 96, g), (96, largo, 3.2 * g)]); Y = eixo([(baixo, -215, 2 * g), (-215, -122, 1.5 * g), (-122, -88, g), (-88, -78, .75 * g), (-78, -76, .45 * g), (-76, -62, .28 * g), (-62, -61, .45 * g), (-61, -46, .7 * g), (-46, -28, .6 * g), (-28, -15, .9 * g), (-15, -8, fino * g), (-8, 9, olho * g), (9, 30, fino * g), (30, 62, g), (62, 135, tras * g)]); Z = eixo([(-150, 20, tras * g), (20, 45, 1.2 * g), (45, 57, g), (57, 90, .75 * g), (90, 128, g)])
        if caixa: X, Y, Z = [np.ascontiguousarray(A[(A >= a) & (A <= b)]) for A, (a, b) in zip((X, Y, Z), caixa)]  # (only a piece, to look at it close)
        nf = _l(0); nv = lib().malha(_p(X), _l(len(X)), _p(Y), _l(len(Y)), _p(Z), _l(len(Z)), ctypes.byref(nf)); v = np.zeros((nv, 3), F32); n = np.zeros((nv, 3), F32); m = np.zeros(nv, np.int32); f = np.zeros((nf.value, 4), np.int32); lib().toma(_p(v), _p(n), _p(m), _p(f), _f(1.2 * g), _l(voltas))
        return dict(v=v / 1000. + np.array([0, OLHOS_Y, 0]), f=f, n=n, m=m)


def familia(H, k=1.):
    """What the father and the daughter share: the nose with its bump, a deep root, the tip a little low; the broad chin that goes forward. k: how strongly."""
    P = H['P']; soma(H, nariz_z=[(-15, 3.0 * k, 10), (4, -1.6 * k, 6)], nariz_a=[(-15, .5 * k, 8)], rosto_f=[(-100, 1.4 * k, 14)]); P['ponta_y'] -= 1.0 * k; P['queixo_l'] += (3. - 5.5 * (H['P']['queixo_l'] > 20)) * k; P['queixo_z'] += 2.4 * k


def anos(H, idade):
    """What the years do: the bone thins, the fat goes down, the skin gives way and folds where the face has moved. Nothing before 25; at 62 all that is written here."""
    a = (idade - 25) / 37.; j = min(a * 3, 1) * .35 + a * .65; P, T = H['P'], H['T']; q = max(0., a - .25) / .75
    # the nose longer and its tip lower, the ear longer, the red of the lips thinner under a longer lip
    P['ponta_y'] -= 3.4 * a; P['nariz_sub_y'] -= 2.6 * a; P['asa_y'] -= 2.4 * a; P['asa_a'] += .5 * a; P['asa_x'] += .5 * a; P['boca_y'] -= 5.1 * a; P['orelha_t'] += .09 * a; P['orelha_lobulo'] += 3.5 * a; P['orelha_y'] -= 1.5 * a
    T['boca_cima'] = {x: v * (1 - .43 * a) for x, v in T['boca_cima'].items()}; T['boca_baixo'] = {x: v for x, v in T['boca_baixo'].items()}; T['boca_vc'] = {x: v * (1 - .32 * a) for x, v in T['boca_vc'].items()}; T['boca_vb'] = {x: v * (1 - .24 * a) for x, v in T['boca_vb'].items()}
    # the brow down over the lid, the lid heavier toward the ear, the opening smaller, the eye deeper
    P['arcada_y'] -= 3.6 * a; P['olho_z'] -= .8 * a; P['olho_inclina'] -= 1.7 * a; P['prega_some'] += 3 * a; P['prega_corte'] += .3 * a; T['palpebra_c'] = {x: v * (1 - .10 * a) - (.7 * a if 6 < x < 14 else 0) for x, v in T['palpebra_c'].items()}; T['palpebra_b'] = {x: v * (1 - .04 * a) for x, v in T['palpebra_b'].items()}
    soma(H, prega_y=[(4, -2.6 * a, 14), (15, -3.4 * a, 9)], prega_v=[(6, 2.1 * a, 14)], bolsa_v=[(-3, 2.6 * q, 11)], bolsa_c=[(-7, .65 * q, 9)], prega_c=[(12, -.55 * a, 8)]); P['bolsa_torta'] += .5 * q
    bola(H, 'tempora', -4.2 * a); bola(H, 'sob_maca', -1.4 * a); bola(H, 'maca_frente', -1.8 * a); bola(H, 'infraorbital', -1.2 * a); bola(H, 'testa_alta', -1.0 * a); bola(H, 'sob_labio', -.2 * a, c=(0, -84 - 5 * a, 94)); [bola(H, n, c=tuple(np.array(next(b for b in H['B'] if b[0] == n)[1]) + [0, -6 * a, 0])) for n in ('canto_boca', 'modiolo')]; [bola(H, n, c=tuple(np.array(next(b for b in H['B'] if b[0] == n)[1]) + [0, -2.5 * a, 0])) for n in ('covinha_philtro', 'philtro_borda')]
    # the jowl, the notch before it, the soft under the chin that opens its angle, the loose skin of the neck
    bola(H, 'papo_lado', c=(45, -98.5, 45), r=(19, 11, 13), h=4.6 * q, dir=(.25, .45, -1)); H['lado']['papo_lado'] = .22; bola(H, 'antes_papo', c=(28, -111, 70), r=(10, 7, 11), h=-1.5 * q); bola(H, 'mento_lado', -2.2 * q); bola(H, 'labio_lado', c=(25.5, -58, 85), r=(13, 6, 10), h=-1.3 * q, dir=(.55, -1, 0)); bola(H, 'cai_maca', c=(42, -58, 72), r=(10, 17, 13), h=2.6 * q, dir=(-.35, 1, 0)); papo = next(b for b in H['B'] if b[0] == 'sob_queixo_mole'); bola(H, 'sob_queixo_mole', 11. * q, c=tuple(np.array(papo[1]) + np.array([0, 1., -8]) * q)); P['mandibula_quina'] += 9 * q
    soma(H, tronco_f=[(-124, 3.5 * a, 15)])
    if q <= 0: return
    # the folds: from the nose to past the mouth, from the corners down
    # (flesh that hangs over a furrow: the furrow is deepest in its upper third, bows out and dies a finger past the corner; the flesh over it is fullest at the middle and thin at both ends; no side like the other)
    linha(H, 'nariz_boca', [(18.2, -35), (24, -41), (30.8, -50), (35, -59), (37.2, -68), (38.4, -77), (39.4, -85)], [.6 * q, 1.7 * q, 1.7 * q, 1.2 * q, .7 * q, .25 * q, 0], [.2 * q, 1.2 * q, 2.2 * q, 2.5 * q, 1.5 * q, .5 * q, 0], wv=2.4, wb=14, wt=5.5, e=2.4, lado=-1)
    linha(H, 'nariz_boca_e', [(18.2, -35), (24.2, -41.5), (30.6, -51), (34.2, -60), (35.8, -69), (36.4, -77)], [.5 * q, 1.2 * q, 1.0 * q, .6 * q, .3 * q, 0], [.2 * q, 1.0 * q, 1.7 * q, 1.7 * q, .8 * q, 0], wv=2.6, wb=14, wt=5.5, e=2.6, lado=1)
    linha(H, 'marionete', [(33.5, -80), (35, -87), (34.6, -95)], [0, .6 * q, 0], [0, -.5 * q, 0], wv=1.8, wb=6, wt=2.4, e=1.6, lado=-1); bola(H, 'poco', c=(40, -79, 70), r=(15, 13, 15), h=2.6 * q)


def rugas_dele(H, q=1.):
    """The lines of one life, broken and unequal: the brow raised more on one side, the eyes that laughed into the sun."""
    L = lambda n, p, a, lado, b=0., wv=1.5, wb=4.5: linha(H, n, p, a, b, wv=wv, wb=wb, wt=1.6, e=.55, lado=lado)
    def rolo(n, p, a, b, wb=5.):  # the brow raised for forty years: flesh first — a soft roll on each side —, and the groove only where the two rolls meet
        linha(H, n, p, [v * q for v in a], [v * q for v in b], wv=1.5, wb=wb, wt=2.4, e=1.3, lado=2); linha(H, n + '_b', p, 0, [-.75 * v * q for v in b], wv=1.5, wb=wb * .9, wt=2.4, e=1.3, lado=2)
    # (never two pairs of wings: below one long line on the brow he lifts and a short one, higher, on the other; over them one long line thrown to a side)
    rolo('testa1', [(-46, 27), (-37, 32.5), (-26, 34.5), (-14, 33), (-3, 33.5)], [0, .6, 1.0, .9, 0], [0, 1.0, 1.5, 1.2, 0], 5.6); rolo('testa1b', [(13, 40), (23, 43), (33, 42.5), (42, 37)], [0, .9, .8, 0], [0, 1.3, 1.2, 0], 5.6)
    rolo('testa2', [(-22, 47.5), (-11, 47), (0, 49.5), (12, 53), (25, 54.5), (36, 52)], [0, .5, .9, .8, .5, 0], [0, .9, 1.3, 1.2, .8, 0], 5.6); rolo('testa2b', [(-41, 41.5), (-33, 45.5), (-26, 46.5)], [0, .5, 0], [0, .8, 0]); rolo('testa3', [(-14, 60), (-4, 62), (7, 63.5)], [0, .4, 0], [0, .7, 0])
    linha(H, 'cenho', [(-10.5, 26.5), (-9.2, 20), (-7.0, 14.5)], [0, 1.4 * q, .2 * q], [0, -1.1 * q, -.6 * q], wv=1.7, wb=4.2, wt=2, e=1.0, lado=2); linha(H, 'cenho2', [(9, 21), (7.8, 16.5), (7, 12)], [0, .9 * q, 0], [0, .9 * q, 0], wv=1.6, wb=4.2, wt=2, e=1.0, lado=2); L('raiz1', [(-9, 3.5), (-1, 5.2), (6, 3.6)], [0, .45 * q, 0], 2, .2, 1.4)
    for i, (p, a) in enumerate((([(51, 4.0), (55, 6.2), (59, 10.5)], .75), ([(52, -.8), (58, -1.8), (65, -5)], .85), ([(50.5, -5), (55, -9), (58.5, -14.5)], .65))): L('pe%d' % i, p, [.3 * q] + [a * q] * (len(p) - 2) + [0], 0, .35, 1.2, 3.2)
    L('bolsa_fora', [(17.5, -11), (22, -18), (30, -23.5), (40, -25)], [.2 * q, .8 * q, .5 * q, 0], 0, .3, 2.6, 6)
    [L('labio_%d' % i, [(x, y), (x * 1.06, y - 4), (x * 1.13, y - 8)], [0, f * q, .5 * f * q], 2, 0, 1.0, 2) for i, (x, y, f) in enumerate(((-9, -58, .26), (-15.5, -59.5, .3), (12.5, -58, .3), (19, -61, .22)))]
    L('mento', [(-15, -87.5), (0, -86), (14, -88)], [0, .7 * q, 0], 2, 0, 1.6, 4)
    linha(H, 'colar1', [(-46, -118, 20), (-27, -127, 34), (-6, -131, 44), (14, -129, 42)], [0, .7 * q, .6 * q, 0], .5, wv=2.4, wb=7, wt=2.4, e=1.6, lado=2); linha(H, 'colar2', [(4, -147, 36), (22, -143, 30), (42, -133, 16)], [0, .6 * q, 0], .4, wv=2.4, wb=7, wt=2.4, e=1.6, lado=2)
    linha(H, 'corda', [(8.5, -117, 46), (10, -133, 41), (14, -150, 31), (19, -163, 24)], [-1.0 * q, -3.6 * q, -3.0 * q, 0], 0, wv=2.5, e=2.2, lado=2); linha(H, 'corda2', [(-9, -119, 46), (-12, -134, 40), (-17, -148, 30)], [-.9 * q, -2.9 * q, 0], 0, wv=2.5, e=2.2, lado=2)


def cordoes(H, alto):
    """The two cords of the neck, from the bone behind the ear to the pit, and the quiet hollow before each: only the edge of the muscle — its body is in the form (ecm_x, ecm_z, ecm_r)."""
    sobe = H['P']['ombros_sobem']
    for l in (1, -1):
        linha(H, 'ecm%d' % l, [(58 * l, -44, -16), (53 * l, -72, 2), (45 * l, -102, 16), (33 * l, -131, 25), (19 * l, -157 + sobe * .8, 24), (11 * l, -174 + sobe, 23)], [-.2 * alto, -.8 * alto, -.95 * alto, -alto, -alto, -.3 * alto], 0, wv=3.4, e=5.5, lado=2)
        linha(H, 'frente_ecm%d' % l, [(37 * l, -102, 30), (25 * l, -128, 36), (14 * l, -152, 32)], [.2 * alto, .5 * alto, 0], 0, wv=4, e=5, lado=2)


def sulcos_asa(H, k=1.):
    """The groove over the wing of the nose and behind it, that dies in the cheek."""
    y = H['P']['asa_y'] + 37.; x = H['P']['asa_x'] - 11.
    linha(H, 'asa', [(10.5 + x, -29.5 + y, 103), (14 + x, -30.0 + y, 99), (17.4 + x, -33.2 + y, 94), (18.8 + x, -38 + y, 90), (18.2 + x, -42.5 + y, 88), (16.2 + x, -46.0 + y, 88)], [0, .15 * k, .45 * k, .9 * k, 1.1 * k, 0], 0, wv=1.7, e=1.6)


def dobras(lista, ate=420):
    """The table of the folds, from the list (where it stands out most, how much, how long it swells above, how short it falls below)."""
    x = np.arange(-20., ate, 1.5); y = 0 * x
    for c, h, sobe, cai in lista: u = np.where(x < c, (c - x) / sobe, (x - c) / cai); y = np.maximum(y, h * np.where(x < c, np.exp(-u ** 2 * 1.1), np.exp(-u ** 1.6)))
    return dict(zip(x.tolist(), y.tolist()))


def vales(H, fundo, largo):
    """Between the ball of the tip and each wing, a slanting valley: what makes of one bar three forms."""
    y = H['P']['asa_y'] + 37.; x = H['P']['ponta_d'] + H['P']['ponta_dr'] - 8.
    linha(H, 'vale_ponta', [(5.4 + x, -29.5 + y), (7.6 + x, -33 + y), (9.2 + x, -37 + y), (9.8 + x, -40.5 + y)], [0, fundo, fundo, .4 * fundo], 0, wv=largo, e=1.2)


def nariz_dela(H):
    """Her nose was one bar from wing to wing, with one shine along it, as a doll's is. Three forms: the ball, narrower and a little before the wings, with the two domes of its cartilage and hardly a valley
    between them; and each wing, short, whose crease is deep only by the cheek — toward the ball the side of the nose runs down into it."""
    P = H['P']; P.update(ponte=.80, ponte_sobe=1.0); P['ponta_z'] += .8; P['ponta_l'] -= .6; P['ponta_dr'] -= .45
    y = P['asa_y'] + 37.; x = P['ponta_d'] + P['ponta_dr'] - 8.; linha(H, 'vale_ponta', [(5.8 + x, -31. + y), (7.3 + x, -33.4 + y), (9.1 + x, -36.8 + y), (9.8 + x, -40.5 + y)], [0, .75, .88, .36], 0, wv=2.3, e=1.6)   # (it begins below the ridge: higher, it left a dent over the ball)
    linha(H, 'asa_alta', [(4.6, -28.4), (8.6, -29.4), (11.4, -30.4), (14.6, -32.)], [0, -.75, -.55, 0], 0, wv=3.8, e=3.)
    linha(H, 'domos', [(2.6, -33.0), (3.0, -35.8), (2.7, -38.8)], [0, -.65, 0], 0, wv=1.7, e=1.8); linha(H, 'vale_meio', [(0, -32.), (0, -35.8), (0, -39.4)], [0, .4, 0], 0, wv=1.4, e=1.8, lado=2)


def sorriso(H, k):
    """The beginning of a smile, that is felt and not drawn: the corners a little up and in their hollow, the cheek and the lower lid with them."""
    soma(H, boca_meio=[(1.0, 1.0 * k, .32)], boca_cima=[(1.0, 1.0 * k, .3)], boca_baixo=[(1.0, 1.0 * k, .3)], palpebra_b=[(3, .45 * k, 9)]); bola(H, 'maca_frente', 1.0 * k); bola(H, 'canto_boca', -.45 * k); bola(H, 'modiolo', .35 * k); H['P']['boca_l'] += .5 * k


def _degrau(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# her cheek, cut by its sections: how far forward the skin is at each height (rows) and each distance from the middle (columns), mm of the master. It never lies flat to the light: from the nose
# it rounds back all the way, fullest under the outer half of the eye (the bone), leaner over the corner of the jaw. The cheek has two faces that turn on a line from the outer corner of the eye to the
# corner of the mouth, and a light hollow under the bone
FACE_DELA = dict(x=[16, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56], y=[-8, -14, -20, -26, -32, -38, -44, -50, -56, -62, -68, -74, -80, -86], z=[
    [85.1, 83.9, 83.1, 82.4, 81.5, 80.7, 79.4, 77.4, 74.5, 71.1, 67.5], [87.2, 86.4, 85.8, 85.1, 84.3, 83.3, 81.9, 79.9, 77.1, 73.7, 69.5], [88.5, 87.8, 87.0, 86.2, 85.3, 84.3, 83.0, 81.0, 78.1, 74.6, 69.8],
    [89.2, 88.6, 87.8, 87.0, 85.9, 84.7, 83.0, 80.6, 77.5, 73.2, 67.5], [89.8, 89.0, 88.1, 87.1, 85.7, 84.0, 81.6, 78.5, 74.7, 69.7, 62.0], [90.4, 89.5, 88.4, 86.9, 85.1, 82.7, 79.4, 75.6, 70.9, 64.8, 54.4],
    [91.0, 90.0, 88.7, 87.0, 84.7, 81.4, 77.3, 72.5, 66.8, 59.0, 46.8], [92.2, 90.8, 89.1, 86.9, 84.1, 80.2, 75.5, 69.9, 62.9, 53.2, 39.2], [93.3, 91.4, 89.2, 86.5, 83.0, 78.6, 73.4, 66.8, 58.4, 46.7, 30.5],
    [93.4, 91.3, 88.6, 85.3, 81.2, 76.3, 70.5, 63.2, 53.6, 40.2, 22.5], [92.0, 90.1, 87.3, 83.5, 78.7, 73.2, 66.5, 58.2, 47.5, 32.6, 13.5], [90.2, 88.0, 84.8, 80.7, 75.5, 69.3, 61.6, 51.8, 38.8, 23.0, 5.0],
    [87.6, 85.0, 81.4, 76.9, 71.3, 64.3, 55.6, 44.0, 28.0, 11.0, 0], [84.4, 81.6, 77.6, 72.6, 66.2, 58.2, 48.0, 34.5, 18.0, 2.0, 0]],
    peso=lambda x, y: _degrau(13, 19, x) * _degrau(60, 52, x) * _degrau(-4, -11, y) * _degrau(-90, -80, y) * (1 - _degrau(-24, -29, y) * _degrau(-47, -42, y) * _degrau(23, 18, x)) * (1 - _degrau(-54, -60, y) * _degrau(-82, -77, y) * _degrau(36, 27, x)) * (1 - _degrau(-74, -82, y) * _degrau(30, 20, x)) * _degrau(-96, -82, y - np.maximum(x - 34, 0) * .9))


def linha_de(H, nome, **k):
    """Change a fold by name."""
    for l in H['L']:
        if l['nome'] == nome: l.update(k)


def rosto_dela(H):
    """What the eyes that read her asked for: at the height of the mouth a face narrower than its bones, the corner of the jaw higher and soft, a small round chin that carries its lowest point under its front, no
    rim to its pad; a neck finer than the jaw, that opens slowly into shoulders a finger lower. At rest she is kind: the inner ends of the brows a millimetre and a half up, the corners of the mouth up and
    tucked in, the lids a little more open, the lower one a soft curve with its lowest place in the outer third."""
    P, T = H['P'], H['T']; T['rosto_l'] = {-150: 32, -118: 35, -98: 39, -80: 46.4, -65: 52, -45: 58.2, -25: 61.2, -10: 63.5, 10: 64.5, 30: 64, 60: 60, 90: 50}
    T['mandibula'] = {-40: -57, -10: -62.6, 8: -72.4, 25: -83.2, 45: -93.2, 65: -101.4, 80: -105.8, 95: -107, 120: -112}; P.update(mandibula_quina=20, queixo_l=11.8, ombros_sobem=6, ponta_k=11, asa_k=6.5, columela=1.9)
    for n, h in dict(mento_lado=.5, mento_canto=.35, mento_cova=0, meio_do_osso=1., angulo=.8, masseter=1., sob_maca=-.6, tempora=1.6, modiolo=0).items(): bola(H, n, h=h)
    bola(H, 'sob_queixo_mole', c=(0, -113, 46), r=(26, 17, 21), h=10.); bola(H, 'sob_labio', c=(0, -84, 95), r=(11, 5.5, 11), h=-1.5); bola(H, 'canto_boca', r=(11, 11, 14), h=-1.7); bola(H, 'canto_osso', r=(14, 22, 18), h=1.3)   # (the bone by the eye without a rim: a low light found it, round as a coin)
    T['tronco_l'].update({-188: 121, -177: 97, -167: 79.5, -157: 67.4, -146: 59.6, -132: 54, -118: 51.2, -103: 50, -88: 50.1, -70: 50.8}); T['ecm_x'].update({-46: 46.5, -60: 46.6, -75: 44.6, -90: 40.8, -105: 36.4}); T['ecm_r'].update({-46: 5.5, -60: 7, -90: 7.4})
    # (the lips: a third as high as they are wide, the upper two thirds of the lower)
    T['boca_cima'] = {0: 6.0, .11: 6.35, .22: 7.0, .33: 6.7, .5: 5.3, .75: 2.7, .95: .5, 1.05: 0, 1.5: 0}; T['boca_baixo'] = {0: -11.0, .25: -10.8, .5: -9.0, .75: -5.3, .95: -1.3, 1.05: -.8, 1.5: -.8}; canto = [(1., .75, .3)]; soma(H, boca_meio=canto, boca_cima=canto, boca_baixo=canto)
    T['sobr_y'] = {4: 15.9, 11: 17.7, 18: 19.7, 28: 22.1, 38: 23.2, 46.5: 21.4, 53: 17.2, 62: 10}; T['palpebra_c'].update({-9: 2.75, -3: 4.65, 2: 4.65, 8: 3.35}); T['palpebra_b'].update({-12: -2.6, -6: -4.5, 0: -6.4, 5: -7.2, 10: -5.4, 13: -2.7})
    linha_de(H, 'vale_ponta', a=[0, .35, .42, .2], wv=3.2, e=2.2); linha_de(H, 'domos', a=[0, -.3, 0]); linha_de(H, 'vale_meio', a=[0, .15, 0]); return H   # (the ball and the wings one form)


def rosto_dele(H):
    """Tired, kind, a little amused: the upper lip almost a line, the lower a third thinner, the corners not down, the lower lids at rest; the root of the nose narrow on the bone, with two planes."""
    P, T = H['P'], H['T']; T['boca_cima'] = {x: .62 * v for x, v in T['boca_cima'].items()}; T['boca_baixo'] = {x: .74 * v for x, v in T['boca_baixo'].items()}; T['boca_vb'] = {x: .85 * v for x, v in T['boca_vb'].items()}
    canto = [(1., .9, .3)]; soma(H, boca_meio=canto, boca_cima=canto, boca_baixo=canto, palpebra_b=[(3, -.5, 9)]); linha_de(H, 'marionete', a=[0, .3, 0], b=[0, -.25, 0])
    T['nariz_a'].update({-12: 4.4, -3: 4.2, 4: 4.2}); P['nariz_quina'] = 3.8; bola(H, 'raiz_lado', h=-1.3)
    # (the cords of the throat stand clear of the apple, and the rings of the neck pass under it)
    linha_de(H, 'corda', p=[(13, -117, 44), (16, -133, 38), (19, -150, 30), (22, -163, 24)], a=[-.8, -2.3, -1.9, 0], wv=3.2, e=3); linha_de(H, 'corda2', p=[(-14, -119, 44), (-18, -134, 37), (-22, -148, 28)], a=[-.7, -1.9, 0], wv=3.2, e=3)
    linha_de(H, 'colar1', p=[(-46, -122, 20), (-27, -136, 33), (-6, -144, 38), (14, -141, 37)], a=[0, .5, .35, 0], e=2.4); linha_de(H, 'colar2', p=[(4, -157, 33), (22, -151, 28), (42, -138, 15)], a=[0, .45, 0], e=2.4); return H


def pessoa(nome):
    if nome == 'um':
        H = mestra(0.); familia(H, 1.); anos(H, 62); rugas_dele(H); sorriso(H, 1.4); cordoes(H, 1.1); sulcos_asa(H, .7); vales(H, 1.0, 1.9); soma(H, labio_cima=[(.22, .9, .16)]); bola(H, 'bossa', c=(4.5, -14, 104), r=(4, 8, 7), h=.6); H['lado']['bossa'] = 1.; H['P'].update(giro=-.165, tomba=.045, prega_x=6, prega_ladeira=9, quebra=11, quebra_x=44)
        H['P']['casaco_h'] = 3.0; H['T']['borda'] = BORDA_DELE; H['P'].update(toga_h=4.5, toga_barriga=30, toga_x=100, toga_y=-160); H['pregas'] = [
            [(28, 8, 2.8, -1.5, .3, 5, 0, 0), (46, 15, 6.5, -1.5, 1.5, 0, 0, 0), (66, 7, 2.6, -.75, .5, 8, 0, 0), (84, 11, 5, -1.5, 1.5, -4, 0, 0), (84, 8, 3.4, -.5, 1.5, -4, 15, -.5), (116, 18, 8, -1.5, 1.5, 3, 0, 0), (143, 8, 3, -.9, .1, -8, 0, 0), (166, 14, 6, -1.5, 1.5, 0, 0, 0), (205, 17, 5, -1.5, 1.5, 0, 0, 0)],
            [(20, 13, 6.5, -1, 2, 0, 0, 0), (38, 7, 2.6, .12, .95, 5, 0, 0), (55, 18, 8.5, -1, 2, -4, 0, 0), (55, 9, 4.2, .28, 2, -4, 17, .28), (88, 8, 3, .02, .62, 4, 0, 0), (104, 13, 6, -1, 2, 0, 0, 0), (130, 19, 8, -1, 2, 3, 0, 0), (152, 8, 2.8, .3, .9, -6, 0, 0), (176, 14, 5.5, -1, 2, 0, 0, 0), (212, 20, 7, -1, 2, 0, 0, 0), (250, 12, 4, -1, 2, 0, 0, 0), (290, 20, 5, -1, 2, 0, 0, 0)]]; H['T']['prega_costas'] = dobras([(48, 6, 14, 8), (88, 8, 20, 9), (140, 7, 22, 11), (200, 5, 24, 12)]); return rosto_dele(H)
    H = mestra(1.); familia(H, .56); anos(H, 30); sorriso(H, 1.5); cordoes(H, .8); sulcos_asa(H, .55); nariz_dela(H); H['secoes'] = FACE_DELA; H['P'].update(giro=.18, tomba=-.05, prega_x=-24, prega_ladeira=-13, quebra=-5, quebra_x=-40, prega_xs=112, prega_vv=.75)
    H['pregas'] = [
        [(38, 7, 2.2, -.8, .35, 5, 0, 0), (52, 11, 4.4, -1.5, 1.5, 0, 0, 0), (69, 6, 2.2, .0, 1.4, -7, 0, 0), (84, 18, 7, -1.5, 1.5, 3, 0, 0), (84, 8, 3.2, .1, 1.5, 3, 15, .1), (112, 7, 2.4, -1.2, .15, 6, 0, 0), (128, 12, 5, -1.5, 1.5, -4, 0, 0), (156, 18, 7, -1.5, 1.5, 0, 0, 0), (178, 7, 2.6, -.5, .8, 8, 0, 0), (196, 12, 4.5, -1.5, 1.5, 0, 0, 0), (232, 18, 5, -1.5, 1.5, 0, 0, 0)], []]; H['T']['prega_costas'] = dobras([(40, 5, 13, 8), (74, 7, 18, 9), (120, 6, 22, 11), (176, 5, 24, 12)]); return rosto_dela(H)


# ------------------------------------------------------------------ the hair: masses, then locks, then strands ------------------------------------------------------------------
class SemOrelha:
    """The head without its ears and its hair, to lay the hair on the skull and not on them."""
    def __init__(s, C): s.C = C
    def __enter__(s): s.poe(orelha_x=300., calvo=1.)
    def __exit__(s, *a): s.poe()
    def poe(s, **k): P = dict(s.C.H['P'], **k); q = np.array([P.get(n, 0) for n in NOMES], F32); lib().poe_par(_p(q), _l(len(q)))


def anda(C, p, rumo, compr, k=10):
    """Walk on the skin from the points p, each its own length: rumo(p, n, t) says the way. Returns the points and the normals, (k, len(p), 3)."""
    q, n = C.pousa(p, 5); Q, N = [q], [n]; h = np.asarray(compr)[:, None] / (k - 1)
    for i in range(1, k): d = rumo(q, n, i / (k - 1)); d = nrm(d - n * (d * n).sum(1, keepdims=True)); q, n = C.pousa(q + d * h, 2); Q.append(q); N.append(n)
    return np.array(Q), np.array(N)


def ruido(p, s, seed=0):
    """A slow noise in space, -1 … 1: what makes neighbouring locks lean together."""
    r = np.random.default_rng(seed); K = nrm(r.normal(size=(7, 3))) * r.uniform(.6, 1.5, (7, 1)) / s; f = r.uniform(0, 6.28, 7); return np.sin(p @ K.T * 6.28 + f).mean(1) * 1.9


def linha_do_cabelo(p, pts):
    """How far above the line where the hair begins: the line's height by the angle round the head (0 before, 180 behind)."""
    f = np.degrees(np.arctan2(np.abs(p[:, 0]), p[:, 2] + 10)); x = sorted(pts); return p[:, 1] - PchipInterpolator(x, [pts[q] for q in x])(f)


BORDA_DELE = {0: 77, 9: 80, 20: 90, 33: 89, 46: 74, 57: 47, 64: 25, 70: 12, 76: 10, 83: 17, 93: 19, 108: 16, 122: -14, 138: -42, 160: -60, 180: -63}  # round the head (degrees from the front): how low his hair comes (mm)


def curto(C, seed=3):
    """His: short and thinning. The mass is the coat of cabeca.c (casaco), born from nothing at the hairline; IN it lie two beds of comma locks, each a shingle — its root drowned under the one before,
    its back fullest near the end, its point sinking again —, that turn round one whorl, fall at the nape and come forward at the temples. The hairline is their own points, dying on the skin."""
    r = np.random.default_rng(seed); redemoinho = np.array([-9., 104, -58]); ms = []; H = C.H['P']; f = np.linspace(0, 180, 721); by = PchipInterpolator(sorted(BORDA_DELE), [BORDA_DELE[q] for q in sorted(BORDA_DELE)])(f); inc = np.sqrt(1 + (np.gradient(by, f) / 1.47) ** 2)
    def longe(p): a = np.degrees(np.arctan2(np.abs(p[..., 0]), p[..., 2] + 10)); return (p[..., 1] - np.interp(a, f, by)) / np.interp(a, f, inc)
    def manta(q, y): s = np.clip((y - 80) / 24, 0, 1); alto = 1 - .35 * s * s * (3 - 2 * s); t = np.maximum(q, 0) / H['casaco_n']; return H['casaco_h'] * alto * (1 - np.exp(-t ** 1.5))
    def semeia(n): D = nrm(np.array([[math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)] for y, a in ((1 - 1.75 * (i + .5) / n, 2.399963 * i) for i in range(n))])); return D * np.array([84, 96, 106]) + np.array([0, 26, -8])
    def rumo_de(curva, atras):
        def rumo(q, n_, t):
            d = nrm(q - redemoinho); lado = np.clip((78 - q[:, 1]) / 50, 0, 1) * np.clip((q[:, 2] + 45) / 50, 0, 1); d = d + np.stack([0 * lado, -.35 * lado, .75 * lado], 1) + np.array([0, -.9, 0]) * atras[:, None] * .8; franja = np.clip((q[:, 2] - 45) / 25, 0, 1); d = d + np.stack([.45 * franja, 0 * franja, 0 * franja], 1); d = nrm(d - n_ * (d * n_).sum(1, keepdims=True)); w = np.cross(n_, d); a = curva * (.05 + 1.25 * t ** 1.6); return d * np.cos(a)[:, None] + w * np.sin(a)[:, None]
        return rumo
    def deita(Q, N, larg, alt, sulcos, fundo=.55, raso=.12, sobe=0., k_=1.):  # lay locks: Q, N (k, m, 3), the greatest half width and thickness of each
        k = len(Q); t = np.linspace(0, 1, k); q = longe(Q); base = manta(q, Q[..., 1]); fr = np.clip((q + 9) / 16, .22, 1); some = np.interp(t, [0, .22, .5, .78, .93, 1], [-1.05, -.6, -.3, -.12, -.35, -1.])[:, None] + sobe * np.sin(np.pi * t)[:, None] ** .7
        for i in range(Q.shape[1]):
            meio = Q[k // 3:, i]
            if ((((meio[:, 2] + 9) / 16) ** 2 + ((meio[:, 1] + 14) / 32) ** 2 < 1) & (np.abs(meio[:, 0]) > 55)).any(): continue  # (none runs into the ear)
            h = alt[i] * fr[:, i] * np.interp(t, [0, .3, .7, .9, 1], [.55, .85, 1, .7, .16]); L = larg[i] * (.55 + .45 * fr[:, i]) * np.interp(t, [0, .25, .55, .82, .95, 1], [.55, .92, 1, .66, .30, .08])
            ms.append(dict(p=Q[:, i] + N[:, i] * (base[:, i] + some[:, 0] * h - raso)[:, None], n=N[:, i], r=L, h=h, sulcos=sulcos, fundo=fundo * (.5 + .5 * fr[:, i].mean()), fase=r.random(), k=k_, cai=6.))
    with SemOrelha(C):
        for camada, n, comp, larg_, alt_, passo in ((1, 760, 25, 5.6, 1.5, 12), (2, 400, 31, 6.8, 2.1, 14)):
            p = semeia(n); p, nn = C.pousa(p + r.normal(0, 3., p.shape), 8); h = longe(p) + ruido(p, 26, 5) * 2.5; p, h = p[h > (2, 7)[camada - 1]], h[h > (2, 7)[camada - 1]]
            m = len(p); curva = ruido(p, 34, 11 + camada) * (1.0, 1.25)[camada - 1] + r.normal(0, .22, m); topo = np.clip((p[:, 1] - 78) / 26, 0, 1) * np.clip((p[:, 2] + 62) / 40, 0, 1); atras = np.clip((-p[:, 2] - 20) / 40, 0, 1); perto = np.clip(h / 16, 0, 1); g = np.exp(r.normal(0, .26, m)); L = comp * g * (.62 + .38 * perto) * (1 - .25 * atras * (1 - perto))
            Q, N = anda(C, p, rumo_de(curva, atras), L, passo); deita(Q, N, larg_ * np.exp(r.normal(0, .24, m)) * (.72 + .28 * perto) * g ** .4, alt_ * r.uniform(.75, 1.2, m) * (1 - .38 * topo), 2.4)
        # the hairline from the forehead to the temples: low short ones that lean out of the mass, so that it is one line, uneven
        a = np.radians(np.r_[np.linspace(13, 64, 13), -np.linspace(15, 62, 12)] + r.normal(0, 1.2, 25)); y = np.interp(np.degrees(np.abs(a)), f, by) + r.uniform(1, 7, 25); p = C.pousa(np.stack([np.sin(a) * 78, y, np.cos(a) * 85 - 10], 1), 9)[0]
        Q, N = anda(C, p, lambda q, n_, u: np.stack([-.55 * np.sign(q[:, 0]) + .15 * r.normal(size=25) * 0, 0 * u - .75 + 0 * q[:, 0], .35 + 0 * q[:, 0]], 1) + np.cross(n_, [[0, -1., 0]]) * (np.sin(np.arange(25) * 2.1) * (.9 * u - .1))[:, None], r.uniform(11, 20, 25), 12); deita(Q, N, r.uniform(2.8, 4.6, 25), r.uniform(2.0, 2.8, 25), 1.6, .4, .3, .2)
        # the few that fall over the forehead, crossing: commas, none like its neighbour
        T = np.array([(-27, 93, 23, .5, 3.4), (-17, 94, 27, -.45, 4.4), (-9, 96, 20, .75, 3.2), (0, 93, 28, .35, 4.6), (10, 95, 22, -.6, 3.4), (18, 93, 27, .7, 4.2), (27, 94, 19, .1, 3.0)]); p = C.pousa(np.stack([T[:, 0], T[:, 1], np.full(len(T), 60.)], 1), 9)[0]
        Q, N = anda(C, p, lambda q, n_, u: np.stack([.2 + T[:, 3] * (1.7 * u ** 1.4 - .15), 0 * T[:, 0] - .8, 0 * T[:, 0] + .5], 1), T[:, 2], 14); deita(Q, N, T[:, 4], np.full(len(T), 2.2), 1.7, .35, 0., .28)
        # before the ear, three short ones, down and forward
        for l in (1, -1):
            p = C.pousa(np.array([(70 * l, 28, 26.), (71 * l, 24, 20), (71 * l, 19, 27 + l)]), 9)[0]; Q, N = anda(C, p, lambda q, n_, u: np.array([[0, -1., .12 + .75 * u ** 1.5], [0, -1., .05 + .5 * u], [0, -1., .3 + .9 * u ** 2]]), np.array([30., 28, 21]), 14); deita(Q, N, np.array([5.0, 4.6, 4.]), np.array([2.4, 2.4, 2.1]), 2.4, .4, .2, .15, 1.6)
    return ms


def fita(P0, n, k):
    """A smooth line through control points, k points."""
    P0 = np.asarray(P0, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))]; return CubicSpline(t, P0)(np.linspace(0, t[-1], k))


GUIAS = [  # her strands, from the hairline to the back: the way of each from the parting to the knot
    [(.3, 57, 80), (18, 56, 79), (40, 42, 71), (60, 19, 54), (71, 3, 30), (77, -3, 5), (77, -15, -24), (65, -33, -54), (43, -45, -76), (12, -45, -90)],
    [(.3, 86, 64), (26, 81, 60), (52, 61, 47), (70, 37, 27), (79, 18, 3), (80, 7, -26), (72, -8, -56), (53, -23, -80), (31, -34, -92), (11, -39, -96)],
    [(.3, 101, 40), (28, 97, 36), (56, 80, 20), (74, 56, 2), (81, 36, -20), (79, 20, -46), (67, 3, -72), (46, -13, -92), (27, -27, -99), (9, -34, -101)],
    [(.3, 113, 8), (30, 108, 2), (59, 89, -10), (76, 63, -24), (80, 42, -44), (72, 23, -66), (56, 6, -86), (38, -8, -99), (22, -20, -104), (7, -27, -106)],
    [(.3, 114, -26), (29, 108, -32), (56, 88, -44), (71, 62, -58), (69, 40, -72), (58, 22, -87), (43, 7, -98), (28, -6, -105), (16, -16, -108), (5, -24, -108)],
    [(.3, 105, -58), (22, 99, -62), (42, 81, -72), (52, 60, -84), (48, 41, -94), (38, 24, -101), (27, 10, -106), (17, -2, -109), (9, -13, -110), (3, -22, -109)],
    [(.3, 92, -78), (13, 87, -82), (25, 73, -90), (31, 57, -97), (29, 41, -102), (23, 26, -106), (16, 12, -109), (10, 0, -110), (5, -12, -110), (2, -22, -109)],
    [(.3, 80, -88), (2, 74, -92), (3.5, 63, -97), (4.5, 51, -102), (4.5, 38, -106), (4, 25, -108), (3.5, 12, -110), (3, 0, -110), (2, -12, -110), (1, -22, -109)]]


def risco(r, x, periodo, solto=.35):
    """Strands side by side, none as wide as the next: 0 in the cut between two, 1 on the back of each. x in mm across them."""
    b = np.cumsum(periodo * r.uniform(1 - solto, 1 + solto, int(480 / periodo) + 8)) - 110; i = np.clip(np.searchsorted(b, x) - 1, 0, len(b) - 2); u = np.clip((x - b[i]) / (b[i + 1] - b[i]), 0, 1); return np.sqrt(np.maximum(1 - (2 * u - 1) ** 2, 0)), i


def penteado(C, seed=8):
    """Hers, the sheet: parted in the middle, waved over the temples to the top of the ears, drawn to the nape. Drawn on a plan (the masses, the waves, the strands) and lifted from the skull."""
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter
    r = np.random.default_rng(seed); G = np.array([fita(g, 3, 60) for g in GUIAS]); gs = np.linspace(0, 1, len(GUIAS)); liso = CubicSpline(gs, G); S0, S1 = -.16, 1.; ns, nt = 1500, 700
    # the plan's net on the skull (before the hairline it goes on a little: there the height is under the skin)
    a, b = np.linspace(S0, S1, 120), 60; P = np.where(a[:, None, None] >= 0, liso(np.maximum(a, 0)), liso(0.) + a[:, None, None] * (liso(.03) - liso(0.)) / .03); P[..., 0] = np.maximum(P[..., 0], 0)
    with SemOrelha(C):
        q, _ = C.pousa(P.reshape(-1, 3), 8); q = q.reshape(P.shape); arv = cKDTree(q.reshape(-1, 3)); st = np.stack(np.meshgrid(a, np.linspace(0, 1, b), indexing='ij'), -1).reshape(-1, 2)
        p0, passo = np.array([-9., -84, -128]), 2.4; n = (45, 92, 95); g = np.stack(np.meshgrid(*[p0[k] + passo * np.arange(n[k]) for k in (2, 1, 0)], indexing='ij'), -1)[..., ::-1].reshape(-1, 3); d = C.campo(g)[0]; perto = np.abs(d) < 34; g2 = g[perto]; g2 = np.stack([np.maximum(g2[:, 0], 0), g2[:, 1], g2[:, 2]], 1); c, _ = C.pousa(g2, 7); dist, i = arv.query(c, k=10); w = np.exp(-(dist / 3.2) ** 2) + 1e-9; w /= w.sum(1, keepdims=True); val = (st[i] * w[..., None]).sum(1); val[dist[:, 0] > 30] = -99
    grade = np.full((len(g), 2), -99., F32); grade[perto] = val; grade = grade.reshape(n[2], n[1], n[0], 2); ha = grade[..., 0] > -50; alisa = lambda a: gaussian_filter(a.astype(float), 1.0, mode='nearest'); peso = np.maximum(alisa(ha), 1e-6)  # (smoothed among those that know their place: a kink in the lattice is a scratch across the strands)
    grade = np.where(ha[..., None], np.stack([alisa(np.where(ha, grade[..., k], 0)) / peso for k in (0, 1)], -1), -99.)
    # how many millimetres one step of the plan is
    from scipy.interpolate import RectBivariateSpline as RB
    s = np.linspace(S0, S1, ns); t = np.linspace(0, 1, nt); tt = np.linspace(0, 1, b); mede_ = lambda eixo, onde: RB(a, tt, gaussian_filter(np.linalg.norm(np.gradient(q, onde, axis=eixo), axis=-1), (3, 2)), kx=2, ky=2)(s, t); fino = mede_(0, a); D = np.cumsum(np.where(s[:, None] >= 0, fino, 0), 0) * (s[1] - s[0]); D = np.where(s[:, None] < 0, s[:, None] * 120, D); A = np.cumsum(mede_(1, tt), 1) / nt; A = np.where(s[:, None] < 0, A[np.searchsorted(s, 0)][None], A); S, T = np.meshgrid(s, t, indexing='ij'); placas = []
    for lado in (0, 1):
        lento = [gaussian_filter(r.normal(0, 1, (ns, nt)), k, mode='nearest') for k in ((90, 60), (60, 45), (30, 90))]; lento = [k / k.std() for k in lento]
        fase = 2 * np.pi * (3.5 * T ** .94 + .55 * S + .09 * np.sin(9 * T + 2 * lado) + .06 * lento[0] + (.17 if lado else 0)); on = np.interp(T, [0, .07, .22, .52, .74, 1], [0, .25, 1, .85, .25, 0]) * np.interp(S, [0, .25, .7, .9], [1, .85, .35, 0]); quieto = 1 - .35 * np.interp(S, [.78, .95], [0, 1]) * np.interp(T, [.25, .6], [1, 0])
        corpo = np.interp(T, [0, .05, .16, .34, .55, .78, 1], [4.2, 6.6, 8.6, 9.6, 7.4, 7.0, 6.]) + np.interp(S, [0, .10, .22, .5, .8, 1], [-3.2, -1.2, .8, 1.6, .6, 0]) * np.interp(T, [0, .4, .8], [1, .8, 0])  # (the crown lifted)
        w = S * 170 + 4.6 * on * np.sin(fase) + 1.6 * lento[1] * np.interp(T, [0, .1, 1], [0, 1, .3]) - .30 * A * np.exp(-np.maximum(D, 0) / 11)  # (the place across, in mm, of the strand that passes here: it goes to and fro with the wave)
        larg = np.clip(fino / 170, .0, 1.3); limites = np.array([-110, -58, -36, -19, -5, 13, 31, 47, 72, 96, 128, 171]) + (np.array([0, 3, -4, 2, 0, 3, -4, 3, -3, 5, -4, 0]) if lado else 0); i = np.clip(np.searchsorted(limites, w) - 1, 0, len(limites) - 2); u = np.clip((w - limites[i]) / (limites[i + 1] - limites[i]), 0, 1); massa = (1 - np.abs(2 * u - 1) ** 2.4) * np.interp(T, [0, .06, .2, .85, 1], [.15, .5, 1, 1, .7])
        f1, k1 = risco(r, w + .8 * lento[2], 6.2); f2, k2 = risco(r, w + .5 * lento[2], 3.6, .35); alt1 = r.uniform(-1, 1, 500)[k1 % 500]; alt2 = r.random(500)[k2 % 500]
        h = corpo + 2.9 * massa * quieto * np.minimum(larg * 1.6, 1) + 1.9 * on * np.cos(fase + .5) + quieto * (1.25 * f1 + .35 * alt1) * np.minimum(larg * 1.6, 1) * np.clip((6.2 * larg - 2.7) / 1.8, 0, 1) * np.interp(T, [0, .04, .12], [.45, .9, 1]) + quieto * .62 * f2 * np.clip((3.6 * larg - 2.4) / 1., 0, 1) * np.interp(T, [0, .04, .12], [.45, .9, 1])
        # the edges: at the forehead it is born from the skin, over the ear and behind it the lock is round
        # (no edge at the forehead: it climbs from the skin with no slope, each strand from its own place, and a few leave the skin before the rest)
        nasce = np.interp(T, [0, .22, .36, .46, .6, .8, 1], [11, 13, 13, 11, 8, 8, 7]); dentro = D - 2.6 * alt2 * np.interp(T, [0, .1, .9, 1], [.3, 1, 1, .4]); borda = 1 - np.exp(-(np.maximum(dentro, 0) / nasce) ** 1.5); h = np.where(S < 0, -.5 + S * 60, (h + .3) * borda - .5 + 1.05 * f2 * (alt2 < .45) * np.exp(-((D - 2.5) / 4.) ** 2) * np.clip(D / 1.5, 0, 1))
        placas.append(gaussian_filter(h, (1.2, .8)))
    return grade.astype(F32), p0, passo, np.array(placas, F32), S0, S1


def preso(C, seed=8):
    """Hers: the sheet, the knot low at the nape, and what escaped."""
    r = np.random.default_rng(seed + 1); g, p0, passo, pl, S0, S1 = penteado(C, seed); g, pl = np.ascontiguousarray(g), np.ascontiguousarray(pl); lib().poe_manto(_p(g), _f(p0[0]), _f(p0[1]), _f(p0[2]), _f(passo), _l(g.shape[2]), _l(g.shape[1]), _l(g.shape[0]), _p(pl), _l(pl.shape[1]), _l(pl.shape[2]), _f(S0), _f(S1)); ms = []
    with SemOrelha(C): q, n = C.pousa(np.array([[1.5, -33., -125.]]), 9)
    ez = nrm(np.array([.04, -.34, -1.])); c = q[0] + ez * 4; ex = nrm(np.cross([0, 1., 0], ez)); ey = np.cross(ez, ex)
    # the knot: a rope of two strands, twisted, wound once and a half on itself, its end tucked under
    t = np.linspace(0, 1, 90); a = 2.6 + 2 * math.pi * 1.72 * t; R = np.interp(t, [0, .5, .8, 1], [24.0, 21.8, 11.2, 4.0]) + .9 * np.sin(5.1 * t + 1); z = np.interp(t, [0, .10, .45, .62, .85, 1], [-8, .5, 2.4, 5.2, 6.8, 1.6])
    e1 = ex * (np.cos(a) * 1.04)[:, None] + ey * (np.sin(a) * .96)[:, None]; eixo = c + e1 * R[:, None] + ez * z[:, None]
    for j in range(2):
        b = a * 1.9 + j * math.pi; g = np.interp(t, [0, .1, .7, 1], [.7, 1, .9, .55]); q = eixo + (e1 * np.cos(b)[:, None] + ez * np.sin(b)[:, None]) * (5.2 * g)[:, None]; n = nrm(q - eixo + ez * 2.2); ms.append(dict(p=q, n=n, r=9.3 * g * (1, .92)[j], h=8.1 * g * (1, .92)[j], sulcos=5.0, fundo=.9, fase=r.random(), k=.45))
    t = np.linspace(0, 1, 6); ms.append(dict(p=c + ez * (t * 17 - 14)[:, None], n=np.tile(ey, (6, 1)), r=np.linspace(27, 15, 6), h=np.linspace(26, 14, 6), sulcos=0, k=1.5))
    # behind, where the parting ends, the two halves draw together: long strands from the crown down to the knot lie over the seam
    r = np.random.default_rng(9)
    with SemOrelha(C):
        for i, x in enumerate((-17, 16, -11.5, 11, -6.5, 6, -.5)):
            t = np.linspace(0, 1, 28); xx = x * (.30 + .70 * np.sin(np.pi * np.clip(t * .82 + .14, 0, 1))) * np.interp(t, [0, .75, 1], [1, 1, .6]) + 1.3 * np.sin(5.5 * t + 1.7 * i); g = np.stack([xx, np.interp(t, [0, .3, .65, 1], [112, 92, 38, -14]) - abs(x) * .5 * (1 - t), np.interp(t, [0, .3, .65, 1], [-52, -88, -112, -112])], 1)
            q, n = C.pousa(g, 9); ms.append(dict(p=q + n * (np.interp(t, [0, .10, .25, .6, 1], [5.5, 8.0, 9.2, 9.0, 8.6]) + .24 * np.abs(xx) + .4 * r.normal())[:, None], n=n, r=np.interp(t, [0, .2, .6, 1], [2.0, 4.2, 5.0, 3.0]), h=np.interp(t, [0, .2, .8, 1], [1.2, 2.0, 2.2, 1.6]), sulcos=4., fundo=.45, fase=r.random(), k=2.4, cai=7.))
    # over the ear the mass is not a roof: its last wave lies on the helix, filled down to the head, goes behind it and is drawn to the knot
    for l in (1, -1):
        g = fita([(66 * l, 13, 40), (71 * l, 8, 27), (76 * l, 6.5, 14), (81 * l, 7, 2), (84 * l, 3, -11), (81 * l, -6, -25), (73 * l, -19, -42), (61 * l, -31, -60), (46 * l, -41, -76)], 3, 40); t = np.linspace(0, 1, 40); n = nrm(g * [1, .35, .8] + [0, 6, 0])
        ms.append(dict(p=g, n=n, r=np.interp(t, [0, .2, .45, .75, 1], [2.5, 6.0, 7.0, 7.5, 5.0]), h=np.interp(t, [0, .2, .45, .75, 1], [1.2, 3.4, 4.0, 4.2, 3.0]), sulcos=3.2, fundo=.6, fase=.3, k=3.5, cai=9.))
    return ms


def sobrancelha(C, seed, eixo, grosso=1., alto=1., n=74, treme=1.):
    """The brow: not a strip, but strokes that grow out of the bone — steep at the nose, lying down along the ridge, the upper ones coming down to meet the lower — and that thin out to
    nothing at every edge. eixo: where its middle runs (x, y)."""
    r = np.random.default_rng(seed); ms = []; eixo = np.array(eixo, float); Y = CubicSpline(eixo[:, 0], eixo[:, 1])
    for lado in (1, -1):
        t = np.clip((np.arange(n) + r.random(n)) / n, 0, 1) ** .95; o = ((np.arange(n) * .618034 + r.random()) % 1) * 2 - 1; x = eixo[0, 0] + (eixo[-1, 0] - eixo[0, 0]) * t; meia = np.interp(t, [0, .12, .45, .8, 1], [2.6, 3.6, 3.1, 1.7, .4]) * grosso
        a = np.radians(np.interp(t, [0, .10, .35, .7, 1], [84, 62, 30, -2, -24]) - o * 17 + r.normal(0, 6, n) * treme); d = np.stack([np.cos(a) * lado, np.sin(a), 0 * a], 1); L = np.interp(t, [0, .2, .7, 1], [6, 9, 8.5, 6]) * r.uniform(.85, 1.2, n)
        p = C.frente(np.stack([(x - .30 * L * np.abs(np.cos(a))) * lado, Y(x) + o * meia - .35 * L * np.sin(a) + lado * .4], 1)); Q, N = anda(C, p, lambda q, n_, u: d + np.array([lado * .3 * u, -.28 * u, 0]), L, 8); u = np.linspace(0, 1, 8); forte = (1 - .55 * np.abs(o) ** 2) * np.interp(t, [0, .10, .8, 1], [.55, 1, .7, .15])
        for i in range(n): h = alto * forte[i] * r.uniform(.8, 1.15); ms.append(dict(p=Q[:, i] + N[:, i] * (np.interp(u, [0, .45, .8, 1], [-.9, .0, .05, -.45]) * h)[:, None], n=N[:, i], r=np.interp(u, [0, .35, .7, 1], [.5, 1.05, .9, .25]) * grosso ** .3, h=np.interp(u, [0, .4, .75, 1], [.4, 1., .8, .3]) * h, sulcos=0, k=.45))
    return ms


def veste(C, nome, cabelo=True):
    if not cabelo: global curto, preso; C.H['P']['casaco_h'] = 0; SemOrelha(C).poe(); g = (curto, preso); curto = preso = lambda C: []; veste(C, nome); curto, preso = g; return
    C.H['P']['cabelo_preso'] = nome == 'dois'
    ms = curto(C) + sobrancelha(C, 2, [(9.5, 10.5), (17, 12.6), (27, 14.8), (37, 15.2), (46, 11.8), (50, 8.8)], 1.12, .85, 84, 1.5) if nome == 'um' else preso(C)
    C.mechas(ms)


PELE, OLHO, CABELO, PANO = range(4)
CORES = np.array([(.40, .375, .35), (.40, .375, .35), (.30, .28, .26), (.40, .375, .35)])
def cores(C, p, m):
    """The clay of each point (p in mm of the master): the strokes of the brow stay nearly the skin's own; at its edge the hair is the skin's until it stands two millimetres over it."""
    c = CORES[m].copy(); b = (m == CABELO) & (np.abs(p[:, 0]) < 57) & (p[:, 1] < 30) & (p[:, 1] > 0) & (p[:, 2] > 55); c[b] = CORES[PELE] * .95; i = np.flatnonzero((m == CABELO) & ~b)
    if len(i):
        with SemOrelha(C) as s: h = C.campo(p[i])[0]
        w = np.clip((h - .1) / 2., 0, 1)[:, None]; c[i] = CORES[PELE] * (1 - w) + CORES[CABELO] * w
    return c.astype(F32)
def modelo(C, M): return dict(v=M['v'].astype(F32), f=M['f'], n=M['n'], c=cores(C, (M['v'] - [0, OLHOS_Y, 0]) * 1000 / C.e, M['m']))


def inteiras(v, f, m, ao_menos=400):
    """Without the crumbs: what does not touch the head is not of it."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    a = f.ravel(); b = np.roll(f, -1, 1).ravel(); k, l = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(len(v), len(v))), directed=False); fica = np.bincount(l)[l] >= ao_menos; novo = np.cumsum(fica) - 1; return v[fica], novo[f[fica[f[:, 0]]]], m[fica]


def descola(v, T, m):
    """Two walls that still share a thread (four triangles on it: they could never be drawn apart) get a point each in the middle of it, and one each at its ends when nothing else holds them together."""
    a, b = T.ravel().astype(np.int64), T[:, [1, 2, 0]].ravel().astype(np.int64); N = len(v); u, k = np.unique(np.minimum(a, b) * N + np.maximum(a, b), return_counts=True); u = u[k > 2]
    if not len(u): return v, T, m
    pontas = np.unique(np.r_[u // N, u % N]); perto = np.isin(T, pontas).any(1); L = T[perto].tolist(); P, Q = [], []; onde = lambda i: v[i] if i < N else P[i - N]; de = lambda t, i: t[t.index(i):] + t[:t.index(i)]
    def novo(p, i): P.append(p); Q.append(m[i]); return N + len(P) - 1
    def fora(t): x, y, z = map(onde, t); return nrm(np.cross(y - x, z - x))
    for a, b in zip((u // N).tolist(), (u % N).tolist()):
        ida = [t for t in L if a in t and de(t, a)[1] == b]; volta = [t for t in L if a in t and de(t, a)[2] == b]; volta = max(itertools.permutations(volta), key=lambda r: sum(fora(s) @ fora(t) for s, t in zip(ida, r)))
        for s, t in zip(ida, volta):
            c = novo((onde(a) + onde(b)) / 2, a)
            for w, x, y in ((s, a, b), (t, b, a)): z = de(w, x)[2]; w[:] = [x, c, z]; L.append([c, y, z])
    for a in pontas.tolist():
        roda = {de(t, a)[1]: t for t in L if a in t}; i = a
        while roda:
            x = next(iter(set(roda) - {de(t, a)[2] for t in roda.values()} or roda))
            while x in roda: t = roda.pop(x); x = de(t, a)[2]; t[t.index(a)] = i
            i = novo(onde(a), a) if roda else a
    return np.concatenate([v, P]), np.concatenate([T[~perto], np.array(L, T.dtype)]), np.concatenate([m, Q])


def trama():
    """The weaver of the net (trama.c), compiled once."""
    global _TRAMA
    if _TRAMA is None:
        c = open(os.path.join(AQUI, 'trama.c')).read(); base = os.path.join(tempfile.gettempdir(), 'trama-' + hashlib.md5(c.encode()).hexdigest()[:10])
        if not os.path.exists(base + '.so'): open(base + '.%d.c' % os.getpid(), 'w').write(c); subprocess.run(['cc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', base + '.%d.c' % os.getpid(), '-o', base + '.%d.t' % os.getpid(), '-lm'], check=True); os.replace(base + '.%d.t' % os.getpid(), base + '.so')
        _TRAMA = ctypes.CDLL(base + '.so'); _TRAMA.trama_junta.restype = _TRAMA.trama_vira.restype = _l
    return _TRAMA


_TRAMA = None


def fio(p, m, P):
    """How long a thread of the net may be at each place (mm, before they are all scaled to the count): short where the form is small, long where it is quiet."""
    X, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; L = np.where(z > 20, 1.05, 1.5); L = np.where(y < -122, 1.7, L); perto = lambda c, r, menor: np.minimum(L, menor + (3 - menor) * np.clip(np.sqrt((((np.stack([X, y, z], 1) - c) / r) ** 2).sum(1)) - 1, 0, 1))
    L = perto((32, 1, 76), (22, 13, 22), .39); L = perto((32, 17, 78), (24, 10, 20), .62); L = perto((32, 1, 82), (8, 7, 12), .27); L = perto((0, -34, 100), (20, 26, 30), .72); L = perto((0, -46, 100), (17, 6, 18), .52); L = perto((0, -68, 95), (31, 15, 26), .62); linha = P['boca_y'] + .4 + np.sign(p[:, 0]) * P['boca_sobe'] * X / P['boca_l']; L = perto(np.stack([X * 0, linha, X * 0 + 95], 1), (36, 4.2, 40), .19);  # (each one's own line: his hangs lower than hers; and the corners lie deeper than the middle)
    L = perto((74, -14, -10), (18, 38, 30), .82)
    L = np.where(m == CABELO, np.where(y < 27, np.where(z > 62, .55, .80), .80), L); L = np.where((m == CABELO) & (P.get('cabelo_preso', 0) > 0) & (z < -25) & (y < 52), .62, L); L = np.where((m == CABELO) & (P.get('cabelo_preso', 0) > 0) & (z > 0) & (y < 14), .5, L)  # (hers: the strands draw together toward the knot; the lock on the temple)
    L = np.where(m == PANO, np.where((z > -45) & (y > -275) & (X < 150), 1.2, 2.5), L); L = np.where((m != CABELO) & (y < -142) & (y > -182) & (X < 95), 1.2, L); corte = P['busto_y'] + P['ombros_sobem'] + P['busto_sobe'] * (X / 200) ** 2 + .10 * np.maximum(-z - 20, 0); L = np.where((y < -200) & (np.abs(y - corte) < 7), 1.3, L); return L


def tece(C, v, f, m, teto, nome, voltas=9):
    """The net woven again: even threads, as many as the ceiling allows, and every point laid back on the true skin."""
    p, T, m = descola((v - [0, OLHOS_Y, 0]) * 1000 / C.e, np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]), m); T = np.ascontiguousarray(T, np.int32); L = fio(p, m, C.H['P']); W = trama()
    ar = .5 * np.linalg.norm(np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]), axis=1); quantos = (ar / (.433 * L[T].mean(1) ** 2)).sum(); L = L * math.sqrt(quantos / teto) * .97; q = np.ascontiguousarray(p, F32); L = np.ascontiguousarray(L, F32); W.trama_poe(_p(q), _p(L), _l(len(q)), _p(T), _l(len(T)))
    for i in range(voltas):
        for _ in range(3 if i < 3 else 1): W.trama_junta(_f((.6, .74)[i] if i < 2 else .8))
        W.trama_vira(); W.trama_troca(_p(q), _l(0)); vivos = np.unique(tri(W, T)); r, n = C.deita(q[vivos]); nn = np.zeros_like(q); nn[vivos] = n; q[vivos] = r; W.trama_troca(_p(q), _l(1)); W.trama_alisa(_p(nn), _f(.55 if i < voltas - 1 else .3))
    W.trama_troca(_p(q), _l(0)); W.trama_da(_p(T)); T = T[T[:, 0] >= 0]; u, inv = np.unique(T, return_inverse=True); r, _ = C.deita(q[u], 2); longe = np.linalg.norm(r - q[u], axis=1) > .5; r[longe] = q[u][longe]; return desdobra(C, r, inv.reshape(-1, 3).astype(np.int32))


def tri(W, T): t = np.zeros_like(T); W.trama_ve(_p(t)); return t[t[:, 0] >= 0]


def avessos(q, f, n):
    """The triangles that lie on their face, over a neighbour: their own way out against the skin's."""
    return (np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]) * n[f].sum(1)).sum(1) <= 0


def casca(q, r, vizinhos):
    """The least skin over a loop r of points, with points of its own where it is wide: the new points, and the triangles told the same way round as the loop."""
    n = len(r); p = q[r]; W = np.zeros((n, n)); K = np.zeros((n, n), int); longo = 1.4 * np.linalg.norm(p - np.roll(p, 1, 0), axis=1).mean()
    for d in range(2, n):
        for i in range(n - d): j = i + d; k = np.arange(i + 1, j); w = W[i, k] + W[k, j] + np.linalg.norm(np.cross(p[k] - p[i], p[j] - p[i]), axis=1); W[i, j] = w.min() + 1e6 * (d < n - 1 and (r[i], r[j]) in vizinhos); K[i, j] = k[w.argmin()]
    t, fila = [], [(0, n - 1)]
    while fila:
        i, j = fila.pop()
        if j - i > 1: k = int(K[i, j]); t.append([i, k, j]); fila += [(i, k), (k, j)]
    t = np.array(t, int).reshape(-1, 3); lados = lambda t: t[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
    for _ in range(9):  # (its threads inside are halved until none is long)
        u, i, k = np.unique(np.sort(lados(t), 1), axis=0, return_inverse=True, return_counts=True); l = (k == 2) & (np.linalg.norm(p[u[:, 0]] - p[u[:, 1]], axis=1) > longo); N = len(p); T = []
        if not l.any(): break
        for (a, b, c), (x, y, z) in zip(t.tolist(), np.where(l, N + np.cumsum(l) - 1, -1)[i.reshape(-1)].reshape(-1, 3).tolist()):
            P = [w for w in (a, x, b, y, c, z) if w >= 0]
            for v in (a, b, c):
                j = P.index(v)
                if P[j - 1] >= N and P[(j + 1) % len(P)] >= N: T.append([P[j - 1], v, P[(j + 1) % len(P)]]); P.remove(v)
            j = P.index(max(P)); P = P[j:] + P[:j]; T += [[P[0], P[j], P[j + 1]] for j in range(1, len(P) - 1)]
        t = np.array(T); p = np.concatenate([p, p[u[l]].mean(1)])
    e = lados(t); e = np.concatenate([e, e[:, ::-1]]); g = np.bincount(e[:, 0], minlength=len(p))
    for _ in range(40): p[n:] = np.stack([np.bincount(e[:, 0], p[e[:, 1], u], len(p)) for u in range(3)], 1)[n:] / g[n:, None]
    return p[n:], np.r_[r, len(q) + np.arange(len(p) - n)][t]


def corta(q, f, s):
    """What no drawing apart can open — a tunnel narrower than a thread, a bubble — is cut out (all that touches the points s) and the holes closed."""
    s = s.copy(); N = len(q)
    while True:
        k = s[f].any(1); b = f[k]; e = np.concatenate([b[:, [0, 1]], b[:, [1, 2]], b[:, [2, 0]]]).astype(np.int64); e = e[~np.isin(e[:, 0] * N + e[:, 1], e[:, 1] * N + e[:, 0])]; u, c = np.unique(e[:, 0], return_counts=True)
        if (c == 1).all(): break
        s[u[c > 1]] = True
    fica = f[~k]; prox = dict(e.tolist()); perto = fica[np.isin(fica, u).any(1)]; vizinhos = {(int(t[i]), int(t[j])) for t in perto for i in range(3) for j in range(3) if i != j}; P, T = [q], [fica]
    while prox:
        a, b = prox.popitem(); r = [a]
        while b != a: r.append(b); b = prox.pop(b)
        p, t = casca(np.concatenate(P), r, vizinhos); P.append(p); T.append(t.astype(f.dtype))
    return np.concatenate(P), np.concatenate(T)


def desdobra(C, q, f, voltas=24):
    """No triangle over its neighbour: the points of a fold go to the middle of their neighbours until it opens (where it never would, the net is cut and closed again), and from there back toward
    the skin as far as nothing folds again."""
    q = np.array(q, float); n = C.pousa(q, 0)[1]; mexeu = np.zeros(len(q), bool)
    def pontos(q, n): s = np.zeros(len(q), bool); s[f[avessos(q, f, n)]] = True; return s
    for vez in range(5):
        e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); e = np.concatenate([e, e[:, ::-1]]); grau = np.bincount(e[:, 0], minlength=len(q))
        for i in range(voltas):
            s = pontos(q, n)
            if not s.any(): break
            if i % 5 == 4: s[f[s[f].any(1)]] = True  # (one ring more, for room)
            k = s[e[:, 0]]; q[s] += .7 * (np.stack([np.bincount(e[k, 0], q[e[k, 1], u], len(q))[s] for u in range(3)], 1) / grau[s, None] - q[s]); n[s] = C.pousa(q[s], 0)[1]; mexeu |= s
        s = pontos(q, n)
        if not s.any(): break
        for _ in range(vez): s[f[s[f].any(1)]] = True
        N = len(q); q, f = corta(q, f, s); mexeu = np.r_[mexeu, np.ones(len(q) - N, bool)]; n = np.concatenate([n, C.pousa(q[N:], 0)[1]])
    u, i = np.unique(f, return_inverse=True); q, n, mexeu, f = q[u], n[u], mexeu[u], i.reshape(-1, 3).astype(np.int32); vai = C.deita(q[mexeu], 2)[0] - q[mexeu]; vai[np.linalg.norm(vai, axis=1) > .9] = 0; passo = np.ones(len(vai))
    for _ in range(12):
        r, m = q.copy(), n.copy(); r[mexeu] += passo[:, None] * vai; m[mexeu] = C.pousa(r[mexeu], 0)[1]; s = pontos(r, m)[mexeu]
        if not (passo[s] > 0).any(): break
        passo[s] = np.where(passo[s] > .2, passo[s] / 2, 0)
    return r, f


def faz(nome, passo=.62, teto=390000, cabelo=True):
    """One of the two, ready for the studio: v, f, n, c."""
    C = Cabeca(pessoa(nome)); veste(C, nome, cabelo); M = C.malha(passo); v, f, m = inteiras(M['v'], M['f'], M['m']); q, f = tece(C, v, f, m, teto, nome)
    _, n = C.pousa(q, 0); d, m = C.campo(q)
    return dict(v=(q * C.e / 1000 + [0, OLHOS_Y, 0]).astype(F32), f=f, n=n.astype(F32), c=cores(C, q, m))


if __name__ == '__main__':
    pasta = sys.argv[1] if len(sys.argv) > 1 else '.'; quem = [a for a in sys.argv[2:] if a in ('um', 'dois')] or ['um', 'dois']; k = dict(a.split('=') for a in sys.argv[2:] if '=' in a)
    for q in quem: t = time.time(); M = faz(q, float(k.get('passo', .62)), int(k.get('teto', 390000)), int(k.get('cabelo', 1))); np.savez_compressed(os.path.join(pasta, q + '.npz'), **M); print(q, len(M['v']), 'points', len(M['f']), 'triangles,', int(avessos(M['v'].astype(float), M['f'], M['n']).sum()), 'folded', round(time.time() - t, 1), 's', flush=True)
