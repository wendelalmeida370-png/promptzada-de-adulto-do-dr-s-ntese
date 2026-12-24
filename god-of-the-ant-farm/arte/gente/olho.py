# olho: what of the eye is made before the game — the figure of the iris, the figure of the white, and the line of the lids it lies between.
#   python arte/gente/olho.py PASTA [pai|filha] [--folha]      reads PASTA/pele-<quem>.js, PASTA/linhas-<quem>.json and PASTA/gaiola.npz (malha.py wrote them)
#                                                              and writes PASTA/olho-<quem>.js (≈ 0.6 MB); --folha: PASTA/olho-folha.png, the figures to look at
# The globe itself, the cornea, the light in them and the wet are prova/olho.js: here only what a painter does with a brush. Nothing drawn from a
# photograph: the iris is what an iris is — threads of tissue hung between the edge of the pupil and the root, over a dark ground; where they part
# there are the dark lozenges; two thirds of them stop at a wavy crest, a third of the way out, and the light gathers on that crest.
import base64, io, json, os, sys, time
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * t
LADO = 512; PUP = .30      # the side of a figure; where the edge of the pupil lies in it (the shader opens and closes the pupil by pulling the threads)

# A person's eye. Colours are of paint (linear light, 0 to 1); lengths in millimetres.
#   fundo — what is seen between the threads —, fora, dentro — the threads of the outer and of the inner ring —, claro — the crest —, aro — the dark rim
PESSOAS = {
    'pai': dict(semente=62, fundo=(.030, .021, .014), fora=(.088, .070, .053), dentro=(.108, .064, .034), claro=(.160, .122, .082), aro=(.020, .018, .017), crista=.47, fios=.85, criptas=7, sulcos=.8,
                branco=(.500, .408, .320), canto=(.45, .25, .195), veias=1.25, ambar=1.0, arco=.42, pupila=.86, iris=6.05, olhar=(.6, -.9)),
    'filha': dict(semente=30, fundo=(.030, .018, .010), fora=(.098, .067, .036), dentro=(.170, .084, .034), claro=(.255, .156, .078), aro=(.014, .011, .009), crista=.50, fios=1., criptas=6, sulcos=.45,
                  branco=(.585, .500, .432), canto=(.51, .305, .255), veias=1.0, ambar=.35, arco=0., pupila=1., iris=6.15, olhar=(-.4, -1.0)),
}


# ------------------------------------------------------------------ the iris ------------------------------------------------------------------
def iris(D):
    """→ (colour, height), LADO × LADO: drawn unrolled — a row a turn, a column a step out — and rolled up at the end."""
    g = np.random.default_rng(D['semente']); A, R = 2048, 384; r = np.linspace(0, 1, R)[None]; a = np.arange(A)[:, None] / A * 2 * np.pi  # (r: 0 the pupil's edge, 1 the root)
    onda = lambda n, amp, r0: sum(amp / k ** .8 * np.cos(k * a[:, 0] + g.uniform(0, 7)) for k in range(r0, r0 + n)) if n else 0
    dente = np.abs(np.sin(9.5 * a[:, 0] + 1.6 * np.sin(3 * a[:, 0] + 1) + g.uniform(0, 7))) ** .7; crista = (D['crista'] * .62 + onda(7, .045, 2) + onda(8, .016, 11) + .035 * (dente - .6))[:, None]   # the wavy crest: arches that meet in points
    cr = lambda x: np.interp(x % (2 * np.pi), a[:, 0], crista[:, 0])
    # the lozenges, just out of the crest: the threads part round them and close again
    furos = [(x, cr(x) + g.uniform(.09, .30), g.uniform(.012, .055), g.uniform(.05, .17)) for x in ((i + g.uniform(-.4, .4)) / D['criptas'] * 2 * np.pi for i in range(D['criptas']))]
    alt = np.zeros((A, R)); quem = np.zeros((A, R)); col = np.arange(A)[:, None]
    def fio(a0, r0, r1, larg, forca, torce, cor):
        """One thread: a soft ridge that wanders, thins at its ends and lies over what is under it."""
        k = np.arange(int(r0 * (R - 1)), int(r1 * (R - 1)) + 1); t = (k - k[0]) / max(len(k) - 1, 1); c = a0 + torce[0] * np.sin(t * 3.1 * torce[2] + torce[3]) + torce[1] * (t - .5); rr = k / (R - 1)
        for x, rc, la, lr in furos: dx = (c - x + np.pi) % (2 * np.pi) - np.pi; c = c + np.where(dx < 0, -1, 1) * la * np.exp(-((rr - rc) / lr) ** 2) * np.exp(-(dx / (2.4 * la)) ** 2)
        c = c / (2 * np.pi) * A
        w = larg * (1 + .45 * t) * A / (2 * np.pi) / 60; h = forca * np.sin(np.pi * np.clip(t * .92 + .06, 0, 1)) ** .45; n = int(w.max() * 2.6) + 2; o = np.arange(-n, n + 1)[:, None]
        q = (np.floor(c)[None].astype(int) + o); d = (q - c[None]) / w[None]; v = h[None] * np.exp(-d * d); q %= A; kk = np.broadcast_to(k[None], q.shape); m = v > alt[q, kk] + .02
        quem[q[m], kk[m]] = cor; alt[q, kk] = np.maximum(alt[q, kk], v)
    # behind, a fine nap; then the threads of the outer ring in bundles that part and meet; then the straight ones round the pupil
    n = int(520 * D['fios'])
    for i in range(n): fio(g.uniform(0, 7), g.uniform(.25, .5), g.uniform(.8, 1.), g.uniform(.35, .6), g.uniform(.25, .5), (g.normal(0, .012), g.normal(0, .03), 1, g.uniform(0, 6)), g.uniform(0, 1))
    n = int(150 * D['fios'])
    for i in range(n):
        a0 = (i + g.uniform(-.45, .45)) / n * 2 * np.pi; f = g.uniform(.6, 1.)
        for s in (-1, 1): fio(a0 + s * .004, cr(a0) - .04, g.uniform(.90, 1.), g.uniform(.55, 1.05), f, (s * g.uniform(.006, .02), g.normal(0, .02), g.choice([1, 1, 2]), 0), g.uniform(0, 1))
    n = int(230 * D['fios'])
    for i in range(n): a0 = (i + g.uniform(-.4, .4)) / n * 2 * np.pi; fio(a0, 0., cr(a0) + g.uniform(-.05, .03), g.uniform(.45, .75), g.uniform(.45, .85), (g.normal(0, .004), g.normal(0, .01), 1, 0), 2 + g.uniform(0, 1))
    furo = np.zeros((A, R))
    for x, rc, la, lr in furos: da = (a - x + np.pi) % (2 * np.pi) - np.pi; q = np.abs(da / la) * 1. + ((r - rc) / lr) ** 2; furo = np.maximum(furo, sst(1.15, .35, q))
    forte = gaussian_filter1d(np.concatenate([g.normal(0, 1, (A, 1))] * 3), 26, axis=0)[A:2 * A]; forte = np.clip(.52 + .42 * forte / forte.std(), .05, 1.15)
    alt = alt * (1 - .85 * furo); topo = np.exp(-((r - crista) / .022) ** 2) * forte; alt = np.maximum(alt, .82 * topo * (1 - furo))
    # the rings the pupil leaves when it opens; the root falls away; the ruff at the pupil's edge
    for c in (.70, .80, .885): alt = alt * (1 - .30 * D['sulcos'] * np.exp(-((r - c - .012 * np.sin(a * 2 + 9 * c) - .008 * np.sin(5 * a + c * 40)) / .012) ** 2) * (.4 + .6 * np.cos(a * 1.5 + 11 * c) ** 2))
    alt = gaussian_filter(np.concatenate([alt] * 3), (1.2, .8))[A:2 * A]; alt *= 1 - .7 * sst(.90, 1., r); alt = np.maximum(alt, .75 * sst(.030, .008, r) * (.7 + .3 * np.cos(a * 61)))
    C = lambda k: np.array(D[k])[None, None]; dentro = sst(.04, -.05, r - crista) * 1.; manchado = gaussian_filter(np.concatenate([g.normal(0, 1, (A, R))] * 3), (90, 40))[A:2 * A]; manchado /= manchado.std()
    dentro = np.clip(dentro + .55 * sst(.32, .0, r - crista + .05 * manchado) * (1 - dentro), 0, 1); fio_ = mix(C('fora'), C('dentro'), dentro[..., None]); fio_ = fio_ * (1 + .26 * (quem % 1 - .5) + .20 * np.clip(manchado, -1.5, 1.5))[..., None]
    luz = np.clip(alt, 0, 1)[..., None]; cor = mix(C('fundo') * (1 + 1.2 * dentro[..., None]), fio_, luz ** .8); cor = mix(cor, C('claro'), (.55 * sst(.62, 1., alt) * np.exp(-((r - crista) / .16) ** 2))[..., None])
    # the rim: wide, soft and not even — it is the root seen through the cloudy edge of the cornea
    aro = sst(.66 + .03 * np.sin(a * 2 + 1) + .015 * np.sin(a * 7), .97, r)[..., None]; cor = mix(cor, C('aro') + .12 * cor, .95 * aro); cor = mix(cor, np.array([.020, .011, .007]), sst(.028, .004, r)[..., None])
    # rolled up
    y, x = np.mgrid[0:LADO * 2, 0:LADO * 2]; x = (x + .5) / LADO - 1; y = (y + .5) / LADO - 1; q = np.hypot(x, y) / .96; th = (np.arctan2(y, x) % (2 * np.pi)) / (2 * np.pi) * A; k = np.clip((q - PUP) / (1 - PUP), 0, 1) * (R - 1)
    pega = lambda m: map_coordinates(np.concatenate([m, m[:2]]), [th.ravel(), k.ravel()], order=1).reshape(q.shape); red = lambda m: m.reshape(LADO, 2, LADO, 2, *m.shape[2:]).mean((1, 3))
    return red(np.stack([pega(cor[..., i]) for i in range(3)], -1)), red(pega(alt))


# ------------------------------------------------------------------ the white ------------------------------------------------------------------
def branco(D):
    """→ LADO × LADO × 3: R the veins, G the amber and the blotches, B the unevenness of the wet. The middle is the pupil, the edge 80 degrees off it (a globe unrolled by the angle)."""
    g = np.random.default_rng(D['semente'] + 7); L = LADO * 2; im = np.zeros((L, L)); cx = L / 2; esc = cx / 80.
    def risca(p, w, f):
        n = Image.new('L', (L, L), 0); d = ImageDraw.Draw(n)
        for i in range(len(p) - 1): d.line([tuple(p[i]), tuple(p[i + 1])], fill=int(255 * f * (1 - .5 * i / len(p))), width=max(1, int(round(w * (1 - .6 * i / len(p))))))
        return np.asarray(n, float) / 255
    def veia(ang, r0, passo, w, f, fundo=0):
        nonlocal im
        # it comes from the back of the globe toward the iris, winding, and stops short of it; on the way it forks
        p, a, r, b = [], ang, r0, 0.; torto = 0.
        while r > 29 + g.uniform(0, 7) and len(p) < 90:
            p.append((cx + np.cos(a) * r * esc, cx + np.sin(a) * r * esc)); torto = .80 * torto + g.normal(0, .34); r -= passo * (.75 + .25 * np.cos(torto)); a += np.sin(torto) * passo / r * 1.15
            if fundo < 3 and g.uniform() < .085 and len(p) > 3: veia(a + g.normal(0, .02), r, passo * .85, w * .66, f * .72, fundo + 1)
        if len(p) > 3: im = np.maximum(im, risca(p, w, f))
    for lado in (0, np.pi):  # (most of them in the two corners, few above and below)
        for i in range(9): veia(lado + g.normal(0, .42), g.uniform(66, 82), 1.7, g.uniform(1.6, 4.2), g.uniform(.45, 1.))
    for i in range(7): veia(g.uniform(0, 7), g.uniform(60, 80), 1.6, 1.6, g.uniform(.25, .5))
    y, x = np.mgrid[0:L, 0:L]; x = (x - cx) / esc; y = (y - cx) / esc; q = np.hypot(x, y); nuv = lambda s: (lambda m: m / m.std())(gaussian_filter(g.normal(0, 1, (L, L)), s, mode='wrap'))
    v = .62 * im + .75 * gaussian_filter(im, 2.2) + 1.1 * gaussian_filter(im, 9); rosa = .5 + .5 * nuv(38); amb = sst(26, 44, q) * (.45 + .3 * nuv(30)) + .55 * np.exp(-(((np.abs(x) - 33) / 6.5) ** 2 + (y / 6.) ** 2)) * (.8 + .2 * nuv(7)); molhado = .5 + .13 * nuv(26) + .05 * nuv(9)
    o = np.clip(np.stack([v * .8 + .05 * rosa, np.clip(amb, 0, 1), molhado], -1), 0, 1); return o.reshape(LADO, 2, LADO, 2, 3).mean((1, 3))


# ------------------------------------------------------------------ the lids ------------------------------------------------------------------
def abre(arq):
    t = open(arq).read(); return json.JSONDecoder().raw_decode(t[t.index('{'):])[0]


def palpebras(pasta, quem):
    """The five rings of the skin round each opening, as numbers of points of the mesh — the row of the lashes, the middle of the edge, the one on the globe, and the two
    behind it: the game reads there where the lids are, at every moment and of whatever clay (the net is one for every head), and lays the tear and the corners on them."""
    d = abre(os.path.join(pasta, f'pele-{quem}.js')); L = json.load(open(os.path.join(pasta, f'linhas-{quem}.json'))); z = np.load(os.path.join(pasta, 'gaiola.npz'), allow_pickle=True); dono = z['dono']; b = lambda s, t: np.frombuffer(base64.b64decode(s), t); n = d['nv']; cx = np.array(d['caixa']); V = cx[:3] + b(d['v'], '<u2').reshape(-1, 3) * (cx[3:] - cx[:3]) / 65535
    um = np.full(dono.max() + 1, -1); um[dono[::-1]] = np.arange(n)[::-1]; P = V[um]; S = {}
    for s in 'ed':
        c = np.array(d['olho'][s]['c']); cima, baixo = (np.array(L[f'cilio_{k}_{s}']['p']) for k in ('cima', 'baixo')); alvo = np.concatenate([baixo, cima[::-1]]); i8 = np.array([np.argmin(((P - p) ** 2).sum(1)) for p in alvo]); erro = np.sqrt(((P[i8] - alvo) ** 2).sum(1)).max(); assert erro < 2e-5, f'the row of the lashes is not in the mesh ({erro * 1000:.2f} mm)'
        # (the cage numbers each ring of an opening after the one before, forty-eight a turn: said, and then checked by the distances to the globe)
        aneis = [i8 + 48 * k for k in range(5)]; raio = [np.linalg.norm(P[a] - c, axis=1)[9:16].mean() * 1000 for a in aneis]; assert np.ptp(i8) == 47 and raio[0] - .5 > raio[1] > raio[2] + .5 > raio[3] + .5, f'the rings of the lid are not where they were: {raio}'
        # (the third ring is the one that lies on the globe: on the upper lid it must, or the numbers are another ring's; the lower one may stand off it, and then it is said — a gap is the mesh's to close)
        vao = np.linalg.norm(P[aneis[2]] - c, axis=1) * 1000 - d['olho'][s]['r'] * 1000; assert abs(np.sort(vao[len(baixo):])[:6].mean()) < .25, f'the third ring is not on the globe: {vao.round(2)}'
        if (m := vao[9:16].mean()) > .15: print(f'ATENÇÃO {quem} {s}: a pálpebra de baixo está a {m:.2f} mm do globo no meio (era até 0,15)')
        S[s] = [[int(x) for x in um[a]] for a in aneis]
    return dict(aneis=S, nb=len(baixo))


def png(m, srgb=0):
    m = np.clip(m, 0, 1); c = m[..., :3]
    if srgb: c = np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
    m = np.concatenate([c, m[..., 3:]], -1); b = io.BytesIO(); Image.fromarray(np.round(m * 255).astype('u1')).save(b, 'PNG', optimize=True); return b.getvalue()


def main(pasta, quem=None, folha=False):
    F = []
    for q in [quem] if quem else list(PESSOAS):
        t0 = time.time(); D = PESSOAS[q]; c, h = iris(D); b = branco(D); url = lambda x: 'data:image/png;base64,' + base64.b64encode(x).decode()
        a = dict(iris=url(png(np.concatenate([c, .12 + .88 * h[..., None]], -1), 1)), branca=url(png(b)), pup=PUP, **palpebras(pasta, q), **{k: D[k] for k in ('branco', 'canto', 'veias', 'ambar', 'arco', 'pupila', 'olhar')}, iris_r=D['iris']); s = f'window.__GP.pacote({json.dumps("olho:" + q)}, {json.dumps(a)});\n'
        p = os.path.join(pasta, f'olho-{q}.js'); open(p + '.t', 'w').write(s); os.replace(p + '.t', p); print(f'{p}: {len(s) / 1e6:.2f} MB, {time.time() - t0:.1f} s'); F.append(np.concatenate([np.asarray(Image.open(io.BytesIO(png(c * 2.2, 1)))), np.asarray(Image.open(io.BytesIO(png(np.repeat(h[..., None], 3, -1))))), np.asarray(Image.open(io.BytesIO(png(b))))], 1))
    if folha: Image.fromarray(np.concatenate(F, 0)).save(os.path.join(pasta, 'olho-folha.png'))


if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if not x.startswith('--')]; main(A[0], A[1] if len(A) > 1 else None, '--folha' in sys.argv)
