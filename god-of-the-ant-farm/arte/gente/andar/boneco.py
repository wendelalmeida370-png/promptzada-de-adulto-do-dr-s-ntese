# boneco: the five lay figures of the walk — carved wood, ball joints, no face —, all of one workshop: each part is turned (or hulled, for
# a foot and a hand) from the measures of the body that walks (passo.js, Passo.corpo), and only the tunic and the sack are soft. A figure
# is built once; a frame puts its parts where the walk says and cuts the tunic to it. No Blender: numpy, and barro.py takes the light.
import math
import numpy as np
from filme import corpos, gira
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
CLARA, ESCURA, LINHO, SACO, COURO = (.43, .245, .115), (.130, .062, .030), (.50, .455, .37), (.33, .235, .13), (.10, .052, .026)


def _entre(P, n):
    """Smooth rows between the rows P (the first column rising), n of them."""
    from scipy.interpolate import PchipInterpolator
    P = np.asarray(P, float); return PchipInterpolator(np.arange(len(P)), P, axis=0)(np.linspace(0, len(P) - 1, n))


def grade(V, ponta=(True, True)):
    """A closed tube from a grid of points (rings, round, 3): its triangles, the two ends shut."""
    m, k = V.shape[:2]; i = np.arange((m - 1) * k).reshape(m - 1, k); j = np.roll(i, -1, 1); F = np.stack([i, i + k, j + k, j], -1).reshape(-1, 4); v = V.reshape(-1, 3)
    F = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); e = []
    for q, a in ((0, ponta[0]), (m - 1, ponta[1])):
        if a: c = len(v); v = np.concatenate([v, V[q].mean(0)[None]]); r = np.arange(k) + q * k; s = np.roll(r, -1); e.append(np.stack([np.full(k, c), r, s] if q == 0 else [np.full(k, c), s, r], 1))
    return v, np.concatenate([F] + e)


def normal(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; n = np.cross(b - a, c - a); N = np.zeros_like(v)
    for k in range(3):
        for d in range(3): N[:, d] += np.bincount(f[:, k], n[:, d], len(v))
    return nrm(N)


def veio(v, cor, semente, forca=.42):
    """The wood's grain: the years' rings of a trunk whose heart is outside the part, cut lengthwise — long streaks, closing to an arch where the turning cuts across them."""
    r = np.random.RandomState(semente); a = r.uniform(0, 6.28); h = r.uniform(.05, .09); e = r.uniform(-.10, .10, 2); d = np.hypot(v[:, 0] - math.cos(a) * h - e[0] * v[:, 1], v[:, 2] - math.sin(a) * h - e[1] * v[:, 1]) + .0015 * np.sin(v[:, 1] * 23 + a) + .0006 * np.sin(v[:, 1] * 61 + 2 * a)
    x = d / .0115 + r.uniform(0, 1); x = x - np.floor(x); anel = x ** 2.2 * (1 - np.clip((x - .88) / .12, 0, 1)); largo = .5 + .5 * np.sin(d * 190 + a); return np.asarray(cor) * (1 - forca * (.72 * anel + .28 * largo))[:, None] * (1 + r.uniform(-.07, .07)) * (1 + np.array([0, -.03, -.08]) * anel[:, None])


def torno(P, n=18, k=44, cor=CLARA, s=0, asp=.42):
    """A part off the lathe: rows [y, radius across, radius before, radius behind, dx, dz] along the bone."""
    Q = np.zeros((len(P), 6))
    for i, p in enumerate(P): p = list(p); Q[i] = (p + [p[1], p[-1] if len(p) > 2 else p[1], 0, 0][len(p) - 2:])[:6]
    R = _entre(Q, n); a = np.arange(k) / k * 2 * math.pi; S, C = np.sin(a), np.cos(a); V = np.stack([R[:, 4:5] + R[:, 1:2] * S, np.repeat(R[:, :1], k, 1), R[:, 5:6] + np.where(C > 0, R[:, 2:3], R[:, 3:4]) * C], -1); v, f = grade(V)
    if V[0, 0, 1] > V[-1, 0, 1]: f = f[:, [0, 2, 1]]
    return _peca(v, f[:, [0, 2, 1]], cor, s, asp)


def _peca(v, f, cor, s, asp):
    n = normal(v, f); c = v.mean(0)
    if ((v - c) * n).sum() < 0: f = f[:, [0, 2, 1]]; n = -n
    return dict(v=v, f=f, n=n, c=veio(v, cor, s), k=np.full(len(v), asp))


def bola(r, p=(0, 0, 0), cor=ESCURA, s=0, n=12, k=30, asp=.30):
    t = np.linspace(.12, math.pi - .12, n); return torno([[p[1] + r * math.cos(x), r * math.sin(x), r * math.sin(x), r * math.sin(x), p[0], p[2]] for x in t], n, k, cor, s, asp)


def casco(P, eixo='z', n=16, k=22, e=2.6, cor=CLARA, s=0):
    """A hull along z (a foot) or down -y (a hand): rows [place, half width, low, high, aside]; e: how square its section is."""
    R = _entre(P, n); a = np.arange(k) / k * 2 * math.pi; q = lambda x: np.sign(x) * np.abs(x) ** (2 / e); S, C = q(np.sin(a)), q(np.cos(a)); A = R[:, 4:5] + R[:, 1:2] * S; B = (R[:, 2:3] + R[:, 3:4]) / 2 + (R[:, 3:4] - R[:, 2:3]) / 2 * C; L = np.repeat(R[:, :1], k, 1)
    V = np.stack([A, B, L], -1) if eixo == 'z' else np.stack([B, -L, A], -1); v, f = grade(V); return _peca(v, f, cor, s, .42)


def dedo(q, em, L, r, dobra, cor=CLARA, s=0):
    """One finger, three joints bent towards the palm (which looks to -x q): em, where its knuckle is; L, its length; dobra, the bend of each joint."""
    u = np.linspace(0, 1, 15); a = dobra[0] + dobra[1] * np.clip((u - .40) / .16, 0, 1) + dobra[2] * np.clip((u - .68) / .14, 0, 1); d = np.stack([-q * np.sin(a), -np.cos(a), 0 * a], 1); c = np.asarray(em) + np.concatenate([[[0, 0, 0]], np.cumsum((d[1:] + d[:-1]) / 2 * L / 14, 0)]); w = np.stack([np.cos(a), -q * np.sin(a), 0 * a], 1)
    g = r * (1.03 - .16 * u + .07 * np.exp(-((u - .47) / .05) ** 2) + .06 * np.exp(-((u - .74) / .045) ** 2)) * np.sqrt(np.clip(1 - np.clip((u - .84) / .163, 0, 1) ** 2, .02, 1)); g[0] *= .8; t = np.arange(14) / 14 * 2 * math.pi
    v, f = grade(c[:, None] + g[:, None, None] * (.96 * np.sin(t)[None, :, None] * w[:, None] + np.cos(t)[None, :, None] * np.array([0, 0, 1.]))); return _peca(v, f, cor, s, .42)


# the fingers, forefinger first: where each knuckle is on the palm (z, y), how long, how thick, how its three joints are bent at rest (degrees)
DEDOS = [(.0290, -.001, .92, .0092, (-6, 22, 11)), (.0098, .002, 1., .0095, (1, 29, 15)), (-.0092, .000, .94, .0090, (8, 35, 18)), (-.0268, -.007, .76, .0080, (13, 39, 20))]


def _rosca(R, r, n=8):  # a cord round a ring of points (k, 3)
    k = len(R); t = nrm(np.roll(R, -1, 0) - np.roll(R, 1, 0)); u = np.broadcast_to([0, 1., 0], t.shape); w = nrm(np.cross(t, u)); a = np.arange(n) / n * 2 * math.pi; return R[:, None] + r * (np.cos(a)[None, :, None] * w[:, None] + np.sin(a)[None, :, None] * np.cross(w, t)[:, None])


class Boneco:
    def __init__(b, quem):
        c = b.c = corpos()['corpos'][quem]; b.quem = quem; b.I = corpos()['I']; e = c['escala']; g = c['gordo']; cr = c['anos'] < 14; w = c['quadrilX'] / .088 * (1 + .06 * g); P = b.partes = {}; b.dd = {}; b.semente = sum(map(ord, quem)); s = b.semente
        A, F, Cx, Cn, M = c['braco'], c['antebraco'], c['coxa'], c['canela'], c['mao']; fino = .90 if c['anos'] > 65 else 1; a = (1.10 if c['lado'] else 1) * w * fino * (1 + .22 * g)
        for i, l in enumerate('ED'):
            q = -1 if i else 1; S = s + i * 40
            P['braco' + l] = [torno([[.018, .012], [.012, .034 * a], [-.03, .047 * a], [-A * .30, .046 * a], [-A * .62, .038 * a], [-A * .86, .031 * a], [-A + .012, .024 * a]], 16, 44, s=S + 1), bola(.034 * a, (0, -A, 0), s=S)]
            P['antebraco' + l] = [torno([[-.014, .021 * a], [-.03, .033 * a], [-F * .28, .039 * a, .041 * a], [-F * .62, .030 * a], [-F * .9, .0215 * a], [-F + .012, .018 * a]], 16, 44, s=S + 2), bola(.0225 * a, (0, -F, 0), s=S)]
            m = M / .185; P['mao' + l] = [casco([[.012, .017 * m, -.010 * m, .010 * m, 0], [.03 * m, .031 * m, -.014 * m, .014 * m, 0], [.062 * m, .040 * m, -.015 * m, .015 * m, .002], [M * .5, .040 * m, -.012 * m, .012 * m, .002], [M * .54, .030 * m, -.007 * m, .007 * m, 0]], 'y', 14, 30, 2.8, s=S + 3), casco([[.020 * m, .006 * m, -.009 * m - q * .003, .007 * m - q * .003, .022 * m], [.036 * m, .0125 * m, -.012 * m - q * .006, .011 * m - q * .006, .033 * m], [.052 * m, .0125 * m, -.012 * m - q * .010, .011 * m - q * .010, .040 * m], [.061 * m, .006 * m, -.006 * m - q * .011, .006 * m - q * .011, .044 * m]], 'y', 10, 14, 2.2, s=S + 4)]
            # (four fingers, none bent like the next: the forefinger the straightest, the little one the most closed; on a sack they lie along its round. They are bent anew
            # each frame — mao() —, with the grain they were born with)
            b.dd[l] = dict(q=q, m=m, M=M, S=S, seg=c['lado'] == q, cor=None); P['dedos' + l] = b.dedos(l, 0., 0.); b.dd[l]['cor'] = [p['c'] for p in P['dedos' + l]]; b.dd[l]['polegar'] = b.polegar(l, 0.)['c']
            h = c['rCoxa']; j = c['rJoelho']; P['coxa' + l] = [torno([[.02, h * .5], [-.02, h * .9], [-Cx * .25, h], [-Cx * .6, h * .5 + j * .45], [-Cx * .86, j * .93], [-Cx + .018, j * .66]], 18, 48, s=S + 6), bola(j * .93, (0, -Cx, 0), s=S)]
            n = w * (1 + .18 * g) * (.94 if c['anos'] > 65 else 1); P['canela' + l] = [torno([[-.018, .032 * n], [-.045, .045 * n, .043 * n, .047 * n], [-Cn * .28, .052 * n, .044 * n, .063 * n], [-Cn * .55, .042 * n, .037 * n, .049 * n], [-Cn * .82, .029 * n], [-Cn + .022, .027 * n]], 20, 44, s=S + 7), bola(.0315 * n, (0, -Cn, 0), s=S)]
            t, bo, ca, po, hb = c['tornozelo'], c['bola'], c['calcanhar'], c['ponta'], c['hBola']; L = c['pe'] / .256; rc = c['rCalc']
            P['pe' + l] = [casco([[-ca + .001, .010 * L, -t + rc * .62, -t + rc * 1.35, 0], [-ca + rc * .28, .023 * L, -t + rc * .20, -t + rc * 1.95, 0], [-ca + rc, .032 * L, -t, -t + .058 * L, 0], [0, .033 * L, -t, -.012 * L, 0], [bo * .4, .036 * L, -t, -t + .057 * L, q * .002], [bo * .8, .043 * L, -t, -t + .037 * L, q * .002], [bo - .002, .043 * L, -t + .001, -t + .029 * L, 0], [bo + .006 * L, .034 * L, -t + .006, -t + .022 * L, 0]], 'z', 24, 36, 3., s=S + 8)]
            P['ponta' + l] = [casco([[-.006 * L, .035 * L, -hb + .006, hb * .55, 0], [.002, .043 * L, -hb + .001, hb * .62, 0], [po * .45, .042 * L, -hb, hb * .42, -q * .003], [po * .85, .031 * L, -hb + .001, hb * .10, -q * .007], [po + hb * .55, .013 * L, -hb * .55, -hb * .12, -q * .009]], 'z', 14, 36, 2.8, s=S + 9)]
        H = c['cabeca']; hw = .335 if not cr else .385; P['pescoco1'] = [torno([[-.05 * e, .034 * w], [-.022, .040 * w * (1 + .10 * g)], [.004, .046 * w * (1 + .42 * g)], [c['pesco2Y'], .044 * w * (1 + .45 * g)]], 8, 44, s=s + 81)]
        P['pescoco2'] = [bola(.043 * w * (1 + .45 * g), s=s), torno([[0, .042 * w * (1 + .45 * g)], [c['cabecaY'] + .02, .043 * w * (1 + .5 * g)]], 6, 44, s=s + 82)]
        y0 = -.145 * H; k = H; ma = 1 + .15 * g; P['cabeca'] = [torno([[y0 - .0 * k, .05 * k, .10 * k, .02 * k, 0, .14 * k], [y0 + (.035 + .03 * cr) * k, (.16 + .02 * cr) * k * ma, (.20 - .03 * cr) * k, (.10 + .05 * cr) * k, 0, (.12 - .03 * cr) * k], [y0 + (.16 + .02 * cr) * k, (.245 + .03 * cr) * k * ma, (.315 - .01 * cr) * k, (.225 + .04 * cr) * k, 0, (.07 - .015 * cr) * k], [y0 + .36 * k, hw * .93 * k * ma, .385 * k, .335 * k, 0, .035 * k], [y0 + .58 * k, hw * 1.02 * k, .395 * k, .42 * k, 0, .02 * k], [y0 + .78 * k, hw * .92 * k, .345 * k, .39 * k, 0, .01 * k], [y0 + .92 * k, hw * .60 * k, .215 * k, .26 * k, 0, 0], [y0 + 1.0 * k, .05 * k, .04 * k, .05 * k, 0, 0]], 44, 72, s=s + 83)]; b.plano(P['cabeca'][0], y0, k)
        b.ombro = .046 * a; [P['braco' + l].append(bola(b.ombro, s=s + i, n=14, k=36)) for i, l in enumerate('ED')]
        if c['lado']: P['carga'] = [b.saco()]

    def plano(b, m, y0, k):
        """No face, but a front: the block is planed flatter before, with a soft edge down each side, so that one sees which way it looks."""
        v = m['v']; g = .012 * k; h = (v[:, 1] - y0) / k; A = v[:44 * 72].reshape(44, 72, 3); y = A[:, 0, 1]; zm = A[..., 2].max(1); o = np.argsort(y); M = np.interp(v[:, 1], y[o], zm[o]); c = .02 * k
        lim = c + (M - c) * (1 - .15 * np.clip(h / .25, 0, 1) * np.clip((1 - h) / .25, 0, 1)) - .13 * np.abs(v[:, 0]) + (.004 + .06 * np.clip(1 - h / .16, 0, 1)) * k; z = v[:, 2]; v[:, 2] = np.where(z > c, -g * np.logaddexp(-z / g, -lim / g), z); n = normal(v, m['f']); m['n'] = n if (n * m['n']).sum() > 0 else -n

    def agarra(b, l, s, mole):
        """The hand on the sack s (seen from the hand): each finger lies down on it, knuckle by knuckle, until its tip has gone in; and the cloth gives way under the four tips and heaps between them."""
        d = b.dd[l]; q, m = d['q'], d['m']; V, Nn = s['v'], s['n']; o = []; pontas = []; per = np.linalg.norm(V - [0, -.12 * m, 0], axis=1) < .16 * m; Vp, Np = V[per], Nn[per]
        def fora(x): e = x - Vp; w = np.exp(-((e ** 2).sum(1) / .014 ** 2 - ((e ** 2).sum(1) / .014 ** 2).min())); return (w * (e * Np).sum(1)).sum() / w.sum() # (how far above the cloth)
        aperto = .004 * max(0., mole['aperta'])
        for i, (z, y, n, x, a) in enumerate(DEDOS):
            f = (1.5 - i) * .050; C, S = math.cos(f), math.sin(f); L = d['M'] * .475 * n; r = x * m; em = np.array([0, -(.004 - y) * m, z * m]); ang = [0., .1, .1]
            def ate(u, A): # the finger's middle line at u
                t = np.linspace(0, u, 24); k = A[0] + A[1] * np.clip((t - .40) / .16, 0, 1) + A[2] * np.clip((t - .68) / .14, 0, 1); c = np.trapezoid(np.stack([-q * np.sin(k), -np.cos(k), 0 * k], 1), t, axis=0) * L; return np.array([c[0], c[1] * C + c[2] * S, -c[1] * S + c[2] * C]) + em
            for j, u, lo, hi, alto in ((0, .47, -.6, .9, 1.9 * r), (1, .74, .05, 1.1, .95 * r), (2, .97, .05, 1.2, -.006 - aperto)):
                for _ in range(9): ang[j] = (lo + hi) / 2; lo, hi = (ang[j], hi) if fora(ate(u, ang)) > alto else (lo, ang[j])
            o.append(b.dedo(d, i, ang, f)); pontas.append(ate(.93, ang))
        v = V.copy(); e = v[:, None] - np.array(pontas)[None]; D = (e ** 2).sum(-1); v -= Nn * ((.011 + aperto) * np.exp(-D / .013 ** 2)).max(1)[:, None]
        pp = np.array(pontas); vale = (pp[1:] + pp[:-1]) / 2; eixo = nrm(pp - np.array([0, -.03 * m, 0])); eixo = (eixo[1:] + eixo[:-1]) / 2
        for k in range(3): w = v - vale[k]; ao = w @ eixo[k]; lado = np.linalg.norm(w - ao[:, None] * eixo[k], axis=1); v += Nn * ((.0075 + aperto) * np.exp(-(lado / .0065) ** 2) * np.exp(-((ao - .012) / .034) ** 2))[:, None] # (three folds run on from between them)
        n = normal(v, s['f']); n = -n if (n * Nn).sum() < 0 else n; return o, dict(s, v=v, n=n)

    def dedo(b, d, i, a, f):
        z, y, n, x, _ = DEDOS[i]; q, m = d['q'], d['m']; p = dedo(q, (0, 0, 0), d['M'] * .475 * n, x * m, a, s=d['S'] + 50 + i); C, S = math.cos(f), math.sin(f)
        g = lambda v: np.stack([v[:, 0], v[:, 1] * C + v[:, 2] * S, -v[:, 1] * S + v[:, 2] * C], 1); p['v'] = g(p['v']) + [0, -(.004 - y) * m, z * m]; p['n'] = g(p['n'])
        if d['cor']: p['c'] = d['cor'][i]
        return p

    def dedos(b, l, c0, c1):
        """The four fingers closed by c0 (the forefinger) to c1 (the little one), rad: the knuckle, the middle joint and the last each its share."""
        d = b.dd[l]; o = []
        for i in range(4):
            k = c0 + (c1 - c0) * i / 3; o.append(b.dedo(d, i, np.radians(DEDOS[i][4]) + k * np.array([.75, 1.1, .55]), (1.5 - i) * np.clip(.032 - .20 * k, .006, .12))) # (an open hand is a wider one)
        return o

    def polegar(b, l, k):
        """The thumb, off the palm by a finger's breadth, coming nearer to it as the hand closes."""
        d = b.dd[l]; q, m = d['q'], d['m']; p = dedo(q, (0, 0, 0), .062 * m, .0108 * m, (math.radians(4) + .5 * k, math.radians(10) + .4 * k, math.radians(14) + .5 * k), s=d['S'] + 60); f = .20 - .5 * k; C, S = math.cos(f), math.sin(f)
        g = lambda v: np.stack([v[:, 0], v[:, 1] * C + v[:, 2] * S, -v[:, 1] * S + v[:, 2] * C], 1); p['v'] = g(p['v']) + [-q * .010 * m, -.050 * m, .040 * m]; p['n'] = g(p['n'])
        if 'polegar' in d: p['c'] = d['polegar']
        return p

    def saco(b):
        """Thirty kilos of grain, long, its two ends hanging, the mouth tied behind."""
        m = 116; z = np.linspace(-1, 1, m); k = 170; a = np.arange(k) / k * 2 * math.pi; r = np.clip(1 - np.abs(z) ** 5.5, 0, 1) ** .55; g = np.where(z < -.88, .20 + .22 * np.clip((-.90 - z) / .10, 0, 1), 0); r = np.where(z < -.70, np.maximum(r * (1 - np.clip((-.72 - z) / .17, 0, 1) ** 1.5), g), r); r[0] = .05; q = np.random.RandomState(5); S, C = np.sin(a), np.cos(a); V = np.zeros((m, k, 3))
        for i in range(m):
            f = 1 + .020 * np.sin(5 * a + z[i] * 4) + .02 * np.sin(3 * a - z[i] * 6) + .035 * abs(z[i]) ** 4 * np.sin(13 * a + 2 * z[i]) + .006 * np.sin(z[i] * 17 + 2 * np.sin(2 * a)); V[i, :, 0] = .145 * r[i] * f * np.sign(S) * np.abs(S) ** .85; h = .128 * r[i] * f * C; V[i, :, 1] = np.where(h < 0, h * .80, h) - .105 * abs(z[i]) ** 1.7 + .012; V[i, :, 2] = z[i] * .40
        v, f = grade(V); p = _peca(v, f, SACO, 3, .95); t = q.uniform(-1, 1, len(v)); u = np.sin(v[:, 2] * 9 + 1) * np.sin(3 * np.arctan2(v[:, 0], v[:, 1])); p['c'] = np.asarray(SACO) * (1 + .10 * t + .07 * u)[:, None]; return p

    def poe(b, P, S, em=(0, 0)):
        """The figure of one frame: P (parts, 7), S (rings, sectors, 3) from the walk; em: where on the floor (x, z are added)."""
        o = []; t = np.array([em[0], 0, em[1]])
        S, mole = S; c_ = next((l for l, d in b.dd.items() if d['seg']), None)
        if c_: p, q = P[b.I['carga'], :3] + t, P[b.I['carga'], 3:]; m = b.pesa(b.partes['carga'][0], mole); saco = dict(m, v=gira(q, m['v']) + p, n=gira(q, m['n']))
        for n, L in b.partes.items():
            p, q = P[b.I[n], :3] + t, P[b.I[n], 3:]
            if n == 'carga': continue
            if n[:-1] == 'dedos': L = b.dedos(n[-1], mole[n + '0'], mole[n + '1'])
            if n[:-1] == 'mao': L = L + [b.polegar(n[-1], .25 if b.dd[n[-1]]['seg'] else mole['dedos' + n[-1] + '0'])]
            if c_ and n == 'dedos' + c_: g = lambda v: gira(q * [-1, -1, -1, 1], v); L, s = b.agarra(c_, dict(saco, v=g(saco['v'] - p), n=g(saco['n'])), mole); saco.update(v=gira(q, s['v']) + p, n=gira(q, s['n']))
            for m in L: o.append(dict(v=gira(q, m['v']) + p, f=m['f'], n=gira(q, m['n']), c=m['c'], k=m['k']))
        if c_: o.append(dict(v=saco['v'], f=saco['f'], n=saco['n'], c=saco['c'], k=saco['k']))
        return o + b.tunica(P, S + t, t, mole)

    def pesa(b, m, mole):
        """The sack as its weight has it now: flattened on the shoulder, its ends hung lower, the palm pressed into its side."""
        v = m['v'].copy(); x, y, z = m['v'].T; s = b.c['lado']; am = mole['sacoAmassa'] + .004; k = np.exp(-(z / .20) ** 2); v[:, 1] -= am * k * np.clip((y + .10) / .22, 0, 1.2); v[:, 0] *= 1 + 2.6 * am * k * np.exp(-((y + .03) / .08) ** 2)
        f = np.clip((np.abs(z) - .10) / .30, 0, 1) ** 1.5; v[:, 1] -= f * np.where(z > 0, mole['sacoFrente'], mole['sacoTras']) * 1.0; v[:, 2] *= 1 - .10 * f * np.where(z > 0, mole['sacoFrente'], mole['sacoTras']) / .026
        a = mole['sacoNo'] * np.clip((-.315 - z) / .03, 0, 1); C, S = np.cos(a), np.sin(a); y1, z1 = v[:, 1] + .075, v[:, 2] + .325; v[:, 1], v[:, 2] = y1 * C + z1 * S - .075, z1 * C - y1 * S - .325 # (the knot swings after all)
        d = np.sqrt(((y - .045) / .062) ** 2 + ((z - .165) / .052) ** 2); fundo = .017 + .006 * mole['aperta']; lado = np.clip(x * s / .06, 0, 1); v[:, 0] -= s * lado * fundo * (np.exp(-d ** 2.6) - .30 * np.exp(-((d - 1.45) / .35) ** 2)); v[:, 1] -= lado * fundo * .35 * np.exp(-d ** 2.6)
        n = normal(v, m['f']); n = -n if (n * m['n']).sum() < 0 else n; return dict(m, v=v, n=n)

    def tunica(b, P, S, t, mole):
        """Skirt, cord and bodice, of one piece of linen: the skirt as the walk hung it, finer and with its folds; the bodice drawn over the ribs, the belly and the shoulders."""
        c, I = b.c, b.I; nA, nS = S.shape[:2]; K, R = 126, 20; a = np.arange(K) / K * 2 * math.pi
        # (finer: round by its harmonics, down by a smooth curve)
        X = np.fft.rfft(S, axis=1); G = np.zeros((nA, K // 2 + 1, 3), complex); m = min(X.shape[1], 12); G[:, :m] = X[:, :m] * (1 - (np.arange(m) / (m + 3)) ** 3)[None, :, None]; U = np.fft.irfft(G, K, axis=1) * K / nS
        U = _entre(U.reshape(nA, -1), R).reshape(R, K, 3); h = np.linspace(0, 1, R)[:, None]; meio = U.mean(1, keepdims=True); d = np.cross(np.roll(U, -1, 1) - np.roll(U, 1, 1), np.gradient(U, axis=0)); d = nrm(d); d = nrm(d + np.roll(d, 3, 1) + np.roll(d, -3, 1)); d *= np.sign((d * (U - meio)).sum()); # (a fold stands out from the cloth, whichever way the cloth lies)
        f = b.semente * .37
        fr = np.clip(np.cos(a), 0, 1) ** 1.3; U[..., 1] -= .060 * c['gordo'] * fr * (1 - h) ** 1.5
        U += (np.array([mole['barrigaX'], mole['barrigaY'], 0]) * [.7, .9, 0]) * (fr[None] * (1 - h) ** 1.2)[..., None] # (the belly under the cord takes the front of it down)
        # (the folds: gathered at the cord, wide at the hem; where a thigh stretches the cloth they open)
        raio = np.hypot(*(U - meio)[..., [0, 2]].transpose(2, 0, 1)); est = np.clip((raio - np.roll(raio, 8, 1) + raio - np.roll(raio, -8, 1)) / .05, 0, 1); dob = (np.sin(17 * a + f + 1.1 * np.sin(3 * a + f)) + .55 * np.sin(29 * a + 2 * f + .8 * np.sin(2 * a)))[None]; U = U + d * ((.0032 + .0085 * h ** .8) * (.4 + .6 * c['escala']) * (1 - .75 * est) * (dob + .9))[..., None]
        U[..., 1] += .004 * np.sin(3 * a + f) * h
        for l in 'ED': # (a thigh is under the cloth: whatever the smoothing took away is given back)
            p0, p1 = P[I['coxa' + l], :3] + t, P[I['canela' + l], :3] + t; ax = p1 - p0; ax = ax / (ax @ ax); w = U - p0; k = np.clip(w @ ax, 0, 1.05); r = c['rCoxa'] + (c['rJoelho'] - c['rCoxa']) * np.clip((k - .28) / .68, 0, 1) + .013; e = (U - (p0 + k[..., None] * (p1 - p0))) * [1, .15, 1]; m = np.linalg.norm(e, axis=-1); D = np.where(m < r, (r - m) / np.maximum(m, 1e-6), 0)[..., None] * e
            for _ in range(3): D = np.maximum(np.abs(D), np.abs(np.roll(D, 1, 1) + np.roll(D, -1, 1)) * .49) * np.sign(D + np.roll(D, 1, 1) + np.roll(D, -1, 1)) # (and its neighbours go some of the way with it: linen has no corners)
            U += D
            # (the thigh that goes forward pushes a long ridge before it, from the hip to the knee, and the cloth falls in beside it)
            s = np.clip((p1 - p0)[2] / np.linalg.norm(p1 - p0) / .40, 0, 1); lx = U[..., 0] - (p0 + k[..., None] * (p1 - p0))[..., 0]; dentro = -1 if l == 'E' else 1; U[..., 2] += s ** 1.5 * (.010 + .016 * c['gordo']) * c['escala'] * np.sin(np.clip(h * 1.15, 0, 1) * math.pi * .62) * (np.cos(a) > .1) * (np.exp(-(lx / .042) ** 2) - .8 * np.exp(-((lx - dentro * .082) / .028) ** 2))
        # (the hem has no steps: what is one pleat's own in its height is shared with those beside it)
        y = U[..., 1]; q = y.copy()
        for _ in range(16): q = (np.roll(q, 1, 1) + 2 * q + np.roll(q, -1, 1)) / 4
        U[..., 1] = y + (q - y) * np.clip(h, 0, 1) * .9
        # the bodice: rings up the spine, from the cord to the root of the neck
        J = lambda n: (P[I[n], :3] + t, P[I[n], 3:]); g = c['gordo']; w = c['quadrilX'] / .088; ox = c['ombroX']; tr = c['ombroY']; velha = c['anos'] > 65
        fil = [('lombar', c['lombarY'] * .30, c['cintoX'] * 1.03 + .008, c['cintoF'] + .012, c['cintoZ'] + .010), ('dorso', 0, (.142 + .074 * g) * w, (.108 + .158 * g) * w, (.100 + .035 * g) * w), ('dorso', c['peitoY'] * .55, (.150 + .062 * g) * w, (.118 + .076 * g) * w, (.106 + .03 * g) * w), ('peito', 0, (.158 + .048 * g) * w, (.124 + .040 * g) * w, (.112 + .03 * g) * w), ('peito', tr * .42, (.163 + .036 * g) * w, (.122 + .010 * g) * w, (.115 + .025 * g) * w), ('peito', tr * .78, ox + .002 + .010 * g, .100 * w * (1 + .1 * g), .100 * w * (1 + .2 * g)), ('peito', tr * 1.10, ox * .96, .074 * w * (1 + .50 * g), .077 * w * (1 + .2 * g)), ('peito', tr * 1.27, ox * .70, .059 * w * (1 + .72 * g), .062 * w * (1 + .2 * g)), ('peito', tr * 1.40, ox * .44 + .004 + .012 * g, .052 * w * (1 + .68 * g), .055 * w * (1 + .45 * g)), ('peito', tr * 1.44, ox * .37 + .012 * g, .049 * w * (1 + .70 * g), .051 * w * (1 + .45 * g))]
        Sn, Cs = np.sin(a), np.cos(a); L = []
        # (the turn climbs the cloth evenly, not a joint at a time, or its folds would go up in waves)
        def entre(n0, n1, k): x, z = J(n0)[1], J(n1)[1]; z = x + (z if x @ z > 0 else -z) * k - x * k; return z / np.linalg.norm(z)
        vira = {0: ('lombar', 'dorso', .15), 1: ('lombar', 'dorso', .62), 2: ('dorso', 'peito', .32), 3: ('dorso', 'peito', .62), 4: ('dorso', 'peito', .88)}
        for i, (n, y, rx, rf, rt) in enumerate(fil): p, q = J(n); m = p + gira(q, np.array([0., y, 0.])); q = entre(*vira[i]) if i in vira else q; L.append(m + gira(q, np.stack([rx * np.sign(Sn) * np.abs(Sn) ** .92, np.zeros(K), np.where(Cs > 0, rf, rt) * Cs], 1)))
        # (each shoulder takes its side of the cloth with it: the collar bones move under it)
        L = np.array(L)
        for i, l in enumerate('ED'):
            p, q = J('clavicula' + l); s = -1 if i else 1; alvo = P[I['braco' + l], :3] + t; p0, q0 = J('peito'); rep = p0 + gira(q0, np.array([s * ox, tr, 0.])); dd = alvo - rep; k = np.clip(s * Sn, 0, 1) ** 1.5
            for r, f_ in ((4, .35), (5, .8), (6, 1.), (7, .75), (8, .3)): L[r] += dd * (k * f_)[:, None]
        # (the belly carries the front of it wherever it has swung to: down after the hips, aside after them)
        L[0] = U[0]
        if g > .3:
            p, q = J('barriga'); p1, q1 = J('lombar'); solta = p - (p1 + gira(q1, np.array([0, c['dorsoY'] * .25, c['barrigaZ']]))); L[1:4] += solta * (np.array([.9, 1., .55])[:, None] * fr)[..., None]
        T = _entre(L.reshape(len(L), -1), 40).reshape(40, K, 3)
        if g > .3 or velha: # (neither fat nor a round back has a shelf: the front is one long curve)
            for _ in range(24 if g > .3 else 40): T[1:28] = T[1:28] + (fr * .5)[None, :, None] * ((T[:27] + T[2:29]) / 2 - T[1:28])
        for _ in range(14): T[3:32] += ((T[2:31] + T[4:33]) / 2 - T[3:32]) * .5 # (no ring of the ribs shows through the linen)
        Tm = T.mean(1, keepdims=True); td = T - Tm; td = nrm(td); hh = np.linspace(0, 1, 40)[:, None]
        # (wrung: folds run from the shoulder that goes forward to the other hip, and change sides at each step; the cloth heaps over the cord as the body drops)
        tw = mole['torcao'] / .17; sg = 1 if tw > 0 else -1; diag = .0040 * c['escala'] * min(1.1, abs(tw)) ** 1.2 * np.clip(hh / .10, 0, 1) * np.clip((.80 - hh) / .25, 0, 1) * (2 * np.clip(.5 + .5 * np.sin(3 * a[None] * sg + 2.6 * hh + .5 * np.sin(2 * a[None] + f)), 0, 1) ** 1.8 - .85)
        T[..., 1] -= mole['bolsa'] * .5 * np.exp(-((hh - .10) / .07) ** 2); T = T + td * ((.0030 * (1 - hh) ** 2 * (dob + .6)) * np.clip(hh / .02, 0, 1) + diag + (.009 * c['escala'] + mole['bolsa']) * np.exp(-((hh - .085) / .05) ** 2))[..., None]
        o = []
        for V, fim in ((U, False), (T, True)):
            v, F = grade(V, (False, fim)); n = normal(v, F); r = v - np.repeat(V.mean(1), K, 0) if not fim else v[:len(V) * K] - np.repeat(V.mean(1), K, 0)
            if (r * n[:len(r)]).sum() < 0: F = F[:, [0, 2, 1]]; n = -n
            cor = np.broadcast_to(np.asarray(LINHO), v.shape).copy()
            if not fim: cor[(R - 2) * K:] *= np.array([.62, .50, .42])
            o.append(dict(v=v, f=F, n=n, c=cor, k=np.full(len(v), .95)))
        cd = U[0]; cd = cd + nrm((cd - cd.mean(0)) * [1, 0, 1]) * .006; v, F = _toro(_rosca(cd, .0085)); n = normal(v, F); q = v - np.repeat(cd, 8, 0)
        if (q * n).sum() < 0: F = F[:, [0, 2, 1]]; n = -n
        o.append(dict(v=v, f=F, n=n, c=COURO, k=.6)); return o


def _toro(V):
    m, k = V.shape[:2]; i = np.arange(m * k).reshape(m, k); a, b = np.roll(i, -1, 0), np.roll(i, -1, 1); c = np.roll(a, -1, 1); F = np.stack([i, a, c, b], -1).reshape(-1, 4); return V.reshape(-1, 3), np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
