# ============================================================
#  O laboratório dos sons (as peças de que a oficina/som.py é feita): corpos que
#  vibram, a mão que os bate, o atrito, o sopro, o fogo, a água, os cacos, as vozes.
#  Tudo é conta: nenhuma gravação. As notas dos sons são todas de um acorde só
#  (ré, lá, mi, sol): assim nenhum efeito briga com a música que estiver tocando.
# ============================================================
import os
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
NOBRE = os.environ.get('TAB_NOBRE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'arte', 'nobre'))
sys.path.insert(0, os.path.join(NOBRE, '..'))
import trilha  # noqa: E402  (os instrumentos dos seis povos, do filme dos palácios)


class Sorte:
    """o acaso da oficina: cada som semeia o seu, e sai sempre igual."""
    r = np.random.default_rng(7)


def semeia(n):
    Sorte.r = np.random.default_rng(n); trilha.RNG = Sorte.r; trilha.SR = SR


def u(a, b): return float(Sorte.r.uniform(a, b))
def ruido(n): return Sorte.r.normal(0, 1, int(n))
def T(d): return np.arange(int(d * SR)) / SR
def hz(n): return trilha.hz(n)


def banda(x, a, b, ordem=2):
    if a and b: s = butter(ordem, [a, min(b, SR * 0.47)], 'bandpass', fs=SR, output='sos')
    elif a: s = butter(ordem, a, 'highpass', fs=SR, output='sos')
    else: s = butter(ordem, min(b, SR * 0.47), 'lowpass', fs=SR, output='sos')
    return sosfilt(s, x)


def env(n, a, r):
    e = np.ones(n); A = min(n, max(1, int(a * SR))); R = min(n, max(1, int(r * SR)))
    e[:A] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, A)); e[-R:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, R)); return e


def linha(t, pontos):
    """uma linha quebrada: [(tempo, valor), …] lida nos tempos t."""
    x, y = zip(*pontos); return np.interp(t, x, y)


class Fita:
    """onde os pedaços de um som se juntam: poe(tempo, pedaço, ganho)."""
    def __init__(s, d): s.y = np.zeros(int(d * SR))

    def poe(s, t, y, g=1.0):
        i = int(t * SR)
        if i < 0: y = y[-i:]; i = 0
        m = min(len(y), len(s.y) - i)
        if m > 0: s.y[i:i + m] += y[:m] * g
        return s


# ------------------------------ os corpos que vibram ------------------------------
# as notas de uma placa solta (a tabuleta), de uma barra, de um disco, de uma tigela
PLACA = [1, 1.09, 2.06, 2.35, 2.72, 3.9, 4.55, 5.1, 5.9, 6.8, 7.7, 9.1, 10.4, 12.2]
BARRA = [1, 2.76, 5.40, 8.93, 13.34]
DISCO = [1, 1.73, 2.33, 3.91, 4.11, 6.30, 6.71, 9.20]
TIGELA = [1, 2.71, 5.12, 8.0, 11.4]
PELE = [1, 1.59, 2.14, 2.30, 2.65, 2.92, 3.50, 4.06]
VASO = [1, 1.52, 2.41, 3.13, 4.36, 5.8, 7.4]


def modos(f, razoes, t60, d, duro=1.0, aspero=0.02, cai=0.6, alto=0.35, tc=None):
    """um corpo batido uma vez. t60: quanto dura a nota mais grave; cai: quanto mais depressa as agudas morrem; duro: 0 a polpa do
    dedo … 1 a pedra; tc: por quantos segundos as duas coisas se tocam (é o que decide o brilho); alto: a força das agudas."""
    t = T(d); y = np.zeros(len(t)); tc = tc or 0.0022 * max(0.0, 1 - duro) ** 1.6 + 0.00012
    for i, r in enumerate(razoes):
        fr = f * r * (1 + u(-aspero, aspero))
        if fr > SR * 0.45: continue
        w = 1 / (1 + (2 * fr * tc) ** 2) ** 1.2; a = w * (i + 1) ** -alto * u(0.6, 1); k = 6.91 / (t60 / (r ** cai)); y += a * np.sin(2 * np.pi * fr * t + u(0, 0.5)) * np.exp(-k * t)
    return y * env(len(y), 0.0004 + tc * 0.3, min(0.02, d / 3))


def estalo(d=0.006, a=900, b=9000):
    """o contato em si: um grão de ruído."""
    n = int(d * 6 * SR); return banda(ruido(n), a, b) * np.exp(-np.arange(n) / (d * SR)) * env(n, 0.0003, 0.002)


# cada material: a nota da tabuleta dele, quanto canta, a dureza, o brilho do contato
MATERIA = {'pedra': dict(f=1180, t=0.22, duro=0.86, g=1.5, cai=0.42, alto=0.30, a=1500, b=9500), 'barro': dict(f=790, t=0.115, duro=0.66, g=1.7, cai=0.55, alto=0.45, a=800, b=6500),
           'madeira': dict(f=560, t=0.085, duro=0.55, g=1.8, cai=0.62, alto=0.55, a=600, b=5200), 'vidro': dict(f=1760, t=0.62, duro=0.95, g=1.0, cai=0.50, alto=0.25, a=2500, b=12000)}


def tabua(mat, forca=1.0, tam=1.0, preso=1.0):
    """uma tabuleta batida: forca 0…1 (a mais forte, a mais brilhante); tam o tamanho; preso quanto a mão ou a mesa a abafa."""
    m = MATERIA[mat]; t = m['t'] * preso; y = modos(m['f'] / tam * u(0.97, 1.03), PLACA, t, min(1.2, t * 1.9 + 0.06), m['duro'] * (0.55 + 0.45 * forca), 0.03, m['cai'], m['alto'])
    e = estalo(0.0016 + 0.0016 * (1 - m['duro']), m['a'], m['b']) * 0.35 * forca; y[:min(len(y), len(e))] += e[:len(y)]; return y * (0.35 + 0.65 * forca) * m['g']


def tampo(forca=1.0, d=0.5, grave=1.0):
    """a mesa: um tampo grosso de carvalho sobre os pés; o que se ouve de um baque, até num telefone (as notas de 200 a 700)."""
    t = T(d); y = np.zeros(len(t))
    for f, a, q in ((74, 0.55 * grave, 0.15), (118, 0.75 * grave, 0.15), (173, 0.95, 0.14), (236, 1.0, 0.125), (318, 1.0, 0.105), (427, 0.86, 0.085), (560, 0.70, 0.068), (742, 0.50, 0.052), (1010, 0.32, 0.040), (1390, 0.18, 0.030)):
        f *= u(0.985, 1.015); y += a * np.sin(2 * np.pi * f * (t + 0.0016 * (1 - np.exp(-t * 60)))) * np.exp(-6.91 * t / (q * (1.2 + 0.8 * forca)))
    return y * env(len(y), 0.0011, 0.05) * forca / 2.4


def soma(*l):
    y = np.zeros(max(len(x) for x in l))
    for x in l: y[:len(x)] += x
    return y


def baque(f=62, cai=95, d=0.55):
    """o peso: uma nota muito grave que despenca (num fone de ouvido, sente-se; num telefone, é a saturação que a conta)."""
    t = T(d); return np.sin(2 * np.pi * np.cumsum(f + cai * np.exp(-t * 26)) / SR) * np.exp(-t * 8) * env(len(t), 0.0015, 0.1)


def quica(som, t0, n, cada, resta=0.58, cai=0.62, solto=0.12):
    """uma coisa que cai e quica: os tempos encurtam, a força cai. som(k) faz cada toque. → [(t, y, g)]"""
    l = []; t = t0; g = 1.0; p = cada
    for k in range(n): l.append((t, som(k), g)); t += p * u(1 - solto, 1 + solto); p *= resta; g *= cai
    return l


# ------------------------------ o ruído com forma ------------------------------
def nuvem(d, forma, passo=512, jan=2048):
    """ruído desenhado no tempo e na altura: forma(t, f) → a força em cada ponto (t em segundos, uma linha; f em Hz, uma coluna)."""
    n = int(d * SR); q = n // passo + 5; w = np.hanning(jan); f = np.fft.rfftfreq(jan, 1 / SR)[:, None]; tt = (np.arange(q) * passo - passo) / SR
    M = np.maximum(0, forma(np.clip(tt, 0, d)[None, :], np.maximum(f, 1.0))) * np.ones((len(f), q)); X = Sorte.r.normal(0, 1, M.shape) + 1j * Sorte.r.normal(0, 1, M.shape)
    y = np.zeros(n + jan * 3)
    q2 = np.fft.irfft(X * M, axis=0)
    for i in range(q): y[i * passo:i * passo + jan] += q2[:, i] * w
    y = y[jan // 2 + passo:jan // 2 + passo + n]; return y / (np.sqrt((y ** 2).mean()) * 4 + 1e-12)


def sino_f(f, c, larg):
    """um morro na altura c, com a largura em oitavas."""
    return np.exp(-0.5 * (np.log2(f / np.maximum(c, 20)) / larg) ** 2)


def sopro(d, fc, larg=0.6, amp=None, extra=None):
    """um vento que passa: fc e amp são pontos [(t, valor)] em segundos; larg em oitavas."""
    return nuvem(d, lambda t, f: sino_f(f, np.exp(linha(t[0], [(a, np.log(b)) for a, b in fc]))[None, :], larg) * (linha(t[0], amp)[None, :] if amp else 1) * (extra(t, f) if extra else 1)) * env(int(d * SR), 0.004, min(0.05, d / 4))


def atrito(d, mat, vel, grao=70):
    """uma tabuleta que desliza na mesa: o ruído do contato, que treme com as fibras, pela voz do material. vel: pontos da velocidade."""
    n = int(d * SR); t = T(d); v = linha(t, vel); m = MATERIA[mat]
    g = np.interp(np.arange(n), np.linspace(0, n, max(8, int(d * grao))), Sorte.r.uniform(0.25, 1, max(8, int(d * grao)))); x = ruido(n) * v ** 1.4 * g
    y = banda(x, 500, 3200, 1) * 0.6 + banda(x, 2200, 7500, 1) * 0.35 * (0.4 + m['duro']) + banda(x, m['f'] * 0.93, m['f'] * 1.08, 1) * 1.1 + banda(x, 190, 420, 1) * 0.9
    return y * env(n, 0.012, 0.03)


def chama_de_fogo(d, forca=1.0, estalos=14, amp=None):
    """o fogo: o bafo que ondula e os estalos da lenha."""
    n = int(d * SR); t = T(d); a = linha(t, amp) if amp else np.ones(n)
    y = nuvem(d, lambda tt, f: (sino_f(f, 240, 0.9) + 0.42 * sino_f(f, 900, 0.8) + 0.12 * sino_f(f, 3400, 0.8))) * a * trilha.lento(n, 9, 0.45)
    for i in Sorte.r.integers(0, n, Sorte.r.poisson(estalos * d)):
        m = min(n - i, int(u(0.003, 0.014) * SR)); c = u(1200, 4200); y[i:i + m] += np.sin(2 * np.pi * c * np.arange(m) / SR) * np.exp(-np.arange(m) / (0.0018 * SR)) * u(0.15, 0.9) * a[i] * forca
    return y


def gotas(d, n, fs=(500, 2600), amp=None, t60=(0.02, 0.09)):
    """bolhas na água: cada uma canta a sua nota, que sobe um pouco quando se fecha."""
    y = np.zeros(int(d * SR))
    for _ in range(n):
        t0 = u(0, d * 0.97); f = np.exp(u(np.log(fs[0]), np.log(fs[1]))); q = u(*t60) * (900 / f) ** 0.4; t = T(min(d - t0, q * 2.2)); a = linha(t0, amp) if amp else 1
        i = int(t0 * SR); g = np.sin(2 * np.pi * f * (t + 0.6 * t * t / max(q, 0.01) * 0.35)) * np.exp(-6.9 * t / q) * u(0.2, 1) * a * env(len(t), 0.0008, 0.003) if len(t) > 8 else np.zeros(len(t)); y[i:i + len(g)] += g
    return y


def cacos(mat, n=16, d=1.0, espalha=0.12, altura=0.16, tam=(0.25, 0.6)):
    """os cacos que caem na mesa de madeira: cada um do seu tamanho, com os seus quiques; os maiores também batem no tampo."""
    F = Fita(d)
    for k in range(n):
        s = tam[0] + (tam[1] - tam[0]) * Sorte.r.random() ** 1.8; t0 = altura * u(0.55, 1.35) + Sorte.r.exponential(espalha); g0 = s ** 0.8 * u(0.5, 1.0)
        for t, y, g in quica(lambda i: tabua(mat, u(0.45, 0.9), s, u(0.35, 0.8)), t0, int(u(2, 6)), u(0.05, 0.13), u(0.45, 0.68), u(0.42, 0.66)):
            F.poe(t, y, g * g0)
            if s > 0.47: F.poe(t, tampo(0.5, 0.14, 0.2), g * g0 * 0.22)
    return F.y


# ------------------------------ os metais, o vidro, o ouro ------------------------------
def sininho(f, d=1.2, t60=0.9, brilho=0.6, tipo=BARRA, bate=0.003):
    """um sino pequeno: dois corpos quase iguais (a nota ondula), e o toque."""
    y = modos(f, tipo, t60, d, 0.5 + 0.45 * brilho, 0.002, 0.8, 0.9) + 0.7 * modos(f * (1 + bate), tipo, t60 * 0.9, d, 0.5 + 0.45 * brilho, 0.002, 0.8, 0.9); return y / 2


def moeda(f=2350, d=0.5):
    """uma peça de ouro que bate noutra: duas notas que brigam e o toque seco."""
    y = modos(f, [1, 1.42, 2.09, 2.87, 3.6], 0.30, d, 0.95, 0.01, 0.35, 0.35) * 0.6; e = estalo(0.0012, 2500, 11000) * 0.5; y[:len(e)] += e[:len(y)]; return y


def gongo(f, d=3.0, abre=0.12):
    """um gongo de bronze: primeiro o corpo, depois o brilho se abre e morre."""
    t = T(d); y = np.zeros(len(t))
    for i in range(34):
        r = 1 + i * 0.41 + u(-0.13, 0.13); fr = f * r
        if fr > 9000: break
        a = (i + 1) ** -0.62; q = d * 0.9 / r ** 0.45; y += a * np.sin(2 * np.pi * fr * t + u(0, 6)) * np.exp(-6.9 * t / q) * (1 - np.exp(-t / (abre * (0.05 + i / 12))))
    return y * env(len(t), 0.004, 0.2) / 4


def arco_metal(f, d, sobe=0.6, razoes=(1, 2.71, 5.12), ar=0.02):
    """uma tigela esfregada na borda: a nota nasce do nada, com a respiração do arco."""
    t = T(d); y = np.zeros(len(t))
    for i, r in enumerate(razoes):
        for k in (0.9985, 1.0016): y += np.sin(2 * np.pi * f * r * k * t + u(0, 6)) * (i + 1) ** -1.7
    e = np.minimum(1, t / (d * sobe)) ** 1.8 * env(len(t), 0.02, d * (1 - sobe) * 0.95 + 0.03); return (y / 3 + banda(ruido(len(t)), f * 1.5, f * 7) * ar * 4) * e


def corda(n, d=1.6, brilho=0.55, vida=1.0, ponto=0.18): return trilha.corda(hz(n) if isinstance(n, str) else n, d, brilho, vida, ponto)


def trompa(f, d, forca=1.0):
    """a trompa com fôlego de gente: ataca, cai um pouco, e o fim se apaga em vez de parar."""
    y = trilha.trompa(f, d, forca); t = np.arange(len(y)) / SR; q = t / max(d, 0.05); return y * (0.52 + 0.55 * np.exp(-t / 0.22) + 0.10 * np.sin(np.pi * np.minimum(1, q))) * np.clip((1.04 - q) / 0.45, 0, 1) ** 0.7


def pele(f, d=0.5, t60=0.35, duro=0.4, queda=0.25, estala=0.4):
    """um tambor de mão: a pele cai de nota, o aro estala."""
    t = T(d); y = np.zeros(len(t)); fr = 1 + queda * np.exp(-t * 32)
    for i, r in enumerate(PELE): y += np.sin(2 * np.pi * f * r * np.cumsum(fr) / SR) * np.exp(-6.91 * t * r ** 0.7 / t60) * (i + 1) ** -(1.5 - duro)
    e = estalo(0.004, 500, 6000) * estala; y[:len(e)] += e[:len(y)]; return y * env(len(y), 0.0009, 0.03) / 1.6


# ------------------------------ as vozes (sem palavras) ------------------------------
VOGAL = {'a': (700, 1180, 2550, 3400), 'o': (460, 850, 2450, 3300), 'u': (330, 760, 2300, 3200), 'e': (500, 1750, 2550, 3500), 'i': (300, 2150, 2850, 3600), 'm': (260, 900, 2100, 3000)}


def voz(d, f, vogal='a', ar=0.12, mulher=False, amp=None, treme=0.012, forca=0.5):
    """uma garganta: o pulso das cordas (que treme, como o de gente), o ar, e a boca — a vogal pode mudar no caminho ('oa'). f em pontos ou número."""
    n = int(d * SR); t = T(d); f0 = linha(t, f) if isinstance(f, (list, tuple)) else np.full(n, float(f))
    j = 1 + treme * np.interp(np.arange(n), np.linspace(0, n, max(4, int(d * 24))), Sorte.r.normal(0, 1, max(4, int(d * 24)))) + 0.008 * np.sin(2 * np.pi * u(4.8, 6) * t + u(0, 6))
    ph = np.cumsum(f0 * j) / SR + u(0, 1); p = ph % 1; ab = 0.62; g = np.where(p < ab, np.sin(np.pi * p / ab) ** 2, 0); g = np.diff(g, prepend=g[0]) * SR / 700
    g = banda(g, None, 1600 + 5200 * forca, 1) + banda(ruido(n), 700, 7000, 1) * ar * (0.4 + 0.6 * (p < ab)); k = 1.16 if mulher else 1.0; y = np.zeros(n); q = len(vogal)
    for i, v in enumerate(vogal):
        w = np.ones(n) if q == 1 else np.clip(1 - np.abs(t / d * (q - 1) - i), 0, 1); c = np.zeros(n)
        for F, a, l in zip(VOGAL[v], (1.0, 1.15, 0.8, 0.5), (90, 110, 160, 220)): c += banda(g, F * k - l, F * k + l, 1) * a * (F / VOGAL[v][0]) ** 0.45
        y += c * w
    a = linha(t, amp) if amp else env(n, 0.03, 0.08); return y * a


def pessoa():
    """alguém da sala: (é mulher, a nota de falar dela)."""
    m = Sorte.r.random() < 0.45; return m, u(185, 250) if m else u(98, 150)


def palma(f=None, d=0.05):
    f = f or u(850, 2300); n = int(0.09 * SR); y = banda(ruido(n), f * 0.72, f * 1.45, 1) * np.exp(-np.arange(n) / (0.0068 * SR)) + 0.35 * banda(ruido(n), 2500, 8000, 1) * np.exp(-np.arange(n) / (0.0024 * SR)); return y * env(n, 0.0004, 0.01)


# ------------------------------ a sala e o acabamento ------------------------------
def eco(y, rt=0.8, mix=0.25, brilho=0.5, cauda=None):
    """a sala da taverna, ou o templo, à volta do som."""
    n = int(rt * 1.1 * SR); t = np.arange(n) / SR; r = np.zeros(n)
    for a, b, k in ((60, 400, 1.0), (400, 1500, 0.95), (1500, 4500, 0.4 + 0.5 * brilho), (4500, 11000, 0.15 + 0.4 * brilho)): r += banda(ruido(n), a, b, 1) * np.exp(-6.9 * t / (rt * k))
    r *= np.minimum(1, t / 0.018) ** 1.2
    for d, g in ((0.0073, 0.9), (0.0121, 0.7), (0.0187, 0.55), (0.0283, 0.42), (0.041, 0.3)): r[int(d * SR)] += g * 3
    r /= np.sqrt((r ** 2).sum()); m = len(y) + int((cauda if cauda is not None else rt * 0.8) * SR); x = np.zeros(m); x[:len(y)] = y; return x + fftconvolve(x, r)[:m] * mix


def pesa(y, k=1.6):
    """a saturação morna: o grave ganha as notas de cima, e um telefone o ouve."""
    p = np.abs(y).max() + 1e-9; return np.tanh(y / p * k) / np.tanh(k) * p


def forca_db(y, sr=SR, telefone=True):
    """quanto se ouve: o mais forte de uma janela de 125 ms, com o ouvido (o agudo pesa mais) e com o alto-falante pequeno (nada abaixo de 250)."""
    def mede(z):
        n = int(0.125 * sr); z = np.concatenate([z, np.zeros(n)]); c = np.cumsum(z ** 2); return 10 * np.log10(np.max(c[n:] - c[:-n]) / n + 1e-12)
    s = butter(1, 1500, 'highpass', fs=sr, output='sos'); w = lambda z: z * 0.75 + sosfilt(s, z) * 0.75
    cheio = mede(w(sosfilt(butter(2, 60, 'highpass', fs=sr, output='sos'), y))); tel = mede(w(sosfilt(butter(2, 260, 'highpass', fs=sr, output='sos'), y))); return max(tel, cheio - 5) if telefone else cheio


def apara(y, piso=0.0012, cauda=0.03):
    """corta o silêncio do fim e fecha macio."""
    p = np.abs(y).max() + 1e-12; k = np.nonzero(np.abs(y) > p * piso)[0]; y = y[: (k[-1] + 1 if len(k) else 1)].copy(); m = min(len(y), int(cauda * SR)); y[-m:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, m)); return y
