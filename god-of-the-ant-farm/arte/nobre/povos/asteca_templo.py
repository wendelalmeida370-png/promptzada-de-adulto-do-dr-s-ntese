# asteca_templo: what only the Aztec temple has — «a montanha da água» (planos/vitrine.md §9): the mouth of the earth, a beast of the people's
# own whose jaws are the shrine's door; the crest of the roof, pierced, the rain's face between its clouds; the serpents coiled among shells of
# the terraces' framed bands, the plumed back of the balustrades; the priestess who brings the smoke of copal to the door.
#   VENV/bin/python arte/nobre/povos/asteca_templo.py [boca crista faixas dama …] [--argila | --rasc | --tinta] [--pesa | --grava]
# --argila: only the clay, to look at; --rasc: a quarter of the points; --tinta: painted again from the last bake; --grava writes
# js/nobre-asteca-5.js with what the draft folder ($NOBRE_RASCUNHO/templo) has. The hand that draws the reliefs is the front's (asteca_fora.py: Cod).
import os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import asteca_fora as af
from asteca_fora import f, mo, nd, np, Folha, Pacote, ruido, lin, hexa, ver, mapas, pano_, recorte, longe, leves, via, cur, bez, Cod, fundo_, moldura_, acaba, grecas, corpo_cobra, cabeca_cobra, terra, t_, inteira, liso_, VERM, REB, TURQ, OCRE, VERDE, AZUL, PRETO, ROSA, BRANCO, PELE, FUNDO, LINHA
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


# ------------------------------ the sheet of the shrine (1024 × 1024): the bearer of smoke, the crest's two stones ------------------------------
W = H = 1024
LUG = dict(jamba=(0, 0, 424, 1024), greca=(424, 0, 600, 480), sol=(424, 480, 600, 480))
def uvde(n): x, y, w, h = LUG[n]; return ((x + .8) / W, 1 - (y + h - .8) / H, (x + w - .8) / W, 1 - (y + .8) / H)
R_ = lambda x0, y0, x1, y1: np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
ESPELHA = lambda M: (M[0] * [-1, 1, 1], M[1] * [-1, 1, 1], M[2], M[3][:, ::-1])


def faz_jamba():
    """She who brings the smoke of copal to the door, walking to the right: the long skirt of jewelled lozenges, the white mantle with its fringe of
    plumes, the cape of long green ones, the fan of them over her brow; her ladle of clay with its ember, the scrolls that rise from it."""
    F = fundo_(1.30, 3.14, *LUG['jamba'][2:], 31, '#cf9440'); K = moldura_(F, VERM); af.faixa_agua(K, .075, 1.225, .075, .27, .0); af.ceu_(K, .075, 1.225, 2.88, .185, 4); K = K.em(-.02, -.02, 0, 1.0)
    # the cape: plumes from her shoulders down to her heels
    for i in range(9): x = .47 - i * .030; y = 1.84 - i * .012; K.pena([(x + .03, y), (x - .06 - .010 * i, 1.35), (x - .05 - .006 * i, .62 + .055 * i)], .100, VERDE if i % 2 else '#2a8f63', .004 + .0012 * i, .012, VERM if i % 2 else '#123f33', .90)
    # her feet
    for t, n in (((.55, .335), .010), ((.86, .335), .020)):
        t = np.array(t); K.poe([(np.array([t + [0, .20], t + [0, -.01]]), [.115, .095])], PELE, n, .018, .04); K.poe(cur([t + [-.065, .02], t + [-.075, -.055], t + [.03, -.062], t + [.20, -.062], t + [.235, -.035], t + [.16, .0], t + [.055, .05]], 6, True), PELE, n + .002, .018, .03); K.poe(R_(t[0] - .085, t[1] - .068, t[0] + .245, t[1] - .044), REB, n + .012, .010, .008, .005); K.poe(cur([t + [-.085, -.05], t + [-.085, .05], t + [-.03, .07], t + [-.01, -.045]], 5, True), TURQ, n + .016, .008, .015, .004); K.poe([(np.array([t + [.02, -.04], t + [.075, .03]]), .024)], VERM, n + .018, .006, .01, .003)
    # the skirt: red, its lozenges, the hem of frets and its fringe
    for i, x in enumerate(np.linspace(.365, .985, 11)): K.poe([(np.array([(x, .56), (x + .004, .455)]), .030)], OCRE if i % 2 else REB, .020, .010, .012, .004)
    sa = K.poe(cur([(.44, 1.30), (.90, 1.30), (.955, .95), (1.02, .55), (.34, .55), (.40, .95)], 8, True) * [1, 1], VERM, .024, .030, .10); L = []
    for j in range(5):
        for i in range(8): c = np.array([.36 + (i + .5 * (j % 2)) * .105, .80 + j * .105]); L.append(c + np.array([(.040, 0), (0, .048), (-.040, 0), (0, -.048)]))
    K.poe(L, REB, .056, .004, .008, .003, dentro=sa); K.poe([(q - q.mean(0)) * .5 + q.mean(0) for q in L], TURQ, .060, .004, .006, .003, dentro=sa); X = R_(.30, .55, 1.06, .72); K.poe(X, REB, .056, .006, .008, .005, dentro=sa); m = K.mask(R_(.30, .575, 1.06, .695)) * (sa > .5)
    for i in range(6): x = .345 + i * .115; K.poe(np.array([(0, 0), (1, 0), (1, .2), (.72, .2), (.72, .42), (.46, .42), (.46, .64), (.9, .64), (.9, 1), (.2, 1), (.2, .4), (0, .4)]) * [.100, .110] + [x, .580], TURQ, .062, .006, .006, .003, dentro=m)
    # the mantle: white, its point before and behind, the border of beads, the fringe of short plumes
    for i, x in enumerate(np.linspace(.40, .95, 10)): y = 1.50 - .30 * (1 - abs(x - .68) / .32); K.pena([(x, y + .05), (x + .004, y - .07), (x + .012 * (i - 4.5) / 4.5, y - .19)], .070, (VERDE, TURQ)[i % 2], .060 + .0006 * i, .010, VERM, .80)
    ma = K.poe(cur([(.50, 1.90), (.66, 1.95), (.82, 1.90), (.98, 1.70), (1.02, 1.52), (.68, 1.17), (.33, 1.52), (.38, 1.74)], 7, True), BRANCO, .070, .034, .12); bo = [(.345, 1.55), (.52, 1.345), (.68, 1.205), (.84, 1.345), (1.005, 1.55)]; K.poe([(cur(bo, 10), .070)], VERM, .098, .008, .015, .004, dentro=ma); [K.disco(*p, .020, [(1, BRANCO)], .108, .006) for p in cur(bo, 5)[1:-1]]
    for x, y in ((.56, 1.60), (.80, 1.60), (.68, 1.47)): K.flor(x, y, .062, VERM, .100, .4, OCRE)
    for r, w, cor in ((.30, .058, TURQ), (.24, .050, VERM), (.185, .045, OCRE)): a = np.linspace(np.pi * 1.08, np.pi * 1.92, 22); K.poe([(np.stack([.68 + np.cos(a) * r * .80, 1.97 + np.sin(a) * r * .78], 1), w)], cor, .106, .010, .015, .004)
    # the arm behind with the pouch of copal; the one before with the ladle, its ember, its smoke
    K.poe([(cur([(.42, 1.60), (.36, 1.42), (.40, 1.27)], 8), [.11, .10, .075])], PELE, .066, .020, .04); K.poe(cur([(.31, 1.24), (.305, 1.09), (.34, 1.04), (.46, 1.04), (.50, 1.09), (.49, 1.24)], 6, True), TURQ, .070, .022, .04); K.poe(R_(.30, 1.20, .495, 1.25), VERM, .086, .008, .012); K.flor(.40, 1.13, .05, BRANCO, .088); K.poe([(np.array([(x, 1.045), (x, .975)]), .024) for x in np.linspace(.335, .465, 5)], OCRE, .070, .008, .012, .004)
    K.poe([(cur([(.80, 1.36), (.98, 1.46), (1.10, 1.545)], 8), [.042, .036, .036])], '#8a4a2a', .104, .018, .02); K.poe([(cur([(.90, 1.72), (1.02, 1.52), (.93, 1.41)], 8), [.125, .11, .085])], PELE, .098, .022, .05); K.poe([(cur([(.90, 1.74), (.975, 1.62)], 2), [.155, .15])], BRANCO, .106, .020, .05); K.poe([(np.array([(.915, 1.585), (1.045, 1.645)]), .035)], VERM, .122, .008, .012, .004); K.poe(cur([(.87, 1.44), (.885, 1.36), (.95, 1.365), (.97, 1.42), (.94, 1.46)], 6, True), PELE, .116, .014, .03); K.poe([(np.array([(.955, 1.485), (1.015, 1.455)]), .030)], OCRE, .118, .010, .012, .004)
    K.poe(cur([(1.03, 1.62), (1.055, 1.52), (1.135, 1.49), (1.20, 1.53), (1.215, 1.62)], 6, True), '#a4552d', .108, .024, .04); K.poe([(np.array([(1.025, 1.625), (1.215, 1.625)]), .034)], TURQ, .124, .008, .012, .004); K.poe([(np.array([(1.06, 1.655), (1.18, 1.655)]), .036)], '#e2571f', .118, .010, .015, .003)
    K.voluta(1.11, 1.90, .100, BRANCO, .030); K.voluta(1.09, 2.25, .090, '#1f6f86', .024, .1, True); K.voluta(1.12, 2.56, .080, BRANCO, .018)
    # her head: the long hair with its red cord, the band, the jewel at her ear, the fan of plumes
    for i, a in enumerate(np.linspace(.70, 3.70, 14)): o = np.array([.60, 2.24]); d = np.array([np.cos(a), np.sin(a)]); L = min(.70, (.50 if d[0] < 0 else .56) / max(abs(d[0]), .01), .58 / max(d[1], .01)); K.pena([o + d * .1, o + d * L * .6, o + d * L + [0, -.03 * abs(d[0])]], .125, VERDE if i % 2 else '#2a8f63', .030 + .001 * (i % 3), .014, (VERM, '#123f33')[i % 2], .86)
    for i, a in enumerate(np.linspace(.80, 3.50, 12)): o = np.array([.60, 2.22]); d = np.array([np.cos(a), np.sin(a)]); K.pena([o + d * .1, o + d * .24, o + d * .37], .095, VERM if i % 2 else REB, .050, .012, OCRE, .76)
    K.poe(cur([(.44, 2.20), (.42, 1.98), (.44, 1.78), (.52, 1.74), (.60, 1.80), (.66, 2.02), (.74, 2.20), (.62, 2.28)], 8, True), PRETO, .100, .030, .06, .004); K.risca([bez((.47 + i * .03, 2.16), (.455 + i * .03, 2.0), (.465 + i * .03, 1.88), (.49 + i * .025, 1.79), 10) for i in range(5)], .008, '#5a4a40', .003); K.poe([(np.array([(.425, 1.90), (.60, 1.88)]), .040)], VERM, .124, .010, .015, .004)
    H_ = K.em(-.345, .115, 0, 1.06); H_.poe(np.array([(.84, 2.08), (1.00, 2.08), (1.018, 2.02), (1.066, 1.962), (1.058, 1.938), (1.030, 1.932), (1.050, 1.910), (1.036, 1.892), (1.046, 1.874), (1.020, 1.854), (1.010, 1.826), (.965, 1.796), (.93, 1.76), (.85, 1.76)]), PELE, .112, .026, .05, .005)
    H_.poe(cur([(.948, 2.004), (.972, 2.020), (1.000, 2.004), (.974, 1.990)], 6, True), '#f4ecd8', .134, .004, .008, .003); H_.poe([(np.array([(.980, 2.0045), (.981, 2.0045)]), .020)], PRETO, .137, .002, .006, 0); H_.risca([bez((.935, 2.030), (.965, 2.050), (.99, 2.045), (1.012, 2.030), 8)], .008, LINHA, .001); H_.risca([np.array([(1.036, 1.910), (1.000, 1.906)])], .007, '#7a1a14', .002); H_.poe([(np.array([(.915, 1.940), (.985, 1.930)]), .020)], OCRE, .135, .003, .01, .002)
    K.poe([(cur([(.46, 2.27), (.60, 2.335), (.745, 2.285)], 8), .085, (0, 0))], REB, .140, .014, .025); [K.disco(x, y, .032, [(1, VERM), (.45, REB)], .152, .008) for x, y in ((.50, 2.292), (.585, 2.322), (.67, 2.316))]; K.disco(.745, 2.285, .050, [(1, OCRE), (.66, TURQ), (.32, REB)], .152, .012); K.disco(.585, 2.115, .060, [(1, OCRE), (.70, TURQ), (.34, REB)], .134, .014); K.poe([(np.array([(.585, 2.05), (.580, 1.95)]), [.026, .036])], VERM, .130, .008, .012, .003)
    acaba(F, 1.05); mp = mapas(F, .010); A = pano_(F, .010, .024, uvde('jamba'), None, 2400); B = longe(A, 420); return dict(mapa=mp, modelos={'jamba': [A, B], 'jamba-2': [ESPELHA(A), ESPELHA(B)]})


FRETE = np.array([(0, 0), (1, 0), (1, .19), (.74, .19), (.74, .37), (.53, .37), (.53, .55), (.32, .55), (.32, .80), (.84, .80), (.84, .56), (.66, .56), (.66, .38), (1.0, .38), (1.0, 1.0), (.13, 1.0), (.13, .37), (0, .37)])


def faz_crista():
    """The crest: three stones of 3.0 × 2.4 sawn through — the great stepped fret, twice, over its beam; in the middle the disc of the day in its
    plumes, held in a frame of steps —, cut on both faces."""
    def pedra(n, seed):
        F = fundo_(3.0, 2.4, 600, 480, seed, REB); F.z[:] = 0; K = Cod(F); K.acc = np.zeros(F.z.shape, np.float32); return F, K
    def fim(F, K, n, tri, borda=.03):
        d = nd.distance_transform_edt(K.acc > .5) / F.px; acaba(F, 1.1, .5, .2); A = recorte(F, K.acc, uvde(n), tri=tri, frente=.14, dupla=True, voxel=.030, borda=borda); return mapas(F, .012), A
    F, K = pedra('greca', 41); K.poe([R_(0, 0, 3, .15), R_(0, 2.25, 3, 2.4)], TURQ, 0, .030, .03, .010); [K.disco(.1875 + i * .375, y, .048, [(1, REB), (.45, VERM)], .030, .014) for i in range(8) for y in (.075, 2.325)]
    for i in range(2):
        q = FRETE * [1.40, 2.14] + [.05 + i * 1.5, .13]; m = K.poe(q, REB, .006, .036, .05, .012); d = nd.distance_transform_edt(m > .5) / F.px; F.pinta(((d > .045) & (d < .085)).astype(np.float32), VERM, .95, .75); F.z -= ((d > .045) & (d < .085)) * .008; F.pinta((d > .125).astype(np.float32), TURQ, .95, .75)
    g, A = fim(F, K, 'greca', 1500)
    F, K = pedra('sol', 42); K.poe([R_(0, 0, 3, .15), R_(0, 2.25, 3, 2.4)], TURQ, 0, .030, .03, .010); [K.disco(.1875 + i * .375, y, .048, [(1, REB), (.45, VERM)], .030, .014) for i in range(8) for y in (.075, 2.325)]
    esc = np.array([(0, 0), (1, 0), (1, .24), (.72, .24), (.72, .50), (.44, .50), (.44, .76), (.20, .76), (.20, 1.0), (0, 1.0)])
    for sx in (0, 1):
        for sy in (0, 1): q = esc * [.80, .86]; q = np.stack([3 - q[:, 0] - .02 if sx else q[:, 0] + .02, 2.27 - q[:, 1] if sy else q[:, 1] + .13], 1); m = K.poe(q, VERM, .004, .030, .05, .012); d = nd.distance_transform_edt(m > .5) / F.px; F.pinta(((d > .05) & (d < .08)).astype(np.float32), OCRE, .95, .75)
    for i in range(20): t = i * np.pi / 10; d = np.array([np.cos(t), np.sin(t)]); L = min(1.42, 1.09 / max(abs(d[1]), .01)); K.pena([d * .5 + [1.5, 1.2], d * L * .8 + [1.5, 1.2], d * L + [1.5, 1.2]], .25 if L < 1.2 else .30, (VERDE, '#2a8f63')[i % 2], .010, .024, (VERM, OCRE)[i % 2], .80)
    a = np.linspace(0, 6.2832, 72, endpoint=False); C = np.stack([np.cos(a), np.sin(a)], 1)
    for r, c, n in ((.74, REB, .034), (.69, VERM, .042), (.53, REB, .056), (.49, TURQ, .062), (.29, OCRE, .076), (.23, VERM, .084)): K.poe(C * r + [1.5, 1.2], c, n, .022, .04, .012)
    for i in range(12): t = i * np.pi / 6 + .26; K.disco(1.5 + np.cos(t) * .61, 1.2 + np.sin(t) * .61, .050, [(1, REB), (.5, OCRE)], .056, .014)
    for i in range(4): t = i * np.pi / 2; d = np.array([np.cos(t), np.sin(t)]); e = np.array([-d[1], d[0]]); K.poe(np.array([d * .47 + [1.5, 1.2], d * .31 + e * .10 + [1.5, 1.2], d * .31 - e * .10 + [1.5, 1.2]]), REB, .070, .012, .02, .006)
    K.disco(1.5, 1.2, .11, [(1, REB), (.6, OCRE)], .094, .024); s_, B = fim(F, K, 'sol', 2400)
    t = lambda M, x: (M[0] + [x, 0, 0], *M[1:]); V = lambda M: ESPELHA(M); P = f.junta(*[f.Malha(q[0], q[3], uv=q[2], N=q[1]) for q in (t(A, -3.0), B, t(V(A), 3.0))]); P = (P.V, P.N, P.uv, P.tri())
    return dict(mapas={'greca': g, 'sol': s_}, modelos={'crista-pedra': [P, longe(P, 900)]})


def concha(K, x, y, R, n, vira=1):
    """A sea shell cut through: the spurs of its rim, the turn within."""
    a = np.linspace(-.35 * np.pi, 1.15 * np.pi, 8); P = []
    for i, t in enumerate(a):
        P.append((np.cos(t) * R, np.sin(t) * R))
        if i < 7: q = (t + a[i + 1]) / 2; P.append((np.cos(q) * R * .76, np.sin(q) * R * .76))
    P += [(-R * .70, -R * .62), (-R * .10, -R * 1.02), (R * .22, -R * 1.02)]; o = np.array([vira, 1]); K.poe(np.array(P) * o + [x, y], REB, n, .024, R * .35, .008); K.poe([(mo.espiral(0, 0, R * .62, R * .10, -.5 * np.pi, 1.45) * o + [x, y], [R * .24, R * .20, R * .14, R * .08])], '#b4553c', n + .016, .004, .02, .006); m = K.mask(np.array(P) * o + [x, y]); d = nd.distance_transform_edt(m > .5) / K.F.px; K.F.pinta(((d > R * .06) & (d < R * .16)).astype(np.float32), TURQ, .9, .75)


TAB = (5.0, .60)
def faz_faixas():
    """The terraces' band, five metres that repeat: a serpent that runs and coils, its head over its own ring; a shell; a disc; the other serpent, another
    shell, another disc. On dark red, between two fillets."""
    L, h = TAB; W_, H_ = (1024, 128) if RASC else (2048, 256); F = Folha(L, h, W_ / L, 2, em_x=True, W=W_, H=H_, seed=61, cor='#7c2219', asp=.76); K = Cod(F); K.n1 = ruido(F.ny, F.nx, .09 * F.px, 71, 4); [K.poe(R_(-.1, a, L + .1, b), OCRE, .010, .010, .010, .005) for a, b in ((-.01, .034), (h - .034, h + .01))]
    def cobra(x0, cor):
        S = mo.espiral(0, 0, .215, .055, -.5 * np.pi, 1.45)[::-1] + [x0 + .30, .315]; P = np.concatenate([S[::7], np.array([(x0 + .50, .135), (x0 + .70, .20), (x0 + .86, .31), (x0 + 1.04, .325)])]); corpo_cobra(K, cur(P, 6), .108, .008, 1, cor); cabeca_cobra(K.em(x0 + 1.12, .315, .04, .46), .050)
    def disco(x): [K.pena([np.array([x, .30]) + np.array([np.cos(t), np.sin(t)]) * r for r in (.13, .19, .255)], .085, (VERDE, '#2a8f63')[i % 2], .008, .012, OCRE, .74) for i, t in enumerate(np.arange(14) * np.pi / 7)]; K.disco(x, .30, .185, [(1, REB), (.84, VERM), (.62, REB), (.52, TURQ), (.26, OCRE)], .018, .012)
    for x0, cor in ((.06, VERDE), (2.56, TURQ)): cobra(x0, cor); concha(K, x0 + 1.83, .315, .205, .008); disco(x0 + 2.20)
    acaba(F, 1.35, .55, .22); return dict(mapa=mapas(F, .004))


FAZ = dict(boca=faz_boca, jamba=faz_jamba, crista=faz_crista, faixas=faz_faixas)


def meia(a, n, o, lado):
    """The bake at the size the file carries: the normals averaged as arrows."""
    from PIL import Image; q = lambda x: np.stack([np.asarray(Image.fromarray(np.asarray(x[..., i], np.float32)).resize((lado, lado), Image.LANCZOS)) for i in range(3)], -1); return np.clip(q(a), 0, 1), f.nrm(q(af.gf.vetores(n))).astype(np.float32), np.clip(q(o), 0, 1)


def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ if os.path.exists(os.path.join(DIR, k + '.pkl'))}
    if 'boca' in d:
        P.tex('boca', *leves(*meia(*d['boca']['mapa'], 1024), .8, 1.5), leve=True, q=dict(a=40, n=20, o=32))
        for n, l in d['boca']['modelos'].items(): P.modelo(n, 'boca', l)
    A = np.zeros((H, W, 3), np.float32) + .4; N = np.zeros((H, W, 3), np.float32) + [0, 0, 1]; O = np.zeros((H, W, 3), np.float32) + [1, .7, 0]
    for k, q in [('jamba', d['jamba']['mapa'])] * ('jamba' in d) + list(d.get('crista', {}).get('mapas', {}).items()): x, y, w, h = LUG[k]; g = np.s_[y:y + h, x:x + w]; A[g], N[g], O[g] = q
    P.tex('santuario', *leves(A, N, O, .8, 1.6), leve=True, q=dict(a=36, n=15, o=30))
    for k in ('jamba', 'crista'):
        for n, l in d.get(k, {}).get('modelos', {}).items(): P.modelo(n, 'santuario', l)
    if 'faixas' in d: P.tex('tablero', *leves(*d['faixas']['mapa'], .8, 1.6), leve=True, q=dict(a=36, n=17, o=30)); P.trim('tablero', 'tablero', (.002, .998), TAB[1], TAB[0])


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True)
    for nome in args:
        t0 = time.time(); d = FAZ[nome]()
        if d is None: continue
        pickle.dump(d, open(os.path.join(DIR, nome + ('-rasc' if RASC else '') + '.pkl'), 'wb'))
        print('%s: %.0f s' % (nome, time.time() - t0), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True)
        for k, m in ({nome: d['mapa']} if 'mapa' in d and not d.get('visto') else d.get('mapas', {})).items(): ver(m, os.path.join(DIR, k + '.png'))
    if '--grava' in sys.argv or '--pesa' in sys.argv: P = Pacote('asteca'); monta(P); P.grava(sufixo='-5', pasta=None if '--grava' in sys.argv else DIR)
