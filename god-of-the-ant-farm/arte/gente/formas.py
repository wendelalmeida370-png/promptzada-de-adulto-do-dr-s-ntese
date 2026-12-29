# formas: the face that moves. Every movement is a form of the same mesh (malha.py), and the sculpture itself makes it (cabeca.py): the numbers of the
# person change — the lid comes down, the corner of the mouth goes up and back —, the solid is asked again, the points go where the skin goes, and what
# they walked is the form. The lids are the exception that the eye asks for: their edge goes in an arc round the globe, never through it.
#   python arte/gente/formas.py PASTA [pai] [filha] [so=rosto|so=maos]     so=rosto: the lids stay as the pack has them, and only the flesh is made again (a minute and a half a person); so=maos: only the hands (seconds)
# It reads what malha.py and bracos.py left in PASTA (assado-<quem>.npz, gaiola.npz, pele-<quem>.js; bracos-<quem>.js, linhas-braco-<quem>.json), writes the forms again inside PASTA/pele-<quem>.js and, apart, in two small packs that go
# over any table with the same skin and the same arms: formas-<quem>.js ('formas:<quem>') and gestos-<quem>.js ('gestos:<quem>'). Each says in 'de' on what points it was made, and prova/vida.js does not lay it on others:
# run it after malha.py and after bracos.py, every time.
# What it leaves in 'formas' (who drives them: prova/vida.js; a form is the way each point goes at its full measure):
#   pisca [3]     the two lids shut by a third, two thirds, whole — the upper one ten millimetres down its arc, its fold unrolling; the lower one up a millimetre and toward the nose
#   aberta        the lids where they are, off the cornea by the hair that the eye asks for
#   olha_cima     the upper lid opened by a quarter of its way more (the eye looks up)
#   desce         the lower lid going down with the eye (at 25 degrees down)
#   olha_baixo    the two together at 25 degrees down (for whoever has no driver)
#   paz           the face at rest: the line of the mouth waves and its corners lie level in a small soft dimple (the sculptor's had a smile cut in them); always there
#   labios        the lips touching from corner to corner (at rest, always; only speech and effort part them: `c.vida.fala`)
#   sorriso_e, sorriso_d   each half of the mouth's smile: the corner up, back and a little out, the fold from the nose, the cheek over it;  sorriso: the two, unequal
#   olhos         the smile in the eyes, that comes before the mouth's: the lower lid up, the cheek up and full, the skin at the outer corner drawn in
#   testa         the brow raised by two millimetres;  dentro: its inner ends alone, and the skin between them eased (kindness)
#   narinas       the wings of the nose opened by the breath
#   engole        the larynx half a finger higher (a swallow)
#   corda_e, corda_d       the cord of the neck that stands out when the head turns (corda_d, the right one: when it turns to the left)
#   respira       the breath taken in
# A smile is sculptured at the measure in which it is used — four tenths, a tenderness — and written at its whole: so the forms of the smile say what is right at 0.4, and past six tenths vida.js holds them.
# The hands' (gestos-<quem>.js):
#   polegar       (hers) the thumb a centimetre along his forearm, round it, never through it: below 0 it draws back
#   dedos         (his) the fingers that hold the mug, six degrees round it with it
# and in 'palpebra' how much the upper lid is down at each angle of the gaze, so that it always covers the top of the iris a little.
import base64, copy, json, math, os, re, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import malha as ml, cabeca as cb
from cabeca import nrm
sst, QUEM = ml.sst, ml.QUEM
SOBE = -.25        # the closure of the lid that looks up
COBRE = 1.7        # how much of the iris a lid at rest covers, in millimetres
DESCE = 2.3        # the lower lid with the eye 25 degrees down


class Rosto:
    """A person as malha.py left it: the points of the cage, the field, the eyes."""
    def __init__(s, pasta, quem):
        s.quem = quem; z = np.load(os.path.join(pasta, 'assado-%s.npz' % quem)); s.dono = np.load(os.path.join(pasta, 'gaiola.npz'))['dono']; s.G = ml.Gaiola(); s.X = np.zeros((s.G.n, 3)); s.X[s.dono] = z['v']; s.T = s.dono[z['f']]
        s.H = cb.pessoa(QUEM[quem]); s.C = ml.Campo(s.H); s.L = ml.Linhas(s.C); s.N = ml.normais(s.X, s.T); s.ol = ml.olhos(s.C, s.L); s.eixos = {}
        s.linha = {sg: (s.L.olho(sg), {k: np.array(getattr(s.L, k)) for k in ('ex', 't', 'baixo')}, s.L.vinco(sg)) for sg in (1, -1)}
        s.quadro = {sg: s._olho(sg) for sg in (1, -1)}; s.sobe = float(np.clip(-s.C.T('palpebra_b', 1.)[0] - 4.25, 1., 2.7))  # (a lower lid that hangs low rises more, or the closed line is a bow)

    # the eye's own frame: x out, y up off the line of its corners, z ahead of the globe's middle; millimetres of the world
    def _olho(s, sg):
        o = s.ol[sg]; c = o['c']; f = o['eixo']; P = s.C.P; a = s.C.mundo(s.L.por(np.array([[-8., 0], [8., 0]]), np.zeros(2))) if s.L.olho(sg) else 0; x = nrm(a[1] - a[0]); x = nrm(x - f * (x @ f)); y = np.cross(f, x) * sg; return c, np.stack([x, y, f]), o['r']
    def ao_olho(s, sg, p): c, M, _ = s.quadro[sg]; return (p - c) @ M.T
    def do_olho(s, sg, e): c, M, _ = s.quadro[sg]; return e @ M + c


def cornea(o, d, ang=0.):
    """How far from the middle of the globe the eye's own surface is, along the ways d (the eye's frame); ang: the eye looking up by so much (radians)."""
    r, ir, cr = o['r'], o['iris_r'], o['cornea_r']; h = math.sqrt(r * r - ir * ir); k = h - math.sqrt(cr * cr - ir * ir); c = d[..., 1] * math.sin(ang) + d[..., 2] * math.cos(ang)
    return np.where(c > h / r, np.maximum(r, c * k + np.sqrt(np.maximum((c * k) ** 2 - k * k + cr * cr, 0))), r)


# ------------------------------------------------------------------ the lids ------------------------------------------------------------------
def fechado(R, u):
    """The person's numbers with the upper lid shut by u: its edge on the way to the lower one, the crease down with it, the fold that hung over it unrolled."""
    H = copy.deepcopy(R.H); C = R.C; x = np.linspace(-22, 28, 101); m = max(u, 0.); T = lambda n: C.T(n, x)
    yu, yl = T('palpebra_c'), T('palpebra_b'); novo = dict(palpebra_c=yu + u * (yl + .4 - yu) - 1.6 * sst(.75, 1, u), palpebra_b=yl + .9 * m * sst(17, 11, np.abs(x)), prega_y=T('prega_y') - 2.0 * u * sst(20, 8, np.abs(x - 1)), prega_v=T('prega_v') * (1 - .55 * m), prega_c=T('prega_c') * (1 - .45 * m))
    for n, y in novo.items(): H['T'][n] = {float(a): float(b) for a, b in zip(x, y)}; H['G'][n] = []
    H['P']['olho_desigual'] *= 1 - m; return ml.Campo(H)


def palpebras(R, u, baixo=None, ang=None, lados=(1, -1)):
    """The two lids with the upper one shut by u (0 as sculptured, 1 shut, below 0 wider open): where every point of the cage goes. baixo: how much the lower one rises (1: a millimetre, and one toward the
    nose), by itself as much as the upper one falls."""
    G, X, C = R.G, R.X, R.C; Y = X.copy(); baixo = max(u, 0.) if baixo is None else baixo; Cu = fechado(R, u) if u else C; ang = 0. if ang is None else ang; A_ = G.viz(); W_ = ml.diags(1 / np.asarray(A_.sum(1)).ravel()) @ A_
    for sg in lados:
        (q, fora), li, cv = R.linha[sg]; ex, t, b = li['ex'], li['t'], li['baixo']; A = G.aneis['olho', sg]; o = R.ol[sg]; e = R.ao_olho(sg, X[A.ravel()]).reshape(13, 48, 3); n = e.copy(); d0 = np.linalg.norm(e, axis=2); mx = np.sin(np.pi * np.clip(t, 0, 1)) ** .75; r = o['r']
        # the lower lid: rigid at its edge, softer down to the bag; it goes round the ball, and what it leaves of its height it takes toward the nose
        w = np.array([0, .03, .08, .18, .34, .58, .84, 1, 1, 1, 1, 1, 1])[:, None] * mx * baixo * b; n[..., 1] += R.sobe * w; n[..., 0] -= 1. * w; l = np.linalg.norm(n, axis=2); dd = n / l[..., None]; folga = np.array([-9, -9, -9, -9, -9, -9, 1.3, .95, .62, .30, -.04, -9, -9])[:, None]; l1 = np.maximum(d0, np.minimum(cornea(o, dd, ang) + folga, d0 + 1.5) * (t > .02)); n = np.where(w[..., None] != 0, dd * (d0 + (l1 - d0) * np.minimum(w, 1))[..., None], n)
        # the edge of the upper one: at each place across, round the ball, from where it is to the edge of the lower one
        o_ = np.argsort(n[8][b][:, 0]); ox = n[8][b][o_, 0]; cima = ~b; th = np.arctan2(n[..., 1], n[..., 2]); rho = np.hypot(n[..., 1], n[..., 2])
        for i in range(8, 13):
            j = min(i, 10); alvo = np.interp(n[i, :, 0], ox, th[j][b][o_]); ra = np.interp(n[i, :, 0], ox, rho[j][b][o_]); a = th[i] + u * (alvo - th[i]) if i < 11 else th[i] + u * (np.interp(n[10, :, 0], ox, th[10][b][o_]) - th[10]); k = max(u, 0.) ** 2 if i < 11 else 0.; rr = rho[i] * (1 - k) + ra * k; p = np.stack([n[i, :, 0], rr * np.sin(a), rr * np.cos(a)], 1); l = np.linalg.norm(p, axis=1); chao = cornea(o, p / l[:, None], ang) + {8: .62, 9: .30, 10: -.04}.get(i, -9.); p = p * (np.maximum(l, np.where(t > .02, np.minimum(chao, l + 2.5), l)) / l)[:, None]; n[i] = np.where(cima[:, None], p, n[i])
        # (a lid lies on the globe: where the sculpture left its edge standing off it by a hair, it is pressed down, and what is behind it with it; at the corners it leaves it, as it must)
        l = np.linalg.norm(n[10], axis=1); ex = l - cornea(o, n[10] / l[:, None], ang); k = np.clip(ex, 0, None) * sst(1.7, .7, ex) * (t > .02) * (t < .98)
        for i, q_ in ((8, .25), (9, .6), (10, 1), (11, 1), (12, 1)): li_ = np.linalg.norm(n[i], axis=1); n[i] *= ((li_ - q_ * k) / li_)[:, None]
        # (the strip behind it, that at the corners comes in and shows, goes in behind the lid as the lid passes over it)
        q10 = n[10]; a10 = np.arctan2(q10[:, 1], q10[:, 2]); r10 = np.hypot(q10[:, 1], q10[:, 2]); k = sst(0, .5, u) * sst(.5, 1.5, np.linalg.norm(n[10] - n[12], axis=1) * (n[12, :, 1] < q10[:, 1]))
        for i, mm in ((11, 1.9), (12, 4.6)): p = np.stack([q10[:, 0], (r10 - .25) * np.sin(a10 + mm / r), (r10 - .25) * np.cos(a10 + mm / r)], 1); m = cima & (t > .02) & (t < .98); n[i, m] = (n[i] + (p - n[i]) * k[:, None])[m]
        # its skin: the rings between the fold and the edge share the way (the edge rigid, the fold hardly moving), and the sculpture with the lid down says how far out each one is
        s8 = n[8] - e[8]; dy = {3: .10, 4: .22}; y8 = n[8, :, 1]; h0 = np.maximum(e[3:9, :, 1] - e[8, :, 1], 0); H0 = np.maximum(h0[0], 1e-3); f = h0 / H0; topo = s8[:, 1] * .10; vai = lambda f: .35 * f + .65 * sst(0, 1, f)
        for i in range(3, 8):
            g = vai(f[i - 3]); alt = s8[:, 1] * (1 - g) + topo * g; xy0 = e[i, :, :2]; xy1 = xy0 + np.stack([0 * alt, alt], 1); m = cima & (t > .02) & (t < .98); ids = A[i][m]
            def casca(Cx, xy, z0): Cx.poe(); a = R.do_olho(sg, np.c_[xy, np.full(len(xy), 42.)]); t_ = Cx.raio(a, np.tile(-R.quadro[sg][1][2], (len(xy), 1)), 60, .12); return np.where(t_ > 0, 42. - t_, z0)
            z0 = casca(C, xy0[m], e[i, m, 2]); z1 = casca(Cu, xy1[m], e[i, m, 2]); z = e[i, m, 2] + (z1 - z0); p = np.c_[xy1[m], z]; l = np.linalg.norm(p, axis=1); dd = p / l[:, None]; ce = cornea(o, dd, ang); grosso = {7: .95, 6: 1.35, 5: 1.6, 4: 1.7, 3: 1.7}[i]
            bojo = .55 * max(u, 0.) * np.exp(-((dd[:, 0] ** 2 + (dd[:, 1] - math.sin(ang)) ** 2) * r * r) / (2 * 4.6 ** 2)); p *= (np.maximum(l + bojo, np.minimum(ce + grosso, l + 2.5)) / l)[:, None]; k = (np.sin(np.pi * t[m]) ** .3)[:, None]; n[i, m] = e[i, m] + (p - e[i, m]) * k
        Y[A[3:].ravel()] = X[A[3:].ravel()] + ((n - e)[3:].reshape(-1, 3)) @ R.quadro[sg][1]; feito = np.zeros(G.n, bool); feito[A[3:].ravel()] = True
        # and the skin round them: it follows the fold and the bag, dying in a few millimetres, on the sculpture as it now is
        eo = R.ao_olho(sg, X); perto = ~feito & (np.abs(eo[:, 0] - 1) < 34) & (eo[:, 1] > -24) & (eo[:, 1] < 40) & (eo[:, 2] > -12); ids = np.where(perto)[0]; p = eo[ids]
        cx = np.argsort(e[3][cima][:, 0]); x3, y3, d3 = e[3][cima][cx, 0], e[3][cima][cx, 1], (n - e)[3][cima][cx]; ya = np.interp(p[:, 0], x3, y3, left=-99, right=-99); lado = np.clip(np.minimum(p[:, 0] - x3[0], x3[-1] - p[:, 0]) / 5, 0, 1); da = np.stack([np.interp(p[:, 0], x3, d3[:, j]) for j in range(3)], 1) * (np.exp(-np.maximum(p[:, 1] - ya, 0) / 6.) * (p[:, 1] > ya - 1) * lado)[:, None]
        cy = np.argsort(e[3][b][:, 0]); x4, y4, d4 = e[3][b][cy, 0], e[3][b][cy, 1], (n - e)[3][b][cy]; yb = np.interp(p[:, 0], x4, y4, left=99, right=99); lado = np.clip(np.minimum(p[:, 0] - x4[0], x4[-1] - p[:, 0]) / 5, 0, 1); da += np.stack([np.interp(p[:, 0], x4, d4[:, j]) for j in range(3)], 1) * (np.exp(-np.maximum(yb - p[:, 1], 0) / 4.) * (p[:, 1] < yb + 1) * lado)[:, None]
        da[:, 2] = 0; some = np.where(p[:, 1] > ya - 1, np.exp(-np.maximum(p[:, 1] - ya, 0) / 5.), np.exp(-np.maximum(yb - p[:, 1], 0) / 5.)); w0 = X[ids]; nn = R.N[ids]; C.poe(); a0, _, k0 = ml.prumo(C, w0, nn, 1.5); Cu.poe(); a1, _, k1 = ml.prumo(Cu, w0 + da @ R.quadro[sg][1], nn, 3.); dw = da @ R.quadro[sg][1]; res = np.where((k0 & k1)[:, None], a1 - a0 - dw, 0) * some[:, None]; res *= np.minimum(1, 1.3 / np.maximum(np.linalg.norm(res, axis=1), 1e-6))[:, None]; D = Y - X; D[ids] = dw + res
        for _ in range(4): D[ids] = (.45 * D + .55 * (W_ @ D))[ids]
        Y[ids] = w0 + D[ids]
    C.poe(); return Y


def desce(R, mm=DESCE):
    """The lower lid going down with the eye."""
    G, X = R.G, R.X; Y = X.copy(); w = np.array([0, .04, .10, .20, .36, .60, .85, 1, 1, 1, 1, 1, 1])[:, None]
    for sg in (1, -1):
        _, li, _ = R.linha[sg]; A = G.aneis['olho', sg]; e = R.ao_olho(sg, X[A.ravel()]).reshape(13, 48, 3); d = np.linalg.norm(e, axis=2); n = e.copy(); n[..., 1] -= mm * w * np.sin(np.pi * li['t']) ** .9 * li['baixo']; f = w * li['baixo'] > 0; l = np.linalg.norm(n, axis=2); dd = n / l[..., None]; ce = cornea(R.ol[sg], dd, math.radians(-25)); chao = np.array([0, 0, 0, 0, 2.2, 1.9, 1.5, 1.0, .62, .30, -.04, -9, -9])[:, None] + ce; ch = np.where(np.arange(13)[:, None] >= 4, np.minimum(chao, d + 1.6), 0); n = np.where(f[..., None], dd * np.maximum(d, ch)[..., None], e)
        # (what is behind the edge stays under the globe, that comes forward there)
        m = (li['baixo'] & (li['t'] > .12) & (li['t'] < .88))[None] & (np.arange(13)[:, None] > 10); fundo = np.minimum(l, ce - np.where(np.arange(13) < 12, .35, .9)[:, None]); n = np.where(m[..., None], dd * fundo[..., None], n); Y[A.ravel()] = X[A.ravel()] + (n - e).reshape(-1, 3) @ R.quadro[sg][1]
    return Y


def tampa_da_iris(R):
    """How much the upper lid must be down (its closure) at each angle of the gaze, for its edge to cover COBRE millimetres of the top of the iris; and the angle of the open lid as sculptured."""
    s = []
    for sg in (1, -1):
        _, li, _ = R.linha[sg]; A = R.G.aneis['olho', sg]; e = R.ao_olho(sg, R.X[A[8]]); b = li['baixo']; m = np.argsort(e[:, 0]); th = np.degrees(np.arctan2(e[:, 1], e[:, 2])); up = np.interp(0, e[m][~b[m]][:, 0], th[m][~b[m]]); lo = np.interp(0, e[m][b[m]][:, 0], th[m][b[m]]); o = R.ol[sg]; ir = math.degrees(math.asin(o['iris_r'] / o['r'])); cob = math.degrees(COBRE / o['r']); s.append((up, lo, ir - cob, o['olhar'][1]))
    up, lo, borda, olha = np.mean(s, 0); ang = np.arange(-35, 26, 5.); alvo = ang + borda; v = (up - alvo) / (up - lo); return dict(graus=[float(a) for a in ang], fecho=[round(float(np.clip(f, SOBE, .92)), 4) for f in v], abre=round(float(up), 2), baixo=round(float(lo), 2), borda=round(float(borda), 2), repouso=round(float(olha), 2))


def confere(R, nome, Y, ang=0., fim=False):
    """What a lid may not do: enter the globe or its cornea; and, shut, leave a hole or cross the other."""
    r = []
    for sg in (1, -1):
        _, li, _ = R.linha[sg]; b = li['baixo']; t = li['t']; A = R.G.aneis['olho', sg]; e = R.ao_olho(sg, Y[A.ravel()]).reshape(13, 48, 3); f = R.T; dentro = np.zeros(R.G.n, bool); dentro[A[4:11].ravel()] = True; tri = f[dentro[f].all(1)]; w = np.array([(a / 5, c / 5, 1 - (a + c) / 5) for a in range(6) for c in range(6 - a)]); p = R.ao_olho(sg, np.einsum('gk,tkc->tgc', w, Y[tri]).reshape(-1, 3)); l = np.linalg.norm(p, axis=1); fo = l - cornea(R.ol[sg], p / l[:, None], ang); fo = fo[np.abs(p[:, 0]) < 13]
        x = '%.2f (%.1f%%)' % (fo.min(), 100 * (fo < -.12).mean())
        if fim: j = np.argsort(e[8][b][:, 0]); m = ~b & (t > .04) & (t < .96); v = e[8, m, 1] - np.interp(e[8, m, 0], e[8][b][j, 0], e[8][b][j, 1]); x += ', a fresta %.2f a %.2f' % (v.min(), v.max())
        r.append(x)
    return '  %s: o mais perto do olho %s mm' % (nome, ' | '.join(r))


# ------------------------------------------------------------------ the flesh: the mouth, the cheek, the brow, the throat ------------------------------------------------------------------
# Skin is pulled, it does not grow: a few places say which way and how far (out, up, ahead along the skin; millimetres of the master), a thin plate carries the pull to all the others, and the folds are pressed in over it.
TERNO = .4   # the measure at which a smile is sculptured


def meio(X, sg, l=7.): return sst(-l, l, sg * X[:, 0])


def para_fora(R, voltas=12):
    """The way out of the flesh, not of the skin: a crease has two sides, and what is pushed out along each of them parts there and folds over itself."""
    if not hasattr(R, 'Ng'):
        W = R.G.viz(); W = ml.diags(1 / np.maximum(np.asarray(W.sum(1)).ravel(), 1e-9)) @ W; R.Ng = R.N.copy()
        for _ in range(voltas): R.Ng = nrm(.35 * R.Ng + .65 * (W @ R.Ng))
    return R.Ng


class Boca:
    """The line of the mouth on the net: how high it is at each place across (l), its half width, and every point in its measure: u across (-1 … 1, corner to corner), v over the line, in millimetres."""
    def __init__(s, R, X=None):
        G = R.G; X = R.X if X is None else X; M = X[G.aneis['linha', 1]]; M = M[np.argsort(M[:, 0])]; y = M[:, 1].copy()
        for _ in range(2): y[1:-1] = (y[:-2] + 2 * y[1:-1] + y[2:]) / 4
        s.M, s.c, s.hw = M, (M[0, 0] + M[-1, 0]) / 2, (M[-1, 0] - M[0, 0]) / 2; s.l = lambda x: np.interp(x, M[:, 0], y); s.u = (X[:, 0] - s.c) / s.hw; s.v = X[:, 1] - s.l(X[:, 0]); s.canto = {1: M[-1], -1: M[0]}
        s.frente = sst(M[:, 2].min() - 34, M[:, 2].min() - 14, X[:, 2]); b = s.v[G.aneis['boca', 1][3]]; s.cima, s.baixo = b.max(), -b.min()   # (the red: so much over the line, so much under it)


# the line of the mouth at rest: its height (y) over its middle, from the middle (0) to the corner (1). The sculptor's corners stood two to four millimetres high, one more than the other: a smirk, that no light took off. At rest the two
# corners are level with the middle, or a hair under it, and nothing pulls to one side: only a gesture does (cena.js). The wave between them is a third of a millimetre and no more (at a whole one the same level corners read as a mouth that
# falls), it dips just before its end, and the end itself comes up again by the thickness of a hair: a mouth that is straight and content. `cova`: the depth of the dimple at each corner, `cima`: how much it stands over it (shallow and
# high: a fire shines from below, the lower half of a pit is then its dark one, and under a deep dimple a level corner looks turned down)
PAZ = dict(pai=dict(x=(0, .2, .4, .6, .8, .92, 1), y=(-.16, .04, .16, .06, -.22, -.44, -.68), cova=.7, cima=1.), filha=dict(x=(0, .2, .4, .6, .8, .92, 1), y=(-.20, .04, .18, .12, -.18, -.42, -.72), cova=.6, cima=1.))


def fora_do_canto(R, c):
    """The way out of the skin round a corner of the mouth, one for the whole of it: inside the crease every point has a way of its own, and pushed along those a corner is a knot."""
    q = np.exp(-((R.X - c) ** 2).sum(1) / (2 * (5 * R.C.e) ** 2)) * np.clip(R.N[:, 2], 0, 1) ** 2; return nrm(q @ R.N)


def paz(R):
    """At rest, at peace: the middle of the upper lip a hair down, its two sides up, the corners level with the middle, and each corner a small soft dimple where the lips roll in."""
    from scipy.interpolate import CubicSpline
    from scipy.ndimage import gaussian_filter1d
    X, e, B, k = R.X, R.C.e, Boca(R), PAZ[R.quem]; sp = CubicSpline(k['x'], k['y'], bc_type=((1, 0.), (2, 0.))); x = np.linspace(-70, 70, 701); u = (x - B.c) / B.hw; a = np.abs(u); y = (B.l(B.c) + e * sp(np.minimum(a, 1)) - B.l(x)) * sst(2., 1., a); L0 = gaussian_filter1d(y, 2.2 * e / .2); L = np.interp(X[:, 0], x, L0)
    D = np.stack([0 * L, L * np.where(B.v > 0, sst(17 * e, 2, B.v), sst(20 * e, 2, -B.v)) * B.frente, 0 * L], 1)
    for sg in (1, -1): c = B.canto[sg]; q = X[:, :2] - c[:2] - [sg * 1.4 * e, k.get('cima', 0) * e]; d = (q[:, 0] / (3.8 * e)) ** 2 + (q[:, 1] / (3.3 * e)) ** 2; D -= np.outer(k['cova'] * e * np.exp(-d) * B.frente, fora_do_canto(R, c)); D[:, 0] -= sg * .5 * e * np.exp(-d / 2.5) * B.frente
    return X + D


def labios(R, fundo=2.1):
    """Lips that touch, corner to corner: at rest the two roll into each other, and what is between them is a shallow crease, not a gap. The
    sculpture leaves there a groove of four millimetres or more; here its floor comes forward to two, and its two sides close on it."""
    A = R.G.aneis['boca', 1]; M = R.G.aneis['linha', 1]; X = R.X; Y = X.copy(); t = R.L.boca()[0]; b = R.L.boca()[1]; o = np.argsort(X[M][:, 0]); mx, my, mz = X[M][o].T; s = np.abs(np.linspace(-1, 1, len(mx))); w = lambda x: sst(1.03, .90, np.abs(np.interp(x, mx, np.linspace(-1, 1, len(mx)))))
    alto = []  # (how far ahead each lip stands, over each point of the line)
    for lado in (b, ~b): P = X[A[3:6][:, lado]].max(0, initial=-1e9, where=np.array([[[False, False, True]]])); q = X[A[4][lado]]; k = np.argsort(q[:, 0]); alto.append(np.interp(mx, q[k, 0], P[k, 2]))
    liso = lambda v, n=2: v if n == 0 else liso(np.concatenate([v[:1], (v[:-2] + 2 * v[1:-1] + v[2:]) / 4, v[-1:]]), n - 1)
    # (toward each corner the crease comes up to the skin and is gone: an end, and not a cut)
    crista = liso(np.minimum(*alto), 4); ly = liso(my, 2); f = fundo * (.12 + .88 * sst(1.0, .55, s)); piso = crista - f; g = w(mx); Y[M[o], 2] = mz + (piso - mz) * g; Y[M[o], 1] = my + (ly - my) * g
    # (the crease as one curve, whatever the solid left at its bottom: the two rings that go down to it follow it)
    for r, sobe, junta in ((7, .40, .45), (6, .80, .72), (5, .97, .94)):
        a = A[r]; x, y, z = X[a].T; g = w(x) * ((x > mx[0]) & (x < mx[-1])); yl, y2, zq = (np.interp(x, mx, v) for v in (my, ly, piso + sobe * f)); Y[a, 1] = y + (y2 + junta * (y - yl) - y) * g; Y[a, 2] = z + (np.where(zq > z, zq - z, 0) if r < 7 else zq - z) * g
    return Y


def chapa(R, puxa, para, z=(6, 24)):
    """The plate: puxa = [((x, y), (out, up, ahead)), …] for one side, x from the middle, in millimetres of the master as the face is seen from the front; para: places that stay. Both sides at once."""
    from scipy.interpolate import RBFInterpolator
    e = R.C.e; P, V = [], []
    for (x, y), v in list(puxa) + [(q, (0, 0, 0)) for q in para]:
        for sg in ((1, -1) if x else (1,)): P.append((sg * x, y)); V.append((sg * v[0], v[1], v[2]))
    q = R.X[:, :2] / e; f = RBFInterpolator(np.array(P, float), np.array(V, float), kernel='thin_plate_spline', smoothing=1.)(q) * e; t = np.c_[f[:, :2], 0 * f[:, 0]]; N = para_fora(R); t -= N * (t * N).sum(1, keepdims=True); return (t + N * f[:, 2:]) * (sst(z[0] * e, z[1] * e, R.X[:, 2]) * sst(82, 68, np.abs(q[:, 0])) * sst(-122, -104, q[:, 1]))[:, None]


PARADOS = [(0, 4), (0, -12), (0, -26), (0, -38), (8, -8), (10, -26), (9, -38), (0, 22), (0, 45), (20, 45), (44, 42), (66, 30), (72, 6), (74, -22), (70, -48), (62, -72), (54, -94), (34, -108), (0, -104), (14, -108), (0, -94), (40, -122), (0, -122)]
DOBRA = dict(pai=[(18.2, -35), (24, -41), (30.8, -50), (35, -59), (37.2, -68), (38.4, -77)], filha=[(17, -36), (21.5, -41), (26.5, -48), (30.6, -56), (33.2, -63), (34.4, -69)])   # from the wing of the nose, round the corner of the mouth


def ao_longo(R, linha, sg):
    """Of a fold drawn on the front of the face: how far each point is from it (more than nothing on the cheek's side), and how far along (0 … 1)."""
    p = np.array(linha, float) * [sg, 1] * R.C.e; q = R.X[:, :2]; a, b = p[:-1], p[1:]; u = b - a; l = np.linalg.norm(u, axis=1); w = q[:, None] - a; t = np.clip((w * u).sum(2) / l ** 2, 0, 1); d = np.linalg.norm(w - t[..., None] * u, axis=2); i = d.argmin(1); n = np.arange(len(q)); lado = np.sign(u[i, 0] * w[n, i, 1] - u[i, 1] * w[n, i, 0]) * sg
    return d[n, i] * lado, (np.r_[0, np.cumsum(l)][i] + t[n, i] * l[i]) / l.sum()


def sorri(R):
    """The mouth's own smile, at the measure of a tenderness: the corners up, back round the teeth and hardly out, each into its dimple; the lips a little thinner; what is between the corner and the cheekbone gathers over the fold."""
    X, e = R.X, R.C.e; velho = R.quem == 'pai'; B = Boca(R); kx, ky = B.hw / e, B.l(B.c) / e; ax, ay = R.C.P['asa_x'], R.C.P['asa_y']; mx, my = 40., -24.; a = np.abs(B.u)
    fora, sobe, tras = (.80, 3.3, -1.5) if velho else (.85, 3.0, -1.2)
    D = chapa(R, [((kx + 1, ky), (fora, sobe, -.4)), ((kx + 5, ky + 4), (fora * .9, sobe * .95, .25)), (((kx + mx) / 2 + 2, (ky + my) / 2), (.45, sobe * .72, .85)), ((mx, my - 10), (.25, 1.0, .55)), ((mx, my), (.10, .55, .30)), ((mx + 12, my - 14), (.10, .7, .35)), ((kx + 15, ky + 4), (.3, 1.1, .5)), ((kx + 12, ky - 9), (.3, .8, .1)),
        ((ax + 4, ay - 2), (.40, .55, .05)), ((ax, ay), (.30, .20, 0)), ((ax + 8, ay + 8), (.12, .35, .1)), ((0, ky + 12), (0, -.05, -.1)), ((kx * .5, ky + 11), (.25, .40, -.1)), ((kx * .55, ky - 12), (.25, .35, -.1)), ((0, ky - 14), (0, .10, -.1)), ((kx * .9, ky - 15), (.30, .60, 0))], PARADOS + [(32, -12), (52, 0)])
    # the mouth itself: the middle hardly moves, the wave of its line is drawn out, the last third turns up
    s = np.minimum(a, 1.); M = np.stack([np.sign(B.u) * fora * s ** 1.6, sobe * s ** 2.2 - .10 - .42 * np.exp(-((s - .45) / .20) ** 2) - .07 * np.clip(B.v, -B.baixo, B.cima) / e * sst(1.1, .7, a), -.25 + tras * s ** 2.4], 1) * e
    m = (np.where(B.v > 0, sst(B.cima + 9 * e, B.cima, B.v), sst(B.baixo + 9 * e, B.baixo, -B.v)) * sst(1.40, 1.0, a) * B.frente)[:, None]; D = D * (1 - m) + M * m
    for sg in (1, -1):
        d, s = ao_longo(R, DOBRA[R.quem], sg); d = d / e; f = np.interp(s, [0, .12, .45, .75, 1], [.35, .8, 1, .7, 0]) * B.frente * (1 if velho else .72); D += para_fora(R) * (f * e * (-.50 * np.exp(-(d / 2.6) ** 2) + .55 * np.exp(-((d - 6.5) / 4.5) ** 2) * sst(0, .3, s)))[:, None]
        c = B.canto[sg]; q = X[:, :2] - [c[0] + sg * 3.2 * e, c[1] + .6 * e]; D -= np.outer((.90 if velho else .85) * e * np.exp(-(q[:, 0] / (3.2 * e)) ** 2 - (q[:, 1] / (4. * e)) ** 2) * B.frente, fora_do_canto(R, c))
    for sg in (1, -1): ids = np.unique(np.r_[R.G.aneis['narina', sg][1:].ravel(), R.G.aneis['narina_c', sg].ravel()]); D[ids] = D[R.G.aneis['narina', sg][0]].mean(0)   # (what is inside the nostril goes with its wing)
    return X + com_a_palpebra(R, D, 0 * D, (1, .7, .35, .1)) / TERNO


def com_a_palpebra(R, D, L, w):
    """The lower lid in a pull of the cheek: its skin goes with the cheek, less and less from the bag (w: ring by ring, from the third in) to the edge, that goes its own way (L). Held whole at one ring, the skin under it folded over itself: two dark slits."""
    D = D.copy()
    for sg in (1, -1):
        A = R.G.aneis['olho', sg]; b = R.linha[sg][1]['baixo']
        for i in range(3, 13): k = (w[i - 3] if i - 3 < len(w) else 0.) * np.where(b, 1., .5); D[A[i]] = D[A[i]] * k[:, None] + L[A[i]] * (1 - k)[:, None]
    return D


def olhos_sorriem(R, sobe=1.25):
    """The smile in the eyes, that comes before the mouth's: at the measure of a tenderness the lower lid is up by a millimetre and a quarter and straighter, over a little roll; the apple of the cheek is up by two and full; the skin at
    the outer corner gathers toward the eye, and the tail of the brow gives a hair."""
    G, X, e = R.G, R.X, R.C.e; L = (palpebras(R, 0., sobe / TERNO / R.sobe) - X) * TERNO; n = np.zeros(G.n)
    D = chapa(R, [((32, -13), (0, 1.45, .50)), ((22, -14), (0, 1.0, .35)), ((43, -13), (-.05, 1.45, .60)), ((38, -23), (.10, 2.2, 1.35)), ((47, -22), (0, 1.8, 1.1)), ((28, -26), (.10, 1.7, .85)), ((34, -34), (.12, 1.8, .95)), ((44, -36), (.05, 1.4, .65)), ((24, -38), (.10, .9, .25)), ((30, -48), (.10, .9, .35)), ((40, -52), (.05, .7, .25)),
        ((16, -3), (0, .10, 0)), ((49, -1), (-.35, .30, .15)), ((54, -8), (-.45, .9, .55)), ((58, 2), (-.60, .25, .35)), ((60, 11), (-.35, -.20, .15)), ((52, 15), (-.10, -.45, 0)), ((44, 20), (0, -.30, 0)), ((16, -14), (0, .35, .1)), ((14, -34), (0, .15, 0)), ((26, -64), (0, .30, 0)), ((40, -68), (0, .25, 0))], PARADOS + [(32, 6), (30, 22), (16, 16), (0, -52), (0, -68), (12, -66), (0, -80), (30, -84)])
    if R.quem == 'pai': N = para_fora(R); D += N * (.40 * np.maximum((D * N).sum(1), 0) * sst(-6 * e, -12 * e, X[:, 1]))[:, None]   # (his cheek hangs: it has more to gather)
    D = com_a_palpebra(R, D, L, (1, .92, .7, .35, .1))
    for sg in (1, -1):
        _, li, _ = R.linha[sg]; A = G.aneis['olho', sg]; b, t = li['baixo'], li['t']
        for i, h in {3: .05, 4: .18, 5: .34, 6: .30, 7: .10}.items(): n[A[i]] = h * b * np.sin(np.pi * t) ** .8
    return X + (D + para_fora(R) * n[:, None]) / TERNO


def testa(R):
    """The brow raised by two millimetres, its inner end a little more: the skin slides up over the bone and dies toward the hair."""
    X, U = R.X, R.C.dobra(R.X); P = R.C.P; x, y, z = U.T; a = np.abs(x); yb = P['arcada_y'] - .1 * (a - 30) - 3; s = np.where(y < yb, np.exp(-((y - yb) / 6.5) ** 2), np.exp(-((y - yb) / 24) ** 2)) * sst(68, 46, a) * sst(20, 40, z) * (1 + .15 * np.exp(-((a - 16) / 10) ** 2))
    for sg in (1, -1): s[R.G.aneis['olho', sg][5:].ravel()] = 0; s[R.G.aneis['olho', sg][4]] *= .4
    d = np.stack([0 * s, 2. * s, 0 * s], 1); d -= R.N * (d * R.N).sum(1, keepdims=True); return X + d


def dentro(R):
    """Kindness: the inner ends of the brows two millimetres up and the skin between them drawn apart, where it had been knit; the tails stay."""
    X, e = R.X, R.C.e; q = X / e; x, y = np.abs(q[:, 0]), q[:, 1]; yb = R.C.P['arcada_y'] + (1 if R.quem == 'pai' else -3); s = np.where(y < yb, np.exp(-((y - yb) / 8.) ** 2), np.exp(-((y - yb) / 19) ** 2)) * sst(20, 40, q[:, 2]); h = np.interp(x, [0, 7, 14, 20, 30, 40], [.55, .85, 1, .85, .25, 0]) * s
    for sg in (1, -1): h[R.G.aneis['olho', sg][5:].ravel()] = 0; h[R.G.aneis['olho', sg][4]] *= .4
    d = np.stack([np.sign(q[:, 0]) * .7 * s * np.exp(-((x - 9) / 6) ** 2), 2. * h, 0 * h], 1) * e; d -= R.N * (d * R.N).sum(1, keepdims=True); d += R.N * (.35 * e * s * np.exp(-(x / 5) ** 2) * np.exp(-((y - yb + 2) / 8) ** 2))[:, None]; return X + d


def narinas(R):
    """The wings of the nose opened by the breath: eight tenths of a millimetre out, a hair up."""
    X, e = R.X, R.C.e; P = R.C.P; q = X / e; D = np.zeros_like(X)
    for sg in (1, -1):
        d = (q[:, 0] - sg * (P['asa_x'] + 1)) ** 2 / 5.5 ** 2 + (q[:, 1] - P['asa_y']) ** 2 / 7. ** 2 + np.maximum(P['asa_z'] - 6 - q[:, 2], 0) ** 2 / 25; w = np.exp(-d); ids = np.unique(np.r_[R.G.aneis['narina', sg][1:].ravel(), R.G.aneis['narina_c', sg].ravel()]); w[ids] = np.maximum(w[ids], .75 * sst(4, 9, np.abs(q[ids, 0]))); D += np.outer(w, [sg * .8, .2, 0]) * e
    return X + D


def engole(R, mm=8.):
    """A swallow: the apple of the throat goes up by eight millimetres under the skin (what was in front of it falls back, what it comes to stands out), and the floor of the mouth with it."""
    X, e = R.X, R.C.e; velho = R.quem == 'pai'; m = (np.abs(X[:, 0]) < 14) & (X[:, 2] > 0) & (X[:, 1] < -98 * e) & (X[:, 1] > -160 * e); U = R.C.dobra(X); y0 = -130.; a, alt, larg = (4.2, 9., 9.5) if velho else (1.3, 9., 9.); h = lambda y: a * np.exp(-((y - y0) / alt) ** 2); frente = np.exp(-(U[:, 0] / larg) ** 2) * sst(-4, 14, X[:, 2])
    return X + R.N * (e * frente * (h(U[:, 1] - mm) - h(U[:, 1])) - e * .7 * np.exp(-((U[:, 1] + 113) / 7) ** 2 - (U[:, 0] / 16) ** 2) * sst(0, 20, X[:, 2]))[:, None]


def cordas(R, mm=2.4):
    """The cord that goes from behind the ear to the pit of the neck stands out on the side the face leaves: two forms, the left and the right one."""
    X, e = R.X, R.C.e; U = R.C.dobra(X); y = U[:, 1]; F = []; t = R.C.T('ecm_x', y)
    for sg in (1, -1): d = (sg * U[:, 0] - t) / 6.5; w = sst(-172, -150, y) * sst(-58, -92, y) * sst(-34, -14, U[:, 2]) * (R.N[:, 1] > -.75); F.append(X + R.N * (mm * e * w * (np.exp(-d ** 2) - .38 * np.exp(-((d + 1.9) / 1.1) ** 2)))[:, None])
    return F


def respira(R):
    """The breath taken in: the breast forward and up, the collarbones and the shoulders up, the pit of the neck drawn in between its two cords."""
    X = R.X; e = R.C.e; P = R.C.P; U = R.C.dobra(X); x, y, z = U.T; a = np.abs(x); fr = sst(-55, 20, z); peito = sst(-172, -225, y); ombro = sst(-140, -196, y); clav = np.exp(-((y + 178 + .02 * a) / 13) ** 2) * sst(6, 24, a) * fr; cova = np.exp(-((y - P['fossa_y']) / 8.5) ** 2 - (x / 8.5) ** 2) * (z > 0); cordao = np.exp(-((a - 17) / 5) ** 2) * sst(-172, -158, y) * sst(-112, -135, y) * (z > 5)
    d = np.stack([np.sign(x) * (.5 * ombro * sst(40, 130, a)), 1.9 * ombro * (.55 + .45 * sst(20, 110, a)) + .4 * clav, 2.3 * peito * fr + .9 * clav - 1.5 * cova + .35 * cordao], 1); return X + d * e


CARNE = ('paz', 'labios', 'sorriso_e', 'sorriso_d', 'olhos', 'testa', 'dentro', 'narinas', 'engole', 'corda_e', 'corda_d', 'respira', 'sorriso')


def carne(R, F):
    """All the forms of the flesh, into F; and into R.normal how the ways out of the skin turn with each: asked on the face at rest (the peace, then the lips over it), a smile's at the measure in which it is used."""
    F['paz'] = paz(R); F['labios'] = labios(R); S = sorri(R); F['sorriso_e'], F['sorriso_d'] = [R.X + (S - R.X) * meio(R.X, sg)[:, None] for sg in (1, -1)]; F['sorriso'] = R.X + (F['sorriso_e'] - R.X) + .82 * (F['sorriso_d'] - R.X)
    F['olhos'] = olhos_sorriem(R); F['testa'] = testa(R); F['dentro'] = dentro(R); F['narinas'] = narinas(R); F['engole'] = engole(R); F['corda_e'], F['corda_d'] = cordas(R); F['respira'] = respira(R)
    N = lambda Y: ml.macia(R.G, ml.normais(Y, R.T), R.L); R.normal = {}; quieto = soma(R, F, paz=1, labios=1); n0 = N(quieto)
    for k in CARNE: a, b, q = (R.X, F[k], 1.) if k == 'paz' else (F['paz'], quieto, 1.) if k == 'labios' else (quieto, quieto + .45 * (F[k] - R.X), .45) if k in ('sorriso', 'sorriso_e', 'sorriso_d', 'olhos') else (quieto, quieto + F[k] - R.X, 1.); R.normal[k] = (N(b) - (n0 if a is quieto else N(a))) / q
    return F


def soma(R, F, **k): return R.X + sum(w * (F[n] - R.X) for n, w in k.items())


def confere_carne(R, F):
    """What a pull of the flesh may not do: turn a triangle inside out where it is seen; and what it does, in millimetres, at the measure in which it is used."""
    P = dict(paz=1, labios=1); n0 = np.cross(R.X[R.T[:, 1]] - R.X[R.T[:, 0]], R.X[R.T[:, 2]] - R.X[R.T[:, 0]]); esc = ml.escondidos(R.G); v = ~esc[R.T].any(1); r = []
    for nome, k in (('repouso', P), ('terno', dict(P, sorriso_e=TERNO, sorriso_d=TERNO, olhos=TERNO)), ('seis décimos', dict(P, sorriso_e=.6, sorriso_d=.6, olhos=.6))): Y = soma(R, F, **k); n1 = np.cross(Y[R.T[:, 1]] - Y[R.T[:, 0]], Y[R.T[:, 2]] - Y[R.T[:, 0]]); r.append('%s %d' % (nome, ((n0 * n1).sum(1) < 0)[v].sum()))
    A, B = soma(R, F, **P), soma(R, F, **dict(P, sorriso_e=TERNO, sorriso_d=TERNO, olhos=TERNO)); b0, b1 = Boca(R, A), Boca(R, B); alto = [float(b0.canto[s][1] - b0.l(b0.c)) for s in (1, -1)]; R.cantos = dict(repouso=[round(x, 3) for x in alto], sorriso=[round(float(b1.canto[s][1] - b0.canto[s][1]) / TERNO, 2) for s in (1, -1)])   # (the left corner, the right one: over the middle of the line at rest, and how much a whole smile lifts each; millimetres. filme.sh asks for them)
    e = R.C.e; q = A / e; i = {sg: np.argmin(((q - [sg * 38, -23, 0]) ** 2)[:, :2].sum(1) + 1e3 * (q[:, 2] < 40)) for sg in (1, -1)}; pal = {sg: np.mean([(B - A)[R.G.aneis['olho', sg][8]][R.linha[sg][1]['baixo'] & (np.abs(R.linha[sg][1]['t'] - .5) < .2), 1].mean()]) for sg in (1, -1)}
    return '  em repouso os cantos da boca estão a %.2f/%.2f mm do meio da linha\n  avessos à vista: %s; a boca de %.1f a %.1f mm de largo, o canto sobe %.1f/%.1f, a maçã sobe %.1f/%.1f e enche %.1f/%.1f, a pálpebra de baixo sobe %.1f/%.1f' % (*alto, ', '.join(r), 2 * b0.hw, 2 * b1.hw, *[(b1.canto[s] - b0.canto[s])[1] for s in (1, -1)], *[(B - A)[i[s], 1] for s in (1, -1)], *[((B - A)[i[s]] * R.N[i[s]]).sum() for s in (1, -1)], pal[1], pal[-1])


# ------------------------------------------------------------------ the hands ------------------------------------------------------------------
class Braco:
    """The arms of a person as bracos.py packed them (metres, the person's frame): the points, seams closed, and the lines of the hands."""
    def __init__(s, pasta, q):
        d = pacote_de(os.path.join(pasta, 'bracos-%s.js' % q))[1]; c = np.array(d['caixa']); le = lambda x, t: np.frombuffer(base64.b64decode(x), t); s.quem, s.chave, s.d = q, chave(d), d
        s.X = c[:3] + le(d['v'], '<u2').reshape(-1, 3) / 65535. * (c[3:] - c[:3]); s.T = le(d['niveis'][0]['i'], '<u4').reshape(-1, 3).astype(int); _, um, s.dono = np.unique(np.round(s.X * 5e4).astype(int), axis=0, return_index=True, return_inverse=True); s.dono = s.dono.ravel(); s.x = s.X[um]; s.t = s.dono[s.T]
        s.t = s.t[(s.t[:, 0] != s.t[:, 1]) & (s.t[:, 1] != s.t[:, 2]) & (s.t[:, 0] != s.t[:, 2])]; s.n = ml.normais(s.x, s.t); s.L = json.load(open(os.path.join(pasta, 'linhas-braco-%s.json' % q)))
        e = np.concatenate([s.t[:, [0, 1]], s.t[:, [1, 2]], s.t[:, [2, 0]]]); e = np.r_[e, e[:, ::-1]]; A = ml.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(s.x),) * 2).tocsr(); A.data[:] = 1; s.W = ml.diags(1 / np.asarray(A.sum(1)).ravel()) @ A

    def dedos(s, lado):
        """Of each point: which finger of that hand it is (0 the thumb … 4 the little one, -1 the palm and the arm), and how far along it (0 the knuckle … 1 the tip)."""
        J = s.L[lado]['juntas']; F = [np.array(f) for f in J['dedos']]; o = [(-1, 0, 0, np.array(J['pulso']), f[0]) for f in F] + [(-1, 0, 0, f[0], f[-4]) for f in F[1:]] + [(-1, 0, 0, np.array(J['cotovelo']), np.array(J['pulso']))]; F = [f[-4:] for f in F]   # (of the four long ones, the bone in the palm is the palm's)
        for i, f in enumerate(F): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; o += [(i, l[k] / l[-1], l[k + 1] / l[-1], f[k], f[k + 1]) for k in range(3)]
        D = []; S = []
        for i, a, b, p, q in o: u = q - p; t = np.clip(((s.x - p) @ u) / (u @ u), 0, 1); D.append(np.linalg.norm(s.x - p - t[:, None] * u, axis=1)); S.append(a + (b - a) * t)
        k = np.argmin(D, 0); seu = np.zeros(len(s.x), bool); r = next(b['pontos'] for b in s.d['bracos'] if b['lado'] == lado); seu[s.dono[r[0]:r[0] + r[1]]] = True; return np.where(seu, np.array([x[0] for x in o])[k], -1), np.array(S)[k, np.arange(len(k))]

    def macio(s, w, voltas=5):
        for _ in range(voltas): w = .4 * w + .6 * (s.W @ w)
        return w


def ao_par(q, p, vetor=False, volta=False):
    """From the person's own frame to the pair's (or back), in metres: where mao.LUGAR puts each."""
    import mao
    x, a = mao.LUGAR['um' if q == 'pai' else 'dois']; x /= 1000; c, s = math.cos(a), math.sin(a); M = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); return (p - (0 if vetor else np.array([x, 0, 0]))) @ M if volta else p @ M.T + (0 if vetor else np.array([x, 0, 0]))


def polegar(ela, ele, mm=10.):
    """Her thumb along his forearm: a centimetre at the tip, less and less to its root, toward his wrist; and always as near his skin as it lay. (Asked for by halves, back and forth: from half a centimetre before to half a centimetre after.)"""
    from scipy.spatial import cKDTree
    J = ele.L['e']['juntas']; a = nrm(np.array(J['pulso']) - J['cotovelo']); a = ao_par('filha', ao_par('pai', a, True), True, True); i, t = ela.dedos('d'); w = ela.macio(np.where(i == 0, sst(.04, 1., t) * .55 + .45 * t, 0.)); w *= w > .004
    q = ele.x[ele.t]; b = np.array([[.98, .01, .01], [.01, .98, .01], [.01, .01, .98], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3, 1 / 3, 1 / 3]]); P = ao_par('filha', ao_par('pai', (b @ q).reshape(-1, 3)), volta=True); N = ao_par('filha', ao_par('pai', (b @ ele.n[ele.t]).reshape(-1, 3), True), True, True); A = cKDTree(P)
    alto = lambda y: (lambda d, j: (((y - P[j]) * N[j]).sum(1), nrm(N[j])))(*A.query(y)); h0, _ = alto(ela.x); lado = []
    for s in (.5, -.5):
        y = ela.x + s * mm / 1000 * w[:, None] * a
        for i in range(6):
            h, n = alto(y); c = n * ((h0 - h) * sst(.022, .005, h0) * (w > 0))[:, None]; y = y + (np.stack([ela.macio(c[:, k], 2) for k in range(3)], 1) * (w > 0)[:, None] if i < 3 else c)
        lado.append(y)
    D = lado[0] - lado[1]; h = np.abs(np.r_[[(alto(ela.x + s * D)[0] - h0)[(w > .3) & (h0 < .004)] for s in (.5, -.5)]]); return D, '  o polegar dela anda %.1f mm sobre o braço dele; onde toca, afasta-se ou afunda %.2f mm no pior ponto (%d pontos)' % (1000 * np.linalg.norm(D, axis=1).max(), 1000 * h.max(initial=0), h.shape[-1])


def dedos(ele, graus=6.):
    """The fingers that turn the mug: each tip goes round the mug's own axis with it, and the knuckles stay. The skin slides on a thing that is round, and neither enters it nor leaves it."""
    i, t = ele.dedos('d'); C = np.array(ele.L['d']['toca']['centro']); w = ele.macio(np.where(i < 0, 0., np.where(i == 0, sst(.30, .95, t), sst(.05, .85, t)))); w *= w > .004; a = math.radians(graus) * w; q = ele.x - C; c, s = np.cos(a), np.sin(a); y = np.stack([q[:, 0] * c + q[:, 2] * s, q[:, 1], q[:, 2] * c - q[:, 0] * s], 1); D = y - q
    return D, '  as pontas dos dedos dele andam %.1f mm com a caneca' % (1000 * np.linalg.norm(D, axis=1).max())


def gestos(pasta, quem, conta=print):
    """The two small forms of the hands, apart from the arms' pack (PASTA/gestos-<quem>.js): vida.js lays them over it if the points are the same ones."""
    B = {q: Braco(pasta, q) for q in ('pai', 'filha')}
    for q in quem:
        b = B[q]; nome, (D, diz) = ('dedos', dedos(b)) if q == 'pai' else ('polegar', polegar(b, B['pai'])); conta('%s:\n%s' % (q, diz)); m = (ml.normais(b.x + .5 * D, b.t) - ml.normais(b.x - .5 * D, b.t))[b.dono]; D = D[b.dono]; k = np.where((np.abs(D).max(1) > 1.5e-5) | (np.abs(m).max(1) > .004))[0]; e, f = float(np.abs(D).max()), float(np.abs(m[k]).max())
        o = dict(k=ml.b64(k.astype('<u4')), d=ml.b64(np.round(D[k] / e * 32767).astype('<i2')), e=e / 32767, n=ml.b64(np.round(m[k] / f * 32767).astype('<i2')), f=f / 32767); ml.grava(f'{pasta}/gestos-{q}.js', (f'window.__GP.pacote("gestos:{q}", ' + json.dumps(dict(de=b.chave, formas={nome: o})) + ');\n').encode())
    return B


# ------------------------------------------------------------------ the pack ------------------------------------------------------------------
PALPEBRAS = ('pisca', 'olha_cima', 'aberta', 'desce', 'olha_baixo')


def faz(pasta, quem=tuple(QUEM), so='', conta=print):
    R = None
    for q in quem if so != 'maos' else ():
        t0 = time.time(); R = Rosto(pasta, q); arq = os.path.join(pasta, 'pele-%s.js' % q); velho = pacote_de(arq)[1]; conta('%s: aberto em %.0f s' % (q, time.time() - t0))
        if so == 'rosto': F = {k: velho['formas'][k] for k in PALPEBRAS}; tab = velho['palpebra']
        else:
            F = dict(pisca=[palpebras(R, u) for u in (1 / 3, 2 / 3, 1.)], olha_cima=palpebras(R, SOBE, ang=math.radians(13)), aberta=palpebras(R, 0., 0.), desce=desce(R)); tab = tampa_da_iris(R); conta('  a íris coberta %.1f mm no repouso pede o fecho %s' % (COBRE, dict(zip(tab['graus'], tab['fecho']))))
            for i, u in enumerate(('um terço', 'dois terços', 'fechado')): conta(confere(R, u, F['pisca'][i], fim=i == 2))
            conta(confere(R, 'para cima', F['olha_cima'], math.radians(15))); u = float(np.interp(-25, tab['graus'], tab['fecho'])); F['olha_baixo'] = palpebras(R, u, 0.) + F['desce'] - R.X; conta(confere(R, '25 graus para baixo', F['olha_baixo'], math.radians(-25)))
        carne(R, F); conta(confere_carne(R, F)); escreve(pasta, q, R, F, tab); conta('  as formas em %.0f s' % (time.time() - t0)); R.F = F
    if so == 'maos' or (not so and all(os.path.exists(os.path.join(pasta, 'bracos-%s.js' % q)) for q in ('pai', 'filha'))): gestos(pasta, quem, conta)
    return R


def pacote_de(arq): s = open(arq).read(); i = s.index('{'); return s[:i], json.loads(s[i:s.rstrip().rstrip(';').rindex(')')])


def escreve(pasta, q, R, F, tab):
    arq = os.path.join(pasta, 'pele-%s.js' % q); cabo, d = pacote_de(arq); X, dono = R.X, R.dono
    def forma(Y, n=None):
        if isinstance(Y, dict): return Y   # (a lid that stays as it was)
        D = (Y[dono] - X[dono]) / 1000; k = np.where((np.abs(D).max(1) > 1.5e-5) | (0 if n is None else np.abs(n[dono]).max(1) > .004))[0]; D = D[k]; e = max(float(np.abs(D).max()), 1e-6) if len(k) else 1e-6; o = dict(k=ml.b64(k.astype('<u4')), d=ml.b64(np.round(D / e * 32767).astype('<i2')), e=e / 32767)
        if n is not None: m = n[dono][k]; f = max(float(np.abs(m).max()), 1e-6) if len(k) else 1e-6; o.update(n=ml.b64(np.round(m / f * 32767).astype('<i2')), f=f / 32767)   # (n: how the way out of the skin turns with it; without it, vida.js asks the triangles)
        return o
    d['formas'] = {k: [forma(y) for y in Y] if isinstance(Y, list) else forma(Y, R.normal.get(k)) for k, Y in F.items()}; d['palpebra'] = tab; ml.grava(arq, (cabo + json.dumps(d) + ');\n').encode())
    # (and the forms alone, for whoever has this same skin in a pack of another hand: vida.js lays them over it if the points are the same ones)
    so = dict(de=chave(d), formas=d['formas'], palpebra=tab, cantos=R.cantos); ml.grava(f'{pasta}/formas-{q}.js', (f'window.__GP.pacote("formas:{q}", ' + json.dumps(so) + ');\n').encode())


def chave(d): return f"{len(d['v'])}:{d['v'][4000:4064]}" # (which skin these forms were made on)

if __name__ == '__main__':
    a = sys.argv[1:]; faz(a[0], tuple(x for x in a[1:] if x in QUEM) or tuple(QUEM), next((x[3:] for x in a[1:] if x.startswith('so=')), ''))
