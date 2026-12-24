# ============================================================
#  As músicas das Tabuletas: a noite de taverna de cada povo (calma e tensão, que tocam
#  juntas), o tema do título (a frase que se sai cantando), o Álbum, o campeão e o
#  último adversário, de debaixo da terra.
#    bash py.sh oficina/musica.py PASTA [nome…]   → PASTA/<nome>-calma.wav, -tensao.wav e musicas.json
#  Cada arquivo tem um quarto de segundo do laço a mais em cada ponta: o atraso do mp3 não estraga a emenda.
# ============================================================
import json
import os
import sys
import wave
import numpy as np
import som_kit as K
from musica_kit import MEDIDAS, Obra, taxa, dedilha, crotalo, claque, dum, tek, ka, berimbau_de_boca, notas, limita, hz, u, pele, estalo, sininho, modos, banda, ruido, linha, env, T, soma, pesa, tampo
from som_kit import Sorte, TIGELA, arco_metal, palma, chama_de_fogo
import trilha

PONTA = 0.25


def arpejo(o, pista, plano, compasso, desenho, passo, g, voltas=1, **k):
    """plano: um acorde por compasso ('D3 A3 D4 F4'); desenho: que nota do acorde em cada passo ('0 2 3 2')."""
    ds = desenho.split(); m = len(plano)
    for c in range(m * voltas):
        ns = plano[c % m].split()
        for i, q in enumerate(ds):
            if q != '.': o.dedos(pista, c * compasso + i * passo, '+'.join(ns[min(int(j), len(ns) - 1)] for j in q.split('+')) + ':1', g * (1.12 if i == 0 else 0.86), **k)


def bordao(o, pista, notas_, cada, dur, voz, g, de=0, ate=None):
    """um bordão que respira: a mesma nota, retomada de tempos em tempos, uma entrando na outra."""
    from musica_kit import canta
    t = de
    while t < (ate or o.tempos):
        for i, n in enumerate(notas_): o.poe(pista, t, canta([(0, dur * o.b, hz(n), 1.0, '')], voz, 0, 0.995), g, -0.4 + 0.8 * i / max(1, len(notas_) - 1), 0.02)
        t += cada


def taverna(o, g=0.012, gente=6):
    """a taverna em volta: o fogo e a conversa baixinha, que enchem o vazio entre uma frase e outra."""
    from som_telas import conversa
    o.pista('taverna', g, 0.4); q = max(1, round(o.L / K.SR / 15)); d = o.L / K.SR / q; f = [(0, 0), (0.8, 1), (d, 1), (d + 0.8, 0)]
    a = conversa(d + 0.8, gente); a = a * linha(np.arange(len(a)) / K.SR, f); b = chama_de_fogo(d + 0.8, 0.8, 30, f)
    for y, k in ((a, 1.0), (b, 0.8)):
        y = y / (np.sqrt((y ** 2).mean()) + 1e-9)
        for i in range(q): o.poe('taverna', i * o.tempos / q, y, k, u(-0.5, 0.5), 0)


# ------------------------------------------------------------ Roma: a taverna da Subura
def romano():
    b = 0.64; Pl = ['D3 A3 D4 F4', 'D3 A3 D4 F4', 'C3 G3 C4 E4', 'D3 A3 D4 F4', 'F3 C4 F4 A4', 'C3 G3 C4 E4', 'G2 D3 G3 B3', 'A2 E3 A3 C4']
    M1 = "A4:1 F4:.5 G4:.5 A4:1 D5:1 | C5:.5 A4:.5 G4:.5 F4:.5 D4:1.5 r:.5 | E4:1 C4:.5 E4:.5 G4:1 C5:.5* B4:.5 | A4:3 r:1 | C5:1 A4:.5 C5:.5 F5:1 E5:.5 D5:.5 | E5:.5 C5:.5 G4:1 r:.5 G4:.5 A4:.5 B4:.5 | D5:1 B4:.5 G4:.5 A4:.5 B4:.5 G4:1 | E4:.5 G4:.5 A4:2~ r:1"
    M2 = "r:.5 D4:.5 F4:.5 A4:.5 D5:1.5 C5:.5 | A4:1 r:1 A4:.5 G4:.5 F4:.5 E4:.5 | G4:.5 E4:.5 C4:1 r:1 E4:.5 G4:.5 | F4:.5 E4:.5 D4:2 r:1 | A4:.5 C5:.5 F5:1 r:.5 E5:.5 C5:.5 A4:.5 | G4:1 E4:.5 G4:.5 C5:1.5 r:.5 | B4:.5 D5:.5 G4:.5 B4:.5 D5:.5 C5:.5 B4:.5 G4:.5 | A4:2 E4:1 r:1"
    M3 = "A4:1 F4:.5 G4:.5 A4:.5* D5:.5 A4:1 | C5:.5 A4:.5 G4:.25 A4:.25 F4:.5 D4:1.5 r:.5 | E4:1 C4:.5 E4:.5 G4:.5 A4:.5 C5:.5* B4:.5 | A4:3^ r:1 | C5:1 A4:.5 C5:.5 F5:.5 G5:.5 E5:.5 D5:.5 | E5:.5 C5:.5 G4:1 r:.5 G4:.5 A4:.5 B4:.5 | D5:1.5* C5:.5 B4:.5 A4:.5 G4:.5 F4:.5 | E4:.5 F4:.5 E4:1.5 r:1.5"
    o = Obra(96, b, 32, 0.05, 101); o.pista('citara', 0.62, 0.35, ((240, 3, .7), (900, 2, .6)), -0.35); o.pista('baixo', 0.56, 0.2, ((180, 3, .8), (420, 3, .8)), 0.05); o.pista('tibia', 1.05, 0.6, ((1900, 1.5, .7), (4200, -5, .8)), 0.28); o.pista('orgao', 0.97, 0.5, (), -0.1); o.pista('bate', 0.5, 0.3, (), 0.15); o.pista('bronze', 0.70, 0.6, (), 0.5)
    arpejo(o, 'citara', Pl, 4, '0 2 1 3 2 3 1 2', .5, 0.36, 3, soa=1.6, brilho=.48); arpejo(o, 'baixo', [p.split()[0] + ' ' + p.split()[1] for p in Pl], 4, '0 . . 1 0 . . .', .5, 0.55, 3, soa=1.4, brilho=.3, ponto=.3)
    o.frase('tibia', 0, M1, 'aulos', 0.5); o.frase('orgao', 32, M2, 'orgao', 0.50, 0, 0.88); o.frase('orgao', 32, M2, 'orgao', 0.16, 1, 0.88); o.frase('tibia', 64, M3, 'aulos', 0.5)
    # (a segunda tíbia segura o bordão e abre em terças no fim)
    o.frase('tibia', 80, "A4:1 F4:.5 A4:.5 C5:1 C5:.5 B4:.5 | C5:.5 G4:.5 E4:1 r:.5 E4:.5 F4:.5 G4:.5 | B4:1.5 A4:.5 G4:.5 F4:.5 E4:.5 D4:.5 | C4:.5 D4:.5 C4:1.5 r:1.5", 'aulos', 0.30, 0, .92, -0.1)
    for c in range(24):
        if c < 8 or c >= 16:
            for i, n in enumerate(Pl[c % 8].split()[1:4]): o.poe('orgao', c * 4, _seg(n, 3.8 * b, 'orgao'), 0.11, -0.3 + 0.3 * i, 0)
    for c in range(24): o.toques('bate', c * 4, 'd..t..d.t.t.' if False else 'd...t.d...t.k.t.' if c % 4 == 3 else 'd...t.d...t...t.', {'d': lambda: dum(92), 't': lambda: tek(210), 'k': lambda: ka(300)}, .25, 0.42)
    for c in range(24): o.poe('bronze', c * 4 + 1, crotalo(2750, 0.7), 0.14); o.poe('bronze', c * 4 + 3, crotalo(2750, 0.7), 0.11)
    taverna(o)
    calma = o.mistura(1.0, 0.45, 0.55)
    o = Obra(32, b, 32, 0.05, 102); o.pista('grave', 0.8, 0.3, ((200, 3, 1),)); o.pista('citara', 0.6, 0.3, ((900, 2, .6),), 0.35); o.pista('trompa', 0.55, 0.6, (), -0.2); o.pista('bate', 0.95, 0.3); o.pista('estala', 0.5, 0.4, (), 0.4)
    arpejo(o, 'citara', Pl, 4, '0 3 2 3 1 3 2 3 0 3 2 3 1 3 2 3', .25, 0.34, 1, oit=1, soa=0.7, brilho=.6)
    for c in range(8):
        r = Pl[c].split()[0]; [o.poe('grave', c * 4 + q, dedilha(hz(r) * (2 if hz(r) < 80 else 1), 0.5, 0.35, 0.6, 0.3), 0.55 * f) for q, f in ((0, 1), (.5, .5), (1, .7), (1.5, .5), (2, .9), (2.5, .5), (3, .7), (3.5, .6))]
        o.toques('bate', c * 4, 'D..tD.t.D..tD.tt' if c % 4 != 3 else 'D..tD.t.DtDtDttt', {'d': lambda: dum(74), 't': lambda: tek(190)}, .25, 0.62); o.toques('estala', c * 4, '....K.......K...', {'k': lambda: claque(980)}, .25, 0.5)
    for c, n in ((0, 'D3 A3'), (2, 'C3 G3'), (4, 'F3 C4'), (6, 'G3 D4'), (7, 'A3 E4')):
        for i, m in enumerate(n.split()): o.poe('trompa', c * 4, _seg(m, (3.6 if c in (6, 7) else 7) * b, 'trompa'), 0.42, -0.4 + 0.5 * i, 0.01)
    return calma, o.mistura(0.8, 0.45, 0.45)


def _seg(n, d, voz, f=1.0):
    from musica_kit import canta
    return canta([(0, d, hz(n) if isinstance(n, str) else n, f, '')], voz, 0, 0.995)


# ------------------------------------------------------------ Grécia: a dança de sete, três e dois e dois
def grego():
    b = 0.24; Pl = ['D3 A3 D4 F#4', 'D3 A3 D4 F#4', 'G2 D3 G3 B3', 'D3 A3 D4 F#4', 'C3 G3 C4 E4', 'D3 A3 D4 F#4', 'A2 E3 A3 C4', 'D3 A3 D4 F#4', 'G2 D3 G3 B3', 'D3 A3 D4 F#4', 'C3 G3 C4 E4', 'D3 A3 D4 F#4']
    M1 = "A4:3 B4:2 A4:2 | F#4:3 G4:2 A4:2 | B4:3 D5:2 B4:2 | A4:5 r:2 | G4:2 F#4:1 E4:2 C4:2 | D4:3 F#4:2 A4:2 | C5:3* B4:2 A4:2 | F#4:5 r:2 | B4:2 A4:1 B4:2 D5:2 | A4:3 F#4:2 D4:2 | E4:2 F#4:1 G4:2 E4:2 | D4:5 r:2"
    M2 = "D5:3 C5:2 B4:2 | A4:5 F#4:2 | G4:3 B4:2 D5:2 | A4:5 r:2 | E5:3 D5:2 C5:2 | D5:3 A4:2 F#4:2 | E4:3 A4:2 C5:2 | A4:5 r:2 | B4:3 G4:2 B4:2 | A4:2 B4:1 A4:2 F#4:2 | G4:3 E4:2 C4:2 | D4:5 r:2"
    M1b = "F#4:3 G4:2 F#4:2 | D4:3 E4:2 F#4:2 | G4:3 B4:2 G4:2 | F#4:5 r:2 | E4:2 D4:1 C4:2 G3:2 | A3:3 D4:2 F#4:2 | A4:3 G4:2 E4:2 | D4:5 r:2 | G4:2 F#4:1 G4:2 B4:2 | F#4:3 D4:2 A3:2 | C4:2 D4:1 E4:2 C4:2 | A3:5 r:2"
    o = Obra(252, b, 84, 0.15, 111); o.pista('lira', 0.70, 0.35, ((260, 3, .7), (1000, 2, .6)), -0.35); o.pista('dedo', 0.45, 0.4, ((1100, 2, .7),), 0.35); o.pista('aulos', 1.00, 0.6, ((4200, -5, .8),), 0.2); o.pista('flauta', 1.10, 0.65, (), 0.1); o.pista('bate', 0.5, 0.3, (), 0.1); o.pista('estala', 0.70, 0.5, (), -0.5)
    arpejo(o, 'lira', Pl, 7, '0 2 3 1 3 2 3', 1, 0.42, 3, soa=1.5, brilho=.52)
    o.frase('aulos', 0, M1, 'aulos', 0.52, 0, .92, None, 0, 28); o.dedos('dedo', 0, M1, 0.35, 1, 1.0, .6); o.frase('flauta', 84, M2, 'syrinx', 0.62, 0, .85, None, 0, 28); o.dedos('dedo', 84, "r:7 D5:1 A4:1 F#4:1 A4:2 D5:2 | r:14 D5:1 E5:1 F#5:1 E5:2 D5:2 | r:21 C5:1 E5:1 A5:1 E5:2 C5:2 | r:21 A4:1 B4:1 C5:1 D5:2 D5:2", 0.40, 0, 1.2, .55)
    o.frase('aulos', 168, M1, 'aulos', 0.50, 0, .92, 0.3, 0, 28); o.frase('aulos', 168, M1b, 'aulos', 0.34, 0, .92, -0.2, 0.01, 28); o.dedos('dedo', 168, M1, 0.26, 1, 1.0, .6)
    for c in range(36): o.toques('bate', c * 7, 'd.kt.t.' if c % 4 != 3 else 'd.kt.tk', {'d': lambda: dum(98), 't': lambda: tek(240), 'k': lambda: ka(330)}, 1, 0.40); o.toques('estala', c * 7, '...c.c.' if c >= 12 else '...c...', {'c': lambda: claque(1500)}, 1, 0.34)
    taverna(o)
    calma = o.mistura(0.9, 0.55, 0.5)
    o = Obra(84, b, 84, 0.15, 112); o.pista('bordao', 0.6, 0.5, ((4000, -4, 1),)); o.pista('lira', 0.6, 0.3, ((1000, 2, .6),), 0.4); o.pista('bate', 0.95, 0.3); o.pista('palma', 0.5, 0.5, (), -0.35)
    for c in range(12):
        ns = Pl[c].split(); o.dedos('lira', c * 7, ' '.join('%s:.5' % ns[i] for i in (3, 2, 3, 1, 3, 2, 3, 2, 3, 1, 3, 2, 3, 2)), 0.36, 1, 0.6, .65)
        o.toques('bate', c * 7, 'D.t.t.D.t.D.t.' if c % 4 != 3 else 'D.ttt.D.ttDttt', {'d': lambda: dum(80), 't': lambda: tek(220)}, .5, 0.62); o.toques('palma', c * 7, 'P..P.P.', {'p': lambda: _palmas(5)}, 1, 0.45)
    bordao(o, 'bordao', ('D3', 'A3', 'D4'), 14, 14.5, 'aulos', 0.22); return calma, o.mistura(0.8, 0.5, 0.45)


def _palmas(n):
    y = np.zeros(int(0.16 * K.SR))
    for _ in range(n): p = palma(u(900, 1900)); i = int(abs(Sorte.r.normal(0, 0.012)) * K.SR); y[i:i + len(p)] += p[: len(y) - i] * u(0.4, 1)
    return y / n ** 0.5


# ------------------------------------------------------------ Egito: a cervejaria à beira do rio
def egipcio():
    b = 0.70; Q = {'D': 'D3 A3 D4 F#4 A4', 'E': 'Eb3 Bb3 Eb4 G4 Bb4', 'G': 'G2 D3 G3 Bb3 D4', 'C': 'C3 G3 C4 Eb4 G4'}; Pl = [Q[c] for c in 'DDEDGDCD']
    M1 = "A4:2.5 Bb4:.25 A4:.25 G4:.5 F#4:.5 | G4:1 A4:2 r:1 | Bb4:1.5 A4:.5 G4:.5 F#4:.5 Eb4:1 | F#4:.5 Eb4:.5 D4:2 r:1 | D5:1.5~ C5:.5 Bb4:1 A4:.5 G4:.5 | A4:1 Bb4:.5 A4:.5 F#4:1 r:1 | G4:.5 Eb4:.5 C4:1 Eb4:.5 F#4:.5 G4:1 | F#4:.5* Eb4:.5 D4:2 r:1"
    M2 = "D4:2 Eb4:.5 F#4:.5 G4:1 | F#4:3 r:1 | G4:1 Bb4:1 A4:.5 G4:.5 F#4:1 | D4:3 r:1 | Bb4:2 A4:.5 G4:.5 F#4:1 | A4:3 r:1 | G4:1.5 F#4:.5 Eb4:1 C4:1 | D4:3 r:1"
    M3 = "A4:1.5 Bb4:.25 C5:.25 D5:2^ | C5:.5 Bb4:.5 A4:2 r:1 | Bb4:.5 C5:.5 Bb4:.5 A4:.5 G4:.5 A4:.25 G4:.25 F#4:.5 Eb4:.5 | F#4:.5* Eb4:.5 D4:2 r:1 | D5:1~ Eb5:.5 D5:.5 C5:.5 Bb4:.5 A4:.5 G4:.5 | A4:1.5 F#4:.5 A4:1 r:1 | G4:.5 F#4:.5 Eb4:.5 C4:.5 Eb4:.5 G4:.5 F#4:.5 Eb4:.5 | D4:3 r:1"
    o = Obra(96, b, 32, 0.06, 121); o.pista('harpa', 0.75, 0.45, ((190, 3, .8), (520, 2, .7), (3000, -3, 1)), -0.25); o.pista('eco', 0.42, 0.6, (), 0.45); o.pista('ney', 0.87, 0.75, ((3500, -2, 1),), 0.18); o.pista('voz', 0.66, 0.7, (), -0.05); o.pista('bate', 0.5, 0.35, (), 0.1); o.pista('sistro', 0.42, 0.6, (), 0.5)
    arpejo(o, 'harpa', Pl, 4, '0 1 2 3 4 3 2 1', .5, 0.44, 3, soa=2.6, brilho=.36, vida=1.25, ponto=.3)
    o.frase('ney', 0, M1, 'ney', 0.62, 0, .95); o.frase('voz', 32, M2, 'cantar', 0.62, 0, .96); o.frase('voz', 32, M2, 'murmurio', 0.40, -1, .96); o.dedos('eco', 36, "r:1 A4:.5 Bb4:.5 A4:.5 F#4:.5 D4:1 | r:4 | r:1 D5:.5 C5:.5 Bb4:.5 A4:.5 F#4:1 | r:4 | r:1 D5:.5 Eb5:.5 D5:.5 A4:.5 F#4:1 | r:4 | r:1 D4:.5 F#4:.5 A4:.5 Bb4:.5 A4:1", 0.45, 0, 1.6, .5, 1.0, .25)
    o.frase('ney', 64, M3, 'ney', 0.62, 0, .95); o.dedos('eco', 64, M1, 0.26, 0, 1.6, .5, 1.0, .25)
    for c in range(24): o.toques('bate', c * 4, 'd.....t.d.......' if c % 2 == 0 else 'd.....t.d...t.k.', {'d': lambda: dum(84), 't': lambda: tek(200), 'k': lambda: ka(280)}, .25, 0.44); [o.poe('sistro', c * 4 + q, trilha.sistro(0.4), 0.26 * f) for q, f in ((1, 1), (3, .8))]
    taverna(o)
    calma = o.mistura(1.5, 0.45, 0.6)
    o = Obra(32, b, 32, 0.06, 122); o.pista('bordao', 0.6, 0.5); o.pista('harpa', 0.6, 0.35, ((900, 2, .8),), 0.35); o.pista('bate', 0.95, 0.3); o.pista('palma', 0.45, 0.5, (), -0.4); o.pista('sistro', 0.4, 0.5, (), 0.5)
    for c in range(8):
        ns = Pl[c].split(); o.dedos('harpa', c * 4, ' '.join('%s:.25' % ns[i] for i in (4, 3, 2, 3, 4, 3, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3)), 0.32, 0, 0.7, .55, 1, .22)
        o.toques('bate', c * 4, 'D.T.t.T.D.t.T.tk' if c % 4 != 3 else 'D.T.t.T.DtktTktk', {'d': lambda: dum(72), 't': lambda: tek(215), 'k': lambda: ka(300)}, .25, 0.62); o.toques('palma', c * 4, '..P...P...P.P...', {'p': lambda: _palmas(5)}, .25, 0.40); [o.poe('sistro', c * 4 + q * .5, trilha.sistro(0.3), 0.20 * (1 if q % 2 else .6)) for q in range(8)]
    bordao(o, 'bordao', ('D3', 'A3'), 8, 8.6, 'murmurio', 0.55); bordao(o, 'bordao', ('Eb4',), 16, 4, 'ney', 0.14, 8); return calma, o.mistura(1.1, 0.45, 0.45)


# ------------------------------------------------------------ o Norte: a casa comprida, em seis por oito
def nordico():
    b = 0.23; Q = {'D': 'D3 A3 D4 F4', 'C': 'C3 G3 C4 E4', 'F': 'F3 C4 F4 A4', 'B': 'Bb2 F3 Bb3 D4'}; Pl = [Q[c] for c in 'DDCDFCDDBFCDBCDD']
    M1 = "D4:3 F4:2 E4:1 | D4:2 C4:1 A3:3 | C4:3 E4:2 D4:1 | D4:5 r:1 | F4:3 A4:2 G4:1 | E4:2 D4:1 C4:3 | D4:2 E4:1 F4:2 E4:1 | D4:5 r:1 | D4:2 F4:1 Bb4:3~ | A4:2 G4:1 F4:3 | G4:2 F4:1 E4:2 C4:1 | D4:2 E4:1 F4:3 | F4:2 D4:1 Bb3:3 | C4:2 D4:1 E4:3 | D4:2* C4:1 A3:2 C4:1 | D4:5 r:1"
    M2 = "A4:3 D5:3 | C5:2 A4:1 F4:3 | G4:2 E4:1 G4:2 C5:1 | A4:5 r:1 | C5:3 A4:2 C5:1 | G4:2 A4:1 G4:2 E4:1 | F4:2 G4:1 A4:3 | D4:5 r:1 | Bb4:2 A4:1 Bb4:2 D5:1 | C5:2 A4:1 F4:3 | E4:2 G4:1 C5:3 | A4:5 r:1 | F4:2 Bb4:1 D5:3 | C5:2 G4:1 E4:3 | F4:2 E4:1 D4:2 E4:1 | D4:5 r:1"
    o = Obra(288, b, 96, 0.16, 131); o.pista('arco', 0.62, 0.5, ((280, 2, .6), (4000, -3, .9)), 0.22); o.pista('bordao', 0.36, 0.45, ((240, 3, .7), (3600, -5, 1)), -0.25); o.pista('lira', 0.52, 0.35, ((300, 3, .7),), -0.45); o.pista('osso', 0.5, 0.8, (), 0.3); o.pista('boca', 0.34, 0.3, (), 0.5); o.pista('voz', 0.6, 0.8); o.pista('bate', 0.55, 0.35)
    arpejo(o, 'lira', Pl, 6, '0 2 3 1 3 2', 1, 0.42, 3, soa=1.5, brilho=.46)
    o.frase('arco', 0, M1, 'arco', 0.62, 0, .97, None, 0, 24); o.frase('osso', 96, M2, 'osso', 1.0, 0, .93, None, 0, 24); o.frase('arco', 192, M1, 'arco', 0.60, 0, .97, 0.3, 0, 24); o.frase('arco', 192, M1, 'arco', 0.26, -1, .97, -0.3, 0.012, 24)
    for c in range(48):
        ns = Pl[c % 16].split()
        for q, d in ((0, 2.9), (3, 2.6)): o.poe('bordao', c * 6 + q, _seg(ns[0], d * b, 'arco'), 0.30 if q == 0 else 0.20, -0.35, 0.008); o.poe('bordao', c * 6 + q, _seg(ns[1], d * b, 'arco'), 0.22 if q == 0 else 0.15, -0.1, 0.008)
        if c >= 32 and c % 2 == 0: [o.poe('voz', c * 6, _seg(n, 11.6 * b, 'murmurio'), 0.40, -0.4 + 0.4 * i, 0.02) for i, n in enumerate(ns[:3])]
        if 16 <= c: [o.poe('boca', c * 6 + q, berimbau_de_boca(hz('D2'), d * b * 1.3, ab), 0.42 * g) for q, d, g, ab in ((0, 3, 1, [(0, 500), (.25, 1500), (.6, 700)]), (3, 2, .8, [(0, 1700), (.3, 600)]), (5, 1, .6, [(0, 800), (.2, 1300)]))]
        o.toques('bate', c * 6, 'd..t.t' if c % 4 != 3 else 'd.tt.t', {'d': lambda: dum(70), 't': lambda: tek(150)}, 1, 0.42)
    taverna(o)
    calma = o.mistura(1.2, 0.35, 0.55)
    o = Obra(96, b, 96, 0.16, 132); o.pista('arco', 0.6, 0.35, ((260, 3, .7), (3600, -4, 1)), 0.3); o.pista('trompa', 0.6, 0.7, (), -0.3); o.pista('bate', 1.0, 0.4); o.pista('escudo', 0.45, 0.5, (), 0.35)
    for c in range(16):
        ns = Pl[c].split(); [o.poe('arco', c * 6 + i, _seg(ns[k], b * 0.9, 'arco'), 0.42 * g, 0.3 - 0.4 * (i % 2), 0.005) for i, (k, g) in enumerate(((0, 1.1), (2, .7), (1, .8), (0, 1), (2, .7), (1, .8)))]
        o.toques('bate', c * 6, 'D..D.tD.tDtt' if c % 4 != 3 else 'D.tDttDtDtDt', {'d': lambda: dum(60), 't': lambda: tek(140)}, .5, 0.62); o.toques('escudo', c * 6, '...E..', {'e': lambda: soma(tampo(0.8, 0.3), modos(680, K.DISCO, 0.2, 0.3, 0.8) * 0.5)}, 1, 0.45)
    for c, a in ((0, 'D3 A3'), (4, 'F3 C4'), (8, 'Bb2 F3'), (12, 'Bb2 D3'), (13, 'C3 E3'), (14, 'D3 A3')): [o.poe('trompa', c * 6, _seg(m, (22 if c < 12 else 5.6 if c < 14 else 11.5) * b, 'trompa'), 0.42, -0.4 + 0.5 * i, 0.01) for i, m in enumerate(a.split())]
    return calma, o.mistura(1.0, 0.35, 0.5)


# ------------------------------------------------------------ os Astecas: a noite do pulque, madeira com madeira
def asteca():
    b = 0.65
    M1 = "D5:.75 C5:.25 D5:1 A4:1.5 r:.5 | C5:.5 A4:.5 G4:.5 A4:.5 F4:1.5 r:.5 | F4:.5 G4:.5 A4:1 C5:.5 D5:.5 F5:1 | D5:3 r:1 | C5:.75 D5:.25 C5:.5 A4:.5 G4:1 A4:1 | G4:.5 F4:.5 G4:.5 A4:.5 C5:1 A4:1 | D5:.5 C5:.5 A4:.5 G4:.5 F4:.5 G4:.5 A4:1 | D4:3 r:1"
    M2 = "D4:1.5 F4:.5 G4:2 | A4:3 r:1 | C5:1 A4:.5 C5:.5 A4:1 F4:1 | G4:3 r:1 | A4:1.5 C5:.5 D5:1 C5:1 | A4:1 G4:1 F4:1 r:1 | G4:.5 A4:.5 G4:.5 F4:.5 D4:1 F4:1 | D4:3 r:1"
    M1b = "A4:.75 G4:.25 A4:1 F4:1.5 r:.5 | G4:.5 F4:.5 D4:.5 F4:.5 C4:1.5 r:.5 | C4:.5 D4:.5 F4:1 G4:.5 A4:.5 C5:1 | A4:3 r:1 | G4:.75 A4:.25 G4:.5 F4:.5 D4:1 F4:1 | D4:.5 C4:.5 D4:.5 F4:.5 G4:1 F4:1 | A4:.5 G4:.5 F4:.5 D4:.5 C4:.5 D4:.5 F4:1 | A3:3 r:1"
    tep = lambda n, d=0.45: (lambda: trilha.madeira(hz(n), d, 0.25))
    o = Obra(96, b, 32, 0.04, 141); o.pista('tepo', 0.62, 0.4, ((420, 3, .8),), -0.3); o.pista('tepo2', 0.45, 0.4, ((700, 2, .8),), 0.35); o.pista('flauta', 0.62, 0.7, ((3500, -2, 1),), 0.12); o.pista('concha', 0.4, 0.9, (), -0.4); o.pista('corda', 0.5, 0.3, ((260, 3, .8),), 0.0); o.pista('bate', 0.6, 0.35); o.pista('semente', 0.22, 0.4, (), 0.5)
    for c in range(24):
        q = c % 8; o.toques('tepo', c * 4, ('A..a.d..A.d.a...', 'A..a.d..A..d.a..')[c % 2], {'a': tep('D4' if q not in (2, 5) else 'C4'), 'd': tep('A3' if q not in (2, 5) else 'G3')}, .25, 0.55); o.toques('tepo2', c * 4, ('..f...g...f...g.', '..f...g..f..g.f.')[c % 2], {'f': tep('F4', .35), 'g': tep('A4' if q not in (2, 5) else 'G4', .35)}, .25, 0.42)
        o.toques('bate', c * 4, 'd.......d..d....', {'d': lambda: dum(68)}, .25, 0.5); o.toques('semente', c * 4, 's.S.s.S.s.S.s.ss', {'s': lambda: trilha.chocalho(0.11, 3200, 10000, 40)}, .25, 0.28)
        [o.poe('corda', c * 4 + t, dedilha(hz(n), 2.0, .3, 1.1, .3), 0.6 * g) for t, n, g in ((0, ('D3', 'D3', 'F3', 'D3', 'D3', 'C3', 'G2', 'D3')[q], 1), (2.5, ('A3', 'A3', 'C3', 'A3', 'A3', 'G3', 'D3', 'A3')[q], .6))]
    o.frase('flauta', 0, M1, 'ocarina', 0.66); o.frase('flauta', 32, M2, 'osso', 0.62, 0, .96, -0.15); o.frase('flauta', 64, M1, 'ocarina', 0.60, 0, .92, 0.3); o.frase('flauta', 64, M1b, 'ocarina', 0.42, 0, .92, -0.3, 0.012)
    for t, n in ((28.5, 'D3'), (60.5, 'A3'), (92.5, 'D3')): o.poe('concha', t, trilha.concha(hz(n), 2.6), 0.30)
    taverna(o)
    calma = o.mistura(1.0, 0.5, 0.5)
    o = Obra(32, b, 32, 0.04, 142); o.pista('bate', 1.0, 0.35); o.pista('tepo', 0.7, 0.35, ((420, 3, .8),), -0.3); o.pista('semente', 0.32, 0.4, (), 0.45); o.pista('concha', 0.55, 0.7, (), 0.2); o.pista('voz', 0.5, 0.6)
    for c in range(8):
        o.toques('bate', c * 4, 'D..tD.t.D.tD..tt' if c % 4 != 3 else 'D..tD.t.DtDtDDtt', {'d': lambda: dum(60), 't': lambda: tek(150)}, .25, 0.66); o.toques('tepo', c * 4, 'AdaAdaAdAdaAdada', {'a': tep('D4', .3), 'd': tep('A3', .3)}, .25, 0.46); o.toques('semente', c * 4, 'SsssSsssSsssSsss', {'s': lambda: trilha.chocalho(0.10, 3600, 11000, 44)}, .25, 0.30)
    for c, n in ((0, 'D3'), (4, 'F3')): o.poe('concha', c * 4, trilha.concha(hz(n), 4.5), 0.42)
    bordao(o, 'voz', ('D3', 'A3'), 8, 8.5, 'murmurio', 0.42); return calma, o.mistura(0.9, 0.5, 0.45)


# ------------------------------------------------------------ as Primeiras Cidades: dez tempos, a lira do touro
def classico():
    b = 0.25; Q = {'D': 'D3 A3 D4 F#4 A4', 'E': 'E3 B3 E4 G#4 B4', 'B': 'B2 F#3 B3 D4 F#4', 'A': 'A2 E3 A3 C#4 E4'}; Pl = [Q[c] for c in 'DDEDBAED']
    M1 = "F#4:3 G#4:2 A4:2 B4:3 | A4:7 r:3 | B4:3 C#5:2 B4:2 G#4:3 | A4:3* F#4:4 r:3 | D5:3 C#5:2 B4:2 F#4:3 | E4:3 A4:2 C#5:5 | B4:3 G#4:2 E4:2 G#4:3 | F#4:3 E4:2 D4:4 r:1"
    M2 = "D4:5 E4:2 F#4:3 | A4:7 r:3 | G#4:3 F#4:2 E4:2 G#4:3 | F#4:7 r:3 | B4:5 A4:2 F#4:3 | A4:3 E4:4 r:3 | G#4:3 B4:2 A4:2 G#4:3 | F#4:7 r:3"
    M1b = "D4:3 E4:2 F#4:2 G#4:3 | F#4:7 r:3 | G#4:3 A4:2 G#4:2 E4:3 | F#4:3 D4:4 r:3 | B4:3 A4:2 F#4:2 D4:3 | C#4:3 E4:2 A4:5 | G#4:3 E4:2 B3:2 E4:3 | D4:3 C#4:2 A3:4 r:1"
    o = Obra(240, b, 80, 0.14, 151); o.pista('lira', 0.72, 0.4, ((200, 9, .9), (1300, 1.5, .7)), -0.3); o.pista('alaude', 0.75, 0.4, ((500, 2, .8),), 0.4); o.pista('prata', 0.85, 0.65, ((4200, -4, .9),), 0.15); o.pista('voz', 0.55, 0.75); o.pista('bate', 0.55, 0.35, (), 0.1); o.pista('bronze', 0.50, 0.7, (), 0.5)
    arpejo(o, 'lira', Pl, 10, '0 2 3 1 3 2 3 0+2 3 4', 1, 0.42, 3, soa=1.9, brilho=.46, vida=1.1, ponto=.12, zumbe=.30)
    o.frase('prata', 0, M1, 'prata', 0.62, 0, .93, None, 0, 20); o.frase('voz', 80, M2, 'cantar', 0.58, 0, .96, None, 0, 20); o.dedos('alaude', 80, "r:10 | r:3 A4:1 F#4:1 A4:1 B4:1 A4:1 G#4:1 F#4:1 | r:10 | r:3 F#4:1 G#4:1 A4:1 F#4:1 E4:1 D4:2 | r:10 | r:3 E5:1 C#5:1 A4:1 C#5:1 B4:1 A4:2 | r:10 | r:3 A4:1 G#4:1 F#4:1 E4:1 D4:1 A3:2", 0.55, 0, 1.0, .55, .9, .22)
    o.frase('prata', 160, M1, 'prata', 0.58, 0, .93, 0.35, 0, 20); o.frase('prata', 160, M1b, 'prata', 0.40, 0, .93, -0.2, 0.012, 20); o.dedos('alaude', 160, M1, 0.24, 0, 1.0, .55, .9, .22)
    for c in range(24): o.toques('bate', c * 10, 'd..t.d.t..' if c % 2 == 0 else 'd..t.d.t.k', {'d': lambda: dum(82), 't': lambda: tek(195), 'k': lambda: ka(290)}, 1, 0.46); o.poe('bronze', c * 10 + 7, crotalo(2200, 0.9), 0.16); (o.poe('bronze', c * 10, modos(hz('D5'), TIGELA, 1.6, 2.0, 0.4, 0.002, 0.7, 1.1), 0.18) if c % 4 == 0 else None)
    taverna(o)
    calma = o.mistura(1.3, 0.45, 0.55)
    o = Obra(80, b, 80, 0.14, 152); o.pista('lira', 0.65, 0.3, ((1200, 2, .8),), 0.3); o.pista('grave', 0.7, 0.4, ((200, 3, 1),)); o.pista('bate', 0.95, 0.35); o.pista('bronze', 0.4, 0.5, (), -0.4); o.pista('trompa', 0.45, 0.6)
    for c in range(8):
        ns = Pl[c].split(); o.dedos('lira', c * 10, ' '.join('%s:.5' % ns[i] for i in (4, 3, 2, 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 3, 4, 3, 2, 1, 2, 3)), 0.32, 0, 0.6, .6, 1, .12, .3)
        o.toques('bate', c * 10, 'D.t.t.D.t.D.t.tkD.t.' if c % 4 != 3 else 'D.t.t.D.tkD.tkDtDtDt', {'d': lambda: dum(68), 't': lambda: tek(200), 'k': lambda: ka(290)}, .5, 0.62); [o.poe('bronze', c * 10 + q, crotalo(2200, 0.5), 0.22 * g) for q, g in ((3, 1), (5, .8), (7, 1))]
        o.poe('trompa', c * 10, _seg(ns[0], 9.6 * b, 'trompa'), 0.42, -0.2, 0.01); o.poe('trompa', c * 10, _seg(ns[1], 9.6 * b, 'trompa'), 0.28, 0.25, 0.01)
    bordao(o, 'grave', ('D3',), 20, 20.5, 'murmurio', 0.5); return calma, o.mistura(1.0, 0.45, 0.45)


# ------------------------------------------------------------ o tema: a frase que se sai cantando
TEMA = "D4:.75 F4:.25 A4:2 G4:.5 F4:.5 | G4:.75 E4:.25 C4:2 E4:1 | D4:.75 F4:.25 A4:1 D5:1 C5:.5 A4:.5 | G4:3 A4:1 | B4:.75 G4:.25 D5:2 C5:.5 B4:.5 | A4:.75 F4:.25 C5:2 B4:.5 A4:.5 | G4:.5 A4:.5 F4:.5 G4:.5 E4:1 C4:.5 E4:.5 | D4:3 r:1"
BAIXA = "A3:.75 D4:.25 F4:2 E4:.5 D4:.5 | E4:.75 C4:.25 G3:2 C4:1 | A3:.75 D4:.25 F4:1 A4:1 A4:.5 F4:.5 | D4:3 F4:1 | G4:.75 D4:.25 B4:2 A4:.5 G4:.5 | F4:.75 C4:.25 A4:2 G4:.5 F4:.5 | E4:.5 F4:.5 D4:.5 E4:.5 C4:1 G3:.5 C4:.5 | A3:3 r:1"


def titulo():
    b = 0.56; Q = {'D': 'D3 A3 D4 F4 A4', 'C': 'C3 G3 C4 E4 G4', 'G': 'G2 D3 G3 B3 D4', 'F': 'F3 C4 F4 A4 C5', 'B': 'Bb2 F3 Bb3 D4 F4', 'A': 'A2 E3 A3 E4 A4', 'g': 'G2 D3 Bb3 D4 G4'}
    A = [Q[c] for c in 'DCDGGFCD']; P = [Q[c] for c in 'FDgA']; Pl = A + P + A + [Q[c] for c in 'BCDD']
    PONTE = "F4:1.5 G4:.5 A4:1 C5:1 | D5:2 C5:1 A4:1 | Bb4:1.5 A4:.5 G4:1 F4:1 | E4:2 A4:2"
    o = Obra(96, b, 96, 0.10, 161)
    o.pista('lira', 0.66, 0.45, ((260, 3, .7),), -0.35); o.pista('harpa', 0.75, 0.5, ((190, 3, .8),), 0.35); o.pista('ney', 0.58, 0.75, (), 0.1); o.pista('arco', 0.68, 0.6, ((3800, -4, 1),), -0.2); o.pista('aulos', 0.63, 0.65, ((4200, -5, .8),), 0.3); o.pista('trompa', 1.04, 0.75, (), -0.1); o.pista('voz', 0.37, 0.85); o.pista('sino', 0.52, 0.7, (), 0.3); o.pista('bate', 0.62, 0.4); o.pista('tepo', 0.4, 0.4, (), -0.45)
    arpejo(o, 'lira', Pl, 4, '0 2 1 3 2 4 3 2', .5, 0.40, 1, soa=2.0, brilho=.5)
    # primeira vez: a lira do grego diz a frase, a flauta do Egito responde
    o.dedos('harpa', 0, TEMA, 0.62, 0, 2.2, .6, 1.1, .2); o.frase('ney', 16, TEMA.split(' | ', 4)[4], 'ney', 0.66, 0, .95)
    # a ponte: o arco do norte
    o.frase('arco', 32, PONTE, 'arco', 0.62, 0, .97); o.dedos('harpa', 32, "A3+C4:2 F4:2 | A3+F4:2 D4:2 | Bb3+D4:2 G4:2 | A3+C#4:2 E4:2", 0.4)
    # segunda vez: todos
    o.frase('trompa', 48, TEMA, 'trompa', 0.52, 0, .92, -0.15); o.frase('ney', 48, TEMA, 'ney', 0.50, 1, .95); o.frase('aulos', 48, BAIXA, 'aulos', 0.40, 0, .92); o.frase('arco', 48, BAIXA, 'arco', 0.30, 0, .97); o.dedos('harpa', 48, TEMA, 0.42, 1, 1.6, .6)
    for c in range(12, 20): [o.poe('voz', c * 4, _seg(n, 4.1 * b, 'cantar'), 0.36, -0.5 + 0.33 * i, 0.02) for i, n in enumerate(Pl[c].split()[:4])]
    # e a volta: só a cabeça da frase, cada vez mais longe
    for t, v, p in ((80, 'osso', 'ney'), (84, 'aulos', 'aulos'), (88, 'ney', 'ney')): o.frase(p, t, {80: "D4:.75 F4:.25 Bb4:3", 84: "C4:.75 E4:.25 G4:3", 88: "D4:.75 F4:.25 A4:5 r:2"}[t], v, 0.45 if v != 'aulos' else 0.32)
    for c in range(24):
        cheio = 12 <= c < 20; o.toques('bate', c * 4, 'D..t..d.D.t.t.tk' if cheio else ('d.......d...t...' if c >= 4 else 'd...............'), {'d': lambda: dum(80), 't': lambda: tek(210), 'k': lambda: ka(300)}, .25, 0.55)
        if cheio: o.toques('tepo', c * 4, 'a..d.a..d..a.d..', {'a': lambda: trilha.madeira(hz('D4'), .4, .3), 'd': lambda: trilha.madeira(hz('A3'), .4, .3)}, .25, 0.5)
        if c % 2 == 0: o.poe('sino', c * 4, sininho(hz(('D5', 'A5')[c // 2 % 2]), 2.4, 1.8, .4), 0.30)
    return o.mistura(1.6, 0.5, 0.6), None


# ------------------------------------------------------------ o Álbum: a mesma frase, de pantufas
def album():
    b = 0.74; Q = {'D': 'D3 A3 D4 F#4 A4', 'b': 'B2 F#3 B3 D4 F#4', 'G': 'G2 D3 G3 B3 D4', 'A': 'A2 E3 A3 D4 E4', 'e': 'E3 B3 E4 G4 B4'}; Pl = [Q[c] for c in 'DbGADbeAGDebGADD']
    o = Obra(48, b, 48, 0.10, 171); o.pista('harpa', 0.62, 0.6, ((200, 2, .8), (3200, -3, 1)), -0.25); o.pista('sino', 0.40, 0.8, (), 0.35); o.pista('ney', 0.42, 0.85, (), 0.1); o.pista('vidro', 0.30, 0.8, (), -0.4)
    arpejo(o, 'harpa', Pl, 3, '0 2 3 4 3 2', .5, 0.40, 1, soa=2.8, brilho=.34, vida=1.3, ponto=.3)
    M = "D5:1.5 F#5:.5 A5:1 | F#5:3 | G5:1.5 F#5:.5 D5:1 | E5:3 | D5:1.5 F#5:.5 A5:1 | B5:2 A5:1 | G5:1 F#5:1 E5:1 | A5:3 | B5:1.5 A5:.5 G5:1 | F#5:2 D5:1 | E5:1.5 F#5:.5 G5:1 | F#5:3 | D5:1.5 E5:.5 G5:1 | F#5:1 E5:1 A4:1 | D5:6"
    for t, d, ns, f in notas(M): o.poe('sino', t, sininho(hz(ns[0]), min(2.6, d * b + 1.4), 1.6, .32, [1, 2.0, 2.76, 5.4], .0015), 0.50 * u(.9, 1.05), None, 0.012)
    o.frase('ney', 24, "B4:2 A4:1 | F#4:3 | G4:1.5 A4:.5 B4:1 | F#4:3 | G4:2 B4:1 | A4:3 | F#4:5 r:1", 'ney', 0.5, 0, .96)
    for t, n in ((0, 'A4'), (12, 'F#4'), (24, 'G4'), (36, 'D4')): o.poe('vidro', t, arco_metal(hz(n), 8 * b, .5, (1, 2.0), .01), 0.30, None, 0)
    return o.mistura(1.8, 0.55, 0.65, 0.095), None


# ------------------------------------------------------------ o campeão: a frase do tema de armadura
def campeao():
    b = 0.48; Q = {'D': 'D3 A3 D4 F4 A4', 'B': 'Bb2 F3 Bb3 D4 F4', 'C': 'C3 G3 C4 E4 G4', 'F': 'F3 C4 F4 A4 C5', 'A': 'A2 E3 A3 C#4 E4', 'G': 'G2 D3 G3 Bb3 D4'}; Pl = [Q[c] for c in 'DDBCDFGA']
    M1 = "D4:.75 F4:.25 A4:2.5 r:.5 | D4:.75 F4:.25 D5:2 C5:.5 A4:.5 | Bb4:1.5 A4:.5 G4:.5 F4:.5 D4:1 | E4:.75 G4:.25 C5:2 r:1 | D4:.75 F4:.25 A4:1 A4:.75 D5:.25 F5:1 | E5:.5 F5:.5 C5:2 A4:1 | Bb4:.75 G4:.25 D5:1.5 C5:.5 Bb4:1 | A4:2 E4:.5 C#4:.5 r:1"
    M2 = "F4:3 E4:.5 D4:.5 | A4:3 r:1 | D4:1.5 F4:.5 Bb4:2 | G4:3 r:1 | A4:3 G4:.5 F4:.5 | C5:3 r:1 | Bb4:1.5 A4:.5 G4:1 D4:1 | E4:2 C#4:2"
    o = Obra(96, b, 32, 0.04, 181); o.pista('arco', 0.55, 0.35, ((260, 3, .7), (3600, -4, 1)), -0.3); o.pista('trompa', 0.94, 0.7, (), 0.1); o.pista('voz', 0.51, 0.8); o.pista('citara', 0.5, 0.35, ((900, 2, .6),), 0.4); o.pista('bate', 0.85, 0.4); o.pista('bronze', 0.70, 0.6, (), 0.5)
    for c in range(24):
        ns = Pl[c % 8].split(); [o.poe('arco', c * 4 + i * .5, _seg(ns[k], .46 * b, 'arco'), 0.40 * g, -0.3, 0.005) for i, (k, g) in enumerate(((0, 1.15), (0, .6), (1, .8), (0, .65), (0, 1), (0, .6), (1, .85), (2, .75)))]
        o.toques('bate', c * 4, 'D...t.t.D..d..t.' if c % 4 != 3 else 'D...t.t.D.d.dttt', {'d': lambda: dum(66), 't': lambda: tek(170)}, .25, 0.55); (o.poe('bronze', c * 4, crotalo(1900, 1.4), 0.3) if c % 4 == 0 else None)
        if 8 <= c < 16 or c >= 20: [o.poe('voz', c * 4, _seg(n, 4.1 * b, 'cantar'), 0.34, -0.5 + 0.33 * i, 0.015) for i, n in enumerate(ns[:4])]
    arpejo(o, 'citara', Pl, 4, '0 2 3 4 3 2 3 2', .5, 0.36, 3, soa=0.9, brilho=.6, oit=0)
    o.frase('trompa', 0, M1, 'trompa', 0.60, 0, .90); o.frase('voz', 32, M2, 'cantar', 0.62, 0, .97); o.frase('trompa', 64, M1, 'trompa', 0.56, 0, .90); o.frase('trompa', 64, "A3:.75 D4:.25 F4:2.5 r:.5 | A3:.75 D4:.25 A4:2 A4:.5 F4:.5 | F4:1.5 F4:.5 D4:.5 D4:.5 Bb3:1 | C4:.75 E4:.25 G4:2 r:1 | A3:.75 D4:.25 F4:1 F4:.75 A4:.25 D5:1 | C5:.5 C5:.5 A4:2 F4:1 | G4:.75 D4:.25 Bb4:1.5 A4:.5 G4:1 | E4:2 C#4:.5 A3:.5 r:1", 'trompa', 0.40, 0, .90, -0.35)
    calma = o.mistura(1.4, 0.45, 0.5)
    o = Obra(32, b, 32, 0.04, 182); o.pista('bate', 1.0, 0.4); o.pista('corda', 0.55, 0.3, ((900, 2, .7),), 0.35); o.pista('trompa', 0.6, 0.6); o.pista('tepo', 0.5, 0.35, (), -0.4)
    for c in range(8):
        ns = Pl[c].split(); o.toques('bate', c * 4, 'D.tDt.DtD.tDtDtt', {'d': lambda: dum(58), 't': lambda: tek(150)}, .25, 0.66); o.dedos('corda', c * 4, ' '.join('%s:.25' % ns[i] for i in (4, 2, 3, 2) * 4), 0.34, 0, 0.45, .68); o.toques('tepo', c * 4, 'a.da.da.a.da.dad', {'a': lambda: trilha.madeira(hz('D4'), .3, .4), 'd': lambda: trilha.madeira(hz('A3'), .3, .4)}, .25, 0.5)
        o.poe('trompa', c * 4, _seg(ns[0], 3.7 * b, 'trompa'), 0.5, -0.2, 0.008); o.poe('trompa', c * 4 + 2, _seg(ns[1], 1.8 * b, 'trompa'), 0.42, 0.2, 0.008)
    return calma, o.mistura(1.1, 0.45, 0.45)


# ------------------------------------------------------------ o último: vidro, terra, e alguma coisa imensa que respira do outro lado
def ultimo():
    b = 0.72; o = Obra(80, b, 40, 0.08, 191)
    o.pista('vidro', 0.85, 0.8, (), 0.15); o.pista('fundo', 0.55, 0.6, ((3000, -4, 1),)); o.pista('voz', 0.5, 0.8); o.pista('gota', 0.95, 0.9, (), -0.3); o.pista('formiga', 1.05, 0.35); o.pista('bafo', 0.09, 0.4); o.pista('corda', 0.45, 0.6, ((300, 2, .8),), -0.2)
    # a frase do tema, de cabeça para baixo, em vidro
    M = "D5:.75 B4:.25 G#4:3 r:1 | A4:.75 F4:.25 D4:3 r:1 | D5:.75 B4:.25 G#4:1 E4:1 F4:1 r:1 | G#4:4 r:1 | E5:.75 C#5:.25 A4:2 G#4:1 F4:1 | A4:.75 F4:.25 E4:3 r:1 | F4:1 G#4:1 B4:1 D5:1 C#5:1 | D5:4 r:1"
    o.frase('vidro', 0, M, 'vidro', 0.62, 0, .99, None, 0, 10); o.frase('vidro', 0, M, 'vidro', 0.22, 1, .99, 0.5, 0.05, 10); o.frase('vidro', 40, M, 'vidro', 0.40, 0, .99, -0.3, 0, 10); o.frase('voz', 40, M, 'murmurio', 0.50, 0, .97, 0.2, 0.03, 10)
    for t, d, ns, f in notas(M): o.poe('gota', t + 40, sininho(hz(ns[0]) * 2, 1.8, 1.3, .35, TIGELA, .004), 0.26, None, 0.015)
    for c in range(16):
        r = ('D3', 'D3', 'F3', 'E3', 'D3', 'A2', 'Bb2', 'D3')[c % 8]; [o.poe('corda', c * 5 + t, dedilha(hz(r) * m, 2.4, .3, 1.2, .3), 0.5 * g) for t, m, g in ((0, 1, 1), (2.5, 1.5, .45), (4, 2, .35))]
        if c % 2 == 0: o.poe('fundo', c * 5, _seg('D3', 10.4 * b, 'murmurio'), 0.50, -0.3, 0); o.poe('fundo', c * 5, _seg(('A3', 'G#3')[c // 2 % 2], 10.4 * b, 'murmurio'), 0.30, 0.3, 0)
        # (as formigas: milhares de passos, em cinco)
        for i in range(20): o.poe('formiga', c * 5 + i * .25, estalo(0.0009, 2600, 8500), (0.42 if i % 4 == 0 else 0.20) * u(0.5, 1), u(-0.8, 0.8), 0.012)
        for _ in range(4): o.poe('gota', c * 5 + u(0, 5), modos(u(1400, 3200), [1, 2.0], .25, .5, .6), 0.06 * u(.3, 1), u(-.9, .9), 0)
    for c in range(8): d = 9.8 * b; o.poe('bafo', c * 10, K.nuvem(d, lambda tt, f, d=d: K.sino_f(f, 420 + 520 * np.sin(np.pi * tt / d) ** 2, 0.7) * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2), 1.0, 0, 0)
    calma = o.mistura(2.4, 0.6, 0.7, 0.10)
    o = Obra(40, b, 40, 0.08, 192); o.pista('coracao', 0.95, 0.4); o.pista('formiga', 1.1, 0.35); o.pista('vidro', 0.7, 0.7); o.pista('fundo', 0.6, 0.6); o.pista('corda', 0.5, 0.4, ((900, 2, .8),), 0.3)
    for c in range(8):
        [o.poe('coracao', c * 5 + t, dum(62), 0.62 * g) for t, g in ((0, 1), (.33, .7), (2, .9), (2.33, .65), (4, .8), (4.5, .6))]
        for i in range(40): o.poe('formiga', c * 5 + i * .125, estalo(0.001, 1800, 7500), (0.5 if i % 4 == 0 else 0.24) * u(.5, 1), 0.7 * np.sin(i * 0.4), 0.005)
        ns = (('D4', 'F4', 'G#4', 'B4'), ('D4', 'F4', 'A4', 'B4'), ('F4', 'G#4', 'B4', 'D5'), ('E4', 'G#4', 'B4', 'D5'))[c % 4]; o.dedos('corda', c * 5, ' '.join('%s:.25' % ns[(i * 3) % 4] for i in range(20)), 0.30, 0, 0.5, .7); o.poe('vidro', c * 5, arco_metal(hz(ns[3]), 4.8 * b, .7, (1, 2.71)), 0.30, 0.4 * (-1) ** c, 0)
    for c in range(4): o.poe('fundo', c * 10, _seg('D3', 9.8 * b, 'trompa'), 0.42, -.2, 0); o.poe('fundo', c * 10 + 5, _seg(('G#3', 'A3')[c % 2], 4.8 * b, 'trompa'), 0.36, .25, 0)
    return calma, o.mistura(1.8, 0.5, 0.55)


MUSICAS = {f.__name__: f for f in (romano, grego, egipcio, nordico, asteca, classico, titulo, album, campeao, ultimo)}


def salva(y, arq):
    q = int(PONTA * K.SR); z = np.concatenate([y[-q:], y, y[:q + 2000]])
    with wave.open(arq, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(K.SR); w.writeframes((np.clip(z, -1, 1) * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    P = sys.argv[1]; os.makedirs(P, exist_ok=True)
    for n in sys.argv[2:] or MUSICAS:
        taxa(32000); c, t = MUSICAS[n](); J = {}
        for nome, y in (('calma', c), ('tensao', t)):
            if y is None: continue
            salva(y, os.path.join(P, '%s-%s.wav' % (n, nome))); m = y.mean(1); J[nome] = dict(dura=len(y) / K.SR, db=round(float(K.forca_db(m, K.SR)), 2), pico=round(float(np.abs(y).max()), 3), rms=round(float(20 * np.log10(np.sqrt((y ** 2).mean()))), 2))
        json.dump(J, open(os.path.join(P, n + '.json'), 'w')); print(n, J, *MEDIDAS, flush=True); MEDIDAS.clear()
