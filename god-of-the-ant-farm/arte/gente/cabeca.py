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
             cranio_y=28, cranio_z=-7, cranio_f=m(92, 92), cranio_b=m(95, 96), cranio_a=m(87.5, 88), cranio_l=m(76.5, 77.5), cranio_ovo=.05,
             mandibula_x=.05, mandibula_quina=m(11, 14),
             glabela_y=13, glabela_z=m(84, 80.5), arcada_y=m(17, 21), arcada_z=m(80.5, 77.5), maca_x=m(44, 43.5), maca_y=m(-22, -20), maca_z=m(60, 60.5),
             queixo_y=m(-99, -98), queixo_z=m(80, 78), queixo_l=m(22, 16),
             olho_x=32 / m(1, .975), olho_z=m(67.5, 66.8), olho_r=12.6 / m(1, .97), olho_torto=.35, orbita_giro=.30, orbita_l=m(22, 22.5), orbita_a=m(15.5, 16.5), orbita_f=m(15, 13),
             palpebra_giro=.2, palpebra_e=2.0, olho_canto=2.8, olho_inclina=m(.9, 1.7), olho_desigual=.03, prega_some=m(9, 8), prega_corte=1., canto_i=15.5, canto_o=15.6, iris_r=5.9 / m(1, .96), pupila_r=2.9, olhar_x=.0, olhar_y=.02,
             ponta_y=m(-39, -38), ponta_z=m(117.5, 114.5), ponta_r=m(9.5, 8.6), ponta_l=m(8.2, 7.2), nariz_sub_y=m(-46, -46), nariz_sub_z=m(98.5, 96.5), asa_x=m(12.6, 11.4), asa_y=m(-40.5, -40.5), asa_z=m(97, 95.5), asa_e=m(5.0, 4.6), asa_a=m(7.2, 6.6), narina_x=m(6.6, 6.1), narina_z=4.4, narina_giro=.30, narina_e=m(3.2, 2.9), narina_l=m(6.6, 6.0),
             boca_y=m(-67, -66.5), boca_l=26.5, boca_torta=.4, boca_sobe=.5, sulco_mento=8.5,
             orelha_t=1., orelha_l=1., orelha_x=m(70, 69), orelha_y=-15, orelha_z=-1, orelha_abre=.42, orelha_tomba=.30, orelha_lobulo=0,
             ecm_r=m(8.5, 5.5), laringe_y=-150, laringe_z=m(42, 27), fossa_y=m(-208, -212), fossa_z=m(17, 13), pescoco_junta=9,
             torto_x=.9, torto_y=.7, cabelo_junta=.8)
    T = dict(  # y: the front, the back, the half width, where it is widest, how square
        rosto_f={-150: 80, -125: 88, -112: 91, -98: 93, -84: 91.5, -70: 94.5, -55: 95, -45: 92.5, -30: 87, -15: 84.5, 0: 85, 12: 87, 30: 86, 60: 78, 90: 60},
        rosto_b={-150: -10, -100: -15, -70: -25, 0: -45, 60: -60, 90: -60},
        rosto_l={-150: 40, -118: m(48, 43), -98: m(53, 45), -80: m(55.8, 49), -65: m(58, 53.5), -45: m(62, 59.5), -25: m(66.5, 65), -10: m(68.5, 67.5), 10: 67, 30: 64, 60: 60, 90: 50},
        rosto_z={-150: 5, -100: 10, -70: 11, -40: 10, -10: 6, 20: 0, 60: -10, 90: -10},
        rosto_n={-150: 1.75, -110: 1.75, -90: 1.78, -70: 1.95, -50: 2.1, -30: 2.3, -10: 2.45, 15: 2.6, 40: 2.4, 90: 2.2},
        # z: the lower border of the jaw
        mandibula={-40: -58, -10: -64, 8: m(-74, -73), 25: m(-87, -85), 45: m(-100, -98), 65: m(-110.5, -109), 80: -115, 95: -115.5, 120: -112},
        # y: the ridge of the nose, half the width of its back, the slope of its sides
        nariz_z={-50: 118, -39: m(117, 115), -30: m(112.5, 110), -18: m(105, 102.5), -6: m(96, 93), 4: m(88.5, 86), 12: m(88.5, 85.5), 20: 84, 27: 74, 40: 50},
        nariz_a={-50: 4.5, -38: 4.2, -30: 3.3, -18: m(4.0, 3.4), -6: m(3.4, 3.0), 4: m(3.8, 3.6), 14: 6, 26: 12, 40: 16},
        nariz_s={-50: .62, -36: .60, -18: .58, 0: .62, 10: .8, 26: 1.2, 40: 1.4},
        # t = |x| over half the mouth: the line, the two borders, how full each lip is, how deep the cut
        boca_meio={0: -.7, .12: -.3, .28: .9, .5: .9, .75: .1, .92: -.1, 1.05: 0, 1.5: 0},
        boca_cima={0: m(7.2, 7.6), .10: m(7.6, 8.0), .2: m(8.9, 9.6), .3: m(8.9, 9.5), .5: m(7.0, 7.4), .75: m(3.7, 3.9), .95: .6, 1.05: .0, 1.5: 0},
        boca_baixo={0: m(-10.3, -11), .25: m(-10.2, -10.9), .5: m(-8.6, -9.2), .75: m(-5.2, -5.6), .95: -1.4, 1.05: -1, 1.5: -1},
        boca_vc={0: m(.92, 1.05), .3: m(.96, 1.08), .6: .8, .85: .45, 1.0: .16, 1.2: 0, 1.5: 0}, boca_vb={0: m(.92, 1.08), .3: m(.95, 1.1), .6: .82, .85: .45, 1.0: .14, 1.2: 0, 1.5: 0},
        boca_corte={0: 1.7, .5: 1.9, .85: 2.0, .97: 1.0, 1.04: .2, 1.1: 0, 1.5: 0},
        # s: 0 the line, 1 the border of the red, 2 the nose (or the fold of the chin)
        labio_cima={0: 0, .10: 2.2, .3: 4.6, .55: 5.6, .8: 5.7, 1.0: 5.35, 1.12: 4.6, 1.35: 3.5, 1.7: 1.6, 2: .5, 2.4: 0, 3: 0},
        labio_baixo={0: 0, .10: 2.3, .3: 5.2, .5: 6.3, .75: 5.9, 1.0: 4.1, 1.12: 3.1, 1.4: 1.2, 1.8: .2, 2.2: 0, 3: 0},
        # across the eye (mm from the pupil, + toward the ear): the two lids, the crease, its fold, the bag
        palpebra_c={-19: -1.2, -15.5: -.7, -13: 1.2, -9: 3.2, -3: 4.45, 2: 4.4, 8: 3.3, 12.5: 1.5, 15.6: -.3, 19: -2},
        palpebra_b={-19: -1.4, -15.5: -1.7, -12: -3.0, -6: -4.7, 0: -5.65, 5: -5.7, 10: -4.0, 13: -2.2, 15.6: -.4, 19: 1},
        prega_y={-22: 3, -16: 4.8, -10: 7.8, -3: 9.4, 4: 9.3, 10: 7.6, 16: 4.6, 21: 2.4, 28: 0},
        prega_v={-22: 0, -16: .5, -8: 1.0, 0: 1.2, 8: 1.4, 15: 1.2, 21: .5, 26: 0, 30: 0}, prega_c={-22: 0, -17: .2, -10: .8, 0: .9, 10: .8, 16: .4, 22: 0, 30: 0},
        bolsa_y={-22: -5, -14: -8.5, -5: -13, 5: -14, 14: -11, 22: -6}, bolsa_v={-22: 0, -12: .4, 0: .5, 10: .3, 18: 0, 30: 0}, bolsa_c={-22: 0, -16: .3, -10: .5, -2: .3, 8: .05, 18: 0, 30: 0},
        # the neck and the shoulders
        tronco_f={-500: 70, -345: 84, -300: 77, -260: 60, -232: 38, -212: m(20, 16), -190: m(23, 19), -160: m(36, 28), -135: m(44, 34), -110: m(48, 38), -70: 40, -20: 30, 10: 20},
        tronco_b={-500: -110, -345: -128, -260: -128, -210: -116, -180: m(-104, -98), -150: m(-94, -85), -110: m(-84, -75), -70: m(-76, -71), -40: -72, 10: -60},
        tronco_l={-500: 140, -345: m(165, 160), -300: m(190, 178), -265: m(204, 184), -240: m(194, 172), -222: m(163, 142), -206: m(122, 104), -190: m(91, 77), -172: m(72, 60.5), -150: m(63.5, 55), -120: m(61.5, 53.5), -80: m(61, 54), -40: 56, 10: 50},
        tronco_z={-500: -30, -300: -32, -240: -44, -200: -42, -150: -28, -100: -20, 10: -16}, tronco_n={-500: 2.3, -260: 2.3, -200: 2.1, -100: 2.0, 10: 2})
    B = [  # lumps: (name, centre, half sizes along [dir, across, out], height, dir)
        ('testa', (26, 48, 80), (26, 20, 22), m(1.0, 2.2)), ('testa_meio', (0, 52, 86), (22, 20, 20), m(.4, .8)), ('testa_alta', (0, 66, 74), (52, 30, 26), m(3.5, 5.5)), ('sobre_arcada', (30, 34, 88), (30, 7, 16), m(-1.4, -.5)),
        ('tempora', (66, 18, 42), (20, 22, 14), m(-3.8, -2.6)), ('sob_maca', (50, -52, 60), (20, 15, 20), m(-3.2, -.6), (.2, 1, 0)), ('maca_frente', (37, -24, 80), (17, 12, 16), m(1.2, 2.4), (1, -.3, 0)),
        ('infraorbital', (24, -19, 82), (15, 6, 14), -1.2, (1, -.45, -.2)), ('masseter', (56, -56, 20), (24, 14, 14), m(2.0, .6), (-.15, 1, -.2)),
        ('canto_boca', (30.5, -68, 84), (6, 7, 9), -1.5), ('modiolo', (36, -70, 80), (8, 12, 10), .8), ('sob_labio', (0, -84, 95), (17, 5.5, 10), -1.8), ('mento_lado', (25, -94, 78), (9, 9, 12), m(-.4, -.6)), ('mento_canto', (12, -104, 90), (8, 7, 10), m(1.2, .4)),
        ('covinha_philtro', (0, -54, 100), (3.0, 8, 9), -1.1), ('philtro_borda', (4.9, -55, 100), (8, 2.4, 9), .6, (.16, 1, 0)), ('raiz', (0, 7, 92), (9, 7, 9), -.8), ('raiz_lado', (13, 2, 84), (6, 8, 8), -2.2),
        ('nuca', (0, -34, -84), (26, 14, 18), -2), ('occipital', (0, 6, -100), (30, 22, 20), 1.5), ('sob_queixo', (20, -116, 50), (24, 14, 14), -1.5, (0, 0, 1)), ('fossa_ext', (0, -210, 22), (9, 9, 12), -3.5), ('supraclav', (52, -196, -6), (24, 11, 16), -5)]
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
            c, n = s.pousa(c, 3); prontas.append((c, n, at(l['a']), at(l['b']), l))
        lib().poe_linhas(_l(len(prontas)))
        for i, (c, n, a, b, l) in enumerate(prontas): c, n, a, b = [np.ascontiguousarray(v, F32) for v in (c, n, a, b)]; lib().poe_linha(_l(i), _l(len(c)), _p(c), _p(n), _p(a), _p(b), _f(l['wv']), _f(l['wb']), _f(l['wt']), _f(l['e']), _l(l['lado']))

    def mechas(s, ms, folga=9.):
        """Locks: each a dict p (n, 3), n (n, 3), r, h (n) half width and thickness, sulcos, fundo, fase, k."""
        S, M = [], []
        for i, m in enumerate(ms):
            p, n, r, h = [np.asarray(m[k], float) for k in 'pnrh']; k = len(p); t = np.linspace(0, 1, k); S.append(np.concatenate([p[:-1], p[1:], n[:-1], n[1:], r[:-1, None], r[1:, None], h[:-1, None], h[1:, None], t[:-1, None], t[1:, None], np.full((k - 1, 1), i)], 1)); M.append([m.get('sulcos', 0), m.get('fundo', .5), m.get('fase', 0), m.get('k', .8)])
        S = np.ascontiguousarray(np.concatenate(S) if S else np.zeros((0, 19)), F32); M = np.ascontiguousarray(np.array(M).reshape(-1, 4), F32); lib().poe_mechas(_p(S), _l(len(S)), _p(M), _l(len(M)), _f(folga))

    def malha(s, passo=.8, baixo=-330, largo=215, tras=1.5):
        """The skin as a mesh in the game's frame: v (metres), f (quads), n, m (what each point is)."""
        def eixo(trechos):
            r = [trechos[0][0]]
            for a, b, h in trechos: k = max(1, int(round((b - a) / h))); r += list(np.linspace(a, b, k + 1)[1:])
            return np.ascontiguousarray(r, F32)
        g = passo; X = eixo([(-largo, -96, 3.2 * g), (-96, -74, g), (-74, 74, g), (74, 96, g), (96, largo, 3.2 * g)]); Y = eixo([(baixo, -215, 2.6 * g), (-215, -122, 1.8 * g), (-122, 62, g), (62, 135, tras * g)]); Z = eixo([(-150, 20, tras * g), (20, 45, 1.2 * g), (45, 128, g)])
        nf = _l(0); nv = lib().malha(_p(X), _l(len(X)), _p(Y), _l(len(Y)), _p(Z), _l(len(Z)), ctypes.byref(nf)); v = np.zeros((nv, 3), F32); n = np.zeros((nv, 3), F32); m = np.zeros(nv, np.int32); f = np.zeros((nf.value, 4), np.int32); lib().toma(_p(v), _p(n), _p(m), _p(f), _f(1.2 * g))
        return dict(v=v / 1000. + np.array([0, OLHOS_Y, 0]), f=f, n=n, m=m)


def familia(H, k=1.):
    """What the father and the daughter share: the nose with its bump, a deep root, the tip a little low; the broad chin that goes forward. k: how strongly."""
    P = H['P']; soma(H, nariz_z=[(-15, 3.0 * k, 10), (4, -1.6 * k, 6)], nariz_a=[(-15, .5 * k, 8)], rosto_f=[(-100, 1.4 * k, 14)]); P['ponta_y'] -= 1.0 * k; P['queixo_l'] += 3. * k; P['queixo_z'] += 2.6 * k


def anos(H, idade):
    """What the years do: the bone thins, the fat goes down, the skin gives way and folds where the face has moved. Nothing before 25; at 62 all that is written here."""
    a = (idade - 25) / 37.; j = min(a * 3, 1) * .35 + a * .65; P, T = H['P'], H['T']; q = max(0., a - .25) / .75
    # the nose longer and its tip lower, the ear longer, the red of the lips thinner under a longer lip
    P['ponta_y'] -= 3.4 * a; P['nariz_sub_y'] -= 2.6 * a; P['asa_y'] -= 2.4 * a; P['asa_a'] += .6 * a; P['asa_x'] += .5 * a; P['boca_y'] -= 4.0 * a; P['orelha_t'] += .09 * a; P['orelha_lobulo'] += 3.5 * a; P['orelha_y'] -= 1.5 * a
    T['boca_cima'] = {x: v * (1 - .36 * a) for x, v in T['boca_cima'].items()}; T['boca_baixo'] = {x: v * (1 - .16 * a) for x, v in T['boca_baixo'].items()}; T['boca_vc'] = {x: v * (1 - .32 * a) for x, v in T['boca_vc'].items()}; T['boca_vb'] = {x: v * (1 - .24 * a) for x, v in T['boca_vb'].items()}
    # the brow down over the lid, the lid heavier toward the ear, the opening smaller, the eye deeper
    P['arcada_y'] -= 2.4 * a; P['olho_z'] -= .8 * a; P['olho_inclina'] -= 1.7 * a; P['prega_some'] += 3 * a; P['prega_corte'] += .3 * a; T['palpebra_c'] = {x: v * (1 - .13 * a) - (.7 * a if 6 < x < 14 else 0) for x, v in T['palpebra_c'].items()}; T['palpebra_b'] = {x: v * (1 - .04 * a) for x, v in T['palpebra_b'].items()}
    soma(H, prega_y=[(4, -2.6 * a, 14), (17, -2.6 * a, 9)], prega_v=[(8, 1.5 * a, 13)], bolsa_v=[(0, 2.1 * q, 12)], bolsa_c=[(-6, .8 * q, 10), (6, .5 * q, 8)])
    bola(H, 'tempora', -2.8 * a); bola(H, 'sob_maca', -.6 * a); bola(H, 'maca_frente', -1.8 * a); bola(H, 'infraorbital', -1.2 * a); bola(H, 'modiolo', 1.2 * a); bola(H, 'testa_alta', -1.0 * a); bola(H, 'sob_labio', -.4 * a)
    # the jowl, the notch before it, the soft under the chin that opens its angle, the loose skin of the neck
    bola(H, 'papo_lado', c=(45, -93, 50), r=(15, 11, 13), h=4.4 * q, dir=(.2, .5, -1)); bola(H, 'antes_papo', c=(29, -105, 70), r=(7, 9, 9), h=-2.0 * q); bola(H, 'cai_maca', c=(38, -52, 76), r=(11, 13, 12), h=2.0 * q, dir=(-.5, 1, 0)); bola(H, 'sob_queixo_mole', c=(0, -126, 56), r=(20, 16, 22), h=7.5 * q, dir=(1, 0, 0)); P['mandibula_quina'] += 5 * q
    soma(H, tronco_f=[(-128, 4.5 * a, 16)])
    if q <= 0: return
    # the folds: from the nose to past the mouth, from the corners down
    linha(H, 'nariz_boca', [(16.8, -36), (21, -42), (26.5, -52), (31.5, -62.5), (35.5, -73), (36.5, -80)], [.3 * q, 1.0 * q, 1.5 * q, 1.4 * q, .8 * q, 0], [0, 1.6 * q, 2.6 * q, 2.4 * q, 1.2 * q, 0], wv=1.5, wb=9, wt=1.6)
    linha(H, 'canto', [(28.5, -73), (31, -79), (32.5, -87), (31, -96)], [.5 * q, 1.1 * q, .8 * q, 0], [.2, 1.1 * q, .9 * q, 0], wv=1.4, wb=7, wt=1.5)


def rugas_dele(H, q=1.):
    """The lines of one life, broken and unequal: the brow raised more on one side, the eyes that laughed into the sun."""
    L = lambda n, p, a, lado, b=0., wv=1.0, wb=3.5: linha(H, n, p, a, b, wv=wv, wb=wb, wt=1.0, lado=lado)
    L('testa1', [(-37, 35), (-24, 39.5), (-10, 38), (2, 35.5), (12, 37)], [0, 1.0 * q, 1.2 * q, 1.0 * q, 0], 2, .5); L('testa1b', [(9, 39.5), (22, 41.5), (36, 38), (45, 32)], [0, 1.1 * q, .9 * q, 0], 2, .5)
    L('testa2', [(-31, 47), (-17, 50), (-3, 47), (10, 47.5), (25, 51), (37, 47.5)], [0, 1.1 * q, .8 * q, 1.2 * q, 1.0 * q, 0], 2, .5); L('testa3', [(-20, 59), (-8, 58), (7, 57), (18, 59.5)], [0, .8 * q, .9 * q, 0], 2, .4); L('testa3b', [(22, 61), (31, 58), (37, 54)], [0, .5 * q, 0], 2, .3)
    L('cenho', [(-5.6, 24), (-6.4, 17), (-5.0, 10), (-6, 5)], [0, 1.4 * q, 1.0 * q, 0], 2, -.6, 1.1); L('cenho2', [(6.6, 20), (7.0, 14), (5.6, 8)], [0, .9 * q, 0], 2, .5, 1.0); L('raiz1', [(-7, 5), (0, 3.4), (7.5, 4.6)], [0, .9 * q, 0], 2, .3, .9)
    for i, (p, a) in enumerate(((((50, 5), (56, 8.5), (62, 14)), .7), (((51, 1), (58, 1.6), (65, 3.4)), .9), (((50.5, -4), (57, -7), (63, -12)), .8), (((47, -9.5), (54, -15), (58, -21)), .6))): L('pe%d' % i, [(x, y) for x, y in p], [.2 * q, a * q, 0], 0, .3, .8, 2.6)
    L('bolsa_fora', [(20, -14), (27, -19.5), (36, -21), (45, -17)], [.1, .5 * q, .5 * q, 0], 0, .4, 1.4, 5)
    L('face', [(47, -42), (47.5, -55), (45, -68), (42, -78)], [0, .7 * q, .7 * q, 0], 0, .5, 1.8, 7)
    L('labio_a', [(-8, -57.5), (-9, -62.5)], [.4 * q, 0], 2, 0, .6, 2); L('labio_b', [(12, -57), (13.4, -63)], [.4 * q, 0], 2, 0, .6, 2)
    L('mento', [(-15, -87.5), (0, -86), (14, -88)], [0, .7 * q, 0], 2, 0, 1.6, 4)
    L('colar1', [(-52, -134, 14), (-28, -141, 36), (0, -145, 48), (28, -140, 36), (52, -131, 14)], [0, .8 * q, 1.0 * q, .8 * q, 0], 2, .5, 1.4, 6); L('colar2', [(-46, -160, 10), (-20, -167, 28), (8, -169, 34), (34, -163, 22)], [0, .7 * q, .8 * q, 0], 2, .4, 1.4, 6)
    linha(H, 'corda', [(9, -124, 52), (10, -145, 42), (13, -170, 32), (17, -190, 24)], [-.4 * q, -1.8 * q, -1.5 * q, 0], 0, wv=3.2, e=2., lado=0)


def pessoa(nome):
    if nome == 'um': H = mestra(0.); familia(H, 1.); anos(H, 62); rugas_dele(H); return H
    H = mestra(1.); familia(H, .62); anos(H, 30); return H


def veste(C, nome): pass


CORES = np.array([(.40, .375, .35), (.40, .375, .35), (.30, .28, .26), (.40, .375, .35)])
def modelo(M): return dict(v=M['v'].astype(F32), f=M['f'], n=M['n'], c=CORES[M['m']].astype(F32))
