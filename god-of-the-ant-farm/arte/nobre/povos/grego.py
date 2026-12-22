# grego: the Greek noble pieces — «o marfim e o mar» (planos/vitrine.md §9): the Ionic column, the throne of state, the seated
# lion, the griffin tripod, the aedicule of the sun. The mould of the other peoples' workshops: read arte/nobre/LEIA.md.
#   VENV/bin/python arte/nobre/povos/grego.py coluna [trono leao bronze moveis] [ver]   sculpts, bakes and paints those sets (kept in the
#                                                       draft folder, NOBRE_RASCUNHO), and with «ver» a sheet of each model
#   VENV/bin/python arte/nobre/povos/grego.py pacote    writes js/nobre-grego.js from what the draft folder has
import faulthandler, math, os, pickle, sys, time; faulthandler.register(10)
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI)]
import forma as f, tinta as t
from scipy import ndimage as nd
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z, v3, u, tira, corta

RASC = os.environ.get('NOBRE_RASCUNHO', '/tmp/nobre-grego'); os.makedirs(RASC, exist_ok=True)
MARMORE, AZUL, VERM = '#e9e2d4', '#1f3f6e', '#8f3a28'
FEITO = {}  # (set → its maker: it sculpts, gives the pieces and the masks to bake() and then paints)
def feito(fn): FEITO[fn.__name__] = fn; return fn
SO_TINTA = 'tinta' in sys.argv  # (the maps of the last bake painted again: seconds, not minutes)


def assado(set, fn):
    """What fn sculpts and bakes, kept in the draft folder for the painter."""
    fo = os.path.join(RASC, set + '.assado')
    if SO_TINTA and os.path.exists(fo): return pickle.load(open(fo, 'rb'))
    r = fn()
    for p in r[0]: p.alta = None
    pickle.dump(r, open(fo, 'wb'), protocol=5); return r


def guarda(set, tex, modelos): pickle.dump(dict(tex=tex, modelos=modelos), open(os.path.join(RASC, set + '.pkl'), 'wb'))
def abre(set): return pickle.load(open(os.path.join(RASC, set + '.pkl'), 'rb'))


# ------------------------------ the column ------------------------------
CAN = 24; R0, R1 = .340, .292  # (the flutes; the shaft's radius at its foot and under the capital)


def canelura(ang, r, k=1.0):
    """The flutes, metres inward at the angle: an ellipse between two narrow fillets; k 0 closes them."""
    w = TAU / CAN; x = np.abs(((ang / w) % 1) - .5) * 2; q = np.clip(x / .86, 0, 1); return -.40 * w * r * np.sqrt(np.clip(1 - q ** 2.2, 0, 1)) * k


def fim_canelura(ang, y, y0, y1):
    """1 where the flute is open, 0 where it is closed, its end round: y0 the closed end, y1 where it is whole."""
    w = TAU / CAN; x = np.clip(np.abs(((ang / w) % 1) - .5) * 2 / .86, 0, 1); t = (y - y0) / (y1 - y0); return np.sqrt(np.clip(1 - (1 - np.clip((t - 1 + np.sqrt(1 - x ** 2)) / 1, 0, 1)) ** 2, 0, 1))


SEG, SEG0 = (0, .07, .28, .5, .72, .93), (0, .07, .5, .93)  # (a flute's points, near and far)
def fuste_leve(rows, seg):
    """Eight flutes of the shaft, a metre high, its swelling in it; the uv the whole strip."""
    w = TAU / CAN; ys = np.linspace(0, 1, rows); r = R0 - (R0 - R1) * ys ** 1.55; aa = np.concatenate([(k + np.array(seg)) * w for k in range(8)] + [[8 * w]]); X, Y = np.meshgrid(aa, ys, indexing='ij'); Rr = r[None] + canelura(aa[:, None], r[None])
    return f.grade(np.stack([Rr * np.sin(X - 4 * w), Y, Rr * np.cos(X - 4 * w)], -1), uv=np.stack([X / (8 * w), Y], -1))


def ponta_leve(raio, ys, aberta, n, seg=(0, .07, .28, .5, .72, .93)):
    """The light end of the fluted shaft: n flutes whose hollows close (aberta(y): 1 whole, 0 closed) on a skin of radius raio(y)."""
    w = TAU / CAN; aa = np.concatenate([(k + np.array(seg)) * w for k in range(n)] + [[n * w]]) - n * w / 2; ys = np.asarray(ys, float); X, Y = np.meshgrid(aa, ys, indexing='ij'); r = np.array([raio(y) for y in ys])[None]; R = r + canelura(X, r, np.array([aberta(y) for y in ys])[None]); return f.grade(np.stack([R * np.sin(X), Y, R * np.cos(X)], -1), uv=np.stack([X * R0, Y], -1))


def _coluna(tam):
    q = math.pi / 2; A = (-q / 2, q / 2); AA = (-q / 2 - .06, q / 2 + .06); w = TAU / CAN
    # --- the Attic base, a quarter of it, four times
    P, C = f.perfil(('p', .452, 0), ('p', .452, .004), ('r', .452, .136, .24, 6), ('p', .425, .138), ('p', .425, .150), ('c', .392, .238, .42, 6), ('p', .404, .240), ('p', .404, .252), ('r', .404, .348, .22, 6), ('p', .372, .350), ('p', .372, .362), ('c', R0, .430, .18, 4), ('p', R0, .450), h=.0013)
    TR = f.tranca(1024, 512, 2.0); n_tr = 14
    def rb(uu, vv, an, y):
        d = np.zeros_like(uu); ouro = np.zeros_like(uu); az = np.zeros_like(uu); k = (y > .2521) & (y < .3479); yy = np.clip((y - .252) / .096, 0, 1); lat = np.arccos(np.clip(1 - 2 * yy, -1, 1)) / math.pi
        H = le_img(TR, an / TAU * n_tr, (lat - .16) / .68, 1.0, 1.0); H = np.where((lat > .16) & (lat < .84), H, 0); d = d + k * ((H - .5) * .012 * f.passo(0, .10, lat) * f.passo(1, .90, lat)); olho = np.hypot((an / TAU * n_tr * 2) % 1 - .5, (lat - .5) / .68 * 1.0); ouro = np.where(k, f.passo(.14, .11, olho), ouro); az = np.where(k & (lat > .15) & (lat < .85), f.passo(.16, .04, H), az)
        k2 = y < .1361; la = np.arccos(np.clip(1 - 2 * np.clip((y - .004) / .132, 0, 1), -1, 1)) / math.pi; d = d + np.where(k2 & (y > .0045), -.0045 * np.sqrt(np.clip(1 - (2 * ((la * 7) % 1) - 1) ** 2, 0, 1)) * f.passo(.02, .12, la) * f.passo(.98, .88, la), 0)
        d = d + np.where(y > .366, canelura(an, R0) * fim_canelura(an, y, .372, .412), 0); return d, dict(ouro=ouro, azul=az)
    ap = P[P[:, 1] > .3621]; ry = lambda y: float(np.interp(y, ap[:, 1], ap[:, 0])); k = np.nonzero(C[:, 1] > .3621)[0][0]; pt = ponta_leve(ry, (.362, .382, .400, .450), lambda y: {.362: 0, .382: .55, .400: .95, .450: 1}[y], 6); pt.uv[:, 1] += .9
    pe = f.torno_leve(C[:k], 10, A); base = Peca('base', f.torno(P, 1000, rb, AA), f.junta(f.Malha(pe.V, pe.tri(), uv=pe.uv, N=pe.N), f.fecha_normais(f.Malha(pt.V, pt.tri(), uv=pt.uv), 80)), f.giros(4), id=1, gaiola=.022, modelo='base')
    # --- the shaft: eight flutes, one strip of the picture that repeats both ways
    w8 = 8 * w; aa = np.linspace(-w * .3, w8 + w * .3, 1500); ys = np.linspace(-.05, .55, 40); X, Y = np.meshgrid(aa, ys, indexing='ij'); Rr = R0 + canelura(X, R0); alta = f.grade(np.stack([Rr * np.sin(X - w8 / 2), Y, Rr * np.cos(X - w8 / 2)], -1))
    bk = fuste_leve(2, SEG); bk.V[:, [0, 2]] *= (R0 / np.where(bk.V[:, 1] > .5, R1, R0))[:, None]; bk.V[:, 1] *= .5; fu = Peca('fuste', alta, f.fecha_normais(bk, 80), f.giros(3), id=2, gaiola=.012, lugar=(0, 0, .28, 1), angulo=80, modelo='fuste')
    # --- the capital's turned parts, a quarter: the flutes' ends, the bead, the neck with its palmettes, the echinus
    Pc, Cc = f.perfil(('p', R1, 0), ('p', R1, .052), ('c', R1 + .012, .070, .1, 2), ('r', R1 + .012, .094, .5, 4), ('p', R1 + .004, .095), ('p', R1 + .010, .24), ('p', R1 + .022, .350), ('r', R1 + .024, .374, .5, 4), ('p', R1 + .02, .375), ('r', R1 + .088, .462, .28, 5), ('p', R1 + .088, .475), ('p', .25, .48), h=.0013)
    AN = f.antemio(2048, 512, 4.0, 2); CO = f.contas(512, 256); OV = f.ovos(512, 512, .8)
    def rc(uu, vv, an, y):
        d = np.zeros_like(uu); ou = np.zeros_like(uu); az = np.zeros_like(uu); ve = np.zeros_like(uu); d = d + np.where(y < .06, canelura(an, R1) * fim_canelura(an, .06 - y, .006, .045), 0)
        for a, b in ((.070, .094), (.350, .374)): k = (y > a) & (y < b); H = le_img(CO, an / TAU * 24, np.clip((y - a) / (b - a), 0, 1), 1.0, 1.0); d = d + k * (H - .55) * .009; ou = np.where(k, 1, ou)
        k = (y > .100) & (y < .346); H = le_img(AN, an / TAU * 8, np.clip((y - .102) / .24, 0, 1), 2.0, 1.0) * k; d = d + H * .011; ou = np.where(k, f.passo(.05, .15, H), ou); az = np.where(k, 1, az)
        k = (y > .3755) & (y < .4615); H = le_img(OV, an / TAU * CAN, np.clip((vv - 0) * 0 + (y - .3755) / .086, 0, 1), 1.0, 1.0) * k; d = d + (H - .35) * .020 * k; ve = np.where(k, f.passo(.22, .08, H), ve); return d, dict(ouro=ou, azul=az, verm=ve)
    pt = ponta_leve(lambda y: R1, (0, .036, .052), lambda y: {0: 1, .036: .8, .052: 0}[y], 6); pt.uv[:, 1] -= .1; pe = f.torno_leve(Cc[1:], 10, A)
    colo = Peca('colo', f.torno(Pc, 1000, rc, AA), f.junta(f.Malha(pe.V, pe.tri(), uv=pe.uv, N=pe.N), f.fecha_normais(f.Malha(pt.V, pt.tri(), uv=pt.uv), 80)), f.giros(4), id=3, gaiola=.022, modelo='capitel')
    # --- the volutes: four faces, each curved in plan so its two volutes meet its neighbours' on the diagonals
    volt = _volutas()
    pecas = [fu, base, colo, volt]; dens = f.empacota([base, colo, volt], tam, 5, (.292, 0, 1, 1)); f.empacota([fu], tam); print('  densidade %.0f pontos/m' % dens)
    return [base, colo, volt], f.grava(pecas, tam, ('ouro', 'azul', 'verm'), ao_longe=.35), dens


@feito
def coluna(tam=1024):
    (base, colo, volt), m, dens = assado('coluna', lambda: _coluna(tam)); w = TAU / CAN
    # the strip of the shaft in a space that closes on itself both ways: a ring the length of a repeat
    k = int(.28 * tam) + 1; U, V = np.meshgrid((np.arange(k) + .5) / (.28 * tam) * TAU, (np.arange(tam) + .5) / tam * TAU); rb_, ra = 8 * w * R0 / TAU, 2.75 / TAU; m['P'][:, :k] = np.stack([(ra + rb_ * np.cos(U)) * np.cos(V), rb_ * np.sin(U), (ra + rb_ * np.cos(U)) * np.sin(V)], -1) + 3; m['N'][:, :k] = m['N'][tam // 2:tam // 2 + 1, :k]
    for q2 in ('AO', 'AOP', 'C'): m[q2][:, :k] = np.median(m[q2][tam // 3:2 * tam // 3, :k], 0)[None]
    T = t.Tela(m, dens); T.poe(t.marmore(T, MARMORE, '#8f8577', .55, .55, .20, .5)); ouro = T['ouro']; az, ve = T['azul'], T['verm']
    T.poe(t.tinta_terra(T, AZUL, .62, .16, MARMORE), az * (ouro < .5)); T.poe(t.tinta_terra(T, VERM, .62, .16, MARMORE), ve * (ouro < .5)); T.suja('#3a2c1c', .75, .15, np.where(ouro > .5, .25, 1)); T.gasta(.5, 1.12); T.poe(t.ouro(T, rug=.32), ouro)
    tex = T.fim(ao=.9)
    # --- the light models as the game has them
    def fmod(rows, sg): a = fuste_leve(rows, sg); a = f.fecha_normais(a, 80); g = []; [g.append((lambda b: (b.uv.__setitem__((slice(None), 1), b.uv[:, 1] * 3 + .37 * i), b)[1])(a.move(M))) for i, M in enumerate(f.giros(3))]; o = f.junta(g); o.uv[:, 0] *= .28; return o.V, o.N, o.uv, o.tri()
    guarda('coluna', dict(coluna=dict(t=tex)), {'coluna-base': f.lods([base]), 'coluna-fuste': [fmod(4, SEG), fmod(2, SEG0)], 'coluna-capitel': f.lods([colo, volt])})




def _volutas():
    """The front face of the capital's upper part: the canalis, its two volutes, the abacus — clay on a curved plate."""
    X0 = .405; z0, z1 = .305, .405; pot = 2.6; xs = np.linspace(0, .5, 2000); zx = z0 + (z1 - z0) * (xs / X0) ** pot; ds = np.sqrt(1 + np.gradient(zx, xs) ** 2); sx = np.concatenate([[0], np.cumsum((ds[1:] + ds[:-1]) / 2 * np.diff(xs))])
    S1 = float(np.interp(X0, xs, sx)); R = .198; yc = .668 - R; sc = S1 - .852 * R - .003; rl = .16
    # the plate's picture, in (s, y): the outline and the relief, metres
    px = .0006; W, H = .56 * 2, .40; nx, ny = int(W / px), int(H / px); s = (np.arange(nx) + .5) * px - W / 2; y = .69 - (np.arange(ny) + .5) * px; Y, Sg = np.meshgrid(y, s, indexing='ij'); a = np.abs(Sg)
    e, r = f.espiral(R, 2.75, rl, 900, 1); k = math.log(1 / rl) / (2.75 * TAU); top = np.array([[-.02, yc + R], [sc, yc + R]]); baixo = f.reparte(np.array([[-.02, yc + .47 * R - .022], [.04, yc + .47 * R - .021], [sc * .55, yc + .50 * R - .008], [sc, yc + math.exp(-k * TAU) * R]]), 60)
    esp = e + [sc, yc]; fil = lambda L, w: f.risco(a, Y, L, w); wf = lambda r: .0045 + .036 * r
    F = np.maximum.reduce([fil(np.concatenate([top, esp]), np.concatenate([[wf(R)] * 2, wf(r)])), fil(baixo, wf(R * .7))])
    ph = np.arctan2(a - sc, Y - yc) % TAU; rr = np.hypot(a - sc, Y - yc); lim = R * np.exp(-k * ph) + wf(R) * .8; disco = lim - rr; corpo = np.minimum(np.minimum(yc + R + wf(R) * .8 - Y, sc - a), Y - np.interp(a, baixo[:, 0], baixo[:, 1]) + wf(R)); D = np.maximum(disco, corpo)  # (inside > 0)
    # (the channel: a hollow as deep as it is far from the lines that hold it)
    from scipy import spatial; L = np.concatenate([f.reparte(top, 200), esp, f.reparte(baixo, 200)]); wl = np.concatenate([np.full(200, wf(R)), wf(r), np.full(200, wf(R * .7))]); dl, il = spatial.cKDTree(L).query(np.stack([a.ravel(), Y.ravel()], 1), workers=3); df = np.maximum(dl - wl[il], 0).reshape(a.shape); can = .030 * (1 - np.exp(-df / .020))
    olho = f.domo(rl * R * 1.0 - rr, rl * R); can = np.where(rr < rl * R * 1.2, np.minimum(can, .003), can); Hh = -can + F * .0095 + olho * .016; Hh = nd.gaussian_filter(Hh, 1.2); ouro = np.maximum(f.passo(.05, .3, F), olho > 0).astype(np.float32); azul = 1 - ouro
    FO = f.folhas_agua(256, 256, .7)
    def campo(P):
        x, yy, z = P.T; ax = np.abs(x); q = np.interp(ax, xs, sx); zz = np.interp(ax, xs, zx); dz = np.interp(ax, xs, ds); dep = (z - zz) / dz; rd = lambda I: le_img(I, q * np.sign(x) + W / 2, yy - (.69 - H), W, H, False)
        d1 = np.maximum(np.maximum(-rd(D), dep - rd(Hh)), -(dep + .10 + .05 * np.clip(q / S1, 0, 1)))
        # the abacus: the same curve, a little out, its corners cut across, a leaf moulding under a plain fillet
        rec = np.interp(yy, [.670, .676, .7265, .7285, .75], [.004, .004, .030, .034, .034]); rec = rec + np.where((yy > .677) & (yy < .7265), .010 * np.sin(np.clip((yy - .677) / .0495, 0, 1) * math.pi), 0); lf = le_img(FO, q, np.clip((yy - .679) / .046, 0, 1), .0385, 1.0); lf = np.where((yy > .679) & (yy < .725), lf * .008, 0); canto = (ax + z) / math.sqrt(2) - (.548 + rec * .55)
        d2 = np.maximum.reduce([dep - rec - lf, canto, yy - .75, .669 - yy, -(dep + .22)]); return np.minimum(d1, d2) * .8
    p = u(f.Custom(campo, ((-.47, .30, .16), (.47, .752, .47)))); alta = f.barro([p], .0021, it=2, coarse=4)
    V = alta.V; q = np.interp(np.abs(V[:, 0]), xs, sx) * np.sign(V[:, 0]); rd = lambda I: le_img(I, q + W / 2, V[:, 1] - (.69 - H), W, H, False); zz = np.interp(np.abs(V[:, 0]), xs, zx); frente = (V[:, 2] - zz) > -.03; ab = V[:, 1] > .669
    ouv = rd(ouro) * frente; lf = le_img(FO, q, np.clip((V[:, 1] - .679) / .046, 0, 1), .0385, 1.0); alta.marca(ouro=np.where(ab, 0, ouv), azul=np.where(~ab & frente & (rd(D) > .004), rd(azul), 0), verm=np.where(ab & (V[:, 1] > .679) & (V[:, 1] < .7255) & frente, f.passo(.22, .08, lf), 0))
    # (only its own quarter: the faces between the diagonals)
    c = V[alta.F].mean(1); full = alta; alta = f.enxuga(f.Malha(full.V, full.F[(np.abs(c[:, 0]) < c[:, 2] + .012)], full.A))
    leve = _volutas_leve(S1, sc, yc, R, k, wf, esp, r, baixo, D, Hh, W, H, sx, xs, zx, ds); print('  volutas', len(alta.F), len(leve.tri())); return Peca('volutas', alta, leve, f.giros(4), id=4, gaiola=.016, modelo='capitel')


def _volutas_leve(S1, sc, yc, R, k, wf, esp, r, baixo, D, Hh, W, H, sx, xs, zx, ds):
    """The light one, laid by hand: the outline, the fillets' line and the bottom of the channel sewn in the plate's own plane, a rim behind,
    and the abacus a moulding carried along the same curve to the corner's cut."""
    from skimage import measure; from scipy.spatial import Delaunay; px = W / D.shape[1]; q = D[:, D.shape[1] // 2:]; c = max(measure.find_contours(np.pad(q, 1, constant_values=-.02), 0), key=len); c = np.stack([(c[:, 1] - .5) * px, .69 - (c[:, 0] - .5) * px], 1); c = c[c[:, 0] > .0012]
    j = np.argmax(np.linalg.norm(np.diff(np.concatenate([c, c[:1]]), axis=0), axis=1)) + 1; c = np.concatenate([c[j:], c[:j]]); c[0, 0] = c[-1, 0] = 0; c = f.reparte(c, 40); at = lambda I, P: le_img(I, P[:, 0] + W / 2, P[:, 1] - (.69 - H), W, H, False)
    ph = np.concatenate([np.arange(0, TAU, TAU / 14), np.arange(TAU, 2 * TAU, TAU / 10), np.arange(2 * TAU, 2.6 * TAU, TAU / 8)]); lin_ = lambda e: np.stack([np.sin(ph) * R * np.exp(-k * (ph + e)), np.cos(ph) * R * np.exp(-k * (ph + e))], 1) + [sc, yc]; xx = np.linspace(0, sc, 4)[:3]; b0 = np.interp(xx, baixo[:, 0], baixo[:, 1])
    dentro = np.concatenate([lin_(0)[1:], lin_(.75 * math.pi), [[sc, yc]], *[np.stack([xx, t], 1) for t in (np.full(3, yc + R - .004), np.full(3, yc + R - .022), (yc + R + b0) / 2, b0 + .018, b0)]]); dentro = dentro[at(D, dentro) > .014]
    P = np.concatenate([c, dentro]); T = Delaunay(P).simplices; g = P[T].mean(1); T = T[(at(D, g) > 0) & (np.abs(np.linalg.det(np.stack([P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]], 1))) > 1e-7)]
    def lugar(s, dep): x = np.interp(np.abs(s), sx, xs); n = nrm2(np.stack([-np.interp(x, xs, np.gradient(zx, xs)), np.ones_like(x)], 1)); return np.stack([np.sign(s) * (x + n[:, 0] * dep), np.interp(x, xs, zx) + n[:, 1] * dep], 1), n
    nrm2 = f.nrm; out = []; h = at(Hh, P); h[:len(c)] = .005; xz, n = lugar(P[:, 0], h); V = np.stack([xz[:, 0], P[:, 1], xz[:, 1]], 1); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])[:, 2]; T = np.where((fn < 0)[:, None], T[:, ::-1], T); m = f.Malha(V, T, uv=P + [.6, 0])
    xf = np.stack([xz[:len(c), 0] - 0, xz[:len(c), 1]], 1); tt = np.clip((xf[:, 1] - xf[:, 0]) / np.maximum(n[:len(c), 1] - n[:len(c), 0], .2), .004, .13); tr = np.stack([V[:len(c)], np.stack([xf[:, 0] - n[:len(c), 0] * tt, c[:, 1], xf[:, 1] - n[:len(c), 1] * tt], 1)], 1); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); aro = f.grade(tr, uv=np.stack([np.stack([l, l], 1), np.stack([0 * tt, tt], 1) - .3], -1))
    cg = (tr[1:, 0] + tr[:-1, 0]) / 2 - [sc, yc, 0]; nf = np.cross(tr[1:, 0] - tr[:-1, 0], tr[:-1, 1] - tr[:-1, 0]); 
    if (nf[:, 0] * (tr[1:, 0, 1] - tr[:-1, 0, 1]) * 0 + (nf * np.stack([cg[:, 0], cg[:, 1], 0 * cg[:, 0]], 1)).sum(1)).sum() < 0: aro.F = aro.F[:, ::-1]
    lado = f.junta(m, aro); lado = f.fecha_normais(lado, 60); es = lado.move(f.ESPELHO)
    # the abacus: its profile (y, out) at each step along the face, then the corner's cut
    pr = np.array([[.669, .000], [.6765, .004], [.690, .018], [.708, .036], [.7265, .032], [.7285, .034], [.75, .034], [.75, -.20]]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]); st = np.linspace(0, 1, 6); G = np.zeros((len(st) * 2, len(pr), 3)); U = np.zeros((len(st) * 2, len(pr), 2))
    for j, (y, o) in enumerate(pr):
        o2 = max(o, 0); q = np.linspace(0, .52, 400); p, _ = lugar(q, np.full(400, o)); lim = (.548 + o2 * .55) * math.sqrt(2); e = np.interp(lim, p[:, 0] + p[:, 1], q) if o >= 0 else .30; a = st * e; p, _ = lugar(a, np.full(len(a), o))
        if o < 0: p[:, 1] = np.maximum(p[:, 0], p[:, 1])
        G[len(st):, j] = np.stack([p[:, 0], np.full(len(a), y), p[:, 1]], 1); U[len(st):, j] = np.stack([a, np.full(len(a), L[j])], 1)
        if o >= 0: G[len(st) * 2 - 1, j]; 
    # (the last column: the middle of the corner's cut, on the diagonal)
    ult = G[-1].copy(); d = np.where(pr[:, 1] >= 0, .548 + np.maximum(pr[:, 1], 0) * .55, np.hypot(ult[:, 0], ult[:, 2])) / math.sqrt(2); ca = np.stack([d, pr[:, 0], d], 1); G = np.concatenate([G[len(st):], ca[None]]); uu = U[len(st):]; U = np.concatenate([uu, uu[-1:] + np.stack([np.linalg.norm(ca - ult, axis=1), 0 * d], 1)[None]]); G = np.concatenate([G[:0:-1] * [-1, 1, 1], G]); U = np.concatenate([U[:0:-1] * [-1, 1], U]); ab = f.fecha_normais(f.grade(G, uv=U + [0, 1.2]), 40)
    return f.junta(*[f.Malha(q.V, q.tri(), uv=q.uv + [dx, 0], N=q.N) for q, dx in ((lado, 0), (es, 1.5), (ab, 0))])


# ------------------------------ the pack ------------------------------
SETS = {'trono': 1}  # (the heroes)
def pacote():
    from pacote import Pacote
    P = Pacote('grego'); P.mais = ['nobre-grego-2.js']
    for s in FEITO:
        if not os.path.exists(os.path.join(RASC, s + '.pkl')): print('sem', s); continue
        d = abre(s)
        for n, x in d['tex'].items(): P.tex(n, *x['t'], heroi=n in SETS, q=x.get('q'))
        for n, x in d['modelos'].items(): x = x if isinstance(x, dict) else dict(lods=x); P.modelo(n, x.get('set', s), x['lods'], x.get('anc'))
    P.grava()


def ver(s, **kw):
    import ver as w; d = abre(s); a, n, o = next(iter(d['tex'].values()))['t']; out = []
    for k, x in d['modelos'].items(): x = x if isinstance(x, dict) else dict(lods=x); fo = os.path.join(RASC, 'ver-%s.png' % k); print(k, [len(q[3]) for q in x['lods']], '%.0f s' % w.folha(fo, x['lods'][0], a, n, o, legenda='%s %s tri' % (k, [len(q[3]) for q in x['lods']]), **kw)); out.append(fo)
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    for s in FEITO:
        if s in a: t0 = time.time(); FEITO[s](); print('%s: %.0f s' % (s, time.time() - t0))
        if s in a and 'ver' in a: ver(s)
    if 'pacote' in a: pacote()
