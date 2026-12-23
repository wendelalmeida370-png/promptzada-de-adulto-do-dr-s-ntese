# asteca_templo: what only the Aztec temple has — «a montanha da água» (planos/vitrine.md §9): the mouth of the earth, a beast of the people's
# own whose jaws are the shrine's door; the crest of the roof, pierced, the rain's face between its clouds; the serpents coiled among shells of
# the terraces' framed bands, the plumed back of the balustrades; the priestess who brings the smoke of copal to the door.
#   VENV/bin/python arte/nobre/povos/asteca_templo.py [boca crista faixas dama …] [--argila | --rasc | --tinta] [--pesa | --grava]
# --argila: only the clay, to look at; --rasc: a quarter of the points; --tinta: painted again from the last bake; --grava writes
# js/nobre-asteca-5.js with what the draft folder ($NOBRE_RASCUNHO/templo) has. The hand that draws the reliefs is the front's (asteca_fora.py: Cod).
import os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import asteca_fora as af
from asteca_fora import f, mo, nd, np, Folha, Pacote, ruido, lin, hexa, ver, mapas, pano_, recorte, longe, leves, via, cur, bez, Cod, fundo_, acaba, grecas, corpo_cobra, cabeca_cobra, terra, t_, inteira, liso_, VERM, REB, TURQ, OCRE, VERDE, AZUL, PRETO, ROSA, BRANCO, PELE, FUNDO, LINHA
DIR = os.path.join(os.path.dirname(af.DIR), 'templo'); RASC, ARGILA, TINTA_ = ('--' + k in sys.argv for k in ('rasc', 'argila', 'tinta'))


# ------------------------------ the mouth of the earth ------------------------------
def _boca():
    """The beast round the door, its left half as the carver leaves it (x ≥ 0; the other is its glass): a door of 2.0 × 3.4 between its jaws. 5.9
    wide, 5.5 high; its back (z 0) on the wall. What a hand could touch comes out less than a third of a metre; the snout is over every head."""
    from forma import Ellipsoid, RoundCone, RBox, Tubo, u, tira, corta, rot_x, rot_y, rot_z
    E = lambda c, r, k=.05, R=None: u(Ellipsoid(c, r, R), k); C = lambda a, b, ra, rb, k=.03, **q: u(RoundCone(a, b, ra, rb, **q), k); X = lambda c, h, r=.02, k=0., R=None: u(RBox(c, h, r, R), k); T_ = lambda p, r, k=.01, **q: u(Tubo(p, r, **q), k); Z = (0, 0, 1)
    pele = [E((.35, 4.30, .0), (1.95, .86, .20), .08), E((1.55, 4.10, .02), (1.05, .80, .20), .08), C((2.05, 3.7, .0), (2.02, .75, .0), .46, .42, .08, flat=(Z, .42)), E((2.12, 2.35, .02), (.50, 1.0, .20), .08)]
    vao = [tira(RBox((0, 1.4, .2), (1.42, 2.22, .6), .30), .03)]
    gengiva = [X((1.34, 1.80, .02), (.30, 1.80, .05), .03), X((0, 3.62, .02), (1.45, .20, .05), .03)]
    nariz = [C((0, 4.62, .10), (0, 4.34, .42), .46, .36, .10), C((0, 4.75, .14), (0, 5.10, .06), .26, .16, .10), E((.23, 4.30, .56), (.25, .20, .20), .06), E((-.23, 4.30, .56), (.25, .20, .20), .06)]
    furo = [tira(Ellipsoid((s * .25, 4.26, .76), (.105, .085, .10)), .02) for s in (-1, 1)]; anel = [T_([(s * .25 + np.cos(a) * .135, 4.27 + np.sin(a) * .115, .715 + np.sin(a) * .03) for a in np.linspace(0, 2 * np.pi, 13)], [.036] * 13, .01) for s in (-1, 1)]
    labio = [T_([(-.5, 3.86, .30), (0, 3.86, .32), (.75, 3.87, .30), (1.10, 3.85, .275), (1.40, 3.76, .245), (1.60, 3.55, .21), (1.68, 3.2, .185), (1.67, 2.6, .17), (1.62, 1.9, .155), (1.61, 1.3, .15), (1.70, .86, .15), (1.92, .66, .15), (2.20, .66, .13)], [.155, .155, .155, .155, .155, .150, .145, .135, .130, .130, .130, .125, .09], .02)]
    # (the upper roll: from the nostrils out over the lip, and round on itself at the cheek)
    R = mo.espiral(2.30, 3.42, .33, .06, 1.15, -1.35)[::5]; rolo = [T_([(-.3, 4.02, .44), (.35, 4.07, .46), (.95, 4.13, .36), (1.55, 4.08, .30), (2.05, 3.94, .27)] + [(x, y, .25 + .006 * i) for i, (x, y) in enumerate(R)], [.10, .125, .14, .15, .15] + list(np.linspace(.145, .055, len(R))), .015)]
    orb = [E((1.18, 4.63, .16), (.50, .40, .20), .05)]; olho = [E((1.18, 4.62, .26), (.315, .315, .165), .008)]; iris = [E((1.18, 4.60, .345), (.205, .205, .105), .006)]; pup = [E((1.18, 4.59, .405), (.110, .110, .065), .004)]
    palp = [T_([(.80, 4.66, .30), (.90, 4.83, .36), (1.08, 4.92, .40), (1.28, 4.92, .40), (1.46, 4.83, .36), (1.56, 4.66, .30)], [.06, .095, .11, .11, .095, .06], .02), T_([(.83, 4.50, .28), (.96, 4.32, .32), (1.18, 4.25, .33), (1.40, 4.32, .32), (1.53, 4.50, .28)], [.04, .055, .06, .055, .04], .01)]
    Q = mo.espiral(2.06, 5.02, .27, .05, -1.9, 1.35)[::5]; sobr = [T_([(.48, 4.62, .36), (.58, 4.90, .38), (.86, 5.09, .37), (1.22, 5.14, .35), (1.56, 5.06, .31), (1.80, 4.86, .27)] + [(x, y, .25 + .005 * i) for i, (x, y) in enumerate(Q)], [.07, .11, .13, .135, .13, .12] + list(np.linspace(.12, .045, len(Q))), .015)]
    joia = [u(f.CS.Torus((0, 5.06, .20), .165, .045, rot_x(np.pi / 2)), .01), E((0, 5.06, .20), (.115, .115, .085), .01)]
    dente = [C((x, 3.72, .25), (x, 3.72 - h, .27), .125, .095, .004, flat=(Z, .72)) for x, h in ((.0, .40), (.27, .36), (.54, .32))]; dente += [C((-.27, 3.72, .25), (-.27, 3.36, .27), .125, .095, .004, flat=(Z, .72))]
    dente += [T_([(.93, 3.74, .25), (.94, 3.35, .29), (.99, 2.92, .285), (1.11, 2.52, .23), (1.24, 2.30, .17)], [.165, .160, .128, .075, .012], .004)]
    dente += [C((1.56, y, .15), (1.20, y - .03, .15), .125, .022, .004, flat=(Z, .8)) for y in (2.55, 2.12, 1.70)]
    dente += [T_([(1.44, .52, .17), (1.36, .90, .21), (1.36, 1.22, .20), (1.44, 1.46, .15)], [.135, .115, .070, .012], .004)]
    queixo = [C((1.22, .20, .05), (2.05, .32, .04), .22, .34, .05, flat=(Z, .55))]
    dedo, garra = [], []
    for i, x in enumerate((1.72, 2.12, 2.50)): dedo += [T_([(x, .62, .10), (x + .01, .52, .24), (x + .02, .28, .30), (x + .02, .17, .28)], [.17, .165, .150, .12], .03)]; garra += [T_([(x + .02, .20, .33), (x + .02, .11, .395), (x + .02, .015, .40)], [.085, .062, .014], .004)]
    pulso = [E((2.12, .85, .06), (.50, .36, .20), .06)]; bracel = [T_([(1.66, 1.02, .16), (1.90, 1.08, .23), (2.14, 1.10, .25), (2.38, 1.08, .23), (2.60, 1.02, .14)], [.065] * 5, .01)]
    # (the ear's jewel, its two cloths)
    aro = [u(f.CS.Torus((2.17, 2.48, .23), .30, .062, rot_x(np.pi / 2)), .01), E((2.17, 2.48, .23), (.10, .10, .11), .006)]; turq = [E((2.17, 2.48, .20), (.26, .26, .07), .006)]; pend = [T_([(2.17 + s * .10, 2.10, .22), (2.17 + s * .13, 1.72, .22), (2.17 + s * .16, 1.38, .19)], [.075, .10, .115], .006, achata=(Z, .45)) for s in (-1, 1)]
    # (the plumes that stand behind the brow, two rows; the curls of smoke along the cheek)
    pena, pena2 = [], []
    for i in range(12):
        a = np.pi / 2 - (i + .0) * .118; o = np.array([.05, 3.55]); d = np.array([np.cos(a) * 1.18, np.sin(a)]); r0, r1 = 1.45, 2.00 + .02 * (i % 2)
        P = [np.append(o + d * r, z) for r, z in ((r0, .10), ((r0 + r1) / 2, .13), (r1 - .06, .11), (r1, .08))]; (pena if i % 2 == 0 else pena2).append(T_(P, [.10, .125, .115, .055], .004, achata=(Z, .40)))
    fumo = []
    for y, r, s in ((3.02, .20, 1), (1.72, .19, 1)): S = mo.espiral(2.66, y, r, .045, -2.4, 1.2)[::5]; fumo.append(T_([(2.36, y - .30, .08), (2.50, y - .27, .10)] + [(x, yy, .11) for x, yy in S], [.06, .08] + list(np.linspace(.085, .04, len(S))), .01, achata=(Z, .8)))
    corpo = [pele, vao, gengiva, nariz, furo, labio, rolo, anel, orb, olho, iris, pup, palp, sobr, joia, queixo, dedo, garra, pulso, bracel, dente, aro, turq, pend, pena, pena2, fumo]
    tudo = pena + pena2 + fumo + [q for g in corpo if g not in (pena, pena2, fumo) for q in g] + [corta(RBox((1.4, 2.7, .5), (1.85, 3.2, .51), .0))]
    return tudo, dict(pele=pele + queixo + orb + nariz + dedo + pulso, gengiva=gengiva, labio=labio, rolo=rolo, olho=olho, iris=iris, pup=pup, palp=palp, sobr=sobr, joia=joia[:1] + aro + bracel, turq=joia[1:] + turq, dente=dente + garra, pend=pend, pena=pena, pena2=pena2, fumo=fumo, anel=anel)


def fatia(m, x0=0.):
    """What of a light shape stands at x ≥ x0, its cut edge exactly on it: the glass's half meets it with no seam."""
    V, T = [tuple(v) for v in m.V], []; novo = {}
    def meio(a, b):
        k = (min(a, b), max(a, b))
        if k not in novo: A, B = m.V[k[0]], m.V[k[1]]; t = (x0 - A[0]) / (B[0] - A[0]); q = A + (B - A) * t; q[0] = x0; novo[k] = len(V); V.append(tuple(q))
        return novo[k]
    for t in m.tri():
        d = [m.V[i][0] > x0 + 1e-4 for i in t]; n = sum(d)
        if n == 3: T.append(list(t)); continue
        if n == 0: continue
        P = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]; da, db = d[i], d[(i + 1) % 3]
            if da: P.append(a)
            if da != db: P.append(meio(a, b))
        T += [[P[0], P[i], P[i + 1]] for i in range(1, len(P) - 1)]
    return f.enxuga(f.Malha(np.array(V), np.array(T)))


def faz_boca():
    import tinta as t, ver as w
    tudo, marcas = _boca(); h = .040 if ARGILA or RASC else .017
    fo = os.path.join(DIR, 'boca.assado')
    if TINTA_ and os.path.exists(fo): pc, mp, dens = pickle.load(open(fo, 'rb'))
    else:
        m = inteira(f.barro(tudo, h)); V = m.V; m.marca(**{k: f.perto(q, V, .006 if k in ('olho', 'iris', 'pup', 'dente') else .012) for k, q in marcas.items()}); print('clay', len(V), flush=True)
        if ARGILA: a = fatia(m); b = a.copia().move(f.ESPELHO); j = f.junta(a, b); w.argila(os.path.join(DIR, 'boca-argila.png'), j, vistas=((0, 3, 1), (38, 0, 1), (0, -28, 1), (75, 10, 1)), lado=620, colunas=2); return None
        lv = fatia(f.decima(liso_(tudo, .045 if RASC else .026), 6500, uv=False)); T = lv.tri(); lv = f.Malha(lv.V, T[np.any(lv.V[T][..., 2] > .004, 1)]); T = lv.tri(); y = lv.V[T][..., 1].mean(1); x = lv.V[T][..., 0].mean(1); alto = y > max(3.0, float(np.sort(y)[-min(len(y), 2980)])); print('light', len(T), 'up', int(alto.sum()), flush=True)
        pc = [f.Peca(k, m, f.abre(f.enxuga(f.Malha(lv.V, T[q])), 62), vezes=[np.eye(4), f.ESPELHO], gaiola=.05, id=1, modelo='boca') for k, q in (('testa', alto), ('lado', ~alto))]
        dens = f.empacota(pc, 512 if RASC else 1536, 4); mp = f.grava(pc, 512 if RASC else 1536, tuple(marcas), ao=16, ao_longe=1.6, ao_perto=.10)
        for p in pc: p.alta = None
        pickle.dump((pc, mp, dens), open(fo, 'wb'), protocol=5)
    T = t.Tela(mp, dens if np.isscalar(dens) else 200); P = T.P; x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    T.poe((lin(hexa('#5f150f')), .8, 0., 0.)); goela = ((x < 1.66) & (y < 3.80) & (y > .34)).astype(np.float32); pe = np.clip(1 - np.maximum.reduce([T[k] for k in marcas if k != 'pele'] + [goela]), 0, 1)
    # (its hide: plates like a caiman's, each its own shade, small on the snout, wide on the cheek)
    e_ = .155; q = y / e_; fl = np.floor(q); c_ = x / (e_ * 1.12) + fl % 2 * .5; dx, dy = c_ % 1 - .5, q % 1 - .5; d = (np.abs(dx) ** 2.6 + np.abs(dy) ** 2.6) ** (1 / 2.6); esc = t.passo(.50, .36, d); sh = (np.sin(fl * 12.9 + np.floor(c_) * 78.2) * 43758.5) % 1; bot = t.passo(.17, .10, d)
    terra(T, t, '#0f3f47', pe, .76, .1); T.poe((mist_(TURQ, '#1b6f7e', sh) * (.40 + .70 * esc[..., None]), .70, 0., esc * .016 + bot * .010), pe * .97); T.poe((lin(hexa('#d8c27a')) * .9, .7, 0., 0.), pe * bot * (sh > .55) * .8)
    terra(T, t, VERM, T['labio'], .66, .35, 1); terra(T, t, AZUL, T['rolo'], .70, .30, 2); terra(T, t, OCRE, T['sobr'], .70, .30, 3); terra(T, t, OCRE, T['joia'], .62, .25, 4); terra(T, t, '#36b3ad', T['turq'], .5, .1, 5); terra(T, t, '#8e2318', T['anel'], .7, .2, 6); terra(T, t, '#8e2318', T['palp'], .7, .2, 7); terra(T, t, REB, T['pend'], .78, .2, 8); terra(T, t, REB, T['fumo'], .74, .3, 9)
    for k, a, b, s in (('pena', VERDE, VERM, 10), ('pena2', '#2a8f63', OCRE, 11)):
        r = np.hypot(x / 1.18 - .04, y - 3.55); terra(T, t, a, T[k], .74, .25, s); terra(T, t, b, T[k] * t.passo(1.80, 1.815, r), .74, .2, s); an = np.arctan2(x / 1.18, y - 3.55) / .118; g = np.abs((an + .5) % 1 - .5); T.poe((T.cor * .55, .76, 0., -.004), T[k] * t.passo(.06, .02, np.abs(g - .0)) * .0 + T[k] * t.passo(.62, .95, np.sin((r - g * .35) * 150)) * .75); T.poe((lin(hexa('#eadfc0')), .7, 0., .003), T[k] * t.passo(.055, .03, g))
    lis = t.passo(-.1, .1, np.sin(y * 48)); T.poe((lin(hexa(VERM)), .78, 0., 0.), T['pend'] * lis * .95)
    # (stripes along the rolls: the clay of a line as the brush goes round it)
    for k, cor in (('labio', '#5e130d'), ('rolo', '#173a60'), ('sobr', '#b5641f')): T.poe((T.cor * .62, .75, 0., -.003), T[k] * t.passo(.93, .985, np.sin((x * 1.0 + y * .8) * 34)) * .8)
    osso = T['dente']; T.poe((lin(hexa('#f3ead2')) * (.90 + .18 * t.ruido(P, .06, 9, 3)[..., None]), .50, 0., 0.), osso); T.poe((lin(hexa('#b98a4a')), .6, 0., 0.), osso * np.maximum(t.passo(3.42, 3.66, y) * (x < 1.25), t.passo(1.42, 1.56, x) * (y > 1.5)) * .55)
    T.poe((lin(hexa('#f3ead2')) * .96, .42, 0., 0.), T['olho']); r = np.hypot(x - 1.18, y - 4.60); terra(T, t, OCRE, T['iris'], .5, .0); T.poe((lin(hexa(VERM)), .55, 0., 0.), np.maximum(T['olho'], T['iris']) * t.passo(.245, .235, r) * t.passo(.195, .205, r)); terra(T, t, '#0d0b0b', T['pup'], .28, .0)
    T.suja('#2a1712', .80, .10, longe=.40); T.gasta(.35, 1.25); a, n, o = T.fim()
    d = dict(mapa=[a, n, o], modelos={'boca-' + p.nome: f.lods([p], 850) for p in pc}, visto=1); L = f.junta(*[f.Malha(m[0][0], m[0][3], uv=m[0][2], N=m[0][1]) for m in d['modelos'].values()]); w.folha(os.path.join(DIR, 'boca.png'), (L.V, L.N, L.uv, L.tri()), a, n, o, vistas=((0, 3, 1), (38, 0, 1), (0, -28, 1), (0, 2, 2.4)), lado=620, colunas=2); return d


def mist_(a, b, k): A, B = lin(hexa(a)), lin(hexa(b)); return A + (B - A) * k[..., None]


FAZ = dict(boca=faz_boca)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True)
    for nome in args:
        t0 = time.time(); d = FAZ[nome]()
        if d is None: continue
        if not RASC: pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb'))
        print('%s: %.0f s' % (nome, time.time() - t0), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True)
        if 'mapa' in d and not d.get('visto'): ver(d['mapa'], os.path.join(DIR, nome + '.png'))
