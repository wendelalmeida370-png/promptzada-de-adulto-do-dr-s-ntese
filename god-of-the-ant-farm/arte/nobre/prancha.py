# prancha: the plate of the vocabulary — every motif of motivos.py, the heads and the beasts, each carved with its name under it, for
# whoever starts a people's drawing and wants to see what there is.
#   VENV/bin/python arte/nobre/prancha.py            → arte/nobre/prancha-motivos.jpg
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np, skia
from PIL import Image
from relevo import Folha, ver, lin, hexa
import feras as fe, gente as ge, motivos as mo
from afresco import Mural, Quadro
from oficina import Oficina, camadas, folhagem

FUNDO, CLARO, RUBRO, OURO = '#22406b', '#efe6d2', '#a9432f', '#f0c674'; COL, LIN, L, PPM = 6, 5, .60, 480     # (a cell is .60 m wide and .44 high)
of = Oficina('prancha')


def alto(F, desenhos, h=.010, jeito='folha', w=.016, cores=(CLARO, CLARO, OURO, CLARO)):
    """Parts one over the other: [(parte → draws), …] as masks, the last ones gilded where the list of colours says so."""
    for i, d in enumerate(desenhos):
        m = F.mascara(d); camadas(F, [m], h, jeito, w, .003 + .003 * i); F.pinta(m, cores[i], 1, .33 if cores[i] == OURO else .5, int(cores[i] == OURO))


def corrido(f, n, y0=.12, y1=.34, partes=(None,), **k): return lambda F: alto(F, [(lambda c, p, q=q: f(c, p, L, y0, y1, n, **(dict(parte=q) if q is not None else {}), **k)) for q in partes])
def solto(f, *a, partes=(0, 1, 2)): return lambda F: alto(F, [(lambda c, p, q=q: f(c, p, *a, parte=q)) for q in partes])
def fios(F):
    for P, frente in mo.tranca(L, .23, .055, 3): m = F.mascara(lambda c, p: c.drawPath(mo.fita(P, .034), p)); x = (np.arange(F.nx) + .5) / F.px; F.z = np.where(m > .5, np.maximum(F.z, F.secao(m, 'redondo', .017) * .012 + np.interp(x, P[:, 0], frente)[None] * .007), F.z); F.pinta(m, CLARO)
def rama(F):
    for q in mo.gavinha(L, .03, .41, 2, 4, tipos=('roseta', 'lirio')):
        if q[0] in ('caule', 'folha'): alto(F, [lambda c, p: c.drawPath(mo.fita(q[1], q[2]), p)], .006, 'redondo', .006, ('#9fb07a' if q[0] == 'folha' else CLARO,))
        if q[0] == 'flor': alto(F, [(lambda c, p, k=k: mo.flor(c, p, *q[1:], k)) for k in (0, 1, 2)], cores=(CLARO, RUBRO, OURO))
def claro(F): F.c[:] = lin(hexa(CLARO))
def cabeca(e=1.0, **k):
    pal = dict(pele='#e6c09a', dedo='#e6c09a', sombra='#b57a58', corado='#d3a077', cabelo='#8a5233', cacho='#8a5233', mecha='#43261f', claro='#c98a52', barba='#8a5233', olho='#f6eedd', iris='#3a2420', linha='#43261f', labio='#a04a3a', orelha='#d9ab84', fita=CLARO, veu='#d9b7a4', chapeu='#c98f4c', aba='#e0b46c', elmo='#d9a13f', penacho=RUBRO)
    return lambda F: Quadro(F).desenha(ge.poe_camadas(ge.cabeca(**k), .30, .24 if e == 1 else .22, 0, e), pal, larg=.004)
def fera(q, x, y, k, pal): return lambda F: Quadro(F).desenha(ge.poe_camadas(q, x, y, 0, k), pal, larg=.004)
LEAO = dict(juba0='#a65a34', juba1='#8a4529', juba2='#bd733f', jubal='#dd9c5a', jubas='#5e2c1f', jubaf='#5e2c1f', orelha='#d3984f', orelhad='#6e3a26', boca='#5a1f1c', lingua='#b8584a', dente='#f4eddc', cara='#dba65e', caraq='#c48a45', caram='#f0d3a0', carae='#b87c3e', carac='#eac283', nariz='#4a2c26', linha='#4a2a20', ponto='#4a2a20', olho='#f6e3a4', iris='#3a2018')
GRIFO = dict(crista=RUBRO, cristal='#dd8a5e', orelha='#ecdcb8', orelhad='#a8765a', pescoco='#d6b988', pena='#e3cc9f', penac='#f7ecd4', fina='#9a6f4a', cabecag='#f3e6c8', boca='#6a2420', lingua='#b8584a', bico='#d9a13f', bicoc='#f3cf7c', linha='#3a2018', olho='#f7edd6', iris='#5a2c1a', brilho='#fff6e0', q0='#e9dcc0', q0c='#f7efdc', q1='#4f7fa8', q1c='#83aecb', q2='#b34a34', q2c='#d5775a', haste='#e2b95f', cob='#d9a13f', cobc='#f0c674', cob2='#efe2c6', cob2c='#fbf4e2', braco='#7fa6c2', bracoc='#b5cfdd')

QUE = [('meandro', lambda F: alto(F, [lambda c, p: mo.meandro(c, p, L, .12, .34, 4), lambda c, p: mo.meandro(c, p, L, .12, .34, 4, parte=2)], jeito='chanfro', w=.004)), ('greca', corrido(mo.greca, 3)), ('onda', corrido(mo.onda, 3)), ('espirais', corrido(mo.espirais, 3)), ('tranca', fios), ('agua', corrido(mo.agua, 6)),
    ('ovos  ·  of.ovo_dardo', lambda F: (claro(F), of.ovo_dardo(F, .10, .36, 3, .030, FUNDO))), ('contas  ·  of.contas', lambda F: (claro(F), of.contas(F, .23, .055, 3, .035))), ('denticulos', corrido(mo.denticulos, 5)), ('folhas_agua', lambda F: alto(F, [lambda c, p: mo.folhas_agua(c, p, L, .10, .36, 4), lambda c, p: mo.folhas_agua(c, p, L, .10, .36, 4, 'veio')], cores=(CLARO, OURO))), ('palmeta', solto(mo.palmeta, .30, .10, .30, 9, 0, 2.5, 1.0, .19)), ('lotus', solto(mo.lotus, .30, .09, .30, 0, partes=(0, 1))),
    ('acanto  ·  folhagem', lambda F: folhagem(F, .30, .04, .37, CLARO, .010)), ('acanto(cai=.8)', lambda F: folhagem(F, .20, .04, .36, CLARO, .010, cai=.8, larg=.36)), ('roseta', solto(mo.roseta, .30, .23, .17)), ('sol', solto(mo.sol, .30, .23, .18, partes=(None,))), ('louro', solto(mo.louro, [(.06, .16), (.30, .28), (.54, .24)], .15)), ('ramada  ·  of.grinalda', lambda F: of.ouro(F, of.grinalda(F, .23, .20, 1, CLARO, .080, .016, .060)[1])),
    ('escamas', lambda F: alto(F, [lambda c, p: mo.escamas(c, p, 0, .08, L, .38, .035), lambda c, p: mo.escamas(c, p, 0, .08, L, .38, .035, 'linha')], .004, 'redondo', .004, (CLARO, OURO))), ('guirlanda', solto(mo.guirlanda, .06, .54, .36, .16, .13, partes=(0, 1, 2, 3))), ('gavinha', rama), ('ge.cabeca', cabeca(barba=.6, fita='louro')), ("ge.cabeca('coque', veu)", cabeca(cabelo='coque', veu=True)), ('ge.cabeca(elmo)', cabeca(.84, elmo=True)),
    ("ge.cabeca('trancas')", cabeca(cabelo='trancas', fita=1)), ('fe.cabeca_leao', fera(fe.cabeca_leao(1., 3), .20, .26, .62, LEAO)), ('fe.cabeca_grifo', fera(fe.cabeca_grifo(.5, ((-.02, -.02), (-.03, -.12), (-.05, -.22), (-.06, -.30)), (.105, .12, .15, .17)), .28, .31, .80, GRIFO)), ('fe.asa', fera(fe.asa(1.18, 3, abre=.8), .44, .07, .30, GRIFO)), ('fe.cabeca_cao', fera(fe.cabeca_cao(), .24, .22, 1.3, dict(cara='#d9c7a6', orelha='#a5835c', olho='#f3e6c8', iris='#2a1a18', linha='#3a2018', nariz='#2a1a18'))), ('ge.punho', lambda F: Quadro(F).desenha(ge.poe_camadas(ge.punho(.2, 1.4)[0], .14, .23, 0, 2.6), dict(pele='#e6c09a', dedo='#e6c09a', linha='#43261f', sombra='#b57a58'), larg=.004))]


if __name__ == '__main__':
    w, h = int(L * PPM), int(.44 * PPM); rot = 26; W = Image.new('RGB', (COL * (w + 6) + 6, LIN * (h + rot + 6) + 6), '#14161c'); tmp = os.path.join(of.dir, 'cela.png'); os.makedirs(of.dir, exist_ok=True); S = skia.Surface(*W.size); cv = S.getCanvas(); cv.clear(skia.Color(0, 0, 0, 0)); fonte = skia.Font(skia.Typeface('DejaVu Sans'), 14); tinta = skia.Paint(AntiAlias=True, Color=skia.Color(232, 224, 206))
    for i, (nome, faz) in enumerate(QUE): F = Folha(L, .44, PPM, 2, seed=i + 1, W=w, H=h); F.c[:] = lin(hexa(FUNDO)); F.em_x = False; faz(F); ver(F.assa(), tmp); x, y = 6 + i % COL * (w + 6), 6 + i // COL * (h + rot + 6); W.paste(Image.open(tmp).convert('RGB').resize((w, h)), (x, y)); cv.drawString(nome, x + 4, y + h + 18, fonte, tinta)
    t = Image.fromarray(S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)); W.paste(t, (0, 0), t); W.save(os.path.join(AQUI, 'prancha-motivos.jpg'), quality=86); print(W.size, len(QUE))
