# grego_corte_plano: the flat art of the Greek palace that is lived in — «o marfim e o mar», after the feast: the frieze of the komos,
# the floor's middle in pebbles (a vine, four dolphins, a ship), the small owls of the study and the chamber, the striped weave.
#   VENV/bin/python arte/nobre/povos/grego_corte_plano.py [komos mosaico corujas listas …] [--pesa | --grava]
# The people of the frieze are drawn by grego_vaso.py. The pack: js/nobre-grego-corte-2.js, the second group (planos/vitrine.md §3).
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
from relevo import *
import skia
from math import cos, sin, pi, radians
from scipy import ndimage as nd
import motivos as mo
import mosaico as ms
from afresco import veios
from oficina import Oficina, M
from grego_vaso import *

MARFIM, VERM, AZUL, CEU, OCRE, CREME, MEL = '#e9dfc6', '#8f3a28', '#1f3f6e', '#5f86b4', '#d8a852', '#f3ead4', '#c9983f'
of = Oficina('grego', '#e9e3d8', '#9a958e', '#ddd3c2', AZUL, '#f0c674', .33, 4.0, grupo='corte'); DIR = of.dir
L_KOMOS, H_KOMOS, CHAO, E, FORCA = 4.0, .72, .062, .298, 1.25     # (two strips of 4 m that follow each other: 8 m with no figure twice)

PANO = dict(creme=tecido(CREME, '#2c4f82', CREME), cremev=tecido(CREME, '#8f3a28', CREME, '#c0705a'), azul=tecido(CEU, CREME, '#8f3a28', dentes=True), ocre=tecido(OCRE, '#8f3a28', CREME), veu=tecido(CEU, CREME, '#8f3a28', barra_topo=True, dentes=True), azule=tecido('#3f679b', OCRE, '#2c4f82', '#a9c0d6'), ocrep=tecido('#e0b768', '#2c4f82', CREME, '#a9632f'), oliva=tecido('#8d9164', CREME, '#4f5a34', dentes=True), mar=tecido('#aec3d6', '#2c4f82', CREME, '#e9eef2'), lisa=tecido('#e6cfa2', '#a9632f'), rosa=tecido('#d8a083', CREME, '#8f3a28'))
HERA = dict(fita='#7d8f4a'); PELE_F, PELE_M = '#f2e6cc', '#e3c39c'
CAB = dict(preto=('#3a241b', '#1e110d', '#6b4a38'), castanho=('#5f3826', '#321c13', '#925f3c'), louro=('#a8742f', '#6b4318', '#d9a95e'), cinza=('#b3a896', '#7a6f60', '#ded5c4'), ruivo=('#8a4726', '#4a2212', '#bd7440'))
def cab(n, **k): a, b, c = CAB[n]; return dict(cabelo=a, cacho=a, barba=a, mecha=b, claro=c, **k)


def velho(V, x):
    """The oldest of them, the best mantle and the last to leave: on his staff, his cup held out for more."""
    f = Figura(V, x, CHAO, E, pele=PELE_M, torso=9, arco=-.02, coxa=(-108, -72), canela=(-112, -98), pe=(-22, 0), pesc=4, olha=6, gordo=1.02); f.leva('t', (.32, .42), -1, 80).leva('f', (.52, .30), -1, 10)
    m = f.palma('t'); V.traco(cur([f.m(A(m[0] + .06, -.905)), f.m(m + A(.0, -.30)), f.m(m + A(-.01, .20)), f.m(m + A(.03, .28))]), .0066, V.linha); V.traco(cur([f.m(A(m[0] + .06, -.90)), f.m(m + A(.0, -.30)), f.m(m + A(-.01, .20)), f.m(m + A(.03, .275))]), .0044, LENHA, .003)
    f.perna('t', '#6b4326').perna('f', '#6b4326'); f.braco('t', 'segura', nivel=.0046); f.saia(PANO['creme'], [(-.20, -.05), (-.24, -.40), (-.33, -.76)], [(.18, -.05), (.24, -.36), (.23, -.78)], n=9, seed=4); f.corpete(PANO['creme'], seed=4)
    pano(V, f.m([(-.16, .40), (-.21, .12), (-.24, -.18), (-.30, -.52)]), f.m([(-.02, .42), (.14, .16), (.25, -.14), (.16, -.62)]), PANO['azule'], 9, 7, .0044, cai=.22, barra=.018, pernas=[(f.m(f.anca[1]), f.m(f.joe[1]), .024)], nivel=.0046)
    f.cabeca(cab('cinza', **HERA), cabelo='curto', barba=1.1, fita='louro', nariz=1.4, testa=.5); fita_pano(V, f.m([(-.19, .44), (-.10, .46), (.02, .32), (.12, .14), (.20, .02)]), np.array([.09, .13, .12, .10, .06]) * E, PANO['azule'], 4, 5, nivel=.0062, barra=0); f.braco('f', 'segura'); f.manga('f', PANO['creme'], .5, .08); q = f.m(f.palma('f', .07)); taca(V, q + A(.004, .008), .14, E * 1.15)


def tamboreira(V, x):
    """She beats the drum high behind her and looks back at those who follow."""
    f = Figura(V, x, CHAO, E, fem=True, pele=PELE_F, torso=-4, arco=.03, coxa=(-104, -58), canela=(-122, -100), pe=(-34, 4), braco=(152, 12), ante=(96, 58), mao=(70, 72)); f.perna('t').perna('f')
    f.saia(PANO['cremev'], [(-.18, -.06), (-.26, -.38), (-.50, -.70)], [(.19, -.03), (.34, -.30), (.30, -.80)], n=12, seed=9); f.corpete(PANO['cremev'], seed=5, ate=.17); f.cinto('#8f3a28', .024)
    f.braco('t', 'abre', nivel=.0062); f.manga('t', PANO['cremev'], .62, .13, seed=6); f.cabeca(cab('preto'), volta=True, cabelo='longo', fita=1, boca=.6); p = f.m(f.palma('t', .08)); tamborim(V, p + A(-.012, .012), .060, 12); f.braco('f', 'abre'); f.manga('f', PANO['cremev'], .62, .13, seed=8)


def dancarino(V, x):
    """He dances with both arms up, one knee high."""
    f = Figura(V, x, CHAO, E, pele=PELE_M, torso=-11, arco=.02, coxa=(-100, -12), canela=(-97, -104), pe=(0, -24), braco=(148, 36), ante=(66, 84), mao=(96, 60), olha=10); f.perna('t').perna('f')
    fita_pano(V, f.m([(-.12, .47), (-.30, .40), (-.44, .24), (-.58, .14), (-.68, -.08)]), np.array([.10, .15, .20, .23, .22]) * E, PANO['ocre'], 4, 3, nivel=.0030)
    f.saia(PANO['azul'], [(-.19, -.04), (-.27, -.28), (-.33, -.44)], [(.18, .02), (.42, -.04), (.45, -.32)], n=9, seed=2); f.corpete(PANO['azul'], seed=2); f.cinto(OCRE); f.braco('t', 'abre'); f.manga('t', PANO['azul'], .36, .05); f.cabeca(cab('castanho', **HERA), cabelo='crespo', barba=.7, fita='louro', boca=.7); f.braco('f', 'vira'); f.manga('f', PANO['azul'], .36, .05)


def flautista(V, x):
    """The young woman who leads them all with the double flute."""
    f = Figura(V, x, CHAO, E * .985, fem=True, pele=PELE_F, torso=2, arco=.02, coxa=(-101, -66), canela=(-116, -98), pe=(-26, 2), olha=-2); b = f.boca(); f.leva('t', b + R(-9) * .30 - R(80) * .045, -1, 62).leva('f', b + R(-24) * .36 - R(70) * .050, -1, 52); f.perna('t').perna('f'); f.braco('t', 'toca', nivel=.0050)
    f.saia(PANO['ocrep'], [(-.18, -.05), (-.23, -.38), (-.42, -.78)], [(.18, -.04), (.29, -.32), (.26, -.81)], n=12, seed=13); f.corpete(PANO['ocrep'], seed=3, ate=.15)
    fita_pano(V, f.m([(-.13, .47), (-.20, .32), (-.30, .10), (-.44, -.14), (-.52, -.40)]), np.array([.07, .11, .15, .19, .22]) * E, PANO['azul'], 4, 8, nivel=.0056)
    f.cabeca(cab('louro'), cabelo='coque', fita=1, boca=.3); flauta(V, f.m(b), -9 , -24, .60, E * .985); f.braco('f', 'toca'); f.manga('f', PANO['ocrep'], .6, .12, seed=4)


def equilibrista(V, x):
    """He carries the jug on his open palm and does not look at it: he looks to see who is looking."""
    f = Figura(V, x, CHAO, E, pele=PELE_M, torso=-8, arco=.03, coxa=(-112, -44), canela=(-93, -124), pe=(0, -38), braco=(172, 22), ante=(196, 74), mao=(188, 20), gordo=1.04); f.perna('t').perna('f')
    f.saia(PANO['oliva'], [(-.20, -.04), (-.31, -.26), (-.34, -.42)], [(.18, .0), (.36, -.14), (.36, -.38)], n=9, seed=21); f.corpete(PANO['oliva'], seed=8); f.cinto('#8f3a28'); f.braco('t', 'abre', vira_mao=True); fita_pano(V, f.m([f.cot[0] + A(.10, .05), f.cot[0] + A(.0, .055), f.cot[0] + A(-.04, -.16), f.cot[0] + A(-.03, -.46)]), np.array([.09, .13, .17, .20]) * E, PANO['azule'], 4, 6, nivel=.0066); f.manga('t', PANO['oliva'], .34, .05)
    f.cabeca(cab('ruivo', **HERA), volta=True, cabelo='curto', barba=.35, fita='louro', boca=.5); f.braco('f', 'abre', vira_mao=True); f.manga('f', PANO['oliva'], .36, .05); p = f.m(f.palma('f', .085)); jarro(V, p + A(0, .006), .10, E * .92)


def archote(V, x):
    """The boy of the house grown tall this year runs ahead with the torch and calls the others on."""
    f = Figura(V, x, CHAO, E, pele=PELE_M, torso=10, coxa=(-138, -34), canela=(-150, -92), pe=(-52, 6), braco=(-152, 40), ante=(-100, 74), mao=(-80, 40), gordo=.94); f.perna('t', '#6b4326').perna('f', '#6b4326')
    fita_pano(V, f.m([(-.02, .49), (-.24, .42), (-.44, .46), (-.66, .34), (-.86, .38)]), np.array([.12, .24, .30, .34, .34]) * E, PANO['azule'], 5, 12, nivel=.0028); f.braco('t', 'vira', nivel=.0044); f.saia(PANO['creme'], [(-.20, -.06), (-.36, -.22), (-.46, -.32)], [(.18, -.02), (.34, -.12), (.34, -.34)], n=9, seed=15); f.corpete(PANO['creme'], seed=9); f.cinto('#8f3a28')
    p = f.m(f.palma('f', .06)); tocha(V, p, radians(-14), E); f.cabeca(cab('louro'), volta=True, cabelo='curto', fita=1, boca=.6); f.braco('f', 'segura'); f.manga('f', PANO['creme'], .34, .05); V.forma(cur(f.m([(.04, .455), (.01, .475), (-.02, .455), (.01, .435)]), 4, True), '#d9a23f', larg=.004, nivel=.007, linha=.8)


def lirista(V, x):
    """He walks singing, his head thrown back, the long lyre at his side."""
    f = Figura(V, x, CHAO, E, pele=PELE_M, torso=-5, arco=.02, coxa=(-104, -72), canela=(-114, -96), pe=(-24, 0), olha=20, pesc=-6); f.leva('t', (.30, .24), -1, 70).leva('f', (.235, .02), -1, 20); f.perna('t').perna('f')
    f.saia(PANO['ocre'], [(-.20, -.05), (-.24, -.40), (-.37, -.78)], [(.18, -.05), (.25, -.36), (.23, -.80)], n=10, seed=31); f.corpete(PANO['ocre'], seed=31); pano(V, f.m([(-.17, .42), (-.22, .10), (-.25, -.20), (-.34, -.56)]), f.m([(-.05, .43), (.10, .10), (.25, -.18), (.12, -.66)]), PANO['creme'], 9, 32, .0044, cai=.25, pernas=[(f.m(f.anca[1]), f.m(f.joe[1]), .024)], nivel=.0046)
    f.braco('t', 'vira', nivel=.0052); f.cabeca(cab('castanho', **HERA), cabelo='longo', barba=.25, fita='louro', boca=1.4); barbito(V, f.m((.27, .02)), radians(-8), E * .92); f.braco('f', 'toca', nivel=.0075); fita_pano(V, f.m([(-.20, .44), (-.13, .47), (-.04, .30), (-.02, .10), (-.02, -.10)]), np.array([.08, .12, .12, .13, .15]) * E, PANO['creme'], 4, 35, nivel=.0072); f.manga('f', PANO['ocre'], .42, .07, nivel=.0085)


def do_veu(V, x):
    """On the balls of her feet, her mantle caught by its two ends and full of air over her head."""
    f = Figura(V, x, CHAO, E, fem=True, pele=PELE_F, torso=5, arco=-.02, coxa=(-112, -62), canela=(-126, -106), pe=(-42, -30), braco=(168, 8), ante=(118, 52), mao=(110, 60), sobe=.012); a, b = f.pun[0] + A(-.03, .06), f.pun[1] + A(.03, .06); topo = f.cab + A(-.01, .30)
    arco = cur([a + A(-.05, -.42), a + A(-.05, -.10), a + A(.05, .14), topo, b + A(-.05, .12), b + A(.06, -.10), b + A(.03, -.40)], 14); fita_pano(V, f.m(arco), np.array([.17, .11, .15, .19, .15, .11, .15]) * E, PANO['veu'], 5, 41, nivel=.0026, alto=.0034, barra=.012, solto=True); f.perna('t').perna('f')
    f.saia(PANO['creme'], [(-.18, -.06), (-.30, -.36), (-.58, -.66)], [(.18, -.03), (.32, -.32), (.30, -.76)], n=13, seed=42); f.corpete(PANO['creme'], seed=43, ate=.18); f.braco('t', 'segura', nivel=.0064); f.manga('t', PANO['creme'], .6, .12); f.cabeca(cab('castanho'), cabelo='preso', fita=1, boca=.3); f.braco('f', 'segura', nivel=.0064); f.manga('f', PANO['creme'], .6, .12)


def copeiro(V, x):
    """A youth bends to fill his jug at the great bowl."""
    f = Figura(V, x, CHAO, E, vira=True, pele=PELE_M, torso=24, coxa=(-112, -70), canela=(-100, -104), pe=(-6, 0), pesc=8, olha=-14, gordo=.96); f.leva('t', (.52, .30), -1, 20).leva('f', (.42, .20), -1, 0); f.perna('t').perna('f'); f.braco('t', 'vira', nivel=.0046)
    f.saia(PANO['rosa'], [(-.19, -.06), (-.28, -.28), (-.32, -.44)], [(.18, -.04), (.28, -.22), (.28, -.44)], n=8, seed=51); f.corpete(PANO['rosa'], seed=52); f.cinto('#2c4f82'); f.cabeca(cab('preto'), cabelo='crespo', fita=1); p = f.m(f.palma('f', .06)); k = E * .86; jarro(V, p - mo.poe([(.135, .27)], 0, 0, .50, k)[0], .50, k, alca=1); f.braco('f', 'segura', nivel=.0080); f.manga('f', PANO['rosa'], .4, .05)


def dois_amigos(V, x):
    """Two friends, one held up by the other, a cup still full between them."""
    g = Figura(V, x + .165, CHAO, E * .985, pele='#dcb78c', torso=9, coxa=(-100, -64), canela=(-108, -94), pe=(-16, 0), braco=(-176, -6), ante=(-160, 62), mao=(None, 40), olha=8); f = Figura(V, x, CHAO, E * 1.01, pele=PELE_M, torso=17, arco=-.02, coxa=(-120, -72), canela=(-118, -112), pe=(-30, -8), braco=(-130, 2), ante=(-96, -4), mao=(-86, -20), pesc=10, olha=-10)
    g.perna('t').perna('f'); g.saia(PANO['azule'], [(-.19, -.05), (-.26, -.30), (-.28, -.46)], [(.18, -.03), (.33, -.22), (.33, -.44)], n=8, seed=61); g.corpete(PANO['azule'], seed=62); g.cinto(OCRE); g.cabeca(cab('preto', **HERA), cabelo='curto', barba=.5, fita='louro', boca=.6); g.braco('f', 'segura'); g.manga('f', PANO['azule'], .36, .05); taca(V, g.m(g.palma('f', .07)) + A(0, .008), -.10, E * 1.15)
    f.perna('t').perna('f'); f.braco('t', 'abre', nivel=.0044); f.saia(PANO['creme'], [(-.20, -.05), (-.31, -.36), (-.42, -.62)], [(.18, -.05), (.23, -.34), (.20, -.68)], n=10, seed=63); f.corpete(PANO['creme'], seed=64); f.cinto('#8f3a28'); f.cabeca(cab('ruivo'), cabelo='crespo', barba=.9, boca=.4); f.braco('f', 'abre', nivel=.0066); f.manga('f', PANO['creme'], .46, .07)


def das_castanholas(V, x):
    """She turns on one foot between two clappers, her hair and her hem still coming round."""
    f = Figura(V, x, CHAO, E, fem=True, pele=PELE_F, torso=-12, arco=.04, coxa=(-96, -40), canela=(-98, -132), pe=(-20, -50), braco=(196, 30), ante=(110, 20), mao=(96, 40), pesc=-10, olha=16); f.perna('t').perna('f')
    f.saia(PANO['ocre'], [(-.19, -.04), (-.36, -.34), (-.62, -.62)], [(.19, .0), (.40, -.22), (.52, -.64)], n=14, seed=71, barra=.026); f.corpete(PANO['ocre'], seed=72, ate=.19); f.cinto('#2c4f82', .024); f.braco('t', 'segura'); f.manga('t', PANO['ocre'], .6, .13); f.cabeca(cab('ruivo'), cabelo='longo', fita=1, boca=.6); f.braco('f', 'segura'); f.manga('f', PANO['ocre'], .6, .13)
    for l in 'tf': i = 'tf'.index(l); crotalos(V, f.m(f.palma(l, .06)), f.am[i], E * 1.1)


def da_anfora(V, x):
    """The strongest carries the last jar home on his shoulder."""
    f = Figura(V, x, CHAO, E, pele=PELE_M, torso=11, arco=.01, coxa=(-110, -62), canela=(-116, -98), pe=(-26, 2), braco=(148, -52), ante=(66, -160), mao=(40, -190), gordo=1.10, pesc=6, olha=-6); f.perna('t', '#6b4326').perna('f', '#6b4326'); anfora(V, f.m(f.omb[0] + A(.10, .06)), .62, E * .98, .0044); f.braco('t', 'vira', nivel=.0085); f.saia(PANO['azul'], [(-.20, -.05), (-.31, -.26), (-.34, -.42)], [(.19, -.03), (.35, -.20), (.36, -.42)], n=9, seed=81); f.corpete(PANO['azul'], seed=82); f.cinto('#8f3a28')
    f.manga('t', PANO['azul'], .34, .05); f.cabeca(cab('preto', **HERA), cabelo='crespo', barba=.6, fita='louro'); f.braco('f', 'segura', nivel=.0080); f.manga('f', PANO['azul'], .34, .05, nivel=.0088)


def da_grinalda(V, x):
    """She runs with the end of a garland, and it comes after her over her shoulder like a wave."""
    f = Figura(V, x, CHAO, E * .97, fem=True, pele=PELE_F, torso=9, coxa=(-120, -48), canela=(-140, -94), pe=(-46, 2), braco=(-168, 22), ante=(150, 58), mao=(140, 50), olha=6); f.perna('t').perna('f'); f.braco('t', 'segura', nivel=.0044)
    f.saia(PANO['mar'], [(-.19, -.05), (-.36, -.32), (-.62, -.60)], [(.18, -.03), (.38, -.22), (.34, -.78)], n=13, seed=91); f.corpete(PANO['mar'], seed=92, ate=.17); f.cinto('#8f3a28', .024); f.manga('t', PANO['mar'], .55, .12); f.cabeca(cab('castanho'), cabelo='coque', fita=1, boca=.6); a, b = f.m(f.palma('t')), f.m(f.palma('f')); C = cur([a + A(-.075, -.150), a + A(-.050, -.075), a, a + A(.05, .045), (a + b) / 2 + A(0, .045), b + A(-.04, .012), b, b + A(.030, -.050), b + A(.035, -.115)], 9); ramo(V, C, .017, 7); f.braco('f', 'segura', nivel=.0080); f.manga('f', PANO['mar'], .55, .12)


def cesteira(V, x):
    """She goes straight under the basket on her head, one hand to it, the other gathering her gown out of her feet's way."""
    e = E * .94; f = Figura(V, x, CHAO, e, fem=True, pele=PELE_F, torso=1, arco=.02, coxa=(-98, -72), canela=(-110, -97), pe=(-20, 0), braco=(-104, 48), ante=(-60, 128), mao=(-60, 118)); f.perna('t').perna('f')
    f.saia(PANO['azul'], [(-.18, -.05), (-.22, -.38), (-.36, -.78)], [(.18, -.04), (.25, -.34), (.23, -.82)], n=12, seed=101); f.corpete(PANO['azul'], seed=102, ate=.17); f.cinto(OCRE, .024); f.braco('t', 'segura', nivel=.0064); f.manga('t', PANO['azul'], .55, .10); fita_pano(V, f.m([(-.17, .44), (-.19, .24), (-.22, .0), (-.20, -.30)]), np.array([.08, .11, .14, .17]) * e, PANO['ocre'], 4, 103, nivel=.0060)
    f.cabeca(cab('preto'), cabelo='preso', fita=1); p = f.m(f.cab + A(-.015, .150)); g = em(p, 0, e)
    for X, Y, r, c in ((-.13, .075, .046, '#c98a4a'), (.13, .075, .046, '#c98a4a'), (0, .080, .052, '#d9a45e'), (-.065, .115, .040, '#7a3040'), (.065, .115, .040, '#b9632f')): V.forma(g(cur(A(X, Y) + r * np.stack([np.cos(np.arange(10) * pi / 5), .85 * np.sin(np.arange(10) * pi / 5)], 1), 3, True)), c, vol=.003, larg=r * e, nivel=.0075, linha=.8)
    V.forma(g(cur([(-.17, .0), (-.215, .045), (-.25, .10), (-.205, .075), (0, .068), (.205, .075), (.25, .10), (.215, .045), (.17, .0), (0, -.012)], 6, True)), '#c79a55', vol=.004, larg=.05 * e, nivel=.0085); [V.traco(g(cur([(-.20 + z, y), (0, y - .012), (.20 - z, y)])), .005 * e, '#7a5426') for y, z in ((.045, 0), (.022, .015))]; f.braco('f', 'abre', nivel=.0092); f.manga('f', PANO['azul'], .55, .11)


FAIXA_1 = [(velho, .27), (tamboreira, .82), (dancarino, 1.33), (lambda V, x: galgo(V, x, CHAO, .235), 1.60), (flautista, 2.10), (equilibrista, 2.68), (da_grinalda, 3.22), (archote, 3.71)]
FAIXA_2 = [(lirista, .27), (do_veu, .84), (lambda V, x: cratera(V, x, CHAO, .36), 1.32), (copeiro, 1.655), (dois_amigos, 2.04), (das_castanholas, 2.70), (cesteira, 3.22), (da_anfora, 3.68)]


def campo(F, seed):
    """The wall's red under them: laid in with a wide brush, burnished, a little uneven; an ivory moulding below and above."""
    n = ruido(F.ny, F.nx, .20 * F.px, seed, 4); b = ruido(F.ny, F.nx, .020 * F.px, seed + 1, 3); g = np.random.default_rng(seed + 2).standard_normal((F.ny // 1, F.nx)).astype(np.float32); g = nd.gaussian_filter(g, (.8, 26), mode='wrap'); g /= g.std(); F.c *= (1 + n * .16 + b * .06 + g * .028)[..., None]; F.r += n * .08; F.z += b * .00030 + g * .00003


def moldura_komos(F):
    y1 = H_KOMOS; mf = np.clip(F.faixa(0, .052) + F.faixa(.676, y1), 0, 1); F.pinta(mf, MARFIM, 1, .55); F.c *= (1 + ruido(F.ny, F.nx, .05 * F.px, 77, 3) * .10 * mf)[..., None]
    z = np.interp((F.ny - .5 - np.arange(F.ny)) / F.py, [0, .006, .012, .012001, .043, .043001, .050, .052, .0521, .676, .6761, .680, .684, .684001, .706, .706001, .712, y1], [.006, .010, .010, .0045, .0045, .010, .010, .007, 0, 0, .006, .009, .009, .005, .005, .011, .013, .013]).astype(np.float32)[:, None]; F.z = np.where(mf > .5, z, F.z)
    F.pinta(F.faixa(.012, .043), '#24446f', .95, .6); F.pinta(M(F, mo.onda, F.w, .0145, .0405, 66), CREME, .97, .55); of.ovo_dardo(F, .6845, .7055, 104, .006, '#24446f')


def faixa_komos(cena, seed):
    def faz(ppm):
        F = Folha(L_KOMOS, H_KOMOS, ppm, 2, W=2048, H=int(round(ppm * H_KOMOS)), cor=VERM, asp=.62, seed=40); campo(F, 40); V = Vaso(F); n = 4   # (one red under both strips, or the wall shows where they meet)
        r = np.random.default_rng(seed)
        for i in range(n): x = (i + .5) * L_KOMOS / n; u = r.uniform(-1, 1); festao(V, x, x + L_KOMOS / n, .668, .078 + .010 * u * (i < n - 1), 15, seed + i if i < n - 1 else 99)   # (the last one crosses the join: the same in both)
        for i in range(n): laco(V, (i + .5) * L_KOMOS / n, .664, CREME if i % 2 else '#7f9fc4')
        for fig, x in cena: fig(V, x)
        moldura_komos(F); F.mao(.00016, .02); F.gasta('#4a2418', .30, .12, .008); return F.assa(FORCA)
    return faz


# ------------------------------ the owls of the study ------------------------------
def coruja(V, x, y, k, vira=False, gira=0., olho=1, asa=0, cor=('#efe3c6', '#8a6238', '#5d3d24'), seed=1):
    """A little owl standing on a branch, its body in profile and its round face to us. gira: how the head tips (degrees); olho: 1 open, 0 asleep, 2 wide; asa: a wing lifted."""
    s = -1 if vira else 1; f = lambda q: np.asarray(q, float) * [k * s, k] + [x, y]; claro, pardo, escuro = cor; r = np.random.default_rng(seed); disco = lambda X, Y, R_, e=1.: cur(A(X, Y) + R_ * np.stack([e * np.cos(np.arange(14) * pi / 7), np.sin(np.arange(14) * pi / 7)], 1), 3, True)
    V.forma(f(cur([(-.20, .16), (-.36, -.10), (-.33, -.17), (-.24, -.16), (-.10, .06)], 6, True)), pardo, vol=.002, larg=.03, nivel=.0026)   # (the tail)
    if asa: V.forma(f(cur([(-.08, .60), (-.30, .84), (-.62, 1.02), (-.95, 1.06), (-.90, .92), (-.80, .84), (-.78, .74), (-.64, .68), (-.60, .56), (-.44, .50), (-.36, .38), (-.16, .30)], 6, True)), pardo, vol=.003, larg=.03, nivel=.0030); [V.traco(f(cur([(-.16, .54 - i * .045), (-.42 + i * .03, .72 - i * .070), (-.84 + i * .115, .96 - i * .125)])), [.0004, .0026, .0006], claro) for i in range(5)]
    V.forma(f(cur([(-.02, .72), (.20, .62), (.27, .40), (.20, .16), (.06, .03), (-.10, .06), (-.24, .20), (-.26, .42), (-.18, .62)], 7, True)), claro, vol=.006, larg=.05, nivel=.0036)
    for i in range(5):
        for j in range(3): X = .03 + j * .07 - (i % 2) * .02 + .02 * sin(i); Y = .50 - i * .085; V.traco(f([(X, Y), (X + .008, Y - .035)]), [.0004, .0042, .0006], pardo)
    V.forma(f(cur([(-.14, .60), (-.02, .50), (.0, .32), (-.08, .16), (-.26, .02), (-.29, .16), (-.28, .40)], 7, True)), pardo, vol=.004, larg=.035, nivel=.0050)   # (the folded wing)
    for i in range(3): V.traco(f(cur([(-.05 - .06 * i, .30 - .04 * i), (-.13 - .05 * i, .16 - .02 * i), (-.24 - .01 * i, .06 + .05 * i)])), [.0003, .0022, .0004], escuro)
    for i in range(7): X, Y = -.20 + .055 * (i % 3) + .015 * (i // 3), .50 - .085 * (i // 3); V.forma(f(disco(X, Y, .016)), claro, vol=0, larg=.01, nivel=.0058, linha=0, sombra=0)
    for X in (-.02, .10): [V.traco(f(cur([(X, .07), (X + d, .0), (X + d * 1.7, -.055)])), .0052, V.linha) or V.traco(f(cur([(X, .07), (X + d, .0), (X + d * 1.7, -.055)])), .0034, '#d9a23f', .001) for d in (-.028, .0, .030)]
    c = A(.04, .76); g = lambda q: f(mo.poe(np.asarray(q, float), c[0], c[1], radians(gira)))
    V.forma(g(cur([(0, .185), (.15, .200), (.235, .10), (.225, -.06), (.13, -.17), (0, -.195), (-.13, -.17), (-.225, -.06), (-.235, .10), (-.15, .200)], 6, True)), pardo, vol=.006, larg=.045, nivel=.0060)
    for i in range(9): a = .5 + i * .27; V.traco(g([(.14 * cos(a), .10 + .06 * sin(a)), (.15 * cos(a), .125 + .06 * sin(a))]), [.0003, .0028, .0004], claro)
    for q in (-1, 1): V.forma(g(disco(q * .092, -.005, .108)), claro, vol=.002, larg=.03, nivel=.0095, linha=.6, sombra=.15); [V.traco(g([(q * .092 + .070 * cos(a), -.005 + .070 * sin(a)), (q * .092 + .100 * cos(a), -.005 + .100 * sin(a))]), .0010, '#a98457') for a in np.arange(12) * pi / 6]
    for q in (-1, 1):
        if olho: R_ = .060 if olho > 1 else .052; V.forma(g(disco(q * .092, .0, R_)), '#d9a23f', vol=.002, larg=.012, nivel=.0112, linha=.9, sombra=0); V.forma(g(disco(q * .092 + .010, .004, .028)), '#1b1210', vol=0, larg=.01, nivel=.0125, linha=0, sombra=0); V.forma(g(disco(q * .092 + .020, .016, .009)), '#fbf4e2', vol=0, larg=.01, nivel=.0125, linha=0, sombra=0)
        else: V.traco(g(cur([(q * .092 - .05, .012), (q * .092, -.022), (q * .092 + .05, .012)])), [.0008, .0030, .0008], escuro)
    V.forma(g(cur([(0, .045), (.030, -.02), (0, -.085), (-.030, -.02)], 5, True)), '#c9983f', vol=.003, larg=.012, nivel=.0112, linha=.8, sombra=.2); V.traco(g(cur([(-.20, .105), (-.10, .095), (0, .035), (.10, .095), (.20, .105)])), [.0004, .0036, .0024, .0036, .0004], escuro)


def folha_oliva(V, p, a, k, cor):
    f = em(p, a, k); V.forma(f(cur([(0, 0), (.30, .105), (.65, .095), (1., 0), (.65, -.095), (.30, -.105)], 5, True)), cor, vol=.0018, larg=k * .10, nivel=.0014, linha=.5, sombra=.28); V.traco(f([(.04, 0), (.92, 0)]), [.0013, .0004], '#dfe4c0')


H_COR, N_COR = .34, 9


def corujas_(ppm):
    """Nine small owls down one long olive branch: one asleep, one astonished, two that talk — on the blue of the evening."""
    L = L_KOMOS; F = Folha(L, H_COR, ppm, 2, W=2048, H=int(round(ppm * H_COR)), cor='#274a78', asp=.62, seed=61); campo(F, 61); V = Vaso(F); r = np.random.default_rng(8); onda_ = lambda x: .098 + .020 * np.sin(2 * pi * 3 * x / L) + .008 * np.sin(2 * pi * 7 * x / L + 1.)
    X = (np.arange(N_COR) + .5) * L / N_COR + A(0, .02, -.03, .03, .10, -.08, .0, .03, -.02); xs = np.linspace(-.1, L + .1, 700)
    for i in range(N_COR * 7):   # (the leaves: pairs along the bough, a gap where an owl stands)
        x = (i + .5) * L / (N_COR * 7); d = np.abs((x - X + L / 2) % L - L / 2).min(); a = .15 * cos(2 * pi * 3 * x / L)
        for s in (-1, 1):
            if s > 0 and d < .085: continue
            k = r.uniform(.075, .098) * (1 if s > 0 else .78); folha_oliva(V, (x, onda_(x) + s * .003), a + s * r.uniform(.60, 1.15), k, ('#7d8f55', '#a9b48a', '#5f7444', '#93a16b')[int(r.integers(4))])
    for i in range(N_COR):   # (between two owls a twig goes up, with its olives)
        x = (X[i] + (X[(i + 1) % N_COR] + (L if i == N_COR - 1 else 0))) / 2 % L
        if abs(X[(i + 1) % N_COR] - X[i]) < .33 and i < N_COR - 1: continue
        q_ = -1 if i % 3 == 1 else 1; hh = r.uniform(.82, 1.04); y = onda_(x - .07 * q_); C = cur([(x - .07 * q_, y), (x - .03 * q_, y + .055 * hh), (x + r.uniform(-.005, .02) * q_, y + .100 * hh), (x + r.uniform(.015, .045) * q_, y + .142 * hh)]); V.traco(C, [.0060, .0044, .0024], '#6b4a2c', .0016)
        for j, q in enumerate(range(8, len(C) - 1, 4)): d = C[min(q + 1, len(C) - 1)] - C[q - 1]; g = atan2(d[1], d[0]); folha_oliva(V, C[q], g + (1 if j % 2 else -1) * r.uniform(.55, .9), r.uniform(.060, .080), ('#93a16b', '#6f8450', '#b3bd95')[j % 3])
        folha_oliva(V, C[-1], g, .060, '#a9b48a')
        for q, o_ in ((10, A(.012, -.012)), (15, A(-.013, -.010))): V.forma(cur(C[q] + o_ + A(.0085, .0115) * np.stack([np.cos(np.arange(10) * pi / 5), np.sin(np.arange(10) * pi / 5)], 1), 3, True), '#3a2a3e' if q == 10 else '#6b7a3c', vol=.004, larg=.008, nivel=.003, linha=.6)
    V.traco(np.stack([xs, onda_(xs)], 1), .0125, V.linha, pontas=(0, 0)); V.traco(np.stack([xs, onda_(xs)], 1), .0095, '#7a5632', .0034, pontas=(0, 0)); V.traco(np.stack([xs, onda_(xs) + .002], 1), .0020, '#b08a58', pontas=(0, 0))
    pose = [dict(), dict(vira=True, gira=-12), dict(olho=0, gira=6), dict(gira=16, olho=2), dict(vira=False, gira=-6), dict(vira=True, gira=-10), dict(asa=1, olho=2), dict(vira=True), dict(gira=-20, cor=('#f4ecd8', '#a98457', '#6b4a2c'))]
    for i, p in enumerate(pose): coruja(V, X[i], onda_(X[i]) + .012, (.172, .166, .160, .174, .176, .150, .162, .170, .158)[i], seed=i, **p)
    mf = np.clip(F.faixa(0, .030) + F.faixa(.312, H_COR), 0, 1); F.pinta(mf, MARFIM, 1, .55); y = (F.ny - .5 - np.arange(F.ny)) / F.py; z = np.interp(y, [0, .006, .008, .0081, .021, .0211, .028, .030, .0301, .312, .3121, .316, .322, .3221, .333, .3331, H_COR], [.008, .010, .010, .005, .005, .010, .010, .006, 0, 0, .006, .010, .010, .005, .005, .010, .010]).astype(np.float32)[:, None]; F.z = np.where(mf > .5, z, F.z); F.pinta(F.faixa(.0085, .0205), '#8f3a28', .95, .6); F.pinta(F.faixa(.3225, .3325), '#8f3a28', .95, .6)
    F.pinta(M(F, lambda c, p: [mo.disco(c, p, (i + .5) * L / 160, .0145, .0038) for i in range(160)]), CREME, .97, .55); F.mao(.00014, .02); F.gasta('#1c2f4a', .30, .12, .008); return F.assa(FORCA)


def faixas(P): return of.empilha([('komos', H_KOMOS, faixa_komos(FAIXA_1, 40)), ('komos-2', H_KOMOS, faixa_komos(FAIXA_2, 49)), ('corujas', H_COR, corujas_)], 1024, L_KOMOS, 'faixas-corte', P)


# ------------------------------ the floor's middle ------------------------------
L_MOS = 2.6
PEDRA = dict(noite='#2b2a2e', fundo='#33465e', creme='#e6dcc6', palha='#d3c199', mel='#c99a56', barro='#9c4a34', rosa='#c98d74', oliva='#76794c', musgo='#565c3c', palido='#a3a272', mar='#46617e', claro='#7f9bb5', cinza='#8d8a84', vinho='#6d3b48', uva='#94596a', pardo='#5d3d2a')


def mosaico(P, lado=2048, risco=False):
    """The middle of the floor where they dance: a vine runs round it; four dolphins chase each other round a medallion of light, and in it a ship comes home."""
    F = Folha(L_MOS, L_MOS, lado / L_MOS, 1, False, False, W=lado, H=lado, seed=71); c0 = L_MOS / 2; T = skia.Surface(lado, lado); tela = T.getCanvas(); tela.translate(0, lado); tela.scale(F.px, -F.py); r = np.random.default_rng(5); G = lambda pts: np.asarray(pts, float) + c0
    def f(q, cor): q(tela, skia.Paint(AntiAlias=False, Color=skia.Color(*[int(PEDRA[cor][i:i + 2], 16) for i in (1, 3, 5)])))   # (flat colours, no mixed edge: each stone is one colour)
    sh = lambda pts, cor: f(lambda c, p: c.drawPath(mo.via(G(pts), True), p), cor); tr = lambda pts, w, cor, pontas=(0, 0): f(lambda c, p: c.drawPath(mo.fita(G(pts), w, pontas), p), cor); bola = lambda x, y, R_, cor: f(lambda c, p: mo.disco(c, p, x + c0, y + c0, R_), cor)
    quad = lambda a, cor: sh([(-a, -a), (a, -a), (a, a), (-a, a)], cor)
    for a, cor in ((1.30, 'creme'), (1.262, 'noite'), (1.246, 'barro'), (1.228, 'noite'), (.880, 'barro'), (.862, 'noite'), (.848, 'creme'), (.814, 'fundo')): quad(a, cor)
    # the vine: one stem round the four sides, that swings between the two borders; in every hollow a leaf or a bunch, by turns
    a, R_ = 1.054, .24; lado_ = 2 * (a - R_); per = 4 * lado_ + 2 * pi * R_; nv = 18
    def eixo(s):
        s = s % per; i = int(s // (per / 4)); u = s - i * per / 4; q = R(90 * i); q = lambda v, g=90 * i: A(*(np.array([[cos(radians(g)), -sin(radians(g))], [sin(radians(g)), cos(radians(g))]]) @ np.asarray(v, float)))
        if u < lado_: return q((-lado_ / 2 + u, -a)), q((0, 1)), q((1, 0))
        w = (u - lado_) / R_; return q((lado_ / 2 + R_ * sin(w), -a + R_ * (1 - cos(w)))), q((-sin(w), cos(w))), q((cos(w), sin(w)))
    amp = .070; onda_ = lambda s: amp * np.sin(2 * pi * nv * s / per); ss_ = np.linspace(0, per, 1400); C = np.array([eixo(s)[0] + eixo(s)[1] * onda_(s) for s in ss_]); passo = per / nv / 2
    def parra(p, g, k, cor, veio):
        q = []; lob = ((-128, .62), (-66, .90), (0, 1.12), (66, .90), (128, .62))
        for ang, l in lob: q += [(l * .50 * cos(radians(ang - 27)), l * .50 * sin(radians(ang - 27))), (l * .80 * cos(radians(ang - 15)), l * .80 * sin(radians(ang - 15))), (l * cos(radians(ang)), l * sin(radians(ang))), (l * .80 * cos(radians(ang + 15)), l * .80 * sin(radians(ang + 15)))]
        q += [(-.42, .20), (-.16, 0), (-.42, -.20)]; sh(mo.poe(q, p[0], p[1], g, k), cor); [tr(mo.poe([(-.05, 0), (l * .80 * cos(radians(x)), l * .80 * sin(radians(x)))], p[0], p[1], g, k), .0118, veio, (0, 1)) for x, l in lob]
    def cacho(p, g, k, cor, luz):
        for j, (n_, y) in enumerate(((3, .0), (4, .19), (3, .38), (2, .57), (1, .76))):
            for i in range(n_): q = mo.poe([(y, (i - (n_ - 1) / 2) * .222)], p[0], p[1], g, k)[0]; bola(q[0], q[1], .0190, 'noite'); bola(q[0], q[1], .0163, luz if (i + j) % 3 == 0 else cor)
    for i in range(2 * nv):   # (their stalks first, then what hangs on them)
        s = (i + .5) * passo; b, n_, t_ = eixo(s); lado__ = 1 if i % 2 == 0 else -1; o = b + n_ * (amp * lado__); alvo = b - n_ * (lado__ * .022); tr(cur([o, o + (alvo - o) * .5 + t_ * .020, alvo]), .0125, 'palido'); u = o + t_ * .075 - n_ * lado__ * .012
        esp = np.array([u + (t_ * cos(w) + n_ * lado__ * -sin(w)) * .036 * (1 - w / 9.5) for w in np.linspace(-1.2, 6.2, 40)]); tr(esp + n_ * lado__ * -.030, .0095, 'palha', (1, 1))
    tr(np.concatenate([C, C[1:3]]) - [.004, -.004], .024, 'pardo'); tr(np.concatenate([C, C[1:3]]), .0155, 'palha')
    for i in range(2 * nv):
        s = (i + .5) * passo; b, n_, t_ = eixo(s); q = 1 if i % 2 == 0 else -1; g = atan2(*(-n_ * q)[::-1]) + r.uniform(-.22, .22); c = b + n_ * (q * -.050)
        if i % 4 in (0, 3): parra(b + n_ * (q * .004), g, .132 * r.uniform(.94, 1.04), ('oliva', 'musgo', 'barro', 'palido', 'oliva')[int(r.integers(5))], 'palha')
        else: cacho(b + n_ * (q * .024), g, .160, *(('vinho', 'uva') if i % 8 < 5 else ('mel', 'palha')))
    # the ring of waves, and the light inside it
    RA, RB = .575, .455; bola(0, 0, RA + .040, 'creme'); bola(0, 0, RA + .012, 'barro'); bola(0, 0, RA - .004, 'noite'); nw = 26; Lw = 2 * pi * (RA + RB) / 2
    class Arco:   # (the running wave of motivos.py, bent into a ring)
        def __init__(s, c): s.c = c
        def drawRect(s, b, p): s.drawPath(mo.via([(x, b.top()) for x in np.linspace(0, Lw, 200)] + [(x, b.bottom()) for x in np.linspace(Lw, 0, 200)], True), p)
        def drawPath(s, via, p):
            q = skia.Path(); it = [via.getPoint(i) for i in range(via.countPoints())]; pts = [(lambda a_, d: (c0 + d * cos(a_), c0 + d * sin(a_)))(-2 * pi * v.x() / Lw + pi / 2, RB + v.y()) for v in it]; q.moveTo(*pts[0]); [q.lineTo(*z) for z in pts[1:]]; q.close(); s.c.drawPath(q, p)
    f(lambda c, p: mo.onda(Arco(c), p, Lw, .010, RA - RB - .014, nw), 'creme'); bola(0, 0, RB + .006, 'barro'); bola(0, 0, RB - .010, 'creme')
    disco = skia.Path(); disco.addCircle(c0, c0, RB - .010); D = lambda pts, cor: f(lambda c, p: (c.save(), c.clipPath(disco, True), c.drawPath(mo.via(G(pts), True), p), c.restore()), cor)
    # the ship: she comes home low in the water with jars on her deck, a man at the oar, the yard hauled round to the wind
    for x, y, k in ((.330, .235, .8), (-.255, .235, .7)): tr(cur([(x - .055 * k, y + .012 * k), (x - .025 * k, y + .028 * k), (x, y), (x + .025 * k, y + .028 * k), (x + .055 * k, y + .012 * k)]), .012, 'mar', (1, 1))
    tr([(.305, -.030), (.012, .325)], .0110, 'cinza')
    tr([(.0, -.12), (.012, .385)], .020, 'pardo'); tr(cur([(.012, .378), (.060, .372), (.095, .388), (.135, .374)]), [.026, .020, .016, .004], 'barro')
    tr(cur([(-.300, -.02), (-.334, -.12), (-.352, -.222)]), [.012, .014, .036], 'pardo')
    casco = cur([(-.330, .118), (-.352, .085), (-.335, .010), (-.285, -.115), (-.215, -.205), (.0, -.245), (.200, -.215), (.285, -.120), (.330, .000), (.352, .050), (.318, .046), (.268, -.030), (.180, -.066), (.0, -.080), (-.180, -.062), (-.268, -.005), (-.298, .070)], 8, True); sh(casco, 'noite')
    tr(cur([(-.350, .098), (-.395, .150), (-.372, .205), (-.318, .200), (-.312, .160), (-.342, .155)]), [.034, .030, .026, .022, .018, .012], 'noite'); tr(cur([(-.318, .055), (-.272, -.045), (-.180, -.092), (.0, -.110), (.180, -.095), (.262, -.058), (.318, .020)]), .0165, 'mel'); tr(cur([(-.312, .000), (-.262, -.085), (-.170, -.130), (.0, -.148), (.175, -.132), (.262, -.092)]), .0130, 'barro')
    bola(.262, -.118, .024, 'creme'); bola(.264, -.118, .0115, 'mar')
    for x in (-.110, -.055, .070, .125, .180): h = -.084 + .10 * x * x; sh(cur([(x - .016, h), (x - .024, h + .030), (x - .010, h + .054), (x - .012, h + .070), (x + .012, h + .070), (x + .010, h + .054), (x + .024, h + .030), (x + .016, h)], 4, True), 'rosa' if x > 0 else 'barro')
    # (the man at the oar: his cloak, his arm, his head)
    sh(cur([(-.262, -.010), (-.268, .070), (-.244, .100), (-.214, .092), (-.205, .050), (-.212, -.035)], 5, True), 'barro'); tr([(-.236, .084), (-.275, .046), (-.302, .012)], .015, 'rosa'); bola(-.226, .124, .0235, 'rosa'); tr(cur([(-.250, .118), (-.244, .146), (-.216, .150), (-.204, .136)]), .015, 'pardo')
    vela = lambda u, v: A(-.215 + .460 * u + .085 * sin(pi * v * .85) * (.35 + .65 * u) - .012 * v, .292 + .024 * u - .300 * v + .018 * sin(pi * u) * v)   # (full of wind: the belly goes before the ship)
    borda = [vela(u, 0) for u in np.linspace(0, 1, 20)] + [vela(1, v) for v in np.linspace(0, 1, 24)] + [vela(u, 1) for u in np.linspace(1, 0, 20)] + [vela(0, v) for v in np.linspace(1, 0, 24)]; sh(borda, 'barro')
    for u0, u1 in ((0, .085), (.915, 1)): sh([vela(u0, v) for v in np.linspace(0, 1, 24)] + [vela(u1, v) for v in np.linspace(1, 0, 24)], 'mel')
    sh([vela(u, .90) for u in np.linspace(0, 1, 20)] + [vela(u, 1) for u in np.linspace(1, 0, 20)], 'mel')
    for u in (.30, .70): tr([vela(u, v) for v in np.linspace(0, .9, 20)], .0100, 'pardo')
    o = vela(.5, .46)
    for j in range(8): g = j * pi / 4; sh(mo.poe(cur([(.030, 0), (.060, .020), (.098, 0), (.060, -.020)], 4, True), o[0], o[1], g), 'creme' if j % 2 == 0 else 'mel')
    bola(o[0], o[1], .024, 'creme'); bola(o[0], o[1], .013, 'mar'); tr([vela(-.045, 0) + [0, .006], vela(1.045, 0) + [0, .006]], .0190, 'pardo')
    # the sea she sails on
    mar = lambda y, h, n_, f0: [(x, y + h * abs(sin(pi * n_ * (x + .5) + f0)) ** .75) for x in np.linspace(-.5, .5, 160)]; D(mar(-.215, .030, 7, .4) + [(.5, -.5), (-.5, -.5)], 'creme'); D(mar(-.229, .030, 7, .4) + [(.5, -.5), (-.5, -.5)], 'claro'); D(mar(-.275, .028, 8, 1.2) + [(.5, -.5), (-.5, -.5)], 'creme'); D(mar(-.289, .028, 8, 1.2) + [(.5, -.5), (-.5, -.5)], 'mar'); D(mar(-.350, .024, 9, .2) + [(.5, -.5), (-.5, -.5)], 'claro'); D(mar(-.363, .024, 9, .2) + [(.5, -.5), (-.5, -.5)], 'fundo')
    # the four dolphins, bent round the medallion, each on the heels of the next
    Rd, Ld = .835, .71
    for i in range(4):
        ang = pi / 4 + i * pi / 2; dobra = lambda pts: [((Rd + y * Ld - .10 * (2 * abs(x)) ** 2.2 * .80) * cos(ang - x * Ld / Rd), (Rd + y * Ld - .10 * (2 * abs(x)) ** 2.2 * .80) * sin(ang - x * Ld / Rd)) for x, y in np.asarray(pts, float)]
        cost, barr = ('claro', 'creme') if i % 2 == 0 else ('rosa', 'creme')
        cauda = cur([(-.330, .0), (-.410, .030), (-.470, .105), (-.520, .115), (-.500, .040), (-.478, .0), (-.505, -.050), (-.520, -.115), (-.460, -.090), (-.405, -.030)], 6, True); nad = [cur([(.035, .098), (-.010, .185), (-.075, .215), (-.060, .150), (-.075, .085)], 6, True), cur([(.150, -.070), (.090, -.150), (.020, -.185), (.045, -.110), (.080, -.060)], 6, True)]
        [sh(dobra(q), 'mel' if i % 2 == 0 else 'barro') for q in nad + [cauda]]
        corpo = cur([(.500, -.012), (.440, .012), (.375, .024), (.340, .070), (.250, .108), (.120, .118), (-.020, .104), (-.180, .060), (-.350, .016), (-.420, .0), (-.350, -.018), (-.180, -.040), (.0, -.078), (.140, -.092), (.270, -.078), (.360, -.044), (.440, -.030), (.495, -.034)], 7, True); sh(dobra(corpo), cost)
        sh(dobra(cur([(.495, -.030), (.430, -.022), (.350, -.020), (.260, -.010), (.120, -.002), (-.050, -.002), (-.250, .002), (-.400, -.004), (-.350, -.018), (-.180, -.040), (.0, -.078), (.140, -.092), (.270, -.078), (.360, -.044), (.440, -.032)], 6, True)), barr); tr(dobra(cur([(.440, -.006), (.350, .002), (.250, .018), (.110, .030), (-.060, .026), (-.260, .014)])), [.004, .012, .013, .012, .004], 'fundo', (1, 1)); q = dobra([(.300, .044)])[0]; bola(q[0], q[1], .020, 'creme'); bola(q[0], q[1], .0112, 'noite')
    # and between them what the sea gives: a shell, a starfish, a small fish, a squid
    k = .098; X = .710
    for j in range(5): g = pi / 2 + (j - 2) * .42; sh(mo.poe(cur([(-.50, 0), (.30, .19), (.62, .17), (.74, 0), (.62, -.17), (.30, -.19)], 4, True), 0, X, g, k), ('creme', 'rosa')[j % 2])
    sh(mo.poe([(-.62, .30), (-.62, -.30), (-.34, -.18), (-.34, .18)], 0, X, pi / 2, k), 'mel')
    q = [((1.02 if j % 2 == 0 else .40) * cos(pi / 2 + j * pi / 5), (1.02 if j % 2 == 0 else .40) * sin(pi / 2 + j * pi / 5)) for j in range(10)]; sh(mo.poe(q, X, 0, .2, k), 'barro'); [tr(mo.poe([(0, 0), (.74 * cos(pi / 2 + j * 2 * pi / 5), .74 * sin(pi / 2 + j * 2 * pi / 5))], X, 0, .2, k), .0105, 'mel') for j in range(5)]
    sh(mo.poe(cur([(1.05, 0), (.45, .42), (-.35, .30), (-.80, .05), (-1.25, .42), (-1.10, 0), (-1.25, -.42), (-.80, -.05), (-.35, -.30), (.45, -.42)], 6, True), 0, -X, .12, k), 'mel'); [tr(mo.poe(cur([(x, .30), (x + .12, 0), (x, -.30)]), 0, -X, .12, k), .0110, 'barro') for x in (.10, -.25)]; bola(.060, -X + .016, .0105, 'noite')
    sh(mo.poe(cur([(1.15, 0), (.70, .42), (.45, .30), (-.05, .28), (-.15, 0), (-.05, -.28), (.45, -.30), (.70, -.42)], 6, True), -X, .02, pi / 2, k), 'rosa'); [tr(mo.poe(cur([(-.05, y * .22), (-.55, y * .42), (-.85, y * .30), (-1.15, y * .62)]), -X, .02, pi / 2, k), [.014, .012, .010, .006], 'creme') for y in (-1, 0, 1)]
    F.c = lin(T.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32) / 255)
    if risco: return srgb(F.c)
    P.mural('mosaico-festa', 'mosaico-festa', (0, 0, 1, 1), (L_MOS, L_MOS)); return ms.assenta(F.c, ms.linhas(F.c, .07), F.px, .0124, seed=11, vario=.075, media=.25, irr=.18, junta=.0013, perde=.0003)


# ------------------------------ what is woven ------------------------------
L_LISTA = .80


def listas(P, n=1024):
    """The stripes of the covers and of what hangs at the doors: madder and indigo on wool the colour of ivory, with a band of ivy leaves and one of little waves. They run up the cloth."""
    L = L_LISTA; F = Folha(L, L, n / L, 1, True, True, W=n, H=n, cor='#e4d5b3', asp=.88, seed=81); x = lambda a, b: np.clip(np.minimum(np.arange(1, n + 1), b * n / L) - np.maximum(np.arange(n), a * n / L), 0, 1)[None].repeat(n, 0).astype(np.float32); f = lambda m, cor, k=1.: F.pinta(m, cor, k)
    for a, b, cor in ((.040, .220, '#8a3626'), (.052, .058, '#d8a852'), (.202, .208, '#d8a852'), (.262, .272, '#2c4f82'), (.284, .290, '#2c4f82'), (.330, .336, '#a9632f'), (.380, .540, '#25477a'), (.392, .397, '#e4d5b3'), (.523, .528, '#e4d5b3'), (.584, .590, '#a9632f'), (.630, .640, '#8a3626'), (.652, .658, '#8a3626'), (.690, .730, '#d8a852'), (.700, .704, '#8a3626'), (.716, .720, '#8a3626')): f(x(a, b), cor)
    C = np.stack([.130 + .022 * np.sin(np.linspace(-.2, 1.2, 600) * 2 * pi * 4), np.linspace(-.2, 1.2, 600) * L], 1); f(F.mascara(lambda c, p: c.drawPath(mo.fita(C, .0050, (0, 0)), p)), '#e4d5b3')
    folha_ = cur([(0, 0), (-.25, .30), (-.02, .52), (.10, .72), (.45, .32), (1., 0), (.45, -.32), (.10, -.72), (-.02, -.52), (-.25, -.30)], 4, True)
    for i in range(8): y = (i + .5) * L / 8; s = -1 if i % 2 else 1; q = mo.poe(folha_, .130 + s * .027, y, 0 if s > 0 else pi, .034); f(F.mascara(lambda c, p: c.drawPath(mo.via(q, True), p)), '#e4d5b3'); f(F.mascara(lambda c, p: [mo.disco(c, p, .130 - s * (.030 + dx), y + dy, .0058) for dx, dy in ((0, 0), (.011, .008), (.011, -.008))]), '#d8a852')
    f(F.mascara(lambda c, p: (c.save(), c.translate(.408, 0), c.rotate(90), c.scale(1, -1), mo.onda(c, p, L, 0, .052, 12), c.restore())), '#e4d5b3'); f(F.mascara(lambda c, p: (c.save(), c.translate(.512, L), c.rotate(-90), c.scale(1, -1), mo.onda(c, p, L, 0, .046, 12), c.restore())), '#c9983f')
    # the cloth itself: threads of uneven spinning, the weft beaten close over the warp; no thread keeps one tone
    y, X = np.mgrid[0:n, 0:n].astype(np.float32); tx, ty = 6., 3.; nx, ny = round(n / tx), round(n / ty); tx, ty = n / nx, n / ny; g = np.random.default_rng(3); cx, cy = np.floor(X / tx).astype(int) % nx, np.floor(y / ty).astype(int) % ny; u, v = X / tx % 1, y / ty % 1; sobe = ((cx + cy) % 2) * 2 - 1; onda_ = np.sin(pi * u) * sobe; fio = np.sin(pi * v) ** .6
    fy, fx = g.normal(0, 1, ny).astype(np.float32), g.normal(0, 1, (ny, nx)).astype(np.float32); t = ruido(n, n, 90, 5, 3); F.c = np.clip(F.c * (1 + fy[cy] * .035 + fx[cy, cx] * .045 + t * .05 + (fio - .7) * .22 + onda_ * .05)[..., None], 0, 1); F.z = (fio * .00045 + onda_ * .00022 * fio + ruido(n, n, 40, 6, 2) * .00015).astype(np.float32); a = F.assa(1.); P.tile('listas', 'listas', (L, L)); return a


L_TAB, L_PIN = 1.40, .56


def tabuado(P, n=1024):
    """The ceiling of the lived rooms: pine boards limed the colour of ivory, laid close, the grain through the paint; painted across them, after they were up, a daisy in its ring and
    small ochre stars between. The boards run up the picture (v)."""
    L = L_TAB; F = Folha(L, L, n / L, 1, True, True, W=n, H=n, cor='#efe6d2', asp=.80, seed=91); r = np.random.default_rng(17); nt = 8; X = (np.arange(n) + .5) / n; e = np.r_[0, np.cumsum([.17, .20, .16, .185, .165, .19, .155, .175])]; e = e / e[-1]
    # (the grain: long threads, each board its own piece)
    m = 40; q = ruido(m, n, 6, 7, 4, wy=True); q = np.concatenate([q, q[:1]]); y = np.arange(n) / n * m; i = y.astype(int); t = (y - i)[:, None].astype(np.float32); veio = q[i] * (1 - t) + q[i + 1] * t; largo = ruido(n, n, 150, 11, 3)
    k = np.clip(np.searchsorted(e, X, side='right') - 1, 0, nt - 1); tom = np.array([1.0, .955, 1.02, .975, .94, 1.01, .965, .99], np.float32)[k][None, :, None]; d = np.minimum(X - e[k], e[k + 1] - X) * L; fr = np.clip(1 - d / .0030, 0, 1).astype(np.float32)[None]; ab = np.exp(-d / .007).astype(np.float32)[None]
    veio = np.take(veio, (np.arange(n) + (r.integers(0, n, nt)[k])) % n, 1)
    f = lambda d_, cor, a=1.: F.pinta(F.mascara(d_) * (1 - np.clip(veio * .9 - .42, 0, .30)), cor, a)
    margarida = lambda c, p, x, y, R, k: [mo.oval(c, p, x + cos(g) * R * .60, y + sin(g) * R * .60, R * .40, R * .60 * sin(pi / k) * .90, g) for g in np.arange(k) * 2 * pi / k]
    P4 = [(L * .25, L * .25), (L * .75, L * .75)]; E4 = [(L * .75, L * .25), (L * .25, L * .75)]
    for x, y_ in P4:
        f(lambda c, p: mo.disco(c, p, x, y_, .232), '#8f3a28'); f(lambda c, p: mo.disco(c, p, x, y_, .222), '#efe3c8'); f(lambda c, p: mo.disco(c, p, x, y_, .212), '#3f6aa0'); f(lambda c, p: margarida(c, p, x, y_, .196, 14), '#f3ead4'); f(lambda c, p: [c.drawPath(mo.fita([(x + cos(g) * .055, y_ + sin(g) * .055), (x + cos(g) * .150, y_ + sin(g) * .150)], [.0016, .0040]), p) for g in np.arange(14) * 2 * pi / 14], '#c9a56a'); f(lambda c, p: mo.disco(c, p, x, y_, .058), '#f3ead4'); f(lambda c, p: mo.disco(c, p, x, y_, .046), '#8f3a28'); f(lambda c, p: mo.disco(c, p, x, y_, .030), '#e0b25c')
    for x, y_ in E4: f(lambda c, p: mo.sol(c, p, x, y_, .085, 8, 0, r0=.30, w=.9), '#c98f3a'); f(lambda c, p: mo.disco(c, p, x, y_, .022), '#8f3a28')
    F.c = np.clip(F.c * tom * (1 + veio * .075 + largo * .05)[..., None] * (1 - ab * .16)[..., None] * (1 - fr * .62)[..., None], 0, 1)
    F.z = (veio * .00028 - fr * .0042 - ab * .0008).astype(np.float32); a = F.assa(1.); P.tile('tabuado', 'tabuado', (L, L)); return a


def golfinho(V, p, a, k, cor='#3f679b', barriga='#efe3c6'):
    """A dolphin in the middle of its leap, k long, nose toward a."""
    f = em(p, a, k); corpo = cur([(.50, -.105), (.41, -.035), (.35, .045), (.18, .145), (-.06, .175), (-.28, .085), (-.43, -.085), (-.385, -.115), (-.22, -.010), (.0, .010), (.20, -.045), (.34, -.120), (.44, -.135)], 8, True)
    for P in ([(.06, .15), (-.03, .29), (-.13, .30), (-.10, .20), (-.13, .13)], [(-.385, -.085), (-.50, -.055), (-.62, .035), (-.665, .030), (-.60, -.090), (-.47, -.150)], [(-.395, -.105), (-.44, -.23), (-.40, -.335), (-.435, -.365), (-.53, -.26), (-.49, -.130)]): V.forma(f(cur(P, 7, True)), cor, vol=.0018, larg=k * .05, nivel=.0026)
    V.forma(f(corpo), cor, vol=.0045, larg=k * .10, nivel=.0040); V.forma(f(cur([(.47, -.112), (.33, -.055), (.16, -.005), (-.02, .040), (-.20, .020), (-.34, -.080), (-.22, -.006), (.0, .014), (.20, -.040), (.34, -.114)], 7, True)), barriga, vol=0, larg=k * .04, nivel=.0046, linha=0, sombra=0)
    V.forma(f(cur([(.19, .0), (.12, -.13), (.03, -.20), (.02, -.13), (.09, .02)], 7, True)), cor, vol=.002, larg=k * .04, nivel=.0060); V.forma(f(.017 * np.stack([np.cos(np.arange(12) * pi / 6), np.sin(np.arange(12) * pi / 6)], 1) + [.325, -.012]), '#1b1210', vol=0, larg=.01, nivel=.0060, linha=0, sombra=0); V.traco(f(cur([(.47, -.105), (.38, -.080), (.31, -.066)])), [.0004, .0016, .0004], '#1b2c46')


def _oval(x, y, a, b, g=0, n=28): t_ = np.arange(n) * 2 * pi / n; c, s_ = cos(radians(g)), sin(radians(g)); return np.stack([x + a * np.cos(t_) * c - b * np.sin(t_) * s_, y + a * np.cos(t_) * s_ + b * np.sin(t_) * c], 1)


def _uvas(V, x, y, k, seed=1, cor=('#5b3560', '#3d2547', '#74497a')):
    """A bunch of grapes that lies on a board, its stalk and a leaf."""
    r = np.random.default_rng(seed); V.traco(cur([(x - .62 * k, y + .30 * k), (x - .82 * k, y + .46 * k), (x - .80 * k, y + .66 * k)]), [.10 * k, .07 * k, .09 * k], '#6d4a28', .003)
    for j, (lin, m) in enumerate(((.0, 7), (.16, 6), (.31, 4), (.44, 2))):
        for i in range(m): u_ = (i - (m - 1) / 2) * .195 - lin * .25; V.forma(_oval(x + (u_ + r.uniform(-.015, .015)) * k, y + (lin + .09 + r.uniform(-.012, .012)) * k, .098 * k, .094 * k, 0, 16), cor[int(r.integers(3))], vol=.0036, larg=.05 * k, nivel=.0030 + .0007 * j, linha=.5, sombra=.45); V.traco([(x + (u_ - .045) * k, y + (lin + .125) * k), (x + (u_ - .015) * k, y + (lin + .140) * k)], .016 * k, '#c9a9cc')


def _figo(V, x, y, k, g=0, cor='#5a3a4e'):
    f_ = em((x, y), radians(g), k); V.forma(f_(cur([(-.05, 1.0), (.05, 1.0), (.10, .78), (.36, .52), (.44, .22), (.24, .0), (0, -.04), (-.24, .0), (-.44, .22), (-.36, .52), (-.10, .78)], 5, True)), cor, vol=.0050, larg=.3 * k, nivel=.0050, sombra=.5); [V.traco(f_(cur([(a * .10, .80), (a * .30, .45), (a * .20, .05)])), [.010 * k, .030 * k, .006 * k], '#8d6a80') for a in (-1, 0, .9)]


def pinaces(P, n=4096):
    """Eight small panels of pine, painted, to be hung on a wall — pinakes: a boat home at evening, what is on the board when the guests have gone, a partridge at the edge of
    the barley, the young man whose throw of dregs has never missed (so he says), the long lyre at rest, the owl that watches,
    a wreath left on its nail, a dolphin. Drawn as one strip, kept as two rows of four; each on a ground of
    earth — ochre, red, the evening's blue — inside its own line of cream."""
    l = L_PIN; q_ = 8; F = Folha(q_ * l, l, n / (q_ * l), 2, W=n, H=n // q_, cor='#b98647', asp=.72, seed=131); V = Vaso(F); c = lambda i: ((i + .5) * l, l / 2); X0 = lambda i: i * l; ground = lambda i, cor, y0=0., y1=l, forca=1.: F.pinta(M(F, lambda q, p: [mo.ret(q, p, i * l, y0, (i + 1) * l, y1)]), cor, forca, .74)
    chapa = lambda pts, cor, **k: V.forma(cur(pts, 8, True) if k.pop('mole', True) else np.asarray(pts, float), cor, **dict(dict(vol=.0008, larg=.03, nivel=.0010, linha=0, sombra=.15), **k))
    onda = lambda x0, x1, y, a, k, f0, w, cor, nv=.0012: V.traco(np.stack([np.linspace(x0, x1, 90), y + a * np.sin(np.linspace(x0, x1, 90) * k + f0)], 1), w, cor, nv, pontas=(0, 0))
    # 1. the boat comes in at evening: the headland with its little temple, the sail half furled, three at the oars
    x, y = c(0); ground(0, '#cf9a55'); ground(0, '#d9ab66', .20, .33, .8); [chapa(_oval(x + .105, .345, r_, r_), cr, mole=False) for r_, cr in ((.058, '#dcb06a'), (.044, '#b9502f'))]
    chapa([(x - .30, .20), (x - .30, .345), (x - .235, .352), (x - .18, .318), (x - .135, .300), (x - .09, .245), (x - .03, .222), (x + .02, .20)], '#7d5a3c', larg=.04, vol=.003); chapa([(x - .30, .20), (x - .30, .285), (x - .22, .268), (x - .16, .232), (x - .10, .20)], '#5d4331', larg=.03, vol=.003, nivel=.0020)
    [V.traco([(x - .245 + a, .352), (x - .245 + a, .386)], .0085, '#efe2c2', .003, pontas=(0, 0)) for a in (0, .020, .040)]; V.traco([(x - .256, .351), (x - .194, .351)], .008, '#efe2c2', .0028, pontas=(0, 0)); V.forma(np.array([(x - .258, .386), (x - .192, .386), (x - .225, .405)]), '#a9482c', vol=.001, larg=.01, nivel=.0034)
    F.pinta(M(F, lambda q, p: [mo.ret(q, p, 0, 0, l, .205)]), '#2f5a86', 1, .66); [onda(.0, l, y_, .0042, k_, f_, w_, cr) for y_, k_, f_, w_, cr in ((.192, 61, 0, .0045, '#86a6c2'), (.166, 52, 1.2, .006, '#4f7ba6'), (.128, 47, 2.6, .0075, '#6d95bb'), (.092, 40, .4, .009, '#23466e'), (.060, 36, 1.9, .010, '#5f89b2'))]
    e = .150; b_ = lambda q: np.asarray(q, float) * e + np.array([x + .025, .150]); V.traco(b_([(-.10, .15), (-.08, 1.32)]), [.085 * e, .055 * e], '#6b4326', .003); v0, v1 = cur([(-.74, 1.22), (-.40, 1.17), (0, 1.18), (.36, 1.15), (.64, 1.20)], 12), cur([(-.62, .62), (-.28, .46), (.06, .44), (.44, .47), (.80, .66)], 12)
    m_ = min(len(v0), len(v1)); v0, v1 = v0[:m_], v1[:m_]; V.forma(b_(np.concatenate([v0, v1[::-1]])), '#efe2c4', vol=.006, larg=.05, nivel=.0044)
    for a in (.13, .37, .61, .85): k0 = int(a * (m_ - 1)); k1 = min(k0 + max(m_ // 9, 2), m_ - 1); V.forma(b_(np.concatenate([v0[k0:k1 + 1], v1[k0:k1 + 1][::-1]])), '#a9482c', vol=.001, larg=.02, nivel=.0062, linha=0, sombra=0)
    V.traco(b_([(-.80, 1.235), (.70, 1.215)]), .060 * e, '#6b4326', .0070); [V.traco(b_([a, d_]), .012 * e, '#4a3020', .004) for a, d_ in (((-.09, 1.30), (-1.02, .30)), ((-.09, 1.30), (1.02, .42)), ((-.62, .62), (-.80, .22)), ((.80, .66), (.92, .28)))]
    for a in (-.52, .10, .52): V.forma(b_(_oval(a, .30, .062, .068)), '#e3c39c', vol=.002, larg=.01, nivel=.0050); V.forma(b_(cur([(a - .058, .30), (a - .05, .375), (a + .03, .385), (a + .045, .335), (a - .01, .335), (a - .03, .27)], 4, True)), '#3a241b', vol=.001, larg=.005, nivel=.0056, linha=0); V.forma(b_(cur([(a - .10, .02), (a - .11, .18), (a - .03, .245), (a + .07, .19), (a + .09, .02)], 5, True)), ('#5b83b4', '#d9a852', '#efe2c4')[int(a * 3) % 3], vol=.002, larg=.015, nivel=.0048)
    V.forma(b_(cur([(-1.10, .60), (-1.16, .40), (-1.06, .14), (-.80, .02), (-.2, -.04), (.45, -.03), (.92, .06), (1.08, .20), (1.18, .17), (1.17, .25), (1.06, .30), (1.12, .56), (1.02, .62), (.90, .26), (.45, .17), (-.2, .14), (-.76, .20), (-.96, .40), (-1.00, .62)], 6, True)), '#7c2f22', vol=.005, larg=.02, nivel=.0062); V.traco(b_(cur([(-.86, .115), (-.2, .06), (.45, .09), (.96, .19)])), .035 * e, '#e0b768', .0070)
    V.forma(b_(_oval(.95, .185, .040, .036)), '#f3ead4', vol=.001, larg=.005, nivel=.0075, linha=.6); [V.traco(b_([(a + .02, .20), (a - .22, -.28)]), [.030 * e, .036 * e], '#c08a4a', .0078) for a in (-.50, .04, .54)]; [onda(x + .025 + a - .035, x + .025 + a + .035, .112, .003, 90, a * 40, .005, '#e9eef0', .0080) for a in (-.110, -.028, .046)]
    # 2. the board when they have gone: the jug, two figs, one cut open, the bunch of grapes over the edge
    x, y = c(1); ground(1, '#8a3a29'); ground(1, '#6d4527', 0, .150); V.traco([(X0(1), .150), (X0(1) + l, .150)], .007, '#d9a25c', .0012, pontas=(0, 0)); V.traco([(X0(1), .112), (X0(1) + l, .112)], .0035, '#50311d', .001, pontas=(0, 0)); chapa([(x - .16, .128), (x - .02, .118), (x + .19, .124), (x + .20, .140), (x + .02, .146), (x - .16, .142)], '#4a2c1b', nivel=.0006)
    jarro(V, (x - .080, .132), .0, .82, alca=-1); _figo(V, x + .040, .128, .084, 10); _figo(V, x + .112, .122, .078, -24, '#6b4458'); V.forma(_oval(x + .180, .152, .030, .036, -8), '#e6c9a0', vol=.002, larg=.012, nivel=.0068); V.forma(_oval(x + .180, .152, .021, .027, -8), '#b9483c', vol=.0006, larg=.01, nivel=.0072, linha=0, sombra=0); [V.forma(_oval(x + .180 + .012 * cos(a), .152 + .016 * sin(a), .0024, .0024, 0, 8), '#f0d9a0', vol=.0005, larg=.002, nivel=.0078, linha=0, sombra=0) for a in np.arange(9) * 2 * pi / 9]
    _uvas(V, x + .095, .205, .150, 3); [folhinha(V, (x + a, b_y), radians(g_), k_, cr, .0034) for a, b_y, g_, k_, cr in ((-.005, .300, 150, .070, '#7f9150'), (.022, .312, 70, .060, '#5e7340'))]
    # 3. the partridge at the barley's edge
    x, y = c(2); ground(2, '#c78f47'); ground(2, '#9a6a37', 0, .125); V.traco([(X0(2), .125), (X0(2) + l, .125)], .005, '#7a5230', .001, pontas=(0, 0)); r = np.random.default_rng(9)
    for i in range(8):
        a = x + (-.215, -.190, -.165, -.128, .150, .178, .205, .222)[i]; h_ = r.uniform(.22, .33); d_ = r.uniform(-.03, .05) * (1 if i < 4 else -1); C = cur([(a, .100), (a + d_ * .2, .100 + h_ * .55), (a + d_, .100 + h_)]); V.traco(C, [.0042, .0026], '#6f6a34', .0014); t0 = C[-1]
        for j in range(5): [V.forma(em((t0[0] + d_ * .10 * (j - 2), t0[1] - .010 + j * .012), radians(90 + s * 28), .024)(cur([(0, 0), (.45, .18), (1, 0), (.45, -.18)], 4, True)), ('#e6c07a', '#d3a65c')[j % 2], vol=.0012, larg=.004, nivel=.0026, linha=.4) for s in (1, -1)]; [V.traco([t0 + [0, .012 + .008 * j], t0 + [s * (.010 + .004 * j), .060 + .008 * j]], [.0016, .0006], '#ecd092', .0022) for j in range(2) for s in (1, -1)]
    f_ = em((x + .004, .122), 0, .265)
    for a in (-.10, .10): V.traco(f_(cur([(a + .02, .30), (a + .05, .16), (a, .02)])), .042 * .265, '#b9432c', .0030); [V.traco(f_([(a, .02), (a + d1, -.03 + d2)]), .026 * .265, '#b9432c', .0032) for d1, d2 in ((.15, .0), (.11, -.05), (-.09, .0))]
    V.forma(f_(cur([(-.40, .44), (-.66, .42), (-.86, .33), (-.80, .28), (-.58, .27), (-.38, .26)], 6, True)), '#8c5630', vol=.003, larg=.02, nivel=.0034)
    V.forma(f_(cur([(-.46, .50), (-.20, .72), (.10, .76), (.26, .86), (.30, 1.02), (.40, 1.11), (.53, 1.08), (.585, .98), (.55, .88), (.50, .74), (.46, .50), (.28, .27), (.02, .18), (-.26, .23), (-.44, .36)], 7, True)), '#8fa0a6', vol=.0075, larg=.05, nivel=.0042); V.forma(f_(cur([(-.48, .47), (-.28, .665), (.06, .70), (.24, .60), (.10, .42), (-.18, .33), (-.44, .37)], 7, True)), '#a5764a', vol=.004, larg=.03, nivel=.0066)
    [V.traco(f_(cur([(-.36 + .11 * i, .425 - .006 * i), (-.28 + .11 * i, .52 + .01 * i), (-.16 + .10 * i, .61 + .006 * i)])), [.004, .010, .004], '#6b4527', .0074) for i in range(4)]; [V.traco(f_(cur([(.06 + .080 * i, .235 + .035 * i), (.125 + .073 * i, .33 + .035 * i), (.135 + .073 * i, .44 + .02 * i)])), [.006, .017, .005], ('#efe2c4', '#3a241b')[i % 2], .0072) for i in range(5)]
    V.forma(f_(cur([(.33, 1.00), (.46, 1.02), (.565, .94), (.53, .84), (.42, .78), (.34, .84)], 5, True)), '#efe6cf', vol=.001, larg=.02, nivel=.0072, linha=0); V.traco(f_(cur([(.60, .985), (.46, 1.005), (.33, .95), (.30, .82), (.40, .735), (.52, .755)])), [.004, .010, .013, .012, .004], '#33241d', .0076); V.forma(f_(cur([(.565, 1.045), (.70, .985), (.72, .940), (.57, .945)], 5, True)), '#b9432c', vol=.002, larg=.01, nivel=.0070); V.forma(f_(_oval(.475, 1.025, .030, .030)), '#b9432c', vol=.001, larg=.004, nivel=.0082, linha=.4); V.forma(f_(_oval(.478, 1.026, .014, .014)), '#1e1410', vol=.0005, larg=.003, nivel=.0088, linha=0)
    # 4. the kottabos: he leans back, the cup hooked on a finger; the drop is in the air, the little disc still on its rod
    x, y = c(3); ground(3, '#7c3324'); V.traco([(X0(3), .078), (X0(3) + l, .078)], .010, '#d9a25c', .0012, pontas=(0, 0)); ground(3, '#5a2a1d', 0, .073)
    V.traco([(x + .165, .084), (x + .165, .372)], [.0062, .0040], '#d3a24e', .0040, pontas=(0, 0)); V.forma(cur([(x + .118, .080), (x + .212, .080), (x + .196, .094), (x + .172, .104), (x + .158, .104), (x + .134, .094)], 5, True), '#d3a24e', vol=.003, larg=.01, nivel=.0040); V.forma(_oval(x + .165, .238, .040, .0070, 0), '#e6c07a', vol=.001, larg=.006, nivel=.0050); V.forma(_oval(x + .167, .377, .030, .0052, -9), '#efd08a', vol=.001, larg=.004, nivel=.0052)
    f_ = Figura(V, x - .085, .083, .222, pele=PELE_M, torso=-9, arco=.02, coxa=(-104, -58), canela=(-112, -96), pe=(-14, 2), braco=(-150, 4), ante=(-70, 52), mao=(None, 44), olha=2); f_.leva('t', (-.20, .02), -1, -60); f_.perna('t', '#d9a25c').perna('f', '#d9a25c'); f_.braco('t', 'segura', nivel=.0046); f_.saia(PANO['azule'], [(-.19, -.05), (-.25, -.30), (-.27, -.47)], [(.18, -.03), (.33, -.20), (.32, -.44)], n=8, seed=71); f_.corpete(PANO['azule'], seed=72); f_.cinto('#d9a852')
    fita_pano(V, f_.m([(-.10, .47), (-.22, .38), (-.30, .16), (-.34, -.10), (-.36, -.36)]), np.array([.09, .13, .15, .16, .17]) * .222, PANO['ocre'], 4, 73, nivel=.0062); f_.cabeca(cab('castanho', **HERA), cabelo='crespo', fita='louro', boca=.4); f_.braco('f', 'segura', nivel=.0070); f_.manga('f', PANO['azule'], .36, .05); p = f_.m(f_.palma('f', .075)); taca(V, p + np.array([.004, .010]), -.62, .30)
    [V.forma(_oval(p[0] + a, p[1] + b, r_ * .8, r_ * 1.3, -30), '#d98a6a', vol=.001, larg=.003, nivel=.0060, linha=.5) for a, b, r_ in ((.052, .052, .0058), (.072, .066, .0042), (.088, .070, .0030))]
    # 5. the lyre at rest, its strap hanging
    x, y = c(4); ground(4, '#33527a'); V.traco([(x + .035, y + .222), (x + .060, y + .150)], .0035, '#d9a25c', .003); fita_pano(V, cur([(x - .040, y + .176), (x - .105, y + .130), (x - .150, y + .040), (x - .128, y - .060), (x - .160, y - .150)]), A(.012, .024, .030, .030, .040), PANO['ocre'], 3, 134, nivel=.0040); barbito(V, (x + .020, y - .172), radians(-7), .575); laco(V, x - .034, y + .186, '#a9482c', .9)
    # 6. the owl on her bough of olive, at night
    x, y = c(5); ground(5, '#23405f'); B = cur([(x - .190, y - .145), (x - .07, y - .125), (x + .08, y - .135), (x + .190, y - .105)]); r = np.random.default_rng(12); V.traco(B, [.010, .008, .005], '#8a6238', .0030)
    for q in range(1, len(B) - 1, 3):
        for s in (1, -1):
            if not (s > 0 and abs(B[q][0] - x) < .075): folha_oliva(V, B[q], s * r.uniform(.65, 1.1), r.uniform(.062, .082), ('#7d8f55', '#a9b48a', '#5f7444')[(q + s) % 3])
    coruja(V, x - .010, y - .122, .275, gira=-8, olho=2, cor=('#d9c49a', '#8a6238', '#5d3d24'), seed=5)
    # 7. the wreath: two boughs of ivy that rise from a knot and nearly meet, hung from a bronze nail
    x, y = c(6); y += .012; R_ = .140; ground(6, '#c4893f')
    for s in (1, -1): a = np.radians(np.linspace(-88, 82, 30)); ramo(V, np.stack([x + s * R_ * np.cos(a), y + R_ * np.sin(a)], 1), .036, 5 + s)
    for s in (1, -1): V.traco(cur([(x, y - R_), (x + s * .026, y - R_ - .022), (x + s * .024, y - R_ - .046), (x + s * .052, y - R_ - .062)]), [.007, .011, .010, .012], '#8f3a28', .0040)
    laco(V, x, y - R_, '#8f3a28', 1.1); V.traco([(x, y + R_ + .012), (x, y + R_ + .040)], .0026, '#8f3a28', .003); V.forma(_oval(x, y + R_ + .042, .0095, .0095), '#7a4a1c', vol=.004, larg=.006, nivel=.004)
    # 8. the dolphin over three crests, a drop or two after it
    x, y = c(7); ground(7, '#8a3a29'); ground(7, '#23466e', 0, .178); golfinho(V, (x + .010, y + .050), radians(14), .365)
    for j, (dy, cor) in enumerate(((-.108, '#8fb0cc'), (-.146, '#4f7ba6'), (-.188, '#6d95bb'))): onda(X0(7), X0(7) + l, y + dy, .012, 46, j * .9, (.010, .013, .013)[j], cor, .002)
    [V.forma(_oval(x + a, y + b, r_, r_ * 1.25), '#a9c6dc', vol=.002, larg=.004, nivel=.003) for a, b, r_ in ((-.150, -.040, .0065), (-.172, -.004, .0045), (-.128, -.075, .005))]
    # (the line of cream that shuts each of them, and the wood that shows through the paint)
    for i in range(q_):
        for d, w, cor in ((.012, .0100, '#e3cfa2'), (.0255, .0028, '#3a241b')): F.pinta(M(F, lambda q, p: [mo.ret(q, p, i * l + d, a, (i + 1) * l - d, a + w) for a in (d, l - d - w)] + [mo.ret(q, p, a, d, a + w, l - d) for a in (i * l + d, (i + 1) * l - d - w)]), cor, .95, .62)
        F.pinta(M(F, lambda q, p: [mo.ret(q, p, i * l, a, (i + 1) * l, a + .012) for a in (0, l - .012)] + [mo.ret(q, p, a, 0, a + .012, l) for a in (i * l, (i + 1) * l - .012)]), '#5a3b26', 1, .7)
    g_ = ruido(F.ny, F.nx, .16 * F.px, 132, 4); veio = ruido(F.ny, F.nx, 5, 133, 3, wy=False); F.c *= (1 + g_ * .12 + veio * .035)[..., None]; F.z += veio * .00010
    F.mao(.00012, .02); F.gasta('#a98a5c', .30, .10, .010)
    for i, k in enumerate(('barco', 'uvas', 'perdiz', 'cotabo', 'lira', 'coruja', 'grinalda', 'golfinho')): u, v = i % 4, 1 - i // 4; P.mural('pinax-' + k, 'pinaces', ((u + .003) / 4, (v + .004) / 2, (u + .997) / 4, (v + .996) / 2), (l, l))
    return tuple(np.concatenate([q[:, :n // 2], q[:, n // 2:]]) for q in F.assa(1.2))


FAZ = dict(faixas=faixas, mosaico=mosaico, listas=listas, tabuado=tabuado, pinaces=pinaces)
w, j = (lambda q, *f: ('webp', q, *f)), (lambda q: ('jpeg', q))
# (what is small and steep goes in JPEG 4:4:4: WebP takes a fifth of the steepness at any quality. The frieze keeps WebP — JPEG's squares
# show on its quiet red — and is baked that much steeper: FORCA)
GUARDA = dict(faixas=dict(set='faixas-corte', heroi=1, a=w(66), n=w(62), o=w(22, 2)), mosaico=dict(set='mosaico-festa', heroi=1, a=w(20, 2), n=j(10), o=w(10, 10)), listas=dict(a=w(44), n=j(20), o=w(20, 4)), tabuado=dict(a=w(48), n=j(24), o=w(20, 4)), pinaces=dict(a=w(60), n=w(20), o=w(16, 4)))
if __name__ == '__main__': of.banca(FAZ, GUARDA, '-2')
