# formigas_rosto: who looks through the glass (arte/gente/formigas/deus) — not a face: an eye, immense and tender, at the pane, the whole farm of ants
# in its pupil, and the tips of two fingers resting on the glass.
from formigas import *

CIMA = [(.085, .440), (.140, .512), (.228, .584), (.335, .624), (.445, .624), (.555, .584), (.640, .522), (.708, .452)]   # (the edge of the upper lid, from the nose outward)
BAIXO = [(.085, .440), (.160, .408), (.250, .374), (.360, .353), (.470, .355), (.580, .383), (.655, .408), (.708, .452)]
IRIS = (.396, .492, .162)


def borda_(P, V, passo_=1.5): Q = mo.curva(P, 24); return np.interp(V.X[0], Q[:, 0], Q[:, 1], left=np.nan, right=np.nan)


def fazenda(n=420):
    """The farm as the eye sees it: a little lit box of earth, its tunnels, the palace on its top. → light, n × n"""
    v = Vidro(91, .40, .40, n // 2, n // 2); terra(v, [(1, '#8a5a2e'), (.25, '#a06a36'), (.17, '#6e4022'), (.08, '#40240f')], 4, .010, 1., 24); h0 = .275
    s = passo(h0 - .001, h0 + .001, v.Y); v.c += (cl('#ffd693') * .8 - v.c) * s[..., None]
    T = [veia([(.05, h0), (.07, .235), (.13, .215), (.20, .225), (.28, .205), (.36, .215)], [.012, .014, .018]),
        veia([(.20, .225), (.19, .17), (.12, .13), (.05, .125)], [.014, .016, .020]), veia([(.28, .205), (.30, .14), (.24, .09), (.14, .06)], [.014, .017, .022]),
        veia([(.30, .14), (.37, .11)], [.012, .016]), veia([(.33, h0), (.34, .245), (.33, .21)], [.012, .014])] + [bola(x, y, a, b, n=24) for x, y, a,
        b in ((.20, .222, .032, .020), (.06, .125, .030, .022), (.14, .062, .036, .024), (.36, .112, .026, .020), (.235, .092, .026, .018))]
    cava(v, v.masc(*T), '#ffa63a', '#fff0c0', 1.3, .02, .005, .02); palacio(v, .02, h0, .46, 0, kk=1.1); C = Corpo(v); M = pele(C)
    [formiga(C, Posto(x, y, k, gira(.3, 0, r), .01, .2), M, dentes=0, passo_=x * 30) for x, y, k, r in ((.20, .220, .040, 0), (.14, .058, .050, 0), (.10, .128, .036, .3))]
    C.pinta(LUZ_DE_FORA, ambiente()); return v.c + v.g


def deus():
    V = Vidro(101); X, Y = V.X, V.Y; cx, cy, R = IRIS; sup, inf = borda_(CIMA, V), borda_(BAIXO, V); fora_x = np.isnan(sup); s_ = np.where(fora_x, .445, sup)[None]
    i_ = np.where(fora_x, .445, inf)[None]
    olho = np.where(fora_x[None], 0, passo(-.0008, .0008, s_ - Y) * passo(-.0008, .0008, Y - i_)).astype(np.float32); ds = Y - s_; di = i_ - Y
    fio_ = np.interp(X[0], [-.30, .085, .11, .68, .708, 1.1], [.20, .44, .47, .47, .452, .16]); su = np.where(fora_x, fio_, sup)
    dl = Y - nd.gaussian_filter1d(su, .024 * V.px, mode='nearest')[None]
    lado = np.exp(-(np.clip(np.maximum(.10 - X, X - .695), 0, 1) / .035) ** 2); canto_ = np.clip(np.minimum(X - .095, .708 - X) / .10, 0, 1)
    # the skin: the lid that rounds over the ball, the fold above it, the brow, the soft cushion under the eye, the lines of someone who smiles
    dobra = .036 + .026 * np.clip(canto_, 0, 1); g = lambda v, s: np.exp(-(v / s) ** 2); pele_ = passo(-.004, .004, np.maximum(ds, di))
    h = .070 * g(np.hypot((X - .39) * .72, Y - .50), .22) + .022 * g(ds - dobra * .48, .024) * canto_ ** .5 - .018 * g(ds - dobra, .0090) * passo(.0, .55,
        canto_) + .026 * g(dl - dobra - .045, .042) + .070 * g(Y - .87 - .03 * np.sin((X - .1) * 4), .085)
    h += .0130 * g(di - .016, .013) * canto_ - .0095 * g(di - .040 - .012 * np.sin((X - .1) * 5), .0085) * canto_ + .020 * g(di - .072,
        .030) * canto_ - .012 * g(di - .120 + .10 * (X - .3), .020) * passo(.60, .25, X) + .090 * passo(.17, -.08, X + (Y - .45) * .12)
    ang = np.arctan2(Y - .445, X - .708); dc = np.hypot(X - .708, Y - .445)
    for a, f in ((.42, .8), (.10, 1.), (-.20, 1.), (-.52, .8)): h -= .0042 * f * g((ang - a - .9 * (dc - .05)) * np.maximum(dc, .01), .0036) * passo(.014, .034, dc) * passo(.13, .06, dc)
    poro = V.ruido(.0052, 5, 2, .6); h += (poro * .0005 + V.ruido(.045, 6, 2, .5) * .0008) * (1 - .6 * g(ds, .02))
    poros = passo(.50, .95, V.ruido(.0050, 25, 2, .5) + .25 * V.ruido(.08, 26, 2)); h -= poros * .0007; gy, gx = np.gradient(nd.gaussian_filter(h, 1.6), 1 / V.px)
    n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    b = cl('#a67a5c')[None, None] * np.ones_like(V.c); cor_ = np.clip((g(ds, .020) * .5 + g(di, .020) * .8) * lado + g(dc, .04) * .4 + g(np.hypot(X - .09, Y - .44), .06) * .6, 0, 1)
    b += (cl('#a04e3a') - b) * (cor_ * .34)[..., None]; b *= (1 + V.ruido(.12, 11, 4) * .14 + poro * .07 - poros * .16)[..., None]
    b *= (1 - .55 * g(ds - dobra, .010) * canto_ ** .5)[..., None]
    b += (cl('#7a5040') - b) * (g(di - .045, .030) * .30 * canto_)[..., None]; sarda = passo(.62, .80, V.ruido(.012, 13, 2, .5)); b *= (1 - sarda * .16)[..., None]
    lz = lambda d, w=.12: np.clip((n @ norm(d) + w) / (1 + w), 0, 1)[..., None]; dist = np.hypot((X - .40) * .95, Y - .46); farol = np.exp(-(dist / .44) ** 2)[..., None]
    c = b * (lz((.10, -.62, .62)) * cl('#ffe8cc') * 2.2 * farol + lz((-.70, .62, .40)) * cl('#c0b4b0') * .22 + lz((.8, .25, .35)) * cl('#ffc094') * .34 + cl('#6a3a24') * .30)
    hh = norm(norm((.10, -.62, .62)) + [0, 0, 1]); c += (np.clip(n @ hh, 0, 1) ** 22 * .10 * farol[..., 0] * (1 + poro * .5))[..., None] * cl('#ffdcb0')
    hh = norm(norm((-.70, .62, .40)) + [0, 0, 1]); c += (np.clip(n @ hh, 0, 1) ** 14 * .035)[..., None] * cl('#a8c8ee')
    V.c = c.astype(np.float32); V.n = n[..., :2] * .28; V.z = h.astype(np.float32) * .5
    # the brow, soft: it is a little farther from the glass
    r = np.random.default_rng(4); f = []
    for x in r.uniform(.02, .80, 420):
        y = .845 + .045 * sin((x - .02) * 3.6) + r.normal(0, .017); a = .55 - (x - .1) * 1.1 + r.normal(0, .18); L = r.uniform(.035, .065)
        f.append(mo.fita([(x, y), (x + cos(a) * L * .5, y + sin(a) * L * .5 + .002), (x + cos(a - .3) * L, y + sin(a - .3) * L)], [.0032, .0026, .0006]))
    V.poe(V.masc(*f, borrao=.0024), '#24130c', .88)
    # the ball of the eye: the white (that is never white), the honey of the iris in threads, its dark ring
    ex, ey = X - .392, Y - .470; q = np.hypot(ex, ey) / .345; bo = np.sqrt(np.clip(1 - q * q, 0, 1)); nb = np.stack([ex / .345, ey / .345, bo], -1)
    alvo = cl('#d9c9b6') * (.30 + .85 * np.clip(nb @ norm((-.1, -.15, 1)), 0, 1) ** 1.5)[..., None]
    alvo += (cl('#b8604a') - alvo) * (np.clip(g(X - .115, .045) * .8 + g(X - .680, .030) * .5 + (1 - canto_) * .12, 0, .8))[..., None]
    import afresco; ve = nd.zoom(afresco.veios(V.ny // 2, V.nx // 2, 90, 5, .012, 0, 1.0, ((1., 1.), (.5, .6)), .6), 2, order=1)[:V.ny, :V.nx]
    alvo += (cl('#a83a2c') - alvo) * (np.clip(ve, 0, 1) * .30 * passo(R * 1.05, R * 1.9, np.hypot(X - cx, Y - cy)))[..., None]
    d = np.hypot(X - cx, Y - cy) / R; a = np.arctan2(Y - cy, X - cx); pu = .50; na = 2048; rr = np.random.default_rng(9)
    tx = lambda k, s: nd.zoom(ruido(64, na // k, max(1.6, 9 / k), s, 3, True, False, .65), (1, k), order=1, mode='wrap')
    F1 = ruido(48, na, 7, 21, 4, True, False, .7); F2 = ruido(48, na, 26, 22, 3, True, False, .6)
    pol = lambda T, z=1.: nd.map_coordinates(np.pad(T, ((0, 0), (2, 2)), mode='wrap'), [np.clip((d - .4) / .6, 0, 1) * 47 * z, ((a + V.ruido(.03, 31, 2) * .02) / (2 * pi) % 1) * na + 2],
        order=1, mode='nearest')
    F1 = nd.gaussian_filter1d(F1, 7, axis=0); F2 = nd.gaussian_filter1d(F2, 5, axis=0); f1, f2 = pol(F1), pol(F2); col = passo(.66, .56, d + f2 * .07 + f1 * .03)
    ir = cl('#7a4316') + (cl('#e8a03c') - cl('#7a4316')) * np.clip(.50 + f1 * .95 + f2 * .45, 0, 1.25)[..., None]
    ir += (cl('#ffcf73') - ir) * (col * (.35 + .5 * np.clip(f1 + .3, 0, 1)))[..., None]
    ir *= (1 - .72 * passo(.80, 1.0, d) - .25 * passo(.60, .50, d))[..., None]
    ir *= (.55 + .75 * passo(.75, -.9, (Y - cy) / R * .9 + (X - cx) / R * .25) + .25 * passo(-.2, .9, (X - cx) / R))[..., None] * 1.05
    ir *= (1 - passo(pu + .012, pu - .020, d + f1 * .012))[..., None]
    m = passo(1.02, .955, d + f1 * .012); b_ = alvo * (1 - .35 * g(d - 1.03, .10))[..., None]; b_ += (ir - b_) * m[..., None]
    som = passo(.075, .0, -ds - .006 + .010 * np.sin(X * 60) * .3); b_ *= (1 - .62 * som)[..., None]; b_ *= (1 - .25 * passo(.02, .0, -di))[..., None]
    # what it sees: the whole farm, bent by the round of the eye, bright in the black of the pupil and faint over the honey
    fz = fazenda(); u, v = (X - cx) / (R * .46), (Y - cy + R * .02) / (R * .42); k = 1 + .30 * (u * u + v * v); uu, vv = u * k, v * k; N = fz.shape[0]
    amostra = np.stack([nd.map_coordinates(fz[..., i], [(1 - vv) / 2 * N, (uu + 1) / 2 * N], order=1, mode='constant') for i in range(3)], -1)
    cx_ = passo(1.0, .93, np.abs(uu)) * passo(1.0, .93, np.abs(vv)); dentro_ = passo(pu + .03, pu - .06, d)
    halo = g(np.hypot(u, v) - .2, .95) * m * .16; ref = amostra * (cx_ * dentro_ * 1.25)[..., None] + halo[..., None] * cl('#ff9a3a'); b_ = b_ * (1 - (cx_ * dentro_ * .95)[..., None]) + ref
    V.poe(olho, b_); V.n += (np.stack([ex, ey], -1) / .345 * .8 - V.n) * olho[..., None]; V.z += (.030 + bo * .012 - V.z) * olho; V.r = np.where(olho > .5, .12, .55)
    jx, jy = (X - cx + .084 + .16 * (Y - cy - .062) + 1.2 * (Y - cy - .07) ** 2) / .025, (Y - cy - .070 - .25 * (X - cx + .084)) / .031
    jan = passo(1.05, .92, np.abs(jx)) * passo(1.05, .92, np.abs(jy)) * passo(.05, .10, np.abs(jx)) * passo(.05, .10, np.abs(jy)); V.brilha(jan * olho, '#cfe6ff', .62)
    V.brilha(g(d - .86, .045) * passo(.2, 1., np.cos(a + 1.15)) * olho, '#ffd08a', .30)
    # the pink of the corner, the wet edge of the lids
    V.poe(V.masc(cv([(.092, .452), (.112, .474), (.140, .470), (.150, .450), (.136, .430), (.112, .432)], 8), borrao=.0035), '#b05a48', .8); V.sopro_em(.120, .458, .004, '#ffe9d8', .7)
    beira = g(di + .0045, .0050) * passo(.0, .12, canto_) * (Y < .47); V.poe(np.where(fora_x[None], 0, beira), '#c98068', .75)
    V.brilha(np.where(fora_x[None], 0, g(di + .0078, .0014) * passo(.05, .3, canto_) * np.clip(V.ruido(.03, 66, 2) + .6, 0, 1.2) * (Y < .47)), '#fff0dc', .55)
    V.poe(np.where(fora_x[None], 0, g(ds + .001, .0040)), '#1c0d08', .92)
    # the lashes: from the lid's edge out and up, in little sheaves
    S, I = mo.curva(CIMA, 24), mo.curva(BAIXO, 24); f, f2_ = [], []
    for t in np.sort(np.concatenate([np.linspace(.09, .97, 30) + r.normal(0, .010, 30), np.repeat(np.linspace(.12, .95, 22) + r.normal(0, .008, 22), 3) + r.normal(0, .006, 66)])):
        p = S[int(np.clip(t, 0, .999) * len(S))]; a0 = pi / 2 + (.5 - t) * 1.75 + r.normal(0, .07); L = (.070 + .042 * t) * r.uniform(.75, 1.1) * min(1, t * 5); c1 = (.5 - t) * .9 + .08
        f.append(mo.fita(ab([p - [0, .002], p + np.array([cos(a0 - c1 * .5), sin(a0) * .55]) * L * .45, p + np.array([cos(a0 + c1 * .1) * 1.05, sin(a0)]) * L], 7), [.0050, .0036, .0005]))
    for t in np.linspace(.18, .95, 40) + r.normal(0, .008, 40):
        p = I[int(np.clip(t, 0, .999) * len(I))]; a0 = -pi / 2 - (.5 - t) * 1.5 + r.normal(0, .12); L = (.026 + .016 * t) * r.uniform(.7, 1.1)
        f2_.append(mo.fita(ab([p, p + np.array([cos(a0), sin(a0) * .8]) * L * .5, p + np.array([cos(a0 + (t - .4) * .5), sin(a0)]) * L], 6), [.0028, .0021, .0004]))
    lm = V.masc(*f); V.vezes(1 - V.borra(desloca(lm, 5, 14), .004) * .35); V.g *= (1 - lm)[..., None]; V.poe(lm, '#140a07'); V.poe(np.clip(lm - desloca(lm, 0, -2), 0, 1), '#c98a4a', .35)
    lm2 = V.masc(*f2_); V.poe(lm2, '#26130c', .85)
    # farther from the glass, softer: only the eye itself is in focus
    dof = passo(.30, .46, np.hypot((X - .392) * .92, (Y - .50) * 1.12)); bl = np.stack([V.borra(V.c[..., i], .014) for i in range(3)], -1); V.c += (bl - V.c) * dof[..., None]
    V.vezes(1 - .78 * passo(.30, .54, np.hypot(X - .40, (Y - .49) * .92)))
    ponta(V, .655, .222, .098, -.50, 5); ponta(V, .462, .108, .092, -.26, 15)
    V.brilha(V.sopro(.30, .12, .17, .07) * np.clip(V.ruido(.05, 88, 4) * .5 + .8, 0, 1.4), '#c8d8e6', .045); pano(V, ((.04, .12, 1.), (.44, .04, .6)), k=.060, riscos=6, seed=103, poeira=50)
    return V.pronto(1.05, .7, .03)


def ponta(V, x, y, r, g, seed):
    """The tip of a finger resting on the pane: the pad pressed flat and pale, its ridges plain to see, the finger falling away behind it."""
    c, s = cos(g), sin(g); dx, dy = V.X - x, V.Y - y; u, v = dx * c + dy * s, -dx * s + dy * c; t = np.clip(-v / r, 0, 9); w = r * (1.02 + .06 * passo(0, 1.6, t) + .05 * passo(1.6, 3., t))
    d = np.where(v > 0, np.hypot(u, v / 1.12) / r, np.abs(u) / w); m = V.borra(passo(1.015, .985, d), .0022); z = np.sqrt(np.clip(1 - d * d, 0, 1)); n = np.stack([u * c, u * s, z * r], -1)
    n[..., 0] = np.where(v > 0, dx, u * c); n[..., 1] = np.where(v > 0, dy, u * s); n[..., 2] = z * r
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); so = V.borra(desloca(m, 8, 10), .016) * (1 - m); V.vezes(1 - so * .5)
    b = cl('#b08060') * (1 + V.ruido(.03, seed, 3) * .12)[..., None]
    k = np.clip(n @ norm((.05, -.35, .9)), 0, 1)[..., None] * cl('#ffe4c4') * 1.45 + np.clip(n @ norm((-.7, .6, .4)), 0, 1)[..., None] * cl('#b0b4c4') * .34 + cl('#6a3a24') * .30
    bd = (1 - np.clip(n[..., 2:3], 0, 1)) ** 1.8
    cor = b * k + bd * cl('#c8502e') * .26; e = np.hypot(u / (r * .72), (v + r * .06) / (r * .95)); toque = passo(1.12, .62, e)
    lin_, _ = digital(V, x, y - r * .08, r * 1.05, g, seed, .0060); lin_ = V.borra(lin_, .0009); pal = cl('#e0a483') * (.55 + .38 * k.mean(-1, keepdims=True))
    cor += (pal * (1 - (1 - lin_) * .42)[..., None] - cor) * (toque * .85)[..., None]; cor += (cl('#c8543a') * .6 - cor) * (np.exp(-((e - 1.06) / .10) ** 2) * .30)[..., None]
    V.g *= (1 - m)[..., None]; V.poe(m, cor); V.n += (n[..., :2] * .7 * (1 - toque)[..., None] - V.n) * m[..., None]; V.z += (.045 + z * .02 - V.z) * m
    V.brilha(np.exp(-((d - 1.10) / .10) ** 2) * (1 - m) * passo(-1.4, .3, v / r), '#c8dcf0', .07)


FAZ = dict(deus=deus)
if __name__ == '__main__': banca('formigas', FAZ, onde='gente')
