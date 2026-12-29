# moveis_lar: the fires of the houses, each people's own (the interiors 3, the wave B, the front B5 — D-1542): the masonry stove of the Roman with
# the wood in its arch, the brazier of clay, the round hearth of the Greek in the middle of the floor, the three stones and the griddle of the Aztec,
# the long fire of the North between field stones, the low oven and the kerbed hearth of the first cities, and the little fire against a wall of whoever
# has no room for more. They are open and low: the flame is seen from the door. Nothing stands on them — no pot, no bread, no cup: what a household
# cooks in is the decoration's, by what it has (rule 980) —, and no iron is in them: a poor hearth holds its pot on horns of clay or on stones.
# Each says where its fire is (the anchor «fogo»: the middle of the embers, their width and depth), where a pot may stand (tampo, pote), and has
# blackened where it burns (fuma). The frame, the parts and the rules: moveis_pecas.py; the hand: moveis_mao.py.
import math, random
from mathutils import Vector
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
        # (a bench of rubble and lime laid on by hand, waist high: one skin over its front and round its corners, a little of a belly to it, thick where it turns into the arch that is off the middle, where the wood waits;
        # over the arch a ring of bricks on edge, side by side, half drowned in the lime; its top of slabs of dark clay, their edge seen from the room; the fire on the left of it, open, in a low lip of tiles, three
        # horns of clay to hold the pot; the right side free. No hood: the smoke goes up the wall. Made of a box with seven bricks stuck on it, a gap between every slab, it was a toy of a stove: L-2959n)
        x1, z0, z1 = w / 2 - 0.022, -d / 2 + 0.004, d / 2 - 0.034; yt = 0.772; ax = 0.12; r = 0.225; yi = 0.235; R = 0.085; fr = x1 - R; q = R * math.pi / 2; S = fr + q; perto = M.lod == 0
        o = onda(61, 0.0075, 0.55); g = onda(62, 0.0035, 1.6)
        def chao(s):  # (the plan of its front: straight, then round a corner, then back along the side)
            a = abs(s); k = 1 if s >= 0 else -1
            if a <= fr: return s, z1, 0.0, 1.0
            a -= fr
            if a <= q: t = a / R; return k * (fr + R * math.sin(t)), z1 - R + R * math.cos(t), k * math.sin(t), math.cos(t)
            return k * x1, z1 - R - (a - q), float(k), 0.0
        def boca(s, y):  # (how far from the lip of the arch, outside it)
            return max(0.0, abs(s - ax) - r) if y < yi else max(0.0, math.hypot(s - ax, y - yi) - r)
        def F(s, y):
            x, z, nx, nz = chao(s); e = max(0.0, y - (yt - 0.045)); c = max(0.0, 0.040 - boca(s, y)) if abs(s) < fr else 0.0
            k = 0.013 * math.sin(math.pi * min(1.0, y / yt)) + 0.012 * max(0.0, 1 - y / 0.10) ** 2 + o(x, y, z) + g(x, y, z) - (0.045 - math.sqrt(max(0.0, 0.045 ** 2 - e * e))) * 0.35 - (0.040 - math.sqrt(max(0.0, 0.040 ** 2 - c * c))) * 0.8
            return Vector((x + nx * k, y, z + nz * k))
        P = M.p('reboco')
        def pele(L):  # (rows of (s, y): the skin over them, its light the surface's own)
            e = 0.004; ids = []
            for row in L:
                r_ = []
                for a, y in row: y_ = min(yt, max(0.0, y)); n = (F(a + e, y_) - F(a - e, y_)).cross(F(a, min(yt, y_ + e)) - F(a, max(0.0, y_ - e))); n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)); r_.append(P.v(M.tp(F(a, y_)), M.tn(n), (a, y_)))
                ids.append(r_)
            for u in range(len(ids) - 1):
                for v in range(len(ids[0]) - 1): P.quad(ids[u][v], ids[u][v + 1], ids[u + 1][v + 1], ids[u + 1][v])
        # (from the lip of the arch out to the edge of the front: foot, jamb, ring, jamb, foot)
        nj, na, nv = (3, 12, 3) if perto else (1, 6, 1); A = []; B = []
        for k in range(nj): t = k / nj; A.append((ax - r, yi * t)); B.append((-fr, yt * t))
        for k in range(na + 1): t = k / na; a = math.pi * (1 - t); A.append((ax + math.cos(a) * r, yi + math.sin(a) * r)); B.append((-fr + 2 * fr * t, yt))
        for k in range(nj - 1, -1, -1): t = k / nj; A.append((ax + r, yi * t)); B.append((fr, yt * t))
        pele([[(a[0] + (b[0] - a[0]) * (v / nv) ** 1.5, a[1] + (b[1] - a[1]) * (v / nv) ** 1.5) for a, b in zip(A, B)] for v in range(nv + 1)][::-1])
        nc, ny = (3, nj) if perto else (2, nj)
        for k in (-1, 1):
            C = [fr + q * t / nc for t in range(nc + 1)] + [S + (z1 - R - z0) * t for t in ((0.5, 1.0) if perto else (1.0,))]; C = [k * a for a in C]; C = C if k > 0 else C[::-1]; pele([[(a, yt * v / ny) for a in C] for v in range(ny + 1)])
        # (inside the arch: its vault and its back, black; and a lid under the slabs, so that no light comes between them)
        def dentro(u, v): m = u * (len(A) - 1); k = min(len(A) - 2, int(m)); f = m - k; a = [A[k][c] + (A[k + 1][c] - A[k][c]) * f for c in (0, 1)]; p0 = F(a[0], a[1]); return (p0.x, p0.y, p0.z + (z0 + 0.09 - p0.z) * v)
        G = [[Vector(dentro(u / (len(A) - 1), v / 2)) for u in range(len(A))] for v in range(3)]; ids = [[P.v(M.tp(p), M.tn(Vector((ax - p.x, max(0.0, yi - p.y) if p.y > yi else 0.0, 0.0001)).normalized() if p.y <= yi else Vector((ax - p.x, yi - p.y, 0)).normalized()), (u * 0.06, v * 0.2)) for u, p in enumerate(row)] for v, row in enumerate(G)]
        for v in range(2):
            for u in range(len(A) - 1): P.quad(ids[v][u], ids[v][u + 1], ids[v + 1][u + 1], ids[v + 1][u])
        caixa(M, 'reboco', (ax - r - 0.03, 0, z0 + 0.06), (ax + r + 0.03, yi + r + 0.03, z0 + 0.092), ch=0.0); caixa(M, 'reboco', (-x1 + 0.07, yt - 0.05, z0), (x1 - 0.07, yt + 0.006, z1 - 0.06), ch=0.0)
        # (the ring: twelve bricks on edge, no two as long, their faces proud of the lime by less than a finger, their sides gone into it)
        nb = 12 if perto else 6
        for k in range(nb):
            a0, a1 = math.pi * (1 - (k + 0.012) / nb), math.pi * (1 - (k + 0.988) / nb); L = 0.084 + 0.012 * ((k * 5) % 4) / 3; b = 0.010 + 0.004 * ((k * 3) % 3) / 2; gi = 0.012 * (((k * 7) % 5) / 4 - 0.5)
            def tijolo(u, v, a0=a0, a1=a1, L=L, b=b, gi=gi):
                a = a0 + (a1 - a0) * u + gi * (v - 0.5); rr = r - 0.004 + (L + 0.004) * v; x, y = ax + math.cos(a) * rr, yi + math.sin(a) * rr; p = F(x, min(yt, y)); f = (1 - abs(2 * u - 1) ** 6) * (1 - abs(2 * v - 1) ** 5); return (p.x, p.y, max(p.z, z1 - 0.012 if v < 0.3 else -9) - 0.006 + (b + 0.006) * f)
            lamina(M, 'barro', tijolo, 2, 3, uvs=(0.06, L))
        # (the wood: crooked branches with their bark on, as they were gathered, and two that were split)
        H = [(-0.150, 0.036, 0.034), (-0.070, 0.030, 0.029), (0.004, 0.037, 0.036), (0.086, 0.031, 0.030), (0.156, 0.034, 0.033), (-0.108, 0.094, 0.031), (-0.022, 0.100, 0.034), (0.060, 0.092, 0.028), (0.122, 0.088, 0.026)]
        for k, (x, y, rr) in enumerate(H if perto else H[::3]):
            zf = z1 - 0.012 - 0.055 * ((k * 3) % 4) / 3
            if k in (2, 6): tora(M, 'madeira2', (ax + x, y, z0 + 0.12), (ax + x + 0.010, y, zf), rr, seg=6, seed=70 + k, cerne='madeira')
            else: galho(M, 'madeira2', (ax + x, y, zf), (ax + x * 0.86 + 0.02 * ((k % 3) - 1), y + 0.012 * (k % 2), z0 + 0.12), rr * 0.86, seed=70 + k, n=4, torto=0.022, seg=5, ponta=0.72)
        # (the top: slabs of clay, no two as wide, standing out a finger, their edges knocked)
        E = (0.0, 0.17, 0.40, 0.59, 0.83, 1.0) if perto else (0.0, 1.0); xa, xb = -w / 2 + 0.008, w / 2 - 0.008
        for k in range(len(E) - 1): pedra(M, 'barro', (xa + (xb - xa) * E[k] + 0.0015, yt, z0), (xa + (xb - xa) * E[k + 1] - 0.0015, 0.81 - 0.003 * (k % 2), d / 2 - 0.006 - 0.007 * (k * 3 % 4) / 3), seed=30 + k, jit=0.0045, ch=0.009)
        # (the fire's place: a lip of tiles on edge on three sides, the ash, the embers)
        fx, fz = -w / 2 + 0.296, z0 + 0.27; q_ = 0.2
        for n_, (a, b, c, e) in enumerate(((fx - q_, fz - q_, fx + q_, fz - q_ + 0.035), (fx - q_, fz - q_ + 0.037, fx - q_ + 0.035, fz + q_), (fx + q_ - 0.035, fz - q_ + 0.037, fx + q_, fz + q_ - 0.012))): pedra(M, 'barro', (a, 0.808, b), (c, 0.868 + 0.006 * (n_ % 2), e), seed=40 + n_, jit=0.004, ch=0.008)
        cinza(M, fx - q_ + 0.03, fx + q_ - 0.03, fz - q_ + 0.03, fz + q_, 0.81, seed=5, h=0.028, n=5); mancha(M, 'barro', fx + 0.02, fz + 0.03, 0.27, 0.8125, 0.8, rz=0.22, seed=2)
        for x, z in ((fx - 0.115, fz + 0.08), (fx + 0.115, fz + 0.08), (fx, fz - 0.12)): chifre(M, 'barro', x, z, 0.815, 0.1, 0.02, (fx, fz))
        fuma(M, fx, 0.86, z0, 0.34, 0.72, 1.5); fuma(M, fx, 0.84, fz, 0.34, 0.55); fuma(M, fx + 0.05, 0.83, d / 2, 0.30, 0.55); fuma(M, 0.1, 0.84, 0.05, 0.62, 0.42); fuma(M, ax, 0.1, z0 + 0.1, 0.46, 0.78); fuma(M, ax, yi + r - 0.04, z1 - 0.03, 0.26, 0.30, 1.3)
        M.anchor('fogo', fx, 0.835, fz, 0.24, 0.24); M.anchor('tampo', w / 2 - 0.346, 0.812, 0.02, 0.5, 0.4); M.anchor('tampo', fx, 0.905, fz, 0.2, 0.2)
    return {'arco': arco}[style]

# ------------------------------ a lenha: the wood of a house, against a wall ------------------------------
def lenha(style):
    def racha(M, x, y, r, z0, z1, tipo, gira, seed):
        """one log of the axe laid along z, its cut end toward the room: round (0), a half (1) or a quarter (2) of its trunk — the bark on its round side, the pale wood where it was split"""
        rnd = random.Random(seed); m = ((7, 4, 3) if M.lod == 0 else (4, 2, 2))[tipo]; arco = (TAU, math.pi, math.pi / 2)[tipo]; rr = r * (1.0, 1.22, 1.62)[tipo]; k = m if tipo == 0 else m + 1
        L = [(rr * (1 + rnd.uniform(-0.09, 0.09)) * math.cos(arco * i / m), rr * (1 + rnd.uniform(-0.09, 0.09)) * math.sin(arco * i / m)) for i in range(k)] + ([(0.0, 0.0)] if tipo == 2 else [])
        cx, cy = sum(q[0] for q in L) / len(L), sum(q[1] for q in L) / len(L); c, s = math.cos(gira), math.sin(gira); L = [((a - cx) * c - (b - cy) * s, (a - cx) * s + (b - cy) * c) for a, b in L]; ox, oy = -(cx * c - cy * s), -(cx * s + cy * c); n = len(L); ent = 0.012 * rnd.uniform(-1, 1)
        for i in range(n):
            a, b = L[i], L[(i + 1) % n]; casca = tipo == 0 or i < m; P = M.p('madeira2' if casca else 'madeira'); ex, ey = b[0] - a[0], b[1] - a[1]; e = math.hypot(ex, ey) or 1.0; chata = Vector((ey / e, -ex / e, 0)); nn = [Vector((q[0] - ox, q[1] - oy, 0)).normalized() if casca else chata for q in (a, b)]
            I = [P.v(M.tp(Vector((x + q[0] + (0 if z == z1 else ent), max(0.0, y + q[1]), z))), M.tn(v), (t, z)) for q, v, z, t in ((a, nn[0], z1, 0.0), (b, nn[1], z1, e), (b, nn[1], z0, e), (a, nn[0], z0, 0.0))]; P.tri(I[0], I[3], I[2]); P.tri(I[0], I[2], I[1])
        P = M.p('madeira'); f = M.tn(Vector((0, 0, 1))); o = P.v(M.tp(Vector((x, max(0.0, y), z1))), f, (0, 0)); I = [P.v(M.tp(Vector((x + q[0], max(0.0, y + q[1]), z1))), f, q) for q in L]
        for i in range(n): P.tri(o, I[i], I[(i + 1) % n])
    def pilha(M, w, d, h):
        # (split wood laid its ends to the room, tight, between two stakes and the wall; the last row begun: somebody took from it this morning)
        x0, x1 = -w / 2 + 0.045, w / 2 - 0.045; r = 0.058 if M.lod == 0 else 0.088; rnd = random.Random(641); y, j = r * 0.96, 0
        while y + r * 1.25 < h - 0.06:
            x = x0 + r * (0.9 if j % 2 == 0 else 1.25); fim = x1 if y + r * 2.9 < h - 0.06 else x0 + (x1 - x0) * 0.46
            while x + r * 0.9 < fim:
                rr = r * rnd.uniform(0.86, 1.14); racha(M, x, y + rnd.uniform(-0.10, 0.10) * r, min(rr, (x - x0) / 0.92, (x1 - x) / 0.92), -d / 2 + 0.015, d / 2 - 0.02 - rnd.uniform(0, 0.055), rnd.choice((0, 1, 1, 2, 2, 2)), rnd.uniform(0, TAU), 700 + int(x * 911) + j * 31); x += rr * 1.72
            y += r * 1.58; j += 1
        for s in (-1, 1): galho(M, 'madeira2', (s * (w / 2 - 0.022), 0, d / 2 - 0.10), (s * (w / 2 - 0.026), h, d / 2 - 0.12), 0.019, seed=690 + s, n=4, torto=0.010, seg=5)
    return {'pilha': pilha}[style]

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
            # (no two of a size: one lies flat and two thirds in the ground, one is broad, one stands; as many eggs on end they were a toy's — L-2959o)
            q = (k * 7 + 3) % 5; larg, alto, fora = ((1.16, 0.27, 0.30), (0.88, 0.36, 0.52), (1.10, 0.43, 0.42), (0.86, 0.55, 0.62), (1.04, 0.47, 0.50))[q]; alto *= h; rx, rz = m * larg, t * (1.06 - 0.07 * (q % 3)); a = 0.010 * ((k * 5) % 3 - 1); x, z = (x, z + a) if deitada else (x + a, z)
            if deitada: rx, rz = rz, rx
            rx, rz = min(rx, w / 2 - 0.004 - abs(x)), min(rz, d / 2 - 0.004 - abs(z))
            seixo(M, 'pedra', (x, alto * fora, z), (rx, alto, rz), seed=70 + k, seg=13, nv=7, bruto=0.24, quebrada=False); k += 1
        cinza(M, x0 + 1.6 * t, x1 - 1.6 * t, z0 + 1.6 * t, z1 - 1.6 * t, 0.0, seed=27, h=0.075, brasa=0.62, n=8)
        if w >= d:
            a = 0.30 * w; tora(M, 'madeira2', (-a, 0.115, z0 + 0.17), (a * 0.92, 0.12, z0 + 0.185), 0.045, seg=8, seed=33, cerne='madeira'); tora(M, 'madeira2', (-a * 0.8, 0.105, 0.09), (a * 0.35, 0.155, -0.03), 0.034, seg=7, seed=34, cerne='madeira'); tora(M, 'madeira2', (a * 0.95, 0.10, 0.10), (-a * 0.1, 0.16, 0.0), 0.03, seg=7, seed=35, cerne='madeira')
        fuma(M, 0, 0.06, 0, max(w, d) * 0.56, 0.62); L_ = max(w, d) - min(w, d)  # (black on the side of the fire, all along it)
        for u in (-0.5, 0.0, 0.5) if L_ > 0.2 else (0.0,): fuma(M, u * L_ if w >= d else 0, 0.10, 0 if w >= d else u * L_, min(w, d) * 0.66, 0.62)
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
        for k, (x, z) in enumerate(P): q = k * 7 % 5; seixo(M, 'pedra', (x, 0.045 + 0.007 * q, z), (0.08 - 0.004 * q, 0.058 + 0.008 * q, 0.07), seed=95 + k, seg=11, nv=6, bruto=0.16, quebrada=False)
        cinza(M, x0 + 0.11, x1 - 0.11, z0 + 0.07, z1 - 0.11, 0.0, seed=47, h=0.055, brasa=0.68, n=6); tora(M, 'madeira2', (-0.14, 0.09, -0.04), (0.13, 0.1, 0.0), 0.034, seg=7, seed=48, cerne='madeira'); tora(M, 'madeira2', (0.02, 0.09, 0.12), (-0.05, 0.13, -0.05), 0.024, seg=6, seed=49, cerne='madeira')
        fuma(M, 0, 0.14, z0 + 0.05, 0.27, 0.72, 1.4); fuma(M, 0, 0.05, 0.02, 0.24, 0.5); M.anchor('fogo', 0, 0.09, 0.0, 0.2, 0.2); M.anchor('pote', 0.13, 0.1, 0.14, 0.14, 0.14)
    def caiado(M, w, d, h): lareira_baixa('cercadura')(M, w, d, h * 0.86, paus=3)
    return {'tijolos': tijolos, 'redondo': redondo, 'barro': barro, 'pedrinhas': pedrinhas, 'lajes': lajes, 'caiado': caiado}[style]
