# ============================================================
#  The music of the film of the palaces (qa/visual/filme.js): made
#  here from nothing — strings plucked and bowed, reeds, horns,
#  drums, a choir, each a few lines of arithmetic; no recording of
#  anybody's. One root (D) under all of it, so that a people's part
#  gives way to the next's without a wrong note; each people its own
#  ladder, its own instruments, its own pulse, its first beat on the
#  first picture of its palace.
#    python arte/trilha.py CENAS.json SAIDA.wav
#  CENAS.json: { "fim": s, "cenas": [{ "povo", "t0", "t1" }], "planos":
#  [{ "povo", "n", "noite", "t0", "t1" }] } — the film tool writes it
#  (filme.js tempos PASTA). The last palace of the cut, whichever it
#  is, ends on the chord of all of them; and far under the music each
#  shot has the sound of where its eye stands: the street's wind and
#  birds, the hall's fire.
# ============================================================
import json
import sys
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 48000
RNG = np.random.default_rng(1217)  # (the same music every time)


# ------------------------------ the notes ------------------------------
NOTAS = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def hz(n):
    """'F#4', 'Eb3' → its frequency."""
    s = NOTAS[n[0]] + n.count('#') - n[1:].count('b')
    return 440.0 * 2 ** ((s - 9) / 12 + int(n[-1]) - 4)


def tempo(d):
    return np.arange(int(d * SR)) / SR


def env(n, a, r, curva=1.0):
    """a rise of a seconds and a fall of r seconds at the end, over n samples."""
    e = np.ones(n); A = min(n, max(1, int(a * SR))); Rr = min(n, max(1, int(r * SR)))
    e[:A] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, A))) ** curva; e[-Rr:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, Rr)); return e


def banda(x, a, b, ordem=2):
    if a and b: s = butter(ordem, [a, min(b, SR * 0.48)], 'bandpass', fs=SR, output='sos')
    elif a: s = butter(ordem, a, 'highpass', fs=SR, output='sos')
    else: s = butter(ordem, min(b, SR * 0.48), 'lowpass', fs=SR, output='sos')
    return sosfilt(s, x)


# ------------------------------ the instruments ------------------------------
def corda(f, d, brilho=0.5, vida=1.0, ponto=0.18, zumbe=0.0):
    """a plucked string (Karplus and Strong's loop, run as a filter): brilho 0..1 how hard the finger, vida how long it rings, ponto
    where along it, zumbe the buzz of a bridge that touches it (the bull's lyre)."""
    n = int(d * SR); L = SR / f - 0.5; N = int(L); fr = L - N
    x = np.zeros(n); b = RNG.uniform(-1, 1, N + 1); b = lfilter([1 - (1 - brilho) * 0.93], [1, -(1 - brilho) * 0.93], b); b -= b.mean()
    x[:len(b)] = b; p = max(1, int(ponto * N)); x[p:p + len(b)] -= b[: max(0, min(len(b), n - p))] * 0.85
    g = 0.001 ** (1 / (f * 3.2 * vida * (220 / f) ** 0.35)); a = np.zeros(N + 3); a[0] = 1
    # (the loop's gentle low-pass and its fraction of a sample, in one kernel of three)
    w = 0.5 * (1 - 0.35 * brilho); k = np.convolve([1 - w, w], [1 - fr, fr]); a[N:N + 3] -= g * k
    y = lfilter([1.0], a, x)
    if zumbe: y = y + zumbe * banda(np.tanh(y * 6), 900, 4200) * np.exp(-tempo(d) * 2.2)[:n]
    y /= np.abs(y).max() + 1e-9; return y * env(n, 0.0004, 0.12)


def harmonicos(f, d, pesos, vib=0.0, vibf=5.2, desliza=0.0, entra=0.35):
    t = tempo(d); v = vib * np.minimum(1, t / entra) * np.sin(2 * np.pi * vibf * t + RNG.uniform(0, 6)); fr = f * (1 + v) * 2 ** (desliza * np.exp(-t * 14) / 12)
    ph = 2 * np.pi * np.cumsum(fr) / SR; y = np.zeros(len(t))
    for k, a in enumerate(pesos, 1):
        if a and f * k < SR * 0.45: y += a * np.sin(k * ph + 0.7 * k)
    return y


def flauta(f, d, desliza=-0.6, ar=0.10, vib=0.006):
    """a cane or clay flute: near a sine, its breath round the note."""
    y = harmonicos(f, d, [1, 0.32, 0.10, 0.05, 0.02], vib, 4.8, desliza); n = len(y); s = banda(RNG.normal(0, 1, n), f * 0.92, f * 1.9) * ar
    s2 = banda(RNG.normal(0, 1, n), 2200, 6500) * ar * 0.25 * np.exp(-tempo(d) * 6)[:n]; return (y * 0.8 + s * 2.2 + s2) * env(n, 0.07, min(0.22, d * 0.4))


def palheta(f, d, desliza=-0.4, vib=0.007):
    """the double reed (the aulos): nasal, a pair a hair apart."""
    p = [1 / (1 + abs(k - 4) * 0.5) * (1.15 if k % 2 else 0.8) / (1 + (k / 11) ** 3) for k in range(1, 20)]
    y = harmonicos(f, d, p, vib, 5.6, desliza) + 0.7 * harmonicos(f * 1.0035, d, p, vib, 5.1, desliza); y = banda(y, 260, 4200); return y / 5.0 * env(len(y), 0.05, min(0.16, d * 0.4))


def trompa(f, d, forca=1.0):
    """bronze horns (the cornu): the harder, the brighter; the brightness comes after the note."""
    t = tempo(d); n = len(t); y = np.zeros(n); e = env(n, 0.09, min(0.35, d * 0.45)); ph = 2 * np.pi * np.cumsum(f * (1 + 0.0025 * np.sin(2 * np.pi * 4.6 * t)) * 2 ** (-0.35 * np.exp(-t * 20) / 12)) / SR
    abre = np.minimum(1, t / 0.22) * e
    for k in range(1, 18):
        if f * k > 9000: break
        y += np.sin(k * ph + 0.3 * k) * k ** -0.75 * np.exp(-(k - 1) * (0.62 - 0.40 * forca * abre))
    return y / 3.2 * e


def arco(f, d, som=1.0, ataque=0.06):
    """a bowed lyre of horsehair (the north's): rough, the bow's noise in it, three strings a hair apart."""
    n = int(d * SR); t = tempo(d); y = np.zeros(n)
    for dt in (-0.0032, 0.0, 0.0027):
        fr = f * (1 + dt) * (1 + 0.0035 * np.sin(2 * np.pi * 4.3 * t + RNG.uniform(0, 6))) * (1 + 0.0016 * banda(RNG.normal(0, 1, n), 0, 9) * 30); ph = np.cumsum(fr) / SR; y += 2 * (ph % 1) - 1
    y = banda(y, 0, 5200) + 0.22 * banda(RNG.normal(0, 1, n), 700, 3600) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * f * t)))
    c = sum(banda(y, a, b, 1) * g for a, b, g in ((180, 420, 1.0), (520, 900, 0.8), (1100, 1700, 0.5), (2300, 3200, 0.28))); return c / 2.6 * env(n, ataque, min(0.18, d * 0.35)) * som


def coro(f, d, vogal='a', vozes=7):
    """men's voices far in the hall: a buzz for each, through the mouth's three rooms."""
    n = int(d * SR); t = tempo(d); y = np.zeros(n)
    for v in range(vozes):
        fr = f * (1 + RNG.normal(0, 0.0045)) * (1 + 0.006 * np.sin(2 * np.pi * RNG.uniform(4.6, 5.8) * t + RNG.uniform(0, 6)) * np.minimum(1, t / 0.6)); ph = np.cumsum(fr) / SR + RNG.uniform(0, 1); y += (ph % 1) - 0.5
    F = {'a': ((640, 90, 1.0), (1080, 110, 0.55), (2450, 160, 0.16)), 'o': ((430, 80, 1.0), (820, 100, 0.45), (2400, 160, 0.08)), 'u': ((320, 70, 1.0), (700, 90, 0.22), (2300, 160, 0.04))}[vogal]
    c = sum(banda(y, a - w, a + w, 1) * g for a, w, g in F) + banda(y, 0, 260, 1) * 0.35; return c / (0.55 * vozes ** 0.5) * env(n, min(0.7, d * 0.35), min(1.0, d * 0.4)) * 0.6


def tambor(f, d=1.6, pele=0.5, queda=0.45, pancada=0.5):
    """a drum's skin: the fall of its note, its inharmonic voices, the hand on it."""
    t = tempo(d); y = np.zeros(len(t))
    for r, a, k in ((1, 1, 1), (1.59, 0.42 * pele, 1.7), (2.14, 0.28 * pele, 2.3), (2.65, 0.18 * pele, 3.1), (3.5, 0.1 * pele, 4)): y += a * np.sin(2 * np.pi * f * r * (t + queda * 0.05 * (1 - np.exp(-t * 28)))) * np.exp(-t * k * 3.6 / d * 1.35)
    s = banda(RNG.normal(0, 1, len(t)), 500, 5200) * np.exp(-t * 70) * pancada; return (y + s) * env(len(t), 0.0008, 0.1)


def madeira(f, d=0.7, duro=0.5):
    """the slit log drum: two notes of wood."""
    t = tempo(d); y = np.sin(2 * np.pi * f * t) * np.exp(-t * 11) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 24) + 0.14 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 46)
    return (y + banda(RNG.normal(0, 1, len(t)), 1200, 6000) * np.exp(-t * 160) * duro) * env(len(t), 0.0006, 0.05)


def chocalho(d=0.16, a=3800, b=11000, cai=26):
    t = tempo(d); return banda(RNG.normal(0, 1, len(t)), a, b) * np.exp(-t * cai) * env(len(t), 0.004, 0.02)


def sistro(d=0.5):
    """bronze rods shaken in their frame."""
    t = tempo(d); y = np.zeros(len(t))
    for dt in (0, 0.028, 0.061, 0.083):
        i = int(dt * SR); u = t[: len(t) - i]; y[i:] += sum(np.sin(2 * np.pi * f * u + RNG.uniform(0, 6)) * np.exp(-u * k) * g for f, k, g in ((4130, 17, 0.5), (5870, 21, 0.4), (7420, 26, 0.3), (9210, 33, 0.22)))
    return (y * 0.5 + banda(RNG.normal(0, 1, len(t)), 5000, 13000) * np.exp(-t * 22) * 0.35) * env(len(t), 0.002, 0.05)


def sino(f, d=4.0):
    t = tempo(d); return sum(np.sin(2 * np.pi * f * r * t + i) * np.exp(-t * k) * a for i, (r, a, k) in enumerate(((0.5, 0.35, 0.7), (1, 1, 1.0), (1.19, 0.5, 1.5), (1.5, 0.35, 1.9), (2, 0.5, 2.2), (2.74, 0.25, 3.4), (4.07, 0.15, 5.0)))) * env(len(t), 0.002, 0.4) * 0.5


def concha(f, d):
    """the shell trumpet: a slow glide up into the note, much air."""
    t = tempo(d); n = len(t); fr = f * 2 ** (-4.0 * np.exp(-t * 3.2) / 12) * (1 + 0.004 * np.sin(2 * np.pi * 4.1 * t)); ph = 2 * np.pi * np.cumsum(fr) / SR
    y = sum(np.sin(k * ph) * a for k, a in ((1, 1), (2, 0.55), (3, 0.38), (4, 0.18), (5, 0.10), (6, 0.05))); return (y * 0.6 + banda(RNG.normal(0, 1, n), 250, 1400) * 0.10) * env(n, 0.35, min(0.9, d * 0.4))


# ------------------------------ the desk ------------------------------
class Mesa:
    def __init__(s, d): s.n = int((d + 6) * SR); s.seco = np.zeros((s.n, 2)); s.sala = np.zeros((s.n, 2))

    def poe(s, t, y, g=1.0, pan=0.0, sala=0.35):
        """a sound at t seconds: its gain, its side (−1..1), how much of it goes to the hall."""
        i = int(t * SR)
        if i < 0: y = y[-i:]; i = 0
        m = min(len(y), s.n - i)
        if m <= 0: return
        a = (pan + 1) * np.pi / 4; L = np.stack([y[:m] * np.cos(a), y[:m] * np.sin(a)], 1) * g * 1.25; s.seco[i:i + m] += L; s.sala[i:i + m] += L * sala

    def corta(s, t, r=0.7):
        """what is dry falls silent at t — a people gives way to the next —; the hall goes on ringing."""
        i = int(t * SR); m = int(r * SR); e = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, m)); s.seco[i:i + m] *= e[: len(s.seco[i:i + m]), None]; s.seco[i + m:] = 0; s.sala[i:i + m] *= e[: len(s.sala[i:i + m]), None]; s.sala[i + m:] = 0


def salao(x, rt=3.1):
    """the ring of a great stone hall, made of noise that dies — the high sooner than the low —, its first echoes apart."""
    n = int(rt * 1.15 * SR); t = np.arange(n) / SR; out = np.zeros((len(x) + n - 1, 2))
    for c in range(2):
        r = np.zeros(n); q = RNG.normal(0, 1, n)
        for a, b, k in ((0, 300, 1.0), (300, 1200, 0.95), (1200, 3600, 0.68), (3600, 9000, 0.36)): r += banda(q, a, b) * np.exp(-6.9 * t / (rt * k))
        r *= np.minimum(1, t / 0.035) ** 1.4
        for d, g in ((0.011, 0.9), (0.019, 0.7), (0.027, 0.6), (0.041, 0.5), (0.058, 0.38)): r[int((d + 0.003 * c) * SR)] += g * 3.0
        r /= np.sqrt((r ** 2).sum()); out[:, c] = fftconvolve(x[:, c], r)
    return out[: len(x)]


# ------------------------------ the peoples ------------------------------
# each: (M, T) — a desk of its own, how long its palace is on the picture; the beat 0.75 s (80 a minute), the bar of four
B = 0.75


def grego(M, T):
    ar = ['D3 A3 D4 E4 F#4 E4 D4 A3', 'G2 D3 G3 B3 D4 B3 G3 D3', 'A2 E3 A3 B3 C#4 B3 A3 E3', 'D3 A3 B3 D4 E4 F#4 A4 F#4']; k = 0
    while k * B / 2 < T:
        n = ar[(k // 8) % 4].split()[k % 8]; t = k * B / 2 + RNG.normal(0, 0.006); M.poe(t, corda(hz(n), 3.0, 0.55 + 0.1 * RNG.random(), 1.0), 0.34 * (1.15 if k % 8 == 0 else 0.86), -0.3, 0.5)
        if k % 8 in (0, 3, 6): M.poe(t + 0.012, corda(hz(n) * 2, 2.4, 0.7, 0.8), 0.13, 0.35, 0.6)
        k += 1
    mel = [('A4', 2), ('B4', 1), ('F#4', 1), ('G4', 2.5), ('E4', 1.5), ('A4', 1), ('C#5', 1), ('B4', 1), ('A4', 1), ('F#4', 4)]; t = 2 * B
    for n, d in mel * 2:
        if t > T - 0.4: break
        M.poe(t, palheta(hz(n), d * B * 0.97), 0.15, 0.22, 0.75); t += d * B
    for i in range(int(T / B)):
        if i % 4 == 0: M.poe(i * B, tambor(74, 1.5, 0.4), 0.42, 0, 0.35)
        if i % 4 == 2: M.poe(i * B, tambor(110, 0.8, 0.8, pancada=0.9), 0.16, 0.2, 0.4); M.poe(i * B, sino(1760, 1.6), 0.028, 0.5, 0.8)


def egipcio(M, T):
    bx = 'D3 A3 Bb3 A3 F#3 A3 Eb4 D4'.split(); by = 'D3 G3 A3 Bb3 A3 G3 F#3 Eb3'.split(); k = 0
    while k * B / 2 < T:
        n = (bx if (k // 8) % 2 == 0 else by)[k % 8]; t = k * B / 2 + RNG.normal(0, 0.005); M.poe(t, corda(hz(n), 3.4, 0.34, 1.25, 0.3), 0.42 * (1.2 if k % 4 == 0 else 0.85), 0.25, 0.5); k += 1
    mel = [('A4', 1.5), ('Bb4', 0.25), ('A4', 0.25), ('G4', 1), ('F#4', 1), ('G4', 0.5), ('A4', 0.5), ('F#4', 0.5), ('Eb4', 0.5), ('D4', 2), ('D5', 1.5), ('C5', 0.5), ('Bb4', 0.5), ('C5', 0.5), ('A4', 1), ('G4', 0.5), ('F#4', 0.5), ('Eb4', 1), ('D4', 2)]; t = B
    for n, d in mel:
        if t > T - 0.3: break
        M.poe(t, flauta(hz(n), max(0.16, d * B * 1.02), -0.9, 0.13, 0.009), 0.24, -0.25, 0.85); t += d * B
    pad = [(0, 'g'), (0.75, 't'), (1.5, 't'), (2, 'g'), (3, 't'), (3.5, 't')]
    for c in range(int(T / (4 * B)) + 1):
        for b, q in pad:
            t = (c * 4 + b) * B
            if t < T: M.poe(t, tambor(82, 1.2, 0.5) if q == 'g' else tambor(196, 0.35, 0.9, pancada=1.1), 0.46 if q == 'g' else 0.17, 0 if q == 'g' else 0.3, 0.35)
        for b in (1, 3):
            t = (c * 4 + b) * B
            if t < T: M.poe(t, sistro(), 0.085, 0.45, 0.6)
    for i, n in enumerate(('D3', 'A3')): M.poe(0, coro(hz(n), min(T, 11.5), 'u', 5), 0.16, -0.2 + 0.4 * i, 0.9)


def romano(M, T, ultimo=False):
    ac = [('D', 'D3 A3 D4 F4'), ('C', 'C3 G3 C4 E4'), ('Bb', 'Bb2 F3 Bb3 D4'), ('A', 'A2 E3 A3 D4 E4')]
    for c in range(int(T / (4 * B)) + 1):
        t0 = c * 4 * B; ns = ac[3 if ultimo and t0 + 4 * B > T - 0.01 else c % 4][1].split()  # (before the last chord of the film, the one that asks for it)
        for i, n in enumerate(ns):
            if t0 < T: M.poe(t0 + i * 0.012, trompa(hz(n), 3.4 * B, 0.62), 0.15, -0.5 + i * 0.33, 0.7)
        for b, a in ((0, 0.6), (1.5, 0.3), (2, 0.5), (3, 0.42), (3.5, 0.26), (3.75, 0.3)):
            if t0 + b * B < T: M.poe(t0 + b * B, tambor(66, 1.4, 0.5, pancada=0.8), a, 0, 0.4)
        for b in (1, 2.5, 3):
            if t0 + b * B < T: M.poe(t0 + b * B, tambor(150, 0.4, 1.0, pancada=1.3), 0.17, 0.35, 0.45)
        for k in range(8):
            t = t0 + k * B / 2
            if t < T: M.poe(t, corda(hz(ns[k % len(ns)]) * 2, 1.4, 0.62, 0.6), 0.13, 0.4, 0.5)
    fan = [('D4', 0.5), ('A4', 0.5), ('D5', 1.5), ('C5', 0.5), ('A4', 1), ('G4', 0.5), ('A4', 0.5), ('C5', 1), ('A4', 1), ('F4', 0.5), ('G4', 0.5), ('A4', 1), ('D5', 1), ('C5', 0.5), ('D5', 0.5), ('E5', 1), ('D5', 3)]; t = 0
    for n, d in fan:
        if t > T - 0.3: break
        M.poe(t, trompa(hz(n), min(d * B * 0.98, max(0.3, T - t)) if ultimo else d * B * 0.98, 1.0), 0.23, -0.12, 0.65); t += d * B


def asteca(M, T):
    M.poe(-0.35, concha(hz('D3'), 3.0), 0.34, -0.35, 0.9); M.poe(4 * 4 * B - 1.2, concha(hz('A3'), 2.6), 0.22, 0.4, 0.95) if T > 12 else None
    g = B / 4; lo = 'x..x..x.x..x.x..'; md = '..x..x.x..x..x.x'; hi = 'x.xxx.x.x.xxx.xx'; n = int(T / g)
    for k in range(n):
        q = k % 16; t = k * g + RNG.normal(0, 0.003)
        if lo[q] == 'x': M.poe(t, tambor(61 if q in (0, 8) else 70, 1.3, 0.45, pancada=0.7), 0.58 if q in (0, 8) else 0.36, 0, 0.35)
        if md[q] == 'x': M.poe(t, madeira(hz('A3') if (k // 4) % 2 else hz('D4'), 0.6), 0.26, -0.4, 0.5)
        if hi[q] == 'x': M.poe(t, chocalho(0.12, 4200, 11500, 38), 0.055 * (1.4 if q % 4 == 0 else 0.8), 0.5, 0.35)
    mel = [('D5', 0.75), ('C5', 0.25), ('D5', 0.5), ('F5', 0.5), ('D5', 1), ('C5', 0.5), ('A4', 0.5), ('C5', 0.5), ('D5', 0.5), ('A4', 1), ('G4', 0.5), ('A4', 0.5), ('C5', 0.5), ('A4', 0.5), ('G4', 0.5), ('F4', 0.5), ('G4', 0.5), ('D4', 0.5), ('D4', 2)]; t = 2 * B
    for n1, d in mel:
        if t > T - 0.3: break
        M.poe(t, flauta(hz(n1), d * B, -1.4, 0.18, 0.004), 0.23, 0.2, 0.7); M.poe(t + 0.015, flauta(hz(n1) * 2 ** (-5 / 12), d * B, -1.2, 0.18, 0.004), 0.13, 0.45, 0.7); t += d * B


def nordico(M, T):
    for c in range(int(T / (4 * B)) + 1):
        t0 = c * 4 * B
        for b, d in ((0, 1.5), (1.5, 0.5), (2, 1.5), (3.5, 0.5)):
            if t0 + b * B < T:
                for n, p in (('D3', -0.35), ('A3', -0.15)): M.poe(t0 + b * B, arco(hz(n), d * B * 1.04), 0.20, p, 0.45)
        for b, a in ((0, 0.75), (1.5, 0.35), (2, 0.62), (2.75, 0.3), (3, 0.42), (3.5, 0.42)):
            if t0 + b * B < T: M.poe(t0 + b * B, tambor(55, 1.8, 0.6, pancada=0.6), a, 0.05, 0.45)
    mel = [('D4', 1), ('F4', 0.5), ('E4', 0.5), ('D4', 1), ('C4', 1), ('D4', 0.5), ('E4', 0.5), ('F4', 1), ('G4', 0.5), ('F4', 0.5), ('E4', 1), ('A4', 1.5), ('G4', 0.5), ('F4', 0.5), ('E4', 0.5), ('D4', 1), ('C4', 0.5), ('D4', 0.5), ('D4', 3)]; t = 0
    for n, d in mel:
        if t > T - 0.3: break
        M.poe(t, arco(hz(n), d * B * 1.05, 1.0, 0.04), 0.27, 0.3, 0.55); t += d * B
    ac = ['D3 A3 D4', 'C3 G3 C4', 'Bb2 F3 D4', 'D3 A3 D4']
    for c in range(int(T / (4 * B)) + 1):
        if c * 4 * B < T - 0.5:
            for i, n in enumerate(ac[c % 4].split()): M.poe(c * 4 * B, coro(hz(n), min(4.4 * B, T - c * 4 * B + 0.6), 'o' if c % 2 == 0 else 'a', 8), 0.30, -0.4 + 0.4 * i, 0.95)


def classico(M, T):
    bx = ['D2 D3 A2 D3 E3 D3', 'D2 D3 A2 E3 F#3 E3', 'G2 D3 G3 B2 D3 G3', 'A2 E3 A3 C#3 E3 A3']; g = B * 4 / 6; k = 0; fim = T
    while k * g < fim:
        n = bx[(k // 6) % 4].split()[k % 6]; M.poe(k * g + RNG.normal(0, 0.005), corda(hz(n), 3.2, 0.5, 1.2, 0.12, 0.35), 0.40 * (1.2 if k % 3 == 0 else 0.85), -0.25, 0.45); k += 1
    mel = [('F#4', 2), ('G#4', 1), ('A4', 2), ('B4', 1), ('C#5', 2), ('B4', 1), ('A4', 3), ('B4', 2), ('A4', 1), ('G#4', 1), ('F#4', 1), ('E4', 1), ('F#4', 3), ('E4', 1), ('F#4', 1), ('A4', 1), ('F#4', 3)]; t = 0
    for n, d in mel:
        if t > fim - 0.4: break
        M.poe(t, flauta(hz(n), d * g * 1.02, -0.5, 0.09, 0.007), 0.25, 0.25, 0.8); M.poe(t + 0.02, flauta(hz(n) * 2 ** (-4 / 12) if n != 'B4' else hz('G4'), d * g, -0.5, 0.09, 0.007), 0.11, 0.5, 0.8); t += d * g
    for i in range(int(fim / g)):
        if i % 6 in (0, 3): M.poe(i * g, tambor(78, 1.3, 0.5), 0.48 if i % 6 == 0 else 0.3, 0, 0.35)
        if i % 6 in (2, 4, 5): M.poe(i * g, tambor(185, 0.35, 0.9, pancada=1.2), 0.13, 0.35, 0.4)
        if i % 3 == 0: M.poe(i * g, sistro(), 0.05, 0.5, 0.6)


def fecho(M, fim):
    """the end of the film: all of them together on one chord — the lyre run up, the horns, the choir, the drums, the bell."""
    for i, n in enumerate('D3 A3 D4 F#4 A4 D5 E5 F#5 A5'.split()): M.poe(fim - 0.75 + i * 0.083, corda(hz(n), 4.5, 0.6, 1.4), 0.24, -0.5 + i * 0.12, 0.7)
    for i, n in enumerate(('D3', 'A3', 'D4', 'F#4', 'A4')): M.poe(fim, trompa(hz(n), 3.9, 0.55), 0.16, -0.5 + 0.25 * i, 0.8); M.poe(fim, coro(hz(n), 4.8, 'a', 8), 0.30, 0.5 - 0.25 * i, 1.0)
    for dt, a in ((-0.375, 0.35), (-0.19, 0.45), (0, 1.0)): M.poe(fim + dt, tambor(49, 2.4, 0.5, pancada=0.6), a, 0, 0.6)
    M.poe(fim, sino(hz('D5'), 5.0), 0.12, 0.2, 0.9)


# ------------------------------ the places ------------------------------
# what is heard where the eye stands, made as the music is, and so far under it that one feels it more than hears it
def lento(n, f, a=0.35):
    """a slow breath, a..1: the gusts of a wind, the flame that leans."""
    m = max(4, int(n / SR * f * 2) + 3); return a + (1 - a) * np.interp(np.arange(n), np.linspace(0, n, m), RNG.uniform(0, 1, m) ** 1.3)


def vento(d, forca=1.0):
    n = int(d * SR); g = lento(n, 0.35, 0.3); return (banda(RNG.normal(0, 1, n), 110, 620) * g + banda(RNG.normal(0, 1, n), 1400, 5200) * 0.20 * g ** 2.2) * forca * env(n, 0.5, 0.5)


def fogo(d, estalos=9.0):
    """wood on fire: the snaps — many small, few great — over the breath of the flame."""
    n = int(d * SR); x = np.zeros(n)
    for i in RNG.integers(0, n, RNG.poisson(estalos * d)):
        m = min(n - i, int(RNG.uniform(0.002, 0.016) * SR)); x[i:i + m] += RNG.normal(0, 1, m) * np.exp(-np.arange(m) / (0.0022 * SR)) * min(3.0, RNG.exponential(0.55))
    return (banda(x, 700, 7800) * 1.5 + banda(RNG.normal(0, 1, n), 70, 380) * lento(n, 1.6, 0.5) * 0.42) * env(n, 0.5, 0.5)


def pio(notas, d=0.075, cada=0.12):
    """a small bird: notes that slide from one pitch to another (kHz), one after the other."""
    y = np.zeros(int((len(notas) * cada + d + 0.05) * SR))
    for k, (a, b) in enumerate(notas):
        t = tempo(d); f = np.linspace(a, b, len(t)) * 1000 * (1 + RNG.normal(0, 0.01)); i = int(k * cada * SR); y[i:i + len(t)] += np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.012, 0.03)
    return y


def cigarra(d):
    n = int(d * SR); t = np.arange(n) / SR; return banda(RNG.normal(0, 1, n), 4300, 6900) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 47 * t))) * (0.35 + 0.65 * np.clip(np.sin(2 * np.pi * t / 2.7) + 0.3, 0, 1)) * env(n, 0.6, 0.6)


def grilo(d):
    n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * 4250 * t) * np.clip(np.sin(2 * np.pi * 31 * t), 0, 1) * ((t % 0.92) < 0.42) * env(n, 0.4, 0.4)


def corvo():
    d = 0.34; t = tempo(d); f = 520 * (1 - 0.18 * t / d); ph = 2 * np.pi * np.cumsum(f) / SR; y = np.tanh(3.2 * np.sin(ph + 1.6 * np.sin(0.5 * ph))); return banda(y + RNG.normal(0, 0.35, len(t)), 700, 3300) * env(len(t), 0.03, 0.12)


# (whose voices are over each people's roofs)
AVES = {'grego': [((4.4, 3.6), (4.6, 3.7), (4.4, 3.6))], 'romano': [((3.9, 3.1), (4.2, 3.3)), ((4.4, 3.6), (4.6, 3.7), (4.4, 3.6))],
        'egipcio': [((2.1, 2.6), (2.7, 2.2), (2.1, 2.5), (2.6, 2.1))], 'asteca': [((2.4, 3.6), (3.4, 2.2)), ((5.2, 4.1), (5.0, 4.0), (4.8, 3.8), (4.6, 3.6))],
        'classico': [((5.6, 4.4), (4.6, 6.0), (6.1, 4.8), (4.9, 5.9), (6.0, 4.6)), ((5.2, 6.2), (6.2, 5.0))], 'nordico': []}


def lugar(M, planos):
    for p in planos:
        d = p['t1'] - p['t0'] + 0.7; t0 = p['t0']; v = p['povo']; rua = p['n'].startswith('rua')
        if rua:
            for q in (-0.6, 0.6): M.poe(t0, vento(d, 1.5 if v == 'nordico' else 1.0), 0.050, q, 0.0)
            if v in ('grego', 'romano'): M.poe(t0, cigarra(d), 0.010, 0.7, 0.0); M.poe(t0, cigarra(d), 0.007, -0.8, 0.0)
            t = t0 + 0.5
            while t < t0 + d - 0.9:
                if v == 'nordico':
                    q = RNG.uniform(-0.8, 0.8)
                    for k in range(RNG.integers(2, 4)): M.poe(t + k * 0.46, corvo(), 0.016, q, 0.5)
                    t += RNG.uniform(2.4, 3.6)
                else: M.poe(t, pio(AVES[v][RNG.integers(0, len(AVES[v]))], RNG.uniform(0.06, 0.09), RNG.uniform(0.09, 0.15)), RNG.uniform(0.010, 0.022), RNG.uniform(-0.9, 0.9), 0.25); t += RNG.uniform(0.5, 1.6)
        else:
            for q in (-0.7, 0.7): M.poe(t0, fogo(d, 11 if v == 'nordico' else 8), 0.050 if p.get('noite') or v == 'nordico' else 0.034, q, 0.30)
            if p.get('noite'): M.poe(t0, grilo(d), 0.006, -0.4, 0.1)


POVOS = {'grego': grego, 'egipcio': egipcio, 'romano': romano, 'asteca': asteca, 'nordico': nordico, 'classico': classico}

FORCA = {'grego': 1.6, 'romano': 1.05, 'asteca': 0.95}  # (each people's part as loud as the others')


def faz(C):
    fim = C['fim']; M = Mesa(fim); t = tempo(fim + 1.0)
    # (under it all the root and its fifth, breathing: the hall itself)
    for f, g, p in ((hz('D2'), 0.040, 0.0), (hz('A2'), 0.020, -0.4), (hz('D3'), 0.016, 0.4)):
        y = (harmonicos(f, fim + 1.0, [1, 0.35, 0.16, 0.07], 0.0015, 0.21) + 0.5 * harmonicos(f * 1.004, fim + 1.0, [1, 0.3, 0.12], 0.0015, 0.17)) * (0.75 + 0.25 * np.sin(2 * np.pi * t / 9.0 + p * 3)); M.poe(0, y * env(len(y), 2.2, 2.6), g, p, 0.5)
    L = C['cenas']
    for i, c in enumerate(L):
        T = c['t1'] - c['t0']; m = Mesa(T); ult = i == len(L) - 1; Tm = max(3 * B, int((T - 4.4) / (2 * B)) * 2 * B) if ult else T  # (the last chord has four seconds to die, and falls on a beat)
        POVOS[c['povo']](m, Tm, True) if ult and c['povo'] == 'romano' else POVOS[c['povo']](m, Tm)
        if ult: m.corta(Tm - 0.05, 0.5); fecho(m, Tm)
        m.seco *= FORCA.get(c['povo'], 1); m.sala *= FORCA.get(c['povo'], 1)
        if i < len(L) - 1: m.corta(T - 0.25, 0.75)
        a = int(c['t0'] * SR)
        for k in ('seco', 'sala'): x = getattr(M, k); y = getattr(m, k); n = min(len(y), len(x) - a); x[a:a + n] += y[:n]
        # (into each new palace: the air that rises to it, and the great drum on its first picture)
        if i: d = 1.5; u = tempo(d); s = banda(RNG.normal(0, 1, len(u)), 300, 5200) * (u / d) ** 3 * env(len(u), 0.2, 0.05); M.poe(c['t0'] - d, s, 0.10, 0, 0.8); M.poe(c['t0'] - 0.02, tambor(44, 2.6, 0.4, pancada=0.4), 0.75, 0, 0.7)
    y = M.seco * 0.92 + salao(M.sala) * 0.62; y = banda(y.T, 38, None).T; y = y - 0.52 * banda(y.T, None, 130, 1).T + 0.35 * banda(y.T, 1800, 7000, 1).T; y = y[: int(fim * SR)]  # (the low held back and the air let in: a phone plays nothing under two hundred)
    # (even its strength a little, round its peaks, and to the level films are heard at)
    r = np.sqrt(lfilter([1 - np.exp(-1 / (0.18 * SR))], [1, -np.exp(-1 / (0.18 * SR))], (y ** 2).mean(1)) + 1e-9); alvo = np.median(r[r > r.max() * 0.05]); g = np.minimum(1.6, (alvo / np.maximum(r, 1e-6)) ** 0.18); y *= g[:, None]
    y *= 0.155 / np.sqrt((y ** 2).mean())
    A = Mesa(fim); lugar(A, C.get('planos', [])); a = (A.seco + salao(A.sala) * 0.6)[: len(y)]; y += a  # (the places: at the level they were written at, whatever the music's)
    y = np.tanh(y * 1.15) / 1.15; y[: int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR))[:, None]; return y / max(1.0, np.abs(y).max() / 0.97)


if __name__ == '__main__':
    import wave
    C = json.load(open(sys.argv[1], encoding='utf-8')); y = faz(C)
    with wave.open(sys.argv[2], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    print('trilha: %.1f s, pico %.2f, força %.3f' % (len(y) / SR, np.abs(y).max(), np.sqrt((y ** 2).mean())))
