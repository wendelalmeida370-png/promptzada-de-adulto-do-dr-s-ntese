# romano_d: the Roman cameos, the finisher's hand — what was thought anew in the manner of the first hand (romano_a): heads in drilled curls, one great
# gesture, a deep field; and what it added to the kit: fire that burns (labareda), flowers, scrolls, small people of one stone, a sea by night.
from romano_a import *
from romano_a import _curva3, _linha, _pe, _quadro, _touca

# ------------------------------ painted straight on the sheet ------------------------------
_CALOR = [(0, '#5a0f08'), (.16, '#a82408'), (.36, '#e2550e'), (.58, '#ff9a24'), (.78, '#ffd468'), (1., '#fff6d2')]
def _rampa(h, tab=_CALOR):
    x = [a for a, _ in tab]; C = np.array([lin(hexa(b)) for _, b in tab]); return np.stack([np.interp(h, x, C[:, j]) for j in range(3)], -1)


def labareda(F, x, y, larg, alto, n=7, seed=1, z0=.006, rel=.012, vento=0., veu=0., cor_veu='#000000', tab=_CALOR, corte=None, calor=1.):
    """A fire: broad tongues that lean and lick, the far ones red, the near ones shorter and paler, each clear at its root and gone to nothing at its point.
    x, y: the middle of its bed; larg: half the bed; vento: how far the points lean. corte: a mask (0…1) the fire keeps to."""
    g = np.random.default_rng(seed); L = []
    for q, (k, m) in enumerate(((1., n), (.70, max(n - 1, 3)), (.44, max(n - 2, 3)))):
        for i in range(m):
            f = ((i + .5) / m * 2 - 1) * (1 - .13 * q); L.append((q, x + f * larg * .86, larg * g.uniform(.72, 1.05) / m * 1.9, alto * k * (1 - .52 * abs(f) ** 1.5) * g.uniform(.72, 1.12),
                g.uniform(0, 6.3), g.uniform(.5, 1.) * g.choice((-1, 1)), f))
    for q, x0, w, H, fa, am, f in L:
        t = (F.Y - y) / H; d = (t > -.06) & (t < 1); tt = np.clip(t, 0, 1); xc = x0 + w * am * .55 * np.sin(tt * 4.6 + fa) * tt + vento * H * tt ** 1.7 - f * w * .8 * tt ** 1.4
        W = w * np.clip(.62 + 1.15 * tt - 2.3 * tt ** 2 + .53 * tt ** 3, .0, 2) * (1 - tt ** 3) + 1e-5; u = (F.X - xc) / W; m = d & (np.abs(u) < 1)
        if corte is not None: m = m & (corte > .5)
        h = np.clip((1 - np.abs(u) ** 2.2) * (1.02 - .62 * tt) * (.62 + .24 * q) * calor, 0, 1); risca = .07 * np.sin(u * 9 + tt * 7 + fa) * (1 - tt); h = np.clip(h + risca * (h > .05), 0, 1)
        a = np.clip((1 - np.abs(u)) * W * F.px / 1.6, 0, 1) * m * np.clip((1 - tt) * 9, 0, 1); c = _rampa(h, tab); c = c + (lin(hexa(cor_veu)) - c) * veu
        z = z0 + rel * (np.sqrt(np.clip(1 - u * u, 0, 1)) * (.55 + .15 * q) + .12 * q) * (1 - .55 * tt)
        F.c = (F.c * (1 - a[..., None]) + c * a[..., None]).astype(np.float32); F.z = np.where(a > .4, np.maximum(F.z * .0 + z, z), F.z).astype(np.float32)
        F.r = np.where(a > .4, .55, F.r).astype(np.float32); F.m = np.where(a > .4, 0, F.m).astype(np.float32)
    return F


def lambe(F, x, y, r, cor='#ff8a30', k=.5, lado=None):
    """The light of a fire on what stands before it: only on the relief already laid that looks toward the flame."""
    h = borra(F.z, .0025 * F.px, False, False); gx, gy = np.gradient(h, axis=1) * F.px, -np.gradient(h, axis=0) * F.py; dx, dy = x - F.X, y - F.Y; d = np.hypot(dx, dy) + 1e-4
    e = np.clip(-(gx * dx + gy * dy) / d * 1.3 + .16, 0, 1) * np.exp(-(d / r) ** 2 * 1.4) * k * (F.z > .009); F.c = (F.c + lin(hexa(cor)) * e[..., None] * (1.05 - F.c)).astype(np.float32); return F


def mar(F, y, cor='#2a4a78', fundo='#0a1430', lua=None, brilho='#cfe0ff', m=None, seed=1, z=.002):
    """A sea far off, under the line y, in furrows that thin toward it; lua: the x of the moon's road on it."""
    d = np.clip((y - F.Y) / max(y, .05), 0, 1); g = ruido(F.H, F.W, .05 * F.W / F.w, seed, 3, False, False); g = np.repeat(np.repeat(g, F.ss, 0), F.ss, 1)
    o = np.sin(np.log(d * 30 + 1.) * 26 + g * 3.2 + F.X * 6); k = (F.Y < y) if m is None else (F.Y < y) & (m > .5); c = lin(hexa(fundo)) + (lin(hexa(cor)) - lin(hexa(fundo))) * (.45 + .4 * o * (1 - .4 * d))[..., None]
    if lua is not None: e = np.exp(-((F.X - lua) / (.03 + .10 * d)) ** 2) * (o > .15 + g * .8); c = c + (lin(hexa(brilho)) - c) * (e * .8)[..., None]
    F.c = np.where(k[..., None], c, F.c).astype(np.float32); F.z = np.where(k, z + .0018 * o, F.z).astype(np.float32); F.r = np.where(k, .30, F.r).astype(np.float32); return F


def tinge(F, m, cor, k): a = (np.asarray(m, np.float32) * k)[..., None]; F.c = (F.c + (lin(hexa(cor)) - F.c) * a).astype(np.float32); return F


# ------------------------------ things ------------------------------
def flor(B, c, r, R=None, mat='rosa', miolo='ouro', n=5, seed=1, abre=.35):
    """A small flower of the field: round petals that dip to a gold heart."""
    g = np.random.default_rng(seed); a0 = g.uniform(0, 6)
    with B.em(c, R, r):
        B.novo(mat)
        for i in range(n):
            a = a0 + 2 * pi * i / n; d = V(cos(a), sin(a), 0); B.cap(d * .28 + V(0, 0, .02), d * .66 + V(0, 0, abre * .5), .20, .36, .02, .40, un(-d * abre + V(0, 0, 1)))
        B.novo(miolo); B.elip((0, 0, .10), (.20, .20, .15))


def folhinha(B, c, r, a, mat='folha', z=.25): c = np.asarray(c, float); d = V(cos(a), sin(a), z); B.novo(mat); B.fio(_curva3([c, c + d * r * .5 + V(0, 0, r * .12), c + d * r], 7), [r * .05, r * .26, r * .03], .002, .35, V(0, .1, 1))


def rolo(B, a, b, r=.036, mat='papiro', pontas='sarda', fita='vinho', seed=1):
    """A book as they had it: a scroll on its rod, tied with a ribbon."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = un(b - a); B.novo(mat); B.tambor(a, b, r, None, .001, r * .16)
    for s, e in ((-1, a), (1, b)): B.anel(e + d * s * .001, r * .66, r * .08, d, .001); B.anel(e + d * s * .001, r * .36, r * .08, d, .001)
    u = un(np.cross(d, V(0, 0, 1))); z = np.cross(u, d); B.fio([a + (u * .5 + z * .92) * r, b + (u * .5 + z * .92) * r], r * .10, .002)
    B.novo(pontas); [(B.fio([e, e + d * s * r * .7], r * .24, .002), B.elip(e + d * s * r * .95, (r * .40, r * .40, r * .40))) for s, e in ((-1, a), (1, b))]
    if fita: B.novo(fita); m = a * .42 + b * .58; B.anel(m, r * 1.03, r * .13, d, .001, 1.); B.anel(m + d * r * .3, r * 1.03, r * .13, d, .001, 1.)


def gentinha(B, p, e, mat='mel', roupa=None, ori=None, cab=None, k=.34, saia=.42, **ps):
    """A little person of one stone, for a rim or a far plane: e its scale; the stance as in `pose`."""
    with B.em(p, ori, e):
        J = pose(**dict(dict(q=(0, .95, 0), olha=90), **ps)); B.novo(mat); torso(B, J, 1.05); [braco(B, J, l, 1.25) for l in 'de']; [perna(B, J, l, 1.15) for l in 'de']
        for l in 'de': d = un(J['m' + l] - J['c' + l]); B.elip(J['m' + l] + d * .05, (.05, .05, .05), None, .01)
        r = roupa or mat; tunica(B, J, r, saia, (.20, .24), 9, 3, 1.08, manga=.5, cinto=None, broche=None, pele=mat)
        with B.em(J['cab'], J['Rc'], k): B.novo(mat); cranio(B, cenho=.3); cab and cab(B)
    return J


def cavalo3(B, e, p, R, mat='pele', crina='mel', seed=1, passo='galope', pescoco=.1, cabeca_=-.1, arreio='sarda', met='ouro', vento=(-1., .3, 0), comp=.42, risca=None):
    """A horse in the round, met from any side; its mane thrown back in locks, the bridle and the breast band on it. → a function: the names of its places, in the picture."""
    import figura as fg
    C = fg.cavalo(passo, pescoco=pescoco, cabeca=cabeca_, seed=seed, boca=.9); C.p = [q for q in C.p if q[6] not in ('crina', 'cauda')]; g = np.random.default_rng(seed)
    with B.em(p, R, e):
        pt = importa(B, C, dict(corpo=mat, perna=mat, pescoco=mat, cabeca=mat, orelha=mat, casco='carvao', olho='escuro')); v = un(vento)
        A = _curva3([pt('testa') + V(-.02, .03, 0), pt('nuca') + V(-.02, .06, -.05)] + [pt('crista%d' % i) for i in (1, 2, 3)], 21); B.novo(crina)
        for i in range(21):
            for j in (0, 1):
                o = A[i] + V(0, -.02, (j - .5) * .11); d = un(v + V(0, .25 - .5 * i / 20, 0) + g.normal(0, .12, 3)); L = comp * (.7 + .4 * sin(pi * i / 20)) * g.uniform(.8, 1.2)
                mecha(B, [o, o + d * L * .4 + V(0, .05, .02), o + d * L * .75 + V(0, .01, .02), o + d * L + V(0, -.04, .01)], .042, .04, 0, .6, .006, V(0, 0, 1), .032, 1 if (i + j) % 2 else -1, 13, g.uniform(0, 6))
        o = pt('garupa') + V(-.20, -.05, 0)   # (the tail)
        for i in range(11):
            d = un(v + V(0, -.35, 0) + g.normal(0, .10, 3)); L = .62 * g.uniform(.8, 1.15); mecha(B, [o, o + d * L * .35 + V(0, .06, .01 * i), o + d * L * .7 + V(0, .02, .01 * i), o + d * L + V(0, -.05, .01 * i)], .055, .05, 0, .6, .006, V(0, 0, 1), .04, 1 if i % 2 else -1, 13, g.uniform(0, 6))
        if arreio:
            u = un(pt('focinho') - pt('testa')); w = un(np.cross(V(0, 0, 1), u)); B.novo(arreio); t, m, f = pt('testa'), pt('focinho'), pt('boca')
            for c, r, rz_ in ((t + u * .10 - w * .055, .088, .080), (t + u * .285 - w * .052, .066, .062)): B.fio([c + w * cos(a) * r + V(0, 0, sin(a) * rz_) for a in np.linspace(-.3, pi + .3, 13)], .011, .002)
            B.fio([t + u * .10 - w * .04 + V(0, 0, .084), t + u * .285 - w * .05 + V(0, 0, .066)], .010, .002); B.novo(met); [B.elip(q, (.020, .020, .012)) for q in (t + u * .10 - w * .04 + V(0, 0, .086), t + u * .285 - w * .05 + V(0, 0, .068))]
            c = pt('peito'); B.novo(arreio); Q = _curva3([(.05, 1.32, .27), (.32, 1.17, .30), (.62, 1.13, .16), (.70, 1.13, 0), (.62, 1.13, -.16), (.32, 1.17, -.30)], 31); q0 = PEITO[passo] if passo in PEITO else (0, 0); Q = Q + V(*q0, 0); B.fio(Q, .030, .004, .5)
            B.novo(met); [B.elip(Q[i] + V(.02, -.045, .012), (.018, .030, .012)) for i in range(4, 28, 3)]
        return {n: B.onde(pt(n)) for n in C.pontos}
PEITO = dict(galope=(.02, .15), canter=(.0, .19), empina=(-.05, .5))


def pluma(B, pts, larg, mat='branco', seed=1, n=9, cai=.35):
    """An ostrich feather: a shaft that bends over, and soft locks of barb at both sides that curl at their ends."""
    g = np.random.default_rng(seed); P = _curva3(pts, 33); T = np.gradient(P, axis=0); B.novo(mat); B.fio(P, [larg * .16, larg * .13, larg * .05], .006)
    for i in range(n):
        f = (i + .6) / n; j = int(f * 32); t = un(T[j]); w = larg * (.75 + .6 * sin(pi * min(f * .75 + .18, 1))) * g.uniform(.9, 1.1)
        for s in (1, -1):
            u = V(-t[1], t[0], 0) * s; o = P[j]; d = un(u * .9 + t * (.7 + .6 * f)); q = [o, o + d * w * .45 + V(0, 0, w * .16), o + d * w * .85 + u * w * .08 + V(0, 0, w * .16), o + d * w * 1.05 + u * w * .30 - t * w * .10 + V(0, 0, w * .06)]
            mecha(B, q, larg * .34, larg * .30, 0, .6, .006, V(0, 0, 1), larg * .20, -s, 15, g.uniform(0, 6), vezes=1.2)


def ave(B, e, bate=.2, mat='escuro2', mat2=None, seed=1):
    """A great bird that soars, wings wide, seen from under: fingers at the wing's end, a fan for a tail. e: how wide."""
    g = np.random.default_rng(seed); B.novo(mat)
    for s in (1, -1):
        S, W, T_ = V(.05 * s, .02, 0), V(.22 * s, .02 + .16 * bate, .02), V(.40 * s, .02 + .10 * bate, .02)
        for i in range(12):
            f = i / 11; o = S + (W - S) * f / .5 if f < .5 else W + (T_ - W) * (f - .5) / .5; a = rad(-92 + 74 * max(0, f - .25) / .75) if s > 0 else pi - rad(-92 + 74 * max(0, f - .25) / .75); L = .15 + .06 * f
            B.fio([o * e, (o + V(cos(a), sin(a), 0) * L * .6) * e, (o + V(cos(a), sin(a), 0) * L) * e], [.014 * e, .020 * e, .006 * e], .002, .4, (0, 0, 1))
        B.novo(mat2 or mat); B.fio(np.array([S, W, T_]) * e + V(0, 0, .02 * e), [.045 * e, .036 * e, .016 * e], .01 * e, .7, (0, 0, 1)); B.novo(mat)
    [B.fio([(0, -.06 * e, 0), (V(sin(a), -cos(a), 0) * .22) * e], [.02 * e, .022 * e], .002, .4, (0, 0, 1)) for a in np.linspace(-.4, .4, 5)]; B.novo(mat2 or mat)
    B.elip((0, -.01 * e, .02 * e), (.052 * e, .115 * e, .05 * e), None, .01 * e); B.fio(np.array([(0, .08, .02), (.012, .135, .03), (.045, .15, .03)]) * e, [.028 * e, .024 * e, .006 * e], .01 * e)


def boi(B, mat='branco', chifre='mel', seed=1, corpo=True):
    """An ox that comes at us, its head 1 high from the poll to the muzzle; the horns like a lyre, curls on its brow, the heavy breast."""
    g = np.random.default_rng(seed); B.novo(mat)
    if corpo:
        B.elip((0, -.55, -.60), (.62, .85, .45), None, .10); [B.elip((.42 * s, -.75, -.42), (.26, .52, .30), rz(8 * s), .10) for s in (1, -1)]; B.cap((0, .02, -.30), (0, -.75, -.22), .36, .30, .12)
        for i in range(5): B.fio(_curva3([(-.28 + .03 * i, -.42 - .16 * i, .02), (0, -.62 - .17 * i, .12), (.28 - .03 * i, -.42 - .16 * i, .02)], 11), [.03, .06, .03], .11)
        [(B.cap((.30 * s, -1.05, -.30), (.27 * s, -1.75, -.22), .17, .105, .06), B.elip((.27 * s, -1.75, -.20), (.125, .11, .12), None, .04), B.cap((.27 * s, -1.80, -.22), (.27 * s, -2.35, -.24), .085, .085, .03)) for s in (1, -1)]
    B.novo(mat); B.elip((0, .20, 0), (.285, .27, .22), None, .06); B.cap((0, .12, .05), (0, -.36, .20), .235, .150, .08); B.elip((0, -.42, .22), (.185, .13, .15), None, .05); [B.cap((.17 * s, .12, .10), (.14 * s, -.20, .14), .10, .06, .06) for s in (1, -1)]
    [B.fio(_curva3([(.10 * s, .14, .235), (.19 * s, .145, .20), (.275 * s, .08, .10)], 7), [.02, .045, .03], .04) for s in (1, -1)]
    for s in (1, -1):
        B.elip((.225 * s, .015, .155), (.070, .055, .06), None, .03, 1); B.fio(_curva3([(.26 * s, .20, -.05), (.44 * s, .16, .0), (.62 * s, .02, .02)], 9), [.05, .095, .02], .03, .45, V(0, .5, 1))
    B.novo('rosa'); B.elip((0, -.475, .285), (.150, .085, .10), None, .04); [B.elip((.075 * s, -.455, .385), (.034, .024, .03), rz(28 * s), .010, 1) for s in (1, -1)]; B.fio(_curva3([(-.13, -.50, .32), (0, -.545, .37), (.13, -.50, .32)], 9), .010, .01, neg=1)
    B.novo('escuro'); [B.elip((.222 * s, .018, .150), (.052, .042, .045)) for s in (1, -1)]; B.novo(mat); [B.fio(_curva3([(.155 * s, .02, .19), (.215 * s, .068, .205), (.285 * s, .02, .14)], 9), .016, .008) for s in (1, -1)]
    [caracol(B, (x, y, .19 + .04 * (1 - abs(x) * 4)), (x, .3, 1), .058, .020, g.uniform(0, 6), 1.2, 1 if i % 2 else -1, .006, .4) for i, (x, y) in enumerate(((-.13, .42), (0, .44), (.13, .42), (-.18, .33), (-.06, .34), (.06, .34), (.18, .33), (-.10, .25), (.10, .25), (0, .24)))]
    B.novo(chifre)
    for s in (1, -1):
        H = _curva3([(.20 * s, .38, -.02), (.42 * s, .44, .02), (.60 * s, .62, .08), (.60 * s, .86, .12), (.47 * s, 1.04, .10)], 21); B.fio(H, [.085, .078, .062, .040, .010], .01); T = np.gradient(H, axis=0); [B.anel(H[i], .080 - .004 * i, .012, T[i], .008) for i in (1, 3, 5)]


def elmo_guerra(B, mat='ouro', orla='ouro', gola=True, faces=True):
    """The soldier's helmet, worn to fight: the bowl down on the brow, a brow band, the cheek pieces that close on the jaw, the guard spread over the nape."""
    B.novo(mat); B.elip(SK + V(-.02, .055, 0), SR * V(1.13, 1.10, 1.14), None, .01); B.caixa((.44, -.30, 0), (.42, .52, .7), rz(-6), .012, .02, 1); B.caixa((.05, -.52, 0), (.7, .42, .7), rz(0), .012, .02, 1)
    if faces:
        for s in (1, -1):
            L = [(.02, .13, .350), (.03, -.08, .352), (.06, -.27, .320), (.15, -.42, .250)]; M_ = [(.16, .13, .325), (.17, -.06, .325), (.21, -.24, .285), (.24, -.42, .205)]
            for f in np.linspace(0, 1, 5): B.fio(_curva3([V(*a) * (1 - f) * V(1, 1, s) + V(*b) * f * V(1, 1, s) for a, b in zip(L, M_)], 11), .036, .02, .6, V(.3, 0, s))
            B.novo(orla); B.fio(_curva3([V(*b) * V(1, 1, s) + V(.022, 0, .016 * s) for b in M_], 11), .012, .002); B.fio(_curva3([V(*M_[3]) * V(1, 1, s) + V(.022, 0, .016 * s), V(.19, -.46, .245 * s), V(*L[3]) * V(1, 1, s) + V(0, -.03, .02 * s)], 7), .012, .002); B.novo(mat)
    if gola: B.fio(_curva3([(-.18, -.13, .38), (-.42, -.20, .30), (-.60, -.24, .0), (-.42, -.20, -.30), (-.18, -.13, -.38)], 17), [.05, .075, .05], .03, .5, (0, 1, 0))
    B.novo(orla); P = _curva3([(-.16, .11, .400), (.10, .135, .385), (.32, .165, .235), (.425, .175, 0), (.32, .165, -.235), (.10, .135, -.385), (-.16, .11, -.400)], 41); B.fio(P, .026, .004); B.fio(P + V(-.01, .060, 0), .010, .003)
    [B.elip(P[i] + un(P[i] - SK) * .02, (.014, .014, .014)) for i in range(3, 40, 4)]



MATS.update(terra=('#b0643a', '#30100a', .6, 0, .2), carvao2=('#6a4a40', '#160c0a', .40, 0, .2), papiro=('#ecd9ae', '#8a6236', .52, 0, .2), carne=('#eac49a', '#8a4a2a', .42, 0, .25), palha=('#e6bd62', '#7a4a14', .44, 0, .2), neve=('#f2f7ff', '#8fabd2', .50, 0, .3),
    branco=('#f3ece0', '#8c8078', .46, 0, .2), grama=('#7f9f58', '#223c22', .44, 0, .2), casca=('#6b4a36', '#1d110c', .55, 0, .2), pedra2=('#6a5a58', '#1c1418', .55, 0, .2),
    lilas=('#b79ac8', '#4c3466', .42, 0, .2), coral=('#e27a62', '#7a2420', .42, 0, .2), agua=('#7fa6c4', '#22405e', .34, 0, .3), chumbo=('#5d6a86', '#1a2136', .42, 0, .2),
    velha=('#ecd6bb', '#8e5a40', .44, 0, .25), menino=('#f3dcc0', '#b0785a', .40, 0, .25), petroleo=('#3f6f78', '#0f2a33', .42, 0, .2))


# ------------------------------ the pictures ------------------------------
def sibila():
    F = campo('#4a2a22', '#0d0607', (.20, .30), .62, 101); arco = ((F.X - .235) / .215) ** 2 + (np.maximum(F.Y - .47, 0) / .34) ** 2 + .010 * np.sin(F.Y * 60 + np.sin(F.X * 40)) < 1
    G = campo('#5a80b8', '#0b1532', (.30, .70), .42, 102); F.c = np.where(arco[..., None], G.c, F.c).astype(np.float32); mar(F, .500, '#4a74a8', '#0c1a38', .30, m=arco, seed=3); B = Barro(); B.novo('neve')
    B.elip((.318, .735, 0), (.040, .040, .014)); assenta(F, B, z0=.002, alto=.005, sombra=0); clareia(F, .318, .735, .16, '#cfe0ff', .30, m=arco); B = Barro(); B.novo('pedra2'); g = np.random.default_rng(5)
    for i in range(30):   # (the mouth of the cave)
        a = pi * (i + .5) / 30; p = V(.235 + cos(a) * .262, .47 + sin(a) * .385, 0); B.elip(p + V(*g.normal(0, .010, 2), 0), (.052 * g.uniform(.8, 1.3), .040 * g.uniform(.8, 1.3), .035), rz(np.degrees(a) + g.uniform(-30, 30)), .012)
    for i in range(26): B.elip((g.uniform(.46, .84), g.uniform(.30, .92), -.02), (.07, .05, .035), rz(g.uniform(0, 180)), .015)
    for s in (0, 1): [B.elip((-.01 + .49 * s + g.normal(0, .012), .06 + .055 * i, 0), (.045, .036, .03), rz(g.uniform(0, 180)), .012) for i in range(9)]
    assenta(F, B, z0=.004, alto=.012, veu=.42, cor_veu='#2a1512', sombra=.4)
    B = Barro(); s = .86
    with B.em((.545, -.765, 0), None, s):
        J = pose((0, .95, 0), olha=146, olha_q=140, inclina=9, curva=12, olha_c=176, sobe=-9, tomba=2, ombro=.98, mao_e=(-.085, 1.225, .33), cot_e=(.8, -1, .1), mao_d=(-.36, 1.10, .20), cot_d=(-1, -.5, 0))
        pe, c, q, f = J['pe'], J['c'], J['q'], J['f']; S = V(-.225, 1.235, .235); d = un(V(.22, 1, .30)); u = un(V(d[1], -d[0], .25))
        [rolo(B, S + u * .072 * i - d * (.24 - .02 * i) - V(0, 0, .03 * abs(i)), S + u * .072 * i + d * (.25 + .035 * i) - V(0, 0, .03 * abs(i)), .040, fita=('vinho', 'purpura', 'vinho')[i + 1]) for i in (-1, 1, 0)]
        B.novo('velha'); [braco(B, J, l, .88) for l in 'ed']; mao(B, J['me'], V(-1, .30, .10), (0, -.2, -1), 'cuia', e=1.10); mao(B, J['md'], V(.9, .35, .35), (0, .2, -1), 'cuia', e=1.05, polegar=-1)
        tunica(B, J, 'mel', .6, (.21, .27), 17, 4, 1.0, manga=.72, cinto=None, broche=None, pele='velha')
        capa(B, [[pe + V(-.04, .07, .13), pe + V(.10, .07, .15), pe + V(.23, .02, .05), pe + V(.29, .0, -.08)], [c + V(.05, -.04, .20), c + V(.19, -.10, .20), c + V(.33, -.16, .06), c + V(.42, -.2, -.06)],
            [q + V(.10, .10, .22), q + V(.30, .0, .19), q + V(.44, -.08, .05), q + V(.56, -.14, -.06)], [q + V(.12, -.4, .24), q + V(.32, -.42, .2), q + V(.5, -.44, .05), q + V(.66, -.44, -.06)]], 'vinho', 15, 3)
        with B.em(J['cab'], J['Rc'], .335):
            cr = dict(fem=True, velho=1., nariz=.75, corcova=.9, magro=0., cenho=.8, testa=.6, queixo=.9, labio=.62); B.novo('velha'); cranio(B, **cr); olhos(B, fem=True, cenho=.6, baixa=.25, aberto=.95)
            B.mats = B.mats[:-1] + ['velha']; expressao(B, 'cinza', **cr); bandos(B, 'cinza', .050, 3)
            veu(B, 'vinho', 'ouro', 70, 1.02, 1.20, 11, 5)
    B.mats = ['velha' if m == 'pele' else m for m in B.mats]; assenta(F, B, z0=.007, alto=.027, sombra=.6)
    B = Barro(); W = V(.05, .34, 0)   # (the leaves, one spiral)
    for i in range(13):
        a = 2.2 + i * .47; r = .060 + .0225 * i; p = V(.275 + cos(a) * r * .95, .40 + sin(a) * r, .05)
        if p[0] < .03 or (p[0] > .42 and p[1] < .62): continue
        t = a + pi / 2 + .3 + .25 * (-1) ** i; ramo(B, [p, p + V(cos(t), sin(t), 0) * .022, p + V(cos(t + .2), sin(t + .2), 0) * .040], 3, .040, .30, 'palha', 'palha', None, .0022, i, 50)
    assenta(F, B, z0=.014, alto=.012, sombra=.4)
    # the six that burn, near us
    B = Barro(); [rolo(B, a, b, r_, 'papiro', 'carvao', None) for a, b, r_ in (((-.03, .075, .05), (.20, .115, .06), .032), ((.30, .02, .05), (.12, .045, .08), .030), ((.02, .02, .08), (.19, -.005, .09), .032))]
    P = [V(.235, .055, .10), V(.27, .10, .12), V(.25, .165, .13), V(.20, .175, .13), V(.195, .135, .13), V(.225, .125, .13)]; B.novo('papiro')
    for h in np.linspace(-.062, .062, 9): B.fio(_curva3([p + V(h * .55, h * -.45, 0) for p in P], 21), .0115, .006, .4, (0, 0, 1))
    assenta(F, B, z0=.012, alto=.018, sombra=.5); y = np.clip((F.Y - .06) / .10, 0, 1); tinge(F, F.ultimo['m'], '#120808', .25 + .65 * y); labareda(F, .125, .045, .175, .40, 6, 8, .020, .012, .10)
    clareia(F, .13, .16, .26, '#ff9a40', .22); lambe(F, .12, .16, .46, '#ff8a34', .75); return fecha(F, foco=(.40, .56), r=.68)


def fortuna():
    F = campo('#8a2444', '#1c0410', (.42, .56), .60, 111); C = V(.385, .425, -.06); R_ = .300; B = Barro(); W = lambda a, r, z=0.: C + V(cos(a) * r, sin(a) * r, z)
    B.novo('ouro')
    for r, w in ((R_, .013), (R_ - .070, .013), (R_ - .035, .032)): B.anel(C + V(0, 0, .0 if w > .02 else .010), r, w, (0, 0, 1), .003, .5)
    for i in range(36): a = 2 * pi * i / 36; B.elip(W(a, R_ - .035, .015), (.0085, .0085, .0070), None, .001)
    for i in range(8):
        a = 2 * pi * i / 8 + .22; B.fio([W(a, .05), W(a, .16, .004), W(a, R_ - .07)], [.022, .013, .022], .003, .55, (0, 0, 1)); B.fio(_curva3([W(a - .20, R_ - .072), W(a, R_ - .12, .006), W(a + .20, R_ - .072)], 9), [.004, .009, .004], .003)
    assenta(F, B, z0=.004, alto=.014, sombra=.55); B = Barro(); T = lambda a: rz(np.degrees(a) - 90)
    cabelo_ = lambda b: (b.novo('mel'), curto(b, 2, n=60, r=.06))
    a = rad(152); gentinha(B, W(a, R_ + .006, .06), .105, 'pele', 'turquesa', rz(-4), cabelo_, olha=20, inclina=-14, mao_d=(.34, 1.72, .1), mao_e=(.44, 1.55, -.1), pe_d=(.24, .38, .1), pe_e=(-.16, .06, -.05), olha_c=20, sobe=30)
    a = rad(92); gentinha(B, W(a, R_ - .006, .06), .118, 'pele', 'purpura', T(a), lambda b: (cabelo_(b), coroa(b, 'ouro', .16, .30, 7)), q=(0, .42, 0), olha=80, mao_d=(-.42, .85, .3), mao_e=(.40, 1.32, .2), cot_e=(1, -.5, 0),
        pe_d=(-.20, -.10, .42), pe_e=(.22, -.10, .42), joe_d=(-.4, .7, 1), joe_e=(.4, .7, 1), saia=.12)
    a = rad(58); gentinha(B, W(a, R_ + .012, .06), .105, 'pele', 'palha', rz(-72), cabelo_, olha=70, inclina=8, mao_d=(-.52, 1.62, .1), cot_d=(-1, 0, 0), mao_e=(.52, 1.66, .1), cot_e=(1, 0, 0), pe_d=(-.32, .20, .2), pe_e=(.34, .28, .1), olha_c=60, sobe=25)
    assenta(F, B, z0=.012, alto=.014, sombra=.5); B = Barro(); s = .665
    with B.em((.385, -.530, 0), None, s):
        J = pose((0, .95, 0), olha=74, olha_q=84, inclina=4, mao_d=(-.40, 1.30, .22), cot_d=(-.5, -1, .1), mao_e=(.26, .90, .44), cot_e=(1, -.8, .1), olha_c=34, sobe=4, tomba=5, ombro=.94)
        pe, c, q = J['pe'], J['c'], J['q']; B.novo('pele'); [braco(B, J, l, .90) for l in 'de']; mao(B, J['md'], J['md'] - J['cd'], (.3, 0, -1), 'punho', (.2, 1, 0), .020, 1.06)
        tunica(B, J, 'noite2', .8, (.22, .28), 19, 5, .96, fem=True, manga=.44, cinto='ouro')
        # the horn, that never empties
        H = _curva3([(.04, .76, .22), (.14, .71, .30), (.27, .82, .34), (.35, 1.02, .33), (.43, 1.23, .28)], 25); r = np.linspace(.014, .115, 25); B.novo('ouro'); B.fio(H, r, .01); TT = np.gradient(H, axis=0)
        for i in range(2, 25, 2): B.anel(H[i], r[i] * 1.0, .009 + r[i] * .05, TT[i], .008)
        B.anel(H[-1], .122, .020, TT[-1], .004); t = un(TT[-1]); g = np.random.default_rng(4); M = H[-1] + t * .02
        for i, (x, y, r_, mt) in enumerate(((-.07, .03, .052, 'rubi'), (.02, .06, .058, 'folha'), (.085, .01, .050, 'coral'), (-.02, .02, .055, 'palha'), (.05, -.03, .045, 'purpura'), (-.03, .10, .045, 'coral'), (.07, .085, .040, 'rubi'))):
            B.novo(mt); B.elip(M + V(x, y, .03 + .02 * (i % 3)), (r_, r_, r_))
        for i in range(5):
            a = rad(100 - 17 * i); d = V(cos(a), sin(a), 0); o = M + d * .04; B.novo('palha'); B.fio([o, o + d * .18], .006, .002)
            [B.elip(o + d * (.09 + .021 * j) + V(-d[1], d[0], 0) * .013 * (1 if j % 2 else -1) + V(0, 0, .01), (.019, .010, .010), rz(np.degrees(a)), .002) for j in range(7)]
        for i in range(9): p = M + V(.10 + .028 * i, .03 + .06 * sin(1.0 + i * .36) - .040 * i, .05); moeda(B, p, .030, ry(g.uniform(-50, 50)) @ rx(g.uniform(-40, 40)), 'ouro', i)
        B.novo('pele'); mao(B, J['me'], V(-.6, .15, .35), (0, .5, -.6), 'cuia', e=1.05)
        capa(B, [[pe + V(-.20, .02, .04), pe + V(-.09, .02, .14)], [c + V(-.12, -.05, .20), c + V(.02, -.06, .22)], [q + V(.02, .20, .22), q + V(.16, .20, .18)], [q + V(.12, .04, .22), q + V(.24, .02, .14)]], 'branco', 7, 4, bainha=0)
        rosto(B, J, .335, lambda b: (b.novo('mel'), coque(b, 5, solto=0, no=(-.50, -.05)), bandos(b, 'mel', .052, 4)), dict(fem=True, sorri=1.1), dict(fecha=1.))
        with B.em(J['cab'], J['Rc'], .335):   # (the blindfold, and its ends in the wind of the wheel)
            B.novo('branco'); A_ = [(-.42, .00, .20), (-.20, -.01, .35), (.06, -.02, .345), (.26, -.01, .27), (.40, .0, .13), (.455, .0, 0), (.40, .0, -.13), (.26, -.01, -.27), (.06, -.02, -.345), (-.20, -.01, -.35), (-.42, .0, -.2)]
            for y, r_ in ((.070, .030), (.022, .034), (-.028, .032), (-.070, .026)): B.fio(_curva3([V(p[0] + .012, p[1] + y, p[2]) for p in A_], 33), r_, .012)
            for i, (dy, L) in enumerate(((.16, .85), (-.12, .72))):
                o = V(-.44, .0, .12); q_ = [o, o + V(-.25 * L, .10 + dy * .3, .08), o + V(-.62 * L, dy, .04), o + V(-1.0 * L, dy * 1.7 + .08, .06)]
                pano(B, [[p + V(0, .055 * k_, 0), p + V(.02, -.055 * k_, .02)] for p, k_ in zip(q_, (.6, 1., 1.15, 1.35))], 5, seed=3 + i, bainha=.0, m=16, onda=.4)
    assenta(F, B, z0=.012, alto=.024, sombra=.6); clareia(F, .42, .80, .30, '#ffce8a', .20); return fecha(F)


def eneias():
    F = campo('#c2491e', '#1a0a12', (.20, .62), .62, 121); f = suave(.42, .10, F.Y - .10 * (F.X - .4))[..., None]; F.c = (F.c * (1 - f) + lin(hexa('#0c1836')) * f).astype(np.float32)
    labareda(F, .22, .40, .30, .46, 11, 5, .001, .005, .16, veu=.12, cor_veu='#5a1408', calor=.95); B = Barro(); B.novo('pedra2')   # (the gate of Troy, dark before its fire)
    B.caixa((.075, .42, 0), (.085, .27, .02)); B.caixa((.335, .36, 0), (.070, .20, .02)); B.caixa((.205, .47, -.004), (.08, .075, .02)); [B.caixa((x, y, 0), (.012, .016, .02)) for x, y in
        ((.0, .705), (.045, .705), (.09, .705), (.135, .705), (.150, .56), (.185, .56), (.22, .56), (.255, .56), (.275, .575), (.315, .575), (.355, .575), (.395, .575))]
    assenta(F, B, dict(pedra2=('#4a2028', '#14070c', .6, 0, .2)), z0=.004, alto=.008, sombra=.3); labareda(F, .13, .40, .12, .20, 5, 9, .008, .006, .1, veu=.05); mar(F, .235, '#27508a', '#0a1532', None, seed=5, z=.004); B = Barro()   # (the ship that waits)
    Q = _curva3([(.60, .19, 0), (.70, .205, 0), (.755, .30, 0), (.765, .46, 0), (.735, .57, 0), (.69, .60, 0), (.672, .565, 0), (.695, .545, 0)], 41); B.novo('sarda'); B.fio(Q, np.interp(np.linspace(0, 1, 41), [0, .3, .7, 1], [.035, .034, .018, .010]), .004)
    for i in range(5): B.novo('sarda' if i % 2 else 'mel'); B.fio(_curva3([(.55, .165 - .028 * i, .01), (.70, .175 - .026 * i, .02), (.84, .235 - .02 * i, .01)], 11), .0155, .002)
    B.novo('ouro'); B.fio(Q[8:] + V(-.020, .006, .012), np.linspace(.006, .003, 33), .001); assenta(F, B, z0=.005, alto=.010, veu=.12, cor_veu='#1a1c3a', sombra=.4)
    B = Barro(); s = .565
    with B.em((.375, -.285, 0), None, s):
        J = pose((0, .93, 0), olha=24, olha_q=20, inclina=-20, curva=10, mao_d=(.10, 1.00, .30), cot_d=(-1, -.55, .5), mao_e=(.47, .92, .10), cot_e=(.4, -1, 0), pe_d=(.36, .10, .06), pe_e=(-.46, .16, -.08), olha_c=6, sobe=2, tomba=-6, ombro=1.1)
        pe, c, q = J['pe'], J['c'], J['q']
        K = pose(q=(-.255, 1.20, .02), olha=20, olha_q=14, inclina=-16, curva=10, mao_d=(pe[0] + .13, pe[1] - .16, .20), cot_d=(-.4, -1, .5), mao_e=(pe[0] + .15, pe[1] - .10, .12), cot_e=(0, -1, -.3), pe_d=(.02, .70, .30), pe_e=(.0, .8, -.2),
            joe_d=(1, .3, .1), olha_c=12, sobe=-2, tomba=-4, ombro=.92, pescoco=.15); kp, kc, kq = K['pe'], K['c'], K['q']
        capa(B, [[pe + V(-.10, .0, -.10), pe + V(-.02, .02, .06)], [c + V(-.30, -.12, -.12), c + V(-.12, -.16, .06)], [q + V(-.50, .0, -.12), q + V(-.18, -.1, .05)], [q + V(-.86, -.20, -.10), q + V(-.36, -.52, .04)]], 'vinho', 13, 5, onda=.04)
        B.novo('pele'); [perna(B, J, l, 1.12) for l in 'ed']; braco(B, J, 'e', 1.15); mao(B, J['me'], J['me'] - J['ce'], (0, 0, 1), 'cuia', e=1.12); tiras(B, J, 'sarda', comp=.27, larg=1.06); couraca(B, J, 'ouro', 'mel', 1.02)
        # the father, on his back
        B.novo('velha'); [braco(B, K, l, .82) for l in 'ed']; perna(B, K, 'd', .84, dedo=(1, -.5, .2)); tunica(B, K, 'branco', 0, (.2, .2), 15, 5, .94, manga=.6, cinto=None, pele='velha'); jk = K['jd']
        capa(B, [[kq + V(-.17, .10, .06), kq + V(.0, .14, .17)], [kq + V(-.19, -.06, .12), kq * .4 + jk * .6 + V(.02, .10, .08)], [kq + V(-.14, -.16, .20), jk + V(.06, .05, .07)], [kq + V(-.10, -.24, .22), jk + V(.07, -.04, .07)]], 'petroleo', 9, 6)
        capa(B, [[kp + V(-.02, .06, .14), kp + V(-.14, .04, .10), kp + V(-.20, .0, -.04)], [kc + V(-.02, -.10, .20), kc + V(-.16, -.12, .16), kc + V(-.24, -.14, -.02)], [kq + V(.0, .08, .20), kq + V(-.16, .02, .16), kq + V(-.27, .0, -.02)]], 'petroleo', 11, 7)
        B.novo('velha'); mao(B, K['md'], K['md'] - K['cd'], (-.2, -.3, -1), 'cuia', e=1.04); mao(B, K['me'], K['me'] - K['ce'], (0, 0, -1), 'cuia', e=1.0)
        B.novo('pele'); braco(B, J, 'd', 1.2); mao(B, J['md'], V(.8, .35, -.1), (-.2, 1, -.3), 'cuia', e=1.12)
        rosto(B, J, .30, lambda b: (b.novo('escuro2'), cachos(b, .062, .025, 180, 4), b.novo('escuro2'), barba(b, .75, 5, 150, .032, .030)), dict(nariz=.1, testa=.9, cenho=.7, queixo=.5), dict(cenho=.6), 'escuro2')
        i0 = len(B.mats); rosto(B, K, .30, lambda b: (b.novo('cinza'), curto(b, 6, comp=.10), b.novo('cinza'), barba(b, 1.5, 8, 150, .036, .036, onda=.024)),
            dict(nariz=.5, corcova=.7, testa=.8, velho=1., magro=.12), dict(baixa=.1), 'cinza'); B.mats[i0:] = ['velha' if m == 'pele' else m for m in B.mats[i0:]]; m_ = J['me']
    with B.em((.725, -.185, .10), None, .565 * .66):   # (the boy, who looks back)
        N = pose((-.05, .92, 0), olha=52, olha_q=30, inclina=4, mao_d=(-.33, 1.52, .1), cot_d=(-1, -.2, .2), olha_c=150, sobe=16, tomba=-2, ombro=.80, pescoco=.10); B.novo('menino'); [braco(B, N, l, .85) for l in 'de']
        [perna(B, N, l, .9) for l in 'de']; mao(B, N['md'], N['md'] - N['cd'], (0, 0, -1), 'cuia', e=1.0); tunica(B, N, 'palha', .42, (.19, .23), 13, 4, .92, manga=.5, cinto='vinho', pele='menino')
        i0 = len(B.mats); rosto(B, N, .37, lambda b: (b.novo('mel'), cachos(b, .070, .028, 130, 8)), dict(fem=True, cheio=1., nariz=-.8, labio=.9), dict(mira=.1), 'mel'); B.mats[i0:] = ['menino' if m == 'pele' else m for m in B.mats[i0:]]
    assenta(F, B, z0=.007, alto=.027, sombra=.6); lambe(F, .10, .62, .55, '#ff8030', .55); B = Barro(); faiscas(B, (.18, .36, 0), rad(40), rad(120), .1, .55, 22, 'fogo', 5, .0028, -.05); assenta(F, B, z0=.016, alto=.006, sombra=0)
    return fecha(F, foco=(.42, .52), r=.66)


def flora():
    F = campo('#6f94bc', '#152844', (.16, .52), .56, 131, .05); G = campo('#ecca78', '#6a7a34', (.68, .56), .60, 132, .05); f = suave(.36, .56, F.X + .05 * np.sin(F.Y * 8))[..., None]; F.c = (F.c * (1 - f) + G.c * f).astype(np.float32)
    clareia(F, .60, .62, .26, '#fff0c0', .45); B = Barro(); g = np.random.default_rng(7)
    def galho(p, a, L, r, n):   # (the one bare tree)
        q = p + V(cos(a), sin(a), 0) * L; m = (p + q) / 2 + V(g.normal(0, L * .06), g.normal(0, L * .04), 0); B.fio(_curva3([p, m, q], 7), [r, r * .7], .003)
        if n: [galho(q if i else m, a + s_ * g.uniform(.30, .62), L * g.uniform(.62, .80), r * .64, n - 1) for i, s_ in enumerate((-1, 1, .15 * g.choice((-1, 1))))]
    B.novo('chumbo'); galho(V(.115, .17, 0), rad(86), .17, .017, 4); assenta(F, B, z0=.002, alto=.008, veu=.25, cor_veu='#3a5a86', sombra=.2)
    B = Barro(); B.novo('neve'); B.fio(_curva3([(-.10, .10, 0), (.10, .175, 0), (.30, .13, 0), (.46, .10, 0)], 21), [.09, .10, .09, .05], .03, .5, (0, 0, 1)); B.novo('grama'); B.fio(_curva3([(.40, .07, 0), (.56, .15, 0), (.72, .17, 0), (.90, .14, 0)], 21), [.06, .10, .11, .10], .03, .5, (0, 0, 1))
    B.novo('neve'); B.fio(_curva3([(-.10, .0, .05), (.12, .035, .06), (.30, .0, .05)], 15), [.07, .08, .05], .03, .5, (0, 0, 1))
    assenta(F, B, z0=.003, alto=.012, sombra=.3); B = Barro(); s = .452
    with B.em((.430, .035, 0), rz(5), s):
        J = pose((.0, .95, 0), olha=128, olha_q=134, inclina=4, mao_d=(-.44, 1.16, .24), cot_d=(-.4, -1, .1), mao_e=(.44, 1.50, .10), cot_e=(.6, -1, 0), olha_c=168, sobe=5, tomba=4, ombro=.90, pe_d=(.20, .16, -.10), pe_e=(-.24, .070, .20), joe_e=(-1, .3, .4), joe_d=(-1, .2, .1))
        pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[J['me'] + V(-.04, .03, -.06), J['me'] + V(.03, .0, .0)], [J['me'] + V(.06, .16, -.08), J['me'] + V(.12, -.10, -.02)], [J['me'] + V(.24, .20, -.08), J['me'] + V(.26, -.16, -.02)], [J['me'] + V(.46, .10, -.08), J['me'] + V(.44, -.24, -.02)]], 'coral', 11, 4, onda=.25)
        capa(B, [[pe + V(.02, .04, -.12), pe + V(.16, .0, -.08)], [c + V(.18, .0, -.14), c + V(.24, -.16, -.10)], [q + V(.40, .22, -.14), q + V(.36, -.12, -.10)], [q + V(.72, .12, -.12), q + V(.60, -.34, -.08)]], 'coral', 11, 6, onda=.2)
        B.novo('pele'); [braco(B, J, l, .84) for l in 'de']; mao(B, J['md'], J['md'] - J['cd'], (-.2, .9, .4), 'cuia', e=1.0); mao(B, J['me'], J['me'] - J['ce'], (-.4, .2, 1), 'cuia', e=.98)
        _pe(B, J['te'], un(V(-.9, -.12, .5)), V(0, 1, 0), .88); _pe(B, J['td'], un(V(-.8, -.6, .3)), un(V(-.4, 1, 0)), .86)
        tunica(B, J, 'grama', .84, (.24, .30), 21, 9, .90, fem=True, manga=.42, cinto='ouro', sopro=(.17, .04, .0), bainha=0)
        b_ = roda(q + V(.17, -.815, 0), J['Rq'], .250, .310, 104, 27); B.novo('rosa'); B.fio(b_, .014, .003); B.novo('ouro'); [B.elip(p + V(0, .030, .008), (.008, .008, .008)) for p in b_[1::2]]
        rosto(B, J, .315, lambda b: (b.novo('mel'), coque(b, 6, solto=0, no=(-.42, .06)), bandos(b, 'mel', .054, 2), [mecha(b, [(-.30, .10 - .14 * i, .10 - .04 * i), (-.62, .16 - .20 * i, .10), (-1.0, .10 - .24 * i, .08), (-1.45, .24 - .30 * i, .06)], .062, .06, i, .62,
            .006, V(0, 0, 1), .08, 1 if i % 2 else -1, 21, i * 1.3, vezes=1.4) for i in range(4)]), dict(fem=True, sorri=1.3, cheio=.3), dict(mira=.0))
        with B.em(J['cab'], J['Rc'], .315):
            for i in range(9): t = -.1 + i * .33; p = na_cabeca(SK + V(cos(t) * .42, .20 - .05 * t, sin(t) * .36), .16); n_ = normal(p); x_ = un(np.cross(V(0, 1, 0), n_)); flor(B, p, .095, np.stack([x_, np.cross(n_, x_), n_], 1), ('branco', 'rosa', 'coral')[i % 3], 'ouro', 5, i)
        me, md, te = B.onde(J['me']), B.onde(J['md']), B.onde(J['te'])
    # what falls from her hand, what her hair and her cloak become, what opens under her foot
    P = [(te + V(cos(a) * r * 1.5 - .02, sin(a) * r * .42 - .028, .10 + .02 * (sin(a) < 0)), g.uniform(.016, .026)) for r, m in ((.075, 9), (.115, 13), (.03, 4)) for a in np.linspace(0, 6.28, m, endpoint=False) + r * 9]
    P += [(md + V(-.05 - .020 * i + g.normal(0, .012), -.02 - .034 * i + g.normal(0, .012), .06), g.uniform(.013, .021)) for i in range(9)]
    for i in range(62):
        t = g.random() ** .75; k = i % 3; o = (V(.60, .73, .02), me + V(.16, -.02, .0), V(.66, .42, .0))[k]; p = o + V(.24 * t, (.10 * t, -.02 * t, -.10 * t)[k] + g.normal(0, .020 + .055 * t), .01); P.append((p, g.uniform(.013, .024) * (1.25 - .3 * t)))
    P += [(V(g.uniform(.50, .82), g.uniform(.02, .20), .03), g.uniform(.014, .026)) for _ in range(26)]
    for i, (p, r) in enumerate(P):
        if p[0] > .82 or (p[0] < .17 and p[1] > .72): continue
        i % 3 == 0 and folhinha(B, p, r * 2.2, g.uniform(0, 6.3)); flor(B, p + V(0, 0, .01), r, rz(0) @ rx(g.uniform(-35, 20)) @ ry(g.uniform(-30, 30)), ('branco', 'rosa', 'coral', 'palha', 'lilas')[i % 5], 'ouro', 5, i)
    assenta(F, B, z0=.007, alto=.027, sombra=.55); B = Barro(); B.novo('neve'); [B.elip((g.uniform(.02, .40), g.uniform(.10, .86), 0), np.ones(3) * g.uniform(.0025, .0055)) for _ in range(46)]
    assenta(F, B, z0=.004, alto=.003, sombra=0) if 0 else None; return fecha(F)

def noite(F, x, y, cor='#0a1226', k=.75):
    """The dark side: what turns away from a flame at (x, y) sinks into the colour of the night."""
    h = borra(F.z, .010 * F.px, False, False); gx, gy = np.gradient(h, axis=1) * F.px, -np.gradient(h, axis=0) * F.py; dx, dy = x - F.X, y - F.Y; d = np.hypot(dx, dy) + 1e-4
    e = np.clip((gx * dx + gy * dy) / d * 3.2 + .34 + .75 * np.clip(d - .24, 0, 1), 0, 1) * k * (F.z > .007); return tinge(F, e, cor, 1.)


def pretoriano():
    F = campo('#2c4a48', '#04090c', (.30, .60), .60, 141); B = Barro(); B.novo('bronze')   # (the leaves of the bronze door, and the light between them)
    for x0, x1 in ((-.02, .565), (.625, .86)):
        w = x1 - x0; B.caixa(((x0 + x1) / 2, .45, -.02), (w / 2, .50, .012)); n = 2 if w > .4 else 1
        for i in range(n):
            for y in (.13, .40, .67, .94):
                cx = x0 + w * (i + .5) / n; a = w / n * .5 - .030; [B.fio([(cx - a_, y - .105 * k_, .0), (cx + a_, y - .105 * k_, .0), (cx + a_, y + .105 * k_, .0), (cx - a_, y + .105 * k_, .0), (cx - a_, y - .105 * k_, .0)], r_, .001) for a_, k_, r_ in ((a, 1, .0075), (a - .016, .85, .0035))]
                B.anel((cx, y, .004), .048, .007, (0, 0, 1), .002); [B.fio([V(cx, y, .004) + V(cos(t), sin(t), 0) * .012, V(cx, y, .006) + V(cos(t), sin(t), 0) * .040], [.004, .008], .002, .5, (0, 0, 1)) for t in np.arange(8) * pi / 4]
    assenta(F, B, dict(bronze=('#4f7466', '#0a1614', .40, .6, 0)), z0=.002, alto=.010, veu=.20, cor_veu='#081216', sombra=.4)
    f = (F.X > .572) & (F.X < .618); F.z = np.where(f, .001, F.z); F.m = np.where(f, 0, F.m); u = (F.X - .595) / .023; tinge(F, f, '#3a0c30', 1.); B = Barro(); B.novo('purpura')
    pano(B, [[(.588, .74, 0), (.640, .74, 0)], [(.585, .45, 0), (.64, .45, 0)], [(.580, -.05, 0), (.64, -.05, 0)]], 5, seed=3, bainha=0); assenta(F, B, z0=.001, alto=.002, sombra=0); tinge(F, f * np.exp(-((F.X - .580) / .011) ** 2), '#ffd27a', .95)
    m = ((F.X < .572) | (F.X > .618)); [clareia(F, x, y, .09, '#ffb850', .30, .5) for x, y in ((.595, .45), (.595, .85), (.595, .1))]; clareia(F, .06, .60, .40, '#ff9a40', .42); B = Barro(); s = .98
    with B.em((.345, -1.065, 0), None, s):
        J = pose((0, .95, 0), olha=66, olha_q=66, inclina=0, mao_d=(-.06, 1.150, .36), cot_d=(-1, -.8, .1), mao_e=(.36, 1.0, .2), cot_e=(1, -.6, 0), olha_c=62, sobe=1, ombro=1.16); pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(-.24, .05, .0), pe + V(-.10, .08, -.10), pe + V(.14, .08, -.10), pe + V(.28, .02, .0)], [c + V(-.36, -.05, .0), c + V(-.2, 0, -.1), c + V(.24, 0, -.1), c + V(.40, -.06, .0)], [q + V(-.44, -.1, .0), q + V(-.2, -.1, -.1), q + V(.3, -.1, -.1), q + V(.48, -.1, 0)]], 'noite', 19, 4)
        B.novo('pele'); [braco(B, J, l, 1.2) for l in 'de']; couraca(B, J, 'bronze', 'ouro', 1.08); M = J['Rp']; h_ = un(V(.10, 1, .06)); B.novo('pele'); e1 = mao(B, J['md'], J['md'] - J['cd'], (.3, 0, -1), 'punho', h_, .019, 1.20)
        g0 = c + J['f'] * .200 + V(0, .015, .0)   # (the emblem: a wolf's mask between wings of laurel)
        B.novo('ouro'); [B.fio(_curva3([g0 + M[:, 2] * -s_ * .02 + V(0, -.035, .01), g0 + M[:, 2] * -s_ * .075 + V(0, -.018, .01), g0 + M[:, 2] * -s_ * .125 + V(0, .035, -.01)], 11), .006, .002) for s_ in (1, -1)]
        for s_ in (1, -1):
            for i in range(6): t = .25 + i * .15; p = g0 + M[:, 2] * -s_ * (.02 + .11 * t) + V(0, -.035 + .075 * t * t, .012 - .02 * t); [B.fio([p, p + (M[:, 2] * -s_ * .6 + V(0, k_, .3)) * .022, p + (M[:, 2] * -s_ * .9 + V(0, k_ * .8, .1)) * .036], [.003, .010, .002], .001, .5, J['f']) for k_ in (1, -1)]
        with B.em(g0 + V(0, .015, .012), giro(66), .085): B.elip((0, .1, 0), (.42, .40, .42), None, .1); B.cap((.2, .02, 0), (.62, -.12, 0), .26, .17, .1); [B.cap((-.05, .35, .28 * s_), (-.1, .75, .34 * s_), .17, .03, .06, .6, (1, 0, 0)) for s_ in (1, -1)]; [B.elip((.36, .12, .19 * s_), (.09, .06, .07), None, .03, 1) for s_ in (1, -1)]; B.elip((.78, -.08, 0), (.07, .06, .09))
        for l, s_ in (('d', 1), ('e', -1)):   # (the shoulder's straps)
            o, k_ = J['o' + l], J['c' + l]; E = _quadro(o, k_, V(0, .2, 1)); E = np.stack([E[:, 1], -E[:, 0], E[:, 2]], 1); B.novo('bronze'); B.elip(o + (k_ - o) * .06 + V(0, .012, 0), (.108, .080, .092), E, .02)
            H0, H1 = roda(o + (k_ - o) * .12, E, .100, .106, 118, 9), roda(o + (k_ - o) * .52, E, .108, .116, 118, 9); B.novo('sarda'); [B.fio([a, (a + b) / 2 + V(0, 0, .008), b], [.018, .021, .021], .002, .35, un((a + b) / 2 - (o * .7 + k_ * .3))) for a, b in zip(H0, H1)]
            B.novo('ouro'); [B.elip(b + un(b - k_) * .006, (.014, .014, .010)) for b in H1]; B.fio(H0, .009, .002)
        capa(B, [[pe + V(-.23, .03, .06), pe + V(-.19, -.06, .12)], [pe + V(-.06, -.06, .18), pe + V(-.05, -.14, .18)], [pe + V(.12, -.03, .17), pe + V(.16, -.11, .15)], [pe + V(.24, .06, .03), pe + V(.28, -.02, .05)]], 'noite', 6, 5, bainha=0)
        B.novo('ouro'); b_ = pe + V(.17, -.02, .155); B.elip(b_, (.036, .036, .022)); B.anel(b_ + V(0, 0, .006), .036, .007)
        k = .345; rosto(B, J, k, lambda b: elmo_guerra(b, 'bronze', 'ouro'), dict(nariz=.25, corcova=.5, testa=.9, cenho=.75, queixo=.8, labio=.8), dict(cenho=.8, mira=.55, baixa=.0, aberto=.86), 'escuro2')
        B.novo('ouro'); [B.anel(e1 + h_ * y, .020, .009, h_) for y in (-.085, .085)]; B.fio([e1 - h_ * .10, e1 + h_ * .10], .019); B.elip(e1 + h_ * .125, (.040, .034, .036)); B.elip(e1 - h_ * .112, (.058, .020, .034)); B.novo('sarda'); B.fio([e1 - h_ * .13, e1 - h_ * .55], [.034, .030], .002, .5, (0, 0, 1))
        B.novo('ouro'); [B.anel(e1 - h_ * y, .036, .007, h_, .001, .6) for y in (.17, .30)]
        top = J['cab'] + J['Rc'] @ (SK + V(-.03, .43, 0)) * k; B.novo('ouro'); B.torno(top - V(0, .02, 0), (0, 1, 0), [(0, .040), (.02, .022), (.045, .030), (.06, .018)], .004); o = top + V(0, .03, 0)
        A_ = np.linspace(rad(-4), rad(184), 47); C_ = top - V(0, .10, 0); B.novo('ouro'); B.fio([C_ + V(cos(a_) * .130, sin(a_) * .122, .02) for a_ in A_], .012, .003)
        for i, a_ in enumerate(A_):   # (the crest that goes from ear to ear)
            d = V(cos(a_), sin(a_), 0); u = V(-d[1], d[0], 0) * (1 if i % 2 else -1)
            for z, w, L in ((-.03, 'branco', .135), (.02, 'branco' if i % 4 else 'purpura', .120)):
                B.novo(w); B.fio(_curva3([C_ + d * .128 + V(0, 0, z), C_ + d * (.128 + L * .6) + V(0, 0, z + .02), C_ + d * (.128 + L) + u * .010 - V(0, .012, 0) + V(0, 0, z)], 9), [.008, .013, .015, .006], .003, .8, (0, 0, 1), sulco=.4)
        # the torch, in its ring by the door
    assenta(F, B, z0=.007, alto=.027, sombra=.65); noite(F, .05, .56, '#040a18', .88); lambe(F, .05, .56, .55, '#ff9a44', .60)
    B = Barro(); B.novo('sarda'); B.fio([(.030, .02, 0), (.062, .47, .02)], [.017, .022]); B.novo('bronze'); [B.anel((.062 + (y - .47) * .07, y, .02), .024, .007, (.07, 1, 0)) for y in (.46, .43, .28)]; B.torno((.060, .46, .02), (.07, 1, 0), [(0, .022), (.03, .040), (.04, .034)], .003)
    assenta(F, B, z0=.012, alto=.016, sombra=.5); labareda(F, .066, .490, .042, .215, 5, 4, .018, .012, .14); clareia(F, .07, .56, .22, '#ffa348', .32); return fecha(F, foco=(.34, .58), r=.62)


def romulo():
    F = campo('#f0b45a', '#6a2c14', (.41, .62), .60, 151, .05); hz = .455; e_ = suave(hz + .004, hz - .004, F.Y + .012 * np.sin(F.X * 9))[..., None]; d = np.clip((hz - F.Y) / hz, 0, 1); g_ = ruido(F.H, F.W, .02 * F.W / F.w, 4, 4, False, False); g_ = np.repeat(np.repeat(g_, F.ss, 0), F.ss, 1)
    c = lin(hexa('#a8562a')) + (lin(hexa('#3a140c')) - lin(hexa('#a8562a'))) * np.clip(d * 1.15 + g_ * .5, 0, 1)[..., None]; F.c = (F.c * (1 - e_) + c * e_).astype(np.float32)
    clareia(F, .41, .50, .30, '#fff0b8', .55); B = Barro(); B.novo('mel')   # (seven hills, low against the dawn)
    for x, y, a, b in ((.03, .455, .13, .055), (.20, .452, .10, .035), (.62, .452, .12, .045), (.79, .455, .12, .070)): B.elip((x, y - .01, -.02), (a, b, .02), None, .02)
    assenta(F, B, z0=.001, alto=.004, veu=.55, cor_veu='#b8662c', sombra=0); O = V(.405, hz - .01, 0); B = Barro(); g = np.random.default_rng(6)
    u = lambda t, x: O + V(x * t, -t * .50, 0)   # (the furrow: a dark straight cut that comes to us from the sky's edge, the turned slices at both sides)
    m = np.abs(F.X - O[0]) < (O[1] - F.Y) * .30; tinge(F, m & (F.Y < O[1]), '#1a0805', .92)
    for s in (1, -1):
        for i in range(17):
            t = .045 * 1.21 ** i
            if t < 1.1: r = .075 * t; B.novo('terra'); B.caixa(u(t, s * (.26 + .05 * g.random())) + V(0, 0, .02 * t), (r * 1.3, r * .75, r * .5), rz(s * g.uniform(10, 40)) @ rx(-30), .004, r * .22)
    for i in range(10):   # (the field's old lines, that run to the same point)
        for s in (1, -1): x = .75 + .55 * i; B.novo('terra'); B.fio([u(.03, s * x), u(.5, s * x), u(1., s * x)], [.0008, .008, .016], .002, .5, (0, 0, 1))
    assenta(F, B, z0=.002, alto=.012, sombra=.45); B = Barro()
    for i in range(12):   # (the twelve)
        a = pi * (.955 - .910 * i / 11); p = V(.405 + cos(a) * .345, .465 + sin(a) * .355, 0)
        with B.em(p, rz(np.degrees(a) * .16 - 14.4 + g.uniform(-6, 6))): ave(B, .120 * g.uniform(.92, 1.1), g.uniform(-.1, .9), 'escuro2', 'carvao', i)
    assenta(F, B, z0=.004, alto=.009, sombra=.35, veu=.05, cor_veu='#8a3a1a'); B = Barro(); s = .60
    with B.em((.405, -.345, 0), None, s):
        J = pose((0, .93, 0), olha=74, olha_q=84, inclina=6, curva=20, mao_d=(-.115, 1.10, .46), cot_d=(-1, -.35, .1), mao_e=(.135, 1.09, .46), cot_e=(1, -.35, .1), olha_c=30, sobe=2, tomba=4, ombro=1.12); pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(-.20, .05, .02), pe + V(-.06, .07, -.10), pe + V(.10, .06, -.08)], [c + V(-.40, -.02, -.05), c + V(-.22, .0, -.14), c + V(.05, 0, -.14)], [q + V(-.72, .16, -.06), q + V(-.42, .0, -.14), q + V(.0, -.1, -.14)], [q + V(-1.04, .20, -.06), q + V(-.66, -.24, -.12), q + V(-.1, -.4, -.14)]], 'vinho', 17, 5, onda=.06)
        B.novo('pele'); [braco(B, J, l, 1.24) for l in 'de']; b_ = un(V(1, -.02, 0)); mao(B, J['md'], J['md'] - J['cd'], (.1, -1, .2), 'punho', b_, .020, 1.18); mao(B, J['me'], J['me'] - J['ce'], (-.1, -1, .2), 'punho', b_, .020, 1.18)
        tunica(B, J, 'folha', .42, (.21, .27), 15, 4, 1.06, manga=.40, cinto='sarda')
        rosto(B, J, .315, lambda b: (b.novo('cabelo'), cachos(b, .062, .025, 180, 4), b.novo('cabelo'), barba(b, .55, 5, 150, .030, .024)), dict(nariz=.1, testa=.9, cenho=.4, queixo=.5), dict(cenho=.3))
        e = (J['md'] + J['me']) / 2 + V(0, -.055, .025); B.novo('sarda'); B.fio([e - b_ * .24, e + b_ * .24], [.017, .022, .017]); B.fio(_curva3([e, e + V(-.005, -.30, .06), e + V(0, -.62, .14)], 9), [.022, .028, .030]); E0 = B.onde(e + V(0, -.45, .10))
    B.novo('sarda'); Y = .285; B.fio([E0, V(.405, Y + .01, .20)], [.018, .015]); K = _curva3([(.03, Y - .01, .16), (.12, Y + .025, .17), (.21, Y + .030, .17), (.30, Y - .002, .18), (.405, Y + .004, .19), (.51, Y - .002, .18), (.60, Y + .030, .17), (.69, Y + .025, .17), (.78, Y - .01, .16)], 41); B.fio(K, [.013, .021, .024, .021, .013], .004)
    B.novo('ouro'); [B.anel(V(.405 + x, Y + .004, .19), .023, .006, (1, 0, 0)) for x in (-.03, .03)]
    for i, (x, tb) in enumerate(((.200, 3), (.610, -3))):
        with B.em((x, .185, .20), rz(tb) @ ry(90 - 90 + (6 if i else -6)), .185): boi(B, 'branco', 'mel', 3 + i)
        B.novo('sarda'); B.fio(_curva3([(x - .062, Y + .02, .20), (x - .078, Y - .10, .22), (x, Y - .215, .27), (x + .078, Y - .10, .22), (x + .062, Y + .02, .20)], 21), .0065, .002)
    assenta(F, B, z0=.007, alto=.027, sombra=.6); return fecha(F, foco=(.41, .56), r=.70)


def auriga():
    F = campo('#8fb4c8', '#2c3a58', (.50, .74), .60, 161, .05); B = Barro(); g = np.random.default_rng(9); hz = .50
    B.novo('chumbo')   # (the tiers of the circus, full to the top)
    for k in range(5):
        y = hz + .030 + .052 * k; B.fio([(-.05, y - .022, 0), (.85, y - .022 + .02, 0)], .006, .001)
        for i in range(34): x = .0125 + .0245 * i + .012 * (k % 2); yy = y + .024 * (x - .05); B.elip((x, yy, 0), (.0072, .0085, .008)); B.cap((x, yy - .012, -.002), (x, yy - .020, -.002), .0095, .010, .003); g.random() < .30 and B.fio([(x + .006, yy - .010, .003), (x + g.uniform(-.004, .016), yy + .016, .003)], .0030, .001)
    assenta(F, B, z0=.001, alto=.006, veu=.38, cor_veu='#6a8098', sombra=.2); a = suave(hz + .01, hz - .03, F.Y)[..., None]; g_ = ruido(F.H, F.W, .05 * F.W / F.w, 8, 5, False, False); g_ = np.repeat(np.repeat(g_, F.ss, 0), F.ss, 1)
    c = lin(hexa('#d89a4c')) * (1 + g_ * .5)[..., None] * (.45 + .75 * F.Y / hz)[..., None]; F.c = (F.c * (1 - a) + np.clip(c, 0, 1) * a).astype(np.float32); F.z = np.where(F.Y < hz, .002 + .002 * g_, F.z).astype(np.float32)
    B = Barro()   # (the turning post: three gilded cones on their drum)
    B.novo('leite'); B.torno((.120, .19, 0), (0, 1, 0), [(0, .150), (.03, .155), (.05, .135), (.22, .130), (.24, .150), (.27, .155), (.285, .145)], .004); B.novo('vinho'); B.fio([(.12 + .134 * sin(t), .345 , .134 * cos(t)) for t in np.linspace(-1.4, 1.4, 21)], .028, .004, .3, (0, 0, 1))
    for x, z, h in ((.0, -.02, .30), (.135, -.02, .30), (.066, .05, .36)):
        B.novo('ouro'); B.torno((x, .47, z), (0, 1, 0), [(0, .046), (.02, .046), (.03, .040), (h * .42, .031), (h * .44, .036), (h * .47, .036), (h * .49, .029), (h * .78, .020), (h * .80, .025), (h * .83, .025), (h * .85, .017), (h, .012)], .003); B.elip((x, .47 + h + .018, z), (.020, .026, .020))
    assenta(F, B, z0=.004, alto=.014, veu=.06, cor_veu='#6a7a90', sombra=.5)
    B = Barro(); s = .37   # (the driver, who throws himself to the inside of the turn, and his light car)
    with B.em((.300, .200, -.35), rz(9), s):
        J = pose((0, .95, 0), olha=62, olha_q=62, inclina=10, curva=6, mao_d=(-.05, 1.20, .42), cot_d=(-1, -.6, .1), mao_e=(.24, 1.16, .40), cot_e=(1, -.7, 0), pe_d=(-.06, .10, .1), pe_e=(.28, .10, 0), olha_c=22, sobe=-3, tomba=-2, ombro=1.08); pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(-.16, .03, -.06), pe + V(.12, .03, -.05)], [c + V(.10, .12, -.16), c + V(.24, -.20, -.12)], [c + V(.50, .30, -.16), c + V(.56, -.16, -.12)], [c + V(.92, .22, -.14), c + V(.88, -.30, -.12)]], 'folha', 13, 5, onda=.10)
        B.novo('pele'); [braco(B, J, l, 1.15) for l in 'ed']; [mao(B, J['m' + l], J['m' + l] - J['c' + l], (0, -1, .2), 'punho', (.1, .2, 1), .010, 1.12) for l in 'ed']; [perna(B, J, l, 1.1) for l in 'ed']; tunica(B, J, 'esmeralda', .34, (.20, .24), 13, 4, 1.02, manga=.35, cinto=None)
        B.novo('sarda'); [B.anel(q + J['u'] * (.06 + .035 * i), .165, .018, J['u'], .004, .7) for i in range(5)]
        rosto(B, J, .34, lambda b: (b.novo('cabelo'), curto(b, 3, comp=.13), b.novo('sarda'), b.elip(SK + V(-.05, .10, 0), SR * V(1.04, 1.0, 1.06), rz(8), .01), b.caixa((.22, -.34, 0), (.6, .42, .6), rz(6), .01, .02, 1), b.fio([na_cabeca(q_, .12) for q_ in ((-.2, .06, .36), (.1, .14, .34), (.33, .22, .15), (.36, .23, 0))], .026, .006),
            b.fio(_curva3([(.0, .12, .36), (.04, -.15, .33), (.16, -.42, .17)], 9), .022, .004)), dict(nariz=.1, testa=.6, cenho=.7, queixo=.5), dict(cenho=.5)); R1, R2 = B.onde(J['md'] + V(.08, 0, .02)), B.onde(J['me'] + V(.08, 0, .02))
        B.novo('vinho'); pano(B, [[(-.34, .98, .10), (.0, 1.02, .30), (.36, .98, .10)], [(-.34, .4, .10), (.0, .4, .30), (.36, .4, .10)]], 5, seed=3, bainha=0, fundo=.15); B.novo('ouro'); B.fio(_curva3([(-.36, .98, .06), (.0, 1.03, .32), (.38, .98, .06)], 15), .022)
    assenta(F, B, z0=.006, alto=.014, sombra=.5); bocas = []
    CAV = ((.600, .085, 34, 'leite', 'cinza', .275, .12, 'canter', -.25, 7), (.460, .060, 47, 'sarda', 'escuro2', .285, .26, 'galope', .05, 4),
        (.320, .030, 60, 'pele', 'cinza', .295, .14, 'canter', -.10, 6), (.180, -.005, 73, 'carvao2', 'escuro', .305, .30, 'galope', .16, 2))
    for x, y, r, k in ((.16, .07, .20, .55), (.36, .03, .20, .50), (.62, .02, .22, .45), (.04, .16, .16, .4), (.80, .08, .16, .4)): clareia(F, x, y, r, '#e8b870', k, r * .42)
    for i, (x, y, yaw, mt, cr, e, pc, ps, cb, sd) in enumerate(CAV):
        B = Barro(); p = cavalo3(B, e, (x, y, 0), rz(-3) @ ry(yaw), mt, cr, sd, ps, pc, cb, vento=(-.75, .55, 0)); assenta(F, B, z0=.007 + .0035 * i, alto=.017, sombra=.6); bocas.append(p['boca'])
    B = Barro(); B.novo('sarda'); [B.fio(_curva3([R1 if i % 2 else R2, (R1 + b) / 2 + V(0, .015, .2), b + V(0, 0, .3)], 11), .0032, .001) for i, b in enumerate(bocas)]; assenta(F, B, z0=.024, alto=.004, sombra=.3)
    return fecha(F, foco=(.45, .50), r=.72)


def gladiador():
    F = campo('#8a3040', '#200812', (.40, .66), .60, 171); B = Barro(); g = np.random.default_rng(11); chao = .185; B.novo('vinho')
    for k in range(5):   # (the people: one dark stone, heads and arms)
        y = .335 + .088 * k; e = 1.18 - .09 * k; n = int(13 + 2 * k)
        for i in range(n):
            x = (i + .5 + .5 * (k % 2)) * .84 / n - .02 + g.normal(0, .004); yy = y + g.normal(0, .005); z = -.03 * k; B.elip((x, yy, z), (.0165 * e, .0205 * e, .018 * e), None, .004); B.cap((x, yy - .030 * e, z - .005), (x, yy - .075 * e, z - .005), .024 * e, .028 * e, .008)
            B.elip((x + .012 * e * g.choice((-1, 1)), yy - .002, z + .012 * e), (.006, .005, .006), None, .004)
            for s_ in (1, -1):
                if g.random() < .52: B.fio([(x + .020 * e * s_, yy - .034 * e, z + .004), (x + .034 * e * s_, yy + .004, z + .01), (x + (.030 + .012 * g.random()) * e * s_, yy + .040 * e, z + .008)], [.0085 * e, .0075 * e, .0065 * e], .002)
    B.fio([(-.05, .268, .02), (.85, .268, .02)], .012); assenta(F, B, z0=.001, alto=.008, veu=.30, cor_veu='#4a1422', sombra=.3)
    # the wall of the ring, the sand, the great awning
    p = (F.Y > chao) & (F.Y < .268); F.z = np.where(p, .006, F.z).astype(np.float32); F.c = np.where(p[..., None], lin(hexa('#5a1826')) * (.75 + .25 * np.cos((F.X * 7.5) * 2 * pi) ** 8)[..., None], F.c).astype(np.float32)
    g_ = ruido(F.H, F.W, .03 * F.W / F.w, 8, 5, False, False); g_ = np.repeat(np.repeat(g_, F.ss, 0), F.ss, 1); a = F.Y < chao; F.c = np.where(a[..., None], lin(hexa('#d8a45a')) * (.62 + .5 * F.Y / chao + g_ * .35)[..., None], F.c).astype(np.float32); F.z = np.where(a, .004 + .0025 * g_, F.z).astype(np.float32); F.m = np.where(a | p, 0, F.m)
    yt = .795 - .10 * ((F.X - .40) / .40) ** 2 * -1; t = F.Y > yt - .02 * np.abs(np.sin(F.X * 26)); r = np.floor((F.X - .40) / (.048 + .10 * (F.Y - .79)) + 100) % 2; F.c = np.where(t[..., None], lin(hexa('#c8a070')) * (r[..., None]) + lin(hexa('#8a2434')) * (1 - r[..., None]), F.c).astype(np.float32) * (1 - .35 * t[..., None]); F.z = np.where(t, .010 + .0015 * r, F.z).astype(np.float32)
    raio_ = np.exp(-(((F.X - .36 - (F.Y - .2) * .22) / (.11 + .06 * (1 - F.Y))) ** 4)) * (F.Y < .80); F.c = (F.c + lin(hexa('#ffdc9a')) * (raio_ * .16)[..., None]).astype(np.float32)
    B = Barro(); s = .60
    with B.em((.360, .030, 0), None, s):
        J = pose((.0, .50, 0), olha=48, olha_q=38, inclina=-13, curva=10, mao_d=(-.47, 1.00, .22), cot_d=(-.5, -1, .1), mao_e=(.44, .80, .10), cot_e=(.1, -1, .2), pe_d=(-.36, .10, .02), joe_d=(.25, -1, .3), pe_e=(.30, .10, .10), joe_e=(.6, 1, .3), olha_c=28, sobe=8, tomba=2, ombro=1.16); pe, c, q = J['pe'], J['c'], J['q']
        J['td'] = V(-.44, .10, -.02); J['jd'] = V(-.03, .10, .12); B.novo('pele'); [perna(B, J, l, 1.18) for l in 'de']; braco(B, J, 'e', 1.28); braco(B, J, 'd', 1.28); e2 = mao(B, J['me'], V(.8, -.25, .1), (0, -1, .1), 'punho', (.15, .2, 1), .016, 1.2)
        h_ = un(V(-.10, 1, .15)); e1 = mao(B, J['md'], J['md'] - J['cd'], (.3, 0, -1), 'punho', h_, .014, 1.18)
        # the padded sleeve of the sword arm, laced; the greave
        B.novo('palha'); A0, A1, A2 = J['od'], J['cd'], J['md']
        for a_, b_, r0, r1 in ((A0, A1, .076, .058), (A1, A2, .056, .042)):
            for f in np.linspace(.12, .92, 7): B.anel(a_ + (b_ - a_) * f, (r0 + (r1 - r0) * f) * .72, .020, b_ - a_, .006)
        j, t_ = J['je'], J['te']; B.novo('ouro'); B.fio(_curva3([j + V(.03, .055, .03), j * .6 + t_ * .4 + V(.022, 0, .025), t_ + V(.02, .03, .03)], 13), [.056, .060, .044], .01, .8, V(.3, 0, 1)); B.fio([j + V(.075, .05, .05), t_ + V(.06, .05, .05)], .009, .004)
        tunica(B, J, 'azul', .30, (.24, .26), 15, 4, 1.08, manga=.30, cinto=None); B.novo('sarda'); r_ = roda(q + J['u'] * .10, J['Rq'], .180, .215, 108); [B.fio(r_ + V(0, y, 0), .024, .008, .6, (0, 0, 1)) for y in (-.03, 0, .03)]; B.novo('ouro'); [B.elip(p_ + un(p_ - q) * .018, (.017, .017, .012)) for p_ in r_[3:23:3]]
        with B.em(J['cab'], J['Rc'], .335):   # (the helmet: a broad brim, a visor pierced like a honeycomb, a tall crest)
            B.novo('escuro'); B.elip(SK + V(.02, -.05, 0), SR * .9); B.novo('bronze'); B.elip(SK + V(-.02, .02, 0), SR * V(1.16, 1.10, 1.18), None, .01); B.elip((.06, -.20, 0), (.40, .34, .345), None, .08); Q = [V(-.02 + cos(a_) * .66, .185 + .05 * cos(a_), sin(a_) * .56) for a_ in np.linspace(0, 2 * pi, 41)]
            for k_ in (1., .86, .74): B.fio([V(-.02, .18 + .03 * (1 - k_), 0) + (p_ - V(-.02, .185, 0)) * k_ + V(0, .10 * (1 - k_), 0) for p_ in Q], .045, .03, .5, (0, 1, 0))
            B.novo('ouro'); B.fio(Q, .022, .004); B.novo('escuro')
            for i in range(-3, 4):
                for k_ in range(6): a_ = i * .30 + .15 * (k_ % 2); y = .08 - .066 * k_; d_ = V(cos(a_), 0, sin(a_)); R0_ = .40 * (1 - .10 * max(0, -y * 1.5)); B.elip(V(.06, y, 0) + d_ * V(R0_, 1, .345) * 1.0, (.026, .024, .026))
            B.novo('ouro'); B.fio(_curva3([(.47, .13, 0), (.475, -.05, 0), (.46, -.26, 0), (.36, -.46, 0)], 9), .022, .004); B.fio(_curva3([(.42, .52, 0), (.12, .72, 0), (-.30, .60, 0), (-.52, .30, 0)], 13), .035, .01, .7, (0, 0, 1)); B.novo('vinho'); A_ = _curva3([(.44, .52, 0), (.12, .74, 0), (-.32, .62, 0), (-.55, .28, 0)], 31); T_ = np.gradient(A_, axis=0)
            for i in range(31): t = un(T_[i]); n_ = V(-t[1], t[0], 0); n_ = n_ * np.sign(n_ @ (A_[i] - V(-.05, .1, 0))); [B.fio(_curva3([A_[i] + V(0, 0, z), A_[i] + n_ * .13 + t * .02 + V(0, 0, z), A_[i] + n_ * .25 + t * .10 + V(0, 0, z)], 6), [.026, .030, .010], .004, .7, (0, 0, 1), sulco=.4) for z in (-.02, .02)]
        B.novo('ouro'); B.anel(e1 + h_ * .065, .022, .010, h_); B.elip(e1 - h_ * .085, (.026, .026, .026)); B.novo('ferro'); B.fio([e1 + h_ * .07, e1 + h_ * .34, e1 + h_ * .44], [.028, .026, .002], .001, .28, V(.1, .6, .8)); S_ = B.onde(V(.475, .365, .28))
    B.novo('escuro2'); B.caixa(S_ + rz(-7) @ ry(-16) @ V(0, 0, -.012), (.125, .235, .006), rz(-7) @ ry(-16)); escudo_longo(B, S_, .270, .500, rz(-7) @ ry(-16), 'vinho', 'ouro'); assenta(F, B, z0=.008, alto=.027, sombra=.65)
    g = np.random.default_rng(3); B = Barro()
    for i in range(26): x, y = g.uniform(.03, .77), g.uniform(.24, .78); B.novo('rosa' if i % 2 else 'branco'); B.elip((x, y, 0), (.0125, .0080, .004), rz(g.uniform(0, 180)) @ rx(g.uniform(-40, 40)))
    assenta(F, B, z0=.018, alto=.006, sombra=.3); return fecha(F, foco=(.40, .48), r=.66)



FAZ = dict(pretoriano=pretoriano, romulo=romulo, auriga=auriga, gladiador=gladiador, sibila=sibila, fortuna=fortuna, eneias=eneias, flora=flora)
if __name__ == '__main__': banca('romano', FAZ)
