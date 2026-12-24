# as peles das telas: a madeira da taverna e o pergaminho, em ladrilhos que se repetem sem costura (o ruído é feito na frequência: já nasce periódico)
import numpy as np, os
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte', 'telas'); os.makedirs(R, exist_ok=True)
rng = np.random.default_rng(23)
def ruido(h, w, ex, ey, p=1.6):
    # ex, ey: quanto a mancha se estica em cada sentido
    fy = np.fft.fftfreq(h)[:, None] * h * ey; fx = np.fft.fftfreq(w)[None, :] * w * ex
    f = np.sqrt(fx * fx + fy * fy); f[0, 0] = 1; a = f ** -p; a[0, 0] = 0
    r = np.fft.ifft2(np.fft.fft2(rng.standard_normal((h, w))) * a).real
    return (r - r.min()) / (r.max() - r.min())
def grava(a, nome, q=82):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(os.path.join(R, nome + '.webp'), quality=q, method=6); print(nome, os.path.getsize(os.path.join(R, nome + '.webp')) // 1024, 'KB')
def mistura(c0, c1, k): return np.array(c0)[None, None] * (1 - k[..., None]) + np.array(c1)[None, None] * k[..., None]
# madeira: a fibra corre na horizontal, os anéis são a senoide de um campo comprido; 4 tábuas por ladrilho
H = W = 640
def madeira(clara, escura, junta, nome, tabuas=4):
    ond = ruido(H, W, 5, .7, 1.9); fib = ruido(H, W, 22, .55, 1.0); poro = ruido(H, W, 30, .3, .55)
    y = np.arange(H)[:, None] / H; t = np.floor(y * tabuas).astype(int); d = np.repeat(np.array([rng.random() for _ in range(tabuas)])[t], W, 1)
    an = .5 + .5 * np.sin((ond * 9 + d * 7 + y * 6) * 2 * np.pi); an = an ** 1.5
    k = np.clip(.30 * an + .55 * fib + .22 * (d - .5) + .02, 0, 1); a = mistura(escura, clara, k)
    a *= (.80 + .32 * poro)[..., None]
    v = (y * tabuas) % 1; q = np.minimum(v, 1 - v) * H / tabuas   # a junta entre as tábuas: um sulco fino e a aresta que pega luz
    a *= (1 - .78 * np.exp(-(q / 1.3) ** 2))[..., None]; a += (.07 * np.exp(-((v * H / tabuas - 3.2) / 1.2) ** 2))[..., None] * np.array(junta)
    grava(a, nome, 80)
madeira((.36, .215, .125), (.115, .062, .038), (1, .8, .5), 'madeira')
madeira((.66, .43, .245), (.30, .165, .085), (1, .85, .6), 'tabua', 2)
# pergaminho: a pele raspada, manchas lentas e fibras finas
m = ruido(H, W, 1, 1, 1.7); f = ruido(H, W, 1.4, 1, .75); f2 = ruido(H, W, 1, 3, .9)
k = np.clip(.62 * m + .28 * f + .2 * f2 - .05, 0, 1); a = mistura((.70, .55, .34), (.945, .87, .70), k)
grava(a, 'pergaminho', 78)
