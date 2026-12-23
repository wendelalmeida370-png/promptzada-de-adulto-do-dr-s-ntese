# figura: beasts modelled in clay for the flat arts — a bas-relief, a mosaic, a painted wall need a horse with its muscles,
# a lion that leaps, a griffin with its wings, seen from the side and as beautiful as the drawing asks. Each is a heap of
# rounded pieces (capsules that taper, ellipsoids, rings) melted one into the other — bones first, then the muscles over
# them —, posed by the angles of its legs, and seen as a depth (for relevo.achata), with the lines a hand adds over it
# (the mane, the reins, the eye) given back as points on the picture.
#   B = cavalo(passo='galope', pescoco=.2);  D, T = B.ver(px, x0, y0, nx, ny)      # depth (−inf where nothing) and which part
# Metres; x forward (the beast looks to the right), y up from the ground, z to the eye.
# The dressed people come from the game's own bodies (relevo.figuras).
import numpy as np
from math import pi, sin, cos, radians, atan2, sqrt

v3 = lambda *a: np.array(a, np.float64)


class Barro:
    """Pieces, melted in order: each with how wide it melts (k) and the name of what it is (tag)."""
    def __init__(self): self.p = []; self.pontos = {}; self.linhas = []

    def cap(self, a, b, ra, rb=None, k=.03, tag='corpo', chato=1.):
        """A tapering capsule from a to b. chato: its thickness toward the eye against its height."""
        self.p.append(('cap', v3(*a), v3(*b), ra, ra if rb is None else rb, k, tag, chato)); return self

    def elip(self, c, r, ang=0., k=.04, tag='corpo'):
        """An ellipsoid (radii along, across, to the eye) turned `ang` in the picture."""
        self.p.append(('elip', v3(*c), v3(*r), ang, 0, k, tag, 1)); return self

    def tira(self, c, r, ang=0., k=.02):
        """A hollow pressed into what is there."""
        self.p.append(('fora', v3(*c), v3(*r), ang, 0, k, '', 1)); return self

    def anel(self, c, R, r, k=.004, tag='roda', chato=1.):
        """A ring that faces the eye."""
        self.p.append(('anel', v3(*c), R, r, 0, k, tag, chato)); return self

    def fio(self, pts, r, k=.008, tag='crina', chato=1.):
        """A cord along points, r at each (a number or a list)."""
        pts = np.asarray(pts, float); rr = np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, np.size(r)), np.atleast_1d(r))
        for a, b, ra, rb in zip(pts[:-1], pts[1:], rr[:-1], rr[1:]): self.cap(a, b, ra, rb, k, tag, chato)
        return self

    def junta(self, B, dx=0, dy=0, dz=0, e=1., vira=0.):
        """Another heap set in this one, moved, sized, turned in the picture."""
        c, s = cos(vira), sin(vira); g = lambda q: v3(dx + e * (q[0] * c - q[1] * s), dy + e * (q[0] * s + q[1] * c), dz + e * q[2])
        for q in B.p:
            if q[0] == 'cap': self.p.append(('cap', g(q[1]), g(q[2]), q[3] * e, q[4] * e, q[5] * e, q[6], q[7]))
            elif q[0] == 'anel': self.p.append(('anel', g(q[1]), q[2] * e, q[3] * e, 0, q[5] * e, q[6], q[7]))
            else: self.p.append((q[0], g(q[1]), q[2] * e, q[3] + vira, 0, q[5] * e, q[6], 1))
        for n, q in B.pontos.items(): self.pontos[n] = g(q)
        return self

    def _caixa(self, q):
        if q[0] == 'cap': r = max(q[3], q[4]) * max(1, q[7]) + q[5]; return np.minimum(q[1], q[2]) - r, np.maximum(q[1], q[2]) + r
        r = (q[2] + q[3]) if q[0] == 'anel' else float(np.max(q[2])); return q[1] - r - q[5], q[1] + r + q[5]

    def _dist(self, X, Y, Z, ps):
        d = np.full(X.shape, 1e3, np.float32); t = np.zeros(X.shape, np.int16)
        for i in ps:
            q = self.p[i]; k = q[5]
            if q[0] == 'cap':
                a, b, ra, rb, ch = q[1], q[2], q[3], q[4], q[7]; ba = b - a; L = float(ba @ ba) + 1e-12; px, py, pz = X - a[0], Y - a[1], (Z - a[2]); u = np.clip((px * ba[0] + py * ba[1] + pz * ba[2]) / L, 0, 1); dx, dy, dz = px - u * ba[0], py - u * ba[1], (pz - u * ba[2]) / ch; e = np.sqrt(dx * dx + dy * dy + dz * dz) - (ra + (rb - ra) * u); e = e * min(1, ch)
            elif q[0] == 'anel':
                px, py, pz = X - q[1][0], Y - q[1][1], (Z - q[1][2]) / q[7]; e = (np.sqrt((np.sqrt(px * px + py * py) - q[2]) ** 2 + pz * pz) - q[3]) * min(1, q[7])
            else:
                c, s = cos(q[3]), sin(q[3]); px, py, pz = X - q[1][0], Y - q[1][1], Z - q[1][2]; r = q[2]; x, y = (px * c + py * s), (-px * s + py * c); k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (pz / r[2]) ** 2); k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (pz / r[2] ** 2) ** 2); e = k0 * (k0 - 1) / np.maximum(k1, 1e-9)
            e = e.astype(np.float32)
            if q[0] == 'fora': h = np.maximum(k - np.abs(d + e), 0) / k; d = np.maximum(d, -e) + h * h * k * .25; continue
            t = np.where(e < d, i, t); h = np.maximum(k - np.abs(d - e), 0) / k; d = np.minimum(d, e) - h * h * k * .25
        return d, t

    def ver(self, px, x0, y0, nx, ny, passos=46, lado=40):
        """Seen along −z: the depth of the first thing met in each pixel (row 0 the top), and the index of its piece."""
        D = np.full((ny, nx), -np.inf, np.float32); T = np.full((ny, nx), -1, np.int16); C = [self._caixa(q) for q in self.p]; lo = np.array([c[0] for c in C]); hi = np.array([c[1] for c in C])
        for j in range(0, ny, lado):
            for i in range(0, nx, lado):
                xs = x0 + (np.arange(i, min(i + lado, nx)) + .5) / px; ys = y0 + (ny - np.arange(j, min(j + lado, ny)) - .5) / px
                ps = np.where((lo[:, 0] < xs[-1]) & (hi[:, 0] > xs[0]) & (lo[:, 1] < ys[0]) & (hi[:, 1] > ys[-1]))[0]
                if not len(ps): continue
                X, Y = np.meshgrid(xs, ys); X, Y = X.ravel().astype(np.float32), Y.ravel().astype(np.float32); zt, zb = hi[ps, 2].max() + .01, lo[ps, 2].min(); Z = np.full(X.shape, zt, np.float32); viva = np.arange(len(X)); d = t = None; out = np.zeros(len(X), bool); tg = np.zeros(len(X), np.int16)
                for s in range(passos):
                    d, t = self._dist(X[viva], Y[viva], Z[viva], ps); bate = d < .0012; out[viva[bate]] = True; tg[viva[bate]] = t[bate]; Z[viva] -= np.maximum(d, .0008) * .92; fica = ~bate & (Z[viva] > zb); viva = viva[fica]
                    if not len(viva): break
                for s in range(2):   # (from where it was caught onto the clay itself: without this a round thing shows terraces, like a map's contour lines)
                    if out.any(): Z[out] -= self._dist(X[out], Y[out], Z[out], ps)[0]
                sh = (len(ys), len(xs)); D[j:j + sh[0], i:i + sh[1]] = np.where(out, Z, -np.inf).reshape(sh); T[j:j + sh[0], i:i + sh[1]] = np.where(out, tg, -1).reshape(sh)
        return D, T

    def tags(self, T):
        """The index picture as names' numbers: { name: mask }."""
        nomes = [q[6] for q in self.p]; u = sorted(set(nomes)); lut = np.array([u.index(n) for n in nomes] + [-1]); I = lut[T]; return {n: I == i for i, n in enumerate(u)}


R = lambda p, a, l: (p[0] + l * sin(a), p[1] - l * cos(a))   # (a bone from p, l long, a from straight down, + forward)


def _cachos(B, base, n, comp, r, cai, onda=.35, z=0., seed=1, tag='crina', abre=0., k=.006, seg=7):
    """Locks of hair: n strands from along a line, each falling and curling its own way. cai: the angle each starts at, and what it turns by."""
    g = np.random.default_rng(seed); base = np.asarray(base, float)
    for i in range(n):
        f = (i + .5) / n; q = f * (len(base) - 1); j = min(int(q), len(base) - 2); p = base[j] + (base[j + 1] - base[j]) * (q - j); a = cai[0] + (cai[1] - cai[0]) * f + g.normal(0, .10); L = comp * (np.interp(f, np.linspace(0, 1, len(abre)), abre) if np.ndim(abre) else 1) * g.uniform(.85, 1.15); fase = g.uniform(0, 6); P = [np.array([p[0], p[1], z + g.uniform(-.012, .012)])]
        for s in range(seg): b = a + onda * sin(fase + s * 1.15) * (.4 + s / seg) + cai[2] * s / seg; P.append(P[-1] + np.array([cos(b) * L / seg, sin(b) * L / seg, .006 * sin(fase + s * 1.7)]))
        B.fio(P, [r * .8, r * 1.15, r, r * .7, r * .18], k, tag)


# ------------------------------ the horse ------------------------------
# (legs: near fore, far fore, near hind, far hind — the angles of each bone from straight down, degrees, + forward: upper arm/thigh,
# forearm/gaskin, cannon, pastern)
PASSOS = {
    'parado':  dict(ergue=0, pf=((-54, 0, 0, 34), (-50, 6, 2, 34)), ph=((26, -36, 2, 38), (18, -44, -2, 34))),
    'passo':   dict(ergue=2, pf=((-40, 62, -34, -10), (-58, -8, -12, 20)), ph=((40, -14, 16, 44), (8, -52, -20, 6))),
    'trote':   dict(ergue=5, pf=((-34, 74, -42, -40), (-60, -14, -22, 6)), ph=((8, -56, -30, -6), (46, -18, 18, 44))),
    'galope':  dict(ergue=11, pf=((-26, 78, -36, -58), (-34, 52, -64, -88)), ph=((44, -28, 14, 46), (26, -46, -8, 24))),
    'canter':  dict(ergue=14, pf=((-30, 64, -58, -84), (-22, 88, -8, -30)), ph=((30, -44, -2, 30), (50, -20, 22, 52))),
    'solto':   dict(ergue=4, pf=((-22, 72, 58, 66), (-30, 58, 40, 50)), ph=((-6, -62, -44, -36), (4, -54, -32, -20))),
    'empina':  dict(ergue=34, pf=((-14, 76, -34, -66), (-24, 52, -66, -92)), ph=((52, -22, 26, 54), (38, -34, 14, 40))),
    'escoice': dict(ergue=20, pf=((-34, 60, -80, -110), (-20, 92, -20, -50)), ph=((36, -36, 8, 40), (54, -14, 28, 56))),
}


def cavalo(passo='galope', pescoco=0., cabeca=0., crina='solta', cauda=.5, seed=1, ergue=None, perto=1., orelha=0., boca=.35, gordo=1.):
    """A horse of the small deep-chested kind. pescoco: the neck raised (+) or stretched (−), radians; cabeca: the chin tucked (−) or thrown up (+)."""
    q = PASSOS[passo] if isinstance(passo, str) else passo; B = Barro(); e = radians(q['ergue'] if ergue is None else ergue); eixo = (-.50, 1.10); g = gordo
    def r2(x, y): dx, dy = x - eixo[0], y - eixo[1]; return eixo[0] + dx * cos(e) - dy * sin(e), eixo[1] + dx * sin(e) + dy * cos(e)
    P = lambda x, y, z=0.: v3(*r2(x, y), z); an = lambda a: a + e
    # the far legs, under everything
    H, S = (-.53, 1.13), (.50, 1.03)
    def tras(ang, z, k0=.05, tag='perna'):
        a = [radians(t) for t in ang]; h = r2(*H); st = R(h, a[0] + e * .55, .355); hk = R(st, a[1], .405); f = R(hk, a[2], .315); c = R(f, a[3], .125); w = lambda p, d=0.: (p[0], p[1], z + d)
        B.elip((*(np.array(h) * .55 + np.array(st) * .45), z), (.25, .155 * g, .115), atan2(h[1] - st[1], h[0] - st[0]), k0, tag)               # the thigh
        B.elip((h[0] * .72 + st[0] * .28 - .075, h[1] * .72 + st[1] * .28 - .02, z - .01), (.20, .10, .09), atan2(h[1] - st[1], h[0] - st[0]) - .25, .03, tag)  # its back muscle
        B.elip(w(st, .015), (.075, .075, .075), 0, .04, tag); B.cap(w(st), w(hk), .100 * g, .040, .03, tag); m = np.array(st) * .72 + np.array(hk) * .28; n = np.array([-(hk[1] - st[1]), hk[0] - st[0]]); n = n / np.hypot(*n); s_ = -1 if n[0] > 0 else 1
        B.elip((m[0] + n[0] * s_ * .035, m[1] + n[1] * s_ * .035, z + .008), (.155, .072, .062), atan2(st[1] - hk[1], st[0] - hk[0]), .025, tag)   # the gaskin's belly
        t = np.array(st) + (np.array(st) - np.array(hk)) * -.55; B.cap((t[0] + n[0] * s_ * .055, t[1] + n[1] * s_ * .055, z), (hk[0] + n[0] * s_ * .048, hk[1] + n[1] * s_ * .048, z), .014, .017, .018, tag)  # the hamstring to the point of the hock
        B.elip(w(hk), (.050, .046, .040), 0, .018, tag); B.elip((hk[0] + n[0] * s_ * .045, hk[1] + n[1] * s_ * .045, z), (.026, .026, .022), 0, .018, tag); _pe(hk, f, c, a, z, tag); return st, hk, f
    def frente(ang, z, k0=.05, tag='perna'):
        a = [radians(t) for t in ang]; s0 = r2(S[0] + .02 * sin(a[0] + .9), S[1]); el = R(s0, a[0] + e * .7, .265); kn = R(el, a[1], .385); f = R(kn, a[2], .25); c = R(f, a[3], .12); w = lambda p, d=0.: (p[0], p[1], z + d)
        B.cap(w(s0), w(el), .105 * g, .085, k0, tag); B.elip((*(np.array(s0) * .35 + np.array(el) * .65 + np.array([-.055, .055])), z), (.15, .085, .075), atan2(s0[1] - el[1], s0[0] - el[0]) + .55, .03, tag)  # the triceps
        B.cap(w(el), w(kn), .092 * g, .041, .03, tag); m = np.array(el) * .74 + np.array(kn) * .26; n = np.array([-(kn[1] - el[1]), kn[0] - el[0]]); n = n / np.hypot(*n); s_ = 1 if n[0] > 0 else -1
        B.elip((m[0] + n[0] * s_ * .028, m[1] + n[1] * s_ * .028, z + .01), (.12, .052, .05), atan2(el[1] - kn[1], el[0] - kn[0]), .02, tag); B.elip((*(np.array(kn) + n * s_ * .008), z), (.050, .044, .040), 0, .015, tag); _pe(kn, f, c, a, z, tag); return el, kn, f
    def _pe(k, f, c, a, z, tag):
        d = np.array(f) - np.array(k); d /= np.hypot(*d); n = np.array([-d[1], d[0]]); s_ = -1 if n[0] > 0 else 1
        B.cap((*k, z), (*f, z), .031, .028, .012, tag); B.cap((k[0] + n[0] * s_ * .026, k[1] + n[1] * s_ * .026, z), (f[0] + n[0] * s_ * .026, f[1] + n[1] * s_ * .026, z), .012, .014, .008, tag); B.elip((*f, z), (.040, .038, .034), 0, .014, tag); B.cap((*f, z), (*c, z), .031, .034, .012, tag)
        u = np.array([sin(a[3]), -cos(a[3])]); m = np.array([u[1], -u[0]]); m = m if m[0] * 1 > 0 or abs(m[0]) < .2 and m[1] > 0 else m; b = np.array(c) + u * .035; B.cap((*b, z), (*(b + u * .030), z), .040, .050, .004, 'casco')
        for t in (-.022, .022): B.cap((*(b + u * .050 + np.array([-u[1], u[0]]) * t * 1.6), z), (*(b + u * .056 - np.array([-u[1], u[0]]) * t), z), .024, .025, .010, 'casco')
    tras(q['ph'][1], -.13); frente(q['pf'][1], -.12)
    # the tail, behind the rump
    rz = P(-.76, 1.33); L = .92
    tb = [rz + v3(0, .01, 0), rz + v3(-.05, .02, 0), rz + v3(-.09, -.02, 0)]; B.cap(rz + v3(.05, .0, 0), tb[1], .045, .04, .03, 'cauda')
    ct = [tb[2], tb[2] + v3(-.12 - .10 * cauda, -.02 + .05 * cauda, 0), tb[2] + v3(-.24 - .16 * cauda, -.20 + .10 * cauda, 0), tb[2] + v3(-.28 - .26 * cauda, -.46 + .16 * cauda, 0)]; B.fio(ct, [.045, .062, .060, .03], .03, 'cauda', .7)
    _cachos(B, [tb[1], tb[2], ct[1]], 15, L, .019, (pi * (.98 - .16 * cauda), pi * (1.16 - .10 * cauda), pi * .36 * (1.2 - cauda * .55)), .30, .03, seed + 40, 'cauda', (1.05, 1, .9, .8), .007, 9)
    # the trunk
    B.elip(P(-.02, 1.10), (.50, .275 * g, .245 * g), e, .06); B.elip(P(.27, 1.08), (.30, .325 * g, .235), e - .1, .10); B.elip(P(-.46, 1.17), (.315, .255 * g, .235), e - .16, .10); B.cap(P(.30, 1.33), P(-.40, 1.32), .10, .115, .08, 'corpo'); B.elip(P(.33, 1.38), (.13, .075, .06), e - .25, .06)
    B.elip(P(.53, 1.10), (.135, .20 * g, .16), e + .25, .06); B.elip(P(-.66, 1.18), (.14, .16, .14), e, .05)
    B.tira(P(-.225, .97, .292), (.19, .07, .052), e + 1.05, .10)                                                       # the hollow of the flank
    for i in range(6): x = .10 - i * .055; B.tira(P(x, 1.02 - .012 * i, .268 - abs(i - 2) * .004), (.13, .009, .016), e + pi / 2 + .22, .02)  # the ribs, barely
    # the neck and the head
    n0 = P(.42, 1.24); a = e * .75 + radians(52) + pescoco; n1 = n0 + v3(cos(a), sin(a), 0) * .28; b = a - .16 - pescoco * .3; n2 = n1 + v3(cos(b), sin(b), 0) * .22; c = b - .50; n3 = n2 + v3(cos(c), sin(c), 0) * .16
    B.cap(P(.36, 1.18), n0 + (n1 - n0) * .3, .25 * g, .225 * g, .10, 'corpo', .70); B.cap(n0 + (n1 - n0) * .2, n1, .22 * g, .175 * g, .08, 'pescoco', .62); B.cap(n1, n2, .175 * g, .132, .06, 'pescoco', .68); B.cap(n2, n3, .132, .100, .05, 'pescoco', .72)
    B.cap(P(.46, 1.02, .05), n2 + v3(.055, -.06, .055), .055, .026, .03, 'pescoco'); B.tira((n1 * .7 + n2 * .3) + v3(.045, -.045, .150), (.24, .026, .030), a + .02, .06)   # the great muscle of the neck, the furrow of the vein
    h = c - radians(76) + cabeca; u = v3(cos(h), sin(h), 0); w = v3(-u[1], u[0], 0); p0 = n3 + v3(.012, .0, 0); at = lambda s, t, z=0.: p0 + u * s + w * t + v3(0, 0, z)
    B.elip(at(.045, .0), (.105, .090, .068), h, .04, 'cabeca'); B.elip(at(.10, -.050), (.115, .088, .060), h - .15, .03, 'cabeca'); B.cap(at(.10, .020), at(.40, .006), .070, .048, .03, 'cabeca', .82); B.elip(at(.425, -.004), (.066, .054, .046), h, .025, 'cabeca')
    B.cap(at(.16, -.060), at(.40, -.052), .038, .026, .02, 'cabeca', .8); B.elip(at(.425, -.052 - .018 * boca), (.034, .022, .030), h, .012, 'cabeca'); B.cap(at(.12, .030, .046), at(.34, .012, .040), .020, .014, .02, 'cabeca')  # the jaw, the lip, the bone under the eye
    B.tira(at(.40, -.034 - .006 * boca, .045), (.070, .006 + .012 * boca, .03), h, .008); B.tira(at(.452, .012, .040), (.018, .013, .018), h + .6, .008)      # the mouth, the nostril
    B.elip(at(.448, .026, .034), (.022, .010, .012), h + .5, .008, 'cabeca'); B.tira(at(.135, .022, .070), (.036, .024, .012), h, .010); B.elip(at(.135, .022, .056), (.021, .017, .016), h, .003, 'olho'); B.cap(at(.10, .044, .058), at(.165, .040, .058), .011, .010, .008, 'cabeca')  # the eye in its socket, the brow
    for z, d in ((-.045, .02), (.045, 0)): t = at(-.015, .062 + d, z); o = h + pi / 2 + .28 - orelha; B.cap(t, t + v3(cos(o), sin(o), 0) * .10, .026, .008, .012, 'orelha', .7)
    # the near legs, over the trunk; the shoulder blade
    B.elip(P(.37, 1.16, .165), (.215, .100, .070), e - radians(52), .05); B.elip(P(.47, 1.12, .15), (.17, .062, .065), e - radians(58), .03)
    lh = tras(q['ph'][0], .135, .055); lf = frente(q['pf'][0], .125, .05)
    # the mane
    crista = [n3 + v3(cos(c + pi / 2), sin(c + pi / 2), 0) * .098, n2 + v3(cos((b + c) / 2 + pi / 2), sin((b + c) / 2 + pi / 2), 0) * .130, n1 + v3(cos((a + b) / 2 + pi / 2), sin((a + b) / 2 + pi / 2), 0) * .168, n0 + v3(cos(a + pi / 2), sin(a + pi / 2), 0) * .20]
    if crina == 'solta': _cachos(B, crista, 17, .20, .0165, (pi * .78, pi * .92, pi * .22), .42, .045, seed + 7, 'crina', (.62, .9, 1.05, 1.0), .006, 6)
    else: _cachos(B, crista, 26, .085, .013, (pi / 2 + c * .4, pi / 2 + a * .5, 0), .10, .03, seed + 7, 'crina', (.7, 1, 1.05, .8), .005, 3)  # (cut short, standing up)
    _cachos(B, [at(-.03, .085), at(.01, .088)], 5, .13, .013, (h + .35, h + .1, -.3), .3, .02, seed + 9, 'crina', 0, .005, 5)              # the forelock
    B.pontos.update(boca=at(.375, -.036, .05), nuca=at(-.01, .05, .05), queixo=at(.30, -.07, .04), focinho=at(.33, .05, .04), testa=at(.08, .075, .04), cernelha=P(.30, 1.43), dorso=P(-.02, 1.375), sela=P(.05, 1.36), peito=P(.60, 1.12, .12), barriga=P(.1, .80, .2), garupa=P(-.55, 1.40), jugo=n0 + v3(cos(a + pi / 2), sin(a + pi / 2), 0) * .18)
    for i, n in enumerate(crista): B.pontos['crista%d' % i] = n
    B.eixo = e; return B


# ------------------------------ the great cats: the lion, and the griffin (a lion's body, an eagle's head and wings) ------------------------------
# (legs: near fore, far fore, near hind, far hind — upper bone, forearm/gaskin, foot, paw: degrees from straight down, + forward)
FELINO = {
    'anda':   dict(ergue=2, pf=((-22, 26, 4, 78), (-44, -10, -26, 40)), ph=((30, -46, 24, 80), (6, -58, -14, 40))),
    'pata':   dict(ergue=3, pf=((14, 78, 96, 150), (-30, 6, 2, 80)), ph=((26, -46, 16, 80), (10, -52, 4, 80))),
    'salto':  dict(ergue=38, pf=((44, 92, 84, 120), (10, 118, 110, 140)), ph=((52, -34, 20, 82), (24, -48, -2, 80))),
    'corre':  dict(ergue=8, pf=((30, 74, 66, 100), (6, 60, 52, 90)), ph=((-10, -66, -50, -10), (6, -56, -36, 0))),
    'senta':  dict(ergue=44, pf=((-34, -6, -2, 78), (-40, -2, 4, 80)), ph=((96, -52, 78, 88), (90, -56, 74, 88))),
}


# what a draughtsman puts inside the trunk (in its own metres, before it rises): the blade and the arm's root, the ribs, the flank, the thigh's front
FELINO_LINHAS = [([(.13, .97), (.20, 1.00), (.29, .97), (.37, .88), (.40, .77)], 1.3), ([(.17, .87), (.24, .80), (.30, .75), (.34, .66)], .9), ([(.09, .90), (.05, .80), (.07, .70)], .8), ([(.00, .90), (-.045, .80), (-.03, .705)], .8), ([(-.09, .89), (-.14, .80), (-.13, .725)], .7), ([(-.185, .87), (-.225, .80), (-.22, .75)], .6), ([(-.42, 1.00), (-.31, .93), (-.255, .82), (-.26, .72)], 1.2), ([(-.62, .98), (-.56, .90), (-.54, .82)], .7)]


def felino(passo='salto', cabeca='leao', asas=None, boca=.6, olha=0., pescoco=0., cauda=1, seed=1, ergue=None, gordo=1., desenhada=False, borla=True):
    """A lion ('leao') or a griffin ('grifo'). asas: how the wings stand — 'alta' (raised, the tips curling forward), None. olha: the head up (+) or down."""
    q = FELINO[passo] if isinstance(passo, str) else passo; B = Barro(); e = radians(q['ergue'] if ergue is None else ergue); eixo = (-.46, .86); g = gordo
    def r2(x, y): dx, dy = x - eixo[0], y - eixo[1]; return eixo[0] + dx * cos(e) - dy * sin(e), eixo[1] + dx * sin(e) + dy * cos(e)
    P = lambda x, y, z=0.: v3(*r2(x, y), z)
    def pata(a, ang, z, tag, esc=1.):
        """The broad paw with its toes and claws."""
        u = np.array([sin(ang), -cos(ang)]); n = np.array([-u[1], u[0]]); n = n if n[1] > 0 else -n; b = np.array(a) + u * .055 * esc; B.elip((*b, z), (.095 * esc, .052 * esc, .062), atan2(u[1], u[0]), .02, tag)
        for i, t in enumerate((-.030, -.006, .020, .044)): c = np.array(a) + u * (.125 - .012 * abs(i - 1.3)) * esc + n * (-.012 + .004 * i); B.elip((c[0] + n[0] * t * .35, c[1] + n[1] * t * .35, z + t * 1.2), (.034, .026, .020), atan2(u[1], u[0]), .008, tag); d = c + u * .036 - n * .012; B.cap((*(c + u * .02), z + t * 1.25), (*d, z + t * 1.3), .008, .003, .002, 'garra')
    def tras(ang, z, k0, tag='perna'):
        a = [radians(t) for t in ang]; h = r2(-.50, .84); st = R(h, a[0] + e * .5, .33); hk = R(st, a[1], .345); f = R(hk, a[2], .205); w = lambda p, d=0.: (p[0], p[1], z + d); m = np.array(st) * .68 + np.array(hk) * .32; n = np.array([-(hk[1] - st[1]), hk[0] - st[0]]); n /= np.hypot(*n); s_ = -1 if n[0] > 0 else 1
        B.elip((*(np.array(h) * .52 + np.array(st) * .48), z), (.235 * g, .155 * g, .095), atan2(h[1] - st[1], h[0] - st[0]), k0, tag); B.cap(w(st), w(hk), .082 * g, .040, .03, tag); B.elip((m[0] + n[0] * s_ * .030, m[1] + n[1] * s_ * .030, z + .006), (.115, .054, .05), atan2(st[1] - hk[1], st[0] - hk[0]), .02, tag); B.elip(w(st, .01), (.07, .066, .06), 0, .03, tag)
        B.cap((*(m + n * s_ * .07), z), (hk[0] + n[0] * s_ * .036, hk[1] + n[1] * s_ * .036, z), .012, .016, .016, tag); B.elip(w(hk), (.046, .042, .038), 0, .015, tag); B.cap(w(hk), w(f), .046, .048, .015, tag); pata(f, a[3], z, tag, 1.14); return st, hk, f
    def frente(ang, z, k0, tag='perna'):
        a = [radians(t) for t in ang]; s0 = r2(.34, .84); el = R(s0, a[0] + e * .7, .285); wr = R(el, a[1], .295); f = R(wr, a[2], .10); w = lambda p, d=0.: (p[0], p[1], z + d); m = np.array(el) * .72 + np.array(wr) * .28
        B.cap(w(s0), w(el), .105 * g, .080, k0, tag); B.elip((*(np.array(s0) * .4 + np.array(el) * .6), z + .01), (.145, .088 * g, .07), atan2(s0[1] - el[1], s0[0] - el[0]), .03, tag); B.elip(w(el), (.062, .060, .055), 0, .02, tag); B.cap(w(el), w(wr), .076 * g, .050, .03, tag); B.elip(w(m, .012), (.10, .058, .05), atan2(el[1] - wr[1], el[0] - wr[0]), .02, tag); B.cap(w(wr), w(f), .050, .050, .015, tag); pata(f, a[3], z, tag, 1.12); return el, wr, f
    tras(q['ph'][1], -.115, .05); frente(q['pf'][1], -.115, .05)
    # the tail: a long S, a tuft of flame at its end
    t0 = P(-.70, .98); S_ = [(0, 0), (-.16, .02), (-.30, -.10), (-.40, -.02), (-.42, .20), (-.32, .38), (-.36, .54)] if cauda == 1 else [(0, 0), (-.14, -.08), (-.22, -.28), (-.34, -.40), (-.52, -.36), (-.60, -.18)] if cauda == 2 else [(0, 0), (-.11, .00), (-.20, .08), (-.21, .24), (-.12, .37), (-.09, .52), (-.16, .66)]
    import motivos as mo
    C = mo.curva([(t0[0] + x, t0[1] + y) for x, y in S_], 6); C3 = [(x, y, 0) for x, y in C]; B.fio(C3, [.040, .027, .022, .019], .02, 'corpo'); fim = np.array(C3[-1]); d = fim - np.array(C3[-3]); da = atan2(d[1], d[0]); borla and _cachos(B, [fim[:2] - d[:2] * 2.2, fim[:2] + d[:2] * .2], 7, .17, .018, (da + .75, da - .75, .35), .3, 0, seed + 3, 'juba', 0, .010, 5)
    # the trunk: the deep chest, the drawn belly
    B.elip(P(-.06, .84), (.44, .165 * g, .155), e, .06); B.elip(P(.24, .80), (.27, .245 * g, .195), e - .12, .09); B.elip(P(-.48, .86), (.25, .195 * g, .165), e - .1, .07); B.cap(P(.26, 1.00), P(-.42, 1.00), .072, .075, .07, 'corpo'); B.elip(P(.44, .78), (.13, .19 * g, .145), e + .2, .06)
    for i in range(5): B.tira(P(.12 - i * .058, .76 - .004 * i, .202 - abs(i - 1) * .006), (.105, .011, .018), e + pi / 2 + .28, .022)
    B.tira(P(-.235, .74, .185), (.13, .045, .034), e + 1.1, .08)
    B.elip(P(.31, .90, .15), (.19, .105, .060), e - radians(56), .04)                       # the blade
    if asas: _asas(B, P(.16, 1.00, .10), e, asas, seed, perto=False)
    n0 = P(.40, .96); a = e * .55 + radians(38 if cabeca == 'leao' else 62) + pescoco; n1 = n0 + v3(cos(a), sin(a), 0) * (.24 if cabeca == 'leao' else .34); B.cap(P(.30, .88), n0, .20 * g, .175, .08, 'corpo', .8); h = olha + (e * .12 if cabeca == 'leao' else 0); u = v3(cos(h), sin(h), 0); w = v3(-u[1], u[0], 0)
    if desenhada:  # (the neck only: feras.py draws the head, at B.pontos['cab'], turned by B.cab)
        B.cap(n0, n1, .175 if cabeca == 'leao' else .125, .120 if cabeca == 'leao' else .070, .06, 'corpo', .8); p0 = n1 + v3(.05, .03, 0); at = lambda s, t, z=0.: p0 + u * s + w * t + v3(0, 0, z)
    elif cabeca == 'leao':
        B.cap(n0, n1, .175, .135, .06, 'corpo', .8); p0 = n1 + v3(.05, .03, 0); at = lambda s, t, z=0.: p0 + u * s + w * t + v3(0, 0, z)
        ini = len(B.p); B.elip(at(.02, .02), (.150, .128, .115), h, .04, 'cara'); B.elip(at(.10, .050), (.095, .062, .075), h - .35, .03, 'cara'); B.cap(at(.11, .004), at(.200, -.012), .084, .080, .03, 'cara', .85); B.elip(at(.215, -.020, .012), (.056, .060, .056), h, .02, 'cara'); B.elip(at(.05, -.045, .06), (.095, .060, .045), h - .3, .03, 'cara')  # skull, brow, muzzle, lip, cheek
        j = h - .16 - .50 * boca; ju = v3(cos(j), sin(j), 0); jw = v3(-ju[1], ju[0], 0); jp = at(.055, -.070); B.cap(jp, jp + ju * .175, .044, .034, .02, 'cara', .9); B.elip(jp + ju * .185 + jw * -.004, (.034, .032, .034), j, .015, 'cara')
        if boca > .2:
            for s_ in (.0, 1): B.cap(at(.245 - s_ * .035, -.050, .030), at(.250 - s_ * .035, -.092 + s_ * .016, .030), .0095, .003, .002, 'dente')
            B.cap(jp + ju * .165 + jw * .026 + v3(0, 0, .024), jp + ju * .172 + jw * .062 + v3(0, 0, .024), .009, .003, .002, 'dente'); B.cap(jp + ju * .05 + jw * .035, jp + ju * .15 + jw * .034, .024, .016, .006, 'lingua', .6)
        B.elip(at(.268, .024, .0), (.026, .019, .036), h - .5, .006, 'nariz'); B.tira(at(.125, .030, .092), (.040, .024, .014), h - .25, .012); B.elip(at(.125, .030, .078), (.023, .018, .015), h - .2, .003, 'olho'); B.cap(at(.095, .058, .070), at(.165, .040, .066), .013, .010, .010, 'cara')
        for k in range(3): B.tira(at(.225 + k * .013, -.018 - k * .010, .070), (.022, .0035, .010), h - .2, .004)
        # the mane: tiers of flames, from the withers to the face, each lying over the one behind it; and a crown round the face
        g_ = np.random.default_rng(seed * 7 + 5); K = 1.24; nz = lambda q: q / np.hypot(*q[:2])
        def mecha(O, t, L, r_, vira, z1=-.05):
            Q = [O]
            for s in range(7): b = t + vira * (s / 6) ** 1.2 + .34 * sin(s * 1.15 + g_.uniform(-.25, .25)); Q.append(Q[-1] + v3(cos(b), sin(b), z1 * s / 7) * L / 7)
            B.fio(Q, [r_ * .8, r_ * 1.1, r_ * 1.05, r_ * .8, r_ * .15], .009, 'juba')
        c0 = at(-.03, -.01); base = P(.30, .90); eixo_ = nz(c0 - base); tr = atan2(-eixo_[1], -eixo_[0]); lado = v3(-eixo_[1], eixo_[0], 0)
        for k in range(6):
            f = k / 5; C_ = base + (c0 - base) * f; raio = .235 - .03 * f; m = 10
            for i in range(m):
                v = -1 + 2 * (i + .5 * (k % 2) + .25) / m; O = C_ + lado * v * raio + v3(0, 0, .185 * sqrt(max(0, 1 - v * v)) * (1 - .15 * f) + .035); mecha(O, tr - v * 1.05, .215 * g_.uniform(.88, 1.15) * (1 + .15 * abs(v)), .027, v * .55 + g_.uniform(-.15, .15), -.10)
        for i in range(15): f = (i + .5) / 15; t = h + radians(72) + f * radians(236); O = c0 + v3(cos(t) * .115, sin(t) * .125, .10); mecha(O, t, .150 * g_.uniform(.9, 1.12), .023, .7 * (-1 if t > h + pi * 1.02 else 1), -.04)
        for x, y, z in ((-.005, .125, .075),): B.elip(at(x, y, z), (.036, .042, .018), h + .3, .008, 'cara'); B.tira(at(x + .004, y + .004, z + .022), (.022, .027, .014), h + .3, .006)
        for i in range(ini, len(B.p)):  # (a lion's head is great)
            t = B.p[i]; m = lambda c: p0 + (c - p0) * K
            if t[6] != 'juba': B.p[i] = ('cap', m(t[1]), m(t[2]), t[3] * K, t[4] * K, t[5] * K, t[6], t[7]) if t[0] == 'cap' else (t[0], m(t[1]), t[2] * K, t[3], 0, t[5] * K, t[6], 1)
    else:
        B.cap(n0, n1, .155, .105, .06, 'pescoco', .8); p0 = n1 + v3(.035, .02, 0); at = lambda s, t, z=0.: p0 + u * s + w * t + v3(0, 0, z)
        B.elip(at(.0, .0), (.125, .105, .090), h, .03, 'pescoco'); B.elip(at(.075, .022), (.08, .060, .062), h - .2, .02, 'pescoco'); bico = [at(.09, .012), at(.17, .020), at(.235, .000), at(.268, -.048), at(.258, -.085)]; B.fio(bico, [.058, .050, .038, .020, .006], .012, 'bico', .75)
        B.fio([at(.075, -.048), at(.145, -.062 - .035 * boca), at(.205, -.070 - .055 * boca)], [.036, .026, .008], .012, 'bico', .75); B.cap(at(.10, -.030 - .02 * boca, .0), at(.185, -.036 - .03 * boca, .0), .012, .006, .003, 'lingua'); B.cap(at(.03, .052, .068), at(.115, .038, .060), .016, .010, .008, 'pescoco'); B.tira(at(.062, .018, .085), (.032, .022, .016), h, .008); B.elip(at(.062, .018, .070), (.021, .018, .016), h, .003, 'olho'); B.elip(at(.105, .066, 0), (.018, .032, .02), h - .3, .008, 'crista')
        for z, dx in ((-.045, .03), (.045, 0)): t = at(-.035 + dx, .070, z); o = h + pi / 2 + .22; B.cap(t, t + v3(cos(o), sin(o), 0) * .15, .032, .007, .012, 'pescoco', .6)
        for i in range(12):  # (the crest: a comb of flames down the neck)
            f = i / 11; O = (at(-.06, .075) * (1 - f) ** 2 + (n1 + v3(cos(a + pi / 2), sin(a + pi / 2), 0) * .11) * 2 * f * (1 - f) + (P(.28, 1.06)) * f * f); d = h + pi / 2 + .35 + f * (a + pi / 2 + .5 - h - pi / 2 - .35 + .2); B.fio([O, O + v3(cos(d), sin(d), 0) * .055, O + v3(cos(d + .35), sin(d + .35), 0) * .085, O + v3(cos(d + .8), sin(d + .8), 0) * .105], [.024, .020, .013, .003], .008, 'crista')
        for i in range(4):  # (feathers over the breast)
            for j in range(4): O = n1 * (1 - i / 3.4) + P(.42, .90) * (i / 3.4) + v3(-.075 + j * .048 + .02 * (i % 2), -.05 - .012 * j, .100 + .03 * i / 3 - abs(j - 1.6) * .014); B.elip(O, (.040, .024, .014), a + pi * .95, .004, 'escama')
    tras(q['ph'][0], .115, .05); frente(q['pf'][0], .115, .05)
    if asas: _asas(B, P(.20, .98, .185), e, asas, seed, perto=True)
    B.pontos.update(boca=at(.24, -.04), testa=at(.05, .12), dorso=P(-.1, 1.02), peito=P(.55, .80, .15), garupa=P(-.55, 1.04), cab=p0, ombro=P(.20, .98), nuca=n1, base=n0); B.eixo = e; B.cab = h
    B.linhas = [(np.array([P(*q)[:2] for q in L]), w_) for L, w_ in FELINO_LINHAS]; return B


def _asas(B, raiz, e, jeito, seed, perto):
    """A wing: the arm covered with scales, two rows of coverts, the long quills sweeping up and curling over at their tips."""
    esc = 1. if perto else .96; dx = 0 if perto else .10; pre = 'asa' if perto else 'aza'; a0 = pi * .62 + e * .35; o = np.array(raiz) + v3(dx, .02 if not perto else 0, 0)
    n = 10
    for i in range(n):  # (from the foremost, the longest, to the last, low over the back)
        f = i / (n - 1); a = a0 + f * radians(66) - .05; L = (1.10 - .50 * f ** 1.2) * esc; O = o + v3(cos(a0 + f * .9), sin(a0 + f * .9), 0) * (.16 + .05 * sin(f * pi)); Q = [O]; m = 12
        for s in range(m): t = s / (m - 1); b = a + .28 * (1 - f) - t * .15 - (1.9 - .5 * f) * max(0, t - .42) ** 1.35 * 1.6; Q.append(Q[-1] + v3(cos(b), sin(b), 0) * L / m)
        Q = [p + v3(0, 0, .010 * (n - i) / n * (1 if perto else -1) + (.012 if i % 2 else 0)) for p in Q]; B.fio(Q, [.030, .042, .046, .046, .042, .034, .010], .003, '%s-p%d' % (pre, i % 3), .42)
    for fila, (L, rr, tg) in enumerate(((.42, .036, 'c'), (.27, .032, 'd'))):
        for i in range(9): f = i / 8; a = a0 + f * radians(72) - .02 + .10 * fila; O = o + v3(cos(a0 + f), sin(a0 + f), 0) * .10; Q = [O + v3(cos(a), sin(a), 0) * L * esc * t * (1 - .30 * f) + v3(0, 0, .022 + .016 * fila + (.006 if i % 2 else 0)) for t in (0, .35, .7, 1)]; B.fio(Q, [.026, rr, rr, .018], .003, '%s-%s' % (pre, tg), .45)
    B.elip(o + v3(cos(a0 + .25), sin(a0 + .25), 0) * .07 + v3(0, 0, .02), (.17, .105, .05), a0 + .2, .02, pre + '-braco')


# ------------------------------ cloth in the wind, dressed people, and the scene they make ------------------------------
def pano(cima, baixo, dobras=5, alto=.03, seed=1, n=64, k=44, fecha=.5, ponta=0.):
    """A cloth held at one end and flying: between two lines (points in the picture, from where it is held to its hem), its folds
    running along it and opening toward the hem. → points and triangles (for relevo.raster)."""
    import motivos as mo
    A, B = (mo.curva(q, 24) for q in (cima, baixo)); u = np.linspace(0, 1, n); f = lambda C: np.stack([np.interp(u, np.linspace(0, 1, len(C)), C[:, i]) for i in (0, 1)], 1); A, B = f(A), f(B); g = np.random.default_rng(seed); v = np.linspace(0, 1, k); fa, fb = g.uniform(0, 6, 2); w = v + .10 * np.sin(v * 5 + fa)
    P = np.zeros((n, k, 3))
    for i in range(n):
        F = (w * dobras + .35 * sin(u[i] * 4 + fb)) * 2 * pi; o = np.abs(np.sin(F / 2)) ** .75; q = v + .28 / dobras * np.sin(F) * (.4 + u[i]) * np.sin(pi * v) ** .4; e = .10 * np.sin(F) / dobras * u[i] ** 2 + ponta * np.sin(F * .5 + fb) * u[i] ** 3
        P[i, :, :2] = A[i] + (B[i] - A[i]) * q[:, None]; P[i, :, :2] += (A[min(i + 1, n - 1)] - A[max(i - 1, 0)]) * n * .5 * e[:, None] * .5; P[i, :, 2] = o * alto * (fecha + (1 - fecha) * u[i])
    I = np.arange(n * k).reshape(n, k); a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); return P.reshape(-1, 3), np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])


# (the lines of a face, on the game's body at rest: for a painter to draw over the clay; + is the person's left)
ROSTO = {}
for _l, _s in (('E', 1), ('D', -1)):
    ROSTO['olho' + _l] = [(_s * .062, 1.700, .078), (_s * .050, 1.716, .094), (_s * .036, 1.721, .104), (_s * .020, 1.712, .108), (_s * .014, 1.700, .108), (_s * .028, 1.692, .106), (_s * .046, 1.690, .096)]
    ROSTO['iris' + _l] = [(_s * .036, 1.705, .108)]; ROSTO['sobr' + _l] = [(_s * .070, 1.728, .070), (_s * .050, 1.744, .096), (_s * .030, 1.745, .112), (_s * .012, 1.734, .118)]
    ROSTO['asa' + _l] = [(_s * .012, 1.734, .116), (_s * .010, 1.690, .124), (_s * .017, 1.656, .124), (_s * .010, 1.650, .130)]
ROSTO['boca'] = [(-.030, 1.612, .088), (-.014, 1.616, .106), (0, 1.612, .111), (.014, 1.616, .106), (.030, 1.612, .088)]; ROSTO['queixo'] = [(-.018, 1.594, .098), (0, 1.590, .104), (.018, 1.594, .098)]
ROUPA = ('saia', 'bata', 'capa', 'toga', 'tanga')
CABELO = ('curto', 'longo', 'coque', 'trancas', 'rabo', 'chanel', 'ondulado', 'crespo', 'cacheado', 'barba', 'bigode', 'curta')


class Peca:
    """One thing cut from the stone: its height (model metres), its mask, what each pixel is of, and where it stands."""
    def __init__(self, h, m, tags, x0, y0, px): self.h, self.m, self.tags, self.x0, self.y0, self.px = h, m, tags, x0, y0, px


def vulto(fig, px, onde=(0, 0), gira=0., e=1., folga=.35, dobra=.010, seed=1, vista='lado', sub=1, forma=1., vira=False):
    """A person of the game seen from the side (walking to the right): the depth pressed, folds cut in the cloth. onde: where the
    hips go (picture metres); gira: leaning back (+). → Peca, and the joints on the picture."""
    from relevo import subdivide, raster, achata, ruido
    V, F, T, nomes = [], [], [], []; o = 0
    for i, (nome, P, f, Z) in enumerate(fig.tudo()): P, f = subdivide(P, f, sub); V.append(P); F.append(f + o); T.append(np.full(len(f), i, np.int16)); nomes.append(nome); o += len(P)
    olha = (lambda P: np.stack([P[:, 2], P[:, 1], -P[:, 0]], 1)) if vista == 'lado' else (lambda P: np.stack([P[:, 0], P[:, 1], P[:, 2]], 1)) if vista == 'frente' else (lambda P: np.stack([P[:, 2] * .82 + P[:, 0] * .57, P[:, 1], -P[:, 0] * .82 + P[:, 2] * .57], 1))
    J = {k: olha(np.array([q]))[0] for k, q in fig.juntas.items()}; c0 = J['quadril'].copy(); c, s = cos(gira), sin(gira)
    def leva(P):
        Q = (P - c0) * e; Q[:, 0] *= -1 if vira else 1  # (vira: walking to the left)
        return np.stack([Q[:, 0] * c - Q[:, 1] * s + onde[0], Q[:, 0] * s + Q[:, 1] * c + onde[1], Q[:, 2]], 1)
    if fig.mats: M = np.array(fig.mats['head']).reshape(3, 4); J.update({k: olha((np.array(q) @ M[:, :3].T) + M[:, 3]) for k, q in ROSTO.items()})
    Q = leva(olha(np.concatenate(V))); x0, y0 = Q[:, 0].min() - folga * .2, Q[:, 1].min() - .02; nx, ny = int((Q[:, 0].max() - x0 + folga * .2) * px), int((Q[:, 1].max() - y0 + .02) * px); D, I = raster(Q, np.concatenate(F), nx, ny, px, x0, y0, np.concatenate(T)); h, m = achata(D, px, forma=forma)
    tags = {n: I == i for i, n in enumerate(nomes)}; pano_ = np.zeros_like(m)
    for n in nomes: pano_ |= tags[n] & n.startswith(ROUPA)
    if dobra:  # (folds: long threads that hang with the figure, only on the cloth)
        r = np.random.default_rng(seed).standard_normal((ny, nx)); from scipy import ndimage as nd; t = nd.gaussian_filter(r, (.16 * e * px, .013 * e * px)); t /= t.std(); m_ = pano_.astype(np.float32); h = h + np.tanh(t) * dobra * e * nd.gaussian_filter(m_, .01 * px) * m_
        h -= min(0, h[m].min())
    return Peca(h, m, tags, x0, y0, px), {k: leva(q[None])[0] if q.ndim == 1 else leva(q) for k, q in J.items()}


def molda(B, px, folga=.03, forma=1.):
    """A heap of clay → Peca."""
    from relevo import achata
    C = [B._caixa(q) for q in B.p if q[0] != 'fora']; lo = np.min([c[0] for c in C], 0) - folga; hi = np.max([c[1] for c in C], 0) + folga; nx, ny = int((hi[0] - lo[0]) * px), int((hi[1] - lo[1]) * px); D, T = B.ver(px, lo[0], lo[1], nx, ny); h, m = achata(D, px, forma=forma); return Peca(h, m, B.tags(T), lo[0], lo[1], px)


def panejado(px, *a, **k):
    """pano → Peca."""
    from relevo import raster, achata
    P, F = pano(*a, **k); x0, y0 = P[:, 0].min() - .02, P[:, 1].min() - .02; D, _ = raster(P, F, int((P[:, 0].max() - x0 + .02) * px), int((P[:, 1].max() - y0 + .02) * px), px, x0, y0); h, m = achata(D, px); return Peca(h, m, {'pano': m}, x0, y0, px)


def nd_gauss(a, s):
    from scipy import ndimage as nd
    return nd.gaussian_filter(a, s)


class Cena:
    """Pieces laid one before the other on a Folha, from the farthest to the nearest, each stepping clear of what it covers."""
    def __init__(self, F, pedra=None):  # (pedra: the stone's own colour, bare, that each new piece brings with it)
        self.F = F; self.pedra = F.c.copy() if pedra is None else pedra; self.dono = np.zeros((F.ny, F.nx), np.int16); self.n = 0; self.cheio = np.zeros((F.ny, F.nx), bool)

    def por(self, P, x, y, e, alto=.020, sobe=.006, cores=None, sombra=.55, asp=None, ref=None, so=None):
        """P at (x, y) metres of the sheet, e: its scale (P.px must be F.px × e). cores: { tag (or its beginning): (colour, how much, roughness, metal) }."""
        from scipy import ndimage as nd
        from relevo import hexa, lin
        F = self.F; ix = int(round((x + P.x0 * e) * F.px)); iy = F.ny - int(round((y + P.y0 * e) * F.py)) - P.h.shape[0]; H, W = P.h.shape; j0, j1 = max(0, -iy), min(H, F.ny - iy); ys = np.arange(iy + j0, iy + j1); xs = (ix + np.arange(W)); i0, i1 = (0, W) if F.em_x else (max(0, -ix), min(W, F.nx - ix)); xs = xs[i0:i1] % F.nx; g = np.ix_(ys, xs); m = P.m[j0:j1, i0:i1]; h = P.h[j0:j1, i0:i1]
        if so is not None: m = m & so[j0:j1, i0:i1]
        if not m.any(): return self
        z = F.z[g]; r = ref or np.percentile(P.h[P.m], 97); M_ = m.astype(np.float32); f = .022 * F.px; h = np.maximum(h + .9 * (h - nd.gaussian_filter(h * M_, f) / np.maximum(nd.gaussian_filter(M_, f), 1e-3)), 0);  # (the muscles said again: what is small is what the light finds)
        q = np.minimum(h / max(r, 1e-6), 1.35) ** .85; larg = .03 * F.px; mm = m.astype(np.float32); base = nd.gaussian_filter(z * mm, larg) / np.maximum(nd.gaussian_filter(mm, larg), 1e-3); novo = base * .75 + sobe + q * alto
        F.z[g] = np.where(m, novo, z); self.n += 1; self.dono[g] = np.where(m, self.n, self.dono[g]); self.cheio[g] |= m; a = nd.gaussian_filter(mm, .5) * m; F.c[g] += (self.pedra[g] - F.c[g]) * a[..., None]; F.r[g] += (.42 - F.r[g]) * a; F.m[g] = np.where(m, 0., F.m[g])
        for t, M in P.tags.items():
            c = next((v for k, v in (cores or {}).items() if t.startswith(k)), (cores or {}).get('*'))
            if not c: continue
            a = (M[j0:j1, i0:i1] & m).astype(np.float32)
            if not a.any(): continue
            a = nd.gaussian_filter(a, .5) * m; C = F.c[g]; C += (lin(hexa(c[0])) - C) * (a * c[1])[..., None]; F.c[g] = C
            if len(c) > 2 and c[2] is not None: R_ = F.r[g]; F.r[g] = R_ + (c[2] - R_) * a
            if len(c) > 3: F.m[g] = np.where(a > .5, float(c[3]), F.m[g])
            elif len(c): F.m[g] = np.where(a > .5, 0., F.m[g])
        return self

    def cabeca(self, camadas, cores, k=1., alto=.052, sobe=.004):
        """A drawn head or hand (gente.cabeca, gente.punho, set by gente.poe_camadas) carved: the face rounds to the light, the hair stands
        over it, the locks and the lids are cut in. cores: { layer: (colour, how much[, roughness, metal]) }; k: the figure's scale."""
        import gente as ge
        from relevo import lin, hexa
        G, g, q = ge.janela(self.F, camadas); H = np.zeros_like(G.z); a = alto * k; pedra = self.pedra[g]; dono, cheio = self.dono[g], self.cheio[g]; self.n += 1
        for _, P in ge.dentro_do_cabelo(q): H = np.maximum(H, ge.marca(G, P, None))
        pele = np.max([ge.marca(G, P, w) for n, P, w in q if n in ('pele', 'dedo')], 0); t = pele > .5
        if not t.any(): return self
        fica = ge.funde(G, q, .045 * k); z0 = float(np.percentile(G.z[t], 40)) + sobe; topo = {'pele': (.62, .055), 'dedo': (.30, .012), 'barba': (.22, .020), 'cabelo': (.30, .030), 'cacho': (.16, .012), 'orelha': (.14, .010), 'fita': (.16, .008), 'veu': (.42, .040), 'elmo': (.50, .045), 'penacho': (.30, .025), 'chapeu': (.50, .035), 'aba': (.62, .012), 'olho': (.05, .006), 'labio': (.07, .004)}; fundo = {'mecha': .10, 'linha': .07, 'iris': .035, 'corado': .03}
        for n, P, w in q:
            if n in ('base', 'sombra'): continue
            m = ge.marca(G, P, w); m = m * H if n in ('mecha', 'claro') else m; d = m > .5; f = fica if n == 'pele' else 1.
            if not d.any(): continue
            if n in topo:
                h, larg = topo[n]; b = z0 if n == 'pele' else np.maximum(nd_gauss(np.where(d, G.z, 0), .012 * k * G.px) / np.maximum(nd_gauss(d.astype(np.float32), .012 * k * G.px), 1e-3), z0); novo = b + G.secao(m, 'redondo' if n == 'pele' else 'folha', larg * k) * a * h
                G.z = np.where(d, G.z + (novo - G.z) * f, G.z); dono[d] = self.n; cheio |= d; G.c += (pedra - G.c) * (m * f)[..., None]; G.m[d] = 0
            elif fundo.get(n): G.z -= nd_gauss(m, .0012 * k * G.px) * a * fundo[n]
            elif n == 'claro': G.z += nd_gauss(m, .0012 * k * G.px) * a * .05
            c = cores.get(n)
            if c: G.pinta(m * f, c[0], c[1], c[2] if len(c) > 2 else None, c[3] if len(c) > 3 else 0)
        F = self.F; F.z[g], F.c[g], F.r[g], F.m[g] = G.z, G.c, G.r, G.m; self.dono[g], self.cheio[g] = dono, cheio; return self

    def fio(self, pts, larg, cor, alto=.004, asp=None, metal=0, k=1.):
        """A cord, a rein, a spear, laid over what is there (picture metres of the sheet)."""
        import motivos as mo
        F = self.F; m = F.mascara(lambda c, p: c.drawPath(mo.fita(np.asarray(pts, float), larg, (1, 1)), p)); F.poe(m, alto, 'redondo', np.max(larg) * .5, 'soma'); F.pinta(m, cor, k, asp, metal); return m
