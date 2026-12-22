# grego_plano: the flat art of the Greek hall — «o marfim e o mar» (planos/vitrine.md §9): the mouldings, the frieze of the
# cavalcade, the coffers, the pebble floor with the lion hunt, the painted griffins, the marbles.
#   VENV/bin/python arte/nobre/povos/grego_plano.py [what …] [--ver DIR] [--grava]
# what: faixas bordas friso caixao ortostato reboco marmore seixo emblema painel (all of them by default). Each is made, kept in
# DIR (or the scratch folder of the machine) as numbers and as an honest look at it, and --grava writes js/nobre-grego-2.js.
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
from relevo import *
import motivos as mo
from afresco import marmore, veios, lajes, Mural
from pacote import Pacote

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


FAZ = dict(faixas=faixas)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); P = Pacote('grego')
    for nome in args or list(FAZ):
        t = time.time(); a = FAZ[nome](P); np.savez(os.path.join(DIR, nome + '.npz'), a=np.uint8(a[0] * 255 + .5), n=np.int8(np.round(a[1] * 127)), o=np.uint8(a[2] * 255 + .5)); ver(a, os.path.join(DIR, nome + '.png')); print('%s: %s, %.1f s' % (nome, a[0].shape, time.time() - t))
