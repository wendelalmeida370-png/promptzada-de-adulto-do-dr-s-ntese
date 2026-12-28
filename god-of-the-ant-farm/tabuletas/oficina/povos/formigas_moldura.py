# formigas_moldura: what every tablet of the Ant Farm shares — the wooden frame of a vivarium with its brass corners and, inside it, a border of
# earth where thin tunnels run and tiny ants walk; the back (the whole farm in section: its tunnels are an eye); the medallion (a lens in a brass rim).
from formigas import *
import carta, os

LUZ_M = [((-.5, .75, .55), '#ffe6bd', 1.9), ((.6, -.3, .5), AMBAR, .9)]
LATAO, NOGUEIRA = FOLHA_OURO, ('#56321a', '#2e180b')


def tabua(V, x0, y0, x1, y1, seed, z=.012, deitada=True, cor=NOGUEIRA, luz=(-.5, .6), pontas=(0, 0)):
    """A plank of walnut: its grain along it, its edges rounded, light from above. pontas: how much each end is cut aslant (a mitre)."""
    w = y1 - y0 if deitada else x1 - x0
    f = [(x0 + pontas[0] * 0, y0), (x1, y0), (x1 - pontas[1], y1), (x0 + pontas[0], y1)] if deitada else [(x0, y0), (x1, y0 + pontas[0]), (x1, y1 - pontas[1]), (x0, y1)]
    m = V.masc(f); X, Y = (V.X, V.Y) if deitada else (V.Y, V.X); q = V._jan((x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2 + .01)
    a = ruido(V.ny, max(8, V.nx // 30), .010 * V.px, seed, 4, False, False, .62) if deitada else ruido(max(8, V.ny // 30), V.nx, .010 * V.px, seed, 4, False, False, .62)
    a = nd.zoom(a, (V.ny / a.shape[0], V.nx / a.shape[1]), order=1); f_ = np.sin((X * 0 + Y) * 420 + a * 7 + V.ruido(.25, seed + 1, 2) * 9) * .5 + .5
    t = np.clip((Y - (y0 if deitada else x0)) / w, 0, 1); c = cl(cor[1]) + (cl(cor[0]) - cl(cor[1])) * np.clip(.55 + a * .7 - f_ * .35, 0, 1.2)[..., None]
    poro = passo(.45, .8, nd.zoom(ruido(V.ny // 1, max(8, V.nx // 40), 2.5, seed + 3, 2, False, False), (1, V.nx / max(8, V.nx // 40)),
        order=1) if deitada else nd.zoom(ruido(max(8, V.ny // 40), V.nx, 2.5, seed + 3, 2, False, False), (V.ny / max(8, V.ny // 40), 1), order=1))
    c *= (1 - poro * .35)[..., None]
    h = np.sqrt(np.clip(1 - (2 * t - 1) ** 6, 0, 1)) * .010 + a * .0007 - f_ * .0003 - poro * .0005; gy, gx = np.gradient(h, 1 / V.px); n = np.stack([-gx, gy], -1)
    L = np.clip(1 + n[..., 0] * luz[0] * 1.4 + n[..., 1] * luz[1] * 1.4, .25, 2.0); V.poe(m, c * L[..., None]); V.n += (n - V.n) * m[..., None]; V.z += (z + h - V.z) * m
    V.g *= (1 - m)[..., None]; V.r += (.42 - V.r) * m; V.m *= 1 - m


def canto(V, x, y, sx, sy, k=1.):
    """A small corner of brass, screwed on: two arms, a rounded inside, a line pressed round it."""
    p = lambda a, b: (x + sx * a * k, y + sy * b * k)
    f = cv_reto([p(.004, .004), p(.118, .004), p(.128, .020), p(.118, .037), p(.062, .037), p(.037, .062), p(.037, .118), p(.020, .128), p(.004, .118)], .006 * k)
    linha = mo.via(ab([p(.110, .011), p(.112, .020), p(.106, .030), p(.060, .030), p(.044, .036), p(.036, .044), p(.030, .060), p(.030, .106), p(.020, .112), p(.011, .110)], 6), False)
    m = V.masc(f); r = V.masc(linha, traco=.0016 * k, fecha=False); d = np.clip(nd.distance_transform_edt(m > .5) / V.px / (.0045 * k), 0, 1)
    h = np.sqrt(1 - (1 - d) ** 2) * .0040 * k - V.borra(r, .0008) * .0022 * k + V.ruido(.010, 5, 3) * .00025
    parafusos = [p(.020, .020), p(.096, .0205), p(.0205, .096)]
    for i, (a, b) in enumerate(parafusos):
        q = np.hypot(V.X - a, V.Y - b) / (.0078 * k); h += np.where(q < 1, np.sqrt(np.maximum(1 - q * q, 0)) * .0030 * k, 0); g = .7 + i * 1.3
        h -= (np.abs((V.X - a) * sin(g) - (V.Y - b) * cos(g)) < .0011 * k) * (q < .9) * .0022 * k
    metal(V, m, h, .030)


def metal(V, m, h, z, cor=LATAO, luz=(-.5, .6), escuro=1.):
    """Brass where a mask says, with the height told; the dark settles in its hollows."""
    gy, gx = np.gradient(nd.gaussian_filter(h, .8), 1 / V.px); n = np.stack([-gx, gy], -1); f = np.clip((V.borra(h, .004) - h) / .0012, 0, 1)
    L = np.clip(.80 + n[..., 0] * luz[0] * .75 + n[..., 1] * luz[1] * .75, .16, 1.5) * (1 - f * .55 * escuro) * (1 + V.ruido(.03, 15, 3) * .14)
    V.poe(m, cl(cor) * L[..., None]); V.n += (n * 1.1 - V.n) * m[..., None]; V.z += (z + h - V.z) * m; V.m = np.where(m > .5, 1, V.m * (1 - m)); V.r += (.32 + f * .2 - V.r) * m
    V.g *= (1 - m)[..., None]


def cv_reto(P, r):
    """A straight-sided outline, its corners eased by r."""
    P = np.asarray(P, float); q = skia.Path(); n = len(P)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = b + norm(a - b) * min(r, np.linalg.norm(a - b) * .45), b + norm(c - b) * min(r, np.linalg.norm(c - b) * .45)
        (q.moveTo if i == 0 else q.lineTo)(float(u[0]), float(u[1])); q.quadTo(float(b[0]), float(b[1]), float(v[0]), float(v[1]))
    q.close(); return q


def redondo(x0, y0, x1, y1, r): return cv_reto(caixa(x0, y0, x1, y1), r)


def etiqueta(V, caixa_, cor, r=.016, z=.020, seed=3, escura=False):
    """A plate for the game to write on: old horn, polished, calm; a fine line runs inside its edge."""
    x0, y0, x1, y1 = caixa_; m = V.masc(redondo(x0, y0, x1, y1, r)); d = nd.distance_transform_edt(m > .5) / V.px; t = np.clip(d / .008, 0, 1)
    h = np.sqrt(1 - (1 - t) ** 2) * .006 - np.exp(-((d - .0125) / .0011) ** 2) * .0010 + V.ruido(.06, seed, 3) * .0002; gy, gx = np.gradient(h, 1 / V.px); n = np.stack([-gx, gy], -1)
    V.vezes(1 - np.clip(V.borra(m, .008) * 1.3 - m, 0, 1) * .75)
    c = cl(cor) * np.clip(1 + V.ruido(.20, seed + 1, 4, .55, 4.) * .10 + V.ruido(.012, seed + 2, 3, .6, 8.) * .05 - passo(.05, .0, d) * .22, .5, 1.3)[...,
        None] * np.clip(1 + n[..., 1] * .5 - n[..., 0] * .4, .4, 1.7)[..., None]
    V.poe(m, c); V.poe(m * np.exp(-((d - .0125) / .0012) ** 2), '#7a4a1e' if not escura else '#c98a3c', .55); V.g *= (1 - m)[..., None]; V.n += (n - V.n) * m[..., None]
    V.z += (z + h - V.z) * m; V.r += (.50 - V.r) * m


JAN = (.084, .374, .916, 1.316)                                       # (the opening: a little inside what the window may be)


def _tuneis():
    """The thin tunnels of the border: round the window, between the plates, with rooms and blind ends."""
    r = np.random.default_rng(5); x0, y0, x1, y1 = JAN; a, b = .0605, .9395; T = []; on = lambda P, k=.0035: [(x + r.normal(0, k), y + r.normal(0, k)) for x, y in P]
    esq = on([(a, y) for y in np.linspace(.218, 1.336, 17)]); dir_ = on([(b, y) for y in np.linspace(.218, 1.336, 17)]); cima = on([(x, 1.339) for x in np.linspace(a, b, 15)])
    baixo = on([(x, .357) for x in np.linspace(a, b, 15)], .0025); meio = on([(x, .2175) for x in np.linspace(a, b, 15)], .0012)
    for q, w in ((esq, .0125), (dir_, .0125), (cima, .0125), (baixo, .0110), (meio, .0075)): T.append(veia(q, [w * r.uniform(.8, 1.2) for _ in range(9)], 6))
    for x, y in ((a, 1.02), (b, .86), (a, .56), (b, .47), (b, 1.17), (.40, 1.339), (.70, 1.339), (.30, .357), (.64, .357), (a + .002, .335), (b - .002, .30)):
        T.append(bola(x, y, .0105 + r.uniform(0, .003), .0090 + r.uniform(0, .004), r.uniform(0, 3), 20))
    return T


def moldura():
    V = Vidro(61, 1., 1.4, 800, 1120)
    terra(V, [(2, '#5c3a20'), (1.18, '#7a5230'), (.98, '#54311b'), (.70, '#80582f'), (.52, '#472817'), (.36, '#5c3820'), (.21, '#321d10')], 7, .02, 1., 260); V.vezes(.80); T = _tuneis()
    m = V.masc(*T); cava(V, m, '#c06a20', '#d99a4a', .50, .014, .0028, .007, funda=.0035)   # (at rest; they burn when the tablet is lit: the mask)
    x0, y0, x1, y1 = JAN; j = redondo(x0, y0, x1, y1, .022)
    etiqueta(V, (.074, .2305, .926, .3420), '#e2bd78', z=.022, seed=3); etiqueta(V, (.074, .0745, .926, .2040), '#3a2314', z=.022, seed=8, escura=True)
    # the frame of walnut, its corners of brass, the empty setting of the stone
    b = .046; tabua(V, 0, 0, 1, .062, 21, .020, True); tabua(V, 0, 1.4 - b, 1, 1.4, 22, .020, True); tabua(V, 0, .062, b, 1.4 - b, 23, .017, False)
    tabua(V, 1 - b, .062, 1, 1.4 - b, 24, .017, False)
    fora = np.clip(V.masc(caixa(b, .062, 1 - b, 1.4 - b)), 0, 1); V.vezes(1 - np.clip(desloca(V.borra(1 - fora, .008), 5, 8), 0, 1) * fora * (1 - V.masc(j)) * .62)
    for x, y, sx, sy in ((0, 0, 1, 1), (1, 0, -1, 1), (0, 1.4, 1, -1), (1, 1.4, -1, -1)): canto(V, x, y, sx, sy)
    engaste(V, *PEDRA_RARA); vidro(V, JAN, j)
    # her small people, on their way round; one has found the brass, and goes over it
    C = Corpo(V); M = pele(C, '#1c0c06', '#6a2e14', '#30150a', brilho=1.)
    for x, y, g, k, p in ((.0570, .835, pi / 2 + .05, .098, .3), (.9440, 1.060, -pi / 2 - .06, .098, 1.7), (.640, 1.3440, -.05, .092, 2.9), (.905, .0290, pi - .16, .098, 1.1), (.0585, .640, pi / 2 - .08, .070, 4.)):
        formiga(C, Posto(x, y, k, gira(0, 0, g) @ gira(.12, .95, 0), .040, 0), M, passo_=p, dentes=0, lados=(1, -1))
    V.vezes(1 - V.sombra_chao(C, (.005, -.007), .004) * .60); C.pinta([((-.5, .75, .55), '#ffe6bd', 2.6), ((.6, -.3, .5), AMBAR, .9)], ambiente(), sombra=.03)
    buraco = V.masc(j); V.poe(buraco, '#0c0806'); V.z -= buraco * V.z; V.n *= (1 - buraco)[..., None]; q = V.pronto(1.0, .8, .030, cheio=.040)
    print(grava_moldura(q, 'formigas', j, T))


def vidro(V, caixa_, j, w=.0125):
    """The edge of the pane, cut aslant all round the window: green-blue as thick glass is, a bright line at its lip, a chip in it, the lamp in one corner."""
    x0, y0, x1, y1 = caixa_; b = np.clip(V.masc(redondo(x0 - w, y0 - w, x1 + w, y1 + w, .030)) - V.masc(j), 0, 1); d = np.maximum.reduce([x0 - V.X, V.X - x1, y0 - V.Y, V.Y - y1]); t = np.clip(d / w, 0, 1)
    dx = np.where(V.X < x0, -1, np.where(V.X > x1, 1, 0)); dy = np.where(V.Y < y0, -1, np.where(V.Y > y1, 1, 0)); L = np.clip(.62 - dy * .34 + dx * .20 + V.ruido(.12, 64, 3) * .25, .12, 1.3)
    V.poe(b, cl('#3f6f74')[None, None] * L[..., None] + cl('#0c1c22') * .8, .90); V.g *= (1 - b * .9)[..., None]
    V.n += (np.stack([-dx, -dy], -1) * (.42 / np.maximum(np.hypot(dx, dy), 1))[..., None] * np.where(dx * dy, .4, 1)[..., None] - V.n) * b[..., None]; V.r += (.10 - V.r) * b; V.m *= 1 - b; V.z += (.012 - V.z) * b
    V.brilha(b * np.exp(-((t - .12) / .10) ** 2) * (.25 + .75 * np.clip(L, 0, 1)), '#a8dfe0', .55); V.vezes(1 - b * np.exp(-((t - 1) / .16) ** 2) * .6)
    q = np.hypot(V.X - x0 - .02, V.Y - y1 + .02); V.brilha(b * np.exp(-(q / .085) ** 2) * (.4 + .6 * np.sin(t * 9) ** 2), '#e8f6ff', .85); V.brilha(b * np.exp(-((V.Y - .62) / .05) ** 2) * (V.X > .5), '#ffb860', .50)
    for x, y, r_ in ((x1 + w, .945, .0110), (x0 - w, .505, .0080)):   # (two chips: a shell of broken light)
        e = np.hypot(V.X - x, (V.Y - y) * .55) / r_ + V.ruido(.004, 12, 2) * .22; V.brilha(b * passo(1.05, .9, e) * (.25 + .75 * np.clip(np.sin(e * 9), 0, 1)), '#dff4f6', .60)


def engaste(V, x, y, r):
    """The setting of the stone of rarity: a small brass cup with four claws, empty."""
    d = np.hypot(V.X - x, V.Y - y); m = passo(r * 1.30, r * 1.24, d); h = np.exp(-((d - r * 1.10) / (r * .16)) ** 2) * r * .26; a = np.arctan2(V.Y - y, V.X - x)
    for i in range(4):
        t = pi / 4 + i * pi / 2; u, v = x + cos(t) * r * 1.08, y + sin(t) * r * 1.08; q = np.hypot(V.X - u, V.Y - v) / (r * .24)
        h = np.maximum(h, np.sqrt(np.maximum(1 - q * q, 0)) * r * .42); m = np.maximum(m, passo(1.04, .96, q))
    metal(V, m, h, .034); f = passo(r * .98, r * .92, d); V.poe(f, '#120a06'); V.m = np.where(f > .5, 0, V.m); V.r += (.6 - V.r) * f; V.n *= (1 - f)[..., None]


def verso():
    """The whole farm, by lamplight: under a palace no bigger than a thimble the tunnels make an eye, and in its pupil the queen."""
    V = Vidro(71, 1., 1.4, 800, 1120); cx, cy = .5, .66; L = .22 + 1.05 * V.sopro(cx, cy, .52, .60)
    terra(V, [(2, '#6a4526'), (1.10, '#8a5a2e'), (.93, '#9a6a38'), (.72, '#6e4022'), (.46, '#5a3219'), (.28, '#3e2212'), (.13, '#28150b')], 9, .03, 1., 170, L); h0 = 1.165
    ceu = cl('#12203a') + (cl('#e8a24a') - cl('#12203a')) * (np.exp(-((V.X - .5) / .34) ** 2 - ((V.Y - h0) / .13) ** 2))[..., None]
    chao = h0 + .004 * np.sin(V.X * 17) + V.ruido(.05, 9, 3) * .004; s = passo(chao - .0012, chao + .0012, V.Y); V.c += (ceu - V.c) * s[..., None]; V.n *= (1 - s)[..., None]
    r = np.random.default_rng(3)
    for _ in range(50): x, y = r.uniform(.06, .94), r.uniform(h0 + .02, 1.36); V.sopro_em(x, y, .0014, '#dcecff', r.uniform(.2, 1.2) * min(1, abs(x - .5) * 4))
    amend = lambda k, n=40, a=1., b=1.: np.concatenate([np.stack([cx + np.linspace(-1, 1, n) * .385 * k, cy + (1 - np.linspace(-1, 1, n) ** 2) ** .85 * .235 * k * a], 1),
        np.stack([cx + np.linspace(1, -1, n) * .385 * k, cy - (1 - np.linspace(1, -1, n) ** 2) ** .85 * .205 * k * b], 1)[1:-1]])
    E = amend(1.); T = [mo.fita(np.concatenate([E, E[:2]]), .024, (0, 0))]; I = .150; T.append(mo.fita(bola(cx, cy + .005, I, n=80)[list(range(80)) + [0, 1]], .017, (0, 0)))
    # the iris: tunnels from the ring inward, each to a room; the lashes: ways up to the light and down to the dark
    for i in range(20):
        a = 2 * pi * i / 20 + .05 * sin(i * 2.3); c, s_ = cos(a), sin(a); r0 = .099 + .008 * (i % 2)
        T.append(veia([(cx + c * I, cy + .005 + s_ * I), (cx + cos(a + .06) * .125, cy + .005 + sin(a + .06) * .125), (cx + c * r0, cy + .005 + s_ * r0)], [.007, .008, .009]))
        T.append(bola(cx + c * (r0 + .010), cy + .005 + s_ * (r0 + .010), .0145, .0100, a, 20))
    n = len(E); sup = E[:40]; inf = E[40:]
    for i, u in enumerate(np.linspace(.09, .91, 11)):
        p = sup[int(u * 39)]; x = cx + (p[0] - cx) * 1.13; topo = h0 - .005; m_ = (p + [x, topo]) / 2 + [r.normal(0, .010), 0]; T.append(veia([p, m_, (x, topo + .012)], [.013, .009, .011]))
        if i % 2: T.append(bola(m_[0], m_[1], .024, .015, r.normal(0, .3), 24))
    for i, u in enumerate(np.linspace(.08, .92, 10)):
        p = inf[int(u * (len(inf) - 1))]; x = cx + (p[0] - cx) * (1.10 + .06 * sin(i)); y = .135 + .09 * abs(sin(i * 1.7)) + .10 * abs(p[0] - cx)
        q = np.array([p[0] + r.normal(0, .014), (p[1] + y) / 2]); T += [veia([p, q, (x, y)], [.013, .010, .009]), bola(x, y, .034, .021, r.normal(0, .25), 24)]
    for x, y in ((.115, .86), (.885, .86), (.115, .44), (.885, .44)):
        T.append(bola(x, y, .030, .022, 0, 24)); s1 = np.sign(cx - x)
        T.append(veia([(x, y), (x + s1 * .05, y + (.02 if y > .6 else -.02)), (cx - s1 * .30, cy + (.155 if y > .6 else -.135))], [.012, .009, .012]))
    T.append(bola(cx, cy + .005, .080, n=50)); m = V.masc(*T); w1, w2 = V.ruido(.05, 71, 2) * 6, V.ruido(.05, 72, 2) * 6; J, K = np.meshgrid(np.arange(V.ny), np.arange(V.nx), indexing='ij')
    m = passo(.40, .60, V.borra(nd.map_coordinates(m, [J + w1, K + w2], order=1, mode='nearest'), .0020))
    cava(V, m, '#ee922c', '#ffe6a8', 1.05, .03, .0045, .022, .55 + .75 * V.sopro(cx, cy, .32), funda=.006)
    for i, u in enumerate(np.linspace(.08, .92, 10)):
        p = inf[int(u * (len(inf) - 1))]; x = cx + (p[0] - cx) * (1.10 + .06 * sin(i)); y = .135 + .09 * abs(sin(i * 1.7)) + .10 * abs(p[0] - cx); C = Corpo(V)
        o = C.materia('#fff0d0', .5, .3, .3, '#ffce8a')
        for j in range(5): C.elip(Posto(0, 0, 1, persp=0), (x + (j - 2) * .0105, y - .008 + (j % 2) * .008, .01), (.0052, .0085, .0052), o, gira(0, 0, r.normal(0, .3)))
        C.pinta(LUZ_M, ambiente(forca=.5))
    C = Corpo(V); ouro_ = C.materia(FOLHA_OURO, .8, .3, .2, LAMBAR, None, 1); M = pele(C, '#200d08', '#6a3018', '#3a180c', '#ffb060', '#ffd08a')
    H, G = formiga(C, Posto(cx + .008, cy + .002, .150, gira(.55, .1, .05), .02, .3), M, (0, .15, 0), 1.20, k_ventre=1.15, dentes=0, passo_=.8); coroa(C, H, 1.15, ouro_)
    M2 = pele(C, brilho=.6)
    for i in range(16):
        u = i / 16 * (n - 1); a, b = E[int(u)], E[(int(u) + 1) % n]; g = atan2(*(b - a)[::-1])
        formiga(C, Posto(a[0], a[1], .040, gira(0, 0, g) @ gira(.15, .9, 0), .015, 0), M2, passo_=i * 1.9, dentes=0) if i % 4 != 3 else None
    C.pinta(LUZ_M, ambiente(), sombra=.03); grama(V, h0, 200, .8); palacio(V, .5 - .43 * .30, h0 - .002, .30, .10, '#5a3a4a'); V.brilha(V.sopro(.5, h0 + .03, .14, .06), '#ffc060', .10)
    pano(V, ((.10, .16, 1.), (.62, .05, .7)), k=.07, riscos=8, seed=73, dedo=(.79, .30, .062, .4), k_dedo=.12); b = .046
    tabua(V, 0, 0, 1, b, 31, .020, True); tabua(V, 0, 1.4 - b, 1, 1.4, 32, .020, True); tabua(V, 0, b, b, 1.4 - b, 33, .017, False); tabua(V, 1 - b, b, 1, 1.4 - b, 34, .017, False)
    d = V.masc(caixa(b, b, 1 - b, 1.4 - b)); V.vezes(1 - np.clip(desloca(V.borra(1 - d, .010), 5, 8), 0, 1) * d * .7); V.g *= (1 - np.clip(V.borra(1 - d, .010), 0, 1) * d * .7)[..., None]
    for x, y, sx, sy in ((0, 0, 1, 1), (1, 0, -1, 1), (0, 1.4, 1, -1), (1, 1.4, -1, -1)): canto(V, x, y, sx, sy, 1.15)
    q = V.pronto(1.0, .8, .030, cheio=.040); print(grava_verso(q, 'formigas')); base = os.path.join(carta.JOGO, 'arte', 'versos', 'formigas')
    [grava_dois(q, base, c, e) for c, e in ((82, 76), (80, 66), (76, 56), (72, 48)) if sum(os.path.getsize(base + x) for x in ('.webp', '-r.jpg')) > 262 * 1024]


def medalha():
    """A lens in a brass rim, over the dark: a little of the farm's amber at its foot, someone's window at its head."""
    V = Vidro(81, .24, .24, 256, 256, 3); x, y = V.X - .12, V.Y - .12; d = np.hypot(x, y); a = np.arctan2(y, x); R = .086
    V.c = cl('#1a0f0a') + cl('#6a3512') * (np.exp(-((d - R) / .018) ** 2) * passo(.2, -.9, y / R) * .9)[..., None]
    lente = passo(R + .001, R - .001, d); V.n = np.stack([x, y], -1) / R * .28 * passo(R * .55, R, d)[..., None]
    V.brilha(np.exp(-((d - R * .93) / .0030) ** 2) * passo(.05, .75, sin_(a - .95)) * lente, FRIO, .80)
    V.brilha(np.exp(-((d - R * .93) / .0024) ** 2) * passo(.3, 1., sin_(a + .75)) * lente, AMBAR, .75)
    j = np.exp(-(((x + .030) * .75 + (y - .066) * .5) / .020) ** 4 - ((-(x + .030) * .5 + (y - .066) * .75) / .0058) ** 4); V.brilha(j, FRIO, .20)
    m = passo(.1125, .1115, d) * passo(R - .0005, R + .0005, d); t = (d - R) / (.112 - R); h = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)) * .0085
    serr = passo(.62, .70, t) * passo(.99, .93, t); h = h - serr * .0016 * (np.cos(a * 72) * .5 + .5) - np.exp(-((t - .60) / .035) ** 2) * .0016 - np.exp(-((t - .16) / .04) ** 2) * .0012
    metal(V, m, h, .012); C = Corpo(V); M = pele(C, '#2a120a', '#8a3f1c', '#45200f', brilho=1.); g = -.62   # (someone small, going round the inside of the rim)
    formiga(C, Posto(.12 + cos(g) * .0655, .12 + sin(g) * .0655, .062, gira(0, 0, g + pi / 2) @ gira(.35, .10, 0), .004, 0), M, passo_=.6, dentes=0); C.pinta([((-.5, .75, .55), '#ffe6bd', 2.4), ((.7, -.6, .3), AMBAR, 2.0)], ambiente(), sombra=0)
    V.r = np.where(lente > .5, .22, V.r); V.vezes(1 - passo(R - .010, R, d) * lente * .35)
    print(grava_medalha(V.pronto(1.0, .9, .012, cheio=.02), 'formigas'))


def sin_(x): return np.sin(x) * .5 + .5


if __name__ == '__main__':
    F = dict(moldura=moldura, verso=verso, medalha=medalha)
    for k in [a for a in sys.argv[1:] if a in F] or F: F[k]()
