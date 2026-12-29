# pele: the figures of the skin, painted by the anatomy. Nothing is drawn by hand for one of the two: every zone is a function of where a point of
# the face is (the bakes of malha.py: place, normal, hollow, thickness, zone) and of the lines of that face (its eyes, lips, beard, hair), so the
# thousandth face costs a command and nobody's eye. The colour is not chosen: it is what is left of the white of the dermis after the blood and the
# melanin over it have taken their share (three absorptions, one a pigment) — so red, tan, bruise and beard shadow all stay skin.
#   python arte/gente/pele.py BAKES OUT [pai|filha …]        BAKES: assado-*.npz and linhas-*.json (of the head, and of the arms if they are there); writes OUT/pele-fig-<pessoa>.js, OUT/pele-fig-braco-<pessoa>.js and OUT/pele-poro.js
#   python arte/gente/pele.py BAKES OUT ver                  the same, and OUT/ver-pele-fig-<pessoa>.png (and -braco-) to look at
#   python arte/gente/pele.py BAKES OUT bracos [pai|filha]   the arms alone
import base64, io, json, os, sys, time
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
F = np.float32; LADO = 1024
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# ------------------------------------------------------------------ the numbers of a person ------------------------------------------------------------------
# melanina, sangue: how much of each in the quiet skin (0.2 a northern girl … 3 the deepest); oleo: the shine; sol: the sums of the sun: tan by place, spots;
# idade: the unevenness, the vessels, the dryness; barba: days of beard under the skin (0 none, 1 dark and close); sarda: freckles; lado: which side is redder
GENTE = dict(
    pai=dict(melanina=.66, sangue=.38, oleo=.7, sol=.85, idade=62, barba=.62, sarda=0., pelo=(.55, .5, .42), ralo=.55, tom=0., prega=0., pescoco=dict(largo=1.07, musculo=3., osso=2.4, corda=2.2, covinha=2.8, maca=2.6, prega=.6, linhas=3), labio=.2, rubor=.48, lado=1, semente=62),
    filha=dict(melanina=.38, sangue=.34, oleo=.7, sol=.22, idade=30, barba=0., sarda=.35, pelo=(1.5, 1.7, 1.9), ralo=0., tom=.36, prega=.9, pescoco=dict(largo=1., musculo=2.3, osso=2., corda=0., covinha=2.8, maca=0., prega=.3, linhas=2), labio=.52, rubor=.78, lado=-1, semente=30))

# ------------------------------------------------------------------ the light the pigments take ------------------------------------------------------------------
DERME = np.array([.85, .750, .655], F)          # (collagen, bloodless and pale: a warm white)
MELANINA = np.array([.64, 1.00, 1.36], F)      # (more of the short waves: a power of the wavelength)
SANGUE = np.array([.13, .62, .52], F)          # (blood full of air: green and blue)
VENOSO = np.array([.42, .52, .24], F)          # (blood that has given its air, deep under: what is left is blue)
PELO = np.array([.78, .60, .50], F)            # (hair cut under the skin: grey, a little green over the red of the face)


def cor(m, b, v, p): return DERME * np.exp(-(m[..., None] * MELANINA + b[..., None] * SANGUE + v[..., None] * VENOSO + p[..., None] * PELO))


class Rosto:
    """A face read from its bakes: where each point is, and where it is from each landmark."""
    def __init__(s, pasta, quem):
        z = np.load(os.path.join(pasta, f'assado-{quem}.npz')); s.quem = quem; s.p = z['lugar'].astype(F); s.n = nrm(z['normal'].astype(F)); s.rel = z['relevo'].astype(F); s.zona = z['zona']
        s.ceu, s.cavo, s.curva, s.esp = (np.nan_to_num(z[k].astype(F)) for k in ('ceu', 'cavo', 'curva', 'esp')); L = s.L = json.load(open(os.path.join(pasta, f'linhas-{quem}.json')))
        mm = lambda p: (np.asarray(p, F) - [0, 1.7, 0]) * 1000
        s.lin = {k: mm(v['p']) for k, v in L.items() if isinstance(v, dict) and v.get('p')}; s.olho = [mm(L['olho_e']['c']), mm(L['olho_d']['c'])]
        s.x, s.y, s.z = s.p[..., 0], s.p[..., 1], s.p[..., 2]; rosto = s.zona == 0
        # the metric of the picture: how far a step of a texel goes on the skin
        s.du = np.gradient(s.p, axis=1); s.dv = np.gradient(s.p, axis=0); s.passo = np.clip(.5 * (np.linalg.norm(s.du, axis=-1) + np.linalg.norm(s.dv, axis=-1)), .05, 2.5)
        q = rosto & (np.abs(s.x) < 14) & (s.y < -15) & (s.y > -58); i = np.argmax(np.where(q, s.z, -1e9)); s.nariz = s.p.reshape(-1, 3)[i]
        b = s.lin['boca']; s.boca = b[len(b) // 2]; s.canto = [b[np.argmax(b[:, 0])], b[np.argmin(b[:, 0])]]
        q = rosto & (np.abs(s.x) < 8) & (s.y < s.boca[1] - 18) & (s.y > s.boca[1] - 45); i = np.argmax(np.where(q, s.z, -1e9)); s.queixo = s.p.reshape(-1, 3)[i]
        s.asa = [s.p[(s.zona == 4) & (s.x * k > 0)].mean(0) + np.array([k * 8, 4, -3.]) for k in (1, -1)]; s.testa_y = max(s.lin['sobrancelha_e'][:, 1].max(), s.lin['sobrancelha_d'][:, 1].max())
        s.arvore = None; s.sem_risco(); s.sem_costura(); s.sem_cicatriz()

    def sem_risco(s):
        """Between nose and lip two strips of the cage meet, and the bake leaves a scratch there, one texel wide and alone between two sides that agree: the sides speak for it."""
        m = (s.zona < 2) & (np.abs(s.x) < 14) & (s.y > s.lin['boca'][:, 1].max() + 1) & (s.y < s.p[s.zona == 4][:, 1].min() - .5) & (s.z > 60)   # (read across alone: the edge of the lip is a line too, and a true one)
        a, b = np.roll(s.rel, 3, 1), np.roll(s.rel, -3, 1); q = m & (np.linalg.norm(a - b, axis=-1) < .08) & (np.linalg.norm(s.rel - .5 * (a + b), axis=-1) > .10); s.rel[q] = nrm(.5 * (a + b))[q]

    def sem_costura(s):
        """Behind the jaw, from the lobe of the ear to the corner of the bone, the sculpture joined two of its forms and the relief keeps the join, thin as a thread: there it goes soft over four millimetres.
        The hollow stays, the thread goes."""
        onde = np.isin(s.zona, (0, 7)) * sst(33, 38, np.abs(s.x)) * sst(-36, -43, s.y) * sst(-104, -92, s.y) * sst(38, 28, s.z); g = s.rel[..., :2] / np.maximum(s.rel[..., 2:], .05); b = np.stack([nd.gaussian_filter(g[..., k], 11) for k in (0, 1)], -1)
        w = (onde * sst(.01, .04, nd.gaussian_filter(np.linalg.norm(g - b, axis=-1), 4)))[..., None]; q = w[..., 0] > .02; s.rel[q] = nrm(np.dstack([g + (b - g) * w, np.ones(g.shape[:2], F)]))[q]

    def sem_cicatriz(s):
        """The crease of the mouth ran on four or five millimetres past each corner, as a cut with a pale rim. The mesh lets it die there (malha.py, `morre`); so does the relief: past the corner it is its own mean over three millimetres."""
        for c, k in ((s.canto[0], 1), (s.canto[1], -1)):
            d, e = (s.x - c[0]) * k, s.y - c[1] - .5; w = sst(-.4, 1.2, d) * sst(12, 7, d) * np.exp(-(e / 4.5) ** 4) * (s.zona < 2) * (s.z > c[2] - 22); j, i = np.where(w > .002); B = (slice(max(j.min() - 40, 0), j.max() + 40), slice(max(i.min() - 40, 0), i.max() + 40))
            v = ((s.zona[B] < 2) & (np.abs(s.p[B] - c).max(-1) < 32)).astype(F); b = np.stack([nd.gaussian_filter(s.rel[B][..., n] * v, 9) for n in range(3)], -1) / np.maximum(nd.gaussian_filter(v, 9), 1e-3)[..., None]; r = nrm(s.rel[B] * (1 - w[B][..., None]) + b * w[B][..., None]); m = w[B] > .002; s.rel[B][m] = r[m]

    def perto(s, c, r):
        """1 at the place c, falling away over r (mm, one or three): a soft patch."""
        d = (s.p - np.asarray(c, F)) / np.asarray(r, F); return np.exp(-.5 * (d * d).sum(-1))

    def pousa(s, x, y):
        """The point of the front of the face at x, y."""
        d = (s.x - x) ** 2 + (s.y - y) ** 2 + np.where((s.zona == 0) & (s.n[..., 2] > .05), 0, 1e6); return s.p.reshape(-1, 3)[np.argmin(d)]

    def ate(s, m, r):
        """1 on the region, melting to nothing r mm away from it over the skin's space (it does not see the seams of the picture)."""
        d, _ = cKDTree(s.p[m][::2]).query(s.p.reshape(-1, 3), distance_upper_bound=r, workers=2); return (1 - sst(1., r, np.where(np.isfinite(d), d, r))).reshape(m.shape).astype(F)

    def dentro(s, nome):
        """The region a closed line of the face shuts in, as the picture has it (the line laid on the picture by its nearest points)."""
        from skimage.draw import polygon2mask
        if s.arvore is None: s.grade = np.argwhere((s.zona != 6)[::2, ::2]) * 2; s.arvore = cKDTree(s.p[s.grade[:, 0], s.grade[:, 1]])
        return polygon2mask((LADO, LADO), s.grade[s.arvore.query(s.lin[nome])[1]].astype(float))

    def beira(s, m):
        """How far inside a region each point is (mm; less than nothing outside)."""
        return (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) * nd.gaussian_filter(s.passo, 6)

    def pontos(s, denso, semente, junto=.7):
        """Points strewn on the skin, evenly (never two on one another): denso(mask 0…1) times one a square mm. Returns their places."""
        r = np.random.default_rng(semente); area = np.linalg.norm(np.cross(s.du, s.dv), axis=-1); w = (denso * area).ravel(); w[~np.isfinite(w)] = 0; N = int(w.sum()); 
        if N < 1: return np.zeros((0, 3), F), np.zeros(0, int)
        k = r.choice(w.size, N, p=w / w.sum()); q = s.p.reshape(-1, 3)[k] + r.normal(0, .12, (N, 3)); d = np.sqrt(1 / np.maximum(denso.ravel()[k], 1e-4)) * junto; t = cKDTree(q); vivo = np.ones(N, bool); viz = t.query(q, k=min(6, N))
        for j in range(1, viz[0].shape[1]): vivo &= ~((viz[0][:, j] < d) & (viz[1][:, j] < np.arange(N)) & vivo[viz[1][:, j]])
        return q[vivo].astype(F), k[vivo]


def ruido(p, s, seed):
    """A noise in space, slow over s mm, -1 … 1 (the lattice of a seed, smoothed): it does not know the picture's seams."""
    G = np.random.default_rng(seed).uniform(-1, 1, (48, 48, 48)).astype(F); q = (p.reshape(-1, 3) / s + seed * 7.31) % 48; i = np.floor(q); f = q - i; q = (i + f * f * (3 - 2 * f)).T
    return (nd.map_coordinates(G, q, order=1, mode='grid-wrap') * 1.7).reshape(p.shape[:-1]).astype(F)


def pintas(R, q, raio, dureza=.5, viz=1):
    """Each point of the skin's own nearest dot of q, as how much of it (0 … 1) and which: raio one a dot (mm)."""
    if not len(q): return np.zeros(R.x.shape, F), np.zeros(R.x.shape, int)
    d, i = cKDTree(q).query(R.p.reshape(-1, 3), k=min(viz, len(q)), distance_upper_bound=float(np.max(raio)) * 1.1, workers=2); d, i = d.reshape(len(d), -1), i.reshape(len(d), -1); r = np.append(np.broadcast_to(raio, (len(q),)), 1e-3)[i]; a = 1 - sst(r * dureza, r, d); a[i == len(q)] = 0
    k = a.argmax(1)[:, None]; i = np.take_along_axis(i, k, 1); i[i == len(q)] = 0; return np.take_along_axis(a, k, 1).reshape(R.x.shape).astype(F), i.reshape(R.x.shape)   # (of several near ones the one that covers it most: a small dot by a large one bit a hole in it)


def vasos(R, onde, n, semente, compr=9.):
    """A few broken vessels: red threads that wander under the skin and fork. onde: how likely a thread is to begin at each point."""
    r = np.random.default_rng(semente); w = onde.ravel().astype(np.float64); w = np.maximum(w, 0) ** 2; k0 = r.choice(w.size, n, p=w / w.sum()); P = R.p.reshape(-1, 3); N = R.n.reshape(-1, 3); g = np.flatnonzero((onde > .02).ravel())[::3]; T = cKDTree(P[g]); Q, E = [], []
    def anda(p, d, L, e, fundo):
        t = 0.
        while t < L:
            j = g[T.query(p)[1]]; nn = N[j]; d = d + r.normal(0, .34, 3); d = d - nn * d.dot(nn); d /= np.linalg.norm(d) + 1e-9; p = P[j] * .3 + p * .7 + d * .28; Q.append(p); E.append(e * min(1, (L - t) / (L * .5) + .15)); t += .28
            if fundo and r.random() < .05: anda(p, d + r.normal(0, .8, 3), (L - t) * .7, e * .7, fundo - 1)
    for k in k0: anda(P[k], r.normal(size=3), compr * r.uniform(.4, 1.3), r.uniform(.4, 1), 2)
    d, i = cKDTree(np.array(Q)).query(P, distance_upper_bound=1.2, workers=2); i[i == len(Q)] = 0; return (np.array(E)[i] * np.exp(-(d / .21) ** 2)).reshape(R.x.shape).astype(F)


def curvatura(R, borra):
    """How much the form turns, at the scale of the flesh (1/mm): the light that has gone into a tight form comes out on its shaded side."""
    peso = lambda a: nd.gaussian_filter(a, (borra, borra) + (0,) * (a.ndim - 2)); n = nrm(peso(R.n)); p = peso(R.p); du, dv = np.gradient(n, axis=1), np.gradient(n, axis=0); pu, pv = np.gradient(p, axis=1), np.gradient(p, axis=0)
    k = np.sqrt(.5 * ((du ** 2).sum(-1) / np.maximum((pu ** 2).sum(-1), 1e-3) + (dv ** 2).sum(-1) / np.maximum((pv ** 2).sum(-1), 1e-3))); return nd.gaussian_filter(np.clip(k, 0, .6), 2)


def relevo(R, h):
    """The fine relief h (mm) added to the sculpture's own, in the mesh's tangent: x along u, y the mesh's bitangent (cross(n, t) * w)."""
    hu, hv = np.gradient(h, axis=1), np.gradient(h, axis=0); E, G, X = (R.du ** 2).sum(-1), (R.dv ** 2).sum(-1), (R.du * R.dv).sum(-1); D = np.maximum(E * G - X * X, 1e-4); g = ((G * hu - X * hv) / D)[..., None] * R.du + ((E * hv - X * hu) / D)[..., None] * R.dv
    t = nrm(R.du - R.n * (R.du * R.n).sum(-1, keepdims=True)); b = np.cross(R.n, t); b *= np.sign((b * R.dv).sum(-1, keepdims=True)); q = R.rel.copy(); q[..., 2] = np.maximum(q[..., 2], .05); q[..., :2] /= q[..., 2:]; q[..., 2] = 1
    gx, gy = np.clip((g * t).sum(-1), -.8, .8), np.clip((g * b).sum(-1), -.8, .8); q[..., 0] -= gx; q[..., 1] -= gy; return nrm(q)


# ------------------------------------------------------------------ the folds ------------------------------------------------------------------
def dobras(R, lab):
    """Where a face folds or grows a hair, as a painter sees it. The line of the mouth: deep in the middle, thinner on its way, gone before the corner, which has its own dimple; and the red of the lips dies before it too (tinta). The nostril: how far
    within it a point lies (0 at the rim, 1 in the depth). Under a brow: the tone of the short hairs that its strokes leave out. Over an eye: the fold where the lid goes in, a thread deeper and redder than the skin."""
    b = R.lin['boca']; lin = np.abs(R.y - np.interp(R.x, b[:, 0], b[:, 1])); u = np.abs(R.x - .5 * (R.canto[0][0] + R.canto[1][0])) / (.5 * (R.canto[0][0] - R.canto[1][0])); some = 1 - sst(.50, .98, u)
    tom = np.zeros_like(R.x)
    for lado, k in (('e', 1), ('d', -1)):
        q = R.lin['sobrancelha_' + lado]; x = q[:, 0] * k; o = np.argsort(x); x, y = x[o], q[o, 1]; X = R.x * k; w = np.interp(X, [x[0], x[0] + 12, x[-1] - 12, x[-1]], [2.2, 2.0, 1.6, 1.0])
        tom += np.exp(-((R.y - np.interp(X, x, y)) / w) ** 2) * sst(x[0] - 2.5, x[0] + 7, X) * (1 - sst(x[-1] - 5, x[-1] + 3, X)) * (R.zona == 0) * (R.z > 40)
    prega = np.zeros_like(R.x)
    for lado, k in (('e', 1), ('d', -1)):
        q = R.lin['cilio_cima_' + lado]; x = q[:, 0] * k; o = np.argsort(x); X = R.x * k; dy = R.y - np.interp(X, x[o], q[o, 1]); prega += sst(.10, .34, nd.gaussian_filter(R.cavo, 1.)) * sst(1.6, 2.8, dy) * sst(10, 7, dy) * sst(x.min() - 3, x.min() + 5, X) * sst(x.max() + 8, x.max(), X) * (R.zona == 0)
    return dict(prega=prega, lin=lin, fundo=np.exp(-(lin / 2.6) ** 2) * (.45 + .55 * some), fenda=np.exp(-(lin / (.45 + .40 * some)) ** 2) * lab * some, canto=sum(R.perto(c, 2.3) for c in R.canto) * (R.zona < 2), nariz=sst(0, 2.4, nd.distance_transform_edt(R.zona == 4) * .25), tom=tom, tinta=lab * (1 - .75 * sst(.78, 1., u)))


def oco(R, D):
    """How much of the sky and of the room a point sees. The bake says it; a nostril is painted (a round rim, a soft shade within, never a hole: where the rim folds upon itself the bake finds no light at all)."""
    z = R.zona; dentro = z == 4; chao = np.maximum(nd.gaussian_filter(R.ceu, 4) * .8, .3) * ((z == 0) | (z == 6))
    return np.clip(np.where(dentro, .42 - .30 * D['nariz'], np.maximum(R.ceu * (1 - .45 * R.cavo), chao) * (1 - .45 * nd.gaussian_filter(dentro.astype(F), 4)) * (1 - .8 * D['fenda']) * (1 - .25 * D['canto']) * (1 - .45 * D['prega'])), 0, 1)


LINHA, COVA, PREGA, NARIZ = np.array([.52, .58, .58], F), np.array([.08, .13, .13], F), np.array([.26, .42, .44], F), .20   # what the line of the mouth, its corner and the fold of a lid take of the colour; how much blood a nostril's skin shows less


# ------------------------------------------------------------------ the neck ------------------------------------------------------------------
def colo(R, H):
    """What holds the head, laid over a neck that the clay leaves a pipe: on each side the muscle that comes from behind the ear to the hollow between the collar bones, the hollow, the two bones with the soft pits over them, and the lines a neck
    folds in, lying down; on an old man also the two cords under the chin and the apple. Returns the height (mm) and how much of the light the pits keep."""
    N = H['pescoco']; yq = R.queixo[1]; meio = (np.abs(R.x) < 4) & (R.y < yq - 45) & (R.y > yq - 85) & (R.z > 0); ys = np.arange(yq - 82, yq - 48, 2.); y0 = float(ys[np.argmin([R.z[meio & (np.abs(R.y - y) < 1.5)].max() for y in ys])])   # (the hollow is where the front of the neck is deepest)
    onde = (R.zona != 6) & (R.zona != 1) & (R.y < -30) & (R.y > y0 - 50) & (np.abs(R.x) < 105) & (R.z > -45); x, y, z = R.x[onde], R.y[onde], R.z[onde]; h = np.zeros(len(x), F)
    c = sst(y0 + 14, y0 - 12, y); X = np.arctan2(x, z + 35) * 58 * (1 - c) + x * c; P = np.stack([X, y], 1)   # (the neck unrolled, a cylinder about its own bone; below the hollow the breast lies flat)
    def fio(Q, A, s):   # (a cord along a line of the neck: how high and how wide it is, from its one end to the other)
        Q = np.array(Q, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.linspace(0, 1, int(d[-1])); q = np.stack([nd.gaussian_filter1d(np.interp(t * d[-1], d, Q[:, k]), 7, mode='nearest') for k in (0, 1)], 1)
        dist, i = cKDTree(q).query(P, distance_upper_bound=40, workers=2); i = np.minimum(i, len(t) - 1); ao = lambda V: np.interp(t[i], np.linspace(0, 1, len(V)), V); return ao(A) * np.exp(-np.minimum(dist / ao(s), 6.) ** 2)
    yo = -48.; e = N['largo']; perna = lambda k, d=0.: [(k * (72 * e - d), yo), (k * (59 * e - d), yo - .30 * (yo - y0)), (k * (45 * e - d), yo - .56 * (yo - y0)), (k * (26 * e - d), yo - .80 * (yo - y0)), (k * (14 - .5 * d), yo - .95 * (yo - y0)), (k * 7., y0 + 1)]
    for k in (1, -1):
        h += N['musculo'] * (fio(perna(k), (.2, .8, 1., 1.05, .9, .5), (10, 9.5, 8.5, 7, 4.8, 3.4)) - .4 * fio(perna(k, 14.), (.0, .5, .9, .9, .5, .0), (7, 7, 7, 6, 4, 3)))
        h += N['osso'] * (fio([(k * 12, y0 - 6), (k * 34, y0 - 6.5), (k * 60, y0 - 1), (k * 88, y0 + 6)], (.8, 1., .9, .5), (4.6, 4.6, 5.4, 6.4)) - 1.1 * fio([(k * 27, y0 + 9), (k * 48, y0 + 12), (k * 72, y0 + 17)], (.5, 1., .7), (6.5, 8.5, 9)))
        if N['corda']: h += N['corda'] * fio([(k * 10, yq - 14), (k * 12, yq - 32), (k * 14, y0 + 16), (k * 18, y0 + 2)], (.3, 1., .9, .2), (4., 4.2, 4.2, 4.))
    h -= N['covinha'] * np.exp(-((X / 8.5) ** 2 + ((y - y0) / 7.) ** 2)); h += N['maca'] * np.exp(-((X / 8.) ** 2 + ((y - (y0 + .46 * (yq - y0))) / 9.) ** 2))
    for j, (a, forca) in enumerate(((.40, 1.), (.66, .75), (.80, .5))[:N['linhas']]): xk = np.linspace(-46, 46, 47); h -= N['prega'] * forca * fio(np.c_[xk, y0 + a * (yq - y0) + .0042 * xk ** 2 + 1.2 * np.sin(xk * .11 + j * 2.1)], (0, .7, 1., .6, .9, .7, 0), (1.2,) * 2)
    fora = np.maximum(sst(yq + 30, yq - 6, y + .9 * np.maximum(z - 20, 0)), sst(40, 52, np.abs(x))); H_ = np.zeros_like(R.x); H_[onde] = h * fora * sst(-45, -30, z); H_ = nd.gaussian_filter(H_, 1.5); return H_, 1 - .055 * np.clip(-nd.gaussian_filter(H_, 4), 0, 3)


# ------------------------------------------------------------------ the painter ------------------------------------------------------------------
def pinta(R, H):
    """The three pictures of a person: the colour, the relief and the matter."""
    s = H['semente']; velho = sst(35, 70, H['idade']); p = R.p; zona = R.zona; lab = nd.gaussian_filter((zona == 1).astype(F), 1.7); r = np.random.default_rng(s); ruim = lambda e, k: ruido(p, e, s + k)
    ol = R.olho; meio = [(a + np.array([0, 0, 14.])) for a in ol]; y0 = ol[0][1]; ybo = R.boca[1]; ma = [R.pousa(k * 43, y0 + (ybo - y0) * .47) for k in (1, -1)]; orelha = R.ate(zona == 6, 14.)
    couro = sst(-6, 5, R.beira(zona == 5)); pescoco = sst(R.queixo[1] - 4, R.queixo[1] - 34, R.y + .25 * np.maximum(60 - R.z, 0) * (R.y < ybo)); sob = nd.gaussian_filter(sst(.1, -.55, R.n[..., 1]) * sst(ybo - 10, ybo - 42, R.y), 3)   # (sob: what looks down, under the jaw)
    testa = sst(R.testa_y - 2, R.testa_y + 14, R.y) * sst(-10, 25, R.z) * (1 - couro)
    # ---- the blood: more where the flesh is thin and cold, less on the bone; a side is never the other
    L = np.array([1 + .16 * H['lado'], 1 - .16 * H['lado']]); b = np.ones_like(R.x); k1 = .85 * H['rubor']
    for i in (0, 1):
        b += k1 * L[i] * R.perto(ma[i], (17, 13, 20)) + .30 * H['rubor'] * L[1 - i] * R.perto(ma[i] + np.array([(6, -6)[i], -14, -3]), (13, 11, 16)); b += (.36 + .24 * velho) * R.perto(R.asa[i], (6.5, 7, 7)); b += .22 * R.perto(meio[i] + np.array([0, 7, 3]), (13, 6, 12)); b += .30 * R.perto(R.canto[i], (5, 5, 7))
    b += .72 * R.perto(R.nariz, (10, 9, 9)) + .16 * R.perto(R.queixo, (13, 10, 12)) + .42 * orelha - .30 * testa - .20 * sob - .20 * pescoco * (1 - .3 * velho) - .12 * R.perto(R.boca + [0, 16, 0], (12, 5, 9)) + .10 * R.perto((0, R.testa_y, 90), (7, 9, 12))
    b += .10 * ruim(17, 1) + (.09 + .02 * velho) * ruim(6, 2) + (.05 + .03 * velho) * ruim(2.3, 3) + .35 * R.cavo * (zona != 1); b += .04 * velho * H['sol'] * sst(R.queixo[1] - 30, R.queixo[1] - 75, R.y) * sst(-20, 20, R.z) * (1 + .5 * ruim(9, 4))
    b *= H['sangue']
    # ---- the blood without air: under the eyes, at their inner corners, at the temples, about the mouth
    v = np.zeros_like(R.x)
    for i in (0, 1): v += (.17 + .33 * velho) * R.perto(meio[i] + np.array([(-5, 5)[i], -12, 2]), (11, 4.6, 12)) + (.15 + .09 * velho) * R.perto(meio[i] + np.array([(-15, 15)[i], -1, 4]), (5, 8, 10)) + .10 * R.perto(meio[i] + np.array([0, 6, 2]), (13, 4, 12)) + .10 * R.perto(ol[i] + np.array([(28, -28)[i], 8, -12]), (12, 14, 18))
    v = v * (1 + .3 * ruim(5, 5)) + .06 * R.perto(R.boca + [0, 9, 0], (22, 7, 14))
    # ---- the melanin: what the sun has seen, and the places that make more of it
    sol = np.clip(R.n[..., 1] * .75 + R.n[..., 2] * .5, 0, 1) * R.ceu; m = np.ones_like(R.x) + H['sol'] * (.34 * (sol - .45) + .14 * testa + .10 * R.perto(R.nariz + [0, 18, -8], (9, 16, 14)) + .15 * sum(R.perto(q + np.array([0, 9, -4]), (18, 11, 18)) for q in ma)) - .22 * sob - .10 * pescoco * (1 - H['sol'])
    m += (.05 + .05 * velho) * ruim(24, 6) + (.04 + .06 * velho) * ruim(7, 7) + .03 * ruim(2.6, 8); m -= .10 * sum(R.perto(a + np.array([0, 5, 2]), (13, 5, 12)) for a in meio); m += .10 * sst(-4, 4, R.beira(zona == 5)) * 0
    m *= H['melanina']
    exposto = np.clip(.25 + sol, 0, 1.2) * (zona != 1) * (zona != 2) * (zona != 3)
    if H['sol'] > .4: # (the spots of the sun: few large, some small, soft, on what looks up)
        for dens, r0, r1, forca, sm in ((.0009, 1.6, 4.2, .42, 11), (.004, .5, 1.5, .40, 12)):
            q, _ = R.pontos(np.where(exposto > .75, dens, dens * .15) * (1 + couro) * (1 - .7 * R.perto(R.boca, 30)), s + sm); rr = r.uniform(r0, r1, len(q)); a, i = pintas(R, q, rr * 1.25, .2, 4); a = np.clip(a * (1 + .55 * ruim(1.7, 13)), 0, 1.2); m += a * forca * H['sol'] * r.uniform(.25, 1, max(len(q), 1))[i] * H['melanina']
    if H['sarda'] > 0: # (each freckle its own threshold: more of the gene is more of them, never a grid; and so faint that one feels them)
        onde = sum(R.perto(q + np.array([-q[0] * .1, 6, 4]), (17, 10, 18)) for q in ma) + R.perto(R.nariz + [0, 14, -5], (9, 12, 12)) + .25 * testa; q, k = R.pontos(np.clip(onde, 0, 1) * .10, s + 21, .5); lim = r.random(len(q)); q = q[lim < H['sarda'] * 1.6]; a, i = pintas(R, q, r.uniform(.35, .85, len(q)), .2); m += a * .42 * r.uniform(.3, 1, max(len(q), 1))[i] * H['melanina']
    # ---- a mole or two, each person's own
    q, _ = R.pontos((zona == 0) * (R.z > 0) * .00012, s + 31); q = q[:2]; a, i = pintas(R, q, r.uniform(.8, 1.3, len(q)), .25); m += a * .55
    # ---- the vessels that broke on the nose and the cheeks
    if velho > .3: b += vasos(R, sum(R.perto(q + np.array([0, 2, 2]), (11, 9, 14)) for q in ma) + 1.1 * sum(R.perto(a, (5, 6, 6)) for a in R.asa) + .5 * R.perto(R.nariz, 8), int(70 * velho), s + 41) * .85 * velho
    # ---- the lips: thin skin over blood, nothing brown; paler at the rim, darker where they meet
    D = dobras(R, lab); D['prega'] *= H['prega']; lin, fundo, fenda = D['lin'], D['fundo'], D['fenda']; riso = ruido(p * np.array([1, .16, .16], F), .85, s + 51); riso2 = ruido(p * np.array([1, .25, .25], F), 2.1, s + 52)
    bl = (.62 + .52 * H['labio']) * (1 - .30 * fundo + .10 * riso2 + .10 * ruim(6, 53) - .10 * velho); t = D['tinta']; b = b * (1 - t) + t * bl; m = m * (1 - t) + t * H['melanina'] * (.62 + .45 * velho + .55 * fundo); v += t * (.10 + .30 * velho + .10 * fundo)
    q = (zona == 3) | (zona == 2); u = nd.gaussian_filter((zona == 3).astype(F), 1.2); b = b * (1 - u) + u * .55; m *= 1 - .4 * u; u = nd.gaussian_filter((zona == 2).astype(F), 1.); b = b * (1 - .5 * u) + .5 * u * (.34 + .14 * velho); b *= 1 - NARIZ * nd.gaussian_filter((zona == 4).astype(F), 1.5)   # (the shade within is what darkens it: painted red, it was a wound)
    # ---- the hair under the skin: the beard's grey bloom and its cut ends, the root of the head's hair
    pl = np.zeros_like(R.x); toco = np.zeros_like(R.x); barba = np.zeros_like(R.x)
    if H['barba'] > 0 and 'barba' in R.lin:
        reg = R.dentro('barba'); barba = sst(-2, 15, R.beira(reg)) * (1 - sst(.0, .5, nd.gaussian_filter((zona == 1).astype(F), 3))) * (zona != 6) * (zona != 4); alto = sst(y0 + (ybo - y0) * .62, ybo - 2, R.y); barba *= 1 - .75 * sst(ybo - 8, ybo + 22, R.y) * sst(24, 34, np.abs(R.x)); barba *= 1 - .55 * sst(R.queixo[1] - 22, R.queixo[1] - 45, R.y); barba *= np.clip(1 + .30 * ruim(9, 61), 0, 1.3)
        q, k = R.pontos(np.clip(barba, 0, 1) * .42, s + 62, .75); cinza = r.random(len(q)); a, i = pintas(R, q, r.uniform(.22, .36, len(q)), .1); toco = a * np.where(cinza > .45, 1., .25)[i]; pl += H['barba'] * (.42 * barba + .85 * toco * np.clip(barba * 1.4, 0, 1))
    raiz = sst(-3, 15, R.beira(zona == 5) + 2 * ruim(14, 71)); dens = raiz * (1 - .55 * H['ralo'] * sst(60, 100, R.y))
    q, k = R.pontos(np.clip(dens, 0, 1) * .55, s + 72, .7); a, i = pintas(R, q, r.uniform(.2, .34, max(len(q), 1))[:len(q)], .1); escuro = np.array(H['pelo'], F); risca = np.exp(-((R.x - .0) / 2.2) ** 2) * sst(0, 6, R.beira(zona == 5)) if H['ralo'] == 0 else 0
    sombra = np.clip(dens * (.40 - .16 * H['ralo']) * (1 - .85 * risca) + a * dens * .45, 0, 1.2); m *= 1 - .18 * raiz * (H['ralo'] == 0)
    C = cor(np.maximum(m, .02), np.maximum(b, .05), np.maximum(v, 0), pl) * np.exp(-(sombra + H['tom'] * D['tom'] * (1 + .25 * ruim(1.6, 75)))[..., None] * escuro)
    C *= (1 - fenda[..., None] * LINHA) * (1 - D['canto'][..., None] * COVA) * (1 - D['prega'][..., None] * PREGA)   # (where the lips meet no light has come: the middle of a mouth's line is the darkest of a face)
    # ---- the fine relief: what is broader than a pore and finer than the sculpture
    h = (.03 + .02 * velho) * ruim(3.2, 81) * (1 - lab) * (1 - .6 * couro) + (.012 + .02 * velho) * ruim(1.4, 82) + lab * ((.055 + .05 * velho) * (1 - np.abs(riso)) ** 2 + .05 * riso2 * (1 - fundo)); h -= .05 * toco; hp, sp = colo(R, H); h += hp
    rel = relevo(R, h)
    # ---- the matter: the thickness, the oil, the pore, the down
    oleo = .40 + .30 * testa * (1 - .7 * velho) + .45 * R.perto(R.nariz + [0, 5, -3], (10, 14, 14)) + .18 * R.perto(R.queixo, 12) - .16 * sum(R.perto(q + np.array([(9, -9)[i], -6, -4]), (18, 16, 20)) for i, q in enumerate(ma)) + .14 * sum(R.perto(q + np.array([-q[0] * .1, 9, 3]), (12, 6, 12)) for q in ma) + .10 * couro + .06 * ruim(8, 91) - .12 * pescoco - .10 * orelha - .10 * velho * (1 - testa)
    oleo += lab * (.30 * (R.y < R.boca[1]) + .06 - .22 * velho) + .5 * nd.gaussian_filter((q3 := (zona == 3)).astype(F), 1.5) + .3 * nd.gaussian_filter((zona == 2).astype(F), 1.2); oleo = np.clip(oleo * (.55 + .45 * H['oleo']), 0, 1)
    poro = np.clip(.42 + .55 * R.perto(R.nariz, (13, 15, 16)) + .32 * sum(R.perto(q + np.array([-q[0] * .35, 0, 6]), (12, 12, 14)) for q in ma) + .12 * testa + .22 * velho + .10 * R.perto(R.queixo, 13) - .30 * pescoco - .15 * orelha, 0, 1) * (1 - lab) * (1 - nd.gaussian_filter(((zona == 2) | q3).astype(F), 2)) * (1 - .5 * sum(R.perto(a + np.array([0, 0, 2]), (15, 11, 12)) for a in meio).clip(0, 1))
    velo = np.clip(.45 + .55 * sum(R.perto(q + np.array([(14, -14)[i], -14, -14]), (22, 24, 26)) for i, q in enumerate(ma)), 0, 1) * (1 - lab) * (1 - .75 * barba) * (1 - couro) * (1 - .5 * velho) * (1 - .6 * orelha)
    ceu = oco(R, D) * sp; e6 = np.where(zona == 6, np.minimum(R.esp, 5.5), R.esp); esp = np.clip(e6 + 9 * lab + 14 * R.ate(zona == 4, 20.) + 9 * nd.gaussian_filter(((zona == 2) | (zona == 3)).astype(F), 2), 0, 20) / 20; K = np.sqrt(np.clip(curvatura(R, 4.5), 0, .5) / .5); rub = np.clip((b / H['sangue'] - .8) * .7, 0, 1)
    u8 = lambda a: np.clip(np.round(a * 255), 0, 255).astype(np.uint8); T = [np.dstack([np.sqrt(np.clip(C, 0, 1)), rub]), np.dstack([rel[..., 0] * .5 + .5, rel[..., 1] * .5 + .5, K, ceu]), np.dstack([esp, oleo, poro, velo])]; return [u8(t) for t in T], C


# ------------------------------------------------------------------ the arms and the hands ------------------------------------------------------------------
class Bracos(Rosto):
    """The two arms read from their bakes (bracos.py): the same questions as to a face, and where on a hand a point is — how far to the palm (palma), on a knuckle (no), on a vein (veia), along a finger (ao: 0 its root … 3 its tip)."""
    def __init__(s, pasta, quem):
        z = np.load(os.path.join(pasta, f'assado-braco-{quem}.npz')); s.quem = quem; s.p = z['lugar'].astype(F); s.n = nrm(z['normal'].astype(F)); s.rel = z['relevo'].astype(F); s.zona = z['zona']; s.dedo = z['dedo']
        s.ceu, s.cavo, s.curva, s.esp, s.palma, s.no, s.veia, s.ao = (np.nan_to_num(z[k].astype(F)) for k in ('ceu', 'cavo', 'curva', 'esp', 'palma', 'no', 'veia', 'ao_longo')); s.x, s.y, s.z = s.p[..., 0], s.p[..., 1], s.p[..., 2]
        s.du = np.gradient(s.p, axis=1); s.dv = np.gradient(s.p, axis=0); s.passo = np.clip(.5 * (np.linalg.norm(s.du, axis=-1) + np.linalg.norm(s.dv, axis=-1)), .05, 2.5)
        L = json.load(open(os.path.join(pasta, f'linhas-braco-{quem}.json'))); mm = lambda q: (np.asarray(q, F) - [0, 1.7, 0]) * 1000; qual = z['braco']; s.dentro_da_manga = np.zeros_like(s.x)
        for i, k in enumerate('de'):   # (how far up from the elbow, along the upper arm: what the sleeve hides from the sun)
            o, c = mm(L[k]['juntas']['ombro']), mm(L[k]['juntas']['cotovelo']); u = (o - c) / np.linalg.norm(o - c); s.dentro_da_manga[qual == i] = ((s.p - c) @ u)[qual == i]


def pinta_bracos(R, H):
    """The same three pictures as a face has, by the same pigments: one person, one skin. The hands and the forearms have had more of the sun, the arm in the sleeve less; the palm has little melanin and more blood; the blood shows at the
    knuckles and at the ends of the fingers, and through the back of the hand the veins."""
    s = H['semente'] + 400; velho = sst(35, 70, H['idade']); p, zona = R.p, R.zona; r = np.random.default_rng(s); ruim = lambda e, k: ruido(p, e, s + k); sua = lambda a, k=1.2: nd.gaussian_filter(a.astype(F), k)
    unha, lua = sua(zona == 8, .8), sua(zona == 9, .8); un = np.clip(unha + lua, 0, 1); mao = np.clip(sua(zona >= 8, 6), 0, 1); palma = R.palma * mao; no = sua(R.no, 1.5); veia = sua(R.veia, 1.); ponta = sst(2.0, 2.9, R.ao) * mao; fora = 1 - sst(20, 75, R.dentro_da_manga)
    b = 1 + (.34 + .10 * velho) * no * (1 - palma) + .42 * ponta + .30 * palma + .45 * R.cavo * (1 - un) + .16 * sst(-60, 10, R.dentro_da_manga) * sst(60, 10, R.dentro_da_manga) * .5 + .10 * ruim(17, 1) + (.09 + .03 * velho) * ruim(6, 2) + (.05 + .03 * velho) * ruim(2.3, 3)
    b *= H['sangue']; v = (.20 + .16 * velho) * veia * (1 - palma) + .05 * mao * (1 - palma) + .03 * ruim(9, 5).clip(0)
    cima = np.clip(R.n[..., 1] * .6 + .5, 0, 1); m = np.ones_like(R.x) + H['sol'] * (.42 * fora * (.55 + .45 * cima) * (1 - .8 * palma) + .10 * no) - (.30 + .25 * H['sol']) * palma + (.05 + .05 * velho) * ruim(24, 6) + (.04 + .06 * velho) * ruim(7, 7) + .03 * ruim(2.6, 8); m *= H['melanina']
    if H['sol'] > .4: # (the spots of the sun, on the back of an old hand and up the forearm)
        onde = fora * (1 - palma) * (1 - un) * (.35 + .65 * mao) * cima
        for dens, r0, r1, forca, sm in ((.0022, 1.2, 3.4, .50, 11), (.008, .5, 1.3, .42, 12)):
            q, _ = R.pontos(onde * dens, s + sm); a, i = pintas(R, q, r.uniform(r0, r1, len(q)) * 1.25, .2, 4); m += np.clip(a * (1 + .55 * ruim(1.7, 13)), 0, 1.2) * forca * H['sol'] * r.uniform(.25, 1, max(len(q), 1))[i] * H['melanina']
    b = b * (1 - un) + un * (.62 - .10 * velho) * (1 - .55 * lua); m = m * (1 - .85 * un); v = v * (1 - un) + un * .03   # (a nail: a clear plate over blood, paler at its moon)
    C = cor(np.maximum(m, .02), np.maximum(b, .05), np.maximum(v, 0), np.zeros_like(R.x)) * (1 - un * (.03 + .05 * velho))[..., None]
    h = ((.03 + .03 * velho) * ruim(3.2, 81) + (.012 + .02 * velho) * ruim(1.4, 82)) * (1 - un) + .10 * veia * (1 - palma); rel = relevo(R, h)
    oleo = np.clip(.30 + .10 * palma + .10 * no - .12 * velho * (1 - palma) + .06 * ruim(8, 91) + un * (.45 - .10 * velho), 0, 1) * (.55 + .45 * H['oleo']); poro = np.clip(.40 + .22 * velho - .20 * palma, 0, 1) * (1 - un); velo = np.clip(.55 * fora * (1 - palma) * (1 - .8 * mao) * (1 - .4 * velho), 0, 1)
    ceu = np.clip(R.ceu * (1 - .45 * R.cavo), 0, 1); esp = np.clip(R.esp + 6 * un, 0, 20) / 20; K = np.sqrt(np.clip(curvatura(R, 3.), 0, .5) / .5); rub = np.clip((b / H['sangue'] - .8) * .7, 0, 1) * mao
    u8 = lambda a: np.clip(np.round(a * 255), 0, 255).astype(np.uint8); T = [np.dstack([np.sqrt(np.clip(C, 0, 1)), rub]), np.dstack([rel[..., 0] * .5 + .5, rel[..., 1] * .5 + .5, K, ceu]), np.dstack([esp, oleo, poro, velo])]; return [u8(t) for t in T], C


# ------------------------------------------------------------------ the pore: one small picture for everybody, that repeats ------------------------------------------------------------------
def poro(lado=512, semente=7):
    """47 mm of skin, a tile: the pores (pits of every size, never in rows) in the net of fine lines that joins them. x, y the relief; z how deep; w a slow unevenness."""
    r = np.random.default_rng(semente); mm = 47. / lado; w = 47.
    def espalha(n, d): # (darts on a torus)
        q = np.zeros((0, 2)); 
        for _ in range(40):
            c = r.uniform(0, w, (n, 2)); q2 = np.vstack([q, c]); t = cKDTree(q2, boxsize=w); mau = {max(a, b) for a, b in t.query_pairs(d)}; q = np.delete(q2, sorted(mau), 0)
            if len(q) >= n: break
        return q[:n]
    Y, X = np.mgrid[0:lado, 0:lado]; g = np.stack([X, Y], -1).reshape(-1, 2) * mm + mm / 2; h = np.zeros(lado * lado)
    q = espalha(1500, .78); rr = r.gamma(6, .032, len(q)) + .05; f = r.uniform(.35, 1, len(q)); d, i = cKDTree(q, boxsize=w).query(g, k=2); h -= .075 * f[i[:, 0]] * np.exp(-(d[:, 0] / (rr[i[:, 0]] * 1.15)) ** 2)
    linhas = 0
    for n, dd, a in ((2600, .55, .022), (9000, .28, .012)): q2 = espalha(n, dd); d2, _ = cKDTree(q2, boxsize=w).query(g, k=2); linhas = linhas - a * np.exp(-((d2[:, 1] - d2[:, 0]) / (dd * .22)) ** 2)
    h = (h + linhas).reshape(lado, lado); B = lambda a, s: nd.gaussian_filter(a, s, mode='wrap'); h = B(h, .55); f = B(r.normal(size=(lado, lado)), 9); f /= np.abs(f).max(); f2 = B(r.normal(size=(lado, lado)), 3); f2 /= np.abs(f2).max(); h += .012 * f2
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mm), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * mm); N = nrm(np.dstack([-gx, -gy, np.ones_like(h)])); fundo = np.clip(-h / .09, 0, 1)
    return np.clip(np.round(np.dstack([N[..., 0] * .5 + .5, N[..., 1] * .5 + .5, fundo, f * .35 + f2 * .3 + .5]) * 255), 0, 255).astype(np.uint8)


# (a picture of four channels goes as two of three, whole and without loss: a browser spoils the colour under a clear alpha)
def rgb(a):
    o = io.BytesIO(); Image.fromarray(a, 'RGB').save(o, 'WEBP', lossless=True, quality=20, method=1); return 'data:image/webp;base64,' + base64.b64encode(o.getvalue()).decode()


def escreve(arq, nome, d): open(arq + '.t', 'w').write(f'window.__GP.pacote({json.dumps(nome)}, {json.dumps(d)});\n'); os.replace(arq + '.t', arq)


def faz(assados, saida, quem, ver=False, so=''):
    sr = lambda c: np.round(255 * np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)).astype(int)
    def poe(nome, chave, T, C):
        A = np.concatenate(T, -1); escreve(os.path.join(saida, f'{nome}-{quem}.js'), f'{chave}:{quem}', dict(lado=LADO, f=[rgb(A[..., i:i + 3].copy()) for i in range(0, 12, 3)]))
        if ver: c = lambda a: np.dstack([a] * 3); Image.fromarray(np.vstack([np.hstack([np.clip(sr(C), 0, 255).astype(np.uint8), np.dstack([T[1][..., :2], np.full_like(T[1][..., 0], 255)])]), np.hstack([T[2][..., :3], c(T[1][..., 2])])])).save(os.path.join(saida, f'ver-{nome}-{quem}.png'))
    if so != 'bracos':
        t = time.time(); R = Rosto(assados, quem); T, C = pinta(R, GENTE[quem]); poe('pele-fig', 'pelefig', T, C); q = R.zona == 0
        print(f'{quem}: {time.time() - t:.0f} s; a pele quieta', sr(C[q].mean(0)), 'a maçã', sr(C[np.unravel_index(np.argmin(((R.p - R.pousa(43, -32)) ** 2).sum(-1)), q.shape)]), 'o lábio', sr(C[R.zona == 1].mean(0)), flush=True)
    if not os.path.exists(os.path.join(assados, f'assado-braco-{quem}.npz')): return   # (a table with no arms yet)
    t = time.time(); R = Bracos(assados, quem); T, C = pinta_bracos(R, GENTE[quem]); poe('pele-fig-braco', 'pelefigbraco', T, C); z = R.zona
    print(f'{quem}, os braços: {time.time() - t:.0f} s; o antebraço', sr(C[(z == 0) & (R.dentro_da_manga < 0)].mean(0)), 'as costas da mão', sr(C[z == 11].mean(0)), 'a palma', sr(C[z == 10].mean(0)), 'a unha', sr(C[z == 8].mean(0)), flush=True)


if __name__ == '__main__':
    A, S, *Q = sys.argv[1:]; os.makedirs(S, exist_ok=True); ver, so = 'ver' in Q, 'bracos' if 'bracos' in Q else ''; Q = [q for q in Q if q in GENTE] or list(GENTE)
    if not os.path.exists(os.path.join(S, 'pele-poro.js')) or 'poro' in sys.argv: P = poro(); escreve(os.path.join(S, 'pele-poro.js'), 'peleporo', dict(lado=P.shape[0], f=[rgb(P[..., :3].copy()), rgb(np.dstack([P[..., 3]] * 3))]))
    for q in Q: faz(A, S, q, ver, so)
