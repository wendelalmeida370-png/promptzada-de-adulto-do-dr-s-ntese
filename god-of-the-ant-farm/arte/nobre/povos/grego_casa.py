# grego_casa: the small household of the Greek palace that is lived in — «o marfim e o mar» (planos/vitrine.md §9) —: the cradle the house
# rocks its youngest in. On grego_estado.py's bench, of the same two woods, the same bone and the same blue; its linen a model of its own (what
# one lies on is of what the people has: js/sala-grego-corte.js, ROUPA).
#   TAM=512 VENV/bin/python arte/nobre/povos/grego_casa.py casa [ver] | pacote        writes js/nobre-grego-corte-4.js
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
os.environ.setdefault('TAM', '512'); os.environ.setdefault('FINO', '1.5')
import grego_estado as e
from grego_estado import *

A = Atelie('grego', grupo='corte', sufixo='-4', Q={'casa': dict(a=60, n=50, o=60)}, relevo=dict(casa=.45)); e.A = A; e.assado, e.guarda = A.assado, A.guarda


def berco(b):
    """The cradle: .55 × .95 × .50, on two rockers; the child's head at −z, under the dolphin."""
    X, Z = .205, .405; yl = lambda x: .012 + .105 * (np.abs(x) / .262) ** 2
    xs = lambda n: np.stack([np.linspace(-.262, .262, n), yl(np.linspace(-.262, .262, n)) + .018, 0 * np.linspace(0, 1, n)], 1); sec = lambda n, k=1.: [(math.cos(a) * .017 * k, math.sin(a) * .021 * k) for a in np.arange(n) * TAU / n]
    b.poe('n-balanco', f.varre(sec(40), xs(300), up=(0, 1, 0)), f.varre(sec(6, 1.04), xs(13), up=(0, 1, 0)), id=3, gaiola=.007, peso=.9); b.torno('n-pinha', (('p', .001, -.024), ('r', .024, 0, .55), ('r', .001, .024, .55)), None, 8, id=5, res=120, gaiola=.004, peso=.7)
    for n, H in (('n-poste', .425), ('n-pe', .300)):
        P = (('p', .015, .0), ('p', .017, .010), ('r', .017, .022, .5), ('p', .013, .024), ('p', .017, .030), ('p', .017, .220), ('p', .013, .226), ('r', .013, .238, .6), ('p', .012, .240), ('c', .015, H - .050, .012), ('r', .015, H - .040, .5), ('p', .010, H - .038), ('c', .017, H - .018, .3), ('r', .001, H, .4))
        def rt(U, V, an, y, H=H): return 0 * y, dict(ouro=aneis(y, (.010, .022), (.226, .238), (H - .050, H - .040)), marfim=aneis(y, (H - .038, H + .01)))
        b.torno(n, P, rt, 8, id=1, res=160, peso=.9)
    # the board at its head: the dolphin at the leap in a field of the sea's blue, two waves under it; the foot's, lower: the waves
    def quadro(h, delf):
        D = Des(.384, h, 1500); D.cor(D.ret(.020, .020, .364, h - .020), 'azul'); D.F.z -= .003 * D.F.secao(D.ret(.018, .018, .366, h - .018), 'chanfro', .004); D.filete(.012, .012, .372, h - .012, .0045, .0018)
        for i in range(8): D.img(ONDA(), .022 + i * .0425, .023, .0425, .026, .0026, 'marfim', vira=True)
        if delf: D.cola(DOLF(), .192, .135, .215, .0085, dict(corpo='marfim', nadadeira='ouro', olho='escuro')); [roseta(D, x, y, .013, 8, alto=.0016) for x, y in ((.052, h - .052), (.332, h - .052))]
        else: [roseta(D, x, .080, .016, 8, alto=.0018) for x in (.075, .192, .309)]
        return D
    b.prancha('n-cabeceira', .384, .225, .020, {'Z': quadro(.225, 1), 'z': quadro(.225, 1)}, r=.003, id=3, faces='yYzZ', passo=.0012, peso=1.3); b.prancha('n-pezeira', .384, .112, .020, {'Z': quadro(.112, 0), 'z': quadro(.112, 0)}, r=.003, id=3, faces='yYzZ', passo=.0012, peso=1.1)
    # its two sides: cedar, a line of ivory beads, the meander of the sea along the rail
    D = Des(.780, .150, 1200); D.filete(.010, .010, .770, .140, .0040, .0016); D.cor(D.ret(.018, .092, .762, .132), 'azul'); D.filete(.018, .092, .762, .132, .0030, .0012, 'marfim')
    for i in range(17): D.img(ONDA(), .022 + i * .0433, .095, .0433, .030, .0024, 'marfim', vira=True)
    for i in range(3): D.img(PALM(), .135 + .220 * i, .022, .062, .062, .0028, 'marfim')
    for x in (.280, .500): roseta(D, x - .004, .052, .016, 10, alto=.0018)
    b.prancha('n-lado', .780, .150, .018, {'Z': D}, r=.003, id=4, faces='yYzZ', passo=.0013, peso=1.2); b.prancha('n-fundo', .400, .012, .790, None, id=9, faces='yY', passo=.006, peso=.15)
    P = (('p', .001, 0), ('p', .010, .001), ('p', .010, .389), ('p', .001, .390)); b.torno('n-corrimao', P, lambda U, V, an, y: (0 * y, dict(marfim=aneis(y, (.185, .205)), ouro=aneis(y, (.178, .184), (.206, .212)))), 6, id=1, res=90, peso=.7)
    # the child's bed: a full mattress, a small pillow, the cover turned down over the foot
    almofada(b, 'n-colchao', .385, .780, .120, 11, ((.150, .004), (.135, .002))); almofada(b, 'n-travesseiro', .270, .175, .085, 12, ((.100, .004),)); almofada(b, 'n-coberta', .400, .500, .070, 13, ((.165, .007), (.148, .003))); m = b['n-coberta'].alta; k = np.asarray(m.A['azul'] if hasattr(m, 'A') else 0); m.marca(rubro=1 - k, marfim=0 * k)
    ys = .070 + .012
    b.monta('berco', ('n-balanco', T(0, 0, Z), T(0, 0, -Z)), ('n-pinha', *[T(sx * .262, .135, sz * Z) for sx in (1, -1) for sz in (1, -1)]), ('n-poste', T(X, .072, -Z), T(-X, .072, -Z)), ('n-pe', T(X, .072, Z), T(-X, .072, Z)), ('n-cabeceira', T(0, .345, -Z)), ('n-pezeira', T(0, .240, Z)), ('n-lado', T(X, .225, 0, q90), T(-X, .225, 0, -q90)), ('n-fundo', T(0, .150, 0)),
            ('n-corrimao', T(-.195, .464, -Z, 0, 0, -q90), T(-.195, .303, Z, 0, 0, -q90)), anc=dict(colchao=(0, .27, .05, .30, .60)))
    b.monta('berco-roupa', ('n-colchao', T(0, .195, 0)), ('n-colchao-corda', T(0, .195, 0)), ('n-travesseiro', T(0, .272, -.265, .05, .12)), ('n-travesseiro-corda', T(0, .272, -.265, .05, .12)), ('n-coberta', T(0, .262, .130)), ('n-coberta-corda', T(0, .262, .130)))
    b.perto['berco'] = [((0, .3, 0), 1.3, 30, 30), ((0, .3, -.4), .9, 180, 8), ((.2, .22, .1), .9, 70, 12)]


@A.feito
def casa(tam=TAM): e._pinta('casa', A.assado('casa', lambda: e._assa((berco,), tam)))


if __name__ == '__main__': A.main()
