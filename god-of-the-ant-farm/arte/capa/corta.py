#!/usr/bin/env python3
# corta: das doze fotografias das salas do trono (arte/capa/fotografa.js: cada povo de dia e de noite, do mesmo olho, à porta) às figuras da
# abertura do jogo (js/abertura.js, D-1079), em WebP: a larga (16:9, o PC e o tablete) e a alta (9:16, o meio da mesma fotografia: o celular),
# cada conjunto debaixo do seu peso — a mesma qualidade para as doze, a maior que cabe —, e o js/capa.js, o que a abertura precisa de saber
# delas antes de as ver: a hora de cada uma, onde fica o trono, as cores da sala enquanto a figura não chega, e onde estão as chamas.
#   python arte/capa/corta.py PASTA [--jogo PASTA_DO_JOGO] [--larga 1920] [--alta 1440] [--mb 2.95] [--mb-alta 1.45] [--ver FOLHA.jpg] [--so-dados]
#   (--q N, --q-alta N: começa por essa qualidade em vez de a procurar)
# A PASTA tem <povo>-dia.png e <povo>-noite.png (16:9; nunca se amplia o que é menor) e o fotos.json (arte/capa/medidas.js: as horas, o trono e
# as chamas de cada sala, na fração da fotografia). Precisa do Pillow (com WebP) e do NumPy.
import argparse, hashlib, io, json, os, sys
import numpy as np
from PIL import Image

POVOS = ['grego', 'egipcio', 'romano', 'asteca', 'nordico', 'classico']  # (the order of the opening, and of the day)
HORAS = ['noite', 'dia']
ap = argparse.ArgumentParser(description='as figuras da abertura, das doze fotografias')
ap.add_argument('pasta'); ap.add_argument('--jogo', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ap.add_argument('--larga', type=int, default=1920); ap.add_argument('--alta', type=int, default=1440)
ap.add_argument('--mb', type=float, default=2.95); ap.add_argument('--mb-alta', type=float, default=1.45)
ap.add_argument('--q', type=int, default=0); ap.add_argument('--q-alta', type=int, default=0); ap.add_argument('--ver'); ap.add_argument('--so-dados', action='store_true')
A = ap.parse_args(); SAI = os.path.join(A.jogo, 'capa'); DADOS = os.path.join(A.jogo, 'js', 'capa.js')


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


def webp(im, q, m): b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=m); return b.getvalue()


# one quality for the twelve — a hall never finer than its neighbour —, the best that keeps them all under the weight: sought with the quick
# coder on four of them (a rich hall and a plain one, by day and at night), then the twelve made with the careful one, a step down while they do not fit
def corta(nome, corte, teto, q):
    figs = {(p, h): corte(abre(p, h)) for p in POVOS for h in HORAS}; im = next(iter(figs.values())); d = os.path.join(SAI, nome); os.makedirs(d, exist_ok=True)
    if not q:
        lo, hi, q = 30, 92, 30; am = [(p, h) for p in ('egipcio', 'nordico') for h in HORAS]
        while lo <= hi:
            m = (lo + hi) // 2
            if sum(len(webp(figs[k], m, 2)) for k in am) * 3 <= teto: q = m; lo = m + 1
            else: hi = m - 1
        q = min(92, q + 2)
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


med = json.load(open(os.path.join(A.pasta, 'fotos.json'), encoding='utf8'))['povos']
velho = {}
if A.so_dados and os.path.exists(DADOS): velho = json.loads(open(DADOS, encoding='utf8').read().split('.CAPA = ', 1)[1].rsplit(';', 1)[0])
tam = {'larga': velho.get('larga'), 'alta': velho.get('alta')} if A.so_dados else {'larga': corta('larga', larga, int(A.mb * 1e6), A.q), 'alta': corta('alta', alta, int(A.mb_alta * 1e6), A.q_alta)}
povos = {p: {'dia': med[p]['dia'], 'noite': med[p]['noite'], 'trono': med[p]['trono'], 'cor': cores(p), 'fogo': med[p]['fogo']} for p in POVOS}
with open(DADOS, 'w', encoding='utf8') as f:
    f.write("'use strict';\n// Feito por arte/capa/corta.py: não se edita à mão. O que a abertura (js/abertura.js) sabe das suas fotografias (capa/larga, capa/alta: <povo>-dia.webp,\n")
    f.write('// <povo>-noite.webp): o tamanho de cada conjunto; de cada povo a hora das duas, os pés e o assento do trono, as cores da sala à noite (da abóbada ao\n')
    f.write('// chão) e as chamas — [x, y, raio, b braseiro | c candelabro | l lareira] —, tudo na fração da fotografia (x da largura, y da altura; o raio, da altura).\n')
    corpo = ',\n'.join('  ' + json.dumps(p) + ': ' + json.dumps(povos[p], separators=(',', ':')) for p in POVOS)
    f.write('window.G = window.G || {}; // (it runs before all the others)\nG.CAPA = {"larga":%s,"alta":%s,"povos":{\n%s\n}};\n' % (json.dumps(tam['larga']), json.dumps(tam['alta']), corpo))
print('js/capa.js:', os.path.getsize(DADOS), 'bytes')
if A.ver:
    S = Image.new('RGB', (6 * 200, 2 * 356))
    for i, p in enumerate(POVOS):
        for j, h in enumerate(HORAS): S.paste(Image.open(os.path.join(SAI, 'alta', f'{p}-{h}.webp')).convert('RGB').resize((200, 356), Image.LANCZOS), (i * 200, j * 356))
    S.save(A.ver, quality=88)
