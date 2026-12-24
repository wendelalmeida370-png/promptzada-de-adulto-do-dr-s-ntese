# ============================================================
#  A bancada da música: a fita que dá a volta em si mesma (o fim de uma nota cai no
#  começo: por isso o laço não tem emenda), as vozes que cantam frases inteiras
#  (o sopro, a palheta, o arco, a trompa, o órgão, o murmúrio), as cordas, os tambores,
#  e a festa de quem vence.
#  Tudo tem ré por raiz, como os sons dos efeitos: uma coisa cai em cima da outra sem brigar.
# ============================================================
import re
import numpy as np
from scipy.signal import lfilter
import som_kit as K
from som_kit import Sorte, u, ruido, banda, env, linha, semeia, modos, estalo, pele, sininho, Fita, tampo, tabua, soma, baque, pesa, hz
import trilha


def taxa(sr):
    """a música é feita a 32 mil (o telefone não ouve a diferença, e o arquivo é um terço menor); os efeitos, a 44 100."""
    K.SR = sr; trilha.SR = sr


def T(d): return np.arange(int(d * K.SR)) / K.SR


def notas(s):
    """'D4:1 F4:.5* r:1 A4+D5:2' → [(tempo, duração, [notas], sinais)], em tempos. Sinais: ' curta · ~ escorrega da anterior · * apojatura · ! acento · ^ trinado"""
    l = []; t = 0.0
    for q in s.replace('|', ' ').split():
        n, d = q.split(':'); f = ''.join(c for c in d if c in "'~*!^"); d = float(re.sub(r"['~*!^]", '', d))
        if n != 'r': l.append((t, d, n.split('+'), f))
        t += d
    return l


def dura(s): return sum(float(re.sub(r"['~*!^]", '', q.split(':')[1])) for q in s.replace('|', ' ').split())


# ------------------------------ as vozes que cantam ------------------------------
# cai: quanto as notas de cima somem; fala: a boca ou o corpo (Hz, força, largura em oitavas); impar: tubo fechado; sopra: o ar; abre: mais força, mais brilho
VOZES = {
    'ney': dict(n=9, cai=1.55, fala=((700, 0.6, 1.0), (1700, 0.35, 0.8)), sopra=0.22, abre=0.5, vib=0.0075, vf=4.7, desce=0.8, ataque=0.055, solta=0.10),
    'osso': dict(n=7, cai=2.0, fala=((1200, 0.5, 1.0),), sopra=0.20, abre=0.4, vib=0.004, vf=5.2, desce=0.5, ataque=0.035, solta=0.07),
    'ocarina': dict(n=5, cai=2.5, fala=((900, 0.3, 1.2),), sopra=0.13, abre=0.3, vib=0.0035, vf=4.4, desce=1.0, ataque=0.045, solta=0.08),
    'syrinx': dict(n=8, cai=1.9, fala=((1000, 0.3, 1.0),), sopra=0.10, abre=0.4, vib=0.002, vf=4.5, desce=0.35, ataque=0.03, solta=0.12, impar=0.35),
    'aulos': dict(n=26, cai=0.55, fala=((820, 1.0, 0.55), (1550, 0.75, 0.45), (2900, 0.35, 0.4)), sopra=0.05, abre=0.9, vib=0.005, vf=5.6, desce=0.4, ataque=0.03, solta=0.05, par=1.0035),
    'prata': dict(n=22, cai=0.75, fala=((620, 0.9, 0.7), (1300, 0.55, 0.5), (2600, 0.25, 0.4)), sopra=0.07, abre=0.8, vib=0.004, vf=5.0, desce=0.3, ataque=0.04, solta=0.06, par=1.0024),
    'arco': dict(n=30, cai=0.85, fala=((300, 0.8, 0.6), (720, 0.7, 0.5), (1450, 0.55, 0.5), (2700, 0.3, 0.45)), sopra=0.16, abre=0.7, vib=0.0045, vf=4.6, desce=0.25, ataque=0.05, solta=0.06, par=1.0028, rasga=1),
    'trompa': dict(n=18, cai=0.95, fala=((420, 0.6, 1.0), (950, 0.5, 0.8)), sopra=0.03, abre=2.6, vib=0.0022, vf=4.4, desce=0.3, ataque=0.07, solta=0.12),
    'orgao': dict(n=10, cai=1.5, fala=((600, 0.3, 1.4), (1800, 0.35, 0.7)), sopra=0.06, abre=0.0, vib=0.0, vf=5, desce=0.05, ataque=0.022, solta=0.05, par=1.0016, impar=0.6),
    'murmurio': dict(n=20, cai=0.9, fala=((300, 1.0, 0.45), (640, 0.4, 0.4), (2300, 0.08, 0.3)), sopra=0.06, abre=0.6, vib=0.006, vf=5.0, desce=0.5, ataque=0.16, solta=0.22, gente=4),
    'cantar': dict(n=24, cai=0.75, fala=((640, 1.0, 0.35), (1080, 0.55, 0.3), (2500, 0.22, 0.25)), sopra=0.05, abre=0.7, vib=0.007, vf=5.3, desce=0.7, ataque=0.14, solta=0.24, gente=5),
    'vidro': dict(n=5, cai=2.2, fala=((900, 0.2, 1.5),), sopra=0.04, abre=0.2, vib=0.0025, vf=3.1, desce=0.0, ataque=0.30, solta=0.7, par=1.0022),
}


def canta(ev, nome, oit=0, liga=0.92, desafina=0.0):
    """uma frase inteira numa respiração só. ev: [(t s, d s, f Hz, força, sinais)] em ordem → som. As notas ligadas escorregam umas nas outras; a força muda a cor, não só a altura."""
    v = VOZES[nome]; sr = K.SR; fim = max(t + d for t, d, *_ in ev) + v['solta'] * 3 + 0.05; n = int(fim * sr); lf = np.zeros(n); am = np.zeros(n); vb = np.zeros(n); acento = np.zeros(n); ant = None
    ini = np.log2(ev[0][2]); lf[:] = ini
    for j, (t, d, f, g, s) in enumerate(ev):
        lig = ant is not None and t - ant[0] < 0.03; dn = d * (0.45 if "'" in s else 1.0 if j + 1 < len(ev) and ev[j + 1][0] - (t + d) < 0.02 and liga > 0.95 else liga); a, b = int(t * sr), min(n, int((t + dn) * sr)); q = np.arange(b - a) / sr; L = np.log2(f)
        if '~' in s and ant: desvio = (ant[1] - L) * (0.5 + 0.5 * np.cos(np.pi * np.minimum(1, q / min(0.16, d * 0.5))))
        elif lig: desvio = (ant[1] - L) * np.exp(-q / 0.013)
        else: desvio = -v['desce'] / 12 * np.exp(-q / 0.030)
        if '*' in s: desvio = desvio + (2.0 / 12) * (q < 0.055) * (q > 0.004)
        if '^' in s: desvio = desvio + (2.0 / 12) * (np.sin(2 * np.pi * 8.2 * q) > 0) * (q < d * 0.7)
        lf[a:] = L; lf[a:b] += desvio; vb[a:b] = np.clip((q - 0.16) / 0.30, 0, 1)
        e = np.minimum(1, q / v['ataque']); r = np.minimum(1, (len(q) / sr - q) / min(v['solta'], d * 0.45)); forma = 0.90 + 0.10 * np.sin(np.pi * np.clip(q / max(d, 0.05), 0, 1)); golpe = 1 + (0.35 if '!' in s else 0.12) * np.exp(-q / 0.05)
        am[a:b] = np.maximum(am[a:b], g * np.sin(np.pi / 2 * e) * np.sin(np.pi / 2 * np.clip(r, 0, 1)) * forma * golpe); ant = (t + d, L)
    am = lfilter([1 - np.exp(-1 / (0.006 * sr))], [1, -np.exp(-1 / (0.006 * sr))], am); lf = lfilter([1 - np.exp(-1 / (0.004 * sr))], [1, -np.exp(-1 / (0.004 * sr))], lf - lf[0]) + lf[0]
    y = np.zeros(n); tt = np.arange(n) / sr; q = v.get('gente', 0); copias = [(1 + Sorte.r.normal(0, 0.0032), Sorte.r.uniform(-0.02, 0.03)) for _ in range(q)] if q else ([(1.0, 0), (v['par'], 0)] if 'par' in v else [(1.0, 0)])
    fala = v['fala']; mx = max(1e-6, am.max())
    for m, atr in copias:
        treme = np.interp(np.arange(n), np.linspace(0, n, max(4, int(fim * 7))), Sorte.r.normal(0, 1, max(4, int(fim * 7)))); f0 = 2 ** (lf + oit) * m * (1 + desafina) * (1 + v['vib'] * vb * np.sin(2 * np.pi * v['vf'] * (1 + (0.1 * Sorte.r.normal() if q else 0)) * tt + u(0, 6)) + 0.0011 * treme)
        ph = 2 * np.pi * np.cumsum(f0) / sr + u(0, 6); A = np.roll(am, int(atr * sr)) if atr else am; x = np.zeros(n); rel = A / mx
        for k in range(1, v['n'] + 1):
            fk = f0 * k
            if fk.min() > sr * 0.45: break
            w = k ** -v['cai'] * (v['impar'] if 'impar' in v and k % 2 == 0 else 1.0); boca = 0.10 + sum(g * np.exp(-0.5 * (np.log2(fk / c) / l) ** 2) for c, g, l in fala)
            x += w * boca * np.clip(1 - (fk - sr * 0.40) / (sr * 0.05), 0, 1) * (rel ** (v['abre'] * np.log2(k + 1) * 0.5) if v['abre'] else 1) * np.sin(k * ph + 0.6 * k)
        nz = banda(ruido(n), None, 55, 1) * 9; x += v['sopra'] * nz * (np.sin(ph) + 0.6 * np.sin(2 * ph)) * 0.8; y += x * A / len(copias) ** 0.6
        if v.get('rasga'): y += 0.05 * banda(ruido(n), 900, 5200, 1) * A * (0.55 + 0.45 * np.sin(ph))
    y += v['sopra'] * 0.10 * banda(ruido(n), 1500, 7000, 1) * am; return y * env(n, 0.003, 0.02) * 0.6


# ------------------------------ as cordas, as peles, os bronzes ------------------------------
_guarda = {}


def dedilha(f, d, brilho=0.5, vida=1.0, ponto=0.18, zumbe=0.0):
    """uma corda dedilhada; três dedos guardados de cada nota, para não soar a mesma duas vezes."""
    k = (round(f, 2), round(d, 2), brilho, vida, ponto, zumbe, K.SR, Sorte.r.integers(0, 3))
    if k not in _guarda: _guarda[k] = trilha.corda(f, d, float(np.clip(brilho * u(0.88, 1.12), 0.05, 0.98)), vida, ponto, zumbe)
    return _guarda[k]


def crotalo(f=2900, d=1.0): return modos(f, [1, 1.52, 2.03, 2.74, 3.31], 0.85, d, 0.92, 0.004, 0.4, 0.35) * 0.6
def claque(f=1050): return modos(f, [1, 1.73, 2.6, 3.9], 0.045, 0.12, 0.8, 0.03) + 0.5 * np.pad(estalo(0.0016, 1500, 7000), (0, max(0, int(0.12 * K.SR) - len(estalo(0.0016, 1500, 7000)))))[: int(0.12 * K.SR)]


def dum(f=88, g=1.0): return pesa(pele(f * u(0.985, 1.015), 0.8, 0.45, 0.35, 0.22, 0.25), 1.5) * g
def tek(f=230, g=1.0): return pele(f * u(0.97, 1.03), 0.22, 0.09, 0.85, 0.08, 0.8) * g
def ka(f=310, g=1.0): return pele(f * u(0.97, 1.03), 0.14, 0.05, 0.9, 0.05, 0.6) * g


def berimbau_de_boca(f, d, abre):
    """a harpa de boca do norte: uma língua de ferro numa nota só, e a boca que muda de forma: uau, uou."""
    t = T(d); y = np.zeros(len(t)); c = np.exp(linha(t, [(a, np.log(b)) for a, b in abre])); e = np.exp(-t * 3.6 / d) * env(len(t), 0.002, 0.04)
    for k in range(1, 38): y += k ** -0.35 * (0.10 + np.exp(-0.5 * (np.log2(f * k / c) / 0.30) ** 2)) * np.sin(2 * np.pi * f * k * t + 0.5 * k * k) * (f * k < K.SR * 0.42)
    return (y / 4 + banda(ruido(len(t)), 1500, 5000, 1) * np.exp(-t * 60) * 0.4) * e


# ------------------------------ a fita que dá a volta ------------------------------
def iguala(y, alvo=0.150):
    """cada voz à mesma altura de ouvido (acima de 260 Hz, só enquanto soa): o osso não some, o oboé não grita."""
    x = banda(y, 260, 6000, 1); q = max(1, len(x) // int(0.05 * K.SR)); m = (x[: len(x) // q * q].reshape(q, -1) ** 2).mean(1); m = m[m > m.max() * 0.05]; return y * alvo / np.sqrt(m.mean() + 1e-12)


MEDIDAS = []


class Obra:
    """uma música de n tempos de b segundos que acaba onde começa. balanco: a respiração do andamento, que se repete a cada `volta` tempos."""
    def __init__(s, tempos, b, volta=None, balanco=0.0, semente=1):
        semeia(semente); trilha.SR = K.SR; s.b = b; s.tempos = tempos; s.L = int(round(tempos * b * K.SR)); s.volta = volta or tempos; s.bal = balanco; s.pistas = {}; s.jeito = {}

    def t(s, tempo): return tempo * s.b + s.bal * s.b * np.sin(2 * np.pi * tempo / s.volta)

    def pista(s, nome, g=1.0, sala=0.25, eq=(), lado=0.0, corta=None):
        """corta: (grave, agudo) em Hz; eq: [(Hz, dB, oitavas)]"""
        s.pistas[nome] = np.zeros((s.L, 2)); s.jeito[nome] = dict(g=g, sala=sala, eq=eq, lado=lado, corta=corta); return nome

    def poe(s, pista, tempo, y, g=1.0, lado=None, solto=0.006, seg=0.0):
        """solto: a mão de gente (s)"""
        i = int(round((s.t(tempo) + seg + (np.clip(Sorte.r.normal(0, solto), -2.2 * solto, 2.2 * solto) if solto else 0)) * K.SR)); p = s.jeito[pista]['lado'] if lado is None else lado; a = (p + 1) * np.pi / 4; b = s.pistas[pista]; k = 0
        while k < len(y): j = (i + k) % s.L; m = min(len(y) - k, s.L - j); b[j:j + m, 0] += y[k:k + m] * g * np.cos(a) * 1.3; b[j:j + m, 1] += y[k:k + m] * g * np.sin(a) * 1.3; k += m

    def frase(s, pista, em, texto, voz, g=1.0, oit=0, liga=0.92, lado=None, atraso=0.0, respira=8.0, desafina=0.0, dobra=None):
        """uma melodia escrita, cantada por uma voz: a força sobe no meio de cada respiração (respira: de quantos em quantos tempos)."""
        ev = []; l = notas(texto); t0 = s.t(em)
        for t, d, ns, f in l:
            q = (t % respira) / respira; forca = (0.72 + 0.28 * np.sin(np.pi * min(1, q * 1.15))) * (1.0 + (0.06 if abs(t - round(t)) < 0.01 else -0.04)) * u(0.94, 1.06); a = s.t(em + t) - t0 + (Sorte.r.normal(0, 0.007) if t else 0)
            fr = hz(ns[0]) if dobra is None else dobra(ns[0]); ev.append((max(0, a), s.t(em + t + d) - s.t(em + t), fr, forca, f))
        ev = [(a, (ev[i + 1][0] - a if i + 1 < len(ev) and abs(l[i + 1][0] - l[i][0] - l[i][1]) < 1e-6 else d), fr, q, f) for i, (a, d, fr, q, f) in enumerate(ev)]
        s.poe(pista, em, iguala(canta(ev, voz, oit, liga, desafina)), g, lado, 0, atraso)

    def dedos(s, pista, em, texto, g=1.0, oit=0, soa=2.2, brilho=0.5, vida=1.0, ponto=0.18, zumbe=0.0, solto=0.007, arpejo=0.013, lado=None, forte=None):
        """cordas: cada nota do texto (ou acorde, com +), que soa além da sua duração."""
        for t, d, ns, f in notas(texto):
            a = 1.0 if t % 1 < 0.01 else 0.82; a *= forte(t) if forte else 1; a *= 1.25 if '!' in f else 1
            for i, n in enumerate(ns): s.poe(pista, em + t, dedilha(hz(n) * 2 ** oit, max(0.25, min(soa, 0.35 if "'" in f else soa)), brilho, vida * (0.4 if "'" in f else 1), ponto, zumbe), g * a * u(0.86, 1.08), lado, solto, i * arpejo)

    def toques(s, pista, em, desenho, sons, passo, g=1.0, solto=0.005):
        """o tambor escrito em letras: 'D.t.k.' — cada letra um som do dicionário, o maiúsculo mais forte; passo em tempos."""
        for i, c in enumerate(desenho.replace(' ', '').replace('|', '')):
            if c in '.-': continue
            fn = sons.get(c) or sons[c.lower()]; f = 1.0 if c.isupper() else 0.62; s.poe(pista, em + i * passo, fn(), g * f * u(0.82, 1.08), None, solto)

    # ------------------------------ o fecho ------------------------------
    def _filtra(s, x, jeito):
        f = np.fft.rfftfreq(s.L, 1 / K.SR); h = np.ones(len(f)); q = np.maximum(f, 1)
        for c, db, l in jeito['eq']: h *= 10 ** (db / 20 * np.exp(-0.5 * (np.log2(q / c) / l) ** 2))
        if jeito['corta']:
            a, b = jeito['corta']
            if a: h *= 1 / np.sqrt(1 + (a / q) ** 4)
            if b: h *= 1 / np.sqrt(1 + (q / b) ** 4)
        return np.fft.irfft(np.fft.rfft(x, axis=0) * h[:, None], s.L, axis=0)

    def sala(s, x, rt, brilho=0.5):
        n = min(s.L, int(rt * 1.2 * K.SR)); t = np.arange(n) / K.SR; out = np.zeros_like(x)
        for c in range(2):
            r = np.zeros(n); q = ruido(n)
            for a, b, k in ((70, 350, 0.9), (350, 1300, 1.0), (1300, 4000, 0.45 + 0.45 * brilho), (4000, 10000, 0.18 + 0.4 * brilho)): r += banda(q, a, b, 1) * np.exp(-6.9 * t / (rt * k))
            r *= np.minimum(1, t / 0.022) ** 1.3
            for d, g in ((0.0083, 0.9), (0.0137, 0.7), (0.0211, 0.6), (0.031, 0.45), (0.045, 0.3)): r[int((d + 0.0021 * c) * K.SR)] += g * 2.6
            r /= np.sqrt((r ** 2).sum()); out[:, c] = np.fft.irfft(np.fft.rfft(x[:, c]) * np.fft.rfft(r, s.L), s.L)
        return out

    def mistura(s, rt=1.0, brilho=0.5, molhado=0.55, forca=0.115, aperto=0.22, eq=()):
        """as pistas juntas, a sala em volta (que também dá a volta), a força igualada; → (L, 2)"""
        seco = np.zeros((s.L, 2)); env_ = np.zeros((s.L, 2)); s.medida = {}
        for n, x in s.pistas.items():
            j = s.jeito[n]; y = s._filtra(x, j) * j['g']; s.medida[n] = 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9); seco += y; env_ += y * j['sala']
        MEDIDAS.append({k: round(v, 1) for k, v in s.medida.items()}); y = seco + s.sala(env_, rt, brilho) * molhado; y = s._filtra(y, dict(eq=((120, -4.5, 0.9), (2600, 1.6, 1.1)) + tuple(eq), corta=(48, 14500)))
        # (o aperto suave, dado três vezes a volta para não ter começo)
        z = np.concatenate([y, y]); r = np.sqrt(lfilter([1 - np.exp(-1 / (0.15 * K.SR))], [1, -np.exp(-1 / (0.15 * K.SR))], (z ** 2).mean(1)) + 1e-10)[s.L:]; al = np.sqrt((y ** 2).mean()); y *= np.clip((al / np.maximum(r, al * 0.15)) ** aperto, 0.5, 1.7)[:, None]
        y *= forca / np.sqrt((y ** 2).mean()); return limita(y, 0.90, True)


def limita(y, teto=0.9, volta=False, solta=0.09):
    """o teto: olha um pouco adiante, abaixa antes do pico e volta devagar; nada estala."""
    sr = K.SR; x = np.abs(y).max(1) if y.ndim == 2 else np.abs(y); n = len(x); z = np.concatenate([x] * 3) if volta else x; q = max(1, int(0.004 * sr)); from_ = np.maximum(1.0, z / teto)
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    m = maximum_filter1d(from_, 2 * q + 1); a = np.exp(-1 / (solta * sr)); bl = 32; k = m[: len(m) // bl * bl].reshape(-1, bl).max(1); g = np.empty(len(k)); p = 1.0; ab = a ** bl
    for i, v in enumerate(k): p = v if v > p else max(v, 1 + (p - 1) * ab); g[i] = p
    G = np.interp(np.arange(len(m)), np.arange(len(k)) * bl + bl / 2, g); G = np.maximum(G, m); G = uniform_filter1d(G, q); G = G[n:2 * n] if volta else G; return np.clip(y / (G[:, None] if y.ndim == 2 else G), -teto * 1.05, teto * 1.05)


# ------------------------------ a festa de quem vence: a frase do tema, na mão de cada povo ------------------------------
# (o tema das Tabuletas começa com um passo pontuado que sobe: ré-fá-LÁ; a festa o canta depressa, sobe até o ré de cima, e brinca no fim)
ESC = {'romano': 'D E F# G A B C#', 'grego': 'D E F# G A B C#', 'egipcio': 'D Eb F# G A Bb C#', 'nordico': 'D E F# G A B C', 'asteca': 'D E F# A A B C#', 'classico': 'D E F# G# A B C#', 'formigas': 'D E F# G# A B C#'}


def fanfarra(p):
    taxa(44100); e = ESC[p].split(); b = 0.43; F = Fita(5.6); nota = lambda g, o=4: hz(e[(g - 1) % 7] + str(o + (g - 1) // 7)); t0 = 0.02
    mel = [(0, .75, 1), (.75, .25, 3), (1, 1, 5), (2, .75, 3), (2.75, .25, 5), (3, 1, 8), (4, .5, 6), (4.5, .5, 7), (5, .5, 8), (5.5, .5, 9), (6, 2.4, 10)]; fim = 6; tag = 9.0
    voz = {'romano': 'trompa', 'grego': 'aulos', 'egipcio': 'ney', 'nordico': 'arco', 'asteca': 'ocarina', 'classico': 'prata', 'formigas': 'vidro'}[p]; oit = {'romano': 0, 'grego': 0, 'egipcio': 0, 'nordico': 0, 'asteca': 1, 'classico': 0, 'formigas': 1}[p]
    ev = [(t * b, d * b, nota(g), 1.0 if t == int(t) else 0.8, "!" if t in (1, 3, 6) else '') for t, d, g in mel]; F.poe(t0, canta(ev, voz, oit, 0.9), 0.85)
    ev2 = [(t * b, d * b, nota({1: 1, 3: 1, 5: 3, 8: 5, 6: 4, 7: 5, 9: 7, 10: 8}[g], 4), f, s) for (t, d, g), (_, _, _, f, s) in zip(mel, ev)]; F.poe(t0 + 0.008, canta(ev2, voz if p != 'egipcio' else 'osso', oit, 0.9), 0.45)
    # os acordes: um, quatro, cinco, um — e a brincadeira do fim: dois toques secos, depois de todos
    for t, ac, d in ((0, 'D3 A3 D4', 2.6), (2, 'G3 B3 D4', 1.6), (4, 'A3 C#4 E4', 1.4), (6, 'D3 A3 D4 F#4 A4', 3.0), (tag, 'A3 D4 F#4', 0.3), (tag + 0.5, 'D3 D4 A4 D5', 1.6)):
        for i, n in enumerate(ac.split()): F.poe(t0 + t * b + i * 0.012, dedilha(hz(n), d, 0.6, 1.0 if d > 1 else 0.4, 0.18, 0.4 if p == 'classico' else 0), 0.33)
    baixo = {'romano': 'trompa', 'nordico': 'trompa', 'classico': 'cantar', 'egipcio': 'cantar', 'grego': 'cantar', 'asteca': 'cantar', 'formigas': 'murmurio'}[p]
    for n in ('D3', 'A3', 'F#4'): F.poe(t0 + 6 * b, canta([(0, 2.6 * b, hz(n), 1.0, '')], baixo), 0.34)
    D, k = lambda g=1: soma(pele(86, 0.7, 0.4, 0.4), tampo(0.6, 0.4)) * g, {'romano': lambda: tek(250), 'grego': lambda: tek(260), 'egipcio': lambda: soma(tek(280), trilha.sistro(0.3) * 0.5), 'nordico': lambda: tek(180), 'asteca': lambda: soma(trilha.madeira(hz('D4'), 0.4), trilha.chocalho(0.1) * 0.4), 'classico': lambda: tek(240), 'formigas': lambda: estalo(0.002, 2500, 9000)}[p]
    for t, g in ((0, .8), (1, .9), (2, .8), (3, .95), (4, .7), (5, .8), (6, 1.3), (tag, .8), (tag + .5, 1.25)): F.poe(t0 + t * b, D(g), 0.6)
    for t, g in ((.5, .5), (.75, .6), (1.5, .6), (2.5, .5), (2.75, .6), (3.5, .6), (4.25, .4), (4.5, .55), (4.75, .5), (5, .6), (5.25, .6), (5.5, .7), (5.75, .8), (6.5, .5), (7, .6), (7.5, .55), (8, .65), (8.25, .45), (8.5, .7), (tag, .8), (tag + .5, .9)): F.poe(t0 + t * b, k(), g * 0.55)
    F.poe(t0 + 6 * b, crotalo(2350, 1.6), 0.30); F.poe(t0 + (tag + .5) * b, crotalo(2350, 1.6), 0.26)
    for i, n in enumerate(('D5', 'F#5', 'A5', 'D6', 'F#6')): F.poe(t0 + 6 * b + 0.06 * i, sininho(hz(n), 1.5, 1.1, 0.5, [1, 2.0, 2.76, 5.4]), 0.15)
    F.y[int(5.0 * K.SR):] *= np.linspace(1, 0, len(F.y) - int(5.0 * K.SR)); return K.eco(F.y, 0.9, 0.22, 0.5, 0.0)


def consolo():
    """perder: a lira desce devagar pela frase do tema, e no último passo sorri (o fá sustenido): outra noite, outra partida."""
    taxa(44100); b = 0.50; F = Fita(4.6)
    for t, d, n, _f in notas('A4:.75 G4:.25 F4:1 E4:.75 C4:.25 D4:1 r:.5 A3:.5 D4:.5 F#4:2'): F.poe(0.02 + t * b * (1 + 0.012 * t), dedilha(hz(n[0]), 2.0, 0.42, 1.0), 0.6)
    for t, ac in ((0, 'D3 A3'), (2, 'C3 G3'), (3, 'D3 A3'), (5.0, 'G2 D3 B3'), (5.55, 'D3 A3')):
        for i, n in enumerate(ac.split()): F.poe(0.02 + t * b * (1 + 0.012 * t) + 0.02 * i, dedilha(hz(n), 2.6, 0.3, 1.2), 0.38)
    F.poe(0.02 + 3 * b, canta([(0, 1.6 * b, hz('A3'), 0.8, ''), (1.6 * b, 3.0 * b, hz('F#3'), 0.9, '~')], 'murmurio'), 0.30); F.poe(0.02 + 5.6 * b, canta([(0, 1.6, hz('D4'), 0.6, '')], 'ney', 0), 0.16); return K.eco(F.y * env(len(F.y), 0.002, 0.8), 1.0, 0.25, 0.4, 0.1)
