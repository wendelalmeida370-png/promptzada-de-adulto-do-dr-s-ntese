# mesa_grega: o tampo de oliveira escura e o tapete no barro e no negro dos vasos (o mármore de antes lia-se como piso de cozinha).
#   python oficina/mesa_grega.py — faz arte/mesa/grego-tampo.webp e -r.jpg do nada, e tinge o grego-tapete.webp feito pela mesa.py (rode a mesa.py grego antes; uma vez só)
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from mesa import JOGO, grava, ruido, usa
N = 1024; y, x = np.mgrid[0:N, 0:N].astype(np.float32); LUZ = np.array([.3, .59, .11], np.float32)
mx = lambda a, b, k: a + (b - a) * k[..., None]; C = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def ruido_v(i):
    q = np.random.default_rng(40 + i).standard_normal((N, N)).astype(np.float32); q = gaussian_filter(q, (150, 30), mode='wrap'); q -= q.min(); return q / q.max()


def oliveira():
    """Cinco tábuas de oliveira: o veio que corre e se enrola nos nós, os riscos quase negros, a junta de cera."""
    cor = np.zeros((N, N, 3), np.float32); alt = np.zeros((N, N), np.float32); lim = np.array([0, 214, 418, 610, 826, N]); r = np.random.default_rng(31)
    for i in range(5):
        a, b = lim[i], lim[i + 1]; ox, oy = r.integers(0, N, 2); on = np.roll(ruido_v(i), (oy, ox), (0, 1)); fi = ruido(N, N, (2.2,), 60 + i)
        fio = np.asarray(Image.fromarray(np.random.default_rng(80 + i).random((N, N)).astype(np.float32)), np.float32); fio = gaussian_filter(fio, (26, .8), mode='wrap'); fio = (fio - fio.mean()) / fio.std()
        u = x + (on - .5) * 170                                                 # (o desenho: anéis esticados que se dobram)
        for _ in range(3):                                                       # os nós: o veio dá a volta neles
            cx, cy = r.uniform(a + 30, b - 30), r.uniform(0, N); dy = (y - cy + N / 2) % N - N / 2; d = np.hypot((x - cx), dy * .45); u = u + 46 * np.exp(-(d / 46) ** 2) * np.sign(x - cx + .01)
        an = .5 + .5 * np.sin(u * .155 + fio * .55); fino = .5 + .5 * np.sin(u * .47 + 2 * on + fio * .8); q = mx(np.broadcast_to(C('#4a2f16'), cor.shape), np.broadcast_to(C('#83592a'), cor.shape), an ** 1.3 * .72 + .28 * fino)
        esc = np.clip((np.sin(u * .052 + 1.7 * i) - .62) / .3, 0, 1) * np.clip(.75 + fio * .3, 0, 1); q = mx(q, np.broadcast_to(C('#1c1208'), cor.shape), esc * .55)
        q = q * (.86 + .16 * fi)[..., None] * r.uniform(.84, 1.08); m = (x >= a) & (x < b); cor[m] = q[m]; alt[m] = (an * .35 + fio * .05 - esc * .3)[m]
    dj = np.min([np.abs((x - l + N / 2) % N - N / 2) for l in lim[:-1]], 0); j = np.clip(1 - dj / 2.6, 0, 1); cor *= (1 - .78 * j - .22 * np.clip(1 - dj / 9, 0, 1))[..., None]; alt -= 2.2 * np.clip(1 - dj / 5, 0, 1)
    alt = gaussian_filter(alt, .8, mode='wrap'); gx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)); gy = (np.roll(alt, -1, 0) - np.roll(alt, 1, 0))
    return np.dstack([cor * .72, np.clip(.5 + gx * .35, 0, 1), np.clip(.5 + gy * .35, 0, 1), np.clip(.44 + .16 * (1 - cor.mean(-1) * 2) + j * .3, .2, 1)])


def tapete():
    """O mesmo desenho, nas cores do vaso: o pano cinzento vira barro queimado, a rosa e as folhas ficam de osso, o azul desce."""
    f = os.path.join(JOGO, 'arte', 'mesa', 'grego-tapete.webp'); im = np.asarray(Image.open(f).convert('RGBA'), np.float32) / 255; a, al = im[..., :3], im[..., 3]; n = a.shape[0]; l = a @ LUZ
    Y, X = np.mgrid[0:n, 0:n].astype(np.float32) / n; d = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)); azul = np.clip((a[..., 2] - a[..., 0]) * 7, 0, 1); ouro = np.clip((a[..., 0] - a[..., 2] - .16) * 6, 0, 1)
    claro = np.clip((l - .22) / .34, 0, 1); fora = np.clip((.205 - d) / .004, 0, 1); barro = mx(np.broadcast_to(C('#17100b'), a.shape), np.broadcast_to(C('#a4502a'), a.shape), claro)
    meio = mx(np.broadcast_to(C('#0d2140'), a.shape) * (.7 + .9 * l[..., None]) * 1.5, np.broadcast_to(C('#d9c7a0'), a.shape) * (.45 + .9 * claro[..., None]), 1 - azul); meio = mx(meio, a * np.array([1.12, 1., .85]), ouro)
    borda = mx(barro, np.broadcast_to(C('#101a2c'), a.shape) * (.8 + l[..., None]), azul * .9); borda = mx(borda, a * np.array([1.15, .98, .7]), ouro * (d > .09)); c = mx(meio, borda, fora)
    Image.fromarray(np.uint8(np.clip(np.dstack([c, al]), 0, 1) * 255 + .5)).save(f, quality=82, method=6); print('grego-tapete', os.path.getsize(f) // 1024, 'KB')


if __name__ == '__main__': grava('grego-tampo', usa(oliveira(), 13, .35), qc=80, qr=78); tapete()
