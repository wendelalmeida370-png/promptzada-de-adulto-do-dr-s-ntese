# cabeca: the master head. One solid (cabeca.c: bone, cartilage, fat, skin, hair, cloth) and the numbers that make a person of it: the sex, the
# LIKENESS (what is of the family and of the one) and the YEARS, each a function of its own that only moves numbers — two people are the
# same sculpture with other numbers. Everything here in millimetres, the origin between the eyes; the model goes out in the game's frame
# (metres, the eyes at y = 1.700).
#   python arte/gente/cabeca.py PASTA [um|dois] [fina=1] [cabelo=0]      writes PASTA/um.npz, PASTA/dois.npz
import ctypes, hashlib, math, os, re, subprocess, sys, tempfile, time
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
        if not os.path.exists(base + '.so'): open(base + '.c', 'w').write(c); subprocess.run(['cc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', base + '.c', '-o', base + '.t', '-lm'], check=True); os.replace(base + '.t', base + '.so')
        _LIB = ctypes.CDLL(base + '.so'); _LIB.malha.restype = _l
    return _LIB


# ------------------------------------------------------------------ the numbers of the master ------------------------------------------------------------------
def mestra(mulher=0.):
    """The head of twenty-five: the man's, the woman's, or anything between. P: numbers; T: tables (knots of a smooth line)."""
    m = lambda a, b: a + (b - a) * mulher
    e = m(1., .945)  # (she is the same head a little smaller; what does not shrink with it — the eyes — is given back by hand)
    P = dict(escala=e,
             cranio_y=28, cranio_z=-7, cranio_f=m(92, 92), cranio_b=m(95, 96), cranio_a=m(87.5, 88), cranio_l=m(76.5, 77.5), cranio_ovo=m(.06, .09),
             mandibula_x=.05, mandibula_quina=m(11, 14),
             glabela_y=13, glabela_z=m(82.3, 77.6), arcada_y=m(17, 21.8), arcada_z=m(77.3, 76.5), maca_x=m(44, 43.5), maca_y=m(-20, -18), maca_z=m(60, 60.5), maca_l=m(56, 52.5), maca_r=m(11, 12), maca_junta=m(20, 27), borda_x=m(55, 53), borda_k=m(9, 22),
             queixo_y=m(-99, -92.6), queixo_z=m(78, 72.4), queixo_l=m(22, 9),
             olho_x=32 / m(1, .975), olho_z=m(68.45, 65.95), olho_r=12.4 / m(1, .965), olho_torto=.5, orbita_giro=.30, orbita_l=m(22, 22.5), orbita_a=m(15.5, 15.6), orbita_f=m(15, 12),
             palpebra_giro=.2, palpebra_e=2.0, olho_canto=2.8, olho_inclina=m(.9, 1.5), olho_desigual=.25, prega_some=m(9, 8), prega_corte=.8, canto_i=m(15.6, 16.4), canto_o=m(15.7, 17.9), iris_r=6.0 / m(1, .945), pupila_l=2.3, pupila_a=1.75, pupila_y=1.7, pupila_f=1.8, caruncula=9.3, malar_x=m(43, 41.5), malar_y=m(-19, -16), malar_z=m(62, 62), malar_h=m(1.0, 1.5), malar_arco=m(.6, 1.1), olhar_x=.025, olhar_y=m(.0, .02),
             ponta_y=m(-38.5, -35.4), ponta_z=m(112.5, 114.6), ponta_r=m(9.5, 7.7), ponta_l=m(8.4, 6.2), ponta_d=m(4., 3.0), ponta_dr=m(7., 5.6), nariz_sub_y=m(-44.8, -43.2), nariz_sub_z=m(100.3, 95.5), asa_x=m(11.7, 12.35), asa_y=m(-38.6, -37.6), asa_z=m(97, 95.5), asa_e=m(4.8, 4.1), asa_a=m(6.2, 5.7), narina_x=m(7.1, 6.3), narina_z=m(2.6, 2.4), narina_a=m(7, 5.8), narina_giro=.36, narina_e=m(3.1, 2.6), narina_l=m(7.0, 5.7),
             boca_y=m(-68.2, -67.9), boca_l=m(26.5, 25.3), boca_torta=.4, boca_sobe=m(.6, .7), sulco_mento=m(10, 9.5),
             orelha_t=1., orelha_l=m(1.1, 1.16), orelha_x=m(70, 69), orelha_y=-15, orelha_z=-1, orelha_abre=.42, orelha_tomba=.30, orelha_lobulo=0,
             laringe_y=-130, laringe_z=m(37, 15), fossa_y=m(-177, -180), fossa_z=m(28, 22.5), pescoco_junta=m(9, 10), pele_fina=m(.07, .02),
             gola_y=m(-152, -158), gola_z=-28, gola_l=m(92, 95), gola_a=m(56, 66), gola_f=m(78, 82), pano_e=2.4, peito=m(0, 38), ombro_x=m(124, 110), ombro_y=m(-232, -232), prega_xs=132, prega_ys=-176, prega_x=0, prega_ladeira=6, quebra=0, quebra_x=30, prega_vv=0, toga_h=0, toga_x=66, toga_y=-158, toga_barriga=0, busto_y=m(-300, -296), busto_sobe=m(52, 52),
             nariz_rol=.05, columela=m(-3.1, -1.6), asa_c=m(8.6, 7.6), asa_k=2.0, asa_sulco=m(1.5, 1.0), nariz_desvio=m(.5, -.4), ombros_sobem=m(16, 21), arcada_fz=m(68.5, 65.8), pele_larga=.16, palpebra_borda=m(.5, .38), iris_risco=.42, iris_fundo=.3, giro=0, tomba=0, olhar_l=0, bolsa_torta=0,
             torto_x=.9, torto_y=.7, cabelo_junta=.8)
    T = dict(  # y: the front, the back, the half width, where it is widest, how square
        rosto_f={-150: 80, -125: 88, -112: m(91, 87.5), -98: m(93, 89.5), -84: m(91.5, 89), -70: m(94.5, 92.5), -55: m(95, 93.5), -45: 92.5, -30: 87, -15: 84.5, 0: 85, 12: 87, 30: 86, 60: 78, 90: 60},
        rosto_b={-150: -10, -100: -15, -70: -25, 0: -45, 60: -60, 90: -60},
        rosto_l={-150: 40, -118: m(48, 43), -98: m(53, 40.5), -80: m(55.8, 48.4), -65: m(58, 53.8), -45: m(62, 59.5), -25: m(65, 61.5), -10: m(66.5, 63.5), 10: m(66, 64.5), 30: 64, 60: 60, 90: 50},
        rosto_z={-150: 5, -100: 10, -70: 11, -40: 10, -10: 6, 20: 0, 60: -10, 90: -10},
        rosto_n={-150: 1.75, -110: 1.75, -90: 1.78, -70: 1.95, -50: 2.1, -30: 2.3, -10: 2.45, 15: 2.6, 40: 2.4, 90: 2.2},
        # z: the lower border of the jaw
        mandibula={-40: -58, -10: -64, 8: m(-74, -72), 25: m(-87, -84), 45: m(-100, -94.5), 65: m(-110.5, -101.5), 80: m(-115, -106), 95: m(-115.5, -107), 120: -112},
        # y: the ridge of the nose, half the width of its back, the slope of its sides
        nariz_z={-50: 118, -39: m(114.8, 114.7), -30: m(111.6, 111), -18: m(105, 103), -6: m(96, 93), 4: m(88.5, 86), 12: m(88.5, 85.5), 20: 84, 27: 74, 40: 50},
        nariz_a={-50: 4, -38: m(4.0, 3.2), -31: m(3.2, 2.5), -23: m(2.7, 2.1), -12: m(4.0, 2.9), -3: m(3.1, 2.4), 4: m(2.8, 2.5), 14: 5.5, 26: 12, 40: 16},
        nariz_s={-50: .62, -36: .60, -18: .58, 0: .62, 10: .8, 26: 1.2, 40: 1.4},
        # t = |x| over half the mouth: the line, the two borders, how full each lip is, how deep the cut
        boca_meio={0: -.7, .12: -.3, .28: .9, .5: .9, .75: .1, .92: .3, 1.05: .5, 1.5: .5},
        boca_cima={0: m(7.2, 8.4), .10: m(7.6, 8.9), .2: m(8.9, 10.5), .3: m(8.9, 10.4), .5: m(7.0, 8.2), .75: m(3.7, 4.6), .95: .6, 1.05: .0, 1.5: 0},
        boca_baixo={0: m(-10.3, -11.6), .25: m(-10.2, -11.5), .5: m(-8.6, -9.9), .75: m(-5.2, -6.2), .95: -1.4, 1.05: -1, 1.5: -1},
        boca_vc={0: m(.92, .86), .3: m(.96, .92), .6: m(.8, .76), .85: m(.42, .38), 1.0: .12, 1.2: 0, 1.5: 0}, boca_vb={0: m(.92, 1.06), .3: m(.95, 1.16), .6: m(.80, .88), .85: m(.36, .38), 1.0: .05, 1.2: 0, 1.5: 0},
        boca_corte={0: 1.9, .5: 1.9, .75: m(1.7, 1.5), .86: m(1.0, .8), .95: .15, 1.02: 0, 1.5: 0},
        # s: 0 the line, 1 the border of the red, 2 the nose (or the fold of the chin)
        labio_cima={0: 0, .10: 2.2, .3: 4.6, .55: 5.6, .8: 5.7, 1.0: 5.45, 1.12: 4.4, 1.35: 3.3, 1.7: 1.6, 2: .5, 2.4: 0, 3: 0},
        labio_baixo={0: 0, .10: 2.3, .3: 5.2, .5: 6.4, .75: 6.1, 1.0: 4.5, 1.15: 3.5, 1.4: 2.0, 1.8: .6, 2.2: 0, 3: 0},
        # across the eye (mm from the pupil, + toward the ear): the two lids, the crease, its fold, the bag
        palpebra_c={-19: -1.2, -15.5: -.7, -13: m(1.1, 1.0), -9: m(3.0, 2.8), -3: m(4.45, 4.4), 2: m(4.35, 4.45), 8: m(3.2, 3.6), 12.5: m(1.4, 1.8), 15.6: m(-.3, .4), 19: m(-2, -1.0)},
        palpebra_b={-19: -1.4, -15.5: -1.7, -12: -2.9, -6: -4.8, 0: m(-5.75, -6.9), 5: m(-5.85, -7.0), 10: m(-4.0, -4.7), 13: -2.2, 15.6: -.4, 19: 1},
        prega_toga={-20: 0, 0: 0, 400: 0}, prega_y={-22: 3, -16: 4.8, -10: 7.8, -3: 9.4, 4: 9.3, 10: 7.6, 16: 4.6, 21: 2.4, 28: 0},
        prega_v={-22: 0, -16: .5, -8: 1.0, 0: 1.2, 8: 1.4, 15: 1.2, 21: .5, 26: 0, 30: 0}, prega_c={-22: 0, -17: m(.2, .1), -10: m(.8, .5), 0: m(.9, .65), 10: m(.75, .55), 15.5: m(.3, .15), 19: 0, 30: 0},
        bolsa_y={-22: -5, -14: -8.5, -5: -13, 5: -14, 14: -11, 22: -6}, bolsa_v={-22: 0, -12: .4, 0: .5, 10: .3, 18: 0, 30: 0}, bolsa_c={-22: 0, -16: .2, -10: .35, -2: .2, 8: .05, 18: 0, 30: 0},
        # the neck and the shoulders
        tronco_f={-500: 60, -345: m(66, 55), -300: m(64, 55), -262: m(55, 48), -230: m(44, 37), -204: m(38, 32), -186: m(33, 27), -174: m(32, 26.5), -160: m(37.5, 31), -145: m(40.5, 33), -130: m(43, 36), -115: m(45.5, 39), -98: m(47.5, 42), -70: 40, -20: 30, 10: 20},
        tronco_b={-500: -112, -345: m(-124, -112), -250: m(-125, -113), -210: m(-118, -107), -180: m(-93, -86), -160: m(-83.5, -76), -140: m(-79.5, -71.5), -120: m(-78, -69.5), -100: m(-73.5, -66), -80: m(-72, -65), -60: m(-73, -67), -40: -70, 10: -60},
        tronco_l={-500: 170, -345: m(186, 166), -300: m(198, 175), -262: m(199, 175), -230: m(189, 165), -211: m(174, 151), -199: m(159, 138), -188: m(140, 122), -177: m(118, 103), -167: m(98, 87), -157: m(82, 74.5), -146: m(71, 65), -132: m(64.6, 59), -118: m(62.4, 55.5), -103: m(61.4, 53.8), -88: m(60.6, 53), -70: m(60, 53), -40: 56, 10: 50},
        tronco_z={-500: -30, -292: -32, -232: -42, -192: -42, -162: -34, -140: -26, -100: -20, 10: -16}, tronco_n={-500: 2.3, -252: 2.3, -192: 2.1, -155: 1.95, -120: 1.78, -90: 1.8, 10: 2},
             # the folds of the tunic over the arm, by the angle round the shoulder (before and behind: tunica)
             prega_braco={-1.8: 0, -1.3: 2.6, -1.1: .4, -.75: 3.2, -.55: .5, -.2: 3.8, -.02: .8, .26: 4.2, .46: .6, .72: 5.6, .92: .5, 1.2: 4.6, 1.42: .5, 1.65: 2.5, 2: 0})
    B = [  # lumps: (name, centre, half sizes along [dir, across, out], height, dir)
        ('testa', (26, 48, 80), (26, 20, 22), m(1.0, 1.6)), ('testa_meio', (0, 52, 86), (22, 20, 20), m(.4, .8)), ('testa_alta', (0, 66, 74), (52, 30, 26), m(3.5, 5.5)), ('sobre_arcada', (30, 34, 88), (30, 7, 16), m(-1.4, -.5)),
        ('tempora', (66, 27, 36), (27, 24, 17), m(-3.6, -1.0)), ('sob_maca', (m(50, 51), m(-52, -46), m(60, 50)), (20, m(15, 13), 20), m(-3.0, -.5), (0.2, 1, 0)), ('maca_frente', (m(42, 38), m(-20, -22), 74), (m(17, 19), m(12, 14), 18), m(1.6, 1.6), (1, -0.3, 0)), ('ao_lado_da_asa', (27, -37, 86), (10, 12, 12), m(0, 1.6)),
        ('infraorbital', (24, -19, 82), (15, 6, 14), m(-1.2, -.5), (1, -.45, -.2)), ('canto_osso', (55, 6, 58), (9, 13, 12), m(0, 2.0)), ('bochecha', (m(47, 40), m(-45, -52), m(62, 70)), (m(27, 24), m(22, 21), 20), m(.8, 4.4), (0.3, 1, 0)), ('meio_do_osso', (40, -91, 48), (17, 10, 18), m(0, 1.3), (-.2, .3, 1)), ('masseter', (56, -56, 20), (24, 14, 14), m(2.0, .6), (-.15, 1, -.2)),
        ('canto_boca', (m(27.4, 26.2), m(-68.2, -67.8), 86), (3.4, 3.4, 8), m(-2.0, -1.7)), ('modiolo', (m(34.5, 33.5), -69.5, 82), (m(9, 6), m(10, 8), 9), m(.4, .6)), ('sob_labio', (0, -85, 95), (12, 7, 11), m(-1.5, -.9)), ('mento_lado', (25, -94, 78), (9, 9, 12), m(0, 0)), ('mento_canto', (m(13, 9.5), m(-102, -99), 90), (8, 7, 10), m(1.2, .7)), ('mento_cova', (0, -98, 94), (4.5, 6.5, 9), m(-1.6, -.4)),
        ('covinha_philtro', (0, -55, 100), (3.4, 9, 9), m(-1.2, -.95)), ('philtro_borda', (5.2, -56, 100), (8, 2.8, 9), m(.75, .55), (0.12, 1, 0)), ('raiz', (0, 7, 92), (9, 7, 9), -.8), ('raiz_lado', (13, 2, 84), (6, 8, 8), -2.2),
        ('sob_queixo_mole', (0, m(-122, -112), m(58, 53)), (24, 16, m(22, 20)), m(5.5, 9.3)), ('nuca', (0, -50, -76), (26, 14, 18), -1), ('occipital', (0, 6, -100), (30, 22, 20), 1.5), ('angulo', (52, m(-63, -67), 14), (m(13, 15), m(12, 14), 16), m(.8, 1.2)), ('sob_queixo', (20, -116, 50), (24, 14, 14), m(-1.5, -.5), (0, 0, 1)), ('fossa_ext', (0, m(-178, -181), m(30, 24.5)), (9, 10, 12), m(-5.5, -4.5)), ('supraclav', (46, -168, -6), (24, 10, 16), -4)]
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
    """A head ready to be asked: campo(points), assenta(points), malha(step)."""
    def __init__(s, H):
        L = lib(); s.H = H; P = np.array([H['P'].get(n, 0) for n in NOMES], F32); L.poe_par(_p(P), _l(len(P))); s.e = H['P']['escala']
        for i, n in enumerate(TABS):
            k = H['T'][n]; x = np.array(sorted(k), float); v = np.array([k[q] for q in sorted(k)], float); fn = PchipInterpolator(x, v) if n.startswith(('labio', 'boca_v', 'boca_c', 'bolsa', 'prega', 'palpebra')) else CubicSpline(x, v, bc_type='natural') if len(x) > 2 else PchipInterpolator(x, v); q = np.linspace(x[0], x[-1], 1600)
            if n.startswith(('labio', 'boca', 'palpebra', 'prega', 'bolsa')) and not n.startswith('labio'): fn = Akima1DInterpolator(x, v)
            y = fn(q) + sum(a * np.exp(-((q - c) / w) ** 2) for c, a, w in H['G'].get(n, []))
            if n.startswith('labio'): w = 24; y = np.convolve(np.pad(y, w, mode='edge'), np.hanning(2 * w + 1) / np.hanning(2 * w + 1).sum(), 'valid')
            y = y.astype(F32); L.poe_tab(_l(i), _f(q[0]), _f(q[1] - q[0]), _l(len(q)), _p(y))
        s.bolas(H['B']); L.poe_linhas(_l(0)); L.poe_manto(None, _f(0), _f(0), _f(0), _f(0), _l(0), _l(0), _l(0), None, _l(0), _l(0), _f(0), _f(0)); s.mechas([]); s.linhas(H['L'])

    def bolas(s, B):
        r = []
        for nome, c, raios, h, d in B:
            c = np.array(c, float); out = nrm(np.array([c[0], c[1] * .5, c[2]])) if abs(c[0]) + abs(c[2]) > 1 else np.array([0, 1., 0]); a = np.array(d, float); a = nrm(a - out * (a @ out)); b = np.cross(out, a); M = np.stack([a / raios[0], b / raios[1], out / raios[2]]); k = s.H['lado'].get(nome, 0.); meio = .5 if abs(c[0]) < 1e-6 else 1.; r.append(np.r_[c, M.ravel(), h * meio * (1 + k), h * meio * (1 - k)])
        r = np.array(r, F32).reshape(-1, 14); lib().poe_bolas(_p(r), _l(len(r)))

    def pousa(s, p, voltas=6):
        """Points (mm of the master) onto the skin along the way they are nearest; with the way out."""
        q = np.ascontiguousarray(np.asarray(p, float) * s.e, F32); n = np.zeros_like(q); lib().assenta(_p(q), _l(len(q)), _p(n), _l(voltas), _f(.8)); return q.astype(float) / s.e, n.astype(float)

    def frente(s, xy, z0=130., z1=20.):
        """The first skin met coming from the front at (x, y)."""
        xy = np.asarray(xy, float); z = np.linspace(z0, z1, int((z0 - z1) / .5) + 1); q = np.stack([np.repeat(xy[:, 0], len(z)), np.repeat(xy[:, 1], len(z)), np.tile(z, len(xy))], 1); d = s.campo(q)[0].reshape(len(xy), -1); i = np.argmax(d < 0, 1); return np.stack([xy[:, 0], xy[:, 1], z[i]], 1)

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
            u = nrm(np.gradient(p, axis=0)); S.append(np.concatenate([p[:-1], p[1:], n[:-1], n[1:], u[:-1], u[1:], r[:-1, None], r[1:, None], h[:-1, None], h[1:, None], t[:-1, None], t[1:, None], np.full((k - 1, 1), i)], 1)); M.append([m.get('sulcos', 0), m.get('fundo', .5), m.get('fase', 0), m.get('k', .8)])
        S = np.ascontiguousarray(np.concatenate(S) if S else np.zeros((0, 25)), F32); M = np.ascontiguousarray(np.array(M).reshape(-1, 4), F32); lib().poe_mechas(_p(S), _l(len(S)), _p(M), _l(len(M)), _f(folga))

    def malha(s, passo=.8, baixo=-318, largo=222, tras=1.5, fino=.62, voltas=6, caixa=None):
        """The skin as a mesh in the game's frame: v (metres), f (quads), n, m (what each point is)."""
        def eixo(trechos):
            r = [trechos[0][0]]
            for a, b, h in trechos: k = max(1, int(round((b - a) / h))); r += list(np.linspace(a, b, k + 1)[1:])
            return np.ascontiguousarray(r, F32)
        g = passo; X = eixo([(-largo, -96, 3.2 * g), (-96, -54, g), (-54, -9, fino * g), (-9, 9, g), (9, 54, fino * g), (54, 96, g), (96, largo, 3.2 * g)]); Y = eixo([(baixo, -215, 2.6 * g), (-215, -122, 1.8 * g), (-122, -88, g), (-88, -52, .75 * g), (-52, -15, g), (-15, 30, fino * g), (30, 62, g), (62, 135, tras * g)]); Z = eixo([(-150, 20, tras * g), (20, 45, 1.2 * g), (45, 57, g), (57, 90, .75 * g), (90, 128, g)])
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
    P['ponta_y'] -= 3.4 * a; P['nariz_sub_y'] -= 2.6 * a; P['asa_y'] -= 2.4 * a; P['asa_a'] += .6 * a; P['asa_x'] += .5 * a; P['boca_y'] -= 6. * a; P['orelha_t'] += .09 * a; P['orelha_lobulo'] += 3.5 * a; P['orelha_y'] -= 1.5 * a
    T['boca_cima'] = {x: v * (1 - .43 * a) for x, v in T['boca_cima'].items()}; T['boca_baixo'] = {x: v for x, v in T['boca_baixo'].items()}; T['boca_vc'] = {x: v * (1 - .32 * a) for x, v in T['boca_vc'].items()}; T['boca_vb'] = {x: v * (1 - .24 * a) for x, v in T['boca_vb'].items()}
    # the brow down over the lid, the lid heavier toward the ear, the opening smaller, the eye deeper
    P['arcada_y'] -= 3.6 * a; P['olho_z'] -= .8 * a; P['olho_inclina'] -= 1.7 * a; P['prega_some'] += 3 * a; P['prega_corte'] += .3 * a; T['palpebra_c'] = {x: v * (1 - .10 * a) - (.7 * a if 6 < x < 14 else 0) for x, v in T['palpebra_c'].items()}; T['palpebra_b'] = {x: v * (1 - .04 * a) for x, v in T['palpebra_b'].items()}
    soma(H, prega_y=[(4, -2.6 * a, 14), (15, -3.4 * a, 9)], prega_v=[(6, 2.1 * a, 14)], bolsa_v=[(-3, 2.6 * q, 11)], bolsa_c=[(-7, .65 * q, 9)], prega_c=[(12, -.55 * a, 8)]); P['bolsa_torta'] += .5 * q
    bola(H, 'tempora', -2.8 * a); bola(H, 'sob_maca', -1.4 * a); bola(H, 'maca_frente', -1.8 * a); bola(H, 'infraorbital', -1.2 * a); bola(H, 'testa_alta', -1.0 * a); bola(H, 'sob_labio', -.2 * a, c=(0, -84 - 5 * a, 94)); [bola(H, n, c=tuple(np.array(next(b for b in H['B'] if b[0] == n)[1]) + [0, -6 * a, 0])) for n in ('canto_boca', 'modiolo')]; [bola(H, n, c=tuple(np.array(next(b for b in H['B'] if b[0] == n)[1]) + [0, -2.5 * a, 0])) for n in ('covinha_philtro', 'philtro_borda')]
    # the jowl, the notch before it, the soft under the chin that opens its angle, the loose skin of the neck
    bola(H, 'papo_lado', c=(43, -101, 50), r=(15, 9.5, 12), h=6.0 * q, dir=(.25, .45, -1)); H['lado']['papo_lado'] = .2; bola(H, 'antes_papo', c=(27, -107, 73), r=(7, 9, 11), h=-2.0 * q); bola(H, 'mento_lado', -2.2 * q); bola(H, 'labio_lado', c=(25.5, -58, 85), r=(13, 6, 10), h=-1.3 * q, dir=(.55, -1, 0)); bola(H, 'cai_maca', c=(42, -58, 72), r=(10, 17, 13), h=2.6 * q, dir=(-.35, 1, 0)); papo = next(b for b in H['B'] if b[0] == 'sob_queixo_mole'); bola(H, 'sob_queixo_mole', 11. * q, c=tuple(np.array(papo[1]) + np.array([0, 1., -8]) * q)); P['mandibula_quina'] += 5 * q
    soma(H, tronco_f=[(-124, 3.5 * a, 15)])
    if q <= 0: return
    # the folds: from the nose to past the mouth, from the corners down
    linha(H, 'nariz_boca', [(18.0, -37), (22.5, -42), (28, -50), (33, -60), (36.4, -71), (38.0, -81), (38, -90)], [.3 * q, 1.0 * q, 1.3 * q, 1.2 * q, .9 * q, .5 * q, 0], [.4 * q, 1.8 * q, 3.1 * q, 3.3 * q, 2.8 * q, 1.6 * q, 0], wv=2.8, wb=11.5, wt=3.6, e=2.6)


def rugas_dele(H, q=1.):
    """The lines of one life, broken and unequal: the brow raised more on one side, the eyes that laughed into the sun."""
    L = lambda n, p, a, lado, b=0., wv=1.5, wb=4.5: linha(H, n, p, a, b, wv=wv, wb=wb, wt=1.6, e=.55, lado=lado)
    def rolo(n, p, a, b, wb=5.):  # the brow raised for forty years: flesh first — a soft roll on each side —, and the groove only where the two rolls meet
        linha(H, n, p, [v * q for v in a], [v * q for v in b], wv=1.5, wb=wb, wt=2.4, e=1.3, lado=2); linha(H, n + '_b', p, 0, [-.75 * v * q for v in b], wv=1.5, wb=wb * .9, wt=2.4, e=1.3, lado=2)
    rolo('testa1', [(-50, 24), (-41, 32), (-30, 37), (-18, 36.5), (-7, 33), (1, 33)], [0, .4, 1.1, 1.3, .7, 0], [0, .6, 1.1, 1.0, .6, 0]); rolo('testa1b', [(4, 37), (14, 39.5), (26, 41.5), (37, 38), (46, 30)], [0, .8, 1.3, .7, 0], [0, .7, 1.2, .8, 0])
    rolo('testa2', [(-33, 46), (-22, 50), (-10, 49), (-1, 46.5)], [0, 1.1, .8, 0], [.2, 1.0, .8, 0]); rolo('testa2b', [(2, 49), (13, 49.5), (24, 53), (34, 51)], [0, .5, 1.0, 0], [0, .6, 1.0, .2]); rolo('testa3', [(-16, 61), (-5, 59), (8, 58.5), (16, 60)], [0, .5, .7, 0], [0, .6, .7, 0])
    linha(H, 'cenho', [(-10.5, 26.5), (-9.2, 20), (-7.0, 14.5)], [0, 1.4 * q, .2 * q], [0, -1.1 * q, -.6 * q], wv=1.7, wb=4.2, wt=2, e=1.0, lado=2); linha(H, 'cenho2', [(9, 21), (7.8, 16.5), (7, 12)], [0, .9 * q, 0], [0, .9 * q, 0], wv=1.6, wb=4.2, wt=2, e=1.0, lado=2); L('raiz1', [(-9, 3.5), (-1, 5.2), (6, 3.6)], [0, .45 * q, 0], 2, .2, 1.4)
    for i, (p, a) in enumerate((([(51, 4.0), (55, 6.2), (59, 10.5)], .34), ([(52, -.8), (57, -1.6), (61.5, -4)], .42), ([(50.5, -5), (54.5, -8.5), (57.5, -13.5)], .30))): L('pe%d' % i, p, [.2 * q] + [a * q] * (len(p) - 2) + [0], 0, .25, 1.35, 3.2)
    L('bolsa_fora', [(17.5, -11), (22, -18), (30, -23.5), (40, -25)], [.2 * q, .8 * q, .5 * q, 0], 0, .3, 2.6, 6)
    [L('labio_%d' % i, [(x, y), (x * 1.06, y - 4), (x * 1.13, y - 8)], [0, f * q, .5 * f * q], 2, 0, 1.0, 2) for i, (x, y, f) in enumerate(((-9, -58, .26), (-15.5, -59.5, .3), (12.5, -58, .3), (19, -61, .22)))]
    L('mento', [(-15, -87.5), (0, -86), (14, -88)], [0, .7 * q, 0], 2, 0, 1.6, 4)
    linha(H, 'colar1', [(-46, -118, 20), (-27, -127, 34), (-6, -131, 44), (14, -129, 42)], [0, .7 * q, .6 * q, 0], .5, wv=2.4, wb=7, wt=2.4, e=1.6, lado=2); linha(H, 'colar2', [(4, -147, 36), (22, -143, 30), (42, -133, 16)], [0, .6 * q, 0], .4, wv=2.4, wb=7, wt=2.4, e=1.6, lado=2)
    linha(H, 'corda', [(8.5, -117, 46), (10, -133, 41), (14, -150, 31), (19, -163, 24)], [-.6 * q, -2.9 * q, -2.4 * q, 0], 0, wv=2.6, e=2.4, lado=2); linha(H, 'corda2', [(-9, -119, 46), (-12, -134, 40), (-17, -148, 30)], [-.5 * q, -2.3 * q, 0], 0, wv=2.6, e=2.4, lado=2)


def cordoes(H, alto):
    """The two cords of the neck, from the bone behind the ear to the pit, and the quiet hollow before each."""
    sobe = H['P']['ombros_sobem']
    for l in (1, -1):
        linha(H, 'ecm%d' % l, [(58 * l, -44, -16), (53 * l, -72, 2), (45 * l, -102, 16), (33 * l, -131, 25), (19 * l, -157 + sobe * .8, 24), (11 * l, -174 + sobe, 23)], [-.2 * alto, -.8 * alto, -.95 * alto, -alto, -alto, -.5 * alto], 0, wv=3.4, e=5.5, lado=2)
        linha(H, 'frente_ecm%d' % l, [(37 * l, -102, 30), (25 * l, -128, 36), (14 * l, -152, 32)], [.2 * alto, .5 * alto, 0], 0, wv=4, e=5, lado=2)


def sulcos_asa(H, k=1.):
    """The groove over the wing of the nose and behind it, that dies in the cheek."""
    y = H['P']['asa_y'] + 37.; x = H['P']['asa_x'] - 11.
    linha(H, 'asa', [(17.4 + x, -33.5 + y), (19.0 + x, -37.5 + y), (18.8 + x, -42 + y), (16.8 + x, -45.5 + y)], [0, .4 * k, .35 * k, 0], 0, wv=2.2, e=1.8)


def dobras(lista, ate=420):
    """The table of the folds, from the list (where it stands out most, how much, how long it swells above, how short it falls below)."""
    x = np.arange(-20., ate, 1.5); y = 0 * x
    for c, h, sobe, cai in lista: u = np.where(x < c, (c - x) / sobe, (x - c) / cai); y = np.maximum(y, h * np.where(x < c, np.exp(-u ** 2 * 1.1), np.exp(-u ** 1.6)))
    return dict(zip(x.tolist(), y.tolist()))


def sorriso(H, k):
    """The beginning of a smile, that is felt and not drawn: the corners a little up and in their hollow, the cheek and the lower lid with them."""
    soma(H, boca_meio=[(1.0, 1.0 * k, .32)], boca_cima=[(1.0, 1.0 * k, .3)], boca_baixo=[(1.0, 1.0 * k, .3)], palpebra_b=[(3, .45 * k, 9)]); bola(H, 'maca_frente', 1.0 * k); bola(H, 'canto_boca', -.7 * k); bola(H, 'modiolo', .7 * k); H['P']['boca_l'] += .5 * k


def pessoa(nome):
    if nome == 'um':
        H = mestra(0.); familia(H, 1.); anos(H, 62); rugas_dele(H); sorriso(H, 1.4); cordoes(H, 2.6); sulcos_asa(H, 1.); H['P'].update(giro=-.165, tomba=.045, prega_x=6, prega_ladeira=9, quebra=11, quebra_x=44)
        H['P'].update(toga_h=4.5, toga_barriga=30, toga_x=100, toga_y=-160); H['T']['prega_toga'] = dobras([(15, 9.5, 11, 10), (40, 5, 12, 9), (64, 8, 15, 11), (90, 4.5, 14, 10), (121, 8.5, 20, 12), (165, 5.5, 24, 11), (215, 6.5, 28, 13), (280, 5, 34, 16)]); H['T']['prega_frente'] = dobras([(30, 4.5, 9, 5), (52, 9, 13, 6), (77, 6, 12, 6), (107, 9.5, 18, 9), (146, 7, 18, 10), (190, 5, 20, 10), (240, 5, 22, 12)]); H['T']['prega_costas'] = dobras([(48, 6, 14, 8), (88, 8, 20, 9), (140, 7, 22, 11), (200, 5, 24, 12)]); return H
    H = mestra(1.); familia(H, .56); anos(H, 30); sorriso(H, 1.0); cordoes(H, 1.8); sulcos_asa(H, .6); H['P'].update(giro=.18, tomba=-.05, prega_x=-10, prega_ladeira=-13, quebra=-5, quebra_x=-40, prega_xs=112, prega_vv=.75)
    H['T']['prega_frente'] = dobras([(46, 3.0, 8, 4.5), (61, 4.8, 9, 5), (82, 3.6, 10, 5), (99, 5.4, 11, 6), (124, 4.0, 13, 6), (143, 5.0, 12, 7), (172, 4.0, 16, 8), (205, 4.5, 18, 9), (250, 3.5, 22, 12)]); H['T']['prega_costas'] = dobras([(40, 5, 13, 8), (74, 7, 18, 9), (120, 6, 22, 11), (176, 5, 24, 12)]); return H


# ------------------------------------------------------------------ the hair: masses, then locks, then strands ------------------------------------------------------------------
class SemOrelha:
    """The head without its ears, to lay the hair on the skull and not on them."""
    def __init__(s, C): s.C = C
    def __enter__(s): s.poe(300.)
    def __exit__(s, *a): s.poe(s.C.H['P']['orelha_x'])
    def poe(s, x): P = dict(s.C.H['P'], orelha_x=x); q = np.array([P.get(n, 0) for n in NOMES], F32); lib().poe_par(_p(q), _l(len(q)))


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


BORDA_DELE = {0: 78, 9: 81, 20: 92, 33: 92, 46: 77, 57: 52, 68: 31, 76: 8, 82: -7, 86: -4, 91: 24, 108: 21, 122: -14, 138: -42, 160: -60, 180: -63}  # round the head (degrees from the front): how low his hair comes (mm)


def curto(C, seed=3, ralo=1.):
    """His: short and thinning. First the mass — a low smooth coat born from nothing at the hairline —, on it two beds of comma locks lying in it (their middle line ON the coat, so that each is
    a soft back and not a leaf laid on top), that turn round one whorl, fall at the nape and come forward at the temples; over the forehead a few unequal ones cross."""
    r = np.random.default_rng(seed); borda = BORDA_DELE; redemoinho = np.array([-9., 104, -58]); ms = []
    def semeia(n): D = nrm(np.array([[math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)] for y, a in ((1 - 1.75 * (i + .5) / n, 2.399963 * i) for i in range(n))])); return D * np.array([84, 96, 106]) + np.array([0, 26, -8])
    def rumo_de(curva, atras):
        def rumo(q, n_, t):
            d = nrm(q - redemoinho); lado = np.clip((78 - q[:, 1]) / 50, 0, 1) * np.clip((q[:, 2] + 45) / 50, 0, 1); d = d + np.stack([0 * lado, -.35 * lado, .75 * lado], 1) + np.array([0, -.9, 0]) * atras[:, None] * .8; franja = np.clip((q[:, 2] - 45) / 25, 0, 1); d = d + np.stack([.45 * franja, 0 * franja, 0 * franja], 1); d = nrm(d - n_ * (d * n_).sum(1, keepdims=True)); w = np.cross(n_, d); a = curva * (.15 + 1.15 * t ** 1.3); return d * np.cos(a)[:, None] + w * np.sin(a)[:, None]
        return rumo
    with SemOrelha(C):
        for camada, n, comp, larg_, alt_, passo in ((0, 900, 22, 9.5, 2.3, 7), (1, 620, 27, 6.6, 2.7, 12), (2, 330, 32, 7.4, 3.3, 14)):
            p = semeia(n); p, nn = C.pousa(p + r.normal(0, 2.4, p.shape), 8); h = linha_do_cabelo(p, borda) + ruido(p, 26, 5) * 2.5; ok = h > (.5, 1., 4.)[camada]; p, nn, h = p[ok], nn[ok], h[ok]
            m = len(p); curva = ruido(p, 40, 11 + camada) * (.6, 1.0, 1.1)[camada] + r.normal(0, .2, m); baixo = np.clip(h / 18, 0, 1); topo = np.clip((p[:, 1] - 78) / 26, 0, 1) * np.clip((p[:, 2] + 62) / 40, 0, 1); atras = np.clip((-p[:, 2] - 20) / 40, 0, 1); L = comp * r.uniform(.75, 1.3, m) * (.62 + .38 * baixo) * (1 - .35 * atras * (1 - baixo))
            Q, N = anda(C, p, rumo_de(curva, atras), L, passo); t = np.linspace(0, 1, passo); larg = np.interp(t, [0, .2, .5, .8, 1], [.6, .9, 1, .74, .22]) * larg_; alt = np.interp(t, [0, .3, .65, 1], [.45, .95, 1.0, .22]) * alt_; sobe = np.interp(t, [0, .5, .8, 1], [.2, .75, .7, .25]) * (0, 1.1, 2.0)[camada]
            for i in range(m):
                g = r.uniform(.75, 1.28) * ralo; f = (.35 + .65 * baixo[i]) * (1 - .30 * topo[i]); ms.append(dict(p=Q[:, i] + N[:, i] * (sobe * f * r.uniform(.6, 1.35))[:, None], n=N[:, i], r=larg * g * (.75 + .25 * baixo[i]), h=alt * f * r.uniform(.85, 1.15), sulcos=(0, 2.3, 2.5)[camada], fundo=.8, fase=r.random(), k=(2.4, .9, .8)[camada]))
        # the few that fall over the forehead, crossing
        p = np.array([(-25, 91, 58), (-16, 90, 61), (-6, 88, 64), (4, 89, 64), (13, 89, 63), (22, 91, 59)], float); L = np.array([23, 16, 27, 19, 25, 15.]); vira = np.array([.7, -.3, .5, -.5, .8, .2]); Q, N = anda(C, C.pousa(p, 8)[0], lambda q, n_, t: np.stack([.15 + vira * (1.3 * t - .2), 0 * vira - .8, 0 * vira + .5], 1), L, 12); t = np.linspace(0, 1, 12)
        for i in range(len(p)): ms.append(dict(p=Q[:, i] + N[:, i] * np.interp(t, [0, .4, 1], [1.2, 1.5, .1])[:, None], n=N[:, i], r=np.interp(t, [0, .25, .6, 1], [3.5, 5.2, 4.2, .7]), h=np.interp(t, [0, .3, .7, 1], [1.8, 2.2, 1.5, .3]), sulcos=2.2, fundo=.7, fase=r.random(), k=.8))
    return ms


def fita(P0, n, k):
    """A smooth line through control points, k points."""
    P0 = np.asarray(P0, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))]; return CubicSpline(t, P0)(np.linspace(0, t[-1], k))


GUIAS = [  # her strands, from the hairline to the back: the way of each from the parting to the knot
    [(.3, 57, 80), (18, 56, 79), (40, 42, 71), (60, 20, 54), (71, 7, 29), (76, 5, 2), (77, 0, -26), (66, -13, -58), (42, -30, -82), (12, -38, -92)],
    [(.3, 86, 64), (26, 81, 60), (52, 61, 47), (70, 38, 27), (78, 24, 2), (80, 17, -26), (73, 4, -56), (54, -14, -82), (32, -28, -94), (11, -35, -98)],
    [(.3, 101, 40), (28, 97, 36), (56, 80, 20), (74, 56, 2), (81, 38, -20), (79, 23, -46), (67, 7, -72), (46, -10, -93), (27, -24, -100), (9, -31, -102)],
    [(.3, 113, 8), (30, 108, 2), (59, 89, -10), (76, 63, -24), (80, 42, -44), (72, 23, -66), (56, 6, -86), (38, -8, -99), (22, -20, -104), (7, -27, -106)],
    [(.3, 114, -26), (29, 108, -32), (56, 88, -44), (71, 62, -58), (69, 40, -72), (58, 22, -87), (43, 7, -98), (28, -6, -105), (16, -16, -108), (5, -24, -108)],
    [(.3, 105, -58), (22, 99, -62), (42, 81, -72), (52, 60, -84), (48, 41, -94), (38, 24, -101), (27, 10, -106), (17, -2, -109), (9, -13, -110), (3, -22, -109)],
    [(.3, 92, -78), (13, 87, -82), (25, 73, -90), (31, 57, -97), (29, 41, -102), (23, 26, -106), (16, 12, -109), (10, 0, -110), (5, -12, -110), (2, -22, -109)],
    [(.3, 80, -88), (2, 74, -92), (3.5, 63, -97), (4.5, 51, -102), (4.5, 38, -106), (4, 25, -108), (3.5, 12, -110), (3, 0, -110), (2, -12, -110), (1, -22, -109)]]


def risco(r, x, periodo, solto=.35):
    """Strands side by side, none as wide as the next: 0 in the cut between two, 1 on the back of each. x in mm across them."""
    b = np.cumsum(periodo * r.uniform(1 - solto, 1 + solto, int(400 / periodo) + 8)) - 60; i = np.clip(np.searchsorted(b, x) - 1, 0, len(b) - 2); u = np.clip((x - b[i]) / (b[i + 1] - b[i]), 0, 1); return np.sqrt(np.maximum(1 - (2 * u - 1) ** 2, 0)), i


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
    ms_ = np.linalg.norm(np.gradient(q, a, axis=0), axis=-1); s = np.linspace(S0, S1, ns); t = np.linspace(0, 1, nt); from scipy.interpolate import RectBivariateSpline as RB; fino = RB(a, np.linspace(0, 1, b), gaussian_filter(ms_, (3, 2)), kx=2, ky=2)(s, t); D = np.cumsum(np.where(s[:, None] >= 0, fino, 0), 0) * (s[1] - s[0]); D = np.where(s[:, None] < 0, s[:, None] * 120, D); S, T = np.meshgrid(s, t, indexing='ij'); placas = []
    for lado in (0, 1):
        lento = [gaussian_filter(r.normal(0, 1, (ns, nt)), k, mode='nearest') for k in ((90, 60), (60, 45), (30, 90))]; lento = [k / k.std() for k in lento]
        fase = 2 * np.pi * (3.5 * T ** .94 + .55 * S + .09 * np.sin(9 * T + 2 * lado) + .06 * lento[0] + (.17 if lado else 0)); on = np.interp(T, [0, .07, .22, .52, .74, 1], [0, .25, 1, .85, .25, 0]) * np.interp(S, [0, .25, .7, .9], [1, .85, .35, 0]); quieto = 1 - .8 * np.interp(S, [.78, .95], [0, 1]) * np.interp(T, [.25, .6], [1, 0])
        corpo = np.interp(T, [0, .05, .16, .34, .55, .78, 1], [4.2, 6.6, 8.6, 9.6, 7.4, 7.0, 6.]) + np.interp(S, [0, .10, .22, .5, .8, 1], [-3.2, -1.2, .8, 1.6, .6, 0]) * np.interp(T, [0, .4, .8], [1, .8, 0])  # (the crown lifted)
        w = S * 170 + 4.6 * on * np.sin(fase) + 1.6 * lento[1] * np.interp(T, [0, .1, 1], [0, 1, .3])  # (the place across, in mm, of the strand that passes here: it goes to and fro with the wave)
        larg = np.clip(fino / 170, .0, 1.3); limites = np.array([-60, 0, 13, 31, 47, 72, 96, 128, 171]) + (np.array([0, 0, 3, -4, 3, -3, 5, -4, 0]) if lado else 0); i = np.clip(np.searchsorted(limites, w) - 1, 0, 7); u = np.clip((w - limites[i]) / (limites[i + 1] - limites[i]), 0, 1); massa = (1 - np.abs(2 * u - 1) ** 2.4) * np.interp(T, [0, .06, .2, .85, 1], [.15, .5, 1, 1, .7])
        f1, k1 = risco(r, w + .8 * lento[2], 6.2); f2, k2 = risco(r, w + .5 * lento[2], 3.6, .35); alt1 = r.uniform(-1, 1, 500)[k1 % 500]
        h = corpo + 2.9 * massa * quieto * np.minimum(larg * 1.6, 1) + 1.9 * on * np.cos(fase + .5) + quieto * (1.25 * f1 + .35 * alt1) * np.minimum(larg * 1.6, 1) * np.clip((6.2 * larg - 2.7) / 1.8, 0, 1) * np.interp(T, [0, .04, .12], [.45, .9, 1]) + quieto * .62 * f2 * np.clip((3.6 * larg - 2.4) / 1., 0, 1) * np.interp(T, [0, .04, .12], [.45, .9, 1])
        # the edges: at the forehead it is born from the skin, over the ear and behind it the lock is round
        nasce = np.interp(T, [0, .22, .36, .46, .6, 1], [12, 10, 7, 5.5, 6.5, 6]); borda = 1 - np.exp(-np.maximum(D + .9 * (f2 - .5) * np.interp(T, [0, .4], [1, 0]), 0) / nasce); h = np.where(S < 0, -1.5 + S * 60, (h + .3) * borda - .3 - 1.2 * np.exp(-np.maximum(D, 0) / .8))
        placas.append(gaussian_filter(h, (1.2, .8)))
    return grade.astype(F32), p0, passo, np.array(placas, F32), S0, S1


def preso(C, seed=8):
    """Hers: the sheet, the knot low at the nape, and what escaped."""
    r = np.random.default_rng(seed + 1); g, p0, passo, pl, S0, S1 = penteado(C, seed); g, pl = np.ascontiguousarray(g), np.ascontiguousarray(pl); lib().poe_manto(_p(g), _f(p0[0]), _f(p0[1]), _f(p0[2]), _f(passo), _l(g.shape[2]), _l(g.shape[1]), _l(g.shape[0]), _p(pl), _l(pl.shape[1]), _l(pl.shape[2]), _f(S0), _f(S1)); ms = []
    with SemOrelha(C): q, n = C.pousa(np.array([[1.5, -33., -125.]]), 9)
    ez = nrm(np.array([.04, -.34, -1.])); c = q[0] + ez * 6; ex = nrm(np.cross([0, 1., 0], ez)); ey = np.cross(ez, ex)
    # the knot: a rope of two strands, twisted, wound once and a half on itself, its end tucked under
    t = np.linspace(0, 1, 90); a = 2.6 + 2 * math.pi * 1.72 * t; R = np.interp(t, [0, .5, .8, 1], [20.5, 18.6, 9.5, 3.4]) + .8 * np.sin(5.1 * t + 1); z = np.interp(t, [0, .10, .45, .62, .85, 1], [-7, 0, 1.6, 4.0, 5.2, 1.0])
    e1 = ex * (np.cos(a) * 1.04)[:, None] + ey * (np.sin(a) * .96)[:, None]; eixo = c + e1 * R[:, None] + ez * z[:, None]
    for j in range(2):
        b = a * 1.9 + j * math.pi; g = np.interp(t, [0, .1, .7, 1], [.7, 1, .9, .55]); q = eixo + (e1 * np.cos(b)[:, None] + ez * np.sin(b)[:, None]) * (4.4 * g)[:, None]; n = nrm(q - eixo + ez * 2.2); ms.append(dict(p=q, n=n, r=7.8 * g * (1, .92)[j], h=6.8 * g * (1, .92)[j], sulcos=4.0, fundo=.95, fase=r.random(), k=.45))
    t = np.linspace(0, 1, 6); ms.append(dict(p=c + ez * (t * 17 - 14)[:, None], n=np.tile(ey, (6, 1)), r=np.linspace(21, 13, 6), h=np.linspace(20, 12, 6), sulcos=0, k=1.5))
    # what escaped: at each temple one soft lock that leaves the edge, goes out and comes back in a long S before the ear; at the nape the down that never reaches the knot
    for lado, base, L, vira, larg in ((1, (69, 14, 25), 47, 1., 3.3), (-1, (69, 13, 24), 38, 1.15, 3.2), (1, (33, -30, -80), 19, .5, 2.6), (1, (24, -34, -86), 15, .3, 2.2), (-1, (31, -31, -81), 21, .5, 2.6), (-1, (21, -35, -87), 14, .2, 2.2)):
        q, n = anda(C, np.array([base], float) * [lado, 1, 1], lambda q, n, u: np.array([[0, -1., -.05]]) + np.cross(n, [[0, -1., 0]]) * lado * vira * np.interp(u, [0, .25, .62, .85, 1], [-.6, -.35, 1.0, .2, -1.1]), [L], 26); q, n = q[:, 0], n[:, 0]; t = np.linspace(0, 1, 26); ms.append(dict(p=q + n * np.interp(t, [0, .3, 1], [-1.2, .2, .1])[:, None], n=n, r=np.interp(t, [0, .3, .7, 1], [1.1, 1, .72, .16]) * larg, h=np.interp(t, [0, .3, .75, 1], [1.3, 1.7, 1.2, .2]), sulcos=1.7, fundo=.55, fase=.2, k=1.8))
    return ms


def sobrancelha(C, seed, eixo, grosso=1., alto=1., n=74, treme=1.):
    """The brow: not a strip, but strokes that grow out of the bone — steep at the nose, lying down along the ridge, the upper ones coming down to meet the lower — and that thin out to
    nothing at every edge. eixo: where its middle runs (x, y)."""
    r = np.random.default_rng(seed); ms = []; eixo = np.array(eixo, float); Y = CubicSpline(eixo[:, 0], eixo[:, 1])
    for lado in (1, -1):
        t = np.clip((np.arange(n) + r.random(n)) / n, 0, 1) ** .95; o = ((np.arange(n) * .618034 + r.random()) % 1) * 2 - 1; x = eixo[0, 0] + (eixo[-1, 0] - eixo[0, 0]) * t; meia = np.interp(t, [0, .12, .45, .8, 1], [2.6, 3.6, 3.1, 1.7, .4]) * grosso
        a = np.radians(np.interp(t, [0, .10, .35, .7, 1], [84, 62, 30, -2, -24]) - o * 17 + r.normal(0, 6, n) * treme); d = np.stack([np.cos(a) * lado, np.sin(a), 0 * a], 1); L = np.interp(t, [0, .2, .7, 1], [6, 9, 8.5, 6]) * r.uniform(.85, 1.2, n)
        p = C.frente(np.stack([(x - .30 * L * np.abs(np.cos(a))) * lado, Y(x) + o * meia - .35 * L * np.sin(a) + lado * .4], 1)); Q, N = anda(C, p, lambda q, n_, u: d + np.array([lado * .3 * u, -.28 * u, 0]), L, 8); u = np.linspace(0, 1, 8); forte = (1 - .55 * np.abs(o) ** 2) * np.interp(t, [0, .10, .8, 1], [.55, 1, .9, .5])
        for i in range(n): h = alto * forte[i] * r.uniform(.8, 1.15); ms.append(dict(p=Q[:, i] + N[:, i] * (np.interp(u, [0, .45, .8, 1], [-.9, .0, .05, -.45]) * h)[:, None], n=N[:, i], r=np.interp(u, [0, .35, .7, 1], [.5, 1.05, .9, .25]) * grosso ** .3, h=np.interp(u, [0, .4, .75, 1], [.4, 1., .8, .3]) * h, sulcos=0, k=.45))
    return ms


def veste(C, nome, cabelo=True):
    if not cabelo: global curto, preso; g = (curto, preso); curto = preso = lambda C: []; veste(C, nome); curto, preso = g; return
    C.H['P']['cabelo_preso'] = nome == 'dois'
    ms = curto(C) + sobrancelha(C, 2, [(9.5, 10.5), (17, 12.6), (27, 14.8), (37, 15.2), (46, 11.8), (53, 6)], 1.12, .85, 84, 1.5) if nome == 'um' else preso(C) + sobrancelha(C, 4, [(10.5, 15.4), (18, 17.6), (28, 20.6), (38, 22.3), (46.5, 20.2), (53, 15.4)], .72, .55, 62, .8)
    C.mechas(ms)


PELE, OLHO, CABELO, PANO = range(4)
CORES = np.array([(.40, .375, .35), (.40, .375, .35), (.30, .28, .26), (.40, .375, .35)])
def cores(p, m):
    """The clay of each point (p in mm of the master): the strokes of the brow stay nearly the skin's own."""
    c = CORES[m].copy(); b = (m == CABELO) & (np.abs(p[:, 0]) < 57) & (p[:, 1] < 30) & (p[:, 1] > 0) & (p[:, 2] > 55); c[b] = CORES[PELE] * .95; return c.astype(F32)
def modelo(M, e=1.): return dict(v=M['v'].astype(F32), f=M['f'], n=M['n'], c=cores((M['v'] - [0, OLHOS_Y, 0]) * 1000 / e, M['m']))


def inteiras(v, f, m, ao_menos=400):
    """Without the crumbs: what does not touch the head is not of it."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    a = f.ravel(); b = np.roll(f, -1, 1).ravel(); k, l = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(len(v), len(v))), directed=False); fica = np.bincount(l)[l] >= ao_menos; novo = np.cumsum(fica) - 1; return v[fica], novo[f[fica[f[:, 0]]]], m[fica]


def trama():
    """The weaver of the net (trama.c), compiled once."""
    global _TRAMA
    if _TRAMA is None:
        c = open(os.path.join(AQUI, 'trama.c')).read(); base = os.path.join(tempfile.gettempdir(), 'trama-' + hashlib.md5(c.encode()).hexdigest()[:10])
        if not os.path.exists(base + '.so'): open(base + '.c', 'w').write(c); subprocess.run(['cc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', base + '.c', '-o', base + '.t', '-lm'], check=True); os.replace(base + '.t', base + '.so')
        _TRAMA = ctypes.CDLL(base + '.so'); _TRAMA.trama_junta.restype = _TRAMA.trama_vira.restype = _l
    return _TRAMA


_TRAMA = None


def fio(p, m, P):
    """How long a thread of the net may be at each place (mm, before they are all scaled to the count): short where the form is small, long where it is quiet."""
    X, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; L = np.where(z > 20, 1.05, 1.5); L = np.where(y < -122, 1.7, L); perto = lambda c, r, menor: np.minimum(L, menor + (3 - menor) * np.clip(np.sqrt((((np.stack([X, y, z], 1) - c) / r) ** 2).sum(1)) - 1, 0, 1))
    L = perto((32, 1, 76), (22, 13, 22), .39); L = perto((32, 17, 78), (24, 10, 20), .62); L = perto((0, -34, 100), (20, 26, 30), .72); L = perto((0, -68, 95), (31, 15, 26), .62); L = perto((74, -14, -10), (18, 38, 30), .82)
    L = np.where(m == CABELO, np.where(y < 27, np.where(z > 62, .55, .80), .80), L); L = np.where((m == CABELO) & (P.get('cabelo_preso', 0) > 0) & (z < -25) & (y < 52), .62, L); L = np.where((m == CABELO) & (P.get('cabelo_preso', 0) > 0) & (z > 0) & (y < 14), .5, L)  # (hers: the strands draw together toward the knot; the lock on the temple)
    L = np.where(m == PANO, np.where((z > -45) & (y > -275) & (X < 150), 1.2, 2.5), L); L = np.where((m != CABELO) & (y < -142) & (y > -182) & (X < 95), 1.2, L); corte = P['busto_y'] + P['ombros_sobem'] + P['busto_sobe'] * (X / 200) ** 2 + .10 * np.maximum(-z - 20, 0); L = np.where((y < -200) & (np.abs(y - corte) < 7), 1.3, L); return L


def tece(C, v, f, m, teto, nome, voltas=9):
    """The net woven again: even threads, as many as the ceiling allows, and every point laid back on the true skin."""
    T = np.ascontiguousarray(np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]), np.int32); p = (v - [0, OLHOS_Y, 0]) * 1000 / C.e; L = fio(p, m, C.H['P']); W = trama()
    ar = .5 * np.linalg.norm(np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]), axis=1); quantos = (ar / (.433 * L[T].mean(1) ** 2)).sum(); L = L * math.sqrt(quantos / teto) * .97; q = np.ascontiguousarray(p, F32); L = np.ascontiguousarray(L, F32); W.trama_poe(_p(q), _p(L), _l(len(q)), _p(T), _l(len(T)))
    for i in range(voltas):
        for _ in range(3 if i < 3 else 1): W.trama_junta(_f((.6, .74)[i] if i < 2 else .8))
        W.trama_vira(); W.trama_troca(_p(q), _l(0)); vivos = np.unique(tri(W, T)); r, n = C.pousa(q[vivos], 1); nn = np.zeros_like(q); nn[vivos] = n; q[vivos] = r; W.trama_troca(_p(q), _l(1)); W.trama_alisa(_p(nn), _f(.55 if i < voltas - 1 else .3))
    W.trama_troca(_p(q), _l(0)); W.trama_da(_p(T)); T = T[T[:, 0] >= 0]; u, inv = np.unique(T, return_inverse=True); r, _ = C.pousa(q[u], 2); longe = np.linalg.norm(r - q[u], axis=1) > .5; r[longe] = q[u][longe]; return r, inv.reshape(-1, 3).astype(np.int32)


def tri(W, T): t = np.zeros_like(T); W.trama_ve(_p(t)); return t[t[:, 0] >= 0]


def faz(nome, passo=.62, teto=390000, cabelo=True):
    """One of the two, ready for the studio: v, f, n, c."""
    C = Cabeca(pessoa(nome)); veste(C, nome, cabelo); M = C.malha(passo); v, f, m = inteiras(M['v'], M['f'], M['m']); q, f = tece(C, v, f, m, teto, nome)
    _, n = C.pousa(q, 0); d, m = C.campo(q)
    if nome == 'um' and cabelo: m = np.where((m == PELE) & (q[:, 1] > 36) & (linha_do_cabelo(q, BORDA_DELE) > 6), CABELO, m)  # (the scalp seen between two locks is dark with roots)
    return dict(v=(q * C.e / 1000 + [0, OLHOS_Y, 0]).astype(F32), f=f, n=n.astype(F32), c=cores(q, m))


if __name__ == '__main__':
    pasta = sys.argv[1] if len(sys.argv) > 1 else '.'; quem = [a for a in sys.argv[2:] if a in ('um', 'dois')] or ['um', 'dois']; k = dict(a.split('=') for a in sys.argv[2:] if '=' in a)
    for q in quem: t = time.time(); M = faz(q, float(k.get('passo', .62)), int(k.get('teto', 390000)), int(k.get('cabelo', 1))); np.savez_compressed(os.path.join(pasta, q + '.npz'), **M); print(q, len(M['v']), 'points', len(M['f']), 'triangles', round(time.time() - t, 1), 's', flush=True)
