# classico_corte_plano: the painter's hand of the first cities' lived palace — «a sala das mil taças» (the group 'corte',
# js/nobre-classico-corte-2.js): the partridges and the hoopoes in the myrtle (perdizes, perdizes-2: two lengths that are one), the
# little harbour of the study (porto, porto-2), the painted squares of the feast's floor (ondas-chao), the wall of clay cones (cones).
#   VENV/bin/python arte/nobre/povos/classico_corte_plano.py [what …] [--cru] [--pesa | --grava]
# --cru: only the paint, in a second, to look at the drawing. The rest is the bench's (oficina.py).
#
# The hand is that of classico_plano.py — the sheet (Tela), the dolphin, the fish, the lily are drawn there, once —; what is new is small
# and near: birds with their feathers, people a finger high who walk, row, carry and call to each other.
from classico_plano import *
from relevo import lin, hexa, borra, ruido
from PIL import Image

of = Oficina('classico', grupo='corte')
CRU = '--cru' in sys.argv
LINHA = '#2b1d1a'                                        # (the line of what is near the eye: the brush's red-black, not soot)
TRACO = '#43322d'                                        # (the floor's line, walked on)
AZ2, AZ3, OC2, ROS2, VD2, VD3 = '#86aeb5', '#5f98a8', '#dcab52', '#c9806a', '#7d9a62', '#41603f'


def olha(T, nome, f=1.):
    """The paint alone, as it lies on the sheet."""
    a = T.S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType); b = Image.new('RGB', (a.shape[1], a.shape[0]), CREME); I = Image.fromarray(a, 'RGBA'); b.paste(I, (0, 0), I); b.resize((int(b.width * f), int(b.height * f)), Image.LANCZOS).save(os.path.join(of.dir, nome + '-cru.png'))


def dupla(w, h, seed):
    """A sheet of two lengths (2 × w), each 2048 wide, that close one on the other."""
    F = Mural(2 * w, h, 4096 / (2 * w), CREME, 2, seed, True, False, W=4096, H=248); F.alma = np.broadcast_to(lin(hexa('#d6c8ab')), F.c.shape).astype(np.float32); return F


def parte(F, P, nome, w, h, raios=(.0025, .008)):
    """→ the two lengths, one over the other on one sheet, and their names."""
    A = F.assa(raios=raios); out = [np.concatenate([np.pad(q[:, i * 2048:(i + 1) * 2048], ((4, 4), (0, 0), (0, 0)), mode='edge') for i in (0, 1)], 0) for q in A]
    for i, n in enumerate((nome, nome + '-2')): y0 = 1 - (4 + i * 256) / 512; P.trim(n, nome, (y0 - 248 / 512, y0), h, w)
    return out


def volta_(T, L, faz):
    """What is drawn near an end is drawn at the other too."""
    for d in (-L, 0, L):
        with T.em(d): faz()


def junta(*ps):
    """Several outlines as one."""
    a = skia.Path(via(ps[0], True)) if not isinstance(ps[0], skia.Path) else skia.Path(ps[0])
    for p in ps[1:]: a = skia.Op(a, p if isinstance(p, skia.Path) else via(p, True), skia.kUnion_PathOp)
    return a


def roda(P, a, c=(0, 0)): P = np.asarray(P, float); q = P - c; return np.stack([q[:, 0] * cos(a) - q[:, 1] * sin(a), q[:, 0] * sin(a) + q[:, 1] * cos(a)], 1) + c


# ------------------------------ the partridge ------------------------------
def perdiz(T, x, y, k, vira=False, pose='anda', seed=0):
    """A rock partridge, 1 high at the crown when it walks: the round body, the grey-blue breast, the white throat in its black collar, the barred flank."""
    r = np.random.default_rng(seed); ln = .016
    pit, cab, ca, pes, solto = {   # (the body's tilt; the head's place and tilt; the feet: knee, foot; the lifted one last)
        'anda': (.18, (.40, .93), .02, (((-.06, .27), (-.13, .0)), ((.10, .28), (.20, .0))), 0),
        'alerta': (.42, (.27, 1.07), .10, (((-.05, .25), (-.06, .0)), ((.07, .25), (.10, .0))), 0),
        'bica': (-.34, (.62, .22), -1.05, (((-.08, .27), (-.12, .0)), ((.06, .26), (.05, .0))), 0),
        'olha': (.14, (.20, .98), pi - .05, (((-.05, .26), (-.09, .0)), ((.09, .26), (.12, .0))), 0),
        'corre': (-.02, (.58, .74), .04, (((-.16, .30), (-.40, .16)), ((.18, .30), (.30, .0))), 0),
        'senta': (.10, (.36, .62), .02, (), 0)}[pose]
    by = .30 if pose == 'senta' else .54; c0 = np.array([0, by]); B = lambda P: roda(np.asarray(P, float) + c0, pit, c0)
    with T.em(x, y, k, vira):
        def perna_(j, q, longe):
            c = '#8f3526' if longe else '#c4452c'; T.l([(j[0], .42), j, q], [.055, .038, .034], LINHA); T.l([(j[0], .42), j, q], [.036, .022, .020], c)
            if q[1] < .05:
                for e in ((.13, -.012), (.10, .030), (.06, -.035), (-.07, .0)): T.l([q, (q[0] + e[0], q[1] + e[1])], [.030, .018], LINHA); T.l([q, (q[0] + e[0] * .94, q[1] + e[1])], [.018, .008], c)
            else: [T.l([q, (q[0] + e[0], q[1] + e[1])], [.026, .012], c) for e in ((-.02, -.12), (-.07, -.10), (.03, -.10))]
        for i, (j, q) in enumerate(pes): perna_(j, q, i == 0)
        # the tail, its feathers one under the other
        for i in range(4): a = -.10 - i * .10; q = np.array([-.34, -.01 - i * .012]); T.f(B(np.stack([q + np.array([cos(pi + a) * u - sin(pi + a) * v, sin(pi + a) * u + cos(pi + a) * v]) for u, v in ((0, .05), (.26, .055), (.40, .035), (.435, 0), (.40, -.035), (.26, -.05), (0, -.05))])), ('#a8482e', '#8c3a26')[i % 2], LINHA, .010)
        corpo = B(curva([(.43, .03), (.40, -.10), (.27, -.24), (.02, -.31), (-.22, -.235), (-.40, -.09), (-.47, .02), (-.32, .145), (-.05, .25), (.20, .265), (.37, .17)], 9, True))
        cab = np.array(cab); m = 1 if cos(ca) > 0 else -1; H = lambda P: roda(np.asarray(P, float) * (1, m), ca) + cab
        N = curva([B([(.12, .08)])[0], B([(.31, .17)])[0] * .6 + (cab + H([(-.10, -.10)])[0] - cab) * .4 if pose != 'olha' else np.array([.25, .80]), H([(-.045, -.02)])[0]], 12); W = np.interp(np.linspace(0, 1, len(N)), (0, .45, 1), (.26, .27, .20)); pesc = fita(N, W, (1, 1))
        cr = H(curva([(.135, .012), (.10, .078), (.02, .112), (-.085, .078), (-.13, -.015), (-.08, -.095), (.03, -.10), (.105, -.052)], 7, True)); t_ = np.gradient(N, axis=0); t_ /= np.hypot(*t_.T)[:, None]; p0 = B([(-.16, .215)])[0]; i_ = int(len(N) * .55); d_ = np.array([-t_[i_, 1], t_[i_, 0]]) * W[i_] * .49; p1 = min((N[i_] + d_, N[i_] - d_), key=lambda q: np.hypot(*(q - p0)))   # (the nape runs down into the back without a step)
        S = junta(corpo, pesc, cr, curva([p0, (p0 + p1) / 2 + (N[i_] - (p0 + p1) / 2) * .03, p1, N[i_], B([(.0, .05)])[0]], 1, True))
        T.f(H(curva([(.115, .040), (.175, .038), (.235, .0), (.252, -.052), (.205, -.030), (.115, -.040)], 5, True)), '#c4452c', LINHA, .010); T.l(H([(.235, -.028), (.17, -.004), (.10, -.004)]), [.004, .010, .010], '#6a1f16')
        T.f(S, '#7fa3ad', LINHA, .020)
        with T.corte(S):
            # the back, warm as clay; the breast blue; the belly ochre
            T.lava(B(curva([(.36, .30), (.30, .06), (.0, -.02), (-.5, -.02), (-.6, .3), (.1, .4)], 6, True)), '#b98058', .95, .030); T.lava(B(curva([(.30, -.12), (.02, -.14), (-.44, -.04), (-.5, -.4), (.1, -.42)], 6, True)), '#dba654', .95, .022)
            T.lava(B(curva([(.46, .12), (.40, -.10), (.28, -.24), (.36, -.24), (.6, 0)], 6, True)), '#4f7f92', .55, .03); T.lava(B(curva([(.10, -.36), (-.36, -.20), (-.5, -.4)], 6, True)), '#8a5a30', .55, .03)
            T.lava(fita(N, W * .5), '#a9bfc0', .5, .02); Q = N[int(len(N) * .35):]; T.l(Q, W[int(len(N) * .35):] * .55, '#94786a', .55)
            # the flank: bars of cream, black and red, each a little sickle
            for i in range(8): u = .25 - i * .072; p = np.stack([curva([(u + .035, -.045 - .02 * abs(i - 3) * .3), (u + .012, -.13), (u - .055, -.215 + .010 * i)], 6)])[0]; T.l(B(p), [.012, .052, .006], '#f6ead0'); T.l(B(p - [.026, 0]), [.006, .017, .003], LINHA); T.l(B(p - [.041, 0]), [.004, .015, .003], '#a63a2a')
            # the breast's small feathers
            for j in range(6):
                for i in range(5): q = B([(.41 - i * .052 - .02 * (j % 2), .10 - j * .048 - i * .006)])[0]; T.l(ab_(q, .017, -1.2 + pit), [.002, .007, .002], '#3f6b7e', .75)
            # the throat, white in its black collar that begins at the bill and runs through the eye
            f = -1 if m > 0 else 1; T_ = np.gradient(N, axis=0); T_ /= np.hypot(*T_.T)[:, None]; n_ = np.stack([T_[:, 1], -T_[:, 0]], 1); n_ *= np.sign(np.sum(n_[-1] * (H([(.12, -.12)])[0] - cab))) or 1; e = int(len(N) * .52); beira = N[e:] + n_[e:] * W[e:, None] * .02
            g = np.vstack([H([(.13, -.012), (.02, .0), (-.055, -.02)]), beira[::-1], [N[e] + n_[e] * W[e] * .75], (N[e:] + n_[e:] * W[e:, None] * .8), H([(.10, -.16), (.16, -.06)])]); T.f(g, '#fbf2de', None)
            T.l(curva(np.vstack([H([(.125, .012), (.045, .022), (-.050, .0)]), beira[::-3], [N[e] + n_[e] * W[e] * .62]]), 5), [.018, .034, .034, .042, .046, .030], LINHA)
            T.lava(H([(.11, .05), (.02, .075), (-.09, .06), (-.13, .15), (.1, .15)]), '#8a4c34', .75, .012); T.l(H(curva([(.10, .052), (.03, .068), (-.09, .030)], 6)), [.004, .014, .004], '#f6ead0')
        # the wing, folded: the shoulder's scales, the long feathers, the light on their edge
        asa = B(curva([(.24, .155), (.20, .02), (.02, -.085), (-.24, -.075), (-.50, -.02), (-.30, .10), (-.02, .20)], 8, True)); T.f(asa, '#b07450', LINHA, .013)
        with T.corte(asa):
            T.lava(B([(.3, .22), (.2, .05), (-.1, .10), (-.5, .05), (-.3, .3)]), '#cf9a70', .8, .03)
            for i in range(7): p = B(curva([(.12 - i * .035, -.02 - i * .002), (-.16 - i * .03, -.058 + i * .012), (-.42 - i * .012, -.022 + i * .010)], 6)); T.l(p, [.004, .012, .004], '#5d3322'); T.l(p + [0, .011], [.002, .009, .002], '#ecc89c', .8)
            for j in range(5):
                for i in range(8 - j): q = B([(.215 - j * .030 - i * .064, .165 - j * .040 + i * .001 - .012 * j * (i > 3))])[0]; P_ = q + roda(curva([(.036, .030), (-.014, .029), (-.044, .0), (-.014, -.030), (.032, -.026)], 4), pit); T.f(P_, ('#b98058', '#86a3a8', '#c9906a')[(i + 2 * j) % 3], '#6b4430', .0055); T.l(P_[4:-4] * .84 + q * .16, [.002, .008, .002], '#f0d5ae')
        T.d(*H([(.030, .030)])[0], .036, '#c4452c', LINHA, .007); T.d(*H([(.031, .030)])[0], .021, '#1a1412'); T.d(*H([(.040, .040)])[0], .0075, '#fff6e4')


def ab_(q, l, a): d = np.array([cos(a), sin(a)]) * l; n = np.array([-d[1], d[0]]) * .4; return curva([q - d, q + n, q + d], 4)


def pinto(T, x, y, k, vira=False, bica=False, seed=0):
    """A chick, all down and stripes."""
    with T.em(x, y, k, vira):
        for q in (-.05, .10): T.l([(q, .25), (q + .02, .0)], .045, LINHA); T.l([(q, .25), (q + .02, .0)], .026, '#c4452c'); T.l([(q - .03, .0), (q + .12, -.01)], .026, '#c4452c')
        h = np.array([.40, .22] if bica else [.30, .66]); a = -1. if bica else 0; T.f(roda(np.array([(.10, .03), (.24, -.01), (.10, -.045)]), a) + h, '#c4452c', LINHA, .012); S = junta(poe_oval(0, .38, .32, .22, .25), poe_oval(*h, .155, .14, 0), fita([(.10, .42), h], .22)); T.f(S, '#e6bd74', LINHA, .024)
        with T.corte(S):
            T.lava([(-.4, .1), (.3, .1), (.3, .26), (-.4, .26)], '#f8ebcd', .9, .05)
            for d in (0, .10, .20): T.l(curva([(-.34, .40 - d), (-.05, .60 - d), (.16, .60 - d)], 6), [.01, .042, .01], '#7d4a2c')
            T.l(roda(np.array([(-.14, .06), (.0, .10), (.12, .07)]), a) + h, [.01, .04, .01], '#7d4a2c')
        T.d(*(roda(np.array([(.045, .02)]), a)[0] + h), .028, LINHA)


# ------------------------------ the hoopoe ------------------------------
def poupa(T, x, y, k, vira=False, pose='pousa', leque=1., seed=0):
    """A hoopoe, 1 long from the brow to the vent: the crest thrown open in its fan, black at each tip, the long bent bill, the wings banded like a cloth."""
    ROS, RE = '#dc9a70', '#b06a48'; pit, cab, ca = {'pousa': (.55, (.36, .78), .05), 'cava': (-.30, (.52, .12), -.75), 'voa': (.10, (.50, .52), .0), 'canta': (.62, (.36, .84), .32)}[pose]; by = .40; c0 = np.array([0, by]); B = lambda P: roda(np.asarray(P, float) + c0, pit, c0); cab = np.array(cab); H = lambda P: roda(np.asarray(P, float), ca) + cab
    def barrada(P, eixo, n, larg=.10, dir_=None):
        T.f(P, '#241b1c', LINHA, .012)
        with T.corte(P): [T.l(b, larg * (1 - .3 * abs(i - n / 2) / n), '#f8eed8') for i, b in enumerate(eixo)]
    def aberta(raiz, a, L, longe):
        """A wing thrown open: broad, round, the feathers' ends parted."""
        n = 9; sg = 1; an = np.linspace(a - .62, a + .66, n); R = L * (1 - .16 * ((np.arange(n) - 3.2) / n * 2) ** 2)
        for i in range(n):
            d = np.array([cos(an[i]), sin(an[i])]); m_ = np.array([-d[1], d[0]]); Q = np.stack([raiz + d * R[i] * u + m_ * v * L for u, v in ((.0, .03), (.5, .085), (.88, .085), (.985, .045), (1.0, 0), (.985, -.045), (.88, -.085), (.5, -.085), (.0, -.03))]); T.f(curva(Q, 4, True), '#241b1c', LINHA, .010)
            with T.corte(Q): [T.l([raiz + d * R[i] * u - m_ * .1 * L, raiz + d * R[i] * u + m_ * .1 * L], L * .075, '#f8eed8' if not longe else '#ddd3c0') for u in (.46, .62, .78)]
        c = np.vstack([[raiz - [.02, .02]], np.stack([raiz + np.array([cos(q), sin(q)]) * L * .40 for q in np.linspace(a - .75, a + .80, 14)])]); T.f(c, ROS if not longe else RE, LINHA, .006); T.l(np.stack([raiz + np.array([cos(q), sin(q)]) * L * .33 for q in np.linspace(a - .62, a + .66, 12)]), [.004, .024, .004], '#241b1c')
    with T.em(x, y, k, vira):
        if pose == 'voa': aberta(B([(.12, .10)])[0], 1.05, .74, True)
        # the tail: black, one white chevron
        R = B([(-.30, .02)])[0]; at = pi + pit + (.10 if pose == 'voa' else .22); d = np.array([cos(at), sin(at)]); m_ = np.array([-d[1], d[0]]); ab2 = .5 if pose == 'voa' else .16; P = np.stack([R + d * u * .58 + m_ * v for u, v in ((-.1, .06), (.5, .055 + ab2 * .10), (1, .06 + ab2 * .20), (1.04, 0), (1, -.06 - ab2 * .20), (.5, -.055 - ab2 * .10), (-.1, -.06))]); T.f(P, '#241b1c', LINHA, .012)
        with T.corte(P): T.l(curva([R + d * .40 + m_ * .2, R + d * .30, R + d * .40 - m_ * .2], 5), .055, '#f8eed8')
        if pose == 'pousa' or pose == 'canta': [T.l([(q, .20), (q + .01, .0)], .040, LINHA) or T.l([(q, .20), (q + .01, .0)], .022, '#8a7466') or T.l([(q - .04, .0), (q + .07, -.008)], .030, LINHA) for q in (-.04, .06)]
        elif pose == 'cava': [T.l([(q, .26), (q + e, .0)], .036, LINHA) or T.l([(q, .26), (q + e, .0)], .020, '#8a7466') or T.l([(q + e - .06, .0), (q + e + .09, -.006)], .022, LINHA) for q, e in ((-.05, -.06), (.06, .05))]
        # the crest, feather by feather, the hindmost first
        n = 9
        for i in range(n):
            u = i / (n - 1); a = 2.95 - u * (1.75 * leque + .12); L = .30 + .11 * sin(u * pi) - .05 * u; d = np.array([cos(a), sin(a)]); m_ = np.array([-d[1], d[0]]); o = np.array([-.045 + u * .085, .055]); Q = curva([o + d * L * s + m_ * v for s, v in ((0, .012), (.5, .030), (.86, .034), (1., 0), (.86, -.034), (.5, -.030), (0, -.012))], 5, True); T.f(H(Q), ROS, LINHA, .009)
            with T.corte(H(Q)): T.f(H([o + d * L * s + m_ * v for s, v in ((.80, .06), (1.1, .06), (1.1, -.06), (.80, -.06))]), '#1d1617', None); T.f(H([o + d * L * s + m_ * v for s, v in ((.72, .06), (.80, .06), (.80, -.06), (.72, -.06))]), '#f8eed8', None)
        bico = H(np.vstack([curva([(.09, .035), (.26, .015), (.42, -.045), (.545, -.125)], 7), curva([(.545, -.125), (.40, -.070), (.25, -.022), (.09, -.028)], 7)])); T.f(bico, '#3a2c2a', LINHA, .008); T.l(H(curva([(.10, .018), (.26, -.002), (.42, -.055)], 6)), [.010, .008, .002], '#8a7466')
        corpo = B(curva([(.36, .05), (.27, -.12), (.05, -.185), (-.20, -.125), (-.42, .0), (-.30, .085), (-.02, .165), (.22, .175)], 9, True)); N = curva([B([(.16, .02)])[0], (B([(.31, .08)])[0] + cab) / 2, H([(-.02, -.01)])[0]], 9); S = junta(corpo, fita(N, [.29, .20, .165], (0, 1)), H(curva([(.11, .005), (.075, .062), (.0, .088), (-.085, .055), (-.105, -.02), (-.05, -.080), (.045, -.062)], 7, True))); T.f(S, ROS, LINHA, .016)
        with T.corte(S):
            T.lava(B([(.3, -.02), (.0, -.06), (-.5, .02), (-.4, -.4), (.3, -.3)]), '#f6e6cc', .95, .035); T.lava(B([(.44, .0), (.30, -.16), (.36, -.2), (.6, 0)]), RE, .45, .03); T.lava(H([(.10, -.02), (.0, -.04), (-.06, -.14), (.1, -.14)]), '#ecc09c', .7, .02)
            [T.l(B(ab_(np.array([.27 - .05 * i, -.055 - .022 * j - .012 * i]), .016, .4)), [.002, .006, .002], RE, .7) for i in range(6) for j in range(3)]
        if pose == 'voa': aberta(B([(.10, .06)])[0], 1.95, .72, False)
        else:
            asa = B(curva([(.20, .135), (.17, .0), (-.02, -.085), (-.30, -.06), (-.56, -.02), (-.34, .055), (-.04, .150)], 8, True)); T.f(asa, '#241b1c', LINHA, .012)
            with T.corte(asa):
                T.lava(B([(.3, .3), (.2, .06), (.02, .06), (-.02, .3)]), ROS, .95, .012)
                for u, l_ in ((.03, .034), (-.07, .040), (-.18, .040), (-.29, .034)): T.l(B(curva([(u + .05, .18), (u - .005, .04), (u + .035, -.12)], 6)), l_, '#f8eed8')
                T.l(B([(-.24, -.045), (-.56, -.010)]), [.004, .018, .004], '#f8eed8'); T.l(B([(-.10, .100), (-.34, .045)]), [.010, .030, .010], '#e0b084')
        T.d(*H([(.030, .018)])[0], .020, '#1a1412'); T.d(*H([(.036, .025)])[0], .0065, '#fff6e4'); T.l(H([(.095, .004), (.055, .010)]), [.008, .012], LINHA)


# ------------------------------ the myrtle, the pebbles, the small flowers ------------------------------
def murta(T, pts, H=.05, seed=0, flor=.45, baga=.25, larg=.007):
    """A spray of myrtle along a line: the leaves two by two, pointed, lit on one half; white flowers with their brush of stamens; black berries."""
    r = np.random.default_rng(seed); P = curva(pts, 40); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); L = s[-1]; T.l(P, [larg * 1.5, larg * 1.2, larg * .7], LINHA); T.l(P, [larg * .9, larg * .7, larg * .3], '#8a5a34'); at = lambda u: np.array([np.interp(u, s, P[:, i]) for i in (0, 1)])
    def folha(p, a, l, c, claro):
        d = np.array([cos(a), sin(a)]); m = np.array([-d[1], d[0]]); q = lambda u, v: p + d * u * l + m * v * l; S = curva([q(0, 0), q(.26, .165), (q(.58, .165)), q(1.0, .02), q(.58, -.155), q(.26, -.16)], 5, True); T.f(S, c, LINHA, .0024); T.f(np.vstack([curva([q(.03, 0), q(.30, .125), q(.58, .125), q(.93, .02)], 5), [q(.5, .015)]]), claro, None); T.l([q(-.02, 0), q(.5, .012), q(.93, .015)], [.0022, .0016, .0005], '#e4e3b4')
    u = H * .35; i = 0; fim = []
    while u < L:
        p, d = at(u), at(min(L, u + .004)) - at(max(0, u - .004)); a = atan2(d[1], d[0]); k = 1 - .45 * u / L
        for sg in (1, -1): l = H * k * r.uniform(.85, 1.15); b = a + sg * r.uniform(.72, 1.0); c = ((VERDE, '#7d9a62'), ('#41603f', '#6d8d5c'), ('#4f7a70', '#8fb4a0'))[int(r.integers(3))]; folha(p, b, l, *c)
        if i % 2 == 0: fim.append((p, a, k))
        u += H * .52 * k + .004; i += 1
    folha(at(L), atan2(*(at(L) - at(L - .006))[::-1]), H * .55, VERDE, '#7d9a62')
    for p, a, k in fim:
        q = r.random()
        if q < flor + baga:
            b = a + (1 if r.random() < .5 else -1) * r.uniform(1.1, 1.7); e = p + np.array([cos(b), sin(b)]) * H * .55; T.l([p, e], .0022, '#7a5a34')
            if q < flor:
                R = H * .30 * r.uniform(.9, 1.1); g = r.uniform(0, 1); [T.f(poe_oval(e[0] + cos(z) * R * .58, e[1] + sin(z) * R * .58, R * .46, R * .38, z), '#fffaec', LINHA, .0018) for z in np.arange(5) * tau / 5 + g]; [T.l([e, e + np.array([cos(z), sin(z)]) * R * 1.05], [.0012, .0009], '#c98a3c') or T.d(*(e + np.array([cos(z), sin(z)]) * R * 1.08), .0016, '#a86a1c') for z in np.arange(11) * tau / 11 + g]; T.d(*e, R * .20, OCRE)
            else: [T.d(e[0] + dx, e[1] + dy, H * .105, '#2c2a4a', LINHA, .0018) or T.d(e[0] + dx - H * .03, e[1] + dy + H * .035, H * .028, '#8f9ac0') for dx, dy in ((0, 0), (H * .16, -H * .12))]


CORES_SEIXO = [('#6f9aab', '#2e6c8e', '#cfe0dc'), ('#d39a86', '#a63a2a', '#f3dcc6'), ('#e0b566', '#a8702c', '#f8e8c0'), ('#efe2c4', '#c98a3c', '#ffffff'), ('#b8574a', '#7f2a1e', '#eab79c'), ('#9fb7ae', '#41706c', '#e8efe0'), ('#efe2c4', '#2e6c8e', '#ffffff')]


def seixo(T, x, y, a, b, g, i, r, fino=1.):
    """One coloured pebble of the shore: rings of its own colour, cut askew, a vein, a light."""
    c1, c2, cl = CORES_SEIXO[i % len(CORES_SEIXO)]; t = np.linspace(0, tau, 12)[:-1]; R = r.uniform(.93, 1.06, 11); P = mo.poe(curva(np.stack([a * np.cos(t) * R, b * np.sin(t) * R], 1), 5, True), x, y, g); T.f(P, c1, LINHA, .0034 * fino); o = mo.poe(np.array([(r.uniform(-.35, .35) * a, r.uniform(-.3, .3) * b)]), x, y, g)[0]
    with T.corte(P):
        T.lava(P[:len(P) // 2] * 1.02 - [0, b * .25], c2, .30, b * .30) if i % 3 else None
        if i % 2:  # (agate: rings that follow its edge, no two alike)
            for q, w_, c in ((.82, .0036, c2), (.66, .0066, c2), (.45, .0030, c2), (.30, .0050, c2)): T.l(np.vstack([P, P[:2]]) * q + o * (1 - q), np.interp(np.arange(len(P) + 2) % 17, (0, 8, 16), (w_ * .4, w_, w_ * .4)) * min(1.2, a / .045), mixa(c, c1, .25 if q < .5 else 0))
        else:      # (slate: beds that run across it)
            m = r.uniform(.6, 1.2) * (1 if r.random() < .5 else -1); d = np.array([cos(g + m), sin(g + m)]); n = np.array([-d[1], d[0]])
            for q, w_, c in ((-.62, .0040, c2), (-.40, .0095, c2), (-.12, .0032, cl), (.10, .0060, c2), (.42, .0036, c2), (.62, .0100, c2)): e = o * .4 + np.array([x, y]) * .6 + n * q * a * .8; T.l(curva([e - d * a, e + n * r.uniform(-.1, .1) * b, e + d * a], 6), [w_ * .7, w_, w_ * .6], c, .9)
        T.l(P[len(P) // 6:len(P) // 3] * .88 + np.array([x, y]) * .12, [.001, .0045, .001], cl, .85)


def seixos(T, w, base, alto, seed, passo=.085):
    """A shore of pebbles along two lengths, the far row first; the one that lies on each joint is the same."""
    r = np.random.default_rng(seed)
    for fila, (y, k) in enumerate(((base + alto * .62, .82), (base + alto * .22, 1.))):
        for met in (0, 1):
            x = met * w + passo * k * 1.0; i = int(r.integers(7))
            while x < (met + 1) * w - passo * k * .55: a = passo * k * r.uniform(.40, .74); x += a * .86; q = min(1, max(0, ((met + 1) * w - passo * k * .45 - x) / a)); seixo(T, x, y + r.uniform(-.10, .14) * alto, a * max(q, .55), alto * r.uniform(.36, .50) * k, r.uniform(-.16, .16), i, r); i += 1 + int(r.integers(0, 3)); x += a * .80
        volta_(T, 2 * w, lambda: [seixo(T, m * w + .012 * fila, y + .02 * alto, passo * .62, alto * .44 * k, .05, 2 + 4 * fila, np.random.default_rng(4 + fila)) for m in (0, 1)])


def acafrao(T, x, y, H, n=3, seed=0, cor='#5f7fb0'):
    """A tuft of crocus: thin blades, cups of blue with their red threads."""
    r = np.random.default_rng(seed)
    for i in range(n * 3): a = r.uniform(-.7, .7); P, W = folha_doce(H * r.uniform(.6, 1.05), H * .045, abs(a) * .8); P = P * [(1 if a > 0 else -1), 1] + [x + a * H * .10, y]; T.l(P, W + H * .02, LINHA); T.l(P, W, (VERDE, '#7d9a62', '#41603f')[i % 3])
    for i in range(n):
        g = (i - (n - 1) / 2) * .42 + r.normal(0, .08); l = H * r.uniform(.70, 1.0); e = np.array([x - sin(g) * l, y + cos(g) * l]); T.l(curva([(x, y), (x - sin(g) * l * .4, y + l * .5), e], 5), H * .035, '#8fae7a')
        with T.em(*e, H * .36, False, g):
            for q in (-.42, .42, 0): T.f(curva([(0, -.05), (q - .24, .42), (q * 1.25, 1.0), (q + .24, .42)], 6, True), cor if q else mixa(cor, '#ffffff', .22), LINHA, .045); T.l([(q * .2, .1), (q * 1.05, .82)], [.02, .05, .01], '#dfe6ee', .8)
            [T.l([(0, .5), (q, 1.18)], [.04, .07], '#c4452c') for q in (-.16, 0, .16)]


def mixa(a, b, k): A, B = hexa(a), hexa(b); return '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in A + (B - A) * k)


def terras(F, w, h, faixas_):
    """The rolling country of these walls, in small: each band (its colour, its lower edge: a height, a swell, a phase, how many swells in a
    length, the lines on its edge) laid over the one before. They close on one length."""
    X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; q = lambda a, b: np.clip(np.minimum(Y - a, b - Y) * F.py + .5, 0, 1).astype(np.float32); k = dict(cobre=1.08, passo=.010, grosso=.00008)
    for cor, y, A, f, n, lado, fios in faixas_:
        e = y + A * np.sin(tau * X * n / w + f) + A * .45 * np.sin(2 * tau * X * n / w + f * 1.7 + .6) + A * .25 * np.sin(3 * tau * X / w + f * 2.3); F.chapa(q(e, 9) if lado > 0 else q(-9, e), cor, .06, vario=.11, **k); u = -lado
        for d, g, c in fios: F.chapa(q(e + u * d - g / 2, e + u * d + g / 2), c, .05, **k)


def perdizes(P):
    """The feast's band, 2 × 2.88 m × .36: a covey among myrtle, two hoopoes that quarrel over a branch, one that comes down with its wings open, the hen with her five."""
    w, h = 2.88, .36; F = dupla(w, h, 201); fio3 = [(0, .0042, LINHA), (.0095, .0062, '#fbf2de'), (.0165, .0034, VERM)]
    terras(F, w, h, [('#f3e8cf', -9, 0, 0, 1, 1, []), (AZ2, .287, .021, .5, 2, 1, fio3), ('#e6ba66', .140, .030, 2.2, 1, -1, fio3), ('#c4604a', .070, .024, .6, 2, -1, fio3)])
    T = Tela(F, LINHA, .003); L = 2 * w
    # behind: the sprays that cross the sky, the marks of the air
    r = np.random.default_rng(3)
    for i in range(46):
        x = r.uniform(.05, L - .05); y = .20 + r.uniform(0, .07)
        [T.d(x + cos(a) * .0052, y + sin(a) * .0052, .0026, '#d3ab6a') for a in (pi / 2, pi / 2 + tau / 3, pi / 2 - tau / 3)]
    for j, (pts, s, H) in enumerate([
        ([(.20, .055), (.235, .16), (.20, .25), (.27, .335)], 1, .050), ([(.215, .10), (.13, .17), (.07, .262)], 2, .044), ([(.225, .15), (.32, .20), (.385, .29)], 3, .044),
        ([(1.02, .055), (1.00, .15), (1.07, .205), (1.20, .240), (1.36, .226), (1.50, .252)], 4, .050), ([(1.015, .14), (.93, .20), (.915, .29)], 5, .044), ([(1.09, .218), (1.12, .28), (1.19, .335)], 6, .038),
        ([(2.02, .055), (2.07, .15), (2.03, .24), (2.08, .33)], 7, .050), ([(2.055, .12), (2.15, .17), (2.20, .25)], 8, .044), ([(2.05, .20), (1.96, .235), (1.92, .30)], 9, .042),
        ([(2.70, .055), (2.67, .14), (2.72, .22), (2.68, .31)], 10, .046),
        ([(3.10, .055), (3.13, .15), (3.09, .23), (3.15, .33)], 11, .050), ([(3.12, .12), (3.03, .18), (2.99, .27)], 12, .042),
        ([(3.86, .055), (3.82, .15), (3.88, .24), (3.84, .33)], 13, .050), ([(3.83, .13), (3.93, .185), (3.985, .27)], 14, .044), ([(3.86, .21), (3.77, .25), (3.735, .32)], 15, .042),
        ([(4.62, .055), (4.66, .15), (4.60, .205), (4.47, .240), (4.31, .226)], 16, .050), ([(4.65, .16), (4.74, .215), (4.77, .30)], 17, .046), ([(4.59, .212), (4.60, .28), (4.555, .335)], 18, .038),
        ([(5.46, .055), (5.43, .15), (5.48, .24), (5.45, .33)], 19, .050), ([(5.44, .13), (5.55, .18), (5.60, .265)], 20, .044)]): murta(T, pts, H, s)
    if CRU: T2 = T
    else: T.assenta(vario=.12, treme=.0008, ang=.8, seed=1); T2 = Tela(F, LINHA, .003)
    T = T2
    # the birds
    for a in ((.62, .045, .245, False, 'anda', 1), (1.62, .040, .235, True, 'bica', 2), (2.40, .045, .250, True, 'olha', 3), (3.355, .040, .235, False, 'corre', 4), (4.20, .040, .250, True, 'alerta', 5), (5.12, .045, .245, False, 'bica', 6)): perdiz(T, a[0], a[1], a[2], a[3], a[4], a[5])
    perdiz(T, 2.62 - 1.36, .045, .225, False, 'senta', 8)
    poupa(T, 1.36, .229, .150 * .62, True, 'canta', 1.); poupa(T, 2.045, .128, .155, True, 'voa', .55); poupa(T, 4.40, .236, .150 * .62, False, 'pousa', 1.); poupa(T, 3.75, .132, .155, False, 'voa', .5); poupa(T, 5.53, .05, .195, True, 'cava', .35); poupa(T, .30, .05, .205, False, 'cava', .3)
    for x, k, v, b in ((4.50, .092, True, False), (4.63, .088, True, True), (4.745, .092, True, False), (4.855, .086, True, True), (3.98, .088, True, False)): pinto(T, x, .052, k, v, b)
    if not CRU: T.assenta(vario=.10, treme=.0006, ang=1.0, seed=2); T = Tela(F, LINHA, .003)
    # before them: the shore of pebbles, the crocus
    seixos(T, w, -.004, .058, 7)
    for i, (x, H, n) in enumerate(((.10, .085, 3), (.86, .075, 2), (1.80, .070, 2), (1.92, .090, 3), (2.24, .070, 2), (2.60, .085, 3), (2.985, .085, 3), (3.66, .075, 2), (4.08, .080, 2), (4.965, .080, 3), (5.36, .080, 2))): acafrao(T, x, .030, H, n, 40 + i, ('#5f7fb0', '#f3e8cf', '#c4604a')[i % 3])
    if CRU: return olha(T, 'perdizes', .5)
    T.assenta(vario=.12, treme=.0008, ang=.3, seed=3); g = F.faixa(h - .008, h + 1); F.chapa(g, VERM, .02, vario=.1, cobre=1.08, passo=.01); F.chapa(F.faixa(h - .0115, h - .008), '#fbf2de', .02, cobre=1.08)
    F.tempo(.20, .10, .06, .5); F.r = np.clip(F.r, .5, 1); return parte(F, P, 'perdizes', w, h)


# ------------------------------ the little harbour ------------------------------
CAB = '#231a1b'
PL = [p[0] if isinstance(p, (tuple, list)) else p for p in PELES]


def gente(T, x, y, h, pose='pe', roupa=CREME, barra_=VERM, fem=False, pele=0, vira=False, leva=None, seed=0, barba=False):
    """A person a finger high: seven heads tall, dressed, the weight on a leg, the arms saying what they do. h: the height in metres."""
    pl = PL[pele % len(PL)]; ln = .020
    B = dict(pe=((.10, .60), (.05, .46), (-.13, .60), (-.09, .45)), acena=((.17, .80), (.24, .99), (-.13, .60), (-.09, .45)), chama=((.17, .82), (.30, .92), (-.17, .82), (-.28, .97)), aponta=((.18, .73), (.37, .76), (-.12, .60), (-.05, .47)), carga=((.15, .86), (.07, 1.02), (-.15, .86), (-.07, 1.02)), leva=((.15, .60), (.27, .64), (-.02, .56), (.22, .60)), puxa=((.18, .66), (.36, .60), (.06, .62), (.28, .57)), flauta=((.15, .66), (.20, .81), (.02, .64), (.13, .79)), cajado=((.14, .64), (.24, .74), (-.12, .60), (-.07, .46)))[pose if pose != 'anda' else 'pe']
    passo = pose in ('anda', 'puxa', 'leva', 'carga'); inc = -.16 if pose == 'puxa' else -.04 if passo else 0
    with T.em(x, y, h, vira, inc):
        o = ((.075, .775), (-.075, .775)); mg = roupa
        def braco_(o, c, m): Q = curva([o, c, m], 5); T.l(Q, [.066, .056, .046], LINHA); T.l(Q, [.044, .036, .030], pl); T.l(curva([o, (np.array(o) + c) / 2], 3), [.056, .058], mg); T.d(*m, .024, pl, LINHA, .008)
        braco_(o[1], np.array(B[2]), np.array(B[3]))
        if fem:   # (the long skirt in its flounces, the bodice with sleeves)
            S = curva([(-.075, .56), (-.13, .30), (-.185, .015), (0, -.005), (.185, .015), (.13, .30), (.075, .56)], 5); T.f(S, roupa, LINHA, ln)
            with T.corte(S):
                for i in range(4): yy = .10 + i * .115; T.l(curva([(-.2, yy + .012), (0, yy - .012), (.2, yy + .012)], 4), .040, (barra_, OCRE, barra_, AZUL)[i]); T.l(curva([(-.2, yy + .036), (0, yy + .012), (.2, yy + .036)], 4), .008, LINHA, .6)
            [T.l([(q, .0), (q + .06, .0)], .036, '#5a3424') for q in (-.07, .05)]
        else:     # (the legs, the kilt or the short robe, its border)
            for (j, q) in (((-.045, .27), (-.12 if passo else -.055, .015)), ((.055 if not passo else .10, .27), (.12 if passo else .055, .015))): Q = curva([(j[0] * .8, .44), j, q], 4); T.l(Q, [.100, .072, .048], LINHA); T.l(Q, [.078, .050, .028], pl); T.l([(q[0] - .02, .008), (q[0] + .065, .004)], .034, LINHA); T.l([(q[0] - .015, .010), (q[0] + .060, .006)], .018, pl)
            b_ = .22 if roupa in (CREME, OCRE) and seed % 2 else .30; S = curva([(-.080, .56), (-.115, b_ + .06), (-.14, b_), (0, b_ - .025), (.14, b_ + (.02 if passo else 0)), (.115, b_ + .06), (.080, .56)], 5); T.f(S, roupa, LINHA, ln)
            with T.corte(S): T.l(curva([(-.2, b_ + .022), (0, b_ - .003), (.2, b_ + .030)], 4), .034, barra_); T.l([(.01, .52), (.035, b_)], [.004, .012], LINHA, .5)
        T.f(curva([(-.085, .54), (-.105, .70), (-.095, .800), (0, .835), (.095, .800), (.105, .70), (.085, .54)], 5), roupa, LINHA, ln); T.l([(-.088, .555), (.088, .555)], .036, barra_); T.l(curva([(-.05, .815), (0, .775), (.05, .815)], 4), .020, barra_)
        # the head: hair behind, the face, the eye, the band
        if fem or seed % 3: T.f(curva([(-.030, 1.015), (-.105, .97), (-.120, .86), (-.150, .70), (-.080, .70), (-.045, .83)], 5, True), CAB, LINHA, .008)
        T.f(curva([(.0, .835), (.045, .848), (.074, .885), (.090, .918), (.073, .942), (.066, .985), (.01, 1.005), (-.055, .985), (-.070, .92), (-.045, .86)], 4, True), pl, LINHA, .012); T.f(curva([(.066, .968), (.05, 1.012), (-.01, 1.032), (-.070, 1.005), (-.090, .93), (-.060, .865), (-.030, .92), (.005, .965)], 4, True), CAB, None)
        if barba: T.f(curva([(.074, .885), (.052, .835), (.005, .820), (-.035, .87), (.01, .895)], 4, True), CAB, None)
        T.l([(-.082, .955), (.058, .985)], .016, barra_ if barra_ != roupa else CREME); T.d(.042, .940, .012, LINHA)
        if leva == 'jarro': T.f(curva([(-.045, 1.045), (-.10, 1.13), (-.075, 1.23), (-.035, 1.27), (.035, 1.27), (.075, 1.23), (.10, 1.13), (.045, 1.045)], 5, True), '#c98f52', LINHA, .016); T.l([(-.09, 1.15), (.09, 1.15)], .030, VERM); T.l([(-.045, 1.275), (.045, 1.275)], .030, LINHA)
        elif leva == 'cesto': T.f(curva([(-.16, 1.15), (-.11, 1.045), (.11, 1.045), (.16, 1.15)], 4), '#d3a55c', LINHA, .016); [T.l([(-.14, 1.085 + d), (.14, 1.085 + d)], .008, '#8a5a34') for d in (0, .03)]; [T.d(q, 1.165, .040, c, LINHA, .010) for q, c in ((-.10, VERM), (-.03, '#7d9a62'), (.04, VERM), (.105, '#5a3040'))]
        elif leva == 'cajado': T.l([(.26, .0), (.245, 1.02), (.21, 1.09), (.165, 1.06)], .030, LINHA); T.l([(.26, .0), (.245, 1.02), (.21, 1.09), (.165, 1.06)], .016, '#b98a52')
        elif leva == 'flauta': T.l([(.085, .895), (.30, .80)], [.022, .032], LINHA); T.l([(.09, .893), (.29, .805)], [.010, .018], OCRE)
        elif leva == 'ramo': T.l([(.24, .99), (.27, 1.24)], .014, VERDE); [T.f(poe_oval(.262 + s * .045, 1.06 + i * .055, .045, .017, s * .9 + (0 if s > 0 else pi)), '#7d9a62', LINHA, .006) for i in range(3) for s in (1, -1)]
        elif leva == 'peixes': [T.l([(.27, .62), (q, .50)], .008, LINHA) or T.f(poe_oval(q, .43, .075, .028, -1.5), '#5f98a8', LINHA, .010) for q in (.23, .28, .33)]
        braco_(o[0], np.array(B[0]), np.array(B[1]))


def barco(T, x, y, k, casco=CREME, faixa=VERM, pano=AZUL, vira=False, seed=0, motivo='golfinho', prova='flor', vela=False, dentro=3):
    """A ship of the festival, 1 long: the hull drawn up at both ends and painted along its side, they who paddle leaning all together over the
    rail, the awning of dyed wool on its posts with those who sit in its shade, he who steers."""
    r = np.random.default_rng(seed); ln = .0062; M_ = lambda a, b, u: np.array([np.interp(u, np.linspace(0, 1, len(a)), a[:, i]) for i in (0, 1)])
    cima = curva([(-.515, .300), (-.455, .185), (-.345, .105), (-.10, .066), (.16, .072), (.355, .128), (.475, .245), (.545, .385)], 10); baixo = curva([(.520, .325), (.440, .165), (.30, .030), (.10, -.040), (-.12, -.046), (-.32, .010), (-.440, .115), (-.500, .245)], 10)
    trilho = lambda a: float(np.interp(a, cima[:, 0], cima[:, 1]))
    with T.em(x, y, k, vira):
        # the paddles of the far side, a hint
        for i in range(9): a = -.27 + i * .064; T.l([(a + .02, trilho(a)), (a - .045, -.085)], .006, '#6b4430')
        # the awning, the seated
        x0, x1 = (-.20, .20) if not vela else (-.27, .03); yt = .335
        for a in np.linspace(x0 + .012, x1 - .012, 4 if not vela else 3): T.l([(a, .07), (a, yt)], .0125, LINHA); T.l([(a, .07), (a, yt)], .0065, VERM)
        for i in range(dentro):
            a = x0 + .055 + i * (x1 - x0 - .11) / max(1, dentro - 1); c = (CREME, OCRE, '#7fb0c4', '#c4604a', '#efe2c4')[(i + seed) % 5]; pl = PL[(i + seed) % len(PL)]; v = -1 if (i + seed) % 3 == 1 else 1; y0 = trilho(a) + .018
            with T.em(a, y0, .158, v < 0):
                T.f(curva([(-.19, .0), (-.21, .28), (-.16, .56), (0, .64), (.14, .56), (.18, .34), (.36, .30), (.38, .0)], 5), c, True, .032); T.l([(-.19, .10), (.38, .10)], .055, (VERM, AZUL, OCRE)[(i + seed) % 3]); T.l(curva([(.05, .50), (.20, .36), (.32, .44)], 4), [.075, .055], LINHA); T.l(curva([(.05, .50), (.20, .36), (.32, .44)], 4), [.05, .036], pl)
                T.f(curva([(-.10, .98), (-.21, .84), (-.23, .50), (-.08, .55), (-.03, .74)], 5, True), CAB, None); T.f(curva([(.0, .62), (.09, .66), (.145, .76), (.12, .83), (.10, .92), (-.02, .96), (-.12, .88), (-.09, .70)], 4, True), pl, True, .022); T.f(curva([(.11, .88), (.06, .99), (-.06, 1.0), (-.16, .90), (-.13, .72), (-.05, .84)], 4, True), CAB, None); T.l([(-.13, .86), (.10, .915)], .030, (OCRE, CREME)[i % 2]); T.d(.065, .80, .020, LINHA)
        P = [(x0 - .030, yt - .012), (x1 + .030, yt - .012), (x1 + .006, yt + .050), (x0 - .006, yt + .050)]; T.f(P, pano, True, ln)
        with T.corte(P): [T.f([(q, 0), (q + .030, 0), (q + .030, 1), (q, 1)], CREME, None) for q in np.arange(x0 - .06, x1 + .06, .068)]; T.l([(x0 - .05, yt + .043), (x1 + .05, yt + .043)], .012, faixa)
        n = int(round((x1 - x0 + .06) / .026)); [T.f([(x0 - .030 + i * .026, yt - .010), (x0 - .004 + i * .026, yt - .010), (x0 - .017 + i * .026, yt - .034)], (OCRE, VERM)[i % 2], True, .003) for i in range(n)]
        if vela:   # (this one goes under sail: the square cloth full of wind, sewn of bands)
            T.l([(.165, .06), (.165, .605)], .020, LINHA); T.l([(.165, .06), (.165, .605)], .012, '#b98a52'); sv = lambda q: np.array([[.19 + (a - .165) * .92, .315 + (b - .33) * .63] for a, b in q]); V = np.vstack([curva([(-.06, .76), (.165, .775), (.39, .76)], 6), curva([(.39, .76), (.455, .56), (.375, .33)], 7), curva([(.375, .33), (.18, .375), (-.075, .33)], 6), curva([(-.075, .33), (.000, .56), (-.06, .76)], 7)]); V = sv(V); T.f(V, '#f7ecd2', True, ln)
            with T.corte(V): [T.f(sv(np.vstack([curva([(-.2, q), (.18, q + .035), (.6, q)], 6), curva([(.6, q + .055), (.18, q + .090), (-.2, q + .055)], 6)])), c, None) for q, c in ((.36, VERM), (.475, AZUL), (.60, VERM))]; [T.l(sv(curva([(-.05 + d, .80), (.02 + d, .55), (-.04 + d, .30)], 6)), .004, '#8a6a4a', .6) for d in (.10, .20, .30)]
            T.l(sv([(-.085, .765), (.165, .785), (.415, .765)]), .016, LINHA); T.l(sv([(-.085, .765), (.165, .785), (.415, .765)]), .009, '#b98a52'); [T.l([a, b], .0040, '#4a3428') for a, b in (((.165, .60), (.52, .35)), ((.165, .60), (-.47, .27)), ((.385, .315), (.33, .13)), ((-.030, .315), (-.06, .08)))]; T.d(.165, .612, .010, OCRE, True, .003)
        else:
            T.l([(-.47, .225), (-.02, .43), (.51, .33)][:0] or [(0, .385), (0, .47)], .012, LINHA); Q = np.vstack([curva([(-.485, .235), (-.25, .385), (0, .47)], 9)[:-1], curva([(0, .47), (.27, .385), (.525, .345)], 9)]); T.l(Q, .0042, '#4a3428'); [T.f(poe_oval(Q[i][0] + s_ * .006, Q[i][1] - .010, .014, .0052, -pi / 2 + s_ * .55), ('#7d9a62', '#41603f')[i % 2], True, .0018) for i in range(1, len(Q) - 1) for s_ in (1, -1)]; [T.d(Q[i][0], Q[i][1] - .004, .0095, c, True, .0022) for i, c in zip(range(2, len(Q) - 1, 3), (CREME, VERM) * 5)]
        # those who paddle: each bent to it, the near arm down the shaft
        for i in range(10):
            a = -.285 + i * .064; b = trilho(a) - .006; pl = PL[(i * 3 + seed) % len(PL)]; c = (CREME, '#efe2c4', OCRE)[(i + seed) % 3]; T.f(curva([(a - .022, b), (a - .018, b + .045), (a + .008, b + .070), (a + .032, b + .052), (a + .026, b)], 4), c, True, .0042); h_ = (a + .030, b + .084); T.d(*h_, .0155, pl, True, .0036); T.f(curva([(h_[0] + .012, h_[1] + .008), (h_[0], h_[1] + .017), (h_[0] - .015, h_[1] + .008), (h_[0] - .016, h_[1] - .009), (h_[0] - .003, h_[1] + .001)], 3, True), CAB, None)
        gente(T, -.425, .150, .245, 'puxa', AZUL if faixa != AZUL else VERM, OCRE, pele=seed, seed=1)
        H = np.vstack([cima, baixo]); T.f(H, casco, True, ln * 1.25)
        with T.corte(H):
            T.l(cima - [0, .013], .013, faixa); T.lava(np.vstack([baixo, [(-.6, -.2), (.6, -.2)]]), '#6b4430', .35, .012); T.l(baixo + [0, .012], .022, '#7a3a28'); T.l(baixo + [0, .028], .005, LINHA); meio = lambda u: (M_(cima, None, u) * .54 + M_(baixo[::-1], None, u) * .46)
            if motivo == 'golfinho': [golfinho(T, *meio(u), .040, g, False, .7) for u, g in ((.30, -.25), (.42, -.1), (.54, 0), (.66, .12), (.78, .4))]
            elif motivo == 'lirio': [lirio(T, *(meio(u) - [.012, .010]), .040, -1.2, c, OCRE, seed=i) for i, (u, c) in enumerate(zip(np.linspace(.24, .84, 9), (VERM, AZUL) * 5))]
            elif motivo == 'espiral': [T.l(mo.espiral(*meio(u), .024, .004, 0, 1.6, 26), .0065, AZUL if casco != AZUL else CREME) for u in np.linspace(.20, .84, 11)]; T.l(np.stack([meio(u) - [0, .026] for u in np.linspace(.15, .88, 30)]), .0045, AZUL if casco != AZUL else CREME)
            elif motivo == 'estrela': [[T.l([meio(u) - np.array([cos(g), sin(g)]) * .022, meio(u) + np.array([cos(g), sin(g)]) * .022], [.001, .008, .001], CREME if casco != CREME else VERM) for g in np.arange(4) * pi / 4] for u in np.linspace(.22, .82, 9)]
        for i in range(10): a = -.285 + i * .064; b = trilho(a); c = (CREME, '#efe2c4', OCRE)[(i + seed) % 3]; m = np.array([a + .024, b - .006]); e = np.array([a - .038, -.075 - .006 * (i % 2)]); T.l([(a + .022, b + .068), m, e], .0095, LINHA); T.l([(a + .022, b + .068), m, e], .0052, '#e9d3a2'); T.f(poe_oval(e[0] - .006, e[1] - .012, .026, .0095, 1.25), '#e9d3a2', True, .0034); T.l([(a + .006, b + .052), (a + .020, b + .024)], [.013, .010], LINHA); T.l([(a + .006, b + .052), (a + .020, b + .024)], [.0085, .0065], PL[(i * 3 + seed) % len(PL)])
        # the stem and what it bears, the screen of hide at the stern, the steersman and his oar
        s0 = np.array([.545, .385])
        if prova == 'flor': lirio(T, *(s0 - [.004, .01]), .075, -.35, VERM, OCRE, seed=3)
        elif prova == 'sol': [T.l([s0 + [.008, .028], s0 + np.array([.008, .028]) + np.array([cos(g), sin(g)]) * .050], [.012, .003], OCRE) for g in np.arange(12) * tau / 12]; T.d(*(s0 + [.008, .028]), .026, OCRE, True, .004); T.d(*(s0 + [.008, .028]), .012, VERM)
        elif prova == 'ave': andorinha(T, *(s0 + [.012, .020]), .085, .5, False, .1)
        T.f([(-.468, .175), (-.372, .115), (-.368, .230), (-.458, .285)], CREME, True, ln); [T.f(mo.poe(curva([(-.017, 0), (0, .014), (.016, .003), (.004, -.014)], 4, True), *q), '#7a3a28', None) for q in ((-.436, .245), (-.396, .218), (-.424, .198), (-.390, .164))]; T.l([(-.468, .178), (-.458, .285), (-.368, .230)], .010, faixa); T.l([(-.296, .372), (-.560, -.090)], .014, LINHA); T.l([(-.296, .372), (-.560, -.090)], .0085, '#c98f52'); T.f(poe_oval(-.570, -.112, .036, .014, 1.12), '#c98f52', True, .004)


def casinha(T, x, y, w, h, cor, porta=False, chif=False, seed=0, toldo=None):
    """A house of the town: the side that turns from the sun, the beams' ends, the frames of the windows, the lines of its courses."""
    r = np.random.default_rng(seed); esc = mixa(cor, '#5a3a30', .30); ln = .0034; moldura_ = VERM if cor not in (VERM, '#c4604a') else CREME
    T.f([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], cor, True, ln); T.f([(x + w * .84, y), (x + w, y), (x + w, y + h), (x + w * .84, y + h)], esc, None); T.l([(x + w * .84, y), (x + w * .84, y + h)], .0020, LINHA, .7); T.f([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], cor, True, ln, 0) if 0 else None
    if cor in (CREME, '#efe2c4', '#e6c9a8'): [T.l([(x + .004, yy), (x + w * .83, yy)], .0014, '#a58a66', .8) for yy in np.arange(y + .016, y + h - .02, .016)]; [T.l([(x + (i + .5 * (j % 2)) * .028, yy), (x + (i + .5 * (j % 2)) * .028, yy + .016)], .0012, '#a58a66', .7) for j, yy in enumerate(np.arange(y + .016, y + h - .034, .016)) for i in range(1, int(w * .8 / .028) + 1)]
    T.f([(x - .004, y + h - .014), (x + w + .004, y + h - .014), (x + w + .004, y + h), (x - .004, y + h)], moldura_ if cor != OCRE else AZUL, True, .0028); n = max(2, int(w / .020)); [T.d(x + w * (i + .5) / n, y + h - .021, .0042, '#7a4a30', True, .0018) for i in range(n)]
    m = max(1, int(w / .062)); nv = int((h - .026) / .062); j_ = int(r.integers(0, m))
    for j in range(nv):
        for i in range(m):
            a = x + w * .84 * (i + .5) / m; b = y + h - .058 - j * .062
            if porta and j == nv - 1 and i == j_: T.f([(a - .015, y), (a + .015, y), (a + .015, y + .048), (a - .015, y + .048)], moldura_, True, .0026); T.f([(a - .010, y), (a + .010, y), (a + .010, y + .043), (a - .010, y + .043)], '#4a2a20', None); T.l([(a, y), (a, y + .043)], .0016, '#8a5a34'); continue
            if b < y + .02 or r.random() < .16: continue
            T.f([(a - .0135, b - .017), (a + .0135, b - .017), (a + .0135, b + .019), (a - .0135, b + .019)], moldura_, True, .0024); T.f([(a - .0092, b - .0125), (a + .0092, b - .0125), (a + .0092, b + .0145), (a - .0092, b + .0145)], '#24404f' if cor != AZUL else '#1d2a38', None); T.l([(a, b - .0125), (a, b + .0145)], .0024, moldura_); T.l([(a - .0092, b + .001), (a + .0092, b + .001)], .0024, moldura_); T.l([(a - .017, b - .019), (a + .017, b - .019)], .0045, LINHA); T.l([(a - .016, b - .0188), (a + .016, b - .0188)], .0026, CREME)
    if toldo: T.f([(x - .005, y + .062), (x + w * .8, y + .062), (x + w * .8 + .016, y + .044), (x - .022, y + .044)], toldo, True, .0028); [T.l([(q, y + .062), (q - .004, y + .045)], .006, CREME) for q in np.arange(x + .006, x + w * .8, .017)]; [T.l([(q, y), (q, y + .046)], .0032, LINHA) for q in (x - .018, x + w * .8 + .012)]
    if chif: [T.f(np.vstack([[(-.42, 0)], curva([(-.44, .30), (-.52, .72), (-.40, 1.0)], 6), curva([(-.24, .62), (-.12, .34), (0, .28), (.12, .34), (.24, .62)], 7), curva([(.40, 1.0), (.52, .72), (.44, .30)], 6), [(.42, 0)]]) * .025 + [x + w * (i + .5) / 2, y + h], '#fff8ea', True, .0026) for i in range(2)]


def arvore(T, x, y, H, tipo='oliva', seed=0):
    """A tree a hand high: the olive's cloud of small leaves, or the straight cypress, or the pine."""
    r = np.random.default_rng(seed)
    if tipo == 'cipreste':
        P = curva([(x - H * .05, y + H * .10), (x - H * .115, y + H * .36), (x - H * .06, y + H * .78), (x, y + H), (x + H * .06, y + H * .78), (x + H * .115, y + H * .36), (x + H * .05, y + H * .10)], 6, True); T.l([(x, y), (x, y + H * .2)], H * .05, '#6b4430'); T.f(P, '#41603f', LINHA, .0032)
        with T.corte(P): [T.l(curva([(x + q * H, y + H * .1), (x + q * H * 1.2, y + H * .5), (x + q * H * .2, y + H * .95)], 6), [.001, .0042, .001], c) for q, c in ((-.07, '#7d9a62'), (-.03, '#5d7d55'), (.03, '#2c4430'), (.07, '#2c4430'))]
        return
    tr = [curva([(x + s * H * .05, y), (x - s * H * .03, y + H * .22), (x + s * H * .10, y + H * .48)], 6) for s in (1, -1)]; [T.l(q, [H * .085, H * .055, H * .030], LINHA) for q in tr]; [T.l(q, [H * .055, H * .030, H * .012], '#a8764a') for q in tr]
    lobos = [(-.24, .52, .17), (.24, .54, .17), (-.13, .74, .19), (.14, .76, .18), (0, .58, .19), (0, .90, .14)]
    for i, (a, b, q) in enumerate(lobos): P = mo.poe(curva([(cos(t) * q * H * r.uniform(.92, 1.08), sin(t) * q * H * .80 * r.uniform(.92, 1.08)) for t in np.linspace(0, tau, 10)[:-1]], 4, True), x + a * H, y + b * H); T.f(P, ('#5d7d55', '#41603f')[i % 2], LINHA, .0030)
    for a, b, q in lobos:
        for _ in range(15): g, d = r.uniform(0, tau), q * H * .88 * sqrt_(r.random()); c = (x + a * H + cos(g) * d, y + b * H + sin(g) * d * .8); T.f(poe_oval(*c, H * .036, H * .013, r.uniform(0, pi)), ('#8fae7a', '#7d9a62', '#a9bf9a', '#41603f')[int(r.integers(4))], None)


sqrt_ = lambda v: float(np.sqrt(v))


def cabra(T, x, y, k, vira=False, cor='#c98f52', pose='pe', seed=0):
    """A small goat of the hillside, 1 high at the shoulder's hump: grazing, looking, or up on its hind legs at a bush."""
    esc = mixa(cor, '#3a2018', .45); g = .75 if pose == 'sobe' else 0
    with T.em(x, y, k, vira):
        R = lambda P: roda(np.asarray(P, float), g, (-.36, .52)); perna = lambda P, c, w=1.: (T.l(curva(P, 4), [.17 * w, .105 * w, .085], LINHA), T.l(curva(P, 4), [.12 * w, .060 * w, .045], c), T.l([(P[-1][0] - .01, P[-1][1] + .01), (P[-1][0] + .05, P[-1][1])], .075, LINHA))
        perna([(-.40, .55), (-.32, .30), (-.40, .03)], esc); perna(R([(.30, .55), (.33, .30), (.32, .03)]) if not g else R([(.30, .55), (.46, .40), (.50, .22)]), esc)
        C = R(curva([(-.52, .78), (-.20, .84), (.20, .82), (.42, .84), (.46, .62), (.30, .46), (-.10, .46), (-.44, .48), (-.56, .62)], 6, True)); pesc, cab, ca = dict(pe=((.62, 1.02), (.74, 1.20), -.25), pasta=((.62, .56), (.74, .24), -1.0), sobe=((.62, 1.02), (.76, 1.16), .15), olha=((.50, 1.06), (.44, 1.24), pi + .2))[pose]
        N = curva(R([(.28, .70), pesc, cab]), 6); h = R([cab])[0]; m = 1 if cos(ca) > 0 else -1; H = lambda P: roda(np.asarray(P, float) * (1, m), ca + g) + h
        T.f(R(curva([(-.52, .78), (-.66, .92), (-.60, .72)], 4, True)), cor, LINHA, .032); K_ = H(curva([(.05, .10), (.24, .02), (.33, -.06), (.27, -.13), (.08, -.10), (-.08, -.08), (-.10, .06)], 5, True)); S = junta(C, fita(N, [.34, .20, .15]), K_); T.f(S, cor, LINHA, .036)
        with T.corte(S): T.lava(R([(-.6, .56), (.5, .56), (.5, .3), (-.6, .3)]), '#f3e3c2', .85, .05); T.l(R([(-.55, .80), (.20, .84), (.42, .86)]), .07, esc); (T.f(R(curva([(-.30, .9), (-.05, .9), (-.02, .55), (-.22, .5), (-.34, .7)], 4, True)), '#f3e3c2', None) if seed % 2 else None)
        perna([(-.46, .56), (-.40, .32), (-.50, .02)], cor, 1.25); perna(R([(.36, .58), (.42, .30), (.40, .03)]) if not g else R([(.36, .60), (.56, .52), (.66, .36)]), cor)
        for d in (.04, -.02): T.l(H(curva([(-.01 + d, .08), (-.10 + d, .30), (-.28 + d, .38), (-.42 + d, .30)], 6)), [.085, .065, .02], LINHA); T.l(H(curva([(-.01 + d, .08), (-.10 + d, .30), (-.28 + d, .38), (-.42 + d, .30)], 6)), [.045, .030, .006], '#a59c8c')
        T.l(H([(-.05, .02), (-.18, -.02)]), [.06, .02], esc); T.d(*H([(.09, .015)])[0], .026, LINHA); T.l(H([(.20, -.11), (.17, -.24)]), [.05, .01], esc)


def onda_mar(T, x, y, l, c='#cfe3df', a=1.): T.l(curva([(x - l * .5, y), (x - l * .22, y + l * .13), (x + l * .06, y + l * .05), (x + l * .30, y + l * .14), (x + l * .5, y + l * .02)], 6), [.0006, .0034, .0008], c, a)


def costa(T, pts, cor, r, base=-.02, bandas=((.012, VERM, .0040), (.022, CREME, .0050), (.034, None, .0034))):
    """A piece of land: its skyline by the hand, the bands that follow it inside, stones on it."""
    P = curva(pts, 10); S = np.vstack([P, [(P[-1, 0], base), (P[0, 0], base)]]); T.f(S, cor, True, .0044)
    with T.corte(S): [T.l(P - [0, d], w__, c or mixa(cor, '#6b3a20', .4)) for d, c, w__ in bandas]
    return P


def pedras(T, x0, x1, y, a, seed):
    r = np.random.default_rng(seed); x = x0; i = seed
    while x < x1: q = a * r.uniform(.7, 1.2); seixo(T, x + q, y + r.uniform(-.1, .1) * a, q, q * r.uniform(.55, .8), r.uniform(-.2, .2), i, r, .8); x += q * 1.7; i += 1 + int(r.integers(0, 3))


def porto(P):
    """The study's frieze, 2 × 3.6 m × .46, a feast day on the water seen from one side: the town on its rock with everybody at the quay and on the roofs, the ships
    that pass before it, dolphins; then the fishermen, the other shore with its beached boat, the hill of goats, olives and bees, the women who come down to the spring."""
    w, h = 3.6, .46; F = dupla(w, h, 211); fio3 = [(0, .0040, LINHA), (.0090, .0056, '#fbf2de'), (.0155, .0030, VERM)]
    terras(F, w, h, [('#f1e4c6', -9, 0, 0, 1, 1, []), ('#d9a7a0', .418, .012, 1.4, 2, 1, fio3), ('#e6ba66', .352, .016, 3.0, 2, -1, fio3), ('#6fa6b4', .305, .006, .4, 2, -1, [(0, .0036, LINHA), (.008, .0034, '#fbf2de')])])
    T = Tela(F, LINHA, .003); L = 2 * w; r = np.random.default_rng(12)
    for j in range(13):
        for i in range(int(L / .115) + 1): x, y = (i + .5 * (j % 2)) * .115 + r.normal(0, .012), .012 + j * .0225 + r.normal(0, .002); onda_mar(T, x, y, r.uniform(.05, .085), ('#d6e8e0', '#bcd9d8', '#41788c')[int(r.integers(3))], .9)
    # the far shore: small trees, a far town of three houses, birds
    for x, H, t in ((2.05, .060, 0), (2.36, .075, 1), (2.42, .066, 1), (2.80, .062, 0), (3.12, .070, 1), (3.40, .058, 0), (3.80, .062, 0), (4.02, .074, 1), (4.36, .060, 0), (4.62, .070, 1), (4.68, .058, 1), (.20, .058, 0), (6.98, .062, 0)): arvore(T, x, .338, H, ('oliva', 'cipreste')[t], int(x * 100))
    for x, w1, h1, c in ((2.56, .060, .055, CREME), (2.51, .050, .075, '#c4604a'), (4.18, .055, .060, CREME), (4.23, .060, .045, AZUL)): casinha(T, x, .335, w1, h1, c, seed=int(x * 100))
    if not CRU: T.assenta(vario=.10, treme=.0006, ang=.1, seed=1); T = Tela(F, LINHA, .003)
    # ---- the first shore: the rock, the town in four rows, the quay
    costa(T, [(.26, -.02), (.33, .05), (.42, .075), (.60, .16), (.80, .225), (1.02, .215), (1.22, .150), (1.38, .080), (1.66, .066), (1.76, .058), (1.79, -.02)], '#dcab52', r)
    cs = (CREME, OCRE, '#efe2c4', '#c4604a', AZUL, CREME, '#e6c9a8')
    for x, y, w1, h1, c, ch, s in ((.66, .215, .105, .130, 0, 0, 1), (.77, .225, .120, .165, 3, 1, 2), (.89, .225, .110, .120, 4, 0, 3), (1.00, .205, .105, .150, 1, 0, 4)): casinha(T, x, y, w1, h1, cs[c], False, ch, s)
    arvore(T, .60, .165, .13, 'cipreste', 5); arvore(T, 1.14, .180, .12, 'cipreste', 6)
    for x, y, w1, h1, c, p, s in ((.565, .135, .110, .120, 2, 0, 11), (.675, .140, .105, .100, 1, 1, 12), (.785, .150, .115, .125, 0, 0, 13), (.905, .145, .110, .100, 3, 1, 14), (1.02, .135, .115, .125, 5, 0, 15), (1.14, .115, .100, .100, 4, 1, 16)): casinha(T, x, y, w1, h1, cs[c], bool(p), s == 13, s)
    for x, y, w1, h1, c, s, t in ((.475, .070, .110, .100, 4, 21, None), (.590, .070, .120, .090, 0, 22, VERM), (.715, .070, .105, .110, 3, 23, None), (.825, .070, .125, .085, 1, 24, AZUL), (.955, .070, .110, .105, 6, 25, None), (1.07, .066, .120, .085, 2, 26, VERM), (1.195, .064, .100, .098, 1, 27, None)): casinha(T, x, y, w1, h1, cs[c], True, s == 25, s, t)
    # on the roofs, those who look and wave
    for i, (x, y, pose, c, b, f, v, lv) in enumerate(((.70, .345, 'acena', AZUL, OCRE, 0, 0, None), (.95, .345, 'chama', CREME, VERM, 1, 0, None), (1.05, .355, 'aponta', '#c4604a', CREME, 0, 0, None), (.605, .255, 'pe', OCRE, VERM, 1, 0, None), (.735, .240, 'acena', CREME, AZUL, 1, 0, 'ramo'), (.955, .245, 'pe', '#7fb0c4', VERM, 0, 1, None), (1.075, .260, 'acena', VERM, CREME, 1, 0, None), (1.19, .215, 'chama', OCRE, AZUL, 0, 0, None), (.53, .170, 'acena', CREME, VERM, 0, 1, None), (.765, .180, 'aponta', AZUL, CREME, 0, 0, None), (1.01, .175, 'pe', VERM, OCRE, 1, 0, None), (1.245, .162, 'acena', '#7fb0c4', CREME, 1, 0, 'ramo'))): gente(T, x, y, .066, pose, c, b, bool(f), i, bool(v), lv, i)
    # the quay of squared stone, who works and who waits on it
    T.f([(.40, .030), (1.80, .030), (1.80, .062), (.40, .062)], '#e6d6b4', True, .0042); T.l([(.40, .0605), (1.80, .0605)], .0060, VERM); [T.l([(q, .031), (q, .056)], .0018, LINHA, .7) for q in np.arange(.44, 1.80, .048)]; T.l([(.40, .044), (1.80, .044)], .0018, LINHA, .7)
    for x in (1.355, 1.395, 1.375): T.f(mo.poe(curva([(-.010, 0), (-.021, .024), (-.013, .043), (.013, .043), (.021, .024), (.010, 0)], 5, True), x, .062 + (.036 if x == 1.375 else 0)), ('#c98f52', '#b06a48')[x == 1.395], True, .0030); T.l([(x - .018, .062 + .022 + (.036 if x == 1.375 else 0)), (x + .018, .062 + .022 + (.036 if x == 1.375 else 0))], .0040, VERM)
    for i, (x, pose, c, b, f, v, lv) in enumerate(((1.30, 'carga', CREME, VERM, 0, 1, 'jarro'), (1.445, 'pe', AZUL, OCRE, 0, 0, None), (1.52, 'leva', OCRE, VERM, 0, 1, 'peixes'), (1.60, 'carga', '#c4604a', CREME, 1, 1, 'cesto'), (1.675, 'acena', CREME, AZUL, 1, 0, None), (1.745, 'chama', OCRE, AZUL, 0, 0, None), (.445, 'aponta', CREME, VERM, 0, 1, None))): gente(T, x, .064, .078, pose, c, b, bool(f), i + 1, bool(v), lv, i + 2, i == 1)
    pedras(T, .30, .42, .020, .022, 3)
    # ---- the ships of the feast
    barco(T, 2.24, .125, .56, CREME, VERM, AZUL, True, 1, 'golfinho', 'flor'); barco(T, 2.98, .150, .52, OCRE, AZUL, VERM, True, 2, 'espiral', 'sol', dentro=2)
    barco(T, 3.98, .105, .55, '#c4604a', CREME, OCRE, True, 3, 'estrela', 'ave', vela=True)
    [golfinho(T, x, y, k, g, True, .75) for x, y, k, g in ((1.96, .050, .058, .2), (2.62, .058, .066, .1), (2.76, .034, .050, -.1), (3.30, .060, .062, .25), (3.44, .036, .050, 0), (3.52, .20, .050, .2))]; [peixe(T, x, y, .030, g, c, bool(v), CREME, OCRE) for x, y, g, c, v in ((2.36, .026, .1, VERM, 1), (2.44, .034, -.1, AZUL, 1), (3.74, .030, 0, VERM, 1), (.12, .060, 0, AZUL, 0), (.18, .040, .1, VERM, 0), (.10, .150, 0, VERM, 1), (7.05, .070, 0, AZUL, 0))]
    # two fishermen in their small boat, the net between them
    X, Y = 4.62, .125
    N = curva([(X + .060, Y + .070), (X + .16, Y + .030), (X + .185, Y - .060), (X + .11, Y - .095), (X + .055, Y - .050)], 7)
    with T.corte(np.vstack([N, [(X + .05, Y + .03)]])): [T.l([(X + q, Y - .12), (X + q + s * .16, Y + .09)], .0016, '#f1e4c6') for q in np.arange(-.12, .34, .013) for s in (1, -1)]
    T.l(N, .0032, '#7a4a30'); [T.d(*q, .0055, '#c98a3c', True, .0018) for q in N[2::4]]; peixe(T, X + .125, Y - .040, .034, .5, VERM, False, CREME, OCRE); peixe(T, X + .135, Y - .005, .030, -.4, OCRE, True, CREME, VERM)
    T.f(np.vstack([curva([(X - .125, Y + .045), (X - .07, Y + .012), (X + .07, Y + .012), (X + .125, Y + .045)], 6), curva([(X + .125, Y + .045), (X + .07, Y - .024), (X - .07, Y - .024), (X - .125, Y + .045)], 6)]), AZUL, True, .0036); T.l(curva([(X - .11, Y + .028), (X, Y + .000), (X + .11, Y + .028)], 6), .0060, CREME)
    gente(T, X + .035, Y + .008, .078, 'puxa', CREME, VERM, pele=2, seed=4); gente(T, X - .062, Y + .010, .076, 'leva', OCRE, AZUL, pele=0, seed=5, vira=True)
    # ---- the other shore: the beach with its boat, the hill
    costa(T, [(4.95, -.02), (5.02, .030), (5.16, .052), (5.34, .072), (5.52, .125), (5.70, .215), (5.90, .268), (6.12, .262), (6.34, .200), (6.52, .130), (6.70, .080), (6.88, .050), (6.97, -.02)], '#e0b566', r, bandas=((.014, '#fbf2de', .0060), (.030, '#c98a3c', .0040), (.052, '#c4604a', .0060), (.080, '#c98a3c', .0034)))
    T.f(np.vstack([curva([(5.115, .110), (5.16, .068), (5.29, .066), (5.345, .118)], 6), curva([(5.345, .118), (5.29, .038), (5.16, .040), (5.115, .110)], 6)]), '#c4604a', True, .0036); T.l(curva([(5.13, .090), (5.22, .058), (5.33, .098)], 6), .0060, CREME); [T.l([(q, .066), (q - .012, .038)], .005, '#6b4430') for q in (5.17, 5.28)]
    for i, (x, y, pose, c, b, f, v, lv) in enumerate(((5.07, .046, 'acena', OCRE, VERM, 0, 1, None), (5.40, .085, 'leva', CREME, AZUL, 0, 1, 'peixes'))): gente(T, x, y, .080, pose, c, b, bool(f), i, bool(v), lv, i + 1)
    # the fold on the slope, the hives, the trees
    arvore(T, 5.60, .158, .155, 'oliva', 31); arvore(T, 6.03, .262, .165, 'oliva', 32); arvore(T, 6.40, .180, .135, 'oliva', 33); arvore(T, 5.76, .238, .16, 'cipreste', 34); arvore(T, 5.815, .250, .135, 'cipreste', 35)
    gente(T, 5.905, .262, .090, 'flauta', AZUL, OCRE, pele=1, leva='flauta', seed=4)
    for x, y, k, v, c, p_, s in ((5.70, .205, .058, 0, '#c98f52', 'pasta', 0), (6.135, .256, .064, 1, '#efe2c4', 'sobe', 2), (6.27, .222, .056, 0, '#8a5a40', 'pe', 1), (5.80, .165, .056, 1, '#f3e8d2', 'pe', 0), (5.97, .190, .060, 0, '#c98f52', 'olha', 1), (6.12, .165, .054, 1, '#8a5a40', 'pasta', 0), (5.90, .120, .046, 0, '#e0c090', 'pe', 0), (6.02, .110, .048, 1, '#c98f52', 'pasta', 1)): cabra(T, x, y, k, bool(v), c, p_, s)
    for i, x in enumerate((6.215, 6.255, 6.295)): y = .115 - i * .006; T.f(curva([(x - .019, y), (x - .020, y + .022), (x, y + .042), (x + .020, y + .022), (x + .019, y)], 5), '#d9a24e', True, .0030); [T.l([(x - .018, y + q), (x + .018, y + q)], .0020, '#8a5a34') for q in (.012, .022, .031)]; T.d(x, y + .008, .0045, LINHA)
    [T.d(6.25 + a, .165 + b, .0028, OCRE, True, .0014) for a, b in ((-.03, .0), (.0, .012), (.03, -.004), (.045, .014))]
    # the spring in its stone, those who come down to it
    T.f([(6.70, .076), (6.80, .062), (6.80, .118), (6.70, .118)], '#e6d6b4', True, .0036); T.f([(6.694, .114), (6.806, .114), (6.806, .124), (6.694, .124)], VERM, True, .0028); T.f(curva([(6.735, .072), (6.735, .096), (6.75, .104), (6.765, .096), (6.765, .068)], 5), '#24566f', True, .0028); T.l(curva([(6.752, .082), (6.775, .068), (6.80, .040), (6.85, .010)], 6), [.006, .012, .020], '#8fc0c8')
    for i, (x, y, pose, c, b, f, v, lv) in enumerate(((6.48, .140, 'carga', CREME, VERM, 1, 0, 'jarro'), (6.575, .108, 'carga', AZUL, OCRE, 1, 0, 'jarro'), (6.655, .086, 'leva', OCRE, AZUL, 1, 0, None), (6.36, .150, 'cajado', '#c4604a', CREME, 0, 1, 'cajado'))): gente(T, x, y, .084, pose, c, b, bool(f), i + 1, bool(v), lv, i + 1, i == 3)
    for x, y, H, s, c in ((5.50, .040, .060, 1, VERM), (5.66, .070, .055, 2, CREME), (6.45, .055, .060, 3, VERM), (6.10, .030, .060, 4, CREME), (5.82, .030, .055, 5, VERM)): touceira(T, x, y, H, 2, c, seed=s) if not CRU or 1 else None
    for x, y, H, s in ((5.62, .120, .040, 41), (5.74, .080, .034, 42), (6.17, .068, .040, 43), (6.38, .095, .034, 44), (5.36, .040, .034, 45), (6.56, .055, .036, 46), (5.90, .062, .032, 47)): q = np.random.default_rng(s); T.f(curva([(x - H * .75, y), (x - H * .62, y + H * .55), (x - H * .10, y + H * .86), (x + H * .50, y + H * .62), (x + H * .75, y)], 6), ('#5d7d55', '#41603f')[s % 2], True, .0028); [T.f(poe_oval(x + q.uniform(-.5, .5) * H, y + q.uniform(.12, .62) * H, H * .13, H * .05, q.uniform(0, 3)), ('#a9bf9a', '#8fae7a')[i % 2], None) for i in range(11)]; [T.d(x + q.uniform(-.5, .5) * H, y + q.uniform(.15, .65) * H, .0030, (VERM, CREME)[s % 2]) for i in range(4)]
    pedras(T, 4.99, 6.95, .010, .024, 5); golfinho(T, .10, .110, .060, .25, False, .75); golfinho(T, 7.08, .036, .052, .1, False, .75)
    [andorinha(T, x, y, .034, g, bool(v), .1) for x, y, g, v in ((1.36, .37, .2, 0), (1.52, .41, -.1, 0), (3.50, .40, .3, 1), (4.86, .39, 0, 0), (5.36, .36, .2, 1), (6.62, .38, -.2, 0))]
    if CRU: return olha(T, 'porto', .5)
    T.assenta(vario=.08, treme=.0004, grosso=.0002, ang=.7, seed=3); [F.chapa(F.faixa(a, b), c, .02, vario=.1, cobre=1.08, passo=.01) for a, b, c in ((h - .009, h + 1, VERM), (h - .0125, h - .009, '#fbf2de'))]
    F.tempo(.16, .08, .05, .5); F.r = np.clip(F.r, .5, 1); return parte(F, P, 'porto', w, h)


# ------------------------------ the floor of the feast ------------------------------
def polvinho(T, x, y, k, g=0., cor='#d98f6a'):
    """A small octopus, spread flat as from a pot: eight arms that roll at their ends."""
    with T.em(x, y, k, False, g):
        for i, (a0, sg, c3) in enumerate([(a, sg, c) for a, c in ((-1.30, 4.6), (-.78, 5.2), (-.22, 5.6), (.42, -5.8)) for sg in (1, -1)]):
            n = 44; t = np.linspace(0, 1, n); an = a0 + .9 * np.sin(t * 4.2) * np.sign(c3) * -.45 + c3 * t ** 5; L = (1.30, 1.42, 1.40, 1.22)[i // 2]; Q = np.stack([.10 + np.cumsum(np.cos(an)) * L / n, -.06 + np.cumsum(np.sin(an)) * L / n], 1) * [sg, 1]; W = .20 * (1 - t) ** .72 + .032; T.f(fita(Q, W, (0, 1)), cor, LINHA, .026); N = np.stack([-np.gradient(Q[:, 1]), np.gradient(Q[:, 0])], 1); N /= np.hypot(*N.T)[:, None]; s_ = -sg * np.sign(c3)
            [T.d(*(Q[j] - N[j] * W[j] * .24 * s_), W[j] * .17, '#f8e6c8', '#8a3a28', .010) for j in range(9, 36, 4)]
        m = curva([(0, -.16), (-.20, -.08), (-.26, .14), (-.24, .42), (0, .58), (.24, .42), (.26, .14), (.20, -.08)], 8, True); T.f(m, cor, LINHA, .026)
        with T.corte(m): T.lava(m[:len(m) // 2] - [.06, 0], '#a63a2a', .45, .05); [T.d(a, b, c, '#a63a2a') for a, b, c in ((-.06, .42, .03), (.08, .36, .035), (0, .28, .025), (.13, .24, .022), (-.13, .28, .022))]
        for sg in (1, -1): T.d(sg * .125, .02, .078, '#c98a3c', LINHA, .016); T.d(sg * .125, .02, .058, '#fbf3e2'); T.f(poe_oval(sg * .125, .02, .045, .020), LINHA, None)


def tartaruga(T, x, y, k, g=0.):
    """A turtle seen from above, swimming: the shell in its plates, the four oars."""
    v = '#7d9a62'
    with T.em(x, y, k, False, g):
        for sg in (1, -1): T.f(curva([(.28, sg * .28), (.50, sg * .62), (.30, sg * .96), (.06, sg * 1.02), (.12, sg * .66), (.04, sg * .36)], 6, True), v, LINHA, .028); T.f(curva([(-.46, sg * .24), (-.78, sg * .46), (-.88, sg * .36), (-.70, sg * .14)], 5, True), v, LINHA, .028); [T.d(a, sg * b, .032, '#41603f') for a, b in ((.32, .60), (.24, .78), (.16, .90), (-.72, .36))]
        T.f(curva([(.56, .10), (.74, .15), (.94, .08), (.98, 0), (.94, -.08), (.74, -.15), (.56, -.10)], 5, True), v, LINHA, .028); T.f([(-.60, .06), (-.80, 0), (-.60, -.06)], v, LINHA, .02); [T.d(.84, sg * .07, .022, LINHA) for sg in (1, -1)]
        S = poe_oval(-.02, 0, .64, .50); T.f(S, '#c98a3c', LINHA, .034)
        with T.corte(S):
            for a in (-.40, -.02, .36): T.f([(a - .19, 0), (a - .10, .17), (a + .10, .17), (a + .19, 0), (a + .10, -.17), (a - .10, -.17)], '#e3b45e', '#7a4a24', .022); T.f([(a - .10, 0), (a - .05, .08), (a + .05, .08), (a + .10, 0), (a + .05, -.08), (a - .05, -.08)], '#c98a3c', None)
            for sg in (1, -1): [T.l([(a - .10 * 1, sg * .17), (a - .16, sg * .50)], .022, '#7a4a24') or T.l([(a + .10, sg * .17), (a + .16, sg * .50)], .022, '#7a4a24') for a in (-.40, -.02, .36)]


def nautilo(T, x, y, k, g=0., vira=False):
    """The argonaut: a shell rolled like the wave, three arms thrown out as if they were sails."""
    with T.em(x, y, k, vira, g):
        for a, L, c in ((.95, .95, 1), (.55, 1.0, 1), (.10, .95, 1)): n = 40; t = np.linspace(0, 1, n); an = a + 1.1 * t - 6.2 * t ** 4 * c; Q = np.stack([.34 + np.cumsum(np.cos(an)) * L / n, .02 + np.cumsum(np.sin(an)) * L / n], 1); T.f(fita(Q, .10 * (1 - t) ** .6 + .035, (0, 1)), '#d98f6a', LINHA, .024)
        E = mo.espiral(-.10, .0, .62, .05, -.35, -1.75, 80); P = np.vstack([curva([(.50, .22), (.20, .54), (-.30, .52), (-.68, .10), (-.58, -.36), (-.10, -.58), (.34, -.40), (.56, -.10)], 7, True)]); T.f(P, '#f3e6c8', LINHA, .034)
        with T.corte(P): [T.l([(-.10 + cos(a) * .16, cos(0) * 0 + sin(a) * .16), (-.10 + cos(a + .35) * .8, sin(a + .35) * .8)], [.02, .06], ('#a63a2a', '#2e6c8e')[i % 2]) for i, a in enumerate(np.arange(16) * tau / 16)]; T.l(E, [.05, .034, .03], LINHA)
        T.d(.40, .10, .085, '#fbf3e2', LINHA, .020); T.d(.42, .10, .040, LINHA)


def ondas_chao(P):
    """The floor of the feast, 2.4 m: the sea in sixteen painted squares, chequered — eight that only roll, in the blue, the ochre and the rose of the walls, each
    turned a quarter from the next; eight where something swims, no two alike and none with its head to the same wall."""
    L, u = 2.4, .6; F = Mural(L, L, 1024 / L, CREME, 1, 221, True, True, W=1024, H=1024); F.alma = np.broadcast_to(lin(hexa('#d9ccb0')), F.c.shape).astype(np.float32); T = Tela(F, TRACO, .0042); q = u / 2; i0 = .034; A_, R_, O_, C_ = '#5f98a8', '#c4705a', '#dcae5a', '#f0e4c8'
    dentro = lambda: T.corte([(-q + i0, -q + i0), (q - i0, -q + i0), (q - i0, q - i0), (-q + i0, q - i0)]); chao = lambda c: T.f([(-q, -q), (q, -q), (q, q), (-q, q)], c, None)
    def rolos(c1, c2, n=4):   # (three rows of breakers, each on its own ground line)
        chao(c1); H = (u - 2 * i0) / 3
        for j in range(3): y = -q + i0 + j * H; T.c.save(); T.c.translate(-q - (u / n / 2 if j % 2 else 0), 0); mo.onda(T.c, T.cor(c2), u * (1 + 1 / n), y + H * .10, y + H * .93, n + 1, .30); T.c.restore(); T.l([(-q, y), (q, y)], .0045, TRACO)
    def ondas(cs):            # (the country's bands, laid flat: broad swells one under the other, their lines between)
        chao(cs[0]); X = np.linspace(-q - .02, q + .02, 40)
        for j in range(5): y = .27 - j * .125; e = y + .030 * np.sin(tau * X / u * 1.0 + .6) + .008 * np.sin(tau * X / u * 2 + 1); T.f(np.vstack([np.stack([X, e], 1), [(q + .02, -q - .1), (-q - .02, -q - .1)]]), cs[(j + 1) % len(cs)], TRACO, .0055); [T.l(np.stack([X, e - d], 1), w_, c) for d, w_, c in ((.015, .0080, C_ if cs[(j + 1) % len(cs)] != C_ else A_), (.030, .0040, TRACO if cs[(j + 1) % len(cs)] == C_ else C_))]
    def agua_(c='#dfe3d2', l='#8fb4b8'):
        chao(c)
        for j in range(-4, 5):
            for i in range(-3, 4): x, y = (i + .5 * (j % 2)) * .15, j * .066; T.l(curva([(x - .066, y + .010), (x - .03, y - .015), (x + .015, y - .015), (x + .066, y + .010)], 6), [.0015, .0062, .0015], l)
    def dois(): agua_(); golfinho(T, -.02, .105, .185, .15, False, .75); golfinho(T, .03, -.115, .185, .15 + pi, False, .75)
    def cardume(): agua_('#efe3c6', '#c9ab74'); [peixe(T, x, y, .150, g, c, False, C_, l_) for x, y, g, c, l_ in ((.09, .155, .1, '#2e6c8e', OCRE), (-.09, .065, -.05, R_, C_), (.10, -.030, .05, '#2e6c8e', OCRE), (-.08, -.125, .1, O_, R_), (.13, -.190, 0, '#5f98a8', R_))]
    def um(): agua_('#efe3c6', '#9fbcb8'); golfinho(T, .0, .02, .230, .30, False, .85); [peixe(T, x, y, .085, g, c, False, C_, OCRE) for x, y, g, c in ((-.13, .19, .2, R_), (.12, -.18, -.1, '#2e6c8e'))]
    def pol(): agua_('#c9dbd4', '#7fa9ae'); polvinho(T, 0, .010, .195)
    def tar(): agua_('#d3dfd2', '#86adb0'); tartaruga(T, -.02, 0, .225, .55)
    def nau(): agua_('#efe3c6', '#c9ab74'); nautilo(T, -.055, -.02, .215, .12); [T.d(x, y, .011, None or '#7fb0c4', TRACO, .003) for x, y in ((-.18, .19), (-.14, .215), (.19, -.18))]
    def estrelas():
        agua_('#c9dbd4', '#7fa9ae')
        for x, y, k, g, c in ((-.075, .085, .135, .2, O_), (.110, -.095, .105, .9, R_)): a = np.linspace(0, tau, 11)[:-1] + g; T.f(curva(np.stack([np.cos(a), np.sin(a)], 1) * np.where(np.arange(10) % 2, .40, 1)[:, None] * k + [x, y], 5, True), c, TRACO, .0055); [T.d(x + cos(b) * k * m, y + sin(b) * k * m, k * .060, C_) for b in a[::2] for m in (.25, .47, .69)]
        concha(T, .125, .130, .085, .5, '#e9c9b4'); ourico(T, -.125, -.135, .070)
    def voam():               # (flying fish, their fins like fans)
        agua_('#efe3c6', '#9fbcb8')
        for x, y, g, c in ((-.02, .085, .25, '#2e6c8e'), (.035, -.135, .20, R_)):
            with T.em(x, y, .27, False, g):
                for z, a0, n_ in ((-1, 1.95, 6), (1, 2.25, 7)): an = np.linspace(a0 - .42, a0 + .42, n_ * 4 + 1); R = .50; pt = np.stack([.10 + np.cos(an) * R * (1 - .07 * (np.arange(len(an)) % 4 == 0)), .08 * 1 + np.sin(an) * R * (1 - .07 * (np.arange(len(an)) % 4 == 0))], 1); T.f(np.vstack([[(.12, .06)], pt]), '#8fbccd' if z > 0 else '#6f9aab', TRACO, .016); [T.l([(.12, .06), pt[i]], [.004, .012], TRACO) for i in range(4, len(an) - 1, 4)]
            peixe(T, x, y, .27, g, c, False, C_, OCRE)
    M_ = ((lambda: rolos(A_, C_), um, lambda: ondas(('#7fb0b8', C_, O_)), pol), (cardume, lambda: ondas((R_, C_, '#e6b8a0')), tar, lambda: rolos(O_, C_)), (lambda: ondas((C_, O_, '#7fb0b8')), voam, lambda: rolos(R_, C_), dois), (nau, lambda: rolos('#7fb0b8', C_), estrelas, lambda: ondas(('#5f98a8', C_, '#a9cdcf'))))
    G_ = ((0, 1, 3, 2), (2, 1, 0, 3), (1, 3, 2, 0), (0, 3, 1, 2))
    for i in range(4):
        for j in range(4):
            with T.em(j * u + q, i * u + q, 1, False, G_[i][j] * pi / 2):
                with dentro(): M_[i][j]()
    # the frames: cream, a red thread each side, a small flower where they cross
    for i in range(4):
        for j in range(4): x, y = j * u, i * u; T.f(np.array([(0, 0), (u, 0), (u, i0), (0, i0)]) + [x, y], C_, None); [T.f(p, C_, None) for p in ([(x, y), (x + i0, y), (x + i0, y + u), (x, y + u)], [(x + u - i0, y), (x + u, y), (x + u, y + u), (x + u - i0, y + u)], [(x, y + u - i0), (x + u, y + u - i0), (x + u, y + u), (x, y + u)])]
    for i in range(4):
        for j in range(4): x, y = j * u, i * u; T.l([(x + i0, y + i0), (x + u - i0, y + i0), (x + u - i0, y + u - i0), (x + i0, y + u - i0), (x + i0, y + i0)], .0095, TRACO); d = i0 * .52; T.l([(x + d, y + d), (x + u - d, y + d), (x + u - d, y + u - d), (x + d, y + u - d), (x + d, y + d)], .0085, '#a8432f')
    for i in range(5):
        for j in range(5): x, y = j * u, i * u; T.d(x, y, .040, C_, TRACO, .005); [T.f(poe_oval(x + cos(a) * .0225, y + sin(a) * .0225, .0125, .0080, a), '#a8432f', None) for a in np.arange(8) * tau / 8]; T.d(x, y, .0085, '#2e6c8e')
    if CRU: return olha(T, 'ondas-chao', 1)
    T.assenta(vario=.15, treme=.0012, ang=.5, seed=1); r = np.random.default_rng(8); n_ = F.ny // 4; F.c *= np.repeat(np.repeat(r.uniform(.90, 1.05, (4, 4)), n_, 0), n_, 1)[..., None].astype(np.float32)
    # (feet: the paint thinned in small scuffs where they go, down to the lime; a polish that comes and goes)
    a = ruido(F.ny, F.nx, .010 * F.px, 61, 3, k=.7) * .95 + ruido(F.ny, F.nx, .30 * F.px, 62, 3) * .75 + F.pincel(.02, .6) * .25; g = suave(.05, 1.15, a) * .60; F.c += (F.alma * .97 - F.c) * g[..., None]; F.r += g * .12; F.z -= g * .0006
    F.tempo(.40, .30, .0, .6); F.z *= .5; F.r = np.clip(F.r - .30, .32, 1); P.tile('ondas-chao', 'ondas-chao', (L, L)); return F.assa(raios=(.004, .012))


# ------------------------------ the cones ------------------------------
def cones(P):
    """The wall of cones, 1.2 m: pegs of baked clay driven into the plaster side by side, only their round heads seen, dipped in red, in black and in lime — a
    belt of zigzags under a belt of lozenges. The same picture gives each belt alone, to run along a wall (cones-zigue, cones-losango)."""
    from scipy.spatial import cKDTree
    L, nc, nl = 1.2, 60, 70; F = Folha(L, L, 1024 / L, 2, True, True, '#4a3a30', .85, 231, W=1024, H=1024); r = np.random.default_rng(17); p, v = L / nc, L / nl
    I, J = np.meshgrid(np.arange(nl), np.arange(nc), indexing='ij'); xc = J + .5 * (I % 2) + .25; X = xc * p + r.normal(0, p * .028, I.shape); Y = (I + .5) * v + r.normal(0, p * .028, I.shape); per = 20; dx = np.abs((xc - .25) % per - per / 2)   # (one step along is two rows up: the lines run true on the pegs' own diagonals)
    ZIG = 34; cor = np.zeros(I.shape, int); t = (I + 2 * dx).astype(int) % 16; cor = np.where(t < 5, 0, np.where(t < 8, 1, np.where(t < 13, 2, 1)))         # (0 red, 1 cream, 2 black)
    d = np.abs(I - (ZIG + 18.)) + 2 * dx; los = np.where(d < 3, 1, np.where(d < 7, 0, np.where(d < 10, 1, np.where(d < 14.5, 2, np.where(d < 17.5, 1, 0))))); d3 = np.minimum(np.abs(I - (ZIG + 1.)), np.abs(I - (nl - 1.))) + 2 * (per / 2 - dx); los = np.where((d3 < 9.5) & (d > 18), np.where(d3 < 4.5, 1, 2), np.where((d3 < 11.5) & (d > 18), 1, los)); cor = np.where(I >= ZIG, los, cor)
    for a, c in ((0, 2), (1, 1), (ZIG - 1, 1), (ZIG, 2), (ZIG + 1, 1), (nl - 1, 1)): cor[a] = c
    cor = cor.ravel(); P0 = np.stack([X.ravel(), Y.ravel()], 1); viz = np.concatenate([P0 + [a * L, b * L] for a in (-1, 0, 1) for b in (-1, 0, 1)]); idv = np.tile(np.arange(len(P0)), 9); g = np.all((viz > -.05) & (viz < L + .05), 1); viz, idv = viz[g], idv[g]
    yy = (F.ny - .5 - np.arange(F.ny)) / F.py; xx = (np.arange(F.nx) + .5) / F.px; Q = np.stack(np.meshgrid(xx, yy), -1).reshape(-1, 2).astype(np.float32); dist, k = cKDTree(viz).query(Q, workers=2); q = idv[k].reshape(F.ny, F.nx); dist = dist.reshape(F.ny, F.nx); C = viz[k].reshape(F.ny, F.nx, 2); n = len(P0)
    R = p * .5 * r.uniform(.93, 1.02, n); fora = r.normal(0, .0009, n); tomb = r.normal(0, .075, (n, 2)); tom = 1 + r.normal(0, .085, n); lasca = r.random(n) < .012; nua = r.random(n) < .04; rr = dist / R[q]; m = np.clip((1 - rr) * R[q] * F.px + .5, 0, 1); U = Q.reshape(F.ny, F.nx, 2) - C
    dome = np.sqrt(np.clip(1.10 - rr ** 2, 0, None)) * p * .34; dome = np.where(lasca[q], np.minimum(dome, p * .20 + ruido(F.ny, F.nx, 5, 3, 3) * .0008), dome); F.z = np.where(m > 0, dome + fora[q] + (U * tomb[q]).sum(-1), 0) * m - .0035 * (1 - m)
    base = np.stack([lin(hexa(c)) for c in ('#b24a35', '#efdfbc', '#35302f')]); barro = lin(hexa('#b98a62')); c = base[cor][q] * tom[q][..., None]; gasto = np.clip(suave(.42, .05, rr) * .5 * (nua[q] * 1.3 + .10) + ruido(F.ny, F.nx, 9, 5, 3) * .22, 0, .8)[..., None]; c = c + (barro - c) * gasto; c *= (1 + ruido(F.ny, F.nx, 14, 6, 4) * .16)[..., None]; c = np.where((lasca[q] & (rr < .8))[..., None], barro * .92, c)
    F.c = np.clip(F.c * (1 - m[..., None]) + c * m[..., None], 0, 1).astype(np.float32); F.c *= (1 - .55 * suave(.72, 1.02, rr) * m)[..., None]; F.r = np.clip(np.where(m > .5, np.array([.52, .60, .46])[cor][q], .9) + ruido(F.ny, F.nx, 40, 7, 3) * .10, .3, 1).astype(np.float32); F.z = F.z.astype(np.float32); F.z += ruido(F.ny, F.nx, .3 * F.px, 8, 3) * .0016
    P.tile('cones', 'cones', (L, L)); z = ZIG * v; P.trim('cones-zigue', 'cones', (0, ZIG / nl), z, L); P.trim('cones-losango', 'cones', (ZIG / nl, 1), L - z, L); return F.assa(raios=(.004, .010))


FAZ = {'perdizes': perdizes, 'porto': porto, 'ondas-chao': ondas_chao, 'cones': cones}
w_ = lambda q, *f: ('webp', q, *f)
GUARDA = {'perdizes': dict(heroi=1, a=w_(70), n=w_(46), o=w_(28)), 'porto': dict(heroi=1, a=w_(72), n=w_(44), o=w_(28)), 'ondas-chao': dict(a=w_(66), n=w_(48), o=w_(30)), 'cones': dict(a=w_(60), n=('jpeg', 50), o=w_(28))}

if __name__ == '__main__':
    if CRU: os.makedirs(of.dir, exist_ok=True); [FAZ[a](Pacote('classico', 'corte')) for a in sys.argv[1:] if a in FAZ]
    else: of.banca(FAZ, GUARDA, '-2')
