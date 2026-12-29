# moveis_guarda: what a household keeps things in (the interiors 3, the wave B, the front B5 — D-1542): the jars of each people — the Roman's amphorae, the
# Greek's pithos, the zir of the Nile that sweats, the Aztec's ollas on their rings, the northerner's casks and pail, the pots with ears of the first cities —, the
# chest of each manner, the baskets on the floor and on the wall, the niche, the shelf with its pegs and nothing on it (what stands there is what the house has), and
# the board on two stones of who lost a house. Three jars are three days of the potter: no two of a size, one mended with pitch, one with its lid askew, one with
# the ladle in it. A chest was made once and mended twice: its lid does not quite close. Two hands, one drawing: the rough (every house) and the planed ('~rico':
# the house that did well). The frame, the parts and the rules: moveis_pecas.py; the hand: moveis_mao.py.
import math
from moveis_forma import caixa, tabua, tampo, torno, cilindro, tubo, curva, arco_pts, lamina, almofada, ovo, pedra, tora, aduelas, aros, fundo_tabuas, TAU
from moveis_mao import bloco_mole, seixo, prancha, galho, vaso, asa, faixa, aro_palha, trama, cesta, corda, no, fuma, onda

def tampa(M, part, x, z, y, r, gira=0.0, cai=0.0, puxador=True, esp=0.018):
    """a lid of a board, a little askew: a round one with its knob"""
    M.at(x, y, z, ry=gira, rx=cai); cilindro(M, part, 0, 0, 0, r, esp, seg=12 if M.lod == 0 else 8, ch=0.0)
    if puxador: ovo(M, part, 0, esp + 0.012, 0, 0.02, 0.018, seg=6, nv=3)
    M.pop()

def concha_pau(M, x, z, y, gira=0.0):
    """the ladle of wood in a jar's mouth: its hook over the lip, its handle out of it"""
    c, s = math.cos(gira), math.sin(gira); tubo(M, 'madeira', [(x + c * 0.02, y - 0.12, z + s * 0.02), (x + c * 0.075, y + 0.03, z + s * 0.075), (x + c * 0.13, y + 0.16, z + s * 0.13), (x + c * 0.155, y + 0.155, z + s * 0.155), (x + c * 0.16, y + 0.135, z + s * 0.16)], 0.0085, seg=5, chao=None)

def pez(M, x, z, r, y0, y1, a, seed=0):
    """a crack mended with pitch: a dark seam down a jar's side"""
    if M.lod: return
    rr = (lambda y: r) if not callable(r) else r; pts = [(y0 + (y1 - y0) * k / 5, a + 0.12 * math.sin(k * 2.3 + seed)) for k in range(6)]; tubo(M, 'madeira2', [(x + math.cos(t) * (rr(y) - 0.002), y, z + math.sin(t) * (rr(y) - 0.002)) for y, t in pts], 0.0075, seg=4, chao=None)

def raio_em(pf):
    def r(y):
        for (a, ra), (b, rb) in zip(pf, pf[1:]):
            if a <= y <= b and b > a: return ra + (rb - ra) * (y - a) / (b - a)
        return pf[-1][1]
    return r

# ------------------------------ os jarros of each people ------------------------------
def jarros(style):
    def anforas(M, w, d, h):
        # (the Roman's: two amphorae with their points in a bench of sand and boards, one tall, one short in the neck; beside them the squat jar of every day with its lid)
        x0 = -w / 2; k = w / 0.90
        P = [(0.0, 0.018), (0.07, 0.040), (0.19, 0.090), (0.36, 0.128), (0.47, 0.130), (0.535, 0.098), (0.575, 0.050), (0.665, 0.043), (0.70, 0.056), (0.712, 0.044)]
        for x, z, e, g, ink in ((x0 + 0.165 * k, -0.075, 1.0, 0.5, -0.045), (x0 + 0.435 * k, -0.06, 0.93, -0.35, 0.055)):
            pf = [(y * e, r * (1.04 if e < 1 else 1)) for y, r in P]; M.at(x, 0.022, z, rz=ink, rx=-0.05); vaso(M, 'barro', pf, seg=12, gira=g, oval=0.97, sharp=70)
            for s in (-1, 1): asa(M, 'barro', [(s * 0.043, 0.655 * e, 0), (s * 0.095, 0.668 * e, 0), (s * 0.112, 0.60 * e, 0), (s * 0.095, 0.515 * e, 0)], 0.0125, n=6)
            if e == 1.0: ovo(M, 'reboco', 0, 0.712, 0, 0.043, 0.016, seg=8, nv=3)
            M.pop()
        prancha(M, 'madeira', (x0 + 0.02, 0.27, 0.075), (x0 + 0.60 * k, 0.262, 0.08), 0.085, 0.024, seed=3, viva=0.012, n=5)
        for x in (x0 + 0.04, x0 + 0.585 * k): galho(M, 'madeira2', (x, 0, 0.075), (x, 0.25, 0.075), 0.022, seed=5, n=3, torto=0.006, seg=6)
        bloco_mole(M, 'barro', (x0 + 0.02, 0.0, -0.22), (x0 + 0.60 * k, 0.075, 0.10), r=0.03, n=(3, 1, 1), amp=0.004, seed=7, faces='xXYZ', arco=1)
        q = [(0.0, 0.10), (0.03, 0.125), (0.16, 0.172), (0.27, 0.165), (0.36, 0.118), (0.385, 0.112), (0.41, 0.128), (0.415, 0.120)]; X = w / 2 - 0.175; vaso(M, 'barro', q, X, 0.045, 0, seg=14, oval=0.96, gira=0.4)
        for s in (-1, 1): asa(M, 'barro', [(X + s * 0.118, 0.35, 0.05), (X + s * 0.178, 0.335, 0.05), (X + s * 0.17, 0.25, 0.05)], 0.012, n=5)
        tampa(M, 'madeira', X + 0.008, 0.05, 0.408, 0.128, 0.7, 0.045); pez(M, X, 0.045, raio_em(q), 0.10, 0.33, 1.75, 2)
        for x, z, y in ((x0 + 0.165 * k, -0.075, 0.70), (x0 + 0.435 * k, -0.06, 0.65), (X, 0.045, 0.41)): M.anchor('boca', x, y, z, 0.12, 0.12)
        M.anchor('tampo', X, 0.44, 0.045, 0.2, 0.2)
    def pitoi(M, w, d, h):
        # (the Greek's: the pithos, sunk a hand in its bed of stones, ropes of clay round its shoulder, a slab for a lid; the water jar with three handles; a little one, mended)
        x0 = -w / 2; k = w / 0.90; P = [(0.0, 0.10), (0.05, 0.135), (0.22, 0.205), (0.42, 0.232), (0.56, 0.205), (0.655, 0.142), (0.68, 0.135), (0.715, 0.165), (0.735, 0.160)]; X, Z = x0 + 0.245 * k, 0.0
        vaso(M, 'barro', P, X, Z, seg=15, oval=0.98, gira=0.3)
        for y in (0.36, 0.53): r = raio_em(P)(y); tubo(M, 'barro', [(X + math.cos(TAU * i / 12) * r, y, Z + math.sin(TAU * i / 12) * r * 0.98) for i in range(12)], 0.012, seg=4, closed=True, chao=None)
        M.at(X + 0.015, 0.735, Z, rx=0.03, rz=-0.03); torno(M, 'barro', [(0.0, 0.168), (0.006, 0.174), (0.020, 0.160), (0.022, 0.05), (0.05, 0.034), (0.052, 0.0001)], seg=14, cap0=False, cap1=False, sharp=50); M.pop()
        for i in range(4 if M.lod == 0 else 0): a = 0.5 + math.pi * 0.85 * i / 3; seixo(M, 'pedra', (X + math.cos(a) * 0.17, 0.022, Z + math.sin(a) * 0.17), (0.062, 0.042, 0.05), seed=110 + i, seg=6, nv=3, bruto=0.14)
        fuma(M, X, 0.0, Z, 0.34, 0.62, 0.5)
        q = [(0.0, 0.055), (0.012, 0.068), (0.03, 0.05), (0.13, 0.118), (0.25, 0.138), (0.33, 0.105), (0.375, 0.05), (0.46, 0.045), (0.485, 0.068), (0.49, 0.062)]; X2, Z2 = w / 2 - 0.29 * k, -0.075; vaso(M, 'barro', q, X2, Z2, seg=12, dentro='madeira2', fundo=0.03); faixa(M, 'pintura', q, 0.262, 0.30, X2, Z2, seg=12, fora=0.002)
        for s in (-1, 1): asa(M, 'barro', [(X2 + s * 0.125, 0.275, Z2), (X2 + s * 0.172, 0.29, Z2), (X2 + s * 0.128, 0.215, Z2)], 0.011, n=5)
        asa(M, 'barro', [(X2 + 0.03, 0.455, Z2 + 0.035), (X2 + 0.06, 0.46, Z2 + 0.09), (X2 + 0.062, 0.31, Z2 + 0.105)], 0.011, n=5)
        t = [(0.0, 0.06), (0.02, 0.075), (0.10, 0.108), (0.17, 0.10), (0.22, 0.066), (0.24, 0.076), (0.245, 0.07)]; X3, Z3 = w / 2 - 0.125, 0.115; vaso(M, 'barro', t, X3, Z3, seg=11, oval=0.95, torta=0.008, dentro='madeira2', fundo=0.03); pez(M, X3, Z3, raio_em(t), 0.05, 0.19, 1.2, 4); concha_pau(M, X3, Z3, 0.24, 2.5)
        for x, y, z in ((X, 0.73, Z), (X2, 0.48, Z2), (X3, 0.24, Z3)): M.anchor('boca', x, y, z, 0.12, 0.12)
        M.anchor('tampo', X + 0.09, 0.757, Z, 0.1, 0.2)
    def zires(M, w, d, h):
        # (the Nile's: the great zir, its point in a ring of mud, its clay left open so that the water sweats and cools — dark where it is wet —, a saucer of clay under its drip; two
        # slender ones on their stands, a band of blue)
        x0 = -w / 2; k = w / 0.90; X, Z = x0 + 0.24 * k, 0.0; P = [(0.05, 0.035), (0.13, 0.115), (0.30, 0.198), (0.45, 0.215), (0.58, 0.185), (0.665, 0.125), (0.70, 0.118), (0.725, 0.14), (0.74, 0.134)]
        torno(M, 'reboco', [(0.0, 0.205), (0.05, 0.20), (0.115, 0.165), (0.125, 0.14), (0.10, 0.115)], seg=14, x=X, z=Z, sharp=80, cap0=False, cap1=False)
        vaso(M, 'barro', P, X, Z, seg=16, dentro='madeira2', fundo=0.05, torta=0.006); fuma(M, X, 0.26, Z, 0.30, 0.5); fuma(M, X, 0.12, Z, 0.24, 0.35); concha_pau(M, X, Z, 0.735, -0.6)
        torno(M, 'barro', [(0.0, 0.055), (0.03, 0.085), (0.035, 0.08), (0.012, 0.045), (0.012, 0.0001)], seg=12, x=X + 0.13, z=Z + 0.175, cap0=False, cap1=False)
        q = [(0.09, 0.03), (0.16, 0.068), (0.30, 0.092), (0.40, 0.085), (0.46, 0.055), (0.53, 0.05), (0.555, 0.066), (0.56, 0.06)]
        for x, z, e, g in ((w / 2 - 0.31 * k, -0.08, 1.0, 0.0), (w / 2 - 0.115, 0.03, 0.84, 1.0)):
            pf = [(y * e, r * (1.06 if e < 1 else 1)) for y, r in q]; torno(M, 'barro', [(0.0, 0.082), (0.02, 0.068), (0.075, 0.058), (0.13, 0.072), (0.135, 0.064)], seg=12, x=x, z=z, cap0=False, cap1=False, sharp=80); vaso(M, 'barro', pf, x, z, seg=12, gira=g, oval=0.97)
            faixa(M, 'pintura', pf, 0.33 * e, 0.385 * e, x, z, seg=12, fora=0.002); ovo(M, 'reboco', x, 0.556 * e, z, 0.054, 0.03, seg=8, nv=4)
        for x, y, z in ((X, 0.735, Z), (w / 2 - 0.31 * k, 0.56, -0.08), (w / 2 - 0.115, 0.47, 0.03)): M.anchor('boca', x, y, z, 0.12, 0.12)
        M.anchor('tampo', w / 2 - 0.2 * k, 0.0, d / 2 - 0.09, 0.16, 0.14)
    def ollas(M, w, d, h):
        # (the Aztec's: round-bellied ollas, each in its ring of twisted reed, the biggest under a dish turned over, a red band and its thin line; a small one sits on the big one's neighbour)
        x0 = -w / 2; k = w / 0.90
        A = [(0.0, 0.05), (0.03, 0.12), (0.13, 0.205), (0.24, 0.222), (0.35, 0.18), (0.41, 0.125), (0.44, 0.118), (0.485, 0.152), (0.49, 0.145)]; X, Z = x0 + 0.24 * k, -0.01; vaso(M, 'barro', A, X, Z, 0.035, seg=14, oval=0.98); aro_palha(M, X, Z, 0.125, 0.05)
        faixa(M, 'pintura', A, 0.255, 0.315, X, Z, seg=14, fora=0.002, base=0.035); faixa(M, 'pintura', A, 0.345, 0.357, X, Z, seg=14, fora=0.002, base=0.035)
        torno(M, 'barro', [(0.0, 0.158), (0.012, 0.165), (0.05, 0.09), (0.062, 0.045), (0.075, 0.05), (0.075, 0.0001)], seg=12, x=X + 0.006, z=Z, y=0.523, cap0=False, cap1=False)
        B = [(0.0, 0.045), (0.025, 0.095), (0.11, 0.165), (0.20, 0.172), (0.28, 0.13), (0.315, 0.10), (0.35, 0.122), (0.354, 0.116)]; X2, Z2 = w / 2 - 0.235 * k, -0.055; vaso(M, 'barro', B, X2, Z2, 0.03, seg=13, oval=0.97, gira=0.8, torta=0.01); aro_palha(M, X2, Z2, 0.10, 0.045); pez(M, X2, Z2, raio_em([(y + 0.03, r) for y, r in B]), 0.12, 0.30, 1.35, 1)
        C = [(0.0, 0.04), (0.03, 0.08), (0.09, 0.112), (0.15, 0.10), (0.185, 0.068), (0.205, 0.082), (0.208, 0.076)]; vaso(M, 'barro', C, X2, Z2, 0.375, seg=10, dentro='madeira2', fundo=0.03); faixa(M, 'pintura', C, 0.10, 0.13, X2, Z2, seg=10, fora=0.002, base=0.375)
        D = [(0.0, 0.035), (0.02, 0.07), (0.07, 0.098), (0.12, 0.085), (0.148, 0.062), (0.168, 0.075), (0.17, 0.07)]; X3, Z3 = 0.075 * k, 0.15; vaso(M, 'barro', D, X3, Z3, 0.018, seg=11, dentro='madeira2', fundo=0.03); concha_pau(M, X3, Z3, 0.186, 0.9)
        for x, y, z in ((X, 0.52, Z), (X2, 0.58, Z2), (X3, 0.186, Z3)): M.anchor('boca', x, y, z, 0.12, 0.12)
        M.anchor('tampo', X, 0.6, Z, 0.09, 0.09)
    def barricas(M, w, d, h):
        # (the northerner's: a cask of split staves bound with withies, a tub half its height with a board on it, a pail on its cord; birch, ash and willow, and no iron)
        x0 = -w / 2; k = w / 0.90; H = 0.70; f = lambda y: 0.192 + 0.024 * math.sin(math.pi * y / H); X, Z = x0 + 0.225 * k, -0.01; M.at(X, 0, Z); aduelas(M, 'madeira', H, f, n=12, t=0.02, rings=4, part_dentro='madeira2'); fundo_tabuas(M, 'madeira', 0.175, H - 0.02, n=3)
        for y in (0.10, 0.155, 0.52, 0.575) if M.lod == 0 else (): r = f(y) + 0.004; tubo(M, 'madeira2', [(math.cos(TAU * i / 12) * r, y, math.sin(TAU * i / 12) * r) for i in range(12)], 0.0135, seg=4, closed=True, chao=None)
        M.pop(); H2 = 0.37; g = lambda y: 0.188 - 0.05 * y; X2, Z2 = w / 2 - 0.235 * k, -0.03; M.at(X2, 0, Z2, ry=0.4); aduelas(M, 'madeira2', H2, g, n=12, t=0.018, rings=3, part_dentro='madeira2', aberto=False, chime=0.03)
        for y in (0.07, 0.26) if M.lod == 0 else (): r = g(y) + 0.004; tubo(M, 'madeira2', [(math.cos(TAU * i / 12) * r, y, math.sin(TAU * i / 12) * r) for i in range(12)], 0.0135, seg=4, closed=True, chao=None)
        M.pop(); prancha(M, 'madeira', (X2 - 0.20, H2 + 0.026, Z2 - 0.055), (X2 + 0.185, H2 + 0.024, Z2 - 0.045), 0.15, 0.022, seed=9, viva=0.014, n=4); prancha(M, 'madeira', (X2 - 0.185, H2 + 0.024, Z2 + 0.10), (X2 + 0.2, H2 + 0.03, Z2 + 0.095), 0.135, 0.022, seed=10, viva=0.012, n=4)
        X3, Z3 = 0.03 * k, 0.135; H3 = 0.20; e = lambda y: 0.078 + 0.09 * y; M.at(X3, 0, Z3); aduelas(M, 'madeira', H3, e, n=10, t=0.013, rings=2, part_dentro='madeira2', aberto=True); r = e(0.13) + 0.004
        if M.lod == 0: tubo(M, 'madeira2', [(math.cos(TAU * i / 12) * r, 0.13, math.sin(TAU * i / 12) * r) for i in range(12)], 0.011, seg=4, closed=True, chao=None)
        corda(M, [(-0.094, 0.185, 0), (-0.075, 0.28, 0.01), (0.0, 0.315, 0.02), (0.075, 0.28, 0.01), (0.094, 0.185, 0)], 0.008, n=8); M.pop()
        for x, y, z in ((X, H, Z), (X2, H2 + 0.03, Z2), (X3, H3, Z3)): M.anchor('boca', x, y, z, 0.14, 0.14)
        M.anchor('tampo', X, H - 0.018, Z, 0.24, 0.24); M.anchor('tampo', X2, H2 + 0.03, Z2, 0.26, 0.2)
    def potes(M, w, d, h):
        # (the first cities': pots built by hand, coil on coil, rubbed with a pebble till they shine, two ears to lift them by; and the bin of clay for the grain, limed as the walls are, a board on it)
        x0 = -w / 2; k = w / 0.90; bx = 0.40 * k; bloco_mole(M, 'reboco', (x0 + 0.01, 0, -d / 2 + 0.008), (x0 + bx, 0.40, d / 2 - 0.05), r=0.045, n=(2, 2, 2), amp=0.006, seed=121, faces='xXYZ'); bloco_mole(M, 'pintura', (x0 + 0.008, 0.30, -d / 2 + 0.02), (x0 + bx + 0.003, 0.345, d / 2 - 0.046), r=0.02, n=(2, 1, 2), amp=0.004, seed=121, faces='xXZ', arco=1)
        prancha(M, 'madeira', (x0 + 0.03, 0.428, -0.105), (x0 + bx - 0.01, 0.424, -0.10), 0.19, 0.022, seed=12, viva=0.014, n=4); prancha(M, 'madeira', (x0 + 0.02, 0.424, 0.085), (x0 + bx + 0.01, 0.43, 0.08), 0.17, 0.022, seed=13, viva=0.014, n=4)
        P = [(0.0, 0.075), (0.02, 0.10), (0.16, 0.185), (0.30, 0.20), (0.42, 0.165), (0.50, 0.12), (0.525, 0.128), (0.528, 0.12)]; X, Z = w / 2 - 0.21 * k, -0.03; vaso(M, 'barro', P, X, Z, seg=15, oval=0.96, gira=0.5, torta=0.012, dentro='madeira2', fundo=0.05)
        for s in (-1, 1): asa(M, 'barro', [(X + s * 0.17, 0.40, Z + 0.02), (X + s * 0.215, 0.39, Z + 0.02), (X + s * 0.19, 0.32, Z + 0.02)], 0.015, n=5)
        pez(M, X, Z, raio_em(P), 0.14, 0.40, 1.9, 3)
        q = [(0.0, 0.05), (0.02, 0.07), (0.09, 0.115), (0.16, 0.108), (0.215, 0.08), (0.232, 0.088), (0.235, 0.08)]; X2, Z2 = 0.035 * k, 0.12; vaso(M, 'barro', q, X2, Z2, seg=13, oval=0.95, dentro='madeira2', fundo=0.03); concha_pau(M, X2, Z2, 0.23, 2.3)
        for s in (-1, 1): asa(M, 'barro', [(X2 + s * 0.10, 0.175, Z2), (X2 + s * 0.135, 0.17, Z2), (X2 + s * 0.118, 0.115, Z2)], 0.011, n=4)
        for x, y, z in ((X, 0.525, Z), (X2, 0.23, Z2), (x0 + bx / 2, 0.43, 0)): M.anchor('boca', x, y, z, 0.12, 0.12)
        M.anchor('tampo', x0 + bx / 2, 0.432, 0, bx - 0.1, d - 0.18)
    return {'anforas': anforas, 'pitoi': pitoi, 'zires': zires, 'ollas': ollas, 'barricas': barricas, 'potes': potes}[style]

# ------------------------------ a arca of each manner ------------------------------
def arca(style, fino=0):
    ch, jit = (0.007, 0.0) if fino else (0.010, 0.005)
    def corpo(M, w, d, y0, y1, n, part='madeira', seed=0, xf=0.03):
        """the four sides of boards: the front of n boards, the ends between"""
        x0, x1, z0, z1 = -w / 2 + xf, w / 2 - xf, -d / 2 + 0.03, d / 2 - 0.035; y = y0; L = [1.0 + (0.18 * math.sin(3 * k + seed) if not fino else 0) for k in range(n)]; t = sum(L)
        for k in range(n): y2 = y + (y1 - y0) * L[k] / t; tabua(M, part, (x0, y + 0.003, z1 - 0.028), (x1, y2 - 0.002, z1), ch=ch * 0.7, seed=seed + k, grain='x', jit=jit * 0.6); y = y2
        for s in (-1, 1): tabua(M, part, (s * (w / 2 - xf) - 0.014, y0, z0), (s * (w / 2 - xf) + 0.014, y1, z1 - 0.028), ch=ch * 0.7, seed=seed + 8 + s, grain='z', jit=jit * 0.5)
        caixa(M, 'madeira2', (x0, y0, z0), (x1, y1 - 0.01, z0 + 0.02), ch=0, grain='x')
        return x0, x1, z0, z1
    def tampas(M, w, d, y, n, esp=0.026, part='madeira', abre=0.012, seed=0, sobra=0.0):
        """the lid: its boards, and one corner of it that no longer comes down"""
        M.at(0, y, -d / 2 + 0.01, rx=-(0.0 if fino else abre / d * 1.2), rz=(0.0 if fino else abre * 0.7 / w))
        if fino: tampo(M, part, -w / 2 + 0.005, w / 2 - 0.005, 0.0, d - 0.012, 0.0, esp, n, along='x', gap=0.004, ch=0.007, seed=seed)
        else:
            z = 0.0
            for k in range(n): b = (d - 0.014) / n * (1.08 if k % 2 == 0 else 0.92); prancha(M, part, (-w / 2 + 0.008 + 0.004 * k, esp, z + b / 2), (w / 2 - 0.008, esp + 0.001 * k, z + b / 2 + 0.002), b - 0.005, esp, seed=seed + k, viva=0.006, n=5, lados=(1 if k == 0 else 0, 1 if k == n - 1 else 0)); z += b
        M.pop()
    def romano(M, w, d, h):
        # (planks nailed on two ends that go down to the floor and are its feet; a cleat over the crack of the front board; handles of cord)
        x0, x1, z0, z1 = corpo(M, w, d, 0.085, h - 0.036, 2, seed=130)
        for s in (-1, 1):
            a = s * (w / 2 - 0.045); tabua(M, 'madeira2', (a - 0.028, 0, z1 - 0.012), (a + 0.028, h - 0.036, z1 + 0.02), ch=ch, grain='y', seed=140 + s, jit=jit); tabua(M, 'madeira2', (a - 0.028, 0, z0 - 0.012), (a + 0.028, h - 0.036, z0 + 0.02), ch=ch, grain='y', seed=143 + s, jit=jit)
            corda(M, [(s * (w / 2 - 0.018), 0.34, -0.09), (s * (w / 2 - 0.004), 0.27, -0.05), (s * (w / 2 - 0.004), 0.255, 0.03), (s * (w / 2 - 0.018), 0.33, 0.08)], 0.010, n=7)
        if fino:
            for a in (-0.16, 0.16): caixa(M, 'bronze', (a - 0.018, 0.12, z1 - 0.002), (a + 0.018, h - 0.036, z1 + 0.006), ch=0.002, grain='y')
            caixa(M, 'bronze', (-0.05, h - 0.17, z1 - 0.002), (0.05, h - 0.06, z1 + 0.009), ch=0.003); tabua(M, 'madeira2', (x0 + 0.05, 0.085, z1), (x1 - 0.05, 0.125, z1 + 0.012), ch=0.006, grain='x')
        else:
            M.at(0.13, 0.30, z1 + 0.004, rz=0.10); tabua(M, 'madeira2', (-0.032, -0.15, 0), (0.032, 0.15, 0.016), ch=0.004, grain='y', seed=150, jit=0.004); M.pop()
            for y in (0.20, 0.40): ovo(M, 'madeira', 0.13, y, z1 + 0.02, 0.008, 0.008, 0.006, seg=5, nv=3)
        tampas(M, w, d, h - 0.036, 2, seed=160); M.anchor('tampo', 0, h - 0.006, 0, w - 0.12, d - 0.1)
    def grego(M, w, d, h):
        # (four posts, the boards let into them; a band of waves painted along its front, half gone where the knees rub it)
        x0, x1, z0, z1 = corpo(M, w, d, 0.13, h - 0.034, 2, seed=170, xf=0.045)
        for s in (-1, 1):
            for t in (z0 + 0.012, z1 - 0.012):
                a = s * (w / 2 - 0.034)
                if fino: torno(M, 'madeira2', [(0, 0.016), (0.03, 0.026), (0.06, 0.018), (0.10, 0.028), (0.125, 0.030)], seg=8, x=a, z=t); caixa(M, 'madeira2', (a - 0.026, 0.125, t - 0.026), (a + 0.026, h - 0.034, t + 0.026), ch=0.006, grain='y')
                else: tabua(M, 'madeira2', (a - 0.026, 0, t - 0.026), (a + 0.026, h - 0.034, t + 0.026), ch=0.010, grain='y', seed=180 + int(s * 2 + (t > 0)), jit=0.006)
        zf = z1 + 0.0015; y0 = h - 0.135; caixa(M, 'pintura', (x0 + 0.03, y0 - 0.035, zf - 0.004), (x1 - 0.03, y0 - 0.025, zf + 0.001), ch=0.0, grain='x'); n = 7 if M.lod == 0 else 0
        for k in range(n):
            a = x0 + 0.075 + (x1 - x0 - 0.15) * k / (n - 1); r = 0.021 if k not in (4,) else 0.015
            tubo(M, 'pintura', [(a + (r + 0.004 * j) * math.cos(-0.6 + j * 1.05), y0 + 0.008 + (r - 0.002 * j) * math.sin(-0.6 + j * 1.05), zf + 0.001) for j in range(5)] + [(a + 0.055, y0 - 0.028, zf + 0.001)], 0.0055, seg=4, chao=None, caps=False)
        tampas(M, w, d, h - 0.034, 2, seed=190, abre=0.010); M.anchor('tampo', 0, h - 0.006, 0, w - 0.12, d - 0.1)
    def egipcio(M, w, d, h):
        # (the coffer of the Nile, light, on four feet with a rail between, its lid low-pitched, two knobs and the cord that ties them, a border of blocks painted)
        x0, x1, z0, z1 = corpo(M, w, d, 0.115, h - 0.10, 2, seed=200)
        for s in (-1, 1):
            for t in (z0 + 0.01, z1 - 0.010): a = s * (w / 2 - 0.035); tabua(M, 'madeira', (a - 0.022, 0, t - 0.022), (a + 0.022, h - 0.10, t + 0.022), ch=ch * 0.8, grain='y', seed=210 + int(s * 2 + (t > 0)), jit=jit * 0.8)
        zf = z1 + 0.012; n = 11 if M.lod == 0 else 3
        for k in range(n):
            a = x0 + 0.03 + (x1 - x0 - 0.06) * k / n; b = a + (x1 - x0 - 0.06) / n - 0.012; caixa(M, 'pintura' if k % 2 == 0 else 'madeira2', (a, h - 0.165, z1 - 0.002), (b, h - 0.115, z1 + 0.0035), ch=0.0, grain='x')
        for y in (h - 0.18, h - 0.105): caixa(M, 'madeira2', (x0 + 0.02, y - 0.004, z1 - 0.002), (x1 - 0.02, y + 0.004, z1 + 0.005), ch=0.0, grain='x')
        M.at(0, h - 0.10, 0, rz=0.0 if fino else 0.012); P = M.p('madeira'); zz = d / 2 - 0.008; prancha(M, 'madeira', (-w / 2 + 0.01, 0.055, -zz * 0.5), (w / 2 - 0.01, 0.055, -zz * 0.5), zz, 0.022, seed=220, viva=0.0, n=3); M.pop()
        M.at(0, h - 0.10, 0, rz=0.0 if fino else 0.012); prancha(M, 'madeira', (-w / 2 + 0.01, 0.050, zz * 0.5), (w / 2 - 0.01, 0.050, zz * 0.5), zz, 0.022, seed=221, viva=0.0, n=3)
        for s in (-1, 1): M.at(s * (w / 2 - 0.03), 0, 0); tabua(M, 'madeira2', (-0.016, 0, -zz + 0.02), (0.016, 0.034, zz - 0.02), ch=0.004, grain='z', seed=223 + s); M.pop()
        ovo(M, 'madeira2', 0, 0.064, zz - 0.06, 0.02, 0.018, seg=8, nv=4); M.pop(); ovo(M, 'madeira2', 0, h - 0.20, z1 + 0.012, 0.02, 0.018, 0.016, seg=8, nv=4)
        corda(M, [(0.0, h - 0.028, zz - 0.045), (0.012, h - 0.07, zz + 0.0), (-0.004, h - 0.14, z1 + 0.018), (0.0, h - 0.19, z1 + 0.022)], 0.0055, n=7); M.anchor('tampo', 0, h - 0.045, 0, w - 0.14, d - 0.16)
    def nordico(M, w, d, h):
        # (the sea chest: its sides leaning in so that it does not turn over, its bottom hidden behind the end boards, a band of two cords plaited cut into its front; the lid of one thick plank, hollowed under)
        for s in (-1, 1):
            a = s * (w / 2 - 0.05); M.at(a, 0, 0, rz=s * 0.05); tabua(M, 'madeira2', (-0.02, 0, -d / 2 + 0.03), (0.02, h - 0.05, d / 2 - 0.03), ch=ch, grain='y', seed=230 + s, jit=jit); M.pop()
        z1 = d / 2 - 0.045
        for s in (-1, 1):
            M.at(0, 0.09, s * (z1 - 0.004), rx=-s * 0.05); tabua(M, 'madeira', (-w / 2 + 0.03, 0, -0.014), (w / 2 - 0.03, 0.19, 0.014), ch=ch, grain='x', seed=240 + s, jit=jit); tabua(M, 'madeira', (-w / 2 + 0.036, 0.193, -0.014), (w / 2 - 0.036, h - 0.14, 0.014), ch=ch, grain='x', seed=243 + s, jit=jit)
            if s > 0:
                n = 25 if M.lod == 0 else 0
                for f in (0, 1): 
                    if n: tubo(M, 'pintura' if f else 'madeira2', [(-w / 2 + 0.10 + (w - 0.20) * i / (n - 1), 0.275 + 0.03 * math.sin(i * math.pi / 3 + f * math.pi), 0.0155 + 0.003 * math.cos(i * math.pi / 3 + f * math.pi)) for i in range(n)], 0.0075, seg=4, chao=None)
                for y in (0.228, 0.322): caixa(M, 'madeira2', (-w / 2 + 0.08, y - 0.004, 0.013), (w / 2 - 0.08, y + 0.004, 0.018), ch=0.0, grain='x')
            M.pop()
        M.at(0, h - 0.05, 0, rz=0.0 if fino else 0.012); n = 6 if M.lod == 0 else 3; P = M.p('madeira')
        lamina(M, 'madeira', lambda u, v: (-w / 2 + 0.006 + (w - 0.012) * v, 0.012 + 0.036 * math.sin(math.pi * u) ** 0.8, d / 2 - 0.008 - (d - 0.016) * u), n, 2, uvs=(d, w))
        for s in (-1, 1): lamina(M, 'madeira', lambda u, v, s=s: (s * (w / 2 - 0.006), (0.012 + 0.036 * math.sin(math.pi * u) ** 0.8) * v - 0.012 * (1 - v), s * (-d / 2 + 0.008 + (d - 0.016) * u)), n, 1); caixa(M, 'madeira', (-w / 2 + 0.006, -0.012, s * (d / 2 - 0.02) - 0.012), (w / 2 - 0.006, 0.013, s * (d / 2 - 0.02) + 0.012), ch=0.003, grain='x')
        if fino:
            for a in (-0.2, 0.2): lamina(M, 'ferro', lambda u, v, a=a: (a - 0.017 + 0.034 * v, 0.0145 + 0.037 * math.sin(math.pi * u) ** 0.8, d / 2 - 0.006 - (d - 0.012) * u), n, 1)
        else: corda(M, [(-0.03, 0.03, d / 2 - 0.05), (-0.02, 0.0, d / 2 - 0.004), (0.0, -0.09, d / 2 - 0.022), (0.02, 0.0, d / 2 - 0.004), (0.03, 0.03, d / 2 - 0.05)], 0.008, n=8)
        M.pop(); M.anchor('tampo', 0, h - 0.008, 0, w - 0.14, d - 0.16)
    def petlacalli(M, w, d, h):
        # (the coffer of plaited reed, its lid coming down over it like another; a frame of canes at its edges, a band of red reed; light enough for one hand)
        x0, x1, z0, z1 = -w / 2 + 0.035, w / 2 - 0.035, -d / 2 + 0.035, d / 2 - 0.035; n = 8 if M.lod == 0 else 4; yl = h - 0.17
        def lado(a, b, y0, y1, fora, part='palha', m=n, amp=0.006, r=5):
            (ax, az), (bx, bz) = a, b; dx, dz = bx - ax, bz - az; L = math.hypot(dx, dz); nx, nz = dz / L, -dx / L; lamina(M, part, lambda u, v: (ax + dx * u + nx * (fora + amp * math.sin(TAU * r * v + (math.pi if int(u * m + 1e-6) % 2 else 0))), y0 + (y1 - y0) * v, az + dz * u + nz * (fora + amp * math.sin(TAU * r * v + (math.pi if int(u * m + 1e-6) % 2 else 0)))), m, 4 if M.lod == 0 else 1, uvs=(L, y1 - y0))
        C = [(x1, z1), (x0, z1), (x0, z0), (x1, z0)]
        for i in range(4):
            a, b = C[i], C[(i + 1) % 4]
            if i == 2: continue
            lado(a, b, 0.03, yl + 0.02, 0.0, m=n if i % 2 == 0 else 6); lado(a, b, yl, h - 0.012, 0.022, m=n if i % 2 == 0 else 6, r=2); lado(a, b, yl + 0.045, yl + 0.085, 0.030, 'pintura', m=n if i % 2 == 0 else 6, amp=0.003, r=1)
        k = 0.022
        lamina(M, 'palha', lambda u, v: (x0 - k + (x1 - x0 + 2 * k) * u, h - 0.014 + 0.006 * math.sin(TAU * 5 * u) * math.cos(TAU * 3 * v) + 0.004 * math.sin(math.pi * u) * math.sin(math.pi * v), z1 + k - (z1 - z0 + 2 * k) * v), 9, 6, uvs=(w, d))
        for i, (cx, cz) in enumerate(C):
            sx, sz = (1 if cx > 0 else -1), (1 if cz > 0 else -1); tubo(M, 'madeira', [(cx, 0.02, cz), (cx, yl, cz)], 0.012, seg=5, chao=None); tubo(M, 'madeira', [(cx + sx * 0.021, yl - 0.006, cz + sz * 0.021), (cx + sx * 0.021, h - 0.012, cz + sz * 0.021)], 0.012, seg=5, chao=None)
        for (a, b) in ((C[0], C[1]), (C[1], C[2]), (C[3], C[0])):
            for y, f, r in ((0.028, 0.004, 0.013), (yl, 0.026, 0.010), (h - 0.014, 0.024, 0.011)):
                dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz); nx, nz = dz / L, -dx / L; tubo(M, 'madeira', [(a[0] + nx * f - dx / L * f, y, a[1] + nz * f - dz / L * f), (b[0] + nx * f + dx / L * f, y, b[1] + nz * f + dz / L * f)], r, seg=5, chao=None)
        corda(M, [(-0.12, h - 0.02, z1 + 0.026), (-0.10, yl - 0.05, z1 + 0.032), (0.0, yl - 0.09, z1 + 0.022), (0.10, yl - 0.05, z1 + 0.032), (0.12, h - 0.02, z1 + 0.026)], 0.007, n=9); M.anchor('tampo', 0, h - 0.002, 0, w - 0.14, d - 0.14)
    def classico(M, w, d, h):
        # (the first cities': a bin of clay smoothed by hand and limed with the wall, a line of red at its shoulder, two holes for the hands; its lid of split boards)
        bloco_mole(M, 'reboco', (-w / 2 + 0.012, 0, -d / 2 + 0.008), (w / 2 - 0.012, h - 0.045, d / 2 - 0.02), r=0.05, n=(4, 2, 2), amp=0.007, seed=250, faces='xXYZ'); bloco_mole(M, 'pintura', (-w / 2 + 0.010, h - 0.155, -d / 2 + 0.02), (w / 2 - 0.010, h - 0.115, d / 2 - 0.0165), r=0.016, n=(4, 1, 2), amp=0.007, seed=250, faces='xXZ', arco=1)
        for s in (-1, 1): ovo(M, 'madeira2', s * 0.2, h - 0.23, d / 2 - 0.031, 0.05, 0.022, 0.012, seg=10, nv=4); tubo(M, 'reboco', [(s * 0.2 + 0.062 * math.cos(TAU * i / 10), h - 0.23 + 0.034 * math.sin(TAU * i / 10), d / 2 - 0.023) for i in range(10)], 0.010, seg=4, closed=True, chao=None)
        M.at(0, h - 0.045, 0, rz=0.0 if fino else 0.014); L = (0.30, 0.27, 0.25) if not fino else (0.28, 0.28, 0.28); x = -w / 2 + 0.004; t = sum(L)
        for k, l in enumerate(L): l = l / t * (w - 0.008); prancha(M, 'madeira', (x + l / 2, 0.028, -d / 2 + 0.006 + 0.006 * (k % 2)), (x + l / 2, 0.026 + 0.004 * (k % 2), d / 2 - 0.006 - 0.008 * ((k + 1) % 2)), l - 0.006, 0.024, seed=256 + k, viva=0.004 if fino else 0.010, n=4); x += l
        for s in (-1, 1): tabua(M, 'madeira2', (-w / 2 + 0.05, 0.026, s * 0.13 - 0.018), (w / 2 - 0.05, 0.042, s * 0.13 + 0.018), ch=0.005, grain='x', seed=260 + s, jit=jit)
        M.pop(); M.anchor('tampo', 0, h - 0.003, 0, w - 0.14, d - 0.14)
    return {'romano': romano, 'grego': grego, 'egipcio': egipcio, 'nordico': nordico, 'petlacalli': petlacalli, 'classico': classico}[style]

# ------------------------------ baskets ------------------------------
def cesto(style):
    def vime(M, w, d, h):
        # (two of osier: the deep one with its lid of the same, hung by a loop, and the wide one, open, a cloth thrown over its lip)
        X = -w / 2 + 0.215; cesta(M, X, -0.01, 0.20, 0.36, seg=13, voltas=6, boca=0.94, aberta=False, faixa_em=(4,)); torno(M, 'palha', [(0.36, 0.195), (0.385, 0.19), (0.41, 0.13), (0.43, 0.0001)], seg=13, x=X, z=-0.01, cap0=False, cap1=False, sharp=80); tubo(M, 'palha', [(X + 0.03 * math.cos(t), 0.435 + 0.03 * math.sin(t), -0.01) for t in (0, 0.8, 1.57, 2.34, 3.14)], 0.007, seg=5, chao=None)
        X2 = w / 2 - 0.165; cesta(M, X2, 0.05, 0.14, 0.21, seg=11, voltas=4, boca=1.10, oval=0.92)
        for s in (-1, 1): asa(M, 'palha', [(X2 + s * 0.145, 0.2, 0.02), (X2 + s * 0.15, 0.265, 0.05), (X2 + s * 0.145, 0.2, 0.08)], 0.010, n=5)
        M.anchor('cesto', X2, 0.12, 0.05, 0.22, 0.2); M.anchor('tampo', X, 0.42, -0.01, 0.2, 0.2)
    def espiral(M, w, d, h):
        # (two of coiled straw, sewn round on round, their dyed rounds making the pattern; the lid a cone)
        X = -w / 2 + 0.205; cesta(M, X, -0.02, 0.19, 0.29, seg=14, voltas=6, boca=1.02, aberta=False, faixa_em=(1, 3)); torno(M, 'palha', [(0.285, 0.205), (0.31, 0.205), (0.40, 0.10), (0.445, 0.03), (0.475, 0.0001)], seg=14, x=X, z=-0.02, cap0=False, cap1=False, sharp=60); torno(M, 'pintura', [(0.335, 0.1797), (0.365, 0.1457)], seg=14, x=X, z=-0.02, cap0=False, cap1=False)
        X2 = w / 2 - 0.17; cesta(M, X2, 0.04, 0.15, 0.15, seg=12, voltas=4, boca=1.08, faixa_em=(2,)); M.anchor('cesto', X2, 0.08, 0.04, 0.24, 0.24); M.anchor('tampo', X, 0.29, -0.02, 0.0, 0.0)
    return {'vime': vime, 'espiral': espiral}[style]

def cesto_pendurado(style):
    def vara(M, w, d, h):
        # (a pole on two forked pegs in the wall, two baskets on their cords, one lower than the other: out of the reach of the mice)
        z = 0.0; galho(M, 'madeira2', (-w / 2 + 0.01, h - 0.045, z), (w / 2 - 0.01, h - 0.035, z), 0.016, seed=15, n=6, torto=0.012, seg=6, ponta=0.8, chao=None)
        for s in (-1, 1): galho(M, 'madeira2', (s * (w / 2 - 0.09), h - 0.10, -d / 2 + 0.004), (s * (w / 2 - 0.09), h - 0.05, z + 0.03), 0.014, seed=17 + s, n=3, torto=0.004, seg=5, chao=None)
        for x, y, r, a, fx in ((-0.175, 0.045, 0.125, 0.17, (2,)), (0.17, 0.11, 0.105, 0.13, ())):
            cesta(M, x, z, r, a, y=y, seg=11, voltas=4, boca=1.10, faixa_em=fx)
            for t in (0.5, 2.6, 4.7) if M.lod == 0 else (0.5,): corda(M, [(x + math.cos(t) * r * 1.08, y + a, z + math.sin(t) * r * 1.08), (x + math.cos(t) * r * 0.4, (y + a + h - 0.06) / 2 + 0.02, z + math.sin(t) * r * 0.4), (x, h - 0.05, z)], 0.0055, n=4)
            no(M, x, h - 0.045, z, 0.02); M.anchor('cesto', x, y + 0.07, z, r * 1.6, r * 1.6)
    return {'vara': vara}[style]

# ------------------------------ o nicho and a prateleira ------------------------------
def nicho(style):
    def moldura(M, w, d, h, arcado=True):
        # (a hole left in the wall when it was built: its lip of clay thumbed round, its floor a board, its back dark with the smoke of the lamp)
        r = 0.028; z = d / 2 - r - 0.004; zb = -d / 2 + 0.01; a = w / 2 - r - 0.02; y0 = 0.045; ys = h - a * 0.62 - r if arcado else h - r - 0.02
        cab = [(-a * math.cos(math.pi * k / 8), ys + a * 0.62 * math.sin(math.pi * k / 8)) for k in range(9)] if arcado else [(-a, ys), (-a * 0.96, ys + 0.012), (0, ys + 0.004), (a * 0.96, ys + 0.012), (a, ys)]
        pts = [(-a, y0), (-a, (y0 + ys) / 2)] + cab + [(a, (y0 + ys) / 2), (a, y0)]
        tubo(M, 'reboco', [(x, y, z) for x, y in pts], r, seg=8 if M.lod == 0 else 5, chao=None); n = len(pts) - 1
        lamina(M, 'reboco', lambda u, v: (lambda p: (p[0], p[1], z - (z - zb) * v))(pts[min(n, int(round(u * n)))]), n, 1)
        cy = (y0 + ys) / 2; F = lambda p: (p[0] * (1 + (r + 0.004) / a), p[1] + ((r + 0.004) * min(1.0, max(0.0, (p[1] - cy) / (h - cy))) if p[1] > cy else 0), 0); lamina(M, 'reboco', lambda u, v: (lambda p: (p[0], p[1], z - 0.004 - (z - zb) * v))(F(pts[n - min(n, int(round(u * n)))])), n, 1)
        volta = pts + [pts[0]]; lamina(M, 'reboco', lambda u, v: (lambda p: (p[0] * v, cy + (p[1] - cy) * v, zb + 0.002))(volta[int(round(u * (n + 1)))]), n + 1, 3 if M.lod == 0 else 1, uvs=(1.6, 0.3))
        prancha(M, 'madeira', (-w / 2 + 0.012, y0 + 0.004, (z + zb) / 2 + 0.01), (w / 2 - 0.012, y0 + 0.006, (z + zb) / 2 + 0.01), z - zb + 0.03, 0.03, seed=19, viva=0.006, n=5, lados=(0, 1)); fuma(M, 0, h * 0.7, zb, 0.42, 0.46, 1.2); fuma(M, 0, h * 0.3, zb, 0.4, 0.3)
        M.anchor('prateleira', 0, y0 + 0.006, (z + zb) / 2 + 0.01, w - 0.16, z - zb - 0.02)
    return {'arco': lambda M, w, d, h: moldura(M, w, d, h, True), 'reto': lambda M, w, d, h: moldura(M, w, d, h, False)}[style]

def prateleira_parede(style, fino=0):
    def tabua_so(M, w, d, h):
        # (one board on two brackets cut from the crook of a branch, three pegs under its edge. Nothing on it: it holds what the house has)
        if fino: tabua(M, 'madeira', (-w / 2 + 0.006, 0.19, -d / 2 + 0.004), (w / 2 - 0.006, 0.216, d / 2 - 0.006), ch=0.007, grain='x', seed=270); caixa(M, 'pintura', (-w / 2 + 0.004, 0.196, d / 2 - 0.007), (w / 2 - 0.004, 0.208, d / 2 - 0.003), ch=0.0, grain='x')
        else: prancha(M, 'madeira', (-w / 2 + 0.008, 0.216, 0.0), (w / 2 - 0.008, 0.212, 0.002), d - 0.02, 0.026, seed=21, viva=0.016, n=7, lados=(0, 1))
        for s in (-1, 1):
            x = s * (w / 2 - 0.13); tubo(M, 'madeira2', curva([(x, 0.02, -d / 2 + 0.018), (x, 0.09, -d / 2 + 0.03), (x, 0.15, -0.02), (x, 0.185, d / 2 - 0.05)], 6), 0.017, seg=6, rs=[0.021, 0.02, 0.018, 0.017, 0.015, 0.013], chao=None); galho(M, 'madeira2', (x, 0.0, -d / 2 + 0.016), (x, 0.19, -d / 2 + 0.016), 0.016, seed=23 + s, n=3, torto=0.003, seg=6, ponta=1.0, chao=None)
        tabua(M, 'madeira2', (-w / 2 + 0.05, 0.10, -d / 2 + 0.004), (w / 2 - 0.05, 0.145, -d / 2 + 0.022), ch=0.005, grain='x', seed=273, jit=0.004)
        for k in range(3): x = -0.25 + 0.25 * k + 0.01 * (k == 1); galho(M, 'madeira', (x, 0.122, -d / 2 + 0.015), (x + 0.004, 0.142, -d / 2 + 0.085), 0.0095, seed=25 + k, n=3, torto=0.002, seg=6, ponta=1.15, chao=None); M.anchor('gancho', x, 0.13, -d / 2 + 0.07, 0.16, 0.08)
        M.anchor('prateleira', 0, 0.216, 0.0, w - 0.06, d - 0.05)
    def cordas(M, w, d, h):
        # (the board of the south hangs: two cords from two pegs, knotted under it)
        prancha(M, 'madeira', (-w / 2 + 0.008, 0.075, 0.0), (w / 2 - 0.008, 0.072, 0.0), d - 0.02, 0.022, seed=27, viva=0.0 if fino else 0.014, n=6, lados=(0, 1)); 
        if fino: caixa(M, 'pintura', (-w / 2 + 0.006, 0.056, d / 2 - 0.014), (w / 2 - 0.006, 0.070, d / 2 - 0.008), ch=0.0, grain='x')
        for s in (-1, 1):
            x = s * (w / 2 - 0.10); galho(M, 'madeira2', (x, h - 0.045, -d / 2 + 0.004), (x, h - 0.03, -d / 2 + 0.075), 0.012, seed=29 + s, n=3, torto=0.002, seg=6, ponta=1.1, chao=None)
            corda(M, [(x, h - 0.035, -d / 2 + 0.055), (x, 0.17, 0.03), (x, 0.052, d / 2 - 0.022), (x, 0.044, 0.0), (x, 0.052, -d / 2 + 0.02), (x, h - 0.04, -d / 2 + 0.045)], 0.0065, n=9, seg=5); no(M, x, 0.045, d / 2 - 0.03, 0.013)
        for k in range(3): x = -0.2 + 0.2 * k; galho(M, 'madeira', (x, 0.03, -d / 2 + 0.004), (x, 0.045, -d / 2 + 0.07), 0.009, seed=33 + k, n=3, torto=0.002, seg=5, ponta=1.1, chao=None); M.anchor('gancho', x, 0.035, -d / 2 + 0.055, 0.16, 0.08)
        M.anchor('prateleira', 0, 0.075, 0.0, w - 0.1, d - 0.05)
    return {'tabua': tabua_so, 'cordas': cordas}[style]

# ------------------------------ a tábua of who lost a house ------------------------------
def tabua_trouxa(style):
    def duas_pedras(M, w, d, h):
        # (a board that was a door's, on two stones that were a wall's: what they saved stands on it, by what they have. Swept, straight against the wall)
        for s, sd in ((-1, 1), (1, 4)): seixo(M, 'pedra', (s * (w / 2 - 0.17), 0.07, -0.01), (0.105, 0.085, 0.14), seed=280 + sd, seg=9, nv=5, bruto=0.12, quebrada=True)
        prancha(M, 'madeira', (-w / 2 + 0.01, 0.182, -0.085), (w / 2 - 0.012, 0.176, -0.08), 0.235, 0.03, seed=35, viva=0.008, n=7, vira=-0.008); prancha(M, 'madeira', (-w / 2 + 0.05, 0.178, 0.115), (w / 2 - 0.03, 0.180, 0.12), 0.15, 0.028, seed=36, viva=0.016, n=6, vira=-0.006)
        for x in (-0.26, 0.24): tabua(M, 'madeira2', (x - 0.03, 0.178, -0.19), (x + 0.03, 0.194, 0.18), ch=0.005, grain='z', seed=284 + int(x > 0), jit=0.004)
        for x, z in ((-0.26, -0.12), (-0.26, 0.12), (0.24, -0.1), (0.24, 0.13)): ovo(M, 'madeira2', x, 0.196, z, 0.009, 0.006, seg=5, nv=3)
        M.anchor('tampo', -0.02, 0.182, -0.02, 0.4, d - 0.12); M.anchor('tampo', 0.345, 0.182, -0.02, 0.13, d - 0.14)
    return {'duas-pedras': duas_pedras}[style]
