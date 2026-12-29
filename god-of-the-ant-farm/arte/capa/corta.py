#!/usr/bin/env python3
# corta: das doze fotografias das salas do trono (arte/capa/fotografa.js: cada povo de dia e de noite, do mesmo olho, à porta) às figuras da
# abertura do jogo (js/abertura.js, D-1079), em WebP: a larga (16:9, o PC e o tablete) e a alta (9:16, o meio da mesma fotografia: o celular),
# cada conjunto debaixo do seu peso — a mesma qualidade para as doze, a maior que cabe —, e o js/capa.js, o que a abertura precisa de saber
# delas antes de as ver: a hora de cada uma, onde fica o trono, as cores da sala enquanto a figura não chega, onde estão as chamas, e o véu do
# dia: o dia é revelado mais claro do que foi tirado (mais abaixo, `veu`), e o véu devolve a fotografia exata quando a sala abre.
#   python arte/capa/corta.py PASTA [--jogo PASTA_DO_JOGO] [--larga 1920] [--alta 1440] [--mb 2.95] [--mb-alta 1.45] [--ver FOLHA.jpg] [--so-dados]
#   (--q N, --q-alta N: começa por essa qualidade em vez de a procurar)
# A PASTA tem <povo>-dia.png e <povo>-noite.png (16:9; nunca se amplia o que é menor) e o fotos.json (arte/capa/medidas.js: as horas, o trono e
# as chamas de cada sala, na fração da fotografia); e, se o estúdio o disse, o relogio.json (o segundo do relógio dos fogos em que cada uma foi tirada:
# a sala viva começa com as mesmas chamas, L-2319am). Precisa do Pillow (com WebP) e do NumPy.
import argparse, base64, io, json, os, sys
import numpy as np
from PIL import Image, ImageFilter

POVOS = ['grego', 'egipcio', 'romano', 'asteca', 'nordico', 'classico']  # (the order of the opening, and of the day)
HORAS = ['noite', 'dia']
ap = argparse.ArgumentParser(description='as figuras da abertura, das doze fotografias')
ap.add_argument('pasta'); ap.add_argument('--jogo', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ap.add_argument('--larga', type=int, default=1920); ap.add_argument('--alta', type=int, default=1440)
ap.add_argument('--mb', type=float, default=2.95); ap.add_argument('--mb-alta', type=float, default=1.45)
ap.add_argument('--q', type=int, default=0); ap.add_argument('--q-alta', type=int, default=0); ap.add_argument('--ver'); ap.add_argument('--so-dados', action='store_true')
A = ap.parse_args(); SAI = os.path.join(A.jogo, 'capa'); DADOS = os.path.join(A.jogo, 'js', 'capa.js')
med = json.load(open(os.path.join(A.pasta, 'fotos.json'), encoding='utf8'))['povos']  # (arte/capa/medidas.js)
REL = os.path.join(A.pasta, 'relogio.json'); rel = json.load(open(REL, encoding='utf8')) if os.path.exists(REL) else {}  # (arte/capa/fotografa.js)


def abre(povo, hora):
    f = os.path.join(A.pasta, f'{povo}-{hora}.png')
    if not os.path.exists(f): sys.exit(f'FALHOU: falta a fotografia {f}')
    im = Image.open(f).convert('RGB')
    if abs(im.width / im.height - 16 / 9) > 0.004: sys.exit(f'FALHOU: {f} não é 16:9 ({im.width}×{im.height}): o corte da abertura conta com isso')
    return im


# the wide cut is the whole photograph; the tall one its middle, nine by sixteen, at the photograph's full height (the field of the eye: 74°)
def larga(im): w = min(A.larga, im.width); return im if w == im.width else im.resize((w, round(w * 9 / 16)), Image.LANCZOS)
def alta(im):
    h = min(A.alta, im.height); w = round(h * 9 / 16 / 2) * 2; W = im.height * w / h
    return im.resize((w, h), Image.LANCZOS, box=((im.width - W) / 2, 0, (im.width + W) / 2, im.height))


# the day, developed. Where the slats look — the middle of a hall — there is no window: its noon is dimmer than its own fires (the Greek hall's by a fifth, the Norse by a
# tenth), and a day passing over the six thrones passed unseen (L-2319p). So each day is opened as a print is, by a gain that is the strongest at the vault and falls to
# the floor — the day comes from above, the light of the night from below —, smooth, and none where a flame has no room for it: it keeps its colour. MAIS: how much
# lighter than its own night the middle of a hall is by day. The gain is kept as a black veil on a small grid, D' = D / (1 - veil): laid over the print it gives the
# photograph back, and the hall alive behind it is the one that was photographed (js/abertura.js, .ab-tom). TETO: the ceiling of bare boards of the north, that the
# opening keeps in its shade (css/style.css): no gain there, and out of the count
MAIS, GRADE, TETO = 1.34, (48, 27), {'nordico': .27}
def estica(a, w, h): return np.asarray(Image.fromarray(a.astype(np.float32), 'F').resize((w, h), Image.BILINEAR))
def meio(n, t=0): h, w = n.shape[:2]; return float((n[round(h * t):round(h * .7), round(w * .418):round(w * .582)] @ np.array([.2126, .7152, .0722], np.float32)).mean())
def abre_luz(n, a): return n * np.minimum(1 / (1 - a[..., None]), np.maximum(252 / np.maximum(n.max(2, keepdims=True), 1), 1))  # (a: the veil, as large as n)
def suaviza(a):
    p = np.pad(a, 2, mode='edge'); k = np.array([1, 4, 6, 4, 1]) / 16
    for eixo in (0, 1): p = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), eixo, p)
    return p[2:-2, 2:-2]
def veu(povo):
    d, n = (np.asarray(abre(povo, h).resize((960, 540), Image.BOX)).astype(np.float32) for h in ('dia', 'noite')); w, h = GRADE
    # (how bright the brightest thing round each point is, but for the smallest: a candle's flame may lose its colour, a hearth's may not)
    hi = Image.fromarray(d.max(2).astype('uint8')).filter(ImageFilter.BoxBlur(1.5)).resize((480, 270), Image.BOX).filter(ImageFilter.MaxFilter(9)); cabe = np.clip(1 - np.asarray(hi.resize(GRADE, Image.BOX)).astype(np.float32) / 246, 0, 1)
    # (and what is bright and wide — a brazier's fire, the sky in a window, the sun on a column — has to come back whole: a flame opened to its white and veiled again was a
    # quarter dimmer than the photograph's, and leapt when the hall alive took its place, L-2319ak. No gain over it, nor so near that the smoothing or the grid's stretch bring one)
    vivo = Image.fromarray(d.max(2).astype('uint8')).filter(ImageFilter.BoxBlur(1)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9)); vivo = Image.fromarray(np.asarray(vivo).reshape(h, 540 // h, w, 960 // w).max((1, 3)))
    vivo = np.asarray(vivo.filter(ImageFilter.MaxFilter(5))).astype(np.float32); cabe = np.where(vivo >= 236, np.minimum(cabe, np.clip(1 - vivo / 250, 0, 1)), cabe)
    y = (np.arange(h)[:, None] + .5) / h; cai = np.interp(y, [0, .35, .68, 1], [1.25, 1, .72, .72]); t = TETO.get(povo, 0); alvo = meio(n, t) * MAIS; lo, hi = 0, 1.2
    if t: cai = cai * np.interp(y, [0, t - .05, t + .05, 1], [.15, .15, 1, 1])
    for _ in range(12):
        k = (lo + hi) / 2; a = np.round(suaviza(np.minimum(np.repeat(1 - 1 / (1 + k * cai), w, 1), cabe)) * 255) / 255
        if meio(abre_luz(d, estica(a, 960, 540)), t) < alvo: lo = k
        else: hi = k
    g = estica(a, 960, 540); volta = abre_luz(d, g).clip(0, 255) * (1 - g[..., None]); Y, X = np.mgrid[0:540, 0:960] + .5; L = np.array([.2126, .7152, .0722], np.float32); fogo = []
    for fx, fy, r, k in med[povo]['fogo']:
        if k != 'c': m = np.hypot(X - fx * 960, Y - fy * 540) < r * 540; fogo.append(float((volta[m] @ L).mean() / (d[m] @ L).mean()))
    pior = min(fogo, default=1)
    if pior < .98: sys.exit(f'FALHOU: {povo}: debaixo do véu um fogo do dia volta a {pior * 100:.0f} % da luz que tem na fotografia')
    print(f'{povo}: o dia {meio(d):.0f} -> {meio(abre_luz(d, g)):.0f} (a noite {meio(n):.0f}), o véu de {a.min():.2f} a {a.max():.2f}; os fogos voltam a {pior * 100:.0f} %'); return a
VEUS = {}
def revela(corte, povo, hora):  # (the cut of a photograph; a day's, developed: the tall cut takes the middle of the same veil)
    im = corte(abre(povo, hora))
    if hora != 'dia': return im
    if povo not in VEUS: VEUS[povo] = veu(povo)
    w, h = im.size; W = round(h * 16 / 9); a = estica(VEUS[povo], W, h)[:, (W - w) // 2:(W - w) // 2 + w]
    return Image.fromarray((abre_luz(np.asarray(im).astype(np.float32), a) + .5).clip(0, 255).astype('uint8'))
def veu_png(a):
    b = io.BytesIO(); al = Image.fromarray(np.round(a * 255).astype('uint8'), 'L'); Image.merge('LA', (Image.new('L', al.size, 0), al)).save(b, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


def webp(im, q, m): b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=m); return b.getvalue()


# one quality for the twelve — a hall never finer than its neighbour —, the best that keeps them all under the weight: sought with the quick
# coder on four of them (a rich hall and a plain one, by day and at night), then the twelve made with the careful one, a step down while they do not fit
def corta(nome, corte, teto, q):
    figs = {(p, h): revela(corte, p, h) for p in POVOS for h in HORAS}; im = next(iter(figs.values())); d = os.path.join(SAI, nome); os.makedirs(d, exist_ok=True)
    if not q:
        lo, hi, q = 30, 92, 30; am = [(p, h) for p in ('egipcio', 'nordico') for h in HORAS]
        while lo <= hi:
            m = (lo + hi) // 2
            if sum(len(webp(figs[k], m, 2)) for k in am) * 3 <= teto: q = m; lo = m + 1
            else: hi = m - 1
        q = min(92, q + 8)  # (the four told by the quick coder say a little more than the twelve weigh)
    while True:
        feitas = {}; peso = 0
        for k, f in figs.items():
            feitas[k] = webp(f, q, 6); peso += len(feitas[k])
            if peso > teto: break
        if peso <= teto: break
        q -= 1
        if q < 25: sys.exit(f'FALHOU: as figuras do conjunto «{nome}» não cabem em {teto} bytes')
    for (p, h), b in feitas.items(): open(os.path.join(d, f'{p}-{h}.webp'), 'wb').write(b)
    print(f'{nome}: 12 figuras de {im.width}×{im.height}, qualidade {q}, {peso / 1e6:.2f} MB (a maior, {max(map(len, feitas.values())) // 1000} KB)')
    return [im.width, im.height]


# the colours of a hall by its fires, from the vault to the floor — what its slat shows until the picture comes (and if it never does)
def cores(povo):
    n = np.asarray(abre(povo, 'noite').resize((192, 108), Image.BOX)).astype(np.float32); f = n[:, 72:120]; out = []
    for y in (4, 22, 40, 58, 74, 90, 104): c = f[max(0, y - 6):y + 6].mean((0, 1)) * 0.8; out.append('#%02x%02x%02x' % tuple(int(round(v)) for v in c))
    return out



# how light a photograph is, of 255, by how much of it a screen shows: of its middle as wide as k sixteenths of it (a narrower screen), then as high as k ninths (a wider
# one). The eye of the hall alive opens to it before the photograph gives way (js/passeio.js, naFoto)
def luz(povo, hora):
    l = np.asarray(abre(povo, hora).resize((320, 180), Image.BOX)).astype(np.float32) @ np.array([.2126, .7152, .0722], np.float32)
    return [[round(float(l[:, 160 - 10 * k:160 + 10 * k].mean()), 1) for k in range(1, 17)], [round(float(l[90 - 10 * k:90 + 10 * k].mean()), 1) for k in range(1, 10)]]


velho = {}
if A.so_dados and os.path.exists(DADOS): velho = json.loads(open(DADOS, encoding='utf8').read().split('.CAPA = ', 1)[1].rsplit(';', 1)[0])
tam = {'larga': velho.get('larga'), 'alta': velho.get('alta')} if A.so_dados else {'larga': corta('larga', larga, int(A.mb * 1e6), A.q), 'alta': corta('alta', alta, int(A.mb_alta * 1e6), A.q_alta)}
povos = {p: {'dia': med[p]['dia'], 'noite': med[p]['noite'], 'trono': med[p]['trono'], 'cor': cores(p), 'fogo': med[p]['fogo'], 'chama': {h: rel[f'{p}-{h}'] for h in ('dia', 'noite') if f'{p}-{h}' in rel}, 'luz': {h: luz(p, h) for h in ('dia', 'noite')}, 'veu': veu_png(VEUS[p]) if p in VEUS else velho['povos'][p]['veu']} for p in POVOS}
with open(DADOS, 'w', encoding='utf8') as f:
    f.write("'use strict';\n// Feito por arte/capa/corta.py: não se edita à mão. O que a abertura (js/abertura.js) sabe das suas fotografias (capa/larga, capa/alta: <povo>-dia.webp,\n")
    f.write('// <povo>-noite.webp): o tamanho de cada conjunto; de cada povo a hora das duas, os pés e o assento do trono, as cores da sala à noite (da abóbada ao\n')
    f.write('// chão), as chamas — [x, y, raio, b braseiro | c candelabro | l lareira] —, tudo na fração da fotografia (x da largura, y da altura; o raio, da altura);\n// o segundo do relógio dos fogos em que cada uma foi tirada; quão clara é cada fotografia, de 255 (o seu meio, por dezesseis avos da largura e por nonos da altura); e o véu que devolve a do dia, revelada mais clara para a abertura.\n')
    corpo = ',\n'.join('  ' + json.dumps(p) + ': ' + json.dumps(povos[p], separators=(',', ':')) for p in POVOS)
    f.write('window.G = window.G || {}; // (it runs before all the others)\nG.CAPA = {"larga":%s,"alta":%s,"povos":{\n%s\n}};\n' % (json.dumps(tam['larga']), json.dumps(tam['alta']), corpo))
print('js/capa.js:', os.path.getsize(DADOS), 'bytes')
if A.ver:
    S = Image.new('RGB', (6 * 200, 2 * 356))
    for i, p in enumerate(POVOS):
        for j, h in enumerate(HORAS): S.paste(Image.open(os.path.join(SAI, 'alta', f'{p}-{h}.webp')).convert('RGB').resize((200, 356), Image.LANCZOS), (i * 200, j * 356))
    S.save(A.ver, quality=88)
