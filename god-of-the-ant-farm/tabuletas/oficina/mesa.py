# mesa: o tampo, o tapete, a beira e o salão desfocado de cada povo, tirados da arte dos nossos palácios.
#   TAB_JOGO=<jogo>/js TAB_SALAS=<rascunho> python oficina/mesa.py [povo…]
# arte/mesa/<povo>-{tampo,tapete,beira}.webp e -r.jpg (vermelho, verde: o declive; azul: a aspereza) · arte/fundos/<povo>.webp e <povo>-perto.webp (com transparência)
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
AQUI = os.path.dirname(os.path.abspath(__file__)); JOGO = os.path.dirname(AQUI); TIRA = os.environ.get('TAB_TIRA') or os.path.join(tempfile.gettempdir(), 'tab-mesa'); SALAS = os.environ.get('TAB_SALAS', '')
LUZ = np.array([.3, .59, .11], np.float32)


def le(povo, nome, c='a'):
    for e in ('webp', 'jpeg', 'png'):
        f = os.path.join(TIRA, f'{povo}-{nome}.{c}.{e}')
        if os.path.exists(f): return np.asarray(Image.open(f).convert('RGB'), np.float32) / 255
    raise FileNotFoundError(f'{povo}-{nome}.{c}')


def tam(a, w, h): return np.clip(np.stack([np.asarray(Image.fromarray(a[..., i]).resize((w, h), Image.LANCZOS)) for i in range(a.shape[2])], -1), 0, 1)
def ruido(h, w, passos, seed, volta=True):
    r = np.random.default_rng(seed); s = np.zeros((h, w), np.float32); k = 1.
    for p in passos: s += k * gaussian_filter(r.standard_normal((h, w)).astype(np.float32), p, mode='wrap' if volta else 'reflect') * p * 3.5; k *= .6
    s -= s.min(); return s / s.max()


def tres(povo, nome, w=None, h=None, v=None):
    """A cor (com a sua sombra de contato), o declive e a aspereza de uma figura; v: só a faixa entre duas alturas (de baixo para cima)."""
    a, n, o = le(povo, nome), le(povo, nome, 'n'), le(povo, nome, 'o'); H, W = a.shape[:2]; n, o = tam(n, W, H), tam(o, W, H); a = a * (.35 + .65 * o[..., :1])
    q = np.concatenate([a, n[..., :2], o[..., 1:2]], -1)
    if v: q = q[int(round((1 - v[1]) * H)):int(round((1 - v[0]) * H))]
    return tam(q, w or q.shape[1], h or q.shape[0])


def tom(q, k=1., sat=1., cor=(1, 1, 1), gama=1., brilho=None):
    a = q[..., :3] ** gama; l = (a @ LUZ)[..., None]; q = q.copy(); q[..., :3] = np.clip((l + (a - l) * sat) * np.array(cor, np.float32) * k, 0, 1)
    if brilho is not None: q[..., 5] = np.clip(q[..., 5] + brilho, .12, 1)
    return q


def usa(q, seed, forca=.3):
    """O uso: as manchas de vinho, o lustro onde os braços passam, o pó."""
    h, w = q.shape[:2]; m = ruido(h, w, (60, 22, 7), seed); f = ruido(h, w, (3, 1.2), seed + 1); q = q.copy()
    q[..., :3] *= (1 - forca * .55 + forca * 1.1 * m)[..., None]; q[..., 5] = np.clip(q[..., 5] + (m - .5) * .30 + (f - .5) * .14, .12, 1); return q


def grava(nome, q, alfa=None, qc=80, qr=80):
    b = os.path.join(JOGO, 'arte', 'mesa', nome); os.makedirs(os.path.dirname(b), exist_ok=True); c = np.uint8(np.clip(q[..., :3], 0, 1) * 255 + .5)
    if alfa is not None: c = np.dstack([c, np.uint8(np.clip(alfa, 0, 1) * 255 + .5)])
    Image.fromarray(c).save(b + '.webp', quality=qc, method=6); Image.fromarray(np.uint8(np.clip(q[..., 3:6], 0, 1) * 255 + .5)).save(b + '-r.jpg', quality=qr, subsampling=0, optimize=True)
    print(nome, *(f'{os.path.getsize(b + e) // 1024} KB' for e in ('.webp', '-r.jpg')), flush=True)


def beirada(h, w, seed, m=10, gasto=7):
    """A beira de um pano: não é reta, e aqui e ali falta um pedaço."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); n = ruido(h, w, (30, 8, 2), seed, False); return np.clip((d - m + (n - .45) * gasto * 4) / 2, 0, 1)


def redondo(h, w, r=.985):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); return np.clip((r - np.hypot((x + .5) / w * 2 - 1, (y + .5) / h * 2 - 1)) * w / 3, 0, 1)


def tecido(q, passo=4, k=.10):
    """A trama: o fio que passa por cima e por baixo, no declive e na luz."""
    h, w = q.shape[:2]; y, x = np.mgrid[0:h, 0:w]; u = np.sin(x * 2 * np.pi / passo + (y // passo % 2) * np.pi); v = np.sin(y * 2 * np.pi / passo + (x // passo % 2) * np.pi); q = q.copy()
    q[..., :3] *= (1 - k * .5 + k * .5 * (u * v))[..., None]; q[..., 3] = np.clip(q[..., 3] + u * k * .5, 0, 1); q[..., 4] = np.clip(q[..., 4] + v * k * .5, 0, 1); q[..., 5] = np.clip(q[..., 5] * .3 + .66, 0, 1); return q


def franja(q, alfa, px, seed):
    """As pontas de um tapete: os fios soltos, cada um do seu comprimento."""
    h, w = q.shape[:2]; r = np.random.default_rng(seed); q = q.copy(); alfa = alfa.copy(); cor = np.array([.78, .68, .50]) * .62
    for ponta in (0, 1):
        for x in range(4, w - 6, 7):
            L = int(px * r.uniform(.62, .98)); d = r.uniform(-3, 3); c = cor * r.uniform(.7, 1.1)
            for i in range(px):
                yy = (px - 1 - i) if ponta == 0 else (h - px + i); xx = int(x + d * (i / px) ** 2 + 1.2 * np.sin(i * .25 + x)); s = slice(max(0, xx), xx + 4); alfa[yy, s] = 1. if i < L else 0.; q[yy, s, :3] = c * (1 - .35 * i / px); q[yy, s, 3:5] = .5; q[yy, s, 5] = .95
            alfa[(slice(0, px) if ponta == 0 else slice(h - px, h)), x + 5:x + 6] *= .2
    return q, alfa


def fundo(povo, f, corte=(0, 0, 1, 1), exp=1., tinta=(1, 1, 1), cols=(.24, .22)):
    im = Image.open(os.path.join(SALAS, f)).convert('RGB'); W, H = im.size; im = im.crop((int(corte[0] * W), int(corte[1] * H), int(corte[2] * W), int(corte[3] * H))).resize((1280, 720), Image.LANCZOS)
    a = (np.asarray(im, np.float32) / 255) ** 2.2; l = (a @ LUZ)[..., None]; a = a * (1 + 9 * np.clip(l - .55, 0, 1))                       # (as chamas voltam a ser fortes antes de desfocar: viram discos de luz)
    def disco(x, r):
        n = int(r * 2 + 3); y, z = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(y, z), 0, 1); k *= 1 + .5 * np.clip(np.hypot(y, z) / r, 0, 1) ** 4; k /= k.sum(); from scipy.signal import fftconvolve; return np.stack([fftconvolve(np.pad(x[..., i], n, 'edge'), k, 'same')[n:-n, n:-n] for i in range(x.shape[2])], -1)
    sai = lambda b, q=1.: np.clip(b * exp * q * np.array(tinta, np.float32), 0, None); curva = lambda b: np.clip(b / (1 + .35 * b), 0, 1) ** (1 / 2.2)
    longe = curva(sai(disco(a, 8.)) * .62); longe += (np.random.default_rng(1).random(longe.shape[:2])[..., None] - .5) / 200
    d = os.path.join(JOGO, 'arte', 'fundos'); os.makedirs(d, exist_ok=True); b = os.path.join(d, povo); Image.fromarray(np.uint8(np.clip(longe, 0, 1) * 255 + .5)).save(b + '.webp', quality=74, method=6)
    x = (np.arange(1280) + .5) / 1280; e, g = cols; m = np.clip((e - x) / .045 + .5, 0, 1) + np.clip((x - 1 + g) / .045 + .5, 0, 1); m = np.repeat(m[None], 720, 0).astype(np.float32); m = gaussian_filter(m, (0, 16)); p = np.concatenate([a * m[..., None], m[..., None]], -1)
    p = np.maximum(disco(p, 15.), 0); al = np.clip(p[..., 3:], 0, 1); c = curva(sai(p[..., :3] / np.maximum(al, .02)) * .40); q = np.uint8(np.clip(np.concatenate([c, al], -1), 0, 1) * 255 + .5)
    Image.fromarray(q).resize((960, 540), Image.LANCZOS).save(b + '-perto.webp', quality=70, method=6); print('fundo', povo, *(f'{os.path.getsize(b + e_) // 1024} KB' for e_ in ('.webp', '-perto.webp')), flush=True)


def quadrado(q, borda=None): return tam(q, 1024, 1024)


def romano():
    grava('romano-tampo', usa(tom(tres('romano', 'serpentina'), .50, .75, (.92, 1., .94), brilho=-.05), 3), qc=74)
    q = tom(tres('romano', 'emblema', 1024, 1024), .72, .92, (1., .94, .86)); grava('romano-tapete', usa(q, 5, .35), beirada(1024, 1024, 7, 3, 2), qc=82, qr=72)
    grava('romano-beira', tom(tres('romano', 'baixas', 1024, 128, (.302734, .50293)), .62, .9, (1, .92, .82)))
    fundo('romano', 'atelie-romano/final/02-trono-porta-noite.png', cols=(.20, .20))


def grego():
    q = tres('grego', 'marmore'); grava('grego-tampo', usa(tom(q, .46, .8, (1., .93, .84), 1.25, -.04), 13, .4), qc=76)
    q = tom(tres('grego', 'caixao-2', 1024, 1024), .62, .9, (1., .95, .88)); grava('grego-tapete', usa(tecido(q, 4, .08), 15, .35), beirada(1024, 1024, 17, 5, 5), qc=80, qr=70)
    grava('grego-beira', tom(tres('grego', 'faixas', 1024, 128, (.404297, .522461)), .62, .9, (1, .92, .82)))
    fundo('grego', 'atelie-grego/final/grego-trono-21h5-porta-fim.png', cols=(.21, .21))


def egipcio():
    grava('egipcio-tampo', usa(tom(tres('egipcio', 'alabastro'), .58, 1.15, (1., .80, .54), 1.35, -.08), 23, .45), qc=76)
    q = tom(tres('egipcio', 'passadeira', 768, 1536), .66, .95, (1., .94, .84)); q, a = franja(tecido(usa(q, 25, .35), 4, .10), beirada(1536, 768, 27, 4, 5), 34, 28); grava('egipcio-tapete', q, a, qc=80, qr=70)
    grava('egipcio-beira', tom(tres('egipcio', 'baixas', 1024, 128, (.34082, .519531)), .62, .9, (1, .92, .8)))
    fundo('egipcio', 'atelie-egipcio/final/trono-21h5-porta.png', cols=(.235, .235))


def nordico():
    q = tres('nordico', 'prancha'); q = np.rot90(q, 1).copy(); q[..., 3], q[..., 4] = 1 - q[..., 4], q[..., 3].copy(); grava('nordico-tampo', usa(tom(q, .82, .9, (1., .92, .82), 1.05, -.12), 33, .45), qc=78)
    f = tom(tres('nordico', 'la', 512, 512), .74, .9, (1, .93, .84)); q = np.zeros((1536, 768, 6), np.float32); q[..., 3:5] = .5; q[..., 5] = .8; t = np.tile(f, (4, 2, 1)); q[:] = np.roll(t, 250, 0)[:1536, :768]
    b = tom(tres('nordico', 'faixas', 1536, 78, (.133789, .259766)), .74, .95, (1, .93, .84)); bv = np.rot90(b, 1); q[:, 20:98] = bv; q[:, -98:-20] = bv[:, ::-1]; e = tom(tres('nordico', 'faixas', 768, 110, (.802734, .996094)), .74, .95, (1, .93, .84)); q[44:154] = e; q[-154:-44] = e[::-1]
    q, a = franja(tecido(usa(q, 35, .4), 4, .14), beirada(1536, 768, 37, 4, 6), 40, 38); grava('nordico-tapete', q, a, qc=80, qr=68)
    grava('nordico-beira', tom(tres('nordico', 'faixas', 1024, 128, (.449219, .642578)), .62, .9, (1, .92, .82)))
    fundo('nordico', 'atelie-nordico/final/02-trono-porta-noite.png', cols=(.19, .19), exp=.9)


def asteca():
    grava('asteca-tampo', usa(tom(tres('asteca', 'reboco-polido'), .60, .85, (1., .88, .80), 1.1, -.06), 43, .5), qc=78)
    q = tom(tres('asteca', 'sol', 1024, 1024), .68, .92, (1., .94, .86)); grava('asteca-tapete', usa(tecido(q, 5, .10), 45, .35), redondo(1024, 1024), qc=80, qr=68)
    grava('asteca-beira', tom(tres('asteca', 'altas', 1024, 128, (.335938, .643229)), .62, .9, (1, .92, .82)))
    fundo('asteca', 'atelie-asteca/final/02-asteca-trono-21h5-porta.png', cols=(.25, .25), exp=1.25)


def classico():
    q = tres('classico', 'ortostato', 1024, 512); q = np.concatenate([np.roll(q, 170, 1), q], 0); grava('classico-tampo', usa(tom(q, .56, 1., (1., .87, .70), 1.35, -.10), 53, .5), qc=76)
    q = tom(tres('classico', 'polvo', 1024, 1024), .72, .92, (1., .94, .86)); grava('classico-tapete', usa(tecido(q, 4, .08), 55, .35), beirada(1024, 1024, 57, 4, 5), qc=80, qr=68)
    grava('classico-beira', tom(tres('classico', 'baixas', 1024, 128, (.831055, .996094)), .62, .9, (1, .92, .82)))
    fundo('classico', 'atelie-classico/final/02-trono-21h5-porta.png', cols=(.20, .20))


def formigas():
    """O outro lado do vidro: a terra em corte, com grãos e raízes; ao fundo, só o âmbar da lamparina de quem olha."""
    n = 1024; a = ruido(n, n, (70, 26, 9, 3, 1.2), 61); g = ruido(n, n, (2.2, 1.), 62); p = ruido(n, n, (11, 5), 63); pedra = np.clip((p - .66) * 14, 0, 1); alt = gaussian_filter(a * .5 + g * .10 + pedra * .16, .8, mode='wrap'); gy, gx = np.gradient(alt)
    cor = (np.array([.17, .092, .045]) * (.6 + a[..., None] * .9) + g[..., None] * np.array([.05, .03, .014])) * (1 - pedra[..., None]) + pedra[..., None] * np.array([.30, .22, .15]) * (.6 + .5 * g[..., None])
    q = np.dstack([cor * 1.25, np.clip(.5 - gx * 14, 0, 1), np.clip(.5 + gy * 14, 0, 1), .92 - .35 * pedra]).astype(np.float32); grava('formigas-tampo', q, qc=78)
    y, x = np.mgrid[0:720, 0:1280].astype(np.float32); d = np.hypot((x - 700) / 760, (y - 250) / 420); L = np.exp(-d * d * 2.2)[..., None] * np.array([.95, .50, .14]) + np.array([.030, .014, .006]); r = ruido(720, 1280, (60, 24), 64, False)[..., None]; L = L * (.55 + .75 * r)
    T = np.zeros((720, 1280), np.float32); rg = np.random.default_rng(65)
    for i in range(9):
        px, py, an, lg = rg.uniform(0, 1280), rg.uniform(60, 700), rg.uniform(0, 6.28), rg.uniform(10, 26)
        for s in range(260): an += rg.normal(0, .06); px += np.cos(an) * 5; py += np.sin(an) * 3.4; X, Y = int(px), int(py); r0 = int(lg); T[max(0, Y - r0):max(0, Y + r0), max(0, X - r0):max(0, X + r0)] = 1
    T = gaussian_filter(T, 9)[..., None]; L = L * (1 - .72 * T) + T * np.array([.012, .006, .003]); b = os.path.join(JOGO, 'arte', 'fundos', 'formigas'); Image.fromarray(np.uint8(np.clip(L, 0, 1) ** (1 / 2.2) * 255 + .5)).save(b + '.webp', quality=76, method=6); print('fundo formigas')


FAZ = dict(romano=romano, grego=grego, egipcio=egipcio, nordico=nordico, asteca=asteca, classico=classico, formigas=formigas)
PRECISA = dict(romano='serpentina,emblema,baixas', grego='marmore,caixao-2,faixas', egipcio='alabastro,passadeira,baixas', nordico='prancha,la,faixas', asteca='reboco-polido,sol,altas', classico='ortostato,polvo,baixas')
if __name__ == '__main__':
    for p in sys.argv[1:] or FAZ:
        if p in PRECISA and not all(any(os.path.exists(os.path.join(TIRA, f'{p}-{n}.a.{e}')) for e in ('webp', 'jpeg', 'png')) for n in PRECISA[p].split(',')): subprocess.run(['node', os.path.join(AQUI, 'mesa-extrai.js'), TIRA, p, PRECISA[p]], check=True, stdout=subprocess.DEVNULL)
        FAZ[p]()
