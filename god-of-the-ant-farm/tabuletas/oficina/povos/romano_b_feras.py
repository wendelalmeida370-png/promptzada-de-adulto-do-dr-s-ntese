# romano_b_feras: the beasts of hand B in clay — the she-wolf, the goose, the ox, the kid, the workshop's horse taken whole —, their pelts and
# feathers laid lock by lock over the body as they lie on a living one. A beast's place: x forward, y up from the ground, z to its near side.
from romano_b_barro import *
from romano_b_barro import _rx, _ry, _rz


class Couro:
    """The big masses of a beast, kept so that hair can be sown on them: the same doors as a Lugar3, and where their surface is."""
    def __init__(self, Q, tag, k=.04): self.Q, self.tag, self.k, self.p = Q, tag, k, []
    def elip(self, c, r, R=None, k=None): R = np.eye(3) if R is None else R; self.Q.elip(c, r, R, k or self.k, self.tag); self.p.append((0, v3(c), v3(r), R)); return self
    def cap(self, a, b, ra, rb=None, k=None): rb = ra if rb is None else rb; self.Q.cap(a, b, ra, rb, k or self.k, self.tag); self.p.append((1, v3(a), v3(b), (ra, rb))); return self
    def dist(self, P):
        d = np.full(len(P), 1e3)
        for q in self.p:
            if q[0] == 0: l = (P - q[1]) @ q[3]; r = q[2]; k0 = np.linalg.norm(l / r, axis=1); k1 = np.linalg.norm(l / r ** 2, axis=1); e = k0 * (k0 - 1) / np.maximum(k1, 1e-9)
            else: ba = q[2] - q[1]; u = np.clip((P - q[1]) @ ba / (ba @ ba), 0, 1); e = np.linalg.norm(P - q[1] - u[:, None] * ba, axis=1) - (q[3][0] + (q[3][1] - q[3][0]) * u)
            k = self.k; h = np.maximum(k - np.abs(d - e), 0) / k; d = np.minimum(d, e) - h * h * k * .25
        return d
    def normal(self, P): h = .004; return np.stack([self.dist(P + e) - self.dist(P - e) for e in np.eye(3) * h], 1) / (2 * h)
    def semeia(self, n, seed=1, vale=None, olho=None, junto=.6):
        """n points spread over the skin (those `vale(P)` keeps; `olho`: only the side that looks that way) → points, normals."""
        g = np.random.default_rng(seed); S = []
        area = [4 * pi * ((q[2][0] * q[2][1]) ** 1.6 / 3 + (q[2][0] * q[2][2]) ** 1.6 / 3 + (q[2][1] * q[2][2]) ** 1.6 / 3) ** (1 / 1.6) if q[0] == 0 else 2 * pi * (q[3][0] + q[3][1]) / 2 * (np.linalg.norm(q[2] - q[1]) + q[3][0]) for q in self.p]
        for q, A in zip(self.p, area):
            m = int(n * 9 * A / sum(area)) + 8; u = g.normal(size=(m, 3)); u /= np.linalg.norm(u, axis=1)[:, None]
            if q[0] == 0: S.append(q[1] + (u * q[2]) @ q[3].T)
            else: t = g.random(m)[:, None]; S.append(q[1] + (q[2] - q[1]) * t + u * (q[3][0] + (q[3][1] - q[3][0]) * t))
        P = np.vstack(S)
        for _ in range(3): N = self.normal(P); N /= np.maximum(np.linalg.norm(N, axis=1)[:, None], 1e-6); P = P - N * self.dist(P)[:, None]
        k = np.abs(self.dist(P)) < .01
        if vale is not None: k &= vale(P)
        if olho is not None: k &= N @ un(olho) > -.25
        r = junto * sqrt(sum(area) * k.mean() / max(n, 1)) * 1.05; P, N = P[k], N[k]; i = g.permutation(len(P)); P, N = P[i], N[i]; fica = []; viz = {}   # (none too near another)
        for j, p in enumerate(P):
            c = tuple(np.floor(p / r).astype(int)); perto = [viz.get((c[0] + a, c[1] + b, c[2] + d), []) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1)]
            if any(np.sum((p - x) ** 2) < r * r for v in perto for x in v): continue
            viz.setdefault(c, []).append(p); fica.append(j)
            if len(fica) >= n: break
        return P[fica], N[fica]
    def pelo(self, P, N, fluxo, comp=.07, r=.010, seed=1, tag=None, f=.5, torce=.5, k=.004, ergue=.3, seg=3, ordem=None):
        """A tapering lock from each point, lying along fluxo(p) → (a way[, how long]); the farthest along the flow laid first."""
        g = np.random.default_rng(seed); W = [fluxo(p) for p in P]; L = [w[1] if isinstance(w, tuple) else 1. for w in W]; W = [un(w[0] if isinstance(w, tuple) else w) for w in W]
        for p, n, w, l in zip(P, N, W, L):
            t = un(w - n * (w @ n)); b = np.cross(n, t); c = comp * l * g.uniform(.75, 1.25); s = g.normal(0, torce); q = p - n * r * .3; C = [q]
            for i in range(1, seg + 1): u = i / seg; a = s * (u - .3); q = q + (t * cos(a) + b * sin(a)) * c / seg + n * ergue * c / seg * (1 - 1.5 * u); C.append(q)
            self.Q.fio(C, [r * .6, r, r * .75, r * .10], k, tag or self.tag, n, f)
        return self


# ------------------------------ the she-wolf ------------------------------
def cabeca_lobo(Q, boca=.15, seed=1, tag='lobo', juba=True, orelhas=.2, olhar=(0, 0)):
    """The wolf's head: z out along the muzzle; .30 long. orelhas: laid back (+) or pricked."""
    Q = Q.em(tag=tag); g = np.random.default_rng(seed); b = boca * .05
    Q.elip((0, .015, -.020), (.074, .066, .090), k=.03); Q.elip((0, .036, .050), (.048, .026, .045), _rx(.25), .03); Q.cap((0, .000, .060), (0, -.016, .195), .046, .029, .03)
    Q.elip((0, -.004, .130), (.024, .024, .085), _rx(.12), .02); Q.elip((0, -.012, .205), (.026, .022, .026), k=.015)
    for s in (-1, 1):
        Q.elip((s * .026, -.022, .175), (.018, .020, .045), k=.014); Q.elip((s * .052, -.010, .010), (.036, .042, .050), k=.03); Q.cap((s * .018, .038, .098), (s * .050, .030, .068), .0100, .0085, .012)
        Q.elip((s * .038, .021, .094), (.0165, .0100, .0140), _rz(s * .30), .008, tira=True)
    Q.cap((0, -.046 - b * .2, .030), (0, -.052 - b, .178), .034, .018, .02); Q.elip((0, -.050 - b, .186), (.017, .013, .017), k=.012)
    if boca > .3:
        Q.elip((0, -.036 - b * .5, .165), (.022, .006 + b * .34, .070), k=.006, tag='boca', tira=True)
        for s in (-1, 1):
            Q.cap((s * .017, -.028, .205), (s * .016, -.052, .207), .0052, .0012, .002, 'dente')
            [Q.cap((s * .021, -.030, .185 - i * .018), (s * .021, -.040, .185 - i * .018), .0042, .0015, .002, 'dente') for i in range(4)]
            Q.cap((s * .012, -.046 - b * .9, .190), (s * .012, -.028 - b * .8, .195), .0044, .0010, .002, 'dente')
        Q.cap((0, -.044 - b * .75, .10), (0, -.040 - b * .8, .205), .014, .009, .006, 'lingua', (0, 1, 0), .5)
    else:
        for s in (-1, 1): Q.fio([(0, -.038, .234), (s * .022, -.041, .205), (s * .034, -.036, .150), (s * .044, -.022, .100)], [.0016, .0026, .0026, .0010], .005, tira=True)
    Q.elip((0, -.006, .229), (.0185, .0145, .0130), k=.006, tag='nariz'); [Q.elip((s * .009, -.010, .240), (.0045, .0038, .006), k=.002, tira=True) for s in (-1, 1)]
    O = Q.em(); O.grupo()
    for s in (-1, 1):
        c = v3(s * .0365, .0195, .0810); O.elip(c, .0118, k=.001, tag='olho-lobo'); d = un((s * .35 + olhar[0], .05 + olhar[1], 1)); O.elip(c + d * .0098, .0052, k=.001, tag='pupila')
        O.fio([c + (-s * .0170, -.0062, .0090), c + (-s * .003, .0076, .0100), c + (s * .0165, .0062, .0010)], [.0020, .0034, .0018], .003)
        O.fio([c + (-s * .0170, -.0062, .0090), c + (-s * .001, -.0082, .0092), c + (s * .0165, .0062, .0010)], [.0016, .0026, .0014], .003)
    E = Q.em(); E.grupo()
    for s in (-1, 1):
        a = v3(s * .048, .058, -.026); d = un((s * (.30 + orelhas * .5), 1, -.15 - orelhas)); n = un((s * .45, .15, 1)); E.cap(a, a + d * .135, .042, .004, .02, tag, n, .38)
        E.cap(a + d * .012 + n * .017, a + d * .108 + n * .013, .025, .003, .006, 'orelha-dentro', n, .5, tira=True)
        for i in range(5): u = i / 5; E.cap(a + d * .01 + v3(-s * (.022 - .006 * i), 0, .008), a + d * (.045 + .008 * i) + v3(-s * (.010 - .004 * i), 0, .012), .0055, .001, .003, tag)
    Q.grupo()
    for i in range(90):   # (short hair on the brow, the cheeks: back from the nose)
        a = g.uniform(-.35, pi + .35); t = g.uniform(-.065, .055); s = sqrt(1 - ((t + .0) / .095) ** 2); n = v3(cos(a), sin(a), 0); q = v3(cos(a) * .0735 * s, .015 + sin(a) * .0655 * s, -.020 + t)
        d = v3(cos(a) * .10 + g.normal(0, .2), sin(a) * .06, -1); Q.fio([q + (0, 0, .012), q + n * .0025, q + un(d) * .022 + n * .003, q + un(d) * .040 + n * .001], [.0035, .0062, .0052, .0008], .004, tag, n, .6)
    if juba:   # (the ruff: rows of locks back from the cheeks and under the jaw)
        Q.grupo()
        for j in range(5):
            m = 15 + 2 * j
            for i in range(m):
                a = -pi * .5 + 2 * pi * (i + .5 * (j % 2)) / m
                if sin(a) > .35: continue
                q = v3(cos(a) * (.066 + .013 * j), sin(a) * (.062 + .012 * j) + .004, .012 - .030 * j); d = un((cos(a) * .30, sin(a) * .30 - .25, -1)); w = v3(-sin(a), cos(a), 0) * g.uniform(-.5, .5); L = .058 * g.uniform(.8, 1.3) * (1 + .12 * j)
                if callable(juba) and not juba(q + d * L * 1.3): continue
                Q.fio([q, q + (d * .5 + w * .10) * L, q + (d + w * .05) * L * .9 - v3(cos(a), sin(a), 0) * .004, q + (d * 1.35 - w * .25 + v3(0, -.15, 0)) * L], [.0080, .0128, .0100, .0012], .005, tag)
    return Q


def loba(Q, cab=(.80, .74, .16), olha=None, pernas=None, tag='lobo', seed=1, boca=.0, cauda='baixa', orelhas=.2, juba=True, pelos=2300):
    """She stands over what she guards. cab: where the middle of her skull is; olha: the turn of the head. pernas: { which: joints from the trunk down }."""
    Q = Q.em(tag=tag); Q.grupo(); C = Couro(Q, tag, .06)
    C.elip((.30, .625, 0), (.185, .205, .130), _rz(.15)); C.elip((.10, .640, 0), (.29, .170, .128)); C.elip((-.18, .655, 0), (.24, .118, .098), _rz(-.05)); C.elip((-.40, .660, 0), (.165, .150, .115), _rz(-.15))
    C.cap((.26, .790, 0), (-.40, .775, 0), .040, .045)
    c = v3(cab); b = v3(.36, .72, 0); m = (b + c) / 2 + v3(-.02, .03, 0); C.cap((.30, .67, 0), b, .175, .150); C.cap(b, m, .150, .120); C.cap(m, c + v3(-.03, -.01, -.05), .120, .090)
    P = pernas or dict(fp=[(.30, .60, .085), (.215, .425, .100), (.262, .215, .100), (.270, .050, .100)], fl=[(.32, .60, -.085), (.27, .43, -.095), (.36, .23, -.095), (.375, .05, -.095)],
            tp=[(-.42, .64, .075), (-.265, .415, .100), (-.500, .245, .100), (-.455, .050, .100)], tl=[(-.40, .64, -.075), (-.18, .43, -.09), (-.385, .245, -.09), (-.33, .05, -.09)])
    for n, L in P.items():
        L = [v3(q) for q in L]; tr = n[0] == 't'; R = ((.120, .060, .031, .029) if tr else (.095, .052, .034, .031))
        C.cap(L[0], L[1], R[0], R[1]); C.cap(L[1], L[2], R[1] * .92, R[2], .03); Q.cap(L[2], L[3], R[2], R[3], .015); Q.elip(L[2], (.036, .040, .034), k=.02); d = un(L[2] - L[1]); s = -1 if tr else 1
        Q.elip(L[1] * .68 + L[2] * .32 + v3(-.014 if not tr else -.020, 0, .004), (.036, .080, .036), eixo_y(d), .02)
        if tr: Q.cap(L[1] * .55 + L[2] * .45 + v3(-.045, 0, 0), L[2] + v3(-.022, .012, 0), .012, .013, .018)
        f = L[3]; Q.elip(f + (.030, -.022, 0), (.056, .026, .040), k=.015)
        for i in range(4): z = (i - 1.5) * .019; x = .078 - .008 * abs(i - 1.5); Q.elip(f + (x, -.026, z), (.026, .0175, .0115), k=.006); Q.cap(f + (x + .020, -.028, z), f + (x + .040, -.040, z), .0050, .0014, .002, 'unha')
    # the tail, full
    t0 = v3(-.545, .720, 0)
    S = dict(baixa=[(0, 0, 0), (-.10, -.05, .02), (-.16, -.20, .04), (-.17, -.37, .05), (-.10, -.52, .06)], alta=[(0, 0, 0), (-.12, .05, .02), (-.22, .02, .04), (-.32, -.10, .05), (-.44, -.20, .06)])[cauda]
    T = curva3([t0 + v3(q) for q in S], 5); C.p, guarda = C.p, len(C.p); w = np.interp(np.linspace(0, 1, len(T)), [0, .25, .65, 1], [.040, .055, .062, .018])
    for i in range(len(T) - 1): C.cap(T[i], T[i + 1], w[i], w[i + 1], .02)
    if pelos:
        def corre(p):
            if p[0] < -.50 and p[1] < .74 or p[0] < -.60: i = int(np.argmin(np.linalg.norm(T - p, axis=1))); j = min(i + 1, len(T) - 1); d = T[j] - T[max(j - 1, 0)]; return un(d) + (p - T[i]) * 6, 1.25
            if p[0] > .34 and p[1] > .52: return v3(b - c) * 1.2 + v3(-.25, -.35, 0), 1.35                                # (the neck: back from the head, long)
            if p[1] < .50: return v3(-.25, -1, 0), .30 + .4 * max(0, (p[1] - .22) / .28)
            return v3(-1, -.42 - 1.2 * max(0, .68 - p[1]), .0), .85 + .35 * (p[1] > .74)
        P_, N_ = C.semeia(pelos, seed, lambda p: (p[:, 2] > -.06) & (p[:, 1] > .20), (0, 0, 1), .8); o = np.argsort(P_[:, 0] + .3 * P_[:, 1]); C.pelo(P_[o], N_[o], corre, .088, .0098, seed, f=.55, torce=.35, seg=4, k=.006)
    H_ = olha if olha is not None else gira(pi / 2); Q.grupo(); cabeca_lobo(Q.em(c, H_), boca, seed, tag, juba and (lambda q: C.dist((c + H_ @ q)[None])[0] < .035), orelhas); return Q


# ------------------------------ the goose ------------------------------
def pena3(Q, a, d, comp, larg, n, tag, curva=0., f=.16, raque=True, seg=4, ponta=.35, k=.001):
    """One feather from its root, flat to n, its tip round, the shaft cut in it."""
    d = un(d); n = un(n - d * (n @ d)); b = np.cross(n, d); C = [v3(a)]
    for i in range(1, seg + 1): u = i / seg; e = d * cos(curva * u) + b * sin(curva * u); C.append(C[-1] + (e - n * .10 * u) * comp / seg)
    Q.fio(C, [larg * .45, larg * .92, larg, larg * .95, larg * ponta * 1.6], k, tag, n, f)
    if raque: Q.fio([c + n * larg * f * .98 for c in C], [larg * .10, larg * .08, larg * .04], larg * .10, tira=True)
    return C


def asa3(Q, S, E, P, T, dS, dP, dT, comp, n, tags=('pena', 'pena2', 'pena3'), nr=22, larg=1., curva=(0, .25), braco='pluma'):
    """A wing in space: shoulder, elbow, wrist, tip of the hand; the quills go dS at the body, dP at the wrist, dT at the tip; comp their lengths there.
    n: which way the seen face looks. Four rows, each over the longer one."""
    S, E, P, T = v3(S), v3(E), v3(P), v3(T); L = curva3([S, E, P, T], 8); n = un(n)
    I = lambda u, a, b, c: v3(a) * max(0, 1 - u / .62) + v3(b) * (1 - abs(u - .62) / (.62 if u < .62 else .38)) + v3(c) * max(0, (u - .62) / .38); esp = np.linalg.norm(np.diff(L, axis=0), axis=1).sum() / nr
    for fila, (k, w, z) in enumerate(((1., 1.0, 0), (.56, 1.1, .012), (.36, 1.15, .020), (.22, 1.1, .027))):
        m = nr if fila < 2 else int(nr * (1.15 + .1 * fila))
        for i in range(m):
            u = (i + .5) / m; a = ao_longo(L, u) + n * z * larg; d = I(u, dS, dP, dT); c = np.interp(u, [0, .62, .9, 1], [comp[0], comp[1], comp[2], comp[2] * .85]) * k
            pena3(Q, a, d, c, esp * w * larg * (.82 if fila == 0 and u > .62 else .95), n + v3(0, 0, .0), tags[min(fila, 2)], curva[0] + (curva[1] - curva[0]) * u, raque=fila < 2, seg=4 if fila == 0 else 3)
    r = np.linalg.norm(E - S) * .125; Q.fio(L + n * .016 * larg, [r * 1.35, r * 1.1, r, r * .75, r * .30], .02, braco)
    for j in range(3):   # (the arm itself under small scales)
        for i in range(nr + 4):
            u = (i + .5 * (j % 2) + .3) / (nr + 5); q = ao_longo(L, u); d = I(u, dS, dP, dT); rr = np.interp(u, [0, .6, 1], [1.25, .95, .35]) * r
            pena3(Q, q + n * (.016 * larg + rr * (.80 + .10 * j)) - un(d) * rr * (.55 * j - .35), d, rr * 1.7, esp * .95 * larg, n + un(d) * (.5 - .55 * j), braco, raque=False, seg=2, f=.30)
    return L


def ganso(Q, pesc=((.20, .42, 0), (.27, .56, 0), (.24, .72, 0), (.30, .86, 0)), bico=(1, .35, 0), grita=1., asas=None, tag='pluma', seed=1, pes=True, incl=.35, lado=1):
    """A goose: the keeled body, the long neck through its points, the shriek. asas: a function (Q) that puts the wings between body and neck, or None (folded)."""
    Q = Q.em(tag=tag); Q.grupo(); C = Couro(Q, tag, .05); R = _rz(incl); at = lambda x, y, z=0.: v3(0, .30, 0) + R @ v3(x, y, z)
    C.elip(at(0, 0), (.235, .135, .130), R); C.elip(at(.10, -.020), (.140, .135, .125), R); C.elip(at(-.13, -.025), (.150, .110, .105), R); C.cap(at(-.20, .02), at(-.32, .04), .070, .030)
    N = curva3([at(.13, .05)] + [v3(p) for p in pesc], 6); w = np.interp(np.linspace(0, 1, len(N)), [0, .22, .5, .85, 1], [.105, .078, .050, .040, .042])
    for i in range(len(N) - 1): C.cap(N[i], N[i + 1], w[i], w[i + 1], .03)
    b = un(bico); c = N[-1]; H = Q.em(c, mira(b, (0, 1, 0)), 1., tag)     # (the head: z along the bill)
    H.elip((0, .010, .010), (.040, .042, .052), k=.02); H.elip((0, -.004, .040), (.030, .032, .034), k=.02); g = grita * .32
    for t, a, e in ((1, .10, .030), (-1, -g - .05, .022)):
        d = v3(0, sin(a), cos(a))
        H.fio([v3(0, .006 if t > 0 else -.014, .060), v3(0, .006 if t > 0 else -.014, .060) + d * .045, v3(0, .004 if t > 0 else -.014, .060) + d * .088], [.024 if t > 0 else .019, .0165, .0110], .006, 'bico', (0, 1, 0), .62 if t > 0 else .45)
    H.cap((0, -.012, .066), (0, -.014 - g * .055, .125), .008, .005, .002, 'lingua') if grita > .3 else None; H.elip((0, .023, .080), (.015, .012, .020), k=.010, tag='bico')
    for s in (-1, 1): H.elip((s * .031, .018, .034), .0092, k=.001, tag='olho'); H.elip((s * .0365, .0185, .0365), .0052, k=.001, tag='pupila'); H.anel((s * .0320, .018, .034), .0098, .0022, _ry(s * 1.2), tag='bico')
    if pes:
        for z, x in ((.055, .02), (-.055, -.05)):
            f = v3(x + .02, .012, z); Q.cap((x - .02, .20, z), (x + .0, .105, z), .034, .016, .02); Q.cap((x + .0, .105, z), f, .012, .011, .006, 'bico')
            [Q.cap(f, f + (.085, -.006, t), .011, .007, .012, 'bico') for t in (-.045, 0, .045)]; Q.elip(f + (.045, -.006, 0), (.045, .005, .040), k=.008, tag='bico')
    # small feathers over the breast, the back and the neck: rows of scales
    P, Nn = C.semeia(620, seed, lambda p: (p[:, 2] * lado > -.06) & (np.linalg.norm(p - c, axis=1) > .05), (0, 0, lado), .85); eixo = N
    def corre(p):
        i = int(np.argmin(np.linalg.norm(eixo - p, axis=1))); perto = np.linalg.norm(eixo[i] - p) < .12; d = (eixo[max(i - 1, 0)] - eixo[min(i + 1, len(eixo) - 1)]) if perto and p[1] > .34 else R @ v3(-1, -.12, 0)
        return d, .55 if perto and p[1] > .40 else 1.
    o = np.argsort(-(P @ (R @ v3(-1, -.3, 0)))); C.pelo(P[o], Nn[o], corre, .056, .0170, seed, 'pluma2' if False else tag, f=.30, torce=.12, k=.002, ergue=.16, seg=2)
    for i in range(7): pena3(Q, at(-.26, .03, (i - 3) * .012), R @ v3(-1, .10 + .05 * (i % 2), (i - 3) * .12), .15, .022, R @ v3(.1, 1, .4), 'pena2')
    if asas: asas(Q)
    else:
        for z in (lado,): asa3(Q, at(.12, .06, z * .095), at(.10, -.02, z * .135), at(.13, .02, z * .13), at(.02, -.03, z * .13), R @ v3(-1, -.05, 0), R @ v3(-1, -.02, 0), R @ v3(-1, .10, 0), (.20, .28, .34), (0, .25, z), nr=14, larg=1.2)
    return Q


# ------------------------------ the ox, the kid, the horse ------------------------------
def cabeca_boi(Q, tag='boi', seed=1, chifre=1., orelha=0.):
    """The ox's broad head: z out along the muzzle, .52 long; the curls on the poll, the lyre of the horns."""
    Q = Q.em(tag=tag); g = np.random.default_rng(seed); Q.elip((0, .02, .0), (.135, .125, .130), k=.05); Q.cap((0, .010, .06), (0, -.035, .33), .118, .078, .05)
    Q.elip((0, -.045, .385), (.088, .066, .058), k=.035, tag='focinho'); Q.cap((0, -.085, .10), (0, -.095, .33), .070, .050, .04); Q.elip((0, .050, .15), (.050, .040, .14), _rx(.15), .04)
    for s in (-1, 1):
        Q.elip((s * .085, -.040, .08), (.050, .085, .10), k=.05); Q.elip((s * .102, .048, .130), (.030, .022, .030), k=.012, tira=True); Q.cap((s * .078, .078, .150), (s * .112, .066, .105), .018, .016, .015)
        Q.elip((s * .042, -.026, .432), (.016, .012, .014), _rz(s * .5), .010, tira=True); Q.fio([(s * .02, -.082, .435), (s * .062, -.084, .400), (s * .078, -.072, .33)], [.003, .004, .002], .008, tira=True)
        O = Q.em(); O.grupo(); c = v3(s * .0925, .047, .122); O.elip(c, .0205, k=.001, tag='olho-boi')
        O.fio([c + (-s * .010, -.004, .026), c + (s * .008, .018, .012), c + (s * .010, .004, -.024)], [.003, .006, .003], .004)
        O.fio([c + (-s * .010, -.004, .026), c + (s * .010, -.016, .010), c + (s * .010, .004, -.024)], [.003, .005, .003], .004); O.elip(c + v3(s * .0145, .004, .010), .0055, k=.001, tag='luz')
        E = Q.em(); E.grupo(); a = v3(s * .125, .040, -.020); d = un((s * 1, -.10 + orelha, -.12)); E.cap(a, a + d * .085, .026, .046, .015, tag, (0, .5, 1), .45)
        E.cap(a + d * .085, a + d * .180, .046, .010, .015, tag, (0, .5, 1), .45); E.cap(a + d * .03 + v3(0, 0, .020), a + d * .15 + v3(0, 0, .016), .020, .006, .008, 'orelha-dentro', (0, .5, 1), .4, tira=True)
        K = Q.em(); K.grupo(); h = [(s * .090, .110, -.030), (s * .190, .135, -.010), (s * .265, .215, .035), (s * .270, .330, .070), (s * .225, .425, .060)]
        K.curva([v3(h[0]) + (v3(q) - v3(h[0])) * chifre for q in h], [.046, .042, .034, .022, .005], m=5, k=.01, tag='chifre')
        [K.anel(v3(h[0]) + (v3(h[1]) - v3(h[0])) * (.25 + .22 * i), .043, .006, mira(v3(h[1]) - v3(h[0])), .004, 'chifre') for i in range(3)]
    Q.grupo()
    for i in range(46):
        a = g.uniform(-1.25, 1.25); v = g.uniform(0, 1); q = v3(sin(a) * .105 * (1 - .3 * v), .118 - .030 * v - .03 * abs(sin(a)), -.015 + .125 * v); t = g.uniform(0, 6.28)
        Q.fio([q, q + (cos(t) * .018, .012, sin(t) * .018), q + (cos(t + 1.3) * .026, .006, sin(t + 1.3) * .026), q + (cos(t + 2.4) * .016, .000, sin(t + 2.4) * .018)], [.011, .013, .010, .003], .004, tag)
    return Q


def boi(Q, cab=(1.02, 1.12, 0), olha=None, tag='boi', seed=1, pernas=None, cauda=True):
    """A heavy white ox at the walk under the yoke; 1.35 at the withers."""
    Q = Q.em(tag=tag); Q.grupo(.0065, (13, 26, 13), 3); el = lambda c, r, a=0., k=.08: Q.elip(c, r, _rz(a), k)
    el((-.10, .98, 0), (.64, .295, .270)); el((.42, .98, 0), (.34, .345, .270), -.1); el((-.62, 1.02, 0), (.32, .300, .255), .1); el((.38, 1.27, 0), (.26, .11, .13), -.12)
    Q.cap((-.55, 1.25, 0), (.25, 1.27, 0), .06, .07, .08); c = v3(cab); Q.cap((.52, 1.08, 0), c - v3(.06, .03, c[2] * .2), .270, .165, .10)
    el((-.72, 1.17, .13), (.10, .07, .07), .3); el((-.72, 1.17, -.13), (.10, .07, .07), .3); Q.fio([(.96, .92, c[2] * .6), (.86, .76, c[2] * .4), (.72, .66, 0), (.55, .66, 0)], [.060, .080, .080, .04], .06, None, (0, 0, 1), .5)
    P = pernas or dict(a=[(.44, .90, .15), (.50, .60, .16), (.66, .36, .16), (.56, .12, .16)], b=[(.44, .90, -.15), (.40, .60, -.16), (.38, .35, -.16), (.30, .12, -.16)],
            c=[(-.64, .95, .14), (-.56, .62, .17), (-.76, .42, .17), (-.70, .12, .17)], d=[(-.62, .95, -.14), (-.44, .62, -.16), (-.56, .40, -.16), (-.42, .12, -.16)])
    for n, L in P.items():
        L = [v3(q) for q in L]; tr = n in 'cd'; Q.cap(L[0], L[1], .185 if tr else .150, .092, .07); Q.cap(L[1], L[2], .088, .055, .03); Q.elip(L[2], (.060, .064, .056), k=.02); Q.cap(L[2], L[3], .047, .046, .02)
        Q.elip(L[3], (.056, .050, .054), k=.02); f = L[3]; d = un(L[3] - L[2])
        for z in (-.024, .024): Q.cap(f + (.012, -.040, z), f + (.030, -.085, z * 1.15), .034, .040, .004, 'casco')
    for s in (-1, 1):   # (the hide: the ribs under it, the hollow of the flank)
        for i in range(5): x = .12 - .115 * i; Q.fio([(x + .05, 1.16, s * .245), (x, 1.00, s * .280), (x - .02, .82, s * .235)], [.004, .010, .004], .035, tira=True)
        Q.cap((-.66, 1.25, s * .12), (-.50, 1.21, s * .17), .045, .030, .08)
    if cauda:
        Q.curva([(-.90, 1.16, 0), (-1.00, 1.08, .02), (-1.02, .85, .04), (-1.00, .62, .05)], [.042, .030, .022, .020], k=.02)
        [Q.curva([(-1.00, .66, .05), (-1.02 + (i - 3) * .016, .52, .06), (-1.00 + (i - 3) * .030, .36, .05)], [.016, .024, .003], k=.006, m=3) for i in range(7)]
    Q.grupo(); cabeca_boi(Q.em(c, olha if olha is not None else gira(pi / 2, .35)), tag, seed); return Q


def cabrito(Q, cab=(.30, .62, .02), olha=None, tag='cabrito', seed=1, pernas=None, pelos=1100):
    """A kid, all legs and ears, its small horns."""
    Q = Q.em(tag=tag); Q.grupo(); C = Couro(Q, tag, .04); C.elip((0, .40, 0), (.190, .095, .080), _rz(.10)); C.elip((.10, .41, 0), (.105, .105, .078)); C.elip((-.13, .39, 0), (.095, .092, .078)); c = v3(cab)
    C.cap((.13, .44, 0), c - v3(.015, .03, 0), .080, .052)
    P = pernas or dict(a=[(.12, .38, .045), (.10, .24, .050), (.12, .13, .050), (.115, .03, .050)], b=[(.12, .38, -.045), (.15, .24, -.05), (.20, .14, -.05), (.17, .03, -.05)],
            c=[(-.13, .38, .045), (-.10, .24, .055), (-.17, .14, .055), (-.15, .03, .055)], d=[(-.13, .38, -.045), (-.17, .25, -.05), (-.25, .15, -.05), (-.24, .03, -.05)])
    for n, L in P.items():
        L = [v3(q) for q in L]; C.cap(L[0], L[1], .062 if n in 'cd' else .050, .028); Q.cap(L[1], L[2], .027, .019, .012); Q.elip(L[2], .022, k=.01); Q.cap(L[2], L[3], .0155, .0165, .008)
        [Q.cap(L[3] + (.004, -.005, z), L[3] + (.013, -.026, z * 1.2), .0115, .0140, .002, 'casco') for z in (-.009, .009)]
    Q.curva([(-.21, .43, 0), (-.25, .47, .01), (-.27, .52, .015)], [.024, .022, .004], k=.015)
    if pelos: P_, N_ = C.semeia(pelos, seed, None, None, .6); C.pelo(P_, N_, lambda p: v3(-1, -.75, 0), .046, .0062, seed, f=.45, torce=.5)
    H = Q.em(c, olha if olha is not None else gira(pi / 2, .1), 1., tag); H.grupo(); H.elip((0, .010, 0), (.044, .046, .054), k=.02); H.cap((0, .000, .035), (0, -.022, .110), .036, .023, .025)
    H.elip((0, -.022, .118), (.021, .018, .018), k=.012); H.cap((0, -.026, .03), (0, -.040, .100), .022, .013, .015); H.elip((0, -.018, .134), (.012, .008, .006), k=.004, tag='nariz')
    for s in (-1, 1):
        H.fio([(0, -.036, .134), (s * .016, -.036, .112), (s * .022, -.028, .085)], [.0012, .0018, .0008], .003, tira=True); O = H.em(); O.grupo(); e = v3(s * .0365, .014, .042)
        O.elip(e, .0110, k=.001, tag='olho-boi'); O.elip(e + v3(s * .0075, .004, .0060), .0030, k=.001, tag='luz')
        O.fio([e + (-s * .005, -.003, .014), e + (s * .004, .0105, .006), e + (s * .005, .002, -.013)], [.0018, .0032, .0016], .002)
        E = H.em(); E.grupo(); a = v3(s * .040, .018, -.012); d = un((s, -.32, .10)); E.cap(a, a + d * .045, .012, .021, .008, tag, (0, .35, 1), .4)
        E.cap(a + d * .045, a + d * .098, .021, .004, .008, tag, (0, .35, 1), .4); E.cap(a + d * .02 + v3(0, 0, .009), a + d * .075 + v3(0, 0, .007), .010, .003, .004, 'orelha-dentro', (0, .35, 1), .4, tira=True)
        H.curva([(s * .017, .048, -.008), (s * .021, .074, -.016), (s * .024, .094, -.032)], [.0115, .0085, .0016], k=.005, tag='chifre', m=3)
    [H.curva([(0, -.040, .098 - i * .006), (g_, -.060, .100 - i * .008), (g_ * 1.5, -.082, .092 - i * .008)], [.005, .006, .001], k=.003, m=2) for i, g_ in enumerate((-.006, .006, 0))]; return Q


def cabeca_cavalo(Q, tag='cavalo', crina='crina', seed=1, freio='ouro', boca=.0):
    """The horse's dry head: z out along the nose, .60 long; the bridle of gold, the forelock."""
    Q = Q.em(tag=tag); g = np.random.default_rng(seed); Q.elip((0, .020, .010), (.082, .095, .110), k=.04); Q.cap((0, .040, .06), (0, .004, .40), .070, .046, .04)
    Q.cap((0, .062, .10), (0, .036, .40), .040, .026, .03); Q.elip((0, -.012, .465), (.055, .052, .066), k=.03, tag='focinho'); Q.elip((0, -.066 - boca * .03, .445), (.034, .022, .046), k=.014, tag='focinho')
    Q.cap((0, -.095, .10), (0, -.062 - boca * .03, .41), .048, .028, .03)
    for s in (-1, 1):
        Q.elip((s * .050, -.066, .055), (.036, .105, .105), k=.03); Q.cap((s * .058, .012, .13), (s * .042, -.004, .36), .024, .016, .03); Q.elip((s * .062, -.030, .235), (.018, .032, .075), k=.03, tira=True)
        Q.elip((s * .034, .014, .512), (.021, .026, .022), k=.012, tag='focinho'); Q.elip((s * .038, .016, .526), (.0125, .0185, .020), _rz(s * .4), .006, tag='breu', tira=True)
        Q.fio([(0, -.048, .510), (s * .028, -.050, .490), (s * .042, -.046, .430)], [.002, .0036, .0015], .006, tira=True)
        Q.elip((s * .076, .046, .150), (.024, .020, .032), k=.014, tira=True); Q.cap((s * .058, .074, .125), (s * .078, .066, .180), .0155, .011, .016); O = Q.em(); O.grupo(); c = v3(s * .0665, .044, .150)
        O.elip(c, (.0175, .0195, .0225), k=.001, tag='olho-boi'); O.elip(c + v3(s * .0150, .0085, .0060), .0042, k=.001, tag='luz')
        O.fio([c + (s * .006, -.004, .026), c + (s * .0150, .0165, .012), c + (s * .010, .010, -.022)], [.003, .0060, .003], .004)
        O.fio([c + (s * .006, -.004, .026), c + (s * .0150, -.0150, .006), c + (s * .010, .004, -.022)], [.0025, .0045, .0025], .004)
        E = Q.em(); E.grupo(); a = v3(s * .046, .098, -.012); d = un((s * .16, 1, .10)); E.cap(a, a + d * .050, .024, .026, .015, tag, (s * .3, 0, 1), .6)
        E.cap(a + d * .050, a + d * .135, .026, .004, .012, tag, (s * .3, 0, 1), .6)
        E.cap(a + d * .030 + v3(s * .004, 0, .017), a + d * .105 + v3(s * .002, 0, .012), .013, .003, .004, 'orelha-dentro', (s * .3, 0, 1), .5, tira=True)
        if freio:
            B = Q.em(); B.grupo(); B.fio([(s * .030, .108, .030), (s * .086, .060, .055), (s * .092, -.040, .120), (s * .066, -.040, .300)], .0078, .002, freio)
            B.elip((s * .094, -.004, .092), (.010, .020, .020), k=.002, tag=freio); B.elip((s * .068, -.036, .306), (.010, .018, .018), k=.002, tag=freio)
    if freio:
        B = Q.em(); B.grupo(); B.fio([(cos(a) * .068, -.016 + sin(a) * (.074 if sin(a) > 0 else .082), .300) for a in np.linspace(0, 2 * pi, 21)], .0080, .002, freio)
        B.fio([(-.086, .060, .060), (-.050, .108, .075), (0, .118, .082), (.050, .108, .075), (.086, .060, .060)], .0085, .002, freio); B.elip((0, .108, .118), (.024, .012, .030), _rx(.2), .002, freio)
        B.fio([(0, .118, .085), (0, .092, .20), (0, .062, .300)], .0060, .002, freio)
    Q.grupo()
    for i in range(9): x = (i - 4) * .010; s = 1 if i % 2 else -1; Q.fio([v3(x, .122, -.030), v3(x * 1.8, .138, .030), v3(x * 2.6 + s * .006, .112, .100), v3(x * 2.2 - s * .008, .088 - .004 * abs(i - 4), .160)], [.010, .014, .011, .002], .004, crina)
    return Q


def corcel(Q, cab=None, ergue=0, seed=1, tag='cavalo', crina='crina', lado=1, pescoco=None, cauda=True, boca=0.):
    """A white horse of the triumph, collected, its neck arched: x forward, 1.45 at the withers. cab: the turn of its head; ergue: which fore leg is lifted (1, -1, 0)."""
    Q = Q.em(tag=tag); Q.grupo(.0050, (11, 9, 11), 3); el = lambda c, r, a=0., k=.08: Q.elip(c, r, _rz(a), k); el((0, 1.05, 0), (.58, .275, .245)); el((.40, 1.07, 0), (.30, .310, .235), -.2)
    el((-.50, 1.12, 0), (.32, .285, .255), .1); el((.22, 1.33, 0), (.24, .10, .10), -.2); N = curva3(pescoco or [(.42, 1.18, 0), (.66, 1.42, 0), (.80, 1.68, 0), (.83, 1.84, 0)], 5)
    w = np.interp(np.linspace(0, 1, len(N)), [0, .35, .8, 1], [.235, .180, .120, .100])
    Q.fio(N, w, .08, None, (0, 0, 1), .56)
    for s in (-1, 1): Q.elip((.60, 1.02, s * .095), (.105, .165, .100), _rz(.2), .035); Q.elip((.46, 1.10, s * .165), (.13, .21, .07), _rz(-.35), .05); Q.cap((.62, 1.18, s * .05), (.78, 1.62, s * .045), .045, .028, .04)
    P = {}
    for s in (-1, 1):
        sobe = ergue == s
        P['a%d' % s] = [(.46, .98, s * .14), (.52, .72, s * .15), (.80, .66, s * .15), (.70, .38, s * .15)] if sobe else [(.46, .98, s * .14), (.50, .70, s * .15), (.52, .44, s * .15), (.51, .16, s * .15)]
        P['t%d' % s] = [(-.56, 1.05, s * .13), (-.42, .74, s * .16), (-.66, .52, s * .16), (-.58, .16, s * .16)] if s > 0 else [(-.54, 1.05, s * .13), (-.34, .74, s * .16), (-.50, .50, s * .16), (-.34, .16, s * .16)]
    for n, L in P.items():
        L = [v3(q) for q in L]; tr = n[0] == 't'; Q.cap(L[0], L[1], .175 if tr else .125, .080 if tr else .066, .07); Q.cap(L[1], L[2], .070 if tr else .060, .046, .03); Q.elip(L[2], (.052, .056, .050), k=.02)
        Q.cap(L[2], L[3], .036, .038, .02); d = un(L[3] - L[2]); f = L[3]; Q.elip(f, (.046, .042, .044), k=.02); h = d * .5 + v3(.55, -.6, 0) if tr or n[0] == 'a' and ergue != int(n[1:]) else d; h = un(h)
        Q.cap(f, f + h * .075, .038, .042, .02); Q.cap(f + h * .085, f + h * .135, .050, .060, .004, 'casco')
    Q.grupo(); Q.fio([(-.02, 1.20, -.262), (.36, 1.16, -.255), (.60, 1.13, -.205), (.715, 1.11, -.09), (.725, 1.105, 0), (.715, 1.11, .09), (.60, 1.13, .205), (.36, 1.16, .255), (-.02, 1.20, .262)], .030, .004, 'arreio', (0, 1, 0), 1.6)
    for z in (-.215, -.125, 0, .125, .215):
        x = .735 - .52 * abs(z) ** 1.5 * 2.2; Q.elip((x, 1.11, z), (.016, .040, .040) if z else (.022, .060, .060), k=.003, tag='ouro')
        Q.cap((x, 1.07, z), (x + .004, .985 if z else .95, z), .012, .024 if z else .030, .004, 'ouro')
    Q.grupo(); g = np.random.default_rng(seed + 9)
    for fila, lado in ((0, lado), (1, lado), (1, -lado)):   # (the mane, lock on lock down both sides of the crest)
        for i in range(17):
            u = .16 + .82 * i / 16; p = ao_longo(N, u); t = un(ao_longo(N, min(u + .03, 1)) - ao_longo(N, u - .03)); c = v3(-t[1], t[0], 0); W_ = np.interp(u, np.linspace(0, 1, len(w)), w); b = p + c * W_ * .97
            z = lado * (1 if fila else .55); L = g.uniform(.17, .25); s = g.choice((-1, 1))
            Q.fio([b, b + v3(-.005, .010, z * .055), b + v3(.012 * s, -L * .45, z * (.70 * W_ + .030)), b + v3(-.016 * s, -L, z * (.70 * W_ + .028))], [.014, .021, .018, .003], .006, crina)
    if cauda: [Q.curva([(-.78, 1.24, 0), (-.95, 1.22, (i - 3) * .015), (-1.02, .95, (i - 3) * .030), (-.98 + .02 * (i % 2), .60, (i - 3) * .035)], [.030, .036, .028, .004], k=.010, tag=crina) for i in range(7)]
    Q.grupo(); cabeca_cavalo(Q.em(N[-1] + v3(.045, .015, 0), cab if cab is not None else gira(pi / 2, .95), 1.22), tag, crina, seed, boca=boca); return Q
