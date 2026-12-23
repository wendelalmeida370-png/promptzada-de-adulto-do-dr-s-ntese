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
             glabela_y=13, glabela_z=m(82.3, 80.5), arcada_y=m(17, 21), arcada_z=m(77.2, 78), maca_x=m(44, 43.5), maca_y=m(-22, -20), maca_z=m(60, 60.5), maca_l=m(57, 54), maca_r=m(11, 12), maca_junta=m(20, 27), borda_x=m(55, 53), borda_k=m(9, 18),
             queixo_y=m(-99, -95.5), queixo_z=m(79, 74.5), queixo_l=m(23, 13),
             olho_x=32 / m(1, .975), olho_z=m(67.5, 66.8), olho_r=12.6 / m(1, .97), olho_torto=.35, orbita_giro=.30, orbita_l=m(22, 22.5), orbita_a=m(15.5, 15.6), orbita_f=m(15, 13),
             palpebra_giro=.2, palpebra_e=2.0, olho_canto=2.8, olho_inclina=m(.9, 1.7), olho_desigual=.03, prega_some=m(9, 8), prega_corte=1., canto_i=m(15.6, 16.4), canto_o=m(15.7, 17.3), iris_r=6.25 / m(1, .955), pupila_r=3.1, olhar_x=.05, olhar_y=-.01,
             ponta_y=m(-38.5, -35.7), ponta_z=m(113.7, 114.6), ponta_r=m(9.5, 8.2), ponta_l=m(8.2, 6.), ponta_d=m(4., 3.1), ponta_dr=m(7., 5.6), nariz_sub_y=m(-44.8, -42.4), nariz_sub_z=m(99.3, 96.5), asa_x=m(11.4, 10.7), asa_y=m(-39.5, -38), asa_z=m(97, 95.5), asa_e=m(4.8, 4.0), asa_a=m(7.2, 6.6), narina_x=m(6.6, 6.1), narina_z=4.4, narina_giro=.30, narina_e=m(3.2, 2.9), narina_l=m(6.6, 6.0),
             boca_y=m(-68.2, -67.9), boca_l=m(26.5, 25.3), boca_torta=.4, boca_sobe=.5, sulco_mento=8.5,
             orelha_t=1., orelha_l=m(1.1, 1.16), orelha_x=m(70, 69), orelha_y=-15, orelha_z=-1, orelha_abre=.42, orelha_tomba=.30, orelha_lobulo=0,
             ecm_r=m(8.5, 4.6), ecm_x=m(57, 51), ecm_k=m(7, 14), laringe_y=-146, laringe_z=m(39, 16), fossa_y=m(-200, -205), fossa_z=m(21, 17), pescoco_junta=m(10, 12), ombros_sobem=m(18, 15), pele_fina=m(.09, .05),
             gola_y=m(-172, -178), gola_z=-28, gola_l=m(92, 84), gola_a=m(58, 56), gola_f=m(78, 74), pano_e=2.6, pano_peito=m(24, 32), busto_l=m(196, 178),
             torto_x=.9, torto_y=.7, cabelo_junta=.8)
    T = dict(  # y: the front, the back, the half width, where it is widest, how square
        rosto_f={-150: 80, -125: 88, -112: m(91, 88.5), -98: m(93, 90.5), -84: m(91.5, 90.5), -70: 94.5, -55: 95, -45: 92.5, -30: 87, -15: 84.5, 0: 85, 12: 87, 30: 86, 60: 78, 90: 60},
        rosto_b={-150: -10, -100: -15, -70: -25, 0: -45, 60: -60, 90: -60},
        rosto_l={-150: 40, -118: m(48, 43), -98: m(53, 43.5), -80: m(55.8, 49.5), -65: m(58, 55), -45: m(62, 59.5), -25: m(65, 61.5), -10: m(66.5, 63.5), 10: m(66, 64.5), 30: 64, 60: 60, 90: 50},
        rosto_z={-150: 5, -100: 10, -70: 11, -40: 10, -10: 6, 20: 0, 60: -10, 90: -10},
        rosto_n={-150: 1.75, -110: 1.75, -90: 1.78, -70: 1.95, -50: 2.1, -30: 2.3, -10: 2.45, 15: 2.6, 40: 2.4, 90: 2.2},
        # z: the lower border of the jaw
        mandibula={-40: -58, -10: -64, 8: m(-74, -73), 25: m(-87, -85), 45: m(-100, -97), 65: m(-110.5, -105), 80: m(-115, -110), 95: m(-115.5, -111), 120: -112},
        # y: the ridge of the nose, half the width of its back, the slope of its sides
        nariz_z={-50: 118, -39: m(116, 114.7), -30: m(112.5, 110), -18: m(105, 102.5), -6: m(96, 93), 4: m(88.5, 86), 12: m(88.5, 85.5), 20: 84, 27: 74, 40: 50},
        nariz_a={-50: 4.5, -38: 4.2, -30: 3.3, -18: m(4.0, 3.4), -6: m(3.4, 3.0), 4: m(3.8, 3.6), 14: 6, 26: 12, 40: 16},
        nariz_s={-50: .62, -36: .60, -18: .58, 0: .62, 10: .8, 26: 1.2, 40: 1.4},
        # t = |x| over half the mouth: the line, the two borders, how full each lip is, how deep the cut
        boca_meio={0: -.7, .12: -.3, .28: .9, .5: .9, .75: .1, .92: .3, 1.05: .5, 1.5: .5},
        boca_cima={0: m(7.2, 8.6), .10: m(7.6, 8.9), .2: m(8.9, 10.2), .3: m(8.9, 10.2), .5: m(7.0, 8.2), .75: m(3.7, 4.6), .95: .6, 1.05: .0, 1.5: 0},
        boca_baixo={0: m(-10.3, -11.6), .25: m(-10.2, -11.5), .5: m(-8.6, -9.9), .75: m(-5.2, -6.2), .95: -1.4, 1.05: -1, 1.5: -1},
        boca_vc={0: m(.92, 1.08), .3: m(.96, 1.1), .6: m(.8, .9), .85: m(.45, .55), 1.0: .16, 1.2: 0, 1.5: 0}, boca_vb={0: m(.92, 1.22), .3: m(.95, 1.22), .6: m(.82, .92), .85: m(.45, .5), 1.0: .14, 1.2: 0, 1.5: 0},
        boca_corte={0: 1.7, .5: 1.9, .85: m(1.8, 1.5), .97: m(.9, .6), 1.04: .15, 1.1: 0, 1.5: 0},
        # s: 0 the line, 1 the border of the red, 2 the nose (or the fold of the chin)
        labio_cima={0: 0, .10: 2.2, .3: 4.6, .55: 5.6, .8: 5.7, 1.0: 5.45, 1.12: 4.4, 1.35: 3.3, 1.7: 1.6, 2: .5, 2.4: 0, 3: 0},
        labio_baixo={0: 0, .10: 2.3, .3: 5.2, .5: 6.3, .75: 5.9, 1.0: 4.1, 1.12: 3.1, 1.4: 1.2, 1.8: .2, 2.2: 0, 3: 0},
        # across the eye (mm from the pupil, + toward the ear): the two lids, the crease, its fold, the bag
        palpebra_c={-19: -1.2, -15.5: -.7, -13: m(1.1, 1.2), -9: m(3.0, 3.3), -3: m(4.3, 5.0), 2: m(4.3, 5.0), 8: m(3.3, 3.95), 12.5: m(1.5, 2.0), 15.6: m(-.3, .3), 19: m(-2, -1.4)},
        palpebra_b={-19: -1.4, -15.5: -1.7, -12: -3.0, -6: -4.7, 0: m(-5.65, -6.1), 5: m(-5.7, -6.15), 10: m(-4.0, -4.5), 13: -2.2, 15.6: -.4, 19: 1},
        prega_y={-22: 3, -16: 4.8, -10: 7.8, -3: 9.4, 4: 9.3, 10: 7.6, 16: 4.6, 21: 2.4, 28: 0},
        prega_v={-22: 0, -16: .5, -8: 1.0, 0: 1.2, 8: 1.4, 15: 1.2, 21: .5, 26: 0, 30: 0}, prega_c={-22: 0, -17: .2, -10: .8, 0: .9, 10: .8, 16: .4, 22: 0, 30: 0},
        bolsa_y={-22: -5, -14: -8.5, -5: -13, 5: -14, 14: -11, 22: -6}, bolsa_v={-22: 0, -12: .4, 0: .5, 10: .3, 18: 0, 30: 0}, bolsa_c={-22: 0, -16: .3, -10: .5, -2: .3, 8: .05, 18: 0, 30: 0},
        # the neck and the shoulders
        tronco_f={-500: 70, -345: 84, -292: 77, -252: 60, -224: 38, -204: m(24, 20), -182: m(29, 25), -160: m(41, 33), -135: m(45, 37), -110: m(49, 43), -70: 40, -20: 30, 10: 20},
        tronco_b={-500: -110, -345: -128, -252: -128, -202: -116, -172: m(-96, -89), -150: m(-91.5, -85.5), -110: m(-84, -75), -70: m(-76, -71), -40: -72, 10: -60},
        tronco_l={-500: 140, -345: m(165, 160), -292: m(190, 178), -257: m(204, 184), -232: m(194, 172), -214: m(163, 142), -198: m(122, 104), -182: m(97, 81), -164: m(76, 63), -150: m(67.5, 60), -120: m(64, 57), -80: m(61, 54.5), -40: 56, 10: 50},
        tronco_z={-500: -30, -292: -32, -232: -44, -192: -42, -150: -28, -100: -20, 10: -16}, tronco_n={-500: 2.3, -252: 2.3, -192: 2.1, -100: 2.0, 10: 2},
             # the folds of the tunic: how far each stands out, by how deep it hangs (mm) and by the angle round the shoulder
             prega_frente={-20: 0, 6: 0, 24: .4, 33: 3.4, 38: 1.0, 47: .2, 56: 4.6, 62: 1.4, 72: .5, 80: 3.2, 86: .8, 98: .6, 107: 5.0, 115: 1.2, 130: .8, 141: 4.2, 150: .8, 175: 3.5, 190: .5, 220: 3, 240: 0, 400: 0},
             prega_braco={-1.8: 0, -1.3: 2.6, -1.1: .4, -.75: 3.2, -.55: .5, -.2: 3.8, -.02: .8, .3: 3.0, .5: .6, .85: 3.6, 1.05: .6, 1.4: 2.4, 1.8: 0})
    B = [  # lumps: (name, centre, half sizes along [dir, across, out], height, dir)
        ('testa', (26, 48, 80), (26, 20, 22), m(1.0, 1.6)), ('testa_meio', (0, 52, 86), (22, 20, 20), m(.4, .8)), ('testa_alta', (0, 66, 74), (52, 30, 26), m(3.5, 5.5)), ('sobre_arcada', (30, 34, 88), (30, 7, 16), m(-1.4, -.5)),
        ('tempora', (66, 27, 36), (27, 24, 17), m(-3.6, -1.0)), ('sob_maca', (50, -52, 60), (20, 15, 20), m(-3.2, -.6), (.2, 1, 0)), ('maca_frente', (37, -24, 80), (17, 12, 16), m(1.2, 3.8), (1, -.3, 0)),
        ('infraorbital', (24, -19, 82), (15, 6, 14), -1.2, (1, -.45, -.2)), ('canto_osso', (55, 6, 58), (9, 13, 12), m(0, 2.0)), ('bochecha', (47, -45, 62), (27, 22, 20), m(.5, 4.2), (.3, 1, 0)), ('masseter', (56, -56, 20), (24, 14, 14), m(2.0, .6), (-.15, 1, -.2)),
        ('canto_boca', (30.5, -68, 84), (6, 7, 9), -1.5), ('modiolo', (36, -70, 80), (8, 12, 10), .8), ('sob_labio', (0, -84, 95), (17, 5.5, 10), m(-1.8, -1.0)), ('mento_lado', (25, -94, 78), (9, 9, 12), m(-.4, -.6)), ('mento_canto', (12, -104, 90), (8, 7, 10), m(1.2, .4)),
        ('covinha_philtro', (0, -55, 100), (3.4, 9, 9), m(-.8, -.45)), ('philtro_borda', (5.2, -56, 100), (8, 2.8, 9), m(.45, .2), (.12, 1, 0)), ('raiz', (0, 7, 92), (9, 7, 9), -.8), ('raiz_lado', (13, 2, 84), (6, 8, 8), -2.2),
        ('sob_queixo_mole', (0, m(-122, -112), m(58, 53)), (24, 16, m(22, 20)), m(5.5, 9.3)), ('nuca', (0, -34, -84), (26, 14, 18), -2), ('occipital', (0, 6, -100), (30, 22, 20), 1.5), ('sob_queixo', (20, -116, 50), (24, 14, 14), m(-1.5, -.5), (0, 0, 1)), ('fossa_ext', (0, -202, 26), (9, 9, 12), -3.5), ('supraclav', (52, -188, -6), (24, 11, 16), -5)]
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
        s.bolas(H['B']); L.poe_linhas(_l(0)); s.mechas([]); s.linhas(H['L'])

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
            for _ in range(3): c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4; n[1:-1] = (n[:-2] + 2 * n[1:-1] + n[2:]) / 4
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

    def malha(s, passo=.8, baixo=-352, largo=215, tras=1.5, fino=.62):
        """The skin as a mesh in the game's frame: v (metres), f (quads), n, m (what each point is)."""
        def eixo(trechos):
            r = [trechos[0][0]]
            for a, b, h in trechos: k = max(1, int(round((b - a) / h))); r += list(np.linspace(a, b, k + 1)[1:])
            return np.ascontiguousarray(r, F32)
        g = passo; X = eixo([(-largo, -96, 3.2 * g), (-96, -54, g), (-54, -9, fino * g), (-9, 9, g), (9, 54, fino * g), (54, 96, g), (96, largo, 3.2 * g)]); Y = eixo([(baixo, -215, 2.6 * g), (-215, -122, 1.8 * g), (-122, -88, g), (-88, -52, .75 * g), (-52, -15, g), (-15, 30, fino * g), (30, 62, g), (62, 135, tras * g)]); Z = eixo([(-150, 20, tras * g), (20, 45, 1.2 * g), (45, 57, g), (57, 90, .75 * g), (90, 128, g)])
        nf = _l(0); nv = lib().malha(_p(X), _l(len(X)), _p(Y), _l(len(Y)), _p(Z), _l(len(Z)), ctypes.byref(nf)); v = np.zeros((nv, 3), F32); n = np.zeros((nv, 3), F32); m = np.zeros(nv, np.int32); f = np.zeros((nf.value, 4), np.int32); lib().toma(_p(v), _p(n), _p(m), _p(f), _f(1.2 * g))
        return dict(v=v / 1000. + np.array([0, OLHOS_Y, 0]), f=f, n=n, m=m)


def familia(H, k=1.):
    """What the father and the daughter share: the nose with its bump, a deep root, the tip a little low; the broad chin that goes forward. k: how strongly."""
    P = H['P']; soma(H, nariz_z=[(-15, 3.0 * k, 10), (4, -1.6 * k, 6)], nariz_a=[(-15, .5 * k, 8)], rosto_f=[(-100, 1.4 * k, 14)]); P['ponta_y'] -= 1.0 * k; P['queixo_l'] += 3. * k; P['queixo_z'] += 2.6 * k


def anos(H, idade):
    """What the years do: the bone thins, the fat goes down, the skin gives way and folds where the face has moved. Nothing before 25; at 62 all that is written here."""
    a = (idade - 25) / 37.; j = min(a * 3, 1) * .35 + a * .65; P, T = H['P'], H['T']; q = max(0., a - .25) / .75
    # the nose longer and its tip lower, the ear longer, the red of the lips thinner under a longer lip
    P['ponta_y'] -= 3.4 * a; P['nariz_sub_y'] -= 2.6 * a; P['asa_y'] -= 2.4 * a; P['asa_a'] += .6 * a; P['asa_x'] += .5 * a; P['boca_y'] -= 6. * a; P['orelha_t'] += .09 * a; P['orelha_lobulo'] += 3.5 * a; P['orelha_y'] -= 1.5 * a
    T['boca_cima'] = {x: v * (1 - .36 * a) for x, v in T['boca_cima'].items()}; T['boca_baixo'] = {x: v for x, v in T['boca_baixo'].items()}; T['boca_vc'] = {x: v * (1 - .32 * a) for x, v in T['boca_vc'].items()}; T['boca_vb'] = {x: v * (1 - .24 * a) for x, v in T['boca_vb'].items()}
    # the brow down over the lid, the lid heavier toward the ear, the opening smaller, the eye deeper
    P['arcada_y'] -= 2.4 * a; P['olho_z'] -= .8 * a; P['olho_inclina'] -= 1.7 * a; P['prega_some'] += 3 * a; P['prega_corte'] += .3 * a; T['palpebra_c'] = {x: v * (1 - .10 * a) - (.7 * a if 6 < x < 14 else 0) for x, v in T['palpebra_c'].items()}; T['palpebra_b'] = {x: v * (1 - .04 * a) for x, v in T['palpebra_b'].items()}
    soma(H, prega_y=[(4, -2.6 * a, 14), (17, -2.6 * a, 9)], prega_v=[(8, 1.5 * a, 13)], bolsa_v=[(0, 2.1 * q, 12)], bolsa_c=[(-6, .8 * q, 10), (6, .5 * q, 8)])
    bola(H, 'tempora', -2.8 * a); bola(H, 'sob_maca', -.6 * a); bola(H, 'maca_frente', -1.8 * a); bola(H, 'infraorbital', -1.2 * a); bola(H, 'modiolo', 1.2 * a); bola(H, 'testa_alta', -1.0 * a); bola(H, 'sob_labio', -.4 * a)
    # the jowl, the notch before it, the soft under the chin that opens its angle, the loose skin of the neck
    bola(H, 'papo_lado', c=(45, -93, 50), r=(15, 11, 13), h=4.4 * q, dir=(.2, .5, -1)); bola(H, 'antes_papo', c=(29, -105, 70), r=(8, 10, 10), h=-1.5 * q); bola(H, 'cai_maca', c=(38, -52, 76), r=(11, 13, 12), h=2.0 * q, dir=(-.5, 1, 0)); bola(H, 'sob_queixo_mole', 6.5 * q); P['mandibula_quina'] += 5 * q
    soma(H, tronco_f=[(-128, 4.5 * a, 16)])
    if q <= 0: return
    # the folds: from the nose to past the mouth, from the corners down
    linha(H, 'nariz_boca', [(17.2, -37), (22, -42), (27.5, -50.5), (32.5, -60.5), (36, -71), (36.5, -79)], [.3 * q, .9 * q, 1.2 * q, 1.0 * q, .5 * q, 0], [0, 1.4 * q, 2.6 * q, 2.6 * q, 1.5 * q, 0], wv=2.0, wb=10, wt=2.6, e=1.5)
    linha(H, 'canto', [(28.5, -73), (31, -79), (33.8, -86), (36, -93)], [.5 * q, 1.0 * q, .6 * q, 0], [.2, 1.0 * q, .6 * q, 0], wv=1.7, wb=7, wt=1.5, e=1.1)


def rugas_dele(H, q=1.):
    """The lines of one life, broken and unequal: the brow raised more on one side, the eyes that laughed into the sun."""
    L = lambda n, p, a, lado, b=0., wv=1.5, wb=4.5: linha(H, n, p, a, b, wv=wv, wb=wb, wt=1.6, e=.55, lado=lado)
    L('testa1', [(-37, 35), (-24, 39.5), (-10, 38), (2, 35.5), (12, 37)], [0, 1.0 * q, 1.2 * q, 1.0 * q, 0], 2, .5); L('testa1b', [(9, 39.5), (22, 41.5), (36, 38), (45, 32)], [0, 1.1 * q, .9 * q, 0], 2, .5)
    L('testa2', [(-31, 47), (-17, 50), (-3, 47), (10, 47.5), (25, 51), (37, 47.5)], [0, 1.1 * q, .8 * q, 1.2 * q, 1.0 * q, 0], 2, .5); L('testa3', [(-20, 59), (-8, 58), (7, 57), (18, 59.5)], [0, .8 * q, .9 * q, 0], 2, .4); L('testa3b', [(22, 61), (31, 58), (37, 54)], [0, .5 * q, 0], 2, .3)
    L('cenho', [(-5.6, 24), (-6.4, 17), (-5.0, 10), (-6, 5)], [0, 1.4 * q, 1.0 * q, 0], 2, -.6, 1.1); L('cenho2', [(6.6, 20), (7.0, 14), (5.6, 8)], [0, .9 * q, 0], 2, .5, 1.0); L('raiz1', [(-7, 5), (0, 3.4), (7.5, 4.6)], [0, .9 * q, 0], 2, .3, .9)
    for i, (p, a) in enumerate((([(49, 3.4), (54, 6.4), (58.5, 11.5)], .55), ([(50.5, -.6), (56, -.3), (61.5, -1.6)], .7), ([(49.6, -5), (54.5, -8), (58.5, -13.5)], .6), ([(46, -10), (51.5, -14.5), (55, -20)], .45))): L('pe%d' % i, p, [.2 * q, a * q, 0], 0, .3, 1.0, 2.6)
    L('bolsa_fora', [(20, -14), (27, -19.5), (36, -21), (45, -17)], [.1, .5 * q, .5 * q, 0], 0, .4, 1.4, 5)
    L('labio_a', [(-8, -57.5), (-9, -62.5)], [.4 * q, 0], 2, 0, .6, 2); L('labio_b', [(12, -57), (13.4, -63)], [.4 * q, 0], 2, 0, .6, 2)
    L('mento', [(-15, -87.5), (0, -86), (14, -88)], [0, .7 * q, 0], 2, 0, 1.6, 4)
    L('colar1', [(-52, -134, 14), (-28, -141, 36), (0, -145, 48), (28, -140, 36), (52, -131, 14)], [0, .8 * q, 1.0 * q, .8 * q, 0], 2, .5, 1.4, 6); L('colar2', [(-46, -160, 10), (-20, -167, 28), (8, -169, 34), (34, -163, 22)], [0, .7 * q, .8 * q, 0], 2, .4, 1.4, 6)
    linha(H, 'corda', [(9, -124, 52), (10, -145, 42), (13, -170, 32), (17, -190, 24)], [-.4 * q, -1.8 * q, -1.5 * q, 0], 0, wv=3.2, e=2., lado=0)


def sorriso(H, k):
    """The beginning of a smile, that is felt and not drawn: the corners a little up and in their hollow, the cheek and the lower lid with them."""
    soma(H, boca_meio=[(1.0, 1.0 * k, .32)], boca_cima=[(1.0, 1.0 * k, .3)], boca_baixo=[(1.0, 1.0 * k, .3)], palpebra_b=[(3, .45 * k, 9)]); bola(H, 'maca_frente', 1.0 * k); bola(H, 'canto_boca', -.7 * k); bola(H, 'modiolo', .7 * k); H['P']['boca_l'] += .5 * k


def pessoa(nome):
    if nome == 'um': H = mestra(0.); familia(H, 1.); anos(H, 62); rugas_dele(H); sorriso(H, 1.6); return H
    H = mestra(1.); familia(H, .56); anos(H, 30); sorriso(H, 1.0); return H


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


def curto(C, seed=3, ralo=1.):
    """His: short, thin, combed from the crown; little comma locks laid one over the root of the next, scarce where the forehead has gained."""
    r = np.random.default_rng(seed); n = 1750; D = nrm(np.array([[math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)] for y, a in ((1 - 1.75 * (i + .5) / n, 2.399963 * i) for i in range(n))])); p = D * np.array([84, 96, 106]) + np.array([0, 26, -8]); borda = {0: 77, 12: 80, 24: 91, 36: 93, 48: 74, 58: 52, 68: 32, 76: 8, 82: -7, 86: -4, 91: 24, 108: 21, 122: -14, 138: -42, 160: -60, 180: -63}
    redemoinho = np.array([-9., 104, -58])
    with SemOrelha(C):
        p, nn = C.pousa(p + r.normal(0, 1.6, p.shape), 8); h = linha_do_cabelo(p, borda) + ruido(p, 26, 5) * 2.5; ok = h > -1; p, nn, h = p[ok], nn[ok], h[ok]
        topo = np.clip((p[:, 1] - 78) / 26, 0, 1) * np.clip((p[:, 2] + 62) / 40, 0, 1)  # (the thin place: the top and the front)
        keep = r.random(len(p)) > .22 * topo; p, nn, h, topo = p[keep], nn[keep], h[keep], topo[keep]; m = len(p); curva = ruido(p, 34, 11) * .9 + r.normal(0, .28, m); L = (21 + 6 * r.random(m)) * (1 - .10 * topo) * np.clip(.72 + h / 40, .72, 1.)
        atras = np.clip((-p[:, 2] - 20) / 40, 0, 1)
        def rumo(q, n, t):
            d = nrm(q - redemoinho); lado = np.clip((78 - q[:, 1]) / 50, 0, 1) * np.clip((q[:, 2] + 45) / 50, 0, 1); d = d + np.stack([0 * lado, -.35 * lado, .75 * lado], 1) + np.array([0, -.9, 0]) * atras[:, None] * .8; d = nrm(d - n * (d * n).sum(1, keepdims=True)); w = np.cross(n, d); a = curva * (.25 + 1.1 * t); return d * np.cos(a)[:, None] + w * np.sin(a)[:, None]
        Q, N = anda(C, p, rumo, L, 11)
    t = np.linspace(0, 1, 11); larg = np.interp(t, [0, .18, .5, .8, 1], [2.0, 3.7, 4.5, 3.0, .6]); alt = np.interp(t, [0, .3, .7, 1], [1.0, 2.2, 2.5, .8]); sobe = np.interp(t, [0, .5, 1], [-.5, .8, 1.7]); ms = []
    for i in range(m): g = (1 - .38 * topo[i]) * r.uniform(.85, 1.15) * ralo; ms.append(dict(p=Q[:, i] + N[:, i] * (sobe * g * r.uniform(.4, 2.0))[:, None], n=N[:, i], r=larg * g, h=alt * g, sulcos=3, fundo=.75, fase=r.random(), k=.45))
    return ms


def fita(P0, n, k):
    """A smooth line through control points, k points."""
    P0 = np.asarray(P0, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P0, axis=0), axis=1))]; return CubicSpline(t, P0)(np.linspace(0, t[-1], k))


def preso(C, seed=8):
    """Hers: parted in the middle, waved over the temples to the top of the ears, gathered low in a knot at the nape."""
    r = np.random.default_rng(seed); ms = []; K = 60
    guias = [  # from the forehead to the crown: the way of the hair from the parting to the knot
        [(.3, 65, 79), (18, 61, 78), (40, 45, 68), (57, 27, 51), (69, 12, 26), (76, 6, 0), (77, 2, -28), (66, -11, -60), (42, -28, -86), (13, -38, -98)],
        [(.3, 86, 64), (26, 82, 60), (51, 64, 46), (68, 43, 26), (77, 26, 2), (80, 17, -26), (73, 4, -56), (54, -14, -82), (32, -28, -96), (11, -35, -102)],
        [(.3, 101, 40), (28, 97, 36), (56, 80, 20), (74, 56, 2), (81, 38, -20), (79, 23, -46), (67, 7, -72), (46, -10, -93), (27, -24, -102), (9, -31, -106)],
        [(.3, 113, 8), (30, 108, 2), (59, 89, -10), (76, 63, -24), (80, 42, -44), (72, 23, -66), (56, 6, -86), (38, -8, -99), (22, -20, -106), (7, -27, -108)],
        [(.3, 114, -26), (29, 108, -32), (56, 88, -44), (71, 62, -58), (69, 40, -72), (58, 22, -87), (43, 7, -98), (28, -6, -105), (16, -16, -109), (5, -24, -110)],
        [(.3, 105, -58), (22, 99, -62), (42, 81, -72), (52, 60, -84), (48, 41, -94), (38, 24, -101), (27, 10, -106), (17, -2, -109), (9, -13, -111), (3, -22, -111)],
        [(.3, 92, -78), (13, 87, -82), (25, 73, -90), (31, 57, -97), (29, 41, -102), (23, 26, -106), (16, 12, -109), (10, 0, -110), (5, -12, -111), (2, -22, -111)],
        [(.3, 80, -88), (2, 74, -92), (3.5, 63, -97), (4.5, 51, -102), (4.5, 38, -106), (4, 25, -108), (3.5, 12, -110), (3, 0, -110), (2, -12, -111), (1, -22, -111)]]
    G = np.array([fita(g, 3, K) for g in guias]); gs = np.linspace(0, 1, len(guias)); liso = CubicSpline(gs, G)
    with SemOrelha(C):
        for lado in (1, -1):
            relevo = r.uniform(-1, 1, 40)
            for camada, nl, raio in ((0, 13, 11.), (1, 30, 4.8), (2, 26, 2.3)):
                for i in range(nl):
                    s = np.clip((i + .5 + r.uniform(-.25, .25) * camada * (i > 0)) / nl, 0, 1); q = liso(s); t = np.linspace(0, 1, K); q = q * np.array([lado, 1, 1]); q, n = C.pousa(q, 6); d = nrm(np.gradient(q, axis=0)); w = np.cross(n, d)
                    # the waves: neighbours rise and fall together
                    f = 2 * math.pi * (4.2 * t + .30 * s + (.12 if lado < 0 else 0) * np.minimum(t * 5, 1)); on = np.interp(t, [0, .06, .18, .5, .75, 1], [0, .35, 1, .95, .3, 0]) * (1 - .75 * min(1, s * 1.6)); vai = np.sin(f) * 5.0 * on + r.normal(0, (0, .9, 1.6)[camada]) * np.sin(math.pi * t * r.uniform(.8, 2.2) + r.random()); alto = 2.9 * np.cos(f - .4) * on
                    corpo = np.interp(t, [0, .06, .2, .5, .8, 1], [.8, 2.6, 5.6, 7.0, 6.0, 4.5]) * np.interp(s, [0, .14, 1], [.6, 1, .9]); q = q + w * vai[:, None] * lado; q, n = C.pousa(q, 3)
                    # the masses: what of the strand stands on the roll of the lock beneath it, and what sinks between two
                    u = s * 13; massa = 1.5 * math.cos(2 * math.pi * (u - .5)) * np.interp(t, [0, .1, .8, 1], [.2, 1, 1, .4])
                    esp = np.interp(t, [0, .1, .5, .9, 1], [.45, .85, 1, .85, .6]); h = corpo * .62 + alto + massa * (0, 1, 1)[camada] + ((0, 1.0, 2.2)[camada] + r.normal(0, .35) * camada) * np.interp(t, [0, .12], [0, 1])
                    ms.append(dict(p=q + n * h[:, None], n=n, r=raio * esp * (1 + r.uniform(-.15, .15) * np.minimum(t * 6, 1)), h=np.maximum(corpo * (.75, .5, .28)[camada], .8), sulcos=(0, 3, 0)[camada], fundo=.4, fase=r.random(), k=(2.5, 1.5, 1.3)[camada]))
        # the parting: the skin of the hair where the two sides meet, and what lies between them down the back
        k = 40; q = np.concatenate([liso(np.linspace(.02, 1, k))[:, 0] * [0, 1, 1], G[-1][3:40:3] * [0, 1, 1]]); q, n = C.pousa(q, 6); t = np.linspace(0, 1, len(q)); ms.append(dict(p=q + n * np.interp(t, [0, .7, .85, 1], [.2, .5, 2.2, 2.4])[:, None], n=n, r=np.interp(t, [0, .05, 1], [2, 6, 7]), h=np.interp(t, [0, .1, .7, .85, 1], [.5, 1.2, 1.4, 2.5, 2.6]), sulcos=0, k=1.5))
        # the knot: three ropes that turn together into the middle
        c = np.array([0, -37., -106]); ex, ey, ez = np.array([1., 0, 0]), nrm(np.array([0, 1., -.30])), nrm(np.array([0, -.30, -1.]))
        for j in range(4):
            t = np.linspace(0, 1, 46); a = 2 * math.pi * (1.35 * t + j / 4.); R = np.interp(t, [0, .5, 1], [23, 17, 5]); z = np.interp(t, [0, .35, 1], [-9, 2, 6.]) + 1.6 * np.sin(a * 3 + j); q = c + (ex * np.cos(a)[:, None] * 1.12 + ey * np.sin(a)[:, None] * .92) * R[:, None] + ez * z[:, None]; n = nrm(.75 * ez + .65 * nrm(q - c)); ms.append(dict(p=q, n=n, r=np.interp(t, [0, .1, .6, 1], [3, 8, 7.5, 4]), h=np.interp(t, [0, .1, .6, 1], [3, 6.5, 6, 4]), sulcos=4, fundo=.6, fase=r.random(), k=.5))
        t = np.linspace(0, 1, 6); ms.append(dict(p=c + ez * (t * 30 - 28)[:, None], n=np.tile(ey, (6, 1)), r=np.linspace(24, 18, 6), h=np.linspace(20, 16, 6), sulcos=0, k=2))
        # what escaped: a curl before each ear, the down of the nape
        for lado, p0, L, cur, z in ((1, (70, 14, 15), 56, .75, 3.3), (1, (71, 12, 7), 36, -.6, 2.2), (-1, (70, 13, 14), 50, -.8, 3.2), (-1, (71, 12, 7), 30, .6, 2.0), (1, (30, -30, -78), 34, .5, 1.5), (-1, (26, -32, -82), 38, -.45, 1.6)):
            q, n = anda(C, np.array([p0], float) * [lado, 1, 1], lambda q, n, u: np.array([[0, -1., .12 if p0[2] > 0 else .05]]) * math.cos(cur * math.sin(u * 6.6)) + np.cross(n, [[0, -1., 0]]) * math.sin(cur * math.sin(u * 6.6)), [L], 18); q, n = q[:, 0], n[:, 0]; t = np.linspace(0, 1, 18); ms.append(dict(p=q + n * (.5 + 1.2 * np.sin(math.pi * t))[:, None], n=n, r=z * np.interp(t, [0, .3, .7, 1], [.8, 1.1, .85, .25]), h=z * np.interp(t, [0, .3, .7, 1], [.7, .95, .8, .3]), sulcos=2, fundo=.35, fase=.2, k=.8))
    return ms


def sobrancelha(C, seed, y0=0., arco=0., alt=1., larga=1., n=13, treme=1., junta=.8):
    """The brow in little tufts laid along the bone one over the root of the next, that turn from up to out, thick at the nose and thin at the end."""
    r = np.random.default_rng(seed); ms = []
    for lado in (1, -1):
        t = (np.arange(n) + .2) / n; x = 10.5 + 38 * t; y = 14 + y0 + (6.6 + arco) * np.sin(np.clip(t / .68, 0, 1) * math.pi / 2) - 11 * np.clip(t - .60, 0, 1) ** 1.35 * 2.0 - 1.6 * (t < .12) + r.normal(0, .5, n) * treme + lado * .5; p = C.frente(np.stack([x * lado, y], 1)); a = np.interp(t, [0, .12, .45, .75, 1], [1.05, .72, .30, -.18, -.5]) + r.normal(0, .08, n) * treme; d = np.stack([np.cos(a) * lado, np.sin(a), 0 * a], 1); g = np.interp(t, [0, .1, .35, .7, 1], [.7, 1, 1.1, .8, .45]) * larga
        Q, N = anda(C, p, lambda q, n, u: d + np.array([lado * .35 * u, -.32 * u, 0]), 12.5 * np.interp(t, [0, .3, 1], [.75, 1.1, .9]) * r.uniform(.88, 1.12, n), 9); u = np.linspace(0, 1, 9)
        for i in range(n): ms.append(dict(p=Q[:, i] + N[:, i] * (alt * .5 * u)[:, None], n=N[:, i], r=np.interp(u, [0, .3, .65, 1], [.9, 2.0, 1.7, .4]) * g[i], h=np.interp(u, [0, .35, .7, 1], [.4, 1., .9, .3]) * alt * g[i], sulcos=2, fundo=.45 * alt, fase=r.random(), k=junta))
    return ms


def veste(C, nome):
    ms = curto(C) + sobrancelha(C, 2, y0=-1.6, alt=1.6, larga=1.05, n=17, junta=.6) if nome == 'um' else preso(C) + sobrancelha(C, 4, y0=2.6, arco=.2, alt=.55, larga=.74, n=18, treme=.35, junta=.7)
    C.mechas(ms)


PELE, OLHO, CABELO, PANO = range(4)
CORES = np.array([(.40, .375, .35), (.40, .375, .35), (.30, .28, .26), (.40, .375, .35)])
def modelo(M): return dict(v=M['v'].astype(F32), f=M['f'], n=M['n'], c=CORES[M['m']].astype(F32))


def inteiras(v, f, m, ao_menos=400):
    """Without the crumbs: what does not touch the head is not of it."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    a = f.ravel(); b = np.roll(f, -1, 1).ravel(); k, l = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(len(v), len(v))), directed=False); fica = np.bincount(l)[l] >= ao_menos; novo = np.cumsum(fica) - 1; return v[fica], novo[f[fica[f[:, 0]]]], m[fica]


def leve(v, f, teto, solta=None):
    """Fewer triangles where the form is quiet, as many as it needs where it is not (the edges that cost least go first)."""
    import bpy
    t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f
    if len(t) <= teto: return v, t
    me = bpy.data.meshes.new('m'); me.from_pydata((v * 1000).tolist(), [], t.tolist()); me.update(); o = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(o); mod = o.modifiers.new('d', 'DECIMATE'); mod.ratio = teto / len(t); mod.use_collapse_triangulate = True
    if solta is not None:  # (how freely each point may go: the eyes and the mouth keep theirs)
        g = o.vertex_groups.new(name='solta'); mod.vertex_group = 'solta'; mod.vertex_group_factor = 8
        for x in np.unique(solta): g.add(np.flatnonzero(solta == x).tolist(), float(x), 'REPLACE')
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); n = e.to_mesh(); V = np.zeros(len(n.vertices) * 3, F32); n.vertices.foreach_get('co', V); n.calc_loop_triangles(); T = np.zeros(len(n.loop_triangles) * 3, np.int32); n.loop_triangles.foreach_get('vertices', T); e.to_mesh_clear(); bpy.data.objects.remove(o); return V.reshape(-1, 3) / 1000, T.reshape(-1, 3)


def faz(nome, passo=.62, teto=390000, cabelo=True):
    """One of the two, ready for the studio: v, f, n, c."""
    C = Cabeca(pessoa(nome))
    if cabelo: veste(C, nome)
    M = C.malha(passo); v, f, m = inteiras(M['v'], M['f'], M['m']); p = (v - [0, OLHOS_Y, 0]) * 1000 / C.e; X = np.abs(p[:, 0]); y, z = p[:, 1], p[:, 2]
    solta = np.where(m == PANO, .7, np.where(m == CABELO, .55 if nome == 'um' else .65, np.where(y < -122, .62, np.where(z > 20, .85, .95)))); solta[(z > 60) & (y > -62) & (y < -34) & (X < 26) | (z > 60) & (y > -90) & (y < -60) & (X < 36)] = .55; solta[(z > 48) & (y > -16) & (y < 24) & (X > 12) & (X < 52)] = .18
    v, f = leve(v, f, teto, solta); q = (v - [0, OLHOS_Y, 0]) * 1000 / C.e
    _, n = C.pousa(q, 0); d, m = C.campo(q); return dict(v=v.astype(F32), f=f.astype(np.int32), n=n.astype(F32), c=CORES[m].astype(F32))


if __name__ == '__main__':
    pasta = sys.argv[1] if len(sys.argv) > 1 else '.'; quem = [a for a in sys.argv[2:] if a in ('um', 'dois')] or ['um', 'dois']; k = dict(a.split('=') for a in sys.argv[2:] if '=' in a)
    for q in quem: t = time.time(); M = faz(q, float(k.get('passo', .62)), int(k.get('teto', 390000)), int(k.get('cabelo', 1))); np.savez_compressed(os.path.join(pasta, q + '.npz'), **M); print(q, len(M['v']), 'points', len(M['f']), 'triangles', round(time.time() - t, 1), 's', flush=True)
