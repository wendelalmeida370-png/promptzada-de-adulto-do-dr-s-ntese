"""filme: the horse seen to move. The frames come from passo.js, the skin from pele.py, the light from barro.py.
    VENV/bin/python arte/gente/cavalo/filme.py PASTA_DO_MODELO SAIDA [passo trote galope rastro parado volta] [fotos=1] [filmes=1] [modelo=pagina]
passo.jpg, trote.jpg, galope.jpg: twelve moments of one stride on one ground line. rastro.png: the bones of a leg each twenty-fourth of a second, one over the other, as Marey drew them.
passo, trote, galope.mp4: from the side the mane falls on, the eye going along; volta.mp4: at the trot, the eye going round; parado.mp4: four seconds at rest."""
import math, os, sys, time
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import barro, cavalo as C, pele as P
from PIL import Image, ImageDraw
VEL = dict(passo=1.7, trote=3.6, galope=11.); IDX = P.IDX; LEG = dict(passo='passo  1,7 m/s', trote='trote  3,6 m/s', galope='galope  11 m/s')


def _raso(nome, D, R, antes=barro.luz):
    """One light more for the studio: the lamp high and to the side, low fill, so that each mass throws its own small shadow and is seen to work."""
    if nome != 'picadeiro': return antes(nome, D, R)
    L = D @ R.T; dw = 4 * math.pi / len(D); y = D[:, 1]; de = lambda az, el: np.array([math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el))]); k = de(-74, 46); c = (2.15, 2.03, 1.86)
    return barro._disco(L, k, 21, c) + (.050 + .062 * np.maximum(y, 0))[:, None] * np.array([.90, 1., 1.14]) * dw + barro._disco(L, de(96, 26), 16, (.40, .46, .56)), R.T @ k, c
barro.luz = _raso; barro.FUNDO['picadeiro'] = ((.105, .112, .125), (.040, .040, .042)); LUZ = 'picadeiro'


def terra(w, z0=-3.2, z1=3.4, x0=-2.2, x1=2.2, passo=.03, roda=0):
    """The ground that goes by under the eye: it keeps its own grain and its own small stones, so that a hoof that slid would be seen. w: the way gone; roda: a round ring of that radius."""
    k0 = math.floor((w + z0) / passo); z = (np.arange(int((z1 - z0) / passo) + 2) + k0) * passo; g = barro.chao(x0, x1, 0, 1, passo); x = np.unique(g['v'][:, 0]); X, Z = np.meshgrid(x, z); v = np.stack([X.ravel(), 0 * X.ravel(), Z.ravel() - w], 1); n = len(x); i = (np.arange(len(z) - 1)[:, None] * n + np.arange(n - 1)).ravel()
    a, b = np.round(X / passo).astype(np.int64).ravel(), np.round(Z / passo).astype(np.int64).ravel(); h = lambda s, e: _acaso((a // e) * 73856093 ^ (b // e) * 19349663 ^ s * 83492791); r = .5 * h(1, 1) + .3 * h(2, 3) + .2 * h(3, 8); marca = (h(4, 1) > .985) * 1.; c = np.array([.150, .128, .108]) * (.80 + .34 * r + .55 * marca * h(5, 1))[:, None]
    f = np.stack([i, i + n, i + n + 1, i + 1], 1)
    if roda: d = np.hypot(v[:, 0], v[:, 2]); f = f[(d[f] < roda).any(1)]; e = np.minimum(1, roda / np.maximum(d, 1e-6)); v[:, 0] *= e; v[:, 2] *= e; c *= (1 - .45 * np.clip((d - roda + .06) / .05, 0, 1))[:, None]
    return dict(v=v, f=f, n=np.tile([0., 1, 0], (len(v), 1)), c=c, k=np.full(len(v), .95))
def _acaso(x): x = (x ^ (x >> 13)) * 1274126177 & 0x7fffffff; x = (x ^ (x >> 16)) * 668265263 & 0x7fffffff; return ((x ^ (x >> 15)) & 0xffffff) / 0xffffff


def veste(m, q, i, z0=None):
    """The horse of frame i, brought back to the eye: z0 the way that is kept in the middle."""
    t = q['t'][i].copy(); t[:, 2] -= q['w'][i] if z0 is None else z0; r = P.veste(m, q['R'][i], t, q['ajuste'][i]); c = r['c'].copy(); c[:m['partes'][0]] *= (.84, .77, .69); c[m['partes'].sum():] *= (.50, .44, .40); return dict(r, c=c)  # (a warmer clay than the studio's, and the hair darker: the mass of the neck is read through it)


def fases(m, nome, saida, tmp, n=12, w=740, h=600):
    v = VEL[nome]; q = P.quadros(os.path.join(tmp, nome + '.f32'), v=v, n=2, fps=1); S = q['passada']; q = P.quadros(os.path.join(tmp, nome + '.f32'), v=v, n=n, fps=n * v / S); im = Image.new('RGB', (w * n, h)); L = []; g = barro.chao(-1.9, 1.6, -2.2, 2.2, .025, cor=(.150, .128, .108))
    for i in range(n): L.append(barro.Cena([veste(m, q, i), g], 160, 800).foto(-90, 2.2, LUZ, w, h, alvo=(0, 1.02, .06), campo=2.52 if nome == 'galope' else 2.36, fov=7))
    for i, a in enumerate(L): im.paste(a, (i * w, 0)); barro._escreve(im, (i * w + 12, 10), ('%.2f' % (i / n)).replace('.', ','), tam=16)
    im.save(saida, quality=91); g2 = Image.new('RGB', (w * 4, h * 3)); [g2.paste(a, (i % 4 * w, i // 4 * h)) for i, a in enumerate(L)]; return g2


def filma(m, nome, saida, tmp, seg=None, w=1280, h=720, fps=24):
    v = VEL[nome]; n = int((seg or max(2.2, 2.2 * {'passo': 1.69, 'trote': 2.52, 'galope': 5.6}[nome] / v)) * fps); q = P.quadros(os.path.join(tmp, nome + 'f.f32'), v=v, n=n, fps=fps)
    return barro.filme(saida, lambda i: [veste(m, q, i), terra(q['w'][i], -2.9, 3.1)], n, fps, w, h, 96, 560, giro=-90, alto=5, nome=LUZ, alvo=(0, .98, .20), campo=2.45, fov=14, legenda=LEG[nome])


def volta(m, saida, tmp, seg=5.6, w=1280, h=720, fps=24):
    n = int(seg * fps); q = P.quadros(os.path.join(tmp, 'volta.f32'), v=3.6, n=n, fps=fps)
    return barro.filme(saida, lambda i: [veste(m, q, i), terra(q['w'][i], -3.3, 3.3, -3.3, 3.3, .04, 3.2)], n, fps, w, h, 96, 600, foto=lambda i: dict(giro=-40 - 360 * i / n, alto=9 + 5 * math.sin(2 * math.pi * i / n), nome=LUZ, alvo=(0, .98, .12), campo=2.7, fov=22))


def parado(m, saida, tmp, seg=4.5, w=1280, h=720, fps=24, desde=13.3):
    n0 = int(desde * fps); n = int(seg * fps); q = P.quadros(os.path.join(tmp, 'parado.f32'), v=0, n=n0 + n, fps=fps)
    return barro.filme(saida, lambda i: [veste(m, q, n0 + i), terra(q['w'][0], -3.3, 3.3, -3.3, 3.3, .04, 3.2)], n, fps, w, h, 96, 560, giro=-62, alto=6, nome=LUZ, alvo=(0, 1.0, .18), campo=2.5, fov=18)


# ---------------------------------------------------------------- Marey's trace
def _p(q, i, b, p): return q['R'][i, IDX[b]] @ np.asarray(p, float) + q['t'][i, IDX[b]]
def rastro(saida, tmp, E=300, fps=24):
    """The near legs' sticks at each twenty-fourth of a second, the ways of the withers, of the croup and of the head over them."""
    A = lambda b: C.ESQ.cab[b]; F = [('escapula', C.H(0, 0) * 0)] if 0 else None; T = []
    for nome, v in VEL.items():
        n = int({'passo': 2.05, 'trote': 1.95, 'galope': 1.62}[nome] * {'passo': 1.69, 'trote': 2.52, 'galope': 5.6}[nome] / v * fps) + 1; q = P.quadros(os.path.join(tmp, 'rastro.f32'), v=v, n=n, fps=fps); fino = P.quadros(os.path.join(tmp, 'rastro2.f32'), v=v, n=n * 8, fps=fps * 8); L = q['w'][-1] - q['w'][0] + 3.1; e = E * min(1, 9.2 / L); w, h = int(9.2 * E), int(2.62 * e); im = Image.new('RGB', (w, h), (250, 247, 240)); d = ImageDraw.Draw(im); X = lambda z: (z - q['w'][0] + 1.35) * e; Y = lambda y: h - 34 * e / E - y * e; d.line([(0, Y(0)), (w, Y(0))], fill=(120, 110, 100), width=2)
        for i in range(n):
            u = i / max(n - 1, 1); fr = tuple(int(a + (b - a) * u) for a, b in zip((196, 92, 44), (120, 30, 24))); tr = tuple(int(a + (b - a) * u) for a, b in zip((60, 120, 168), (18, 44, 96))); s = 1
            f = [('escapulaE', (.085, 1.45, .33)), ('umeroE', A('umeroE')), ('antebracoE', A('antebracoE')), ('canelaE', A('canelaE')), ('quartelaE', A('quartelaE')), ('cascoE', A('cascoE')), ('cascoE', (.112, 0, .664))]; g = [('bacia', (.06, 1.46, -.38)), ('femurE', A('femurE')), ('tibiaE', A('tibiaE')), ('canelaTE', A('canelaTE')), ('quartelaTE', A('quartelaTE')), ('cascoTE', A('cascoTE')), ('cascoTE', (.12, 0, -.476))]
            for K, cor in ((g, tr), (f, fr)):
                p = [_p(q, i, b, a) for b, a in K]; d.line([(X(a[2]), Y(a[1])) for a in p], fill=cor, width=2)
                for a in p[1:-1]: d.ellipse([X(a[2]) - 3, Y(a[1]) - 3, X(a[2]) + 3, Y(a[1]) + 3], fill=cor)
        for b, a, cor in (('torax2', (0, 1.53, .30), (40, 40, 40)), ('bacia', (0, 1.50, -.45), (90, 110, 60)), ('cabeca', C.H(-.02, .06), (150, 60, 120))): d.line([(X(z[2]), Y(z[1])) for z in (_p(fino, i, b, a) for i in range(len(fino['w'])))], fill=cor, width=3)
        barro._escreve(im, (14, 10), LEG[nome] + '   (um traço a cada 1/24 s; preto: a cernelha, verde: a garupa, roxo: a nuca)', cor=(60, 50, 44), tam=20); T.append(im)
    W = Image.new('RGB', (T[0].width, sum(t.height for t in T)), 'white'); y = 0
    for t in T: W.paste(t, (0, y)); y += t.height
    W.save(saida)


if __name__ == '__main__':
    k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); r = [a for a in sys.argv[1:] if '=' not in a]; pasta, sai = r[:2]; quer = r[2:] or ['passo', 'trote', 'galope', 'rastro', 'parado', 'volta']; tmp = k.get('tmp', pasta); m = P.abre(os.path.join(pasta, 'cavalo-%s.npz' % k.get('modelo', 'estudio'))) if quer != ['rastro'] else None; t0 = time.time()
    for x in quer:
        if x == 'rastro': rastro(os.path.join(sai, 'rastro.png'), tmp)
        elif x in VEL:
            if k.get('fotos', '1') == '1': fases(m, x, os.path.join(sai, x + '.jpg'), tmp).save(os.path.join(tmp, x + '-grade.jpg'), quality=90)
            if k.get('filmes', '1') == '1': filma(m, x, os.path.join(sai, x + '.mp4'), tmp)
        elif x == 'parado': parado(m, os.path.join(sai, 'parado.mp4'), tmp)
        elif x == 'volta': volta(m, os.path.join(sai, 'volta.mp4'), tmp)
        print('%s: %.0f s' % (x, time.time() - t0), flush=True)
