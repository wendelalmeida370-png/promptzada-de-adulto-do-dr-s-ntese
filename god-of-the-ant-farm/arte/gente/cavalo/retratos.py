# retratos: the horse before the studio's lens — the eight pictures by which it is judged.
#   python arte/gente/cavalo/retratos.py CAVALO.npz PASTA [so=perfil,frente] [dirs=224]
import os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI)]
import barro
A = lambda x, y, z: (x, y, z)
FOTOS = {'tres-quartos': dict(giro=44, alto=3, campo=2.36, alvo=A(0, 1.03, .10), w=1400, h=1400), 'perfil': dict(giro=90, alto=0, campo=2.36, alvo=A(0, 1.05, .10), w=1500, h=1400), 'frente': dict(giro=4, alto=2, campo=2.36, alvo=A(0, 1.04, .2), w=900, h=1400), 'costas': dict(giro=196, alto=4, campo=2.30, alvo=A(0, 1.02, 0), w=900, h=1400),
         'cabeca': dict(giro=66, alto=1, campo=.86, alvo=A(.10, 1.76, 1.10), w=1400, h=1400), 'pernas': dict(giro=66, alto=3, campo=1.10, alvo=A(0, .46, .0), w=1700, h=1000), 'fogo': dict(giro=52, alto=1, campo=2.36, alvo=A(0, 1.03, .10), w=1400, h=1400, nome='fogo')}
if __name__ == '__main__':
    k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); r = [a for a in sys.argv[1:] if '=' not in a]; m = dict(np.load(r[0])); so = k['so'].split(',') if 'so' in k else [*FOTOS, 'folha']; dirs = int(k.get('dirs', 224)); t = time.time()
    for grupo, chao in (([n for n in so if n in FOTOS and n != 'fogo'], [barro.chao(-1.6, 1.6, -1.9, 2.2, .04)]), ([n for n in so if n == 'fogo'], [])):  # (the studio's fire burns below the lens: a floor would hide the legs from it)
        if grupo: C = barro.Cena([m] + chao, dirs, int(k.get('res', 1400)))
        for n in grupo: C.foto(**FOTOS[n]).save(os.path.join(r[1], n + '.jpg'), quality=93); print(n, '%.0f s' % (time.time() - t), flush=True)
    if 'folha' in so: barro.folha(os.path.join(r[1], 'folha.jpg'), [('', [m, barro.chao(-1.6, 1.6, -1.9, 2.2, .04)])], lado=430, dirs=dirs, campo=2.5, alvo=(0, 1.02, .1), prop=1.0); print('folha', '%.0f s' % (time.time() - t))
