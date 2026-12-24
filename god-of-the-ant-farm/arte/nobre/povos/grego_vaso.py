# grego_vaso: the hand of the Greek painter of vases, for the walls of the house that is lived in — people drawn by their outline as
# he draws them: limbs with their muscle on the right side of the bone, a foot with its heel and its ankle, hands that hold, cloth that
# hangs in folds from where it is pinned and breaks at the hem. A figure is a pose in degrees and what it wears; each is painted and
# modelled at once in the thin stucco of a frieze.
#   V = Vaso(F); f = Figura(V, x, chao, e, torso=8, coxa=(-60, -110), …); f.pernas(); f.quiton(…); f.cabeca(…); f.braco('f')
# Metres of a person 1.72 tall; it looks to the right (vira: to the left); angles from +x, up is 90.
import numpy as np
import skia
from math import pi, sin, cos, radians, atan2
from scipy import ndimage as nd
import motivos as mo
import gente as ge
from relevo import hexa, lin, srgb

A = lambda *p: np.array(p, float)
R = lambda g: A(cos(radians(g)), sin(radians(g)))
TINTA = '#38190f'


def cur(p, n=10, f=False): return mo.curva(np.asarray(p, float), n, f)


class Vaso:
    """What is painted on a Folha: colour and stucco, each shape over the last. Local windows only: a frieze is long."""
    def __init__(self, F, linha=TINTA): self.F, self.linha, self.n = F, linha, 0

    def _janela(self, x0, y0, x1, y1, m=.02):
        F = self.F; i0, i1 = int((x0 - m) * F.px), int((x1 + m) * F.px) + 1; j0, j1 = int(F.ny - (y1 + m) * F.py), int(F.ny - (y0 - m) * F.py) + 1
        i0, i1, j0, j1 = max(i0, 0), min(i1, F.nx), max(j0, 0), min(j1, F.ny); return None if i1 - i0 < 3 or j1 - j0 < 3 else (i0, i1, j0, j1)

    def _tela(self, J, desenha, claro=False):
        F = self.F; i0, i1, j0, j1 = J; S = skia.Surface(i1 - i0, j1 - j0); c = S.getCanvas(); c.clear(skia.ColorTRANSPARENT); c.translate(-i0, F.ny - j0); c.scale(F.px, -F.py); desenha(c)
        return S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).astype(np.float32) / 255

    def _voltas(self, x0, x1): w = self.F.w; return [d for d in (-w, 0, w) if x1 + d > -.02 and x0 + d < w + .02]

    def _assenta(self, J, al, cor, z, sombra=.42, solta=.007):
        """Lays colour (premultiplied, linear) and height; the shape throws a soft dark on what it covers."""
        F = self.F; i0, i1, j0, j1 = J; g = (slice(j0, j1), slice(i0, i1)); s = solta * F.px
        if sombra: d = int(round(s * .55)); q = nd.gaussian_filter(np.pad(al, ((d, 0), (d, 0)))[:al.shape[0], :al.shape[1]], s * .55); F.c[g] *= (1 - q * sombra * (1 - al))[..., None]
        F.c[g] = F.c[g] * (1 - al[..., None]) + cor; F.z[g] = F.z[g] * (1 - al) + z * al; F.r[g] += (.62 - F.r[g]) * al; F.m[g] = np.where(al > .5, 0, F.m[g])

    def forma(self, P, cor, vol=.0022, larg=.016, nivel=.0030, linha=1., escuro=None, luz=1., sombra=.42, corta=None):
        """A shape: its paint, rounded over `larg` metres to `vol` of height, darker on the side away from the lamp, inked round (linha: how thick, in units of the hand's line)."""
        via = P if isinstance(P, skia.Path) else mo.via(P, True); b = via.computeTightBounds()
        for dx in self._voltas(b.left(), b.right()):
            J = self._janela(b.left() + dx, b.top(), b.right() + dx, b.bottom())
            if not J: continue
            w = self.fio * linha
            def des(cc, com):
                cc.translate(dx, 0); (cc.clipPath(corta, True) if corta is not None else None)
                if com and linha: p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, Style=skia.Paint.kStroke_Style, StrokeWidth=2 * w, StrokeJoin=skia.Paint.kRound_Join); cc.drawPath(via, p)
                cc.drawPath(via, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
            m = self._tela(J, lambda c: des(c, 0))[..., 3]; t = self._tela(J, lambda c: des(c, 1))[..., 3] if linha else m; F = self.F
            d = nd.distance_transform_edt(m > .5) / F.px; q = np.clip(d / larg, 0, 1); sec = np.sqrt(np.maximum(1 - (1 - q) ** 2, 0)); base = lin(hexa(cor)); esc = lin(hexa(escuro)) if escuro else base * A(.50, .40, .34)
            hs = nd.gaussian_filter(sec, max(.7, .0022 * F.px)); gy, gx = np.gradient(hs, 1 / F.px); lado = np.clip((gx * -.62 + gy * .70) * larg * -.9, -1, 1); k = np.clip(-lado, 0, 1) * .85 + (1 - np.clip(d / (larg * .35), 0, 1)) * .16; k = np.clip(k * m, 0, .8); C = base + (esc - base) * k[..., None]; C = C * (1 + np.clip(lado, 0, 1) * .10 * luz)[..., None]
            L = lin(hexa(self.linha)); C = C * m[..., None] + L * np.clip(t - m, 0, 1)[..., None]; self._assenta(J, t, C.astype(np.float32), nivel + sec * vol, sombra)
        return self

    fio = .0016

    def traco(self, P, w, cor=None, nivel=None, k=1., pontas=(1, 1), cava=0., corta=None):
        """A line of the brush: w metres (or several along it); it lies in the paint."""
        P = np.asarray(P, float); via = mo.fita(P, w, pontas); b = via.computeTightBounds(); F = self.F
        for dx in self._voltas(b.left(), b.right()):
            J = self._janela(b.left() + dx, b.top(), b.right() + dx, b.bottom(), .004)
            if not J: continue
            def des(c): c.translate(dx, 0); (c.clipPath(corta, True) if corta is not None else None); c.drawPath(via, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
            m = self._tela(J, des)[..., 3] * k; i0, i1, j0, j1 = J; g = (slice(j0, j1), slice(i0, i1)); F.c[g] += (lin(hexa(cor or self.linha)) - F.c[g]) * m[..., None]
            if nivel is not None: F.z[g] += m * nivel
            if cava: F.z[g] -= m * cava
        return self

    def malha(self, P, tom, alt, tex, uv, nivel=.0030, linha=1., sombra=.42):
        """Cloth: a mesh of points (nv, nu, 2) with how lit (0..1) and how high (metres) each is, wearing a woven picture (skia.Image) at uv (0..1)."""
        nv, nu = P.shape[:2]; I = np.arange(nv * nu).reshape(nv, nu); a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); idx = np.stack([a, b, c, a, c, d], 1).ravel().tolist(); Q = P.reshape(-1, 2); x0, y0 = Q.min(0); x1, y1 = Q.max(0); W, H = tex.width(), tex.height()
        t = np.clip(tom.reshape(-1), 0, 1); fr = A(.44, .335, .285); mul = fr + (1 - fr) * t[:, None] ** .9; hm = max(float(alt.max()), 1e-6); h = np.clip(alt.reshape(-1) / hm, 0, 1); T = [skia.Point(float(u), float(v)) for u, v in uv.reshape(-1, 2) * [W, H]]; mm = np.uint8(np.clip(mul, 0, 1) * 255); hh = np.uint8(h * 255)
        cores, alts = [skia.Color(int(r), int(g_), int(b_)) for r, g_, b_ in mm], [skia.Color(int(v), int(v), int(v)) for v in hh]; sh = tex.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, skia.SamplingOptions(skia.FilterMode.kLinear))
        borda = np.concatenate([P[0], P[:, -1], P[-1][::-1], P[::-1, 0]]); F = self.F
        for dx in self._voltas(x0, x1):
            J = self._janela(x0 + dx, y0, x1 + dx, y1)
            if not J: continue
            pts = [skia.Point(float(x + dx), float(y)) for x, y in Q]; vc = skia.Vertices.MakeCopy(skia.Vertices.kTriangles_VertexMode, pts, T, cores, idx); vh = skia.Vertices.MakeCopy(skia.Vertices.kTriangles_VertexMode, pts, T, alts, idx); pc = skia.Paint(AntiAlias=True, Shader=sh)
            cheio = lambda c: (c.translate(dx, 0), c.drawPath(mo.via(borda, True), skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)))
            def som(c):  # (what the mesh covers, and the ink round it)
                c.translate(dx, 0); p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE); v = mo.via(borda, True); c.drawPath(v, p)
                if linha: p = skia.Paint(p); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(2 * self.fio * linha); p.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(v, p)
            t_ = self._tela(J, som)[..., 3]; C = self._tela(J, lambda c: c.drawVertices(vc, pc, skia.BlendMode.kModulate)); hz = self._tela(J, lambda c: c.drawVertices(vh, skia.Paint(AntiAlias=True), skia.BlendMode.kDst)); dentro_ = self._tela(J, cheio)[..., 3]; m = np.minimum(C[..., 3], dentro_)
            K = lin(C[..., :3] / np.maximum(C[..., 3:], 1e-3)) * m[..., None] + lin(hexa(self.linha)) * np.clip(t_ - m, 0, 1)[..., None]; z = nivel + nd.gaussian_filter(hz[..., 0], .8) * hm; self._assenta(J, t_, K.astype(np.float32), z, sombra)
        return self


# ------------------------------ woven cloth ------------------------------
def tecido(cor, barra=None, fio=None, pinta=None, barra_topo=False, dentes=False):
    """The picture of a cloth, u across it and v from its top to its hem: its colour, the border at the hem, small figures strewn on it."""
    W, H = 768, 512; S = skia.Surface(W, H); c = S.getCanvas(); f = lambda q: skia.Color(*(int(round(v * 255)) for v in hexa(q))); c.clear(f(cor)); p = skia.Paint(AntiAlias=True)
    if pinta:
        p.setColor(f(pinta))
        for j in range(7):
            for i in range(11):
                x, y = (i + .5 * (j % 2) + .25) * W / 11, 40 + j * 58
                for k in range(4): a = k * pi / 2; c.drawCircle(x + 5 * cos(a), y + 7 * sin(a), 3.2, p)
    for y0, y1, q in ([(.880, .960, barra), (.845, .858, fio or barra)] if barra else []) + ([(.0, .06, barra)] if barra_topo and barra else []): p.setColor(f(q)); c.drawRect(skia.Rect.MakeLTRB(0, y0 * H, W, y1 * H), p)
    if fio and barra and not dentes: p.setColor(f(fio)); [c.drawCircle((i + .5) * W / 30, .920 * H, 5.2, p) for i in range(30)]
    if fio and barra and dentes:
        p.setColor(f(fio)); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(3.4)
        for i in range(48): x = i * W / 48; c.drawLine(x, .952 * H, x + W / 96, .890 * H, p); c.drawLine(x + W / 96, .890 * H, x + W / 48, .952 * H, p)
    return S.makeImageSnapshot()


def pregas(nu, n, seed, vario=.45):
    """Folds unevenly spread: at each u, which fold and how far in it."""
    r = np.random.default_rng(seed); k = np.cumsum(np.concatenate([[0], np.exp(r.normal(0, vario, n))])); k *= n / k[-1]; return np.interp(np.linspace(0, 1, nu), np.linspace(0, 1, n + 1), k)


def pano(V, esq, dir, tex, n=8, seed=1, alto=.0036, junta=.35, barra=.018, omega=.5, pernas=(), nivel=.0030, e=1., curva_topo=0., cai=0., linhas=True, linha=1., redondo=.45, fim=1., sombra=.42, funda=1., solto=False):
    """A cloth hanging between two outlines, each from its top to its hem: n folds that open downward from `junta` of their depth; the hem
    breaks (barra: how deep its points; omega: how the folds turn over there); pernas: [(a, b, radius)] what presses it from within; funda: how dark its
    folds; solto: its upper end is a hem too."""
    nu, nv = 24 * n + 1, 46; r = np.random.default_rng(seed); v = np.linspace(0, 1, nv); f = lambda C: (lambda q: np.stack([np.interp(v, np.linspace(0, 1, len(q)), q[:, i]) for i in (0, 1)], 1))(cur(C, 14)); L, D = f(esq), f(dir)
    F = pregas(nu, n, seed); W = v[:, None]; u = np.linspace(0, 1, nu); uu = .5 - .5 * np.cos(pi * (u * .80 + .10)); uu = (uu - uu[0]) / (uu[-1] - uu[0]); P = L[:, None] + (D - L)[:, None] * uu[None, :, None]
    fase = F[None] + cai * W * n + .06 * np.sin(W * 5 + F[None] * 2); d = np.abs(np.sin(fase * pi)) ** .62; amp = (junta + (1 - junta) * W ** .8) * r.uniform(.45, 1.15, n + 4)[np.floor(fase).astype(int) % (n + 4)]; liso = np.ones_like(d); bojo = np.zeros_like(d)
    for a, b, raio in pernas:
        ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); q = np.linalg.norm(P - a - t[..., None] * ab, axis=-1) / raio; g = np.exp(-q ** 2 * 1.1); liso = np.minimum(liso, 1 - .80 * g); bojo = np.maximum(bojo, np.sqrt(np.clip(1 - (q / 1.25) ** 2, 0, 1)))
    s = np.sin(2 * pi * fase); largo = np.linalg.norm(D - L, axis=1)[:, None]; base = W ** 5
    P = P + ((D - L) / np.maximum(largo, 1e-6))[:, None] * (s * largo / n * (.10 * W + omega * .85 * base) * np.clip(4 * np.minimum(u, 1 - u), 0, 1)[None])[..., None]; baixo = (L[-1] - L[-6] + D[-1] - D[-6]) / 2; baixo = baixo / max(np.linalg.norm(baixo), 1e-6); baixo_t = (L[5] - L[0] + D[5] - D[0]); baixo_t = baixo_t / max(np.linalg.norm(baixo_t), 1e-6)
    P = P + baixo * (base * barra * (2.6 * np.abs(((fase * 1.) % 1) - .5) - .65) * r.uniform(.5, 1.2, n + 4)[np.floor(fase).astype(int) % (n + 4)])[..., None]
    if solto: P = P - baixo_t * ((1 - W) ** 5 * barra * (2.6 * np.abs((fase % 1) - .5) - .65))[..., None]
    topo = (1 - W) ** 3; P = P + A(0, -1) * (topo * curva_topo * np.sin(pi * u)[None])[..., None]
    roda = np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1))[None]; k = amp * liso; lado = -np.cos(fase * pi) * np.sign(np.sin(fase * pi)); tom = 1 - (k * (1 - d) * 1.05 + np.clip(lado, 0, 1) * k * .38) * funda - (1 - roda) * .30 * (1 - bojo * .5) - np.clip(u - .62, 0, 1)[None] * .35; tom = tom + bojo * .10; alt = (d * k * alto + roda * alto * redondo * 1.6 + bojo * alto * .9)
    uv = np.stack([np.broadcast_to(F[None] / n, d.shape), np.broadcast_to(W * fim, d.shape)], -1); Q = P * e if e != 1 else P; V.malha(Q, tom, alt, tex, uv, nivel, linha, sombra)
    if linhas:  # (the ink in the deep of the folds: from where each begins to its hem)
        for i in range(1, n):
            j = np.argmin(np.abs(F - i)); w0 = r.uniform(0, .32) if junta < .6 else r.uniform(0, .1); a0, a1 = int(w0 * nv), int(nv * r.uniform(.86, 1.)); q = Q[a0:a1, j]
            if len(q) > 5: V.traco(q, [.0004, V.fio * .95, V.fio * .55], k=.62 * float(np.clip(liso[a0:a1, j].mean() * 1.3, .15, 1)))
    return Q


def fita_pano(V, meio, larg, tex, n=4, seed=1, alto=.0036, nivel=.0040, barra=.03, linha=1., sombra=.42, solto=False):
    """A length of cloth along a line, its folds running with it: the roll of a mantle, its end on the wind."""
    C = cur(meio, 14); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))]); t = np.linspace(0, s[-1], 40); C = np.stack([np.interp(t, s, C[:, i]) for i in (0, 1)], 1); T = np.gradient(C, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); L = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(larg)), larg)[:, None] / 2
    return pano(V, C + N * L, C - N * L, tex, n, seed, alto, .8, barra, .4, nivel=nivel, linha=linha, sombra=sombra, solto=solto)


# ------------------------------ the body ------------------------------
def membro(a, b, c, w1, w2, dobra=.12):
    """A limb in two bones as one outline. w1, w2: [(t, one side, other side)] widths along each bone; the joint is eased by `dobra`."""
    a, b, c = A(*a), A(*b), A(*c); p0, p1 = b + (a - b) * dobra, b + (c - b) * dobra; q = np.linspace(0, 1, 14)[:, None]; arco = p0 * (1 - q) ** 2 + b * 2 * q * (1 - q) + p1 * q ** 2; m = np.linspace(0, 1, 26)[:, None]
    C = np.concatenate([a + (p0 - a) * m[:-1], arco, p1 + (c - p1) * m[1:]]); t = np.concatenate([m[:-1, 0] * (1 - dobra), 1 - dobra + 2 * dobra * q[:, 0], 1 + dobra + (1 - dobra) * m[1:, 0]]); T = np.gradient(C, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1)
    W = np.array([(k, *w) for k, *w in w1] + [(1 + k, *w) for k, *w in w2]); from scipy.interpolate import PchipInterpolator as pc
    E, D = pc(W[:, 0], W[:, 1])(t)[:, None], pc(W[:, 0], W[:, 2])(t)[:, None]; v = mo.via(np.concatenate([C + N * E, (C - N * D)[::-1]]), True); s = skia.Simplify(v); return s if s is not None else v


# (from the wrist, x along the hand, the thumb up; one hand .18 long) — what is drawn first lies behind
MAOS = dict(
    abre=([(-.012, .024), (.030, .036), (.070, .038), (.105, .048), (.150, .064), (.156, .057), (.112, .034), (.130, .034), (.184, .038), (.186, .030), (.130, .017), (.134, .012), (.184, .008), (.184, .0), (.130, -.003), (.168, -.020), (.166, -.028), (.112, -.022), (.060, -.036), (.022, -.032), (-.012, -.024)], [[(.020, .036), (.040, .066), (.074, .086), (.082, .078), (.060, .050), (.054, .030)]], [[(.112, .034), (.080, .024)], [(.130, .015), (.092, .010)], [(.128, -.003), (.090, -.004)]]),
    vira=([(-.012, .022), (.030, .034), (.080, .034), (.120, .046), (.160, .070), (.170, .066), (.140, .034), (.182, .044), (.188, .036), (.146, .016), (.180, .014), (.182, .005), (.136, -.004), (.100, -.026), (.050, -.034), (-.012, -.024)], [[(.018, .030), (.050, .064), (.060, .092), (.070, .090), (.074, .060), (.060, .030)]], [[(.140, .034), (.100, .020)], [(.146, .015), (.104, .006)]]),
    segura=([(-.012, .024), (.024, .038), (.066, .046), (.094, .034), (.100, .006), (.094, -.026), (.066, -.042), (.028, -.036), (-.012, -.024)], [], [[(.098, .020), (.060, .018)], [(.100, .002), (.060, .0)], [(.096, -.017), (.062, -.018)]]),
    toca=([(-.012, .022), (.030, .034), (.070, .040), (.092, .030), (.086, .012), (.122, .010), (.126, .002), (.088, -.004), (.118, -.012), (.120, -.020), (.080, -.020), (.100, -.032), (.098, -.040), (.060, -.038), (.026, -.034), (-.012, -.022)], [], [[(.086, .012), (.056, .012)], [(.088, -.004), (.056, -.004)], [(.080, -.020), (.052, -.018)]]))
PE = [(-.034, .050), (-.040, .0), (-.058, -.034), (-.060, -.062), (-.044, -.077), (.0, -.074), (.045, -.066), (.090, -.074), (.150, -.077), (.186, -.073), (.196, -.060), (.182, -.048), (.140, -.038), (.090, -.016), (.052, .012), (.036, .050)]


class Figura:
    """A pose: torso (degrees it leans forward), coxa and canela (thigh, shin: the leg behind, the leg before), pe (each foot's own angle), braço
    and ante (arm, forearm: 't' the side behind it, 'f' the side it looks to), mao (each hand's angle). Its hip is over x; its lowest sole on chao + sobe."""
    def __init__(s, V, x, chao, e=.31, vira=False, fem=False, pele='#efe0c2', torso=0, arco=0., coxa=(-95, -85), canela=(-95, -90), pe=(0, 0), braco=(-110, -70), ante=(-90, -30), mao=(None, None), pesc=0, olha=0, ombro=.150, sobe=0., gordo=1.):
        s.V, s.e, s.vira, s.fem, s.pele, s.sx = V, e, vira, fem, pele, -1 if vira else 1; k = .97 if fem else 1.; up = R(90 - torso); lado = A(up[1], -up[0]); g = s.g = gordo * (.86 if fem else 1.)
        P = A(0, 0); s.quadril = P; s.up, s.lado = up, lado; s.cint = P + up * .125 + lado * arco * .5; s.pescoco = P + up * .495 * k + lado * arco; s.cab = s.pescoco + R(90 - torso - pesc) * .175; s.olha = olha - torso * .3 - pesc * .5
        s.omb = [s.pescoco - up * .055 - lado * ombro * k, s.pescoco - up * .055 + lado * ombro * .92 * k]; s.cot = [o + R(b) * .285 * k for o, b in zip(s.omb, braco)]; s.pun = [c + R(b) * .245 * k for c, b in zip(s.cot, ante)]; s.am = [a if a is not None else b for a, b in zip(mao, ante)]
        s.anca = [P - lado * .055, P + lado * .050]; s.joe = [h + R(a) * .425 * k for h, a in zip(s.anca, coxa)]; s.tor = [j + R(a) * .405 * k for j, a in zip(s.joe, canela)]; s.ape = pe
        solas = [min((t + mo.poe(np.array(PE), 0, 0, radians(q)))[:, 1]) for t, q in zip(s.tor, pe)]; s.x, s.y = x, chao + sobe - min(solas) * e

    def m(s, p): p = np.asarray(p, float); return np.stack([s.x + p[..., 0] * s.e * s.sx, s.y + p[..., 1] * s.e], -1)
    def via(s, p): q = skia.Path(p) if isinstance(p, skia.Path) else mo.via(p, True); M = skia.Matrix(); M.setAll(s.e * s.sx, 0, s.x, 0, s.e, s.y, 0, 0, 1); q.transform(M); return q
    def forma(s, p, cor=None, **k): s.V.forma(s.via(p), cor or s.pele, **dict(dict(vol=.0024, larg=.05 * s.e), **k)); return s
    def linha(s, p, w=1., cor='#7a4630', **k): s.V.traco(s.m(p), [.0003, s.V.fio * w, .0003] if np.isscalar(w) else [v * s.V.fio for v in w], cor, **k); return s

    def leva(s, l, alvo, lado=-1, mao=None):
        """The arm reaches: its wrist at alvo (from the hip), the elbow falling to one side or the other."""
        i = 'tf'.index(l); o, q = s.omb[i], A(*alvo); a, b = .285 * (.97 if s.fem else 1), .245 * (.97 if s.fem else 1); d = q - o; L = np.linalg.norm(d); M = min(L, (a + b) * .995); u = d / L; x = (a * a - b * b + M * M) / (2 * M); h = np.sqrt(max(a * a - x * x, 0)); s.cot[i] = o + u * x + A(-u[1], u[0]) * h * lado; s.pun[i] = o + u * M; e = s.pun[i] - s.cot[i]; s.am[i] = np.degrees(atan2(e[1], e[0])) if mao is None else mao; return s
    def palma(s, l, f=.055): i = 'tf'.index(l); return s.pun[i] + R(s.am[i]) * f
    def boca(s, k=1.13): return s.cab + mo.poe([(.102, -.052)], 0, 0, radians(s.olha), k)[0]

    # ---- the limbs
    def braco(s, l, mao='abre', manga=None, vira_mao=False, nivel=.0052):
        i = 'tf'.index(l); g = s.g; o, c, p = s.omb[i], s.cot[i], s.pun[i]; d1, d2 = c - o, p - c; fora = 1 if d1[0] * d2[1] - d1[1] * d2[0] > 0 else -1  # (the elbow's point is on the side the arm turns from)
        w1 = [(0, .050 * g, .050 * g), (.18, .057 * g, .057 * g), (.55, .044 * g, .044 * g), (.88, .037 * g, .037 * g)]; w2 = [(.0, .036 * g, .036 * g), (.24, .043 * g, .041 * g), (.62, .032 * g, .031 * g), (1., .024 * g, .023 * g)]
        s.mao(i, mao, vira_mao, nivel, membro(o, c, p, w1, w2))
        n = lambda d: A(-d[1], d[0]) / np.linalg.norm(d); (s.V.traco(s.m([p - d2 * .10 + n(d2) * .029, p - d2 * .085, p - d2 * .10 - n(d2) * .029]), .011 * s.e, '#d9a23f', .001, pontas=(0, 0)) if s.fem else None); s.linha(cur([c + n(d1) * .020 * fora - d1 * .10, c + n(d2) * .008 * fora + d2 * .10, c + n(d2) * .012 * fora + d2 * .42]), .75)   # (the forearm's long muscle)
        s.linha(cur([o + d1 * .30 - n(d1) * .030 * fora, o + d1 * .44 - n(d1) * .004 * fora, o + d1 * .60 - n(d1) * .010 * fora]), .6); return s

    def mao(s, i, jeito, vira_mao, nivel, com=None):
        """A hand on its wrist, of one outline with the arm it ends."""
        M, dedos, fios = MAOS[jeito]; k = -1 if vira_mao else 1; f = lambda q: mo.poe(np.asarray(q, float) * [1, k], *s.pun[i], radians(s.am[i]), .98 if s.fem else 1.06); p = mo.via(cur(f(M), 4, True), True)
        for q in dedos: q = mo.via(cur(f(q), 5, True), True); (s.forma(q, nivel=nivel, larg=.02 * s.e, sombra=.2, linha=.7) if jeito in ('toca', 'segura') else (p := skia.Op(p, q, skia.PathOp.kUnion_PathOp)))
        s.forma(p if com is None else skia.Op(com, p, skia.PathOp.kUnion_PathOp), nivel=nivel, larg=.045 * s.e)
        for q in fios: s.linha(f(q), .55, '#5a2e1e')
        return s

    def perna(s, l, bota=None, nivel=.0034):
        i = 'tf'.index(l); g = s.g; h, j, t = s.anca[i], s.joe[i], s.tor[i]; q = mo.poe(np.array(PE), *t, radians(s.ape[i]), 1.0 if not s.fem else .92)
        w1 = [(0, .090 * g, .095 * g), (.35, .085 * g, .080 * g), (.85, .056 * g, .058 * g)]; w2 = [(.0, .052 * g, .056 * g), (.10, .048 * g, .054 * g), (.32, .038 * g, .070 * g), (.62, .030 * g, .050 * g), (1., .030 * g, .032 * g)]
        L = membro(h, j, t, w1, w2, .10); p = skia.Op(L, mo.via(cur(q, 6, True), True), skia.PathOp.kUnion_PathOp); s.forma(p, nivel=nivel); d = t - j; n = A(-d[1], d[0]) / np.linalg.norm(d)
        s.linha(cur([j + n * .030 + d * .02, j + n * .010 + d * .08, j - n * .012 + d * .05]), .8); s.linha(cur([j + d * .22 - n * .030, j + d * .50 - n * .018, j + d * .72 - n * .012]), .7)   # (the kneecap, the calf's edge)
        f = lambda *z: mo.poe(np.array(z, float), *t, radians(s.ape[i]), 1.); s.linha(cur(f((-.018, .004), (-.006, -.010), (.010, -.002))), .8)
        for x in (.150, .164, .177): s.linha(f((x, -.050 - (x - .150) * .2), (x + .003, -.066)), .5)
        if bota:  # (a sandal: the sole, its straps)
            s.V.traco(s.m(f((-.060, -.080), (.0, -.080), (.05, -.076), (.11, -.082), (.196, -.080))), .016 * s.e, bota); [s.V.traco(s.m(cur(f(*z))), .010 * s.e, bota) for z in (((-.045, -.03), (.0, .022), (.044, .010)), ((.03, -.07), (.085, -.018)), ((.07, -.07), (.045, .010)))]
        return s

    # ---- the head
    def cabeca(s, cores=None, k=1.13, volta=False, **c):
        n = s.pescoco; h = s.cab; u = (h - n) / np.linalg.norm(h - n); v = A(u[1], -u[0]); w = .050 * (.84 if s.fem else 1.08); s.forma(cur([n - v * (w + .045) - u * .045, n - v * (w + .010) + u * .010, h - v * (w * .98) + u * .0, h + v * (w * .7) + u * .0, n + v * (w * .88) + u * .035, n + v * (w + .035) - u * .040], 8, True), nivel=.0040); s.linha(cur([n + v * .030 - u * .02, h - v * .030 - u * .03]), .8)
        from afresco import Quadro
        Q = Quadro(s.V.F); q = ge.poe_camadas(ge.cabeca(**c), *s.m(h), radians(s.olha), s.e * k, s.vira != volta); M = Q.desenha(q, dict(cara_cores(s.pele), **(cores or {})), linha=s.V.linha, larg=s.V.fio / s.e / k, k=s.e * k); F = s.V.F; m = M > .5; d = np.zeros_like(F.z)
        L, C = np.where(m.any(1))[0], np.where(m.any(0))[0]; g = (slice(max(L[0] - 2, 0), L[-1] + 3), slice(max(C[0] - 2, 0), C[-1] + 3)); d = nd.distance_transform_edt(m[g]) / F.px; z = .0058 + .0024 * np.sqrt(np.clip(1 - (1 - np.clip(d / .014, 0, 1)) ** 2, 0, 1)); F.z[g] = np.where(m[g], z, F.z[g])
        if s.fem: o = s.m(h) + mo.poe([(-.022 * (-1 if s.vira != volta else 1), -.072)], 0, 0, radians(s.olha) * (-1 if s.vira != volta else 1), s.e * k)[0]; s.V.traco([o + A(0, .0045), o - A(0, .0045)], .0050, '#d9a23f', .001)
        return s

    # ---- what is worn
    def corpete(s, tex, n=8, seed=1, fofo=.030, solto=0., nivel=.0040, decote=.075, ate=None, **k):
        """The tunic above the girdle: hung from the two shoulders, bloused a little over the girdle. ate: hanging free over it, down to that far under the waist (an overfold)."""
        u, v = s.up, s.lado; a, b = s.omb; c = s.cint; w = .118 * (.94 if s.fem else 1.08) + solto; topo = .050; q = lambda x, z: s.m(s.pescoco + v * x + u * z)
        esq = [a + u * topo + v * .012, a - v * .042 - u * .03, a - v * .006 - u * .14, c - v * (w + fofo) + u * .045]; dir = [b + u * topo - v * .012, b + v * .042 - u * .03, b + v * .010 - u * .14, c + v * (w + fofo) + u * .045]
        if ate is None: esq.append(c - v * w - u * .012); dir.append(c + v * w - u * .012)
        else: esq[-1] = c - v * (w * .98) + u * .03; dir[-1] = c + v * (w * .98) + u * .03; esq += [c - v * (w + .030) - u * ate * .5, c - v * (w + .075) - u * ate]; dir += [c + v * (w + .030) - u * ate * .5, c + v * (w + .075) - u * ate * .90]
        s.V.forma(s.m(cur([a + u * .035 + v * .035, s.pescoco + u * .045, b + u * .035 - v * .035, b - u * .075 - v * .045, s.pescoco - u * .110, a - u * .075 + v * .045], 5, True)), s.pele, vol=.002, larg=.02, nivel=nivel - .001, linha=0, sombra=0)   # (her breast at the neck of the tunic)
        r = .062 if s.fem else .085; z = -.200 if s.fem else -.165; per = [(q(-.075, z), q(-.070, z - .012), r * s.e), (q(.075, z), q(.080, z - .012), r * s.e)]
        pano(s.V, s.m(esq), s.m(dir), tex, n, seed, .0030, .62 if ate is None else .5, 0 if ate is None else .020 * s.e, 0 if ate is None else .5, pernas=per, curva_topo=decote * s.e, nivel=nivel, fim=.8 if ate is None else 1., funda=.62, **k); return s

    def saia(s, tex, esq, dir, n=9, seed=1, aperta=True, nivel=.0036, topo=None, **k):
        """The skirt from the girdle to the hem: esq, dir its two outlines below the waist, measured from the hip."""
        c = s.cint if topo is None else topo; w = .118 * (.94 if s.fem else 1.08); L, D = [c - s.lado * w] + [A(*p) for p in esq], [c + s.lado * w] + [A(*p) for p in dir]
        per = [(s.m(a), s.m(b), .080 * s.e * z) for i in (0, 1) for a, b, z in ((s.anca[i], s.joe[i], 1.), (s.joe[i], s.tor[i], .62))] if aperta else (); pano(s.V, s.m(L), s.m(D), tex, n, seed, .0042, pernas=per, nivel=nivel, **k); return s

    def cinto(s, cor, w=.032):
        c = s.cint; h = .128 * (.94 if s.fem else 1.08); s.V.traco(s.m(cur([c - s.lado * h, c - s.up * .014, c + s.lado * h])), w * s.e, cor, .0016, pontas=(0, 0)); return s

    def manga(s, l, tex, ate=.55, cai=.10, n=5, seed=3, nivel=.0062):
        """The sleeve of a wide tunic: the cloth hung from the shoulder and along the upper arm, falling in folds below it."""
        i = 'tf'.index(l); o, c = s.omb[i], s.cot[i]; d = c - o; L_ = np.linalg.norm(d); d = d / L_; q = A(-d[1], d[0]); q = q if q @ s.up > 0 else -q; k = -1 if i else 1; f = o + d * L_ * ate; dentro = s.lado * k
        a = [o + s.up * .056 + dentro * .030, o - s.up * .08 + dentro * .012, o - s.up * (.13 + cai * 1.1) + dentro * .030]; m = f + q * .050; b = [m, m - q * .050 + d * .008 - A(0, cai * .12), f - q * .050 - d * .012 - A(0, cai * .35)]
        a, b = (b, a) if i == 0 else (a, b); pano(s.V, s.m(a), s.m(b), tex, n, seed, .0028, .42, .014 * s.e, .4, nivel=nivel, fim=1., curva_topo=-.018 * s.e, funda=.75); return s


# ------------------------------ what they carry (each at p, metres of the wall; e: the size of a person) ------------------------------
BARRO, FOLHA_, UVA, OURO, LENHA = '#c06a3a', '#6f7f45', '#4a2f55', '#d9a23f', '#8a5a34'


def em(p, a, k): return lambda q: mo.poe(np.asarray(q, float), p[0], p[1], a, k)


def torneado(V, p, a, k, perfil, cor, nivel=.006, vol=.0050, **o):
    """A pot from its profile [(height, radius), …], leaning by a."""
    q = cur([(r, y) for y, r in perfil], 6); V.forma(em(p, a, k)(np.concatenate([q, (q * [-1, 1])[::-1]])), cor, vol=vol, larg=max(r for _, r in perfil) * k * .8, nivel=nivel, **o); return em(p, a, k)


def cinta(V, f, y0, y1, r0, r1, cor, nivel=None):
    """A painted band round a pot, seen as it turns."""
    x = np.linspace(-1, 1, 15); c = -.10 * np.sqrt(1 - x * x) * r0; V.traco(f(np.stack([x * (r0 + r1) / 2, (y0 + y1) / 2 + c], 1)), abs(y1 - y0) * .30, cor, pontas=(0, 0))


def jarro(V, p, a=0., k=.3, nivel=.006, alca=-1):
    """A wine jug: round body, the three-lipped mouth, a high handle; ivy painted round it."""
    f = em(p, a, k); [V.traco(f(cur([(s * .045, .30), (s * .125, .335), (s * .140, .24), (s * .100, .17)])), .024 * k, BARRO, .004) for s in (alca,)]
    torneado(V, p, a, k, [(0, .055), (.012, .058), (.03, .045), (.09, .100), (.16, .118), (.22, .090), (.27, .045), (.30, .042), (.335, .062), (.345, .058)], BARRO, nivel); cinta(V, f, .118, .165, .112, .116, '#2b1712'); cinta(V, f, .052, .062, .072, .072, '#2b1712'); cinta(V, f, .268, .285, .045, .045, '#2b1712')
    for i in range(5): x = -.075 + i * .0375; V.traco(f([(x - .010, .128 - .10 * np.sqrt(1 - (x / .118) ** 2) * .11), (x + .010, .150 - .10 * np.sqrt(1 - (x / .118) ** 2) * .11)]), [.002 * k, .014 * k, .002 * k], '#e9d6ab')
    return f


def anfora(V, p, a=0., k=.3, nivel=.006):
    f = em(p, a, k); [V.traco(f(cur([(s * .045, .50), (s * .120, .49), (s * .125, .40), (s * .115, .35)])), .024 * k, '#a9552e', .004) for s in (-1, 1)]
    torneado(V, p, a, k, [(0, .018), (.02, .024), (.08, .055), (.20, .112), (.32, .135), (.38, .110), (.42, .050), (.50, .045), (.515, .062), (.53, .060)], '#b8623a', nivel, .006); cinta(V, f, .29, .335, .133, .133, '#2b1712'); cinta(V, f, .255, .262, .125, .125, '#2b1712'); return f


def taca(V, p, a=0., k=.3, nivel=.0066):
    """The wide shallow cup on its foot, two handles."""
    f = em(p, a, k); [V.traco(f(cur([(s * .100, .085), (s * .160, .110), (s * .158, .075), (s * .080, .062)])), .014 * k, '#2b1712') for s in (-1, 1)]
    torneado(V, p, a, k, [(0, .045), (.008, .042), (.016, .010), (.040, .010), (.052, .060), (.075, .102), (.095, .112), (.100, .108)], BARRO, nivel, .003); cinta(V, f, .082, .096, .108, .110, '#2b1712'); return f


def flauta(V, b, a1, a2, L, e, nivel=.0060):
    """The two pipes of one player, from her lips: the reed, the bulb, the holes."""
    for a, cor in ((a1, '#c9a26a'), (a2, '#e3c58f')):
        d = R(a); q = lambda t: b + d * t * e; V.traco([q(-.005), q(.05)], [.004 * e, .010 * e], '#8a5a34', nivel); V.traco([q(.045), q(.060), q(.075), q(.09), q(L)], np.array([.012, .024, .024, .017, .019]) * e, V.linha, pontas=(0, 0)); V.traco([q(.047), q(.060), q(.075), q(.09), q(L - .003)], np.array([.008, .019, .019, .012, .014]) * e, cor, nivel, pontas=(0, 0))
        for t in (.20, .25, .30, .35, .42): V.traco([q(t), q(t + .008)], .006 * e, '#3a1c12')


def barbito(V, p, a, k, nivel=.0062):
    """The long-armed lyre of the feast: a tortoise's back, two arms that part and come near again, the yoke, seven strings."""
    f = em(p, a, k)
    for s in (-1, 1): V.traco(f(cur([(s * .055, .05), (s * .125, .20), (s * .150, .40), (s * .105, .56), (s * .060, .62), (s * .064, .69)])), np.array([.034, .030, .026, .022, .020, .016]) * k, V.linha); V.traco(f(cur([(s * .055, .05), (s * .125, .20), (s * .150, .40), (s * .105, .56), (s * .060, .62), (s * .064, .69)])), np.array([.026, .022, .018, .015, .013, .009]) * k, '#c08a4a', .004)
    V.traco(f([(-.115, .640), (.115, .640)]), .026 * k, V.linha); V.traco(f([(-.110, .640), (.110, .640)]), .018 * k, '#e3c58f', .004); V.forma(f(cur([(-.085, .09), (-.105, .02), (-.075, -.065), (0, -.095), (.075, -.065), (.105, .02), (.085, .09), (0, .075)], 6, True)), '#8a5230', vol=.005, larg=.06 * k, nivel=nivel)
    for x, y in ((0, -.01), (-.045, .025), (.045, .025), (-.04, -.045), (.04, -.045)): V.traco(f(mo.poe(cur([(.018, 0), (.009, .016), (-.009, .016), (-.018, 0), (-.009, -.016), (.009, -.016)], 3, True), x, y)), .0045 * k, '#d9a860')
    for i in range(7): x = (i - 3) / 3; V.traco(f([(x * .034, -.050), (x * .052, .640)]), .0040 * k, '#f3e6c4')
    V.traco(f([(-.045, -.052), (.045, -.052)]), .013 * k, '#e3c58f', .001); return f


def tamborim(V, p, r, a, nivel=.0060):
    """A hand drum: its skin with a painted star, the ribbons at its rim."""
    c = lambda q, n=40: np.stack([p[0] + q * np.cos(np.linspace(0, 2 * pi, n, False)) * .93, p[1] + q * np.sin(np.linspace(0, 2 * pi, n, False))], 1)
    for i, g in enumerate((200, 245, 290, 335)): o = A(*p) + R(g + a) * r; V.traco(cur([o, o + A(.012, -.030), o + A(-.004, -.055), o + A(.010, -.080)]), [.004, .006, .008, .002], ('#efe4cb', '#5b83b4')[i % 2])
    V.forma(c(r), '#c08a4a', vol=.004, larg=.012, nivel=nivel); V.forma(c(r * .87), '#f1e3c4', vol=.001, larg=.02, nivel=nivel + .003, linha=.6, sombra=0)
    for i in range(8): g = i * 45 + a; d = R(g); n = A(-d[1], d[0]); V.traco([A(*p) + d * r * .16, A(*p) + d * r * .45, A(*p) + d * r * .72], [.002, r * .20, .001], ('#8f3a28', '#2c4f82')[i % 2])
    V.traco(np.concatenate([c(r * .78), c(r * .78)[:1]]), .0022, '#8f3a28')


def crotalos(V, p, a, k, nivel=.0072):
    for g in (22, -22): f = em(p, radians(a + g), k); V.forma(f(cur([(-.03, -.012), (.05, -.018), (.115, -.026), (.130, .0), (.115, .026), (.05, .018), (-.03, .012)], 5, True)), '#8a5230', vol=.002, larg=.02 * k, nivel=nivel, linha=.8)


def tocha(V, p, a, k, nivel=.0060):
    f = em(p, a, k); [V.traco(f([(x * .5, -.30), (x, .22)]), .020 * k, c, .003) for x, c in ((-.018, '#7a4a2a'), (.018, '#8a5a34'), (0, '#a06c3c'))]; [V.traco(f([(-.035, y), (.035, y)]), .014 * k, '#d9c08a', .001) for y in (-.10, .04, .16)]
    for q, c in (((.24, .080), '#d9702e'), ((.24, .055), '#efa63e'), ((.25, .030), '#fbe2a0')): y, w = q; L = w * 3.6; V.forma(f(cur([(-w * .55, y - .02), (-w, y + L * .30), (-w * .45, y + L * .62), (-w * .75, y + L * .95), (w * .05, y + L * .70), (w * .35, y + L * 1.10), (w * .60, y + L * .55), (w * .95, y + L * .28), (w * .5, y - .02)], 6, True)), c, vol=.0010, larg=.02, nivel=nivel, linha=0, sombra=0)


def folhinha(V, p, a, k, cor, nivel=.0012):
    """An ivy leaf: three points and the heart at its stalk."""
    f = em(p, a, k); V.forma(f(cur([(0, 0), (-.25, .30), (-.02, .52), (.10, .72), (.45, .32), (1., 0), (.45, -.32), (.10, -.72), (-.02, -.52), (-.25, -.30)], 4, True)), cor, vol=.0016, larg=k * .4, nivel=nivel, linha=.45, sombra=.25); V.traco(f([(.0, 0), (.8, 0)]), [.0012, .0004], '#c9cf98')


def festao(V, x0, x1, y, cai, n=13, seed=1, k=.021, fita='#efe4cb'):
    """A garland of ivy between two pegs: the bough sags by its weight, leaves to both sides, berries; at the peg a bow whose ends hang."""
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 60); C = np.stack([x0 + (x1 - x0) * t, y - cai * (1 - (2 * t - 1) ** 2) ** .85], 1); V.traco(C, .0052, '#4a3a22', .001); verdes = ('#5e7340', '#7f9150', '#4c6038')
    for i in range(n * 2 + 1):
        u = (i + .5) / (n * 2 + 1); j = int(u * 59); d = C[min(j + 1, 59)] - C[max(j - 1, 0)]; g = atan2(d[1], d[0]); s = 1 if i % 2 else -1; folhinha(V, C[j] + R(np.degrees(g) + 90 * s) * .004, g + s * r.uniform(.75, 1.25), k * r.uniform(.85, 1.15), verdes[int(r.integers(3))])
        if i % 5 == 2: [V.forma(cur(C[j] + A(0, -.008) + .0044 * np.stack([np.cos(q_), np.sin(q_)], 1) + o_, 2, True), '#c9983f', vol=.002, larg=.004, nivel=.003, linha=.5, sombra=.2) for q_ in (np.arange(8) * pi / 4,) for o_ in (A(-.006, -.004), A(.006, -.005), A(0, -.012))]


def ramo(V, C, k=.02, seed=1):
    """A garland held in the hands: the bough along C, ivy to both sides of it."""
    r = np.random.default_rng(seed); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))]); V.traco(C, .0052, '#4a3a22', .001, k=1)
    for i, u in enumerate(np.arange(.004, s[-1], k * .55)): j = int(np.interp(u, s, np.arange(len(C)))); d = C[min(j + 1, len(C) - 1)] - C[max(j - 1, 0)]; g = atan2(d[1], d[0]); q = 1 if i % 2 else -1; folhinha(V, C[j], g + q * r.uniform(.7, 1.2), k * r.uniform(.85, 1.15), ('#5e7340', '#7f9150', '#4c6038')[int(r.integers(3))], .0060)


def laco(V, x, y, cor, k=1.):
    for s in (-1, 1): V.traco(cur([(x, y), (x + s * .010 * k, y - .030 * k), (x + s * .004 * k, y - .055 * k), (x + s * .014 * k, y - .085 * k)]), np.array([.006, .009, .009, .012]) * k, V.linha, pontas=(0, 0)); V.traco(cur([(x, y), (x + s * .010 * k, y - .030 * k), (x + s * .004 * k, y - .055 * k), (x + s * .014 * k, y - .083 * k)]), np.array([.004, .006, .006, .009]) * k, cor, .001, pontas=(0, 0))
    V.forma(cur(A(x, y) + .011 * k * np.stack([np.cos(np.arange(10) * pi / 5), np.sin(np.arange(10) * pi / 5)], 1), 3, True), '#d9a23f', vol=.004, larg=.009, nivel=.003, linha=.8)


def galgo(V, x, y, k, cor='#e8d9bb', longe='#c2ab86', coleira='#2c4f82', vira=False, nivel=.0040):
    """The hound of the house at a trot, its head up to the music."""
    sx = -1 if vira else 1; f = lambda q: np.asarray(q, float) * [k * sx, k] + [x, y]; via = lambda q: mo.via(f(q), True); U = skia.PathOp.kUnion_PathOp
    def pata(pts, w): return via(ge.folha(cur(pts, 10), w))
    ps = [(.16, .60), (.10, .42), (-.02, .27), (.04, .07), (.10, .015)], [.17, .15, .060, .040, .044]; pf = [(.55, .56), (.52, .38), (.66, .28), (.70, .15), (.75, .13)], [.14, .085, .050, .036, .040]
    qs = [(.14, .60), (.20, .43), (.16, .25), (.24, .06), (.30, .015)], [.20, .17, .064, .042, .046]; qf = [(.56, .56), (.52, .37), (.46, .20), (.38, .045), (.43, .012)], [.16, .092, .052, .038, .042]
    for q in (ps, pf): V.forma(pata(*q), longe, vol=.002, larg=.05 * k, nivel=nivel - .0006)
    V.forma(pata([(.03, .63), (-.10, .60), (-.20, .68), (-.22, .82), (-.14, .90)], [.050, .036, .028, .022, .004]), cor, vol=.002, larg=.02 * k, nivel=nivel)
    corpo = via(cur([(.60, .83), (.665, .935), (.735, .955), (.785, .925), (.90, .915), (.935, .893), (.925, .868), (.85, .852), (.775, .828), (.725, .74), (.690, .60), (.655, .50), (.575, .415), (.44, .425), (.30, .485), (.17, .525), (.03, .52), (-.015, .60), (.04, .672), (.18, .700), (.36, .672), (.50, .690), (.560, .750)], 7, True))
    for q in (qs, qf): corpo = skia.Op(corpo, pata(*q), U)
    V.forma(corpo, cor, vol=.0036, larg=.085 * k, nivel=nivel); l = lambda q, w=1.: V.traco(f(cur(q, 8)), [.0003, V.fio * w, .0003], '#7a4630')
    l([(.44, .66), (.40, .54), (.46, .44)]); l([(.63, .70), (.66, .58), (.60, .50)]); l([(.25, .55), (.29, .45), (.24, .36)]); [l([(.36 - i * .035, .60 - i * .008), (.345 - i * .035, .53), (.36 - i * .035, .48 + i * .010)], .7) for i in range(4)]; l([(.85, .872), (.90, .876), (.925, .882)], .9)
    V.forma(f(cur([(.665, .925), (.615, .900), (.565, .830), (.590, .800), (.640, .840), (.690, .895)], 6, True)), '#a9764a', vol=.0016, larg=.03 * k, nivel=nivel + .003, linha=.8); V.forma(f(cur([(.775, .905), (.790, .915), (.806, .906), (.792, .898)], 4, True)), '#2a1712', vol=0, larg=.01, nivel=nivel + .003, linha=0, sombra=0); V.forma(f(cur([(.918, .902), (.940, .896), (.930, .878), (.915, .884)], 4, True)), '#2a1712', vol=0, larg=.01, nivel=nivel + .003, linha=0, sombra=0)
    V.traco(f(cur([(.572, .748), (.635, .700), (.708, .712)])), .040 * k, coleira, .001, pontas=(0, 0)); V.forma(f(cur(A(.70, .690) + .020 * np.stack([np.cos(np.arange(8) * pi / 4), np.sin(np.arange(8) * pi / 4)], 1), 2, True)), '#d9a23f', larg=.01, nivel=nivel + .002, linha=.6); return V


def cratera(V, x, y, k, nivel=.0040):
    """The great bowl of the feast on its stand, the wine and the water in it, ivy round its neck."""
    f = lambda q: np.asarray(q, float) * k + [x, y]; B = '#b98a45'
    for s in (-1, 1): V.traco(f(cur([(s * .17, .55), (s * .30, .60), (s * .33, .74), (s * .26, .83)])), .040 * k, V.linha); V.traco(f(cur([(s * .17, .55), (s * .30, .60), (s * .33, .74), (s * .26, .83)])), .030 * k, B, .004)
    torneado(V, (x, y), 0, k, [(0, .20), (.02, .20), (.035, .16), (.06, .15), (.10, .07), (.20, .055), (.28, .06), (.31, .10), (.33, .10), (.345, .07), (.38, .10), (.46, .185), (.54, .225), (.60, .230), (.64, .215), (.66, .205), (.78, .230), (.86, .272), (.885, .285), (.90, .280)], B, nivel, .010)
    g = em((x, y), 0, k); cinta(V, g, .655, .672, .205, .205, '#7a4f24'); cinta(V, g, .375, .392, .105, .105, '#7a4f24'); cinta(V, g, .315, .330, .10, .10, '#7a4f24')
    for i in range(13): a = (i - 6) / 6.6; X = sin(a * pi / 2); w = cos(a * pi / 2); V.traco(g([(X * .055 + .0, .385), (X * .17, .47), (X * .215, .555)]), np.array([.004, .020 * w + .006, .003]) * k, '#dcb873', .0006)   # (the gadroons)
    for i in range(9): a = (i - 4) / 4.8; X = sin(a * pi / 2); folhinha(V, g([(X * .215, .72 + .030 * (i % 2) - .02 * cos(a * pi / 2))])[0], radians(60 if i % 2 else -70), .058 * k * (.45 + .55 * cos(a * pi / 2)), '#4f3318', nivel=.0008)
    V.forma(g(cur([(-.262, .884), (0, .905), (.262, .884), (0, .862)], 10, True)), '#5a1c22', vol=0, larg=.01, nivel=nivel + .008, linha=.6, sombra=0); return g


def cara_cores(pele, corado=None, cab=('#5a3522', '#2f1a12', '#8a5a34'), fita='#c9983f', labio='#a4452f'):
    if corado is None: corado = '#%02x%02x%02x' % tuple(int(int(pele[i:i + 2], 16) * .87 + c * .13) for i, c in ((1, 0xd0), (3, 0x90), (5, 0x6a)))
    return dict(pele=pele, dedo=pele, orelha=pele, corado=corado, sombra='#dcc4a0', cabelo=cab[0], cacho=cab[0], barba=cab[0], mecha=cab[1], claro=cab[2], fita=fita, veu='#efe6d2', linha='#4a2418', olho='#fbf5e6', iris='#2a1712', labio=labio)
