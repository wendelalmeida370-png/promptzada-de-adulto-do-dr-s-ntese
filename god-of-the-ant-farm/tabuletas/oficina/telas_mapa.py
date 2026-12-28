# o mapa da Jornada: seis terras à volta de um mar de dentro, à noite, pintado por código (arte/telas/mapa.webp).
# python3 oficina/telas_mapa.py [dia] — sem nada, a noite (arte/telas/mapa.webp); com «dia», a mesma terra ao sol (mapa-dia.webp), que o jogo
# mostra só em volta das paradas já abertas. As miniaturas das paradas vêm da oficina/telas_paradas.py (rode-a antes: arte/telas/paradas.webp).
# As medidas são as do js/telas-mapa.js: 1000 × 1500 unidades; as paradas de cada terra são as mesmas dos dois lados.
import numpy as np, os, sys, math
from scipy import ndimage as nd
from PIL import Image
import skia
DIA = 'dia' in sys.argv; E = 1.6; W, H = int(1000 * E), int(1500 * E)
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte', 'telas')
rng = np.random.default_rng(1223)
PAR = {
 'romano': [(130,1120),(290,1170),(160,1290),(330,1345)], 'grego': [(640,1345),(800,1270),(650,1180),(850,1120)],
 'egipcio': [(880,980),(740,905),(890,820),(770,720)], 'nordico': [(850,540),(700,480),(860,380),(700,270)],
 'asteca': [(400,215),(215,190),(340,330),(150,370)], 'classico': [(120,560),(270,640),(120,750),(250,860)] }
P = list(PAR); ILHA = (505, 660)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X = xx / E; Y = yy / E
def ruido(p, k0=1, sem=0):
    r = np.random.default_rng(sem + 77); fy = np.fft.fftfreq(H)[:, None] * 1500; fx = np.fft.rfftfreq(W)[None] * 1000
    f = np.sqrt(fx * fx + fy * fy); a = np.where(f > k0, np.maximum(f, 1e-6) ** -p, 0); n = np.fft.irfft2(np.fft.rfft2(r.standard_normal((H, W))) * a, s=(H, W))
    return ((n - n.mean()) / n.std()).astype(np.float32)
n1, n2, n3, n4 = ruido(1.9, 1, 1), ruido(1.9, 1, 2), ruido(1.6, 3, 3), ruido(1.25, 8, 4)
Xw, Yw = X + 17 * n1 + 7 * n3, Y + 17 * n2 + 7 * n4         # o litoral torto: mede-se a distância num papel amassado
# ---------- a terra de cada um: a mais perto das suas quatro paradas; as divisas são canais de água
d = np.stack([np.min([np.hypot(Xw - a, Yw - b) for a, b in PAR[p]], 0) for p in P]); o = np.sort(d, 0); quem = np.argmin(d, 0); divisa = o[1] - o[0]
anel = (np.sqrt(((Xw - 505) / 268) ** 2 + ((Yw - 735) / 505) ** 2) - 1) * 270
campo = np.maximum(np.minimum(anel, (divisa - 26) * .9), 74 - o[0])
gre = quem == 1; campo = np.where(gre, np.maximum(np.minimum(campo, 26 + 34 * n3 + 12 * n4), 58 - o[0]), campo)   # as ilhas do vinho escuro
nor = quem == 3; campo = np.where(nor, np.minimum(campo, np.abs(np.sin((Yw * .9 + Xw * .35) / 23 + n1 * .5)) * 90 + np.maximum(0, Xw - 760) * .5 + np.maximum(0, 60 - o[0]) * 2 - 14), campo)   # os fiordes
campo = np.maximum(campo, 54 - np.hypot((Xw - ILHA[0]), (Yw - ILHA[1]) * 1.12))
# dois rios (Entre os Rios), o da cheia (Egito), o lago (asteca), o Tibre
def curva(pts, n=240):
    pts = np.array(pts, float); t = np.linspace(0, len(pts) - 1, n); i = np.clip(t.astype(int), 0, len(pts) - 2); u = (t - i)[:, None]
    g = lambda k: pts[np.clip(k, 0, len(pts) - 1)]; a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u ** 2 + (3 * b - a - 3 * c + e) * u ** 3)
def rio(pts, larg): c = curva(pts); m = np.ones((H, W), bool); q = np.clip((c * E).astype(int), 0, [W - 1, H - 1]); m[q[:, 1], q[:, 0]] = False; return nd.distance_transform_edt(m) / E - larg
RIOS = np.minimum.reduce([rio([(20, 480), (75, 600), (190, 690), (185, 800), (330, 800)], 5.5), rio([(200, 500), (200, 590), (330, 700), (330, 800)], 5), rio([(1000, 1010), (935, 910), (820, 900), (820, 790), (690, 800), (600, 790)], 8), rio([(0, 1210), (80, 1200), (210, 1235), (240, 1110), (330, 1060)], 4.6)])
LAGO = np.hypot((Xw - 268) / 1.25, Yw - 262) - 40; 
agua = np.minimum(RIOS + 1.4 * n4, LAGO); terra = (campo > 0) & (agua > 0)
terra = nd.binary_opening(terra, iterations=2); terra = nd.binary_fill_holes(terra) & (agua > 0)
dt, dm = nd.distance_transform_edt(terra) / E, nd.distance_transform_edt(~terra) / E
# ---------- a altura e a luz da lua (de cima, à esquerda)
MONU = [(x, y - 14) for p in P for x, y in PAR[p]] or [(215,1240),(70,1215),(255,1420),(390,1270),(735,1185),(880,1200),(745,1365),(925,1300),(930,900),(825,840),(845,690),(930,720),(775,430),(930,470),(780,320),(905,290),(290,245),(120,280),(420,400),(305,130),(195,580),(60,660),(190,745),(130,860)]
plano = np.min([np.hypot(X - a, (Y - b + 6) * 1.5) for a, b in MONU], 0); livre = np.clip((o[0] - 34) / 46, 0, 1) * np.clip((plano - 20) / 40, 0, 1); beira = np.clip(dt / 46, 0, 1)
MONT = np.array([.42, .5, .16, 1.15, .7, .14])[quem]; crista = 1 - np.abs(ruido(2.15, 5, 9)); crista2 = 1 - np.abs(ruido(2.0, 14, 10))
MONT = nd.gaussian_filter(MONT, 14 * E); h = beira * (6 + MONT * livre * np.clip(crista + .3 + .3 * crista2 + .4 * n1, 0, 3) * 32) + .9 * n4 * beira
h = np.where(terra, h, 0); hs = nd.gaussian_filter(h, 1.5 * E); gy, gx = np.gradient(hs, 1 / E); luz = (-gx * -.62 + -gy * -.62 + .55 * 1.7) / np.sqrt(gx ** 2 + gy ** 2 + 2.89) * 1.7 / 1.2
luz = np.clip(.26 + .74 * luz, .24, 1.45); oclu = np.clip(1 - (nd.gaussian_filter(h, 9 * E) - hs) / 16, .45, 1.15)
# ---------- as cores
C = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
BAIXO = np.stack([C(c) for c in ['#59693a', '#8a8455', '#c39a55', '#4a5f63', '#2f6b45', '#a87a45']]); ALTO = np.stack([C(c) for c in ['#8c7a4c', '#c4b48c', '#dcb873', '#dfe9f2', '#5c7d4c', '#c79b62']]); MANCHA = np.stack([C(c) for c in ['#8a5b36', '#5f7040', '#94713e', '#2c4448', '#1d4a3a', '#6f7440']])
def liso(tab):
    s = np.zeros((H, W, 3), np.float32); w = np.zeros((H, W), np.float32)
    for i in range(6): m = nd.gaussian_filter((quem == i).astype(np.float32), 7 * E); s += m[..., None] * tab[i]; w += m
    return s / w[..., None]
mx = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]
alt = np.clip(hs / 34, 0, 1); cor = mx(liso(BAIXO), liso(ALTO), np.clip(alt * 1.25 + .1 * n3, 0, 1)); cor = mx(cor, liso(MANCHA), np.clip(.28 * n3 + .22 * n4 - .06, 0, .62) * (1 - alt))
verde = np.clip(1 - (RIOS - 1) / 24, 0, 1) * (np.isin(quem, [2, 5])); cor = mx(cor, np.broadcast_to(C('#4f7a3c'), cor.shape), verde * .85)   # o verde só onde o rio molha
neve = np.clip((alt - .33 + .12 * n4) * 3.2, 0, 1) * (quem == 3); cor = mx(cor, np.broadcast_to(C('#eef5ff'), cor.shape), neve)
areia = np.clip(1 - dt / 5, 0, 1); cor = mx(cor, np.broadcast_to(C('#d9bd84'), cor.shape), areia * .75)
cor = cor * (luz * oclu)[..., None] * (np.array([1.16, 1.08, .92]) if DIA else np.array([.86, .84, .90]) * .84); cor = mx(cor, cor * (np.array([.72, .84, 1.06]) if DIA else np.array([.62, .80, 1.12])), np.clip(1.05 - luz, 0, 1) * (.55 if DIA else .8))   # a sombra é azul, a luz é quente
# o mar: fundo, com as linhas que copiam o litoral (o jeito dos mapas antigos) e o caminho da lua
fundo = np.exp(-dm / 60); mar = mx(np.broadcast_to(C('#1d5470' if DIA else '#081326'), cor.shape), np.broadcast_to(C('#5aa7a4' if DIA else '#1d4a55'), cor.shape), np.clip(fundo * .95 + .05 * n1, 0, 1))
for k, dd in enumerate([5, 12, 21, 33, 48]): mar = mar + (np.exp(-((dm - dd - 1.2 * n3) / (.75 + .1 * k)) ** 2) * [.34, .2, .12, .07, .04][k])[..., None] * C('#c2c9ac')
onda = np.clip(np.sin(Y * .62 + n1 * 2.2 + np.sin(X * .05) * 1.3) * .5 + .5, 0, 1) ** 9 * np.clip(.5 + .7 * n3, 0, 1); mar += (onda * .05)[..., None] * C('#a8d8e0')
lua = np.exp(-((X - 505 - 10 * n1) / 62) ** 2) * np.exp(-((Y - 640) / 400) ** 2); mar += (1 - DIA) * (lua * (.07 + .26 * onda * np.clip(.4 + n3, 0, 1.6) + .09 * np.clip(n4, 0, 2)))[..., None] * C('#dcd6b4')
img = np.where(terra[..., None], cor, mar); sombra = nd.gaussian_filter(terra.astype(np.float32), 5 * E); img = np.where(terra[..., None], img, img * (1 - .35 * np.roll(sombra, (int(4 * E), int(4 * E)), (0, 1)))[..., None])
img = mx(img, np.broadcast_to(C('#1c0f07'), img.shape), np.exp(-(np.minimum(dt, 99) / .9) ** 2) * terra * .8)       # o traço de tinta do litoral
img = np.clip(img, 0, 1) ** .94
# ---------- o que se desenha por cima: bosques, casas, templos, com a luz das janelas
buf = np.dstack([(img * 255).astype(np.uint8), np.full((H, W), 255, np.uint8)]).copy(); sup = skia.Surface(buf); cv = sup.getCanvas(); cv.scale(E, E)
def tinta(c, a=1.0, borra=0, traco=0):
    q = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*[float(v) for v in C(c)], a))
    if traco: q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(traco); q.setStrokeCap(skia.Paint.kRound_Cap); q.setStrokeJoin(skia.Paint.kRound_Join)
    if borra: q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, borra))
    return q
def pol(pts, c, a=1.0, borra=0, traco=0, fecha=True):
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
    if fecha: p.close()
    cv.drawPath(p, tinta(c, a, borra, traco))
def ret(x, y, w, h, c, a=1.0, borra=0): cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), tinta(c, a, borra))
def bola(x, y, r, c, a=1.0, borra=0, ry=None): cv.drawOval(skia.Rect.MakeLTRB(x - r, y - (ry or r), x + r, y + (ry or r)), tinta(c, a, borra))
def brilho(x, y, r, a=.6):
    if DIA: a *= .25
    q = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus); q.setShader(skia.GradientShader.MakeRadial((x, y), r, [skia.Color(int(255 * a), int(150 * a), int(60 * a)), skia.Color(int(90 * a), int(40 * a), int(12 * a)), skia.Color(0, 0, 0)], [0, .35, 1])); cv.drawCircle(x, y, r, q)
EST = curva
ESTR = {p: EST(PAR[p], 200) for p in P}
estr = np.ones((H, W), bool)
for p in P: q = np.clip((ESTR[p] * E).astype(int), 0, [W - 1, H - 1]); estr[q[:, 1], q[:, 0]] = False
dest = nd.distance_transform_edt(estr) / E
# os monumentos de cada terra: (x, y, tamanho)
MON = {p: [(x, y - 14, 1.0) for x, y in PAR[p]] for p in P} if True else {'romano': [(215, 1240, 1.0), (70, 1215, .8), (255, 1420, .8), (390, 1270, .7)], 'grego': [(735, 1185, .95), (880, 1200, .75), (745, 1365, .8), (925, 1300, .7)], 'egipcio': [(930, 900, 1.15), (825, 840, .9), (845, 690, 1.0), (930, 720, .8)],
       'nordico': [(775, 430, .9), (930, 470, .8), (780, 320, .9), (905, 290, .9)], 'asteca': [(290, 245, 1.1), (120, 280, .9), (420, 400, .8), (305, 130, .8)], 'classico': [(195, 580, 1.15), (60, 660, .8), (190, 745, .9), (130, 860, .8)]}
def longe(x, y, r=32): return all((x - a) ** 2 + (y - b) ** 2 > r * r for p in P for a, b in PAR[p]) and all((x - a) ** 2 + (y - b + 8) ** 2 > (r * 1.42 * s) ** 2 for p in P for a, b, s in MON[p]) and math.hypot(x - ILHA[0], y - ILHA[1]) > 62
obj = []
for _ in range(5200):
    x, y = rng.random() * 1000, rng.random() * 1500; i, j = int(y * E), int(x * E)
    if not terra[i, j] or dt[i, j] < 6 or dest[i, j] < 8 or RIOS[i, j] < 5 or not longe(x, y): continue
    q = quem[i, j]; b = n3[i, j] + .5 * n1[i, j]; a = alt[i, j]
    if q == 0 and b > .35 and a < .8: obj.append((y, 'cipreste' if rng.random() < .5 else 'oliva', x, 1))
    elif q == 1 and b > .5 and rng.random() < .8: obj.append((y, 'oliva' if rng.random() < .7 else 'cipreste', x, .9))
    elif q == 2 and RIOS[i, j] < 24 and rng.random() < .55: obj.append((y, 'palma', x, 1))
    elif q == 3 and b > -.3 and a < .62: obj.append((y, 'pinho', x, 1))
    elif q == 4 and b > -.45 and a < .85: obj.append((y, 'copa' if rng.random() < .8 else 'palma', x, 1.05))
    elif q == 5 and RIOS[i, j] < 26 and rng.random() < .5: obj.append((y, 'palma', x, .95))
for p in P:
    for x, y, s in MON[p]: obj.append((y, 'M' + p, x, s))
    for k, (x, y) in enumerate(ESTR[p][::9]):
        if longe(x, y, 26) and rng.random() < .75: obj.append((y - 7, 'c' + p, x + rng.uniform(-13, 13), .8))
def janela(x, y, w=1.3, h=1.9): ret(x, y, w, h, '#ffce6a'); brilho(x + w / 2, y + h / 2, 5, .32)
def casa(p, x, y, s):
    cs = {'romano': ('#cdb793', '#a24f33'), 'grego': ('#e6e0d0', '#3e6a8c'), 'egipcio': ('#cfa66a', '#b58d55'), 'nordico': ('#5b4130', '#8a7c5a'), 'asteca': ('#dcd3bf', '#b4482f'), 'classico': ('#b98e5c', '#a27a4b')}[p]
    w, a = 9 * s, 6 * s; bola(x + 1.5, y + .4, w * .72, '#05080c', .5, 1.6, 2.2); ret(x - w / 2, y - a, w, a, cs[0]); ret(x + w * .16, y - a, w * .34, a, '#0a0f18', .38)
    if p in ('romano', 'nordico', 'grego'): pol([(x - w * .62, y - a), (x, y - a - (7 if p == 'nordico' else 4) * s), (x + w * .62, y - a)], cs[1]); pol([(x, y - a - (7 if p == 'nordico' else 4) * s), (x + w * .62, y - a), (x + w * .1, y - a)], '#0a0f18', .35)
    else: ret(x - w * .56, y - a - 1.2, w * 1.12, 1.5, cs[1])
    janela(x - w * .28, y - a * .68)
def arv(t, x, y, s):
    s *= rng.uniform(.85, 1.2); v = rng.uniform(.85, 1.15); esc = lambda c: '#%02x%02x%02x' % tuple(int(min(255, 255 * k * v)) for k in C(c))
    bola(x + 2 * s, y + .3, 4.4 * s, '#04070a', .45, 1.3, 1.5 * s)
    if t == 'cipreste': bola(x, y - 7 * s, 2.1 * s, esc('#20382a'), 1, 0, 7.4 * s); bola(x - .7 * s, y - 8 * s, .8 * s, esc('#5d7a55'), .7, .4, 5 * s)
    elif t == 'oliva': bola(x, y - 4 * s, 4.2 * s, esc('#3b4e30'), 1, 0, 3.6 * s); bola(x - 1.3 * s, y - 5.2 * s, 2.1 * s, esc('#7d8c5e'), .75, .6, 1.5 * s)
    elif t == 'copa': bola(x, y - 4 * s, 4.8 * s, esc('#16402c'), 1, 0, 4.2 * s); bola(x - 1.5 * s, y - 5.6 * s, 2.4 * s, esc('#4c8a58'), .75, .7, 1.7 * s)
    elif t == 'pinho':
        for k in range(3): pol([(x - (4.6 - k) * s, y - k * 3.6 * s), (x, y - (6 + k * 3.8) * s), (x + (4.6 - k) * s, y - k * 3.6 * s)], esc('#1b3336')); pol([(x - (4.6 - k) * s, y - k * 3.6 * s), (x, y - (6 + k * 3.8) * s), (x - .8 * s, y - k * 3.6 * s)], esc('#7f9da3'), .55)
    else:
        pol([(x, y), (x + .8 * s, y - 5 * s), (x, y - 9.5 * s)], esc('#6b4d2c'), 1, 0, 1.1 * s, False)
        for a in range(6): b = a * 1.047 + .3; pol([(x, y - 9.5 * s), (x + 3 * s * math.cos(b), y - 11.2 * s + 1.2 * s * math.sin(b)), (x + 5.4 * s * math.cos(b), y - 8.4 * s + 2 * s * math.sin(b))], esc('#4f7a44' if a % 2 else '#2f5a38'), 1, 0, 1.3 * s, False)
def colunata(x, y, w, h, n, c, esc):
    ret(x - w / 2, y - h, w, h, esc)
    for k in range(n): q = x - w / 2 + (k + .5) * w / n; ret(q - w / n * .24, y - h, w / n * .48, h, c); ret(q + w / n * .06, y - h, w / n * .18, h, '#0a0f18', .3)
def monumento(p, x, y, s):
    bola(x + 7 * s, y + 1, 30 * s, '#04070a', .5, 5, 8 * s)
    if p == 'romano':
        for k in range(3): ret(x - 26 * s + k * 0, y - (6 + k * 7) * s, 52 * s, 6.4 * s, ['#b9a27c', '#c7b18b', '#d6c39e'][k]); [bola(x - 22 * s + j * 6.3 * s, y - (2.6 + k * 7) * s, 1.7 * s, '#2b1a10', 1, 0, 2.4 * s) for j in range(8)]
        ret(x + 12 * s, y - 20.4 * s, 14 * s, 20.4 * s, '#0a0f18', .34); bola(x, y - 20.4 * s, 26 * s, '#8b775a', 1, 0, 3 * s); bola(x, y - 20.2 * s, 21 * s, '#3a2a1c', 1, 0, 1.9 * s); [brilho(x - 22 * s + j * 6.3 * s, y - 2.6 * s, 6 * s, .4) for j in range(0, 8, 2)]
    elif p == 'grego':
        ret(x - 25 * s, y - 3 * s, 50 * s, 3 * s, '#bdb6a2'); ret(x - 22 * s, y - 5 * s, 44 * s, 2 * s, '#d8d2c0'); colunata(x, y - 5 * s, 40 * s, 14 * s, 6, '#f1ecdf', '#4a3527'); brilho(x, y - 11 * s, 17 * s, .5); ret(x - 22 * s, y - 22 * s, 44 * s, 3.2 * s, '#e6dfcd'); pol([(x - 24 * s, y - 22 * s), (x, y - 31 * s), (x + 24 * s, y - 22 * s)], '#efe9da'); pol([(x - 15 * s, y - 23 * s), (x, y - 28.6 * s), (x + 15 * s, y - 23 * s)], '#3e6a8c'); pol([(x, y - 31 * s), (x + 24 * s, y - 22 * s), (x + 12 * s, y - 22 * s)], '#0a0f18', .3)
    elif p == 'egipcio':
        pol([(x - 27 * s, y), (x, y - 33 * s), (x + 9 * s, y)], '#e0bb78'); pol([(x, y - 33 * s), (x + 27 * s, y - 4 * s), (x + 9 * s, y)], '#7a5c38'); pol([(x - 4.4 * s, y - 27.6 * s), (x, y - 33 * s), (x + 3.4 * s, y - 28 * s)], '#fff0c0'); [pol([(x - 27 * s + k * 5.4 * s, y - k * 6.6 * s), (x + 9 * s - k * 1.8 * s, y - k * 6.6 * s)], '#8d6c40', .4, 0, .5, False) for k in range(1, 5)]; brilho(x, y - 32 * s, 12 * s, .4)
    elif p == 'nordico':
        ret(x - 24 * s, y - 8 * s, 48 * s, 8 * s, '#4b3323'); pol([(x - 28 * s, y - 7 * s), (x - 20 * s, y - 22 * s), (x + 20 * s, y - 22 * s), (x + 28 * s, y - 7 * s)], '#6d5a3c'); pol([(x + 2 * s, y - 22 * s), (x + 20 * s, y - 22 * s), (x + 28 * s, y - 7 * s), (x + 4 * s, y - 7 * s)], '#0a0f18', .3); pol([(x - 20 * s, y - 22 * s), (x - 24 * s, y - 28 * s)], '#6d5a3c', 1, 0, 2 * s, False); pol([(x + 20 * s, y - 22 * s), (x + 24 * s, y - 28 * s)], '#6d5a3c', 1, 0, 2 * s, False); pol([(x - 19 * s, y - 21.4 * s), (x + 19 * s, y - 21.4 * s)], '#dfe9f2', .9, 0, 1.6 * s, False)
        [janela(x + k * 9 * s - 1, y - 5.6 * s, 2 * s, 3 * s) for k in (-2, -1, 0, 1, 2)]
    elif p == 'asteca':
        for k in range(4): w = (52 - k * 10) * s; ret(x - w / 2, y - (k + 1) * 6 * s, w, 6 * s, ['#8f8672', '#a49a83', '#b8ad94', '#cabfa6'][k]); ret(x - w / 2, y - (k + 1) * 6 * s, w, 1.1 * s, '#b4482f'); ret(x + w * .22, y - (k + 1) * 6 * s, w * .28, 6 * s, '#0a0f18', .34)
        pol([(x - 7 * s, y), (x - 5 * s, y - 24 * s), (x + 5 * s, y - 24 * s), (x + 7 * s, y)], '#ded4bd'); [pol([(x - 6.6 * s, y - k * 2.4 * s), (x + 6.6 * s, y - k * 2.4 * s)], '#6d6250', .7, 0, .5, False) for k in range(1, 10)]; ret(x - 9 * s, y - 32 * s, 18 * s, 8 * s, '#b4482f'); ret(x - 3 * s, y - 30 * s, 6 * s, 6 * s, '#ffb95a'); brilho(x, y - 27 * s, 16 * s, .7)
    else:
        for k in range(4): w = (56 - k * 13) * s; a = 7.4 * s; ret(x - w / 2, y - (k + 1) * a, w, a, ['#94693f', '#a87a4a', '#b98a56', '#3b5fa0'][k]); [ret(x - w / 2 + j * 3.4 * s, y - (k + 1) * a, 1 * s, a, '#2b1a10', .22) for j in range(int(w / (3.4 * s)))]; ret(x + w * .2, y - (k + 1) * a, w * .3, a, '#0a0f18', .32); ret(x - w / 2, y - (k + 1) * a, w, 1 * s, '#e2bd80')
        pol([(x - 5 * s, y), (x - 3 * s, y - 23 * s), (x + 3 * s, y - 23 * s), (x + 5 * s, y)], '#d3a96e'); brilho(x, y - 27 * s, 14 * s, .55); ret(x - 1.6 * s, y - 28 * s, 3.2 * s, 5 * s, '#ffce6a')
# as estradas: poeira clara, por baixo do que o jogo acende
# (de pedra: a vala escura, o leito claro, as lajes, as duas guias)
def estrada(q):
    pol(q, '#140b05', .55, 1.6, 13.5, False); pol(q, '#8f7a58' if DIA else '#6d5f4c', 1, 0, 10, False); pol(q, '#cdb68a' if DIA else '#8d7d66', 1, .4, 7.4, False); r2 = np.random.default_rng(5)
    for (a, b), (c, d) in zip(q[::3], q[3::3]):
        L = math.hypot(c - a, d - b) or 1; nx, ny = -(d - b) / L, (c - a) / L
        pol([(a + nx * 3.8, b + ny * 3.8), (a - nx * 3.8, b - ny * 3.8)], '#4a3a26', .55, 0, .7, False)
        for s in (-2.4, 0, 2.4): bola(a + nx * s + r2.uniform(-.5, .5) + (c - a) * .5, b + ny * s + (d - b) * .5, 1.15, '#f1e2bd' if DIA else '#b4a488', r2.uniform(.25, .8), .2)
for p in P: estrada([tuple(q) for q in curva(PAR[p], 460)])
MG = 1.42
for y, t, x, s in sorted(obj):
    try:
        if t[0] == 'M': continue
        elif t[0] == 'c' and t[1:] in P: casa(t[1:], x, y, s * 1.35)
        else: arv(t, x, y, s * 1.12)
    except Exception as e: print('não desenhei', t, repr(e))
# a ilha dos Jogos: a arena redonda com seis colunas
x, y = ILHA; bola(x + 4, y + 8, 36, '#04070a', .5, 6, 15); [bola(x, y + 6 - k * 4.4, 35 - k * 4, ['#8b7a5c', '#a5936f', '#c0ad86'][k], 1, 0, 15 - k * 1.8) for k in range(3)]; bola(x, y - 3.6, 21, '#d9b877', 1, 0, 8.4); brilho(x, y - 5, 34, .5)
for k in range(6): a = -math.pi / 2 + (k + .5) * math.pi / 3; cx, cy = x + 25 * math.cos(a), y - 2 + 10.4 * math.sin(a); ret(cx - 1.7, cy - 17, 3.4, 17, '#ece4cf'); ret(cx + .3, cy - 17, 1.4, 17, '#0a0f18', .3); ret(cx - 2.5, cy - 18.4, 5, 1.9, '#fff6df')
# barcos no mar
def barco(x, y, s, c, v=1):
    bola(x, y + 3 * s, 13 * s, '#050a14', .5, 2, 3 * s); pol([(x - 12 * s, y - 3 * s), (x - 8 * s, y + 3 * s), (x + 8 * s, y + 3 * s), (x + 13 * s, y - 4 * s)], '#4a2e1b'); pol([(x, y - 2 * s), (x, y - 19 * s)], '#2b1a10', 1, 0, 1.1 * s, False); pol([(x - 8 * s, y - 17 * s), (x + 8 * s, y - 17 * s), (x + 10 * s * v, y - 6 * s), (x - 7 * s, y - 6 * s)], c); pol([(x + 1 * s, y - 17 * s), (x + 8 * s, y - 17 * s), (x + 10 * s * v, y - 6 * s), (x + 2 * s, y - 6 * s)], '#0a0f18', .25); brilho(x - 10 * s, y - 5 * s, 9 * s, .5)
barco(430, 860, .95, '#c9402f'); barco(585, 545, .85, '#e9dcc0'); barco(560, 1010, 1.0, '#2f6a8c'); barco(415, 470, .75, '#d9a441')
img = buf[..., :3].astype(np.float32) / 255
# uma névoa baixa nos vales e sobre a água das beiras
nev = (0 if DIA else 1) * np.clip(ruido(2.4, 2, 41) * .5 + .15, 0, 1) * np.clip(1.1 - hs / 16, 0, 1) * np.clip(np.hypot((X - 500) / 500, (Y - 750) / 760) - .35, 0, 1) * .42; img = img * (1 - nev[..., None]) + nev[..., None] * np.array([.30, .36, .42])
# a noite fecha as beiradas; um grão de papel
r = np.sqrt(((X - 500) / 640) ** 2 + ((Y - 750) / 900) ** 2); img *= np.clip(1.16 - (.2 if DIA else .55) * r ** 3, .25, 1.1)[..., None]; img *= (1 + .035 * ruido(.3, 20, 30))[..., None]; img = np.clip(img, 0, 1)
# as miniaturas das paradas, pequenas, para se verem também de longe (de perto o jogo põe a figura inteira por cima)
F = Image.open(os.path.join(R, 'paradas.webp')).convert('RGBA'); px = F.width // 6; I = Image.fromarray((img * 255).astype(np.uint8)).convert('RGBA'); lado = int(104 * E)
for i, p in enumerate(P):
    for j, (x, y) in enumerate(PAR[p]):
        m = np.asarray(F.crop((i * px, j * px, i * px + px, j * px + px)).resize((lado, lado), Image.LANCZOS)).copy()
        if not DIA: m[..., :3] = np.clip(m[..., :3] * np.array([.62, .64, .80]), 0, 255).astype(np.uint8)
        I.alpha_composite(Image.fromarray(m), (int(x * E - lado / 2), int((y - 14) * E - lado / 2)))
S = os.path.join(R, 'mapa-dia.webp' if DIA else 'mapa.webp'); I.convert("RGB").save(S, quality=(66 if DIA else 80), method=6); print(S, W, H, os.path.getsize(S) // 1024, 'KB')
