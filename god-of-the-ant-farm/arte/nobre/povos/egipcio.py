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
    F.c *= np.clip(1 + k * (.22 * n1 + .16 * n2 + .018 * risco), .45, 1.5)[..., None]; q = F.quinas(.003); lim = 1.12 - .5 * q * lascas; s = np.clip((n1 * .62 + n2 * .75 - lim * (1.28 - .30 * lascas)) / .05, 0, 1) * k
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
def pinta(T, m, gasto=.28, rug=.70, sob='#e0d0a6', s=0):
    """The drawn colours (the masks r, g, b, pt of a baked sheet) laid as old mineral paint."""
    P = T.P; n = t.ruido(P, .10, s, 4); b = t.ruido(P, .012, s + 1, 2); col = np.stack([T[k] for k in 'rgb'], -1) * (1 + (n[..., None] - .5) * .55) * (1 + (b[..., None] - .5) * .22); w = np.clip(T.aresta * .9 + t.passo(.66, .72, t.ruido(P, .05, s + 2, 4)) * .9, 0, 1) * t.passo(.45, .55, t.ruido(P, .16, s + 3, 3)); k = t.passo(.42, .6, w) * gasto * 2
    return t.mist(col, t.lin(sob) * (.8 + .4 * n[..., None]), np.clip(k, 0, .9)), rug + .1 * (n - .5) + .06 * k, 0.0, (1 - k) * np.float32(.0002)


def le(cp, x, y, w, h, rep=True):
    """A drawn sheet's fields read at (x, y): height and the masks a bake takes."""
    z, co, ru, me, de = cp[:5]; g = lambda I: le_img(I, x, y, w, h, rep); return g(z), dict(r=g(co[..., 0]), g=g(co[..., 1]), b=g(co[..., 2]), pt=g(de), ou=g(me))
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
        for j, (kk, a) in enumerate(((1.0, OCRE), (.93, '#3d6b47'), (.70, GESSO), (.60, AZUL), (.40, GESSO), (.31, VERM), (.14, OCRE))): w, h = .315 * kk, Lc * .62 * (.25 + .75 * kk); D.forma(np.concatenate([curva([(x - w, -.01), (x - w * .94, h * .40), (x - w * .46, h * .78), (x, h)], 14), curva([(x, h), (x + w * .46, h * .78), (x + w * .94, h * .40), (x + w, -.01)], 14)]), a, .0165 + .0015 * j, .005, .014)
        for sg in (-1, 1): D.risca(curva([(x + sg * .006, .02), (x + sg * .005, Lc * .3), (x, Lc * .52)], 8), .004, .0016, PRETO, .4)
    cd = D.campos(0, .02); lt = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])[-1]
    def rc(U, V, an, y): z, M = le(cd, (an + q / 2) / q * W, np.clip(V, 0, Lc), W, Lc); w = V < Lc - .001; return np.where(w, z * np.clip((Lc - V) / .012, 0, 1), 0), {a: np.where(w, v, 0) if a in ('pt', 'ou') else v for a, v in M.items()}
    C = np.array([(np.interp(v, cu[:, 1], cu[:, 0]), v) for v in (0, .14, .34, .52, .68, .80, .90, .97, 1.03, 1.085)] + [(.931, 1.110), (.900, 1.142)])
    lv = f.junta(f.torno_leve(C, 18, (-q / 2, q / 2)), f.torno_leve(np.array([(.900, 1.142), (.42, 1.142)]), 18, (-q / 2, q / 2)).t()); lv.uv[-38:, 1] += 2.2
    p.append(Peca('flor', f.torno(P, int(1240 * k), rc, (-q / 2, q / 2)), lv, f.giros(4), id=2, gaiola=.040, modelo='capitel'))
    p.append(Peca('abaco', f.caixa_alta(.98, .21, .98, .006, .012), f.caixa(.98, .21, .98, .006, faces='xXzZ'), [mat(t=(0, 1.245, 0))], id=3, gaiola=.012, modelo='capitel', peso=.45))
    dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m' % dens); m_ = f.grava(p, tam, MASC, ao_longe=.4, ao_perto=.03); return p, m_, dens


@feito
def capitel(tam=1024):
    p, m, dens = assado('capitel', lambda: _capitel(tam)); T = t.Tela(m, dens); T.poe(t.pedra(T, '#d9c8a4', '#a48f6a', .14, .74)); g = t.pedra(T, '#5f4f49', '#2e2624', .035, .34, .0002); T.poe((g[0], .30 + .25 * T.fundo, 0.0, g[3]), T.id(1)); T.poe(pinta(T, m), T['pt'] * T.id(2) + t.passo(.3, .6, T['pt']) * T.id(1)); T.suja('#3a2c1e', .75, .10); T.gasta(.25, 1.15); a, n, o = T.fim(ao=1.0); o[..., 2] = 0
    guarda('capitel', {'capitel': dict(t=(a, n, o))}, {'coluna-base': f.lods(p[:1]), 'coluna-capitel': f.lods(p[1:])})


# ------------------------------ the throne ------------------------------
def vazado(E, esp, quinas, miolo, passo_=.0014, folga=.0012, une=.004):
    """A drawn sheet cut out along what is drawn on it (its small gaps closed), both faces the same: (high, light)."""
    z, co, ru, me, de = E.campos(.001, .03); q = nd.gaussian_filter(de, une * E.ppm) > .42; D = f.distancia(q, E.w) + folga; return f.recorte(np.maximum(z, 0), nd.gaussian_filter(D, .0012 * E.ppm), E.w, E.h, esp, quinas=quinas, miolo=miolo, passo_=passo_, mascaras=dict(r=co[..., 0], g=co[..., 1], b=co[..., 2], pt=de * (me < .5), ou=me))


def blocos(E, x0, x1, y0, y1, n, deitado=True, a=.002):
    """The border of every Egyptian thing: long stones and short ones in their gold cells."""
    L = (x1 - x0) if deitado else (y1 - y0)
    for i in range(n):
        for (p0, p1), k in (((.06, .66), (AZUL, TURQ, VERM)[i % 3]), ((.74, .80), GESSO), ((.86, .92), AZUL if i % 3 == 2 else VERM)):
            b0, b1 = (i + p0) / n * L, (i + p1) / n * L; q = [(x0 + b0, y0), (x0 + b1, y0), (x0 + b1, y1), (x0 + b0, y1)] if deitado else [(x0, y0 + b0), (x1, y0 + b0), (x1, y0 + b1), (x0, y0 + b1)]; E.forma(q, k, -a, .0012, .004, .4)


def leoa_pata(tras):
    """A lion's leg, .43 tall on its ribbed drum, its paw to +Z: the fore one straight, the hind one with its hock."""
    P = []; dz = 0
    if not tras: P += [T3([(0, .44, -.012), (0, .34, -.006), (0, .24, .002), (0, .155, .004), (0, .105, .012)], [.060, .054, .046, .036, .036], .02), E3((0, .30, -.024), (.046, .085, .040), .03), T3([(.030, .36, .018), (.030, .26, .030), (.016, .15, .032)], [.012, .012, .006], .014), T3([(-.030, .36, .018), (-.030, .26, .030), (-.016, .15, .032)], [.012, .012, .006], .014)]
    else: P += [E3((0, .400, .000), (.058, .085, .082), 0, rot_x(-.2)), T3([(0, .36, .012), (0, .29, -.006), (0, .225, -.046)], [.062, .048, .032], .03), T3([(0, .232, -.050), (0, .165, -.030), (0, .105, .000)], [.031, .027, .034], .016), E3((0, .236, -.064), (.022, .026, .020), .012), T3([(.034, .33, .040), (.028, .26, .004), (.014, .19, -.020)], [.012, .011, .005], .014), T3([(-.034, .33, .040), (-.028, .26, .004), (-.014, .19, -.020)], [.012, .011, .005], .014)]
    P += [E3((0, .082, .022), (.054, .036, .060), .02)]
    for k in (-1.5, -.5, .5, 1.5):
        x = k * .0265; z = .058 + (.014 if abs(k) < 1 else 0); P += [E3((x, .083, z), (.0165, .026, .034), .006), E3((x, .069, z + .024), (.0145, .017, .020), .004), C3((x, .073, z + .038), (x, .058, z + .050), .0062, .0026, .001)]
    P += [tira(f.Tubo([(k * .0265, .118, .040), (k * .0265, .098, .086), (k * .0265, .056, .100)], .0032), .006) for k in (-1, 0, 1)]
    m = f.barro(P, .0021, it=2); l = f.leve_de(m, 760, .0028); l = f.Malha(l.V, l.tri()); l.F = l.F[l.V[l.F][:, :, 1].min(1) < .438]; l = f.enxuga(l); l = f.abre(l, 60); m.F = m.F[m.V[m.F[:, 0], 1] < .436]; m = f.enxuga(m); garra = f.perto([C3((k * .0265, .073, .096 + (.014 if abs(k) < 1 else 0)), (k * .0265, .058, .108 + (.014 if abs(k) < 1 else 0)), .0064, .0028) for k in (-1.5, -.5, .5, 1.5)], m.V, .0012)
    cor(m, '#e8dcc0', garra)
    # (long hair cut on the leg's back and sides: three deep commas)
    d = np.zeros(len(m.V)); ang = np.arctan2(m.V[:, 0], m.V[:, 2])
    for y0 in (.40, .345, .29): d += .0022 * np.exp(-(((m.V[:, 1] - y0) - .05 * np.abs(np.sin(ang))) / .0045) ** 2) * (np.abs(ang) > .5) * (not tras or y0 > .30)
    m = m.desloca(-d); Pf, Cf = f.perfil(('p', .062, 0), ('p', .062, .004), ('r', .066, .046, .12, 2), ('p', .058, .050), ('p', .004, .050), h=.0012); dr = f.torno(Pf, 260, lambda U, V, an, y: (np.where((y > .006) & (y < .044), .0022 * np.cos((y - .006) / .0076 * TAU), 0), dict(pt=0))).s(1.06, 1, 1.12).t(0, 0, .030)
    for k in 'rgb': dr.marca(**{k: 0})
    dl = f.torno_leve(Cf, 12).s(1.06, 1, 1.12).t(0, 0, .030); return f.junta(m, dr), f.fecha_normais(f.junta(l, f.Malha(dl.V, dl.tri(), uv=dl.uv + [.6, 0])), 62)


def cor(m, k, mask):
    """A colour on a clay where the mask says (r, g, b, pt)."""
    c_ = t.lin(k); w = np.asarray(mask, float); 
    for q, v in zip('rgb', c_): m.A[q] = (m.A.get(q, np.zeros(len(m.V))) * (w < .5) + v * (w >= .5)).astype(np.float32)
    m.A['pt'] = np.maximum(m.A.get('pt', np.zeros(len(m.V))), w).astype(np.float32); return m


def leao(h=.0019):
    """The lion's mask that guards a corner of the seat: the long muzzle, the eyes wide apart under their brow, the ruff in flames laid flat, as the old
    sculptors cut it; about .20 tall, its middle at the origin, looking to +Z."""
    H = [E3((0, .012, -.010), (.074, .072, .070)), C3((0, .020, .030), (0, -.012, .098), .050, .036, .03), E3((0, -.020, .104), (.040, .028, .030), .014), C3((0, -.046, .030), (0, -.050, .096), .036, .024, .014)]
    for s in (1, -1):
        H += [E3((s * .046, -.016, .052), (.030, .036, .038), .018), E3((s * .019, -.024, .118), (.022, .020, .020), .006), C3((s * .013, .034, .062), (s * .013, .006, .118), .017, .013, .010), T3([(s * .016, .042, .072), (s * .040, .050, .064), (s * .064, .036, .040)], [.007, .0095, .006], .010), tira(f.Ellipsoid(v3(s * .042, .026, .076), (.019, .011, .015)), .007)]
        H += [E3((s * .040, .026, .060), (.0165, .0115, .0135), .002), tira(f.Tubo([(s * .022, .020, .086), (s * .016, .000, .104), (s * .022, -.014, .112)], [.0028, .0034, .002]), .005)]
        H += [tira(f.Tubo([(s * .006, -.004, .131), (s * .013, -.002, .129), (s * .017, .003, .122)], [.0025, .0042, .002]), .002), tira(f.Tubo([(0, -.036, .136), (s * .016, -.043, .128), (s * .034, -.040, .106), (s * .046, -.030, .080)], [.0028, .0036, .0036, .002]), .003)]
        H += [tira(f.Tubo([(s * .020, -.018 - k * .0062, .1385), (s * .032, -.016 - k * .0066, .122), (s * .042, -.014 - k * .006, .100)], [.001, .0017, .001]), .002) for k in range(3)]
    H += [E3((0, .004, .124), (.017, .0105, .011), .004), tira(f.Tubo([(0, -.006, .137), (0, -.034, .139)], .0022), .003)]
    cab = f.barro(H, h, it=2, pad=.02); V = cab.V; olho = [f.Ellipsoid(v3(s * .040, .026, .060), (.0168, .0118, .0139)) for s in (1, -1)]
    ol = f.perto(olho, V, .0012) * (V[:, 2] > .058); cor(cab, GESSO, ol); pu = np.minimum(np.hypot(V[:, 0] - .041, V[:, 1] - .0265), np.hypot(V[:, 0] + .041, V[:, 1] - .0265)) < .0062; cor(cab, PRETO, ol * pu); nz = f.perto([f.Ellipsoid(v3(0, .006, .127), (.0165, .0085, .010))], V, .001) * (V[:, 2] > .124); cor(cab, PRETO, nz)
    # the painted lids, drawn out to the side as a man's
    for s in (1, -1): cor(cab, AZUL, (np.abs(V[:, 1] - (.0275 - .10 * np.abs(np.abs(V[:, 0]) - .062))) < .0030) & (V[:, 0] * s > .055) & (V[:, 0] * s < .073) & (V[:, 2] > .028))
    # (the ruff: one thick collar laid back from the cheeks and hanging in a bib, its flames cut in it row under row)
    j_ = f.barro([E3((0, .006, -.034), (.116, .118, .050)), C3((0, -.060, -.016), (0, -.128, -.034), .070, .046, .03), E3((0, .02, -.066), (.098, .10, .040), .03)], h, it=2, pad=.02); V = j_.V; a = np.arctan2(V[:, 0], V[:, 1] - .006); r_ = np.hypot(V[:, 0] / 1.02, V[:, 1] - .006); s_ = (r_ * (1 - .22 * np.clip(-np.cos(a), 0, 1) ** 2) + np.clip(.012 - V[:, 2], 0, 1) * .75 - .060) / .031; n = 20; d = np.full(len(V), -.0035)
    for q in range(6)[::-1]:
        v = (s_ - q) / 1.75; w_ = ((a / TAU * n + .5 * (q % 2) + .10 * np.sin(v * 3) * np.sign(a)) + .5) % 1 - .5; lar = .53 * np.clip(1 - np.clip(v, 0, 1) ** 2.6, 0, 1) ** .8 + 1e-4; k = (v > -.1) & (v < 1) & (np.abs(w_) < lar); x = np.abs(w_) / lar; d = np.where(k, .0050 * np.sqrt(np.clip(1 - x ** 2, 0, 1)) + .0030 * (1 - v) - .0016 * np.exp(-(w_ / .035) ** 2) - .0010 * np.exp(-((np.abs(w_) - .19) / .03) ** 2), d)
    j_ = j_.desloca(d * f.passo(-.078, -.055, V[:, 2])); j_.marca(r=0, g=0, b=0, pt=0); out = [cab, j_]
    Or = [E3((s * .066, .070, -.004), (.024, .026, .012), 0, rot_z(-.6 * s) @ rot_y(.3 * s)) for s in (1, -1)] + [tira(f.Ellipsoid(v3(s * .066, .069, .008), (.016, .018, .012), rot_z(-.6 * s) @ rot_y(.3 * s)), .004) for s in (1, -1)]; o = f.barro(Or, h, it=2); o.marca(r=0, g=0, b=0, pt=0); out.append(o)
    return f.junta(*out)


def naja(h=.0021, disco=True):
    """The cobra reared, .56 tall to the top of its sun: its hood spread to +Z, its head bent forward. The hood's plates are stones in gold."""
    P = [T3([(0, -.01, -.030), (0, .06, -.020), (0, .16, -.004), (0, .28, -.004), (0, .365, .004), (0, .408, .022)], [.030, .036, .040, .038, .030, .026], .0), u(f.Ellipsoid(v3(0, .225, -.004), (.090, .150, .022)), .020), u(f.Ellipsoid(v3(0, .110, -.008), (.056, .110, .026)), .025), E3((0, .418, .038), (.031, .023, .042), .014), E3((0, .412, .072), (.021, .014, .024), .010)]
    for s in (1, -1): P += [T3([(s * .016, .432, .040), (s * .021, .428, .060), (s * .012, .420, .084)], [.005, .006, .004], .008), E3((s * .0225, .4215, .060), (.0070, .0070, .0090), .001)]
    P += [tira(f.Tubo([(s * .020, .407, .070), (s * .012, .405, .094), (0, .405, .097)], .0016), .002) for s in (1, -1)] + [tira(f.Tubo([(s * .026, .407, .040), (s * .020, .407, .072)], .0016), .002) for s in (1, -1)]
    m = f.barro(P, h, it=2); V = m.V; D = c.Estela(.20, .40, 2400, cor=OURO); xs = .10
    for i in range(19): yy = .012 + i * .0192; w = .021 + .010 * math.sin(min(1, yy / .36) * math.pi); D.forma([(xs - w, yy), (xs + w, yy), (xs + w * 1.02, yy + .0138), (xs - w * 1.02, yy + .0138)], (AZUL, VERM, TURQ, VERM)[i % 4], .0016, .0012, .003, .4)
    for s in (-1, 1):
        D.forma(curva([(xs + s * .040, .205), (xs + s * .068, .235), (xs + s * .066, .275), (xs + s * .046, .295), (xs + s * .037, .25)], 8, True), AZUL, .0018, .0015, .004, .4)
        for j in range(5): D.forma(curva([(xs + s * .037, .062 + j * .030), (xs + s * (.052 + .005 * j), .068 + j * .030), (xs + s * (.054 + .005 * j), .083 + j * .030), (xs + s * .038, .082 + j * .030)], 6, True), (TURQ, VERM)[j % 2], .0016, .0012, .003, .4)
    z, M = le(D.campos(0, .02), V[:, 0] + xs, V[:, 1], .20, .40, False); fr = f.passo(.25, .5, m.normais()[:, 2]) * (V[:, 1] < .372) * (V[:, 2] > -.02); m = m.desloca(z * fr)
    for k in 'rgb': m.A[k] = M[k]
    m.A['pt'] = (M['pt'] * (fr > .5)).astype(np.float32); ol = f.perto([f.Ellipsoid(v3(s * .0225, .4215, .060), (.0072, .0072, .0092)) for s in (1, -1)], V, .0008) * (np.abs(V[:, 0]) > .0222); cor(m, PRETO, ol)
    if not disco: return m
    Pd, Cd = f.perfil(('p', .001, -.014), ('r', .056, 0, .22), ('r', .001, .014, .22), h=.0012); d = f.torno(Pd, 200, lambda U, V_, an, y: (0 * U, dict(pt=0))).r(rot_x(math.pi / 2)).t(0, .498, .020); q = np.hypot(d.V[:, 0], d.V[:, 1] - .498); d = d.desloca(-.0022 * f.passo(.046, .044, q)); [d.marca(**{k: 0}) for k in 'rgb']; cor(d, VERM, q < .0448); return f.junta(m, d)
def naja_disco(n):
    """The sun's light: each face flat on the picture (a pole would pinch it)."""
    a = np.arange(n) / n * TAU; V, F, uv = [], [], []
    for sg in (1, -1):
        b = len(V); V += [(0, 0, sg * .0125)] + [(.038 * math.sin(x), .038 * math.cos(x), sg * .0092) for x in a] + [(.056 * math.sin(x), .056 * math.cos(x), 0) for x in a]; uv += [(v[0] + (0 if sg > 0 else .13), v[1]) for v in V[b:]]; k = np.arange(n); k1 = (k + 1) % n; q = np.concatenate([np.stack([k * 0, k1 + 1, k + 1], 1), np.stack([k + 1, k1 + 1, k1 + 1 + n], 1), np.stack([k + 1, k1 + 1 + n, k + 1 + n], 1)]); F.append((q if sg > 0 else q[:, ::-1]) + b)
    return f.Malha(np.array(V, float), np.concatenate(F), uv=np.array(uv, float)).t(0, .498, .020)


def naja_leve(m, tri, nd_):
    q = f.partes(m); g = np.bincount(q); so = m.copia(); so.F = m.F[q == g.argmax()]; so = f.enxuga(so); l = f.leve_de(so, tri, .0030); d = naja_disco(nd_); return f.fecha_normais(f.junta(f.Malha(l.V, l.tri(), uv=l.uv), f.Malha(d.V, d.tri(), uv=d.uv + [.7, 0])), 62)


def espaldar(W=.90, H=1.18, ppm=1500):
    """The back's face: a border of stones, the sun and its rays, the king and the queen seated, a lotus between them."""
    E = c.Estela(W, H, ppm, cor=OURO, rug=.3); b = .046
    blocos(E, 0, W, .006, b - .006, 14); blocos(E, 0, W, H - b + .006, H - .006, 14); blocos(E, .006, b - .006, b, H - b, 17, False); blocos(E, W - b + .006, W - .006, b, H - b, 17, False)
    for q in (b, b + .008): E.forma(__import__('skia').Path().addRect(__import__('skia').Rect.MakeLTRB(q, q, W - q, H - q)), OURO, .0020, .0016, .002, .3, 1, w=.0036)
    # the marsh's edge under their feet, and the row of plumes over the scene
    y0 = b + .012; [c.papiro(E, b + .035 + i * (W - 2 * b - .07) / 16, y0 + .004, .052 if i % 2 else .062, .002, (TURQ, AZUL, VERM) if i % 2 else (AZUL, TURQ, VERM)) for i in range(17)]; ch = y0 + .078; E.forma([(b + .01, ch - .006), (W - b - .01, ch - .006)], VERM, .002, .001, .003, .4, w=.007)
    # the sun, its rays ending in buds
    sx, sy = W / 2, H - b - .125; 
    for i in range(15):
        a = math.radians(-90 + (i - 7) * 10.6); r0, r1 = .085, (.33 + .10 * abs(i - 7) / 7 if abs(i - 7) > 2 else .30); p0, p1 = (np.array([sx + math.cos(a) * r, sy + math.sin(a) * r]) for r in (r0, r1)); E.forma(fita([p0, p1], [.0075, .0062]), (VERM, GESSO)[i % 2], .0026, .0015, .003, .4); c.botao(E, p1[0], p1[1], .040, .0030, (AZUL, GESSO, TURQ), g=a - math.pi / 2)
    for sg in (-1, 1): c.asa(E, sx + sg * .060, sy + .012, .315, .105, .0030, vira=sg < 0, metal=1, n=13, sobe=.10)
    c.sol(E, sx, sy, .078, .0100, 1)
    for sg in (-1, 1): c.cobra(E, sx + sg * .098, sy - .085, .092, .0105, (AZUL, VERM, TURQ, OURO), vira=sg < 0, disco=False, cauda=False)
    # the two of them
    h = .0355 * 18; s = h / 18; xk, xq = b + .020 + 3.35 * s, W - b - .020 - 3.35 * s
    for x, v in ((xk, 1), (xq, -1)):
        X = lambda *q: [(x + v * k * s, ch + y * s) for k, y in q]; E.forma(X((-2.75, .0), (2.85, .0), (2.85, 3.95), (-2.75, 3.95)), AZUL, .0020, .0015, .004, .4)
        for i in range(7):
            for j in range(5): E.forma(__import__('skia').Path().addCircle(x + v * (-2.35 + i * .80) * s, ch + (.45 + j * .76) * s, .27 * s), (TURQ, VERM)[(i + j) % 2], .0036, .0014, .004, .4)
        E.forma(X((-2.95, 3.9), (2.9, 3.9), (2.9, 4.3), (-2.95, 4.3)), OURO, .0045, .002, .003, .3, 1); E.forma(X((-3.0, 3.9), (-2.55, 3.9), (-2.75, 6.6), (-3.2, 6.6)), OURO, .0045, .002, .003, .3, 1); E.forma(X((3.0, .0), (7.8, .0), (7.8, .42), (3.0, .42)), VERM, .0022, .001, .003, .4)
    ch2 = ch + .42 * s
    c.Gente(E, xk, ch2, h, veste='rei', cabeca='coroa-azul', senta=True, alto=.0030, metal=1, bracos=[[(2.5, 15.1), (3.4, 12.3), (6.2, 13.2)], [(-2.4, 15.0), (-1.9, 12.2), (2.2, 11.2)]], maos=(('ramo',), ('laco',)))
    c.Gente(E, xq, ch2, h * .97, vira=True, veste='rainha', cabeca='plumas', senta=True, alto=.0030, metal=1, bracos=[[(2.3, 15.1), (3.6, 12.9), (6.3, 14.6)], [(-2.1, 15.0), (-1.5, 12.3), (2.6, 11.4)]], maos=(('lotus',), ('aberta',)))
    with E.em(sx, ch, .0245): E.forma([(-.9, 0), (.9, 0), (.35, 1.2), (.30, 4.6), (1.25, 5.0), (-1.25, 5.0), (-.30, 4.6), (-.35, 1.2)], TURQ, .0035, .003, .010, .4); [E.forma([(-.42, q), (.42, q)], VERM, .0050, .001, .003, .4, w=.2) for q in (1.5, 4.2)]
    for k in (-1, 1, 0): (c.botao if k else c.lotus)(E, sx + k * .026, ch + .124, .062 if k else .078, .0045 + .001 * (k == 0), g=-k * .45)
    return E.campos(.0012, .02)


def no_das_plantas(W=.72, H=.335):
    """What binds the two lands: the stem with its ring, a papyrus and a lotus knotted round it, their flowers falling to each side."""
    E = c.Estela(W, H, 1500, cor=OURO, rug=.3); m = W / 2; E.forma([(0, .004), (W, .004), (W, .018), (0, .018)], OURO, .003, .003, .005, .3, 1); E.forma([(0, H - .016), (W, H - .016), (W, H - .003), (0, H - .003)], OURO, .003, .003, .005, .3, 1)
    for sg, (k1, k2) in ((-1, (VERDE, TURQ)), (1, (AZUL, VERM))):
        X = lambda *q: [(m + sg * x, y) for x, y in q]
        for j, (dx, al) in enumerate(((0, .004), (.0125, .0035), (.025, .003))):
            E.forma(fita(curva(X((.030 + dx * .3, .018), (.034 + dx * .4, .070), (-.012, .128 + dx * .5), (-.045 - dx, .176 + dx * .3), (-.10 - dx, .205 + dx), (-.17 - dx * .5, .165 + dx * 1.2), (-.205 - dx * .2, .10 + dx * 1.6)), 14), .0128), (k1, OURO, k2)[j], al, .004, .005, .4 if j != 1 else .3, 1 if j == 1 else 0)
        fx, fy = m - sg * .213, .108; (c.papiro if sg < 0 else c.lotus)(E, *((fx, .018) if sg < 0 else (fx, .018)), .10, .0055, *(((VERDE, TURQ, VERM),) if sg < 0 else ((AZUL, GESSO, VERDE),)))
        for q, l in ((.285, .16), (.325, .11)): x = m - sg * q; E.forma(fita([(x, .018), (x, .02 + l)], [.0115, .0105]), k1, .003, .003, .004, .4); (c.papiro if sg < 0 else c.botao)(E, x, .015 + l, .075, .0040)
        E.forma(fita(curva(X((-.150, .018), (-.152, .12), (-.156, .20)), 8), [.013, .011]), k1, .003, .003, .004, .4); (c.papiro if sg < 0 else c.lotus)(E, m - sg * .156, .197, .098, .0045)
    E.forma(np.concatenate([curva([(m - .012, .10), (m - .050, .088), (m - .062, .050), (m - .040, .022)], 8), curva([(m + .040, .022), (m + .062, .050), (m + .050, .088), (m + .012, .10)], 8)]), OURO, .0060, .008, .020, .3, 1); [E.risca(curva([(m + sg * .006, .092), (m + sg * .034, .07), (m + sg * .044, .04)], 6), .003, .0014, AZUL) for sg in (-1, 1)]
    E.forma([(m - .011, .09), (m + .011, .09), (m + .009, H - .03), (m - .009, H - .03)], OURO, .0065, .005, .009, .3, 1); [E.risca([(m - .012, y), (m + .012, y)], .003, .0016, AZUL) for y in np.arange(.185, H - .04, .012)]
    E.forma([(m - .034, .118), (m + .034, .118), (m + .034, .150), (m - .034, .150)], OURO, .0085, .004, .010, .3, 1); [E.risca([(m - .036, y), (m + .036, y)], .003, .0016, VERM) for y in (.126, .134, .142)]
    c.lotus(E, m, H - .062, .052, .0075, (AZUL, GESSO, TURQ)); return E


def lado_do_braco(W=.69, H=.375):
    """The arm's side: the cobra's wing opened back to shelter who sits, its body coiled along the seat. x = 0 the front."""
    E = c.Estela(W, H, 1600, cor=OURO, rug=.3); E.forma(np.concatenate([[(0, 0)], [(0, .30)], curva([(.0, .325), (.10, .345), (.26, .335), (.44, .322), (.60, .342), (W, .362)], 10), [(W, 0)]]), OURO, .0, .0025, .005, .3, 1)
    E.forma(fita(curva([(.0, .040), (.06, .030), (.12, .046), (.19, .030), (.26, .046), (.33, .030), (.40, .046), (.47, .030), (.54, .044), (.61, .034), (.66, .040)], 12), [.036, .036, .034, .030, .022, .008]), TURQ, .0030, .008, .015, .4)
    for i in range(26): x = .012 + i * .0236; E.risca([(x, .012), (x + .016, .040), (x, .068)], .0034, .0012, OURO, 1)
    c.asa(E, .016, .270, .665, .215, .0040, cores=(AZUL, TURQ, VERM, GESSO), metal=1, n=19, cai=1.36, sobe=.075); E.forma([(.004, .064), (W - .004, .064)], OURO, .0040, .002, .003, .3, 1, w=.007); return E


def _trono(tam):
    p = []; t0 = time.time(); rapido = tam < 1024; es = lambda x, y, z: [mat(t=(x, y, z)), f.ESPELHO @ mat(t=(x, y, z))]
    def add(nome, alta, leve, vezes=None, **k):
        for q in (alta if isinstance(alta, list) else [alta]): [q.A.setdefault(n, np.zeros(len(q.V), np.float32)) for n in ('r', 'g', 'b', 'pt')]
        k.setdefault('modelo', 'trono'); p.append(Peca(nome, alta, leve, vezes, **k))
    a, l = leoa_pata(False); add('mao', a, l, es(.420, 0, .335), id=1, gaiola=.010); a, l = leoa_pata(True); add('pe', a, l, es(.420, 0, -.375), id=1, gaiola=.010)
    print('  pernas: %.0f s' % (time.time() - t0)); a = leao(); add('leao', a, f.leve_de(a, 2000, .0027, peso=lambda V: np.where((V[:, 2] > .045), .12, 1)), es(.425, .515, .395), id=2, gaiola=.010, peso=1.45)
    a = naja(); add('naja', a, naja_leve(a, 900, 14), es(.440, .515, .300), id=2, gaiola=.009, peso=1.3); print('  bichos: %.0f s' % (time.time() - t0))
    # --- the arms' sides (their drawing's x from the front to the back), the rail on them
    a, l = vazado(lado_do_braco(), .020, 46, 14, .0013); R = rot_y(math.pi / 2); add('asa', a, f.fecha_normais(l, 45), [mat(R, (.440, .500, -.063)), f.ESPELHO @ mat(R, (.440, .500, -.063))], id=3, gaiola=.016, peso=1.15)
    lin_ = f.suave([(0, .800, .335), (0, .832, .300), (0, .848, .22), (0, .838, .05), (0, .825, -.10), (0, .842, -.26), (0, .872, -.42)], 260); sc = np.interp(np.linspace(0, 1, 260), [0, .03, .08, 1], [.55, .95, 1, 1]); w = f.varre(f.redonda(40, .0165, .0235), lin_, escala=sc, up=(0, 1, 0)); y_ = w.V[:, 2]; w = w.desloca(.0016 * np.cos(y_ / .0105 * TAU) * ((np.abs(y_ + .06) > .20))); w = cor(w, AZUL, (np.abs(((y_ + .06) / .042 + .5) % 1 - .5) < .22) & (np.abs(y_ + .06) < .19)); lv = f.varre(f.redonda(10, .0168, .0238), f.suave([(0, .800, .335), (0, .832, .300), (0, .848, .22), (0, .838, .05), (0, .825, -.10), (0, .842, -.26), (0, .872, -.42)], 22), up=(0, 1, 0)); lv = f.abre(f.Malha(lv.V, lv.tri()), 50); add('corrimao', w, f.fecha_normais(lv, 60), es(.440, 0, 0), id=3, gaiola=.008)
    # --- the seat's frame, its stones; the corner blocks; the low bars
    def trilho(L, n):
        E = c.Estela(L, .070, 1600, cor=OURO, rug=.3); blocos(E, .004, L - .004, .016, .054, n); [E.forma([(0, q), (L, q)], OURO, .0025, .002, .003, .3, 1, w=.006) for q in (.008, .062)]; cp = E.campos()
        def r(face, a_, b_): z, M = le(cp, a_ + L / 2, b_ + .035, L, .070, False); k = face in 'Zz'; return z * k, {q: M[q] * k for q in ('r', 'g', 'b', 'pt')}
        return f.caixa_alta(L, .070, .050, .003, .0011, r, max_n=1000), f.caixa(L, .070, .050, .003, faces='yYZz')
    a, l = trilho(.74, 9); add('trilho', a, l, [mat(t=(0, .465, .365)), mat(t=(0, .465, -.375))], id=3, gaiola=.007); a, l = trilho(.62, 8); add('trilho2', a, l, [mat(rot_y(math.pi / 2), (.440, .465, -.010)), mat(rot_y(-math.pi / 2), (-.440, .465, -.010))], id=3, gaiola=.007)
    RO = f.roseta(512, 512, 12, 2)
    def rb(face, a_, b_): H = le_img(RO, a_ + .042, b_ + .035, .084, .070, False) * (np.abs(a_) < .042) * (np.abs(b_) < .035); cc = np.hypot(a_ / .042, b_ / .035); az = (H > .10) & (cc > .40) & (cc < .98); k = t.lin(AZUL); return H * .006, dict(r=k[0] * az, g=k[1] * az, b=k[2] * az, pt=az.astype(float))
    add('canto', f.caixa_alta(.104, .080, .104, .004, .0014, rb), f.caixa(.104, .080, .104, .004), es(.425, .465, .345) + es(.425, .465, -.385), id=3, gaiola=.009)
    bar = lambda L: (f.caixa_alta(L, .026, .026, .004, .0025, lambda fa, a_, b_: (np.where(np.abs(np.abs(a_) - L / 2 + .06) < .035, .0025 * np.abs(np.cos((np.abs(a_) - L / 2 + .06) / .010 * math.pi)), 0) if fa in 'yYzZ' else 0 * a_)), f.caixa(L, .026, .026, .003, faces='yYzZ'))
    a, l = bar(.76); add('barra', a, l, [mat(t=(0, .073, .345)), mat(t=(0, .073, -.385))], id=4, gaiola=.007, peso=.8); a, l = bar(.66); add('barra2', a, l, [mat(rot_y(math.pi / 2), (.42, .073, -.02)), mat(rot_y(-math.pi / 2), (-.42, .073, -.02))], id=4, gaiola=.007, peso=.8)
    a, l = vazado(no_das_plantas(), .016, 210, 30, .0014, une=.0030); add('no', a, f.fecha_normais(l, 45), [mat(t=(0, .088, .350)), mat(rot_y(math.pi), (0, .088, -.390)), mat(rot_y(math.pi / 2) @ np.diag([.80, 1, 1]), (.425, .088, -.020)), mat(rot_y(-math.pi / 2) @ np.diag([.80, 1, 1]), (-.425, .088, -.020))], id=3, gaiola=.014)
    add('tampo', f.caixa_alta(.80, .02, .70, .002, .02), f.caixa(.80, .02, .70, 0, faces='Yy'), [mat(t=(0, .485, -.01))], id=4, gaiola=.005, peso=.25)
    # --- the back: leaning; its face, its boards behind with the marsh in gold, the struts, the cornice, the winged sun over it
    Wb, Hb = .90, 1.18; cp = espaldar(Wb, Hb, 1000 if rapido else 1500); REC = mat(rot_x(-.075), (0, .500, -.405)); no = lambda x, y, z, R_=None: REC @ mat(R_, (x, y, z))
    def rf(X, Y): z, M = le(cp, X + Wb / 2, Y + Hb / 2, Wb, Hb, False); return z, {k: M[k] for k in ('r', 'g', 'b', 'pt')}
    zl = nd.gaussian_filter(cp[0], 14); add('espaldar', f.placa(Wb, Hb, 700 if rapido else 1100, 900 if rapido else 1440, rf), f.placa(Wb, Hb, 13, 17, lambda X, Y: le_img(zl, X + Wb / 2, Y + Hb / 2, Wb, Hb, False)), [no(0, Hb / 2, .018)], id=5, gaiola=.020, peso=1.3); add('borda', f.caixa_alta(Wb + .004, Hb, .036, .004, .006), f.caixa(Wb + .004, Hb, .036, .004, faces='xXyY'), [no(0, Hb / 2, .0)], id=4, gaiola=.006, peso=.8)
    Et = c.Estela(Wb, Hb, 900, cor=OURO, rug=.3); [Et.forma([(.03 + q, .03 + q), (Wb - .03 - q, .03 + q), (Wb - .03 - q, Hb - .03 - q), (.03 + q, Hb - .03 - q), (.03 + q, .03 + q)], OURO, .004, .003, .005, .3, 1, w=.010) for q in (0, .022)]
    for i, x in enumerate(np.linspace(.13, Wb - .13, 9)): hh = .34 + .30 * math.sin((i + .5) / 9 * math.pi) + .06 * (i % 2); Et.forma(fita(curva([(x, .06), (x + (x - Wb / 2) * .10, .06 + hh * .6), (x + (x - Wb / 2) * .28, .06 + hh)], 10), [.016, .012]), OURO, .003, .005, .007, .3, 1); (c.papiro if i % 3 else c.botao)(Et, x + (x - Wb / 2) * .28, .05 + hh, .15, .005, metal=1, **({} if i % 3 else {}))
    c.asa(Et, Wb / 2 + .06, Hb - .20, .32, .13, .003, metal=0, cores=(OURO,) * 4, n=13); c.asa(Et, Wb / 2 - .06, Hb - .20, .32, .13, .003, vira=True, cores=(OURO,) * 4, n=13); c.sol(Et, Wb / 2, Hb - .20, .075, .010, 1, OURO); zt = Et.campos()[0]
    add('costas', f.placa(Wb, Hb, 620, 800, lambda X, Y: le_img(zt, X + Wb / 2, Y + Hb / 2, Wb, Hb, False)), f.placa(Wb, Hb, 2, 2), [no(0, Hb / 2, -.018, rot_y(math.pi))], id=4, gaiola=.018, peso=.62)
    es_ = lambda fa, a_, b_: (np.where((np.abs(((b_ / .06) + .5) % 1 - .5) < .10) & (np.abs(b_) > .42), .003, 0) if fa in 'xXzZ' else 0 * a_); add('escora', f.caixa_alta(.046, 1.20, .030, .004, .0035, es_), f.caixa(.046, 1.20, .030, .003, faces='xXyYz'), [mat(t=(x, 1.075, -.505)) for x in (-.34, 0, .34)], id=4, gaiola=.006, peso=.6); add('base-escora', f.caixa_alta(.74, .04, .13, .004, .006), f.caixa(.74, .04, .13, .003), [mat(t=(0, .475, -.455))], id=4, gaiola=.006, peso=.4)
    # the cornice: a torus bound with ribbon, the hollow with its plumes, the fillet
    sec = np.array([(0, 0), (.020, 0), (.030, .004), (.034, .012), (.030, .020), (.022, .024), (.022, .030), (.026, .056), (.038, .076), (.056, .088), (.056, .108), (0, .108)]); ds = [np.linspace(a_, b_, max(2, int(np.linalg.norm(b_ - a_) / .0010)))[:-1] for a_, b_ in zip(sec[:-1], sec[1:])]; S_ = np.concatenate([*ds, sec[-1:]]); Lc = .98; sm = S_.copy(); sm[1:-1] = nd.gaussian_filter1d(S_, 4, axis=0)[1:-1]; S_ = np.where((S_[:, 1:] > .086) | (S_[:, 1:] < .001), S_, sm)
    Eg = c.Estela(Lc, .108, 1600, cor=OURO, rug=.3); np_ = 36
    for i in range(np_): x = (i + .5) * Lc / np_; Eg.forma(np.concatenate([[(x - .0105, .032)], curva([(x - .0118, .070), (x - .009, .083), (x, .0865), (x + .009, .083), (x + .0118, .070)], 6), [(x + .0105, .032)]]), (AZUL, TURQ, AZUL, VERM)[i % 4], .0010, .0022, .006, .4)
    for i in range(46): x = (i + .5) * Lc / 46; Eg.forma([(x - .006, .0), (x + .002, .0), (x + .006, .025), (x - .002, .025)], AZUL if i % 2 else VERM, .0008, .0010, .003, .4)
    cg = Eg.campos(); X, J = np.meshgrid(np.linspace(-Lc / 2, Lc / 2, 1100), np.arange(len(S_)), indexing='ij'); zz, yy = S_[J, 0], S_[J, 1]; nn = f.nrm(np.stack([np.gradient(S_[:, 1]), -np.gradient(S_[:, 0])], 1)); z, M = le(cg, X + Lc / 2, yy, Lc, .108, False); k = (zz > .012) & (yy < .087); d = z * k; g = f.grade(np.stack([X, yy + nn[J, 1] * d, zz + nn[J, 0] * d], -1), A={q: (M[q] * (k if q == 'pt' else 1)).ravel() for q in ('r', 'g', 'b', 'pt')})
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sec, axis=0), axis=1))]); lv = f.grade(np.stack([np.stack([np.full(len(sec), x), sec[:, 1], sec[:, 0]], 1) for x in (-Lc / 2, Lc / 2)]), uv=np.stack([np.broadcast_to(np.array([[0.], [Lc]]), (2, len(sec))), np.broadcast_to(arc, (2, len(sec)))], -1))
    if lv.normais()[:, 2].mean() < 0: lv.F = lv.F[:, ::-1]
    if g.normais()[:, 2].mean() < 0: g.F = g.F[:, ::-1]
    tp = []
    for sx in (1, -1): c0 = f.Malha(np.stack([np.full(len(sec), sx * Lc / 2), sec[:, 1], sec[:, 0]], 1), np.stack([np.zeros(len(sec) - 2, int), np.arange(1, len(sec) - 1), np.arange(2, len(sec))], 1), uv=sec[:, ::-1] + [.2 + sx * .1, .3]); c0.F = c0.F if c0.normais()[0, 0] * sx > 0 else c0.F[:, ::-1]; tp.append(c0)
    tr = f.placa(Lc, .108, 2, 2).r(rot_y(math.pi)).t(0, .054, 0); tr.uv = tr.uv + [0, .6]; lf = f.fecha_normais(f.junta(f.Malha(lv.V, lv.tri(), uv=lv.uv), *tp, f.Malha(tr.V, tr.tri(), uv=tr.uv)), 40); add('gola', f.junta(g, *[f.Malha(q.V, q.F) for q in tp], f.Malha(tr.V, tr.tri())), lf, [no(0, Hb, -.020)], id=3, gaiola=.006); add('gola-tras', f.caixa_alta(Lc, .108, .012, .002, .01), f.caixa(Lc, .108, .012, 0, faces='zyY'), [no(0, Hb + .054, -.026)], id=4, gaiola=.004, peso=.4)
    Ec = c.Estela(.96, .270, 1500, cor=OURO, rug=.3); 
    for sg in (-1, 1): c.asa(Ec, .48 + sg * .060, .150, .395, .135, .002, vira=sg < 0, metal=1, n=15, sobe=.20, cai=1.42)
    Ec.forma([(.30, .0), (.66, .0), (.60, .030), (.36, .030)], OURO, .003, .003, .006, .3, 1); Ec.forma([(.445, .0), (.515, .0), (.505, .10), (.455, .10)], OURO, .003, .004, .01, .3, 1); c.sol(Ec, .48, .150, .098, .010, 1)
    for sg in (-1, 1): c.cobra(Ec, .48 + sg * .118, .026, .150, .009, (OURO, VERM, AZUL, TURQ), 1, vira=sg < 0, disco=False, cauda=False)
    a, l = vazado(Ec, .018, 130, 24, .0014, une=.003); add('sol', a, f.fecha_normais(l, 45), [no(0, Hb + .104, .010)], id=3, gaiola=.020, peso=1.1)
    # --- the cushion: wool, lozenges and dots, its corners drawn in
    def alm(P): x, y, z = P.T; X, Z = np.abs(x) / .392, np.abs(z) / .335; qn = (X ** 7 + Z ** 7) ** (1 / 7); hh_ = .038 * np.clip(1 - np.clip(qn, 0, 1.2) ** 6, 0, 1) ** .34 - .006 * np.exp(-((x / .22) ** 2 + (z / .20) ** 2)); ru = .0020 * np.sin(np.arctan2(z, x) * 34 + 2 * np.sin(np.arctan2(z, x) * 9)) * f.passo(.55, .95, qn); return np.maximum((qn - 1) * .335, np.abs(y) - hh_ - ru) * .6
    co = f.barro([u(f.Custom(alm, ((-.41, -.05, -.35), (.41, .05, .35))))], .0034, it=1); x, z = co.V[:, 0], co.V[:, 2]; a1, a2 = (x + z) / .062, (x - z) / .062; g = np.minimum(np.abs(a1 - np.round(a1)), np.abs(a2 - np.round(a2))) * .062; ce = np.hypot(a1 - np.floor(a1) - .5, a2 - np.floor(a2) - .5) * .062; cor(co, VERM, np.ones(len(x))); cor(co, GESSO, g < .0042); cor(co, AZUL, ce < .0125); cor(co, OCRE, ce < .0052); bd = np.maximum(np.abs(x) / .392, np.abs(z) / .335); cor(co, AZUL, bd > .88); cor(co, GESSO, np.abs(bd - .885) < .008)
    co = co.desloca(.0012 * (g < .0042) + .0014 * (ce < .0125)); add('almofada', co, f.fecha_normais(f.decima(co, 440, angulo=60), 60), [mat(t=(0, .522, .000))], id=7, gaiola=.012, peso=.8)
    print('  trono: %.0f s' % (time.time() - t0))
    # --- the footstool: nine bows on its top
    Eb = c.Estela(.50, .35, 1600, cor=OURO, rug=.3); blocos(Eb, 0, .50, .006, .026, 11); blocos(Eb, 0, .50, .324, .344, 11); blocos(Eb, .006, .026, .03, .32, 7, False); blocos(Eb, .474, .494, .03, .32, 7, False); Eb.forma([(.036, .036), (.464, .036), (.464, .314), (.036, .314)], AZUL, -.0015, .001, .004, .4)
    for i in range(9):
        x = .069 + i * .0453; q = curva([(x + .010, .055), (x - .014, .092), (x - .010, .138), (x + .006, .175), (x - .010, .212), (x - .014, .258), (x + .010, .295)], 10); Eb.forma(fita(q, [.0035, .0080, .0090, .0070, .0090, .0080, .0035]), OURO, .0018, .0026, .004, .3, 1); Eb.forma([(x + .010, .057), (x + .010, .293)], GESSO, .0010, .0008, .0015, .4, w=.0024); Eb.forma(__import__('skia').Path().addCircle(x + .003, .175, .0065), VERM, .0040, .0015, .004, .4)
    cb = Eb.campos(); Ef = c.Estela(.46, .070, 1600, cor=OURO, rug=.3); blocos(Ef, .004, .456, .012, .058, 8); cf = Ef.campos()
    def r1(fa, a_, b_):
        if fa == 'Y': s_ = -1; z, M = le(cb, a_ + .25, b_ + .175, .50, .35, False); return z, {k: M[k] for k in ('r', 'g', 'b', 'pt')}
        return 0 * a_, dict(r=0 * a_, g=0 * a_, b=0 * a_, pt=0 * a_)
    def r2(fa, a_, b_):
        L_ = .46 if fa in 'zZ' else .31
        if fa in 'yY': return 0 * a_, dict(r=0 * a_, g=0 * a_, b=0 * a_, pt=0 * a_)
        z, M = le(cf, (a_ + L_ / 2) / L_ * .46, b_ + .035, .46, .070, False); return z, {k: M[k] for k in ('r', 'g', 'b', 'pt')}
    add('esc-tampo', f.caixa_alta(.50, .026, .35, .005, .0011, r1), f.caixa(.50, .026, .35, .004), [mat(t=(0, .145, 0))], id=3, gaiola=.007, modelo='escabelo', peso=1.1); add('esc-corpo', f.caixa_alta(.46, .070, .31, .003, .0013, r2), f.caixa(.46, .070, .31, .003, faces='xXzZy'), [mat(t=(0, .097, 0))], id=3, gaiola=.006, modelo='escabelo')
    Pp, Cp = f.perfil(('p', .020, 0), ('r', .026, .030, .30, 3), ('p', .030, .034), ('p', .030, .062), h=.001); add('esc-pe', f.torno(Pp, 160, lambda U, V, an, y: .0016 * np.cos(an * 12) * (y < .030)), f.torno_leve(Cp, 10), [mat(t=(sx * .198, 0, sz * .123)) for sx in (1, -1) for sz in (1, -1)], id=4, gaiola=.005, modelo='escabelo')
    print('  ' + ' '.join('%s:%dx%d' % (q.nome, len(q.leve.tri()), len(q.vezes)) for q in p)); dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m, %d tri, %.0f s' % (dens, sum(len(q.leve.tri()) * len(q.vezes) for q in p if q.modelo == 'trono'), time.time() - t0)); m = f.grava(p, tam, MASC[:4], ao_longe=.35, ao_perto=.02); return p, m, dens


def doura(T, la7=False):
    """Gold leaf, and in its cells the stones; la7: the piece of id 7 is wool."""
    T.poe(t.ouro(T, rug=.30, falha=.035)); pt = t.passo(.4, .6, T['pt']); la = (T.id(7) if la7 else 0 * T.AO); P = T.P
    # the stones in their cells: a hard polished paint, a tone of its own in every one, darker where it meets the gold
    col = np.stack([T[k] for k in 'rgb'], -1); olho = t.passo(.35, .6, col[..., 2]) * t.passo(.5, .75, col[..., 0]) * T.id(2); col = t.mist(col, t.lin('#a8621c'), olho); n = t.ruido(P, .012, 5, 3)  # (a beast's eye is amber round its pupil, never a man's white)
    n2 = t.ruido(P, .05, 6, 3); col = col * (1 + (n[..., None] - .5) * .40) * (1 + (n2[..., None] - .5) * .30); T.poe((col, .40 + .12 * (n - .5) + .2 * T.fundo, 0.0, (n - .5) * np.float32(.0002)), pt * (1 - la)); w = t.pano(T, '#808080'); T.poe((col * (.75 + .5 * t.ruido(P, .004, 8, 1)[..., None]), .92, 0.0, w[3]), la)
    T.suja('#2a1608', .55, .10, np.where(pt > .5, .9, .30)); T.gasta(.25, 1.12)


@feito
def trono(tam=2048):
    p, m, dens = assado('trono', lambda: _trono(tam)); T = t.Tela(m, dens); doura(T, True); a, n_, o = T.fim(ao=.95); mo_ = {}
    for k in ('trono', 'escabelo'): mo_[k] = dict(lods=f.lods([q for q in p if q.modelo == k]), anc=dict(assento=(0, .53, .02)) if k == 'trono' else None)
    guarda('trono', dict(trono=dict(t=(a, n_, o))), mo_)


# ------------------------------ the canopy ------------------------------
SG = np.array([(0, 0), (0, .150), (.018, .154), (.036, .170), (.042, .185), (.036, .200), (.018, .216), (.004, .222), (.010, .290), (.032, .365), (.076, .436), (.138, .482), (.172, .492), (.172, .560), (.10, .560)])  # (its cornice's section: out from the beam's face, up — the beam, the bound torus, the hollow, the fillet)
WD, DD, YD = 2.66, 1.03, 3.0  # (the beam's breadth, how far its face stands from the wall, where it lies)


def _cornija(cp, n, frente, ppm):
    """A run of the cornice, mitred: the front's right half (x from 0), or the right side (its x from the wall to the corner), both looking to +Z."""
    L0 = WD / 2 if frente else DD; ds = [np.linspace(a_, b_, max(2, int(np.linalg.norm(b_ - a_) * ppm)))[:-1] for a_, b_ in zip(SG[:-1], SG[1:])]; S = np.concatenate([*ds, SG[-1:]]); sm = nd.gaussian_filter1d(S, .004 * ppm, axis=0, mode='nearest'); S = np.where((S[:, 1:] > .488) | (S[:, 1:] < .146), S, sm); w_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]); nn = f.nrm(np.stack([np.gradient(S[:, 1]), -np.gradient(S[:, 0])], 1))
    U, J = np.meshgrid(np.linspace(0, 1, n), np.arange(len(S)), indexing='ij'); X = U * (L0 + S[J, 0]); z, M = le(cp, X, w_[J], cp[0].shape[1] / ppm_(cp), cp[0].shape[0] / ppm_(cp), False); g = f.grade(np.stack([X, S[J, 1] + nn[J, 1] * z, S[J, 0] + nn[J, 0] * z], -1), A={k: M[k].ravel() for k in ('r', 'g', 'b', 'pt')}); wl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(SG, axis=0), axis=1))]); us = np.array([0, 1.])
    l = f.grade(np.stack([np.stack([u_ * (L0 + SG[:, 0]), SG[:, 1], SG[:, 0]], 1) for u_ in us]), uv=np.stack([np.stack([u_ * (L0 + SG[:, 0]) for u_ in us]), np.broadcast_to(wl, (2, len(SG)))], -1))
    for m in (g, l):
        if m.normais()[:, 2].mean() < 0: m.F = m.F[:, ::-1]
    return g, f.fecha_normais(f.Malha(l.V, l.tri(), uv=l.uv), 38)
ppm_ = lambda cp: cp[5]


def desenho_cornija(L, frente, ppm=1000):
    w = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(SG, axis=0), axis=1))]); H = w[-1]; Y = dict(zip(('viga', 'toro', 'cava', 'filete', 'topo'), (w[1], w[7], w[11], w[12], w[13]))); E = c.Estela(L, H, ppm, cor=OURO, rug=.3); g = lambda y, w_: E.forma([(-.1, y), (L + .1, y)], OURO, .004, .003, .005, .3, 1, w=w_)
    E.forma([(-.1, .030), (L + .1, .030), (L + .1, .122), (-.1, .122)], AZUL, -.003, .001, .004, .4); [g(y, .010) for y in (.006, .026, .126, .144)]; n = int(round(L / .115)); E.k = 1.0
    for i in range(n):  # (the beam: suns and signs in gold on the blue)
        x = (i + .5) * L / n
        if i % 3 == 0: c.sol(E, x, .076, .031, .0015, 1)
        else: c.sinal(E, x, .076, .066, (i * 4 + 3) % 9, OURO, .0010, 1)
    n = int(round(L / .030))
    for i in range(n): x = (i + .5) * L / n; E.forma([(x - .017, Y['viga'] + .004), (x + .002, Y['viga'] + .004), (x + .017, Y['toro'] - .004), (x - .002, Y['toro'] - .004)], (AZUL, OURO, VERM, OURO)[i % 4], .002, .002, .005, .4 if i % 2 == 0 else .3, i % 2)
    n = int(round(L / .068)); y0, y1 = Y['toro'] + .008, Y['cava'] + .010
    for i in range(n + 1):  # (the plumes of the hollow)
        x = i * L / n; b = lambda k: np.concatenate([[(x - .027 * k, y0)], curva([(x - .029 * k, y1 - .050), (x - .022 * k, y1 - .014), (x, y1 - .001 - .02 * (1 - k)), (x + .022 * k, y1 - .014), (x + .029 * k, y1 - .050)], 8), [(x + .027 * k, y0)]]); E.forma(b(1), OURO, .0012, .002, .004, .3, 1); E.forma(b(.82), (AZUL, TURQ, AZUL, VERM)[i % 4], .0016, .004, .015, .45); E.risca([(x, y0 + .02), (x, y1 - .05)], .004, .0014, OURO, .8)
    E.forma([(-.1, Y['filete'] + .004), (L + .1, Y['filete'] + .004), (L + .1, Y['topo'] - .004), (-.1, Y['topo'] - .004)], OURO, .002, .002, .004, .3, 1); blocos(E, 0, L, Y['filete'] + .016, Y['topo'] - .014, int(round(L / .095)), a=-.002)
    if frente:
        yc = (y0 + y1) / 2 + .015; c.asa(E, .085, yc + .015, .98, .175, .008, metal=1, n=21, sobe=.055, cai=1.44); c.sol(E, 0, yc, .108, .022, 1); c.cobra(E, .150, y0 + .004, .215, .022, (OURO, VERM, AZUL, TURQ), 1, vira=False, disco=False, cauda=False)
    return E.campos() + (ppm,)


def _dossel(tam):
    p = []; q = math.pi / 2; pp = 700 if tam < 1024 else 1000; t0 = time.time()
    def add(nome, alta, leve, vezes=None, **k): [alta.A.setdefault(n, np.zeros(len(alta.V), np.float32)) for n in ('r', 'g', 'b', 'pt')]; k.setdefault('modelo', 'dossel'); p.append(Peca(nome, alta, leve, vezes, **k))
    a, l = _cornija(desenho_cornija(WD / 2 + .175, True, pp), int(1.5 * pp), True, pp); add('frente', a, l, [mat(t=(0, YD, DD)), f.ESPELHO @ mat(t=(0, YD, DD))], id=3, gaiola=.035)
    a, l = _cornija(desenho_cornija(DD + .175, False, pp), int(1.2 * pp), False, pp); lado = np.array([[0, 0, 1, WD / 2], [0, 1, 0, YD], [1, 0, 0, 0], [0, 0, 0, 1.]]); add('lado', a, l, [lado, f.ESPELHO @ lado], id=3, gaiola=.016, peso=.7)
    # the ceiling over the king: a night of gold stars in its border; only half drawn
    w, h = WD / 2, DD; Ec = c.Estela(w, h, pp, cor=AZUL); Ec.forma([(-.1, -.1), (w + .1, -.1), (w + .1, h + .1), (-.1, h + .1)], AZUL, 0, 0, .004, .55); blocos(Ec, 0, w, h - .055, h - .015, 12); blocos(Ec, 0, w, .015, .055, 12); blocos(Ec, w - .055, w - .015, .06, h - .06, 8, False)
    for y in (.008, .062, h - .062, h - .008): Ec.forma([(-.1, y), (w - (.0 if y in (.008, h - .008) else .055), y)], OURO, .003, .002, .004, .3, 1, w=.008)
    for x in (w - .062, w - .008): Ec.forma([(x, .0), (x, h)], OURO, .003, .002, .004, .3, 1, w=.008)
    for j in range(10):
        for i in range(15): x, y = (i + .5 * (j % 2)) * .088, .11 + j * .090; (x < w - .09) and c.estrela(Ec, x, y, .034, OURO, .002, 1)
    cc = Ec.campos()
    def rt(X, Y): z, M = le(cc, X + w / 2, Y + h / 2, w, h, False); return z, {k: M[k] for k in ('r', 'g', 'b', 'pt')}
    R = np.array([[1, 0, 0, w / 2], [0, 0, -1, YD + .012], [0, 1, 0, h / 2], [0, 0, 0, 1.]]); add('ceu', f.placa(w, h, int(w * pp), int(h * pp), rt), f.placa(w, h, 2, 2), [R, f.ESPELHO @ R], id=3, gaiola=.012, peso=.8)
    add('viga-dentro', f.caixa_alta(WD, .05, .012, .001, .02), f.caixa(WD, .05, .012, 0, faces='zy'), [mat(t=(0, YD + .015, DD - .007))], id=4, gaiola=.004, peso=.2); add('telha', f.caixa_alta(WD + .24, .02, DD + .12, .002, .03), f.caixa(WD + .24, .02, DD + .12, 0, faces='Y'), [mat(t=(0, YD + .548, (DD + .12) / 2))], id=4, gaiola=.004, peso=.12)
    a = naja(.0026); add('najas', a, naja_leve(a, 230, 10), [mat(np.eye(3) * .76, (x, YD + .562, DD + .100)) for x in np.linspace(-1.31, 1.31, 11)], id=2, gaiola=.012, peso=.9)
    # the lotus stems that carry it: six bound, on a disc, under a flower
    P, C = f.perfil(('p', .118, 0), ('p', .118, .004), ('r', .128, .030, .3, 2), ('r', .100, .058, .3, 2), ('p', .058, .062), ('p', .072, .14), ('p', .070, 1.2), ('p', .060, 2.42), ('p', .060, 2.52), ('p', .074, 2.62), ('p', .118, 2.76), ('p', .172, 2.862), ('r', .176, 2.878, .4, 2), ('p', .09, 2.882), h=.002); arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); yv = lambda y: np.interp(y, P[:, 1], arc); Lh = arc[-1]; Ld = .16; D = c.Estela(Ld, Lh, 1100, cor=OURO, rug=.3); X = lambda k: (k + .5) * Ld
    for ya, yb, n in ((.075, .20, 0), (.62, .80, 5), (1.42, 1.60, 5), (2.36, 2.52, 5)):
        for i in range(n): y = yv(ya) + (i + .5) * (yv(yb) - yv(ya)) / n; D.forma([(-.1, y), (Ld + .1, y)], (AZUL, VERM, TURQ, VERM, AZUL)[i], .003, .003, .008, .4, w=.026)
    for ys_, hh_ in ((yv(.07), .44), (yv(.80), .30), (yv(1.60), .30)):
        for i, x in ((0, 0), (1, Ld), (2, Ld / 2)):
            for j, (k, cr) in enumerate(((1, OURO), (.78, AZUL if i == 2 else TURQ), (.40, VERM))): ww, hh = .040 * k, hh_ * (.35 + .65 * k); D.forma(np.concatenate([curva([(x - ww, ys_), (x - ww * .9, ys_ + hh * .5), (x, ys_ + hh)], 8), curva([(x, ys_ + hh), (x + ww * .9, ys_ + hh * .5), (x + ww, ys_)], 8)]), cr, .002 + .0010 * j, .002, .006, .3 if j == 0 else .4, 1 if j == 0 else 0)
    yf, yt = yv(2.53), yv(2.868)
    for i, (x, ww, cr) in enumerate(((0, .040, GESSO), (Ld, .040, GESSO), (Ld / 2, .040, GESSO), (Ld * .25, .036, AZUL), (Ld * .75, .036, AZUL), (0, .024, AZUL), (Ld, .024, AZUL), (Ld / 2, .024, VERDE))): D.forma(np.concatenate([curva([(x - ww * .5, yf), (x - ww, yf + (yt - yf) * .55), (x, yt)], 8), curva([(x, yt), (x + ww, yf + (yt - yf) * .55), (x + ww * .5, yf)], 8)]), cr, .002 + .0012 * (i // 3), .004, .010, .42)
    cd = D.campos()
    def rl_(U, V, an, y): z, M = le(cd, (an + q / 2) / q * Ld, V, Ld, Lh); k = f.passo(.10, .16, y) * f.passo(2.40, 2.34, y); return z + .0075 * (np.abs(np.cos(an * 4)) - .7) * k, {n: M[n] for n in ('r', 'g', 'b', 'pt')}
    C = C[np.concatenate([[True], np.linalg.norm(np.diff(C, axis=0), axis=1) > .004])]; col = [mat(t=(sx * 1.17, 0, .42)) for sx in (1, -1)]; add('haste', f.torno(P, 150, rl_, (-q / 2, q / 2)), f.torno_leve(C, 5, (-q / 2, q / 2)), [a_ @ b_ for a_ in col for b_ in f.giros(4)], id=3, gaiola=.014, peso=.8); add('abaco', f.caixa_alta(.21, .130, .21, .004, .004), f.caixa(.21, .130, .21, .003, faces='xXzZy'), [mat(t=(sx * 1.17, 2.945, .42)) for sx in (1, -1)], id=4, gaiola=.007, peso=.5)
    dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m, %d tri, %.0f s' % (dens, sum(len(x.leve.tri()) * len(x.vezes) for x in p), time.time() - t0)); m = f.grava(p, tam, MASC[:4], ao_longe=.5, ao_perto=.03); return p, m, dens


@feito
def dossel(tam=2048):
    p, m, dens = assado('dossel', lambda: _dossel(tam)); T = t.Tela(m, dens); doura(T); a, n, o = T.fim(ao=.95); guarda('dossel', dict(dossel=dict(t=(a, n, o))), {'dossel': dict(lods=f.lods(p))})


# ------------------------------ the dais: its side and its risers, in alabaster ------------------------------
@feito
def estrado(tam=1024):
    """Two slabs that go on one beside the other (.90 m): the side of the dais, .45 tall, with the marsh cut in it, and a step's riser, .15 tall, with a garland of lotus and buds."""
    L = .90; ppm = tam / L; ALA = K['alabastro']; E = c.Estela(L, L, ppm, cor=ALA, rug=.42); D = -.007; liso = lambda y0, y1: None
    # the side: a base, two bands of stones, papyrus and lotus standing in the hollow between
    for y in (.012, .438): E.forma([(-.1, y), (L + .1, y)], ALA, .003, .003, .008, .42, w=.024)
    for y0 in (.036, .384): E.forma([(-.1, y0 - .004), (L + .1, y0 - .004), (L + .1, y0 + .034), (-.1, y0 + .034)], K['calcario'], -.002, 0, .004, .5); blocos(E, 0, L, y0, y0 + .030, 12)
    E.forma([(-.1, .078), (L + .1, .078)], AZUL, D + .003, .001, .003, w=.008)
    for i in range(-1, 14):
        x = i * L / 12; h = (.215, .150, .185)[i % 3]; E.forma(fita(curva([(x, .080), (x + .004 * (-1) ** i, .080 + h * .5), (x, .084 + h)], 8), [.011, .008]), VERDE, D + .003, .003, .005)
        (c.papiro if i % 3 == 0 else c.botao if i % 3 == 1 else c.lotus)(E, x, .080 + h, .075, D + .0045 + (.0005 if i % 3 == 0 else 0))
    # the riser: lotus and buds, heads up
    y = .45; [E.forma([(-.1, y + q), (L + .1, y + q)], ALA, .003, .002, .006, .42, w=.014) for q in (.007, .143)]
    n = 7
    for i in range(n): x = (i + .5) * L / n; [E.forma(fita(curva([(x + sg * L / n / 2, y + .040), (x + sg * L / n / 4, y + .026), (x, y + .034)], 8), [.005, .005]), VERDE, D + .002, .002, .003) for sg in (-1, 1)]; c.botao(E, x, y + .034, .078, D + .004, (AZUL, VERM, VERDE))
    for i in range(n + 1): c.lotus(E, i * L / n, y + .036, .092, D + .004)
    z, co, ru, me, de = E.campos(0, .02, .004, .005); F = rl.Folha(L, L, 1, ss=1, em_x=False, H=tam, W=tam); F.z, F.c, F.r = (np.asarray(q, np.float32) for q in (z, co, ru)); F.m *= 0
    vb = rl.ruido(tam, tam, .20 * F.px, 41, 4, wx=True, wy=False); vf = rl.ruido(tam, tam, .05 * F.px, 42, 3, wx=True, wy=False); yy = np.arange(tam)[:, None] / F.px; ve = np.abs(((yy * 16 + vb * .9 + vf * .30) % 1) - .5) * 2; al = (1 - .16 * (ve > .0) * np.exp(-(ve / .22) ** 2))[..., None] * (1 + .06 * vf[..., None]) * np.array([1, .985, .95], np.float32); F.c = np.where(de[..., None] > .5, F.c, F.c * al).astype(np.float32); envelhece(F, de, 43, ALA, .8); F.gasta('#6d5a42', .6, .06); a, n, o = F.assa(); o = o.copy(); o[..., 2] = 0
    def laje(h, v0, e=.03):
        u_ = lambda P, uv: f.Malha(np.array(P, float), np.array([(0, 1, 2), (0, 2, 3)]), uv=np.array(uv, float)); x = L / 2; q = lambda a_, b_: [(a_[0], a_[1]), (b_[0], a_[1]), (b_[0], b_[1]), (a_[0], b_[1])]
        return f.junta(u_([(-x, 0, e), (x, 0, e), (x, h, e), (-x, h, e)], q((0, v0 / L), (1, (v0 + h) / L))), u_([(-x, h, e), (x, h, e), (x, h, 0), (-x, h, 0)], q((0, .70), (1, .73))), u_([(x, 0, e), (x, 0, 0), (x, h, 0), (x, h, e)], q((.1, .80), (.13, .80 + h / L * .4))), u_([(-x, 0, 0), (-x, 0, e), (-x, h, e), (-x, h, 0)], q((.2, .80), (.23, .80 + h / L * .4))))
    q = lambda m: (m.V, m.normais() if m.N is None else m.N, m.uv, m.tri()); mo_ = {k: [q(f.fecha_normais(laje(h, v0), 40))] * 2 for k, h, v0 in (('estrado-lado', .45, 0), ('estrado-espelho', .15, .45))}; guarda('estrado', {'estrado': dict(t=(a, n, o))}, mo_)


# ------------------------------ the pack ------------------------------
SETS = {'trono': 1}  # (the hero)
Q = dict(trono=dict(a=46, n=70, o=50)); Q0 = dict(a=46, n=70, o=55); METADE = ('dossel',)  # (seen from three metres below: baked large, packed at half the side)
def leva(a, n, o, k):
    """The pictures ready for the pack (atelie.py): the grain under a point's size smoothed away, the shadow and the polish at half the detail, the
    metal whole — a thread of gold halved is neither gold nor paint (D-1214, L-2615)."""
    s = lambda I, k: nd.gaussian_filter(np.asarray(I, np.float32), (k, k, 0)) if k else I
    def meia(I): h, w, c_ = I.shape; I = np.asarray(I, np.float32).reshape(h // 2, 2, w // 2, 2, c_).mean((1, 3)); return np.clip(nd.zoom(I, (2, 2, 1), order=1, grid_mode=True, mode='nearest'), 0, 1)
    return a, s(n, k), np.concatenate([meia(o)[..., :2], np.asarray(o, np.float32)[..., 2:3]], -1)
def irmaos(js): return sorted(k for k in os.listdir(js) if re.match(r'nobre-egipcio-[\w-]+\.js$', k))
def mais():
    """The list of the other files of this people's pack written again in the one that is there."""
    from pacote import JS
    f_ = os.path.join(JS, 'nobre-egipcio.js'); s = open(f_, encoding='utf-8').read(); novo = '"mais":' + json.dumps(irmaos(JS), separators=(',', ':')); s, n = re.subn(r'"mais":\[[^\]]*\]', lambda _: novo, s); assert n == 1, 'nobre-egipcio.js sem a lista'; open(f_, 'w', encoding='utf-8').write(s); print(novo)
def pacote():
    from pacote import Pacote, JS, _nor8, _uri
    from PIL import Image
    P = Pacote('egipcio'); P.mais = irmaos(JS)
    for s in FEITO:
        if not os.path.exists(os.path.join(RASC, s + '.pkl')): print('sem', s); continue
        d = abre(s)
        for n, x in d['tex'].items(): a, r, o = x['t']; a, r, o = (I if n not in METADE else np.asarray(I, np.float32).reshape(I.shape[0] // 2, 2, I.shape[1] // 2, 2, 3).mean((1, 3)) for I in (a, r, o)); o = o if n not in METADE else np.concatenate([o[..., :2], np.clip((o[..., 2:3] - .5) * 4 + .5, 0, 1)], -1); a, r, o = leva(a, r, o, .45 if n in SETS or n == 'fuste' else .3); q = Q.get(n, Q0); tx = P.tex(n, a, r, o, heroi=n in SETS, q=q, leve=True); tx['n'] = _uri(Image.fromarray(_nor8(r)), 'webp', q['n']); print(n, {k: round(len(v) * .75 / 1e3) for k, v in tx.items() if isinstance(v, str)}, 'kB')
        for n, x in d['modelos'].items(): x = x if isinstance(x, dict) else dict(lods=x); P.modelo(n, x.get('set', s), x['lods'], x.get('anc'))
    P.grava()


VER = {'dossel': dict(vistas=((22, 4, 1.0), (0, -22, 1.0), (60, 10, 1.0)), perto=[((0, 3.4, 1.1), 2.2, 10, -25), ((.9, 3.0, .6), 2.0, 20, -50), ((1.17, 2.7, .42), 1.4, 20, -10)]),
       'trono': dict(vistas=((24, 8, 1.0), (-55, 14, 1.0), (180, 10, 1.0), (0, 4, 1.0)), perto=[((0, 1.15, -.42), 1.25, 0, 5), ((.42, .60, .38), .75, 30, 8), ((-.44, .75, 0), 1.0, -80, 8), ((0, .28, .35), .95, 12, 12)]), 'escabelo': dict(vistas=((25, 30, 1.0),)),
       'coluna-capitel': dict(vistas=((20, 6, 1.0), (45, -35, 1.0)), perto=[((0, .6, .45), 1.6, 10, -25), ((0, .9, .7), 1.0, 30, -10)]), 'coluna-base': dict(vistas=((20, 12, 1.0),), perto=[((0, .15, .6), .9, 15, 25)]),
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
