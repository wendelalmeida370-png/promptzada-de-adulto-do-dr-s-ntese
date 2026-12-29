# pele: the figures of the skin, painted by the anatomy. Nothing is drawn by hand for one of the two: every zone is a function of where a point of
# the face is (the bakes of malha.py: place, normal, hollow, thickness, zone) and of the lines of that face (its eyes, lips, beard, hair), so the
# thousandth face costs a command and nobody's eye. The colour is not chosen: it is what is left of the white of the dermis after the blood and the
# melanin over it have taken their share (three absorptions, one a pigment) — so red, tan, bruise and beard shadow all stay skin.
#   python arte/gente/pele.py BAKES OUT [pai|filha …]        BAKES: assado-*.npz and linhas-*.json (of the head, and of the arms if they are there); writes OUT/pele-fig-<pessoa>.js, OUT/pele-fig-braco-<pessoa>.js and OUT/pele-poro.js
#   python arte/gente/pele.py BAKES OUT ver                  the same, and OUT/ver-pele-fig-<pessoa>.png (and -braco-) to look at
#   python arte/gente/pele.py BAKES OUT bracos [pai|filha]   the arms alone;  poro: the grain again
# The pictures of a head, or of a pair of arms, are a pile of four, sixteen numbers a point (camadas). What is finer than their half millimetre — the pits, the net of lines — is not in them: two small pictures that repeat, the same for everybody, laid by the place in space.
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
# idade: the unevenness, the vessels, the dryness, the lines; barba: days of beard under the skin (0 none, 1 dark and close); sarda: freckles; labio: how full of blood the lips are; rubor: the cheeks and the nose; lado: which side is redder;
# manso: how wide a passage the bridge of the nose has between its two faces (mm); marcas: the spots the sun has left that one could name (x, y from the eyes, breadth: mm); corte: an old cut across the root of a thumb
GENTE = dict(
    pai=dict(melanina=.75, sangue=.40, oleo=.62, sol=.85, idade=62, barba=.62, sarda=0., pelo=(.55, .5, .42), ralo=.55, tom=0., prega=.55, manso=1.6, marcas=((-41, 50, 4.6), (52, 31, 3.4), (-49, -17, 3.8)), corte='e', pescoco=dict(largo=1.07, musculo=4.4, osso=3.6, corda=3., covinha=4.2, maca=3.2, prega=.8, linhas=3), labio=.30, rubor=.80, lado=1, semente=62),
    filha=dict(melanina=.38, sangue=.34, oleo=.70, sol=.22, idade=30, barba=0., sarda=.30, pelo=(1.5, 1.7, 1.9), ralo=0., tom=.18, prega=.55, manso=2.7, marcas=(), corte='', pescoco=dict(largo=1., musculo=3.5, osso=3.2, corda=0., covinha=4.2, maca=0., prega=.35, linhas=2), labio=.55, rubor=.95, lado=-1, semente=30))
PAR = dict(pai='filha', filha='pai')   # (who touches whom, as mao.LUGAR has set them side by side)

# ------------------------------------------------------------------ the light the pigments take ------------------------------------------------------------------
DERME = np.array([.85, .745, .634], F)          # (collagen, bloodless and pale, and what one has eaten of yellow and green: a warm white. Any whiter, a brow by the fire was khaki)
MELANINA = np.array([.70, 1.00, 1.27], F)      # (more of the short waves; steeper than this, a tan was orange)
SANGUE = np.array([.13, .62, .52], F)          # (blood full of air: green and blue)
VENOSO = np.array([.50, .42, .26], F)          # (blood that has given its air, deep under: it takes the red too, and what is left is a cool grey — never lilac)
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

    def base(s):
        """The mesh's tangent and bitangent, as the relief is told in them: x along u, y the way of cross(n, t) that v goes."""
        t = nrm(s.du - s.n * (s.du * s.n).sum(-1, keepdims=True)); b = np.cross(s.n, t); return t, b * np.sign((b * s.dv).sum(-1, keepdims=True))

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


def ruim_de(R, s):
    """The unevenness of a skin, by the breadth of its patches (mm). Where the picture is coarse — a breast, a shoulder: a point there is a millimetre and a half one way and half of it the other — a patch that small would be told by one point in two, and was a cloth of streaks: it goes out first."""
    P = nd.gaussian_filter(np.minimum(np.maximum(np.linalg.norm(R.du, axis=-1), np.linalg.norm(R.dv, axis=-1)), 4.), 3); return lambda e, k: ruido(R.p, e, s + k) * (sst(.75, .30, P / e) if e < 9 else 1)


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
    t, b = R.base(); q = R.rel.copy(); q[..., 2] = np.maximum(q[..., 2], .05); q[..., :2] /= q[..., 2:]; q[..., 2] = 1
    gx, gy = np.clip((g * t).sum(-1), -.8, .8), np.clip((g * b).sum(-1), -.8, .8); q[..., 0] -= gx; q[..., 1] -= gy; return nrm(q)


# ------------------------------------------------------------------ the folds ------------------------------------------------------------------
def dobras(R, lab):
    """Where a face folds or grows a hair, as a painter sees it. The line of the mouth: deep in the middle, thinner on its way, gone before the corner, which has its own dimple; and the red of the lips dies before it too (morre). The nostril: how far
    within it a point lies (0 at the rim, 1 in the depth). Under a brow: the tone of the short hairs that its strokes leave out. Over an eye: the fold where the lid goes in, a thread deeper and redder than the skin."""
    b = R.lin['boca']; lin = np.abs(R.y - np.interp(R.x, b[:, 0], b[:, 1])); u = np.abs(R.x - .5 * (R.canto[0][0] + R.canto[1][0])) / (.5 * (R.canto[0][0] - R.canto[1][0])); some = 1 - sst(.50, .98, u)
    tom = np.zeros_like(R.x)
    for lado, k in (('e', 1), ('d', -1)):
        q = R.lin['sobrancelha_' + lado]; x = q[:, 0] * k; o = np.argsort(x); x, y = x[o], q[o, 1]; X = R.x * k; w = np.interp(X, [x[0], x[0] + 12, x[-1] - 12, x[-1]], [2.2, 2.0, 1.6, 1.0])
        tom += np.exp(-((R.y - np.interp(X, x, y)) / w) ** 2) * sst(x[0] - 2.5, x[0] + 7, X) * (1 - sst(x[-1] - 5, x[-1] + 3, X)) * (R.zona == 0) * (R.z > 40)
    prega = np.zeros_like(R.x)
    for lado, k in (('e', 1), ('d', -1)):
        q = R.lin['cilio_cima_' + lado]; x = q[:, 0] * k; o = np.argsort(x); X = R.x * k; dy = R.y - np.interp(X, x[o], q[o, 1]); prega += sst(.10, .34, nd.gaussian_filter(R.cavo, 1.)) * sst(1.6, 2.8, dy) * sst(10, 7, dy) * sst(x.min() - 3, x.min() + 5, X) * sst(x.max() + 8, x.max(), X) * (R.zona == 0)
    pe = np.zeros_like(R.x)   # (where the wing of a nose comes down to the lip, the nostril ends in a crease no wider than a thread: a soft dark, whatever the mesh does there)
    for k in (1, -1): q = R.p[(R.zona == 4) & (R.x * k > 0)]; pe += R.perto(q[q[:, 0] * k > (q[:, 0] * k).max() - .8].mean(0), (1.5, 2., 2.4))
    return dict(prega=prega, pe=np.clip(pe, 0, 1), lin=lin, fundo=np.exp(-(lin / 2.6) ** 2) * (.45 + .55 * some), fenda=np.exp(-(lin / (.45 + .40 * some)) ** 2) * lab * some, canto=sum(R.perto(c, 2.3) for c in R.canto) * (R.zona < 2), nariz=sst(0, 2.4, nd.distance_transform_edt(R.zona == 4) * .25), tom=tom, morre=1 - .75 * sst(.78, 1., u), fim=np.exp(-(lin / 2.4) ** 2) * sst(.62, .90, u) * sst(1.30, 1.08, u) * (R.zona < 2))


def oco(R, D):
    """How much of the sky and of the room a point sees. The bake says it; a nostril is painted (a round rim, a soft shade within, never a hole: where the rim folds upon itself the bake finds no light at all)."""
    z = R.zona; dentro = z == 4; chao = np.maximum(nd.gaussian_filter(R.ceu, 4) * .8, .3) * ((z == 0) | (z == 6))
    return np.clip(np.where(dentro, .34 - .26 * D['nariz'], np.maximum(R.ceu * (1 - .45 * R.cavo), chao) * (1 - .45 * nd.gaussian_filter(dentro.astype(F), 4)) * (1 - .8 * D['fenda']) * (1 - .25 * D['canto']) * (1 - .30 * D['fim']) * (1 - .22 * D['prega'])) * (1 - .75 * D['pe']), 0, 1)


LINHA, COVA, PREGA, VALE, NARIZ = np.array([.50, .60, .62], F), np.array([.08, .12, .12], F), np.array([.27, .33, .32], F), np.array([.17, .34, .35], F), .20   # what the line of the mouth, its corner, the fold of a lid and the bottom of any line take of the colour; how much blood a nostril's skin shows less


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

def vales(R, rel):
    """How deep in a crease each point lies (0 … 1), read from the relief itself: where its slopes run into one another."""
    g = rel[..., :2] / np.maximum(rel[..., 2:], .25); lu, lv = (np.linalg.norm(d, axis=-1).clip(.08) for d in (R.du, R.dv)); q = np.gradient(nd.gaussian_filter(g[..., 0], .8), axis=1) / lu + np.gradient(nd.gaussian_filter(g[..., 1], .8), axis=0) / lv
    c = np.clip(R.cavo - nd.gaussian_filter(R.cavo, 7), 0, 1); return np.maximum(np.clip((-q - .06) / .46, 0, 1), sst(.04, .22, c)) * (R.zona != 4)   # (the sculpture's own hollow only where it is narrow: under the tip of a nose it is wide, and was a stain)


def riscas(fi, psi, passo, corre, semente, fino=.17):
    """Fine lines of a skin: they run along psi and lie side by side along fi (mm), each some `corre` long and none of them whole. 0 … 1, how deep in a line."""
    um = np.ones_like(fi); n = ruido(np.dstack([fi / passo, psi / corre, 0 * um]), 1., semente); f = .55 + .6 * ruido(np.dstack([fi / (3 * passo), psi / (1.7 * corre), um]), 1., semente + 1); return np.exp(-(n / fino) ** 2) * np.clip(f, 0, 1)


def rugas(R, H, velho):
    """What a face has done every day of its life and its skin remembers, finer than the sculpture: the lines round and round under an eye, the ones that leave its outer corner, those of a cheek along the fold of its smile, those between the great ones of a brow, the net
    of a neck. In mm, a depth; at thirty hardly a breath of the first."""
    s = H['semente'] + 300; h = np.zeros_like(R.x); rosto = np.isin(R.zona, (0, 5, 7))
    for i, k in enumerate((1, -1)):
        o = R.olho[i]; q = R.lin['cilio_cima_' + 'ed'[i]]; c = q[np.argmax(q[:, 0] * k)]; dx, dy = (R.x - o[0]) * k, R.y - o[1]; r, a = np.hypot(dx / 1.5, dy), np.arctan2(dy, dx / 1.5)
        h += (.012 + .060 * velho) * R.perto(o + np.array([k * 2, -14, 12]), (15, 6, 14)) * sst(-5, -8, dy) * riscas(r, a * 18, .75, 6., s + i)
        ex, ey = (R.x - c[0]) * k, R.y - c[1]; r, a = np.hypot(ex, ey), np.arctan2(ey, ex); h += .075 * velho * sst(3, 9, r) * sst(30, 13, r) * sst(1.2, .6, np.abs(a + .15)) * riscas(a * 15, r, 1.5, 9., s + 4 + i)
        ex, ey = R.x * k - 46, R.y + 52; h += .055 * velho * R.perto((k * 47, -50, 56), (14, 22, 26)) * riscas(ex * .92 + ey * .38, ey * .92 - ex * .38, 1.15, 7., s + 8 + i)
    X = np.arctan2(R.x, R.z + 35) * 58; no = sst(R.queixo[1] - 14, R.queixo[1] - 34, R.y); y = R.y + 2.5 * ruido(R.p, 15., s + 12)
    h += no * ((.022 + .050 * velho) * riscas(y + .10 * X, X, 1.7, 13., s + 13) + .045 * velho * (riscas(y * .8 + .6 * X, X * .8 - .6 * y, 1.5, 6., s + 15) + riscas(y * .8 - .6 * X, X * .8 + .6 * y, 1.5, 6., s + 17)))
    h += .045 * velho * sst(R.testa_y + 4, R.testa_y + 14, R.y) * sst(20, 45, R.z) * riscas(R.y + .003 * R.x ** 2, R.x, 1.3, 13., s + 19); return h * rosto


def manso(R, w, s, onde=(0, 5, 7)):
    """Between the planes of a nose the sculptor left a ruled edge, and the light a straight line on it; flesh has a loin there. Where w says so, the form becomes its own mean over s mm — the mesh's normal and the relief together, for the edge is in both."""
    t, b = R.base(); q = w > .004; j, i = np.where(q)
    if not len(j): return
    k = s / max(float(np.median(R.passo[q])), .1); f = int(3 * k) + 3; B = (slice(max(j.min() - f, 0), j.max() + f), slice(max(i.min() - f, 0), i.max() + f)); r = R.rel[B]
    N = t[B] * r[..., :1] + b[B] * r[..., 1:2] + R.n[B] * r[..., 2:]; v = np.isin(R.zona[B], onde).astype(F); M = np.stack([nd.gaussian_filter(N[..., c] * v, k) for c in range(3)], -1); N = nrm(N + (nrm(M) - N) * w[B][..., None] * (v > .5)[..., None])
    r = np.stack([(N * a[B]).sum(-1) for a in (t, b, R.n)], -1); r[..., 2] = np.maximum(r[..., 2], .05); R.rel[B] = nrm(r)


# ------------------------------------------------------------------ the painter ------------------------------------------------------------------
def faixas(R, ruim):
    """The three bands a painter lays before anything else: gold over the brow, blood across the middle, cool about the mouth and under it. Each goes into the next over four to five centimetres, nowhere with an edge. Returns the part of the first and of the last."""
    a, b = R.testa_y, R.boca[1]; y = R.y + 4 * ruim(26, 41); return sst(a - 27, a + 22, y), sst(b + 27, b - 21, y)


def camadas(C, rub, rel, K, ceu, esp, oleo, poro, velo, rede, umido, lombo=0.):
    """The pictures as they go: colour (its root) and where the blood can rise; the relief, how tight the form is, the sky it sees; how thick the flesh, the oil, the pits, the down; the net of fine lines, the wet, and where the flesh is rounder than the mesh."""
    u8 = lambda a: np.clip(np.round(a * 255), 0, 255).astype(np.uint8); return [u8(np.dstack(t)) for t in ((np.sqrt(np.clip(C, 0, 1)), rub), (rel[..., 0] * .5 + .5, rel[..., 1] * .5 + .5, K, ceu), (np.clip(esp, 0, 20) / 20, oleo, poro, velo), (rede, umido, np.zeros_like(rede) + lombo))]


def pinta(R, H):
    """The pictures of a head: the colour, the relief and the matter."""
    s = H['semente']; velho = sst(35, 70, H['idade']); p = R.p; zona = R.zona; r = np.random.default_rng(s); ruim = ruim_de(R, s); sua = lambda a, k: nd.gaussian_filter(np.asarray(a, F), k); lab = sua(zona == 1, 1.7)
    ol = R.olho; meio = [(a + np.array([0, 0, 14.])) for a in ol]; y0 = ol[0][1]; ybo = R.boca[1]; ma = [R.pousa(k * (39 + 4 * velho), y0 + (ybo - y0) * (.43 + .04 * velho)) for k in (1, -1)]; orelha = R.ate(zona == 6, 14.); fonte = [R.pousa(k * 60, R.testa_y + 6) for k in (1, -1)]
    couro = sst(-6, 5, R.beira(zona == 5)); pescoco = sst(R.queixo[1] - 4, R.queixo[1] - 34, R.y + .25 * np.maximum(60 - R.z, 0) * (R.y < ybo)); sob = sua(sst(.1, -.55, R.n[..., 1]) * sst(ybo - 10, ybo - 42, R.y), 3)   # (sob: what looks down, under the jaw)
    testa = sst(R.testa_y - 2, R.testa_y + 14, R.y) * sst(-10, 25, R.z) * (1 - couro); alto, baixo = faixas(R, ruim); medio = np.clip(1 - alto - baixo, 0, 1)
    # ---- the blood: hardly any on the bone of the brow, most where the flesh is thin and cold; a side is never the other
    L = np.array([1 + .13 * H['lado'], 1 - .13 * H['lado']]); k1 = H['rubor']; b = ((.56 - .08 * velho) * alto + (1.03 - .08 * velho) * medio + (.64 - .10 * velho) * baixo) * (1 - .28 * sst(50, 68, np.abs(R.x)))
    for i in (0, 1):
        b += k1 * (1.12 * L[i] * R.perto(ma[i], (19, 14, 22)) + .36 * L[1 - i] * R.perto(ma[i] + np.array([(6, -6)[i], -15, -3]), (15, 12, 18))); b += (.64 + .08 * velho) * R.perto(R.asa[i], (7, 7, 8)); b += .40 * R.perto(meio[i] + np.array([0, 6.5, 3]), (15, 6.5, 12)) + .40 * R.perto(meio[i] + np.array([0, -12, 2]), (14, 6, 12)) + .15 * R.perto(R.canto[i], (5, 5, 7))
    b += (.55 + .45 * k1) * (.64 * R.perto(R.nariz, (9.5, 9, 10)) + .32 * R.perto(R.nariz + [0, 12, -7], (9, 13, 13))) + .10 * R.perto(R.queixo, (13, 10, 12)) - .10 * sob; b = b * (1 - pescoco) + pescoco * (.92 - .06 * velho); b = b * (1 - orelha) + orelha * (1.55 + .45 * sst(6, 2.5, R.esp))
    b += .28 * velho * H['sol'] * sst(R.queixo[1] - 34, R.queixo[1] - 78, R.y) * sst(-20, 20, R.z)   # (and the breast an old man has worn open to the sun)
    b *= 1 + .11 * ruim(17, 1) + (.10 + .03 * velho) * ruim(6, 2) + (.06 + .05 * velho) * ruim(2.3, 3); b *= H['sangue']
    # ---- the blood without air: at the temples, under the eyes and at their inner corners, about the mouth, in the hollow of a cheek
    v = (.07 + .08 * velho) * baixo * (1 - pescoco)
    for i in (0, 1):
        k = (1, -1)[i]; v += .23 * R.perto(fonte[i] + np.array([k * 2, 0, -4]), (15, 21, 20)) + (.10 + .04 * velho) * R.perto(meio[i] + np.array([0, 6, 3]), (15, 6, 12)) + (.08 + .07 * velho) * R.perto(meio[i] + np.array([-5 * k, -12, 2]), (12, 5, 12)) + (.09 + .01 * velho) * R.perto(meio[i] + np.array([-15 * k, -1, 4]), (5, 8, 10)) + .07 * R.perto(R.pousa(k * 48, y0 + (ybo - y0) * .98), (15, 17, 24))
    v = v * (1 + .3 * ruim(5, 5)) + .05 * R.perto(R.boca + [0, 9, 0], (22, 7, 14))
    # ---- the melanin: what the sun has seen, and the places that make more of it: a brow, a neck; less where the blood is near
    sol = np.clip(R.n[..., 1] * .75 + R.n[..., 2] * .5, 0, 1) * R.ceu; m = (1.20 - .08 * velho) * alto + .93 * medio + .91 * baixo - .22 * sum(R.perto(q, (18, 13, 20)) for q in ma) + .22 * H['sol'] * (sol - .5) + .05 * R.perto(R.nariz + [0, 20, -9], (8, 15, 13)); m = m * (1 - pescoco) + pescoco * (.96 + .09 * velho - .13 * sob); m = m * (1 - orelha) + orelha * (.72 + .17 * H['sol'])
    m *= 1 + (.05 + .05 * velho) * ruim(24, 6) + (.035 + .035 * velho) * ruim(7, 7) + .03 * ruim(2.6, 8); m *= H['melanina']; exposto = np.clip(.25 + sol, 0, 1.2) * np.isin(zona, (0, 4, 5, 6, 7))
    for j, (x, y, larg) in enumerate(H['marcas']): # (two or three spots of the sun that one would know him by: soft, uneven, never round)
        q = R.pousa(x, y); d = np.linalg.norm(p - q, axis=-1) * (1 + .28 * ruim(3.1, 14 + j)) / larg; m += H['melanina'] * .40 * sst(1.5, .3, d) * (1 + .3 * ruim(1.6, 13))
    if H['sol'] > .4: # (and the small ones that one only feels)
        q, _ = R.pontos(np.where(exposto > .75, .0032, .0006) * (1 + couro) * (1 - .8 * R.perto(R.boca, 34)), s + 12); a, i = pintas(R, q, r.uniform(.5, 1.5, len(q)) * 1.25, .1, 4); m += np.clip(a * (1 + .5 * ruim(1.7, 13)), 0, 1.2) * .30 * H['sol'] * r.uniform(.25, 1, max(len(q), 1))[i] * H['melanina']
    if H['sarda'] > 0: # (each freckle its own threshold: more of the gene is more of them, never a grid; and so faint that one feels them)
        onde = sum(R.perto(q + np.array([-q[0] * .1, 6, 4]), (17, 10, 18)) for q in ma) + R.perto(R.nariz + [0, 14, -5], (9, 12, 12)) + .25 * testa; q, k = R.pontos(np.clip(onde, 0, 1) * .10, s + 21, .5); lim = r.random(len(q)); q = q[lim < H['sarda'] * 1.6]; a, i = pintas(R, q, r.uniform(.45, 1.0, len(q)), .05); m += a * .40 * r.uniform(.3, 1, max(len(q), 1))[i] * H['melanina']
    q, _ = R.pontos((zona == 0) * (R.z > 0) * .00012, s + 31); q = q[:2]; a, i = pintas(R, q, r.uniform(.8, 1.3, len(q)), .25); m += a * .55   # (a mole or two, each person's own)
    # ---- the vessels that broke on the nose and the cheeks: threads half felt, in a soft flush of their own
    if velho > .3: f = vasos(R, sum(R.perto(q + np.array([0, 2, 2]), (12, 9, 14)) for q in ma) + 1.1 * sum(R.perto(a, (5, 6, 6)) for a in R.asa) + .5 * R.perto(R.nariz, 8), int(64 * velho), s + 41); b += velho * H['sangue'] * (.80 * f + 1.5 * sua(f, 6))
    # ---- the lips: thin skin over blood. Their red goes out over the rim — at thirty a hair past the line, at sixty short of it, and it is lost in the lower one's own skin —, and dies before the corners
    D = dobras(R, lab); D['prega'] *= H['prega']; lin, fundo, fenda = D['lin'], D['fundo'], D['fenda']; riso = ruido(p * np.array([1, .14, .14], F), .85, s + 51); riso2 = ruido(p * np.array([1, .25, .25], F), 2.1, s + 52); dl = sua(R.beira(zona == 1), 1.2) + (.30 + .35 * velho) * ruim(2.6, 54)
    t = sst(-2.1 + 2.2 * velho, 1.9 + 1.4 * velho, dl) * np.isin(zona, (0, 1)) * D['morre'] * (1 - .50 * velho * sst(-2, -6.5, R.y - np.interp(R.x, R.lin['boca'][:, 0], R.lin['boca'][:, 1]))); bl = (.85 + .46 * H['labio']) * (1 - .16 * fundo + .12 * riso2 + .09 * ruim(6, 53)); ml = H['melanina'] * (.92 - .13 * velho) * (1 + .5 * fundo); b = b * (1 - t) + t * bl; m = m * (1 - t) + t * ml; v = v * (1 - t) + t * (.30 + .32 * velho)
    q = sua(zona == 3, 1.2); b = b * (1 - q) + q * .70; m *= 1 - .45 * q; q = sua(zona == 2, 1.); b = b * (1 - .6 * q) + .6 * q * (.50 + .10 * velho); m *= 1 - .30 * q; b *= 1 - NARIZ * sua(zona == 4, 1.5)   # (the shade within a nostril is what darkens it: painted red, it was a wound)
    # ---- the hair under the skin: the beard's grey bloom and its cut ends — full at the chin and the lip, thinning over two fingers into the cheek —, the root of the head's hair
    pl = np.zeros_like(R.x); toco = np.zeros_like(R.x); barba = np.zeros_like(R.x)
    if H['barba'] > 0 and 'barba' in R.lin:
        reg = R.dentro('barba'); barba = sst(-4, 20, R.beira(reg) + 3 * ruim(8, 63)) * (1 - sst(.0, .5, sua(zona == 1, 3))) * (zona != 6) * (zona != 4); barba *= .58 + .42 * np.clip(R.perto(R.queixo, (24, 20, 30)) + R.perto(R.boca + [0, 14, 2], (26, 9, 20)), 0, 1); barba *= 1 - .75 * sst(ybo - 8, ybo + 22, R.y) * sst(24, 34, np.abs(R.x)); barba *= 1 - .5 * sst(R.queixo[1] - 22, R.queixo[1] - 48, R.y); barba *= np.clip(1 + .28 * ruim(9, 61), 0, 1.3)
        q, k = R.pontos(np.clip(barba, 0, 1) * .42, s + 62, .75); cinza = r.random(len(q)); a, i = pintas(R, q, r.uniform(.22, .36, len(q)), .1); toco = a * np.where(cinza > .45, 1., .25)[i]; pl += H['barba'] * (.50 * barba + .85 * toco * np.clip(barba * 1.4, 0, 1))
    raiz = sst(-3, 15, R.beira(zona == 5) + 2 * ruim(14, 71)); dens = raiz * (1 - .55 * H['ralo'] * sst(60, 100, R.y))
    q, k = R.pontos(np.clip(dens, 0, 1) * .55, s + 72, .7); a, i = pintas(R, q, r.uniform(.2, .34, max(len(q), 1))[:len(q)], .1); escuro = np.array(H['pelo'], F); risca = np.exp(-((R.x - .0) / 2.2) ** 2) * sst(0, 6, R.beira(zona == 5)) if H['ralo'] == 0 else 0
    sombra = np.clip(dens * (.40 - .16 * H['ralo']) * (1 - .30 * risca) + a * dens * .45, 0, 1.2); m *= 1 - .18 * raiz * (H['ralo'] == 0)
    # ---- the fine relief: what is broader than a pore and finer than the sculpture
    lombo = np.clip(R.perto(R.nariz + [0, 24, -12], (13, 17, 24)) * 1.5, 0, 1) * (zona == 0) * sst(24, 15, np.abs(R.x)); manso(R, lombo, H['manso']); asa, fim = .92 * R.ate(zona == 4, 4.2), .85 * D['fim']; manso(R, asa, 1.5, (0, 4)); manso(R, fim, 1.4, (0, 1)); lombo = np.maximum(lombo, asa)   # (and round a nostril, where the mesh folds in with an edge of its own: it was a tooth beside each wing; and where the line of the mouth ends, that was a cut with a pale rim)
    pata = np.clip(velho * sum(R.perto(c + np.array([k * 12, 0, -8]), (17, 19, 19)) * sst(1, 7, (R.x - c[0]) * k) for k, c in ((k, q[np.argmax(q[:, 0] * k)]) for k, q in ((1, R.lin['cilio_cima_e']), (-1, R.lin['cilio_cima_d'])))), 0, 1); manso(R, np.maximum(.62 * pata, .4 * velho * R.perto((0, R.testa_y - 14, R.nariz[2] - 18), (17, 16, 22))), 1., (0,))   # (what a laugh has left beside an eye is soft: as the clay has it, three cuts of a knife)
    pele1 = (1 - lab) * (1 - .6 * couro); gordo = np.clip(R.perto(R.nariz, (15, 14, 16)) + .6 * sum(R.perto(q + np.array([-q[0] * .3, 0, 6]), (15, 15, 16)) for q in ma) + .5 * R.perto(R.queixo, 16), 0, 1)
    h = pele1 * ((.034 + .016 * velho + .010 * gordo) * ruim(3.3, 81) + (.016 + .012 * velho + .008 * gordo) * ruim(1.5, 82) - rugas(R, H, velho)) + lab * ((.060 + .05 * velho) * (1 - np.abs(riso)) ** 2 + .05 * riso2 * (1 - fundo)); h -= .05 * toco; hp, sp = colo(R, H); h += hp; rel = relevo(R, h); vale = vales(R, rel) * (1 - lab) * (zona != 6) * (1 - .30 * pata)
    ouro = (((.5 + .5 * velho) * alto + .3 * baixo) * (1 - pescoco) + (.35 + .15 * velho) * pescoco) * (1 - orelha) * (1 - t)   # (a thick skin has fat under it: gold over the brow, some on the neck. With melanin and blood alone a flame made it khaki)
    C = cor(np.maximum(m, .02), np.maximum(b, .05), np.maximum(v, 0), pl) * np.exp(-ouro[..., None] * np.array([0, .018, .075], F)) * np.exp(-(sombra + H['tom'] * D['tom'] * (1 + .25 * ruim(1.6, 75)))[..., None] * escuro)
    C *= (1 - fenda[..., None] * LINHA) * (1 - D['canto'][..., None] * COVA) * (1 - (.9 * D['nariz'] * (zona == 4))[..., None] * PREGA) * (1 - D['prega'][..., None] * PREGA) * (1 - ((.45 + .22 * velho) * (1 - .62 * pescoco) * vale)[..., None] * VALE)   # (where the lips meet no light has come: the middle of a mouth's line is the darkest of a face; and the bottom of a line is a small dark brown, with red in it)
    # ---- the matter: the thickness, the oil, the pore, the down, the net, the wet
    oleo = .22 + .52 * testa * (1 - .30 * velho) * (1 - .5 * sst(30, 55, np.abs(R.x))) + .62 * R.perto(R.nariz + [0, 1, 0], (10, 9, 12)) + .30 * R.perto(R.nariz + [0, 22, -12], (8, 15, 16)) + .34 * R.perto(R.queixo, (13, 11, 14)) + .20 * sum(R.perto(q + np.array([-q[0] * .1, 11, 3]), (13, 7, 13)) for q in ma) - .10 * sum(R.perto(q + np.array([(9, -9)[i], -10, -4]), (18, 17, 22)) for i, q in enumerate(ma)) + .10 * sum(R.perto(a + np.array([0, 7, 3]), (13, 5, 12)) for a in meio) + .22 * couro + .08 * ruim(8, 91) + .05 * ruim(3, 92) - .10 * pescoco
    oleo = np.clip(oleo * (.55 + .45 * H['oleo'] / .7), 0, 1) * (1 - .8 * barba * (1 - R.perto(R.queixo, 12))); q3 = sua(zona == 3, 1.3); baixo_l = R.y < np.interp(R.x, R.lin['boca'][:, 0], R.lin['boca'][:, 1]); umido = np.clip(lab * (.72 - .42 * velho) * (.62 + .38 * baixo_l) * (.75 + .25 * riso2) + q3 + .40 * sua(zona == 2, 1.1), 0, 1)
    poro = np.clip(.46 + .62 * R.perto(R.nariz, (13, 16, 16)) + .36 * sum(R.perto(q + np.array([-q[0] * .35, 0, 6]), (13, 13, 15)) for q in ma) + .14 * testa + .20 * velho + .14 * R.perto(R.queixo, 13) - .20 * pescoco - .20 * orelha, 0, 1) * (1 - lab) * (1 - sua((zona == 2) | (zona == 3), 2)) * (1 - .6 * sum(R.perto(a + np.array([0, 0, 2]), (15, 11, 12)) for a in meio).clip(0, 1))
    rede = np.clip(.10 + .22 * velho + (.42 + .28 * velho) * pescoco + (.35 + .25 * velho) * sum(R.perto(a + np.array([0, 0, 2]), (17, 13, 12)) for a in meio) + (.10 + .15 * velho) * testa - .3 * R.perto(R.nariz, 14), 0, 1) * (1 - lab) * (1 - .7 * orelha)
    velo = np.clip(.40 + .60 * sum(R.perto(q + np.array([(14, -14)[i], -14, -14]), (22, 24, 26)) for i, q in enumerate(ma)) + .35 * R.perto(R.boca + [0, 12, 0], (24, 7, 14)), 0, 1) * (1 - lab) * (1 - .75 * barba) * (1 - couro) * (1 - .5 * velho) * (1 - .4 * orelha)
    ceu = oco(R, D) * sp * (1 - .38 * vale * (1 - .6 * pescoco)); ceu = np.clip(ceu * (1 + sum((.05 + .62 * velho + 1.3 * R.cavo) * R.perto(meio[i] + np.array([(-1, 1)[i], 12, -1]), (18, 9, 13)) + .46 * velho * R.perto(meio[i] + np.array([0, -11, 2]), (15, 7, 12)) + .40 * velho * R.perto(meio[i] + np.array([(-13, 13)[i], 2, 3]), (8, 11, 12)) for i in (0, 1))), 0, 1)   # (under a brow and in a bag the form is dark enough by itself: counted twice, the eyes of an old man went out)
    ceu = ceu * (1 - .30 * risca)   # (a parting lies between two banks of hair)
    fina = np.clip(sua(zona == 6, 2.) + .7 * sum(R.perto(a, (6, 7, 7)) for a in R.asa) * (zona != 4), 0, 1); esp = 20 + (np.where(zona == 6, np.minimum(R.esp, 5.5), np.clip(R.esp, 4.5, 20)) - 20) * fina;   # (an ear, the wing of a nose. A lid is as thin, but it lies on its globe: nothing shines through it)
    K = np.sqrt(np.clip(curvatura(R, 4.5), 0, .5) / .5); rub = np.clip((b / H['sangue'] - .55) * .55, 0, 1)
    return camadas(C, rub, rel, K, ceu, esp, oleo, poro, velo, rede, umido, lombo), C


# ------------------------------------------------------------------ the arms and the hands ------------------------------------------------------------------
class Bracos(Rosto):
    """The two arms read from their bakes (bracos.py): the same questions as to a face, and where on a hand a point is — how far to the palm (palma), on a knuckle (no), on a vein (veia), along a finger (ao: 0 its root … 3 its tip)."""
    def __init__(s, pasta, quem):
        z = np.load(os.path.join(pasta, f'assado-braco-{quem}.npz')); s.quem = quem; s.p = z['lugar'].astype(F); s.n = nrm(z['normal'].astype(F)); s.rel = z['relevo'].astype(F); s.zona = z['zona']; s.dedo = z['dedo']; s.braco = z['braco']
        s.ceu, s.cavo, s.curva, s.esp, s.palma, s.no, s.veia, s.ao = (np.nan_to_num(z[k].astype(F)) for k in ('ceu', 'cavo', 'curva', 'esp', 'palma', 'no', 'veia', 'ao_longo')); s.x, s.y, s.z = s.p[..., 0], s.p[..., 1], s.p[..., 2]
        s.du = np.gradient(s.p, axis=1); s.dv = np.gradient(s.p, axis=0); s.passo = np.clip(.5 * (np.linalg.norm(s.du, axis=-1) + np.linalg.norm(s.dv, axis=-1)), .05, 2.5)
        L = s.L = json.load(open(os.path.join(pasta, f'linhas-braco-{quem}.json'))); mm = lambda q: (np.asarray(q, F) - [0, 1.7, 0]) * 1000; s.dentro_da_manga = np.zeros_like(s.x)
        for i, k in enumerate('de'):   # (how far up from the elbow, along the upper arm: what the sleeve hides from the sun)
            o, c = mm(L[k]['juntas']['ombro']), mm(L[k]['juntas']['cotovelo']); u = (o - c) / np.linalg.norm(o - c); s.dentro_da_manga[s.braco == i] = ((s.p - c) @ u)[s.braco == i]


def aperto(R, quem, pasta):
    """How far each point of this arm is from the other's hand (mm), as mao.LUGAR sets the two side by side: a skin that is held goes white round the fingers and a hair redder beside them."""
    import mao; f = os.path.join(pasta, f'assado-braco-{PAR[quem]}.npz'); nome = dict(pai='um', filha='dois')
    if not os.path.exists(f): return np.full(R.x.shape, 99., F)
    z = np.load(f); m = (z['zona'] >= 8); q = z['lugar'].astype(F)[m][::3]; gira = lambda P, a: np.stack([P[..., 0] * np.cos(a) + P[..., 2] * np.sin(a), P[..., 1], P[..., 2] * np.cos(a) - P[..., 0] * np.sin(a)], -1); (x0, a0), (x1, a1) = mao.LUGAR[nome[quem]], mao.LUGAR[nome[PAR[quem]]]
    q = gira(gira(q, a1) + np.array([x1 - x0, 0, 0], F), -a0); d, _ = cKDTree(q).query(R.p.reshape(-1, 3), distance_upper_bound=26., workers=2); return np.where(np.isfinite(d), d, 99.).reshape(R.x.shape).astype(F)


def unhas(R):
    """Where a point lies on its nail: along it from the root to the tip (0 … 1, past 1 the free edge) and across it (mm); and which finger's."""
    ao, tr, qual, perto = np.full(R.x.shape, -9., F), np.zeros_like(R.x), np.full(R.x.shape, -1), np.full(R.x.shape, 13., F)   # (two fingers closed round a mug have their nails a centimetre apart: a point is of the nearer)
    for i, k in enumerate('de'):
        for u in R.L[k]['unhas']:
            c, n, a = np.array(u['c'], F) * 1000 - [0, 1700, 0], np.array(u['n'], F), np.array(u['ao'], F); d = R.p - c; D = np.linalg.norm(d, axis=-1); m = (D < perto) & (R.braco == i) & np.isin(R.zona, (0, 8, 9, 11, 12)) & (R.n @ n > .2); s = d @ a; perto[m] = D[m]; raiz, fim = min(u['da_raiz'], 1.3 * u['da_ponta']) * 1000, u['da_ponta'] * 1000
            ao[m] = ((s + raiz) / (raiz + fim))[m]; tr[m] = (d @ np.cross(n, a))[m]; qual[m] = u['dedo'] + 10 * i
    return ao, tr, qual


def pelos(R, onde, rumo, semente, compr=11.):
    """The hair of a man's arm. Thinner than a point of the picture, so each is only the shade it leaves there: threads that lie along the arm, slantwise to its outer side, thick where `onde` says (hairs a square mm). 0 … 1, how much hair covers a point."""
    r = np.random.default_rng(semente); q, k = R.pontos(onde, semente, .6); P, N = R.p.reshape(-1, 3), R.n.reshape(-1, 3); g = np.flatnonzero((onde > 0).ravel()); T = cKDTree(P[g]); n = len(q); L = compr * r.uniform(.5, 1.2, n); d = rumo[k // R.x.shape[1], k % R.x.shape[1]] + r.normal(0, .15, (n, 3)); torce = r.normal(0, .025, (n, 3)); Q, E = [], []
    for a in np.arange(0, compr * 1.2, .4): j = g[T.query(q, workers=2)[1]]; d = d + torce; d = nrm(d - N[j] * (d * N[j]).sum(-1, keepdims=True)); vivo = a < L; Q.append(q[vivo].copy()); E.append((1 - a / L)[vivo] ** .5); q = P[j] * .4 + q * .6 + d * .4
    Q, E = np.concatenate(Q), np.concatenate(E); d, i = cKDTree(Q).query(P, k=3, distance_upper_bound=1.2, workers=2); E = np.append(E, 0.); return np.clip((E[i] * np.exp(-(np.minimum(d, 9.) / .38) ** 2)).sum(-1) * .6, 0, 1).reshape(R.x.shape).astype(F)


def pinta_bracos(R, H, pasta='', quem=''):
    """The same pictures as a head has, by the same pigments: one person, one skin. The hands and the forearms have had more of the sun, the arm in the sleeve less; the palm has little melanin and more blood; the blood shows at the knuckles and at the ends of the
    fingers, and through the back of the hand the veins, more felt than seen."""
    s = H['semente'] + 400; velho = sst(35, 70, H['idade']); p, zona = R.p, R.zona; r = np.random.default_rng(s); ruim = ruim_de(R, s); sua = lambda a, k=1.2: nd.gaussian_filter(np.asarray(a, F), k)
    lua, unha = sua(zona == 9, .8), sua(zona == 8, .8); un = np.clip(unha + lua, 0, 1); mao_ = np.clip(sua(zona >= 8, 6), 0, 1); palma = sst(.15, .85, R.palma) * mao_; dorso = mao_ * (1 - palma); no = sua(R.no, 4.); veia = sua(R.veia, 1.6); ponta = sst(1.9, 2.9, R.ao) * mao_; fora = 1 - sst(18, 62, R.dentro_da_manga + 5 * ruim(15, 40)); cot = sst(-55, 6, R.dentro_da_manga) * sst(52, 8, R.dentro_da_manga)
    # ---- the blood
    b = (.95 - .177 * velho) * (1 - palma) + 1.32 * palma + (.72 + .10 * velho) * no * (1 - palma) + (.62 - .22 * velho) * ponta * (1 - .4 * palma) + .22 * cot + .35 * sst(.02, .2, R.cavo) * (1 - un)
    b *= 1 + .11 * ruim(17, 1) + (.08 + .02 * velho) * ruim(6, 2) + (.06 + .05 * velho) * ruim(2.3, 3); v = (.05 + .08 * velho) * veia * (1 - palma) + .04 * dorso * (1 - no)
    d = aperto(R, quem, pasta) if quem else np.full(R.x.shape, 99., F); b *= 1 - .50 * sst(5.5, 1., d) + .30 * np.exp(-((d - 11) / 4.5) ** 2); b *= H['sangue']   # (she is really holding him)
    # ---- the melanin
    cima = np.clip(R.n[..., 1] * .6 + .5, 0, 1); m = 1.02 + .355 * fora * (.55 + .45 * cima) + .10 * dorso; m = m * (1 - palma) + palma * (.68 - .06 * velho); m += .14 * H['sol'] * no * (1 - palma) - .10 * ponta * (1 - palma); m *= 1 + (.05 + .04 * velho) * ruim(24, 6) + (.04 + .02 * velho) * ruim(7, 7) + (.03 + .03 * velho) * ruim(2.6, 8); m *= H['melanina']
    if H['sol'] > .4: # (the spots of the sun, on the back of an old hand and up the forearm: a few that one sees, more that one feels)
        onde = fora * (1 - palma) * (1 - un) * (.30 + .70 * mao_) * cima
        for dens, r0, r1, forca, sm in ((.0013, 1.4, 3.1, .46, 11), (.006, .5, 1.3, .34, 12)): q, _ = R.pontos(onde * dens, s + sm); a, i = pintas(R, q, r.uniform(r0, r1, len(q)) * 1.25, .1, 4); m += np.clip(a * (1 + .55 * ruim(1.7, 13)), 0, 1.2) * forca * H['sol'] * r.uniform(.3, 1, max(len(q), 1))[i] * H['melanina']
    # ---- the nails: a clear plate over blood, paler at its moon and past the flesh of the finger; an old one is yellow and ridged
    ao, tr, qual = unhas(R); livre = sst(.86, .95, ao + .03 * np.abs(tr) / 3) * un; bn, mn, vn = (.60 - .20 * velho), (.42 + .48 * velho) * H['melanina'], .05 + .03 * velho; bn = bn * (1 - (.52 - .30 * velho) * lua) * (1 - .72 * livre) * (1 + .10 * ruim(2.5, 45)); mn = mn * (1 - (.38 - .20 * velho) * lua) * (1 + .30 * velho * livre) * (1 + .13 * velho * ruido(np.dstack([tr / 1.1, ao * .5 + qual * 3., 0 * ao]), 1., s + 47)); b = b * (1 - un) + un * bn; m = m * (1 - un) + un * mn; v = v * (1 - un) + un * (vn + .05 * lua)
    cut = sst(1.5, .2, np.abs(R.beira(un > .5))) * (un < .6) * dorso
    # ---- the relief: the unevenness, the veins, the lines of the joints, the ridges of an old nail; the cut
    h = ((.036 + .035 * velho) * ruim(3.3, 81) + (.016 + .024 * velho) * ruim(1.5, 82)) * (1 - un) + (.08 + .16 * velho) * veia * (1 - palma) - .10 * cut; w = ruido(np.dstack([tr / 1.0, ao * .8 + qual * 3., 0 * ao]), 1., s + 46); h += un * ((.004 + .026 * velho) * w - .05 * livre)
    marca = np.zeros_like(R.x)
    if H['corte']: # (a pruning knife, thirty years ago, across the root of the thumb of the hand that held the vine)
        k = H['corte']; J = (np.array(R.L[k]['juntas']['dedos'][0], F) - [0, 1.7, 0]) * 1000; M = {a: np.array(c, F) for a, c in R.L[k]['mao'].items()}; e = nrm(J[2] - J[1]); f = nrm(M['para_as_costas'] + .55 * M['para_o_polegar']); f = nrm(f - e * (f @ e)); g = np.cross(e, f); c = J[1] + .34 * (J[2] - J[1]); q = p - c; u, w = q @ g + 1.2, q @ e - .34 * (q @ g) + .02 * (q @ g) ** 2; m0 = (R.braco == 'de'.index(k)) & (R.n @ f > -.1) & (np.linalg.norm(q, axis=-1) < 24)
        larg = .75 * sst(11.5, 5, np.abs(u)) + .12; marca = np.exp(-(w / larg) ** 2) * sst(12, 9.5, np.abs(u)) * m0; h -= .11 * marca; h += .07 * np.exp(-((np.abs(w) - 1.5) / .55) ** 2) * sst(12, 8, np.abs(u)) * m0
    b = b * (1 - .72 * marca); m = m * (1 - .62 * marca); rel = relevo(R, h); vale = vales(R, rel) * (1 - un)
    C = cor(np.maximum(m, .02), np.maximum(b, .05), np.maximum(v, 0), np.zeros_like(R.x)) * (1 - (.6 + .4 * velho) * vale[..., None] * VALE) * (1 - (.30 + .30 * velho) * cut[..., None] * VALE) * np.exp(-(velho * un * (1 + .6 * livre))[..., None] * np.array([.03, .07, .17], F))   # (the horn of an old nail is yellow of itself)
    if H['barba']: # (a man's: the forearm's outer side, a few on the back of the hand)
        lado = np.zeros_like(R.x); rumo = np.zeros_like(R.p)
        for i, k in enumerate('de'): J = {a: (np.array(R.L[k]['juntas'][a], F) - [0, 1.7, 0]) * 1000 for a in ('cotovelo', 'pulso')}; c = np.array(R.L[k]['mao']['para_as_costas'], F); m = R.braco == i; e = nrm(J['pulso'] - J['cotovelo']); lado[m] = (R.n @ c)[m]; rumo[m] = e + .35 * np.cross(e, c) * (1 if k == 'e' else -1)
        pel = pelos(R, sst(-.35, .45, lado) * (1 - un) * (.14 * (1 - mao_) * (1 - .55 * sst(0, 40, R.dentro_da_manga)) + .035 * dorso * (1 - ponta) * (1 - no)), rumo, s + 15); C *= np.exp(-(.36 * pel)[..., None] * np.array(H['pelo'], F))
    # ---- the matter. The pads of a thumb and a first finger that have spun wool since childhood are polished
    dedo = R.dedo; fia = (np.isin(dedo, (1, 2)) * ponta * palma) * (1 - velho) * (R.braco == 0); oleo = np.clip(.26 + .10 * palma + .06 * no - .16 * velho * (1 - palma) + .10 * veia + .08 * ruim(8, 91) + .05 * ruim(3, 92) + .45 * fia + .30 * marca, 0, 1) * (.55 + .45 * H['oleo'] / .7) * (1 - un) + un * (.85 - .35 * velho)
    poro = np.clip(.40 + .22 * velho - .28 * palma + (.10 + .20 * velho) * (1 - mao_), 0, 1) * (1 - un) * (1 - marca); rede = np.clip(.45 + .30 * velho + .25 * dorso + .25 * no - .35 * palma - .4 * fia, 0, 1) * (1 - un) * (1 - .9 * marca); umido = un * (.66 - .40 * velho) * (1 - .3 * livre) + .35 * fia; velo = np.clip((.60 + .35 * velho) * fora * (1 - palma) * (1 - .75 * mao_), 0, 1)
    ceu = np.clip(R.ceu * (1 - .45 * R.cavo) * (1 - .40 * vale) * (1 - .30 * cut), 0, 1); ceu = np.maximum(ceu, .44 * np.clip(sua(nd.maximum_filter(zona >= 8, 33), 5), 0, 1) * (1 - .8 * palma))   # (between two fingers the light comes through the flesh of both: the web belongs to neither of them (its zone is nought), and black it was a hole cut with scissors)
    K = np.sqrt(np.clip(curvatura(R, 3.), 0, .5) / .5); rub = np.clip((b / H['sangue'] - .55) * .55, 0, 1) * mao_
    return camadas(C, rub, rel, K, ceu, R.esp + 6 * un, oleo, poro, velo, rede, umido), C


# ------------------------------------------------------------------ the grain: two small pictures for everybody, that repeat ------------------------------------------------------------------
def tijolo(h, mm, fundo, var):
    """A height that repeats, as a picture: x, y the relief; z how deep; w a slow unevenness."""
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mm), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * mm); N = nrm(np.dstack([-gx, -gy, np.ones_like(h)])); return np.clip(np.round(np.dstack([N[..., 0] * .5 + .5, N[..., 1] * .5 + .5, np.clip(-h / fundo, 0, 1), var]) * 255), 0, 255).astype(np.uint8)


def espalha(r, n, d, w):
    """Darts on a torus w wide: n of them, none nearer than d to another."""
    q = np.zeros((0, 2))
    for _ in range(40):
        q2 = np.vstack([q, r.uniform(0, w, (n, 2))]); t = cKDTree(q2, boxsize=w); mau = {max(a, b) for a, b in t.query_pairs(d)}; q = np.delete(q2, sorted(mau), 0)
        if len(q) >= n: break
    return q[:n]


def poro(lado=512, semente=7):
    """47 mm of a cheek: the pores (pits of every size, never in rows) in the net of fine lines that joins them."""
    r = np.random.default_rng(semente); w = 47.; mm = w / lado; Y, X = np.mgrid[0:lado, 0:lado]; g = np.stack([X, Y], -1).reshape(-1, 2) * mm + mm / 2; B = lambda a, s: nd.gaussian_filter(a, s, mode='wrap')
    q = espalha(r, 1500, .78, w); rr = r.gamma(6, .032, len(q)) + .05; f = r.uniform(.35, 1, len(q)); d, i = cKDTree(q, boxsize=w).query(g, k=2); h = -.075 * f[i[:, 0]] * np.exp(-(d[:, 0] / (rr[i[:, 0]] * 1.15)) ** 2)
    for n, dd, a in ((2600, .55, .022), (9000, .28, .012)): q2 = espalha(r, n, dd, w); d2, _ = cKDTree(q2, boxsize=w).query(g, k=2); h = h - a * np.exp(-((d2[:, 1] - d2[:, 0]) / (dd * .22)) ** 2)
    f = B(r.normal(size=(lado, lado)), 9); f /= np.abs(f).max(); f2 = B(r.normal(size=(lado, lado)), 3); f2 /= np.abs(f2).max(); h = B(h.reshape(lado, lado), .55) + .012 * f2; return tijolo(h, mm, .09, f * .35 + f2 * .3 + .5)


def rede(lado=512, semente=11):
    """47 mm of the back of a hand, or of a neck: the net of lines the skin folds along — small fields longer one way than the other, each line of its own depth and many of them hardly there (all as deep, they were the crackle of a glaze) —, and over
    it a few long ones that cross it aslant."""
    r = np.random.default_rng(semente); w = 47.; mm = w / lado; Y, X = np.mgrid[0:lado, 0:lado]; B = lambda s: (lambda f: f / f.std())(nd.gaussian_filter(r.normal(size=(lado, lado)), s / mm, mode='wrap')); h = np.zeros((lado, lado)); torto = [B(1.1) * .16 + B(3.) * .35 for _ in (0, 1)]
    for n, dd, a, larg, longe in ((560, 1.25, .050, .12, 1.7), (2100, .66, .022, .15, 1.4), (6200, .38, .008, .20, 1.)):
        q2 = espalha(r, n, dd, w) / (longe, 1); g = np.stack([(X * mm + torto[0]) % w / longe, (Y * mm + torto[1]) % w], -1).reshape(-1, 2); d, i = cKDTree(q2 % (w / longe, w), boxsize=(w / longe, w)).query(g, k=2); u, v = np.sort(i, 1).T; seu = np.modf(np.sin(u * 12.9898 + v * 78.233) * 43758.5453)[0] % 1; e = d[:, 1] - d[:, 0]
        h -= (a * (.10 + 1.0 * seu ** 1.5) * np.exp(-(e / (dd * larg)) ** 2) - .22 * a * np.minimum(e / dd, 1)).reshape(lado, lado) * np.clip(.8 + .3 * B(4.), .2, 1.4)
    for kx, ky in ((14, 9), (13, -10)):   # (so many times across and up the picture, so that it closes upon itself)
        f = kx * X / lado + ky * Y / lado + .55 * B(3.) + .14 * B(1.); d = np.abs(f - np.round(f)) * w / np.hypot(kx, ky); h -= .030 * np.exp(-(d / .17) ** 2) * np.clip(.20 + .5 * B(2.2), 0, 1.2)
    f, f2 = B(4.), B(1.); h = nd.gaussian_filter(h, .6, mode='wrap') + .004 * f2; return tijolo(h - np.percentile(h, 85), mm, .08, np.clip(f * .11 + f2 * .09 + .5, 0, 1))


# (a picture of four channels goes as two of three, whole and without loss: a browser spoils the colour under a clear alpha)
def rgb(a):
    o = io.BytesIO(); Image.fromarray(a, 'RGB').save(o, 'WEBP', lossless=True, quality=20, method=1); return 'data:image/webp;base64,' + base64.b64encode(o.getvalue()).decode()


def escreve(arq, nome, d): open(arq + '.t', 'w').write(f'window.__GP.pacote({json.dumps(nome)}, {json.dumps(d)});\n'); os.replace(arq + '.t', arq)


def faz(assados, saida, quem, ver=False, so=''):
    sr = lambda c: np.round(255 * np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)).astype(int)
    def poe(nome, chave, T, C):
        A = np.concatenate(T, -1); escreve(os.path.join(saida, f'{nome}-{quem}.js'), f'{chave}:{quem}', dict(lado=LADO, f=[rgb(A[..., i:i + 3].copy()) for i in range(0, 15, 3)]))
        if ver: c = lambda a: np.dstack([a] * 3); Image.fromarray(np.vstack([np.hstack([np.clip(sr(C), 0, 255).astype(np.uint8), np.dstack([T[1][..., :2], np.full_like(T[1][..., 0], 255)])]), np.hstack([T[2][..., :3], c(T[1][..., 2])])])).save(os.path.join(saida, f'ver-{nome}-{quem}.png'))
    if so != 'bracos':
        t = time.time(); R = Rosto(assados, quem); T, C = pinta(R, GENTE[quem]); poe('pele-fig', 'pelefig', T, C); q = R.zona == 0
        print(f'{quem}: {time.time() - t:.0f} s; a pele quieta', sr(C[q].mean(0)), 'a maçã', sr(C[np.unravel_index(np.argmin(((R.p - R.pousa(43, -32)) ** 2).sum(-1)), q.shape)]), 'o lábio', sr(C[R.zona == 1].mean(0)), flush=True)
    if not os.path.exists(os.path.join(assados, f'assado-braco-{quem}.npz')): return   # (a table with no arms yet)
    t = time.time(); R = Bracos(assados, quem); T, C = pinta_bracos(R, GENTE[quem], assados, quem); poe('pele-fig-braco', 'pelefigbraco', T, C); z = R.zona
    print(f'{quem}, os braços: {time.time() - t:.0f} s; o antebraço', sr(C[(z == 0) & (R.dentro_da_manga < 0)].mean(0)), 'as costas da mão', sr(C[z == 11].mean(0)), 'a palma', sr(C[z == 10].mean(0)), 'a unha', sr(C[z == 8].mean(0)), flush=True)


if __name__ == '__main__':
    A, S, *Q = sys.argv[1:]; os.makedirs(S, exist_ok=True); ver, so = 'ver' in Q, 'bracos' if 'bracos' in Q else ''; Q = [q for q in Q if q in GENTE] or list(GENTE)
    if not os.path.exists(os.path.join(S, 'pele-poro.js')) or 'poro' in sys.argv: P, N = ([rgb(q[..., :3].copy()), rgb(np.dstack([q[..., 3]] * 3))] for q in (poro(), rede())); escreve(os.path.join(S, 'pele-poro.js'), 'peleporo', dict(lado=512, f=P, r=N))
    for q in Q: faz(A, S, q, ver, so)
