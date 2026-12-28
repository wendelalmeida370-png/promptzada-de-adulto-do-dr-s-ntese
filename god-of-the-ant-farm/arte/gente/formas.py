# formas: the face that moves. Every movement is a form of the same mesh (malha.py), and the sculpture itself makes it (cabeca.py): the numbers of the
# person change — the lid comes down, the corner of the mouth goes up and back —, the solid is asked again, the points go where the skin goes, and what
# they walked is the form. The lids are the exception that the eye asks for: their edge goes in an arc round the globe, never through it.
#   python arte/gente/formas.py PASTA [pai] [filha]      reads what malha.py left in PASTA (assado-<quem>.npz, gaiola.npz, pele-<quem>.js) and
#                                                         writes the forms again inside PASTA/pele-<quem>.js — run it after malha.py, every time
# What it leaves in 'formas' (who drives them: prova/vida.js; a form is the way each point goes at its full measure):
#   pisca [3]     the two lids shut by a third, two thirds, whole — the upper one ten millimetres down its arc, its fold unrolling; the lower one up a millimetre and toward the nose
#   aberta        the lids where they are, off the cornea by the hair that the eye asks for
#   olha_cima     the upper lid opened by a quarter of its way more (the eye looks up)
#   desce         the lower lid going down with the eye (at 25 degrees down)
#   olha_baixo    the two together at 25 degrees down (for whoever has no driver)
#   sorriso_e, sorriso_d   each half of a smile: the corner, the cheek, the fold from the nose;  sorriso: the two, unequal
#   olhos         the smile in the eyes: the lower lid tighter, the cheek under it
#   testa         the brow raised by two millimetres
#   respira       the breath taken in
#   labios        the lips touching from corner to corner (at rest, always; only speech and effort part them: `c.vida.fala`)
# and in 'palpebra' how much the upper lid is down at each angle of the gaze, so that it always covers the top of the iris a little.
import copy, json, math, os, re, sys, time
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


# ------------------------------------------------------------------ the smile, the brow, the breath ------------------------------------------------------------------
def meio(X, sg, l=7.): return sst(-l, l, sg * X[:, 0])


def rindo(R):
    """The person's numbers in a whole smile that shows no teeth: the corners out and up, the lips a little thinner, the cheek up, its fold deeper."""
    H = copy.deepcopy(R.H); velho = R.quem == 'pai'; cb.soma(H, boca_meio=[(1.0, 3.3, .36), (.62, -.25, .2)], boca_cima=[(1.0, 3.0, .34), (.3, -.45, .3)], boca_baixo=[(1.0, 3.2, .34), (.2, .35, .4)]); H['P']['boca_l'] += 2.5
    for n in ('boca_vc', 'boca_vb'): H['T'][n] = {x: v * .94 for x, v in H['T'][n].items()}
    a = {b[0]: b for b in H['B']}; c = lambda n, dx, dy, dz: tuple(np.array(a[n][1], float) + [dx, dy, dz]); cb.bola(H, 'maca_frente', 2.0, c=c('maca_frente', -.5, 3., 0)); cb.bola(H, 'canto_boca', -.9, c=c('canto_boca', 2.6, 3.3, -1.)); cb.bola(H, 'modiolo', .7, c=c('modiolo', 1.6, 3.4, 0)); cb.bola(H, 'bochecha', .9, c=c('bochecha', 0, 2.5, 0)); cb.bola(H, 'sob_labio', .3)
    if velho:
        for l in H['L']:
            if l['nome'] == 'nariz_boca': l['p'] = [(x + 1.6 * float(sst(-40, -62, y)), y + 1.2 * float(sst(-44, -66, y))) for x, y in l['p']]; l['a'] = [v * 1.55 for v in l['a']]; l['b'] = [v * 1.35 for v in l['b']]
    else: cb.linha(H, 'riso', [(17.0, -36), (21.5, -41), (26.5, -48), (30.6, -56), (33.2, -63), (34.4, -69)], [.05, .20, .30, .28, .16, 0], [.3, 1.0, 1.7, 1.8, 1.1, 0], wv=3.2, wb=10., wt=3.2, e=2.6)
    return ml.Campo(H)


def sorri(R):
    from scipy.interpolate import RBFInterpolator
    G, X, C = R.G, R.X, R.C; P = C.P; n = G.n; C.poe(); U = C.dobra(X); D0, D1 = np.full((n, 3), np.nan), np.full((n, 3), np.nan); ml.poe_boca(C, ml.Linhas(C), G, D0); C2 = rindo(R); ml.poe_boca(C2, ml.Linhas(C2), G, D1); boca = np.where(np.isfinite(D0[:, 0]) & np.isfinite(D1[:, 0]))[0]; V = D1[boca] - D0[boca]; C.poe()
    # the way the skin is pulled: the corners where the lines go, the cheek after them, less and less; the bone of the nose, the chin, the brow and the ear stay
    puxa = [((27, -40), (.9, 1.1)), ((30, -50), (1.8, 2.3)), ((36, -60), (2.2, 2.9)), ((P['maca_x'] - 4, P['maca_y'] - 14), (1.1, 2.4)), ((P['maca_x'] - 2, P['maca_y'] - 2), (.6, 1.8)), ((P['maca_x'] + 10, P['maca_y'] - 8), (.4, 1.3)), ((32, -13), (.15, .8)), ((50, -6), (.1, .5)), ((P['asa_x'] + 3, P['asa_y'] + 1), (.35, .35)), ((44, -72), (1.1, 1.6)), ((36, -84), (.7, 1.0)), ((24, -88), (.3, .4)), ((56, -50), (.4, .8)), ((52, -90), (.1, .3))]
    para = [(0, -20), (0, -38), (0, -46), (9, -30), (0, -88), (0, -100), (14, -104), (34, -106), (64, -40), (66, -10), (60, -84), (32, 14), (12, 14), (52, 14), (0, 30), (40, 40), (0, 4), (14, -4), (0, -120), (40, -122), (70, -60)]
    pts = [(sg * x, y) for (x, y), _ in puxa for sg in (1, -1)] + [(sg * x, y) for x, y in para for sg in ((1, -1) if x else (1,))]; val = [(sg * a, b, 0) for _, (a, b) in puxa for sg in (1, -1)] + [(0, 0, 0)] * (len(pts) - 2 * len(puxa)); q = C.dobra(ml.frente(C, np.array(pts, float)))
    amo = boca[::2]; Q = np.r_[U[amo], q]; W = np.r_[(D1[amo] - D0[amo]) / C.e, np.array(val, float)]; Q, i = np.unique(np.round(Q, 2), axis=0, return_index=True); f = RBFInterpolator(Q, W[i], kernel='linear', smoothing=.4)(U) * C.e; f *= (sst(-122, -104, U[:, 1]) * sst(8, 26, U[:, 2]) * sst(20, 4, U[:, 1]) * sst(74, 60, np.abs(U[:, 0])))[:, None]
    move = np.linalg.norm(f, axis=1) > .01; move[boca] = False
    for sg in (1, -1): move[G.aneis['olho', sg][3:].ravel()] = False; move[G.aneis['narina', sg][1:].ravel()] = False; move[G.aneis['narina_c', sg].ravel()] = False; move[G.aneis['orelha', sg].ravel()] = False
    Y = X.copy(); m = np.where(move)[0]; a0, _, k0 = ml.prumo(C, X[m], R.N[m], 1.5); C2.poe(); a1, _, k1 = ml.prumo(C2, X[m] + f[m], R.N[m], 4.5); C.poe(); ok = k0 & k1; d = np.where(ok[:, None], a1 - a0, f[m]); Y[m] = X[m] + d; Y[boca] = X[boca] + V
    # (the points behind the wing and inside the nostril go with the wing; and no point leaps out of its neighbours' way)
    for sg in (1, -1): ids = np.unique(np.r_[G.aneis['narina', sg][1:].ravel(), G.aneis['narina_c', sg].ravel()]); Y[ids] = X[ids] + (Y - X)[G.aneis['narina', sg][0]].mean(0) * .8
    A = G.viz(); W_ = ml.diags(1 / np.asarray(A.sum(1)).ravel()) @ A; D = Y - X; livre = np.ones(n, bool); livre[boca] = False; mexe = np.linalg.norm(D, axis=1) > .005
    for _ in range(3): E = .5 * D + .5 * (W_ @ D); g = livre & mexe; D[g] = E[g]
    for sg in (1, -1): D[G.aneis['olho', sg][3:].ravel()] = 0
    return X + solta(G, X, D) + estica(G, X)


def solta(G, X, D, L=5.):
    """The lid is held and the cheek under it climbs. Held at one ring, a dozen thin triangles turned inside out under each eye and shone like two pins: within five millimetres of the lid the skin takes, little by little, the way of the lid itself."""
    from scipy.spatial import cKDTree
    a = np.unique(np.concatenate([G.aneis['olho', sg][3] for sg in (1, -1)])); d, k = cKDTree(X[a]).query(X); w = sst(0, L, d)
    for sg in (1, -1): w[G.aneis['olho', sg][3:].ravel()] = 1
    return D * w[:, None] + D[a[k]] * (1 - w)[:, None]


def estica(G, X, fino=.36, largo=.10, recua=1.6, sobe=2.2):
    """What the pull of a smile does to the lips and the solid alone does not: from corner to corner they grow longer and thin, lie flatter on the teeth, and the corners go up, and back round them. In millimetres, for a whole smile."""
    M = X[G.aneis['linha', 1]]; M = M[np.argsort(M[:, 0])]; c, hw = (M[0, 0] + M[-1, 0]) / 2, (M[-1, 0] - M[0, 0]) / 2; u = (X[:, 0] - c) / hw; a = np.abs(u); v = X[:, 1] - np.interp(X[:, 0], M[:, 0], M[:, 1])
    b = v[G.aneis['boca', 1][3]]; hc, hb = b.max(), -b.min(); face = sst(M[:, 2].min() - 34, M[:, 2].min() - 14, X[:, 2])   # (the red of the lips: so much over the line, so much under it)
    perto = lambda f: np.where(v > 0, sst(hc + f, hc, v), sst(hb + f + 2, hb, -v)); y = np.clip(v, -hb, hc)
    D = np.stack([largo * hw * np.where(a < 1, u, np.sign(u) * sst(2.1, 1., a)) * perto(13.), -fino * y * perto(11.) * sst(1.4, .95, a) + sobe * sst(.35, 1.05, a) * sst(2.1, 1.15, a) * perto(13.), -recua * sst(.4, 1., a) * sst(2., 1.1, a) * perto(13.) - .5 * sst(1., .4, a) * perto(6.)], 1); return D * face[:, None]


def olhos_sorriem(R):
    """The smile in the eyes: the lower lid up by a millimetre and straighter, the little roll under its lashes, the skin of the cheek under it."""
    G, X = R.G, R.X; Y = palpebras(R, 0., 1.15) - X; n = np.zeros(G.n)
    for sg in (1, -1):
        _, li, _ = R.linha[sg]; A = G.aneis['olho', sg]; b, t = li['baixo'], li['t']
        for i, h in {3: .10, 4: .32, 5: .62, 6: .55, 7: .22}.items(): n[A[i]] = h * b * np.sin(np.pi * t) ** .8
        e = R.ao_olho(sg, X); p = np.exp(-((e[:, 0] - 2) / 17) ** 2 - ((e[:, 1] + 17) / 8) ** 2) * (e[:, 2] > -6); fora = ~np.isin(np.arange(G.n), A[3:].ravel()); n += .5 * p * fora; Y[:, 1] += .55 * p * fora
    return X + solta(G, X, Y + R.N * n[:, None])


def labios(R, fundo=2.1):
    """Lips that touch, corner to corner: at rest the two roll into each other, and what is between them is a shallow crease, not a gap. The
    sculpture leaves there a groove of four millimetres or more; here its floor comes forward to two, and its two sides close on it."""
    A = R.G.aneis['boca', 1]; M = R.G.aneis['linha', 1]; X = R.X; Y = X.copy(); t = R.L.boca()[0]; b = R.L.boca()[1]; o = np.argsort(X[M][:, 0]); mx, my, mz = X[M][o].T; w = lambda x: sst(1., .86, np.abs(np.interp(x, mx, np.linspace(-1, 1, len(mx)))))
    alto = []  # (how far ahead each lip stands, over each point of the line)
    for lado in (b, ~b): P = X[A[3:6][:, lado]].max(0, initial=-1e9, where=np.array([[[False, False, True]]])); q = X[A[4][lado]]; k = np.argsort(q[:, 0]); alto.append(np.interp(mx, q[k, 0], P[k, 2]))
    liso = lambda v, n=2: v if n == 0 else liso(np.concatenate([v[:1], (v[:-2] + 2 * v[1:-1] + v[2:]) / 4, v[-1:]]), n - 1)
    crista = liso(np.minimum(*alto), 4); ly = liso(my, 2); f = fundo * (.55 + .45 * w(mx) * sst(1.02, .5, np.abs(np.linspace(-1, 1, len(mx))))); piso = crista - f; g = w(mx); Y[M[o], 2] = mz + (piso - mz) * g; Y[M[o], 1] = my + (ly - my) * g
    # (the crease as one curve, whatever the solid left at its bottom: the two rings that go down to it follow it)
    for r, sobe, junta in ((7, .40, .45), (6, .80, .72), (5, .97, .94)):
        a = A[r]; x, y, z = X[a].T; g = w(x) * ((x > mx[0]) & (x < mx[-1])); yl, y2, zq = (np.interp(x, mx, v) for v in (my, ly, piso + sobe * f)); Y[a, 1] = y + (y2 + junta * (y - yl) - y) * g; Y[a, 2] = z + (np.where(zq > z, zq - z, 0) if r < 7 else zq - z) * g
    return Y


def testa(R):
    """The brow raised by two millimetres, its inner end a little more: the skin slides up over the bone and dies toward the hair."""
    X, U = R.X, R.C.dobra(R.X); P = R.C.P; x, y, z = U.T; a = np.abs(x); yb = P['arcada_y'] - .1 * (a - 30) - 3; s = np.where(y < yb, np.exp(-((y - yb) / 6.5) ** 2), np.exp(-((y - yb) / 24) ** 2)) * sst(68, 46, a) * sst(20, 40, z) * (1 + .15 * np.exp(-((a - 16) / 10) ** 2))
    for sg in (1, -1): s[R.G.aneis['olho', sg][5:].ravel()] = 0; s[R.G.aneis['olho', sg][4]] *= .4
    d = np.stack([0 * s, 2. * s, 0 * s], 1); d -= R.N * (d * R.N).sum(1, keepdims=True); return X + d


def respira(R):
    """The breath taken in: the breast forward and up, the collarbones and the shoulders up, the pit of the neck drawn in between its two cords."""
    X = R.X; e = R.C.e; P = R.C.P; U = R.C.dobra(X); x, y, z = U.T; a = np.abs(x); fr = sst(-55, 20, z); peito = sst(-172, -225, y); ombro = sst(-140, -196, y); clav = np.exp(-((y + 178 + .02 * a) / 13) ** 2) * sst(6, 24, a) * fr; cova = np.exp(-((y - P['fossa_y']) / 8.5) ** 2 - (x / 8.5) ** 2) * (z > 0); cordao = np.exp(-((a - 17) / 5) ** 2) * sst(-172, -158, y) * sst(-112, -135, y) * (z > 5)
    d = np.stack([np.sign(x) * (.5 * ombro * sst(40, 130, a)), 1.9 * ombro * (.55 + .45 * sst(20, 110, a)) + .4 * clav, 2.3 * peito * fr + .9 * clav - 1.5 * cova + .35 * cordao], 1); return X + d * e


# ------------------------------------------------------------------ the pack ------------------------------------------------------------------
def faz(pasta, quem=tuple(QUEM), conta=print):
    for q in quem:
        t0 = time.time(); R = Rosto(pasta, q); F = dict(pisca=[palpebras(R, u) for u in (1 / 3, 2 / 3, 1.)], olha_cima=palpebras(R, SOBE, ang=math.radians(13)), aberta=palpebras(R, 0., 0.), desce=desce(R)); tab = tampa_da_iris(R); conta('%s: a íris coberta %.1f mm no repouso pede o fecho %s' % (q, COBRE, dict(zip(tab['graus'], tab['fecho']))))
        for i, u in enumerate(('um terço', 'dois terços', 'fechado')): conta(confere(R, u, F['pisca'][i], fim=i == 2))
        conta(confere(R, 'para cima', F['olha_cima'], math.radians(15))); u = float(np.interp(-25, tab['graus'], tab['fecho'])); F['olha_baixo'] = palpebras(R, u, 0.) + F['desce'] - R.X; conta(confere(R, '25 graus para baixo', F['olha_baixo'], math.radians(-25)))
        S = sorri(R); F['sorriso_e'], F['sorriso_d'] = [R.X + (S - R.X) * meio(R.X, sg)[:, None] for sg in (1, -1)]; F['sorriso'] = R.X + (F['sorriso_e'] - R.X) + .82 * (F['sorriso_d'] - R.X); F['olhos'] = olhos_sorriem(R); F['testa'] = testa(R); F['respira'] = respira(R); F['labios'] = labios(R); conta('  as formas em %.0f s' % (time.time() - t0)); escreve(pasta, q, R, F, tab); R.F = F
    return R


def escreve(pasta, q, R, F, tab):
    arq = os.path.join(pasta, 'pele-%s.js' % q); s = open(arq).read(); i = s.index('{'); d = json.loads(s[i:s.rstrip().rstrip(';').rindex(')')]); X, dono = R.X, R.dono
    def forma(Y): D = (Y[dono] - X[dono]) / 1000; k = np.where(np.abs(D).max(1) > 1.5e-5)[0]; D = D[k]; e = max(float(np.abs(D).max()), 1e-6) if len(k) else 1e-6; return dict(k=ml.b64(k.astype('<u4')), d=ml.b64(np.round(D / e * 32767).astype('<i2')), e=e / 32767)
    d['formas'] = {k: [forma(y) for y in Y] if isinstance(Y, list) else forma(Y) for k, Y in F.items()}; d['palpebra'] = tab; ml.grava(arq, (s[:i] + json.dumps(d) + ');\n').encode())
    # (and the forms alone, for whoever has this same skin in a pack of another hand: vida.js lays them over it if the points are the same ones)
    so = dict(de=chave(d), formas=d['formas'], palpebra=tab); ml.grava(f'{pasta}/formas-{q}.js', (f'window.__GP.pacote("formas:{q}", ' + json.dumps(so) + ');\n').encode())


def chave(d): return f"{len(d['v'])}:{d['v'][4000:4064]}" # (which skin these forms were made on)

if __name__ == '__main__':
    a = sys.argv[1:]; faz(a[0], tuple(x for x in a[1:] if x in QUEM) or tuple(QUEM))
