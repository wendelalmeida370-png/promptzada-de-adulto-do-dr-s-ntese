#!/usr/bin/env python3
# som-figuras.py PASTA — as figuras das gravações do qa/som-grava.js (A4, D-1118): de cada sala o espectrograma, o nível contra o tempo e a queda
# do eco com o tempo medido (a integral ao contrário, de -5 a -25 dB, vezes três); a caminhada da rua ao trono; o quadro de todas juntas. Escreve
# PNG ao lado dos WAV e tempos.json (o tempo de morrer pedido pela cena e o medido, a clareza C50 a quatro metros, os primeiros tapas).
import sys, os, json
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy import signal
# (os ganhos com que o jogo toca as duas saídas, o lugar e o eco da sala: a clareza se mede por eles)
import re
_g = re.search(r"A\.GANHO = \{ lugar: ([\d.]+), eco: ([\d.]+) \}", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'js', 'audio-src.js')).read()); GE = float(_g.group(2)) / float(_g.group(1))
P = sys.argv[1]; M = json.load(open(os.path.join(P, 'medidas.json')))
def le(n):
    sr, d = wavfile.read(os.path.join(P, n + '.wav')); return sr, d.astype(float) / 32768
def db(x): return 20 * np.log10(np.maximum(x, 1e-6))
def nivel(x, sr, j=0.05):
    m = np.sqrt((x ** 2).mean(axis=1)); k = int(sr * j); n = len(m) // k; return np.arange(n) * j, db(np.sqrt((m[:n * k].reshape(n, k) ** 2).mean(axis=1)))
# (o nível como a orelha o pesa: dBA; a curva da norma, no domínio da frequência)
def dBA(x, sr):
    m = x.mean(axis=1); F = np.fft.rfft(m); f = np.fft.rfftfreq(len(m), 1 / sr); f2 = f ** 2; a = 12194.0 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194.0 ** 2)) * 1.2589; return np.fft.irfft(F * a, len(m))[:, None]
def forte(xa, sr, a, b, q): # (o nível de 30 ms em 30 ms, no percentil q)
    return float(np.percentile(nivel(xa[int(a * sr):int(b * sr)], sr, 0.03)[1], q))
MAUS = []
def queda(d, sr):
    m = (d ** 2).sum(axis=1); e = m[::-1].cumsum()[::-1]; return np.arange(len(e)) / sr, 10 * np.log10(np.maximum(e / e[0], 1e-9))
def rt(t, q, a=-5, b=-25):
    i, j = np.argmax(q < a), np.argmax(q < b)
    if j <= i: return 0.0
    c = np.polyfit(t[i:j], q[i:j], 1); return float(-60 / c[0])
T = {}
for k in M['tomadas']:
    n = k['nome']; sr, x = le(n); E = M['ecos'].get(n); fig, ax = plt.subplots(3 if E else 2, 1, figsize=(11, 8.4 if E else 6.4), constrained_layout=True)
    f, t, Z = signal.spectrogram(x.mean(axis=1), sr, nperseg=2048, noverlap=1536); ax[0].pcolormesh(t, f, 10 * np.log10(Z + 1e-13), shading='auto', cmap='magma', vmin=-110, vmax=-40, rasterized=True); ax[0].set_yscale('symlog', linthresh=200); ax[0].set_ylim(40, 16000); ax[0].set_ylabel('Hz'); ax[0].set_yticks([100, 300, 1000, 3000, 10000], ['100', '300', '1 mil', '3 mil', '10 mil'])
    c = M['cenas'].get(n, {}); ax[0].set_title(f"{n} — {k['tipo']} {k['povo']}" + ('' if n == 'da-rua-ao-trono' else '; voz 0,2–3 s, passos 3,4–5,5, a porta abre 5,9 e fecha 7,5, uma palma 9,1'), fontsize=10)
    tn, l = nivel(x, sr); ax[1].plot(tn, l, lw=1.2); ax[1].set_ylim(-85, 0); ax[1].grid(alpha=.3); ax[1].set_ylabel('nível (dB, 50 ms)'); ax[1].set_xlabel('segundos'); pk = float(np.abs(x).max()); quieto = float(np.percentile(l, 10))
    T[n] = {'pico': round(pk, 3), 'pico_dB': round(float(db(pk)), 1), 'quieto_dB': round(quieto, 1), 'rms_dB': round(float(db(np.sqrt((x ** 2).mean()))), 1), 'salto': round(float(np.abs(np.diff(x, axis=0)).max()), 3)}
    if n != 'da-rua-ao-trono': # (a voz que fala com o corpo, na faixa dela: quanto as sílabas passam do que fica entre elas — o fundo e a cauda do eco —, o que se entende)
        vb = signal.sosfiltfilt(signal.butter(4, [150, 2500], 'bandpass', fs=sr, output='sos'), x, axis=0); tv, lv = nivel(vb, sr, 0.03); w = lv[(tv > .9) & (tv < 3)]; T[n]['silabas_dB'] = round(float(np.percentile(w, 95) - np.percentile(w, 20)), 1)
        # (a sala quieta — depois da palma —, os passos de quem ouve e a voz a três metros, em dBA: o salão mais majestoso é um silêncio com um passo dentro, D-1119)
        if k['dur'] > 11: xa = dBA(x, sr); fu, pa, vo = forte(xa, sr, 10.5, 11.4, 50), forte(xa, sr, 3.5, 5.5, 92), forte(xa, sr, 0.4, 3.0, 92); T[n].update({'fundo_dBA': round(fu, 1), 'passo_sobre_o_fundo': round(pa - fu, 1), 'voz_sobre_o_fundo': round(vo - fu, 1)})
        if 'fundo_dBA' in T[n] and k['tipo'] in ('palacio', 'grande_palacio', 'palacio_colossal') and (vo - fu < 0 if n.startswith('patio') else pa - fu < 6 or vo - fu < 12): MAUS.append(f"{n}: o fundo a {fu:.1f} dBA, o passo {pa - fu:.1f} dB acima dele (pelo menos 6), a voz {vo - fu:.1f} (pelo menos 12; num pátio, ao pé da fonte, 0)") # (a court is under the sky, with its running water: the room bows eight decibels more while someone talks to the body)
    if E:
        sr2, d = le('eco-' + n); d = d * E['escala'] / 0.98; tq, q = queda(d, sr2); r = rt(tq, q); m2 = (E['mix'] * GE) ** 2; e = (d ** 2).mean(axis=1); i50 = int(0.05 * sr2); unit = e.sum(); e = e / unit; c50 = 10 * np.log10((1 + m2 * e[:i50].sum()) / max(1e-9, m2 * e[i50:].sum())); c50 = min(float(c50), 40.0)
        env = np.abs(d).max(axis=1); pks, _ = signal.find_peaks(env[:int(.12 * sr2)], height=env.max() * .25, distance=int(.0015 * sr2)); T[n].update({'pedido_s': E['rt'], 'medido_s': round(r, 2), 'mix': E['mix'], 'C50_4m_dB': round(c50, 1), 'tapas_ms': [round(p / sr2 * 1000, 1) for p in pks[:6]]})
        # (o tinido: na cauda, a banda estreita que passa das vizinhas — um eco curto que canta tem uma)
        i0 = int(.06 * sr2); w = d[i0:].mean(axis=1); 
        if len(w) > 4096:
            ff, pp = signal.welch(w, sr2, nperseg=4096); s = (ff > 150) & (ff < 6000); lis = signal.medfilt(10 * np.log10(pp + 1e-20), 61); T[n]['tinido_dB'] = round(float((10 * np.log10(pp + 1e-20) - lis)[s].max()), 1)
        ax[2].plot(tq, q, lw=1.5); ax[2].axhline(-60, color='gray', lw=.6); ax[2].set_ylim(-65, 2); ax[2].set_xlim(0, max(.4, E['rt'] * 1.3)); ax[2].grid(alpha=.3); ax[2].set_ylabel('queda do eco (dB)'); ax[2].set_xlabel('segundos')
        ax[2].set_title(f"morre em {r:.2f} s (pedido {E['rt']:.2f}); clareza a 4 m {c50:.0f} dB; o quanto do eco {E['mix']:.2f}", fontsize=10)
    fig.savefig(os.path.join(P, n + '.png'), dpi=80); plt.close(fig)
fig, ax = plt.subplots(1, 2, figsize=(14, 6), constrained_layout=True)
L = [k['nome'] for k in M['tomadas'] if k['nome'] in M['ecos']]
for i, n in enumerate(L):
    sr2, d = le('eco-' + n); t, q = queda(d, sr2); c = plt.cm.tab20(i / max(1, len(L) - 1)); ax[0].plot(t, q, color=c, lw=1.4, label=f"{n} ({T[n]['medido_s']:.2f} s)")
ax[0].set_ylim(-62, 1); ax[0].set_xlim(0, 2); ax[0].grid(alpha=.3); ax[0].legend(fontsize=8, loc='upper right'); ax[0].set_xlabel('segundos'); ax[0].set_ylabel('dB'); ax[0].set_title('a queda do eco de cada sala')
N = [k['nome'] for k in M['tomadas']]; y = np.arange(len(N)); ax[1].barh(y - .2, [T[n]['quieto_dB'] + 90 for n in N], .38, left=-90, label='a sala quieta (décimo mais baixo)'); ax[1].barh(y + .2, [T[n]['pico_dB'] + 90 for n in N], .38, left=-90, label='o pico'); ax[1].set_yticks(y, N); ax[1].invert_yaxis(); ax[1].set_xlim(-90, 0); ax[1].grid(alpha=.3, axis='x'); ax[1].legend(fontsize=8); ax[1].set_title('níveis (dB)')
fig.savefig(os.path.join(P, 'todas.png'), dpi=80)
json.dump(T, open(os.path.join(P, 'tempos.json'), 'w'), ensure_ascii=False, indent=1)
for n in T: print(n, json.dumps(T[n], ensure_ascii=False))
for q in MAUS: print('FALHOU', q)
sys.exit(1 if MAUS else 0)
