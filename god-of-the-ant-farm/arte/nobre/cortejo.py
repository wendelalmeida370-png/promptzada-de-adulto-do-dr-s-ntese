# cortejo: a procession in low relief, for any people — riders, cars, loose horses, people on foot who carry what the scene gives
# them —, from a list that says who goes where and how they stand (the bodies are the game's own, posed: figura.figuras; their
# clothes and heads are drawn: gente.py). The paints are the people's (T, on the model of TINTAS).
#   from cortejo import cortejo, cavalo, gente, T_, P_, M_, K_, TINTAS
#   CENA = [('cav', 1.7, cavalo('canter', 11, 'baio'), gente(cor='mar', cab=dict(barba=.4), lanca=.6)), ('pe', 4.7, gente(fem=1, veste=[P_()], leva='bandeja'))]
#   of.banda('friso', 8., 1., lambda F, pedra: cortejo(CENA, F, dir, pedra, TINTAS), moldes)
# horse: cavalo(passo, seed, pelo, manta, crina, y, pescoco=, cabeca=, cauda=) — passo: galope, canter, solto, trote, passo, empina, escoice.
# person: gente(cor, cor2, cor3, cinto, capa + vento + comp, cab={gente.cabeca's}, pelo, pose={joints}, lanca=angle, atras=1; on foot also
#   veste=[T_(), P_(), M_(), K_()], e=.66 for a child, vira, leva='hidria'|'cabeca'|'bandeja'|'lira'|'cajado'|'ramo', na='D'|'E', puxa=(x, y) of a bridle).
import os
import numpy as np
from multiprocessing import Pool
import figura as fg, gente as ge, motivos as mo
from relevo import figuras

TINTAS = dict(pele='#e6c9a8', ouro='#f0c674', aspero=.33,
    panos=dict(marfim=('#f1ecdf', .7), rubro=('#a8513c', .80), mar=('#5d84ad', .72), ocre=('#d2a75e', .72), rosa=('#cf9d84', .7), verde=('#8b9d78', .7)),
    pelos=dict(branco=('#f3eee4', .7), baio=('#cfa57a', .60), castanho=('#a9765a', .64), tordo=('#c3c3c4', .65), isabel=('#e3caa0', .6)),
    cabelos=dict(castanho=('#6d4426', '#3a2418', '#9a6a3c'), louro=('#a5762f', '#6a4518', '#d2a75e'), preto=('#3f3029', '#1f1815', '#6b5546'), ruivo=('#8a4a26', '#4c2413', '#ba7440'), cinza=('#b5ab9b', '#7a7164', '#ddd5c6')))
def cavalo(passo, seed, pelo='branco', manta=None, crina=None, y=0, **k): return dict(passo=passo, seed=seed, _pelo=pelo, _manta=manta, _y=y, **({'_crina': crina} if crina else {}), **k)
def gente(**k): return k
T_, P_, M_, K_ = (lambda n: lambda **k: (n, k))('tunica'), (lambda n: lambda **k: (n, k))('peplo'), (lambda n: lambda **k: (n, k))('manto'), (lambda n: lambda **k: (n, k))('capa')     # (the clothes: tunic, peplos, mantle, cloak — gente.VESTES)


def _roupa(g, T):
    """The colours of one dressed person: each cloth by its name."""
    CORES, PELE = T['panos'], T['pele']
    c = lambda n, k=.72: (CORES[n][0], CORES[n][1] * k / .72); cor = g.get('cor', 'marfim'); return {'corpo': (PELE, .62, .5), 'tunica': c(cor), 'dobrado': c(g.get('cor2', cor)), 'manto': c(g.get('cor3', 'mar')), 'capa': c(g.get('capa', 'rubro')), 'cinto': c(g.get('cinto', 'rubro'), .8), 'calca': ('#6b4a30', .8, .6)}


def _cara(g, T):
    CORES, PELE, OURO, OURO_ASP = T['panos'], T['pele'], T['ouro'], T['aspero']; a, b, c = T['cabelos'][g.get('pelo', 'castanho')]; o = (OURO, 1, OURO_ASP, 1); return dict(pele=(PELE, .62, .5), dedo=(PELE, .62, .5), orelha=('#dcb089', .6), corado=('#d9a988', .35), cabelo=(a, .9, .6), cacho=(a, .9, .6), barba=(a, .9, .6), mecha=(b, .6), claro=(c, .5), fita=o if g.get('ouro', 1) else (CORES['rubro'][0], .8), veu=CORES[g.get('veu', 'marfim')], elmo=o, penacho=(CORES[g.get('penacho', 'rubro')][0], .85, .7), linha=('#5a3a2a', .7), olho=('#f3ead8', .9), iris=('#33251c', .9), labio=('#9a4a38', .7), aba=('#c8a878', .85, .7), chapeu=('#c8a878', .85, .7))


def _gente(cena):
    """What to ask of the game for a list of riders and walkers: only bodies and how they stand (gente.py dresses them)."""
    ped = []
    for i, q in enumerate(cena):
        if q[0] == 'carro': ped += [dict(id='%dc' % i, gente='idle', chao=0, t=.2, pose=dict(shRp=-1.15, elR=.55, shLp=-1.0, elL=.75, lean=.16, neck=-.05, grip=1, gripL=1)), dict(id='%dg' % i, gente='idle', chao=0, t=.7, pose=dict(shRp=-.55, elR=1.2, shLp=.5, elL=.3, lean=.05, hipR=-.35, knR=.5, neck=.05))]; continue
        if q[0] not in ('cav', 'pe'): continue
        g = q[3] if q[0] == 'cav' else q[2]; pose = dict(g.get('pose', {}))
        if q[0] == 'cav': pose = dict(dict(hipL=-.95, hipR=-.95, knL=1.05, knR=1.05, anL=.35, anR=.35, lean=.08, shRp=-.75, elR=.75, shLp=-.7, elL=.8), **pose); pose.update(grip=1, gripL=1)
        ped.append(dict(id=str(i), gente=g.get('faz', 'idle'), t=g.get('t', .3 * i), sp=g.get('sp', 0), fem=g.get('fem', 0), chao=0, pose=pose))
    return ped


def _barro(a):
    faz, k, px = a; return fg.molda(faz(**k), px)


def _biga(e=0.):
    """The car: a light rail of bent wood, a wheel with its spokes, the pole."""
    B = fg.Barro(); c = (-1.62, .40); x0, x1 = -2.02, -1.12
    B.cap((x0, .56, .05), (x1, .60, .05), .035, .035, .01, 'carro'); B.fio([(x1 - .02, .60, .10), (x1 + .06, .78, .10), (x1 + .03, 1.00, .10), (x1 - .08, 1.10, .10), (x1 - .26, 1.08, .10), (x1 - .46, .92, .10), (x0 + .10, .74, .10), (x0 + .02, .58, .10)], .026, .01, 'aro'); B.fio([(x1 - .20, .60, .10), (x1 - .12, .84, .10), (x1 - .20, 1.08, .10)], .015, .01, 'aro'); B.fio([(x1 - .42, .60, .10), (x1 - .40, .78, .10), (x1 - .46, .93, .10)], .015, .01, 'aro')
    B.elip((x1 - .16, .82, .05), (.17, .24, .03), .1, .01, 'couro'); B.elip((x1 - .48, .72, .05), (.20, .15, .03), -.2, .01, 'couro'); B.fio([(x1, .60, .0), (-.75, .62, .0), (-.10, .98, -.02), (.42, 1.44, -.02)], .026, .01, 'aro')
    B.anel((*c, .24), .40, .030, .004, 'roda', .9); B.anel((*c, .24), .365, .012, .01, 'roda', .8); B.elip((*c, .27), (.062, .062, .08), 0, .01, 'cubo'); B.anel((*c, .30), .062, .012, .004, 'cubo')
    for i in range(8): a = i * np.pi / 4 + .22; B.cap((c[0] + .05 * np.cos(a), c[1] + .05 * np.sin(a), .245), (c[0] + .38 * np.cos(a), c[1] + .38 * np.sin(a), .24), .022, .013, .012, 'roda')
    return B


def _vaso(tipo):
    B = fg.Barro()
    if tipo == 'hidria': B.elip((0, .20, 0), (.150, .165, .15), 0, .04, 'vaso'); B.cap((0, .02, 0), (0, .06, 0), .075, .05, .02, 'vaso'); B.cap((0, .33, 0), (0, .43, 0), .070, .050, .03, 'vaso'); B.cap((-.02, .46, 0), (.02, .46, 0), .072, .072, .015, 'vaso', .9); B.fio([(-.06, .43, .02), (-.17, .42, .02), (-.17, .30, .02), (-.13, .25, .02)], .014, .01, 'vaso'); B.fio([(.13, .22, .06), (.185, .26, .06), (.14, .29, .06)], .013, .01, 'vaso')
    elif tipo == 'bandeja':
        B.cap((-.24, .02, 0), (.24, .02, 0), .022, .022, .01, 'vaso')
        for i, (x, y, r) in enumerate([(-.16, .07, .055), (-.05, .075, .06), (.06, .07, .055), (.165, .068, .05), (-.10, .15, .05), (.01, .155, .055), (.11, .145, .048), (-.04, .22, .042), (.05, .215, .042)]): B.elip((x, y, .02), (r, r, r), 0, .003, 'fruta')
    elif tipo == 'lira':
        for s in (1, -1): B.fio([(s * .05, .02, 0), (s * .15, .10, 0), (s * .17, .24, 0), (s * .10, .36, 0), (s * .12, .46, 0)], [.024, .020, .017, .015, .010], .01, 'lira')
        B.elip((0, .04, 0), (.115, .085, .05), 0, .02, 'casco'); B.cap((-.16, .40, .01), (.16, .40, .01), .013, .013, .006, 'lira')
        for i in range(5): B.cap((-.05 + i * .025, .06, .045), (-.066 + i * .033, .40, .02), .0045, .0045, .001, 'lira')
    return B


def cortejo(cena, F, dirr, pedra, T=TINTAS, chao=.062, EC=.352, EG=.455):
    """Lays a list of riders, cars and walkers in low relief, the farthest first, their feet at `chao`. Each: ('cav', x, horse{…}, person{…}) |
    ('pe', x, person{…}) | ('carro', x, horse{…}, horse{…}, {capa, cor, cor3, couro}) | ('solto', x, horse{…}). dirr: a folder for the posed
    bodies; pedra: the colour of the stone alone; T: the people's paints; EC, EG: the scale of those who ride and of those on foot."""
    os.makedirs(dirr, exist_ok=True); Fs = figuras(_gente(cena), dirr); C = fg.Cena(F, pedra); px, pg = F.px * EC, F.px * EG; ped = []; OURO, OURO_ASP, CORES, PELO = T['ouro'], T['aspero'], T['panos'], T['pelos']
    for i, q in enumerate(cena):
        if q[0] in ('cav', 'solto'): ped.append(((i, 0), (fg.cavalo, {k: v for k, v in q[2].items() if k[0] != '_'}, px)))
        if q[0] == 'carro': ped += [((i, 0), (fg.cavalo, {k: v for k, v in q[2].items() if k[0] != '_'}, px)), ((i, 1), (fg.cavalo, {k: v for k, v in q[3].items() if k[0] != '_'}, px)), ((i, 2), (_biga, {}, px))]
        if q[0] == 'pe' and q[2].get('leva') in ('hidria', 'cabeca', 'bandeja', 'lira'): ped.append(((i, 0), (_vaso, dict(tipo='hidria' if q[2]['leva'] == 'cabeca' else q[2]['leva']), pg * (.62 if q[2]['leva'] == 'cabeca' else 1))))
    with Pool(3) as p: P = dict(zip([a for a, _ in ped], p.map(_barro, [b for _, b in ped], 1)))
    ouro_ = (OURO, 1, OURO_ASP, 1)
    def corcel(i, j, k, x, y, sobe, alto=.040):
        B = fg.cavalo(**{a: v for a, v in k.items() if a[0] != '_'}); pelo = PELO[k.get('_pelo', 'branco')]; cr = k.get('_crina', '#d9b271'); C.por(P[i, j], x, y, EC, alto, sobe, {'crina': (cr, .85, .6), 'cauda': (cr, .85, .6), 'casco': ('#6b5a48', .8, .5), 'olho': ('#33251c', .9, .3), '*': (*pelo, .5)}); g = lambda n: (x + B.pontos[n][0] * EC, y + B.pontos[n][1] * EC); return B, g
    def manta(k, B, g, x, y, i):
        """The saddle cloth: a red skin over the back, its hem gold."""
        if not k.get('_manta'): return
        p = P[i, 0]; e = B.eixo; sx, sy = B.pontos['sela'][:2]; H, W = p.h.shape; X = p.x0 + (np.arange(W) + .5) / p.px; Y = p.y0 + (H - np.arange(H) - .5) / p.px; X, Y = np.meshgrid(X, Y); u = (X - sx) * np.cos(e) + (Y - sy) * np.sin(e); v = -(X - sx) * np.sin(e) + (Y - sy) * np.cos(e); d = np.maximum(np.abs(u + .02) - .22 + .10 * (v + .25), -v - .34 - .03 * np.sin(u * 40)); m = p.m & (d < 0) & p.tags.get('corpo', p.m); Q = fg.Peca(p.h, m, {'manta': m & (d < -.035), 'barra': m & (d >= -.035)}, p.x0, p.y0, p.px); C.por(Q, x, y, EC, .040, .003, {'manta': (*CORES[k['_manta']], .75), 'barra': ouro_}, ref=np.percentile(p.h[p.m], 97))
    def arreio(g, mao):
        cor = OURO; F_ = lambda *a: [g(n) if isinstance(n, str) else n for n in a]; b = g('boca'); n = g('nuca'); f = g('focinho'); qx = g('queixo')
        for l in ([b, n], [f, qx], [n, qx]): C.fio(l, .0060, cor, .0025, OURO_ASP, 1)
        if mao is not None: C.fio(mo.bez(b, (b[0] * .7 + mao[0] * .3, b[1] - .035), (b[0] * .4 + mao[0] * .6, min(b[1], mao[1]) - .03), mao, 20), .0060, cor, .003, OURO_ASP, 1)
    def capote(g, i): return [('capa', dict(vento=.40 + .45 * g.get('vento', .5), comp=g.get('comp', .30) / EC, largo=.40, seed=i + 3, sobe=.10 * g.get('vento', .5), onda=.07))] if g.get('capa') else []
    def testa(J, x, y, e, g, seed, vira=False):  # (the drawn head on its neck: a little greater than life, or at this size it would be lost)
        c = J['cab']; C.cabeca(ge.poe_camadas(ge.cabeca(**dict(dict(cabelo='curto', seed=seed), **g.get('cab', {}))), x + c[0] * e, y + c[1] * e, c[2] + g.get('acena', 0), e * 1.12, vira), _cara(g, T), e)
    def lanca(m, ang, L0=.42, L1=.30, cor='#d9b271'):
        d = np.array([np.cos(ang), np.sin(ang)]); a, b = np.array(m[:2]) - d * L0, np.array(m[:2]) + d * L1; C.fio([a, b], .0085, cor, .0035, .5, 0); C.fio([b + d * t for t in np.linspace(-.004, .055, 9)], [.002, .012, .017, .018, .016, .013, .009, .005, .001], OURO, .005, OURO_ASP, 1)
    for i, q in sorted(enumerate(cena), key=lambda o: (o[1][0] != 'pe', -o[1][1])):  # (the first in line is the farthest: each horse's head is clear before the tail of the next)
        x = q[1]
        if q[0] == 'cav':
            k, g = q[2], q[3]; y = chao + k.get('_y', 0); B, gp = corcel(i, 0, k, x, y, k.get('_sobe', .006)); manta(k, B, gp, x, y, i); s = B.pontos['sela']; V, J = ge.vulto(Fs[str(i)], px, [('tunica', dict(dict(ate=.40, seed=i + 1, manga=.36), **g.get('veste', {})))] + capote(g, i), (s[0] - .02, s[1] + .055), B.eixo * .45 + g.get('gira', 0), 1.02, vista='lado'); pt = lambda n: (x + J[n][0] * EC, y + J[n][1] * EC)
            if g.get('lanca') is not None and g.get('atras'): lanca(pt('punhoD'), g['lanca'], *g.get('la', (.30, .30)))
            arreio(gp, None); C.por(V, x, y, EC, .038, .007, _roupa(g, T)); testa(J, x, y, EC, g, i); m = pt('punhoE' if g.get('redea', 'E') == 'E' else 'punhoD'); arreio(gp, m)
            if g.get('lanca') is not None and not g.get('atras'): lanca(pt('punhoD'), g['lanca'], *g.get('la', (.30, .30)))
        elif q[0] == 'solto':
            k = q[2]; y = chao + k.get('_y', 0); B, gp = corcel(i, 0, k, x, y, k.get('_sobe', .006)); manta(k, B, gp, x, y, i); arreio(gp, k.get('_mao'))
        elif q[0] == 'carro':
            y = chao; k1, k2 = q[2], q[3]; B1, g1 = corcel(i, 0, k1, x + .055, y + .012, .004, .032); arreio(g1, None); pas = Fs['%dg' % i], Fs['%dc' % i]; Vg, Jg = ge.vulto(pas[0], px, [('tunica', dict(seed=31 + i))] + capote(dict(capa=1, vento=.55, comp=.26), i), (-1.86, 1.52), 0, 1.04, vista='lado'); Vc, Jc = ge.vulto(pas[1], px, [('tunica', dict(seed=37 + i, ate=.94, manga=.6))], (-1.46, 1.52), -.05, 1.04, vista='lado'); pt = lambda J, n: (x + J[n][0] * EC, y + J[n][1] * EC)
            gg = dict(capa=q[4].get('capa', 'rubro'), cor=q[4].get('cor', 'marfim'), cab=dict(cabelo='curto', elmo=True)); C.por(Vg, x, y, EC, .034, .005, _roupa(gg, T)); testa(Jg, x, y, EC, gg, 31); gc = dict(cor=q[4].get('cor3', 'marfim'), pelo='preto', cab=dict(cabelo='curto', barba=.3, fita=1)); C.por(Vc, x, y, EC, .034, .005, _roupa(gc, T)); testa(Jc, x, y, EC, gc, 37)
            C.por(P[i, 2], x, y, EC, .014, .006, {'aro': ouro_, 'cubo': ouro_, 'roda': ('#7a4a2c', .9, .5), 'couro': (*CORES[q[4].get('couro', 'rubro')], .6), 'carro': ('#7a4a2c', .9, .5)})
            B2, g2 = corcel(i, 1, k2, x, y, .008); arreio(g2, None); mao = pt(Jc, 'punhoD')
            for gg, d in ((g1, .006), (g2, 0)):
                j = gg('jugo'); b = gg('boca'); C.fio(mo.bez(mao, (mao[0] + .06, mao[1] - .01 + d), (j[0] - .08, j[1] + .02 + d), (j[0], j[1] + d), 16), .0055, OURO, .003, OURO_ASP, 1); C.fio(mo.bez((j[0], j[1] + d), (j[0] + .03, j[1]), (b[0] - .04, b[1] - .03), b, 16), .0055, OURO, .003, OURO_ASP, 1)
            pe, ba, ju = g2('peito'), g2('barriga'), g2('jugo'); C.fio(mo.bez(ju, (ju[0] + .05, ju[1] - .06), (pe[0] - .01, pe[1] + .06), pe, 16), .011, OURO, .003, OURO_ASP, 1)
        elif q[0] == 'pe':
            g = q[2]; ee = EG * g.get('e', 1.); s_ = -1 if g.get('vira') else 1; V, J = ge.vulto(Fs[str(i)], pg * g.get('e', 1.), g['veste'], (0, 0), g.get('gira', 0), 1., g.get('vista', 'tres'), g.get('vira', False)); y = chao - V.y0 * ee - .02 * ee; pt = lambda n: (x + J[n][0] * ee, y + J[n][1] * ee); m = pt('punho' + g.get('na', 'D')); t = g.get('leva')
            def coisa():
                if t == 'hidria': C.por(P[i, 0], m[0] + s_ * .035, m[1] - .06, ee, .016, .004, {'*': ouro_})
                if t == 'cabeca': c = J['cab']; C.por(P[i, 0], x + c[0] * ee - s_ * .006, y + (c[1] + .150) * ee, EG * .62, .020, .004, {'*': ouro_})
                if t == 'bandeja': C.por(P[i, 0], m[0] + s_ * .015, m[1] + .010, ee, .015, .004, {'vaso': ouro_, 'fruta': ('#a8502f', .85, .5)})
                if t == 'lira': C.por(P[i, 0], m[0] + s_ * .02, m[1] - .07, ee, .013, .005, {'casco': ('#7a4a2c', .9, .5), 'lira': ouro_})
                if t == 'cajado': C.fio([(m[0] - s_ * .02, chao + .005), (m[0] + s_ * .012, min(m[1] + .20, .93))], .0085, '#8a5a34', .004, .55, 0)
                if t == 'ramo':
                    P0 = mo.bez((m[0] - s_ * .01, m[1] - .03), (m[0] + s_ * .01, m[1] + .05), (m[0] + s_ * .04, m[1] + .12), (m[0] + s_ * .03, m[1] + .21), 30); C.fio(P0, .006, '#8a5a34', .003, .55, 0); fo = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.poe(mo.bez((0, 0), (.012, .006), (.03, .008), (.046, .002), 10), *P0[4 + j * 3], np.pi / 2 + s_ * (-.95 + 1.0 * (j % 2 * 2 - 1))), [.002, .013, .012, .001], (0, 0)), p) for j in range(8)]); F.poe(fo, .005, 'folha', .005, 'soma'); F.pinta(fo, '#5f7a45', .95)
            if t in ('cabeca', 'cajado'): coisa()
            C.por(V, x, y, ee, .046, .007, _roupa(g, T)); testa(J, x, y, ee, g, 60 + i, g.get('vira', False)); t in ('cabeca', 'cajado') or coisa()
            if g.get('puxa'): xh, yh = g['puxa']; C.fio(mo.bez((xh, yh), (xh + .03, yh - .05), (m[0] - .03, m[1] - .04), m, 16), .0060, OURO, .003, OURO_ASP, 1)
    return C
