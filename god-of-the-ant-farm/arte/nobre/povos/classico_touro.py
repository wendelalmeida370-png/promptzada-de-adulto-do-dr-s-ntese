# classico_touro: the winged bull of the first cities' gate, in the round — 3.2 m, a bearded king's face under a crown of horns, an eagle's
# wings, a bull's body —: the clay, and its painter. classico_fora.py packs it.
import os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.dirname(AQUI)) if p not in sys.path]
import forma as f
from relevo import hexa, lin
from egipcio_fora import rosto_rei

S0 = np.array([.40, 1.52])  # (the wing's root: z, y)
ANG = np.radians([68, 78, 90, 104, 120, 135, 150, 165, 180, 195, 207]); RAIO = np.array([.36, .48, .78, 1.22, 1.56, 1.74, 1.72, 1.50, 1.16, .82, .52]); TORCE = .46
O, E_ = (0, 2.585, .66), .97


def leque(z, y):
    """The wing's own coordinates: how far from its root, and the way — bent, so that the quills curl over at their tips."""
    dz, dy = z - S0[0], y - S0[1]; r = np.hypot(dz, dy); return r, np.arctan2(dy, dz) + TORCE * (r / 1.5) ** 2


def penas(r, a):
    """Rows of feathers over the fan: (how high, the row 0..3, the feather's number, across it −1..1, its tip's distance)."""
    n = np.array([13, 15, 17, 19]); lim = np.array([.99, .60, .385, .20]); H = np.zeros_like(r); fila = np.zeros_like(r); num = np.zeros_like(r); ac = np.zeros_like(r); bs = np.zeros_like(r)
    R1 = np.interp(a, ANG + TORCE * (RAIO / 1.5) ** 2, RAIO)
    for k in range(4):
        w = (ANG[-1] + .2 - ANG[0]) / n[k]; q = (a - ANG[0]) / w + .5 * (k % 2); i = np.floor(q); u = (q - i - .5) * 2; ponta = (R1 if k == 0 else np.minimum(lim[k] * 1.12, R1 * [1, .66, .46, .26][k])) * (1 - .085 * [1, 1.1, 1.3, 1.6][k] * u ** 2)
        d = r < ponta; borda = 1 - f.passo(.70, 1.0, np.abs(u)); haste = np.exp(-(u / .085) ** 2); fio = np.sin((r * [210, 230, 250, 280][k]) + np.abs(u) * 7) * (np.abs(u) > .12) * (np.abs(u) < .85)
        h = .009 + .012 * k + .0140 * borda + .009 * haste + .0011 * fio; h = h - .007 * f.passo(.035, 0, ponta - r)
        H = np.where(d, h, H); fila = np.where(d, k, fila); num = np.where(d, i, num); ac = np.where(d, u, ac); bs = np.where(d, ponta - r, bs)
    return H, fila, num, ac, bs


def cacho(p, q, c, vira=1):
    """Rows of small spiral curls over a plane, a cell c wide: how high (0..1)."""
    j = np.floor(q / c); x = p / c + .5 * (j % 2); i = np.floor(x); u, v = (x - i - .5) * 2, (q / c - j - .5) * 2; r = np.hypot(u, v); t = np.arctan2(v, u * np.where((i + j) % 2 > 0, 1, -1)); o = .5 + .5 * np.cos(t * vira - r * 7.2); return np.clip(1.12 - r ** 2.4, 0, 1) * (.35 + .65 * o)


def barro():
    from forma import Ellipsoid, RoundCone, RBox, Tubo, Custom, u, tira, rot_x, rot_y, rot_z
    E = lambda c, r, k=.05, R=None: u(Ellipsoid(c, r, R), k); C = lambda a, b, ra, rb, k=.05: u(RoundCone(a, b, ra, rb), k); X = lambda c, h, r=.02, k=0., R=None: u(RBox(c, h, r, R), k); T = lambda L, r, k=.01: u(Tubo(L, r), k)
    base = [X((0, .06, 0), (.60, .06, 1.17), .012), X((0, .72, -.04), (.17, .62, .66), .02, .03)]
    B = [E((0, 1.46, -.14), (.375, .43, .82), .05), E((0, 1.56, .46), (.42, .56, .40), .10), E((0, 1.94, .54), (.30, .42, .34), .10), C((0, 2.0, .50), (0, 2.42, .60), .25, .19, .08), C((0, 1.80, .30), (0, 1.86, -.72), .17, .15, .12), E((0, 1.40, .70), (.24, .34, .20), .10)]
    for i in range(5): B.append(tira(Ellipsoid((.385, 1.36, -.06 - .105 * i), (.05, .20, .016), rot_x(.22)), .035)); B.append(tira(Ellipsoid((-.385, 1.36, -.06 - .105 * i), (.05, .20, .016), rot_x(.22)), .035))
    for s in (-1, 1):
        # the shoulder and the straight foreleg: the forearm's cords, the knee's plate, the cannon, the fetlock, the cloven hoof
        B += [E((s * .25, 1.46, .46), (.185, .42, .27), .06), E((s * .245, 1.10, .60), (.150, .26, .175), .07), C((s * .245, 1.02, .62), (s * .240, .74, .63), .125, .098, .04), E((s * .240, .70, .665), (.098, .105, .098), .03), C((s * .240, .66, .64), (s * .240, .34, .64), .080, .070, .03), T([(s * .240, .64, .555), (s * .240, .34, .575)], [.034, .032], .03), E((s * .240, .315, .640), (.092, .066, .092), .03)]
        B += [tira(Tubo([(s * .275, 1.92, .80), (s * .285, 1.50, .90), (s * .20, 1.10, .84)], [.010, .020, .012]), .045), E((s * .275, 1.52, .66), (.110, .36, .16), .06)]
        # the haunch, the hock's angle, the hind cannon
        B += [E((s * .225, 1.48, -.70), (.200, .43, .33), .07), E((s * .245, 1.20, -.62), (.165, .30, .235), .07), C((s * .245, 1.08, -.66), (s * .240, .82, -.80), .150, .092, .05), E((s * .240, .78, -.835), (.080, .115, .088), .03), T([(s * .240, 1.02, -.90), (s * .240, .80, -.915)], [.026, .036], .04), C((s * .240, .74, -.82), (s * .240, .36, -.72), .080, .070, .03), E((s * .240, .315, -.70), (.092, .066, .094), .03)]
        for z in (.665, -.665):
            for q in (-1, 1): B.append(u(RoundCone((s * .240 + q * .050, .235, z - .01), (s * .240 + q * .056, .165, z + .055), .070, .080, flat=((1, 0, 0), .84)), .008))
            B += [tira(RBox((s * .240, .215, z + .10), (.008, .088, .13), .004), .008), E((s * .240, .315, z - .115), (.040, .034, .028), .015)]
    cauda = [T([(0, 1.78, -.90), (.02, 1.72, -1.02), (.05, 1.40, -1.06), (.06, 1.05, -1.04), (.05, .82, -1.02)], [.060, .052, .040, .036, .040], .03), E((.05, .66, -1.02), (.075, .23, .070), .03)]
    # the wings: a fan of quills lying on the flank, standing free over the back
    def asa(s):
        def d(Q):
            x, y, z = Q[:, 0] * s, Q[:, 1], Q[:, 2]; r, a = leque(z, y); R1 = np.interp(a, ANG + TORCE * (RAIO / 1.5) ** 2, RAIO); w = (ANG[-1] + .2 - ANG[0]) / 13; q = (a - ANG[0]) / w; v = (q - np.floor(q) - .5) * 2; b = r - R1 * (1 - .085 * v ** 2); la = np.maximum(ANG[0] - a, a - ANG[-1] - .1) * np.maximum(r, .05)
            fo = .478 - .05 * np.clip(r / 1.5, 0, 1) ** 2 - .10 * np.maximum(y - 2.2, 0); return np.maximum.reduce([b * .75, la, x - fo, fo - .105 + .040 * np.clip(r / 1.5, 0, 1) - x]) * .8
        return u(Custom(d, ((min(s * .22, s * .52), 1.0, -1.25), (max(s * .22, s * .52), 3.10, .75))), .012)
    W = [asa(1), asa(-1)]
    # the head: the king's broad face, the bull's ears, the hair in two masses on the shoulders, the beard down to the breast
    c, ol = rosto_rei(O, E_); c += [u(Ellipsoid(tuple(np.add(q, (0, 0, .012))), (.060, .033, .044)), .004) for q in ol]; H = lambda x, y, z: tuple(np.asarray(O) + np.array([x, y, z]) * E_)
    ba = [E(H(0, -.27, .15), (.178, .11, .10), .03), C((0, 2.26, .815), (0, 1.96, .860), .150, .100, .05), X((0, 2.09, .895), (.120, .195, .045), .035, .06, rot_x(-.10))]
    ba += [T([H(s * .008, -.082, .275), H(s * .070, -.098, .250), H(s * .125, -.150, .195)], [.016, .021, .010], .006) for s in (-1, 1)] + [T([H(s * .175, -.02, .120), H(s * .175, -.16, .120), H(s * .130, -.27, .150)], [.030, .045, .055], .012) for s in (-1, 1)]
    ca = [E(H(0, .06, -.06), (.235, .235, .235), .02)]
    for s in (-1, 1): ca += [C((s * .235, 2.56, .58), (s * .285, 2.24, .59), .085, .120, .05), E((s * .295, 2.12, .60), (.125, .115, .145), .04)]
    ca += [C(H(0, .0, -.18), (0, 2.02, .36), .20, .20, .08)]
    or_ = [u(Ellipsoid((s * .365, 2.575, .70), (.125, .046, .052), rot_z(-s * .28)), .02) for s in (-1, 1)] + [tira(Ellipsoid((s * .385, 2.575, .744), (.080, .020, .024), rot_z(-s * .28)), .010) for s in (-1, 1)]
    br = [T([(s * (.385 + .034 * np.cos(t)), 2.475 + .040 * np.sin(t), .70) for t in np.linspace(0, 2 * np.pi, 13)], [.0105] * 13, .0) for s in (-1, 1)]
    # the crown: a drum, a rim of upright plumes, two pairs of horns that close round it to the brow
    zc = O[2] - .02; dr = [u(RoundCone((0, 2.86, zc), (0, 2.90, zc), .20, .20), .0)]
    def tambor(Q): d = np.hypot(Q[:, 0], Q[:, 2] - zc); y = Q[:, 1]; a = np.arctan2(Q[:, 0], Q[:, 2] - zc); top = 3.125 + .030 * np.sqrt(np.abs(np.cos(a * 13))); return np.maximum.reduce([d - np.interp(y, [2.74, 3.00, 3.14], [.256, .268, .296]), y - top, 2.74 - y, np.where(y > 3.06, .205 - d, -1.)]) * .85
    dr = [u(Custom(tambor, ((-.33, 2.70, zc - .33), (.33, 3.20, zc + .33))), .006), E((0, 3.06, zc), (.12, .10, .12), .01)]
    ch = []
    for k in range(2):
        for s in (-1, 1): L = [(s * np.sin(t) * R, 2.790 + .095 * k + h, zc + np.cos(t) * R) for t, R, h in ((1.9, .258, .0), (1.45, .282, .0), (1.0, .296, .002), (.60, .302, .012), (.30, .306, .042), (.17, .302, .086))]; ch.append(T(L, [.034, .037, .034, .028, .019, .007], .004))
    return dict(base=base, corpo=B, cauda=cauda, asas=W, rosto=c, barba=ba, cabelo=ca, orelha=or_, brinco=br, coroa=dr, chifre=ch), ol


def molda(h):
    D, ol = barro(); m = f.barro([p for k in ('base', 'corpo', 'cauda', 'asas', 'cabelo', 'orelha', 'rosto', 'barba', 'coroa', 'brinco', 'chifre') for p in D[k]], h, coarse=6); V = m.V; X, Y, Z = V.T; q = lambda k, r=.006: f.perto(D[k], V, r); ps = f.passo
    ros = q('rosto'); ba = q('barba') * (1 - ros * (Y > 2.52) * (np.abs(X) < .09)); cor = q('coroa') * (Y > 2.73); chf = q('chifre', .004); bri = q('brinco', .004); ore = q('orelha', .004) * (np.abs(X) > .25) * (1 - bri); cab = q('cabelo') * (1 - ros) * (1 - ba) * (1 - cor) * (1 - ore); asa = q('asas', .008) * (np.abs(X) > .24) * (1 - cab); base = q('base') * (1 - asa); tuf = q('cauda') * (Y < .86)
    resto = (1 - asa) * (1 - cab) * (1 - ros) * (1 - ba) * (1 - cor) * (1 - ore) * (1 - base)
    r, a = leque(Z, Y); hp, fila, num, ac, bs = penas(r, a); N = m.N if m.N is not None else m.normais(); lado = ps(.35, .7, np.abs(N[:, 0]))
    # curls: on the breast between the shoulders, along the belly, down the haunch's edge, over the brow of the back
    peito = resto * ps(.50, .62, Z) * ps(.235, .205, np.abs(X)) * ps(1.05, 1.08, Y) * ps(2.10, 2.06, Y); barr = resto * ps(1.115, 1.10, Y) * ps(.97, .99, Y) * ps(-.42, -.40, Z) * ps(.30, .28, Z) * (np.abs(X) > .16); anca = resto * ps(.50, .75, np.abs(N[:, 0])) * ps(-.80, -.83, Z + .10 * (Y - 1.3)) * ps(-1.03, -1.00, Z) * ps(1.02, 1.05, Y) * ps(1.74, 1.70, Y); cc = np.maximum.reduce([peito, barr, anca])
    ch = np.where(peito > .01, cacho(X, Y, .094), cacho(Z, Y - .98, .066)); hb = np.where(np.floor((Y - 1.86) / .062) % 3 == 0, cacho(X, Y - 1.86, .062), .5 + .5 * np.sin(X * 150 + 1.4 * np.sin(Y * 55))); hc = np.where(Y < 2.20, cacho(np.where(np.abs(N[:, 0]) > .6, Z, X), Y, .074), .5 + .5 * np.sin(Y * 88 + 1.2 * np.sin((X + Z) * 45)))
    an = np.arctan2(X, Z - O[2] + .02); ros_ = np.hypot(((an * 9 / np.pi) % 1 - .5) * .094, Y - 2.995); hr = np.where(ros_ < .030, .5 + .5 * np.cos(np.arctan2(Y - 2.995, ((an * 9 / np.pi) % 1 - .5) * .094) * 8), 0) * cor * (Y < 3.04)
    plu = cor * (Y > 3.055) * np.abs(np.cos(an * 13)); fri = cor * np.maximum(ps(.007, .004, np.abs(Y - 3.045)), ps(.007, .004, np.abs(Y - 2.950)))
    m = m.desloca(asa * lado * hp + cc * (ch * .021 - .004) + ba * hb * .010 + cab * hc * .013 + hr * .010 + plu * .007 + fri * .006 + tuf * (.5 + .5 * np.sin(np.arctan2(X - .05, Z + 1.02) * 7 + Y * 26)) * .012 + chf * .003 * np.sin(np.hypot(X, Z - O[2]) * 0 + an * 60))
    m.marca(asa=asa * lado, fila=fila, num=num % 3, ac=ac, bs=bs, cacho=cc, ch=ch, barba=ba, hb=hb, cabelo=cab, hc=hc, rosto=ros, coroa=cor, rosa=(ros_ < .030) * cor * (Y < 3.04), fri=fri, plu=plu, chifre=chf, brinco=bri, orelha=ore, casco=resto * ps(.272, .262, Y) * (Y > .115), laje=base * (Y < .125), miolo=base * (Y > .125), tufo=tuf)
    return m


if __name__ == '__main__':
    import ver as w
    t0 = time.time(); m = molda(float(os.environ.get('PASSO', .016))); print('barro', len(m.F), '%.0f s' % (time.time() - t0), m.V.min(0).round(2), m.V.max(0).round(2), flush=True)
    w.argila(os.path.join(os.environ['NOBRE_RASCUNHO'], 'touro-argila.png'), m, vistas=((0, 3, 1), (35, 6, 1), (90, 3, 1), (160, 20, 1)), lado=560, perto=[((0, 2.6, .7), 1.3, 0, 0), ((0, 2.6, .7), 1.3, 45, 5), ((.4, 2.0, -.2), 2.2, 80, 5), ((0, 1.3, .7), 2.0, 25, 10)])
