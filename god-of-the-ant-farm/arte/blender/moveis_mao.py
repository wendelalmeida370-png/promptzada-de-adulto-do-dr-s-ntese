# moveis_mao: the shapes made by hand (the interiors 3, the wave B, the front B5 — D-1542) — what the houses of ordinary people are
# furnished with is not planed, turned true or cut square: the clay is smoothed with the palm, the stone is as it was found, the board keeps
# the side the bark was on. These are the solids of that hand, over moveis_forma.py's (the same frame, parts, UV and rules):
#   bloco_mole   a block of clay or of lime over mud, its edges round and its faces a little out of true: a bench, a kerb, a platform;
#   seixo        a stone of the field: round from the river, or broken, its faces flat;
#   prancha      a board whose long sides follow the tree, thicker where it was; galho — a branch, crooked, for a leg, a bar, a peg;
#   vaso         a pot off the wheel or off the hand: never quite round, its mouth a little to one side; asa — its handle;
#   trama        a mat of reeds: the strands going over and under one another, its border bound; cesta — a basket, its rounds seen;
#   corda, no    a cord and its knot; cinza — a bed of ash with its embers; faixa — a band of paint round a pot.
# And the soot (fuma): what a fire has blackened over the years — the mouth of an oven, the stones round the embers, the side of the
# wall over a brazier — is said by the piece as spheres of it, and goes into the light the piece gives itself (sujo, called by moveis.py after
# bake_ao), so a hearth is black where it burns and clean where nothing reached: the same in every house, of the same stuff.
# Nothing by chance: every wave and every knock comes from the seed the piece gives.
import math, random
from mathutils import Vector
from moveis_forma import caixa, tabua, torno, cilindro, tubo, curva, lamina, brasas, tora, ovo, TAU

def onda(seed, amp=1.0, f=1.0):
    """a slow wave of space, from the seed: the hand's unevenness — smooth, the same at the same place"""
    r = random.Random(seed * 9973 + 17); K = [(r.uniform(-1, 1) * 9 * f, r.uniform(-1, 1) * 9 * f, r.uniform(-1, 1) * 9 * f, r.uniform(0, TAU), 1 / (1 + 0.4 * k)) for k in range(4)]; t = sum(k[4] for k in K)
    return lambda x, y, z: amp * sum(w * math.sin(a * x + b * y + c * z + p) for a, b, c, p, w in K) / t

def fuma(M, x, y, z, r, k=0.6, ey=1.0):
    """soot round a point, r far, k of its light gone at the middle (ey: how much taller than wide it goes — smoke climbs)"""
    p = M.tp((x, y, z)); M.__dict__.setdefault('fuligem', []).append((p[0], p[1], p[2], r, k, ey))

def mancha(M, part, x, z, r, y, k=0.85, rz=None, seg=14, torta=0.1, seed=0):
    """what a fire leaves on the floor or the board it burns on: a thin round of the same stuff, black at its middle, clean at its edge"""
    rz = rz or r; w = onda(seed + 91, torta, 0.4); f = lambda t: 1 + w(math.cos(t), 0, math.sin(t)); lamina(M, part, lambda u, v: (x + r * v * f(TAU * (u % 1)) * math.cos(TAU * u), y + 0.0015 * (1 - v), z + rz * v * f(TAU * (u % 1)) * math.sin(TAU * u)), seg, 3, uvs=(1.2, 0.3)); fuma(M, x, y, z, max(r, rz) * 0.98, k)

def sujo(M):
    """the piece's soot into its own light: after bake_ao"""
    F = M.__dict__.get('fuligem')
    if not F: return
    for q in M.parts.values():
        if q.name in ('brasa',): continue
        for i, p in enumerate(q.P):
            a = 1.0
            for x, y, z, r, k, ey in F:
                dy = p[1] - y; d = math.sqrt((p[0] - x) ** 2 + (dy / ey if dy > 0 else dy) ** 2 + (p[2] - z) ** 2) / r
                if d < 1: s = 1 - d; a *= 1 - k * s * s * (3 - 2 * s)
            q.C[i] = max(0.05, q.C[i] * a)

CASAS = ('moveis_lar', 'moveis_guarda', 'moveis_morada', 'moveis_povo')  # (the modules drawn by this hand)
def cabe(M, w, d):
    """what the hand left a finger outside its rectangle on the plan (a rubbed corner, a handle, a stick) brought back into it, side by side, the anchors
    with it; a piece within it is not touched. Nothing goes under the floor"""
    P = [p for q in M.parts.values() for p in q.P]
    if not P: return
    k = {}
    for a, m in ((0, w / 2), (2, d / 2)): lo, hi = min(p[a] for p in P), max(p[a] for p in P); k[a] = (m / -lo if lo < -m - 0.0005 else 1.0, m / hi if hi > m + 0.0005 else 1.0)
    baixo = min(p[1] for p in P) < 0
    if min(min(v) for v in k.values()) >= 1.0 and not baixo: return
    f = lambda v, a: v * k[a][0 if v < 0 else 1]
    for q in M.parts.values(): q.P = [(f(p[0], 0), max(0.0, p[1]), f(p[2], 2)) for p in q.P]
    for a in M.anc: a['x'], a['z'] = round(f(a['x'], 0), 3), round(f(a['z'], 2), 3)

# ------------------------------ the block smoothed by hand ------------------------------
def bloco_mole(M, part, lo, hi, r=0.04, n=(3, 2, 3), amp=0.006, seed=0, faces='xXYzZ', arco=2, f=1.0):
    """a block of clay from lo to hi, its edges rounded r wide, its faces going in and out amp: n cells over each side besides the round of the edges
    (arco cells of it); faces: the ones made (x, X the left and right, y, Y the under and the top, z, Z the back and the front)"""
    if M.lod > 0: n = tuple(max(1, k // 2) for k in n); arco = 1; amp = 0.0
    P = M.p(part); w = onda(seed, amp, f); sz = [hi[a] - lo[a] for a in range(3)]; r = min(r, min(sz) * 0.49)
    def eixo(a):  # (the cuts along an axis: the edge's round, the flat, the edge's round)
        e = [r * (1 - math.cos(math.pi / 2 * k / arco)) for k in range(arco + 1)]
        return [lo[a] + v for v in e] + [lo[a] + r + (sz[a] - 2 * r) * k / n[a] for k in range(1, n[a])] + [hi[a] - v for v in reversed(e)]
    E = [eixo(a) for a in range(3)]
    def ponto(q):
        c = [min(max(q[a], lo[a] + r), hi[a] - r) for a in range(3)]; d = Vector([q[a] - c[a] for a in range(3)]); L = d.length
        u = d / L if L > 1e-9 else Vector((0, 1, 0)); p = Vector(c) + u * r; k = w(*p) if q[1] > lo[1] + 1e-6 else 0.0
        return p + u * (k - abs(amp)), u
    def nor(q, u):  # (the face's normal bent by the wave)
        if amp == 0: return u
        e = 0.01; g = Vector((w(q[0] + e, q[1], q[2]) - w(q[0] - e, q[1], q[2]), w(q[0], q[1] + e, q[2]) - w(q[0], q[1] - e, q[2]), w(q[0], q[1], q[2] + e) - w(q[0], q[1], q[2] - e))) / (2 * e)
        g = g - u * g.dot(u); return (u - g * 1.6).normalized()
    for key, a, s in (('x', 0, -1), ('X', 0, 1), ('y', 1, -1), ('Y', 1, 1), ('z', 2, -1), ('Z', 2, 1)):
        if key not in faces: continue
        b1, b2 = [q for q in range(3) if q != a]; A, B = E[b1], E[b2]; ids = []
        for v in B:
            row = []
            for u in A:
                q = [0, 0, 0]; q[a] = hi[a] if s > 0 else lo[a]; q[b1] = u; q[b2] = v; p, nn = ponto(q)
                if a == 1 and s < 0: p.y = lo[1]
                p.y = max(p.y, lo[1]); p = Vector([min(max(p[k], lo[k]), hi[k]) for k in range(3)])
                uv = (p[0] - lo[0], p[2] - lo[2]) if a == 1 else ((p[0] - lo[0]) if a == 2 else (p[2] - lo[2]), p[1] - lo[1])
                row.append(P.v(M.tp(p), M.tn(nor(p, nn)), uv))
            ids.append(row)
        for j in range(len(B) - 1):
            for i in range(len(A) - 1): P.quad(ids[j][i], ids[j][i + 1], ids[j + 1][i + 1], ids[j + 1][i])

# ------------------------------ the stone of the field ------------------------------
def seixo(M, part, c, raio, seed=0, seg=9, nv=5, bruto=0.12, chao=True, quebrada=False):
    """a stone round c, raio (rx, ry, rz): rolled by a river, or broken (quebrada: its faces flat, each its own light); its foot on the floor (chao)"""
    if M.lod > 0: seg, nv = max(5, seg // 2 + 1), max(3, nv // 2 + 1)
    P = M.p(part); rnd = random.Random(seed * 131 + 7); w = onda(seed + 3, bruto, 0.18); gir = rnd.uniform(0, TAU); G = []
    planos = [Vector((math.cos(t) * math.cos(e), math.sin(e), math.sin(t) * math.cos(e))) for t, e in ((rnd.uniform(0, TAU), rnd.uniform(-0.5, 1.3)) for _ in range(5))]; corte = [rnd.uniform(0.7, 0.9) for _ in planos]
    for j in range(nv + 1):
        th = -math.pi / 2 + math.pi * j / nv; row = []
        for i in range(seg + 1):
            t = gir + TAU * (i % seg) / seg; u = Vector((math.cos(th) * math.cos(t), math.sin(th), math.cos(th) * math.sin(t))); k = 1 + w(u.x * 3, u.y * 3, u.z * 3)
            for q, h in zip(planos, corte):
                d = (u * k).dot(q)
                if d > h: k *= h / d
            p = Vector((c[0] + u.x * k * raio[0], c[1] + u.y * k * raio[1], c[2] + u.z * k * raio[2]))
            if chao and p.y < 0.0: p.y = 0.0
            row.append(p)
        G.append(row)
    def nn(j, i):
        a = G[j][(i - 1) % seg]; b = G[j][(i + 1) % seg]; e = G[max(0, j - 1)][i]; f = G[min(nv, j + 1)][i]; v = (f - e).cross(b - a)
        o = Vector((G[j][i].x - c[0], G[j][i].y - c[1], G[j][i].z - c[2]))
        if v.length < 1e-9: return o.normalized() if o.length else Vector((0, 1, 0))
        v.normalize(); return v if v.dot(o) >= 0 else -v
    R = max(raio)
    if quebrada:
        for j in range(nv):
            for i in range(seg):
                T = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]
                for tri in ((0, 1, 2), (0, 2, 3)):
                    a, b, e = (T[k] for k in tri); n = (b - a).cross(e - a)
                    if n.length < 1e-9: continue
                    n.normalize(); o = (a + b + e) / 3 - Vector(c); n = n if n.dot(o) >= 0 else -n
                    m = [(n * 0.65 + nn(j + (k > 1), (i + (k in (1, 2))) % seg) * 0.35).normalized() for k in tri]
                    P.tri(*[P.v(M.tp(p), M.tn(q), (p.x + p.z * 0.5, p.y + p.z * 0.5)) for p, q in zip((a, b, e), m)])
        return
    ids = [[P.v(M.tp(G[j][i]), M.tn(nn(j, i % seg)), (R * TAU * i / seg, R * math.pi * j / nv)) for i in range(seg + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(seg): P.quad(ids[j][i], ids[j][i + 1], ids[j + 1][i + 1], ids[j + 1][i])

# ------------------------------ the board that keeps its bark ------------------------------
def prancha(M, part, a, b, larg, esp, seed=0, viva=0.012, n=7, vira=0.0, ch=0.006, lados=(1, 1)):
    """a board from a to b (the middle of its top, along its length), larg wide and esp thick: its long sides wander as the tree did (viva; lados: which of
    the two — the other sawn true), its top a hair dished by use, its edge rounded; vira: how far it is warped"""
    if M.lod > 0: n = max(2, n // 2); viva *= 0.6
    P = M.p(part); A, B = Vector(a), Vector(b); D = B - A; L = D.length; t = D / L; s = Vector((0, 1, 0)).cross(t).normalized(); up = t.cross(s).normalized(); rnd = random.Random(seed * 77 + 5)
    f1, f2, p1, p2 = rnd.uniform(1.2, 2.4), rnd.uniform(1.2, 2.4), rnd.uniform(0, TAU), rnd.uniform(0, TAU)
    lado = lambda u, q: larg / 2 - ((viva * (0.5 + 0.5 * math.sin(TAU * f1 * u + p1)) + viva * 0.4 * (0.5 + 0.5 * math.sin(TAU * f1 * 2.7 * u + p2))) if lados[0 if q < 0 else 1] else 0) - (0 if q < 0 else 0)
    perfil = [(-1, -esp + ch, -1, -0.4), (-1, -ch, -1, 0.3), (-1 + ch / larg * 2, 0.0, -0.3, 1), (0, -0.0025, 0, 1), (1 - ch / larg * 2, 0.0, 0.3, 1), (1, -ch, 1, 0.3), (1, -esp + ch, 1, -0.4)] if M.lod == 0 else [(-1, -esp, -1, 0), (-1, 0, -0.6, 0.8), (1, 0, 0.6, 0.8), (1, -esp, 1, 0)]
    rows = []
    for k in range(n + 1):
        u = k / n; c = A + D * u + up * (vira * math.sin(math.pi * u)); row = []
        for e, y, ns, nu in perfil:
            w = lado(u, e); p = c + s * (w * e) + up * y; row.append(P.v(M.tp(p), M.tn(s * ns + up * nu), ((e + 1) * larg / 2, L * u)))
        rows.append(row)
    for k in range(n):
        for i in range(len(perfil) - 1): P.quad(rows[k][i], rows[k][i + 1], rows[k + 1][i + 1], rows[k + 1][i])
    # (its underside, and its two sawn ends)
    for k in range(n):
        q = [P.v(M.tp(A + D * (kk / n) + up * (vira * math.sin(math.pi * kk / n) - esp) + s * (lado(kk / n, e) * e * 0.985)), M.tn(-up), ((e + 1) * larg / 2, L * kk / n)) for kk, e in ((k, -1), (k, 1), (k + 1, 1), (k + 1, -1))]; P.quad(*q)
    for u, sg in ((0.0, -1), (1.0, 1)):
        c = A + D * u; q = [P.v(M.tp(c + s * (lado(u, e) * e) + up * y), M.tn(t * sg), ((e + 1) * larg / 2, y)) for e, y in ((-1, -esp), (1, -esp), (1, 0), (-1, 0))]; P.quad(*q)

def galho(M, part, a, b, r, seed=0, n=5, torto=0.02, seg=7, ponta=0.85, chao=0.0):
    """a branch from a to b, round r at its foot and thinner at its end (ponta), crooked by torto"""
    rnd = random.Random(seed * 53 + 11); A, B = Vector(a), Vector(b); D = B - A; e1 = D.cross(Vector((0.31, 0.72, 0.62))).normalized(); e2 = D.cross(e1).normalized(); p1, p2 = rnd.uniform(0, TAU), rnd.uniform(0, TAU); pts = []; rs = []
    for k in range(n):
        u = k / (n - 1); m = math.sin(math.pi * u) * torto; q = A + D * u + e1 * (m * math.sin(4 * u + p1)) + e2 * (m * math.cos(5 * u + p2)); pts.append(tuple(q)); rs.append(r * (1 + (ponta - 1) * u) * (1 + 0.06 * math.sin(9 * u + p1)))
    tubo(M, part, pts, r, seg=seg, rs=rs, chao=chao)

# ------------------------------ pots ------------------------------
def vaso(M, part, perfil, x=0.0, z=0.0, y=0.0, seg=14, torta=0.0, oval=1.0, gira=0.0, inclina=0.0, dentro=None, fundo=0.05, sharp=70):
    """a pot: perfil [(y, r), ...] from its foot to its lip, off the round by oval, its mouth to one side by torta (metres at the lip), leaning by inclina (radians, about its foot, to the side gira says); dentro: the part
    its inside is seen in down to `fundo` below the lip (None: closed by a lid)"""
    M.at(x, y, z, ry=gira, rz=inclina); h = perfil[-1][0]
    def anel(q, t0, t1):  # (a stack of the profile, each ring moved aside as the mouth is)
        torno(M, q, t0, seg=seg, oval=oval, sharp=sharp, cap0=t1, cap1=False)
    P0 = len(M.p(part).P); anel(part, perfil, True)
    if dentro:
        r = perfil[-1][1]; q = M.p(dentro); Q0 = len(q.P); torno(M, dentro, [(h, r * 0.97), (h - fundo * 0.4, r * 0.8), (h - fundo, r * 0.86), (h - fundo, 0.0001)], seg=seg, oval=oval, sharp=60, cap0=False, cap1=False)
        if torta: inclinado(M, q, Q0, torta, h)
    if torta: inclinado(M, M.p(part), P0, torta, h, ate=(len(M.p(part).P) if dentro != part else None))
    M.pop()

def inclinado(M, q, i0, torta, h, ate=None):
    """the points of a part from i0 on moved aside as they rise: a mouth not over its foot"""
    inv = M.M.inverted()
    for i in range(i0, len(q.P) if ate is None else ate):
        p = inv @ Vector((*q.P[i], 1.0)); k = max(0.0, p.y / h); p.x += torta * k * k; g = M.M @ p; q.P[i] = (g.x, g.y, g.z)

def asa(M, part, pts, r=0.011, n=6, seg=5, oval=0.7):
    """a handle: a strap of clay along the points"""
    tubo(M, part, curva(pts, n if M.lod == 0 else 4), r, seg=seg if M.lod == 0 else 4, oval=oval, chao=None)

def faixa(M, part, perfil, y0, y1, x=0.0, z=0.0, seg=14, fora=0.0012, oval=1.0, base=0.0):
    """a band of paint round a pot between two heights: a hair proud of its profile"""
    def r(y):
        for (a, ra), (b, rb) in zip(perfil, perfil[1:]):
            if min(a, b) <= y <= max(a, b) and a != b: return ra + (rb - ra) * (y - a) / (b - a)
        return perfil[-1][1]
    k = 3 if M.lod == 0 else 2; torno(M, part, [(base + y0 + (y1 - y0) * i / (k - 1), r(y0 + (y1 - y0) * i / (k - 1)) + fora) for i in range(k)], seg=seg, x=x, z=z, cap0=False, cap1=False, oval=oval, sharp=89)

def aro_palha(M, x, z, r, h=0.05, y=0.0, part='palha'):
    """the ring of twisted straw a round-footed pot stands in"""
    s = h / 2; tubo(M, part, [(x + math.cos(TAU * k / 12) * r, y + s, z + math.sin(TAU * k / 12) * r) for k in range(12)], s, seg=6, closed=True, chao=None)

# ------------------------------ reeds ------------------------------
def trama(M, part, x0, x1, z0, z1, y, esp=0.012, nu=10, nv=10, ondas=6, amp=0.0035, borda='pano2', bl=0.022, solta=0.0, seed=0):
    """a mat of reeds lying on y: strands over and under one another (ondas across it, amp high), its border bound with a strip (borda, bl wide); solta:
    how far a corner has curled up"""
    g = lambda u, v: y + esp + amp * math.sin(TAU * ondas * u + (math.pi if int(v * ondas * 2) % 2 else 0)) * (1 if M.lod == 0 else 0) + solta * max(0.0, (u + v - 1.72) / 0.28) ** 2
    lamina(M, part, lambda u, v: (x0 + (x1 - x0) * u, g(u, v), z1 - (z1 - z0) * v), nu, nv, uvs=(x1 - x0, z1 - z0))
    if borda is None: return
    for (a, b, c, d) in ((x0, z0, x1, z0), (x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1)):
        k = 5 if M.lod == 0 else 2; pts = []
        for i in range(k + 1):
            u = i / k; px, pz = a + (c - a) * u, b + (d - b) * u; uu, vv = (px - x0) / (x1 - x0), (z1 - pz) / (z1 - z0); pts.append((px, y + esp * 0.55 + solta * max(0.0, (uu + vv - 1.72) / 0.28) ** 2, pz))
        tubo(M, borda, pts, esp * 0.62, seg=5, oval=1.0, chao=None)

def cesta(M, x, z, r, h, y=0.0, seg=14, voltas=7, boca=1.12, part='palha', faixa_em=None, aberta=True, dentro='palha', oval=1.0):
    """a basket: its rounds one over another, each a swell of the wall; wider at its mouth by boca; faixa_em: the rounds of a dyed reed (part pintura)"""
    v = voltas if M.lod == 0 else 3; seg = seg if M.lod == 0 else 10; raio = lambda t: r * (0.80 + (boca - 0.80) * math.sin(math.pi / 2 * min(1.0, t * 1.15)))
    for k in range(v):
        y0, y1 = h * k / v, h * (k + 1) / v; q = 'pintura' if faixa_em and k in faixa_em and M.lod == 0 else part; r0, r1 = raio(k / v), raio((k + 1) / v)
        torno(M, q, [(y + y0, r0 - 0.004), (y + (y0 + y1) / 2, (r0 + r1) / 2 + 0.006), (y + y1, r1 - 0.004)] if M.lod == 0 else [(y + y0, r0), (y + y1, r1)], seg=seg, x=x, z=z, cap0=k == 0, cap1=False, sharp=89, oval=oval, flat=False)
    tubo(M, part, [(x + math.cos(TAU * k / 12) * raio(1.0), y + h, z + math.sin(TAU * k / 12) * raio(1.0) * oval) for k in range(12)], 0.009, seg=5, closed=True, chao=None)
    if aberta: torno(M, dentro, [(y + h, raio(1.0) - 0.008), (y + h * 0.45, raio(0.45) - 0.012), (y + h * 0.45, 0.0001)], seg=seg, x=x, z=z, cap0=False, cap1=False, oval=oval)

# ------------------------------ cords ------------------------------
def corda(M, pts, r=0.006, n=8, part='corda', seg=5, reta=False):
    """a cord along the points: of bast or tow, grey and dull — of straw it was a wire of gold by the fire (L-2959o)"""
    tubo(M, part, pts if reta else curva(pts, n if M.lod == 0 else 4), r * 1.25, seg=seg if M.lod == 0 else 4, chao=None)

def no(M, x, y, z, r=0.012, part='corda'): ovo(M, part, x, y, z, r, r * 0.85, seg=6, nv=4)

# ------------------------------ the bed of a fire ------------------------------
def cinza(M, x0, x1, z0, z1, y, seed=0, h=0.035, brasa=0.55, n=6, redonda=False):
    """the ash of a hearth and, in the middle of it, its embers (brasa: how much of the bed they take); redonda: a round bed, in a round hearth"""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; w, d = (x1 - x0) / 2, (z1 - z0) / 2
    if redonda:
        for q, k, y0, hh, s in (('reboco', 1.0, y, h, seed), ('brasa', brasa, y + h * 0.5, h * 1.1, seed + 1)):
            f = onda(s, 0.35, 1.6); lamina(M, q, lambda u, v: (cx + w * k * v * math.cos(TAU * u), y0 + hh * (1 - v * v) * (0.8 + f(v * math.cos(TAU * (u % 1)), 0, v * math.sin(TAU * (u % 1)))), cz + d * k * v * math.sin(TAU * u)), 14 if q == 'reboco' else 10, 3)
        return
    brasas(M, 'reboco', x0, x1, z0, z1, y, h, seed=seed, n=n); w, d = w * brasa, d * brasa
    brasas(M, 'brasa', cx - w, cx + w, cz - d, cz + d, y + h * 0.45, h * 1.15, seed=seed + 1, n=n)

def estrela(M, x, z, y, L, r, n=5, seed=0, dentro=0.05, a0=0.4, sobe=0.03, abre=TAU):
    """sticks with their heads together in the fire and their tails out of it, pushed in as they burn"""
    rnd = random.Random(seed * 19 + 3)
    for k in range(n):
        a = a0 + abre * k / n + rnd.uniform(-0.18, 0.18); l = L * rnd.uniform(0.82, 1.0); rr = r * rnd.uniform(0.8, 1.1); c, s = math.cos(a), math.sin(a)
        tora(M, 'madeira2', (x + c * dentro, y + sobe + rr, z + s * dentro), (x + c * l, y + rr, z + s * l), rr, seg=6, seed=seed + k, cerne='madeira')
