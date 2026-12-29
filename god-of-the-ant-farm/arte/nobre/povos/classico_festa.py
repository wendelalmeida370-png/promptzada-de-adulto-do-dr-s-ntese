# classico_festa: the feast of the first cities — the wall of a thousand cups (classico_festa_tacas.py), the three-legged tables, the folding
# stools and their cushion, the musician's dais, the gypsum sideboard with its two wells, the pottery (the tall cup, the plain cone and five of
# them one in the other, the beaked jug, the bull's head, the dish), and what a house of theirs sits, eats and weaves on. Each empty: what stands
# on them is another's to lay (planos/vitrine.md §3, the group «corte»). The cushion and the web are models of their own: only where there is wool.
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/classico_festa.py festa_tacas [festa_mesa festa_aparador festa_casa festa_barro] [ver] [tinta] [tam=512]
#   … pacote      writes js/nobre-classico-corte.js («mais»: only its list of the group's other files)
# What is round is thrown on the wheel (volta): its near level is cut only at the corners the far one keeps, and the painter reads how far along
# the line of the pot each point lies. One motif to a piece: the shore's things on the table, the sun out of the sea on the sideboard's back.
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import forma as f, tinta as t, motivos as mo, classico_plano as cp
from classico_plano import Tela, forma, discos_, of, curva, fita, andorinha, folha_doce, poe_oval, VERM, AZUL, OCRE, PRETO
from forma import TAU, mat, rot_x, v3
from scipy import ndimage as nd
from classico_festa_mao import (A, CAL, CAL2, CASTANHO, CEU, D_, EX, EZ, F32, FOLGA, I4, MAR, MEL, OSSO, PI, S2, TAM, _alto, _doura, _risca, _tinge, _vaga,
                                afasta, assado, at, chapa, cima, corrida, erva, estrela, feito, fitas, folha, guarda, lascas, lin_, Mao, murta, Obra, polvo,
                                quina, rosa, terra, velha, via)
from classico_festa_tacas import festa_tacas      # (the wall, the hero of the room: its own file)


def torneado(O, modelos, nome, perfil, seg, vezes=None, k=140, mov=None, metade=False, **q):
    P, C = perfil; al, lv = f.torno(P, k), f.torno_leve(C, seg)
    if metade: al, lv, vezes = meio(al), meio(lv), [I4, at(r=PI)]
    if mov is not None: al, lv = al.move(mov), lv.move(mov)
    return O.add(modelos, nome, al, lv, vezes, **{**dict(gaiola=.005), **q})


def lamina(O, modelos, nome, S, Lu, Lv, mu, mv, vezes=None, k=70, ang=75, **q):
    """A sheet S(u, v) → points (u, v 0..1), both of its faces told by whoever closes it."""
    def um(a, b): U, V = np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1), indexing='ij'); return f.grade(S(U, V), uv=np.stack([U * Lu, V * Lv], -1))
    lv = um(mu, mv); return O.add(modelos, nome, um(k, k), f.fecha_normais(f.Malha(lv.V, lv.tri(), uv=lv.uv), ang), vezes, **{**dict(gaiola=.005), **q})


def vaga(k, x0, y0, u, h):
    """One crest of a breaking wave."""
    return np.concatenate([curva([(0, 0), (.22, .10), (.40, .40), (.52, .78), (.74, .99), (.95, .84), (.97, .60), (.84, .47), (.72, .56), (.735, .68), (.80, .69)], 5), curva([(.80, .69), (.845, .62), (.875, .70), (.82, .82), (.70, .78), (.645, .52), (.74, .22), (1.0, .02)], 5)]) * [u, h] + [x0 + k * u, y0]


def mar(F, y0, h, n, fundo=AZUL, linha=CAL2, dois=CEU):
    """A band of waves breaking one after another, a lighter swell inside each."""
    u = F.w / n; F.pinta(F.faixa(y0, y0 + h), fundo, .97, .55); m = forma(F, *[np.concatenate([vaga(k, 0, y0 + .10 * h, u, h * .80), [((k + 1) * u, y0), (k * u, y0)]]) for k in range(-1, n + 1)]); F.poe(m, .0022, 'redondo', .10 * h, 'soma'); F.pinta(m, linha, .98, .5); q = forma(F, *[mo.poe(curva([(.10, .02), (.36, .22), (.52, .56), (.62, .40), (.80, .04)], 6, True) * [u, h * .7], k * u, y0 + .08 * h) for k in range(-1, n + 1)]); F.pinta(q, dois, 1, .5); return F


def nautilo(T, x, y, k, g=0., vira=False):
    """An argonaut under way: the ribbed shell, the eye, the three arms that curl."""
    with T.em(x, y, k, vira, g):
        for j, (a, b) in enumerate((((.50, .34), (.80, .70)), ((.56, .20), (1.02, .34)), ((.52, .04), (.92, -.08)))): L = np.concatenate([curva([(.30, .20 - .08 * j), a, b], 8), mo.espiral(b[0] + .02, b[1] - .10 if j < 2 else b[1] + .09, .10, .025, PI / 2 if j < 2 else -PI / 2, -1.2 if j < 2 else 1.2, 18)]); T.l(L, .085, PRETO); T.l(L, .050, '#d98a6a')
        s = curva([(.36, .02), (.30, .34), (.02, .52), (-.32, .40), (-.50, .06), (-.38, -.30), (-.04, -.44), (.26, -.30)], 8, True); T.f(s, CEU, True, .045)
        with T.corte(s):
            for a in np.linspace(.2, PI + 1.5, 9): T.l(curva([(-.02 + .12 * math.cos(a), .02 + .10 * math.sin(a)), (-.05 + .34 * math.cos(a + .18), .02 + .32 * math.sin(a + .18)), (-.05 + .62 * math.cos(a + .22), .60 * math.sin(a + .22))], 6), [.02, .05, .06], CAL2)
        T.d(.20, .10, .135, CAL2, True, .035); T.d(.215, .10, .055, PRETO, None)


# ---- the wheel and the hand ----
def lembra(nome, fn):
    """A sculpture that takes minutes, kept beside the drafts: made again only when its file is taken away."""
    import pickle; q = A.em(nome + '.malha')
    if os.path.exists(q): return pickle.load(open(q, 'rb'))
    r = fn(); pickle.dump(r, open(q, 'wb'), protocol=5); return r


def torcido(k, *pts, n=1): return [('p', a, b) for a, b in f.suave(pts, (len(pts) - 1) * n * k + 1)[1:]]   # (a line through these, as the thumb draws it)


def pote(fn, h): return f.perfil(*fn(8), h=h)[0], f.perfil(*fn(1), h=h)[1]   # (the high one finely curved, the light one through the same points)


def marcos(PC):
    """How far along its line each corner of a pot lies, metres."""
    P, C = PC; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); j, r = 0, []
    for c in C: j += int(np.argmin(np.hypot(*(P[j:] - c).T))); r.append(s[j])
    return np.array(r + [s[-1]])


def meio(m):
    """The half of a turned thing where x > 0, its picture unbroken, what the painter knows of each point kept; the other half is it, turned round."""
    T_ = m.tri(); return f.Malha(m.V, T_[m.V[T_][..., 0].mean(1) > 0], m.A, uv=m.uv, N=m.N)


def volta(O, modelos, nome, PC, seg, longe, vezes=None, k=200, feitio=None, rel=None, s0=0., quina=60, sl=0, metade=False, gira=0., **q):
    """A thing thrown on the wheel: PC its line (fine, few); longe: which corners of the few the far one keeps, at every second step round; feitio(V): what the hand
    did to it after. It is cut into islands only at the sharp corners the far one keeps too (no far face reads across two of them); round, everywhere else. The
    painter knows of each point how far along the line it lies (s). gira: where round it the picture is sewn (0: in front; PI: behind)."""
    from scipy.spatial import cKDTree; P, C = PC; n = len(C) - 1; longe = list(longe); al = f.torno(P, k, lambda U, V, a, y: ((rel(V + s0, a) if rel else V * 0), dict(s=V + s0, y=y, cx=np.sin(a + gira), cz=np.cos(a + gira)))); al = al.move(at(r=gira)) if gira else al; t_ = f.nrm(np.diff(C, axis=0)); vira = np.degrees(np.arccos(np.clip((t_[:-1] * t_[1:]).sum(1), -1, 1)))
    ct = [0] + [i for i in range(1, n) if vira[i - 1] > quina and i in longe] + [n]; S = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
    def corpo(idx, m_):
        r = []
        for j, (a, b) in enumerate(zip(ct, ct[1:])):
            J = [i for i in idx if a <= i <= b]
            if len(J) > 1: g = f.torno_leve(C[J], m_, quina=181); g = g.move(at(r=gira)) if gira else g; an = g.uv[:, 0] / C[J][:, 0].max(); g.uv = np.stack([an * C[a:b + 1, 0].max(), g.uv[:, 1] + S[a] + .004 * j], 1); r.append((j, meio(g) if metade else g, an if not metade else None))
        return r
    lv, lo = corpo(range(n + 1), seg), corpo(longe, sl or seg // 2); al = meio(al) if metade else al
    for j, g, _ in lo:      # (each far point takes the uv of the light one's at its place, on its own side of the seam)
        w = next(x for i, x, _ in lv if i == j); g.uv = w.uv[cKDTree(np.c_[w.V, w.uv[:, 0] * .01]).query(np.c_[g.V, g.uv[:, 0] * .01])[1]]
    def polo(m): m.V = m.V * np.where(np.hypot(m.V[:, 0], m.V[:, 2])[:, None] < .00086, [.1, 1, .1], 1); return m      # (all but closed at the axis: no pinhole in the middle of a cup)
    fecha = lambda l: f.junta(*[polo(f.fecha_normais(f.Malha(feitio(g.V) if feitio else g.V, g.tri(), uv=g.uv), 181)) for _, g, _ in l])
    if feitio: al.V = feitio(al.V); al.N = None
    return O.add(modelos, nome, al, fecha(lv), vezes, **{**dict(gaiola=.004, longe=fecha(lo)), **q})


def asa(O, modelos, nome, C, r, lado=8, n=8, achata=.5, vezes=None, k=100, sulco=.25, lc=None, cola=None, **q):
    """A handle pulled of clay: a flat strap along C, a dent down its back; the far one of every second of its rings (lc: of these of its sides); cola: the pot's profile, on which its lower end is pressed, no edge of it standing off."""
    C = f.suave(np.asarray(C, float), k); e = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, np.size(r)), np.ravel(r)); up = v3(1, 0, 0); a = np.arange(48) * TAU / 48; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); al = f.varre(np.stack([np.cos(a), np.sin(a) * achata * (1 - sulco * np.exp(-(np.cos(a) / .34) ** 2))], 1), C, escala=e, up=up, tampas=False, A={'s': s})
    T_, N, B = f.quadros(C, up); b = np.arange(lado + 1) * TAU / lado; c = np.stack([np.cos(b), np.sin(b) * achata], 1); nn = f.nrm(np.stack([np.cos(b) * achata, np.sin(b)], 1)); i = np.round(np.linspace(0, k - 1, n + 1)).astype(int); kr = 1 / math.cos(PI / lado) ** .5
    P = C[i][:, None] + (N[i][:, None] * c[None, :, :1] + B[i][:, None] * c[None, :, 1:]) * e[i][:, None, None] * kr; No = N[i][:, None] * nn[None, :, :1] + B[i][:, None] * nn[None, :, 1:]; U, V = np.meshgrid(s[i], b * e.max(), indexing='ij'); uv = np.stack([U, V], -1)
    if cola is not None:
        po = np.asarray(cola[0]); po = po[:int(po[:, 1].argmax()) + 1]; sg = np.sign(C[-1, 2])
        def aperta(V, w): V[..., 2] += w * (sg * (np.sqrt(np.maximum(np.interp(V[..., 1], po[:, 1], po[:, 0]) ** 2 - V[..., 0] ** 2, 0)) - .0016) - V[..., 2])
        w = f.passo(s[-1] - .026, s[-1], s); aperta(P, w[i][:, None]); aperta(al.V, np.repeat(w, 48))
    def g(li, co): m = f.grade(P[np.ix_(li, co)], uv=uv[np.ix_(li, co)]); m.F = m.tri(); m.N = No[np.ix_(li, co)].reshape(-1, 3); t_ = m.F[0]; m.F = m.F[:, ::-1] if np.cross(m.V[t_[1]] - m.V[t_[0]], m.V[t_[2]] - m.V[t_[0]]) @ m.N[t_].sum(0) < 0 else m.F; return m
    lv = g(np.arange(n + 1), np.arange(lado + 1)); lo = g(np.arange(0, n + 1, 2), np.array(lc) if lc else np.arange(0, lado + 1, 2))
    if al.normais()[48 * (k // 2)] @ (al.V[48 * (k // 2)] - C[k // 2]) < 0: al.F = al.tri()[:, ::-1]; al.N = None
    return O.add(modelos, nome, al, lv, vezes, **{**dict(gaiola=.004, longe=lo), **q})


def da_mao(fase, oval=.012, onda_=.0005, y0=.0, y1=.07):
    """What hands do to a pot off the wheel: never quite round, its lip never quite level."""
    def g(V): a = np.arctan2(V[:, 0], V[:, 2]); q = f.passo(y0, y1, V[:, 1]); k = 1 + oval * q * np.cos(2 * a + fase); return np.stack([V[:, 0] * k, V[:, 1] + q * onda_ * (np.sin(2 * a + fase * 2) + .5 * np.sin(3 * a + fase)), V[:, 2] * k], 1)
    return g


def dedos(passo_, alto, sem=1, liso=0.):
    """The furrow the fingers leave as the wheel turns: one thread that climbs, deeper here and there."""
    def g(s, a): return alto * np.sin(TAU * s / passo_ + a) * (.55 + .45 * np.sin(s * 71 + sem) * np.sin(2 * a + sem * 2.1 + s * 30)) * (s > liso)
    return g


# ---- the joiner's and the plasterer's bench ----
def dobra(C, up=(0, 0, 1), ex=1., ez=1., k=500):
    """A thing turned straight, bent along a line: its height becomes the way along C, its front (+z) the side that looks to up; ex, ez: flattened."""
    C = f.suave(np.asarray(C, float), k); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); T_, N, B = f.quadros(C, v3(*up))
    def g(V): i = np.interp(V[:, 1], s, np.arange(k)); l = np.minimum(i.astype(int), k - 2); e = (i - l)[:, None]; q = lambda M_: M_[l] * (1 - e) + M_[l + 1] * e; return q(C) + q(B) * V[:, :1] * ex + q(N) * V[:, 2:3] * ez + q(T_) * (np.maximum(V[:, 1] - s[-1], 0) + np.minimum(V[:, 1], 0))[:, None]
    g.L = s[-1]; return g


def caixa_corte(w, h, d, r=0., faces='XYZ', cx=True, cz=False, folga=.004):
    """The light half (cx) or quarter (cx and cz) of a box that its mirror images make whole: no bevel, no face, where they meet."""
    out, u0 = [], 0; D = np.array([w, h, d]) / 2; meio_ = (cx, False, cz)
    for q in faces:
        ax = 'xyz'.index(q.lower()); sg = 1 if q.isupper() else -1; n = np.zeros(3); n[ax] = sg; a, b = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]; ua, ub = np.eye(3)[a], np.eye(3)[b]
        ei = lambda k: ([0., D[k] - r, D[k]] if r else [0., D[k]]) if meio_[k] else ([-D[k], -D[k] + r, D[k] - r, D[k]] if r else [-D[k], D[k]]); X, Y = np.meshgrid(ei(a), ei(b), indexing='ij'); P = n * D[ax] + X[..., None] * ua + Y[..., None] * ub; N = np.broadcast_to(n, P.shape).copy()
        if r: rx, ry = (np.abs(X) > D[a] - 1e-9).astype(float), (np.abs(Y) > D[b] - 1e-9).astype(float); k = r * (1 - 1 / math.sqrt(2)); P = P - n * (np.maximum(rx, ry) * k)[..., None] - ua * (np.sign(X) * rx * k)[..., None] - ub * (np.sign(Y) * ry * k)[..., None]; N = f.nrm(N + ua * (np.sign(X) * rx)[..., None] + ub * (np.sign(Y) * ry)[..., None])
        g = f.grade(P, uv=np.stack([X - X.min() + u0, Y + D[b]], -1)); g.N = N.reshape(-1, 3); T_ = g.tri(); fora = np.einsum('ij,j->i', np.cross(g.V[T_[:, 1]] - g.V[T_[:, 0]], g.V[T_[:, 2]] - g.V[T_[:, 0]]), n); g.F = np.where(fora[:, None] < 0, T_[:, ::-1], T_); out.append(g); u0 += np.ptp(X) + folga
    return f.junta(*out)


def corte(O, modelos, nome, w, h, d, y, z=0., cz=False, r=.005, biz=.004, faces='XYZ', passo=.006, **q):
    """A box made of its half and the mirror (cz: of its quarter and three of them): twice, four times as sharp a drawing for the same picture."""
    M_ = at(0, y, z); vz = [I4, EX] if not cz else [I4, EX, EZ, EX @ EZ]; al = f.caixa_alta(w, h, d, r, passo, None, 420).move(M_); lv, lo = (caixa_corte(w, h, d, b, faces, True, cz).move(M_) for b in (biz, 0.)); return O.add(modelos, nome, al, lv, vz, **{**dict(longe=lo), **q})


def laca(T, cor, *nomes, eixo=1, rug=.40, sem=1, sob='#7d5230', gasto=.32, onde=None, k=1., grao=1.):
    """Paint on wood: the grain tells through it, the brush went along the piece (eixo: its axis; None: a turned thing's own), and what the hands find is rubbed to the wood."""
    m = T.de(*nomes); m = m if onde is None else m & (onde > .5)
    if not m.any(): return T
    G = T.P[m] if eixo is not None else np.stack([T.m['cx'][m] * F32(.018), T.m['y'][m], T.m['cz'][m] * F32(.018)], -1).astype(F32); ax = tuple(float(i == (1 if eixo is None else eixo)) for i in range(3)); v, v2 = t.ruido(G, .0062, sem, 2, estica=(ax, 24)), t.ruido(G, .030, sem + 4, 3, estica=(ax, 6)); e = f.passo(.50, .72, T.aresta[m] * .75 + (t.ruido(G, .014, sem + 7, 3) - .5) * 1.0 + .10) * gasto
    c = lin_(cor) * (1 + (v - .5) * .34 * k + (v2 - .5) * .44 * k)[:, None]; w = lin_(sob) * (1 + (v - .5) * .7)[:, None]; T.cor[m] = (c * (1 - e[:, None]) + w * e[:, None]).astype(F32); T.rug[m] = rug + (v - .5) * .16 + (v2 - .5) * .10 + e * .22; T.met[m] = 0; T.alt[m] = (v - .5) * F32(.00075) * grao - e * F32(.0002); return T


def tinge(T, cor, m, rug=.42, alto=.00012, sem=3):
    """One colour laid by hand where m says (0..1): the brush in it, its edge a hair thick."""
    n = t.ruido(T.PP[..., :3], .016, sem, 3, 1.); c = np.clip(lin_(cor)[None, None] * (1 + (n - .5) * .26)[..., None], 0, 1).astype(F32); return T.poe((c, rug + (n - .5) * .10, F32(0), T.alt + F32(alto)), m)


def doura(T, m, rug=.27): return T.poe(t.ouro(T, lin_('#e6b04c'), rug), m)


def fx(T, x, a, b): d = T.dens; return np.clip((x - a) * d + .5, 0, 1) * np.clip((b - x) * d + .5, 0, 1)   # (a band a..b of x, metres, its edges one point wide)


def cordao(s, a, s0, s1, n, alto, sg=1): q = np.clip((s - s0) / (s1 - s0), 0, 1); return alto * np.abs(np.sin(a * n / 2 + sg * q * 2.4)) * ((s > s0) & (s < s1))   # (a cord twisted round a bead, as relief)


def tecido(F, p, des, cores, alto=.0008, seed=0, fio='#ffffff', sarja=1, rug=.90):
    """A woven thing: every thread a round of its own, over and under; des(i, j, nx, ny) → which of the colours shows there: the drawing is of the weave, stepped by its threads, never printed on it."""
    X = (np.arange(F.nx) + .5) / F.px; Y = (F.ny - np.arange(F.ny) - .5) / F.py; nx, ny = max(1, round(F.w / p)), max(1, round(F.h / p)); a, b = np.meshgrid(X / F.w * nx, Y / F.h * ny); r = np.random.default_rng(seed + 5); tre = lambda n, L, z: nd.zoom(r.standard_normal((n, 8)).astype(F32), (1, L / 8), order=1)
    a = a + .10 * np.sin(b * .7 + np.floor(a) * 1.7); b = b + .10 * np.sin(a * .6 + np.floor(b) * 2.3); i, j = np.floor(a).astype(int), np.floor(b).astype(int); fa, fb = a - i - .5, b - j - .5; cima = np.mod(i + j, sarja * 2) < sarja; u, w_ = np.where(cima, fa, fb), np.where(cima, fb, fa); h = np.sqrt(np.clip(1 - (1.9 * u) ** 2, 0, 1)) * (.55 + .45 * np.cos(PI * w_))
    d = des(np.clip(i, 0, nx - 1), np.clip(j, 0, ny - 1), nx, ny).astype(int); pal = np.stack([lin_(c) for c in cores]).astype(F32); n = np.where(cima, i * 7 + 3, j * 13 + 5) + seed; k = np.mod(np.sin(n * 12.9898) * 43758.5453, 1); f_ = .5 + .5 * np.sin((w_ + u * .9) * TAU * 1.5); F.c = np.clip(pal[np.clip(d, 0, len(cores) - 1)] * ((.80 + .30 * k) * (.46 + .54 * h) * (.92 + .10 * f_))[..., None], 0, .8).astype(F32); F.z = (h * alto).astype(F32); F.r = np.full_like(F.z, rug); F.m = np.zeros_like(F.z); return F


def tubo(O, modelos, nome, C, r, lado=10, n=8, vezes=None, k=90, up=None, achata=1.0, capa=True, **q):
    """A rod along C (r a number or one a point), its uv metres along and round; longe=(rings, sides[, metres]): what the far level keeps of it."""
    C = np.asarray(C, float); C = f.suave(C, k) if len(C) > 2 else f.reparte(C, k); e = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, np.size(r)), np.ravel(r)); up = v3(*(up or (0, 0, 1))); al = f.varre(f.redonda(40, 1, achata), C, escala=e, up=up); i = np.round(np.linspace(0, k - 1, n + 1)).astype(int); R0 = e.max(); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); T_, N, B = (x[i] for x in f.quadros(C, up)); s_ = np.concatenate([f.redonda(lado, 1, achata), [[1, 0]]])
    Q = C[i][:, None] + (N[:, None] * s_[None, :, :1] + B[:, None] * s_[None, :, 1:]) * (e[i][:, None, None] + .0004); Ug, Vg = np.meshgrid(i / (k - 1) * L, np.arange(lado + 1) / lado * TAU * R0, indexing='ij'); lv = f.grade(Q, uv=np.stack([Ug, Vg], -1), vira=True); caps = []
    for j, sg in ((0, -1), (-1, 1)) if capa else ():
        c_ = f.Malha(np.concatenate([Q[j, :-1], C[i][[j]]]), [[a, (a + 1) % lado, lado] for a in range(lado)], uv=np.concatenate([s_[:-1] * e[i][j], [[0, 0]]]) + [L + 2 * R0 + (3 * R0 if j else 0), R0]); c_.F = c_.F[:, ::-1] if c_.normais()[-1] @ T_[j] * sg < 0 else c_.F; caps.append(c_)
    m0 = (lado + 1) * (n // 2); lv.F = lv.F[:, ::-1] if lv.normais()[m0] @ (lv.V[m0] - C[i][n // 2]) < 0 else lv.F
    if al.normais()[40 * (k // 2)] @ (al.V[40 * (k // 2)] - C[k // 2]) < 0: al.F = al.tri()[:, ::-1]
    if isinstance(q.get('longe'), tuple):                                     # (the far one by hand — a decimated rod draws back from what holds it, and there the leg is thinner —: some of its rings, some of its sides, how much further its ends go; a thread: one side alone, seen from both)
        a_, l_, vai = (*q['longe'], 0.)[:3]; g = np.ix_(a_, l_); Qf = Q[g]; Qf[0] -= T_[a_[0]] * vai; Qf[-1] += T_[a_[-1]] * vai; lo = f.grade(Qf, uv=np.stack([Ug, Vg], -1)[g]); F = lo.tri(); a, b, c = lo.V[F[0]]; F = F if np.cross(b - a, c - a) @ ((a + b + c) / 3 - C[i][a_[0]]) > 0 else F[:, ::-1]
        q['longe'] = f.Malha(lo.V, np.concatenate([F, F[:, ::-1]]) if len(l_) == 2 else F, uv=lo.uv)
    return O.add(modelos, nome, al, f.fecha_normais(f.junta(lv, *caps), 60), vezes, **{**dict(gaiola=.005), **q})
# ============================== THE POTTERY, AND THE BULL'S HEAD ==============================
# (the lines of the pots: the outside from the foot up, the lip, the inside down)
TACA = pote(lambda k: [('p', .0008, 0), ('p', .0400, 0), ('p', .0425, .0030), *torcido(k, (.0425, .0030), (.0300, .0090), (.0150, .0200), (.0092, .0380), (.0088, .0540), (.0115, .0680)), *torcido(k, (.0115, .0680), (.0300, .0780), (.0560, .1000), (.0730, .1290), (.0840, .1800)), ('p', .0815, .1808), *torcido(k, (.0815, .1808), (.0700, .1290), (.0500, .1010), (.0250, .0840)), ('p', .0008, .0800)], .0009)
COPO = pote(lambda k: [('p', .0008, 0), ('p', .0186, 0), ('p', .0195, .0014), *torcido(k, (.0195, .0014), (.0255, .0180), (.0340, .0420), (.0440, .0690)), ('p', .0430, .0702), *torcido(k, (.0430, .0702), (.0325, .0440), (.0236, .0200), (.0150, .0088)), ('p', .0008, .0072)], .0006)
JARRA = pote(lambda k: [('p', .0008, 0), ('p', .0420, 0), ('p', .0432, .0040), *torcido(k, (.0432, .0040), (.0660, .0500), (.0835, .0970), (.0890, .1240), (.0872, .1480), (.0740, .1715), (.0540, .1885), (.0360, .1975), (.0288, .2090)), *torcido(k, (.0288, .2090), (.0286, .2235), (.0330, .2420)), ('p', .0308, .2432), *torcido(k, (.0308, .2432), (.0262, .2060)), ('p', .0008, .2000)], .0010)
PRATO = pote(lambda k: [('p', .0008, 0), ('p', .0520, 0), ('p', .0540, .0050), *torcido(k, (.0540, .0050), (.0900, .0125), (.1190, .0245), (.1300, .0335)), ('p', .1270, .0350), *torcido(k, (.1270, .0350), (.1130, .0265), (.0880, .0165), (.0600, .0125)), ('p', .0008, .0115)], .0011)


def bico(V):
    """The jug's mouth drawn up into a beak while the clay is soft: the lip runs up and forward, its sides pinched, the tip blunt."""
    x, y, z = V.T; q = f.passo(.206, .243, y); r = np.hypot(x, z); a = np.arctan2(x, z); a = a - .42 * np.sin(a) * q; c = (1 + np.cos(a)) / 2; e = q * c ** 2.4; return np.stack([r * np.sin(a) * (1 - .30 * e + .05 * q * (1 - c)), y + e * .052 - q * (1 - c) ** 2 * .005, r * np.cos(a) + e * .036], 1)
ER = .43; CAB_ = mat(rot_x(.30), (0, 0, 0)) @ np.diag([1.20, 1.06, .84, 1.]); YB = -.330     # (the bull: metres a unit; how its head sits on the neck; where the neck is cut)


def _touro():
    """The bull's head on its neck: broad in the brow and in the muzzle, the dewlap under it; carved in a dark stone."""
    import classico_b as cb; u, tira = cb.u, f.tira; H = [u(f.Movido(cb._cabeca(), CAB_), .004)]; H += [u(f.RoundCone((0, -.070, .010), (0, -.360, -.030), .098, .124), .070), u(f.Tubo([(0, -.130, .175), (0, -.200, .125), (0, -.300, .092)], [.030, .036, .026]), .055)]
    H += [u(f.Ellipsoid(v3(0, .040, .020), (.074, .050, .066), np.eye(3)), .030)]   # (the tuft of the poll)
    for s in S2:
        for j, (y, z) in enumerate(((-.140, .070), (-.205, .050), (-.268, .040))): H.append(tira(f.Tubo(f.na_pele([q for q in H if q.op == 'u'], [(.045 * s, y - .030, z + .075), (.085 * s, y, z + .020), (.110 * s, y + .035, z - .050)]), [.0010, .0050, .0012]), .012))   # (the folds of the neck)
    H.append(f.corta(f.Plane(v3(0, YB, 0), v3(0, -1, 0), ((-.6, -.8, -.6), (.6, .6, .8))), .003)); return H


def _barro(tam):
    O = Obra(); ta, co, pi, ja, rh, pr = 'taca', 'copinho', 'pilha-copinhos', 'jarra', 'rhyton', 'prato'
    volta(O, ta, 'taca-c', TACA, 20, [2, 4, 7, 9, 10, 11, 14, 16], feitio=da_mao(.7, .008, .0005, .07, .18), rel=dedos(.0066, .00016, 2, .11), peso=1.12, gira=PI / 2); asa(O, ta, 'taca-a', [(0, .1700, .0808), (0, .1785, .0960), (0, .1660, .1130), (0, .1400, .1095), (0, .1195, .0900), (0, .1130, .0672)], [.0085, .0078, .0070, .0070, .0078, .0095], 6, 10, .50, [at(r=s * PI / 2) for s in S2], lc=[0, 1, 3, 4, 6], cola=TACA, peso=.9)
    # the cone, and five of them one in the other: the lowest seen from without, the rims of three, the last one whole (each leans a little; half a millimetre, measured, parts every one from the next: none comes through another's wall)
    fc = da_mao(.4, .014, .0005); fio_ = dedos(.0050, .00034, 1, .025); fu = lambda s, a: fio_(s, a) - .0009 * sum(np.exp(-((np.angle(np.exp(1j * (a - q))) / .34) ** 2) - ((s - .0265) / .0050) ** 2) for q in (.5, 2.1, 3.9)); volta(O, {co: [I4], pi: [at(-.0006, .0514, 0, 1.9, .013, -.004)]}, 'copo-c', COPO, 22, [2, 4, 5, 8, 10], feitio=fc, rel=fu, peso=1.15, sombra_de=co, gira=PI)
    P, C = COPO; na = lambda i, l, r: l + int(np.argmin(np.hypot(*(P[l:r] - C[i]).T))); nl = na(5, 0, len(P)); S_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); b0, b1 = int(np.argmin(np.abs(P[:nl + 1, 1] - .0405))), nl + 2 + int(np.argmin(np.abs(P[nl + 2:, 1] - .0485))); i0 = na(2, 0, nl); fim = lambda r: np.array([[r, C[5, 1] - math.sqrt(((P[b1] - C[5]) ** 2).sum() - (C[5, 0] - r) ** 2)]])     # (the inner side of a rim ends in the wall of the next cone: no gap to look through)
    y_ = P[b0, 1] - .0045; k_ = np.interp(y_, P[:nl + 1, 1], P[:nl + 1, 0]) / P[b0, 0]; ed = P[b0, 1] + 1e-5; desce = lambda V: np.where(V[:, 1:2] < ed, V * [k_, 1, k_] - [0, .0045, 0], V); estica = lambda y, k: at(0, y) @ np.diag([1, k, 1, 1]) @ at(0, -y)     # (its band goes down behind the rim below; the uppermost a little longer, for its end to stay within the wall of the last cone)
    volta(O, pi, 'copo-f', (P[i0:b1 + 1], np.concatenate([C[2:6], fim(.0299)])), 22, [0, 3, 4], feitio=fc, rel=fu, s0=S_[i0], peso=.8); volta(O, pi, 'aro', (P[b0:b1 + 1], np.concatenate([P[b0][None], C[5:6], fim(.0299)])), 22, [0, 1, 2], [at(.0002, .0130, .0002, 1.3, .013, .010), at(.0001, .0267, .0006, 3.4, .009, .001), at(-.0004, .0392, .0001, 5.5, .006, .003) @ estica(.069, 1.25)], feitio=lambda V: fc(desce(V)), rel=fu, s0=S_[b0], peso=.8)
    # the jug with the beak
    volta(O, ja, 'jarra-c', JARRA, 22, [2, 4, 6, 8, 10, 12, 14, 15], feitio=bico, rel=dedos(.0080, .00020, 3, .05), gaiola=.005, peso=1.12, k=240, gira=PI); asa(O, ja, 'jarra-a', [(0, .2350, -.0312), (0, .2600, -.0430), (0, .2690, -.0680), (0, .2480, -.0980), (0, .2050, -.1130), (0, .1680, -.1040), (0, .1420, -.0830)], [.0105, .0092, .0082, .0080, .0080, .0088, .0115], 8, 12, .52, cola=JARRA, peso=1.0)
    PB = f.perfil(('p', .0080, 0), ('p', .0058, .0036), ('p', .0008, .0048), h=.0006); torneado(O, ja, 'jarra-b', PB, 6, [at(s * .0090, .2392, -.0325, 0, -.9, 0) for s in S2], k=40, longe='nada', peso=.7)
    # the bull's head on its gilt foot, horns and ears apart
    def cabeca(): g = f.barro(_touro(), .0034, it=3, pad=.03); g.V = (g.V - [0, YB, 0]) * ER; pes = lambda V: 1 - .55 * np.clip(f.passo(.095, .135, V[:, 2]) + f.passo(.055, .030, np.linalg.norm(np.abs(V) - [.043, .149, .055], axis=1)), 0, 1); return g, f.fecha_normais(f.leve_de(g, 470, .0034 * ER * 1.5, peso=pes), 75)
    g, lg = lembra('touro', cabeca); O.add(rh, 'touro', g, lg, gaiola=.007, peso=1.45)
    M_ = lambda q: tuple(((CAB_ @ np.append(np.asarray(q, float), 1))[:3] - [0, YB, 0]) * ER); ch = [(.045, .026, .012), (.100, .052, .004), (.142, .110, .022), (.146, .180, .064), (.120, .240, .098)]
    for s, n in ((1, 'chifre'), (-1, 'chifre-e')): asa(O, rh, n, [M_((x * s, y, z)) for x, y, z in ch], np.array([.034, .031, .025, .016, .0035]) * ER, 6, 6, 1.0, sulco=0, peso=1.0); asa(O, rh, 'orelha' + n[6:], [M_((x * s, y, z)) for x, y, z in ((.072, -.016, -.010), (.112, -.018, -.004), (.160, -.026, .006), (.205, -.040, .014))], np.array([.018, .036, .030, .004]) * ER, 6, 4, .36, sulco=.55, k=50, lc=[0, 1, 3, 4, 6], peso=.8)
    PA = f.perfil(('p', .0440, 0), ('p', .0592, 0), ('p', .0560, .0095), ('p', .0545, .0155), ('p', .0490, .0168), h=.0007); torneado(O, rh, 'pe-touro', PA, 20, k=160, peso=.9)
    volta(O, pr, 'prato-c', PRATO, 36, [2, 5, 6, 8, 10], feitio=da_mao(1.1, .004, .0006, .01, .034), rel=dedos(.0075, .00018, 4, .06), peso=.95, k=240); return O.grava(tam, mascaras=('s',))


# ------------------------------ the slip and the brush ------------------------------
def barro_cru(F, sem=1):
    """The skin of a fired pot: the clay never one tone — the flame's side warmer —, specks of what was in it, the sheen of the pebble that rubbed it."""
    Y, X = np.mgrid[0:F.ny, 0:F.nx].astype(F32); G = np.stack([X / F.px, Y / F.py, np.zeros_like(X)], -1); a, b, c = t.ruido(G, .09, sem, 3), t.ruido(G, .012, sem + 1, 2, estica=((1, 0, 0), 6)), t.ruido(G, .0028, sem + 2, 1); F.c *= (1 + (a - .5) * .22 + (b - .5) * .10)[..., None] * (1 + (a - .5)[..., None] * F32([.10, 0, -.16])); F.c *= (1 - .30 * f.passo(.78, .86, c))[..., None]; F.r += (b - .5) * .10; return F


def d_faixas(PC, R, dens, bandas, cor=OSSO, sem=1, asp=.42):
    """The bands of a pot, by how far along its line: (from, to, colour), laid while it turned — each a hair thicker where the brush came round."""
    S = marcos(PC)[-1]; w = TAU * R; F = folha(w, S, dens * 1.3, cor, True, 120 + sem, asp); barro_cru(F, sem); T = Tela(F, CASTANHO, .0012); r = np.random.default_rng(sem); x = np.linspace(-.02, w + .02, 90)
    for a, b, c in bandas:
        e = np.clip((b - a) * .12, .0002, .0007); j = lambda: e * (np.sin(x / w * TAU * 2 + r.uniform(0, 6)) + .6 * np.sin(x / w * TAU * 5 + r.uniform(0, 6))); T.f(np.vstack([np.stack([x, a + j()], 1), np.stack([x, b + j()], 1)[::-1]]), c, None)
    T.assenta(vario=.16, treme=.0003, grosso=.00018, cobre=.97, seed=sem); return velha(F, k=.05)


def lirio_pote(T, x, y, k, g=0., cor=CASTANHO, est=VERM, claro=CAL2):
    """A lily in three touches of the brush: two petals thrown back in rolls, the heart between, the stamens with their heads."""
    with T.em(x, y, k, False, g):
        for s in S2: T.l(curva([(0, .02), (s * .10, .34), (s * .30, .62), (s * .56, .68), (s * .70, .52), (s * .60, .37), (s * .47, .46)], 10), [.10, .24, .30, .26, .20, .16, .10], cor)
        for q in (-.24, 0, .24): T.l(curva([(0, .40), (q * .7, .72), (q * 1.25, 1.02 - abs(q) * .4)], 6), [.05, .035], cor); T.d(q * 1.3, 1.06 - abs(q) * .4, .075, est, None)
        T.f(curva([(0, 0), (-.13, .30), (-.11, .58), (0, .80), (.11, .58), (.13, .30)], 8, True), cor, None); T.l(curva([(0, .14), (0, .62)], 5), [.02, .06, .015], claro)


def junco(T, x, y, H, vento, cor, n=5, sem=0, flor=None, claro=OSSO):
    """A clump of reeds the wind bends: long blades from one root, each with the light line of its fold; between them a stem in flower."""
    r = np.random.default_rng(sem); a = np.linspace(-1, 1, n)
    if flor:
        for q in ((-.10, .14) if n > 4 else (.05,)):
            L = H * r.uniform(1.02, 1.16); P = curva([(x, y), (x + (q * .3 + vento * .12) * H, y + L * .5), (x + (q + vento * .50) * H, y + L)], 16); T.l(P, [.0021, .0014], cor); d = P[-1] - P[-4]; g = atan2_(d)
            for e in np.linspace(-1.0, 1.0, 7): c = P[-1] + np.array([math.cos(g + e), math.sin(g + e)]) * H * .105; T.l(np.stack([P[-1], c]), [.0010, .0020], cor); T.d(*c, .0023, flor, None)
    for i in np.argsort(-np.abs(a)):
        P, W = folha_doce(H * r.uniform(.80, 1.0) * (1 - .20 * abs(a[i])), H * .062, 0.0, 30); q = np.linspace(0, 1, 30); b = PI / 2 - (a[i] * .30 + vento * .10) - (a[i] * .55 + vento) * q ** 1.7 * 1.15; L = np.hypot(*np.diff(P, axis=0).T).sum(); P = np.stack([np.cumsum(np.cos(b)), np.cumsum(np.sin(b))], 1) * L / 30 + [x + a[i] * H * .05, y]; T.f(fita(P, W * 1.0, (0, 0)), cor, None); T.l(P[4:-6], [.0011, .0013, .0004], claro)
atan2_ = lambda d: math.atan2(d[1], d[0])


def d_taca(lado, dens):
    """One side of the tall cup, laid on it undistorted (its middle at the middle of the sheet, up along the bowl): the octopus on one, the lilies on the other; weed under the handles of both."""
    S = marcos(TACA); h = S[11] - S[7]; w = .270; F = folha(w, h, dens * 1.4, OSSO, seed=121 + lado, asp=.42); barro_cru(F, 5 + lado); T = Tela(F, CASTANHO, .0010); m = w / 2
    if lado == 0:
        for s in S2: erva_pote(T, m + s * .104, .050, .058, PI / 2 - s * .15, 3 + s); T.d(m + s * .034, .024, .0032, VERM, None); T.d(m + s * .021, .017, .0026, VERM, None); concha_(T, m + s * .066, .117, .0085, s)
        polvo(T, F, m, .0815, .0600, CASTANHO, '#f0dfba', 2); T.d(m, .0205, .0042, VERM, None)
    else:
        for s in S2: erva_pote(T, m + s * .104, .050, .058, PI / 2 - s * .15, 5 + s)
        for x, L, g in ((0, .070, 0), (-.027, .056, .34), (.027, .056, -.34), (-.050, .034, .72), (.050, .034, -.72)):
            P = curva([(m + x * .10, .012), (m + x * .55, .012 + L * .55), (m + x * 1.25, .012 + L)], 14); T.l(P, [.0030, .0020], CASTANHO); lirio_pote(T, *P[-1], .0345 if abs(x) < .04 else .0265, g, CASTANHO, VERM)
        for s in S2:
            for a, L in ((.42, .062), (.85, .050), (1.25, .034)): P, W = folha_doce(L, .0070, s * a, 26); P = P + [m + s * .003, .010]; T.f(fita(P, W, (0, 0)), VERM if a == .85 else CASTANHO, None); T.l(P[4:-5], [.0009, .0010, .0004], OSSO)
    T.assenta(vario=.18, treme=.0005, grosso=.0002, cobre=.965, seed=2 + lado); return velha(F, k=.05)


def erva_pote(T, x, y, H, a, sem=0):
    r = np.random.default_rng(sem); n = 34; q = np.linspace(0, 1, n); s0 = 1 if sem % 2 else -1; an = a + .45 * s0 * np.sin(q * 4.2 + .3); P = np.stack([x + np.cumsum(np.cos(an)) * H / n, y + np.cumsum(np.sin(an)) * H / n], 1); T.l(P, [.0022, .0012], VERM)
    for i in range(4, n, 5):
        for e in S2: b = an[i] + e * .75; L = H * (.26 - .13 * q[i]); T.l(curva([P[i], P[i] + np.array([math.cos(b), math.sin(b)]) * L * .55, P[i] + np.array([math.cos(b - e * .5), math.sin(b - e * .5)]) * L], 6), [.0012, .0034, .0008], VERM)


def concha_(T, x, y, R, s=1):
    """A little whelk: one roll that opens, and its point."""
    T.l(mo.espiral(x, y, R, R * .16, 0 if s > 0 else PI, 1.6 * s, 40), [R * .42, R * .18], CASTANHO); T.l(curva([(x + s * R, y), (x + s * R * 1.5, y - R * .8), (x + s * R * 1.1, y - R * 1.9)], 6), [R * .46, R * .10], CASTANHO)


def d_jarra(dens):
    """Reeds round the belly, clump beside clump, all of them bending the way of one wind; the running spiral on the shoulder."""
    S = marcos(JARRA); w = TAU * .089; h = S[9] - S[2]; F = folha(w, h, dens * 1.35, OSSO, True, 122, .42); barro_cru(F, 9); T = Tela(F, CASTANHO, .0011); n = 8; r = np.random.default_rng(5)
    for q in range(2):
        for i in range(-1, n + 1):
            j = i % n; x = (i + .5 * q) * w / n + ((j * 7) % 5 - 2) * .0022
            if q == 0: junco(T, x, .013, .108 + .010 * ((j * 5) % 3), .26, CASTANHO, 5, 31 + j, flor=VERM)
            else: junco(T, x, .013, .066 + .008 * ((j * 3) % 3), .32, VERM, 3, 51 + j)
    for i in range(-2, n + 2):      # (a bird between two clumps, here and there)
        if i % 4 == 1: andorinha_pote(T, (i + .52) * w / n, .136, .021, .25)
    y0, y1 = S[7] - S[2] + .007, S[9] - S[2] - .008; T.f([(-.02, y0), (w + .02, y0), (w + .02, y1), (-.02, y1)], CASTANHO, None); k = 15; H = (y1 - y0); [T.l(onda_pote(i * w / k, w / k, (y0 + y1) / 2, H * .30), .0029, OSSO) for i in range(-1, k + 1)]
    T.assenta(vario=.18, treme=.0006, grosso=.0002, cobre=.965, seed=4); fitas(F, (0, .0075, CASTANHO), (.0098, .0122, VERM), (y0 - .0060, y0 - .0034, VERM), (y1 + .0034, y1 + .0056, VERM)); return velha(F, k=.05)


def onda_pote(x, L, y, R):
    """One turn of the running spiral: out of one eye, over, into the next."""
    a = np.linspace(0, 1, 34); e1 = mo.espiral(x, y, R, R * .24, PI / 2, 1.30, 34)[::-1]; e2 = mo.espiral(x + L, y, R, R * .24, -PI / 2, 1.30, 34); m = curva([e1[-1], (x + L * .30, y + R * .66), (x + L * .5, y), (x + L * .70, y - R * .66), e2[0]], 8); return np.vstack([e1[:-1], m, e2[1:]])


def andorinha_pote(T, x, y, k, g=0.):
    """A swallow in the slip: a body, two sickle wings, the forked tail, a red throat."""
    with T.em(x, y, k, False, g):
        for s, L in ((1, 1.15), (-1, .95)): T.f(np.vstack([curva([(.18, 0), (.02, s * .42), (-.34, s * .82), (-.80, s * L)], 8), curva([(-.80, s * L), (-.30, s * .50), (-.18, 0)], 8)]), CASTANHO, None)
        T.f(curva([(.62, .0), (.44, .13), (.10, .15), (-.40, .06), (-.62, 0), (-.40, -.06), (.10, -.15), (.44, -.13)], 8, True), CASTANHO, None); [T.l(curva([(-.5, 0), (-.95, s * .10), (-1.45, s * .34)], 6), [.12, .02], CASTANHO) for s in S2]; T.f([(.60, .055), (.86, 0), (.60, -.055)], CASTANHO, None); T.d(.36, 0, .085, VERM, None)


def d_prato(dens):
    """The dish: a wide dark lip, the running spiral round the slope, in the middle a flower of the sea."""
    F = folha(.264, .264, dens * 1.3, OSSO, seed=123, asp=.42); barro_cru(F, 13); T = Tela(F, CASTANHO, .0014); a = np.linspace(0, TAU, 160, endpoint=False); m = .132; C_ = lambda r: np.stack([m + r * np.cos(a), m + r * np.sin(a)], 1); an = lambda r0, r1, c, c2=OSSO: (T.f(C_(r1), c, None), T.f(C_(r0), c2, None)); an(.1195, .1320, CASTANHO); an(.1140, .1165, VERM)
    n = 14; q = onda_pote(0, 1., 0, .30); ro, H = .0945, .0290
    an(.0800, .1100, CASTANHO)
    for i in range(n): b = (q[:, 0] + i) * TAU / n; rr = ro + q[:, 1] * H * 1.05; T.l(np.stack([m + rr * np.cos(b), m + rr * np.sin(b)], 1), .0044, OSSO)
    an(.0725, .0750, VERM); an(.0600, .0625, CASTANHO)
    for i in range(9): b = i * TAU / 9 + .2; T.f(poe_oval(m + math.cos(b) * .0335, m + math.sin(b) * .0335, .0185, .0088, b), CASTANHO, None); T.l(np.stack([[m + math.cos(b) * e, m + math.sin(b) * e] for e in (.024, .044)]), [.0014, .0022], OSSO); c = b + TAU / 18; T.d(m + math.cos(c) * .0480, m + math.sin(c) * .0480, .0032, VERM, None)
    T.d(m, m, .0125, VERM, None); T.d(m, m, .0085, OSSO, None); T.d(m, m, .0050, CASTANHO, None); T.assenta(vario=.18, treme=.0006, grosso=.0002, cobre=.965, seed=5); return velha(F, k=.05)


def engobe(T, m, nomes, cor=CASTANHO, sem=1):
    """The dark slip where a pot was dipped (m: a mask, 0..1): thick and glossy where it gathered, thin and redder where it ran."""
    k = T.de(*nomes).astype(F32) * m; n = t.ruido(T.P, .020, sem, 4, 1.); c = t.tinta_terra(T, cor, .36, .05, '#b98a5e', sem); c = (c[0] * (1 + (n - .5) * .55)[..., None] * (1 + (.5 - n)[..., None] * F32([.25, 0, -.1])), c[1] + (n - .5) * .10, c[2], c[3] + F32(.00016)); return T.poe(c, k)


@feito
def festa_barro(tam=TAM):
    O, m, d = assado('festa_barro', lambda: _barro(tam)); T = Mao(O, m, d); s_ = m['s']; ang = lambda P: np.arctan2(P[..., 0], P[..., 2]); lisa = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1).astype(F32); fina = .55 / d
    T.pinta(OSSO, 'taca-c', 'copo-c', 'copo-f', 'aro', 'jarra-c', 'prato-c', rug=.46, gasto=.04, sob='#c99a6c')
    # the tall cup
    S = marcos(TACA); T.cola('taca-c', d_faixas(TACA, .084, d, [(S[1] - .004, S[2] + .0050, CASTANHO), (S[2] + .0085, S[2] + .0110, VERM), (S[4] - .002, S[4] + .0052, CASTANHO), (S[4] + .0090, S[4] + .0115, VERM), (S[5] + .003, S[5] + .0085, CASTANHO), (S[6] - .0005, S[6] + .0020, VERM), (S[7] - .0075, S[7] + .0030, CASTANHO), (S[11] - .0070, S[12] + .0085, CASTANHO), (S[12] + .0130, S[12] + .0152, VERM), (S[14] + .006, S[14] + .0085, CASTANHO)], sem=3), lambda P, N: (np.mod(ang(P), TAU) * .084, P[:, 3]))
    for k, sg in ((0, 1), (1, -1)): T.cola('taca-c', d_taca(k, d), lambda P, N: (np.arctan2(P[:, 0] * sg, P[:, 2] * sg) * np.hypot(P[:, 0], P[:, 2]) + .135, P[:, 3] - S[7]), lambda P, N: (P[:, 3] > S[7] + .0030) & (P[:, 3] < S[11] - .0070) & (P[:, 2] * sg >= .0040))
    ta = T.de('taca-c') * (s_ > S[7] + .0030) * (s_ < S[11] - .0070); z_ = np.abs(T.PP[..., 2]); T.poe(t.tinta_terra(T, CASTANHO, .42, .05), ta * lisa(-fina, fina, .0007 - np.abs(z_ - .0042))); T.poe(t.tinta_terra(T, VERM, .42, .05), ta * lisa(-fina, fina, .0014 - np.hypot(z_, np.mod(s_ - S[7], .0086) - .0043)))     # (under each handle a band parts the two pictures: neither is cut)
    fu = T.PP; q = np.hypot(fu[..., 0], fu[..., 2]); b = ang(fu); pe = lisa(-fina, fina, .0165 * np.abs(np.cos(b * 3.5)) ** .55 + .0015 - q) * (s_ > S[14] + .010); T.poe(t.tinta_terra(T, VERM, .42, .05), T.de('taca-c') * pe); engobe(T, np.ones_like(s_), ['taca-a']); T.poe(t.tinta_terra(T, OSSO, .44, .05, CASTANHO), T.de('taca-a') * lisa(-fina, fina, .0014 - np.abs(np.mod(s_ + .004, .0115) - .005)) * (np.abs(fu[..., 0]) < .0066))
    # the cones: dipped at a slant; the slip ran down from the lip, each run with its drop at the end
    P = T.PP; a = ang(P); nomes = ['copo-c', 'copo-f', 'aro']; dentro = s_ > marcos(COPO)[6] - .0005; g = .0592 + .0030 * np.sin(a + .8) + .0008 * np.sin(5 * a + 1); R_ = np.hypot(P[..., 0], P[..., 2]); cai = lisa(-fina, fina, P[..., 1] - g)
    for a0, L, r in ((.35, .0170, .0024), (1.32, .0085, .0029), (2.45, .0215, .0022), (3.60, .0110, .0027), (4.55, .0060, .0030), (5.35, .0140, .0025)): x = np.angle(np.exp(1j * (a - a0))); d_ = g - P[..., 1]; x = np.abs(x + .016 * np.sin(d_ * 210 + a0 * 7)) * R_; cai = np.maximum(cai, np.maximum(lisa(-fina, fina, r * .62 + .0042 * np.exp(-np.maximum(d_, 0) / .0019) - x) * (d_ < L - r), lisa(-fina, fina, r - np.hypot(x, (d_ - L + r) * .80))) * (d_ > -.004))
    engobe(T, np.where(dentro, lisa(-fina, fina, P[..., 1] - (.0610 + .0022 * np.sin(a + .8))), cai), nomes, '#7a2f1d', 4)
    # the jug
    S = marcos(JARRA); T.cola('jarra-c', d_faixas(JARRA, .089, d, [(S[9] - .003, S[9] + .0015, CASTANHO), (S[10] - .002, S[10] + .0022, VERM), (S[10] + .0052, S[10] + .0070, CASTANHO), (S[13] - .0012, S[13] + .0060, CASTANHO)], sem=7), lambda P, N: (np.mod(ang(P), TAU) * .089, P[:, 3])); T.cola('jarra-c', d_jarra(d), lambda P, N: (np.mod(ang(P), TAU) * .089, P[:, 3] - S[2]), lambda P, N: (P[:, 3] > S[2]) & (P[:, 3] < S[9]))
    P = T.PP; jc = T.de('jarra-c'); fora = jc & (s_ > S[10] + .008) & (s_ < S[12] + .0005); engobe(T, lisa(-fina, fina, s_ - (S[12] - .0062)) * fora, ['jarra-c'], CASTANHO, 6); e = np.sqrt((P[..., 1] - .2525) ** 2 + (P[..., 2] - .0235) ** 2) * jc * fora + 9 * (1 - jc * fora)       # (the eye on each side of the beak: such a jug looks at you like a bird)
    for R, c in ((.0082, CASTANHO), (.0062, OSSO), (.0046, VERM), (.0026, CASTANHO)): T.poe(t.tinta_terra(T, c, .40, .03), lisa(-fina, fina, R - e))
    engobe(T, np.ones_like(s_), ['jarra-a', 'jarra-b'], CASTANHO, 8); T.poe(t.tinta_terra(T, OSSO, .44, .05, CASTANHO), T.de('jarra-a') * lisa(-fina, fina, .0017 - np.abs(np.mod(s_ + .004, .0150) - .0075)) * (np.abs(P[..., 0]) < .0066))
    # the dish
    T.cola('prato-c', d_prato(d), lambda P, N: (P[:, 0] + .132, .132 - P[:, 2]), lambda P, N: P[:, 3] > marcos(PRATO)[5]); T.pinta(CASTANHO, 'prato-c', rug=.42, onde=lambda P, N: lisa(-fina, fina, np.hypot(P[..., 0], P[..., 2]) - .1205) * (P[..., 3] <= marcos(PRATO)[5]))
    # the bull: a stone nearly black, its drawing cut in it and filled with shell
    import classico_b as cb
    In = np.linalg.inv(CAB_[:3, :3]); Q = ((T.P / ER + F32((0, YB, 0))) @ In.T).astype(F32); tq = T.de('touro'); pd = T.de('touro', 'orelha', 'orelha-e'); T.poe(t.pedra(T, '#2a2724', '#4b443d', .30, .55), pd.astype(F32)); T.rug[pd] = .27; osso = lambda k: T.poe(t.tinta_terra(T, '#f1e6cc', .40, .03), k.astype(F32)); ax = np.abs(Q[..., 0]); e2 = fina / ER
    cx, cy, cz, r = cb.OLHO; e_ = np.sqrt((ax - cx) ** 2 + (Q[..., 1] - cy) ** 2 + (Q[..., 2] - cz) ** 2); ol = tq & (e_ < r + .0016); osso(ol); dq = np.sqrt((ax - cx - r * .80) ** 2 + (Q[..., 1] - cy) ** 2 + (Q[..., 2] - cz - r * .36) ** 2); T.poe(t.tinta_terra(T, '#a2331d', .20, 0.), ol * lisa(-e2, e2, r * .74 - dq)); T.poe(t.tinta_terra(T, '#120e0c', .14, 0.), ol * lisa(-e2, e2, r * .40 - dq))
    x, z = Q[..., 0], Q[..., 2]; topo = tq & (T.NO[..., 1] > .12) & (z < .32); rr = np.hypot(x, (z - .108) * .92); an_ = np.arctan2(x, (z - .108) * .92); folha8 = .0105 + .0310 * np.abs(np.cos(an_ * 4)) ** .60; k = np.maximum(lisa(-e2, e2, folha8 - rr) * lisa(-e2, e2, rr - .0125), lisa(-e2, e2, .0072 - rr)); T.poe(t.tinta_terra(T, MEL, .32, .02), (k * topo * (rr < .0100)).astype(F32)); osso(k * topo * (rr >= .0100))     # (the rosette of the brow, its heart of honey)
    for i in range(4): zc = .172 + .0335 * i; k = lisa(-e2, e2, .0125 - (ax * 1.0 + np.abs(z - zc))); osso(k * topo)      # (lozenges down the nose)
    lm = np.abs(z - .322 - .16 * (Q[..., 1] + .02)); osso(tq * lisa(-e2, e2, .0042 - np.abs(z - .3175 - .10 * (Q[..., 1] + .05))))
    ou = tq * lisa(-e2, e2, z - .10 * (Q[..., 1] + .05) - .3240); T.poe(t.ouro(T), ou); T.poe(t.ouro(T), T.de('chifre', 'chifre-e', 'pe-touro').astype(F32)); T.poe(t.ouro(T), tq * lisa(-fina, fina, .0195 - T.P[..., 1])); dente = np.abs(np.mod(np.arctan2(T.P[..., 0], T.P[..., 2] + .012) * 11 / TAU, 1) - .5) * 2; osso(tq * lisa(-.10, .10, dente * 1.15 - (T.P[..., 1] - .0225) / .0125) * (T.P[..., 1] > .0225) * (T.P[..., 1] < .0352)) # (a row of teeth in shell over the gilt foot)
    a, n, o = T.fecha(.42, .22, ao=.85); guarda('festa_barro', dict(festa_barro=dict(t=(a, n, o))), {k: dict(lods=O.lods(k)) for k in ('taca', 'copinho', 'pilha-copinhos', 'jarra', 'rhyton', 'prato')}); print('  níveis', {k: [len(x[3]) for x in O.lods(k)] for k in O.de}, flush=True)
# ============================== THE FEAST'S FURNITURE: THE TABLE, THE FOLDING STOOL AND ITS CUSHION, THE DAIS ==============================
MA, MB, MH = .50, .35, .50; EW, ED, EH = 1.60, 1.20, .25; ACHATA = np.diag([1., 1, MB / MA, 1]); MASC = ('s', 'y', 'cx', 'cz')
BEIRA = f.perfil(('p', .0008, .4460), ('p', .3950, .4430), ('c', .4680, .4515, .25, 2), ('p', .4840, .4525), ('p', .4862, .4858), ('r', .4895, .4998, .55, 3), ('p', .4765, .4998), ('c', .4640, .4935, .3, 2), ('p', .4600, .4930), h=.0014)      # (the table's rim: the cove under it, the band of spirals, the round lip, the tray's slope)
PEM = f.perfil(('p', .0008, 0), ('p', .0470, 0), ('r', .0480, .0130, .55, 2), ('p', .0385, .0160), ('c', .0340, .0430, .16, 1), ('p', .0350, .1400), ('p', .0400, .2500), ('p', .0465, .3360), ('r', .0465, .3560, .62, 2), ('p', .0480, .3600), ('c', .0860, .4480, .26, 3), h=.0012)     # (its leg: the round foot, the shaft that swells upward, the cord, the flare into the slab)
PERNA = f.perfil(('p', .0008, 0), ('p', .0150, 0), ('r', .0160, .0130, .35, 1), ('p', .0108, .0190), ('r', .0108, .0290, .95, 2), ('p', .0150, .1500), ('p', .0162, .2200), ('p', .0122, .2250), ('p', .0186, .2290), ('p', .0186, .3030), ('p', .0122, .3070), ('p', .0162, .3120), ('p', .0148, .4000), ('p', .0108, .4860), ('r', .0108, .4960, .95, 2), ('r', .0155, .5120, .35, 1), ('p', .0130, .5300), h=.0010)
TRAVE = f.perfil(('p', .0145, 0), ('p', .0145, .1660), ('p', .0158, .1700), ('p', .0158, .1790), ('p', .0098, .1835), ('r', .0008, .2000, .55, 2), h=.0010)     # (half a rail: its collar and its bud)
CPER = [(-.168, .016, 0), (-.128, .072, 0), (-.030, .190, 0), (.038, .262, 0), (.120, .350, 0), (.163, .428, 0)]


def meio_disco(O, modelos, nome, R0, y, seg, oval=1., vezes=None, **q):
    """Half of a flat oval field (the other half is it, turned round): its uv the plane's own."""
    def d(n, ra): a = np.linspace(0, PI, n + 1); V = np.concatenate([[[0, y, 0]]] + [np.stack([r * np.sin(a), 0 * a + y, r * np.cos(a) * oval], 1) for r in ra]); m_ = n + 1; T_ = [(0, 1 + k, 2 + k) for k in range(n)] + [t_ for i in range(len(ra) - 1) for k in range(n) for b in (1 + i * m_,) for t_ in ((b + k, b + m_ + k, b + m_ + k + 1), (b + k, b + m_ + k + 1, b + k + 1))]; T_ = np.array(T_); fl = np.cross(V[T_[:, 1]] - V[T_[:, 0]], V[T_[:, 2]] - V[T_[:, 0]])[:, 1] < 0; T_[fl] = T_[fl][:, ::-1]; return f.Malha(V, T_, uv=np.stack([V[:, 0], R0 - V[:, 2]], 1), N=np.tile([0., 1, 0], (len(V), 1)))
    return O.add(modelos, nome, d(60, np.linspace(.1, 1, 10) * R0), d(seg, [R0]), vezes, **{**dict(gaiola=.006, longe=d(seg // 2, [R0])), **q})


def anel(O, modelos, nome, C, r, lado, n, giro=0, vezes=None, **q):
    """A cord along a closed line C; giro: how many strands turn round it."""
    k = len(C); T_, N, B = f.quadros(C, v3(0, 1, 0), fecha=True); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([C, C[:1]]), axis=0), axis=1))])
    def g(m, l, rel=False):
        i = np.round(np.linspace(0, k, m + 1)).astype(int); a = np.arange(l + 1) * TAU / l; R = r * (1 - (.22 * np.abs(np.sin(a[None] * 1.5 + s[i][:, None] / (r * 3.2)))) if rel and giro else np.ones((1, 1))); D_ = N[i % k][:, None] * np.sin(a)[None, :, None] + B[i % k][:, None] * np.cos(a)[None, :, None]; U, V = np.meshgrid(s[i], a * r, indexing='ij'); h = f.grade(C[i % k][:, None] + D_ * (R[..., None] if np.ndim(R) == 2 else R), uv=np.stack([U, V], -1)); h.F = h.tri(); t0 = h.F[0]
        if np.cross(h.V[t0[1]] - h.V[t0[0]], h.V[t0[2]] - h.V[t0[0]]) @ D_.reshape(-1, 3)[t0].sum(0) < 0: h.F = h.F[:, ::-1]
        if not rel: h.N = D_.reshape(-1, 3)
        return h
    return O.add(modelos, nome, g(k, 18, True), g(n, lado), vezes, **{**dict(gaiola=.003, longe='nada'), **q})


def _rede():
    """The sling's line across the stool: from under the outside of one rail, over it, sagging, over the other."""
    a = np.linspace(-.72, 1.75, 24); L = np.stack([-.168 - .0168 * np.cos(a), .432 + .0168 * np.sin(a)], 1); x = np.linspace(-.150, 0, 14); m = np.stack([x, .4480 - .0225 * (1 - (x / .164) ** 2) ** 1.0], 1); P = np.vstack([L, m]); P = np.vstack([P, (P * [-1, 1])[::-1][1:]]); P = f.suave(P, 260); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); return P, s
REDE = _rede(); LRE = REDE[1][-1]


def _banquinho(O, onde):
    """The folding stool: two pairs of turned legs that cross on a gilt boss, rails with a bud at each end, a woven sling over them."""
    ot = lambda v: {k: [m @ x for m in ms for x in v] for k, ms in onde.items()}; Sp = marcos(PERNA)
    volta(O, ot([at(0, 0, s * .1665) for s in S2] + [at(0, 0, s * .1400) @ EX for s in S2]), 'perna', PERNA, 10, [1, 6, 9, 10, 14, 18], k=120, feitio=dobra(CPER, ez=.72), peso=1.25, gaiola=.008)
    volta(O, ot([at(s * .168, y, 0, 0, z * PI / 2) for s in S2 for z in S2 for y in (.432, .0148)]), 'trave', TRAVE, 8, [0, 3, 6], k=96, peso=1.0, gaiola=.005)
    P = f.perfil(('p', .0150, -.004), ('p', .0150, .0020), ('r', .0008, .0095, .35, 2), h=.0006); torneado(O, ot([at(0, .2222, s * .1790, rx=s * PI / 2) for s in S2]), 'pino', P, 10, k=60, peso=1.2, longe='nada', sombra=False)
    def S(U, V, d=0.): s = U * LRE; x, y = (np.interp(s, REDE[1], REDE[0][:, i]) for i in (0, 1)); e = .5; x1, y1 = (np.interp(np.minimum(s + .001, LRE), REDE[1], REDE[0][:, i]) - np.interp(np.maximum(s - .001, 0), REDE[1], REDE[0][:, i]) for i in (0, 1)); L = np.hypot(x1, y1); return np.stack([x + d * y1 / L, y - d * x1 / L, (.5 - V) * .318], -1)
    lamina(O, ot([I4]), 'assento', S, LRE, .318, 22, 1, k=120, peso=1.35, longe='igual', ang=80); lamina(O, ot([I4]), 'assento-baixo', lambda U, V: S(.13 + .74 * (1 - U), V, .0045), LRE * .74, .318, 6, 1, peso=.35, longe='nada'); lamina(O, ot([I4, at(r=PI)]), 'assento-borda', lambda U, V: S(U, 0 * V, .0045 * (1 - V)) + 0 * S(U, V), LRE, .0045, 22, 1, k=120, peso=1., longe='nada', ang=80, gaiola=.009)
ALW, ALD, ALH = .376, .356, .054


def _alm(x, z, sg):
    """The cushion's skin over (x, z) in −1..1: round at its corners, full in the belly, pressed where one sits, drawn in folds toward its corners."""
    X = x * ALW / 2 * np.sqrt(1 - .25 * z * z); Z = z * ALD / 2 * np.sqrt(1 - .25 * x * x); k = ((1 - np.abs(x) ** 5) * (1 - np.abs(z) ** 5)) ** .5; base = .4425 + .0085 * np.abs(x) ** 2.2
    du = .0135 * np.exp(-((x + .06) / .52) ** 2 - ((z + .03) / .50) ** 2) if sg > 0 else 0; q = np.minimum(1 - np.abs(x), 1 - np.abs(z)); c = np.hypot(1 - np.abs(x), 1 - np.abs(z)); a = np.arctan2(1 - np.abs(z), 1 - np.abs(x)); ru = .0030 * np.sin(a * 9 + np.sign(x) * 1.1 + np.sign(z) * .6) * np.exp(-((c - .30) / .20) ** 2) + .0016 * np.sin(x * 9 + 2 * np.sin(z * 4)) * np.exp(-((np.abs(z) - .80) / .13) ** 2) + .0016 * np.sin(z * 8 + 2 * np.sin(x * 5 + 1)) * np.exp(-((np.abs(x) - .80) / .13) ** 2)
    return np.stack([X, base + sg * (ALH * k * (.80 if sg > 0 else .30) - du + ru * k), Z], -1)


def _almofada(O, modelo):
    m_ = lambda q: .42 * q + .58 * np.sin(q * PI / 2); S = lambda sg: lambda U, V: _alm(m_(2 * U - 1), m_(1 - 2 * V) * sg, sg)
    lamina(O, modelo, 'almofada', S(1), ALW, ALD, 14, 14, k=140, peso=1.9); lamina(O, modelo, 'almofada-baixo', S(-1), ALW, ALD, 8, 8, peso=.35, longe='nada'); q = np.linspace(-1, 1, 41)[:-1]; o = np.ones(40); x, z = np.concatenate([q, o, -q, -o]), np.concatenate([o, -q, -o, q]); anel(O, modelo, 'vivo', _alm(x, z, 1) + [0, .0010, 0], .0052, 5, 32, giro=1, peso=1.0)
    P = f.perfil(*[('p', max(.0002, .0118 * math.sin(a_)), -.0112 * math.cos(a_)) for a_ in np.linspace(0, PI, 7)], h=.0006); torneado(O, modelo, 'borla', P, 8, [at(sx * .1700, .4570, sz * .1620, sx * .4, sz * .5) for sx in S2 for sz in S2], k=60, longe='nada', peso=1.1)


def _mesa(tam):
    O = Obra(); mb, es = 'mesa-banquete', 'estrado-musico'; C2 = [I4, at(r=PI)]; ac = lambda V: V * [1, 1, MB / MA]; Sb, Sp = marcos(BEIRA), marcos(PEM)
    volta(O, mb, 'beira', BEIRA, 48, [1, 4, 5, 8, 12], C2, k=320, metade=True, feitio=ac, peso=1.15, gaiola=.006); meio_disco(O, mb, 'tampo', .4602, .4930, 24, MB / MA, C2, peso=1.25)
    volta(O, mb, 'pe', PEM, 14, [1, 5, 7, 8, 11, 14], [at(-.262, 0, .116, -1.06), at(.262, 0, .116, 1.06), at(0, 0, -.222, PI)], k=168, feitio=dobra([(0, 0, .034), (0, .030, .031), (0, .160, .004), (0, .320, -.004), (0, .452, .010)], ex=1.15, ez=.80), rel=lambda s, a: cordao(s, a, Sp[8], Sp[10], 15, .0016), peso=1.05, gaiola=.006)
    _banquinho(O, {'banquinho': [I4], es: [at(0, EH, -.36)]}); _almofada(O, 'banquinho-almofada')
    # the dais: a step of plaster, waves breaking all round it, its slab proud of them; the stool stands on it
    corte(O, es, 'es-rodape', EW - .016, .040, ED - .016, .020, cz=True, faces='XZY', peso=.40); corte(O, es, 'es-laje', EW, .048, ED, EH - .024, cz=True, faces='XZyY', biz=.007, r=.009, peso=.66)
    pl = f.placa(.390, .162, 60, 30); O.add(es, 'es-frente', pl, f.placa(.390, .162, 2, 2), [at((i - 1.5) * .390, .121, z * .580, 0 if z > 0 else PI) for z in S2 for i in (1, 2, 0, 3)] + [at(x * .780, .121, (i - 1) * .3867, x * PI / 2) @ np.diag([.3867 / .390, 1, 1, 1]) for x in S2 for i in range(3)], longe='igual', peso=.95)
    P = f.perfil(('p', .0115, .038), ('p', .0115, .204), h=.002); torneado(O, es, 'es-canto', P, 6, [at(x * .7785, 0, z * .5785) for x in S2 for z in S2], k=40, peso=.7, longe='nada'); return O.grava(tam, mascaras=MASC)


# ------------------------------ their painters ------------------------------
def d_pe(dens):
    """The table's leg, unrolled (its front in the middle): lime, a lily that climbs from the shore between two sprigs of myrtle."""
    w, h = TAU * .042, .336; F = folha(w, h, dens * 1.35, CAL, True, 72, .46); T = Tela(F, larg=.0011); m = w / 2; x = np.linspace(-.02, w + .02, 90); y = .052 + .0045 * np.sin(x / w * TAU * 3); T.f(np.vstack([np.stack([x, y], 1), [(w + .02, 0), (-.02, 0)]]), AZUL, None); T.l(np.stack([x, y + .0030], 1), .0036, CAL2); T.l(np.stack([x, y + .0068], 1), .0022, VERM); [T.l(np.stack([x, y - .0085 - .0085 * k], 1), .0018, CEU) for k in range(2)]
    haste = lambda P, k: T.l(P, k, '#46613f')
    for s, a, L in ((-1, .55, .120), (1, .48, .135), (-1, 1.0, .085), (1, 1.05, .080), (-1, .16, .165), (1, .20, .150)): P, W = folha_doce(L, .0098, s * a, 30); P = P + [m + s * .003, .060]; T.f(fita(P, W, (0, 0)), '#5d7d55' if abs(a) > .4 else '#7f9a5e', '#33452f', .0009); T.l(P[4:-5], [.0008, .0011, .0004], '#c6d0a4')
    for x1, y1, k, g, c in ((.004, .262, .036, -.05, VERM), (-.030, .205, .029, .50, AZUL), (.032, .188, .027, -.55, VERM)): P = curva([(m, .062), (m + x1 * .30, .062 + (y1 - .062) * .55), (m + x1, y1)], 14); haste(P, [.0036, .0024]); lirio_pote(T, m + x1, y1, k, g, c, OCRE, '#f3c9a0' if c == VERM else CEU)
    for s in S2: murta(T, curva([(m + s * .088, .064), (m + s * .100, .140), (m + s * .080, .215), (m + s * .098, .290)], 20), .0165, .0185, 5 + s)
    T.assenta(vario=.12, treme=.0006, seed=3); fitas(F, (h - .0105, h - .0070, VERM), (h - .0052, h, AZUL)); return velha(F, k=.06)


def d_friso(L, h, dens, n, fundo=AZUL, cantos=VERM, seed=74, luz=1.25):
    """A band of the running spiral, an eye of gold in each turn."""
    F = folha(L, h, dens * 1.3, CAL2, True, seed, .50); corrida(F, .0040, h - .0040, fundo, CAL2, cantos, n=n, alto=luz); fitas(F, (0, .0030, OCRE), (h - .0030, h, OCRE)); o = discos_(F, [((i + .5) * L / n, h / 2, .0044) for i in range(-1, n + 1)]); F.poe(o, .0014, 'redondo', .004, 'soma'); of.ouro(F, o); F.r = np.where(F.m > .5, .28, F.r); return velha(F, k=.06)


def d_mar(dens):
    """The step's side: the sea breaking on a red shore, foam on the crests, a lighter swell in each."""
    w, h = .390, .162; F = folha(w, h, dens * 1.35, CAL2, True, 95, .46); fitas(F, (0, .0200, VERM), (.0232, .0262, OCRE)); mar(F, .0300, .1010, 3); fitas(F, (.1345, .1375, OCRE), (.1405, .1580, VERM)); q = discos_(F, [((i + .5) * w / 13, .1492, .0036) for i in range(14)]); F.poe(q, .0010, 'redondo', .003, 'soma'); F.pinta(q, CAL2, 1); return velha(F, k=.07)


def d_laje(dens):
    """A quarter of the dais's floor, from its middle out (its mirror images make the rest): a great flower of the sea in the middle, slabs of gypsum with red joints, a wave that runs all round."""
    w, h = EW / 2, ED / 2; F = folha(w, h, dens * 1.2, '#e6d6b8', seed=93, asp=.40); Y, X = np.mgrid[0:F.ny, 0:F.nx].astype(F32); X = (X + .5) / F.px; Y = (F.ny - Y - .5) / F.py; r = np.random.default_rng(8); xs, ys = (.0, .205, .425, .655), (0., .165, .315, .455)
    G = np.stack([X, Y, 0 * X], -1); ve, nu = t.ruido(G, .030, 5, 4, 1.), t.ruido(G, .16, 9, 3); i = np.searchsorted(xs, X.ravel()).reshape(X.shape); j = np.searchsorted(ys, Y.ravel()).reshape(Y.shape); tom = np.mod(np.sin((i * 7 + j * 13) * 12.9898) * 43758.5453, 1); F.c *= (.86 + .20 * tom + (nu - .5) * .22)[..., None].astype(F32); vv = np.abs(np.mod((X * math.cos(.7) + Y * math.sin(.7)) * 9 + ve * 2.2 + tom * 5, 1) - .5); F.pinta(np.clip((.055 - vv) / .05, 0, 1).astype(F32), '#a58f74', .42)      # (each slab of its own tone, veined)
    J = np.minimum(np.min([np.abs(X - q) for q in xs[1:]], 0), np.min([np.abs(Y - q) for q in ys[1:]], 0)); m = (np.clip((.0040 - J) * F.px + .5, 0, 1) * (X < w - .126) * (Y < h - .126)).astype(F32); F.pinta(m, VERM, .95, .62); F.z -= m * F32(.0008); T = Tela(F, larg=.0022); q = lambda e, c: T.f([(-.1, -.1), (w - e, -.1), (w - e, h - e), (-.1, h - e)], c, None)
    # the border, as a frame: laid outside the field
    def moldura(e0, e1, c): p = via([(-.1, -.1), (w - e0, -.1), (w - e0, h - e0), (-.1, h - e0)], True); p.addPath(via([(-.1, -.1), (-.1, h - e1), (w - e1, h - e1), (w - e1, -.1)], True)); p.setFillType(cp.skia.PathFillType.kEvenOdd); T.f(p, c, None)
    moldura(0, .135, CAL2); moldura(0, .017, VERM); moldura(.024, .112, AZUL); moldura(.119, .128, VERM); k = 10; u = (w - .080) / k
    for a in range(k): T.f(mo.poe(vaga(0, 0, 0, u, .066), a * u, h - .104), CAL2, None); T.f(mo.poe(curva([(.12, .02), (.38, .20), (.53, .50), (.62, .36), (.80, .04)], 5, True) * [u, .056], a * u, h - .104), CEU, None)
    k2 = 7; u2 = (h - .080) / k2
    for a in range(k2): T.f(mo.poe(vaga(0, 0, 0, u2, .066) * [1, -1], w - .104, a * u2, PI / 2), CAL2, None); T.f(mo.poe(curva([(.12, .02), (.38, .20), (.53, .50), (.62, .36), (.80, .04)], 5, True) * [u2, -.056], w - .104, a * u2, PI / 2), CEU, None)
    T.d(w - .068, h - .068, .046, VERM, None); T.d(w - .068, h - .068, .040, CAL2, None); rosa(T, w - .068, h - .068, .034, VERM, OCRE, None, 8, linha=CAL2)
    a = np.linspace(0, TAU, 160, endpoint=False); C_ = lambda R: np.stack([R * np.cos(a), R * np.sin(a)], 1)     # (the flower)
    for R, c in ((.265, VERM), (.256, CAL2), (.248, AZUL), (.184, CAL2), (.176, VERM), (.166, '#e9c884')): T.f(C_(R), c, None)
    n = 16
    for e in range(n + 1): b = e * TAU / n; V = vaga(0, 0, 0, 1, 1); an_, ra = (V[:, 0] + e) * TAU / n, .188 + V[:, 1] * .050; T.f(np.stack([ra * np.cos(an_), ra * np.sin(an_)], 1), CAL2, None)
    for e in range(n + 1): b = (e + .5) * TAU / n; T.f(poe_oval(math.cos(b) * .108, math.sin(b) * .108, .052, .0180, b), CAL2 if e % 2 else AZUL, '#6f2318', .0020)
    T.d(0, 0, .058, VERM, None); T.d(0, 0, .050, OCRE, None); [T.f(poe_oval(math.cos(b) * .029, math.sin(b) * .029, .017, .0085, b), CAL2, '#6f2318', .0016) for b in np.arange(9) * TAU / 8]; T.d(0, 0, .013, VERM, None)
    T.assenta(vario=.14, treme=.0010, grosso=.00025, seed=6); return velha(F, k=.10)


def desenho(nx, ny, fn, s=4):
    """A drawing told in threads (fn(pol): pol(points, colour)), read once at each crossing: what a weaver can make of it."""
    import skia; S_ = skia.Surface(nx * s, ny * s); C = S_.getCanvas(); C.clear(skia.Color(0, 0, 0))
    def pol(q, k): v = skia.Path(); q = [(float(x * s), float((ny - y) * s)) for x, y in q]; v.moveTo(*q[0]); [v.lineTo(*z) for z in q[1:]]; v.close(); C.drawPath(v, skia.Paint(AntiAlias=False, Color=skia.Color(k * 30, k * 30, k * 30)))
    fn(pol); I = np.round(S_.makeImageSnapshot().toarray()[..., 0].astype(float) / 30).astype(int)[::-1][s // 2::s, s // 2::s]; return lambda i, j, a, b: I[np.clip(j, 0, ny - 1), np.clip(i, 0, nx - 1)]


def d_rede(dens):
    """The sling: linen and wool in stripes from rail to rail, a chain of lozenges in the middle one."""
    p = .0054; nx, ny = round(LRE / p), round(.318 / p); m = ny / 2
    def fn(pol):
        for a, b, k in ((8, 9.5, 3), (11, 12, 1), (14, 19, 2), (19, 20, 3), (22, 23, 1), (26, 40, 2)): [pol([(0, m + s * a), (nx, m + s * a), (nx, m + s * b), (0, m + s * b)], k) for s in S2]
        pol([(0, m - 8), (nx, m - 8), (nx, m + 8), (0, m + 8)], 1); n = 6; u = nx / n
        for i in range(n): x = (i + .5) * u; [pol([(x - u * .5 * q, m), (x, m + 7.2 * q), (x + u * .5 * q, m), (x, m - 7.2 * q)], k) for q, k in ((1., 4), (.72, 1), (.42, 4), (.22, 2))]
    return tecido(folha(LRE, .318, dens * 1.8, seed=81), p, desenho(nx, ny, fn), ('#e8d6a8', AZUL, VERM, CASTANHO, '#efe0bd'), .0009, 3)


def d_lan(dens):
    """The cushion's cover, off the loom: madder, a wave of white running in the blue at either side, a flower of the sea between two buds where one sits."""
    p = .0044; nx, ny = round(ALW / p), round(ALD / p); mx, my = nx / 2, ny / 2; P2 = PI * 2
    def fn(pol):
        b = lambda a, c, k: [pol([(0, my + s * a), (nx, my + s * a), (nx, my + s * c), (0, my + s * c)], k) for s in S2]; b(18, 20, 2); b(20, 34, 1); b(34, 35, 2); b(37, 38, 3); n = 6; u = nx / n
        for i in range(-1, n + 1):
            V = vaga(0, i * u, 0, u, 12.4); [pol(np.stack([V[:, 0] if s > 0 else nx - V[:, 0], my + s * (20.4 + V[:, 1])], 1), 2) for s in S2]
        for x, R in ((mx, 15.2), (mx - 27, 8.6), (mx + 27, 8.6)):
            pol([(x + R * math.sin(q), my + R * math.cos(q)) for q in np.linspace(0, P2, 60)], 2); pol([(x + (R - 1.6) * math.sin(q), my + (R - 1.6) * math.cos(q)) for q in np.linspace(0, P2, 60)], 1)
            for k in range(8): a = k * P2 / 8; e = np.array([math.sin(a), math.cos(a)]); f_ = np.array([e[1], -e[0]]); c = np.array([x, my]); pol([c + e * R * .22, c + e * R * .52 + f_ * R * .17, c + e * R * .84, c + e * R * .52 - f_ * R * .17], 2)
            pol([(x + R * .24 * math.sin(q), my + R * .24 * math.cos(q)) for q in np.linspace(0, P2, 30)], 3)
    return tecido(folha(ALW, ALD, dens * 1.9, seed=82), p, desenho(nx, ny, fn), ('#a83a28', '#2c6587', '#efe0bd', '#d9a441'), .0009, 7, rug=.93)


def d_mesa(dens):
    """The table's top: lime polished with oil; waves breaking round its rim; within them, about a flower of the sea, the shore's things that swim round (the half with x > 0 is all that is drawn: the other is it, turned)."""
    F = folha(1.0, .70, dens * 1.25, '#efe2c4', seed=71, asp=.42); T = Tela(F, larg=.0022); E = lambda q, a: np.stack([.5 + .5 * q * np.cos(a), .35 + .35 * q * np.sin(a)], -1); a = np.linspace(0, TAU, 200, endpoint=False); T.f(E(1.0, a), VERM, None); T.f(E(.925, a), CAL2, None); T.f(E(.905, a), AZUL, True, .003)
    k = 40; s = np.concatenate([[0], np.cumsum(np.hypot(.5 * np.sin(a) * TAU / 200, .35 * np.cos(a) * TAU / 200))]); an = lambda q: np.interp(np.mod(q, 1) * s[-1], s, np.linspace(0, TAU, 201)) + np.floor(q) * TAU
    for i in range(k): V = vaga(i, 0, 0, 1.0, 1.0); T.f(E(.735 + .150 * np.concatenate([V[:, 1], [-.12, -.12]]), an(np.concatenate([V[:, 0], [i + 1.02, i - .02]]) / k)), CAL2, True, .0018); V = curva([(.12, .02), (.38, .20), (.53, .50), (.62, .36), (.80, .04)], 5, True); T.f(E(.735 + .13 * V[:, 1], an((V[:, 0] + i) / k)), CEU, None)
    T.f(E(.728, a), '#efe2c4', True, .003); T.l(np.concatenate([E(.700, a), E(.700, a[:1])]), .004, VERM)
    for x, y, H, g, c, sd in ((.560, .128, .125, .25, '#5d7d55', 1), (.585, .122, .085, .75, '#7f9a5e', 2), (.835, .335, .120, 1.95, '#5d7d55', 3), (.838, .365, .080, 2.45, '#7f9a5e', 6)): erva(T, x, y, H, g, c, sd)
    nautilo(T, .690, .430, .098, .30, True); estrela(T, .735, .235, .050, .35, VERM); estrela(T, .575, .553, .030, 1.0, OCRE); cp.ourico(T, .800, .270, .013, '#7a2c22'); [T.d(x, y, r, c, None) for x, y, r, c in ((.655, .300, .0050, AZUL), (.640, .520, .0050, AZUL), (.790, .420, .0045, VERM), (.700, .175, .0045, AZUL), (.625, .195, .0045, VERM))]
    rosa(T, .5, .35, .088, CAL2, OCRE, AZUL, 12); [T.d(.5 + .112 * math.cos(b), .35 + .112 * math.sin(b), .0045, VERM, None) for b in np.arange(16) * TAU / 16]
    T.assenta(vario=.10, treme=.0009, seed=7); return velha(F, k=.07)


@feito
def festa_mesa(tam=TAM):
    O, m, d = assado('festa_mesa', lambda: _mesa(tam)); q = (m['id'] == O.id['beira']) & (m['NO'][..., 1] < -.5); m['AO'][q] = np.median(m['AO'][q]); m['AOP'][q] = np.maximum(m['AOP'][q], .92); T = Mao(O, m, d);      # (under the table no leg's shadow: one half of it is the other, turned, and the three legs are not)
    y, s_ = m['y'], m['s']; T.cal('tampo', 'beira', 'pe', 'es-rodape', 'es-laje', 'es-frente'); de = lambda *n: T.de(*n).astype(F32)
    # the table: the top's sheet, the band of spirals about it, the red lip, the legs with their cord of gold
    AR = np.linspace(0, TAU, 721); SA = np.concatenate([[0], np.cumsum(np.hypot(np.diff(MA * np.sin(AR)), np.diff(MB * np.cos(AR))))]); arco_ = lambda P: np.interp(np.mod(np.arctan2(P[:, 0] / MA, P[:, 2] / MB), TAU), AR, SA); Sb, Sp = marcos(BEIRA), marcos(PEM); pd = T.dens * 1.2
    Ft = d_mesa(d * 1.25); [T.cola(k, Ft, lambda P, N: (P[:, 0] + .5, .35 - P[:, 2]), lambda P, N: (P[:, 1] > .488) & (N[:, 1] > .3)) for k in ('tampo', 'beira')]; T.cola('beira', d_friso(SA[-1], Sb[5] - Sb[4], d * 1.1, 62), lambda P, N: (arco_(P), P[:, 3] - Sb[4]), lambda P, N: (P[:, 3] > Sb[4]) & (P[:, 3] < Sb[5]))
    tinge(T, VERM, de('beira') * fx(T, s_, Sb[5] - .0016, Sb[10] + .0040), .34); tinge(T, VERM, de('beira') * fx(T, s_, Sb[3] - .006, Sb[4]), .5); tinge(T, AZUL, de('beira') * fx(T, s_, Sb[1] + .004, Sb[2]), .5)
    T.cola('pe', d_pe(d), lambda P, N: (np.mod(np.arctan2(m['cx'][T.de('pe')], m['cz'][T.de('pe')]) + PI, TAU) * .042, m['y'][T.de('pe')]) if len(P) == T.de('pe').sum() else None); p = de('pe'); tinge(T, VERM, p * fx(T, y, -1, .0150), .42); tinge(T, AZUL, p * fx(T, y, .0165, .0262)); tinge(T, CAL2, p * fx(T, y, .0262, .0300)); tinge(T, VERM, p * fx(T, y, .3585, 9), .42); doura(T, p * fx(T, y, .3362, .3560))
    tinge(T, CAL2, p * fx(T, y, .3655, .3690))
    # the stool: red lacquer, blue at the crossing and at the ends, its rings gilt
    laca(T, '#ac3a26', 'perna', 'trave', eixo=None, sem=4, rug=.36); p = de('perna')
    for a, b, c in ((-1, .0160, AZUL), (.1010, .1040, OCRE), (.1050, .1160, AZUL), (.1170, .1200, OCRE), (.2262, .3058, AZUL), (.4140, .4170, OCRE), (.4180, .4290, AZUL), (.4300, .4330, OCRE), (.4985, 9, AZUL)): laca(T, c, 'perna', eixo=None, sem=9, rug=.38, onde=p * fx(T, y, a, b), sob='#5a3a22')
    for a, b in ((.0190, .0290), (.2292, .2345), (.2975, .3028), (.4862, .4958)): doura(T, p * fx(T, y, a, b))
    laca(T, AZUL, 'trave', eixo=None, sem=9, rug=.38, onde=de('trave') * fx(T, y, .1830, 9)); doura(T, de('trave') * fx(T, y, .1690, .1792)); doura(T, de('pino'))
    Fr = d_rede(d); T.cola('assento', Fr, lambda P, N: (xy_rede(P), .159 - P[:, 2])); T.cola('assento-borda', Fr, lambda P, N: (xy_rede(P), 0 * P[:, 0] + .004)); T.cola('assento-baixo', Fr, lambda P, N: (xy_rede(P), .159 - P[:, 2]), luz=.75)
    # the cushion: woven, corded, a ball of wool at each corner
    Fl = d_lan(d); T.cola('almofada', Fl, lambda P, N: (P[:, 0] / np.sqrt(1 - .20 * np.clip(P[:, 2] / ALD * 2, -1, 1) ** 2) + ALW / 2, ALD / 2 - P[:, 2] / np.sqrt(1 - .20 * np.clip(P[:, 0] / ALW * 2, -1, 1) ** 2))); T.poe(t.pano(T, '#8f3222'), de('almofada-baixo')); T.poe(t.pano(T, '#d2a04a'), de('vivo')); bo = de('borla'); v = t.ruido(T.P, .0030, 5, 2); T.poe(t.pano(T, '#d9a441'), bo); T.cor *= (1 - bo * .55 * (1 - v))[..., None].astype(F32); T.alt += (bo * (v - .5) * .0016).astype(F32)
    # the dais
    T.cola('es-frente', d_mar(d), lambda P, N: (P[:, 0] + .195, P[:, 1] + .081)); T.cola('es-laje', d_laje(d), lambda P, N: (np.abs(P[:, 0]), np.abs(P[:, 2])), lambda P, N: N[:, 1] > .5); tinge(T, VERM, de('es-rodape', 'es-canto'), .5); tinge(T, AZUL, de('es-laje') * (np.abs(T.NO[..., 1]) <= .5) * fx(T, T.P[..., 1], EH - .033, EH - .015), .5)
    lascas(T, 'beira', 'es-rodape', 'es-laje'); a, n, o = T.fecha(.42, .12, ao=.78); L = O.lods; print('  níveis', {k: [len(x[3]) for x in L(k)] for k in O.de}, flush=True)
    guarda('festa_mesa', dict(festa_mesa=dict(t=(a, n, o))), {'mesa-banquete': dict(lods=L('mesa-banquete'), anc=dict(apoio1=(0, .493, 0, .62, .42))), 'banquinho': dict(lods=L('banquinho'), anc=dict(assento=(0, .427, 0, .30, .30))), 'banquinho-almofada': dict(lods=L('banquinho-almofada'), anc=dict(assento=(0, .470, 0, .30, .30))), 'estrado-musico': dict(lods=L('estrado-musico'), anc=dict(assento=(0, EH + .427, -.36, .30, .30), apoio1=(0, EH, .20, 1.30, .60)))})


def xy_rede(P):
    """How far along the sling's line a point of it lies: the nearest of its line."""
    from scipy.spatial import cKDTree; return REDE[1][cKDTree(REDE[0]).query(P[:, :2])[1]]
# ============================== THE SIDEBOARD OF THE JARS: a bench of gypsum between four small columns, two wells, the sun between two waves over it ==============================
APW, APD, APH = 1.40, .45, 1.10; YL, YB_ = .780, .705; BWA, BZ = 1.300, .172; AXC = (.6330, .2200); FUX, FUR = .430, .1050; ACW, ACH, ACE = 1.352, .3180, .034; ACZ = -APD / 2 + .020
POCO = f.perfil(('p', .1330, YL - .0005), ('p', .1335, YL + .0020), ('r', .1090, YL + .0045, .62, 4), ('p', .1050, YL + .0010), ('p', .1030, YL - .0300), ('c', .0560, YL - .1450, -.13, 3), ('p', .0008, YL - .1520), h=.0012)
APC = f.perfil(('p', .0215, .070), ('p', .0275, .0705), ('r', .0275, .0860, .55, 2), ('p', .0205, .0885), ('p', .0265, .6500), ('r', .0265, .6590, .60, 2), ('c', .0300, .6660, .20, 1), ('r', .0320, .6900, .42, 3), ('p', .0300, .6930), h=.0012)     # (a small column of the great wall's own kind, on its stone foot: it grows upward)
KAP = (YB_ + .0005 - .070) / (.6930 - .070)     # (it reaches the slab)


def meio_furado(y, d_, x0, r, xs, n=32, k=.0016):
    """Half the slab's upper face (x from 0 to xs) with its round well: a square ring about it, plain quads for the rest; its uv the plane's own."""
    l = d_ / 2; c = np.unique(np.concatenate([np.linspace(0, TAU, n + 1)[:-1], np.arange(4) * TAU / 4 + PI / 4])); c = np.concatenate([c, [c[0] + TAU]]); s_, k_ = np.sin(c), np.cos(c); e = l / np.maximum(np.abs(s_), np.abs(k_)); A_ = np.stack([x0 + r * s_, 0 * c + y, r * k_], -1); B_ = np.stack([x0 + e * s_, 0 * c + y, e * k_], -1); g = [f.grade(np.stack([A_, B_], 1))]
    for a, b in ((0, x0 - l), (x0 + l, xs)): X, Z = np.meshgrid([a, b], [l, -l], indexing='ij'); g.append(f.grade(np.stack([X, 0 * X + y, Z], -1)))
    m = f.junta(*[f.Malha(q.V, q.tri()) for q in g]); T_ = m.tri(); nn = np.cross(m.V[T_[:, 1]] - m.V[T_[:, 0]], m.V[T_[:, 2]] - m.V[T_[:, 0]]); m.F = np.where(nn[:, 1:2] < 0, T_[:, ::-1], T_); m.N = np.tile([0., 1, 0], (len(m.V), 1)); m.uv = np.stack([m.V[:, 0], l - m.V[:, 2]], 1); fx_, fz = m.V[:, 0] > xs - 1e-6, np.abs(m.V[:, 2]) > l - 1e-6
    m.V[:, 0] += fx_ * (.0045 - k); m.V[:, 2] -= np.sign(m.V[:, 2]) * fz * k; m.V[:, 1] -= (fx_ | fz) * k; return m     # (its border meets the edge of the slab, eased by k: no crack all round)
_COSTA = []


def folha_costa(ppm):
    """The sideboard's back, half of it (the other is its mirror): a sea that swells from the end to the middle and breaks there about the sun."""
    w, h = ACW / 2, ACH; F = folha(w, h, ppm, '#e0ab4e', False, 131, .5); X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; tudo = np.zeros_like(F.z); q = lambda a, b: np.clip(np.minimum(Y - a, b - Y) * F.py + .5, 0, 1).astype(F32)
    R = .162; cy = .124; pol = lambda r, b: (r * math.sin(b), cy + r * math.cos(b)); petala = lambda n, a, b, larg, g0=0.: forma(F, *[curva([pol(a, z), pol(a + (b - a) * .45, z - larg), pol(a + (b - a) * .80, z - larg * .80), pol(b, z), pol(a + (b - a) * .80, z + larg * .80), pol(a + (b - a) * .45, z + larg)], 8, True) for z in np.arange(n) * TAU / n + g0]); disco_ = lambda k: discos_(F, [(0, cy, R * k)])
    m = disco_(1.); _alto(F, m, .0072, .0075, base=.0030, sombra=0); _tinge(F, m, '#a63a2a'); tudo = np.maximum(tudo, m); m = disco_(.905); F.z = np.where(m > .5, .0052, F.z); _tinge(F, m, CAL2)      # (the great sun, half out of the sea: a red rim, gilt rays on lime, a blue ring of foam, its heart)
    q_ = petala(16, R * .47, R * .800, .052, TAU / 32); _alto(F, q_, .0022, .004, base=.0052); _tinge(F, q_, '#a63a2a'); q_ = petala(16, R * .47, R * .872, .118); _alto(F, q_, .0052, .007, base=.0058); _doura(F, q_); q_ = petala(16, R * .54, R * .800, .018); _risca(F, q_, .0012)
    for k, c, z_ in ((.500, '#a63a2a', .0088), (.476, '#2e6c8e', .0096)): m = disco_(k); _alto(F, m, z_ - .0052, .003, base=.0052, sombra=.25 if k == .5 else 0); _tinge(F, m, c)
    q_ = discos_(F, [(*pol(R * .405, b), R * .034) for b in np.arange(20) * TAU / 20]); _alto(F, q_, .0022, R * .03, base=.0096, sombra=0); _tinge(F, q_, CAL2); m = disco_(.322); _alto(F, m, .0062, R * .30, base=.0092); _doura(F, m); q_ = petala(8, R * .09, R * .270, .20) * 1; q_ = q_ * np.clip((.0011 - F.dist(q_, teto=.003)) * F.px + .5, 0, 1); _risca(F, q_, .0011); q_ = disco_(.072); _alto(F, q_, .0030, R * .06, base=.0155); _tinge(F, q_, '#a63a2a', 1, .4)
    for a, r in ((.622, .0270), (.528, .0400), (.398, .0580), (.232, .0800), (.0830, .0360)): v = _vaga(F, a, .016 + r * 1.02, r, True); tudo = np.maximum(tudo, v)
    ch = .0200 + .0060 * np.cos(X / w * PI); g = q(-1, ch); _alto(F, g, .0085, .008, base=.004); _tinge(F, g, '#a63a2a'); _tinge(F, q(ch - .0085, ch - .0052), CAL2); _tinge(F, q(-1, .0050), '#2e6c8e'); tudo = np.maximum(tudo, g)
    n = 3; e = lambda M_: nd.distance_transform_edt(M_) / (F.px / n); T_ = tudo[::n, ::n] > .5; k = np.pad(np.concatenate([T_[:, ::-1], T_], 1), 70); f1 = (e(e(~k) < .0190) > .0112)[70:-70, 70:-70]; f1 = nd.zoom(f1.astype(F32), (F.ny / f1.shape[0], F.nx * 2 / f1.shape[1]), order=1) > .5; XX = np.concatenate([-X[::-1], X]); f1 |= Y < .012; f1 = f1 & (np.abs(XX) < w - .0012) & (Y < h - .0015) & (Y > .0006)
    D = (nd.distance_transform_edt(np.pad(f1, 1)) - nd.distance_transform_edt(np.pad(~f1, 1, constant_values=True)))[1:-1, 1:-1] / F.px; D = nd.gaussian_filter(D, .0026 * F.px); lab, _ = nd.label(D > 0); c_ = np.bincount(lab.ravel()); c_[0] = 0; D = np.where((lab == c_.argmax()) | (D <= 0), D, -.001)[:, F.nx:]; cam = (tudo < .5) & (D > 0); F.z = np.where(cam, .0025 * np.clip(D / .004, 0, 1), F.z)
    lb = np.clip(np.minimum(D - .0022, .0078 - D) * F.px + .5, 0, 1).astype(F32); F.z = np.where(lb > .5, np.maximum(F.z, .0025 + .0042 * np.sqrt(np.clip(1 - ((D - .0050) / .0029) ** 2, 0, 1))), F.z); _tinge(F, (np.clip(np.minimum(D - .0074, .0092 - D) * F.px + .5, 0, 1) * (tudo < .5)).astype(F32), PRETO, .9, .55); _tinge(F, lb, VERM, 1, .42)
    B_ = nd.gaussian_filter(F.z, .0030 * F.px); F.z = F.z - B_; velha(F, k=.05); F.r = np.where(F.m > .5, .28, F.r); return F, D, B_


def _costa(quinas=150, miolo=26, fina=1):
    """Half of the back, sawn along its outline."""
    F, D, B_ = _COSTA; s = max(1, int(F.ss)); w = ACW / 2; al, lv = chapa(B_[::s, ::s], D[::s, ::s], w, ACH, ACE, quinas, miolo); mv = at(w / 2, YL - .0015, ACZ)
    T_ = lv.tri(); c = lv.V[T_]; dentro = (np.abs(c[..., 0] + w / 2) < .0012).all(1) | (c[..., 1] < .0016).all(1); lv = f.Malha(lv.V, T_[~dentro], uv=lv.uv, N=lv.N); lv.V[np.abs(lv.V[:, 0] + w / 2) < .0012, 0] = -w / 2; return al.move(mv), lv.move(mv)


def _aparador(tam):
    O = Obra(); ap = 'aparador-tacas'; par = lambda nome, al, lv, vz, lo, **q: O.add(ap, nome, al, lv, vz, longe=lo, **{**dict(gaiola=.006), **q}); _COSTA[:] = _COSTA or folha_costa(1000)
    corte(O, ap, 'ap-pe', APW, .070, APD, .035, r=.008, biz=.006, faces='XYZ', peso=.5); corte(O, ap, 'ap-aba', APW, YL - YB_, APD, (YL + YB_) / 2, r=.007, biz=.0055, faces='XZ', peso=1.05)
    sob = lambda x0, x1, z0, z1: f.placa(x1 - x0, z1 - z0, 2, 2).move(at((x0 + x1) / 2, YB_, (z0 + z1) / 2, 0, PI / 2)); l_ = APD / 2; q = [sob(0, APW / 2 - .005, BZ - .004, l_ - .005), sob(BWA / 2 - .004, APW / 2 - .005, -l_, BZ - .004), sob(0, BWA / 2 - .004, -l_, -l_ + .016)]
    for j, g in enumerate(q): g.uv = g.uv + [0, 1.0 * j]
    par('ap-sob', f.junta(*[g.copia() for g in q]), f.junta(*q), [I4, EX], 'igual', peso=.55)      # (under the slab, only where it goes past the body: the wells come down through the rest)
    pl = f.placa(BWA / 2, YB_ - .070, 110, 104, relevo=_moldura_ap); M_ = at(BWA / 4, .070 + (YB_ - .070) / 2, BZ); par('ap-corpo', pl.move(M_), f.placa(BWA / 2, YB_ - .070, 2, 2).move(M_), [I4, EX], 'igual', peso=1.0); ld = BZ + APD / 2 - .012; pl = f.placa(ld, YB_ - .070, 60, 104, relevo=lambda X, Y: _moldura_ap(X, Y, ld)); M_ = at(BWA / 2, .070 + (YB_ - .070) / 2, BZ - ld / 2, PI / 2); par('ap-lado', pl.move(M_), f.placa(ld, YB_ - .070, 2, 2).move(M_), [I4, EX], 'igual', peso=.75)
    q = [f.placa(w_, b - a, 2, 2).move(at(0, (a + b) / 2, z_, PI)) for w_, a, b, z_ in ((BWA, .070, YB_, -l_ + .012), (APW - .010, 0, .070, -l_), (APW - .010, YB_, YL, -l_))]
    for j, g in enumerate(q): g.uv = g.uv + [0, 1.0 * j]
    par('ap-tras', f.junta(*[g.copia() for g in q]), f.junta(*q), None, 'igual', peso=.10, sombra=False)
    P, C = APC; volta(O, ap, 'ap-coluna', APC, 12, [1, 2, 4, 5, 8, 10, 12], [at(s * x, 0, BZ + .012, a) @ np.array([[1, 0, 0, 0], [0, KAP, 0, .070 * (1 - KAP)], [0, 0, 1, 0], [0, 0, 0, 1.]]) for x in AXC for s, a in ((1, 0), (-1, 0))], k=150, peso=.95)
    tp = meio_furado(YL, APD, FUX, .1335, APW / 2 - .0045, 32); par('ap-tampo', tp.copia(), tp, [I4, EX], meio_furado(YL, APD, FUX, .1335, APW / 2 - .0045, 16, 0), peso=.85); volta(O, ap, 'ap-poco', POCO, 32, [0, 2, 4, 7, 9, 11], [at(s * FUX) for s in S2], k=220, peso=.95, gaiola=.006)
    al, lv = _costa(150, 26); lo = _costa(46, 9)[1]; par('ap-costa', al, lv, [I4, EX], None, peso=.95, gaiola=.016); return O.grava(tam, mascaras=MASC)


def _moldura_ap(X, Y, w=BWA / 2):
    """The front's own relief: two sunk panels between their rails."""
    h = YB_ - .070; y = Y + h / 2; b = np.minimum(y - .040, h - .040 - y); x = X + w / 2; c = np.minimum(np.abs(x - .2200) - .030, .605 - x) if w > .5 else np.minimum(x - .020, w - .034 - x); return -.0075 * f.passo(-.0015, .0035, np.minimum(b, c))


# ------------------------------ its painters ------------------------------
def garca(T, x, y, k, vira=False, cor=AZUL, seed=0):
    """A wader in the shallows: the neck one line with the back, the long bill low, a crest of two feathers, one leg drawn up."""
    pe = '#a63a2a'; pr = '#201c1a'
    with T.em(x, y, k, vira):
        T.l(curva([(.10, .46), (.105, .24), (.060, .02)], 8), [.034, .024, .022], pe); T.l([(.060, .02), (.165, -.004)], .018, pe); T.l([(.060, .02), (-.020, .0)], .016, pe); T.l([(.060, .02), (.075, -.020)], .014, pe); T.l(curva([(.0, .47), (.045, .335), (-.075, .270)], 7), [.032, .024, .020], pe); T.l([(-.075, .270), (-.018, .205)], .016, pe); T.l([(-.075, .270), (-.055, .195)], .013, pe)
        T.l(curva([(-.140, 1.050), (-.02, 1.075), (.110, 1.010)], 9), [.022, .018, .004], cor); T.l(curva([(-.135, 1.035), (-.03, 1.030), (.060, .945)], 9), [.020, .015, .004], cor)
        corpo = curva([(.560, .300), (.330, .400), (.130, .555), (-.020, .660), (-.090, .735), (-.085, .850), (-.080, .965), (-.125, 1.045), (-.205, 1.060), (-.262, 1.020), (-.268, .985), (-.215, .975), (-.180, .935), (-.190, .850), (-.235, .740), (-.232, .610), (-.150, .480), (-.010, .400), (.180, .350), (.380, .310)], 7, True); T.f(corpo, CAL2, pr, .019)
        T.f(curva([(-.258, 1.030), (-.480, .965), (-.560, .925), (-.480, .940), (-.262, .990)], 6, True), '#d9a441', pr, .013); T.l([(-.262, 1.008), (-.500, .946)], .005, pr)
        asa = curva([(-.045, .610), (.060, .615), (.215, .530), (.400, .400), (.600, .225), (.440, .300), (.270, .365), (.090, .420), (-.035, .490)], 7, True); T.f(asa, cor, pr, .017)
        with T.corte(asa):
            for i in range(8): T.l(curva([(.010 + .075 * i, .640 - .055 * i), (.055 + .080 * i, .520 - .045 * i), (.150 + .080 * i, .400 - .045 * i)], 6), [.005, .014, .007], '#a9c6cc')
        T.l(curva([(-.040, .596), (.070, .596), (.220, .512), (.420, .370)], 9), .018, pe); T.d(-.200, 1.022, .019, pr, None); T.d(-.196, 1.027, .006, CAL2, None)
        [T.l(curva([(-.205 + .012 * i, .565 + .034 * i), (-.150 + .008 * i, .572 + .034 * i)], 4), .009, cor) for i in range(6)]


def d_ap_frente(dens):
    """Half the front (its mirror the other): in the middle a great lily tree over the water on the deep blue; at the side a wader before the reeds that the wind leans, on lime."""
    w, h = BWA / 2, YB_ - .070; F = folha(w, h, dens * 1.35, VERM, seed=141, asp=.52); T = Tela(F, larg=.0026); R = lambda a, b, y0, y1: [(a, y0), (b, y0), (b, y1), (a, y1)]; T.f(R(-.1, .190, .040, h - .040), MAR[1], None); T.f(R(.250, .605, .040, h - .040), CAL, None); T.assenta(vario=.08, treme=.0008, seed=1)
    T = Tela(F, larg=.0026)
    with T.corte(R(-.1, .1885, .0415, h - .0415)):     # (the lily tree: three tiers of volutes that open one out of another, buds between)
        x = np.linspace(-.05, .2, 60); T.f(np.vstack([np.stack([x, .118 + .006 * np.sin(x * 46)], 1), [(.2, 0), (-.05, 0)]]), '#efe3c8', None); [T.l(np.stack([x, .105 - .020 * k + .005 * np.sin(x * 46 + k)], 1), .0036, c) for k, c in ((0, AZUL), (1, CEU), (2, AZUL))]
        T.l([(0, .10), (0, .34)], .016, '#46613f')
        for a, L, c in ((.42, .150, '#5d7d55'), (.74, .165, '#7f9a5e'), (1.05, .135, '#5d7d55')): P, W = folha_doce(L, .0135, a, 26); T.f(fita(P + [.003, .108], W, (0, 0)), c, '#26331f', .0016); T.l(P[4:-5] + [.003, .108], [.001, .0016, .0006], '#c6d0a4')
        for y, k, c in ((.196, .1240, CAL2), (.336, .1040, '#e9b48f'), (.452, .0840, CAL2)): lirio_pote(T, 0, y, k, 0, c, VERM if c == CAL2 else AZUL, OCRE)
        [T.d(x_, y_, r_, OCRE, None) for x_, y_, r_ in ((.158, .520, .0062), (.128, .566, .0050), (.166, .425, .0050), (.168, .235, .0050))]
    T.assenta(vario=.10, treme=.0008, grosso=.00035, seed=2); T = Tela(F, larg=.0024)
    with T.corte(R(.2515, .6035, .0415, h - .0415)):
        x = np.linspace(.24, .62, 90); y = .165 + .0050 * np.sin((x - .25) * 36); T.f(np.vstack([np.stack([x, y], 1), [(.62, 0), (.24, 0)]]), CEU, None); T.l(np.stack([x, y], 1), .0048, CAL2); T.l(np.stack([x, y + .0065], 1), .0030, AZUL)
        for k in range(4): T.l(np.stack([x, .142 - .026 * k + .0045 * np.sin((x - .25) * 36 + .7 * k)], 1), .0042, CAL2 if k % 2 == 0 else AZUL)
        r = np.random.default_rng(12)
        for i, (x0, H, v) in enumerate(((.590, .400, .115), (.562, .350, .120), (.545, .285, .115), (.520, .235, .100), (.602, .300, .085), (.270, .170, .040), (.284, .120, .040))):    # (the reeds)
            P = curva([(x0, .13), (x0 - v * .16, .13 + H * .50), (x0 - v * .58, .13 + H * .84), (x0 - v, .13 + H)], 14); T.l(P, [.0062, .0052, .0036], '#46613f'); n = len(P)
            for j, s in ((n // 4, -1), (n // 2, 1), (int(n * .70), -1)): q = P[j]; L = H * (.30 - .10 * j / n); T.f(fita(curva([q, q + [s * L * .30 - L * .12, L * .34], q + [s * L * .62 - L * .38, L * .40]], 8), [.0014, .0072, .0050, .0008]), '#5d7d55' if s > 0 else '#7f9a5e', '#33452f', .0010)
            t_ = f.nrm(P[-1] - P[-3]); T.f(fita(np.stack([P[-1] - t_ * .010, P[-1] + t_ * .010, P[-1] + t_ * .038]), [.0060, .0135, .0030]), (VERM, '#c8803a')[i % 2], '#201c1a', .0018)
        garca(T, .426, .112, .285); [T.l(curva([(.436 + a - .032, .114 + b), (.436 + a, .107 + b), (.436 + a + .036, .115 + b)], 6), .0036, CAL2) for a, b in ((0, .002), (-.010, -.013))]
    T.assenta(vario=.10, treme=.0008, grosso=.00035, seed=3)
    for a, b in ((-.1, .190), (.250, .605)): T.l([(a, .040), (b, .040), (b, h - .040), (a, h - .040), (a, .040)], .0064, OCRE)
    T.assenta(vario=.06, treme=.0005, seed=4); y = np.arange(-1, 40)
    for yb, s in ((.019, 1), (h - .019, -1)): q = discos_(F, [(i * .0272 + .0136, yb, .0060) for i in y]); F.poe(q, .0014, 'redondo', .004, 'soma'); F.pinta(q, CAL2, 1); q = discos_(F, [(i * .0272 + .0136, yb, .0022) for i in y]); F.pinta(q, AZUL, 1)
    fitas(F, (.0035, .0060, OCRE), (.0320, .0345, OCRE), (h - .0345, h - .0320, OCRE), (h - .0060, h - .0035, OCRE)); return velha(F, k=.06)


def d_ap_aba(dens):
    """The slab's edge: cockles in low relief on the blue, a pearl between each two."""
    h = YL - YB_; n = 14; w = n * h * .92; u = w / n; F = folha(w, h, dens * 1.35, CAL2, True, 143, .50); fitas(F, (0, .0085, VERM), (.0100, .0122, OCRE), (.0122, h - .0122, AZUL), (h - .0122, h - .0100, OCRE), (h - .0085, h, VERM)); R = .0225; cy = .0215
    for i in range(-1, n + 1):
        x = (i + .5) * u; a = np.linspace(-1.30, 1.30, 60); r = R * (1 + .045 * np.abs(np.cos(a / 2.6 * PI * 7))); q = np.stack([x + r * np.sin(a), cy + r * np.cos(a) * 1.12], 1); m = forma(F, np.vstack([q, [(x + R * .30, cy - R * .34), (x + R * .46, cy - R * .40), (x + R * .40, cy - R * .56), (x - R * .40, cy - R * .56), (x - R * .46, cy - R * .40), (x - R * .30, cy - R * .34)]])); F.poe(m, .0030, 'redondo', .012, 'soma'); F.pinta(m, '#f1dcb4' if i % 2 else '#e9b48f', 1); s = F.mascara(lambda c, p: [c.drawPath(fita(np.array([[x + R * .20 * math.sin(b), cy - R * .20], [x + R * .98 * math.sin(b), cy + R * 1.02 * math.cos(b)]]), .0011), p) for b in np.linspace(-1.05, 1.05, 7)]); F.z -= s * F32(.0008); F.pinta(s, '#8a3a26', .85)
        o = discos_(F, [(x + u / 2, h / 2, .0052)]); F.poe(o, .0022, 'redondo', .005, 'soma'); of.ouro(F, o)
    F.r = np.where(F.m > .5, .28, F.r); return velha(F, k=.06)


def d_ap_tampo(dens):
    """Half the slab from above: gypsum with its veins, a red line and a blue about it, a ring of waves running round the well."""
    w, h = APW / 2, APD; F = folha(w, h, dens * 1.25, '#eadcc0', seed=145, asp=.36); Y, X = np.mgrid[0:F.ny, 0:F.nx].astype(F32); X = (X + .5) / F.px; Y = (F.ny - Y - .5) / F.py; G = np.stack([X, Y, 0 * X], -1); ve, nu = t.ruido(G, .028, 5, 4, 1.), t.ruido(G, .17, 9, 3); vv = np.abs(np.mod(X * 6.2 + Y * 4.1 + ve * 2.4, 1) - .5); F.c *= (.88 + .24 * nu)[..., None].astype(F32); F.pinta(np.clip((.050 - vv) / .046, 0, 1).astype(F32), '#a98d6c', .42)
    T = Tela(F, larg=.0018); q = lambda e, c, l: T.l([(-.1, e), (w - e, e), (w - e, h - e), (-.1, h - e)], l, c); q(.0150, VERM, .0062); q(.0225, AZUL, .0026); cx, cy = FUX, h / 2; a = np.linspace(0, TAU, 140, endpoint=False); C_ = lambda R: np.stack([cx + R * np.cos(a), cy + R * np.sin(a)], 1); T.f(C_(.1950), VERM, None); T.f(C_(.1900), CAL2, None); T.f(C_(.1868), AZUL, None); n = 22; V = vaga(0, 0, 0, 1, 1)
    for e in range(n + 1): an_, ra = (V[:, 0] + e) * TAU / n, .1420 + V[:, 1] * .0360; T.f(np.stack([cx + ra * np.cos(an_), cy + ra * np.sin(an_)], 1), CAL2, None); S_ = curva([(.12, .02), (.38, .20), (.53, .50), (.62, .36), (.80, .04)], 5, True); an_, ra = (S_[:, 0] + e) * TAU / n, .1420 + S_[:, 1] * .030; T.f(np.stack([cx + ra * np.cos(an_), cy + ra * np.sin(an_)], 1), CEU, None)
    T.f(C_(.1425), CAL2, None); T.f(C_(.1385), VERM, None); [T.f(poe_oval(.085 * math.cos(b), cy + .085 * math.sin(b), .034, .0125, b), CAL2 if i % 2 else AZUL, '#6f2318', .0016) for i, b in enumerate(np.arange(17) * TAU / 16)] if 0 else None
    T.assenta(vario=.12, treme=.0009, grosso=.0002, seed=6); return velha(F, k=.09)


def d_ap_coluna(dens, S_):
    """The small column unrolled: red, a slanting flame of blue between ochre threads at its waist and head, the black cushion."""
    w, h = TAU * .0265, S_[-1]; F = folha(w, h, dens * 1.3, VERM, True, 147, .42); y0, y1 = S_[4], S_[5]
    for a in (y0 + (y1 - y0) * .10, y0 + (y1 - y0) * .80): n = 5; u = w / n; fitas(F, (a, a + .052, AZUL)); q = forma(F, *[[(i * u, a), ((i + .5) * u, a), ((i + 1.5) * u, a + .052), ((i + 1.) * u, a + .052)] for i in range(-2, n + 1)]); F.pinta(q, CAL2, 1); fitas(F, (a - .0055, a - .0015, OCRE), (a + .0535, a + .0575, OCRE))
    return velha(F, k=.06)


@feito
def festa_aparador(tam=TAM):
    """The sideboard's own picture."""
    O, m, d = assado('festa_aparador', lambda: _aparador(tam)); T = Mao(O, m, d); _COSTA[:] = _COSTA or folha_costa(1000); GS = ('ap-pe', 'ap-aba', 'ap-sob', 'ap-tampo', 'ap-poco', 'ap-tras'); de = lambda *n: T.de(*n).astype(F32); T.cal('ap-corpo', 'ap-lado', 'ap-costa'); T.poe(t.marmore(T, '#eadcc4', '#a98d6c', .26, .46, .34, .4, 3, .06), de(*GS)); h = YB_ - .070; s_ = m['s']; Sc, So = marcos(APC), marcos(POCO)
    Fa = d_ap_frente(d); T.cola('ap-corpo', Fa, lambda P, N: (P[:, 0], P[:, 1] - .070)); T.cola('ap-lado', Fa, lambda P, N: (.605 - (BZ - .028 - P[:, 2]) * (.355 / (BZ + APD / 2 - .012 - .054)), P[:, 1] - .070)); Fb = d_ap_aba(d); T.cola('ap-aba', Fb, lambda P, N: (np.where(N[:, 0] > .6, APW / 2 + APD / 2 - P[:, 2], P[:, 0]), P[:, 1] - YB_), lambda P, N: np.abs(N[:, 1]) < .6); T.pinta('#cfae86', 'ap-sob')
    Ft = d_ap_tampo(d); T.cola('ap-tampo', Ft, lambda P, N: (P[:, 0], APD / 2 - P[:, 2]), lambda P, N: N[:, 1] > .5); T.cola('ap-coluna', d_ap_coluna(d, Sc), lambda P, N: (np.mod(np.arctan2(P[:, 0], P[:, 2]), TAU) * .0265, P[:, 3])); c = de('ap-coluna'); tinge(T, '#ded0b6', c * fx(T, s_, -1, Sc[4] - .0004), .5); doura(T, c * fx(T, s_, Sc[5], Sc[7])); tinge(T, '#2a2422', c * fx(T, s_, Sc[8] - .0006, 9), .34)
    p = de('ap-poco'); tinge(T, VERM, p * fx(T, s_, -1, So[5]), .36); tinge(T, '#c98a5a', p * fx(T, s_, So[6], 9), .62); q = (T.P[..., 1] - (YL - .152)) / .15; T.cor *= (1 - .55 * p * (s_ > So[6]) * (1 - np.clip(q, 0, 1)) ** .7)[..., None].astype(F32); a = np.arctan2(T.P[..., 0], T.P[..., 2]); tinge(T, CAL2, p * np.clip((.0052 - np.hypot((np.mod(a * 16 / TAU, 1) - .5) * TAU * .121 / 16, s_ - So[2] - .001)) * d + .5, 0, 1), .4)
    Fc = _COSTA[0]; T.pinta(VERM, 'ap-costa', rug=.45); T.cola('ap-costa', Fc, lambda P, N: (P[:, 0], P[:, 1] - YL + .0015), lambda P, N: np.abs(N[:, 2]) > .5); tinge(T, VERM, de('ap-pe') * fx(T, T.P[..., 1], .052, .061) * (np.abs(T.NO[..., 1]) < .6)); tinge(T, AZUL, de('ap-pe') * fx(T, T.P[..., 1], .044, .0475) * (np.abs(T.NO[..., 1]) < .6)); lascas(T, 'ap-aba', 'ap-corpo', 'ap-costa')
    a, n, o = T.fecha(.42, .12, ao=.78); print('  níveis', {k: [len(x[3]) for x in O.lods(k)] for k in O.de}, flush=True); guarda('festa_aparador', dict(festa_aparador=dict(t=(a, n, o))), {'aparador-tacas': dict(lods=afasta(O.lods('aparador-tacas')), anc=ANC_AP)})
ANC_AP = dict(apoio1=(0, YL, FOLGA + .02, .42, .34), nicho1=(-FUX, YL - .127, FOLGA, .18, .30, .18), nicho2=(FUX, YL - .127, FOLGA, .18, .30, .18))   # (a jug hangs in the well by its belly, its foot a hand's breadth above the bottom: at this height nothing of it goes through the clay)
# ============================== THE HOUSE'S OWN: THE CHAIR, THE BENCH, THE EATING MAT, THE LOOM ==============================
BW, BD, BH = 1.10, .36, .45; TEX = .555; TL = .94; CEW, CEH, CEE = .206, .300, .020; PBW, PBH, PBE = .150, .398, .070     # (the bench; the loom's posts, its web; half the chair's back board; half the bench's foot)
CADP = f.perfil(('p', .0008, 0), ('p', .0135, 0), ('r', .0145, .0130, .45, 2), ('p', .0105, .0185), ('r', .0105, .0275, .9, 2), ('p', .0165, .1500), ('p', .0210, .2900), ('p', .0165, .3560), ('r', .0165, .3680, .8, 2), ('p', .0205, .3740), ('p', .0205, .4460), ('r', .0008, .4590, .35, 2), h=.0011)     # (the front leg)
CADC = f.perfil(('p', .0008, 0), ('p', .0135, 0), ('r', .0145, .0130, .45, 2), ('p', .0105, .0185), ('r', .0105, .0275, .9, 2), ('p', .0165, .1500), ('p', .0210, .2900), ('p', .0165, .3560), ('r', .0165, .3680, .8, 2), ('p', .0205, .3740), ('p', .0205, .4460), ('r', .0165, .4620, .8, 2), ('p', .0180, .6000), ('p', .0135, .8200), ('r', .0135, .8310, .9, 2), ('p', .0098, .8350), ('r', .0062, .8740, .50, 5), ('p', .0008, .9000), h=.0011)     # (the back one, that goes on up to a bud)
CPOS = [(0, 0, -.012), (0, .20, .003), (0, .45, 0), (0, .66, -.020), (0, .900, -.040)]
VIGA = f.perfil(('p', .0290, 0), ('p', .0290, .5700), ('r', .0290, .5850, .85, 2), ('p', .0215, .5900), ('p', .0200, .6040), ('r', .0170, .6560, .62, 3), ('p', .0008, .6600), h=.0014); RODA = f.perfil(('p', .0070, -.0105), ('p', .0355, -.0120), ('r', .0355, .0120, .30, 3), ('p', .0070, .0105), h=.0008); BALUS = f.perfil(('p', .0085, 0), ('p', .0125, .100), ('p', .0125, .1020), ('p', .0085, .2020), h=.002)
_CAD, _PEB, _TRE = [], [], []


def sai_folha(F, D):
    """A cut board's sheet, ready: its broad relief for the sculpted plate, the fine one for the paint."""
    B_ = nd.gaussian_filter(F.z, .0028 * F.px); F.z = F.z - B_; velha(F, k=.06); return F, D, B_


def dentro_de(F, m): return (nd.distance_transform_edt(np.pad(m, 1)) - nd.distance_transform_edt(np.pad(~m, 1, constant_values=True)))[1:-1, 1:-1] / F.px


def espelhado(F, m): D = dentro_de(F, np.concatenate([m[:, ::-1], m], 1)); return nd.gaussian_filter(D, .0016 * F.px)[:, F.nx:]


def solda(V, N, ang=50):
    """The strips of a sawn edge, cut apart for the picture, shaded as one: the normals that meet at a point within ang degrees become one; where the two halves of the board meet they look straight out."""
    g = np.unique(np.round(V * 2e4).astype(int), axis=0, return_inverse=True)[1].ravel(); N = f.nrm(((g[:, None] == g[None]) & (N @ N.T > math.cos(math.radians(ang)))).astype(float) @ N); q = (np.abs(V[:, 0]) < 1e-5) & (np.abs(N[:, 1]) > .7); N[q, 0] = 0; return f.nrm(N)


def meia_chapa(FDB, w, h, esp, quinas, miolo, pe=1, tol=.0011):
    """Half of a cut board whose mirror image makes the whole: nothing drawn where the two meet, nor under its foot."""
    F, D, B_ = FDB; s = max(1, int(F.ss)); al, lv = chapa(B_[::s, ::s], D[::s, ::s], w, h, esp, quinas, miolo, tol=tol); T_ = lv.tri(); c = lv.V[T_]; fora = (np.abs(c[..., 0] + w / 2) < .0014).all(1) | ((c[..., 1] < .0016).all(1) if pe else False); lv = f.Malha(lv.V, T_[~fora], uv=lv.uv, N=lv.N); lv.V[np.abs(lv.V[:, 0] + w / 2) < .0014, 0] = -w / 2; mv = at(w / 2); al, lv = al.move(mv), lv.move(mv)
    k = int((np.abs(lv.N[:, 2]) < .5).sum()); al.N = al.normais(); al.N[-k:] = solda(al.V[-k:], al.N[-k:]); lv.N[-k:] = solda(lv.V[-k:], lv.N[-k:]); return al, lv


def folha_encosto(ppm):
    """The chair's back, half of it: a hill between two others, a bird that comes to the myrtle."""
    F = folha(CEW, CEH, ppm, CAL, False, 151, .5); X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; L = .236 + .048 * np.exp(-(X / .060) ** 2) + .022 * np.exp(-((X - .165) / .050) ** 2) - .012 * np.exp(-((X - .100) / .035) ** 2); m = np.broadcast_to((Y < L) & (X[None] < CEW - .0008) & (Y > .0004), F.z.shape); D = espelhado(F, m); b = lambda a, c: np.clip(np.minimum(D - a, c - D) * F.px + .5, 0, 1).astype(F32) * (Y > .020)
    T = Tela(F, larg=.0016); terra(F, .040, .0045, .13, OCRE, .6, .5); T = Tela(F, larg=.0016); murta(T, curva([(.0, .038), (.001, .120), (.0, .200), (.0, .262)], 22), .0155, .0200, 3); murta(T, curva([(.0, .080), (.028, .118), (.040, .165)], 14), .0140, .0180, 5); murta(T, curva([(.172, .036), (.170, .090), (.152, .128)], 14), .0130, .0160, 8); murta(T, curva([(.174, .050), (.176, .120), (.166, .196)], 14), .0130, .0155, 9)
    andorinha(T, .108, .152, .046, .25, True); T.assenta(vario=.10, treme=.0006, grosso=.00035, seed=4); _tinge(F, b(-1, .0105), VERM, 1, .42); _tinge(F, b(.0105, .0125), PRETO, .9); _tinge(F, b(.0165, .0195), AZUL, 1); F.z += (np.clip(D / .012, 0, 1) < 1) * F32(.0) + b(-1, .0105) * F32(.0012); _tinge(F, (Y < .016) * np.ones_like(F.z), VERM, 1, .5); return sai_folha(F, D)


def folha_pe_banco(ppm):
    """The bench's foot, half of it: drawn in at the waist like the altars of these people, a lily under a double line."""
    F = folha(PBW, PBH, ppm, CAL, False, 153, .55); X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; q = np.clip((Y - .040) / .310, 0, 1); L = .144 - .062 * np.sin(PI * q) ** .85; L = np.where(Y > .355, .144, np.where(Y < .034, .148, L)); D = espelhado(F, (X[None] < L) & (Y > .0004) & (Y < PBH - .0004)); b = lambda a, c: np.clip(np.minimum(D - a, c - D) * F.px + .5, 0, 1).astype(F32); fa = lambda a, c: np.clip(np.minimum(Y - a, c - Y) * F.py + .5, 0, 1).astype(F32) * np.ones_like(F.z)
    terra(F, .080, .0055, .20, OCRE, PI / 2, .7); T = Tela(F, larg=.0020)
    for a, L_ in ((.72, .120), (.38, .150), (1.05, .085)): P, W = folha_doce(L_, .0110, a, 26); T.f(fita(P + [.002, .076], W, (0, 0)), '#5d7d55' if a > .5 else '#7f9a5e', '#33452f', .0014); T.l(P[4:-5] + [.002, .076], [.001, .0014, .0006], '#c6d0a4')
    T.l([(0, .07), (0, .235)], .0066, '#46613f'); lirio_pote(T, .0, .232, .052, 0, AZUL, VERM, CEU); T.assenta(vario=.10, treme=.0007, grosso=.00035, seed=5); _tinge(F, b(-1, .0070) * (Y < .356) * (Y > .032), AZUL, 1); _tinge(F, b(.0070, .0086) * (Y < .356) * (Y > .032), PRETO, .8); _tinge(F, fa(.316, .3205) * (D > .0090), VERM, 1); [_tinge(F, fa(*q_), c, 1) for q_, c in (((-.1, .026), VERM), ((.026, .030), CAL2), ((.360, .366), CAL2), ((.366, 1), VERM))]; F.z += fa(-.1, .032) * F32(.0030) + fa(.358, 1) * F32(.0030); return sai_folha(F, D)


def folha_treno(ppm):
    """The loom's runner, half of its length: its nose turned up a little."""
    w, h = .400, .105; F = folha(w, h, ppm, VERM, False, 155, .5); X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; q = np.clip((X - .300) / .100, 0, 1); lo = .018 * q ** 2; hi = .074 - .010 * np.clip(X / .30, 0, 1) + .016 * q ** 1.6; m = (Y > lo + .0004) & (Y < hi) & (X[None] < w - .0008) & (np.hypot(np.maximum(X - .372, 0), Y - (lo + hi) / 2) < .027 + 9 * (X < .372)); return sai_folha(F, espelhado(F, m))


def _casa(tam):
    O = Obra(); c, b, e, r, p_ = 'cadeira', 'banco', 'esteira-comer', 'tear', 'tear-pano'; _CAD[:] = _CAD or folha_encosto(1500); _PEB[:] = _PEB or folha_pe_banco(1300); _TRE[:] = _TRE or folha_treno(900); lk = lambda nome, FDB, w, h, esp, a, z_: (meia_chapa(FDB, w, h, esp, *a), meia_chapa(FDB, w, h, esp, *z_)[1])
    # the chair: turned legs, the back ones going up to a bud; a rush seat wound over its rails; a board between the posts, its foot in a rail
    volta(O, c, 'cad-perna', CADP, 10, [1, 3, 6, 9, 10, 13, 15], [at(s * .222, 0, .220) for s in S2], k=110, peso=1.1, gaiola=.005); volta(O, c, 'cad-costa', CADC, 10, [1, 3, 6, 9, 11, 14, 16, 18, 22, 26], [at(s * .222, 0, -.206) for s in S2], k=110, feitio=dobra(CPOS), peso=1.1, gaiola=.005)
    O.caixa(c, 'cad-frente', .410, .040, .026, [at(0, .4130, .222)], faces='yZ', biz=.004, r=.005, peso=1.3); O.caixa(c, 'cad-trave', .410, .036, .024, [at(0, .4130, -.206, PI), at(.222, .4130, .007, PI / 2), at(-.222, .4130, .007, -PI / 2), at(0, .5520, -.2150, 0, -.05), at(0, .4149, .2212)], faces='yYzZ', biz=0, r=.005, peso=.8); tubo(O, c, 'cad-travessa', [(-.205, 0, 0), (-.10, 0, 0), (0, 0, 0), (.10, 0, 0), (.205, 0, 0)], [.0080, .0105, .0135, .0105, .0080], 8, 2, [at(s * .222, .165, .007, PI / 2) for s in S2] + [at(0, .115, .220), at(0, .115, -.203)], up=(0, 1, 0), capa=False, peso=.75, k=60, longe=([0, 2], [0, 2, 4, 6, 8], .010))
    def rola(a, L): s = a * (L + .030); q = np.maximum(np.abs(s) - L, 0) / .0175; return np.sign(s) * (np.minimum(np.abs(s), L) + .0175 * np.sin(q)), -.0175 * (1 - np.cos(q))
    def ass(U, V): m_ = lambda a: .55 * a + .45 * np.sin(a * PI / 2); a, b_ = m_(2 * U - 1), m_(1 - 2 * V); x, y1 = rola(a, .2140); z, y2 = rola(b_, .2050); return np.stack([x, .4530 + y1 + y2 - .0110 * np.clip(1 - a * a, 0, 1) * np.clip(1 - b_ * b_, 0, 1) + .0020 * np.exp(-((np.abs(a) - np.abs(b_)) / .05) ** 2) * (1 - np.maximum(a * a, b_ * b_)), z + .007], -1)
    lamina(O, c, 'cad-assento', ass, .488, .470, 9, 9, k=150, ang=80, peso=1.25, longe=None, gaiola=.014)
    (al, lv), lo = lk('enc', _CAD[0:3], CEW, CEH, CEE, (54, 7), (22, 4)); M_ = at(0, .5560, -.2130, 0, -.088); O.add(c, 'cad-encosto', al.move(M_), lv.move(M_), [I4, EX], longe=None, gaiola=.010, peso=1.35)
    # the bench: a plank rubbed by those who sat, on two waisted feet, a rail pinned through them
    furo = lambda q, a, b_: -.0035 * sum(np.exp(-((a - x_) / .17) ** 2) for x_ in (-.33, .02, .36)) * np.exp(-(b_ / .13) ** 2) * (q == 'Y') + 0 * a
    al = f.caixa_alta(BW, .046, BD, .012, .006, furo, 420).move(at(0, BH - .023, 0)); O.add(b, 'ban-tabua', al, f.caixa(BW, .046, BD, .009).move(at(0, BH - .023, 0)), None, longe=f.caixa(BW, .046, BD, 0).move(at(0, BH - .023, 0)), peso=.85, gaiola=.012)
    (al, lv), lo = lk('pe', _PEB[0:3], PBW, PBH, PBE, (60, 5, 1, .0004), (12, 3)); O.add(b, 'ban-pe', al.move(at(y=.004)), lv.move(at(y=.004)), [at(s * .400, 0, 0, s * PI / 2) @ m for s in S2 for m in (I4, EX)], longe=None, gaiola=.012, peso=1.0)
    O.caixa(b, 'ban-longa', .960, .058, .030, em=at(0, .205, 0), faces='xXyYzZ', biz=.004, r=.005, peso=.6); O.caixa(b, 'ban-cunha', .014, .090, .018, [at(s * .4460, .205, 0, 0, 0, s * .05) for s in S2], faces='xXyYzZ', biz=0, r=.003, peso=.8, longe='nada')
    # the mat: thin where the dishes stand, a cord bound round it, a knot at each corner
    pl = f.placa(.386, .386, 40, 40, relevo=lambda X, Y: 0 * X); mp = at(.193, .0200, -.193, 0, -PI / 2); O.add(e, 'est-pano', pl.move(mp), f.placa(.386, .386, 2, 2).move(mp), [I4, EX, EZ, EX @ EZ], longe='igual', peso=1.5); a = np.linspace(-1, 1, 17)[:-1]; Le = .3860; k_ = 100; q = np.linspace(-1, 1, k_ + 1)[:-1]; ar = lambda s: np.sign(s) * np.minimum(np.abs(s), 1); lado = np.concatenate([np.stack([q, 0 * q + 1], 1), np.stack([0 * q + 1, -q], 1), np.stack([-q, 0 * q - 1], 1), np.stack([0 * q - 1, q], 1)]) * Le; n_ = np.linalg.norm(lado, axis=1); lado = lado * np.where(n_ > Le * 1.385, Le * 1.385 / n_, 1)[:, None]; anel(O, e, 'est-corda', np.stack([lado[:, 0], .0118 + .0010 * np.sin(np.arange(len(lado)) * .31), lado[:, 1]], 1), .0112, 7, 24, giro=1, peso=1.0, longe=None, gaiola=.010)
    P = f.perfil(('p', .0008, -.034), ('p', .0100, -.033), ('p', .0070, -.012), ('r', .0070, .002, .75, 2), ('p', .0008, .006), h=.0010); torneado(O, e, 'est-borla', P, 7, [at(sx * .3850, .0110, sz * .3850, math.atan2(sx, sz), -PI / 2 + .02) for sx in S2 for sz in S2], k=60, longe='nada', peso=.9)
    # the loom: two posts on runners, braces, the beam in its forks, the rod that parts the threads and the one that lifts them, lashed on
    O.caixa(r, 'tear-poste', .058, 1.490, .058, [at(s * TEX, .800, -.02) for s in S2], biz=.008, r=.009, faces='xXzZY', peso=.9); (al, lv), lo = lk('tr', _TRE[0:3], .400, .105, .072, (20, 4), (9, 2)); O.add(r, 'tear-pe', al, lv, [at(s * TEX, 0, 0, PI / 2) @ m for s in S2 for m in (I4, EX)], longe=None, gaiola=.010, peso=.7)
    tubo(O, r, 'tear-escora', [(0, .064, .285), (0, .47, .012)], .0165, 8, 1, [at(s * TEX, 0, k * -.02, 0 if k > 0 else PI) for s in S2 for k in S2], up=(1, 0, 0), peso=.7, longe=None, capa=False); volta(O, r, 'tear-viga', VIGA, 12, [0, 1, 3, 5, 7, 9], [at(0, 1.545, .012, 0, 0, -PI / 2), EX @ at(0, 1.545, .012, 0, 0, -PI / 2)], k=90, peso=1.0, gaiola=.009)
    O.caixa(r, 'tear-garfo', .052, .110, .020, [at(s * TEX, 1.545, z, 0, a) for s in S2 for z, a in ((-.034, -.10), (.058, .10))], biz=.004, faces='xXYzZ', peso=.8, longe='nada'); tubo(O, r, 'tear-vara', [(-.615, 0, 0), (.615, 0, 0)], .0135, 8, 1, [at(0, .92, .150), at(0, .440, .032)], up=(0, 1, 0), peso=.8, longe=None); O.caixa(r, 'tear-mao', .030, .030, .175, [at(s * TEX, .891, .080) for s in S2], biz=.004, r=.005, faces='xXyYZ', peso=.7)
    a = np.arange(40) * TAU / 40; laco = np.stack([.0370 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .5, .016 * np.sin(a), .0370 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .5], 1); anel(O, r, 'tear-no', laco, .0075, 4, 10, giro=1, vezes=[at(s * TEX, y, -.02, 0, 0, g * .20) for s in S2 for y, g in ((.440, 1), (.462, -1))], peso=.8, gaiola=.006)
    lamina(O, p_, 'pano', lambda U, V: np.stack([(.5 - U) * TL * (1 - .020 * np.sin(PI * V)), 1.545 - .41 * V, .0415 + .003 * np.exp(-V * 9) + .0045 * np.sin((1 - U) * 9 * TAU) * V ** 2], -1), TL, .41, 10, 3, peso=1.1, longe='igual', gaiola=.010); lamina(O, p_, 'pano-tras', lambda U, V: np.stack([(U - .5) * TL * (1 - .020 * np.sin(PI * V)), 1.545 - .41 * V, .0375 + 0 * U], -1), TL, .41, 4, 1, peso=.5, longe='igual')
    N_ = 38; xs = [((k + .5) / N_ - .5) * TL * .985 for k in range(N_)]; pf, pt = np.linspace(-.420, .420, 8), np.linspace(-.360, .360, 7); cis = lambda x, ps, g=.010: np.array([[1, -(ps[np.abs(ps - x).argmin()] + np.clip(x - ps[np.abs(ps - x).argmin()], -g, g) - x) / .895, 0, x + 1.14 * (ps[np.abs(ps - x).argmin()] + np.clip(x - ps[np.abs(ps - x).argmin()], -g, g) - x) / .895], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
    q = f.reparte(np.array([(0, 1.137, .0430), (0, .92, .1645), (0, .44, .0480), (0, .1915, .058)]), 49); tubo(O, p_, 'fio', q, .0042, 3, 4, [cis(x, pf) for x in xs[::2]], up=(1, 0, 0), k=97, peso=.8, longe=([0, 1, 3, 4], [0, 1]), gaiola=.003, capa=False, sombra=False); tubo(O, p_, 'fio-tras', [(0, 1.137, .0380), (0, .240, -.006)], .0042, 3, 1, [cis(x, pt) for x in xs[1::2]], up=(1, 0, 0), k=24, peso=.8, longe=([0, 1], [0, 1]), gaiola=.003, capa=False, sombra=False)
    P, C = RODA; volta(O, p_, 'peso', RODA, 10, [2, 4, 5], quina=40, vezes= [at(x, .198, .058, .12 * math.sin(x * 40), PI / 2) for x in pf] + [at(x, .198, -.006, .12 * math.cos(x * 40), PI / 2) for x in pt], k=70, feitio=da_mao(.6, .02, .0006, -.02, -.01), peso=1.1)
    g = O.p[-1]._longe[0]; t_ = g.tri(); t_ = t_[f.nrm(np.cross(g.V[t_[:, 1]] - g.V[t_[:, 0]], g.V[t_[:, 2]] - g.V[t_[:, 0]]))[:, 1] > .7]; V = g.V * np.where(np.hypot(g.V[:, 0], g.V[:, 2])[:, None] > .02, [1.17, 0, 1.17], 1); g = f.Malha(V, t_, uv=g.uv); O.p[-1].de_longe(f.junta(g, g.move(np.diag([1., -1, 1, 1]))))     # (from afar a weight is two shallow cones, closed behind too)
    return O.grava(tam, mascaras=MASC)


# ------------------------------ their painters ------------------------------
def d_palha(dens, w=.488, h=.470):
    """A rush seat: cords wound over the four rails, so that they meet along the diagonals; a few of them dyed."""
    F = folha(w, h, dens * 1.6, seed=161); Y, X = np.mgrid[0:F.ny, 0:F.nx].astype(F32); X = (X + .5) / F.px - w / 2; Y = (F.ny - Y - .5) / F.py - h / 2; p = .0064; lado = np.abs(X) / w > np.abs(Y) / h; a, l = np.where(lado, Y, X), np.where(lado, X, Y); a = a + .00022 * np.sin(l * 55 + np.floor(a / p) * 2.1); i = np.floor(a / p); u = a / p - i - .5; k = np.mod(np.sin((i * 7 + lado * 131) * 12.9898) * 43758.5453, 1); q = np.sqrt(np.clip(1 - (1.94 * u) ** 2, 0, 1)); tor = .5 + .5 * np.sin((l / p * .62 + u * 1.5 + k * 3) * TAU); c = np.abs(i + .5); cor = np.zeros(c.shape, int); cor[(c > 6) & (c < 10)] = 1; cor[(c > 11) & (c < 13)] = 2; cor[(c > 22) & (c < 25)] = 1; cor[(c > 25) & (c < 26.1)] = 2
    pal = np.stack([lin_(z) for z in ('#dcbd7e', '#a8432e', '#33677f')]).astype(F32); F.c = np.clip(pal[cor] * ((.72 + .36 * k) * (.40 + .60 * q) * (.80 + .20 * tor))[..., None], 0, .8).astype(F32); F.z = (q * (.75 + .25 * tor) * .0013).astype(F32); F.r = np.full_like(F.z, .74); d = np.abs(np.abs(X) / w - np.abs(Y) / h) * w; F.c *= (1 - .35 * np.exp(-(d / .0030) ** 2))[..., None].astype(F32); F.m = np.zeros_like(F.z); return F


def d_garlanda(w, h, dens, seed=111, passo_=.0205):
    """A rail's face: a garland of myrtle leaves between two lines, red berries."""
    F = folha(w, h, dens * 1.4, CAL, True, seed, .5); T = Tela(F, larg=.0012); n = max(2, round(w / passo_)); u = w / n; T.l([(-.1, h / 2), (w + .1, h / 2)], .0016, '#46613f')
    for i in range(-1, n + 1):
        for s in S2: T.f(mo.poe(curva([(0, 0), (.45, .20), (1, 0), (.45, -.20)], 8, True), i * u + (0 if s > 0 else u * .35), h / 2, s * .62, h * .46), '#5d7d55' if s > 0 else '#7f9a5e', '#33452f', .0010)
        T.d(i * u + u * .80, h / 2 + (.13 * h if i % 2 else -.13 * h), h * .070, VERM, '#201c1a', .0009)
    T.assenta(vario=.10, treme=.0005, grosso=.0004, seed=seed); fitas(F, (0, h * .10, VERM), (h * .90, h, VERM), (h * .13, h * .16, AZUL), (h * .84, h * .87, AZUL)); return velha(F, k=.06)


def d_dentes(w, h, dens):
    """The plank's edge: teeth of cream and blue on the red, a thread between."""
    F = folha(w, h, dens * 1.35, VERM, True, 113, .46); n = round(w / .0275); u = w / n; F.pinta(F.faixa(h * .17, h * .83), CAL2, 1); [F.pinta(forma(F, *[[(i * u, h * a), ((i + 1) * u, h * a), ((i + .5) * u, h * b)] for i in range(-1, n + 1)]), c, 1) for a, b, c in ((.17, .72, AZUL),)]; F.pinta(discos_(F, [((i + 1.) * u, h * .68, h * .060) for i in range(-1, n + 1)]), VERM, 1); fitas(F, (h * .11, h * .15, OCRE), (h * .85, h * .89, OCRE)); return velha(F, k=.07)


def d_esteira(dens):
    """A quarter of the mat, from its middle out (its mirror images make the rest): split reed, some of it dyed; lozenges in lozenges, a rolling line round them."""
    def des(i, j, nx, ny):
        a, b = i, j; e = np.maximum(a, b); R = nx; r = np.zeros(i.shape, int); l = np.where(a > b, b, a); z = np.abs(np.mod(l, 8) - 4); r[(e >= R - 3) & (e < R - 1)] = 1; r[(e >= R - 14) & (e < R - 12)] = 1; r[(e >= R - 12) & (e < R - 3) & (np.abs(e - (R - 9.5) - z) < 1.3)] = 2; k = np.mod(a, 18); k = np.minimum(k, 18 - k); g = np.mod(b, 18); g = np.minimum(g, 18 - g); d = k + g; o = e < R - 15; r[o & (np.abs(d - 9) < 1)] = 1; r[o & (d < 2)] = 2; r[o & (np.abs(d - 4) < .6)] = 3; r[o & (np.abs(18 - d - 4) < .6)] = 3; r[o & (18 - d < 2)] = 1; return r
    return tecido(folha(.386, .386, dens * 1.5, seed=105), .0074, des, ('#dcbf86', '#a8432e', '#33677f', '#7a5128'), .0013, 11, sarja=2, rug=.70)


def d_pano(dens):
    """The web on the loom, stepped by its own threads: madder; the running wave in white on blue, a flight of swallows over it, narrow bands."""
    p = .0046; nx, ny = round(.94 / p), round(.41 / p); G = folha(nx * .01, ny * .01, 400, '#000000', seed=3); s = 4; im = np.zeros((ny * s, nx * s), int)
    import skia; S_ = skia.Surface(nx * s, ny * s); C = S_.getCanvas(); C.clear(skia.Color(0, 0, 0)); pa = lambda k: skia.Paint(AntiAlias=False, Color=skia.Color(k * 40, 0, 0)); e = lambda q: [(float(x * s), float((ny - y) * s)) for x, y in q]
    def pol(q, k): v = skia.Path(); q = e(q); v.moveTo(*q[0]); [v.lineTo(*z) for z in q[1:]]; v.close(); C.drawPath(v, pa(k))
    b = lambda y0, y1, k: pol([(0, y0), (nx, y0), (nx, y1), (0, y1)], k); b(0, ny, 1); b(ny - 9, ny - 7, 2); b(ny - 6, ny - 5, 4); n = 9; u = nx / n; y0 = ny - 40; b(y0 - 2, y0 + 29, 2); b(y0, y0 + 27, 3)
    for i in range(-1, n + 1): V = vaga(0, i * u, y0 + 2.2, u, 25); pol(np.vstack([V, [((i + 1) * u, y0), (i * u, y0)]]), 2)
    b(y0 - 5, y0 - 4, 4); y1 = y0 - 20; m = 12; w_ = nx / m
    for i in range(m): x = (i + .5) * w_; [pol([(x + a * k, y1 + c * k) for a, c in q], k_) for k in (1.,) for q, k_ in (([(-1, 2.4), (4.2, 6.6), (6.6, 6.0), (2.6, 1.2)], 2), ([(-1, .8), (3.2, -3.8), (5.6, -4.2), (2.2, -.4)], 2), ([(-6.4, .8), (-4, 2.6), (.6, 2.2), (3.4, .6), (7.4, 2.4), (6.2, .4), (7.0, -1.8), (3.0, -.6), (-.6, -.8), (-4, -.4)], 2), ([(-5.2, 1.2), (-4.0, 1.2), (-4.0, .4), (-5.2, .4)], 3))]
    b(y1 - 9, y1 - 7, 4); b(y1 - 11, y1 - 10, 2); z0 = y1 - 23
    for i in range(24): x = (i + .5) * nx / 24; pol([(x - 3.6, z0 + 5), (x, z0 + 9), (x + 3.6, z0 + 5), (x, z0 + 1)], 2 if i % 2 else 3); pol([(x - 1.2, z0 + 5), (x, z0 + 6.4), (x + 1.2, z0 + 5), (x, z0 + 3.6)], 1)
    I = np.round(S_.makeImageSnapshot().toarray()[..., 2].astype(float) / 40).astype(int); I = I if I.max() else np.round(S_.makeImageSnapshot().toarray()[..., 0].astype(float) / 40).astype(int); I = I[::-1][s // 2::s, s // 2::s]; return tecido(folha(.94, .41, dens * 1.6, seed=107), p, lambda i, j, a, c: I[np.clip(j, 0, ny - 1), np.clip(i, 0, nx - 1)] - 1, ('#a83f2b', '#efe0bd', '#2f6786', '#d9a441'), .0008, 9, rug=.92)


def ourela(L):
    """The two sides of the web on the loom closed, from the front sheet to the one behind it: a strip a few millimetres wide, of the colour of the front's edge."""
    r = []
    for V, N, U, F in L:
        V, N, U, F = np.asarray(V, float), np.asarray(N, float), np.asarray(U, float), np.asarray(F).reshape(-1, 3)
        for s in (1, -1):
            i = np.where((V[:, 0] * s > .455) & (V[:, 2] > .0400) & (V[:, 1] > 1.13) & (N[:, 2] > 0))[0]; i = i[np.argsort(V[i, 1])]; A_ = V[i]; assert len(i) == 4, 'the web has four points down each side'; B_ = np.stack([0 * A_[:, 0] + s * TL / 2, A_[:, 1], 0 * A_[:, 0] + .0375], 1); n = len(V); k = np.arange(3); q = np.concatenate([np.stack([k, k + 4, k + 1], 1), np.stack([k + 1, k + 4, k + 5], 1)])
            V, N, U, F = np.concatenate([V, A_, B_]), np.concatenate([N, np.tile([s, 0., 0.], (8, 1))]), np.concatenate([U, U[i], U[i]]), np.concatenate([F, n + (q if s > 0 else q[:, ::-1])])
        r.append((V, N, U, F))
    return r


@feito
def festa_casa(tam=TAM):
    O, m, d = assado('festa_casa', lambda: _casa(tam)); T = Mao(O, m, d); _CAD[:] = _CAD or folha_encosto(1500); _PEB[:] = _PEB or folha_pe_banco(1300); _TRE[:] = _TRE or folha_treno(900); y, s_ = m['y'], m['s']; de = lambda *n: T.de(*n).astype(F32); fr = lambda P, N: np.abs(N[:, 2]) > .5
    # the wood first: the grain goes along each piece
    pau = lambda ax, esc, rug, *n: T.poe(t.madeira(T, ax, '#a8713f', '#6a3d20', esc, rug), de(*n)); pau((0, 1, 0), .0075, .46, 'tear-poste', 'tear-garfo', 'tear-viga', 'ban-cunha'); pau((1, 0, 0), .0085, .40, 'ban-tabua', 'ban-longa', 'tear-vara', 'tear-pe'); pau((0, 0, 1), .0075, .46, 'tear-mao'); pau((0, .83, -.56), .0070, .48, 'tear-escora')
    # the chair
    laca(T, '#a63a27', 'cad-perna', 'cad-costa', eixo=None, sem=4, rug=.38); laca(T, '#a63a27', 'cad-frente', 'cad-trave', eixo=0, sem=5, rug=.40); laca(T, AZUL, 'cad-travessa', eixo=0, sem=6, rug=.42); c = de('cad-perna', 'cad-costa')
    for a, b, cor in ((-1, .0165, AZUL), (.0185, .0278, OCRE), (.1040, .1075, OCRE), (.1085, .1235, AZUL), (.1245, .1280, OCRE), (.3560, .3690, OCRE), (.4480, .4615, OCRE), (.5700, .5735, OCRE), (.5745, .5950, AZUL), (.5960, .5995, OCRE), (.8205, .8315, OCRE), (.8340, 9, AZUL)): laca(T, cor, 'cad-perna', 'cad-costa', eixo=None, sem=9, rug=.42, onde=c * fx(T, y, a, b) * np.maximum(F32(b < .449), de('cad-costa')), sob='#5a3a22')
    T.cola('cad-frente', d_garlanda(.410, .040, d), lambda P, N: (P[:, 0] + .205, P[:, 1] + .020), lambda P, N: N[:, 2] > .6); Fp = d_palha(d); rl = lambda L: (lambda a: np.interp(a, *(lambda s: (np.sign(s) * (np.minimum(np.abs(s), L) + .0175 * np.sin(np.maximum(np.abs(s) - L, 0) / .0175)), s))(np.linspace(-L - .0274, L + .0274, 600)))); T.cola('cad-assento', Fp, lambda P, N: (rl(.2140)(P[:, 0]) + .244, rl(.2050)(P[:, 2] - .007) + .235))
    T.pinta(VERM, 'cad-encosto', rug=.42); ce = lambda P: (P[:, 1] - .5560) * math.cos(.088) - (P[:, 2] + .2130) * math.sin(.088); T.cola('cad-encosto', _CAD[0], lambda P, N: (P[:, 0], ce(P)), lambda P, N: np.abs(N[:, 2]) > .6)
    # the bench
    Fb = d_dentes(1.12, .046, d); T.cola('ban-tabua', Fb, lambda P, N: (np.where(np.abs(N[:, 0]) > .6, P[:, 2], P[:, 0]) + .56, P[:, 1] - BH + .046), lambda P, N: np.abs(N[:, 1]) < .5); tb = de('ban-tabua') * (T.NO[..., 1] > .6)
    for a, b, cor in ((.1185, .1225, VERM), (.1260, .1420, AZUL), (.1455, .1495, VERM)): v = t.ruido(T.P, .011, 7, 3); w_ = tb * fx(T, np.abs(T.P[..., 2]), a, b) * np.clip(1.25 - 1.6 * f.passo(.50, .78, v) - .5 * T.aresta, 0, 1); tinge(T, cor, w_, .45)
    T.pinta(AZUL, 'ban-pe', rug=.5); T.cola('ban-pe', _PEB[0], lambda P, N: (P[:, 0], P[:, 1] - .004), lambda P, N: np.abs(N[:, 2]) > .6)
    # the mat, the loom, the web
    T.cola('est-pano', d_esteira(d), lambda P, N: (P[:, 0], -P[:, 2])); [T.poe(t.pano(T, cor), de(q)) for q, cor in (('est-corda', '#a8432e'), ('est-borla', '#33677f'), ('tear-no', '#d8bd86'))]; laca(T, '#a63a27', 'tear-viga', eixo=None, sem=4, rug=.42, onde=de('tear-viga') * fx(T, y, .5690, 9)); laca(T, AZUL, 'tear-viga', eixo=None, sem=4, rug=.42, onde=de('tear-viga') * fx(T, y, .6040, 9))
    laca(T, '#a63a27', 'tear-pe', eixo=0, sem=5, rug=.46); laca(T, '#a63a27', 'tear-garfo', eixo=1, sem=5, rug=.46); yp = T.P[..., 1] + .800
    for y0 in (1.180, .640, .270):
        for a, b, cor in ((-.034, -.028, OCRE), (-.026, .026, VERM), (-.016, -.013, CAL2), (-.012, .012, AZUL), (.013, .016, CAL2), (.028, .034, OCRE)): laca(T, cor, 'tear-poste', eixo=1, sem=7, rug=.46, onde=de('tear-poste') * fx(T, yp - y0, a, b))
    Fw = d_pano(d); T.cola('pano', Fw, lambda P, N: (P[:, 0] + .47, P[:, 1] - 1.135)); T.cola('pano-tras', Fw, lambda P, N: (P[:, 0] + .47, P[:, 1] - 1.135), luz=.62); T.poe(t.pano(T, '#e6d5ab'), de('fio', 'fio-tras')); barro_ = de('peso'); T.poe(t.tinta_terra(T, '#c48a5c', .74, .16, '#8a5230', 3), barro_); ra = np.hypot(T.P[..., 0], T.P[..., 2]); tinge(T, CASTANHO, barro_ * fx(T, ra, .0255, .0290), .62); tinge(T, CASTANHO, barro_ * fx(T, ra, -1, .0085), .7)
    lascas(T, 'cad-encosto', 'ban-pe', cor='#96633a'); a, n, o = T.fecha(.40, .12, ao=.78); q = T.de('fio', 'fio-tras'); o[q, 0] = .75 + .25 * o[q, 0]; L = O.lods; print('  níveis', {k: [len(x[3]) for x in L(k)] for k in O.de}, flush=True)
    guarda('festa_casa', dict(festa_casa=dict(t=(a, n, o))), {'cadeira': dict(lods=L('cadeira'), anc=dict(assento=(0, .443, .007, .40, .40))), 'banco': dict(lods=L('banco'), anc=dict(assento=(0, BH, 0, 1.04, .30), apoio1=(0, BH, 0, 1.04, .30))), 'esteira-comer': dict(lods=L('esteira-comer'), anc=dict(apoio1=(0, .021, 0, .72, .72))), 'tear': dict(lods=L('tear')), 'tear-pano': dict(lods=ourela(L('tear-pano')))})


if __name__ == '__main__': A.main()
