# grego_b: ten tablets of the Greeks, in the manner of the vase — the beasts, the heroes and the omens (medusa minotauro cerbero ciclope hidra pegaso heracles
# hoplita delfos pandora). First the potter's means (the glaze, the incised line, limbs, hands, heads, cloth, snakes), then the ten scenes.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
from gente import cabeca
import carta, io

V = lambda *a: np.array(a, float)
RISCO = '#ee9a55'                                     # (what the point of the graver lays bare: the clay, brighter than the ground)
NEGRO, NEGRO2 = '#4b403c', '#120d0c'                  # (the glaze where it takes the light, and in its depth)
VINHO, VINHO2 = '#a33a30', '#5a1717'
BRANCO, BRANCO2 = '#f6ead0', '#cbb48c'
BARRO, BARRO2 = '#d9753a', '#9c4318'
OSSO, MEL = '#efc58e', '#c98a3c'


# ------------------------------ the potter's means ------------------------------
def limites(path): b = path.getBounds(); return b.left(), b.top(), b.right(), b.bottom()
def caminho_(a): return a if isinstance(a, skia.Path) else mo.via(a, True)
def limpa(p): q = skia.Path(); return skia.Simplify(caminho_(p))


def verniz(L, a, z=.006, red=.008, omb=.035, tom=(NEGRO, NEGRO2), w=.0024, risco=RISCO, foco=(.28, .80), **k):
    """A form in glaze: lit from the upper left, dark on the other side, its edge laid bare by the graver."""
    p = caminho_(a); x0, y0, x1, y1 = limites(p); c = (x0 + (x1 - x0) * foco[0], y0 + (y1 - y0) * foco[1]); r = max(hypot(x1 - x0, y1 - y0) * .72, 1e-3)
    L.forma(p, (tom[0], tom[1], c, r), z, red, omb, linha=(w, risco) if w else None, **k); return p


def suave(L, a, cor, alfa=.5, bor=.012, corta=None):
    """A breath of colour with no edge: a glow, a shade, the shine on the glaze."""
    T = getattr(L, 'T', L); k = getattr(L, 'k', 1.); p = L.p(caminho_(a)) if isinstance(L, Lugar) else caminho_(a); c = T.cs[0]
    q = skia.Paint(AntiAlias=True, Color=_c4(cor, alfa), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, float(bor * k)))
    if corta is not None:
        c.save(); c.clipPath(L.p(caminho_(corta)) if isinstance(L, Lugar) else caminho_(corta), skia.ClipOp.kIntersect, True)
    c.drawPath(p, q)
    if corta is not None: c.restore()


def _c4(cor, alfa): r, g, b = (int(round(float(v) * 255)) for v in hexa(cor)); return skia.Color(r, g, b, int(255 * alfa))


def inc(L, pts, w=.0028, cor=RISCO, cava=.8, n=8, pontas=None):
    """The incised line: fine at both ends, sure in the middle."""
    P = ab(pts, n) if len(pts) > 2 else np.asarray(pts, float); L.linha(P, pontas or [w * .35, w, w, w * .45], cor, cava)


def incs(L, linhas, w=.0028, cor=RISCO, cava=.8):
    for q in linhas: inc(L, q, w, cor, cava)


def normais_(P): d = np.gradient(np.asarray(P, float), axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); return np.stack([-d[:, 1], d[:, 0]], 1)
def ao_lado(P, d): P = np.asarray(P, float); d = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(d)), d) if np.ndim(d) else d; return P + normais_(P) * np.reshape(d, (-1, 1) if np.ndim(d) else ())


def carne(a, b, esq, dir_, n=22):
    """The flesh round a bone from a to b: how far it stands to the left and to the right at even steps."""
    a, b = V(*a), V(*b); d = b - a; q = V(-d[1], d[0]) / max(np.hypot(*d), 1e-9); t = np.linspace(0, 1, n)
    f = lambda e: mo.curva(np.stack([np.linspace(0, 1, len(e)), e], 1), 6)
    E, D = f(esq), f(dir_); E = np.interp(t, E[:, 0], E[:, 1]); D = np.interp(t, D[:, 0], D[:, 1]); P = a + d * t[:, None]
    return np.vstack([P + q * E[:, None], (P - q * D[:, None])[::-1]])


def perna(L, quadril, joelho, tornozelo, pe, k=1., s=1, z=.010, tom=(NEGRO, NEGRO2), w=.0024, risco=RISCO, musculo=True, coxa=1., **q):
    """A leg, thick in the thigh and tight at the knee. s=+1: its front lies to the left of the line from hip to foot (it looks left); −1: to the right. pe: the angle of the foot."""
    H, J, A = V(*quadril), V(*joelho), V(*tornozelo); e = lambda l: [v * k for v in l]
    fr, tr = e([.070 * coxa, .078 * coxa, .072 * coxa, .056, .041, .037]), e([.078 * coxa, .074 * coxa, .062 * coxa, .048, .037, .034]); cf, ct = e([.036, .037, .032, .025, .020, .019]), e([.034, .052, .058, .040, .022, .021])
    a = carne(H, J, *((fr, tr) if s > 0 else (tr, fr))); b = carne(J, A, *((cf, ct) if s > 0 else (ct, cf))); g = pe
    f = [(-.034, .016), (-.040, -.010), (-.030, -.030), (.020, -.026), (.060, -.032), (.105, -.030), (.122, -.020), (.112, -.006), (.075, .006), (.040, .020), (.022, .040), (-.018, .040)]; f = [(x, y if s < 0 else -y) for x, y in f]
    P = limpa(une(a, b, bola(J[0], J[1], .037 * k), mo.poe(cv(f, 6), A[0], A[1], g, k))); verniz(L, P, z, .011, .036 * k + .004, tom, w, risco, **q)
    if musculo:
        ex = lambda A_, B_, t, o: tuple(A_ + (B_ - A_) * t + V(-(B_ - A_)[1], (B_ - A_)[0]) / np.hypot(*(B_ - A_)) * o * k * s)
        incs(L, [[ex(H, J, .30, .030), ex(H, J, .55, .034), ex(H, J, .80, .018)], [ex(H, J, .35, -.018), ex(H, J, .60, -.010), ex(H, J, .86, -.016)], [ex(H, J, .92, .026), ex(H, J, .97, .004), ex(J, A, .05, .020)],
                 [ex(J, A, .10, -.004), ex(J, A, .32, -.012), ex(J, A, .62, .002)], [ex(J, A, .92, -.010), ex(J, A, .965, -.002), ex(J, A, .93, .008)]], .0024 * min(1.2, max(.7, k)), risco)
        sg = 1 if s < 0 else -1; T_ = lambda x, y: tuple(mo.poe([(x, y * sg)], A[0], A[1], g, k)[0]); incs(L, [[T_(.090, -.020), T_(.106, -.015), T_(.113, -.018)], [T_(.082, -.008), T_(.096, -.004)]], .0018 * k, risco)
    return P


def braco(L, ombro, cotovelo, punho_, k=1., s=1, z=.016, tom=(NEGRO, NEGRO2), w=.0024, risco=RISCO, musculo=True, une_=(), **q):
    """An arm from the shoulder to the wrist, swelling at the shoulder and under the elbow. s: the side on which the upper arm bulges."""
    O, C, P_ = V(*ombro), V(*cotovelo), V(*punho_); e = lambda l: [v * k for v in l]
    a = carne(O, C, *((e([.044, .046, .042, .038, .030, .027]), e([.044, .036, .030, .030, .028, .026])) if s > 0 else (e([.044, .036, .030, .030, .028, .026]), e([.044, .046, .042, .038, .030, .027]))))
    b = carne(C, P_, e([.027, .036, .033, .025, .018, .016]), e([.026, .034, .031, .024, .018, .016]))
    P = limpa(une(a, b, bola(O[0], O[1], .046 * k), bola(C[0], C[1], .027 * k), *une_)); verniz(L, P, z, .010, .028 * k + .003, tom, w, risco, **q)
    if musculo:
        ex = lambda A_, B_, t, o: tuple(A_ + (B_ - A_) * t + V(-(B_ - A_)[1], (B_ - A_)[0]) / np.hypot(*(B_ - A_)) * o * k * s)
        incs(L, [[ex(O, C, .22, .026), ex(O, C, .40, .002), ex(O, C, .26, -.024)], [ex(O, C, .48, .010), ex(O, C, .72, .016), ex(O, C, .92, .006)],
            [ex(C, P_, .10, .008), ex(C, P_, .42, .010), ex(C, P_, .74, .002)]], .0022 * min(1.2, max(.7, k)), risco)
    return P


def mao(L, x, y, g, k=1., tipo='punho', s=1, z=.022, tom=(NEGRO, NEGRO2), w=.0022, risco=RISCO):
    """A hand from its wrist, the fingers along g. tipo: punho (closed on a shaft that crosses it), aberta (the fingers together, the thumb off), leque (spread), pega (hooked over an edge). s: the side of the thumb."""
    M = L.em(x, y, k, g, False); f = lambda pts: [(a, b * s) for a, b in pts]; W = w / max(k, .2)
    if tipo == 'punho':
        verniz(M, cv(f([(-.010, -.017), (-.004, .018), (.024, .032), (.052, .030), (.066, .012), (.064, -.016), (.048, -.032), (.020, -.030)]), 6), z, .009, .02, tom, W, risco)
        incs(M, [f([(.030, -.012 + .0), (.048, -.014), (.063, -.012)]), f([(.030, .002), (.050, .001), (.066, .003)]), f([(.030, .015), (.048, .016), (.062, .018)])], .0024, risco)
        verniz(M, cv(f([(.008, .022), (.020, .040), (.040, .042), (.056, .034), (.050, .024), (.028, .022)]), 5), z + .005, .006, .01, tom, W, risco); return
    dd = {'aberta': [(-.10, .062, -.015), (-.03, .070, -.005), (.03, .068, .006), (.10, .058, .016)], 'leque': [(-.42, .056, -.016), (-.14, .068, -.006), (.12, .068, .006), (.40, .058, .016)],
        'pega': [(-.35, .050, -.016), (-.25, .056, -.006), (-.18, .056, .006), (-.12, .050, .016)]}[tipo]
    dobra = -.9 if tipo == 'pega' else -.10
    ded = []
    for a, c, o in dd:
        u = np.linspace(0, 1, 9); an = a + dobra * u
        P = np.stack([.040 + np.concatenate([[0], np.cumsum(np.cos(an[1:]))]) * c / 8, o + np.concatenate([[0], np.cumsum(np.sin(an[1:]))]) * c / 8], 1)
        ded.append(mo.fita(f(P), [.0155, .0150, .0135, .0105]))
    pol = mo.fita(f(ab([(.008, .012), (.024, .030), (.046, .040 if tipo != 'pega' else .030)], 5)), [.018, .016, .012]); palma = cv(f([(-.010, -.016), (-.008, .016), (.018, .025), (.044, .022), (.050, .0), (.042, -.024), (.016, -.024)]), 6)
    verniz(M, pol, z - .002, .006, .008, tom, W, risco)
    for q in ded: verniz(M, q, z, .006, .008, tom, W, risco)
    verniz(M, palma, z + .001, .007, .016, tom, 0, risco); inc(M, f([(.004, .010), (.020, .004), (.034, .012)]), .0020, risco)


def rosto(L, x, y, k=1., g=0., vira=False, z=.020, tom='negro', cabelo='curto', cor_cabelo=None, cor_barba=None, cor_fita=VINHO, w=.0024, **o):
    """A head in profile on its neck, by the workshop's own drawing, turned to glaze (negro), to a woman's white (branco) or to bare clay (barro)."""
    M = L.em(x, y, k, g, vira); W = w / k
    pele, linha_, olho, iris = {'negro': ((NEGRO, NEGRO2), RISCO, RISCO, NEGRO2), 'branco': ((BRANCO, '#dcc49a'), '#5a1f18', '#fffaf0', '#1a1110'), 'barro': (('#f0a463', '#cc6d33'), '#1c1210', '#f8e6c4', '#1a1110')}[tom]
    cab = cor_cabelo or (NEGRO, NEGRO2); bar = cor_barba or cab; claro = lambda c: RISCO if tom != 'barro' else '#1c1210'; dentro = []; borda = RISCO if tom != 'barro' else '#1c1210'
    for nome, P, larg in cabeca(cabelo=cabelo, **o):
        if nome in ('base', 'sombra', 'corado', 'claro'): continue
        if nome == 'pele': verniz(M, P, z, .012, .05, pele, W, linha_ if tom != 'negro' else RISCO)
        elif nome == 'cabelo': verniz(M, P, z + .003, .008, .03, cab, W, borda); dentro.append(mo.via(P, True))
        elif nome == 'cacho': verniz(M, bola(P[0], P[1], P[2], n=14), z + .004, .005, .010, cab, W * .8, borda)
        elif nome == 'barba': verniz(M, P, z + .004, .007, .02, bar, W, borda); dentro.append(mo.via(P, True))
        elif nome == 'mecha': M.linha(P, [larg * .5, larg * .8, larg * .4], borda, .7)
        elif nome == 'olho': M.forma(P, olho, z + .008, .003, .008, linha=(W * .7, linha_))
        elif nome == 'iris': M.mancha(bola(P[0], P[1], P[2] * 1.05, n=16), iris)
        elif nome == 'linha': M.linha(P, np.array([.5, 1, .6]) * larg * .95, linha_, .6)
        elif nome == 'labio': M.linha(P, larg * .9, linha_ if tom != 'branco' else VINHO, .7)
        elif nome == 'orelha': verniz(M, P, z + .008, .005, .010, pele, W, linha_)
        elif nome in ('fita', 'veu', 'chapeu', 'aba', 'elmo', 'penacho'):
            if larg is None: verniz(M, P, z + .010, .006, .012, cor_fita if isinstance(cor_fita, tuple) else (cor_fita, VINHO2), W, borda)
            else: M.forma(mo.fita(P, larg), cor_fita if isinstance(cor_fita, str) else cor_fita[0], z + .010, .004, .006, linha=(W * .7, borda))
    return M


def pano(L, contorno, tom, pregas=(), z=.012, larg=.018, w=.0024, risco=RISCO, alto=.004, claro=None, red=.010, omb=.030):
    """Cloth: its outline, and its folds — each a soft ridge with an incised valley beside it."""
    p = limpa(caminho_(contorno)); verniz(L, p, z, red, omb, tom, w, risco)
    with L.dentro(p):
        for q in pregas:
            P = ab(q, 8) if len(q) > 2 else np.asarray(q, float); b = mo.fita(P, [larg * .5, larg, larg * 1.15]); x0, y0, x1, y1 = limites(b)
            L.forma(b, (claro or tom[0], tom[1], (x0, y1), (x1, y0)), z + alto * .4, red + alto, larg * .55); L.linha(ao_lado(P, larg * .52), [w * .5, w, w], risco, .8)
    L.risco(p, w, risco, .5); return p


def semeia(L, dentro_, passo, cor, r=.0035, jeito='cruz', g=0., w=.0022):
    """The weaver's little marks over a cloth: crosses, dots, rings, stars."""
    p = caminho_(dentro_); x0, y0, x1, y1 = limites(p)
    with L.dentro(p):
        for j in range(int((y1 - y0) / passo) + 2):
            for i in range(int((x1 - x0) / passo) + 2):
                x, y = x0 + (i + .5 * (j % 2)) * passo, y0 + j * passo
                if jeito == 'ponto': L.mancha(bola(x, y, r, n=10), cor)
                elif jeito == 'anel': L.risco(bola(x, y, r * 1.3, n=14), w, cor, .5); L.mancha(bola(x, y, r * .45, n=8), cor)
                else: [L.linha(mo.poe([(-r, 0), (r, 0)], x, y, a + g), w, cor, .5) for a in ((0, pi / 2) if jeito == 'cruz' else (0, pi / 3, 2 * pi / 3))]


def barra(L, pts, larg, cor, risco=RISCO, jeito='dente', passo=.016, z=.018, w=.0020):
    """A woven border along a line, with its teeth, its key or its beads."""
    P = np.asarray(pts, float); f = mo.fita(P, larg, (0, 0)); L.forma(f, cor, z, .003, .006, linha=(w, risco)); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); N = normais_(P); m = max(2, int(s[-1] / passo))
    at = lambda u, o: V(*(np.interp(u * s[-1], s, P[:, j]) + o * np.interp(u * s[-1], s, N[:, j]) for j in (0, 1)))
    for i in range(m):
        a, b, c = i / m, (i + .5) / m, (i + 1) / m; h = larg * .30
        if jeito == 'dente': L.linha([at(a, -h), at(b, h), at(c, -h)], w, risco, .6)
        elif jeito == 'conta': L.mancha(bola(*at(b, 0), larg * .22, n=12), risco)
        else: L.linha([at(a, -h), at(a, h), at(b + .25 / m, h), at(b + .25 / m, -h * .2), at(b, -h * .2)], w, risco, .6)


def chao(T, claro, escuro, foco=(.40, .50), r=.62, sombra=.35):
    """The clay of the ground, warm where the light of the story stands, burnt toward the edges."""
    T.mancha(caixa(-1, -1, 2, 2), (claro, escuro, foco, r))
    if sombra: suave(T, une_dif(caixa(-1, -1, 2, 2), caixa(.045, .045, .755, .855)), '#2a0f08', sombra, .05)


def une_dif(a, b): return skia.Op(caminho_(a), caminho_(b), skia.PathOp.kDifference_PathOp)


def ornato(T, desenha, cor, cava=.7):
    """A run of ornament from the workshop's words, painted and cut: desenha(canvas, paint)."""
    p = skia.Paint(AntiAlias=True, Color=_c4(cor, 1.)); desenha(T.cs[0], p); g = int(255 * cava); desenha(T.cs[2], skia.Paint(AntiAlias=True, Color=skia.Color(g, g, g)))


def pronto(T, macio=.0065, **k):
    """The sheet off the wheel: the swell of each form smoothed where no line runs (the chisel's facets go), then the years."""
    F = T.folha(vario=.10, mao=.0005, corte=.0013); i = F.ids; b = np.zeros(i.shape, bool); b[:, 1:] |= i[:, 1:] != i[:, :-1]; b[1:] |= i[1:] != i[:-1]
    d = nd.distance_transform_edt(~b, sampling=(1 / F.py, 1 / F.px)).astype(np.float32); t = np.clip(d / (macio * 2.2), 0, 1); t = t * t * (3 - 2 * t); F.z = F.z * (1 - t) + borra(F.z, macio * F.px, False, False) * t
    return acaba(F, **dict(dict(sujo=.03), **k))


def _grava(q, base, q_cor=84, q_rel=86, teto=228 * 1024):
    """The files of a picture, a breath coarser when its scales and rays would weigh more than a tablet may."""
    while True:
        b = _grava0(q, base, q_cor, q_rel)
        if b <= teto or q_cor < 60: return b
        q_cor -= 4; q_rel -= 5


_grava0 = carta.grava; carta.grava = _grava


# ------------------------------ snakes ------------------------------
def cabeca_cobra(L, x, y, g, k, vira=False, abre=.55, tom=(NEGRO, NEGRO2), ventre=BRANCO, olho='#ffd86a', z=.020, lingua=True, crista=None, w=.030, risco=RISCO):
    """A snake's head in profile from the nape, one unit long: the jaw let down, the fangs, the forked tongue."""
    M = L.em(x, y, k, g, vira); a = -abre; H = V(.26, -.05); jaw = lambda pts: [tuple(q) for q in mo.poe(pts, H[0], H[1], a)]
    M.forma(cv([(.20, .02), (.60, .10), (.90, .02), *jaw([(.60, -.02), (.30, -.05)])], 6), VINHO2, z - .003, .002, .02)
    if lingua:
        t = ab([(.36, -.06), tuple(V(.70, -.10 - .45 * abre)), tuple(V(1.05, -.02 - .7 * abre)), (1.30, .02 - .8 * abre)], 6); M.forma(mo.fita(t, [.07, .055, .045]), '#e04a34', z + .002, .010, .02)
        for s in (1, -1): M.linha([tuple(t[-1]), tuple(t[-1] + V(.10, .05 * s)), tuple(t[-1] + V(.20, .12 * s))], [.045, .03, .008], '#e04a34')
    verniz(M, cv(jaw([(-.30, .02), (-.02, .06), (.30, .05), (.62, .055), (.70, .01), (.60, -.05), (.30, -.11), (-.05, -.15), (-.34, -.12)]), 6), z, .05, .07, tom, w, risco)
    if ventre: M.linha(jaw([(-.10, -.10), (.25, -.065), (.56, -.015)]), [.03, .05, .02], ventre)
    for u in (.60, .42): M.forma(jaw([(u - .03, .045), (u + .01, .17 if u > .5 else .13), (u + .045, .045)]), BRANCO, z + .004, .006, .01)
    if crista:
        for i, c in enumerate(np.linspace(0, 1, 5)): p = V(.36 - .52 * c, .28 - .05 * c); pena(M, p, 1.75 + .95 * c, .30 - .05 * i % .1, .13, crista[i % len(crista)], z - .002 + .001 * i, .35, (w * .8, risco))
    S = cv([(-.16, -.16), (-.18, .10), (-.02, .24), (.20, .30), (.40, .30), (.52, .22), (.74, .17), (.93, .11), (1.0, .03), (.95, -.04), (.70, -.02), (.48, -.05), (.26, -.09), (.05, -.18)], 6)
    verniz(M, S, z + .003, .055, .10, tom, w, risco)
    for u, h in ((.90, .20), (.74, .11)): M.forma([(u - .035, -.02), (u - .02, -.02 - h * .6), (u + .01, -.02 - h), (u + .035, -.015)], BRANCO, z + .006, .006, .01)
    inc(M, [(.94, .005), (.70, .03), (.46, .0), (.26, -.03), (.14, -.10)], w * 1.1, risco); inc(M, [(.28, .20), (.42, .235), (.56, .17), (.66, .13)], w * 1.3, risco); M.mancha(bola(.90, .055, .022, n=10), risco)
    M.forma(cv([(.33, .125), (.42, .185), (.53, .14), (.44, .085)], 6), olho, z + .012, .012, .03, linha=(w * .7, NEGRO2)); M.mancha(cv([(.435, .175), (.455, .135), (.44, .095), (.42, .135)], 4), NEGRO2)
    for i in range(3): inc(M, [(.02 - .10 * i, .20 - .02 * i), (.08 - .10 * i, .06), (.0 - .09 * i, -.10)], w * .8, risco)
    return M


def cobra(L, pts, larg, k=None, vira=None, abre=.55, tom=(NEGRO, NEGRO2), ventre=BRANCO, lado=1, z=.010, n=12, passo=None, pinta=VINHO, w=.0022, risco=RISCO, cabeca_=True, **c):
    """A snake along a line, tail first: scales incised, the belly in pale bars on one side, spots on the back, its head at the end."""
    P = ab(pts, n); f = limpa(mo.fita(P, larg, (1, 1)))
    L.forma(f, (tom[0], tom[1], tuple(P[len(P) // 2] + V(-.05, .06)), .30), z, .014, max(larg) * .55, linha=(w, risco))
    lg = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(larg)), larg); m = np.mean(larg); passo = passo or m * .26
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); Nn = normais_(P); at = lambda u, o: V(*(np.interp(u, s, P[:, j]) + o * np.interp(u, s, Nn[:, j]) for j in (0, 1))); L_ = lambda u: np.interp(u, s, lg)
    with L.dentro(f):
        escama_linha(L, P[::3], max(larg), passo, risco, w * .62)
        if ventre:
            u = 0
            while u < s[-1]: h = L_(u); L.mancha(mo.fita([at(u, lado * h * .52), at(u + h * .10, lado * h * .20)], [h * .24, h * .12]), ventre); u += h * .36
        if pinta:
            u = m
            while u < s[-1] - m * .5: h = L_(u); L.forma(bola(*at(u, -lado * h * .14), h * .17, n=14), pinta, z + .004, .012, h * .3, linha=(w * .7, risco)); u += h * 1.25
        suave(L, mo.fita(ao_lado(P, .12 * m * (-lado)), m * .10), '#ffffff', .22, m * .08)
    if not cabeca_: return P
    k = k or larg[-1] * 2.5; d = P[-1] - P[-4]; vira = d[0] < 0 if vira is None else vira
    cabeca_cobra(L, P[-1][0], P[-1][1], atan2(d[1], d[0]) - (pi if vira else 0), k, vira, abre, tom, ventre, z=z + .010, risco=risco, **c); return P


# ------------------------------ the ten ------------------------------
PEDRA = ('#c9c0b0', '#837a6d')


def _petrificado(T, x, y, k, vira, seed):
    """A warrior caught in the look: already stone up to the breast, the head and the raised arm still his own."""
    L = T.em(x, y, k, 0, vira); q = dict(tom=PEDRA, risco='#4a4238'); z = .004
    L.linha([(.30, -.05), (.30, .98)], .016, '#5d5348'); L.forma(cv([(.30, 1.10), (.275, 1.0), (.30, .965), (.325, 1.0)], 5), PEDRA[0], z + .004, .004, .01, linha=(.004, '#4a4238'))
    perna(L, (-.02, .46), (-.10, .24), (-.16, .02), 0, 1.05, -1, z, **q); perna(L, (.05, .46), (.12, .25), (.09, .02), 0, 1.05, -1, z + .004, **q)
    pano(L, cv([(-.09, .60), (.10, .60), (.15, .42), (.14, .36), (.02, .38), (-.12, .35), (-.13, .42)], 6), PEDRA, [[(-.06 + .05 * i, .58), (-.08 + .065 * i, .37)] for i in range(4)], z + .008, .022, risco='#4a4238')
    verniz(L, cv([(-.10, .86), (.08, .87), (.12, .76), (.09, .60), (-.09, .59), (-.12, .74)], 6), z + .010, .012, .05, PEDRA, risco='#4a4238')
    rosto(L, .005, .985, .62, -.04, z=z + .012, elmo=True, barba=True, cor_barba=(VINHO, VINHO2), cor_fita=(NEGRO, NEGRO2))
    braco(L, (.04, .82), (.17, .72), (.30, .78), 1.05, -1, z + .026); mao(L, .295, .775, .25, 1.1, z=z + .03)
    E = bola(-.02, .62, .19, .20, n=48); verniz(L, E, z + .030, .016, .05, PEDRA, risco='#4a4238'); L.risco(bola(-.02, .62, .155, .165, n=40), .005, '#4a4238'); r = np.random.default_rng(seed)
    for i in range(6):
        a = 2 * pi * i / 6 + r.uniform(-.3, .3); P = [V(-.02, .62)]
        for j in range(4): P.append(P[-1] + V(cos(a), sin(a)) * .05); a += r.uniform(-.7, .7)
        L.linha(P, [.007, .005, .003], '#3a332b', .9)


def medusa():
    """The look of the Gorgon: her face full to the eye, the live snakes, two men going to stone at her sides."""
    T = nova('#a83a22', 11); chao(T, '#d4552f', '#5a1610', (.40, .47), .56); C = V(.40, .485)
    for i in range(36):                                               # (what goes out from her: rays that are hot near and burnt far)
        a = 2 * pi * i / 36 + .04; T.mancha(mo.poe([(.10, -.004), (.80, -.036), (.80, .036), (.10, .004)], C[0], C[1], a), '#f0803c' if i % 2 else '#7c2114', .30)
    _petrificado(T, .112, .055, .505, False, 3); _petrificado(T, .690, .040, .520, True, 8)
    suave(T, bola(.40, .40, .22, .28), '#2a0806', .75, .05); N = T.em(0, 0); F = T.em(.40, .43)
    tras = [[(.35, .54), (.25, .64), (.215, .75), (.275, .795)], [(.39, .58), (.36, .72), (.41, .82), (.485, .80)], [(.46, .55), (.56, .64), (.625, .74), (.570, .815)]]
    for i, p in enumerate(tras): cobra(N, p, [.054, .048, .038, .028], .098, None, .50, tom=('#5a4a40', '#1a1210'), ventre='#d9b06a', lado=1 if i % 2 else -1, z=.008, pinta='#7c2a20')
    e = lambda pts: list(pts) + [(-x, y) for x, y in list(pts)[::-1]]
    cab = cv(e([(.0, .215), (.10, .205), (.17, .15), (.190, .05), (.175, -.06), (.13, -.15), (.06, -.10)]), 7); verniz(F, cab, .012, .016, .05)
    frente = [[(.31, .52), (.215, .57), (.150, .635), (.125, .690)], [(.49, .52), (.585, .57), (.650, .625), (.690, .690)], [(.33, .37), (.225, .35), (.245, .24), (.205, .165)], [(.47, .37), (.575, .35), (.555, .24), (.595, .165)],
              [(.36, .56), (.300, .665), (.350, .745), (.385, .690)], [(.44, .56), (.515, .650), (.500, .735), (.455, .745)]]
    # her neck, the scaled aegis on her shoulders
    verniz(F, cv([(-.085, -.12), (-.076, -.24), (-.11, -.33), (.11, -.33), (.076, -.24), (.085, -.12)], 6), .010, .012, .05, (BRANCO, '#a98a5e'), risco='#5a1f18'); suave(F, bola(0, -.20, .085, .035), '#7c2a1c', .6, .015)
    eg = cv([(-.075, -.265), (-.17, -.290), (-.26, -.34), (-.31, -.47), (.31, -.47), (.26, -.34), (.17, -.290), (.075, -.265), (.0, -.315)], 8)
    verniz(F, eg, .016, .014, .05); escamas_em(F, eg, (-.34, -.48, .34, -.25), .026, RISCO, .0022, 1)
    with F.dentro(eg): [F.forma(bola(.052 * i, -.352 - .040 * abs(i) ** .5 * .8, .0085, n=14), (VINHO, BRANCO)[i % 2], .020, .008, .008, linha=(.0018, RISCO)) for i in range(-5, 6)]
    F.ouro(mo.fita(ab([(-.085, -.262), (-.045, -.300), (.0, -.318), (.045, -.300), (.085, -.262)], 8), .014), .026, .004, .006, (.002, NEGRO2))
    for i in range(6): cobra(N, frente[i], [.058, .052, .040, .028], .100, None, .62, ventre=BRANCO, lado=-1 if i % 2 else 1, z=.018, pinta=VINHO)
    _gorgona(F)
    return pronto(T)


def _gorgona(F):
    """Her face, square to whoever looks: the brow drawn down, the eyes lit, the teeth of a boar."""
    PELE = ('#f7e3bb', '#c08a55'); S = '#5a1f18'
    face = cv([(.0, .150), (.075, .142), (.125, .105), (.148, .045), (.150, -.020), (.140, -.080), (.108, -.140), (.060, -.182), (.0, -.196), (-.060, -.182), (-.108, -.140), (-.140, -.080),
        (-.150, -.020), (-.148, .045), (-.125, .105), (-.075, .142)], 7)
    verniz(F, face, .026, .020, .085, PELE, .0030, S, (.5, .62))
    with F.dentro(face):
        for s in (1, -1):
            suave(F, bola(s * .072, .030, .066, .040), '#7c2a1c', .55, .016)
            suave(F, cv([(s * .15, .0), (s * .10, -.05), (s * .085, -.10), (s * .12, -.15), (s * .18, -.1)], 5), '#8a3c22', .55, .014)
            suave(F, cv([(s * .018, .02), (s * .036, -.03), (s * .044, -.055), (s * .024, -.045)], 5), '#8a3c22', .6, .006)
        suave(F, bola(0, -.118, .085, .045), '#8a3020', .45, .012); suave(F, caixa(-.012, -.05, .010, .09), '#fff6dc', .55, .006)
    # the hair about the brow: a row of curls, each its own whorl
    for i in range(11):
        a = pi * (i + .5) / 11; x, y = .142 * cos(a) * 1.02, .030 + .118 * sin(a); verniz(F, bola(x, y, .0215, n=22), .040, .010, .018, w=.0022); F.linha(mo.espiral(x, y, .016, .003, a, 1.4 if x > 0 else -1.4, 24), .0024, RISCO, .7)
    # the mouth
    B = cv([(-.090, -.108), (-.060, -.086), (0, -.080), (.060, -.086), (.090, -.108), (.088, -.136), (.050, -.150), (0, -.153), (-.050, -.150), (-.088, -.136)], 6); F.forma(B, '#3a0a0a', .030, .001, .01, linha=(.007, '#9c2a22'))
    with F.dentro(B):
        F.forma(cv([(-.034, -.120), (0, -.108), (.034, -.120), (.030, -.150), (0, -.170), (-.030, -.150)], 6), '#c8402e', .034, .008, .02, linha=(.002, '#5a1010'))
        for i in range(-4, 5): x = i * .0165; F.forma(cv([(x - .0078, -.076), (x + .0078, -.076), (x + .0066, -.1035), (x, -.107), (x - .0066, -.1035)], 3), BRANCO, .036, .004, .006, linha=(.0018, S))
    for s in (1, -1):
        F.forma([(s * .052, -.090), (s * .078, -.087), (s * .072, -.128)], BRANCO, .042, .006, .010, linha=(.0022, S))
        F.forma(cv([(s * .046, -.150), (s * .068, -.140), (s * .072, -.105), (s * .066, -.092), (s * .054, -.110)], 5), BRANCO, .044, .006, .010, linha=(.0022, S))
        F.linha(ab([(s * .040, -.050), (s * .080, -.066), (s * .112, -.118)], 6), [.002, .006, .002], S, .9); F.linha(ab([(s * .100, -.030), (s * .122, -.055), (s * .128, -.090)], 6), [.001, .004, .001], S, .6)
    # the nose
    nz = cv([(-.014, .050), (-.013, .0), (-.022, -.034), (-.040, -.052), (-.030, -.066), (-.010, -.064), (0, -.072), (.010, -.064), (.030, -.066), (.040, -.052), (.022, -.034), (.013, .0), (.014, .050)], 6)
    F.forma(nz, ('#fbe9c4', '#d9a56c', (0, -.02), .06), .030, .013, .018); F.linha(nz[6:-6], .0026, S, .6)
    for s in (1, -1): F.mancha(bola(s * .019, -.0585, .0075, .0045, s * .4, n=12), '#3a0f0c')
    # the eyes: lit
    for s in (1, -1):
        O = cv([(s * .022, .010), (s * .045, .034), (s * .078, .046), (s * .112, .044), (s * .100, .014), (s * .070, -.002), (s * .042, -.002)], 6)
        suave(F, O, '#fff0a0', .8, .012); F.forma(O, ('#fffbe0', '#ffc23c', (s * .070, .022), .050), .034, .010, .016, linha=(.006, '#2a0c0a'))
        F.mancha(bola(s * .066, .022, .0195, n=24), '#d9481c'); F.mancha(bola(s * .066, .022, .0150, n=24), '#ffdc50')
        F.mancha(cv([(s * .066, .040), (s * .0725, .022), (s * .066, .004), (s * .0595, .022)], 5), '#160706'); F.mancha(bola(s * .060, .030, .0036, n=8), '#ffffff')
        F.forma(mo.fita(ab([(s * .012, .026), (s * .040, .050), (s * .080, .066), (s * .126, .062)], 7), [.012, .020, .017, .006]), ('#e8bd85', '#a8683c', (s * .05, .07), .08), .038, .010, .010)
        F.linha(ab([(s * .010, .040), (s * .040, .064), (s * .082, .082), (s * .132, .076)], 7), [.006, .015, .012, .003], '#1c0f0d', .6)
        F.linha(ab([(s * .006, .072), (s * .011, .058), (s * .008, .046)], 5), [.001, .004, .002], S, .9)


def junco(T, x, y, alto, cai, cor, seed=1, z=.004, espiga='#5a2a16'):
    """A reed of the marsh, its leaves and its brown head."""
    r = np.random.default_rng(seed); P = ab([(x, y), (x + cai * .25, y + alto * .5), (x + cai, y + alto)], 10); T.forma(mo.fita(P, [.007, .006, .004]), cor, z, .003, .006)
    for s_, h in ((1, .25), (-1, .45), (1, .62)): p = P[int(h * len(P))]; T.forma(mo.fita(ab([p, p + V(.030 * s_, .055), p + V(.075 * s_, .050 + r.uniform(-.02, .02))], 8), [.012, .011, .002]), cor, z + .001, .003, .006)
    if espiga: T.forma(mo.fita(P[-5:-1] - (P[-1] - P[-3]) * 1.2, [.013, .017, .015]), espiga, z + .003, .006, .008, linha=(.0016, RISCO))


def hidra():
    """The serpent of the marsh: seven heads in a fan, and out of the neck that was cut, among sparks, two more."""
    T = nova('#8d8a3c', 21); chao(T, '#d2c468', '#3f4c22', (.41, .60), .60); N = T.em(0, 0); LODO = ('#5a6338', '#141a10'); RR = '#e8b25c'
    for r_, c, a in ((.345, '#ecdc88', .80), (.300, '#fbf1bc', .85)): T.mancha(bola(.41, .56, r_, n=80), c, a)
    for i, (x, h, c) in enumerate(((.05, .60, .03), (.10, .46, -.03), (.745, .62, -.02), (.70, .48, .04), (.775, .44, -.05), (.025, .40, .03))): junco(T, x, .10, h, c, '#5d6a2c' if i % 2 else '#46521f', i)
    k = dict(tom=LODO, ventre='#efd9a0', pinta='#a33a30', risco=RR, crista=('#c8472f', '#7c2018'))
    suave(T, bola(.415, .62, .17, .15), '#f08a3a', .80, .045)
    # the necks behind
    cobra(N, [(.37, .16), (.33, .34), (.355, .50), (.345, .60), (.285, .640)], [.085, .078, .062, .046], .150, None, .55, z=.008, lado=1, **k)
    cobra(N, [(.45, .16), (.50, .34), (.470, .48), (.490, .575), (.550, .600)], [.085, .078, .062, .046], .150, None, .70, z=.008, lado=-1, **k)
    # the neck that was cut: its end glows, and two new ones, bright as wet clay, push out of it
    novo = dict(tom=('#e08a45', '#8d3a1a'), ventre='#fbe7ba', pinta=None, risco='#4a1a0c', crista=('#f0c060', '#c8472f'))
    suave(T, bola(.415, .60, .06, .06), '#fff0a0', .8, .025)
    cobra(N, [(.41, .565), (.385, .635), (.400, .710), (.375, .765), (.325, .775)], [.050, .046, .038, .030], .105, None, .60, z=.012, lado=1, **novo)
    cobra(N, [(.425, .565), (.455, .635), (.440, .705), (.470, .755), (.520, .762)], [.050, .046, .038, .030], .105, None, .45, z=.014, lado=-1, **novo)
    cobra(N, [(.41, .16), (.44, .34), (.405, .46), (.415, .565)], [.090, .086, .078, .072], z=.016, lado=1, cabeca_=False, **{q: k[q] for q in ('tom', 'ventre', 'pinta', 'risco')})
    T.forma(cv([(.374, .560), (.388, .590), (.402, .575), (.416, .600), (.430, .576), (.446, .592), (.456, .560), (.415, .545)], 4), ('#fff0a8', '#ec6a24', (.415, .575), .045), .024, .006, .012, linha=(.0024, '#5a1a0a'))
    r = np.random.default_rng(4)
    for i in range(34):
        a = r.uniform(.05, pi - .05); d = .05 + .17 * r.random() ** 1.3; p = V(.415 + cos(a) * d, .585 + sin(a) * d * .9); q = V(cos(a), sin(a))
        h = r.uniform(.010, .026)
        T.forma(mo.fita([p - q * h, p, p + q * h], [.002, .0115, .002]), '#fff6c0' if i % 3 else '#ffb03c', .021, .003, .005, linha=(.0016, '#b8481c'))
    # the coils, the necks at the sides, the great head in front
    kk = {q: k[q] for q in ('tom', 'ventre', 'pinta', 'risco')}
    cobra(N, [(.02, .05), (.17, .175), (.42, .225), (.62, .17), (.74, .04)], [.090, .118, .125, .110, .080], z=.012, lado=-1, cabeca_=False, **kk)
    cobra(N, [(.33, .18), (.225, .235), (.175, .335), (.235, .415), (.215, .490), (.155, .495)], [.082, .076, .066, .056, .044], .148, None, .65, z=.018, lado=1, **k)
    cobra(N, [(.50, .18), (.610, .235), (.655, .325), (.595, .395), (.610, .465), (.650, .470)], [.082, .076, .066, .056, .044], .138, None, .55, z=.018, lado=-1, **k)
    cobra(N, [(.29, .14), (.18, .15), (.105, .215), (.135, .285), (.120, .315)], [.076, .070, .060, .050, .042], .115, True, .50, z=.022, lado=1, **k)
    cobra(N, [(.54, .13), (.66, .145), (.715, .205), (.665, .255), (.675, .290)], [.074, .068, .058, .048, .040], .108, False, .50, z=.022, lado=-1, **k)
    cobra(N, [(.76, .235), (.715, .165), (.74, .09), (.62, .075), (.40, .125), (.18, .095), (.04, .02)], [.012, .035, .070, .115, .135, .125, .110], z=.022, lado=1, cabeca_=False, **kk)
    cobra(N, [(.60, .020), (.50, .120), (.365, .215), (.330, .305), (.400, .375), (.445, .365)], [.118, .112, .098, .080, .060], .225, None, .75, z=.028, lado=-1, **k)
    # the water of the marsh
    for y0, c, z in ((.075, '#5d6a34', .034), (.045, '#2f3a1c', .038)):
        x = np.linspace(-.02, .82, 90); T.forma(np.vstack([np.stack([x, y0 + .007 * np.sin(x * 38 + y0 * 90)], 1), [(.82, -.05), (-.02, -.05)]]), (c, '#141a0c', (.4, y0), .5), z, .006, .012)
        for j in range(2): xx = np.linspace(.03 + .1 * j, .77 - .13 * j, 80); T.linha(np.stack([xx, y0 - .014 - .013 * j + .006 * np.sin(xx * 38 + y0 * 90)], 1), [.0005, .0034, .0034, .0005], '#dccb74', .5, alfa=.75)
    for x in (.16, .64): T.forma(cv([(x - .055, .040), (x, .052), (x + .055, .040), (x + .02, .028), (x, .038), (x - .02, .028)], 5), '#7d8a3c', .042, .004, .01, linha=(.002, RR))
    return pronto(T)


# ------------------------------ horse and lion ------------------------------
CAVALO = [
    (.585, .775), (.606, .770), (.632, .748), (.668, .704), (.697, .664), (.714, .634), (.708, .608), (.690, .598), (.676, .604), (.660, .600),
    (.648, .614), (.628, .640), (.606, .650), (.584, .644), (.574, .618), (.578, .570), (.588, .520), (.586, .465), (.568, .415), (.538, .378),
    (.490, .348), (.430, .312), (.370, .272), (.335, .235), (.318, .190), (.270, .130), (.205, .130), (.165, .180), (.150, .240), (.160, .290),
    (.195, .332), (.255, .362), (.320, .395), (.375, .445), (.412, .505), (.440, .585), (.476, .668), (.525, .738), (.562, .772),
]


def pata(L, pts, k=1., z=.010, tom=(BRANCO, BRANCO2), w=.0024, risco='#5a2a1c', casco=NEGRO2, larg=(.062, .046, .034, .036, .027, .024, .030, .027), corpo_=None):
    """A horse's leg through its joints: the forearm, the knee, the cannon, the fetlock, the hoof."""
    P = [V(*p) for p in pts]; a, b, c, d = P
    f = une(mo.fita([a, a + (b - a) * .5, b], [larg[0] * k, larg[1] * k, larg[2] * k]), bola(*b, larg[3] * .52 * k),
        mo.fita([b, b + (c - b) * .5, c], [larg[4] * k * 1.1, larg[5] * k, larg[5] * 1.05 * k]), bola(*c, larg[6] * .52 * k), mo.fita([c, d], [larg[7] * .85 * k, larg[7] * k]))
    e = (d - c) / np.hypot(*(d - c)); g = atan2(e[1], e[0])
    verniz(L, mo.poe(cv([(-.004, -.015), (-.004, .015), (.030, .024), (.034, -.022)], 4), d[0], d[1], g, k), z + .001, .006, .012, (casco, casco) if isinstance(casco, str) else casco, w, risco)
    if corpo_ is None: verniz(L, limpa(f), z, .010, .016 * k + .004, tom, w, risco)
    u = (b - a) / np.hypot(*(b - a)); v = V(-u[1], u[0]); inc(L, [a + u * .02 + v * .012 * k, a + (b - a) * .5 + v * .008 * k, b - u * .012 + v * .004 * k], .0022, risco)
    inc(L, [b + v * .010 * k, b + u * .010, b - v * .010 * k], .0020, risco); return f


def crina(L, raiz, comp, ang, n, tom, z, w=.0022, risco=RISCO, larg=.022, volta=.8, seed=1):
    """A mane, a tail's end, a lion's ruff: locks from a root line, each a flame with its own turn."""
    R = ab(raiz, 12); r = np.random.default_rng(seed); at = lambda l, u: np.interp(u, np.linspace(0, 1, len(l)), l) if np.ndim(l) else l
    for i in range(n):
        u = i / max(1, n - 1); p = R[int(u * (len(R) - 1))]; c = at(comp, u) * r.uniform(.88, 1.10); a = at(ang, u) + r.uniform(-.10, .10); t = np.linspace(0, 1, 10)
        an = a + volta * np.sin(t * 2.6 + i * .3) * .8 * t
        P = p + np.stack([np.concatenate([[0], np.cumsum(np.cos(an[1:]))]), np.concatenate([[0], np.cumsum(np.sin(an[1:]))])], 1) * c / 9
        c_ = tom[i % len(tom)] if isinstance(tom[0], tuple) else tom; verniz(L, mo.fita(P, [larg * .8, larg, larg * .8, larg * .12]), z + .0003 * (i % 3), .007, larg * .5, c_, w, risco); L.linha(P[1:-2], [w * .3, w, w * .3], risco, .6)


def pluma(L, b, a, comp, larg, cor, ponta, z, w, risco, volta=0., farpas=True):
    """One quill, round at its end: the shaft, the barbs, the tip of another colour."""
    t = np.linspace(0, 1, 26); an = a + volta * t; P = V(*b) + np.stack([np.concatenate([[0], np.cumsum(np.cos(an[1:]))]), np.concatenate([[0], np.cumsum(np.sin(an[1:]))])], 1) * comp / 25
    lg = [larg * (.62 + .38 * min(1, u * 2.4)) * (max(1 - (max(0, u - .80) / .20) ** 2.2, 0) ** .5) + larg * .03 for u in t]; f = mo.fita(P, lg, (0, 0)); x0, y0, x1, y1 = limites(f)
    L.forma(f, (cor, mix(cor, '#7a4a2c', .38), tuple(P[13]), comp * .75), z, .006, larg * .5)
    if ponta: L.mancha(mo.fita(P[17:], lg[17:], (0, 0)), ponta)
    L.risco(f, w, risco); L.linha(P[:23], [w * .9, w * .8, w * .3], risco, .7)
    if farpas:
        N_ = normais_(P)
        for i in range(4, 23, 3):
            d = P[i + 1] - P[i - 1]; d /= np.hypot(*d)
            for s_ in (1, -1): L.linha([P[i], P[i] + N_[i] * s_ * larg * .36 + d * larg * .42], [w * .5, w * .25], risco, .5)


def asa_b(L, S, W, T_, a, comp, n, cores, z, w=.0020, risco='#3a2430', larg=1., braco=.050):
    """A wing as a painter of vases ranks it: the long quills, the band, two rows of coverts, and the shoulder in small scales that melts into the body."""
    S, W, T_ = V(*S), V(*W), V(*T_); A_ = ab([S, S * .5 + W * .5 + V(-(W - S)[1], (W - S)[0]) * .06, W, W * .45 + T_ * .55, T_], 10); m = len(A_)
    at = lambda f: A_[min(m - 1, int(f * (m - 1)))]; an = lambda f: a[0] + (a[1] - a[0]) * f ** 1.1
    cp = lambda f: np.interp(f, [0, .5, .85, 1], [comp[0], comp[1], comp[2], comp[2] * .88]); esp = np.hypot(*np.diff(A_, axis=0).T).sum() / n
    for i in range(n - 1, -1, -1): f = i / (n - 1); pluma(L, at(f), an(f), cp(f), esp * larg * (1.25 + .35 * f), cores['rem'][i % len(cores['rem'])], cores['ponta'], z + (n - i) * .0003, w, risco, -.10 * f)
    for j, (nome, e, k) in enumerate((('cob', .56, 1.10), ('cob2', .34, 1.35))):
        q = int(n * k)
        for i in range(q - 1, -1, -1): f = (i + .3) / q; pluma(L, at(f), an(f), cp(f) * e, esp * larg * 1.30 / k, cores[nome][i % len(cores[nome])], cores.get(nome + 'p'), z + .006 + .005 * j + (q - i) * .0002, w * .9, risco, 0., False)
    f = mo.fita(A_, [braco, braco * .95, braco * .80, braco * .62, braco * .42], (1, 1)); L.forma(f, (cores['braco'], mix(cores['braco'], '#7a4a2c', .35), tuple(W), .25), z + .017, .010, braco * .45, linha=(w, risco))
    with L.dentro(f): escama_linha(L, A_[::3], braco * 1.1, braco * .30, risco, w * .8)


def ondao(T, x, y, r, tom, z, espuma=BRANCO, vira=False, w=.003):
    """A great curling wave, its lip of foam: the crest a true spiral thrown forward."""
    M = T.em(x, y, r, 0, vira); s = mo.espiral(0, 0, 1., .16, 2.5, -1.35, 60)
    corpo_ = np.vstack([ab([(-2.6, -1.9), (-1.75, -1.2), (-1.15, .0), tuple(s[0])], 10), s[1:28], ab([tuple(s[28]), (.55, -.62), (.0, -.50), (-.32, -.95), (.4, -1.5), (1.6, -1.9)], 10)])
    f = limpa(corpo_)
    verniz(M, f, z, .012 / r * r, .30 * r, tom, None)
    for j, (o, l) in enumerate(((-.07, .10), (-.24, .050), (-.40, .035))): P = np.vstack([ab([(-2.3, -1.75), (-1.62, -1.1), (-1.08, .05), tuple(s[0])], 10), s[1:46 - 8 * j]]); M.linha(ao_lado(P, o * .9), [.01, l, l, .01], espuma, .5)
    for i in range(11): p = s[2 + i * 4]; q = p / max(np.hypot(*p), .1); T_ = p + q * .13; M.forma(bola(T_[0], T_[1], .105 - .004 * i, n=14), espuma, z + .008, .04 * r, .06, linha=(w / r * .6, '#3a4a66'))


def pegaso():
    """The winged horse out of the wave, its wings beating against the moon."""
    T = nova('#1c1c2b', 31); chao(T, '#4a5482', '#10101e', (.42, .55), .62, .5); S = '#3a2430'; N = T.em(0, 0)
    r = np.random.default_rng(9)
    for i in range(46):
        x, y, q = r.uniform(.03, .77), r.uniform(.30, .88), r.uniform(.0018, .0042)
        T.mancha(mo.poe([(q * 2.6, 0), (q * .5, q * .5), (0, q * 2.6), (-q * .5, q * .5), (-q * 2.6, 0), (-q * .5, -q * .5), (0, -q * 2.6), (q * .5, -q * .5)], x, y), '#f3dba0', .85)
    suave(T, bola(.40, .52, .36), '#f0a050', .45, .05); T.forma(bola(.40, .52, .325, n=110), ('#ffcf86', '#d97a36', (.34, .62), .46), .003, .010, .05, linha=(.004, '#5a2412'))
    for x, y, q in ((.23, .60, .040), (.30, .41, .026), (.56, .37, .034), (.62, .50, .020), (.20, .47, .018), (.30, .75, .030), (.49, .80, .018)):
        T.forma(bola(x, y, q, n=30), ('#e8954a', '#d0702f', (x - q * .3, y + q * .3), q * 1.4), .0035, .002, q * .5)
    T.risco(bola(.40, .52, .300, n=100), .0028, '#a34e20', .6)
    ASA = dict(rem=['#fff6e0', '#f4e2ba'], ponta='#7c2420', cob=['#c8503a'], cobp='#e8b25c', cob2=['#fff1d2', '#efd6a4'], braco='#fff6e2')
    ASA2 = dict(rem=['#cdb184', '#bb9c6c'], ponta='#4e1818', cob=['#8a3026'], cobp='#a87e40', cob2=['#cdb184'], braco='#d4b888')
    asa_b(N, (.430, .500), (.250, .610), (.150, .720), (3.75, 2.55), (.14, .22, .20), 12, ASA2, .006)
    # the tail, the far legs
    crina(N, [(.165, .285), (.155, .262), (.158, .236)], [.20, .23, .19], [2.75, 3.1, 3.5], 9, [(BRANCO, '#c8a878'), ('#f0d6a2', '#b98a54')], .008, .0022, S, .026, 1.0, 3)
    pata(N, [(.545, .440), (.680, .505), (.735, .420), (.722, .385)], 1.05, .008, ('#dcc394', '#a98a5e'), .0022, S); PN = [(.505, .395), (.655, .410), (.672, .305), (.655, .272)]
    C = limpa(une(cv(CAVALO, 7), pata(N, PN, 1.25, .010, (BRANCO, BRANCO2), .0024, S, corpo_=1))); verniz(N, C, .012, .020, .085, (('#fffaea'), '#c9a878'), .0028, S, (.62, .60))
    with N.dentro(C):
        suave(N, cv([(.33, .24), (.44, .30), (.54, .36), (.60, .44), (.62, .36), (.42, .20)], 6), '#8a5a48', .55, .022)
        suave(N, cv([(.585, .64), (.560, .58), (.545, .50), (.60, .50), (.60, .62)], 6), '#8a5a48', .40, .012)
        suave(N, cv([(.15, .13), (.17, .24), (.23, .26), (.30, .20), (.30, .12)], 6), '#8a5a48', .35, .018)
    incs(N, [[(.490, .350), (.520, .395), (.522, .450), (.500, .490)], [(.540, .378), (.560, .420), (.556, .462)], [(.420, .505), (.448, .478), (.490, .478)],
        [(.330, .238), (.300, .285), (.250, .312), (.215, .300)], [(.372, .275), (.395, .312), (.385, .345)], [(.408, .298), (.430, .332)], [(.440, .318), (.460, .350)],
             [(.200, .330), (.230, .290), (.215, .240), (.235, .195)], [(.560, .598), (.545, .560), (.548, .520)], [(.524, .640), (.520, .600), (.530, .560)]], .0026, S)
    # the head: cheek, eye, nostril, lips
    incs(N, [[(.606, .650), (.592, .676), (.600, .706), (.622, .708), (.634, .684), (.628, .656)], [(.690, .612), (.676, .620), (.668, .616)], [(.640, .712), (.662, .682), (.684, .652)],
        [(.614, .742), (.630, .738), (.642, .724)]], .0026, S)
    N.forma(cv([(.613, .727), (.624, .737), (.637, .730), (.626, .720)], 5), '#fffbea', .030, .004, .006, linha=(.0024, NEGRO2))
    N.mancha(bola(.626, .7285, .0052, n=12), NEGRO2); N.mancha(cv([(.694, .636), (.702, .642), (.706, .630), (.697, .626)], 4), '#7a2a22')
    verniz(N, cv([(.566, .764), (.563, .800), (.577, .826), (.592, .800), (.594, .770)], 5), .028, .006, .012, ('#fff6de', '#d0b080'), .0024, S); inc(N, [(.577, .776), (.578, .806)], .003, S)
    crina(N, [(.578, .780), (.530, .742), (.480, .672), (.444, .590), (.415, .512)], [.075, .100, .115, .110, .085], [2.6, 2.7, 2.75, 2.85, 3.05], 15, [('#c8503a', '#6a1c1a'), ('#e8b25c', '#9a5a26')], .022, .0020, S, .024, 1.1, 5)
    asa_b(N, (.462, .418), (.385, .640), (.372, .770), (3.35, 1.95), (.20, .33, .30), 15, ASA, .026, larg=1.0, braco=.060)
    for i, (x, y, a) in enumerate(((.482, .400, 4.1), (.448, .398, 3.75), (.470, .432, 3.9), (.436, .436, 3.6), (.460, .462, 3.7))): pluma(N, (x, y), a, .062, .036, '#fff1d2', '#c8503a', .046 + .0004 * i, .0018, S, 0, False)
    # the sea: great curls of glaze, and the foam it was born from
    MAR = ('#4a6086', '#0f1526'); ondao(T, .135, .205, .105, MAR, .030); ondao(T, .655, .175, .098, MAR, .030, vira=True); x = np.linspace(-.02, .82, 160)
    esp = lambda x0, y0, lx, ly, n, z, r0, r1: [T.forma(bola(x0 + lx * cos(t) * v, y0 + ly * sin(t) * v, q, n=18),
        (BRANCO, '#b9c3d0', (x0 + lx * cos(t) * v - q * .3, y0 + ly * sin(t) * v + q * .4), q * 1.7), z, q * .5, q * .9, linha=(.0014, '#5d6f8d')) for t, v,
        q in [(r.uniform(0, 2 * pi), r.uniform(.2, 1) ** .6, r.uniform(r0, r1)) for _ in range(n)]]
    esp(.265, .150, .120, .045, 46, .032, .008, .022); esp(.42, .125, .12, .022, 26, .032, .006, .014)
    for y0, z, a in ((.118, .036, .013), (.072, .040, .011), (.034, .044, .009)):
        y = y0 + a * np.abs(np.sin(x * 19 + y0 * 60)) ** .75 * 1.6
        T.forma(np.vstack([np.stack([x, y], 1), [(.82, -.05), (-.02, -.05)]]), ('#3f547a', '#0c1120', (.4, y0), .55), z, .006, .012)
        T.linha(np.stack([x, y - .003], 1), .0062, BRANCO, .5); T.linha(np.stack([x, y - .016], 1), .0024, '#a9bbd6', .5)
        T.linha(np.stack([x, y - .025], 1), .0014, '#6f86ab', .5)
    esp(.27, .128, .10, .018, 16, .041, .005, .011)
    for i in range(22): t = r.uniform(.3, 2.8); d = r.uniform(.06, .16); q = r.uniform(.0025, .006); T.forma(bola(.27 + cos(t) * d * 1.2, .165 + sin(t) * d, q, n=12), BRANCO, .040, .002, q)
    return pronto(T, sujo=.012, anos=.55)


def garras(L, x, y, g, k, z, tom, risco, w=.0022, unha=BRANCO, s=1):
    """A beast's paw: the pad, four toes, the claws out. s: the side the claws bend to."""
    M = L.em(x, y, k, g)
    for i, (o, c) in enumerate(((-.030, .040), (-.010, .052), (.012, .052), (.032, .042))):
        u = V(.030 + c * .8, o * 1.25)
        M.forma(cv([(u[0] + .004, u[1] - .008), (u[0] + .026, u[1] - .004 - .006 * s), (u[0] + .040, u[1] - .020 * s), (u[0] + .018, u[1] + .006), (u[0] + .002, u[1] + .008)], 4), unha, z + .004, .004, .006, linha=(w * .7 / k, NEGRO2))
        verniz(M, mo.fita([(.010, o * .8), (.030 + c * .5, o * 1.15), tuple(u)], [.022, .024, .020]), z + .003 + .001 * (i % 2), .007, .010, tom, w / k, risco)
    verniz(M, cv([(-.022, -.028), (-.022, .028), (.016, .038), (.036, .022), (.036, -.022), (.016, -.038)], 5), z + .005, .008, .018, tom, 0)


def cabeca_leao_(L, x, y, k, g, z, tom, abre=.6, w=.0024, risco='#4a1c0e'):
    """The lion's head in profile, near a unit long from the nape to the blunt muzzle, roaring."""
    M = L.em(x, y, k, g); W = w / k; H = (.24, -.12); jaw = lambda pts: [tuple(q) for q in mo.poe(pts, H[0], H[1], -abre)]
    M.forma(cv([(.24, .02), (.50, .02), (.80, -.02), *jaw([(.52, .02), (.25, .0), (.02, .0)])], 6), ('#a3231c', '#2c0808', (.55, -.10), .32), z - .002, .002, .02)
    M.forma(cv(jaw([(.10, .02), (.26, .085), (.42, .095), (.52, .06), (.42, .015), (.20, -.01)]), 6), '#d9583f', z + .002, .012, .03, linha=(W, '#5a1010'))
    verniz(M, cv(jaw([(-.10, .06), (.10, .01), (.30, .02), (.47, .055), (.56, .035), (.585, -.06), (.54, -.15), (.44, -.19), (.24, -.17), (-.06, -.22)]), 6), z + .003, .040, .08, tom, W, risco)
    for i in range(4): p = jaw([(.36 + .055 * i, -.155)])[0]; verniz(M, mo.fita(ab([p, tuple(V(*p) + V(.01, -.09)), tuple(V(*p) + V(-.05, -.17))], 6), [.05, .045, .006]), z + .004, .012, .02, ('#8a3a1c', '#3c140c'), W * .8, '#f0a050')
    for u, h in ((.48, .17), (.38, .06), (.31, .05), (.24, .05)): M.forma(jaw([(u - .030, .03), (u - .005, .03 + h), (u + .030, .035)]), BRANCO, z + .005, .006, .01, linha=(W * .6, risco))
    S = cv([(-.14, -.28), (-.18, .20), (.02, .37), (.22, .405), (.38, .365), (.47, .285), (.60, .275), (.75, .285), (.865, .245), (.900, .150), (.875, .040), (.845, -.060), (.770, -.125),
        (.660, -.115), (.555, -.045), (.44, -.030), (.36, -.08), (.27, -.17), (.10, -.29)], 7)
    verniz(M, S, z + .006, .055, .12, tom, W, risco)
    suave(M, cv([(.60, .02), (.74, .06), (.85, .02), (.82, -.08), (.70, -.10), (.60, -.05)], 6), '#fff2d0', .75, .03)
    for u, h, b_ in ((.755, .21, -.09), (.655, .06, -.09), (.58, .06, -.04), (.51, .06, -.02), (.44, .05, -.02)): M.forma([(u - .034, b_), (u + .002, b_ - h), (u + .034, b_)], BRANCO, z + .009, .006, .01, linha=(W * .6, risco))
    M.forma(cv([(.78, .285), (.87, .255), (.905, .19), (.875, .135), (.815, .17), (.775, .23)], 5), ('#7c2a22', NEGRO2, (.82, .24), .12), z + .012, .02, .03, linha=(W, risco))
    incs(M, [[(.870, .13), (.845, .06), (.78, .01), (.70, .0), (.62, .02)], [(.74, .27), (.67, .20), (.655, .12), (.60, .06)], [(.58, .275), (.57, .20), (.50, .14)], [(.60, .235), (.68, .235)],
        [(.40, .06), (.32, -.02), (.29, -.13)], [(.20, .02), (.17, -.10), (.08, -.20)]], W * 1.2, risco)
    for i in range(6): M.mancha(bola(.665 + .05 * (i % 3), .045 - .042 * (i // 3) + .012 * (i % 3), .010, n=8), risco)
    M.forma(cv([(.335, .185), (.410, .250), (.505, .225), (.45, .165)], 5), '#fff0b0', z + .014, .010, .02, linha=(W * 1.6, NEGRO2))
    M.mancha(bola(.445, .208, .028, n=14), '#a8541c'); M.mancha(bola(.450, .208, .014, n=10), NEGRO2)
    M.linha(ab([(.24, .245), (.36, .320), (.48, .290), (.545, .225)], 6), [.02, .060, .055, .015], NEGRO2, .5)
    verniz(M, cv([(-.02, .32), (-.10, .46), (.0, .55), (.12, .46), (.12, .34)], 6), z + .010, .03, .05, tom, W, risco); M.forma(cv([(.01, .36), (-.03, .45), (.01, .49), (.07, .42)], 5), '#7c3418', z + .014, .002, .02); return M


def heracles():
    """The hero on one knee behind the lion, his arms locked about its neck; it roars and claws at the air."""
    T = nova('#b4472a', 41); chao(T, '#d9683a', '#5c1c12', (.46, .55), .60); N = T.em(0, 0); GAL = ('#f3bd5e', '#a8621f'); JU = [('#8a3a1c', '#3c140c'), ('#b8562a', '#5a2010')]; S = '#4a1c0e'
    # the olive behind, the bow and the quiver hung in it
    T.forma(mo.fita(ab([(.70, .02), (.735, .22), (.700, .42), (.735, .60), (.690, .92)], 10), [.070, .050, .044, .040, .030]), ('#6a2816', '#3a120b', (.68, .5), .4), .002, .008, .03)
    T.forma(mo.fita(ab([(.715, .58), (.62, .72), (.50, .80), (.40, .87)], 10), [.026, .020, .014, .006]), '#5a2012', .002, .005, .012)
    T.forma(mo.fita(ab([(.722, .50), (.79, .62), (.81, .70)], 8), [.024, .018, .010]), '#5a2012', .002, .005, .012)
    r = np.random.default_rng(2); R = np.vstack([ab([(.70, .60), (.62, .72), (.50, .80), (.40, .87)], 10), ab([(.735, .60), (.70, .80), (.69, .90)], 10)])
    for i in range(46):
        p = R[r.integers(4, len(R))] + r.normal(0, .012, 2); a = r.uniform(0, 2 * pi); c = r.uniform(.038, .060)
        T.forma(mo.poe(cv([(0, 0), (.35, .13), (1, 0), (.35, -.13)], 5), p[0], p[1], a, c), ('#5d6a34', '#39431f')[i % 2] if i % 5 else '#8d9a55', .004 + .0004 * (i % 4), .004, .008, linha=(.0014, '#2a1208'))
    for p in ((.60, .70), (.52, .765), (.70, .72), (.66, .82)): T.forma(bola(*p, .009, .012), NEGRO2, .008, .006, .009)
    # the far leg, planted; the hero's body in his patterned tunic
    perna(N, (.33, .30), (.50, .32), (.505, .085), 0, 1.05, -1, .006); perna(N, (.25, .30), (.215, .100), (.055, .085), pi / 2 + 1.0, 1.15, 1, .012)
    TU = cv([(.36, .655), (.285, .665), (.215, .620), (.165, .520), (.158, .410), (.170, .320), (.135, .215), (.215, .185), (.330, .190), (.400, .250), (.440, .400), (.450, .560), (.420, .630)], 8)
    pano(N, TU, (VINHO, VINHO2), [[(.185 + .042 * i, .335), (.170 + .050 * i, .260), (.150 + .052 * i, .185)] for i in range(5)], .016, .022, red=.018, omb=.07)
    semeia(N, cv([(.36, .655), (.285, .665), (.215, .620), (.170, .520), (.165, .410), (.172, .350), (.40, .350), (.45, .56)], 8), .036, '#f0c080', .0065, 'estrela', w=.0022)
    barra(N, ab([(.166, .352), (.26, .325), (.36, .335), (.43, .36)], 8), .024, NEGRO2, jeito='conta', passo=.020, z=.024)
    barra(N, ab([(.138, .222), (.22, .200), (.32, .203), (.405, .265)], 8), .020, NEGRO2, passo=.016, z=.024)
    incs(N, [[(.215, .600), (.250, .560), (.262, .500)], [(.300, .640), (.34, .60), (.40, .59)]], .003)
    rosto(N, .352, .762, .80, -.12, z=.050, cabelo='crespo', barba=.9, cor_barba=(VINHO, VINHO2), fita=True, cor_fita=BRANCO, nariz=.4, queixo=.6, testa=.5)
    # the lion: tail, far paws, trunk, haunch
    cauda = ab([(.34, .10), (.26, .045), (.13, .045), (.065, .13), (.095, .225), (.060, .275)], 10)
    verniz(N, mo.fita(cauda, [.036, .030, .026, .022, .020, .020]), .018, .008, .014, GAL, risco=S)
    crina(N, [(.075, .255), (.062, .275), (.052, .262)], .075, [1.2, 1.9, 2.6], 6, JU, .020, risco='#f0b060', larg=.022, seed=3)
    braco(N, (.59, .40), (.665, .400), (.715, .455), 1.0, 1, .018, GAL, risco=S, musculo=False); garras(N, .712, .450, .95, 1.05, .020, GAL, S, s=-1)
    TR = cv([(.40, .53), (.335, .42), (.300, .28), (.300, .14), (.350, .065), (.46, .070), (.535, .150), (.560, .240), (.605, .310), (.640, .400), (.620, .50), (.52, .57)], 8); verniz(N, TR, .022, .022, .09, GAL, .0028, S, (.7, .6))
    with N.dentro(TR): suave(N, cv([(.52, .10), (.555, .22), (.62, .32), (.66, .45), (.72, .3), (.60, .1)], 6), '#fff0c0', .55, .018); suave(N, cv([(.28, .1), (.29, .3), (.36, .50), (.30, .52), (.2, .3)], 6), '#6a2c10', .5, .025)
    incs(N, [[(.545, .250), (.500, .235), (.470, .200)], [(.575, .300), (.530, .295), (.495, .270)], [(.600, .340), (.560, .345), (.525, .330)], [(.360, .440), (.345, .360), (.350, .300)]], .0026, S)
    Q = cv([(.305, .140), (.325, .245), (.410, .290), (.500, .245), (.520, .155), (.500, .095), (.520, .062), (.600, .060), (.612, .030), (.480, .022), (.380, .030), (.320, .065)], 8)
    verniz(N, Q, .030, .018, .07, GAL, .0026, S, (.35, .75))
    incs(N, [[(.340, .200), (.400, .245), (.460, .225), (.485, .165)], [(.420, .085), (.460, .100), (.500, .092)], [(.365, .150), (.40, .115), (.45, .105)]], .0026, S)
    garras(N, .600, .045, -.05, .95, .032, GAL, S)
    # the mane, the head, the near paw
    crina(N, [(.480, .630), (.415, .590), (.375, .530), (.375, .440), (.430, .360), (.520, .320)], [.085, .100, .105, .110, .115, .105], [2.7, 3.0, 3.35, 3.8, 4.35, 4.9], 24, JU, .034, .0022, '#f0a050', .034, .7, 7)
    crina(N, [(.540, .640), (.475, .600), (.440, .530), (.445, .460), (.490, .400), (.560, .380)], [.07, .085, .095, .10, .10, .09], [2.4, 2.9, 3.35, 3.8, 4.4, 4.9], 20, JU[::-1], .038, .0022, '#f0a050', .032, .7, 8)
    braco(N, (.565, .345), (.640, .240), (.705, .300), 1.15, -1, .036, GAL, risco=S, musculo=False); garras(N, .703, .296, .70, 1.15, .038, GAL, S, s=-1)
    # his arms close: the near one across the neck, the hands locked under the jaw
    cabeca_leao_(N, .490, .535, .285, .20, .046, GAL, .62); crina(N, [(.500, .640), (.478, .590), (.480, .520), (.505, .470)], [.055, .060, .065, .06], [2.5, 3.0, 3.5, 4.1], 11, JU, .056, .0020, '#f0a050', .024, .7, 11)
    verniz(N, cv([(.270, .660), (.330, .690), (.400, .665), (.400, .600), (.330, .560), (.250, .580)], 6), .044, .012, .04, w=0)
    incs(N, [[(.300, .640), (.345, .600), (.395, .598)]], .003); braco(N, (.270, .590), (.420, .395), (.575, .425), 1.45, -1, .058)
    mao(N, .572, .425, .10, 1.25, 'punho', 1, .064)
    MG = cv([(.200, .640), (.270, .690), (.325, .660), (.345, .590), (.330, .515), (.262, .490), (.190, .520), (.170, .580)], 7)
    pano(N, MG, (VINHO, VINHO2), [[(.262, .665), (.258, .600), (.235, .505)], [(.292, .655), (.300, .590), (.290, .505)], [(.232, .650), (.216, .590), (.200, .525)]], .074, .020, red=.012, omb=.04)
    barra(N, ab([(.176, .545), (.215, .505), (.265, .492), (.336, .528)], 8), .020, NEGRO2, passo=.015, z=.086)
    N.ouro(mo.fita([(.527, .388), (.518, .452)], .016), .072, .003, .006, (.0018, NEGRO2))
    # the ground, the club let fall
    T.forma(caixa(-.02, -.05, .82, .024), (NEGRO, NEGRO2, (.3, .02), .6), .034, .004, .01); ornato(T, lambda c, p: mo.onda(c, p, .80, .002, .020, 26), RISCO)
    C = T.em(.630, .062, 1, .05)
    verniz(C, cv([(-.06, -.010), (.02, -.014), (.10, -.026), (.150, -.020), (.160, .008), (.140, .026), (.08, .024), (.0, .012), (-.06, .008)], 6), .036, .012, .02, ('#7c4422', '#34150b'))
    [verniz(C, bola(x, y, .008, n=12), .044, .005, .008, ('#7c4422', '#34150b'), .0016) for x, y in ((.05, .008), (.09, -.010), (.12, .012), (.145, -.006))]
    return pronto(T)


def cabeca_touro(L, x, y, k, g, z, tom=(NEGRO, NEGRO2), w=.0026, risco=RISCO):
    """The bull's head in profile, a unit long from the poll to the muzzle: the curls, the great horns, the breath."""
    M = L.em(x, y, k, g); W = w / k
    CH = ('#fff0d2', '#b98a52'); far = mo.fita(ab([(.10, .22), (.16, .42), (.32, .56), (.54, .60), (.74, .56)], 9), [.15, .14, .11, .07, .012]); M.forma(far, ('#d9b684', '#7c5230', (.2, .4), .5), z - .004, .03, .05, linha=(W, NEGRO2))
    verniz(M, cv([(-.04, .20), (-.20, .32), (-.40, .32), (-.46, .24), (-.30, .16), (-.12, .08)], 6), z + .004, .03, .05, tom, W, risco); inc(M, [(-.12, .20), (-.26, .26), (-.38, .26)], W, risco)
    S = cv([(-.26, -.34), (-.26, .12), (-.06, .30), (.12, .34), (.30, .30), (.50, .235), (.68, .215), (.83, .205), (.925, .120), (.945, -.02), (.915, -.150), (.82, -.225), (.68, -.225), (.56, -.200),
        (.42, -.27), (.24, -.41), (.0, -.46)], 7)
    verniz(M, S, z, .055, .12, tom, W, risco)
    incs(M, [[(.935, -.09), (.82, -.115), (.70, -.10), (.62, -.14)], [(.30, .20), (.42, .02), (.40, -.16), (.24, -.30)], [(.56, .17), (.60, .06), (.72, .0), (.80, -.02)],
        [(.80, .18), (.73, .10), (.75, .0)], [(.10, -.02), (.14, -.18), (.08, -.32)]], W * 1.15, risco)
    M.forma(cv([(.835, .095), (.895, .070), (.910, .0), (.865, -.005), (.830, .04)], 4), '#c8402e', z + .012, .002, .02, linha=(W, risco))
    M.forma(cv([(.36, .085), (.43, .150), (.52, .115), (.46, .065)], 5), '#fff3cf', z + .014, .014, .03, linha=(W * 1.2, risco))
    M.mancha(bola(.455, .105, .027, n=14), '#a3231c'); M.mancha(bola(.460, .104, .013, n=10), NEGRO2); inc(M, [(.30, .16), (.42, .205), (.56, .165)], W * 2.0, risco)
    M.ouro(bola(.905, -.150, .060, .072, n=24), z + .016, .012, .02, (W, NEGRO2)); verniz(M, bola(.903, -.128, .032, .044, n=18), z + .022, .0, .01, tom, 0)
    for i in range(9):
        c = V(.02 + .055 * (i % 5) - .03 * (i // 5), .25 - .085 * (i // 5) - .004 * (i % 5) ** 2)
        verniz(M, bola(c[0], c[1], .046, n=16), z + .014, .024, .04, tom, W * .7, risco); M.linha(mo.espiral(c[0], c[1], .034, .006, i, 1.3, 18), W * .9, risco, .6)
    near = mo.fita(ab([(.10, .27), (.05, .48), (.16, .70), (.36, .82), (.58, .84)], 9), [.18, .165, .135, .085, .012]); M.forma(near, (CH[0], CH[1], (.12, .5), .5), z + .018, .045, .07, linha=(W, NEGRO2))
    with M.dentro(near): [M.linha([(.0, .30 + .045 * i), (.10, .325 + .045 * i), (.21, .29 + .045 * i)], W * .8, '#7c5230', .7) for i in range(4)]; M.mancha(cv([(.42, .92), (.66, .94), (.66, .76), (.46, .78)], 5), NEGRO2, .80)
    return M


def minotauro():
    """In the heart of the maze, seen from above, the bull-headed man lowers his horns and comes."""
    T = nova('#d9753a', 51); chao(T, '#f29a52', '#8a3414', (.40, .48), .58, .45); N = T.em(.0, .022, .925); C = V(.40, .46)
    # the maze: seven rounds of wall with their gaps, and the thread that found the way
    MU = ('#a03c18', '#5e1e0c'); r = np.random.default_rng(12); K = 1.13
    for i in range(7):
        d = .155 + .052 * i; hx, hy = d, d * K; P = V((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy), (-hx, -hy)) + C
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); at = lambda u: V(np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1]))
        vao = [r.uniform(.05, .95) * s[-1] for _ in range(2)]; m = 260; u = np.linspace(0, s[-1], m); ok = np.all([np.abs(u - v) > .026 for v in vao], 0); ini = None
        for j in range(m + 1):
            on = j < m and ok[j]
            if on and ini is None: ini = j
            if not on and ini is not None:
                cant = [c for c in s if u[ini] < c < u[j - 1]]; T.forma(mo.fita([at(u[ini]), *[at(c) for c in cant], at(u[j - 1])], .0125, (0, 0)), (MU[0], MU[1], (.3, .6), .6), .007, .003, .004); ini = None
        for v in (vao[0], vao[1], (vao[0] + s[-1] * .47) % s[-1]):
            a = at(v + .034); n = (a - C) * V(0, 0) + (V(1, 0) * np.sign(a - C)[0] if abs(abs((a - C)[0]) - hx) < 1e-3 else V(0, 1) * np.sign(a - C)[1]); T.forma(mo.fita([a, a + n * .052], .0125, (0, 0)), MU[0], .007, .003, .004)
    fio = [(.700, .098), (.67, .070), (.60, .078), (.45, .082), (.385, .050), (.25, .055), (.115, .062), (.105, .20), (.090, .33), (.135, .36)]
    T.linha(ab(fio, 10) + V(0, -.002), .0065, '#5a1a10', .0, alfa=.6); T.linha(ab(fio, 10), .0048, '#ffe9c4', .5)
    T.forma(bola(.722, .105, .030, n=30), ('#fff0d2', '#c89a62', (.712, .118), .04), .010, .012, .022, linha=(.002, '#5a1a10'))
    [T.linha(mo.poe(ab([(-.026, .004 * i), (.0, .010 + .006 * i), (.026, .004 * i)], 6), .722, .100, .5 + .9 * (i % 2)), .0018, '#8a4a2a', .6) for i in range(-3, 4)]
    suave(T, bola(.42, .46, .20, .24), '#ffc27a', .75, .05); suave(T, bola(.36, .085, .28, .030), '#3a1208', .60, .020)
    # the far leg behind, the far arm reaching
    perna(N, (.265, .400), (.205, .225), (.075, .110), -.35, 1.28, -1, .012); braco(N, (.520, .600), (.625, .410), (.700, .290), 1.40, -1, .012); mao(N, .698, .292, -.85, 1.35, 'leque', 1, .014)
    # tail
    ca = ab([(.235, .450), (.150, .470), (.085, .400), (.110, .320), (.060, .265)], 10); verniz(N, mo.fita(ca, [.030, .022, .018, .016, .015]), .012, .007, .012)
    crina(N, [(.075, .285), (.060, .265), (.046, .275)], .085, [-1.2, -1.8, -2.5], 6, [(VINHO, VINHO2), (NEGRO, NEGRO2)], .014, larg=.022, seed=2)
    # the trunk: the hump, the back, the great ribs
    TO = cv([(.505, .765), (.420, .745), (.330, .680), (.265, .580), (.228, .480), (.225, .400), (.300, .365), (.385, .385), (.430, .440), (.500, .480), (.585, .510), (.640, .580), (.620, .690)], 8); verniz(N, TO, .020, .024, .10, w=.0028)
    incs(N, [[(.300, .600), (.350, .560), (.375, .500), (.365, .440)], [(.420, .470), (.400, .520), (.440, .575), (.520, .585)], [(.355, .455), (.395, .470), (.430, .460)],
        [(.335, .490), (.380, .505), (.420, .500)], [(.325, .530), (.365, .545), (.402, .540)], [(.375, .700), (.420, .660), (.430, .610)]], .0032)
    # the hair of the hump, curl by curl
    for i in range(30):
        u = (i % 10) / 9; f = i // 10; p = V(.375 + .215 * u, .690 + .058 * sin(pi * u * .9) - .034 * f - .02 * u)
        verniz(N, bola(p[0], p[1], .0165, n=16), .036 - .002 * f, .009, .014, w=.0018); N.linha(mo.espiral(p[0], p[1], .012, .0025, i * 1.1, 1.3, 18), .0020, RISCO, .6)
    # the near leg striding, the cloth at the loins
    perna(N, (.320, .395), (.495, .310), (.470, .110), 0, 1.38, -1, .026)
    SA = cv([(.215, .455), (.300, .440), (.395, .440), (.440, .400), (.445, .310), (.395, .250), (.330, .285), (.270, .240), (.205, .270), (.175, .340)], 8)
    pano(N, SA, (VINHO, VINHO2), [[(.250 + .040 * i, .440), (.236 + .050 * i, .350), (.225 + .055 * i, .255)] for i in range(5)], .034, .024, red=.014, omb=.05)
    semeia(N, SA, .034, '#f0c080', .0060, 'anel', w=.0020)
    barra(N, ab([(.180, .322), (.205, .272), (.270, .245), (.330, .288), (.392, .254), (.440, .312)], 8), .020, NEGRO2, passo=.015, z=.046)
    barra(N, ab([(.213, .458), (.300, .444), (.395, .442), (.436, .408)], 8), .030, '#e0a050', NEGRO2, 'chave', .024, .046)
    # the head goes down before him; the near arm drawn back, its fist shut
    cabeca_touro(N, .555, .665, .330, -.92, .040); braco(N, (.405, .645), (.225, .660), (.135, .530), 1.50, 1, .046); mao(N, .137, .533, -2.30, 1.40, 'punho', -1, .050)
    N.ouro(mo.fita([(.168, .554), (.138, .580)], .020), .060, .003, .006, (.0018, NEGRO2))
    N.ouro(mo.fita([(.332, .618), (.325, .690)], .018), .060, .003, .006, (.0018, NEGRO2))
    # (the breath)
    for x, y, k, v in ((.735, .365, .030, 1), (.752, .432, .021, 1)):
        e = mo.espiral(x, y, k, .003, 2.6, -1.35 * v, 40); T.linha(np.vstack([ab([(.700, .430), tuple((V(.700, .430) + e[0]) / 2 + V(-.004, .012)), tuple(e[0])], 6), e[1:]]), [.002, .008, .0095, .007, .002], '#fff4dc', .4, alfa=.92)
    return pronto(T)


def cabeca_cao_(L, x, y, k, g, vira, z, tom=(NEGRO, NEGRO2), abre=.5, w=.0024, risco=RISCO, olho='#ffcf4a'):
    """A great hound's head in profile, a unit long from the nape: the pricked ears, the deep muzzle, the lips drawn off the teeth."""
    M = L.em(x, y, k, g, vira); W = w / k; H = (.24, -.12); jaw = lambda pts: [tuple(q) for q in mo.poe(pts, H[0], H[1], -abre)]
    verniz(M, cv([(.13, .22), (.10, .44), (.02, .60), (-.05, .46), (-.06, .22)], 6), z - .004, .03, .05, tom, W, risco)
    M.forma(cv([(.22, .02), (.50, -.04), (.70, -.06), *jaw([(.44, .02), (.22, .0)])], 6), ('#a3231c', '#2c0808', (.50, -.10), .30), z - .002, .002, .02)
    M.forma(mo.fita(ab(jaw([(.08, .03), (.26, .085), (.42, .080), (.55, .030), (.60, -.06), (.585, -.13)]), 6), [.08, .10, .10, .085, .05]), '#d9583f', z + .012, .015, .03, linha=(W, '#5a1010'))
    verniz(M, cv(jaw([(-.12, .04), (.10, .0), (.28, .02), (.44, .045), (.515, .015), (.51, -.06), (.40, -.115), (.16, -.16), (-.08, -.22)]), 6), z + .003, .040, .08, tom, W, risco)
    for u, h in ((.44, .15), (.355, .055), (.29, .05), (.225, .045)): M.forma(jaw([(u - .028, .02), (u + .002, .02 + h), (u + .028, .025)]), BRANCO, z + .006, .006, .01, linha=(W * .6, risco))
    for u, b_, h in ((.665, -.085, .17), (.585, -.115, .055), (.515, -.115, .055), (.445, -.10, .05)): M.forma([(u - .030, b_), (u + .002, b_ - h), (u + .030, b_)], BRANCO, z + .004, .006, .01, linha=(W * .6, risco))
    S = cv([(-.26, -.32), (-.24, .10), (-.08, .28), (.12, .325), (.28, .285), (.385, .185), (.52, .155), (.66, .140), (.745, .105), (.770, .035), (.745, -.040), (.68, -.095), (.58, -.135),
        (.47, -.130), (.37, -.075), (.28, -.14), (.12, -.30)], 7)
    verniz(M, S, z + .006, .055, .11, tom, W, risco)
    M.forma(cv([(.665, .150), (.735, .140), (.785, .095), (.788, .040), (.745, .030), (.705, .075)], 5), '#3a2a28', z + .012, .02, .03, linha=(W, risco)); M.mancha(bola(.752, .062, .014, .010, n=10), '#0a0606')
    incs(M, [[(.735, .02), (.70, -.03), (.62, -.05)], [(.62, .145), (.565, .055), (.60, -.015)], [(.51, .155), (.465, .065), (.49, -.01)], [(.24, .04), (.23, -.08), (.12, -.20)],
        [(.05, .12), (.08, -.02), (.0, -.14)], [(-.10, .10), (-.05, -.04), (-.12, -.16)]], W * 1.15, risco)
    for i in range(5): M.mancha(bola(.56 + .035 * (i % 3), -.055 - .028 * (i // 3), .008, n=8), risco)
    M.forma(cv([(.245, .115), (.335, .185), (.435, .150), (.355, .095)], 5), olho, z + .014, .012, .02, linha=(W * 1.4, NEGRO2)); M.mancha(bola(.360, .138, .026, n=14), '#a3231c'); M.mancha(bola(.365, .138, .013, n=10), NEGRO2)
    M.linha(ab([(.16, .19), (.30, .245), (.45, .185)], 6), [W, W * 4, W * 2], risco, .7)
    verniz(M, cv([(.02, .26), (-.04, .50), (-.16, .66), (-.25, .48), (-.22, .16)], 6), z + .012, .03, .05, tom, W, risco)
    M.forma(cv([(-.03, .28), (-.08, .46), (-.155, .57), (-.195, .44), (-.165, .24)], 5), VINHO2, z + .016, .002, .02); return M


def pata_cao(L, x, y, k, z, tom, w=.0022, risco=RISCO):
    """A hound's foot flat on the ground, going right: one round mass, the toes parted by two lines, the short claws."""
    M = L.em(x, y, k); W = w / k
    for u, v in ((.082, .000), (.062, -.012), (.036, -.016)): M.forma(cv([(u - .010, v + .008), (u + .010, v + .006), (u + .022, v - .012), (u + .004, v - .008)], 4), BRANCO, z + .001, .003, .004, linha=(W * .7, NEGRO2))
    verniz(M, cv([(-.036, .055), (-.046, .010), (-.034, -.014), (.010, -.018), (.056, -.016), (.084, .002), (.078, .026), (.052, .042), (.030, .060)], 7), z + .003, .012, .026, tom, W, risco)
    incs(M, [[(.036, -.015), (.034, .004), (.044, .020)], [(.062, -.012), (.058, .006), (.066, .022)]], W * 1.1, risco)


def barco(T, x, y, k, z=.003, cor=NEGRO2, risco=RISCO):
    """The ferryman's boat, small and far: the hull with its high stern, the hooded man on his pole, two pale souls."""
    B = T.em(x, y, k)
    B.forma(cv([(-.50, .10), (-.42, -.02), (-.10, -.08), (.26, -.05), (.44, .06), (.54, .26), (.50, .28), (.38, .10), (.10, .035), (-.30, .04)], 6), cor, z, .004, .02)
    inc(B, [(-.42, .03), (.0, -.015), (.36, .06)], .012, risco)
    for a, h in ((-.20, .30), (-.06, .34)):
        B.forma(cv([(a - .055, .02), (a - .045, h * .72), (a, h), (a + .045, h * .72), (a + .060, .02)], 5), '#f3e6cc', z + .001, .004, .02, linha=(.010, '#8d8474')); B.mancha(bola(a + .012, h * .80, .012, n=8), '#4a4238')
    B.linha([(.10, .62), (.40, -.26)], .016, cor)
    B.forma(cv([(.12, .03), (.14, .36), (.20, .47), (.27, .50), (.31, .42), (.31, .30), (.36, .05)], 6), cor, z + .002, .004, .02, linha=(.010, risco))
    B.mancha(bola(.285, .42, .012, n=8), '#ffcf4a')


def cerbero():
    """The hound of the house of the dead before its gate, three throats open; far off, on the pale water, the ferryman comes."""
    T = nova('#b9ad9b', 61); chao(T, '#fbf3df', '#8d7a68', (.36, .54), .62, .5); N = T.em(0, 0); r = np.random.default_rng(3)
    # the mist and the water
    for i in range(16): y = .20 + .024 * i; x = np.linspace(-.02, .82, 60); T.linha(np.stack([x, y + .004 * np.sin(x * (30 - i) + i * 2)], 1), [.0004, .0026, .0026, .0004], '#8d8272' if i % 2 else '#fbf3e0', alfa=.55)
    T.mancha(caixa(-.1, .588, .9, .592), '#8d8272', .5); T.mancha(caixa(-.1, .0, .9, .588), ('#cfc4ae', '#8f8a86', (.4, .55), .5), .55); suave(T, bola(.24, .66, .22, .10), '#fff8e6', .8, .05); barco(T.em(.148, .452, 1, 0, True), 0, 0, .150)
    # the gate: two posts of dark stone, the lintel, its palmettes, the leaves of bronze thrown open
    PT = ('#6a4a44', '#2c1a1c')
    for x0, x1 in ((.005, .075), (.715, .800)):
        verniz(N, caixa(x0, .02, x1, .80), .006, .006, .012, PT, .0024, '#cdb79a')
        for i in range(3): u = x0 + (x1 - x0) * (i + 1) / 4; T.linha([(u, .06), (u, .76)], .0050, '#1c1012', .9)
    verniz(N, caixa(-.02, .800, .82, .860), .010, .006, .012, PT, .0024, '#cdb79a'); ornato(T, lambda c, p: mo.meandro(c, p, .80, .812, .846, 10), '#cdb79a')
    # the ground
    T.forma(np.vstack([ab([(-.02, .085), (.20, .10), (.45, .085), (.70, .10), (.82, .09)], 8), [(.82, -.05), (-.02, -.05)]]), ('#5a4540', '#1c1213', (.4, .10), .5), .004, .006, .02)
    for i in range(14): x, y = r.uniform(.03, .77), r.uniform(.012, .065); T.forma(bola(x, y, r.uniform(.010, .022), r.uniform(.006, .011), n=14), '#7c675c', .006, .004, .01)
    # the snake of its tail, the far legs
    CO = dict(tom=(VINHO, VINHO2), ventre='#f3dcae', pinta='#e8a24a', risco='#ffc488'); cobra(N, [(.190, .355), (.115, .375), (.095, .285), (.155, .235), (.115, .170)], [.046, .040, .034, .030, .024], .085, True, .5, z=.012, **CO)
    LO = (NEGRO, NEGRO2); far = ('#4a3a36', '#120b0b')
    verniz(N, limpa(une(cv([(.250, .330), (.330, .300), (.365, .210), (.318, .150), (.322, .085), (.278, .085), (.262, .160), (.240, .230)], 6))), .008, .010, .03, far, risco='#cd8a55')
    pata_cao(N, .305, .078, 1.25, .010, far, risco='#cd8a55')
    verniz(N, cv([(.560, .400), (.650, .330), (.665, .220), (.655, .100), (.612, .100), (.600, .220), (.550, .300)], 6), .008, .010, .03, far, risco='#cd8a55'); pata_cao(N, .640, .085, 1.30, .010, far, risco='#cd8a55')
    # the necks, the body: one hide
    pa, pb, pc = [mo.fita(ab(p, 8), l) for p, l in (([(.460, .360), (.420, .500), (.395, .600), (.370, .665)], [.20, .165, .135, .125]),
        ([(.500, .360), (.520, .500), (.530, .600), (.545, .690)], [.22, .175, .145, .130]), ([(.500, .340), (.580, .420), (.630, .470), (.655, .500)], [.21, .17, .140, .125]))]
    COR = cv([(.180, .385), (.140, .310), (.135, .230), (.185, .200), (.270, .255), (.360, .275), (.450, .215), (.540, .220), (.600, .300), (.600, .400), (.520, .480), (.400, .465), (.290, .420)], 8)
    PD = cv([(.440, .330), (.460, .220), (.462, .100), (.514, .098), (.528, .200), (.570, .310), (.52, .40)], 7)
    PT_ = cv([(.150, .330), (.128, .230), (.165, .165), (.132, .118), (.150, .075), (.196, .080), (.198, .130), (.225, .180), (.285, .230), (.280, .330), (.21, .38)], 7)
    verniz(N, pa, .014, .018, .06, LO, .0026); verniz(N, limpa(une(COR, pb)), .018, .022, .08, LO, .0026)
    verniz(N, limpa(une(COR, pc, PD, PT_)), .022, .022, .07, LO, .0026, foco=(.55, .75)); pata_cao(N, .492, .070, 1.55, .028, LO); pata_cao(N, .178, .056, 1.45, .028, LO)
    incs(N, [[(.280, .330), (.300, .260), (.270, .205), (.225, .180)], [(.175, .330), (.200, .270), (.190, .200)], [(.470, .400), (.455, .330), (.475, .260)],
        [(.545, .380), (.560, .320), (.545, .260)], [(.340, .250), (.355, .310), (.345, .370)], [(.375, .245), (.392, .300), (.384, .360)], [(.410, .235), (.425, .290), (.420, .340)],
        [(.490, .240), (.496, .170), (.490, .115)], [(.250, .400), (.330, .420), (.410, .440)]], .0032)
    # the collars of living snakes
    def coleira(a, b, n, z, seed):
        q = np.random.default_rng(seed); a, b = V(*a), V(*b); d = b - a; nn = V(-d[1], d[0]) / np.hypot(*d); f = mo.fita(ab([a, (a + b) / 2 - nn * .018, b], 8), .024)
        N.forma(f, ('#d9973c', '#7a4a16', tuple(a), .2), z, .006, .010, linha=(.0022, NEGRO2))
        barra(N, ab([a, (a + b) / 2 - nn * .018, b], 8), .020, '#d9973c', NEGRO2, 'conta', .014, z + .002)
        for i in range(n):
            p = a + d * (i + .5) / n - nn * .010; e = q.choice([-1, 1]); h = q.uniform(.052, .070)
            cobra(N, [p, p + nn * h * .45 + d * .05 * e, p + nn * h * .85 - d * .04 * e, p + nn * h * 1.15 + d * .10 * (1 if d[0] * e > 0 else -1)], [.017, .017, .015, .012], .036, None, .5,
                z=z + .006, passo=.008, **dict(CO, pinta=None, lingua=True))
    coleira((.460, .520), (.320, .560), 0, .024, 1); coleira((.605, .560), (.450, .580), 0, .026, 2); coleira((.670, .395), (.555, .535), 0, .030, 3)
    for p, k_ in (([(.440, .455), (.350, .490), (.330, .440), (.275, .478)], .060), ([(.470, .560), (.465, .640), (.440, .700), (.458, .750)], .060),
        ([(.600, .545), (.640, .590), (.610, .635), (.655, .655)], .062), ([(.560, .400), (.520, .460), (.480, .430), (.440, .400)], .062),
        ([(.620, .400), (.640, .340), (.695, .330), (.705, .285)], .062)):
        cobra(N, p, [.026, .026, .022, .018], k_, None, .5, z=.034, passo=.010, **dict(CO, pinta=None))
    # the three heads: one turned back, one lifted, one for whoever stands there
    cabeca_cao_(N, .385, .668, .285, .04, True, .030, LO, .50); cabeca_cao_(N, .530, .700, .290, .26, False, .034, LO, .54); cabeca_cao_(N, .575, .495, .300, -.16, False, .040, LO, .54)
    return pronto(T)


def carneiro(T, x, y, k, z, vira=False, seed=1, la=('#fff2d8', '#cfae7c'), homem=False):
    """A ram of the flock: the fleece curl by curl, the black face, the wound horn. homem: someone clings under it."""
    L = T.em(x, y, k, 0, vira); r = np.random.default_rng(seed); S = '#5a2a18'
    for a, b, zz in (((-.28, .30), (-.22, .02), z - .002), ((.24, .30), (.30, .02), z - .002), ((-.36, .30), (-.40, .02), z), ((.14, .30), (.12, .02), z)):
        verniz(L, mo.fita([a, ((a[0] + b[0]) / 2 + .015, (a[1] + b[1]) / 2), b], [.10, .055, .048]), zz, .010, .03, (NEGRO, NEGRO2), .010)
        verniz(L, caixa(b[0] - .03, b[1] - .02, b[0] + .055, b[1] + .03), zz + .001, .006, .02, (NEGRO, NEGRO2), .008)
    if homem:
        verniz(L, mo.fita(ab([(-.40, .22), (-.18, .165), (.06, .165), (.20, .20)], 8), [.07, .11, .12, .09]), z + .001, .010, .04, ('#a33a30', '#5a1717'), .010)
        rosto(L, .245, .205, .62, .15, False, z + .003, 'negro', 'curto', w=.0016)
        verniz(L, mo.fita(ab([(.08, .20), (.02, .32), (-.02, .44)], 6), [.05, .045, .04]), z + .022, .008, .02, (NEGRO, NEGRO2), .010)
    C = cv([(-.50, .52), (-.46, .34), (-.24, .25), (.08, .25), (.28, .32), (.36, .48), (.32, .66), (.14, .74), (-.18, .74), (-.42, .68)], 7); verniz(L, C, z + .004, .05, .16, la, .012, S)
    with L.dentro(C):
        for j in range(5):
            for i in range(10): cx, cy = -.50 + .098 * (i + .5 * (j % 2)), .295 + .098 * j; L.linha(mo.espiral(cx, cy, .046, .010, r.uniform(0, 6), 1.35 * (1 if (i + j) % 2 else -1), 20), [.010, .014, .008], S, .7)
    verniz(L, cv([(-.48, .60), (-.60, .54), (-.62, .40), (-.56, .30), (-.50, .40)], 5), z + .002, .02, .05, la, .012, S)
    verniz(L, cv([(.26, .62), (.34, .76), (.46, .78), (.56, .68), (.66, .54), (.64, .46), (.54, .46), (.42, .52), (.32, .48)], 6), z + .010, .04, .08, (NEGRO, NEGRO2), .012)
    L.mancha(bola(.485, .665, .020, n=10), '#ffcf4a'); L.mancha(bola(.490, .664, .010, n=8), NEGRO2); inc(L, [(.63, .505), (.57, .515), (.53, .53)], .010)
    H = mo.espiral(.385, .640, .125, .030, 1.5, 1.25, 40); L.forma(mo.fita(H, [.075, .070, .050, .020]), ('#e8bd74', '#8a5a26', (.36, .70), .2), z + .016, .03, .03, linha=(.010, S))
    for i in range(4, 34, 4): p = H[i]; d = H[i + 1] - H[i - 1]; d /= np.hypot(*d); q = V(-d[1], d[0]) * .032; L.linha([p - q, p + q], .010, S, .7)


def ciclope():
    """The giant with one eye puts his shoulder to the stone at the mouth of the cave; the flock goes out between his legs — and someone with it."""
    T = nova('#e3b04a', 71); chao(T, '#ffe39a', '#c97a2a', (.50, .62), .52, 0); N = T.em(0, 0); PE = ('#6b3a24', '#22100c'); r = np.random.default_rng(5)
    # outside: the low sun, the sea, a ship drawn up
    suave(T, bola(.560, .700, .11), '#fff6d0', .9, .03); T.forma(bola(.560, .700, .052, n=50), '#fff0b8', .002, .004, .02, linha=(.0024, '#c9742a'))
    for i in range(18): T.linha([mo.poe([(.066, 0)], .560, .700, i * pi / 9)[0], mo.poe([(.092 + .012 * (i % 2), 0)], .560, .700, i * pi / 9)[0]], [.004, .001], '#c9742a', .3)
    T.mancha(caixa(-.1, -.1, .9, .575), ('#c98a3c', '#8a4a20', (.5, .57), .5)); [T.linha([(.40, .565 - .012 * i), (.80, .565 - .012 * i)], .0018, '#ffe39a', .3, alfa=.6) for i in range(5)]
    B = T.em(.670, .590, .16); B.forma(cv([(-.5, .02), (-.40, -.10), (.30, -.10), (.48, .10), (.40, .10), (.25, .02)], 6), NEGRO2, .003, .003, .01)
    B.linha([(-.02, .0), (-.02, .55)], .025, NEGRO2)
    B.forma(cv([(-.26, .50), (.22, .50), (.18, .30), (.22, .16), (-.24, .16), (-.18, .32)], 5), VINHO, .003, .004, .02, linha=(.012, NEGRO2))
    # the cave round it
    a = np.linspace(.05, pi - .05, 26); bo = [(.42 + (.345 + r.uniform(-.018, .018)) * cos(t), .36 + (.475 + r.uniform(-.022, .022)) * sin(t)) for t in a]
    bo = [(.775, .02)] + bo + [(.03, .02)]; ROC = une_dif(caixa(-.05, -.05, .85, .95), mo.via(mo.curva(bo, 3), True))
    verniz(N, ROC, .012, .014, .05, PE, .0030, '#ffbf6a')
    with N.dentro(ROC):
        for i in range(60): x, y = r.uniform(0, .8), r.uniform(.05, .9); h = r.uniform(.012, .034); T.linha(ab([(x - h, y - h * .3), (x, y + h * .2), (x + h, y - h * .1)], 4), [.0006, .0030, .0006], '#a8643a', .8, alfa=.8)
    T.forma(np.vstack([ab([(-.02, .070), (.25, .085), (.55, .070), (.82, .080)], 8), [(.82, -.05), (-.02, -.05)]]), ('#7c4424', '#2c140c', (.4, .08), .5), .012, .006, .02)
    # the stone
    PD = cv([(.445, .300), (.455, .200), (.520, .115), (.625, .085), (.730, .120), (.795, .215), (.805, .330), (.760, .440), (.670, .500), (.560, .490), (.480, .420)], 7)
    verniz(N, PD, .016, .030, .13, ('#fbeac4', '#7c6444'), .0030, '#3a1c10')
    with N.dentro(PD):
        for q in ([(.50, .40), (.56, .36), (.60, .27), (.58, .20)], [(.60, .48), (.64, .42), (.72, .40)], [(.70, .13), (.68, .20), (.74, .27), (.79, .26)], [(.52, .15), (.57, .17), (.58, .12)]):
            T.linha(ab(q, 6), [.001, .005, .001], '#3a2416', .9)
        for i in range(60): T.mancha(bola(r.uniform(.45, .80), r.uniform(.09, .50), r.uniform(.0015, .004), n=8), '#8a7152')
    # the giant: legs, goatskin, chest, arms
    perna(N, (.275, .400), (.195, .235), (.085, .110), -.10, 1.62, -1, .018); perna(N, (.350, .400), (.435, .265), (.345, .110), .0, 1.62, -1, .020)
    braco(N, (.470, .600), (.590, .560), (.655, .450), 1.90, 1, .022); mao(N, .650, .452, -1.00, 1.55, 'leque', 1, .030)
    TO = cv([(.330, .690), (.230, .670), (.165, .600), (.170, .500), (.215, .390), (.400, .380), (.470, .480), (.510, .580), (.480, .650), (.410, .690)], 8)
    verniz(N, TO, .026, .026, .10, w=.0028)
    incs(N, [[(.300, .640), (.350, .585), (.430, .575), (.485, .610)], [(.350, .640), (.362, .560), (.360, .470)], [(.330, .520), (.360, .505), (.400, .520)], [(.330, .480), (.360, .468), (.398, .480)]], .0034)
    PL = cv([(.225, .680), (.170, .610), (.160, .480), (.190, .380), (.170, .285), (.215, .265), (.240, .295), (.275, .250), (.310, .290), (.350, .245), (.385, .285), (.430, .250), (.450, .310),
        (.430, .400), (.390, .440), (.330, .530), (.290, .640)], 7)
    verniz(N, PL, .032, .014, .05, ('#d9963c', '#7c421a'), .0026, '#3a160c')
    with N.dentro(PL):
        for i in range(64): x, y = r.uniform(.16, .45), r.uniform(.26, .68); T.linha(ab([(x, y + .020), (x + .006, y + .006), (x - .002, y - .012)], 4), [.0036, .0044, .0006], '#6a3012', .7)
    braco(N, (.205, .610), (.285, .440), (.455, .345), 2.0, -1, .042); mao(N, .452, .345, .12, 1.70, 'leque', 1, .048)
    # his head, square to the eye: the shag, the beard, the one eye
    H = T.em(.365, .725, 1.02, -.10); e = lambda pts: list(pts) + [(-x, y) for x, y in list(pts)[::-1]]
    crina(H, [(-.085, -.055), (-.108, .010), (-.080, .080), (.0, .110), (.080, .080), (.108, .010), (.085, -.055)], [.060, .065, .070, .070, .070, .065, .060], [3.9, 3.3, 2.6, 1.7, .6, -.1, -.8], 26,
        [(NEGRO, NEGRO2), ('#6a3424', '#2a100c')], .040, larg=.032, seed=6)
    verniz(H, cv(e([(.0, .100), (.055, .092), (.088, .050), (.092, .0), (.080, -.050), (.050, -.090), (.0, -.105)]), 7), .046, .022, .07, ('#5c4c44', NEGRO2), .0028, RISCO, (.45, .6))
    for s_ in (1, -1): verniz(H, cv([(s_ * .088, .014), (s_ * .118, .030), (s_ * .116, -.010), (s_ * .090, -.030)], 5), .044, .008, .014)
    crina(H, [(-.080, -.030), (-.060, -.055), (-.025, -.052), (.0, -.050), (.025, -.052), (.060, -.055), (.080, -.030)], [.070, .085, .100, .110, .100, .085, .070],
        [4.3, 4.45, 4.6, 4.71, 4.82, 4.97, 5.1], 17, [(VINHO, VINHO2), ('#7c2a20', '#3a100e')], .056, larg=.027, volta=.5, seed=8)
    H.forma(cv(e([(.0, -.060), (.024, -.056), (.034, -.066), (.0, -.078)]), 5), '#2a0a08', .068, .001, .006, linha=(.004, '#e08a6a'))
    [H.forma([(x - .006, -.060), (x + .006, -.060), (x, -.070)], BRANCO, .070, .002, .003) for x in (-.012, .0, .012)]
    verniz(H, cv(e([(.0, .012), (.012, .0), (.018, -.022), (.030, -.034), (.022, -.046), (.0, -.044)]), 6), .062, .014, .018, ('#6a574c', '#1c1311'), .0026); [H.mancha(bola(s_ * .014, -.040, .005, .003, n=8), '#120807') for s_ in (1, -1)]
    O = cv([(-.056, .038), (-.030, .066), (.0, .075), (.030, .066), (.056, .038), (.030, .017), (.0, .011), (-.030, .017)], 7); suave(H, O, '#ffd97a', .8, .012)
    H.forma(O, ('#fffdf0', '#f0d49a', (0, .045), .06), .064, .016, .022, linha=(.0060, NEGRO2)); H.risco(O, .0022, RISCO, .4)
    H.mancha(bola(.006, .043, .0245, n=30), '#8a3418'); H.mancha(bola(.006, .043, .0205, n=30), '#e8952c'); H.mancha(bola(.006, .043, .0110, n=20), '#140a08'); H.mancha(bola(-.001, .051, .0042, n=10), '#ffffff')
    H.forma(mo.fita(ab([(-.072, .056), (-.040, .086), (.0, .096), (.040, .086), (.072, .056)], 8), [.010, .019, .022, .019, .010]), (NEGRO, NEGRO2, (0, .1), .08), .072, .008, .010, linha=(.0022, RISCO))
    incs(H, [[(-.036, -.022), (-.054, -.030), (-.064, -.048)], [(.036, -.022), (.054, -.030), (.064, -.048)]], .0026)
    # the flock
    carneiro(T, .665, .010, .215, .052, True, 3); carneiro(T, .415, .000, .235, .056, True, 4, homem=True); carneiro(T, .150, .012, .215, .054, True, 5, ('#f0d9b0', '#b98a54'))
    return pronto(T)


def elmo_corintio(L, x, y, k, g, vira, z, tom, crista, w=.0022, risco=RISCO, enfeite=True):
    """The helmet that hides the face: the eye in its dark, the slit, the high crest of horsehair on its stem."""
    M = L.em(x, y, k, g, vira); W = w / k
    verniz(M, cv([(-.055, -.07), (.045, -.07), (.045, -.19), (-.070, -.19)], 5), z - .006, .01, .03, (NEGRO, NEGRO2), W, risco)
    cr = ab([(.105, .150), (.045, .205), (-.040, .212), (-.120, .160), (-.165, .070), (-.185, -.040), (-.200, -.140), (-.225, -.215)], 10)
    f = mo.fita(cr, [.050, .085, .095, .098, .094, .088, .078, .050], (0, 0)); verniz(M, f, z - .002, .010, .030, crista[0], W, risco); N_ = normais_(cr)
    lg = np.interp(np.linspace(0, 1, len(cr)), np.linspace(0, 1, 8), [.050, .085, .095, .098, .094, .088, .078, .050])
    for i in range(3, len(cr) - 1, 2): M.linha([cr[i] - N_[i] * lg[i] * .16, cr[i] + N_[i] * lg[i] * .47 * -1], [W * .9, W * .5], risco, .7)
    b = ao_lado(cr, .24 * lg[0:1].mean() * 1.6)
    M.forma(mo.fita(b, [.012, .020, .022, .022, .020, .018, .014], (0, 0)), crista[1], z + .002, .004, .006, linha=(W * .7, risco))
    [M.mancha(bola(b[i][0], b[i][1], .0055, n=10), NEGRO2) for i in range(3, len(b) - 2, 4)]
    E = cv([(.092, .078), (.112, .015), (.114, -.052), (.106, -.128), (.078, -.146), (.040, -.112), (.008, -.082), (-.030, -.094), (-.068, -.138), (-.122, -.158), (-.108, -.090), (-.120, -.015),
        (-.116, .058), (-.080, .122), (-.012, .150), (.052, .132)], 7)
    verniz(M, E, z + .006, .016, .050, tom, W, risco)
    olho = une(cv([(.018, .004), (.050, .026), (.088, .018), (.094, -.004), (.062, -.018), (.034, -.012)], 6), cv([(.074, .0), (.094, -.004), (.093, -.060), (.086, -.136), (.076, -.140), (.074, -.060)], 5))
    M.forma(limpa(olho), '#0b0706', z + .002, .001, .01, linha=(W * 1.2, risco))
    M.forma(cv([(.036, .002), (.058, .014), (.082, .006), (.060, -.008)], 5), '#fff3d6', z + .006, .003, .006); M.mancha(bola(.066, .003, .0085, n=14), '#1a100c')
    if enfeite:
        M.linha(ab([(-.004, .032), (.030, .052), (.070, .054), (.100, .040)], 6), [W, W * 2.6, W * 2.2, W], risco, .8)
        M.linha(mo.espiral(-.040, .020, .034, .004, .2, 1.5, 30), W * 1.2, risco, .7); M.linha(ab([(-.105, -.060), (-.060, -.060), (-.030, -.078)], 5), W, risco, .7)
    return M


def polvo(L, cor, w=.010, risco=NEGRO2, z=.05):
    for i in range(8):
        a = pi / 2 + .42 + (2 * pi - .84) * i / 7; s_ = 1 if cos(a) > 0 else -1; p = V(cos(a), sin(a)); q = V(-p[1], p[0]) * s_
        e = mo.espiral(*(p * .60 - q * .02), .17, .05, a + (pi / 2) * (-s_) + pi, 1.2 * -s_, 24)
        P = np.vstack([ab([p * .10, p * .30 + q * .06, tuple(e[0])], 6)[:-1], e]); L.forma(mo.fita(P, [.13, .105, .08, .055, .035]), cor, z, .008, .02, linha=(w, risco))
    L.forma(cv([(0, .55), (.17, .44), (.20, .22), (.13, .02), (0, -.06), (-.13, .02), (-.20, .22), (-.17, .44)], 6), cor, z + .003, .012, .05, linha=(w, risco))
    [(L.mancha(bola(s_ * .080, .13, .050, n=18), risco), L.mancha(bola(s_ * .080, .13, .022, n=12), cor)) for s_ in (1, -1)]


def tres_pernas(L, cor, w=.010, risco=NEGRO2, z=.05):
    for i in range(3):
        M = L.em(0, 0, 1, 2 * pi * i / 3 + .3)
        M.forma(limpa(une(carne((0, 0), (.42, .10), [.13, .15, .11, .08], [.13, .13, .10, .08]), carne((.42, .10), (.50, .52), [.06, .11, .09, .05], [.075, .05, .04, .045]), bola(.42, .10, .075),
            cv([(.45, .50), (.47, .62), (.55, .60), (.72, .52), (.70, .47), (.56, .49)], 5))), cor, z, .010, .05, linha=(w, risco))
        M.linha(ab([(.10, .03), (.24, .08), (.36, .09)], 5), w, risco, .6)
    L.forma(bola(0, 0, .13, n=24), cor, z + .003, .010, .04, linha=(w, risco)); L.risco(bola(0, 0, .06, n=16), w, risco)


def touro_frente(L, cor, w=.010, risco=RISCO, z=.05):
    e = lambda pts: list(pts) + [(-x, y) for x, y in list(pts)[::-1]]
    for s_ in (1, -1):
        L.forma(mo.fita(ab([(s_ * .14, .26), (s_ * .42, .24), (s_ * .58, .46), (s_ * .50, .72)], 8), [.15, .14, .10, .02]), '#fff0d2', z, .010, .04, linha=(w, NEGRO2))
        L.forma(cv([(s_ * .18, .12), (s_ * .42, .10), (s_ * .50, .0), (s_ * .32, -.02), (s_ * .18, .02)], 5), cor, z, .008, .03, linha=(w, risco))
    L.forma(cv(e([(0, .36), (.16, .33), (.21, .16), (.16, -.12), (.13, -.36), (.15, -.50), (.08, -.60), (0, -.62)]), 6), cor, z + .003, .014, .08, linha=(w, risco))
    [(L.forma(bola(s_ * .115, .10, .048, .036, n=16), '#fff0d2', z + .006, .004, .02, linha=(w * .8, risco)), L.mancha(bola(s_ * .110, .10, .020, n=10), '#a3231c'), L.mancha(bola(s_ * .06, -.50, .022, n=10), '#e08a45')) for s_ in (1, -1)]
    [L.linha(mo.espiral((i - 1) * .10, .26, .045, .01, i, 1.3, 16), w, risco, .6) for i in range(3)]


def escudo(L, x, y, r, z, campo, aro, emblema, w=.0024, risco=RISCO):
    """The round shield: its bronze rim beaten with a cable, its field, its beast."""
    verniz(L, bola(x, y, r, n=72), z, .012, .020, aro, w, NEGRO2); m = 44
    for i in range(m): a = 2 * pi * i / m; L.linha([V(x, y) + V(cos(a), sin(a)) * r * .885, V(x, y) + V(cos(a + .09), sin(a + .09)) * r * .975], w * .8, '#5a2c12', .7)
    verniz(L, bola(x, y, r * .855, n=72), z + .004, .018, r * .60, campo, w, risco); L.risco(bola(x, y, r * .79, n=64), w * .8, risco, .7); emblema(L.em(x, y, r * .76))


def hopliton(L, k, z, saia_, lanca_=None, cnem=('#e6a64c', '#80461a')):
    """One man of the wall, looking left: the stride, the greaves, the kilt, the breast behind the shield."""
    t = -1; perna(L, (-.01, .47), (.075, .250), (.190, .060), pi + .50, 1.0, 1, z, musculo=False); perna(L, (.02, .47), (-.115, .285), (-.085, .045), pi, 1.0, 1, z + .004, musculo=False)
    for J, A in (((.075, .250), (.190, .060)), ((-.115, .285), (-.085, .045))):
        d = V(*A) - V(*J); J2, A2 = V(*J) - d * .16, V(*A) - d * .06; g = carne(J2, A2, [.030, .040, .036, .028, .024], [.034, .050, .054, .036, .025])
        verniz(L, g, z + .006, .008, .03, cnem, .0026, NEGRO2)
        incs(L, [[J2 + d * .18 + V(.012, 0), J2 + d * .45 + V(.022, 0), J2 + d * .75 + V(.008, 0)], [J2 + d * .12 + V(-.012, 0), J2 + d * .22 + V(0, 0), J2 + d * .12 + V(.014, 0)]], .0030, '#5a2c12')
    S_ = cv([(-.105, .565), (.100, .565), (.140, .440), (.125, .355), (.060, .372), (.0, .352), (-.060, .372), (-.130, .350), (-.150, .430)], 6)
    pano(L, S_, saia_, [[(-.085 + .034 * i, .56), (-.118 + .046 * i, .365)] for i in range(6)], z + .010, .026, red=.010, omb=.04)
    barra(L, ab([(-.138, .372), (-.060, .388), (.0, .368), (.060, .388), (.130, .372)], 6), .018, NEGRO2, passo=.016, z=z + .016)
    verniz(L, cv([(-.120, .820), (.090, .830), (.130, .740), (.105, .560), (-.110, .560), (-.135, .700)], 6), z + .008, .012, .05)


def hoplita():
    """Shield to shield the wall goes forward: three men of bronze and their beasts, and behind them the wood of spears."""
    T = nova('#f3d29a', 81); chao(T, '#fff0cc', '#dc9a58', (.42, .60), .70, .30); N = T.em(0, 0); r = np.random.default_rng(6)
    for i in range(9): x = np.linspace(-.02, .82, 60); y = .10 + .035 * i; T.linha(np.stack([x, y + .006 * np.sin(x * (14 + i) + i)], 1), [.0004, .003, .0004], '#c07a3c', alfa=.45)
    # the wood of spears, all at one slant
    G = 1.30; d = V(cos(G), sin(G))
    def lanca_(x, y0, c, z, cor, ponta, w=.0085):
        a = V(x, y0); b = a + d * c; T.linha([a, b], w + .003, '#4a1f10'); T.forma(mo.fita([a, b], w), cor, z, .004, .005)
        T.forma(mo.poe(cv([(-.012, 0), (.012, .013), (.050, .010), (.088, 0), (.050, -.010), (.012, -.013)], 5), b[0], b[1], G), ponta, z + .002, .005, .008, linha=(.0020, '#4a1f10'))
        T.linha([b + d * .006, b + d * .070], .0014, '#4a1f10', .6)
    for i, (x, c) in enumerate(((.055, .56), (.150, .69), (.245, .66), (.340, .70), (.435, .67), (.530, .70), (.615, .64))): lanca_(x, .18, c, .003, '#b0703a', '#8a5a34', .0060)
    for x in (.205, .385, .575, .755):                               # (the second rank: only heads and crests, in thinner glaze)
        elmo_corintio(N, x, .690 + .010 * sin(x * 30), .56, .05, True, .007, ('#a0603a', '#5a2c18'), (('#c98a52', '#8a5230'), '#e8c088'), .0016, '#f0c890', False)
    men = [(.690, .046, .715, (VINHO, VINHO2), (('#e6a64c', '#80461a')), (('#f3dfb4', '#b08a56'), VINHO), ('#e0a04a', '#8a4e1c'), touro_frente, (NEGRO, NEGRO2)),
        (.490, .038, .730, ('#f3dfb4', '#b08a56'), (NEGRO, NEGRO2), ((NEGRO, NEGRO2), '#e6a64c'), ('#b03c30', '#5a1414'), tres_pernas, BRANCO),
        (.290, .030, .745, (VINHO, VINHO2), (('#eab45c', '#8a4e1c')), (('#b8402f', '#5a1717'), BRANCO), (NEGRO, NEGRO2), polvo, BRANCO)]
    for i, (x, y, k, saia_, elmo_, cr, campo, em, cor) in enumerate(men):
        z = .012 + .013 * i; lanca_(x - .035, y + .24, .60, z - .003, '#6a3218', '#fff0cc'); L = N.em(x, y, k); hopliton(L, k, z, saia_)
        elmo_corintio(L, -.030, .905, 1.0, .06, True, z + .014, elmo_, cr, .0024, RISCO if elmo_[0] == NEGRO else '#4a1f10')
        if em is touro_frente: escudo(N, x - .050, y + .585 * k, .146, z + .020, campo, ('#e6a64c', '#80461a'), lambda M: touro_frente(M, (NEGRO, NEGRO2, (-.05, .2), .5), .018, z=z + .030 - M.z0), risco='#4a1f10')
        else: escudo(N, x - .050, y + .585 * k, .146, z + .020, campo, ('#e6a64c', '#80461a'), lambda M, em=em, cor=cor: em(M, cor, .018, z=z + .030))
    # the ground, the dust their feet raise
    verniz(N, caixa(-.02, -.05, .82, .030), .050, .004, .01); ornato(T, lambda c, p: mo.meandro(c, p, .80, .003, .025, 24), RISCO)
    for i in range(20):
        x = r.uniform(.05, .78); q = r.uniform(.010, .022)
        T.forma(bola(x, .036 + r.uniform(0, .018), q, n=20), ('#f6d9a4', '#c08a4c', (x - q * .3, .05), q * 1.6), .052, .005, q * .9, linha=(.0014, '#8a4a22'))
        T.linha(mo.espiral(x, .042, q * .6, .002, i, 1.2, 14), .0013, '#8a4a22', .5)
    return pronto(T)


# ------------------------------ the omens ------------------------------
def sobe(x0, y0, y1, a, voltas, f=0., m=9): u = np.linspace(0, 1, m); return [(x0 + a * (.35 + .65 * v) * sin(f + 2 * pi * voltas * v), y0 + (y1 - y0) * v) for v in u]


def fumo(T, pts, larg, cor, alfa=.5, bor=.006, fio=True):
    """A ribbon of vapour: soft, turned on itself, its edge caught by the light."""
    P = ab(pts, 14); f = mo.fita(P, larg, (1, 1)); suave(T, f, cor, alfa, bor)
    if fio: T.linha(ao_lado(P, np.array(larg) * .40), [.0004, .0030, .0024, .0004], '#fff2dc', .25, alfa=min(1, alfa + .2)); T.linha(ao_lado(P, -np.array(larg) * .25), [.0004, .0018, .0016, .0004], '#fff2dc', .2, alfa=alfa)


def ramo_louro(T, pts, z, n=11, comp=.062, cor=('#8fa35a', '#465a2a'), risco='#1a140c', bagas=True):
    P = ab(pts, 10); T.forma(mo.fita(P, [.010, .007, .004]), '#6a3a1c', z, .004, .005, linha=(.0014, risco)); N_ = normais_(P)
    for i in range(n):
        j = int((.14 + .84 * i / (n - 1)) * (len(P) - 1)); d = P[min(j + 1, len(P) - 1)] - P[j - 1]; a = atan2(d[1], d[0])
        for s_ in ((1, -1) if i < n - 1 else (0,)):
            c = comp * (1 - .35 * i / n); g = a + s_ * (.75 - .25 * i / n)
            q = mo.poe(cv([(0, 0), (.30, .17), (.68, .14), (1, 0), (.68, -.14), (.30, -.17)], 6), P[j][0], P[j][1], g, c)
            T.forma(q, (cor[0], cor[1], tuple(q.mean(0) + V(-.01, .01)), c * .8), z + .002 + .0006 * (i % 3), .006, .009, linha=(.0018, risco))
            T.linha(mo.poe([(.04, 0), (.86, 0)], P[j][0], P[j][1], g, c), .0014, risco, .7)
        if bagas and i % 3 == 1: T.forma(bola(*(P[j] + N_[j] * .012), .0055, n=12), '#c8402e', z + .006, .005, .005, linha=(.0012, risco))


def delfos():
    """The Pythia on the tripod over the cleft: the breath of the earth goes up, and in it the old serpent says a word at her ear."""
    T = nova('#2a1a20', 91); chao(T, '#6a3440', '#140c12', (.40, .42), .60, .45); N = T.em(0, 0); r = np.random.default_rng(8); PR = '#1c1210'
    for i in range(14):                                               # (the rock of the cave, in dim courses)
        x, y = r.uniform(.0, .8), r.uniform(.25, .88); h = r.uniform(.03, .08); T.linha(ab([(x - h, y - .01), (x, y + h * .3), (x + h, y)], 5), [.0006, .003, .0006], '#8a5054', .6, alfa=.6)
    suave(T, bola(.37, .10, .30, .10), '#ff8a30', .85, .05); suave(T, bola(.37, .30, .22, .26), '#e86a2c', .40, .07)
    # the breath, behind her; and what it makes
    for p, l, a in ((sobe(.25, .05, .94, .075, 1.6), [.03, .08, .10, .11, .10, .07], .36), (sobe(.565, .05, .94, .075, 1.5, 2.6), [.03, .08, .11, .12, .11, .08], .38), (sobe(.690, .10, .80, .050, 1.4, .8), [.02, .05, .07, .06, .02], .30)):
        fumo(T, p, l, '#f3c9a8', a, .012)
    cobra(N, [(.30, .03), (.12, .08), (.065, .22), (.150, .34), (.085, .47), (.070, .590), (.135, .655), (.185, .668)], [.030, .062, .074, .078, .072, .064, .054, .042], .125, False, .28,
        tom=('#a8707a', '#3c2230'), ventre='#f3d9c4', lado=-1, z=.006, pinta='#e89a5c', risco='#f3c4a0', olho='#ffe08a')
    # the cleft
    CH = [(-.02, .115), (.10, .125), (.19, .105), (.235, .070), (.30, .062), (.345, .036), (.40, .052), (.46, .040), (.52, .072), (.585, .105), (.70, .120), (.82, .108), (.82, -.05), (-.02, -.05)]
    verniz(N, CH, .010, .010, .03, ('#5a3632', '#1c1012'), .0026, '#e88a4a')
    FE = [(.225, .052), (.29, .046), (.335, .018), (.40, .034), (.47, .020), (.535, .056), (.49, -.02), (.26, -.02)]; suave(T, FE, '#ffb040', .9, .016)
    T.forma(FE, ('#fff6c0', '#ff9a34', (.38, .02), .14), .002, .001, .01, linha=(.0040, '#ffd98a'))
    for p in ([(.225, .055), (.170, .080), (.120, .072), (.060, .088)], [(.535, .058), (.580, .042), (.640, .052), (.700, .034)], [(.170, .080), (.150, .105)], [(.300, .045), (.292, .072)], [(.455, .024), (.470, .058)]):
        suave(T, mo.fita(ab(p, 3), .012), '#ff9a34', .8, .008); T.linha(ab(p, 3), [.0075, .0045, .0010], '#ffe08a', .3)
    for x, y, h in ((.10, .06, .07), (.66, .05, .08), (.74, .08, .04), (.05, .02, .04)): T.linha(ab([(x - h, y), (x, y + h * .22), (x + h, y - .005)], 5), [.0006, .003, .0006], '#e88a4a', .7, alfa=.6)
    # the tripod: gilt bronze, lion's feet, two great rings
    oj = (.0024, '#4a2a10')
    for x in (.225, .505): T.ouro(limpa(une_dif(bola(x, .425, .048, n=40), bola(x, .425, .032, n=34))), .012, .005, .008, oj)
    for a, b in (((.245, .33), (.165, .085)), ((.480, .33), (.560, .085)), ((.3625, .29), (.3625, .075))):
        a, b = V(*a), V(*b); T.ouro(mo.fita([a, b], [.024, .020, .024]), .014, .008, .010, oj); T.linha([a, b], .0024, '#6a4214', .8)
        T.ouro(cv([tuple(b + V(-.022, -.004)), tuple(b + V(-.014, .024)), tuple(b + V(.014, .024)), tuple(b + V(.026, .002)), tuple(b + V(.026, -.012)), tuple(b + V(-.024, -.014))], 4), .018, .007, .010, oj)
        [T.linha([tuple(b + V(o, -.012)), tuple(b + V(o, .004))], .0020, '#6a4214', .8) for o in (-.006, .010)]
    T.ouro(mo.fita(ab([(.205, .195), (.3625, .175), (.520, .195)], 8), .014), .016, .006, .007, oj); T.ouro(mo.fita(ab([(.225, .245), (.29, .185), (.3625, .240), (.435, .185), (.500, .245)], 8), .008), .013, .004, .004, oj)
    BC = cv([(.195, .372), (.215, .312), (.285, .268), (.3625, .258), (.440, .268), (.510, .312), (.530, .372)], 7); T.ouro(BC, .020, .016, .045, oj)
    ornato(T, lambda c, p: [c.drawPath(mo.via(mo.poe(cv([(0, 0), (.30, .16), (.8, .10), (1, 0), (.8, -.10), (.30, -.16)], 5), .3625 + .150 * cos(a) * .55, .352 + .092 * sin(a) * .55, a, .040), True),
        p) for a in np.linspace(pi + .30, 2 * pi - .30, 11)], '#8a5a1c')
    # she: the himation down her back, the long dress over her knees, the arms, the veil
    BR = ('#fff4de', '#d3b890'); VE = ('#f0964c', '#a84c1e'); LN = '#2a1410'
    MA = cv([(.300, .800), (.245, .740), (.225, .620), (.205, .500), (.190, .395), (.165, .300), (.215, .315), (.255, .290), (.290, .390), (.350, .560), (.360, .700)], 7)
    pano(N, MA, (VINHO, VINHO2), [[(.285, .770), (.250, .620), (.215, .330)], [(.305, .740), (.275, .600), (.250, .320)], [(.330, .700), (.300, .560), (.275, .400)]], .020, .022, risco='#f0b080')
    semeia(N, MA, .036, '#ffd9a0', .0055, 'estrela', w=.0018)
    ve2 = cv([(.300, .665), (.275, .580), (.285, .480), (.270, .385), (.300, .350), (.400, .372), (.480, .352), (.490, .260), (.478, .170), (.505, .160), (.540, .172), (.575, .158), (.612, .172),
        (.640, .162), (.632, .300), (.628, .410), (.600, .455), (.520, .470), (.440, .480), (.448, .580), (.420, .660), (.370, .690)], 7)
    pano(N, ve2, VE, [[(.330, .655), (.320, .570), (.335, .480)], [(.365, .650), (.365, .560), (.372, .480)], [(.400, .640), (.408, .560), (.408, .490)],
        [(.300, .420), (.420, .425), (.520, .420), (.575, .330), (.590, .175)], [(.340, .385), (.440, .400), (.520, .375), (.545, .290), (.555, .175)],
        [(.460, .450), (.560, .445), (.608, .380), (.622, .175)], [(.400, .372), (.480, .372), (.512, .280), (.520, .175)]], .030, .022, risco=LN, red=.014, omb=.05)
    semeia(N, ve2, .030, LN, .0045, 'cruz', w=.0016)
    barra(N, ab([(.480, .182), (.505, .172), (.540, .184), (.575, .170), (.612, .184), (.638, .174)], 6), .022, NEGRO2, '#f0b060', 'chave', .020, .046)
    N.ouro(mo.fita(ab([(.282, .492), (.335, .476), (.400, .478), (.444, .492)], 6), .016), .046, .004, .006, (.0018, LN))
    verniz(N, cv([(.560, .160), (.600, .165), (.665, .140), (.690, .128), (.680, .118), (.570, .118)], 5), .028, .008, .015, BR, .0022, LN); verniz(N, caixa(.480, .085, .720, .118), .026, .006, .01, ('#8a5a48', '#3a1f1c'), .0024, '#e88a4a')
    # the far arm with the bowl
    braco(N, (.425, .592), (.505, .528), (.590, .520), .95, -1, .028, BR, risco=LN, musculo=False); mao(N, .588, .520, .05, 1.05, 'aberta', 1, .030, BR, risco=LN)
    T.ouro(cv([(.600, .548), (.625, .522), (.660, .516), (.695, .522), (.722, .548), (.660, .554)], 6), .036, .008, .012, oj)
    suave(T, bola(.662, .562, .03, .012), '#fff0c0', .8, .008)
    # the near arm and the laurel
    ramo_louro(T, [(.500, .420), (.540, .540), (.580, .660), (.650, .775)], .050, 10, .070)
    braco(N, (.330, .620), (.392, .480), (.520, .528), 1.10, -1, .052, BR, risco=LN, musculo=False); mao(N, .518, .527, .32, 1.15, 'punho', 1, .056, BR, risco=LN)
    [N.ouro(mo.fita(p, .010), .066, .003, .004, (.0016, LN)) for p in ([(.494, .505), (.486, .533)], [(.352, .535), (.390, .560)])]
    pano(N, cv([(.395, .640), (.440, .632), (.470, .590), (.468, .548), (.425, .535), (.390, .560)], 6), VE, [[(.425, .632), (.430, .590), (.420, .545)], [(.446, .625), (.452, .590), (.448, .548)]], .031, .016, risco=LN)
    pano(N, cv([(.300, .672), (.345, .690), (.378, .640), (.386, .570), (.350, .540), (.300, .555), (.284, .610)], 6), VE, [[(.325, .675), (.325, .610), (.320, .550)], [(.352, .670), (.358, .610), (.355, .550)]], .064, .018, risco=LN)
    # the head thrown back a little, the veil, the band of laurel
    rosto(N, .372, .748, .70, .14, z=.050, tom='branco', cabelo='longo', veu=True, cor_fita=('#fff6e4', '#cdb79a'), nariz=-.3, queixo=-.2, boca=.9, w=.0022)
    for p, l, a in ((sobe(.265, .02, .33, .035, 1.0), [.014, .036, .030, .004], .50), (sobe(.465, .02, .30, .030, 1.0, 2.6), [.014, .034, .028, .004], .45), (sobe(.355, .02, .25, .024, .9, 1.2), [.012, .030, .024, .004], .45)):
        fumo(T, p, l, '#ffe0b8', a, .007)
    return pronto(T, sujo=.02)


def _alado(T, x, y, k, g, z, jeito, vira=False, tom=('#4a3a3e', '#140d10'), risco='#c9a070'):
    """One of the things that got out: a bat with a sour face, a moth with eyes on its wings, a thin crow, a mask with a tail of smoke."""
    L = T.em(x, y, k, g, vira); W = .0018 / k; o = '#ffcf5a'
    if jeito == 'morcego':
        for s_ in (1, -1):
            verniz(L, cv([(s_ * .06, .12), (s_ * .30, .42), (s_ * .62, .52), (s_ * 1.0, .30), (s_ * .86, .10), (s_ * .84, -.14), (s_ * .62, -.04), (s_ * .50, -.26), (s_ * .32, -.08), (s_ * .10, -.20)], 5), z, .03, .08, tom, W, risco)
            [inc(L, [(s_ * .30, .40), (s_ * a, b)], W, risco) for a, b in ((.82, -.10), (.50, -.22), (.62, .10))]
        verniz(L, cv([(-.12, .10), (-.15, .34), (-.06, .24), (.06, .24), (.15, .34), (.12, .10), (.10, -.26), (0, -.40), (-.10, -.26)], 5), z + .003, .04, .08, tom, W, risco)
        [L.mancha(bola(s_ * .05, .13, .028, n=10), o) for s_ in (1, -1)]; L.linha([(-.05, .03), (-.02, .0), (.02, .0), (.05, .03)], W * 1.4, o)
    elif jeito == 'mariposa':
        for s_ in (1, -1):
            verniz(L, cv([(s_ * .04, -.05), (s_ * .20, -.12), (s_ * .50, -.30), (s_ * .44, -.56), (s_ * .20, -.50), (s_ * .05, -.25)], 5), z, .03, .08, tom, W, risco)
            verniz(L, cv([(s_ * .04, .12), (s_ * .36, .46), (s_ * .82, .56), (s_ * .84, .24), (s_ * .56, -.04), (s_ * .06, -.04)], 5), z + .002, .03, .08, tom, W, risco)
            L.forma(bola(s_ * .56, .26, .12, n=20), BRANCO, z + .004, .01, .03, linha=(W, risco)); L.mancha(bola(s_ * .56, .26, .065, n=16), '#a3231c')
            L.mancha(bola(s_ * .56, .26, .03, n=10), NEGRO2); inc(L, [(s_ * .05, .24), (s_ * .10, .46), (s_ * .24, .58)], W * 1.6, tom[0], 0)
        verniz(L, bola(0, -.05, .075, .30, n=22), z + .004, .03, .05, tom, W, risco)
    elif jeito == 'corvo':
        verniz(L, cv([(.0, .06), (-.10, .40), (-.40, .74), (-.62, .80), (-.52, .56), (-.64, .50), (-.50, .36), (-.56, .24), (-.30, .02)], 5), z - .002, .03, .08, tom, W, risco)
        C = cv([(.98, .10), (.72, .22), (.54, .26), (.40, .18), (.16, .14), (-.20, .06), (-.56, -.06), (-.98, -.08), (-.96, -.22), (-.60, -.24), (-.16, -.22), (.22, -.10), (.46, .02), (.62, .08)], 6)
        verniz(L, C, z, .04, .10, tom, W, risco)
        verniz(L, cv([(.26, .10), (.22, .46), (.0, .84), (-.20, .96), (-.16, .70), (-.32, .66), (-.22, .46), (-.36, .36), (-.20, .16), (.0, -.06)], 5), z + .003, .03, .08, tom, W, risco)
        [inc(L, [(.10, .14), (-.04 - .10 * i, .40 + .10 * i)], W, risco) for i in range(3)]; L.forma(bola(.58, .17, .035, n=12), o, z + .004, .01, .02, linha=(W, NEGRO2))
        inc(L, [(.92, .10), (.76, .12), (.66, .08)], W, risco)
    else:
        P = ab([(.05, -.30), (-.10, -.70), (.14, -1.05), (-.02, -1.40), (.16, -1.70)], 8); verniz(L, mo.fita(P, [.52, .40, .26, .14, .02]), z - .002, .04, .10, tom, W, risco); [inc(L, ao_lado(P, o_)[6:-6:4], W, risco) for o_ in (.06, -.07)]
        verniz(L, cv([(0, .42), (.26, .34), (.34, .08), (.26, -.22), (.10, -.44), (-.10, -.44), (-.26, -.22), (-.34, .08), (-.26, .34)], 6), z, .05, .14, ('#6a5458', '#1c1216'), W, risco)
        for s_ in (1, -1):
            L.forma(cv([(s_ * .05, .02), (s_ * .13, .13), (s_ * .25, .12), (s_ * .19, .0)], 5), o, z + .004, .01, .03, linha=(W, NEGRO2))
            L.mancha(bola(s_ * .14, .06, .028, n=10), NEGRO2); inc(L, [(s_ * .03, .12), (s_ * .15, .22), (s_ * .28, .24)], W * 2.2, risco)
        L.forma(cv([(-.15, -.18), (0, -.12), (.15, -.18), (.09, -.32), (0, -.24), (-.09, -.32)], 5), '#3a0a0a', z + .004, .001, .02, linha=(W * 1.3, risco))
    return L


def pandora():
    """She has lifted the lid: everything dark goes up in a whirl — and down in the jar one small light stays."""
    T = nova('#f0dfb8', 101); chao(T, '#fffae6', '#e2bd84', (.45, .60), .72, .25); N = T.em(0, 0); LN = '#4a1c14'
    # the whirl: long strokes of smoke round one eye, darkening toward the mouth of the jar
    C = V(.345, .610)
    def vento(f0, r0, voltas, m=170): t = np.linspace(0, 1, m); a = f0 + voltas * 2 * pi * t; q = r0 + (.42 - r0) * t ** 1.15; return np.stack([C[0] + np.cos(a) * q * 1.02, C[1] + np.sin(a) * q * .82 - .10 * (1 - t) ** 2], 1)
    for i in range(9):
        P = vento(-1.5 + i * .70, .03 + .012 * (i % 3), .80); T.linha(P, [.006, .030 + .010 * (i % 3), .034, .018, .002], '#4a3036', alfa=.30)
        T.linha(ao_lado(P, .010), [.001, .004, .003, .0006], '#2a1a1e', alfa=.7); T.linha(ao_lado(P, -.012), [.001, .0024, .002, .0004], '#7c2a24', alfa=.8)
    suave(T, cv([(.24, .36), (.30, .46), (.26, .60), (.40, .66), (.44, .52), (.37, .44), (.40, .36)], 6), '#1c1012', .75, .03)
    FO = [('mascara', .345, .655, .105, .12, False), ('morcego', .520, .800, .115, -.25, False), ('corvo', .215, .560, .115, 2.45, True), ('mariposa', .245, .765, .100, .40, False),
        ('mascara', .095, .600, .075, .60, False), ('corvo', .385, .850, .085, .15, False), ('morcego', .110, .410, .080, .55, False), ('mariposa', .690, .770, .070, -.5, False),
        ('corvo', .640, .685, .070, .50, False), ('morcego', .285, .480, .066, -.35, False)]
    for i, (j, x, y, k, g, v) in enumerate(FO): _alado(T, x, y, k, g, .008 + .0015 * (len(FO) - i), j, v)
    cobra(N, [(.300, .400), (.215, .440), (.235, .500), (.165, .505)], [.012, .022, .022, .018], .048, None, .5, z=.020, tom=('#4a3a3e', '#140d10'), risco='#c9a070', pinta=None);
    # the girl, leaning away; the lid lifted in one hand, the other held up against it
    PV = ('#fffaf0', '#dcc09a'); VS = ('#b8402f', '#5e1716')
    CB = cv([(.640, .600), (.690, .600), (.735, .520), (.740, .430), (.715, .365), (.690, .380), (.668, .470), (.640, .540)], 7); verniz(N, CB, .022, .010, .03)
    incs(N, [[(.665, .590), (.700, .510), (.705, .400)], [(.690, .590), (.722, .510), (.722, .400)]], .0024)
    braco(N, (.600, .500), (.560, .420), (.515, .470), .92, 1, .022, PV, risco=LN, musculo=False)
    VT = cv([(.590, .545), (.655, .550), (.690, .500), (.672, .410), (.676, .330), (.725, .180), (.765, .050), (.690, .035), (.620, .048), (.550, .032), (.490, .050), (.545, .200), (.572, .330), (.565, .420), (.560, .500)], 8)
    pano(N, VT, VS, [[(.606, .330), (.565, .190), (.520, .050)], [(.622, .335), (.600, .190), (.575, .045)], [(.638, .335), (.640, .190), (.635, .045)], [(.652, .335), (.680, .190), (.695, .045)],
        [(.664, .330), (.712, .190), (.740, .055)], [(.590, .520), (.596, .440), (.600, .370)], [(.640, .520), (.640, .440), (.636, .370)]], .026, .022, red=.014, omb=.05, risco='#ffc08a')
    semeia(N, cv([(.580, .325), (.668, .325), (.705, .180), (.735, .060), (.520, .060), (.560, .200)], 5), .034, '#ffd9a0', .0058, 'estrela', w=.0020)
    barra(N, ab([(.498, .078), (.550, .062), (.620, .076), (.690, .064), (.755, .078)], 7), .034, NEGRO2, jeito='chave', passo=.026, z=.042)
    barra(N, ab([(.566, .338), (.622, .326), (.680, .338)], 6), .024, '#efc060', NEGRO2, 'conta', .018, .042)
    AP = cv([(.570, .545), (.620, .515), (.672, .545), (.700, .500), (.690, .420), (.655, .400), (.625, .425), (.590, .398), (.556, .425), (.552, .500)], 7)
    pano(N, AP, ('#fff2d6', '#cba878'), [[(.590, .520), (.582, .465), (.580, .410)], [(.622, .505), (.622, .465), (.624, .425)], [(.655, .520), (.662, .465), (.662, .410)]], .036, .018, risco=LN)
    barra(N, ab([(.560, .438), (.590, .412), (.625, .438), (.655, .413), (.690, .434)], 6), .014, VINHO, '#ffd9a0', 'dente', .014, .050)
    rosto(N, .624, .640, .74, .16, True, .040, 'branco', 'coque', boca=1.0, olha=1, nariz=-.4, queixo=-.3, fita=True, cor_fita='#d9973c', w=.0022); N.ouro(bola(.636, .612, .0085, .012, n=16), .064, .004, .006, (.0016, LN))
    braco(N, (.660, .505), (.590, .420), (.500, .535), 1.05, 1, .050, PV, risco=LN, musculo=False); mao(N, .502, .532, 2.15, 1.20, 'leque', -1, .054, PV, risco=LN)
    N.ouro(mo.fita([(.500, .508), (.524, .528)], .011), .064, .003, .004, (.0016, LN))
    pano(N, cv([(.640, .545), (.690, .530), (.700, .470), (.668, .440), (.625, .455), (.622, .510)], 6), ('#fff2d6', '#cba878'), [[(.655, .535), (.655, .490), (.645, .455)], [(.678, .525), (.680, .490), (.672, .455)]], .056, .016, risco=LN)
    # the jar: great, black, with its bands; its mouth full of dark, and the light in it
    J = cv([(.200, .375), (.165, .345), (.095, .290), (.062, .205), (.085, .110), (.150, .035), (.200, .005), (.400, .005), (.450, .035), (.515, .110), (.538, .205), (.505, .290), (.435, .345), (.400, .375)], 8)
    verniz(N, J, .040, .030, .15, w=.0030)
    with N.dentro(J):
        for y0, y1 in ((.232, .238), (.296, .301), (.128, .134), (.112, .116)): N.linha(ab([(.05, y0 + .008), (.30, y0 - .012), (.55, y0 + .008)], 12), y1 - y0, RISCO, .7)
        for i in range(23):
            u = -1.15 + 2.3 * i / 22; x = .30 + .205 * sin(u)
            N.forma(mo.fita([(x, .345 - .006 * cos(u)), (.30 + .232 * sin(u), .305 - .010 * cos(u))], [.013 * cos(u) + .002, .016 * cos(u) + .002]), (VINHO, '#e8b25c')[i % 2], .072, .003, .005)
        u = np.linspace(-1.35, 1.35, 13)
        for i in range(12):
            a, b = u[i], u[i + 1]; X = lambda t, q: (.30 + .238 * sin(a + (b - a) * t), .150 + .070 * q - .012 * cos(a + (b - a) * t))
            N.linha([X(0, .1), X(0, .9), X(.80, .9), X(.80, .3), X(.40, .3), X(.40, .62), X(.62, .62)], .0062 * max(.35, cos((a + b) / 2)), RISCO, .7)
        for i in range(15): t = -1.2 + 2.4 * i / 14; N.linha([(.30 + .10 * sin(t) , .0), (.30 + .225 * sin(t), .100)], [.002, .012 * cos(t) + .002, .001], RISCO, .6)
        suave(N, cv([(.12, .28), (.16, .32), (.15, .20), (.12, .12), (.10, .20)], 6), '#fff2e0', .45, .012)
    LB = cv([(.180, .392), (.300, .366), (.420, .392), (.412, .372), (.300, .345), (.188, .372)], 6); BO = bola(.300, .393, .122, .034, n=60)
    verniz(N, bola(.300, .390, .135, .042, n=60), .074, .008, .012, w=.0026); N.forma(BO, ('#5a2a18', '#0c0606', (.30, .380), .10), .070, .001, .01, linha=(.0026, RISCO))
    with N.dentro(BO):
        suave(N, bola(.300, .378, .060, .022), '#ff9a34', .95, .014); suave(N, bola(.300, .378, .024, .014), '#fff0a8', 1., .007)
        T.ouro(mo.poe([(0, .017), (.0035, .0035), (.012, 0), (.0035, -.0035), (0, -.013), (-.0035, -.0035), (-.012, 0), (-.0035, .0035)], .300, .381), .074, .002, .003)
    # the lid, tipped up in her other hand
    M = N.em(.452, .452, 1.10, -1.12)
    verniz(M, cv([(-.100, .0), (-.085, .022), (-.030, .040), (.0, .042), (.030, .040), (.085, .022), (.100, .0), (.0, -.014)], 6), .078, .010, .02, ('#f0a463', '#a8562a'), .0026, NEGRO2)
    verniz(M, cv([(-.014, .040), (-.022, .060), (.0, .074), (.022, .060), (.014, .040)], 5), .082, .010, .014, (NEGRO, NEGRO2), .0024)
    [M.linha([(x, .030 - abs(x) * .16), (x * 1.12, .006)], .0040, NEGRO2, .6) for x in np.linspace(-.075, .075, 11)]
    mao(N, .520, .468, 2.85, .95, 'pega', 1, .090, PV, risco=LN)
    verniz(N, caixa(-.02, -.05, .82, .010), .090, .003, .006)
    return pronto(T, sujo=.02)


FAZ = dict(medusa=medusa, minotauro=minotauro, cerbero=cerbero, ciclope=ciclope, hidra=hidra, pegaso=pegaso, heracles=heracles, hoplita=hoplita, delfos=delfos, pandora=pandora)
if __name__ == '__main__': banca('grego', FAZ)
