# as vinte e quatro paradas da Jornada, uma miniatura por adversário → arte/telas/paradas.webp (6 colunas, uma por terra; 4 linhas, as paradas dela, na ordem do js/jornada.js)
#   python3 oficina/telas_paradas.py [nome …] --prev PASTA : só as nomeadas, soltas na pasta · --prev PASTA --junta : cola a folha com as que já lá estão
import os, sys, math, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paradas_kit import Cena, cor, comp
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte', 'telas'); TAU = math.tau
sc = lambda a: (math.cos(a), math.sin(a))
def ru(q, k): return .5 + .5 * np.sin(q[:, 0] * k + 1.7 * np.sin(q[:, 2] * k * 1.3)) * np.sin(q[:, 1] * k * 1.1 + q[:, 2] * k * .7)
def tijolo(a=.11, b=.05, j='#3a2a1c', f=.10):
    J = cor(j)
    def r(q, c, N):
        l = np.floor(q[:, 1] / b); u = np.where(np.abs(N[:, 0]) > np.abs(N[:, 2]), q[:, 2], q[:, 0]); x = (u / a + .5 * (l % 2)) % 1; y = (q[:, 1] / b) % 1; k = ((x < f) | (y < f * 2)) & (np.abs(N[:, 1]) < .7); v = .82 + .36 * ((np.floor(u / a + .5 * (l % 2)) * 7 + l * 3) % 5) / 4
        return np.where(k[:, None], c * .55 + J * .45, c * v[:, None])
    return r
def telhas(p=.075, eixo=0):
    def r(q, c, N): v = np.abs(np.sin(q[:, eixo] / p * math.pi)); w = (q[:, 1] / .06) % 1; return c * (.62 + .5 * v)[:, None] * np.where(w < .16, .74, 1)[:, None]
    return r
def tabua(p=.08, eixo=0):
    def r(q, c, N): i = np.floor(q[:, eixo] / p); f = (q[:, eixo] / p) % 1; g = .84 + .3 * ((i * 5) % 4) / 3 + .06 * np.sin(q[:, 1] * 60 + i); return c * (g * np.where(f < .09, .42, 1))[:, None]
    return r
def palha():
    def r(q, c, N): return c * (.8 + .3 * np.sin(q[:, 0] * 90 + np.sin(q[:, 1] * 22) * 2) ** 2 * (.7 + .3 * np.sin(q[:, 1] * 40)))[:, None]
    return r
def faixas(cs, p, eixo=1, desl=0.):
    L = [cor(c) for c in cs]
    def r(q, c, N): i = np.floor((q[:, eixo] + desl) / p).astype(int) % len(L); return np.array(L)[i]
    return r
def chao(c, tinta='#7d8a4c', beira='#7a5a38'):
    # o pedaço de terra: a relva em cima, a terra cortada na beira, umas pedras
    T, B = cor(tinta), cor(beira)
    def r(q, _, N): k = np.clip((N[:, 1] - .55) * 4, 0, 1)[:, None]; m = ru(q, 9)[:, None]; return (T * (.74 + .42 * m)) * k + (B * (.7 + .4 * ru(q, 26)[:, None])) * (1 - k)
    c.em(0, 0, 0).bola((0, -.10, 0), (1.06, .16, .98), tinta, corta=-.06, risca=r)
    for i in range(7): a = i * TAU / 7 + .5; C, S = sc(a); c.bola((C * 1.0, -.02, S * .92), .045 + .02 * (i % 3), '#8d8576')
def cipreste(c, x, z, h=.62): c.cil((x, .02, z), .02, .1, '#4a3320').bola((x, .06 + h * .5, z), (.085, h * .5, .085), '#2f5638', risca=lambda q, k, N: k * (.75 + .5 * ru(q, 40))[:, None])
def moita(c, x, z, r=.13, t='#55713a'): c.bola((x, r * .6, z), (r, r * .85, r), t, risca=lambda q, k, N: k * (.7 + .6 * ru(q, 34))[:, None])
def palmeira(c, x, z, h=.6, dx=.08):
    c.pau((x, .02, z), (x + dx, h, z), .03, '#8a6a42', .02, risca=lambda q, k, N: k * (.75 + .3 * (np.sin(q[:, 1] * 110) > 0))[:, None])
    for i in range(7): a = i * TAU / 7; C, S = sc(a); c.pau((x + dx, h, z), (x + dx + C * .13, h + .05, z + S * .13), .022, '#4f7f3c', .024).pau((x + dx + C * .13, h + .05, z + S * .13), (x + dx + C * .24, h - .05, z + S * .24), .024, '#5c8f45', .006)
def pinheiro(c, x, z, h=.6, neve=1):
    c.cil((x, .0, z), .025, .12, '#4a3320')
    for i in range(3): c.cone((x, .08 + i * h * .24, z), .17 - i * .04, h * .42, '#dfe9ee' if neve and i == 2 else '#33594c')
def coluna(c, x, z, y, h, t='#efe6d2', r=.035): c.cil((x, y, z), r, h, t, r * .86).caixa((x, y + h + .012, z), (r * 2.6, .03, r * 2.6), t).caixa((x, y + .01, z), (r * 2.6, .025, r * 2.6), t)
def porta(c, x, y, z, w=.12, h=.22, luz=1.1, t='#ffb850'): c.caixa((x, y + h / 2, z), (w, h, .02), t, redondo=.004, luz=luz)
def janela(c, x, y, z, w=.07, h=.08, lado=0, t='#ffc25a'): c.caixa((x, y, z), (.02, h, w) if lado else (w, h, .02), t, redondo=.003, luz=1.2)
def anfora(c, x, y, z, h=.2, t='#b85c34', faixa='#2a1610'):
    k = h / .2; c.bola((x, y + .09 * k, z), (.062 * k, .085 * k, .062 * k), t, risca=lambda q, b, N: np.where((np.abs(q[:, 1] - y - .10 * k) < .02 * k)[:, None], cor(faixa), b)).cil((x, y + .15 * k, z), .026 * k, .05 * k, t, .036 * k); [c.toro((x + s * .045 * k, y + .155 * k, z), .026 * k, .008 * k, t, 'z') for s in (-1, 1)]
def fumo(c, x, y, z): [c.bola((x + .02 * i + .015 * i * i, y + .09 * i + .04, z), .045 + .017 * i, '#d9d2c8') for i in range(4)]
def fogo(c, x, y, z, e=1.): c.bola((x, y + .05 * e, z), (.055 * e, .10 * e, .055 * e), '#ff8a24', luz=1.5).bola((x, y + .035 * e, z), (.03 * e, .065 * e, .034 * e), '#fff0a0', luz=1.7)
def gente(c, x, z, t, y=.02, pele='#a8693f', cab='#2a1810'): c.cil((x, y, z), .055, .16, t, .03).bola((x, y + .205, z), .036, pele).bola((x, y + .218, z - .008), .036, cab)
M = {}
def mon(f): M[f.__name__] = f; return f
# ------------------------------ as Sete Colinas ------------------------------
@mon
def tita(c):
    chao(c); c.caixa((-.05, .07, -.1), (1.1, .14, .8), '#b9a27c', risca=tijolo(.2, .07)); c.bola((-.18, .14, -.18), (.40, .42, .38), '#c8764a', corta=.14, risca=tijolo(.13, .07, '#6a3a22')); c.toro((-.18, .16, .155), .15, .045, '#e0c9a0', 'z', arco=.15)
    c.bola((-.18, .17, .13), (.12, .13, .07), '#ff9a34', luz=1.6); c.cil((-.18, .5, -.26), .075, .26, '#a85a38', risca=tijolo(.08, .05)); fumo(c, -.18, .78, -.26)
    c.caixa((.52, .17, .12), (.34, .05, .30), '#8a5a34', risca=tabua(.07)); [c.pau((.52 + a * .13, .02, .12 + b * .11), (.52 + a * .13, .16, .12 + b * .11), .018, '#6a4426') for a in (-1, 1) for b in (-1, 1)]; [c.bola((.44 + .15 * (i % 2), .225, .04 + .13 * (i // 2)), (.068, .045, .058), '#d9923e') for i in range(4)]; c.bola((.51, .27, .11), (.065, .045, .055), '#e2a352')
    gente(c, .18, .52, '#b83a2a', cab='#b83a2a'); anfora(c, -.72, .0, .42, .26); cipreste(c, .72, -.42, .6); moita(c, -.78, -.3)
@mon
def gaio(c):
    chao(c, '#a89a5a'); O = lambda a, b, y, h, t, **k: c.poe(lambda p: np.maximum(np.maximum(np.hypot(np.maximum(np.abs(p[:, 0]) - .42, 0), p[:, 2]) - a, b - np.hypot(np.maximum(np.abs(p[:, 0]) - .42, 0), p[:, 2])), np.abs(p[:, 1] - y) - h), t, 1.05, (0, y, 0), **k)
    O(.56, .46, .10, .10, '#d8c49c', risca=lambda q, k, N: np.where(((np.abs(N[:, 1]) < .5) & (np.sin((np.arctan2(q[:, 2], q[:, 0]) + q[:, 0] * .8) * 26) > .1) & (q[:, 1] < .14) & (q[:, 1] > .03))[:, None], cor('#4a2f1c'), k)); O(.48, .38, .06, .08, '#c9b083'); O(.40, 0, .03, .02, '#dfb878', risca=lambda q, k, N: k * (.82 + .22 * np.sin(np.hypot(np.maximum(np.abs(q[:, 0]) - .42, 0), q[:, 2]) * 70))[:, None])
    c.caixa((0, .09, 0), (.78, .09, .09), '#c2442e'); c.cone((0, .13, 0), .05, .42, '#e6c79a', 4); [c.cone((s * .36, .13, 0), .035, .14, '#e2ac46') for s in (-1, 1)]; [c.bola((-.2 + i * .1, .155, 0), .022, '#e2ac46') for i in range(5) if i != 2]
    for x, z, t in ((-.12, .25, '#c2281f'), (.30, .24, '#2f6aa8')):
        [c.bola((x + .12, .115, z + d), (.065, .04, .022), h).bola((x + .185, .155, z + d), (.025, .035, .018), h) for d, h in ((-.035, '#6a3a20'), (.035, '#e8e0d0'))]; [c.cil((x - .045, .085, z + d - .01), .04, .02, '#e2ac46', deita='z') for d in (-.055, .055)]; c.caixa((x - .045, .13, z), (.08, .08, .09), t); c.bola((x - .045, .235, z), .028, '#a8693f'); c.cil((x - .045, .16, z), .03, .06, t, .02)
    for i, (x, t) in enumerate(((-.66, '#c2281f'), (.66, '#c2281f'), (-.3, '#e2ac46'), (.3, '#2f6aa8'))): z = -.40 if abs(x) > .5 else -.52; c.pau((x, .18, z), (x, .52, z), .012, '#e6d6b0').caixa((x + .075, .46, z), (.14, .10, .012), t, redondo=.003)
@mon
def severo(c):
    chao(c); [c.caixa((0, .03 + i * .05, -.06 - i * .02), (1.2 - i * .16, .05, .92 - i * .16), '#cdbb95') for i in range(2)]; c.caixa((0, .34, -.30), (.80, .44, .32), '#e4d3ae', risca=tijolo(.2, .11, '#8a7450', .05)); c.telha((0, .56, -.18), (.98, .20, .74), '#b4523a', risca=telhas(.05)); [coluna(c, x, .12, .12, .40) for x in (-.36, -.12, .12, .36)]; porta(c, 0, .12, -.13, .16, .28)
    c.pau((0, .10, .50), (0, .60, .50), .022, '#e2ac46').bola((0, .62, .50), .035, '#ffd874').pau((-.27, .55, .50), (.27, .51, .50), .015, '#e2ac46'); c.cil((0, .06, .50), .11, .04, '#c08a34')
    for x, y in ((-.26, .55), (.26, .51)): [c.pau((x, y, .5), (x + d, y - .20, .5 + e), .005, '#e2ac46') for d, e in ((-.09, 0), (.09, 0), (0, .08))]; c.cil((x, y - .23, .5), .10, .03, '#d99a3a', .115)
    [c.cil((-.26 + .035 * math.cos(i * 2.2), .345 + i * .012, .5 + .03 * math.sin(i * 2.2)), .042, .014, '#ffd35a') for i in range(5)]; c.cil((.26, .305, .5), .05, .07, '#7a7468', .035); [c.cil((.62 + .06 * (i % 2), .02 + .022 * (i // 2), .42), .05, .022, '#f0bc4a') for i in range(7)]; cipreste(c, -.76, -.2, .7); cipreste(c, .76, -.26, .6)
@mon
def domicia(c):
    chao(c); c.bola((0, -.02, -.1), (.92, .26, .74), '#6f7f48', risca=lambda q, k, N: k * (.75 + .4 * ru(q, 10))[:, None]); [c.caixa((0, .06 + i * .045, .56 - i * .06), (.34, .05, .10), '#dccba4') for i in range(5)]
    c.caixa((0, .27, -.14), (1.18, .08, .70), '#d8c6a0'); c.caixa((0, .50, -.26), (.74, .42, .36), '#ecdfc0'); [coluna(c, -.40 + i * .16, .10, .31, .38, '#f4ecd8', .032) for i in range(6)]; c.telha((0, .74, -.10), (1.02, .24, .70), '#a83e30', risca=telhas(.05)); c.caixa((0, .735, .10), (1.0, .05, .10), '#e2ac46'); porta(c, 0, .31, -.07, .17, .30); c.bola((0, 1.01, -.10), .045, '#ffd35a')
    [c.caixa((s * .60, .36, -.05), (.16, .22, .40), '#e6d6b4').caixa((s * .60, .485, -.05), (.20, .035, .44), '#a83e30') for s in (-1, 1)]; [janela(c, s * .60, .38, .155) for s in (-1, 1)]; [c.cil((s * .30, .24, .44), .03, .14, '#c08a34', .055) for s in (-1, 1)]; [fogo(c, s * .30, .37, .44, .8) for s in (-1, 1)]; cipreste(c, -.86, .16, .56); cipreste(c, .86, .16, .56)
# ------------------------------ as Ilhas do Vinho Escuro ------------------------------
def mar(c, t='#2a6a86'): c.em(0, 0, 0).bola((0, -.12, 0), (1.08, .16, 1.0), t, corta=-.06, brilho=.7, risca=lambda q, k, N: k * (.8 + .5 * np.clip(np.sin(q[:, 2] * 34 + 2 * np.sin(q[:, 0] * 9)) - .55, 0, 1) * 2 + .12 * ru(q, 7))[:, None])
@mon
def nicon(c):
    mar(c); c.bola((-.28, -.02, -.22), (.66, .20, .56), '#cdb98c', risca=lambda q, k, N: k * (.8 + .3 * ru(q, 14))[:, None]); c.caixa((-.36, .34, -.28), (.50, .36, .40), '#f2ecdf'); c.bola((-.36, .50, -.28), (.23, .20, .19), '#2f6aa8', corta=.51); porta(c, -.42, .17, -.075, .13, .22, .9); janela(c, -.22, .38, -.075)
    c.caixa((.12, .20, -.34), (.40, .22, .32), '#f2ecdf'); [c.pau((-.05 + i * .34, .12, .06), (-.05 + i * .34, .44, .06), .014, '#7a5a38') for i in range(2)]; c.pau((-.07, .43, .06), (.32, .43, .06), .010, '#7a5a38'); [c.bola((.0 + i * .085, .36 - .015 * (i % 2), .06), (.045, .055, .04), '#e0a83e', risca=lambda q, k, N: k * (.62 + .6 * ru(q, 60))[:, None]) for i in range(4)]
    c.em(.44, .0, .46, .35); c.bola((0, .06, 0), (.30, .11, .11), '#8a5230', corta=-.04, risca=lambda q, k, N: np.where((q[:, 1] > .085)[:, None], cor('#e6d6b0'), k)); c.bola((0, .13, 0), (.24, .05, .075), '#3a2214'); c.pau((0, .1, 0), (0, .52, 0), .012, '#5a3a22').caixa((.0, .36, .02), (.30, .22, .015), '#e8dcc0', risca=faixas(['#efe6d0', '#efe6d0', '#b8402e'], .075)); c.em(0, 0, 0); gente(c, -.62, .16, '#2f6a8c', .10); moita(c, -.80, -.36, .10, '#7f8f56')
@mon
def melita(c):
    chao(c, '#9a9258'); c.cil((-.28, .0, -.22), .34, .34, '#c2784a', .27, risca=tijolo(.12, .06, '#6a3a22')); c.bola((-.28, .34, -.22), (.27, .26, .27), '#cf8a5a', corta=.33); c.cil((-.28, .56, -.22), .06, .12, '#a85a38'); fumo(c, -.28, .68, -.22); c.caixa((-.20, .12, .12), (.18, .20, .10), '#a85a38'); c.bola((-.20, .11, .17), (.065, .08, .03), '#ffa03a', luz=1.6)
    c.caixa((.42, .16, -.34), (.64, .05, .20), '#7a5230', risca=tabua(.07)); c.caixa((.42, .40, -.34), (.64, .05, .20), '#7a5230', risca=tabua(.07)); [c.pau((.42 + s * .30, .0, -.34), (.42 + s * .30, .62, -.34), .02, '#5a3a22') for s in (-1, 1)]; [anfora(c, .20 + i * .15, .185, -.32, .19, ('#c2622e', '#2a1610', '#c2622e', '#b0522a')[i], ('#2a1610', '#d8803e', '#2a1610', '#efe0c0')[i]) for i in range(4)]; [anfora(c, .26 + i * .16, .425, -.32, .18, ('#2a1610', '#c2622e', '#b0522a')[i], ('#d8803e', '#2a1610', '#2a1610')[i]) for i in range(3)]
    anfora(c, .30, .0, .40, .52); c.cil((-.40, .0, .52), .14, .05, '#8a7a68').cil((-.40, .05, .52), .10, .03, '#9a8a76'); c.bola((-.40, .13, .52), (.06, .07, .06), '#b06a44'); gente(c, -.66, .34, '#4a7aa0'); cipreste(c, .80, .0, .5); c.bola((.62, .02, .56), (.07, .02, .05), '#c2622e').bola((.72, .02, .46), (.05, .018, .04), '#b0522a')
@mon
def licas(c):
    chao(c, '#a39a62'); T = lambda q, k, N: np.where((np.abs(np.abs(q[:, 0]) - .26) < .028)[:, None], cor('#5a5248'), k * (.8 + .3 * (np.floor(np.arctan2(q[:, 1] - .36, q[:, 2]) * 3.2) % 2) * .5 + .1)[:, None])
    c.em(-.04, 0, -.14, .32); c.poe(lambda p: np.maximum(np.maximum(np.hypot(p[:, 1] - .36, p[:, 2]) - (.36 - .22 * p[:, 0] ** 2), np.abs(p[:, 0]) - .42), .30 - np.hypot(p[:, 1] - .36, p[:, 2]) - np.where(p[:, 0] > .30, 0, 9) * 0 - np.where(p[:, 0] > -.36, 0, 9)), '#9a5e34', .62, (0, .36, 0), risca=T); c.cil((-.37, .36, 0), .28, .03, '#7a4626', deita='x'); c.caixa((-.10, .10, 0), (.46, .06, .36), '#c8a868', risca=palha()); c.em(0, 0, 0)
    c.pau((.18, .10, .22), (.20, .0, .32), .03, '#6a4426'); gente(c, .34, .20, '#e6dcc4', cab='#d8d2c4'); c.pau((.44, .0, .26), (.46, .42, .24), .012, '#6a4a2a'); c.cil((.62, .0, .0), .07, .20, '#8a5a34', .05); c.cil((.62, .20, .0), .09, .025, '#c2622e'); fogo(c, .62, .235, .0, .7); c.cil((-.62, .0, -.46), .10, .55, '#eee6d4', .09).caixa((-.62, .56, -.46), (.26, .05, .26), '#eee6d4'); c.cil((-.40, .06, .56), .085, .34, '#e6dcc8', .085, deita='x'); [c.bola((.42 + .1 * i, .035, .56 - .05 * i), .04, '#6a7a34') for i in range(3)]; moita(c, -.76, .0, .12, '#7f8f56'); cipreste(c, .64, -.46, .66)
@mon
def timandra(c):
    chao(c, '#8f9a5c'); [c.cil((0, .0 + i * .05, -.08), .72 - i * .07, .05, '#dfd6c0') for i in range(3)]; c.cil((0, .15, -.08), .26, .44, '#f0e8d6')
    for i in range(9): a = i * TAU / 9 + .18; C, S = sc(a); coluna(c, C * .46, -.08 + S * .46, .15, .42, '#f6f0e2', .034)
    c.cil((0, .62, -.08), .55, .06, '#e8dfca'); c.cone((0, .68, -.08), .58, .28, '#3e6a94', risca=lambda q, k, N: k * (.7 + .4 * np.abs(np.sin(np.arctan2(q[:, 2] + .08, q[:, 0]) * 14)))[:, None]); c.bola((0, .98, -.08), .045, '#ffd35a'); porta(c, .06, .15, .175, .14, .28)
    for i in range(9): a = .25 + i * (math.pi - .5) / 8; C, S = sc(a); x, z = C * .84, -.02 + S * .74; c.cil((x, .0, z), .028, .12, '#c2622e', .02).bola((x, .135, z), (.05, .025, .04), '#a8502a'); fogo(c, x, .15, z, .5)
    c.toro((-.60, .30, -.36), .10, .018, '#e2ac46', 'z', arco=.20).pau((-.72, .42, -.36), (-.48, .42, -.36), .014, '#e2ac46'); cipreste(c, .78, -.46, .7); cipreste(c, -.82, -.40, .56)
# ------------------------------ o Vale da Cheia ------------------------------
areia = lambda c: chao(c, '#d3b06a', '#a8804a')
@mon
def ipi(c):
    areia(c); c.caixa((-.16, .22, -.30), (.96, .44, .46), '#c79a62', risca=tijolo(.14, .07, '#8a6438', .05)); c.caixa((-.16, .455, -.30), (1.0, .04, .50), '#b5884e'); porta(c, -.40, .0, -.065, .15, .28); janela(c, -.02, .30, -.065); [c.pau((.02 + i * .3, .0, .12), (.02 + i * .3, .40, .12), .016, '#7a5a38') for i in range(2)]; c.caixa((.17, .42, .02), (.42, .025, .30), '#d9c08a', risca=palha())
    for i, (x, z, h) in enumerate(((.52, .22, .5), (.26, .34, .42), (-.04, .30, .36), (.70, -.06, .40))): c.bola((x, h * .42, z), (h * .34, h * .44, h * .34), '#b8653a', risca=lambda q, k, N, h=h: np.where((np.abs(q[:, 1] - h * .55) < .018)[:, None], cor('#2f6a8c'), k * (.88 + .16 * ru(q, 20))[:, None])); c.cil((x, h * .78, z), h * .17, h * .13, '#a85a34', h * .2); c.bola((x, h * .92, z), (h * .17, h * .06, h * .17), '#f6ecd0')
    c.cil((-.42, .0, .44), .11, .12, '#9a6a3a'); gente(c, -.42, .42, '#f0e8d8', .11, '#8a5230'); c.pau((-.36, .24, .48), (-.26, .30, .56), .012, '#c9a05a').cil((-.25, .28, .57), .03, .06, '#e2ac46'); palmeira(c, -.78, -.12, .74); palmeira(c, .74, -.48, .6, -.06); [c.bola((-.74 + i * .08, .05, .30), (.06, .06, .05), '#d9b05a') for i in range(3)]
@mon
def nefret(c):
    areia(c); c.caixa((0, .10, -.40), (.92, .16, .42), '#d9b07a'); c.caixa((0, .36, -.42), (.80, .40, .34), '#e8cfa0', risca=lambda q, k, N: np.where((q[:, 1] > .48)[:, None], cor('#2fa79a'), k)); c.caixa((0, .585, -.42), (.90, .06, .42), '#c9402f'); porta(c, 0, .16, -.24, .16, .28); [c.cil((s * .28, .16, -.18), .035, .36, '#2f7a6a', .03).bola((s * .28, .545, -.18), (.062, .07, .062), '#e88aa8') for s in (-1, 1)]
    c.caixa((.0, .03, .28), (1.02, .07, .62), '#c8a068'); c.caixa((.0, .052, .28), (.88, .04, .48), '#1f7a86', brilho=1.2, risca=lambda q, k, N: k * (.8 + .3 * ru(q, 16))[:, None])
    for i, (x, z, e) in enumerate(((-.26, .24, 1.2), (.10, .36, 1.35), (.32, .18, 1.0), (-.10, .14, .9))):
        c.cil((x + .10, .070, z + .05), .075 * e, .010, '#4a8a4a'); [c.bola((x + .045 * e * sc(k * TAU / 7)[0], .11 * e, z + .045 * e * sc(k * TAU / 7)[1]), (.030 * e, .055 * e, .030 * e), '#f2a8c4' if k % 2 else '#f8d4e0') for k in range(7)]; c.bola((x, .11 * e, z), .026 * e, '#ffd35a')
    anfora(c, .62, .0, -.02, .26, '#e6dcc8', '#2f6a8c'); anfora(c, -.62, .0, -.02, .30, '#2fa79a', '#e2ac46'); palmeira(c, -.80, -.40, .74); palmeira(c, .80, -.36, .66, -.08); gente(c, .70, .40, '#f0e8d8', pele='#8a5230')
@mon
def hori(c):
    areia(c); c.caixa((0, .28, -.30), (.98, .56, .36), '#d6ae70', risca=tijolo(.2, .1, '#9a7440', .04)); c.caixa((0, .58, -.30), (1.04, .05, .42), '#c9402f'); porta(c, -.14, .0, -.115, .17, .32); [c.caixa((x, .37, -.115), (.13, .20, .012), '#efe0b8', risca=lambda q, k, N: np.where((np.sin(q[:, 1] * 150) * np.sin(q[:, 0] * 170) > .25)[:, None], cor('#6a3a20'), k)) for x in (.12, .32, -.38)]
    c.caixa((.14, .20, .28), (.60, .04, .30), '#8a5a34', risca=tabua(.08)); [c.pau((.14 + a * .26, .0, .28 + b * .11), (.14 + a * .26, .19, .28 + b * .11), .018, '#6a4426') for a in (-1, 1) for b in (-1, 1)]; c.caixa((.12, .228, .30), (.34, .014, .20), '#f2e4bc', gira=.12, redondo=.004, risca=lambda q, k, N: np.where((np.sin(q[:, 2] * 190) > .5)[:, None], cor('#4a3020'), k)); [c.cil((.34, .245 + i * .0, .20 + i * .055), .024, .16, '#efdcae', deita='x') for i in range(3)]; c.cil((-.10, .22, .22), .03, .05, '#1f4fae'); c.bola((.14, .235, .34), (.05, .006, .035), '#241a30')
    [c.cil((-.62 + .055 * (i % 3), .03 + .05 * (i // 3), .20), .027, .30, '#e6cf98', deita='z') for i in range(6)]; [c.caixa((.66 + .10 * i, .008, .50 - .14 * i), (.13, .010, .10), '#f2e4bc', gira=i, redondo=.003) for i in range(2)]; gente(c, .14, .0, '#f4eee0', .0, '#8a5230'); palmeira(c, -.82, -.30, .7); palmeira(c, .82, -.34, .58, -.05)
@mon
def merit(c):
    areia(c); c.cone((.0, .0, -.30), .62, .92, '#e2bd7c', 4, .0, risca=lambda q, k, N: k * (.80 + .28 * (((q[:, 1] / .07) % 1) > .14))[:, None]); c.cone((.0, .74, -.30), .125, .19, '#ffd35a', 4, brilho=.9)
    [c.caixa((s * .34, .24, .36), (.30, .48, .22), '#d8ae6c', risca=lambda q, k, N: np.where(((np.abs(q[:, 1] - .40) < .03) | (np.abs(q[:, 1] - .10) < .02))[:, None], cor('#2f6a8c'), k)) for s in (-1, 1)]; [c.caixa((s * .34, .50, .36), (.35, .05, .27), '#c9402f') for s in (-1, 1)]; c.caixa((0, .39, .36), (.40, .12, .18), '#d8ae6c'); c.caixa((0, .465, .36), (.42, .04, .22), '#2fa79a'); c.caixa((0, .16, .37), (.36, .32, .06), '#6a3a1e', risca=tabua(.06)); c.bola((0, .39, .46), (.05, .05, .02), '#ffd35a').pau((-.13, .40, .46), (.13, .40, .46), .012, '#2fa79a')
    [c.bola((-.12 + .04 * (i % 7), .10 + .055 * ((i * 3) % 4), .41), .017, '#c2281f' if i % 2 else '#ffd35a') for i in range(7)]; [c.cil((s * .62, .0, .52), .03, .16, '#c08a34', .05) for s in (-1, 1)]; [fogo(c, s * .62, .16, .52, .8) for s in (-1, 1)]; palmeira(c, -.84, .0, .56); palmeira(c, .84, -.02, .5, -.05)
# ------------------------------ os Fiordes ------------------------------
gelo = lambda c: chao(c, '#dfe8ee', '#5a6068')
@mon
def orm(c):
    mar(c, '#23465a'); c.bola((-.30, -.02, -.34), (.72, .20, .52), '#dfe8ee', risca=lambda q, k, N: k * (.82 + .2 * ru(q, 10))[:, None]); c.caixa((-.34, .24, -.38), (.62, .26, .42), '#6a4630', risca=tabua(.07)); c.telha((-.34, .34, -.38), (.76, .38, .62), '#4e4234', risca=palha()); c.telha((-.34, .40, -.38), (.70, .345, .50), '#eef4f8'); porta(c, -.34, .10, -.165, .15, .24)
    c.caixa((.12, .085, .10), (.20, .03, .70), '#8a6a48', risca=tabua(.06, 2)); [c.pau((.12 + s * .08, -.08, z), (.12 + s * .08, .16, z), .018, '#5a4028') for s in (-1, 1) for z in (.0, .40)]
    c.em(.54, .02, .28, 1.05); c.bola((0, .05, 0), (.42, .12, .12), '#7a4a2c', corta=-.02, risca=lambda q, k, N: k * (.74 + .4 * (np.sin(q[:, 1] * 120) > 0))[:, None]); c.bola((0, .13, 0), (.34, .05, .085), '#2a1810'); [c.pau((s * .36, .08, 0), (s * .47, .32, 0), .035, '#8a5630', .02).bola((s * .49, .33, 0), (.055, .03, .025), '#8a5630') for s in (-1, 1)]; c.pau((0, .1, 0), (0, .66, 0), .014, '#5a3a22').caixa((0, .46, .02), (.40, .28, .014), '#e8dcc0', risca=faixas(['#c2382a', '#efe6d0'], .067, 0, 9)); [c.cil((-.2 + i * .13, .11, .118), .05, .012, ('#c2382a', '#e2ac46', '#2f6a8c', '#c2382a')[i], deita='z') for i in range(4)]; c.em(0, 0, 0)
    c.pau((-.74, .06, .06), (-.52, .52, -.12), .014, '#9a7448').bola((-.505, .555, -.13), (.04, .08, .02), '#9a7448'); pinheiro(c, -.86, -.44, .62)
@mon
def gudrun(c):
    gelo(c); c.caixa((-.10, .10, -.22), (1.1, .12, .74), '#6a6a70', risca=tijolo(.16, .06, '#3a3a40')); [c.pau((-.58 + i * .96, .14, .10 - j * .66), (-.58 + i * .96, .58, .10 - j * .66), .03, '#6a4630') for i in range(2) for j in range(2)]; c.telha((-.10, .56, -.22), (1.22, .34, .92), '#5a4030', risca=tabua(.07)); c.telha((-.10, .66, -.22), (1.10, .275, .62), '#eef4f8'); c.caixa((-.38, .36, -.44), (.40, .44, .24), '#5a5a62', risca=tijolo(.1, .06, '#2a2a30')); c.caixa((-.38, .34, -.33), (.22, .16, .06), '#ff7a24', luz=1.7); c.cil((-.38, .72, -.44), .085, .34, '#5a5a62'); fumo(c, -.38, 1.02, -.44); fogo(c, -.38, .26, -.27, 1.1)
    c.cil((.22, .0, .36), .13, .20, '#6a4426', .12, risca=tabua(.05)); c.caixa((.22, .26, .36), (.16, .10, .13), '#4a4c54', brilho=1.); c.caixa((.22, .33, .36), (.34, .07, .15), '#6a6e78', brilho=1.4); c.pau((.36, .33, .36), (.48, .345, .36), .03, '#6a6e78', .008); c.caixa((.20, .375, .36), (.24, .02, .045), '#ffb040', luz=1.5); gente(c, -.12, .44, '#8a3a2a', .0, '#d8a684', '#c8862e'); c.pau((-.05, .20, .46), (.10, .34, .44), .012, '#7a5230').caixa((.12, .37, .44), (.06, .06, .11), '#5a5e68')
    [c.cil((.66, .06 + .0 * i, -.10 + i * .13), .05, .30, '#7a5230', deita='x') for i in range(3)]; [c.cil((.68, .15, -.04 + i * .13), .05, .28, '#8a6038', deita='x') for i in range(2)]; pinheiro(c, .72, -.50, .7); pinheiro(c, -.84, .22, .46)
@mon
def ulf(c):
    gelo(c); c.cil((-.08, .0, -.14), .36, .78, '#74747c', .29, risca=tijolo(.13, .085, '#3a3a42')); c.cil((-.08, .78, -.14), .36, .07, '#5a4030'); [c.pau((-.08 + .28 * sc(i * TAU / 8)[0], .84, -.14 + .28 * sc(i * TAU / 8)[1]), (-.08 + .28 * sc(i * TAU / 8)[0], 1.06, -.14 + .28 * sc(i * TAU / 8)[1]), .018, '#5a4030') for i in range(8)]; c.cone((-.08, 1.05, -.14), .40, .30, '#4e4234', risca=palha()); c.cone((-.08, 1.15, -.14), .27, .205, '#eef4f8')
    c.cil((-.08, .85, -.14), .05, .10, '#f0e2c0'); c.bola((-.08, 1.0, -.14), (.035, .06, .035), '#ffd060', luz=1.8); [c.caixa((-.08 + d, .46, .195), (.10, .17, .04), '#ffb850', luz=1.4) for d in (.0,)]; [c.caixa((-.08 - .26, y, .10), (.07, .12, .05), '#ffb850', gira=-.8, luz=1.2) for y in (.30, .62)]; porta(c, .04, .0, .215, .16, .26, .5, '#8a4a22')
    c.caixa((.56, .13, -.06), (.42, .26, .34), '#6a4630', risca=tabua(.06)); c.telha((.56, .24, -.06), (.52, .26, .50), '#eef4f8'); janela(c, .56, .16, .12); gente(c, .34, .50, '#5a6a8a', .0, '#d8a684', '#e0c080'); pinheiro(c, -.74, -.36, .74); pinheiro(c, -.66, .30, .5); pinheiro(c, .74, -.54, .6)
@mon
def ragna(c):
    gelo(c); c.caixa((0, .05, -.10), (1.52, .08, .70), '#6a6a70', risca=tijolo(.14, .05, '#3a3a40')); c.caixa((0, .20, -.10), (1.34, .26, .50), '#6e4830', risca=tabua(.06)); c.telha((0, .28, -.10), (1.50, .48, .80), '#54483a', risca=palha()); c.telha((0, .37, -.10), (1.30, .42, .62), '#eef4f8', risca=lambda q, k, N: k * (.86 + .14 * ru(q, 12))[:, None])
    for s in (-1, 1):
        for t in (-1, 1): c.pau((s * .75, .66, -.10 + t * .10), (s * .75, .98, -.10 - t * .13), .024, '#8a5630', .016); c.bola((s * .78, .98, -.10 - t * .15), (.05, .028, .03), '#c08a34')
        c.pau((s * .75, .30, -.48), (s * .75, .74, -.10), .028, '#8a5630').pau((s * .75, .30, .28), (s * .75, .74, -.10), .028, '#8a5630')
    porta(c, 0, .08, .155, .18, .26); c.caixa((0, .30, .20), (.32, .05, .14), '#8a5630'); [janela(c, x, .22, .155, .08, .07) for x in (-.50, -.30, .30, .50)]; [c.cil((x, .15, .165), .055, .018, t, deita='z') for x, t in ((-.40, '#c2382a'), (.40, '#2f6a8c'), (-.18, '#e2ac46'), (.18, '#e2ac46'))]; c.bola((.10, .80, -.10), .05, '#d9d2c8').bola((.15, .90, -.10), .065, '#d9d2c8').bola((.23, 1.01, -.10), .08, '#d9d2c8')
    [c.pau((.0 + .13 * sc(i)[0], .02, .56 + .10 * sc(i)[1]), (.0, .10, .56), .018, '#5a3a22') for i in (0, 1.2, 2.5, 3.8, 5)]; fogo(c, 0, .07, .56, 1.1); gente(c, -.26, .56, '#8a2a3a', .0, '#d8a684', '#d8d0c0'); gente(c, .28, .58, '#3a5a4a', .0, '#d8a684', '#8a4a20'); pinheiro(c, -.86, .36, .44); pinheiro(c, .88, .34, .5)
# ------------------------------ o Lago dos Cinco Sóis ------------------------------
@mon
def tochtli(c):
    mar(c, '#1f7a80'); c.caixa((-.10, .03, -.26), (1.30, .12, .74), '#7a8a4a', risca=lambda q, k, N: np.where((q[:, 1] < .06)[:, None], cor('#6a4a2a'), k)); [c.pau((x, .08, z), (x, .52, z), .018, '#7a5230') for x in (-.52, .10) for z in (-.44, .0)]; c.caixa((-.21, .54, -.22), (.80, .03, .62), '#e8503a', gira=0, risca=faixas(['#d8432e', '#f2e2c0', '#2fa79a', '#f2e2c0'], .10, 0, 9)); c.caixa((-.21, .20, -.12), (.62, .20, .22), '#c89a5e', risca=tijolo(.1, .05, '#8a6438', .05))
    [c.bola((-.40 + i * .19, .33, -.12), (.085, .055, .075), t) for i, t in enumerate(('#6a3218', '#c2502a', '#e2ac46'))]; [c.bola((-.43 + i * .035, .375, -.14 + .03 * (i % 2)), .02, '#4a200e') for i in range(4)]; gente(c, -.20, -.34, '#2fa79a', .10, '#9a5a38'); [c.bola((.38 + .16 * i, .17, -.36 + .10 * i), (.085, .11, .085), '#d8b880', risca=palha()) for i in range(2)]; c.cil((.32, .09, -.06), .07, .15, '#a8502a', .055); [c.bola((.32 + .03 * sc(i * 2)[0], .26, -.06 + .03 * sc(i * 2)[1]), .035, '#f2e2c8') for i in range(4)]
    c.em(.28, .0, .46, -.12); c.bola((0, .05, 0), (.50, .10, .11), '#8a5a34', corta=.0); c.bola((0, .10, 0), (.42, .05, .075), '#3a2214'); [c.bola((-.2 + i * .13, .13, 0), (.06, .05, .055), ('#c2502a', '#6a3218', '#e2ac46', '#6a3218')[i]) for i in range(4)]; c.em(0, 0, 0); palmeira(c, .62, -.40, .5, .05); moita(c, -.70, -.40, .13, '#3f7a4a')
@mon
def xoco(c):
    chao(c, '#5a8a4a', '#6a4a2a'); c.caixa((-.24, .07, -.30), (.98, .12, .66), '#a89478', risca=tijolo(.16, .06)); c.caixa((-.24, .30, -.34), (.80, .36, .44), '#efe6d2', risca=lambda q, k, N: np.where((np.abs(q[:, 1] - .42) < .035)[:, None], cor('#c2382a'), k)); c.telha((-.24, .47, -.34), (.98, .40, .66), '#c8a058', risca=palha()); porta(c, -.36, .13, -.115, .16, .26)
    [c.pau((.18 + s * .27, .0, .34), (.18 + s * .27, .66, .30), .022, '#7a5230') for s in (-1, 1)]; [c.pau((-.13, y, .32), (.49, y, .32), .018, '#8a6038') for y in (.12, .62)]
    P = [cor(k) for k in ('#1f9a80', '#2fb86a', '#d8432e', '#f0b83a', '#2f6ab0')]
    c.caixa((.18, .37, .325), (.46, .46, .02), '#ffffff', redondo=.004, risca=lambda q, k, N: np.array(P)[(np.floor((q[:, 1] + .02 * np.abs(np.sin(q[:, 0] * 48))) / .062)).astype(int) % 5]); [c.bola((.0 + i * .06, .12, .335), (.022, .055, .012), ('#2fb86a', '#1f9a80')[i % 2]) for i in range(7)]
    gente(c, .56, .46, '#c2382a', pele='#9a5a38'); [c.pau((-.52, .02, .42), (-.52 + .16 * sc(1.1 + i * .3)[0], .40, .42 + .04 * i), .012, ('#2fb86a', '#1f9a80', '#d8432e', '#2f6ab0', '#f0b83a')[i], .028) for i in range(5)]; c.cil((-.52, .0, .42), .075, .13, '#a8502a', .06); palmeira(c, .78, -.34, .7, -.05); moita(c, -.82, .0, .14, '#3f7a4a'); moita(c, .60, -.10, .10, '#4f8f4a')
@mon
def itzli(c):
    chao(c, '#5a8a4a', '#6a4a2a'); c.caixa((0, .035, 0), (1.44, .06, 1.02), '#c8b48c'); c.caixa((0, .068, .0), (1.30, .02, .40), '#d8a25e')
    for s, h in ((-1, .46), (1, .24)): c.caixa((0, h / 2 + .03, s * .38), (1.30, h, .24), '#b0a488', risca=tijolo(.14, .08, '#6a6250')); c.caixa((0, .10, s * .24), (1.30, .10, .10), '#c0b496'); c.caixa((0, h + .05, s * .38), (1.36, .05, .29), '#c2382a'); [c.caixa((x, h + .11, s * .38), (.10, .08, .16), '#e6dcc4') for x in (-.5, -.17, .17, .5)]
    c.toro((0, .38, -.21), .10, .034, '#e0d4b4', 'x'); c.caixa((0, .38, -.29), (.07, .08, .10), '#b0a488'); c.bola((.18, .36, -.04), .055, '#3a2418', brilho=.6); gente(c, .34, .02, '#2fa79a', .07, '#9a5a38'); gente(c, -.36, .06, '#d8432e', .07, '#9a5a38'); [c.pau((s * .66, .28, .38), (s * .66, .52, .38), .012, '#7a5230').bola((s * .66, .56, .38), (.04, .08, .02), '#2fb86a') for s in (-1, 1)]; [c.caixa((x, .60, -.38), (.12, .13, .10), '#8a7a62').bola((x, .70, -.38), .03, '#ff9a34', luz=1.4) for x in (-.33, .33)]; palmeira(c, -.84, -.40, .72); palmeira(c, .86, -.36, .6, -.05)
@mon
def citlali(c):
    chao(c, '#5a8a4a', '#6a4a2a')
    for i in range(5): w = 1.28 - i * .22; c.caixa((0, .06 + i * .13, -.12), (w, .13, w * .86), '#b8ac90' if i % 2 else '#c8bc9e', risca=tijolo(.12, .065, '#6f664f', .06)); c.caixa((0, .125 + i * .13, -.12), (w + .025, .022, w * .86 + .025), '#c2442e')
    [c.caixa((0, .03 + i * .058, .48 - i * .048), (.27, .06, .07), '#e6dcc4') for i in range(11)]; [c.pau((s * .165, .04, .54), (s * .165, .68, .03), .035, '#c2442e') for s in (-1, 1)]; c.caixa((0, .80, -.18), (.34, .24, .22), '#e8dcc4'); porta(c, 0, .69, -.065, .12, .17); c.caixa((0, .945, -.18), (.40, .06, .28), '#2fa79a'); c.caixa((0, 1.0, -.18), (.28, .06, .16), '#c2442e')
    c.bola((0, 1.14, -.18), .065, '#ffe9a0', luz=1.7); [c.pau((0, 1.14, -.18), (.15 * sc(i * TAU / 8)[0], 1.14 + .15 * sc(i * TAU / 8)[1], -.18), .016, '#ffd35a', .003, luz=1.5) for i in range(8)]; [fogo(c, s * .24, .70, .02, .7) for s in (-1, 1)]; palmeira(c, -.84, .10, .52); palmeira(c, .82, .14, .46, -.04); moita(c, -.60, .56, .10, '#3f7a4a')
# ------------------------------ Entre os Rios ------------------------------
barro = lambda c: chao(c, '#b8935a', '#8a6438')
@mon
def zizi(c):
    barro(c); c.caixa((.26, .20, -.32), (.70, .40, .42), '#a8703e', risca=tijolo(.12, .06, '#5a3820')); c.bola((.26, .38, -.32), (.33, .20, .20), '#b57a46', corta=.38, risca=tijolo(.12, .06, '#5a3820')); [c.bola((.10 + i * .30, .10, -.115), (.075, .10, .03), '#ff9a34', luz=1.6) for i in range(2)]; fumo(c, .26, .56, -.32)
    [c.caixa((-.62 + (i % 4) * .165, .045 + .075 * (i // 4), -.24 + .10 * ((i // 4) % 2)), (.15, .068, .20), '#c98a50' if i % 3 else '#b8743e') for i in range(12)]; c.cil((-.10, -.01, .38), .33, .05, '#6a4426', .31); c.bola((-.10, .025, .38), (.30, .04, .28), '#7a4c2a', brilho=1.2, risca=lambda q, k, N: k * (.72 + .5 * ru(q, 18))[:, None]); gente(c, -.08, .36, '#2f5aa8', .03, '#a86a40'); [c.caixa((.46 + .17 * (i % 2), .03, .22 + .15 * (i // 2)), (.14, .05, .11), '#d09a5c') for i in range(6)]; [c.pau((-.66, .0, .34), (-.66 + .05 * i, .30, .30 + .02 * i), .010, '#8aa04a', .004) for i in range(-2, 3)]; palmeira(c, .82, -.10, .64, -.06); palmeira(c, -.84, -.46, .7)
@mon
def puzur(c):
    barro(c)
    for x, z, r, h in ((-.36, -.30, .28, .40), (.24, -.36, .31, .50), (.62, .02, .22, .30)): c.cil((x, .0, z), r, h, '#c8a068', r * .96, risca=tijolo(.13, .07, '#8a6438', .05)); c.bola((x, h, z), (r * .96, r * 1.05, r * .96), '#d8b47c', corta=h - .01, risca=lambda q, k, N: k * (.88 + .16 * ru(q, 16))[:, None]); c.cil((x, h + r * 1.0, z), .045, .05, '#8a5a34'); c.caixa((x, .15, z + r - .01), (.13, .20, .05), '#5a3820')
    [c.pau((.44 + s * .04, .0, .02), (.36 + s * .04, .62, -.14), .012, '#7a5230') for s in (-1, 1)]; c.cone((-.12, .0, .34), .26, .22, '#e8b84a', risca=lambda q, k, N: k * (.74 + .5 * ru(q, 80))[:, None]); c.cil((.22, .0, .46), .10, .15, '#9a6a3a', .11, risca=tabua(.05)); c.bola((.22, .15, .46), (.095, .05, .095), '#eec25a'); [c.bola((-.60 + i * .17, .085, .26 + .05 * i), (.09, .10, .08), '#d6bd8c') for i in range(2)]; gente(c, .44, .54, '#2f5aa8', .0, '#a86a40'); [c.pau((-.76, .0, .02 + .04 * i), (-.78 + .02 * i, .32, .02 + .05 * i), .007, '#e2b84a').bola((-.78 + .02 * i, .35, .02 + .05 * i), (.014, .05, .014), '#f0c85a') for i in range(4)]; palmeira(c, -.80, -.36, .66)
@mon
def adad(c):
    barro(c); c.caixa((-.08, .26, -.20), (.98, .52, .62), '#c79a62', risca=tijolo(.15, .075, '#8a6438', .05)); c.caixa((-.08, .53, -.20), (1.04, .05, .68), '#a87a48'); c.caixa((-.08, .56, -.20), (.94, .03, .58), '#6f8f46', risca=lambda q, k, N: k * (.7 + .6 * ru(q, 30))[:, None]); porta(c, -.26, .0, .12, .16, .30); janela(c, .16, .28, .12); [c.pau((-.5 + i * .16, .47, .11), (-.5 + i * .16, .47, .20), .018, '#7a5230') for i in range(6)]
    def cabra(x, y, z, t, v=1): c.bola((x, y + .13, z), (.10, .06, .05), t); [c.pau((x + a, y, z + b), (x + a, y + .11, z + b), .012, t) for a in (-.06, .06) for b in (-.025, .025)]; c.pau((x + .08 * v, y + .15, z), (x + .13 * v, y + .22, z), .024, t).bola((x + .155 * v, y + .235, z), (.042, .026, .024), t); [c.pau((x + .14 * v, y + .255, z + d), (x + .09 * v, y + .33, z + d * 1.6), .010, '#5a4a38', .003) for d in (-.014, .014)]; c.bola((x + .17 * v, y + .20, z), (.012, .025, .010), '#efe6d2')
    cabra(-.34, .575, -.12, '#efe6d6'); cabra(.16, .575, -.26, '#6a4630', -1); cabra(.0, .575, .02, '#c8a478'); cabra(.60, .02, .42, '#efe6d6', -1); [c.pau((.46 + s * .05, .0, .30), (.42 + s * .05, .62, .02), .014, '#7a5230') for s in (-1, 1)]; [c.pau((.374 + .02 * i * 0 + (.455 - .374) * (1 - i / 6), .06 + i * .095, .285 - i * .045), (.474 + (.555 - .474) * 0 + .03 * (1 - i / 6), .06 + i * .095, .285 - i * .045), .010, '#7a5230') for i in range(6)]
    gente(c, .28, .575 * 0 + .62, '#8a5a34', .0, '#a86a40'); palmeira(c, -.82, -.30, .8); moita(c, -.68, .42, .12, '#7a8f4a'); c.cil((-.44, .0, .52), .11, .06, '#8a5a34'); c.cil((-.44, .045, .52), .09, .02, '#2a6a86')
@mon
def kubau(c):
    barro(c)
    for i, (w, h, t) in enumerate(((1.30, .20, '#a8743f'), (1.0, .18, '#b98a50'), (.70, .16, '#c99c60'))): y = (0, .20, .38)[i]; c.caixa((0, y + h / 2, -.14), (w, h, w * .84), t, risca=lambda q, k, N, t=t: k * (.78 + .3 * (np.sin(np.where(np.abs(N[:, 0]) > .5, q[:, 2], q[:, 0]) * 62) > -.6))[:, None]); c.caixa((0, y + h, -.14), (w + .03, .03, w * .84 + .03), '#e2bd80')
    [c.caixa((0, .03 + i * .058, .60 - i * .062), (.26, .06, .08), '#e0b880') for i in range(9)]; c.caixa((0, .68, -.18), (.44, .26, .32), '#2a52b8', risca=tijolo(.09, .045, '#122456')); c.caixa((0, .825, -.18), (.50, .04, .38), '#e2ac46'); [c.caixa((-.2 + i * .10, .865, -.02), (.055, .05, .05), '#f0e2c0') for i in range(5)]; porta(c, 0, .55, -.015, .14, .20); [c.bola((s * .15, .70, -.015), (.03, .03, .012), '#ffd35a') for s in (-1, 1)]
    [c.cil((s * .30, .39, .20), .035, .10, '#c08a34', .055) for s in (-1, 1)]; [fogo(c, s * .30, .48, .20, .8) for s in (-1, 1)]; [c.bola((s * .60, .11 + .0, .46), (.11, .12, .11), '#8a5a34', risca=lambda q, k, N: np.where((np.abs(np.abs(q[:, 1] - .11) - .05) < .014)[:, None], cor('#e2ac46'), k * (.8 + .3 * (np.sin(np.arctan2(q[:, 2] - .46, q[:, 0]) * 9) > 0))[:, None])) for s in (-1, 1)]; palmeira(c, -.86, .10, .6); palmeira(c, .86, .08, .54, -.05); c.bola((0, .90, -.18), (.10, .10, .10), '#ffd35a', corta=.86, brilho=.8)
ORDEM = ['tita', 'gaio', 'severo', 'domicia', 'nicon', 'melita', 'licas', 'timandra', 'ipi', 'nefret', 'hori', 'merit', 'orm', 'gudrun', 'ulf', 'ragna', 'tochtli', 'xoco', 'itzli', 'citlali', 'zizi', 'puzur', 'adad', 'kubau']
def faz(n, px=296, k=2):
    c = Cena(); M[n](c); im, _ = c.pinta(px * k); a = im[..., 3:]; pre = im[..., :3] * a; r = lambda q: q.reshape(px, k, px, k, -1).mean((1, 3)); A2 = r(a); cor2 = r(pre) / np.maximum(A2, 1e-4); return Image.fromarray((np.clip(np.dstack([cor2, A2]), 0, 1) * 255).astype(np.uint8), 'RGBA')
def esfuma(im):   # a sombra que chega à beira da casa da folha acaba-se antes dela (senão vê-se o corte no mapa)
    a = np.asarray(im).astype(np.float32).copy(); u = (np.arange(a.shape[1]) + .5) / a.shape[1]; r = np.clip((1 - u) / .13, 0, 1); m = r * r * (3 - 2 * r) * np.clip(u / .05, 0, 1); k = np.clip((a[..., 3] - 190) / 50, 0, 1)
    a[..., 3] *= k + (1 - k) * m[None, :]; return Image.fromarray(a.astype(np.uint8), 'RGBA')
if __name__ == '__main__':
    a = sys.argv[1:]; prev = a[a.index('--prev') + 1] if '--prev' in a else None; nomes = [x for x in a if x in M] or ([] if '--junta' in a else ORDEM); T = prev or os.path.join(os.environ.get('TMPDIR', '/tmp'), 'paradas')
    os.makedirs(T, exist_ok=True)
    for n in nomes: faz(n).save(os.path.join(T, n + '.png')); print(n, flush=True)
    if not prev or '--junta' in a:
        px = 256; F = Image.new('RGBA', (px * 6, px * 4))   # cada terra é uma coluna; as quatro paradas dela, de cima para baixo
        for i, n in enumerate(ORDEM): F.paste(esfuma(Image.open(os.path.join(T, n + '.png')).crop((18, 8, 274, 264))), ((i // 4) * px, (i % 4) * px))
        S = os.path.join(A, 'paradas.webp'); F.save(S, quality=86, method=6, exact=False); print(S, F.size, os.path.getsize(S) // 1024, 'KB')
