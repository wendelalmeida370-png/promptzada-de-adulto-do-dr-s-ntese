# ============================================================
#  Junta os sons: dos WAV das oficinas (som.py, musica.py) faz os bancos (som/<banco>.mp3: um mp3 inteiro atrás do outro),
#  as músicas (som/musica/<nome>-calma.mp3, -tensao.mp3) e o índice js/som-indice.js (T.SONS).
#    bash py.sh oficina/som_junta.py PASTA_DOS_SONS PASTA_DAS_MUSICAS
#  No índice, de cada som: v, as variações ([banco, de que byte, quantos bytes, duração, onde o som começa]); c, o contato (s);
#  g, a força com que toca; f, a altura da família dele (dB); r, a sala; p e pd, quanto e por quanto tempo a música cede; fixo, nunca muda de nota.
# ============================================================
import json
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
KBPS, MUS, TEN = os.environ.get('SOM_KBPS', 'q5'), os.environ.get('SOM_MUS', '72k'), os.environ.get('SOM_TEN', '56k')   # (q5: a taxa que cada som pede)
# (quanto a música fica debaixo dos efeitos, em dB, medida como eles)
ALVO_MUSICA = -21.5
# (o mp3 passa um pouco do teto do WAV: a música entra nele 2,5 dB mais baixa, e o ganho dela a devolve)
FOLGA = -2.5


def mp3(arq, taxa, canais, sr=None, db=0.0):
    c = ['ffmpeg', '-nostdin', '-v', 'error', '-i', arq, '-ac', str(canais)] + (['-ar', str(sr)] if sr else []) + (['-af', 'volume=%.2fdB' % db] if abs(db) > 0.05 else []) + ['-c:a', 'libmp3lame', '-q:a' if taxa[0] == 'q' else '-b:a', taxa.lstrip('q'), '-compression_level', '0', '-id3v2_version', '0', '-write_xing', '1', '-map_metadata', '-1', '-fflags', '+bitexact', '-f', 'mp3', '-']
    return subprocess.run(c, check=True, stdout=subprocess.PIPE).stdout


def main():
    S, M = sys.argv[1:3]; sons = json.load(open(os.path.join(S, 'sons.json'))); som = os.path.join(RAIZ, 'som'); os.makedirs(os.path.join(som, 'musica'), exist_ok=True)
    bancos = {}; ix = {}
    for n, v in sons.items():
        b = bancos.setdefault(v['banco'], bytearray()); L = []
        # (as variações de um som têm todas a altura da mais baixa: nenhuma pula)
        C = min(x['db'] for x in v['v'])
        for i, x in enumerate(v['v']): d = mp3(os.path.join(S, '%s.%d.wav' % (n, i)), KBPS, 1, None, C - x['db']); L.append(dict(b=v['banco'], o=len(b), n=len(d), d=x['d'], a=x['a'])); b += d
        g = min(1.4, 10 ** ((v['forca'] - C) / 20)); e = dict(v=L, c=v['c'], g=round(g, 3), f=v['forca'])
        if v['r'] != 0.16: e['r'] = v['r']
        if v['p']: e['p'] = v['p']; e['pd'] = v['pd']
        if v['fixo']: e['fixo'] = 1
        ix[n] = e
    for b, d in bancos.items(): open(os.path.join(som, b + '.mp3'), 'wb').write(d)
    mus = {}; from musica import PONTA, MUSICAS
    for n in MUSICAS:
        J = os.path.join(M, n + '.json')
        if not os.path.exists(J): print('falta a música', n); continue
        J = json.load(open(J)); e = {}
        for c in ('calma', 'tensao'):
            if c not in J: continue
            a = 'som/musica/%s-%s.mp3' % (n, c); d = mp3(os.path.join(M, '%s-%s.wav' % (n, c)), MUS if c == 'calma' else TEN, 2, None, FOLGA); open(os.path.join(RAIZ, a), 'wb').write(d); e[c] = dict(arq=a, de=PONTA, dura=J[c]['dura'])
        e['g'] = round(10 ** ((ALVO_MUSICA - FOLGA - J['calma']['db']) / 20), 3)
        if 'tensao' in J: e['gt'] = round(10 ** ((J['calma']['db'] - J['tensao']['db'] - 1.0) / 20), 3)
        mus[n] = e
    ban = {b: dict(arq='som/%s.mp3' % b, bytes=len(d)) for b, d in bancos.items()}
    linhas = ["'use strict';", '// feito pela oficina/som_junta.py: não se escreve à mão', "(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {})).SONS = {", '  bancos: {'] + ['    %s: %s,' % (json.dumps(b), json.dumps(x)) for b, x in ban.items()] + ['  },', '  s: {']
    for n, e in ix.items():
        # (uma variação por linha: nenhuma linha comprida)
        r = {k: v for k, v in e.items() if k != 'v'}; linhas.append('    %s: { ...%s, v: [' % (json.dumps(n), json.dumps(r))); linhas += ['      %s,' % json.dumps(x) for x in e['v']]; linhas.append('    ] },')
    linhas += ['  },', '  m: {'] + ['    %s: %s,' % (json.dumps(n), json.dumps(e, ensure_ascii=False)) for n, e in mus.items()] + ['  },', '};', '']
    open(os.path.join(RAIZ, 'js', 'som-indice.js'), 'w').write('\n'.join(linhas).replace('{ ...{', '{ ').replace('}, v: [', ', v: ['))
    t = 0
    for p, _, fs in os.walk(som):
        for f in sorted(fs): q = os.path.getsize(os.path.join(p, f)); t += q; print('%-28s %7.0f KB' % (os.path.relpath(os.path.join(p, f), som), q / 1024))
    print('%d sons, %d músicas, %.2f MB' % (len(ix), len(mus), t / 1048576))


main()
