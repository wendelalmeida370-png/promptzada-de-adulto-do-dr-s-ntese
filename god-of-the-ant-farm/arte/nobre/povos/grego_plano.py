# grego_plano: the flat art of the Greek hall — «o marfim e o mar» (planos/vitrine.md §9): the mouldings, the frieze of the
# cavalcade, the coffers, the pebble floor with the lion hunt, the painted griffins, the marbles.
#   VENV/bin/python arte/nobre/povos/grego_plano.py [what …] [--pesa | --grava]
# what: faixas friso bordas ortostato reboco marmore seixo caixao emblema painel (all of them by default; `desenho`: the hunt before
# its pebbles). Each is made and kept in $NOBRE_RASCUNHO (or the machine's own scratch folder) as numbers and as a lit look at it;
# --grava makes what is still missing there and writes js/nobre-grego-2.js; --pesa writes it beside them, only to weigh it.
import json, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
from relevo import *
import skia
from scipy import ndimage as nd
import motivos as mo
from afresco import marmore, veios, lajes, Mural
from pacote import Pacote, _uri, vetores
from PIL import Image

MARMORE, AZUL, VERM, OURO, ESCURO, CREME = '#e9e3d8', '#1c3d72', '#8f3a28', '#f0c674', '#2b2b2e', '#e4dac4'
OURO_ASP = .33
DIR = os.environ.get('NOBRE_RASCUNHO') or os.path.join(tempfile.gettempdir(), 'nobre-grego'); L_FAIXA = 5.4


def pedra(F, seed=1, forca=.42, cor=MARMORE, passo=.7):
    """White marble over the whole sheet: faint veins, a warm cloud."""
    c, r = marmore(F.ny // F.ss, F.nx // F.ss, F.px / F.ss, cor=cor, veio='#9a958e', nuvem='#ddd3c2', seed=seed, passo=passo, forca=forca, asp=.42, larg=.012, inclina=0); F.c = np.repeat(np.repeat(c, F.ss, 0), F.ss, 1); F.r = np.repeat(np.repeat(r, F.ss, 0), F.ss, 1); return F


def tira(h, seed, ppm): F = Folha(L_FAIXA, h, ppm, 2, seed=seed, W=2048); return pedra(F, seed)
ouro = lambda F, m, k=1.: F.pinta(m, OURO, k, OURO_ASP, 1)
M = lambda F, f, *a, **k: F.mascara(lambda c, p: f(c, p, *a, **k))


def ovo_dardo(F, y0, y1, n, alto=.016, fundo=AZUL):
    L = F.w; h = y1 - y0; g = F.faixa(y0, y1); F.z += g * 0; o, cs, d = (M(F, mo.ovos, L, y0, y1, n, q) * g for q in ('ovo', 'casca', 'dardo')); F.pinta(np.clip(g - o - cs - d, 0, 1), fundo, .9)
    F.poe(o, alto, 'redondo', h * .24, 'max'); F.poe(cs, alto * .72, 'cordao', h * .05); F.poe(d, alto * .60, 'chanfro', h * .05); return o, cs, d


def contas(F, y, r, n, alto=None, dourada=True):
    a, b = M(F, mo.contas, F.w, y, r, n), M(F, mo.contas, F.w, y, r, n, 'r'); alto = alto or r * .8; base = F.z.copy(); F.poe(a, alto, 'redondo', r, 'soma'); F.z = np.maximum(F.z, base); F.poe(b, alto * .9, 'redondo', r * .5, 'soma')
    if dourada: ouro(F, a)
    return a, b


# ------------------------------ the mouldings ------------------------------
def rodape(ppm):
    F = tira(.24, 11, ppm); y = .165; t = .036  # (a plinth, a torus of bay leaves bound with ribbons, two fillets)
    F.perfil([(0, 0), (.118, 0), (.118, -.006), (.126, -.006)] + [(y + t * np.sin(a), -.010 + .030 * np.cos(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 24)] + [(.205, -.010), (.205, -.004), (.218, -.004), (.218, -.014), (.24, -.022)])
    c, r = marmore(F.ny, F.nx, F.px, cor='#4a4e57', veio='#b9bcc0', nuvem='#3a3d46', seed=21, passo=.5, forca=.75, asp=.30, larg=.012, inclina=0); g = F.faixa(0, .119); F.c = np.where(g[..., None] > .5, c, F.c); F.r = np.where(g > .5, r, F.r)
    n = 6; u = F.w / n
    for cam in (0, 1):
        def f(c, p):
            for i in range(-1, n + 1):
                for s in (1, -1):
                    P = np.stack([np.linspace(0, u / 2 - .035, 40) * s + (i + .5) * u + .035 * s * 0, np.full(40, y)], 1)
                    for k in range(17):
                        x = (i + .5) * u + s * (.02 + k * (u / 2 - .05) / 17)
                        for j, dy in enumerate((-.021, 0, .021)):
                            if (j + k) % 2 != cam: continue
                            Q = mo.bez((0, 0), (.02, .004), (.04, .003), (.052, 0), 12); c.drawPath(mo.fita(mo.poe(Q, x, y + dy, 0 if s > 0 else mo.pi), [.004, .021, .020, .001], (0, 0)), p)
        F.poe(F.mascara(f), .0045, 'folha', .008, 'soma')
    def laco(c, p):
        for i in range(-1, n + 1):
            for X, a in (((i + .5) * u, 0), (i * u, .55), (i * u, -.55)): c.drawPath(mo.fita([(X - np.tan(a) * .038, y - .038), (X + np.tan(a) * .038, y + .038)], .022, (0, 0)), p)
    m = F.mascara(laco); F.poe(m, .006, 'cordao', .004, 'soma'); ouro(F, m * F.faixa(y - .036, y + .036)); return F


def moldura(ppm):
    F = tira(.16, 12, ppm); F.perfil([(0, 0), (.022, 0), (.022, -.004), (.028, -.004), (.046, -.004), (.046, -.012), (.05, -.012), (.075, -.020), (.115, -.008), (.128, -.004), (.128, .002), (.16, .002)])
    contas(F, .037, .0078, 100, .008); g = (.050, .126); f = M(F, mo.folhas_agua, F.w, *g, 72); F.pinta(np.clip(F.faixa(*g) - f, 0, 1), VERM, .85); F.poe(f, .008, 'folha', .016, 'soma'); v = M(F, mo.folhas_agua, F.w, *g, 72, 'veio'); F.cava(v, .004, 'redondo', .004); d = M(F, mo.folhas_agua, F.w, *g, 72, 'dardo') * (1 - f); F.poe(d, .006, 'chanfro', .005, 'soma'); ouro(F, d); return F


def meandro(ppm):
    F = tira(.32, 13, ppm); y0, y1 = .066, .254; g = F.faixa(.046, .274); F.perfil([(0, .004), (.018, .004), (.018, -.002), (.046, -.002), (.046, -.010), (.274, -.010), (.274, -.002), (.302, -.002), (.302, .004), (.32, .004)])
    F.pinta(g, AZUL, .97, .62); n = 24; k = M(F, mo.meandro, F.w, y0, y1, n); F.poe(k, .0085, 'chanfro', .0032, 'soma'); ouro(F, k); q = M(F, mo.meandro, F.w, y0, y1, n, parte=1); F.pinta(q, VERM, .95, .62); x = M(F, mo.meandro, F.w, y0, y1, n, parte=2); F.poe(x, .007, 'redondo', .006, 'soma'); F.pinta(x, '#efe6d2', 1, .4)
    for y in (.032, .288): contas(F, y, .0105, 84, .009)
    return F


def denticulo(ppm):
    F = tira(.30, 14, ppm); F.perfil([(0, 0), (.028, 0), (.028, -.030), (.178, -.030), (.178, 0), (.196, 0), (.196, -.004), (.226, -.004), (.226, -.010), (.29, -.004), (.29, .006), (.30, .006)]); n = 54
    F.pinta(F.faixa(.028, .178), VERM, .95, .7); d = M(F, mo.denticulos, F.w, .046, .178, n); F.poe(d, .032, 'chanfro', .004, 'soma'); c, r = marmore(F.ny, F.nx, F.px, cor=MARMORE, seed=3, passo=.7, forca=.2, inclina=0); F.c = np.where(d[..., None] > .5, c, F.c); F.r = np.where(d > .5, .45, F.r)
    e = F.mascara(lambda c, p: [mo.disco(c, p, (i + .5) * F.w / n, .112, .013) for i in range(-1, n + 1)]); F.poe(e, .005, 'redondo', .011, 'soma'); ouro(F, e); contas(F, .211, .0105, 90, .010); ovo_dardo(F, .229, .289, 90, .013); return F


def cornija(ppm):
    F = tira(.42, 15, ppm); F.perfil([(0, 0), (.012, 0), (.012, -.012), (.016, -.012), (.050, -.018), (.082, -.004), (.082, .004), (.094, .004), (.094, 0), (.180, 0), (.180, .010), (.196, .010), (.196, -.006), (.200, -.010), (.30, -.022), (.40, .004), (.40, .014), (.42, .014)])
    g = (.016, .082); f = M(F, mo.folhas_agua, F.w, *g, 72); F.pinta(np.clip(F.faixa(*g) - f, 0, 1), AZUL, .9); F.poe(f, .008, 'folha', .016, 'soma'); F.cava(M(F, mo.folhas_agua, F.w, *g, 72, 'veio'), .004, 'redondo', .004)
    # (the corona: a braid of two gilded strands, an eye in each loop)
    t = mo.tranca(F.w, .137, .021, 27); F.pinta(F.faixa(.100, .174), VERM, .92, .7); z = np.zeros_like(F.z); ms = np.zeros_like(F.z); y = F.ny - np.arange(F.ny) - .5
    for P, frente in t:
        m = F.mascara(lambda c, p, P=P: c.drawPath(mo.fita(P, .0145), p)); s = F.secao(m, 'redondo', .0075) * .008; x = (np.arange(F.nx) + .5) / F.px; s = s + (m > .5) * (np.interp(x, P[:, 0], frente)[None] * .0045 + .003); z = np.maximum(z, s); ms = np.maximum(ms, m)
    F.z += z; ouro(F, ms); o = F.mascara(lambda c, p: [mo.disco(c, p, (i + .25 + .5) * F.w / 54, .137, .0075) for i in range(-1, 56)]); F.poe(o * (1 - ms), .006, 'redondo', .007, 'soma'); F.pinta(o * (1 - ms), '#efe6d2')
    # (the sima: palmettes and lotuses on linked scrolls)
    n = 18; u = F.w / n; y0 = .206; a = np.zeros_like(F.z); F.pinta(F.faixa(.198, .398), AZUL, .95, .66)
    for par, alto in ((0, .010), (1, .015), (2, .017)):
        q = F.mascara(lambda c, p: [(mo.palmeta(c, p, (i + .5) * u, y0 + .036, .148, 9, 0, 2.5, 1.0, .19, par), par < 2 and mo.lotus(c, p, (i + 1) * u, y0 + .030, .150, 0, par)) for i in range(-1, n + 1)]); F.poe(q, alto, 'folha', .012, 'soma'); a = np.maximum(a, q)
    v = F.mascara(lambda c, p: [mo.palmeta(c, p, (i + .5) * u, y0 + .036, .148, 9, 0, 2.5, 1.0, .19, None, True) for i in range(-1, n + 1)]); F.cava(v, .004, 'redondo', .002)
    def rolos(c, p):
        for i in range(-1, n + 1):
            for s in (1, -1): X = (i + .5) * u; E = mo.espiral(X + s * u * .25, y0 + .016, .018, .004, mo.pi if s > 0 else 0, -s * 1.3, 40); c.drawPath(mo.fita(np.vstack([[(X, y0 + .034)], E]), [.010, .009, .005]), p)
    q = F.mascara(rolos); F.poe(q, .011, 'redondo', .005, 'soma'); a = np.maximum(a, q); F.pinta(a, '#efe6d2', 1, .42); s = F.mascara(lambda c, p: [(mo.palmeta(c, p, (i + .5) * u, y0 + .036, .148, 9, 0, 2.5, 1.0, .19, 2), mo.lotus(c, p, (i + 1) * u, y0 + .030, .150, 0, 1)) for i in range(-1, n + 1)]); ouro(F, np.maximum(s, q)); return F


def ovos(ppm):
    F = tira(.12, 16, ppm); F.perfil([(0, 0), (.004, 0), (.004, -.004), (.030, -.004), (.030, -.012), (.034, -.012), (.106, -.004), (.106, .006), (.12, .006)]); contas(F, .017, .0095, 90, .009); o, cs, d = ovo_dardo(F, .034, .106, 72, .016); ouro(F, cs); return F


def arquitrave(ppm):
    F = tira(.50, 17, ppm); F.perfil([(0, -.018), (.120, -.016), (.120, -.010), (.142, -.010), (.142, -.006), (.276, -.004), (.276, .002), (.298, .002), (.298, .006), (.408, .008), (.408, .014), (.424, .014), (.424, .004), (.480, .012), (.480, .022), (.50, .022)])
    contas(F, .131, .008, 110, .008); contas(F, .287, .008, 110, .008); g = (.424, .480); f = M(F, mo.folhas_agua, F.w, *g, 84); F.pinta(np.clip(F.faixa(*g) - f, 0, 1), AZUL, .9); F.poe(f, .007, 'folha', .014, 'soma'); F.cava(M(F, mo.folhas_agua, F.w, *g, 84, 'veio'), .0035, 'redondo', .004)
    n = 12
    for par, alto in ((0, .005), (1, .009), (2, .013)): q = F.mascara(lambda c, p: [mo.roseta(c, p, (i + .5) * F.w / n, .210, .047, 8, 0, par) for i in range(-1, n + 1)]); F.poe(q, alto, 'folha' if par < 2 else 'redondo', .010, 'max', F.z * 0 - .005); ouro(F, q)
    o = F.mascara(lambda c, p: [mo.espirais(c, p, F.w, .318, .390, 45)]); F.poe(o, .006, 'cordao', .004, 'soma'); F.pinta(np.clip(F.faixa(.312, .396) - o, 0, 1), AZUL, .92, .65); return F


def batente(ppm):
    F = tira(.30, 18, ppm); F.perfil([(0, -.004), (.050, -.002), (.050, .004), (.066, .004), (.066, -.006), (.198, -.006), (.198, .004), (.214, .004), (.214, 0), (.222, -.004), (.274, .006), (.274, .014), (.30, .014)]); contas(F, .058, .0068, 120, .007); contas(F, .206, .0068, 120, .007); n = 30
    for par, alto in ((0, .006), (1, .011), (2, .015)): q = F.mascara(lambda c, p: [mo.roseta(c, p, (i + .5) * F.w / n, .132, .054, 8, 0, par) for i in range(-1, n + 1)]); F.poe(q, alto, 'folha' if par < 2 else 'redondo', .012, 'max', -.006 * np.ones_like(F.z)); par == 2 and ouro(F, q)
    F.cava(F.mascara(lambda c, p: [mo.roseta(c, p, (i + .5) * F.w / n, .132, .054, 8, 0, 3) for i in range(-1, n + 1)]), .003, 'redondo', .002); F.pinta(np.clip(F.faixa(.068, .196) - F.mascara(lambda c, p: [mo.roseta(c, p, (i + .5) * F.w / n, .132, .054, 8, 0) for i in range(-1, n + 1)]), 0, 1), AZUL, .93, .66); ovo_dardo(F, .216, .273, 90, .012, VERM); return F


def degrau(ppm):
    F = tira(.15, 19, ppm); F.perfil([(0, -.004), (.008, -.002), (.014, 0), (.026, 0), (.026, -.007), (.102, -.007), (.102, 0), (.116, 0)] + [(.133 + .017 * np.sin(a), .014 * np.cos(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 12)]); F.pinta(F.faixa(.026, .102), AZUL, .95, .55); o = M(F, mo.onda, F.w, .028, .100, 40); F.poe(o, .007, 'chanfro', .003, 'soma'); F.pinta(o, '#efe6d2', 1, .36); return F


def empilha(nomes, H, L, set_, P, larg=8, ver_=None):
    """Strips one over the other in one picture (each its own rows, its edge rows repeated into the space between), and their names in the pack."""
    alto = [int(h * (H - larg * len(nomes)) / sum(h for _, h, _ in nomes)) for _, h, _ in nomes]; A = []; y = H; ppm = 2048 / L
    for (nome, h, faz), n in zip(nomes, alto):
        t = time.time(); F = faz(n / h); F2 = F if isinstance(F, tuple) else None
        a, n_, o = F2 or F.assa(); assert a.shape[0] == n, (nome, a.shape, n); print('  %-12s %4d linhas, %3.0f/m  %.1f s' % (nome, n, n / h, time.time() - t)); p = larg // 2; A.append([np.pad(q, ((p, larg - p), (0, 0), (0, 0)), mode='edge') for q in (a, n_, o)]); y0 = y - p; P.trim(nome, set_, ((y0 - n) / H, y0 / H), h, L); y -= n + larg
    out = [np.concatenate([q[k] for q in A], 0) for k in range(3)]; falta = H - out[0].shape[0]; return [np.pad(q, ((0, falta), (0, 0), (0, 0)), mode='edge') for q in out]


def acaba(F, k_po=.5, k_qu=.2): F.mao(.0003, .02); F.gasta(k_po=k_po, k_qu=k_qu); return F


def faixas(P):
    G = lambda f: lambda ppm: acaba(f(ppm)); return empilha([('cornija', .42, G(cornija)), ('denticulo', .30, G(denticulo)), ('arquitrave', .50, G(arquitrave)), ('meandro', .32, G(meandro)), ('batente', .30, G(batente)), ('moldura', .16, G(moldura)), ('ovos', .12, G(ovos)), ('degrau', .15, G(degrau)), ('rodape', .24, G(rodape))], 1024, L_FAIXA, 'faixas', P)


# ------------------------------ the frieze: the cavalcade ------------------------------
import figura as fg
from multiprocessing import Pool
L_FRISO, H_FRISO, EC, EG = 8.0, 1.0, .352, .455     # (the sheet; the scale of the horses and those on them, of those on foot)
PELE, PANO_B = '#e6c9a8', '#efe8da'
CORES = dict(marfim=('#f1ecdf', .7), rubro=('#a8513c', .80), mar=('#5d84ad', .72), ocre=('#d2a75e', .72), rosa=('#cf9d84', .7), verde=('#8b9d78', .7))
PELO = dict(branco=('#f3eee4', .7), baio=('#cfa57a', .60), castanho=('#a9765a', .64), tordo=('#c3c3c4', .65), isabel=('#e3caa0', .6))


def _gente(cena):
    """What to ask of the game for a list of riders and walkers."""
    ped = []
    for i, q in enumerate(cena):
        if q[0] == 'cav': g = q[3]
        elif q[0] == 'pe': g = q[2]
        elif q[0] == 'carro': ped += [dict(id='%dc' % i, gente='idle', chao=0, veste=['saiaL', 'bata', 'curto', 'barba'], t=.2, pose=dict(shRp=-1.15, elR=.55, shLp=-1.0, elL=.75, lean=.16, neck=-.05, grip=1, gripL=1)), dict(id='%dg' % i, gente='idle', chao=0, veste=['saiaC', 'bata', 'galea'], t=.7, pose=dict(shRp=-.55, elR=1.2, shLp=.5, elL=.3, lean=.05, hipR=-.35, knR=.5, neck=.05))]; continue
        else: continue
        pose = dict(g.get('pose', {}))
        if q[0] == 'cav': pose = dict(dict(hipL=-.95, hipR=-.95, knL=1.05, knR=1.05, anL=.35, anR=.35, lean=.08, shRp=-.75, elR=.75, shLp=-.7, elL=.8), **pose); pose.update(grip=1, gripL=1)
        if q[0] == 'pe' and 'saiaL' in g.get('veste', []) and g.get('faz') == 'walk': pose = dict(dict(hipL=.16, hipR=-.20, knL=.28, knR=.10), **pose)  # (a long gown takes a short step)
        if g.get('leva') in ('ramo', 'cajado', 'hidria'): pose.update(grip=1, gripL=1)
        ped.append(dict(id=str(i), gente=g.get('faz', 'idle'), t=g.get('t', .3 * i), sp=g.get('sp', 0), fem=g.get('fem', 0), chao=0, veste=g.get('veste', ['saiaC', 'bata', 'curto']), pose=pose))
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


def _cavalgada(cena, F, dirr, nua):
    """Lays a list of riders, cars and walkers, the farthest first. Each: ('cav', x, horse{…}, person{…}) | ('pe', x, person{…}) | ('carro', x, horse{…}, horse{…}) | ('solto', x, horse{…})."""
    os.makedirs(dirr, exist_ok=True); Fs = figuras(_gente(cena), dirr); C = fg.Cena(F, nua); px, pg = F.px * EC, F.px * EG; ped = []; chao = .062
    for i, q in enumerate(cena):
        if q[0] in ('cav', 'solto'): ped.append(((i, 0), (fg.cavalo, {k: v for k, v in q[2].items() if k[0] != '_'}, px)))
        if q[0] == 'carro': ped += [((i, 0), (fg.cavalo, {k: v for k, v in q[2].items() if k[0] != '_'}, px)), ((i, 1), (fg.cavalo, {k: v for k, v in q[3].items() if k[0] != '_'}, px)), ((i, 2), (_biga, {}, px))]
        if q[0] == 'pe' and q[2].get('leva') in ('hidria', 'bandeja', 'lira'): ped.append(((i, 0), (_vaso, dict(tipo=q[2]['leva']), pg)))
    with Pool(3) as p: P = dict(zip([a for a, _ in ped], p.map(_barro, [b for _, b in ped], 1)))
    ouro_ = (OURO, 1, OURO_ASP, 1)
    def corcel(i, j, k, x, y, sobe, alto=.040):
        B = fg.cavalo(**{a: v for a, v in k.items() if a[0] != '_'}); pelo = PELO[k.get('_pelo', 'branco')]; cr = k.get('_crina', '#d9b271'); C.por(P[i, j], x, y, EC, alto, sobe, {'crina': (cr, .85, .6), 'cauda': (cr, .85, .6), 'casco': ('#6b5a48', .8, .5), 'olho': ('#33251c', .9, .3), '*': (*pelo, .5)}); g = lambda n: (x + B.pontos[n][0] * EC, y + B.pontos[n][1] * EC); return B, g
    def manta(k, B, g, x, y, i):
        """The saddle cloth: a red skin over the back, its hem gold."""
        if not k.get('_manta'): return
        p = P[i, 0]; e = B.eixo; sx, sy = B.pontos['sela'][:2]; H, W = p.h.shape; X = p.x0 + (np.arange(W) + .5) / p.px; Y = p.y0 + (H - np.arange(H) - .5) / p.px; X, Y = np.meshgrid(X, Y); u = (X - sx) * np.cos(e) + (Y - sy) * np.sin(e); v = -(X - sx) * np.sin(e) + (Y - sy) * np.cos(e); d = np.maximum(np.abs(u + .02) - .22 + .10 * (v + .25), -v - .34 - .03 * np.sin(u * 40)); m = p.m & (d < 0) & p.tags.get('corpo', p.m); Q = fg.Peca(p.h, m, {'manta': m & (d < -.035), 'barra': m & (d >= -.035)}, p.x0, p.y0, p.px); C.por(Q, x, y, EC, .040, .003, {'manta': (*CORES[k['_manta']], .75), 'barra': ouro_}, ref=np.percentile(p.h[p.m], 97))
    def arreio(g, mao, cor=OURO, peito=False):
        F_ = lambda *a: [g(n) if isinstance(n, str) else n for n in a]; b = g('boca'); n = g('nuca'); f = g('focinho'); qx = g('queixo')
        for l in ([b, n], [f, qx], [n, qx]): C.fio(l, .0060, cor, .0025, OURO_ASP, 1)
        if mao is not None: C.fio(mo.bez(b, (b[0] * .7 + mao[0] * .3, b[1] - .035), (b[0] * .4 + mao[0] * .6, min(b[1], mao[1]) - .03), mao, 20), .0060, cor, .003, OURO_ASP, 1)
    def capa(k, ombro, sobe=.002):
        """A cloak pinned at the throat and blown back: it lifts, swells and falls in a wave, its hem broken in points."""
        cor = CORES[k.get('capa', 'rubro')]; x, y = ombro; w = k.get('vento', .5); L = k.get('comp', .30); r = np.random.default_rng(k.get('seed', 1) + int(x * 100)); u = np.linspace(0, 1, 9); fase = r.uniform(.2, 1.2)
        meio = np.stack([x - L * u * (1 - .12 * w * u), y - .015 + L * (.42 * w * np.sin(np.pi * .62 * u) - (1 - w) * .75 * u ** 1.4) + .045 * L / .3 * np.sin(u * 5.2 + fase) * u], 1); t = np.gradient(meio, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); larg = L * (.10 + .34 * u ** .8 + .05 * np.sin(u * 7 + fase))
        Q = fg.panejado(F.px, meio + n * larg[:, None], meio - n * larg[:, None] * .8, k.get('dobras', 4) + .5, .055, k.get('seed', 1) + i, fecha=.35, ponta=.10); C.por(Q, 0, 0, 1, .030, sobe, {'pano': (*cor, .72)})
    def veste_cores(g): return {'corpo': (PELE, .55, .5), 'saia': (*CORES[g.get('cor', 'marfim')], .75), 'bata': (*CORES[g.get('cor2', g.get('cor', 'marfim'))], .75), 'capa': (*CORES[g.get('capa', 'rubro')], .75), 'toga': (*CORES[g.get('cor', 'marfim')], .75), 'galea': ouro_, 'elmo': ouro_, 'louro': ouro_, 'chapeu': ('#c8a878', .85, .7), **{h: (g.get('cabelo', '#6d4426'), .85, .6) for h in fg.CABELO}}
    def lanca(m, ang, L0=.42, L1=.30, cor='#d9b271'):
        d = np.array([np.cos(ang), np.sin(ang)]); a, b = np.array(m[:2]) - d * L0, np.array(m[:2]) + d * L1; C.fio([a, b], .0085, cor, .0035, .5, 0); C.fio([b + d * t for t in np.linspace(-.004, .055, 9)], [.002, .012, .017, .018, .016, .013, .009, .005, .001], OURO, .005, OURO_ASP, 1)
    for i, q in sorted(enumerate(cena), key=lambda o: (o[1][0] != 'pe', -o[1][1])):  # (the first in line is the farthest: each horse's head is clear before the tail of the next)
        x = q[1]
        if q[0] == 'cav':
            k, g = q[2], q[3]; y = chao + k.get('_y', 0); B, gp = corcel(i, 0, k, x, y, k.get('_sobe', .006)); manta(k, B, gp, x, y, i); s = B.pontos['sela']; V, J = fg.vulto(Fs[str(i)], px, (s[0] - .02, s[1] + .055), B.eixo * .45 + g.get('gira', 0), 1.02, seed=i + 1); pt = lambda n: (x + J[n][0] * EC, y + J[n][1] * EC)
            if g.get('capa'): capa(g, pt('pescoco'))
            if g.get('lanca') is not None and g.get('atras'): lanca(pt('punhoD'), g['lanca'], *g.get('la', (.30, .30)))
            arreio(gp, None); C.por(V, x, y, EC, .038, .007, veste_cores(g)); m = pt('punhoE' if g.get('redea', 'E') == 'E' else 'punhoD'); arreio(gp, m)
            if g.get('lanca') is not None and not g.get('atras'): lanca(pt('punhoD'), g['lanca'], *g.get('la', (.30, .30)))
        elif q[0] == 'solto':
            k = q[2]; y = chao + k.get('_y', 0); B, gp = corcel(i, 0, k, x, y, k.get('_sobe', .006)); manta(k, B, gp, x, y, i); arreio(gp, k.get('_mao'))
        elif q[0] == 'carro':
            y = chao; k1, k2 = q[2], q[3]; B1, g1 = corcel(i, 0, k1, x + .055, y + .012, .004, .032); arreio(g1, None); pas = Fs['%dg' % i], Fs['%dc' % i]; Vg, Jg = fg.vulto(pas[0], px, (-1.86, 1.52), 0, 1.04, seed=31 + i); Vc, Jc = fg.vulto(pas[1], px, (-1.46, 1.52), -.05, 1.04, seed=37 + i); pt = lambda J, n: (x + J[n][0] * EC, y + J[n][1] * EC)
            capa(dict(capa=q[4].get('capa', 'rubro'), vento=.55, dobras=5, comp=.26, seed=i), pt(Jg, 'pescoco')); C.por(Vg, x, y, EC, .034, .005, veste_cores(dict(cor=q[4].get('cor', 'marfim'), cor2=q[4].get('cor2', 'mar')))); C.por(Vc, x, y, EC, .034, .005, veste_cores(dict(cor=q[4].get('cor3', 'marfim'))))
            C.por(P[i, 2], x, y, EC, .014, .006, {'aro': ouro_, 'cubo': ouro_, 'roda': ('#7a4a2c', .9, .5), 'couro': (*CORES[q[4].get('couro', 'rubro')], .6), 'carro': ('#7a4a2c', .9, .5)})
            B2, g2 = corcel(i, 1, k2, x, y, .008); arreio(g2, None); mao = pt(Jc, 'punhoD')
            for gg, d in ((g1, .006), (g2, 0)):
                j = gg('jugo'); b = gg('boca'); C.fio(mo.bez(mao, (mao[0] + .06, mao[1] - .01 + d), (j[0] - .08, j[1] + .02 + d), (j[0], j[1] + d), 16), .0055, OURO, .003, OURO_ASP, 1); C.fio(mo.bez((j[0], j[1] + d), (j[0] + .03, j[1]), (b[0] - .04, b[1] - .03), b, 16), .0055, OURO, .003, OURO_ASP, 1)
            pe, ba, ju = g2('peito'), g2('barriga'), g2('jugo'); C.fio(mo.bez(ju, (ju[0] + .05, ju[1] - .06), (pe[0] - .01, pe[1] + .06), pe, 16), .011, OURO, .003, OURO_ASP, 1)
        elif q[0] == 'pe':
            g = q[2]; fig = Fs[str(i)]; V, J = fg.vulto(fig, pg, (0, 0), g.get('gira', 0), 1., seed=60 + i, vista=g.get('vista', 'lado'), dobra=.014, vira=g.get('vira', False)); y = chao - V.y0 * EG - .02 * EG; pt = lambda n: (x + J[n][0] * EG, y + J[n][1] * EG); m = pt('punhoD')
            if g.get('capa'): capa(dict(g, comp=g.get('comp', .17)), pt('pescoco'))
            t = g.get('leva')
            C.por(V, x, y, EG, .044, .007, veste_cores(g))
            if t == 'hidria': C.por(P[i, 0], m[0] + .035, m[1] - .06, EG, .016, .004, {'*': (OURO, 1, OURO_ASP, 1)})
            if t == 'bandeja': C.por(P[i, 0], m[0] + .015, m[1] + .010, EG, .015, .004, {'vaso': ouro_, 'fruta': ('#a8502f', .85, .5)})
            if t == 'lira': C.por(P[i, 0], m[0] + .02, m[1] - .07, EG, .013, .005, {'casco': ('#7a4a2c', .9, .5), 'lira': ouro_})
            if t == 'cajado': C.fio([(m[0] - .02, chao + .005), (m[0] + .012, min(m[1] + .20, .93))], .0085, '#8a5a34', .004, .55, 0)
            if t == 'ramo':
                P0 = mo.bez((m[0] - .01, m[1] - .03), (m[0] + .01, m[1] + .05), (m[0] + .04, m[1] + .12), (m[0] + .03, m[1] + .21), 30); C.fio(P0, .006, '#8a5a34', .003, .55, 0); fo = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.poe(mo.bez((0, 0), (.012, .006), (.03, .008), (.046, .002), 10), *P0[4 + j * 3], (.55 + 1.0 * (j % 2 * 2 - 1))), [.002, .013, .012, .001], (0, 0)), p) for j in range(8)]); F.poe(fo, .005, 'folha', .005, 'soma'); F.pinta(fo, '#5f7a45', .95)
            if g.get('puxa'): xh, yh = g['puxa']; C.fio(mo.bez((xh, yh), (xh + .03, yh - .05), (m[0] - .03, m[1] - .04), m, 16), .0060, OURO, .003, OURO_ASP, 1)
    return C


def cv(passo, seed, pelo='branco', manta=None, crina=None, y=0, **k): return dict(passo=passo, seed=seed, _pelo=pelo, _manta=manta, _y=y, **({'_crina': crina} if crina else {}), **k)
gt = lambda **k: k

CENA_1 = [
    ('carro', .98, cv('canter', 3, 'castanho', crina='#4a3324', pescoco=.10), cv('galope', 4, 'branco', cabeca=-.10), dict(capa='rubro', cor='marfim', cor2='mar', couro='rubro')),
    ('cav', 1.74, cv('solto', 11, 'tordo', None, '#8d8782', y=.02, pescoco=-.10), gt(capa='mar', vento=.7, cor='marfim', veste=['saiaC', 'bata', 'ondulado'], gira=-.10, pose=dict(neck=.0, lean=.22))),
    ('cav', 2.26, cv('galope', 12, 'branco', 'rubro', cabeca=.05), gt(cor='mar', cor2='mar', veste=['saiaC', 'bata', 'galea'], lanca=.62, la=(.30, .30), pose=dict(shRp=-1.0, elR=1.25))),
    ('cav', 2.86, cv('canter', 13, 'baio', crina='#5a3c28', pescoco=.12), gt(capa='rubro', vento=.35, cor='marfim', veste=['saiaC', 'bata', 'chapeu', 'curto'], pose=dict(neck=-.1, lean=-.02))),
    ('cav', 3.42, cv('empina', 14, 'branco', 'mar', pescoco=-.08, cabeca=-.25, cauda=.2), gt(cor='ocre', cor2='marfim', veste=['saiaC', 'bata', 'curto', 'barba'], gira=-.34, pose=dict(shLp=-1.0, elL=.45, shRp=.35, elR=.4))),
    ('cav', 4.06, cv('trote', 15, 'castanho', crina='#3d2a20', cabeca=-.12), gt(capa='ocre', vento=.1, comp=.24, cor='marfim', veste=['saiaC', 'bata', 'louro', 'curto'], lanca=1.15, la=(.34, .22), atras=1, pose=dict(shRp=-.9, elR=1.5))),
    ('cav', 4.60, cv('galope', 17, 'isabel', None, '#f0e6d0', pescoco=.06, cabeca=-.05, cauda=.8), gt(capa='mar', vento=.35, comp=.32, cor='rubro', cor2='marfim', veste=['saiaC', 'bata', 'elmo'], pose=dict(twist=.3, headR=.0, lean=.12, shRp=.6, elR=.5))),
    ('solto', 5.22, cv('passo', 16, 'branco', 'ocre', cabeca=-.05)),
    ('pe', 5.80, gt(faz='walk', t=.30, sp=1.1, cor='rosa', veste=['saiaC', 'bata', 'rabo'], pose=dict(shRp=.65, elR=.35))),
    ('pe', 6.13, gt(faz='walk', t=.62, sp=1.0, fem=1, cor='marfim', cor2='marfim', veste=['saiaL', 'bata', 'coque'], leva='hidria', pose=dict(shRp=-1.15, elR=1.0, shLp=-1.0, elL=1.0))),
    ('pe', 6.52, gt(faz='walk', t=.10, sp=1.0, cor='mar', cor2='marfim', veste=['saiaL', 'bata', 'louro', 'curto'], leva='bandeja', pose=dict(shRp=-1.0, elR=1.05, shLp=-.9, elL=1.1))),
    ('pe', 6.91, gt(faz='walk', t=.85, sp=1.0, fem=1, cor='rubro', cor2='marfim', veste=['saiaL', 'bata', 'trancas'], leva='ramo', pose=dict(shRp=-1.0, elR=1.2))),
    ('pe', 7.28, gt(faz='idle', t=.4, cor='marfim', veste=['toga', 'saiaL', 'curto', 'barba'], cabelo='#cfc6b8', leva='cajado', gira=.02, pose=dict(shRp=-.95, elR=.7))),
    ('pe', 7.61, gt(faz='walk', t=.5, sp=1.0, fem=1, cor='ocre', cor2='marfim', veste=['saiaL', 'bata', 'longo'], leva='ramo', pose=dict(shRp=-.8, elR=1.1, shLp=-.7, elL=1.1))),
]
CENA_2 = [
    ('cav', .67, cv('galope', 21, 'isabel', None, '#efe4cc', cabeca=.10, cauda=.2), gt(capa='mar', vento=.55, cor='marfim', veste=['saiaC', 'bata', 'curto'], pose=dict(shRp=-1.5, elR=.5, lean=.18))),
    ('cav', 1.18, cv('escoice', 22, 'branco', 'rubro', pescoco=.05, cauda=.8), gt(cor='marfim', cor2='rubro', veste=['saiaC', 'bata', 'elmo', 'barba'], lanca=.25, la=(.34, .30), pose=dict(shRp=-.2, elR=1.6))),
    ('cav', 1.71, cv('solto', 23, 'castanho', None, '#3a2a22', y=.03, cabeca=.12), gt(capa='ocre', vento=.8, comp=.32, cor='mar', veste=['saiaC', 'bata', 'ondulado'], gira=-.18, pose=dict(lean=.30, neck=-.15))),
    ('cav', 2.16, cv('canter', 24, 'tordo', 'mar', '#e9e4da', pescoco=.16, cabeca=-.2), gt(cor='rubro', cor2='marfim', veste=['saiaC', 'bata', 'chapeu', 'curto'], pose=dict(lean=-.05, neck=.1))),
    ('cav', 2.66, cv('trote', 29, 'branco', None, '#caa468', pescoco=.10, cabeca=-.16), gt(capa='rubro', vento=.25, comp=.27, cor='marfim', cor2='ocre', veste=['saiaC', 'bata', 'galea'], lanca=1.35, la=(.36, .20), atras=1, pose=dict(shRp=-1.1, elR=1.3))),
    ('carro', 3.98, cv('escoice', 25, 'baio', crina='#5a3c28', cabeca=.06), cv('canter', 26, 'branco', pescoco=.08, cabeca=-.15, cauda=.7), dict(capa='ocre', cor='rubro', cor2='rubro', cor3='mar', couro='mar')),
    ('pe', 4.72, gt(faz='walk', t=.7, sp=1.0, cor='marfim', cor2='mar', veste=['saiaC', 'bata', 'curto'], leva='ramo', pose=dict(shRp=-1.3, elR=.9))),
    ('pe', 5.12, gt(faz='walk', t=.45, sp=1.0, cor='ocre', cor2='marfim', veste=['saiaL', 'bata', 'louro', 'ondulado'], leva='lira', capa='mar', vento=.0, comp=.20, pose=dict(shRp=-.8, elR=1.35, shLp=-.6, elL=1.5))),
    ('pe', 5.54, gt(faz='walk', t=.05, sp=1.0, fem=1, cor='marfim', cor2='mar', veste=['saiaL', 'bata', 'longo'], leva='bandeja', pose=dict(shRp=-1.25, elR=.8, shLp=-1.1, elL=.9))),
    ('pe', 5.94, gt(faz='walk', t=.75, sp=1.1, cor='rubro', veste=['saiaC', 'bata', 'crespo'], leva='hidria', pose=dict(shRp=-.55, elR=1.35, shLp=-.45, elL=1.4))),
    ('solto', 6.60, cv('empina', 28, 'branco', None, cauda=.4, pescoco=-.12, cabeca=-.3)),
    ('pe', 7.24, gt(faz='walk', t=.30, sp=1.4, cor='mar', veste=['saiaC', 'bata', 'curto'], gira=-.10, vira=True, puxa=(6.85, .795), pose=dict(shRp=-1.75, elR=.35, shLp=-1.35, elL=.3, grip=1, gripL=1))),
    ('pe', 7.60, gt(faz='idle', t=.9, cor='rosa', fem=1, cor2='marfim', veste=['saiaL', 'bata', 'coque'], leva='ramo', pose=dict(shRp=-.9, elR=1.3))),
]


def banda(cena, nome):
    def faz(ppm):
        F = Folha(L_FRISO, H_FRISO, 256, 2, seed=30 + len(nome), W=2048, H=int(round(ppm * H_FRISO))); pedra(F, 5, .2); nua = F.c.copy(); g = F.faixa(.050, .952); F.pinta(g, AZUL, .97, .72); F.c *= (1 + ruido(F.ny, F.nx, 60, 7, 3) * .22 * g)[..., None]
        F.perfil([(0, .010), (.012, .016), (.036, .018), (.050, .010), (.050, .0), (.952, 0), (.952, .010), (.966, .012), (.982, .020), (1.0, .020)]); z0 = F.z.copy(); _cavalgada(cena, F, os.path.join(DIR, 'g-' + nome), nua)
        b = 6; dz = F.z - z0; dz = np.abs(dz - np.median(dz[:, 0])); toca = [round(float(dz[:, p].max()) * 1000, 1) for p in (slice(0, b), slice(-b, None))]  # (a hall lays the bands in turn: a figure over an end would be cut in half)
        if max(toca) > .3: raise SystemExit('%s: uma figura passa da ponta da faixa (mm: %s)' % (nome, toca))
        acaba(F, .45, .18); return F.assa()
    return faz


def friso(P): return empilha([('friso', 1.0, banda(CENA_1, 'friso')), ('friso-2', 1.0, banda(CENA_2, 'friso-2'))], 512, L_FRISO, 'friso', P)



# ------------------------------ the floor: pebbles ------------------------------
import mosaico as ms
L_BORDA = 3.69
PEDRAS = dict(noite='#2a2b30', creme='#e6dcc6', mel='#c99a56', barro='#9c4a34', rosa='#c98d74', oliva='#76794c', mar='#46617e', cinza='#8d8a84')


def tapete(F, base): F.c[:] = lin(hexa(PEDRAS[base])); return F


def borda_ondas(ppm):
    F = tapete(Folha(L_BORDA, .30, ppm, 2, W=2048, H=int(round(.30 * ppm)), seed=41), 'noite'); F.pinta(F.faixa(0, .040), PEDRAS['creme']); F.pinta(F.faixa(.052, .068), PEDRAS['barro']); F.pinta(F.faixa(.252, .268), PEDRAS['barro']); F.pinta(F.faixa(.280, .30), PEDRAS['creme'])
    F.pinta(M(F, mo.onda, F.w, .082, .236, 13), PEDRAS['creme']); return pedrinhas(F, .0125, 3)


def pedrinhas(F, passo, seed, em_y=False, **k):
    c = F.c.reshape(F.H, F.ss, F.W, F.ss, 3).mean((1, 3)); g = ms.linhas(F.c[::F.ss, ::F.ss]); return ms.assenta(c, g, F.W / F.w, passo, em_x=F.em_x, em_y=em_y, seed=seed, **k)


def borda_flores(ppm):
    F = tapete(Folha(L_BORDA, .60, ppm, 2, W=2048, H=int(round(.60 * ppm)), seed=42), 'noite'); f = lambda q, cor, k=1: F.pinta(F.mascara(q), PEDRAS[cor], k); G = mo.gavinha(L_BORDA, .034, .566, 6, 9, tipos=('roseta', 'lirio', 'margarida', 'palmeta', 'sino', 'tulipa'), flor_=1.30, cheia=True); de = lambda t: [q for q in G if q[0] == t]
    cores = [('barro', 'creme', 'mel'), ('creme', 'rosa', 'mel'), ('mel', 'creme', 'barro'), ('rosa', 'creme', 'barro'), ('mar', 'creme', 'mel'), ('creme', 'barro', 'mel')]
    for q in de('folha'): f(lambda c, p: c.drawPath(mo.fita(q[1], np.array(q[2]) * 1.25, (0, 0)), p), 'oliva')
    for q in de('caule'): f(lambda c, p: c.drawPath(mo.fita(np.asarray(q[1]) + [.004, -.005], np.maximum(q[2], .010)), p), 'cinza')  # (the stem's own shade, a stone wide)
    for q in de('caule'): f(lambda c, p: c.drawPath(mo.fita(q[1], np.maximum(q[2], .010)), p), 'creme')
    for q in de('bainha'):
        for a, cor, l in ((-.55, 'oliva', 1.0), (.55, 'oliva', 1.0), (0, 'mel', .85)): R = q[4] * l; f(lambda c, p: c.drawPath(mo.fita(mo.poe(mo.bez((0, 0), (R * .3, a * R * .15), (R * .7, a * R * .5), (R, a * R * .9), 16), q[1] - .02 * np.cos(q[3]), q[2] - .02 * np.sin(q[3]), q[3] + a * .35), [.01, R * .30, R * .28, .002], (0, 0)), p), cor)
    for q in de('botao'):
        cor = cores[(q[4] + 2) % 6]
        for j in range(5): a = j * np.pi * .4 + q[4]; f(lambda c, p: mo.disco(c, p, q[1] + q[3] * .60 * np.cos(a), q[2] + q[3] * .60 * np.sin(a), q[3] * .42), cor[0] if cor[0] != 'mar' else 'rosa')
        f(lambda c, p: mo.disco(c, p, q[1], q[2], q[3] * .34), 'mel')
    for q in de('broto'): f(lambda c, p: mo.disco(c, p, q[1], q[2], q[3] * 1.1), 'mel')
    for n, q in enumerate(de('flor')):
        for par in (0, 1, 2): f(lambda c, p: mo.flor(c, p, *q[1:], par), cores[n % 6 if n else 0][par])
    return pedrinhas(F, .0102, 5, vario=.10)


def bordas(P): return empilha([('borda-flores', .60, borda_flores), ('borda-ondas', .30, borda_ondas)], 512, L_BORDA, 'bordas', P, 4)



# ------------------------------ what repeats: the walls, the ceiling, the floor's field ------------------------------
def _lista(P, nome, medida, F, forca=1., **k):
    a = F.assa(forca) if isinstance(F, Folha) else F; P.tile(nome, nome, medida); return a


def ortostato(P):
    """Three tall slabs of grey-blue marble, each cut from another place of the block, a drafted margin round each."""
    w, h = 3.3, 1.1; F = Folha(w, h, 1024 / w, 2, True, False, '#858b95', .22, 51, W=1024, H=512); ny, nx = F.ny, F.nx; x = (np.arange(nx) + .5) / F.px; y = (ny - np.arange(ny) - .5) / F.py; k = (x // 1.1).astype(int); fx = x - k * 1.1
    blocos = [marmore(ny, nx, F.px, cor=c, veio=v, nuvem=n, seed=s, passo=p, forca=.62, larg=.009, inclina=i, torto=.8, asp=.16, nuv=.9, falha=.85, redes=((1., 1.), (.5, .7), (.27, .5), (.15, .3))) for c, v, n, s, p, i in (('#8f959e', '#d2d4d5', '#666d79', 61, .50, 1), ('#868c97', '#cdd0d3', '#5c6471', 62, .58, -1), ('#959ba2', '#dad9d5', '#6c737f', 63, .46, 1))]
    for i, (c, r) in enumerate(blocos): m = k == i; F.c[:, m] = c[:, m]; F.r[:, m] = r[:, m]
    d = np.minimum(np.minimum(fx, 1.1 - fx)[None], np.minimum(y, h - y)[:, None]); F.z += (np.interp(d, [0, .004, .012, .058, .064, .070, .110], [-.010, -.006, 0, 0, -.004, .004, .008])).astype(np.float32); F.c *= np.interp(d, [0, .003, .006], [.35, .6, 1])[..., None]; F.r += np.interp(d, [.05, .066, .09], [.16, .16, 0]) * .6
    F.z += np.array([0, .0016, -.001])[k][None] + ruido(ny, nx, .5 * F.px, 9, 2) * .0022; F.gasta(k_po=.35, k_qu=.12); return _lista(P, 'ortostato', (w, h), F)


def reboco(P):
    """Red stucco drafted like fine masonry, 2.4 × 2.4: four courses, each block its own breath of red, a white-lined draft, the brush in it."""
    L = 2.4; F = Mural(L, L, 1024 / L, VERM, 1, 52, True, True, W=1024, H=1024); ny, nx = F.ny, F.nx; x = (np.arange(nx) + .5) / F.px; y = (ny - np.arange(ny) - .5) / F.py; X, Y = np.meshgrid(x, y); hs = .60; j = (Y // hs).astype(int) % 4; ws = 1.2; xx = (X + (j % 2) * ws / 2) % L; i = (xx // ws).astype(int); fx, fy = xx - i * ws, Y % hs; d = np.minimum(np.minimum(fx, ws - fx), np.minimum(fy, hs - fy))
    r = np.random.default_rng(6); tom = r.uniform(.84, 1.13, (4, 2)); quente = r.uniform(-.05, .05, (4, 2)); p = F.pincel(.05, .75, 1.) * .55 + F.pincel(.07, 0., 1.) * .35; n = ruido(ny, nx, .28 * F.px, 8, 4); cor = lin(hexa(VERM))[None, None] * (tom[j, i] * (1 + p * .16 + n * .22))[..., None]; cor[..., 0] *= 1 + quente[j, i]; F.c = np.clip(cor, 0, 1).astype(np.float32)
    F.z += np.interp(d, [0, .004, .010, .016, .024], [-.0055, -.0055, -.0012, .0, .0012]).astype(np.float32) + (p * .00045 + ruido(ny, nx, .10 * F.px, 11, 4) * .0016).astype(np.float32); fio = np.exp(-((d - .034) / .0032) ** 2) * (.75 + p * .35); F.c += (lin(hexa('#e7d8bd')) - F.c) * np.clip(fio, 0, 1)[..., None] * .82; F.c *= np.interp(d, [0, .005, .010], [.45, .55, 1])[..., None]
    F.alma = np.broadcast_to(lin(hexa('#b9805f')), F.c.shape).astype(np.float32); F.r[:] = .46 + p * .05 + n * .06; F.tempo(.30, .16, .0, .9); F.r = np.clip(F.r, .2, 1); return _lista(P, 'reboco', (L, L), F)


def piso_marmore(P):
    """The aisles' floor: polished slabs of warm white, 0.8 m, a small dark lozenge at every other crossing."""
    L = 2.4; F = lajes(L, L, 1024 / L, 3, 3, [MARMORE, '#e2d8c6', '#eae6dd'], 53, .0018, .10, W=1024, H=1024, veio='#9b958d', nuvem='#d5c9b5', passo=.8, forca=.6, larg=.010, inclina=1); q = F.mascara(lambda c, p: [c.drawPath(mo.via([(x + .095, y), (x, y + .095), (x - .095, y), (x, y - .095)], True), p) for x in (0, .8, 1.6) for y in (0, .8, 1.6)]); c, r = marmore(F.ny, F.nx, F.px, cor='#3f4650', veio='#a9adb2', nuvem='#2d333d', seed=9, passo=.4, forca=.8, asp=.09, larg=.014); F.c = np.where(q[..., None] > .5, c, F.c); F.r = np.where(q > .5, r, F.r)
    e = np.exp(-(F.dist(q, teto=.02) / .0016) ** 2) * (q > .5); F.c *= (1 - e * .6)[..., None]; F.z -= e * .0012; return _lista(P, 'marmore', (L, L), F)


def seixo(P):
    L = .92; ppm = 512 / L; r = np.random.default_rng(3); c = np.broadcast_to(lin(hexa(PEDRAS['noite'])), (512, 512, 3)).copy(); n = ruido(512, 512, 30, 4, 3); c *= (1 + n * .35)[..., None]; claros = r.random((512, 512)) < .00012; c[nd.binary_dilation(claros, iterations=3)] = lin(hexa(PEDRAS['cinza'])); a = ms.assenta(c, np.zeros((512, 512)), ppm, .0135, em_x=True, em_y=True, seed=8, vario=.16, irr=.20, perde=.002); P.tile('seixo', 'seixo', (L, L)); return a


def caixao(P):
    """One coffer, 1.4 × 1.4: two stepped frames with eggs and beads, the deep blue field, a gilded rose of three crowns of leaves."""
    L = 1.4; F = pedra(Folha(L, L, 1024 / L, 2, True, True, seed=54, W=1024, H=1024), 7, .2); y = (np.arange(F.ny) + .5) / F.py; x = (np.arange(F.nx) + .5) / F.px; X, Y = np.meshgrid(x - L / 2, L / 2 - y); d = L / 2 - np.maximum(np.abs(X), np.abs(Y))
    F.z += np.interp(d, [0, .060, .0601, .068, .0681, .118, .1181, .186, .1861, .200, .2001, .270, .2701, .284, .2841], [.02, .02, .012, .012, .004, -.012, -.018, -.018, -.026, -.026, -.030, -.046, -.052, -.052, -.066]).astype(np.float32); q = lambda a, b: ((d >= a) & (d < b)).astype(np.float32)
    F.pinta(q(.1181, .1861), VERM, .93, .65); F.pinta(q(.2841, 9), AZUL, .97, .62); F.pinta(q(.0681, .118), AZUL, .93, .65); F.pinta(q(.2001, .270), AZUL, .93, .65)
    def volta(desenha, a, b, n, *k):
        """A straight run turned four times into a frame, mitred at the corners (n pieces a side)."""
        lado = L - 2 * a
        def f(c, p):
            for i in range(4): c.save(); c.translate(L / 2, L / 2); c.rotate(90 * i); c.translate(-lado / 2, -L / 2 + a); c.clipPath(mo.via([(0, 0), (lado, 0), (lado - (b - a), b - a), (b - a, b - a)], True), skia.ClipOp.kIntersect, True); desenha(c, p, lado, 0, b - a, n, *k); c.restore()
        return F.mascara(f) * (d < b + .001)
    for a, b, n in ((.0681, .118, 30), (.2001, .270, 14)): o, cs, dd = (volta(mo.ovos, a, b, n, t) for t in ('ovo', 'casca', 'dardo')); w = b - a; F.poe(o, w * .30, 'redondo', w * .25, 'soma'); F.poe(cs, w * .22, 'cordao', w * .05, 'soma'); F.poe(dd, w * .18, 'chanfro', w * .05, 'soma'); F.pinta(np.maximum(o, dd), '#efe6d2', .95, .42); ouro(F, cs)
    m = volta(lambda c, p, W, y0, y1, n: mo.meandro(c, p, W, y0 + .010, y1 - .010, n, 0), .1181, .1861, 14); F.poe(m, .007, 'chanfro', .003, 'soma'); ouro(F, m)
    for r_ in (.193, .277): k = 4 * int((L - 2 * r_) / .034); lado = L - 2 * r_; B = F.mascara(lambda c, p: [mo.disco(c, p, L / 2 + sx * (-lado / 2 + (i + .5) * lado * 4 / k) if not v else L / 2 + sx * lado / 2, L / 2 + sx * lado / 2 if not v else L / 2 + sx * (-lado / 2 + (i + .5) * lado * 4 / k), .0085) for i in range(k // 4) for sx in (1, -1) for v in (0, 1)]); F.poe(B, .009, 'redondo', .008, 'soma'); ouro(F, B)
    # the rose: a crown of acanthus, a crown of broad petals, a small one, the heart
    c0 = L / 2; f0 = -.066
    for alto, r_, n, larg, giro, w, jeito in ((.016, .375, 16, .20, .0, .030, 'folha'), (.034, .300, 8, .52, np.pi / 8, .050, 'folha'), (.050, .205, 8, .52, 0, .040, 'folha'), (.062, .115, 8, .55, np.pi / 8, .026, 'folha')):
        def folhas(c, p, so=None):
            for i in range(n):
                if so is not None and i % 2 != so: continue
                a = giro + i * 2 * np.pi / n; t = np.linspace(0, 1, 40); W = r_ * larg * np.sin(np.pi * np.clip(t, 0, 1) ** 1.35) ** .75 + .001; c.drawPath(mo.fita(np.stack([c0 + np.cos(a) * t * r_, c0 + np.sin(a) * t * r_], 1), W, (0, 0)), p)
        for so in (0, 1):
            q_ = F.mascara(lambda c, p: folhas(c, p, so)); rr = np.hypot(X, Y) / r_; h = F.secao(q_, jeito, w) * alto * (.55 + .75 * np.clip(rr, 0, 1) ** 1.5) - np.clip(rr - .82, 0, 1) * alto * 1.6; F.z = np.where(q_ > .5, np.maximum(F.z, f0 + h + alto * .35 + so * .003), F.z); ouro(F, q_)
        v = F.mascara(lambda c, p: [c.drawPath(mo.fita([(c0 + np.cos(a + e) * r_ * .25, c0 + np.sin(a + e) * r_ * .25), (c0 + np.cos(a + e * .35) * r_ * .86, c0 + np.sin(a + e * .35) * r_ * .86)], .006, (1, 1)), p) for i in range(n) for a in (giro + i * 2 * np.pi / n,) for e in ((0,) if n > 8 else (-.16, 0, .16))]); F.cava(v * (np.hypot(X, Y) > r_ * .3), .0045, 'redondo', .003)
    o = F.mascara(lambda c, p: mo.disco(c, p, c0, c0, .046)); F.poe(o, .034, 'redondo', .046, 'max', f0 + .062); ouro(F, o); g = F.mascara(lambda c, p: [mo.disco(c, p, c0 + .030 * np.cos(i * np.pi / 4), c0 + .030 * np.sin(i * np.pi / 4), .009) for i in range(8)]); F.poe(g, .008, 'redondo', .009, 'soma')
    es = F.mascara(lambda c, p: [mo.sol(c, p, c0 + sx * .355, c0 + sy * .355, .050, 8) for sx in (1, -1) for sy in (1, -1)]); F.poe(es, .010, 'chanfro', .010, 'max', f0); ouro(F, es); F.mao(.0003, .03); F.gasta(k_po=.5, k_qu=.15); return _lista(P, 'caixao', (L, L), F)



# ------------------------------ the lion hunt, in pebbles ------------------------------
from afresco import Quadro
TOM = dict(pele=('#ecd3b0', '#d3a077', '#a4674a'), cabelo=('#a8663c', '#7d4630', '#4d2f28'), marfim=('#eee6d4', '#c9bda6', '#8f8a80'), rubro=('#c0654a', '#983f2f', '#632a28'), mar=('#8fa3b2', '#5c7489', '#3a4d61'), ocre=('#dfb873', '#c08a45', '#83592f'), leao=('#e3bd7e', '#c68f4c', '#8a5a33'), juba=('#c07a43', '#8f4c2f', '#57322a'), ouro=('#ead08d', '#cf9f4e', '#8a652f'))


def _vestido(cor, cor2): return {'corpo': TOM['pele'], 'saia': TOM[cor], 'bata': TOM[cor2], 'chapeu': TOM['ocre'], 'elmo': TOM['ouro'], 'galea': TOM['ouro'], **{h: TOM['cabelo'] for h in fg.CABELO}}


def cena_caca(F):
    """Two hunters and a lion: it has risen against the one it saw first; the other comes in from behind it with a spear."""
    Q = Quadro(F); px = F.px; Fs = figuras([dict(id='a', gente='idle', chao=0, t=.2, veste=['saiaC', 'bata', 'ondulado'], pose=dict(hipL=-.62, knL=.75, hipR=.52, knR=.30, lean=-.10, shRp=-2.75, elR=1.05, shLp=-.80, elL=.80, grip=1, gripL=1, twist=-.25, neck=.05)), dict(id='b', gente='idle', chao=0, t=.6, veste=['saiaC', 'bata', 'chapeu', 'curto'], pose=dict(hipL=-.80, knL=.85, hipR=.55, knR=.25, lean=.22, shRp=-2.35, elR=1.35, shLp=-1.30, elL=.25, grip=1, gripL=1, neck=-.05))], os.path.join(DIR, 'g-caca'))
    chao = .60; ea, eb, el = 1.01, 1.01, 1.04
    # the ground: a broken rise of pale rock, tufts on it
    r = np.random.default_rng(4); xs = np.linspace(.22, 2.98, 24); alto = chao + .055 + .035 * np.sin(xs * 5.1 + .6) + r.uniform(-.018, .018, 24); m = F.mascara(lambda c, p: c.drawPath(mo.via(np.vstack([[(.22, .22)], np.stack([xs, alto], 1), [(2.98, .22)]]), True), p)); F.pinta(m, PEDRAS['mel']); 
    for k_, cor in ((.075, '#a57646'), (.17, '#7d5438')): F.pinta(F.mascara(lambda c, p: c.drawPath(mo.via(np.vstack([[(.22, .22)], np.stack([xs, np.maximum(alto - k_ - .035 * np.sin(xs * (6 + 30 * k_) + k_ * 40), .225)], 1), [(2.98, .22)]]), True), p)), cor)
    for x_, y_, k_, t_ in ((.42, .34, .13, 0), (1.05, .40, .16, 1), (1.42, .30, .11, 0), (1.62, .52, .15, 1), (2.12, .33, .15, 1), (2.44, .42, .11, 0), (2.80, .32, .14, 1)):  # (tufts and lilies growing out of it)
        F.pinta(F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.bez((x_, y_), (x_ + a_ * .1 * k_, y_ + k_ * .5), (x_ + a_ * .5 * k_, y_ + k_ * .9), (x_ + a_ * k_, y_ + k_ * (1 - abs(a_) * .35)), 10), [.022, .024, .013], (0, 1)), p) for a_ in (-.95, -.5, 0, .5, .95)]), '#8d9a6a')
        if t_: F.pinta(F.mascara(lambda c, p: [mo.disco(c, p, x_ + a_ * k_, y_ + k_ * (1.06 - abs(a_) * .35), .021) for a_ in (-.95, 0, .95)]), PEDRAS['creme'])
    def cinto(V, J, x, y, e, cor):
        """A girdle at the waist, as wide as the cloth is there, its knot falling."""
        yy = J['quadril'][1] + .115; l = int(V.m.shape[0] - (yy - V.y0) * V.px); pano_ = sum(M for t, M in V.tags.items() if t in ('bata', 'saia')) > 0; q = np.nonzero(pano_[l])[0]; a, b = (V.x0 + q[0] / V.px) * e + x, (V.x0 + q[-1] / V.px) * e + x; Y = y + yy * e; Q.traco(mo.curva([(a, Y + .006), ((a + b) / 2, Y - .014), (b, Y + .010)], 8), .034, cor, (0, 0)); m_x = a + (b - a) * .62
        for d in (-.016, .020): Q.traco(mo.curva([(m_x, Y - .012), (m_x + d, Y - .07), (m_x + d * 1.6, Y - .13)], 6), .016, cor)
    V, J = fg.vulto(Fs['a'], px * ea, (0, 0), .10, 1., dobra=.016, seed=3, vista='tres', sub=2); y = chao - V.y0 * ea - .01; x = .80; p = lambda n, J=J, x=x, y=y, e=ea, s=1: np.array([x + s * J[n][0] * e, y + J[n][1] * e]); o = p('pescoco')
    m_ = lambda a: [o + np.array(q) for q in a]; K = fg.panejado(px, m_([(.03, .04), (-.12, .06), (-.27, -.02), (-.44, .05), (-.53, .16)]), m_([(-.02, -.12), (-.13, -.24), (-.28, -.40), (-.42, -.42), (-.60, -.34)]), 4.4, .10, 5, fecha=.35, ponta=.10); Q.por(K, 0, 0, 1, {'*': TOM['rubro']}, macio=.007)
    h = p('punhoD'); d = np.array([.62, .78]); Q.traco([h - d * .03, h + d * .20, h + d * .46], [.034, .040, .010], '#cfd3d2'); Q.traco([h - d * .11, h - d * .01], .030, '#8a652f')
    Q.por(V, x, y, ea, _vestido('marfim', 'marfim'), macio=.009); cinto(V, J, x, y, ea, '#983f2f'); Q.rosto(J, x, y, ea); u = np.array([d[1], -d[0]]); Q.traco([h - u * .06 + d * .03, h + u * .06 + d * .03], .026, '#cf9f4e')
    B = fg.felino('salto', boca=1., olha=-.12, seed=4, ergue=33); L_olho = next(t[1] for t in B.p if t[6] == 'olho'); L = fg.molda(B, px * el); lx, ly = 1.98, chao - .02; 
    Q.por(L, lx, ly, el, {'juba': TOM['juba'], 'dente': '#f1ead8', 'garra': '#efe6d0', 'lingua': '#a84a38', 'olho': ('#f3dca0', '#d9a23c', '#d9a23c'), 'nariz': '#4a2c26', '*': TOM['leao']}, vira=True, macio=.006, dentro=1.15, linha='#4a2a24', larg=.010)
    V, J = fg.vulto(Fs['b'], px * eb, (0, 0), -.06, 1., dobra=.016, seed=8, sub=2, vista='tres', vira=True); y = chao - V.y0 * eb - .02; x = 2.50; p = lambda n: np.array([x + J[n][0] * eb, y + J[n][1] * eb]); o = p('pescoco'); K = fg.panejado(px, m_ and [o + np.array(q) for q in [(-.03, .03), (.10, .07), (.22, .04), (.33, .14)]], [o + np.array(q) for q in [(.02, -.12), (.12, -.22), (.24, -.36), (.40, -.30)]], 4.4, .09, 9, fecha=.35, ponta=.10); Q.por(K, 0, 0, 1, {'*': TOM['mar']}, macio=.007)
    h = p('punhoD'); d = np.array([-.965, -.262]); ini, fim = h - d * .42, h + d * .74; Q.por(V, x, y, eb, _vestido('mar', 'marfim'), macio=.009); cinto(V, J, x, y, eb, '#c08a45'); Q.rosto(J, x, y, eb); Q.traco([ini, fim], .017, '#dfb873'); Q.traco([fim - d * .02, fim + d * .06, fim + d * .17], [.016, .044, .004], '#cfd3d2')
    m = F.mascara(lambda c, q: mo.disco(c, q, h[0], h[1], .030)); F.pinta(m, TOM['pele'][1]); Q.fio = np.maximum(Q.fio * (m < .5), (nd.binary_dilation(m > .5) & (m < .5)))  # (the fist closed over the shaft)
    ex, ey = lx - L_olho[0] * el, ly + L_olho[1] * el; Q.traco([(ex + .030, ey + .004), (ex + .012, ey + .018), (ex - .012, ey + .012), (ex - .030, ey - .012)], .010, '#3a2622'); return Q


def emblema(P, so_desenho=False, lado=2048):
    L = 3.2; F = tapete(Folha(L, L, lado / L, 1, False, False, W=lado, H=lado, seed=61), 'noite'); Q = cena_caca(F)
    # its own frame: a line, a braid in three strands' width, a line
    d = np.minimum.outer(np.minimum(np.arange(F.ny) + .5, F.ny - np.arange(F.ny) - .5) / F.py, np.minimum(np.arange(F.nx) + .5, F.nx - np.arange(F.nx) - .5) / F.px); F.c[d < .205] = lin(hexa(PEDRAS['noite'])); Q.fio[d < .205] = 0
    for a, b, c in ((0, .026, 'creme'), (.180, .205, 'creme'), (.036, .050, 'barro'), (.156, .170, 'barro')): F.c[(d >= a) & (d < b)] = lin(hexa(PEDRAS[c]))
    n = 14; u = (L - .206) / n
    def lado_(c, p, k):
        for i in range(4):
            c.save(); c.translate(L / 2, L / 2); c.rotate(90 * i); c.translate(-L / 2, -L / 2 + .103)
            for j in range(n):
                if j % 2 == k: c.drawPath(mo.fita(mo.espiral(.103 + j * u + u * .5, 0, .040, .010, np.pi, 1.4 * (1 if j % 2 else -1), 40), [.016, .014, .010]), p); c.drawPath(mo.fita(mo.bez((.103 + j * u - u * .30, 0), (.103 + j * u, .055), (.103 + j * u, -.055), (.103 + j * u + u * .30, 0), 16), .014), p)
            c.restore()
    for k, c in ((0, 'creme'), (1, 'mel')): F.pinta(F.mascara(lambda cc, p: lado_(cc, p, k)), PEDRAS[c])
    if so_desenho: a = srgb(np.clip(F.c, 0, 1)); return a, np.dstack([a[..., 0] * 0, a[..., 0] * 0, a[..., 0] * 0 + 1]), np.dstack([a[..., 0] * 0 + 1, a[..., 0] * 0 + .6, a[..., 0] * 0])
    P.mural('emblema', 'emblema', (0, 0, 1, 1), (L, L)); return ms.assenta(F.c, np.maximum(Q.fio, ms.linhas(F.c, .07)) > .5, F.px, .0112, seed=11, vario=.07, media=.25, irr=.18, junta=.0013, perde=.0012)



# ------------------------------ the panel behind the throne: two griffins before a palm ------------------------------
GRIFO = {'pescoco': ('#f0e4c8', '#d9b98a', '#9d7a55'), 'escama': ('#f6ecd6', '#c9a06a', '#8a5f3f'), 'corpo': ('#f3e9d3', '#d8c09a', '#98805f'), 'perna': ('#f3e9d3', '#d8c09a', '#98805f'), 'juba': ('#b5583f', '#8a3a2a', '#5a2620'), 'crista': ('#c96a4c', '#9a3f2e', '#642821'), 'bico': ('#f0c674', '#d39a45', '#8a5c2c'), 'garra': '#4a3326', 'olho': '#2a1d1a', 'lingua': '#a03c2e',
    'asa-braco': ('#e9c47c', '#c8954a', '#8a5f33'), 'asa-c': ('#c96a4c', '#a34632', '#6e2c24'), 'asa-d': ('#f3ead6', '#d9c6a4', '#9a8668'), 'asa-p0': ('#f1e8d6', '#cfc0a4', '#8f826e'), 'asa-p1': ('#8fb0c8', '#5d86a8', '#3a5a7c'), 'asa-p2': ('#e6bf78', '#c79048', '#8a5f33'), 'aza-braco': ('#a88a5c', '#8a6a42', '#5f462e'), 'aza-c': ('#8f4a3a', '#743629', '#4e241e'), 'aza-d': ('#a89a84', '#8a7a62', '#64563f'), 'aza-p0': ('#a89c88', '#877a66', '#5f5546'), 'aza-p1': ('#5d7a94', '#46627e', '#2f4660'), 'aza-p2': ('#a8854c', '#8a6636', '#5f4526')}


def _palma(F, Q, x, y0, y1, copa=.92):
    """The palm: a trunk of scales between two volutes, a crown of long leaves that rise and fall, the fruit under it."""
    f = lambda pts, w, cor, k=(1, 1): Q.traco(pts, w, cor, k); r = np.random.default_rng(12); n = 15; h = (y1 - y0) / n
    # (the leaves behind, then those in front)
    def folha(ang, L, cor, claro, cai):
        t = np.linspace(0, 1, 26); a = ang - cai * np.sign(np.cos(ang) + 1e-6) * t ** 1.5; P = np.stack([x + np.concatenate([[0], np.cumsum(np.cos(a[:-1]))]) * L / 25, y1 + np.concatenate([[0], np.cumsum(np.sin(a[:-1]))]) * L / 25], 1)
        m = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.poe(mo.bez((0, 0), (l * .35, s * l * .06), (l * .7, s * l * .05), (l, -s * l * .10), 8), P[j][0], P[j][1], a[j] + s * (.95 - .45 * j / 26)), [.006, .020, .015, .001], (0, 0)), p) for j in range(3, 26) for s in (1, -1) for l in (L * .24 * np.sin(np.pi * (j / 27) ** .8) ** .7 + .02,)]); F.chapa(m, cor, 1.0, vario=.3); F.chapa(m * F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.poe(mo.bez((0, 0), (l * .35, s * l * .06), (l * .7, s * l * .05), (l, -s * l * .10), 8), P[j][0], P[j][1], a[j] + s * (.95 - .45 * j / 26)), [.001, .006, .005, .001], (0, 0)), p) for j in range(3, 26) for s in (1,) for l in (L * .22 * np.sin(np.pi * (j / 27) ** .8) ** .7 + .02,)]), claro, 1.0); F.chapa(F.mascara(lambda c, p: c.drawPath(mo.fita(P, [.018, .012, .004]), p)), claro, 0)
    for a, L, c in ((2.95, .86, .75), (.19, .86, .75), (2.55, .92, .8), (.59, .92, .8), (2.05, .90, .55), (1.09, .90, .55), (1.57, .84, .02)): folha(a, L * copa, '#3f5a3c', '#6f8554', c)
    for a, L, c in ((3.25, .66, .6), (-.11, .66, .6), (2.75, .86, .95), (.39, .86, .95), (2.30, .88, .75), (.84, .88, .75), (1.80, .82, .35), (1.34, .82, .35)): folha(a, L * copa, '#5f7a46', '#a8b070', c)
    for s in (1, -1):  # (the dates)
        for k in range(17): u, v = r.uniform(-1, 1), r.uniform(0, 1); d = F.mascara(lambda c, p: mo.oval(c, p, x + s * (.135 + u * .045 * (1 - v * .6)), y1 - .03 - v * .20, .017, .024)); F.chapa(d, ('#b5583f', '#c98a3c', '#8a3a2a')[k % 3], 0); Q.fio = np.maximum(Q.fio, d)
    for i in range(n):
        yy = y0 + i * h; w = .115 - .035 * i / n; m = F.mascara(lambda c, p: c.drawPath(mo.via([(x - w * .72, yy - h * .1), (x + w * .72, yy - h * .1), (x + w, yy + h * .95), (x, yy + h * 1.25), (x - w, yy + h * .95)], True), p)); F.chapa(m, ('#c79048', '#b27c3c')[i % 2], 0); F.sombra(m, '#6e4526', .7, .03); q = F.mascara(lambda c, p: c.drawPath(mo.fita([(x - w, yy + h * .95), (x, yy + h * 1.25), (x + w, yy + h * .95)], .009), p)); F.pinta(q, OURO, .95, OURO_ASP, 1)
    for s in (1, -1):
        E = mo.espiral(x + s * .19, y0 + .02, .085, .018, np.pi if s > 0 else 0, -s * 1.5, 70); m = F.mascara(lambda c, p: c.drawPath(mo.fita(np.vstack([[(x + s * .05, y0 + .16)], E]), [.040, .036, .020]), p)); F.chapa(m, '#c79048', 0); F.sombra(m, '#6e4526', .5, .012)


def painel(P, lado=2048):
    """Painted on fine plaster: a deep blue ground, two griffins seated either side of a palm, each with a paw on its root; their wings banded in three colours, gold in the lines."""
    w, h = 3.0, 3.4; F = Mural(w, h, lado / w, AZUL, 1, 71, W=lado, H=lado); F.alma = np.broadcast_to(lin(hexa('#8d8a80')), F.c.shape).astype(np.float32); Q = Quadro(F); cheio = np.ones_like(F.z); F.chapa(cheio, AZUL, 0, vario=.30, passo=.06); F.chapa(cheio, '#2b5286', .8, cobre=.35, passo=.05); y = np.linspace(h, 0, F.ny)[:, None]; F.c *= np.clip(.78 + .30 * np.exp(-((y - 2.0) / 1.1) ** 2), 0, 1.1)[..., None]
    ou = lambda m, k=1.: F.pinta(m, OURO, k, OURO_ASP, 1)
    # the ground they sit on: a red band with a run of buds and palmettes
    b0, b1 = .20, .46; F.chapa(F.faixa(b0, b1), VERM, 0, vario=.2); n = 10; u = (w - .4) / n
    for par, cor in ((0, '#efe2c8'), (1, '#e0b878')): F.chapa(F.mascara(lambda c, p: [mo.palmeta(c, p, .2 + (i + .5) * u, b0 + .052, .165, 7, 0, 2.3, 1., .19, par) if i % 2 == 0 else mo.lotus(c, p, .2 + (i + .5) * u, b0 + .040, .165, 0, par) for i in range(n)]), cor, .8)
    ou(F.mascara(lambda c, p: [mo.palmeta(c, p, .2 + (i + .5) * u, b0 + .052, .165, 7, 0, 2.3, 1., .19, 2) for i in range(0, n, 2)])); ou(np.maximum(F.faixa(b0 - .002, b0 + .014), F.faixa(b1 - .014, b1 + .004)))
    _palma(F, Q, w / 2, b1 + .03, 1.78, 1.02)
    pose = dict(ergue=44, pf=((44, 96, 100, 128), (-40, -2, 4, 80)), ph=((96, -52, 78, 88), (90, -56, 74, 88))); e = .735
    for vira, xg, sd in ((False, .80, 3), (True, w - .80, 5)):
        G = fg.molda(fg.felino(pose, 'grifo', 'alta', boca=.45, olha=.02 if not vira else -.03, seed=sd, cauda=1), F.px * e); pes = G.y0 + (G.m.shape[0] - 1 - np.nonzero(G.m.any(1))[0][-1]) / G.px; yg = b1 + .004 - pes * e  # (seated on the band by the lowest of its paws)
        Q.por(G, xg, yg, e, GRIFO, linha='#2a1a18', larg=.0095, macio=.006, mistura=.16, traco=.26, degraus=(.34, .66), vira=vira, dentro=1.05)
        pe = {k: (v[:, ::-1] if vira else v) for k, v in G.tags.items()}; H, W = G.h.shape; x0 = -(G.x0 + W / G.px) if vira else G.x0; ix, iy = int(round((xg + x0 * e) * F.px)), F.ny - int(round((yg + G.y0 * e) * F.py)) - H
        for t in ('crista', 'bico', 'asa-braco'):  # (leaf of gold along what the light would touch)
            if t in pe:
                M_ = np.zeros_like(F.z); j0, j1, i0, i1 = max(0, -iy), min(H, F.ny - iy), max(0, -ix), min(W, F.nx - ix); M_[iy + j0:iy + j1, ix + i0:ix + i1] = pe[t][j0:j1, i0:i1]; b = M_ * (1 - borra(M_, .008 * F.px, False, False)) * 2.2 if t != 'bico' else M_; ou(np.clip(b, 0, 1) * (np.clip(.72 + F.pincel(.02, .8) * .6, 0, 1)))
    # a garland hung in two swags above, stars of leaf in the field
    for x0, x1 in ((.21, 1.5), (1.5, 2.79)):
        for parte, cor in ((0, '#4f6b40'), (1, '#86975a'), (2, '#c98a3c'), (3, '#b5583f')): m = F.mascara(lambda c, p: mo.guirlanda(c, p, x0, x1, 3.16, .27, .12, parte, np.random.default_rng(5))); F.chapa(m, cor, .9, vario=.3); F.sombra(m, '#26331f' if parte < 2 else '#6a2f20', .6, .008)
    for x_, y_, R in ((.46, 2.52, .075), (2.54, 2.52, .075), (.33, 2.17, .050), (2.67, 2.17, .050), (1.5, 2.88, .080)):
        for par, cor in ((0, '#efe2c8'), (1, '#c0654a')): F.chapa(F.mascara(lambda c, p: mo.roseta(c, p, x_, y_, R, 8, .2, par)), cor, .5)
        ou(F.mascara(lambda c, p: mo.roseta(c, p, x_, y_, R, 8, .2, 2)))
    # the frame: gold, a red band with a running spiral, gold and beads
    d = np.minimum.outer(np.minimum(np.arange(F.ny) + .5, F.ny - np.arange(F.ny) - .5) / F.py, np.minimum(np.arange(F.nx) + .5, F.nx - np.arange(F.nx) - .5) / F.px); faixa_ = lambda a, b: ((d >= a) & (d < b)).astype(np.float32); F.chapa(faixa_(0, .19), VERM, .8, vario=.22)
    def volta(desenha):
        def f(c, p):
            for i in range(4): L = w if i % 2 == 0 else h; c.save(); c.translate(w / 2, h / 2); c.rotate(90 * i); c.translate(-L / 2, -(h if i % 2 == 0 else w) / 2); c.clipPath(mo.via([(0, 0), (L, 0), (L - .2, .2), (.2, .2)], True), skia.ClipOp.kIntersect, True); desenha(c, p, L); c.restore()
        return F.mascara(f)
    F.chapa(volta(lambda c, p, L: mo.espirais(c, p, L, .052, .142, int(round(L / .165)))), '#f0e6d0', .4); ou(np.maximum(faixa_(.010, .028), faixa_(.164, .186))); ou(volta(lambda c, p, L: [mo.disco(c, p, (j + .5) * L / int(L / .05), .040, .0075) for j in range(int(L / .05))])); q = faixa_(.028, .030) + faixa_(.162, .164) + faixa_(.186, .189); F.c *= (1 - q * .7)[..., None]
    F.tempo(.55, .30, .10, .8); F.r = np.where(F.m > .5, OURO_ASP + .08, np.clip(F.r, .45, 1)); P.mural('painel-trono', 'painel-trono', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012))


FAZ = dict(faixas=faixas, friso=friso, bordas=bordas, ortostato=ortostato, reboco=reboco, marmore=piso_marmore, seixo=seixo, caixao=caixao, emblema=emblema, painel=painel, desenho=lambda P: emblema(P, True))

# how each picture is kept: drawn full size on the machine, then the side the hall asks for (planos/vitrine.md §3: 256 px a metre at the eye's height, 512 for the emblem and the throne)
# colour, relief and ORM each as (WebP quality, how many times its fine grain is thinned first): beside the originals, lit, no eye told them apart, at a quarter of the JPEG's weight (T-2418)
GUARDA = dict(faixas=dict(heroi=1, a=(66, 1), n=(42, 1), o=(32, 1)), friso=dict(heroi=1, a=(78, 1), n=(55, 1), o=(45, 1)), bordas=dict(a=(48, 1), n=(38, 1.8), o=(30, 1.8)), ortostato=dict(a=(88, 1), n=(86, 1), o=(78, 1)), reboco=dict(a=(84, 1), n=(78, 1), o=(70, 1)), marmore=dict(a=(88, 1), n=(86, 1), o=(78, 1)), caixao=dict(a=(74, 1), n=(45, 1), o=(36, 1)), seixo=dict(a=(60, 1), n=(35, 1.8), o=(28, 1.8)),
    emblema=dict(heroi=1, a=(46, 1), n=(26, 1.8), o=(18, 1.8)), painel=dict(set='painel-trono', heroi=1, a=(76, 1), n=(55, 1), o=(50, 1)))


def guarda(P, nome):
    """One picture and its names into the pack, from what was kept in DIR."""
    z = np.load(os.path.join(DIR, nome + '.npz')); k = GUARDA[nome]; s = k.get('set', nome); h, w = z['a'].shape[:2]; fig_ = dict(a=z['a'], n=np.uint8(np.round((z['n'].astype(np.float32) / 127 * .5 + .5) * 255)), o=z['o']); t = dict(w=w, h=h)
    for c, im in fig_.items():
        q, fino = k[c]; im = Image.fromarray(im); im = im if fino == 1 else im.resize((int(w / fino), int(h / fino)), Image.LANCZOS).resize((w, h), Image.BICUBIC); t[c] = _uri(im, 'webp', q)
    if k.get('heroi'): t['heroi'] = 1
    P.d['tex'][s] = t; print('%-13s %4d x %-4d  cor %4.0f  relevo %4.0f  orm %4.0f KB' % (s, w, h, *(len(t[c]) * .75 / 1024 for c in 'ano')))
    for tipo, d in json.load(open(os.path.join(DIR, nome + '.json'))).items(): P.d[tipo].update(d)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); todos = [k for k in FAZ if k != 'desenho']; leva = '--grava' in sys.argv or '--pesa' in sys.argv
    for nome in args or ([k for k in todos if not os.path.exists(os.path.join(DIR, k + '.json'))] if leva else todos):
        t = time.time(); P = Pacote('grego'); a = FAZ[nome](P); np.savez(os.path.join(DIR, nome + '.npz'), a=np.uint8(np.clip(a[0], 0, 1) * 255 + .5), n=np.int8(np.round(a[1] * 127)), o=np.uint8(np.clip(a[2], 0, 1) * 255 + .5)); json.dump({k: P.d[k] for k in ('trims', 'tiles', 'murais')}, open(os.path.join(DIR, nome + '.json'), 'w')); ver(a, os.path.join(DIR, nome + '.png')); print('%s: %s, %.1f s' % (nome, a[0].shape, time.time() - t))
    if leva:
        P = Pacote('grego')
        for nome in todos: guarda(P, nome)
        P.grava(sufixo='-2', pasta=None if '--grava' in sys.argv else DIR)
