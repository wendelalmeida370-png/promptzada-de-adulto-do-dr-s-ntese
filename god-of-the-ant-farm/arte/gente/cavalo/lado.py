"""lado: the horse of the game today beside this one: the same gait, the same speed, one ground, one light, one clay. Today's is posed by the game's own code (hoje.js).
    VENV/bin/python arte/gente/cavalo/lado.py PASTA_DO_MODELO SAIDA.mp4 [so=passo,trote,galope] [seg=2.4] [modelo=pagina] [foto=QUADRO] [tmp=PASTA]"""
import json, os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import numpy as np, barro, lampada, filme as F, pele as P
VEL = dict(passo=1.5, trote=3.2, galope=11.); LEG = dict(passo='passo  1,5 m/s', trote='trote  3,2 m/s', galope='galope  11 m/s'); FPS, W, H, D = 30, 1280, 720, 3.30  # (D: metres from one to the other; the game walks up to 1.67 m/s and trots up to 3.5)


def hoje(v, n, tmp):
    """Today's horse in its places, in the same clay: the hair and the hooves darker, the eyes black, as its own zones say."""
    a = os.path.join(tmp, 'hoje.json'); subprocess.run(['node', os.path.join(AQUI, 'hoje.js'), a, str(v), str(FPS), str(n)], check=True); j = json.load(open(a)); X = np.fromfile(a + '.f32', '<f4').reshape(n, j['pontos'], 3).astype(float); z = np.array(j['zona'])
    c = np.tile(np.array([.40, .375, .35]) * (.84, .77, .69), (len(z), 1)); c[z == 6] = np.array([.255, .236, .218]) * (.50, .44, .40); c[z == 4] *= .66; olho = (z == 1) | (z == 2); c[olho] = (.012, .011, .010); return X, np.array(j['idx']).reshape(-1, 3), c, np.where(olho, .16, .55)


def cena(m, nome, n, tmp):
    v = VEL[nome]; q = P.quadros(os.path.join(tmp, 'lado.f32'), v=v, n=n, fps=FPS); X, f, c, k = hoje(v, n, tmp); poe = lambda g, z: dict(g, v=g['v'] + np.array([0, 0, z]))
    return lambda i: [poe(dict(v=X[i], f=f, n=P.normais(X[i], f), c=c, k=k), -D / 2), poe(F.veste(m, q, i), D / 2), F.terra(v * i / FPS, -4.1, 4.1, -4.9)]


if __name__ == '__main__':
    k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); pasta, saida = [a for a in sys.argv[1:] if '=' not in a]; tmp = k.get('tmp', pasta); os.makedirs(tmp, exist_ok=True); m = P.abre(os.path.join(pasta, 'cavalo-%s.npz' % k.get('modelo', 'estudio'))); quer = k.get('so', 'passo,trote,galope').split(','); n = int(float(k.get('seg', 2.4)) * FPS); C = [cena(m, a, n, tmp) for a in quer]; t = time.time()
    lampada.mira(F.LUZ, -90, 5); jeito = dict(giro=-90, alto=5, nome=F.LUZ, alvo=(0, 1.0, 0), campo=3.92, fov=14)
    def pinta(im, i): barro._escreve(im, (14, 10), LEG[quer[min(i // n, len(quer) - 1)]], tam=18); barro._escreve(im, (238, 684), 'o cavalo do jogo, hoje', tam=18); barro._escreve(im, (837, 684), 'o cavalo novo, no barro', tam=18); return im
    if 'foto' in k: i = int(k['foto']); pinta(barro.Cena(C[i // n](i % n), 96, 800).foto(w=W, h=H, **jeito), i).save(saida, quality=92)
    else: print(barro.filme(saida, lambda i: C[i // n](i % n), n * len(quer), FPS, W, H, 72, 800, pinta=pinta, **jeito), '%.0f s' % (time.time() - t))
