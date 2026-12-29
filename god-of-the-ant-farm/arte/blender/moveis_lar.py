# moveis_lar: the fires of the houses, each people's own (the interiors 3, the wave B, the front B5 — D-1542): the masonry stove of the Roman with
# the wood in its arch, the brazier of clay, the round hearth of the Greek in the middle of the floor, the three stones and the griddle of the Aztec,
# the long fire of the North between field stones, the low oven and the kerbed hearth of the first cities, and the little fire against a wall of whoever
# has no room for more. They are open and low: the flame is seen from the door. Nothing stands on them — no pot, no bread, no cup: what a household
# cooks in is the decoration's, by what it has (rule 980) —, and no iron is in them: a poor hearth holds its pot on horns of clay or on stones.
# Each says where its fire is (the anchor «fogo»: the middle of the embers, their width and depth), where a pot may stand (tampo, pote), and has
# blackened where it burns (fuma). The frame, the parts and the rules: moveis_pecas.py; the hand: moveis_mao.py.
import math
from moveis_forma import caixa, tabua, torno, cilindro, tubo, curva, arco_pts, lamina, pedra, brasas, tora, ovo, bloco_arco, TAU
from moveis_mao import bloco_mole, seixo, prancha, galho, fuma, mancha, faixa, cinza, estrela, trama, onda

def chifre(M, part, x, z, y, h, r, para, vira=0.35):
    """a horn of clay on the rim of a fire, bent inward over it: a pot stands on three of them"""
    a = math.atan2(para[1] - z, para[0] - x); c, s = math.cos(a), math.sin(a)
    tubo(M, part, [(x, y, z), (x + c * h * vira * 0.25, y + h * 0.55, z + s * h * vira * 0.25), (x + c * h * vira, y + h * 0.95, z + s * h * vira)], r, seg=7 if M.lod == 0 else 5, rs=[r * 1.25, r, r * 0.72], chao=None)

def achas(M, x0, x1, z0, z1, y, n, r, seed=0, ao_fundo=True):
    """split logs stacked in a niche, their ends to the front: no two of one size"""
    k = 0; yy = y; row = 0
    while k < n:
        m = max(1, int((x1 - x0) / (2.05 * r)) - row % 2)
        for i in range(m):
            if k >= n: break
            rr = r * (0.78 + 0.3 * ((k * 7 + seed) % 5) / 4); cx = x0 + (x1 - x0) * (i + 0.5 + 0.25 * (row % 2)) / (m + 0.25); recuo = 0.05 * ((k * 3 + seed) % 4) / 3
            tora(M, 'madeira2', (cx, yy + rr, z0), (cx + 0.012 * ((k % 3) - 1), yy + rr, z1 - recuo), rr, seg=6, seed=seed + k, cerne='madeira'); k += 1
        yy += r * 1.75; row += 1

# ------------------------------ o fogão do romano: the fire up on its bench, the wood in the arch below ------------------------------
def fogao(style):
    def arco(M, w, d, h):
        # (a bench of rubble and lime, knee to waist high: an arch in its front, off the middle, where the wood waits; its top of flat tiles, their
        # edge seen from the room; the fire on the left of it, open, in a low lip of tiles, three horns of clay to hold the pot; the right side free.
        # No hood: the smoke goes up the wall, and the wall shows it)
        x0, x1, z0, z1 = -w / 2 + 0.006, w / 2 - 0.006, -d / 2 + 0.004, d / 2 - 0.03; yt = 0.775; ax = 0.12; aw = 0.52
        bloco_arco(M, 'reboco', (x0, 0, z0), (x1, yt, z1), aw, 0.5, 0.46, seg=8, part_fundo='reboco', cx=ax)
        for s in (-1, 1): tubo(M, 'reboco', [(s * (w / 2 - 0.022), 0.0, z1 - 0.016), (s * (w / 2 - 0.018), yt * 0.5, z1 - 0.014), (s * (w / 2 - 0.021), yt, z1 - 0.016)], 0.016, seg=7, caps=False)   # (its corners rubbed round by whoever goes by)
        # (the ring of the arch: tiles set on edge round it, the lime worn off them)
        if M.lod == 0:
            for k in range(7):
                a = math.pi * (k + 0.5) / 7; r0 = aw / 2 + 0.002; M.at(ax - math.cos(a) * r0, 0.24 + math.sin(a) * r0, z1 - 0.012, rz=-(a - math.pi / 2)); caixa(M, 'barro', (-0.034, 0.0, -0.01), (0.034, 0.05 + 0.012 * (k % 3) / 2, 0.02), ch=0.004, seed=20 + k, jit=0.003); M.pop()
        achas(M, ax - 0.235, ax + 0.235, z0 + 0.12, z1 - 0.07, 0.0, 7 if M.lod == 0 else 3, 0.056, seed=3)
        # (the top: two courses of tile, the upper one standing out a finger; no two edges in line)
        n = 5 if M.lod == 0 else 1
        for k in range(n):
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; pedra(M, 'barro', (a + 0.003, yt, z0), (b - 0.003, 0.81, z1 + 0.022 - 0.004 * (k * 3 % 4)), seed=30 + k, jit=0.003, ch=0.007)
        # (the fire's place: a lip of tiles on edge on three sides, the ash, the embers)
        fx, fz = x0 + 0.29, z0 + 0.27; q = 0.2
        for a, b, c, e in ((fx - q, fz - q, fx + q, fz - q + 0.035), (fx - q, fz - q + 0.035, fx - q + 0.035, fz + q), (fx + q - 0.035, fz - q + 0.035, fx + q, fz + q)): pedra(M, 'barro', (a, 0.81, b), (c, 0.872, e), seed=40, jit=0.004, ch=0.008)
        cinza(M, fx - q + 0.03, fx + q - 0.03, fz - q + 0.03, fz + q, 0.81, seed=5, h=0.028, n=5); mancha(M, 'barro', fx + 0.02, fz + 0.03, 0.33, 0.8115, 0.8, rz=0.25, seed=2)
        for x, z in ((fx - 0.115, fz + 0.08), (fx + 0.115, fz + 0.08), (fx, fz - 0.12)): chifre(M, 'barro', x, z, 0.815, 0.1, 0.02, (fx, fz))
        fuma(M, fx, 0.86, z0, 0.34, 0.72, 1.5); fuma(M, fx, 0.84, fz, 0.24, 0.4); fuma(M, ax, 0.1, z0 + 0.1, 0.42, 0.55)
        M.anchor('fogo', fx, 0.835, fz, 0.24, 0.24); M.anchor('tampo', x1 - 0.34, 0.812, 0.02, 0.5, 0.4); M.anchor('tampo', fx, 0.905, fz, 0.2, 0.2)
    return {'arco': arco}[style]

# ------------------------------ o fogareiro de barro: a fire one can carry ------------------------------
def fogareiro(style):
    def tambor(M, w, d, h):
        # (the brazier of the south: a drum of clay, waisted, its mouth for the draught in front, a bowl at the top with its lip turned out and three horns)
        R = min(w, d) / 2 - 0.012; e = 0.94
        pf = [(0.0, R * 0.80), (0.03, R * 0.86), (0.07, R * 0.80), (0.17, R * 0.70), (0.27, R * 0.78), (0.35, R * 0.97), (0.385, R), (0.40, R * 0.965), (0.392, R * 0.86), (0.33, R * 0.62), (0.31, R * 0.30)]
        torno(M, 'barro', pf, seg=20, oval=e, sharp=70, cap1=False)
        for y in (0.085, 0.29): torno(M, 'barro', [(y - 0.01, R * (0.79 if y < 0.1 else 0.83)), (y, R * (0.79 if y < 0.1 else 0.83) + 0.014), (y + 0.01, R * (0.79 if y < 0.1 else 0.86))], seg=20 if M.lod == 0 else 10, oval=e, cap0=False, cap1=False)
        # (its mouth: a pointed arch cut in the front, the lip of it pressed out by the thumb; the dark, and the red at its floor)
        f = lambda x, y: math.sqrt(max(0.0, (R * (0.70 + 0.18 * abs(y - 0.17) / 0.12)) ** 2 - x * x)) * e + 0.004
        lamina(M, 'reboco', lambda u, v: ((u - 0.5) * 0.17 * (1 - 0.35 * v * v), 0.075 + 0.125 * v * (1 - (2 * u - 1) ** 2 * 0.25), f((u - 0.5) * 0.17, 0.075 + 0.125 * v)), 4, 3); fuma(M, 0, 0.13, R * 0.72, 0.16, 0.97)
        lamina(M, 'brasa', lambda u, v: ((u - 0.5) * 0.11, 0.08 + 0.022 * v * math.sin(math.pi * u), f((u - 0.5) * 0.11, 0.09) + 0.003), 4, 1)
        tubo(M, 'barro', [(-0.092, 0.07, f(0.092, 0.07)), (-0.075, 0.165, f(0.075, 0.165)), (0, 0.205, f(0, 0.205)), (0.075, 0.165, f(0.075, 0.165)), (0.092, 0.07, f(0.092, 0.07))], 0.013, seg=5, chao=None)
        cinza(M, -R * 0.66, R * 0.66, -R * 0.62, R * 0.62, 0.325, seed=9, h=0.02, brasa=0.72, n=6, redonda=True)
        for k in range(3): a = math.pi / 2 + TAU * k / 3; chifre(M, 'barro', math.cos(a) * R * 0.86, math.sin(a) * R * 0.86 * e, 0.375, h - 0.385, 0.024, (0, 0), 0.5)
        for s in (-1, 1): tubo(M, 'barro', [(s * R * 0.92, 0.33, -0.05), (s * (R + 0.008), 0.315, -0.03), (s * (R + 0.008), 0.315, 0.03), (s * R * 0.92, 0.33, 0.05)], 0.013, seg=5, chao=None)
        fuma(M, 0, 0.40, 0, R * 0.95, 0.62); M.anchor('fogo', 0, 0.35, 0, 0.3, 0.3); M.anchor('tampo', 0, h - 0.03, 0, 0.26, 0.26)
    def ferradura(M, w, d, h):
        # (the Nile's, and whoever builds in mud: a horseshoe of it as high as the shin, open in front, thumbed smooth, three lumps on its back for the pot; the
        # fire on the floor of it)
        R = min(w, d) / 2 - 0.02; n = 13 if M.lod == 0 else 7; P = []; H = h - 0.09
        for k in range(n): a = math.radians(128) + math.radians(284) * k / (n - 1); P.append((0, a))
        Pm = M.p('reboco'); w0 = onda(31, 0.012, 0.5)
        # (the wall: a round-topped section swept along the horseshoe, higher at its back)
        sec = [(-0.055, 0.0), (-0.060, 0.45), (-0.045, 0.88), (0.0, 1.0), (0.042, 0.88), (0.05, 0.45), (0.05, 0.0)]; rows = []
        for i, (_, a) in enumerate(P):
            c, s = math.cos(a), math.sin(a); alto = H * (0.74 + 0.26 * max(0.0, -s)) * (0.82 if i in (0, n - 1) else 1); row = []
            for (o, y) in sec:
                rr = R - 0.06 + o * -1 + w0(c, y, s); row.append(((c * rr, y * alto, s * rr * 0.97), (c * -o * 14, 0.2 + max(0, y - 0.7) * 3.4, s * -o * 14)))
            rows.append([Pm.v(M.tp(p), M.tn(q), (i * 0.11, y * H)) for (p, q), (_, y) in zip(row, sec)])
        for i in range(n - 1):
            for j in range(len(sec) - 1): Pm.quad(rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1])
        for i in (0, n - 1): (_, a) = P[i]; c, s = math.cos(a), math.sin(a); ovo(M, 'reboco', c * (R - 0.055), H * 0.30, s * (R - 0.055) * 0.97, 0.062, H * 0.30, seg=9, nv=5)
        for a in (math.radians(-90), math.radians(24), math.radians(156)):
            c, s = math.cos(a), math.sin(a); alto = H * (0.74 + 0.26 * max(0.0, -s)); ovo(M, 'reboco', c * (R - 0.078), alto + 0.012, s * (R - 0.078), 0.056, 0.036, seg=8, nv=4)
        cinza(M, -R * 0.62, R * 0.62, -R * 0.55, R * 0.78, 0.004, seed=13, h=0.05, brasa=0.62, n=6); estrela(M, 0, 0.05, 0.02, 0.3, 0.017, n=3, seed=6, a0=1.05, abre=1.5)
        fuma(M, 0, 0.1, -R * 0.4, R * 1.15, 0.72, 1.3); M.anchor('fogo', 0, 0.06, 0, 0.3, 0.3); M.anchor('tampo', 0, H * 0.86, -0.02, 0.26, 0.26)
    return {'tambor': tambor, 'ferradura': ferradura}[style]

# ------------------------------ a lareira redonda: Hestia in the middle of the floor ------------------------------
def lareira_redonda(style):
    def hestia(M, w, d, h, faixa_=True, paus=5):
        # (a low basin of clay a hand high, its lip rolled out and polished by the hands and the feet of the house, a band of slip round it; the ash raked
        # to the middle, the sticks with their heads together, three horns for the pot — the light of the whole room)
        R = min(w, d) / 2 - 0.008; ox, oz = w / (2 * R + 0.016), d / (2 * R + 0.016); M.at(s=(ox, 1, oz)); H = h * 0.60; g = 30 if M.lod == 0 else 14
        pf = [(0.0, R * 0.86), (H * 0.10, R * 0.90), (H * 0.52, R * 0.925), (H * 0.70, R * 0.985), (H * 0.86, R), (H * 0.985, R * 0.95), (H, R * 0.88), (H * 0.93, R * 0.80), (H * 0.66, R * 0.74), (H * 0.34, R * 0.68)]
        torno(M, 'barro', pf, seg=g, sharp=75, cap0=False, cap1=False)
        if faixa_: faixa(M, 'pintura', pf[:4], H * 0.20, H * 0.46, seg=g, fora=0.0035)
        cinza(M, -R * 0.72, R * 0.72, -R * 0.72, R * 0.72, H * 0.22, seed=17, h=0.045, brasa=0.5, n=8, redonda=True)
        estrela(M, 0, 0, H * 0.36, R * 0.80, 0.02, n=paus, seed=21, a0=0.5, sobe=0.045)
        for j in range(3): a = math.pi / 2 + TAU * j / 3; chifre(M, 'barro', math.cos(a) * R * 0.74, math.sin(a) * R * 0.74, H * 0.62, h - H * 0.66, 0.026, (0, 0), 0.62)
        M.pop(); fuma(M, 0, H * 0.7, 0, R * 1.0, 0.86); M.anchor('fogo', 0, H * 0.5, 0, 0.34 * ox, 0.34 * oz); M.anchor('pote', R * 0.5 * ox, H * 0.4, R * 0.3 * oz, 0.16, 0.16); M.anchor('pote', -R * 0.5 * ox, H * 0.4, R * 0.3 * oz, 0.16, 0.16); M.anchor('tampo', 0, h - 0.02, 0, 0.24, 0.24)
    return {'hestia': hestia}[style]

# ------------------------------ as três pedras and the griddle ------------------------------
def tres_pedras(style):
    def tenamaxtle(M, w, d, h):
        # (three stones older than the house, never moved and never stepped over; the griddle of clay on them, thin at its edge, black under; long sticks fed
        # in between, their tails on the floor; the ash about them swept into a round)
        sx, sz = w / 0.70, d / 0.70; M.at(s=(sx, 1, sz)); R = 0.215
        lamina(M, 'reboco', lambda u, v: ((0.02 + 0.98 * v) * 0.325 * (1 + 0.05 * math.sin(5 * TAU * u) + 0.03 * math.sin(3 * TAU * u + 1)) * math.cos(TAU * u), 0.012 * (1 - v * v), (0.02 + 0.98 * v) * 0.325 * (1 + 0.05 * math.sin(5 * TAU * u) + 0.03 * math.sin(3 * TAU * u + 1)) * math.sin(TAU * u)), 16, 3)
        for k, (r, a) in enumerate(((0.102, 0.10), (0.112, 0.43), (0.095, 0.77))):
            t = TAU * a + math.pi / 2; seixo(M, 'pedra', (math.cos(t) * R, 0.108, math.sin(t) * R), (r, 0.118 + 0.006 * (k == 1), r * 0.88), seed=50 + k, seg=10, nv=6, bruto=0.10)
        brasas(M, 'brasa', -0.15, 0.15, -0.15, 0.15, 0.008, 0.055, seed=23, n=6); estrela(M, 0, 0, 0.008, 0.345, 0.018, n=5, seed=31, a0=0.95, sobe=0.03)
        yc = 0.222; torno(M, 'barro', [(yc + 0.018, 0.0001), (yc + 0.0, 0.13), (yc + 0.004, 0.22), (yc + 0.024, 0.27), (yc + 0.036, 0.272), (yc + 0.036, 0.262), (yc + 0.022, 0.215), (yc + 0.016, 0.0001)], seg=26 if M.lod == 0 else 14, sharp=60, cap0=False, cap1=False)
        M.pop(); fuma(M, 0, 0.12, 0, 0.29, 0.88); fuma(M, 0, 0.0, 0, 0.36, 0.7); M.anchor('fogo', 0, 0.06, 0, 0.26 * sx, 0.26 * sz); M.anchor('tampo', 0, yc + 0.019, 0, 0.36 * sx, 0.36 * sz)
    return {'tenamaxtle': tenamaxtle}[style]

# ------------------------------ o fogo comprido of a house of the North ------------------------------
def fogo_casa(style):
    def entre_pedras(M, w, d, h):
        # (a hearth in the earthen floor: stones of the field, no two alike, some set on edge, sunk by the years; the ash of the winter in it, the back log and two
        # before it, a flat stone at one end, where the bread bakes)
        x0, x1, z0, z1 = -w / 2 + 0.01, w / 2 - 0.01, -d / 2 + 0.01, d / 2 - 0.01; k = 0; t = 0.075; borda = []
        def fila(ax, az, bx, bz, n):
            for i in range(n):
                u = (i + 0.5) / n; borda.append((ax + (bx - ax) * u, az + (bz - az) * u, math.hypot(bx - ax, bz - az) / n / 2, abs(bz - az) > abs(bx - ax)))
        nx = max(4, int(round((x1 - x0) / 0.17))); nz = max(2, int(round((z1 - z0 - 0.26) / 0.15)))
        fila(x0, z1 - t, x1, z1 - t, nx); fila(x0, z0 + t, x1, z0 + t, nx); fila(x0 + t, z0 + 2 * t, x0 + t, z1 - 2 * t, nz); fila(x1 - t, z0 + 2 * t, x1 - t, z1 - 2 * t, nz)
        for x, z, m, deitada in borda:
            q = (k * 7 + 3) % 5; alto = h * (0.52 + 0.10 * q) * 0.5; rx, rz = m * (1.0 + 0.05 * (q - 2)), t * (0.98 - 0.05 * (q % 3))
            seixo(M, 'pedra', (x, alto * 0.72, z), (rz, alto, rx) if deitada else (rx, alto, rz), seed=70 + k, seg=8, nv=4, bruto=0.16, quebrada=q % 2 == 0); k += 1
        cinza(M, x0 + 1.6 * t, x1 - 1.6 * t, z0 + 1.6 * t, z1 - 1.6 * t, 0.0, seed=27, h=0.075, brasa=0.62, n=8)
        if w >= d:
            a = 0.30 * w; tora(M, 'madeira2', (-a, 0.115, z0 + 0.17), (a * 0.92, 0.12, z0 + 0.185), 0.045, seg=8, seed=33, cerne='madeira'); tora(M, 'madeira2', (-a * 0.8, 0.105, 0.09), (a * 0.35, 0.155, -0.03), 0.034, seg=7, seed=34, cerne='madeira'); tora(M, 'madeira2', (a * 0.95, 0.10, 0.10), (-a * 0.1, 0.16, 0.0), 0.03, seg=7, seed=35, cerne='madeira')
        fuma(M, 0, 0.06, 0, max(w, d) * 0.56, 0.62); fuma(M, 0, 0.1, 0, min(w, d) * 0.62, 0.45)
        for s in (-1, 1): M.anchor('fogo', s * w * 0.18, 0.12, 0, 0.28, 0.26)
        M.anchor('corrente', 0, h, 0, 0.1, 0.1); M.anchor('tampo', x1 - 0.1, h * 0.7, z1 - 0.1, 0.12, 0.12)
    return {'entre-pedras': entre_pedras}[style]

# ------------------------------ o forno de cúpula, low, of the first cities ------------------------------
def forno_cupula(style):
    def colmeia_baixa(M, w, d, h):
        # (a beehive of clay no higher than the hip, limed every year over the soot of the last, its mouth low and wide, the sill worn; the slab that shuts it
        # leaning beside; a hole at its crown, stopped with a clod)
        R = min(w, d) / 2 - 0.02; H = h * 0.76; pb = 0.12; am, ah = 0.16, 0.255; cz = -0.035
        torno(M, 'reboco', [(0.0, R), (pb * 0.6, R), (pb, R * 0.965), (pb + 0.012, R * 0.90)], seg=22, sharp=80, cap0=False, cap1=False)
        nv = 8 if M.lod == 0 else 4; w0 = onda(66, 0.014, 0.35); P0 = len(M.p('reboco').P)
        pf = [(pb + 0.006 + (H - pb) * math.sin(math.pi / 2 * k / nv) ** 0.92, max(0.055, R * 0.90 * math.cos(math.pi / 2 * k / nv) ** 0.80)) for k in range(nv + 1)]
        torno(M, 'reboco', pf, seg=22, sharp=80, cap0=False, cap1=True, z=cz); ovo(M, 'barro', 0.01, H + 0.006, cz, 0.062, 0.028, seg=8, nv=4)
        q = M.p('reboco')
        for i in range(P0, len(q.P)): x, y, z = q.P[i]; k = 1 + w0(x, y, z) * 2.2; q.P[i] = (x * k, y, cz + (z - cz) * k)   # (never quite round: the hand that limes it every year)
        # (the mouth: a thick lip of clay round a low arch, standing out of the dome; the dark inside, the embers seen at its back)
        zf = d / 2 - 0.03; ys = pb + 0.028; arco = [(-am, ys)] + [(-am * math.cos(math.pi * k / 8), ys + (ah - 0.03) * math.sin(math.pi * k / 8) ** 0.8) for k in range(1, 8)] + [(am, ys)]; zb = zf - 0.075; zl = lambda y: zf - 0.032 - 0.12 * (y - ys)
        tubo(M, 'reboco', [(x * 1.06, y, zl(y)) for x, y in arco], 0.032, seg=8 if M.lod == 0 else 5, chao=None)
        lamina(M, 'reboco', lambda u, v: (lambda p: (p[0] * 1.10, p[1] + 0.02 * (p[1] > ys), zl(p[1]) - 0.15 * v))(arco[min(8, int(round(u * 8)))]), 8, 1)
        lamina(M, 'barro', lambda u, v: ((2 * u - 1) * am * 1.05, ys - 0.012, zf - 0.004 - 0.12 * v), 3, 1)
        lamina(M, 'reboco', lambda u, v: ((2 * u - 1) * am, ys - 0.01 + v * (ah - 0.02) * max(0.0, 1 - (2 * u - 1) ** 2) ** 0.4, zb), 6, 2)
        lamina(M, 'brasa', lambda u, v: ((2 * u - 1) * am * 0.8, ys - 0.008 + 0.062 * v * math.sin(math.pi * u) ** 0.6, zb + 0.03 * (1 - v) + 0.002), 6, 2)
        fuma(M, 0, ys + 0.10, zb - 0.02, 0.185, 0.985); fuma(M, 0, ys + ah * 0.9, zf - 0.06, 0.22, 0.80, 1.7); fuma(M, 0, H, cz, 0.15, 0.6)
        if M.lod == 0: M.at(R * 0.60, 0, R * 0.76, ry=-0.66, rx=-0.22); bloco_mole(M, 'barro', (-0.13, 0.0, 0), (0.13, 0.27, 0.036), r=0.03, n=(1, 1, 1), amp=0.003, seed=44, faces='xXYzZ'); M.pop()
        M.anchor('fogo', 0, ys + 0.05, zb + 0.02, 0.22, 0.1); M.anchor('tampo', -R * 0.2, H * 0.94, cz - R * 0.2, 0.2, 0.2)
    return {'colmeia-baixa': colmeia_baixa}[style]

# ------------------------------ a lareira baixa: the kerbed hearth ------------------------------
def lareira_baixa(style):
    def cercadura(M, w, d, h, paus=4):
        # (the oldest shape of all: a square of ground with a kerb of clay round it, its corners round, higher at the back than where one kneels)
        r = 0.046; x, z = w / 2 - r - 0.004, d / 2 - r - 0.004; c = 0.085; pts = []
        for cx, cz, a in ((x - c, z - c, 0), (-x + c, z - c, 1), (-x + c, -z + c, 2), (x - c, -z + c, 3)):
            for k in range(4 if M.lod == 0 else 2): t = (a + k / (3 if M.lod == 0 else 1)) * math.pi / 2; pts.append((cx + c * math.cos(t), 0.0, cz + c * math.sin(t)))
        ondas = onda(61, 0.012, 0.4); alt = [h * (0.50 + 0.44 * (0.5 - p[2] / (2 * z))) + ondas(*p) for p in pts]; P = M.p('reboco'); sec = [(1.0, 0.0), (1.02, 0.45), (0.8, 0.85), (0.1, 1.0), (-0.7, 0.86), (-0.95, 0.5), (-1.0, 0.0)]; rows = []; n = len(pts)
        for i, (p, H) in enumerate(zip(pts, alt)):
            a, b = pts[(i - 1) % n], pts[(i + 1) % n]; tx, tz = b[0] - a[0], b[2] - a[2]; L = math.hypot(tx, tz) or 1; nx, nz = tz / L, -tx / L
            if nx * p[0] + nz * p[2] < 0: nx, nz = -nx, -nz
            rows.append([P.v(M.tp((p[0] + nx * r * o, H * y, p[2] + nz * r * o)), M.tn((nx * o, 0.25 + max(0, y - 0.6) * 3, nz * o)), (i * 0.1, y * H + o * 0.05)) for o, y in sec])
        for i in range(n):
            for j in range(len(sec) - 1): P.quad(rows[i][j], rows[(i + 1) % n][j], rows[(i + 1) % n][j + 1], rows[i][j + 1])
        cinza(M, -x + r * 0.7, x - r * 0.7, -z + r * 0.7, z - r * 0.7, 0.0, seed=37, h=0.06, brasa=0.55, n=7); estrela(M, 0, 0, 0.03, min(x, z) * 1.02, 0.018, n=paus, seed=41, a0=0.7, sobe=0.035)
        fuma(M, 0, 0.05, 0, max(w, d) * 0.54, 0.9); M.anchor('fogo', 0, 0.075, 0, 0.3, 0.24); M.anchor('pote', x * 0.55, 0.05, z * 0.35, 0.16, 0.16); M.anchor('tampo', 0, h * 0.8, -z * 0.6, 0.2, 0.16)
    return {'cercadura': cercadura}[style]

# ------------------------------ o fogo de canto: the same fires, in half a metre of a wall ------------------------------
def fogo_canto(style):
    def tijolos(M, w, d, h):
        # (the Roman's in the room of an insula: four floor tiles, a roof tile stood against the wall to take the heat, bricks on edge for the pot)
        x0, x1, z0, z1 = -w / 2 + 0.01, w / 2 - 0.01, -d / 2 + 0.006, d / 2 - 0.01
        for i in range(2):
            for j in range(2): pedra(M, 'barro', (x0 + (x1 - x0) * i / 2 + 0.003, 0, z0 + (z1 - z0) * j / 2 + 0.003), (x0 + (x1 - x0) * (i + 1) / 2 - 0.003, 0.04 + 0.004 * ((i + j) % 2), z0 + (z1 - z0) * (j + 1) / 2 - 0.003), seed=80 + i * 2 + j, jit=0.004, ch=0.007)
        M.at(-0.01, 0.04, z0 + 0.012, rx=-0.07); pedra(M, 'barro', (-0.2, 0, 0), (0.19, h - 0.055, 0.03), seed=86, jit=0.005, ch=0.008)
        for s in (-1, 1): tubo(M, 'barro', [(s * 0.185, 0.0, 0.038), (s * 0.185, h - 0.06, 0.038)], 0.014, seg=5, chao=None)
        M.pop()
        for k, (a, b) in enumerate(((-0.17, -0.10), (0.11, 0.18))): M.at((a + b) / 2, 0.042, 0.03, ry=0.09 * (1 if k else -1.4)); pedra(M, 'barro', (-0.034, 0, -0.11), (0.034, 0.105, 0.11), seed=88 + k, jit=0.005, ch=0.01); M.pop()
        cinza(M, -0.1, 0.11, -0.12, 0.15, 0.042, seed=43, h=0.03, brasa=0.7, n=5); estrela(M, 0.0, 0.06, 0.05, 0.17, 0.015, n=3, seed=45, a0=0.9, abre=1.4, sobe=0.03)
        fuma(M, 0, 0.12, z0, 0.27, 0.78, 1.5); M.anchor('fogo', 0, 0.075, 0.0, 0.18, 0.2); M.anchor('pote', 0, 0.15, 0.03, 0.2, 0.2)
    def redondo(M, w, d, h): lareira_redonda('hestia')(M, w, d, h * 0.80, paus=3)
    def barro(M, w, d, h): fogareiro('ferradura')(M, w, d, h * 1.18)
    def pedrinhas(M, w, d, h):
        # (the Aztec's: the same three stones, smaller, half a griddle that broke and still serves)
        k = min(w, d) / 0.70; M.at(s=(k, 1.0, k)); tres_pedras('tenamaxtle')(M, 0.70, 0.70, h); M.pop()
        for a in M.anc: a['w'] = round(a['w'] * k, 3); a['d'] = round(a['d'] * k, 3)
    def lajes(M, w, d, h):
        # (the northerner's: a slab on edge against the boards of the wall, field stones round, one log and the embers)
        x0, x1, z0, z1 = -w / 2 + 0.01, w / 2 - 0.01, -d / 2 + 0.006, d / 2 - 0.01
        bloco_mole(M, 'pedra', (x0 + 0.03, 0, z0), (x1 - 0.02, h, z0 + 0.075), r=0.03, n=(3, 2, 1), amp=0.008, seed=91, faces='xXYZ')
        P = [(x0 + 0.075, 0.03), (x0 + 0.08, 0.17), (-0.09, z1 - 0.075), (0.075, z1 - 0.07), (x1 - 0.08, 0.15), (x1 - 0.075, 0.0), (x1 - 0.085, -0.13), (x0 + 0.085, -0.12)]
        for k, (x, z) in enumerate(P): q = k * 7 % 5; seixo(M, 'pedra', (x, 0.045 + 0.007 * q, z), (0.08 - 0.004 * q, 0.058 + 0.008 * q, 0.07), seed=95 + k, seg=8, nv=4, bruto=0.16, quebrada=q % 2 == 0)
        cinza(M, x0 + 0.11, x1 - 0.11, z0 + 0.07, z1 - 0.11, 0.0, seed=47, h=0.055, brasa=0.68, n=6); tora(M, 'madeira2', (-0.14, 0.09, -0.04), (0.13, 0.1, 0.0), 0.034, seg=7, seed=48, cerne='madeira'); tora(M, 'madeira2', (0.02, 0.09, 0.12), (-0.05, 0.13, -0.05), 0.024, seg=6, seed=49, cerne='madeira')
        fuma(M, 0, 0.14, z0 + 0.05, 0.27, 0.72, 1.4); fuma(M, 0, 0.05, 0.02, 0.24, 0.5); M.anchor('fogo', 0, 0.09, 0.0, 0.2, 0.2); M.anchor('pote', 0.13, 0.1, 0.14, 0.14, 0.14)
    def caiado(M, w, d, h): lareira_baixa('cercadura')(M, w, d, h * 0.86, paus=3)
    return {'tijolos': tijolos, 'redondo': redondo, 'barro': barro, 'pedrinhas': pedrinhas, 'lajes': lajes, 'caiado': caiado}[style]
