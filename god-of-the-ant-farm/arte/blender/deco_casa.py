# deco_casa: what a household hangs, rolls up and signs its house with (the interiors 3, the wave B, the front B5: planos/
# interiores-3-onda-b.md §3.4 and §5.3; D-1546) — the big sign of the trade on the wall of the rail, seen from the sill; the strings of
# what was gathered; the shadow a tool leaves on the wall when its owner is out with it; what the floor says of the hour (the mats rolled,
# the blanket folded, the bundle); what is a child's; what a birth, a death, a feast leaves by the door; the same pot and the same blanket
# in four ages. Shapes: moveis_forma.py, moveis_mao.py; its colours in its own points (deco_comida.py: `cor`), but where the stuff is the
# people's to say: 'metal' (the blade: iron, bronze, stone or — where there is none — wood), 'tinto' (the wool: undyed, or of the vat the
# people has), 'louca' (its ware, or turned wood). Nothing here decides anything: which sign, of what stuff, is told by the house
# (G.Atmos.within(b).casa.sinal). No writing on the tablets; no bone, no skull (rule 982).
#   THE SIGNS hang ('pende') from the rail of the piece `parede-oficio`: their middle under its middle peg, their loops at the pegs'
#   own places — x = -0.44, -0.22, 0, 0.22, 0.44 —, z = 0 at the pegs' end; no more than 0.56 m high, so the same one goes under a low
#   roof of the north; 0.80 m or more on the long side; no two of one outline.
import math, random
from mathutils import Matrix
import moveis_forma as F
from moveis_forma import caixa, cilindro, curva, arco_pts, almofada, TAU
from moveis_mao import galho, prancha
from deco_comida import cor, mix, mul, hsh, manchas
from deco_poder import cinza, prisma
R = random.Random; PEGS = (-.44, -.22, 0, .22, .44)
# (the middle level is what is seen from the street or the next house through an open door: three sides to a cord, six to a pot, one point
# of a line in two — said here once, so no shape below has to think of it, and the far level weighs a fifth of the near one)
def _perto(M, fn, *a, **k):
    lod, M.lod = M.lod, 0
    try: return fn(M, *a, **k)
    finally: M.lod = lod
def tubo(M, part, pts, r, seg=8, caps=True, closed=False, rs=None, chao=None, **k):
    # (chao: moveis_forma's tube keeps out of the floor whatever goes under y = 0 — in a frame of its own, hung by a peg, that is half of a handle: L-2958)
    k['chao'] = chao
    if not M.lod: return F.tubo(M, part, pts, r, seg=seg, caps=caps, closed=closed, rs=rs, **k)
    if max(rs or [r]) < .0045: return  # (a cord of three millimetres is not seen from the street)
    pts = list(pts); m = len(pts); i = list(range(0, m, 2 if m > 5 else 1)) if closed else [0, m // 2, m - 1] if m in (3, 4) else [0, m // 3, 2 * m // 3, m - 1] if m > 4 else list(range(m)); fino = max(rs or [r]) < .013
    return _perto(M, F.tubo, part, [pts[q] for q in i], r, seg=3 if fino else 5, caps=caps and not fino, closed=closed, rs=[rs[q] for q in i] if rs else None, **k)
def torno(M, part, perfil, seg=12, **k):
    if not M.lod: return F.torno(M, part, perfil, seg=seg, **k)
    m = len(perfil); return _perto(M, F.torno, part, perfil if m < 6 else [perfil[q] for q in sorted({0, m - 1, *range(0, m, 2)})], seg=6, **k)
def frente(f, n=6):
    """how much a sheet faces the room (+z): 1 all of it, -1 all of it the wall, about 0 what is rolled or closed"""
    q = [[f(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)]; z = t = 0
    for j in range(n):
        for i in range(n):
            a, b, c = q[j][i], q[j][i + 1], q[j + 1][i]; u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
            x = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); z += x[2]; t += math.sqrt(sum(k * k for k in x))
    return z / t if t > 1e-12 else 0
def lamina(M, part, f, nu, nv, **k):
    # (what hangs on a wall is seen from the room. A sheet of one face that faced the wall is turned over: the workshop's own sheet draws both faces, the game one, and the hide, the net and the boughs were not there — L-2960)
    if not k.get('both') and frente(f) < -.35: g = f; f = lambda u, v: g(1 - u, v)
    return F.lamina(M, part, f, nu, nv, **k) if not M.lod else _perto(M, F.lamina, part, f, max(1, -(-nu // 2)), max(1, -(-nv // 2)), **k)
def ovo(M, part, x, y, z, rx, ry, rz=None, seg=10, nv=6):
    return F.ovo(M, part, x, y, z, rx, ry, rz, seg=seg, nv=nv) if not M.lod else _perto(M, F.ovo, part, x, y, z, rx, ry, rz, seg=5, nv=3)
CORDA, MADEIRA, ESCURA, PALHA, BARRO = (168, 132, 78), (138, 96, 58), (92, 62, 40), (206, 166, 92), (176, 98, 62)
def veio(c, f=60, k=.16): return lambda p: mul(c, 1 - k + k * math.sin(p[0] * f + p[1] * f * .7 + 3 * math.sin(p[1] * 9)))
def laco(M, x, h, y, r=.0032, z=0.0):
    """the loop of cord a thing hangs by: over the peg at (x, h), its two ends down to y"""
    with cor(CORDA): tubo(M, 'x-cor', curva([(x - .014, y, z), (x - .010, h - .018, z), (x, h - .003, z), (x + .010, h - .018, z), (x + .014, y, z)], 6 if not M.lod else 3), r, seg=4, caps=False)
def feixe(M, a, b, r, n=3, c=CORDA):
    """a few turns of cord round a stick from a to b (a lashing)"""
    with cor(c): tubo(M, 'x-cor', [a, b], r, seg=7)

def pimentas(M, w, d, h):
    # (the string of dried peppers of the people of the lake: a man's arm of them, dark red, no two hung alike)
    r = R(23); n = 21 if not M.lod else 9
    with cor(CORDA): tubo(M, 'x-cor', curva([(0, h - .006, -.012), (.003, h * .7, -.014), (0, h * .16, -.012)], 6), .0062, seg=5); tubo(M, 'x-cor', arco_pts((0, h - .022, -.012), .015, 0, TAU * .96, 7), .0030, seg=4)
    for i in range(n):
        q = i / (n - 1); a = (i * 2.4) % 3.5 - 1.75; t = r.uniform(.42, .78); k = r.uniform(.88, 1.1) * (1 if not M.lod else 1.35); c = ((150, 30, 24), (118, 22, 22), (172, 46, 28))[i % 3]
        M.push(Matrix.Translation((math.sin(a) * .010, h * (.86 - .62 * q), -.012 + math.cos(a) * .008)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Rotation(-t, 4, 'X'))
        with cor(c): torno(M, 'x-cor', [(-.066 * k, .0010), (-.044 * k, .0068 * k), (-.016 * k, .0092 * k), (-.002, .0060 * k)], seg=5, sharp=89, cap0=False, cap1=False) if not M.lod else _perto(M, F.torno, 'x-cor', [(-.066 * k, 0), (-.022 * k, .0095 * k), (0, 0)], seg=3, sharp=89, cap0=False, cap1=False)
        if not M.lod:
            with cor((126, 112, 62)): torno(M, 'x-cor', [(-.003, .0068 * k), (.004, .0036), (.016, .0014)], seg=4, cap0=False, cap1=False)
        M.pop()
def cebolas(M, w, d, h):
    # (the plait of onions, three colours of skin)
    r = R(19); n = 9
    with cor(CORDA): tubo(M, 'x-cor', curva([(0, h - .004, 0), (.004, h * .8, 0), (-.003, h * .5, 0), (0, h * .2, 0)], 8), .008, seg=6); tubo(M, 'x-cor', arco_pts((0, h - .022, 0), .017, 0, TAU * .96, 8), .0032, seg=5)
    for i in range(n):
        y = h * .74 - i * h * .073; s = (-1, 1, 0)[i % 3]; x, z = s * w * .24, d * (.13 if s else .2); rr = .0315 * r.uniform(.9, 1.1); c = ((184, 108, 48), (146, 52, 62), (204, 142, 72))[i % 3]
        with cor(lambda p, c=c, x=x, y=y, z=z: mix(c, (226, 188, 120), .5 * max(0, math.cos(math.atan2(p[2] - z, p[0] - x) * 6)) * (1 if p[1] < y else .5))):
            torno(M, 'x-cor', [(y - rr, .003), (y - rr * .7, rr * .7), (y, rr), (y + rr * .55, rr * .72), (y + rr * 1.1, .008), (y + rr * 1.6, .005)], seg=8, x=x, z=z, sharp=89, cap1=False) if not M.lod else _perto(M, F.torno, 'x-cor', [(y - rr, 0), (y, rr), (y + rr * 1.3, 0)], seg=5, x=x, z=z, sharp=89, cap0=False, cap1=False)

# ------------------------------ the signs of the trades ------------------------------
def molhos(M, w, d, h):
    # (four sheaves of the harvest, head down, and the sickle that cut them on the middle peg)
    for i, x in enumerate((-.42, -.21, .21, .42)):
        k = .94 + .06 * ((i * 3) % 4); yt = h - .19; ph = i * 1.7
        palha_ = lambda p, x=x, ph=ph: mix((222, 184, 104), (166, 122, 58), .5 + .5 * math.sin(math.atan2(p[2], p[0] - x) * 11 + ph) * (.6 + .4 * hsh(round(p[1] * 40), i)))
        with cor(palha_): torno(M, 'x-cor', [(yt - .245 * k, .070), (yt - .15, .062), (yt - .06, .044), (yt, .030), (yt + .06, .042), (yt + .130, .066)], seg=10 if not M.lod else 12, x=x, oval=.62, sharp=70, cap0=False)
        with cor((150, 58, 40) if i % 3 else CORDA): torno(M, 'x-cor', [(yt - .013, .0325), (yt, .0365), (yt + .013, .0335)], seg=9 if not M.lod else 12, x=x, oval=.66, cap0=False, cap1=False)
        # (the ears, heavy, round its foot)
        n = 6 if not M.lod else 4
        for q in range(n):
            a = TAU * q / n + ph; r = .058 + .014 * (q % 2); c, s = math.cos(a), math.sin(a) * .62; y0 = yt - .225 * k
            with cor(mix((214, 160, 72), (170, 112, 44), (q % 3) / 2)): tubo(M, 'x-cor', [(x + c * r * .9, y0 + .02, s * r * .9), (x + c * r * 1.10, y0 - .035, s * r * 1.10), (x + c * r * 1.16, y0 - .080, s * r * 1.12)], .009, seg=4 if not M.lod else 6, rs=[.0065, .0125, .0030], caps=False)
        laco(M, x, h, yt + .12)
    # the sickle: a blade like a new moon, its handle by the peg
    P = arco_pts((0, .195, 0), .118, math.radians(118), math.radians(-88), 10 if not M.lod else 6)
    lar = lambda t: .004 + .030 * math.sin(math.pi * min(1, t * 1.15 + .12)) ** .8 * (1 - t * .25)
    n = len(P) - 1; f = lambda u, v: (P[round(u * n)][0] * (1 - 0) + math.cos(math.radians(118 - 206 * u)) * (v - .15) * lar(u) * -1, P[round(u * n)][1] + math.sin(math.radians(118 - 206 * u)) * (v - .15) * lar(u) * -1, .004 * (1 - abs(2 * v - 1)))
    lamina(M, 'metal', f, n, 2, both=True)
    with cor(veio(ESCURA)): tubo(M, 'x-cor', curva([(-.056, .299, 0), (-.030, .345, 0), (-.004, .405, .002), (.004, .452, .002)], 6), .0125, seg=6, rs=[.009, .0125, .0135, .0125, .0135, .011])
    laco(M, 0, h, .44)
def rede(M, w, d, h):
    # (the open net along the whole rail, its mesh in lozenges, its floats of clay at its foot — deeper in the middle)
    H = lambda u: .31 + .185 * (1 - abs(2 * u - 1) ** 1.7); topo = lambda u: h - .010 - .026 * abs(math.sin(u * math.pi * 4))
    def em(u, v): return (-w * .485 + w * .97 * (u + .03 * math.sin(v * 3 + u * 9)), topo(u) - v * H(u), .012 + .030 * math.sin(u * math.pi * 4) ** 2 * v + .014 * math.sin(v * 5 + u * 17))
    n = 12 if not M.lod else 8; k = 8 if not M.lod else 5; e = .0034 if not M.lod else .0050
    def fita(u0, inc, c):
        L = []
        for j in range(k + 1):
            v = j / k; u = u0 + inc * v * .62
            if -.001 <= u <= 1.001: L.append(em(u, v))
        if len(L) < 2: return
        m = len(L) - 1
        def f(s, t):
            i = min(m - 1, int(t * m)); q = t * m - i; a, b = L[i], L[i + 1]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l, dx / l
            return (a[0] + dx * q + nx * (s - .5) * 2 * e, a[1] + dy * q + ny * (s - .5) * 2 * e, a[2] + (b[2] - a[2]) * q)
        with cor(c): lamina(M, 'x-cor', f, 1, m) if not M.lod else lamina(M, 'x-cor', f, 1, m)
    for s in (-1, 1):
        for q in range(-n, n * 2): 
            u0 = (q + .5 * (s > 0) * 0) / n
            if -.64 < u0 < 1.64: fita(u0, s, (150, 122, 78) if s > 0 else (128, 100, 62))
    with cor((120, 92, 56)):
        for q in (0, 1): tubo(M, 'x-cor', [em(i / 12, q) for i in range(13)], .0046, seg=4, caps=False)
    for i in range(7):
        u = (i + .5) / 7; p = em(u, 1); r = .026 + .003 * (i % 2)
        with cor(lambda q, i=i: mix(BARRO, (142, 66, 42), .5 + .5 * math.sin(q[1] * 160 + i))): torno(M, 'x-cor', [(p[1] - .012 - r * 1.05, r * .34), (p[1] - .012 - r * .55, r * .90), (p[1] - .012 + r * .55, r * .90), (p[1] - .012 + r * 1.05, r * .34)], seg=8, x=p[0], z=p[2])
    for x in PEGS: laco(M, x, h, h - .020)
def serra(M, w, d, h):
    # (the frame saw of who builds: two arms, the stretcher between, the blade below, the twisted cord above that draws it tight; the plumb by it)
    x1 = .415; y0, ya, yb = .115, .275, .455
    for s in (-1, 1):
        with cor(veio(MADEIRA)): tubo(M, 'x-cor', curva([(s * (x1 + .014), y0 - .030, 0), (s * x1, .19, 0), (s * (x1 - .012), ya, 0), (s * x1, .37, 0), (s * (x1 + .020), yb + .020, 0)], 8), .015, seg=8, rs=[.011, .0135, .016, .0175, .0175, .016, .0135, .010])
    with cor(veio(ESCURA)): tubo(M, 'x-cor', [(-x1 + .012, ya, 0), (0, ya + .004, 0), (x1 - .012, ya, 0)], .0135, seg=8)
    with cor(CORDA):
        for q in (0, 1): tubo(M, 'x-cor', [(-x1 + 2 * x1 * i / 18, yb + .005 * math.sin(i * 1.75 + q * math.pi), .005 * math.cos(i * 1.75 + q * math.pi)) for i in range(19)], .0046, seg=5 if not M.lod else 6)
    with cor(veio(ESCURA)): tubo(M, 'x-cor', [(.02, yb + .010, .010), (.05, yb - .175, .018)], .0062, seg=6)   # (the peg that twists it, resting on the stretcher)
    n = 26 if not M.lod else 10; e = .0016; T = []   # (the blade and its teeth)
    P = M.p('metal'); y = y0 - .012
    for z, nz in ((e, 1), (-e, -1)):
        for i in range(n):
            a, b = -x1 + 2 * x1 * i / n, -x1 + 2 * x1 * (i + 1) / n; V = lambda px, py: P.v(M.tp((px, py, z)), M.tn((0, 0, nz)), (px, py)); P.quad(V(a, y), V(b, y), V(b, y + .040), V(a, y + .040)); P.tri(V(a, y), V(b, y), V(a + (b - a) * .72, y - .017))
    # the plumb
    with cor((214, 200, 168)): tubo(M, 'x-cor', [(.22, h - .004, .012), (.222, .24, .020), (.222, .066, .022)], .0022, seg=4 if not M.lod else 6)
    torno(M, 'metal', [(.002, .0004), (.030, .0125), (.052, .0155), (.060, .0085), (.068, .004)], seg=9, x=.222, z=.022)
    for x in (-.22, .22): laco(M, x, h, yb + .004)
def machados(M, w, d, h):
    # (the two axes of who fells, crossed low, their edges out)
    for s in (-1, 1):
        a, b = (s * .405, .440), (-s * .445, .060); z = .012 * s; L = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-u[1] * s, u[0] * s); at = lambda t, o, z=z: (a[0] + u[0] * t + n[0] * o, a[1] + u[1] * t + n[1] * o, z)
        with cor(veio(MADEIRA if s > 0 else (126, 84, 50))): tubo(M, 'x-cor', [at(L * t, o) for t, o in ((-.045, -.004), (.06, 0), (.30, .008), (.62, .004), (.90, -.010), (1.0, -.022))], .0135, seg=8, rs=[.0125, .0140, .0128, .0125, .0142, .0165])
        # (the head: thick at the eye, thin at an edge that spreads)
        for q in (-1, 1):
            f = lambda k, v, q=q: at(-.030 + (.075 * k) + (.5 - k) * -.10 * v ** 1.8 * 1.0 * 1.0 if False else -.004 + (k - .5) * (.052 + .110 * v ** 1.7), .012 + .125 * v, z + q * (.0165 * (1 - v) ** .8 + .0008))
            G = lamina(M, 'metal', f if (q * s) > 0 else (lambda k, v, f=f: f(1 - k, v)), 4, 4)
        for k in (0, 1):
            f = lambda v, q, k=k: at(-.004 + (k - .5) * (.052 + .110 * v ** 1.7), .012 + .125 * v, z + (q - .5) * 2 * (.0165 * (1 - v) ** .8 + .0008)); lamina(M, 'metal', f if (k == 0) == (s > 0) else (lambda v, q, f=f: f(v, 1 - q)), 4, 1)
        torno(M, 'metal', [(-.030, .0215), (-.026, .0235), (.026, .0235), (.030, .0215)], seg=8, x=at(-.004, 0)[0], y=at(-.004, 0)[1], z=z, rot=Matrix.Rotation(math.atan2(u[1], u[0]) - math.pi / 2, 4, 'Z'), oval=.8)
        laco(M, s * .44, h, .452, z=z)
    with cor(CORDA):
        for q in (-1, 1): tubo(M, 'x-cor', [(-.020, .245 + .006 * q, .030), (0, .252 + .010 * q, .034), (.020, .259 + .004 * q, .030)], .0045, seg=5)
def pele(M, w, d, h):
    # (the hide of the hunt drawn tight on a frame of poles to dry, its cords, lighter where it was scraped)
    X, Y0, Y1 = w * .465, .030, h - .055
    for a, b, k in (((-X - .02, Y0 + .012, 0), (X + .025, Y0, 0), 0), ((-X - .025, Y1, 0), (X + .02, Y1 + .010, 0), 1), ((-X, Y0 - .025, .012), (-X + .010, Y1 + .04, .012), 2), ((X, Y0 - .025, .012), (X - .008, Y1 + .042, .012), 3)):
        with cor(veio((132, 94, 58) if k % 2 else (118, 82, 50))): tubo(M, 'x-cor', curva([a, tuple((a[i] + b[i]) / 2 + (.004 if i < 2 else 0) for i in range(3)), b], 5), .0135, seg=7, rs=[.0145, .0138, .0130, .0125, .0110])
    for sx in (-1, 1):
        for y in (Y0, Y1):
            with cor(CORDA): tubo(M, 'x-cor', arco_pts((sx * X, y, .006), .023, .3, .3 + TAU * .98, 7), .0042, seg=4 if not M.lod else 6); tubo(M, 'x-cor', [(sx * X - .02, y - .02, .022), (sx * X + .02, y + .02, .022)], .0045, seg=4 if not M.lod else 6)
    cy = (Y0 + Y1) / 2; hw, hh = X - .055, (Y1 - Y0) / 2 - .035
    def raio(a):   # (its outline: four legs to the corners, the neck and the tail short)
        c, s = math.cos(a), math.sin(a); p = 0
        for t0, kk, wd in ((.50, 1.0, .20), (math.pi - .50, 1.0, .20), (math.pi + .50, 1.0, .20), (-.50, 1.0, .20), (0, .52, .16), (math.pi, .36, .10)): q = math.atan2(math.sin(a - t0), math.cos(a - t0)); p = max(p, kk * math.exp(-(q / wd) ** 2))
        base = 1 / math.sqrt((c / (hw * .74)) ** 2 + (s / (hh * .80)) ** 2); canto = min(hw / max(1e-6, abs(c)), hh / max(1e-6, abs(s))); return base + (canto - base) * p * .96
    n = 40 if not M.lod else 20
    def f(u, v): a = u * TAU; r = raio(a) * v; return (math.cos(a) * r, cy + math.sin(a) * r, .010 - .012 * math.sin(v * math.pi) + .004 * math.sin(a * 6) * v)
    def tom(p):
        x, y = p[0] / hw, (p[1] - cy) / hh; r = math.hypot(x, y * .8); q = mix((206, 162, 112), (138, 88, 50), min(1, r * 1.05) ** 1.6); q = mix(q, (104, 62, 36), .5 * max(0, 1 - abs(y) * 5) * (abs(x) < .8)); return mul(q, .90 + .16 * manchas((p[0], p[1], 0), 26))
    with cor(tom): lamina(M, 'x-cor', lambda u, v: f(1 - u, v), n, 4, both=False) if False else lamina(M, 'x-cor', f, n, 4)
    pts = [i / 12 for i in range(12)] + [.0796, .4204, .5796, .9204]
    for t in pts:
        a = t * TAU; r = raio(a); p = (math.cos(a) * r, cy + math.sin(a) * r, .010); c, s = math.cos(a), math.sin(a); L = min((X) / max(1e-6, abs(c)), ((Y1 - cy)) / max(1e-6, abs(s))); q = (c * L, cy + s * L, .008)
        if L - r > .008:
            with cor(CORDA): tubo(M, 'x-cor', [p, q], .0024, seg=4, caps=False)
    for x in (-.22, .22): laco(M, x, h, Y1 + .010)
def picareta(M, w, d, h):
    # (the pick hung by its head, and the basket of the last ore: stone with the green of copper, the rust of iron)
    cx = -.20
    with cor(veio(MADEIRA)): tubo(M, 'x-cor', [(cx, .490, 0), (cx + .003, .30, 0), (cx - .004, .13, 0), (cx - .002, .004, 0)], .0155, seg=8, rs=[.0165, .0145, .0145, .0175])
    P = [(cx + .285 * t, .462 - .105 * abs(t) ** 1.9, 0) for t in (-1, -.72, -.42, -.12, .12, .42, .72, 1)]
    tubo(M, 'metal', P, .02, seg=6, rs=[.0022, .0115, .0175, .0235, .0235, .0175, .0125, .0060], oval=.8)
    x0 = .27; yb = .045; pf = [(0, .088), (.02, .104), (.075, .121), (.13, .134), (.175, .143)]
    tram = lambda p: mix((186, 142, 84), (124, 86, 46), .5 + .5 * math.sin(math.atan2(p[2], p[0] - x0) * 16) * math.sin(p[1] * 210))
    with cor(tram): torno(M, 'x-cor', [(yb + a, b) for a, b in pf], seg=16, x=x0, z=.0, oval=.52, sharp=80, cap1=False); torno(M, 'x-cor', [(yb + .175, .137), (yb + .11, .122)], seg=16, x=x0, oval=.52, cap0=False, cap1=False)
    with cor((150, 108, 60)): tubo(M, 'x-cor', [(x0 + .141 * math.cos(TAU * k / 14), yb + .176, .073 * math.sin(TAU * k / 14)) for k in range(14)], .0085, seg=5 if not M.lod else 6, closed=True); tubo(M, 'x-cor', curva([(x0 - .137, yb + .165, 0), (x0 - .125, yb + .32, 0), (x0 - .03, h - .046, 0), (x0 + .03, h - .046, 0), (x0 + .125, yb + .32, 0), (x0 + .137, yb + .165, 0)], 11), .0078, seg=6)
    rr = R(41)
    for i in range(9 if not M.lod else 6):
        a = i * 2.4; r = .020 + .085 * math.sqrt((i + .5) / 9); k = rr.uniform(.028, .042); c = ((122, 116, 108), (96, 124, 104), (146, 92, 60))[i % 3]
        with cor(lambda p, c=c: mix(c, (92, 88, 84), manchas(p, 60))): ovo(M, 'x-cor', x0 + math.cos(a) * r, yb + .172 + rr.uniform(0, .018), math.sin(a) * r * .5, k, k * .74, k * .8, seg=6 if not M.lod else 10, nv=3 if not M.lod else 4)
    laco(M, cx - .02, h, .470); laco(M, x0 - .05, h, h - .046)
def forja(M, w, d, h):
    # (the tongs, the sledge, the apron burned by sparks)
    for s in (-1, 1): tubo(M, 'metal', curva([(-.33 + s * .012, h - .040, .006 * s), (-.33 + s * .030, .34, .006 * s), (-.33 + s * .007, .178, .006 * s), (-.33 - s * .034, .110, .004 * s), (-.33 - s * .012, .030, 0)], 10), .0085, seg=7, rs=[.0062, .0070, .0078, .0086, .0094, .0104, .0110, .0100, .0092, .0072])
    torno(M, 'metal', [(-.013, .0100), (-.010, .0128), (.010, .0128), (.013, .0100)], seg=8, x=-.33, y=.178, rot=Matrix.Rotation(math.pi / 2, 4, 'X'))
    with cor(veio(MADEIRA)): tubo(M, 'x-cor', [(-.03, .470, 0), (-.03, .27, 0), (-.034, .02, 0)], .0145, seg=8, rs=[.0150, .0135, .0165])
    caixa(M, 'metal', (-.118, .392, -.036), (.058, .464, .036), ch=.012)
    laco(M, -.33, h, h - .046); laco(M, -.03, h, .468)
    larg = lambda v: (.062 + .040 * min(1, v * 4)) if v < .26 else .102 + .034 * (v - .26) / .74
    def f(u, v): x = (u - .5) * 2 * larg(v); return (.315 + x, h - .035 - v * (h - .055), .012 + .010 * math.sin(u * 9 + v * 2) * v + .012 * math.sin(u * math.pi))
    def tom(p): k = manchas((p[0], p[1], 0), 34); q = mix((122, 74, 44), (88, 52, 32), k); return mix(q, (40, 26, 20), .8 if hsh(round(p[0] * 62), round(p[1] * 62)) > .90 and p[1] < .30 else 0)
    with cor(tom): lamina(M, 'x-cor', lambda u, v: f(u, 1 - v), 8, 10, both=True) if False else lamina(M, 'x-cor', f, 8, 10, both=True)
    with cor((104, 66, 42)): tubo(M, 'x-cor', curva([(.255, h - .036, .012), (.275, h - .012, 0), (.315, h - .002, 0), (.355, h - .012, 0), (.375, h - .036, .012)], 7), .0050, seg=5 if not M.lod else 6); [tubo(M, 'x-cor', curva([(.315 + s * .101, h - .165, .012), (.315 + s * .118, h - .25, .022), (.315 + s * .108, h - .34, .026)], 5), .0042, seg=4 if not M.lod else 6) for s in (-1, 1)]
def potes(M, w, d, h):
    # (two boards of the potter: what is still raw above, grey and dull; what has been through the fire below)
    P = {'jarro': [(0, .024), (.012, .036), (.045, .043), (.080, .034), (.108, .018), (.125, .018), (.135, .026)], 'bojo': [(0, .026), (.020, .047), (.055, .054), (.085, .042), (.100, .030), (.110, .036)], 'tigela': [(0, .024), (.014, .030), (.045, .054), (.064, .060)], 'botija': [(0, .020), (.030, .040), (.070, .042), (.115, .020), (.150, .014), (.160, .021)]}
    for lin, (y, cru) in enumerate(((.300, 1), (.030, 0))):
        with cor(veio((146, 104, 64))): caixa(M, 'x-cor', (-w * .488, y - .020, -.078), (w * .488, y, .078), ch=.005)
        for i, nome in enumerate(('jarro', 'tigela', 'bojo', 'botija', 'jarro') if cru else ('bojo', 'botija', 'jarro', 'tigela', 'bojo')):
            x = (i - 2) * .192 + .008 * ((i * 7) % 3 - 1); k = 1.12 + .07 * ((i * 5 + lin) % 3); q = P[nome]
            c = (lambda p, i=i: mul((150, 138, 122), .90 + .14 * manchas(p, 40))) if cru else (lambda p, i=i, y=y: mix((186, 98, 58), (112, 54, 38), max(0, manchas(p, 24) * 1.5 - .7) + (.75 if abs(p[1] - y - .062) < .0055 else 0)))
            with cor(c): torno(M, 'x-cor', [(y + a * k, b * k) for a, b in q], seg=9 if not M.lod else 11, x=x, sharp=75, cap0=False, cap1=False)
            if M.lod: continue
            with cor((74, 62, 54) if cru else (70, 34, 24)): torno(M, 'x-cor', [(y + q[-1][0] * k - .001, q[-1][1] * k * .95), (y + q[-1][0] * k - .018, 0)], seg=9 if not M.lod else 11, x=x, cap0=False, cap1=False)
    # (the two cords the boards hang by)
    for s in (-1, 1):
        for z in (-.066, .066):
            with cor(CORDA): tubo(M, 'x-cor', [(s * .455, .006, z), (s * .455, .300, z), (s * .441, h - .006, 0)], .0040, seg=5 if not M.lod else 6)
def lancas(M, w, d, h):
    # (the round shield of the watch, the people's colour on it, and the two spears behind)
    for s in (-1, 1):
        a, b = (-s * .470, .070, -.014 - .006 * s), (s * .400, .452, -.014 - .006 * s)
        with cor(veio((150, 108, 66))): tubo(M, 'x-cor', [a, b], .0105, seg=7)
        L = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-u[1], u[0]); at = lambda t, o: (b[0] + u[0] * t + n[0] * o, b[1] + u[1] * t + n[1] * o)
        for q in (-1, 1):
            f = lambda k, v, q=q: (*at(-.012 + .098 * v, (k - .5) * 2 * (.0085 + .0165 * math.sin(math.pi * min(1, v * 1.25 + .02)) if v < .8 else .0232 * (1 - v) / .2 * .62)), b[2] + q * .0055 * (1 - abs(2 * k - 1)) * (1 - v * .8)); lamina(M, 'metal', f if q > 0 else (lambda k, v, f=f: f(1 - k, v)), 2, 6)
    cy = .262; RR = .236; girar = Matrix.Rotation(math.pi / 2, 4, 'X')
    pf = [(.046, .040), (.040, .085), (.030, .135), (.017, .180), (.004, .214)]
    def tom(p): r = math.hypot(p[0], p[1] - cy); a = math.atan2(p[1] - cy, p[0]); return cinza(.98 if r < .150 else .80) if not (.150 < r < .163) else cinza(.42)
    with cor(tom): torno(M, 'tinto', [(-a, b) for a, b in pf[::-1]] if False else [(a, b) for a, b in pf[::-1]], seg=24, x=0, y=cy, z=0, rot=girar, cap0=False, cap1=False, sharp=89)
    with cor((104, 64, 40)): torno(M, 'x-cor', [(-.012, .214), (-.010, .232), (.004, RR), (.012, .228), (.008, .210)], seg=24, x=0, y=cy, z=0, rot=girar, cap0=False, cap1=False, sharp=60)
    torno(M, 'metal', [(.040, .054), (.050, .052), (.066, .036), (.078, .016), (.081, 0)], seg=14, x=0, y=cy, z=0, rot=girar, cap0=False, sharp=60)
    for i in range(8): a = TAU * i / 8 + .2; ovo(M, 'metal', math.cos(a) * .205, cy + math.sin(a) * .205, .016, .0085, .0085, .0060, seg=5 if not M.lod else 6, nv=3 if not M.lod else 4)
    laco(M, 0, h, cy + RR - .012, z=-.006); laco(M, -.44, h, .455, z=-.014) if False else None
    for s in (-1, 1): laco(M, s * .44 * .8, h, .43, z=-.016)
def balanca(M, w, d, h):
    # (the scales of who sells: the beam on its ring, two pans on their cords, three weights left in the lower one)
    g = -.045; L = .385; cy = h - .075
    with cor(veio(ESCURA)): tubo(M, 'x-cor', [(q * L * math.cos(g), cy + q * L * math.sin(g) + .010 * (1 - q * q), 0) for q in (-1, -.5, 0, .5, 1)], .011, seg=8, rs=[.0075, .0105, .0140, .0105, .0075])
    tubo(M, 'metal', [(0, cy + .012, 0), (0, cy + .034, 0)], .005, seg=6); tubo(M, 'metal', arco_pts((0, cy + .050, 0), .016, 0, TAU, 9)[:-1], .0038, seg=5 if not M.lod else 6, closed=True); laco(M, 0, h, cy + .054)
    for q in (-1, 1):
        x, y = q * L * math.cos(g), cy + q * L * math.sin(g); yb = y - .335
        torno(M, 'metal', [(yb, 0), (yb + .002, .040), (yb + .014, .078), (yb + .032, .098), (yb + .034, .096), (yb + .017, .074), (yb + .006, .036), (yb + .004, 0)], seg=16, x=x, cap0=False, cap1=False, sharp=60)
        with cor(CORDA):
            for k in range(3): a = k * TAU / 3 + .5 * q + .5; tubo(M, 'x-cor', [(x, y - .002, 0), (x + .096 * math.sin(a), yb + .033, .096 * math.cos(a))], .0024, seg=4, caps=False)
        ovo(M, 'metal', x, y - .004, 0, .0065, .0065, seg=6, nv=3 if not M.lod else 4)
        if q > 0:
            for i, (dx, dz, r) in enumerate(((-.030, .010, .021), (.020, -.022, .017), (.026, .026, .013))):
                with cor((112, 108, 104)): torno(M, 'x-cor', [(yb + .008, r), (yb + .010 + r * 1.2, r * .84), (yb + .012 + r * 1.35, r * .5), (yb + .014 + r * 1.7, r * .42)], seg=9, x=x + dx, z=dz)
def tabuas(M, w, d, h):
    # (the tools of who writes for the others: two pairs of waxed boards, open, nothing on them but the ruled wax; the reeds in their roll)
    for i, (x, g) in enumerate(((-.27, .05), (.045, -.04))):
        M.at(x, .245, 0, rz=g)
        for s in (-1, 1):
            a, b = (-.126, -.004) if s < 0 else (.004, .126)
            with cor(veio((126, 82, 46))):
                if M.lod: caixa(M, 'x-cor', (a, -.17, -.007), (b, .17, .001), ch=0)
                for lo, hi in () if M.lod else (((a, -.17, -.007), (b, -.150, .009)), ((a, .150, -.007), (b, .17, .009)), ((a, -.150, -.007), (a + .016, .150, .009)), ((b - .016, -.150, -.007), (b, .150, .009))): caixa(M, 'x-cor', lo, hi, ch=.003 if hi[1] - lo[1] > .1 else 0)
            with cor(lambda p: mul((52, 34, 28) if i else (66, 74, 48), 1.25 if abs(math.sin(p[1] * 96)) > .985 else .96 + .1 * manchas(p, 50))): caixa(M, 'x-cor', (a + .012, -.152, -.004), (b - .012, .152, .003), ch=0, bottom=False)
        with cor((104, 40, 30)):
            for y in (-.10, .10): tubo(M, 'x-cor', [(-.012, y, .010), (0, y, .014), (.012, y, .010)], .0040, seg=5 if not M.lod else 6)
        M.pop(); laco(M, -.22 if not i else 0, h, .405); 
        with cor(CORDA): tubo(M, 'x-cor', [(x + (0 if i else .05) * .4, .410, 0), (-.22 if not i else 0, .440, 0)], .0032, seg=4 if not M.lod else 6)
    # (the roll of cloth, its reeds and the knife that cuts them)
    f = lambda u, v: (.335 + (u - .5) * .165, h - .040 - v * .36, .006 + .006 * math.sin(u * 13) + .004 * math.sin(v * 7))
    with cor(lambda p: mix((186, 166, 126), (150, 128, 92), manchas(p, 30))): lamina(M, 'x-cor', f, 8, 3, both=True)
    with cor((112, 70, 44)): lamina(M, 'x-cor', lambda u, v: (.335 + (u - .5) * .168, .225 - v * .042, .016), 6, 1, both=True)
    for i in range(6):
        x = .275 + .024 * i; L = (.25, .22, .265, .21, .24, .17)[i]
        with cor((196, 166, 98) if i < 5 else (112, 108, 104)): tubo(M, 'x-cor', [(x, .165, .013), (x, .165 + L * .5, .014), (x + .002, .165 + L, .013)], .0050, seg=5, rs=[.0048, .0052, .0044 if i < 5 else .0018])
    with cor((150, 128, 92)): tubo(M, 'x-cor', [(.250, h - .038, 0), (.335, h - .030, 0), (.420, h - .038, 0)], .0075, seg=6)
    laco(M, .335, h, h - .030)
def incenso(M, w, d, h):
    # (the censer on its three chains, over the one low sprig that burns in it; a swag of dry branches to either side)
    y0 = .055; torno(M, 'metal', [(y0 - .045, .032), (y0 - .038, .036), (y0 - .022, .016), (y0, .030), (y0 + .030, .078), (y0 + .062, .092), (y0 + .074, .088), (y0 + .070, .080), (y0 + .040, .056), (y0 + .036, 0)], seg=16, cap1=False, sharp=55)
    with cor((118, 112, 106)): torno(M, 'x-cor', [(y0 + .044, .058), (y0 + .056, .034), (y0 + .060, 0)], seg=9, cap0=False)
    n = 10 if not M.lod else 5
    for k in range(3):
        a = k * TAU / 3 + .5; p0, p1 = (.090 * math.sin(a), y0 + .070, .090 * math.cos(a)), (0, h - .035, 0)
        for i in range(n): t = i / n; t1 = (i + .72) / n; q = lambda t: tuple(p0[j] + (p1[j] - p0[j]) * t for j in range(3)); tubo(M, 'metal', [q(t), q(t1)], .0034 if i % 2 else .0046, seg=4, caps=False)
    tubo(M, 'metal', arco_pts((0, h - .022, 0), .013, 0, TAU, 8)[:-1], .0036, seg=5 if not M.lod else 6, closed=True)
    rr = R(53)
    for s in (-1, 1):
        L = curva([(s * .115, h - .020, 0), (s * .22, h - .115, .012), (s * .34, h - .135, .014), (s * .455, h - .020, 0)], 12)
        with cor((112, 92, 58)): tubo(M, 'x-cor', L, .0056, seg=5)
        for i in range(22 if not M.lod else 11):
            t = (i + .5) / (22 if not M.lod else 11) * 11; j = min(10, int(t)); p = [L[j][q] + (L[j + 1][q] - L[j][q]) * (t - j) for q in range(3)]; a = rr.uniform(-.5, .5) + (0 if i % 2 else math.pi); g = .046 + .022 * rr.random(); c = ((118, 124, 82), (138, 138, 92), (96, 108, 74), (150, 132, 84))[i % 4]; vx, vy = math.sin(a) * g * .55, -abs(math.cos(a)) * g - .012
            f = lambda u, v, p=p, vx=vx, vy=vy, g=g: (p[0] + vx * v + (u - .5) * .024 * math.sin(math.pi * min(1, v * .92 + .06)), p[1] + vy * v, p[2] + .006 + .012 * math.sin(v * 3) + .004 * abs(2 * u - 1))
            with cor(c): lamina(M, 'x-cor', f, 2, 2 if not M.lod else 2)
        laco(M, s * .44, h, h - .022)
def cadinho(M, w, d, h):
    # (the goldsmith's: the small bellows, the two crucibles black with fire, the fine pincers, the blowpipe — never the gold)
    M.at(-.235, .275, 0, rz=.30)
    for z in (-.030, .030):
        with cor(veio((128, 84, 48))): M.push(Matrix.Rotation(math.pi / 2, 4, 'X')); prisma(M, 'x-cor', [(.118 * math.cos(t) * (1.0 if math.cos(t) < .2 else 1.12), .092 * math.sin(t)) for t in [TAU * k / 12 for k in range(12)]], -z - .006, -z + .006, ch=.003); M.pop()
    with cor(lambda p: mix((132, 74, 44), (76, 42, 28), .5 + .5 * math.cos(p[2] * 330))): torno(M, 'x-cor', [(-.026, .082), (-.014, .074), (0, .084), (.014, .074), (.026, .082)], seg=16, rot=Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Scale(1.18, 4, (1, 0, 0)), cap0=False, cap1=False, sharp=89)
    tubo(M, 'metal', [(.120, 0, 0), (.180, 0, 0), (.245, 0, 0)], .010, seg=7, rs=[.0165, .0105, .0062])
    for z in (-.030, .030):
        with cor(veio((112, 72, 42))): tubo(M, 'x-cor', [(-.105, 0, z), (-.200, .004, z * 1.12)], .0115, seg=7, rs=[.0125, .0105])
    M.pop(); laco(M, -.44, h, .340) if False else None
    with cor(CORDA): tubo(M, 'x-cor', curva([(-.415, .222, 0), (-.40, .40, 0), (-.225, h - .004, 0), (-.18, .40, 0), (-.140, .365, 0)], 9), .0034, seg=5 if not M.lod else 6)
    for i, (x, k) in enumerate(((.075, 1.0), (.215, .82))):
        with cor(lambda p: mix((134, 98, 76), (38, 30, 28), min(1, max(0, (p[1] - .10) * 9 + manchas(p, 40) * .7)))): torno(M, 'x-cor', [(.060, .020 * k), (.066, .034 * k), (.060 + .055 * k, .048 * k), (.060 + .100 * k, .050 * k), (.060 + .104 * k, .046 * k), (.060 + .070 * k, .038 * k), (.060 + .066 * k, 0)], seg=12, x=x, cap1=False, sharp=60)
        with cor(CORDA): tubo(M, 'x-cor', [(x - .049 * k, .060 + .070 * k, .004), (x - .030, .30, 0), (0 if not i else .22, h - .003, 0), (x + .030, .30, 0), (x + .049 * k, .060 + .070 * k, .004)], .0032, seg=5 if not M.lod else 6); tubo(M, 'x-cor', [(x + .0505 * k * math.cos(TAU * q / 12), .060 + .074 * k, .0505 * k * math.sin(TAU * q / 12)) for q in range(12)], .0032, seg=4 if not M.lod else 6, closed=True)
    for s in (-1, 1): tubo(M, 'metal', curva([(.345, h - .050, 0), (.345 + s * .020, .36, 0), (.345 + s * .009, .22, 0), (.345 + s * .002, .130, 0)], 7), .0042, seg=5, rs=[.0062, .0054, .0050, .0046, .0040, .0032, .0020])
    tubo(M, 'metal', [(.425, h - .055, 0), (.425, .16, 0), (.428, .118, .010)], .0046, seg=6); laco(M, .345, h, h - .054); laco(M, .425, h, h - .060)
def canecas(M, w, d, h):
    # (the taverner's row: five mugs by their handles, no two hung alike)
    for i, x in enumerate(PEGS):
        k = 1 + .07 * ((i * 3) % 4 - 1); g = (.42, .30, .50, .26, .38)[i]; ya = h - .012; M.at(x, ya, .012, ry=(.5, -.35, .2, -.6, .4)[i]); M.at(0, 0, 0, rz=g - math.pi / 2 + 1.10); ox, oy = .062 * k, -.070 * k - .020
        pf = [(0, .036), (.004, .043), (.020, .046), (.055, .041), (.100, .044), (.122, .047)]
        with cor(cinza(.98 - .05 * (i % 3))): torno(M, 'louca', [(oy - .062 * k + a * k, b * k) for a, b in pf], seg=11, x=-ox + .012, cap1=False, sharp=70); torno(M, 'louca', [(oy + .060 * k, .047 * k), (oy + .057 * k, .040 * k), (oy - .050 * k, .036 * k), (oy - .052 * k, 0)], seg=11, x=-ox + .012, cap0=False, cap1=False, sharp=60)
        with cor(cinza(.90)): tubo(M, 'louca', curva([(-ox + .050 * k, oy + .040 * k, 0), (-ox + .098 * k, oy + .046 * k, 0), (-ox + .108 * k, oy - .004 * k, 0), (-ox + .048 * k, oy - .034 * k, 0)], 7 if not M.lod else 4), .0085, seg=5, oval=.7)
        M.pop(); M.pop()
    with cor((150, 58, 40)): tubo(M, 'x-cor', curva([(-.49, h - .02, -.02), (-.33, h - .05, -.02), (-.11, h - .04, -.02), (.11, h - .052, -.02), (.33, h - .04, -.02), (.49, h - .02, -.02)], 10), .0034, seg=4 if not M.lod else 6)
def musica(M, w, d, h):
    # (the lyre and the frame drum)
    x0 = -.23
    with cor(lambda p: mix((150, 92, 50), (92, 52, 30), manchas(p, 22) + .3 * math.sin(p[0] * 90))): torno(M, 'x-cor', [(-.034, .066), (-.022, .102), (0, .116), (.020, .112), (.026, .100)], seg=16, x=x0, y=.150, rot=Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Scale(.86, 4, (0, 0, 1)), sharp=70, cap1=False)
    with cor((212, 178, 122)): torno(M, 'x-cor', [(.026, .100), (.030, .060), (.031, 0)], seg=16, x=x0, y=.150, rot=Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Scale(.86, 4, (0, 0, 1)), cap0=False)
    for s in (-1, 1):
        with cor(veio((118, 74, 42))): tubo(M, 'x-cor', curva([(x0 + s * .072, .215, .006), (x0 + s * .130, .300, .010), (x0 + s * .122, .400, .006), (x0 + s * .098, .480, 0), (x0 + s * .118, .520, -.004)], 10), .012, seg=7, rs=[.0150, .0145, .0138, .0130, .0125, .0120, .0118, .0110, .0095, .0065])
    with cor(veio((104, 62, 36))): tubo(M, 'x-cor', [(x0 - .150, .446, .004), (x0, .452, .004), (x0 + .150, .446, .004)], .0100, seg=8)
    with cor((236, 224, 190)):
        for i in range(7): t = (i - 3) / 3; tubo(M, 'x-cor', [(x0 + t * .062, .446, .016), (x0 + t * .036, .120, .038)], .0013, seg=3, caps=False)
    with cor((104, 62, 36)): caixa(M, 'x-cor', (x0 - .046, .112, .028), (x0 + .046, .124, .044), ch=.003)
    # the drum: a hoop of bent wood, a skin, the hand's dark on it, a ring of red round
    x1 = .205; y1 = .262; r = .205; g = Matrix.Rotation(math.pi / 2, 4, 'X')
    with cor(veio((160, 112, 66))): torno(M, 'x-cor', [(-.034, r - .008), (-.034, r), (.032, r), (.036, r - .005)], seg=22, x=x1, y=y1, rot=g, cap0=False, cap1=False, sharp=40)
    def tom(p): q = math.hypot(p[0] - x1, p[1] - y1); a = math.atan2(p[1] - y1, p[0] - x1); c = mix((226, 204, 162), (176, 140, 96), max(0, 1 - math.hypot(p[0] - x1 - .05, p[1] - y1 + .06) / .085)); return (156, 58, 40) if .150 < q < .172 else c
    with cor(tom): torno(M, 'x-cor', [(.036, r - .004), (.038, .173), (.038, .171), (.038, .151), (.038, .149), (.037, .08), (.037, 0)], seg=22, x=x1, y=y1, rot=g, cap0=False, sharp=89, flat=True) if not M.lod else torno(M, 'x-cor', [(.036, r - .004), (.038, .161), (.037, 0)], seg=22, x=x1, y=y1, rot=g, cap0=False, sharp=89)
    for i in range(6): a = TAU * i / 6 + .35; torno(M, 'metal', [(-.004, .012), (-.001, .017), (.002, .012)], seg=7, x=x1 + math.cos(a) * r, y=y1 + math.sin(a) * r, z=0, rot=Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Z'))
    laco(M, -.22, h, .448); laco(M, .22, h, y1 + r - .004)
def remos(M, w, d, h):
    # (the two oars of who goes to sea, crossed, and between them the coil of the ship with its hook)
    for s in (-1, 1):
        a, b = (-s * .470, .455), (s * .260, .165); L = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-u[1], u[0]); at = lambda t, o, z=0.0, a=a, u=u, n=n: (a[0] + u[0] * t + n[0] * o, a[1] + u[1] * t + n[1] * o, z)
        z = -.012 * s
        with cor(veio((158, 118, 74) if s > 0 else (142, 102, 62))): tubo(M, 'x-cor', [at(0, 0, z), at(.05, 0, z), at(.07, 0, z), at(L, 0, z)], .0115, seg=8, rs=[.0150, .0150, .0110, .0120])
        def pa(k, v, q, at=at, L=L, z=z): lw = .018 + .034 * math.sin(math.pi * min(.62, v * .72 + .08)); return at(L - .02 + .245 * v, (k - .5) * 2 * lw * (1 if v < .93 else .82), z + q * .0065 * (1 - .75 * abs(2 * k - 1)) * (1 - v * .4))
        for q in (-1, 1):
            f = lambda k, v, q=q: pa(k, v, q)
            with cor(lambda p, s=s: mix((158, 118, 74), (158, 60, 42), 1 if (p[0] * s) > .40 else 0) if (p[0] * s) > .27 else (150, 110, 68)): lamina(M, 'x-cor', f if q > 0 else (lambda k, v, f=f: f(1 - k, v)), 4, 8)
        laco(M, -s * .44, h, .440, z=z)
    # the coil
    for i in range(3 if not M.lod else 2):
        with cor(lambda p, i=i: mix((196, 164, 108), (132, 100, 58), .5 + .5 * math.sin(math.atan2(p[1] - .27, p[0]) * 34 + i))): tubo(M, 'x-cor', [(math.cos(TAU * k / 16) * (.099 + .008 * i), .285 + math.sin(TAU * k / 16) * (.129 + .005 * i), .024 + .013 * (i % 2) + .005 * i) for k in range(16)], .0112, seg=5, closed=True)
    with cor((190, 158, 102)): tubo(M, 'x-cor', curva([(-.030, .412, .046), (0, .380, .060), (.022, .425, .040), (0, h - .004, 0), (-.026, .430, .030)], 10), .0072, seg=6); tubo(M, 'x-cor', curva([(.10, .20, .040), (.115, .12, .040), (.108, .085, .036)], 5), .0072, seg=6)
    tubo(M, 'metal', curva([(.108, .092, .036), (.108, .058, .036), (.090, .022, .036), (.060, .022, .036), (.052, .050, .036)], 9), .0062, seg=7, rs=[.0072, .0072, .0072, .0070, .0068, .0062, .0054, .0042, .0020])
def carga(M, w, d, h):
    # (the porter's: the yoke of the shoulder with its two cords, and the coil with its hook)
    with cor(veio((150, 106, 62))): tubo(M, 'x-cor', curva([(-.480, .400, 0), (-.36, .432, 0), (-.15, .468, 0), (0, .455, .006), (.15, .468, 0), (.36, .432, 0), (.480, .400, 0)], 13), .017, seg=8, rs=[.0100, .0125, .0140, .0160, .0185, .0210, .0215, .0210, .0185, .0160, .0140, .0125, .0100])
    with cor((186, 150, 98)): tubo(M, 'x-cor', [(-.060, .458, .006), (0, .452, .010), (.060, .458, .006)], .027, seg=9, rs=[.0215, .0265, .0215])   # (the pad of the neck, worn)
    for s in (-1, 1):
        with cor(CORDA): tubo(M, 'x-cor', curva([(s * .455, .412, 0), (s * .452, .30, .004), (s * .420, .235, .008), (s * .452, .180, .008), (s * .484, .235, .008), (s * .454, .30, .006)], 11), .0052, seg=5 if not M.lod else 6)
        tubo(M, 'metal', curva([(s * .452, .182, .008), (s * .452, .140, .008), (s * .432, .108, .008), (s * .406, .118, .008), (s * .404, .142, .008)], 8), .0058, seg=6, rs=[.0065, .0065, .0065, .0064, .0060, .0052, .0040, .0018])
    for i in range(3 if not M.lod else 2):
        with cor(lambda p, i=i: mix((190, 158, 104), (126, 96, 56), .5 + .5 * math.sin(math.atan2(p[1] - .20, p[0]) * 34 + i))): tubo(M, 'x-cor', [(math.cos(TAU * k / 16) * (.113 + .008 * i), .190 + math.sin(TAU * k / 16) * (.143 + .005 * i), .010 + .013 * (i % 2) + .005 * i) for k in range(16)], .0114, seg=5, closed=True)
    with cor((180, 148, 94)): tubo(M, 'x-cor', curva([(-.018, .345, .034), (.004, .40, .038), (0, h - .004, 0), (.016, .40, .030), (.018, .345, .034)], 9), .0070, seg=6)
    for s in (-1, 1): laco(M, s * .22, h, .462)
def colheres(M, w, d, h):
    # (who cooks for others: the ladle, the sieve, the paddle of the bread, the spit and the pan, each on its peg)
    def cabo(x, y0, r=.0075, c=MADEIRA):
        with cor(veio(c)): tubo(M, 'x-cor', [(x, y0, 0), (x, (y0 + h) / 2, 0), (x, h - .016, 0)], r, seg=7, rs=[r * 1.1, r * .9, r * 1.25])
    x = PEGS[0]; cabo(x, .150)
    with cor(veio((120, 80, 46))): torno(M, 'x-cor', [(-.034, .010), (-.030, .032), (-.010, .050), (.004, .054), (.002, .048), (-.014, .036), (-.022, 0)], seg=12, x=x, y=.110, z=.006, rot=Matrix.Rotation(math.radians(68), 4, 'X'), cap1=False, sharp=70)
    x = PEGS[1]; cabo(x, .180, .0085, (150, 106, 62))
    with cor(lambda p: mix((196, 156, 92), (112, 78, 40), .5 + .5 * math.sin(p[0] * 330) * math.sin(p[1] * 330))): torno(M, 'x-cor', [(-.006, 0), (-.006, .080), (.012, .092), (.014, .088), (0, .076)], seg=16, x=x, y=.105, rot=Matrix.Rotation(math.pi / 2, 4, 'X'), cap1=False)
    with cor((150, 108, 60)): tubo(M, 'x-cor', [(x + .091 * math.cos(TAU * k / 16), .105 + .091 * math.sin(TAU * k / 16), .010) for k in range(16)], .0060, seg=5 if not M.lod else 6, closed=True)
    x = PEGS[2]; cabo(x, .235, .0100, (164, 122, 74))
    with cor(veio((172, 130, 80))): M.at(x, 0, 0, rx=-math.pi / 2) if False else None; caixa(M, 'x-cor', (x - .072, .020, -.007), (x + .072, .245, .007), ch=.006)
    x = PEGS[3]; tubo(M, 'metal', [(x, .030, 0), (x, .30, 0), (x, h - .020, 0)], .0050, seg=6, rs=[.0010, .0056, .0056]); tubo(M, 'metal', arco_pts((x, h - .018, 0), .013, 0, TAU, 8)[:-1], .0038, seg=5 if not M.lod else 6, closed=True)
    x = PEGS[4]; tubo(M, 'metal', [(x, .215, .004), (x, .36, .002), (x, h - .018, 0)], .0082, seg=6, oval=.6)
    with cor((60, 54, 50)): torno(M, 'metal', [(-.022, .066), (-.020, .082), (.012, .094), (.014, .091), (-.010, .078), (-.014, 0)], seg=18, x=x, y=.118, z=.006, rot=Matrix.Rotation(math.pi / 2, 4, 'X'), cap1=False, sharp=60)
    for x in PEGS: laco(M, x, h, h - .022, r=.0026)

# ------------------------------ what was gathered, a string a peg ------------------------------
def fio_conchas(M, w, d, h):
    # (the shells of the shore: a fan each, ribbed, cream and rose, on one cord)
    with cor(CORDA): tubo(M, 'x-cor', [(0, h - .003, 0), (.003, h * .5, -.004), (0, .03, 0)], .0026, seg=4 if not M.lod else 6)
    n = 7 if not M.lod else 6
    for i in range(n):
        y = h - .055 - (h - .116) * i / (n - 1); r = .036 + .006 * ((i * 5) % 3); s = 1 if i % 2 else -1; x0 = s * .006; g = s * (.35 + .1 * (i % 3)); c1, c2 = (((236, 222, 200), (196, 138, 112)), ((226, 204, 178), (168, 116, 92)), ((240, 232, 216), (204, 170, 138)))[i % 3]; c, sn = math.cos(g), math.sin(g)
        def f(u, v, y=y, r=r, x0=x0, c=c, sn=sn, s=s): a = -math.pi / 2 + (u - .5) * 2.35; q = r * v * (1 + .05 * math.cos(u * 40) * v); X, Y = math.cos(a) * q, math.sin(a) * q; return (x0 + X * c - Y * sn, y + X * sn + Y * c, .010 + .020 * math.sin(v * math.pi * .62) + .0022 * math.cos(u * 44) * v)
        tom = lambda p, y=y, x0=x0, r=r, c1=c1, c2=c2: mix(c1, c2, .5 + .5 * math.sin(math.hypot(p[0] - x0, p[1] - y) / r * 15))
        with cor(tom): lamina(M, 'x-cor', f, 12 if not M.lod else 6, 3, both=not M.lod)
def fio_ervas(M, w, d, h):
    # (three bunches of herbs, head down, one under the other: the grey, the dark, the one that flowers)
    with cor(CORDA): tubo(M, 'x-cor', [(0, h - .003, 0), (0, .19, 0)], .0026, seg=4 if not M.lod else 6)
    rr = R(61)
    for b, (y, c, fl) in enumerate(((h - .035, (134, 144, 112), None), (h - .195, (78, 98, 52), None), (h - .355, (104, 112, 64), (176, 140, 182)))):
        with cor((150, 58, 40) if b == 1 else CORDA): torno(M, 'x-cor', [(y - .012, .0085), (y - .006, .0105), (y, .0085)], seg=7 if not M.lod else 12, cap0=False, cap1=False)
        n = 7 if not M.lod else 5
        for k in range(n):
            a = TAU * k / n + rr.uniform(-.25, .25); q = .5 + .5 * rr.random(); x1, z1 = math.cos(a) * .046 * q, math.sin(a) * .030 * q; y1 = y - .165 + rr.uniform(0, .045); cc = mul(c, .84 + .3 * rr.random())
            with cor(cc): tubo(M, 'x-cor', [(0, y + .018, 0), (x1 * .35, y - .06, z1 * .35), (x1, y1 + .02, z1)], .0021, seg=3, caps=False)
            for j in range(3 if not M.lod else 1):
                t = (j + 1.2) / (4.2 if not M.lod else 2.2); px, py, pz = x1 * t * 1.05, y - .02 - (y - y1) * t, z1 * t * 1.05; s = 1 if (j + k) % 2 else -1; L = .032 - .004 * j
                f = lambda u, v, px=px, py=py, pz=pz, s=s, L=L, a=a: (px + math.cos(a + s * .9) * L * v * .75, py - L * v * .8 + .002 * u, pz + math.sin(a + s * .9) * L * v * .6 + (u - .5) * .016 * math.sin(math.pi * min(1, v * .9 + .08)))
                with cor(cc if not (fl and j == 2) else fl): lamina(M, 'x-cor', f, 1, 2, both=True)
def fio_frutas(M, w, d, h):
    # (slices of fruit and split figs drying: thin, curled, their seeds showing)
    with cor(CORDA): tubo(M, 'x-cor', [(0, h - .003, 0), (0, .02, 0)], .0024, seg=4 if not M.lod else 6)
    n = 10 if not M.lod else 7; rr = R(67)
    for i in range(n):
        y = h - .050 - (h - .085) * i / (n - 1); r = .030 + .008 * rr.random(); t = rr.uniform(-.5, .5); c1, c2 = (((214, 140, 60), (164, 84, 36)), ((186, 92, 62), (126, 52, 40)), ((222, 176, 96), (180, 118, 52)))[i % 3]
        M.push(Matrix.Translation((.003 * math.sin(i * 2), y, 0)) @ Matrix.Rotation(i * 1.3, 4, 'Y') @ Matrix.Rotation(math.radians(62) + t * .4, 4, 'X'))
        tom = lambda p, c1=c1, c2=c2, y=y, r=r: mix(c1, c2, 1 if hsh(round(p[0] * 300), round(p[2] * 300)) > .80 else .18)
        with cor(tom): torno(M, 'x-cor', [(-.0045, r * .90), (-.002, r), (.002, r * .97), (.0045, r * .86)] if not M.lod else [(-.003, r), (.003, r * .95)], seg=7)
        M.pop()
def colmeia(M, w, d, h):
    # (the little skep of who takes the honey, coil on coil of straw, its cord above)
    r0 = w * .46; H = h - .075; pf = [(0, .90), (.12, .98), (.30, 1.0), (.48, .94), (.66, .80), (.82, .56), (.94, .26), (1.0, .06)]; n = 9 if not M.lod else 6; L = []
    def rr_(t):
        for (a, b), (c, e) in zip(pf, pf[1:]):
            if t <= c: return b + (e - b) * (t - a) / (c - a)
        return pf[-1][1]
    for i in range(n): t0 = i / n; L += [(H * t0, r0 * rr_(t0) * .955), (H * (t0 + .5 / n), r0 * rr_(t0 + .5 / n) * 1.0 + .003)]
    L.append((H, r0 * .06))
    with cor(lambda p: mix((216, 176, 98), (146, 104, 48), .5 + .5 * math.sin(math.atan2(p[2], p[0]) * 26 + p[1] * 130))): torno(M, 'x-cor', L, seg=16, sharp=70)
    with cor((44, 30, 20)): M.at(0, H * .20, r0 * .985); torno(M, 'x-cor', [(0, .022), (.004, .020)], seg=9, rot=Matrix.Rotation(math.pi / 2, 4, 'X'), cap0=False); M.pop()
    laco(M, 0, h, H - .008, r=.0040)
def meada(M, w, d, h):
    # (one skein of the wool of the house, twisted on itself, tied: undyed, or of the colour its people has a vat of)
    n = 26 if not M.lod else 13; t = lambda k: TAU * k / n
    P = [(math.sin(t(k)) * .021 * (1 if math.cos(t(k)) < .75 else .8) + .006 * math.sin(t(k) * 3), h * .5 - .012 + math.cos(t(k)) * (h * .5 - .032), math.sin(t(k) * 2) * .012) for k in range(n)]
    with cor(lambda p: cinza(.74 + .26 * (.5 + .5 * math.sin(p[1] * 260 + math.atan2(p[2], p[0]) * 3)))): tubo(M, 'tinto', P, .019, seg=8, closed=True)
    with cor(cinza(.62)): tubo(M, 'tinto', [(-.045, h * .56, 0), (0, h * .555, .036), (.045, h * .56, 0)], .0066, seg=5); torno(M, 'tinto', [(h * .545, .042), (h * .560, .045), (h * .575, .042)], seg=10, oval=.72, cap0=False, cap1=False)
    laco(M, 0, h, h - .030, r=.0026)
def fio_peixes(M, w, d, h):
    # (three small fish split and dried on their cord: who lives by the water)
    with cor(CORDA): tubo(M, 'x-cor', [(0, h - .003, 0), (0, .10, 0)], .0026, seg=4 if not M.lod else 6)
    for i in range(3):
        y = h - .035 - i * .165; s = 1 if i % 2 else -1; L = .165; g = s * .10
        def f(u, v, y=y, g=g, L=L): lw = .034 * math.sin(math.pi * min(1, v * 1.18 + .08)) ** .8 if v < .80 else .010 + .11 * (v - .80); X = (u - .5) * 2 * lw; return (X + g * v * L, y - v * L, .008 + .010 * (1 - abs(2 * u - 1)) * (1 - v * .7) + .003 * math.sin(v * 9))
        with cor(lambda p, y=y: mix((186, 166, 132), (112, 100, 88), min(1, abs(p[0]) * 34) * .7 + .3 * manchas(p, 60))): lamina(M, 'x-cor', f, 4, 8, both=True)
        with cor((38, 32, 30)): ovo(M, 'x-cor', .012 * s + g * .1 * L, y - .022, .016, .0036, .0036, .002, seg=5 if not M.lod else 6, nv=3 if not M.lod else 4)

# ------------------------------ the shadow of a tool on the wall ------------------------------
# (years on one peg: the lime round it went dark with smoke and the wall behind it did not. What is left when its owner is out with it. A flat thing, its face to +Z)
SOMBRAS = {
    'enxada': [[(-.012, .10), (.012, .10), (.014, .80), (-.014, .80)], [(-.075, .015), (.080, .035), (.070, .125), (-.070, .115)]],
    'machado': [[(-.013, .02), (.013, .02), (.012, .62), (-.012, .62)], [(-.020, .49), (.115, .455), (.128, .53), (.115, .605), (-.020, .575)]],
    'picareta': [[(-.014, .02), (.014, .02), (.013, .62), (-.013, .62)], [(-.21, .515), (-.10, .572), (0, .588), (.10, .572), (.21, .515), (.10, .610), (0, .628), (-.10, .610)]],
    'foice': [[(-.014, .02), (.012, .02), (.016, .16), (-.012, .16)], [(-.012, .15), (.016, .15), (.085, .20), (.115, .29), (.080, .375), (-.015, .400), (.045, .345), (.070, .285), (.050, .225)]],
    'martelo': [[(-.012, .02), (.012, .02), (.011, .30), (-.011, .30)], [(-.075, .285), (.070, .285), (.074, .355), (-.075, .355)]],
    'lanca': [[(-.010, .02), (.010, .02), (.010, 1.18), (-.010, 1.18)], [(-.012, 1.17), (.012, 1.17), (.030, 1.24), (0, 1.36), (-.030, 1.24)]],
    'rede': [[(-.030, .52), (.030, .52), (.10, .36), (.135, .16), (.09, .03), (0, .01), (-.09, .04), (-.13, .18), (-.095, .37)]],
    'remo': [[(-.013, .36), (.013, .36), (.013, 1.30), (-.013, 1.30)], [(-.020, .37), (.020, .37), (.055, .28), (.058, .06), (.034, .015), (-.034, .015), (-.058, .06), (-.055, .28)]],
}
def sombra(nome):
    def fn(M, w, d, h):
        P = M.p('x-cor'); z = -d / 2 + .0012
        def poli(pts, k, c, dz):
            cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts); 
            with cor(c):
                q = [P.v(M.tp((cx + (x - cx) * k, cy + (y - cy) * k, z + dz)), M.tn((0, 0, 1)), (x, y)) for x, y in pts]; c0 = P.v(M.tp((cx, cy, z + dz)), M.tn((0, 0, 1)), (cx, cy)); [P.tri(c0, q[i], q[(i + 1) % len(q)]) for i in range(len(q))]
        for L in SOMBRAS[nome]: poli(L, 1.0, (222, 210, 184), 0)
    return fn
def caixa_da_sombra(nome): X = [p[0] for L in SOMBRAS[nome] for p in L]; Y = [p[1] for L in SOMBRAS[nome] for p in L]; return (round(2 * max(map(abs, X)) + .01, 3), .006, round(max(Y) + .01, 3))

# ------------------------------ what the floor says of the hour ------------------------------
def rolo_esteira(M, w, d, h):
    # (a mat of the night rolled up and tied: its spiral shows at the ends)
    r = h / 2 - .002; tr = lambda p: mix((204, 170, 104), (150, 114, 60), .5 + .5 * math.sin(p[0] * 150) * math.sin(math.atan2(p[2], p[1] - r) * 18))
    with cor(tr): torno(M, 'x-cor', [(-w * .485, r * .93), (-w * .47, r), (-w * .16, r * .985), (w * .15, r), (w * .47, r * .99), (w * .485, r * .92)], seg=14, y=r, rot=Matrix.Rotation(-math.pi / 2, 4, 'Z'), cap0=False, cap1=False)
    for s in (-1, 1):
        n = 22 if not M.lod else 13
        L = [(math.cos(k / n * TAU * 2.6) * (r * .94 * (1 - k / n) + .004), math.sin(k / n * TAU * 2.6) * (r * .94 * (1 - k / n) + .004)) for k in range(n + 1)]
        with cor((96, 68, 36)): torno(M, 'x-cor', [(0, r * .93), (.0005, 0)], seg=14, x=s * w * .478, y=r, rot=Matrix.Rotation(-s * math.pi / 2, 4, 'Z'), cap0=False)
        with cor((212, 178, 112)): tubo(M, 'x-cor', [(s * w * .484, r + b, a) for a, b in L], .0052, seg=3, caps=False)
    for x in (-w * .27, w * .25):
        with cor((132, 60, 42)): tubo(M, 'x-cor', [(x + .004 * math.sin(k), r + math.cos(TAU * k / 12) * (r + .001), math.sin(TAU * k / 12) * (r + .001)) for k in range(12)], .0052, chao=0.0, seg=4 if not M.lod else 6, closed=True); tubo(M, 'x-cor', [(x, h * .93, r * .55), (x + .02, h * .80, r * .86), (x + .012, h * .62, r * 1.0)], .0046, seg=4 if not M.lod else 6)
def manta(M, w, d, h):
    # (the blanket of the bed, folded in four with care, its stripe at the edge)
    for i in range(4):
        y = h * i / 4; k = 1 - .035 * (i % 2) - .01 * i
        with cor(lambda p, i=i: cinza((.93 if i % 2 else .84) + .07 * math.sin(p[0] * 240)) if abs(abs(p[0]) - w * .36) > .012 else ((168, 96, 76))): almofada(M, 'tinto', (-w * .49 * k, y, -d * .49 * k), (w * .49 * k, y + h * .27, d * .49 * k), e=.26, nu=14 if not M.lod else 6, nv=4)
def trouxa(M, w, d, h):
    # (what goes to the field and comes back: a cloth by its four ears, a stick's bread and an onion showing)
    with cor(lambda p: cinza(.74 + .26 * math.cos(math.atan2(p[2], p[0]) * 6) ** 2)): torno(M, 'tinto', [(0, w * .26), (h * .10, w * .40), (h * .32, w * .45), (h * .54, w * .37), (h * .68, w * .20), (h * .74, w * .11)], seg=16, oval=d / w, sharp=89, cap1=False)
    for i in range(4):
        g = i * math.pi / 2 + .6; c, s = math.cos(g), math.sin(g)
        with cor(cinza(.90 if i % 2 else .78)): lamina(M, 'tinto', lambda u, v, c=c, s=s: (c * v * w * .27 - s * (u - .5) * .08 * (1.05 - .8 * v), h * .72 + h * .25 * math.sin(v * 2.1), s * v * d * .27 + c * (u - .5) * .08 * (1.05 - .8 * v)), 2, 5, both=True)
    with cor(cinza(.62)): ovo(M, 'tinto', 0, h * .765, 0, w * .10, h * .085, seg=9, nv=4)

# ------------------------------ the children's, and what a day leaves by the door ------------------------------
def tigela(M, w, d, h):
    # (the smallest bowl of the house, a nick on its lip, its own line of dots)
    with cor(lambda p: cinza(.60 if abs(p[1] - h * .66) < h * .045 and math.sin(math.atan2(p[2], p[0]) * 14) > .1 else .97)): torno(M, 'louca', [(0, w * .24), (h * .10, w * .27), (h * .16, w * .24), (h * .42, w * .40), (h * .74, w * .475), (h * .98, w * .488)], seg=18, sharp=60, cap1=False)
    with cor(cinza(.82)): torno(M, 'louca', [(h * .98, w * .488), (h * .995, w * .468), (h * .80, w * .45), (h * .40, w * .34), (h * .22, 0)], seg=18, cap0=False, cap1=False, sharp=60)
def boneca(M, w, d, h):
    # (a doll of cloth: a knot for a head, two eyes of thread, a skirt that was a sleeve)
    with cor(lambda p: mix((168, 74, 54), (196, 156, 96), 1 if abs(math.sin(p[1] * 95)) > .93 else 0)): torno(M, 'x-cor', [(0, w * .34), (h * .02, w * .37), (h * .30, w * .24), (h * .48, w * .14), (h * .60, w * .16), (h * .66, w * .08)], seg=12, oval=.72, sharp=80)
    with cor(lambda p: (74, 48, 32) if p[1] > h * (.862 - .055 * abs(p[0]) / (w * .2)) or p[2] < -w * .02 else (214, 180, 136)): ovo(M, 'x-cor', 0, h * .795, 0, w * .20, h * .145, w * .18, seg=16, nv=10)
    with cor((36, 26, 24)): [ovo(M, 'x-cor', s * w * .068, h * .792, w * .170, .0028, .0034, .0016, seg=5, nv=3) for s in (-1, 1) if not M.lod]
    for s in (-1, 1):
        with cor((74, 48, 32)): tubo(M, 'x-cor', [(s * w * .17, h * .80, -w * .03), (s * w * .215, h * .70, -.002), (s * w * .20, h * .585, .006)], .009, seg=6, rs=[.0070, .0075, .0040])
        with cor((150, 58, 40)): tubo(M, 'x-cor', [(s * w * .206, h * .625, .003), (s * w * .202, h * .600, .005)], .0068, seg=6)
    for s in (-1, 1):
        with cor((196, 156, 96)): tubo(M, 'x-cor', [(s * w * .12, h * .60, 0), (s * w * .30, h * .50, .004), (s * w * .40, h * .40, .010)], .0085, seg=6, rs=[.0085, .0080, .0068])
def bicho(M, w, d, h):
    # (an animal of clay on four short legs, a horse to its owner: the maker's thumb on its flanks)
    c = lambda p: mix((186, 108, 68), (150, 82, 52), min(1, max(0, (h * .62 - p[1]) / (h * .5)))) if not (p[1] > h * .60 and p[0] > w * .16 and p[2] ** 2 < (w * .022) ** 2) else (226, 204, 168)
    with cor(c):
        torno(M, 'x-cor', [(-w * .33, w * .05), (-w * .30, w * .13), (-w * .10, w * .155), (w * .12, w * .145), (w * .24, w * .11), (w * .27, w * .04)], seg=11, y=h * .50, rot=Matrix.Rotation(-math.pi / 2, 4, 'Z'), sharp=89, oval=.82)
        tubo(M, 'x-cor', [(w * .18, h * .52, 0), (w * .28, h * .74, 0), (w * .30, h * .86, 0), (w * .42, h * .76, 0), (w * .47, h * .70, 0)], .02, seg=8, rs=[w * .10, w * .078, w * .072, w * .055, w * .036])
        for sx, sz in ((-.24, -1), (-.24, 1), (.18, -1), (.18, 1)): tubo(M, 'x-cor', [(w * sx, h * .46, sz * d * .20), (w * sx, 0, sz * d * .26)], .012, seg=7, rs=[w * .062, w * .044])
        for s in (-1, 1): ovo(M, 'x-cor', w * .275, h * .945, s * d * .10, w * .020, h * .055, w * .016, seg=5 if not M.lod else 6, nv=3 if not M.lod else 4)
        tubo(M, 'x-cor', [(-w * .32, h * .54, 0), (-w * .42, h * .44, 0), (-w * .44, h * .26, 0)], .009, seg=6, rs=[.0105, .0085, .0045])
def piao(M, w, d, h):
    # (the top of turned wood, two rings of colour, its string by it)
    M.at(0, w * .40, 0, rz=-1.12)
    with cor(lambda p: (166, 62, 42) if abs(p[1] - (p[0] * 0 + w * .52)) < .006 else (150, 106, 62)): torno(M, 'x-cor', [(-h * .42, .0015), (-h * .30, w * .10), (-h * .02, w * .34), (h * .12, w * .36), (h * .20, w * .28), (h * .22, w * .09), (h * .40, w * .07), (h * .42, 0)], seg=14, sharp=55)
    M.pop()
    with cor(CORDA): tubo(M, 'x-cor', curva([(-w * .38, .004, d * .10), (-w * .1, .004, d * .40), (w * .20, .004, d * .28), (w * .05, .004, d * .16), (w * .34, .004, d * .36), (w * .46, .004, d * .12)], 14), .0030, seg=4 if not M.lod else 6)
def barquinho(M, w, d, h):
    # (a little boat cut out of bark, its mast a straw, its sail a leaf)
    def f(u, v): a = u * 2 - 1; larg = d * .46 * (1 - abs(a) ** 2.3); t = (v - .5) * 2; return (a * w * .48, h * .20 * (abs(t) ** 1.8) + h * .02 + h * .10 * abs(a) ** 3, t * larg)
    with cor(lambda p: mix((128, 84, 48), (90, 56, 34), manchas(p, 70))): lamina(M, 'x-cor', lambda u, v: f(u, 1 - v), 12, 6, both=True)
    with cor((190, 154, 90)): tubo(M, 'x-cor', [(0, h * .04, 0), (.002, h * .97, 0)], .0030, seg=5 if not M.lod else 6)
    with cor(lambda p: mix((122, 138, 74), (168, 160, 92), abs(p[2]) * 18)): lamina(M, 'x-cor', lambda u, v: (.004 + .020 * math.sin(v * math.pi) , h * (.32 + .60 * v), (u - .5) * d * 1.0 * math.sin(math.pi * min(1, v * .86 + .10))), 4, 6, both=True)
def faixas(M, w, d, h):
    # (the swaddling of the baby drying: three long bands over a cord)
    for i, x in enumerate((-w * .30, 0, w * .29)):
        lw = w * .115; L = h * (.92, .80, .87)[i]
        for s in (0, 1): 
            with cor(lambda p, i=i: mul((232, 222, 200) if i != 1 else (222, 206, 176), .93 + .07 * math.sin(p[1] * 300))): lamina(M, 'x-cor', lambda u, v, x=x, L=L, s=s: (x + (u - .5) * 2 * lw + .006 * math.sin(v * 5 + i), h - .006 - v * L * (1 if s else .72), (.010 if s else -.010) * min(1, v * 9) + .007 * math.sin(u * 7 + v * 4)), 4, 6, both=True)
    with cor(CORDA): tubo(M, 'x-cor', curva([(-w * .49, h - .002, 0), (0, h - .008, 0), (w * .49, h - .002, 0)], 7), .0032, seg=5 if not M.lod else 6)
def pano_cru(M, w, d, h):
    # (a cloth of no colour: the house in mourning hangs it by the door)
    with cor(lambda p: mul((206, 196, 172), .90 + .08 * math.sin(p[0] * 70) + .05 * manchas(p, 20))): lamina(M, 'x-cor', lambda u, v: ((u - .5) * w * (.72 + .24 * v), h - .012 - v * (h - .016) + .012 * abs(2 * u - 1) * (1 - v), .010 + .020 * math.sin(u * 14) * (.3 + .7 * v)), 14, 8, both=True)
    with cor(CORDA): tubo(M, 'x-cor', [(-w * .37, h - .008, 0), (0, h - .001, 0), (w * .37, h - .008, 0)], .0036, seg=5 if not M.lod else 6)
def ramo(tipo):
    def fn(M, w, d, h):
        rr = R({'oliveira': 71, 'cipreste': 73, 'festa': 79}[tipo]); g1, g2, haste = {'oliveira': ((112, 126, 84), (150, 156, 118), (118, 92, 58)), 'cipreste': ((44, 66, 42), (62, 84, 50), (96, 66, 42)), 'festa': ((92, 122, 52), (134, 152, 66), (118, 88, 52))}[tipo]
        L = curva([(0, h - .004, 0), (.012, h * .62, .010), (-.008, h * .32, .012), (.004, h * .08, .008)], 9)
        with cor(haste): tubo(M, 'x-cor', L, .0050, seg=6, rs=[.0070 - .0005 * i for i in range(9)])
        n = {'oliveira': 26, 'cipreste': 30, 'festa': 22}[tipo] // (2 if M.lod else 1)
        for i in range(n):
            t = .06 + .92 * i / (n - 1); q = t * 8; j = min(7, int(q)); p = [L[j][k] + (L[j + 1][k] - L[j][k]) * (q - j) for k in range(3)]; s = 1 if i % 2 else -1; z = rr.uniform(-.4, .8); g = .052 if tipo == 'oliveira' else (.050 + .030 * math.sin(t * math.pi)) if tipo == 'cipreste' else .058; lw = {'oliveira': .0072, 'cipreste': .0105, 'festa': .0150}[tipo] * (1.4 if M.lod else 1)
            f = lambda u, v, p=p, s=s, z=z, g=g, lw=lw: (p[0] + s * g * v * .82, p[1] - g * v * .62, p[2] + z * g * v * .6 + .004 + (u - .5) * .004 + 0 * lw) if False else (p[0] + s * g * v * .82 + (u - .5) * 2 * lw * math.sin(math.pi * min(1, v * .90 + .06)) * .55, p[1] - g * v * .62 + s * (u - .5) * 2 * lw * math.sin(math.pi * min(1, v * .90 + .06)), p[2] + z * g * v * .6 + .004)
            with cor(mix(g1, g2, rr.random())): lamina(M, 'x-cor', f, 1, 3, both=True)
            if tipo == 'oliveira' and i % 5 == 2 and not M.lod:
                with cor((62, 66, 40)): ovo(M, 'x-cor', p[0] + s * .020, p[1] - .020, p[2] + .010, .0068, .0088, seg=6, nv=4)
            if tipo == 'festa' and i % 3 == 1:
                with cor(((196, 60, 44), (226, 170, 60), (232, 222, 200))[(i // 3) % 3]): ovo(M, 'x-cor', p[0] + s * .034, p[1] - .018, p[2] + .018, .0130, .0115, seg=7 if not M.lod else 10, nv=4)
        if tipo == 'festa':
            for s in (-1, 1):
                with cor((176, 58, 42)): lamina(M, 'x-cor', lambda u, v, s=s: (s * (.012 + .050 * v) + (u - .5) * .016, h - .022 - v * .15, .016 + .010 * math.sin(v * 7)), 1, 6, both=True)
        with cor(CORDA): torno(M, 'x-cor', [(h - .030, .0090), (h - .020, .0110), (h - .010, .0090)], seg=8 if not M.lod else 12, cap0=False, cap1=False)
    return fn
def fita(M, w, d, h):
    # (a ribbon of combed wool, twisted, its two ends loose: the birth of a girl, by a Greek door)
    n = 20 if not M.lod else 10
    with cor(lambda p: mul((236, 226, 206), .86 + .14 * math.sin(p[1] * 210 + p[0] * 80))): tubo(M, 'x-cor', [(math.sin(TAU * k / n) * w * .34, h * .72 + math.cos(TAU * k / n) * h * .25, .010 * math.sin(TAU * k / n * 2)) for k in range(n)], .0105, seg=7, closed=True); [tubo(M, 'x-cor', curva([(s * .006, h * .475, .006), (s * w * .16, h * .30, .012), (s * w * .10, h * .15, .010), (s * w * .24, h * .02, .008)], 8), .0085, seg=6, rs=[.0085, .0090, .0092, .0090, .0086, .0080, .0070, .0045]) for s in (-1, 1)]
    with cor((168, 66, 48)): torno(M, 'x-cor', [(h * .455, .0155), (h * .475, .0185), (h * .495, .0155)], seg=9 if not M.lod else 12, cap0=False, cap1=False)
def bula(M, w, d, h):
    # (the round purse a child of a Roman house wears till it is grown: of leather, by its cord — never of gold here)
    with cor(CORDA): tubo(M, 'x-cor', curva([(-.008, h * .36, 0), (-w * .34, h * .68, 0), (0, h - .003, 0), (w * .34, h * .68, 0), (.008, h * .36, 0)], 12), .0028, seg=5 if not M.lod else 6)
    with cor(lambda p: mix((132, 82, 48), (92, 54, 32), manchas(p, 80))): torno(M, 'x-cor', [(-.011, 0), (-.009, w * .26), (-.002, w * .35), (.002, w * .35), (.009, w * .26), (.012, 0)], seg=14, y=h * .19, rot=Matrix.Rotation(math.pi / 2, 4, 'X'), cap0=False, cap1=False, sharp=60); tubo(M, 'x-cor', [(0, h * .30, 0), (0, h * .38, 0)], .0070, seg=7)
def taca(tipo):
    # (the plain cups of a Greek wall, before the noble ones come: by its peg — its handle's hollow at the middle of its top)
    def fn(M, w, d, h):
        q = {'alta': ([(0, .026), (.004, .029), (.012, .012), (.022, .012), (.028, .032), (.045, .050), (.070, .058), (.088, .060)], .060), 'funda': ([(0, .030), (.008, .033), (.018, .040), (.050, .058), (.090, .066), (.114, .066)], .066), 'crianca': ([(0, .022), (.016, .034), (.040, .038), (.058, .030), (.068, .025), (.080, .029)], .029)}[tipo]; pf, r = q; H = pf[-1][0]; g = .42
        M.at(0, h - .0175, 0, rz=g); ox, oy = -r - .030, -H * (.92 if tipo != 'alta' else 1.15); lab = oy + H
        with cor(cinza(.98)): torno(M, 'louca', [(oy + a, b) for a, b in pf], seg=14, x=ox, cap1=False, sharp=70); torno(M, 'louca', [(oy + H, r), (oy + H - .003, r * .92), (oy + H * .5, r * .78), (oy + H * .38, 0)], seg=14, x=ox, cap0=False, cap1=False, sharp=60)
        meio = next(b0 + (b1 - b0) * (H * .5 - a0) / (a1 - a0) for (a0, b0), (a1, b1) in zip(pf, pf[1:]) if a0 <= H * .5 <= a1)
        with cor(cinza(.90)): tubo(M, 'louca', curva([(ox + r * .95, lab - .008, 0), (-.017, max(lab, 0) * .5 + .004, 0), (-.002, .0125, 0), (.0135, .002, 0), (.009, -.024, 0), (ox + meio * .95, oy + H * .5, 0)], 11), .0068, seg=6, oval=.75)
        M.pop()
    return fn

# ------------------------------ the same pot, the same blanket, in four ages ------------------------------
def pote(idade):
    # (0 new, the slip bright; 1 its foot blackened by the fire; 2 a crack sewn with cord and pitch; 3 its lip gone, the mended belly, soot to the shoulder)
    def fn(M, w, d, h):
        h = .26   # (the four of them one pot; the last one's chipped lip stands over it)
        pf = [(0, .24), (.04, .33), (.12, .41), (.22, .462), (.32, .485), (.42, .49), (.53, .468), (.635, .420), (.645, .414), (.690, .384), (.700, .377), (.78, .30), (.86, .26), (.95, .30), (1.0, .335)]; k = w / 1.0; f = idade
        def tom(p):
            y = p[1] / h; q = mix((188, 104, 64), (166, 86, 52), manchas(p, 9))
            if .640 < y < .695 and f < 3: q = mix(q, (222, 196, 152), .85 - .2 * f)
            s = (f * .23 + .02 - y) * 3.2 + (manchas(p, 13) - .5) * .5 if f else 0; return mix(q, (46, 35, 31), min(.86, max(0, s)))
        with cor(tom): torno(M, 'x-cor', [(a * h, b * k) for a, b in pf], seg=18, cap1=False, sharp=80)
        with cor((58, 34, 26)): torno(M, 'x-cor', [(h, .335 * k), (h * .86, .240 * k), (h * .80, 0)], seg=18, cap0=False, cap1=False)
        if f >= 2:
            # (the crack: a line of black pitch down its belly, sewn over with four stitches)
            raio = lambda y: next(b0 + (b1 - b0) * (y - a0) / (a1 - a0) for (a0, b0), (a1, b1) in zip(pf, pf[1:]) if a0 <= y <= a1) * k; fio = lambda y, s=0, o=0: (math.sin(.55 + .22 * math.sin(y * 12) + s) * (raio(y) + o), y * h, math.cos(.55 + .22 * math.sin(y * 12) + s) * (raio(y) + o))
            with cor((30, 24, 22)): tubo(M, 'x-cor', [fio(.24 + .083 * i) for i in range(7)], .0032, seg=3, caps=False)
            with cor((206, 176, 122)):
                for i in range(3): y = .32 + .15 * i; tubo(M, 'x-cor', [fio(y + s * .022, s * .10, .0015) for s in (-1, 0, 1)], .0031, seg=3, caps=False)
        if f == 3:
            # (its spoon, a gourd's half on a stick, leaning in its mouth)
            with cor(veio((150, 104, 62))): tubo(M, 'x-cor', [(-.020, h * .80, .012), (-.066, h * 1.04, .004), (-.082, h * 1.10, 0)], .0062, seg=5, rs=[.0062, .0056, .0066])
    return fn
def cobertor(idade):
    # (0 whole, its stripes sharp; 1 faded where it is folded; 2 a patch of another cloth; 3 three patches, a border gone, thin)
    def fn(M, w, d, h):
        R1 = [(-.22, .10, .10, .08, (196, 150, 96)), (.20, -.16, .085, .10, (150, 158, 148)), (.02, .26, .075, .06, (178, 104, 82))][: (0, 0, 1, 3)[idade]]
        def tom(p):
            x, z = p[0] / w, p[2] / d; q = .92 + .06 * math.sin(p[0] * 260); c = cinza(q)
            if any(abs(abs(x) - b) < .018 for b in (.40, .345)): c = (140 + 24 * idade, 74 + 30 * idade, 60 + 30 * idade)
            if idade: c = mix(c, cinza(.99), .35 * idade / 3 * (1 if abs(z) < .06 or abs(x) < .03 else .3))
            for cx, cz, lx, lz, k in R1:
                if abs(x - cx) < lx and abs(z - cz) < lz: c = (60, 46, 40) if (abs(abs(x - cx) - lx) < .012 or abs(abs(z - cz) - lz) < .014) and hsh(round(x * 60), round(z * 60)) > .35 else k
            return c
        n = 30 if not M.lod else 10
        with cor(tom): lamina(M, 'tinto', lambda u, v: ((u - .5) * w * (.985 - .02 * math.sin(v * 9) * idade / 3), .010 + (h - .018) * (.35 + .35 * math.sin(u * 7 + v * 3) * math.sin(v * 5 + 1) + .25 * math.sin(u * 13)) * .7, (.5 - v) * d * .985), n, 12 if not M.lod else 6)
    return fn

TABLE = [(k, w, d, h, f, 'pende') for k, w, d, h, f in (
    ('sinal-molhos', 1.02, 0.12, 0.54, molhos), ('sinal-rede', 1.00, 0.14, 0.56, rede), ('sinal-serra', 0.92, 0.08, 0.54, serra), ('sinal-machados', 1.09, 0.10, 0.55, machados),
    ('sinal-pele', 0.96, 0.07, 0.55, pele), ('sinal-picareta', 0.98, 0.17, 0.53, picareta), ('sinal-forja', 0.92, 0.10, 0.54, forja), ('sinal-potes', 1.00, 0.18, 0.55, potes),
    ('sinal-lancas', 1.04, 0.20, 0.55, lancas), ('sinal-balanca', 0.98, 0.21, 0.52, balanca), ('sinal-tabuas', 0.86, 0.06, 0.48, tabuas), ('sinal-incenso', 0.98, 0.20, 0.54, incenso),
    ('sinal-cadinho', 0.92, 0.12, 0.53, cadinho), ('sinal-canecas', 1.07, 0.17, 0.26, canecas), ('sinal-musica', 0.84, 0.10, 0.56, musica), ('sinal-remos', 1.02, 0.14, 0.54, remos),
    ('sinal-carga', 1.00, 0.10, 0.54, carga), ('sinal-colheres', 1.08, 0.08, 0.53, colheres),
    ('casa-fio-conchas', 0.13, 0.07, 0.53, fio_conchas), ('casa-fio-pimentas', 0.14, 0.10, 0.50, pimentas), ('casa-fio-ervas', 0.15, 0.10, 0.54, fio_ervas), ('casa-fio-frutas', 0.09, 0.09, 0.52, fio_frutas),
    ('casa-fio-cebolas', 0.14, 0.10, 0.52, cebolas), ('casa-fio-peixes', 0.10, 0.05, 0.54, fio_peixes), ('casa-colmeia', 0.21, 0.21, 0.32, colmeia), ('casa-meada', 0.10, 0.10, 0.46, meada),
    ('faixas', 0.50, 0.06, 0.62, faixas), ('pano-cru', 0.46, 0.07, 0.72, pano_cru), ('ramo-oliveira', 0.15, 0.10, 0.46, ramo('oliveira')), ('cipreste', 0.17, 0.10, 0.535, ramo('cipreste')), ('ramo-festa', 0.18, 0.11, 0.48, ramo('festa')),
    ('fita-la', 0.14, 0.05, 0.40, fita), ('bula', 0.07, 0.03, 0.16, bula), ('taca-alta', 0.26, 0.14, 0.20, taca('alta')), ('taca-funda', 0.31, 0.15, 0.18, taca('funda')), ('taca-crianca', 0.17, 0.09, 0.13, taca('crianca')))] + [
    ('rolo-esteira', 0.74, 0.17, 0.17, rolo_esteira, 'base'), ('casa-manta', 0.46, 0.34, 0.12, manta, 'base'), ('casa-trouxa', 0.30, 0.26, 0.24, trouxa, 'base'),
    ('tigela-crianca', 0.11, 0.11, 0.05, tigela, 'base'), ('boneca', 0.13, 0.07, 0.22, boneca, 'base'), ('bicho-barro', 0.15, 0.08, 0.12, bicho, 'base'), ('piao', 0.09, 0.09, 0.08, piao, 'base'), ('barquinho', 0.18, 0.08, 0.13, barquinho, 'base')] + [
    (f'casa-pote-{i + 1}', 0.26, 0.26, 0.26 if i < 3 else 0.29, pote(i), 'base') for i in range(4)] + [(f'casa-cobertor-{i + 1}', 1.10, 0.80, 0.05, cobertor(i), 'base') for i in range(4)] + [
    (f'casa-sombra-{k}', *caixa_da_sombra(k), sombra(k), 'parede') for k in sorted(SOMBRAS)]
GRANDES = {t[0] for t in TABLE if t[0].startswith('sinal-')} | {'casa-fio-ervas', 'casa-fio-pimentas', 'casa-fio-cebolas', 'casa-fio-conchas', 'casa-cobertor-1', 'casa-cobertor-2', 'casa-cobertor-3', 'casa-cobertor-4', 'casa-manta', 'ramo-festa'}
