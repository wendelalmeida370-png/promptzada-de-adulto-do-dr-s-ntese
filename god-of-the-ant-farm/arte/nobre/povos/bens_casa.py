# bens_casa: the goods of a house of power, the pack every people shares (js/nobre-bens.js; the moneys, each its own group, are in
# bens.py): the sealed bag, the metals, the jewels, the ivory, the jars of price — 'metais'; the cloth, the fur, the feathers, what
# people sleep and dress in — 'panos'; the standards and the cloaks — 'estandarte'; what a people writes on — 'escrita'.
# Each is the twin of a thing of the workshop (arte/blender/deco_poder.py): inside its box, its foot at 0. What the world colours — a
# metal by the good it is, a cloth by who wears it — is a model of its own, painted neutral (.72 of the light); the rest keeps its own.
#   python povos/bens_casa.py metais ver   |   python povos/bens_casa.py pacote          (the drafts: NOBRE_RASCUNHO)
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
from scipy.interpolate import CubicSpline, PchipInterpolator
import bens as B, forma as f, motivos as mo, tinta as t
from banca import Des, T, FINO, TAM, assa, faces_altas
from forma import TAU, Malha, junta, passo
from atelie import Atelie
from bens import Monte, Coisa, RNG, acima, pe_disco, poe, tom, tubo_leve

A = Atelie('bens', Q0=dict(a=56, n=58, o=70)); feito = A.feito; S2 = (1, -1); n_ = lambda k, m=4: max(m, int(k / FINO)); F32 = np.float32


# ------------------------------ what they share ------------------------------
def liso(P, n):
    """A profile [(r, y)] drawn smooth, n points along it."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, s[-1], n); return np.stack([PchipInterpolator(s, P[:, i])(q) for i in (0, 1)], 1)
def via(P, n): P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(s, P)(np.linspace(0, s[-1], n))
def corda(C, r, volta=.010, fios=3, lados=20, **k):
    """A cord along C, its strands twisted."""
    C = np.asarray(C, float); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); th = np.arange(n_(lados, 9)) / n_(lados, 9) * TAU; s = r * (.72 + .28 * np.abs(np.cos(th * fios / 2)) ** .5); return f.varre(np.stack([np.cos(th), np.sin(th)], 1) * s[:, None], C, giro=np.linspace(0, TAU * L / volta / fios * 1.0, len(C)), **k)
def comp(C): return float(np.linalg.norm(np.diff(np.asarray(C, float), axis=0), axis=1).sum())
def fora(m, c):
    """Its faces turned away from the point c."""
    if (m.copia().normais() * (m.V - np.asarray(c, float))).sum() < 0: m.F = m.F[:, ::-1]
    return m
def estrela(x, y, R, n=8, dentro=.42):
    """0..1 inside a star of n rays."""
    r, a = np.hypot(x, y), np.arctan2(y, x); q = np.abs((a * n / TAU) % 1 - .5) * 2; return passo(.0, .18, (dentro + (1 - dentro) * q ** 1.4) - r / R)
def lacre(b, nome, R=.0155, e=.0060, seed=1, **k):
    """A lump of wax set down hot and struck with the ring: its rim squeezed out all round, a star sunk in it. (Toward +Z, its back at 0.)"""
    def gr(nr, na, det):
        r, a = np.meshgrid(np.linspace(0, 1, nr), np.linspace(0, TAU, na + 1), indexing='ij'); ro = R * (1 + .07 * np.cos(3 * a + seed) + .05 * np.cos(5 * a + 2 * seed) + .02 * np.cos(9 * a)); X, Y = r * ro * np.cos(a), r * ro * np.sin(a); z = e * np.sqrt(np.clip(1 - r ** 5, 0, 1)); fu = passo(.72, .62, r); z = z - .34 * e * fu
        if det: z = z + .26 * e * estrela(X, Y, R * .56) * fu + .10 * e * passo(.05, .02, np.abs(r - .60)) + .0005 * (t.ruido(np.stack([X, Y, 0 * X + seed], -1).astype(F32), .004, seed, 2) - .5)
        return fora(f.limpa(f.grade(np.stack([X, Y, z], -1), uv=np.stack([X, Y], -1))), (0, 0, -.1))
    k.setdefault('gaiola', .0048); return b.poe(nome, gr(n_(46), n_(150), True), f.fecha_normais(gr(3, 14, False), 80), **k)


# ------------------------------ the sealed bag ------------------------------
def saco(b):
    """A hundred coins tied up in soft leather: their weight sits at the bottom and they press through it; the neck gathered in folds by its cord, the seal hung on the cord's end."""
    w, h = .162, .213; r_ = RNG(21); yn = .690 * h; Rn = .112 * w
    K = [(.33, 0), (.415, .035), (.468, .12), (.485, .24), (.462, .38), (.385, .50), (.250, .60), (.140, .665), (.112, .695), (.128, .735), (.178, .80), (.232, .90), (.262, 1.0), (.246, .985), (.205, .885), (.140, .80), (.080, .745), (.0, .735)]; P = np.array(K) * [w, h]; s0 = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; it = s0[12] / s0[-1]   # (out to the frill's lip, then down inside it)
    Rf = PchipInterpolator(P[:13, 1], P[:13, 0]); moedas = [(r_.uniform(0, TAU), r_.uniform(.03, .52) ** .9 * h, r_.uniform(.38, 1), r_.uniform(0, math.pi), r_.uniform(.0012, .0030)) for _ in range(170)]
    incl = lambda V: V + np.stack([.011 * (V[:, 1] / h) ** 2 * passo(.3, 1.0, V[:, 1] / h), 0 * V[:, 0], -.006 * (V[:, 1] / h) ** 2], 1)
    def pele(na, v, det):
        a = np.linspace(0, TAU, na + 1); q = np.stack([PchipInterpolator(s0, P[:, i])(np.asarray(v) * s0[-1]) for i in (0, 1)], 1); A_, R = np.meshgrid(a, q[:, 0], indexing='ij'); Y = np.broadcast_to(q[:, 1], A_.shape).copy(); V_ = np.broadcast_to(np.asarray(v), A_.shape); y = Y / h; ac = A_ + .16 * np.sin(2 * A_ + 1) + .07 * np.sin(5 * A_ + .4)
        dobra = np.exp(-(np.clip(.69 - y, 0, 1) / .17) ** 2) * (y < .69) + (y >= .69) * np.exp(-((y - .69) / .10) ** 2); cr = np.abs(np.cos(ac * 6.5 + .5 * np.sin(y * 9))) ** .75; babado = passo(.70, .92, y); R = R * (1 + .030 * np.cos(2 * A_ + .6) * (y < .6) + .018 * np.cos(3 * A_ + 2) * (y < .6)) * (1 + babado * (.13 * np.sin(4 * A_ + 1.1) + .05 * np.sin(3 * A_ + .3))); Y = Y + babado * (.0065 * np.sin(4 * A_ + 2.6) + .003 * np.sin(A_))
        if det:
            R = R * (1 - .30 * dobra * (1 - cr)) * (1 + babado * .04 * np.sin(ac * 13 + 2)); b_ = np.zeros(A_.shape); fr = V_ < it
            for g, yy, k, ro, al in moedas:
                du = ((A_ - g + math.pi) % TAU - math.pi) * .075; dv = (Y - yy) * 1.06; q1, q2 = du * math.cos(ro) + dv * math.sin(ro), (-du * math.sin(ro) + dv * math.cos(ro)) / k; b_ = np.maximum(b_, al * passo(1.07, .90, np.hypot(q1, q2) / .0113))
            R = R + b_ * fr * passo(.66, .5, y) - .0006 * fr * passo(.0, .1, y) + .0016 * (t.ruido(np.stack([A_ * .075, Y, 0 * Y], -1).astype(F32), .016, 5, 3) - .5) * passo(.75, .4, y)
        X = np.stack([R * np.sin(A_), Y, R * np.cos(A_) * .90], -1); m = f.limpa(f.grade(X, uv=np.stack([A_ * .075, V_ * s0[-1]], -1))); m.V = incl(m.V); return m
    b.poe('saco', pele(n_(420, 60), np.linspace(0, 1, n_(300, 60)), True), f.fecha_normais(pele(22, [0, .10, .24, .39, .50, .575, .66, it, .82, 1.0], False), 89), id=10, gaiola=.0095, peso=1.0)
    # its cord: twice round the neck, a knot, its two ends
    C = B.roda(Rn + .0012, n_(260, 60), yn - .0030, 0, 2.06, .0062, False); anel = corda(C, .0024, .0085); no = junta([corda(via([(x0, yn + .001, Rn + .0005), (x0 * -.4, yn + .004, Rn + .0046), (-x0, yn - .003, Rn + .003)], n_(40, 12)), .0024, .0085) for x0 in (.0055, -.0055)]); lv = f.torno_leve([(Rn + .0005, yn - .0062), (Rn + .0044, yn - .0030), (Rn + .0044, yn + .0042), (Rn + .0005, yn + .0070)], 9, quina=89)
    for m in (anel, no, lv): m.V = incl(m.V)
    b.poe('saco-corda', [anel, no], lv, id=11, gaiola=.0050, peso=1.2)
    zf = lambda x, y: math.sqrt(max(1e-6, (float(Rf(y)) * (1 + .030)) ** 2 - x * x)) * .90
    ys = .345 * h; ponta = lambda x1, y1, tr: [(.003 * tr, yn - .001, Rn + .0030)] + [(x, y, zf(x, y) + .0022) for x, y in [(x1 * .35 + .004 * tr, yn - .016), (x1 * .8, yn - .040), (x1, (yn - .040 + y1) / 2), (x1 * .94, y1)]]
    for i, (x1, y1, tr) in enumerate(((.012, ys + .008, 1), (-.022, .47 * h, -1))):
        P_ = ponta(x1, y1, tr); m = corda(via(P_, n_(150, 40)), .0017, .0062, lados=16); l = f.vara(f.redonda(3, .0023), via(P_, 5)); m.V = incl(m.V); l.V = incl(l.V); b.poe('saco-ponta-%d' % i, m, l, id=11, gaiola=.0030, peso=1.2)
    lacre(b, 'saco-lacre', id=12, peso=1.6); x, y = .0113, ys; e = .004; n = f.nrm(np.array([x * .8 / .07, -(zf(x, y + e) - zf(x, y - e)) / (2 * e), 1.0])); up = np.array([0, 1.0, 0]); r = f.nrm(np.cross(up, n)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = r, np.cross(n, r), n; p = incl(np.array([[x, y, zf(x, y) + .0004]]))[0]; M[:3, 3] = p
    b.monta('saco', ('saco', np.eye(4)), ('saco-corda', np.eye(4)), ('saco-ponta-0', np.eye(4)), ('saco-ponta-1', np.eye(4)), ('saco-lacre', M), lod=92); b.perto['saco'] = [((0, .10, 0), .34, 12, 16), ((.01, .09, .05), .16, 14, 10)]


# ------------------------------ the metals ------------------------------
def barra_(l, e, l2, seed, det, puncao=0):
    """A bar as the mould gave it: wider at the foot, its top sunk in the middle where it cooled last (a shallow dish: a steeper one threw back the dark of
    the shelf over it, a black stain on the gold), rings of the cooling, pits, the mint's punch struck in it."""
    dz = e * .35
    def afina(m): k = np.clip(m.V[:, 1] / e, 0, 1); m.V = m.V * np.stack([1 - k * dz * 2 / l, 0 * k + 1, 1 - k * dz * 2 / l2], 1); return m
    if not det: return afina(f.caixa(l, e, l2, .0036, faces='xXYzZ').t(0, e / 2, 0))
    def rel(fc, a, c):
        p = np.stack([a, c, 0 * a + seed + ord(fc) * .01], -1).astype(F32); furo = -.0016 * passo(.70, .80, t.ruido(p, .0050, seed, 2)); on = .0011 * (t.ruido(p, .013, seed + 2, 2) - .5)
        if fc != 'Y': return furo * .8 + on * 1.3 - .0006 * passo(.0012, 0, np.abs(c + e * .16 + .001 * np.sin(a * 50 + seed)))
        q = (np.abs(a / (l * .47)) ** 3 + np.abs(c / (l2 * .43)) ** 3) ** (1 / 3); h = -.0026 * passo(1.05, .12, q) + .00020 * np.sin(q * 30 + 2 * t.ruido(p, .03, seed + 4, 2)) * passo(1.05, .7, q) + on + furo * passo(.95, .7, q)
        for i, x in enumerate(((-.23, .23), (-.24,), (.0,))[puncao]): X, Y = a - x * l, c + .0035 * math.sin(3 * i + seed); r = np.hypot(X / 1.15, Y); h = h - .0021 * passo(.0098, .0088, r) + .0017 * (estrela(X / 1.1, Y, .0075) if i % 2 == 0 else passo(.0012, .0006, np.abs(np.abs(X) - .0030)) * passo(.0066, .0058, np.abs(Y))) * passo(.0088, .0080, r)
        return h
    return afina(junta([q for q, fc in zip(faces_altas(l, e, l2, .0040, .0013 * FINO, rel), 'xXyYzZ') if fc != 'y']).t(0, e / 2, 0))
def metais_(b):
    w, d, h = .24, .25, .15; e = h / 3.12; l, l2 = w * .885, d / 3.1 * .93; r_ = RNG(6)
    for i in range(2): b.poe('barra-%d' % i, tom(barra_(l, e, l2, 3 + i, True, i), .6), barra_(l, e, l2, 3 + i, False), id=20, gaiola=.0050, peso=1.35)
    po = {0: [], 1: []}; k = 0
    for j, m in enumerate((3, 2, 1)):
        for i in range(m): po[(k + j) % 2].append(T(r_.uniform(-.006, .006) + (.004 if j == 2 else 0), j * e * .985, (i - (m - 1) / 2) * l2 * 1.045, r_.uniform(-.030, .030) + (.06 if j == 2 else 0) + (math.pi if k % 3 == 1 else 0))); k += 1
    b.monta('lingotes', ('barra-0', *po[0]), ('barra-1', *po[1]), lod=108); b.monta('lingote', ('barra-0', T(0, 0, 0, 0)), lod=30); b.perto['lingotes'] = [((0, .08, 0), .36, 20, 32), ((.0, .13, .02), .17, 20, 40)]
def boi(b):
    """Copper as the ships carried it: a slab poured in the sand like a hide stretched to dry, a handle at each corner; its face all blisters."""
    W, D_, e = .392, .252, .043; q = [(.985, .955), (.895, .985), (.60, .73), (0, .63), (-.60, .73), (-.895, .985), (-.985, .955), (-.80, .50), (-.73, 0), (-.80, -.50), (-.985, -.955), (-.895, -.985), (-.60, -.73), (0, -.63), (.60, -.73), (.895, -.985), (.985, -.955), (.80, -.50), (.73, 0), (.80, .50)]
    D = Des(W, D_, 2600); m = D.m(lambda c, p: c.drawPath(mo.via(mo.curva([(W / 2 + x * W * .485, D_ / 2 + y * D_ * .48) for x, y in q], 12, True), True), p)); from scipy import ndimage as nd
    di = (nd.distance_transform_edt(m > .5) - nd.distance_transform_edt(m <= .5)) / D.F.px; Y, X = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(F32) / D.F.px; p = np.stack([X, Y, 0 * X], -1); bolha = passo(.55, .82, t.ruido(p, .013, 3, 2)); H = .0030 * bolha + .0028 * (t.ruido(p, .05, 5, 3) - .5) + .0010 * (t.ruido(p, .005, 6, 2) - .5) - .0040 * passo(.012, .05, di) - .0012 * passo(.75, .85, t.ruido(p, .007, 8, 2))
    H = H - .0020 * passo(.0085, .0070, np.hypot(X - W * .5, Y - D_ * .5)) + .0016 * estrela(X - W * .5, Y - D_ * .5, .0066); al, le = f.recorte(H.astype(np.float64), di, W, D_, e, quinas=34, miolo=7, passo_=.0016 * FINO); R = f.mat(f.rot_x(-math.pi / 2), (0, e / 2, D_ / 2)); al, le = al.move(R), le.move(R)
    b.poe('boi', tom(al, .55), f.fecha_normais(le, 62), id=21, gaiola=.0115, peso=.85); b.monta('lingote-boi', ('boi', np.eye(4)), lod=78); b.perto['lingote-boi'] = [((.05, .03, .03), .30, 20, 34)]


# ------------------------------ the jewels ------------------------------
def cofrinho(b):
    """The casket of the jewels: dark wood set with rings and strips of bone, a lid like a barrel; its straps and its lock are the metal of what it holds."""
    W, H, D_ = .208, .078, .138; R = D_ / 2; al = .052; L = math.pi * R * .87
    def osso(w, h, meio=True):
        """Bone let into the wood: a double line for a frame, rings with their dot in rows."""
        D = Des(w, h, 3600 if FINO < 1.2 else 3000); D.filete(.0065, .0065, w - .0065, h - .0065, .0021, .00035, 'osso'); D.filete(.0110, .0110, w - .0110, h - .0110, .0008, .0002, 'osso'); n = max(1, round((w - .038) / .0215)); m = max(1, round((h - .036) / .0215)); pts = [(w / 2 + (i - (n - 1) / 2) * (w - .038) / n, h / 2 + (j - (m - 1) / 2) * (h - .036) / m) for i in range(n) for j in range(m)]
        an = D.m(lambda c, p: [mo.disco(c, p, x, y, .0074) for x, y in pts]) - D.m(lambda c, p: [mo.disco(c, p, x, y, .0055) for x, y in pts]); D.poe(np.clip(an, 0, 1), .0003, 'osso', .0006); D.discos(pts, .0024, .0003, 'osso', .0008); return D
    fr, la, ta = osso(W, H), osso(D_, H), osso(W, L)
    rel = lambda q: (lambda fc, a, c: q[fc].le(a, c) if fc in q else np.zeros_like(a)); des = {'Z': fr, 'z': fr, 'X': la, 'x': la}
    def rel(fc, a, c):
        if fc not in des: return 0 * a, dict(osso=0 * a)
        z, M = des[fc].le(a, c); return z, dict(osso=M.get('osso', 0 * a))
    c_ = [q for q, fc in zip(faces_altas(W, H, D_, .0030, .0013 * FINO, rel), 'xXyYzZ') if fc not in 'yY']; b.poe('cofre-corpo', junta(c_), f.caixa(W, H, D_, 0, faces='xXzZ'), id=30, gaiola=.0040, peso=1.25)
    # (the lid: a barrel, and its two ends)
    def arco(nu, nv, det):
        x, v = np.meshgrid(np.linspace(-W / 2 - .002, W / 2 + .002, nu), np.linspace(0, 1, nv), indexing='ij'); g = (v - .5) * math.pi; z0, y0 = np.sin(g) * (R + .002), np.cos(g) * al; d, o = (ta.le(np.clip(x, -W / 2, W / 2), (v - .5) * L)[0], ta.le(np.clip(x, -W / 2, W / 2), (v - .5) * L)[1].get('osso', 0 * x)) if det else (0 * x, 0 * x)
        nn = np.stack([0 * x, np.cos(g) / al, np.sin(g) / R], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); m = f.grade(np.stack([x, y0, z0], -1) + nn * d[..., None], uv=np.stack([x, (v - .5) * L], -1), A=dict(osso=o.ravel())); return fora(m, (0, 0, 0))
    b.poe('cofre-tampa', arco(n_(170, 30), n_(150, 30), True), f.fecha_normais(arco(2, 8, False), 60), id=30, gaiola=.0040, peso=1.25)
    def testa(n, r1): a = np.linspace(-math.pi / 2, math.pi / 2, n + 1); u, v = np.meshgrid(np.linspace(0, 1, r1), a, indexing='ij'); return fora(f.limpa(f.grade(np.stack([0 * u + W / 2 + .002, u * np.cos(v) * al, u * np.sin(v) * (R + .002)], -1), uv=np.stack([u * np.sin(v) * R, u * np.cos(v) * al], -1))), (0, .02, 0))
    e = testa(n_(80, 20), n_(26, 8)); e.A['osso'] = (passo(.0022, .0014, np.abs(np.hypot(e.V[:, 1] / al, e.V[:, 2] / R) - .80) * R)).astype(F32); b.poe('cofre-testa', e, testa(7, 2), id=30, gaiola=.0035, peso=1.1)
    y0 = .006; b.monta('cofrinho', ('cofre-corpo', T(0, y0 + H / 2, 0)), ('cofre-tampa', T(0, y0 + H + .0012, 0)), ('cofre-testa', T(0, y0 + H + .0012, 0), T(0, y0 + H + .0012, 0, math.pi)), lod=40)
    # (its straps: over the lid and down before and behind; the lock's plate; the four feet)
    y1 = y0 + H + .0012
    def cinta(nl, nv, det, larg=.0150):
        a = np.linspace(0, 1, nv); C = []; pts = [(-R - .0034, y0 + .003), (-R - .0034, y1 - .002)] + [(-math.sin(g) * (R + .0050), y1 + math.cos(g) * (al + .0030)) for g in np.linspace(math.pi / 2, -math.pi / 2, 41 if det else 7)] + [(R + .0034, y1 - .002), (R + .0034, y0 + .003)]; C = np.array(pts); s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
        q = np.interp(np.linspace(0, s[-1], nv), s, C[:, 0]), np.interp(np.linspace(0, s[-1], nv), s, C[:, 1]); q = (C[:, 0], C[:, 1]) if not det else q; sv = s if not det else np.linspace(0, s[-1], nv); x, i = np.meshgrid(np.linspace(-larg / 2, larg / 2, nl), np.arange(len(sv)), indexing='ij'); P = np.stack([x, q[1][i], q[0][i]], -1); m = f.grade(P, uv=np.stack([x, sv[i]], -1)); m = fora(m, (0, y0 + H * .7, 0))
        if det: n = m.normais().reshape(P.shape); S_ = sv[i]; re = .0009 * passo(larg / 2, larg / 2 - .0014, np.abs(x)) - .0004 * passo(larg / 2 - .0030, larg / 2 - .0038, np.abs(x)) + .0019 * np.sqrt(np.clip(1 - (np.hypot(x, (S_ + .009) % .0215 - .01075) / .0030) ** 2, 0, 1)) + .0003 * (t.ruido(P.astype(F32), .006, 4, 2) - .5); m.V = (P + n * re[..., None]).reshape(-1, 3)
        return m
    b.poe('cofre-cinta', tom(cinta(n_(26, 9), n_(330, 60), True), .6), f.fecha_normais(cinta(2, 0, False), 60), id=31, gaiola=.0045, peso=1.3)
    pl = Des(.036, .036, 9000); pl.poe(pl.m(lambda c, p: mo.disco(c, p, .018, .018, .0168)), .0010, None, .0010); pl.poe(np.clip(pl.m(lambda c, p: mo.disco(c, p, .018, .018, .0140)) - pl.m(lambda c, p: mo.disco(c, p, .018, .018, .0128)), 0, 1), .0005, None, .0005); pl.F.z -= .0022 * pl.m(lambda c, p: [mo.disco(c, p, .018, .0215, .0025), mo.ret(c, p, .0168, .0120, .0192, .0215)]); pl.discos([(.018 + .0155 * math.cos(i * math.pi / 2 + .785), .018 + .0155 * math.sin(i * math.pi / 2 + .785)) for i in range(4)], .0016, .0010, None)
    from banca import disco; disco(b, 'cofre-chapa', .0172, pl, .0026, 10, 1, id=31, peso=1.7); tom(b['cofre-chapa'].alta, .75)
    b.monta('cofrinho-metal', ('cofre-cinta', T(-.062, 0, 0), T(.062, 0, 0)), ('cofre-chapa', T(0, y1 - .008, R + .0010)), lod=44); b.perto['cofrinho'] = [((0, .07, .03), .30, 18, 22)]; b.perto['cofrinho-metal'] = [((0, .08, .05), .20, 10, 16)]
def contas(b):
    """A bowl turned in wood, heaped with drilled beads; a strand of them gone over its rim."""
    R, H = .064, .056; K = [(.40, 0), (.44, .06), (.47, .10), (.80, .46), (.97, .86), (1.0, .97), (.965, 1.0), (.90, .95), (.72, .55), (.52, .36), (.0, .30)]; P = np.array(K) * [R, H]
    pr = liso(P, n_(170, 44)); tor = f.torno(pr, n_(330, 60), lambda u, v, a, y: .00018 * np.sin(v * 1400 + .3 * np.sin(a * 3)) - .0010 * passo(.0014, .0004, np.abs(y - H * .74)) * (v < .075) + .0006 * (t.ruido(np.stack([u, v, 0 * u], -1).astype(F32), .02, 3, 2) - .5)); b.poe('tigela-pau', tor, f.torno_leve(np.array([K[i] for i in (0, 3, 4, 6, 8, 10)]) * [R, H], 22), id=32, gaiola=.0075, peso=1.0); b.monta('tigela', ('tigela-pau', np.eye(4)), lod=60)
    rc = .0046
    def esf(nu, nv, furo=True):
        u, v = np.meshgrid(np.linspace(0, TAU, nu + 1), np.linspace(0, math.pi, nv), indexing='ij'); h = passo(.40, .28, v) if furo else 0 * v; r_ = 1 - .55 * h; return f.limpa(f.grade(np.stack([np.sin(v) * np.sin(u), 1 + np.cos(v) * r_, np.sin(v) * np.cos(u)], -1) * rc, uv=np.stack([u * rc, v * rc], -1)))
    altas = []
    for i in range(4): m = fora(esf(n_(34, 14), n_(24, 12)), (0, rc, 0)); m.V = (m.V - [0, rc, 0]) * [1, .92 + .05 * i, 1] + [0, rc, 0]; altas.append(m.desloca(.0003 * (t.ruido(m.V.astype(F32), .003, i, 2) - .5)))
    lv = f.fecha_normais(fora(esf(6, 5, False), (0, rc, 0)), 180); b.poe('conta', tom(altas[0].copia(), .7), lv, id=33, gaiola=.0026, peso=2.0)
    # (the heap: the beads of its skin pushed apart till they lie side by side on a low dome, another bed of them under it, the dark under both)
    ra, alto = R * .885, .019; domo = lambda r: H * .80 + alto * np.clip(1 - (r / ra) ** 2, 0, 1); r_ = RNG(9); al = []
    for cama, (n, dy) in enumerate(((170, 0), (150, -.0068))):
        q = np.sqrt((np.arange(n) + .5) / n) * (ra - rc * .7); an = np.arange(n) * 2.39996 + cama; X = np.stack([q * np.cos(an), q * np.sin(an)], 1) + r_.uniform(-.0012, .0012, (n, 2))
        for _ in range(160):
            d = X[:, None] - X[None]; l = np.linalg.norm(d, axis=-1) + np.eye(n); e = np.clip(2 * rc * .99 - l, 0, None) * .28 / l; X = X + (d * e[..., None]).sum(1); k = np.linalg.norm(X, axis=1); X *= np.minimum(1, (ra - rc * .6) / np.maximum(k, 1e-9))[:, None]
        for i in range(n):
            m = altas[r_.integers(4)].copia(); m.V = m.V - [0, rc, 0]; m = m.move(T(X[i, 0], domo(np.hypot(*X[i])) + dy - rc * .55 + r_.uniform(-.0011, .0011), X[i, 1], *(r_.uniform(0, TAU, 3)))); al.append(tom(m, r_.uniform(.35, 1.0)))
    ro, A_ = np.meshgrid(np.linspace(0, 1, n_(26, 10)), np.linspace(0, TAU, n_(80, 24) + 1), indexing='ij'); al.append(tom(acima(f.limpa(f.grade(np.stack([ro * ra * np.sin(A_), domo(ro * ra) - .012, ro * ra * np.cos(A_)], -1)))), .2))
    b.poe('contas-monte', junta(*al), f.torno_leve([(ra * 1.02, H * .70), (ra * 1.0, H * .80 + .0020), (ra * .70, float(domo(ra * .70)) + .0006), (ra * .34, float(domo(ra * .34)) + .0008), (0, float(domo(0)) + .0008)], 20, quina=89), id=33, gaiola=.0065, peso=1.5)
    # the strand: from the heap over the rim, down its side and along the board
    C = via([(.004, H + .012, .012), (.024, H + .0125, .028), (.0410, H + .0080, .0425), (.0500, H * .80, .0505), (.0505, H * .42, .0520), (.0500, .0085, .0535), (.0560, rc, .0600), (.0400, rc, .0730), (.0180, rc, .0745), (.0000, rc, .0690)], 900); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; n = int(L[-1] / (2 * rc * 1.03)); q = np.stack([np.interp(np.arange(n) * 2 * rc * 1.03, L, C[:, i]) for i in range(3)], 1); fio = [T(*(p - [0, rc, 0]), r_.uniform(0, TAU)) for p in q]
    b.monta('contas', ('contas-monte', np.eye(4)), ('conta', *fio), lod=190); b.perto['contas'] = [((.02, .06, .03), .20, 25, 30)]


# ------------------------------ the ivory, the jars of price ------------------------------
def presas(b):
    """Two tusks laid head to tail: the hollow of the root, the cracks that run along them, the tip worn by the living."""
    w, d = .60, .21; n = 9; L = w - .02; x = np.linspace(-.5, .5, 13); C = np.stack([x * L, 0 * x + .031 + .006 * (x + .5), (.5 - 4 * x ** 2 * 1.0) * d * .36], 1); rs = lambda s: .0310 * (1 - .90 * s ** 1.55) * (1 + .015 * np.sin(s * 7)); Ch = via(C, n_(460, 60)); sh = np.linspace(0, 1, len(Ch)); th = np.arange(n_(110, 24)) / n_(110, 24) * TAU
    def rel(u, v): s = u / u.max(); a = v / v.max() * TAU; p = np.stack([u * .10, np.cos(a) * .03, np.sin(a) * .03], -1).astype(F32); fe = passo(.018, .0, np.abs(t.ruido(p, .012, 3, 2) - .5)) * passo(.45, .7, t.ruido(p, .05, 5, 2)); return -.0009 * fe * passo(.86, .70, s) + .0010 * (t.ruido(np.stack([u * .35, np.cos(a) * .03, np.sin(a) * .03], -1).astype(F32), .024, 7, 2) - .5) + .00022 * (t.ruido(np.stack([u * .06, np.cos(a) * .03, np.sin(a) * .03], -1).astype(F32), .0022, 8, 1) - .5) - .0007 * passo(.0016, .0, np.abs(u - .055 - .003 * np.sin(a)))
    al = f.varre(np.stack([np.cos(th), np.sin(th)], 1), Ch, escala=rs(sh), up=(0, 1, 0), relevo=rel, tampas=False); oco = f.varre(np.stack([np.cos(th), np.sin(th)], 1), via([Ch[0] - 0 * Ch[0], Ch[0] + (Ch[1] - Ch[0]) / np.linalg.norm(Ch[1] - Ch[0]) * .045], 12), escala=np.linspace(.92, .25, 12) * rs(0) , up=(0, 1, 0), tampas=False); oco.F = oco.F[:, ::-1]
    cl = np.array([0, .02, .12, .24, .36, .48, .60, .72, .84, .94, 1.0]); Cl = np.stack([np.interp(cl, sh, Ch[:, i]) for i in range(3)], 1); le = f.vara(f.redonda(12), Cl, escala=rs(cl) * 1.02, up=(0, 1, 0)); b.poe('presa', junta(al, oco), f.fecha_normais(le, 89), id=34, gaiola=.0050, peso=.9)
    # (the root's end: a rim, and the dark of the hollow)
    tg = f.nrm(Ch[1] - Ch[0]); r0 = rs(0); a = np.linspace(0, TAU, n_(80, 20) + 1); ro, A_ = np.meshgrid(np.linspace(0, 1, n_(30, 8)), a, indexing='ij'); z = -.030 * passo(.86, .55, ro) + .0008 * np.sin(A_ * 5); top = fora(f.limpa(f.grade(np.stack([np.cos(A_) * ro * r0, np.sin(A_) * ro * r0, z], -1))), (0, 0, -.2)); ro, A_ = np.meshgrid([0, 1.0], np.linspace(0, TAU, 13), indexing='ij'); lt = fora(f.limpa(f.grade(np.stack([np.cos(A_) * ro * r0, np.sin(A_) * ro * r0, 0 * ro], -1), uv=np.stack([np.cos(A_) * ro * r0, np.sin(A_) * ro * r0], -1))), (0, 0, -.2)); M = np.eye(4); u_ = f.nrm(np.cross([0, 1.0, 0], -tg)); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u_, np.cross(-tg, u_), -tg, Ch[0]
    b.poe('presa-raiz', top, lt, id=34, gaiola=.034, peso=1.0); M2 = T(.010, .036, .006, math.pi, .0, .0) @ T(0, 0, 0, 0, .16, 0); I = np.eye(4); b.monta('presas', ('presa', I, M2), ('presa-raiz', M, M2 @ M), lod=84); b.perto['presas'] = [((-.20, .04, 0), .30, -40, 22)]
def balanca(b):
    """Where the money is a weight of metal it is told on this: a foot, a post, a beam that swings on its ring, two pans on their cords, the weight left in one."""
    H = .268; po = np.array([(.0460, 0), (.0470, .0040), (.0440, .0085), (.0300, .0120), (.0160, .0165), (.0085, .0260), (.0062, .0400), (.0078, .0440), (.0062, .0480), (.0056, .1500), (.0076, .1545), (.0056, .1590), (.0050, .2450), (.0082, .2500), (.0082, .2560), (.0044, .2620), (.0060, .2720), (.0068, .2790), (.0, .2880)])
    b.poe('bal-poste', tom(f.torno(liso(po, n_(620, 120)), n_(130, 30), lambda u, v, a, y: .0007 * np.abs(np.sin(a * 8)) * passo(.0095, .0110, y) * passo(.0215, .0180, y) - .0005 * passo(.0007, .0002, np.abs(y - .0060))), .6), f.torno_leve(po[[0, 2, 4, 6, 12, 13, 15, 17, 18]], 14, quina=60), id=37, gaiola=.0045, peso=1.2)
    g = .085; dx = np.array([math.cos(g), math.sin(g), 0]); L = .118; x = np.linspace(-1, 1, n_(300, 60)); cur = lambda q: np.stack([q * L, .0080 * (1 - q * q) + .0055 * np.abs(q) ** 6, 0 * q], 1); R_ = T(0, .2530, .0088, 0, 0, g); es = lambda q: np.stack([.0042 * (1 - .52 * np.abs(q) ** 1.2) + .0012 * passo(.93, .985, np.abs(q)), .0032 * (1 - .40 * np.abs(q)) + .0008 * passo(.93, .985, np.abs(q))], 1)
    xl = np.array([-1.0, -.55, 0, .55, 1.0]); b.poe('bal-braco', tom(f.varre(f.redonda(n_(26, 10)), cur(x), escala=es(x), up=(0, 0, 1), relevo=lambda u, v: -.0005 * passo(.0010, .0002, np.abs((u + .002) % .0105 - .00525))), .6), f.vara(f.redonda(5), cur(xl), escala=es(xl) * 1.12, up=(0, 0, 1), pontas=True), id=37, gaiola=.0036, peso=1.4)
    b.poe('bal-anel', tom(f.varre(f.redonda(n_(14, 7), .0012), B.roda(.0085, n_(60, 18)), fecha=True, up=(0, 1, 0)), .6), tubo_leve(B.roda(.0085, 6), .0016, 3, True), id=37, gaiola=.0020, peso=1.2)
    pr = np.array([(0, 0), (.0170, .0008), (.0300, .0050), (.0362, .0112), (.0372, .0118), (.0350, .0112), (.0285, .0062), (.0160, .0022), (.0, .0016)]); b.poe('bal-prato', tom(f.torno(liso(pr, n_(190, 44)), n_(200, 40), lambda u, v, a, y: .0004 * (t.ruido(np.stack([u, v, 0 * u], -1).astype(F32), .006, 4, 2) - .5) - .0004 * passo(.0006, .0002, np.abs((v % .012) - .006))), .6), f.torno_leve(pr[[0, 2, 4, 6, 8]], 18, quina=70), id=37, gaiola=.0030, peso=1.3)
    pe = np.array([(.0090, 0), (.0125, .0030), (.0130, .0070), (.0095, .0125), (.0, .0150)]); b.poe('bal-peso', tom(f.torno(liso(pe, n_(60, 20)), n_(70, 20), lambda u, v, a, y: -.0007 * passo(.0010, .0003, np.abs(y - .0088))), .6), f.torno_leve(pe[[0, 2, 3, 4]], 12, quina=80), id=37, gaiola=.0026, peso=1.4)
    pontas = [(R_ @ np.array([*cur(np.array([q]))[0] * [1, 1, 1], 1.0]))[:3] for q in (-1, 1)]; pratos, fios, pesos = [], [], []
    for (px, py, pz), q in zip(pontas, (-1, 1)):
        yb = py - .152; pratos.append(T(px, yb, pz, .4 * q)); ag = [k * TAU / 3 + .5 * q for k in range(3)]; fios += [np.array([(px, py - .001, pz), (px + .0345 * math.sin(a) * .97, yb + .0114, pz + .0345 * math.cos(a) * .97)]) for a in ag]
        if q < 0: pesos.append(T(px + .004, yb + .0018, pz - .002))
    b.poe('bal-fio', junta(*[corda(np.linspace(c[0], c[1], n_(120, 24)), .0010, .004, 2, 10) for c in fios]), junta(*[f.vara(f.redonda(3, .0014), c) for c in fios]), id=38, gaiola=.0016, peso=1.0)
    I = np.eye(4); b.monta('balanca', ('bal-poste', I), ('bal-braco', R_), ('bal-anel', T(0, .2595, .0045, 0, math.pi / 2, 0), *[T(px, py - .0085, pz, k, math.pi / 2, 0) for k, (px, py, pz) in enumerate(pontas)]), ('bal-prato', *pratos), ('bal-peso', *pesos), lod=128); b.monta('balanca-fio', ('bal-fio', I), lod=20)
    b.perto['balanca'] = [((0, .16, 0), .34, 24, 16), ((-.10, .11, 0), .14, 20, 34)]
def pote(b):
    """A jar of what is worth its weight: a belt of thumbed clay, a cloth tied over the mouth and its skirt of folds."""
    R, h = .0715, .184; H = h * .86; K = [(.50, 0), (.60, .055), (.86, .24), (.985, .46), (.965, .62), (.80, .78), (.62, .885), (.575, .93), (.60, .97), (.655, 1.0), (.50, 1.0)]; P = np.array(K) * [R, H]; pr = liso(P, n_(190, 50))
    def rel(u, v, a, y): q = np.stack([u, v, 0 * u], -1).astype(F32); return .00016 * np.sin(v * 900 + 1.5 * np.sin(a * 2)) * (.4 + 1.2 * t.ruido(q, .05, 5, 1)) + .0014 * (t.ruido(q, .035, 2, 3) - .5) + .0028 * passo(.0052, .0010, np.abs(y - H * .66)) * (.35 + .65 * np.abs(np.sin(a * 15)) ** .7) - .0010 * passo(.0011, .0002, np.abs(y - H * .58)) - .0010 * passo(.0011, .0002, np.abs(y - H * .54 - .0024 * np.sin(a * 12)))
    b.poe('pote-barro', f.torno(pr, n_(420, 70), rel), f.torno_leve(np.array([K[i] for i in (0, 2, 3, 4, 6, 9)]) * [R, H], 20, quina=89), id=35, gaiola=.0060, peso=.95); b.monta('pote', ('pote-barro', np.eye(4)), lod=62)
    # the cloth: over the mouth, drawn in by its cord, a skirt below it
    yc = H * .945; S = [(0, .994 * h), (.30 * R, .992 * h), (.60 * R, .978 * h), (.690 * R, .962 * h), (.705 * R, H * .985), (.640 * R, yc), (.700 * R, H * .915), (.830 * R, H * .865), (.900 * R, H * .815)]; pr = liso(S, n_(130, 40))[::-1]
    def rs(u, v, a, y): s = passo(.985 * H, .84 * H, y); ac = a + .10 * np.sin(3 * a + 1); lo = np.sin(ac * 13 + 1.5 * np.sin(y * 60)); return .0060 * s * lo * passo(.93 * H, .83 * H, y) + .0014 * lo * passo(.92 * H, .96 * H, y) + .0008 * (t.ruido(np.stack([u, v, 0 * u], -1).astype(F32), .012, 5, 2) - .5)
    m = f.torno(pr, n_(420, 70), rs); m.V[:, 1] += .0050 * np.sin(np.arctan2(m.V[:, 0], m.V[:, 2]) * 6.5 + 1) * passo(H * .90, H * .82, m.V[:, 1]); le = f.torno_leve(np.array([S[i] for i in (8, 7, 5, 3, 0)]), 20, quina=89); vz = m.copia(); vz.F = vz.F[:, ::-1]; b.poe('pote-pano', m, le, id=36, gaiola=.0100, peso=1.1)
    C = B.roda(.665 * R, n_(260, 60), yc - .0030, 0, 2.05, .0058, False); b.poe('pote-corda', [corda(C, .0024, .008), corda(via([(0, yc, .66 * R), (.010, yc - .008, .74 * R), (.013, yc - .030, .99 * R)], n_(80, 20)), .0019, .008), corda(via([(0, yc, .66 * R), (-.012, yc - .010, .74 * R), (-.019, yc - .024, .94 * R)], n_(80, 20)), .0019, .008)], f.torno_leve([(.65 * R, yc - .0065), (.73 * R, yc - .003), (.73 * R, yc + .0035), (.66 * R, yc + .0068)], 16, quina=89), id=11, gaiola=.0055, peso=1.1)
    b.monta('pote-pano', ('pote-pano', np.eye(4)), ('pote-corda', np.eye(4)), lod=50); b.perto['pote'] = [((0, .10, 0), .30, 14, 20)]; b.perto['pote-pano'] = [((0, .16, 0), .16, 14, 28)]


# ------------------------------ the cloth ------------------------------
def listras(a, faixas):
    """0..1 on the woven bands across a cloth: faixas [(from the middle, half its width)]."""
    return np.maximum.reduce([passo(w + .0008, w, np.abs(np.abs(a) - x)) for x, w in faixas]) if faixas else 0 * a
def coxim(l, e, d, r):
    """A light box without its foot, a column more in the middle of every face — so that a soft thing may stand higher there than at its corners, its sides with its top."""
    m = f.caixa(l, e, d, r, faces='xXzZ'); q = f.caixa(l, e, d, r, faces='Y'); mei = lambda x: np.stack([x[0], x[1], (x[1] + x[2]) / 2, x[2], x[3]]); g = lambda a: np.swapaxes(mei(np.swapaxes(mei(a.reshape(4, 4, -1)), 0, 1)), 0, 1); L_ = []
    def folha_l(V, N, uv):
        k = f.grade(V, uv=uv); k.N = N.reshape(-1, 3); T_ = k.tri(); fn = np.cross(k.V[T_[:, 1]] - k.V[T_[:, 0]], k.V[T_[:, 2]] - k.V[T_[:, 0]])
        if (fn * k.N[T_[:, 0]]).sum() < 0: k.F = k.F[:, ::-1]
        return k
    for i in range(4): c = slice(16 * i, 16 * i + 16); V, N, uv = (mei(a[c].reshape(4, 4, -1))[:, 1:].copy() for a in (m.V, m.N, m.uv)); V[:, 0, 1] = -e / 2; L_.append(folha_l(V, N, uv))
    return junta(*L_, folha_l(g(q.V), g(q.N), g(q.uv) + [m.uv[:, 0].max() + .004, 0]))
def dobrada(b, nome, l, e, d, rolos, seed, id, faixas=(), macio=1.0, **k):
    """A cloth folded and laid down: before, its folds, round, one on another; at the sides the edges of every turn, none quite over the next; its top lying soft and hollow."""
    r_ = RNG(400 + seed); ca = max(3, rolos * 3); of = r_.uniform(-.0035, .0035, ca + 2); pr = r_.uniform(.8, 1.2, rolos); lim = np.r_[0, np.cumsum(pr)] / pr.sum(); s1, s2 = r_.uniform(0, TAU, 2)
    def rel(fc, a, c):
        p = np.stack([a, c, 0 * a + seed + ord(fc) * .013], -1).astype(F32); on = .0040 * macio * (t.ruido(p, .06, seed, 2) - .5) + .0010 * (t.ruido(p, .014, seed + 1, 2) - .5); li = listras(a, faixas) if fc in 'YZz' else 0 * a
        if fc in 'Zz':
            q = np.clip(c / e + .5 + .05 * np.sin(a * 17 + s1) + .03 * np.sin(a * 41 + s2), 0, .9999); i = np.clip(np.searchsorted(lim, q, side='right') - 1, 0, rolos - 1); u = (q - lim[i]) / (lim[i + 1] - lim[i]); hr = e / rolos
            if fc == 'Z': return on + hr * .62 * (np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) - .80) + of[i] * .8, dict(listra=li, dobra=passo(.16, .0, np.minimum(u, 1 - u)))
        if fc in 'xXz': q = np.clip((c / e + .5) + .04 * np.sin(a * 23 + s2), 0, .9999) * ca; i = q.astype(int); u = q - i; return on * .6 + of[i] + of[i + 1] * 0 - .0030 * passo(.30, .0, np.minimum(u, 1 - u)), dict(listra=li, dobra=passo(.22, .0, np.minimum(u, 1 - u)) * .8)
        vi = -.0011 * passo(.004, 0, np.abs(c + .01 * math.sin(s1) + .003 * np.sin(a * 20))) - .0009 * passo(.004, 0, np.abs(a - .04 * math.sin(s2))); return on * 1.5 + vi + .0006 * li, dict(listra=li, dobra=0 * a)
    def assenta(m):
        X, Y, Z = m.V.T; q = np.clip(Y / e, 0, 1); cai = .20 * e * (np.abs(X) / (l / 2)) ** 4 + .10 * e * (np.abs(Z) / (d / 2)) ** 4 + .10 * e * (np.abs(X * Z) / (l * d / 4)) ** 2; m.V = np.stack([X * (1 + .012 * np.sin(Z * 21 + s1)) + .006 * q * math.sin(s1), Y - q * cai, Z * (1 + .016 * np.sin(X * 13 + s2)) + .005 * q * math.cos(s2)], 1); return m
    al = junta([q for q, fc in zip(faces_altas(l, e, d, e * .30, .0016 * FINO, rel), 'xXyYzZ') if fc != 'y']); le = coxim(l, e, d, e * .24); return b.poe(nome, assenta(al.t(0, e / 2, 0)), assenta(le.t(0, e / 2, 0)), id=id, gaiola=max(.008, e * .22), **k)
def tecidos(b):
    """A pile of folded cloth: the people's own colour, and the undyed between."""
    l, d, h = .335, .255, .245; e = [.054, .046, .057, .043, .047]; F_ = [((.115, .006), (.128, .0018)), ((.128, .0045),), ((.10, .012), (.118, .0022), (.082, .0022))]
    for i in range(3): dobrada(b, 'pano-%d' % i, l * (1, .965, .985)[i], (.054, .046, .057)[i], d * (1, .97, .95)[i], (3, 2, 3)[i], i, (40, 41, 40)[i], F_[i], peso=.80)
    y = [0, .0500, .0925, .1465, .1895]; b.monta('tecidos', ('pano-0', T(0, y[0], 0, .02), T(-.004, y[3], .003, math.pi - .05) @ np.diag([.97, .80, .97, 1])), ('pano-2', T(.004, y[2], -.003, -.04)), lod=78); b.monta('tecidos-cru', ('pano-1', T(-.003, y[1], .002, .05), T(.002, y[4], 0, -.03 + math.pi)), lod=52); b.perto['tecidos'] = [((0, .13, .05), .46, 24, 16)]; b.perto['tecidos-cru'] = [((0, .13, .05), .46, 24, 16)]
def rolo_(nome, b, l, r, seed, id, rel, ponta, voltas=6, lados=14, peso=.8, gaiola=.007, solta=None, passo_=.0016):
    """A roll lying along x, its foot at 0: its skin, its two ends with their turns seen; solta: its loose end let down before it."""
    th = np.linspace(0, TAU, n_(TAU * r / passo_, 24) + 1); x = np.linspace(-l / 2, l / 2, n_(l / passo_, 24)); X, A_ = np.meshgrid(x, th, indexing='ij'); dd, M = rel(X, A_); q = r * (1 - .035 * np.clip(-np.cos(A_), 0, 1) ** 3) + dd - .10 * r * passo(l / 2 - .012, l / 2, np.abs(X)); P = np.stack([X, r + np.cos(A_) * q, np.sin(A_) * q], -1); al = fora(f.grade(P, A={k: np.broadcast_to(v, X.shape).ravel() for k, v in M.items()}), (0, r, 0))
    tl = np.linspace(0, TAU, lados + 1); X, A2 = np.meshgrid([-l / 2, -l / 6, l / 6, l / 2], tl, indexing='ij'); q = r * (1 - .035 * np.clip(-np.cos(A2), 0, 1) ** 3) + .0012; le = fora(f.grade(np.stack([X, r + np.cos(A2) * q, np.sin(A2) * q], -1), uv=np.stack([X, A2 * r], -1)), (0, r, 0)); b.poe(nome, al, f.fecha_normais(le, 60), id=id, gaiola=gaiola, peso=peso)
    ro, A_ = np.meshgrid(np.linspace(0, 1, n_(r / passo_ * 1.6, 12)), th, indexing='ij'); fa = (ro * voltas + A_ / TAU + .10 * np.sin(A_ * 3 + seed)) % 1; z = ponta(ro, A_, fa); e = fora(f.limpa(f.grade(np.stack([z, np.cos(A_) * ro * r * .985, np.sin(A_) * ro * r * .985], -1), A=dict(dobra=(passo(.16, .02, np.minimum(fa, 1 - fa)) * (ro > .06)).ravel()))), (-.2, 0, 0)); ro, A2 = np.meshgrid([0, 1.0], tl, indexing='ij'); lt = fora(f.limpa(f.grade(np.stack([0 * ro, np.cos(A2) * ro * r, np.sin(A2) * ro * r], -1), uv=np.stack([np.sin(A2) * ro * r, np.cos(A2) * ro * r], -1))), (-.2, 0, 0)); b.poe(nome + '-ponta', e, lt, id=id, gaiola=.012, peso=peso * 1.25)
    return [(nome, np.eye(4)), (nome + '-ponta', T(l / 2 - .002, r, 0), T(-l / 2 + .002, r, 0, math.pi))]
def rolo_pano(b):
    """A bolt of silk: smooth, its loose end let down before it, two bands round it."""
    l, r = .435, .0665; fx = (-.118, .118)
    def rel(X, A_): p = np.stack([X, np.cos(A_) * r, np.sin(A_) * r], -1).astype(F32); fi = np.maximum.reduce([passo(.0085, .0065, np.abs(X - x)) for x in fx]); return .0022 * (t.ruido(p, .05, 3, 2) - .5) + .0010 * np.sin(A_ * 5 + X * 9) * (np.abs(X) > .15) - .0030 * np.maximum.reduce([passo(.024, .0, np.abs(X - x)) for x in fx]) + .0030 * fi + .0016 * ((A_ - 1.35) % TAU) / TAU, dict(fita=fi)
    ps = rolo_('bolo', b, l, r, 1, 42, rel, lambda ro, A_, fa: .0035 * np.minimum(fa, 1 - fa) * 2 + .0040 * np.sin(A_ * 2 + 1) * ro - .004 * (1 - ro))
    # (the loose end: off the roll's front, down to the shelf and out over it, its hem a little curled)
    def aba(nx, nv, det):
        x, v = np.meshgrid(np.linspace(-l * .492, l * .492, nx), np.linspace(0, 1, nv), indexing='ij'); g = np.clip(v / .5, 0, 1) * 1.40; v2 = np.clip((v - .5) / .5, 0, 1); z = np.where(v < .5, np.sin(1.30 + g * .62) * 0 + r * np.sin(.62 + g * .68), r * np.sin(1.572)); 
        y = np.where(v < .5, r + r * np.cos(.62 + g * .68), r + r * np.cos(1.572) - (r - .0025) * np.clip(v2 * 2.2, 0, 1) ** 1.15); z = r * np.where(v < .5, np.sin(.62 + g * .68), 1.0) + .0025 + np.clip(v2 - .30, 0, 1) * .046 + (.0030 * np.sin(x * 24 + 1) * v2 if det else 0); y = np.maximum(y, .0022) + (.0016 * np.sin(x * 31 + 2) + .0018 * np.sin(x * 57)) * (v2 > 0) * v2 * det + .0050 * passo(.93, 1.0, v); m = f.grade(np.stack([x, y, z], -1), uv=np.stack([x, v * .145], -1), A=dict(listra=(passo(.80, .82, v) * passo(.90, .88, v)).ravel(), borda=passo(.965, .985, v).ravel())); return fora(m, (0, r * .6, -.02))
    b.poe('bolo-aba', aba(n_(260, 40), n_(100, 24), 1), f.fecha_normais(aba(4, 9, 0), 70), id=42, gaiola=.0085, peso=.85); b.monta('rolo-pano', *ps, ('bolo-aba', np.eye(4)), lod=66); b.perto['rolo-pano'] = [((.12, .07, .04), .34, 28, 18)]
def pele(b):
    """A rare skin rolled with its hair out, two thongs round it: the hair lies one way, parts where it is tied."""
    l, r = .430, .076; fx = (-.105, .112)
    def rel(X, A_):
        p = np.stack([X, A_ * r, 0 * X], -1).astype(F32); q = p + np.stack([.010 * (t.ruido(p, .04, 5, 2) - .5), 0 * X, 0 * X], -1).astype(F32); f1 = t.ruido(q, .0021, 3, 1, estica=((0, 1, 0), 8)); f2 = t.ruido(q, .0060, 4, 2, estica=((0, 1, 0), 5)); ti = np.minimum.reduce([passo(.0025, .026, np.abs(X - x)) for x in fx]); co = np.maximum.reduce([passo(.0036, .0030, np.abs(X - x)) for x in fx])
        return (.0035 * (f1 - .5) + .0075 * (f2 - .5) + .0045 * (t.ruido(p, .05, 6, 2) - .5)) * (.25 + .75 * ti) - .0085 * (1 - ti) + .0040 * co, dict(fita=co, listra=f1 * (1 - co))
    b.monta('pele-rolo', *rolo_('pelo', b, l, r, 4, 43, rel, lambda ro, A_, fa: .006 * passo(.5, .1, np.abs(fa - .55)) * (ro > .1) + .005 * np.sin(A_ * 3) * ro + .012 * passo(.86, 1.0, ro) * (.6 + .8 * t.ruido(np.stack([A_ * r, ro * 0, ro * 0], -1).astype(F32), .003, 7, 1)), 4, 14, .9, .011), lod=52); b.perto['pele-rolo'] = [((.12, .08, .04), .32, 28, 18)]
def plumas(b):
    """The long feathers of the forest bird, a sheaf tied at the quills."""
    n = 9; L, w = .405, .036; al, le = [], []
    def pena(nt, ns, det, cur):
        s, x = np.meshgrid(np.linspace(0, 1, nt), np.linspace(-1, 1, ns), indexing='ij'); la = w / 2 * np.clip(s / .16, 0, 1) ** .8 * (1 - .80 * np.clip((s - .72) / .28, 0, 1) ** 2.2) + .0007; z = x * la + cur * L * s ** 2 * .30; y = .0055 * (1 - x * x) * (la / (w / 2)) + .014 * np.sin(s * 2.6) - .012 * s
        if det: q = np.stack([s * L - np.abs(x) * la * 1.6, x * la, 0 * s], -1).astype(F32); y = y + .0016 * (t.ruido(q, .0022, 9, 1) - .5) * (np.abs(x) > .08) + .0014 * passo(.10, .04, np.abs(x)); 
        g = f.grade(np.stack([s * L, y, z], -1), uv=np.stack([s * L, x * w / 2], -1), A=dict(listra=passo(.10, .05, np.abs(x)).ravel(), tom=s.ravel())); return acima(g)
    for i in range(3): c = (-.35, .0, .32)[i]; a_ = pena(n_(330, 60), n_(46, 13), True, c); l_ = pena(8, 3, False, c); c2 = l_.copia(); c2.V = c2.V - [0, .0012, 0]; c2.F = c2.F[:, ::-1]; c2.uv = c2.uv + [0, w * 1.1]; a2 = a_.copia(); a2.V = a2.V - [0, .0012, 0]; a2.F = a2.F[:, ::-1]; b.poe('pena-%d' % i, junta(a_, a2), junta(f.fecha_normais(l_, 180), f.fecha_normais(c2, 180)), id=44, gaiola=.0050, peso=1.15)
    por = {0: [], 1: [], 2: []}; r_ = RNG(31)
    for i in range(n): s = (i - (n - 1) / 2) / ((n - 1) / 2); k = 0 if s < -.35 else 2 if s > .35 else 1; por[k].append(T(-.208 + r_.uniform(-.004, .004), .0060 + .018 * (1 - abs(s)) + .0035 * (i % 3), s * .013, -s * .20, 0, .012))
    C = via([(-.158, .024 + math.sin(q) * .0165, math.cos(q) * .0215) for q in np.linspace(0, TAU * 1.0, 13)], n_(160, 40)); C[:, 0] += .0014 * np.sin(np.linspace(0, 9, len(C))); b.poe('pena-fio', [corda(C + [q, 0, 0], .0020, .008) for q in (-.0042, 0, .0042)], f.vara(np.array([(-.0068, -.0012), (.0068, -.0012), (.0068, .0024), (-.0068, .0024)]), via([(-.158, .024 + math.sin(q) * .0165, math.cos(q) * .0215) for q in np.linspace(0, TAU, 13)], 9)[:-1], fecha=True, up=(1, 0, 0)), id=11, gaiola=.0070, peso=1.1)
    b.monta('plumas-feixe', *[('pena-%d' % k, *v) for k, v in por.items()], ('pena-fio', np.eye(4)), lod=118, duplo=True); b.perto['plumas-feixe'] = [((.02, .03, 0), .34, 30, 40)]
def trouxa(b):
    """Somebody's things tied in a cloth: its four corners knotted over what is in it."""
    w, d, h = .285, .25, .205; hb = h * .74; K = [(.40, 0), (.465, .045), (.497, .15), (.49, .30), (.42, .50), (.30, .70), (.17, .86), (.095, .96), (.075, 1.0)]; P = np.array(K) * [w, hb]; s0 = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    def sup(na, v, det):
        a = np.linspace(0, TAU, na + 1); q = np.stack([PchipInterpolator(s0, P[:, i])(np.asarray(v) * s0[-1]) for i in (0, 1)], 1); A_, R = np.meshgrid(a, q[:, 0], indexing='ij'); Y = np.broadcast_to(q[:, 1], A_.shape).copy(); y = Y / hb; qd = np.abs(np.cos(2 * (A_ - .5))) ** 1.6; R = R * (1 + .055 * np.cos(2 * A_ + 1) * (1 - y) + .05 * np.sin(3 * A_ + 2) * (1 - y) * passo(0, .3, y)); Y = Y + .012 * np.sin(2 * A_ + .3) * passo(.2, .7, y) * (1 - y) * 2
        if det: am = .22 * passo(.10, 1.0, y); ac = A_ + .13 * np.sin(4 * A_ + y * 3) + .05 * np.sin(9 * A_ + 2); lo = np.abs(np.cos(ac * 8 + 2.2 * np.sin(y * 5 + A_ * 2))) ** 1.3; q_ = np.stack([np.sin(A_) * .13, Y, np.cos(A_) * .13], -1).astype(F32); R = R * (1 - am * (1 - lo) * (.45 + .75 * t.ruido(q_, .06, 3, 2))) + .0060 * (t.ruido(q_, .045, 4, 2) - .5) + .0016 * (t.ruido(q_, .012, 5, 2) - .5)
        return f.limpa(f.grade(np.stack([R * np.sin(A_), Y, R * np.cos(A_) * d / w], -1), uv=np.stack([A_ * w * .44, np.broadcast_to(np.asarray(v), A_.shape) * s0[-1]], -1), A=dict(listra=(passo(.06, .03, np.abs(qd - .02)) * 0 + passo(.055, .03, np.abs(np.abs(np.cos(2 * (A_ - .5))) - .16))).ravel())))
    b.poe('trouxa-pano', sup(n_(420, 60), np.linspace(0, 1, n_(210, 50)), True), f.fecha_normais(sup(20, [0, .10, .27, .47, .70, 1.0], False), 89), id=45, gaiola=.0170, peso=.85)
    def orelha(ns, nt, det, sg):
        u, v = np.meshgrid(np.linspace(-1, 1, nt), np.linspace(0, 1, ns), indexing='ij'); la = .012 + .036 * np.sin(np.clip(v * 1.25, 0, 1) * math.pi * .62) * (1 - np.clip((v - .72) / .28, 0, 1)) ** .8; x = v * .098; y = .030 * np.sin(v * 2.5) - .030 * v ** 2 + .006 * (1 - u * u) + (.0050 * np.sin(u * 5 + v * 4) * v if det else 0) + (.0016 * (t.ruido(np.stack([x, u * .03, 0 * u], -1).astype(F32), .012, 6, 2) - .5) if det else 0); m = acima(f.grade(np.stack([x, y, u * la], -1), uv=np.stack([v * .10, u * .036], -1), A=dict(listra=passo(.10, .05, np.abs(np.abs(u) - .72)).ravel())))
        if sg < 0: m.F = m.F[:, ::-1]; m.uv = m.uv + [0, .08]; m.V = m.V - [0, .0016, 0]
        return m
    b.poe('trouxa-orelha', junta(orelha(n_(70, 16), n_(60, 14), True, 1), orelha(n_(70, 16), n_(60, 14), True, -1)), junta(f.fecha_normais(orelha(4, 3, False, 1), 180), f.fecha_normais(orelha(4, 3, False, -1), 180)), id=45, gaiola=.0085, peso=1.0)
    no = junta([f.varre(np.stack([np.cos(np.arange(n_(40, 12)) / n_(40, 12) * TAU) * .0150, np.sin(np.arange(n_(40, 12)) / n_(40, 12) * TAU) * .0115], 1) * 1.0, via([(-.034 * s, -.004, .010 * s), (-.012, .013 * s + .003, .004), (.012, -.006 * s + .004, -.004), (.034 * s, .002, -.010 * s)], n_(60, 16)), relevo=lambda u, v: .0022 * np.sin(v * 700) * .8) for s in S2]); b.poe('trouxa-no', no, f.fecha_normais(f.torno_leve([(.010, -.016), (.027, -.006), (.026, .008), (.0, .019)], 8, quina=89), 89), id=45, gaiola=.0160, peso=1.0)
    y1 = hb - .004; b.monta('trouxa', ('trouxa-pano', np.eye(4)), ('trouxa-orelha', *[T(0, y1 + .006, 0, q + .5) @ np.diag([k, k, k, 1]) for q, k in ((0, 1.0), (1.7, .86), (3.2, .96), (4.6, .80))]), ('trouxa-no', T(0, y1 + .006, 0, .4)), lod=86); b.perto['trouxa'] = [((0, .12, 0), .42, 24, 24)]
def novelos(b):
    """By the loom, the wool of the day: a coiled basket, the balls wound this way and that, the spindle stuck in them with what was spun last."""
    R, H = .118, .100; K = [(.80, 0), (.90, .03), (.985, .30), (1.0, .60), (.965, .90), (.955, 1.0), (.905, 1.0), (.90, .86), (.925, .55)]; P = np.array(K) * [R, H]; pr = liso(P, n_(420, 80)); vo = .0112
    def trans(u, v, a, y): k = v / vo; fi = np.floor(k); c = np.abs(np.sin(math.pi * k)) ** .62; pt = np.abs(np.sin((u / .0078 + .37 * fi + .30 * (k - fi)) * math.pi)) ** .8; q = np.stack([u, v, 0 * u], -1).astype(F32); return .0030 * c + .0011 * pt * c + .0010 * (t.ruido(q, .02, 3, 3) - .5) + .0016 * (t.ruido(q, .16, 5, 1) - .5), dict(listra=passo(.30, .10, c), fita=passo(.55, .75, np.sin(a * 12 + 2.2) * passo(.42, .50, y / H) * passo(.80, .72, y / H)))
    b.poe('cesto-palha', f.torno(pr, n_(900, 90), trans), f.torno_leve(P[[0, 2, 3, 5, 6, 8]], 20, quina=60), id=48, gaiola=.0120, peso=1.0)
    fu = np.linspace(0, 1, 6); r_ = RNG(41)
    def bola(nu, nv, det, seed):
        u, v = np.meshgrid(np.linspace(0, TAU, nu + 1), np.linspace(0, math.pi, nv), indexing='ij'); D = np.stack([np.sin(v) * np.sin(u), np.cos(v), np.sin(v) * np.cos(u)], -1); r0 = .0445; r = r0 * np.ones(u.shape) * (1 if det else 1.018); A_ = {}
        if det:
            q = RNG(100 + seed); alt = np.zeros(u.shape); fi = np.zeros(u.shape); om = np.zeros(u.shape)
            for k in range(6): # (the turns, a dozen strands side by side, each lot over the last)
                e = f.nrm(q.normal(size=3)); la = np.arcsin(np.clip(D @ e, -1, 1)); c0, w0 = q.uniform(-.25, .25), (9, .30, .26, .30, .22, .26)[k]; m = np.abs(la - c0) < w0; x = (la - c0) * r0 / .0031; h = np.abs(np.cos(math.pi * x)) ** .55; h = h * passo(w0, w0 - .03, np.abs(la - c0)); alt = np.where(m, .0009 * k + .0016 * h, alt); fi = np.where(m, h, fi)
            r = r + alt - .0022 + .0010 * (t.ruido((D * r0).astype(F32), .03, 50 + seed, 2) - .5); A_ = dict(dobra=passo(.55, .20, fi).ravel())
        m = f.limpa(f.grade(D * r[..., None], uv=np.stack([u * r0 * .8, -v * r0], -1), A=A_)); return fora(m, (0, 0, 0))
    for i in range(2): b.poe('novelo-%d' % i, bola(n_(460, 70), n_(240, 40), True, i), f.fecha_normais(bola(13, 8, False, i), 180), id=49, gaiola=.0062, peso=1.0)
    po = {0: [], 1: []}
    for i, (x, y, z, q) in enumerate(((-.052, .083, -.022, 1.0), (.040, .080, -.046, .94), (.050, .085, .038, .98), (-.030, .080, .054, .90), (.004, .128, .000, .88))): M = T(x, y, z, *r_.uniform(0, TAU, 3)); M[:3, :3] *= q; po[i % 2].append(M)
    ro, A2 = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, TAU, 14), indexing='ij'); fundo = acima(f.limpa(f.grade(np.stack([ro * R * .92 * np.sin(A2), .052 + 0 * ro, ro * R * .92 * np.cos(A2)], -1), uv=np.stack([ro * np.sin(A2), ro * np.cos(A2)], -1) * R))); ro, A2 = np.meshgrid([0, 1.0], np.linspace(0, TAU, 9), indexing='ij'); fl = acima(f.limpa(f.grade(np.stack([ro * R * .93 * np.sin(A2), .052 + 0 * ro, ro * R * .93 * np.cos(A2)], -1), uv=np.stack([ro * np.sin(A2), ro * np.cos(A2)], -1) * R))); b.poe('cesto-fundo', fundo, fl, id=48, gaiola=.0050, peso=.3)
    # (the spindle: a stick, its whorl, the cop of new thread)
    pf = np.array([(.0024, 0), (.0034, .040), (.0034, .052), (.0128, .054), (.0136, .060), (.0070, .066), (.0036, .068), (.0036, .230), (.0022, .245), (.0, .250)]); b.poe('fuso', f.torno(liso(pf, n_(420, 80)), n_(60, 16)), f.torno_leve(pf[[0, 3, 4, 6, 9]], 5, quina=70), id=58, gaiola=.0080, peso=.9)
    pc = np.array([(.0040, .074), (.0128, .086), (.0145, .104), (.0110, .140), (.0046, .178)]); b.poe('fuso-fio', f.torno(liso(pc, n_(330, 60)), n_(90, 24), lambda u, v, a, y: .0011 * np.abs(np.cos(math.pi * (v / .0030 + a / TAU * 2))) ** .6), f.torno_leve(pc[[0, 2, 3, 4]], 7, quina=89), id=49, gaiola=.0062, peso=1.0)
    F_ = T(.030, .060, .010, .4, .40, -.36); I = np.eye(4); b.monta('novelos-cesto', ('cesto-palha', I), ('cesto-fundo', I), ('fuso', F_), lod=62); b.monta('novelos', *[('novelo-%d' % k, *v) for k, v in po.items()], ('fuso-fio', F_), lod=96); b.perto['novelos'] = [((0, .10, 0), .30, 24, 34)]; b.perto['novelos-cesto'] = [((0, .08, 0), .34, 24, 20)]
def mantas(b):
    """The blanket of a cot, folded in three; clothes folded on a chest, the girdle left on them."""
    dobrada(b, 'manta', .405, .080, .285, 3, 7, 46, ((.120, .010), (.136, .0022), (.104, .0022)), 1.3, peso=.80); b.monta('manta-dobrada', ('manta', np.eye(4)), lod=40); b.perto['manta-dobrada'] = [((.05, .06, .05), .40, 26, 24)]
    dobrada(b, 'roupa-a', .345, .040, .255, 2, 11, 40, ((.130, .0060), (.143, .0016)), peso=.85); dobrada(b, 'roupa-b', .290, .036, .215, 2, 13, 41, ((.1080, .0050),), peso=.90)
    C = via([(-.105, .0785, .030), (-.075, .0790, -.020), (-.030, .0795, -.035), (.012, .0790, .000), (.050, .0795, .038), (.092, .0790, .020), (.110, .0775, -.030), (.080, .0790, -.062), (.040, .0795, -.050)], n_(420, 60)); b.poe('cinto', corda(C, .0046, .015, 4, 26), f.vara(f.redonda(4, .0052, .0046), via(C[::max(1, len(C) // 60)], 15)), id=47, gaiola=.0050, peso=1.1); b.monta('roupa-dobrada', ('roupa-a', np.eye(4)), lod=40); b.monta('roupa-crua', ('roupa-b', T(.006, .0375, -.002, .10)), ('cinto', np.eye(4)), lod=70); b.perto['roupa-dobrada'] = [((0, .05, .05), .36, 24, 24)]; b.perto['roupa-crua'] = [((0, .06, .03), .34, 24, 34)]


# ------------------------------ the standards and the cloaks: let fall, not drawn (cai.py) ------------------------------
def sinal(b, S, du, dv, L):
    """The patch sewn on a standard, following its cloth: undyed linen, a sun worked on it in yellow thread."""
    from scipy import ndimage as nd
    a, c, q0 = .172, .215, .445
    def nl(k, alto, det):
        g = np.linspace(-1, 1, k); u, v = np.meshgrid(g, g, indexing='ij'); s, q = L / 2 + a * (u + v) / 2, q0 + c * (u - v) / 2; amo = lambda ds, dq: np.stack([nd.map_coordinates(S[..., i], [np.clip((s + ds) / du, 0, S.shape[0] - 1.001), np.clip((q + dq) / dv, 0, S.shape[1] - 1.001)], order=1) for i in range(3)], -1); P = amo(0, 0); n = np.cross(amo(.008, 0) - amo(-.008, 0), amo(0, -.008) - amo(0, .008)); n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); n = n * np.sign(n[..., 2:].mean()); A_ = {}
        if det:
            x, y = s - L / 2, q - q0; r = np.hypot(x, y); bo = 1 - np.maximum(np.abs(u), np.abs(v)); sol = np.maximum(estrela(x, y, .098, 12, .52) * passo(.034, .038, r), passo(.0060, .0048, np.abs(r - .108))); mi = passo(.030, .027, r); cd = passo(.034, .026, np.abs(bo - .030)); li = passo(.012, .007, np.abs(bo - .115)); alto = alto + .0014 * sol + .0018 * mi + .0016 * cd * (1 + .5 * np.sin((u - v) * 150)) + .0004 * np.sin(np.arctan2(y, x) * 60) * sol + .0006 * li - .0012 * passo(.01, .0, bo); A_ = dict(listra=np.maximum(sol, li).ravel(), fita=np.maximum(cd, mi).ravel())
        m = f.grade(P + n * np.asarray(alto)[..., None], uv=np.stack([a * (u + v) / 2, -c * (u - v) / 2], -1), A=A_)
        if (m.copia().normais() @ np.array([0, 0, 1.0])).mean() < 0: m.F = m.F[:, ::-1]
        return m
    b.poe('est-sinal', nl(n_(300, 90), .0060, True), f.fecha_normais(nl(8, .0062, False), 180), id=55, gaiola=.0118, peso=1.15); b.monta('mastro-sinal', ('est-sinal', np.eye(4)), lod=24); b.perto['mastro-sinal'] = [((0, 1.67, .06), .34, 16, 6)]
def mastro(b):
    """A standard on its pole: the cloth sewn with whose it was, hung by rings from its bar, a fringe at its foot; the pole, its cross foot, its spear head."""
    yb, L, H = 2.118, .600, 1.165; nu, nv = n_(400, 130), n_(620, 200); du, dv = L / (nu - 1), H / (nv - 1); an = 7; W = .486
    # (at the bar a small fold falls from each ring; lower they run together into three, wide and heavy, and the hem swings a little)
    largas = lambda k: k + .055 * np.sin(TAU * k + .5) + .022 * np.sin(TAU * 2.3 * k + 2.0)
    def cai_(k, q):
        alto = np.clip(q / .34, 0, 1); alto = alto * alto * (3 - 2 * alto); c1 = np.cos(TAU * (an - 1) * k); c3 = np.cos(TAU * 3 * largas(k) + .7 + .5 * q); z = .010 * (1 - alto) * c1 + (.0245 + .007 * np.sin(4.1 * k + 1)) * alto * (np.sign(c3) * np.abs(c3) ** .84)
        x = (k - .5) * W * (1 - .035 * np.sin(math.pi * q)) + .0045 * alto * np.sin(TAU * 6 * largas(k) + 1.4 + q); y = yb - .012 - q * H + .0085 * (1 - alto) * (np.abs(np.sin(math.pi * (an - 1) * k)) * -1) + .008 * q * np.sin(3.4 * k + .8); z = .050 + z + .010 * q * np.sin(2.2 * k + .3); return np.stack([x, y, z + np.exp(-(x / .036) ** 2) * .004 * np.log1p(np.exp((.034 - z) / .004))], -1)   # (before its pole, never through it)
    s_, t_ = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); S = cai_(s_, t_)
    def m_(s, q):
        x, y = s - L / 2, q; ax = np.abs(x); bo = np.maximum.reduce([passo(.0065, .0055, np.abs(ax - (L / 2 - .030))), passo(.0022, .0014, np.abs(ax - (L / 2 - .045))), passo(.0065, .0055, np.abs(y - .075)) * (ax < L / 2 - .02), passo(.0065, .0055, np.abs(y - (H - .120))) * (ax < L / 2 - .02), passo(.0022, .0014, np.abs(y - .090)), passo(.0022, .0014, np.abs(y - (H - .135)))])
        lo = 0 * x
        for yy in (.80, .90): lo = np.maximum(lo, passo(.026, .023, np.abs((x + .3) % .075 - .0375) * 1.25 + np.abs(y - yy) * 1.0) - passo(.013, .010, np.abs((x + .3) % .075 - .0375) * 1.25 + np.abs(y - yy)))
        return np.clip(np.maximum(bo, lo * (ax < L / 2 - .05)), 0, 1)
    def folha_dupla(P, uv, esp, m, alta):
        n = f.grade(P).normais().reshape(P.shape); n = n * np.sign(n[..., 2].mean()); r = np.zeros(P.shape[:2]); r[1:-1, 1:-1] = 1; li = m[..., None] if alta else 0
        pa, pv = P + n * (esp * r[..., None] + .0011 * li), P - n * (esp * r[..., None]); A_ = lambda: dict(listra=m.ravel(), fita=0 * m.ravel()) if alta else {}; a = f.grade(pa, uv=uv, A=A_()); v = f.grade(pv, uv=uv, A=A_())
        if (a.copia().normais() @ np.array([0, 0, 1.0])).mean() < 0: a.F = a.F[:, ::-1]
        if (v.copia().normais() @ np.array([0, 0, 1.0])).mean() > 0: v.F = v.F[:, ::-1]
        return junta(a, v)
    r1 = t.ruido(np.stack([s_ * L, t_ * H, 0 * s_], -1).astype(F32), .05, 4, 3) - .5; m1 = m_(s_ * L, t_ * H); nz = f.grade(S).normais().reshape(S.shape); nz = nz * np.sign(nz[..., 2].mean()); al = folha_dupla(S + nz * (.0026 * r1)[..., None], np.stack([s_ * L, -t_ * H], -1), .0011, m1, True)
    # (the light one: one sheet, seen from both sides, its columns on the ridges and the hollows — of the small folds at the bar and of the wide ones, that lean a
    # little on their way down, and the columns with them)
    g = np.linspace(0, 1, 4001); fase = (3 * largas(g) + .7 / TAU) * 5; k = np.arange(math.ceil(fase[0]), math.floor(fase[-1]) + 1); kc = np.unique(np.r_[0, np.interp(k, fase, g), np.arange(13) / 12, 1]); q = [0.0]
    for x in kc[1:-1]:
        if x - q[-1] > .024 and x < .980: q.append(float(x))
    kc = np.r_[q, 1.0]; qc = np.array([0, .055, .12, .20, .31, .47, .64, .82, 1.0]); s1, t1 = np.meshgrid(kc, qc, indexing='ij'); s1 = s1 - .5 / (TAU * 3) * t1 * np.sin(math.pi * s1) ** .5 * passo(.10, .34, t1); le = f.grade(cai_(s1, t1), uv=np.stack([s1 * L, -t1 * H], -1))
    if (le.copia().normais() @ np.array([0, 0, 1.0])).mean() < 0: le.F = le.F[:, ::-1]
    b.poe('est-pano', al, f.fecha_normais(le, 100), id=50, gaiola=.0125, peso=1.0); ia = np.round(np.linspace(0, nu - 1, an)).astype(int)
    sinal(b, S, du, dv, L)
    # (the fringe: little tassels along the hem)
    be = S[:, -1]; q = np.linspace(0, len(be) - 1, 13); fr = [T(float(np.interp(i, np.arange(len(be)), be[:, 0])), float(np.interp(i, np.arange(len(be)), be[:, 1])) - .052, float(np.interp(i, np.arange(len(be)), be[:, 2])), i) for i in q]; pr_ = np.array([(.0072, 0), (.0088, .010), (.0070, .034), (.0040, .0405), (.0062, .046), (.0040, .054)]); b.poe('est-franja', f.torno(liso(pr_, n_(60, 16)), n_(60, 14), lambda u, v, a, y: .0016 * np.abs(np.sin(a * 7)) * (y < .040)), f.torno_leve(pr_[[0, 1, 3, 5]], 4, quina=89), id=51, gaiola=.0056, peso=.9)
    b.monta('mastro-pano', ('est-pano', np.eye(4)), ('est-franja', *fr), lod=190, duplo=True); b.perto['mastro-pano'] = [((0, 1.65, .05), .9, 18, 6), ((0, 1.10, .05), .5, 14, 10)]
    # the pole, its bar with the rings, its foot of two crossed timbers, its head
    ha = np.array([(.0185, .03), (.0190, .60), (.0205, .64), (.0190, .68), (.0180, 1.6), (.0172, 2.215)]); b.poe('est-haste', f.torno(liso(ha, n_(900, 80)), n_(90, 18), lambda u, v, a, y: .0009 * (t.ruido(np.stack([np.cos(a) * .02, y * .1, np.sin(a) * .02], -1).astype(F32), .02, 3, 2) - .5) - .0016 * passo(.0022, .0008, np.abs(((y - .62) % .60) - .30))), f.torno_leve(ha[[0, 2, 5]], 10), id=52, gaiola=.0050, peso=.42)
    tr = f.varre(f.redonda(n_(40, 12), .0108), np.stack([np.linspace(-.285, .285, n_(200, 24)), 0 * np.linspace(0, 1, n_(200, 24)), 0 * np.linspace(0, 1, n_(200, 24))], 1), relevo=lambda u, v: .0010 * (t.ruido(np.stack([u * .1, v, 0 * u], -1).astype(F32), .01, 4, 2) - .5)); b.poe('est-barra', tr, f.vara(f.redonda(5, .0118), np.array([(-.285, 0, 0), (0, 0, 0), (.285, 0, 0)])), id=52, gaiola=.0045, peso=.6)
    pe = Des(.52, .056, 2600); b.prancha('est-pe', .52, .050, .060, None, r=.006, id=52, ch=.006, passo=.0024, peso=.6)
    pt = np.array([(.0165, 0), (.0250, .010), (.0165, .022), (.0140, .030), (.0225, .050), (.0215, .070), (.0110, .100), (.0012, .132)]); b.poe('est-ponta', f.torno(liso(pt, n_(90, 24)), n_(90, 24), lambda u, v, a, y: -.0014 * passo(.35, .0, np.abs(np.cos(a * 2))) * (y > .034)), f.torno_leve(pt[[0, 1, 2, 4, 5, 7]], 11, quina=89), id=53, gaiola=.0045, peso=1.0); b.poe('est-bola', f.torno(liso(np.array([(.002, -.018), (.0165, -.008), (.0165, .008), (.002, .018)]), n_(40, 12)), n_(60, 16)), f.torno_leve([(.002, -.018), (.0175, -.007), (.0175, .007), (.002, .018)], 10, quina=89), id=53, gaiola=.0040, peso=.9)
    b.poe('est-anel', f.varre(f.redonda(n_(18, 8), .0022), B.roda(.0150, n_(60, 18)), fecha=True, up=(0, 1, 0)), tubo_leve(B.roda(.0150, 6), .0026, 3, True), id=53, gaiola=.0030, peso=.7); an_ = [T(float(S[i, 0, 0]), yb, .0285, 0, math.pi / 2, 0) for i in ia]
    b.monta('mastro-haste', ('est-haste', np.eye(4)), ('est-barra', T(0, yb, .0285)), ('est-pe', T(0, .026, 0, math.pi / 4), T(0, .0262, 0, -math.pi / 4)), ('est-ponta', T(0, 2.213, 0)), ('est-bola', T(.292, yb, .0285, 0, 0, -math.pi / 2), T(-.292, yb, .0285, 0, 0, math.pi / 2)), ('est-anel', *an_), lod=150); b.perto['mastro-haste'] = [((0, 2.20, 0), .5, 20, 8), ((0, .12, 0), .9, 24, 20)]
def manto(b):
    """The cloak of who is on duty, on its peg: gathered at the neck, its folds opening down the wall, one front lapped over the other, a woven band along its edges."""
    y0, zp, n = .932, -.078, 4.35; meio = math.pi / 2 * .985
    psi = lambda p: p + .085 * np.sin(2.9 * p + .6) + .030 * np.sin(8.3 * p + 2.0); aba = lambda q: .16 - .34 * q + .035 * np.sin(5.2 * q + .4)
    larg = lambda q: .036 + .164 * np.clip(q, 0, 1) ** .66; barra = lambda p: .014 + .020 * (.5 + .5 * np.sin(2.6 * p + 1.1)) + .006 * np.sin(9.5 * p)
    def pele_(p, q, det):
        W, D = larg(q), .028 + .056 * np.clip(q, 0, 1) ** .7; a = p * meio; c = .5 + .5 * np.cos(TAU * n * psi(p) + .55 * np.sin(3.1 * q + 2.2 * p)); am = (.0008 + .040 * np.clip(q, 0, 1) ** 1.05) * (.70 + .30 * np.sin(5.9 * p + 1.7)); parte = passo(.38, .92, q) * (np.exp(-((p + .42) / .17) ** 2) + .8 * np.exp(-((p - .60) / .16) ** 2)); fo = am * ((c ** .66 - .42) * (1 - .35 * parte) + .42 * parte * (np.abs(np.cos(TAU * n * psi(p) + 1.0 + .5 * q)) ** .8 - .45))
        A_ = {}
        if det:
            x = np.stack([p * W * 1.4, q * y0, 0 * p], -1).astype(F32); fo = fo + .0052 * np.exp(-((q - .16) / .10) ** 2) * np.sin(52 * (q + .22 * p * p) + 3 * np.sin(4 * p)) * (.5 + .5 * np.cos(TAU * n * psi(p))) + .0020 * (t.ruido(x, .045, 5, 2) - .5)
            d = (aba(q) - p) * W * 1.45; h = (1 - q) * (y0 - barra(p)); fo = fo + .0068 * passo(-.0004, .0016, d) * passo(.02, .10, q); li = np.maximum.reduce([passo(.0100, .0090, np.abs(h - .044)), passo(.0022, .0014, np.abs(h - .064)), passo(.0085, .0075, np.abs(d - .0185)) * (d > 0) * passo(.05, .09, q), passo(.0020, .0012, np.abs(d - .0335)) * passo(.05, .09, q)]); fo = fo + .0006 * li; A_ = dict(listra=li.ravel(), fita=0 * li.ravel())
        gola = passo(.052, .044, q); fo = fo * (1 - gola) + gola * (.0050 * np.sin(math.pi * np.clip(q / .050, 0, 1)) ** .7 + (.0006 * np.sin(TAU * 11 * p + 1.3 * np.sin(5 * p)) if det else 0)) # (the collar: a band sewn over the gathers)
        nx, nz = np.sin(a) * D, np.cos(a) * W; k = np.hypot(nx, nz); X = W * np.sin(a) + fo * nx / k; Z = zp + .004 + D * np.cos(a) ** .85 + fo * nz / k; return np.stack([X, y0 - np.clip(q, 0, 1) * (y0 - barra(p)), np.maximum(Z, zp + .001)], -1), A_
    p, q = np.meshgrid(np.linspace(-1, 1, n_(900, 260)), np.linspace(0, 1, n_(560, 160)), indexing='ij'); P, A_ = pele_(p, q, True); al = f.grade(P, uv=np.stack([p * .30, -q * .92], -1), A=A_)
    # (the light one bends where the folds do: a column at every ridge and every hollow; its hem turned in)
    g = np.linspace(-1, 1, 4001); fase = n * psi(g) * 4; k = np.arange(math.ceil(fase[0]), math.floor(fase[-1]) + 1); pc = np.unique(np.r_[-1, np.interp(k, fase, g), 1]); pc = pc[np.r_[True, np.diff(pc) > .014]]; qc = np.array([0, .025, .052, .15, .30, .52, .76, 1.0]); p1, q1 = np.meshgrid(pc, qc, indexing='ij'); L_, _ = pele_(p1, q1, False); dentro = L_[:, -1:] * [.94, 1, 1] + [0, .012, -.012]; L_ = np.concatenate([L_, dentro], 1); uv = np.stack([np.repeat(p1[:, :1], len(qc) + 1, 1) * .30, np.c_[-q1 * .92, -np.full((len(pc), 1), .932)]], -1); le = f.grade(L_, uv=uv)
    for m in (al, le):
        if (m.copia().normais() @ np.array([0, 0, 1.0])).mean() < 0: m.F = m.F[:, ::-1]
    b.poe('manto-pano', al, f.fecha_normais(le, 100), id=54, gaiola=.0200, peso=.80)
    C = via([(-.012, y0 - .008, zp + .030), (-.013, y0 + .005, zp + .022), (0, y0 + .013, zp + .014), (.013, y0 + .005, zp + .022), (.012, y0 - .008, zp + .030)], n_(90, 24)); b.poe('manto-laco', corda(C, .0030, .010), f.vara(f.redonda(3, .0036), C[np.linspace(0, len(C) - 1, 6).astype(int)]), id=54, gaiola=.0040, peso=.8); b.monta('manto', ('manto-pano', np.eye(4)), ('manto-laco', np.eye(4)), lod=110); b.perto['manto'] = [((0, .62, 0), .6, 18, 6), ((0, .86, 0), .24, -16, 10)]


# ------------------------------ the feast ------------------------------
GOMO, EIXO = .42, .108   # (the length of one, its axis' height over its foot)
def guirlanda(b):
    """A length of garland, to be hung one after another from column to column: laurel laid leaf over leaf, all one way, on its rope; roses in it, or — in the cold — cones and red berries."""
    L = GOMO; r_ = RNG(61); GA = math.pi * (3 - 5 ** .5); up = T(0, EIXO, 0)
    def folhinha(nt, ns, det, s=0):   # (one leaf: along +Y from its stalk, its face to +Z, its paler back)
        m = f.folha(.084, .0360, lambda q: (q * .98, (.13 - .10 * s) * q * q - .04 * math.sin(q * 3 + s)), n=(nt, ns), fundo=.26 + .1 * s, nervura=.075 if det else 0, ponta=1.12, base=.10)
        if det: u, v = m.uv[:, 0], m.uv[:, 1]; ve = np.abs(((v - np.abs(u) * 1.15) / .0074) % 1 - .5) * 2; m = m.desloca(-.00042 * passo(.24, .02, ve) * passo(.0006, .0020, np.abs(u)) + .0005 * np.sin(v * 160 + 40 * np.abs(u)) * passo(.006, .012, np.abs(u))); m.A['nervo'] = np.maximum(passo(.0012, .0005, np.abs(u)), .5 * passo(.22, .04, ve)).astype(F32); m.A['ponta'] = passo(.5, 1.0, v / .084).astype(F32); m.A['verso'] = np.zeros(len(m.V), F32)
        m = f.limpa(m); v_ = m.copia(); v_.V = v_.V - m.normais() * .0007; v_.F = v_.F[:, ::-1]
        if det: v_.A['verso'] = np.ones(len(v_.V), F32)
        else: v_.uv = v_.uv + [.040, 0]
        if (m.normais() @ np.array([0, 0, 1.0])).mean() < 0: m.F, v_.F = m.F[:, ::-1], v_.F[:, ::-1]
        return m, v_
    def leve_(s):   # (the leaf that hangs: folded along its rib, two halves that take the light each its own way; its face and its back)
        z = lambda q: (.13 - .10 * s) * q * q - .04 * math.sin(q * 3 + s); h, w = .084, .0360; q = .47; out = []
        for lado in (0, 1):
            m = f.Malha(np.array([(0, .012 * h, z(.012) * h), (w * .48, q * .98 * h, z(q) * h - (.26 + .1 * s) * w * .46), (0, .975 * h, z(1) * h), (-w * .48, q * .98 * h, z(q) * h - (.26 + .1 * s) * w * .46)]), np.array([[0, 1, 2, 2], [0, 2, 3, 3]]), uv=np.array([(0, .012 * h), (w * .48, q * h), (0, h * .985), (-w * .48, q * h)]) + [.040 * lado, 0])
            if lado: m.V = m.V - [0, 0, .0008]; m.F = m.F[:, [0, 2, 1, 1]] if m.F.shape[1] == 3 else np.array([[0, 2, 1, 1], [0, 3, 2, 2]])
            out.append(m)
        return out
    def poe_(x, a, tilt, r0, rola=0.0, e=1.0):   # (its stalk at (x, r0) round the rope, laid along +X, opening outward by tilt)
        ra = np.array([0, math.cos(a), math.sin(a)]); Y = np.array([math.cos(tilt), 0, 0]) + ra * math.sin(tilt); Z = np.array([-math.sin(tilt), 0, 0]) + ra * math.cos(tilt); X = np.cross(Y, Z); c, q = math.cos(rola), math.sin(rola); M = np.eye(4); M[:3, 0], M[:3, 2] = (X * c + Z * q) * e, (Z * c - X * q) * e; M[:3, 1] = Y * e; M[:3, 3] = np.array([x, 0, 0]) + ra * r0; return M
    af = [junta(*folhinha(n_(90, 26), n_(44, 13), True, s)) for s in (0, 1)]; N = 78; al = []
    for i in range(N):
        x = -L / 2 + L * i / N; M = poe_(x, i * GA + r_.uniform(-.2, .2), r_.uniform(.16, .40), .013, r_.uniform(-.35, .35), r_.uniform(.82, 1.05)); v = r_.uniform(0, 1)
        for d in (-L, 0, L): M2 = M.copy(); M2[0, 3] += d; q = af[i % 2].copia().move(M2); k = q.V[:, 0]; (k.max() > -L / 2 - .01 and k.min() < L / 2 + .01) and al.append(tom(q, v))
    mi = f.varre(f.redonda(n_(24, 10), .019), np.stack([np.linspace(-L / 2 - .01, L / 2 + .01, n_(60, 12)), 0 * np.linspace(0, 1, n_(60, 12)), 0 * np.linspace(0, 1, n_(60, 12))], 1), tampas=False); al.append(tom(mi, .0)); lx = np.array([-L / 2, -L / 6, L / 6, L / 2]); le = f.vara(f.redonda(8), np.stack([lx, 0 * lx, 0 * lx], 1), escala=np.array([.032, .033, .031, .032]), up=(0, 1, 0))
    b.poe('gomo-corpo', junta(*al), f.fecha_normais(le, 180), id=80, gaiola=.020, peso=1.0)
    for s in (0, 1): a_, v_ = folhinha(n_(130, 30), n_(60, 15), True, s); l_, w_ = leve_(s); b.poe('gomo-folha-%d' % s, tom(junta(a_, v_), .35 + .4 * s), junta(f.fecha_normais(l_, 180), f.fecha_normais(w_, 180)), id=80, gaiola=.0085, peso=1.1)
    fo = {0: [], 1: []}; nf = 40; [fo[i % 2].append(up @ poe_(-L / 2 + L * (i + .3) / nf, i * GA * 1.0 + .9, r_.uniform(.14, .62), .0315, r_.uniform(-.6, .6), r_.uniform(.88, 1.12))) for i in range(nf)]
    b.monta('gomo-verde', ('gomo-corpo', up), *[('gomo-folha-%d' % k, *v) for k, v in fo.items()], lod=70, duplo=True); b.perto['gomo-verde'] = [((0, EIXO, 0), .46, 10, 18), ((0, EIXO, .03), .20, 20, 30)]
    # (the rose: its petals one after another round the bud by the golden turn, as a rose has them — never in rings —, each lip rolled back; a floor of its own
    # colour under them, that no ray falls through)
    def rosa(R, H, seed):
        q = RNG(seed); al = []; NP = 17
        for k in range(NP):
            u = k / (NP - 1); r1, h1, ab = 1.0 - .80 * u ** .85, .60 + .44 * u ** .75, .80 + .44 * u
            a0 = k * GA + q.uniform(-.12, .12); s_, t_ = np.meshgrid(np.linspace(-1, 1, n_(46, 14)), np.linspace(0, 1, n_(40, 12)), indexing='ij'); la = ab * (.35 + .65 * np.sin(math.pi * np.clip(t_, 0, 1) ** .8 * .62)) / math.sin(math.pi * .62); a = a0 + s_ * la; lip = np.clip((t_ - .74) / .26, 0, 1) ** 1.6; bico = 1 - .13 * np.abs(s_) ** 2.4 * t_
            r = R * r1 * (.10 + .90 * np.clip(t_, 0, 1) ** .72) * bico + R * .15 * lip * (1 - .75 * u) + .0010 * np.sin(s_ * 5 + k) * t_; z = H * h1 * (np.clip(t_, 0, 1) ** 1.25) * bico - H * .20 * lip; P = np.stack([r * np.sin(a), r * np.cos(a), z + .0012], -1); g = f.grade(P, uv=np.stack([s_ * .01, t_ * .02], -1), A=dict(ponta=(t_ * 1.0).ravel(), nervo=(.30 * passo(.10, .03, np.abs((s_ * 6) % 1 - .5))).ravel(), verso=np.zeros(s_.size, F32))); g2 = g.copia(); g2.V = g2.V - g.normais() * .0004; g2.F = g2.F[:, ::-1]; al += [tom(g, .2 + .5 * u), tom(g2, .2 + .5 * u)]
        fu = f.torno(liso(np.array([(R * 1.20, -.0010), (R * 1.02, .0030), (R * .70, H * .42), (R * .24, H * .66), (.0, H * .68)]), n_(60, 14)), n_(80, 20)).move(T(0, 0, 0, 0, math.pi / 2, 0)); fu.A['ponta'] = np.full(len(fu.V), .22, F32); return junta(*al, tom(fu, .2))
    for k, (R, H, id_) in enumerate(((.0310, .0265, 81), (.0235, .0215, 82))): pr = [(R * 1.10, .0), (R * .92, H * .66), (R * .40, H * 1.02), (0, H * .98)] if not k else [(R * 1.12, .0), (R * .72, H * .94), (0, H * 1.02)]; le = f.torno_leve(pr, 8 - k, quina=89); le = le.move(T(0, 0, 0, 0, math.pi / 2, 0)); b.poe('gomo-rosa-%d' % k, rosa(R, H, 70 + k), le, id=id_, gaiola=.0130, peso=1.25)
    def fl(x, a, r0): ra = np.array([0, math.cos(a), math.sin(a)]); M = np.eye(4); M[:3, 2] = f.nrm(ra + [.10 * math.sin(a * 3), 0, 0]); M[:3, 0] = f.nrm(np.cross([0, 1.0, .01], M[:3, 2])); M[:3, 1] = np.cross(M[:3, 2], M[:3, 0]); M[:3, 3] = np.array([x, 0, 0]) + ra * r0; return up @ M
    b.monta('gomo-flores', ('gomo-rosa-0', fl(-.150, 1.15, .034), fl(-.010, 1.75, .034), fl(.125, .75, .034)), ('gomo-rosa-1', fl(-.080, 2.35, .036), fl(.060, 1.20, .036), fl(.185, 2.05, .035), fl(-.045, .35, .035)), lod=54, duplo=True); b.perto['gomo-flores'] = [((0, EIXO, .03), .30, 20, 12)]
    # (the winter's: a cone with its scales, a bunch of berries)
    pp = np.array([(.0040, -.030), (.0165, -.022), (.0205, -.006), (.0170, .012), (.0085, .028), (.0, .034)]); al = f.torno(liso(pp, n_(300, 60)), n_(240, 44), lambda u, v, a, y: (lambda k: (lambda fi: (lambda c, q: (.0052 * np.clip(1 - np.abs(c) * 1.7, 0, 1) ** .55 * q ** 1.3 - .0018, dict(ponta=np.clip(q * 1.2 - .3, 0, 1), nervo=passo(.12, .0, q))))(((a / TAU * 9 + .5 * (fi % 2)) % 1 - .5) * 2, k - fi))(np.floor(k)))(v / .0068)); b.poe('gomo-pinha', tom(al, .5), f.torno_leve(pp[[0, 1, 3, 5]] * [1.10, 1.02], 7, quina=89), id=83, gaiola=.0065, peso=1.1)
    bg = [(.0, .0095, .0), (.0110, .0070, .0030), (-.0100, .0075, .0050), (.0020, .0070, .0120), (-.0020, .0065, -.0115), (.0055, .0150, .0035)]; esf = lambda c: fora(f.limpa(f.grade((lambda u, v: np.stack([np.sin(v) * np.sin(u), np.cos(v), np.sin(v) * np.cos(u)], -1) * .0068 + c)(*np.meshgrid(np.linspace(0, TAU, n_(40, 14) + 1), np.linspace(0, math.pi, n_(24, 9)), indexing='ij')), uv=None)), c); b.poe('gomo-baga', tom(junta(*[esf(np.array(c)) for c in bg]), .5), f.torno_leve([(.0170, .0010), (.0165, .0090), (.0085, .0195), (0, .0222)], 6, quina=89), id=84, gaiola=.0082, peso=1.3)
    def fp(x, a, r0, g): M = np.eye(4); ra = np.array([0, math.cos(a), math.sin(a)]); M[:3, 1] = f.nrm(np.array([math.cos(g), 0, 0]) + ra * math.sin(g)); M[:3, 2] = f.nrm(np.cross([0, .3, 1.0], M[:3, 1])); M[:3, 0] = np.cross(M[:3, 1], M[:3, 2]); M[:3, 3] = np.array([x, 0, 0]) + ra * r0; return up @ M
    b.monta('gomo-pinhas', ('gomo-pinha', fp(-.130, 1.2, .046, .5), fp(.020, 1.9, .046, .3), fp(.150, .9, .046, .6)), ('gomo-baga', *[fp(x, a, .036, math.pi / 2) for x, a in ((-.190, 1.9), (-.065, .8), (-.020, 2.5), (.080, 1.25), (.110, 2.4))]), lod=44, duplo=True); b.perto['gomo-pinhas'] = [((0, EIXO, .03), .32, 20, 16)]
def laco(b):
    """The ribbon that ties it to the column: a knot, two loops, two tails that hang and turn. (Its back at z = 0; the knot at y = .400)"""
    w = .038; y0 = .400
    def faixa(C, W, n, k, det, forma=lambda q: 1 + 0 * q, corte=0.0):
        C = via(C, n); q = np.linspace(0, 1, n); W = np.stack([np.interp(q, np.linspace(0, 1, len(W)), np.asarray(W, float)[:, i]) for i in range(3)], 1); tg = f.nrm(np.gradient(C, axis=0)); W = f.nrm(W - tg * (W * tg).sum(1, keepdims=True)); N_ = np.cross(tg, W); s = np.linspace(-1, 1, k); la = forma(q)[:, None, None]; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        cu = corte * np.clip((q - .80) / .20, 0, 1)[:, None] * (1 - np.abs(s))[None] if corte else np.zeros((n, k)); P = C[:, None] + W[:, None] * s[None, :, None] * w / 2 * la - tg[:, None] * cu[..., None]
        if det: x = np.stack([np.broadcast_to(s * w / 2, (n, k)), np.broadcast_to(dv[:, None], (n, k)), 0 * np.zeros((n, k))], -1).astype(F32); fr = (1 - la[..., 0]) * 1.6; P = P + N_[:, None] * (.0016 * (t.ruido(x, .03, 3, 2) - .5) + .0016 * fr * np.sin(s * 11)[None])[..., None]
        uv = np.stack([np.broadcast_to(s * w / 2, (n, k)), np.broadcast_to(-dv[:, None], (n, k))], -1); li = np.broadcast_to(np.maximum(passo(.10, .06, np.abs(np.abs(s) - .74)), 0), (n, k)); A_ = lambda: dict(listra=li.ravel().astype(F32)) if det else {}; a = f.grade(P + N_[:, None] * .0006, uv=uv, A=A_()); v = f.grade(P - N_[:, None] * .0006, uv=uv + [w * 1.15, 0], A=A_())
        for m, q_ in ((a, 1), (v, -1)):
            if (m.copia().normais().reshape(n, k, 3) * N_[:, None]).sum() * q_ < 0: m.F = m.F[:, ::-1]
        return a, v
    def par(nome, C, W, nl, kl, n, forma=lambda q: 1 + 0 * q, corte=0.0): b.poe(nome, faixa(C, W, n_(n, 40), n_(26, 9), True, forma, corte)[0], f.fecha_normais(faixa(C, W, nl, kl, False, forma, corte)[0], 180), id=85, gaiola=.0085, peso=1.0)   # (one sheet, seen from both its sides: twice the points where it turns)
    fr = lambda q: .34 + .66 * np.sin(math.pi * np.clip(q, 0, 1)) ** .55
    par('laco-alca-d', [(.004, y0, .020), (.046, y0 + .016, .040), (.100, y0 + .018, .038), (.126, y0 + .002, .024), (.102, y0 - .010, .010), (.048, y0 - .004, .008), (.004, y0, .012)], [(.0, 1, .15), (-.1, 1, .1), (.1, 1, .0), (.0, 1, .1), (0, 1, 0)], 14, 2, 300, fr); par('laco-alca-e', [(-.004, y0, .020), (-.042, y0 + .010, .042), (-.092, y0 + .004, .040), (-.116, y0 - .016, .026), (-.094, y0 - .024, .011), (-.046, y0 - .010, .008), (-.004, y0, .012)], [(.0, 1, .15), (.12, 1, .1), (.15, 1, .0), (.1, 1, .1), (0, 1, 0)], 14, 2, 300, fr)
    qd = lambda q: .42 + .58 * np.clip(q / .22, 0, 1) ** .7
    par('laco-ponta-d', [(.004, y0 - .004, .020), (.026, y0 - .070, .026), (.050, y0 - .170, .012), (.046, y0 - .270, .020), (.066, y0 - .385, .010)], [(1, 0, .2), (1, .1, -.25), (1, .1, .45), (1, .1, -.30), (1, .1, .25)], 12, 3, 420, qd, .016); par('laco-ponta-e', [(-.004, y0 - .004, .020), (-.024, y0 - .060, .028), (-.036, y0 - .140, .014), (-.056, y0 - .220, .020), (-.054, y0 - .310, .010)], [(1, 0, -.2), (1, -.1, .30), (1, -.1, -.40), (1, -.1, .30), (1, -.1, -.20)], 11, 3, 360, qd, .016)
    pn = np.array([(.0090, -.0190), (.0135, -.0120), (.0150, .0), (.0135, .0120), (.0090, .0190)]); no = f.torno(liso(pn, n_(80, 24)), n_(130, 30), lambda u, v, a, y: .0012 * np.sin(a * 7 + 1.5 * np.sin(y * 120)) + .0006 * np.sin(a * 17)); b.poe('laco-no', no, f.torno_leve(pn[[0, 2, 4]], 7, quina=89), id=85, gaiola=.0040, peso=1.0)
    I = np.eye(4); b.monta('laco', *[(k, I) for k in ('laco-alca-d', 'laco-alca-e', 'laco-ponta-d', 'laco-ponta-e')], ('laco-no', T(0, y0, .016, 0, 0, .12)), lod=60, duplo=True); b.perto['laco'] = [((0, .25, .02), .46, 14, 6)]


# ------------------------------ the writings ------------------------------
def tracos(D, x0, x1, y0, y1, linhas, seed, alto, mat_, col=1, ar=.016):
    """Lines of a running hand: each word one stroke of unequal humps, now and then one that climbs or falls out of the line — it looks written and says nothing: no letter, no sign of anybody's."""
    r_ = RNG(700 + seed); lc = (x1 - x0 - ar * (col - 1)) / col; hl = (y1 - y0) / linhas; F_ = []
    for q in range(col):
        for j in range(linhas):
            y = y1 - hl * (j + .55); x = x0 + q * (lc + ar) + hl * r_.uniform(0, .15); fim = x0 + q * (lc + ar) + lc * (1 if j % 7 < 6 else r_.uniform(.35, .7))
            while x < fim - hl * .9:
                n_h = int(r_.integers(3, 9)); w = hl * r_.uniform(.19, .27); P_ = [(x, y - hl * .10)]
                for i in range(n_h):
                    if x + w * 2 > fim: break
                    k = r_.uniform(0, 1); al_, ba_ = hl * r_.uniform(.07, .15), hl * r_.uniform(.08, .13)
                    if k > .90: al_ = hl * r_.uniform(.26, .34)
                    elif k < .08: ba_ = hl * r_.uniform(.26, .34)
                    P_ += [(x + w * r_.uniform(.42, .62), y + al_), (x + w * r_.uniform(.92, 1.08), y - ba_)]; x += w * r_.uniform(.92, 1.12)
                P_.append((x + w * .55, y - hl * r_.uniform(-.02, .06))); F_.append(P_); x += w * .55 + hl * r_.uniform(.24, .40)
    D.poe(D.m(lambda c, p: [c.drawPath(mo.fita(np.array(q) if len(q) == 2 else mo.curva(q, 5), hl * .050), p) for q in F_]), alto, mat_, .0006); return D
def rolos(b):
    """Rolls of a people's sheets: the ends show their turns, a cord round two of them, its bit of clay."""
    r, l = .0252, .245; Gz = lambda x, y, z, g=0: T(x, y - r, z, math.pi / 2) @ f.mat(np.eye(3), (0, r, 0)) @ T(0, 0, 0, 0, g) @ f.mat(np.eye(3), (0, -r, 0))
    def rel(s):
        def fn(X, A_): p = np.stack([X, np.cos(A_) * r, np.sin(A_) * r], -1).astype(F32); fi = t.ruido(p, .0016, 3 + s, 1, estica=((1, 0, 0), 14)); return .0010 * (fi - .5) + .0014 * (t.ruido(p, .03, 5 + s, 2) - .5) + .0016 * ((A_ - 1.0) % TAU) / TAU - .0009 * passo(.02, .0, (A_ - 1.0) % TAU), dict(listra=passo(.05, .0, (A_ - 1.0) % TAU))
        return fn
    ps = [rolo_('rolo-%d' % i, b, l * (1, .955)[i], r * (1, .95)[i], i, 60, rel(i * 7), (lambda s: lambda ro, A_, fa: .0022 * np.sin(A_ * 3 + s) * ro + .0035 * (t.ruido(np.stack([ro * 6 + s, A_ * .1, 0 * ro], -1).astype(F32), .9, 9, 1) - .5) - .0045 * (1 - ro))(i), 8, 13, 1.0, .0050, passo_=.0011) for i in range(2)]
    e = r * 1.72; po = [(-2.05 * r, r, .004, .4, 0), (0, r, -.004, 2.0, 1), (2.05 * r, r, .002, 4.0, 0), (-1.02 * r, r + e, -.003, 1.2, 1), (1.04 * r, r + e, .005, 5.1, 0)]; por = {}
    for x, y, z, g, k in po:
        for n, *Ms in ps[k]: por.setdefault(n, []).extend(Gz(x, y, z, g) @ M for M in Ms)
    b.monta('rolos', *[(n, *v) for n, v in por.items()], lod=150); b.monta('rolos-1', *[(n, *(Gz(0, r, 0, .8) @ M for M in Ms)) for n, *Ms in ps[0]], lod=38)
    C = B.roda(r + .0010, n_(150, 40), 0, 0, 2.05, .0056, False); b.poe('rolo-fio', [corda(C, .0014, .0050, 3, 14), corda(via([(r + .002, .003, 0), (r + .006, .009, .006), (r + .0035, .021, .0125)], n_(50, 14)), .0012, .005, 3, 12)], f.torno_leve([(r, -.0016), (r + .0032, .0004), (r + .0032, .0052), (r, .0072)], 9, quina=89), id=62, gaiola=.0040, peso=1.2); lacre(b, 'rolo-lacre', .0078, .0042, 3, id=63, peso=1.6)
    de = lambda x, y, z: T(x, y, z) @ f.mat(f.rot_x(math.pi / 2) @ f.rot_y(1.0)); la = lambda x, y, z: T(x, y, z, .3, -1.15) @ T(0, 0, r + .0010)
    b.monta('rolos-fita', ('rolo-fio', de(-1.02 * r, r + e, .030), de(2.05 * r, r, -.03)), ('rolo-lacre', la(-1.02 * r, r + e, .036)), lod=66); b.monta('rolos-fita-1', ('rolo-fio', de(0, r, .030)), ('rolo-lacre', la(0, r, .036)), lod=36); b.perto['rolos'] = [((0, .05, .05), .26, 20, 22)]
    # the one being read: a sheet between its two rolls
    W, D_, ra = .452, .236, .0172; a = W / 2 - ra; D = Des(2 * a - ra * 1.0, D_, 3200 if FINO < 1.2 else 2400); tracos(D, .016, 2 * a - ra - .018, .022, D_ - .022, 15, 1, .00012, 'tinta', 3, .018)
    def folha(nx, nz, det):
        x, z = np.meshgrid(np.linspace(-a, a, nx), np.linspace(-D_ / 2, D_ / 2, nz), indexing='ij'); y = .0024 + .0105 * np.clip((np.abs(x) - (a - ra * 1.2)) / (ra * 1.2), 0, 1) ** 2 + (.0030 * np.sin(x * 26 + 1) * np.sin(z * 9 + .5) ** 2 + .0012 * np.sin(z * 40) * np.clip((np.abs(z) - D_ / 2 + .03) / .03, 0, 1) if det else .0010); A_ = {}
        if det: d, M = D.le(np.clip(x, -D.w / 2 + 1e-4, D.w / 2 - 1e-4), -z); A_ = dict(tinta=(M.get('tinta', 0 * x) * (np.abs(x) < D.w / 2)).ravel(), listra=0 * x.ravel()); p = np.stack([x, z, 0 * x], -1).astype(F32); y = y + .0006 * (t.ruido(p, .0016, 4, 1, estica=((1, 0, 0), 14)) - .5) + .0006 * (t.ruido(p, .0016, 5, 1, estica=((0, 1, 0), 14)) - .5)
        return acima(f.grade(np.stack([x, y, z], -1), uv=np.stack([x, -z], -1), A=A_))
    b.poe('folha', folha(n_(560, 80), n_(300, 50), True), f.fecha_normais(folha(6, 2, False), 80), id=61, gaiola=.0118, peso=1.55); pr = rolo_('rolo-c', b, D_ * 1.03, ra, 5, 60, rel(21), lambda ro, A_, fa: .002 * np.sin(A_ * 3) * ro - .003 * (1 - ro), 5, 8, .95, .0045, passo_=.0011)
    b.monta('rolo-aberto', ('folha', np.eye(4)), *[(n, *(G_ @ M for M in Ms for G_ in (T(-a, 0, 0, math.pi / 2), T(a, 0, .002, -math.pi / 2)))) for n, *Ms in pr], lod=70); b.perto['rolo-aberto'] = [((.05, .02, .02), .34, 14, 44)]
def tabuletas(b):
    """Leaves of wood sunk with dark wax, laced in pairs: shut, in a pile; and one lying open, written with the point."""
    w, d, e = .146, .186, .0086
    def leva(nome, W_, D_, aberta, seed, **k):
        c = Des(W_, D_, 3400 if FINO < 1.2 else 2600); bo = .0135
        if aberta: m = c.ret(bo, bo, W_ - bo, D_ - bo); c.poe(m, -.0020, 'cera', .0008); tracos(c, bo + .009, W_ - bo - .009, bo + .010, D_ - bo - .012, 11, seed, -.00035, 'risco', 1)
        else: c.filete(.007, .007, W_ - .007, D_ - .007, .0016, -.0008, None); c.poe(c.ret(W_ * .5 - .020, D_ * .5 - .013, W_ * .5 + .020, D_ * .5 + .013), .0009, 'risco', .001)
        def rel(fc, a, q):
            if fc != 'Y': return .0005 * (t.ruido(np.stack([a, q, 0 * a + ord(fc)], -1).astype(F32), .02, seed, 2) - .5), dict(cera=0 * a, risco=0 * a)
            h, M = c.le(a, q); return h - (0 if aberta else .0016 * np.maximum.reduce([passo(.0024, .0016, np.hypot(a + W_ * .5 - .007, q - z)) for z in (-D_ * .22, D_ * .22)])), dict(cera=M.get('cera', 0 * a), risco=M.get('risco', 0 * a))
        b.poe(nome, junta([q for q, fc in zip(faces_altas(W_, e, D_, .0016, .0013 * FINO, rel), 'xXyYzZ') if fc != 'y']).t(0, e / 2, 0), f.caixa(W_, e, D_, 0, faces='xXYzZ').t(0, e / 2, 0), id=64, gaiola=.0040, **k)
    leva('taboa', w, d, False, 5, peso=1.0); r_ = RNG(5); po, la = [], []; y = 0
    for i in range(4):
        x, z, g = r_.uniform(-.006, .006), r_.uniform(-.006, .006), r_.uniform(-.06, .06) + (.10 if i == 3 else 0); po += [T(x, y, z, g), T(x, y + e + .0006, z, g)]; la.append(T(x, y, z, g)); y += 2 * e + .0022
    h2 = 2 * e + .0006; q = .0016; sec = [(-w / 2 - q, h2 + q), (-w / 2 - q, -.0002)]
    def laco(nn, det, zc): x = np.array([-w * .5 - q, -w * .5 - q, w * .5 + q, w * .5 + q]); yy = np.array([.001, h2 + q, h2 + q, .001]); s_ = np.linspace(0, 1, nn); C = np.stack([np.interp(s_, [0, .08, .92, 1], x), np.interp(s_, [0, .08, .92, 1], yy), zc + 0 * s_], 1); return C
    b.poe('taboa-laco', [corda(laco(n_(260, 40), 1, z) + [0, 0, .0008 * k], .0013, .005, 3, 12, up=(0, 0, 1)) for z in (-.020, .024) for k in S2], junta([f.vara(np.array([(-.0030, -.0008), (.0030, -.0008), (.0030, .0013), (-.0030, .0013)]), np.array([(-w / 2 - q, .001, z), (-w / 2 - q, h2 + q * .6, z), (w / 2 + q, h2 + q * .6, z), (w / 2 + q, .001, z)]), up=(0, 0, 1)) for z in (-.020, .024)]), id=62, gaiola=.0042, peso=.9)
    b.monta('tabuletas', ('taboa', *po), ('taboa-laco', *la), lod=100); b.monta('tabuletas-1', ('taboa', T(0, 0, 0), T(0, e + .0006, 0)), ('taboa-laco', np.eye(4)), lod=40); b.perto['tabuletas'] = [((0, .05, .03), .28, 22, 26)]
    leva('taboa-aberta', .1535, .196, True, 21, peso=1.35); leva('taboa-aberta-2', .1535, .196, True, 22, peso=1.35); el = [f.varre(f.redonda(n_(14, 7), .0011), via([(-.006, .0088, z), (-.002, .0125, z), (.002, .0125, z), (.006, .0088, z)], n_(30, 10))) for z in (-.043, .043)]; b.poe('taboa-elo', el, junta([f.vara(f.redonda(3, .0015), np.array([(-.006, .0086, z), (0, .0126, z), (.006, .0086, z)])) for z in (-.043, .043)]), id=62, gaiola=.0030, peso=.9)
    b.monta('tabuleta-aberta', ('taboa-aberta', T(-.0785, 0, 0, .025)), ('taboa-aberta-2', T(.0785, 0, .001, -.025)), ('taboa-elo', np.eye(4)), lod=26); b.perto['tabuleta-aberta'] = [((.04, .01, .02), .26, 14, 46)]


PAG = (.1068, .170); COR_L = dict(verm='#a8331f', turq='#2c8a88', ocre='#d49a32', verde='#3c7a42', cal='#efe4c8', preto='#1c1512', pele='#8a5233', azul='#2b5d86', rosa='#c98a72')
def paginas(ppm=4200):
    """The pictures of the folded book (nobody's: seats, houses, signs with their counts, a road of footprints), six pages side by side."""
    import skia; n = 6; w, h = PAG; S = skia.Surface(int(w * n * ppm), int(h * ppm)); c = S.getCanvas(); c.clear(skia.ColorWHITE); c.scale(ppm * 1.0, ppm * 1.0); r_ = RNG(77); hx = lambda k: skia.Color(*[int(COR_L[k][i:i + 2], 16) for i in (1, 3, 5)]); ch = lambda k: skia.Paint(AntiAlias=True, Color=hx(k)); tr = skia.Paint(AntiAlias=True, Color=hx('preto'), Style=skia.Paint.kStroke_Style, StrokeWidth=.00055, StrokeJoin=skia.Paint.kRound_Join)
    def pol(P, k, contorno=True):
        q = skia.Path(); q.moveTo(*P[0]); [q.lineTo(*x) for x in P[1:]]; q.close(); c.drawPath(q, ch(k)); c.drawPath(q, tr) if contorno else None
    def dis(x, y, r, k, contorno=True): c.drawCircle(x, y, r, ch(k)); c.drawCircle(x, y, r, tr) if contorno else None
    def ret(x0, y0, x1, y1, k, contorno=True): q = skia.Rect(x0, y0, x1, y1); c.drawRect(q, ch(k)); c.drawRect(q, tr) if contorno else None
    def linha(P, k='preto', e=.0008): q = skia.Path(); q.moveTo(*P[0]); [q.lineTo(*x) for x in P[1:]]; c.drawPath(q, skia.Paint(AntiAlias=True, Color=hx(k), Style=skia.Paint.kStroke_Style, StrokeWidth=e, StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap))
    def pessoa(x, y, e, vira, manto, tampa):   # (somebody seated on a woven seat, seen from the side: the cloak a white bell with its hem, the hand out, the feathers of rank)
        X = lambda a, b: (x + a * e * vira, y + b * e); pol([X(-.42, 0), X(.44, 0), X(.44, -.16), X(-.42, -.16)], 'ocre'); pol([X(-.42, -.16), X(-.30, -.16), X(-.30, -.78), X(-.42, -.70)], 'ocre'); pol([X(-.30, -.16), X(.36, -.16), X(.38, -.30), X(.20, -.62), X(.02, -.72), X(-.20, -.66), X(-.30, -.40)], manto); linha([X(-.29, -.24), X(.36, -.24)], 'verm', .0011 * e / .03); linha([X(.10, -.52), X(.42, -.50), X(.52, -.58)], 'pele', .0019 * e / .03)
        dis(*X(.06, -.88), .155 * e, 'pele'); pol([X(.19, -.90), X(.265, -.85), X(.19, -.83)], 'pele', False); pol([X(-.10, -.98), X(.16, -1.03), X(.15, -.96), X(-.02, -.92), X(-.06, -.74), X(-.13, -.74)], 'preto', False); dis(*X(.105, -.895), .018 * e, 'cal', False); dis(*X(-.035, -.86), .030 * e, 'turq')
        for i in range(4): g = -.9 - i * .32; pol([X(-.02, -1.0), X(-.02 + .42 * math.cos(g + 2.6), -1.0 - .46 * math.sin(-g)), X(.05 + .40 * math.cos(g + 2.5), -1.02 - .42 * math.sin(-g))], tampa if i % 2 else 'verm')
    def casa(x, y, e):   # (a house on its steps)
        for i in range(3): ret(x - e * (.62 - .12 * i), y - e * .13 * (i + 1), x + e * (.62 - .12 * i), y - e * .13 * i, ('verm', 'cal', 'turq')[i])
        yb = y - e * .39; ret(x - e * .32, yb - e * .34, x + e * .32, yb, 'cal'); ret(x - e * .13, yb - e * .26, x + e * .13, yb, 'preto'); pol([(x - e * .40, yb - e * .34), (x + e * .40, yb - e * .34), (x + e * .30, yb - e * .62), (x - e * .30, yb - e * .62)], 'ocre'); [dis(x + e * (.2 * (i - 1)), yb - e * .48, e * .05, 'verm') for i in range(3)]
    def sinal(x, y, e, q):   # (a day's sign, ours: a flower, a drop, a stepped wave, a bird's head)
        dis(x, y, e * .52, ('cal', 'ocre', 'turq', 'rosa')[q]); 
        if q == 0: [dis(x + e * .24 * math.cos(a), y + e * .24 * math.sin(a), e * .11, 'verm') for a in np.arange(5) * TAU / 5]; dis(x, y, e * .12, 'ocre')
        elif q == 1: pol([(x, y - e * .36), (x + e * .20, y + e * .02), (x + e * .14, y + e * .24), (x - e * .14, y + e * .24), (x - e * .20, y + e * .02)], 'azul')
        elif q == 2: pol([(x - e * .34, y + e * .22), (x - e * .34, y - e * .02), (x - e * .14, y - e * .02), (x - e * .14, y - e * .20), (x + e * .10, y - e * .20), (x + e * .10, y - e * .02), (x + e * .30, y - e * .02), (x + e * .30, y + e * .22)], 'cal')
        else: pol([(x - e * .26, y + e * .24), (x - e * .22, y - e * .14), (x + e * .04, y - e * .28), (x + e * .20, y - e * .08), (x + e * .38, y + e * .02), (x + e * .12, y + e * .08), (x + e * .10, y + e * .24)], 'verde'); dis(x + e * .02, y - e * .09, e * .05, 'cal')
    conta = lambda x, y, n_, e, cs: [dis(x + (i % 5) * e * 1.12, y + (i // 5) * e * 1.15, e * .46, cs[(i // 5) % len(cs)]) for i in range(n_)]
    pe = lambda x, y, g, e: (c.save(), c.translate(x, y), c.rotate(math.degrees(g)), c.drawOval(skia.Rect(-e * .28, -e * .5, e * .28, e * .42), ch('preto')), [c.drawCircle((i - 2) * e * .13, -e * (.66 - .035 * abs(i - 1.5)), e * .075, ch('preto')) for i in range(5)], c.restore())
    c.drawColor(hx('cal'))
    for i in range(n):
        x0 = w * i; m = .0075; meio = h * (.48, .56, .40)[i % 3]; q = i % 4
        [linha([(x0 + m, y), (x0 + w - m, y)], 'verm', .0011) for y in (m, meio, h - m)]
        if i % 2 == 0: linha([(x0 + w * .36, m), (x0 + w * .36, meio)], 'verm', .0011)
        cx = x0 + w * .68 if i % 2 == 0 else x0 + w * .5; e = (.0315, .034, .030)[i % 3]
        if q == 0: pessoa(x0 + w * .57, meio - .0035, e, 1, 'cal', 'verde'); sinal(x0 + w * .20, m + .020, .024, 0); conta(x0 + m + .0065, m + .040, 7, .0060, ('turq', 'ocre'))
        elif q == 1: casa(x0 + w * .33, meio - .0035, .046); pessoa(x0 + w * .76, meio - .0035, e * .92, -1, 'rosa', 'turq')
        elif q == 2: pessoa(x0 + w * .55, meio - .0035, e, 1, 'turq', 'ocre'); pessoa(x0 + w * .84, meio - .0035, e * .80, -1, 'cal', 'verde'); sinal(x0 + w * .20, m + .018, .022, 3); conta(x0 + m + .0065, m + .037, 4, .0060, ('verm',))
        else: casa(x0 + w * .72, meio - .0035, .040); sinal(x0 + w * .25, m + .024, .027, 2); conta(x0 + m + .008, m + .046, 9, .0060, ('verde', 'ocre'))
        k = 5; ys = meio + (h - m - meio) * .34; [pe(x0 + w * (j + .5) / k, ys + .0045 * (1 if (j + i) % 2 else -1), math.pi / 2 + .12 * math.sin(j + i), .0080) for j in range(k)]
        linha([(x0 + m, ys + .0125), (x0 + w - m, ys + .0125)], 'ocre', .0010); [sinal(x0 + w * (.18 + .30 * j), (ys + .0125 + h - m) / 2 - .003, .0185, (i + j + 1) % 4) for j in range(2 if i % 2 else 3)]; conta(x0 + w * (.70 if i % 2 else .16), h - m - .0060, 3 + i % 3, .0050, ('verm', 'turq'))
    return np.asarray(S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[..., :3].astype(F32) / 255
def livros(b):
    """Books of one long sheet folded to and fro: shut between their boards; and one drawn out on the table, its pictures up."""
    n = 6; p, d = PAG; W = .64; q = W / n; al = .0335; esp = .0011; alt, lev = [], []
    for i in range(n):
        up = i % 2 == 0; ya, yb = (.0026, al) if up else (al, .0026)
        def pg(nx, nz, det, sg):
            u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz), indexing='ij'); x = -W / 2 + q * (i + u); y = ya + (yb - ya) * u + .0045 * np.sin(math.pi * u) * (1 if i % 3 else -.5) + (.0016 * np.sin(v * 5 + i) * np.sin(math.pi * u) if det else 0) + sg * esp; z = (v - .5) * d; A_ = dict(pu=(w_ * (i + u)).ravel(), pv=(v * d).ravel(), pagina=np.full(u.size, 1.0 if sg > 0 else 0.0)) if det else {}
            m = f.grade(np.stack([x, y, z], -1), uv=np.stack([u * p + (i * 0), v * d + (0 if sg > 0 else d * 1.1)], -1), A=A_); m = acima(m)
            if sg < 0: m.F = m.F[:, ::-1]
            return m
        w_ = p; b.poe('pagina-%d' % i, junta(pg(n_(74, 16), n_(110, 24), True, 1), pg(n_(74, 16), n_(110, 24), True, -1)), junta(f.fecha_normais(pg(2, 2, False, 1), 180), f.fecha_normais(pg(2, 2, False, -1), 180)), id=65, gaiola=.0075, peso=1.5)
    # (its boards, at the two ends of it)
    c = Des(p, d, 2400); c.filete(.006, .006, p - .006, d - .006, .0016, .0006, 'embute'); c.poe(c.m(lambda k, a: mo.disco(k, a, p / 2, d / 2, .026)), .0008, 'embute', .001); c.poe(c.m(lambda k, a: mo.disco(k, a, p / 2, d / 2, .019)), .0005, 'miolo', .001); b.prancha('capa', p, .0052, d, {'Y': c, 'y': c}, r=.0012, id=66, gaiola=.0035, passo=.0017, peso=.75)
    b.monta('livro-aberto', *[('pagina-%d' % i, np.eye(4)) for i in range(n)], ('capa', T(-W / 2 - .0095 + p / 2 * 0, .0026, 0) @ np.diag([.18, 1, 1, 1])), lod=36); b.perto['livro-aberto'] = [((.10, .02, .02), .36, 10, 48)]
    H = .0405; dob = 15
    def rel(fc, a, k):
        if fc in 'yY': return 0 * a, dict(dobra=0 * a)
        g = np.clip((k / (H - .0104) + .5), 0, .9999) * dob; u = g % 1; i = g.astype(int); return (-.0016 * passo(.25, 0, np.minimum(u, 1 - u)) + .0012 * np.sin(i * 7.1 + 1) + .0004 * np.sin(a * 60 + i)), dict(dobra=passo(.30, .05, np.minimum(u, 1 - u)))
    b.poe('miolo-livro', junta([x for x, fc in zip(faces_altas(p * .955, H - .0104, d * .955, .0006, .0011 * FINO, rel), 'xXyYzZ') if fc not in 'yY']), f.caixa(p * .955, H - .0104, d * .955, 0, faces='xXzZ'), id=65, gaiola=.0050, peso=1.0); fech = lambda M: [('miolo-livro', M @ T(0, H / 2, 0)), ('capa', M @ T(0, .0026, 0), M @ T(0, H - .0026, 0))]
    k = 1.45; E = np.diag([k, 1, 1.12, 1]); por = {}
    for M in (T(0, 0, 0, .02) @ E, T(.004, H + .0006, -.003, -.07) @ np.diag([k * .95, 1, 1.09, 1]), T(-.004, 2 * H + .0012, .002, .09) @ np.diag([k * .92, 1, 1.05, 1])):
        for nome, *v in fech(M): por.setdefault(nome, []).extend(v)
    b.monta('livros', *[(a, *v) for a, v in por.items()], lod=64); b.monta('livros-1', *fech(E), lod=30); b.perto['livros'] = [((0, .07, .03), .32, 26, 24)]
def barro_(b):
    """Tablets of clay pressed by the reed while wet: in a pile, and the one just written."""
    def tabua(nome, w, d, e, seed, **k):
        D = Des(w, d, 3600 if FINO < 1.2 else 2600); r_ = RNG(60 + seed); lin_ = max(4, round((d - .02) / .0115)); T_ = []
        for j in range(lin_):
            y = d - .011 - (d - .022) * (j + .5) / lin_; x = .011
            while x < w - .014: g = (0, math.pi / 2, .75, 0)[r_.integers(4)]; L_ = r_.uniform(.0045, .0072); T_.append((x, y, g, L_)); x += r_.uniform(.0042, .0078)
        cu = lambda c, p: [c.drawPath(mo.via([(x + math.cos(g) * L_ * .5, y - math.sin(g) * L_ * .5), (x - math.cos(g) * L_ * .5 + math.sin(g) * .0017, y + math.sin(g) * L_ * .5 + math.cos(g) * .0017), (x - math.cos(g) * L_ * .5 - math.sin(g) * .0017, y + math.sin(g) * L_ * .5 - math.cos(g) * .0017)], True), p) for x, y, g, L_ in T_]; D.poe(D.m(cu), -.0016, 'risco', .0011); [D.poe(D.ret(.007, d - .011 - (d - .022) * j / lin_ - .0003, w - .007, d - .011 - (d - .022) * j / lin_ + .0003), -.0005, None, .0004) for j in range(lin_ + 1)]
        bo = lambda a, q: .0030 * ((np.abs(a) / (w / 2)) ** 4 + (np.abs(q) / (d / 2)) ** 4)
        def rel(fc, a, q):
            pp = np.stack([a, q, 0 * a + seed + ord(fc)], -1).astype(F32); on = .0016 * (t.ruido(pp, .025, seed, 3) - .5) - .0010 * passo(.80, .88, t.ruido(pp, .006, seed + 1, 2))
            if fc != 'Y': return on, dict(risco=0 * a)
            h, M = D.le(a, q); return h + on * .6 - bo(a, q), dict(risco=M.get('risco', 0 * a))
        le = f.caixa(w, e, d, e * .36, faces='xXYzZ'); le.V[:, 1] -= np.where(le.V[:, 1] > 0, bo(np.clip(le.V[:, 0], -w / 2, w / 2), np.clip(le.V[:, 2], -d / 2, d / 2)), 0); b.poe(nome, junta([q for q, fc in zip(faces_altas(w, e, d, e * .36, .0013 * FINO, rel), 'xXyYzZ') if fc != 'y']).t(0, e / 2, 0), le.t(0, e / 2, 0), id=67, gaiola=.0065, **k)
    tabua('argila-a', .124, .158, .0290, 1, peso=1.25); tabua('argila-b', .106, .134, .0275, 2, peso=1.15); e = .0280
    b.monta('tabua-barro', ('argila-a', np.eye(4)), lod=30); b.monta('tabuas-barro-1', ('argila-b', np.eye(4)), lod=30); b.monta('tabuas-barro', ('argila-b', T(-.067, 0, .003, .04), T(.066, 0, -.004, -.06 + math.pi), T(-.060, e, -.005, -.09 + math.pi), T(.012, 2 * e + .0006, .002, .16)), ('argila-a', T(.060, e, .002, .07) @ np.diag([.92, .96, .92, 1])), lod=120); b.perto['tabuas-barro'] = [((0, .07, .02), .30, 22, 32)]
def contas_(b):
    """Who does not write keeps the count on sticks notched with the knife, and on cords with their knots."""
    r_ = RNG(13); L = .262
    for i in range(3):
        nt = [(-L * .40 + k * .0125 + (.010 if k > 4 else 0)) for k in range((7, 10, 5)[i])]
        def rel(u, v):
            x = u - L / 2; a = v / v.max() * TAU; top = passo(.3, .8, np.sin(a)); p = np.stack([x * .25, np.cos(a) * .008, np.sin(a) * .008 + i], -1).astype(F32); h = .0011 * (t.ruido(p, .012, i, 3) - .5)
            for q in nt: h = h - .0034 * passo(.0026, .0002, np.abs(x - q)) * top
            return h - .0026 * passo(.0050, .0015, np.abs(x - L * .42)) * top, 
        th = np.arange(n_(54, 16)) / n_(54, 16) * TAU; sec = np.stack([np.sign(np.cos(th)) * np.abs(np.cos(th)) ** .7, np.sign(np.sin(th)) * np.abs(np.sin(th)) ** .7], 1) * .0070; x = np.linspace(-L / 2, L / 2, n_(420, 80)); C = np.stack([x, .0074 + .0012 * np.sin(x * 14 + i * 2), .0014 * np.sin(x * 11 + i)], 1); al = f.varre(sec, C, up=(0, 1, 0), relevo=lambda u, v: rel(u, v)[0]); xl = np.array([-L / 2, 0, L / 2]); b.poe('vara-%d' % i, al, f.vara(np.array([(.0078, -.0078), (.0078, .0078), (-.0078, .0078), (-.0078, -.0078)]), np.stack([xl, .0074 + .0012 * np.sin(xl * 14 + i * 2), .0014 * np.sin(xl * 11 + i)], 1), up=(0, 1, 0), pontas=True), id=68, gaiola=.0045, peso=1.1)
    po = {0: [], 1: [], 2: []}; [po[i % 3].append(T(r_.uniform(-.008, .008), .0145 if i > 4 else 0, ((i - 2) * .0182) if i < 5 else (i - 5.5) * .0205, r_.uniform(-.045, .045) + (math.pi if i == 3 else 0))) for i in range(7)]
    ol = lambda n__, k=0: np.stack([0 * np.linspace(0, 1, n__) + .072 + k, .0160 + .0172 * np.sign(np.sin(np.linspace(0, TAU, n__))) * np.abs(np.sin(np.linspace(0, TAU, n__))) ** .7, .0500 * np.sign(np.cos(np.linspace(0, TAU, n__))) * np.abs(np.cos(np.linspace(0, TAU, n__))) ** .8], 1); b.poe('vara-corda', [corda(ol(n_(200, 50), k), .0019, .007, 3, 14) for k in (-.0034, .0004)] + [corda(via([(.070, .0335, .010), (.080, .0350, .004), (.098, .0310, -.008), (.112, .0240, -.016)], n_(60, 16)), .0017, .007, 3, 12)], f.vara(np.array([(-.0055, -.0006), (.0024, -.0006), (.0024, .0026), (-.0055, .0026)]), ol(9)[:-1], fecha=True, up=(1, 0, 0)), id=62, gaiola=.0055, peso=.9)
    b.monta('varas-conta', *[('vara-%d' % i, *v) for i, v in po.items()], ('vara-corda', np.eye(4)), lod=96); b.perto['varas-conta'] = [((-.04, .02, 0), .30, 14, 38)]
    w, d = .255, .19; r_ = RNG(17); tr = [via([(-w * .485, .005, -d * .36), (-w * .1, .005, -d * .43), (w * .2, .005, -d * .38), (w * .485, .005, -d * .41)], n_(260, 50))]; pre = lambda C, r, k: corda(C, r, .0085 * r / .003, 3, 14)
    b.poe('no-mestre', pre(tr[0], .0042, 0), f.vara(f.redonda(3, .0050), tr[0][np.linspace(0, len(tr[0]) - 1, 6).astype(int)], up=(0, 1, 0)), id=69, gaiola=.0040, peso=.8)
    def pend(nome, zs, seed, cmp_, cor): C = via([(0, .0055, 0), (.004 * math.sin(seed), .0030, cmp_ * .35), (-.006 * math.cos(seed), .0030, cmp_ * .7), (.005 * math.sin(seed * 2), .0030, cmp_)], n_(200, 40)); nos_ = [f.varre(f.redonda(n_(14, 7), .0018), np.stack([.0036 * np.cos(q := np.linspace(0, TAU, n_(40, 12), endpoint=False)), .0036 + .0030 * np.sin(q), z + .0018 * np.sin(2 * q)], 1) + [float(np.interp(z, C[:, 2], C[:, 0])), 0, 0], fecha=True, up=(0, 1, 0)) for z in zs]; le = junta([f.vara(f.redonda(3, .0032), C[[0, len(C) // 3, 2 * len(C) // 3, -1]], up=(0, 1, 0))] + [f.caixa(.0110, .0068, .0080, 0, faces='xXYzZ').t(float(np.interp(z, C[:, 2], C[:, 0])), .0034, z) for z in zs]); return b.poe(nome, junta([pre(C, .0026, 1)] + nos_), le, id=cor, gaiola=.0040, peso=.9)
    pend('no-0', (.040, .072, .104), 1, .150, 69); pend('no-1', (.052, .092), 2, .128, 70); pend('no-2', (.036, .058, .080, .112), 3, .158, 71); b.monta('nos-conta', ('no-mestre', np.eye(4)), *[('no-%d' % k, *[T(x, 0, -d * .40 + .002, g) for x, g in v]) for k, v in ((0, ((-.108, .03), (.020, -.02))), (1, ((-.066, -.04), (.064, .03))), (2, ((-.024, .02), (.104, -.03))))], lod=150); b.perto['nos-conta'] = [((0, .01, .01), .30, 10, 50)]
def escrivaninha(b):
    """What the hand writes with: the ink in its little pot, reeds cut to a point; a point of bone for wax and clay; who rules' own seal, its wax by it."""
    P = np.array([(.0205, 0), (.0265, .006), (.0280, .016), (.0250, .029), (.0165, .0365), (.0160, .0395), (.0195, .0430), (.0185, .0445), (.0135, .0425), (.0120, .0360), (.0, .0345)]); b.poe('tinta-pote', f.torno(liso(P, n_(150, 44)), n_(150, 40), lambda u, v, a, y: .0005 * (t.ruido(np.stack([u, v, 0 * u], -1).astype(F32), .010, 3, 2) - .5) - .0009 * passo(.0012, .0003, np.abs(y - .0215)), A=None), f.torno_leve(P[[0, 1, 2, 3, 4, 6, 8, 10]], 18), id=72, gaiola=.0052, peso=1.3); ta = f.torno_leve([(.0126, .0368), (.0, .0369)], 18, quina=89); b.poe('tinta-tinta', f.torno(liso([(.0126, .0366), (.0085, .0371), (0, .0369)], n_(20, 8)), n_(60, 20)), ta, id=73, gaiola=.0020, peso=.6)
    cp = .118; q = np.linspace(0, 1, n_(190, 40)); r = np.interp(q, [0, .10, .16, 1], [.0006, .0022, .0030, .0027]); al = f.varre(f.redonda(n_(28, 10), 1.0), np.stack([(q - .5) * cp, 0 * q, 0 * q], 1), escala=r, relevo=lambda u, v: .10 * passo(.0016, .0, np.abs((u % .034) - .030)) * 1.0); b.poe('cana', al, f.vara(f.redonda(4, 1.0), np.array([(-cp / 2, 0, 0), (-cp * .36, 0, 0), (cp / 2, 0, 0)]), escala=np.array([.0008, .0034, .0031]), pontas=True), id=74, gaiola=.0030, peso=1.0); X = -.042
    b.monta('tinteiro', ('tinta-pote', T(X, 0, 0)), ('tinta-tinta', T(X, 0, 0)), ('cana', T(X + .020, .081, -.008, .35, 0, math.radians(66)), T(.032, .0032, .012, .32)), lod=66); b.perto['tinteiro'] = [((-.02, .03, 0), .18, 20, 28)]
    q = np.linspace(-.5, .5, n_(190, 40)); r = np.interp(q, [-.5, -.40, -.1, .22, .33, .36, .38, .5], [.0004, .0020, .0030, .0033, .0036, .0046, .0024, .0022]); es = np.stack([r, r * np.interp(q, [-.5, .36, .40, .5], [1, 1, .45, .30])], 1); es[:, 0] = es[:, 0] * np.interp(q, [-.5, .37, .43, .5], [1, 1, 2.6, 2.9]); al = f.varre(f.redonda(n_(30, 12), 1.0), np.stack([q * .136, 0 * q + .0052, 0 * q], 1), escala=es, up=(0, 0, 1), relevo=lambda u, v: -.0004 * passo(.0012, .0003, np.abs((u - .098) % .0042 - .0021)) * (u > .094) * (u < .112)); ql = [-.5, -.38, .28, .37, .43, .5]; b.poe('estilete', al, f.vara(f.redonda(4, 1.0), np.array([(k * .136, .0052, 0) for k in ql]), escala=np.stack([np.interp(ql, q, es[:, k]) * 1.12 for k in (0, 1)], 1), up=(0, 0, 1), pontas=True), id=75, gaiola=.0030, peso=1.0); b.monta('estilete', ('estilete', np.eye(4)), lod=30); b.perto['estilete'] = [((.02, .005, 0), .16, 10, 40)]
    P = np.array([(.0150, 0), (.0158, .0030), (.0155, .0120), (.0110, .0150), (.0078, .0230), (.0092, .0330), (.0128, .0430), (.0125, .0520), (.0070, .0590), (.0, .0605)]); b.poe('selo-cabo', f.torno(liso(P, n_(120, 40)), n_(110, 32), lambda u, v, a, y: .0007 * np.abs(np.sin(a * 6)) * passo(.036, .042, y) - .0008 * passo(.0010, .0003, np.abs(y - .0135))), f.torno_leve(P[[0, 2, 3, 4, 6, 7, 9]], 15), id=76, gaiola=.0040, peso=1.3); lacre(b, 'selo-cera', .0205, .0072, 5, id=77, peso=1.5)
    b.monta('selo', ('selo-cabo', T(-.022, 0, 0)), ('selo-cera', T(.0265, .0002, .003, 0, -math.pi / 2)), lod=60); b.perto['selo'] = [((.005, .02, 0), .15, 20, 34)]


# ------------------------------ the paint of the goods ------------------------------
def couro(T_, base='#8c6038', s=0, fino=1.0):
    """Soft leather: grain, the hand's grease where it is rubbed, dark in the folds."""
    P = T_.P; n = t.ruido(P, .05, s, 4); g = t.ruido(P, .0022, s + 1, 2); c = t.lin(base) * (1 + (n[..., None] - .5) * .55) * (1 + (g[..., None] - .5) * .22); fu = np.clip(T_.fundo * .9 + (1 - T_.AO) * .5, 0, 1); c = t.mist(c, t.lin('#2c1a10'), fu * .72); c = t.mist(c, t.lin('#c79a66'), np.clip(T_.aresta * .55 * passo(.3, .7, n), 0, .6)); return c, .74 - .16 * T_.aresta + .10 * (g - .5) + .08 * fu, 0.0, (g - .5) * F32(.00022 * fino)
def linho(T_, base='#c9b48c', s=0): c, r, m, h = t.pano(T_, base, .90, .0015, s, .55); return c, r, m, h
def cera(T_, base='#6f1a13', s=0):
    """Sealing wax: deep, a skin that shines where it was struck."""
    P = T_.P; n = t.ruido(P, .006, s, 3); fu = np.clip(T_.fundo * .9 + (1 - T_.AO) * .4, 0, 1); c = t.lin(base) * (1 + (n[..., None] - .5) * .35); c = t.mist(c, t.lin('#35090a'), fu * .8); c = t.mist(c, t.lin('#a8402c'), T_.aresta * .30); return c, .36 + .22 * n + .2 * fu, 0.0, (n - .5) * F32(.00008)
def neutro(T_, k=.72, mancha=.18, esc=.05, s=0, sombra=.55, quente=0.0):
    """What the world colours: .72 of the light, with only its own shades in it."""
    P = T_.P; n = t.ruido(P, esc, s, 4); fu = np.clip(T_.fundo * .9 + (1 - T_.AO) * .45, 0, 1); c = np.full((*n.shape, 3), k, F32) * (1 + (n[..., None] - .5) * 2 * mancha); c = c * (1 - sombra * fu[..., None]); c = c * (1 + .16 * T_.aresta[..., None]); return c + c * quente * np.array([.5, .0, -.5], F32), n, fu


@feito
def metais(tam=TAM or 1024):
    r = A.assado('metais', lambda: assa((saco, metais_, boi, cofrinho, contas, presas, pote, balanca), tam, ('tom', 'osso'), casas=4)); T_ = B.limpo(t.Tela(r[1], r[2])); P = T_.P; i = T_.id
    T_.poe(couro(T_), i(10)); T_.poe(linho(T_, '#b79a68', 3), i(11)); T_.poe(cera(T_), i(12))
    T_.poe(B.prata(T_, rug=.30, mancha=.55, cav=1.0), i(20)); T_.poe(B.prata(T_, (.80, .79, .77), (.17, .15, .14), rug=.52, s=9, mancha=1.5, cav=1.1), i(21)); T_.poe(B.prata(T_, rug=.27, s=4, mancha=.6), i(31)); T_.poe(B.prata(T_, rug=.26, s=17, mancha=.5), i(37)); T_.poe(linho(T_, '#8a5a34', 19), i(38))
    T_.poe(t.madeira(T_, (1, 0, 0), '#5e2f1a', '#1c0d07', .010, .34, 3), i(30)); T_.poe(t.marfim(T_, '#ead9b6', '#8a5a30', .34, 5), i(30) * T_['osso']); T_.poe(t.madeira(T_, (1, .2, .1), '#7c4a28', '#2f190d', .011, .42, 6), i(32))
    c, n, fu = neutro(T_, .74, .05, .004, 2, .75); T_.poe((c * (.86 + .24 * T_['tom'][..., None]), .22 + .10 * n + .3 * fu, 0.0, 0.0), i(33))
    c, ru, m, h = t.marfim(T_, '#f2e8d2', '#a47a48', .30, 8); ve = passo(.44, .70, t.ruido(P, .09, 11, 4)); c = t.mist(c, t.lin('#cfa974'), ve * .30); T_.poe((c, ru, m, h), i(34))
    c, n, fu = neutro(T_, .72, .16, .035, 12, .62, .06); q = t.ruido(P, .0024, 13, 2); T_.poe((c * (1 + (q[..., None] - .5) * .2), .80 + .10 * (n - .5), 0.0, (q - .5) * F32(.0003)), i(35)); c, n, fu = neutro(T_, .74, .08, .02, 14, .62); q = t.ruido(P, .0030, 15, 1); T_.poe((c * (1 + (q[..., None] - .5) * .22), .90 + .05 * (n - .5), 0.0, (q - .5) * F32(.0004)), i(36))
    B.guarda_('metais', r, T_.fim(ao=.95), A)


def trama(T_, k=.72, fio=.0026, mancha=.12, s=0, sombra=.62, claro=1.0):
    """Woven cloth, neutral: the threads told apart from near, dust-soft, deep between the folds."""
    P = T_.P; c, n, fu = neutro(T_, k * claro, mancha, .06, s, sombra); q = t.ruido(P, fio * .5, s + 1, 1); q2 = t.ruido(P, fio * 2.2, s + 2, 1); c = c * (1 + (q[..., None] - .5) * .34 + (q2[..., None] - .5) * .16); return c, .90 + .06 * (n - .5), 0.0, (q - .5) * F32(.00042)


@feito
def panos(tam=TAM or 1024):
    r = A.assado('panos', lambda: assa((tecidos, rolo_pano, pele, plumas, trouxa, mantas, novelos), tam, ('listra', 'dobra', 'fita', 'borda', 'tom'), casas=4)); T_ = B.limpo(t.Tela(r[1], r[2])); P = T_.P; i = T_.id; li, do, fi = T_['listra'], T_['dobra'], T_['fita']; esc = lambda c, k, m: c * (1 - (1 - k) * m[..., None])
    c, ru, m, h = trama(T_, .74); c = esc(c, .34, li); c = esc(c, .55, do); T_.poe((c, ru, m, h), i(40)); c, ru, m, h = trama(T_, .74, s=9); T_.poe((esc(esc(c * t.lin('#f1e4c6'), .60, do), .30, li * 0) * (1 - li[..., None]) + li[..., None] * t.lin('#7a3b28') * .9, ru, m, h), i(41))
    c, n, fu = neutro(T_, .78, .05, .09, 3, .60); q = t.ruido(P, .0016, 5, 1); c = esc(esc(c, .55, do), .42, np.maximum(fi, T_['borda'])); c = esc(c, .62, li); T_.poe((c * (1 + (q[..., None] - .5) * .10), .40 + .16 * n + .2 * fu, 0.0, (q - .5) * F32(.00012)), i(42))
    c, n, fu = neutro(T_, .74, .20, .04, 6, .72); c = c * (.58 + .75 * li[..., None]); c = esc(c, .40, do * .8); T_.poe((c, .78 - .10 * li, 0.0, 0.0), i(43)); T_.poe(couro(T_, '#4a2d1a', 7), i(43) * fi)
    q = T_['tom']; k = t.ruido(P, .10, 21, 2); ver = t.mist(t.lin('#0f5b3c'), t.lin('#1a8a78'), passo(.35, .7, k)); ver = t.mist(ver, t.lin('#39b27a'), passo(.55, .95, q) * .55); fb = t.ruido(P, .0024, 22, 1); c = ver * (.72 + .56 * fb[..., None]) * (1 - .55 * T_.fundo[..., None]); c = t.mist(c, t.lin('#e6dcc0'), np.maximum(li * passo(.92, .7, q), passo(.10, .04, q))); T_.poe((c, .42 + .2 * fb, 0.0, (fb - .5) * F32(.0002)), i(44)); T_.poe(linho(T_, '#a5522f', 3), i(11))
    c, ru, m, h = trama(T_, .74, .0030, .16, 12, .70); c = esc(c, .45, li); T_.poe((c, ru, m, h), i(45)); c, ru, m, h = trama(T_, .74, .0036, .14, 15, .66); c = esc(esc(c, .36, li), .5, do); T_.poe((c, ru, m, h), i(46)); T_.poe(linho(T_, '#8b3a22', 17), i(47))
    n = t.ruido(P, .018, 51, 3); q = t.ruido(P, .0022, 52, 1); c = t.mist(t.lin('#8f6432'), t.lin('#d2a862'), n) * (1 + (q[..., None] - .5) * .34); c = t.mist(c, t.lin('#6d2f1c') * (.8 + .5 * q[..., None]), fi * .9); c = t.mist(c, t.lin('#2a180b'), np.clip(li * .55 + T_.fundo * .8 + (1 - T_.AO) * .35, 0, 1) * .85); T_.poe((c, .72 + .12 * (q - .5), 0.0, (q - .5) * F32(.00025)), i(48))   # (straw, a band of it dyed)
    c, n, fu = neutro(T_, .80, .07, .012, 54, .78); q = t.ruido(P, .0016, 55, 1); c = c * (1 - .50 * do[..., None]) * (1 + (q[..., None] - .5) * .30); T_.poe((c, .94, 0.0, (q - .5) * F32(.00035)), i(49)); T_.poe(t.madeira(T_, (0, 1, 0), '#8a5a32', '#3d2110', .007, .44, 57), i(58))
    B.guarda_('panos', r, T_.fim(ao=.95), A)



@feito
def estandarte(tam=TAM or 1024):
    r = A.assado('estandarte', lambda: assa((mastro, manto), tam, ('listra', 'fita'))); T_ = B.limpo(t.Tela(r[1], r[2])); P = T_.P; i = T_.id; li, fi = T_['listra'], T_['fita']
    c, ru, m, h = trama(T_, .50, .0030, .14, 3, .66); c = t.mist(c, np.full(3, .96, F32) * (.88 + .24 * t.ruido(P, .0022, 5, 1)[..., None]), li); c = t.mist(c, np.full(3, .20, F32), fi); T_.poe((c, ru - .10 * li, m, h), i(50)); c, ru, m, h = trama(T_, .90, .0020, .10, 6, .75); T_.poe((c, ru, m, h), i(51))
    T_.poe(t.madeira(T_, (0, 1, 0), '#6b4021', '#251208', .012, .44, 4), i(52)); T_.poe(t.bronze(T_, rug=.32, quanto=.35, s=6), i(53)); c, ru, m, h = trama(T_, .72, .0036, .18, 12, .46); c = t.mist(c, np.full(3, .34, F32), li); T_.poe((c, ru, m, h), i(54))
    c, ru, m, h = trama(T_, .90, .0024, .12, 31, .66); T_.poe((c * t.lin('#f3e6c6'), ru, m, h), i(55)); T_.poe((t.lin('#cf8f24') * (.72 + .56 * t.ruido(P, .0018, 32, 1)[..., None]) * (1 - .4 * T_.fundo[..., None]), .56, 0.0, 0.0), i(55) * li); T_.poe((t.lin('#5a2417') * (.75 + .5 * t.ruido(P, .0018, 33, 1)[..., None]), .70, 0.0, 0.0), i(55) * fi)
    B.guarda_('estandarte', r, T_.fim(ao=.95), A)


@feito
def festa(tam=TAM or 1024):
    r = A.assado('festa', lambda: assa((guirlanda, laco), tam, ('tom', 'nervo', 'ponta', 'verso', 'listra'), casas=4)); T_ = B.limpo(t.Tela(r[1], r[2])); P = T_.P; i = T_.id; K = lambda k: T_[k][..., None]; n = t.ruido(P, .013, 3, 3)[..., None]; fu = np.clip(T_.fundo * .9 + (1 - T_.AO) * .55, 0, 1)[..., None]; fi_ = t.ruido(P, .0018, 5, 1)[..., None]
    c = t.mist(t.lin('#2f5220'), t.lin('#7f9a3f'), np.clip(K('tom') * .75 + (n - .5) * .7, 0, 1)); c = t.mist(c, t.lin('#a9b868'), K('nervo') * .55); c = t.mist(c, t.lin('#93a06a'), K('verso') * .75); c = t.mist(c, t.lin('#8c7a34'), K('ponta') * np.clip(n * 1.6 - .9, 0, 1)); c = c * (1 - .80 * fu) * (1 + (fi_ - .5) * .16); T_.poe((c, .40 + .22 * n[..., 0] + .25 * K('verso')[..., 0], 0.0, 0.0), i(80))
    for k, (dentro_, fora_, fresta) in ((81, ('#9a1d33', '#d2465a', '#6c1123')), (82, ('#e2bfa2', '#f3e6d2', '#c39470'))): c = t.mist(t.lin(dentro_), t.lin(fora_), np.clip(K('ponta') ** 1.4 * .95 + (n - .5) * .25, 0, 1)); c = t.mist(c, t.lin(fresta), fu * .75) * (1 + (fi_ - .5) * .10); T_.poe((c, .62 - .08 * n[..., 0], 0.0, 0.0), i(k)); T_.AO = np.where(i(k) > .5, .55 + .45 * T_.AO, T_.AO)   # (light goes through a petal: no pit of a rose is black)
    c = t.mist(t.lin('#3a2413'), t.lin('#a8774a'), np.clip(K('ponta') * .9 + (n - .5) * .4, 0, 1)); c = c * (1 - .80 * fu); T_.poe((c, .72, 0.0, 0.0), i(83)); c = t.lin('#a3171b') * (1 + (n - .5) * .5) * (1 - .75 * fu); T_.poe((c, .22 + .2 * n[..., 0], 0.0, 0.0), i(84))
    c, ru, m, h = trama(T_, .74, .0018, .10, 9, .66); c = t.mist(c, np.full(3, .93, F32), T_['listra']); T_.poe((c, ru - .22, m, h), i(85))
    B.guarda_('festa', r, T_.fim(ao=.95), A)


def folha_(T_, base='#d8c290', s=0, neutra=True):
    """A sheet of pressed reed, or a skin scraped thin: its two ways of fibre, browner at what the hand turns."""
    P = T_.P; n = t.ruido(P, .05, s, 4); q = t.ruido(P, .0030, s + 1, 2); fu = np.clip(T_.fundo * .9 + (1 - T_.AO) * .5, 0, 1); c = (np.full(3, .80, F32) if neutra else t.lin(base)) * (1 + (n[..., None] - .5) * .30) * (1 + (q[..., None] - .5) * .22); return t.mist(c, c * np.array([.42, .32, .22], F32), fu * .8), .78 + .1 * (n - .5), 0.0, (q - .5) * F32(.0002)
@feito
def escrita(tam=TAM or 1024):
    r = A.assado('escrita', lambda: assa((rolos, tabuletas, livros, barro_, contas_, escrivaninha), tam, ('listra', 'dobra', 'tinta', 'cera', 'risco', 'embute', 'miolo', 'pu', 'pv', 'pagina'), casas=4)); T_ = B.limpo(t.Tela(r[1], r[2])); P = T_.P; i = T_.id; K = lambda k: T_[k]
    c, ru, m, h = folha_(T_); c = c * (1 - .45 * K('dobra')[..., None]) * (1 - .35 * K('listra')[..., None]); T_.poe((c, ru, m, h), i(60)); T_.poe((t.mist(c, np.full(3, .035, F32), K('tinta') * (.72 + .28 * t.ruido(P, .006, 9, 2))), ru, m, h), i(61)); T_.poe(linho(T_, '#8a3a24', 5), i(62)); T_.poe(cera(T_, '#7a4a30'), i(63))
    c, ru, m, h = t.madeira(T_, (0, 0, 1), '#8a5630', '#3a1f0f', .009, .46, 6); T_.poe((c, ru, m, h), i(64)); w = K('cera'); n = t.ruido(P, .03, 7, 3); T_.poe((t.lin('#2a1713') * (1 + (n[..., None] - .5) * .5), .34 + .15 * n, 0.0, 0.0), i(64) * w); T_.poe((t.mist(t.lin('#2a1713'), t.lin('#a5784e'), np.full(n.shape, .8, F32)), .6, 0.0, 0.0), i(64) * K('risco') * np.maximum(w, .0) )
    # (the painted pages: the picture laid on the sheet, rubbed where it folds)
    from scipy import ndimage as nd
    I = paginas(); hh, ww = I.shape[:2]; u, v = K('pu'), K('pv'); L_ = np.stack([nd.map_coordinates(I[..., k], [np.clip(v / PAG[1] * hh - .5, 0, hh - 1), np.clip(u / (PAG[0] * 6) * ww - .5, 0, ww - 1)], order=1) for k in range(3)], -1); L_ = np.where(L_ <= .04045, L_ / 12.92, ((L_ + .055) / 1.055) ** 2.4).astype(F32); c, ru, m, h = folha_(T_, '#dcc89c', 4, False); g = passo(.62, .80, t.ruido(P, .010, 11, 3) + .35 * T_.aresta); cal = t.lin('#e9dcbc'); pint_ = L_ * (.82 + .36 * t.ruido(P, .02, 12, 3)[..., None]) * (1 - .4 * T_.fundo[..., None]); T_.poe((c * (1 - .55 * K('dobra')[..., None]), ru, m, h), i(65)); T_.poe((t.mist(pint_, c, g * .75), .66, 0.0, 0.0), i(65) * (K('pagina') > .5))
    T_.poe(t.madeira(T_, (0, 0, 1), '#5a2f1a', '#1e0d07', .010, .36, 8), i(66)); T_.poe((t.lin('#1f7f7c') * (.75 + .5 * t.ruido(P, .006, 13, 2)[..., None]), .28, 0.0, 0.0), i(66) * K('embute')); T_.poe((t.lin('#a63a22') * (.8 + .4 * t.ruido(P, .006, 14, 2)[..., None]), .34, 0.0, 0.0), i(66) * K('miolo'))
    n = t.ruido(P, .03, 15, 4); c = t.mist(t.lin('#8e6a48'), t.lin('#c39a6c'), n) * (1 - .34 * T_.fundo[..., None]); c = t.mist(c, t.lin('#6b4a30'), K('risco') * .55); q = t.ruido(P, .0026, 16, 2); T_.poe((c * (1 + (q[..., None] - .5) * .25), .88, 0.0, (q - .5) * F32(.0003)), i(67))
    T_.poe(t.madeira(T_, (1, 0, 0), '#a06f3e', '#4a2a14', .008, .55, 17), i(68)); T_.poe(linho(T_, '#b99a63', 18), i(69)); T_.poe(linho(T_, '#8e3f28', 19), i(70)); T_.poe(linho(T_, '#4c6470', 20), i(71)); c, n, fu = neutro(T_, .72, .16, .02, 21, .6, .06); T_.poe((c * t.lin('#b87a56') / .66, .74, 0.0, 0.0), i(72)); T_.poe((np.full(3, .012, F32), .16, 0.0, 0.0), i(73)); T_.poe(t.madeira(T_, (1, 0, 0), '#c49a5a', '#7d5526', .006, .5, 22), i(74)); T_.poe(t.marfim(T_, '#e6d6b4', '#8a6036', .34, 23), i(75)); T_.poe(t.madeira(T_, (0, 1, 0), '#4e2614', '#180a05', .008, .30, 24), i(76)); T_.poe(t.bronze(T_, rug=.30, quanto=.2, s=25), i(76) * passo(.0140, .0125, P[..., 1])); T_.poe(cera(T_, s=26), i(77))
    B.guarda_('escrita', r, T_.fim(ao=.95), A)


if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if k != 'ver']; A.main(a) if a else None
    if 'ver' in sys.argv: [B.olha(k, A=A) for k in A.FEITO if k in a]
