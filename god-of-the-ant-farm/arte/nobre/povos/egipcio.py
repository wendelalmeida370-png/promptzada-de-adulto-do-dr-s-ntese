# egipcio: the Egyptian noble pieces — «a noite de estrelas sobre o papiro» (planos/vitrine.md §9): the open-papyrus column, the lion
# throne, its footstool, the canopy of the eleven cobras. Made as the Greek ones (povos/grego.py: read arte/nobre/LEIA.md); what is
# drawn on them comes from the canon's hand (egipcio_canon.py).
#   VENV/bin/python arte/nobre/povos/egipcio.py fuste [capitel trono dossel] [ver] [tam=512]   sculpts, bakes and paints those sets (kept in the
#                                                       draft folder, NOBRE_RASCUNHO), with «ver» a sheet of each model; tam: a quick draft
#   VENV/bin/python arte/nobre/povos/egipcio.py pacote  writes js/nobre-egipcio.js from what the draft folder has («mais»: only its list of the other files)
import faulthandler, json, math, os, pickle, re, sys, time; faulthandler.register(10)
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import forma as f, tinta as t, relevo as rl, egipcio_canon as c, motivos as mo
from scipy import ndimage as nd
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z, v3, u, tira, corta
from motivos import curva, fita
from cores import EGIPCIO as K

RASC = os.environ.get('NOBRE_RASCUNHO', '/tmp/nobre-egipcio'); os.makedirs(RASC, exist_ok=True)
OURO, AZUL, TURQ, VERM, OCRE, VERDE, PRETO, GESSO, CALC = (K[k] for k in ('ouro', 'azul', 'turquesa', 'vermelho', 'ocre', 'verde', 'preto', 'gesso', 'calcario'))
FEITO = {}
def feito(fn): FEITO[fn.__name__] = fn; return fn
SO_TINTA = 'tinta' in sys.argv; TAM = next((int(a[4:]) for a in sys.argv if a.startswith('tam=')), 0)


def assado(set, fn):
    """What fn sculpts and bakes, kept in the draft folder for the painter."""
    fo = os.path.join(RASC, set + '.assado')
    if SO_TINTA and os.path.exists(fo): return pickle.load(open(fo, 'rb'))
    r = fn(); 
    for q in r[0]: q.alta = None
    pickle.dump(r, open(fo, 'wb'), protocol=5); return r


def guarda(set, tex, modelos): pickle.dump(dict(tex=tex, modelos=modelos), open(os.path.join(RASC, set + '.pkl'), 'wb'))
def abre(set): return pickle.load(open(os.path.join(RASC, set + '.pkl'), 'rb'))
E3 = lambda p, r, k=0.0, R=None: u(f.Ellipsoid(v3(*p), r, R), k)
T3 = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
C3 = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)


# ------------------------------ paint that is old ------------------------------
def envelhece(F, dentro, seed, pedra=CALC, k=1.0, lascas=.5):
    """The paint of a sheet given its years: uneven in every colour, thin on the edges, fallen here and there to the stone."""
    h, w = F.z.shape; px = F.px; n1 = rl.ruido(h, w, .16 * px, seed, 4, wx=False, wy=False); n2 = rl.ruido(h, w, .028 * px, seed + 1, 3, wx=False, wy=False); g = np.random.default_rng(seed + 2).standard_normal((h, w)).astype(np.float32); risco = nd.gaussian_filter(g, (.012 * px, .0009 * px)); risco /= risco.std()
    F.c *= np.clip(1 + k * (.22 * n1 + .16 * n2 + .035 * risco), .45, 1.5)[..., None]; q = F.quinas(.003); lim = 1.12 - .5 * q * lascas; s = np.clip((n1 * .62 + n2 * .75 - lim * (1.28 - .30 * lascas)) / .05, 0, 1) * k
    st = rl.lin(rl.hexa(pedra)) * (.86 + .22 * n2)[..., None]; F.c += (st - F.c) * (s * .88)[..., None]; F.z -= s * .0006 * dentro; F.r = np.clip(F.r + .08 * n2 + .10 * s, .45, .95); return F


# ------------------------------ the column: the shaft, painted and graven, 6.5 m tall ------------------------------
HF = 6.5; LF = 1.57  # (the shaft's height; the breadth of half its round, drawn once and mirrored)
RF = lambda y: np.interp(y, [0, .05, .16, .34, .58, .85, 1.2, 2.2, 4.0, 5.9, 6.5], [.440, .452, .474, .496, .514, .522, .523, .512, .482, .446, .436])


def faixa(E, y, cores, h, alto=.003):
    for i, k in enumerate(cores): E.forma([(-.1, y + (i + .5) * h), (LF + .1, y + (i + .5) * h)], k, alto + .0002 * (i % 2), .003, .012, w=h * 1.02)
    for i in range(len(cores) + 1): E.risca([(-.1, y + i * h), (LF + .1, y + i * h)], .004, .0022, PRETO, .5)
    return y + len(cores) * h


def desenho_fuste(ppm):
    """Half the shaft unrolled: the sheath leaves, the king before the falcon, the marsh under the winged beetle, the names and the cobras, the ties."""
    E = c.Estela(LF, HF, ppm, cor='#e2d3b2'); D = -.013
    # the sheath: great pointed leaves, one within the other
    E.forma([(-.1, -.1), (LF + .1, -.1), (LF + .1, .05), (-.1, .05)], '#8a6a3c', .002, .002, .01); p = LF / 4
    for i in range(5): x = i * p; E.forma(np.concatenate([curva([(x - .11, .04), (x - .085, .42), (x - .035, .72), (x, .86)], 12), curva([(x, .86), (x + .035, .72), (x + .085, .42), (x + .11, .04)], 12)]), OCRE, .003, .003, .02); E.forma(np.concatenate([curva([(x - .07, .04), (x - .05, .40), (x, .70)], 12), curva([(x, .70), (x + .05, .40), (x + .07, .04)], 12)]), VERM, .0045, .002, .012)
    for i in range(4):
        x = (i + .5) * p
        for j, (k, a) in enumerate(((1.0, AZUL), (.80, GESSO), (.70, TURQ), (.50, GESSO), (.41, VERM), (.22, OCRE))): w, h = .186 * k, 1.12 * (.30 + .70 * k); E.forma(np.concatenate([curva([(x - w, .04), (x - w * .93, h * .40), (x - w * .42, h * .78), (x, h)], 14), curva([(x, h), (x + w * .42, h * .78), (x + w * .93, h * .40), (x + w, .04)], 14)]), a, .006 + .0011 * j, .004, .012)
    y = faixa(E, 1.155, (AZUL, GESSO, VERM, GESSO, TURQ), .030); ch = y + .045
    # the king offers to the falcon
    h = 1.16; s = h / 18; E.forma([(-.1, ch - .022), (LF + .1, ch - .022)], AZUL, D + .006, .002, .008, w=.036)
    c.Gente(E, .395, ch, h, alto=D, maos=(('vaso',), ('vaso',))); c.mesa(E, .395 + 7.9 * s, ch, s * .98, D)
    c.Gente(E, LF - .285, ch, h, vira=True, veste='deus', cabeca='falcao', alto=D, bracos=[[(2.5, 15.1), (3.6, 12.6), (4.0, 10.6)], [(-2.5, 15.1), (-2.9, 12.4), (-2.5, 9.7)]], maos=(('cetro', 14.2), ('laco',)))
    # what is «said» between them: three columns of signs that mean nothing
    for i, x in enumerate((.70, .80, .90)):
        E.risca([(x - .05, ch + 1.10), (x - .05, ch + 1.50)], .004, .002, AZUL)
        for j in range(5 if i != 1 else 4): c.sinal(E, x, ch + 1.455 - j * .083, .062, (i * 4 + j * 5 + 1) % 9, (AZUL, VERM, VERDE)[(i + j) % 3], D + .003)
    E.risca([(.95, ch + 1.10), (.95, ch + 1.50)], .004, .002, AZUL)
    y = 2.925; E.forma([(-.1, y), (LF + .1, y), (LF + .1, y + .105), (-.1, y + .105)], AZUL, -.004, .002, .008)
    for i in range(12): c.estrela(E, (i + .5) * LF / 12, y + .052, .042, OCRE, .0005)
    y = faixa(E, 3.045, (VERM, GESSO, AZUL), .026)
    # a garland of lotus and buds, hanging heads up
    n = 8
    for i in range(n + 1): x = i * LF / n; c.lotus(E, x, y + .012, .115, .001); 
    for i in range(n): x = (i + .5) * LF / n; c.botao(E, x, y + .012, .100, .001, (AZUL, VERM, VERDE)); [E.risca(curva([(x + sg * LF / n / 2, y + .015), (x + sg * LF / n / 4, y + .004), (x, y + .015)], 6), .006, .0015, VERDE) for sg in (-1, 1)]
    y = faixa(E, 3.25, (AZUL, OCRE, VERM), .026)
    # the marsh, and over it the beetle that rolls the sun, its wings open
    for i in range(6): E.forma([(k * LF / 40 - .02, y + .02 + i * .017 + (.006 if k % 2 else -.006)) for k in range(43)], AZUL if i % 2 else TURQ, D + .003 + .0003 * (i % 2), .002, .006, w=.012)
    for i, x in enumerate(np.linspace(.0, LF, 13)):
        hh = .33 + .17 * abs(math.cos(i * 1.7)) * (1 if i % 2 else .55); E.forma(fita(curva([(x + .02 * math.sin(i * 3), y + .11), (x + .015, y + .3), (x + .02 * math.sin(i * 5), y + .13 + hh)], 8), [.016, .012]), VERDE, D + .003 + .0002 * (i % 3), .003, .006)
        if i % 3 == 1: c.botao(E, x + .02 * math.sin(i * 5), y + .12 + hh, .13, D + .0045, (VERDE, OCRE, VERDE), g=.12 * math.sin(i))
        else: c.papiro(E, x + .02 * math.sin(i * 5), y + .12 + hh, .15, D + .0045)
    yb = 4.13; xm = LF / 2
    for v in (0, 1): c.asa(E, xm + (.055 if v else -.055) * -1 * (1 if v else 1) * (1 if not v else 1), yb + .19, .655, .30, D + .001, vira=not v, sobe=.16)
    c.sol(E, xm, yb + .455, .098, D + .010); c.escaravelho(E, xm, yb - .03, .44, D + .010); E.forma(skia_c(xm, yb - .075, .046), VERM, D + .008, .004, .03)
    y = faixa(E, 4.735, (AZUL, GESSO, VERM, GESSO, TURQ), .026) + .035
    # the names in their ropes, a cobra on each side
    E.forma([(-.1, y - .012), (LF + .1, y - .012)], AZUL, D + .006, .002, .006, w=.02)
    for i, x in enumerate((LF * .25, LF * .75)): c.oval_real(E, x, y + .05, .20, .62, D + .005, seed=i * 2 + 1); c.sol(E, x, y + .735, .048, D + .006); [E.forma(np.concatenate([curva([(x + sg * .008, y + .69), (x + sg * .075, y + .76), (x + sg * .06, y + .86)], 6), curva([(x + sg * .03, y + .84), (x + sg * .008, y + .72)], 4)]), (AZUL, TURQ)[sg > 0], D + .004, .003, .008) for sg in (-1, 1)]
    for x, v in ((.015 + LF * .085, False), (LF * .415, True), (LF * .585, False), (LF * .915 - .015, True)): c.cobra(E, x, y, .56, D + .004, vira=v, cauda=False)
    # the ties under the capital, the ends of the bound stems
    y = 5.86
    for i in range(14):
        x = (i + .5) * LF / 14
        for sg in (-1, 1, 0): E.forma(np.concatenate([curva([(x + sg * .034 - .015, y + .20), (x + sg * .036 - .020, y + .07), (x + sg * .036, y + .01 + abs(sg) * .035)], 8), curva([(x + sg * .036, y + .01 + abs(sg) * .035), (x + sg * .036 + .020, y + .07), (x + sg * .034 + .015, y + .20)], 8)]), (VERDE, OCRE, AZUL)[(i + sg) % 3], .004 + .002 * (sg == 0), .005, .012)
    y0 = y + .165; hb = (HF - y0) / 5
    for i, k in enumerate((AZUL, VERM, GESSO, TURQ, OCRE)):
        ym = y0 + (i + .5) * hb; E.forma([(-.1, ym), (LF + .1, ym)], k, .009, .010, hb * .42, w=hb * .86)
        for q in range(60 if i % 2 == 0 else 0): E.risca([(q * LF / 59, ym - hb * .42), (q * LF / 59, ym + hb * .42)], .0045, .0016, OCRE, .8)
    # the drums' joints, filled and painted over: still a thread
    for yj in (1.33, 2.92, 4.72, 5.83): E.risca(curva([(-.1, yj + .002), (LF * .4, yj - .002), (LF + .1, yj + .001)], 12), .003, .002, PRETO, .35)
    return E
def skia_c(x, y, r): import skia; return skia.Path().addCircle(float(x), float(y), float(r))


def fuste_leve(seg, ys):
    """The shaft's light: two mirrored halves, each in two strips of the picture (the lower half of the shaft on the left)."""
    out = []; mg = .0  # (the strips touch: each strip's own edge goes on in the next by the mirror)
    for m in (0, 1):
        for q in (0, 1):
            y = [v for v in ys if HF / 2 * q - 1e-6 <= v <= HF / 2 * (q + 1) + 1e-6]; a = np.linspace(0, math.pi, seg // 2 + 1); A, Y = np.meshgrid(a, y, indexing='ij'); R = RF(Y); an = -A if m else A  # (the scene's middle — the king's hands — faces +X and −X)
            P = np.stack([R * np.sin(an), Y, R * np.cos(an)], -1); e = 1 / 2048 * 2; U = (A / math.pi) * (.5 - 2 * e) + e + .5 * q; V = (Y - HF / 2 * q) / (HF / 2) * (1 - 2 * e) + e; out.append(f.grade(P, uv=np.stack([U, V], -1), vira=bool(m)))
    return f.fecha_normais(f.junta(out), 80)


@feito
def fuste(tam=2048):
    lado = tam; ppm = lado / (HF / 2) * 2; E = desenho_fuste(ppm); z, co, ru, me, de = E.campos(.003, .045, .006); H2 = z.shape[0] // 2; W = lado; out = []
    print('  risco: %d formas' % len(E.ids))
    for q in (0, 1):  # (the lower half, then the upper)
        s = slice(z.shape[0] - H2, None) if q == 0 else slice(0, H2); zz = lambda a: nd.zoom(a, (W * 2 / H2, W / a.shape[1]) + ((1,) if a.ndim == 3 else ()), order=1, grid_mode=True, mode='nearest') if a.shape[:2] != (H2, W) or H2 != W * 2 else a
        F = rl.Folha(LF, HF / 2, 1, ss=1, em_x=False, H=2 * W, W=W); F.z = zz(z[s]).astype(np.float32); F.c = zz(co[s]).astype(np.float32); F.r = zz(ru[s]).astype(np.float32); F.m *= 0; d = zz(de[s]); envelhece(F, d, 11 + q); F.mao(.0007, .05); F.z += rl.ruido(2 * W, W, .006 * F.px, 31 + q, 2, wx=False, wy=False) * .00025
        F.gasta('#5d4a36', .75, .05); a, n, o = F.assa(); out.append([x[:, :].reshape(W, 2, W // 2, 2, 3).mean((1, 3)) for x in (a, n, o)])
    a, n, o = (np.concatenate([out[0][k], out[1][k]], 1) for k in range(3)); n /= np.linalg.norm(n, axis=-1, keepdims=True); o[..., 2] = 0
    lv = fuste_leve(44, [0, .05, .16, .34, .58, .85, 1.2, 2.2, HF / 2, 4.0, 5.0, 5.95, HF]); lo = fuste_leve(16, [0, .16, .58, 1.2, HF / 2, HF]); q = lambda m: (m.V, m.N, m.uv, m.tri()); guarda('fuste', {'fuste': dict(t=(a, n, o))}, {'coluna-fuste': [q(lv), q(lo)]})


# ------------------------------ the column: its foot and its flower ------------------------------
def pinta(T, m, gasto=.28, rug=.70, sob=CALC, s=0):
    """The drawn colours (the masks r, g, b, pt of a baked sheet) laid as old mineral paint."""
    P = T.P; n = t.ruido(P, .10, s, 4); b = t.ruido(P, .012, s + 1, 2); col = np.stack([T[k] for k in 'rgb'], -1) * (1 + (n[..., None] - .5) * .55) * (1 + (b[..., None] - .5) * .22); w = np.clip(T.aresta * .9 + t.passo(.66, .72, t.ruido(P, .05, s + 2, 4)) * .9, 0, 1) * t.passo(.45, .55, t.ruido(P, .16, s + 3, 3)); k = t.passo(.42, .6, w) * gasto * 2
    return t.mist(col, t.lin(sob) * (.8 + .4 * n[..., None]), np.clip(k, 0, .9)), rug + .1 * (n - .5) + .06 * k, 0.0, (1 - k) * np.float32(.0002)


def le(cp, x, y, w, h, rep=True):
    """A drawn sheet's fields read at (x, y): height and the masks a bake takes."""
    z, co, ru, me, de = cp; g = lambda I: le_img(I, x, y, w, h, rep); return g(z), dict(r=g(co[..., 0]), g=g(co[..., 1]), b=g(co[..., 2]), pt=g(de), ou=g(me))
MASC = ('r', 'g', 'b', 'pt', 'ou')


def _capitel(tam):
    p = []; q = math.pi / 2; k = 1.0 if tam >= 1024 else .6
    # --- the foot: a drum of dark granite, its rim rounded, a ring of signs cut in its face
    P, C = f.perfil(('p', .632, 0), ('p', .632, .008), ('r', .646, .030, .3, 3), ('p', .640, .235), ('r', .575, .315, .34, 5), ('p', .470, .333), ('p', .458, .350), ('p', .40, .350), h=.0022)
    Lb = q * .646; B = c.Estela(Lb, .35, 1500, cor='#6b5a52'); n = 8
    for i in range(n): c.sinal(B, (i + .5) * Lb / n, .125, .082, (i * 4 + 2) % 9, OCRE, -.004)
    for y in (.062, .188): B.risca([(-.1, y), (Lb + .1, y)], .006, .003, OCRE)
    cb = B.campos(0, .02, .002, .004)
    def rb(U, V, an, y): z, M = le(cb, (an + q / 2) / q * Lb, np.clip(y, 0, .35), Lb, .35); w = (y < .232) & (y > .02) & (np.hypot(U * 0 + 1, 0) > 0); return np.where(w, z, 0), {a: np.where(w, v, 0) if a == 'pt' else v for a, v in M.items()}
    p.append(Peca('base', f.torno(P, int(560 * k), rb, (-q / 2, q / 2)), f.torno_leve(C, 10, (-q / 2, q / 2)), f.giros(4), id=1, gaiola=.02, modelo='base', peso=.8))
    # --- the flower: a bell that opens slowly and then all at once; its lip, its flat top, the block that takes the beam
    ys = np.array([0, .10, .28, .50, .70, .86, .97, 1.045, 1.085]); rs = np.array([.436, .452, .474, .512, .572, .655, .752, .850, .912]); s_ = np.linspace(0, 1, 9); cu = f.suave(np.stack([rs, ys], 1), 420); lip = f.suave([(.912, 1.085), (.930, 1.108), (.924, 1.132), (.900, 1.142)], 40); topo = np.stack([np.linspace(.900, .30, 60), np.full(60, 1.142)], 1); P = np.concatenate([cu, lip[1:], topo[1:]]); Lc = np.linalg.norm(np.diff(np.concatenate([cu, lip]), axis=0), axis=1).sum(); W = q * .93
    D = c.Estela(W, Lc, 1300, cor='#e3d2a4'); xs = lambda a: a * W  # (drawn in the round's own measure: what stands at the neck is drawn twice as wide as it is)
    m = 32
    for i in range(m + 1):  # (the rays of the umbel, three colours, each with its tuft)
        x = i * W / m; k3 = ('#3d6b47', '#dcc48a', AZUL, '#dcc48a')[i % 4]; D.forma(fita([(x, .02), (x, Lc * .60), (x, Lc * (.86 if i % 2 else .80))], [W / m * .74, W / m * .72, W / m * .50]), k3, .0052 + .0002 * (i % 2), .006, .012); yt = Lc * (.86 if i % 2 else .80); tuft = .066
        D.forma(np.concatenate([curva([(x - .010, yt - .012), (x - .019, yt + tuft * .5), (x - .024, yt + tuft)], 6), curva([(x + .024, yt + tuft), (x + .019, yt + tuft * .5), (x + .010, yt - .012)], 6)]), (VERM, TURQ)[i % 2], .0066, .004, .008)
    yb = Lc * .925; D.forma([(-.1, yb - .010), (W + .1, yb - .010)], OCRE, .010, .004, .008, w=.014); D.forma([(-.1, yb), (W + .1, yb), (W + .1, Lc + .1), (-.1, Lc + .1)], AZUL, .008, .002, .01)
    for i in range(m): x = (i + .5) * W / m; D.forma([(x - .014, yb + .010), (x + .014, yb + .010), (x + .014, Lc * .99), (x - .014, Lc * .99)], (VERM, GESSO, TURQ, GESSO)[i % 4], .0105, .003, .006)
    for i in range(3):  # (small sheaths between the great)
        x = i * W / 2
        for j, (kk, a) in enumerate(((1.0, OCRE), (.74, GESSO), (.56, VERM), (.28, OCRE))): w, h = .150 * kk, Lc * .43 * (.25 + .75 * kk); D.forma(np.concatenate([curva([(x - w, -.01), (x - w * .92, h * .42), (x - w * .40, h * .80), (x, h)], 12), curva([(x, h), (x + w * .40, h * .80), (x + w * .92, h * .42), (x + w, -.01)], 12)]), a, .012 + .002 * j, .004, .012)
    for i in range(2):  # (the great ones)
        x = (i + .5) * W / 2
        for j, (kk, a) in enumerate(((1.0, OCRE), (.93, '#3d6b47'), (.70, GESSO), (.60, AZUL), (.40, GESSO), (.31, VERM), (.14, OCRE))): w, h = .315 * kk, Lc * .62 * (.25 + .75 * kk); D.forma(np.concatenate([curva([(x - w, -.01), (x - w * .94, h * .40), (x - w * .46, h * .78), (x, h)], 14), curva([(x, h), (x + w * .46, h * .78), (x + w * .94, h * .40), (x + w, -.01)], 14)]), a, .017 + .0022 * j, .005, .014)
        for sg in (-1, 1): D.risca(curva([(x + sg * .006, .02), (x + sg * .005, Lc * .3), (x, Lc * .52)], 8), .004, .0016, PRETO, .4)
    cd = D.campos(0, .02); lt = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])[-1]
    def rc(U, V, an, y): z, M = le(cd, (an + q / 2) / q * W, np.clip(V, 0, Lc), W, Lc); w = V < Lc - .001; return np.where(w, z * np.clip((Lc - V) / .012, 0, 1), 0), {a: np.where(w, v, 0) if a in ('pt', 'ou') else v for a, v in M.items()}
    C = np.array([(np.interp(v, cu[:, 1], cu[:, 0]), v) for v in (0, .14, .34, .52, .68, .80, .90, .97, 1.03, 1.085)] + [(.931, 1.110), (.900, 1.142)])
    lv = f.junta(f.torno_leve(C, 18, (-q / 2, q / 2)), f.torno_leve(np.array([(.900, 1.142), (.42, 1.142)]), 18, (-q / 2, q / 2)).t()); lv.uv[-38:, 1] += 2.2
    p.append(Peca('flor', f.torno(P, int(1240 * k), rc, (-q / 2, q / 2)), lv, f.giros(4), id=2, gaiola=.034, modelo='capitel'))
    p.append(Peca('abaco', f.caixa_alta(.98, .21, .98, .006, .012), f.caixa(.98, .21, .98, .006, faces='xXzZ'), [mat(t=(0, 1.245, 0))], id=3, gaiola=.012, modelo='capitel', peso=.45))
    dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m' % dens); m_ = f.grava(p, tam, MASC, ao_longe=.4, ao_perto=.03); return p, m_, dens


@feito
def capitel(tam=1024):
    p, m, dens = assado('capitel', lambda: _capitel(tam)); T = t.Tela(m, dens); T.poe(t.pedra(T, '#d9c8a4', '#a48f6a', .14, .74)); g = t.pedra(T, '#5f4f49', '#2e2624', .035, .34, .0002); T.poe((g[0], .30 + .25 * T.fundo, 0.0, g[3]), T.id(1)); T.poe(pinta(T, m), T['pt'] * T.id(2) + t.passo(.3, .6, T['pt']) * T.id(1)); T.suja('#3a2c1e', .75, .10); T.gasta(.25, 1.15); a, n, o = T.fim(ao=1.0); o[..., 2] = 0
    guarda('capitel', {'capitel': dict(t=(a, n, o))}, {'coluna-base': f.lods(p[:1]), 'coluna-capitel': f.lods(p[1:])})


# ------------------------------ the pack ------------------------------
SETS = {'trono': 1}  # (the hero)
Q = dict(); Q0 = dict(a=50, n=54, o=72)
def leva(a, n, o, k):
    """The pictures ready for the pack (povos/grego.py): the grain under a point's size smoothed away, the shadow and the polish at half the detail."""
    s = lambda I, k: nd.gaussian_filter(np.asarray(I, np.float32), (k, k, 0)) if k else I
    def meia(I): h, w, c_ = I.shape; I = np.asarray(I, np.float32).reshape(h // 2, 2, w // 2, 2, c_).mean((1, 3)); return np.clip(nd.zoom(I, (2, 2, 1), order=1, grid_mode=True, mode='nearest'), 0, 1)
    return a, s(n, k), meia(o)
def irmaos(js): return sorted(k for k in os.listdir(js) if re.match(r'nobre-egipcio-[\w-]+\.js$', k))
def mais():
    """The list of the other files of this people's pack written again in the one that is there."""
    from pacote import JS
    f_ = os.path.join(JS, 'nobre-egipcio.js'); s = open(f_, encoding='utf-8').read(); novo = '"mais":' + json.dumps(irmaos(JS), separators=(',', ':')); s, n = re.subn(r'"mais":\[[^\]]*\]', lambda _: novo, s); assert n == 1, 'nobre-egipcio.js sem a lista'; open(f_, 'w', encoding='utf-8').write(s); print(novo)
def pacote():
    from pacote import Pacote, JS, _u8, _uri
    from PIL import Image
    P = Pacote('egipcio'); P.mais = irmaos(JS)
    for s in FEITO:
        if not os.path.exists(os.path.join(RASC, s + '.pkl')): print('sem', s); continue
        d = abre(s)
        for n, x in d['tex'].items(): a, r, o = leva(*x['t'], .45 if n in SETS or n == 'fuste' else .3); q = Q.get(n, Q0); tx = P.tex(n, a, r, o, heroi=n in SETS, q=q); tx['o'] = _uri(Image.fromarray(_u8(o)), 'webp', q['o']); print(n, {k: round(len(v) * .75 / 1e3) for k, v in tx.items() if isinstance(v, str)}, 'kB')
        for n, x in d['modelos'].items(): x = x if isinstance(x, dict) else dict(lods=x); P.modelo(n, x.get('set', s), x['lods'], x.get('anc'))
    P.grava()


VER = {'coluna-capitel': dict(vistas=((20, 6, 1.0), (45, -35, 1.0)), perto=[((0, .6, .45), 1.6, 10, -25), ((0, .9, .7), 1.0, 30, -10)]), 'coluna-base': dict(vistas=((20, 12, 1.0),), perto=[((0, .15, .6), .9, 15, 25)]),
       'coluna-fuste': dict(vistas=((90, 0, 1.0), (40, 0, 1.0)), perto=[((0, 2.0, 0), 3.4, 90, 0), ((0, 2.4, 0), 1.7, 105, 4), ((0, 4.6, 0), 5.0, 90, -30), ((0, 1.0, 0), 2.6, 0, 10)])}
def ver(s, **kw):
    import ver as w; d = abre(s); a, n, o = next(iter(d['tex'].values()))['t']
    for k, x in d['modelos'].items(): x = x if isinstance(x, dict) else dict(lods=x); fo = os.path.join(RASC, 'ver-%s.png' % k); print(k, [len(q[3]) for q in x['lods']], '%.0f s' % w.folha(fo, x['lods'][0], a, n, o, legenda='%s %s tri' % (k, [len(q[3]) for q in x['lods']]), **{**VER.get(k, {}), **kw}))


if __name__ == '__main__':
    a = sys.argv[1:]
    for s in FEITO:
        if s in a: t0 = time.time(); FEITO[s](*([TAM] if TAM else [])); print('%s: %.0f s' % (s, time.time() - t0))
        if s in a and 'ver' in a: ver(s)
    if 'pacote' in a: pacote()
    if 'mais' in a: mais()
