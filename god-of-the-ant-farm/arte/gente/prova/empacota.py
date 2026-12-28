"""empacota: a escultura (um .npz com v, f, n: o do cabeca.py) → um pacote que o palco.js lê, para a ver em barro dentro do motor do jogo.
    python arte/gente/prova/empacota.py SAIDA.js pai=MODELO.npz filha=MODELO.npz
O pacote de verdade — a gaiola do jogo, os níveis, o relevo assado — é do malha.py; este é a régua."""
import sys, json, base64
import numpy as np
b = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def um(arq):
    z = np.load(arq); v = z['v'].astype(np.float64); n = z['n'].astype(np.float64); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    lo, hi = v.min(0), v.max(0); q = np.round((v - lo) / np.maximum(hi - lo, 1e-9) * 65535).astype('<u2')
    return dict(nv=int(len(v)), caixa=[float(x) for x in (*lo, *hi)], v=b(q), n=b(np.round(n * 127).astype('i1')), i=b(z['f'].astype('<u4')))
if __name__ == '__main__':
    s = ''.join(f"window.__GP.pacote({json.dumps(k)}, {json.dumps(um(a))});\n" for k, a in (x.split('=', 1) for x in sys.argv[2:])); open(sys.argv[1], 'w').write(s); print(f'{sys.argv[1]}: {len(s) / 1048576:.1f} MiB')
