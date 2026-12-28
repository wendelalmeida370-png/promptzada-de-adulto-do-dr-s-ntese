# romano_d: the Roman cameos, the finisher's hand — what was thought anew in the manner of the first hand (romano_a): heads in drilled curls, one great
# gesture, a deep field; and what it added to the kit: fire that burns (labareda), flowers, scrolls, small people of one stone, a sea by night.
#   venus idos fauno lupa ancile baco saturno triunfo legionario aquila remo pretoriano romulo auriga gladiador sibila fortuna eneias flora
from romano_a import *
from romano_a import _curva3, _linha, _pe, _quadro, _touca, _rampa

def mar(F, y, cor='#2a4a78', fundo='#0a1430', lua=None, brilho='#cfe0ff', m=None, seed=1, z=.002):
    """A sea far off, under the line y, in furrows that thin toward it; lua: the x of the moon's road on it."""
    d = np.clip((y - F.Y) / max(y, .05), 0, 1); g = ruido(F.H, F.W, .05 * F.W / F.w, seed, 3, False, False); g = np.repeat(np.repeat(g, F.ss, 0), F.ss, 1)
    o = np.sin(np.log(d * 30 + 1.) * 26 + g * 3.2 + F.X * 6); k = (F.Y < y) if m is None else (F.Y < y) & (m > .5); c = lin(hexa(fundo)) + (lin(hexa(cor)) - lin(hexa(fundo))) * (.45 + .4 * o * (1 - .4 * d))[..., None]
    if lua is not None: e = np.exp(-((F.X - lua) / (.03 + .10 * d)) ** 2) * (o > .15 + g * .8); c = c + (lin(hexa(brilho)) - c) * (e * .8)[..., None]
    F.c = np.where(k[..., None], c, F.c).astype(np.float32); F.z = np.where(k, z + .0018 * o, F.z).astype(np.float32); F.r = np.where(k, .30, F.r).astype(np.float32); return F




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


def cavalo3(B, e, p, R, mat='pele', crina='mel', seed=1, passo='galope', pescoco=.1, cabeca_=-.1, arreio='sarda', met='ouro', vento=(-1., .3, 0), comp=.42, rabo=1):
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
        for i in range(11 * rabo):
            d = un(v + V(0, -.35, 0) + g.normal(0, .10, 3)); L = .62 * g.uniform(.8, 1.15)
            mecha(B, [o, o + d * L * .35 + V(0, .06, .01 * i), o + d * L * .7 + V(0, .02, .01 * i), o + d * L + V(0, -.05, .01 * i)], .055, .05, 0, .6, .006, V(0, 0, 1), .04, 1 if i % 2 else -1, 13, g.uniform(0, 6))
        if arreio:
            u = un(pt('focinho') - pt('testa')); w = un(np.cross(V(0, 0, 1), u)); B.novo(arreio); t, m, f = pt('testa'), pt('focinho'), pt('boca')
            for c, r, rz_ in ((t + u * .10 - w * .055, .088, .080), (t + u * .285 - w * .052, .066, .062)): B.fio([c + w * cos(a) * r + V(0, 0, sin(a) * rz_) for a in np.linspace(-.3, pi + .3, 13)], .011, .002)
            B.fio([t + u * .10 - w * .04 + V(0, 0, .084), t + u * .285 - w * .05 + V(0, 0, .066)], .010, .002); B.novo(met); [B.elip(q, (.020, .020, .012)) for q in (t + u * .10 - w * .04 + V(0, 0, .086), t + u * .285 - w * .05 + V(0, 0, .068))]
            c = pt('peito'); B.novo(arreio); Q = _curva3([(.05, 1.32, .27), (.32, 1.17, .30), (.62, 1.13, .16), (.70, 1.13, 0), (.62, 1.13, -.16), (.32, 1.17, -.30)], 31)
            q0 = PEITO[passo] if passo in PEITO else (0, 0); Q = Q + V(*q0, 0); B.fio(Q, .030, .004, .5)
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
    B.novo(mat); B.elip((0, .20, 0), (.285, .27, .22), None, .06); B.cap((0, .12, .05), (0, -.36, .20), .235, .150, .08); B.elip((0, -.42, .22), (.185, .13, .15), None, .05)
    [B.cap((.17 * s, .12, .10), (.14 * s, -.20, .14), .10, .06, .06) for s in (1, -1)]
    [B.fio(_curva3([(.10 * s, .14, .235), (.19 * s, .145, .20), (.275 * s, .08, .10)], 7), [.02, .045, .03], .04) for s in (1, -1)]
    for s in (1, -1):
        B.elip((.225 * s, .015, .155), (.070, .055, .06), None, .03, 1); B.fio(_curva3([(.26 * s, .20, -.05), (.44 * s, .16, .0), (.62 * s, .02, .02)], 9), [.05, .095, .02], .03, .45, V(0, .5, 1))
    B.novo('rosa'); B.elip((0, -.475, .285), (.150, .085, .10), None, .04); [B.elip((.075 * s, -.455, .385), (.034, .024, .03), rz(28 * s), .010, 1) for s in (1, -1)]
    B.fio(_curva3([(-.13, -.50, .32), (0, -.545, .37), (.13, -.50, .32)], 9), .010, .01, neg=1)
    B.novo('escuro'); [B.elip((.222 * s, .018, .150), (.052, .042, .045)) for s in (1, -1)]; B.novo(mat); [B.fio(_curva3([(.155 * s, .02, .19), (.215 * s, .068, .205), (.285 * s, .02, .14)], 9), .016, .008) for s in (1, -1)]
    [caracol(B, (x, y, .19 + .04 * (1 - abs(x) * 4)), (x, .3, 1), .058, .020, g.uniform(0, 6), 1.2, 1 if i % 2 else -1, .006, .4) for i,
        (x, y) in enumerate(((-.13, .42), (0, .44), (.13, .42), (-.18, .33), (-.06, .34), (.06, .34), (.18, .33), (-.10, .25), (.10, .25), (0, .24)))]
    B.novo(chifre)
    for s in (1, -1):
        H = _curva3([(.20 * s, .38, -.02), (.42 * s, .44, .02), (.60 * s, .62, .08), (.60 * s, .86, .12), (.47 * s, 1.04, .10)], 21); B.fio(H, [.085, .078, .062, .040, .010], .01)
        T = np.gradient(H, axis=0); [B.anel(H[i], .080 - .004 * i, .012, T[i], .008) for i in (1, 3, 5)]


def elmo_guerra(B, mat='ouro', orla='ouro', gola=True, faces=True):
    """The soldier's helmet, worn to fight: the bowl down on the brow, a brow band, the cheek pieces that close on the jaw, the guard spread over the nape."""
    B.novo(mat); B.elip(SK + V(-.02, .055, 0), SR * V(1.13, 1.10, 1.14), None, .01); B.caixa((.44, -.30, 0), (.42, .52, .7), rz(-6), .012, .02, 1); B.caixa((.05, -.52, 0), (.7, .42, .7), rz(0), .012, .02, 1)
    if faces:
        for s in (1, -1) if faces is True else (1,):
            L = [(.02, .13, .350), (.03, -.08, .352), (.06, -.27, .320), (.15, -.42, .250)]; M_ = [(.16, .13, .325), (.17, -.06, .325), (.21, -.24, .285), (.24, -.42, .205)]
            for f in np.linspace(0, 1, 5): B.fio(_curva3([V(*a) * (1 - f) * V(1, 1, s) + V(*b) * f * V(1, 1, s) for a, b in zip(L, M_)], 11), .036, .02, .6, V(.3, 0, s))
            B.novo(orla); B.fio(_curva3([V(*b) * V(1, 1, s) + V(.022, 0, .016 * s) for b in M_], 11), .012, .002)
            B.fio(_curva3([V(*M_[3]) * V(1, 1, s) + V(.022, 0, .016 * s), V(.19, -.46, .245 * s), V(*L[3]) * V(1, 1, s) + V(0, -.03, .02 * s)], 7), .012, .002); B.novo(mat)
    if gola: B.fio(_curva3([(-.18, -.13, .38), (-.42, -.20, .30), (-.60, -.24, .0), (-.42, -.20, -.30), (-.18, -.13, -.38)], 17), [.05, .075, .05], .03, .5, (0, 1, 0))
    B.novo(orla); P = _curva3([(-.16, .11, .400), (.10, .135, .385), (.32, .165, .235), (.425, .175, 0), (.32, .165, -.235), (.10, .135, -.385), (-.16, .11, -.400)], 41); B.fio(P, .026, .004); B.fio(P + V(-.01, .060, 0), .010, .003)
    [B.elip(P[i] + un(P[i] - SK) * .02, (.014, .014, .014)) for i in range(3, 40, 4)]



MATS.update(sarda2=('#b07a5c', '#4a2820', .46, 0, .2), ouro_olho=('#f0b838', '#8a4a10', .25, 0, 0), lobo=('#b0a6ae', '#322a3a', .46, 0, .25), concha=('#e6a698', '#8a4452', .40, 0, .2),
    pedra3=('#c8a48a', '#5e4238', .5, 0, .2), terra=('#b0643a', '#30100a', .6, 0, .2), carvao2=('#6a4a40', '#160c0a', .40, 0, .2), papiro=('#ecd9ae', '#8a6236', .52, 0
        , .2), carne=('#eac49a', '#8a4a2a', .42, 0, .25), palha=('#e6bd62', '#7a4a14', .44, 0, .2), neve=('#f2f7ff', '#8fabd2', .50, 0, .3),
    branco=('#f3ece0', '#8c8078', .46, 0, .2), grama=('#7f9f58', '#223c22', .44, 0, .2), casca=('#6b4a36', '#1d110c', .55, 0, .2), pedra2=('#6a5a58', '#1c1418', .55, 0, .2),
    lilas=('#b79ac8', '#4c3466', .42, 0, .2), coral=('#e27a62', '#7a2420', .42, 0, .2), agua=('#7fa6c4', '#22405e', .34, 0, .3), chumbo=('#5d6a86', '#1a2136', .42, 0, .2),
    velha=('#ecd6bb', '#8e5a40', .44, 0, .25), menino=('#f3dcc0', '#b0785a', .40, 0, .25), petroleo=('#3f6f78', '#0f2a33', .42, 0, .2))

def parra(B, c, r, a=0., mat='folha', z=.0, tomba=0.):
    """A leaf of the vine: five lobes from one stalk, each with its rib. a: where its point looks (radians)."""
    with B.em(c, rz(np.degrees(a) - 90) @ rx(tomba), r):
        B.novo(mat)
        for t, L, w in ((90, 1., .34), (38, .84, .30), (142, .84, .30), (-14, .58, .24), (194, .58, .24)):
            d = V(cos(rad(t)), sin(rad(t)), 0); B.fio([(0, .02, z), d * L * .52 + V(0, 0, z + .07), d * L + V(0, 0, z - .06)], [.12, w, .015], .05, .26, V(0, 0, 1))
        for t, L in ((90, .92), (38, .76), (142, .76), (-14, .5), (194, .5)): d = V(cos(rad(t)), sin(rad(t)), 0); B.fio([(0, .02, z + .10), d * L * .5 + V(0, 0, z + .165), d * L + V(0, 0, z + .02)], [.035, .026, .006], .004)
        B.fio(_curva3([(0, .02, z), (.03, -.22, z), (-.04, -.42, z - .05)], 7), [.030, .022], .004)


def cacho(B, c, r, n=30, mat='purpura', seed=1, pau='sarda'):
    """A bunch of grapes, r the size of a berry."""
    g = np.random.default_rng(seed); c = np.asarray(c, float); B.novo(mat); q = 0
    for k, m in enumerate((4, 5, 5, 4, 3, 2, 1)):
        for i in range(m):
            for z in (0, 1): B.elip(c + V((i - (m - 1) / 2) * r * 1.75 + g.normal(0, r * .18) + z * r * .5, -k * r * 1.5 + g.normal(0, r * .15), z * r * 1.1 - r), np.ones(3) * r * g.uniform(.92, 1.08), None, .0008)
    B.novo(pau); B.fio([c + V(0, r * .8, 0), c + V(r * .4, r * 3.2, 0)], r * .28, .002)


def manchas(F, m, r=.018, cor='#2a120a', seed=1, k=.75):
    """The coat of a great spotted cat: broken rings on what m covers."""
    g = np.random.default_rng(seed); A = np.zeros_like(F.X); N = int(.8 * .9 / (r * r * 5.2)); P = []
    for _ in range(N * 6):
        p = V(g.uniform(0, .8), g.uniform(0, .9), 0)
        if all(np.hypot(*(p - q)[:2]) > r * 1.9 for q in P): P.append(p)
    for p in P:
        x, y = F.X - p[0], F.Y - p[1]; b = (abs(x) < r * 1.3) & (abs(y) < r * 1.3)
        if not (b & (m > .5)).any(): continue
        t = np.arctan2(y, x); d = np.hypot(x * g.uniform(.85, 1.2), y); f = g.uniform(0, 6.3); w = r * (.17 + .09 * np.cos(3 * t + f)); A = np.where(b, np.maximum(A, np.clip((w - np.abs(d - r * .55)) / (r * .10) + .5, 0, 1)), A)
    return tinge(F, A * m, cor, k)


def barba_feita(F, c, r, cor='#5a4a46', k=.42):
    """A chin of three days: the skin round c grown darker, nothing else."""
    d = np.hypot((F.X - c[0]) / r[0], (F.Y - c[1]) / r[1]); g = ruido(F.H, F.W, .0025 * F.W / F.w, 3, 2, False, False); g = np.repeat(np.repeat(g, F.ss, 0), F.ss, 1)
    pele = (F.m < .1) & (F.c[..., 0] > .30) & (F.c[..., 0] < F.c[..., 2] * 4.5); return tinge(F, suave(1., .72, d) * pele * np.clip(.8 + g * .5, 0, 1), cor, k)


def nenem(B, p, e, ori=None, mat='menino', roupa='branco', cab='mel', olha=60., sobe=20., dorme=False, braco_=(.34, 1.05, .2), seed=1):
    """A baby that sits, in soft bands: great head, short arms. e: how high it is, sitting."""
    with B.em(p, ori, e):
        R = giro(olha); B.novo(roupa); B.elip((0, .26, 0), (.25, .28, .23), None, .05); B.cap((0, .30, 0), (0, .50, 0), .20, .15, .06)
        [B.anel((0, y, 0), .245 - .03 * abs(i - 1), .030, (.12 * (-1) ** i, 1, 0), .02, .8) for i, y in enumerate((.16, .28, .40))]
        B.novo(mat)
        for s, a in ((1, braco_), (-1, (-.26, .34, .20))):
            o = V(.14 * s, .47, .06); a = V(*a); m = (o + a) / 2 + V(.04 * s, -.05, .04); B.cap(o, m, .078, .066, .02); B.cap(m, a, .066, .045, .02); d = un(a - m)
            B.elip(a + d * .05, (.052, .058, .042), None, .015); [B.cap(a + d * .07 + V(-d[1], d[0], 0) * .026 * j, a + d * .125 + V(-d[1], d[0], 0) * .036 * j, .016, .012, .006) for j in (-1, 0, 1)]
            q = V(.15 * s, .16, .12); k = V(.32 * s, .13, .26); B.cap(q, k, .115, .085, .03); t = V(.20 * s, .05, .40); B.cap(k, t, .080, .050, .02); B.elip(t + V(.03 * s, .0, .05), (.052, .040, .072), None, .02)
        with B.em((0, .82, 0), giro(olha, sobe), .60):
            cr = dict(fem=True, cheio=1.6, nariz=-1.4, queixo=-1., labio=.9, sorri=.6 if not dorme else 0); i0 = len(B.mats); B.novo('pele'); cranio(B, **cr)
            olhos(B, fem=True, fecha=1. if dorme else 0., aberto=1.05); expressao(B, cab, **cr); B.mats[i0:] = [mat if m == 'pele' else m for m in B.mats[i0:]]
            B.novo(cab); pelo(B, fluxo_curto, .13, .040, .006, .03, 90, seed)


def loba(B, p, e, R=None, mat='cinza', ventre='leite', olha=-28., vira=140.):
    """The she-wolf, 1.3 long, standing to the right, her narrow head turned back to what is under her; the ruff, the coat laid in locks, the brush of her tail."""
    import figura as fg
    C = fg.felino('anda', 'leao', None, .2, 0, .1, 3, 5, borla=False); g = np.random.default_rng(3); xt = min(q[1][0] for q in C.p if q[6] == 'perna')
    with B.em(p, R, e):
        pt = importa(B, C, dict(corpo=mat, perna=mat, garra='escuro')); n = pt('nuca') + V(.02, .02, 0); H = pt('base') + V(.235, .085, .20); B.novo(mat); B.cap(pt('base') + V(-.02, .02, .02), H, .150, .105, .06)
        for i in range(420):   # (the coat)
            f = g.random(); x = -.62 + 1.02 * f; y = 1.02 - .02 * f - .34 * g.random() ** 1.5; z = .20 * sqrt(max(0, 1 - ((y - .84) / .24) ** 2)) + .015
            if y < .74: continue
            d = un(V(-1, -.40 - .5 * (1.02 - y), 0)); o = V(x, y, z); B.fio([o, o + d * .05 + V(0, 0, .006), o + d * .10], [.008, .017, .003], .006, .5, (0, 0, 1), sulco=.4)
        for k in range(5):   # (the ruff)
            for i in range(11):
                a = -1.25 + 2.5 * i / 10 + .1 * (k % 2); c = (H + V(-.10, -.02, -.10)) * (1 - k / 5.) + (pt('base') + V(-.03, .0, .02)) * (k / 5.); w = V(1, -.9, 0) / 1.35
                o = c + w * sin(a) * (.115 + .018 * k) + V(0, 0, cos(a) * (.115 + .015 * k)); d = un(V(-.75, -.75, .05) + w * sin(a) * .55)
                mecha(B, [o, o + d * .08 + V(0, 0, .02), o + d * .15 + V(0, 0, .012), o + d * .21], .034, .03, 0, .6, .006, V(0, 0, 1), .0, 1, 9, 0)
        T0 = pt('garupa') + V(-.13, -.08, 0); S = _curva3([T0, T0 + V(-.12, -.06, 0), T0 + V(-.19, -.26, .02), T0 + V(-.17, -.50, .04)], 15); B.novo(mat)
        for i in range(13): [mecha(B, [S[i], S[i] + V(.03 * s, -.06, .03), S[i] + V(.055 * s * sin(pi * i / 13 + .3), -.14, .02), S[min(i + 2, 14)] + V(.02 * s, -.15, 0)], .040, .03, 0, .6, .01, V(0, 0, 1), 0, s, 9, 0) for s in (-1, 1)]
        with B.em(H, giro(vira, olha), .62):   # (the head: x forward, narrow and long)
            B.novo(mat); B.elip((.02, .06, 0), (.215, .175, .165), None, .05); B.cap((.13, .055, 0), (.44, -.055, 0), .110, .062, .06); B.elip((.44, -.045, 0), (.065, .050, .055), None, .03)
            B.cap((.10, -.055, 0), (.36, -.115, 0), .070, .038, .04); [B.elip((-.02, -.03, .11 * s), (.13, .12, .07), None, .05) for s in (1, -1)]
            [B.cap((.12, .125, .085 * s), (.22, .075, .080 * s), .030, .020, .02) for s in (1, -1)]
            for s in (1, -1):
                B.novo(mat); [B.fio([V(-.06, .17, .10 * s), V(-.10, .30, .125 * s), V(-.125, .42, .125 * s)], [.075, .058, .008], .02, .45, (1, .2, .5 * s))]; B.novo('rosa')
                B.fio([V(-.035, .20, .115 * s), V(-.075, .30, .137 * s), V(-.110, .38, .135 * s)], [.038, .030, .004], .004, .3, (1, .2, .5 * s)); B.novo(mat)
                B.novo('escuro2'); B.elip((.165, .080, .118 * s), (.050, .030, .020), rz(-16), .004); B.novo('ouro_olho'); B.elip((.163, .080, .130 * s), (.034, .021, .016), rz(-16)); B.novo('escuro')
                B.elip((.168, .080, .143 * s), (.012, .017, .006)); B.novo(mat); B.fio(_curva3([V(.095, .118, .105 * s), V(.155, .124, .128 * s), V(.225, .080, .112 * s)], 7), .013, .008)
            B.novo('escuro'); B.elip((.505, -.020, 0), (.028, .026, .036), None, .01); [B.fio(_curva3([V(.49, -.075, .02 * s), V(.38, -.085, .058 * s), V(.26, -.070, .078 * s)], 9), .0055, .001) for s in (1, -1)]
        return {q: B.onde(pt(q)) for q in ('barriga',) if q in C.pontos}


def figueira(B, c, r, a, mat='folha'):
    """A leaf of the fig: three broad thumbs and two small, ribbed."""
    parra(B, c, r, a, mat); q = V(cos(a), sin(a), 0); B.novo(mat); B.fio([np.asarray(c, float), np.asarray(c, float) + q * r * .6, np.asarray(c, float) + q * r * 1.02], [r * .2, r * .27, r * .10], r * .04, .24, (0, 0, 1))


def oito(B, c, h, R=None, mat='bronze', orla='ouro', rico=True):
    """The shield that fell from the sky: a waist at both sides, a rim, a rib, two bosses. h: how high it is."""
    with B.em(c, R, h):
        t = np.linspace(0, 2 * pi, 73); L = np.stack([np.sin(t) * (.285 + .075 * np.cos(2 * t) * 1.0 - .055 * np.cos(4 * t) * 0), np.cos(t) * .5, t * 0], 1); L[:, 0] *= 1 - .42 * np.exp(-(L[:, 1] / .13) ** 2); B.novo(mat)
        for y in np.linspace(-.47, .47, 23): w = np.interp(y, L[36::-1, 1], np.abs(L[36::-1, 0])); B.fio([(-w, y, 0), (-w * .5, y, .050), (0, y, .070), (w * .5, y, .050), (w, y, 0)], .032, .02, .8, (0, 0, 1))
        B.novo(orla); B.fio(L + V(0, 0, .012), .026, .003)
        if rico:
            B.fio(L * V(.80, .86, 1) + V(0, 0, .055), .008, .002); [B.elip(L[i] * V(.90, .93, 1) + V(0, 0, .045), np.ones(3) * .014) for i in range(0, 72, 3)]; B.fio([(0, -.43, .05), (0, 0, .085), (0, .43, .05)], .015, .003)
            for s in (1, -1):
                B.elip((0, .24 * s, .075), (.075, .075, .050)); B.anel((0, .24 * s, .078), .100, .010, (0, 0, 1), .002)
                for i in range(8): a = i * pi / 4 + .39; d = V(cos(a), sin(a), 0); o = V(0, .24 * s, .080); B.fio([o + d * .11, o + d * .15 + V(0, 0, .004), o + d * .185 - V(0, 0, .012)], [.006, .017, .002], .002, .4, (0, 0, 1))
        else: B.fio([(0, -.42, .05), (0, 0, .08), (0, .42, .05)], .020, .004); [B.elip((0, .24 * s, .07), (.08, .08, .05)) for s in (1, -1)]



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
    a = rad(58)
    gentinha(B, W(a, R_ + .012, .06), .105, 'pele', 'palha', rz(-72), cabelo_, olha=70, inclina=8, mao_d=(-.52, 1.62, .1), cot_d=(-1, 0, 0), mao_e=(.52, 1.66, .1), cot_e=(1, 0, 0), pe_d=(-.32, .20, .2), pe_e=(.34, .28, .1), olha_c=60, sobe=25)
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
    assenta(F, B, dict(pedra2=('#4a2028', '#14070c', .6, 0, .2)), z0=.004, alto=.008, sombra=.3); labareda(F, .13, .40, .12, .20, 5, 9, .008, .006, .1, veu=.05)   # (the ship that waits)
    mar(F, .235, '#27508a', '#0a1532', None, seed=5, z=.004); B = Barro()
    Q = _curva3([(.60, .19, 0), (.70, .205, 0), (.755, .30, 0), (.765, .46, 0), (.735, .57, 0), (.69, .60, 0), (.672, .565, 0), (.695, .545, 0)], 41); B.novo('sarda')
    B.fio(Q, np.interp(np.linspace(0, 1, 41), [0, .3, .7, 1], [.035, .034, .018, .010]), .004)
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
        capa(B, [[kp + V(-.02, .06, .14), kp + V(-.14, .04, .10), kp + V(-.20, .0, -.04)], [kc + V(-.02, -.10, .20), kc + V(-.16, -.12, .16), kc + V(-.24, -.14, -.02)],
            [kq + V(.0, .08, .20), kq + V(-.16, .02, .16), kq + V(-.27, .0, -.02)]], 'petroleo', 11, 7)
        B.novo('velha'); mao(B, K['md'], K['md'] - K['cd'], (-.2, -.3, -1), 'cuia', e=1.04); mao(B, K['me'], K['me'] - K['ce'], (0, 0, -1), 'cuia', e=1.0)
        B.novo('pele'); braco(B, J, 'd', 1.2); mao(B, J['md'], V(.8, .35, -.1), (-.2, 1, -.3), 'cuia', e=1.12)
        rosto(B, J, .30, lambda b: (b.novo('escuro2'), cachos(b, .062, .025, 180, 4), b.novo('escuro2'), barba(b, .75, 5, 150, .032, .030)), dict(nariz=.1, testa=.9, cenho=.7, queixo=.5), dict(cenho=.6), 'escuro2')
        i0 = len(B.mats); rosto(B, K, .30, lambda b: (b.novo('cinza'), curto(b, 6, comp=.10), b.novo('cinza'), barba(b, 1.5, 8, 150, .036, .036, onda=.024)),
            dict(nariz=.5, corcova=.7, testa=.8, velho=1., magro=0.), dict(baixa=.1), 'cinza'); B.mats[i0:] = ['velha' if m == 'pele' else m for m in B.mats[i0:]]; m_ = J['me']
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
    B = Barro(); B.novo('neve'); B.fio(_curva3([(-.10, .10, 0), (.10, .175, 0), (.30, .13, 0), (.46, .10, 0)], 21), [.09, .10, .09, .05], .03, .5, (0, 0, 1)); B.novo('grama')
    B.fio(_curva3([(.40, .07, 0), (.56, .15, 0), (.72, .17, 0), (.90, .14, 0)], 21), [.06, .10, .11, .10], .03, .5, (0, 0, 1))
    B.novo('neve'); B.fio(_curva3([(-.10, .0, .05), (.12, .035, .06), (.30, .0, .05)], 15), [.07, .08, .05], .03, .5, (0, 0, 1))
    assenta(F, B, z0=.003, alto=.012, sombra=.3); B = Barro(); s = .452
    with B.em((.430, .035, 0), rz(5), s):
        J = pose((.0, .95, 0), olha=128, olha_q=134, inclina=4, mao_d=(-.44, 1.16, .24), cot_d=(-.4, -1, .1), mao_e=(.44, 1.50, .10), cot_e=(.6, -1, 0), olha_c=168, sobe=5, tomba=4,
            ombro=.90, pe_d=(.20, .16, -.10), pe_e=(-.24, .070, .20), joe_e=(-1, .3, .4), joe_d=(-1, .2, .1))
        pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[J['me'] + V(-.04, .03, -.06), J['me'] + V(.03, .0, .0)], [J['me'] + V(.06, .16, -.08), J['me'] + V(.12, -.10, -.02)], [J['me'] + V(.24, .20, -.08),
            J['me'] + V(.26, -.16, -.02)], [J['me'] + V(.46, .10, -.08), J['me'] + V(.44, -.24, -.02)]], 'coral', 11, 4, onda=.25)
        capa(B, [[pe + V(.02, .04, -.12), pe + V(.16, .0, -.08)], [c + V(.18, .0, -.14), c + V(.24, -.16, -.10)], [q + V(.40, .22, -.14), q + V(.36, -.12, -.10)], [q + V(.72, .12, -.12), q + V(.60, -.34, -.08)]], 'coral', 11, 6, onda=.2)
        B.novo('pele'); [braco(B, J, l, .84) for l in 'de']; mao(B, J['md'], J['md'] - J['cd'], (-.2, .9, .4), 'cuia', e=1.0); mao(B, J['me'], J['me'] - J['ce'], (-.4, .2, 1), 'cuia', e=.98)
        _pe(B, J['te'], un(V(-.9, -.12, .5)), V(0, 1, 0), .88); _pe(B, J['td'], un(V(-.8, -.6, .3)), un(V(-.4, 1, 0)), .86)
        tunica(B, J, 'grama', .84, (.24, .30), 21, 9, .90, fem=True, manga=.42, cinto='ouro', sopro=(.17, .04, .0), bainha=0)
        b_ = roda(q + V(.17, -.815, 0), J['Rq'], .250, .310, 104, 27); B.novo('rosa'); B.fio(b_, .014, .003); B.novo('ouro'); [B.elip(p + V(0, .030, .008), (.008, .008, .008)) for p in b_[1::2]]
        rosto(B, J, .315, lambda b: (b.novo('mel'), coque(b, 6, solto=0, no=(-.42, .06)), bandos(b, 'mel', .054, 2), [mecha(b, [(-.30, .10 - .14 * i, .10 - .04 * i),
            (-.62, .16 - .20 * i, .10), (-1.0, .10 - .24 * i, .08), (-1.45, .24 - .30 * i, .06)], .062, .06, i, .62,
            .006, V(0, 0, 1), .08, 1 if i % 2 else -1, 21, i * 1.3, vezes=1.4) for i in range(4)]), dict(fem=True, sorri=1.3, cheio=.3), dict(mira=.0))
        with B.em(J['cab'], J['Rc'], .315):
            for i in range(9):
                t = -.1 + i * .33; p = na_cabeca(SK + V(cos(t) * .42, .20 - .05 * t, sin(t) * .36), .16); n_ = normal(p); x_ = un(np.cross(V(0, 1, 0), n_))
                flor(B, p, .095, np.stack([x_, np.cross(n_, x_), n_], 1), ('branco', 'rosa', 'coral')[i % 3], 'ouro', 5, i)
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

def pretoriano():
    F = campo('#2c4a48', '#04090c', (.30, .60), .60, 141); B = Barro(); B.novo('bronze')   # (the leaves of the bronze door, and the light between them)
    for x0, x1 in ((-.02, .565), (.625, .86)):
        w = x1 - x0; B.caixa(((x0 + x1) / 2, .45, -.02), (w / 2, .50, .012)); n = 2 if w > .4 else 1
        for i in range(n):
            for y in (.13, .40, .67, .94):
                cx = x0 + w * (i + .5) / n; a = w / n * .5 - .030
                [B.fio([(cx - a_, y - .105 * k_, .0), (cx + a_, y - .105 * k_, .0), (cx + a_, y + .105 * k_, .0), (cx - a_, y + .105 * k_, .0), (cx - a_, y - .105 * k_, .0)], r_, .001) for a_, k_, r_ in ((a, 1, .0075), (a - .016, .85, .0035))]
                B.anel((cx, y, .004), .048, .007, (0, 0, 1), .002); [B.fio([V(cx, y, .004) + V(cos(t), sin(t), 0) * .012, V(cx, y, .006) + V(cos(t), sin(t), 0) * .040], [.004, .008], .002, .5, (0, 0, 1)) for t in np.arange(8) * pi / 4]
    assenta(F, B, dict(bronze=('#4f7466', '#0a1614', .40, .6, 0)), z0=.002, alto=.010, veu=.20, cor_veu='#081216', sombra=.4)
    f = (F.X > .572) & (F.X < .618); F.z = np.where(f, .001, F.z); F.m = np.where(f, 0, F.m); u = (F.X - .595) / .023; tinge(F, f, '#3a0c30', 1.); B = Barro(); B.novo('purpura')
    pano(B, [[(.588, .74, 0), (.640, .74, 0)], [(.585, .45, 0), (.64, .45, 0)], [(.580, -.05, 0), (.64, -.05, 0)]], 5, seed=3, bainha=0); assenta(F, B, z0=.001, alto=.002, sombra=0); tinge(F, f * np.exp(-((F.X - .580) / .011) ** 2), '#ffd27a', .95)
    m = ((F.X < .572) | (F.X > .618)); [clareia(F, x, y, .09, '#ffb850', .30, .5) for x, y in ((.595, .45), (.595, .85), (.595, .1))]; clareia(F, .06, .60, .40, '#ff9a40', .42); B = Barro(); s = .98
    with B.em((.345, -1.065, 0), None, s):
        J = pose((0, .95, 0), olha=66, olha_q=66, inclina=0, mao_d=(-.06, 1.150, .36), cot_d=(-1, -.8, .1), mao_e=(.36, 1.0, .2), cot_e=(1, -.6, 0), olha_c=62, sobe=1, ombro=1.16); pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(-.24, .05, .0), pe + V(-.10, .08, -.10), pe + V(.14, .08, -.10), pe + V(.28, .02, .0)], [c + V(-.36, -.05, .0), c + V(-.2, 0, -.1), c + V(.24, 0, -.1),
            c + V(.40, -.06, .0)], [q + V(-.44, -.1, .0), q + V(-.2, -.1, -.1), q + V(.3, -.1, -.1), q + V(.48, -.1, 0)]], 'noite', 19, 4)
        B.novo('pele'); [braco(B, J, l, 1.2) for l in 'de']; couraca(B, J, 'bronze', 'ouro', 1.08); M = J['Rp']; h_ = un(V(.10, 1, .06)); B.novo('pele'); e1 = mao(B, J['md'], J['md'] - J['cd'], (.3, 0, -1), 'punho', h_, .019, 1.20)
        g0 = c + J['f'] * .200 + V(0, .015, .0)   # (the emblem: a wolf's mask between wings of laurel)
        B.novo('ouro'); [B.fio(_curva3([g0 + M[:, 2] * -s_ * .02 + V(0, -.035, .01), g0 + M[:, 2] * -s_ * .075 + V(0, -.018, .01), g0 + M[:, 2] * -s_ * .125 + V(0, .035, -.01)], 11), .006, .002) for s_ in (1, -1)]
        for s_ in (1, -1):
            for i in range(6):
                t = .25 + i * .15; p = g0 + M[:, 2] * -s_ * (.02 + .11 * t) + V(0, -.035 + .075 * t * t, .012 - .02 * t)
                [B.fio([p, p + (M[:, 2] * -s_ * .6 + V(0, k_, .3)) * .022, p + (M[:, 2] * -s_ * .9 + V(0, k_ * .8, .1)) * .036], [.003, .010, .002], .001, .5, J['f']) for k_ in (1, -1)]
        with B.em(g0 + V(0, .015, .012), giro(66), .085):
            B.elip((0, .1, 0), (.42, .40, .42), None, .1); B.cap((.2, .02, 0), (.62, -.12, 0), .26, .17, .1)
            [B.cap((-.05, .35, .28 * s_), (-.1, .75, .34 * s_), .17, .03, .06, .6, (1, 0, 0)) for s_ in (1, -1)]; [B.elip((.36, .12, .19 * s_), (.09, .06, .07), None, .03, 1) for s_ in (1, -1)]
            B.elip((.78, -.08, 0), (.07, .06, .09))
        for l, s_ in (('d', 1), ('e', -1)):   # (the shoulder's straps)
            o, k_ = J['o' + l], J['c' + l]; E = _quadro(o, k_, V(0, .2, 1)); E = np.stack([E[:, 1], -E[:, 0], E[:, 2]], 1); B.novo('bronze'); B.elip(o + (k_ - o) * .06 + V(0, .012, 0), (.108, .080, .092), E, .02)
            H0, H1 = roda(o + (k_ - o) * .12, E, .100, .106, 118, 9), roda(o + (k_ - o) * .52, E, .108, .116, 118, 9); B.novo('sarda')
            [B.fio([a, (a + b) / 2 + V(0, 0, .008), b], [.018, .021, .021], .002, .35, un((a + b) / 2 - (o * .7 + k_ * .3))) for a, b in zip(H0, H1)]
            B.novo('ouro'); [B.elip(b + un(b - k_) * .006, (.014, .014, .010)) for b in H1]; B.fio(H0, .009, .002)
        capa(B, [[pe + V(-.23, .03, .06), pe + V(-.19, -.06, .12)], [pe + V(-.06, -.06, .18), pe + V(-.05, -.14, .18)], [pe + V(.12, -.03, .17), pe + V(.16, -.11, .15)], [pe + V(.24, .06, .03), pe + V(.28, -.02, .05)]], 'noite', 6, 5, bainha=0)
        B.novo('ouro'); b_ = pe + V(.17, -.02, .155); B.elip(b_, (.036, .036, .022)); B.anel(b_ + V(0, 0, .006), .036, .007)
        k = .345; rosto(B, J, k, lambda b: elmo_guerra(b, 'bronze', 'ouro'), dict(nariz=.25, corcova=.5, testa=.9, cenho=.75, queixo=.8, labio=.8), dict(cenho=.8, mira=.55, baixa=.0, aberto=.86), 'escuro2')
        B.novo('ouro'); [B.anel(e1 + h_ * y, .020, .009, h_) for y in (-.085, .085)]; B.fio([e1 - h_ * .10, e1 + h_ * .10], .019); B.elip(e1 + h_ * .125, (.040, .034, .036))
        B.elip(e1 - h_ * .112, (.058, .020, .034)); B.novo('sarda'); B.fio([e1 - h_ * .13, e1 - h_ * .55], [.034, .030], .002, .5, (0, 0, 1))
        B.novo('ouro'); [B.anel(e1 - h_ * y, .036, .007, h_, .001, .6) for y in (.17, .30)]
        top = J['cab'] + J['Rc'] @ (SK + V(-.03, .43, 0)) * k; B.novo('ouro'); B.torno(top - V(0, .02, 0), (0, 1, 0), [(0, .040), (.02, .022), (.045, .030), (.06, .018)], .004); o = top + V(0, .03, 0)
        A_ = np.linspace(rad(-4), rad(184), 47); C_ = top - V(0, .10, 0); B.novo('ouro'); B.fio([C_ + V(cos(a_) * .130, sin(a_) * .122, .02) for a_ in A_], .012, .003)
        for i, a_ in enumerate(A_):   # (the crest that goes from ear to ear)
            d = V(cos(a_), sin(a_), 0); u = V(-d[1], d[0], 0) * (1 if i % 2 else -1)
            for z, w, L in ((-.03, 'branco', .135), (.02, 'branco' if i % 4 else 'purpura', .120)):
                B.novo(w); B.fio(_curva3([C_ + d * .128 + V(0, 0, z), C_ + d * (.128 + L * .6) + V(0, 0, z + .02), C_ + d * (.128 + L) + u * .010 - V(0, .012, 0) + V(0, 0, z)], 9), [.008, .013, .015, .006], .003, .8, (0, 0, 1), sulco=.4)
        # the torch, in its ring by the door
    assenta(F, B, z0=.007, alto=.027, sombra=.65); noite(F, .05, .56, '#040a18', .88); lambe(F, .05, .56, .55, '#ff9a44', .60)
    B = Barro(); B.novo('sarda'); B.fio([(.030, .02, 0), (.062, .47, .02)], [.017, .022]); B.novo('bronze')
    [B.anel((.062 + (y - .47) * .07, y, .02), .024, .007, (.07, 1, 0)) for y in (.46, .43, .28)]; B.torno((.060, .46, .02), (.07, 1, 0), [(0, .022), (.03, .040), (.04, .034)], .003)
    assenta(F, B, z0=.012, alto=.016, sombra=.5); labareda(F, .066, .490, .042, .215, 5, 4, .018, .012, .14); clareia(F, .07, .56, .22, '#ffa348', .32); return fecha(F, foco=(.34, .58), r=.62)


def romulo():
    F = campo('#f0b45a', '#6a2c14', (.41, .62), .60, 151, .05); hz = .455; e_ = suave(hz + .004, hz - .004, F.Y + .012 * np.sin(F.X * 9))[..., None]; d = np.clip((hz - F.Y) / hz, 0, 1)
    g_ = ruido(F.H, F.W, .02 * F.W / F.w, 4, 4, False, False); g_ = np.repeat(np.repeat(g_, F.ss, 0), F.ss, 1)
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
        capa(B, [[pe + V(-.20, .05, .02), pe + V(-.06, .07, -.10), pe + V(.10, .06, -.08)], [c + V(-.40, -.02, -.05), c + V(-.22, .0, -.14), c + V(.05, 0, -.14)],
            [q + V(-.72, .16, -.06), q + V(-.42, .0, -.14), q + V(.0, -.1, -.14)], [q + V(-1.04, .20, -.06), q + V(-.66, -.24, -.12), q + V(-.1, -.4, -.14)]], 'vinho', 17, 5, onda=.06)
        B.novo('pele'); [braco(B, J, l, 1.24) for l in 'de']; b_ = un(V(1, -.02, 0)); mao(B, J['md'], J['md'] - J['cd'], (.1, -1, .2), 'punho', b_, .020, 1.18); mao(B, J['me'], J['me'] - J['ce'], (-.1, -1, .2), 'punho', b_, .020, 1.18)
        tunica(B, J, 'folha', .42, (.21, .27), 15, 4, 1.06, manga=.40, cinto='sarda')
        rosto(B, J, .315, lambda b: (b.novo('cabelo'), cachos(b, .062, .025, 180, 4), b.novo('cabelo'), barba(b, .55, 5, 150, .030, .024)), dict(nariz=.1, testa=.9, cenho=.4, queixo=.5), dict(cenho=.3))
        e = (J['md'] + J['me']) / 2 + V(0, -.055, .025); B.novo('sarda'); B.fio([e - b_ * .24, e + b_ * .24], [.017, .022, .017]); B.fio(_curva3([e, e + V(-.005, -.30, .06), e + V(0, -.62, .14)], 9), [.022, .028, .030]); E0 = B.onde(e + V(0, -.45, .10))
    B.novo('sarda'); Y = .285; B.fio([E0, V(.405, Y + .01, .20)], [.018, .015])
    K = _curva3([(.03, Y - .01, .16), (.12, Y + .025, .17), (.21, Y + .030, .17), (.30, Y - .002, .18), (.405, Y + .004, .19), (.51, Y - .002, .18), (.60, Y + .030, .17), (.69, Y + .025, .17), (.78, Y - .01, .16)], 41)
    B.fio(K, [.013, .021, .024, .021, .013], .004)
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
        for i in range(34):
            x = .0125 + .0245 * i + .012 * (k % 2); yy = y + .024 * (x - .05); B.elip((x, yy, 0), (.0072, .0085, .008)); B.cap((x, yy - .012, -.002), (x, yy - .020, -.002), .0095, .010, .003)
            g.random() < .30 and B.fio([(x + .006, yy - .010, .003), (x + g.uniform(-.004, .016), yy + .016, .003)], .0030, .001)
    assenta(F, B, z0=.001, alto=.006, veu=.38, cor_veu='#6a8098', sombra=.2); a = suave(hz + .01, hz - .03, F.Y)[..., None]; g_ = ruido(F.H, F.W, .05 * F.W / F.w, 8, 5, False, False); g_ = np.repeat(np.repeat(g_, F.ss, 0), F.ss, 1)
    c = lin(hexa('#d89a4c')) * (1 + g_ * .5)[..., None] * (.45 + .75 * F.Y / hz)[..., None]; F.c = (F.c * (1 - a) + np.clip(c, 0, 1) * a).astype(np.float32); F.z = np.where(F.Y < hz, .002 + .002 * g_, F.z).astype(np.float32)
    B = Barro()   # (the turning post: three gilded cones on their drum)
    B.novo('leite'); B.torno((.120, .19, 0), (0, 1, 0), [(0, .150), (.03, .155), (.05, .135), (.22, .130), (.24, .150), (.27, .155), (.285, .145)], .004); B.novo('vinho')
    B.fio([(.12 + .134 * sin(t), .345 , .134 * cos(t)) for t in np.linspace(-1.4, 1.4, 21)], .028, .004, .3, (0, 0, 1))
    for x, z, h in ((.0, -.02, .30), (.135, -.02, .30), (.066, .05, .36)):
        B.novo('ouro')
        B.torno((x, .47, z), (0, 1, 0), [(0, .046), (.02, .046), (.03, .040), (h * .42, .031), (h * .44, .036), (h * .47, .036), (h * .49, .029), (h * .78, .020), (h * .80, .025), (h * .83, .025), (h * .85, .017), (h, .012)], .003)
        B.elip((x, .47 + h + .018, z), (.020, .026, .020))
    assenta(F, B, z0=.004, alto=.014, veu=.06, cor_veu='#6a7a90', sombra=.5)
    B = Barro(); s = .37   # (the driver, who throws himself to the inside of the turn, and his light car)
    with B.em((.300, .200, -.35), rz(9), s):
        J = pose((0, .95, 0), olha=62, olha_q=62, inclina=10, curva=6, mao_d=(-.05, 1.20, .42), cot_d=(-1, -.6, .1), mao_e=(.24, 1.16, .40), cot_e=(1, -.7, 0), pe_d=(-.06, .10, .1), pe_e=(.28, .10, 0), olha_c=22, sobe=-3, tomba=-2, ombro=1.08)
        pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(-.16, .03, -.06), pe + V(.12, .03, -.05)], [c + V(.10, .12, -.16), c + V(.24, -.20, -.12)], [c + V(.50, .30, -.16), c + V(.56, -.16, -.12)], [c + V(.92, .22, -.14), c + V(.88, -.30, -.12)]], 'folha', 13, 5, onda=.10)
        B.novo('pele'); [braco(B, J, l, 1.15) for l in 'ed']; [mao(B, J['m' + l], J['m' + l] - J['c' + l], (0, -1, .2), 'punho', (.1, .2, 1), .010, 1.12) for l in 'ed']
        [perna(B, J, l, 1.1) for l in 'ed']; tunica(B, J, 'esmeralda', .34, (.20, .24), 13, 4, 1.02, manga=.35, cinto=None)
        B.novo('sarda'); [B.anel(q + J['u'] * (.06 + .035 * i), .165, .018, J['u'], .004, .7) for i in range(5)]
        rosto(B, J, .34, lambda b: (b.novo('cabelo'), curto(b, 3, comp=.13), b.novo('sarda'), b.elip(SK + V(-.05, .10, 0), SR * V(1.04, 1.0, 1.06), rz(8), .01),
            b.caixa((.22, -.34, 0), (.6, .42, .6), rz(6), .01, .02, 1), b.fio([na_cabeca(q_, .12) for q_ in ((-.2, .06, .36), (.1, .14, .34), (.33, .22, .15), (.36, .23, 0))], .026, .006),
            b.fio(_curva3([(.0, .12, .36), (.04, -.15, .33), (.16, -.42, .17)], 9), .022, .004)), dict(nariz=.1, testa=.6, cenho=.7, queixo=.5), dict(cenho=.5)); R1, R2 = B.onde(J['md'] + V(.08, 0, .02)), B.onde(J['me'] + V(.08, 0, .02))
        B.novo('vinho'); pano(B, [[(-.34, .98, .10), (.0, 1.02, .30), (.36, .98, .10)], [(-.34, .4, .10), (.0, .4, .30), (.36, .4, .10)]], 5, seed=3, bainha=0, fundo=.15); B.novo('ouro')
        B.fio(_curva3([(-.36, .98, .06), (.0, 1.03, .32), (.38, .98, .06)], 15), .022)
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
            x = (i + .5 + .5 * (k % 2)) * .84 / n - .02 + g.normal(0, .004); yy = y + g.normal(0, .005); z = -.03 * k; B.elip((x, yy, z), (.0165 * e, .0205 * e, .018 * e), None, .004)
            B.cap((x, yy - .030 * e, z - .005), (x, yy - .075 * e, z - .005), .024 * e, .028 * e, .008)
            B.elip((x + .012 * e * g.choice((-1, 1)), yy - .002, z + .012 * e), (.006, .005, .006), None, .004)
            for s_ in (1, -1):
                if g.random() < .52: B.fio([(x + .020 * e * s_, yy - .034 * e, z + .004), (x + .034 * e * s_, yy + .004, z + .01), (x + (.030 + .012 * g.random()) * e * s_, yy + .040 * e, z + .008)], [.0085 * e, .0075 * e, .0065 * e], .002)
    B.fio([(-.05, .268, .02), (.85, .268, .02)], .012); assenta(F, B, z0=.001, alto=.008, veu=.30, cor_veu='#4a1422', sombra=.3)
    # the wall of the ring, the sand, the great awning
    p = (F.Y > chao) & (F.Y < .268); F.z = np.where(p, .006, F.z).astype(np.float32); F.c = np.where(p[..., None], lin(hexa('#5a1826')) * (.75 + .25 * np.cos((F.X * 7.5) * 2 * pi) ** 8)[..., None], F.c).astype(np.float32)
    g_ = ruido(F.H, F.W, .03 * F.W / F.w, 8, 5, False, False); g_ = np.repeat(np.repeat(g_, F.ss, 0), F.ss, 1); a = F.Y < chao
    F.c = np.where(a[..., None], lin(hexa('#d8a45a')) * (.62 + .5 * F.Y / chao + g_ * .35)[..., None], F.c).astype(np.float32); F.z = np.where(a, .004 + .0025 * g_, F.z).astype(np.float32)
    F.m = np.where(a | p, 0, F.m)
    yt = .795 - .10 * ((F.X - .40) / .40) ** 2 * -1; t = F.Y > yt - .02 * np.abs(np.sin(F.X * 26)); r = np.floor((F.X - .40) / (.048 + .10 * (F.Y - .79)) + 100) % 2
    F.c = np.where(t[..., None], lin(hexa('#c8a070')) * (r[..., None]) + lin(hexa('#8a2434')) * (1 - r[..., None]), F.c).astype(np.float32) * (1 - .35 * t[..., None])
    F.z = np.where(t, .010 + .0015 * r, F.z).astype(np.float32)
    raio_ = np.exp(-(((F.X - .36 - (F.Y - .2) * .22) / (.11 + .06 * (1 - F.Y))) ** 4)) * (F.Y < .80); F.c = (F.c + lin(hexa('#ffdc9a')) * (raio_ * .16)[..., None]).astype(np.float32)
    B = Barro(); s = .60
    with B.em((.360, .030, 0), None, s):
        J = pose((.0, .50, 0), olha=48, olha_q=38, inclina=-13, curva=10, mao_d=(-.47, 1.00, .22), cot_d=(-.5, -1, .1), mao_e=(.44, .80, .10), cot_e=(.1, -1, .2), pe_d=(-.36, .10, .02),
            joe_d=(.25, -1, .3), pe_e=(.30, .10, .10), joe_e=(.6, 1, .3), olha_c=28, sobe=8, tomba=2, ombro=1.16)
        pe, c, q = J['pe'], J['c'], J['q']
        J['td'] = V(-.44, .10, -.02); J['jd'] = V(-.03, .10, .12); B.novo('pele'); [perna(B, J, l, 1.18) for l in 'de']; braco(B, J, 'e', 1.28); braco(B, J, 'd', 1.28); e2 = mao(B, J['me'], V(.8, -.25, .1), (0, -1, .1), 'punho', (.15, .2, 1), .016, 1.2)
        h_ = un(V(-.10, 1, .15)); e1 = mao(B, J['md'], J['md'] - J['cd'], (.3, 0, -1), 'punho', h_, .014, 1.18)
        # the padded sleeve of the sword arm, laced; the greave
        B.novo('palha'); A0, A1, A2 = J['od'], J['cd'], J['md']
        for a_, b_, r0, r1 in ((A0, A1, .076, .058), (A1, A2, .056, .042)):
            for f in np.linspace(.12, .92, 7): B.anel(a_ + (b_ - a_) * f, (r0 + (r1 - r0) * f) * .72, .020, b_ - a_, .006)
        j, t_ = J['je'], J['te']; B.novo('ouro'); B.fio(_curva3([j + V(.03, .055, .03), j * .6 + t_ * .4 + V(.022, 0, .025), t_ + V(.02, .03, .03)], 13), [.056, .060, .044], .01, .8, V(.3, 0, 1))
        B.fio([j + V(.075, .05, .05), t_ + V(.06, .05, .05)], .009, .004)
        tunica(B, J, 'azul', .30, (.24, .26), 15, 4, 1.08, manga=.30, cinto=None); B.novo('sarda'); r_ = roda(q + J['u'] * .10, J['Rq'], .200, .238, 108)
        [B.fio(r_ + V(0, y, 0), .024, .008, .6, (0, 0, 1)) for y in (-.03, 0, .03)]; B.novo('ouro'); [B.elip(p_ + un(p_ - q) * .018, (.017, .017, .012)) for p_ in r_[3:23:3]]
        with B.em(J['cab'], J['Rc'], .335):   # (the helmet: a broad brim, a visor pierced like a honeycomb, a tall crest)
            B.novo('escuro'); B.elip(SK + V(.02, -.05, 0), SR * .9); B.novo('bronze'); B.elip(SK + V(-.02, .02, 0), SR * V(1.16, 1.10, 1.18), None, .01)
            B.elip((.06, -.20, 0), (.40, .34, .345), None, .08); Q = [V(-.02 + cos(a_) * .66, .185 + .05 * cos(a_), sin(a_) * .56) for a_ in np.linspace(0, 2 * pi, 41)]
            for k_ in (1., .86, .74): B.fio([V(-.02, .18 + .03 * (1 - k_), 0) + (p_ - V(-.02, .185, 0)) * k_ + V(0, .10 * (1 - k_), 0) for p_ in Q], .045, .03, .5, (0, 1, 0))
            B.novo('ouro'); B.fio(Q, .022, .004); B.novo('escuro')
            for i in range(-3, 4):
                for k_ in range(6): a_ = i * .30 + .15 * (k_ % 2); y = .08 - .066 * k_; d_ = V(cos(a_), 0, sin(a_)); R0_ = .40 * (1 - .10 * max(0, -y * 1.5)); B.elip(V(.06, y, 0) + d_ * V(R0_, 1, .345) * 1.0, (.026, .024, .026))
            B.novo('ouro'); B.fio(_curva3([(.47, .13, 0), (.475, -.05, 0), (.46, -.26, 0), (.36, -.46, 0)], 9), .022, .004)
            B.fio(_curva3([(.42, .52, 0), (.12, .72, 0), (-.30, .60, 0), (-.52, .30, 0)], 13), .035, .01, .7, (0, 0, 1)); B.novo('vinho')
            A_ = _curva3([(.44, .52, 0), (.12, .74, 0), (-.32, .62, 0), (-.55, .28, 0)], 31); T_ = np.gradient(A_, axis=0)
            for i in range(31):
                t = un(T_[i]); n_ = V(-t[1], t[0], 0); n_ = n_ * np.sign(n_ @ (A_[i] - V(-.05, .1, 0)))
                [B.fio(_curva3([A_[i] + V(0, 0, z), A_[i] + n_ * .13 + t * .02 + V(0, 0, z), A_[i] + n_ * .25 + t * .10 + V(0, 0, z)], 6), [.026, .030, .010], .004, .7, (0, 0, 1), sulco=.4) for z in (-.02, .02)]
        B.novo('ouro'); B.anel(e1 + h_ * .065, .022, .010, h_); B.elip(e1 - h_ * .085, (.026, .026, .026)); B.novo('ferro')
        B.fio([e1 + h_ * .07, e1 + h_ * .34, e1 + h_ * .44], [.028, .026, .002], .001, .28, V(.1, .6, .8)); S_ = B.onde(V(.475, .365, .28))
    B.novo('escuro2'); B.caixa(S_ + rz(-7) @ ry(-16) @ V(0, 0, -.012), (.125, .235, .006), rz(-7) @ ry(-16)); escudo_longo(B, S_, .270, .500, rz(-7) @ ry(-16), 'vinho', 'ouro'); assenta(F, B, z0=.008, alto=.027, sombra=.65)
    g = np.random.default_rng(3); B = Barro()
    for i in range(30):
        x, y = g.uniform(.03, .77), g.uniform(.24, .78)
        if hypot(x - .47, y - .74) < .16: continue
        B.novo('rosa' if i % 2 else 'branco'); B.elip((x, y, 0), (.0125, .0080, .004), rz(g.uniform(0, 180)) @ rx(g.uniform(-40, 40)))
    assenta(F, B, z0=.018, alto=.006, sombra=.3); return fecha(F, foco=(.40, .48), r=.66)


def baco():
    F = campo('#3f6a4a', '#07140e', (.44, .60), .62, 181, .05); clareia(F, .50, .66, .26, '#ffe6a0', .30); B = Barro(); g = np.random.default_rng(4)
    B.novo('casca')
    [B.fio(_curva3(p, 25), r, .004) for p, r in ((((-.04, .60, 0), (.10, .78, 0), (.34, .86, 0), (.60, .83, 0), (.86, .88, 0)), .013), (((.86, .50, 0), (.75, .66, 0), (.70, .84, 0)), .010), (((-.04, .30, 0), (.05, .50, 0), (.06, .75, 0)), .010))]
    for x, y, r, a in ((.09, .56, .080, -110), (.02, .44, .070, -60), (.20, .70, .075, -140), (.72, .60, .075, -60), (.79, .74, .080, -110), (.58, .82, .070, -80), (.10, .30, .065, -100),
        (.77, .44, .065, -120), (.30, .84, .060, -100), (.45, .86, .055, -70)):
        parra(B, (x, y, .01), r, rad(a), 'folha')
    cacho(B, (.755, .70, .03), .0150, seed=3); cacho(B, (.075, .68, .03), .0145, seed=4); cacho(B, (.64, .80, .02), .0120, seed=5); assenta(F, B, z0=.002, alto=.011, veu=.22, cor_veu='#12301e', sombra=.5)
    B = Barro(); s = .70
    with B.em((.345, -.440, 0), None, s):
        J = pose((0, .95, 0), olha=62, olha_q=66, inclina=7, mao_d=(-.33, 1.10, .28), cot_d=(-1, -.6, 0), mao_e=(.385, 1.47, .20), cot_e=(.5, -1, 0), olha_c=26, sobe=20, tomba=6, ombro=1.06); pe, c, q = J['pe'], J['c'], J['q']
        B.novo('pele'); [braco(B, J, l, 1.08) for l in 'de']; tunica(B, J, 'lilas', .6, (.24, .30), 17, 8, 1.08, manga=.55, cinto='ouro')
        capa(B, [[pe + V(-.22, .03, .04), pe + V(-.08, .0, .16)], [c + V(-.30, -.08, .16), c + V(-.02, -.12, .24)], [q + V(-.30, .16, .20), q + V(.12, .10, .24)], [q + V(-.34, -.10, .22), q + V(.28, -.02, .16)]], 'vinho', 11, 4)
        B.novo('pele'); mao(B, J['md'], J['md'] - J['cd'], (.1, .6, .6), 'cuia', e=1.1); h_ = un(V(.55, .82, .1)); e2 = mao(B, J['me'], J['me'] - J['ce'], (-.2, .1, 1), 'punho', h_, .016, 1.12)
        B.novo('ouro'); T = e2 + h_ * .03; B.torno(T, h_, [(-.10, .050), (-.085, .046), (-.07, .016), (.04, .016), (.055, .038), (.08, .080), (.13, .098), (.165, .101)], .004)
        [B.fio(_curva3([T + h_ * .145 + u * .098, T + h_ * .165 + u * .155, T + h_ * .09 + u * .155, T + h_ * .065 + u * .055], 11), .012, .003) for u in (V(h_[1], -h_[0], 0), V(-h_[1], h_[0], 0))]
        W0 = B.onde(T + h_ * .165 + V(h_[1], -h_[0], 0) * .098)
        rosto(B, J, .335, lambda b: (b.novo('escuro2'), cachos(b, .068, .027, 170, 4), b.novo('escuro2'), barba(b, .95, 5, 150, .034, .034, onda=.02)), dict(nariz=.05, cheio=.8, sorri=1.6, boca=.55, testa=.4), dict(baixa=.35, aberto=.8), 'escuro2')
        with B.em(J['cab'], J['Rc'], .335):   # (ivy and berries among the curls)
            for i in range(11):
                t = -1.5 + i * .30; p = na_cabeca(SK + V(cos(t) * .42, .23 + .04 * sin(i * 2.), sin(t) * .36), .20); n_ = normal(p); x_ = un(np.cross(V(0, 1, 0), n_))
                with B.em(p, np.stack([x_, np.cross(n_, x_), n_], 1), 1.): parra(B, (0, 0, 0), .115, 2.2 if i % 2 else .9, 'verde')
                if i % 2: B.novo('purpura'); [B.elip(p + n_ * .05 + x_ * dx + V(0, dy, 0), (.030, .030, .030)) for dx, dy in ((0, .03), (.045, -.01), (-.045, -.01))]
        P_ = B.onde(J['md'])
    cacho(B, P_ + V(.02, -.012, .14), .0165, seed=8); assenta(F, B, z0=.007, alto=.026, sombra=.6); B = Barro()
    import figura as fg
    # the great cat, that drinks his wine
    C = fg.felino('anda', 'leao', None, .25, -.62, -.62, 3, 3); ch = .355
    with B.em((.300, -.062, .1), ry(10), ch): pt = importa(B, C, dict(corpo='palha', perna='palha', cara='palha', dente='pele', olho='escuro', nariz='escuro', lingua='rosa', garra='escuro')); cb = B.onde(pt('cab'))
    B.novo('palha')
    for sz in (1, -1): p = cb + V(-.020 - .012 * sz, .058, .02 * sz); B.elip(p, (.020, .022, .010), rz(20), .006)
    assenta(F, B, z0=.012, alto=.022, sombra=.55); m = F.ultimo['m']; tinge(F, m * (F.Y > .0), '#c9973e', .15); manchas(F, m * (np.hypot(F.X - cb[0] - .03, F.Y - cb[1]) > .062), .0165, '#2c140a', 3, .82)
    B = Barro(); X = .610; B.novo('ouro'); B.torno((X, .030, .1), (.10, 1, 0), [(0, .050), (.012, .050), (.022, .026), (.036, .026), (.050, .070), (.080, .105), (.108, .118), (.116, .118)], .003)
    B.novo('vinho'); B.elip((X + .012, .143, .1), (.108, .010, .108))
    W1 = V(X + .035, .150, .14); B.novo('vinho'); Q = _curva3([W0, W0 + V(.055, .012, .02), V((W0[0] + W1[0]) / 2 + .055, .42, .16), W1], 31); B.fio(Q, np.interp(np.linspace(0, 1, 31), [0, .2, 1], [.004, .0065, .005]), .001)
    [B.elip(W1 + V(cos(a), sin(a) * .8, 0) * r, np.ones(3) * .0045) for a, r in zip(np.linspace(.3, 2.8, 9), (.03, .045, .035, .05, .03, .045, .055, .035, .03))]
    parra(B, (.045, .05, .16), .070, rad(60), 'folha'); parra(B, (.775, .055, .16), .060, rad(130), 'folha'); assenta(F, B, z0=.016, alto=.016, sombra=.5); return fecha(F, foco=(.44, .58), r=.66)


def saturno():
    F = campo('#2c5a5e', '#061419', (.40, .66), .60, 191); clareia(F, .40, .30, .34, '#ffc070', .45); B = Barro(); g = np.random.default_rng(6)
    B.novo('folha')   # (the swags of the feast)
    for x0, x1, y0, d in ((-.03, .22, .70, .10), (.58, .83, .70, .10)):
        P = _curva3([(x0, y0 + .06, 0), ((x0 + x1) / 2, y0 - d, 0), (x1, y0 + .06, 0)], 25)
        for i, p in enumerate(P): a = g.uniform(0, 6.3); [B.fio([p, p + V(cos(a + t), sin(a + t), .1) * .020, p + V(cos(a + t), sin(a + t), 0) * .038], [.004, .010, .001], .001, .4, (0, 0, 1)) for t in (0, 2.1, 4.2)]
        B.novo('rubi'); [B.elip(p + V(0, .004, .012), np.ones(3) * .0085) for p in P[2::4]]; B.novo('folha')
    assenta(F, B, z0=.002, alto=.010, veu=.10, cor_veu='#0c262a', sombra=.4); B = Barro(); s = .72
    with B.em((.405, -.480, -.1), None, s):
        J = pose((0, .95, 0), olha=76, olha_q=80, inclina=0, curva=8, mao_d=(-.40, 1.16, .24), cot_d=(-1, -.8, 0), mao_e=(.42, 1.20, .24), cot_e=(1, -.8, 0), olha_c=48, sobe=-14, tomba=-4, ombro=1.14); pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(-.26, .04, .0), pe + V(-.10, .08, -.10), pe + V(.12, .08, -.10), pe + V(.28, .02, .0)], [c + V(-.40, -.06, .0), c + V(-.2, 0, -.1), c + V(.24, 0, -.1),
            c + V(.42, -.06, .0)], [q + V(-.46, -.1, .0), q + V(-.2, -.1, -.1), q + V(.3, -.1, -.1), q + V(.48, -.1, 0)]], 'vinho', 19, 4)
        B.novo('pele'); [braco(B, J, l, 1.15) for l in 'de']; h_ = un(V(-.30, 1, .10)); mao(B, J['md'], J['md'] - J['cd'], (.2, .3, 1), 'aberta', e=1.15)
        e2 = mao(B, J['me'], J['me'] - J['ce'], (-.3, 0, -1), 'punho', un(V(.20, 1, .1)), .016, 1.18); h2 = un(V(.20, 1, .1))
        tunica(B, J, 'mel', .5, (.22, .28), 15, 4, 1.10, manga=.6, cinto=None)
        capa(B, [[pe + V(-.24, .05, .06), pe + V(-.13, -.03, .14)], [pe + V(-.06, -.09, .18), pe + V(-.03, -.19, .19)], [pe + V(.13, -.05, .17), pe + V(.18, -.15, .16)], [pe + V(.25, .06, .04), pe + V(.30, -.03, .06)]], 'vinho', 7, 5, bainha=0)
        rosto(B, J, .345, lambda b: (b.novo('leite'), juba(b, 9, 1.0), b.novo('leite'), barba(b, 1.55, 8, 170, .038, .038, onda=.026)), dict(nariz=.3, corcova=.5, testa=.9, velho=.8, cheio=.4, sorri=1.1), dict(baixa=.55, aberto=.85), 'leite')
        with B.em(J['cab'], J['Rc'], .345): louro(B, 'folha', .20, 13, 2)
        # the sickle of the harvest, over his shoulder
        B.novo('sarda'); B.fio([e2 - h2 * .16, e2 + h2 * .22], .017); L = _curva3([e2 + h2 * .22, e2 + h2 * .34 + V(.09, .0, 0), e2 + h2 * .52 + V(.07, .0, 0), e2 + h2 * .58 + V(-.10, .02, 0), e2 + h2 * .50 + V(-.24, -.02, 0)], 25); B.novo('ouro')
        B.fio(L, np.interp(np.linspace(0, 1, 25), [0, .1, .5, 1], [.014, .030, .042, .002]), .002, .28, (0, 0, 1)); B.anel(e2 + h2 * .21, .021, .008, h2)
    assenta(F, B, z0=.004, alto=.025, sombra=.55)
    # the table, and on both sides of it the one who served and the one who was served, each in the other's place
    B = Barro(); B.novo('branco'); B.caixa((.40, .135, 0), (.46, .012, .10), None, .006)
    pano(B, [[(-.04, .135, .10), (.84, .135, .10)], [(-.04, .06, .13), (.84, .06, .13)], [(-.04, -.04, .12), (.84, -.04, .12)]], 23, seed=4, bainha=0); B.novo('vinho')
    B.fio([(-.04, .072, .148), (.84, .072, .148)], .006, .002)
    B.novo('ouro'); B.torno((.40, .148, .02), (0, 1, 0), [(0, .070), (.008, .072), (.014, .036), (.030, .036), (.040, .120), (.052, .150), (.058, .150)], .003)
    O = V(.405, .232, .03); B.novo('sarda'); B.elip(O, (.084, .050, .060), None, .01); B.elip(O + V(.05, .012, .01), (.055, .050, .055), None, .02)   # (the roast goose)
    for z, x in ((.05, -.055), (-.02, -.085)):
        B.cap(O + V(x + .02, .0, z), O + V(x - .035, .032, z), .030, .017, .012); B.cap(O + V(x - .035, .032, z), O + V(x - .050, .046, z), .008, .008, .004)
        [B.elip(O + V(x - .053, .048 + dy, z), (.010, .008, .008), None, .003) for dy in (.007, -.007)]
    B.fio(_curva3([O + V(.06, .02, .05), O + V(.02, -.01, .072), O + V(-.03, .005, .066)], 9), [.012, .024, .006], .01, .6, (0, 0, 1)); B.novo('folha')
    for i in range(17): a = rad(12 * i - 6); p = O + V(cos(a) * -.125, -.040 + .004 * (i % 2), .03 + sin(a) * .1); B.fio([p, p + V(.016 * cos(a * 2), .010, .012), p + V(.030 * cos(a * 2), .0, .016)], [.004, .011, .001], .001, .4, (0, 0, 1))
    for i, (x, mt) in enumerate(((-.095, 'rubi'), (.100, 'purpura'), (.125, 'palha'), (-.120, 'palha'))): B.novo(mt); B.elip(O + V(x, -.034, .07), np.ones(3) * .017)
    assenta(F, B, z0=.008, alto=.020, sombra=.5); B = Barro(); s = .56
    with B.em((.085, -.575, .1), None, s):   # (at the left the master, who pours, a workman's cap on his grey head)
        J = pose((0, .95, 0), olha=18, olha_q=20, inclina=-6, curva=10, mao_d=(.38, 1.33, .16), cot_d=(-.1, -1, .2), mao_e=(.32, 1.10, -.05), olha_c=6, sobe=-6, tomba=-4, ombro=1.05); B.novo('pele'); braco(B, J, 'd', 1.05)
        tunica(B, J, 'petroleo', .6, (.24, .28), 15, 4, 1.10, manga=.55, cinto=None); B.novo('pele'); h_ = un(V(.55, .8, 0))
        e1 = mao(B, J['md'], J['md'] - J['cd'], (0, .1, 1), 'punho', h_, .014, 1.12); T = e1 + V(.075, .02, .03); u = un(V(.80, .62, 0)); B.novo('bronze')
        B.torno(T - u * .02, u, [(-.13, .045), (-.12, .05), (-.05, .080), (.03, .075), (.09, .035), (.13, .030), (.155, .046)], .004); B.fio(_curva3([T + u * .11 + V(-.03, .02, 0), e1 + V(-.02, .06, 0), T - u * .06 + V(-.06, .02, 0)], 11), .011, .004)
        rosto(B, J, .335, lambda b: (b.novo('cinza'), cachos(b, .056, .022, 170, 3), b.novo('vinho'), b.elip(SK + V(-.07, .16, 0), SR * V(1.02, .96, 1.10), rz(10), .01),
            b.elip(SK + V(-.14, .44, 0), (.15, .15, .16), None, .08), b.caixa((.20, -.34, 0), (.62, .42, .6), rz(10), .01, .02, 1),
            b.fio([na_cabeca(p_, .15) for p_ in ((-.40, .08, .1), (-.2, .10, .36), (.1, .19, .34), (.30, .26, .16), (.34, .27, 0))], .026, .006)),
                dict(nariz=.4, corcova=.6, velho=.8, magro=.0, cenho=.3, testa=.7), dict(baixa=.3), 'cinza'); V0 = B.onde(T + u * .15)
    with B.em((.720, -.575, .1), None, s):   # (at the right the servant, a king for one day)
        J = pose((0, .95, 0), olha=162, olha_q=160, inclina=4, curva=4, mao_e=(-.36, 1.22, .24), cot_e=(.1, -1, .4), mao_d=(-.38, 1.0, -.05), olha_c=174, sobe=8, tomba=3, ombro=1.0); B.novo('pele'); braco(B, J, 'e', 1.0)
        tunica(B, J, 'branco', .6, (.24, .28), 15, 6, 1.06, manga=.5, cinto=None); pe, c = J['pe'], J['c']
        capa(B, [[pe + V(.10, .02, .15), pe + V(.24, .02, .06)], [c + V(-.10, -.10, .22), c + V(.10, -.18, .20)], [c + V(-.22, -.34, .20), c + V(.0, -.42, .22)]], 'purpura', 7, 5, bainha=0)
        B.novo('pele'); mao(B, J['me'], J['me'] - J['ce'], (-.1, .9, .4), 'cuia', e=1.1); T = J['me'] + V(-.08, .055, .02); B.novo('ouro')
        B.torno(T, (0, 1, 0), [(0, .040), (.01, .038), (.02, .012), (.04, .012), (.055, .045), (.09, .068), (.125, .072)], .003)
        rosto(B, J, .335, lambda b: (b.novo('mel'), cachos(b, .066, .026, 170, 6)), dict(nariz=-.6, cheio=.5, sorri=1.6, boca=.25, queixo=.2), dict(baixa=.1), 'mel')
        with B.em(J['cab'], J['Rc'], .335):   # (the paper crown)
            Q = [na_cabeca(SK + V(cos(t) * .42, .24 + .05 * cos(t), sin(t) * .36), .20) for t in np.linspace(-3.0, 3.0, 25)]; B.novo('papiro'); B.fio(Q, .038, .002, .3, (0, 1, .2))
            [B.fio([q_, q_ + V(q_[0] * .06, .13, q_[2] * .06), q_ + V(q_[0] * .12, .25, q_[2] * .12)], [.050, .034, .002], .004, .3, V(q_[0], 0, q_[2])) for q_ in Q[1::3]]
    assenta(F, B, z0=.010, alto=.025, sombra=.6); B = Barro(); B.novo('vinho')
    B.fio(_curva3([V0, V0 + V(.02, -.004, .02), V(V0[0] + .030, V0[1] - .05, .1), V(V0[0] + .032, .262, .1)], 15), .0055, .001); assenta(F, B, z0=.012, alto=.010, sombra=.3)
    return fecha(F, foco=(.40, .55), r=.68)


def triunfo():
    F = campo('#d89a50', '#5a2230', (.40, .56), .50, 201); f = np.clip((np.hypot((F.X - .40) / .30, np.maximum(F.Y - .46, 0) / .335) - 1) * 30, 0, 1) * (F.Y > 0)
    F.c = (F.c * (1 - f[..., None]) + lin(hexa('#2a1018')) * f[..., None]).astype(np.float32); B = Barro(); B.novo('pedra2')
    for r0, r1, w in ((.320, .345, .012), (.300, .325, .007), (.395, .420, .010)): B.fio([(.40 + cos(a) * r0, .46 + sin(a) * r1, 0) for a in np.linspace(0, pi, 61)] , w, .002)
    for i in range(13): a = pi * (i + .5) / 13; B.caixa((.40 + cos(a) * .358, .46 + sin(a) * .384, 0), (.024, .030, .010), rz(np.degrees(a)), .002, .002)
    for s in (1, -1): [B.caixa((.40 + s * .365, y, 0), (.050, .046, .014), None, .002, .002) for y in (.08, .18, .28, .38)]; B.caixa((.40 + s * .365, .445, .004), (.066, .013, .020), None, .003)
    assenta(F, B, z0=.002, alto=.012, veu=.42, cor_veu='#241018', sombra=.4); g = np.random.default_rng(3); B = Barro(); s = .43   # (Victory, behind him)
    with B.em((.222, .040, -.2), None, s):
        J = pose((0, .95, 0), olha=22, olha_q=24, inclina=-4, mao_d=(.36, 1.80, .18), cot_d=(.5, -1, .1), mao_e=(.42, 1.74, .0), cot_e=(0, -1, 0), olha_c=6, sobe=4, tomba=-3, ombro=.88)
        B.novo('leite'); asa(B, (-.06, 1.32, -.10), (-.18, 1.66, -.12), (-.30, 1.98, -.12), (pi * 1.35, pi * .80), (.60, .66, .50), s=1)
        B.novo('pele'); [braco(B, J, l, .84) for l in 'ed']; mao(B, J['md'], J['md'] - J['cd'], (.1, .3, 1), 'cuia', e=1.05); tunica(B, J, 'turquesa', .8, (.22, .27), 15, 5, .92, fem=True, manga=.38, cinto='ouro'); W = B.onde(J['md'])
        rosto(B, J, .35, lambda b: (b.novo('mel'), coque(b, 5, solto=0, no=(-.44, .0)), bandos(b, 'mel', .054, 3), tiara(b, 'ouro', .2, .08)), dict(fem=True, sorri=.6), dict(baixa=.2))
    assenta(F, B, z0=.005, alto=.018, veu=.10, cor_veu='#5a2a28', sombra=.5); B = Barro(); s = .505
    with B.em((.425, -.135, -.1), None, s):
        J = pose((0, .95, 0), olha=84, olha_q=88, inclina=0, mao_d=(-.24, 1.04, .30), cot_d=(-1, -.6, 0), mao_e=(.46, 1.60, .16), cot_e=(1, -.5, 0), olha_c=30, sobe=4, tomba=1, ombro=1.12); pe, c, q = J['pe'], J['c'], J['q']
        B.novo('pele'); [braco(B, J, l, 1.14) for l in 'de']; tunica(B, J, 'purpura', .6, (.22, .29), 15, 5, 1.08, manga=.5, cinto=None); B.novo('pele'); h1 = un(V(.10, 1, .1))
        e1 = mao(B, J['md'], J['md'] - J['cd'], (.1, -1, .1), 'punho', V(1, .05, 0), .018, 1.15); h2 = un(V(.35, 1, 0)); e2 = mao(B, J['me'], J['me'] - J['ce'], (-.2, 0, 1), 'punho', h2, .012, 1.15)
        capa(B, [[pe + V(.10, .06, .10), pe + V(.26, .05, .02)], [pe + V(-.02, -.12, .20), pe + V(.24, -.20, .16)], [c + V(-.22, -.18, .20), c + V(.06, -.30, .24)], [q + V(-.36, .10, .18), q + V(-.06, -.04, .24)]], 'vinho', 13, 6); B.novo('ouro')
        capa(B, [[J['ce'] + V(-.05, .06, .04), J['ce'] + V(.05, -.02, .02)], [J['ce'] + V(-.06, -.20, .04), J['ce'] + V(.10, -.22, .02)], [J['ce'] + V(-.04, -.52, .04), J['ce'] + V(.16, -.50, .02)]], 'vinho', 7, 4)
        rosto(B, J, .335, lambda b: (b.novo('cabelo'), curto(b, 3, comp=.14)), dict(nariz=.45, corcova=.5, testa=.9, cenho=.35, queixo=.6, velho=.35), dict(cenho=.2)); 
        C_ = J['cab'] + J['Rc'] @ (SK + V(-.02, .40, 0)) * .335; R1 = e2
        ramo(B, [e2 - h2 * .10, e2 + h2 * .12, e2 + h2 * .30 + V(.04, 0, 0)], 7, .085, .30, 'verde', 'sarda', 'mel', .008, 3); H_ = B.onde(C_)
    H_ = H_ + V(-.004, .034, .06); B.novo('ouro')   # (the crown, over his head and on it)
    for i in range(22):
        a = 2 * pi * i / 22; p = H_ + V(cos(a) * .066, sin(a) * .017, sin(a) * -.05 + .02); d = V(-sin(a), .25, 0) * (1 if cos(a) > 0 else -1)
        B.fio([p, p + V(cos(a) * .013, .012, 0) + d * .006, p + V(cos(a) * .024, .026, 0) + d * .006], [.004, .0085, .001], .001, .4, (0, 0, 1))
    B.fio([H_ + V(cos(a) * .066, sin(a) * .017, sin(a) * -.05 + .02) for a in np.linspace(0, 2 * pi, 41)], .0045, .001); B.novo('ouro')   # (the car's rail)
    B.fio(_curva3([(.255, .385, 0), (.42, .345, .10), (.60, .385, 0)], 21), .012, .002); B.novo('vinho')
    pano(B, [[(.262, .38, 0), (.42, .335, .09), (.592, .38, 0)], [(.27, .2, 0), (.42, .15, .09), (.58, .2, 0)], [(.29, .0, 0), (.42, -.05, .09), (.57, .0, 0)]], 9, seed=3, bainha=0, fundo=.3)
    B.novo('ouro'); O_ = V(.408, .190, .135)
    for s_ in (1, -1):
        for i in range(11):
            a = rad(-80 + 15 * i); p = O_ + V(s_ * cos(a) * .070, sin(a) * .082, 0); d = V(-s_ * sin(a), cos(a), 0); u = V(s_ * cos(a), sin(a), 0)
            [B.fio([p, p + d * .014 + u * k_ * .010, p + d * .030 + u * k_ * .014], [.003, .0085, .001], .001, .4, (0, 0, 1)) for k_ in (1, -1)]
    B.elip(O_, (.026, .026, .014)); B.anel(O_, .036, .004, (0, 0, 1), .001)
    assenta(F, B, z0=.007, alto=.022, sombra=.55)
    B = Barro()
    for i in range(46):
        x, y = g.uniform(.03, .77), g.uniform(.45, .88)
        if hypot(x - .44, y - .69) < .115 or hypot(x - .27, y - .74) < .09: continue
        B.novo(('rosa', 'coral', 'palha')[i % 3]); B.elip((x, y, 0), (.0105, .0068, .004), rz(g.uniform(0, 180)) @ rx(g.uniform(-40, 40)))
    assenta(F, B, z0=.012, alto=.005, sombra=.3)
    for x, yaw, sd, vx in ((.175, 116, 3, 1), (.640, 64, 5, -1)):
        B = Barro(); cavalo3(B, .300, (x, -.030, .1), rz(4 * vx) @ ry(yaw), 'branco', 'cinza', sd, 'canter', .22, -.12, 'sarda', 'ouro', (vx * .75, .45, 0), .36, 0); assenta(F, B, z0=.012, alto=.020, sombra=.6)
    return fecha(F, foco=(.42, .58), r=.66)


def legionario_():
    F = campo('#6a8096', '#0f1722', (.30, .70), .58, 211); B = Barro(); g = np.random.default_rng(8); B.novo('chumbo')
    for i in range(9): x = .30 + .075 * i; B.fio([(x + .05, .20, -.01), (x - .035 + .01 * (i % 3), .90, -.01)], .0045); B.fio([(x - .030 + .01 * (i % 3), .86, -.01), (x - .037 + .01 * (i % 3), .93, -.01)], [.010, .001], .001, .4, (0, 0, 1))
    assenta(F, B, z0=.001, alto=.004, veu=.40, cor_veu='#3a4a5c', sombra=.2)
    for i, (x, y, e) in enumerate(((.755, .60, .165), (.655, .545, .195))):   # (those who stand by him)
        B = Barro()
        with B.em((x, y, 0), giro(168, 0, 0), e): B.novo('mel'); cranio(B, nariz=.2, cenho=.5); elmo_guerra(B, 'chumbo', 'mel')
        B.novo('chumbo'); B.elip((x + .02, y - .20, -.03), (.12, .13, .06)); escudo_longo(B, (x - .035, y - .315, .06), .24, .46, rz(3) @ ry(-10), 'vinho', 'mel')
        assenta(F, B, z0=.003 + .002 * i, alto=.013, veu=.36 - .14 * i, cor_veu='#26323f', sombra=.55)
    B = Barro(); s = .98
    with B.em((.300, -1.030, 0), None, s):
        J = pose((0, .95, 0), olha=112, olha_q=112, inclina=0, curva=6, mao_d=(-.32, 1.14, .24), cot_d=(-1, -.8, 0), mao_e=(.24, 1.0, .3), cot_e=(1, -.4, 0), olha_c=140, sobe=-4, tomba=2, ombro=1.16); pe, c, q = J['pe'], J['c'], J['q']
        B.novo('pele'); [braco(B, J, l, 1.24) for l in 'de']; couraca(B, J, 'ferro', 'sarda', 1.08)
        for l in '':   # (the plates over the shoulders)
            o, k_ = J['o' + l], J['c' + l]; E = _quadro(o, k_, V(0, .2, 1)); E = np.stack([E[:, 1], -E[:, 0], E[:, 2]], 1); B.novo('ferro'); B.elip(o + (k_ - o) * .15, (.095, .16, .095), E, .02)
            for i in range(5):
                f_ = -.20 + .145 * i; r_ = roda(o + (k_ - o) * f_ + V(0, .02 - .004 * i, 0), E, .100 + .004 * i, .100 + .006 * i, 122, 13); B.fio(r_, .031, .002, .45, E[:, 1])
                [B.elip(p_ + un(p_ - o) * .012, np.ones(3) * .0065) for p_ in (r_[4], r_[8])]
        o, k_ = J['od'], J['cd']; E = _quadro(o, k_, V(0, .2, 1)); E = np.stack([E[:, 1], -E[:, 0], E[:, 2]], 1); B.novo('ferro'); B.elip(o + V(.01, .02, 0), (.135, .10, .125), E, .02)
        B.novo('vinho'); pano(B, [roda(o + (k_ - o) * f_, E, r_, r_, 150, 15) for f_, r_ in ((-.02, .112), (.30, .128), (.62, .150))], 7, seed=4, fundo=.4, quina=.15)
        capa(B, [[pe + V(-.13, .06, .10), pe + V(-.14, .0, .12)], [pe + V(-.02, .02, .17), pe + V(-.04, -.07, .19)], [pe + V(.13, .06, .10), pe + V(.13, .0, .12)]], 'vinho', 4, 6, bainha=0)
        capa(B, [[pe + V(-.12, .05, .08), pe + V(-.02, .02, -.02)], [J['od'] + V(-.06, .075, .10), J['od'] + V(-.10, .07, -.06)], [J['od'] + V(-.10, -.12, .15),
            J['od'] + V(-.24, -.10, .0)], [J['od'] + V(-.12, -.42, .16), J['od'] + V(-.32, -.42, .0)]], 'vinho', 9, 8)
        B.novo('pele'); h_ = un(V(.02, 1, .02)); e1 = mao(B, J['md'], J['md'] - J['cd'], (.2, 0, 1), 'punho', h_, .015, 1.2); B.novo('sarda'); B.fio([e1 - h_ * .4, e1 + h_ * .66], .015)
        B.novo('ferro'); B.fio([e1 + h_ * .62, e1 + h_ * .70, e1 + h_ * 1.1], [.024, .010, .008])
        cr = dict(nariz=.35, corcova=1.15, testa=1., cenho=1., queixo=.9, magro=0., velho=.3, labio=.7); rosto(B, J, .365, lambda b: elmo_guerra(b, 'ferro', 'bronze'), cr, dict(cenho=1., aberto=.62, mira=-.2, baixa=.05), 'escuro2')
        with B.em(J['cab'], J['Rc'], .365):
            B.novo('bronze'); B.elip(SK + V(-.03, .43, 0), (.05, .05, .05))
            [B.fio([na_cabeca(SK + V(cos(a) * .3, .4, sin(a) * .3), .165), na_cabeca(SK + V(-.02, .42, 0), .17)], .016, .004) for a in (.0, 1.57, 3.14, -1.57)]; Q = B.onde(V(.20, -.26, .16))
    assenta(F, B, z0=.007, alto=.027, sombra=.65); barba_feita(F, Q, (.085, .062), '#7a6058', .34); noite(F, -.10, .74, '#0a121e', .74); B = Barro()
    E_ = rz(-5) @ ry(20); C_ = V(.475, .100, .1); escudo_longo(B, C_, .420, .560, E_, 'vinho', 'bronze', k=1.); B.novo('vinho'); B.caixa(C_ + E_ @ V(.0, 0, -.012), (.200, .270, .012), E_)
    B.caixa(C_ + E_ @ V(.0, 0, .020), (.150, .270, .012), E_); B.novo('vinho'); [B.elip(C_ + E_ @ V(x, y, z), (r, r * 1.2, .03), None, .01, 1) for x, y, z, r in ()]
    P0 = C_ + E_ @ V(.11, .19, .12); d = un(V(.62, .62, .5)); B.novo('sarda'); B.fio([P0, P0 + d * .34], .0060)   # (an arrow, that came no farther)
    for t in (0, 1, 2):
        u = rz(120 * t) @ un(V(-d[1], d[0], 0)); B.novo('pele')
        [B.fio([P0 + d * (.24 + .012 * i), P0 + d * (.265 + .012 * i) + un(V(-d[1], d[0], .1)) * (.020 if t else -.020)], [.006, .003], .001, .4, (0, 0, 1)) for i in range(7)] if t < 2 else None
    assenta(F, B, z0=.016, alto=.022, sombra=.6); B = Barro(); B.novo('neve')
    [B.fio([(x, y, 0), (x - .012, y - .055, 0)], [.0002, .0013], .0005) for x, y in zip(g.uniform(0, .84, 34), g.uniform(.1, .95, 34))]; assenta(F, B, z0=.017, alto=.002, sombra=0, alfa=5.)
    return fecha(F, foco=(.30, .60), r=.62)


def aquila():
    F = campo('#a83a24', '#230812', (.40, .52), .62, 221); d = np.hypot(F.X - .40, F.Y - .575); a = np.clip((.262 - d) * F.px / 1.6, 0, 1)[..., None]
    c = lin(hexa('#ffe9b0')) + (lin(hexa('#f2a040')) - lin(hexa('#ffe9b0'))) * np.clip((.70 - F.Y) / .42, 0, 1)[..., None]; F.c = (F.c * (1 - a) + c * a).astype(np.float32)
    clareia(F, .40, .57, .42, '#ff9a40', .34, m=(d > .262)); F.z = np.where(d < .262, .002, F.z).astype(np.float32); g = np.random.default_rng(5)
    for q, (n, y, e, veu) in enumerate(((13, .185, .20, .55), (7, .075, .33, .22))):   # (the legion, in two ranks, and its forest of spears)
        B = Barro(); B.novo('mel')
        for i in range(n):
            x = -.02 + .84 * (i + .5) / n; B.fio([(x + .02, y - .1, -.03), (x + .055 + .012 * (i % 2), y + (.32, .42)[q] + g.normal(0, .015), -.03)], .0036 + .0018 * q)
            X_ = V(x + .055 + .012 * (i % 2), y + (.32, .42)[q], -.03); B.fio([X_, X_ + V(.0015, .045, 0)], [.0095, .001], .001, .4, (0, 0, 1)) if 0 else None
            with B.em((x, y, 0), giro(24 if i % 2 else 34, 8), e * .40):
                B.novo('mel'); cranio(B, orelha=False); elmo_guerra(B, 'bronze' if q else 'mel', 'ouro' if q else 'mel', faces='perto'); B.novo('vinho' if q else 'mel')
                B.fio(_curva3([(.40, .52, 0), (.10, .74, 0), (-.30, .64, 0), (-.54, .30, 0)], 13), [.05, .12, .05], .01, .5, (0, 0, 1), sulco=.4); B.novo('mel')
            B.elip((x - .01, y - .085, -.02), (.052 * e / .3, .060, .03))
        assenta(F, B, z0=.003 + .003 * q, alto=.010 + .004 * q, veu=veu, cor_veu='#4a1418', sombra=.45)
    B = Barro(); X = .40; B.novo('sarda'); B.fio([(X, -.05, 0), (X, .335, 0)], .0135); B.novo('ouro'); [B.anel((X, y, 0), .0155, .006, (0, 1, 0)) for y in (.10, .235, .26)]
    B.torno((X, .285, 0), (0, 1, 0), [(0, .020), (.012, .045), (.02, .048), (.03, .030), (.045, .050), (.052, .052), (.058, .050)], .003)
    y = .352; [B.fio(_curva3([V(X, y, .02), V(X + s_ * .045, y + .012, .02), V(X + s_ * .085, y + .002, .02), V(X + s_ * .125, y + .016, .02)], 11), [.020, .022, .014, .002], .003) for s_ in (1, -1)]   # (the bolt it stands on)
    with B.em((X, .473, .02), None, .468):
        for s_ in (1, -1):
            with B.em((0, 0, 0), np.diag([s_, 1., 1.]), 1.): B.novo('ouro'); asa(B, (.085, .13, -.02), (.30, .40, -.02), (.50, .70, -.02), (rad(-84), rad(68)), (.36, .46, .44), (8, 9), s=1, larg=1.05, curva_=-.10)
        B.novo('ouro')
        for i in range(9):
            a = rad(-90 + 9 * (i - 4)); dd = V(cos(a), sin(a), 0); o = V(.012 * (i - 4), -.12, -.03 + .012 * (4 - abs(i - 4)))
            B.fio([o, o + dd * .14, o + dd * .25], [.024, .036, .026], .002, .3, (0, 0, 1)); B.fio([o + V(0, 0, .02), o + dd * .23 + V(0, 0, .012)], [.007, .003], .002)
        B.elip((0, .02, 0), (.120, .195, .110), None, .03); B.cap((0, .15, .01), (.020, .285, .03), .080, .058, .05)
        plumas(B, V(0, .02, 0), (.128, .200, .116), np.eye(3), (0, -1, 0), 150, .085, .030, 3); plumas(B, V(.008, .215, .02), (.082, .105, .078), rz(-6), (0, -1, 0), 70, .065, .022, 4)
        for s_ in (1, -1):
            B.elip((.060 * s_, -.115, .06), (.050, .080, .050), rz(8 * s_), .02); plumas(B, V(.060 * s_, -.115, .06), (.054, .084, .054), rz(8 * s_), (0, -1, 0), 36, .06, .022, 5); B.cap((.058 * s_, -.18, .07), (.056 * s_, -.238, .07), .017, .015, .01)
            for j in (-1, 0, 1): o = V(.056 * s_, -.240, .08); B.fio(_curva3([o, o + V(.026 * j, .004, .04), o + V(.036 * j, -.032, .045)], 7), [.014, .013, .004], .004)
        with B.em((.030, .335, .03), rz(8), 1.18):   # (the head, that looks to the enemy)
            B.elip((0, 0, 0), (.070, .060, .055), None, .02); B.elip((.038, .008, 0), (.044, .040, .040), None, .02); [B.cap((.070, .030, .026 * z), (-.005, .036, .046 * z), .011, .012, .008) for z in (1, -1)]
            for i in range(12): a = 1.9 + 2.9 * i / 11; o = V(-.018, 0, 0) + V(cos(a), sin(a), 0) * .042 + V(0, 0, .038); B.fio([o, o + V(-.055, -.055 + .02 * sin(a), -.004)], [.012, .014, .005], .003, .5, (0, 0, 1))
            B.novo('mel'); B.fio(_curva3([(.058, .010, 0), (.100, .016, 0), (.134, -.004, 0), (.142, -.042, 0), (.134, -.062, 0)], 11), [.031, .029, .022, .011, .003], .004, .8, (0, 0, 1))
            B.fio(_curva3([(.056, -.020, 0), (.092, -.036, 0), (.112, -.050, 0)], 6), [.017, .012, .004], .003, .8, (0, 0, 1))
            B.novo('escuro'); B.elip((.043, .010, .040), (.015, .014, .010))
    assenta(F, B, z0=.009, alto=.024, sombra=.7); return fecha(F, foco=(.40, .58), r=.62)


def remo():
    F = campo('#7fb0b4', '#1f4a5a', (.42, .66), .62, 231, .05); clareia(F, .30, .40, .30, '#ffe8b0', .45); B = Barro(); g = np.random.default_rng(4); B.novo('grama')
    B.fio(_curva3([(-.05, .28, 0), (.16, .36, 0), (.40, .30, 0), (.62, .37, 0), (.86, .33, 0)], 21), [.08, .10, .08, .10, .08], .03, .4, (0, 0, 1)); B.novo('folha')
    [B.elip((x, .385 + .05 * sin(x * 9) + .01, .01), (.022, .036, .02)) for x in (.03, .075, .74, .78)]; B.fio([(-.05, .16, .01), (.85, .16, .01)], .12, .02, .3, (0, 0, 1)); assenta(F, B, z0=.002, alto=.008, veu=.32, cor_veu='#5a9498', sombra=.25)
    B = Barro(); s = .38   # (the brother, who does not laugh)
    with B.em((.690, .085, -.1), None, s):
        J = pose((0, .95, 0), olha=128, olha_q=120, mao_d=(.12, 1.26, .24), cot_d=(-1, -.8, .2), mao_e=(-.14, 1.22, .28), cot_e=(1, -.9, .1), olha_c=164, sobe=4, ombro=1.1); B.novo('pele')
        [perna(B, J, l, 1.1) for l in 'de']; tunica(B, J, 'folha', .42, (.20, .25), 13, 4, 1.06, manga=.4, cinto='sarda'); B.novo('pele'); [braco(B, J, l, 1.15) for l in 'de']
        [mao(B, J['m' + l], J['m' + l] - J['c' + l], (0, .3, -1), 'cuia', e=1.) for l in 'de']
        rosto(B, J, .35, lambda b: (b.novo('cabelo'), cachos(b, .064, .026, 160, 4), b.novo('cabelo'), barba(b, .5, 5, 120, .032, .026)), dict(nariz=.1, testa=.9, cenho=.9), dict(cenho=.9))
    assenta(F, B, z0=.004, alto=.015, veu=.16, cor_veu='#4a8088', sombra=.5); B = Barro()
    for k, (y, h) in enumerate(((.030, .058), (.122, .050), (.202, .040))):   # (the wall, knee high)
        x = -.06 + .05 * (k % 2)
        while x < .86: w = g.uniform(.070, .125); B.novo(('pedra2', 'pedra3', 'sarda2')[int(g.integers(3))]); B.caixa((x + w / 2, y, .02 + .006 * k + g.normal(0, .004)), (w / 2 - .003, h * .90, .035), rz(g.normal(0, 1.6)), .002, .011); x += w
    assenta(F, B, z0=.006, alto=.013, sombra=.55); B = Barro(); s = .52
    with B.em((.345, -.110, .1), None, s):
        J = pose((0, 1.06, 0), olha=52, olha_q=34, inclina=-9, curva=4, mao_d=(-.46, 1.62, .15), cot_d=(-1, -.2, 0), mao_e=(.52, 1.30, .16), cot_e=(.2, -1, .1), pe_e=(.40, .70, .16),
            joe_e=(.6, 1, .1), pe_d=(-.50, .52, -.08), joe_d=(.5, -1, .2), olha_c=36, sobe=-3, tomba=-3, ombro=1.02)
        pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(-.14, .04, -.02), pe + V(.02, .04, -.06)], [c + V(-.44, .12, -.12), c + V(-.26, -.12, -.08)], [c + V(-.76, .06, -.12), c + V(-.56, -.36, -.08)], [c + V(-1.02, .12, -.10), c + V(-.86, -.40, -.06)]], 'coral', 13, 5, onda=.08)
        B.novo('pele'); [perna(B, J, l, 1.08) for l in 'de']; [braco(B, J, l, 1.08) for l in 'de']; mao(B, J['md'], J['md'] - J['cd'], (.2, 0, 1), 'aberta', e=1.12); mao(B, J['me'], J['me'] - J['ce'], (-.2, 0, 1), 'aberta', e=1.12)
        tunica(B, J, 'branco', .36, (.21, .26), 13, 6, 1.02, manga=.38, cinto='sarda', sopro=(-.05, .04, 0)); B.novo('ouro'); B.elip(pe + V(.05, -.03, .17), (.030, .030, .018))
        rosto(B, J, .335, lambda b: (b.novo('escuro2'), cachos(b, .068, .027, 160, 9)), dict(nariz=-.1, cheio=.5, sorri=1.7, boca=.5, testa=.3, queixo=.3), dict(baixa=.35, aberto=.85), 'escuro2')
        for l in 'de': a, b = J['t' + l], J['j' + l]; B.novo('sarda'); [B.anel(a + (b - a) * f_, .042 + .030 * f_, .007, b - a, .002) for f_ in (.10, .22, .34)]
    assenta(F, B, z0=.011, alto=.025, sombra=.6); return fecha(F, foco=(.38, .56), r=.68)


def venus():
    F = campo('#2f8c90', '#07222f', (.44, .62), .62, 241, .05); clareia(F, .45, .68, .30, '#ffe0d0', .45); B = Barro(); C = V(.415, .185, -.03); n = 19   # (the shell behind her, like a niche)
    for i in range(n):
        a = pi * (-.03 + 1.06 * i / (n - 1)); d = V(cos(a) * .365, sin(a) * .640, 0); B.novo('concha' if i % 2 else 'pele')
        B.fio(_curva3([C + d * .06, C + d * .55 + V(0, 0, .040), C + d * .93 + V(0, 0, .022), C + d * 1.015 + V(0, 0, -.012)], 15), [.008, .040, .066, .050], .002, .40, (0, 0, 1))
    B.novo('mel'); K_ = [C + V(cos(a_) * .365, sin(a_) * .640, 0) * (1.035 + .022 * abs(sin(a_ * 9 / 1.06 + .28))) for a_ in np.linspace(-.03 * pi, 1.03 * pi, 181)]; B.fio(K_, .0075, .002)
    assenta(F, B, z0=.003, alto=.016, veu=.10, cor_veu='#5a4a5a', sombra=.6); B = Barro(); onda(B, -.05, .85, .150, .090, 6, 'turquesa', 'pele', 0, 5, 1); assenta(F, B, z0=.005, alto=.010, veu=.10, cor_veu='#1c5a66', sombra=.4); B = Barro(); s = .625
    with B.em((.420, -.330, 0), None, s):
        J = pose((.03, .95, 0), olha=118, olha_q=104, inclina=-5, mao_d=(-.40, 1.42, .20), cot_d=(-.4, -1, .1), mao_e=(.42, 1.14, .16), cot_e=(1, -.7, 0), olha_c=164, sobe=0, tomba=7, ombro=.90); pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(.06, .04, -.10), pe + V(.20, .0, -.05)], [c + V(.20, .06, -.14), c + V(.30, -.14, -.05)], [J['me'] + V(.08, .16, -.10), J['me'] + V(.02, -.02, -.02)],
            [J['me'] + V(.24, -.02, -.10), J['me'] + V(.06, -.26, -.02)], [J['me'] + V(.36, -.40, -.10), J['me'] + V(.10, -.60, -.02)]], 'purpura', 13, 4, onda=.12)
        B.novo('pele'); [braco(B, J, l, .88) for l in 'de']; mao(B, J['me'], J['me'] - J['ce'], (-.2, -.2, 1), 'cuia', e=1.0); mao(B, J['md'], V(-.8, .5, .1), (0, 1, .3), 'aponta', e=1.0)
        tunica(B, J, 'pano', .88, (.24, .30), 23, 8, .93, fem=True, manga=.42, cinto='ouro', sopro=(.16, .02, .0), pernas='d')
        capa(B, [[q + V(-.24, .14, .14), q + V(-.10, .02, .24)], [q + V(.0, .10, .26), q + V(.02, -.10, .27)], [q + V(.22, .20, .16), q + V(.24, -.04, .18)], [J['me'] + V(-.04, .06, .0), J['me'] + V(.02, -.08, .02)]], 'purpura', 9, 7, bainha=0)
        rosto(B, J, .335, lambda b: (b.novo('mel'), coque(b, 5, solto=0, no=(-.44, -.02)), [mecha(b, q_, .060, .05, i, .6, .006, V(0, 0, 1), .07, -1, 19, i, vezes=1.3) for i,
            q_ in enumerate(([(-.30, -.16, .10), (-.42, -.40, .12), (-.60, -.62, .10), (-.74, -.92, .08)],
            [(-.26, -.20, .16), (-.30, -.46, .20), (-.44, -.70, .20), (-.46, -1.02, .16)]))], bandos(b, 'mel', .054, 2), tiara(b, 'ouro', .20, .10)), dict(fem=True, sorri=.6),
                dict(mira=.1, baixa=.12)); D = B.onde(J['md']); L_ = B.onde(J['cab'] + J['Rc'] @ V(-.02, -.11, .36) * .335)
        B.novo('pele'); B.elip(J['cab'] + J['Rc'] @ V(-.02, -.14, .355) * .335, np.ones(3) * .016)
    with B.em(D + V(-.075, .100, .06), rz(-6), .30): pomba(B, True, 'pano')
    for x, y, e, v, a in ((.690, .770, .125, True, 12), (.150, .235, .105, False, 16)):
        with B.em((x, y, .05), rz(a), e): pomba(B, v)
    for i, (x, y, r) in enumerate(((.080, .070, .050), (.195, .045, .042), (.700, .085, .052), (.770, .170, .036), (.590, .045, .042), (.030, .165, .034))):
        rosa(B, (x, y, .22), r, rx(-24 + 8 * (i % 3)) @ ry(14 * (-1) ** i), ('rosa', 'coral')[i % 2], i); B.novo('folha')
        [B.fio(_curva3([(x, y, .20), (x + cos(a) * r, y + sin(a) * r, .215), (x + cos(a) * r * 1.7, y + sin(a) * r * 1.7, .20)], 7), [.004, r * .30, .001], .002, .35, (0, 0, 1)) for a in (.5 + i, 2.6 + i)]
    assenta(F, B, z0=.008, alto=.026, sombra=.6); return fecha(F, foco=(.42, .58), r=.66)


def idos():
    F = campo('#c86a48', '#2a0f20', (.62, .62), .60, 251); B = Barro(); g = np.random.default_rng(3); [coluna(B, x, .40, .95, .038, 'mel', -.04) for x in (.07, .235, .72)]
    B.novo('mel'); B.fio([(-.05, .405, 0), (.85, .405, 0)], .014); assenta(F, B, z0=.001, alto=.009, veu=.42, cor_veu='#5a2430', sombra=.4); B = Barro(); N = 6; T_ = [.395 - .079 * i for i in range(N + 1)]   # (the steps, that come down to us)
    B.novo('leite')
    for i in range(N): B.caixa((.40, (T_[i] + T_[i + 1]) / 2, .03 + .055 * i), (.50, .037, .03), None, .001, .006); B.fio([(-.1, T_[i] - .006, .062 + .055 * i), (.9, T_[i] - .006, .062 + .055 * i)], .0065, .003)
    assenta(F, B, dict(leite=('#c9a79a', '#5e3a44', .5, 0, .2)), z0=.004, alto=.014, sombra=.3); sombra_ = np.zeros_like(F.X)   # (the shadows of men who are not there)
    def vulto(x0, topo, lg, dx, braco_=0.):
        """A man's shadow thrown up the steps from below: his feet out of the picture, his head at (x0 + dx, topo)."""
        degrau = np.floor((.395 - F.Y) / .079); y = F.Y - .0; v = np.clip((y + .02) / (topo + .02), 0, 2); X_ = F.X - x0 - dx * v - .010 * (degrau % 2) * lg / .05
        w = np.interp(v, [0, .30, .55, .72, .775, .80, .835, .90, .97, 1.0], [.62, .74, .80, .95, .70, .26, .34, .46, .32, 0]) * lg
        m = suave(w, w - .006, np.abs(X_)) * (v < 1)
        if braco_:
            a = V(x0 + dx * .70 + lg * .7 * braco_, topo * .70, 0); b = V(x0 + dx * .8 + lg * 2.5 * braco_, topo * .82, 0); d = b - a
            t = np.clip(((F.X - a[0]) * d[0] + (F.Y - a[1]) * d[1]) / (d @ d), 0, 1); m = np.maximum(m, suave(lg * .22, lg * .22 - .006, np.hypot(F.X - a[0] - d[0] * t, F.Y - a[1] - d[1] * t)))
        return m * (F.Y < .400)
    for p in ((.06, .385, .062, .05, .8), (.175, .330, .058, .05, 0), (.300, .380, .056, .02, 0), (.700, .345, .060, -.03, -.9), (.795, .392, .055, -.05, 0), (.430, .200, .060, .00, 0)): sombra_ = np.maximum(sombra_, vulto(*p))
    tinge(F, sombra_, '#170711', .80); clareia(F, .62, .60, .26, '#ffc88a', .30, m=(F.Y > .41)); B = Barro(); s = .520
    with B.em((.500, -.105, 0), None, s):   # (the man, who comes down and has heard something)
        J = pose((0, .95, 0), olha=68, olha_q=76, inclina=0, mao_d=(-.20, 1.10, .34), cot_d=(-1, -.6, 0), mao_e=(.36, .90, .16), cot_e=(1, -.5, 0), olha_c=158, sobe=2, tomba=3, ombro=1.06, pe_d=(-.14, .02, .20), pe_e=(.14, .14, .0))
        pe, c, q = J['pe'], J['c'], J['q']
        B.novo('pele'); [braco(B, J, l, 1.0) for l in 'de']; mao(B, J['me'], J['me'] - J['ce'], (-.2, 0, 1), 'aberta', e=1.1); _pe(B, J['td'], un(V(-.2, -.35, 1)), V(0, 1, 0), 1.); tunica(B, J, 'leite', .84, (.23, .29), 19, 5, 1.04, manga=.62, cinto=None)
        capa(B, [[pe + V(.08, .07, .08), pe + V(.24, .06, .0), pe + V(.30, .02, -.08)], [c + V(.16, .0, .12), c + V(.32, -.04, .04), c + V(.40, -.08, -.08)], [q + V(.22, .0, .12),
            q + V(.36, -.04, .04), q + V(.46, -.06, -.08)], [q + V(.22, -.85, .14), q + V(.38, -.86, .04), q + V(.52, -.84, -.06)]], 'branco', 13, 3)
        capa(B, [[pe + V(.05, .08, .12), pe + V(.24, .06, .04)], [c + V(-.02, .02, .22), c + V(.20, -.18, .20)], [c + V(-.26, -.12, .20), c + V(-.04, -.38, .27)], [q + V(-.32, .04, .16), q + V(-.16, -.20, .22)]], 'branco', 15, 5, bainha=0, solta=0)
        capa(B, [[c + V(-.28, -.18, .18), c + V(-.06, -.34, .262), c + V(.20, -.18, .20)], [q + V(-.32, .08, .18), q + V(-.10, -.04, .29), q + V(.22, .08, .20)],
            [q + V(-.30, -.20, .22), q + V(.0, -.26, .30), q + V(.26, -.16, .18)], [q + V(-.32, -.66, .24), q + V(-.02, -.62, .30), q + V(.28, -.54, .18)]], 'branco', 17, 7, bainha=0)
        # the tail of the toga, that goes on down the stairs after him
        for k, (mt, dz, w0) in enumerate((('branco', 0, 0),)):
            L = []
            for i in range(4): y = .02 - .145 * i; L += [[V(.20 + .10 * i, y + .02, .22 + .12 * i), V(.42 + .13 * i, y + .05, .10 + .12 * i)], [V(.22 + .12 * i, y - .085, .25 + .12 * i), V(.46 + .15 * i, y - .06, .13 + .12 * i)]]
            capa(B, L, mt, 11, 9, bainha=0, onda=.02); B.novo('ouro'); B.fio(_curva3([p_[0] + V(-.005, 0, .02) for p_ in L], 41), .013, .003)
        B.novo('ouro'); B.fio(_curva3([pe + V(.02, .075, .15), c + V(-.05, .02, .245), c + V(-.27, -.13, .235), q + V(-.33, .04, .20)], 31), .012, .003); B.novo('pele'); mao(B, J['md'], J['md'] - J['cd'], (.4, -.2, -1), 'cuia', e=1.12)
        rosto(B, J, .335, lambda b: (b.novo('cinza'), curto(b, 6, comp=.12, r=.030, n=200), louro(b, 'ouro', .15, 13, 3)), dict(nariz=.45, corcova=.55, testa=.9, magro=0., velho=.75, queixo=.5, cenho=.5), dict(cenho=.5, mira=.2), 'cinza')
    assenta(F, B, z0=.009, alto=.027, sombra=.65); return fecha(F, foco=(.52, .56), r=.62)


def fauno():
    F = campo('#4f8a72', '#071a1c', (.62, .66), .60, 261, .04); clareia(F, .64, .68, .22, '#f0ffd0', .55); B = Barro(); g = np.random.default_rng(5); B.novo('casca')   # (the wood by moonlight)
    for x, r, dx in ((.03, .040, .02), (.16, .022, -.01), (.40, .018, .01), (.77, .046, -.03), (.60, .015, .015)):
        B.fio(_curva3([(x, -.05, 0), (x + dx, .4, 0), (x - dx, .95, 0)], 21), [r * 1.3, r, r * .9], .004)
        [B.fio(_curva3([(x + dx * .5 + r * f, .02 + .1 * k, r), (x + dx + r * f * .9, .3 + .1 * k, r), (x + r * f * .8, .55 + .1 * k, r)], 9), .0035, .003, neg=1) for k, f in ((0, -.5), (1, .1), (2, .55), (3, -.2))]
    for i in range(46): x, y = g.uniform(-.02, .82), g.uniform(.66, .92); a = g.uniform(0, 6.3); (abs(x - .64) > .15 or y > .83) and folhinha(B, (x, y, .02), g.uniform(.05, .08), a, 'folha')
    assenta(F, B, z0=.002, alto=.010, veu=.42, cor_veu='#12363a', sombra=.35); B = Barro(); B.novo('casca')   # (the fallen trunk he sits on)
    B.fio(_curva3([(-.06, .10, 0), (.30, .155, 0), (.88, .115, 0)], 21), [.105, .098, .11], .01)
    [B.fio(_curva3([(-.06, .03 + .024 * i, .09), (.25 + .05 * (i % 3), .075 + .026 * i, .10), (.55, .07 + .027 * i, .10), (.88, .03 + .026 * i, .09)], 21), .0048, .004, neg=1) for i in range(7)]
    B.novo('grama'); [B.elip((x, .232 + .010 * sin(x * 13), .03), (.050, .020, .05), None, .02) for x in (.02, .09, .60, .69, .78)]; assenta(F, B, z0=.004, alto=.016, sombra=.5); B = Barro(); s = .60
    with B.em((.335, -.050, .1), None, s):
        J = pose((0, .50, 0), olha=58, olha_q=52, inclina=-3, curva=8, mao_d=(.12, 1.115, .36), cot_d=(-1, -.8, .1), mao_e=(.33, 1.075, .20), cot_e=(1, -1, 0), pe_d=(-.05, .02, .40),
            joe_d=(-.35, .6, 1), pe_e=(.56, .16, .10), joe_e=(.6, 1, .5), olha_c=30, sobe=-4, tomba=-3, ombro=1.0)
        pe, c, q = J['pe'], J['c'], J['q']
        for l in 'ed':   # (the goat's legs, shaggy, on their cloven hoofs)
            h, k, t = J['h' + l], J['j' + l], J['t' + l]; B.novo('sarda'); B.cap(h, k, .125, .085, .04); B.cap(k, t, .078, .040, .03); g2 = np.random.default_rng(7)
            for a_, b_, r0, r1, m in ((h, k, .125, .088, 9), (k, t, .080, .042, 11)):
                E = _quadro(a_, b_, V(0, .3, 1)); d = un(b_ - a_)
                for i in range(-1, m):
                    for j in range(7):
                        w = -1.5 + 3. * j / 6 + .2 * (i % 2); n_ = un(E[:, 1] * cos(w) + E[:, 2] * sin(w)); f = (i + .3) / m; o = a_ + (b_ - a_) * f + n_ * (r0 + (r1 - r0) * f)
                        (n_[2] > -.3) and mecha(B, [o, o + d * .05 + n_ * .016 - V(0, .008, 0), o + d * .09 + n_ * .018 - V(0, .028, 0)], .027, .02, 0, .6, .006, n_, 0, 1, 7, 0)
            for i in range(70):   # (the knee too)
                n_ = un(g2.normal(0, 1, 3) + V(0, .35, 1.0)); o = k + n_ * .094; d = un(V(0, -1, 0) + n_ * n_[1]); mecha(B, [o, o + d * .05 + n_ * .014, o + d * .09 + n_ * .010], .027, .02, 0, .6, .006, n_, 0, 1, 7, 0)
            B.novo('escuro2'); f_ = un(V((t - k)[0] * .3 + .25, -.35, .7)); [B.fio([t - V(0, .01, 0), t + f_ * .05 + V(.016 * s_, -.02, 0), t + f_ * .10 + V(.020 * s_, -.05, 0)], [.034, .032, .022], .004) for s_ in (1, -1)]
        B.novo('pele'); [braco(B, J, l, 1.0) for l in 'ed']; tunica(B, J, 'mel', .20, (.22, .27), 13, 4, 1.02, manga=.42, cinto='sarda', broche='ouro')
        capa(B, [[pe + V(-.18, .04, .06), pe + V(-.04, -.02, .16)], [c + V(-.27, -.06, .12), c + V(-.02, -.14, .23)], [q + V(-.24, .20, .14), q + V(.10, .16, .22)]], 'grama', 9, 4)
        rosto(B, J, .36, lambda b: (b.novo('cabelo'), cachos(b, .074, .028, 150, 4), b.novo('cabelo'), barba(b, .55, 5, 110, .032, .030, bigode=0)), dict(nariz=-.7, cheio=1.4, sorri=.7, queixo=.6, testa=.5), dict(baixa=.35, aberto=.8), 'cabelo')
        at = lambda *v: J['cab'] + J['Rc'] @ V(*v) * .36
        with B.em(J['cab'], J['Rc'], .36):
            for s_ in (1, -1):
                H = _curva3([(.16, .42, .17 * s_), (.12, .60, .22 * s_), (-.06, .72, .25 * s_), (-.22, .66, .27 * s_)], 19); B.novo('mel'); B.fio(H, np.linspace(.072, .012, 19), .01)
                TT = np.gradient(H, axis=0); [B.anel(H[i], .074 - .0034 * i, .010, TT[i], .006) for i in range(1, 16, 2)]
                B.novo('pele'); B.fio(_curva3([(-.06, .06, .32 * s_), (-.20, .12, .44 * s_), (-.40, .10, .52 * s_)], 9), [.05, .075, .008], .02, .4, (.4, .1, s_))
        P = at(.455, -.205, 0); M = J['Rc']; B.novo('palha')   # (the pipes, both his hands on them)
        for i in range(8): z = (i - 3.5) * .118; o = P + M @ V(.012, 0, z) * .36; B.tambor(o + V(0, .012, 0), o + M @ V(.03, -1, 0) * (.215 - .017 * i), .0195, .0195)
        B.novo('sarda'); [B.fio([P + M @ V(.012, -h, -.50) * .36 + M[:, 0] * .020, P + M @ V(.012, -h, .50) * .36 + M[:, 0] * .020], .010, .002) for h in (.14, .26)]; B.novo('pele')
        for l, z in (('d', .46), ('e', -.40)): p = P + M @ V(.02, -.26, z) * .36; a = J['m' + l]; mao(B, a, p - a + V(0, .02, 0), un(P - a), 'cuia', e=1.08)
    assenta(F, B, z0=.008, alto=.027, sombra=.6); B = Barro(); B.novo('luz')   # (three glow-worms and no more)
    for x, y in ((.10, .52), (.73, .43), (.655, .60)): B.elip((x, y, 0), np.ones(3) * .0065)
    B.novo('folha'); [B.fio(_curva3([(x, -.02, 0), (x + .02 * v, .05, .02), (x + .07 * v, .085 + .03 * g.random(), .01), (x + .12 * v, .055, 0)], 11), [.006, .012, .010, .001], .002, .4, (0, 0, 1)) for x in (.06, .70, .12, .76) for v in (-1, 1, .3)]
    assenta(F, B, dict(luz=('#fbffc8', '#d8e878', .4, 0, 0)), z0=.014, alto=.010, sombra=.3); [clareia(F, x, y, .055, '#e8ff90', .55) for x, y in ((.10, .52), (.73, .43), (.655, .60))]; return fecha(F, foco=(.40, .56), r=.64)


def lupa():
    F = campo('#7a4a5a', '#120a18', (.42, .46), .60, 271); clareia(F, .36, .30, .34, '#ffb878', .40); B = Barro(); g = np.random.default_rng(5); B.novo('casca')   # (the fig tree by the river, its roots, its broad leaves)
    B.fio(_curva3([(.80, -.05, 0), (.755, .30, 0), (.77, .60, 0), (.66, .95, 0)], 21), [.085, .062, .055, .05], .01)
    B.fio(_curva3([(.77, .62, 0), (.60, .78, 0), (.36, .83, 0), (.12, .88, 0)], 21), [.040, .028, .020, .012], .02)
    [B.fio(_curva3([(.76, .12, .02), (x, .06, .03), (x - .10, .0, .02)], 11), [.04, .028, .010], .02) for x in (.66, .60)]
    for i, (x, y, r, a) in enumerate(((.62, .80, .085, -110), (.50, .84, .080, -80), (.38, .815, .080, -125), (.26, .85, .080, -95), (.70, .70, .080, -60), (.77, .84, .085, -80),
        (.17, .84, .070, -120), (.44, .76, .060, -60), (.785, .52, .070, -110), (.57, .73, .055, -130))):
        figueira(B, (x, y, .03 + .005 * (i % 3)), r, rad(a), 'folha' if i % 3 else 'verde')
    B.novo('purpura'); [(B.elip((x, y, .06), (.017, .020, .017)), B.fio([(x, y + .018, .06), (x + .004, y + .032, .05)], .004)) for x, y in ((.33, .765), (.545, .715), (.70, .605))]
    assenta(F, B, z0=.002, alto=.012, veu=.26, cor_veu='#2a1626', sombra=.45)
    B = Barro(); B.novo('grama'); B.fio(_curva3([(-.06, .02, 0), (.25, .055, 0), (.55, .045, 0), (.88, .03, 0)], 21), [.06, .06, .06, .06], .03, .5, (0, 0, 1))
    assenta(F, B, z0=.004, alto=.012, sombra=.4); B = Barro(); e = .530; loba(B, (.345, .058, 0), e, None, 'lobo'); assenta(F, B, z0=.007, alto=.026, sombra=.65); B = Barro()
    nenem(B, (.255, .085, .1), .235, rz(-4), 'menino', 'branco', 'mel', 62, 32, False, (.20, 1.02, .16), 2)
    nenem(B, (.425, .070, .12), .220, rz(16), 'menino', 'coral', 'cabelo', 118, -12, True, (.26, .30, .25), 5); assenta(F, B, z0=.014, alto=.022, sombra=.6); B = Barro(); B.novo('folha')
    [B.fio(_curva3([(x, -.02, 0), (x + .008 * v, .035, .01), (x + .035 * v, .060 + .03 * g.random(), 0)], 7), [.005, .007, .001], .002, .4, (0, 0, 1)) for x, v in zip(g.uniform(0, .8, 60), g.choice((-1, 1), 60))]
    [flor(B, (x, y, .02), .015, None, 'branco', 'ouro', 5, i) for i, (x, y) in enumerate(((.07, .05), (.12, .035), (.60, .04), (.66, .06), (.52, .028)))]
    assenta(F, B, z0=.020, alto=.008, sombra=.35); return fecha(F, foco=(.40, .44), r=.62)


def ancile():
    F = campo('#4a6aa8', '#0c1434', (.52, .70), .62, 281); S = V(.545, .625, .1); B = Barro(); u = (F.X - .545 - (F.Y - .9) * .10) / (.075 + .19 * (.93 - F.Y))
    cone = suave(1.02, .90, np.abs(u)) * (F.Y > .20); F.c = (F.c + (lin(hexa('#ffdc92')) - F.c) * (cone * (.10 + .42 * F.Y))[..., None]).astype(np.float32)
    nuvem(B, [(-.02, .74, 0), (.10, .82, 0), (.25, .84, 0), (.38, .885, 0)], .062, 'leite', 3, 6, .7); nuvem(B, [(.84, .74, 0), (.76, .82, 0), (.70, .885, 0)], .058, 'leite', 4, 5, .7)
    nuvem(B, [(.0, .64, -.02), (.10, .69, -.02)], .040, 'leite', 5, 3, .7); assenta(F, B, dict(leite=('#b8c2e0', '#3a4a7c', .5, 0, .2)), z0=.003, alto=.012, sombra=.4)
    B = Barro(); B.novo('mel'); yb = .185   # (the temple, its roof under the light)
    [coluna(B, x, yb, .345, .0145, 'palha', -.02) for x in (.47, .535, .60, .665, .73)]; B.novo('palha'); B.caixa((.60, .357, 0), (.160, .013, .02)); B.caixa((.60, yb - .005, 0), (.175, .010, .03))
    B.fio([(.428, .378, .01), (.60, .452, .01), (.772, .378, .01)], .009, .001); B.fio([(.43, .374, .01), (.77, .374, .01)], .006); B.novo('ouro')
    [B.elip((x, y, .01), (.012, .014, .010)) for x, y in ((.60, .468), (.428, .392), (.772, .392))]
    B.novo('folha'); [B.fio([(x, .17, -.03), (x, .24, -.03), (x, .20 + h, -.03)], [.020, .022, .002], .004) for x, h in ((.055, .20), (.10, .16), (.335, .18), (.375, .14))]; assenta(F, B, z0=.003, alto=.010, veu=.26, cor_veu='#26366a', sombra=.35)
    B = Barro(); B.novo('pedra2'); B.caixa((.40, .062, -.02), (.46, .072, .02), None, .002, .004); B.novo('mel'); B.fio([(-.05, .140, .01), (.85, .140, .01)], .008); assenta(F, B, z0=.005, alto=.008, sombra=.4); B = Barro(); s = .59
    with B.em((.215, -.235, 0), None, s):
        J = pose((0, .95, 0), olha=44, olha_q=44, inclina=2, mao_d=(.28, 1.73, .20), cot_d=(-.5, -.6, .6), mao_e=(.40, 1.62, -.04), cot_e=(.6, -1, 0), olha_c=20, sobe=34, tomba=4, ombro=1.04); pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(-.18, .04, .0), pe + V(-.06, .06, -.10)], [c + V(-.32, -.10, .02), c + V(-.16, -.1, -.12)], [q + V(-.42, -.1, .02), q + V(-.2, -.1, -.12)], [q + V(-.52, -.6, .02), q + V(-.24, -.6, -.12)]], 'purpura', 11, 4)
        B.novo('pele'); braco(B, J, 'e', 1.02); mao(B, J['me'], J['me'] - J['ce'], (.3, .5, .5), 'aberta', e=1.12)
        tunica(B, J, 'branco', .7, (.22, .28), 17, 5, 1.02, manga=.55, cinto='ouro', decote=0); B.novo('branco'); B.elip(c + V(.005, -.03, .0), (.160, .17, .15), J['Rp'], .03)
        capa(B, [[pe + V(-.12, .0, .13), pe + V(.12, .0, .09)], [c + V(-.04, .03, .205), c + V(.185, .05, .13)], [q + V(-.02, .30, .205), q + V(.19, .30, .13)], [q + V(-.0, .15, .19), q + V(.17, .15, .13)]],
            'branco', 9, 8, bainha=0)
        capa(B, [[pe + V(-.20, .04, .05), pe + V(-.08, .0, .16)], [c + V(-.28, -.10, .14), c + V(-.04, -.14, .23)], [q + V(-.20, .10, .20), q + V(.12, .04, .22)], [q + V(-.10, -.2, .24), q + V(.24, -.18, .14)]], 'purpura', 11, 6)
        B.novo('pele'); braco(B, J, 'd', 1.02); mao(B, J['md'], J['md'] - J['cd'], (.5, .5, .3), 'aberta', e=1.12)
        rosto(B, J, .345, lambda b: (b.novo('cabelo'), juba(b, 6, .75), b.novo('cabelo'), barba(b, 1.1, 5, 150, .034, .030), b.novo('ouro'), b.fio([na_cabeca(SK + V(cos(t) * .42, .22,
            sin(t) * .36), .17) for t in np.linspace(-3, 3, 25)], .020, .004)), dict(nariz=.2, testa=.8, boca=.35, cheio=.2), dict(aberto=1.05), 'cabelo')
    oito(B, S, .345, rz(-13), 'bronze', 'ouro'); assenta(F, B, z0=.008, alto=.026, sombra=.6); clareia(F, .53, .80, .24, '#fff0c4', .30, m=cone); B = Barro()
    [oito(B, (.052 + .0696 * i, .062, .05), .108, None, 'fosco', 'fosco', False) for i in range(11)]; assenta(F, B, dict(fosco=('#b08458', '#4a2a1c', .45, .25, 0)), z0=.012, alto=.012, sombra=.6); return fecha(F, foco=(.42, .60), r=.66)



FAZ = dict(venus=venus, idos=idos, fauno=fauno, lupa=lupa, ancile=ancile, baco=baco, saturno=saturno, triunfo=triunfo, legionario=legionario_, aquila=aquila, remo=remo,
    pretoriano=pretoriano, romulo=romulo, auriga=auriga, gladiador=gladiador, sibila=sibila, fortuna=fortuna, eneias=eneias, flora=flora)
if __name__ == '__main__': banca('romano', FAZ)
