# nordico_a: ten tablets of the Norse, «o entalhe» — the gods and the fighters — and, first, the carver's kit they are all made with (Goiva, the gouge:
# pieces of oak laid one over another, rounded, grooved, painted, rubbed), its people (faces, hair, braids, hands, cloth, mail) and its beasts.
#
#   from nordico_a import *                     another hand's file takes the kit from here
#   E = goiva('#2f4a66', seed=3)                the panel: 0.80 × 0.90 m, y UP; painted boards, the grain up and down
#   L = E.em(.40, .30, .25, g=.1, vira=False)   a place: in it one unit is .25 m. Every measure (alto, larg, sobre) is in the place's units; z alone is metres
#   p = L.peca(outline, cor, z=.010, alto=.05)  a piece of wood: z its foot (None: it lies on what is under it, `sobre` above); alto how far it swells;
#                                               jeito: infla (a body) redondo (a rounded slab) folha chanfro plano; contorno=(d, w): a line cut d inside its edge
#   with L.dentro(p): …                         what is cut, painted or laid here stays within that piece
#   L.risco(line, w)  L.dobra(line, w)          a cut line; a soft fold        L.barro(outline, alto, s): clay added (or taken, alto < 0) softly
#   L.fio(line, w, cor)  L.mecha(line, w, cor)  a ribbon; a lock of hair, grooved      L.tinta(outline, cor, k, s): paint alone, its edge soft by s
#   rosto(L, …)  perfil(L, …)                   a face from the front (yaw turns it) and from the side: 1 unit from chin to crown, the chin at the origin
#   punho(L, …)  mao(L, …)  braco(L, …)         a fist on a shaft, an open hand, a sleeve with its arm
#   return acaba_entalhe(E)                     the paint rubbed off the ridges, dust, the baked pictures for banca()
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from carta import *
import skia
from contextlib import contextmanager
from math import pi, sin, cos, atan2, hypot
from scipy import sparse
from scipy.sparse.linalg import spsolve
from nordico_plano import lenho
from entrelaco import Trama, liso

# ------------------------------ the colours ------------------------------
CARV, MEL, TREVA, OSSO, CREME = '#4a2f1c', '#a8733f', '#1a100c', '#e4d6b4', '#efe2c4'
VERM, VINHO, AZUL, NOITE, CLARO = '#a63a26', '#6a2019', '#35587d', '#1c3350', '#7fa0b4'
OCRE, MOSTARDA, MUSGO, PINHO, FOLHA_ = '#d49a37', '#b97f2a', '#5d7443', '#2c4a38', '#8ea05c'
FERRO, ACO, PRETO_, COURO, PELE_URSO = '#5b6066', '#aab2b8', '#211d1e', '#7a4a2a', '#5e3d26'
OURO_, PRATA = '#f0c674', '#ccd3d8'
PELE = dict(clara='#e9bd95', media='#dba377', corada='#cf8c63', palida='#edcfb0')
PELO = dict(ruivo='#b04a1c', louro='#dca84a', cinza='#aeb0ac', branco='#e2ddcd', preto='#38302e', castanho='#7a4a28', palha='#e9c77c')


PELES = list(PELE.values())                                          # (skins: the grain of the wood shows half as much on them; a face adds its own)


def _liso(cor):
    """How much grain a colour takes: a skin half of it, all else the whole."""
    c = cor if isinstance(cor, str) else cor[0] if isinstance(cor, tuple) else None
    return .38 if c and min(np.abs(hexa(c) - hexa(p)).max() for p in PELES) < .075 else 1.


# ------------------------------ the gouge ------------------------------
def _soma(ps):
    q = skia.Path()
    for p in ps: q.addPath(p)
    return q


class Goiva:
    """The board and the place on it where the hand is."""
    def __init__(s, F, M=None, e=1., raiz=None):
        s.F, s.M, s.e, s.raiz = F, np.array([[1., 0, 0], [0, 1, 0]]) if M is None else M, e, raiz or s
        s.clip = None if raiz is None else 0

    # -- places
    def em(s, x=0., y=0., k=1., g=0., vira=False, estica=(1., 1.)):
        c, n, v = cos(g), sin(g), -1 if vira else 1
        L = np.array([[k * c * v * estica[0], -k * n * estica[1], x], [k * n * v * estica[0], k * c * estica[1], y], [0, 0, 1]])
        return Goiva(s.F, s.M @ L, s.e * k, s.raiz)

    def pts(s, P): P = np.asarray(P, float); return P @ s.M[:, :2].T + s.M[:, 2]

    def volta(s, P): """World → this place."""; return (np.asarray(P, float) - s.M[:, 2]) @ np.linalg.inv(s.M[:, :2]).T

    def via(s, a):
        """An outline (points, a path, or a list of them) in the board's own metres."""
        if isinstance(a, Peca): return a.path
        if isinstance(a, skia.Path):
            m = skia.Matrix()
            (p, q, r), (t, u, v) = s.M
            m.setAll(p, q, r, t, u, v, 0, 0, 1)
            o = skia.Path()
            a.transform(m, o)
            return o
        if isinstance(a, (list, tuple)) and len(a) and (isinstance(a[0], (skia.Path, np.ndarray)) or (np.ndim(a[0]) == 2)): return _soma([s.via(q) for q in a])
        return mo.via(s.pts(a), True)

    # -- masks, only as large as they must be
    def _masc(s, path, folga=0.):
        F = s.F; b = path.getBounds(); f = folga + 3 / F.px
        x0, x1 = max(0, int((b.left() - f) * F.px)), min(F.nx, int((b.right() + f) * F.px) + 2)
        y0, y1 = max(0, int(F.ny - (b.bottom() + f) * F.py)), min(F.ny, int(F.ny - (b.top() - f) * F.py) + 2)
        if x1 - x0 < 2 or y1 - y0 < 2: return None, None
        S = skia.Surface(x1 - x0, y1 - y0)
        c = S.getCanvas()
        c.clear(skia.ColorBLACK)
        c.translate(-x0, F.ny - y0)
        c.scale(F.px, -F.py)
        c.drawPath(path, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
        m = S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255; g = (slice(y0, y1), slice(x0, x1))
        if s.raiz.clip is not None: m = m * s.raiz.clip[g]
        return m, g

    def _dist(s, m):
        q = np.pad(m >= .5, 1, mode='edge')                                     # (a piece that leaves the window is not rounded at the window's edge)
        if q.all(): return np.full(m.shape, 1., np.float32)
        d = nd.distance_transform_edt(q, sampling=(1 / s.F.py, 1 / s.F.px))[1:-1, 1:-1]; return np.maximum(d - .5 / s.F.px, 0).astype(np.float32)

    def _infla(s, m, n=84):
        """The shape blown like a skin over a frame: 0 at the edge, 1 where it is thickest, no crease in the middle."""
        h, w = m.shape; k = max(h, w) / n; H, W = max(3, int(round(h / k))), max(3, int(round(w / k)))
        if k > 1: a = nd.zoom(borra(m, k * .45, False, False), (H / h, W / w), order=1, mode='nearest', grid_mode=True)
        else: a, (H, W) = m, (h, w)
        b = np.pad(a > .42, 1)
        idx = np.full(b.shape, -1)
        q = np.where(b)
        N = len(q[0])
        if N < 3: return m
        idx[q] = np.arange(N); L, C, V = [np.arange(N)], [np.arange(N)], [np.full(N, 4.)]
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            j = idx[q[0] + dy, q[1] + dx]
            ok = j >= 0
            L.append(np.arange(N)[ok])
            C.append(j[ok])
            V.append(np.full(ok.sum(), -1.))
        u = spsolve(sparse.csc_matrix((np.concatenate(V), (np.concatenate(L), np.concatenate(C))), (N, N)), np.ones(N))
        U = np.zeros(b.shape, np.float32)
        U[q] = u
        U = U[1:-1, 1:-1]
        U = np.sqrt(np.maximum(U, 0) / U.max())
        if k > 1:
            U = nd.zoom(U, (h / H, w / W), order=1, mode='nearest', grid_mode=True)[:h, :w]
            U = borra(np.pad(U, ((0, h - U.shape[0]), (0, w - U.shape[1])), mode='edge'), k * .8, False, False)
        return np.clip(U, 0, 1)

    # -- the piece
    def peca(s, a, cor, z=None, alto=.06, larg=None, jeito='infla', sobre=.0, contorno=None, roda=.55, escuro=.30, asp=.56, metal=0, cai=.0, luz=.14, grao=1.):
        """Lays a piece of wood over all there is and paints it. cor: a colour, (c0, c1, p0, p1) along a line, or a function of this place's (x, y) → hex mix
        (0…1, c0, c1)."""
        grao = grao * _liso(cor)
        F, e = s.F, s.e
        path = s.via(a)
        m, g = s._masc(path, .032 if cai else .014)
        if m is None: return Peca(path, None, None)
        d = s._dist(m)
        r = max((larg if larg is not None else {'infla': .05, 'redondo': .12, 'folha': .12, 'chanfro': .05}.get(jeito, .02)) * e, 1.5 / F.px)
        t = np.clip(d / r, 0, 1)
        q = np.sqrt(np.maximum(1 - (1 - t) ** 2, 0))
        if jeito == 'infla': q = q * (.22 + .78 * s._infla(m))
        elif jeito == 'folha': q = .35 * np.clip(t * 5, 0, 1) + .65 * np.sin(t * pi / 2)
        elif jeito == 'chanfro': q = t
        elif jeito == 'plano': q = np.clip(t * 1.5, 0, 1)
        if z is None: base = borra(F.z[g], max(2., .012 * F.px * min(1, e * 4)), False, False) + sobre * e
        else: base = z
        # (the ground just outside goes dark and dips: what is over is seen to be over; `cai`: a soft shade thrown down and to the right)
        w1 = np.clip(borra(m, .0024 * F.px, False, False) * 2.1, 0, 1) * (1 - m); k = 1 - roda * w1
        if cai:
            dy, dx = max(1, int(.006 * F.py)), max(1, int(.005 * F.px))
            so = np.pad(m, ((dy, 0), (dx, 0)))[:m.shape[0], :m.shape[1]]
            k = k * (1 - cai * np.clip(borra(so, .007 * F.px, False, False) * 1.2, 0, 1) * (1 - m))
        if roda or cai: F.c[g] *= k[..., None]
        b = m > .5; F.z[g] = np.where(b, base + q * alto * e, F.z[g] - w1 * .0012 * (roda > 0))
        c = s._cor(cor, g); ga, fi = F.grao; ga, fi = ga[g], fi[g]
        if metal: c = c * (1 + F.nu[g] * .10)[..., None]
        else:
            c = c * (1 - grao * (.20 * ga + .10 * np.clip(-fi, 0, 1)) + F.nu[g] * .16)[..., None]
            if luz: c = c * (1 - luz * 1.5 + luz * 2.3 * q)[..., None]           # (the swelling catches the paint's light, the edges keep the soot)
        c = c * (1 - escuro * np.exp(-d / .0026))[..., None]
        F.c[g] += (c - F.c[g]) * m[..., None]; F.r[g] = np.where(b, asp, F.r[g]); F.m[g] = np.where(b, float(metal), F.m[g])
        if not metal: F.z[g] += np.where(b, ga * .00035 * grao, 0)
        if contorno: s._linha_dentro(g, m, d, contorno[0] * e, contorno[1] * e, *contorno[2:])
        return Peca(path, m, g)

    def _linha_dentro(s, g, m, d, a, w, fundo=.0016, k=.75):
        q = np.clip(1.3 - np.abs(d - a) / (w * .5), 0, 1) * (m > .5)
        F = s.F
        F.z[g] -= q * fundo
        F.c[g] += (lin(hexa(TREVA)) - F.c[g]) * (q * k)[..., None]

    def _cor(s, cor, g):
        F = s.F
        if isinstance(cor, str): return np.broadcast_to(lin(hexa(cor)), (g[0].stop - g[0].start, g[1].stop - g[1].start, 3)).astype(np.float32)
        x = (np.arange(g[1].start, g[1].stop) + .5) / F.px
        y = (F.ny - np.arange(g[0].start, g[0].stop) - .5) / F.py
        X, Y = np.meshgrid(x, y)
        I = np.linalg.inv(s.M[:, :2])
        X, Y = X - s.M[0, 2], Y - s.M[1, 2]
        X, Y = I[0, 0] * X + I[0, 1] * Y, I[1, 0] * X + I[1, 1] * Y
        if callable(cor): c0, c1, t = cor(X, Y)
        else:
            c0, c1, p, q = cor
            if np.ndim(q) == 0: t = np.hypot(X - p[0], Y - p[1]) / q
            else: u = np.subtract(q, p); t = ((X - p[0]) * u[0] + (Y - p[1]) * u[1]) / (u @ u)
        a, b = lin(hexa(c0)), lin(hexa(c1)); return (a + (b - a) * np.clip(t, 0, 1)[..., None]).astype(np.float32)

    @contextmanager
    def dentro(s, a):
        r = s.raiz
        antes = r.clip
        F = s.F
        M = np.zeros((F.ny, F.nx), np.float32)
        if isinstance(a, Peca):
            if a.g is not None: M[a.g] = a.m
        else:
            m, g = s._masc(s.via(a))
            if m is not None: M[g] = m
        r.clip = M if antes is None else M * antes
        try: yield
        finally: r.clip = antes

    # -- on the piece
    def risco(s, P, w=.012, fundo=.0016, k=.80, cor=TREVA, pontas=(1, 1)):
        """A cut line (or many: a list of lines), the soot in it."""
        P = P if isinstance(P, list) and np.ndim(P[0]) != 1 else [P]; e = s.e; w_ = np.multiply(w, e)
        path = _soma([q if isinstance(q, skia.Path) else mo.fita(s.pts(q), w_, pontas) for q in P]); m, g = s._masc(path)
        if m is None: return
        F = s.F
        F.z[g] -= m * fundo
        F.c[g] += (lin(hexa(cor)) - F.c[g]) * (m * k)[..., None]
        F.m[g] = np.where((m > .5) & (k > .5), 0, F.m[g])

    def barro(s, a, alto, suave_=.05, sombra=0.):
        """Clay added (or taken) under the paint, its edge soft; sombra: it takes some of the light with it."""
        path = s.via(a); e = s.e; m, g = s._masc(path, suave_ * e * 2.4)
        if m is None: return
        cl = s.raiz.clip
        q = borra(m, suave_ * e * s.F.px, False, False)
        q = q if cl is None else q * cl[g]
        s.F.z[g] += q * alto * e
        if sombra: s.F.c[g] *= (1 - sombra * q)[..., None]

    def dobra(s, P, w=.05, fundo=.03, sombra=.38, crista=.5):
        """A fold of cloth (or a list), as a gouge leaves it: a narrow cut that thins at both ends, and beside it, on the side of the light, a rounded ridge."""
        P = P if isinstance(P, list) else [P]
        e = s.e
        W = np.asarray(w if np.ndim(w) else [w * .2, w, w * .8, w * .1], float) * e
        wm = W.max()
        pp = [liso(s.pts(q), wm * .15) if len(q) > 2 else s.pts(q) for q in P]; m, g = s._masc(_soma([mo.fita(q, W * .34) for q in pp]), wm * 2.2)
        if m is None: return
        F = s.F; F_ = lambda q, k: borra(q, wm * k * F.px, False, False); d = max(1, int(round(wm * .42 * F.px)))
        corte = F_(m, .07); lombo = np.pad(F_(m, .30), ((d, d), (d, d)), mode='edge')[2 * d:, 2 * d:]                      # (the ridge: the same line, moved up and to the left)
        vale = F_(m, .36); cl = s.raiz.clip
        if cl is not None: corte, lombo, vale = corte * cl[g], lombo * cl[g], vale * cl[g]
        fu = fundo * e; F.z[g] += (-corte * .75 - vale * .55 + lombo * (.9 + crista)) * fu
        F.c[g] *= (1 - np.clip(corte * .72 + vale * .42, 0, 1) * min(1, sombra * 1.5))[..., None]; F.c[g] *= (1 + np.clip(lombo - corte, 0, 1) * .34)[..., None]

    def tinta(s, a, cor, k=1., suave_=0., asp=None, metal=None, grao=1.):
        path = s.via(a); m, g = s._masc(path, suave_ * s.e * 2.6)
        if m is None: return
        F = s.F
        if suave_: m = borra(m, suave_ * s.e * F.px, False, False); m = m if s.raiz.clip is None else m * s.raiz.clip[g]
        c = s._cor(cor, g) * (1 - .18 * grao * F.grao[0][g] + F.nu[g] * .14 * grao)[..., None]; F.c[g] += (c - F.c[g]) * (m * k)[..., None]
        if asp is not None: F.r[g] = np.where(m > .5, asp, F.r[g])
        if metal is not None or k > .6: F.m[g] = np.where(m > .5, float(metal or 0), F.m[g])

    def fio(s, P, w, cor, jeito='redondo', larg=None, pontas=(1, 1), **q):
        """A ribbon along a line, w its whole width (a number, or some spread from end to end)."""
        larg = np.max(w) * .5 if larg is None else larg; q.setdefault('alto', np.max(w) * .35); return s.peca(mo.fita(P, w, pontas), cor, jeito=jeito, larg=larg, **q)

    def mecha(s, P, w, cor, sulcos=2, z=None, alto=None, sobre=.0, k=.62, curva_=True, cor2=None, **q):
        """A lock of hair: a ribbon that thins to its point, grooves cut along it. w: its width, or some spread along it."""
        P = ab(P, 10) if curva_ else np.asarray(P, float)
        W = w if np.ndim(w) else [w * .55, w, w * .92, w * .62, w * .08]
        wm = np.max(W)
        alto = wm * .42 if alto is None else alto
        p = s.peca(mo.fita(P, W, (1, 0)), cor, z=z, alto=alto, larg=wm * .5, jeito='redondo', sobre=sobre, **q)
        t = np.linspace(0, 1, len(P))
        T = np.gradient(P, axis=0)
        T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9)
        N = np.stack([-T[:, 1], T[:, 0]], 1)
        L_ = np.interp(t, np.linspace(0, 1, len(W)), W)
        i0, i1 = int(len(P) * .05), int(len(P) * .90)
        for j in range(sulcos):
            f = (j + 1) / (sulcos + 1) - .5; s.risco((P + N * (L_ * f)[:, None])[i0:i1], [wm * .03, wm * .085, wm * .02], .0013, k)
        if cor2: s.risco((P + N * (L_ * .30)[:, None])[i0 + 1:int(len(P) * .7)], [wm * .02, wm * .10, wm * .02], -.0004, .55, cor2)
        return p

    def ouro(s, a, cor=OURO_, asp=.32, **q): q.setdefault('escuro', .45); return s.peca(a, cor, asp=asp, metal=1, **q)


class Peca:
    def __init__(s, path, m, g): s.path, s.m, s.g = path, m, g


def goiva(cor=AZUL, seed=1, tabuas=4, cor2=None, gasto=.35, frincha=TREVA):
    """The panel: `tabuas` boards side by side, painted with a flat colour (cor2: the colour it turns to at the foot), a little dry, the joints dark."""
    F = Folha(LARG, ALTO, (PX // 2 if MEIO else PX) / LARG, 2, False, False, cor, .62, seed, W=PX // 2 if MEIO else PX, H=PY // 2 if MEIO else PY)
    h, w = F.ny // 2, F.nx // 2
    up = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1).astype(np.float32)
    r = np.random.default_rng(seed)
    t, f, no, _ = lenho(w, h, F.py / 2, F.px / 2, seed + 40, .017, [(r.uniform(.1, .8), r.uniform(.1, .7), .012)], 1.1, .6)
    F.grao = up(borra(t.T, .5, False, False)), up(f.T)
    F.nu = up(ruido(h, w, .22 * F.px / 2, seed + 5, 4, wx=False, wy=False)).clip(-1, 1)
    E = Goiva(F)
    Y = 1 - (np.arange(F.ny) + .5) / F.ny
    a, b = lin(hexa(cor)), lin(hexa(cor2 or cor))
    c = (b + (a - b) * suave(.05, .75, Y)[:, None])[:, None]
    F.c[:] = c * (1 - .30 * F.grao[0] + F.nu * .20 - .14 * np.clip(-F.grao[1], 0, 1))[..., None]
    F.z += F.grao[0] * .0006
    seco = up(np.clip(ruido(h, w, .06 * F.px / 2, seed + 7, 4, wx=False, wy=False) * 1.4 + f.T * .5 - .35, 0, 1)) * gasto
    F.c += (lin(hexa('#8a5c36')) - F.c) * seco[..., None]
    if tabuas > 1:
        xs = np.linspace(0, LARG, tabuas + 1)[1:-1] + r.uniform(-.03, .03, tabuas - 1)
        X = (np.arange(F.nx) + .5) / F.px
        q = np.zeros(F.nx)
        lv = np.zeros(F.nx)
        for i, x in enumerate(xs):
            d = np.abs(X - x)
            q = np.maximum(q, np.clip(1.4 - d / .0022, 0, 1))
            lv += (X > x) * r.uniform(-.0012, .0012)
            F.z -= (np.clip(1 - d / .006, 0, 1) ** 2 * .0022)[None].astype(np.float32)
        F.z += lv[None].astype(np.float32); F.c += (lin(hexa(frincha)) - F.c) * (q * .85)[None, :, None]; F.z -= (q * .002)[None].astype(np.float32)
    return E


def acaba_entalhe(E, gasto=1., madeira='#9c6a3b', poeira=.40, teto=.034, vinheta=.18, viva=1.16, **k):
    """The years: the paint rubbed thin on the ridges so that the oak shows, dust in the cuts; then the baked pictures (what banca wants)."""
    F = E.F
    z = F.z
    mx = np.quantile(z, .9995)
    F.z = z if mx <= teto else np.where(z > .012, .012 + (z - .012) * (teto - .012) / (mx - .012), z)
    h, w = F.H, F.W
    fino = np.repeat(np.repeat(ruido(h, w, .030 * F.W / F.w, F.seed + 62, 4, False, False, .62), F.ss, 0), F.ss, 1)
    q = F.quinas(.0045) * np.clip(.30 + fino * 1.5, 0, 1) * (F.m < .5) * gasto
    q = np.clip(q * .75, 0, .72)
    F.c += (lin(hexa(madeira)) * (1 + F.nu[..., None] * .2) - F.c) * q[..., None]
    F.z -= q * .0003
    F.mao(.00022, .03)
    F.gasta('#6d5f4c', poeira, .16)
    if vinheta:
        x = np.linspace(-1, 1, F.nx)[None]
        y = np.linspace(-1, 1, F.ny)[:, None]
        F.c *= (1 - vinheta * np.clip(np.maximum(np.abs(x), np.abs(y)) ** 6, 0, 1))[..., None]
    F.c = F.c.mean(-1, keepdims=True) * (1 - viva) + F.c * viva; F.c = np.clip(F.c, 0, .86); return acaba(F, anos=0, raios=k.pop('raios', (.003, .008, .022, .05)), **k)


# ------------------------------ light and tint ------------------------------
def campo_(E):
    F = E.F
    return ((np.arange(F.nx) + .5) / F.px)[None].astype(np.float32), ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None].astype(np.float32)


def luz(E, x, y, r, cor, k=.6, soma=.10, pot=2., esc=0.):
    """A light that falls on all there is round (x, y): the paint takes its colour; soma: how much it glows by itself; esc: the dark it leaves outside."""
    X, Y = campo_(E)
    g = np.exp(-(np.hypot(X - x, Y - y) / r) ** pot)[..., None]
    c = lin(hexa(cor))
    c = c / max(c.max(), 1e-6)
    F = E.F
    F.c *= (1 - esc * (1 - g)) * (1 + k * g * (c * 1.6 - .25)); F.c += c * g * soma * (F.m < .5)[..., None]


def tinge(L, a, cor, k=1., s=0., ref=.42):
    """The same carving in another skin: the colour changes, the light and shade of the piece stay."""
    path = L.via(a); m, g = L._masc(path, s * L.e * 2.6)
    if m is None: return
    F = L.F
    if s: m = borra(m, s * L.e * F.px, False, False)
    if L.raiz.clip is not None: m = m * L.raiz.clip[g]
    v = F.c[g] @ np.array([.3, .5, .2], np.float32); q = lin(hexa(cor)) * np.clip(v / ref, 0, 1.5)[..., None]; F.c[g] += (q - F.c[g]) * (m * k)[..., None]


def raios_(E, x, y, n, r0, r1, w, cor, k=.5, a0=0., s=.004):
    for a in np.arange(n) * 2 * pi / n + a0:
        E.tinta(mo.fita([(x + cos(a) * r0, y + sin(a) * r0), (x + cos(a) * r1, y + sin(a) * r1)], [w * .25, w], (0, 0)), cor, k, s)


# ------------------------------ faces ------------------------------
def esp(P): """The right half of an outline (from the top's middle to the foot's) → the whole."""; P = np.asarray(P, float); return np.vstack([P, (P * [-1, 1])[::-1]])


def rosto(L, yaw=0., pele=PELE['media'], pelo=PELO['ruivo'], olho='#5f8fae', mulher=False, boca='seria', bigode=1., barba=None, nariz=1., sobr=1., fechado=0, idade=0.,
        tinta=None, largo=1., olhar=(0., 0.), z=None, zanga=0., arregala=1., meia=0., torto=0., labio=None, ergue=(0., 0.)):
    """A face from the front, its chin at the origin and its crown at (0, 1). yaw (−1…1): turned to the left or to the right; bigode 0…1.4; barba: a length (its locks are laid by
    barba_longa / barba_curta after this); fechado: ±1 the eye that is shut, 2 both; boca: seria sorri ri grita sopra; ergue: how much each brow is lifted (left, right); torto: one corner of it higher;
    meia: how far the lids are down (0…1); tinta(L, q): war paint, under the eyes and the nose. → q, the turn itself."""
    fi = yaw * .55
    R = .47
    esc = '#8a4a30'
    PELES.append(pele)
    def q(P, prof=0.):
        P = np.atleast_2d(np.asarray(P, float)) * [largo, 1]
        x = np.clip(P[:, 0] / R, -.985, .985)
        return np.stack([R * np.sin(np.arcsin(x) + fi) * .97 + prof * sin(fi) - .05 * fi, P[:, 1]], 1)
    cara = [(0, 1.0), (.17, .975), (.29, .88), (.345, .74), (.352, .58), (.335, .42), (.30, .27), (.215, .115), (.12, .03), (0, 0)] if not mulher else [(0, 1.0),
            (.17, .975), (.285, .88), (.336, .74), (.340, .58), (.326, .42), (.282, .26), (.185, .10), (.090, .022), (0, 0)]
    C = cv(esp(cara) * [largo, 1] + [fi * .05, 0], 6); C[:, 0] += fi * (.20 if mulher else .30) * np.clip(1 - C[:, 1] / .55, 0, 1)   # (the chin goes with the nose)
    C[:, 0] -= fi * .10 * np.clip(1 - np.abs(C[:, 1] - .42) / .3, 0, 1) * (C[:, 0] * fi > 0)
    f = L.peca(C, pele, z=z, alto=.17, larg=.10, luz=.20, escuro=.40)
    with L.dentro(f):
        # (the side turned away)
        s = 1 if yaw >= 0 else -1; L.tinta(cv([(-s * .20, 1), (-s * .24, .6), (-s * .18, .2), (-s * .08, -.05), (-s * .6, -.05), (-s * .6, 1)]), '#7c3f2a', .26, .07)
        for x in (-1, 1):
            L.barro(q(bola(x * .165, .545, .115, .085)), -.055, .035, .16)
            L.barro(q(bola(x * .20, .385, .10, .075)), .045, .045)
            L.tinta(q(bola(x * .215, .37, .085, .065)), '#c4553a', .34 if mulher else .28, .035)
            if not mulher: L.barro(q(fitap([(x * .05, .625), (x * .16, .675), (x * .29, .62)], .07)), .04, .022)
        if idade:
            L.risco([q(ab([(-.17, .80 + i * .055), (-.06, .785 + i * .055), (.06, .785 + i * .055), (.17, .80 + i * .055)], 6)) for i in range(2)], .014, .0008,
                    .35 * idade, esc)
            L.risco([q(ab([(x * .115, .345), (x * .175, .27), (x * .185, .20)], 6)) for x in (-1, 1)], [.006, .022, .006], .0012, .5 * idade, esc)
            L.risco([q(ab([(x * .27, .55 + d), (x * .315, .56 + d * 2.2)], 4)) for x in (-1, 1) for d in (-.03, 0, .03)], .010, .0006, .4 * idade, esc)
        if tinta: tinta(L, q)
        # the eyes: bone let into the wood, a disc of colour, the lids over them
        for x in (-1, 1):
            if fechado in (x, 2):
                L.barro(q(bola(x * .165, .535, .085, .055)), .055, .02)
                L.risco(q(ab([(x * .070, .535), (x * .12, .505), (x * .175, .497), (x * .25, .525)], 8)), [.012, .030, .012], .0022, .9)
                L.risco([q([(x * (.10 + .045 * i), .500), (x * (.095 + .055 * i), .474)]) for i in range(4)], .010, .001, .6)
                L.risco(q(ab([(x * .13, .72), (x * .155, .62), (x * .165, .50), (x * .20, .38)], 8)), [.008, .024, .020, .006], .0016, .55, '#8c3b2c'); continue
            a = (.050 if mulher else .046) * arregala
            O = q(cv([(x * .072, .528), (x * .115, .528 + a * .85), (x * .165, .530 + a), (x * .220, .528 + a * .75), (x * .262, .530), (x * .215, .528 - a * .75),
                    (x * .160, .528 - a * .92), (x * .108, .528 - a * .62)], 6))
            L.risco(np.vstack([O, O[:1]]), .034, .0012, .85); ob = L.peca(O, OSSO, alto=.030, larg=.03, jeito='redondo', sobre=.004, asp=.35, luz=.05, escuro=.35, grao=0)
            with L.dentro(ob):
                c = q([(x * .163 + olhar[0], .532 + olhar[1])], .01)[0]
                r = .040 * (1.06 if mulher else 1.)
                L.tinta(bola(*c, r * 1.12), '#22313c', 1, grao=0)
                L.tinta(bola(*c, r * .92), olho, 1, grao=0)
                L.tinta(bola(*c, r * .50), '#0d0a0a', 1, asp=.2)
                L.tinta(bola(c[0] - r * .35, c[1] + r * (.42 - .9 * meia), r * .24), '#ffffff', 1)
                if meia:                                                  # (the lid comes down over so much of the eye)
                    y = .528 + a * (1.05 - 1.9 * meia)
                    L.peca(q(np.vstack([[(x * .05, .528 + a * 1.6), (x * .05, y - .012)], ab([(x * .11, y + .004), (x * .165, y), (x * .23, y + .006)], 5), [(x * .29, y - .006), (x * .29, .528 + a * 1.6)]])),
                           mix(pele, '#a8603c', .22), alto=.020, larg=.03, jeito='redondo', sobre=.008, grao=0)
                    L.risco(q(ab([(x * .06, y - .010), (x * .11, y + .002), (x * .165, y - .002), (x * .23, y + .003), (x * .28, y - .008)], 6)), [.010, .022, .026, .022, .010], .0010, .92)
            L.fio(q(ab([(x * .064, .524), (x * .112, .528 + a * 1.05), (x * .165, .532 + a * 1.22), (x * .222, .530 + a * .95), (x * .275, .522)], 6)),
                    [.014, .034, .040, .034, .012], mix(pele, '#8a4a30', .30), alto=.022, sobre=.012, roda=.35)
            if mulher:
                L.risco(q(ab([(x * .064, .522), (x * .112, .526 + a * .86), (x * .165, .530 + a), (x * .222, .529 + a * .76), (x * .285, .540)], 6)),
                        [.010, .020, .024, .024, .010], .0008, .95)
            L.risco(q(ab([(x * .095, .528 - a * 1.25), (x * .165, .526 - a * 1.75), (x * .235, .528 - a * 1.2)], 6)), [.004, .012, .004], .0005 if mulher else .0008, .12 if mulher else .35, esc)
        # the nose, its wings, the mouth
        n = nariz * (.78 if mulher else 1.)
        N = np.vstack([q([(-.026 * n, .63)]), q(ab([(-.030 * n, .54), (-.046 * n, .455), (-.085 * n, .395), (-.105 * n, .350), (-.080 * n, .318)], 6), .06),
                q(ab([(-.035 * n, .322), (0, .300), (.035 * n, .322)], 5), .09),
                q(ab([(.080 * n, .318), (.105 * n, .350), (.085 * n, .395), (.046 * n, .455), (.030 * n, .54)], 6), .06), q([(.026 * n, .63)])])
        L.barro(N, .05, .03)
        L.peca(N, mix(pele, '#ffffff', .04), alto=.10 * (n ** .5), larg=.05, sobre=.0, roda=.28, luz=.18, escuro=.22)
        L.tinta(q(bola(0, .355, .05 * n, .035), .09), '#c4553a', .30, .022)
        L.risco([q(ab([(x * .030 * n, .324), (x * .052 * n, .333), (x * .072 * n, .322)], 5), .07) for x in (-1, 1)], .020, .0012, .8)
        L.risco([q(ab([(x * .080 * n, .375), (x * .108 * n, .350), (x * .092 * n, .318)], 5), .06) for x in (-1, 1)], [.004, .012, .006], .0009, .5, esc)
        if zanga: L.risco([q(ab([(x * .028, .60), (x * .040, .66), (x * .030, .72)], 5)) for x in (-1, 1)], [.006, .022, .005], .0014, .6 * zanga, esc)
        _boca(L, q, boca, mulher, pele, torto, labio)
    # the brows, the moustache: locks
    if mulher:
        L.risco([q(ab([(x * .070, .635), (x * .15, .672), (x * .235, .655), (x * .285, .615)], 6)) for x in (-1, 1)], [.016, .030, .026, .006], -.0012, .9,
                mix(pelo, TREVA, .35))
    else:
        for x in (-1, 1):
            d = .035 * zanga; u = ergue[int(x > 0)]
            L.mecha(q([(x * .038, .612 - d + u * .5), (x * .11, .668 - d * .4 + u), (x * .20, .682 + d * .3 + u * 1.1), (x * .315, .615 + d * .5 + u * .7)], .02),
                    [.05 * sobr, .085 * sobr, .075 * sobr, .045 * sobr, .008], pelo, 2, sobre=.008, alto=.045, roda=.35)
        if bigode:
            for x in (-1, 1):
                for i, (dy, wm) in enumerate(((-.035, .075), (0, .095))):
                    L.mecha(q([(x * .010, .285 + dy * .2), (x * .10 * bigode, .278 + dy), (x * .20 * bigode, .215 + dy), (x * .275 * bigode, .135 + dy * 1.2),
                            (x * .345 * bigode, .135 + dy), (x * .365 * bigode, .195 + dy * .6)], .05), [wm * .7, wm, wm * .95, wm * .7, wm * .45, wm * .08], pelo, 2,
                            sobre=.012, alto=.05)
    return q


def _boca(L, q, boca, mulher, pele, torto=0., labio=None):
    lab = labio or ('#b5503f' if mulher else '#a4513c')
    if torto: q0 = q; q = lambda P, prof=0.: q0(np.atleast_2d(np.asarray(P, float)) + np.stack([0 * np.atleast_2d(P)[:, 0], torto * np.clip(np.atleast_2d(P)[:, 0] / .1, -1.3, 1.3) * .5 + abs(torto) * .2], 1), prof)
    if boca == 'grita':
        B = q(cv([(-.125, .215), (-.07, .262), (0, .268), (.07, .262), (.125, .215), (.10, .115), (0, .075), (-.10, .115)], 6), .03)
        L.barro(B, -.07, .012)
        p = L.peca(B, '#3a100e', alto=.0, jeito='plano', sobre=-.05, roda=.2)
        with L.dentro(p):
            L.peca(q(cv([(-.07, .11), (0, .150), (.07, .11), (.05, .06), (-.05, .06)], 5), .03), '#b04a3c', alto=.03, sobre=.0)
            L.peca(q([(-.12, .27), (.12, .27), (.105, .222), (-.105, .222)], .03), OSSO, alto=.02, jeito='redondo', larg=.02, sobre=.01)
            L.risco([q([(x, .27), (x, .222)], .03) for x in (-.07, -.035, 0, .035, .07)], .007, .0006, .7)
        L.risco(np.vstack([B, B[:1]]), .026, .001, .6, '#7a2e22'); return
    if boca == 'ri':
        B = q(cv([(-.150, .272), (-.075, .240), (0, .232), (.075, .240), (.150, .272), (.105, .180), (.05, .142), (0, .134), (-.05, .142), (-.105, .180)], 6), .04)
        L.barro(B, -.03, .01)
        p = L.peca(B, '#4a1410', alto=.0, jeito='plano', sobre=-.02, roda=.2)
        with L.dentro(p):
            L.peca(q(cv([(-.145, .29), (0, .25), (.145, .29), (.10, .208), (0, .186), (-.10, .208)], 5), .04), OSSO, alto=.02, jeito='redondo', larg=.02, sobre=.01)
            L.risco([q([(x, .28), (x * .92, .18)], .04) for x in (-.085, -.05, -.017, .017, .05, .085)], .006, .0006, .6)
        L.fio(q(ab([(-.115, .172), (-.05, .128), (0, .120), (.05, .128), (.115, .172)], 6), .05), [.010, .034, .040, .034, .010], lab, alto=.03, sobre=.004, roda=.3)
        L.fio(q(ab([(-.165, .282), (-.075, .250), (0, .240), (.075, .250), (.165, .282)], 6), .05), [.010, .022, .026, .022, .010], mix(lab, TREVA, .1), alto=.025,
                sobre=.004, roda=.3)
        L.risco([q(ab([(x * .175, .325), (x * .200, .275), (x * .175, .215)], 6), .03) for x in (-1, 1)], [.004, .024, .004], .0016, .65, '#8a4a30')
        return
    if boca == 'sopra':
        B = q(bola(0, .215, .040, .034), .08)
        L.peca(q(bola(0, .215, .065, .055), .08), lab, alto=.04, sobre=.01)
        L.peca(B, '#3a100e', alto=0, jeito='plano', sobre=-.01)
        [L.barro(q(bola(x * .19, .25, .085, .08)), .07, .03) for x in (-1, 1)]
        return
    c = .035 if boca == 'sorri' else (.012 if mulher else -.006); w = .105 if boca == 'sorri' else (.075 if mulher else .09); y = .212
    up = q(cv(np.vstack([[(-w, y + c)], [(-w * .45, y + .030), (-w * .13, y + .034), (0, y + .024), (w * .13, y + .034), (w * .45, y + .030)], [(w, y + c)],
            [(w * .5, y + .002), (0, y - .004), (-w * .5, y + .002)]]), 5), .05)
    lo = q(cv([(-w * .82, y + c * .6), (0, y - .002), (w * .82, y + c * .6), (w * .45, y - .036), (0, y - .046), (-w * .45, y - .036)], 6), .05)
    L.peca(lo, lab, alto=.030, sobre=.006, roda=.25)
    L.peca(up, mix(lab, TREVA, .14), alto=.022, sobre=.006, roda=.25)
    L.risco(q(ab([(-w * 1.12, y + c * 1.25), (-w * .5, y + .004), (0, y - .002), (w * .5, y + .004), (w * 1.12, y + c * 1.25)], 6), .05), [.010, .016, .018, .016, .010],
            .0016, .85)
    if boca == 'sorri':
        L.risco([q(ab([(x * w * 1.18, y + c + .030), (x * w * 1.30, y + c + .002), (x * w * 1.20, y + c - .026)], 5), .04) for x in (-1, 1)], [.004, .014, .004], .0010,
                .5, '#8a4a30')
    L.risco(q(ab([(-.035, y - .082), (0, y - .088), (.035, y - .082)], 4), .05), [.004, .014, .004], .0008, .3, '#8a4a30')


def fitap(P, w): """A ribbon's outline as a path in the place's own measures."""; return _pontos(mo.fita(ab(P, 6), w))
def _pontos(path): return np.array([(p.x(), p.y()) for p in path.getPoints(path.countPoints())])


def barba_longa(L, q, cor, comp=.55, larg=.34, n=9, ondas=.05, ponta=0., z=None, sulcos=2, sob='#00', cor2=None, seed=3):
    """A beard of long locks: from the cheeks and the jaw, falling to a point `comp` under the chin; the outer ones first, the middle over them."""
    r = np.random.default_rng(seed); ordem = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    L.peca(q(cv(esp([(0, .17), (.20, .22), (.325, .44), (.35, .36), (.31, .16), (larg * .62, -.10), (larg * .30, -comp * .62), (0, -comp * .86)]), 6)),
            mix(cor, TREVA, .35), alto=.07, z=z, sobre=.0)
    for i in ordem:
        f = i / (n - 1) * 2 - 1
        a = abs(f)
        x0 = f * .315
        y0 = .205 + .24 * max(0, a - .45) / .55 - .05 * (a < .45)
        x1 = f * larg * .50 + ponta
        y1 = -comp * (1 - .52 * a ** 1.5)
        s = 1 if i % 2 else -1
        o = ondas * s
        P = [(x0, y0), (x0 * 1.04 + o * .3, y0 * .4 + y1 * .12), (x0 * .5 + x1 * .5 + o, y1 * .45), (x1 * .85 + x0 * .15 - o * .7, y1 * .78), (x1 + o * .6, y1)]
        w = .125 * (larg / .34) ** .5 * (9 / n) ** .6
        P = np.array(P)
        P[:2] = q(P[:2], .02)
        L.mecha(P, [w * .7, w, w * 1.02, w * .72, w * .06], cor if i % 2 else mix(cor, '#ffffff', .07), sulcos, sobre=.006, alto=.050, cor2=cor2)


def barba_curta(L, q, cor, comp=.10, n=17, seed=2):
    """A short beard: rows of small curved locks along the jaw."""
    r = np.random.default_rng(seed)
    L.peca(q(cv(esp([(0, .155), (.10, .165), (.20, .24), (.30, .43), (.352, .46), (.345, .30), (.27, .10), (.15, -comp * .7), (0, -comp)]), 6)), mix(cor, TREVA, .30),
            alto=.07)
    for fila in range(3):
        for i in range(n - fila * 2):
            f = i / (n - 1 - fila * 2) * 2 - 1
            a = pi * 1.5 + f * (1.62 - .10 * fila)
            R1, R2 = .345 - .062 * fila, .33 - .055 * fila
            x, y = cos(a) * R1 * .93, .30 + sin(a) * R2
            x, y = q([(x, y)])[0]
            d = a + .25 * np.sign(f + 1e-3) * (1 - abs(f))
            c = .13 - .010 * fila
            if y > .47: continue
            L.mecha([(x - cos(d) * c * .45, y - sin(d) * c * .45), (x, y), (x + cos(d + .25 * np.sign(f)) * c * .6, y + sin(d + .25 * np.sign(f)) * c * .6)],
                    [.045, .062, .008], mix(cor, '#ffffff', r.uniform(0, .10)), 1, sobre=.004, alto=.030, roda=.4)


def cabeleira(L, linhas, w, cor, sulcos=2, z=None, alto=.05, sobre=.004, vario=.10, seed=1, **k):
    """Many locks: each a line of points (or (line, width)); every one a breath lighter or darker than its neighbour."""
    r = np.random.default_rng(seed)
    for P in linhas:
        ww = w
        if isinstance(P, tuple): P, ww = P
        t = r.uniform(-vario, vario); L.mecha(P, ww, mix(cor, '#ffffff' if t > 0 else TREVA, abs(t)), sulcos, z=z, alto=alto, sobre=sobre, **k)


def tranca(L, P, w, cor, z=None, alto=None, sobre=.005, passo=.62, fita_=None, fim=1., cor2=None):
    """A braid along a line: plump strands that cross from side to side, bound at its end, a tuft after the knot. w: its width (a number or a spread)."""
    P = liso(P, .01)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    W = lambda u: np.interp(u / s[-1], np.linspace(0, 1, np.size(w)), np.atleast_1d(w))
    wm = np.max(w)
    alto = wm * .34 if alto is None else alto
    at = lambda u: np.array([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])])
    L.peca(mo.fita(P, [W(u) * .72 for u in s], (1, 1)), mix(cor, TREVA, .45), alto=alto * .5, jeito='redondo', larg=wm * .4, sobre=sobre, z=z)
    u = 0.; i = 0; elos = []
    while u < s[-1] - wm * .1: elos.append((u, i % 2)); u += W(u) * passo * .5; i += 1
    for u, l in elos:
        a, b = at(max(0, u - .01)), at(min(s[-1], u + .01))
        t = atan2(b[1] - a[1], b[0] - a[0])
        ww = W(u)
        s_ = 1 if l else -1
        c = at(u)
        D = lambda p: mo.poe(np.asarray(p, float) * [1, s_], c[0], c[1], t, ww)
        L.mecha(D(ab([(-.42, .46), (-.02, .50), (.30, .20), (.58, -.16)], 6)), [ww * .26, ww * .44, ww * .42, ww * .16], mix(cor, '#ffffff', .05 * l), 2,
                sobre=sobre * .5, alto=alto, curva_=False, roda=.5)
    e = at(s[-1])
    a = at(s[-1] - .02)
    t = atan2(e[1] - a[1], e[0] - a[0])
    ww = W(s[-1])
    if fim:
        [L.mecha(mo.poe([(0, 0), (.6, dy * .7), (1.1 * fim, dy)], e[0], e[1], t, ww), [ww * .3, ww * .45, ww * .06], cor, 1, sobre=sobre * .5, alto=alto * .7)
                for dy in (-.35, .35, 0)]
    if fita_: anel(L, e, t, ww * .95, ww * .42, fita_)


def anel(L, c, t, w, h, cor=OURO_, **k):
    """A ring or a band round something: c its middle, t the direction of what it holds, w across, h along."""
    B = mo.poe(np.vstack([ab([(-h / 2, -w / 2), (-h * .30, 0), (-h / 2, w / 2)], 6), ab([(h / 2, w / 2), (h * .70, 0), (h / 2, -w / 2)], 6)]), c[0], c[1], t)
    M_ = cor in (OURO_, PRATA) or cor.lower() == '#e0b45e'
    L.peca(B, cor, jeito='redondo', larg=h * .5, alto=h * .45, sobre=w * .05, metal=int(M_), asp=.32 if M_ else .5, escuro=.45, **k)
    L.risco([mo.poe(ab([(x * h, -w * .46), (x * h + h * .20, 0), (x * h, w * .46)], 5), c[0], c[1], t) for x in (-.18, .18)], h * .09, .0008, .6)


def perfil(L, pele=PELE['media'], pelo=PELO['ruivo'], olho='#5f8fae', mulher=False, boca='seria', bigode=1., nariz=1., sobr=1., idade=0., zanga=0., orelha=True, z=None,
        olhar=0., arregala=1., tinta=None, fechado=False):
    """A face from the side, looking to +x: its chin at y 0, its crown at y 1, the middle of the skull at x 0. boca: seria sorri grita sopra. → the piece."""
    PELES.append(pele)
    n = nariz * (.72 if mulher else 1.)
    esc = '#8a4a30'
    m = 1 if mulher else 0
    ab_ = dict(grita=.10, sopra=.02).get(boca, 0.)
    frente = ab([(.05, 1.0), (.20, .955), (.300, .84), (.335 - .01 * m, .72), (.352 - .03 * m, .645)], 6)
    nz = ab([(.335 - .018 * m, .585), (.385 - .01 * m, .50), (.440 + .05 * n, .418), (.452 + .05 * n, .372), (.420 + .02 * n, .340), (.372, .335)], 6)
    lab = ab([(.366, .318), (.392 + .012 * m, .292), (.384 + .008 * m, .270), (.352, .262)], 5)
    la2 = ab([(.350, .250 - ab_), (.384 + .008 * m, .232 - ab_), (.376, .205 - ab_), (.350, .188 - ab_)], 5)
    qx = ab([(.362 - .02 * m, .140 - ab_), (.350 - .02 * m, .060 - ab_ * .9), (.290, .010 - ab_ * .8), (.200, .000 - ab_ * .5), (.06, .070), (-.045, .200), (-.080, .34)],
            6)
    tras = ab([(-.20, .30), (-.33, .42), (-.390, .60), (-.350, .80), (-.22, .94), (-.05, 1.0)], 6)
    C = np.vstack([frente, nz, lab, la2, qx, tras])
    f = L.peca(C, pele, z=z, alto=.16, larg=.10, luz=.20, escuro=.42)
    with L.dentro(f):
        L.tinta(cv([(-.10, .2), (.10, .10), (.32, .02), (.36, -.12), (-.1, -.12)]), '#7c3f2a', .30, .04)
        L.barro(bola(.195, .375, .10, .085), .055, .045)
        L.tinta(bola(.215, .365, .085, .062), '#c4553a', .36, .035)
        L.barro(bola(.262, .545, .075, .055), -.055, .028, .18)
        if not mulher: L.barro(fitap([(.18, .655), (.27, .672), (.350, .635)], .07), .05, .022)
        L.tinta(bola(.47, .39, .05, .04), '#c4553a', .34, .022)
        if tinta: tinta(L)
        if boca == 'grita':
            L.tinta(cv([(.40, .262), (.27, .258), (.225, .225), (.27, .165), (.40, .150)], 5), '#3a100e', 1)
            L.peca(cv([(.385, .275), (.29, .262), (.295, .236), (.375, .240)], 4), OSSO, alto=.02, sobre=.0, jeito='redondo', larg=.02)
        a = (.050 if mulher else .046) * arregala
        O = cv([(.182, .530), (.225, .530 + a * .75), (.280, .533 + a), (.318, .533 + a * .55), (.324, .522), (.300, .520 - a * .65), (.245, .522 - a * .72)], 6)
        if fechado: L.barro(O, .05, .015); L.risco(ab([(.180, .535), (.235, .505), (.290, .500), (.328, .515)], 6), [.010, .028, .012], .002, .9)
        else:
            L.risco(np.vstack([O, O[:1]]), .032, .0012, .85); ob = L.peca(O, OSSO, alto=.028, larg=.03, jeito='redondo', sobre=.003, asp=.35, luz=.05, escuro=.35, grao=0)
            with L.dentro(ob):
                c = (.286 + olhar, .534)
                L.tinta(bola(*c, .034, .046), '#22313c', 1, grao=0)
                L.tinta(bola(*c, .028, .040), olho, 1, grao=0)
                L.tinta(bola(c[0] + .004, c[1], .015, .024), '#0d0a0a', 1, asp=.2)
                L.tinta(bola(c[0] - .010, c[1] + .018, .009), '#ffffff', 1)
            L.fio(ab([(.160, .522), (.222, .533 + a * .95), (.282, .536 + a * 1.25), (.334, .533 + a * .55)], 6), [.012, .034, .038, .014], mix(pele, '#8a4a30', .30),
                    alto=.022, sobre=.010, roda=.35)
            if mulher:
                L.risco(ab([(.130, .545), (.178, .530), (.222, .531 + a * .78), (.282, .534 + a), (.332, .533 + a * .5)], 6), [.008, .024, .022, .022, .010], .0008, .95)
        if idade:
            L.risco([ab([(.355, .345), (.315, .27), (.305, .19)], 5), ab([(.150, .535), (.105, .555)], 3), ab([(.150, .515), (.100, .505)], 3),
                    ab([(.20, .80), (.27, .78), (.32, .76)], 4), ab([(.18, .86), (.24, .845), (.295, .82)], 4)], [.005, .018, .005], .001, .5 * idade, esc)
        L.risco(ab([(.418 + .02 * n, .350), (.402, .372), (.378, .362)], 5), [.012, .022, .008], .0014, .85)
        L.risco(ab([(.395, .425), (.362, .395), (.358, .345)], 5), [.004, .013, .004], .0009, .5, esc)
        if boca in ('seria', 'sorri'):
            c = .035 if boca == 'sorri' else .0
            L.tinta(cv([(.40, .300), (.352, .285), (.295, .262 + c), (.345, .225), (.392, .205)], 5), '#b5503f' if mulher else '#a4513c', .75, .006)
            L.risco(ab([(.398, .258), (.34, .255 + c * .1), (.275, .258 + c)], 5), [.012, .018, .008], .0016, .9)
        if orelha:
            L.peca(cv([(-.055, .60), (.005, .615), (.030, .560), (.010, .470), (-.030, .395), (-.060, .405), (-.055, .48), (-.085, .545)], 6), pele, alto=.045,
                    sobre=.004, roda=.5)
            L.risco([ab([(-.050, .575), (-.005, .580), (.004, .53), (-.025, .465)], 5), ab([(-.03, .53), (-.035, .49)], 3)], [.006, .016, .006], .0012, .7, esc)
        if zanga: L.risco(ab([(.332, .60), (.310, .655), (.325, .71)], 5), [.005, .020, .005], .0012, .55, esc)
    if mulher: L.risco(ab([(.175, .628), (.235, .672), (.295, .668), (.335, .640)], 6), [.006, .028, .028, .012], -.0012, .9, mix(pelo, TREVA, .35))
    else:
        L.mecha([(.362, .620 - .03 * zanga), (.30, .678), (.22, .690), (.13, .630)], [.05 * sobr, .09 * sobr, .075 * sobr, .010], pelo, 2, sobre=.008, alto=.045,
                roda=.35)
        if bigode and boca != 'sopra':
            [L.mecha([(.415, .318 + d * .3), (.35, .305 + d), (.27, .245 + d), (.21 - .06 * (bigode - 1), .150 + d), (.14 - .10 * (bigode - 1), .135 + d),
                    (.115 - .10 * (bigode - 1), .19 + d)], [w * .7, w, w * .95, w * .7, w * .45, w * .08], pelo, 2, sobre=.010, alto=.05) for d,
                    w in ((-.035, .075), (0, .095))]
    return f


def barba_perfil(L, cor, comp=.5, para=.12, n=8, ondas=.05, sulcos=2):
    """The beard of a face seen from the side: from the ear along the jaw to the chin, falling forward to a point (para: how far forward it is blown)."""
    P0 = ab([(-.045, .47), (-.01, .30), (.09, .17), (.20, .165), (.29, .185), (.355, .185)], 4)
    L.peca(cv([(-.055, .50), (.02, .42), (.12, .245), (.24, .205), (.365, .200), (.385, .08), (.30 + para, -comp * .75), (.18 + para * .7, -comp * .72), (.02, -.10),
            (-.08, .22)], 6), mix(cor, TREVA, .38), alto=.07)
    for i in range(n):
        f = i / (n - 1)
        a = P0[int(f * (len(P0) - 1))]
        b = np.array([.13 + .24 * f + para, -comp * (.50 + .50 * sin(pi * (.18 + .62 * f)))])
        s = 1 if i % 2 else -1
        o = ondas * s
        w = .115 * (8 / n) ** .5
        L.mecha([a, a * .7 + b * .3 + (o - .05 * (1 - f), -.06), a * .3 + b * .7 + (-o, 0), b + (o * .4, 0)], [w * .7, w * 1.05, w, w * .65, w * .06], cor
                if i % 2 else mix(cor, '#ffffff', .07), sulcos, sobre=.006, alto=.050)


def nuca(L, cor, cor2=None):
    """The hair that covers the back of the neck of a side face (laid after `perfil`, or before a helm): locks from the ear to the nape."""
    cabeleira(L, [[(x, .66), (x - .045, .42), (x - .02 - .03 * (i % 2), .16), (x - .07, -.06 - .03 * (i % 3)), (x - .10, -.16 - .04 * (i % 2))]
            for i, x in enumerate((-.43, -.36, -.29, -.22, -.15))], [.10, .14, .14, .11, .02], cor, 3, alto=.06, seed=7, cor2=cor2)


# ------------------------------ hands, arms ------------------------------
def punho(L, pele=PELE['media'], braco=pi, dorso=False, polegar=1, z=None, k=1.):
    """A fist closed on a shaft that runs along this place's y through the origin (the shaft is laid before): one unit is the hand's breadth over the knuckles. The fingers come round
    from −x and end at +x; dorso: seen from behind (the back of the hand to us, the finger ends hidden). braco: where the wrist goes. polegar: +1 thumb above, −1 below."""
    c, n = cos(braco), sin(braco); L.fio([(c * .20, n * .20), (c * .75, n * .75), (c * 1.15, n * 1.15)], [.80, .62, .60], pele, z=z, alto=.24, escuro=.35)
    if dorso:
        L.peca(cv([(-.55, .30), (-.42, .50), (.10, .56), (.44, .50), (.50, 0), (.44, -.50), (.10, -.56), (-.42, -.48), (-.55, -.28), (-.62, 0)], 6), pele, alto=.30,
                sobre=.02)
        for i in range(4):
            y = .39 - i * .26
            L.peca(cv([(.10, y + .115), (.42, y + .125), (.56, y), (.42, y - .125), (.10, y - .115), (.02, y)], 6), pele, alto=.16, sobre=.03, roda=.35)
            L.risco(ab([(.20, y + .06), (.25, y), (.20, y - .06)], 4), [.01, .035, .01], .001, .4, '#8a4a30')
        L.risco([ab([(-.42, .32 - i * .22), (-.15, .30 - i * .20), (.02, .28 - i * .19)], 4) for i in range(4)], [.008, .025, .008], .0008, .28, '#8a4a30')
        L.fio(ab([(-.36, polegar * .34), (-.10, polegar * .62), (.26, polegar * .66)], 6), [.26, .25, .18], pele, alto=.16, sobre=.03)
        return
    L.peca(cv([(-.60, .40), (-.30, .55), (.22, .52), (.34, 0), (.22, -.52), (-.30, -.55), (-.60, -.38), (-.68, 0)], 6), pele, alto=.26, sobre=.0)
    for i in range(4):
        y = .385 - i * .258
        g = .05 * (1.5 - i)
        w = .262 - .022 * abs(i - 1.2)
        P = mo.poe(ab([(-.56, .0), (-.16, .035), (.22, .02), (.44, -.02)], 6), 0, y, g)
        L.fio(P, [w * .96, w * 1.05, w, w * .84], pele, alto=.15, sobre=.045, roda=.62, escuro=.40, luz=.2)
        q = mo.poe([(.34, .055), (.40, .0), (.36, -.060)], 0, y, g)
        L.tinta(cv(mo.poe([(.33, .06), (.46, .05), (.49, 0), (.45, -.06), (.33, -.065), (.36, 0)], 0, y, g), 4), '#f0cba6', .55, .012)
        L.risco(mo.poe(ab([(-.20, .09), (-.17, 0), (-.20, -.08)], 4), 0, y, g), [.01, .03, .01], .001, .4, '#8a4a30')
    s = polegar
    L.fio(ab([(-.50, s * .30), (-.30, s * .60), (.04, s * .60), (.30, s * .42)], 6), [.27, .28, .25, .20], pele, alto=.17, sobre=.06, roda=.62, escuro=.40, luz=.2)
    L.tinta(bola(.24, s * .47, .075, .055, -.5 * s), '#f0cba6', .6, .012)


def dorso(L, pele=PELE['media'], abre=.13, z=None, anel_=None):
    """A hand laid flat on something, its back to us: the wrist at −x, the fingers to +x and a little down; one unit is the palm's breadth."""
    L.fio(ab([(-1.25, .10), (-.60, .06), (-.10, .0)], 5), [.60, .60, .80], pele, z=z, alto=.24, escuro=.35, cai=.35)
    L.fio(ab([(-.25, .36), (.10, .60), (.46, .60)], 6), [.30, .27, .19], pele, alto=.15, sobre=.01, roda=.5, escuro=.4, cai=.3)
    for i in range(4):
        y = .36 - i * .24
        g = (1.2 - i) * abre
        c = (.86, 1.0, .94, .74)[i]
        L.fio(mo.poe(ab([(-.05, 0), (c * .5, .05), (c, -.08)], 6), .28, y, g), [.25, .25, .235, .18], pele, alto=.15, sobre=.005, roda=.6, escuro=.4, luz=.2, cai=.3)
        L.risco([mo.poe(ab([(c * .46 + d, .10), (c * .49 + d, .03), (c * .46 + d, -.05)], 4), .28, y, g) for d in (0, .06)], [.006, .02, .006], .0008, .4, '#8a4a30')
    p = L.peca(cv([(-.62, .30), (-.20, .50), (.24, .50), (.42, .30), (.42, -.30), (.20, -.50), (-.25, -.42), (-.62, -.26)], 6), pele, alto=.26, sobre=.0, roda=.0,
            escuro=.0)
    [L.barro(bola(.30, .36 - i * .24, .09, .09), .06, .04) for i in range(4)]
    L.dobra([ab([(-.30, .22 - i * .14), (.0, .28 - i * .18), (.22, .30 - i * .22)], 4) for i in range(4)], .06, .03, .16)
    if anel_: anel(L, (.60, .12), .1, .27, .13, anel_)


def mao(L, pele=PELE['media'], dedos=(.0, .0, .0, .0), abre=.16, polegar=.9, comp=.82, z=None, unhas=False):
    """An open hand, its fingers up (+y), the wrist at the origin, the thumb to the left; one unit is the palm's breadth. dedos: how much each finger is bent (0…1)."""
    L.fio([(0, -.55), (0, .10), (0, .35)], [.58, .62, .80], pele, z=z, alto=.22); base = []
    for i in range(4):
        x = -.36 + i * .25
        g = (1.4 - i) * abre
        c = comp * (1 - (.12, 0., .06, .24)[i]) * (1 - .55 * dedos[i])
        P = mo.poe(ab([(0, -.10), (0, c * .5), (0, c)], 6), x, .84 - .05 * abs(i - 1.2), g)
        base.append(P)
        L.fio(P, [.25, .24, .235, .19], pele, alto=.14, sobre=.0, z=None if z is None else z + .001, roda=.55, escuro=.4)
        L.risco([mo.poe(ab([(-.09, c * f), (0, c * f - .025), (.09, c * f)], 4), x, .84 - .05 * abs(i - 1.2), g) for f in (.38, .70)], [.008, .025, .008], .0008, .38,
                '#8a4a30')
    L.fio(ab(mo.poe([(0, 0), (-.02, .32), (.02, .62)], -.34, .30, polegar), 6), [.32, .29, .19], pele, alto=.16, sobre=.0, roda=.5, escuro=.4)
    L.peca(cv([(-.44, .16), (-.48, .60), (-.40, .90), (0, .96), (.38, .86), (.46, .55), (.40, .14), (0, .02)], 6), pele, alto=.20, sobre=.01, roda=.0, escuro=.0)
    L.risco([ab([(-.42, .60), (-.10, .66), (.30, .52)], 5), ab([(-.20, .84), (.10, .74), (.42, .72)], 5), ab([(-.30, .74), (-.12, .45), (-.14, .14)], 5)],
            [.010, .030, .008], .0012, .42, '#8a4a30')
    return base


def tubo(P, W):
    """A limb's outline: as wide at each step as told, round at every bend (no corner at an elbow), its end cut straight across."""
    P, W = np.asarray(P, float), np.asarray(W, float)
    q = skia.Path()
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    T = np.gradient(P, axis=0)
    T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1)
    for i in range(len(P)):
        if s[-1] - s[i] > W[i] * .5: q.addPath(mo.via(bola(*P[i], W[i] / 2, n=40), True))
        if i: q.addPath(mo.via([P[i - 1] - N[i - 1] * W[i - 1] / 2, P[i] - N[i] * W[i] / 2, P[i] + N[i] * W[i] / 2, P[i - 1] + N[i - 1] * W[i - 1] / 2], True))
    return q


def braco(L, om, co, pu, w=(.20, .16, .11), cor=VERM, z=None, manga=1., pele=PELE['media'], barra=OCRE, alto=.07, pulseira=None, dobras=1., cai=.0, funde=1., punho_=1.16):
    """An arm from the shoulder by the elbow to the wrist, one shape that tapers: it grows out of the body where the cloth is the same (funde), the elbow is round, folds
    fan from its crook and from the armpit, the cuff is as wide as the hand. manga: how far down the sleeve goes, 1 to the wrist."""
    om, co, pu = (np.asarray(q, float) for q in (om, co, pu))
    u1, u2 = om - co, pu - co
    l1, l2 = np.hypot(*u1), np.hypot(*u2)
    r = min(l1, l2) * .42
    A, B = co + u1 / l1 * r, co + u2 / l2 * r; m_ = (A + B) / 2; fora = co - m_                                 # (the bend: a round of its own, a little out at the bone)
    P = np.vstack([np.linspace(om, A, 14, endpoint=False), mo.bez(A, A + (co - A) * .72 + fora * .06, B + (co - B) * .72 + fora * .06, B, 26), np.linspace(B, pu, 15)[1:]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = 64
    q = np.linspace(0, s[-1], n)
    P = np.stack([np.interp(q, s, P[:, j]) for j in (0, 1)], 1)
    t = q / s[-1]
    ic = int(np.argmin(np.hypot(*(P - co).T))); tc = t[ic]; w0, w1, w2 = w[0], w[1], w[2] * punho_
    W = np.interp(t, [0, tc * .5, tc, tc + (1 - tc) * .30, tc + (1 - tc) * .72, 1], [w0, w0 * 1.02, w1 * 1.10, w1 * 1.06, (w1 + w2) * .47, w2]); W = nd.gaussian_filter1d(W, 2, mode='nearest')
    T = np.gradient(P, axis=0)
    T /= np.hypot(*T.T)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    F = L.F
    antes = (F.z.copy(), F.c.copy()) if funde else None
    if manga < 1:
        We = np.interp(t, [0, tc, tc + (1 - tc) * .25, 1], [w0 * .8, w1 * .80, w1 * .88, w[2] * 1.04])
        L.peca(tubo(P, We), pele, z=z, alto=alto, jeito='infla', cai=cai)
        lad0 = 1 if N[ic] @ (u1 / l1 + u2 / l2) > 0 else -1
        L.risco([ab([P[j] - N[j] * lad0 * We[j] * .5 * a, P[k] - N[k] * lad0 * We[k] * .18, P[l] - N[l] * lad0 * We[l] * .02], 5) for j, k, l, a in ((ic + 5, ic + 14, ic + 24, .55),)
                 if l < n], [w1 * .02, w1 * .09, w1 * .02], .0012, .30, '#8a4a30')
    i = max(4, int(n * manga))
    Wm = W[:i] * np.interp(np.arange(i), [i - 10, i - 1], [1, 1.10 if manga < 1 else 1])
    p = L.peca(tubo(P[:i], Wm), cor, z=z if manga >= 1 or z is None else z + .0015,
                                                                                                        alto=alto, jeito='infla', cai=cai)
    lado = 1 if N[ic] @ (u1 / l1 + u2 / l2) > 0 else -1; em = lambda j, v: P[min(max(j, 0), n - 1)] + N[min(max(j, 0), n - 1)] * lado * W[min(max(j, 0), n - 1)] * v
    if dobras and p.g is not None:
        with L.dentro(p):
            fo = w1 * .085 * dobras
            fecha = (u1 @ u2) / l1 / l2                                      # (a sharp bend leaves room for two folds, a wide one for four)
            for a, b, c, d, k in ((ic - 3, ic - 9, ic - 15, -.42, 1.), (ic + 4, ic + 11, ic + 18, -.36, .8), (ic, ic - 3, ic - 6, -.40, .9), (ic + 2, ic + 4, ic + 6, -.38, .9))[:2 if fecha > .25 else 4]:
                if c < i: L.dobra(ab([em(a, .46), em((a + b) // 2, .20), em(b, -.08), em(c, d)], 6), w1 * .24 * k, fo * k)
            L.dobra([ab([em(1, .50), em(5, .30), em(10, .02), em(13, -.22)], 6), ab([em(3, .52), em(8, .40), em(14, .22)], 6)], w0 * .17, fo * .8)
            if i > n * .85: L.dobra([ab([em(n - 16, -.48), em(n - 12, -.16), em(n - 9, .20)], 6), ab([em(n - 9, .50), em(n - 6, .10), em(n - 4, -.30)], 6)], w2 * .20, fo * .7)
    if funde and p.g is not None:                                                                          # (where the body wears the same cloth, no seam: the shoulder swells out of it)
        g = p.g
        c = lin(hexa(cor if isinstance(cor, str) else cor[0]))
        x = (np.arange(g[1].start, g[1].stop) + .5) / F.px
        y = (F.ny - np.arange(g[0].start, g[0].stop) - .5) / F.py
        a, d = L.pts([om, co]); v = (d - a) / np.hypot(*(d - a)); u = ((x[None] - a[0]) * v[0] + (y[:, None] - a[1]) * v[1]) / (w0 * L.e)
        c0 = antes[1][g]
        dif = np.linalg.norm(c0 / np.maximum(c0.sum(-1, keepdims=True), .02) - c / max(c.sum(), .02), axis=-1)
        dif = dif + .10 * np.abs(np.log((c0.sum(-1) + .02) / (c.sum() + .02)))
        igual = borra(np.clip(1.6 - dif / .11, 0, 1), .010 * F.px, False, False)
        k = np.clip(igual * 1.3 - .15, 0, 1) * (1 - suave(-.10, .95 * funde, u)); k = borra(k, .004 * F.px, False, False)
        F.z[g] += (antes[0][g] - F.z[g]) * k; F.c[g] += (c0 - F.c[g]) * k[..., None]
    j = min(i, n) - 1; g_ = atan2(T[j, 1], T[j, 0])
    if barra:                                                             # (the cuff: a woven band that goes round, its ends bent back a little)
        h = max(w[2] * .30, .012 / L.e)
        b = Wm[j] * .52
        V = np.linspace(-1, 1, 9)[:, None]
        c = P[j] - T[j] * h * .5 + N[j] * V * b - T[j] * (V ** 2) * h * .45
        faixa_(L, c, h, barra, 'pontos', VERM if barra != VERM else OURO_, sobre=.004)
    if pulseira: anel(L, P[int(n * .90)], g_, W[int(n * .9)] * .98, W[int(n * .9)] * .34, pulseira)
    return P


def antebraco(L, a, b, w=(.105, .085), cor=VERM, barra=OCRE, z=None, alto=.026, dobras=2, cor2=None):
    """The sleeve of a forearm that comes from a to the wrist b, laid over a hand already carved (`mao`): its cuff goes round."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.hypot(*(b - a))
    n = np.array([-u[1], u[0]])
    V = np.linspace(-1, 1, 9)[:, None]
    m = L.peca(tubo(np.linspace(a, b, 12), np.linspace(w[0], w[1], 12)), cor, z=z, alto=alto, cai=.3)
    with L.dentro(m): L.dobra([ab([b - u * (.036 + .034 * i) - n * w[1] * .55, b - u * (.022 + .034 * i), b - u * (.044 + .034 * i) + n * w[1] * .5], 6) for i in range(dobras)], .020, .012, .34)
    if barra: faixa_(L, b - u * .012 + n * V * w[1] * .53 - u * V ** 2 * .012, .026, barra, 'pontos', cor2 or VINHO)
    return m


# ------------------------------ marks ------------------------------
_oval = lambda x, y, a, b, n=18: [(x + a * cos(t), y + b * sin(t)) for t in np.linspace(0, 2 * pi, n)]
SIGNOS = (  # the marks of this people's staves: invented here, nobody's letters and no known stave — rings, coils, waves and dots, never a stem with arms (x, y in −.5…5)
    [mo.espiral(0, 0, .46, .06, pi * .75, -2.3, 44), _oval(-.40, -.38, .05, .05), _oval(.40, -.38, .05, .05)],
    [_oval(0, .20, .25, .25), _oval(0, .20, .07, .07), ab([(-.46, -.26), (-.23, -.14), (0, -.26), (.23, -.38), (.46, -.26)], 5), _oval(-.22, -.44, .045, .045), _oval(.24, -.14, .045, .045)],
    [ab([(-.36, .46), (-.10, .24), (-.04, 0), (-.10, -.24), (-.36, -.46)], 5), ab([(.36, .46), (.10, .24), (.04, 0), (.10, -.24), (.36, -.46)], 5),
     _oval(-.36, 0, .07, .07), _oval(.36, 0, .07, .07)],
    [[(q * cos(t), -.24 + q * sin(t)) for t in np.linspace(0, pi, 20)] for q in (.26, .48)] + [_oval(0, -.22, .07, .07), _oval(0, .42, .07, .07)],
    [[(.48 * cos(t), .27 * sin(2 * t)) for t in np.linspace(0, 2 * pi, 34)], _oval(0, .38, .07, .07), _oval(0, -.38, .07, .07)],
    [[(0, .48), (.38, 0), (0, -.48), (-.38, 0), (0, .48)], _oval(0, 0, .15, .15)],
    [_oval(0, -.18, .25, .25), ab([(-.40, .20), (-.20, .34), (0, .20), (.20, .06), (.40, .20)], 5), ab([(-.40, .42), (-.20, .56), (0, .42), (.20, .28), (.40, .42)], 5)])


def signo(L, i, w=.12, cor=VERM, fundo=.0024, k=.95, acesa=0):
    """One of the marks, cut round this place's origin, one unit high; acesa: it burns."""
    P = [np.array(p, float) for p in SIGNOS[i % len(SIGNOS)]]
    if not acesa: return L.risco(P, w, fundo, k, cor)
    L.tinta([mo.fita(p, w * 1.9) for p in P], '#c23a10', .85, w * .5)
    L.risco(P, w * 1.25, fundo * 1.6, 1, '#ff8a1c'); L.risco(P, w * .72, 0, 1, '#ffd24a'); L.risco(P, w * .34, 0, 1, '#fffbe0')


# ------------------------------ cloth, trimmings, mail, fur, shields ------------------------------
def faixa_(L, P, w, cor=OCRE, motivo='zigue', cor2=VERM, sobre=.004, passo=None, alto=None, **k):
    """A woven band along a line, w wide: zigue, losango, pontos, or nothing."""
    P = liso(P, .012) if len(P) > 2 else np.linspace(P[0], P[1], 12)
    wm = np.max(w)
    p = L.fio(P, w, cor, larg=wm * .18, alto=wm * .14 if alto is None else alto, sobre=sobre, pontas=(0, 0), **k)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    if not motivo: return p
    T = np.gradient(P, axis=0)
    T /= np.hypot(*T.T)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    at = lambda u, v: np.array([np.interp(u, s, P[:, 0]) + np.interp(u, s, N[:, 0]) * v, np.interp(u, s, P[:, 1]) + np.interp(u, s, N[:, 1]) * v])
    passo = passo or wm * .62
    n = max(2, int(round(s[-1] / passo)))
    u_ = np.linspace(0, s[-1], n + 1)
    with L.dentro(p):
        if motivo == 'zigue': L.risco([np.array([at(u, wm * .22 * (1 if i % 2 else -1)) for i, u in enumerate(u_)])], wm * .15, .0008, .95, cor2)
        elif motivo == 'losango':
            [L.tinta(np.array([at(u - passo * .42, 0), at(u, wm * .27), at(u + passo * .42, 0), at(u, -wm * .27)]), cor2, 1) for u in (u_[1:] + u_[:-1]) / 2]
            [L.tinta(bola(*at(u, 0), wm * .08, n=10), cor, 1) for u in (u_[1:] + u_[:-1]) / 2]
        elif motivo == 'pontos': [L.peca(bola(*at(u, 0), wm * .17, n=14), cor2, alto=wm * .10, jeito='redondo', larg=wm * .15, roda=.3) for u in (u_[1:] + u_[:-1]) / 2]
        L.risco([np.array([at(u, v) for u in np.linspace(0, s[-1], 40)]) for v in (-wm * .40, wm * .40)], wm * .06, .0008, .8)
    return p


def malha(L, a, passo=.05, cor='#8d9398', escuro='#3b3f45', cai=0., z=None, alto=.08, **k):
    """A coat of mail: rows of small rings, each row half a ring from the last."""
    p = L.peca(a, escuro, z=z, alto=alto, cai=cai, asp=.42, luz=.3, **k)
    if p.g is None: return p
    F = L.F
    g = p.g
    x = (np.arange(g[1].start, g[1].stop) + .5) / F.px
    y = (F.ny - np.arange(g[0].start, g[0].stop) - .5) / F.py
    X, Y = np.meshgrid(x, y)
    I = np.linalg.inv(L.M[:, :2])
    X, Y = X - L.M[0, 2], Y - L.M[1, 2]
    X, Y = (I[0, 0] * X + I[0, 1] * Y) / passo, (I[1, 0] * X + I[1, 1] * Y) / passo
    aa = 1.5 / (F.px * L.e * passo); alt = np.zeros_like(X); H = .72
    for d in (0, 1):                                                          # (each row half a ring from the last, its rings over the ones below)
        r_ = np.floor(Y / (2 * H) - d * .5 + .5)
        dy = (Y / (2 * H) - d * .5 - r_) * 2 * H
        u = X - .5 * d
        dx = u - np.round(u)
        r = np.hypot(dx, dy)
        q = np.clip((.145 - np.abs(r - .47)) / aa + .3, 0, 1) * (.70 + .30 * np.clip(-dy / .47, -1, 1) * (1 if d else -1)); alt = np.maximum(alt, q)
    q = np.clip(alt, 0, 1) * p.m; k = .55 + .45 * np.clip(borra(F.z[g] - borra(F.z[g], .03 * F.px, False, False), 2, False, False) / .003 + .5, 0, 1)
    F.c[g] += (lin(hexa(cor)) * k[..., None] - F.c[g]) * (q * .92)[..., None]
    F.z[g] += q * passo * L.e * .16
    F.r[g] = np.where(q > .5, .34, F.r[g])
    return p


def pelos(L, a, cor, passo=.07, comp=.12, dir_=-pi / 2, z=None, alto=.07, vario=.14, seed=1, cor2=None, w=.42, **k):
    """A pelt: rows of pointed tufts over an area, each row over the last (dir_: which way they lie, an angle or a function of (x, y)). The outline goes shaggy."""
    r = np.random.default_rng(seed)
    p = L.peca(a, mix(cor, TREVA, .35), z=z, alto=alto, **k)
    C = np.asarray(a, float)
    b0, b1 = C.min(0), C.max(0)
    via = mo.via(C, True)
    linhas = []
    for i in range(int((b1[1] - b0[1]) / (passo * .72)) + 2):
        for j in range(int((b1[0] - b0[0]) / passo) + 2):
            x, y = b0[0] + (j + .5 * (i % 2)) * passo + r.normal(0, passo * .12), b0[1] + i * passo * .72 + r.normal(0, passo * .10)
            if via.contains(float(x), float(y)): linhas.append((x, y))
    for x, y in linhas:
        d = (dir_(x, y) if callable(dir_) else dir_) + r.normal(0, .16)
        c = comp * r.uniform(.8, 1.2)
        t = r.uniform(-vario, vario)
        o = c * .16 * r.choice((-1, 1))
        P = [(x - cos(d) * c * .3, y - sin(d) * c * .3), (x + cos(d) * c * .2 - sin(d) * o, y + sin(d) * c * .2 + cos(d) * o), (x + cos(d) * c * .8, y + sin(d) * c * .8)]
        L.mecha(P, [c * w * .7, c * w, c * w * .05], mix(cor, (cor2 or '#ffffff') if t > 0 else TREVA, abs(t) * (2 if cor2 else 1)), 1, sobre=.002, alto=c * .16,
                roda=.40, luz=.10)
    return p


def escudo(L, r=1., cores=(VERM, CREME), tipo='giro', aro=FERRO, umbo=ACO, z=None, n=8, voltas=.16, gira=0., alto=.10, rebites=16, tabuas=6, cai=.0):
    """A round shield, its boards seen: giro (swirling rays), quartos, raios, cruz, aneis; its iron rim, its rivets, the boss."""
    d = L.peca(bola(0, 0, r, n=72), cores[1], z=z, alto=alto * r, larg=.5 * r, jeito='infla', cai=cai)
    with L.dentro(d):
        for i in range(n):
            a = gira + 2 * pi * i / n; b = a + pi / n
            if tipo == 'giro':
                t = np.linspace(0, 1, 16)
                A = np.stack([np.cos(a + t * voltas * 2 * pi) * t, np.sin(a + t * voltas * 2 * pi) * t], 1)
                B = np.stack([np.cos(b + t * voltas * 2 * pi) * t, np.sin(b + t * voltas * 2 * pi) * t], 1)
                L.tinta(np.vstack([A, B[::-1]]) * r, cores[0], 1)
                L.risco([A * r, B * r], .014 * r, .0009, .75)
            elif tipo in ('raios', 'quartos', 'cruz'):
                nn = n if tipo == 'raios' else 2
                [L.tinta(np.vstack([[(0, 0)], np.stack([np.cos(np.linspace(a_, a_ + pi / nn, 12)), np.sin(np.linspace(a_, a_ + pi / nn, 12))], 1)]) * r, cores[0], 1)
                        for a_ in [gira + 2 * pi * i / nn]] if i < nn else None
        if tipo == 'aneis':
            [L.tinta(bola(0, 0, r * q, n=48), cores[(j + 1) % len(cores)], 1) for j, q in enumerate((.86, .68, .50))]
            L.risco([np.vstack([bola(0, 0, r * q, n=48)] * 1 + [[(r * q, 0)]]) for q in (.86, .68, .50)], .014 * r, .0009, .75)
        L.risco([mo.poe([(-r, y), (r, y)], 0, 0, .06) for y in np.linspace(-r, r, tabuas + 1)[1:-1]], .010 * r, .0014, .55)
    t = np.linspace(0, 2 * pi, 73); L.fio(np.stack([np.cos(t), np.sin(t)], 1) * r * .955, .10 * r, aro, larg=.05 * r, alto=.045 * r, sobre=.01 * r, asp=.4, luz=.25)
    for i in range(rebites): a = 2 * pi * (i + .5) / rebites; L.peca(bola(cos(a) * r * .955, sin(a) * r * .955, .022 * r, n=10), umbo, alto=.02 * r, roda=.3, asp=.35)
    if umbo:
        L.peca(bola(0, 0, .30 * r, n=40), aro, alto=.02 * r, larg=.03 * r, jeito='redondo', sobre=.005, asp=.4)
        [L.peca(bola(cos(a) * r * .255, sin(a) * r * .255, .020 * r, n=10), umbo, alto=.02 * r, roda=.3) for a in np.arange(8) * pi / 4]
        L.peca(bola(0, 0, .205 * r, n=40), umbo, alto=.17 * r, sobre=.01, asp=.34, luz=.35)


def elmo(L, cor=ACO, faixa=FERRO, nasal=True, ouro=False, yaw=0., z=None, abas=True):
    """A helm over a front face of `rosto` (the same place): the bowl in four plates, the brow band, the nose guard."""
    fi = yaw * .20; q = lambda P: np.asarray(P, float) + [fi * .6, 0]; met = 1 if ouro else 0
    B = q(np.vstack([ab([(-.365, .665), (-.375, .82), (-.30, 1.00), (-.16, 1.13), (0, 1.22), (.16, 1.13), (.30, 1.00), (.375, .82), (.365, .665)], 6),
            ab([(.20, .715), (0, .735), (-.20, .715)], 6)]))
    p = L.peca(B, cor, z=z, alto=.22, larg=.08, asp=.36, luz=.32, sobre=.02)
    with L.dentro(p):
        L.risco([q(ab([(x * .34, .70), (x * .29, .95), (x * .06, 1.20)], 6)) for x in (-1, 1)], .010, .001, .5)
    f = OURO_ if ouro else faixa
    L.fio(q(ab([(fi, .70), (fi * .8, .95), (0, 1.235)], 6)), [.13, .11, .07], f, alto=.05, sobre=.02, metal=met, asp=.34)
    L.fio(q(ab([(-.375, .690), (-.20, .725), (0, .742), (.20, .725), (.375, .690)], 6)), .105, f, alto=.05, sobre=.02, metal=met, asp=.34)
    [L.peca(bola(*(q([(x, .728 - .28 * x * x)])[0]), .022, n=12), OSSO, alto=.02, roda=.3) for x in (-.30, -.18, .18, .30)]
    if nasal:
        L.peca(np.vstack([[(-.050 + fi, .75), (.050 + fi, .75)], [(.040 + fi * 1.6, .55), (.058 + fi * 1.9, .43), (fi * 2, .40), (-.058 + fi * 1.9, .43),
                (-.040 + fi * 1.6, .55)]]), f, alto=.05, sobre=.06, jeito='redondo', larg=.03, metal=met, asp=.34, contorno=(.014, .010))


def lamina(L, comp=1., w=.12, cor='#c3cacf', z=None, guarda=OURO_, punho_=COURO, ouro=True):
    """A sword along +y, its grip at the origin: the blade from .16 up, `comp` long; guard and pommel behind and before the hand (lay the fist after)."""
    a, b = .16, .16 + comp
    L.peca([(-w / 2, a), (-w * .46, b - w * 1.5), (0, b), (w * .46, b - w * 1.5), (w / 2, a)], cor, z=z, alto=w * .30, jeito='folha', larg=w * .5, asp=.28, luz=.25)
    L.risco([(0, a), (0, b - w * 2.2)], [w * .26, w * .24, w * .05], .0010, .35, '#59636b')
    L.fio([(0, -.16), (0, .14)], .075, punho_, alto=.04, z=z)
    L.risco([[(-.04, y), (.04, y + .02)] for y in np.linspace(-.12, .10, 7)], .008, .0008, .6)
    k = dict(metal=1, asp=.32) if ouro else {}
    L.peca(cv([(-.17, .165), (-.10, .195), (.10, .195), (.17, .165), (.16, .115), (.08, .125), (-.08, .125), (-.16, .115)], 5), guarda, alto=.05, sobre=.02, **k)
    L.peca(cv([(-.09, -.15), (.09, -.15), (.115, -.20), (.06, -.27), (0, -.285), (-.06, -.27), (-.115, -.20)], 5), guarda, alto=.06, sobre=.02, **k)


def fibula(L, r=1., cor=OURO_, pedra_=VERM, z=None):
    """A round brooch: a ring, a plait of dots, a stone."""
    L.ouro(bola(0, 0, r, n=40), cor, alto=.20 * r, jeito='redondo', larg=.25 * r, z=z, sobre=.05)
    L.risco([np.vstack([bola(0, 0, r * q, n=36), [(r * q, 0)]]) for q in (.78, .48)], .08 * r, .0010, .8)
    [L.peca(bola(cos(a) * r * .63, sin(a) * r * .63, .10 * r, n=10), cor, metal=1, asp=.3, alto=.10 * r, roda=.3) for a in np.arange(9) * 2 * pi / 9]
    L.peca(bola(0, 0, .34 * r, n=24), pedra_, alto=.25 * r, asp=.22, luz=.3)


# ------------------------------ beasts ------------------------------
def corvo(L, cor='#2f3340', brilho='#5f7391', bico='#17161a', olho='#e0b45e', abre=0., grita=0.):
    """A raven at rest, looking to +x, one unit tall, its feet at the origin: the heavy bill, the shaggy throat, the long folded wing, the wedge of its tail."""
    for x in (-.08, .04):
        L.fio(ab([(x, .24), (x + .01, .10), (x, .015)], 4), [.075, .040, .040], '#4a4038', alto=.03)
        [L.fio([(x, .02), (x + dx, .02 + dy)], [.034, .014], '#4a4038', alto=.02, sobre=.01) for dx, dy in ((.13, -.015), (.10, -.05), (-.08, -.02))]
    [L.mecha([(-.24, .34), (-.46, .17 + dy), (-.72, -.04 + dy * 1.4)], [.09, .10, .085, .05], mix(cor, TREVA, .3), 1, alto=.03) for dy in (.05, .02, -.02)]
    c = L.peca(cv([(-.32, .36), (-.24, .60), (-.06, .79), (.06, .93), (.18, 1.0), (.31, .965), (.375, .87), (.36, .76), (.33, .56), (.24, .34), (.06, .20), (-.16, .20),
            (-.32, .28)], 6), cor, alto=.16, luz=.35)
    with L.dentro(c):
        for i in range(5):
            for j in range(4):
                x, y = .30 - i * .035 - .03 * j, .70 - i * .095 - .012 * j
                L.risco(ab([(x + .05, y + .03), (x, y - .02), (x - .045, y - .06)], 4), [.006, .020, .004], .0010, .8, brilho)
    if grita:
        L.peca(cv([(.33, .90), (.46, .885), (.60, .80), (.46, .80), (.33, .82)], 5), '#7a2b26', alto=.02)
        L.peca(np.vstack([ab([(.335, .845), (.44, .795), (.555, .725)], 5), ab([(.50, .725), (.40, .755), (.33, .79)], 5)]), bico, alto=.05, larg=.03, jeito='redondo',
                luz=.3)
    L.peca(np.vstack([ab([(.325, .945), (.43, .955), (.55, .895), (.625, .775)], 6), ab([(.575, .825), (.46, .845), (.345, .835)], 5)]
            if grita else [ab([(.325, .945), (.43, .950), (.56, .880), (.625, .770)], 6), ab([(.56, .795), (.46, .800), (.345, .800)], 5)]), bico, alto=.09, larg=.04,
            jeito='redondo', luz=.35, asp=.4)
    if not grita: L.risco(ab([(.34, .868), (.45, .872), (.575, .815)], 5), .012, .0012, .8, '#6c7486')
    for i in range(6):
        t = i / 5
        L.mecha(mo.bez((.08 - .04 * t, .56 - .20 * t), (-.10, .46 - .17 * t), (-.30 + .02 * t, .30 - .10 * t), (-.60 + .20 * t, .02 + .08 * t), 14),
                [.09, .115, .105, .07, .02], mix(cor, brilho, .10 * (i % 2)), 1, sobre=.004, alto=.035, curva_=False)
    w = L.peca(cv([(.09, .66), (-.04, .70), (-.18, .60), (-.28, .44), (-.22, .33), (-.06, .34), (.08, .46), (.12, .58)], 6), mix(cor, brilho, .16), alto=.06, sobre=.012)
    with L.dentro(w):
        [L.risco(ab([(.10 - .075 * i, .70 - .065 * i - .10 * j), (.03 - .075 * i, .62 - .065 * i - .10 * j), (.06 - .075 * i, .55 - .065 * i - .10 * j)], 4),
                [.006, .020, .006], .001, .8, TREVA if (i + j) % 2 else brilho) for i in range(5) for j in range(3)]
    L.peca(bola(.255, .895, .038, n=16), olho, alto=.02, metal=1, asp=.3); L.tinta(bola(.262, .895, .019, n=12), '#0d0b0b', 1)


def lobo(L, cor='#7d828a', claro='#c3c0b6', boca=.0, olho=OURO_, lingua=True, pelo_=True, orelha=0., furia=0., juba=1., seed=4, colar=None, meio=None):
    """The head of a wolf in profile, looking to +x; its neck's middle at the origin, the nose at (1, .05). boca: how wide the jaws stand (0…1, radians)."""
    J = np.array([.30, -.085])
    gira = lambda P: mo.poe(np.asarray(P, float) - J, J[0], J[1], -boca * .8)
    cima = lambda P: mo.poe(np.asarray(P, float) - J, J[0], J[1], boca * .2)
    esc = mix(cor, TREVA, .45)
    if juba:
        r = np.random.default_rng(seed)
        for fila in range(4):
            for i in range(8):
                f = (i + .5 * (fila % 2)) / 7.5
                x, y = -.44 + fila * .125, .40 - f * .92
                g = pi + .30 * (f - .4) * 2.2 + r.normal(0, .10)
                c = .30 * juba * r.uniform(.85, 1.2)
                L.mecha([(x + .06, y), (x + cos(g) * c * .5, y + sin(g) * c * .5 - .015), (x + cos(g) * c, y + sin(g) * c + .02)], [.075, .115, .012],
                        mix(cor, claro if r.random() < .3 else TREVA, r.uniform(0, .28)), 2, alto=.045, sobre=.004)
    L.peca(cima([(-.10, .32), (-.02, .50), (.03, .62), (.10, .50), (.16, .33)]), esc, alto=.04)
    inf = gira(np.vstack([[(.02, -.05)], ab([(.30, -.10), (.55, -.135), (.80, -.125), (.90, -.105)], 5),
            ab([(.945, -.135), (.93, -.20), (.80, -.235), (.58, -.265), (.36, -.33), (.14, -.42), (-.08, -.46)], 5), [(-.16, -.2)]]))
    if boca:
        L.peca(np.vstack([cima([(.86, -.04), (.50, -.09)]), [J - [.03, 0]], gira([(.50, -.13), (.84, -.12)])]), '#5e1a18', alto=.0, jeito='plano')
        if lingua:
            L.mecha(gira([(.30, -.13), (.55, -.07 + .05 * boca), (.80, -.09 + .02 * boca), (.98, -.16), (1.02, -.24)]), [.08, .115, .12, .10, .05], '#b8453a', 1,
                    alto=.045)
        if meio: meio()                                                       # (what is laid between the jaws: the teeth and the lips come over it)
        L.peca([gira(cv([(x - .032, -.14), (x + .004, -.02 - .05 * (x > .75)), (x + .034, -.14)], 4)) for x in (.46, .54, .62, .70, .81)], OSSO, alto=.03, larg=.03,
                jeito='redondo')
    L.peca(inf, mix(cor, claro, .35), alto=.13, luz=.25)
    sup = cima(np.vstack([ab([(-.30, .36), (-.08, .385), (.10, .36), (.24, .285), (.36, .200), (.56, .165), (.78, .160), (.90, .150)], 5),
            ab([(.985, .125), (1.00, .06), (.965, .0), (.93, -.045), (.80, -.060), (.62, -.075), (.46, -.105), (.30, -.115)], 5),
            ab([(.16, -.16), (.0, -.28), (-.20, -.36), (-.34, -.30)], 5)]))
    if boca:
        L.peca([cima(cv([(x - .034, -.05), (x + .010, -.17 - .07 * (x > .78)), (x + .036, -.05)], 4)) for x in (.44, .53, .62, .71, .84)], OSSO, alto=.03, larg=.03,
                jeito='redondo')
    s = L.peca(sup, cor, alto=.17, luz=.28)
    M = L.em(*cima([(0, 0)])[0], 1., boca * .2)
    with L.dentro(s):
        M.tinta(cv([(.20, -.02), (.50, .03), (.80, .045), (.99, .0), (.90, -.10), (.4, -.16), (.05, -.30), (-.1, -.3), (.05, -.12)], 6), claro, .72, .035)
        M.barro(fitap([(.22, .27), (.40, .20), (.60, .14), (.88, .13)], .07), .05, .02)
        M.barro(bola(.385, .085, .085, .05), -.05, .025, .2)
        M.barro(bola(.17, .0, .15, .12), .06, .05)
        r = np.random.default_rng(seed + 1)
        for x, y, g in [(.30 - .10 * i + .03 * (j % 2), .22 - .105 * j - .05 * i, pi + .25 + .22 * j - .10 * i) for i in range(5) for j in range(5)]:
            if x < .24 or y < .0:
                c = .19
                M.mecha([(x + .03, y), (x + cos(g) * c * .5, y + sin(g) * c * .5 + .015), (x + cos(g) * c, y + sin(g) * c)], [.055, .085, .008],
                        mix(cor if y > -.02 else mix(cor, claro, .45), TREVA if r.random() < .5 else '#ffffff', r.uniform(0, .18)), 1, alto=.03, sobre=.003, roda=.4)
        if furia: M.risco([ab([(.60 + i * .075, .165), (.575 + i * .075, .10), (.60 + i * .075, .03)], 5) for i in range(4)], [.006, .022, .006], .0016, .7)
        M.risco(ab([(.44, -.02), (.62, .035), (.86, .03)], 5), [.006, .014, .004], .001, .4)
    M.peca(cv([(.90, .150), (.985, .145), (1.025, .085), (.995, .025), (.940, .035), (.915, .09)], 6), '#241d1e', alto=.07, asp=.3, luz=.35)
    M.risco(ab([(.985, .085), (.965, .065), (.975, .045)], 4), .016, .001, .9, '#000000')
    O = cv([(.285, .080), (.340, .150), (.415, .165), (.475, .105), (.42, .070), (.345, .058)], 6)
    M.risco(np.vstack([O, O[:1]]), .040, .0014, .9)
    o = M.peca(O, olho, alto=.03, metal=int(olho in (OURO_, PRATA)), asp=.3, sobre=.004)
    with M.dentro(o): M.tinta(bola(.392, .113, .033, .042), '#120d0c', 1); M.tinta(bola(.380, .130, .010), '#ffffff', 1)
    M.fio(ab([(.255, .100), (.33, .175 - .02 * furia), (.43, .180 - .02 * furia), (.52, .085)], 6), [.012, .045, .045, .012], esc, alto=.03, sobre=.008)
    e = M.em(.06, .30, 1., orelha)
    ok = e.peca(cv([(-.10, -.02), (-.085, .18), (-.02, .36), (.06, .22), (.10, .06), (.04, -.05)], 6), cor, alto=.07, sobre=.02)
    e.tinta(cv([(-.045, .04), (-.045, .17), (-.012, .28), (.03, .18), (.05, .07)], 5), '#4a3430', .8, .01)
    if colar: L.fio(ab([(-.20, .34), (-.13, 0), (-.17, -.36)], 6), .10, colar, metal=1, asp=.32, alto=.05, sobre=.03)
    return M


def bode(L, cor='#cfc6b2', chifre='#6b4d33', olho='#e0a92f', boca=.3, seed=2):
    """The head of a he-goat in profile, looking to +x: its neck's middle at the origin, its nose at (.95, −.12); the ridged horn sweeps up and back in a coil."""
    r = np.random.default_rng(seed); esc = mix(cor, TREVA, .35)
    for fila in range(4):
        for i in range(7):
            f = i / 6
            x, y = -.50 + fila * .13, .28 - f * .80
            g = pi + .5 + (f - .5) * 1.2
            c = .30 * r.uniform(.8, 1.2)
            L.mecha([(x + .08, y), (x + cos(g) * c * .5, y + sin(g) * c * .4 - .04), (x + cos(g) * c, y + sin(g) * c * .6 - .10)], [.08, .11, .012],
                    mix(cor, TREVA if r.random() < .5 else '#ffffff', r.uniform(0, .2)), 2, alto=.045, sobre=.004)
    for x, y, k, t in ((.16, .22, .74, .40), (.05, .22, .86, .0)):
        S = mo.poe(ab([(.06, 0), (.12, .26), (.08, .56), (-.10, .84), (-.38, 1.02), (-.72, 1.02)], 9), x, y, 0, k)
        w = [.21, .20, .175, .14, .09, .015]
        p = L.fio(S, w, mix(chifre, TREVA, t), alto=.085, sobre=.01, pontas=(0, 1), cai=.25)
        T = np.gradient(S, axis=0)
        T /= np.hypot(*T.T)[:, None]
        N = np.stack([-T[:, 1], T[:, 0]], 1)
        with L.dentro(p): L.risco([ab([S[i] + N[i] * .11, S[i] + T[i] * .03, S[i] - N[i] * .11], 4) for i in range(3, len(S) - 6, 3)], [.012, .028, .012], .0022, .75)
    L.mecha([(.44, -.34 - boca * .1), (.46, -.52), (.38, -.70), (.42, -.86)], [.14, .17, .12, .02], mix(cor, '#ffffff', .15), 4, alto=.06)
    if boca:
        L.tinta(cv([(.52, -.20), (.90, -.22), (.86, -.33), (.55, -.32)], 4), '#5e1f1a', 1)
        L.mecha([(.56, -.27), (.78, -.27), (.93, -.33)], [.07, .08, .03], '#b8453a', 1, alto=.03)
    L.peca(cv([(-.10, -.10), (.30, -.24), (.60, -.25 - boca * .16), (.82, -.265 - boca * .22), (.84, -.33 - boca * .25), (.68, -.39 - boca * .25),
            (.42, -.40 - boca * .12), (.12, -.42), (-.12, -.46), (-.25, -.2)], 6), esc, alto=.11)
    s = L.peca(cv([(-.28, .22), (-.10, .30), (.12, .29), (.34, .21), (.60, .07), (.84, -.02), (.95, -.08), (.955, -.17), (.88, -.235), (.66, -.225), (.42, -.24),
            (.20, -.29), (-.05, -.42), (-.30, -.36)], 6), cor, alto=.17, luz=.28)
    with L.dentro(s):
        L.barro(bola(.33, .06, .08, .05), -.05, .025, .2)
        L.tinta(cv([(.80, .05), (1.0, .0), (1.0, -.25), (.82, -.25)], 5), '#8a6a5a', .7, .03)
        L.tinta(fitap([(.10, .12), (.32, .02), (.60, -.08)], .10), esc, .5, .03)
        L.risco([ab([(.905, -.085), (.875, -.105), (.89, -.135)], 4), ab([(.94, -.20), (.80, -.20), (.70, -.17)], 4)], .018, .0016, .9)
        for i in range(12):
            x, y = -.18 + .07 * (i % 5), .14 - .11 * (i // 5) * 1.2 - .02 * (i % 5)
            L.mecha([(x + .06, y + .02), (x - .02, y), (x - .13, y - .04)], [.05, .075, .008], mix(cor, TREVA if i % 2 else '#ffffff', .12), 1, alto=.03, sobre=.003,
                    roda=.4)
    O = cv([(.25, .045), (.30, .105), (.365, .110), (.42, .055), (.36, .020), (.30, .015)], 6)
    L.risco(np.vstack([O, O[:1]]), .035, .0014, .9)
    o = L.peca(O, olho, alto=.03, asp=.3, sobre=.004)
    with L.dentro(o): L.tinta(cv([(.30, .078), (.385, .080), (.385, .050), (.30, .046)], 4), '#0f0c0b', 1)
    L.fio(ab([(.23, .06), (.30, .130), (.38, .125), (.445, .06)], 5), [.012, .04, .04, .012], esc, alto=.03, sobre=.006)
    L.peca(cv([(.02, .12), (-.12, .13), (-.36, .02), (-.44, -.10), (-.26, -.06), (-.04, .0), (.05, .05)], 6), esc, alto=.07, sobre=.03, cai=.3)
    L.risco(ab([(-.02, .07), (-.18, .05), (-.36, -.05)], 5), [.01, .035, .01], .0012, .6)


def bode_frente(L, cor='#cfc6b2', chifre='#6b4d33', olho='#e0a92f', seed=2):
    """The head of a he-goat from the front: its chin at the origin, its brow at (0, 1); the ridged horns sweep out in a lyre."""
    r = np.random.default_rng(seed); esc, cl = mix(cor, TREVA, .38), mix(cor, '#ffffff', .28)
    for i in range(14):
        x = (i / 13 - .5) * 1.15
        L.mecha([(x * .5, .62), (x * .85, .30), (x * 1.0, -.02), (x * .9, -.34 - .1 * (i % 2))], [.12, .17, .13, .02], mix(cor, TREVA, r.uniform(.15, .45)), 2, alto=.045)
    for x in (-1, 1):
        S = ab([(x * .09, .90), (x * .17, 1.17), (x * .33, 1.40), (x * .54, 1.44), (x * .66, 1.26), (x * .60, 1.08)], 8)
        p = L.fio(S, [.20, .195, .165, .125, .075, .012], chifre, alto=.09, sobre=.02, pontas=(0, 1), cai=.35)
        T = np.gradient(S, axis=0); T /= np.hypot(*T.T)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1)
        with L.dentro(p): L.risco([ab([S[i] + N[i] * .11, S[i] + T[i] * .03, S[i] - N[i] * .11], 4) for i in range(3, len(S) - 5, 3)], [.012, .028, .012], .0022, .75)
        L.peca(cv([(x * .17, .84), (x * .32, .88), (x * .50, .80), (x * .60, .66), (x * .44, .66), (x * .24, .70)], 6), esc, alto=.07, cai=.3)
        L.tinta(cv([(x * .26, .79), (x * .40, .79), (x * .52, .70), (x * .40, .70)], 5), '#b98a78', .7, .015)
    for x, c in ((-.05, .40), (.05, .42), (0, .54)): L.mecha([(x, .10), (x * 1.6, -.08), (x * .8, -.22), (x * 1.2, -c)], [.12, .15, .10, .02], cl, 3, alto=.06)
    f = L.peca(cv(esp([(0, 1.02), (.15, .99), (.235, .84), (.225, .66), (.165, .44), (.135, .26), (.125, .13), (.075, .025), (0, .0)]), 6), cor, alto=.19, larg=.09,
            luz=.30)
    with L.dentro(f):
        L.tinta(cv(esp([(0, .80), (.055, .74), (.06, .40), (.115, .24), (.13, .05), (0, -.05)]), 5), cl, .75, .025)
        L.tinta(bola(0, .155, .10, .075), '#8a5f55', .6, .03)
        L.barro(fitap([(0, .82), (0, .55), (0, .28)], .10), .05, .03)
        [L.barro(bola(x * .165, .665, .085, .07), -.045, .025, .2) for x in (-1, 1)]
        L.risco([ab([(x * .028, .150), (x * .062, .188), (x * .092, .178)], 5) for x in (-1, 1)], [.012, .030, .010], .0020, .9)
        L.risco([ab([(0, .150), (0, .098), (x * .055, .072), (x * .10, .098)], 5) for x in (-1, 1)], [.008, .018, .006], .0015, .85)
        L.risco([ab([(x * .19, .54), (x * .155, .42), (x * .13, .32)], 4) for x in (-1, 1)], [.006, .022, .006], .0011, .4)
    for x in (-1, 1):
        O = cv([(x * .095, .640), (x * .135, .705), (x * .200, .715), (x * .235, .670), (x * .195, .628), (x * .140, .618)], 6)
        L.risco(np.vstack([O, O[:1]]), .036, .0014, .9)
        o = L.peca(O, olho, alto=.045, asp=.22, sobre=.004, luz=.3)
        with L.dentro(o):
            L.tinta(cv([(x * .125, .682), (x * .205, .690), (x * .205, .660), (x * .125, .652)], 4), '#0f0c0b', 1)
            L.tinta(bola(x * .150, .692, .011, n=8), '#ffffff', 1)
        L.fio(ab([(x * .080, .650), (x * .130, .728), (x * .200, .738), (x * .250, .680)], 6), [.012, .040, .040, .012], esc, alto=.03, sobre=.006)
    [L.mecha([(x * .5, 1.08), (x * .8, .95), (x, .78 - .05 * (i % 2))], [.07, .10, .012], cl if i % 2 else cor, 2, alto=.05, sobre=.02) for i,
            x in enumerate((-.12, .12, -.05, .06, 0))]


def trancado(E, fios, alto=.008, sobe=.008, z=.004, secao=.6, contorno=.62, roda=.6, primeiro=1, asp=.52):
    """Ribbons woven over and under by themselves (entrelaco.Trama), laid on the board. fios: [(points, width, colour)] in the board's metres; a point list marked
    cru=True keeps its corners."""
    F = E.F; T = Trama(F)
    for i, f in enumerate(fios): T.fio('f%03d' % i, liso(E.pts(f[0]), .0025) if len(f) < 4 else _quinas(E.pts(f[0])), f[1], cru=True)
    T.tece(alto=alto, sobe=sobe, secao=secao, primeiro=primeiro)
    m = T.cheio if E.raiz.clip is None else T.cheio * (E.raiz.clip > .5)
    ro = np.clip(borra(m, .003 * F.px, False, False) * 2.1, 0, 1) * (1 - m)
    F.c *= (1 - ro * roda)[..., None]
    d = m > .5
    F.z = np.where(d, z + T.z, F.z)
    for i, f in enumerate(fios):
        q = (T.dono == i) & d
        me = f[2] in (OURO_, PRATA)
        c = lin(hexa(f[2])) * (1 + F.nu * .14 - (0 if me else .18) * F.grao[0])[..., None]
        F.c = np.where(q[..., None], c * (.78 + .34 * np.sqrt(np.maximum(1 - T.t ** 2, 0)))[..., None], F.c)
        F.m = np.where(q, float(me), F.m)
        F.r = np.where(q, .32 if me else asp, F.r)
    if contorno: q = T.sulco(contorno, .0022) * (T.larg() > .006) * m; F.z -= q * .0012; F.c += (lin(hexa(TREVA)) - F.c) * (q * .6)[..., None]
    F.c *= (1 - T.junta(.004) * .65 * d)[..., None]; F.c *= (1 - np.clip(np.abs(T.t) - .84, 0, 1) * 2.6 * m)[..., None]; return T


def _quinas(P, passo=.0025):
    """A line of straight stretches, its samples close together, its corners kept."""
    P = np.asarray(P, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    q = np.unique(np.r_[np.linspace(0, s[-1], int(s[-1] / passo) + 2), s])
    return np.stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])], 1)


def nuvem(E, x, y, r, cor='#5b6478', vira=False, voltas=1.35, a0=0., z=None, alto=.010, sobre=.002, cor2=None, k=1.):
    """A curl of cloud, as the carvers cut them: a round lobe and its spiral, a tail that runs off."""
    s = -1 if vira else 1
    p = E.peca(np.vstack([ab([(x - s * r * 2.6 * k, y - r * .92), (x - s * r * 1.5, y - r * .55), (x - s * r * .95, y + r * .25), (x - s * r * .30, y + r * .97),
            (x + s * r * .60, y + r * .80), (x + s * r * 1.0, y), (x + s * r * .62, y - r * .78), (x - s * r * .1, y - r * 1.0)], 8)]), cor
            if cor2 is None else (cor2, cor, (x, y - r), (x, y + r)), z=z, alto=alto / E.e, larg=r * .8, sobre=sobre / E.e, luz=.2)
    e = mo.espiral(x, y, r * .78, r * .13, pi * (.5 + .55 * s) + a0, -voltas * s, 40); E.risco(e, [r * .05, r * .13, r * .14, r * .10], .0018, .7); return p


def chama(E, x, y, h, w, cores=('#e8622a', '#f5a63a', '#ffe08a'), dobra_=1., seed=1, z=None, alto=.010, g=0.):
    """A tongue of flame as a ribbon that swings and curls at its tip, three colours one within the other."""
    L = E.em(x, y, h, g); S = np.array([(0, -.05), (.10 * dobra_, .22), (-.11 * dobra_, .50), (.08 * dobra_, .78), (-.02 * dobra_, .95), (-.12 * dobra_, .93)]); k = w / h
    for j, (c, f, y1) in enumerate(zip(cores, (1., .58, .26), (1., .74, .48))):
        P = ab(S * [1, y1] + [.02 * j * dobra_, 0], 8)
        L.fio(P, np.multiply([.72, 1.0, .82, .50, .20, .02], k * f), c, z=z if j == 0 else None, alto=alto / h * (1 if j == 0 else .5), sobre=0 if j == 0 else .004,
                roda=.5 if j == 0 else .15, escuro=.30 if j == 0 else .1, luz=.2)
    return L


def raio(E, P, w=.018, cor='#fff0b0', halo='#f0b83a', z=.016, largo=.055, alto=.007):
    """A bolt: a line of corners, its glow painted first under it; it thins to its end."""
    Q = _quinas(P)
    E.tinta(mo.fita(Q, largo), halo, .60, .016)
    E.tinta(mo.fita(Q, largo * .45), '#fbe6a0', .55, .008)
    E.peca(mo.fita(Q, [w * .8, w * 1.1, w, w * .7, w * .1]), cor, z=z, alto=alto, jeito='redondo', larg=w * .5, roda=.5, escuro=.45, luz=.1)
    E.risco(Q[3:-6], [w * .06, w * .16, w * .04], .0009, .5, '#b5701c')


def chifre(L, P, w=(.02, .16), cor='#e3d3ac', ponta=OURO_, boca=OURO_, faixas=(.55,), z=None, alto=.06, cheio=None):
    """A drinking or a blowing horn along a line from its tip to its mouth: rings of gold at both ends and between."""
    S = ab(P, 12)
    W = np.linspace(w[0], w[1], len(S)) ** 1.0
    p = L.fio(S, W, cor, z=z, alto=alto, larg=w[1] * .5, pontas=(1, 0), cai=.3)
    T = np.gradient(S, axis=0)
    T /= np.hypot(*T.T)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    with L.dentro(p):
        L.risco([S[4:-4] + N[4:-4] * (W[4:-4] * f)[:, None] for f in (-.26, .0, .24)], [w[1] * .02, w[1] * .05, w[1] * .02], .0008, .35, '#6b4a2a')
        L.tinta(mo.fita(S[:len(S) // 3], W[:len(S) // 3] * 1.3), '#4a3528', .6, w[1] * .3)
    n = len(S) - 1
    for f in faixas: i = int(n * f); anel(L, S[i], atan2(T[i, 1], T[i, 0]), W[i] * 1.06, W[i] * .42, ponta)
    t = atan2(T[-1, 1], T[-1, 0])
    anel(L, S[-1] - T[-1] * w[1] * .22, t, w[1] * 1.10, w[1] * .46, boca)
    B = mo.poe(bola(0, 0, w[1] * .20, w[1] * .60, n=30), S[-1][0], S[-1][1], t)
    L.peca(B, boca, metal=1, asp=.3, alto=w[1] * .10, jeito='redondo', larg=w[1] * .08, sobre=.01)
    L.peca(mo.poe(bola(0, 0, w[1] * .13, w[1] * .48, n=30), S[-1][0], S[-1][1], t), cheio or '#2a1712', alto=0, jeito='plano', roda=0)
    i = max(2, int(n * .05)); anel(L, S[i], atan2(T[i, 1], T[i, 0]), W[i] * 1.5, W[i] * 1.2, ponta); return S, T


def martelo(L, z=None):
    """The short-handled hammer along +y, its grip at the origin, its head across at y = 1: iron, let with silver, bound in gold."""
    L.fio([(0, -.30), (0, .80)], .115, '#5a3520', z=z, alto=.05)
    L.risco([[(-.055, y), (.055, y + .05)] for y in np.linspace(-.20, .52, 10)], .014, .0012, .75)
    anel(L, (0, .66), pi / 2, .17, .11)
    anel(L, (0, -.29), pi / 2, .15, .10)
    L.peca(bola(0, -.40, .075, n=24), OURO_, metal=1, asp=.3, alto=.05)
    H = np.vstack([ab([(-.56, .74), (-.60, 1.0), (-.56, 1.26)], 6), ab([(-.42, 1.20), (-.22, 1.20)], 3), [(0, 1.42)], ab([(.22, 1.20), (.42, 1.20)], 3),
            ab([(.56, 1.26), (.60, 1.0), (.56, .74)], 6), ab([(.40, .80), (0, .74), (-.40, .80)], 6)])
    p = L.peca(H, '#77808a', z=z, alto=.17, larg=.07, luz=.35, asp=.34, contorno=(.045, .016))
    with L.dentro(p):
        for x in (-1, 1):
            L.fio([(x * .455, .72), (x * .455, 1.26)], .075, OURO_, metal=1, asp=.3, alto=.03, sobre=.01)
            L.peca(bola(x * .53, 1.0, .030, n=14), '#b8321f', alto=.03, asp=.2)
        t = np.linspace(0, 2 * pi, 90)
        [L.fio(np.stack([.26 * np.sin(t * f + a) , 1.0 + .13 * np.sin(t * 2 * f + b)], 1), .030, PRATA, metal=1, asp=.28, alto=.016, sobre=.008, roda=.6) for f, a,
                b in ((1, 0, 0), (1, pi / 2, pi / 2))]
        L.peca(bola(0, 1.0, .05, n=18), OURO_, metal=1, asp=.28, alto=.03, sobre=.01)


def pluma(L, b, a, comp, w, cor=CREME, barras='#7a4f2e', ponta='#4a2f1f', n=4, z=None, sobre=.004, curva_=.12, alto=None):
    """One falcon's feather from its root b, going the way a: bars across it, a dark tip, its shaft."""
    P = mo.poe(ab([(0, 0), (.35, .02 + curva_ * .3), (.72, curva_ * .2), (1, -curva_)], 7), b[0], b[1], a, comp)
    W = [w * .5, w * .95, w, w * .95, w * .62, w * .10]
    p = L.peca(mo.fita(P, W, (1, 0)), cor, z=z, alto=w * .28 if alto is None else alto, larg=w * .5, jeito='redondo', sobre=sobre, roda=.6)
    m = len(P)
    with L.dentro(p):
        for i in range(n):
            j = int(m * (.30 + .50 * i / n))
            D = P[min(j + 2, m - 1)] - P[j]
            D = D / np.hypot(*D)
            N = np.array([-D[1], D[0]]) * w * .6
            L.tinta(mo.fita(ab([P[j] + N - D * w * .22, P[j], P[j] - N - D * w * .22], 4), w * .24), barras, .85)
        if ponta: L.tinta(mo.fita(P[int(m * .86):], w * 1.2), ponta, .85, w * .08)
    L.risco(P[1:int(m * .92)], [w * .10, w * .05], .0010, .6, '#4a2f1f')


def gato(L, cor='#7e8c9c', claro='#dfe3e0', olho='#d8b23c', listra='#3f4a59', olhar=0., seed=3, boca=0., zanga=1.):
    """The head of a great cat from the front, one unit broad, its chin at (0, −.42): tufted ears, stripes, slit eyes under a heavy brow, a deep ruff."""
    r = np.random.default_rng(seed)
    for f_ in range(2):
        for i in range(17):
            a = pi * 1.5 + (i - 8) / 8 * (2.15 - .25 * f_); k = 1 + .10 * r.normal(); R = .40 - .06 * f_
            L.mecha([(cos(a) * R * 1.05, sin(a) * R + .02), (cos(a) * R * 1.45, sin(a) * R * 1.35 - .02), (cos(a + .10) * R * 1.75 * k, sin(a + .06) * R * 1.75 * k - .06)], [.11, .16, .012],
                    mix(claro if f_ else mix(cor, claro, .45), cor, .25 * (i % 2)), 2, alto=.05)
    for x in (-1, 1):
        L.peca(cv([(x * .16, .34), (x * .30, .56), (x * .43, .74), (x * .47, .50), (x * .46, .20)], 6), cor, alto=.08, cai=.2)
        L.tinta(cv([(x * .25, .36), (x * .34, .52), (x * .415, .62), (x * .425, .46), (x * .41, .28)], 5), '#c48a78', .8, .015)
        [L.mecha([(x * (.27 + .05 * i), .28), (x * (.31 + .04 * i), .42), (x * (.35 + .03 * i), .56)], [.05, .06, .01], claro, 1, alto=.02) for i in range(3)]
        L.mecha([(x * .43, .68), (x * .46, .78), (x * .455, .87)], [.05, .05, .005], listra, 1, alto=.02)
        for i in range(6):
            g = -.15 - .27 * i
            L.mecha([(x * .40, .14 - .085 * i), (x * (.50 - .012 * i * i * .5), .08 - .10 * i), (x * (.61 - .03 * i), -.02 - .105 * i)], [.10, .13, .01],
                    mix(cor, claro, .1 * i), 2, alto=.04)
    f = L.peca(cv(esp([(0, .46), (.20, .43), (.38, .30), (.465, .08), (.44, -.14), (.31, -.32), (.13, -.41), (0, -.42)]), 6), cor, alto=.22, larg=.10, luz=.28)
    with L.dentro(f):
        L.tinta(cv(esp([(0, -.02), (.14, -.04), (.26, -.14), (.22, -.32), (0, -.5)]), 6), claro, .92, .03)
        for x in (-1, 1):
            L.barro(bola(x * .205, .075, .13, .10), -.05, .03, .15); L.tinta(bola(x * .20, .20, .11, .05), claro, .6, .02)
            L.risco([ab(np.array(P) * [x, 1], 5) for P in ([(.045, .44), (.055, .34), (.035, .25)], [(.13, .43), (.135, .34), (.10, .26)],
                    [(.22, .39), (.22, .32), (.19, .27)], [(.46, .10), (.38, .07), (.33, .02)], [(.45, -.02), (.37, -.04), (.31, -.07)],
                    [(.42, -.14), (.35, -.14), (.29, -.16)])], [.012, .040, .010], .0010, .9, listra)
            o_ = lambda P: np.asarray(P, float) * [x, 1]
            O = cv(o_([(.085, .020), (.135, .100), (.215, .128), (.300, .108), (.345, .075), (.265, .030), (.165, .000)]), 6)
            L.risco(np.vstack([O, O[:1]]), .045, .0014, .95)
            o = L.peca(O, olho, alto=.05, asp=.22, sobre=.006, luz=.3)
            with L.dentro(o):
                L.tinta(bola(x * .212 + olhar, .070, .020, .070), '#100c0c', 1); L.tinta(bola(x * .212 + olhar - .034, .098, .015), '#ffffff', 1)
                L.tinta(mo.fita(ab(o_([(.08, .045), (.14, .125), (.22, .150), (.31, .125), (.36, .080)]), 6), .050), TREVA, .55, .012)
            L.fio(ab(o_([(.055, .030 + .02 * (1 - zanga)), (.125, .125), (.215, .165), (.31, .142), (.385, .085)]), 6), [.015, .060, .070, .055, .01], mix(cor, claro, .25), alto=.05, sobre=.012)
        L.barro(cv([(-.07, .20), (.07, .20), (.09, -.06), (-.09, -.06)]), .07, .035)
    for x in (-1, 1):
        m = L.peca(cv([(x * .0, -.09), (x * .10, -.09), (x * .20, -.15), (x * .19, -.25), (x * .09, -.29), (x * .0, -.25)], 6), claro, alto=.10, sobre=.0, roda=.35)
        [L.tinta(bola(x * (.085 + .045 * i), -.17 - .03 * (i % 2), .010, n=8), listra, .9) for i in range(3)]
        [L.fio(ab([(x * .12, -.17 - .03 * i), (x * .34, -.15 - .055 * i), (x * .58, -.17 - .10 * i)], 5), [.014, .012, .004], '#f7f2e4', alto=.012, sobre=.012, roda=.5)
                for i in range(3)]
    L.peca(cv([(-.075, -.045), (0, -.035), (.075, -.045), (.045, -.10), (0, -.125), (-.045, -.10)], 5), '#b5625a', alto=.06, sobre=.02, asp=.35)
    L.risco([ab([(0, -.12), (0, -.19), (-.08, -.245), (-.155, -.225)], 5), ab([(0, -.12), (0, -.19), (.08, -.245), (.155, -.225)], 5)], [.012, .022, .008], .0014, .85)


def flor_(E, x, y, r, cor='#e9d9b4', miolo=OCRE, n=5, g=0.):
    """A small flower of the fields, carved."""
    for i in range(n):
        a = g + 2 * pi * i / n
        E.peca(mo.poe(cv([(0, 0), (.45, .30), (.95, .22), (1.0, -.05), (.80, -.28), (.35, -.22)], 4), x, y, a, r), cor, alto=.12 * r / E.e, larg=r * .4, jeito='redondo',
                sobre=.001, roda=.5)
    E.peca(bola(x, y, r * .28, n=12), miolo, alto=.12 * r, sobre=.002)


def felino(E, corpo, patas, cor, claro, listra, z=.02, rabo=None, anca=None):
    """The striding body of a cat, under its head: outline, legs (hip … paw), the brush of its tail, the northern spiral on its hip."""
    if rabo is not None:
        R_ = ab(rabo, 8); T = np.gradient(R_, axis=0); T /= np.hypot(*T.T)[:, None]
        for i in range(2, len(R_) - 1, 2):
            t = i / len(R_); c_ = .030 + .030 * sin(t * pi)
            for s_ in (-1, 1):
                a = atan2(*T[i][::-1]) + s_ * .45
                E.mecha([R_[i], R_[i] + np.array([cos(a), sin(a)]) * c_ * .7, R_[i] + np.array([cos(a - s_ * .3), sin(a - s_ * .3)]) * c_ * 1.4],
                                                                    [.018, .026, .002], mix(cor, claro if i % 4 else listra, .35), 1, z=z, alto=.010)
    for j, (P, w0, w1, frente) in enumerate(patas):
        c_ = cor if frente else mix(cor, listra, .55)
        S = ab(P, 8)
        E.peca(tubo(S, np.linspace(w0, w1, len(S))), c_, z=z + .006 * frente, alto=.022, cai=.35)
        x, y = S[-1]
        E.peca(cv([(x - w1 * .7, y + .008), (x, y + w1 * .55), (x + w1 * 1.0, y + .006), (x + w1 * 1.1, y - w1 * .45), (x - w1 * .6, y - w1 * .50)], 5), mix(c_, claro, .5), z=z + .008 * frente,
               alto=.018, larg=.02, jeito='redondo', cai=.4)
        E.risco([[(x + w1 * (.25 + .32 * i), y - w1 * .42), (x + w1 * (.22 + .30 * i), y - .002)] for i in range(3)], .0032, .0012, .8)
        if frente == 0 and j == 0: pass
    b = E.peca(cv(corpo, 8), (mix(cor, claro, .18), cor, (0, .22), (0, .10)), z=z + .004, alto=.030, larg=.06, cai=.4)
    if anca is not None:
        with E.dentro(b):
            (x, y), k = anca; E.risco(mo.espiral(x, y, k, k * .12, .3, 1.8), [.002, .010, .007], .0028, .85, listra)
            xs = np.linspace(x + k * 1.35, np.max(np.array(corpo)[:, 0]) - .05, 6); y1 = np.max(np.array(corpo)[:, 1])
            E.risco([ab([(a, y1 + .01), (a + .010, y1 - .035), (a - .004, y1 - .075)], 5) for a in xs], [.004, .012, .002], .0014, .75, listra)
    return b


def cavalo(L, cor='#e9e6dc', sombra='#8fa3ad', crina=None, olho='#2a1d18', boca=.0, redea='#7a2f22', orelha=0.):
    """The head of a horse in profile, looking to +x: its poll at the origin, its muzzle at (1, −.30). The neck and the mane are laid apart."""
    esc = mix(cor, sombra, .8)
    L.peca(cv([(-.10, -.02), (-.13, .18), (-.05, .36), (.04, .20), (.05, .0)], 5), esc, alto=.05)
    f = L.peca(cv([(-.06, .0), (.10, .045), (.28, .020), (.46, -.035), (.66, -.085), (.86, -.115), (.985, -.180), (1.03, -.290), (1.0, -.375), (.93, -.400), (.90, -.445),
            (.82, -.455), (.74, -.405), (.62, -.395), (.46, -.440), (.30, -.520), (.12, -.530), (-.04, -.440), (-.13, -.26), (-.13, -.10)], 6), cor, alto=.17, luz=.26)
    with L.dentro(f):
        L.tinta(cv([(.84, -.05), (1.1, -.10), (1.1, -.5), (.78, -.5), (.80, -.28)], 5), '#8a7a7c', .62, .035)
        L.barro(cv([(-.02, -.12), (.18, -.10), (.36, -.26), (.30, -.46), (.10, -.48), (-.06, -.34)], 5), .055, .04)
        L.barro(fitap([(.34, -.05), (.56, -.13), (.82, -.19)], .07), .04, .02)
        L.risco([ab([(.36, -.24), (.55, -.27), (.72, -.27)], 5), ab([(.40, -.36), (.56, -.33), (.70, -.33)], 5)], [.008, .030, .006], .0012, .35, sombra)
        L.tinta(cv([(-.1, -.3), (.1, -.42), (.4, -.36), (.7, -.33), (.7, -.5), (.1, -.7), (-.2, -.5)], 5), sombra, .40, .04)
        L.risco(ab([(1.0, -.355), (.90, -.360), (.80, -.335), (.75, -.310)], 5), [.012, .024, .010], .0018, .85)
        L.risco(ab([(.965, -.215), (.915, -.225), (.895, -.262), (.925, -.285)], 5), [.012, .040, .014], .0022, .9)
        L.barro(bola(.31, -.13, .085, .06), -.05, .025, .2)
    O = cv([(.225, -.135), (.275, -.085), (.340, -.085), (.395, -.140), (.335, -.170), (.275, -.168)], 6)
    L.risco(np.vstack([O, O[:1]]), .032, .0014, .9); o = L.peca(O, olho, alto=.045, asp=.16, sobre=.004, luz=.3)
    with L.dentro(o): L.tinta(bola(.315, -.125, .034, .034), '#0c0908', 1); L.tinta(bola(.298, -.106, .013), '#ffffff', 1)
    L.fio(ab([(.205, -.125), (.270, -.062), (.345, -.062), (.415, -.135)], 6), [.012, .036, .036, .012], esc, alto=.03, sobre=.006)
    L.peca(cv([(-.02, -.02), (-.07, .20), (.01, .40), (.10, .24), (.12, .02), (.05, -.05)], 6), cor, alto=.07, sobre=.02)
    L.tinta(cv([(.01, .04), (-.02, .19), (.015, .31), (.055, .20), (.06, .05)], 5), '#7a6a6c', .75, .01)
    if redea:
        for P in ([(.655, -.075), (.690, -.24), (.660, -.405)], [(.03, .035), (.13, -.20), (.10, -.52)], [(.13, -.24), (.40, -.265), (.675, -.215)]):
            faixa_(L, ab(P, 6), .050, redea, 'pontos', OURO_, sobre=.008)
        for x, y in ((.680, -.22), (.120, -.235)): L.ouro(bola(x, y, .044, n=18), alto=.03, sobre=.02)


def perna_(L, P, W, cor, sombra, z=None, casco='#3b3840', alto=.03, tufo=None, risco_=True):
    """A horse's leg along a line (hip, knee, fetlock, the hoof's root): W its widths; one sinew cut along it, a clean hoof, one carved tuft over its heel."""
    S = ab(P, 12)
    w = W[-1]
    a = atan2(*(S[-1] - S[-4])[::-1])
    esc = mix(cor, sombra, .75)
    lado = 1 if sin(a) < 0 or cos(a) > .3 else -1
    Q = L.em(*S[-1], w, a)
    h = Q.peca(cv([(-.25, -.46), (-.20, .46), (.55, .74), (.95, .72), (1.05, .0), (.95, -.62), (.45, -.62)], 4), (mix(casco, '#a8a2a8', .35), casco, (.2, 0), (1.0, 0)), z=z, alto=.55,
               larg=.35, jeito='redondo', asp=.36, cai=.35)
    Q.risco([[(.16, -.52), (.20, .58)], [(.80, -.58), (.84, .68)]], .07, .0010, .6)
    p = L.peca(mo.fita(S, W, (1, 1)), (cor, esc, P[0], P[-1]), z=z, alto=alto, jeito='infla', larg=max(W) * .5, cai=.25)
    if risco_:
        with L.dentro(p):
            T = np.gradient(S, axis=0)
            T /= np.hypot(*T.T)[:, None]
            N = np.stack([-T[:, 1], T[:, 0]], 1)
            n = len(S)
            v = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(W)), W)
            L.risco((S - N * (v * .20 * lado)[:, None])[int(n * .30):int(n * .86)], [w * .02, w * .13, w * .03], .0016, .5, mix(sombra, TREVA, .4))
    for i in (0, 2, 1):
        Q.mecha([(-.55, (.10 - .24 * i) * lado), (-.10, (-.18 - .34 * i) * lado), (.42 - .18 * i, (-.30 - .50 * i) * lado)], [.42, .40, .22, .03], tufo or mix(cor, '#ffffff', .3),
                                1, alto=.18, sobre=.10)
    return S


def aurora(E, P, h, baixo, cimo, z=.002, inclina=.0, raios=5, seed=1):
    """A curtain of northern light: a broad ribbon that hangs from its bright hem and folds back on itself; the folds behind are laid first, and darker. h: how high it hangs."""
    S = ab(P, 16)
    r = np.random.default_rng(seed)
    d = np.gradient(S[:, 0])
    i0 = 0
    T = []
    for i in range(1, len(S) + 1):
        if i == len(S) or d[i] * d[i0] < 0: T.append((i0, min(i + 1, len(S)), d[i0] > 0)); i0 = i
    H = np.interp(np.linspace(0, 1, len(S)), np.linspace(0, 1, np.size(h)), np.atleast_1d(h))
    for a, b, frente in sorted(T, key=lambda q: q[2]):
        if b - a < 3: continue
        A = S[a:b]
        h_ = H[a:b]
        B = A + np.stack([inclina * h_, h_], 1)
        k = 0 if frente else .45
        y0, y1 = A[:, 1].min(), B[:, 1].max()
        p = E.peca(np.vstack([A, B[::-1]]), (mix(baixo, '#06121c', k), mix(cimo, '#06121c', k), (0, y0), (0, y1)), z=z + (.003 if frente else 0), alto=.006, larg=.018, jeito='redondo',
                   cai=.45 if frente else .2, grao=.7)
        with E.dentro(p):
            for j in range(max(2, int(raios * (b - a) / 16))):
                q = r.integers(1, max(2, b - a - 1)); x, y = A[q]; c = h_[q] * r.uniform(.45, .95)
                E.risco(ab([(x, y + .008), (x + inclina * c * .5, y + c * .5), (x + inclina * c, y + c)], 6), [.007, .011, .001], -.0008, .55, mix(baixo, '#f4ffe8', .5))
            E.risco(A + [0, .007], .010, -.0010, .85, mix(baixo, '#f6ffe4', .65))


def elmo_perfil(L, cor=ACO, faixa=OURO_, asa=None):
    """A helm over a side face of `perfil` (the same place), its spirals, its trimmings; asa: the colours of the feathers of its wing."""
    met = lambda c: dict(metal=int(c in (OURO_, '#b98a3a')), asp=.34)
    B = L.peca(np.vstack([ab([(.365, .66), (.34, .86), (.20, 1.03), (-.04, 1.12), (-.28, 1.02), (-.42, .80), (-.43, .58)], 7),
            ab([(-.30, .575), (-.05, .635), (.15, .70), (.365, .66)], 5)]), cor, alto=.20, larg=.10, sobre=.03, luz=.3, **met(cor))
    L.fio(ab([(-.44, .60), (-.20, .625), (.05, .69), (.22, .725), (.375, .68)], 7), .095, faixa, alto=.04, sobre=.02, **met(faixa))
    L.fio(ab([(.34, .74), (.28, .95), (.10, 1.10), (-.12, 1.12), (-.34, .99), (-.43, .78)], 7), .075, faixa, alto=.05, sobre=.02, **met(faixa))
    with L.dentro(B): L.risco([mo.espiral(-.16, .86, .115, .02, .4, 1.7), mo.espiral(.13, .87, .085, .02, 2.6, -1.6)], .022, .0014, .7)
    if asa:
        for i in range(5):
            a, c = 2.05 + .20 * i, .92 - .10 * i
            pluma(L, (-.08 - .03 * i, .74 + .02 * i), a, c, .15, asa[i % 2], mix(asa[0], '#7a8a94', .6), None, 0, sobre=.02, curva_=.16)
        for i in range(4): pluma(L, (-.04 - .04 * i, .72 + .01 * i), 2.15 + .24 * i, .46 - .05 * i, .13, asa[1], asa[0], None, 0, sobre=.03, curva_=.14)
        L.ouro(bola(-.06, .74, .075, n=20), alto=.05, sobre=.04); L.peca(bola(-.06, .74, .032, n=14), '#b8321f', alto=.03, asp=.2)


def machado(L, comp=1., z=None, prata=True):
    """A bearded axe along +y, its grip at the origin, the blade to +x: the iron let with silver."""
    L.fio([(0, -.35), (.02, comp * .5), (0, comp + .10)], .070, '#8a5a32', z=z, alto=.05)
    L.risco([[(-.03, y), (.03, y + .03)] for y in np.linspace(-.28, .22, 8)], .010, .001, .7)
    a = L.peca(cv([(-.07, comp - .08), (.06, comp - .07), (.20, comp - .16), (.36, comp - .36), (.44, comp - .12), (.45, comp + .10), (.38, comp + .26),
            (.20, comp + .10), (.05, comp + .07), (-.07, comp + .07)], 5), '#9aa4ab', z=z, alto=.09, larg=.07, luz=.35, asp=.32, sobre=.02)
    with L.dentro(a):
        L.fio(ab([(.375, comp - .40), (.455, comp - .1), (.455, comp + .08), (.38, comp + .30)], 6), .05, '#dfe6ea', alto=.0, asp=.25, roda=.2)
        if prata:
            L.risco(mo.espiral(.25, comp - .01, .085, .02, .5, 1.8), .018, -.0006, .95, '#eef3f5')
            L.risco([[(.05, comp - .06), (.05, comp + .06)], [(.085, comp - .07), (.085, comp + .07)]], .012, -.0006, .95, '#eef3f5')


def garra(E, x, y, k, g=0., cor='#3a1712', vira=False, unha='#efe2c4'):
    """The paw of a bear, raised, its five claws out: a flat dark shape, the claws of bone."""
    L = E.em(x, y, k, g, vira)
    L.peca(cv([(-.50, -.60), (-.62, .0), (-.55, .42), (-.20, .62), (.22, .62), (.55, .40), (.60, .0), (.50, -.60)], 6), cor, alto=.05, larg=.10, luz=.2, sobre=.002)
    for i in range(5):
        t = (i - 2) / 2
        a = pi / 2 - t * .62
        c = np.array([t * .46, .46 - .16 * t * t])
        L.peca(bola(*c, .155, .185, -t * .6), cor, alto=.07, luz=.3)
        L.mecha([c + [cos(a) * .10, sin(a) * .10], c + [cos(a) * .30 + .03, sin(a) * .30], c + [cos(a) * .52 + .10, sin(a) * .50]], [.11, .10, .012], unha, 0, alto=.05,
                sobre=.02)
    L.tinta(cv([(-.26, .02), (0, .20), (.26, .02), (.20, -.24), (-.20, -.24)], 5), mix(cor, '#000000', .45), .8, .02)


# ------------------------------ the ten ------------------------------
def odin():
    """The high seat, straight on: one eye shut, the spear, the two ravens at his ears, the two wolves at his knees; night blue and gold."""
    E = goiva('#1f4d7e', 11, 5, '#10243f', .20); cx = .420; CZ, CL = '#a9adad', '#d7d6cc'
    # the wheel of all there is, behind his head: its rays, its ring of gold, its stars of silver
    D = E.em(cx, .640, .300); D.peca(bola(0, 0, 1, n=80), '#13305a', alto=.03, jeito='redondo', larg=.05, luz=.05)
    for i in range(36):
        a = 2 * pi * i / 36
        D.fio([(cos(a) * .40, sin(a) * .40), (cos(a) * .80, sin(a) * .80)], [.012, .048 if i % 2 else .030], '#c4923c' if i % 2 else '#5f86a8', alto=.016, roda=.3)
    t = np.linspace(0, 2 * pi, 100); D.fio(np.stack([np.cos(t), np.sin(t)], 1) * .92, .13, '#15233a', alto=.02, sobre=.01)
    for k in (0, 1):
        D.fio(np.stack([np.cos(t), np.sin(t)], 1) * (.92 + .038 * np.sin(t * 18 + k * pi))[:, None], .034, OURO_, metal=1, asp=.32, alto=.022, sobre=.012, roda=.6)
    for i in range(18): a = 2 * pi * (i + .5) / 18; D.peca(bola(cos(a) * .92, sin(a) * .92, .018, n=10), PRATA, metal=1, asp=.3, alto=.02, sobre=.02)
    # the seat: two posts, a beam with its plait, the boards of its back
    M_ = '#8d5a2e'; E.peca(caixa(.150, .02, .690, .500), '#5f3a1e', z=.004, alto=.004, jeito='plano', larg=.01)
    E.risco([[(x, .02), (x, .50)] for x in (.24, .33, .51, .60)], .004, .002, .8)
    b = E.peca(np.vstack([ab([(.018, .500), (.42, .530), (.792, .500)], 8), ab([(.792, .452), (.42, .482), (.018, .452)], 8)]), M_, z=.008, alto=.007, jeito='redondo',
            larg=.012, contorno=(.007, .003))
    for x, v in ((.075, 1), (.735, -1)):
        P = E.em(x, .0, 1); P.peca(caixa(-.042, .0, .042, .455), M_, z=.010, alto=.008, jeito='redondo', larg=.014, contorno=(.008, .003)); T = np.linspace(.03, .43, 60)
        for k in (0, 1): P.fio(np.stack([.018 * np.sin(T * 48 + k * pi), T], 1), .0115, OURO_ if k else '#c98a3c', metal=k, asp=.34 if k else .5, alto=.005, sobre=.001)
    for x, v in ((.110, False), (.728, True)): corvo(E.em(x, .505, .205, 0, v), grita=.0 if v else 1.)
    # the tunic, the cloak on both shoulders
    tu = E.peca(cv([(.27, .44), (.42, .48), (.57, .44), (.60, .20), (.64, -.03), (.20, -.03), (.24, .20)], 6), '#8f3324', z=.012, alto=.016, larg=.05)
    with E.dentro(tu):
        E.dobra([ab([(cx + x, .20), (cx + x * 1.25, .10), (cx + x * 1.5, -.02)], 5) for x in (-.13, -.075, -.02, .04, .095, .14)], .022, .010)
        faixa_(E, [(cx, .46), (cx, .0)], .060, OCRE, 'losango', AZUL)
    faixa_(E, ab([(.235, .185), (.42, .165), (.605, .185)], 8), .040, COURO, 'pontos', OURO_, sobre=.006); fibula(E.em(cx, .168, .034), 1., pedra_=AZUL)
    AZ, MG = '#2f6da8', '#a8321f'
    E.peca(cv([(.33, .475), (.205, .440), (.100, .335), (.060, .16), (.030, -.03), (.245, -.03), (.265, .16), (.275, .32)], 6), AZ, z=.014, alto=.020, larg=.05, cai=.3)
    E.peca(cv([(.51, .475), (.635, .440), (.740, .335), (.785, .16), (.805, -.03), (.595, -.03), (.575, .16), (.565, .32)], 6), AZ, z=.014, alto=.020, larg=.05, cai=.3)
    E.dobra([ab([(.17 - .010 * i, .40), (.135 - .020 * i, .22), (.115 - .028 * i, .0)], 5) for i in range(3)] + [ab([(.67 + .010 * i, .40), (.70 + .020 * i, .22),
            (.72 + .026 * i, .0)], 5) for i in range(3)], .024, .012)
    faixa_(E, ab([(.300, .43), (.270, .28), (.250, .12), (.232, -.02)], 6), .032, OCRE, 'zigue', '#7a2418')
    faixa_(E, ab([(.540, .43), (.570, .28), (.588, .12), (.606, -.02)], 6), .032, OCRE, 'zigue', '#7a2418')
    # the spear, the arm that holds it
    E.fio([(.222, -.02), (.222, .70)], .019, '#9a6a3a', z=.026, alto=.005); G = E.em(.222, .690, .135)
    G.ouro(cv([(0, 1.25), (-.24, .62), (-.27, .36), (-.10, .10), (.10, .10), (.27, .36), (.24, .62)], 5), alto=.12, z=.028, jeito='folha', larg=.25)
    G.risco([ab([(0, .18), (0, 1.05)], 3)], [.02, .05, .01], .0012, .6)
    G.risco([ab([(x * .06, .30), (x * .16, .46), (x * .07, .66)], 5) for x in (-1, 1)], .025, .0010, .7)
    anel(E, (.222, .690), pi / 2, .030, .030)
    P = braco(E, (.185, .385), (.085, .205), (.190, .300), (.112, .092, .062), MG, z=.021, alto=.022, barra=OCRE)
    punho(E.em(.222, .325, .078), pele=PELE['media'], braco=pi + .72)
    braco(E, (.655, .385), (.762, .235), (.712, .196), (.112, .092, .066), MG, z=.021, alto=.022, barra=None)
    # the cloak lies over both shoulders: the arms come out from under it
    for x in (1, -1):
        X_ = lambda P: [(cx + (a - cx) * x, b_) for a, b_ in P]
        m = E.peca(cv(X_([(.345, .475), (.205, .452), (.095, .365), (.040, .225), (.022, .06), (.075, .05), (.082, .19), (.108, .295), (.180, .372), (.300, .410)]), 6), AZ, z=.036, alto=.020, larg=.04, cai=.35, luz=.2)
        with E.dentro(m): E.dobra([ab(X_(P), 6) for P in ([(.27, .455), (.15, .37), (.085, .22), (.055, .08)], [(.29, .425), (.185, .345), (.115, .235)], [(.18, .44), (.09, .34), (.05, .20)])], .022, .012)
        faixa_(E, ab(X_([(.300, .416), (.182, .377), (.111, .300), (.086, .195), (.076, .055)]), 8), .026, OCRE, 'zigue', '#7a2418'); fibula(E.em(cx - .112 * x, .418, .030), 1., pedra_='#c23a2a')
    # his head: hair to the shoulders, the face, the three braids of the beard
    H = E.em(cx, .485, .285)
    pelos(E, cv([(.255, .430), (.33, .485), (.42, .50), (.51, .485), (.585, .430), (.55, .385), (.49, .415), (.42, .425), (.35, .415), (.29, .385)], 6), '#6d5a4a', .030,
            .055, lambda x, y: -pi / 2 + (x - cx) * 3.4, z=.022, alto=.012, seed=5, cor2=CREME)
    cabeleira(H, [[(x * .12, 1.0), (x * (.36 + .02 * i), .82), (x * (.44 + .035 * i), .42), (x * (.47 + .045 * i), .02), (x * (.40 + .075 * i), -.28 + .05 * i)]
            for x in (-1, 1) for i in (3, 2, 1, 0)], [.10, .15, .15, .12, .02], CZ, 3, alto=.07)
    q = rosto(H, 0, pele='#d3a07a', pelo=CL, olho='#4f9fd0', boca='seria', fechado=1, idade=1., bigode=1.15, nariz=1.1, sobr=1.15, zanga=.35, z=.026)
    H.peca(cv([(-.30, .42), (-.33, .10), (-.22, -.35), (-.14, -.95), (.14, -.95), (.22, -.35), (.33, .10), (.30, .42), (.15, .17), (0, .13), (-.15, .17)], 6),
            mix(CZ, TREVA, .4), alto=.07)
    cabeleira(H, [[(x * a, b), (x * (a * 1.02 + .02), b - .22), (x * c, -.22), (x * d, -.42)] for x in (-1, 1) for a, b, c,
            d in ((.330, .46, .29, .15), (.285, .34, .235, .11), (.225, .245, .175, .07), (.150, .19, .11, .04), (.060, .165, .045, .0))], [.09, .125, .12, .06], CZ, 2,
            alto=.055, vario=.07)
    for x, y1 in ((-.185, -.98), (.185, -.98), (0, -1.16)):
        tranca(H, [(x * .85, -.30), (x * 1.05, -.62), (x, y1)], [.19, .185, .135], CL if x == 0 else CZ, fita_=OURO_, alto=.075, passo=.66)
    anel(H, (0, -.335), pi / 2, .42, .10)
    for x in (-1, 1):
        [H.mecha(np.array([(x * .010, .280 + dy * .2), (x * .13, .272 + dy), (x * .25, .175 + dy), (x * .33, .03 + dy), (x * .43, -.01 + dy), (x * .455, .085 + dy)]),
                [w * .75, w, w * .95, w * .7, w * .45, w * .08], CL, 2, sobre=.014, alto=.06) for dy, w in ((-.045, .085), (0, .110))]
    cabeleira(H, [[(x * .015, .985), (x * .15, .955), (x * .29, .83), (x * .355, .62), (x * .40, .40)]
            for x in (-1, 1)] + [[(x * .02, 1.01), (x * .20, .995), (x * .35, .87), (x * .41, .66), (x * .45, .44)] for x in (-1, 1)], [.06, .12, .13, .10, .02], CL, 3,
            alto=.06, vario=.05)
    H.fio(ab([(-.385, .770), (-.20, .815), (0, .832), (.20, .815), (.385, .770)], 8), .075, OURO_, metal=1, asp=.3, alto=.035, sobre=.03)
    [H.peca(bola(x, .828 - .42 * x * x, .024 if x else .046, n=16), AZUL if x else '#b8321f', alto=.03, asp=.2, luz=.3) for x in (-.27, -.14, 0, .14, .27)]
    # the wolves; his hand on the head of one
    lobo(E.em(.120, .075, .225, .30), '#6f757f', '#b9b9b2', boca=.42, seed=4); W = E.em(.700, .070, .225, .22, True); lobo(W, '#4d4a4d', '#9c9184', boca=0., seed=8)
    dorso(E.em(.668, .166, .082, .28, True), z=.048); antebraco(E, (.764, .235), (.694, .180), (.092, .082), MG, OCRE, z=.040)
    return acaba_entalhe(E)


def thor():
    """The thunderer in his car behind the two goats, the hammer up, the bolts plaited over the storm: slate black, yellow light, a red beard in the wind."""
    E = goiva('#2c3040', 21, 5, '#15161f', .16); LUZ_ = '#ffe48a'
    for x, y, r, v, c in ((.10, .60, .090, False, '#3a4156'), (.30, .82, .085, True, '#434a60'), (.72, .66, .080, True, '#3a4156'), (.06, .40, .075, True, '#333a4d'),
            (.77, .44, .070, False, '#333a4d'), (.18, .74, .060, False, '#4b536a')):
        nuvem(E, x, y, r, c, v, cor2=mix(c, TREVA, .4))
    hx, hy = .612, .775
    for P in ([(hx - .08, .80), (.44, .835), (.415, .785), (.27, .815), (.245, .745), (.115, .700), (.135, .625), (.035, .555), (.060, .485), (-.01, .43)],
            [(hx + .08, .79), (.745, .745), (.715, .680), (.785, .625), (.755, .560), (.81, .48)], [(hx, .70), (.560, .640), (.590, .590), (.535, .520)]):
        raio(E, P, .021)
    for P in ([(.27, .815), (.225, .845), (.19, .820), (.12, .850)], [(.115, .700), (.060, .705), (.055, .660), (.0, .665)],
            [(.715, .680), (.665, .650), (.675, .610)]):
        raio(E, P, .010, largo=.03)
    # the cape in the wind; the body in mail and a red tunic
    RU, VE = '#b8461c', '#a02a1c'
    E.peca(cv([(.24, .46), (.14, .455), (.06, .42), (-.03, .44), (-.05, .30), (.03, .20), (-.02, .12), (.10, .06), (.30, .10), (.36, .36)], 7), VE, z=.006, alto=.018,
            larg=.05, cai=.3)
    E.dobra([ab(P, 6) for P in ([(.24, .44), (.12, .40), (.0, .385)], [(.25, .40), (.13, .32), (.0, .27)], [(.27, .34), (.17, .22), (.03, .15)])], .030, .016)
    malha(E, cv([(.25, .455), (.38, .49), (.51, .455), (.575, .37), (.55, .20), (.54, .05), (.21, .05), (.22, .20), (.20, .36)], 6), .022, '#9aa3ab', '#3a3f48', z=.010,
            alto=.018, larg=.05)
    faixa_(E, ab([(.205, .235), (.38, .215), (.555, .235)], 8), .052, COURO, None, sobre=.006)
    [E.ouro(caixa(x - .016, y - .018, x + .016, y + .018), alto=.004, jeito='redondo', larg=.006, sobre=.006, contorno=(.005, .0025)) for x,
            y in ((.25, .231), (.31, .222), (.45, .222), (.51, .231))]
    fibula(E.em(.38, .218, .038), 1., pedra_='#e0662a')
    
    # the front of the car, carved
    K = E.peca(np.vstack([ab([(.225, .165), (.38, .125), (.535, .165)], 8), ab([(.545, .06), (.50, -.03)], 4), ab([(.26, -.03), (.215, .06)], 4)]), '#8a4f28', z=.020,
            alto=.010, jeito='redondo', larg=.02, cai=.4)
    with E.dentro(K):
        t = np.linspace(0, 1, 80)
        [E.fio(np.stack([.24 + .28 * t, .055 + .030 * np.sin(t * 4 * pi + k)], 1), .013, c, metal=m_, asp=.34, alto=.005, sobre=.002) for k, c,
                m_ in ((0, '#d9a23c', 0), (pi, OURO_, 1))]
    E.fio(ab([(.215, .168), (.38, .126), (.545, .168)], 10), .030, OURO_, metal=1, asp=.3, alto=.008, sobre=.004, cai=.3)
    for P in ([(.325, .195), (.260, .160), (.200, .150)], [(.330, .185), (.430, .170), (.545, .150)]): E.fio(ab(P, 7), .013, '#3a2418', alto=.004, sobre=.004)
    # his left arm down to the reins, his right arm up with the hammer
    braco(E, (.235, .400), (.125, .290), (.290, .215), (.125, .105, .072), VE, z=.020, alto=.026, barra=OCRE, manga=.62)
    anel(E, (.232, .238), -.42, .075, .030)
    punho(E.em(.312, .203, .080, -1.1), PELE['corada'], braco=pi * .84 + 1.1 - .55)
    martelo(E.em(.640, .560, .215, .10), z=.022)
    braco(E, (.530, .395), (.725, .375), (.655, .520), (.135, .122, .080), VE, z=.024, alto=.028, barra=OCRE, manga=.60)
    anel(E, (.676, .478), 2.02, .080, .034); punho(E.em(.640, .560, .092, .10), PELE['corada'], braco=-pi * .5 + .32)
    # the two goats, their heads up before the car, the horns over his sleeves
    bode_frente(E.em(.112, .038, .232, .10), '#e4dcc6', '#6b4a36', olho='#e8a52c', seed=3)
    bode_frente(E.em(.612, .034, .232, -.08), '#57515c', '#e6cc98', olho='#f0b43a', seed=6)
    # the head
    H = E.em(.372, .452, .272, .04); R_ = PELO['ruivo']
    cabeleira(H, [[(.05 + .1 * i, 1.03 - .02 * i), (-.28, 1.02 - .05 * i), (-.55 - .05 * i, .86 - .13 * i), (-.80 + .03 * i, .84 - .20 * i),
            (-1.02 + .04 * i, .66 - .20 * i)] for i in range(5)] + [[(.30, .90), (.43, .70), (.45, .40), (.38, .12)]], [.10, .17, .16, .11, .02], RU, 3, alto=.075,
            seed=4)
    q = rosto(H, .22, pele=PELE['corada'], pelo=RU, olho='#4aa0d8', boca='grita', bigode=1.05, zanga=1., arregala=1.18, nariz=1.12, sobr=1.25, olhar=(.008, .010), z=.026)
    H.peca(cv([(-.33, .46), (-.36, .10), (-.42, -.28), (-.16, -.40), (.10, -.36), (.30, .0), (.36, .44), (.20, .17), (.04, .05), (-.12, .15)], 6), mix(RU, TREVA, .4),
            alto=.07)
    cabeleira(H, [[(a, b), (a * .95 - .05, b - .22), (a * .62 - .16 - .05 * (i % 2), -.18), (a * .55 - .30, -.36 - .10 * (i % 3)),
            (a * .5 - .44 - .04 * (i % 2), -.44 - .10 * (i % 3))] for i, (a,
            b) in enumerate(((.345, .46), (-.315, .46), (.315, .32), (-.285, .33), (.255, .19), (-.22, .20), (.18, .10), (-.13, .11), (.10, .055), (.01, .05)))],
            [.09, .135, .13, .09, .015], RU, 3, alto=.065, seed=2)
    for x in (-1, 1):
        H.mecha(q([(x * .012, .300), (x * .13, .315), (x * .24, .25), (x * .33, .20), (x * .42, .27), (x * .43, .36)], .05), [.085, .115, .11, .08, .05, .01],
                mix(RU, '#ffffff', .10), 2, sobre=.02, alto=.07)
    cabeleira(H, [[(.10, 1.02), (-.10, 1.0), (-.29, .86), (-.36, .66), (-.46, .50)], [(.08, 1.03), (.24, .98), (.36, .82), (.40, .62), (.42, .46)],
            [(.02, 1.05), (-.20, 1.04), (-.40, .90), (-.52, .72), (-.70, .62)]], [.08, .15, .14, .10, .02], RU, 3, alto=.07)
    return acaba_entalhe(E)


def loki():
    """The trickster, shoulder forward, smiles on one side of his mouth; the fire plaits itself round him, and his one shadow on the wall runs from a mare into a salmon into a fly."""
    E = goiva('#c8561f', 31, 5, '#f0a83c', .12, frincha='#6a200e'); SO, RI = '#35100f', '#d9702a'
    for i in range(17): a = -.10 + i * .205; E.tinta(mo.fita([(.34 + cos(a) * .26, .22 + sin(a) * .26), (.34 + cos(a) * .95, .22 + sin(a) * .95)], [.012, .060]), '#f7b850', .34, .010)
    # the shadow: one dark thing cut into the wall, its strands the mare's mane, the salmon's wake, the fly's thread
    so = lambda P, **q: E.peca(P, SO, z=-.0010, alto=.0040, jeito='redondo', larg=.012, roda=.45, luz=.10, escuro=.2, asp=.75, **q)
    trancado(E, [(ab(P, 14), w, SO) for P, w in (([(.70, .34), (.585, .46), (.545, .60), (.590, .72), (.560, .815), (.470, .845), (.400, .800)], .026),
            ([(.74, .30), (.640, .46), (.560, .55), (.540, .68), (.600, .800), (.500, .800), (.400, .820)], .022),
            ([(.68, .24), (.540, .42), (.590, .58), (.550, .74), (.530, .830), (.440, .790), (.395, .840)], .020))], alto=.003, sobe=.004, z=.0005)
    so(cv([(.700, .10), (.655, .30), (.620, .46), (.600, .60), (.612, .700), (.632, .765), (.642, .850), (.668, .792), (.688, .842), (.702, .775), (.735, .715), (.770, .640), (.790, .585),
            (.778, .548), (.750, .545), (.722, .580), (.700, .600), (.712, .50), (.76, .38), (.84, .28), (.84, .05)], 7))
    E.risco([ab([(.690, .705), (.706, .718), (.726, .702)], 4), ab([(.768, .592), (.777, .598), (.783, .586)], 4), ab([(.757, .562), (.738, .572), (.724, .592)], 4),
            ab([(.640, .735), (.662, .660), (.700, .625)], 5), ab([(.655, .60), (.672, .48), (.716, .36)], 5)], [.003, .008, .003], .0004, .9, RI)
    E.tinta(bola(.708, .702, .0075, n=12), '#ffd070', 1); E.tinta(bola(.777, .590, .0035, n=8), '#ffd070', 1)
    s = E.em(.290, .815, .150, .06, True)                                     # (the salmon, swimming out of the mare's mane)
    so([E.volta(s.pts(cv(P, 6))) for P in ([(-.72, .05), (-.40, .20), (.05, .24), (.46, .16), (.76, -.02), (.50, -.16), (.05, -.20), (-.38, -.10)],
            [(-.62, .06), (-.98, .28), (-.90, .02), (-1.02, -.24), (-.64, -.06)], [(-.10, .20), (.02, .40), (.20, .34), (.22, .18)], [(-.02, -.16), (-.12, -.34), (.06, -.32), (.14, -.18)])])
    s.risco([ab([(.44, .14), (.36, .0), (.44, -.13)], 5), ab([(.74, -.02), (.62, -.04), (.54, -.10)], 4)]
            + [ab([(x - .035, .10 - .11 * j), (x + .035, .05 - .11 * j), (x - .035, .0 - .11 * j)], 4) for x in np.arange(-.34, .30, .13) for j in (0, 1)], .030, .0004, .9, RI)
    s.tinta(bola(.55, .05, .042, n=12), '#ffd070', 1)
    E.fio(ab([(.175, .800), (.125, .745), (.150, .690), (.095, .670), (.080, .640)], 8), [.014, .010, .008, .006, .004], SO, z=-.0005, alto=.003)       # (and the thread of the fly)
    f = E.em(.078, .575, .098, .30)
    for x in (-1, 1):
        so(E.volta(f.pts(cv([(x * .06, .10), (x * .55, .62), (x * .95, .42), (x * .88, .02), (x * .40, -.16)], 6))))
        so([E.volta(f.pts(_pontos(mo.fita(ab([(x * .15, y), (x * .55, y - .14 + k), (x * .72, y - .52 + k)], 5), .07)))) for y, k in ((.05, .30), (-.10, .05), (-.25, -.10))])
    so(E.volta(f.pts(cv([(0, .52), (.17, .36), (.20, .05), (.17, -.38), (0, -.62), (-.17, -.38), (-.20, .05), (-.17, .36)], 6))))
    f.risco([ab([(x * .10, .10), (x * .52, .34), (x * .86, .24)], 5) for x in (-1, 1)] + [ab([(-.15, y), (0, y - .05), (.15, y)], 4) for y in (-.1, -.25, -.4)], .050, .0004, .9, RI)
    [f.tinta(bola(x * .10, .42, .080, n=12), '#ffd070', 1) for x in (-1, 1)]
    # the fire behind him
    for x, h, w, d in ((.02, .40, .13, 1), (.13, .28, .12, -1), (.60, .24, .11, -1), (.70, .30, .13, 1), (.79, .24, .12, -1)):
        chama(E, x, -.01, h, w, ('#d1491d', '#ee8a2c', '#ffd467'), d, z=.004)
    # the coat, seen from three quarters: the left shoulder comes first
    VD, OU = '#2f6b48', '#f0c24a'
    c = E.peca(cv([(.275, .360), (.390, .392), (.500, .350), (.590, .285), (.640, .17), (.655, -.03), (.115, -.03), (.105, .13), (.130, .255), (.190, .330)], 7), VD, z=.010, alto=.030,
            larg=.07, cai=.4)
    with E.dentro(c):
        for i in range(9):
            for j in range(7):
                x, y = .12 + .072 * i + .036 * (j % 2), .30 - .056 * j; E.risco(mo.espiral(x, y, .013, .003, i, 1.3, 14), .0030, -.0004, .8, '#9cc46a')
        E.dobra([ab(P, 6) for P in ([(.225, .30), (.235, .17), (.205, -.02)], [(.31, .25), (.335, .12), (.315, -.02)], [(.505, .28), (.515, .14), (.56, -.02)], [(.585, .25), (.60, .12), (.62, -.02)])],
                .030, .018, .36)
    faixa_(E, ab([(.372, .37), (.405, .20), (.420, -.03)], 8), .056, OCRE, 'losango', '#7a2418')
    for x, y in ((.385, .285), (.402, .205)):
        E.ouro(cv([(x - .044, y + .012), (x, y + .022), (x + .044, y + .012), (x + .044, y - .010), (x, y - .020), (x - .044, y - .010)], 5), alto=.008, sobre=.004, contorno=(.005, .003))
    pelos(E, cv([(.165, .325), (.225, .405), (.36, .425), (.49, .405), (.560, .330), (.525, .270), (.45, .325), (.375, .350), (.29, .325), (.205, .265)], 6), '#2c2a34', .028, .054,
            lambda x, y: -pi / 2 + (x - .36) * 4.5, z=.022, alto=.014, seed=3, cor2='#8a86a0')
    # his head: long hair that the heat blows up and back
    H = E.em(.345, .392, .300, -.10); CB, CC = '#a8301a', '#ff9a3c'; PE_ = '#e8b48a'
    H.peca(cv([(-.15, .36), (.17, .36), (.17, .0), (.24, -.16), (0, -.24), (-.24, -.16), (-.16, .0)], 5), '#c08258', z=.024, alto=.08)
    cabeleira(H, [[(.10 + .05 * i, .94 - .06 * i), (.36 + .03 * i, .92 - .13 * i), (.58 + .04 * i, .76 - .16 * i), (.76, .84 - .20 * i), (.98, .70 - .20 * i)] for i in (4, 3, 2, 1, 0)],
            [.12, .19, .17, .12, .012], CB, 3, z=.020, alto=.075, seed=3, cor2=CC)
    cabeleira(H, [[(.30, .56), (.40, .34), (.38, .12), (.50, -.06), (.46, -.22)], [(-.26, .60), (-.37, .42), (-.33, .20), (-.40, .02), (-.33, -.12)]], [.10, .15, .13, .09, .01], CB, 3, alto=.07, cor2=CC)
    q = rosto(H, -.36, pele=PE_, pelo='#8a2c14', olho='#6cc04a', boca='sorri', bigode=0, nariz=1.10, sobr=.85, largo=.92, zanga=.25, arregala=1.02, meia=.26, olhar=(.044, .004), torto=.085,
            z=.026, ergue=(-.012, .055))
    # (the old stitches of a wager he lost)
    H.risco([q([(x, .286), (x + .004, .318)], .05) for x in (-.09, -.05, .05, .09)] + [q([(x, .118), (x + .004, .150)], .05) for x in (-.07, -.025, .025, .07)], [.004, .013, .004], .0012, .6,
            '#8c3a2c')
    H.risco(q(ab([(.150, .325), (.182, .275), (.165, .215)], 5), .03), [.004, .022, .004], .0016, .6, '#8a4a30')
    H.mecha(q([(0, .070), (.012, -.01), (-.004, -.10), (.02, -.17)], .04), [.05, .10, .08, .01], '#8a2c14', 2, alto=.045)
    cabeleira(H, [[(-.16, .87), (-.30, .76), (-.36, .60), (-.42, .50)], [(-.10, .92), (.10, .98), (.30, .86), (.40, .64), (.52, .60)], [(-.14, .90), (.02, 1.06), (.30, 1.02), (.50, .84), (.70, .86)],
            [(-.18, .86), (-.14, 1.06), (.12, 1.16), (.42, 1.08), (.66, 1.12), (.88, .98)], [(-.22, .82), (-.32, 1.00), (-.14, 1.17), (.14, 1.27), (.34, 1.24), (.50, 1.34)]],
            [.08, .17, .17, .12, .015], CB, 3, alto=.075, vario=.06, cor2=CC)
    H.ouro(mo.fita(bola(-.365, .33, .055, n=24), .030), alto=.03, sobre=.03)
    # the near arm, and the fire he keeps between his fingers
    braco(E, (.215, .300), (.135, .110), (.300, .135), (.130, .108, .076), VD, z=.028, alto=.028, barra=OCRE)
    braco(E, (.560, .285), (.690, .130), (.625, .190), (.118, .108, .086), VD, z=.026, alto=.026, barra=None, dobras=.6)
    mao(E.em(.588, .262, .096, .10), PE_, (.0, .10, .16, .30), .13, .75, z=.030)
    antebraco(E, (.690, .120), (.597, .228), (.105, .086), VD, OCRE, z=.034)
    chama(E, .585, .440, .195, .090, ('#f07a28', '#ffc04a', '#fff6c8'), 1, z=.034)
    # the fire before him: four ribbons plaited round his waist, their tongues loose
    fg = [(ab(P, 14), w, c) for P, w, c in (([(-.04, .14), (.10, .055), (.25, .145), (.40, .050), (.55, .140), (.70, .050), (.85, .13)], .034, '#e2571f'),
            ([(-.04, .03), (.10, .150), (.25, .045), (.40, .150), (.55, .040), (.70, .150), (.85, .03)], .034, '#f7a035'),
            ([(-.04, .09), (.05, -.01), (.175, .115), (.325, .0), (.475, .110), (.625, .0), (.74, .105), (.85, .0)], .022, '#ffe07a'))]
    trancado(E, fg, alto=.008, sobe=.009, z=.034)
    for x, y, h, w, d in ((.045, .120, .200, .085, -1), (.255, .125, .110, .066, 1), (.405, .130, .130, .070, -1), (.545, .120, .090, .060, 1), (.735, .115, .210, .090, 1)):
        chama(E, x, y, h, w, ('#e2571f', '#f7a035', '#ffe58c'), d, z=.036, alto=.008)
    return acaba_entalhe(E, vinheta=.12)


def heimdall():
    """The watchman stands on the rainbow, at the end of all roads, and blows: the sound rolls out of the horn in plaited ribbons; below, one sheep pricks its ears. A deep red dawn."""
    E = goiva('#2a2f6e', 41, 5, '#e2703a', .10, frincha='#14163a')
    luz(E, .80, .20, .40, '#ffb060', .85, .10, 1.6)
    for i in range(9): a = pi * .50 + i * .16; E.tinta(mo.fita([(.80 + cos(a) * .22, .20 + sin(a) * .22), (.80 + cos(a) * .9, .20 + sin(a) * .9)], [.012, .060]), '#ff9a58', .30, .010)
    # far below: the hills, the sheep that heard it
    E.peca(np.vstack([ab([(.36, .10), (.50, .190), (.64, .215), (.84, .165)], 6), [(.84, -.03), (.30, -.03)]]), ('#3c6a52', '#173a34', (0, .20), (0, 0)), z=.003, alto=.010, larg=.03, jeito='redondo')
    E.risco([ab([(.47, .150), (.60, .175), (.72, .165)], 6), ab([(.52, .10), (.64, .12), (.80, .10)], 6)], [.002, .006, .002], .0010, .5, '#8fc07a')
    # the bridge: five ribbons under his feet, from the near corner away and up behind him
    cs = ('#c93a2c', '#ee8a2e', '#f6d25a', '#4fa45c', '#3a7fc8')
    B0 = ab([(-.10, .010), (.10, .055), (.32, .080), (.52, .165), (.66, .330), (.76, .560), (.84, .82)], 14); T = np.gradient(B0, axis=0); T /= np.hypot(*T.T)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1); W = np.interp(np.linspace(0, 1, len(B0)), [0, .4, 1], [.036, .030, .017])
    for i, c in enumerate(cs):
        S = B0 + N * ((2 - i) * W)[:, None]; E.peca(mo.fita(S, W * .98, (0, 0)), c, z=.008, alto=.009, larg=.016, jeito='redondo', cai=.3 if i == 4 else 0)
        E.risco(S + N * (W * .2)[:, None], [.0015, .0035, .0015], -.0004, .5, mix(c, '#ffffff', .5))
    # the sheep on its hill, all ears
    S = E.em(.655, .070, .085, .06, True)
    [S.fio([(x, -.38), (x, .1)], .13, '#3a3038', alto=.05, z=.014) for x in (-.36, -.16, .22, .42)]
    S.peca(cv([(-.62, .25), (-.50, .58), (-.2, .70), (.15, .68), (.48, .58), (.62, .26), (.45, -.04), (-.42, -.05)], 6), '#f3ecdc', z=.016, alto=.22, cai=.4)
    [S.risco(mo.espiral(x, y, .115, .03, 1. + x, 1.3, 14), .040, .0014, .7, '#8a7a68') for x, y in ((-.36, .40), (-.1, .48), (.18, .42), (.40, .28), (-.24, .14), (.05, .17), (.27, .07))]
    S.peca(cv([(.46, .62), (.62, .86), (.84, .84), (1.00, .62), (.96, .46), (.72, .42)], 5), '#3a3038', alto=.12, sobre=.02)
    [S.mecha([(x, .78), (x - .06, 1.02), (x + .02, 1.24)], [.10, .15, .02], '#3a3038', 1, alto=.05, sobre=.02) for x in (.56, .74)]
    S.tinta(bola(.80, .70, .045, n=12), '#ffe9a0', 1); S.tinta(bola(.81, .70, .022, n=8), '#120c10', 1)
    # the watchman's body: a coat of deep green, the white cloak blown out behind and across the bridge
    VD, BR, OU = '#1f6a62', '#efe8d8', OURO_
    for P, w in (([(.165, .175), (.150, .100), (.160, .050)], [.090, .070, .058]), ([(.305, .180), (.330, .110), (.322, .068)], [.090, .070, .058])):
        E.peca(tubo(ab(P, 8), np.linspace(w[0], w[2], 17)), '#6a3a28', z=.014, alto=.018, cai=.35); x, y = P[-1]
        E.peca(cv([(x - .040, y + .015), (x + .025, y + .020), (x + .080, y - .012), (x + .078, y - .034), (x - .036, y - .034)], 5), '#4a2a20', z=.016, alto=.016, larg=.03, cai=.4)
        [E.fio([(x - .034, y + d), (x + .032, y + d - .006)], .007, OCRE, sobre=.002, alto=.002) for d in (.028, .052)]
    k = E.peca(cv([(.260, .480), (.140, .470), (.060, .395), (.030, .28), (-.05, .20), (-.05, .055), (.050, .110), (.130, .070), (.205, .130), (.270, .30)], 7), BR, z=.012, alto=.024, larg=.06, cai=.4)
    with E.dentro(k):
        E.dobra([ab(P, 7) for P in ([(.20, .45), (.110, .34), (.060, .20), (-.02, .12)], [(.23, .42), (.160, .30), (.125, .18), (.085, .11)], [(.14, .44), (.060, .33), (.02, .22)],
                [(.25, .36), (.205, .24), (.180, .13)])], .034, .018, .30)
    faixa_(E, ab([(-.05, .072), (.050, .128), (.130, .088), (.198, .140)], 8), .024, '#b8402e', 'pontos', OU)
    t = E.peca(cv([(.215, .465), (.330, .478), (.410, .430), (.420, .34), (.400, .25), (.430, .135), (.330, .120), (.220, .128), (.130, .145), (.185, .25), (.190, .36)], 7), VD, z=.018, alto=.026,
            larg=.06, cai=.35)
    with E.dentro(t):
        E.dobra([ab(P, 6) for P in ([(.24, .24), (.225, .17), (.20, .12)], [(.29, .24), (.285, .17), (.27, .11)], [(.34, .24), (.345, .17), (.345, .11)], [(.385, .24), (.395, .18), (.41, .12)])],
            .026, .014, .32)
    faixa_(E, ab([(.150, .152), (.28, .136), (.426, .148)], 7), .026, OCRE, 'zigue', '#8a2418'); faixa_(E, ab([(.190, .262), (.30, .246), (.402, .262)], 6), .034, COURO, 'pontos', OU, sobre=.006)
    fibula(E.em(.300, .252, .028), 1., pedra_='#c93a2c')
    # the horn, one curve from his lips to its mouth
    HN = ab([(.358, .556), (.425, .505), (.520, .490), (.590, .530), (.628, .610), (.640, .690)], 12)
    braco(E, (.355, .430), (.470, .340), (.500, .448), (.100, .088, .064), mix(VD, TREVA, .28), z=.016, alto=.020, barra=OCRE)
    punho(E.em(.512, .478, .062, -.10, True), PELE['clara'], braco=pi + 1.2, dorso=True, z=.020)
    H = E.em(.255, .500, .270, .02); LO = '#e9bf5a'
    H.peca(cv([(-.24, .42), (.12, .20), (.12, -.04), (.02, -.14), (-.34, -.10)], 5), PELE['clara'], z=.024, alto=.06)
    cabeleira(H, [[(-.12, .82), (-.36, .66), (-.46 - .05 * i, .36), (-.56 - .08 * i, .10 - .05 * i), (-.80 - .08 * i, -.02 - .10 * i)] for i in (3, 2, 1, 0)], [.10, .18, .20, .16, .02], LO, 3, z=.022,
            alto=.075, cor2='#fff0b0')
    perfil(H, PELE['clara'], LO, olho='#4aa0d8', boca='sopra', bigode=.9, nariz=1.0, z=.028, arregala=1.1)
    barba_perfil(H, LO, .42, .06, 9)
    cabeleira(H, [[(.0, .74), (-.16, .56), (-.22, .34), (-.30, .10), (-.42, .0)]], [.10, .16, .15, .12, .02], LO, 3, alto=.07, cor2='#fff0b0')
    elmo_perfil(H, '#f0c674', '#b98a3a', ('#f7f2e2', '#ded6c0'))
    chifre(E, HN, (.020, .125), z=.034, alto=.055, faixas=(.40, .68))
    Q = E.em(*HN[-1], .068, .02); Q.ouro(bola(0, 0, 1.0, .42, n=40), alto=.20, larg=.18, sobre=.02); Q.peca(bola(0, .03, .74, .27, n=36), '#2a120c', alto=0, jeito='plano', sobre=-.05)
    # the sound: three ribbons out of the bell, over and under one another, each rolling up at its end
    tr = []
    for P, (cx, cy, r_, a0, v), w, c in (([(.655, .690), (.660, .750), (.610, .800)], (.470, .785, .075, .85, 1.6), .020, '#ffd776'),
            ([(.625, .690), (.615, .750), (.655, .800)], (.615, .845, .052, -.15, 1.5), .017, '#fff4d6'), ([(.640, .690), (.650, .730), (.690, .745)], (.700, .790, .042, -1.3, 1.6), .015, '#f79a4a'),
            ([(.632, .690), (.610, .735), (.560, .740)], (.520, .690, .046, 1.2, 1.5), .015, '#ffb85a')):
        C_ = mo.espiral(cx, cy, r_, r_ * .16, a0, v, 40); tr.append((np.vstack([ab([*P, C_[0]], 10)[:-1], C_]), w, c))
    trancado(E, tr, alto=.007, sobe=.007, z=.010)
    for P, w, c in tr: E.peca(bola(*P[-1], w * .62, n=16), c, z=.012, alto=.007)
    # the near arm: elbow out, both hands on the horn
    braco(E, (.240, .425), (.395, .315), (.555, .470), (.120, .100, .070), VD, z=.034, alto=.026, barra=OCRE)
    punho(E.em(.588, .522, .072, -.55), PELE['clara'], braco=pi + .75, z=.044)
    return acaba_entalhe(E)


def freyja():
    """The lady of the field in her falcon's cloak, wide as wings, driving two grey cats; the amber at her throat burns. Moss green, and the honey of her hair."""
    E = goiva('#4f7c62', 51, 5, '#2b4c3a', .20); MEL_, RO = '#e2ac48', '#a93a4a'
    [E.tinta(bola(.40, .62, .47 - .06 * i, n=60), c, .55, .012) for i, c in enumerate(('#6d9670', '#8fae78', '#b9c17e'))]
    # the cloak: three rows of feathers a side, the longest first
    S0 = np.array([.375, .470])
    for x, T_, a0, a1 in ((-1, (-.02, .560), pi * 1.02, pi * 1.42), (1, (.80, .580), -.02, -pi * .42)):
        A = ab([S0 + (x * .06, .0), S0 * .45 + np.array(T_) * .55 + (0, .055), T_], 12); at = lambda f: A[int(np.clip(f, 0, 1) * (len(A) - 1))]
        for fila, (n, c, w, cc, bb) in enumerate(((12, .420, .062, '#d9c6a0', '#6b4226'), (12, .270, .058, '#eadcba', '#8a5a34'),
                (12, .150, .050, '#c79a62', '#6b4226'))):
            for i in range(n - 1, -1, -1):
                f = (i + .3 * (fila % 2)) / (n - 1)
                f = min(f, 1)
                a = a1 + (a0 - a1) * f ** 1.2
                k = c * (1.05 - .25 * f)
                pluma(E, at(f) - np.array([cos(a), sin(a)]) * .01, a, k, w, mix(cc, TREVA, .05 * (i % 2)), bb, '#3f2818' if fila < 2 else None, 4 if fila < 2 else 2,
                        z=.003 + fila * .003 + .0002 * (n - i), curva_=-.10 * x)
        E.fio(ab([A[0], A[len(A) // 2] + (0, .012), A[-1]], 10), [.050, .058, .030], '#8a5a34', z=.014, alto=.010)
        faixa_(E, ab([A[0] + (0, .004), A[len(A) // 2] + (0, .016), A[-1] + (0, .004)], 10), .020, OURO_, None, metal=1, asp=.33)
    # the gown
    c = .375
    g = E.peca(cv([(.265, .455), (.330, .490), (.420, .490), (.485, .455), (.500, .36), (.475, .27), (.52, .14), (.60, -.03), (.14, -.03), (.22, .14), (.275, .27),
            (.250, .36)], 7), RO, z=.015, alto=.020, larg=.05, cai=.35)
    with E.dentro(g):
        [E.barro(bola(c + x * .055, .375, .055, .050), .012, .022) for x in (-1, 1)]
        E.dobra([ab([(c + x * .5, .27), (c + x * .9, .13), (c + x * 1.5, -.03)], 5) for x in (-.12, -.07, -.02, .03, .08, .13)], .026, .014)
    faixa_(E, ab([(.268, .275), (c, .258), (.482, .275)], 6), .036, OURO_, 'losango', RO, metal=1, asp=.33, sobre=.005)
    faixa_(E, [(c, .245), (c, .0)], .046, OCRE, 'losango', PINHO)
    # her head: the hair falls in two braids and loose down her back
    H = E.em(.385, .512, .250, -.10)
    cabeleira(H, [[(x * .05, 1.02), (x * .36, .92), (x * (.46 + .03 * i), .56), (x * (.48 + .05 * i), .12), (x * (.40 + .09 * i), -.30),
            (x * (.48 + .09 * i), -.62 - .04 * i)] for x in (-1, 1) for i in (3, 2, 1, 0)], [.10, .17, .18, .16, .12, .015], MEL_, 3, alto=.075, seed=5, cor2='#f6d88c')
    H.peca(cv([(-.46, .80), (.0, .98), (.48, .80), (.56, .30), (.54, -.30), (.42, -.44), (-.40, -.44), (-.52, -.30), (-.52, .30)], 6), '#8a5a1c', z=.012, alto=.03, cai=.2)
    H.peca(cv([(-.17, .20), (.17, .20), (.18, -.08), (.30, -.18), (-.30, -.18), (-.18, -.08)], 5), PELE['clara'], z=.022, alto=.09)
    q = rosto(H, .46, pele=PELE['clara'], pelo='#b9822f', olho='#4f9a62', mulher=True, boca='sorri', z=.026, olhar=(.016, -.006), arregala=1.0, meia=.36, torto=.03, labio='#b8433c')
    cabeleira(H, [[(.04, .93), (-.12, .885), (-.255, .75), (-.335, .56), (-.42, .28)], [(.05, .93), (.20, .89), (.33, .76), (.385, .56), (.43, .32)],
            [(.03, .985), (-.17, .945), (-.30, .78), (-.37, .56), (-.44, .30)], [(.05, .985), (.24, .945), (.36, .78), (.41, .56), (.44, .34)],
            [(.02, 1.02), (-.20, 1.01), (-.38, .86), (-.46, .62), (-.52, .34)], [(.06, 1.02), (.28, 1.0), (.43, .84), (.48, .60), (.50, .36)]], [.06, .13, .13, .11, .03],
            MEL_, 3, alto=.07, vario=.05, cor2='#f6d88c')
    for x, y in ((-.44, -.95), (.46, -.92)):
        tranca(H, [(x * 1.02, .34), (x * 1.12, .0), (x * .92, -.45), (x, y)], [.17, .19, .18, .13], MEL_, fita_=OURO_, alto=.07, cor2='#f6d88c')
    H.fio(ab([(-.40, .770), (-.14, .845), (.10, .852), (.32, .825), (.445, .760)], 8), .050, OURO_, metal=1, asp=.3, alto=.03, sobre=.03)
    [H.peca(bola(x, y, .030, n=14), '#e8862a', alto=.03, asp=.18, luz=.35) for x, y in ((-.20, .828), (.04, .852), (.25, .836))]
    # the necklace of amber: four rows of fire
    for j, (ry, n, r) in enumerate(((.045, 7, .0085), (.078, 9, .0110), (.115, 9, .0135))):
        a = np.linspace(pi * 1.06, pi * 1.94, n)
        X = c + .005 + np.cos(a) * (.062 + .012 * j)
        Y = .505 + np.sin(a) * ry
        E.fio(np.stack([X, Y], 1), r * 1.5, OURO_, metal=1, asp=.3, alto=.004, sobre=.004)
        for k in range(n):
            E.peca(bola(X[k], Y[k], r, r * 1.15, n=16), ('#f7b43c', '#c0520f', (X[k] - r * .3, Y[k] + r * .3), r * 1.4), alto=.010, asp=.16, luz=.35, sobre=.002)
    E.peca(cv([(c + .005, .398), (c + .029, .372), (c + .005, .338), (c - .019, .372)], 6), ('#ffc95a', '#c0520f', (c, .378), .035), alto=.012, asp=.14, luz=.35,
            sobre=.004)
    # the front of the cart: a rail that swings down and up again into two curls, carved all along
    CA_ = '#a8642c'; T_ = ab([(.02, .425), (.045, .355), (.16, .300), (.375, .285), (.59, .300), (.735, .360), (.775, .430)], 10)
    E.peca(np.vstack([T_, [(.80, -.04), (.02, -.04)]]), '#6a3a1c', z=.018, alto=.010, larg=.03, jeito='redondo')
    E.risco([[(x, -.04), (x * .98 + .01, .30)] for x in np.linspace(.10, .74, 9)], .004, .0016, .7)
    E.peca(mo.fita(T_, [.040, .056, .060, .060, .060, .056, .040], (1, 1)), CA_, z=.026, alto=.020, larg=.030, jeito='redondo', cai=.45)
    trancado(E, [(T_[4:-4] + np.stack([0 * T_[4:-4, 0], .013 * np.sin(np.arange(len(T_) - 8) * .52 + f)], 1), .009, c_) for f, c_ in ((0, OURO_), (pi, '#e8d2a0'))], alto=.004, sobe=.003, z=.045)
    for x, y, v in ((.030, .455, 1), (.768, .462, -1)):
        E.peca(bola(x, y, .040, n=36), CA_, z=.028, alto=.020, larg=.03, cai=.4); E.risco(mo.espiral(x, y, .031, .005, 1.6, 1.7 * v), [.003, .007, .005], .0024, .85); E.ouro(bola(x, y, .008, n=14), sobre=.002, alto=.005)
    # her arms: one hand at rest on the rail, the other with the reins
    braco(E, (.272, .432), (.150, .345), (.235, .330), (.100, .088, .070), RO, z=.030, alto=.022, barra=OCRE); dorso(E.em(.292, .312, .058, -.18), PELE['clara'], z=.050)
    braco(E, (.488, .432), (.615, .355), (.530, .395), (.100, .088, .068), RO, z=.030, alto=.022, barra=OCRE)
    for P in ([(.505, .400), (.560, .330), (.620, .300), (.660, .285)], [(.500, .392), (.500, .310), (.470, .260), (.440, .215)]): E.fio(ab(P, 8), .010, '#7a2418', z=.050, alto=.004, cai=.4)
    punho(E.em(.508, .404, .062, .30), PELE['clara'], braco=-.4, z=.052)
    # the cats: great grey ones of the woods, stepping out together
    felino(E, [(.420, .190), (.440, .255), (.540, .270), (.660, .250), (.700, .190), (.640, .120), (.500, .125)], [([(.650, .190), (.700, .110), (.735, .040)], .070, .046, 1),
            ([(.600, .170), (.610, .090), (.590, .020)], .066, .044, 0)], '#b7c0c8', '#f4f2ea', '#5d6a78', z=.030)
    faixa_(E, ab([(.590, .235), (.625, .165), (.685, .135)], 6), .022, '#8a2c3a', 'pontos', OURO_, sobre=.004)
    gato(E.em(.690, .262, .165, -.06), '#b7c0c8', '#f4f2ea', '#8fc04a', '#5d6a78', olhar=.012, seed=7)
    felino(E, [(.090, .110), (.110, .195), (.200, .225), (.330, .205), (.450, .215), (.490, .140), (.430, .070), (.280, .085), (.150, .055)],
           [([(.170, .130), (.200, .060), (.165, .010)], .080, .046, 0), ([(.120, .140), (.105, .070), (.135, .012)], .100, .050, 1), ([(.400, .120), (.360, .060), (.330, .010)], .070, .046, 0),
            ([(.455, .140), (.500, .070), (.555, .018)], .080, .050, 1)], '#6f8096', '#e9ebe6', '#2f3a48', z=.036,
           rabo=[(.105, .160), (.045, .185), (.020, .250), (.060, .310), (.120, .300)], anca=((.150, .145), .048))
    faixa_(E, ab([(.350, .205), (.400, .130), (.470, .085)], 6), .024, '#8a2c3a', 'pontos', OURO_, sobre=.004)
    gato(E.em(.470, .175, .225, .05), '#6f8096', '#e9ebe6', '#f0b43a', '#2f3a48', olhar=.010)
    return acaba_entalhe(E)


def tyr():
    """The hand in the wolf's mouth: Tyr looks him in the eye; behind, three gods hold the ribbon, and nobody laughs. Red ochre."""
    E = goiva('#9c3524', 61, 5, '#5a1d16', .22)
    # the three behind, in half shade
    for x, y, k, yw, pl, pe, b, el, jeito_ in (  # (one looks away, the old one has shut his eyes, the third bites his lip and looks)
            (.300, .640, .165, .62, '#6b4a34', '#b98a66', 'c', 1, dict(olhar=(.045, .030), ergue=(.03, .05), zanga=-1.)), (.480, .690, .170, .10, '#a9a594', '#b08562', 'l', 0, dict(fechado=2, zanga=-1., idade=.8)),
            (.655, .660, .165, -.25, '#9a6a34', '#b98a66', 'c', 1, dict(olhar=(-.030, -.030), zanga=.7, arregala=1.12))):
        H = E.em(x, y, k)
        cr = ('#3f5a52', '#5b4a63', '#3d4f6a')[int(x * 5) % 3]
        H.peca(cv([(-.80, -.40), (-.45, -.02), (.45, -.02), (.80, -.40), (.90, -1.6), (-.90, -1.6)], 5), cr, alto=.14, cai=.3)
        H.dobra([ab([(d, -.3), (d * 1.3, -1.4)], 3) for d in (-.5, -.2, .2, .5)], .12, .06)
        cabeleira(H, [[(s * .1, 1.0), (s * .42, .78), (s * .47, .30), (s * .46, -.10)] for s in (-1, 1)], [.14, .20, .18, .03], pl, 2, alto=.06)
        q = rosto(H, yw, pele=pe, pelo=pl, olho='#4a5a62', boca='seria', z=.012, **jeito_)
        (barba_curta if b == 'c' else barba_longa)(H, q, pl)
        if el: elmo(H, '#8b9298', '#5a5650', yaw=yw, nasal=False)
        if x > .6:
            H.peca(q(cv([(-.075, .262), (.075, .262), (.066, .205), (0, .196), (-.066, .205)], 5)), OSSO, alto=.03, sobre=.012, jeito='redondo', asp=.4)
            H.risco([q([(d, .258), (d, .205)]) for d in (-.036, 0, .036)], .010, .0014, .8)
    FI = '#e9e6da'
    # Tyr: his cloak, his coat
    AZ = '#2f5f8f'
    E.peca(cv([(.10, .435), (.02, .43), (-.05, .36), (-.05, -.03), (.33, -.03), (.32, .15), (.27, .33), (.205, .43)], 6), AZ, z=.012, alto=.022, larg=.06, cai=.35)
    E.dobra([ab(P, 5) for P in ([(.20, .27), (.22, .13), (.20, -.02)], [(.26, .24), (.275, .10), (.27, -.02)], [(.14, .25), (.15, .10), (.12, -.02)])], .026, .014)
    faixa_(E, ab([(-.02, .125), (.15, .105), (.322, .130)], 6), .042, COURO, 'pontos', OURO_, sobre=.005)
    PW = [(.115, .345), (.225, .205), (.430, .222)]; PE = PELE['media']
    def mao_(E=E):
        braco(E, *PW, (.125, .100, .066), AZ, z=.022, alto=.024, barra=OCRE, manga=.72)
        anel(E, (.372, .214), .10, .068, .028)
        dorso(E.em(.478, .222, .074, -.04), PELE['clara']); luz(E, .47, .235, .09, '#ffe2c0', .35, .02)
    M_ = lobo(E.em(.768, .290, .535, -.02, True), '#6d7078', '#cfc7b4', boca=.74, olho='#f0b43a', orelha=-.55, furia=1., juba=1., seed=9, meio=mao_)
    # the ribbon, thin as a thread of silk, about his neck
    for P in ([(.655, .640), (.700, .560), (.735, .430), (.720, .30), (.76, .16), (.83, .10)], [(.480, .640), (.560, .600), (.66, .500), (.765, .455), (.83, .44)],
            [(.30, .60), (.37, .585), (.46, .560), (.58, .545), (.70, .49), (.79, .36), (.83, .33)]):
        faixa_(E, ab(P, 8), .026, FI, 'zigue', '#8fa6b2', sobre=.010, passo=.03)
    for x, y, a in ((.655, .640, -.9), (.480, .640, -.4), (.30, .60, 0)): punho(E.em(x, y, .052, pi / 2 + a), '#b98a66', braco=pi * .55 - a)
    # his cloak over the shoulder, his head
    E.peca(cv([(.02, .445), (.115, .430), (.185, .36), (.170, .20), (.150, .05), (.13, -.03), (-.05, -.03), (-.05, .40)], 6), '#c9b48a', z=.024, alto=.020, larg=.05,
            cai=.35)
    E.dobra([ab(P, 5) for P in ([(.12, .38), (.10, .20), (.08, -.02)], [(.07, .39), (.045, .20), (.03, -.02)])], .026, .014, .25)
    faixa_(E, ab([(.182, .37), (.172, .20), (.150, .05), (.132, -.03)], 6), .028, VERM, 'zigue', OCRE)
    fibula(E.em(.140, .385, .034), 1., pedra_=VERM)
    H = E.em(.128, .432, .275, .03); PR = '#3d2a20'
    H.peca(cv([(-.24, .40), (.12, .20), (.12, -.14), (-.05, -.20), (-.32, -.12)], 5), PE, z=.022, alto=.10)
    cabeleira(H, [[(.02, 1.0), (-.25, .96), (-.45, .72), (-.47 - .02 * i, .36), (-.46 - .05 * i, .04)] for i in (2, 1, 0)], [.10, .17, .18, .15, .02], PR, 3, alto=.075,
            cor2='#8a5a3a')
    nuca(H, PR, '#8a5a3a')
    perfil(H, PE, PR, olho='#5f7f8a', boca='seria', bigode=1.1, sobr=1.1, nariz=1.1, idade=.6, z=.026); barba_perfil(H, PR, .36, .02, 8)
    [H.mecha([(.415, .318 + d * .3), (.35, .305 + d), (.27, .245 + d), (.20, .150 + d), (.13, .135 + d), (.10, .19 + d)], [w * .7, w, w * .95, w * .7, w * .45, w * .08],
            PR, 2, sobre=.012, alto=.05, cor2='#8a5a3a') for d, w in ((-.035, .08), (0, .10))]
    cabeleira(H, [[(.27, .92), (.10, 1.03), (-.16, .98), (-.34, .80), (-.42, .60)], [(.31, .85), (.16, .95), (-.06, .92), (-.24, .78), (-.38, .52)],
            [(.325, .79), (.22, .86), (.06, .84), (-.10, .72), (-.30, .44)]], [.06, .15, .16, .14, .04], PR, 3, alto=.075, cor2='#8a5a3a')
    tranca(H, [(-.10, .60), (-.16, .32), (-.13, -.02)], [.12, .13, .10], PR, fita_=OURO_, alto=.05)
    return acaba_entalhe(E)


def valquiria():
    """She gallops up the night with one of the chosen asleep in her arm: the white horse climbs from the field to the hall, the green light folds behind them, the spear is at rest."""
    E = goiva('#101a3c', 71, 5, '#0a0f22', .08, frincha='#04060e'); BR, SO = '#e6edf4', '#7488a8'; r = np.random.default_rng(4)
    for x, y in ((.17, .84), (.33, .875), (.46, .80), (.60, .87), (.03, .68), (.765, .74), (.70, .88), (.02, .52), (.50, .88)):
        E.peca(mo.poe(cv(np.array([(0, 1), (.22, .22), (1, 0), (.22, -.22), (0, -1), (-.22, -.22), (-1, 0), (-.22, .22)]), 1), x, y, 0, .011), PRATA, metal=1, asp=.25, alto=.003)
    aurora(E, [(-.08, .60), (.10, .66), (.24, .60), (.16, .52), (.04, .54), (.02, .47), (.20, .43)], [.20, .24, .25, .22, .18, .14], '#46d08a', '#3a3f8e', .002, .10, seed=2)
    aurora(E, [(.40, .60), (.56, .70), (.72, .73), (.80, .66), (.72, .60), (.66, .53), (.78, .47), (.90, .50)], [.20, .19, .19, .20, .20, .16, .15], '#5fe0a0', '#5a3f96', .003, .10, seed=5)
    # clouds far below
    for x, y, r_, v, c in ((.03, .20, .055, 0, '#28345e'), (.78, .16, .070, 1, '#28345e'), (.60, .06, .070, 0, '#34457a'), (.22, .035, .075, 1, '#34457a')):
        nuvem(E, x, y, r_, c, bool(v), z=.006, cor2=mix(c, TREVA, .4))
    # the spear, upright on her far side
    E.fio([(.105, .10), (.262, .860)], .015, '#a8743f', z=.006, alto=.006); G = E.em(.258, .845, .10, -.20)
    G.peca(cv([(0, 1.0), (-.20, .52), (-.23, .32), (-.09, .05), (.09, .05), (.23, .32), (.20, .52)], 5), '#d5dbde', alto=.12, z=.008, jeito='folha', larg=.25, asp=.25, metal=1)
    # the horse: one long slant from the rump to the poll
    LW = [.110, .078, .046, .037, .030, .034]
    perna_(E, [(.500, .330), (.585, .345), (.655, .372), (.690, .335), (.708, .295)], [.100, .074, .046, .037, .030, .036], mix(BR, SO, .45), SO, z=.010)       # far fore
    perna_(E, [(.170, .200), (.215, .120), (.180, .070), (.215, .015)], LW, mix(BR, SO, .45), SO, z=.010)
    for i in range(7):                                                      # (the tail)
        y = .265 - .014 * i
        E.mecha([(.075, y), (.01, y + .055 - .012 * i), (-.05, y + .02 - .02 * i), (-.12, y + .05 - .03 * i)], [.024, .040, .036, .02, .01], mix('#8fe0c0', SO, .12 * (i % 3)), 2,
                z=.010, alto=.010)
    co = E.peca(cv([(.060, .290), (.030, .215), (.060, .140), (.140, .115), (.230, .150), (.340, .195), (.450, .225), (.535, .270), (.575, .345), (.560, .420), (.480, .430), (.380, .390),
            (.270, .345), (.160, .330)], 7), (BR, mix(BR, SO, .9), (.25, .36), (.33, .17)), z=.012, alto=.030, larg=.07, cai=.4)
    pe = E.peca(cv([(.395, .395), (.440, .470), (.490, .555), (.545, .640), (.605, .665), (.655, .620), (.640, .560), (.605, .500), (.600, .420), (.570, .330), (.500, .270), (.430, .300)], 7),
            (BR, mix(BR, SO, .7), (.46, .50), (.62, .42)), z=.015, alto=.028, larg=.06)
    with E.dentro(pe):
        E.dobra([ab([(.560, .585), (.545, .500), (.555, .410)], 6), ab([(.600, .570), (.580, .490), (.585, .400)], 6), ab([(.455, .44), (.470, .37), (.525, .31)], 6)], .026, .014, .30)
    with E.dentro(co): E.dobra([ab([(.145, .315), (.200, .260), (.190, .185)], 6), ab([(.075, .245), (.110, .190), (.165, .150)], 6)], .026, .014, .30)
    for c_, r_, v in (((.115, .225), .060, 1), ((.530, .345), .050, -1)):   # (the northern spiral on haunch and shoulder)
        E.risco(mo.espiral(*c_, r_, r_ * .14, .6 if v > 0 else 2.4, 1.6 * v), [.002, .008, .006], .0026, .75, '#3a4a6c')
        E.ouro(bola(*c_, r_ * .13, n=16), alto=.004, sobre=.003)
    perna_(E, [(.115, .225), (.125, .130), (.070, .080), (.085, .020)], [.135, .090, .052, .040, .032, .040], BR, SO, z=.020)
    perna_(E, [(.500, .320), (.610, .292), (.700, .290), (.725, .235), (.705, .190)], [.110, .084, .050, .041, .033, .041], BR, SO, z=.022)
    E.risco(mo.espiral(.128, .235, .054, .008, .8, 1.6), [.002, .008, .006], .0026, .75, '#3a4a6c'); E.ouro(bola(.128, .235, .007, n=16), alto=.004, sobre=.003)
    CR = '#9fe8c8'
    cabeleira(E, [[(.590 - .026 * i, .668 - .044 * i), (.535 - .026 * i, .690 - .046 * i), (.480 - .022 * i, .660 - .042 * i), (.440 - .02 * i, .690 - .05 * i)] for i in range(5)],
            [.026, .046, .036, .020, .004], CR, 3, z=.018, alto=.012, vario=.08, cor2='#ffffff')
    cavalo(E.em(.588, .650, .200, .10), BR, SO, redea='#b8402e')
    cabeleira(E, [[(.590, .672), (.625, .690), (.665, .672), (.675, .640)], [(.585, .680), (.560, .705), (.52, .700), (.49, .720)]], [.020, .032, .022, .003], CR, 3, alto=.010, cor2='#ffffff')
    # the cloth under the saddle
    s = E.peca(cv([(.205, .345), (.330, .400), (.420, .415), (.430, .330), (.395, .215), (.300, .170), (.200, .165)], 6), '#8a2c3a', z=.026, alto=.008, larg=.02, cai=.35)
    faixa_(E, ab([(.212, .182), (.300, .188), (.388, .232)], 6), .032, OCRE, 'zigue', '#8a2c3a')
    # her cloak, flying behind
    AZ, VM = '#2b63a8', '#a3303a'
    k = E.peca(cv([(.330, .560), (.250, .575), (.150, .520), (.050, .545), (-.05, .500), (-.05, .360), (.060, .400), (.140, .345), (.230, .360), (.330, .400)], 7), VM, z=.020, alto=.022, larg=.05,
            cai=.4)
    with E.dentro(k):
        E.dobra([ab(P, 7) for P in ([(.31, .54), (.21, .51), (.11, .47), (-.04, .46)], [(.30, .50), (.21, .45), (.13, .42), (.03, .45)], [(.31, .46), (.24, .41), (.15, .38)])], .030, .016, .36)
    faixa_(E, ab([(-.05, .372), (.055, .412), (.140, .358), (.230, .372), (.30, .395)], 7), .024, OCRE, 'pontos', VM)
    # her leg along the horse's flank
    E.peca(cv([(.225, .400), (.340, .420), (.405, .350), (.395, .270), (.330, .225), (.270, .240), (.225, .310)], 6), AZ, z=.030, alto=.024, larg=.05, cai=.35)
    E.dobra([ab(P, 6) for P in ([(.26, .37), (.33, .36), (.37, .29)], [(.25, .33), (.31, .32), (.34, .26)])], .022, .012, .32)
    E.peca(tubo(ab([(.345, .260), (.318, .190), (.300, .135)], 8), np.linspace(.062, .046, 17)), COURO, z=.030, alto=.016, cai=.3)
    E.peca(cv([(.272, .140), (.325, .150), (.385, .125), (.392, .100), (.280, .098)], 5), COURO, z=.032, alto=.016, larg=.03, cai=.3)
    [E.fio([(.318 - .012 * i, .222 - .034 * i), (.358 - .013 * i, .212 - .032 * i)], .006, OCRE, sobre=.001, alto=.002) for i in range(3)]
    # her body, in mail
    malha(E, cv([(.250, .400), (.235, .490), (.270, .560), (.360, .585), (.440, .550), (.435, .470), (.390, .395)], 7), .020, '#c0cbd4', '#46505c', z=.026, alto=.026, larg=.05)
    faixa_(E, ab([(.238, .418), (.310, .402), (.395, .412)], 6), .030, COURO, 'pontos', OURO_, sobre=.006)
    braco(E, (.265, .520), (.150, .430), (.176, .470), (.092, .078, .056), AZ, z=.028, alto=.022, barra=OCRE); punho(E.em(.180, .478, .056, -.20), PELE['clara'], braco=pi + 1.2)
    # the sleeper, held before her: a young man, his head fallen on her shoulder
    MA = '#8a7440'
    m = E.peca(cv([(.395, .510), (.480, .500), (.545, .430), (.560, .330), (.500, .250), (.415, .240), (.385, .330), (.370, .430)], 7), MA, z=.032, alto=.024, larg=.05, cai=.4)
    with E.dentro(m): E.dobra([ab(P, 6) for P in ([(.43, .47), (.45, .38), (.43, .28)], [(.48, .47), (.51, .38), (.48, .28)], [(.41, .42), (.40, .34), (.41, .27)])], .026, .014, .36)
    faixa_(E, ab([(.410, .262), (.470, .262), (.545, .335)], 6), .022, VINHO, 'zigue', OCRE)
    W = E.em(.462, .478, .150, -.42); LW_ = '#d9a23e'
    cabeleira(W, [[(x * .05, 1.0), (x * .32, .92), (x * .42, .62), (x * .44, .28), (x * .36, .02)] for x in (-1, 1)], [.12, .20, .20, .16, .02], LW_, 3, z=.036, alto=.07)
    q = rosto(W, -.22, pele=PELE['clara'], pelo=LW_, bigode=.8, boca='seria', z=.040, fechado=0, meia=.98, sobr=.8, zanga=-.6)
    barba_curta(W, q, LW_, .06, 15)
    cabeleira(W, [[(.03, .98), (-.18, .94), (-.32, .76), (-.40, .52), (-.40, .30)], [(.05, .98), (.23, .94), (.36, .76), (.41, .52), (.42, .30)]], [.08, .18, .18, .15, .03], LW_, 3, alto=.07)
    # herself: calm, three quarters, looking where they go
    H = E.em(.345, .590, .200, -.16); NE = '#33262c'
    cabeleira(H, [[(-.24, .82), (-.44, .56), (-.70 - .04 * i, .46 - .10 * i), (-1.0, .50 - .14 * i), (-1.35, .34 - .15 * i)] for i in (2, 1, 0)], [.14, .24, .22, .15, .02], NE, 3, z=.026, alto=.07,
            cor2='#8c7a9c')
    H.peca(cv([(-.16, .20), (.17, .20), (.18, -.06), (.26, -.14), (-.28, -.14), (-.18, -.04)], 5), PELE['clara'], z=.030, alto=.09)
    q = rosto(H, .42, pele=PELE['clara'], pelo=NE, olho='#4fa88a', mulher=True, boca='seria', z=.034, sobr=.9, zanga=-.2, olhar=(.022, .006), arregala=.95)
    cabeleira(H, [[(-.05, .92), (-.26, .80), (-.35, .56), (-.36, .30), (-.44, .04)], [(.20, .90), (.38, .76), (.43, .54), (.42, .30)]], [.08, .16, .16, .13, .02], NE, 3, alto=.06, cor2='#8c7a9c')
    P = tranca(H, [(-.36, .22), (-.48, -.05), (-.44, -.36), (-.36, -.66)], .15, NE, cor2='#8c7a9c', fita_=OURO_)
    elmo(H, '#b9c6d0', OURO_, nasal=False, ouro=False, yaw=.42)
    for i in range(6): pluma(H, (-.36, .80), 2.35 - .22 * i, .74 - .05 * i, .19, '#f4f2ea', '#c9d3dc', '#a9b8c6', 2, curva_=.20)
    fibula(H.em(-.36, .80, .10), 1., pedra_='#2f8f6a')
    # her arm about him, the reins in the hand
    braco(E, (.415, .520), (.505, .400), (.560, .455), (.092, .078, .056), AZ, z=.038, alto=.022, barra=OCRE)
    E.fio(ab([(.735, .610), (.690, .560), (.640, .480), (.590, .475)], 8), .010, '#b8402e', z=.034, alto=.004, cai=.4); punho(E.em(.583, .478, .056, .9), PELE['clara'], braco=pi + .1, z=.040)
    for x, y, r_, v, c in ((.700, .090, .060, 0, '#8ea8cc'), (.13, -.010, .060, 1, '#6d84b4'), (.42, .020, .062, 0, '#8ea8cc'), (.80, .15, .040, 1, '#6d84b4')):
        nuvem(E, x, y, r_, c, bool(v), z=.030, cor2=mix(c, '#22305c', .55))
    return acaba_entalhe(E)


def berserker():
    """In the middle of the leap, roaring under his bearskin; the shadow he throws on the snow is a bear, and its jaw closes over him."""
    E = goiva('#ddd6c2', 81, 5, '#aebfc6', .22, frincha='#6a5a48'); SO = '#43180f'; c = .400
    for x, y, r in ((.10, .70, .012), (.70, .30, .010), (.05, .30, .012), (.75, .70, .009), (.13, .55, .008), (.68, .84, .008)):
        for a in (0, pi / 3, 2 * pi / 3): E.risco([(x - cos(a) * r, y - sin(a) * r), (x + cos(a) * r, y + sin(a) * r)], .0035, .0012, .7, '#6f8a98')
    # the shadow: the great body, the two round ears, the brow, the eyes like coals, the upper jaw
    b = E.peca(cv([(.13, -.03), (.035, .20), (.055, .42), (.125, .55), (.180, .640), (.175, .745), (.195, .800), (.170, .850), (.215, .893), (.270, .870), (.290, .845),
            (.40, .865), (.510, .845), (.530, .870), (.585, .893), (.630, .850), (.605, .800), (.625, .745), (.620, .640), (.675, .55), (.745, .42), (.765, .20),
            (.67, -.03)], 7), SO, z=.001, alto=.006, larg=.04, jeito='redondo', luz=.1)
    r = np.random.default_rng(3)
    for x in (-1, 1):
        E.tinta(bola(c + x * .190, .850, .024), '#220a07', .8, .006)
        for i in range(17):
            y = .62 - i * .037
            X = c + x * (.215 + .15 * min(1, i / 9) ** .7)
            E.mecha([(X - x * .03, y + .028), (X + x * .008, y + .006), (X + x * (.026 + .008 * (i % 2)), y - .032)], [.014, .023, .003], SO, 1, z=.002, alto=.006,
                    roda=.3)
        garra(E, c + x * .315, .600, .110, -x * .28, SO, x < 0)
        O = cv([(c + x * .062, .752), (c + x * .092, .778), (c + x * .130, .782), (c + x * .118, .756), (c + x * .088, .745)], 5)
        E.risco(np.vstack([O, O[:1]]), .008, .0014, .9, '#1a0705')
        E.peca(O, ('#ffd25e', '#d9541e', (c + x * .095, .765), .030), alto=.006, asp=.2, sobre=.001)
        E.tinta(bola(c + x * .098, .765, .0055, .0095), '#1a0705', 1)
        E.risco(ab([(c + x * .045, .775), (c + x * .095, .800), (c + x * .150, .800)], 5), [.003, .012, .003], .0016, .8, '#1a0705')
    E.peca(cv([(c - .085, .660), (c - .070, .725), (c - .030, .760), (c + .030, .760), (c + .070, .725), (c + .085, .660)], 6), '#5a2416', z=.004, alto=.010, larg=.03,
            luz=.3)
    E.peca(cv([(c - .038, .745), (c, .757), (c + .038, .745), (c + .024, .715), (c, .705), (c - .024, .715)], 5), '#1a0a08', alto=.008, asp=.3, sobre=.002)
    E.peca(cv([(c - .150, .668), (c - .06, .690), (c + .06, .690), (c + .150, .668), (c + .165, .55), (c + .14, .40), (c - .14, .40), (c - .165, .55)], 6), '#6e1c14',
            z=.004, alto=.0, jeito='plano')
    for x, h in ((-.135, .070), (-.100, .040), (-.066, .034), (.066, .034), (.100, .040), (.135, .070)):
        E.peca(cv([(c + x - .017, .684), (c + x + .004 * np.sign(x), .684 - h), (c + x + .017, .684)], 4), OSSO, z=.006, alto=.008, jeito='redondo', larg=.012)
    # he leaps to the right, his whole body tilted: Q is the frame of the man, turned about his belt
    g = -.17; Q = E.em(c - cos(g) * c + sin(g) * .25, .25 - sin(g) * c - cos(g) * .25, 1, g); CA = '#5d7f94'
    # the leg that trails, out of the shadow and over the snow, and what it throws up
    r = np.random.default_rng(12)
    for i in range(20): a, d = 2.2 + r.uniform(-.7, .9), r.uniform(.05, .17); E.peca(bola(.120 + cos(a) * d, .150 + sin(a) * d, r.uniform(.005, .013)), '#fbf8f0', z=.016, alto=.008)
    braco(E, (.350, .205), (.262, .088), (.135, .135), (.135, .112, .074), CA, z=.012, alto=.024, barra=None)
    B = E.em(.120, .142, .072, -1.45); bo = B.peca(cv([(-.62, .90), (.55, .90), (.62, .10), (.95, -.20), (1.35, -.36), (1.42, -.72), (.4, -.82), (-.55, -.80), (-.72, -.2)], 6), COURO, z=.018, alto=.30, cai=.3)
    B.risco([ab([(-.62, -.58), (.4, -.60), (1.4, -.56)], 5), ab([(.62, .10), (.35, -.05), (.10, -.35)], 4)], [.03, .07, .03], .0016, .75)
    for k_ in (-1, 1): B.risco([(-.60, .40 + k_ * .28), (.55, .40 - k_ * .28)], .10, .0012, .8, '#c9a06a')
    # the knee driven high, and the boot that comes at us, sole first
    braco(E, (.440, .185), (.650, .232), (.618, .125), (.140, .136, .092), CA, z=.022, alto=.030, barra=None, dobras=.6)
    faixa_(E, ab([(.570, .168), (.618, .156), (.666, .168)], 5), .034, COURO, 'pontos', '#c9a06a', sobre=.006)
    E.peca(cv([(.568, .160), (.668, .160), (.690, .090), (.672, .020), (.612, -.004), (.556, .022), (.545, .090)], 7), COURO, z=.030, alto=.022, larg=.03, cai=.3)
    so = E.peca(cv([(.610, .122), (.655, .108), (.672, .062), (.650, .016), (.612, .004), (.572, .018), (.556, .062), (.570, .108)], 7), '#3a2116', z=.044, alto=.008, larg=.014, jeito='redondo', cai=.2)
    E.risco([ab([(.560, .052), (.612, .040), (.668, .052)], 6)], .007, .0020, .9)
    for x, y in ((.590, .095), (.612, .103), (.634, .095), (.582, .074), (.612, .078), (.642, .074), (.598, .024), (.626, .024)): E.peca(bola(x, y, .0065, n=12), FERRO, metal=1, asp=.3, sobre=.003, alto=.004)
    # the tunic, the belt
    t = Q.peca(cv([(c - .125, .390), (c, .420), (c + .125, .390), (c + .120, .27), (c + .150, .232), (c + .07, .185), (c - .02, .165), (c - .10, .178), (c - .165, .155),
            (c - .120, .27)], 6), '#c99a3e', z=.017, alto=.022, larg=.05, cai=.35)
    Q.dobra([ab([(c + x * .5, .24), (c + x, .20), (c + x * 1.4, .165)], 4) for x in (-.11, -.05, .03, .10)], .022, .012)
    faixa_(Q, ab([(c - .128, .262), (c, .245), (c + .128, .262)], 6), .044, COURO, 'pontos', OURO_, sobre=.006)
    Q.ouro(bola(c, .246, .028, .024, n=24), alto=.010, sobre=.008)
    # the bearskin: over the shoulders, its paws crossed on the breast, its scalp on his head
    PU, P2 = '#6b4128', '#c79468'
    pelos(Q, cv([(c - .06, .47), (c - .17, .445), (c - .225, .36), (c - .200, .26), (c - .135, .245), (c - .09, .33), (c, .37), (c + .09, .33), (c + .135, .245),
            (c + .200, .26), (c + .225, .36), (c + .17, .445), (c + .06, .47)], 7), PU, .034, .068, lambda x, y: -pi / 2 + (x - c) * 2.6, z=.021, alto=.016, seed=4,
            cor2=P2)
    H = Q.em(c, .352, .252)
    pelos(H, cv([(-.40, -.10), (-.50, .30), (-.50, .70), (-.38, 1.02), (-.14, 1.17), (.14, 1.17), (.38, 1.02), (.50, .70), (.50, .30), (.40, -.10)], 6), PU, .13, .27,
            lambda x, y: atan2(y - .45, x), z=.024, alto=.10, seed=8, cor2=P2)
    for x in (-1, 1):
        # (the ears of the skin: a pale rim, a dark cup, tufts out of the cup and the scalp's fur over the root)
        H.peca(bola(x * .37, 1.10, .155, .165, n=30), '#a8713f', alto=.085, sobre=.02)
        H.tinta(bola(x * .36, 1.085, .092, .100), '#2a1610', .95, .02)
        H.barro(bola(x * .36, 1.085, .09, .095), -.05, .03)
        for i, d in enumerate((-.055, .055, 0)): H.mecha([(x * .335 + d, .95), (x * .35 + d * 1.3, 1.06), (x * .365 + d * 1.1, 1.17 - abs(d))], [.05, .055, .008], P2, 2, alto=.03, sobre=.006)
        for i, d in enumerate((-.13, .13, -.07, .07, 0)):
            H.mecha([(x * .30 + d * .6, .86), (x * .335 + d, .95), (x * .35 + d * 1.35, 1.045 - abs(d) * .3)], [.07, .09, .010], mix(PU, P2, .15 * (i % 3)), 2, alto=.045, sobre=.01)
    CB = '#2c1d17'
    def guerra(L, q):
        L.tinta(q(cv([(-.36, .60), (.36, .60), (.36, .455), (-.36, .455)], 3)), '#2b4f86', .85, .012)
        [L.tinta(q(fitap([(x * .20, .45), (x * .215, .32), (x * .20, .20)], .05)), '#2b4f86', .85, .008) for x in (-1, 1)]
    q = rosto(H, .0, pele=PELE['corada'], pelo=CB, olho='#e8e2c8', boca='grita', bigode=0, zanga=1.3, arregala=1.35, nariz=1.1, sobr=1.35, tinta=guerra, z=.030)
    H.peca(cv([(-.31, .42), (-.32, .06), (-.20, -.22), (0, -.32), (.20, -.22), (.32, .06), (.31, .42), (.17, .16), (0, .045), (-.17, .16)], 6), mix(CB, TREVA, .3),
            alto=.06)
    cabeleira(H, [[(x * a, b_), (x * a * 1.08, b_ - .20), (x * a * .85, b_ - .42), (x * a * .55, b_ - .60)] for x in (-1, 1) for a,
            b_ in ((.33, .46), (.29, .32), (.225, .20), (.15, .10), (.06, .055))], [.08, .125, .10, .015], CB, 2, alto=.055, cor2='#7a5038')
    cabeleira(H, [[(x * .02, .320), (x * .10, .322), (x * .19, .265), (x * .235, .165), (x * .225, .04)] for x in (-1, 1)], [.07, .10, .10, .08, .02], CB, 2, alto=.055,
            cor2='#7a5038')
    pelos(H, cv([(-.34, .74), (-.30, .90), (-.14, 1.02), (.14, 1.02), (.30, .90), (.34, .74), (.20, .84), (0, .87), (-.20, .84)], 6), PU, .09, .19, lambda x,
            y: -pi / 2 + x * 1.2, alto=.06, seed=2, cor2=P2)
    # the arms: the axe up, the other hand a claw
    VM = '#a5342a'
    machado(Q.em(.622, .448, .225, .02), z=.022)
    braco(Q, (.535, .370), (.690, .335), (.640, .410), (.110, .098, .070), VM, z=.026, alto=.024, barra=OCRE)
    punho(Q.em(.622, .455, .078, .02), PELE['corada'], braco=-pi / 2 + .45)
    machado(Q.em(.150, .375, .215, .30, True), z=.022); braco(Q, (.265, .360), (.105, .262), (.140, .335), (.110, .098, .070), VM, z=.026, alto=.024, barra=OCRE)
    punho(Q.em(.150, .380, .078, .30, True), PELE['corada'], braco=-pi / 2 + .45)
    for (ex, ey), (px, py) in (((.690, .335), (.640, .410)), ((.105, .262), (.140, .335))):
        a, b = np.array([ex, ey]), np.array([px, py])
        u = (b - a) / np.hypot(*(b - a))
        v_ = np.array([-u[1], u[0]]) * .043
        m_ = b - u * .022
        Q.fio([a * .75 + b * .25, m_], [.104, .098, .084], VM, alto=.024, larg=.04, pontas=(0, 0), roda=.1, escuro=.1)
        faixa_(Q, [m_ - v_ * 1.06, m_ + v_ * 1.06], .030, OCRE, 'zigue', '#2b4f86', sobre=.008)
    # the snow he throws up
    for x, y, r_, v in ((.05, .00, .050, 0), (.17, -.020, .055, 1), (.32, -.025, .050, 0), (.46, -.030, .045, 1), (.76, .00, .050, 1)):
        nuvem(E, x, y, r_, '#f1ece0', bool(v), z=.026, cor2='#a9bcc6')
    return acaba_entalhe(E)


def einherjar():
    """Every night the hall drinks to the dead who are not dead: three men, three horns, the wounds of the day already old scars; the wall is all golden shields."""
    E = goiva('#a8692c', 91, 5, '#5a3016', .20); c = .400
    # the shields of the wall, overlapped, gold
    for x, y, r, g, cs in ((.02, .80, .150, .2, 0), (.40, .845, .150, .0, 0), (.78, .80, .150, .4, 0), (.21, .72, .155, .1, 1), (.59, .72, .155, .5, 1),
            (.00, .53, .150, .3, 1), (.80, .53, .150, .2, 1)):
        S = E.em(x, y, 1, g)
        escudo(S, r, (('#d9a032', '#f6df94'), ('#c98a2c', '#f2cf72'))[cs], 'giro', '#9a6a2a', OURO_, n=8, voltas=.14 if cs else -.14, rebites=14)
        E.tinta(bola(x, y, r * 1.02, n=40), '#5a2c10', .12)
    # the man of the middle, his arms about the two
    X = E.em(c, .372, .222, .03); NE = '#2e211c'
    E.peca(cv([(.20, .36), (.33, .405), (.47, .405), (.60, .36), (.64, .20), (.60, -.03), (.20, -.03), (.16, .20)], 6), '#47663f', z=.010, alto=.020, larg=.05, cai=.3)
    E.dobra([ab([(c + x, .30), (c + x * 1.1, .18), (c + x * .9, .04)], 5) for x in (-.09, -.03, .04, .10)], .026, .012)
    faixa_(E, [(c, .39), (c, .0)], .050, OCRE, 'losango', '#7a2418')
    X.peca(cv([(-.18, .3), (.18, .3), (.20, -.12), (0, -.2), (-.20, -.12)], 4), PELE['media'], alto=.08)
    cabeleira(X, [[(x * .1, 1.0), (x * .38, .85), (x * (.46 + .03 * i), .50), (x * (.46 + .06 * i), .16), (x * (.50 + .08 * i), -.08)] for x in (-1, 1)
            for i in (2, 1, 0)], [.10, .16, .16, .12, .02], NE, 3, alto=.07, cor2='#7a5038')
    q = rosto(X, .0, PELE['media'], NE, olho='#6b8a4a', boca='ri', bigode=0, nariz=1.1, sobr=1.1, arregala=.92, idade=.5, z=.018)
    X.risco(q(ab([(.12, .74), (.17, .64), (.18, .42), (.24, .33)], 6)), [.008, .026, .024, .006], .0014, .75, '#a85a48')
    X.risco([q([(.13 + .05 * i * .3, .47 - .07 * i), (.24, .455 - .07 * i)]) for i in range(2)], .010, .0008, .5, '#a85a48')
    barba_curta(X, q, NE, .16)
    cabeleira(X, [[(x * .015, .322), (x * .10, .335), (x * .20, .300), (x * .27, .225), (x * .33, .250)] for x in (-1, 1)], [.07, .10, .09, .05, .01], NE, 2, alto=.05,
            cor2='#7a5038')
    cabeleira(X, [[(x * .0, .97), (x * .20, .97), (x * .34, .82), (x * .385, .60), (x * .42, .42)] for x in (-1, 1)] + [[(.0, .99), (-.12, 1.05), (-.30, .98),
            (-.42, .78)], [(.02, .99), (.14, 1.05), (.32, .98), (.43, .78)]], [.07, .14, .13, .10, .02], NE, 3, alto=.06, cor2='#7a5038')
    braco(E, (.262, .315), (.268, .085), (.330, .115), (.100, .092, .068), '#47663f', z=.014, alto=.020, barra=OCRE)
    # the two at the sides, one young and red-gold, one grey and broad
    for L_, cor, pe, pl, o, cl, id_, sd in ((E, '#a5342a', PELE['corada'], '#c8662c', '#4a8fc0', '#f0b070', 0., 3),
            (E.em(.80, 0, 1, 0, True), '#2f5f8f', PELE['clara'], '#b5b2a8', '#5f7f8a', '#ffffff', 1., 6)):
        L_.peca(cv([(.215, .330), (.140, .385), (.045, .370), (-.03, .30), (-.05, -.03), (.255, -.03), (.265, .14)], 6), cor, z=.018, alto=.022, larg=.05, cai=.35)
        L_.dobra([ab(P, 5) for P in ([(.06, .25), (.08, .12), (.07, -.02)], [(.15, .20), (.17, .10), (.16, -.02)], [(.215, .22), (.225, .10), (.22, -.02)])], .026, .014)
        faixa_(L_, ab([(-.02, .095), (.12, .080), (.258, .098)], 5), .040, COURO, 'pontos', OURO_, sobre=.006)
        H = L_.em(.112, .345 - .012 * id_, .262, .06)
        H.peca(cv([(-.24, .40), (.12, .20), (.12, -.10), (-.05, -.16), (-.32, -.10)], 5), pe, z=.024, alto=.10)
        cabeleira(H, [[(.02, 1.0), (-.25, .96), (-.45, .72), (-.47 - .02 * i, .36), (-.46 - .05 * i, .0)] for i in (2, 1, 0)], [.10, .17, .18, .15, .02], pl, 3,
                alto=.075, seed=sd, cor2=cl)
        nuca(H, pl, cl)
        perfil(H, pe, pl, olho=o, boca='sorri', bigode=1.1, idade=id_, nariz=.92 + .42 * id_, sobr=1.1, z=.028)
        H.risco(ab([(.14, .47), (.24, .41), (.30, .33)], 5), [.006, .022, .006], .0013, .7, '#a85a48')
        H.risco([[(.18, .47), (.20, .41)], [(.235, .44), (.255, .375)]], .009, .0008, .55, '#a85a48')
        barba_perfil(H, pl, .24 + .30 * id_, .03, 8)
        cabeleira(H, [[(.27, .92), (.10, 1.03), (-.16, .98), (-.34, .80), (-.44, .52)], [(.31, .85), (.16, .95), (-.06, .92), (-.26, .76), (-.38, .44)],
                [(.325, .79), (.22, .86), (.06, .84), (-.10, .72), (-.28, .40)]], [.06, .15, .16, .14, .04], pl, 3, alto=.075, seed=sd, cor2=cl)
        if id_: H.fio(ab([(-.43, .62), (-.12, .72), (.16, .765), (.335, .735)], 6), .055, OURO_, metal=1, asp=.3, alto=.03, sobre=.03)
    # the horns that meet, the mead that leaps
    for L_ in (E.em(.80, 0, 1, 0, True), E):
        braco(L_, (.075, .270), (.262, .275), (.292, .470), (.125, .108, .072), ('#a5342a', '#2f5f8f')[L_ is not E], z=.030, alto=.022, barra=OCRE)
        chifre(L_, [(.180, .725), (.182, .640), (.232, .572), (.305, .580), (.382, .662), (.462, .778)], (.016, .104), faixas=(.42, .66), z=.034 + .008 * (L_ is E), alto=.014, cheio='#fbf1d6')
        for a, b_, r_ in ((.455, .800, .024), (.488, .782, .021), (.478, .815, .017), (.505, .800, .013)): L_.peca(bola(a, b_, r_), '#fbf1d6', z=.046, alto=.010)
        punho(L_.em(.292, .570, .074, -1.10), PELE[('corada', 'clara')[L_ is not E]], braco=-pi / 2 + 1.10 + .05, z=.050)
    # his own cup: a staved mug, the foam over it
    K = E.em(c, .080, .130, .05)
    K.peca([(-.42, 0), (-.36, .92), (.36, .92), (.42, 0)], '#a8743f', z=.026, alto=.14, larg=.3, cai=.4)
    K.risco([[(x, .02), (x * .87, .90)] for x in (-.28, -.14, 0, .14, .28)], .016, .0014, .7)
    [faixa_(K, ab([(-w, y), (0, y - .05), (w, y)], 5), .13, OURO_, None, metal=1, asp=.32, sobre=.03) for y, w in ((.14, .43), (.76, .39))]
    [K.peca(bola(x, y, r), '#fbf1d6', alto=.10, sobre=.02) for x, y, r in ((-.28, .96, .13), (.27, .97, .14), (-.06, 1.02, .16), (.12, 1.08, .11), (-.20, .80, .07))]
    antebraco(E, (.258, .078), (.338, .118), (.086, .070), '#47663f', OCRE, z=.028, dobras=1)
    punho(E.em(.385, .135, .070, .05), PELE['media'], braco=pi + .25)
    for i, (x, y, r) in enumerate(((c, .800, .015), (c - .032, .828, .010), (c + .036, .835, .011), (c + .004, .860, .008), (c - .085, .815, .007),
            (c + .090, .812, .007), (c - .055, .855, .006), (c + .062, .862, .005))):
        E.peca(cv([(x, y + r * 1.5), (x + r * .85, y), (x, y - r), (x - r * .85, y)], 5), ('#fff4d0', '#e8a83a', (x, y + r), r * 2), z=.044, alto=.006, asp=.2,
                larg=r * .8)
    return acaba_entalhe(E)


def escudeira():
    """One of the wall: she looks over the rim, the helm low, the braid on the shield; left and right the others' shields overlap hers. Moss green."""
    E = goiva('#c2bb98', 101, 5, '#7f8a62', .22, frincha='#4a4030')
    # the spears of those behind, and their helms in the mist
    for x, g, y in ((.085, .05, .80), (.165, -.03, .74), (.615, .04, .77), (.700, -.05, .83), (.275, .02, .87), (.535, -.02, .88)):
        E.fio([(x - g * .5, .30), (x, y - .07)], .012, '#8a6a42', z=.003, alto=.004)
        G = E.em(x, y - .075, .085, -g * 1.2)
        G.peca(cv([(0, 1.1), (-.20, .52), (-.09, .08), (.09, .08), (.20, .52)], 5), '#8e989c', z=.004, alto=.08, jeito='folha', larg=.2, asp=.34)
    for x, y in ((.120, .560), (.690, .565)):
        N = E.em(x, y, .155); sg = 1 if x < .4 else -1
        N.peca(cv([(-1.0, -1.7), (-.98, -.55), (-.52, -.12), (.52, -.12), (.98, -.55), (1.0, -1.7)], 6), '#5f5a4a' if sg > 0 else '#6d5642', z=.002, alto=.10, cai=.3)
        N.dobra([ab([(d, -.4), (d * 1.15, -1.5)], 3) for d in (-.6, -.25, .25, .6)], .12, .05)
        N.peca(cv([(-.36, .68), (.36, .68), (.34, .2), (.2, -.1), (-.2, -.1), (-.34, .2)], 5), '#a8876a', z=.003, alto=.05)
        co = '#6b4a34' if x < .4 else '#b98a4a'
        q = rosto(N, .5 if x < .4 else -.5, '#b98f70', co, olho='#5a6a66', boca='grita' if x < .4 else 'seria', z=.004, zanga=.8, olhar=(.02 if x < .4 else -.02, 0))
        barba_longa(N, q, co, .30, n=7); elmo(N, '#7f8a8c', '#59605e', yaw=.5 if x < .4 else -.5)
    escudo(E.em(.790, .300, 1, .5), .245, ('#2f5a80', '#dcc794'), 'raios', '#5a5a58', z=.008, n=6, cai=.3)
    # her shoulders
    malha(E, cv([(.13, .30), (.17, .455), (.30, .515), (.50, .515), (.63, .455), (.67, .30)], 6), .024, '#aab4b8', '#434a4e', z=.012, alto=.018, larg=.05)
    pelos(E, cv([(.205, .455), (.285, .520), (.40, .535), (.515, .520), (.595, .455), (.555, .42), (.40, .46), (.245, .42)], 6), '#7a5236', .030, .058, lambda x,
            y: -pi / 2 + (x - .4) * 4, z=.018, alto=.014, seed=3, cor2='#d9b48a')
    H = E.em(.395, .478, .292, .03); CS = '#a8512a'
    H.peca(cv([(-.17, .2), (.17, .2), (.18, -.1), (-.18, -.1)], 4), PELE['clara'], z=.020, alto=.08)
    cabeleira(H, [[(x * .28, .80), (x * .40, .56), (x * (.43 + .04 * i), .26), (x * (.42 + .07 * i), -.02), (x * (.50 + .06 * i), -.16)] for x in (-1, 1)
            for i in (2, 1, 0)], [.12, .16, .16, .13, .02], CS, 3, alto=.07, cor2='#f0a860')
    q = rosto(H, .10, pele=PELE['clara'], pelo='#7a3a1e', olho='#3f7f9a', mulher=True, boca='seria', arregala=.90, zanga=.8, sobr=1.15, olhar=(-.006, -.004), z=.024)
    H.tinta(q(cv([(-.30, .475), (-.10, .455), (-.10, .425), (-.30, .435)], 3)), '#34567a', .85, .006)
    H.tinta(q(cv([(.30, .475), (.10, .455), (.10, .425), (.30, .435)], 3)), '#34567a', .85, .006)
    H.tinta([q(bola(x * (.14 + .055 * i), .40, .014, n=10)) for x in (-1, 1) for i in range(3)], '#34567a', .85)
    [H.barro(q(bola(x * .19, .40, .06, .05)), .02, .03) for x in (-1, 1)]
    [H.tinta(q(bola(x, y, .008, n=8)), '#b5653f', .6) for x, y in ((-.06, .43), (-.10, .37), (.07, .42), (.11, .365), (.04, .47), (-.035, .48))]
    cabeleira(H, [[(x * .315, .74), (x * .345, .58), (x * .345, .38), (x * .40, .16)] for x in (-1, 1)], [.07, .10, .09, .02], CS, 2, alto=.05, cor2='#f0a860')
    elmo(H, '#aab3b6', '#6b5a3a', yaw=.10, ouro=False)
    # the sword up at her side
    lamina(E.em(.668, .500, .30, -.16), 1.05, .155, '#d3dade', z=.022); punho(E.em(.668, .500, .076, -.16), PELE['clara'], braco=-pi / 2 + .5)
    braco(E, (.575, .455), (.738, .372), (.688, .470), (.125, .105, .066), '#5b6b3f', z=.020, alto=.022, barra=OCRE)
    # her shield: the moss, the cream, the scars of old blows
    S = E.em(.385, .165, 1, .1); escudo(S, .355, ('#4a6b30', '#e6d9b0'), 'giro', '#4a4d4c', '#b5bec2', z=.024, n=6, voltas=.20, rebites=20, cai=.45, alto=.05)
    S.risco([ab([(.10, .17), (.17, .24), (.19, .29)], 4), ab([(-.24, .06), (-.17, .10)], 3), ab([(-.12, -.10), (-.20, -.13)], 3), ab([(.22, -.04), (.27, .02)], 3)],
            [.003, .014, .003], .0028, .85)
    S.ouro(mo.fita(mo.espiral(0, 0, .055, .008, .3, 2.2), .008), alto=.003, sobre=.002)
    escudo(E.em(-.060, .235, 1, .3), .235, ('#a5442c', '#dcc794'), 'quartos', '#5a5a58', z=.034, cai=.3, alto=.05)     # (the next one's shield overlaps hers)
    # (an arrow that came to the wrong house)
    a, b = np.array([.510, .235]), np.array([.690, .330]); u = (b - a) / np.hypot(*(b - a)); v_ = np.array([-u[1], u[0]])
    E.fio([a, b], .0095, '#c79a5e', alto=.006, sobre=.010, cai=.5); E.risco(bola(*a, .010, n=14), .006, .002, .9)
    for i in range(5):
        for k in (-1, 1):
            p0 = b - u * (.012 + .012 * i)
            E.mecha([p0, p0 + v_ * k * .014 + u * .010, p0 + v_ * k * .024 + u * .028], [.009, .010, .002], '#f0e8d4', 1, alto=.003, sobre=.008)
    tranca(E, [(.262, .520), (.242, .430), (.262, .340), (.232, .245)], [.050, .056, .052, .040], CS, fita_=OURO_, alto=.018, cor2='#f0a860')
    return acaba_entalhe(E)


import carta
_grava = carta.grava


def grava_leve(q, base, *k):
    """The files of one picture, a little coarser if they weigh more than they may (230 KB the three)."""
    for c, r in ((84, 84), (82, 80), (80, 76), (78, 70), (74, 62), (70, 56)):
        b = _grava(q, base, c, r)
        if b <= 228 * 1024: break
    return b


carta.grava = grava_leve
FAZ = dict(odin=odin, thor=thor, loki=loki, heimdall=heimdall, freyja=freyja, tyr=tyr, valquiria=valquiria, berserker=berserker, einherjar=einherjar, escudeira=escudeira)
if __name__ == '__main__': banca('nordico', FAZ)
