# filme: the pictures of the walk — the points of light, the sticks laid over one another, the figures in a row, the films by the clay
# studio. The movement is passo.js's (asked through juiz.js); the figures are boneco.py's; the light, barro.py's.
#   python filme.py pontos|rastro|fases|frente|filmes|varetas PASTA X=pessoa [Y=pessoa …] [quadros=120] [dirs=112]
# X, Y…: the letter each one goes by in the pictures; nothing written says who is who.
import json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI)


def _no(*a, entra=None): return subprocess.run(['node', os.path.join(AQUI, 'juiz.js'), *a], input=entra, capture_output=True, text=True, check=True).stdout
_C = None
def corpos():
    global _C
    if _C is None: _C = json.loads(_no('corpos')); _C['I'] = {n: i for i, n in enumerate(_C['partes'])}
    return _C


class Saia:
    """The skirt of some frames, with the numbers of what is soft beside it (Passo.MOLES)."""
    def __init__(s, v, m): s.v, s.m = v, m
    def __getitem__(s, i): return s.v[i], dict(zip(corpos()['moles'], s.m[i]))


def poses(lista):
    """[(who, [metres of the way…], {nu, passadas})] -> for each, (the parts (n, parts, 7), the skirt (n, rings, sectors, 3))."""
    c = corpos(); f = tempfile.NamedTemporaryFile(suffix='.f32', delete=False).name
    _no('poses', f, entra=json.dumps([dict(nome=q, s=list(map(float, s)), **(k or {})) for q, s, k in lista])); d = np.fromfile(f, np.float32).reshape(-1, c['tam']).astype(float); os.unlink(f); o, r = 0, []
    for q, s, k in lista: x = d[o:o + len(s)]; o += len(s); n = len(c['partes']) * 7; m = n + c['aneis'] * c['setores'] * 3; r.append((x[:, :n].reshape(len(s), -1, 7), Saia(x[:, n:m].reshape(len(s), c['aneis'], c['setores'], 3), x[:, m:])))
    return r


def gira(q, v):
    """The turn q (…, 4) of v (…, 3)."""
    u, w = q[..., :3], q[..., 3:]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)


JUNTAS = ['cabeca', 'ombroE', 'ombroD', 'cotoveloE', 'cotoveloD', 'punhoE', 'punhoD', 'quadrilE', 'quadrilD', 'joelhoE', 'joelhoD', 'tornozeloE', 'tornozeloD']
DE = dict(ombro='braco', cotovelo='antebraco', punho='mao', quadril='coxa', joelho='canela', tornozelo='pe')
def juntas(q, P):
    """The thirteen points of the blind test (n, 13, 3) — and, for the sticks, a few more."""
    c = corpos(); I = c['I']; e = c['corpos'][q]; o = lambda n: P[:, I[n], :3]; cab = P[:, I['cabeca'], :3] + gira(P[:, I['cabeca'], 3:], np.array([0, e['cabeca'] * .36, .012]))
    J = {'cabeca': cab, 'pescoco': o('pescoco1'), 'peito': o('peito'), 'lombar': o('lombar'), 'bacia': o('bacia')}
    for a, b in DE.items():
        for l in 'ED': J[a + l] = o(b + l)
    for l in 'ED': J['bola' + l] = o('ponta' + l); J['dedao' + l] = P[:, I['ponta' + l], :3] + gira(P[:, I['ponta' + l], 3:], np.array([0, -e['hBola'], e['ponta']])); J['calcanhar' + l] = P[:, I['pe' + l], :3] + gira(P[:, I['pe' + l], 3:], np.array([0, -e['tornozelo'], -e['calcanhar']])); J['mao' + l] = o('dedos' + l)
    return J


def pontos(saida, q, s0=9.):
    """THE BLIND TEST: thirteen points of light, sixteen phases of a stride, from the side above and from the front below; all of one height, no word."""
    c = corpos()['corpos'][q]; (P, _), = poses([(q, s0 * c['T'] + np.arange(16) / 16 * c['T'], None)]); J = juntas(q, P); h, w, H = 300, 176, 372; k = h / c['alt']; ss = 3; im = np.zeros((2 * H * ss, 16 * w * ss, 3))
    def luz(x, y, r):
        x, y, r = x * ss, y * ss, r * ss; n = int(r * 3); X, Y = np.meshgrid(np.arange(int(x) - n, int(x) + n + 1), np.arange(int(y) - n, int(y) + n + 1)); d = np.hypot(X + .5 - x, Y + .5 - y); a = np.clip(r - d + .5, 0, 1) + .22 * np.exp(-(d / r / 1.1) ** 2); ok = (X >= 0) & (Y >= 0) & (X < im.shape[1]) & (Y < im.shape[0]); im[Y[ok], X[ok]] = np.maximum(im[Y[ok], X[ok]], a[ok][:, None] * np.array([1., .97, .88]))
    s = s0 * c['T'] + np.arange(16) / 16 * c['T']
    for n in JUNTAS:
        for i in range(16):
            p = J[n][i]; cx = (i + .5) * w; luz(cx + (p[2] - s[i]) * k, H - 34 - p[1] * k, 4.2); luz(cx + p[0] * k, 2 * H - 34 - p[1] * k, 4.2)
    Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).resize((16 * w, 2 * H), Image.LANCZOS).save(saida)


OSSOS = [('cabeca', 'pescoco'), ('pescoco', 'peito'), ('peito', 'lombar'), ('lombar', 'bacia')] + [(a + l, b + l) for l in 'ED' for a, b in (('ombro', 'cotovelo'), ('cotovelo', 'punho'), ('punho', 'mao'), ('quadril', 'joelho'), ('joelho', 'tornozelo'), ('tornozelo', 'calcanhar'), ('calcanhar', 'bola'), ('tornozelo', 'bola'), ('bola', 'dedao'))] + [('pescoco', 'ombroE'), ('pescoco', 'ombroD'), ('bacia', 'quadrilE'), ('bacia', 'quadrilD')]
COR = {'E': (232, 176, 92), 'D': (96, 158, 196), '': (226, 222, 212)}


def rastro(saida, q, s0=8.6, W=2400, passadas=2.):
    """As Marey did: the sticks of the body every 1/24 s along the way, the hip's and the head's paths."""
    c = corpos()['corpos'][q]; n = int(passadas * c['T'] / c['v'] * 24) + 1; s = s0 * c['T'] + np.arange(n) * c['v'] / 24; (P, _), = poses([(q, s, None)]); J = juntas(q, P); a = s[0] - .55; b = s[-1] + .62; ss = 2; k = W * ss / (b - a); H = int((c['alt'] * 1.13 + .10) * k); im = Image.new('RGB', (W * ss, H), (13, 14, 17)); d = ImageDraw.Draw(im, 'RGBA'); X = lambda p: ((p[2] - a) * k, H - (p[1] + .07) * k); d.line([(0, H - .07 * k), (W * ss, H - .07 * k)], fill=(90, 88, 84, 255), width=ss)
    for i in range(n):
        for lado, peso in (('D', 120), ('', 170), ('E', 205)):
            for x, y in OSSOS:
                l = x[-1] if x[-1] in 'ED' and x[:-1] + 'E' in J else y[-1] if y[-1] in 'ED' and y[:-1] + 'E' in J else ''
                if (l if x not in ('pescoco', 'bacia') else l) != lado: continue
                d.line([X(J[x][i]), X(J[y][i])], fill=COR[l] + (min(255, peso + 40) if i % 6 == 0 else peso // 2,), width=int((3.4 if i % 6 == 0 else 1.8) * ss))
    fino = s[0] + np.arange(0, 400) / 399 * (s[-1] - s[0]); (Pf, _), = poses([(q, fino, None)]); Jf = juntas(q, Pf)
    for nome, cor in (('cabeca', (255, 240, 205)), ('bacia', (240, 120, 86))): d.line([X(p) for p in Jf[nome]], fill=cor + (255,), width=3 * ss, joint='curve')
    im.resize((W, H // ss), Image.LANCZOS).save(saida)


def varetas(saida, quem, n=12, s0=3., h=330, frente=False, nu=None):
    """For the one who works: the phases of a stride, each person a row, the near side warm and the far side cold."""
    c = corpos()['corpos']; w = int(h * .72); ss = 2; im = Image.new('RGB', (w * n * ss, h * len(quem) * ss), (16, 17, 20)); d = ImageDraw.Draw(im, 'RGBA')
    for r, q in enumerate(quem):
        e = c[q]; s = s0 * e['T'] + np.arange(n) / n * e['T']; (P, _), = poses([(q, s, nu and {'nu': 1})]); J = juntas(q, P); k = (h - 44) * ss / 1.9
        y0 = (h * (r + 1) - 16) * ss; d.line([(0, y0), (im.width, y0)], fill=(80, 80, 80, 255), width=1)
        for i in range(n):
            X = (lambda p: ((i + .5) * w * ss + p[0] * k, y0 - p[1] * k)) if frente else (lambda p: ((i + .5) * w * ss + (p[2] - s[i]) * k, y0 - p[1] * k))
            for lado in ('D', '', 'E'):
                for x, y in OSSOS:
                    l = x[-1] if x[-1] in 'ED' and x[:-1] + 'E' in J else y[-1] if y[-1] in 'ED' and y[:-1] + 'E' in J else ''
                    if l == lado: d.line([X(J[x][i]), X(J[y][i])], fill=COR[l] + (255,), width=5 * ss if not l else 4 * ss)
            p = X(J['cabeca'][i]); R = e['cabeca'] * .42 * k; d.ellipse([p[0] - R * .8, p[1] - R, p[0] + R * .8, p[1] + R], outline=(226, 222, 212, 255), width=3 * ss)
    im.resize((im.width // ss, im.height // ss), Image.LANCZOS).save(saida)


def piso(x0, x1, z0, z1, passo=.03):
    """The studio's floor: pale stone with thin joints, so that one sees a foot stay where it was put."""
    import barro
    x0, z0 = math.floor(x0 / passo) * passo, math.floor(z0 / passo) * passo; m = barro.chao(x0, x1, z0, z1, passo); v = m['v']; j = np.minimum(np.abs((v[:, 2] + 50) % .6 - .3), np.abs((v[:, 0] + 50 + .3 * (np.floor((v[:, 2] + 50.3) / .6) % 2)) % .9 - .45)); m['c'] = np.asarray([.34, .33, .315]) * np.where(j < passo * .5, .72, 1)[:, None]; return m


_B = {}
def boneco(q):
    from boneco import Boneco
    if q not in _B: _B[q] = Boneco(q)
    return _B[q]


def salto(saida, q='crianca', passo=10, n=16, h=330):
    """For the one who works: a hop, frame by frame (1/24 s)."""
    c = corpos()['corpos'][q]; s = (passo / 2 - .1) * c['T'] + np.arange(n) * c['v'] / 24; (P, _), = poses([(q, s, None)]); J = juntas(q, P); ss = 2; k = (h - 44) * ss / c['alt'] / 1.1; w = int(h * .8); im = Image.new('RGB', (w * n * ss, h * ss), (16, 17, 20)); d = ImageDraw.Draw(im); y0 = (h - 16) * ss; d.line([(0, y0), (im.width, y0)], fill=(90, 90, 90))
    for i in range(n):
        X = lambda p: ((i + .5) * w * ss + (p[2] - s[i]) * k, y0 - p[1] * k)
        for a, b in OSSOS: d.line([X(J[a][i]), X(J[b][i])], fill=COR[(a + b)[-1] if (a + b)[-1] in 'ED' else ''], width=4 * ss)
        p = X(J['cabeca'][i]); d.ellipse([p[0] - 20 * ss, p[1] - 26 * ss, p[0] + 20 * ss, p[1] + 26 * ss], outline=(226, 222, 212), width=2 * ss)
    im.resize((im.width // ss, h), Image.LANCZOS).save(saida)


def fileira(saida, q, frente=False, n=12, h=760, dirs=224, s0=3., ss=2):
    """One alone, twelve phases of a stride side by side on one ground line, in the studio's light."""
    import barro
    c = corpos()['corpos'][q]; s = s0 * c['T'] + np.arange(n) / n * c['T']; (P, S), = poses([(q, s, None)]); b = boneco(q); passo = (.62 if frente else .93) * c['alt'] / 1.75 * (1.32 if frente and c['gordo'] > .5 else 1.34 if frente and c['lado'] else 1.5 if frente and c['anos'] < 14 else 1.08 if frente else 1); m = []
    for i in range(n): m += b.poe(P[i], S[i], ((i * passo) if frente else 0, -s[i] if frente else i * passo - s[i]))
    L = (n - 1) * passo; m.append(piso(-1., L + 1., -.9, 1.5, .035) if frente else piso(-1.5, .9, -1., L + 1., .035)); C = barro.Cena(m, dirs, 1700); campo = c['alt'] * 1.16; w = int(h * (L + (1.2 if c['lado'] else 1.5 if c['anos'] < 14 else 1.12) * c['alt'] / 1.75) / campo)
    im = C.foto(0 if frente else -90, 5, 'atelie', w, h, alvo=(L / 2, c['alt'] * .485, 0) if frente else (0, c['alt'] * .485, L / 2), campo=campo, fov=3.5, ss=ss); im.save(saida, quality=93) # (a long lens: the last in the row is seen as the first)


# where each one is when the film is half way: along the way for the side view (the quick behind, so that nobody hides another), and in what lane
FILA = {'velha': (2.60, .15), 'crianca': (.98, -.35), 'gordo': (-.18, .25), 'carga': (-1.42, -.1), 'jovem': (-2.70, .2)}
RAIA = {'jovem': (2.10, .1), 'crianca': (1.12, .35), 'gordo': (.05, 0.), 'velha': (-1.02, .3), 'carga': (-2.05, -.1)}
# (the second of each one's walk that is half way: so that no two look aside together, and two skipped steps, unlike each other, are seen)
MEIO = {'jovem': 12.5, 'velha': 17., 'crianca': 14.8, 'gordo': 14.2, 'carga': 12.5}
def filmes(pasta, quais=('lado', 'frente', 'costas'), seg=5., dirs=112, w=1280, h=430, fps=24, so=None):
    import barro
    c = corpos()['corpos']; n = int(seg * fps); vm = 1.15; t = (np.arange(n) - n / 2) / fps
    for qual in quais:
        lado = qual == 'lado'; L = []
        for q in FILA:
            s0 = MEIO[q] * c[q]['v']; s = s0 + c[q]['v'] * t; (P, S), = poses([(q, s, None)]); a, r = FILA[q]
            if lado: em = (r, a - s0)
            else: r, a = RAIA[q]; em = (r, a - s0)
            L.append((boneco(q), P, S, em))
        def quadro(i):
            z = vm * t[i]; m = []
            for b, P, S, em in L: m += b.poe(P[i], S[i], em)
            return m + [piso(-2.9, 2.6, z - 4.3, z + 4.3, .045) if lado else piso(-4.4, 4.4, z - 3.2, z + 3.2, .05)]
        def foto(i):
            z = vm * t[i]
            if lado: return dict(giro=-90, alto=6, alvo=(0, .86, z), campo=2.55, fov=13)
            return dict(giro=0 if qual == 'frente' else 180, alto=7, alvo=(0, .84, z), campo=2.35, fov=12)
        if so is not None: barro.Cena(quadro(so), dirs, 900).foto(w=w, h=h, **foto(so)).save(os.path.join(pasta, qual + '.jpg'), quality=92); continue
        barro.filme(os.path.join(pasta, qual + '.mp4'), quadro, n, fps, w, h, dirs, 900, foto=foto)


if __name__ == '__main__':
    o, pasta = sys.argv[1:3]; k = dict(a.split('=') for a in sys.argv[3:]); num = {a: int(k.pop(a)) for a in ('dirs', 'so', 'seg') if a in k}; quais = k.pop('quais', 'lado,frente,costas').split(','); os.makedirs(pasta, exist_ok=True); P = lambda n: os.path.join(pasta, n); num_d = {a: b for a, b in num.items() if a == 'dirs'}
    if o == 'varetas': varetas(P('varetas.png'), list(k.values())); varetas(P('varetas-frente.png'), list(k.values()), frente=True)
    if o == 'salto': salto(P('salto.png'))
    if o == 'filmes': filmes(pasta, quais, **num)
    for letra, q in k.items():
        if o == 'pontos': pontos(P(letra + '-pontos.png'), q)
        if o == 'rastro': rastro(P(letra + '-rastro.png'), q)
        if o == 'fases': fileira(P(letra + '.jpg'), q, **num_d)
        if o == 'frente': fileira(P(letra + '-frente.jpg'), q, True, **num_d)
