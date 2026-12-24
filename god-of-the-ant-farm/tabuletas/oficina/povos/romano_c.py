# romano_c: the nine tablets that are new among the Romans — eneias baco saturno fortuna sibila flora auriga aquila ancile —, cameos in
# the manner of romano_b (its clay, its cloth, its places), with romano_rostos' living heads on the figures that matter.
#   py.sh oficina/povos/romano_c.py ancile [key …] [--meio] [--folha]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from romano_b_coisas import *
from romano_b_corpo import _rx, _ry, _rz
from romano_b_feras import *
from romano_rostos import *
from romano_rostos import un_
import romano_rostos as rr

P_ = rb.Pedra
BASE = pedras(tunica=P_('#efe2cc', '#8c6a4e', .5), manto=P_('#b04a28', '#46140c', .5), couro=P_('#8a4a26', '#34160a', .44), sola=P_('#8a4a26', '#34160a', .44), couraca=P_('#e9d9be', '#7e5636', .36), ouro=P_('#eabb52', '#9a641c', .28, 1),
              cinto=P_('#eabb52', '#9a641c', .3, 1), barba=P_('#a8622c', '#3c1a0b', .44), madeira=P_('#7a4a28', '#2c160a', .5), ferro=P_('#b9bcc0', '#3a3c44', .3), folha=P_('#8fa05a', '#2c3a1c',
                  .46), ramo=P_('#7a5230', '#2a180c', .5), breu=P_('#1a0d08', '#0a0504', .6), couro2=P_('#5c2e18', '#1f0c06', .46))
def pd(**k): d = dict(BASE); d.update(k); return d


# ------------------------------ the heads that live ------------------------------
def feito(nome):
    """The numbers of the heads used here; each is another person."""
    dele, dela = (([(9.5, 10.5), (17, 12.6), (27, 15.2), (37, 15.8), (46, 12.2), (53, 6)], dict(grosso=1.2, alto=1.1, n=90)), ([(9.5, 11), (17, 13.6), (27, 16.8), (37, 17.4), (46, 13.4), (54, 7)], dict(grosso=.85, alto=.62, n=70, treme=.6)))
    if nome == 'heroi':
        H = rc.mestra(0.); rc.familia(H, .4); rc.anos(H, 38); rc.cordoes(H, 3.); rc.sulcos_asa(H, .9); H['P']['queixo_l'] += 1.5; return H, dict(sobr=dele, puxoes=[((15, 18, 86), (12, 10, 22), (-.8, -2.0, 1.0))])
    if nome == 'jovem':
        H = rc.mestra(.35); rc.familia(H, .2); rc.cordoes(H, 1.6); rc.sulcos_asa(H, .6); rc.sorriso(H, 2.6); rc.bola(H, 'bochecha', 2.4); rc.soma(H, palpebra_c=[(1, -1.3, 13)])
        return H, dict(sobr=dela, canto=2.2, puxoes=[((40, -28, 74), (18, 15, 26), (1., 1.8, 1.4))])
    if nome == 'anciao':
        H = rc.mestra(0.); rc.anos(H, 66); rc.rugas_dele(H, 1.); rc.cordoes(H, 2.); rc.sulcos_asa(H, 1.2); rc.sorriso(H, 2.); rc.soma(H, nariz_z=[(-14, 2.6, 9)]); return H, dict(sobr=(dele[0], dict(grosso=1.7, alto=2.4, n=130, treme=2.2)), canto=2.0)
    if nome == 'dama':
        H = rc.mestra(1.); rc.familia(H, .15); rc.anos(H, 27); rc.sorriso(H, 2.2); rc.cordoes(H, 2.); rc.sulcos_asa(H, .6); return H, dict(sobr=dela, canto=1.6, cabelo='preso')
    if nome == 'velha':
        H = rc.mestra(1.); rc.familia(H, .9); rc.anos(H, 56); rc.rugas_dele(H, .55); rc.cordoes(H, 3.); rc.sulcos_asa(H, 1.)
        return H, dict(cabelo='preso', sobr=(dela[0], dict(grosso=1.05, alto=.9, n=80)), puxoes=[((30, 20, 80), (22, 9, 24), (0, 2.6, 0))])
def cara(M, G, nome, olhar=(0, 0), corta=-128., e=1., **k):
    """One of them on a body of romano_b (G), cut under the neck. → Busto."""
    H, d = feito(nome); q = rc.pessoa('dois'); H['pregas'] = q['pregas']; H['T']['prega_costas'] = q['T']['prega_costas']; d = dict(d, **k)
    C = cabeca_viva(H, 1.25, d.get('boca', 0.), d.get('canto', 0.), d.get('puxoes', ()), d.get('sobr'), (0, 0, 0), d.get('cabelo'), 'c-' + nome); y = C['l'][:, 1][C['f']].max(1); f = y > corta
    C['f'] = C['f'][f]
    return Busto(M, C, G.Q.p(G.cab), G.Q.R @ G.Rc, e * G.Q.e, olhar=olhar)


# ------------------------------ things ------------------------------
def flor3(Q, p, n, r, tag='flor', miolo='ouro', petalas=5, g=0., aberta=.35):
    """A flower: petals round a golden eye, facing n."""
    n = un(n); a = un(np.cross(n, (.3, 1, .1))); b = np.cross(n, a); p = v3(p)
    for i in range(petalas):
        t = g + 2 * pi * i / petalas
        d = a * cos(t) + b * sin(t)
        Q.elip(p + d * r * .58 + n * r * aberta * .4, (r * .46, r * .36, r * .13), np.stack([un(d + n * aberta), un(np.cross(n, d)), un(np.cross(d + n * aberta, np.cross(n, d)))], 1), .001, tag)
    Q.elip(p + n * r * .14, (r * .24,) * 3, k=.001, tag=miolo)


def cacho_uva(Q, p, comp, r=.016, larg=.42, tag='uva', seed=1, cai=(0, -1, 0)):
    """A heavy bunch of grapes hanging from p."""
    g = np.random.default_rng(seed); d = un(cai); a = un(np.cross(d, (.2, .1, 1))); b = np.cross(a, d); n = int(2.2 * comp / r * larg * comp / r * .42) + 8
    Q.elip(v3(p) + d * comp * .42, (comp * larg * .36, comp * .40, comp * larg * .32), eixo_y(-d), .01, tag)
    for i in range(n):
        u = (i + .5) / n; w = larg * comp * .5 * (np.interp(u, [0, .18, .5, 1], [.45, 1, .85, .12])); t = i * 2.39996
        q = v3(p) + d * comp * (.04 + .94 * u) + (a * cos(t) + b * sin(t)) * w * (1 + g.normal(0, .06)); Q.elip(q, r * g.uniform(.9, 1.12), k=.001, tag=tag)


def folha_parra(Q, p, d, n, r, tag='parra'):
    """A vine leaf: five lobes, their veins."""
    d, n = un(d), un(n); n = un(n - d * (n @ d)); b = np.cross(n, d); p = v3(p)
    for t, L in ((0, 1.), (.85, .86), (-.85, .86), (1.75, .60), (-1.75, .60)):
        e = d * cos(t) + b * sin(t); Q.fio([p, p + e * r * L * .5 + n * r * .06, p + e * r * L * .80, p + e * r * L * 1.05 - n * r * .05], [r * .16, r * .33, r * .22, r * .02], r * .05, tag, n, .20)
        Q.fio([p + n * r * .06, p + e * r * L * .55 + n * r * .125, p + e * r * L * .92 + n * r * .03], [r * .035, r * .028, r * .008], r * .05, tira=True)


def dobras(Q, caminho, lado, larg, n=9, r=.012, tag='manto', seed=1, frente=(0, 0, 1), arco=.20):
    """A mantle that lies along a line: the cloth, the backs of its folds, and the sharp hollows cut between them."""
    Q = Q.em(tag=tag); Q.grupo(); g = np.random.default_rng(seed); P = curva3(caminho, 6); m = len(P)
    L = np.array([un(q) for q in curva3(lado, 6)]) if np.ndim(lado) == 2 else np.array([un(lado)] * m); s = np.linspace(0, 1, m)
    W = np.interp(s, np.linspace(0, 1, np.size(larg)), np.atleast_1d(larg)); n = int(n * 1.1 + .5); w = np.exp(g.normal(0, .42, n)); u = (np.cumsum(w) - w / 2) / w.sum() - .5
    T_ = np.gradient(P, axis=0); F = np.array([un(np.cross(a, b)) for a, b in zip(T_, L)]); F = np.array([f if f @ un(frente) >= 0 else -f for f in F]); C = []; passo = W / n
    for i in range(n): C.append(P + L * (W * u[i] + .30 * passo * np.sin(g.uniform(0, 6) + s * g.uniform(3, 6)))[:, None] + F * (cos(u[i] * pi) * W * arco)[:, None])
    for i in range(n): q = (w[i] / w.mean()) ** .5; Q.fio(C[i] - F * r * .8, passo * .85 + r * .3, r * .9, tag); Q.fio(C[i] + F * (r * .35 * q), np.interp(s, [0, .12, .5, 1], [.7, 1, 1, .9]) * passo * .50 * q, r * .35, tag)
    for i in range(n - 1): Q.fio((C[i] + C[i + 1]) / 2 + F * (r * .35 + passo * .42)[:, None], np.interp(s, [0, .15, .8, 1], [.1, 1, 1, .5]) * passo * .24, r * .6, tira=True)
    return P


def colar(B, y=-.121, conta=None, r=.0032):
    """A thin necklace where the living neck meets the clay one."""
    P = na_pele(B, [(sin(a) * .07, y - .004 * cos(a), -.022 + cos(a) * .07) for a in np.linspace(-2.6, 2.6, 41)], .0024, 2.); B.B.grupo(); B.B.fio(P, r, .001, 'ouro')
    if conta: [B.B.elip(p, .0052, k=.001, tag=conta) for p in P[2:-2:2]]


def colo(G, tag, seed=1, desce=.50, abre=.25, n=12, r=(.016, .034)):
    """The cloth that falls from the girdle of someone seen to the waist: what is under it goes on, behind the table."""
    R = np.stack([G.x, G.y, G.z], 1); at = lambda x, y, z: G.h + R @ v3(x, y, z); Q = G.Q.em(tag=tag); Q.grupo(); Q.cap(at(0, .06, -.02), at(0, -desce, -.02), .125, abre * .75, .05, n=G.z, f=.7)
    panejado(G.Q, [at(-.145, .10, .03), at(-.07, .09, .10), at(.07, .09, .10), at(.145, .10, .03)], [at(-abre, -desce, .06), at(-abre * .5, -desce, .17), at(abre * .5, -desce, .17), at(abre, -desce, .06)], n, r, (), tag, seed)


def labaredas(F, camadas, alto=.004, seed=1):
    """Fire painted and cut in the field: camadas: [(where it stands (x) → (y0, how high), how wide a tongue, its colours from the foot to the tip, how much)]."""
    X, Y = grade(F); n = lambda q, s, o=2: up2(F, ruido(F.H, F.W, q * F.W / F.w, seed + s, o))
    for j, (onde, larg, cores, k) in enumerate(camadas):
        y0, h = onde(X); v = np.clip((Y - y0) / np.maximum(h, 1e-3), -.4, 3); x = X + (n(.20, 7 * j) * .050 + n(.07, 7 * j + 1) * .012) * np.clip(v, 0, 1.4); g = np.random.default_rng(seed + 50 + j); t = np.zeros_like(X); f0 = np.zeros_like(X)
        for i in range(int(.95 / larg) + 1):
            c = -.05 + larg * (i + g.uniform(.2, .8))
            q = g.uniform(.45, 1.1)
            w = larg * g.uniform(.55, .95)
            u = np.clip(v / q, 0, 1)
            f = 1 - np.abs(x - c - .02 * np.sin(v * 5 + i)) / np.maximum(w * (1 - u) ** 1.05 * (1 + .55 * np.sin(np.clip(u * pi * 1.2, 0, pi))), 1e-4)
            f = np.where(v < q, f, 0)
            f0 = np.maximum(f0, f)
            t = np.where(f > 0, np.maximum(t, np.clip(f, 0, 1) ** .7 * (1 - .75 * u)), t)
        m = suave(0, .16, f0) * k * suave(-.35, .0, v) * suave(.02, .07, h); a = np.array([lin(hexa(c)) for c in cores]); u = np.clip(t, 0, 1) * (len(cores) - 1)
        i = np.clip(u.astype(int), 0, len(cores) - 2); cor = a[i] + (a[i + 1] - a[i]) * (u - i)[..., None]; F.c += (cor - F.c) * m[..., None]; F.z += m * alto * (.25 + t) / (j + 1)
    return F


def chama(Q, p, alto, larg, seed=1, tag='fogo', n=7, vento=0., k=.03):
    """Tongues of fire, the ones behind darker."""
    g = np.random.default_rng(seed); p = v3(p)
    for i in range(n):
        u = (i + .5) / n * 2 - 1; h = alto * (1 - .55 * u * u) * g.uniform(.6, 1.1); x = u * larg * .5; f = g.uniform(0, 6); t = np.linspace(0, 1, 9)
        P = np.stack([x * (1 - .5 * t) + np.sin(f + t * 5) * larg * .10 * t + vento * h * t * t, h * t, (i % 3 - 1) * larg * .10 + 0 * t], 1) + p; w = larg / n
        Q.fio(P, [w * .7, w * 1.1, w * .85, w * .45, w * .04], w * k * 10, tag if i % 3 else tag + '2', (0, 0, 1), .5)


def raios(F, x, y, cor, feixes, k=.5, mole=.010):
    """Shafts of light painted on the field: (angle from straight down, half width, length, how strong)."""
    X, Y = grade(F); dx, dy = X - x, y - Y; d = np.hypot(dx, dy); a = np.arctan2(dx, dy); s = np.zeros_like(X)
    for t, w, L, q in feixes: s = np.maximum(s, q * np.clip((w - np.abs(a - t)) / (w * .55 + mole), 0, 1) * np.clip(1.15 - d / L, 0, 1) * (dy > -.02))
    F.c += (lin(hexa(cor)) - F.c) * (np.clip(s, 0, 1) * k)[..., None]


def nublado(F, bancos, luz, sombra_, de=(.40, .90), seed=1, alto=.006, k=.96, bolas=46):
    """Heaped clouds carved low in the field, lit from the point `de`: bancos: [(x, y, half length, half height)], each a heap of balls, small at its edge, flat below."""
    X, Y = grade(F); g = np.random.default_rng(seed); h = np.zeros_like(X)
    for (x, y, a, b) in bancos:
        for i in range(bolas):
            t = g.uniform(0, 2 * pi); q = sqrt(g.random()); cx, cy = x + a * q * cos(t), y + b * q * sin(t) * (1. if sin(t) > 0 else .35); R = b * (.62 - .34 * q) * g.uniform(.75, 1.25)
            d = ((X - cx) ** 2 + (Y - cy) ** 2) / R ** 2; f = np.sqrt(np.clip(1 - d, 0, 1)); h = np.maximum(h, np.where(f > 0, .30 * (1 - q) + f * R / b, 0))
    m = nd.gaussian_filter((h > 0).astype(float), .0014 * F.px) * k; v = nd.gaussian_filter(h, .0012 * F.px); gy, gx = np.gradient(nd.gaussian_filter(h, .0030 * F.px)); dx, dy = de[0] - X, de[1] - Y
    d = np.hypot(dx, dy) + 1e-3; b = np.mean([q[3] for q in bancos])
    l = np.clip(.40 + (-gx * dx / d + gy * dy / d) * F.px * b * .42, 0, 1) * np.clip(1.30 - d / .75, .30, 1); cor = lin(hexa(sombra_)) + (lin(hexa(luz)) - lin(hexa(sombra_))) * l[..., None]
    F.c += (cor - F.c) * m[..., None]; F.z += m * v * alto; return F


def pontinhos(F, n, seed, cor, onde, r=(.0008, .0022), alto=.0010, metal=1):
    """Sparks and dust: grains set in the stone where onde(x, y) → how likely."""
    g = np.random.default_rng(seed); P = []
    for _ in range(n * 40):
        x, y = g.uniform(.02, .78), g.uniform(.02, .88)
        if g.random() < onde(x, y): P.append((x, y, g.uniform(*r)))
        if len(P) >= n: break
    m = F.mascara(lambda c, p: [c.drawCircle(x, y, q, p) for x, y, q in P]); F.poe(m, alto, 'redondo', .001, 'soma'); F.pinta(m, cor, metal, .30, 1)


def chao(F, y0, y1, cor, seed=1, forca=.9):
    """The ground in the second layer: a soft band of paler stone from y0 down."""
    X, Y = grade(F); n = up2(F, ruido(F.H, F.W, .10 * F.W / F.w, seed, 4)); q = suave(y0 + .02, y1, Y + n * .012) * forca; F.c += (lin(hexa(cor)) * (1 + n * .5)[..., None] - F.c) * q[..., None]; F.z += .0014 * q


# ------------------------------ eneias ------------------------------
def eneias():
    """He goes, armed; the old father sits on his shoulder with the household gods, the boy runs at his hand; behind them the city burns, before them a prow."""
    F = folha_nova('#1a2c4e', '#0c1424', 51, centro=(.10, .62, .34, '#e2742a')); X, Y = grade(F); on = Y * 74 + 1.6 * np.sin(X * 17 + Y * 9) + .8 * np.sin(X * 41 - Y * 23)
    q = suave(.36, .30, Y) * suave(.34, .46, X); o_ = (np.abs(np.sin(on)) ** .6)
    F.c += (lin(hexa('#0f2a40')) + (lin(hexa('#4f8698')) - lin(hexa('#0f2a40'))) * (1 - o_)[..., None] - F.c) * (q * .9)[..., None]; F.z += .0022 * q * (1 - o_)
    cam = Camera((.25, 1.45, 7.2), (.035, 1.525, 0), 14.0)
    # Troy: walls and towers against the fire
    M = Massa(); Q = M.raiz; g = np.random.default_rng(5)
    for x, w, h in ((-1.75, .42, 1.55), (-1.10, .30, 2.05), (-.55, .36, 1.45)):
        Q.grupo(); Q.caixa((x, h / 2, -6), (w, h / 2 + .6, .3), q=.02, tag='muro'); [Q.caixa((x - w + w * 2 * (i + .5) / 5, h + .66, -5.8), (w * .13, .10, .2), q=.01, tag='muro') for i in range(0, 5)]
        [Q.caixa((x + dx * w, h * .62 + dy, -5.7), (.045, .10, .08), q=.03, tag='brasa') for dx, dy in ((-.4, .3), (.3, .1), (0, -.35))]
    Q.grupo(); Q.caixa((-1.5, .35, -6.2), (1.2, .75, .2), q=.02, tag='muro')
    poe(F, Vista(M, cam), {'muro': P_('#8a4022', '#3a1610', .5), 'brasa': P_('#ffc860', '#d8641c', .4), '*': P_('#8a4022')}, luz=(.2, .9, .3), campo='#5a2414', z=.001, alto=.005, sombras=False, lava=.18, vulto=.6)
    labaredas(F, [(lambda x: (.50 + 0 * x, .46 * np.clip(1.25 - x * 2.0, 0, 1)), .105, ('#7a1f10', '#c8461a', '#ee8a2c'), .80), (lambda x: (.46 + 0 * x, .34 * np.clip(1.25 - x * 2.1, 0, 1)), .075, ('#c23c14', '#f39a30', '#ffe08a'), .95)], .0045, 8)
    pontinhos(F, 60, 4, '#ffc24a', lambda x, y: max(0, .9 - x * 2.2) * (y > .35), (.0008, .0020))
    # the prow, with its painted eye, over the sea
    M = Massa(); Q = M.em((.98, .98, -1.6), _ry(-.25), .66); Q.grupo(); L = curva3([(.55, .05, 0), (0, .10, 0), (-.38, .30, 0), (-.56, .72, 0), (-.50, 1.18, 0), (-.30, 1.42, 0), (-.12, 1.36, 0), (-.14, 1.20, 0)], 6)
    for i in range(6): t = i / 5; Q.fio([(.9, .52 - .52 * t, .02), (.30, .55 - .50 * t, .04), (-.12, .62 - .46 * t, .05), (-.44 + .05 * t, .74 - .42 * t, .02)], [.075, .070, .062, .030], .006, 'casco', (0, 0, 1), .7)
    Q.fio(L, [.075, .070, .066, .058, .050, .040, .030], .01, 'quilha'); Q.fio([v3(p) + (.03, 0, .07) for p in L[:26]], [.020, .018, .012], .004, 'ouro')
    Q.elip((-.24, .56, .10), (.105, .060, .03), _rz(-.35), .004, 'olho'); Q.elip((-.245, .56, .125), (.040, .045, .02), k=.002, tag='pupila')
    for i in range(3): Q.cap((-.52, .22 - .07 * i, .02), (-.98 + .06 * i, .20 - .07 * i, .02), .030, .018, .006, 'ouro')
    poe(F, Vista(M, cam), pd(casco=P_('#6f8290', '#22303c', .5), quilha=P_('#a9b8be', '#2c3c4a', .46), mar=P_('#4a7a94', '#142c40', .36)), luz=(-.6, .5, .5), campo='#0e1a2e', z=.002, alto=.010, contra=((-1, .3, .2), '#e2742a', .30), lava=.12)
    # the three
    M = Massa(); Q = M.raiz; b = .02
    G = Gente(Q, (0, .97, 0), (.10, 1, .06), (.42, 0, .9), maoE=(.33, 1.33, .30), maoD=(-.44, .98, .22), peE=(.42, .15, .22), peD=(-.36, .13, -.18), cotE=(.9, -1, .1), cotD=(-.8, -.9, -.5), cabeca=gira(.30, .02, .06), forte=1.12, bacia=(.6, 0, .8))
    couraca(G); G.bracos(); G.pernas(); saia3(G, .34, 26, 'tunica', 4, (-.08, 0, 0), .011, .80); G.pes(sola='sola', cano=3)
    B = cara(M, G, 'heroi', (.05, .02)); cabeleira(B, 'homem', 3); barba_viva(B, 0, 3)
    # his cloak, thrown behind by the wind of the fire
    m = G.gola
    dobras(Q, [m + (.13, -.01, .10), m + (0, -.055, .16), m + (-.15, -.015, .09), m + (-.24, -.06, -.06)], [(0, 1, .3), (0, 1, .4), (0, 1, .2), (0, 1, 0)], .10, 6, .017, 'manto', 2, frente=(0, .2, 1))
    panejado(Q, [m + (-.13, -.02, -.10), m + (-.24, -.06, -.12), m + (-.30, -.16, -.12)], [(-.42, .32, -.30), (-.74, .42, -.30), (-1.02, .72, -.30)], 11, (.022, .046), ((.5, (-.10, .06, 0)),), 'manto', 7, solta=.03, bainha='ouro')
    # the father: he rides the left shoulder, wrapped to the feet, the little shrine in his hand
    e = .90; o = G.o['E'] + (.055, .105, -.045); A = Q.em(o, gira(-.12, .10, .05), e)
    K = Gente(A, (0, .06, 0), (-.05, 1, .10), (-.18, 0, 1), maoD=(-.255, .400, .10), maoE=(.25, .30, .24), peE=(.10, -.60, .34), peD=(-.05, -.62, .33), joE=(.2, .3, 1), joD=(-.1, .3, 1),
        cotD=(-1, -.6, .1), cotE=(.9, -1, -.3), cabeca=gira(-.30, .22, .08), forte=.86)
    K.tronco(nu=False); veste(K, 'tunica2', 5, saia=False, manga=.7, cinto=None); K.bracos(); K.pernas(); saia3(K, .80, 24, 'tunica2', 6, r=.014, abre=.72); K.pes(sola='sola', cano=0); K.alto = e
    C = cara(M, K, 'anciao', (-.02, -.04)); cabeleira(C, 'calvo', 4, tag='cas'); barba_viva(C, .050, 6, tag='cas')
    mao(A, K.m['D'], K.m['D'] - K.c['D'], palma=(.2, -.9, .3), lado=-1, abre=.25); mao(A, K.m['E'], K.m['E'] - K.c['E'], palma=(-.5, .85, .2), lado=1, abre=.35)
    s = A.em(K.m['E'] + (-.01, .10, .07), _ry(-.2), 1.); s.grupo(); s.caixa((0, .0, 0), (.070, .014, .050), q=.004, tag='ouro'); s.caixa((0, .14, 0), (.075, .012, .055), q=.004, tag='ouro')
    [s.cap((x, .01, .038), (x, .13, .038), .008, k=.002, tag='ouro') for x in (-.055, .055)]; [s.cap((x, .152, 0), (0, .195, 0), .014, .010, .01, 'ouro') for x in (-.07, .07)]
    s.cap((0, .02, .01), (0, .085, .01), .020, .014, .01, 'ouro'); s.elip((0, .105, .01), .014, k=.004, tag='ouro')
    dobras(A, [(-.20, .44, .02), (-.02, .36, .13), (.16, .18, .16), (.20, -.02, .18), (.10, -.12, .20)], [(.2, 1, .2), (.6, .8, .2), (.9, .3, .2), (1, 0, .2), (1, 0, .2)], [.10, .16, .22, .24, .26], 9, .017, 'manto2', 3, frente=(0, 0, 1))
    mao(Q, G.m['E'], G.m['E'] - G.c['E'], eixo=(.1, 1., .25), lado=1)
    # the boy, who has two steps for each of his father's
    e = .60; o = v3(-.66, .10, .22); A = Q.em(o, None, e); w = lambda p: A.dentro(v3(p))
    K = Gente(A, (0, .90, 0), (.10, 1, .05), (.55, 0, .85), maoE=w(G.m['D'] + (-.015, -.07, .02)), maoD=(-.36, .62, .20), peE=(.26, .12, .10), peD=(-.22, .16, -.10), cabeca=gira(.55, -.34, .10), forte=.92)
    K.tronco(nu=False); veste(K, 'tunica3', 8, ate=.44, r=.015); K.bracos(); K.pernas(); K.pes(sola='sola', cano=0)
    h = K.C.em((0, .01, 0), None, 1.24); rosto(h, 0, .75, -.6, -.6, .0, -.4, (.05, .2), .7, abre=1.15); cabelo(h, 'curto', 9, n=260, r=.0092, comp=.052, testa=.50)
    panejado(A, [K.gola + (-.12, -.02, -.10), K.gola + (-.18, -.06, -.12)], [(-.52, .50, -.2), (-.80, .74, -.2)], 6, (.018, .034), ((.5, (-.06, .05, 0)),), 'manto3', 9)
    v = G.m['D'] - G.c['D']; mao(Q, G.m['D'], v, palma=(.55, -.2, .8), lado=-1, abre=.62); v = K.m['E'] - K.c['E']; mao(A, K.m['E'], v, palma=(-.6, -.2, -.8), lado=1, abre=.55, k=.95)
    poe(F, Vista(M, cam), pd(cas=P_('#ece4d6', '#8a7868', .46), manto=P_('#a02c22', '#3a0c0e', .5), tunica=P_('#c9543a', '#5c1a12', .5), tunica2=P_('#efe6d6', '#8f7560', .5),
        manto2=P_('#7f97a8', '#2c3c4c', .5), tunica3=P_('#f0e6d2', '#96745a', .5), manto3=P_('#d8993c', '#6c3a12', .5), couraca=P_('#e6c98e', '#7a4a22', .3), labio=P_('#d48f74', '#84402c', .4)),
        luz=(-.35, .55, .75), campo='#101a30', z=.004, alto=.024, contra=((-1, .25, -.1), '#ff8a3a', .55))
    return acaba_pintura(F)


# ------------------------------ baco ------------------------------
def _na_fera(C, p, h=0.):
    """The nearest point of a beast's hide to p, h over it → (point, normal)."""
    p = v3(p)[None]
    for _ in range(5): n = C.normal(p); n = n / np.linalg.norm(n); p = p - n * (C.dist(p)[0] - h)
    return p[0], n[0]


def pantera(Q, tag='fera', boca=.25):
    """The panther's head and shoulders, drinking: z out along the muzzle, .26 long; its roses of black."""
    Q = Q.em(tag=tag); C = Couro(Q, tag, .035); b = boca * .04
    C.elip((0, .012, -.010), (.074, .066, .084)); C.elip((0, .030, .042), (.050, .030, .046), _rx(.25)); C.elip((0, -.014, .030), (.066, .044, .056)); C.elip((0, -.014, .082), (.036, .034, .046))
    Q.fio([(0, .056, .040), (0, .046, .070), (0, .028, .098), (0, .006, .120)], [.022, .019, .016, .0145], .022)                       # (the bridge of the nose, straight from the brow)
    for s in (-1, 1):
        Q.elip((s * .0165, -.024, .112), (.0205, .0175, .0240), k=.016, tag='claro'); Q.elip((s * .060, .070, -.022), (.026, .030, .012), _ry(s * .5) @ _rz(-s * .4), .016)
        Q.elip((s * .061, .070, -.012), (.016, .020, .008), _ry(s * .5) @ _rz(-s * .4), .005, tira=True)
        c, n = _na_fera(C, v3(s * .040, .030, .076), 0.); u = un(np.cross((0, 1, 0), n)) * s; w = un(np.cross(n, u)) * s; u, w = un(u - w * .34), un(w + u * .34)   # (u: out to the ear and up; w: up)
        O = Q.em(); O.grupo(); O.elip(c - n * .0060, .0150, k=.001, tag='olho-fera'); O.elip(c + n * .0082 - u * .002, (.0046, .0046, .0020), np.stack([u, w, n], 1), .001, 'breu')
        O.elip(c + n * .0098 - u * .0036 + w * .0026, .0012, k=.0004, tag='claro')
        arco = lambda h, q: [c + u * .0185 * x + w * (h * (1 - x * x) + .0010) + n * (.0085 * (1 - x * x) - .0010 + q) for x in np.linspace(-1, 1, 9)]
        O.fio(arco(.0090, .0015), [.0012, .0022, .0026, .0022, .0012], .001, 'breu'); O.fio(arco(-.0078, .0008), [.0012, .0018, .0020, .0018, .0012], .001, 'breu')
        O.fio(arco(.0128, .0020), [.0020, .0042, .0050, .0042, .0020], .003, tag); O.fio(arco(-.0112, .0005), [.0016, .0030, .0034, .0030, .0016], .003, tag)
        O.fio([_na_fera(C, p, .0004)[0] for p in (c - u * .0175 - w * .001, v3(s * .023, .008, .100), v3(s * .024, -.010, .108))], [.0016, .0022, .0008], .001, 'breu')                       # (the tear line of the cats)
        for i in range(3):
            Q.fio([(s * .030, -.022 - .006 * i, .122), (s * .070, -.020 - .013 * i, .128), (s * .115, -.030 - .018 * i, .110)], [.0012, .0010, .0004], .001, 'bigode')
            [Q.elip((s * (.0225 + .006 * j), -.018 - .0062 * i, .1335 - .0055 * j), .0014, k=.0005, tag='mancha') for j in range(3)]
    Q.elip((0, .002, .131), (.0150, .0092, .0085), k=.004, tag='nariz'); Q.cap((0, -.006, .137), (0, -.028, .134), .0016, .0012, .001, 'mancha')
    Q.elip((0, -.050 - b, .088), (.026, .014, .032), k=.014, tag='claro'); Q.elip((0, -.046 - b, .128), (.0120, .0042, .030), _rx(.5), .003, 'lingua')
    return C


def rosas_de_fera(Q, C, n, seed, vale, olho, r=.016, tag='mancha'):
    """The black roses of its coat, each three or four strokes round a darker gold."""
    P, N = C.semeia(n, seed, vale, olho, 1.); g = np.random.default_rng(seed); Q.grupo()
    for p, m in zip(P, N):
        m = un(m); a = un(np.cross(m, (.2, 1, .1))); b = np.cross(m, a); q = r * g.uniform(.7, 1.15); f = g.uniform(0, 6)
        for k_ in range(3): t0 = f + k_ * 2.1; Q.fio([p + (a * cos(t0 + t) + b * sin(t0 + t)) * q + m * q * .02 for t in (0, .55, 1.1, 1.5)], [q * .20, q * .34, q * .30, q * .15], q * .1, tag, m, .5)


def baco():
    """The god crowned with vine lifts the cup; the grapes hang about him; the panther has found the bowl."""
    F = folha_nova('#4a1a52', '#1c0a26', 52, centro=(.42, .60, .34, '#8c3c7a')); cam = Camera((-.10, 1.72, 4.2), (.03, 1.605, 0), 15.2)
    M = Massa(); Q = M.raiz                                              # (the pergola behind, in the milk layer)
    for i, (x0, y0) in enumerate(((-.95, 2.25), (.10, 2.42), (.95, 2.20))):
        ramada(Q, [(x0 - .5, y0 - .1, -1.4), (x0, y0 + .02, -1.4), (x0 + .5, y0 - .08, -1.4)], .022, 'longe', 'longe', 1, .01, .01, i)
        Q.grupo()
        [folha_parra(Q, (x0 - .45 + .3 * j, y0 - .10 - .12 * (j % 2), -1.35), (.3 * (j % 3 - 1), -1, .2), (0, .2, 1), .20, 'longe') for j in range(4)]
    for i, (x, y) in enumerate(((-.72, 2.02), (-.42, 1.72), (.70, 1.95), (.98, 1.66), (.30, 2.20))): Q.grupo(); cacho_uva(Q, (x, y, -1.3), .36, .034, .5, 'longe2', i)
    poe(F, Vista(M, cam), {'longe': P_('#8a6aa0', '#3a1c4a', .5), 'longe2': P_('#a878b0', '#4a2458', .4), '*': P_('#8a6aa0')}, luz=(-.5, .7, .5), campo='#3a1644', z=.001, alto=.006, sombras=False, lava=.35, vulto=.6)
    M = Massa(); Q = M.raiz
    G = Gente(Q, (0, .97, 0), (.05, 1, .02), (.16, 0, 1), maoD=(-.31, 1.34, .30), maoE=(.37, 1.80, .24), cotE=(1, -.7, .2), cotD=(-1, -.8, -.1), cabeca=gira(.20, -.02, -.16), forte=1.0)
    G.tronco(nu=False); veste(G, 'tunica', 3, manga=.62, r=.012); G.bracos()
    B = cara(M, G, 'jovem', (.05, .03)); colar(B, conta='ouro'); C = B.Q; cabeleira(B, 'moco', 4, comp=.036); g = np.random.default_rng(8)
    for s in (-1, 1):                                                      # (long curls on the shoulders)
        for i in range(8):
            x = .066 + .006 * (i % 3)
            q = v3(s * x, -.02 - .004 * i, .030 - .013 * i)
            L = .15 + .02 * (i % 3)
            C.curva([q, q + (s * .014, -L * .3, .012), q + (s * .004, -L * .6, .018), q + (s * .020, -L * .85, .012), q + (s * .010, -L, .020)], [.008, .0110, .0095, .0080, .002], k=.004, tag='cabelo', m=5)
    C.grupo()                                                            # (the crown of vine and its grapes)
    for i in range(15):
        a = -1.75 + 3.5 * i / 14
        p = v3(sin(a) * .094, .076 - .012 * cos(a) + .010 * (i % 2), -.014 + cos(a) * .112)
        folha_parra(C, p, (sin(a) * .4 + g.normal(0, .3), .75 * (1 if i % 2 else -.35), cos(a) * .2), (sin(a), .25, cos(a)), .043 + .006 * (i % 3), 'parra')
    for s in (-1, 1): cacho_uva(C, (s * .082, .064, .036), .092, .0098, .62, 'uva', 5 + s); cacho_uva(C, (s * .050, .078, .078), .040, .0080, .8, 'uva', 7 + s)
    # the deer-skin over one shoulder, the mantle at his waist
    m = G.gola
    dobras(Q, [m + (.105, .035, -.10), m + (.130, .010, .02), m + (.085, -.085, .125), m + (-.05, -.25, .165), m + (-.17, -.42, .13), m + (-.17, -.60, .10)],
        [(1, .1, 0), (1, .1, 0), (.9, .4, .1), (.75, .65, .1), (.8, .5, .1), (1, .2, 0)], [.08, .11, .15, .18, .19, .20], 8, .015, 'manto', 5, frente=(0, 0, 1))
    c = mao(Q, G.m['E'], G.m['E'] - G.c['E'], eixo=(-.10, 1, .12), lado=1); X = Q.em(c, eixo_y((-.12, 1, .10))); X.grupo()              # (the cup, a gold kantharos full to the brim)
    X.cap((0, -.075, 0), (0, .03, 0), .011, .012, .01, 'ouro'); X.cil((0, -.080, 0), .046, .007, tag='ouro', k=.01, r1=.030); X.elip((0, .078, 0), (.076, .066, .076), k=.012, tag='ouro')
    X.cil((0, .150, 0), .200, .055, tag='ouro', tira=True, k=.002); X.anel((0, .100, 0), .078, .0060, _rx(pi / 2), .004, 'ouro'); X.elip((0, .092, 0), (.072, .010, .072), k=.001, tag='vinho')
    for s in (-1, 1): X.curva([(s * .070, .050, 0), (s * .118, .060, 0), (s * .128, .112, 0), (s * .098, .134, 0), (s * .076, .104, 0)], [.0075, .0065, .0060, .0060, .0055], k=.006, tag='ouro', m=6)
    for i in range(12): a = 2 * pi * i / 12; X.fio([(cos(a) * .040, .026, sin(a) * .040), (cos(a) * .070, .058, sin(a) * .070), (cos(a) * .078, .088, sin(a) * .078)], [.010, .0120, .004], .004, 'ouro')
    c = mao(Q, G.m['D'], G.m['D'] - G.c['D'], palma=(.1, .2, 1), lado=-1, abre=.75); cacho_uva(Q.em(), v3(c) + (.00, -.012, .035), .25, .0175, .52, 'uva', 3); Q.grupo(); folha_parra(Q, v3(c) + (.02, .02, .05), (.7, .5, .1), (0, .1, 1), .070)
    # the panther at the bowl, before him
    A = Q.em((.36, 1.27, .52), gira(-1.02, .42, .05), 1.28); A.grupo(); K = pantera(A); A2 = Q.em((.36, 1.27, .52), gira(-1.02, .0, 0), 1.28); A2.grupo(); D = Couro(A2, 'fera', .06)
    D.cap((0, .00, -.03), (0, .00, -.20), .078, .115); D.elip((0, -.05, -.34), (.14, .17, .18)); D.elip((.0, .02, -.52), (.13, .15, .20))
    rosas_de_fera(A2, D, 260, 3, lambda p: p[:, 2] < -.05, None, .0175); rosas_de_fera(A, K, 110, 9, lambda p: (p[:, 1] < .004) & (p[:, 2] < .045), None, .0055)
    rosas_de_fera(A, K, 90, 5, lambda p: (p[:, 1] > .000) & (p[:, 2] < .058) & (np.abs(p[:, 0]) < .066 - .5 * np.maximum(p[:, 2], 0) + (p[:, 2] < .02) * .1), None, .0068)
    T = Q.em((.10, 1.085, .60), None, 1.); T.grupo(); T.elip((0, .02, 0), (.150, .085, .150), k=.01, tag='ouro'); T.cil((0, .115, 0), .25, .055, tag='ouro', tira=True, k=.002)
    T.anel((0, .060, 0), .138, .0105, _rx(pi / 2), .006, 'ouro'); T.elip((0, .054, 0), (.128, .010, .128), k=.001, tag='vinho')
    [T.elip((cos(a) * .148, .022, sin(a) * .148), .0125, k=.004, tag='ouro') for a in np.linspace(0, 2 * pi, 22, endpoint=False)]
    Q.grupo(); cacho_uva(Q, (-.36, 1.22, .55), .30, .0230, .62, 'uva', 14, (.5, -.5, .1)); cacho_uva(Q, (-.19, 1.20, .66), .24, .0210, .7, 'uva2', 15, (.8, -.45, .1))
    [folha_parra(Q, p, d, (0, .3, 1), .13) for p, d in (((-.42, 1.26, .60), (-.6, .5, 0)), ((-.28, 1.27, .62), (.5, .8, 0)), ((-.50, 1.12, .62), (-.3, -.9, 0)))]
    V = Vista(M, cam); poe(F, V, pd(tunica=P_('#f0e4d0', '#8c6a6a', .5), manto=P_('#c8862e', '#54280c', .5), parra=P_('#94ac52', '#2c3c18', .44), uva=P_('#8a4a94', '#260c34', .22), uva2=P_('#b8486a', '#4a0c24', .22),
        vinho=P_('#7a1026', '#30040e', .14), fera=P_('#d89a48', '#6c3a12', .46), mancha=P_('#2c160c', '#120804', .5), bigode=P_('#f4e8d0', '#c0a080', .4), claro=P_('#f3e0bc', '#a07a50', .5),
        breu=P_('#1c100a', '#0a0604', .2), nariz=P_('#8a4438', '#401612', .4), lingua=P_('#d8705c', '#7a2a22', .3), **{'olho-fera': P_('#d8d060', '#6a6a18', .16)}),
        luz=(-.45, .6, .7), campo='#280e34', z=.004, alto=.026, contra=((1, .4, 0), '#c87aa8', .30))
    B.pinta(F, V, 'pele', mancha((40, -28, 74), (18, 14, 28)), '#ff7c78', .42); return acaba_pintura(F)


# ------------------------------ saturno ------------------------------
def saturno():
    """The day the world is upside down: the old god between them, his sickle over the table; the slave sits crowned in paper, the master serves."""
    F = folha_nova('#1c3a30', '#0c1c1a', 53, centro=(.40, .60, .32, '#3f7a56')); cam = Camera((0, 1.72, 5.2), (0, 1.36, 0), 18.0)
    M = Massa(); Q = M.raiz                                              # (the garlands of the feast and the lamps, behind)
    for i in range(3): x = -1.3 + .87 * i; ramada(Q, [(x, 2.10, -1.2), (x + .22, 1.93, -1.2), (x + .43, 1.88, -1.2), (x + .65, 1.93, -1.2), (x + .87, 2.10, -1.2)], .024, 'verde', 'verde', 34, .13, .040, 3 + i, cai=.0)
    for x in (-.43, .44):
        Q.grupo()
        [Q.curva([(x, 2.10, -1.1), (x + s * .04, 2.02, -1.1), (x + s * .055, 1.93, -1.1), (x + s * .035, 1.84, -1.1), (x + s * .075, 1.74, -1.1)], [.014, .026, .028, .030, .034], tag='laco', n=(0, 0, 1), f=.35, m=6) for s in (-1, 1)]
        [Q.curva([(x, 2.10, -1.07), (x + s * .07, 2.155, -1.07), (x + s * .135, 2.13, -1.07), (x + s * .12, 2.07, -1.07), (x + s * .05, 2.075, -1.07), (x, 2.10, -1.07)], [.010, .020, .024, .022, .014, .010],
            tag='laco', n=(0, 0, 1), f=.5, m=6) for s in (-1, 1)]
        Q.elip((x, 2.10, -1.05), (.030, .032, .03), tag='laco')
    poe(F, Vista(M, cam), {'verde': P_('#6a9a62', '#1c3a2a', .5), 'laco': P_('#c0604a', '#4a1a18', .5), '*': P_('#6a9a62')}, luz=(-.3, .8, .5), campo='#16302a', z=.001, alto=.006, sombras=False, lava=.35, vulto=.6)
    M = Massa(); Q = M.raiz
    # the god, greater than they
    e = 1.24; A = Q.em((0, .28, -.34), None, e)
    S = Gente(A, (0, .62, 0), (0, 1, .10), (.02, 0, 1), maoD=(-.305, 1.05, .24), maoE=(.24, .76, .34), cotD=(-1, -.7, -.1), cotE=(1, -.6, 0), cabeca=gira(.02, .10, .05), forte=1.06); S.alto = e
    S.tronco(nu=False); veste(S, 'tunica', 2, saia=False, manga=.8, cinto=None); S.bracos()
    B = cara(M, S, 'anciao', (.0, -.12)); cabeleira(B, 'longo', 4, tag='cas'); barba_viva(B, .045, 5)
    V_ = B.Q.em(); V_.grupo()                                            # (the veil drawn over the back of his head)
    V_.elip((0, .020, -.040), (.122, .146, .122), k=.02, tag='manto'); [V_.cap((s * .088, -.05, -.045), (s * .108, -.17, -.050), .046, .060, .04, 'manto') for s in (-1, 1)]; V_.elip((0, -.022, .085), (.101, .152, .128), k=.012, tira=True)
    for i in range(5):
        f = i / 4
        w = .106 + .014 * f
        V_.curva([(-w * 1.06, -.150, .004 - .03 * f), (-w * 1.04, .000, .012 - .040 * f), (-w * .74, .112 + .014 * f, .012 - .045 * f), (0, .150 + .014 * f, .010 - .05 * f),
            (w * .74, .112 + .014 * f, .012 - .045 * f), (w * 1.04, .000, .012 - .040 * f), (w * 1.06, -.150, .004 - .03 * f)], [.0050, .0062, .0066, .0062, .0066, .0062, .0050], k=.006, tag='manto', m=6)
    colo(S, 'tunica', 3)
    m = S.gola
    dobras(A, [m + (.13, .10, -.05), m + (.175, .005, .075), m + (.12, -.20, .17), m + (.02, -.34, .18), m + (-.10, -.42, .17)], [(1, 0, 0), (1, .2, 0), (.8, .5, .2), (.4, .9, .2), (.2, 1, .2)],
        [.10, .16, .20, .18, .16], 8, .016, 'manto', 4, frente=(0, 0, 1))
    dobras(A, [m + (-.13, .10, -.05), m + (-.18, -.03, .04), m + (-.19, -.24, .06), m + (-.17, -.44, .10)], [(1, 0, 0), (1, -.2, 0), (1, 0, .2), (1, 0, .2)], [.08, .13, .14, .14], 6, .016, 'manto', 6, frente=(0, 0, 1))
    c = A.dentro(mao(A, S.m['D'], S.m['D'] - S.c['D'], eixo=(-.25, 1, .25), lado=-1)); u = un((-.25, 1, .25)); L = A.em(); L.grupo(); L.cap(c - u * .10, c + u * .13, .0140, .0125, .004, 'madeira')
    [L.anel(c + u * t, .0135, .0035, mira(u), tag='ouro') for t in (-.09, .10, .13)]
    t = np.linspace(0, 1, 22); a = 2.55 - 3.75 * t; ce = c + u * .13 + v3(.095, .082, .02)
    H_ = np.stack([ce[0] + np.cos(a + .35) * .118 * (1 - .16 * t), ce[1] + np.sin(a + .35) * .128, ce[2] + 0 * t], 1); H_ = np.concatenate([[c + u * .12], H_])
    L.fio(H_, np.interp(np.linspace(0, 1, 23), [0, .12, .5, 1], [.010, .020, .026, .003]), .004, 'foice', (0, 0, 1), .26)
    mao(A, S.m['E'], S.m['E'] - S.c['E'], palma=(-.2, -.9, .4), lado=1, abre=.35)
    # the one who serves every other day, seated at the feast with the paper crown
    A = Q.em((-.50, .16, .16), None, .94)
    K = Gente(A, (0, .66, 0), (.04, 1, .02), (.42, 0, 1), maoD=(-.20, .90, .36), maoE=(.20, 1.10, .36), cotD=(-1, -.8, 0), cotE=(.6, -1, .3), cabeca=gira(.52, -.10, -.14), forte=.96); K.alto = .94
    K.tronco(nu=False); veste(K, 'tunica2', 7, saia=False, manga=.7, cinto=None); K.bracos()
    C = cara(M, K, 'jovem', (.05, .02), canto=5.5, puxoes=[((40, -30, 74), (19, 16, 26), (2., 4.4, 2.4)), ((32, 21, 80), (22, 9, 24), (0, 3.0, 0))]); colo(K, 'tunica2', 5); cabeleira(C, 'moco', 5)
    k = C.Q.em((0, .074, -.016), _rx(-.10) @ _rz(.10)); k.grupo()
    for i in range(24): a = 2 * pi * i / 24; w = v3(sin(a), 0, cos(a)); k.cap(w * .100 + v3(0, -.012, 0), w * .106 + v3(0, .030, 0), .0145, .0145, .002, 'papel', w, .16)
    for i in range(8): a = 2 * pi * i / 8 + .1; w = v3(sin(a), 0, cos(a)); k.cap(w * .105 + v3(0, .022, 0), w * .112 + v3(0, .080, 0), .034, .0015, .002, 'papel', w, .08); k.elip(w * .110 + v3(0, .030, 0), .0068, k=.001, tag='laco')
    c = A.dentro(mao(A, K.m['E'], K.m['E'] - K.c['E'], eixo=(.1, 1, .1), lado=1)); X = A.em(c, eixo_y((.12, 1, .1))); X.grupo(); X.cil((0, .038, 0), .034, .036, r1=.044, tag='ouro')
    X.cil((0, .080, 0), .038, .020, tag='ouro', tira=True); X.elip((0, .066, 0), (.040, .006, .040), k=.001, tag='vinho'); X.cap((0, .01, 0), (0, -.035, 0), .010, .010, tag='ouro')
    X.cil((0, -.045, 0), .032, .006, tag='ouro')
    mao(A, K.m['D'], K.m['D'] - K.c['D'], palma=(.1, -1, .2), lado=-1, abre=.3)
    # the master of the house, apron on, with the dish
    A = Q.em((.56, .16, .12), None, .98)
    G = Gente(A, (.10, .80, 0), (-.28, 1, .14), (-.62, 0, 1), maoD=(-.40, .98, .34), maoE=(-.12, .98, .52), cotD=(-1, -1, 0), cotE=(.8, -1, .2), cabeca=gira(-.66, .20, .18), forte=1.0); G.alto = .98
    G.tronco(nu=False); veste(G, 'tunica3', 11, saia=False, manga=.7, cinto=None); G.bracos()
    D = cara(M, G, 'heroi', (-.04, -.10), canto=2.4, puxoes=[((18, 21, 86), (12, 9, 22), (.8, 3.6, 0))]); cabeleira(D, 'homem', 8); colo(G, 'tunica3', 6); m = G.gola
    dobras(A, [m + (.16, -.02, -.04), m + (.09, -.07, .11), m + (-.03, -.22, .15), m + (-.08, -.40, .14)], [(.8, .5, 0), (.9, .3, 0), (1, .2, 0), (1, 0, 0)], [.07, .10, .12, .14], 5, .013, 'toga', 6, frente=(0, 0, 1))
    for l, s in (('D', -1), ('E', 1)): mao(A, G.m[l], G.m[l] - G.c[l], palma=(0, 1, .1), lado=s, abre=.35)
    d = A.em((G.m['D'] + G.m['E']) / 2 + (-.06, .035, .06), _rz(.04)); d.grupo(); d.cil((0, .010, 0), .150, .009, r1=.170, tag='ouro'); d.anel((0, .022, 0), .165, .008, _rx(pi / 2), tag='ouro')
    d.elip((0, .066, 0), (.100, .062, .070), k=.02, tag='assado'); d.elip((.075, .070, .02), (.045, .036, .036), k=.02, tag='assado')
    [d.cap((-.06, .06, s * .035), (-.135, .095, s * .040), .020, .011, .01, 'assado') for s in (-1, 1)]
    [d.elip((cos(a) * .128, .036, sin(a) * .115), .0225, k=.001, tag=('uva', 'fruta', 'verde')[i % 3]) for i, a in enumerate(np.linspace(-.4, pi + .4, 13))]
    # the table: cloth, bread, fruit, wax candles, the dice that are allowed today
    T = Q.em((0, .835, .62)); T.grupo(); T.caixa((0, 0, 0), (1.3, .022, .33), q=.012, tag='toalha'); T.caixa((0, -.2, .29), (1.3, .2, .02), q=.012, tag='toalha')
    panejado(Q, [(-1.1, .845, .955), (0, .845, .965), (1.1, .845, .955)], [(-1.1, .55, .99), (0, .55, 1.0), (1.1, .55, .99)], 26, (.010, .030), (), 'toalha', 5, bainha=None); Q.grupo()
    Q.fio([(x, .775 + .010 * sin(x * 9), 1.005) for x in np.linspace(-1.1, 1.1, 40)], .010, .003, 'laco')
    for x, z, h in ((-.22, .18, .16), (.205, .20, .20), (-.80, .1, .18), (.86, .15, .17)):
        T.grupo()
        T.cil((x, .034, z), .040, .010, tag='ouro', r1=.030)
        T.cap((x, .03, z), (x, .03 + h, z), .0165, .0150, .003, 'cera')
        T.fio([(x, .030 + h, z), (x + .004, .058 + h, z), (x - .002, .098 + h, z)], [.0085, .0135, .0010], .003, 'fogo')
    T.grupo(); [T.elip((x, .060, z), (.074, .046, .066), k=.01, tag='pao') for x, z in ((-.50, .16), (-.38, .23))]
    [T.cap((-.50 + cos(a) * .010, .105, .16 + sin(a) * .010), (-.50 + cos(a) * .070, .078, .16 + sin(a) * .062), .006, .006, .008, tira=True) for a in np.arange(0, 6.2, pi / 4)]
    T.grupo(); g = np.random.default_rng(4); T.cil((.03, .040, .17), .085, .020, r1=.120, tag='ouro')
    [T.elip((.03 + cos(i * 2.4) * .078 * sqrt(i / 14), .085 + .040 * (1 - i / 14), .17 + sin(i * 2.4) * .070 * sqrt(i / 14)), .0315, k=.002, tag=('fruta', 'maca', 'verde2')[i % 3]) for i in range(14)]
    cacho_uva(T, (.40, .115, .20), .17, .0175, .62, 'uva', 3, (.7, -.55, .3))
    for p, r in (((-.14, .043, .29), (.4, .2)), ((-.085, .043, .305), (-.5, .9))): dado(M, T.p(p), _ry(r[0]) @ _rx(pi / 2 * (r[1] > .5)), .036)
    V = Vista(M, cam); poe(F, V, pd(tunica=P_('#d9c79c', '#6e5430', .5), manto=P_('#3f6f86', '#132c3c', .5), tunica2=P_('#c8703c', '#58200e', .5), tunica3=P_('#f2ead8', '#94785a', .5),
        toga=P_('#8a2440', '#340a18', .5), toalha=P_('#efe4cc', '#8a6c4c', .5), papel=P_('#f2d98c', '#a4702c', .5), laco=P_('#b8332c', '#460e10', .5), cera=P_('#f8ecc8', '#c09448', .4),
        fogo=P_('#fff0b0', '#f0a038', .3), pao=P_('#d89a50', '#6e3a14', .5), assado=P_('#b86228', '#4a1c0a', .34), fruta=P_('#d8562c', '#64180c', .3), maca=P_('#b82c30', '#460a10', .28),
        verde2=P_('#a8b04c', '#3c4418', .34), verde=P_('#5c8a48', '#1c3418', .4), uva=P_('#6a3a7c', '#20102c', .24), vinho=P_('#7a1026', '#30040e', .14), barba=P_('#f2ebdd', '#8c7864',
            .46), cabelo=P_('#7a4a2a', '#2c140a', .44), cas=P_('#e4dccf', '#7c6c5c', .46), foice=P_('#f0c45c', '#a0681c', .24, 1), dado=P_('#fbf3e2', '#b4926e', .3), pinta=P_('#6a1420', '#2a060c',
            .3)), luz=(-.35, .60, .75), campo='#122420', z=.004, alto=.026, contra=((0, -.6, .3), '#ffb050', .28))
    for x, y, z, h in ((-.22, .835, .80, .28), (.205, .835, .82, .32)): q = cam.ponto((x, y + h, z)); halo(F, q[0], q[1], .055, '#ffcf70', .42)
    B.pinta(F, V, 'cabelo', lambda l: np.ones(len(l)), '#ffffff', 0) if False else None; [b.pinta(F, V, 'pele', mancha((40, -28, 74), (18, 14, 28)), '#ff7c64', .36) for b in (B, C, D)]; return acaba_pintura(F)


# ------------------------------ fortuna ------------------------------
def fortuna():
    """Blindfolded, she sets the great wheel turning; the horn of plenty on one arm, the rudder of the world leaning behind her."""
    F = folha_nova('#0f4e58', '#08222e', 54, centro=(.36, .60, .36, '#2f8a8c')); cam = Camera((-.15, 1.45, 5.0), (.03, 1.45, 0), 14.7)
    # (rings of the sphere, cut in the field)
    X, Y = grade(F); d = np.hypot(X - .40, Y - .50); k = np.exp(-((d - .40) / .004) ** 2) * .5 + np.exp(-((d - .425) / .002) ** 2) * .4; F.z += .0012 * k
    F.c += (lin(hexa('#6ab0a8')) - F.c) * (k * .35)[..., None]
    M = Massa(); Q = M.raiz                                              # (the rudder)
    R_ = Q.em((-.545, 1.42, -.30), _rz(.13)); R_.grupo(); R_.cap((0, -.9, 0), (0, .80, 0), .026, .022, tag='madeira'); R_.cap((-.10, .72, 0), (.10, .76, 0), .018, .016, tag='madeira')
    [R_.caixa((-.115 + .0 * i, -.50 - .10 * i + .0, 0), (.12 - .012 * i, .046, .016), _rz(.05), .010, tag='madeira') for i in range(6)]
    [R_.anel((0, y, 0), .028, .008, _rx(pi / 2), tag='ouro') for y in (.60, .40, -.40)]
    poe(F, Vista(M, cam), pd(madeira=P_('#7aa09a', '#1c4a50', .5), ouro=P_('#9ab49a', '#2c5a58', .4)), campo='#0c343e', z=.001, alto=.008, lava=.20, vulto=.7)
    M = Massa(); Q = M.raiz
    G = Gente(Q, (-.10, .97, 0), (-.02, 1, .02), (.30, 0, 1), maoE=(.44, 1.62, .33), maoD=(-.28, 1.20, .22), cotE=(1, -.8, .1), cotD=(-1, -.8, -.2), peE=(.05, .12, .22), peD=(-.18, .12, .0), cabeca=gira(.30, -.02, .10), forte=.86)
    G.tronco(nu=False); veste(G, 'tunica', 3, manga=.42, n=13, r=.011, saia=False); G.bracos(); G.pernas(); saia3(G, .94, 30, 'tunica', 9, (-.16, 0, 0), .017, 1.35, barra='ouro')
    B = cara(M, G, 'dama'); colar(B, conta='gema'); C = B.Q; C.grupo()              # (the band over her eyes, and its ends in the wind of the wheel)
    for i in range(6): y = .030 - .0115 * i; C.fio([(sin(a) * (.0815 + .001 * (i % 2)), y + .016 * (1 - cos(a)) * .6, -.014 + cos(a) * (.1075 + .002 * (i % 2) - .0016 * abs(i - 2.5))) for a in np.linspace(-pi, pi, 41)], .0082, .005, 'venda')
    for s, dy in ((-1, .03), (-1, -.05)):
        for j in (-1, 0, 1):
            C.curva([(-.040, .040, -.112), (-.095, .046 + dy * .4 + .008 * j, -.120), (-.150, .030 + dy + .013 * j, -.110), (-.205, .055 + dy * 1.2 + .016 * j, -.115), (-.270, .036 + dy * 1.8 + .020 * j, -.110)],
                [.007, .0095, .0110, .0110, .006], k=.006, tag='venda', m=5)
    m = G.gola
    dobras(Q, [m + (-.17, -.03, -.03), m + (-.10, -.08, .11), m + (.02, -.24, .15), m + (.12, -.42, .13), m + (.15, -.52, .06)], [(.6, .8, 0), (.7, .7, 0), (.6, .8, 0), (.5, .9, 0), (.4, 1, 0)],
        [.06, .09, .11, .13, .15], 6, .012, 'manto', 4, frente=(0, 0, 1))
    panejado(Q, [m + (-.16, -.03, -.09), m + (-.24, -.10, -.10)], [(-.60, 1.14, -.22), (-.94, .92, -.22), (-.86, .52, -.22)], 9, (.018, .042), ((.5, (-.10, .05, 0)),), 'manto', 7, bainha='ouro')
    # the wheel
    W = Q.em((.40, 1.02, .30), _ry(.34) @ _rz(.20)); r = .57; W.grupo(); W.anel((0, 0, 0), r, .036, k=.004, tag='ouro'); W.anel((0, 0, .030), r + .008, .0130, k=.004, tag='ouro')
    W.anel((0, 0, .026), r - .036, .0100, k=.004, tag='ouro'); W.anel((0, 0, 0), .135, .026, k=.004, tag='ouro'); W.elip((0, 0, .015), (.090, .090, .060), k=.01, tag='ouro')
    W.anel((0, 0, .055), .048, .0100, k=.004, tag='ouro'); W.elip((0, 0, .072), .026, k=.004, tag='gema')
    for i in range(8):
        a = 2 * pi * i / 8; u = v3(cos(a), sin(a), 0); w = v3(-sin(a), cos(a), 0); W.grupo(); W.cap(u * .10, u * (r - .02), .021, .0165, .006, 'ouro')
        [W.elip(u * t, (.030, .030, .028), k=.006, tag='ouro') for t in (.20, .33, .45)]; W.cap(u * (r + .02), u * (r + .115), .0165, .0120, .006, 'ouro')
        W.elip(u * (r + .125), (.024,) * 3, k=.006, tag='ouro'); W.elip(u * (r) + v3(0, 0, .036), (.0165, .0165, .012), k=.002, tag='gema')
        for s in (-1, 1): b = u * r + v3(0, 0, .034); a2 = a + s * pi / 16 * 1.0; W.elip(v3(cos(a2) * r, sin(a2) * r, .034), (.0085, .0085, .007), k=.002, tag='ouro')
    p = W.dentro(G.m['E']); c = mao(Q, G.m['E'], G.m['E'] - G.c['E'], palma=(-.1, -.75, -.65), lado=1, abre=.30)
    # the horn: it curls under her arm and pours fruit, ears of wheat and coin
    H_ = curva3([(-.13, 1.02, .30), (-.24, 1.00, .30), (-.36, 1.08, .28), (-.42, 1.24, .26), (-.41, 1.42, .26), (-.36, 1.56, .28)], 7); q = np.linspace(0, 1, len(H_)); Q.grupo(); Q.fio(H_, .014 + .082 * q ** 1.35, .01, 'ouro')
    for i in range(1, len(H_) - 1, 2): t = un(H_[i + 1] - H_[i - 1]); R0 = .014 + .082 * q[i] ** 1.35; Q.anel(H_[i], R0, .0065, mira(t), .004, 'ouro')
    t = un(H_[-1] - H_[-3]); Q.anel(H_[-1], .100, .0150, mira(t), .006, 'ouro'); g = np.random.default_rng(9); o = H_[-1] + t * .03; a_ = un(np.cross(t, (0, 0, 1))); b_ = np.cross(t, a_); Q.grupo()
    for i in range(20):
        rr_ = .090 * sqrt((i + .5) / 20)
        w = i * 2.4
        Q.elip(o + a_ * cos(w) * rr_ + b_ * sin(w) * rr_ + t * (.055 - rr_ * .45), (.030, .030, .030) if i % 4 else (.026, .036, .026), k=.001, tag=('fruta', 'maca', 'verde2', 'uva')[i % 4])
    for i in range(7):
        w = -1.1 + 2.2 * i / 6
        u = un(t + a_ * sin(w) * .9 + v3(0, 0, .1))
        e0 = o + u * .07
        Q.fio([e0, e0 + u * .14], .0035, .002, 'trigo')
        [Q.cap(e0 + u * (.10 + .014 * j) + un(np.cross(u, (0, 0, 1))) * s * .008, e0 + u * (.122 + .014 * j) + un(np.cross(u, (0, 0, 1))) * s * .012, .0062, .0020, .002, 'trigo') for j in range(6) for s in (-1, 1)]
    for i in range(9): f = i / 8; Q.elip((-.36 - .10 * sin(f * 3) - .02 * i + g.normal(0, .02), 1.46 - .10 * i, .40 + .02 * (i % 3)), (.030, .030, .007), gira(*g.uniform(-.9, .9, 3)), .001, 'moeda')
    mao(Q, G.m['D'], G.m['D'] - G.c['D'], palma=(-.9, .35, .3), lado=-1, abre=.25)
    V = Vista(M, cam)
    poe(F, V, pd(tunica=P_('#f4e8d6', '#8a7468', .5), manto=P_('#c0503c', '#4c1214', .5), venda=P_('#a82434', '#3c0812', .5), gema=P_('#b02838', '#40060e', .16), cabelo=P_('#b0642c', '#40190a', .42),
        fruta=P_('#e0762c', '#6a240c', .3), maca=P_('#c02c30', '#4a0a10', .28), verde2=P_('#a8b04c', '#3c4418', .34), uva=P_('#7a3a80', '#260f30', .24), trigo=P_('#ecc060', '#8a561c', .4),
        moeda=P_('#f0c45c', '#a0681c', .24, 1)), luz=(-.5, .6, .65), campo='#0a2c36', z=.004, alto=.026)
    B.pinta(F, V, 'pele', mancha((40, -28, 74), (18, 14, 28)), '#ff7c70', .34); return acaba_pintura(F)


# ------------------------------ sibila ------------------------------
def rolo(Q, a, b, r=.022, tag='papiro', fecho='madeira'):
    """A book roll, its sheet wound on a rod."""
    a, b = v3(a), v3(b); d = un(b - a); Q.grupo(); Q.cap(a, b, r, r, .002, tag); [Q.caixa(p + d * s * r * .9, (r * 2, r * 2, r), mira(d), .001, tira=True) for p, s in ((a, -1), (b, 1))] if False else None
    for p, s in ((a, -1), (b, 1)): Q.cap(p, p + d * s * r * 1.5, r * .35, r * .35, .002, fecho); Q.elip(p + d * s * r * 1.7, r * .55, k=.002, tag=fecho); [Q.anel(p + d * s * r * .55, r * t, r * .10, mira(d), .001, tag) for t in (.82, .56)]
    Q.fio([(a + b) / 2 + un(np.cross(d, (.1, .2, 1))) * r * 1.04 * cos(t) + np.cross(d, un(np.cross(d, (.1, .2, 1)))) * r * 1.04 * sin(t) for t in np.linspace(0, 2 * pi, 15)], r * .13, .001, 'laco')


def sibila():
    """At the mouth of the cave: the books already burn on her left; three are pressed to her breast, and the oak leaves with their words fly."""
    F = folha_nova('#3c4a34', '#10160f', 55, centro=(.10, .22, .30, '#e07a24')); cam = Camera((-.05, 1.52, 4.6), (-.01, 1.455, 0), 14.6); g = np.random.default_rng(7)
    X, Y = grade(F); q = np.exp(-(((X - .47) / .21) ** 2 + ((Y - .60) / .27) ** 2) ** 1.4)[..., None]; F.c += (lin(hexa('#7f9a78')) - F.c) * q * .75
    M = Massa(); Q = M.raiz; Q.grupo(.030, (5, 7, 5), 4)                  # (the cave's lips: great rocks round the opening)
    for a in np.linspace(-.35, pi + .35, 15):
        r = g.uniform(.26, .42)
        Q.elip((.07 + cos(a) * (.98 + .06 * sin(a * 5)), 1.32 + sin(a) * (.88 + .05 * cos(a * 4)), -.55 + g.uniform(-.1, .2)), (r * 1.05, r * 1.0, r * .8), gira(*g.uniform(-.6, .6, 3)), .035, 'rocha')
    for x, y, r in ((-1.05, .45, .42), (-.95, .80, .34), (1.05, .42, .45), (1.0, .85, .34), (-.55, .15, .3), (.6, .12, .3)): Q.elip((x, y, -.35), (r, r * .9, r * .7), gira(*g.uniform(-.5, .5, 3)), .03, 'rocha')
    poe(F, Vista(M, cam), {'rocha': P_('#7a7862', '#22261c', .6), '*': P_('#7a7862')}, luz=(-.5, -.1, .7), campo='#141a12', z=.001, alto=.012, contra=((-.5, -.7, .3), '#ff8a30', .55), lava=.22, vulto=.8)
    pe = lambda alto, w: lambda x: (.150 + .05 * np.abs(x - .13), alto * np.exp(-(np.abs(x - .115) / w) ** 3))
    labaredas(F, [(pe(.58, .16), .085, ('#8a2410', '#e05a1a', '#f49a3c'), .92), (pe(.42, .14), .060, ('#d8521a', '#ffb244', '#fff0b4'), .97)], .006, 5)
    M = Massa(); Q = M.raiz                                              # (the books that burn)
    for i, (a, b) in enumerate((((-.62, 1.09, .30), (-.28, 1.15, .34)), ((-.54, 1.19, .22), (-.20, 1.09, .22)), ((-.47, 1.23, .36), (-.33, 1.05, .44)))): rolo(Q, a, b, .040, 'queimado', 'breu')
    Q.grupo(.02, (9, 9, 9), 3); [Q.elip(p, q, k=.04, tag='rocha') for p, q in (((-.47, .89, .15), (.26, .15, .2)), ((-.27, .83, .1), (.2, .14, .2)), ((-.65, .81, .2), (.2, .2, .2)))]
    G = Gente(Q, (.13, .97, 0), (.03, 1, .03), (-.22, 0, 1), maoD=(.01, 1.26, .25), maoE=(.15, 1.16, .27), cotD=(-1, -1, 0), cotE=(1, -1, 0), cabeca=gira(-.42, -.10, -.10), forte=.90)
    G.tronco(nu=False); veste(G, 'tunica', 3, manga=.8, n=13, r=.011, saia=False); G.bracos(); G.pernas(); saia3(G, .95, 28, 'tunica', 9, (.14, 0, 0), .017, 1.2)
    B = cara(M, G, 'velha', (-.10, .10), boca=4.5); dentes(B, B.C['H'], 4.5); colar(B); C = B.Q; C.grupo()
    for s in (-1, 1):                                                      # (locks that the wind of the god takes)
        for i in range(9):
            f = i / 8
            y = .05 - .10 * f
            C.curva([(s * .074, y, -.02 - .03 * f), (s * .10 + .05, y - .02, -.05), (s * .10 + .12 + .03 * f, y + .02 - .03 * (i % 2), -.06), (s * .09 + .20 + .02 * f, y - .015 + .03 * (i % 3), -.05),
                (s * .08 + .27 + g.uniform(0, .05), y + .02 + .03 * (i % 2), -.06)], [.0075, .0090, .0080, .0060, .0015], k=.004, tag='cabelo', m=5)
    C.grupo(); C.fio([(sin(a) * .0865, .074 - .006 * cos(a), -.014 + cos(a) * .1035) for a in np.linspace(-pi, pi, 33)], .0062, .002, 'ouro')
    m = G.gola                                                           # (the saffron veil over the shoulders, blown to the right)
    dobras(Q, [m + (-.19, -.05, .00), m + (-.10, -.09, .12), m + (.04, -.10, .14), m + (.17, -.04, .06)], [(0, 1, .2), (0, 1, .3), (0, 1, .3), (0, 1, .1)], [.10, .12, .12, .11], 6, .014, 'manto', 3, frente=(0, .2, 1))
    panejado(Q, [m + (.12, .00, -.08), m + (.20, -.08, -.08), m + (.20, -.28, -.10)], [(.86, 1.70, -.2), (1.02, 1.34, -.2), (.86, .86, -.2)], 12, (.020, .044), ((.5, (0, .06, 0)),), 'manto', 7, bainha='ouro')
    panejado(Q, [m + (-.18, -.05, .02), m + (-.20, -.16, .02)], [(-.30, .82, .02), (-.18, .70, .06)], 5, (.016, .030), (), 'manto', 8)
    for i, (x, t) in enumerate(((-.075, .16), (.0, .0), (.075, -.14))): u = _rz(t) @ v3(0, 1, 0); p = v3(.075 + x, 1.265, .205 + .02 * (i == 1)); rolo(Q, p - u * .155, p + u * .165, .036)
    c = mao(Q, G.m['D'], v3(1, .15, .05), palma=(.0, .1, -1), lado=-1, abre=.25); c = mao(Q, G.m['E'], v3(-1, .25, .05), palma=(0, .1, -1), lado=1, abre=.25)
    Q.grupo()                                                            # (the leaves)
    for i in range(26):
        x, y = g.uniform(.06, .76), g.uniform(.12, .86)
        d = g.uniform(3.4, 4.6)
        p = cam.raio(x, y, d)
        (abs(x - .40) < .12 and .30 < y < .82) or folha3(Q, p, un(g.normal(size=3) + (.8, .3, 0)), .095, .042, un(g.normal(size=3) * .6 + (0, 0, 1.2)), 'folha', g.uniform(.2, .8))
    V = Vista(M, cam)
    poe(F, V, pd(tunica=P_('#d8d2c0', '#5c5c4c', .5), manto=P_('#d89430', '#5e300c', .5), rocha=P_('#7a7058', '#22200f', .6), papiro=P_('#f6e6bc', '#a4743c', .5), queimado=P_('#9a5a28', '#2c0f06', .5),
        fogo=P_('#ffd070', '#f07a1c', .35), fogo2=P_('#ff9438', '#b83c10', .35), cabelo=P_('#6a6258', '#221c18', .44), sobr=P_('#4c4238', '#1c1612', .5), laco=P_('#a82c24', '#3c0a0c', .5),
        folha=P_('#c8a648', '#5a3c14', .5), pele=P_('#efd9bc', '#8a5c3c', .42)), luz=(-.55, .35, .75), campo='#131a10', z=.004, alto=.026, contra=((-.7, -.6, .25), '#ff8a30', .60))
    labaredas(F, [(pe(.17, .15), .050, ('#d8521a', '#ffb244', '#fff0b4'), .80)], .005, 6)
    halo(F, .125, .34, .17, '#ff9a3c', .20); pontinhos(F, 46, 5, '#ffc860', lambda x, y: max(0, .8 - x * 1.6) * (y > .25)); return acaba_pintura(F)


# ------------------------------ flora ------------------------------
def flora():
    """She walks out of winter: from her lap the flowers fall, the field behind her is already in bloom, before her the snow has not heard."""
    F = folha_nova('#2f7a78', '#123c44', 56, centro=(.26, .62, .34, '#6fb49a')); X, Y = grade(F); k = suave(.42, .80, X + .10 * (Y - .5)); F.c += (lin(hexa('#5f86a8')) - F.c) * (k * .75)[..., None]
    d = np.hypot(X - .245, Y - .600); q = np.clip((.165 - d) * F.px * .6 + .5, 0, 1); F.c += (lin(hexa('#f7dc9a')) - F.c) * (q * .80 + (1 - q) * np.exp(-((d - .165) / .10)) * .34)[..., None]; F.z += .0012 * q
    cam = Camera((.05, 1.42, 5.6), (-.05, 1.385, 0), 13.0); g = np.random.default_rng(11); inv = lambda x: float(suave(.12, .40, x))
    M = Massa(); Q = M.raiz; Q.grupo(.02, (6, 6, 6), 3)                   # (hills: green behind her, white ahead)
    for x, y, r in ((-1.3, .25, .85), (-.6, .10, .75), (-.95, .55, .5)): Q.elip((x, y, -3), (r * 1.3, r * .7, .5), k=.1, tag='colina')
    for x, y, r in ((.62, .42, .70), (1.2, .62, .75)): Q.elip((x, y, -3), (r * 1.3, r * .7, .5), k=.1, tag='neve')
    for i in range(90): x, y = g.uniform(-1.4, -.05), g.uniform(.45, 1.12); y < 1.05 - .5 * abs(x + 1.) and flor3(Q, (x, y, -2.45 + .25 * (1.1 - y)), (0, .3, 1), g.uniform(.026, .040), ('flor2', 'flor', 'flor3')[i % 3], g=i)
    for x, h in ((.52, 1.02), (.86, 1.30)):
        Q.grupo()
        Q.cap((x, .5, -2.7), (x + .02, .5 + h, -2.7), .046, .014, tag='seco')
        [Q.curva([(x, .5 + h * t, -2.7), (x + s * .12, .5 + h * t + .10, -2.7), (x + s * .2, .5 + h * t + .24, -2.7)], [.024, .015, .004], k=.01, tag='seco', m=4) for t, s in ((.45, 1), (.55, -1), (.68, 1), (.78, -1))]
    for x, h in ((-.62, 1.16), (-1.02, .92)):
        Q.grupo(); Q.cap((x, .5, -2.7), (x + .02, .6 + h, -2.7), .04, .02, tag='seco')
        [Q.elip((x + cos(a) * .30 * q, .72 + h + sin(a) * .22 * q, -2.6 + .1 * q), .105, k=.02, tag='copa') for a, q in zip(np.arange(13) * 2.4, np.sqrt((np.arange(13) + .5) / 13))]
        [flor3(Q, (x + cos(a) * .36 * q, .72 + h + sin(a) * .29 * q, -2.42), (0, .1, 1), .050, ('flor2', 'flor', 'flor2')[i % 3], g=i) for i, (a, q) in enumerate(zip(np.arange(30) * 2.4 + .5, np.sqrt((np.arange(30) + .5) / 30)))]
    poe(F, Vista(M, cam), {'colina': P_('#6fa468', '#1f5648', .5), 'neve': P_('#d6e6ee', '#4a6c88', .5), 'seco': P_('#4c5464', '#1c2c3c', .5), 'copa': P_('#8abf78', '#2c6a50', .5),
        'flor2': P_('#f0b8c0', '#8a5a70', .5), 'flor': P_('#d86a80', '#7a3450', .5), 'flor3': P_('#e8c060', '#7a6a38', .5), 'ouro': P_('#f0d890', '#8a7a4a'), '*': P_('#6fa468')}, luz=(-.5, .7, .6),
        campo='#1c5454', z=.001, alto=.007, sombras=False, lava=.24, vulto=.6)
    M = Massa(); Q = M.raiz
    Q.grupo(.012, (14, 14, 14), 3); Q.elip((-.55, -.02, .10), (1.0, .17, .9), k=.05, tag='relva'); Q.elip((1.0, -.03, .15), (.80, .19, .9), k=.05, tag='neve')
    Q.grupo()
    for i in range(150):                                                   # (grass and flowers where she has passed)
        x = g.uniform(-1.05, .26); z = g.uniform(.1, .75); y = .14 - .10 * abs(x + .55) ** 2; h = g.uniform(.05, .13)
        if i % 2: Q.fio([(x, y - .03, z), (x + g.normal(0, .015), y + h * .7, z), (x + g.normal(0, .04), y + h * 1.25, z)], [.0085, .0070, .0012], .002, 'relva2')
        else: Q.fio([(x, y - .02, z), (x, y + h, z)], .0045, .002, 'relva2'); flor3(Q, (x, y + h, z), (g.normal(0, .3), .5, 1), g.uniform(.022, .036), ('flor', 'flor2', 'flor3')[i % 3], g=g.uniform(0, 6))
    for i in range(9): x = .50 + .085 * i; Q.fio([(x, .14, .35 + .05 * (i % 3)), (x + .02, .24 + .03 * (i % 2), .36), (x + .05, .29, .36)], [.004, .003, .001], .002, 'seco')
    G = Gente(Q, (-.03, .96, 0), (.06, 1, .05), (.55, 0, 1), maoE=(.24, 1.08, .27), maoD=(-.40, 1.31, .20), cotE=(1, -1, .1), cotD=(-1, -.7, -.2), peE=(.21, .18, .20), peD=(-.23, .19, -.12),
        joE=(.2, 0, 1), cabeca=gira(.42, .02, .12), forte=.84, bacia=(.8, 0, .9))
    G.tronco(nu=False); veste(G, 'tunica', 3, manga=.40, n=13, r=.010, saia=False); G.bracos(); G.pernas(); saia3(G, .90, 34, 'tunica', 9, (-.24, .02, 0), .015, 1.5); G.pes(sola='sola', cano=0)
    B = cara(M, G, 'dama', (.05, -.06), boca=0, canto=5.6, puxoes=[((40, -30, 74), (18, 15, 26), (1.4, 3.2, 2.2)), ((33, 22, 80), (22, 9, 24), (0, 2.6, 0))]); colar(B, conta='flor2'); C = B.Q; C.grupo()
    for i in range(13):
        f = i / 12
        C.curva([(.02 - .05 * f, .06 - .10 * f, -.11), (-.07 - .02 * f, .03 - .09 * f, -.15), (-.15, .00 - .12 * f + .02 * (i % 2), -.16), (-.23 - .04 * (i % 3), -.02 - .13 * f, -.15),
            (-.31 - .05 * (i % 2), .01 - .16 * f, -.16)], [.0080, .0100, .0092, .0070, .0015], k=.004, tag='cabelo', m=5)
    for i in range(15):
        a = -2.1 + 4.2 * i / 14
        flor3(C, (sin(a) * .090, .076 + .004 * (i % 2), -.014 + cos(a) * .108), (sin(a), .35, cos(a)), .021 + .006 * (i % 2), ('flor', 'flor3', 'flor2')[i % 3], g=i)
        folha3(C, (sin(a + .14) * .088, .066, -.014 + cos(a + .14) * .105), (sin(a) * .3, -.5 if i % 2 else 1, .2), .032, .016, (sin(a), .2, cos(a)), 'folha')
    # the lap: her mantle gathered in the left hand, full
    m = G.h; cc = (m + G.m['E']) / 2 + v3(-.05, .03, .10); S = Q.em(tag='manto'); S.grupo(); S.elip(cc + (0, -.045, -.025), (.165, .095, .085), k=.02); p0, p1 = m + v3(-.15, .13, .08), G.m['E'] + v3(.02, .0, .02)
    for i in range(9):
        f = i / 8
        S.curva([p0 + (.012 * f, -.012 * i, 0), cc + (-.135 + .02 * f, -.050 - .055 * f, .055), cc + (-.02, -.062 - .110 * f, .100 - .040 * f), cc + (.115 - .01 * f, -.048 - .060 * f, .060),
            p1 + (-.012 * f, -.010 * i, 0)], [.006, .0105, .0125, .0105, .006], k=.0045, m=7)
    Q.grupo()
    for i in range(34):
        r = .125 * sqrt((i + .5) / 34)
        w = i * 2.4
        flor3(Q, cc + v3(cos(w) * r * 1.15, .04 + sin(w) * r * .55 + .02 * (1 - r / .125), .035 * (1 - r / .125) + .03), (cos(w) * .5, .6 + .3 * sin(w), 1), .031, ('flor', 'flor2', 'flor3')[i % 3], g=i)
    panejado(Q, [G.gola + (-.14, -.02, -.08), G.gola + (-.18, -.14, -.09)], [(-.62, 1.52, -.2), (-.86, 1.24, -.2), (-.72, .96, -.2)], 8, (.014, .034), ((.5, (-.04, .08, 0)),), 'manto', 7)
    mao(Q, G.m['E'], G.m['E'] - G.c['E'], palma=(-.6, -.4, -.6), lado=1, abre=.15); c = mao(Q, G.m['D'], G.m['D'] - G.c['D'], palma=(-.2, -.75, .6), lado=-1, abre=.8); Q.grupo()
    for i in range(24): t = i / 23; p = c + v3(-.02 - .10 * sin(t * 4) + g.normal(0, .035), -.05 - .92 * t, .06 + g.normal(0, .05)); flor3(Q, p, g.normal(size=3) * .7 + (0, 0, 1), g.uniform(.020, .032), ('flor', 'flor2', 'flor3')[i % 3], g=i)
    V = Vista(M, cam)
    poe(F, V, pd(tunica=P_('#fbf0dc', '#a8907c', .5), manto=P_('#e8a0a4', '#7c3c50', .5), flor=P_('#e2506a', '#6c1430', .42), flor2=P_('#fbeef0', '#b48c9c', .42), flor3=P_('#f4b43c', '#8a4c14', .42),
        relva=P_('#5c9a52', '#1c4a34', .5), relva2=P_('#8ac060', '#2a5a34', .5), neve=P_('#f0f6fa', '#6c90b0', .44), seco=P_('#6c5c54', '#28282e', .5), cabelo=P_('#c87c34', '#4c200c', .42)),
        luz=(-.45, .6, .7), campo='#144248', z=.004, alto=.024)
    B.pinta(F, V, 'pele', mancha((40, -28, 74), (18, 14, 28)), '#ff7c78', .42); petal_ = [(g.uniform(.46, .77), g.uniform(.10, .86), g.uniform(.0014, .0042)) for _ in range(90)]
    m = F.mascara(lambda c, p: [c.drawCircle(x, y, q, p) for x, y, q in petal_]); F.pinta(m, '#eef4fa', .85, .5); F.poe(m, .0008, 'redondo', .001, 'soma'); return acaba_pintura(F)


# ------------------------------ auriga ------------------------------
_CAV = {}
def cavalo_vivo(M, o, R=None, e=1., patas=((0, 0, 0), (0, 0, 0)), pesc=(0, 0, 0), cab=(0, 0), nome='pelo'):
    """The fore half of our horse (romano_cavalo.npz: the clay of arte/gente/cavalo at rest, 1.48 m at the withers, the head towards +z, cut behind the
    girth), set moving. patas: for its left and its right leg (the arm lifted forward, the knee bent back, the fetlock bent back); pesc: the neck
    (turned to its left, down, to a side); cab: the head on it (turned, down). → a function that lays a line of points on its skin."""
    if not _CAV: d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'romano_cavalo.npz')); _CAV.update(v=d['v'] / 12000., f=d['f'].astype(np.int32), m=d['m'].astype(int), c=d['c'] / 255.)
    v = _CAV['v'].copy(); x, y, z = _CAV['v'].T
    def vira(c, R_, w): nonlocal v; q = (v - c) @ R_.T + c; v = v + (q - v) * w[:, None]
    for s, (a, b, c_) in zip((1, -1), patas):
        lado = suave(.0, .05, s * x) * suave(.28, .36, z) * suave(.78, .72, z)
        for (px, py, pz), t, lar in (((.112, .180, .490), c_, .05), ((.116, .446, .492), b, .06), ((.142, .84, .50), -a, .13)): vira(v3(s * px, py, pz), _rx(t), lado * suave(py + lar * .5, py - lar, y))
    for i, (py, pz) in enumerate(((1.36, .60), (1.54, .74), (1.72, .85), (1.88, .95))):   # (the neck, joint by joint, from the head down)
        i = 3 - i; py, pz = ((1.36, .60), (1.54, .74), (1.72, .85), (1.88, .95))[i]; u = (y - py) * .82 + (z - pz) * .57; k = (gira(*(v3(pesc) * .28)) if i < 3 else gira(cab[0], cab[1]))
        vira(v3(0, py, pz), k, suave(-.10, .10, u) * suave(.95, 1.05, y))
    R = np.eye(3) if R is None else R; w = lambda p: np.asarray(p) @ R.T * e + v3(o); pele = _CAV['m'] == 0; crina = pele & (_CAV['c'] < .20); tag = np.where(_CAV['m'] == 2, 2, np.where((_CAV['m'] == 1), 1, np.where((y < .075), 3, 0)))
    q = Rede(w(v), _CAV['f'], _CAV['v'], tag, lambda l, m: np.array([nome, 'crina' + nome[-1], 'olho-c', 'casco-c'], object)[m]); poe_rede(M, q)
    from scipy.spatial import cKDTree; i = np.flatnonzero(pele); T = cKDTree(_CAV['v'][i])
    def cola(P, fora=.006): j = i[T.query(np.asarray(P, float))[1]]; return q.v[j] + q.n[j] * fora * e
    return cola


def arreio(Q, cola, e=1., tag='couro', orla='ouro', penacho=None, topo=None):
    """The bridle, the breast strap and the plume, laid on the horse's own skin."""
    Q.grupo(); ey, ez = v3(-.07, -.02, .0), 0; cE, cD = v3(.05, 1.745, 1.165), v3(.19, 1.735, 1.105)   # (its eyes at rest: the head looks a little to its left)
    X_ = un(cE - cD) * -1; C = (cE + cD) / 2; baixo = un(v3(.115, 1.45, 1.30) - C); baixo = un(baixo - X_ * (baixo @ X_)); fr = np.cross(X_, baixo); fr = fr if fr[2] > 0 else -fr; H = lambda a, b, c: C + X_ * a + baixo * b + fr * c
    tira = lambda P, r, t=tag, m=6: Q.fio(nd.gaussian_filter1d(cola(curva3(P, m)), .8, axis=0, mode='nearest'), r * e, .002 * e, t)
    for y, a, c in ((.215, .075, .09), (-.060, .098, .08)): tira([H(-a, y, -.10), H(-a, y, -.02), H(-a * .5, y, c), H(0, y, c + .02), H(a * .5, y, c), H(a, y, -.02), H(a, y, -.10)], .0085)
    for s in (-1, 1):
        tira([H(s * .10, -.10, -.05), H(s * .11, .05, -.06), H(s * .09, .17, -.05), H(s * .05, .30, -.03)], .0085)
        [Q.elip(cola([H(s * a, b, c)], .010)[0], .0165 * e, k=.002, tag=orla) for a, b, c in ((.09, .215, -.03), (.10, -.06, -.02), (.05, .30, -.03))]
    tira([H(0, -.05, .1), H(0, .08, .1), H(0, .2, .1)], .0075); Q.elip(cola([H(0, -.055, .1)], .012)[0], .022 * e, k=.002, tag=orla)
    for y, r in ((1.12, .020), (1.075, .020)): tira([(-.24, y + .10, .35), (-.23, y + .04, .55), (-.12, y, .78), (0, y - .02, .82), (.12, y, .78), (.23, y + .04, .55), (.24, y + .10, .35)], r)
    for x in np.linspace(-.16, .16, 6): Q.elip(cola([(x, 1.09, .8)], .020)[0], (.017 * e, .024 * e, .012 * e), k=.002, tag=orla)


def auriga():
    """Four horses round the turning post: seen from the sand, a breath before they pass."""
    F = folha_nova('#2c6a9c', '#8a6a3c', 57, meio='#6a8a9a', centro=(.44, .40, .34, '#d8b070')); g = np.random.default_rng(12); cam = Camera((.35, 1.12, 7.0), (.02, 1.47, 0), 19.8)
    # the tiers and their people, very low
    M = Massa(); Q = M.raiz; Q.grupo()
    for j in range(5):
        y = 1.95 + .145 * j; Q.cap((-1.7, y - .07, -6 - .1 * j), (1.9, y - .07 + .05, -6 - .1 * j), .022, .022, .004, 'arqui')
        for i in range(34):
            x = -1.65 + .104 * i + g.normal(0, .015)
            yy = y + .015 * (x + 1.7) * .9
            Q.elip((x, yy + .035, -5.9 - .1 * j), (.026, .032, .026), k=.004, tag='povo')
            Q.elip((x, yy - .025, -5.95 - .1 * j), (.042, .045, .03), k=.01, tag='povo')
            g.random() < .3 and Q.cap((x + .03, yy, -5.9 - .1 * j), (x + .045, yy + .08, -5.9 - .1 * j), .011, .009, .004, 'povo')
    poe(F, Vista(M, cam), {'arqui': P_('#9fb0b0', '#5c7c8c', .5), 'povo': P_('#c0b898', '#5a7a8c', .5), '*': P_('#9fb0b0')}, luz=(-.5, .7, .5), campo='#5a86a4', z=.001, alto=.004, sombras=False, lava=.45, vulto=.5)
    # the post they turn: three gilt cones on their base
    M = Massa(); Q = M.raiz; Q.grupo(); Q.cil((-.92, 1.10, -2.2), .46, .62, tag='marmore'); [Q.anel((-.92, y, -2.2), .46, .032, _rx(pi / 2), .01, 'marmore') for y in (1.72, 1.52)]
    for x, z, h in ((-1.20, -2.15, 2.98), (-.92, -2.0, 3.10), (-.64, -2.2, 2.98)):
        Q.grupo()
        Q.cap((x, 1.74, z), (x, h - .05, z), .140, .034, .01, 'ouro')
        Q.elip((x, h, z), (.056, .076, .056), k=.01, tag='ouro')
        [Q.anel((x, 1.74 + (h - 1.79) * f, z), .140 - .106 * f + .004, .015, _rx(pi / 2), .006, 'ouro') for f in (.12, .40, .68)]

    # him: leaning into the turn, the reins about his waist
    e = 1.10; A = Q.em((-.06, 1.07, -1.05), gira(-.10, .06, -.12), e)
    G = Gente(A, (0, .62, 0), (.16, 1, .22), (-.05, 0, 1), maoE=(.17, .86, .40), maoD=(-.44, 1.50, -.02), cotE=(1, -.6, 0), cotD=(-1, -.2, -.6), cabeca=gira(.06, .10, .18), forte=1.02); G.alto = e
    G.tronco(nu=False); veste(G, 'tunica', 3, manga=.5); G.bracos(); g2 = G.gola
    R_ = np.stack([G.x, G.y, G.z], 1)
    for i in range(6): y = .12 + .030 * i; A.fio([G.h + R_ @ v3(cos(t) * .143, y, sin(t) * .112) for t in np.linspace(0, 2 * pi, 27)], .0135, .003, 'couro')
    B = cara(M, G, 'jovem', (.0, -.05), boca=5.); dentes(B, B.C['H'], 5.); C = B.Q; C.grupo(); C.elip((0, .034, -.016), (.092, .098, .112), k=.01, tag='elmo')
    C.elip((0, -.040, .075), (.080, .078, .075), k=.004, tira=True)
    [C.fio([(sin(a) * (.094), y0 + .0, -.014 + cos(a) * .115) for a in np.linspace(-pi, pi, 33)], .0068, .003, 'faixa') for y0 in (.050, .063)]
    [C.fio([(x * .092, .034 + .098 * cos(u) * sqrt(1 - x * x), -.016 + .112 * sin(u) * sqrt(1 - x * x)) for u in np.linspace(1.25, -1.4, 17)], .0060, .003, 'couro2') for x in (-.55, 0, .55)]
    panejado(A, [g2 + (-.10, -.02, -.10), g2 + (.10, -.02, -.10)], [(.30, 1.30, -.6), (.66, 1.44, -.6), (.92, 1.70, -.6)], 9, (.020, .040), ((.5, (.05, .08, 0)),), 'faixa', 7)
    c = A.dentro(mao(A, G.m['D'], G.m['D'] - G.c['D'], eixo=(.35, 1, -.1), lado=-1)); u = un((.35, 1, -.1)); A.grupo(); A.fio([c - u * .06, c + u * .22], [.012, .009], .002, 'couro')
    A.curva([c + u * .22, c + (.24, .36, 0), c + (.50, .34, 0), c + (.70, .18, 0), c + (.80, .24, .0)], [.007, .006, .005, .004, .002], k=.002, tag='couro', m=8)
    mao(A, G.m['E'], G.m['E'] - G.c['E'], eixo=(.2, 1, 0), lado=1); pulso = A.p(G.m['E'] + (0, -.02, .05)); cinta = A.p(G.h + R_ @ v3(0, .15, .13))
    for z in (0,):
        D_ = Q.em((-.06, .92, -.80), gira(-.10, 0, -.10))
        D_.grupo()
        D_.placa((0, 0, 0), .50, .42, .34, .030, q=.12, tag='carro')
        D_.fio([(sin(t) * .53, .34, cos(t) * .53 - .50) for t in np.linspace(-.85, .85, 17)], .026, .006, 'ouro')
        [D_.elip((x, .06, .035), (.05, .05, .02), k=.006, tag='ouro') for x in (-.24, 0, .24)]
    # the four
    casa = [(-.80, .10, .20, 0), (-.27, -.02, .07, 1), (.29, -.02, -.07, 2), (.84, .12, -.20, 3)]
    pose = [((1.15, 1.70, .7), (.10, .30, .3)), ((.15, .5, .4), (1.30, 1.85, .8)), ((1.25, 1.75, .7), (-.05, .35, .5)), ((.25, .6, .4), (1.05, 1.65, .7))]
    pesc = [(.42, .10, -.05), (-.22, .55, .10), (.10, .60, -.10), (-.62, .05, .05)]; cab = [(.15, .15), (-.1, .30), (-.2, .25), (-.2, .2)]; colas = []
    for (x, z, yaw, i) in casa:
        colas.append(cavalo_vivo(M, (x, -.02 + .05 * (i in (1, 2)), z), _ry(yaw + .04) @ _rx(-.10), 1.0, pose[i], pesc[i], cab[i], 'pelo%d' % i))
        arreio(Q, colas[-1])
        s_ = 1 if x < 0 else -1
        b = colas[-1]([(.115 + s_ * .03, 1.50, 1.20)], .02)[0]
        Q.grupo()
        Q.fio(curva3([b, (b + pulso) / 2 + (0, -.10, 0), pulso], 8), .0085, .002, 'couro')
    Q.grupo(); Q.cap((-1.05, 1.36, .42), (1.10, 1.36, .42), .040, .040, .01, 'madeira'); [Q.elip((x, 1.38, .43), (.05, .05, .05), k=.01, tag='ouro') for x in (-.80, -.27, .29, .84)]
    V = Vista(M, cam); X, Y = grade(F)
    poe(F, V, pd(pelo0=P_('#f0e2cc', '#8a6446', .46), pelo1=P_('#a85c30', '#421a0c', .42), pelo2=P_('#f4ece0', '#8c7060', .46), pelo3=P_('#8a4a2a', '#34130a', .42), crina0=P_('#d8c0a0', '#7a5a40', .5),
        crina1=P_('#5a2c18', '#200c06', .5), crina2=P_('#cfc4b4', '#7c6a5c', .5), crina3=P_('#4a2418', '#1a0906', .5), **{'olho-c': P_('#1c0e08', '#0a0402', .15), 'casco-c': P_('#4a3626', '#1c100a', .5)},
        marmore=P_('#d8ccb4', '#6c6a60', .5), tunica=P_('#b8302a', '#480e10', .5), faixa=P_('#c8382c', '#4e0e10', .5), elmo=P_('#9a5a30', '#3a180a', .42), carro=P_('#a03024', '#3e0e0c', .4)),
        luz=(-.5, .6, .65), campo='#4a5a50', z=.003, alto=.026, nevoa=(7.2, 9.6, '#a8b4a8', .55), contra=((1, .3, 0), '#ffd890', .30))
    # the dust they raise: over the legs, thick low down
    n = up2(F, ruido(F.H, F.W, .16 * F.W / F.w, 8, 4)); n2 = up2(F, ruido(F.H, F.W, .05 * F.W / F.w, 9, 4))
    q = np.clip(suave(.26, .10, Y + n * .11 + .10 * np.abs(X - .4) * -1) * (.92 + .4 * n2), 0, .97)[..., None]; F.c += (lin(hexa('#d8b478')) * (1 + .35 * n2 + .2 * n)[..., None] - F.c) * q
    F.z += q[..., 0] * (.005 * (1 + n2) - F.z); F.cob *= 1 - q[..., 0] * .7; F.m *= 1 - q[..., 0]
    pontinhos(F, 90, 6, '#f0d8a4', lambda x, y: max(0, .75 - y * 1.7), (.0010, .0030), .0012, 0); return acaba_pintura(F)


# ------------------------------ aquila ------------------------------
def aguia3(Q, tag='ouro', ergue=1.):
    """The eagle of the legion, wings spread, its head to one side; about .32 tall over its feet, .74 across. The origin between its shoulders."""
    B = Q.em(tag=tag); B.grupo(); C = Couro(B, tag, .03); C.elip((0, -.055, 0), (.058, .085, .046)); C.elip((0, -.005, .006), (.062, .055, .046)); C.cap((0, .01, .002), (.008, .100, .012), .046, .030)
    P, N = C.semeia(420, 3, lambda p: p[:, 1] < .112, None, .7); o = np.argsort(P[:, 1])
    for p, n in zip(P[o], N[o]):
        L = np.interp(p[1], [-.14, .0, .05, .10], [.036, .030, .032, .036])
        pena3(B, p + un(n) * .001, v3(p[0] * 1.2, -1, 0) + un(n) * .12, L, L * np.interp(p[1], [.02, .07], [.52, .36]), un(n) + (0, .25, 0), tag, f=.30, seg=2, raque=False)
    d = un((-1, -.02, .34)); u = v3(0, 1, 0); lado = un(np.cross(d, u)); lado = lado if lado[2] > 0 else -lado; K = B.em((-.004, .108, .020), np.stack([d, u, lado], 1), 1.55); K.grupo()   # (the head, d forward: the hooked beak, the stern brow)
    K.elip((.002, .002, 0), (.0225, .0185, .0190), k=.010); K.elip((.016, .000, 0), (.014, .0130, .0125), k=.010)
    K.fio([(.022, .003, 0), (.036, .0035, 0), (.047, -.002, 0), (.0520, -.011, 0), (.0510, -.0200, 0)], [.0118, .0108, .0086, .0052, .0012], .003)
    K.fio([(.022, -.0085, 0), (.034, -.0100, 0), (.043, -.0115, 0)], [.0080, .0056, .0022], .002)
    K.fio([(.014, -.0052, .0125), (.028, -.0050, .0110), (.043, -.0066, .0074)], [.0014, .0018, .0010], .001, tira=True)
    K.elip((.0125, .0035, .0140), (.0056, .0050, .0040), k=.001, tag='gema')
    K.fio([(-.004, .0110, .0130), (.010, .0115, .0168), (.0220, .0072, .0130), (.030, .0050, .0088)], [.0026, .0046, .0036, .0016], .002)
    K.fio([(.004, -.0030, .0165), (.013, -.0042, .0160), (.021, -.0020, .0130)], [.0014, .0022, .0014], .002)
    for s in (-1, 1):
        asa3(Q, (s * .046, .018, -.004), (s * .150, .085 * ergue + .02, .010), (s * .250, .100 * ergue + .03, .012), (s * .335, .060 * ergue, .004), (s * .10, -1, 0), (s * .55, -.85, 0), (s * .95, -.28, 0),
            (.150, .235, .150), (0, .12, 1), (tag, tag, tag), 17, .95, (0, .10), tag)
        B.grupo(); B.cap((s * .030, -.115, .010), (s * .038, -.165, .022), .024, .013, .01); [B.cap((s * .038, -.150, .022), (s * .038, -.180, .026), .0085, .0080, .004) for _ in (0,)]
        for t in (-.9, 0, .9): B.curva([(s * .038, -.178, .026), (s * .038 + sin(t) * .016, -.180, .026 + .020 * cos(t) + .006), (s * .038 + sin(t) * .024, -.196, .030 + .022 * cos(t))], [.0065, .0072, .0018], k=.003, m=4)
    T = B.em(); T.grupo(); [pena3(T, (.010 * (i - 3), -.128, -.010 - .002 * abs(i - 3)), (.14 * (i - 3), -1, 0), .095 - .005 * abs(i - 3), .024, (0, .1, 1), tag, f=.18) for i in (0, 6, 1, 5, 2, 4, 3)]
    return B


def raio3(Q, c, L, tag='ouro', s=1):
    """The thunderbolt lying in its claws: a spindle bound in the middle, its tongues of fire twisting out to both ends."""
    B = Q.em(c, _rz(.06), 1., tag); B.grupo(); [B.elip((x, 0, 0), (.022, .015, .015), k=.006) for x in (-.030, 0, .030)]; [B.anel((x, 0, 0), .0150, .0035, _ry(pi / 2)) for x in (-.046, -.016, .016, .046)]
    for s in (-1, 1):
        for a in (-1, 0, 1):
            t = np.linspace(0, 1, 9)
            P = np.stack([s * (.045 + L * t * (1 if a == 0 else .82)), a * (.020 * np.sin(t * pi * .9) + .016 * t) + (0 if a else 1) * .010 * np.sin(t * 9), .004 * np.cos(t * 6 + a)], 1)
            B.fio(P, [.0095, .0090, .0065, .0012], .003)
        B.elip((s * (.050 + L), 0, 0), (.0001,) * 3, k=.001)


def aquila():
    """The gold eagle over the legion, the dawn behind it, a sea of spears below."""
    F = folha_nova('#3a1430', '#b8452a', 58, meio='#8c2a34', centro=(.40, .30, .30, '#f4a04a')); g = np.random.default_rng(13); cam = Camera((.4, .45, 5), (.4, .45, 0), alto=ALTO); X, Y = grade(F)
    d = np.hypot(X - .40, Y - .30); q = np.clip((.205 - d) * F.px * .7 + .5, 0, 1); F.c += (lin(hexa('#ffd488')) - F.c) * (q * .92)[..., None]; F.z += .0014 * q; a = np.arctan2(X - .40, Y - .30)
    ry_ = (np.abs(((a / (2 * pi) * 36) % 1) - .5) < np.clip(.24 - d * .10, 0, .3)) * np.clip((d - .222) * F.px * .7, 0, 1) * np.clip(1.25 - d / .62, 0, 1); ry_ = nd.gaussian_filter(ry_, .8)
    F.c += (lin(hexa('#e8733a')) - F.c) * (ry_ * .32)[..., None]; F.z += .0008 * ry_
    M = Massa(); Q = M.raiz                                              # (the sea of spears, three depths of it)
    for cam_, n, y0, y1, r, z, tag in ((0, 34, .20, .34, .0022, -1., 'longe'), (1, 24, .16, .33, .0032, -.6, 'meio')):
        for i in range(n):
            x = (i + g.uniform(.1, .9)) / n * .84 - .02
            h = g.uniform(y0, y1) + .02 * cos(x * 9)
            t = g.normal(0, .035)
            Q.grupo()
            Q.cap((x, -.03, z), (x + t, h, z), r, r, tag=tag)
            Q.cap((x + t, h, z), (x + t * 1.02, h + r * 4, z), r * 1.1, r * 3.0, .001, tag, (0, 0, 1), .4)
            Q.cap((x + t * 1.02, h + r * 4, z), (x + t * 1.12, h + r * 15, z), r * 3.0, .0003, .001, tag, (0, 0, 1), .4)
    Q.grupo()
    for i in range(24): x = (i + g.uniform(.2, .8)) / 24 * .84 - .02; Q.elip((x, .070 + g.uniform(-.012, .012), -.8), (.0165, .019, .0165), k=.001, tag='meio'); Q.cap((x, .086, -.8), (x, .106, -.8), .004, .006, tag='meio')
    poe(F, Vista(M, cam), {'longe': P_('#b84a34', '#7c2a2c', .5), 'meio': P_('#7c2830', '#3e1224', .5), '*': P_('#7c2830')}, luz=(0, .9, .4), campo='#6a2028', z=.001, alto=.006, sombras=False, lava=.10, vulto=.6, contra=((0, 1, .2), '#ffc070', .6))
    M = Massa(); Q = M.raiz                                              # (the nearest ranks: helmets, crests, spears)
    for i in range(11):
        x = .02 + .076 * i + g.normal(0, .008); y = -.002 + .018 * (i % 2); z = -.12 + .03 * (i % 2); Q.grupo(); Q.elip((x, y, z), (.031, .034, .034), k=.002, tag='elmo')
        Q.fio([(x - .034, y - .012, z + .012), (x, y - .016, z + .038), (x + .034, y - .012, z + .012)], .0042, .002, 'elmo'); Q.cap((x, y + .034, z), (x, y + .044, z), .004, .004, tag='elmo')
        [Q.cap((x + .004 * j, y + .042, z + .006), (x + .0068 * j, y + .068 - .0016 * abs(j), z + .008), .0038, .0024, .001, 'crista') for j in range(-4, 5)]; h = g.uniform(.17, .28)
        t = g.normal(0, .02); xx = x + .036; Q.grupo(); Q.cap((xx, -.03, z - .02), (xx + t, h, z - .02), .0042, .0040, tag='haste')
        Q.cap((xx + t, h, z - .02), (xx + t, h + .016, z - .02), .004, .0118, .001, 'ferro', (0, 0, 1), .35)
        Q.cap((xx + t, h + .016, z - .02), (xx + t * 1.1, h + .062, z - .02), .0118, .0005, .001, 'ferro', (0, 0, 1), .35)
    poe(F, Vista(M, cam), pd(elmo=P_('#5e2228', '#1c0814', .4), crista=P_('#a02a28', '#3a0a14', .5), haste=P_('#5c2224', '#220a12', .5), ferro=P_('#f0a868', '#7a3430', .34)), luz=(0, 1, .35),
        campo='#2c0c1c', z=.003, alto=.010, contra=((0, 1, .1), '#ffc070', .8))
    # the standard
    M = Massa(); Q = M.raiz; Q.grupo(); Q.cap((.40, -.03, 0), (.40, .405, 0), .0125, .0115, tag='madeira'); [Q.anel((.40, y, 0), .0135, .0045, _rx(pi / 2), .002, 'ouro') for y in (.10, .115, .30, .315, .395)]
    Q.caixa((.40, .418, 0), (.060, .012, .024), q=.004, tag='ouro'); Q.caixa((.40, .400, 0), (.040, .008, .018), q=.004, tag='ouro')
    Q.cap((.265, .350, .004), (.535, .350, .004), .0085, .0085, tag='ouro'); [Q.elip((x, .350, .004), .0145, k=.003, tag='ouro') for x in (.262, .538)]
    panejado(Q, [(.280, .345, .008), (.40, .347, .010), (.520, .345, .008)], [(.288, .205, .012), (.40, .198, .014), (.512, .205, .012)], 13, (.0050, .0085), (), 'pano3', 4, k=.006, fundo=.004, solta=.002, bainha='ouro')
    [Q.cap((.292 + .0165 * i, .200, .012), (.292 + .0165 * i, .176, .012), .0026, .0036, .001, 'ouro') for i in range(14)]
    E = Q.em((.40, .272, .034), None, 1.42); E.grupo(); [E.fio([(s * x, y, 0) for x, y in ((.012, -.040), (.034, -.022), (.040, .006), (.028, .032))], .0022, .002, 'ouro') for s in (-1, 1)]
    [folha3(E, (s * (.013 + .030 * sin(t * 1.5)), -.040 + .074 * t, .001), (s * (.9 - .9 * t), .9, .2), .026, .0140, (0, 0, 1), 'ouro', .2) for s in (-1, 1) for t in np.linspace(.05, 1, 7)]
    E.elip((0, -.004, 0), (.0165, .0165, .006), k=.002, tag='ouro')
    A = Q.em((.40, .600, .02), None, .97); aguia3(A, 'ouro', 1.15); raio3(A, (0, -.176, .036), .098)
    V = Vista(M, cam)
    poe(F, V, pd(ouro=P_('#ffbf4c', '#9a5a18', .25, 1), ouro2=P_('#d89a3c', '#7a3e14', .30, 1), madeira=P_('#8a4a2a', '#2e120c', .5), pano3=P_('#a81c2c', '#3a0612', .5),
        gema=P_('#c02c30', '#4a0808', .16)), luz=(-.5, .7, .6), campo='#5a1a24', z=.006, alto=.030, contra=((0, -.6, .2), '#ff9a50', .5))
    return acaba_pintura(F)


# ------------------------------ ancile ------------------------------
def oito(t, a=.250, h=.375, cint=.150):
    """The outline of the shield: how far its edge is from the middle at the angle t (0: to the right) — two rounds and the waist between them."""
    c, s = np.abs(np.cos(t)), np.abs(np.sin(t)); R = .232; y0 = h - R; b = s * y0; q = b * b - (y0 * y0 - R * R); longe = b + np.sqrt(np.maximum(q, 0)); w = np.exp(-(np.arctan2(s, c) / .40) ** 2)
    return longe * (1 - w) + (cint / np.maximum(c, .3)) * w


def ancile_rede(nr=300, nt=1100):
    """The shield that fell from the sky, chased by hand: a dome with a waist, a corded rim, bands of waves and of tongues, the long spine with its three bosses,
    rays cut in the two bowls. → v (metres, its middle at 0, z out), f, m (0 bronze, 1 gold, 2 blue glass, 3 garnet)."""
    r = np.linspace(0, 1, nr) ** .92; t = np.linspace(0, 2 * pi, nt, endpoint=False); T, R = np.meshgrid(t, r); L = oito(T); d = L * R; x, y = d * np.cos(T), d * np.sin(T)
    s_ = np.cumsum(np.hypot(np.gradient(oito(t) * np.cos(t)), np.gradient(oito(t) * np.sin(t)))); s_ = s_ / s_[-1]; S = np.broadcast_to(s_, R.shape)
    e = (1 - R) * L                                                       # (about how far from the edge, in metres)
    z = .105 * (1 - R ** 2.3) ** .62; m = np.zeros(R.shape, int); fx = lambda a, b, q=.0014: suave(a - q, a + q, e) * suave(b + q, b - q, e)
    cord = fx(.000, .013); z += .0085 * np.sqrt(np.clip(1 - ((e - .0065) / .0068) ** 2, 0, 1)) * (1 + .30 * np.sin(2 * pi * (S * 150 + e * 60))); m[e < .0135] = 1
    fil = np.exp(-((e - .0175) / .0016) ** 2) + np.exp(-((e - .0500) / .0018) ** 2) + np.exp(-((e - .0555) / .0014) ** 2) + np.exp(-((e - .0790) / .0016) ** 2); z += .0030 * fil; m[fil > .45] = 1
    faixa = fx(.0195, .0480); n = 46; u = (S * n) % 1 - .5; q = (e - .0337) / .0135; esp = np.hypot((u) * 1.9, q); ang = np.arctan2(q, u * 1.9); onda = np.cos(ang + esp * 9.)
    z += faixa * (.0026 * np.exp(-(np.clip(np.abs(onda) - .25, 0, 1) / .35) ** 2) * (esp < 1.05) - .0022); m[(faixa > .5) & ((onda * onda > .35) | (esp > 1.05))] = 2; m[(faixa > .5) & (esp < .20)] = 1
    z += .0024 * faixa * np.sqrt(np.clip(1 - (esp / .24) ** 2, 0, 1))
    ling = fx(.0575, .0772); u = (S * 92) % 1 - .5; z += ling * .0042 * np.sqrt(np.clip(1 - (u / .42) ** 2 - np.clip((.0665 - e) / .0105, 0, 1) ** 2, 0, 1)); m[ling > .5] = 1
    # the two bowls: a boss of gold in the middle of each, rays round it, a ring of grains
    for s in (-1, 1):
        cy = s * .152; D = np.hypot(x, y - cy); A = np.arctan2(y - cy, x); dentro = suave(.080, .084, e)
        z += dentro * np.where(D < .034, .0170 * np.sqrt(np.clip(1 - (D / .034) ** 2, 0, 1)) + .002, 0); m[(D < .034) & (e > .08)] = 1; g_ = np.hypot(D - .016, 0); m[(D < .0125)] = 3
        z += np.where(D < .0125, .0030, 0) - .0020 * np.exp(-((D - .0140) / .0014) ** 2)
        u = (A / (2 * pi) * 20) % 1 - .5; z += dentro * np.exp(-((D - .0415) / .0044) ** 2) * .0060 * np.sqrt(np.clip(1 - (u / .40) ** 2, 0, 1)); m[(np.abs(D - .0415) < .0046) & (np.abs(u) < .40) & (e > .081)] = 1
        u = np.abs((A / (2 * pi) * 12 + .5) % 1 - .5) * 2; ray = np.clip(1 - u / np.clip(.72 - (D - .048) / .075 * .72, .001, 1), 0, 1) * (D > .048) * (D < .123) * dentro; z += .0052 * ray ** .8; m[(ray > .04)] = 1
        u2 = np.abs((A / (2 * pi) * 12) % 1 - .5) * 2; pt = np.hypot((D - .098) / .0060, u2 * D * .2618 / .0060); z += dentro * .0042 * np.sqrt(np.clip(1 - pt ** 2, 0, 1)); m[(pt < 1) & (e > .081)] = 3
    # the spine
    k = np.exp(-(np.abs(x) / .0125) ** 4) * suave(.300, .285, np.abs(y)); z += .0120 * k * (1 - .35 * (np.abs(x) / .0125) ** 2 * k); m[(k > .5)] = 1; z -= k * .0022 * (np.abs(np.sin(y * 2 * pi / .0165)) < .30) * (np.abs(np.abs(y) - .152) > .036)
    D = np.hypot(x / 1.25, y); z = np.where(D < .043, np.maximum(z, .105 + .030 * np.sqrt(np.clip(1 - (D / .043) ** 2, 0, 1)) + .0015 * np.sin(np.arctan2(y, x / 1.25) * 16) * suave(.020, .034, D)), z)
    m[D < .043] = 1; m[D < .0185] = 2; z -= .0022 * np.exp(-((D - .0200) / .0016) ** 2)
    g = np.random.default_rng(5); z += nd.gaussian_filter(g.normal(size=z.shape), (3, 5), mode=('nearest', 'wrap')) * .0022   # (the hammer)
    v = np.stack([x, y, z], -1).reshape(-1, 3); i = np.arange(nr - 1)[:, None] * nt; j = np.arange(nt)[None]; j2 = (j + 1) % nt
    a, b, c, d_ = (i + j).ravel(), (i + j2).ravel(), (i + nt + j).ravel(), (i + nt + j2).ravel(); f = np.concatenate([np.stack([a, c, d_], 1), np.stack([a, d_, b], 1)]).astype(np.int32)
    return v, f, m.ravel()


def ancile():
    """It comes down out of the opened sky in one shaft of light, gold and blue, turning a little; below, in the dark of a porch, hang the eleven made to hide it."""
    F = folha_nova('#1c4694', '#060c24', 59, meio='#122a66', centro=(.40, .88, .16, '#ffe9b0')); g = np.random.default_rng(14); cam = Camera((.4, .45, 5), (.4, .45, 0), alto=ALTO); X, Y = grade(F)
    nublado(F, [(.02, .84, .20, .095), (.79, .84, .20, .095), (-.01, .665, .15, .062), (.82, .645, .15, .062), (.185, .895, .10, .05), (.625, .895, .10, .05)], '#ffe6b0', '#24488e', (.40, .84), 4)
    # (one shaft, and the strays beside it)
    dx, dy = X - .40, 1.04 - Y; a = np.arctan2(dx, dy)
    feixe_ = np.exp(-(a / .30) ** 4) * .85 + sum(q * np.exp(-((a - t) / w) ** 2) for t, w, q in ((-.085, .022, .30), (.06, .030, .26), (.185, .014, .30), (-.20, .018, .32), (.37, .016, .22), (-.40, .020, .22), (.52, .012, .13), (-.55, .010, .13)))
    q = np.clip(1.10 - dy / 1.15, 0, 1); F.c += (lin(hexa('#6fa8f0')) * (1 - q[..., None]) + lin(hexa('#cfe0ff')) * q[..., None]) * (np.clip(feixe_, 0, 1) * q * .55)[..., None]
    halo(F, .40, .90, .15, '#fff0c4', .90)
    # the porch in shadow, and the eleven
    M = Massa(); Q = M.raiz; Q.grupo(); Q.caixa((.40, .176, -.5), (.46, .0100, .06), q=.002, tag='templo'); Q.caixa((.40, .194, -.5), (.47, .0065, .07), q=.002, tag='templo'); Q.caixa((.40, .208, -.5), (.455, .0065, .06), q=.002, tag='templo')
    [Q.caixa((x, .194, -.43), (.0040, .0050, .004), q=.001, tag='templo') for x in np.arange(-.02, .84, .020)]
    xs = np.linspace(-.022, .822, 12)
    for x in xs:
        Q.grupo()
        Q.cil((x, .075, -.5), .0125, .092, tag='templo', r1=.0108)
        Q.caixa((x, .164, -.5), (.0175, .0045, .02), q=.002, tag='templo')
        Q.elip((x, .157, -.5), (.0150, .0055, .015), k=.002, tag='templo')
        [Q.cap((x + s * .0068, -.02, -.488), (x + s * .0060, .152, -.489), .0016, .0014, .001, tira=True) for s in (-1, 0, 1)]
    poe(F, Vista(M, cam), {'templo': P_('#4a62a4', '#0c1638', .5), '*': P_('#4a62a4')}, luz=(.0, .8, .5), campo='#0a1430', z=.001, alto=.008, contra=((0, 1, .1), '#ffd890', .22), lava=.10, vulto=.8)
    M = Massa(); Q = M.raiz; peq = ancile_rede(90, 260)
    for i in range(11):
        x = (xs[i] + xs[i + 1]) / 2; y = .098; poe_rede(M, Rede(peq[0] * .150 + v3(x, y, 0), peq[1], None, None, None, 'copia')); Q.grupo(); Q.cap((x, y + .03, .0), (x, .166, 0), .0010, .0010, tag='fio')
    poe(F, Vista(M, cam), pd(copia=P_('#5a4a3c', '#140f24', .5, 1), fio=P_('#5a5a70', '#1c1c34', .5)), luz=(.0, .9, .4), campo='#0c1430', z=.002, alto=.006, lava=.18, vulto=.8)
    # the thing itself
    v, f, m = ancile_rede(*((200, 720) if MEIO else (320, 1200))); R = gira(-.20, .06, -.13); e = .94; M = Massa()
    q = Rede(v @ R.T * e + v3(.402, .525, .1), f, v, m, lambda l, m: np.array(['bronze', 'ouro', 'vidro', 'granada'], object)[m]); poe_rede(M, q); M.raiz.elip((.4, .5, -3), (.001,) * 3, tag='nada')
    F.c *= (1 - .55 * nd.gaussian_filter((np.hypot((X - .41) / .26, (Y - .49) / .37) < 1).astype(np.float32), .018 * F.px))[..., None]
    V = Vista(M, cam)
    poe(F, V, pd(bronze=P_('#dc9440', '#6c3a18', .32, 1), ouro=P_('#ffcb60', '#b0702a', .20, 1), vidro=P_('#2f6cc0', '#0a1c4c', .14), granada=P_('#c02838', '#48060e', .14)), luz=(-.28, .80, .62),
        campo='#1a2648', z=.010, alto=.030, escuro=.40, contra=((0, 1, .15), '#fff0c0', .5))
    halo(F, .345, .735, .030, '#fffbe8', .35)
    pontinhos(F, 120, 7, '#ffe6a4', lambda x, y: (abs(x - .40) < .05 + .30 * (1.0 - y)) * (.25 if np.hypot((x - .40) / .27, (y - .51) / .38) > 1 else 0) * (y > .2), (.0007, .0021)); return acaba_pintura(F)


FAZ = dict(eneias=eneias, baco=baco, saturno=saturno, fortuna=fortuna, sibila=sibila, flora=flora, auriga=auriga, aquila=aquila, ancile=ancile)
if __name__ == '__main__': banca('romano', FAZ)
