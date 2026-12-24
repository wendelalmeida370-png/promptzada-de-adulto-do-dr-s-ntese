# ============================================================
#  Os sons dos poderes, dos milagres e das acesas (o banco «poderes»): cada um se
#  reconhece de olhos fechados. O contato (c) é o instante em que o número muda.
# ============================================================
from som import *  # noqa: F401,F403
from som import som, GRANDE, FORTE, MEDIO, LEVE, range_madeira
from som_kit import *  # noqa: F401,F403
from som_kit import Sorte
import trilha


# (onde o efeito de cada poder toca a mesa: js/efeitos-poderes*.js. O som cai no mesmo instante)
CONTATO = dict(raio=.42, golpe=.44, martelo=.5, queda=.55, provoca=.4, troca=.72, balanca=.7, pesagem=.75, juiz=.6, avesso=.6, eco=.7, forca=.3, furia=.42, virada=.55, legiao=.5, bando=.5, alto=.5, cacada=.5, matador=.45, desafia=.45, sacrificio=.85, roda=.85,
               enxame=.7, egide=.62, escudo=.55, vento=.5, vinho=.7, noite=.7, usurpa=.75, firme=.5, muralha=.65, renasce=.85, mao=.8, compra=.6, fio=.8, guia=1.05, furto=.7, devora=.6, presagio=.75, estandarte=.55, maldicao=.85, visao=.45, aberta=.6, primeira=.75,
               chama=.55, graca=.65, mare=.7, oferenda=.6, mordida=.5)


def no_tempo(y, c, alvo):
    """leva o contato de c para o instante do efeito. Se falta espera, o próprio som a faz: o seu eco ao contrário, que cresce até o contato."""
    if alvo < c - 0.005: q = int((c - alvo) * SR); y = y[q:].copy(); m = int(0.03 * SR); y[:m] *= np.linspace(0, 1, m); return y
    if alvo < c + 0.03: return np.concatenate([np.zeros(int(max(0, alvo - c) * SR)), y])
    q = int((alvo - c) * SR); n = int(alvo * SR); i = int(c * SR); x = y[i:i + n]; x = np.pad(x, (0, n - len(x)))
    e = eco(banda(x, 280, 5200, 1), 0.7, 1.0, 0.6, 0)[:n]; e = np.pad(e, (0, n - len(e)))[::-1] * np.linspace(0, 1, n) ** 2.2; m = int(0.012 * SR); e[-m:] *= np.linspace(1, 0, m)
    z = np.concatenate([np.zeros(q), y]); z[:n] += e * 0.30 * np.abs(y).max() / (np.abs(e).max() + 1e-9); return z


def p(nome, c, forca=FORTE - 1.5, vezes=1, **k):
    k.setdefault('r', 0.26); a = CONTATO.get(nome, c)
    def faz(fn): return som(nome, 'poderes', vezes, forca, a, **k)(lambda: no_tempo(np.asarray(fn(), float), c, a))
    return faz


def brilhos(F, t0, d, n, notas=('D6', 'E6', 'A6', 'D7'), g=0.08):
    """poeira de luz: sininhos muito pequenos, uns de cada vez."""
    for k in range(n): F.poe(t0 + d * Sorte.r.random() ** 1.3, sininho(hz(notas[Sorte.r.integers(0, len(notas))]), 0.5, 0.32, 0.6), g * u(0.4, 1))


@p('raio', 0.36, GRANDE, p=0.6, pd=1.4)
def _():
    # (o ar que se carrega e chia; o céu racha: o estalo seco, o rasgo que desce, o trovão que rola longe)
    F = Fita(2.9); n = int(0.36 * SR); t = T(0.36); F.poe(0, banda(ruido(n), 2600, 9000, 1) * (np.sin(2 * np.pi * 97 * t) > 0.2) * (t / 0.36) ** 2.5, 0.22); F.poe(0, sopro(0.36, [(0, 300), (0.36, 2600)], 0.5, [(0, 0), (0.33, 1), (0.36, 0)]), 0.3)
    c = 0.36; F.poe(c, estalo(0.010, 900, 12000), 1.2)
    for k in range(26): q = Sorte.r.exponential(0.055); F.poe(c + q, estalo(u(0.0012, 0.006), u(500, 2500), 11000), 0.95 * np.exp(-q * 9) * u(0.3, 1))
    F.poe(c, sopro(0.45, [(0, 5200), (0.12, 1500), (0.45, 420)], 0.9, [(0, 1), (0.1, 0.8), (0.45, 0)]), 1.0); F.poe(c + 0.004, pesa(soma(tampo(1.5, 0.9, 1.4), baque(52, 90, 0.7)), 2.6), 1.0)
    d = 2.3; g = np.interp(T(d), np.linspace(0, d, 26), Sorte.r.uniform(0.15, 1, 26)); F.poe(c + 0.06, nuvem(d, lambda tt, f: (sino_f(f, 150, 0.9) + 0.6 * sino_f(f, 420, 0.8)) * np.exp(-tt * 1.7)) * g, 1.0); return F.y


@p('golpe', 0.30, GRANDE - 0.5, 2, p=0.5)
def _():
    # (a lâmina corta o ar por cima, o martelo cai: ferro contra a tábua, a bigorna canta)
    F = Fita(1.7); F.poe(0, sopro(0.31, [(0, 380), (0.20, 1500), (0.31, 3000)], 0.55, [(0, 0), (0.24, 1), (0.30, 0.5), (0.31, 0)]), 0.7); c = 0.30
    f = u(560, 640); F.poe(c, modos(f, [1, 1.52, 2.32, 2.94, 3.9, 5.1, 6.6], 0.75, 1.3, 0.95, 0.01, 0.55, 0.2), 0.55); F.poe(c, estalo(0.004, 900, 9000), 0.7); F.poe(c, pesa(soma(tampo(1.5, 0.8, 1.3), baque(60, 90)), 2.5), 1.25); F.poe(c + 0.02, tabua('madeira', 1.0, 1.2), 0.5); return F.y


@p('mare', 0.62, p=0.4, pd=1.2)
def _():
    # (a onda vem de longe, quebra, e volta arrastando as pedrinhas)
    F = Fita(2.8); d = 2.7; F.poe(0, nuvem(d, lambda tt, f: sino_f(f, linha(tt[0], [(0, 260), (0.62, 1300), (1.2, 800), (2.7, 420)])[None, :], 1.0) * linha(tt[0], [(0, 0.02), (0.45, 0.45), (0.62, 1), (0.9, 0.55), (1.5, 0.22), (2.0, 0.3), (2.7, 0)])[None, :]), 1.0)
    F.poe(0.60, pesa(baque(58, 60, 0.6), 2.2), 0.6); F.poe(0.6, gotas(1.9, 150, (420, 2600), [(0, 1), (0.6, 0.4), (1.9, 0)], (0.02, 0.09)), 0.55)
    x = ruido(int(1.0 * SR)) * (Sorte.r.random(int(1.0 * SR)) < 0.02); F.poe(1.35, banda(x, 1800, 6500, 1) * linha(T(1.0), [(0, 0), (0.4, 1), (1.0, 0)]), 0.6); F.poe(1.0, arco_metal(hz('D5'), 1.5, 0.4), 0.10); return F.y


@p('troca', 0.62)
def _():
    # (um redemoinho: duas notas que se cruzam, a de cima desce e a de baixo sobe, e cada uma pousa no lugar da outra)
    F = Fita(1.75); d = 0.62; t = T(d)
    for a, b in (('D4', 'A4'), ('A4', 'D4')): f = linha(t, [(0, hz(a)), (d * 0.25, hz(a)), (d, hz(b))]); F.poe(0, (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR) + 0.15 * np.sin(6 * np.pi * np.cumsum(f) / SR)) * env(len(t), 0.08, 0.08) * (0.7 + 0.3 * np.sin(2 * np.pi * np.cumsum(linha(t, [(0, 5), (d, 17)])) / SR)), 0.28)
    F.poe(0, nuvem(d + 0.1, lambda tt, f: sino_f(f, 900 * 2 ** (0.9 * np.sin(2 * np.pi * (2.2 * tt + 2.6 * tt * tt))), 0.4) * np.minimum(1, tt * 3)), 0.55)
    for i, n in enumerate(('D4', 'A4')): F.poe(0.62 + 0.09 * i, tabua('madeira', 0.8, 1.0), 0.55); F.poe(0.62 + 0.09 * i, sininho(hz(n) * 2, 1.0, 0.8, 0.5), 0.45); F.poe(0.62 + 0.09 * i, tampo(0.7, 0.4), 0.5)
    return F.y


@p('egide', 0.22, p=0.4, pd=1.0)
def _():
    # (o domo de bronze canta; o que bate nele se apaga)
    F = Fita(2.6); F.poe(0, sopro(0.24, [(0, 400), (0.24, 1300)], 0.6, [(0, 0), (0.2, 1), (0.24, 0)]), 0.4); c = 0.22
    for q, g in ((1, 1), (1.0045, 0.8)): F.poe(c, modos(hz('A3') * q, [1, 1.51, 2.0, 2.74, 3.76, 5.1, 6.7], 2.2, 2.35, 0.8, 0.002, 0.6, 0.55), 0.6 * g)
    F.poe(c, pesa(tampo(1.0, 0.6), 2), 0.6); F.poe(c + 0.1, sopro(0.7, [(0, 2600), (0.7, 500)], 0.7, [(0, 0), (0.08, 1), (0.7, 0)]), 0.3); return F.y


@p('visao', 0.45, MEDIO)
def _():
    # (o olho se abre: um sopro ao contrário, uma tigela esfregada, três notas de cristal que olham para os lados)
    F = Fita(2.0); F.poe(0, sopro(0.5, [(0, 900), (0.5, 3200)], 0.5, [(0, 0), (0.44, 1), (0.5, 0)]), 0.35); F.poe(0.05, arco_metal(hz('E5'), 1.8, 0.25, (1, 2.0, 3.01)), 0.32); F.poe(0.05, arco_metal(hz('A4'), 1.8, 0.25, (1, 2.0, 3.01)), 0.28)
    for i, n in enumerate(('A5', 'E6', 'D6')): F.poe(0.45 + 0.13 * i, sininho(hz(n), 1.0, 0.8, 0.45, [1, 2.0, 3.0], 0.004), 0.32)
    return F.y


@p('pesagem', 0.75)
def _():
    # (os dois pratos sobem, a corrente corre, balançam — um, outro, um — e param no meio)
    F = Fita(2.2)
    for k in range(17): F.poe(0.02 + 0.026 * k + u(0, 0.008), modos(u(2400, 3900), [1, 1.7, 2.6], 0.05, 0.1, 0.9), 0.17 * u(0.5, 1))
    F.poe(0.0, range_madeira(0.45, (30, 46, 38), (520, 1050, 2100)), 0.25)
    for t, n, g in ((0.45, 'A4', 0.8), (0.60, 'G4', 0.6), (0.75, 'D5', 1.0)): F.poe(t, modos(hz(n), TIGELA, 1.0, 1.3, 0.7, 0.002, 0.7, 0.8), 0.5 * g); F.poe(t, modos(hz(n) * 1.005, TIGELA, 1.0, 1.3, 0.7, 0.002, 0.7, 0.8), 0.3 * g)
    F.poe(0.75, tampo(0.7, 0.4), 0.5); return F.y


@p('renasce', 0.95, p=0.4, pd=1.2)
def _():
    # (cinzas que o vento junta; a brasa respira; a tabuleta se fecha inteira, e a nota sobe)
    F = Fita(2.6); F.poe(0, sopro(0.95, [(0, 2600), (0.5, 900), (0.95, 2400)], 0.7, [(0, 0), (0.3, 0.5), (0.9, 1), (0.95, 0)]), 0.42); F.poe(0.15, chama_de_fogo(1.3, 0.8, 26, [(0, 0.1), (0.7, 1), (1.3, 0)]), 0.5)
    for k in range(18): F.poe(0.35 + 0.58 * (1 - Sorte.r.random() ** 2), tabua('barro', 0.4, u(0.2, 0.5), 0.4), 0.16 * u(0.4, 1))   # (os cacos voltam)
    F.poe(0.95, tabua('madeira', 1.0, 1.1), 0.7); F.poe(0.95, tampo(0.9, 0.5), 0.7)
    for i, n in enumerate(('D4', 'A4', 'D5', 'E5', 'A5')): F.poe(0.95 + 0.055 * i, corda(n, 1.6, 0.6, 1.1), 0.34); F.poe(0.95 + 0.055 * i, sininho(hz(n) * 2, 1.0, 0.8, 0.5), 0.12)
    return F.y


@p('furia', 0.50, p=0.4)
def _():
    # (o sangue sobe: o tambor que acelera, o rosnado que cresce por dentro, e rompe)
    F = Fita(1.7)
    for t, g in ((0.0, 0.6), (0.17, 0.7), (0.31, 0.85), (0.42, 0.95)): F.poe(t, pesa(pele(84 + 20 * g, 0.35, 0.25, 0.4), 2.3), g)
    F.poe(0, banda(np.tanh(voz(0.85, [(0, 62), (0.5, 105), (0.85, 80)], 'oa', 0.35, False, [(0, 0), (0.5, 1), (0.85, 0)], 0.05, 1.0) * 9), 200, 3600, 1), 0.38)
    F.poe(0.5, pesa(soma(tampo(1.4, 0.8, 1.3), baque(62, 80)), 2.6), 1.1); F.poe(0.5, chama_de_fogo(0.8, 1, 24, [(0, 1), (0.8, 0)]), 0.6); F.poe(0.5, sopro(0.35, [(0, 2400), (0.35, 500)], 0.8, [(0, 1), (0.35, 0)]), 0.5); return F.y


def escudos(F, tempos, g=1.0):
    for i, t in enumerate(tempos): F.poe(t, modos(u(620, 760) * (1 + 0.05 * i), DISCO, 0.28, 0.5, 0.85, 0.02, 0.6, 0.3), 0.5 * g); F.poe(t, tampo(0.7, 0.3), 0.65 * g); F.poe(t, tabua('madeira', 0.8, 1.3), 0.45 * g)


@p('legiao', 0.56, p=0.35)
def _():
    F = Fita(1.7); escudos(F, (0.02, 0.20, 0.38, 0.56)); F.poe(0.56, pesa(tampo(1.3, 0.6, 1.2), 2.2), 0.7)
    for n, g in (('D4', 0.5), ('A4', 0.42), ('D5', 0.28)): F.poe(0.56, trilha.trompa(hz(n), 0.95, 0.9), g * 0.75)
    return F.y


@p('bando', 0.48)
def _():
    # (os passos de muitos que chegam juntos, e o grito curto deles)
    F = Fita(1.5)
    for k in range(20): t = 0.46 * (1 - Sorte.r.random() ** 1.5); F.poe(t, pele(u(110, 170), 0.2, 0.10, 0.25, 0.2, 0.5), 0.40 * (0.35 + t))
    escudos(F, (0.48,), 0.8); F.poe(0.48, pesa(tampo(1.1, 0.5), 2), 0.6)
    for k in range(6): m = k % 3 == 2; F.poe(0.48 + u(0, 0.04), voz(0.42, [(0, u(150, 190) * (1.6 if m else 1)), (0.1, u(190, 220) * (1.6 if m else 1)), (0.42, u(120, 150) * (1.6 if m else 1))], 'a', 0.2, m, [(0, 0), (0.04, 1), (0.2, 0.7), (0.42, 0)], 0.02, 0.9), 0.22)
    return F.y


@p('sacrificio', 0.55, p=0.4, pd=1.0)
def _():
    F = Fita(2.2); F.poe(0, sopro(0.5, [(0, 1600), (0.5, 500)], 0.6, [(0, 0), (0.2, 0.7), (0.5, 0)]), 0.4); F.poe(0.42, tabua('madeira', 0.6, 1.0), 0.4); F.poe(0.5, sopro(0.8, [(0, 260), (0.1, 1500), (0.8, 480)], 0.95, [(0, 0), (0.06, 1), (0.3, 0.6), (0.8, 0)]), 1.0); F.poe(0.52, chama_de_fogo(1.6, 1.2, 40, [(0, 1), (0.5, 0.7), (1.6, 0)]), 0.8)
    F.poe(0.55, pesa(tampo(1.0, 0.6, 1.3), 2), 0.7)
    for i, n in enumerate(('D4', 'G4', 'A4', 'D5')): F.poe(0.62 + 0.11 * i, trilha.trompa(hz(n), 0.5 + 0.2 * (i == 3), 0.6), 0.26)
    return F.y


@p('compra', 0.40, MEDIO, 2)
def _():
    # (um vento de folhas traz a tabuleta)
    F = Fita(1.15); F.poe(0, sopro(0.5, [(0, 600), (0.25, 2100), (0.5, 1000)], 0.6, [(0, 0), (0.25, 1), (0.5, 0)]), 0.42)
    for k in range(24): F.poe(0.45 * Sorte.r.random(), nuvem(0.05, lambda tt, f: sino_f(f, u(2600, 5200), 0.5)) * env(int(0.05 * SR), 0.004, 0.04), 0.35 * u(0.3, 1))
    F.poe(0.40, tabua('madeira', 0.7, 1.0), 0.8); F.poe(0.40, tampo(0.5, 0.3), 0.5); F.poe(0.42, corda('A4', 0.7, 0.5), 0.3); F.poe(0.48, corda('D5', 0.65, 0.5), 0.28); return F.y


@p('furto', 0.40, MEDIO + 1)
def _():
    # (pé ante pé: três pontinhas de corda abafada, a mão de sombra puxa, e some)
    F = Fita(1.3)
    for i, n in enumerate(('D4', 'Eb4', 'D4')): F.poe(0.02 + 0.115 * i, corda(n, 0.16, 0.35, 0.4), 0.55)
    F.poe(0.36, sopro(0.42, [(0, 420), (0.42, 3400)], 0.45, [(0, 0), (0.05, 1), (0.42, 0)]), 0.7); F.poe(0.40, tabua('madeira', 0.7, 0.85, 0.5), 0.7); F.poe(0.62, sopro(0.5, [(0, 300), (0.5, 160)], 0.8, [(0, 0), (0.1, 1), (0.5, 0)]), 0.5); return F.y


@p('devora', 0.48, FORTE, p=0.4)
def _():
    # (o bafo de uma goela, os dentes que fecham — osso e madeira —, e o engolir)
    F = Fita(1.6); F.poe(0, banda(ruido(int(0.46 * SR)), 250, 1500, 1) * linha(T(0.46), [(0, 0), (0.4, 1), (0.46, 0.1)]), 0.55); F.poe(0, banda(np.tanh(voz(0.46, [(0, 58), (0.46, 88)], 'o', 0.5, False, [(0, 0), (0.4, 1), (0.46, 0)], 0.08, 1) * 8), 160, 2600, 1), 0.30)
    c = 0.48
    for k in range(9): F.poe(c + 0.004 * k + u(0, 0.006), modos(u(900, 2200), [1, 2.1, 3.6], 0.045, 0.12, 0.9), 0.5 * u(0.5, 1))
    F.poe(c, pesa(tampo(1.3, 0.6, 1.2), 2.4), 1.0); F.poe(c, estalo(0.006, 600, 8000), 0.6)
    for k in range(6): F.poe(c + 0.10 + 0.05 * k, estalo(0.0025, 900, 5000), 0.3 * u(0.4, 1))
    t = T(0.22); F.poe(c + 0.48, np.sin(2 * np.pi * np.cumsum(linha(t, [(0, 190), (0.12, 330), (0.22, 170)])) / SR) * env(len(t), 0.03, 0.08), 0.35); return F.y


@p('presagio', 0.30, MEDIO + 0.5)
def _():
    F = Fita(2.4); F.poe(0, arco_metal(hz('E5'), 0.6, 0.8), 0.2)
    for i, (n, g) in enumerate((('D5', 1), ('A5', 0.7), ('G5', 0.6), ('E6', 0.5))): F.poe(0.30 + 0.21 * i, sininho(hz(n), 1.6, 1.3, 0.45, TIGELA, 0.004), 0.5 * g)
    F.poe(0.3, trilha.flauta(hz('D4'), 1.5, -2, 0.25, 0.004), 0.2); return eco(F.y, 1.2, 0.25, 0.6, 0.1)


@p('maldicao', 0.70, MEDIO + 1.5)
def _():
    # (três batidas de asa que chegam, o corvo pousa e diz a que veio; por baixo, uma nota que não assenta)
    F = Fita(2.0)
    for i in range(4): F.poe(0.02 + 0.155 * i, sopro(0.13, [(0, 420), (0.07, 900), (0.13, 380)], 0.7, [(0, 0), (0.05, 1), (0.13, 0)]), 0.55 + 0.1 * i)
    F.poe(0.68, tabua('madeira', 0.5, 0.7), 0.5); F.poe(0.70, trilha.corvo(), 0.55); F.poe(1.12, trilha.corvo()[: int(0.3 * SR)], 0.35)
    F.poe(0.5, arco_metal(hz('D4'), 1.4, 0.3), 0.3); F.poe(0.5, arco_metal(hz('Eb4'), 1.4, 0.3), 0.2); return F.y


@p('firme', 0.55, FORTE - 1)
def _():
    # (a pedra cresce em volta, bloco por bloco, e trava)
    F = Fita(1.6); F.poe(0, banda(ruido(int(0.55 * SR)), 110, 700, 1) * linha(T(0.55), [(0, 0), (0.4, 1), (0.55, 0.3)]) * trilha.lento(int(0.55 * SR), 22, 0.2), 0.8)
    for i, t in enumerate((0.14, 0.30, 0.43, 0.55)): F.poe(t, tabua('pedra', 0.8 + 0.1 * i, 3.2 - 0.3 * i, 0.9), 0.5 + 0.12 * i); F.poe(t, pesa(tampo(0.8 + 0.2 * i, 0.5, 1.2), 2), 0.4 + 0.18 * i)
    for k in range(14): F.poe(0.58 + Sorte.r.exponential(0.16), estalo(0.0012, 1500, 7000), 0.2 * u(0.3, 1))
    return F.y


@p('oferenda', 0.30, FORTE - 0.5, p=0.4, pd=1.6)
def _():
    # (a glória dobra numa chuva de ouro)
    F = Fita(2.5); F.poe(0, sopro(0.32, [(0, 700), (0.32, 3600)], 0.5, [(0, 0), (0.28, 1), (0.32, 0)]), 0.4)
    for i, n in enumerate(('D5', 'A5', 'D6')): F.poe(0.30 + 0.05 * i, sininho(hz(n), 1.8, 1.5, 0.6), 0.42)
    for k in range(54): t = 0.32 + 1.5 * Sorte.r.beta(1.4, 2.6); F.poe(t, moeda(u(1900, 3600), 0.3), 0.20 * u(0.3, 1)); (F.poe(t + u(0.05, 0.08), moeda(u(2200, 3800), 0.2), 0.07) if k % 3 == 0 else None)
    F.poe(0.30, tampo(0.7, 0.4), 0.4); return F.y


@p('vento', 0.34, MEDIO + 1.5)
def _():
    F = Fita(1.9); d = 1.8; F.poe(0, nuvem(d, lambda tt, f: (sino_f(f, 650 * 2 ** (0.9 * np.sin(2 * np.pi * 0.8 * tt + 0.3)), 0.35) + 0.4 * sino_f(f, 2600 * 2 ** (0.5 * np.sin(2 * np.pi * 1.1 * tt)), 0.4)) * linha(tt[0], [(0, 0), (0.3, 1), (0.8, 0.6), (1.8, 0)])[None, :]), 1.0)
    F.poe(0.34, nuvem(0.8, lambda tt, f: sino_f(f, 5200, 0.6) * np.exp(-tt * 6)), 0.32); return F.y


@p('vinho', 0.45, MEDIO + 0.5)
def _():
    # (a jarra vira, o vinho cai na chama: glu, glu, e o chiado)
    F = Fita(1.7); t = 0.02
    for k in range(6): d = T(0.09); f = linha(d, [(0, 300 + 26 * k), (0.09, 520 + 30 * k)]); F.poe(t, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(d), 0.012, 0.04), 0.5); t += 0.092 + u(-0.01, 0.01)
    F.poe(0, gotas(0.7, 60, (600, 2600), [(0, 0.5), (0.5, 1), (0.7, 0)]), 0.4); F.poe(0.45, nuvem(1.1, lambda tt, f: (sino_f(f, 4600, 0.8) + 0.4 * sino_f(f, 1700, 0.7)) * np.exp(-tt * 4.2)), 0.55); return F.y


@p('guia', 0.80, MEDIO + 0.5)
def _():
    # (a barca atravessa: o remo entra na água duas vezes, a madeira range, uma flauta)
    F = Fita(2.4)
    for t in (0.05, 0.75): F.poe(t, nuvem(0.5, lambda tt, f: sino_f(f, 800 + 900 * tt, 0.9) * np.sin(np.pi * np.clip(tt / 0.5, 0, 1)) ** 1.5), 0.5); F.poe(t + 0.25, gotas(0.6, 26, (600, 2300), [(0, 1), (0.6, 0)]), 0.45)
    F.poe(0.42, range_madeira(0.4, (26, 40, 28)), 0.28); F.poe(0.15, trilha.flauta(hz('A4'), 0.6, -1, 0.14), 0.24); F.poe(0.72, trilha.flauta(hz('D5'), 1.3, -0.6, 0.12, 0.008), 0.3); return F.y


@p('roda', 1.10)
def _():
    # (a roda gira e estala nos pinos, cada vez mais devagar; para, e a sorte está dada)
    F = Fita(2.3); t = 0.0; q = 0.035
    while t < 1.06: F.poe(t, modos(u(1250, 1400), [1, 2.3, 3.9], 0.035, 0.1, 0.85), 0.5); t += q; q *= 1.115
    F.poe(0, sopro(1.0, [(0, 1100), (1.0, 380)], 0.6, [(0, 0.2), (0.1, 1), (1.0, 0)]), 0.2); F.poe(1.10, modos(1050, [1, 2.3, 3.9], 0.07, 0.2, 0.9), 0.8); F.poe(1.10, tampo(0.7, 0.4), 0.5)
    for i, n in enumerate(('A5', 'D6')): F.poe(1.14 + 0.1 * i, sininho(hz(n), 1.0, 0.8, 0.5), 0.4)
    return F.y


@p('fio', 0.50, MEDIO)
def _():
    # (o fio do destino é puxado: três toques e a corda que sobe esticada)
    F = Fita(1.7); d = 0.5; t = T(d); f = linha(t, [(0, hz('D4')), (d, hz('A4'))]); F.poe(0, banda(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + np.sin(2 * np.pi * np.cumsum(f) / SR), 200, 3200, 1) * env(len(t), 0.1, 0.05) * trilha.lento(len(t), 26, 0.5), 0.35)
    for i, n in enumerate(('A4', 'D5', 'A5')): F.poe(0.5 + 0.10 * i, corda(n, 1.1, 0.8, 1.1, 0.08), 0.42)
    return F.y


@p('eco', 0.16, MEDIO)
def _():
    F = Fita(1.9)
    for i, (t, g) in enumerate(((0.0, 1.0), (0.16, 0.85), (0.42, 0.5), (0.68, 0.3), (0.94, 0.17))): y = soma(sininho(hz('A5'), 0.9, 0.6, 0.5), sininho(hz('D6'), 0.9, 0.5, 0.5) * 0.5); F.poe(t, banda(y, 200, 9000 * 0.72 ** i, 1), 0.7 * g); F.poe(t, tabua('madeira', 0.6 * g, 0.9), 0.4 * g)
    return F.y


@p('estandarte', 0.45)
def _():
    # (o pano estala no vento, o mastro bate no chão, a trompa chama)
    F = Fita(1.8)
    for t, g in ((0.0, 0.5), (0.14, 0.7), (0.27, 1.0)): F.poe(t, nuvem(0.16, lambda tt, f: sino_f(f, 1100, 1.0) * np.exp(-tt * 28)), g * 0.8); F.poe(t, tampo(0.3, 0.15, 0.4), g * 0.3)
    F.poe(0.45, pesa(tampo(1.2, 0.6), 2.2), 0.9); F.poe(0.45, tabua('madeira', 1, 1.6), 0.4); F.poe(0.47, trilha.trompa(hz('A4'), 0.24, 0.9), 0.5); F.poe(0.70, trilha.trompa(hz('D5'), 0.85, 1.0), 0.55); return F.y


@p('matador', 0.34, FORTE, p=0.4)
def _():
    # (a lâmina sai da bainha e corta: um risco só)
    F = Fita(1.7); d = 0.28; F.poe(0, nuvem(d, lambda tt, f: sino_f(f, 2600 + 9000 * tt, 0.35) + 0.4 * sino_f(f, 5200 + 9000 * tt, 0.3)) * linha(T(d), [(0, 0), (0.2, 1), (0.28, 0.5)]), 0.5); F.poe(0.1, modos(1480, [1, 2.7, 4.9], 0.9, 1.2, 0.9, 0.004, 0.6), 0.14)
    F.poe(0.28, sopro(0.14, [(0, 1200), (0.14, 4200)], 0.5, [(0, 0), (0.06, 1), (0.14, 0)]), 0.8); F.poe(0.34, modos(1240, [1, 1.7, 2.7, 4.2, 5.9], 0.7, 1.2, 0.95, 0.01, 0.5, 0.2), 0.42); F.poe(0.34, estalo(0.004, 1500, 11000), 0.7); F.poe(0.35, pesa(tampo(1.2, 0.6), 2.2), 0.8); return F.y


@p('mordida', 0.24, FORTE - 1)
def _():
    F = Fita(1.1); F.poe(0, banda(np.tanh(voz(0.24, [(0, 90), (0.24, 160)], 'e', 0.4, False, [(0, 0), (0.18, 1), (0.24, 0)], 0.08, 1) * 7), 300, 3600, 1), 0.35)
    for c, g in ((0.24, 1.0), (0.40, 0.6)):
        for k in range(5): F.poe(c + 0.004 * k, modos(u(1100, 2500), [1, 2.1, 3.6], 0.035, 0.1, 0.9), 0.5 * g)
        F.poe(c, pesa(tampo(1.0, 0.4), 2), 0.7 * g); F.poe(c, estalo(0.004, 700, 8000), 0.5 * g)
    return F.y


@p('provoca', 0.42, MEDIO + 1)
def _():
    # (duas batidas no escudo e um «vem» sem palavra)
    F = Fita(1.1); escudos(F, (0.02, 0.20), 0.9); F.poe(0.42, pesa(tampo(0.9, 0.4), 2), 0.5); F.poe(0.40, voz(0.36, [(0, 130), (0.12, 205), (0.36, 150)], 'e', 0.2, False, [(0, 0), (0.05, 1), (0.36, 0)], 0.02, 0.9), 0.5); return F.y


@p('muralha', 0.60, FORTE)
def _():
    F = Fita(1.7)
    for i, t in enumerate((0.0, 0.15, 0.30, 0.45, 0.60)): F.poe(t, tabua('pedra', 0.9, 2.8 + 0.25 * i, 0.8), 0.6); F.poe(t, pesa(tampo(0.9 + 0.12 * i, 0.5, 1.3), 2.2), 0.55 + 0.1 * i); F.poe(max(0, t - 0.06), banda(ruido(int(0.07 * SR)), 300, 1800, 1), 0.10)
    F.poe(0.6, gongo(hz('D3'), 1.0, 0.03), 0.3); return F.y


@p('usurpa', 0.62)
def _():
    # (a fala da outra é arrancada dela, ao contrário, e responde na boca errada)
    F = Fita(1.9); y = soma(sininho(hz('A4'), 0.62, 0.7, 0.6), corda('D4', 0.62, 0.6) * 0.6)[::-1]; F.poe(0, y * np.linspace(0, 1, len(y)), 0.75); F.poe(0.1, sopro(0.52, [(0, 2600), (0.52, 420)], 0.5, [(0, 0), (0.45, 1), (0.52, 0)]), 0.45)
    F.poe(0.62, sininho(hz('A3'), 1.2, 0.9, 0.6), 0.6); F.poe(0.62, corda('D3', 1.2, 0.5), 0.55); F.poe(0.62, tampo(0.9, 0.5), 0.6); return F.y


@p('chama', 0.12, MEDIO + 0.5)
def _():
    F = Fita(1.5); F.poe(0, sopro(0.6, [(0, 260), (0.12, 1500), (0.6, 520)], 0.9, [(0, 0), (0.11, 1), (0.6, 0)]), 0.85); F.poe(0.12, chama_de_fogo(1.2, 1, 28, [(0, 1), (1.2, 0)]), 0.6)
    for i, n in enumerate(('A4', 'D5', 'A5')): F.poe(0.14 + 0.09 * i, sininho(hz(n), 0.9, 0.7, 0.45), 0.32)
    return F.y


@p('alto', 0.34, MEDIO + 1)
def _():
    # (a balança da sorte pende para cima: um assobio que sobe e assenta)
    F = Fita(1.5); F.poe(0, trilha.flauta(hz('D5'), 0.34, -7, 0.2), 0.4); F.poe(0.34, tabua('madeira', 0.8), 0.6); F.poe(0.34, tampo(0.8, 0.4), 0.6); F.poe(0.34, sininho(hz('D5'), 1.1, 0.9, 0.5), 0.45); F.poe(0.42, sininho(hz('A5'), 1.0, 0.8, 0.5), 0.35); return F.y


@p('juiz', 0.52, FORTE - 1, p=0.3)
def _():
    # (três toques do bastão no chão de pedra: ouçam todos)
    F = Fita(1.8)
    for t, g in ((0.0, 0.7), (0.26, 0.8), (0.52, 1.1)): F.poe(t, modos(300, [1, 1.9, 2.8, 4.1], 0.16, 0.4, 0.6), g); F.poe(t, tabua('pedra', 0.9, 2.4, 0.7), 0.5 * g); F.poe(t, pesa(tampo(g, 0.6, 1.2), 2), 0.7 * g)
    F.poe(0.54, trilha.trompa(hz('D4'), 0.9, 0.4), 0.35); return F.y


@p('colhe', 0.36, MEDIO + 0.5)
def _():
    # (a foice no trigo: um corte largo, as espigas, os grãos que caem)
    F = Fita(1.6); F.poe(0, sopro(0.36, [(0, 900), (0.3, 3200), (0.36, 2400)], 0.55, [(0, 0), (0.28, 1), (0.36, 0)]), 0.7)
    for k in range(30): F.poe(0.22 + 0.25 * Sorte.r.random(), estalo(0.0015, 1500, 7000), 0.3 * u(0.3, 1))
    for k in range(60): F.poe(0.42 + Sorte.r.exponential(0.28), modos(u(1500, 3600), [1, 1.9], 0.012, 0.04, 0.8), 0.2 * u(0.2, 1))
    for i, n in enumerate(('D5', 'E5', 'A5')): F.poe(0.38 + 0.09 * i, corda(n, 0.9, 0.6), 0.3)
    return F.y


@p('apaga', 0.10, MEDIO)
def _():
    F = Fita(1.2); F.poe(0, sopro(0.3, [(0, 1700), (0.3, 300)], 0.7, [(0, 0), (0.09, 1), (0.3, 0)]), 0.7); F.poe(0.1, nuvem(0.9, lambda tt, f: sino_f(f, 4600, 0.7) * np.exp(-tt * 6)), 0.3); d = 0.7; t = T(d); F.poe(0.08, np.sin(2 * np.pi * np.cumsum(linha(t, [(0, hz('A4')), (d, hz('D4'))])) / SR) * np.exp(-t * 5) * env(len(t), 0.01, 0.1), 0.35); return F.y


@p('volta', 0.52, MEDIO, r=0.2)
def _():
    F = Fita(1.0); d = 0.5; F.poe(0, nuvem(d, lambda tt, f: sino_f(f, 1500 * 2 ** (0.8 * np.sin(2 * np.pi * 3.1 * tt)), 0.45) * np.sin(np.pi * np.clip(tt / d, 0, 1))), 0.6); F.poe(0.52, tabua('madeira', 0.8, 0.95, 0.6), 0.9); F.poe(0.52, palma(1100), 0.25); F.poe(0.54, corda('A4', 0.45, 0.4), 0.2); return F.y


@p('forca-sobe', 0.02, LEVE + 1, 2, r=0.2)
def _():
    F = Fita(0.6)
    for i, n in enumerate(('D5', 'A5')): F.poe(0.01 + 0.06 * i, sininho(hz(n), 0.5, 0.35, 0.5, [1, 2.0, 2.76]), 0.5)
    F.poe(0.01, tabua('madeira', 0.4, 0.7, 0.5), 0.35); return F.y


@p('forca-desce', 0.02, LEVE + 1, 2, r=0.2)
def _():
    F = Fita(0.65)
    for i, n in enumerate(('A4', 'D4')): F.poe(0.01 + 0.075 * i, corda(n, 0.5, 0.3, 0.6), 0.55)
    F.poe(0.01, tampo(0.4, 0.2, 0.4), 0.35); return F.y


@p('submundo', 0.35, MEDIO)
def _():
    F = Fita(1.7); F.poe(0, sopro(0.9, [(0, 700), (0.9, 170)], 0.8, [(0, 0), (0.3, 1), (0.9, 0)]), 0.8); F.poe(0.35, tabua('pedra', 0.5, 2.0), 0.4); F.poe(0.35, tampo(0.8, 0.5, 1.3), 0.6); F.poe(0.3, trilha.coro(hz('D3'), 1.2, 'u', 4), 0.35); return F.y


@p('descobre', 0.18, MEDIO)
def _():
    F = Fita(1.2); F.poe(0, sopro(0.3, [(0, 600), (0.3, 2400)], 0.6, [(0, 0), (0.15, 1), (0.3, 0)]), 0.5)
    for i, n in enumerate(('E5', 'A5', 'D6')): F.poe(0.16 + 0.06 * i, sininho(hz(n), 0.8, 0.6, 0.45), 0.35)
    return F.y


@p('explode', 0.02, GRANDE, p=0.5)
def _():
    F = Fita(1.8); F.poe(0.02, pesa(soma(tampo(1.6, 0.9, 1.4), baque(50, 110, 0.7)), 2.8), 1.3); F.poe(0.02, estalo(0.012, 500, 9000), 0.9); F.poe(0.02, nuvem(1.6, lambda tt, f: sino_f(f, 1500 * np.exp(-tt * 1.6) + 200, 1.1) * np.exp(-tt * 3.4)), 0.9); F.poe(0.1, cacos('pedra', 14, 1.4, 0.2, 0.12), 0.25); return F.y


# ------------------------------------------------------------ os milagres: um por povo, dois segundos e meio de festa
def milagre(povo, c): return som('milagre-' + povo, 'poderes', 1, GRANDE + 1, c, 0.32, 0.65, 2.2)


@milagre('romano', 0.72)
def _():
    # O Triunfo: a multidão se levanta, os tambores marcham, as trompas anunciam
    F = Fita(3.1)
    for t, g in ((0, 0.7), (0.24, 0.5), (0.36, 0.5), (0.48, 0.75)): F.poe(t, pesa(pele(92, 0.5, 0.3, 0.5), 2), g)
    for i, (n, t, d) in enumerate((('A3', 0.0, 0.22), ('D4', 0.24, 0.22), ('A4', 0.48, 0.22), ('D5', 0.72, 1.6))): F.poe(t, trilha.trompa(hz(n), d, 1.0), 0.55)
    for n, g in (('D4', 0.42), ('F#4', 0.0), ('A4', 0.40), ('D3', 0.4)): F.poe(0.72, trilha.trompa(hz(n), 1.6, 0.8), g)
    F.poe(0.72, pesa(tampo(1.5, 0.9, 1.3), 2.4), 0.9); F.poe(0.72, multidao(2.1, 14, 'a'), 0.5); return F.y


def multidao(d, n, vogal='a', sobe=1.25, amp=None):
    """muita gente que grita de alegria: cada um entra a seu tempo, na sua altura."""
    F = Fita(d + 0.1)
    for k in range(n): m, f = pessoa(); q = u(0.45, 0.8) * d; t0 = Sorte.r.exponential(0.12) * d * 0.5; F.poe(t0, voz(q, [(0, f * 1.05), (q * 0.25, f * sobe * u(1.1, 1.5)), (q, f * u(0.9, 1.1))], vogal, 0.35, m, [(0, 0), (q * 0.15, 1), (q * 0.5, 0.7), (q, 0)], 0.02, 0.9), u(0.12, 0.28))
    n = len(F.y); F.y += nuvem(n / SR + 0.001, lambda tt, f: (sino_f(f, 900, 0.8) + 0.4 * sino_f(f, 2300, 0.6)) * np.exp(-tt * 1.6) * np.minimum(1, tt * 7))[:n] * 0.30; return F.y


@milagre('grego', 0.80)
def _():
    # O Oráculo: o vapor sobe da fenda, a voz que não é de gente, a lira responde
    F = Fita(3.1); F.poe(0, nuvem(2.6, lambda tt, f: (sino_f(f, 3200, 1.0) * 0.7 + sino_f(f, 700, 0.9)) * linha(tt[0], [(0, 0), (0.7, 1), (2.6, 0)])[None, :]), 0.55)
    for n, g in (('D3', 0.5), ('A3', 0.4), ('E4', 0.35)): F.poe(0.2, trilha.coro(hz(n), 2.4, 'u', 5) * linha(T(2.4), [(0, 0), (0.6, 1), (2.4, 0.3)]), g)
    for i, n in enumerate(('E5', 'D5', 'A4', 'E5', 'A5')): F.poe(0.80 + 0.13 * i, corda(n, 1.6, 0.6, 1.2), 0.45)
    F.poe(0.8, arco_metal(hz('E6'), 1.6, 0.2, (1, 2.0)), 0.12); return eco(F.y, 1.5, 0.3, 0.6, 0.1)


@milagre('egipcio', 0.78)
def _():
    # O Livro da Volta: o sistro, a barca na noite, a porta de pedra que se abre para quem volta
    F = Fita(3.1)
    for t, g in ((0, 0.7), (0.26, 0.8), (0.52, 1.0)): F.poe(t, trilha.sistro(0.5), g * 0.6); F.poe(t, corda('D3', 0.9, 0.35, 1.2, 0.3), 0.4)
    F.poe(0.15, atrito(0.62, 'pedra', [(0, 0), (0.2, 1), (0.55, 0.8), (0.62, 0)], 26), 0.35); F.poe(0.78, pesa(tampo(1.3, 0.8, 1.3), 2.2), 0.8); F.poe(0.78, tabua('pedra', 0.8, 3.0), 0.5)
    for i, (n, d) in enumerate((('A4', 0.3), ('Bb4', 0.2), ('A4', 0.25), ('D5', 1.4))): F.poe(0.80 + (0, 0.28, 0.46, 0.70)[i], trilha.flauta(hz(n), d, -0.8, 0.12, 0.009), 0.55)
    for n in ('D3', 'A3', 'D4'): F.poe(0.8, trilha.coro(hz(n), 2.0, 'o', 5), 0.42)
    return F.y


@milagre('nordico', 0.90)
def _():
    # O Crepúsculo: a trompa do guarda ao longe, o lobo, o martelo no gelo
    F = Fita(3.3); F.poe(0, trilha.concha(hz('D3'), 1.6), 0.75); F.poe(0.05, trilha.trompa(hz('D3'), 1.5, 0.5), 0.45); F.poe(0, trilha.vento(3.2, 1.0), 0.5)
    t = 1.6; F.poe(0.35, voz(t, [(0, 260), (0.35, 520), (1.0, 545), (1.6, 380)], 'uo', 0.1, True, [(0, 0), (0.3, 1), (1.0, 0.8), (1.6, 0)], 0.004, 0.2), 0.32)
    c = 0.90; F.poe(c, pesa(soma(tampo(1.6, 1.0, 1.4), baque(48, 90, 0.8)), 2.7), 1.25); F.poe(c, modos(1550, PLACA, 0.7, 1.2, 0.95, 0.03, 0.5), 0.30); F.poe(c + 0.02, cacos('vidro', 12, 1.2, 0.2, 0.05), 0.3)
    for n, g in (('D3', 0.5), ('A3', 0.45), ('D4', 0.35)): F.poe(c, trilha.arco(hz(n), 1.8, 1, 0.05), g * 0.7)
    return F.y


@milagre('asteca', 0.84)
def _():
    # O Quinto Sol: os tambores de pele e de madeira, a concha, o fogo que levanta o sol
    F = Fita(3.1)
    for k, t in enumerate(np.arange(0, 0.80, 0.105)): F.poe(t, trilha.madeira(hz('D4') if k % 3 else hz('A3'), 0.4), 0.45 + 0.05 * k); F.poe(t, pele(82 + 5 * k, 0.4, 0.22, 0.4), 0.35 + 0.06 * k)
    F.poe(0.3, trilha.concha(hz('A3'), 2.2), 0.6); F.poe(0.84, pesa(soma(tampo(1.5, 0.9, 1.3), baque(58, 90)), 2.6), 1.1); F.poe(0.80, sopro(1.0, [(0, 300), (0.12, 1700), (1.0, 600)], 1.0, [(0, 0), (0.08, 1), (1.0, 0)]), 0.8); F.poe(0.84, chama_de_fogo(2.0, 1.1, 34, [(0, 1), (2.0, 0)]), 0.6)
    for k in range(10): F.poe(0.9 + 0.12 * k, trilha.chocalho(0.14), 0.30 * 0.9 ** k)
    for i, n in enumerate(('D5', 'A5')): F.poe(0.95 + 0.2 * i, trilha.flauta(hz(n), 1.2, -1.4, 0.18), 0.32)
    return F.y


@milagre('classico', 0.80)
def _():
    # As Tábuas do Destino: o cunho entra na argila, sinal por sinal, e o que estava escrito muda
    F = Fita(3.0)
    for k in range(9): F.poe(0.0 + 0.078 * k + u(0, 0.012), modos(u(420, 560), [1, 2.2, 3.7], 0.05, 0.15, 0.45), 0.55); F.poe(0.0 + 0.078 * k, estalo(0.003, 700, 4500), 0.22)
    F.poe(0.80, pesa(tampo(1.3, 0.8, 1.2), 2.2), 0.8); F.poe(0.80, gongo(hz('D3'), 2.0, 0.06), 0.8)
    for i, n in enumerate(('D3', 'A3', 'D4', 'F#4', 'G#4', 'A4')): F.poe(0.82 + 0.07 * i, trilha.corda(hz(n), 1.9, 0.55, 1.3, 0.12, 0.5), 0.42)
    F.poe(1.2, trilha.flauta(hz('A4'), 1.5, -0.5, 0.09), 0.35); F.poe(1.2, trilha.flauta(hz('E5'), 1.5, -0.5, 0.09), 0.22); return F.y
