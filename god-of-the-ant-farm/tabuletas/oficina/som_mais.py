# ============================================================
#  Os sons que a mesa e as telas pediram depois: os gestos miúdos da mão, a última rodada, a revelação, a glória que voa,
#  a arca que cai; e os poderes que a regra ganhou (a Queda, a Balança, o Avesso, a Noite, a Mão do outro lado do vidro…).
# ============================================================
from som import som, GRANDE, FORTE, MEDIO, LEVE, TOQUE, range_madeira
from som_kit import *  # noqa: F401,F403
from som_kit import Sorte
from som_poderes import p, brilhos, escudos
import trilha


# ------------------------------ a mesa
@som('passa', 'mesa', 3, TOQUE - 1, 0.01, 0.06)
def _():   # (o dedo corre pelas beiradas das tabuletas)
    F = Fita(0.13); F.poe(0.004, tabua('madeira', 0.22, u(0.35, 0.5), 0.35), 0.8); F.poe(0, atrito(0.07, 'madeira', [(0, 0), (0.02, 1), (0.07, 0)], 130), 0.10); return F.y


@som('comeca', 'mesa', 1, FORTE - 1.5, 0.30, 0.34, 0.3, 1.2)
def _():   # (sentam-se dois à mesa: três toques de nó de dedo na madeira, e a corda aberta que chama)
    F = Fita(2.9)
    for t, g in ((0.01, 0.6), (0.16, 0.7), (0.30, 1.0)): F.poe(t, tampo(g, 0.4), g); F.poe(t, tabua('madeira', g, 1.3), 0.7 * g)
    for i, n in enumerate(('D3', 'A3', 'D4', 'E4', 'A4')): F.poe(0.44 + 0.075 * i, corda(n, 2.2, 0.5, 1.3), 0.5)
    F.poe(0.44, pesa(pele(82, 0.8, 0.6, 0.35), 2), 0.6); F.poe(0.74, modos(hz('D5'), TIGELA, 1.8, 2.2, 0.3, 0.002, 0.7, 1.1), 0.25); return F.y


@som('ultima', 'mesa', 1, FORTE, 0.45, 0.36, 0.55, 2.0)
def _():   # (a última rodada: dois passos no escuro, a trompa funda que se abre em quinta, um arrepio de bronze)
    F = Fita(3.2)
    for t, g in ((0.02, 0.75), (0.45, 1.0)): F.poe(t, pesa(soma(pele(66, 1.0, 0.8, 0.4), tampo(1.2, 0.7, 1.3)), 2.4), g)
    F.poe(0.45, trilha.trompa(hz('D3'), 2.0, 0.8), 0.8); F.poe(0.62, trilha.trompa(hz('A3'), 1.85, 0.8), 0.6); F.poe(1.05, trilha.trompa(hz('Eb4'), 0.5, 0.6), 0.24); F.poe(1.5, trilha.trompa(hz('D4'), 1.0, 0.7), 0.36)
    F.poe(0.45, nuvem(2.4, lambda tt, f: sino_f(f, 5200, 0.5) * np.exp(-tt * 1.5) * np.minimum(1, tt * 3)), 0.12); return F.y


@som('sua-vez', 'mesa', 1, LEVE, 0.02, 0.24)
def _():   # (um convite: duas cordas, a de cima fica no ar)
    F = Fita(1.1); F.poe(0.01, corda('A4', 0.8, 0.42, 0.9), 0.7); F.poe(0.13, corda('D5', 0.9, 0.42, 1.0), 0.75); return F.y


@som('voa', 'mesa', 2, LEVE + 1, 0.42, 0.26)
def _():   # (a oferenda voa para quem a ganhou: o ar que passa e um fio de ouro atrás)
    F = Fita(0.95); F.poe(0, sopro(0.6, [(0, 500), (0.30, 1900), (0.6, 900)], 0.5, [(0, 0), (0.32, 1), (0.6, 0)]), 0.8); brilhos(F, 0.10, 0.42, 9, ('D6', 'E6', 'A6', 'B6'), 0.16); return F.y


@som('recua', 'mesa', 2, MEDIO - 1, 0.30, 0.2)
def _():   # (as duas tomam distância: o arrasto da pedra e o fôlego preso)
    F = Fita(0.40); F.poe(0, atrito(0.34, 'pedra', [(0, 0), (0.10, 0.7), (0.30, 1), (0.34, 0)], 60), 0.55); F.poe(0, sopro(0.36, [(0, 380), (0.36, 1500)], 0.6, [(0, 0), (0.33, 1), (0.36, 0)]), 0.7); F.poe(0, range_madeira(0.34, (34, 58), (520, 1050, 2100)), 0.22); return F.y


@som('vira-bate', 'mesa', 1, GRANDE - 1, 0.012, 0.28, 0.45, 0.8)
def _():   # (as duas de cara para cima, no mesmo instante: a mesa inteira ouve)
    F = Fita(1.5); F.poe(0.008, pesa(soma(tampo(1.4, 0.7, 1.2), baque(66, 90, 0.5) * 0.8), 2.4), 1.0); F.poe(0.008, tabua('madeira', 1.1, 1.3, 1.2), 1.0); F.poe(0.016, tabua('pedra', 1.0, 1.2, 1.1), 0.8); F.poe(0.008, estalo(0.004, 600, 7000), 0.6)
    for i, n in enumerate(('D4', 'A4', 'D5')): F.poe(0.02 + 0.012 * i, corda(n, 1.3, 0.62, 0.9), 0.24)
    F.poe(0.05, sopro(0.5, [(0, 2600), (0.5, 600)], 0.8, [(0, 1), (0.5, 0)]), 0.16); return F.y


@som('valor', 'mesa', 1, MEDIO, 0.006, 0.28, fixo=1)
def _():   # (a oferenda passa a valer mais: a tigela cheia, tocada na borda, em ré — a nota sobe com o valor)
    F = Fita(1.2); F.poe(0.004, modos(hz('D4'), TIGELA, 1.1, 1.5, 0.45, 0.002, 0.7, 0.9), 0.7); F.poe(0.004, sininho(hz('D5'), 0.9, 0.7, 0.5), 0.35); F.poe(0.004, tampo(0.6, 0.3), 0.35); return F.y


@som('gloria-menos', 'mesa', 1, LEVE, 0.01, 0.2, fixo=1)
def _():   # (uma glória que se vai: a moeda de madeira cai no fundo do saco)
    F = Fita(0.42); F.poe(0.006, modos(330, [1, 2.7, 4.4], 0.12, 0.3, 0.3, 0.01, 0.8, 0.7), 0.7); F.poe(0.10, modos(247, [1, 2.7, 4.4], 0.13, 0.3, 0.25, 0.01, 0.8, 0.7), 0.6); F.poe(0, atrito(0.12, 'madeira', [(0, 0), (0.05, 1), (0.12, 0)], 60), 0.08); return F.y


@som('desce-oferenda', 'mesa', 1, LEVE + 1, 0.55, 0.3)
def _():   # (a oferenda desce para o altar girando: a luz primeiro, depois o peso no ar)
    F = Fita(0.72); F.poe(0, sopro(0.56, [(0, 2600), (0.56, 520)], 0.6, [(0, 0), (0.42, 1), (0.56, 0)]), 0.8)
    for i, n in enumerate(('A6', 'E6', 'D6', 'A5')): F.poe(0.05 + 0.12 * i, sininho(hz(n), 0.6, 0.42, 0.4), 0.16)
    return F.y


@som('milagre-arma', 'mesa', 1, MEDIO, 0.05, 0.34)
def _():   # (o milagre fica pronto na mão: um brilho que acorda e segura a respiração)
    F = Fita(1.7); F.poe(0, arco_metal(hz('A4'), 1.6, 0.35, (1, 2.0, 3.01)), 0.42); F.poe(0, arco_metal(hz('D5'), 1.6, 0.45, (1, 2.0, 3.01)), 0.34); brilhos(F, 0.05, 1.0, 12, ('D6', 'A6', 'E6'), 0.12); F.poe(0.02, corda('D4', 1.4, 0.4, 1.0), 0.5); return F.y


@som('perto', 'telas', 1, LEVE + 1, 0.08, 0.24)
def _():   # (a tabuleta vem para a luz: a madeira, o ar, uma nota que mostra)
    F = Fita(1.0); F.poe(0, sopro(0.26, [(0, 500), (0.26, 1500)], 0.6, [(0, 0), (0.14, 1), (0.26, 0)]), 0.5); F.poe(0.08, tabua('madeira', 0.45, 0.9), 0.5); F.poe(0.10, corda('A4', 0.9, 0.4, 0.9), 0.4); F.poe(0.17, corda('E5', 0.8, 0.4, 0.8), 0.32); return F.y


@som('arca-cai', 'telas', 1, FORTE, 0.02, 0.26, 0.4, 0.7)
def _():   # (a arca pousa: o peso, os ferros que balançam, a poeira)
    F = Fita(1.4); F.poe(0.012, pesa(soma(tampo(1.5, 0.8, 1.4), baque(56, 80, 0.6)), 2.5), 1.0); F.poe(0.012, tabua('madeira', 1.2, 1.6, 1.3), 0.9); F.poe(0.20, tampo(0.7, 0.4), 0.5); F.poe(0.20, tabua('madeira', 0.6, 1.4), 0.4)
    for k in range(9): F.poe(0.02 + 0.06 * k * u(0.7, 1.3), modos(u(1500, 2700), [1, 1.6, 2.7], 0.10, 0.2, 0.8), 0.16 * np.exp(-k * 0.28))
    F.poe(0.05, sopro(0.9, [(0, 700), (0.9, 350)], 0.9, [(0, 0), (0.08, 1), (0.9, 0)]), 0.16); return F.y


@som('arca-sobem', 'telas', 1, MEDIO + 1, 0.55, 0.34)
def _():   # (as três saem da luz e pousam em fila)
    F = Fita(2.0); F.poe(0, sopro(0.7, [(0, 500), (0.5, 2300), (0.7, 1500)], 0.5, [(0, 0), (0.45, 1), (0.7, 0)]), 0.55)
    for i, n in enumerate(('D5', 'E5', 'A5')): F.poe(0.10 + 0.14 * i, corda(n, 1.4, 0.55, 1.0), 0.42); F.poe(0.10 + 0.14 * i, sininho(hz(n) * 2, 1.0, 0.8, 0.4), 0.12); F.poe(0.55 + 0.12 * i, tabua('madeira', 0.5, 1.0), 0.45)
    return F.y


@som('arca-fim', 'telas', 1, MEDIO, 0.05, 0.3)
def _():
    F = Fita(1.7)
    for i, n in enumerate(('A4', 'D5', 'F#5', 'A5')): F.poe(0.02 + 0.07 * i, corda(n, 1.4, 0.5, 1.0), 0.45)
    F.poe(0.30, sininho(hz('D6'), 1.2, 1.0, 0.4), 0.22); return F.y


# ------------------------------ os poderes que a regra ganhou
@p('forca', 0.30, MEDIO + 1.5)
def _():   # (o punho fecha: a corda grossa estica, e o peito de couro leva a pancada boa)
    F = Fita(1.4); F.poe(0, range_madeira(0.29, (26, 52), (430, 900, 1900)), 0.4); F.poe(0.30, pesa(soma(pele(98, 0.6, 0.42, 0.5), tampo(1.0, 0.5)), 2.2), 1.0)
    for n, g in (('D4', 0.8), ('A4', 0.6), ('D5', 0.45)): F.poe(0.30, corda(n, 1.0, 0.68, 0.8), 0.5 * g)
    return F.y


@p('queda', 0.55, GRANDE - 1.5, r=0.4, p=0.5, pd=1.2)
def _():   # (a mesa se abre: a pedra que cede, o grito do ar que cai e fica cada vez mais longe, e lá embaixo, o fundo)
    F = Fita(2.7); F.poe(0, atrito(0.55, 'pedra', [(0, 0), (0.25, 0.5), (0.52, 1), (0.55, 0)], 34), 0.55); F.poe(0.10, cacos('pedra', 8, 0.4), 0.22); F.poe(0.55, pesa(soma(tampo(1.4, 0.7, 1.4), baque(58, 90, 0.7)), 2.5), 0.9); F.poe(0.55, estalo(0.006, 400, 6000), 0.5)
    d = 1.25; t = T(d); f = linha(t, [(0, 820), (0.2, 640), (d, 96)]); y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR); F.poe(0.57, y * np.exp(-t * 2.3) * env(len(t), 0.02, 0.2), 0.42); F.poe(0.57, sopro(d, [(0, 3000), (d, 260)], 0.7, [(0, 1), (d, 0)]), 0.55)
    F.poe(1.95, pesa(tampo(0.8, 0.5, 1.5), 2.4), 0.45); F.poe(1.99, cacos('pedra', 5, 0.3), 0.08); return F.y


@p('balanca', 0.70)
def _():   # (os dois pratos sobem e descem procurando o mesmo peso, e as duas notas viram uma só)
    F = Fita(2.3); d = 0.72; t = T(d)
    for a, s in ((1, 1), (-1, 0.9)): f = hz('A4') * 2 ** (a * 5 / 12 * np.cos(2 * np.pi * 1.9 * t / d) * (1 - t / d) ** 0.8); F.poe(0, (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.35 * np.sin(4.02 * np.pi * np.cumsum(f) / SR)) * env(len(t), 0.05, 0.05), 0.26 * s)
    for k in range(9): F.poe(0.03 + 0.07 * k + u(0, 0.01), modos(u(2300, 3600), [1, 1.7, 2.6], 0.05, 0.1, 0.8), 0.12 * u(0.5, 1))
    for q in (1, 1.004): F.poe(0.70, modos(hz('A4') * q, TIGELA, 1.3, 1.5, 0.6, 0.002, 0.7, 0.8), 0.55)
    F.poe(0.70, modos(hz('D4'), TIGELA, 1.2, 1.4, 0.5, 0.002, 0.7, 0.8), 0.4); F.poe(0.70, tampo(0.8, 0.4), 0.55); return F.y


@p('avesso', 0.60)
def _():   # (o mundo de pernas para o ar: uma gargalhada de flautas que sobe, o tombo, e a mesma frase de trás para a frente)
    F = Fita(2.0)
    for i, n in enumerate(('D5', 'E5', 'G5', 'A5', 'B5', 'D6')): F.poe(0.06 + 0.085 * i, trilha.flauta(hz(n), 0.13, 0.7), 0.42)
    F.poe(0.60, soma(tampo(1.1, 0.5), tabua('madeira', 1.0, 1.4)), 1.0); F.poe(0.68, tabua('madeira', 0.6, 1.1), 0.5); F.poe(0.60, sopro(0.3, [(0, 2000), (0.3, 500)], 0.7, [(0, 1), (0.3, 0)]), 0.3)
    for i, n in enumerate(('B4', 'A4', 'G4', 'E4', 'D4')): F.poe(0.72 + 0.075 * i, corda(n, 0.8, 0.6, 0.7), 0.5)
    F.poe(1.12, modos(3200, [1, 1.5, 2.2], 0.1, 0.2, 0.8), 0.25); return F.y


@p('virada', 0.55)
def _():   # (a Arrancada: a roda solta dispara, os raios batem cada vez mais depressa, e ela passa)
    F = Fita(1.7); t = 0.0; k = 0
    while t < 0.54: F.poe(t, tabua('madeira', 0.6 + 0.4 * t, 0.7 + 0.03 * k), 0.4 + 0.5 * t); t += 0.095 * 0.86 ** k; k += 1
    F.poe(0, sopro(0.85, [(0, 380), (0.55, 2300), (0.85, 800)], 0.55, [(0, 0), (0.53, 1), (0.85, 0)]), 0.8); F.poe(0.55, pesa(soma(tampo(1.2, 0.6), pele(92, 0.6, 0.4, 0.4)), 2.2), 0.9)
    for i, n in enumerate(('D4', 'G4', 'A4', 'D5')): F.poe(0.55 + 0.045 * i, corda(n, 1.0, 0.66, 0.8), 0.42)
    return F.y


@p('cacada', 0.50)
def _():   # (o arco range e segura; a corda canta; três flechas e três pancadas na madeira)
    F = Fita(1.5); F.poe(0, range_madeira(0.30, (30, 64), (420, 980, 2100)), 0.5)
    for i, (t, g) in enumerate(((0.32, 1.0), (0.38, 0.7), (0.44, 0.6))):
        F.poe(t, corda(hz('D3') * (1 + 0.02 * i), 0.5, 0.8, 0.3), 0.6 * g); F.poe(t, sopro(0.17, [(0, 1500), (0.17, 4200)], 0.35, [(0, 0), (0.05, 1), (0.17, 0.2)]), 0.4 * g)
        F.poe(t + 0.18, soma(tabua('madeira', 1.0, 0.9, 1.1), tampo(0.9, 0.35)), 0.95 * g); F.poe(t + 0.18, modos(u(150, 180), [1, 2.76, 5.4], 0.20, 0.35, 0.5) * (1 + 0.6 * np.sin(2 * np.pi * 26 * T(0.35))), 0.28 * g)
    return F.y


@p('desafia', 0.45)
def _():   # (o punho no escudo, uma vez, duas; e a voz da trompa que pergunta: «quem?»)
    F = Fita(1.8); escudos(F, (0.05, 0.25), 0.7); F.poe(0.45, pesa(tampo(1.2, 0.6, 1.2), 2.3), 0.9); escudos(F, (0.45,), 1.0)
    F.poe(0.45, trilha.trompa(hz('A3'), 0.42, 0.9), 0.55); F.poe(0.80, trilha.trompa(hz('E4'), 0.85, 0.9), 0.55); return F.y


@p('noite', 0.70, MEDIO + 2, r=0.42, p=0.5, pd=1.6)
def _():   # (a noite cai como um pano; tudo se cala; depois, um grilo e as estrelas)
    F = Fita(2.9); F.poe(0, nuvem(0.9, lambda tt, f: sino_f(f, 2600 * np.exp(-tt * 3.0) + 160, 0.8) * np.interp(tt, [0, 0.55, 0.70, 0.9], [0, 0.8, 1, 0])), 0.8); F.poe(0.70, pesa(baque(58, 40, 0.8), 2), 0.7); F.poe(0.70, gongo(hz('D3'), 2.0, 0.15), 0.5)
    for i, n in enumerate(('A5', 'D6', 'E6', 'A6')): F.poe(0.95 + 0.21 * i, sininho(hz(n), 1.4, 1.1, 0.35), 0.20)
    for t in (1.25, 1.95):
        for k in range(4): F.poe(t + 0.045 * k, modos(3100, [1, 1.02], 0.05, 0.05, 0.6), 0.07)
    return F.y


@p('graca', 0.65, MEDIO + 1, r=0.34)
def _():   # (a brasa que fica à espera: um sopro nela, ela responde, e a nota dourada)
    F = Fita(2.0); F.poe(0, sopro(0.62, [(0, 600), (0.62, 1100)], 0.8, [(0, 0), (0.4, 1), (0.62, 0.1)]), 0.45); F.poe(0.25, chama_de_fogo(1.3, 0.6, 12, [(0, 0), (0.4, 1), (1.3, 0)]), 0.5)
    for i, n in enumerate(('D4', 'A4', 'F#5')): F.poe(0.65 + 0.02 * i, modos(hz(n), TIGELA, 1.2, 1.5, 0.4, 0.002, 0.7, 0.9), 0.4)
    brilhos(F, 0.66, 0.7, 7, ('A6', 'D6'), 0.10); return F.y


@p('escudo', 0.55, FORTE, p=0.4, pd=1.0)
def _():   # (o Ancile cai do céu girando — o disco canta, cada volta mais grave — e assenta de pé)
    F = Fita(2.5); d = 0.55; t = T(d); F.poe(0, (np.sin(2 * np.pi * np.cumsum(linha(t, [(0, 1750), (d, 880)])) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(linha(t, [(0, 9), (d, 17)])) / SR)) * linha(t, [(0, 0), (0.45, 1), (d, 0.2)]), 0.20); F.poe(0, sopro(d, [(0, 3000), (d, 900)], 0.4, [(0, 0), (0.48, 1), (d, 0)]), 0.45)
    F.poe(0.55, modos(hz('D4'), DISCO, 1.9, 2.0, 0.9, 0.006, 0.55, 0.5), 0.8); F.poe(0.55, pesa(tampo(1.2, 0.6, 1.2), 2.3), 0.9)
    for k in range(7): q = 0.17 * sum(0.78 ** j for j in range(k + 1)); F.poe(0.55 + q, modos(u(700, 780), DISCO, 0.18, 0.3, 0.7), 0.30 * 0.8 ** k)
    return F.y


@p('martelo', 0.50, GRANDE, p=0.65, pd=1.4)
def _():   # (o martelo do trovão: gira no ar, cai, e a bigorna do céu responde com um raio curto)
    F = Fita(2.8); d = 0.5; t = T(d); F.poe(0, sopro(d, [(0, 300), (d, 1500)], 0.7, [(0, 0), (0.46, 1), (d, 0)]) * (0.45 + 0.55 * np.sin(2 * np.pi * np.cumsum(linha(t, [(0, 5), (d, 15)])) / SR) ** 2)[:int(d * SR)], 1.0)
    c = 0.50; F.poe(c, pesa(soma(tampo(1.6, 0.9, 1.5), baque(50, 100, 0.8)), 2.8), 1.3); F.poe(c, modos(hz('D4') * 1.5, [1, 1.52, 2.32, 2.94, 3.9, 5.1, 6.6], 1.3, 1.8, 0.95, 0.006, 0.55, 0.2), 0.6); F.poe(c, modos(hz('D4'), [1, 1.52, 2.32, 2.94, 3.9], 1.5, 1.8, 0.8, 0.006, 0.55, 0.3), 0.6); F.poe(c, estalo(0.007, 700, 9000), 0.9)
    for k in range(14): q = 0.08 + Sorte.r.exponential(0.08); F.poe(c + q, estalo(u(0.0012, 0.004), u(900, 2500), 10000), 0.6 * np.exp(-q * 7) * u(0.3, 1))
    F.poe(c + 0.15, nuvem(1.9, lambda tt, f: sino_f(f, 190, 0.9) * np.exp(-tt * 2.0) * np.minimum(1, tt * 6)), 0.7); return F.y


@p('aberta', 0.60, FORTE - 1, r=0.42, p=0.45, pd=1.6)
def _():   # (o Olho de Hórus se abre: o sistro, a pedra que gira, e um acorde de vidro que vê tudo)
    F = Fita(2.9); F.poe(0, atrito(0.6, 'pedra', [(0, 0), (0.3, 0.8), (0.58, 0.5), (0.6, 0)], 28), 0.35); F.poe(0.05, trilha.sistro(0.5), 0.4); F.poe(0.32, trilha.sistro(0.4), 0.5); F.poe(0.60, pesa(pele(84, 0.9, 0.7, 0.35), 2), 0.7)
    for i, n in enumerate(('D4', 'A4', 'Eb5', 'G5', 'D5')): F.poe(0.45 + 0.03 * i, arco_metal(hz(n), 2.2, 0.18, (1, 2.0, 3.01)), 0.30 if n != 'Eb5' else 0.17)
    brilhos(F, 0.62, 1.1, 10, ('D6', 'A6', 'G6'), 0.10); return F.y


@p('primeira', 0.75, MEDIO + 2, r=0.36)
def _():   # (o polegar no barro molhado, e o primeiro som que alguém fez: a pedra na pedra; depois a voz)
    F = Fita(2.5); F.poe(0, atrito(0.55, 'barro', [(0, 0), (0.2, 1), (0.55, 0)], 22), 0.4); F.poe(0.30, gotas(0.5, 14, (300, 900), [(0, 1), (0.5, 0)], (0.03, 0.07)), 0.35)
    for t, g in ((0.75, 1.0), (1.02, 0.55)): F.poe(t, tabua('pedra', 1.0, 1.7, 0.7), 1.1 * g); F.poe(t, tampo(1.0, 0.5), 0.8 * g)
    for n, g in (('D3', 1), ('A3', 0.6)): F.poe(0.80, voz(1.5, [(0, hz(n) * 0.97), (0.2, hz(n)), (1.5, hz(n))], 'oa', 0.12, False, [(0, 0), (0.3, 1), (1.5, 0)], 0.02), 0.45 * g)
    return F.y


@p('enxame', 0.70, MEDIO + 2.5)
def _():   # (as formigas: milhares de passos que chegam de toda parte, se juntam e mordem ao mesmo tempo)
    F = Fita(1.9)
    for _ in range(420): t = 0.70 * Sorte.r.random() ** 0.45; F.poe(t, estalo(u(0.0005, 0.0013), u(1800, 3600), 9500), 0.30 * (0.15 + t / 0.7) * u(0.3, 1))
    F.poe(0, nuvem(0.72, lambda tt, f: sino_f(f, 1700 + 1400 * tt, 0.5) * (tt / 0.72) ** 2), 0.35); F.poe(0.70, estalo(0.005, 700, 8000), 0.8); F.poe(0.70, pesa(tampo(1.1, 0.5, 1.2), 2.2), 0.8); F.poe(0.705, tabua('vidro', 0.8, 1.2), 0.5); F.poe(0.72, tabua('vidro', 0.6, 0.7), 0.35)
    for _ in range(150): t = 0.72 + Sorte.r.exponential(0.22); F.poe(t, estalo(u(0.0005, 0.0012), 2200, 9000), 0.16 * np.exp(-(t - 0.72) * 3) * u(0.3, 1))
    return F.y


@p('mao', 0.80, GRANDE - 0.5, r=0.45, p=0.75, pd=2.4)
def _():   # (um dedo enorme do outro lado do céu: o mundo prende o ar, o vidro inteiro soa, e alguma coisa imensa se afasta)
    F = Fita(3.7); F.poe(0, nuvem(0.82, lambda tt, f: sino_f(f, 130 + 420 * tt, 1.0) * (tt / 0.82) ** 2), 0.9); F.poe(0.80, pesa(soma(baque(44, 60, 1.2), tampo(1.5, 1.0, 1.6)), 2.6), 1.0)
    for q, g in ((1, 1), (1.003, 0.8), (1.5, 0.4)): F.poe(0.80, modos(hz('D4') * q, [1, 2.32, 4.25, 6.63], 2.6, 2.8, 0.7, 0.002, 0.7, 0.6), 0.5 * g)
    F.poe(0.86, atrito(1.0, 'vidro', [(0, 0), (0.3, 0.6), (1.0, 0)], 18), 0.10); F.poe(1.2, sopro(2.2, [(0, 700), (1.0, 240), (2.2, 150)], 0.9, [(0, 0), (0.6, 1), (2.2, 0)]), 0.55); return F.y
