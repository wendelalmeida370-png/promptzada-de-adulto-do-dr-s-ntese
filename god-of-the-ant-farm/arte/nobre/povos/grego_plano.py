# grego_plano: the flat art of the Greek hall — «o marfim e o mar» (planos/vitrine.md §9): the mouldings, the frieze of the
# cavalcade, the coffers, the pebble floor with the lion hunt, the painted griffins, the marbles.
#   VENV/bin/python arte/nobre/povos/grego_plano.py [what …] [--pesa | --grava]
# what: faixas friso bordas ortostato reboco marmore seixo caixao emblema painel (all of them by default; `desenho`: the hunt before
# its pebbles). Each is made and kept in $NOBRE_RASCUNHO (or the machine's own scratch folder) as numbers and as a lit look at it;
# (oficina.banca) --grava makes what is still missing there and writes js/nobre-grego-2.js; --pesa writes it beside them, only to weigh it.
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
from relevo import *
import skia
from scipy import ndimage as nd
import motivos as mo
from afresco import marmore, veios, lajes, Mural
from oficina import Oficina, M, folhagem, camadas, volta
from pacote import Pacote

MARMORE, AZUL, VERM, OURO, ESCURO, CREME = '#e9e3d8', '#1c3d72', '#8f3a28', '#f0c674', '#2b2b2e', '#e4dac4'
CEU = '#5688c2'  # (the ceiling's blue, seen from under it in a hall's half light: the walls' own blue read black there)
OURO_ASP, L_FAIXA = .33, 5.4


of = Oficina('grego', MARMORE, '#9a958e', '#ddd3c2', AZUL, OURO, OURO_ASP, L_FAIXA); DIR = of.dir; pedra, tira, ouro, contas, ovo_dardo, acaba, empilha = of.pedra, of.tira, of.ouro, of.contas, of.ovo_dardo, of.acaba, of.empilha


# ------------------------------ the mouldings ------------------------------
def rodape(ppm):
    F = tira(.24, 11, ppm); y = .165; t = .036  # (a plinth, a torus of bay leaves bound with ribbons, two fillets)
    F.perfil([(0, 0), (.118, 0), (.118, -.006), (.126, -.006)] + [(y + t * np.sin(a), -.010 + .030 * np.cos(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 24)] + [(.205, -.010), (.205, -.004), (.218, -.004), (.218, -.014), (.24, -.022)])
    c, r = marmore(F.ny, F.nx, F.px, cor='#4a4e57', veio='#b9bcc0', nuvem='#3a3d46', seed=21, passo=.5, forca=.75, asp=.30, larg=.012, inclina=0); g = F.faixa(0, .119); F.c = np.where(g[..., None] > .5, c, F.c); F.r = np.where(g > .5, r, F.r)
    f, q = of.grinalda(F, y, 2 * t, 6); ouro(F, q); return F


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


def faixas(P):
    G = lambda f: lambda ppm: acaba(f(ppm)); return empilha([('cornija', .42, G(cornija)), ('denticulo', .30, G(denticulo)), ('arquitrave', .50, G(arquitrave)), ('meandro', .32, G(meandro)), ('batente', .30, G(batente)), ('moldura', .16, G(moldura)), ('ovos', .12, G(ovos)), ('degrau', .15, G(degrau)), ('rodape', .24, G(rodape))], 1024, L_FAIXA, 'faixas', P)


# ------------------------------ the frieze: the cavalcade ------------------------------
from cortejo import cortejo, cavalo, gente, T_, P_, M_, K_
L_FRISO = 8.0


CENA_1 = [
    ('carro', .98, cavalo('canter', 3, 'castanho', crina='#4a3324', pescoco=.10), cavalo('galope', 4, 'branco', cabeca=-.10), dict(capa='rubro', cor='marfim', couro='rubro')),
    ('cav', 1.74, cavalo('solto', 11, 'tordo', None, '#8d8782', y=.02, pescoco=-.10), gente(capa='mar', vento=.7, cor='marfim', cab=dict(cabelo='curto'), pelo='louro', gira=-.10, pose=dict(neck=.0, lean=.22))),
    ('cav', 2.26, cavalo('galope', 12, 'branco', 'rubro', cabeca=.05), gente(cor='mar', cab=dict(elmo=True), lanca=.62, la=(.32, .24), pose=dict(shRp=-1.0, elR=1.25))),
    ('cav', 2.86, cavalo('canter', 13, 'baio', crina='#5a3c28', pescoco=.12), gente(capa='rubro', vento=.35, cor='marfim', cab=dict(chapeu=True), pose=dict(neck=-.1, lean=-.02))),
    ('cav', 3.42, cavalo('empina', 14, 'branco', 'mar', pescoco=-.08, cabeca=-.25, cauda=.2), gente(cor='ocre', cab=dict(barba=.4, fita=1), pelo='preto', gira=-.34, pose=dict(shLp=-1.0, elL=.45, shRp=.35, elR=.4))),
    ('cav', 4.06, cavalo('trote', 15, 'castanho', crina='#3d2a20', cabeca=-.12), gente(capa='ocre', vento=.1, comp=.24, cor='marfim', cab=dict(cabelo='crespo', fita='louro'), lanca=1.15, la=(.36, .14), atras=1, pose=dict(shRp=-.9, elR=1.5))),
    ('cav', 4.60, cavalo('galope', 17, 'isabel', None, '#f0e6d0', pescoco=.06, cabeca=-.05, cauda=.8), gente(capa='mar', vento=.35, comp=.32, cor='rubro', cab=dict(elmo=True, barba=.2), penacho='mar', pose=dict(twist=.3, headR=.0, lean=.12, shRp=.6, elR=.5))),
    ('solto', 5.22, cavalo('passo', 16, 'branco', 'ocre', cabeca=-.05)),
    # (on foot: a groom looks back at his horse; a woman with a jar on her head, one with fruit, a child at her side; an old man and a veiled woman talking)
    ('pe', 5.83, gente(vira=True, veste=[T_(ate=.50)], cor='mar', cab=dict(cabelo='crespo'), pelo='preto', pose=dict(shRp=-1.15, elR=.55, shLp=-.2, elL=.9, hipL=-.18, hipR=.22, knR=.25, grip=1), puxa=(5.60, .565))),
    ('pe', 6.18, gente(e=.86, faz='walk', t=.62, sp=1.0, fem=1, veste=[P_(seed=3)], cor='marfim', cor2='rosa', cab=dict(cabelo='coque', fita=1), leva='cabeca', na='D', pose=dict(shRp=-2.75, elR=.75, shLp=.10, elL=.15, hipL=.20, hipR=-.32, knL=.30, knR=.22))),
    ('pe', 6.56, gente(faz='walk', t=.1, sp=1.0, fem=1, veste=[P_(seed=8, dobrado=.42), M_(ponta=False, ombro=False, seed=4)], cor='rubro', cor2='rubro', cor3='marfim', cab=dict(cabelo='preso'), pelo='louro', leva='bandeja', na='E', pose=dict(shRp=-.75, elR=1.15, shLp=-.85, elL=1.05, hipL=-.32, hipR=.20, knL=.35, knR=.25))),
    ('pe', 6.85, gente(e=.66, veste=[T_(ate=.60)], cor='ocre', cab=dict(cabelo='curto', crianca=True), pelo='louro', leva='ramo', acena=.12, pose=dict(shRp=-1.0, elR=1.1, shLp=-.3, hipL=-.25, hipR=.20, knR=.2, grip=1))),
    ('pe', 7.17, gente(veste=[T_(ate=.93, seed=6), M_(seed=6)], cor='marfim', cor3='mar', cab=dict(cabelo='curto', barba=1.1, fita=1), pelo='cinza', leva='cajado', pose=dict(shRp=-1.0, elR=.65, shLp=-.25, elL=1.25, hipR=-.10, knR=.22, lean=.10, neck=.08, grip=1))),
    ('pe', 7.60, gente(fem=1, vira=True, veste=[P_(seed=12, manga=.5), M_(seed=13, ponta=False)], cor='marfim', cor2='marfim', cor3='ocre', cab=dict(cabelo='coque', veu=True), veu='rosa', pose=dict(shRp=-.55, elR=1.55, shLp=-.25, elL=.8, hipL=-.12, knL=.28))),
]
CENA_2 = [
    ('cav', .67, cavalo('galope', 21, 'isabel', None, '#efe4cc', cabeca=.10, cauda=.2), gente(capa='mar', vento=.55, cor='marfim', cab=dict(cabelo='curto', fita=1), pose=dict(shRp=-1.5, elR=.5, lean=.18))),
    ('cav', 1.18, cavalo('escoice', 22, 'branco', 'rubro', pescoco=.05, cauda=.8), gente(cor='mar', cab=dict(elmo=True, barba=.5), pelo='preto', lanca=.25, la=(.34, .30), pose=dict(shRp=-.2, elR=1.6))),
    ('cav', 1.71, cavalo('solto', 23, 'castanho', None, '#3a2a22', y=.03, cabeca=.12), gente(capa='ocre', vento=.8, comp=.32, cor='marfim', cab=dict(cabelo='curto'), pelo='louro', gira=-.18, pose=dict(lean=.30, neck=-.15))),
    ('cav', 2.16, cavalo('canter', 24, 'tordo', 'mar', '#e9e4da', pescoco=.16, cabeca=-.2), gente(cor='rubro', cab=dict(chapeu=True, barba=.3), pose=dict(lean=-.05, neck=.1))),
    ('cav', 2.66, cavalo('trote', 29, 'branco', None, '#caa468', pescoco=.10, cabeca=-.16), gente(capa='rubro', vento=.25, comp=.27, cor='marfim', cab=dict(elmo=True), lanca=1.35, la=(.38, .12), atras=1, pose=dict(shRp=-1.1, elR=1.3))),
    ('carro', 3.98, cavalo('escoice', 25, 'baio', crina='#5a3c28', cabeca=.06), cavalo('canter', 26, 'branco', pescoco=.08, cabeca=-.15, cauda=.7), dict(capa='ocre', cor='rubro', cor3='mar', couro='mar')),
    # (a herald runs with a branch; a lyre player in his mantle; a woman turned to him with fruit; one bows over his jar; a groom holds the horse that rears, a boy steps back from it)
    ('pe', 4.68, gente(faz='walk', t=.7, sp=1.0, veste=[T_(ate=.46), K_(vento=.45, comp=.45, largo=.30)], cor='marfim', capa='rubro', cab=dict(cabelo='curto', fita='louro'), leva='ramo', pose=dict(shRp=-1.35, elR=.8, shLp=.45, elL=.6, hipL=-.62, hipR=.55, knL=.55, knR=.55, lean=.12, grip=1))),
    ('pe', 5.06, gente(veste=[T_(ate=.93, seed=5), M_(seed=9, ponta=False)], cor='ocre', cor3='marfim', cab=dict(cabelo='longo', fita='louro'), leva='lira', na='E', acena=.10, pose=dict(shRp=-.75, elR=1.35, shLp=-.65, elL=1.45, hipL=-.10, hipR=.14, knR=.15))),
    ('pe', 5.72, gente(fem=1, vira=True, veste=[P_(seed=17)], cor='marfim', cor2='mar', cab=dict(cabelo='trancas', fita=1), pelo='preto', leva='bandeja', na='D', pose=dict(shRp=-1.05, elR=.85, shLp=-.9, elL=1.0, hipL=-.14, knL=.32))),
    ('pe', 6.01, gente(veste=[T_(ate=.50, seed=8)], cor='rubro', cinto='ocre', cab=dict(cabelo='crespo', barba=.3), pelo='ruivo', leva='hidria', na='D', pose=dict(shRp=-.95, elR=.55, shLp=-.80, elL=.70, lean=.42, neck=.15, hipL=-.42, hipR=.12, knL=.45, knR=.10, grip=1, gripL=1))),
    ('solto', 6.60, cavalo('empina', 28, 'branco', None, cauda=.4, pescoco=-.12, cabeca=-.3)),
    ('pe', 7.24, gente(vira=True, veste=[T_(ate=.48, seed=11)], cor='mar', cab=dict(cabelo='curto'), gira=-.10, puxa=(6.85, .795), pose=dict(shRp=-1.75, elR=.35, shLp=-1.35, elL=.3, hipL=-.55, hipR=.45, knL=.50, knR=.20, grip=1, gripL=1))),
    ('pe', 7.64, gente(e=.70, vira=True, veste=[T_(ate=.55, seed=2)], cor='rosa', cab=dict(cabelo='curto', crianca=True), pelo='louro', acena=-.15, pose=dict(shRp=-1.9, elR=.9, shLp=-.5, elL=1.0, hipL=.30, hipR=-.25, knR=.3, lean=-.10))),
]


MOLDE = [(0, .010), (.012, .016), (.036, .018), (.050, .010), (.050, .0), (.952, 0), (.952, .010), (.966, .012), (.982, .020), (1.0, .020)]
def friso(P): return empilha([(n, 1.0, of.banda(n, L_FRISO, 1.0, lambda F, nua, n=n, c=c: cortejo(c, F, os.path.join(DIR, 'g-' + n), nua), MOLDE, seed=30 + len(n))) for n, c in (('friso', CENA_1), ('friso-2', CENA_2))], 512, L_FRISO, 'friso', P)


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
    """The field of the pebble floor: only dark stones, each a breath off its neighbour — one pale stone in it would count the tiles for whoever looks along the floor."""
    L = .92; c = np.broadcast_to(lin(hexa(PEDRAS['noite'])), (512, 512, 3)).copy(); c *= (1 + ruido(512, 512, 12, 4, 2) * .16)[..., None]; a = ms.assenta(c, np.zeros((512, 512)), 512 / L, .0135, em_x=True, em_y=True, seed=8, vario=.15, irr=.20, perde=0); P.tile('seixo', 'seixo', (L, L)); return a


def caixao(P, nome='caixao', clara=False):
    """One coffer, 1.4 × 1.4: beams of bare marble, two stepped frames with eggs and beads, a field of clear blue, a gilded rose of three
    crowns of leaves — or (clara) one of marble, sixteen narrow petals about a gilded heart, for every other coffer."""
    L = 1.4; F = pedra(Folha(L, L, 1024 / L, 2, True, True, seed=54, W=1024, H=1024), 7, .2, '#f4eee0'); y = (np.arange(F.ny) + .5) / F.py; x = (np.arange(F.nx) + .5) / F.px; X, Y = np.meshgrid(x - L / 2, L / 2 - y); d = L / 2 - np.maximum(np.abs(X), np.abs(Y))
    F.z += np.interp(d, [0, .060, .0601, .068, .0681, .118, .1181, .186, .1861, .200, .2001, .270, .2701, .284, .2841], [.02, .02, .012, .012, .004, -.012, -.018, -.018, -.026, -.026, -.030, -.046, -.052, -.052, -.066]).astype(np.float32); q = lambda a, b: ((d >= a) & (d < b)).astype(np.float32)
    F.pinta(q(.0681, .118), VERM, .90, .65); F.pinta(q(.1181, .1861), '#f1e8d6', .8, .55); F.pinta(q(.2841, 9), CEU, .97, .62); F.pinta(q(.2001, .270), CEU, .93, .65)
    def quadro(desenha, a, b, n, *k):
        """A straight run turned four times into a frame, mitred at the corners (n pieces a side)."""
        lado = L - 2 * a
        def f(c, p):
            for i in range(4): c.save(); c.translate(L / 2, L / 2); c.rotate(90 * i); c.translate(-lado / 2, -L / 2 + a); c.clipPath(mo.via([(0, 0), (lado, 0), (lado - (b - a), b - a), (b - a, b - a)], True), skia.ClipOp.kIntersect, True); desenha(c, p, lado, 0, b - a, n, *k); c.restore()
        return F.mascara(f) * (d < b + .001)
    for a, b, n in ((.0681, .118, 30), (.2001, .270, 14)): o, cs, dd = (quadro(mo.ovos, a, b, n, t) for t in ('ovo', 'casca', 'dardo')); w = b - a; F.poe(o, w * .30, 'redondo', w * .25, 'soma'); F.poe(cs, w * .22, 'cordao', w * .05, 'soma'); F.poe(dd, w * .18, 'chanfro', w * .05, 'soma'); F.pinta(np.maximum(o, dd), '#efe6d2', .95, .42); ouro(F, cs)
    m = quadro(lambda c, p, W, y0, y1, n: mo.meandro(c, p, W, y0 + .010, y1 - .010, n, 0), .1181, .1861, 14); F.poe(m, .007, 'chanfro', .003, 'soma'); F.pinta(m, '#234c8c', .95, .55)  # (the key in blue on the marble: a ceiling is light, or it is a lid)
    for r_ in (.193, .277): k = 4 * int((L - 2 * r_) / .034); lado = L - 2 * r_; B = F.mascara(lambda c, p: [mo.disco(c, p, L / 2 + sx * (-lado / 2 + (i + .5) * lado * 4 / k) if not v else L / 2 + sx * lado / 2, L / 2 + sx * lado / 2 if not v else L / 2 + sx * (-lado / 2 + (i + .5) * lado * 4 / k), .0085) for i in range(k // 4) for sx in (1, -1) for v in (0, 1)]); F.poe(B, .009, 'redondo', .008, 'soma'); ouro(F, B)
    # the rose: a crown of narrow leaves, a crown of broad petals, a small one, the heart
    c0 = L / 2; f0 = -.066
    for alto, r_, n, larg, giro, w, jeito in ((.020, .300, 16, .21, .0, .026, 'folha'), (.034, .185, 16, .20, np.pi / 16, .018, 'folha')) if clara else ((.016, .375, 16, .20, .0, .030, 'folha'), (.034, .300, 8, .52, np.pi / 8, .050, 'folha'), (.050, .205, 8, .52, 0, .040, 'folha'), (.062, .115, 8, .55, np.pi / 8, .026, 'folha')):
        def folhas(c, p, so=None):
            for i in range(n):
                if so is not None and i % 2 != so: continue
                a = giro + i * 2 * np.pi / n; t = np.linspace(0, 1, 40); W = r_ * larg * np.sin(np.pi * np.clip(t, 0, 1) ** 1.35) ** .75 + .001; c.drawPath(mo.fita(np.stack([c0 + np.cos(a) * t * r_, c0 + np.sin(a) * t * r_], 1), W, (0, 0)), p)
        for so in (0, 1):
            q_ = F.mascara(lambda c, p: folhas(c, p, so)); rr = np.hypot(X, Y) / r_; h = F.secao(q_, jeito, w) * alto * (.55 + .75 * np.clip(rr, 0, 1) ** 1.5) - np.clip(rr - .82, 0, 1) * alto * 1.6; F.z = np.where(q_ > .5, np.maximum(F.z, f0 + h + alto * .35 + so * .003), F.z); F.pinta(q_, '#f6f0e3', .97, .5) if clara else ouro(F, q_)
        v = F.mascara(lambda c, p: [c.drawPath(mo.fita([(c0 + np.cos(a + e) * r_ * .25, c0 + np.sin(a + e) * r_ * .25), (c0 + np.cos(a + e * .35) * r_ * .86, c0 + np.sin(a + e * .35) * r_ * .86)], .006, (1, 1)), p) for i in range(n) for a in (giro + i * 2 * np.pi / n,) for e in ((0,) if n > 8 else (-.16, 0, .16))]); F.cava(v * (np.hypot(X, Y) > r_ * .3), .0045, 'redondo', .003)
    if clara:  # (a thread of gold round it, a red ring between its heart and its petals)
        a = F.mascara(lambda c, p: mo.disco(c, p, c0, c0, .345)) - F.mascara(lambda c, p: mo.disco(c, p, c0, c0, .328)); F.poe(a, .012, 'redondo', .008, 'max', f0); ouro(F, a); F.pinta(F.mascara(lambda c, p: mo.disco(c, p, c0, c0, .070)), VERM, .9, .6)
    o = F.mascara(lambda c, p: mo.disco(c, p, c0, c0, .046)); F.poe(o, .034, 'redondo', .046, 'max', f0 + .062); ouro(F, o); g = F.mascara(lambda c, p: [mo.disco(c, p, c0 + .030 * np.cos(i * np.pi / 4), c0 + .030 * np.sin(i * np.pi / 4), .009) for i in range(8)]); F.poe(g, .008, 'redondo', .009, 'soma')
    es = F.mascara(lambda c, p: [mo.sol(c, p, c0 + sx * .355, c0 + sy * .355, .050, 8) for sx in (1, -1) for sy in (1, -1)]); F.poe(es, .010, 'chanfro', .010, 'max', f0); ouro(F, es); F.mao(.0003, .03); F.gasta(k_po=.22, k_qu=.15); return _lista(P, nome, (L, L), F)


def caixao2(P): return caixao(P, 'caixao-2', True)



# ------------------------------ the lion hunt, in pebbles ------------------------------
import feras as fe, figura as fg, gente as ge
from relevo import figuras
from afresco import Quadro
CARA = dict(pele='#e6c09a', dedo='#e6c09a', sombra='#b57a58', corado='#d3a077', cabelo='#8a5233', cacho='#8a5233', mecha='#43261f', claro='#c98a52', barba='#8a5233', olho='#f6eedd', iris='#3a2420', linha='#43261f', labio='#a04a3a', orelha='#d9ab84', fita='#efe2c0', chapeu='#c98f4c', aba='#e0b46c')
LEAO = dict(juba0='#a65a34', juba1='#8a4529', juba2='#bd733f', jubal='#dd9c5a', jubas='#5e2c1f', jubaf='#5e2c1f', orelha='#d3984f', orelhad='#6e3a26', boca='#5a1f1c', lingua='#b8584a', dente='#f4eddc', cara='#dba65e', caraq='#c48a45', caram='#f0d3a0', carae='#b87c3e', carac='#eac283', nariz='#4a2c26', linha='#4a2a20', ponto='#4a2a20', olho='#f6e3a4', iris='#3a2018')
CAO = dict(cara='#d9c7a6', orelha='#a5835c', olho='#f3e6c8', iris='#2a1a18', linha='#3a2018', nariz='#2a1a18')
VESTE_A = dict(tunica=('#f1ead9', '#cfc3ac', '#968d7e'), cinto=('#d98a5e', '#a9432f', '#6e2c24'), capa=('#c9674b', '#9c3f2f', '#662a28'), corpo=('#efd3ac', '#d9a87e', '#a8694c')); VESTE_B = dict(VESTE_A, tunica=('#b4c6cf', '#7593a8', '#465f77'), cinto=('#e8b765', '#b9843c', '#7a5228'), capa=('#c9674b', '#9c3f2f', '#662a28')); VESTE_A['capa'] = ('#e2b56a', '#b9803c', '#7a5228')     # (blue on the hunter the lion covers: in ochre he melted into its flank)
W_EMB = .34     # (the emblem's own border)


def _arvore(Q, x, y, dentro, seed=9):
    """A bay tree behind the hunt: a leaning trunk, boughs that fork, leaves in pairs along every twig (only where `dentro` lets them)."""
    r = np.random.default_rng(seed); T = []; fo = []
    def ramo(o, a, L, w, n):
        t = np.linspace(0, 1, 14); b = a + .35 * np.sin(t * 3.2 + r.uniform(0, 6)) * (.5 if n == 3 else 1); P = np.vstack([[o], o + np.cumsum(np.stack([np.cos(b), np.sin(b)], 1) * L / 14, 0)]); T.append((P, [w, w * .62]))
        if n and L >= .2:
            for s in ((1, -1) if n < 3 else (1, -1, .1)): ramo(P[-1] if n == 3 else P[r.integers(9, 14)], a + s * r.uniform(.40, .72) if n < 3 else a + s * .62, L * r.uniform(.62, .80) if n < 3 else .62, w * .55, n - 1)
        if n < 3:
            for i in range(2, len(P), 1 if n < 2 else 2):
                for s in (1, -1): fo.append((P[i], b[min(i, 13)] + s * r.uniform(.5, 1.1), r.uniform(.085, .125), r.integers(3)))
    ramo(np.array([x, y]), 1.60, 1.34, .105, 3); q = []
    for P, w in T: Q.desenha([('tronco', ge.folha(P, w), None), ('luz', P + [-.12 * w[0], .004], [max(.008, w[0] * .22), max(.006, w[1] * .25)])], dict(tronco='#7a5134', luz='#a87746'))
    r.shuffle(fo)
    for o, a, L, k in sorted(fo, key=lambda f: f[3]):
        P = mo.poe(mo.bez((0, 0), (L * .3, .006), (L * .7, .006), (L, 0), 10), o[0], o[1], a)
        if all(dentro(p) for p in P): q += [('folha%d' % k, ge.folha(P, [.006, L * .34, L * .32, .001]), None), ('nervo', P[1:-1], .006)]
    Q.desenha(q, dict(folha0='#4c5f38', folha1='#6f8248', folha2='#93a05c', nervo='#c3c48a'), linha='#232a20', larg=.005, contorno=('folha',))


def _tufo(Q, x, y, k, cor, n=5, flor=None):
    """A plant of the field: n blades from one root, three open flowers over them if `flor`."""
    q = [('folha', ge.folha(mo.bez((x, y), (x + a * .1 * k, y + k * .5), (x + a * .45 * k, y + k * .95), (x + a * k * .95, y + k * (1 - abs(a) * .45)), 12), [.010, .16 * k, .125 * k, .002]), None) for a in np.linspace(-1, 1, n)]
    for a in (-.5, .05, .55) if flor else ():
        X, Y = x + a * k * .9, y + k * (1.35 - abs(a) * .4); q.insert(0, ('haste', [(x, y), (x + a * .3 * k, y + k * .7), (X, Y)], .009)); q += [('petala', ge.folha(mo.poe([(0, 0), (.022, 0), (.048, 0)], X, Y, 1.57 + s * .62), [.006, .026, .002]), None) for s in (-1.5, 1.5, -.6, .6, 0)] + [('miolo', (X, Y + .012, .010), None)]
    Q.desenha(q, dict(folha=cor, haste='#8d9a6a', petala=flor or '#ffffff', miolo='#e0b46c'), linha='#232a20', larg=.004, contorno=('folha', 'petala'))


def cena_caca(F):
    """The hunt under a bay tree: a lion has risen against the hunter who holds it on his spear; the other comes over its back with a sword; a hound runs in beneath."""
    Q = Quadro(F); px = F.px; e = 1.02; a_, b_ = W_EMB, F.w - W_EMB; _arvore(Q, 1.62, .55, lambda p: a_ + .02 < p[0] < b_ - .02 and p[1] < b_ - .03)
    r = np.random.default_rng(4); xs = np.linspace(a_, b_, 40); alto = .62 + .02 * np.sin(xs * 7) + .16 * suave(1.55, 2.3, xs) + r.uniform(-.012, .012, 40); al = lambda x: np.interp(x, xs, alto)  # (the ground: strata of rock rising to the right)
    for A, cor in ((alto, '#c99a56'), (alto - .030 - .012 * np.sin(xs * 17), '#a57646'), (np.minimum(alto - .10 - .03 * np.sin(xs * 9 + 1), .60), '#84603c'), (.44 + .03 * np.sin(xs * 6.1), '#5c4533')): Q.desenha([('chao', np.vstack([[(a_, .30)], np.stack([xs, A], 1), [(b_, .30)]]), None)], dict(chao=cor))
    for x, k, c, n, fl in ((.46, .15, '#8d9a6a', 5, '#efe2c8'), (2.72, .17, '#76804c', 7, None), (1.42, .12, '#76804c', 5, None)): _tufo(Q, x, al(x) - .02, k, c, n, fl)
    Fs = figuras([dict(id='a', gente='idle', chao=0, t=.2, pose=dict(hipL=-.78, knL=.85, hipR=.55, knR=.22, lean=.20, shRp=.15, elR=1.25, shLp=-.62, elL=1.05, grip=1, gripL=1, neck=-.16)), dict(id='b', gente='idle', chao=0, t=.6, pose=dict(hipL=-.55, knL=.62, hipR=.50, knR=.20, lean=.12, shRp=-3.45, elR=1.05, shLp=-1.25, elL=.65, grip=1, gripL=1, neck=.10))], os.path.join(DIR, 'g-caca')); kw = dict(macio=.009, larg=.009, linha='#33211f')
    b = ge.Pessoa(Q, Fs['b'], 2.352, al(2.4) - .045, e, [('tunica', dict(seed=4)), ('capa', dict(vento=.80, comp=.46, largo=.34, seed=5, sobe=.05))], VESTE_B, dict(cabelo='curto', fita=1, seed=3), CARA, vira=True, punhos='D', **kw).rosto(); a = ge.Pessoa(Q, Fs['a'], .93, al(.9) - .05, e, [('tunica', {}), ('capa', dict(vento=.74, comp=.50, largo=.33, seed=2, sobe=.10, onda=.07))], VESTE_A, dict(cabelo='curto', barba=.4, seed=1), CARA, punhos='ED', **kw).rosto()
    g = np.radians(163); c = b.punho('D', g); d = np.array([np.cos(g), np.sin(g)]); n = np.array([-d[1], d[0]])  # (the sword)
    for P, w, cor in (([c - d * .09, c + d * .07], .030, '#8a652f'), ([c + d * .07, c + d * .33, c + d * .50], [.040, .052, .006], '#d9dedf'), ([c + d * .09, c + d * .40], .008, '#9aa5ab'), ([c + d * .075 - n * .07, c + d * .075 + n * .07], .028, '#cf9f4e')): Q.traco(P, w, cor)
    b.mao('D', g); h = a.pt('punhoE') - a.pt('punhoD'); g = np.arctan2(h[1], h[0]); d = np.array([np.cos(g), np.sin(g)]); c1, c2 = a.punho('D', g), a.punho('E', g); Q.traco([c1 - d * .36, c2 + d * .44], .022, '#e0b878'); a.mao('E', g); a.mao('D', g)
    H = fg.felino(dict(ergue=14, pf=((40, 80, 70, 100), (14, 66, 58, 90)), ph=((22, -50, -10, 40), (-6, -62, -30, 10))), cauda=2, seed=2, desenhada=True, gordo=.72, borla=False); k = .50; x, y = 1.30, .50; c = H.pontos['cab']; Q.por(fg.molda(H, px * k), x, y, k, {'garra': '#4a3326', '*': ('#eadfc8', '#c9b492', '#8a7356')}, macio=.006, dentro=1.2, linha='#33211f', larg=.007)
    Q.desenha(ge.poe_camadas(fe.cabeca_cao(), x + (c[0] - .02) * k, y + (c[1] + .02) * k, H.cab + .15, k * 1.75), CAO, larg=.007); o = np.array([x + (c[0] - .075) * k, y + (c[1] - .03) * k]); n = np.array([-np.sin(H.cab + .35), np.cos(H.cab + .35)]); Q.traco([o - n * .062, o + n * .058], .026, '#a9432f', (0, 0))
    B = fg.felino('salto', cauda=3, seed=4, ergue=31, desenhada=True); k = .86; x, y = 1.88, .67; c = B.pontos['cab']; Q.por(fg.molda(B, px * k), x, y, k, {'juba': ('#c07a43', '#8f4c2f', '#57322a'), 'garra': '#efe6d0', '*': ('#e9c284', '#d3a05a', '#96622f')}, vira=True, macio=.006, dentro=1.15, linha='#4a2a24', larg=.010)
    for P, w in B.linhas: Q.traco(np.array([x, y]) + mo.curva(P, 5) * [-k, k], [.003, .009 * w, .003], '#8a5530')
    Q.desenha(ge.poe_camadas(fe.cabeca_leao(1., seed=3), x - c[0] * k, y + (c[1] - .05) * k, B.cab - .20, k * 1.17, True), LEAO)
    for x, k, c, n, fl in ((.72, .13, '#76804c', 5, None), (1.98, .16, '#8d9a6a', 5, '#d98a6a'), (2.62, .12, '#8d9a6a', 5, None), (1.12, .10, '#8d9a6a', 4, None)): _tufo(Q, x, .40 + .06 * np.sin(x * 9), k, c, n, fl)
    return Q


def emblema(P, so_desenho=False, lado=2048):
    L = 3.2; F = tapete(Folha(L, L, lado / L, 1, False, False, W=lado, H=lado, seed=61), 'noite'); Q = cena_caca(F); p = lambda n: lin(hexa(PEDRAS[n])); W = W_EMB
    # its border: a key in light stones broken by red squares, a rose in a box at each corner
    x, y = (np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py; d = np.minimum.outer(np.minimum(y, L - y), np.minimum(x, L - x)); F.c[d < W] = p('noite'); Q.fio[d < W] = 0
    for a, b, c in ((0, .030, 'creme'), (.048, .064, 'barro'), (.276, .292, 'barro'), (.310, W, 'creme')): F.c[(d >= a) & (d < b)] = p(c)
    for parte, cor in ((1, 'barro'), (0, 'creme'), (2, 'mel')): F.pinta(volta(F, L, L, W, lambda c, q, l: mo.meandro(c, q, l, .085, .255, 15, parte=parte)), PEDRAS[cor])
    for X in (W / 2, L - W / 2):
        for Y in (W / 2, L - W / 2):
            for r, cor in ((.122, 'creme'), (.104, 'noite')): F.c[(np.abs(x - X)[None] < r) & (np.abs(y - Y)[:, None] < r)] = p(cor)
            for par, cor in ((0, 'creme'), (1, 'barro'), (2, 'mel')): F.pinta(F.mascara(lambda c, q: mo.roseta(c, q, X, Y, .092, 8, .2, par)), PEDRAS[cor])
    if so_desenho: a = srgb(np.clip(F.c, 0, 1)); z = a[..., 0] * 0; return a, np.dstack([z, z, z + 1]), np.dstack([z + 1, z + .6, z])
    P.mural('emblema', 'emblema', (0, 0, 1, 1), (L, L)); return ms.assenta(F.c, np.maximum(Q.fio, ms.linhas(F.c, .07)) > .5, F.px, .0112, seed=11, vario=.07, media=.25, irr=.18, junta=.0013, perde=.0012)


# ------------------------------ the panel behind the throne: two griffins before a palm ------------------------------
GRIFO = dict(crista='#a9432f', cristal='#dd8a5e', orelha='#ecdcb8', orelhad='#a8765a', pescoco='#d6b988', pena='#e3cc9f', penac='#f7ecd4', fina='#9a6f4a', cabecag='#f3e6c8', boca='#6a2420', lingua='#b8584a', bico='#d9a13f', bicoc='#f3cf7c', linha='#3a2018', olho='#f7edd6', iris='#5a2c1a', brilho='#fff6e0', q0='#e9dcc0', q0c='#f7efdc', q1='#4f7fa8', q1c='#83aecb', q2='#b34a34', q2c='#d5775a', haste='#e2b95f', cob='#d9a13f', cobc='#f0c674', cob2='#efe2c6', cob2c='#fbf4e2', braco='#7fa6c2', bracoc='#b5cfdd')
GRIFO_LONGE = {k: '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in hexa(c) * .60 + hexa('#22365a') * .40) for k, c in GRIFO.items()}     # (the wing on the far side, sunk in the blue)
GRIFO_CORPO = {'juba': ('#d5775a', '#a9432f', '#6e2c24'), 'garra': '#4a3326', '*': ('#f7eeda', '#dfc8a0', '#a58560')}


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
    for s in (1, -1):  # (the two great volutes at its foot, where the paws rest)
        E = mo.espiral(x + s * .255, y0 + .170, .125, .026, np.pi if s > 0 else 0, -s * 1.6, 90); m = F.mascara(lambda c, p: c.drawPath(mo.fita(np.vstack([[(x + s * .03, y0 - .01), (x + s * .075, y0 + .07)], E[2:]]), [.075, .062, .050, .040, .024]), p)); F.chapa(m, '#c79048', 0); F.sombra(m, '#6e4526', .6, .014); b = np.clip(nd.binary_dilation(m > .5, iterations=2) & (m < .5), 0, 1).astype(np.float32); F.pinta(b, '#2a1a18', .9); Q.fio = np.maximum(Q.fio, b); o = F.mascara(lambda c, p: mo.disco(c, p, x + s * .255, y0 + .170, .020)); F.pinta(o, OURO, 1, OURO_ASP, 1)


def _grifo(F, Q, xg, chao, e, vira, seed):
    """One griffin seated, a paw raised on the volute; its wing on the far side first, then the body, the neck in feathers, the near wing. Gold in its beak and quills. → where the raised paw rests."""
    s = -1 if vira else 1; B = fg.felino(dict(ergue=44, pf=((8, 84, 40, 78), (-40, -2, 4, 80)), ph=((96, -52, 78, 88), (90, -56, 74, 88))), 'grifo', cauda=3, seed=seed, desenhada=True); G = fg.molda(B, F.px * e); y = chao + .004 - (G.y0 + (G.m.shape[0] - 1 - np.nonzero(G.m.any(1))[0][-1]) / G.px) * e; pt = lambda q: np.array([xg + s * q[0] * e, y + q[1] * e]); o = B.pontos['ombro']
    Q.desenha(ge.poe_camadas(fe.asa(1.96, seed, abre=.42), *pt(o + [.10, .12, 0]), -.22, e, vira), GRIFO_LONGE, k=e); Q.por(G, xg, y, e, GRIFO_CORPO, linha='#2a1a18', larg=.0095, macio=.006, mistura=.45, traco=.10, degraus=(.34, .66), vira=vira, dentro=1.05)
    for P, w in B.linhas: Q.traco([pt(q) for q in mo.curva(P, 5)], [.003, .009 * w, .003], '#8a6440')
    c = B.pontos['cab'] + [-.02, .01, 0]; k = 1.14; N = [(B.pontos[n] - c)[:2] / k + d for n, d in (('nuca', (0, .02)), ('base', (.045, .02)), ('ombro', (.20, -.22)))]; Q.desenha(ge.poe_camadas(fe.cabeca_grifo(.5, [(-.02, -.02)] + [tuple(q) for q in N], (.105, .125, .185, .215), seed), *pt(c), 0, e * k, vira), GRIFO, k=e)
    m = Q.desenha(ge.poe_camadas(fe.asa(1.98, seed, abre=.46), *pt(o + [-.03, -.05, 0]), 0, e * 1.04, vira), GRIFO, k=e); return m


def _oiro(F, Q, m, cores=('#e2b95f', '#d9a13f', '#f0c674', '#f3cf7c')):
    """Leaf of gold wherever the drawing (inside m) used one of these yellows."""
    k = np.zeros_like(F.z)
    for c in cores: k = np.maximum(k, np.exp(-(np.abs(F.c - lin(hexa(c))).max(-1) / .045) ** 2))
    F.pinta(k * m, OURO, .85, OURO_ASP + .04, 1)


def painel(P, lado=2048):
    """Painted on fine plaster: a deep blue ground, two griffins seated either side of a palm, each with a paw on its volute; their wings banded in three colours, gold in the quills and the lines."""
    w, h = 3.0, 3.4; F = Mural(w, h, lado / w, AZUL, 1, 71, W=lado, H=lado); F.alma = np.broadcast_to(lin(hexa('#cdbfa4')), F.c.shape).astype(np.float32); Q = Quadro(F); cheio = np.ones_like(F.z); F.chapa(cheio, AZUL, 0, vario=.30, passo=.06); F.chapa(cheio, '#2b5286', .8, cobre=.35, passo=.05); y = np.linspace(h, 0, F.ny)[:, None]; F.c *= np.clip(.78 + .30 * np.exp(-((y - 2.0) / 1.1) ** 2), 0, 1.1)[..., None]
    W = .22; a, b = W, w - W; dentro = np.zeros_like(F.z); dentro[int(W * F.py):-int(W * F.py), int(W * F.px):-int(W * F.px)] = 1; ou = lambda m, k=1.: F.pinta(m * dentro, OURO, k, OURO_ASP, 1)     # (gold stays in its own field: painted over later, it would shine through the red)
    # the ground they sit on: a red band with a run of buds and palmettes
    b0, b1 = W, .48; F.chapa(F.faixa(b0, b1) * dentro, VERM, 0, vario=.2); n = 9; u = (b - a) / n
    for par, cor in ((0, '#efe2c8'), (1, '#e0b878')): F.chapa(F.mascara(lambda c, p: [mo.palmeta(c, p, a + (i + .5) * u, b0 + .058, .155, 7, 0, 2.3, 1., .19, par) if i % 2 == 0 else mo.lotus(c, p, a + (i + .5) * u, b0 + .046, .155, 0, par) for i in range(n)]), cor, .8)
    ou(F.mascara(lambda c, p: [mo.palmeta(c, p, a + (i + .5) * u, b0 + .058, .165, 7, 0, 2.3, 1., .19, 2) for i in range(0, n, 2)])); ou(np.maximum(F.faixa(b0, b0 + .016), F.faixa(b1 - .016, b1 + .004)))
    _palma(F, Q, w / 2, b1 + .02, 1.86, .98); e = .635
    for vira, xg, sd in ((False, .855, 3), (True, w - .855, 5)): _oiro(F, Q, _grifo(F, Q, xg, b1, e, vira, sd))
    # a garland hung in two swags above, stars of leaf in the field
    for x0, x1 in ((a + .01, w / 2), (w / 2, b - .01)):
        for parte, cor in ((0, '#4f6b40'), (1, '#86975a'), (2, '#c98a3c'), (3, '#b5583f')): m = F.mascara(lambda c, p: mo.guirlanda(c, p, x0, x1, 3.12, .25, .12, parte, np.random.default_rng(5))); F.chapa(m, cor, .9, vario=.3); F.sombra(m, '#26331f' if parte < 2 else '#6a2f20', .6, .008)
    for x_, y_, R in ((.80, 2.60, .060), (w - .80, 2.60, .060), (w / 2, 2.88, .085), (1.17, 2.66, .040), (w - 1.17, 2.66, .040)):
        for par, cor in ((0, '#efe2c8'), (1, '#c0654a')): F.chapa(F.mascara(lambda c, p: mo.roseta(c, p, x_, y_, R, 8, .2, par)), cor, .5)
        ou(F.mascara(lambda c, p: mo.roseta(c, p, x_, y_, R, 8, .2, 2)))
    # the frame: gold, a red band with a running spiral, gold and beads; a gilded rose in its own square at each corner
    X, Y = (np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py; d = np.minimum.outer(np.minimum(Y, h - Y), np.minimum(X, w - X)); dentro = np.ones_like(F.z); faixa_ = lambda a, b: ((d >= a) & (d < b)).astype(np.float32); F.chapa(faixa_(0, W), VERM, .8, vario=.22, metal=0)
    F.chapa(volta(F, w, h, W, lambda c, p, L: mo.espirais(c, p, L, .064, .158, int(round(L / .19)))), '#f0e6d0', .4); ou(np.maximum(faixa_(.010, .030), faixa_(W - .034, W - .006))); ou(volta(F, w, h, W, lambda c, p, L: [mo.disco(c, p, (j + .5) * L / int(L / .05), .046, .0076) for j in range(int(L / .05))])); q = faixa_(.030, .033) + faixa_(W - .037, W - .034) + faixa_(W - .006, W); F.c *= (1 - q * .7)[..., None]
    for x_ in (W / 2, w - W / 2):
        for y_ in (W / 2, h - W / 2):
            k = lambda r: ((np.abs(X - x_)[None] < r) & (np.abs(Y - y_)[:, None] < r)).astype(np.float32); F.chapa(k(W / 2 - .032), AZUL, .8, vario=.2, metal=0); ou(k(W / 2 - .032) - k(W / 2 - .046))
            for par, cor in ((0, '#efe2c8'), (1, '#c0654a')): F.chapa(F.mascara(lambda c, p: mo.roseta(c, p, x_, y_, .058, 8, .2, par)), cor, .5)
            ou(F.mascara(lambda c, p: mo.roseta(c, p, x_, y_, .058, 8, .2, 2)))
    F.tempo(.35, .09, .10, .8, pe=.9); F.r = np.where(F.m > .5, OURO_ASP + .08, np.clip(F.r, .45, 1)); P.mural('painel-trono', 'painel-trono', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012))


FAZ = dict(faixas=faixas, friso=friso, bordas=bordas, ortostato=ortostato, reboco=reboco, marmore=piso_marmore, seixo=seixo, caixao=caixao, **{'caixao-2': caixao2}, emblema=emblema, painel=painel, desenho=lambda P: emblema(P, True))

# how each picture is kept (oficina.guarda): colour, relief, ORM, each (format, quality[, how many times its fine grain is thinned first]).
# The relief of what is laid in pebbles goes in JPEG 4:4:4, whole: WebP halves two of its three channels, whatever its quality, and with
# them a quarter of a small stone's steepness — the floor went flat (T-2418)
w, j = (lambda q, *f: ('webp', q, *f)), (lambda q: ('jpeg', q))
GUARDA = dict(faixas=dict(heroi=1, a=w(66), n=w(42), o=w(32)), friso=dict(heroi=1, a=w(78), n=w(55), o=w(45)), bordas=dict(a=w(42), n=j(50), o=w(18, 3)), ortostato=dict(a=w(80), n=w(70), o=w(60)), reboco=dict(a=w(78), n=w(70), o=w(60)), marmore=dict(a=w(80), n=w(70), o=w(60)), caixao=dict(a=w(66), n=w(46), o=w(32)), **{'caixao-2': dict(a=w(62), n=w(46), o=w(30))}, seixo=dict(a=w(50), n=j(46), o=w(18, 3)),
    emblema=dict(heroi=1, a=w(36), n=j(38), o=w(14, 4)), painel=dict(set='painel-trono', heroi=1, a=w(76), n=w(55), o=w(50)))
if __name__ == '__main__': of.banca(FAZ, GUARDA, '-2', extra=('desenho',))
