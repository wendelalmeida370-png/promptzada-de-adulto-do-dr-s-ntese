# moveis_povo: the piece that says whose house it is, in the workshop's own polygons (the interiors 3, the wave B, the front B5 — D-1542): the Roman's painted altar and
# its little temple of wood, the Greek's rail for the black cups, the Egyptian's bed-altar and the niche of those who were, the Aztec's altar of steps, the northerner's
# carved post, the first cities' platform and the wall where they leave their hands — with the painted trunk, the ladder, the rail of a gallery, the well, the line and
# the wall of the trade. The noble art's bench makes the great version of the first nine (arte/nobre/povos/casas.py, the group `casa`): this one stands until it comes and at
# the quality «leve», in the same box, with the same places. No gold, no polished stone: lime, clay, wood and three earths. No skull anywhere (rule 982): the horns are of clay.
# The frame, the parts and the rules: moveis_pecas.py; the hand: moveis_mao.py.
import math
from moveis_forma import caixa, tabua, tampo, torno, cilindro, tubo, curva, lamina, almofada, ovo, tora, TAU
from moveis_mao import bloco_mole, seixo, prancha, galho, vaso, asa, corda, no, fuma, onda, trama, aro_palha

def chapa(M, part, pts, z, sinal=1, h=0.0):
    """a flat figure painted on a wall: its outline [(x, y), ...] fanned from its middle, a hair proud of the lime"""
    P = M.p(part); cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts); c = P.v(M.tp((cx, cy, z)), M.tn((0, 0, 1)), (cx, cy)); I = [P.v(M.tp((x, y, z)), M.tn((0, 0, 1)), (x, y)) for x, y in pts]
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])); I = I if a > 0 else I[::-1]
    for i in range(len(I)): P.tri(c, I[i], I[(i + 1) % len(I)])

def elipse(cx, cy, rx, ry, n=10, a0=0.0, a1=TAU): return [(cx + rx * math.cos(a0 + (a1 - a0) * k / n), cy + ry * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n if abs(a1 - a0 - TAU) < 1e-6 else n + 1)]

def risco(M, part, pts, r, z=None): tubo(M, part, pts, r, seg=4, chao=None, caps=False)

# ------------------------------ the Roman's altar ------------------------------
def pintura_larario(M, w, h, z, y0=0.0):
    """the serpents at the altar below, the Genius between the two who dance above, the garland over them: flat, of three earths"""
    k = w / 1.0; Y = lambda y: y0 + y * h
    for s in (-1, 1): risco(M, 'pintura', [(s * (0.44 - 0.33 * u) * k, Y(0.10 + 0.035 * math.sin(u * 13) + 0.10 * max(0, u - 0.8) / 0.2), z) for u in ([i / 10 for i in range(11)] if M.lod == 0 else (0, 0.15, 0.4, 0.65, 1))], 0.013); chapa(M, 'madeira2', elipse(s * 0.10 * k, Y(0.225), 0.022, 0.016, 7), z + 0.002)
    chapa(M, 'madeira2', [(-0.045, Y(0.05)), (0.045, Y(0.05)), (0.036, Y(0.20)), (0.05, Y(0.215)), (-0.05, Y(0.215)), (-0.036, Y(0.20))], z); chapa(M, 'pintura', elipse(0, Y(0.235), 0.026, 0.028, 7), z + 0.001)
    for s in (-1, 1): risco(M, 'pintura', [(s * 0.47 * k * (1 - u), Y(0.93 - 0.075 * math.sin(math.pi * u)), z) for u in ([i / 6 for i in range(7)] if M.lod == 0 else (0, 0.5, 1))], 0.011)
    # (the Genius in his toga; the two Lares, their tunics out as they turn)
    chapa(M, 'pano', [(-0.055, Y(0.33)), (0.055, Y(0.33)), (0.062, Y(0.50)), (0.045, Y(0.64)), (0.018, Y(0.68)), (-0.018, Y(0.68)), (-0.05, Y(0.63)), (-0.066, Y(0.50))], z + 0.001); chapa(M, 'madeira', elipse(0, Y(0.725), 0.026, 0.034, 8), z + 0.002); chapa(M, 'madeira2', elipse(0, Y(0.745), 0.030, 0.024, 7, 0, math.pi), z + 0.003)
    for s in (-1, 1):
        x = s * 0.27 * k; chapa(M, 'pintura', [(x - 0.035, Y(0.63)), (x + 0.035, Y(0.63)), (x + 0.03, Y(0.52)), (x + 0.075, Y(0.41)), (x - 0.075, Y(0.41)), (x - 0.03, Y(0.52))], z); chapa(M, 'madeira', elipse(x, Y(0.685), 0.022, 0.03, 8), z + 0.001)
        for t in (-1, 1) if M.lod == 0 else (): risco(M, 'madeira', [(x + t * 0.02, Y(0.41), z), (x + t * 0.035, Y(0.355), z), (x + t * 0.03, Y(0.32), z)], 0.008)
        risco(M, 'madeira', [(x + s * 0.03, Y(0.62), z), (x + s * 0.09, Y(0.68), z), (x + s * 0.085, Y(0.79), z)], 0.008)

def quadro_larario(style):
    def pintado(M, w, d, h):
        # (a square of new lime on the old wall, a line of madder round it, the shelf under it for what is given)
        zb = -d / 2 + 0.004; bloco_mole(M, 'reboco', (-w / 2 + 0.008, 0.012, zb), (w / 2 - 0.008, h - 0.004, zb + 0.03), r=0.012, n=(3, 3, 1), amp=0.003, seed=501, faces='xXYyZ', arco=1); z = zb + 0.0285; y0 = 0.09
        for a, b in (((-w / 2 + 0.045, y0, z), (w / 2 - 0.045, y0 + 0.014, z + 0.003)), ((-w / 2 + 0.045, h - 0.05, z), (w / 2 - 0.045, h - 0.036, z + 0.003)), ((-w / 2 + 0.045, y0, z), (-w / 2 + 0.059, h - 0.036, z + 0.003)), ((w / 2 - 0.059, y0, z), (w / 2 - 0.045, h - 0.036, z + 0.003))): caixa(M, 'pintura', a, b, ch=0.0)
        pintura_larario(M, w - 0.16, h - 0.17, z + 0.002, y0 + 0.02); prancha(M, 'madeira', (-0.46 * w / 1.1, 0.072, zb + 0.055), (0.46 * w / 1.1, 0.070, zb + 0.056), d - 0.012, 0.024, seed=505, viva=0.005, n=5, lados=(0, 1))
        for s in (-1, 1): tabua(M, 'madeira2', (s * 0.36 - 0.02, 0.002, zb), (s * 0.36 + 0.02, 0.05, zb + 0.07), ch=0.008, grain='y', seed=506 + s)
        M.anchor('tampo', 0, 0.074, zb + 0.06, 0.8, 0.1)
        for k in range(6):
            x = -0.40 + 0.16 * k
            if M.lod == 0: cilindro_h(M, x, h - 0.022, zb + 0.028, 0.02)
            M.anchor('gancho', x, h - 0.03, zb + 0.045, 0.06, 0.04)
    return {'pintado': pintado}[style]

def cilindro_h(M, x, y, z, L, r=0.005): tubo(M, 'madeira2', [(x, y, z), (x, y + 0.004, z + L)], r, seg=5, chao=None)

def edicula(style):
    def de_madeira(M, w, d, h):
        # (the house that did well: the same painting under a little temple of wood, two turned columns and a pediment with its sun)
        zb, zf = -d / 2 + 0.004, d / 2 - 0.008; yt = h - 0.24; caixa(M, 'reboco', (-w / 2 + 0.07, 0.05, zb), (w / 2 - 0.07, yt, zb + 0.02), ch=0.0); pintura_larario(M, w - 0.32, yt - 0.10, zb + 0.022, 0.08)
        tabua(M, 'madeira', (-w / 2 + 0.006, 0.0, zb), (w / 2 - 0.006, 0.032, zf), ch=0.007, grain='x', seed=510); tabua(M, 'madeira2', (-w / 2 + 0.02, 0.032, zb), (w / 2 - 0.02, 0.055, zf - 0.012), ch=0.005, grain='x', seed=511)
        for s in (-1, 1):
            x = s * (w / 2 - 0.055); torno(M, 'madeira', [(0.055, 0.034), (0.075, 0.034), (0.088, 0.026), (0.105, 0.031), (0.12, 0.024), (0.40, 0.0255), (yt - 0.075, 0.021), (yt - 0.06, 0.028), (yt - 0.04, 0.022), (yt - 0.02, 0.036), (yt, 0.036)], seg=9, x=x, z=zf - 0.045, sharp=40); caixa(M, 'madeira2', (min(x, s * (w / 2 - 0.02)) - 0.012, 0.05, zb), (max(x, s * (w / 2 - 0.02)) - 0.012, yt, zb + 0.04), ch=0.0)
        tabua(M, 'madeira', (-w / 2 + 0.006, yt, zb), (w / 2 - 0.006, yt + 0.05, zf), ch=0.006, grain='x', seed=513); caixa(M, 'pintura', (-w / 2 + 0.03, yt + 0.016, zf - 0.002), (w / 2 - 0.03, yt + 0.036, zf + 0.003), ch=0.0)
        for s in (-1, 1): M.at(0, h - 0.028, 0, rz=-s * math.atan((h - 0.028 - yt - 0.075) / (w / 2 - 0.02))); L = math.hypot(w / 2 - 0.02, h - 0.103 - yt); tabua(M, 'madeira', (0 if s > 0 else -L, -0.02, zb), (L if s > 0 else 0, 0.018, zf), ch=0.005, grain='x', seed=515 + s); M.pop()
        P = [(-w / 2 + 0.05, yt + 0.05), (w / 2 - 0.05, yt + 0.05), (0, h - 0.05)]; chapa(M, 'madeira2', P, zf - 0.03); chapa(M, 'pintura', elipse(0, yt + 0.105, 0.042, 0.042, 12), zf - 0.028)
        M.anchor('tampo', 0, 0.056, zf - 0.07, 0.8, 0.12)
        for k in range(6):
            x = -0.40 + 0.16 * k
            if M.lod == 0: cilindro_h(M, x, yt + 0.012, zf - 0.006, 0.014)
            M.anchor('gancho', x, yt + 0.006, zf + 0.002, 0.06, 0.04)
    return {'madeira': de_madeira}[style]

# ------------------------------ the rail of the cups ------------------------------
def regua_tacas(style, fino=0):
    def de_oito(M, w, d, h):
        # (a rail split from one branch, its bark still on the under side, nailed to the wall by two cleats; eight pegs, a cup's width apart: each has its owner)
        zb = -d / 2 + 0.004; y = h * 0.62
        if fino: tabua(M, 'madeira', (-w / 2 + 0.006, y - 0.035, zb + 0.002), (w / 2 - 0.006, y + 0.035, zb + 0.022), ch=0.006, grain='x', seed=520); caixa(M, 'pintura', (-w / 2 + 0.03, y + 0.018, zb + 0.02), (w / 2 - 0.03, y + 0.025, zb + 0.0245), ch=0.0)
        else: M.at(0, y, zb + 0.004, rx=math.pi / 2); prancha(M, 'madeira', (-w / 2 + 0.008, 0.020, 0.0), (w / 2 - 0.008, 0.018, 0.004), 0.075, 0.020, seed=521, viva=0.012, n=9); M.pop()
        for s in (-1, 1): tabua(M, 'madeira2', (s * (w / 2 - 0.10) - 0.018, y - 0.06, zb), (s * (w / 2 - 0.10) + 0.018, y + 0.06, zb + 0.014), ch=0.004, grain='y', seed=523 + s)
        np_ = 8 if w > 1.2 else 6   # (a narrow wall, six of them)
        for k in range(np_): x = -w / 2 + 0.105 + (w - 0.21) * k / (np_ - 1); tubo(M, 'madeira2', [(x, y - 0.004, zb + 0.018), (x + 0.002, y + 0.006, zb + 0.05), (x + 0.002, y + 0.018, zb + 0.060)], 0.0075, seg=6, rs=[0.0085, 0.0075, 0.009], chao=None); M.anchor('gancho', x, y + 0.004, zb + 0.048, 0.15, 0.05)
    return {'oito': de_oito}[style]

# ------------------------------ the bed-altar and the niche of those who were ------------------------------
def bes(M, x, y, k, z):
    """the dwarf god who guards who is born: his crown of feathers, his mane, his short bowed legs, his hands on his knees; flat, k tall"""
    c = lambda pts: [(x + a * k, y + b * k) for a, b in pts]
    for i in range(5): a = (i - 2) * 0.23; chapa(M, 'pintura' if i % 2 == 0 else 'madeira2', c([(0.05 * (i - 2) - 0.028, 0.74), (0.05 * (i - 2) + 0.028, 0.74), (0.05 * (i - 2) + 0.028 + math.sin(a) * 0.24, 0.96 + 0.03 * math.cos(a)), (0.05 * (i - 2) - 0.028 + math.sin(a) * 0.24, 0.96 + 0.03 * math.cos(a))]), z)
    chapa(M, 'madeira2', c(elipse(0, 0.60, 0.215, 0.185, 14)), z + 0.001); chapa(M, 'madeira', c(elipse(0, 0.62, 0.135, 0.125, 12)), z + 0.002)
    for s in (-1, 1):
        chapa(M, 'madeira2', c(elipse(s * 0.052, 0.648, 0.020, 0.014, 6)), z + 0.003); chapa(M, 'madeira', c(elipse(s * 0.165, 0.70, 0.04, 0.045, 7)), z + 0.002)
        chapa(M, 'madeira', c([(s * 0.10, 0.45), (s * 0.27, 0.36), (s * 0.24, 0.20), (s * 0.18, 0.20), (s * 0.20, 0.33), (s * 0.09, 0.37)]), z + 0.001); chapa(M, 'madeira', c([(s * 0.04, 0.24), (s * 0.20, 0.20), (s * 0.18, 0.02), (s * 0.23, 0.0), (s * 0.08, 0.0), (s * 0.10, 0.12)]), z + 0.001)
    chapa(M, 'madeira', c(elipse(0, 0.33, 0.135, 0.15, 12)), z + 0.0015); chapa(M, 'pintura', c([(-0.13, 0.27), (0.13, 0.27), (0.07, 0.12), (-0.07, 0.12)]), z + 0.003); chapa(M, 'pintura', c([(-0.018, 0.555), (0.018, 0.555), (0.013, 0.49), (-0.013, 0.49)]), z + 0.003)

def cama_altar(style):
    def de_bes(M, w, d, h):
        # (bricks of mud under forty coats of lime: the bed at the height of the hips, two steps up to it at the foot, a low lip at its head and its back; Bes on its front, and a mat on it)
        zb, zf = -d / 2 + 0.004, d / 2 - 0.006; xs = w / 2 - 0.40; xa = -w / 2 + 0.008; xb = w / 2 - 0.008
        bloco_mole(M, 'reboco', (xa, 0, zb), (xs, h - 0.03, zf), r=0.035, n=(4, 2, 2), amp=0.006, seed=530, faces='xXYZ'); bloco_mole(M, 'reboco', (xs - 0.04, 0, zb), (xb, h - 0.03, zb + 0.46), r=0.035, n=(1, 2, 1), amp=0.005, seed=531, faces='XYZ')
        for k, (y, z) in enumerate(((0.43, zb + 0.655), (0.215, zf))): bloco_mole(M, 'reboco', (xs - 0.02, 0, zb + 0.42), (xb, y, z), r=0.03, n=(1, 1, 1), amp=0.004, seed=532 + k, faces='XYZ')
        bloco_mole(M, 'reboco', (xa, h - 0.06, zb), (xa + 0.07, h + 0.0, zf - 0.01), r=0.03, n=(1, 1, 2), amp=0.003, seed=535, faces='xXYzZ', arco=1); bloco_mole(M, 'reboco', (xa, h - 0.06, zb), (xb, h + 0.0, zb + 0.06), r=0.026, n=(4, 1, 1), amp=0.003, seed=536, faces='xXYZ', arco=1)
        z = zf + 0.0005; X0, X1 = xa + 0.05, xs - 0.05
        for y0, y1, q in ((0.565, 0.585, 'pintura'), (0.045, 0.058, 'madeira2')): caixa(M, q, (X0, y0, z - 0.004), (X1, y1, z), ch=0.0)
        bes(M, (X0 + X1) / 2, 0.062, 0.50, z)
        for s in (-1, 1):
            if M.lod: break
            x = (X0 + X1) / 2 + s * 0.36; risco(M, 'pintura', [(x + 0.02 * math.sin(u * 5), 0.08 + 0.42 * u, z) for u in [i / 6 for i in range(7)]], 0.006)
            for i in range(5): u = 0.25 + 0.16 * i; t = 1 if i % 2 else -1; chapa(M, 'pintura', elipse(x + t * 0.038, 0.08 + 0.42 * u, 0.030, 0.013, 7), z + 0.001)
        trama(M, 'palha', xa + 0.09, xb - 0.04, zb + 0.08, zb + 0.44, h - 0.034, esp=0.010, nu=10, nv=4, ondas=9, amp=0.003, seed=7); M.anchor('tampo', xa + 0.3, h - 0.02, zf - 0.12, 0.3, 0.16)
    return {'bes': de_bes}[style]

def nicho_bustos(style):
    def de_arco(M, w, d, h):
        # (an arch sunk in the lime, a red line and an ochre one round it, dark inside; the sill the busts stand on)
        zb = -d / 2 + 0.004; a = w / 2 - 0.10; y0 = 0.10; ys = h - 0.13 - a * 0.52; n = 12
        fora = [(-w / 2 + 0.012, y0 - 0.05), (-w / 2 + 0.012, h - 0.02), (w / 2 - 0.012, h - 0.02), (w / 2 - 0.012, y0 - 0.05)]
        arco = [(-a, y0)] + [(-a * math.cos(math.pi * k / n), ys + a * 0.52 * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(a, y0)]; m = len(arco) - 1
        def borda(t):  # (the outer edge met at the same share of the way round)
            L = [fora[0], fora[1], fora[2], fora[3]]; q = t * 3; i = min(2, int(q)); u = q - i; return (L[i][0] + (L[i + 1][0] - L[i][0]) * u, L[i][1] + (L[i + 1][1] - L[i][1]) * u)
        zf = zb + 0.045; lamina(M, 'reboco', lambda u, v: (lambda p, q: (p[0] + (q[0] - p[0]) * v, p[1] + (q[1] - p[1]) * v, zf - 0.010 * v * v * v))(arco[min(m, int(round(u * m)))], borda(u)), m, 2, uvs=(2.4, 0.2)); lamina(M, 'reboco', lambda u, v: (lambda p: (p[0], p[1], zf - (zf - zb) * v))(arco[min(m, int(round(u * m)))]), m, 1)
        # (its bottom in rings: the lamp's smoke has its place in the middle of them)
        cy = (y0 + ys) / 2; lamina(M, 'reboco', lambda u, v: (lambda p: (p[0] * v, cy + (p[1] - cy) * v, zb + 0.002))((arco + [arco[0]])[int(round(u * (m + 1)))]), m + 1, 3, uvs=(2.4, 0.4)); fuma(M, 0, y0 + 0.16, zb, 0.95, 0.42, 1.1); caixa(M, 'reboco', (-w / 2 + 0.012, y0 - 0.055, zb), (-w / 2 + 0.03, h - 0.02, zf - 0.010), ch=0.0); caixa(M, 'reboco', (w / 2 - 0.03, y0 - 0.055, zb), (w / 2 - 0.012, h - 0.02, zf - 0.010), ch=0.0); caixa(M, 'reboco', (-w / 2 + 0.012, h - 0.04, zb), (w / 2 - 0.012, h - 0.018, zf - 0.010), ch=0.0)
        for r, q, f in ((0.020, 'pintura', 1.03), (0.010, 'madeira', 1.085)): risco(M, q, [(x * f, y0 + (y - y0) * f, zf + 0.001) for x, y in arco], r * 0.6)
        prancha(M, 'madeira', (-w / 2 + 0.03, y0, 0.0), (w / 2 - 0.03, y0, 0.0), d - 0.012, 0.028, seed=541, viva=0.0, n=4)
        for k in range(5): M.anchor('prateleira', -0.42 * w / 1.25 + 0.21 * w / 1.25 * k, y0, 0.0, 0.17, d)
    return {'arco': de_arco}[style]

# ------------------------------ the altar of steps ------------------------------
def altar_miniaturas(style):
    def de_degraus(M, w, d, h):
        # (three little steps of mud and lime, the red line on the edge of each, a stepped frieze on the lowest; the small ones stand on them, in order of age)
        zb = -d / 2 + 0.004; F = ((0.22, d / 2 - 0.008), (0.42, d / 2 - 0.15), (h - 0.006, d / 2 - 0.29))
        for k, (y, z) in enumerate(F):
            m = 0.0 + 0.035 * k; bloco_mole(M, 'reboco', (-w / 2 + 0.008 + m, 0 if k == 0 else F[k - 1][0] - 0.03, zb), (w / 2 - 0.008 - m, y, z), r=0.022, n=(4, 1, 1), amp=0.004, seed=550 + k, faces='xXYZ'); caixa(M, 'pintura', (-w / 2 + 0.035 + m, y - 0.055, z - 0.008), (w / 2 - 0.035 - m, y - 0.032, z - 0.0015), ch=0.0)
        n = 7 if M.lod == 0 else 0
        for i in range(n): x = -w / 2 + 0.115 + (w - 0.23) * i / (n - 1); z = F[0][1] - 0.0015; chapa(M, 'pintura' if i % 2 == 0 else 'madeira2', [(x - 0.055, 0.04), (x + 0.055, 0.04), (x + 0.055, 0.075), (x + 0.028, 0.075), (x + 0.028, 0.11), (x - 0.028, 0.11), (x - 0.028, 0.075), (x - 0.055, 0.075)], z)
        for k, (n, y, z) in enumerate(((3, F[0][0], F[0][1] - 0.075), (2, F[1][0], F[1][1] - 0.07), (2, F[2][0], F[2][1] - 0.07))):
            for i in range(n): M.anchor('tampo', ((i - (n - 1) / 2) * (0.32 if n == 3 else 0.42)) * w / 1.1, y, z, 0.12, 0.11)
    return {'degraus': de_degraus}[style]

# ------------------------------ the posts ------------------------------
def poste_entalhado(style):
    def de_corda(M, w, d, h):
        # (squared by the axe, its edges off; two cords plaited cut into its front from the knee to the eyes, the marks of the children's heights beside them or the pegs; its foot on a stone)
        r = w / 2 - 0.004; seixo(M, 'pedra', (0, 0.012, 0), (r, 0.028, r), seed=560, seg=8, nv=3, bruto=0.06); k = 4; e = r * 0.90
        tabua(M, 'madeira', (-e, 0.018, -e), (e, h, e), ch=0.022, grain='y', seed=561, jit=0.004); t1 = 1.42 if h < 2.2 else h - 0.72; n = int(round((t1 - 0.42) * 22)) + 1 if M.lod == 0 else 0   # (a tall room's post: the cords go on up)
        for f in (0, 1):
            if n: tubo(M, 'pintura' if f else 'madeira2', [(0.030 * math.sin(i * math.pi / 2.75 + f * math.pi), 0.42 + (t1 - 0.42) * i / (n - 1), e + 0.0005 + 0.003 * math.cos(i * math.pi / 2.75 + f * math.pi)) for i in range(n)], 0.0078, seg=4, chao=None, caps=False)
        for y in (0.36, t1 + 0.06): caixa(M, 'madeira2', (-e - 0.003, y, -e - 0.003), (e + 0.003, y + 0.028, e + 0.003), ch=0.006)
        for i in range(6): a = (i % 2) * math.pi; y = 1.56 + 0.05 * (i // 2) if h > 1.8 else h - 0.24 + 0.05 * (i // 2); M.anchor('gancho', math.cos(a) * (e + 0.01), min(y, h - 0.03), 0.0, 0.1, 0.1)
        M.anchor('riscos', 0, 0.3, -e, 2 * e, 0.02)
    return {'corda': de_corda}[style]

def tronco_pintado(style):
    def de_faixas(M, w, d, h):
        # (a palm trunk under lime: three bands of white, ochre and blue where a hand reaches, a capital only thicker; its foot in a ring of mud)
        r = w / 2 - 0.012; n = 8 if M.lod == 0 else 3; P = [(0.03 + (h - 0.03) * k / n, r * (0.94 + 0.05 * math.sin(k * 2.1) + 0.03 * (k == n))) for k in range(n + 1)]; torno(M, 'madeira', P, seg=12, sharp=89); torno(M, 'reboco', [(0.0, w / 2 - 0.002), (0.05, w / 2 - 0.004), (0.085, r * 0.95)], seg=12, cap0=False, cap1=False, sharp=89)
        R = lambda y: r * 1.012 + 0.0016
        for y0, y1, q in ((0.62, 0.74, 'reboco'), (0.745, 0.80, 'pintura'), (1.18, 1.28, 'reboco'), (1.285, 1.36, 'pintura'), (1.74, 1.86, 'reboco')):
            if y1 < h - 0.05: torno(M, q, [(y0, R(y0)), ((y0 + y1) / 2, R(y0) + 0.002), (y1, R(y1))], seg=12, cap0=False, cap1=False, sharp=89)
        for k in range(3): M.anchor('gancho', math.sin(k * 2.1) * r, 1.5 + 0.06 * k, math.cos(k * 2.1) * r, 0.1, 0.1)
    return {'faixas': de_faixas}[style]

# ------------------------------ the first cities' platform and wall ------------------------------
def plataforma(style):
    def branca(M, w, d, h):
        # (where they sleep, and under which they bury: a bench of clay as wide as two, its corners round, its lime as thick as a finger, its edge red; a mat, a fleece at its head)
        zb, zf = -d / 2 + 0.004, d / 2 - 0.008; bloco_mole(M, 'reboco', (-w / 2 + 0.008, 0, zb), (w / 2 - 0.008, h - 0.012, zf), r=0.075, n=(6, 1, 3), amp=0.007, seed=570, faces='xXYZ', arco=3)
        # (the red of its edge: a brush's width along the round of the lip, on the three sides that show)
        r = 0.075; on = onda(570, 0.007); x0, x1, yt = -w / 2 + 0.008 + r, w / 2 - 0.008 - r, h - 0.012 - r
        def lip(cx, cz, ux, uz, v): t = 0.30 + 0.62 * v; u_ = (ux * math.cos(t), math.sin(t), uz * math.cos(t)); p = (cx + u_[0] * r, yt + u_[1] * r, cz + u_[2] * r); k = on(*p) - 0.007 + 0.0022; return (p[0] + u_[0] * k, p[1] + u_[1] * k, p[2] + u_[2] * k)
        lamina(M, 'pintura', lambda u, v: lip(x0 + (x1 - x0) * u, zf - r, 0, 1, v), 12, 1)
        for s in (-1, 1): lamina(M, 'pintura', lambda u, v: lip(x0 if s < 0 else x1, zf - r + (zb + r - zf + r) * (u if s > 0 else 1 - u), s, 0, v), 5, 1); lamina(M, 'pintura', lambda u, v: (lambda a: lip(x0 if s < 0 else x1, zf - r, s * math.sin(a), math.cos(a), v))(math.pi / 2 * (u if s > 0 else 1 - u)), 4, 1)
        trama(M, 'palha', -w / 2 + 0.10, w / 2 - 0.10, zb + 0.07, zf - 0.13, h - 0.016, esp=0.010, nu=14, nv=6, ondas=9, amp=0.003, borda=None, seed=8); almofada(M, 'couro', (-w / 2 + 0.12, h - 0.010, zb + 0.12), (-w / 2 + 0.44, h + 0.035 - 0.035, zf - 0.24), e=0.6, nu=10, nv=5)
        M.anchor('tampo', w / 2 - 0.3, h, 0, 0.3, 0.4)
    return {'branca': branca}[style]

def chifres(M, x, y, z, s, k=1.0):
    """horns of clay, modelled by hand on a clay post: two crescents, limed, their points red"""
    for t in (-1, 1): p = [(x + t * 0.02 * k, y, z), (x + t * 0.085 * k, y + 0.012 * k, z + 0.012), (x + t * 0.125 * k, y + 0.055 * k, z + 0.014), (x + t * 0.118 * k, y + 0.115 * k, z + 0.008)]; C = curva(p, 7 if M.lod == 0 else 3); tubo(M, 'reboco', C, 0.026 * k, seg=6, rs=[k * (0.034 - 0.025 * (i / (len(C) - 1)) ** 1.5) for i in range(len(C))], chao=None)

def parede_maos(style):
    def caiada(M, w, d, h):
        # (the wall where each one leaves a hand: smoothed once a year, a low swell of lime left on it by so many coats; at its two sides the clay posts with the horns. The hands themselves are of the
        # people of the house: js/casa-assina.js paints them)
        zb = -d / 2 + 0.003; f = onda(580, 0.004, 0.5); lamina(M, 'reboco', lambda u, v: (-w / 2 + 0.03 + (w - 0.06) * u, 0.0 + (h - 0.004) * v, zb + 0.006 + 0.006 * min(1.0, 8 * u, 8 * (1 - u)) * min(1.0, 8 * v, 8 * (1 - v)) + abs(f(u * 2, v * 2, 0)) * math.sin(math.pi * u)), 10, 7, uvs=(w, h))
        for s in (-1, 1):
            x = s * (w / 2 - 0.075); bloco_mole(M, 'reboco', (x - 0.062, 0, zb), (x + 0.062, h - 0.16, zb + 0.040), r=0.032, n=(1, 4, 1), amp=0.004, seed=582 + s, faces='xXYZ'); caixa(M, 'pintura', (x - 0.040, 0.10, zb + 0.037), (x + 0.040, 0.118, zb + 0.0395), ch=0.0); chifres(M, x, h - 0.19, zb + 0.022, s, 0.55)
        M.anchor('maos', 0, 0, zb + 0.013, w - 0.30, h)
    return {'caiada': caiada}[style]

# ------------------------------ the wall of the trade ------------------------------
def parede_oficio(style):
    def de_paus(M, w, d, h):
        # (two rails on the wall, one high, one at the hip, of split wood, with their pegs: the tools and the sign hang from them. Nothing on it is the piece's)
        zb = -d / 2 + 0.004
        for k, y in enumerate((h - 0.075, 0.20) if h > 0.7 else (h - 0.075,)):   # (under the north's low loft, the high one alone)
            M.at(0, y, zb + 0.002, rx=math.pi / 2); prancha(M, 'madeira', (-w / 2 + 0.008, 0.024, 0.0), (w / 2 - 0.010, 0.022, 0.004), 0.065 - 0.012 * k, 0.022, seed=590 + k, viva=0.012, n=8); M.pop(); m = 5 if k == 0 else 4
            for i in range(m): x = w * (-0.4 + 0.8 * i / (m - 1)); tubo(M, 'madeira2', [(x, y - 0.003, zb + 0.02), (x, y + 0.014, zb + 0.066)], 0.010, seg=6, rs=[0.0085, 0.0105], chao=None); M.anchor('gancho', x, y + 0.006, zb + 0.054, 0.18, 0.05)
        for s in (-1, 1): tabua(M, 'madeira2', (s * (w / 2 - 0.07) - 0.016, h - 0.15, zb), (s * (w / 2 - 0.07) + 0.016, h - 0.004, zb + 0.012), ch=0.004, grain='y', seed=593 + s)
        M.anchor('sinal', 0, h / 2, zb + 0.02, w - 0.06, h - 0.1)
    return {'paus': de_paus}[style]

# ------------------------------ the ladder, the rail, the well, the line ------------------------------
def escada_mao(style):
    def de_paus(M, w, d, h):
        # (two poles of the same tree, split, leaning as they lean in the house: from the front of the floor to the back above; the rungs tied with cord, the third worn hollow)
        z = lambda y: d / 2 - 0.05 - (d - 0.10) * y / h; n = max(3, int(round(h / 0.28)))
        for s in (-1, 1): galho(M, 'madeira', (s * (w / 2 - 0.055), 0, z(0)), (s * (w / 2 - 0.075), h, z(h)), 0.032, seed=600 + s, n=7, torto=0.014, seg=8, ponta=0.82)
        for k in range(1, n):
            y = h * k / n; galho(M, 'madeira2', (-w / 2 + 0.022, y, z(y) + 0.028), (w / 2 - 0.022, y + 0.006 * ((k * 5) % 3 - 1), z(y) + 0.028), 0.017, seed=604 + k, n=3, torto=0.006, seg=6, ponta=0.92, chao=None)
            for s in (-1, 1):
                if M.lod == 0: ovo(M, 'palha', s * (w / 2 - 0.062), y, z(y) + 0.012, 0.036, 0.020, 0.034, seg=6, nv=3)
        M.anchor('topo', 0, h, z(h), w, 0.05)
    return {'paus': de_paus}[style]

def parapeito(style):
    def de_varas(M, w, d, h):
        # (a metre of it, that meets the next: a post at each end, half its own, a rail for the hands, the uprights of rods, one of them of another wood)
        z = 0.0; galho(M, 'madeira', (-w / 2, h - 0.03, z), (w / 2, h - 0.03, z), 0.027, seed=620, n=2, torto=0.0, seg=8, ponta=1.0, chao=None); tabua(M, 'madeira2', (-w / 2, 0.075, z - 0.022), (w / 2, 0.115, z + 0.022), ch=0.006, grain='x', seed=621); n = 7
        for k in range(n): x = -w / 2 + (k + 0.5) * w / n; galho(M, 'madeira2' if k in (2,) else 'madeira', (x, 0.11, z), (x + 0.004 * ((k * 3) % 3 - 1), h - 0.045, z), 0.0135, seed=623 + k, n=4, torto=0.007, seg=5, ponta=0.92, chao=None)
        for s in (-1, 1): tabua(M, 'madeira', (s * w / 2 - (0.035 if s > 0 else 0), 0, z - 0.035), (s * w / 2 + (0.035 if s < 0 else 0), h - 0.004, z + 0.035), ch=0.008, grain='y', seed=633 + s, jit=0.002)
    return {'varas': de_varas}[style]

def poco(style):
    def de_pedra(M, w, d, h):
        # (a ring of stones bedded in clay, its lip worn by the cords into four grooves; two boards over half of it, the pail and its cord on them)
        R = min(w, d) / 2 - 0.012; n = 9 if M.lod == 0 else 7; ri = R - 0.13; H = h - 0.10; torno(M, 'reboco', [(0.0, R - 0.022), (H * 0.5, R - 0.030), (H, R - 0.026)], seg=n * 2 if M.lod == 0 else n, cap0=False, cap1=False, sharp=89)
        for j in range(3 if M.lod == 0 else 1):
            for i in range(n):
                if M.lod: break
                a = TAU * (i + 0.5 * (j % 2)) / n + 0.05 * math.sin(i * 2.3 + j * 4.1); y = H * (j + 0.5) / 3; q = 0.92 + 0.05 * ((i * 7 + j * 3) % 4); M.at(math.sin(a) * (R - 0.052), y, math.cos(a) * (R - 0.052), a); seixo(M, 'pedra', (0, 0, 0), (0.128 * q, H / 6 * 1.10, 0.054), seed=640 + i + 20 * j, seg=7, nv=3, bruto=0.07, chao=False); M.pop()
        torno(M, 'pedra', [(H - 0.004, R - 0.02), (H + 0.012, R + 0.0), (h - 0.035, R + 0.002), (h - 0.02, R - 0.018), (h - 0.022, ri + 0.018), (h - 0.045, ri), (0.10, ri - 0.004)], seg=16 if M.lod == 0 else 10, cap0=False, cap1=False, sharp=60); torno(M, 'liquido', [(0.22, ri), (0.221, 0.0001)], seg=14, cap0=False, cap1=False); fuma(M, 0, 0.2, 0, 0.42, 0.7, 1.2)
        prancha(M, 'madeira', (-R + 0.02, h - 0.002, -R * 0.62), (R - 0.03, h, -R * 0.60), 0.15, 0.024, seed=661, viva=0.010, n=5); prancha(M, 'madeira', (-R + 0.04, h - 0.001, -R * 0.62 + 0.155), (R - 0.01, h, -R * 0.62 + 0.155), 0.13, 0.024, seed=662, viva=0.012, n=5)
        for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)): M.anchor('corda', a * (R - 0.06), h, b * (R - 0.06), 0.1, 0.1)
        for k in range(2): aro_palha(M, 0.13 + 0.01 * k, -R * 0.55, 0.075 - 0.012 * k, 0.016, h + 0.0 - 0.016 * (1 - k) - 0.0)
    return {'pedra': de_pedra}[style]

def varal(style):
    def corda_e_pregos(M, w, d, h):
        # (a cord between two pegs, sagging a hand; where it is knotted, its end hangs)
        zb = -d / 2 + 0.004
        for s in (-1, 1): tubo(M, 'madeira2', [(s * (w / 2 - 0.02), h - 0.035, zb), (s * (w / 2 - 0.022), h - 0.018, d / 2 - 0.006)], 0.011, seg=6, chao=None); no(M, s * (w / 2 - 0.026), h - 0.022, d / 2 - 0.024, 0.013)
        corda(M, [(-w / 2 + 0.026, h - 0.022, d / 2 - 0.024), (-w * 0.2, h - 0.055, d / 2 - 0.026), (w * 0.2, h - 0.057, d / 2 - 0.026), (w / 2 - 0.026, h - 0.022, d / 2 - 0.024)], 0.0055, n=9); corda(M, [(w / 2 - 0.026, h - 0.024, d / 2 - 0.02), (w / 2 - 0.034, h - 0.05, d / 2 - 0.012), (w / 2 - 0.030, 0.004, d / 2 - 0.014)], 0.0045, n=4)
        for k in range(4): M.anchor('gancho', -w * 0.33 + w * 0.22 * k, h - 0.05, d / 2 - 0.026, 0.2, 0.04)
    return {'corda': corda_e_pregos}[style]
