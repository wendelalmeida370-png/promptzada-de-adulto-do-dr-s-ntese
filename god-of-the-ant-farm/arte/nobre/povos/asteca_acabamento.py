# asteca_acabamento: what the lived palace was still asking for — the low golden screen that stands between who gives the feast and who looks
# on (over it his face is seen), the garlands of the feast in the round (the swag, its drop, the arch of flowers behind the lord's seat) and the
# fire of the rooms where one lives: a clay stand to the height of a hand, its embers under the resin.
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/asteca_acabamento.py festa_flores [ver] [tinta] [tam=512]
#   … pacote      writes js/nobre-asteca-corte-4.js (then arte/nobre/pacote.py lista asteca)
# The bench is asteca_festa's (its leaves, its pots, its painter); the flowers are the marigold, the dahlia and the plumeria of the gardens.
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import asteca_festa as fe
from asteca_festa import f, t, mo, D, Tela, cv, ab, bola, ret, mix, FOLHA_OURO, Obra, tom, Cores, tubo, curva, pintado, pote, lida, acaba, fecha, faixa, faixa_greca, faixa_onda, flor_grande, galho, botao, beija, T4, P_, TAU, PI, F32, FINO, TAM, VERM, REB, TURQ, OCRE, PLUMA, PLUMA2, PLUMA3, CREME, VERM2, TURQ2, OCRE2, TINTA, mat, rot_x, rot_y, rot_z
from atelie import Atelie

A = Atelie('asteca', grupo='corte', sufixo='-4', Q=dict(festa_flores=dict(a=50, n=40, o=44)), relevo=dict(festa_flores=.5)); feito, assado, guarda = A.feito, A.assado, A.guarda
BW, LH = fe.BW, .86                                                   # (the low screen's picture, its four leaves side by side)
OR, OR2, SANG, ROSA_, CLARO = '#e2731c', '#f4c04a', '#c23a45', '#f2cfb8', '#fbf1dc'


# ------------------------------ the low screen ------------------------------
def beira():
    """The edge of the water at the height of who sits: the pair of herons and their reeds at its ends, the ducks, marigolds between, all on beaten gold."""
    W = 1280 if TAM >= 1024 else 640; T = Tela(BW, LH, W, int(W * LH / BW), FOLHA_OURO, 2, False, False, 17, .33); T.pena = .25; T.ouro(ret(-.1, -.1, BW + .1, LH + .1), 0, 0, .01, tom=0); ln = .0024
    for x, y, r, sg in ((.60, .66, .040, 1), (1.02, .62, .036, -1), (.80, .50, .030, 1)): E = mo.espiral(x, y, r, r * .18, PI * (.5 - .5 * sg), sg * 1.35, 60); T.ouro(mo.fita(E, .0062), .004, .003, .006); T.ouro(mo.fita(ab([(x - sg * r, y), (x - sg * r * 1.5, y - r * .9), (x - sg * r * 2.6, y - r)], 14), [.0062, .0062, .003]), .004, .003, .006)
    for k, (y, c) in enumerate(((.185, '#2f7f86'), (.135, TURQ), (.085, '#246f7c'))):
        xs = np.linspace(-.06, BW + .06, 131); on = lambda q: y + .013 * np.sin(q / BW * TAU * 7.5 + k * 2.1); T.forma([(-.1, -.1), *[(q, on(q)) for q in xs], (BW + .1, -.1)], c, .003 + .0025 * k, .004, .014, linha=(ln * 1.2, TINTA)); [T.linha([(q, on(q) - d) for q in xs], w, co, .3) for d, w, co in ((.012, .005, CREME), (.024, .0026, TURQ2))]
    for x, k, v, z in ((.300, .455, False, .012), (1.245, .405, True, .012)): G = T.em(x, .125, k, 0, v); G.z0 = z; D.garca(G, .006)
    D.juncos(T.em(.085, .13, .62), 7, 4, .008); D.juncos(T.em(1.485, .13, .58), 7, 9, .008); D.juncos(T.em(.50, .14, .36), 4, 2, .010)
    for x, y, k, c, n in ((.700, .165, .56, OR, 5), (.885, .165, .46, '#d9812a', 4), (1.045, .165, .36, OR, 3)): D.tagete(T.em(x, y, k), n, .010, c)
    for x, y, k, v, a, b in ((.62, .085, .150, 0, OCRE, VERM), (.96, .060, .135, 1, '#e3d3ac', VERM2), (.18, .055, .12, 1, OCRE2, VERM2), (1.38, .070, .13, 0, OCRE, VERM)): D.peixe(T.em(x, y, k, 0, bool(v)), a, b, .024)
    beija(T, .815, .640, .19, 1, .35, TURQ, VERM2); D.borboleta(T.em(.545, .47, .10, .3), VERM2, CREME, TURQ, .026); D.borboleta(T.em(1.065, .50, .095, -.35), CREME, VERM2, OCRE, .026)
    F = T.folha(vario=.10, mao=.0002, corte=.0016); F.z = .0056 * (1 - np.exp(-F.z / .0075)); F.r = np.where(F.m < .5, F.r * .85, F.r); fe.martelo(F, seed=19); return F


# ------------------------------ the flowers in the round ------------------------------
def petalas(c1, c2, voltas=7, dentro=.9):
    """A dome of small petals, ring over ring, for torno: open at its skirt, tight and pale (c2) at its heart."""
    def r_(u, v, a, y):
        s_ = v / v.max(); s_ = s_ + .022 * np.sin(a * 5 + 1) + .016 * np.sin(a * 9); l_ = np.floor(s_ * voltas); n_ = np.select([l_ < 3, l_ < 5], [13, 9], 6); q = np.mod(a / TAU * n_ + .37 * l_, 1); e = np.mod(s_ * voltas, 1); pt = np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)) ** .6 * np.clip(1.25 - e * 1.1, 0, 1); ver = y < -.004
        c = t.mist(t.lin(c1), t.lin(c2), np.clip(s_ * 2.0 - dentro, 0, 1)) * (.55 + .60 * pt)[..., None]; return np.where(ver, 0, -.001 + .0060 * pt), tom(np.where(ver[..., None], t.lin(PLUMA2) * (.7 + .3 * np.abs(np.sin(a * 6)))[..., None], c))
    return r_


def flores(O, onde):
    """Four flowers of the garland, each to its places (onde: {model: {flower: [places]}}): the marigold, the red dahlia, the cream one, the bud."""
    P, C = curva(([(.0008, -.020), (.030, -.006)], 1), ([(.030, -.006), (.041, .003), (.034, .014), (.017, .021), (.0008, .0225)], 3), h=.0006); Pb, Cb = curva(([(.0008, -.014), (.017, .002), (.0125, .021), (.0008, .032)], 3), h=.0005)
    for n, (p, c, lado, rel, peso) in dict(tagete=(P, C, 8, petalas(OR, OR2), 1.9), dalia=(P, C, 8, petalas(SANG, '#e88a6a', 6), 1.9), clara=(P, C, 8, petalas(CLARO, '#f0b93c', 5, 1.25), 1.8), botao_=(Pb, Cb, 6, lambda u_, v, a, y: (.0012 * np.sin(a * 5), tom(np.where((y < .006)[..., None], t.lin(PLUMA2), t.lin(VERM2)) * (.65 + .35 * np.abs(np.sin(a * 2.5)))[..., None])), 1.2)).items(): O.add({m: v[n] for m, v in onde.items() if v.get(n)}, n, f.torno(p, 240, rel), f.torno_leve(c, lado, quina=80), gaiola=.007, peso=peso)


def voltada(x, y, z, r, s=1.0, incl=0.0, giro=0.0):
    """A flower's place on a wall's garland: its face to the room, leaning by incl toward the side r (0 the right, turning up)."""
    return mat(t=(x, y, z)) @ mat(rot_z(r)) @ mat(rot_y(incl)) @ mat(rot_x(PI / 2)) @ mat(rot_y(giro)) @ np.diag([s, s, s, 1])


def folhagem(O, onde, penas):
    """The leaves among the flowers, broad and glossy, and the long green plumes of the drops with their red binding."""
    def nerv(U, a): q = np.abs(np.sin(a * PI)); return .0010 * np.abs(np.sin(U * 300)), tom(np.tile(t.lin('#2f8a55'), (len(U), 1)) * (.55 + .55 * np.abs(np.sin(U * 150 + q * 5)))[:, None])
    tubo(O, onde, 'folha', [(0, 0, 0), (.045, 0, .010), (.095, 0, .004), (.128, 0, -.012)], [.004, .021, .019, .002], 4, 3, nerv, gaiola=.005, up=(0, 0, 1), peso=1.3)
    L = .34; al = f.pena(L, .046, .05, .10, (110, 21)); U = al.V[:, 1] / L; bb = np.sin((al.V[:, 1] - np.abs(al.V[:, 0]) * 1.2) * 900); mi = lambda p_, q_, k: p_ + (q_ - p_) * k[:, None]; c = mi(mi(t.lin('#137a4e')[None], t.lin('#4cc07a')[None], P_(.1, .8, U)), t.lin('#2a9fae')[None], P_(.72, 1, U)) * (.82 + .20 * bb)[:, None]; raq = np.abs(al.V[:, 0] - .05 * L * U ** 2) < .0016; c = np.where(raq[:, None], t.lin('#e3d29a'), c); al.marca(**{k: v for k, v in tom(c).items()})
    q = f.pena(L, .048, .05, .10, (6, 3)); q.uv = np.stack([q.V[:, 0], q.V[:, 1]], 1); O.add(penas, 'pluma', al, f.fecha_normais(q, 80), gaiola=.008, peso=.9)
    P, C = f.perfil(('p', .015, 0), ('r', .020, .010, .3, 2), ('p', .018, .036), ('r', .020, .050, .3, 1), ('p', .012, .058), h=.0009); O.add({m: [M @ mat(t=(0, -.036, 0)) for M in {tuple(np.round(M[:3, 3], 3)): M for M in v}.values()] for m, v in penas.items()}, 'atilho', f.torno(P, 90, lambda u_, v, a, y: (.0010 * np.sin(y * 700), Cores(a.shape, VERM).poe(CREME, np.abs(y - .024) < .006).m())), f.torno_leve(C, 7), gaiola=.005, peso=.8)


chata = lambda M: M @ np.diag([1, 1, .30, 1.0])
def _tufo(x, y, z, n=5, abre=.16, s=1.0, g=0.0): return [mat(t=(x, y, z + .006 * (i % 2) - .003)) @ mat(rot_z(PI + g + (i - (n - 1) / 2) * abre)) @ np.diag([s, s * (1 - .10 * abs(i - (n - 1) / 2)), s, 1]) for i in range(n)]


LF_, FL = 1.2, .19                                                    # (the swag: from nail to nail, and how far it hangs)
def _lugares():
    g = np.random.default_rng(12); fl = {m: dict(tagete=[], dalia=[], clara=[], botao_=[]) for m in ('festao', 'festao-queda', 'arco-flores')}; fo = {m: [] for m in fl}; pe = {}
    def linha(m, P, Tg, passo_, s0, z0=.030, dup=True):               # (flowers two abreast along a line, their kinds by turns, leaves out of either side)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = int(round(d[-1] / passo_)); ks = ('tagete', 'dalia', 'tagete', 'clara', 'tagete', 'dalia', 'clara')
        for i in range(n):
            q = (i + .5) / n * d[-1]; x, y = (np.interp(q, d, P[:, k]) for k in (0, 1)); a = math.atan2(np.interp(q, d, Tg[:, 1]), np.interp(q, d, Tg[:, 0])); nx, ny = -math.sin(a), math.cos(a); s_ = s0(i, n)
            for w, sg in enumerate((1, -1) if dup else (1,)):
                o = sg * (.031 * s_ if dup else 0); fl[m][ks[(i * (2 if dup else 1) + w * 3) % 7]].append(voltada(x + nx * o, y + ny * o, z0 + .010 * ((i + w) % 2), a + sg * PI / 2, s_ * g.uniform(.88, 1.10), .42 if dup else .1, g.uniform(0, TAU)))
            if i % 2 == 0 or not dup:
                for sg in (1, -1): b = a + sg * g.uniform(.7, 1.2) + (PI if g.random() < .5 else 0); fo[m].append(mat(t=(x + nx * sg * .030 * s_, y + ny * sg * .030 * s_, .012)) @ mat(rot_z(b)) @ np.diag([s_ * g.uniform(.72, .95)] * 3 + [1]))
            if i % 3 == 1: sg = 1 if i % 2 else -1; fl[m]['botao_'].append(voltada(x + nx * sg * .066 * s_, y + ny * sg * .066 * s_, .026, a + sg * PI / 2, .9 * s_, 1.0))
    u = np.linspace(-1, 1, 200); P = np.stack([u * LF_ / 2, -FL * (1 - u ** 2)], 1); linha('festao', P, np.gradient(P, axis=0), .066, lambda i, n: .92 + .34 * math.sin((i + .5) / n * PI))
    v = np.linspace(0, 1, 100); P = np.stack([.012 * np.sin(v * 5), -.03 - v * .40], 1); linha('festao-queda', P, np.gradient(P, axis=0), .060, lambda i, n: 1.12 - .45 * i / n, dup=True); pe['festao-queda'] = _tufo(0, -.43, .018, 5, .15, .98)
    a = np.linspace(-.18 * PI, 1.18 * PI, 400); P = np.stack([np.cos(a) * AR, np.sin(a) * AR], 1); linha('arco-flores', P, np.gradient(P, axis=0), .092, lambda i, n: 1.18 + .42 * math.sin((i + .5) / n * PI), .034); pe['arco-flores'] = [M for s in (-1, 1) for M in _tufo(s * math.cos(.18 * PI) * AR, -math.sin(.18 * PI) * AR - .03, .020, 5, .17, 1.12, s * .10)]
    return fl, fo, pe


AR = .66                                                              # (the arch's radius)
def tudo(O):
    fl, fo, pe = _lugares(); flores(O, fl); folhagem(O, {m: [chata(M) for M in v] for m, v in fo.items()}, pe)
    # the clay stand of the embers: three feet, a waist, a wide bowl with its lip; the garden painted round it
    b = 'fogareiro'; P, C = curva(([(.112, .070), (.128, .078), (.122, .110), (.088, .200), (.070, .290), (.074, .345)], 6), ([(.074, .345), (.094, .352), (.094, .372), (.080, .380)], 3), ([(.080, .380), (.128, .425), (.186, .500), (.208, .580), (.205, .640)], 5), ([(.205, .640), (.232, .650), (.236, .672), (.222, .682)], 3), ([(.222, .682), (.196, .672), (.186, .640)], 2), h=.0013); w = P[:, 0].max() * TAU
    def des(T):
        W = T.w; faixa(T, 0, .125, VERM); faixa(T, .106, .009, CREME); faixa_greca(T, .118, .070, 12, '#ecdcb8', VERM); faixa(T, .190, .010, OCRE); faixa(T, .200, .145, TURQ); [T.forma(bola((i + .5) * W / 10, .262, .024, .016), CREME, .003, .002, .004, linha=(.0025, TINTA)) for i in range(10)]; faixa(T, .340, .046, OCRE, .003); faixa(T, .386, .30, '#ecdcb8')
        for i in range(5): x = (i + .5) * W / 5; flor_grande(T, x, .528, .066, .2 * i, VERM2, REB); [D.folha(T, (x + s * .055, .505), PI / 2 - s * (.95 - .55 * k), .085, .034, (PLUMA2, PLUMA)[k], .004, s * .4, .0022, '#a7d08a') for s in (-1, 1) for k in (0, 1)]; D.borboleta(T.em(x + W / 10, .535, .085, .25 * (-1) ** i), OCRE, VERM, TURQ, .03)
        faixa(T, .402, .012, VERM); faixa(T, .606, .012, TURQ); faixa(T, .622, .024, VERM); faixa(T, .646, .20, '#b0502c')
    F = pintado(w, .70, des, '#ecdcb8', 1300); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); ib = int(np.argmax(P[:, 1])); O.add(b, 'corpo', f.torno(P, int(w / FINO / 1.1), pote(F, w, 0, ybo=s_[ib] + .004)), f.torno_leve(C, 22, quina=70), gaiola=.012, peso=.95)
    tubo(O, b, 'pe', [(0, .098, .098), (0, .058, .134), (0, .020, .150), (0, .0, .152)], [.036, .030, .025, .029], 8, 4, lambda U, a: (.0014 * (np.abs(U - .055) < .006), Cores(a.shape, VERM).poe(OCRE, np.abs(U - .055) < .007).m()), [T4(r=k * TAU / 3) for k in range(3)])
    # what burns: coals with the fire in their joints, tears of resin on them
    g = np.random.default_rng(8); R = .184; cs = np.stack([g.uniform(-R, R, 90), g.uniform(-R, R, 90)], 1)
    def brasa(x, y):
        r = np.hypot(x, y); d = np.stack([np.hypot(x - a, y - c) for a, c in cs]); i = np.argsort(d, 0)[:2]; d1, d2 = np.take_along_axis(d, i, 0); k = np.clip((d2 - d1) / .016, 0, 1); q = np.mod(np.sin(i[0] * 12.99) * 43758.5, 1); n = t.ruido(np.stack([x, y, 0 * x], -1), .010, 2, 3); C_ = Cores(x.shape, '#33160c'); C_.poe('#a03a12', P_(.35, .75, n) * P_(.95, .3, r / R)); C_.poe('#a89c8e', P_(.55, .78, n) * P_(.25, .7, q) * k * P_(.35, .9, r / R)); C_.poe('#ff7a1a', (1 - P_(.12, .62, k)) * P_(1.0, .72, r / R)); C_.poe('#ffc04a', (1 - P_(.05, .30, k)) * P_(.7, .4, r / R)); C_.poe('#d9a03c', P_(.86, .90, q) * k)
        return .020 * k ** .6 * (.5 + .7 * q) + .026 * (1 - (r / R) ** 2) + (n - .5) * .004, C_.m()
    q = f.placa(2 * R + .006, 2 * R + .006, int(2 * R / FINO), int(2 * R / FINO), brasa); ok = np.hypot(q.V[:, 0], q.V[:, 1]) < R; Fq = q.tri(); al = f.enxuga(f.Malha(q.V, Fq[ok[Fq].all(1)], q.A)); an = np.arange(18) * TAU / 18; r_ = [(R, .002), (R * .62, .026), (R * .28, .038)]; Pl = np.concatenate([np.stack([a_ * np.cos(an), a_ * np.sin(an), 0 * an + z], 1) for a_, z in r_] + [[[0, 0, .040]]]); n = 18; Fl = [q_ for k in range(2) for i in range(n) for q_ in ([k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n], [k * n + i, (k + 1) * n + (i + 1) % n, (k + 1) * n + i])] + [[2 * n + i, 2 * n + (i + 1) % n, 3 * n] for i in range(n)]
    G = mat(rot_x(-PI / 2), (0, .650, 0)); O.add(b, 'brasa', al.move(G), f.fecha_normais(f.Malha(Pl, Fl, uv=Pl[:, :2]).move(G), 80), gaiola=.020, peso=1.0)


ALTB = (.775, .845, .845, .775)
@feito
def festa_flores(tam=TAM):
    fe.A.rasc = A.rasc; cena = os.path.join(A.rasc, 'beira.npz'); em = fe.A.em; fe.A.em = lambda n: cena if n == 'cena.npz' else em(n)
    O, m, d = assado('festa_flores', lambda: fe._biombo(tam, 'biombo-baixo', beira(), ALTB, .03, tudo)); fe.A.em = em; T = t.Tela(m, d); q = np.load(cena); F = type('F', (), dict(c=q['c'].astype(F32), r=q['r'].astype(F32), m=q['m'].astype(F32), z=q['z'], px=q['d'][0], py=q['d'][1], h=q['d'][2], ny=q['c'].shape[0], nx=q['c'].shape[1])); n = {p.nome: p.id for p in O.p}
    acaba(O, T, m, .52, .10); me = np.zeros(T.ids.shape, F32); fl = T.id(*[n['folha%d' % i] for i in range(4)])
    for i in range(4): c, r, m_, z = lida(F, T.P[..., 0] + (i + .5) * BW / 4, T.P[..., 1] - .03); on = T.id(n['folha%d' % i]); T.poe((c, r, 0.0, 0.0), on); me = np.maximum(me, m_ * on)
    vivo = T.id(n['brasa']); cor = np.stack([T[k] for k in 'rgb'], -1); T.poe((cor, .9, 0.0, 0.0), vivo); verde = T.id(n['folha'], n['pluma']); T.rug = np.where(verde > .5, .42, T.rug); fecha(T, np.clip(me + P_(.45, .55, T['ou']) * (1 - fl), 0, 1), .31, .22, .10); mo_ = O.modelos()
    anc = {'fogareiro': dict(bico1=(0, .700, 0)), 'festao': dict(gancho1=(-LF_ / 2, 0, .02), gancho2=(LF_ / 2, 0, .02))}; guarda('festa_flores', dict(festa_flores=dict(t=T.fim())), {k: dict(lods=f.lods(v), anc=anc.get(k)) for k, v in mo_.items()})


if __name__ == '__main__': A.main()
