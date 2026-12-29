# deco_poder: the things of the seats of power (the interiors 3, wave A, the front A3 — D-1100 to D-1109): the treasury's coin in the
# form each people struck it, its ingots, its cloth, its feathers; the study's writings, each people's own; the standard of a beaten
# people on its pole; the cloak, the bundle and the blanket of who serves; a child's toy, a pot of flowers, the kitchen's board and its
# strings of onions. Who has them, how many and why is the world's: js/dentro-poder.js.
# A part whose colour is the world's (the coin's metal, a people's cloth, the stuff of a page) is painted by the game, its points only
# lighter or darker: 'moeda', 'metal', 'tinto', 'papel'; what is always of its own colours is 'x-cor', the colour in the points.
# No writing is anybody's: strokes and blocks. Nothing by chance: a seeded generator a thing.
import math, random
from mathutils import Matrix, Vector
import moveis_forma as F
from moveis_forma import torno, tubo, curva, arco_pts, lamina, ovo, almofada, caixa, cilindro, TAU
from deco_comida import cor, mix, mul, hsh, manchas

R = random.Random
GA = math.pi * (3 - math.sqrt(5))
def cinza(k): k = max(0.0, min(1.0, k)); return (255 * k, 255 * k, 255 * k)

def cabe(M, w, d, h):
    """a heap laid by its seed keeps to its rectangle: what leans out of it is pressed back in"""
    Q = [q for q in M.parts.values() if q.P]; k = [min(1.0, L / max(1e-6, max(f(p) for q in Q for p in q.P))) for L, f in ((w / 2 - .001, lambda p: abs(p[0])), (h - .001, lambda p: p[1]), (d / 2 - .001, lambda p: abs(p[2])))]
    for q in Q: q.P = [(p[0] * k[0], max(0.0, p[1] * k[1]), p[2] * k[2]) for p in q.P]

def prisma(M, part, pts, y0, y1, ch=0.0, base=True):
    """a flat plate of the outline pts [(x, z)], from y0 to y1, its upper edge eased by ch"""
    P = M.p(part); n = len(pts); cx = sum(p[0] for p in pts) / n; cz = sum(p[1] for p in pts) / n
    ch = 0.0 if M.lod else ch
    def enc(p, k): dx, dz = p[0] - cx, p[1] - cz; l = math.hypot(dx, dz) or 1; return (p[0] - dx / l * k, p[1] - dz / l * k)
    def V(x, y, z, nn, u, v): return P.v(M.tp((x, y, z)), M.tn(nn), (u, v))
    top = [enc(p, ch) for p in pts]; c = V(cx, y1, cz, (0, 1, 0), cx, cz); ring = [V(x, y1, z, (0, 1, 0), x, z) for x, z in top]
    for i in range(n): P.tri(c, ring[i], ring[(i + 1) % n])
    if base: c2 = V(cx, y0, cz, (0, -1, 0), cx, cz); r2 = [V(x, y0, z, (0, -1, 0), x, z) for x, z in pts]; [P.tri(c2, r2[i], r2[(i + 1) % n]) for i in range(n)]
    u = 0.0
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]; ex, ez = b[0] - a[0], b[1] - a[1]; l = math.hypot(ex, ez) or 1; nx, nz = ez / l, -ex / l
        if nx * ((a[0] + b[0]) / 2 - cx) + nz * ((a[1] + b[1]) / 2 - cz) < 0: nx, nz = -nx, -nz
        ym = y1 - ch; q = [V(a[0], y0, a[1], (nx, 0, nz), u, 0), V(b[0], y0, b[1], (nx, 0, nz), u + l, 0), V(b[0], ym, b[1], (nx, 0, nz), u + l, ym - y0), V(a[0], ym, a[1], (nx, 0, nz), u, ym - y0)]; P.quad(*q)
        if ch > 0:
            A, B = top[i], top[(i + 1) % n]; m = (nx, 1, nz); P.quad(V(a[0], ym, a[1], m, u, 0), V(b[0], ym, b[1], m, u + l, 0), V(B[0], y1, B[1], m, u + l, ch), V(A[0], y1, A[1], m, u, ch))
        u += l

# ------------------------------ the coin ------------------------------
def monte(forma, tam):
    """a heap of a people's coin, at three sizes: the mound under it, and as many coins over it as the eye counts"""
    N = {'p': 0, 'm': 1, 'g': 2}[tam]
    def f(M, w, d, h):
        rnd = R(f'{forma}{tam}'); a, b = w / 2 - 0.016, d / 2 - 0.016; H = h - 0.014
        domo(M, a * 0.93, b * 0.93, H * 0.93)
        n = {'disco': (22, 27, 60), 'anel': (8, 8, 17), 'barra': (30, 46, 92), 'fio': (4, 4, 8), 'grao': (17, 22, 48)}[forma][N]
        if M.lod: n = max(5, n // 3)
        for i in range(n):
            t = (i + 0.5) / n; r = math.sqrt(1 - t) if forma not in ('fio', 'anel') else math.sqrt(1 - t * 0.98) * 0.94; g = i * GA + rnd.uniform(-.2, .2); x, z = math.cos(g) * r, math.sin(g) * r
            y = H * 0.95 * (1 - r ** 2.2) * (0.98) ; sl = min(1.0, 2.2 * r ** 1.2 * H / ((a + b) / 2)); k = cinza(rnd.uniform(0.72, 1.0))
            fora = i < n * 0.12 and forma not in ('anel', 'fio')
            q = (Matrix.Translation((x * a, max(y, 0.001) + 0.003, z * b)) @ Matrix.Rotation(-g, 4, 'Y') @ Matrix.Rotation(-math.atan(sl) * (0 if fora else rnd.uniform(0.6, 1.0)) , 4, 'Z') @ Matrix.Rotation(0 if fora else rnd.uniform(-.25, .25), 4, 'X') @ Matrix.Rotation(rnd.uniform(0, TAU), 4, 'Y'))
            M.push(q)
            with cor(k): PECA[forma](M, rnd)
            M.pop()
        cabe(M, w, d, h)
    return f

def domo(M, a, b, h, seg=15, nr=4):
    """what lies between the coins one sees: more of them, each a flat face of its own tilt and shade"""
    if M.lod: seg, nr = 9, 2
    P = M.p('moeda'); rnd = R(f'domo{a:.3f}{h:.3f}'); ant = None
    def pt(k, i): r = k / nr; t = TAU * (i + .5 * (k % 2)) / seg; q = 1 + (.05 * math.sin(i * 2.7 + k) if 0 < k < nr else 0); return (math.cos(t) * r * a * q, max(0.0, h * (1 - r ** 2.2) * (1 + .05 * math.sin(i * 1.9 + k * 2.3) * (k < nr))), math.sin(t) * r * b * q)
    for k in range(nr):
        for i in range(seg):
            A, B, C, D = pt(k, i), pt(k, i + 1), pt(k + 1, i + 1), pt(k + 1, i); T = [(A, C, D)] if k == 0 else [(A, B, C), (A, C, D)] if (i + k) % 2 else [(A, B, D), (B, C, D)]
            for tri in T:
                m = [sum(q[j] for q in tri) / 3 for j in range(3)]; sl = 2.2 * h / a; n = (m[0] / a * sl + rnd.uniform(-.5, .5), 1.0, m[2] / b * sl + rnd.uniform(-.5, .5))
                with cor(cinza(rnd.uniform(.30, .62))): P.tri(*[P.v(M.tp(q), M.tn(n), (q[0], q[2])) for q in tri])

def p_disco(M, rnd):
    n = 6 if M.lod else 7; r = 0.0125 * rnd.uniform(0.92, 1.06); e = 0.0032; P = M.p('moeda'); C = [(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r) for i in range(n)]
    # (its face a fan of its own rim: two triangles less a coin than one with a middle, and a heap is coins)
    T = [P.v(M.tp((x, e, z)), M.tn((0, 1, 0)), (x, z)) for x, z in C]; [P.tri(T[0], T[i + 1], T[i]) for i in range(1, n - 1)]
    A = [P.v(M.tp((x, 0, z)), M.tn((x, 0, z)), (x, 0)) for x, z in C]; B = [P.v(M.tp((x, e, z)), M.tn((x, 0, z)), (x, e)) for x, z in C]; [P.quad(A[i], B[i], B[(i + 1) % n], A[(i + 1) % n]) for i in range(n)]
def p_anel(M, rnd):
    R0 = 0.021 * rnd.uniform(0.9, 1.08); n = 6 if M.lod else 9; tubo(M, 'moeda', [(math.cos(TAU * i / n) * R0, 0.004, math.sin(TAU * i / n) * R0) for i in range(n)], 0.0042, seg=8 if M.lod else 4, closed=True)
def p_barra(M, rnd):
    l = rnd.choice((0.022, 0.03, 0.042)); caixa(M, 'moeda', (-l / 2, -0.001, -0.0055), (l / 2, 0.007, 0.0055), ch=0.0, bottom=False)
def p_fio(M, rnd):
    R0 = 0.024 * rnd.uniform(0.9, 1.05); n = 12 if M.lod else 17; v = 1.6 if M.lod else 2.4
    tubo(M, 'moeda', [(math.cos(TAU * v * i / (n - 1)) * R0 * (1 - 0.06 * (i % 2)), 0.004 + 0.012 * i / (n - 1), math.sin(TAU * v * i / (n - 1)) * R0) for i in range(n)], 0.0032, seg=8 if M.lod else 4)
def p_grao(M, rnd):
    ovo(M, 'moeda', 0, 0.004, 0, 0.0125, 0.0058, 0.0074, seg=8 if M.lod else 6, nv=3)
PECA = {'disco': p_disco, 'anel': p_anel, 'barra': p_barra, 'fio': p_fio, 'grao': p_grao}

def saco_selado(M, w, d, h):
    """a bag of a hundred, tied and sealed"""
    s = 16 if not M.lod else 14; hb = h * 0.66; pf = [(0, w * 0.34), (hb * 0.12, w * 0.45), (hb * 0.4, w * 0.485), (hb * 0.7, w * 0.40), (hb * 0.92, w * 0.2), (hb, w * 0.115), (hb * 1.06, w * 0.105), (hb * 1.2, w * 0.2), (h * 0.97, w * 0.25)]
    torno(M, 'saco', pf, seg=s, oval=d / w, sharp=89, cap1=False); torno(M, 'saco', [(hb * 1.08, 0.004), (hb * 1.2, w * 0.15), (h * 0.965, w * 0.245)], seg=s, oval=d / w, sharp=89, cap0=False, cap1=False)
    with cor((118, 84, 46)): tubo(M, 'x-cor', [(math.cos(TAU * i / 9) * w * 0.115, hb * 1.03, math.sin(TAU * i / 9) * d * 0.115) for i in range(9)], 0.0045, seg=8 if M.lod else 5, closed=True); tubo(M, 'x-cor', curva([(0.004, hb * 1.02, d * 0.12), (0.012, hb * 0.86, d * 0.34), (0.008, hb * 0.62, d * 0.445)], 6), 0.003, seg=8 if M.lod else 4)
    with cor((142, 34, 26)): M.at(0.008, hb * 0.6, d * 0.45, rx=1.35); cilindro(M, 'x-cor', 0, -0.002, 0, 0.0155, 0.007, seg=9); M.pop()

# ------------------------------ the metals, the jewels, the goods of price ------------------------------
def _barra(M, x, y, z, l, b, e, ry=0.0, k=1.0):
    P = M.p('metal'); M.at(x, y, z, ry=ry); L, l2 = l / 2, l / 2 - e * 0.35; B, b2 = b / 2, b / 2 - e * 0.35
    lo = [(-L, 0, -B), (L, 0, -B), (L, 0, B), (-L, 0, B)]; hi = [(-l2, e, -b2), (l2, e, -b2), (l2, e, b2), (-l2, e, b2)]
    with cor(cinza(k)):
        P.quad(*[P.v(M.tp(p), M.tn((0, 1, 0)), (p[0], p[2])) for p in hi])
        for i in range(4):
            j = (i + 1) % 4; a, b0, c, d0 = lo[i], lo[j], hi[j], hi[i]; n = [(0, .35, -1), (1, .35, 0), (0, .35, 1), (-1, .35, 0)][i]; P.quad(*[P.v(M.tp(p), M.tn(n), (p[0] + p[2], p[1])) for p in (a, b0, c, d0)])
        if not M.lod: # (the hollow the metal leaves as it cools)
            with cor(cinza(k * 0.86)): P.quad(*[P.v(M.tp((sx * l2 * 0.72, e + 0.0006, sz * b2 * 0.5)), M.tn((sx * -.3, 1, sz * -.3)), (sx * l2, sz * b2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    M.pop()
def lingote(M, w, d, h): _barra(M, 0, 0, 0, w * 0.96, d * 0.92, h * 0.96)
def lingotes(M, w, d, h):
    r = R(6); e = h / 3.05; b = d / 3.1
    for j, n in enumerate((3, 2, 1)):
        for i in range(n): _barra(M, r.uniform(-.006, .006), j * e, (i - (n - 1) / 2) * b * 1.02, w * 0.9, b * 0.94, e, ry=r.uniform(-.03, .03), k=r.uniform(.86, 1))
def lingote_boi(M, w, d, h):
    """the copper as the traders carried it: a flat hide with four handles"""
    W, D = w / 2, d / 2; q = [(1, 1), (.62, .74), (0, .66), (-.62, .74), (-1, 1), (-.8, .5), (-.74, 0), (-.8, -.5), (-1, -1), (-.62, -.74), (0, -.66), (.62, -.74), (1, -1), (.8, -.5), (.74, 0), (.8, .5)]
    with cor(lambda p: cinza(0.74 + 0.26 * manchas(p, 26))): prisma(M, 'metal', [(x * W * 0.98, z * D * 0.98) for x, z in q], 0, h * 0.95, ch=0.009)
def cofrinho(M, w, d, h):
    """the little casket of the jewels: wood bound with metal, its lid rounded"""
    a, b, k = w / 2 - .004, d / 2 - .004, h * 0.55; caixa(M, 'madeira', (-a, 0.008, -b), (a, k, b), ch=0.004)
    lamina(M, 'madeira', lambda u, v: (-a + 2 * a * u, k + 0.002 + math.sin(math.pi * v) * (h * 0.34), b * math.cos(math.pi * v)), 2, 8, uvs=(w, d)); tp = lambda sx: [P.v(M.tp((sx * a, k + 0.002 + math.sin(math.pi * i / 8) * h * 0.34, -b * math.cos(math.pi * i / 8))), M.tn((sx, 0, 0)), (i / 8 * d, 0)) for i in range(9)]
    P = M.p('madeira')
    for sx in (-1, 1): r = tp(sx); [P.tri(r[0], r[i], r[i + 1]) for i in range(1, 8)]
    for x in (-a * 0.62, a * 0.62):
        lamina(M, 'metal', lambda u, v: (x - .009 + .018 * u, k + 0.005 + math.sin(math.pi * v) * h * 0.35, (b + .003) * math.cos(math.pi * v)), 1, 8, uvs=(.02, d)); caixa(M, 'metal', (x - .009, .006, b), (x + .009, k, b + .003), ch=0)
    caixa(M, 'metal', (-.016, k - .03, b), (.016, k + .014, b + .005), ch=.002)
    for sx in (-1, 1):
        for sz in (-1, 1): ovo(M, 'metal', sx * (a - .012), .007, sz * (b - .012), .009, .007, seg=6, nv=3)
def tigela_contas(M, w, d, h):
    r = w / 2 - .003; torno(M, 'madeira', [(0, r * .42), (.006, r * .46), (h * .4, r * .84), (h * .7, r * .98), (h * .72, r * .9), (h * .46, r * .74)], seg=14, cap1=False)
    n = 34 if not M.lod else 12; rnd = R(9)
    with cor(cinza(.6)): torno(M, 'tinto', [(h * .5, r * .8), (h * .6, r * .5), (h * .66, 0)], seg=10, sharp=89, cap0=False, cap1=False)
    for i in range(n):
        q = math.sqrt((i + .5) / n) * .8; g = i * GA
        with cor(cinza(rnd.uniform(.82, 1))): ovo(M, 'tinto', math.cos(g) * r * q, h * (.74 - .2 * q * q), math.sin(g) * r * q, .0105 if not M.lod else .016, .0105, seg=6 if not M.lod else 8, nv=3)
def presas(M, w, d, h):
    for s, y in ((1, 0), (-1, .038)):
        n = 9; pts = [(s * (-.5 + i / (n - 1)) * (w - .07), y + .034 + .012 * i / (n - 1), (.5 - 4 * (i / (n - 1) - .5) ** 2) * d * .62 * s) for i in range(n)]; rs = [.032 * (1 - .82 * (i / (n - 1)) ** 1.4) for i in range(n)]
        with cor(lambda p: mix((236, 224, 194), (196, 164, 112), .7 * manchas(p, 18))): tubo(M, 'x-cor', curva(pts, n), .03, seg=9, rs=rs)
def _rolo(M, part, r, l, y, z, x=0.0, seg=10):
    M.push(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')); torno(M, part, [(-l / 2, r), (l / 2, r)], seg=seg, cap0=False, cap1=False); M.pop()
    P = M.p(part)
    for s in (-1, 1): # (the end: the turns of the roll)
        for a, b, k in ((r, r * .66, .72), (r * .66, r * .34, .95), (r * .34, 0.0, .5)):
            n = seg if not M.lod else 6
            with cor(cinza(k)):
                A = [P.v(M.tp((x + s * l / 2, y + math.sin(TAU * i / n) * a, z + math.cos(TAU * i / n) * a)), M.tn((s, 0, 0)), (i / n, a)) for i in range(n)]
                if b: B = [P.v(M.tp((x + s * (l / 2 - .002), y + math.sin(TAU * i / n) * b, z + math.cos(TAU * i / n) * b)), M.tn((s, 0, 0)), (i / n, b)) for i in range(n)]; [P.quad(A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]) for i in range(n)]
                else: c = P.v(M.tp((x + s * (l / 2 - .004), y, z)), M.tn((s, 0, 0)), (0, 0)); [P.tri(c, A[i], A[(i + 1) % n]) for i in range(n)]
def rolo_pano(M, w, d, h):
    r = d / 2 * .86; _rolo(M, 'tinto', r, w * .96, r, -d * .05, seg=16)
    with cor(cinza(.9)): lamina(M, 'tinto', lambda u, v: (w * .47 - w * .94 * u, max(.002, r * (1 - math.sin(v * 1.57) * .99)) , -d * .05 + r * 1.01 + (d * .5 - r * .95 - .004) * v * v), 1, 5, uvs=(w, r))
    with cor(cinza(.5)):
        for x in (-w * .26, w * .26): tubo(M, 'tinto', [(x, r + math.sin(TAU * i / 10) * (r + .002), -d * .05 + math.cos(TAU * i / 10) * (r + .002)) for i in range(10)], .003, seg=8 if M.lod else 4, closed=True)
def _dobras(M, part, w, d, y0, ys, ks, rnd=None, e=.22):
    rnd = rnd or R(3); y = y0
    for h, k in zip(ys, ks):
        a = w / 2 * rnd.uniform(.93, 1) - .002; b = d / 2 * rnd.uniform(.93, 1) - .002
        with cor(k): almofada(M, part, (-a, y, -b), (a, y + h, b), e=e, nu=16, nv=4)
        y += h * .92
def tecidos(M, w, d, h):
    e = h / 5.0; _dobras(M, 'tinto', w, d, 0, [e * 1.1, e, e * 1.2, e * .9, e], [cinza(.9), (255, 226, 190), cinza(1), (210, 200, 214), cinza(.82)], R(4))
def pele_rolo(M, w, d, h):
    r = h / 2 * .93; M.push(Matrix.Translation((0, r, 0))); _rolo(M, 'tinto', r, w * .95, 0, 0, seg=14); M.pop()
    with cor(cinza(.4)):
        q = 6 if M.lod else 10
        for x in (-w * .24, w * .24): tubo(M, 'tinto', [(x, r + math.sin(TAU * i / q) * (r + .003), math.cos(TAU * i / q) * (r + .003)) for i in range(q)], .004, seg=8 if M.lod else 4, closed=True)
def plumas(M, w, d, h):
    CS = ((26, 120, 74), (18, 92, 108), (40, 146, 84), (168, 40, 34), (30, 104, 120)); n = 11
    for i in range(n):
        s = (i - (n - 1) / 2) / n; a = -w / 2 + .012; L = w * (.96 - .2 * abs(s) - .05 * (i % 2)); c = CS[i * 3 % 5]; y = .012 + .018 * (1 - abs(s) * 2) + .004 * (i % 3)
        with cor(lambda p, c=c: mix(c, (232, 220, 180), .55 if abs(((p[0] - a) * 60) % 1 - .5) < .06 else .18 * manchas(p, 60))):
            lamina(M, 'x-cor', lambda u, v: (a + L * v, y + .014 * math.sin(v * 2.6) - .010 * v + .004 * math.cos((u - .5) * 3), s * d * (.3 + .56 * v) + (u - .5) * .042 * math.sin(min(1, v * 1.5 + .12) * 2.75)), 2, 7, both=True)
    with cor((128, 92, 52)): tubo(M, 'x-cor', [(a + .04, .024 + math.sin(TAU * i / 9) * .019, math.cos(TAU * i / 9) * .026) for i in range(9)], .004, seg=8 if M.lod else 4, closed=True)
def pote_selado(M, w, d, h):
    r = w / 2 - .003; H = h * .84; torno(M, 'barro', [(0, r * .5), (H * .1, r * .6), (H * .36, r * .97), (H * .62, r * .98), (H * .86, r * .62), (H * .95, r * .56), (H, r * .62)], seg=16, cap1=False)
    q = 12 if M.lod else 18; P = M.p('tinto'); an = [(.40, h * .985), (.66, h * .965), (.70, H * .965), (.82, H * .90)]; ant = None; C = P.v(M.tp((0, h * .99, 0)), M.tn((0, 1, 0)), (0, 0))
    for k, (rr, y) in enumerate(an):
        ring = []
        for i in range(q):
            t = TAU * i / q; f = (1 + .10 * math.cos(t * q / 3)) if k == 3 else 1; ring.append(P.v(M.tp((math.cos(t) * r * rr * f, y - (.012 * math.cos(t * q / 3) if k == 3 else 0), math.sin(t) * r * rr * f)), M.tn((math.cos(t) * (.25, .7, 1, 1)[k], (1, .7, .25, .5)[k], math.sin(t) * (.25, .7, 1, 1)[k])), (math.cos(t) * rr * r, math.sin(t) * rr * r)))
        for i in range(q):
            m = (i + 1) % q
            if ant is None: P.tri(C, ring[m], ring[i])
            else: P.quad(ant[i], ant[m], ring[m], ring[i])
        ant = ring
    with cor(cinza(.45)): tubo(M, 'tinto', [(math.cos(TAU * i / 12) * r * .66, H * .965, math.sin(TAU * i / 12) * r * .66) for i in range(12)], .004, seg=8 if M.lod else 4, closed=True)

# ------------------------------ the writings ------------------------------
def _rolinho(M, x, y, z, r, l, fita, seg=9):
    M.at(x, y, z, ry=math.pi / 2); _rolo(M, 'papel', r, l, 0, 0, seg=seg); M.pop()
    if fita and not M.lod:
        with cor((190, 74, 60)): tubo(M, 'papel', [(x + math.cos(TAU * i / 8) * (r + .0012), y + math.sin(TAU * i / 8) * (r + .0012), z + l * .12) for i in range(8)], .0022, seg=4, closed=True)
def rolos(M, w, d, h):
    r = w / 6.5; rnd = R(2); e = r * 1.72
    for i, (x, y) in enumerate(((-2.06 * r, r), (0, r), (2.06 * r, r), (-1.02 * r, r + e), (1.04 * r, r + e))):
        k = rnd.uniform(.86, 1); l = d * rnd.uniform(.86, .95)
        with cor((255 * k, 250 * k, 238 * k)): _rolinho(M, x, y, (d * .97 - l) / 2 * (1 if i % 2 else -1), r * rnd.uniform(.9, 1), l, i in (1, 3))
def rolo_um(M, w, d, h):
    with cor((250, 246, 234)): _rolinho(M, 0, w / 2 * .93, 0, w / 2 * .93, d * .94, True, 11)
def _tracos(M, part, x0, x1, z0, z1, y, linhas, c, rnd, colunas=1, alt=.0028):
    """strokes in lines on a page: no writing of anybody's"""
    P = M.p(part); lw = (x1 - x0) / colunas
    with cor(c):
        for q in range(colunas):
            for j in range(linhas):
                z = z0 + (z1 - z0) * (j + .5) / linhas; a = x0 + lw * (q + .1); fim = x0 + lw * (q + (.9 if j < linhas - 1 else .55))
                while a < fim:
                    b = min(fim, a + rnd.uniform(.012, .034)); P.quad(*[P.v(M.tp((x, y, zz)), M.tn((0, 1, 0)), (x, zz)) for x, zz in ((a, z - alt / 2), (b, z - alt / 2), (b, z + alt / 2), (a, z + alt / 2))]); a = b + rnd.uniform(.005, .009)
                    if M.lod: a += .04
def rolo_aberto(M, w, d, h):
    r = h / 2 * .92; a = w / 2 - r - .002; lamina(M, 'papel', lambda u, v: (-a + 2 * a * u, .0025 + .006 * (2 * u - 1) ** 6, d * .46 - d * .92 * v), 10, 1, uvs=(w, d))
    for s in (-1, 1): M.at(s * a, r, 0, ry=math.pi / 2); _rolo(M, 'papel', r, d * .96, 0, 0); M.pop()
    _tracos(M, 'papel', -a * .92, a * .5, -d * .36, d * .36, .0042, 9, (74, 58, 44), R(12), 3)
def _taboa(M, x, y, z, w, d, e, ry=0.0, aberta=False, seed=0):
    """a leaf of a writing tablet: the frame of wood, the field of dark wax sunk in it"""
    M.at(x, y, z, ry=ry); b = .014; mad = lambda p: mix((156, 108, 62), (112, 72, 40), manchas(p, 30)); a, c = w / 2, d / 2
    with cor(mad): caixa(M, 'x-cor', (-a, 0, -c), (a, e, c), ch=.0015)
    if aberta:
        with cor((58, 34, 28)): P = M.p('x-cor'); P.quad(*[P.v(M.tp((sx * (a - b), e + .0006, sz * (c - b))), M.tn((0, 1, 0)), (sx, sz)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        _tracos(M, 'x-cor', -a + b * 1.4, a - b * 1.4, -c + b * 1.6, c - b * 1.6, e + .0012, 7, (196, 170, 130), R(seed), 1, .0022)
    M.pop()
def tabuletas(M, w, d, h):
    rnd = R(5); e = .0095; y = 0
    for i in range(4 if h < .09 else 5):
        x, z, ry = rnd.uniform(-.006, .006), rnd.uniform(-.006, .006), rnd.uniform(-.05, .05)
        for k in (0, 1): _taboa(M, x, y, z, w * .86, d * .86, e * .9, ry); y += e
        if not M.lod:
            M.at(x, y - e, z, ry=ry)
            with cor((104, 34, 28)): caixa(M, 'x-cor', (-.004, -e - .0015, -d * .43 - .0018), (.004, e + .0012, d * .43 + .0018), ch=0)
            M.pop()
        y += .001
def tabuleta_um(M, w, d, h):
    for k in (0, 1): _taboa(M, 0, k * .0098, 0, w * .97, d * .97, .0092)
def tabuleta_aberta(M, w, d, h):
    a = w / 4; _taboa(M, -a - .001, 0, 0, w / 2 - .006, d * .94, .009, .03, True, 21); _taboa(M, a + .001, 0, 0, w / 2 - .006, d * .94, .009, -.03, True, 22)
    with cor((104, 34, 28)):
        for z in (-d * .2, d * .2): tubo(M, 'x-cor', arco_pts((0, .008, z), .006, 0, math.pi, 5), .0014, seg=8 if M.lod else 4)
def _amate(M, x, y, z, w, d, n, e, ry, capa=(118, 70, 40)):
    """a book of the lake's: one long sheet folded to and fro between two boards"""
    M.at(x, y, z, ry=ry); a, b = w / 2, d / 2
    with cor(capa): caixa(M, 'x-cor', (-a, 0, -b), (a, .005, b), ch=.001)
    m = n if not M.lod else max(2, n // 3); t = (e - .010) / m
    for i in range(m):
        s = .003 * (1 if i % 2 else -1)
        with cor(mix((236, 220, 180), (196, 170, 122), .25 + .5 * (i % 2))): caixa(M, 'x-cor', (-a + .004 + s, .005 + t * i, -b + .003), (a - .004 + s, .005 + t * (i + 1), b - .003), ch=0, top=False, bottom=False)
    with cor(capa): caixa(M, 'x-cor', (-a, e - .005, -b), (a, e, b), ch=.001)
    with cor((170, 44, 34)): P = M.p('x-cor'); P.quad(*[P.v(M.tp((sx * a * .5, e + .0008, sz * b * .5)), M.tn((0, 1, 0)), (sx, sz)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    with cor((46, 126, 128)): P.quad(*[P.v(M.tp((sx * a * .28, e + .0014, sz * b * .26)), M.tn((0, 1, 0)), (sx, sz)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    M.pop()
def livros(M, w, d, h):
    e = h / 3.1; _amate(M, 0, 0, 0, w * .92, d * .92, 9, e, .02); _amate(M, .004, e, -.003, w * .88, d * .9, 8, e * .95, -.06, (140, 92, 54)); _amate(M, -.004, e * 1.96, .002, w * .9, d * .9, 9, e, .05, (96, 56, 34))
def livro_um(M, w, d, h): _amate(M, 0, 0, 0, w * .97, d * .97, 9, h * .95, 0)
def livro_aberto(M, w, d, h):
    n = 6; p = w * .97 / n; CS = ((172, 48, 36), (44, 124, 128), (214, 160, 52), (60, 44, 38)); P = M.p('x-cor'); rnd = R(31)
    for i in range(n):
        x0 = -w * .485 + p * i; up = i % 2 == 0; ya, yb = (.003, h * .8) if up else (h * .8, .003); nn = (-(yb - ya), p, 0)
        T = lambda u, v, o=0.0: (x0 + p * u - (yb - ya) / p * o, ya + (yb - ya) * u + o, (v - .5) * d * .96)
        def quad(u0, u1, v0, v1, c, o):
            with cor(c): P.quad(*[P.v(M.tp(T(u, v, o)), M.tn(nn), (u * p, v * d)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
        quad(0, 1, 0, 1, (238, 224, 186), 0)
        quad(.06, .94, .48, .5, CS[0], .0008)  # (the red line between the scenes)
        for k in range(3 if not M.lod else 1): # (its painted figures: a seat, a sign, the dots of a count — blocks of colour)
            u = .14 + .26 * k; q = rnd.randrange(3); quad(u, u + .2, .1, .4, CS[(i + k) % 3], .0008); quad(u + .05, u + .15, .17, .31, CS[(i + k + 1) % 3 if q else 3], .0014); quad(u + .02, u + .16, .58, .72, CS[(i + k + 2) % 3], .0008)
            if not M.lod: [quad(u + .05 * z, u + .05 * z + .032, .8, .86, CS[3], .0008) for z in range(1 + q)]
    with cor(mix((238, 224, 186), (90, 70, 50), .5)): caixa(M, 'x-cor', (-w * .485, 0, -d * .47), (w * .485, .0015, d * .47), ch=0, bottom=False)
ARG = (182, 146, 106)
def _argila(M, x, y, z, w, d, e, ry, seed, marcas=True):
    M.at(x, y, z, ry=ry)
    with cor(lambda p: mix(ARG, (146, 110, 78), .8 * manchas(p, 34))): almofada(M, 'x-cor', (-w / 2, 0, -d / 2), (w / 2, e, d / 2), e=.3, nu=16, nv=4)
    if marcas and not M.lod: # (the marks of the reed: wedges in rows)
        rnd = R(seed); P = M.p('x-cor'); r, c = max(3, int(d / .021)), max(3, int(w / .017))
        with cor((92, 64, 44)):
            for j in range(r):
                for i in range(c):
                    if rnd.random() < .22: continue
                    X = -w * .37 + w * .74 * (i + .5) / c; Z = -d * .37 + d * .74 * (j + .5) / r; v = rnd.random() < .5; L = .0052
                    q = [(-L, 0), (L, .0022), (L, -.0022)] if v else [(0, -L), (.0022, L), (-.0022, L)]; P.tri(*[P.v(M.tp((X + a, e + .0012, Z + b)), M.tn((0, 1, 0)), (a, b)) for a, b in q])
    M.pop()
def tabuas_barro(M, w, d, h):
    e = h / 3.12; r = R(8)
    for j, L in enumerate(((-.27, .27), (-.25, .29), (0.02,))):
        for i, x in enumerate(L): _argila(M, x * w * .92, j * e, r.uniform(-.006, .006), w * .43, d * .8, e, r.uniform(-.06, .06), 40 + j * 3 + i, j == 2)
def tabua_barro(M, w, d, h): _argila(M, 0, 0, 0, w * .97, d * .97, h * .92, 0, 50)
def varas(M, w, d, h):
    r = R(13)
    for i in range(7):
        y = .008 + (.014 if i > 4 else 0); z = ((i - 2) * .019) if i < 5 else (i - 5.5) * .02 ; M.at(r.uniform(-.008, .008), y, z, ry=r.uniform(-.04, .04)); L = w * .455 * r.uniform(.9, 1)
        with cor(mix((186, 146, 94), (132, 92, 54), r.random())): caixa(M, 'x-cor', (-L, -.0075, -.0075), (L, .0065, .0075), ch=.0015)
        with cor((62, 42, 28)):
            n = 0 if M.lod else r.randrange(5, 10); P = M.p('x-cor')
            for k in range(n): x = -L * .8 + k * .0125; P.quad(*[P.v(M.tp(q), M.tn((0, 1, 0)), (q[0], q[2])) for q in ((x, .0074, -.007), (x + .003, .0074, -.007), (x + .003, .0074, .007), (x, .0074, .007))])
        M.pop()
    with cor((128, 40, 32)): tubo(M, 'x-cor', [(w * .3, .017 + math.sin(TAU * i / 10) * .0155, math.cos(TAU * i / 10) * .0525) for i in range(10)], .0025, seg=8 if M.lod else 4, closed=True)
def nos(M, w, d, h):
    r = R(17); C0 = ((176, 146, 96), (150, 56, 42), (74, 96, 110), (196, 170, 120))
    with cor((150, 118, 74)): tubo(M, 'x-cor', curva([(-w * .47, .006, -d * .38), (-w * .1, .006, -d * .43), (w * .2, .006, -d * .39), (w * .47, .006, -d * .42)], 7), .0045, seg=8 if M.lod else 3)
    for i in range(6):
        x = -w * .4 + i * w * .155; z1 = d * (.44 - .12 * (i % 3) * .6); c = C0[i % 4]; pts = curva([(x, .006, -d * .4), (x + r.uniform(-.012, .012), .004, -d * .1), (x + r.uniform(-.014, .014), .004, z1)], 6)
        with cor(c):
            tubo(M, 'x-cor', pts, .0028, seg=8 if M.lod else 3)
            for k in range(2 if M.lod else 1 + i % 3 + 1): p = pts[min(5, 1 + k)]; ovo(M, 'x-cor', p[0], .006, p[2] + .004, .0062, .006, seg=6 if not M.lod else 8, nv=3)
def tinteiro(M, w, d, h):
    x = -w * .28; torno(M, 'barro', [(0, .02), (.008, .027), (.026, .027), (.036, .017), (.040, .019), (.040, .013), (.034, .012)], seg=12, x=x, cap1=False)
    with cor((22, 18, 18)): torno(M, 'x-cor', [(.0335, .0128), (.0336, 0)], seg=10, x=x, cap0=False, cap1=False)
    with cor((198, 166, 98)): tubo(M, 'x-cor', [(x + .006, .036, .002), (x + .03, .085, -.012), (x + .05, .126, -.024)], .0028, seg=5 if not M.lod else 8); tubo(M, 'x-cor', [(w * .02, .003, d * .2), (w * .25, .003, d * .1), (w * .46, .003, -d * .02)], .0027, seg=5 if not M.lod else 8)
def estilete(M, w, d, h):
    M.push(Matrix.Translation((0, h * .5, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')); torno(M, 'metal', [(-w * .48, .0006), (-w * .38, .0026), (w * .2, .0036), (w * .32, .0042), (w * .36, .003)], seg=7, sharp=80); M.pop()
    caixa(M, 'metal', (w * .34, h * .5 - .0012, -.0062), (w * .48, h * .5 + .0012, .0062), ch=0)
def selo(M, w, d, h):
    """who rules leaves their mark in wax: the seal on its handle, the wax by it"""
    x = -w * .22
    with cor((124, 78, 44)): torno(M, 'x-cor', [(.014, .012), (.024, .0085), (.040, .0125), (.052, .0135), (.060, .008), (.062, 0)], seg=10, x=x, sharp=70, cap0=False, cap1=False)
    with cor((206, 150, 66)): cilindro(M, 'x-cor', x, 0, 0, .0165, .015, seg=12, ch=.002)
    with cor((150, 32, 26)): torno(M, 'x-cor', [(0, .021), (.004, .022), (.007, .018), (.0055, .0145), (.0055, 0)], seg=11, x=w * .26, z=.004, sharp=70, cap0=False, cap1=False)
    with cor((186, 60, 46)): torno(M, 'x-cor', [(.006, .009), (.0074, .005), (.0076, 0)], seg=8, x=w * .26, z=.004, sharp=40, cap0=False, cap1=False)

# ------------------------------ the hall, the rooms ------------------------------
def mastro(M, w, d, h):
    """a standard on its pole, on a foot of its own: the cloth is the colour of whose it was"""
    for q in (0, 1): M.at(0, 0, 0, ry=q * math.pi / 2 + .785); caixa(M, 'madeira', (-w * .42, 0, -.03), (w * .42, .05 + .001 * q, .03), ch=.008); M.pop()
    cilindro(M, 'madeira', 0, .03, 0, .019, h - .14, seg=9); torno(M, 'metal', [(h - .115, .014), (h - .10, .026), (h - .088, .014), (h - .055, .021), (h - .003, .001)], seg=8, sharp=40); yb = h - .22; a = w * .40
    M.push(Matrix.Translation((0, yb, .028)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')); torno(M, 'madeira', [(-w * .47, .011), (w * .47, .011)], seg=7); M.pop()
    for s in (-1, 1): ovo(M, 'metal', s * w * .47, yb, .028, .017, .017, seg=7, nv=4)
    L = h * .52
    def cl(p):
        v = (yb - p[1]) / L; u = p[0] / a; k = .84 + .16 * math.cos(u * 9.5); bar = abs(u) > .8 or v > .9 or .06 < v < .1; los = abs(u) * .9 + abs(v - .42) * 2.1
        return mul((255, 244, 214), k * .98) if .36 < los < .46 or (bar and v < .97) else cinza(k * (.62 if los < .36 else 1))
    with cor(cl): lamina(M, 'tinto', lambda u, v: (-a + 2 * a * u, yb - .004 - L * v * (1 - .03 * math.cos((u - .5) * 6)), .043 + .016 * math.cos((u * 2 - 1) * 9.5) * (.3 + .7 * v)), 16, 12, both=True, uvs=(2 * a, L))
    n = 13 if not M.lod else 0
    with cor((236, 214, 150)):
        for i in range(n): u = (i + .5) / n; x = -a + 2 * a * u; y = yb - .004 - L * (1 - .03 * math.cos((u - .5) * 6)); caixa(M, 'tinto', (x - .008, y - .045, .04), (x + .008, y + .004, .046), ch=0, bottom=False, top=False)
def manto(M, w, d, h):
    H = h - .02; M.at(0, 0, -.067) # (its middle in the middle of its depth: who hangs it knows only that)
    def f(u, v):
        s = u * 2 - 1; larg = w * (.10 + .37 * min(1, v * 2.4) ** .7); return (s * larg, H - (H - .02) * v - .02 * abs(s), .012 + (d * .42) * (.5 + .5 * math.cos(s * 11)) * (.25 + .75 * min(1, v * 2)) + d * .25 * (1 - s * s) * min(1, v * 3))
    with cor(lambda p: cinza(.6 + .4 * min(1, p[2] / d * 1.5))): lamina(M, 'tinto', f, 17, 9, both=True, uvs=(w * 1.4, h))
    with cor(cinza(.55)): tubo(M, 'tinto', arco_pts((0, H - .012, .02), .024, 0, math.pi, 6), .005, seg=8 if M.lod else 5)
    M.pop()
def trouxa(M, w, d, h):
    with cor(lambda p: cinza(.72 + .28 * math.cos(math.atan2(p[2], p[0]) * 7) ** 2)): torno(M, 'tinto', [(0, w * .30), (h * .1, w * .43), (h * .32, w * .47), (h * .55, w * .39), (h * .7, w * .2), (h * .76, w * .12)], seg=18, oval=d / w, sharp=89, cap1=False)
    for i in range(4):
        g = i * math.pi / 2 + .5; c, s = math.cos(g), math.sin(g)
        with cor(cinza(.92 if i % 2 else .78)): lamina(M, 'tinto', lambda u, v: (c * (v * w * .26) - s * (u - .5) * .09 * (1 - .8 * v + .1), h * .72 + h * .24 * math.sin(v * 2.2) - .01 * (2 * u - 1) ** 2, s * (v * d * .26) + c * (u - .5) * .09 * (1 - .8 * v + .1)), 3, 5, both=True)
    with cor(cinza(.66)): ovo(M, 'tinto', 0, h * .78, 0, w * .11, h * .09, seg=9, nv=4)
def manta(M, w, d, h):
    f = lambda p: (255, 236, 206) if abs(abs(p[0]) - w * .32) < .016 else cinza(.88 + .1 * manchas(p, 30))
    _dobras(M, 'tinto', w, d, 0, [h * .34, h * .34, h * .34], [f, f, f], R(7), .2)
def roupa(M, w, d, h):
    e = h / 2.85; _dobras(M, 'tinto', w, d, 0, [e, e], [cinza(.95), (255, 214, 172)], R(11), .24)
    M.at(.01, e * 1.8, 0, ry=.12)
    with cor((226, 232, 255)): almofada(M, 'tinto', (-w * .4, 0, -d * .38), (w * .4, e, d * .38), e=.3, nu=16, nv=4)
    M.pop()
    with cor((150, 96, 62)): tubo(M, 'tinto', curva([(-w * .3, e * 2.72, d * .1), (-w * .1, e * 2.74, -d * .1), (w * .12, e * 2.72, d * .12), (w * .3, e * 2.68, -d * .05)], 8), .007, seg=8 if M.lod else 5)
def brinquedo(M, w, d, h):
    """a little horse on four wheels, with its cord"""
    mad = lambda p: mix((196, 142, 84), (150, 98, 54), manchas(p, 40)); y0 = .034
    with cor(mad):
        almofada(M, 'x-cor', (-w * .30, y0 + .038, -.019), (w * .22, y0 + .082, .019), e=.55, nu=12, nv=6)
        for x in (-w * .24, w * .15):
            for z in (-.012, .012): caixa(M, 'x-cor', (x - .009, .016, z - .007), (x + .009, y0 + .05, z + .007), ch=.002)
        tubo(M, 'x-cor', curva([(w * .16, y0 + .068, 0), (w * .27, y0 + .10, 0), (w * .30, h - .02, 0)], 5), .013, seg=7, rs=[.019, .017, .015, .0135, .012]); M.at(w * .335, h - .023, 0, rz=-.5); almofada(M, 'x-cor', (-.018, -.011, -.0105), (.029, .011, .0105), e=.6, nu=8, nv=4); M.pop()
    with cor((168, 48, 36)):
        for x in (-w * .24, w * .15):
            for z in (-.028, .021): M.push(Matrix.Translation((x, .0165, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); cilindro(M, 'x-cor', 0, -.007, 0, .0162, .007, seg=11, ch=.0); M.pop()
        caixa(M, 'x-cor', (-w * .1, y0 + .078, -.0195), (w * .06, y0 + .086, .0195), ch=.002)
    with cor((70, 44, 28)): tubo(M, 'x-cor', curva([(-w * .29, y0 + .07, 0), (-w * .36, y0 + .055, 0), (-w * .37, y0 + .015, 0)], 5), .006, seg=5 if not M.lod else 8); lamina(M, 'x-cor', lambda u, v: (w * (.15 + .16 * v), y0 + .088 + (h - .036 - y0 - .076) * v + .008 * math.sin(v * 3), (u - .5) * .008), 1, 4, both=True)
FLOR = ((206, 58, 60), (238, 198, 74), (240, 234, 220), (136, 84, 158), (226, 126, 60))
def vaso_flores(M, w, d, h):
    H = h * .42; torno(M, 'barro', [(0, .036), (.008, .042), (H * .45, .062), (H * .78, .046), (H * .92, .036), (H, .045), (H - .004, .038), (H * .84, .03)], seg=14, cap1=False); r = R(23); P = M.p('x-cor')
    n = 11 if not M.lod else 7
    for i in range(n):
        q = math.sqrt((i + .3) / n); g = i * GA; x, z = math.cos(g) * q * w * .39, math.sin(g) * q * d * .39; y = h * (.93 - .30 * q * q) - (.02 if i % 2 else 0); c = FLOR[i % 5]
        if not M.lod:
            with cor((66, 100, 44)): tubo(M, 'x-cor', [(x * .15, H * .86, z * .15), (x * .5, (H + y) / 2 + .02, z * .5), (x, y - .006, z)], .0022, seg=3)
        nx, nz = x * 3.4, z * 3.4; M.push(Matrix.Translation((x, y, z)) @ Vector((0, 1, 0)).rotation_difference(Vector((nx, 1, nz)).normalized()).to_matrix().to_4x4()); m = 6; rr = .021 * r.uniform(.85, 1.2)
        for k in range(m):
            a0, a1, a2 = TAU * k / m, TAU * (k + .5) / m, TAU * (k + 1) / m
            with cor(mul(c, .62)): A = P.v(M.tp((0, 0, 0)), M.tn((0, 1, 0)), (0, 0))
            with cor(c): B = P.v(M.tp((math.cos(a0 + .12) * rr * .7, .005, math.sin(a0 + .12) * rr * .7)), M.tn((math.cos(a0) * .4, 1, math.sin(a0) * .4)), (0, 1)); C = P.v(M.tp((math.cos(a1) * rr, .007, math.sin(a1) * rr)), M.tn((math.cos(a1) * .5, 1, math.sin(a1) * .5)), (1, 1)); D = P.v(M.tp((math.cos(a2 - .12) * rr * .7, .005, math.sin(a2 - .12) * rr * .7)), M.tn((math.cos(a2) * .4, 1, math.sin(a2) * .4)), (1, 0))
            P.tri(A, B, C); P.tri(A, C, D)
        with cor((214, 164, 50) if c != FLOR[1] else (150, 88, 40)): ovo(M, 'x-cor', 0, .003, 0, .006, .0045, seg=5, nv=2)
        M.pop()
    for i in range(10 if not M.lod else 5): # (the leaves, arching out of the mouth)
        g = i * GA * 1.7 + .4; c, s = math.cos(g), math.sin(g); L = w * (.30 + .1 * (i % 3)); t = .017
        with cor(mix((60, 98, 42), (104, 134, 58), r.random())): lamina(M, 'x-cor', lambda u, v: (c * v * L - s * (u - .5) * t * 2 * math.sin(v * 2.9 + .12), H * .95 + h * .26 * math.sin(v * 2.35), s * v * L + c * (u - .5) * t * 2 * math.sin(v * 2.9 + .12)), 1, 4, both=True)
def cebolas(M, w, d, h):
    r = R(19); n = 9
    with cor((168, 132, 78)): tubo(M, 'x-cor', curva([(0, h - .004, 0), (.004, h * .8, 0), (-.003, h * .5, 0), (0, h * .2, 0)], 8), .008, seg=6); tubo(M, 'x-cor', arco_pts((0, h - .022, 0), .017, 0, TAU * .96, 8), .0032, seg=5 if not M.lod else 8)
    for i in range(n):
        y = h * .74 - i * h * .073; s = (-1, 1, 0)[i % 3]; x, z = s * w * .24, d * (.13 if s else .2); rr = .0315 * r.uniform(.9, 1.1); c = ((184, 108, 48), (146, 52, 62), (204, 142, 72))[i % 3]
        with cor(lambda p, c=c, x=x, y=y: mix(c, (226, 188, 120), .5 * max(0, math.cos(math.atan2(p[2] - z, p[0] - x) * 6)) * (1 if p[1] < y else .5))): torno(M, 'x-cor', [(y - rr, .003), (y - rr * .7, rr * .7), (y, rr), (y + rr * .55, rr * .72), (y + rr * 1.1, .008), (y + rr * 1.6, .005)], seg=9, x=x, z=z, sharp=89, cap1=False)
def pimentas(M, w, d, h):
    r = R(23); n = 24 if not M.lod else 12
    with cor((168, 132, 78)): tubo(M, 'x-cor', curva([(0, h - .006, -.012), (.003, h * .7, -.014), (0, h * .16, -.012)], 6), .0062, seg=5 if not M.lod else 8); tubo(M, 'x-cor', arco_pts((0, h - .022, -.012), .015, 0, TAU * .96, 7), .0030, seg=4 if not M.lod else 8)
    for i in range(n):
        q = i / (n - 1); a = (i * 2.4) % 3.5 - 1.75; t = r.uniform(.42, .78); k = r.uniform(.88, 1.1) * (1 if not M.lod else 1.25); c = ((150, 30, 24), (118, 22, 22), (172, 46, 28))[i % 3]
        M.push(Matrix.Translation((math.sin(a) * .010, h * (.86 - .62 * q), -.012 + math.cos(a) * .008)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Rotation(-t, 4, 'X'))
        with cor(c): torno(M, 'x-cor', [(-.066 * k, .0010), (-.044 * k, .0068 * k), (-.016 * k, .0092 * k), (-.002, .0060 * k)], seg=5 if not M.lod else 8, sharp=89, cap0=False, cap1=False)
        with cor((126, 112, 62)): torno(M, 'x-cor', [(-.003, .0068 * k), (.004, .0036), (.016, .0014)], seg=4 if not M.lod else 8, cap0=False, cap1=False)
        M.pop()
def carne_tiras(M, w, d, h):
    r = R(31); n = 6 if not M.lod else 5; yp = h * .80
    with cor((122, 88, 54)): tubo(M, 'x-cor', [(-w * .48, yp - .003, -.008), (0, yp + .001, -.008), (w * .48, yp - .001, -.008)], .0062, seg=6)
    with cor((168, 132, 78)):
        for s in (-1, 1): tubo(M, 'x-cor', curva([(s * w * .40, yp + .007, -.008), (s * w * .2, h * .92, -.014), (0, h - .008, -.020)], 4 if not M.lod else 2), .0028, seg=4 if not M.lod else 8)
    for i in range(n):
        x0 = (i - (n - 1) / 2) * w * .86 / n; L = h * r.uniform(.46, .70); b = r.uniform(.012, .0155); f0 = r.uniform(0, 6)
        def f(u, v, x0=x0, L=L, b=b, f0=f0):
            s = v * (L + .060) - .060; y = yp + .0072 - abs(s) if abs(s) > .008 else yp + .0085; z = -.008 + (.0085 if s > 0 else -.0085) * min(1, abs(s) / .010) + (.010 * math.sin(s * 16 + f0) * s / L if s > 0 else 0); return (x0 + (u - .5) * 2 * b * (1 - .22 * max(0, s) / L + .16 * math.sin(s * 44 + f0)) + .006 * math.sin(s * 11 + f0) * max(0, s) / L, y, z)
        with cor(lambda p, x0=x0, f0=f0: mix((116, 46, 32), (176, 112, 74), .5 + .5 * math.sin((p[0] - x0) * 420 + f0))): lamina(M, 'x-cor', f, 2 if not M.lod else 1, 8 if not M.lod else 4, both=True)
def tabua_corte(M, w, d, h):
    caixa(M, 'madeira', (-w * .49, 0, -d * .47), (w * .34, .022, d * .47), ch=.005); caixa(M, 'madeira', (w * .33, .003, -.022), (w * .49, .019, .022), ch=.005); y = .022; r = R(29)
    with cor((222, 226, 186)):   # (a stalk of the garden's onion, sliced from its root: every people has one)
        for i in range(5): M.at(-w * .36 + i * .018, y, d * .22 + r.uniform(-.004, .004), rz=-.5 if i else 0); cilindro(M, 'x-cor', 0, .001 if i else 0, 0, .0105, .005, seg=9, ch=0); M.pop()
    with cor(lambda p: mix((228, 230, 198), (92, 132, 58), min(1, max(0, (p[0] + w * .08) / .07)))):
        M.push(Matrix.Translation((-w * .10, y + .0105, d * .24)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')); torno(M, 'x-cor', [(-.03, .0100), (.03, .0092), (.055, .0100)], seg=9, cap1=False); M.pop()
        for i in range(3): lamina(M, 'x-cor', lambda u, v, i=i: (-w * .10 + .050 + v * (.062 - .008 * i), y + .0105 + (.007 - .008 * v) * (i - .6) + .004 * math.sin(v * 3), d * .24 + (i - 1) * .016 * v + (u - .5) * (.016 - .005 * v)), 1, 2, both=True)
    with cor((206, 222, 164)): ovo(M, 'x-cor', w * .16, y + .024, -d * .1, .03, .0245, seg=9, nv=5)
    with cor((88, 128, 52)):
        for i in range(6): a = i * GA; lamina(M, 'x-cor', lambda u, v: (w * .16 + math.cos(a) * .03 * v - math.sin(a) * (u - .5) * .018, y + .040 + .010 * math.sin(v * 2.5), -d * .1 + math.sin(a) * .03 * v + math.cos(a) * (u - .5) * .018), 1, 3, both=True)
    with cor((226, 214, 190)):
        for i in range(5): torno(M, 'x-cor', [(y, .015 - i * .001), (y + .004, .015 - i * .001)], seg=9, x=-w * .32 + (i % 3) * .036, z=-d * .22 + (i // 3) * .034, cap0=False)
    M.at(w * .02, y, -d * .28, ry=.3); prisma(M, 'metal', [(-.075, .0), (-.055, .013), (.04, .0135), (.04, -.004), (-.06, -.004)], 0, .003, base=False); M.pop()
    M.at(w * .02, y, -d * .28, ry=.3)
    with cor((92, 58, 34)): caixa(M, 'x-cor', (.038, 0, -.007), (.105, .013, .011), ch=.003)
    M.pop()

# ------------------------------ the money told and weighed, the yarn, the feast ------------------------------
def colunas(M, w, d, h):
    """the coins already told: in columns by the heap, the last one begun, two left over"""
    r = R(33); e = .0033; rc = .0122; sg = 8 if not M.lod else 12
    for x, z, n in ((-.068, -.034, 9), (-.037, -.035, 9), (-.006, -.033, 9), (-.067, -.002, 9), (-.036, -.001, 9), (-.005, .000, 9), (.026, -.018, 5)):
        for y in range(0, n, 3 if not M.lod else n): # (three and three, each lot a hair out of line and of its own shade)
            q = min(3 if not M.lod else n, n - y)
            with cor(cinza(r.uniform(.66, 1))): torno(M, 'moeda', [(y * e, rc), ((y + q) * e - .0004, rc)], seg=sg, x=x + r.uniform(-.0014, .0014), z=z + r.uniform(-.0014, .0014), cap0=False, cap1=y + q >= n)
    for x, z in ((.058, .022), (.040, .034), (.070, -.006)):
        with cor(cinza(r.uniform(.8, 1))): torno(M, 'moeda', [(0, rc), (e, rc)], seg=sg, x=x, z=z, cap0=False)
def balanca(M, w, d, h):
    """the money that is a weight of metal: the foot, the post, the beam that swings on its ring, two pans on their cords, the weight left in one"""
    torno(M, 'metal', [(0, .046), (.004, .047), (.0085, .044), (.0165, .016), (.04, .0062), (.245, .005), (.252, .0082), (.262, .0044), (.279, .0068), (.288, 0)], seg=10, sharp=40); g = .085; L = .118; cy, cz = .253, .0088
    P = [(q * L * math.cos(g), cy + q * L * math.sin(g) + .008 * (1 - q * q), cz) for q in (-1, -.5, 0, .5, 1)]; tubo(M, 'metal', P, .004, seg=6, rs=[.0026, .0036, .0044, .0036, .0026])
    for q, (x, y, z) in ((-1, P[0]), (1, P[4])):
        yb = y - .152; torno(M, 'metal', [(yb, 0), (yb + .0008, .017), (yb + .005, .030), (yb + .0114, .037), (yb + .0062, .0285), (yb + .0018, 0)], seg=10, x=x, z=z, cap0=False, cap1=False)
        with cor((150, 104, 62)):
            for k in range(3): a = k * TAU / 3 + .5 * q; tubo(M, 'x-cor', [(x, y, z), (x + .034 * math.sin(a), yb + .011, z + .034 * math.cos(a))], .0012, seg=3 if not M.lod else 8, caps=False)
        if q < 0: torno(M, 'metal', [(yb + .002, .009), (yb + .008, .013), (yb + .0145, .0095), (yb + .017, 0)], seg=8, x=x + .004, z=z - .002, cap0=False, cap1=False)
def novelos(M, w, d, h):
    """by the loom, the wool of the day: a coiled basket, the balls in it, the spindle stuck in them"""
    r = .118; H = .100
    with cor(lambda p: mix((206, 166, 100), (128, 88, 46), .5 + .5 * math.cos(p[1] * 300))): torno(M, 'x-cor', [(0, r * .80), (H * .18, r * .955), (H * .48, r), (H * .82, r * .98), (H, r * .955), (H, r * .905), (H * .52, r * .90), (H * .50, 0)], seg=14, sharp=60, cap1=False)
    for x, y, z, q, k in ((-.052, .083, -.022, 1, .96), (.040, .080, -.046, .94, .82), (.050, .085, .038, .98, 1), (-.030, .080, .054, .90, .88), (.004, .128, 0, .88, .94)):
        with cor(lambda p, x=x, y=y, k=k: cinza(k * (.80 + .20 * math.cos((p[0] - x) * 130 + (p[1] - y) * 170)))): ovo(M, 'tinto', x, y, z, .046 * q, .046 * q, seg=8 if not M.lod else 12, nv=5 if not M.lod else 4)
    A, B = (.030, .060, .010), (.118, .268, .098); at = lambda t: tuple(a + (b - a) * t for a, b in zip(A, B))
    with cor((150, 100, 58)): tubo(M, 'x-cor', [at(0), at(1)], .0034, seg=4 if not M.lod else 8); tubo(M, 'x-cor', [at(.22), at(.26)], .0132, seg=8)
    with cor(cinza(.92)): tubo(M, 'tinto', [at(.30), at(.40), at(.70)], .010, seg=6, rs=[.0055, .0145, .0046])
def gomo(tipo):
    """a length of garland (.42 m), to be hung one after another from column to column: the leaves all one way on the rope; roses in it, or — in the cold — cones and red berries"""
    def f(M, w, d, h):
        L, y0 = .42, .108; r = R(61); n = 28 if not M.lod else 11
        with cor((38, 60, 30)): M.push(Matrix.Translation((0, y0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')); torno(M, 'x-cor', [(-L / 2, .026), (L / 2, .026)], seg=6 if not M.lod else 10, cap0=False, cap1=False); M.pop()
        for i in range(n):
            x = -L / 2 + L * (i + .3) / n; a = i * GA; t = r.uniform(.34, .80); ry, rz = math.cos(a), math.sin(a); k = r.uniform(.88, 1.04) * (1 if not M.lod else 1.12); c = mix((44, 82, 34), (128, 154, 68), r.random())
            def fo(u, v, x=x, ry=ry, rz=rz, t=t, k=k): s = (u - .5) * .033 * k * math.sin(math.pi * min(.985, v * .84 + .145)); l = v * .084 * k; o = .020 + l * math.sin(t) + .008 * v * v - .010 * abs(u - .5); return (x + l * math.cos(t), y0 + ry * o - rz * s, rz * o + ry * s)
            with cor(lambda p, c=c: mix(c, (164, 178, 98), .25 * manchas(p, 60))): lamina(M, 'x-cor', fo, 1, 2, both=True)
        def em(x, a, o): return Matrix.Translation((x, y0 + math.cos(a) * o, math.sin(a) * o)) @ Vector((0, 1, 0)).rotation_difference(Vector((0, math.cos(a), math.sin(a)))).to_matrix().to_4x4()
        if tipo == 'flores':
            for j, (x, a, q) in enumerate(((-.150, 1.15, 1), (-.010, 1.75, 1), (.125, .75, 1), (-.080, 2.35, .76), (.060, 1.20, .76), (.185, 2.05, .76), (-.045, .35, .76))):
                if M.lod and j in (3, 6): continue
                c0, c1 = ((112, 22, 38), (214, 78, 98)) if q == 1 else ((208, 160, 130), (246, 234, 214)); M.push(em(x, a, .032))
                with cor(lambda p, c0=c0, c1=c1, q=q: mix(c0, c1, min(1, .35 + .65 * manchas(p, 90)))): torno(M, 'x-cor', [(0, .029 * q), (.012 * q, .032 * q), (.025 * q, .016 * q), (.024 * q, 0)] if not M.lod else [(0, .029 * q), (.012 * q, .032 * q), (.022 * q, .022 * q), (.027 * q, .010 * q), (.024 * q, 0)], seg=6 if not M.lod else 10, sharp=30, cap0=False, cap1=False)
                M.pop()
        else:
            for x, a in ((-.130, 1.2), (.020, 1.9), (.150, .9)):
                M.push(em(x, a, .046) @ Matrix.Rotation(-1.15, 4, 'Z'))
                with cor(lambda p: mix((66, 42, 24), (170, 122, 78), manchas(p, 150))): torno(M, 'x-cor', [(-.030, .004), (-.022, .0175), (-.006, .0215), (.012, .0178), (.034, 0)], seg=6 if not M.lod else 10, sharp=30, cap0=False, cap1=False)
                M.pop()
            for x, a in ((-.190, 1.9), (-.065, .8), (-.020, 2.5), (.080, 1.25), (.110, 2.4)):
                M.push(em(x, a, .036))
                with cor((172, 28, 30)): [ovo(M, 'x-cor', bx, by, bz, .0072, .0072, seg=4 if not M.lod else 8, nv=2) for bx, by, bz in ((0, .011, 0), (.011, .007, .004), (-.009, .008, -.005))[:3 if not M.lod else 1]]
                M.pop()
    return f
def laco(M, w, d, h):
    """the ribbon that ties it: a knot, two loops, two tails that hang and turn (its back at z = 0)"""
    y0 = .400
    def faixa(pts, dirs, n, forma, k=1.0):
        P = curva(pts, n + 1); D = curva(dirs, n + 1)
        def f(u, v): i = min(n, int(round(v * n))); s = (u - .5) * .038 * forma(i / n); return tuple(P[i][a] + D[i][a] * s for a in range(3))
        with cor(lambda p: cinza(k * (.80 + .20 * math.cos(p[1] * 60 + p[0] * 40)))): lamina(M, 'tinto', f, 2, n, both=True, uvs=(.038, .3))
    al = lambda q: .34 + .66 * max(0.0, math.sin(math.pi * q)) ** .55; pd = lambda q: .42 + .58 * min(1, q / .22) ** .7
    faixa([(.004, y0, .020), (.046, y0 + .016, .040), (.100, y0 + .018, .038), (.126, y0 + .002, .024), (.102, y0 - .010, .010), (.048, y0 - .004, .008), (.004, y0, .012)], [(0, 1, .1)] * 7, 8, al); faixa([(-.004, y0, .020), (-.042, y0 + .010, .042), (-.092, y0 + .004, .040), (-.116, y0 - .016, .026), (-.094, y0 - .024, .011), (-.046, y0 - .010, .008), (-.004, y0, .012)], [(.1, .99, .1)] * 7, 8, al)
    faixa([(.004, y0 - .004, .020), (.026, y0 - .070, .026), (.050, y0 - .170, .012), (.046, y0 - .270, .020), (.066, y0 - .385, .010)], [(1, 0, .2), (1, .1, -.25), (1, .1, .45), (1, .1, -.3), (1, .1, .25)], 6, pd, .94); faixa([(-.004, y0 - .004, .020), (-.024, y0 - .060, .028), (-.036, y0 - .140, .014), (-.056, y0 - .220, .020), (-.054, y0 - .310, .010)], [(1, 0, -.2), (1, -.1, .3), (1, -.1, -.4), (1, -.1, .3), (1, -.1, -.2)], 6, pd, .94)
    with cor(cinza(.82)): torno(M, 'tinto', [(y0 - .019, .009), (y0, .015), (y0 + .019, .009)], seg=8, z=.016, sharp=80)

# (kind, w, d, h, the builder, how it rests)
M3 = {'p': (0.13, 0.11, 0.035), 'm': (0.21, 0.18, 0.07), 'g': (0.29, 0.24, 0.115)}
TABLE = [(f'moedas-{f}-{t}', *M3[t], monte(f, t), 'base') for f in ('disco', 'anel', 'barra', 'fio', 'grao') for t in ('p', 'm', 'g')] + [
    ('saco-selado', 0.17, 0.15, 0.22, saco_selado, 'base'), ('lingote', 0.21, 0.075, 0.05, lingote, 'base'), ('lingotes', 0.24, 0.25, 0.15, lingotes, 'base'), ('lingote-boi', 0.40, 0.26, 0.045, lingote_boi, 'base'),
    ('cofrinho', 0.22, 0.15, 0.15, cofrinho, 'base'), ('tigela-contas', 0.17, 0.17, 0.085, tigela_contas, 'base'), ('presas', 0.62, 0.22, 0.12, presas, 'base'), ('rolo-pano', 0.46, 0.17, 0.15, rolo_pano, 'base'), ('tecidos', 0.36, 0.28, 0.25, tecidos, 'base'),
    ('pele-rolo', 0.46, 0.18, 0.18, pele_rolo, 'base'), ('plumas-feixe', 0.44, 0.20, 0.06, plumas, 'base'), ('pote-selado', 0.15, 0.15, 0.19, pote_selado, 'base'),
    ('rolos', 0.17, 0.27, 0.10, rolos, 'base'), ('rolos-1', 0.055, 0.27, 0.055, rolo_um, 'base'), ('rolo-aberto', 0.46, 0.25, 0.04, rolo_aberto, 'base'),
    ('tabuletas', 0.17, 0.22, 0.085, tabuletas, 'base'), ('tabuletas-1', 0.14, 0.18, 0.02, tabuleta_um, 'base'), ('tabuleta-aberta', 0.32, 0.21, 0.018, tabuleta_aberta, 'base'),
    ('livros', 0.19, 0.22, 0.135, livros, 'base'), ('livros-1', 0.17, 0.2, 0.045, livro_um, 'base'), ('livro-aberto', 0.66, 0.18, 0.045, livro_aberto, 'base'),
    ('tabuas-barro', 0.26, 0.17, 0.095, tabuas_barro, 'base'), ('tabuas-barro-1', 0.11, 0.14, 0.03, tabua_barro, 'base'), ('tabua-barro', 0.13, 0.165, 0.032, tabua_barro, 'base'),
    ('varas-conta', 0.30, 0.12, 0.04, varas, 'base'), ('nos-conta', 0.26, 0.20, 0.015, nos, 'base'), ('tinteiro', 0.15, 0.09, 0.14, tinteiro, 'base'), ('estilete', 0.14, 0.015, 0.012, estilete, 'base'), ('selo', 0.10, 0.05, 0.065, selo, 'base'),
    ('mastro', 0.62, 0.62, 2.35, mastro, 'base'), ('manto', 0.44, 0.16, 0.95, manto, 'pende'), ('trouxa', 0.32, 0.28, 0.22, trouxa, 'base'), ('manta-dobrada', 0.42, 0.30, 0.09, manta, 'base'), ('roupa-dobrada', 0.36, 0.27, 0.12, roupa, 'base'),
    ('brinquedo', 0.20, 0.07, 0.16, brinquedo, 'base'), ('vaso-flores', 0.26, 0.26, 0.36, vaso_flores, 'base'), ('cebolas', 0.14, 0.10, 0.50, cebolas, 'pende'), ('pimentas', 0.14, 0.10, 0.46, pimentas, 'pende'), ('carne-tiras', 0.24, 0.09, 0.40, carne_tiras, 'pende'), ('tabua-corte', 0.36, 0.22, 0.075, tabua_corte, 'base'),
    ('moedas-colunas', 0.19, 0.13, 0.045, colunas, 'base'), ('balanca', 0.32, 0.10, 0.30, balanca, 'base'), ('novelos', 0.30, 0.26, 0.29, novelos, 'base'), ('guirlanda-gomo', 0.60, 0.22, 0.22, gomo('flores'), 'base'), ('guirlanda-ramo', 0.60, 0.22, 0.22, gomo('ramos'), 'base'), ('guirlanda-laco', 0.28, 0.10, 0.45, laco, 'base'),
]
GRANDES = {f'moedas-{f}-g' for f in ('disco', 'anel', 'barra', 'fio', 'grao')} | {'mastro', 'vaso-flores', 'livro-aberto', 'rolo-aberto', 'tabuleta-aberta', 'livros', 'tabuas-barro', 'plumas-feixe', 'cebolas', 'pimentas', 'tecidos', 'tigela-contas'}
