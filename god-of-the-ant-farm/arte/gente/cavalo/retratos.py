# retratos: the horse before the studio's lens — the eleven pictures by which it is judged.
#   python arte/gente/cavalo/retratos.py CAVALO.npz PASTA [so=perfil,frente] [dirs=420]
#   python arte/gente/cavalo/retratos.py resumo ENTREGA        one sheet of what is there already: ENTREGA/forma/*.jpg and the twelve moments of each gait -> ENTREGA/folha.jpg
import os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import barro, lampada
A = lambda x, y, z: (x, y, z)
# (brilho: where the small lamp of the eye stands, degrees from the lens — its window falls on the part of the globe that this portrait sees; from most sides the common one does)
FOTOS = {'tres-quartos': dict(lamp=(-32, 50), brilho=(106, 4), giro=44, alto=3, campo=2.36, alvo=A(0, 1.03, .10), w=1400, h=1400), 'perfil': dict(brilho=(12, 25), giro=90, alto=0, campo=2.36, alvo=A(0, 1.05, .18), w=1500, h=1400), 'frente': dict(giro=4, alto=2, campo=2.36, alvo=A(0, 1.04, .2), w=900, h=1400), 'costas': dict(giro=196, alto=4, campo=2.30, alvo=A(0, 1.02, 0), w=900, h=1400),
         'cabeca': dict(lamp=(-32, 46), brilho=(64, 12), giro=66, alto=1, campo=.86, alvo=A(.10, 1.76, 1.10), w=1400, h=1400), 'crina': dict(lamp=(32, 46), giro=-60, alto=1, campo=1.04, alvo=A(-.04, 1.70, .95), w=1400, h=1400), 'outro-lado': dict(lamp=(32, 50), giro=-46, alto=3, campo=2.36, alvo=A(0, 1.03, .10), w=1400, h=1400), 'pernas': dict(giro=66, alto=3, campo=1.10, alvo=A(0, .46, .0), w=1700, h=1000), 'fogo': dict(giro=50, alto=2, campo=2.40, alvo=A(0, 1.02, .10), w=1400, h=1400, nome='fogueira'),
         'olho': dict(lamp=(-36, 46), brilho=(-15, 23), giro=99, alto=-2, campo=.108, fov=12, alvo=A(.204, 1.7235, 1.103), w=1400, h=1000, perto=.30)}  # (perto: only what is so near the middle, on a net and a lamp's grain of its own)
def resumo(pasta, W=2960, alto=1180, faixa=400):
    """The delivery on one sheet: three portraits, and six moments of each gait under them."""
    from PIL import Image
    im = Image.new('RGB', (W, alto + 3 * (faixa + 12)), (30, 31, 33)); x = 0
    for n, l in (('tres-quartos', alto), ('cabeca', alto), ('frente', W - 2 * alto)): a = Image.open(os.path.join(pasta, 'forma', n + '.jpg')); a = a.resize((round(a.width * alto / a.height), alto), Image.LANCZOS); c = (a.width - l) // 2; im.paste(a.crop((c, 0, c + l, alto)), (x, 0)); x += l
    for j, (n, leg) in enumerate((('passo', 'passo'), ('trote', 'trote'), ('galope', 'galope'))):
        a = Image.open(os.path.join(pasta, n + '.jpg')); w, h = a.width // 12, a.height; y = alto + 12 + j * (faixa + 12)
        for i in range(6): x0, x1 = round(i * W / 6), round((i + 1) * W / 6); im.paste(a.crop((2 * i * w, 0, 2 * i * w + w, h)).resize((x1 - x0, faixa), Image.LANCZOS), (x0, y))
        barro._escreve(im, (16, y + faixa - 44), leg, tam=26)
    im.save(os.path.join(pasta, 'folha.jpg'), quality=91); print(im.size)


if __name__ == '__main__' and sys.argv[1] == 'resumo': resumo(sys.argv[2])
elif __name__ == '__main__':
    k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); r = [a for a in sys.argv[1:] if '=' not in a]; m = dict(np.load(r[0])); os.makedirs(r[1], exist_ok=True); so = k['so'].split(',') if 'so' in k else [*FOTOS, 'folha']; dirs = int(k.get('dirs', 420)); t = time.time(); brilho = lampada.BRILHO
    for n in so:
        if n not in FOTOS: continue
        q = {'nome': 'sela', **FOTOS[n]}; lampada.mira(q['nome'], q['giro'], q['alto'], q.pop('lamp', None)); perto = q.pop('perto', None); lampada.BRILHO = q.pop('brilho', brilho)
        if perto: f = m['f']; barro.Cena([dict(m, f=f[(np.linalg.norm(m['v'] - q['alvo'], axis=1) < perto)[f].all(1)])], dirs, int(k.get('res', 1400))).foto(**q).save(os.path.join(r[1], n + '.jpg'), quality=94); print(n, '%.0f s' % (time.time() - t), flush=True); continue
        barro.Cena([m, lampada.chao(cor=(.150, .128, .108), ate=4.0) if n == 'fogo' else lampada.chao()], 2 * dirs if n == 'fogo' else dirs, int(k.get('res', 1400))).foto(**q).save(os.path.join(r[1], n + '.jpg'), quality=93); print(n, '%.0f s' % (time.time() - t), flush=True)
    if 'folha' in so: lampada.mira(); barro.folha(os.path.join(r[1], 'folha.jpg'), [('', m)], lado=430, dirs=dirs, campo=2.5, alvo=(0, 1.02, .1), prop=1.0); print('folha', '%.0f s' % (time.time() - t))
