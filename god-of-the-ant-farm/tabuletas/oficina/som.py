# ============================================================
#  Os sons das Tabuletas: cada um uma cena curta (o que se espera, o contato, o rabo).
#    bash py.sh oficina/som.py PASTA [nome,nome…]    faz os WAV (e PASTA/sons.json: o contato, a força, a sala de cada um)
#  Depois: oficina/som_junta.py PASTA — os bancos de mp3 e o índice.
#  @som('nome', banco, vezes, forca, contato, …): forca é a família de altura (LEVE, MEDIO…); duas formas do mesmo nome são variações.
# ============================================================
import json
import os
import sys
import wave
import zlib
import numpy as np
from som_kit import *  # noqa: F401,F403
from som_kit import Sorte
import som_kit as K
import trilha
from musica_kit import limita

LISTA = []
# (o alvo de cada família, em dB, medido como num telefone)
TOQUE, LEVE, MEDIO, FORTE, GRANDE = -30, -26, -21.5, -17.5, -14.5
MATS = ('pedra', 'barro', 'madeira', 'vidro')
POVOS = ('romano', 'grego', 'egipcio', 'nordico', 'asteca', 'classico')


def som(nome, banco, vezes=1, forca=MEDIO, c=0.0, r=0.16, p=0.0, pd=0.6, fixo=0):
    """c: o contato (s) · r: quanto vai para a sala · p, pd: quanto e por quanto tempo a música cede · fixo: nunca muda de nota."""
    def d(fn): LISTA.append(dict(nome=nome, banco=banco, vezes=vezes, forca=forca, c=c, r=r, p=p, pd=pd, fixo=fixo, fn=fn)); return fn
    return d


# ------------------------------------------------------------ a mesa: a tabuleta na mão
for _m in MATS:
    _v = 2 if _m == 'vidro' else 3

    @som('pega-' + _m, 'mesa', _v, LEVE - 1, 0.02)
    def _(m=_m):
        F = Fita(0.34); F.poe(0, atrito(0.09, m, [(0, 0.1), (0.04, 0.8), (0.09, 0)], 90), 0.13); F.poe(0.018, tabua(m, 0.6, u(0.95, 1.05), 0.9), 0.9); F.poe(u(0.055, 0.075), tabua(m, 0.4, 0.8, 0.5), 0.40)
        F.poe(0.03, sopro(0.24, [(0, 700), (0.12, 1500), (0.24, 1100)], 0.7, [(0, 0), (0.09, 1), (0.24, 0)]), 0.035); return F.y

    @som('pousa-' + _m, 'mesa', _v, MEDIO - 1.5, 0.012)
    def _(m=_m):
        # (uma quina primeiro, depois a tábua inteira com o ar que foge debaixo dela, e um tremor)
        F = Fita(0.62); a = u(0.020, 0.034); F.poe(0.008, tabua(m, 0.55, 0.9, 0.7), 0.5); F.poe(0.008 + a, tabua(m, 0.95, 1.08, 0.75), 1.0); F.poe(0.008 + a, tampo(1.0, 0.5), 0.85)
        F.poe(0.004 + a, sopro(0.09, [(0, 900), (0.09, 350)], 0.8, [(0, 1), (0.03, 0.6), (0.09, 0)]), 0.20); F.poe(0.008 + a + u(0.05, 0.07), tabua(m, 0.35, 1.0, 0.5), 0.22); F.poe(0.008 + a + u(0.085, 0.10), tabua(m, 0.25, 1.0, 0.5), 0.10); return F.y

    @som('vira-' + _m, 'mesa', _v, MEDIO - 1, 0.17)
    def _(m=_m):
        F = Fita(0.75); F.poe(0, tabua(m, 0.3, 0.9, 0.6), 0.35); F.poe(0, sopro(0.22, [(0, 420), (0.11, 1700), (0.22, 700)], 0.55, [(0, 0), (0.11, 1), (0.2, 0.25), (0.22, 0)]), 0.26)
        F.poe(0.17, tabua(m, 1.0, 1.0, 0.85), 1.0); F.poe(0.17, tampo(1.0, 0.45), 0.75); F.poe(0.17 + u(0.05, 0.07), tabua(m, 0.4, 0.95, 0.5), 0.22); F.poe(0.17 + u(0.10, 0.12), tabua(m, 0.3, 0.95, 0.4), 0.09); return F.y

    @som('desliza-' + _m, 'mesa', 1 if _m == 'vidro' else 2, LEVE, 0.0)
    def _(m=_m):
        d = u(0.34, 0.42); F = Fita(d + 0.12); F.poe(0, atrito(d, m, [(0, 0), (0.05, 0.9), (d * 0.5, 0.75), (d, 0)]), 0.9); F.poe(d * 0.93, tabua(m, 0.3, 1.0, 0.5), 0.35); F.poe(d * 0.93, tampo(0.4, 0.2, 0.5), 0.25); return F.y

    @som('cacos-' + _m, 'mesa', 2 if _m != 'vidro' else 1, MEDIO, 0.10, 0.22)
    def _(m=_m): return apara(cacos(m, 20, 1.5, 0.13, 0.15), 0.004)

    @som('batida-' + _m, 'mesa', 2 if _m != 'vidro' else 1, GRANDE, 0.15, 0.24, 0.55, 0.7)
    def _(m=_m):
        # (o ar que se fecha entre as duas; o choque: o seco, o corpo, a mesa inteira; os copos que tremem; o pó)
        F = Fita(1.7); F.poe(0, sopro(0.17, [(0, 260), (0.13, 1500), (0.17, 2100)], 0.75, [(0, 0), (0.14, 1), (0.165, 0.1), (0.17, 0)]), 0.55)
        c = 0.15; F.poe(c, tabua(m, 1.2, 1.15, 1.3), 1.5); F.poe(c + 0.004, tabua(m, 1.1, 0.86, 1.1), 1.2); F.poe(c + 0.011, tabua(m, 0.9, 1.5, 1.2), 0.9); F.poe(c, estalo(0.006, 450, 8000), 0.95)
        F.poe(c, pesa(soma(tampo(1.5, 0.9, 1.3) * 0.9, baque(62, 95) * 0.8), 2.6), 1.15); F.poe(c + 0.012, pesa(tampo(1.1, 0.7, 0.8), 2), 0.55)
        for k in range(5): F.poe(c + 0.03 + u(0.01, 0.05) * (k + 1), modos(u(1500, 3100), VASO, 0.22, 0.4, 0.8), 0.055 * u(0.5, 1) * 0.8 ** k)   # (os copos e os pratos)
        F.poe(c + 0.02, nuvem(0.9, lambda tt, f: sino_f(f, 900, 1.3) * np.exp(-tt * 5.5)), 0.13); return F.y

    @som('racha-' + _m, 'mesa', 1, MEDIO + 1, 0.20)
    def _(m=_m):
        # (as fibras cedem uma a uma, cada vez mais depressa, e a tábua se abre)
        F = Fita(0.75); t = 0.0; p = 0.06
        while t < 0.195: F.poe(t, tabua(m, u(0.3, 0.8), u(0.25, 0.55), 0.35), 0.18 + 1.2 * t); F.poe(t, estalo(0.0012, 1500, 9000), 0.25 + t); t += p * u(0.6, 1.3); p *= 0.80; p = max(p, 0.009)
        F.poe(0.20, tabua(m, 1.2, 0.72, 0.9), 1.0); F.poe(0.20, estalo(0.012, 700, 8000), 0.9); F.poe(0.2, tampo(0.9, 0.35, 0.6), 0.6)
        for k in range(5): F.poe(0.22 + u(0, 0.16), tabua(m, 0.6, u(0.2, 0.4), 0.4), 0.25 * u(0.4, 1))
        return F.y


@som('embaralha', 'mesa', 2, LEVE + 1)
def _():
    F = Fita(1.35); t = 0.02
    for k in range(15): F.poe(t, tabua('madeira', u(0.3, 0.75), u(0.85, 1.15), 0.6), 0.55 * u(0.6, 1)); F.poe(t, atrito(0.07, 'madeira', [(0, 0.3), (0.03, 1), (0.07, 0)], 120), 0.35); t += u(0.045, 0.075) * (1.35 if k in (6, 7) else 1)
    F.poe(t + 0.05, tabua('madeira', 0.9, 1.1), 0.9); F.poe(t + 0.05, tampo(0.9, 0.4), 0.8); F.poe(t + 0.14, tabua('madeira', 0.6, 1.0), 0.5); F.poe(t + 0.14, tampo(0.5, 0.3), 0.4); return F.y


@som('leque', 'mesa', 2, LEVE - 2)
def _():
    F = Fita(0.5)
    for k in range(5): F.poe(0.02 + k * 0.045 + u(0, 0.012), tabua('madeira', 0.35 + 0.05 * k, 0.9 - 0.04 * k, 0.5), 0.45); F.poe(0.01 + k * 0.045, atrito(0.06, 'madeira', [(0, 0.3), (0.03, 0.9), (0.06, 0)], 120), 0.3)
    return F.y


@som('volta-mao', 'mesa', 2, LEVE)
def _():
    F = Fita(0.45); F.poe(0, sopro(0.3, [(0, 1500), (0.2, 650), (0.3, 500)], 0.6, [(0, 0), (0.08, 1), (0.3, 0)]), 0.45); F.poe(0.24, tabua('madeira', 0.5, 0.9, 0.5), 0.6); F.poe(0.27, tabua('madeira', 0.3, 0.8, 0.4), 0.3); return F.y


@som('nega', 'mesa', 2, LEVE)
def _():
    # (não pode: dois toques surdos de nó de dedo, o segundo mais baixo; nunca um zumbido)
    F = Fita(0.42)
    for t, f, g in ((0.01, 196, 1.0), (0.13, 147, 0.9)): F.poe(t, modos(f, [1, 2.3, 3.1, 4.6], 0.09, 0.2, 0.3, 0.02, 0.8, 0.8), g); F.poe(t, tampo(0.45, 0.2, 0.4), 0.5 * g)
    return F.y


@som('pano', 'mesa', 2, LEVE)
def _():
    d = 0.6; n = int(d * SR); t = T(d); g = np.interp(np.arange(n), np.linspace(0, n, 46), Sorte.r.uniform(0.1, 1, 46) ** 1.5); y = nuvem(d, lambda tt, f: sino_f(f, 1700, 1.0) + 0.5 * sino_f(f, 420, 0.7)) * g * linha(t, [(0, 0), (0.12, 1), (0.34, 0.7), (0.6, 0)])
    F = Fita(d); F.poe(0, y, 1.0); F.poe(0.30, sopro(0.26, [(0, 900), (0.26, 380)], 0.7, [(0, 0), (0.07, 1), (0.26, 0)]), 0.5); return F.y


@som('rodada', 'mesa', 1, MEDIO - 1, 0.02, 0.30)
def _():
    # (a rodada nova: um tambor de mão e uma tigela de bronze em ré, uma chamada, não um alarme)
    F = Fita(2.1); F.poe(0.012, pele(98, 0.6, 0.4, 0.4), 0.7); F.poe(0.012, tampo(0.6, 0.4), 0.4); F.poe(0.02, modos(hz('D4'), TIGELA, 1.7, 2.0, 0.35, 0.002, 0.7, 1.1), 0.65); F.poe(0.02, modos(hz('D4') * 1.004, TIGELA, 1.5, 2.0, 0.35, 0.002, 0.7, 1.1), 0.5)
    F.poe(0.16, modos(hz('A4'), TIGELA, 1.2, 1.7, 0.35, 0.002, 0.7, 1.1), 0.42); return F.y


@som('altar', 'mesa', 1, LEVE + 1, 0.3, 0.3)
def _():
    F = Fita(1.1); F.poe(0, atrito(0.42, 'pedra', [(0, 0), (0.1, 0.8), (0.34, 0.6), (0.42, 0)], 40), 0.7); F.poe(0.38, tabua('pedra', 0.7, 2.6, 0.6), 0.7); F.poe(0.38, tampo(0.8, 0.5), 0.8); return F.y


@som('rufar', 'mesa', 1, FORTE, 2.38, 0.25, 0.45, 2.4)
def _():
    # (o rufo que cresce até o virar: a pele, a respiração que sobe, e o silêncio de um piscar antes)
    F = Fita(2.42); t = 0.0; k = 0
    while t < 2.30:
        q = t / 2.30; g = 0.10 + 0.9 * q ** 1.7; F.poe(t + u(-0.004, 0.004), pele(104 + 22 * q + (6 if k % 2 else 0), 0.28, 0.20, 0.25 + 0.4 * q, 0.15, 0.25 + 0.6 * q), g * u(0.8, 1.05) * (1.12 if k % 4 == 0 else 0.9)); t += 0.088 - 0.036 * q; k += 1
    F.poe(0, sopro(2.36, [(0, 180), (1.4, 420), (2.36, 1900)], 0.8, [(0, 0), (1.2, 0.18), (2.28, 1), (2.36, 0)]), 0.42); F.poe(0.5, arco_metal(hz('D5'), 1.86, 0.95, ar=0.01), 0.10); F.poe(0.5, arco_metal(hz('A5'), 1.86, 0.97, ar=0.01), 0.06)
    F.y[int(2.33 * SR):] *= np.linspace(1, 0, len(F.y) - int(2.33 * SR)) ** 2; return F.y


@som('luz-escapa', 'mesa', 1, MEDIO - 2, 0.0, 0.3)
def _():
    F = Fita(1.1); F.poe(0, sopro(0.9, [(0, 2200), (0.9, 5200)], 0.7, [(0, 0), (0.35, 0.8), (0.9, 0)]), 0.16)
    for i, n in enumerate(('D5', 'A5', 'D6', 'E6')): F.poe(0.03 + 0.05 * i, arco_metal(hz(n), 0.9 - 0.05 * i, 0.5, (1, 2.0, 3.01)), 0.32 / (1 + i * 0.35))
    return F.y


# ------------------------------------------------------------ as oferendas: cada matéria pousa no altar com a sua voz
def of(nome, forca=MEDIO - 1): return som('oferenda-' + nome, 'mesa', 1, forca, 0.03, 0.22)


def pousa_no_altar(F, t=0.03, g=0.7, f=0.7): F.poe(t, tampo(f, 0.4, 0.9), g); F.poe(t, tabua('pedra', f, 2.2, 0.35), g * 0.35)


@of('anfora')
def _():
    F = Fita(1.3); pousa_no_altar(F); F.poe(0.03, modos(410, VASO, 0.26, 0.6, 0.6), 0.9); F.poe(0.10, modos(425, VASO, 0.2, 0.5, 0.5), 0.35); t = T(1.1)
    F.poe(0.06, gotas(1.0, 46, (380, 1500), [(0, 1), (0.25, 0.8), (0.45, 0.25), (0.62, 0.7), (1.0, 0.0)], (0.03, 0.1)), 0.42); return F.y   # (o vinho balança lá dentro)


@of('pao')
def _():
    F = Fita(0.6); pousa_no_altar(F, 0.03, 0.8, 0.6); F.poe(0.03, sopro(0.12, [(0, 700), (0.12, 260)], 0.8, [(0, 1), (0.12, 0)]), 0.5)
    for k in range(16): F.poe(0.04 + Sorte.r.exponential(0.09), estalo(0.0012, 1400, 7000), 0.32 * u(0.2, 1))   # (a casca estala)
    return F.y


@of('lamparina')
def _():
    F = Fita(1.2); pousa_no_altar(F, 0.03, 0.55); F.poe(0.03, modos(880, VASO, 0.16, 0.4, 0.65), 0.8); F.poe(0.22, sopro(0.3, [(0, 380), (0.08, 1300), (0.3, 520)], 0.8, [(0, 0), (0.05, 1), (0.3, 0)]), 0.42); F.poe(0.3, chama_de_fogo(0.8, 0.6, 16, [(0, 0.7), (0.8, 0)]), 0.28); return F.y


@of('flauta')
def _():
    F = Fita(1.2)
    for t, g in ((0.03, 1), (0.10, 0.6), (0.155, 0.35), (0.20, 0.2)): F.poe(t, modos(980, [1, 2.2, 3.7, 5.1], 0.075, 0.2, 0.6), g * 0.7)
    F.poe(0.03, tampo(0.4, 0.3), 0.5); F.poe(0.26, trilha.flauta(hz('A4'), 0.75, -1.2, 0.2, 0.006), 0.30); return F.y


@of('cesta')
def _():
    F = Fita(0.9); pousa_no_altar(F, 0.05, 0.6, 0.5)
    for k in range(26): F.poe(0.01 + 0.5 * Sorte.r.random() ** 1.6, modos(u(900, 2300), [1, 1.9, 3.1], 0.03, 0.08, 0.6), 0.4 * u(0.2, 1))   # (o vime range)
    for k in range(3): F.poe(0.12 + 0.09 * k + u(0, 0.03), modos(u(300, 380), [1, 1.8, 2.9], 0.06, 0.15, 0.2), 0.45 * 0.75 ** k)
    return F.y


@of('espelho')
def _():
    F = Fita(1.9); pousa_no_altar(F, 0.03, 0.4)
    F.poe(0.03, modos(740, DISCO, 1.3, 1.8, 0.85, 0.004, 0.7, 0.5), 0.8); F.poe(0.03, modos(743.5, DISCO, 1.2, 1.8, 0.8, 0.004, 0.7, 0.5), 0.5); F.poe(0.11, modos(741, DISCO, 0.8, 1.2, 0.7), 0.22); return F.y


@of('touro')
def _():
    F = Fita(1.7); pousa_no_altar(F, 0.03, 0.9, 1.0); F.poe(0.10, tampo(0.6, 0.3), 0.6)
    for t, g in ((0.05, 1), (0.36, 0.55), (0.62, 0.28)): F.poe(t, modos(466, [1, 1.48, 2.35, 3.4, 4.9], 0.5, 1.0, 0.7, 0.01, 0.6), 0.55 * g)   # (o cincerro)
    t = 0.7; F.poe(0.22, banda(ruido(int(t * SR)), 180, 900, 1) * linha(T(t), [(0, 0), (0.12, 1), (0.3, 0.35), (0.7, 0)]), 0.45); return F.y   # (e o bafo)


@of('elmo')
def _():
    F = Fita(1.3); pousa_no_altar(F, 0.03, 0.6)
    F.poe(0.03, modos(523, [1, 1.37, 1.93, 2.61, 3.22, 4.3, 5.7, 7.1], 0.65, 1.2, 0.85, 0.01, 0.6, 0.3), 0.95)
    for t, y, g in quica(lambda k: modos(530, [1.37, 1.93, 3.22, 5.7], 0.22, 0.4, 0.8), 0.13, 5, 0.085, 0.62, 0.6): F.poe(t, y, 0.4 * g)
    return F.y


@of('mascara')
def _():
    F = Fita(0.9); pousa_no_altar(F, 0.03, 0.5); F.poe(0.03, modos(330, [1, 1.9, 2.6, 3.9, 5.2], 0.11, 0.3, 0.45), 1.0); F.poe(0.14, modos(345, [1, 1.9, 2.6, 3.9], 0.09, 0.3, 0.4), 0.55); F.poe(0.24, modos(335, [1, 1.9, 2.6], 0.08, 0.2, 0.35), 0.3)
    F.poe(0.3, pele(196, 0.4, 0.25, 0.5), 0.25); return F.y


@of('lira')
def _():
    F = Fita(2.0); pousa_no_altar(F, 0.03, 0.5)
    for i, n in enumerate(('D4', 'G4', 'A4', 'D5', 'E5', 'A5')): F.poe(0.05 + 0.026 * i + u(0, 0.008), corda(n, 1.7, 0.45, 0.8), 0.34)
    return F.y


@of('colar')
def _():
    F = Fita(1.0); F.poe(0.03, tampo(0.35, 0.3), 0.4)
    for k in range(34): F.poe(0.02 + 0.42 * Sorte.r.random() ** 1.4, modos(u(2100, 4300), [1, 1.6, 2.5], u(0.02, 0.06), 0.1, 0.9), 0.4 * u(0.2, 1))
    for t, y, g in quica(lambda k: modos(3100, [1, 1.7], 0.05, 0.1, 0.9), 0.5, 5, 0.09): F.poe(t, y, 0.3 * g)
    return F.y


@of('taca')
def _():
    F = Fita(2.0); pousa_no_altar(F, 0.03, 0.45); f = hz('D5')
    for q, g in ((1, 1), (1.003, 0.7)): F.poe(0.03, modos(f * q, TIGELA, 1.5, 1.9, 0.85, 0.002, 0.75, 0.6), 0.7 * g)
    F.poe(0.03, gotas(0.7, 14, (900, 2400), [(0, 1), (0.7, 0)]), 0.2); return F.y


@of('manto')
def _():
    d = 1.0; n = int(d * SR); g = np.interp(np.arange(n), np.linspace(0, n, 40), Sorte.r.uniform(0.1, 1, 40)); F = Fita(d)
    F.poe(0, nuvem(d, lambda tt, f: sino_f(f, 900, 1.1) + 0.4 * sino_f(f, 3200, 0.8)) * g * linha(T(d), [(0, 0), (0.16, 1), (0.5, 0.6), (1.0, 0)]), 1.0); F.poe(0.34, tampo(0.5, 0.3, 1.2), 0.5); F.poe(0.36, moeda(1980, 0.4), 0.16); return F.y


@of('barco')
def _():
    F = Fita(1.7); pousa_no_altar(F, 0.03, 0.7); F.poe(0.03, modos(210, [1, 1.7, 2.4, 3.3, 4.6], 0.2, 0.5, 0.4), 0.9)
    F.poe(0.15, gotas(1.4, 60, (320, 1300), [(0, 0.8), (0.3, 0.3), (0.65, 1), (1.4, 0)], (0.03, 0.1)), 0.34); F.poe(0.2, nuvem(1.3, lambda tt, f: sino_f(f, 700, 0.9) * (0.5 - 0.5 * np.cos(2 * np.pi * tt / 0.65))), 0.12)
    F.poe(0.60, range_madeira(0.38), 0.3); return F.y


def range_madeira(d, f=(38, 62, 34), corpo=(310, 620, 1240)):
    """a madeira que range: ela prende e solta, dezenas de vezes por segundo, e o corpo dela responde."""
    n = int(d * SR); t = T(d); fr = linha(t, [(0, f[0]), (d * 0.55, f[1]), (d, f[2])]) * (1 + 0.12 * np.interp(np.arange(n), np.linspace(0, n, 24), Sorte.r.normal(0, 1, 24))); p = np.cumsum(fr) / SR
    x = np.diff(np.floor(p), prepend=0) * (0.6 + 0.4 * Sorte.r.random(n)); y = sum(banda(x, c * 0.9, c * 1.12, 1) * a for c, a in zip(corpo, (1, 0.9, 0.6))); y /= np.abs(y).max() + 1e-9; return y * env(n, d * 0.25, d * 0.3)


@of('arca')
def _():
    F = Fita(1.2); pousa_no_altar(F, 0.03, 1.0, 1.1); F.poe(0.03, modos(150, [1, 1.6, 2.3, 3.4, 4.7, 6.1], 0.2, 0.5, 0.45), 1.0); F.poe(0.11, modos(158, [1, 1.6, 2.3, 3.4], 0.16, 0.4, 0.4), 0.45)
    F.poe(0.24, modos(1500, [1, 1.6, 2.7], 0.09, 0.2, 0.85), 0.28); F.poe(0.31, modos(1240, [1, 1.6, 2.7], 0.12, 0.3, 0.85), 0.34); return F.y


@of('coroa', MEDIO)
def _():
    # (o aro de ouro roda no pé do altar, cada vez mais depressa e mais baixo, e se assenta)
    F = Fita(2.3); F.poe(0.03, tampo(0.7, 0.4), 0.55); F.poe(0.03, modos(hz('D5'), [1, 2.8, 5.2, 7.9], 1.4, 2.0, 0.9, 0.003, 0.7, 0.5), 0.7); t = 0.12; p = 0.15; g = 0.8
    while p > 0.022 and t < 1.5: F.poe(t, modos(hz('D5') * u(0.995, 1.005), [1, 2.8, 5.2], 0.35, 0.5, 0.85), 0.33 * g); t += p; p *= 0.86; g *= 0.955
    F.poe(t, modos(hz('A5'), [1, 2.8], 0.9, 1.0, 0.8, 0.002), 0.3); return F.y


@of('fogo', MEDIO)
def _():
    F = Fita(1.7); pousa_no_altar(F, 0.03, 0.8); F.poe(0.0, sopro(0.5, [(0, 200), (0.12, 900), (0.5, 420)], 0.9, [(0, 0), (0.08, 1), (0.5, 0)]), 0.7); F.poe(0.08, chama_de_fogo(1.6, 1.0, 26, [(0, 1), (0.6, 0.6), (1.6, 0)]), 0.55); return F.y


@of('trono', MEDIO)
def _():
    F = Fita(1.7); F.poe(0, atrito(0.6, 'pedra', [(0, 0), (0.15, 1), (0.5, 0.8), (0.6, 0)], 30), 0.55); F.poe(0, banda(ruido(int(0.6 * SR)), 90, 420, 1) * linha(T(0.6), [(0, 0), (0.15, 1), (0.6, 0.6)]), 0.6)
    F.poe(0.6, pesa(tampo(1.5, 0.9, 1.4), 2.4), 1.2); F.poe(0.6, tabua('pedra', 1.0, 3.4, 1.3), 0.8); F.poe(0.63, tabua('pedra', 0.7, 2.7, 1.0), 0.4); F.poe(0.66, gongo(hz('D3'), 1.0), 0.18); return F.y


# ------------------------------------------------------------ a chama
@som('chama-acende', 'mesa', 2, MEDIO, 0.10, 0.2)
def _():
    F = Fita(1.15); F.poe(0, sopro(0.42, [(0, 260), (0.10, 1500), (0.42, 520)], 0.85, [(0, 0), (0.09, 1), (0.2, 0.45), (0.42, 0)]), 0.85); F.poe(0.10, chama_de_fogo(1.0, 1.0, 26, [(0, 1), (0.35, 0.5), (1.0, 0)]), 0.6)
    F.poe(0.10, tampo(0.5, 0.3, 1.3), 0.3); F.poe(0.12, arco_metal(hz('A4'), 0.7, 0.3, (1, 2, 3)), 0.10); return F.y


@som('chama-ganha', 'mesa', 2, LEVE, 0.04, 0.22)
def _():
    F = Fita(0.8); F.poe(0, sopro(0.24, [(0, 500), (0.05, 1700), (0.24, 800)], 0.7, [(0, 0), (0.04, 1), (0.24, 0)]), 0.55); F.poe(0.03, chama_de_fogo(0.45, 0.7, 20, [(0, 1), (0.45, 0)]), 0.3); F.poe(0.045, sininho(hz('A5'), 0.7, 0.5, 0.4), 0.26); return F.y


@som('chama-apaga', 'mesa', 2, LEVE + 1, 0.03, 0.22)
def _():
    F = Fita(0.95); F.poe(0, sopro(0.22, [(0, 1200), (0.22, 420)], 0.8, [(0, 0), (0.03, 1), (0.22, 0)]), 0.8); F.poe(0.08, nuvem(0.85, lambda tt, f: sino_f(f, 5200, 0.7) * np.exp(-tt * 5) + 0.3 * sino_f(f, 1800, 0.7) * np.exp(-tt * 8)), 0.36); return F.y


@som('chama-gasta', 'mesa', 1, LEVE, 0.05, 0.2)
def _():
    F = Fita(0.6); F.poe(0, sopro(0.5, [(0, 500), (0.5, 2100)], 0.7, [(0, 0), (0.12, 1), (0.5, 0)]), 0.5); F.poe(0.04, chama_de_fogo(0.5, 0.8, 24, [(0, 0.5), (0.3, 1), (0.5, 0)]), 0.5); return F.y


# ------------------------------------------------------------ a glória
@som('gloria', 'mesa', 2, LEVE + 1.5, 0.004, 0.26, fixo=1)
def _():
    F = Fita(0.75); f = hz('D5'); F.poe(0, modos(f, [1, 2.0, 2.76, 4.1, 5.4], 0.6, 0.72, 0.8, 0.0015, 0.7, 0.9), 0.85); F.poe(0, modos(f * 2.003, [1, 2.76], 0.35, 0.5, 0.8, 0.0015), 0.35); F.poe(0, moeda(3100, 0.25), 0.14); F.poe(0, tabua('madeira', 0.4, 0.6, 0.5), 0.10); return F.y


@som('gloria-alta', 'mesa', 1, LEVE + 1.5, 0.004, 0.26, fixo=1)
def _():
    F = Fita(0.7); f = hz('D6'); F.poe(0, modos(f, [1, 2.0, 2.76, 4.1], 0.5, 0.65, 0.75, 0.0015, 0.7, 1.0), 0.85); F.poe(0, modos(f / 2, [1], 0.4, 0.6, 0.5), 0.25); F.poe(0, moeda(3600, 0.2), 0.12); return F.y


@som('gloria-fim', 'mesa', 1, MEDIO, 0.004, 0.32, 0.2, 0.5, fixo=1)
def _():
    F = Fita(2.0)
    for n, g in (('D5', 0.8), ('A5', 0.65), ('D6', 0.7), ('E6', 0.22)): F.poe(0.002, sininho(hz(n), 1.8, 1.4, 0.55, [1, 2.0, 2.76, 5.4], 0.002), g * 0.6)
    F.poe(0, tampo(0.5, 0.35), 0.4); F.poe(0, corda('D4', 1.6, 0.5), 0.3)
    for k in range(9): F.poe(0.08 + 0.6 * Sorte.r.random(), moeda(u(2600, 4600), 0.2), 0.07 * u(0.4, 1))
    return F.y


@som('leva', 'mesa', 2, MEDIO - 0.5, 0.42, 0.24)
def _():
    F = Fita(1.35); F.poe(0, sopro(0.46, [(0, 420), (0.3, 1700), (0.46, 900)], 0.65, [(0, 0), (0.28, 1), (0.46, 0)]), 0.6); F.poe(0.42, tampo(0.7, 0.4), 0.7); F.poe(0.42, tabua('pedra', 0.5, 1.4, 0.4), 0.3)
    for i, n in enumerate(('D5', 'A5')): F.poe(0.43 + 0.07 * i, sininho(hz(n), 0.85, 0.7, 0.5, [1, 2.0, 2.76]), 0.36)
    return F.y


@som('perde-rodada', 'mesa', 1, LEVE + 1, 0.02, 0.24)
def _():
    F = Fita(1.1); F.poe(0.01, corda('A3', 1.0, 0.25, 0.7), 0.55); F.poe(0.15, corda('E3', 0.95, 0.22, 0.8), 0.6); F.poe(0.02, tampo(0.35, 0.4, 1.0), 0.45); return F.y


@som('empate', 'mesa', 1, MEDIO - 0.5, 0.02, 0.28)
def _():
    # (as duas ficam em pé: duas notas iguais que se seguram, e a oferenda gira no altar)
    F = Fita(1.7)
    for t in (0.01, 0.13): F.poe(t, tabua('madeira', 0.9, 1.1), 0.7); F.poe(t, tampo(0.7, 0.4), 0.6)
    F.poe(0.2, modos(hz('A4'), TIGELA, 1.1, 1.5, 0.4, 0.002, 0.7, 1.1), 0.4); F.poe(0.2, modos(hz('A4') * 1.0075, TIGELA, 1.1, 1.5, 0.4, 0.002, 0.7, 1.1), 0.4); return F.y


# ------------------------------------------------------------ o dobrar e os passos grandes
@som('dobra', 'mesa', 1, GRANDE, 0.62, 0.28, 0.6, 1.0)
def _():
    # (o nó da corda se aperta, volta por volta; o punho bate na mesa, tudo em cima dela pula)
    F = Fita(2.0)
    for k, (t, d) in enumerate(((0.0, 0.24), (0.27, 0.30))): F.poe(t, range_madeira(d, (60 + 30 * k, 120 + 50 * k, 150 + 60 * k), (420, 900, 1900)), 0.42); F.poe(t, nuvem(d, lambda tt, f: sino_f(f, 1500 + 700 * k, 0.8) * (0.3 + tt / d)), 0.32)
    c = 0.62; F.poe(c, pesa(soma(tampo(1.6, 1.0, 1.4), baque(66, 80, 0.6) * 0.9), 2.6), 1.4); F.poe(c, estalo(0.004, 400, 5000), 0.4)
    for k in range(9): F.poe(c + 0.02 + 0.22 * Sorte.r.random(), modos(u(1200, 3000), VASO, 0.2, 0.35, 0.8), 0.10 * u(0.3, 1))
    for n, g in (('D3', 0.5), ('A3', 0.4), ('D4', 0.3)): F.poe(c + 0.01, trilha.trompa(hz(n), 1.1, 0.55), g * 0.55)
    return F.y


@som('dobra-aceita', 'mesa', 1, FORTE, 0.02, 0.28, 0.4, 0.8)
def _():
    F = Fita(1.6); F.poe(0.01, pesa(tampo(1.4, 0.8, 1.2), 2.2), 1.1); F.poe(0.01, estalo(0.004, 400, 5000), 0.3)
    for i, n in enumerate(('D4', 'A4', 'D5')): F.poe(0.10 + 0.05 * i, trilha.trompa(hz(n), 0.9, 0.7), 0.30)
    for k in range(6): F.poe(0.04 + 0.2 * Sorte.r.random(), modos(u(1300, 3000), VASO, 0.2, 0.35, 0.8), 0.08)
    return F.y


@som('entrega', 'mesa', 1, MEDIO, 0.05, 0.28, 0.3, 0.8)
def _():
    F = Fita(1.5); F.poe(0, atrito(0.35, 'madeira', [(0, 0), (0.08, 1), (0.35, 0)]), 0.5); F.poe(0.3, tabua('madeira', 0.5, 1.2), 0.5); F.poe(0.3, tampo(0.6, 0.4), 0.6)
    for i, n in enumerate(('A3', 'E3', 'D3')): F.poe(0.36 + 0.13 * i, corda(n, 1.0, 0.3, 0.8), 0.4)
    return F.y


@som('destino', 'mesa', 1, FORTE - 1, 0.55, 0.35, 0.6, 2.2)
def _():
    # (a mesa escurece: o ar é puxado, um gongo fundo, e um véu que cai; por cima soam os dois povos)
    F = Fita(3.0); F.poe(0, sopro(0.56, [(0, 1600), (0.5, 240), (0.56, 200)], 0.8, [(0, 0), (0.48, 1), (0.56, 0)]), 0.55); F.poe(0.55, gongo(hz('D2'), 2.4, 0.2), 1.3); F.poe(0.55, pesa(pele(73, 0.9, 0.7, 0.4), 2), 0.9)
    F.poe(0.6, nuvem(2.0, lambda tt, f: sino_f(f, 3600 * np.exp(-tt * 0.7), 0.7) * np.exp(-tt * 1.7)), 0.12); return F.y


def _destino(p):
    F = Fita(2.0)
    if p == 'romano':
        for n, g in (('D4', 0.5), ('A4', 0.45), ('D5', 0.3)): F.poe(0, trilha.trompa(hz(n), 1.7, 0.8), g)
    if p == 'grego':
        for i, n in enumerate(('D4', 'A4', 'E5')): F.poe(0.03 * i, corda(n, 1.7, 0.7, 1.2), 0.45)
        F.poe(0.05, trilha.palheta(hz('A4'), 1.4), 0.45)
    if p == 'egipcio': F.poe(0, trilha.flauta(hz('D5'), 1.5, -1.0, 0.13, 0.008), 0.6); F.poe(0, trilha.sistro(0.6), 0.35); F.poe(0, corda('D3', 1.8, 0.35, 1.3, 0.3), 0.6)
    if p == 'nordico':
        for n, g in (('D3', 0.6), ('A3', 0.55), ('D4', 0.45)): F.poe(0, trilha.arco(hz(n), 1.6), g)
    if p == 'asteca': F.poe(0, trilha.concha(hz('A3'), 1.6), 0.7); F.poe(0.0, trilha.madeira(hz('D4'), 0.6), 0.6); F.poe(0.12, trilha.madeira(hz('A3'), 0.6), 0.5)
    if p == 'classico':
        for i, n in enumerate(('D3', 'A3', 'D4')): F.poe(0.02 * i, trilha.corda(hz(n), 1.8, 0.5, 1.2, 0.12, 0.4), 0.5)
        F.poe(0.04, trilha.flauta(hz('A4'), 1.4, -0.5, 0.09), 0.35); F.poe(0.04, trilha.flauta(hz('E5'), 1.4, -0.5, 0.09), 0.2)
    if p == 'formigas':
        for n, g in (('D5', 0.5), ('A5', 0.4), ('G#5', 0.16)): F.poe(0, arco_metal(hz(n), 1.8, 0.35, (1, 2.0, 3.01)), g)
        for k in range(24): F.poe(1.2 * Sorte.r.random(), estalo(0.0008, 2500, 8000), 0.12)
    return eco(F.y * env(len(F.y), 0.002, 0.5), 1.2, 0.35, 0.5, 0.2)


for _p in POVOS + ('formigas',): som('destino-' + _p, 'mesa', 1, MEDIO + 0.5, 0.01, 0.25)(lambda p=_p: _destino(p))


@som('conjunto', 'mesa', 1, FORTE - 1, 0.46, 0.34, 0.45, 1.6)
def _():
    # (as três da mesma história: um, dois, três… e fecham num acorde)
    F = Fita(2.7)
    for i, n in enumerate(('D4', 'A4', 'D5')): F.poe(0.02 + 0.22 * i, corda(n, 1.8, 0.65, 1.2), 0.55); F.poe(0.02 + 0.22 * i, sininho(hz(n) * 2, 1.4, 1.1, 0.5), 0.32); F.poe(0.02 + 0.22 * i, pele(98 + 30 * i, 0.4, 0.3, 0.4), 0.4)
    for n, g in (('D3', 0.5), ('A3', 0.4), ('D4', 0.4), ('E4', 0.18), ('A4', 0.3)): F.poe(0.68, trilha.coro(hz(n), 1.8, 'a', 5), g * 0.75)
    for k in range(14): F.poe(0.68 + 1.2 * Sorte.r.random(), sininho(hz(('D6', 'E6', 'A6')[k % 3]), 0.5, 0.35, 0.6), 0.07)
    return F.y


@som('destino-final', 'mesa', 1, FORTE, 1.5, 0.35, 0.7, 2.2)
def _():
    # (empatou tudo: um coração, um rufo longe, e a última tabuleta)
    F = Fita(2.9)
    for t, g in ((0.0, 0.7), (0.24, 0.5), (0.72, 0.85), (0.96, 0.6)): F.poe(t, pesa(pele(82, 0.35, 0.22, 0.25, 0.3, 0.12), 2.2), g); F.poe(t, tampo(0.5, 0.25, 0.8), g * 0.4)
    F.poe(0, sopro(1.5, [(0, 300), (1.5, 1700)], 0.8, [(0, 0), (1.44, 1), (1.5, 0)]), 0.35); F.poe(1.5, gongo(hz('D3'), 1.4, 0.05), 0.8); F.poe(1.5, pesa(tampo(1.3, 0.7), 2.2), 0.9); return F.y


@som('padrao', 'mesa', 2, MEDIO - 1, 0.03, 0.24)
def _():
    F = Fita(0.9); F.poe(0, sopro(0.4, [(0, 500), (0.12, 1600), (0.4, 700)], 0.7, [(0, 0), (0.06, 1), (0.4, 0)]), 0.6); F.poe(0.03, modos(hz('D5'), TIGELA, 0.6, 0.85, 0.5, 0.003, 0.7, 1.0), 0.5); F.poe(0.03, tampo(0.5, 0.3), 0.4); return F.y


def salva(y, arq):
    with wave.open(arq, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    aqui = os.path.dirname(os.path.abspath(__file__)); sys.modules['som'] = sys.modules['__main__']
    for f in sorted(os.listdir(aqui)):
        if f in ('som_poderes.py', 'som_telas.py', 'som_mais.py'): __import__(f[:-3])
    P = sys.argv[1]; so = sys.argv[2].split(',') if len(sys.argv) > 2 else None; os.makedirs(P, exist_ok=True); J = os.path.join(P, 'sons.json')
    feito = json.load(open(J)) if os.path.exists(J) else {}; vez = {}
    if not so: feito = {}
    for s in LISTA:
        i0 = vez.get(s['nome'], 0); vez[s['nome']] = i0 + s['vezes']
        if so and not any(s['nome'] == q or (q.endswith('*') and s['nome'].startswith(q[:-1])) for q in so): continue
        L = []
        for i in range(i0, i0 + s['vezes']):
            semeia(zlib.crc32(('%s/%d' % (s['nome'], i)).encode())); y = apara(np.nan_to_num(np.asarray(s['fn'](), float))); y = banda(y, 34, None); y[-600:] *= np.linspace(1, 0, min(600, len(y)))[-600:]
            y *= 0.89 / (np.abs(y).max() + 1e-9); f = forca_db(y)
            for _ in range(3):   # (o golpe que o pico não deixa subir: um teto macio o deixa)
                if f < s['forca'] + 0.5: y = limita(y * 10 ** (min(5, s['forca'] + 1 - f) / 20), 0.89, False, 0.05); f = forca_db(y)
            a = int(np.nonzero(np.abs(y) > 0.89 * 0.08)[0][0]); salva(y, os.path.join(P, '%s.%d.wav' % (s['nome'], i))); L.append(dict(d=round(len(y) / SR, 3), a=round(a / SR, 4), db=round(f, 2)))
        v = feito.get(s['nome'], dict(v=[])) if i0 else dict(v=[]); v['v'] += L; v.update({k: s[k] for k in ('banco', 'forca', 'c', 'r', 'p', 'pd', 'fixo')}); feito[s['nome']] = v
    json.dump(feito, open(J, 'w'), indent=0); print(len(feito), 'sons,', round(sum(x['d'] for v in feito.values() for x in v['v']), 1), 's')
    for n, v in feito.items():
        if not so or n in so: print('%-20s %d× %.2f s  força %.1f → alvo %.1f (g %.2f)' % (n, len(v['v']), v['v'][0]['d'], v['v'][0]['db'], v['forca'], 10 ** ((v['forca'] - v['v'][0]['db']) / 20)))
