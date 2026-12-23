# classico_templo: what the first cities' temple has and their palace has not (planos/vitrine.md §9; D-1238): the painted clay of its roof, the
# field of its gable, the gilded double axe, the lady with raised hands. An age of bronze of its own.
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/classico_templo.py telha [templo senhora] [ver] [tinta]
#   … classico_templo.py pacote                       writes js/nobre-classico-5.js from what the draft folder has
# How the workshop goes: arte/nobre/LEIA.md.
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import forma as f, tinta as t, motivos as mo, relevo as rv
from atelie import Atelie
from cores import CLASSICO as COR
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z, v3, u, tira
from scipy import ndimage as nd

A = Atelie('classico', herois=('templo', 'senhora'), Q=dict(telha=dict(a=62, n=34, o=30), templo=dict(a=72, n=40, o=34), senhora=dict(a=54, n=44, o=46)), relevo=dict(telha=.8, templo=.6, senhora=.6), sufixo='-5')
feito, assado, guarda = A.feito, A.assado, A.guarda
PI = math.pi; OURO = '#f8d084'; E = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, R), k); TB = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)


# ------------------------------ the roof ------------------------------
@feito
def telha():
    """The roof's clay, 3.2 × 3.2: rounded slabs, each lying on the two below, dipped in slip — red clay, ochre, cream, blue — so that the courses make chevrons."""
    F = rv.Folha(3.2, 3.2, 320, 2, em_x=True, em_y=True, W=1024, H=1024, seed=61); X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - .5 - np.arange(F.ny)) / F.py); q = .32; r = np.random.default_rng(5)
    CR = ['#a94f33', '#b9663f', '#b05a39', '#ecdfc2', '#2f6684']; j1 = np.floor((Y + .10) / q).astype(int); fim = np.zeros_like(X, bool); z = np.zeros_like(X); C = np.zeros((*X.shape, 3)); so = np.zeros_like(X)
    ton = 1 + r.uniform(-.13, .13, (10, 10)); inc = r.uniform(-.0050, .0050, (10, 10)); des = r.uniform(-.010, .010, (10, 10)); paleta = np.array([rv.lin(rv.hexa(c)) for c in CR])
    for dj in (0, 1):  # (the course that lies on top first, then where it does not reach the one below)
        j = j1 - dj; x = X / q - .5 * (j % 2); i = np.floor(x).astype(int); dx = (x - i - .5) * q; ii, jj = i % 10, j % 10; y0 = j * q - .10 + des[jj, ii] + .118 * (1 - np.sqrt(np.clip(1 - (np.abs(dx) / .163) ** 2.6, 0, 1))); d = Y - y0; dentro = (d > 0) & (np.abs(dx) < .1565) & ~fim
        b = np.minimum(d, .1565 - np.abs(dx)); h = .034 - .055 * d + .012 * np.cos(dx / .16 * PI / 2) + inc[jj, ii] * dx / .16 - .016 * (1 - np.clip(b / .018, 0, 1)) ** 2; z = np.where(dentro, h, z); k = (j + np.abs((2 * i + (j % 2) + 1) % 20 - 10)) // 2 % 5; C[dentro] = (paleta[k] * ton[jj, ii][..., None])[dentro]; so = np.where(dentro, b, so); fim |= dentro
    F.z += z; F.c[:] = np.where(fim[..., None], C, rv.lin(rv.hexa('#3a241a'))); F.r[:] = .74; n = rv.ruido(F.ny, F.nx, .10 * F.px, 7, 5, True, True); p = rv.ruido(F.ny, F.nx, .014 * F.px, 9, 3, True, True); lodo = rv.ruido(F.ny, F.nx, .5 * F.px, 13, 5, True, True)
    gasto = np.clip(n * 1.8 + p * .8 - .95 + .55 * (so < .014), 0, 1) * .75; F.c += (rv.lin(rv.hexa('#b06a45')) - F.c) * gasto[..., None]; F.c *= (1 + n * .20 + p * .12 - np.clip(lodo * 1.2 - .3, 0, .3))[..., None]; F.z += p * .0016 + n * .0016; F.gasta(poeira='#5b4632', k_po=.75, k_qu=.22, r=.02)
    guarda('telha', {'telha-templo': dict(t=F.assa(raios=(.006, .02, .06, .14)))}, {})


# ------------------------------ the field of the gable, the double axe ------------------------------
W, H = 1024, 1024; LUG = dict(timpano=(0, 0, 1024, 404), labrys=(0, 410, 612, 612))
def uvde(n): x, y, w, h = LUG[n]; return ((x + .6) / W, 1 - (y + h - .6) / H, (x + w - .6) / W, 1 - (y + .6) / H)


def campo():
    """Half the gable's field, 6.7 × 2.64, its pillar at the left (the other half is its glass): rocks along the foot, lilies and papyrus that
    lessen as the roof comes down, a swallow."""
    import classico_plano as pl
    F = pl.Mural(6.7, 2.64, 1024 / 6.7, '#2a6284', 2, 71, W=1024, H=404, em_x=False); F.alma = np.broadcast_to(rv.lin(rv.hexa('#cdbf9f')), F.c.shape).astype(np.float32); n = rv.ruido(F.ny, F.nx, 1.1 * F.px, 4, 5, False, False); F.c *= (1 + n * .30)[..., None]
    T = pl.Tela(F, larg=.012); pl.touceira(T, 3.50, .10, .64, 3, pl.CREME, seed=3); pl.papiro(T, 3.92, .09, .46, 3, 5, '#d9a441'); pl.touceira(T, 4.30, .08, .38, 3, pl.CREME, seed=9); pl.touceira(T, 4.66, .07, .26, 2, '#d98a6a', seed=11)
    pl.andorinha(T, 2.42, 1.04, .20, .25, True, .1); T.assenta(ang=.8, seed=1); T = pl.Tela(F, larg=.012); pl.rochas(T, 0, 6.7, .23, 0, 7, .55); T.assenta(ang=.2, seed=2); T = pl.Tela(F, larg=.012); pl.touceira(T, .62, .03, .62, 3, VERM_, '#7d9460', seed=15); pl.touceira(T, 3.02, .03, .50, 2, VERM_, '#7d9460', seed=16); T.assenta(ang=.8, seed=3)
    F.tempo(.30, .10, .10, .8); return F


VERM_ = COR['vermelho']
def machado():
    """The double axe, 1.34 × 1.34 with its bit of staff: two blades that open like wings, each edged twice, spirals hand in hand on them, a lily for a finial; all of it leaf of gold."""
    F = rv.Folha(1.34, 1.34, 612 / 1.34, 3, em_x=False, W=612, H=612, seed=73, cor=OURO, asp=.34); X = .67; M = F.mascara; cv = lambda P, n=12: [tuple(q) for q in mo.curva(P, n)]
    def folha(k): return [np.array(cv([(.030, .74 + .105 * k), (.16, .74 + .118 * k), (.36, .74 + .190 * k), (.53, .74 + .330 * k), (.625, .74 + .470 * k)]) + cv([(.625, .74 + .470 * k), (.648, .74 + .25 * k), (.656, .74), (.648, .74 - .25 * k), (.625, .74 - .470 * k)])[1:] + cv([(.625, .74 - .470 * k), (.53, .74 - .330 * k), (.36, .74 - .190 * k), (.16, .74 - .118 * k), (.030, .74 - .105 * k)])[1:])]
    lam = M(lambda c, p: [c.drawPath(mo.via(q * [s, 1] + [X, 0], True), p) for s in (1, -1) for q in folha(1)]); d = F.dist(lam, teto=.25); x = np.abs((np.arange(F.nx) + .5) / F.px - X)[None]; F.z += lam * (.010 + .030 * f.domo(d, .10) * np.clip(1.15 - x / .66, .15, 1)); fio = lam * np.exp(-((d - .020) / .006) ** 2); F.z += fio * .006
    m2 = M(lambda c, p: [c.drawPath(mo.via(q * [s * .86, 1] + [X + s * .004, 0], True), p) for s in (1, -1) for q in folha(.78)]) * lam; F.poe(m2, .011, 'chanfro', .010, 'soma'); d2 = F.dist(m2, teto=.1); F.cava(m2 * (np.abs(d2 - .026) < .005), .005, 'redondo', .004)
    esp = M(lambda c, p: [c.drawPath(mo.via(mo.espiral(X + s * a, .74 + b, r, .010, g, 1.9 * v, 60)), mo.traca(p, .016)) for s in (1, -1) for a, b, r, g, v in ((.17, .0, .060, 0 if s > 0 else PI, 1), (.335, .070, .066, 1.2, s), (.335, -.070, .066, -1.2, -s), (.470, .165, .060, 1.6, s), (.470, -.165, .060, -1.6, -s), (.470, .0, .062, 0, s))]) * m2 * (d2 > .034); F.poe(esp, .009, 'redondo', .008, 'soma')
    hs = M(lambda c, p: mo.ret(c, p, X - .034, .0, X + .034, 1.20)); F.z = np.where(hs > .5, np.maximum(F.z * .3, 0) + .052 * f.domo(F.dist(hs, teto=.05), .034), F.z)
    for y, r_, a in ((.045, .062, .05), (.46, .056, .036), (.60, .070, .050), (.88, .070, .050), (1.02, .054, .034), (1.18, .060, .040)): k = M(lambda c, p: mo.oval(c, p, X, y, r_, .026 if a < .05 else .036)); F.z = np.where(k > .5, .040 + .030 * f.domo(F.dist(k, teto=.05), .026), F.z)
    li = M(lambda c, p: [c.drawPath(mo.via(np.array(P) + [X, 1.18], True), p) for P in ([(-.020, 0), (-.040, .05), (-.115, .100), (-.105, .128), (-.030, .095), (0, .04)], [(.020, 0), (.040, .05), (.115, .100), (.105, .128), (.030, .095), (0, .04)], cv([(-.026, .0), (-.034, .07), (0, .145), (.034, .07), (.026, .0)]))]); F.z = np.where(li > .5, np.maximum(F.z, .020 + .030 * f.domo(F.dist(li, teto=.05), .03)), F.z)
    tudo = np.clip(lam + hs + li, 0, 1); tudo = np.maximum(tudo, (F.z > .02)); n = rv.ruido(F.ny, F.nx, .05 * F.px, 5, 4, False, False); F.z += n * .0012 * tudo; F.c *= (1 + n * .16)[..., None]; F.m[:] = 1; F.r += n * .10; F.gasta(poeira='#5a3a18', k_po=.55, k_qu=.12, r=.008); F.m[:] = 1; return F, (tudo > .5).astype(np.float32)


@feito
def templo():
    from grego_fora import mapas, recorte
    a = np.zeros((H, W, 3), np.float32) + .3; n = np.zeros((H, W, 3), np.float32) + [0, 0, 1]; o = np.zeros((H, W, 3), np.float32) + [1, .7, 0]; F, m = machado(); uv = uvde('labrys'); mod = [recorte(F, m, uv, .008, .008, .0065, 2300, .006, dupla=True, borda=.022), recorte(F, m, uv, .008, .008, .016, 420, .006, dupla=True, borda=.022)]; x, y, w, h = LUG['labrys']
    for I, q in zip((a, n, o), mapas(F, .006)): I[y - 6:, x:x + w + 8] = np.pad(np.asarray(q, np.float32), ((6, H - y - h), (0, 8), (0, 0)), mode='edge')
    G = campo(); x, y, w, h = LUG['timpano']
    for I, q in zip((a, n, o), G.assa(raios=(.006, .02))): I[y:y + h, x:x + w] = np.asarray(q, np.float32)
    guarda('templo', {'templo': dict(t=(a, n, o))}, {'labrys': dict(lods=mod)})


# ------------------------------ the lady of the raised hands ------------------------------
def aro_(c, d, r, e=.0070, w=(-.008, .008)):
    """A bracelet of two rings round the way d at c."""
    d = f.nrm(v3(*d)); e1 = f.nrm(np.cross(d, v3(1, .3, .2))); e2 = np.cross(d, e1); an = np.linspace(0, TAU, 40, endpoint=False)[:, None]
    return [f.varre(f.redonda(10, e), v3(*c) + d * k + (e1 * np.cos(an) + e2 * np.sin(an)) * r, fecha=True).marca(ouro=1) for k in w]


def _senhora(h=.0044):
    """The lady of the house, standing, of painted clay and gold, 2 m tall to her crown: a bell of a skirt in six flounces, each striped in its own colours; over it
    the apron in two lobes; a jacket closed to the neck, its sleeves short; a belt rolled thick; both arms raised, the open hands to who comes; long locks; a tall crown with the
    horns on it and a lily. → by pieces."""
    from grego import cabelo, rosto
    g1 = lambda v, k=7: nd.gaussian_filter1d(v, k, mode='nearest'); ys = np.concatenate([np.linspace(0, .98, 300), np.linspace(.985, 1.606, 220)]); L = lambda *q: g1(np.interp(ys, [a for a, _ in q], [b for _, b in q])); pa = f.passo
    rx = L((0, .268), (.20, .262), (.50, .236), (.80, .190), (.96, .150), (1.04, .118), (1.12, .114), (1.22, .140), (1.36, .176), (1.46, .186), (1.53, .168), (1.580, .110), (1.602, .074), (1.63, .070)); rz = L((0, .258), (.20, .250), (.50, .222), (.80, .176), (.96, .140), (1.04, .104), (1.12, .098), (1.22, .116), (1.36, .134), (1.46, .126), (1.55, .096), (1.602, .076), (1.63, .072)); cz = L((0, .0), (1.0, .0), (1.36, .006), (1.63, -.012))
    N_ = 6; alt = .94 / N_
    def saia(an, y, t):  # (six flounces, each flaring over the next, pleated; their hems corded, their stripes for the painter)
        q = (.955 - y) / alt; k = np.clip(np.floor(q), 0, N_ - 1); w = np.clip(q - k, 0, 1); n = 26 + 5 * k; pl = np.abs(((an * n / TAU + .5 * (k % 2)) % 1) - .5) * 2; d = .006 + .034 * w ** 1.3 + (.004 + .012 * w) * (np.sqrt(np.clip(1 - (1 - pl) ** 2, 0, 1)) - .5); hem = pa(.90, .93, w); d = d + .006 * hem - .012 * pa(.06, .0, w) * (k > 0); on = (y < .955)
        return np.where(on, d, 0), dict(babado=np.where(on, k + 1, 0), rufo=np.where(on, w, 0), bainha=hem * on, prega=np.where(on, pl, 0), pele=0 * y)
    corpo = f.veste(ys, 0, cz, rx, rz, 1200, saia, tampa=True)
    # the apron: two lobes that meet in front and behind, a field of scales, its border raised
    ya = np.linspace(.50, 1.06, 220); qa = lambda b: np.interp(ya, ys, b)
    def avental(an, y, t):
        b = np.cos(an); lim = .60 + .36 * (1 - np.sqrt(np.clip(np.abs(b), 0, 1))) ** 1.0 + .0 * y; d_ = (y - lim); on = pa(-.004, .004, d_); bd = on * pa(.040, .034, d_); fil = on * pa(.052, .048, d_) * (1 - bd); return -.06 + on * (.060 + .014 + .048 * np.clip((.985 - y) / .10, 0, 1) + .006 * bd), dict(aven=on * (1 - bd), ouro=bd, linha=fil)
    av = f.veste(ya, 0, qa(cz), qa(rx) + .004, qa(rz) + .004, 1000, avental, tampa=True)
    aa = np.linspace(0, TAU, 160, endpoint=False); anel = lambda y, e, r, r2=None: f.varre(f.redonda(16, r, r2 or r), np.stack([np.sin(aa) * (np.interp(y, ys, rx) + e), 0 * aa + y, np.cos(aa) * (np.interp(y, ys, rz) + e)], 1), fecha=True, up=(0, 1, 0))
    # the jacket: smooth, laced down the front between two borders, the bust rounded under the cloth
    yb = np.linspace(1.03, 1.602, 240); qb = lambda b: np.interp(yb, ys, b)
    def blusa(an, y, t):
        d = .010 + .044 * np.exp(-((y - 1.350) / .070) ** 2) * (np.exp(-((an - .50) / .36) ** 2) + np.exp(-((an + .50) / .36) ** 2)); x = np.sin(an) * (np.interp(y, ys, rx)); fr = np.cos(an) > 0; bo = fr * pa(.030, .026, np.abs(x)); la = fr * pa(.013, .010, np.abs(x)); no = la * (.5 + .5 * np.cos((y - 1.1) * TAU / .034)); gola = pa(1.545, 1.552, y); return d + .005 * bo + .006 * no + .006 * gola, dict(blusa=(1 - bo) * (1 - gola), ouro=np.maximum(bo * (1 - la), gola), linha=la)
    bl = f.veste(yb, 0, qb(cz), qb(rx), qb(rz), 1000, blusa, tampa=True); cinto = f.junta(anel(1.050, .016, .024).marca(verm=1), *[anel(1.050 + s * .030, .014, .010).marca(ouro=1) for s in (1, -1)])
    # her skin: the neck, the arms lifted from the elbow, the open hands, the feet's tips under the hem
    P = [u(f.RoundCone(v3(0, 1.545, -.012), v3(0, 1.70, .006), .058, .048), 0), E((0, 1.560, -.004), (.120, .036, .064), .03)]
    for s in (1, -1):
        P += [TB([(.176 * s, 1.500, -.004), (.262 * s, 1.420, .020), (.330 * s, 1.365, .052)], [.050, .046, .039], .02), TB([(.330 * s, 1.365, .052), (.362 * s, 1.480, .092), (.372 * s, 1.610, .108)], [.040, .036, .0225], .02), E((.374 * s, 1.664, .112), (.034, .046, .0155), .014)]
        P += [TB([((.348 + .0175 * k) * s, 1.692 - .004 * abs(k - 1.3), .112), ((.340 + .0225 * k) * s, 1.738 + (.010, .018, .014, .0)[k], .114), ((.336 + .0245 * k) * s, 1.772 + (.010, .022, .015, -.006)[k], .108)], [.0100, .0092, .0070], .005) for k in range(4)] + [TB([(.350 * s, 1.640, .118), (.322 * s, 1.672, .128), (.308 * s, 1.702, .126)], [.0125, .0105, .0075], .008)]
    pele = f.barro(P, h, it=2).marca(pele=1); jo = []; aro = aro_
    mangas = []
    for s in (1, -1):
        jo += aro((.371 * s, 1.588, .106), (.08 * s, 1, .12), .030) + aro((.300 * s, 1.390, .040), (1 * s, -.8, .45), .049, .0080); c = f.suave([(.120 * s, 1.545, -.004), (.190 * s, 1.488, .0), (.262 * s, 1.420, .020), (.292 * s, 1.396, .034)], 80); e = np.stack([np.interp(np.linspace(0, 1, 80), [0, .4, 1], [.86, 1.02, 1.06])] * 2, 1); mg = f.varre(f.redonda(200, .055), c, escala=e, relevo=lambda U, V: .0040 * f.dobras(V / .055, 13)); w = np.abs(mg.V[:, 0]); mangas.append(mg.marca(blusa=pa(.268, .262, w), ouro=pa(.262, .268, w)))
    # a serpent's worth of beads round her neck: two strings, drops of blue and gold
    for y_, e_, n_ in ((1.548, .020, 26), (1.500, .026, 24)): mangas += [f.barro([E((math.sin(q) * (np.interp(y_, ys, rx) + e_), y_ - .030 * math.cos(q) ** 2, math.cos(q) * (np.interp(y_, ys, rz) + e_ + .010)), (.0105, .0130, .0095))], .0026, it=1).marca(ouro=i % 2, linha=1 - i % 2) for i, q in enumerate(np.linspace(-1.35, 1.35, n_ // 2 + 1))]
    # the head: calm, wide-eyed; the hair in three long locks before each shoulder and a fall behind; the crown
    M = mat(rot_x(.02), (0, 1.690, .012), 1.10); cb = rosto(M, h=.0016, forte=0, forca=.45).marca(pele=1); ca = [m.move(M).marca(cabelo=1) for m in cabelo(.0024, faixa=False, coque=False)]; ca = [f.Malha(m.V, m.F, A={'cabelo': np.ones(len(m.V))}) for m in ca]; tr = []
    def fora_(c):  # (a lock lies on the jacket, never in it)
        y, q = c[:, 1], np.arctan2(c[:, 0], c[:, 2]); b = .012 + .046 * np.exp(-((y - 1.350) / .075) ** 2) * np.exp(-((np.abs(q) - .50) / .42) ** 2); a_, b_, z_ = np.interp(y, ys, rx) + b, np.interp(y, ys, rz) + b, np.interp(y, ys, cz)
        k = np.maximum(1, np.where(y < 1.57, 1 / np.maximum(np.hypot(c[:, 0] / a_, (c[:, 2] - z_) / b_), .3), 1)); k = g1(k, 6)[:, None]; return np.stack([c[:, 0] * k[:, 0], y, z_ + (c[:, 2] - z_) * k[:, 0]], 1)
    for s in (1, -1):
        for x0, z0, x1, y1, z1 in ((.082, .010, .070, 1.255, .158), (.084, -.018, .118, 1.29, .138), (.076, -.040, .160, 1.36, .090), (.060, -.070, .110, 1.22, -.110), (.034, -.096, .058, 1.14, -.120), (.008, -.102, .019, 1.18, -.130)):
            c = f.suave([(x0 * s, 1.83, z0), ((x0 + .014) * s, 1.70, z0 + (.012 if z0 > -.05 else -.02)), ((x1 + .004) * s, 1.54, z1 * .9), (x1 * s, y1, z1)], 180); c = fora_(c); w = np.linspace(0, 1, 180); e = (.76 + .24 * np.abs(np.sin(w * PI * 13))) * (1 - .45 * w ** 4); tr.append(f.varre(f.redonda(18, .0175), c, escala=np.stack([e, e], 1)).marca(cabelo=1))
    pr, _ = f.perfil(('p', .084, .0), ('p', .1040, .0), ('r', .1075, .012, .4), ('p', .1030, .020), ('p', .1130, .110), ('r', .1200, .126, .4), ('p', .1130, .136), ('p', .090, .136), ('p', .0, .132), h=.0018); ON = f.roseta(384, 384, 10, 2)
    def coroa_(U, V, an, y): k = (y > .024) * (y < .106); n = 11; x = ((an / TAU * n) % 1 - .5) * TAU * .108 / n; H_ = le_img(ON, x + .032, (y - .065) + .032, .064, .064, False) * k * (np.hypot(x, y - .065) < .0315); return H_ * .0085, dict(ouro=np.where(k > 0, pa(.06, .16, H_), 1.0), linha=np.where(k > 0, pa(.16, .06, H_), 0))
    MC = mat(rot_x(-.10), (0, 1.690 + .163 * 1.10, -.004)); co = f.torno(pr, 720, coroa_).s(1.02, 1, 1.12).move(MC); X_ = [(0, 0), (.24, 0), (.40, .06), (.46, .34), (.52, .62), (.50, .74), (.44, .66), (.36, .40), (.20, .24), (0, .21)]
    ch = f.barro([TB([(-.092, .205, 0), (-.078, .165, 0), (-.040, .140, 0), (0, .134, 0), (.040, .140, 0), (.078, .165, 0), (.092, .205, 0)], [.006, .013, .017, .018, .017, .013, .006], 0), TB([(0, .13, 0), (0, .20, .0)], [.012, .010], .008), E((0, .222, 0), (.024, .026, .018), .008), TB([(0, .205, 0), (-.030, .235, 0), (-.046, .232, 0)], [.010, .009, .005], .006), TB([(0, .205, 0), (.030, .235, 0), (.046, .232, 0)], [.010, .009, .005], .006)], .0024, it=1).move(MC).marca(ouro=1)
    base = f.torno(f.perfil(('p', 0, -.03), ('p', .300, -.03), ('r', .306, -.024, .3), ('p', .300, .004), ('p', 0, .006), h=.004)[0], 300).marca(laje=1)
    return f.junta(corpo, av, bl, cinto, pele, *jo, *mangas, cb, *ca, *tr, co, ch, base)


ALTA = 1.52
def _imagem(tam):
    J = _senhora(); J = J.move(mat(t=(0, .03, 0))).move(mat(s=ALTA)); print('  barro %d, alto %.2f, larga %.2f' % (len(J.F), J.V[:, 1].max(), np.ptp(J.V[:, 0])), flush=True)
    lv = f.leve_de(J, 9800, .0090, angulo=64, peso=lambda V: np.where(V[:, 1] > 1.72 * ALTA, .16, np.where((V[:, 1] > 1.25 * ALTA) & (np.abs(V[:, 0]) > .25 * ALTA), .30, np.where(V[:, 2] < -.06 * ALTA, 1.6, .85)))); k = f.ilhas(lv.uv, lv.tri()); n = np.maximum(np.bincount(k), 1); co = np.array([np.bincount(k, lv.V[:, j]) for j in range(3)]) / n
    lv.uv = lv.uv * np.where((co[1] > 1.72 * ALTA) & (co[2] > .02) & (np.abs(co[0]) < .25), 1.9, np.where(co[2] < -.10 * ALTA, .62, 1.0))[k][:, None]; p = [Peca('senhora', J, lv, id=1, gaiola=.026)]; dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m, %d tri' % (dens, len(lv.tri())), flush=True)
    return p, f.grava(p, tam, ('ouro', 'linha', 'verm', 'pele', 'olho', 'labio', 'cabelo', 'blusa', 'aven', 'babado', 'rufo', 'bainha', 'prega', 'laje'), ao_longe=.7, ao_perto=.04), dens


@feito
def senhora(tam=1024):
    """Clay under slip and earth paint: the flesh pale rose, the jacket blue sown with cream dots, the flounces striped in red, ochre, blue and cream, the apron red with ochre scales; the borders, the beads and the crown gilt."""
    p, m, dens = assado('senhora', lambda: _imagem(tam)); T = t.Tela(m, dens); pa = f.passo; um = np.ones_like(T.P); q = T.P / ALTA; an = np.arctan2(q[..., 0], q[..., 2]); y = q[..., 1]; S = COR['creme']; tin = lambda c, r=.62, g=.14: t.tinta_terra(T, c, r, g, '#d9c4a0')
    ou = np.clip(T['ouro'], 0, 1) * (1 - T['pele']); ou = pa(.45, .60, ou); T.poe(tin(S)); T.poe(tin('#dfb692', .56, .05), T['pele']); T.poe(tin('#2a211c', .50, .05), T['cabelo'])
    k = np.round(T['babado']); w = T['rufo']; saia = (k > .5) * (1 - T['aven']) * (1 - np.clip(T['cabelo'] + T['pele'] + T['laje'], 0, 1)); cs = ((COR['vermelho'], S), (COR['azul'], COR['ocre']), (S, COR['vermelho']), (COR['ocre'], COR['azul']), (COR['vermelho'], S), (COR['azul'], S))
    for i, (a, b) in enumerate(cs):
        on = saia * (np.abs(k - i - 1) < .5); T.poe(tin(a), on); T.poe(tin(b), on * pa(.40, .44, w) * pa(.62, .58, w)); T.poe(tin(b), on * pa(.70, .73, w) * pa(.80, .77, w) * (T['prega'] > .5)); T.poe(tin(COR['ocre'] if a != COR['ocre'] else S), on * T['bainha'])
    bl = T['blusa']; T.poe(tin(COR['azul']), bl); u_, v_ = an * 9 / PI * 1.6, y / .040; pt = np.hypot((u_ + .5 * (np.floor(v_) % 2)) % 1 - .5, (v_ % 1 - .5)); T.poe(tin(S), bl * pa(.21, .17, pt)); T.poe(tin(COR['vermelho']), bl * pa(.08, .06, pt))
    av = T['aven']; T.poe(tin(COR['vermelho']), av); u_, v_ = an * 26 / TAU, y / .046; j = np.floor(v_); es = np.hypot(((u_ + .5 * (j % 2)) % 1 - .5) * 1.0, (v_ - j) * .62 - .02); T.poe(tin(COR['ocre']), av * pa(.40, .43, es) * pa(.52, .49, es)); T.poe(tin(S), av * pa(.13, .10, es)); T.poe(tin(COR['azul']), T['linha']); T.poe(tin(COR['vermelho']), T['verm'])
    T.poe(t.marmore(T, COR['gesso'], '#b99f7c', .55, .34, .34, .35), T['laje']); T.suja('#3a2414', .75, .12, np.where(ou > .5, .5, 1) * (1 - .55 * T['pele'])); T.gasta(.35, 1.10); T.poe(t.ouro(T, rug=.38, falha=.03, fundo='#6e2a12'), ou)
    T.poe((t.lin('#1a1210') * um, .36, 0.0, 0.0), T['olho'] * T['pele']); T.poe((t.lin('#a63a2a') * um, .5, 0.0, 0.0), T['labio'] * T['pele'] * .8); guarda('senhora', {'senhora': dict(t=T.fim(ao=.92))}, {'estatua-senhora': dict(lods=f.lods(p, frac=.13))})


def pacote(pasta=None):
    """The bench's own, with the tile and the mural that are not shapes."""
    from pacote import Pacote
    P = Pacote('classico'); P.mais = []
    for s in A.FEITO:
        if not os.path.exists(A.em(s + '.pkl')): print('sem', s); continue
        d = A.abre(s)
        for n, x in d['tex'].items(): P.tex(n, *A.leva(n if n != 'telha-templo' else 'telha', *x['t']), heroi=n in A.herois, q=A.Q[s], leve=True)
        for n, x in d['modelos'].items(): P.modelo(n, x.get('set', s), x['lods'], x.get('anc'))
        if s == 'telha': P.tile('telha-templo', 'telha-templo', (3.2, 3.2))
        if s == 'templo': P.mural('timpano', 'templo', uvde('timpano'), (6.7, 2.64))
    return P.grava(sufixo=A.sufixo, pasta=pasta)
A.pacote = pacote


if __name__ == '__main__': A.main()
