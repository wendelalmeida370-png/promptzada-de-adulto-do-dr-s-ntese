# ============================================================
#  Os sons das telas (botões, páginas, a arca, o Álbum: o banco «telas») e os da gente
#  (a plateia da taverna, a festa de quem vence, o consolo de quem perde: o banco «gente»).
# ============================================================
from som import *  # noqa: F401,F403
from som import som, TOQUE, LEVE, MEDIO, FORTE, GRANDE, POVOS, range_madeira
from som_poderes import brilhos, multidao
from som_kit import *  # noqa: F401,F403
from som_kit import Sorte
import trilha

BR = [1, 2.0, 2.76, 5.4]


# ------------------------------------------------------------ o dedo
@som('botao', 'telas', 3, TOQUE - 1, 0.004, 0.08)
def _():
    F = Fita(0.22); F.poe(0, modos(u(610, 640), [1, 2.1, 3.4, 5.2], 0.06, 0.16, 0.6), 0.9); F.poe(0, estalo(0.0012, 1500, 7000), 0.25); F.poe(0.001, sininho(hz('D5'), 0.2, 0.12, 0.3), 0.25); return F.y


@som('botao-grande', 'telas', 1, MEDIO - 1, 0.01, 0.2)
def _():
    F = Fita(1.1); F.poe(0.005, tabua('madeira', 0.9, 1.1), 0.8); F.poe(0.005, tampo(0.9, 0.4), 0.9)
    for i, n in enumerate(('D4', 'A4', 'D5')): F.poe(0.02 + 0.045 * i, corda(n, 0.95, 0.6), 0.34)
    return F.y


@som('volta-tela', 'telas', 1, TOQUE + 2, 0.004, 0.08)
def _():
    F = Fita(0.3); F.poe(0, modos(470, [1, 2.1, 3.4], 0.06, 0.16, 0.45), 0.9); F.poe(0.05, modos(370, [1, 2.1, 3.4], 0.07, 0.16, 0.4), 0.6); return F.y


@som('aba', 'telas', 2, TOQUE + 1, 0.02, 0.08)
def _():
    F = Fita(0.26); F.poe(0, atrito(0.07, 'madeira', [(0, 0.2), (0.04, 1), (0.07, 0)], 100), 0.4); F.poe(0.03, modos(760, [1, 2.3, 3.7], 0.05, 0.14, 0.6), 0.8); return F.y


@som('liga', 'telas', 1, TOQUE + 2, 0.004, 0.08)
def _():
    F = Fita(0.4); F.poe(0, modos(900, [1, 2.3, 3.7], 0.05, 0.14, 0.7), 0.8); F.poe(0.03, sininho(hz('A5'), 0.36, 0.25, 0.4), 0.4); return F.y


@som('desliga', 'telas', 1, TOQUE + 2, 0.004, 0.08)
def _():
    F = Fita(0.3); F.poe(0, modos(700, [1, 2.3, 3.7], 0.05, 0.14, 0.6), 0.8); F.poe(0.03, modos(hz('D4'), [1, 2.0], 0.12, 0.25, 0.3), 0.5); return F.y


@som('pagina', 'telas', 3, LEVE - 2, 0.05, 0.1)
def _():
    # (uma folha grossa de pergaminho: levanta, dobra, assenta)
    d = u(0.40, 0.48); n = int(d * SR); g = np.interp(np.arange(n), np.linspace(0, n, 34), Sorte.r.uniform(0.15, 1, 34)); F = Fita(d + 0.1)
    F.poe(0, nuvem(d, lambda tt, f: sino_f(f, 1500 + 2600 * tt, 0.9) + 0.35 * sino_f(f, 5200, 0.6)) * g * linha(T(d), [(0, 0), (0.05, 0.9), (0.18, 0.45), (0.3, 1), (d, 0)]), 1.0); F.poe(d * 0.82, tampo(0.3, 0.12, 0.4), 0.35)
    for k in range(5): F.poe(u(0.04, 0.3), estalo(0.001, 2000, 8000), 0.15)
    return F.y


@som('painel', 'telas', 1, LEVE - 1, 0.10, 0.12)
def _():
    F = Fita(0.6); F.poe(0, sopro(0.3, [(0, 500), (0.3, 1500)], 0.7, [(0, 0), (0.12, 1), (0.3, 0)]), 0.5); F.poe(0.10, tabua('madeira', 0.4, 1.3, 0.6), 0.6); F.poe(0.12, corda('A4', 0.45, 0.4), 0.22); return F.y


@som('painel-fecha', 'telas', 1, LEVE - 2, 0.02, 0.12)
def _():
    F = Fita(0.4); F.poe(0, sopro(0.26, [(0, 1400), (0.26, 450)], 0.7, [(0, 0), (0.05, 1), (0.26, 0)]), 0.5); F.poe(0.16, tabua('madeira', 0.3, 1.3, 0.5), 0.5); return F.y


@som('poe-baralho', 'telas', 2, LEVE, 0.02, 0.1)
def _():
    F = Fita(0.4); F.poe(0, tabua('madeira', 0.7, 0.95, 0.6), 0.9); F.poe(0.02, tampo(0.4, 0.2, 0.5), 0.5); F.poe(0.02, corda('D5', 0.3, 0.4, 0.5), 0.2); return F.y


@som('tira-baralho', 'telas', 1, LEVE - 1, 0.02, 0.1)
def _():
    F = Fita(0.35); F.poe(0, atrito(0.12, 'madeira', [(0, 0), (0.05, 1), (0.12, 0)], 90), 0.5); F.poe(0.10, tabua('madeira', 0.4, 0.9, 0.5), 0.6); return F.y


# ------------------------------------------------------------ a coleção
@som('novo', 'telas', 1, MEDIO, 0.05, 0.3, 0.3, 0.9)
def _():
    # (uma coisa nova no Álbum: três degraus de luz)
    F = Fita(1.7); F.poe(0, sopro(0.2, [(0, 900), (0.2, 3000)], 0.6, [(0, 0), (0.12, 1), (0.2, 0)]), 0.25)
    for i, n in enumerate(('A5', 'D6', 'E6', 'A6')): F.poe(0.05 + 0.085 * i, sininho(hz(n), 1.3 - 0.1 * i, 1.0, 0.5, BR), 0.42 - 0.05 * i)
    brilhos(F, 0.4, 0.9, 7, g=0.06); return F.y


@som('po', 'telas', 2, LEVE + 1, 0.05, 0.24)
def _():
    F = Fita(1.0); F.poe(0, nuvem(0.9, lambda tt, f: sino_f(f, 6000, 0.6) * np.exp(-tt * 5)), 0.3)
    for k in range(30): F.poe(0.03 + 0.7 * Sorte.r.beta(1.2, 2.6), modos(u(3000, 6400), [1, 1.5], 0.06, 0.12, 0.9), 0.35 * u(0.2, 1))
    return F.y


@som('doura', 'telas', 1, FORTE - 2, 0.86, 0.3, 0.4, 1.4)
def _():
    # (a folha de ouro: três marteladinhas, o sopro, e ela acende)
    F = Fita(2.7)
    for t in (0.0, 0.22, 0.44): F.poe(t, modos(1750, [1, 1.6, 2.7, 4.1], 0.2, 0.4, 0.9), 0.5); F.poe(t, tampo(0.5, 0.2, 0.5), 0.5)
    F.poe(0.52, sopro(0.36, [(0, 900), (0.36, 4200)], 0.5, [(0, 0), (0.32, 1), (0.36, 0)]), 0.4)
    for i, n in enumerate(('D5', 'A5', 'D6', 'E6', 'A6')): F.poe(0.86 + 0.04 * i, sininho(hz(n), 1.7, 1.4, 0.6, BR), 0.38)
    brilhos(F, 0.9, 1.4, 16, g=0.09); return F.y


@som('parada', 'telas', 1, MEDIO, 0.25, 0.26)
def _():
    # (uma parada nova no mapa: o selo bate na cera)
    F = Fita(1.4); F.poe(0, sopro(0.25, [(0, 500), (0.25, 1400)], 0.6, [(0, 0), (0.2, 1), (0.25, 0)]), 0.35); F.poe(0.25, pesa(tampo(1.0, 0.5, 1.2), 2), 0.9); F.poe(0.25, tabua('madeira', 0.7, 1.2), 0.4)
    for i, n in enumerate(('A4', 'D5')): F.poe(0.30 + 0.11 * i, corda(n, 1.0, 0.55), 0.4)
    return F.y


@som('caminho', 'telas', 1, LEVE, 0.0, 0.12)
def _():
    # (a pena risca o caminho no mapa)
    d = 0.9; n = int(d * SR); g = np.clip(np.sin(np.linspace(0, 9 * np.pi, n)), 0, 1) ** 0.6 * np.interp(np.arange(n), np.linspace(0, n, 60), Sorte.r.uniform(0.4, 1, 60)); return nuvem(d, lambda tt, f: sino_f(f, 3000, 0.55) + 0.4 * sino_f(f, 900, 0.5)) * g * env(n, 0.03, 0.08)


@som('conquista', 'telas', 1, FORTE - 1, 0.36, 0.3, 0.45, 1.6)
def _():
    F = Fita(2.4)
    for i, (n, t, d) in enumerate((('D4', 0, 0.16), ('F#4', 0.18, 0.0), ('A4', 0.18, 0.16), ('D5', 0.36, 1.3))):
        if d: F.poe(t, trompa(hz(n), d, 0.9), 0.6)
    F.poe(0.36, trompa(hz('A4'), 1.3, 0.6), 0.35); F.poe(0.36, pesa(tampo(1.1, 0.6), 2), 0.7); brilhos(F, 0.4, 1.3, 14, g=0.12)
    for i, n in enumerate(('D5', 'A5', 'D6')): F.poe(0.36 + 0.03 * i, sininho(hz(n), 1.5, 1.2, 0.5, BR), 0.25)
    return F.y


# ------------------------------------------------------------ a arca
@som('arca-treme', 'telas', 2, MEDIO - 0.5, 0.1, 0.2)
def _():
    F = Fita(0.95); t = 0.0
    while t < 0.62: g = np.sin(np.pi * min(1, t / 0.62)) ** 0.6 + 0.15; F.poe(t, modos(u(150, 210), [1, 1.6, 2.3, 3.4, 4.7], 0.12, 0.3, 0.4), 0.55 * g); F.poe(t, tampo(0.5, 0.2, 0.9), 0.4 * g); F.poe(t, modos(u(1300, 1800), [1, 1.6, 2.7], 0.05, 0.12, 0.9), 0.14 * g); t += u(0.05, 0.085)
    F.poe(0.1, arco_metal(hz('D5'), 0.75, 0.6), 0.10); return F.y


@som('arca-abre', 'telas', 1, FORTE - 1, 0.34, 0.26, 0.4, 1.2)
def _():
    # (o trinco, a tampa que range, o bafo de dentro)
    F = Fita(2.0)
    for t, f in ((0.0, 1500), (0.11, 1180)): F.poe(t, modos(f, [1, 1.6, 2.7, 4.4], 0.12, 0.3, 0.92), 0.6); F.poe(t, tampo(0.5, 0.2), 0.4)
    F.poe(0.28, range_madeira(0.62, (24, 58, 34), (280, 640, 1350)), 0.75); F.poe(0.34, sopro(1.1, [(0, 260), (0.4, 1200), (1.1, 700)], 0.9, [(0, 0), (0.35, 1), (1.1, 0)]), 0.6); F.poe(0.95, modos(140, [1, 1.6, 2.4, 3.5], 0.25, 0.5, 0.4), 0.7); F.poe(0.95, tampo(0.8, 0.4), 0.5); return F.y


@som('arca-luz', 'telas', 1, FORTE - 1.5, 1.55, 0.36, 0.45, 1.6)
def _():
    # (a luz sobe de dentro: vozes e vidro que crescem até a primeira tabuleta)
    F = Fita(2.7)
    for i, n in enumerate(('D4', 'A4', 'D5', 'E5', 'A5')): d = 2.4 - 0.22 * i; F.poe(0.22 * i, trilha.coro(hz(n), d, 'a' if i < 3 else 'u', 4) * linha(T(d), [(0, 0.1), (d * 0.62, 1), (d, 0)]), 0.42); F.poe(0.22 * i, arco_metal(hz(n) * 2, d, 0.62, (1, 2.0)), 0.12)
    F.poe(0, sopro(1.6, [(0, 400), (1.6, 4600)], 0.6, [(0, 0), (1.5, 1), (1.6, 0)]), 0.28); brilhos(F, 0.6, 1.4, 20, g=0.08); return F.y


@som('arca-carta', 'telas', 2, MEDIO, 0.30, 0.26)
def _():
    F = Fita(1.1); F.poe(0, sopro(0.32, [(0, 500), (0.32, 2200)], 0.55, [(0, 0), (0.24, 1), (0.32, 0)]), 0.6); F.poe(0.30, tabua('madeira', 0.8, 1.0), 0.8); F.poe(0.30, tampo(0.8, 0.4), 0.7); F.poe(0.31, sininho(hz('D5'), 0.75, 0.55, 0.45), 0.35); return F.y


def _virada(F, c):
    F.poe(c - 0.2, sopro(0.22, [(0, 420), (0.12, 1900), (0.22, 700)], 0.55, [(0, 0), (0.12, 1), (0.22, 0)]), 0.45); F.poe(c, tabua('madeira', 1.0, 1.0), 0.8); F.poe(c, tampo(0.9, 0.4), 0.8)


@som('raridade-comum', 'telas', 1, MEDIO, 0.2, 0.24)
def _():
    F = Fita(1.2); _virada(F, 0.2)
    for i, n in enumerate(('D5', 'A5')): F.poe(0.21 + 0.06 * i, sininho(hz(n), 0.8, 0.6, 0.45, BR), 0.38)
    return F.y


@som('raridade-incomum', 'telas', 1, MEDIO + 1, 0.2, 0.26)
def _():
    F = Fita(1.6); _virada(F, 0.2)
    for i, n in enumerate(('D5', 'A5', 'D6')): F.poe(0.21 + 0.07 * i, sininho(hz(n), 1.1, 0.85, 0.5, BR), 0.40)
    F.poe(0.21, corda('D4', 1.0, 0.6), 0.35); return F.y


@som('raridade-rara', 'telas', 1, FORTE - 1.5, 0.2, 0.3, 0.35, 1.2)
def _():
    F = Fita(2.3); _virada(F, 0.2); F.poe(0.2, pesa(tampo(1.1, 0.6), 2), 0.7)
    for i, n in enumerate(('D4', 'A4', 'D5', 'E5', 'A5', 'D6')): F.poe(0.21 + 0.055 * i, corda(n, 1.7, 0.65, 1.1), 0.36); F.poe(0.21 + 0.055 * i, sininho(hz(n) * 2, 1.4, 1.1, 0.5, BR), 0.16)
    brilhos(F, 0.4, 1.3, 14, g=0.10); return F.y


@som('raridade-lendaria', 'telas', 1, GRANDE, 0.5, 0.34, 0.6, 2.4)
def _():
    # (a luz prende a respiração; o ouro rompe: trompas, vozes, um gongo, moedas)
    F = Fita(4.0); F.poe(0, sopro(0.5, [(0, 300), (0.5, 4200)], 0.6, [(0, 0), (0.46, 1), (0.5, 0)]), 0.6); c = 0.5; F.poe(c, pesa(soma(tampo(1.5, 0.9, 1.3), baque(58, 90)), 2.4), 1.0); F.poe(c, tabua('madeira', 1.0), 0.5); F.poe(c, gongo(hz('D3'), 2.8, 0.12), 0.7)
    for n, g in (('D3', 0.4), ('A3', 0.42), ('D4', 0.46), ('F#4', 0.36), ('A4', 0.40), ('D5', 0.32)): F.poe(c + 0.01, trompa(hz(n), 1.9, 0.85), g); F.poe(c + 0.05, trilha.coro(hz(n), 2.6, 'a', 5), g * 0.8)
    for i, n in enumerate(('D5', 'F#5', 'A5', 'D6', 'F#6', 'A6')): F.poe(c + 0.10 + 0.07 * i, sininho(hz(n), 1.9, 1.5, 0.6, BR), 0.30)
    for k in range(22): F.poe(c + 0.2 + 1.8 * Sorte.r.beta(1.3, 2.4), moeda(u(2000, 3600), 0.3), 0.12 * u(0.3, 1))
    brilhos(F, c + 0.5, 2.2, 22, ('D6', 'F#6', 'A6', 'D7'), 0.09); return F.y


@som('raridade-unica', 'telas', 1, GRANDE + 0.5, 1.30, 0.38, 0.75, 4.0)
def _():
    # (tudo se cala; um coração; o ar inteiro é puxado para dentro dela… e o sol nasce: sobe um tom, com todos)
    F = Fita(6.0)
    for t, g in ((0.0, 0.8), (0.22, 0.55), (0.62, 0.95), (0.84, 0.65)): F.poe(t, pesa(pele(80, 0.35, 0.22, 0.25, 0.3, 0.1), 2.2), g); F.poe(t, tampo(0.5, 0.25, 0.8), 0.35 * g)
    F.poe(0.1, sopro(1.2, [(0, 200), (1.2, 5200)], 0.6, [(0, 0), (1.12, 1), (1.18, 0), (1.2, 0)]), 0.6); c = 1.30; F.poe(c, pesa(soma(tampo(1.6, 1.0, 1.4), baque(50, 100, 0.8)), 2.6), 1.2); F.poe(c, gongo(hz('D2'), 4.2, 0.2), 1.0); F.poe(c, estalo(0.01, 1500, 11000), 0.4)
    A = (('G2', 0.4), ('D3', 0.42), ('G3', 0.4), ('B3', 0.36), ('D4', 0.42), ('G4', 0.34)); B = (('D3', 0.42), ('A3', 0.42), ('D4', 0.46), ('F#4', 0.42), ('A4', 0.44), ('D5', 0.40))
    for i, (ac, t, d) in enumerate(((A, c, 1.05), (B, c + 1.0, 2.7))):
        for n, g in ac: F.poe(t, trompa(hz(n), d * 0.95, 0.7 + 0.3 * i), g * 0.85); F.poe(t, trilha.coro(hz(n), d + 0.3, 'oa'[i], 6), g * 0.95)
    F.poe(c + 1.0, pesa(tampo(1.4, 0.9, 1.3), 2.2), 0.9); F.poe(c + 1.0, gongo(hz('D3'), 3.2, 0.1), 0.6)
    for i, n in enumerate(('D5', 'F#5', 'A5', 'D6', 'F#6', 'A6', 'D7')): F.poe(c + 1.0 + 0.075 * i, sininho(hz(n), 2.6, 2.1, 0.6, BR), 0.32); F.poe(c + 1.0 + 0.05 * i, corda(hz(n) / 2, 2.4, 0.65, 1.2), 0.22)
    for k in range(30): F.poe(c + 0.1 + 2.8 * Sorte.r.beta(1.3, 2.2), moeda(u(2000, 3800), 0.3), 0.10 * u(0.3, 1))
    brilhos(F, c + 1.2, 3.0, 34, ('D6', 'F#6', 'A6', 'D7', 'E7'), 0.09); F.y[int(5.2 * SR):] *= np.linspace(1, 0, len(F.y) - int(5.2 * SR)) ** 1.4; return F.y


# ------------------------------------------------------------ a gente da taverna
@som('plateia-oh', 'gente', 2, MEDIO, 0.12, 0.3)
def _():
    # (o susto: o ar que todos puxam e o «oh» que cresce)
    F = Fita(1.7)
    for k in range(6): m, f = pessoa(); F.poe(u(0, 0.07), voz(0.22, f, 'a', 3.0, m, [(0, 0), (0.17, 1), (0.22, 0)], 0.01, 0.0), 0.10)
    for k in range(11):
        m, f = pessoa(); d = u(0.7, 1.15); F.poe(0.16 + Sorte.r.exponential(0.06), voz(d, [(0, f * 1.02), (0.14, f * u(1.25, 1.5)), (d, f * u(0.95, 1.05))], 'ou', 0.22, m, [(0, 0), (0.10, 1), (d * 0.5, 0.6), (d, 0)], 0.015, 0.5), u(0.16, 0.30))
    return F.y


@som('plateia-ri', 'gente', 2, MEDIO - 0.5, 0.10, 0.3)
def _():
    # (o riso: cada um com o seu compasso, a voz desce de «ha» em «ha»; duas pessoas começam, a mesa pega)
    F = Fita(2.3)
    for k in range(13):
        m, f = pessoa(); f *= u(1.25, 1.6); q = u(0.115, 0.225); t = u(0, 0.12) if k < 2 else 0.15 + Sorte.r.exponential(0.34); n = int(u(4, 9)); g = u(0.14, 0.28); v = 'a' if Sorte.r.random() < 0.65 else 'e'
        for i in range(n):
            a = g * (1 - i / (n + 1)) ** 0.7; F.poe(t, voz(0.07, f, v, 2.2, m, [(0, 0), (0.035, 1), (0.07, 0)], 0.02, 0.0), a * 0.35); F.poe(t + 0.03, voz(q * 0.62, [(0, f * 1.10), (q * 0.62, f * 0.90)], v, 0.3, m, [(0, 0), (0.02, 1), (q * 0.62, 0)], 0.02, 0.8), a); f *= 0.965; t += q * u(0.86, 1.14)
    return F.y


def palmas(d, n, amp):
    F = Fita(d)
    for k in range(n):
        f = u(750, 2000); q = 1 / u(3.4, 5.6); t = Sorte.r.exponential(0.16); g = u(0.35, 1) ** 1.4
        while t < d - 0.1: F.poe(t, palma(f * u(0.95, 1.05)), g * linha(t, amp) * u(0.7, 1)); t += q * u(0.9, 1.1)
    return F.y


@som('plateia-palmas', 'gente', 2, MEDIO, 0.05, 0.34)
def _(): return palmas(2.6, 30, [(0, 0.6), (0.35, 1), (1.3, 0.8), (2.5, 0.04)])


@som('plateia-viva', 'gente', 2, FORTE - 1.5, 0.08, 0.34)
def _():
    F = Fita(3.0); F.poe(0, multidao(2.3, 15, 'e', 1.35), 0.8); F.poe(0.10, multidao(2.0, 8, 'a', 1.2), 0.5); F.poe(0.25, palmas(2.7, 26, [(0, 0.4), (0.5, 1), (1.5, 0.7), (2.6, 0.04)]), 0.42)
    d = 0.5; t = T(d); F.poe(0.7, np.sin(2 * np.pi * np.cumsum(linha(t, [(0, u(1450, 1700)), (0.18, u(2100, 2450)), (0.5, u(1600, 1950))])) / SR) * env(len(t), 0.04, 0.12), 0.10)
    for k in range(4): F.poe(0.4 + 0.35 * k + u(0, 0.1), modos(u(900, 1500), VASO, 0.18, 0.3, 0.7), 0.14)   # (canecas que se batem)
    return F.y


@som('plateia-ai', 'gente', 1, MEDIO - 1.5, 0.10, 0.3)
def _():
    # (a pena de quem viu: «ah…» que desce, amigo)
    F = Fita(1.5)
    for k in range(9): m, f = pessoa(); d = u(0.7, 1.05); F.poe(0.02 + Sorte.r.exponential(0.07), voz(d, [(0, f * 1.30), (0.2, f * 1.25), (d, f * 0.82)], 'ao', 0.22, m, [(0, 0), (0.12, 1), (d, 0)], 0.012, 0.35), u(0.16, 0.28))
    return F.y


@som('plateia-murmurio', 'gente', 1, LEVE, 0.2, 0.3)
def _(): return conversa(2.6, 9) * linha(T(2.6), [(0, 0), (0.5, 1), (1.6, 0.8), (2.6, 0)])


def conversa(d, n, vogais=('a', 'o', 'e', 'u', 'i', 'ao', 'ea', 'oi', 'ua')):
    """a sala que conversa: sílabas sem palavra, cada um na sua fala, com pausas."""
    F = Fita(d + 0.4)
    for k in range(n):
        m, f = pessoa(); t = u(-0.3, 0.6); g = u(0.10, 0.24)
        while t < d:
            for i in range(int(u(3, 9))):
                q = u(0.10, 0.20); a = f * u(0.88, 1.18); F.poe(t, voz(q * 1.15, [(0, a), (q * 1.15, a * u(0.9, 1.08))], vogais[Sorte.r.integers(0, len(vogais))], 0.18, m, [(0, 0), (0.025, 1), (q * 0.8, 0.7), (q * 1.15, 0)], 0.015, 0.35), g * u(0.6, 1))
                if Sorte.r.random() < 0.35: F.poe(t, estalo(0.006, 1500, 6000), g * 0.10)
                t += q
            t += u(0.25, 1.1)
    return banda(F.y, 160, 3000, 1)[: int(d * SR)]


def _fala(fb, m, dita, forca=0.6):
    F = Fita(0.9); t = 0.01
    for v, q, a in dita: F.poe(t, voz(q * 1.12, [(0, fb * a), (q * 1.12, fb * a * 0.94)], v, 0.16, m, [(0, 0), (0.03, 1), (q * 0.8, 0.75), (q * 1.12, 0)], 0.012, forca), 0.8); t += q
    return banda(F.y, 120, 5200, 1)


@som('fala-homem', 'gente', 3, LEVE, 0.02, 0.2)
def _(): v = [('m', 0.10, 1.0), ('ao', 0.15, 1.12), ('e', 0.11, 1.0), ('oa', 0.20, 0.86)]; k = int(u(2, 4.99)); return _fala(u(108, 128), False, [v[(i + int(u(0, 4))) % 4] for i in range(k)])


@som('fala-mulher', 'gente', 3, LEVE, 0.02, 0.2)
def _(): v = [('m', 0.09, 1.0), ('ea', 0.14, 1.15), ('i', 0.09, 1.08), ('ao', 0.19, 0.88)]; k = int(u(2, 4.99)); return _fala(u(196, 224), True, [v[(i + int(u(0, 4))) % 4] for i in range(k)])


# ------------------------------------------------------------ vencer e perder
from musica_kit import fanfarra, consolo  # noqa: E402

for _p in POVOS + ('formigas',): som('vitoria-' + _p, 'gente', 1, GRANDE + 0.5, 0.0, 0.2, 0.9, 4.2, 1)(lambda p=_p: fanfarra(p))


@som('derrota', 'gente', 1, MEDIO + 1, 0.0, 0.24, 0.85, 3.4, 1)
def _(): return consolo()
