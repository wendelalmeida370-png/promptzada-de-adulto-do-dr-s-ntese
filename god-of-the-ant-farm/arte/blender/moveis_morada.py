# moveis_morada: where a household eats, sits, grinds, weaves, rocks its child and sleeps (the interiors 3, the wave B, the front B5 — D-1542): the Roman's
# table against the wall with its bench, the bench with the eating board between two, the Greek's bench at the back and the loom that takes its place in a house
# that weaves, the mat of who eats on the ground, the quern on its bench of mud, the metate on its three feet, the bench of the North where one sleeps, the
# cradle of each people. Two hands, one drawing: the rough — the board with its bark, the leg that was a branch, the one that was changed — and the planed
# ('~rico'). No dish, no bread, no pan on any of them (rule 980): what is eaten is the decoration's, by what the house has. The seats, the tops and the beds are where
# the plan has them (js/int-moveis.js). The frame, the parts and the rules: moveis_pecas.py; the hand: moveis_mao.py.
import math
from moveis_forma import caixa, tabua, tampo, torno, cilindro, perna_torneada, tubo, curva, arco_pts, lamina, almofada, ovo, pedra, tora, TAU
from moveis_mao import bloco_mole, seixo, prancha, galho, trama, cesta, corda, no, fuma, onda

def cavilha(M, x, y, z, r=0.009): ovo(M, 'madeira2', x, y, z, r, r * 0.6, seg=6, nv=3)

def pele(M, x0, x1, z0, z1, y, seed=0, part='couro', cai=0.0, n=(6, 5)):
    """a fleece or a folded throw lying on a seat, its edge uneven, one side of it falling over the front (cai)"""
    w = onda(seed, 0.012, 1.4); f = lambda u, v: (x0 + (x1 - x0) * u + w(u, 0, v) * (1 if 0.02 < v < 0.98 else 1.8), y + 0.016 + w(u * 2, 1, v * 2) * 0.5 - (max(0.0, v - 0.80) / 0.20) ** 1.4 * cai, z0 + (z1 - z0) * min(v, 0.86 if cai else 1.0) + (max(0.0, v - 0.86) * 0.05 if cai else 0) + w(v, 0, u) * 0.6)
    lamina(M, part, f, n[0], n[1], both=bool(cai), uvs=(x1 - x0, z1 - z0))

def manta(M, x0, x1, z0, z1, y, dobras=3, part='pano', faixa_=None, seed=0):
    """a blanket folded: its folds seen at the front edge, one over another"""
    e = 0.021
    for k in range(dobras):
        d = 0.006 * ((k * 5 + seed) % 3 - 1); almofada(M, part, (x0 + d, y + e * k, z0), (x1 + d, y + e * (k + 1) + 0.003, z1 - 0.004 * k), e=0.30, nu=8, nv=4)
    if faixa_: lamina(M, faixa_, lambda u, v: (x0 + (x1 - x0) * (0.70 + 0.16 * v) + 0.0, y + e * dobras + 0.0045 - 0.012 * (max(0.0, abs(2 * u - 1) - 0.86) / 0.14) ** 2, z0 + 0.012 + (z1 - z0 - 0.024) * u), 6, 1)

# ------------------------------ a mesa de parede and its bench ------------------------------
def mesa_parede(style, mao=1, fino=0):
    def romana(M, w, d, h):
        # (a board let into the wall on a ledger, held in front by one leg; along its front a bench for two, at its end a block for the third. mao −1: the end on the other side)
        s = mao; jit = 0.0 if fino else 0.005; X = lambda x: x * s; seat = 0.45; xe = 0.205
        def tab(part, a, b, **k): caixa(M, part, (min(X(a[0]), X(b[0])), a[1], a[2]), (max(X(a[0]), X(b[0])), b[1], b[2]), **k)
        z0 = -d / 2 + 0.004; tab('madeira2', (-w / 2 + 0.02, h - 0.10, z0), (xe - 0.03, h - 0.036, z0 + 0.035), ch=0.006, grain='x', jit=jit)
        if fino:
            for k in range(2): tab('madeira', (-w / 2 + 0.006, h - 0.034, z0 + 0.232 * k + 0.002), (xe, h - 0.001 * k, z0 + 0.232 * (k + 1) - 0.002), ch=0.008, grain='x')
            perna_torneada(M, 'madeira2', X(xe - 0.05), z0 + 0.42, 0.0, h - 0.034, 0.03, 'bulbo', 9); tab('pintura', (-w / 2 + 0.004, h - 0.026, z0 + 0.463), (xe + 0.002, h - 0.010, z0 + 0.467), ch=0.0, grain='x')
            tab('madeira2', (xe - 0.075, h - 0.075, z0 + 0.04), (xe - 0.03, h - 0.034, z0 + 0.44), ch=0.005, grain='z')
        else:
            for k, (b, y) in enumerate(((0.25, 0.0), (0.215, -0.004))): z = z0 + (0.125 if k == 0 else 0.36); prancha(M, 'madeira', (X(-w / 2 + 0.008), h + y, z), (X(xe - 0.012 * k), h + y * 0.4, z + 0.004), b - 0.004, 0.034, seed=300 + k, viva=0.014, n=7, lados=(0, 1) if s > 0 else (1, 0)) if k else prancha(M, 'madeira', (X(-w / 2 + 0.008), h, z), (X(xe), h, z), b - 0.004, 0.034, seed=300, viva=0.0, n=5)
            galho(M, 'madeira2', (X(xe - 0.045), 0, z0 + 0.46), (X(xe - 0.06), h - 0.034, z0 + 0.40), 0.03, seed=303, n=5, torto=0.018, seg=7, ponta=0.9)
            M.at(X(xe - 0.06), h - 0.036, z0 + 0.24); tabua(M, 'madeira2', (-0.03, -0.022, -0.2), (0.03, 0.0, 0.2), ch=0.004, grain='z', seed=304, jit=0.004); M.pop()
        # (the bench along the front, its boards on two stumps — one of them, a stone's too short, on a wedge —, and the block at the end)
        nb = d / 2 - 0.18
        if fino:
            tab('madeira', (-w / 2 + 0.006, seat - 0.036, nb - 0.17), (w / 2 - 0.006, seat, nb + 0.172), ch=0.009, grain='x')
            for a in (-w / 2 + 0.13, w / 2 - 0.13): tab('madeira2', (a - 0.02, 0, nb - 0.14), (a + 0.02, seat - 0.036, nb + 0.14), ch=0.008, grain='y')
            tab('madeira2', (-w / 2 + 0.15, 0.13, nb - 0.018), (w / 2 - 0.15, 0.17, nb + 0.018), ch=0.006, grain='x'); tab('madeira', (xe + 0.025, seat - 0.036, z0 + 0.03), (w / 2 - 0.006, seat, nb - 0.176), ch=0.009, grain='z'); tab('madeira2', (xe + 0.06, 0, z0 + 0.05), (w / 2 - 0.04, seat - 0.036, z0 + 0.09), ch=0.006, grain='y')
        else:
            prancha(M, 'madeira', (X(-w / 2 + 0.008), seat, nb), (X(w / 2 - 0.010), seat - 0.003, nb + 0.003), 0.335, 0.042, seed=306, viva=0.016, n=8)
            for a, e in ((-w / 2 + 0.17, 0.0), (w / 2 - 0.16, 0.022)): cilindro(M, 'madeira2', X(a), e, nb, 0.105 - e, seat - 0.042 - e, seg=9, ch=0.012, oval=1.08)
            tab('madeira2', (w / 2 - 0.25, 0, nb - 0.07), (w / 2 - 0.09, 0.022, nb + 0.05), ch=0.004, grain='x', jit=0.004)
            tora(M, 'madeira2', (X(xe + 0.18), 0.0, z0 + 0.245), (X(xe + 0.18), seat - 0.004, z0 + 0.245), 0.148, seg=11, seed=308, cerne='madeira')
        M.anchor('tampo', X((xe - w / 2) / 2), h, z0 + 0.235, w / 2 + xe - 0.06, 0.42)
        for a, z in ((-0.32, z0 + 0.36), (0.09, z0 + 0.36), (xe - 0.10, z0 + 0.17), (-0.34, z0 + 0.13)): M.anchor('lugar', X(a), h, z, 0.24, 0.18)
    return {'romana': romana}[style]

# ------------------------------ a mesa da casa between its two benches ------------------------------
def mesa_casa(style):
    def de_pranchas(M, w, d, h):
        # (the board of a house that eats sitting: three planks of one trunk on two pairs of splayed legs, a rail between them where the feet go; a bench on
        # each long side — on one alone where the piece is narrow, the board then to the wall — low, on split stumps. The plan seats who eats at w/2 − 0,16)
        dois = w >= 1.05; tw = w - 0.72 if dois else w - 0.40; ta = 0.0 if dois else -0.20; seat = 0.45; L = d - 0.05; n = 3 if tw > 0.5 else 2
        M.at(ta, 0, 0, ry=math.pi / 2)
        for k in range(n): b = tw / n; z = -tw / 2 + b * (k + 0.5); prancha(M, 'madeira', (-L / 2 + 0.010 * (k % 2), h - 0.002 * (k == 1), z), (L / 2 - 0.012 * ((k + 1) % 2), h - 0.003 * (k == 0), z + 0.002), b - 0.004, 0.036, seed=330 + k, viva=0.012, n=7, lados=(1 if k == 0 else 0, 1 if k == n - 1 else 0))
        for e in (-1, 1):
            x = e * (L / 2 - 0.17); M.at(x, h - 0.037, 0); tabua(M, 'madeira2', (-0.035, -0.045, -tw / 2 + 0.05), (0.035, 0.0, tw / 2 - 0.05), ch=0.006, grain='z', seed=334 + e, jit=0.003); M.pop()
            for q in (-1, 1): galho(M, 'madeira2', (x + e * 0.05, 0.0, q * (tw / 2 - 0.035)), (x, h - 0.075, q * (tw / 2 - 0.115)), 0.030, seed=336 + e + 3 * q, n=5, torto=0.014, seg=7, ponta=0.88)
        galho(M, 'madeira2', (-L / 2 + 0.20, 0.175, 0.012), (L / 2 - 0.20, 0.182, -0.010), 0.022, seed=342, n=6, torto=0.014, seg=6, ponta=0.92)
        for e in (-1, 1): x = e * (L / 2 - 0.145); M.at(x, 0.18, 0); tabua(M, 'madeira2', (-0.018, -0.022, -tw / 2 + 0.045), (0.018, 0.022, tw / 2 - 0.045), ch=0.005, grain='z', seed=344 + e, jit=0.002); M.pop()
        M.pop()
        for j, s in enumerate((-1, 1) if dois else (1,)):
            M.at(s * (w / 2 - 0.16), 0, 0, ry=math.pi / 2); prancha(M, 'madeira', (-L / 2 + 0.012, seat, 0), (L / 2 - 0.006, seat - 0.004, 0.003), 0.285, 0.042, seed=346 + j, viva=0.018, n=7)
            for k, e in enumerate((-1, 1)): cilindro(M, 'madeira2', e * (L / 2 - 0.19), 0.0, 0.004 * e, 0.098 + 0.007 * ((k + j) % 2), seat - 0.042, seg=9, ch=0.012, oval=1.12)
            M.pop()
        M.anchor('tampo', ta, h, 0, tw - 0.06, L - 0.10); X = (tw / 2 - 0.125)
        for s in ((-1, 1) if dois else (1,)):
            for z in (-1, 1): M.anchor('lugar', ta + s * X, h, z * (L / 4 - 0.01), 0.20, 0.26)
    return {'pranchas': de_pranchas}[style]

# ------------------------------ o banco de comer, and its board ------------------------------
def banco_comer(style, fino=0):
    def tabuinha(M, w, h, d):
        # (the board between the two who eat, on two cleats: what is shared stands on it)
        for t in (-1, 1): caixa(M, 'madeira2', (-0.078, h, t * 0.105 - 0.012), (0.078, h + 0.016, t * 0.105 + 0.012), ch=0.003, grain='x')
        if fino: tabua(M, 'madeira', (-0.09, h + 0.016, -d / 2 + 0.03), (0.09, h + 0.034, d / 2 - 0.03), ch=0.005, grain='z', seed=312)
        else: prancha(M, 'madeira', (0.004, h + 0.034, -d / 2 + 0.025), (-0.004, h + 0.034, d / 2 - 0.02), 0.18, 0.018, seed=313, viva=0.008, n=4)
        M.anchor('tampo', 0, h + 0.034, 0, 0.16, d - 0.09)
        for t in (-1, 1): M.anchor('lugar', 0, h + 0.034, t * 0.078, 0.15, 0.14)
    def romano(M, w, d, h):
        # (a thick plank on two plank ends, a half round cut from the foot of each; one end has been changed, of another wood)
        if fino: tabua(M, 'madeira', (-w / 2 + 0.006, h - 0.038, -d / 2 + 0.006), (w / 2 - 0.006, h, d / 2 - 0.006), ch=0.010, grain='x', seed=315); tabua(M, 'madeira2', (-w / 2 + 0.16, 0.20, -0.02), (w / 2 - 0.16, 0.25, 0.02), ch=0.006, grain='x', seed=316)
        else: prancha(M, 'madeira', (-w / 2 + 0.008, h, 0), (w / 2 - 0.008, h - 0.004, 0.003), d - 0.014, 0.044, seed=317, viva=0.018, n=8)
        for s in (-1, 1):
            x = s * (w / 2 - 0.15); q = 'madeira2' if fino or s < 0 else 'madeira'; t = 0.018 if fino else 0.02 + 0.004 * s
            for e in (-1, 1): caixa(M, q, (x - t, 0, e * 0.105 - 0.045), (x + t, 0.13, e * 0.105 + 0.045), ch=0.007, grain='y', jit=0.0 if fino else 0.004, seed=318 + s)
            caixa(M, q, (x - t, 0.125, -0.15), (x + t, h - 0.036, 0.15), ch=0.007, grain='y', jit=0.0 if fino else 0.004, seed=320 + s)
        tabuinha(M, w, h, d)
    def grego(M, w, d, h):
        # (four legs splayed, pinned through the seat: their heads show on it)
        if fino: tabua(M, 'madeira', (-w / 2 + 0.006, h - 0.034, -d / 2 + 0.006), (w / 2 - 0.006, h, d / 2 - 0.006), ch=0.012, grain='x', seed=325); caixa(M, 'pintura', (-w / 2 + 0.03, h - 0.026, d / 2 - 0.0075), (w / 2 - 0.03, h - 0.010, d / 2 - 0.004), ch=0.0, grain='x')
        else: prancha(M, 'madeira', (-w / 2 + 0.008, h, 0), (w / 2 - 0.008, h - 0.002, 0.0), d - 0.014, 0.038, seed=326, viva=0.014, n=8)
        for s in (-1, 1):
            for t in (-1, 1):
                a, b = (s * (w / 2 - 0.055), 0, t * (d / 2 - 0.035)), (s * (w / 2 - 0.16), h - 0.03, t * 0.085)
                if fino: tubo(M, 'madeira2', [a, tuple(a[k] + (b[k] - a[k]) * 0.35 for k in range(3)), tuple(a[k] + (b[k] - a[k]) * 0.7 for k in range(3)), b], 0.02, seg=8, rs=[0.013, 0.022, 0.017, 0.021])
                else: galho(M, 'madeira2', a, b, 0.021, seed=328 + s * 2 + t, n=4, torto=0.010, seg=6, ponta=1.05)
                cavilha(M, b[0] - s * 0.004, h - 0.001, b[2], 0.015)
        tabuinha(M, w, h, d)
    def nordico(M, w, d, h):
        # (half a trunk, its bark under, its flat side worn to a shine, on four pegs of ash; the ends rounded by the axe)
        n = 7 if M.lod == 0 else 4; r = d / 2 - 0.008
        lamina(M, 'madeira2', lambda u, v: (-w / 2 + 0.01 + (w - 0.02) * v, h - 0.012 - r * 0.62 * math.sin(math.pi * u) * (1 - 0.12 * (2 * v - 1) ** 8), -r * math.cos(math.pi * u) * (1 - 0.05 * math.sin(9 * v) ** 2)), n, 6, uvs=(d, w))
        prancha(M, 'madeira', (-w / 2 + 0.008, h, 0), (w / 2 - 0.008, h, 0), d - 0.014, 0.016, seed=335, viva=0.012 if not fino else 0.004, n=8)
        for s in (-1, 1): lamina(M, 'madeira', lambda u, v, s=s: (s * (w / 2 - 0.010), h - 0.012 - r * 0.62 * 0.88 * math.sin(math.pi * u) * v, -s * r * math.cos(math.pi * u) * (0.2 + 0.8 * 1)), n, 1)
        for s in (-1, 1):
            for t in (-1, 1): galho(M, 'madeira2', (s * (w / 2 - 0.07), 0, t * (d / 2 - 0.03)), (s * (w / 2 - 0.17), h - 0.10, t * 0.09), 0.023, seed=337 + s * 2 + t, n=3, torto=0.008, seg=6, ponta=1.05)
        if fino:
            for s in (-1, 1): tubo(M, 'pintura', [(s * (w / 2 - 0.10 - 0.035 * i), h + 0.0015, 0.11 * math.sin(i * 1.05)) for i in range(7)], 0.006, seg=4, chao=None)
        tabuinha(M, w, h, d)
    return {'romano': romano, 'grego': grego, 'nordico': nordico}[style]

# ------------------------------ o banco do fundo of the Greek ------------------------------
def banco_fundo(style, fino=0):
    def do_mestre(M, w, d, h):
        # (the master's place: a wide plank on two boards cut to a curve, a fleece on the half of it he sits on; its rail for the feet worn hollow)
        if fino: tampo(M, 'madeira', -w / 2 + 0.006, w / 2 - 0.006, -d / 2 + 0.006, d / 2 - 0.006, h - 0.036, h, 2, along='x', gap=0.004, ch=0.010, seed=340); caixa(M, 'pintura', (-w / 2 + 0.03, h - 0.028, d / 2 - 0.0075), (w / 2 - 0.03, h - 0.010, d / 2 - 0.004), ch=0.0, grain='x')
        else: prancha(M, 'madeira', (-w / 2 + 0.008, h, 0.115), (w / 2 - 0.008, h - 0.003, 0.118), 0.255, 0.042, seed=341, viva=0.016, n=8, lados=(0, 1)); prancha(M, 'madeira', (-w / 2 + 0.014, h - 0.002, -0.128), (w / 2 - 0.02, h, -0.126), 0.225, 0.040, seed=342, viva=0.006, n=7, lados=(1, 0))
        for s in (-1, 1):
            x = s * (w / 2 - 0.17)
            for t in (-1, 1): tubo(M, 'madeira2', curva([(x + s * 0.012, 0.0, t * (d / 2 - 0.05)), (x, 0.14, t * (d / 2 - 0.13)), (x, 0.28, t * (d / 2 - 0.13)), (x, h - 0.038, t * (d / 2 - 0.07))], 6), 0.03, seg=6 if not fino else 8, rs=[0.034, 0.028, 0.026, 0.026, 0.028, 0.034], oval=0.7)
            tabua(M, 'madeira2', (x - 0.022, h - 0.085, -d / 2 + 0.05), (x + 0.022, h - 0.040, d / 2 - 0.05), ch=0.006, grain='z', seed=344 + s, jit=0.0 if fino else 0.004)
        galho(M, 'madeira2', (-w / 2 + 0.17, 0.13, 0.12), (w / 2 - 0.17, 0.125, 0.125), 0.02, seed=346, n=6, torto=0.006 if fino else 0.016, seg=7, ponta=0.95)
        pele(M, 0.02, w / 2 - 0.05, -d / 2 + 0.05, d / 2 + 0.0 - 0.018, h, seed=348, part='pano', cai=0.10, n=(7, 7)); M.anchor('tampo', -w / 4, h, 0, w / 2 - 0.12, d - 0.14)
    return {'mestre': do_mestre}[style]

# ------------------------------ a esteira of who eats on the ground ------------------------------
def esteira_comer(style):
    def junco(M, w, d, h):
        # (a mat of rushes, bound with a strip of cloth, a corner that will not lie flat; in the middle a round tray of plaited palm for what is shared)
        trama(M, 'palha', -w / 2 + 0.014, w / 2 - 0.014, -d / 2 + 0.014, d / 2 - 0.014, 0.0, esp=0.012, nu=12, nv=8, ondas=6, amp=0.0035, solta=0.018, seed=1)
        torno(M, 'palha', [(0.014, 0.165), (0.032, 0.195), (0.036, 0.188), (0.022, 0.155), (0.022, 0.0001)], seg=16, cap0=False, cap1=False, sharp=60); torno(M, 'pintura', [(0.0225, 0.125), (0.0225, 0.10)], seg=16, cap0=False, cap1=False)
        M.anchor('tampo', 0, 0.022, 0, 0.28, 0.28)
        for a, z in ((0, 0.28), (0, -0.28), (0.28, 0), (-0.28, 0)): M.anchor('lugar', a * w / 0.8, 0.014, z * d / 0.8, 0.18, 0.18)
    def petate(M, w, d, h):
        # (the petate: strips of palm plaited on the slant, two colours of them, its edge turned in; a mat small enough to be rolled under an arm)
        n = 14 if M.lod == 0 else 4; e = 0.010; f = lambda u, v: 0.003 * (1 if (int(u * n * 1.0 + 1e-6) + int(v * n + 1e-6)) % 2 else -1)
        lamina(M, 'palha', lambda u, v: (-w / 2 + 0.010 + (w - 0.02) * u, e + f(u, v), d / 2 - 0.010 - (d - 0.02) * v), n, n, uvs=(w, d))
        for a in (-1, 1): lamina(M, 'pintura', lambda u, v, a=a: (a * (w / 2 - 0.075 - 0.030 * v), e + 0.0042, (d / 2 - 0.02) * (1 - 2 * u)), 6, 1); lamina(M, 'palha', lambda u, v, a=a: (a * (w / 2 - 0.006 - 0.028 * v), e + 0.005 * math.sin(math.pi * v) + 0.002, (d / 2 - 0.008) * (1 - 2 * u)), 6, 2)
        M.anchor('tampo', 0, e + 0.004, 0, 0.32, 0.32)
        for a, z in ((0, 0.27), (0, -0.27), (0.27, 0), (-0.27, 0)): M.anchor('lugar', a * w / 0.8, e + 0.004, z * d / 0.8, 0.18, 0.18)
    return {'junco': junco, 'petate': petate}[style]

# ------------------------------ grinding ------------------------------
def mo_banco(style):
    def do_nilo(M, w, d, h):
        # (the quern set in a bench of mud, sloping away from who grinds, a trough at its low end for the flour; the rubbing stone across it, both hollowed by forty years; the bench limed, and white with flour)
        z0, z1 = -d / 2 + 0.006, d / 2 - 0.012; bloco_mole(M, 'reboco', (-w / 2 + 0.008, 0, z0), (w / 2 - 0.008, 0.40, z1), r=0.045, n=(3, 1, 2), amp=0.007, seed=350, faces='xXYZ')
        for s in (-1, 1): bloco_mole(M, 'reboco', (s * 0.235 - 0.045, 0.36, z0 + 0.01), (s * 0.235 + 0.045, 0.475, z1 - 0.03), r=0.035, n=(1, 1, 2), amp=0.005, seed=351 + s, faces='xXYZ' if M.lod else 'xXYzZ', arco=1)
        # (the stone: longer than wide, dished; lower toward the wall)
        lamina(M, 'pedra', lambda u, v: (-0.185 + 0.37 * u, 0.522 - 0.115 * v - 0.030 * math.sin(math.pi * u) * math.sin(math.pi * min(1.0, v * 1.1)), z1 - 0.030 - 0.355 * v), 8, 6, uvs=(0.4, 0.4))
        for (a, b) in (((-0.185, z1 - 0.03), (0.185, z1 - 0.03)),): lamina(M, 'pedra', lambda u, v: (-0.185 + 0.37 * u, 0.40 + 0.122 * v * (1 - 0.0 * u), z1 - 0.030 + 0.012 * math.sin(math.pi * v)), 4, 2)
        for s in (-1, 1): lamina(M, 'pedra', lambda u, v, s=s: (s * 0.185, 0.36 + (0.162 - 0.115 * u) * v, z1 - 0.030 - 0.355 * u) if s > 0 else (s * 0.185, 0.36 + (0.162 - 0.115 * (1 - u)) * v, z1 - 0.030 - 0.355 * (1 - u)), 3, 1)
        tubo(M, 'pedra', [(-0.20, 0.508, -0.01), (-0.10, 0.516, -0.008), (0.0, 0.517, -0.006), (0.10, 0.514, -0.006), (0.195, 0.505, -0.004)], 0.034, seg=9, rs=[0.020, 0.034, 0.037, 0.034, 0.021], oval=0.72, chao=None)
        bloco_mole(M, 'reboco', (-0.20, 0.36, z0 + 0.012), (0.20, 0.445, z0 + 0.055), r=0.018, n=(2, 1, 1), amp=0.004, seed=355, faces='xXYZ', arco=1)
        if M.lod == 0: bloco_mole(M, 'reboco', (0.29, 0.36, 0.0), (w / 2 - 0.02, 0.425, z1 - 0.02), r=0.03, n=(1, 1, 1), amp=0.004, seed=356, faces='xXYzZ', arco=1)
        M.anchor('tampo', -w / 2 + 0.09, 0.405, 0.02, 0.13, 0.3)
    return {'nilo': do_nilo}[style]

def metate(style):
    def tres_pes(M, w, d, h):
        # (a slab of black stone on three feet, sloping toward the one who does not grind, dished like a saddle; its roller across it, longer than it is wide; the mat it stands on)
        torno(M, 'palha', [(0.004, 0.0001), (0.006, 0.185)], seg=14, cap0=False, cap1=False, oval=0.98); M.at(0.0, 0, 0.0, ry=math.pi / 2)
        n = 7; f = lambda u, v: (-0.17 + 0.34 * u + 0.0, 0.0, 0.0)
        top = lambda u, v: (-0.125 + 0.25 * u, 0.225 - 0.085 * v + 0.020 * (2 * u - 1) ** 2 + 0.012 * (2 * v - 1) ** 2, 0.185 - 0.37 * v)
        lamina(M, 'pedra', top, 6, 7, uvs=(0.3, 0.4)); lamina(M, 'pedra', lambda u, v: (lambda p: (p[0], p[1] - 0.045 + 0.012 * (2 * u - 1) ** 2, p[2]))(top(1 - u, v)), 4, 5)
        for u0, a in ((0.0, 0), (1.0, 1)): lamina(M, 'pedra', lambda u, v, u0=u0, a=a: (lambda p: (p[0] + (0.006 if a else -0.006) * math.sin(math.pi * v), p[1] - 0.034 * v, p[2]))(top(u0, u if a else 1 - u)), 5, 2)
        for v0, a in ((0.0, 0), (1.0, 1)): lamina(M, 'pedra', lambda u, v, v0=v0, a=a: (lambda p: (p[0], p[1] - 0.034 * v, p[2] + (-0.006 if a else 0.006) * math.sin(math.pi * v)))(top(1 - u if a else u, v0)), 4, 2)
        for x, z, y in ((-0.085, 0.13, 0.19), (0.085, 0.13, 0.19), (0.0, -0.14, 0.115)): tubo(M, 'pedra', [(x * 1.15, 0.0, z * 1.05), (x * 1.05, y * 0.5, z), (x, y, z * 0.96)], 0.026, seg=7, rs=[0.019, 0.025, 0.036])
        tubo(M, 'pedra', [(-0.175, 0.238, 0.05), (-0.09, 0.238, 0.05), (0.0, 0.236, 0.05), (0.09, 0.238, 0.05), (0.175, 0.238, 0.05)], 0.03, seg=8, rs=[0.018, 0.027, 0.030, 0.027, 0.018], oval=0.85, chao=None)
        M.pop(); M.anchor('tampo', 0, 0.20, 0, 0.2, 0.16); fuma(M, 0, 0.2, 0, 0.3, 0.25)
    return {'tres-pes': tres_pes}[style]

# ------------------------------ o banco-cama of the North ------------------------------
def banco_cama(style, fino=0):
    def do_jirau(M, w, d, h):
        # (the wide bench along the wall: earth behind a front of boards set on end, a carved rail along its edge between two low posts; straw under, a woven blanket in bands, a fleece and a rolled
        # sheepskin at its head. By day one sits on its edge)
        x0, x1, z0, z1 = -w / 2 + 0.008, w / 2 - 0.008, -d / 2 + 0.004, d / 2 - 0.02; H = h - 0.055; larga, onda = (0.205, 0.30) if w <= 2.2 else (0.27, 0.42) if w <= 3 else (0.42, 0.60); n = max(5, int(round(w / larga))) if M.lod == 0 else 3; x = x0 + 0.055; q = (x1 - x0 - 0.11) / n  # (the bench of a block, two and four metres long: broader boards, a longer wave)
        for k in range(n): tabua(M, 'madeira2' if (k * 5 + 1) % 7 == 3 else 'madeira', (x + 0.002, 0, z1 - 0.045 - 0.004 * (k % 2)), (x + q - 0.003, H - 0.05, z1 - 0.018 - 0.004 * ((k * 3) % 2)), ch=0.005, grain='y', seed=360 + k, jit=0.0 if fino else 0.005); x += q
        for s in (-1, 1): a = s * (w / 2 - 0.045); tabua(M, 'madeira2', (a - 0.034, 0, z1 - 0.060), (a + 0.034, h + 0.065, z1 + 0.008), ch=0.010, grain='y', seed=370 + s, jit=0.0 if fino else 0.005); torno(M, 'madeira2', [(0, 0.030), (0.02, 0.020), (0.04, 0.032), (0.065, 0.030), (0.085, 0.012)], seg=8, x=a, z=z1 - 0.026, y=h + 0.062, cap0=False)
        for s in (-1, 1): a = s * (w / 2 - 0.045); caixa(M, 'madeira', (a - 0.014, 0, z0), (a + 0.014, H, z1 - 0.055), ch=0.0, grain='y')
        tabua(M, 'madeira', (x0 + 0.05, H - 0.055, z1 - 0.052), (x1 - 0.05, H + 0.035, z1 + 0.002), ch=0.008, grain='x', seed=373, jit=0.0 if fino else 0.003); m = (4 * int(round(w / onda)) + 1) if M.lod == 0 else 0
        for f in (0, 1):
            if m: tubo(M, 'pintura' if f else 'madeira2', [(x0 + 0.09 + (x1 - x0 - 0.18) * i / (m - 1), H - 0.010 + 0.024 * math.sin(i * math.pi / 2 + f * math.pi), z1 + 0.004 + 0.003 * math.cos(i * math.pi / 2 + f * math.pi)) for i in range(m)], 0.0075, seg=4, chao=None, caps=False)
        caixa(M, 'madeira2', (x0, H - 0.02, z0), (x1, H, z1 - 0.05), ch=0.0, grain='x'); almofada(M, 'palha', (x0 + 0.05, H - 0.012, z0 + 0.012), (x1 - 0.05, h + 0.0, z1 - 0.055), e=0.16, nu=8, nv=4)
        # (the blanket: undyed, two bands of the colour the house could pay, its edge over the front rail at one end)
        e = lambda u, v: h + 0.005 + 0.008 * math.sin(5 * u + 2 * v) * math.sin(math.pi * v) + 0.006 * math.sin(13 * u) * v; bx0, bx1 = x0 + 0.34, x1 - 0.06
        lamina(M, 'pano', lambda u, v: (bx0 + (bx1 - bx0) * (1 - u), e(1 - u, v), z0 + 0.03 + (z1 - z0 - 0.088) * v), 8, 5, uvs=(bx1 - bx0, d))
        for t in (0.70, 0.86): lamina(M, 'pano2', lambda u, v, t=t: (bx0 + (bx1 - bx0) * (t + 0.055 * (1 - u)), e(t + 0.055 * (1 - u), v) + 0.004, z0 + 0.032 + (z1 - z0 - 0.092) * v), 1, 5)
        pele(M, x0 + 0.03, x0 + 0.40, z0 + 0.03, z1 - 0.06, h, seed=376, part='couro', n=(5, 6)); almofada(M, 'couro', (x0 + 0.035, h + 0.008, z0 + 0.06), (x0 + 0.19, h + 0.085, z1 - 0.10), e=0.55, nu=8, nv=4)
        M.anchor('tampo', 0.1, h, 0, w - 0.5, d - 0.2)
    return {'jirau': do_jirau}[style]

# ------------------------------ o berço of each people ------------------------------
def berco(style, fino=0):
    def leito(M, a, b, y, d0=-0.36, d1=0.36, cabeca=1):
        """the bed of it: the straw, the cloth tucked over it, the hollow of a small head"""
        almofada(M, 'palha', (-a, y - 0.05, d0), (a, y, d1), e=0.4, nu=8, nv=3); f = lambda u, v: (-b + 2 * b * u, y + 0.010 + 0.018 * math.sin(math.pi * u) * math.sin(math.pi * v) + 0.005 * math.sin(9 * v + 4 * u), d1 - 0.03 - (d1 - d0 - 0.06) * (0.02 + 0.70 * v)); lamina(M, 'pano', f, 5, 6, uvs=(2 * b, 0.6))
        lamina(M, 'pano2', lambda u, v: (lambda p: (p[0], p[1] + 0.004, p[2]))(f(u, 0.74 + 0.12 * v)), 5, 1); almofada(M, 'pano', (-b * 0.72, y - 0.01, d0 + 0.03), (b * 0.72, y + 0.035, d0 + 0.17), e=0.6, nu=8, nv=3); M.anchor('leito', 0, y + 0.03, 0, 2 * b, d1 - d0)
    def balanco(M, z, larg, r, y0, part='madeira2'):
        """a rocker: a curved foot across the cradle, its ends off the floor"""
        n = 6 if M.lod == 0 else 3; P = [(larg * (2 * k / n - 1), y0 + 0.055 * (2 * k / n - 1) ** 2 + r, z) for k in range(n + 1)]; tubo(M, part, P, r, seg=6, oval=1.0, chao=0.0)
    def cocho(M, w, d, h):
        # (the Roman's: a trough of five boards on two rockers, its sides leaning out, slots in them for the band that holds the child; planed: its ends cut in a round)
        y0, y1 = 0.115, 0.40; a0, a1 = 0.145, 0.235; L = d / 2 - 0.03
        def lado(s):
            c, t = math.cos(0.30), math.sin(0.30); M.at(s * a0, y0, 0, rz=-s * 0.30); tabua(M, 'madeira', (-0.011, 0.0, -L), (0.011, y1 - y0 + (0.0 if fino else 0.012 * s), L), ch=0.006, grain='z', seed=381 + s, jit=0.0 if fino else 0.005)
            for z in (-0.17, 0.05, 0.25) if M.lod == 0 else (): caixa(M, 'madeira2', (s * 0.0105 - 0.0015, 0.17, z - 0.022), (s * 0.0105 + 0.0015, 0.185, z + 0.022), ch=0.0)
            M.pop()
        lado(1); lado(-1)
        for t in (-1, 1):
            H = 0.10 if t < 0 else 0.0; M.at(0, y0 - 0.005, t * (L - 0.012), rx=0.0); P = M.p('madeira2'); 
            def frente(sg, zz):
                pts = [(-a0 - 0.004, 0.0), (a0 + 0.004, 0.0), (a1 + 0.012, y1 - y0 + 0.004)] + [(a1 * math.cos(math.pi * k / 6), y1 - y0 + 0.004 + (H + 0.035) * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [(-a1 - 0.012, y1 - y0 + 0.004)]; c = P.v(M.tp((0, 0.14, zz)), M.tn((0, 0, sg)), (0, 0)); ids = [P.v(M.tp((x, y, zz)), M.tn((0, 0, sg)), (x, y)) for x, y in pts]
                for i in range(len(ids)): P.tri(c, ids[i], ids[(i + 1) % len(ids)])
                return pts
            pts = frente(1, 0.011); frente(-1, -0.011)
            for i in range(len(pts)):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % len(pts)]; nx, ny = yb - ya, xa - xb; P.quad(*[P.v(M.tp(p), M.tn((nx, ny, 0)), (p[2], i * 0.1)) for p in ((xa, ya, -0.011), (xb, yb, -0.011), (xb, yb, 0.011), (xa, ya, 0.011))])
            M.pop(); balanco(M, t * (L - 0.10), w / 2 - 0.02, 0.022, 0.0); caixa(M, 'madeira2', (-0.12, 0.045, t * (L - 0.10) - 0.016), (0.12, y0 + 0.01, t * (L - 0.10) + 0.016), ch=0.004, grain='x')
        caixa(M, 'madeira2', (-a0, y0 - 0.004, -L + 0.02), (a0, y0 + 0.012, L - 0.02), ch=0.0, grain='z'); leito(M, 0.165, 0.165, 0.245, -L + 0.05, L - 0.05)
        if fino: caixa(M, 'pintura', (-0.10, y1 + 0.005, -L - 0.0015), (0.10, y1 + 0.022, -L + 0.026), ch=0.002)
    def barca(M, w, d, h):
        # (the first cities': hollowed from one trunk, its two ends drawn up like a boat's, the marks of the adze left; a red line under its lip; it rocks on its own belly, a stone each side)
        n, m = (12, 9) if M.lod == 0 else (6, 5); L = d / 2 - 0.012; hw = w / 2 - 0.045; lw = onda(391, 0.004, 2.2)
        def casco(k, dentro):
            def f(u, v):
                z = (2 * v - 1); t = math.pi * (0.04 + 0.92 * u); cur = 1 - abs(z) ** 2.6; a = (hw - (0.024 if dentro else 0)) * max(0.05, cur ** 0.55); y0 = 0.035 + 0.12 * abs(z) ** 2.4 + (0.03 if dentro else 0); yb = 0.30 + 0.14 * abs(z) ** 2.2; zz = z * (L - (0.030 if dentro else 0)); y = yb - (yb - y0) * math.sin(t) ** 0.75; x = -a * math.cos(t); q = 0 if dentro else lw(x * 3, y * 3, zz * 3); return (x + q, y + q, zz)
            return f
        ex, de = casco(0, False), casco(0, True); lamina(M, 'madeira', lambda u, v: ex(1 - u, v), m, n, uvs=(0.6, d)); lamina(M, 'madeira2', de, m, n, uvs=(0.6, d))
        for s in (0, 1): lamina(M, 'madeira', lambda u, v, s=s: (lambda a, b: tuple(a[k] + (b[k] - a[k]) * v + (0.006 * math.sin(math.pi * v) if k == 1 else 0) for k in range(3)))(ex(s, u if s == 0 else 1 - u), de(s, u if s == 0 else 1 - u)), n, 2); tubo(M, 'pintura', [(lambda p: (p[0] * 1.012, p[1] - 0.030, p[2]))(ex(0.055 if s == 0 else 0.945, k / 10)) for k in range(1, 10)], 0.007, seg=4, chao=None)
        for s in (-1, 1): tubo(M, 'madeira', [(0, 0.17, s * (L - 0.028)), (0, 0.31, s * (L - 0.022)), (0, 0.445, s * (L - 0.018)), (0, 0.485, s * (L - 0.02))], 0.022, seg=6, rs=[0.014, 0.026, 0.026, 0.012], chao=None)
        for s, k in ((-1, 1), (1, 2)): seixo(M, 'pedra', (s * (w / 2 - 0.072), 0.032, 0.10 * s), (0.055, 0.04, 0.075), seed=393 + k, seg=8, nv=4, bruto=0.12)
        leito(M, 0.165, 0.16, 0.20, -L + 0.12, L - 0.12)
    def liknon(M, w, d, h):
        # (the Greek's: the winnowing basket, the one the god slept in — wide and open at the feet, high behind the head —, on a low stand of two crossed sticks)
        L = d / 2 - 0.02; n, m = (12, 7) if M.lod == 0 else (6, 4); amp = 0.006 if M.lod == 0 else 0
        def f(u, v, k=0.0): a = math.pi * u; z = -L + 2 * L * v; b = (w / 2 - 0.055 - k) * (0.86 + 0.14 * math.sin(math.pi * v)) ; alto = 0.30 * (1 - 0.62 * v) + 0.03; y = 0.145 + 0.02 * v + k + alto * abs(math.cos(a)) ** 2.4; return (-b * math.copysign(abs(math.cos(a)) ** 0.75, math.cos(a)) + amp * math.sin(v * 40) * 0.5, y + amp * math.sin(u * 44 + (math.pi if int(v * 14) % 2 else 0)), z)
        lamina(M, 'palha', lambda u, v: f(1 - u, v), n, 8 if M.lod == 0 else 4, uvs=(0.8, d)); lamina(M, 'palha', lambda u, v: f(u, v, 0.012), n, 8 if M.lod == 0 else 4, uvs=(0.8, d))
        ya = f(0, 0.0)[1]; topo = lambda x: ya + 0.030 * (1 - (x / (w / 2 - 0.05)) ** 2)
        for sg, zz in ((1, 0.010), (-1, 0.0)):
            lamina(M, 'palha', lambda u, v, sg=sg, zz=zz: (lambda p: (p[0], p[1] + (topo(p[0]) - p[1]) * v, -L + zz + 0.005 * math.sin(26 * p[0] + (math.pi if int(v * 5) % 2 else 0))))(f(u if sg > 0 else 1 - u, 0.0)), 10, 4, uvs=(0.5, 0.3))
        q = [f(0, 1 - k / 7) for k in range(7)] + [(f(k / 8, 0.0)[0], topo(f(k / 8, 0.0)[0]), -L) for k in range(9)] + [f(1, k / 7) for k in range(1, 8)]; tubo(M, 'palha', q, 0.014, seg=4, chao=None)
        for z in (-0.24, 0.24):
            for s in (-1, 1): galho(M, 'madeira2', (s * 0.20, 0, z), (-s * 0.15, 0.20, z + 0.012 * s), 0.014, seed=397 + s, n=3, torto=0.004, seg=6, ponta=0.9)
        galho(M, 'madeira2', (0.0, 0.10, -0.26), (0.0, 0.10, 0.26), 0.011, seed=399, n=3, torto=0.003, seg=5); corda(M, [(-0.17, 0.19, -0.24), (0.0, 0.105, -0.24), (0.17, 0.19, -0.24)], 0.006, n=5); leito(M, 0.17, 0.17, 0.20, -L + 0.05, L - 0.08)
    def cestinho(M, w, d, h):
        # (the Nile's: a long basket of coiled palm on four short legs, a net of cord over its head to keep the flies away)
        L = d / 2 - 0.03; v = 6 if M.lod == 0 else 3; seg = 18 if M.lod == 0 else 10; a, b = w / 2 - 0.055, L; y0 = 0.19
        for k in range(v):
            t0, t1 = k / v, (k + 1) / v; r = lambda t: 0.80 + 0.20 * math.sin(math.pi / 2 * t); torno(M, 'pintura' if k == 3 and M.lod == 0 else 'palha', [(y0 + 0.19 * t0, a * r(t0) - 0.003), (y0 + 0.19 * (t0 + t1) / 2, a * (r(t0) + r(t1)) / 2 + 0.007), (y0 + 0.19 * t1, a * r(t1) - 0.003)], seg=seg, oval=b / a, cap0=k == 0, cap1=False, sharp=89)
        torno(M, 'palha', [(y0 + 0.19, a - 0.010), (y0 + 0.05, a * 0.82 - 0.012), (y0 + 0.05, 0.0001)], seg=seg, oval=b / a, cap0=False, cap1=False); tubo(M, 'palha', [(a * math.cos(TAU * k / 16), y0 + 0.19, b * math.sin(TAU * k / 16)) for k in range(16)], 0.012, seg=5, closed=True, chao=None)
        for s in (-1, 1):
            for t in (-1, 1): galho(M, 'madeira2', (s * (a + 0.012), 0, t * (b * 0.62)), (s * (a - 0.045), y0 + 0.06, t * (b * 0.58)), 0.015, seed=402 + s * 2 + t, n=3, torto=0.006, seg=6, ponta=1.0)
            galho(M, 'madeira2', (s * (a - 0.02), y0 - 0.008, -b * 0.66), (s * (a - 0.02), y0 - 0.008, b * 0.66), 0.012, seed=407 + s, n=3, torto=0.004, seg=5)
        for z, H in ((-L * 0.86, 0.30), (-L * 0.45, 0.33)): tubo(M, 'madeira', [(-(a - 0.05) * math.cos(math.pi * k / 8) * (0.62 if z < -L * 0.7 else 0.98), y0 + 0.17 + (H - 0.19) * math.sin(math.pi * k / 8), z) for k in range(9)], 0.008, seg=5, chao=None)
        corda(M, [(0, y0 + 0.17 + 0.11, -L * 0.86), (0, y0 + 0.17 + 0.14, -L * 0.45), (0.0, y0 + 0.17 + 0.05, -L * 0.05), (0.0, y0 + 0.19, 0.02)], 0.005, n=5); leito(M, 0.15, 0.155, y0 + 0.12, -L + 0.09, L - 0.09)
    def tabua_de_bercar(M, w, d, h):
        # (the Aztec's: the board the child is bound to, tilted on a log, a hoop of cane over its face with a thread of beads and a shell; a small petate under)
        trama(M, 'palha', -w / 2 + 0.03, w / 2 - 0.03, -d / 2 + 0.03, d / 2 - 0.03, 0.0, esp=0.010, nu=8, nv=12, ondas=5, amp=0.003, borda=None, seed=4); L = d / 2 - 0.09; y = lambda z: 0.055 + 0.125 * (L - z) / (2 * L)
        tora(M, 'madeira2', (-0.19, 0.062, -L * 0.62), (0.19, 0.060, -L * 0.60), 0.055, seg=8, seed=411, cerne='madeira')
        prancha(M, 'madeira', (0.0, y(-L) + 0.03, -L), (0.0, y(L) + 0.03, L), 0.32, 0.024, seed=412, viva=0.012 if not fino else 0.003, n=6)
        for s in (-1, 1): prancha(M, 'madeira', (s * 0.155, y(-L) + 0.13, -L * 0.92), (s * 0.155, y(L) + 0.085, L * 0.9), 0.02, 0.10, seed=414 + s, viva=0.0, n=3); tubo(M, 'pintura', [(s * 0.167, y(-L * 0.9) + 0.105, -L * 0.88), (s * 0.167, y(L * 0.9) + 0.060, L * 0.86)], 0.008, seg=4, chao=None)
        z = -L * 0.66; Y = y(z) + 0.10; tubo(M, 'madeira', [(-0.165 * math.cos(math.pi * k / 10), Y + 0.23 * math.sin(math.pi * k / 10), z - 0.02 * math.sin(math.pi * k / 10)) for k in range(11)], 0.009, seg=6, chao=None)
        corda(M, [(0.0, Y + 0.23, z - 0.02), (0.0, Y + 0.175, z - 0.018), (0.0, Y + 0.13, z - 0.016)], 0.0035, n=3)
        for k in range(3): ovo(M, 'pintura' if k % 2 == 0 else 'madeira2', 0.0, Y + 0.185 - 0.022 * k, z - 0.018, 0.010, 0.010, seg=6, nv=4)
        M.at(0, 0, 0, rx=math.atan(0.125 / (2 * L))); leito(M, 0.135, 0.13, 0.175, -L + 0.06, L - 0.03); M.pop()
        for zz in (0.02, 0.17): lamina(M, 'pano2', lambda u, v, zz=zz: (-0.155 * math.cos(math.pi * u), y(zz) + 0.105 + 0.065 * math.sin(math.pi * u), zz + 0.035 * (2 * v - 1)), 7, 1, both=False)
    def nordico(M, w, d, h):
        # (the northerner's: four posts with their knobs, boards between, a sun cut through the head; high rockers, and a cord from its knob to the mother's foot)
        L = d / 2 - 0.05; a = 0.195; y0, y1 = 0.13, 0.36
        for t in (-1, 1):
            Y = 0.485 if t < 0 else 0.42
            for s in (-1, 1): torno(M, 'madeira2', [(0.03, 0.020), (0.05, 0.024), (Y - 0.075, 0.022), (Y - 0.062, 0.014), (Y - 0.045, 0.026), (Y - 0.02, 0.024), (Y, 0.004)], seg=8, x=s * a, z=t * L, sharp=60)
            tabua(M, 'madeira', (-a + 0.015, y0, t * L - 0.012), (a - 0.015, Y - 0.10, t * L + 0.012), ch=0.006, grain='x', seed=420 + t, jit=0.0 if fino else 0.004); balanco(M, t * L, w / 2 - 0.018, 0.022, 0.0)
            zz = t * (L + 0.0135); tubo(M, 'pintura', [(0.042 * math.cos(TAU * k / 12), (y0 + Y - 0.10) / 2 + 0.01 + 0.042 * math.sin(TAU * k / 12), zz) for k in range(12)], 0.0055, seg=4, closed=True, chao=None)
            for k in range(6 if M.lod == 0 else 0): q = TAU * k / 6; tubo(M, 'pintura', [(0.012 * math.cos(q), (y0 + Y - 0.10) / 2 + 0.01 + 0.012 * math.sin(q), zz), (0.034 * math.cos(q + 0.25), (y0 + Y - 0.10) / 2 + 0.01 + 0.034 * math.sin(q + 0.25), zz)], 0.004, seg=4, chao=None, caps=False)
        for s in (-1, 1): tabua(M, 'madeira', (s * a - 0.011, y0, -L + 0.018), (s * a + 0.011, y1 - 0.03 * (0.5 + 0.5 * s * (0 if fino else 1)), L - 0.018), ch=0.006, grain='z', seed=424 + s, jit=0.0 if fino else 0.005)
        caixa(M, 'madeira2', (-a, y0 - 0.002, -L), (a, y0 + 0.014, L), ch=0.0, grain='z'); leito(M, 0.165, 0.165, 0.255, -L + 0.03, L - 0.03); corda(M, [(a, 0.40, L), (a + 0.035, 0.30, L + 0.01), (a + 0.045, 0.12, L + 0.012), (a + 0.05, 0.012, L - 0.05)], 0.0055, n=7)
    return {'cocho': cocho, 'barca': barca, 'liknon': liknon, 'cestinho': cestinho, 'tabua': tabua_de_bercar, 'nordico': nordico}[style]

# ------------------------------ o tear de pesos ------------------------------
def tear(style):
    def de_pesos(M, w, d, h):
        # (the warp-weighted loom, leaning on the wall: two uprights forked at the top, the cloth beam in the forks, the threads hanging from it, half before the shed bar and half behind, each bunch with its
        # weight of clay a hand from the floor; the heddle rod on its two crooks. The cloth is a piece of its own — tear-pano —: it comes down from the beam as the work goes)
        x0, x1 = -w / 2 + 0.10, w / 2 - 0.10; zt, zb = -d / 2 + 0.05, d / 2 - 0.12; Z = lambda y: zb + (zt - zb) * y / h; yv = h - 0.10
        for s in (-1, 1):
            x = s * (w / 2 - 0.055); galho(M, 'madeira2', (x, 0, zb), (x, h - 0.13, Z(h - 0.13)), 0.034, seed=430 + s, n=5, torto=0.012, seg=8, ponta=0.85)
            for t in (-1, 1): galho(M, 'madeira2', (x, h - 0.17, Z(h - 0.17)), (x, h - 0.006, Z(h) + t * 0.045), 0.02, seed=433 + s * 2 + t, n=3, torto=0.004, seg=6, ponta=0.75)
            galho(M, 'madeira2', (x - s * 0.012, 1.02, Z(1.02) + 0.02), (x - s * 0.012, 1.06, Z(1.02) + 0.145), 0.014, seed=437 + s, n=3, torto=0.004, seg=6, ponta=0.9, chao=None)
        galho(M, 'madeira', (-w / 2 + 0.008, yv, Z(yv) + 0.006), (w / 2 - 0.008, yv + 0.004, Z(yv) + 0.006), 0.028, seed=439, n=5, torto=0.004, seg=9, ponta=0.97, chao=None)
        galho(M, 'madeira', (-w / 2 + 0.03, 0.50, zb - 0.06), (w / 2 - 0.03, 0.505, zb - 0.06), 0.018, seed=440, n=4, torto=0.006, seg=7, ponta=0.95, chao=None); galho(M, 'madeira', (-w / 2 + 0.04, 1.05, Z(1.02) + 0.135), (w / 2 - 0.04, 1.05, Z(1.02) + 0.135), 0.013, seed=441, n=4, torto=0.004, seg=6, ponta=0.95, chao=None)
        n = 30 if M.lod == 0 else 10; m = 15 if M.lod == 0 else 5
        for k in range(n):
            x = x0 + (x1 - x0) * k / (n - 1); f = k % 2; p = [(x, yv - 0.02, Z(yv) + 0.034), (x, 1.05, Z(1.05) + (0.125 if f else 0.03)), (x, 0.51, zb - 0.06 + (0.024 if f else -0.024)), (x, 0.21 if f else 0.17, zb - 0.055 + (0.05 if f else -0.05))]; tubo(M, 'pano', p, 0.0026, seg=3, caps=False, chao=None)
        for f in (0, 1):
            for k in range(m // 2 + f):
                x = x0 + (x1 - x0) * (2 * k + (0.5 if f else 1.5)) / m; y, z = (0.155 if f else 0.115) + 0.010 * ((k * 3) % 3 - 1), zb - 0.055 + (0.05 if f else -0.05); M.at(x, y, z, rx=math.pi / 2, rz=0.0); cilindro(M, 'barro', 0, -0.016, 0, 0.040 - 0.003 * ((k + f) % 3), 0.032, seg=8, ch=0.007); M.pop(); ovo(M, 'pano', x, y + 0.043, z, 0.008, 0.010, seg=4, nv=3)
        M.anchor('pano', 0, yv - 0.02, Z(yv) + 0.036, x1 - x0, h - 0.2); M.anchor('tampo', 0, 0, 0.15, w - 0.2, 0.1)
    return {'pesos': de_pesos}[style]

def tear_pano(style):
    def feito(M, w, d, h):
        # (the cloth done so far, hung from the beam: its bands, its last row not beaten yet, the two edges drawn in a little; stretched to how far the work is)
        g = lambda u, v: (-w / 2 + w * (u + (0.5 - u) * 0.03 * math.sin(math.pi * min(1.0, v * 1.0))), h - 0.002 - (h - 0.004) * v + (0.006 * math.sin(26 * u) if v > 0.98 else 0), 0.004 * math.sin(7 * u + 3 * v) * v)
        lamina(M, 'pano', g, 12, 8, both=True, uvs=(w, h))
        for t, e in ((0.16, 0.035), (0.24, 0.012), (0.62, 0.05), (0.71, 0.012)): lamina(M, 'pano2', lambda u, v, t=t, e=e: (lambda p: (p[0], p[1], p[2] + 0.0025))(g(u, t + e * v)), 12, 1)
    return {'feito': feito}[style]
