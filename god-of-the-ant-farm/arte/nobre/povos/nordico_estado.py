# nordico_estado: the ruler's own rooms and the treasury of the Norse palace — «a floresta entalhada», the lived half (planos/vitrine.md §9): the
# sea-chest bound in iron, the family's chests, the closed bed carved like a doorpost, the cradle, the bench of furs, the cupboard, the tables,
# the shelves let into carved posts, the strong door, and the small things of the state. The hall is oak and red; here every carved field
# has a ground of its own colour — chalk white, ochre, green, blue —, so that no brown stands on brown.
#   NOBRE_RASCUNHO=… VENV/bin/python arte/nobre/povos/nordico_estado.py cofre [cama …] [ver] [tinta] [raso]     (arte/nobre/LEIA.md)
#   … nordico_estado.py pacote          js/nobre-nordico-corte-3.js
# Quadro is its drawing board: a height, its paints, its iron; tabua and vazado lay it on a board, whole or cut out.
import math, os, sys
import numpy as np
from scipy import ndimage as nd
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.dirname(AQUI)) if p not in sys.path]
import forma as f, tinta as t, motivos as mo, relevo as rv
import nordico_b as nb
from atelie import Atelie
from cores import NORDICO as COR
from forma import Peca, TAU, mat, rot_x, rot_y, rot_z, v3, passo, le_img
RASO = nb.RASO; PI = math.pi; F32 = np.float32
A = Atelie('nordico', grupo='corte', sufixo='-3', herois=('cofre_e',), Q=dict(cofre_e=dict(a=42, n=36, o=32), pano_e=dict(a=32, n=24, o=22)), Q0=dict(a=34, n=26, o=22), relevo=dict(pano_e=.6)); feito, assado, guarda = A.feito, A.assado, A.guarda
# (the paints of the private rooms: the palette's own, a shade under the hall's fire)
VERM, OCRE, VERD, AZUL, CAL, PRET, MEL = '#8e2f20', '#c08c34', '#47623f', '#35506d', '#cbbd9c', COR['preto'], '#a06a35'
MASC = ('r', 'g', 'b', 'pt', 'ou', 'fe', 'et')      # (the paint and where it is; gold; iron; tin)


# ------------------------------ the drawing board ------------------------------
class Quadro:
    """w × h metres of a board's face, drawn from its lower left corner; 0 is the face itself, a field lies under it."""
    def __init__(s, w, h, ppm=620, seed=1):
        s.w, s.h = w, h; s.F = rv.Folha(w, h, ppm * (.6 if RASO else 1), 1, em_x=False, seed=seed); sh = s.F.z.shape; s.C = np.zeros((*sh, 3), F32); s.pt, s.ou, s.fe, s.et = [np.zeros(sh, F32) for _ in range(4)]; s.base = 0.0
        s.X, s.Y = np.meshgrid((np.arange(s.F.nx) + .5) / s.F.px, (s.F.ny - .5 - np.arange(s.F.ny)) / s.F.py)
    @property
    def z(s): return s.F.z
    def cor(s, m, c, k=1.0): m = np.asarray(m, F32) * k; s.C += (t.lin(c) - s.C) * m[..., None]; s.pt = np.maximum(s.pt, m) if c is not None else s.pt; return s
    def nu(s, m): s.pt *= 1 - m; return s                                                                        # (scraped to the wood)
    def campo(s, b=.02, fundo=.010, cor=VERM, r=(0, 0), filete=OCRE, forma=None, de=None):
        """A sunk field: b from the edge (or forma: its drawer; de: x0, y0, x1, y1), its ground painted, a line of another paint on its lip."""
        x0, y0, x1, y1 = de or (b, b, s.w - b, s.h - b); m = s.F.mascara(forma) if forma else ((s.X > x0) & (s.X < x1) & (s.Y > y0) & (s.Y < y1)).astype(F32); d = s.F.dist(m, teto=.02); fo = s.F.dist(m, True, teto=.02) if filete else None
        s.F.z = np.where(m > .5, -fundo * passo(0, fundo * .55, d), s.F.z); s.cor(m > .5, cor); s.base = -fundo; s.fdo = fundo
        if filete: s.cor((m < .5) & (fo < .0075) & (fo > .0015), filete); s.F.z -= .0011 * ((m < .5) & (np.abs(fo - .0092) < .0014))
        return s
    def fig(s, des, cor, alto=None, larg=.010, jeito='redondo', sobe=0.0, vao=.0022):
        """A figure standing on the field, up to the board's face and a little more; vao: the dark cut round it."""
        m = s.F.mascara(des) if callable(des) else des; k = (s.fdo * 1.02 if s.base else .004) if alto is None else alto; on = m > .5; q = s.F.secao(m, jeito, larg); f0 = nd.maximum_filter(on, max(3, int(2 * vao * s.F.px) | 1)) & ~on if vao else None
        if vao: s.F.z = np.where(f0, np.minimum(s.F.z, s.base - .0002), s.F.z)
        s.F.z = np.where(on, s.base + sobe + k * (.30 + .70 * q), s.F.z)
        if cor is None: s.nu(on)
        elif cor == 'ouro': s.ou[on] = 1; s.pt[on] = 0
        elif cor == 'ferro': s.fe[on] = 1; s.pt[on] = 0
        else: s.cor(on, cor)
        if cor != 'ouro': s.ou[on] = 0
        return s
    def risca(s, des, fundo=.0022, cor=PRET, k=.85): m = s.F.mascara(des); s.F.z -= m * fundo; s.cor(m, cor, k) if cor else None; return s
    def pinta(s, des, cor, k=1.0): return s.cor(s.F.mascara(des) if callable(des) else des, cor, k)
    def tece(s, fitas, cores, alto=None, conta=.045, risco=PRET):
        """Ribbons woven over and under each other (nordico_b.trama): cores, one a ribbon; the broad ones' contour black, their spine beaded with gold."""
        T = nb.trama(s.F, fitas, folga=2.2 / s.F.px); on = T['on'] > 0; k = alto or s.fdo * 1.05; s.F.z = np.where(on, s.base + T['h'] * k, s.F.z); lar = np.array([q['w'].max() for q in fitas])[np.maximum(T['k'], 0)]; au = np.abs(T['u'])
        for i, c in enumerate(cores):
            m = on & (T['k'] == i); s.nu(m) if c is None else s.cor(m, c)
        if risco: s.cor(on & (lar > .014) & (np.abs(au - .62) < .11), risco, .85)
        b = (lar > conta) & on; e = np.hypot(((T['s'] / (lar * .42) + .5) % 1 - .5) * lar * .42, T['u'] * lar / 2); c = b & (e < lar * .10); s.F.z += c * k * .10; s.ou[on] = 0; s.ou[c] = 1; s.pt[c] = 0; return s
    def fera(s, x, y, g, k, vira=False, cor=OCRE):
        q = nb.fera(x, y, g, k, vira); al = s.fdo if s.base else .008
        for a, h, l, c in (('lingua', .75, .03, VERM), ('crista', .95, .05, cor), ('queixo', 1.0, .06, cor), ('dente', .95, .02, CAL), ('cranio', 1.22, .10, cor), ('olho', 1.30, .04, CAL)): s.fig(q[a], c, h * al, l * k, vao=.0018 if a in ('cranio', 'queixo') else 0)
        s.risca(q['linha'], .0016); s.risca(q['iris'], .0014); return s
    def bicho(s, partes, x, y, k, vira=False, cores=None, g=0.0, sobe=0.0):
        """A beast of ribbons and patches (CAVALO, ALCE …): its parts from the far ones to the near; cores: another paint by the part's paint."""
        cores = cores or {}; P = lambda p: mo.poe(np.asarray(p, float), x, y, g, k, vira)
        for p in partes:
            tp, pts, w, c = p[:4]; c = cores.get(c, c); al = p[4] if len(p) > 4 else 1.0
            if tp == 'r': r = P(mo.curva(np.asarray(pts, float), 10, False)); ls = np.interp(np.linspace(0, 1, len(r)), np.linspace(0, 1, len(w)), w) * k; s.fig(lambda c_, q, r=r, ls=ls: c_.drawPath(mo.fita(r, ls), q), c, None if al == 1 else (s.fdo if s.base else .004) * al, max(.0035, max(w) * k * .42), sobe=sobe, vao=.0016)
            elif tp == 'f': r = P(mo.curva(np.asarray(pts, float), 8, True)) if w != 0 else P(pts); s.fig(lambda c_, q, r=r: c_.drawPath(mo.via(r, True), q), c, None if al == 1 else (s.fdo if s.base else .004) * al, max(.0035, .05 * k), sobe=sobe, vao=.0016)
            elif tp == 'l': r = P(mo.curva(np.asarray(pts, float), 10, False)); s.risca(lambda c_, q, r=r: c_.drawPath(mo.fita(r, [max(.0022, v * k) for v in w]), q), .0018, c)
            elif tp == 'e': a = np.asarray(pts, float); e = mo.espiral(a[0], a[1], a[2], a[2] * .2, a[3], a[4], 40); r = P(e); s.risca(lambda c_, q, r=r: c_.drawPath(mo.fita(r, [max(.0024, w * k)] * 2), q), .0020, c)
            elif tp == 'o': c0 = P([pts])[0]; s.fig(lambda c_, q: mo.disco(c_, q, *c0, w * k), c, (s.fdo if s.base else .004) * 1.12, w * k * .8, sobe=sobe, vao=0)
        return s
    def cordao(s, y, h, passo_=None, c1=OCRE, c2=VERM, x0=0, x1=None, em_pe=False):
        """A twisted rope along the board at y, h thick, its strands in two paints."""
        X, Y = (s.Y, s.X) if em_pe else (s.X, s.Y); x1 = x1 or (s.h if em_pe else s.w); d = (Y - y) / (h / 2); on = (np.abs(d) < 1) & (X > x0) & (X < x1); q = X / (passo_ or h * 1.1) + d * .38; z = np.sqrt(np.clip(1 - d ** 2, 0, 1)) * (.45 + .55 * np.abs(np.sin(q * PI)) ** .6); s.F.z = np.where(on, s.base + .001 + z * h * .24, s.F.z); s.cor(on & (np.floor(q) % 2 == 0), c1); s.cor(on & (np.floor(q) % 2 == 1), c2); return s
    def cinta(s, de, alto=.0035, w=None):
        """An iron strap laid flat (x0, y0, x1, y1), its edges beaten thin."""
        x0, y0, x1, y1 = de; d = np.minimum.reduce([s.X - x0, x1 - s.X, s.Y - y0, y1 - s.Y]); on = d > 0; s.F.z = np.where(on, np.maximum(s.F.z, 0) + alto * passo(0, .0045, d), s.F.z); s.fe[on] = 1; s.pt[on] = 0; s.ou[on] = 0; s.et[on] = 0; return s
    def ferro(s, pts, w, alto=.0055):
        """A strap that follows a line and thins: a scroll of the smith."""
        r = f.reparte(np.asarray(pts, float), max(8, int(np.hypot(*np.diff(np.asarray(pts, float), axis=0).T).sum() / .002))); w = np.interp(np.linspace(0, 1, len(r)), np.linspace(0, 1, np.size(w)), np.ravel(w)); m = s.F.mascara(lambda c, p: c.drawPath(mo.fita(r, w), p)); on = m > .5; s.F.z = np.where(on, np.maximum(s.F.z, 0) + alto * s.F.secao(m, 'redondo', max(.003, w.max() * .45)), s.F.z); s.fe[on] = 1; s.pt[on] = 0; s.ou[on] = 0; return s
    def pregos(s, ps, r=.0055, alto=.0040, et=1):
        """Nails: low round heads, tinned (or iron)."""
        z0 = s.F.z.copy()
        for x, y in ps:
            i0, i1 = np.searchsorted(s.X[0], [x - r, x + r]); j1, j0 = s.F.ny - np.searchsorted(s.Y[::-1, 0], [y - r, y + r]); sl = (slice(j0, j1), slice(i0, i1)); d = np.hypot(s.X[sl] - x, s.Y[sl] - y) / r; on = d < 1; s.F.z[sl] = np.where(on, z0[sl] + alto * np.sqrt(np.clip(1 - d ** 2, 0, 1)) + .0008, s.F.z[sl]); s.et[sl] = np.where(on, float(et), s.et[sl]); s.fe[sl] = np.where(on, 1 - float(et), s.fe[sl]); s.pt[sl] = np.where(on, 0, s.pt[sl])
        return s
    def frinchas(s, n, k=.0022, em_x=True, mask=1.0):
        """The joints between n boards that lie along x (or stand)."""
        q = (s.Y / s.h if em_x else s.X / s.w) * n; d = np.abs(q - np.round(q)) * (s.h if em_x else s.w) / n; m = passo(.0035, .0008, d) * ((np.round(q) > 0) & (np.round(q) < n)) * mask; s.F.z -= k * m; s.C *= (1 - .8 * m)[..., None]; return s
    def ma(s): s._m = dict(r=s.C[..., 0], g=s.C[..., 1], b=s.C[..., 2], pt=s.pt, ou=s.ou, fe=s.fe, et=s.et); return s._m
    def le(s, x, y):
        M = getattr(s, '_m', None) or s.ma(); g = lambda I: le_img(I, x, y, s.w, s.h, False); return g(s.F.z), {k: g(v) for k, v in M.items()}
    def folha(s, fo):
        """The board under a raking light, to look at before it goes on anything."""
        from PIL import Image; H = s.F.z; p = s.F.px; gy, gx = np.gradient(H * p); N = f.nrm(np.stack([-gx, gy, np.ones_like(H)], -1)); L = np.clip(N @ f.nrm(v3(-.5, .62, .6)), 0, 1); oc = np.clip(1 - (nd.gaussian_filter(H, p * .006) - H) / .008, .25, 1); C = t.lin('#8a5a30') * (1 - s.pt[..., None]) + s.C * s.pt[..., None]
        for m, c in ((s.ou, (.85, .55, .16)), (s.fe, (.10, .10, .10)), (s.et, (.62, .62, .60))): C = C + (np.array(c) - C) * m[..., None]
        Image.fromarray(np.uint8(t.srgb(C * (.28 + 1.5 * L[..., None]) * oc[..., None]) * 255)).save(fo); return s


# ------------------------------ the beasts, one long, feet at y 0, looking to +x ------------------------------
# ('r' a swelling ribbon, 'f' a patch, 'l' a cut line, 'e' a joint's spiral (x, y, r, from, turns), 'o' a disc)
_ol = lambda x, y, r=.018: [('o', (x, y), r * 1.5, 'claro'), ('o', (x + .002, y), r * .75, PRET)]
CAVALO = [('r', [(.10, .66), (-.03, .74), (-.14, .66), (-.20, .50), (-.27, .40)], [.03, .06, .07, .05, .004], 'crina', .7), ('r', [(.10, .64), (-.02, .66), (-.10, .54), (-.12, .38), (-.18, .28)], [.03, .055, .06, .04, .004], 'crina', .8),
          ('r', [(.16, .58), (.06, .42), (-.04, .32), (-.13, .15), (-.17, .10)], [.15, .085, .045, .040, .055], 'corpo', .62), ('r', [(.60, .56), (.78, .52), (.89, .42), (.84, .28), (.80, .24)], [.12, .070, .042, .038, .055], 'corpo', .62),
          ('r', [(.66, .60), (.71, .74), (.74, .86), (.72, .97)], [.05, .10, .09, .02], 'crina', .55), ('r', [(.08, .60), (.20, .655), (.40, .60), (.56, .62), (.68, .76), (.76, .915)], [.08, .235, .185, .225, .165, .095], 'corpo'), ('r', [(.735, .92), (.82, .905), (.92, .81), (.965, .755)], [.09, .115, .078, .066], 'corpo', 1.1), ('r', [(.755, .955), (.745, 1.05)], [.042, .004], 'corpo', 1.1),
          ('r', [(.17, .60), (.25, .42), (.13, .29), (.10, .11), (.15, .02)], [.20, .115, .052, .042, .055], 'corpo', 1.08), ('r', [(.60, .58), (.70, .42), (.66, .27), (.56, .17), (.53, .12)], [.14, .075, .045, .040, .056], 'corpo', 1.08),
          *[('r', [(.645 + .032 * i, .72 + .062 * i), (.585 + .030 * i, .76 + .060 * i), (.545 + .034 * i, .70 + .064 * i)], [.040, .040, .004], 'crina', 1.15) for i in range(4)],
          ('e', (.205, .60, .075, 0, 1.4), .013, PRET), ('e', (.585, .60, .070, 2., 1.4), .013, PRET), ('l', [(.73, .86), (.76, .96)], [.012, .010], PRET), ('l', [(.93, .755), (.955, .785)], [.010, .008], PRET), *_ol(.825, .905)]
ALCE = [('r', [(.16, .64), (.05, .45), (.02, .28), (-.05, .06), (-.04, .0)], [.14, .075, .042, .036, .05], 'corpo', .62), ('r', [(.62, .64), (.76, .52), (.84, .36), (.76, .22), (.73, .17)], [.13, .065, .040, .034, .052], 'corpo', .62),
        ('f', [(.70, 1.00), (.62, 1.12), (.66, 1.30), (.70, 1.20), (.78, 1.34), (.79, 1.20), (.90, 1.30), (.87, 1.16), (1.0, 1.20), (.92, 1.06), (.82, .98)], 1, 'chifre', .7),
        ('r', [(.03, .66), (.18, .69), (.40, .69), (.58, .76), (.72, .84)], [.09, .235, .235, .275, .16], 'corpo'), ('r', [(.03, .72), (-.02, .66)], [.045, .01], 'corpo'), ('r', [(.70, .86), (.82, .87), (.94, .79), (1.02, .715)], [.13, .115, .085, .092], 'corpo', 1.1), ('r', [(.78, .80), (.775, .70), (.80, .64)], [.045, .05, .006], 'crina', 1.1), ('r', [(.71, .91), (.62, .955), (.58, .93)], [.04, .05, .004], 'corpo', 1.12),
        ('f', [(.735, .93), (.60, 1.00), (.42, 1.04), (.30, 1.00), (.35, 1.08), (.26, 1.13), (.38, 1.15), (.34, 1.25), (.46, 1.20), (.47, 1.31), (.56, 1.20), (.63, 1.27), (.66, 1.13), (.76, 1.00)], 1, 'chifre', 1.1),
        ('r', [(.16, .64), (.24, .44), (.15, .30), (.18, .08), (.21, .0)], [.21, .10, .046, .038, .052], 'corpo', 1.08), ('r', [(.60, .66), (.63, .44), (.61, .26), (.62, .06), (.64, .0)], [.16, .078, .046, .038, .052], 'corpo', 1.08),
        ('e', (.19, .655, .075, 0, 1.4), .012, PRET), ('e', (.595, .70, .080, 2., 1.4), .012, PRET), ('l', [(.985, .70), (1.03, .725)], [.010, .008], PRET), ('l', [(.44, 1.08), (.56, 1.07), (.66, 1.03)], [.006, .010, .012], PRET), *_ol(.835, .885, .016)]
CORVO = [('r', [(.02, .30), (-.14, .20), (-.26, .13)], [.10, .11, .07], 'corpo', .7), ('r', [(.06, .33), (.22, .38), (.42, .44), (.58, .58), (.66, .72)], [.09, .22, .30, .22, .15], 'corpo'), ('o', (.675, .755), .092, 'corpo'), ('r', [(.72, .765), (.85, .755), (.965, .685)], [.10, .075, .004], 'bico', 1.1),
         ('r', [(.40, .32), (.42, .16), (.40, .02)], [.075, .034, .024], 'bico', .8), ('r', [(.40, .02), (.50, .0)], [.026, .008], 'bico', .8), ('r', [(.40, .02), (.32, .0)], [.026, .008], 'bico', .8), ('r', [(.28, .30), (.28, .14), (.25, .02)], [.075, .034, .024], 'bico', .7), ('r', [(.25, .02), (.35, .0)], [.026, .008], 'bico', .7),
         ('f', [(.60, .60), (.44, .63), (.22, .54), (.02, .36), (-.18, .17), (.02, .23), (.24, .29), (.46, .36), (.58, .46)], 1, 'asa', 1.12), *[('l', [(.44 - .07 * i, .545 - .035 * i), (.25 - .075 * i, .42 - .045 * i), (.05 - .06 * i, .27 - .03 * i)], [.014, .012, .006], PRET) for i in range(3)], ('e', (.485, .52, .072, .5, 1.5), .014, PRET), ('l', [(.73, .745), (.93, .70)], [.008, .005], PRET), *_ol(.69, .775, .017)]
SALMAO = [('f', [(.06, .50), (-.13, .68), (-.10, .50), (-.13, .32)], 1, 'barba', .8), ('f', [(.42, .60), (.50, .74), (.60, .70), (.62, .60)], 1, 'barba', .7), ('f', [(.60, .42), (.52, .28), (.46, .30), (.50, .44)], 1, 'barba', .7), ('f', [(.28, .44), (.20, .33), (.17, .36), (.20, .46)], 1, 'barba', .7), ('r', [(-.02, .50), (.10, .50), (.34, .515), (.60, .515), (.82, .50), (.98, .475)], [.10, .085, .20, .25, .20, .05], 'corpo'),
          ('l', [(.74, .61), (.70, .51), (.74, .41)], [.008, .016, .008], PRET), ('l', [(.93, .465), (.86, .475)], [.007, .009], PRET), *[('l', [(.12 + .085 * i, .56 + .012 * min(i, 4)), (.155 + .085 * i, .515), (.12 + .085 * i, .47 - .012 * min(i, 4))], [.004, .009, .004], PRET) for i in range(7)], *_ol(.85, .525, .015)]


def onda(q, x0, x1, y, amp, passo_, cor, w=.009):
    """The sea: a line that curls at each crest."""
    n = max(1, int(round((x1 - x0) / passo_))); p = (x1 - x0) / n
    for i in range(n): a = x0 + i * p; e = mo.espiral(a + p * .66, y + amp * .52, amp * .50, amp * .12, -PI * .55, 1.25, 26); c = np.concatenate([[(a - p * .10, y - amp * .34), (a + p * .22, y - amp * .40), (a + p * .45, y - amp * .16)], [(a + p * .66 + amp * .52, y + amp * .30)], e[4:]]); q.fig(lambda c_, p_, c=c: c_.drawPath(mo.fita(mo.curva(c[:4], 8, False), [w * .5, w, w * 1.15, w]), p_), cor, vao=0); q.fig(lambda c_, p_, e=e: c_.drawPath(mo.fita(e, [w * .9, w * .5]), p_), cor, vao=0)
    return q


def barco(q, x, y, k, casco=MEL, vela=(VERM, CAL), escudos=(OCRE, PRET, CAL, VERM)):
    """The longship, k from stem to stern, its keel at y: the striped sail full of wind, its shields along the rail, its stems curled."""
    P = lambda p: np.asarray(p, float) * k + [x, y]; r = lambda p, w, c, al=None, ln=None: q.fig(lambda c_, p_: c_.drawPath(mo.fita(P(mo.curva(np.asarray(p, float), 12, False)), [v * k for v in w]), p_), c, al, ln or max(.003, max(w) * k * .3), vao=.0014)
    d = q.fdo; v = P(mo.curva(np.array([(-.245, .60), (0, .625), (.245, .60), (.285, .45), (.275, .275), (.0, .225), (-.235, .275), (-.205, .45)]), 10, True)); r([(0, .12), (.004, .74)], [.022, .016], None, d * .5); m = q.F.mascara(lambda c, p: c.drawPath(mo.via(v, True), p)); q.fig(m, vela[1], d * 1.05, .06 * k); li = np.floor(((q.X - x) / k - .02 * np.sin(((q.Y - y) / k - .24) * 9)) / .066 + .5) % 2; q.cor((m > .5) * (li > .5), vela[0]); q.risca(lambda c, p: [c.drawPath(mo.fita(P([(-.215 + .003, .60 - .12 * j - .02), (.03, .605 - .125 * j), (.27, .59 - .115 * j - .02)]), [.004 * k + .001] * 2), p) for j in (1, 2)], .0012, PRET, .5); r([(-.265, .612), (0, .636), (.265, .612)], [.014, .026, .014], None, d * 1.2)
    for a, b in (((0, .74), (-.46, .27)), ((0, .74), (.46, .27)), ((-.235, .275), (-.36, .13)), ((.275, .275), (.34, .13))): q.fig(lambda c, p, a=a, b=b: c.drawPath(mo.fita(P([a, b]), [.0055 * k + .0008] * 2), p), OCRE, d * .45, .002, vao=0)
    for s in (1, -1): e = mo.espiral(.470 * s, .335, .062, .010, PI if s < 0 else 0, 1.5 * s, 44)[::-1]; r([*e[::6], (.545 * s if False else .535 * s, .30), (.500 * s, .17), (.42 * s, .10)], [.010, .020, .026, .034, .042], casco, d * .95)
    r([(-.50, .215), (-.40, .105), (-.20, .045), (0, .030), (.20, .045), (.40, .105), (.50, .215)], [.030, .095, .125, .130, .125, .095, .030], casco)
    for j in range(3): q.risca(lambda c, p, j=j: c.drawPath(mo.fita(P(mo.curva(np.array([(-.47, .185 - .012 * j), (-.38, .110 - .030 * j), (-.20, .058 - .030 * j), (0, .044 - .030 * j), (.20, .058 - .030 * j), (.38, .110 - .030 * j), (.47, .185 - .012 * j)]), 10, False)), [.0032 * k + .0008] * 2), p), .0014)
    for j in range(8): a = -.315 + .09 * j; c0 = P([(a, .098 + .085 * (abs(a) / .315) ** 2.2)])[0]; q.fig(lambda c, p, c0=c0: mo.disco(c, p, *c0, .044 * k), escudos[j % 4], d * 1.22, .03 * k, vao=.001); q.fig(lambda c, p, c0=c0: mo.disco(c, p, *c0, .013 * k), 'ouro' if k > .5 else PRET, d * 1.35, .01 * k, vao=0)
    return q


def climbing(q, x, y, H, vira=False, larg=1.0, cores=(CAL, OCRE), k=1.0, risco=PRET):
    """The great beast of nordico_b on end, H tall, its foot at (x, y)."""
    fs, hs = nb.gira(*nb.grande_bicho(0, 0, H, False, 1.12 * k), x + (.21 * H * larg if not vira else -.21 * H * larg), y, vira); m = x; fs = [{**a, 'p': (a['p'] - [m, 0]) * [larg, 1] + [m, 0]} for a in fs]
    q.tece(fs, [cores[0], cores[0], cores[0], cores[0], cores[1]], risco=risco); [q.fera((a - m) * larg + m, b, g, kk * 1.15, v, cores[0]) for a, b, g, kk, v in hs]; return q


# ------------------------------ boards, skins, and the painter ------------------------------
def alta(w, h, d, qs, r=.0035, fino=.0026, grosso=.022):
    """The high board: each face as fine as its drawing asks. A drawing's right and up: the front's +x, +y; the top's as seen from the front."""
    out = []; fino = fino * (1.7 if RASO else 1)
    for fa in 'xXyYzZ':
        ax = 'xyz'.index(fa.lower()); sg = 1 if fa.isupper() else -1; D = np.array([w, h, d]) / 2; n = np.zeros(3); n[ax] = sg; a, b = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]; ua = np.zeros(3); ua[a] = 1; ub = np.zeros(3); ub[b] = 1; q = (qs or {}).get(fa)
        if np.dot(np.cross(ua, ub), n) < 0: ua = -ua
        def eixo(L): m = int(max(4, 2 * L / (fino if q else grosso))); e = np.linspace(-L + r, L - r, m); s = np.linspace(0, 1, 5)[:-1]; return np.concatenate([-L + r * s, e, L - r * s[::-1]])
        X, Y = np.meshgrid(eixo(D[a]), eixo(D[b]), indexing='ij'); cx, cy = np.clip(X, -D[a] + r, D[a] - r), np.clip(Y, -D[b] + r, D[b] - r); nn = f.nrm((X - cx)[..., None] * ua + (Y - cy)[..., None] * ub + n * r); P = cx[..., None] * ua + cy[..., None] * ub + n * (D[ax] - r) + nn * r; M = {k: 0 * X for k in MASC}
        if q: x, y = (-X, -Y) if fa == 'Y' else (X, Y); e, M = q.le(x + q.w / 2, y + q.h / 2); P = P + n * e[..., None]
        out.append(f.grade(P, A={k: np.broadcast_to(v, X.shape).ravel() for k, v in M.items()}))
    return f.junta(out)


class Movel:
    """One model being made: its pieces, each with its far level said by hand where it is a board (a decimation takes a chest apart)."""
    def __init__(s, nome): s.nome, s.p, s.anc = nome, [], {}
    def __iter__(s): return iter(s.p)
    def tabua(s, n, w, h, d, onde, qs=None, id=1, peso=1.0, faces='xXyYzZ', r=.005, g=None, longe=True, avesso=0):
        """onde: its middles (a point, or a matrix); avesso: its plain back a piece of its own, that takes that much less of the picture."""
        if avesso: s.tabua(n + '-av', w, h, d, onde, None, id, avesso, 'z', r, .005, True)
        b = f.caixa(w, h, d, r, faces=faces); q = Peca(s.nome + '-' + n, alta(w, h, d, qs), b, [o if np.shape(o) == (4, 4) else mat(None, o) for o in onde], id=id, gaiola=g or (.010 if qs else .005), peso=peso, modelo=s.nome); q.de_longe(f.caixa(w, h, d, 0, faces=faces)) if longe else None; s.p.append(q); return s
    def vazado(s, n, q, contorno, esp, onde, id=2, quinas=60, miolo=5, peso=1.0, verso=True, g=.012, borda=.010):
        """A board cut to an outline, drawn on both faces."""
        m = q.F.mascara(contorno) > .5; l, k = nd.label(m); m = l == 1 + np.argmax(np.bincount(l.ravel())[1:]); D = f.distancia(nd.gaussian_filter(m.astype(F32), 1.2) > .5, q.w); a, b = f.recorte(q.F.z * passo(0, borda, D), D, q.w, q.h, esp, quinas, miolo, .0030 if not RASO else .005, verso, q.ma()); s.p.append(Peca(s.nome + '-' + n, a, b, [o if np.shape(o) == (4, 4) else mat(None, o) for o in onde], id=id, gaiola=g, peso=peso, modelo=s.nome)); return s
    def pele(s, n, fn, W, H, us, vs, q=None, rel=None, id=1, peso=1.0, g=.010, fora=None, ang=60, fino=.0030, onde=None, longe=None):
        """A skin by its points fn(u, v), W × H metres of picture; q: what is drawn on it; rel(x, y) → (metres, {mask}); fora: a point inside, that its face turns away from. us, vs: the light one's lines; longe: the far one's (every how many)."""
        fino = fino * (1.7 if RASO else 1); us, vs = [np.linspace(0, 1, k) if np.isscalar(k) else np.asarray(k, float) for k in (us, vs)]
        def faz(u_, v_, alto):
            U, V = np.meshgrid(u_, v_, indexing='ij'); P = fn(U, V); du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = f.nrm(np.cross(du, dv)); c = P.reshape(-1, 3) - np.asarray(fora if fora is not None else P.reshape(-1, 3).mean(0) - [0, 1, 0]); sg = np.sign((N.reshape(-1, 3) * c).sum(1).sum()) or 1; M = {}
            if alto: e, M = q.le(U * W, V * H) if q else rel(U * W, V * H); P = P + N * sg * np.asarray(e)[..., None]; M = {k: np.broadcast_to(M.get(k, 0.), U.shape).ravel() for k in MASC}
            return f.grade(P, uv=np.stack([U * W, V * H], -1), A=M, vira=sg < 0)
        a = faz(np.linspace(0, 1, max(8, int(W / fino))), np.linspace(0, 1, max(8, int(H / fino))), True); b = f.fecha_normais(faz(us, vs, False), ang); p = Peca(s.nome + '-' + n, a, b, onde and [o if np.shape(o) == (4, 4) else mat(None, o) for o in onde], id=id, gaiola=g, peso=peso, modelo=s.nome)
        if longe: p.de_longe(f.fecha_normais(faz(us[::longe[0]], vs[::longe[1]], False), ang))
        s.p.append(p); return s
    def torno(s, n, pf, onde, id=2, lados=12, peso=1.0, relevo=None, cores=None, g=.008):
        """Turned wood (or cast): pf its corners (_, radius, height), the foot first; cores: [(y0, y1, paint)] of its rings."""
        P = np.array([(q[1], q[2]) for q in pf], float); P = f.reparte(P, max(24, int(np.hypot(*np.diff(P, axis=0).T).sum() / .0022))); L = f.torno_leve(np.array([(q[1], q[2]) for q in pf]), lados)
        def re(U, V, a, y):
            M = {k: 0. * a for k in MASC}
            for y0, y1, c in cores or ():
                on = ((y > y0) & (y < y1)).astype(float); c3 = t.lin(c) if c not in ('ouro', 'ferro') else (0, 0, 0)
                for k, v in zip('rgb', c3): M[k] = np.where(on > 0, v, M[k])
                M['pt'] = np.where(on > 0, float(c not in ('ouro', 'ferro')), M['pt']); M['ou'] = np.where(on > 0, float(c == 'ouro'), M['ou']); M['fe'] = np.where(on > 0, float(c == 'ferro'), M['fe'])
            return (relevo(U, V, a, y) if relevo else 0 * a), M
        s.p.append(Peca(s.nome + '-' + n, f.torno(P, 160, re), L, [o if np.shape(o) == (4, 4) else mat(None, o) for o in onde], id=id, gaiola=g, peso=peso, modelo=s.nome)); return s
    def solto(s, n, ab, onde, id=4, g=.008, peso=1.0): a, b = ab; [a.marca(**{k: 0.}) for k in MASC if k not in a.A]; s.p.append(Peca(s.nome + '-' + n, a, b, [o if np.shape(o) == (4, 4) else mat(None, o) for o in onde], id=id, gaiola=g, peso=peso, modelo=s.nome)); return s
    frac = .22
    def lods(s): return f.lods(s.p, frac=s.frac)
    def tri(s): return sum(len(q.leve.tri()) * len(q.vezes) for q in s.p)


def assa(ms, tam, longe=.22, perto=.022):
    tam = tam // 2 if RASO else tam; tudo = [q for m in ms for q in m.p]; dens = f.empacota(tudo, tam, 4); print('  %.0f pontos/m, %s' % (dens, {m.nome: m.tri() for m in ms}), flush=True); return ms, f.grava(tudo, tam, MASC, ao_longe=longe, ao_perto=perto), dens


# (what a piece is of: 1 2 3 oak along x, y, z; 11 12 13 the same tarred; 21 22 23 pale pine; 4 iron; 5 wool; 6 fur; 7 straw; 8 rope and hide; 9 gilt)
EIXO = {1: (1, 0, 0), 2: (0, 1, 0), 3: (0, 0, 1)}
def pinta(T, s=0):
    P = T.P; E = np.zeros(P.shape, F32); E[..., 1] = 1
    for k, e in EIXO.items():
        for d in (0, 10, 20): E[T.ids == k + d] = e
    T.poe(t.madeira(T, E, '#9a6438', '#5c371e', .010, .48, s, .6)); T.poe(t.madeira(T, E, '#5e3a20', '#26150b', .010, .50, s + 1, .6), T.id(11, 12, 13)); T.poe(t.madeira(T, E, '#b98a52', '#83552a', .012, .56, s + 2, .5), T.id(21, 22, 23)); n = t.ruido(P, .30, s + 9, 3); T.cor = T.cor * (.80 + .40 * n)[..., None]
    fe, et, ou = [passo(.35, .65, T[k]) for k in ('fe', 'et', 'ou')]; fe = np.maximum(fe, T.id(4)) * (1 - passo(.3, .5, et)); ou = np.maximum(ou, T.id(9)); mad = 1 - T.id(4, 5, 6, 7, 8, 9)
    # the paints: earth and chalk, uneven from the brush, gone where a hand or a knee has passed
    pt = np.clip(T['pt'], 0, 1); m = np.stack([T['r'], T['g'], T['b']], -1); m = np.clip(m / np.maximum(pt, .25)[..., None], 0, 1); k = passo(.35, .62, T.sob(pt, np.maximum(ou, fe).astype(F32))) * mad; n = t.ruido(P, .05, s, 4); b = t.ruido(P, .005, s + 1, 2); g = np.clip(T.aresta * 1.15 + passo(.70, .80, t.ruido(P, .03, s + 2, 4)) * .8, 0, 1) * passo(.32, .68, t.ruido(P, .2, s + 3, 2)); c = m * (1 + (n[..., None] - .5) * .42) * (1 + (b[..., None] - .5) * .18); T.poe((c, .60 + .12 * n, 0., .0002 + (b - .5) * .0001), k * (1 - .72 * passo(.35, .65, g)))
    T.suja('#160d07', .62, .12, mask=mad); T.gasta(.62, 1.55, -.10, mad)
    # wool, fur, straw, rope
    la = T.id(5); q = t.ruido(P, .004, s + 4, 1); T.poe((m * (1 + (n[..., None] - .5) * .24) * (1 + (q[..., None] - .5) * .30) * (1 - .45 * T.fundo[..., None]), .93, 0., (q - .5) * .0004), la * passo(.2, .5, pt)); pe = T.id(6); a = np.clip((T['pt'] - .25) / .75, 0, 1); e = np.clip(passo(.10, .92, a) * (1 - .35 * T.fundo), 0, 1); T.poe((m * (.44 + .84 * e[..., None]) * (.90 + .20 * n[..., None]), .84, 0., .0002), pe)
    pa = T.id(7); a = T['r']; q = t.ruido(P, .02, s + 7, 3); T.poe((t.mist(t.lin('#7d5a26'), t.lin('#d9b766'), np.clip(passo(.1, .9, a) * (.6 + .8 * q), 0, 1)), .74, 0., 0.), pa); co = T.id(8); T.poe((t.mist(t.lin('#6a4a28'), t.lin('#b08a55'), q) * (1 - .6 * T.fundo[..., None]), .85, 0., 0.), co)
    nb.forjado(T, fe, s); ar = passo(.2, 1.2, T.aresta) * fe; T.cor = t.mist(T.cor, F32((.42, .40, .37)), ar * .7); T.rug = t.mist(T.rug, .30 + 0 * T.rug, ar); T.suja('#120c08', .5, .1, mask=fe); T.poe((F32((.60, .585, .55)) * (.8 + .4 * n[..., None]), .30, 1., 0.), passo(.35, .65, T['et'])); T.poe(t.ouro(T, rug=.32, falha=.03), ou); return T


def fecha(T): return T.fim(ao=.92)
def entrega(set_, ms, T): guarda(set_, {set_: dict(t=fecha(T))}, {m.nome: dict(lods=m.lods(), anc=m.anc or None) for m in ms if m.nome not in FORA})
FORA = ('banco-pele', 'banco-pele-2', 'banco-la')   # (in the picture, not in the pack: the recipe lays whole hides and bolsters on the long seats, D-1094)
ry = lambda a, x=0, y=0, z=0: mat(rot_y(a), (x, y, z))
ret = lambda x0, y0, x1, y1: (lambda c, p: mo.ret(c, p, x0, y0, x1, y1))


# ------------------------------ the sea-chest ------------------------------
def fiada(x0, x1, y, n): return [(x, y) for x in np.linspace(x0, x1, n)]
def cofre():
    """.70 × .60 × .70: ends of one thick board that go down to the floor as feet, sides leaning in, the lid one half of a barrel; the straps of iron
    run up the front and over the lid, two rows of tinned nails to each; the lock as big as a hand, gilt."""
    m = Movel('cofre'); B = (.036, .232, .398, .594); w = .630  # (the straps' middles, from the left)
    q = Quadro(w, .372, 760, 1); [q.campo(.0, .010, VERM, filete=None, de=(a + .024, .038, b - .024, .334)) for a, b in ((B[0], B[1]), (B[2], B[3]))]; q.campo(0, .006, VERD, filete=None, de=(B[1] + .022, .038, B[2] - .022, .334)); q.fdo = .010; q.base = -.010
    climbing(q, .134, .040, .290, True, .92, (CAL, OCRE), 1.0); climbing(q, w - .134, .040, .290, False, .92, (CAL, OCRE), 1.0); q.base = 0
    q.cinta((0, .002, w, .034)); q.cinta((0, .338, w, .370)); [q.cinta((x - .021, 0, x + .021, .372), .0048) for x in B]; [q.pregos([(x + s * .0105, y) for y in np.linspace(.018, .354, 15)], .0052) for x in B for s in (-1, 1)]; [q.pregos(fiada(a + .034, b - .034, y, 7 if b - a < .18 else 8), .0046) for a, b in zip(B[:-1], B[1:]) for y in (.018, .354)]
    in_ = math.atan2(.018, .372); m.tabua('frente', w, .372, .030, [mat(rot_x(-in_), (0, .262, .2505)), mat(rot_y(PI) @ rot_x(-in_), (0, .262, -.2505))], {'Z': q}, 11, faces='xXyYZ', r=.004, peso=1.15)
    # the ends: a whale rolls in the sea under a braid
    q = Quadro(.560, .452, 700, 2); q.campo(0, .009, CAL, filete=OCRE, forma=lambda c, p: c.drawPath(mo.via([(.052, .118), (.508, .118), (.488, .418), (.072, .418)], True), p)); climb = nb.grande_bicho(.112, .148, .335, False, 1.12); q.tece([{**a, 'p': (a['p'] - [0, .148]) * [1, 1.45] + [0, .148]} for a in climb[0]], [VERM, VERM, VERM, VERM, VERD]); [q.fera(x, (y - .148) * 1.45 + .148, g, k * 1.05, v, VERM) for x, y, g, k, v in climb[1]]
    fo = lambda c, p: c.drawPath(mo.via([(0, 0), (.150, 0), (.165, .045), (.215, .078), (.280, .086), (.345, .078), (.395, .045), (.410, 0), (.560, 0), (.536, .452), (.024, .452)], True), p); q.fdo = .006; q.fig(lambda c, p: (mo.disco(c, p, .28, .398, .030), mo.ret(c, p, .262, .398, .298, .436)), 'ferro', .012, .008); q.pregos([(.28, .426)], .005)
    m.vazado('ponta', q, fo, .036, [ry(PI / 2, .316), ry(-PI / 2, -.316)], quinas=30, miolo=4)
    # the lid: half a barrel, four long beasts
    a_, b_ = .286, .232; an = np.linspace(0, PI, 400); el = np.stack([a_ * np.cos(an), b_ * np.sin(an) ** .92], 1); s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(el, axis=0).T))]); L = s_[-1]; q = Quadro(.690, L, 700, 3); BL = [x + .030 for x in B]; q.F.z += .0
    q.campo(0, .010, CAL, filete=None, de=(.0, .036, .690, L - .036)); q.fdo = .010
    for (a, b, cs, co) in ((BL[0], BL[1], (VERM, VERD), 0), (BL[1], BL[2], (AZUL, OCRE), 1), (BL[2], BL[3], (VERM, VERD), 0)):
        c = (a + b) / 2; [climbing(q, c, y0, (L - .12) / 2 - .01, (i + co) % 2 == 1 if a < .3 else (i + co) % 2 == 0, .80, cs, .92) for i, y0 in enumerate((.050, L / 2 + .010))]
    q.base = 0; q.cinta((0, .0, .690, .032)); q.cinta((0, L - .032, .690, L)); [q.cinta((x - .021, 0, x + .021, L), .0048) for x in BL]; [q.pregos([(x + s * .0105, y) for y in np.linspace(.018, L - .018, 31)], .0052) for x in BL for s in (-1, 1)]; [q.cinta((x0, 0, x1, L), .0030) for x0, x1 in ((0, .012), (.678, .690))]; [q.pregos(fiada(a + .034, b - .034, y, 7 if b - a < .18 else 8), .0046) for a, b in zip(BL[:-1], BL[1:]) for y in (.016, L - .016)]
    lid = lambda U, V: (lambda s: np.stack([(U - .5) * .690, .452 + np.interp(s, s_, el[:, 1]), np.interp(s, s_, el[:, 0])], -1))(V * L); m.pele('tampa', lid, .690, L, 4, 29, q, id=1, fora=(0, .35, 0), longe=(3, 4), peso=1.15, ang=50)
    q = Quadro(.548, .222, 600, 4); arco = lambda k: (lambda c, p: c.drawPath(mo.via([(.274 + (.274 - k) * math.cos(a), k + (.222 - 2 * k) * math.sin(a) ** .92) for a in np.linspace(0, PI, 60)], True), p)); q.campo(0, .008, VERM, forma=arco(.026)); q.bicho(SALMAO, .148, -.022, .250, False, dict(corpo=CAL, barba=OCRE, claro=PRET)); m.vazado('testa', q, arco(0), .022, [ry(PI / 2, .322, .452), ry(-PI / 2, -.322, .452)], quinas=26, miolo=3, peso=.9)
    m.tabua('fundo', .60, .02, .48, [(0, .088, 0)], None, 11, .3, faces='y', r=0); m.tabua('aba', .676, .016, .552, [(0, .450, 0)], None, 11, .3, faces='xXzZ', r=0)
    # the lock: a pierced disc, two beasts at its sides, the hasp come down from the lid
    q = Quadro(.150, .190, 1300, 5); q.base = 0; q.fdo = .006; X, Y = q.X - .075, q.Y - .078; d = np.hypot(X, Y); a = np.arctan2(Y, X); q.ou[:] = 1; q.F.z += .0045 * passo(.066, .058, d) * passo(.030, .040, d) + .0065 * passo(.030, .014, d); q.F.z += .0014 * np.sin(np.clip((d - .044) / .014, 0, 1) * PI) * np.cos(a * 14) ; q.risca(lambda c, p: (mo.disco(c, p, .075, .078, .0060), mo.ret(c, p, .0722, .054, .0778, .078)), .005)
    fu = lambda c, p: (mo.disco(c, p, .075, .078, .064), c.drawPath(mo.fita(mo.curva(np.array([(.075, .13), (.075, .165), (.075, .182)]), 8, False), [.050, .034, .018]), p), [c.drawPath(mo.fita(mo.curva(np.array([(.075 + s * .052, .11), (.075 + s * .062, .142), (.075 + s * .044, .160), (.075 + s * .036, .144)]), 8, False), [.024, .022, .016, .006]), p) for s in (1, -1)], [c.drawPath(mo.fita(mo.curva(np.array([(.075 + s * .030, .024), (.075 + s * .040, .010), (.075 + s * .024, .003)]), 8, False), [.022, .016, .006]), p) for s in (1, -1)])
    lk = mat(rot_x(-in_), (0, .160, .2715)); m.vazado('fecho', q, fu, .006, [lk], 9, 60, 7, 1.6, False, .010, .003); q = Quadro(.042, .150, 1300, 6); q.ou[:] = 1; b = np.abs(q.X - .021); q.F.z += .0022 * passo(.0155, .0175, b) - .0016 * passo(.0014, .0004, np.abs(((q.Y - b * .9) / .0125) % 1 - .5) * .0125) * (b < .0130) * (np.abs(q.Y - .075) > .022) + .0045 * passo(.0155, .006, np.hypot(q.X - .021, q.Y - .075)); m.tabua('lingua', .042, .150, .012, [mat(rot_x(-in_), (0, .365, .2830))], {'Z': q}, 9, 1.3, 'xXyYZ', .004, .008)
    c = np.stack([.040 * np.sin(np.linspace(-2.5, 2.5, 60)), -.040 - .040 * np.cos(np.linspace(-2.5, 2.5, 60)) * -1 - .040, 0 * np.linspace(0, 1, 60)], 1)
    alca = nb.barra(np.stack([.050 * np.sin(np.linspace(-2.7, 2.7, 80)), -.050 * np.cos(np.linspace(-2.7, 2.7, 80)), 0 * np.linspace(0, 1, 80)], 1), .013, (.12, .88, 4), n=5, ang=.5, liso=False); m.solto('alca', alca, [mat(rot_y(PI / 2), (s * .3400, .352, 0)) for s in (1, -1)], 4, peso=.9); return m


# ------------------------------ the family's chests, each with its own story ------------------------------
def frentes_arca():
    a = Quadro(.800, .330, 640, 11); a.campo(.026, .010, AZUL); barco(a, .40, .062, .335, casco=OCRE); [a.bicho(CORVO, x, y, k, v, dict(corpo=PRET, asa=PRET, bico=OCRE, claro=CAL)) for x, y, k, v in ((.095, .185, .085, False), (.705, .205, .080, True))]; [a.bicho(SALMAO, x, .034, .080, v, dict(corpo=CAL, barba=OCRE, claro=PRET)) for x, v in ((.075, False), (.725, True))]; onda(a, .165, .640, .048, .030, .079, CAL, .0075)
    b = Quadro(.800, .330, 640, 12); b.campo(.026, .010, VERM); b.bicho(CAVALO, .165, .040, .225, False, dict(corpo=CAL, crina=OCRE, claro=OCRE)); b.bicho(CAVALO, .635, .040, .225, True, dict(corpo=PRET, crina=OCRE, claro=CAL)); arvore(b, .40, .040, .235)
    c = Quadro(.800, .330, 640, 13); c.campo(.026, .010, CAL); c.bicho(ALCE, .085, .042, .175, False, dict(corpo=MEL, crina=PRET, claro=CAL, chifre=VERM)); c.bicho(ALCE, .540, .042, .175, False, dict(corpo=VERM, crina=PRET, claro=CAL, chifre=OCRE)); [pinheiro(c, x, .040, h) for x, h in ((.330, .225), (.415, .180), (.490, .235), (.752, .200))]; return a, b, c


def arvore(q, x, y, h, cor=VERD, tronco=OCRE):
    """The ash: a slender trunk, its boughs curled out and up in pairs, a leaf at each eye."""
    R = lambda p, w, c: q.fig(lambda c_, p_: c_.drawPath(mo.fita(mo.curva(np.asarray(p, float) * h + [x, y], 10, False), [v * h for v in w]), p_), c, None, max(w) * h * .45, vao=.0014)
    for i, (y0, L) in enumerate(((.34, .36), (.55, .30), (.74, .20))):
        for s in (1, -1): e = mo.espiral(s * L * .72, y0 + L * .40, L * .26, L * .07, -PI / 2, 1.2 * s, 24); R([(0, y0 - .06), (s * L * .36, y0 + L * .04), *e[2::4]], [.055, .050, .050, .045, .022], cor); q.fig(lambda c, p, s=s, L=L, y0=y0: mo.disco(c, p, x + s * L * .72 * h, y + (y0 + L * .40) * h, .024 * h), VERM, vao=0)
    R([(-.16, .0), (-.04, .07), (0, .24), (0, .60), (0, .98)], [.03, .06, .085, .06, .012], tronco); R([(.16, .0), (.04, .07), (.0, .22)], [.03, .06, .06], tronco); return q


def pinheiro(q, x, y, h, cor=VERD):
    R = lambda p, w, c: q.fig(lambda c_, p_: c_.drawPath(mo.fita(mo.curva(np.asarray(p, float) * h + [x, y], 8, False), [v * h for v in w]), p_), c, None, max(w) * h * .45, vao=.0012); R([(0, 0), (0, .3)], [.07, .06], MEL)
    for i in range(5): L = .30 - .052 * i; y0 = .22 + .155 * i; [R([(0, y0 + .10), (s * L * .55, y0 + .045), (s * L, y0 - .035)], [.09, .080, .012], cor) for s in (1, -1)]
    R([(0, .80), (0, 1.0)], [.075, .006], cor); return q


def arcas():
    """.90 × .50 × .55: a plank chest on its own ends, a lid of a shallow vault, an iron hook; the front tells whose it is: a voyage, two horses at the ash, elks among pines."""
    out = []; fr = frentes_arca(); cs = ((VERM, CAL), (VERD, CAL), (AZUL, OCRE))
    for i, (n, q) in enumerate(zip(('arca', 'arca-2', 'arca-3'), fr)):
        m = Movel(n); q.pregos([(x, y) for x in (.012, .788) for y in np.linspace(.014, .316, 7)], .005, et=0); m.tabua('frente', .800, .330, .026, [(0, .273, .217)], {'Z': q}, 1, 1.12, 'Zy', avesso=.3); out.append(m)
    # what the three have alike is baked once
    m = out[0]; z = 11; C = []
    tr = Movel('arca'); q = Quadro(.434, .400, 420, 14); q.campo(0, .008, VERM, forma=lambda c, p: c.drawPath(mo.via([(.045, .120), (.389, .120), (.389, .372), (.045, .372)], True), p)); g = nb.grande_bicho(.066, .148, .310, False, 1.1); q.tece([{**a, 'p': (a['p'] - [0, .148]) * [1, 1.35] + [0, .148]} for a in g[0]], [CAL] * 4 + [OCRE]); [q.fera(x, (y - .148) * 1.35 + .148, gg, k, v, CAL) for x, y, gg, k, v in g[1]]
    fo = lambda c, p: c.drawPath(mo.via([(0, 0), (.110, 0), (.128, .042), (.217, .070), (.306, .042), (.324, 0), (.434, 0), (.434, .400), (0, .400)], True), p)
    tr.vazado('ponta', q, fo, .040, [ry(PI / 2, .418, .040), ry(-PI / 2, -.418, .040)], quinas=16, miolo=1, peso=.85); tr.tabua('tras', .800, .330, .026, [(0, .273, -.217)], None, 1, .35, 'z', 0); tr.tabua('sapata', .056, .042, .500, [(s * .418, .021, 0) for s in (1, -1)], None, 13, .8, r=.006)
    q = Quadro(.900, .540, 420, 15); q.frinchas(3); q.campo(0, .004, VERM, de=(.105, .110, .795, .430), filete=OCRE); q.cinta((.150, 0, .184, .540)); q.cinta((.716, 0, .750, .540)); q.pregos([(x, y) for x in (.167, .733) for y in np.linspace(.02, .52, 13)], .0055); q.fdo = .007; q.base = -.004; g = nb.grande_bicho(.205, .150, .470, False, 1.08); q.tece([{**a, 'p': (a['p'] - [0, .150]) * [1, 1.18] + [0, .150]} for a in g[0]], [CAL] * 4 + [OCRE]); [q.fera(x, (y - .150) * 1.18 + .150, an, k, v, CAL) for x, y, an, k, v in g[1]]
    zz = lambda V: np.interp(V, [0, .035, .965, 1], [.250, .250, -.250, -.250]); yy = lambda V: np.where((V < .035) | (V > .965), np.interp(V, [0, .035, .965, 1], [.440, .470, .470, .440]), .470 + .074 * np.sqrt(np.clip(1 - ((V - .5) / .465) ** 2, 0, 1)) ** 1.0); lid = lambda U, V: np.stack([(U - .5) * .900, yy(V), zz(V)], -1)
    tr.pele('tampa', lid, .900, .540, 2, [0, .035, .055, .10, .18, .30, .42, .5, .58, .70, .82, .90, .945, .965, 1], q, id=1, fora=(0, .2, 0), longe=(1, 2), ang=40, peso=.95)
    q = Quadro(.500, .110, 420, 16); arc = lambda c, p: c.drawPath(mo.via([(0, 0), (.5, 0), (.5, .030), *[(.25 + .25 * math.cos(a), .030 + .070 * math.sin(a)) for a in np.linspace(.05, PI - .05, 24)], (0, .030)], True), p); q.risca(lambda c, p: c.drawPath(mo.fita(mo.curva(np.array([(.03, .022), (.12, .062), (.25, .078), (.38, .062), (.47, .022)]), 10, False), [.004] * 2), p)); tr.vazado('testa', q, arc, .022, [ry(PI / 2, .436, .440), ry(-PI / 2, -.436, .440)], 1, 10, 1, .7)
    q = Quadro(.090, .130, 1100, 17); q.fe[:] = 1; q.F.z += .003 * passo(.040, .030, np.hypot(q.X - .045, q.Y - .050)); q.risca(lambda c, p: (mo.disco(c, p, .045, .050, .0055), mo.ret(c, p, .0425, .030, .0475, .05)), .004); q.pregos([(.045 + .031 * math.cos(a), .050 + .031 * math.sin(a)) for a in np.arange(6) * TAU / 6], .0042); tr.vazado('fecho', q, lambda c, p: (mo.disco(c, p, .045, .050, .043), c.drawPath(mo.via([(.030, .08), (.060, .08), (.052, .130), (.038, .130)], True), p)), .008, [(0, .345, .234)], 4, 16, 1, 1.2, False)
    for m in out: m.p += tr.p; m.anc = dict(apoio1=[0, .543, 0, .62, .26])
    return out


# ------------------------------ wool, fur and straw ------------------------------
import functools
import nordico as nh
@functools.lru_cache(None)
def _pelo(w, h, L, fio, crespo, sem): return nh.pelagem(w, h, 520 if RASO else 800, L, fio, crespo, sem)
def couro(w, h, cor, alto=.016, L=.07, fio=.006, crespo=0.0, sem=1, borda=.035, dorso=.45):
    """A pelt's hair as pele's rel: the tint in the paints, how high each lock stands in pt; it thins to nothing at the pelt's edge."""
    I = _pelo(w, h, L, fio, crespo, sem); c = t.lin(cor)
    def rel(x, y): e = np.clip(np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / borda, 0, 1); hh = le_img(I, x, y, w, h, False); k = (.25 + .75 * hh); d = 1 - dorso * np.exp(-((x - w / 2) / (.17 * w)) ** 2); return alto * hh * (.25 + .75 * e ** .5), dict(r=c[0] * k * d, g=c[1] * k * d, b=c[2] * k * d, pt=k)
    return rel


def palha(w, h, sem=3, alto=.012): I = _pelo(w, h, .11, .0075, 0.0, sem); return lambda x, y: ((lambda hh: (alto * hh, dict(r=hh)))(le_img(I, x, y, w, h, False)))


def manta(w, h, chao, listras=(), seed=20, dobra=.004):
    """Wool from the standing loom: its ground, bands across it (y0, y1, paint) and, in the broad ones, a row of lozenges; a soft unevenness."""
    q = Quadro(w, h, 460, seed); q.F.z += dobra * (t.ruido(np.stack([q.X, q.Y, 0 * q.X], -1).astype(F32), .16, seed, 2) - .5); q.cor(np.ones_like(q.X), chao)
    for y0, y1, c in listras:
        on = (q.Y > y0) & (q.Y < y1); q.cor(on, c); H = y1 - y0
        if H > .05: n = max(1, round(w / (H * 1.1))); a = (q.X / w * n) % 1 - .5; b = (q.Y - y0) / H - .5; d = np.abs(a) + np.abs(b); q.cor(on & (d < .40), CAL if c != CAL else VERM); q.cor(on & (d < .24), c); q.cor(on & (d < .10), OCRE); q.cor((np.abs(q.Y - y0 - .006) < .0035) | (np.abs(q.Y - y1 + .006) < .0035), OCRE)
    q.F.z += .0007 * np.sin(q.X * TAU / .0075) * np.sin(q.Y * TAU / .0075); return q


def denteia(n, amp, sem):
    """→ (lines, how far out the edge stands along them): the light one's points are the very teeth."""
    v = np.linspace(0, 1, n); rs = np.random.default_rng(sem); a = amp * (np.arange(n) % 2 * 2 - 1.) * rs.uniform(.5, 1.2, n); a[[0, -1]] = 0; return v, lambda V: np.interp(V, v, a)


def almofada(m, n, w, d, h, onde, q, id=5):
    """A pillow on the bed: its corners a little drawn out, the head's dent in it."""
    c = lambda s: np.sign(s) * np.abs(s) ** .9
    def fn(U, V): a, b = 2 * U - 1, 2 * V - 1; y = h * (np.clip(1 - a ** 4, 0, 1) * np.clip(1 - b ** 4, 0, 1)) ** .42 * (1 - .34 * np.exp(-(a ** 2 + b ** 2) / .16)); return np.stack([c(a) * w / 2 * (1 - .05 * (1 - b ** 2)), y, -c(b) * d / 2 * (1 - .05 * (1 - a ** 2))], -1)
    gr = [0, .03, .12, .28, .5, .72, .88, .97, 1]; m.pele(n, fn, w * 1.1, d * 1.1, gr, gr, q, id=id, fora=(0, -.2, 0), onde=onde, longe=(2, 2), ang=80); return m


# ------------------------------ the closed bed ------------------------------
def _travessa(q, L, h, n, cores=(CAL, OCRE, OCRE), x=0, y=0, folga=.03):
    """A running strip of nordico_b laid in a field, cut at its ends."""
    fs = [{**a, 'p': a['p'] + [x, y]} for a in nb.corrente(L, h, n)]; keep = lambda a: (a['p'][:, 0] > x + folga) & (a['p'][:, 0] < x + L - folga); return q.tece([{k: (v[keep(a)] if isinstance(v, np.ndarray) and len(v) == len(a['p']) else v) for k, v in a.items()} for a in fs], cores)


def poste(w, h, cores, chao, seed, n=None):
    """A post's face: a sunk field with the running beast on end."""
    q = Quadro(h, w, 620, seed); q.campo(.012, .008, chao, filete=OCRE); _travessa(q, h, w * .74, n or max(1, round(h / (w * 2.6))), cores, 0, w * .13); return deita(q)


def deita(q):
    """The drawing turned a quarter: what lay stands up."""
    r = object.__new__(Quadro); r.__dict__.update(q.__dict__); r.w, r.h = q.h, q.w; gira = lambda I: np.rot90(I, 1); r.F = type('F', (), {})(); r.F.z = gira(q.F.z); r.F.px, r.F.py = q.F.px, q.F.py; r.C, r.pt, r.ou, r.fe, r.et = [gira(I) for I in (q.C, q.pt, q.ou, q.fe, q.et)]; r._m = None; return r


def camas():
    """1.50 × 2.05 × 1.90, entered by its foot (+z): the straw at .50. Two beds, one frame: elks in the snow, a ship on the sea."""
    c = Movel('cama-fechada'); P = poste(.110, 1.740, (CAL, OCRE, OCRE), VERM, 21, 6)
    c.tabua('poste', .110, 1.740, .110, [ry(a, x, .870, z) for a, x, z in ((0, .690, .965), (-PI / 2, -.690, .965), (PI, -.690, -.965), (PI / 2, .690, -.965))], {'Z': P, 'X': P}, 2, .92, 'xXzZ')
    # the long sides' upper half: a row of round arches one sees the sleepers through
    L = 1.820; q = Quadro(L, .600, 330, 22); n = 6; pw = L / n
    vao = lambda c_, p, k=0: [c_.drawPath(mo.via([(i * pw + .045 - k, .075 - k), ((i + 1) * pw - .045 + k, .075 - k), *[((i + .5) * pw + (pw / 2 - .045 + k) * math.cos(a), .375 + (pw / 2 - .045 + k) * math.sin(a)) for a in np.linspace(0, PI, 14)]], True), p) for i in range(n)]
    M = q.F.mascara(lambda c_, p: vao(c_, p, .018)); q.cor(M, OCRE); M2 = q.F.mascara(lambda c_, p: vao(c_, p, .008)); q.cor(M2, VERM); q.F.z -= .003 * M; q.risca(lambda c_, p: [mo.disco(c_, p, i * pw + (0 if i else .0), .545, .020) for i in range(1, n)], .004, VERM, 1); q.risca(lambda c_, p: mo.ret(c_, p, 0, .028, L, .036), .002, OCRE, 1)
    F_ = lambda c_, p: mo.ret(c_, p, 0, 0, L, .600); fora = q.F.mascara(vao) > .5; c.p.append(_furado('cama-fechada-arcos', q, L, .600, fora, .030, [ry(PI / 2, .690, .965), ry(-PI / 2, -.690, .965)], 1, 130, .8, 'cama-fechada', n, pw))
    # the frieze and the roof
    q = Quadro(1.820, .170, 520, 23); q.campo(.012, .008, VERD); _travessa(q, 1.820, .128, 4, (CAL, OCRE, VERM), 0, .021); c.tabua('friso', 1.820, .170, .040, [ry(PI / 2, .698, 1.648), ry(-PI / 2, -.698, 1.648)], {'Z': q}, 1, .95, 'Zy', avesso=.3)
    al = math.atan2(.130, .750); q = Quadro(2.008, .765, 260, 24); q.frinchas(4, .004); q.F.z += .003 * ((q.Y / q.h * 4) % 1); [q.cor(np.abs(q.Y - y) < .006, OCRE) for y in (.050, .715)]; q.cor((q.Y < .044) | (q.Y > .721), VERM); c.tabua('telhado', 2.008, .024, .765, [mat(rot_y(PI / 2) @ rot_x(al), (.372, 1.818, 0)), mat(rot_y(-PI / 2) @ rot_x(al), (-.372, 1.818, 0))], {'Y': q}, 1, .55, r=.004)
    q = Quadro(.775, .090, 560, 29); q.cordao(.045, .050, .066, OCRE, VERM); q.cor((q.Y < .012) | (q.Y > .078), PRET); c.tabua('beiral', .775, .090, .020, [mat(M @ rot_z(-a), (x, 1.785, z)) for M, z in ((np.eye(3), 1.014), (rot_y(PI), -1.014)) for a, x in ((al, .368 * (1 if z > 0 else -1) * (1 if z > 0 else 1)), (-al, -.368 * (1 if z > 0 else -1)))], {'Z': q}, 1, .85, 'zZyY')
    # the head: pine boards, on their inner face the ash and two ravens
    q = Quadro(1.270, 1.640, 330, 25); q.frinchas(6, em_x=False); q.base = 0; q.fdo = .006; arvore(q, .635, .62, .74, VERD, VERM); [q.bicho(CORVO, x, .60, .30, v, dict(corpo=PRET, asa=AZUL, bico=OCRE, claro=CAL)) for x, v in ((.14, False), (1.13, True))]; c.tabua('cabeceira', 1.270, 1.640, .028, [(0, .880, -.968)], {'Z': q}, 22, .66, 'Z', avesso=.34)
    # the foot, where one goes in: a board under a gable, its mouth an arch; two leaves slid to its sides; the step
    q = Quadro(1.500, .440, 520, 26); q.fdo = .008; arco = [(.635 * math.cos(a) * .80 + .75, .040 + .195 * math.sin(a)) for a in np.linspace(0, PI, 28)]; ct = lambda c_, p: c_.drawPath(mo.via([(1.445, 0), (1.445, .310), (.75, .430), (.055, .310), (.055, 0), (.242, 0), *arco[::-1], (1.258, 0)], True), p)
    q.risca(lambda c_, p: c_.drawPath(mo.fita(np.array(arco) * [1.05, 1.10] - [.0375, .0], [.012] * 2), p), .003, OCRE, 1); q.base = 0; q.cor(q.F.mascara(ct) * (q.F.dist(q.F.mascara(ct), teto=.03) > .014), VERM); q.cor(q.F.mascara(lambda c_, p: c_.drawPath(mo.fita(np.array(arco) * [1.05, 1.10] - [.0375, .0], [.012] * 2), p)), OCRE)
    [q.bicho(CORVO, x, .245, .150, v, dict(corpo=CAL, asa=OCRE, bico=OCRE, claro=PRET)) for x, v in ((.555, False), (.945, True))]; [q.bicho(SALMAO, x, y, .20, v, dict(corpo=CAL, barba=OCRE, claro=PRET), g) for x, y, v, g in ((.115, .080, False, .55), (1.385, .080, True, -.55))]
    c.vazado('empena', q, ct, .034, [(0, 1.440, .985)], 1, 44, 4, .85, False)
    q = Quadro(.235, .960, 560, 27); q.campo(.016, .009, AZUL); climbing(q, .1175, .050, .84, False, .62, (CAL, OCRE), .72); c.tabua('folha', .235, .960, .022, [(.512, 1.000, .985), (-.512, 1.000, .985)], {'Z': q}, 2, .92, 'xXzZy')
    q = Quadro(1.270, .400, 460, 28); q.campo(.0, .009, VERD, de=(.030, .040, .620, .360)); q.campo(.0, .009, VERM, de=(.650, .040, 1.240, .360)); q.bicho(CAVALO, .16, .058, .27, False, dict(corpo=CAL, crina=OCRE, claro=OCRE)); q.bicho(CAVALO, 1.11, .058, .27, True, dict(corpo=PRET, crina=OCRE, claro=CAL)); c.tabua('pe', 1.270, .400, .036, [(0, .280, .985)], {'Z': q}, 1, .95, 'Zy', avesso=.3)
    c.tabua('soleira', 1.270, .042, .070, [(0, .500, .965)], None, 1, .7, r=.008); c.tabua('estrado', 1.300, .030, 1.900, [(0, .385, 0)], None, 23, .22, 'Yy', 0)
    colchao = lambda U, V: np.stack([(U - .5) * 1.290, .400 + .100 * (np.clip(1 - np.abs(2 * U - 1) ** 14, 0, 1) * np.clip(1 - np.abs(2 * V - 1) ** 18, 0, 1)) ** .5 + .010 * np.sin(U * TAU * 2 + PI / 2) * np.sin(PI * V) ** .5 - .010, (.5 - V) * 1.880], -1); gx = [0, .02, .07, .25, .5, .75, .93, .98, 1]; gz = [0, .014, .05, .3, .7, .95, .986, 1]; c.pele('palha', colchao, 1.290, 1.880, gx, gz, rel=palha(1.290, 1.880), id=7, fora=(0, 0, 0), longe=(2, 1), peso=.42, ang=80, fino=.0045)
    # the long sides, each bed its own
    out = []
    for k, nome in enumerate(('cama-fechada', 'cama-fechada-2')):
        m = Movel(nome); q = Quadro(1.820, .800, 470, 30 + k); cs = ((VERM, CAL), (VERD, CAL))[k]; [q.campo(0, .010, cs[0], de=d) for d in ((.035, .050, .375, .750), (1.445, .050, 1.785, .750))]; climbing(q, .205, .075, .635, False, .92, ((CAL, OCRE), (CAL, VERM))[k], .95); climbing(q, 1.615, .075, .635, True, .92, ((CAL, OCRE), (CAL, VERM))[k], .95); q.campo(0, .010, (CAL, AZUL)[k], de=(.415, .050, 1.405, .750))
        if k == 0: [pinheiro(q, x, .075, h) for x, h in ((.572, .50), (.905, .60), (1.268, .44))]; q.bicho(ALCE, .505, .085, .40, False, dict(corpo=MEL, crina=PRET, claro=CAL, chifre=VERM)); q.bicho(ALCE, 1.000, .085, .30, False, dict(corpo=VERM, crina=PRET, claro=CAL, chifre=OCRE))
        else: barco(q, .910, .120, .760); onda(q, .435, 1.385, .098, .055, .136, CAL, .012); [q.bicho(CORVO, x, y, .13, v, dict(corpo=CAL, asa=CAL, bico=OCRE, claro=PRET)) for x, y, v in ((.445, .56, False), (1.375, .60, True))]
        m.tabua('ilharga', 1.820, .800, .038, [ry(PI / 2, .694, .565), ry(-PI / 2, -.694, .565)], {'Z': q}, 1, 1.0, 'Zy', avesso=.30); m.p += c.p; m.anc = dict(leito1=[-.32, .5, 0], leito2=[.32, .5, 0], cabeceira=[0, .5, -.72]); out.append(m)
    return out


def _furado(nome, q, L, H, fora, esp, onde, id, _q, peso, modelo, n, pw):
    """The board of arches: the high one whole with its holes, the light one bay by bay (an outline with holes is not recorte's)."""
    D = f.distancia(~fora, L); a, _ = f.recorte(q.F.z, D, L, H, esp, 60, 4, .004 if not RASO else .006, True, q.ma()); r = pw / 2 - .045; B = []
    for i in range(n):
        x0, x1 = i * pw - L / 2, (i + 1) * pw - L / 2; xm = (x0 + x1) / 2; an = np.linspace(0, PI, 9); arc = np.stack([xm + r * np.cos(an), .375 + r * np.sin(an)], 1); fo = np.stack([xm + pw / 2 * np.clip(np.cos(an) * 1.6, -1, 1), .375 + (H - .375) * np.clip(np.sin(an) * 1.6, 0, 1)], 1)
        inn = np.concatenate([[(xm + r, .075)], arc, [(xm - r, .075)]]); ou_ = np.concatenate([[(x1, 0)], fo, [(x0, 0)]])
        for z, s in ((esp / 2, 1), (-esp / 2, -1)):
            P = np.stack([np.concatenate([inn, inn[:1]]), np.concatenate([ou_, ou_[:1]])], 0); P = np.concatenate([P, np.full((*P.shape[:2], 1), z)], -1); uv = P[..., :2] + [0, 0 if s > 0 else 1.0]; g = f.grade(P, uv=uv); B.append(g if (g.normais()[:, 2].mean() > 0) == (s > 0) else f.grade(P, uv=uv, vira=True))
        P = np.stack([np.concatenate([np.concatenate([inn, inn[:1]]), np.full((len(inn) + 1, 1), z)], 1) for z in (esp / 2, -esp / 2)], 0); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.concatenate([inn, inn[:1]]), axis=0).T))]); uv = np.stack(np.broadcast_arrays(s[None], np.array([0, esp])[:, None]), -1) + [0, 2.0 + .05 * i]; g = f.grade(P, uv=uv); c = np.array([xm, .25, 0]); g = g if ((c - g.V[g.tri()].mean(1)) * np.cross(g.V[g.tri()][:, 1] - g.V[g.tri()][:, 0], g.V[g.tri()][:, 2] - g.V[g.tri()][:, 0])).sum() > 0 else f.grade(P, uv=uv, vira=True); B.append(g)
    b = f.fecha_normais(f.junta(B), 40); return Peca(nome, a, b, onde, id=id, gaiola=.010, peso=peso, modelo=modelo)


def panos():
    """What lies on the beds, benches and cradle, each a model of its own over the same foot: the recipe lays it only where the people have the wool or the skins."""
    out = []; L = 1.330
    def coberta(U, V): a = 2 * U - 1; y = .507 + .026 * np.abs(np.sin(a * PI)) ** .8 * np.clip(1 - np.abs(a) ** 10, 0, 1) - .055 * np.abs(a) ** 16 + .010 * np.sin(V * 17 + a * 4) * np.abs(a) ** 3 * (np.abs(a) < .97); y = y + .022 * np.exp(-((V - .93) / .045) ** 2) - .05 * np.exp(-V / .010); return np.stack([a * .632, y, .935 - V * 1.25], -1)
    gu = [0, .02, .06, .14, .24, .34, .43, .5, .57, .66, .76, .86, .94, .98, 1]; gv = [0, .015, .05, .2, .4, .6, .8, .88, .93, .97, 1]
    for nome, chao, li in (('cama-la', VERM, ((.10, .19, AZUL), (.52, .61, AZUL), (1.08, 1.20, CAL), (.32, .335, OCRE), (.80, .815, OCRE))), ('cama-la-2', CAL, ((.08, .20, VERM), (.44, .56, VERD), (.80, .92, VERM), (1.08, 1.20, AZUL)))):
        m = Movel(nome); q = manta(1.300, 1.290, chao, li, 40); m.pele('coberta', coberta, 1.300, 1.290, gu, gv, q, id=5, fora=(0, 0, .3), longe=(2, 2), ang=80, peso=.62, fino=.0036); a = manta(.60, .42, OCRE if chao == VERM else VERM, ((.06, .10, CAL), (.32, .36, CAL)), 41); almofada(m, 'almofada', .54, .36, .115, [(x, .488, -.735) for x in (-.32, .32)], a); out.append(m)
    m = Movel('cama-peles'); bor = lambda V, s: .040 * np.sin(V * 8 + s) + .02 * np.sin(V * 19 + 2 * s); vv, d1 = denteia(33, .016, 1); d2 = denteia(33, .016, 2)[1]; uu, d3 = denteia(17, .018, 3)
    def urso(U, V): a = 2 * U - 1; x = a * (.565 + bor(V, 1. + (a > 0)) + np.where(a > 0, d1(V), d2(V)) * np.abs(a) ** 6); y = .512 + .024 * np.abs(np.sin(a * PI)) ** .8 * np.clip(1 - a ** 8, 0, 1) - .028 * np.abs(a) ** 12 - .025 * np.exp(-V / .02) - .025 * np.exp(-(1 - V) / .02); return np.stack([x, y, .890 - V * 1.24 + .04 * np.sin(a * 5) + d3(U) * np.abs(2 * V - 1) ** 20], -1)
    m.pele('urso', urso, 1.180, 1.260, uu, vv, rel=couro(1.180, 1.260, '#8a6240', .022, .13, .013, sem=51), id=6, g=.030, fora=(0, 0, .3), longe=(2, 4), ang=80, peso=.72, fino=.0036); almofada(m, 'almofada', .54, .36, .115, [(x, .488, -.735) for x in (-.32, .32)], manta(.60, .42, AZUL, ((.06, .10, OCRE), (.32, .36, OCRE)), 42)); out.append(m)
    # one place of the long bench: a pelt or a blanket, let fall over its edge
    cam = f.suave(np.array([(0, .462, -.400), (0, .470, -.2), (0, .464, .0), (0, .468, .25), (0, .466, .372), (0, .440, .418), (0, .36, .424), (0, .275, .421)]), 200); sL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cam, axis=0), axis=1))]); H = sL[-1]; gv2 = [0, .03, .2, .42, .62, .70, .745, .79, .88, .97, 1]; gu2 = [0, .05, .2, .4, .6, .8, .95, 1]
    def cai(W, o): return lambda U, V: np.stack([(2 * U - 1) * (W / 2 + o * np.sin(V * 11 + 2 * U) + o * .5 * np.sin(V * 25)), np.interp(V * H, sL, cam[:, 1]) + .006 * np.sin(U * 14 + V * 5) - .012 * np.abs(2 * U - 1) ** 10, np.interp(V * H, sL, cam[:, 2]) + .004 * np.sin(U * 17) * (V > .72)], -1)
    for nome, cor, sem, cr in (('banco-pele', '#8a7a68', 52, 0.), ('banco-pele-2', '#d2c3a4', 53, 1.1)): m = Movel(nome); vv, d1 = denteia(25, .014, sem); d2 = denteia(25, .014, sem + 9)[1]; base = cai(.600, .016); fn = lambda U, V, base=base, d1=d1, d2=d2: base(U, V) + np.stack([np.where(U > .5, d1(V), -d2(V)) * np.abs(2 * U - 1) ** 6, 0 * U, 0 * U], -1); m.pele('pele', fn, .600, H, 9, vv, rel=couro(.600, H, cor, (.018, .022)[cr > 0], (.11, .055)[cr > 0], (.012, .015)[cr > 0], cr, sem, dorso=(.5, .12)[cr > 0]), id=6, g=.028, fora=(0, .2, 0), longe=(2, 3), ang=80, peso=.82, fino=.0034); out.append(m)
    m = Movel('banco-la'); m.pele('manta', cai(.620, .004), .620, H, gu2, gv2, manta(.620, H, AZUL, ((.03, .11, CAL), (.32, .335, OCRE), (.52, .535, OCRE), (.92, 1.0, CAL)), 43), id=5, fora=(0, .2, 0), longe=(1, 2), ang=80, peso=.72, fino=.0034); out.append(m)
    m = Movel('berco-la'); cb = lambda U, V: np.stack([(2 * U - 1) * .165, .315 + .045 * np.clip(1 - np.abs(2 * U - 1) ** 3, 0, 1) - .02 * np.abs(2 * U - 1) ** 6 + .012 * np.exp(-((V - .9) / .06) ** 2) - .03 * np.exp(-V / .03), .385 - V * .56], -1); m.pele('manta', cb, .400, .580, 9, 7, manta(.400, .580, VERM, ((.40, .47, CAL), (.10, .115, OCRE), (.25, .265, OCRE)), 44), id=5, fora=(0, 0, 0), longe=(2, 2), ang=80, peso=.9); almofada(m, 'almofada', .250, .165, .060, [(0, .300, -.285)], manta(.28, .20, CAL, ((.03, .045, VERM), (.155, .17, VERM)), 45)); out.append(m)
    # a pile of pelts, folded, each its own beast's
    m = Movel('peles'); y = 0.0; rs = np.random.default_rng(7)
    for i, (cor, w, d, h, g, cr) in enumerate((('#5a3f29', .70, .50, .085, .03, 0.), ('#b7a68a', .64, .47, .075, -.06, .9), ('#8a5a34', .62, .45, .070, .08, 0.), ('#8b8078', .55, .42, .070, -.03, 0.))):
        aba = lambda S: np.interp(S, [0, .10, .90, 1], [0, .022, .978, 1]); gr = [0, .04, .08, .13, .36, .64, .87, .92, .96, 1]   # (its rounded folds take their own share of the picture)
        fn = lambda U, V, w=w, d=d, h=h, i=i: (lambda a, b: np.stack([a * w / 2 * (1 - .02 * np.sin(3 * b + i)), h * (np.clip(1 - np.abs(a) ** 9, 0, 1) * np.clip(1 - np.abs(b) ** 9, 0, 1)) ** .42 + .005 * np.sin(4 * a + i) * (np.abs(b) < .9) * (np.abs(a) < .9), -b * d / 2 * (1 - .02 * np.sin(2 * a + i))], -1))(2 * aba(U) - 1, 2 * aba(V) - 1)
        m.pele('dobra%d' % i, fn, w * 1.2, d * 1.2, gr, gr, rel=couro(w * 1.2, d * 1.2, cor, .012, (.10, .05)[cr > 0], .012, cr, 60 + i, .012, .25), id=6, g=.020, fora=(0, -.1, 0), onde=[ry(g, .01 * i, y, 0)], longe=(2, 2), ang=80, peso=(.55 if i < 3 else .85), fino=.0036); y += h - .010
    m.anc = dict(apoio1=[0, y + .01, 0, .36, .26]); out.append(m); return out


# ------------------------------ the bench of furs, the cradle, the cupboard, the family's table ------------------------------
def moveis():
    out = []; lug = ((VERM, lambda q, x: q.bicho(CAVALO, x + .185, .052, .200, False, dict(corpo=CAL, crina=OCRE, claro=OCRE))), (CAL, lambda q, x: climbing2(q, x)), (VERD, lambda q, x: (q.bicho(SALMAO, x + .10, .120, .26, False, dict(corpo=CAL, barba=OCRE, claro=PRET)), q.bicho(SALMAO, x + .54, .000, .26, True, dict(corpo=OCRE, barba=CAL, claro=PRET)))))
    for nome, W, qs in (('banco-cama', 2.100, (0, 1, 2)), ('banco-cama-m', .700, (1,))):
        m = Movel(nome); n = len(qs); q = Quadro(W - .012, .330, 470, 70 + n)
        for i, k in enumerate(qs): x = i * .7 - .006; q.campo(0, .010, lug[k][0], de=(x + .055, .040, x + .645, .290)); lug[k][1](q, x)
        m.tabua('frente', W - .012, .330, .030, [(0, .235, .395)], {'Z': q}, 1, 1.0, 'zZy'); q = Quadro(W, .850, 260, 73); q.frinchas(4, .003); m.tabua('assento', W, .042, .850, [(0, .429, 0)], {'Y': q}, 1, .55, r=.008); xs = [-W / 2 + .045 + j * (W - .09) / n for j in range(n + 1)]
        q = Quadro(.090, .400, 500, 74); q.F.z += .006 * np.cos(q.X * TAU / .045) * (q.Y > .05) * (q.Y < .37); q.cor((q.Y > .355) & (q.Y < .372), VERM); q.cor((q.Y > .03) & (q.Y < .047), VERM); m.tabua('pe', .090, .406, .036, [(x, .205, .404) for x in xs], {'Z': q}, 2, .8, 'xXZz'); q = Quadro(.790, .400, 420, 76); q.campo(0, .009, AZUL, de=(.055, .075, .735, .345)); q.bicho(CORVO, .16, .092, .230, False, dict(corpo=CAL, asa=OCRE, bico=OCRE, claro=PRET)); q.bicho(CORVO, .63, .092, .230, True, dict(corpo=CAL, asa=OCRE, bico=OCRE, claro=PRET)); m.tabua('trave', .790, .406, .040, [ry(PI / 2, xs[-1] + .020, .205, -.010), ry(-PI / 2, xs[0] - .020, .205, -.010)], {'Z': q}, 1, .75, 'xXZ', 0); m.tabua('costas', W - .02, .360, .024, [(0, .228, -.395)], None, 1, .25, 'z', 0)
        m.anc = {'lugar%d' % (j + 1): [round(-W / 2 + .35 + .7 * j, 3), .45, 0] for j in range(n)}; out.append(m)
    # the cradle: a boat of boards on two rockers
    m = Movel('berco'); q = Quadro(.900, .250, 620, 80); q.campo(.022, .009, AZUL); [q.bicho(SALMAO, x, .035, .180, v, dict(corpo=c, barba=OCRE, claro=PRET)) for x, v, c in ((.075, False, CAL), (.825, True, CAL))]; barco(q, .45, .050, .215, vela=(VERM, CAL)); lean = .22; m.tabua('lado', .860, .250, .020, [mat(rot_y(PI / 2) @ rot_x(lean), (.214, .270, 0)), mat(rot_y(-PI / 2) @ rot_x(lean), (-.214, .270, 0))], {'Z': q}, 1, 1.0)
    q = Quadro(.520, .430, 620, 81); co = [(.100, 0), (.420, 0), (.482, .290), (.452, .330), (.400, .335), (.345, .372), (.26, .425), (.175, .372), (.120, .335), (.068, .330), (.038, .290)]; ct = lambda c, p: c.drawPath(mo.via(mo.curva(np.array(co[3:9], float), 6, False).tolist() + co[9:] + co[:3], True), p); q.campo(0, .008, VERM, forma=lambda c, p: c.drawPath(mo.via([(.130, .050), (.390, .050), (.432, .272), (.088, .272)], True), p)); q.bicho(CORVO, .150, .058, .240, False, dict(corpo=CAL, asa=OCRE, bico=OCRE, claro=PRET)); q.risca(lambda c, p: mo.disco(c, p, .26, .345, .026), .006, OCRE, 1); m.vazado('ponta', q, ct, .024, [(0, .070, .430), ry(PI, 0, .070, -.430)], 1, 40, 4)
    q = Quadro(.550, .120, 500, 82); em = lambda c, p: c.drawPath(mo.via([(.275 + .30 * math.sin(a), .62 - .62 * math.cos(a) * 1.0 + .0) for a in np.linspace(-1.1, 1.1, 30)] + [(.52, .118), (.40, .100), (.275, .092), (.15, .100), (.03, .118)], True), p); em = lambda c, p: c.drawPath(mo.via([(x, .080 * (abs(x - .275) / .275) ** 2) for x in np.linspace(.002, .548, 24)] + [(.535, .112), (.42, .100), (.275, .100), (.13, .100), (.015, .112)], True), p); q.risca(lambda c, p: c.drawPath(mo.fita(np.array([(x, .030 + .068 * (abs(x - .275) / .275) ** 2) for x in np.linspace(.04, .51, 20)]), [.010] * 2), p), .002, VERM, 1); m.vazado('embalo', q, em, .030, [(0, 0, .335), (0, 0, -.335)], 1, 34, 3, .8)
    m.tabua('fundo', .330, .018, .840, [(0, .150, 0)], None, 3, .3, 'Yy', 0); pa = lambda U, V: np.stack([(2 * U - 1) * .185, .160 + .150 * (np.clip(1 - np.abs(2 * U - 1) ** 8, 0, 1) * np.clip(1 - np.abs(2 * V - 1) ** 14, 0, 1)) ** .5, (.5 - V) * .830], -1); m.pele('palha', pa, .400, .840, [0, .03, .12, .5, .88, .97, 1], [0, .02, .08, .5, .92, .98, 1], rel=palha(.400, .840, 4, .010), id=7, fora=(0, 0, 0), longe=(2, 2), peso=.55, ang=80); m.anc = dict(leito=[0, .31, -.05]); out.append(m)
    # the cupboard: an arched door hung on two iron trees
    m = Movel('armario'); W, H = 1.000, 1.560; q = Quadro(W, H, 560, 83); q.frinchas(7, em_x=False); [q.campo(0, .009, VERM, de=d) for d in ((.028, .060, .208, 1.500), (.792, .060, .972, 1.500))]; climbing(q, .118, .085, .66, False, .50, (CAL, OCRE), .78); climbing(q, .882, .085, .66, True, .50, (CAL, OCRE), .78); climbing(q, .118, .790, .66, True, .50, (OCRE, CAL), .78); climbing(q, .882, .790, .66, False, .50, (OCRE, CAL), .78); q.base = 0
    pt = lambda k: (lambda c, p: c.drawPath(mo.via([(.262 + k, .070 + k), (.738 - k, .070 + k), (.738 - k, 1.180), *[(.5 + (.238 - k) * math.cos(a), 1.180 + (.300 - k) * math.sin(a)) for a in np.linspace(0, PI, 30)], (.262 + k, 1.180)], True), p)); q.campo(0, .008, VERD, forma=pt(0)); d = q.F.mascara(pt(.016)); q.F.z = np.where(d > .5, -.002 - .003 * passo(.004, .001, np.abs(((q.X - .262) / .476 * 4 + .5) % 1 - .5) * .119), q.F.z); q.cor(d > .5, CAL); q.base = -.002; q.fdo = .008
    q.bicho(ALCE, .335, .545, .270, False, dict(corpo=VERM, crina=PRET, claro=CAL, chifre=OCRE)); q.bicho(CORVO, .425, 1.255, .170, False, dict(corpo=PRET, asa=AZUL, bico=OCRE, claro=CAL))
    for y in (.330, 1.060):
        q.ferro([(.262, y), (.45, y), (.60, y), (.690, y)], [.040, .036, .026, .012], .007)
        for s in (1, -1):
            for x, r in ((.360, .052), (.480, .060), (.590, .044)): e = mo.espiral(x + r * .3, y + s * r * 1.75, r, r * .22, -s * PI / 2, s * 1.55, 40); q.ferro(np.concatenate([[(x - .05, y + s * .004), (x - .012, y + s * r * .5)], e[3::4]]), [.022, .017, .014, .008], .006)
        q.pregos([(x, y) for x in (.285, .40, .52, .64)], .008)
    q.base = 0; q.fdo = .008; X, Y = q.X - .690, q.Y - .720; q.fig(lambda c, p: mo.disco(c, p, .690, .720, .032), 'ferro', .007, .01); q.risca(lambda c, p: mo.ret(c, p, .687, .700, .693, .722), .004); m.tabua('frente', W, H, .030, [(0, .880, .200)], {'Z': q}, 2, 1.0, 'Z')
    q = Quadro(.400, H, 330, 84); q.frinchas(3, em_x=False); q.campo(0, .008, VERM, de=(.045, .820, .355, 1.500)); q.campo(0, .008, AZUL, de=(.045, .060, .355, .770)); climbing(q, .200, .840, .62, False, 1.0, (CAL, OCRE), .95); climbing(q, .200, .080, .66, True, 1.0, (CAL, OCRE), .95); m.tabua('lado', .400, H, .026, [ry(PI / 2, .496, .880, 0), ry(-PI / 2, -.496, .880, 0)], {'Z': q}, 2, .8, 'Z'); m.tabua('costas', W, H, .02, [(0, .880, -.205)], None, 2, .2, 'z', 0)
    P = poste(.062, 1.640, (OCRE, CAL, CAL), PRET, 85, 9); m.tabua('quina', .062, 1.640, .062, [ry(a, x, .820, z) for a, x, z in ((0, .505, .212), (-PI / 2, -.505, .212), (PI, -.505, -.212), (PI / 2, .505, -.212))], {'Z': P, 'X': P}, 2, .8, 'xXzZ'); q = Quadro(1.090, .070, 560, 86); q.cordao(.035, .046, .060); m.tabua('cornija', 1.100, .070, .500, [(0, 1.670, 0), ], {'Z': q}, 1, .8, r=.008); m.tabua('soco', 1.000, .060, .400, [(0, .075, 0)], None, 1, .4, 'xXzZ', 0)
    q = Quadro(1.040, .110, 560, 87); cr = lambda c, p: c.drawPath(mo.via([(0, 0), (1.04, 0), (1.04, .030), *[(.52 + .50 * math.cos(a), .030 + .070 * math.sin(a) ** .8) for a in np.linspace(.05, PI - .05, 30)], (0, .030)], True), p); q.campo(0, .006, VERM, forma=lambda c, p: c.drawPath(mo.via([(.08, .012), (.96, .012), *[(.52 + .42 * math.cos(a), .024 + .058 * math.sin(a) ** .8) for a in np.linspace(.08, PI - .08, 30)]], True), p)); q.bicho(SALMAO, .28, -.055, .200, False, dict(corpo=CAL, barba=OCRE, claro=PRET)); q.bicho(SALMAO, .76, -.055, .200, True, dict(corpo=CAL, barba=OCRE, claro=PRET)); m.vazado('crista', q, cr, .026, [(0, 1.695, .185)], 1, 22, 3, .8); m.anc = dict(apoio1=[0, 1.705, -.04, .90, .36]); out.append(m)
    # the family's table: two carved ends, a bench at each side, all of it along z
    m = Movel('mesa-casa'); q = Quadro(1.000, .560, 380, 88); q.frinchas(4, .003); q.risca(lambda c, p: [mo.ret(c, p, .022, y, .978, y + .006) for y in (.018, .536)], .0015, VERM, 1); m.tabua('tampo', 1.000, .045, .560, [ry(PI / 2, 0, .7275, 0)], {'Y': q}, 1, .85, r=.008)
    q = Quadro(.500, .710, 520, 89); ct = lambda c, p: c.drawPath(mo.via([(0, 0), (.13, 0), (.165, .055), (.25, .085), (.335, .055), (.37, 0), (.5, 0), (.5, .055), *mo.curva(np.array([(.455, .10), (.385, .28), (.375, .42), (.44, .60), (.49, .645)]), 8, False).tolist(), (.49, .706), (.01, .706), *mo.curva(np.array([(.01, .645), (.06, .60), (.125, .42), (.115, .28), (.045, .10)]), 8, False).tolist(), (0, .055)], True), p); q.campo(0, .009, VERM, forma=lambda c, p: c.drawPath(mo.via(mo.curva(np.array([(.12, .125), (.38, .125), (.345, .28), (.345, .43), (.42, .640), (.08, .640), (.155, .43), (.155, .28)]), 5, True), True), p)); climbing(q, .25, .125, .50, False, .78, (CAL, OCRE), .85); m.vazado('cavalete', q, ct, .040, [(0, 0, .360), ry(PI, 0, 0, -.360)], 2, 44, 4); m.tabua('travessa', .760, .070, .034, [ry(PI / 2, 0, .300, 0)], None, 1, .7, r=.006)
    q = Quadro(1.000, .270, 330, 90); q.risca(lambda c, p: [mo.ret(c, p, .022, y, .978, y + .006) for y in (.016, .248)], .0015, VERM, 1); m.tabua('assento', 1.000, .042, .270, [ry(PI / 2, s * .4925, .429, 0) for s in (1, -1)], {'Y': q}, 1, .85, r=.010); q = Quadro(.240, .410, 480, 91); ct = lambda c, p: c.drawPath(mo.via([(0, 0), (.075, 0), (.12, .060), (.165, 0), (.24, 0), (.215, .20), (.235, .408), (.005, .408), (.025, .20)], True), p); q.campo(0, .006, VERD, forma=lambda c, p: c.drawPath(mo.via([(.055, .105), (.185, .105), (.180, .20), (.196, .372), (.044, .372), (.060, .20)], True), p)); _gomo(q, .12, .24, .105); m.vazado('pe', q, ct, .034, [(s * .4925, 0, z) for s in (1, -1) for z in (.390, -.390)], 2, 20, 3, .8); m.tabua('saia', .800, .060, .022, [ry(PI / 2, s * .4925, .375, 0) for s in (1, -1)], None, 1, .5, 'zZy', 0); m.anc = dict(apoio1=[0, .75, 0, .50, .92], assento1=[.4925, .45, 0], assento2=[-.4925, .45, 0]); out.append(m); return out


def _gomo(q, x, y, r, cor=CAL): [q.fig(lambda c, p, s=s: c.drawPath(mo.fita(mo.curva(np.array([(x + s * r * .15, y - r * .9), (x + s * r * .55, y - r * .25), (x + s * r * .05, y + r * .35), (x + s * r * .45, y + r * .9)]), 10, False), [.008, .016, .014, .004]), p), c, vao=.0014) for s, c in ((1, cor), (-1, OCRE))]; return q


def climbing2(q, x):
    fs, hs = nb.grande_bicho(x + .110, .062, .480, False, 1.05); k = .78; g = lambda P: (P - [0, .062]) * [1, k] + [0, .062]; q.tece([{**a, 'p': g(a['p'])} for a in fs], [VERM] * 4 + [VERD]); [q.fera(a, (b - .062) * k + .062, an, kk * .95, v, VERM) for a, b, an, kk, v in hs]; return q


# ------------------------------ the private table, the shelves, the table of the law ------------------------------
def mesas():
    out = []; m = Movel('mesa-gabinete'); q = Quadro(1.600, .800, 420, 100); q.frinchas(5, .0026, mask=(q.X > .07) & (q.X < 1.53)); [q.risca(lambda c, p, x=x: mo.ret(c, p, x, 0, x + .004, .8), .002, PRET, .6) for x in (.066, 1.530)]; q.cordao(.034, .020, .026, OCRE, VERM, .09, 1.51); q.cordao(.766, .020, .026, OCRE, VERM, .09, 1.51); lab = Quadro(1.600, .055, 460, 101); lab.risca(lambda c, p: mo.ret(c, p, 0, .025, 1.6, .031), .003, VERM, 1); m.tabua('tampo', 1.600, .055, .800, [(0, .7325, 0)], {'Y': q, 'Z': lab, 'z': lab}, 1, .85, r=.010)
    for nome, L, on, n, ch, cs, sd in (('saia', 1.240, [ry(0, 0, .625, .322), ry(PI, 0, .625, -.322)], 3, AZUL, (CAL, OCRE, VERM), 102), ('saia-c', .480, [ry(PI / 2, .672, .625), ry(-PI / 2, -.672, .625)], 1, VERM, (CAL, OCRE, OCRE), 103)): q = Quadro(L, .160, 620, sd); q.campo(.014, .009, ch); _travessa(q, L, .128, n, cs, 0, .016); m.tabua(nome, L, .160, .034, on, {'Z': q}, 1, 1.0, 'zZy')
    pf = [('p', .001, 0), ('p', .052, 0), ('p', .056, .030), ('p', .040, .058), ('p', .046, .075), ('p', .060, .140), ('p', .050, .215), ('p', .036, .250), ('p', .036, .268), ('p', .058, .330), ('p', .062, .400), ('p', .050, .465), ('p', .050, .490)]
    fl = lambda U, V, a, y: -.006 * np.abs(np.cos(a * 8 + y * 16)) ** 3 * passo(.290, .320, y) * passo(.455, .43, y); m.torno('perna', pf, [(sx * .660, .078, sz * .310) for sx in (1, -1) for sz in (1, -1)], 2, 14, .9, fl, ((.060, .073, VERM), (.234, .250, OCRE), (.252, .268, VERM), (.470, .486, VERM))); m.tabua('dado', .125, .165, .125, [(sx * .660, .625, sz * .310) for sx in (1, -1) for sz in (1, -1)], None, 2, .6, 'xXzZy'); m.tabua('pe', .110, .080, .730, [(s * .660, .040, 0) for s in (1, -1)], None, 3, .8, r=.012); m.tabua('longarina', 1.220, .060, .060, [(0, .045, 0)], None, 1, .6, 'zZY', .006); m.anc = dict(apoio1=[-.42, .76, 0, .62, .62], apoio2=[.42, .76, 0, .62, .62]); out.append(m)
    # shelves let into carved posts
    m = Movel('estante-tesouro'); P = poste(.100, 1.700, (CAL, OCRE, OCRE), VERM, 104, 6); m.tabua('poste', .100, 1.700, .100, [ry(a, x, .850, z) for a, x, z in ((0, .748, .198), (-PI / 2, -.748, .198), (PI, -.748, -.198), (PI / 2, .748, -.198))], {'Z': P, 'X': P}, 2, .95, 'xXzZY')
    ys = (.140, .620, 1.100, 1.560); q = Quadro(1.420, .060, 560, 105); q.campo(.010, .005, VERD, filete=None); q.cordao(.030, .026, .040, OCRE, CAL, .02, 1.40); m.tabua('beira', 1.420, .060, .030, [(0, y - .012, .205) for y in ys], {'Z': q}, 1, .9, 'zZyY'); m.tabua('prateleira', 1.420, .034, .400, [(0, y, -.005) for y in ys], None, 1, .55, 'yY', 0)
    q = Quadro(1.420, 1.500, 330, 106); q.frinchas(4, em_x=True, mask=.0); q.frinchas(8, em_x=False); cs = (VERM, CAL, AZUL)
    for i, (y0, y1) in enumerate(zip(ys[:-1], ys[1:])):
        a, b = y0 - .100 + .03, y1 - .100 - .05; q.cor((q.Y > a) & (q.Y < b), cs[i]); q.base = 0; q.fdo = .005; [q.cor((np.abs(q.Y - y) < .006), OCRE) for y in (a + .012, b - .012)]; h = (b - a) * .74
        y = a + .035
        if i == 0: climbing2_(q, .16, y, .46, (CAL, OCRE)); q.bicho(CAVALO, .87, y, .29, False, dict(corpo=CAL, crina=OCRE, claro=OCRE))
        elif i == 1: q.bicho(CORVO, .27, y, .34, False, dict(corpo=PRET, asa=VERM, bico=OCRE, claro=CAL)); q.bicho(ALCE, .92, y, .235, False, dict(corpo=MEL, crina=PRET, claro=CAL, chifre=VERM))
        else: barco(q, .385, y + .01, .41); q.bicho(SALMAO, .86, y + .070, .30, False, dict(corpo=CAL, barba=OCRE, claro=PRET)); q.bicho(SALMAO, 1.25, y - .055, .30, True, dict(corpo=OCRE, barba=CAL, claro=PRET))
    m.tabua('fundo', 1.420, 1.500, .020, [(0, .850, -.205)], {'Z': q}, 2, .85, 'zZ', 0); m.tabua('esteio', .044, 1.420, .360, [(0, .850, -.020)], None, 2, .5, 'xXZ', .004)
    q = Quadro(1.420, .230, 520, 107); ct = lambda c, p: c.drawPath(mo.via([(0, 0), *[(.71 + .60 * math.cos(a), .012 + .050 * math.sin(a)) for a in np.linspace(PI, 0, 16)], (1.42, 0), (1.42, .13), (1.30, .150), *[(.71 + .55 * math.cos(a), .150 + .072 * math.sin(a)) for a in np.linspace(0, PI, 20)], (.12, .150), (0, .13)], True), p); q.campo(0, .008, VERM, forma=lambda c, p: c.drawPath(mo.via([(.05, .034), *[(.71 + .60 * math.cos(a), .036 + .046 * math.sin(a)) for a in np.linspace(PI, 0, 16)], (1.37, .034), (1.37, .112), (1.26, .130), *[(.71 + .52 * math.cos(a), .134 + .066 * math.sin(a)) for a in np.linspace(0, PI, 20)], (.16, .130), (.05, .112)], True), p)); g = [{**a, 'p': a['p'] + [.11, .0]} for a in nb.corrente(1.200, .110, 2)]; g = [{k: (v[(a['p'][:, 0] > .09) & (a['p'][:, 0] < 1.33)] if isinstance(v, np.ndarray) and len(v) == len(a['p']) else v) for k, v in a.items()} for a in g]; q.tece([{**a, 'p': a['p'] + np.stack([0 * a['p'][:, 0], .022 + .046 * np.sqrt(np.clip(1 - ((a['p'][:, 0] - .71) / .66) ** 2, 0, 1))], 1)} for a in g], (CAL, OCRE, OCRE)); m.vazado('coroa', q, ct, .034, [(0, 1.590, .200)], 1, 60, 3, .9)
    m.solto('fera', nb.cabecinha(.115, 420), [mat(rot_y(s * PI / 2), (s * .722, 1.690, .198)) for s in (1, -1)], 2, peso=1.2); m.anc = {'nicho%d' % (i * 2 + j + 1): [x, round(y + .017, 3), .0, .66, h, .36] for i, (y, h) in enumerate(((.140, .42), (.620, .42), (1.100, .40))) for j, x in enumerate((-.365, .365))}; out.append(m)
    # the law is memory: a board ruled for the count, notched sticks hung on their pegs
    m = Movel('mesa-escriba'); q = Quadro(1.000, .600, 460, 108); q.frinchas(4, .0024); q.campo(0, .006, PRET, de=(.060, .080, .500, .520)); [q.risca(lambda c, p, y=y: mo.ret(c, p, .080, y, .480, y + .0040), .001, OCRE, 1) for y in np.linspace(.130, .470, 6)]; rs = np.random.default_rng(9); q.base = -.006; q.fdo = .006; [q.fig(lambda c, p, x=.100 + .026 * i, y=y: mo.disco(c, p, x, y, .0085), CAL if (i // 5) % 2 else VERM, .012, .008, vao=0) for y, k in zip(np.linspace(.130, .470, 6), (9, 4, 12, 7, 14, 5)) for i in range(k)]; m.tabua('tampo', 1.000, .045, .600, [(0, .7275, 0)], {'Y': q}, 1, 1.0, r=.008)
    q = Quadro(.880, .110, 560, 109); q.campo(.012, .008, VERM); _travessa(q, .880, .086, 3, (CAL, OCRE, OCRE), 0, .012); m.tabua('saia', .880, .110, .026, [(0, .648, .240), ry(PI, 0, .648, -.240)], {'Z': q}, 1, .95, 'zZy')
    q = Quadro(.560, .710, 460, 110); ct = lambda c, p: c.drawPath(mo.via([(0, 0), (.12, 0), (.18, .07), (.28, .10), (.38, .07), (.44, 0), (.56, 0), (.56, .05), *mo.curva(np.array([(.50, .10), (.42, .30), (.44, .48), (.53, .60)]), 8, False).tolist(), (.54, .705), (.02, .705), *mo.curva(np.array([(.03, .60), (.12, .48), (.14, .30), (.06, .10)]), 8, False).tolist(), (0, .05)], True), p); q.campo(0, .008, VERD, forma=lambda c, p: c.drawPath(mo.via(mo.curva(np.array([(.15, .14), (.41, .14), (.375, .30), (.40, .48), (.46, .63), (.10, .63), (.16, .48), (.185, .30)]), 5, True), True), p)); climbing(q, .28, .15, .46, False, .80, (CAL, OCRE), .85); m.vazado('ponta', q, ct, .038, [ry(PI / 2, .440), ry(-PI / 2, -.440)], 2, 40, 4); m.tabua('travessa', .860, .070, .034, [(0, .280, 0)], None, 1, .6, r=.006)
    for j in range(5): k = .26 + .03 * ((j * 7) % 3); m.solto('vara%d' % j, vara(k, 200 + j), [mat(rot_z(PI / 2 + .03 * (j - 2)), (.075 + .068 * j, .668 - k / 2, .262))], 22, peso=1.0); m.torno('prego%d' % j, [('p', .009, 0), ('p', .009, .004), ('p', .001, .010)], [mat(rot_x(PI / 2), (.075 + .068 * j, .655, .267))], 4, 6, .6)
    m.anc = dict(apoio1=[.265, .75, 0, .42, .50]); out.append(m); return out


def climbing2_(q, x, y, k, cores):
    fs, hs = nb.grande_bicho(x, y, k, False, 1.0); q.tece(fs, [cores[0]] * 4 + [cores[1]]); [q.fera(a, b, an, kk, v, cores[0]) for a, b, an, kk, v in hs]; return q


def vara(L, sem, w=.020):
    """A tally: a split hazel rod along x, one edge cut in notches, every fifth across its face; its butt painted. → (high, light)."""
    rs = np.random.default_rng(sem); q = Quadro(L, w, 1500, sem); n = int(L * .72 / .0095); x0 = L * .10
    for i in range(n):
        x = x0 + i * .0095 + (i // 5) * .004
        if x > L * .93: break
        q.F.z -= .0065 * passo(.0036, .0004, np.abs(q.X - x)) * (1 if i % 5 == 4 else passo(w * .42, w * .55, q.Y))
    q.cor((q.X < L * .055), (VERM, AZUL, OCRE)[sem % 3]); a = alta(L, w, .012, {'Z': q}, .003, .0016); return a, f.caixa(L, w, .012, .003)


# ------------------------------ the strong door and the small things ------------------------------
def porta_miudos():
    out = []; m = Movel('folha-tesouro'); W, H = 1.200, 2.600; q = Quadro(W, H, 560, 120); q.frinchas(5, .006, em_x=False); X, Y = q.X, q.Y; q.F.z += .0012 * np.sin(np.floor(X / W * 5) * 3.1); fx = (.330, .985, 1.640, 2.290); q.base = 0; q.fdo = .008
    for y0, y1, c in ((.390, .925, VERM), (1.045, 1.580, PRET), (1.700, 2.230, VERM)):   # (between the straps the pine is painted, and nails draw a guard of lozenges)
        q.cor((X > .105) & (X < 1.095) & (Y > y0) & (Y < y1), c, .96); [q.cor((X > .105) & (X < 1.095) & (np.abs(Y - y) < .007), OCRE) for y in (y0 + .012, y1 - .012)]
        n = 3; pw = .960 / n; h = (y1 - y0) / 2 - .045
        for i in range(n): cx = .120 + (i + .5) * pw; q.pregos([(cx + pw * .5 * u, (y0 + y1) / 2 + h * v) for k in np.arange(0, 1, .1) for u, v in ((1 - k, k), (-k, 1 - k), (k - 1, -k), (k, k - 1))], .0080, .005); q.pregos([(cx, (y0 + y1) / 2)], .024, .012); q.pregos([(cx + .046 * math.cos(a), (y0 + y1) / 2 + .046 * math.sin(a)) for a in np.arange(8) * TAU / 8], .0065, .004)
    for j, y in enumerate(fx):
        q.ferro([(.0, y), (.40, y), (.85, y), (1.02, y)], [.088, .080, .066, .040], .010); [q.ferro(np.concatenate([[(.90, y + s * .012), (1.00, y + s * .030)], mo.espiral(1.045, y + s * .062, .040, .010, -s * PI / 2, s * 1.4, 40)[4::5]]), [.034, .028, .022, .010], .009) for s in (1, -1)]
        [q.ferro(np.concatenate([[(x - .08, y + s * .02), (x - .02, y + s * .050)], mo.espiral(x + .012, y + s * .088, .034, .009, -s * PI / 2, s * 1.4, 40)[4::5]]), [.030, .024, .020, .010], .008) for x in ((.36, .66) if j in (0, 3) else (.36, .66)) for s in (1, -1)]; q.pregos([(x, y) for x in np.linspace(.13, .93, 8)], .0125, .006)
    m.tabua('campo', W, H, .020, [(W / 2, H / 2, .010)], {'Z': q}, 12, 1.0, 'Z', 0); q = Quadro(H, .090, 460, 121); q.pregos([(x, .045) for x in np.linspace(.05, H - .05, 21)], .0105, .005); q.risca(lambda c, p: [mo.ret(c, p, 0, y, H, y + .005) for y in (.016, .070)], .0024, VERM, 1); m.tabua('montante', .090, H, .034, [(.045, H / 2, .017), (W - .045, H / 2, .017)], {'Z': deita(q)}, 12, .8, 'xXZ', .006); q = Quadro(1.020, .090, 460, 122); q.pregos([(x, .045) for x in np.linspace(.05, .97, 8)], .0105, .005); m.tabua('travessa', 1.020, .090, .034, [(W / 2, y, .017) for y in (.045, H - .045)], {'Z': q}, 11, .8, 'yYZ', .006)
    q = Quadro(1.120, .100, 620, 123); q.campo(.014, .007, VERM); _travessa(q, 1.120, .076, 4, (CAL, OCRE, OCRE), 0, .012); m.tabua('tranca', 1.120, .100, .036, [(W / 2, 1.312, .064)], {'Z': q}, 1, 1.0, r=.008)
    g = nb.barra(np.array([(0, .075, .000), (0, .075, .058), (0, .060, .068), (0, -.060, .068), (0, -.075, .058), (0, -.075, .000)]), .030, n=5, ang=.5, chata=.5, liso=False); m.solto('gancho', g, [(x, 1.312, .024) for x in (.200, 1.000)], 4, peso=.9); an = np.linspace(.0, TAU, 90); m.solto('aldrava', nb.barra(np.stack([.058 * np.sin(an), .058 * np.cos(an), 0 * an], 1), .014, (.1, .9, 5), n=6, ang=.45, liso=False), [mat(rot_x(.10), (1.040, .770, .048))], 4, peso=.9); m.torno('bossa', [('p', .046, 0), ('p', .042, .008), ('p', .022, .018), ('p', .010, .024), ('p', .001, .025)], [mat(rot_x(PI / 2), (1.040, .832, .020))], 4, 12, .9); out.append(m)
    # scales of two pans, arm rings and cut metal on their board
    m = Movel('prata-corte'); q = Quadro(.360, .240, 900, 130); q.campo(.016, .006, AZUL); m.tabua('bandeja', .360, .024, .240, [(0, .012, 0)], {'Y': q}, 11, 1.0, r=.006); pf = [('p', .001, 0), ('p', .020, .001), ('p', .040, .010), ('p', .046, .018), ('p', .042, .018), ('p', .034, .010), ('p', .001, .004)]; m.torno('prato', pf, [(-.112, .0245, .045), (-.018, .0245, .060)], 4, 12, 1.2, cores=((.0165, .03, 'ouro'),)); m.solto('braco', nb.barra(np.array([(-.150, 0, 0), (-.10, .006, 0), (0, .010, 0), (.0, .010, 0), (.10, .006, 0), (.150, 0, 0)]) * [.72, 1, 1], .0085, (.1, .42, 5), n=5, ang=.5), [mat(rot_y(.22), (-.055, .032, -.050))], 4)
    def anel_(r, l, volta, s): a = np.linspace(.35, TAU - .35, 120); C = np.stack([r * np.sin(a), 0 * a + l * .5, r * np.cos(a) * .86], 1); return nb.barra(C, l, (.06, .94, volta), n=4, ang=.75, dmax=.02, liso=False)
    m.solto('anel', anel_(.036, .0115, 9, 1), [mat(rot_y(.4), (.066, .0245, .066)), mat(rot_y(2.6), (.138, .0245, .060)), mat(rot_y(-1.1) @ rot_z(.16), (.110, .031, .012))], 9, peso=1.2); rs = np.random.default_rng(6); m.tabua('corte', .026, .006, .011, [mat(rot_y(rs.uniform(0, 6)), (.095 + .052 * math.cos(i * 2.4) * (i / 9) ** .5, .0270 + .004 * (i % 2), -.074 + .026 * math.sin(i * 2.4) * (i / 9) ** .5)) for i in range(10)], None, 9, 1.0, 'xXYzZ', .0012); m.anc = None; out.append(m)
    m = Movel('varas'); rs = np.random.default_rng(8)
    for i in range(7): a = i * TAU / 6 if i < 6 else 0; r = .0165 if i < 6 else 0; m.solto('v%d' % i, vara((.42, .38, .44, .40, .36, .41, .43)[i], 210 + i), [mat(rot_x((.3, 1.2, -.4, .2, 2.0, -.9, .1)[i]) @ rot_z((.02, -.015, .01, -.02, .018, 0, 0)[i]), ((.012, -.01, .0, .015, -.02, .01, 0)[i], .026 + r * math.sin(a), r * 1.25 * math.cos(a)))], 21, peso=.8)
    for x in (-.09, .10): a = np.linspace(0, TAU * 2.0, 90); m.solto('no%d' % (x > 0), nb.barra(np.stack([x + .010 * a / TAU / 1.0, .026 + .0275 * np.sin(a), .0315 * np.cos(a)], 1), .0062, (.0, 1., 14), n=3, ang=1.0, liso=False), [(0, .003, 0)], 8, peso=.8)
    out.append(m)
    m = Movel('vela-rolo'); L = 1.560; R = .135; q = Quadro(TAU * R, L, 420, 131); n = 10; k = np.floor(q.Y / L * n) % 2; q.cor(k < .5, CAL); q.cor(k > .5, VERM); an = q.X / R; q.F.z += .010 * (np.sin(an * 3 + q.Y * 6) * .5 + .5 * np.sin(an * 7 + 2 * np.sin(q.Y * 9))) - .010 * passo(.010, .001, np.abs(q.X - .20 - .012 * np.sin(q.Y * 5))); ap = lambda y: 1 - sum(.20 * np.exp(-((y - c) / .05) ** 2) for c in (-.50, 0., .50))
    rolo = lambda U, V: (lambda y, a: np.stack([y, .052 + R * .92 + R * ap(y) * .92 * np.sin(a) * (1 - .12 * (np.sin(a) < 0)), -R * ap(y) * 1.06 * np.cos(a)], -1))((V - .5) * L, U * TAU + .6); m.pele('pano', rolo, TAU * R, L, 13, [0, .02, .1, .16, .18, .2, .3, .42, .47, .5, .53, .58, .7, .8, .82, .84, .9, .98, 1], q, id=5, fora=(0, .176, 0), longe=(2, 3), ang=80, peso=.7, fino=.0034)
    es = mo.espiral(.135, .135, .118, .010, 0, 4.0, 200); q = Quadro(.270, .270, 700, 132); q.cor(np.ones_like(q.X), CAL); q.risca(lambda c, p: c.drawPath(mo.fita(es, [.006] * 2), p), .008, PRET); m.vazado('ponta', q, lambda c, p: mo.disco(c, p, .135, .135, .122), .014, [ry(PI / 2, L / 2 - .008, .048), ry(-PI / 2, -L / 2 + .008, .048)], 5, 18, 3, .7, False)
    for c in (-.50, 0., .50): a = np.linspace(0, TAU * 2, 130); m.solto('corda%.0f' % (c * 10), nb.barra(np.stack([c - .014 + .028 * a / TAU / 2 * 1.0, .176 + (R * .80) * np.sin(a) * .95, R * .85 * np.cos(a)], 1), .017, (0., 1., 34), n=3, ang=.8, liso=False), [np.eye(4)], 8, peso=.6)
    m.tabua('calco', .090, .060, .280, [(s * .50, .030, 0) for s in (1, -1)] , None, 3, .7, r=.010); out.append(m); return out


# ------------------------------ the sets ------------------------------
def _unicos(ms, tam, ao=.22):
    """Several models that share pieces: each piece baked once (in the first that has it), read by all."""
    tam = tam // 2 if RASO else tam; vis, tudo = set(), []
    for m in ms:
        for q in m.p:
            if id(q) not in vis: vis.add(id(q)); q.modelo = m.nome; tudo.append(q)
    dens = f.empacota(tudo, tam, 4); print('  %.0f pontos/m, %s' % (dens, {m.nome: m.tri() for m in ms}), flush=True); return ms, f.grava(tudo, tam, MASC, ao_longe=ao, ao_perto=.022), dens


@feito
def cofre_e(tam=1024): ms, mp, dens = assado('cofre_e', lambda: _unicos([cofre()], tam)); entrega('cofre_e', ms, pinta(t.Tela(mp, dens), 1))
@feito
# (the first closed bed and its cloth are the feast hand's, carved deeper: nordico_festa.py — one name, one file, D-1094)
def cama_e(tam=1024): ms, mp, dens = assado('cama_e', lambda: _unicos([m for m in camas() if m.nome not in ('cama-fechada', 'cama-la')], tam, .35)); entrega('cama_e', ms, pinta(t.Tela(mp, dens), 3))
@feito
def mesa_e(tam=1024): ms, mp, dens = assado('mesa_e', lambda: _unicos(mesas(), tam)); entrega('mesa_e', ms, pinta(t.Tela(mp, dens), 5))
@feito
def movel_e(tam=1024): ms, mp, dens = assado('movel_e', lambda: _unicos(moveis(), tam)); entrega('movel_e', ms, pinta(t.Tela(mp, dens), 4))
@feito
def arca_e(tam=1024): ms, mp, dens = assado('arca_e', lambda: _unicos(arcas(), tam)); entrega('arca_e', ms, pinta(t.Tela(mp, dens), 2))
@feito
def porta_e(tam=1024): ms, mp, dens = assado('porta_e', lambda: _unicos(porta_miudos(), tam)); entrega('porta_e', ms, pinta(t.Tela(mp, dens), 6))
@feito
def pano_e(tam=1024): ms, mp, dens = assado('pano_e', lambda: _unicos(panos(), tam)); entrega('pano_e', ms, pinta(t.Tela(mp, dens), 7))


if __name__ == '__main__': A.main()
