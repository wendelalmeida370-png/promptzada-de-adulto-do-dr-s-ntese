# romano_b_corpo: people of clay for the cameos of hand B — the face with its lids and lips, the hair and the beard in drilled locks, the hand
# that holds, the body posed by where its hands and feet are, and what is worn: the tunic, the cloak in heavy folds, the cuirass, the helmets.
# A head is .25 from chin to crown; its place stands in the middle of the skull, x to its left hand's side as seen (right on the sheet), z out of the face.
from romano_b_barro import *
from romano_b_barro import _rx, _ry, _rz


# ------------------------------ the head ------------------------------
def rosto(Q, velho=0., gordo=0., nariz=0., queixo=0., boca=0., bravo=0., olha=(0., 0.), ri=0., pele='pele', olhos=True, orelha=True, abre=1., sobr='cabelo', pescoco=True):
    """The face and the skull. boca: open (0..1); bravo: the brows drawn down (−: raised, afraid); olha: where the eyes look; ri: the corners of the mouth."""
    Q = Q.em(tag=pele); g, v = gordo, velho; b = boca * .020; br = bravo
    Q.elip((0, .035, -.014), (.077, .092, .100), k=.02); Q.elip((0, .044, .036), (.063, .056, .054), k=.03)
    Q.elip((0, -.038 - b * .3, .024), (.061 + .010 * g, .072 + b * .4, .062), k=.03); Q.elip((0, -.106 - b, .066 + queixo * .004), (.021, .016, .016), k=.022)
    for s in (-1, 1):
        Q.cap((s * .058, -.032, -.008), (s * (.055 + .008 * g), -.066 - b * .5, .006), .014, .015, .03); Q.cap((s * (.055 + .008 * g), -.066 - b * .5, .006), (s * .019, -.108 - b, .058), .015, .013, .028)
        Q.elip((s * .045, -.020 + .004 * ri, .058), (.021 + .004 * g, .015, .019), k=.028)                                    # the cheekbone
        Q.cap((s * .058, -.014, .042), (s * .0715, -.006, .002), .0125, .0100, .022); Q.elip((s * (.036 + .004 * g), -.046, .046), (.026, .034, .024 - .006 * v), k=.03)
        if g > 0: Q.elip((s * .040, -.055, .056), (.022, .024, .018 + .008 * g), k=.03)
        Q.cap((s * .010, .017 - .004 * br, .0905), (s * .030, .022 + .001 * br, .0855), .0105, .0100, .014); Q.cap((s * .030, .022 + .001 * br, .0855), (s * .053, .015 + .006 * br, .066), .0100, .0080, .014)   # the brow
        Q.elip((s * .0305, .000, .0935), (.0205, .0125, .0170), _rz(-s * .10), .012, tira=True)                              # the socket
    # the nose: the bridge, the ball, the wings
    n = nariz * .008; Q.cap((0, .014, .088), (0, -.030, .108 + n), .0088, .0105, .011); Q.elip((0, -.0355, .111 + n), (.0112, .0100, .0118), k=.008)
    if nariz > .4: Q.elip((0, -.010, .103 + n * .6), (.008, .012, .008), k=.012)
    for s in (-1, 1): Q.elip((s * .0125, -.0390, .098 + n * .4), (.0080, .0078, .0105), k=.006); Q.elip((s * .0068, -.0475, .104 + n * .6), (.0036, .0040, .0052), k=.004, tira=True)
    # the mouth: the mound of the teeth, the lips, the parting
    Q.elip((0, -.069 - b * .5, .077), (.033, .022 + b * .5, .017), k=.020); l = 'labio'; c = .0285 + .003 * ri; h = .005 * ri; y0 = -.0635 + b * .10; y1 = -.0755 - b * .95
    for s in (-1, 1):
        Q.fio([(0, y0, .0980), (s * .009, y0 + .0022, .0972), (s * c * .7, y0 - .0025, .0905), (s * c, -.0690 + h - b * .3, .0785)], [.0036, .0041, .0030, .0016], .005, l)
        Q.fio([(0, y1, .0958), (s * .010, y1 + .0008, .0943), (s * c * .7, y1 + .0035, .0882), (s * c, -.0695 + h - b * .3, .0780)], [.0046, .0046, .0034, .0015], .005, l)
        Q.fio([(s * .017, -.040, .092), (s * .029, -.054, .0835), (s * .033, -.070, .074)], [.002, .0030 + .002 * v, .0015], .006, tira=True) if v or ri else None
    if boca > .12:
        Q.elip((0, (y0 + y1) / 2, .100), (.0195 + .005 * ri, max(.002, (y0 - y1) / 2 - .0052), .024), k=.003, tag='boca', tira=True); Q.elip((0, y0 - .0054, .0850), (.017 + .004 * ri, .0050, .0065), k=.001, tag='dente')
    else: Q.fio([(-c * 1.05, -.0692 + h, .079), (-c * .5, -.0688, .0940), (0, -.0700, .0990), (c * .5, -.0688, .0940), (c * 1.05, -.0692 + h, .079)], [.0010, .0017, .0017, .0017, .0010], .003, tira=True)
    if v:   # (the years: the brow furrowed, the bags, the hollow of the temples)
        for i in range(3): Q.fio([(-.036, .040 + i * .013, .083 - i * .006), (0, .043 + i * .013, .0935 - i * .006), (.036, .040 + i * .013, .083 - i * .006)], [.0008, .0018 * v, .0008], .004, tira=True)
        for s in (-1, 1):
            Q.fio([(s * .018, -.013, .0850), (s * .032, -.0165, .0835), (s * .044, -.010, .0740)], [.001, .0022 * v, .001], .005, tira=True); Q.elip((s * .066, .020, .040), (.014, .020, .020), k=.02, tira=True)
            Q.elip((s * .044, -.052, .066), (.016, .022, .012), k=.02, tira=True)
    if br > .3:
        for s in (-1, 1): Q.cap((s * .0055, .020, .100), (s * .0065, .036, .096), .0016, .0010, .004, tira=True)
    if olhos:
        O = Q.em(); O.grupo()
        for s in (-1, 1):
            c0 = v3(s * .0305, -.0010, .0715); O.elip(c0, .0142, k=.001, tag='olho'); d = un((s * .06 + olha[0] * .5, -.02 + olha[1] * .5, 1)); O.elip(c0 + d * .0118, .0062, k=.001, tag='iris')
            O.elip(c0 + d * .0180, .0032, k=.001, tag='pupila', tira=True)
            a = .0062 * abre - .002 * max(br, 0)
            O.fio([c0 + (-s * .0155, -.0035, .0070), c0 + (-s * .0080, a * .72, .0132), c0 + (0, a, .0146), c0 + (s * .0090, a * .62, .0124), c0 + (s * .0165, -.0030, .0050)], [.0016, .0027, .0031, .0028, .0016], .004)
            O.fio([c0 + (-s * .0155, -.0035, .0070), c0 + (-s * .0070, -.0078, .0116), c0 + (s * .0040, -.0088, .0120), c0 + (s * .0165, -.0030, .0050)], [.0014, .0020, .0022, .0014], .004)
            O.fio([c0 + (-s * .0205, .0125 - .005 * br, .0200), c0 + (0, .0205 - .001 * br, .0185), c0 + (s * .0220, .0150 + .003 * br, .0040)], [.0030, .0036, .0016], .006, sobr) if sobr != 'pele' else None
    if orelha:
        for s in (-1, 1):
            E = Q.em((s * .0765, -.004, -.010), _ry(s * .35), espelha=s < 0); E.elip((0, .002, 0), (.0070, .0270, .0165), _rx(-.18), .008)
            E.elip((.006, .003, .002), (.006, .0185, .0095), _rx(-.18), .003, tira=True); E.elip((.003, -.022, .004), (.006, .009, .008), k=.005)
    if pescoco: Q.cap((0, -.070, -.030), (0, -.200, -.045), .047 + .006 * g, .056 + .008 * g, .02); [Q.cap((s * .050, -.055, -.022), (s * .014, -.188, .012), .012, .010, .016) for s in (-1, 1)]; Q.elip((0, -.130, .010), (.010, .014, .012), k=.015)
    return Q


def mechas(Q, raizes, fluxo, comp=.050, r=.0075, cr=(0, .035, -.014), er=(.080, .095, .103), enrola=1.1, seg=4, seed=1, tag='cabelo', sobe=.004, k=.0035, vario=.25, solta=.0, risca=True):
    """Locks laid over a skull (an ellipsoid at cr, of radii er): from each root (a way out of its middle) a tapering curl that follows fluxo(p, n) → a way."""
    g = np.random.default_rng(seed); cr, er = v3(cr), v3(er)
    for i, u in enumerate(raizes):
        u = un(u); p = cr + er * u; s = 1 if (i % 2) else -1; L = comp * g.uniform(1 - vario, 1 + vario); P = []; giro = s * enrola * g.uniform(.6, 1.2)
        n = un(u / er); t = un(fluxo(p, n) - n * (fluxo(p, n) @ n)); a = -giro * .45
        for j in range(seg + 1):
            q = (p - cr) / er; q = q / max(np.linalg.norm(q), 1e-6); base = cr + er * q; n = un(q / er); f = j / seg; P.append(base + n * (sobe + r * (.55 + .5 * sin(pi * min(f * 1.2, 1))) + solta * f * f))
            w = np.cross(n, t); a = giro * (f - .4) * 1.6; p = P[-1] + (t * cos(a) + w * sin(a)) * L / seg
        Q.fio(P, [r * .55, r * 1.05, r, r * .72, r * .18], k, tag)
        if risca and r > .005: Q.fio([x + un(x - cr) * r * .95 for x in P[:-1]], [r * .10, r * .20, r * .16, r * .06], r * .25, tira=True)
    return Q


def esfera(n, seed=0, vira=0.):
    """n ways spread evenly over a sphere."""
    i = np.arange(n) + .5; y = 1 - 2 * i / n; a = i * pi * (3 - sqrt(5)) + vira; r = np.sqrt(1 - y * y); return np.stack([r * np.cos(a), y, r * np.sin(a)], 1) + np.random.default_rng(seed).normal(0, .03, (n, 3))


def cabelo(Q, jeito='curto', seed=1, tag='cabelo', n=330, testa=.60, r=.0080, comp=.050):
    """curto: Augustan locks combed from the crown forward and down; crespo: small snail curls; longo: to the nape and the shoulders; calvo: the wreath of hair of the old."""
    U = esfera(n if jeito != 'crespo' else int(n * 1.5), seed); y, z, x = U[:, 1], U[:, 2], np.abs(U[:, 0])
    lin_ = np.where(z > .1, testa - .55 * np.clip(x - .45, 0, 1) - .25 * np.clip(x - .75, 0, 1) * 3, np.where(z > -.25, .05 - .1 * (z < 0), -.75)); fica = y > lin_
    if jeito == 'calvo': fica &= (y < .50) & (z < .62) & (y > -.6)
    U = U[fica]; U = U[np.argsort(U[:, 1])]                                                                                # (from the nape up: each over the one below)
    coroa = un((0, .80, -.45)); Q.grupo(); Q.elip((0, .036, -.016), (.0815, .0965, .1040), k=.01, tag=tag) if jeito != 'calvo' else None
    if jeito != 'calvo': Q.elip((0, .004, .078), (.094, .068, .064), k=.012, tira=True)
    f = lambda p, n: (p - v3(0, .035, -.014)) - coroa * .10
    if jeito == 'crespo': mechas(Q, U, f, .036, r * .95, enrola=4.2, seg=6, seed=seed, tag=tag, sobe=.005)
    else: mechas(Q, U, f, comp * (1.7 if jeito == 'longo' else 1), r, enrola=1.5, seed=seed, tag=tag, seg=5)
    if jeito == 'longo':
        g = np.random.default_rng(seed + 5)
        for i in range(26):
            a = pi * (.98 + 1.04 * i / 25); q = v3(cos(a) * .078, -.02, -.012 + sin(a) * .088); L = g.uniform(.13, .20); s = 1 if i % 2 else -1
            Q.curva([q, q + (cos(a) * .012, -L * .35, sin(a) * .010 + s * .006), q + (cos(a) * .016 + s * .007, -L * .7, sin(a) * .016), q + (cos(a) * .006, -L, sin(a) * .010 + s * .006)], [.008, .0105, .008, .002], k=.004, tag=tag, m=3)
    return Q


def barba(Q, comp=.045, seed=1, tag='barba', n=150, r=.0076, bigode=True, enrola=2.0, boca=0.):
    """The beard: curls row on row from the ears round the jaw, the longest at the chin; the moustache over the lip."""
    g = np.random.default_rng(seed); b = boca * .020; Q.grupo(); P = []
    for j in range(5):
        f = j / 4; m = int(n / 5 * (1 - .25 * f))
        for i in range(m):
            t = -1 + 2 * (i + .5 * (j % 2) + .25) / m; a = t * 1.62
            q = v3(sin(a) * (.067 - .012 * f), -.030 - .078 * (1 - abs(t) ** 1.7) * (.45 + .55 * f) - .010 * f - b * (1 - abs(t)) * f, -.004 + cos(a) * (.076 - .012 * f) * (1 if abs(t) < .9 else .8))
            P.append((f, abs(t), a, q))
    Q.elip((0, -.075 - b * .7, .040), (.054, .046, .046), k=.02, tag=tag); Q.elip((0, -.066 - b * .5, .100), (.027, .017 + b * .5, .040), k=.008, tira=True)
    for f, t, a, q in sorted(P, key=lambda e: e[3][1]):   # (the lowest first: each row falls over the one below it)
        if t < .30 and q[1] > -.090 - b: continue
        L = comp * (.55 + .65 * (1 - t)) * g.uniform(.8, 1.2); s = 1 if g.random() < .5 else -1; d = v3(sin(a) * .18, -1, cos(a) * .22); w = v3(cos(a), 0, -sin(a)) * s; out = v3(sin(a), 0, cos(a)); C = [q]
        for i in range(1, 6): u = i / 5; C.append(q + d * L * u * (1 - .25 * u) + w * L * .20 * sin(u * enrola * 2.4) + out * (.004 + .012 * sin(pi * u)))
        Q.fio(C, [r * .8, r * 1.1, r, r * .8, r * .2], .004, tag); Q.fio([c + out * r * .9 for c in C[:-1]], [r * .08, r * .18, r * .05], r * .25, tira=True)
    if bigode:
        for s in (-1, 1):
            [Q.curva([(s * .002, -.0545 - i * .002, .1025 - i * .001), (s * (.014 + i * .002), -.0590 - i * .0015, .0985), (s * (.027 + i * .002), -.071 - i * .003 - b * .4, .0850),
                    (s * (.031 + i * .003), -.086 - i * .004 - b * .7, .0760)], [.0036, .0052, .0044, .0012], k=.003, tag=tag, m=3) for i in range(2)]
    return Q


def louro(Q, tag='ouro', n=13, y=.066, folha=.030, inclina=.28):
    """The wreath round the head, two sprays that meet over the brow."""
    Q.grupo(); cr, er = v3(0, .035, -.014), v3(.090, .10, .114)
    for s in (-1, 1):
        L = []
        for i in range(n + 1): a = s * (.10 + 2.55 * i / n); q = v3(sin(a) * er[0], y - .035 - (1 - cos(a)) * .5 * inclina * .11 + .018, cr[2] + cos(a) * er[2]); L.append(q)
        Q.fio(L, .0028, .002, tag)
        for i in range(n):
            q, t = L[i + 1], un(L[i] - L[i + 1]); o = un(q - v3(0, q[1], cr[2]))
            for m, up in enumerate((.75, -.62, .05)):
                d = un(t * 1.0 + v3(0, 1, 0) * up + o * .28); e = q + d * folha * .55 + o * .002 * (m == 2)
                Q.elip(e, (folha * .60, folha * .21, folha * .10), np.stack([d, un(np.cross(o, d)), un(np.cross(d, np.cross(o, d)))], 1), .001, tag)
                Q.cap(q + o * .003, q + d * folha * 1.05 + o * .004, .0010, .0005, .001, tira=True)
    return Q


# ------------------------------ the hand ------------------------------
def mao(Q, punho, vem, eixo=None, palma=None, k=1., lado=1, abre=0., tag='pele', dedos=None):
    """A hand at the wrist `punho`, the forearm coming along `vem`. eixo: the shaft it grips (its way; the thumb's end first) — a fist round it;
    without a shaft, an open hand whose palm looks to `palma`, its fingers bent by `abre` (0 straight … 1 closed) and a little apart. → the middle of the grip."""
    vem = un(vem); k = k * 1.0
    if eixo is not None:
        # (in H: y the shaft, z where the knuckles go, x the back or the palm)
        e = un(eixo); e = un(e - vem * (e @ vem) * .80); d = un(vem - e * (vem @ e)); n = np.cross(d, e) * lado; H = Q.em(punho, np.stack([np.cross(e, d), e, d], 1), k, tag); s = lado
        c = v3(0, 0, .072); H.elip((s * .008, 0, .038), (.021, .040, .040), k=.015); H.cap((0, 0, -.02), (0, 0, .02), .027, .029, .02)
        for i in range(4):
            y = .031 - .0205 * i; w = .0112 - .0008 * (i == 3); a = [(s * .020, y, .060), (s * .017, y, .092), (-s * .012, y, .103), (-s * .025, y, .083), (-s * .017, y, .064)]
            H.fio(a, [w * 1.05, w, w * .95, w * .9, w * .8], .004); H.elip((s * .0235, y, .070), .0085, k=.006)
        H.fio([(-s * .006, .030, .030), (-s * .026, .046, .050), (-s * .030, .036, .078)], [.016, .0125, .010], .010); return H.p(c)
    n = un(palma) if palma is not None else v3(0, 0, 1); n = un(n - vem * (n @ vem)); x = np.cross(vem, n); H = Q.em(punho, np.stack([x, vem, n], 1), k, tag); s = lado   # (y along the fingers, z the palm)
    H.cap((0, -.02, 0), (0, .02, 0), .026, .028, .02); H.elip((0, .050, 0), (.040, .046, .017), k=.015); D = dedos or [abre] * 4
    for i in range(4):
        x0 = -s * (.030 - .020 * i); p = v3(x0, .086 - .006 * abs(i - 1.4), .002); a0 = -s * (.16 - .11 * i) * (1 - D[i]); c = 0.; L = (.034, .040, .042, .036)[3 - i] if s > 0 else (.034, .040, .042, .036)[3 - i]; P = [p]
        for j in range(3): c += D[i] * (1.25 if j else .9) + .10; P.append(P[-1] + v3(sin(a0) * cos(c), cos(a0) * cos(c), sin(c)) * L * (1.05, .72, .58)[j])
        H.fio(P, [.0112, .0105, .0095, .0075], .006)
    H.fio([(s * .024, .022, .006), (s * .050, .044, .014), (s * .060, .074, .018 + .02 * abre)], [.017, .0125, .0090], .010); return H.p((0, .06, .02))


# ------------------------------ the body ------------------------------
def cotovelo(a, b, l1, l2, polo):
    """Where the elbow (or the knee) falls between two ends, on the side `polo` pulls it to; b brought within reach."""
    a, b = v3(a), v3(b); d = b - a; L = np.linalg.norm(d); m = (l1 + l2) * .998; u = d / max(L, 1e-6)
    if L > m: b = a + u * m; L = m
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = sqrt(max(l1 * l1 - x * x, 1e-6)); p = v3(polo); w = p - u * (p @ u); return a + u * x + un(w) * h, b


class Gente:
    """A grown person 1.75 tall in the world's own measures. quadril: where the hips stand; coluna: the way the trunk goes up; frente: where the breast looks;
    maos, pes: where wrists and ankles go (E: the figure's left, D: its right); the elbows and knees fall towards their poles."""
    def __init__(self, Q, quadril=(0, .95, 0), coluna=(0, 1, 0), frente=(0, 0, 1), maoE=None, maoD=None, peE=None, peD=None, cotE=(.6, -1, -.6), cotD=(-.6, -1, -.6), joE=(.1, 0, 1), joD=(-.1, 0, 1), cabeca=None, forte=1., bacia=None,
            torso=.50, alto=1.):
        self.Q = Q; self.g = forte; h = v3(quadril); y = un(coluna); z = v3(frente); z = un(z - y * (z @ y)); x = np.cross(y, z); self.h, self.y, self.z, self.x = h, y, z, x
        f2 = v3(bacia if bacia is not None else frente); f2[1] = 0; f2 = un(f2); xb = np.cross((0, 1, 0), f2); self.zb, self.xb = f2, xb
        L = dict(br=.295, an=.265, co=.43, ca=.425); self.peito = h + y * torso * .60; self.gola = h + y * torso; self.o = {}; self.c = {}; self.m = {}; self.cx = {}; self.j = {}; self.p = {}
        for l, s in (('E', 1), ('D', -1)):
            m = v3(dict(E=maoE, D=maoD)[l] if dict(E=maoE, D=maoD)[l] is not None else h + x * s * .27 + (0, -.10, .06)); o = self.gola + x * s * .180 * (.92 + .08 * forte) - y * .040; d = m - o
            o = o + y * max(0, un(d) @ y) * .055 + z * (un(d) @ z) * .03; self.o[l] = o
            self.c[l], self.m[l] = cotovelo(o, m, L['br'], L['an'], x * s * abs(v3(dict(E=cotE, D=cotD)[l])[0]) + y * v3(dict(E=cotE, D=cotD)[l])[1] + z * v3(dict(E=cotE, D=cotD)[l])[2])
            k = h + xb * s * .092; q = v3(dict(E=peE, D=peD)[l] if dict(E=peE, D=peD)[l] is not None else (k[0], h[1] - .855, k[2])); self.cx[l] = k; w = v3(dict(E=joE, D=joD)[l])
            self.j[l], self.p[l] = cotovelo(k, q, L['co'], L['ca'], xb * w[0] + v3(0, 1, 0) * w[1] + f2 * w[2])
        c = cabeca if cabeca is not None else gira(); self.Rc = c; self.nuca = self.gola + y * .045 + z * .005; self.cab = self.nuca + c @ v3(0, .155, .040); self.C = Q.em(self.cab, c)
    def tronco(self, tag='pele', nu=True):
        """The trunk with its muscles (what the cloth and the cuirass lie on)."""
        Q, g = self.Q, self.g; R = np.stack([self.x, self.y, self.z], 1); T = Q.em(self.h, R, 1., tag); B = Q.em(self.h, np.stack([self.xb, (0, 1, 0), self.zb], 1), 1., tag); self.T, self.B = T, B
        B.elip((0, .010, -.004), (.158, .115, .105), k=.05); T.elip((0, .165, .004), (.128 * g, .14, .090 * g), k=.06); T.elip((0, .345, -.002), (.163 * g, .165, .112 * g), k=.07)
        T.cap((-.135, .475, -.018), (.135, .475, -.018), .052 * g, k=.05); T.cap((0, .47, -.015), (0, .555, -.004), .062, .055, .04)
        if nu:
            for s in (-1, 1):
                T.elip((s * .076, .385, .080 * g), (.082, .060, .036 * g), _rz(s * .15), .022); T.elip((s * .120, .270, -.02), (.040, .12, .06), k=.04)
                for i in range(3): T.elip((s * .034, .245 - .070 * i, .078 * g), (.032, .030, .020), k=.016)
            T.cap((0, .43, .110 * g), (0, .10, .092 * g), .006, .005, .012, tira=True)
        return T
    def bracos(self, tag='pele', quais='ED', manga=0.):
        Q, g = self.Q.em(tag=tag), self.g
        for l in quais:
            o, c, m = self.o[l], self.c[l], self.m[l]; d = un(c - o); e = un(m - c); nb = un(np.cross(np.cross(d, e), d)) if np.linalg.norm(np.cross(d, e)) > .05 else self.z   # (the side the biceps stands on)
            Q.elip(o - d * .005, (.064 * g, .074 * g, .064 * g), eixo_y(d, nb), .04); Q.cap(o, c, .050 * g, .039 * g, .03); Q.elip(o * .52 + c * .48 + nb * .016, (.036 * g, .088, .036 * g), eixo_y(d, nb), .02)
            Q.elip(o * .56 + c * .44 - nb * .018, (.036 * g, .10, .032 * g), eixo_y(d, nb), .02)
            Q.elip(c - nb * .006, .037 * g, k=.02); Q.cap(c, m, .040 * g, .0265, .025); Q.elip(c * .74 + m * .26 + nb * .006, (.043 * g, .085, .040 * g), eixo_y(e, nb), .025)
        return self
    def pernas(self, tag='pele', quais='ED'):
        Q, g = self.Q.em(tag=tag), self.g
        for l in quais:
            h, j, p = self.cx[l], self.j[l], self.p[l]; d, e = un(j - h), un(p - j); n = un(np.cross(np.cross(e, d), d)) if np.linalg.norm(np.cross(d, e)) > .05 else self.zb; n = n if n @ self.zb > -.6 else -n
            Q.cap(h, j, .086 * g, .054 * g, .04); Q.elip(h * .55 + j * .45 + n * .022, (.068 * g, .17, .058 * g), eixo_y(d, n), .03); Q.elip(h * .22 + j * .78 + n * .018 + np.cross(d, n) * .022, (.032, .055, .030), eixo_y(d, n), .02)
            Q.elip(j + n * .018, (.040 * g, .046, .034), eixo_y(d, n), .018); Q.cap(j, p, .050 * g, .034, .03); t = un(np.cross(np.cross(e, n), e))
            Q.elip(j * .70 + p * .30 - t * .024, (.047 * g, .105, .044 * g), eixo_y(e, t), .025); Q.cap(j * .9 + p * .1 + t * .030, p + t * .012, .014, .012, .012)
            for s in (-1, 1): Q.elip(p + np.cross(e, t) * s * .026, .017, k=.012)
        return self
    def pes(self, dirE=None, dirD=None, tag='pele', sola='couro', quais='ED', cano=0.):
        """The feet: the arch, the toes, a sandal's sole and its straps."""
        for l, d in (('E', dirE), ('D', dirD)):
            if l not in quais: continue
            d = un(d if d is not None else self.zb); u = un(v3(0, 1, 0) - d * d[1]); x = np.cross(u, d); P = self.Q.em(self.p[l], np.stack([x, u, d], 1), 1., tag)
            P.grupo(); P.elip((0, -.045, -.030), (.030, .030, .032), k=.02); P.cap((0, -.020, .0), (0, -.052, .085), .032, .024, .03); P.elip((0, -.062, .110), (.040, .017, .040), k=.02); P.cap((0, .03, 0), (0, -.02, 0), .033, .034, .02)
            for i in range(5): P.elip(((i - 2) * .0165, -.066, .150 - .006 * abs(i - 1.2) ** 1.3), (.010, .010, .017), k=.006)
            P.grupo(); P.caixa((0, -.084, .050), (.043, .009, .118), q=.008, tag=sola)
            for z, y in ((.125, -.052), (.085, -.030), (.045, -.012)): P.fio([(-.043, -.075, z - .01), (-.028, y, z), (0, y + .012, z + .004), (.028, y, z), (.043, -.075, z - .01)], .0065, .003, sola)
            j, p = self.j[l], self.p[l]; e = un(j - p); w = un(np.cross(e, x)); K = self.Q.em(p, np.stack([np.cross(e, w), e, w], 1)); K.grupo()
            for i in range(cano): K.anel((0, .022 + i * .030, -.004), .0345 + .0022 * i, .0052, _rx(pi / 2 + (.22 if i % 2 else -.22)), tag=sola)
        return self


# ------------------------------ cloth ------------------------------
def panejado(Q, cima, baixo, n=14, r=(.012, .030), meio=(), tag='pano', seed=1, k=.022, vario=.45, m=5, fundo=.016, solta=.010, bainha=None, risca=.45, z=(0, 0, 1)):
    """Cloth that hangs or flies from the line `cima` to the line `baixo` (points of space): n heavy folds that run between them, some great, some small, the
    hollows cut sharp between. meio: [(how far down, (dx, dy, dz) that the cloth swells there)]; z: about where the eye is; bainha: the name of a border along the hem."""
    g = np.random.default_rng(seed); A, B = curva3(cima, 10), curva3(baixo, 10); w = np.exp(g.normal(0, vario, n)); u = (np.cumsum(w) - w / 2) / w.sum(); P = []; z = un(z)
    Me = lambda f: sum((v3(d) * np.exp(-((f - a) / .28) ** 2) for a, d in meio), np.zeros(3))
    esp = np.linalg.norm(np.diff(ao_longo(B, u), axis=0), axis=1).mean() if n > 1 else r[1]
    for i in range(n):   # (the sheet itself, low, and on it the backs of the folds)
        a, b = ao_longo(A, u[i]), ao_longo(B, np.clip(u[i] + g.normal(0, .25 / n), 0, 1)); f = np.linspace(0, 1, m + 1); fase = g.uniform(0, 6); lat = un(b - a); lado = un(np.cross(lat, z))
        C = np.array([a + (b - a) * t + Me(t) + lado * sin(fase + t * 4.2) * solta * t for t in f]); q = w[i] / w.mean(); P.append((C, q))
        Q.fio(C - z * fundo, np.interp(f, [0, .85, 1], [r[0] * 1.5, max(r[1] * 1.15, esp * .62), max(r[1] * .7, esp * .5)]), k * 1.3, tag, z, .5)
    for i, (C, q) in enumerate(P): Q.fio(C + z * .004, [r[0] * min(q, 1.25), (r[0] * .5 + r[1] * .5) * min(q, 1.35), r[1] * min(q, 1.45), r[1] * min(q, 1.45) * .9, r[1] * .55], k * .55, tag)
    if risca:
        for i in range(n - 1): D = (P[i][0] + P[i + 1][0]) / 2 + z * r[1] * .30; Q.fio(D[1:], [r[1] * .08, r[1] * risca * .5, r[1] * risca * .6], r[1] * .5, tira=True)
    if bainha: E = np.array([c[-1] for c, _ in P]) + z * r[1] * .4; Q.fio(E, r[1] * .62, .006, bainha)
    return Q
