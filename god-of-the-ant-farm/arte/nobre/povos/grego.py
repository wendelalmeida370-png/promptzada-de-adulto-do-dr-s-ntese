# grego: the Greek noble pieces — «o marfim e o mar» (planos/vitrine.md §9): the Ionic column, the throne of state, the seated
# lion, the griffin tripod, the aedicule of the sun. The mould of the other peoples' workshops: read arte/nobre/LEIA.md.
#   VENV/bin/python arte/nobre/povos/grego.py coluna [trono leao bronze moveis] [ver]   sculpts, bakes and paints those sets (kept in the
#                                                       draft folder, NOBRE_RASCUNHO), and with «ver» a sheet of each model
#   VENV/bin/python arte/nobre/povos/grego.py pacote    writes js/nobre-grego.js from what the draft folder has («mais»: only its list of the other files)
import copy, math, os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI)]
import forma as f, tinta as t
from atelie import Atelie
from scipy import ndimage as nd
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z, v3, u, tira, corta

A = Atelie('grego', herois=('trono',), Q=dict(trono=dict(a=50, n=48, o=72), leao=dict(a=54, n=60, o=64), deusa=dict(a=52, n=54, o=62)), relevo=dict(deusa=.5, trono=.45, leao=.6, moveis=.45, bronze=.5, edicula=.45, coluna=.45))  # (the throne's points are fine, its picture bears a hard squeeze; the lion's locks do not)
feito, assado, guarda = A.feito, A.assado, A.guarda
MARMORE, AZUL, VERM = '#e9e2d4', '#1f3f6e', '#8f3a28'


# ------------------------------ the column ------------------------------
CAN = 24; R0, R1 = .340, .292; EQ = .372  # (the flutes; the shaft's radius at its foot and under the capital; the echinus')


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


def _partes_coluna():
    """The column's pieces: a third of the shaft's strip, a quarter of the base, of the neck and of the volutes' part."""
    q = math.pi / 2; A = (-q / 2, q / 2); AA = (-q / 2 - .06, q / 2 + .06); w = TAU / CAN
    # --- the Attic base, a quarter of it, four times
    P, C = f.perfil(('p', .452, 0), ('p', .452, .004), ('r', .452, .136, .24, 6), ('p', .425, .138), ('p', .425, .150), ('c', .392, .238, .42, 6), ('p', .404, .240), ('p', .404, .252), ('r', .404, .348, .22, 6), ('p', .372, .350), ('p', .372, .362), ('c', R0, .430, .18, 4), ('p', R0, .450), h=.0013)
    TR = f.tranca(1024, 512, 2.0); n_tr = 14
    def rb(uu, vv, an, y):
        d = np.zeros_like(uu); ouro = np.zeros_like(uu); az = np.zeros_like(uu); k = (y > .2521) & (y < .3479); yy = np.clip((y - .252) / .096, 0, 1); lat = np.arccos(np.clip(1 - 2 * yy, -1, 1)) / math.pi
        H = le_img(TR, an / TAU * n_tr, (lat - .16) / .68, 1.0, 1.0); H = np.where((lat > .16) & (lat < .84), H, 0); d = d + k * ((H - .5) * .012 * f.passo(0, .10, lat) * f.passo(1, .90, lat)); olho = np.hypot((an / TAU * n_tr * 2) % 1 - .5, (lat - .5) / .68 * 1.0); ouro = np.where(k, f.passo(.14, .11, olho), ouro); az = np.where(k & (lat > .15) & (lat < .85), f.passo(.16, .04, H), az)
        k2 = y < .1361; la = np.arccos(np.clip(1 - 2 * np.clip((y - .004) / .132, 0, 1), -1, 1)) / math.pi; d = d + np.where(k2 & (y > .0045), -.0045 * np.sqrt(np.clip(1 - (2 * ((la * 7) % 1) - 1) ** 2, 0, 1)) * f.passo(.02, .12, la) * f.passo(.98, .88, la), 0)
        return d, dict(ouro=ouro, azul=az, raio=np.where(y > .366, canelura(an, R0) * fim_canelura(an, y, .372, .412), 0))
    ap = P[P[:, 1] > .3621]; ry = lambda y: float(np.interp(y, ap[:, 1], ap[:, 0])); k = np.nonzero(C[:, 1] > .3621)[0][0]; pt = ponta_leve(ry, (.362, .382, .400, .450), lambda y: {.362: 0, .382: .55, .400: .95, .450: 1}[y], 6); pt.uv[:, 1] += .9
    pe = f.torno_leve(C[:k], 9, A); base = Peca('base', f.torno(P, 1000, rb, AA), f.junta(f.Malha(pe.V, pe.tri(), uv=pe.uv, N=pe.N), f.fecha_normais(f.Malha(pt.V, pt.tri(), uv=pt.uv), 80)), f.giros(4), id=1, gaiola=.022, modelo='base')
    # --- the shaft: eight flutes, one strip of the picture that repeats both ways
    w8 = 8 * w; aa = np.linspace(-w * .3, w8 + w * .3, 1500); ys = np.linspace(-.05, .55, 40); X, Y = np.meshgrid(aa, ys, indexing='ij'); Rr = R0 + canelura(X, R0); alta = f.grade(np.stack([Rr * np.sin(X - w8 / 2), Y, Rr * np.cos(X - w8 / 2)], -1))
    bk = fuste_leve(2, SEG); bk.V[:, [0, 2]] *= (R0 / np.where(bk.V[:, 1] > .5, R1, R0))[:, None]; bk.V[:, 1] *= .5; fu = Peca('fuste', alta, f.fecha_normais(bk, 80), f.giros(3), id=2, gaiola=.012, lugar=(0, 0, .28, 1), angulo=80, modelo='fuste')
    # --- the capital's turned parts, a quarter: the flutes' ends, the bead, the neck with its palmettes, the echinus
    Pc, Cc = f.perfil(('p', R1, 0), ('p', R1, .052), ('c', R1 + .012, .070, .1, 2), ('r', R1 + .012, .094, .5, 4), ('p', R1 + .004, .095), ('p', R1 + .010, .24), ('p', R1 + .022, .350), ('r', R1 + .024, .374, .5, 4), ('p', R1 + .02, .375), ('r', EQ, .464, .28, 5), ('p', EQ, .4705), ('r', EQ - .010, .4795, .4, 3), ('p', .25, .4815), h=.0013)
    AN = f.antemio(2048, 512, 4.0, 2); CO = f.contas(512, 256); OV = f.ovos(512, 512, .8)
    def rc(uu, vv, an, y):
        d = np.zeros_like(uu); ou = np.zeros_like(uu); az = np.zeros_like(uu); ve = np.zeros_like(uu); d = d + np.where(y < .06, canelura(an, R1) * fim_canelura(an, .06 - y, .006, .045), 0)
        for a, b in ((.070, .094), (.350, .374)): k = (y > a) & (y < b); H = le_img(CO, an / TAU * 24, np.clip((y - a) / (b - a), 0, 1), 1.0, 1.0); d = d + k * (H - .55) * .009; ou = np.where(k, 1, ou)
        k = (y > .100) & (y < .346); H = le_img(AN, an / TAU * 8, np.clip((y - .102) / .24, 0, 1), 2.0, 1.0) * k; d = d + H * .011; ou = np.where(k, f.passo(.05, .15, H), ou); az = np.where(k, 1, az)
        k = (y > .3755) & (y < .4635); H = le_img(OV, an / TAU * CAN + .5, np.clip((y - .3755) / .088, 0, 1), 1.0, 1.0) * k; d = d + (H - .35) * .020 * k; ve = np.where(k, f.passo(.22, .08, H), ve); return d, dict(ouro=ou, azul=az, verm=ve)
    pt = ponta_leve(lambda y: R1, (0, .036, .052), lambda y: {0: 1, .036: .8, .052: 0}[y], 6); pt.uv[:, 1] -= .1; pe = f.torno_leve(Cc[1:], 9, A)
    colo = Peca('colo', f.torno(Pc, 1000, rc, AA), f.junta(f.Malha(pe.V, pe.tri(), uv=pe.uv, N=pe.N), f.fecha_normais(f.Malha(pt.V, pt.tri(), uv=pt.uv), 80)), f.giros(4), id=3, gaiola=.022, modelo='capitel')
    # --- the volutes: four faces, each curved in plan so its two volutes meet its neighbours' on the diagonals
    volt = _volutas(); return fu, base, colo, volt, _cantos()


def _coluna(tam):
    fu, base, colo, volt, canto = _partes_coluna()
    pecas = [fu, base, colo, volt, canto]; dens = f.empacota([base, colo, volt, canto], tam, 5, (.292, 0, 1, 1)); f.empacota([fu], tam); print('  densidade %.0f pontos/m' % dens)
    return [base, colo, volt, canto], f.grava(pecas, tam, ('ouro', 'azul', 'verm'), ao_longe=.35), dens


@feito
def coluna(tam=1024):
    (base, colo, volt, canto), m, dens = assado('coluna', lambda: _coluna(tam)); w = TAU / CAN
    # the strip of the shaft in a space that closes on itself both ways: a ring the length of a repeat
    k = int(.28 * tam) + 1; U, V = np.meshgrid((np.arange(k) + .5) / (.28 * tam) * TAU, (np.arange(tam) + .5) / tam * TAU); rb_, ra = 8 * w * R0 / TAU, 2.75 / TAU; m['P'][:, :k] = np.stack([(ra + rb_ * np.cos(U)) * np.cos(V), rb_ * np.sin(U), (ra + rb_ * np.cos(U)) * np.sin(V)], -1) + 3; m['N'][:, :k] = m['N'][tam // 2:tam // 2 + 1, :k]
    for q2 in ('AO', 'AOP', 'C'): m[q2][:, :k] = np.median(m[q2][tam // 3:2 * tam // 3, :k], 0)[None]
    # (and the flutes' ends take the shaft's own shade where they meet it)
    fa = ((np.arange(k) + .5) / (.28 * tam) * 8) % 1; o = np.argsort(fa); Pq = m['P'].reshape(-1, 3); an = (np.arctan2(Pq[:, 0], Pq[:, 2]) / w) % 1; Id = m['id'].reshape(-1); fora = (np.arange(tam * tam) % tam) >= k; jt = np.where(Id == 1, f.passo(.395, .449, Pq[:, 1]), np.where(Id == 3, f.passo(.040, .001, Pq[:, 1]), 0)) * fora
    for q2 in ('AO', 'AOP', 'C'): I = m[q2].reshape(-1); m[q2] = (I + (np.interp(an, fa[o], np.median(m[q2][:, :k], 0)[o], period=1) - I) * jt).reshape(tam, tam).astype(np.float32)
    T = t.Tela(m, dens); veio = np.ones((tam, tam), np.float32) * .55; veio[:, :k] = .07  # (the strip comes back three times a metre: a vein marked in it is a ladder of one vein; the broad clouds of the stone carry it)
    T.poe(t.marmore(T, MARMORE, '#8f8577', .55, veio, .20, .5)); ouro = T['ouro']; az, ve = T['azul'], T['verm']
    T.poe(t.tinta_terra(T, AZUL, .62, .16, MARMORE), T.sob(az, ouro)); T.poe(t.tinta_terra(T, VERM, .62, .16, MARMORE), T.sob(ve, ouro)); T.suja('#3a2c1c', .75, .15, np.where(ouro > .5, .25, 1)); T.gasta(.5, 1.12); T.poe(t.ouro(T, rug=.32), ouro)
    tex = T.fim(ao=.9)
    # --- the light models as the game has them
    def fmod(rows, sg): a = fuste_leve(rows, sg); a = f.fecha_normais(a, 80); g = []; [g.append((lambda b: (b.uv.__setitem__((slice(None), 1), b.uv[:, 1] * 3 + .37 * i), b)[1])(a.move(M))) for i, M in enumerate(f.giros(3))]; o = f.junta(g); o.uv[:, 0] *= .28; return o.V, o.N, o.uv, o.tri()
    guarda('coluna', dict(coluna=dict(t=tex)), {'coluna-base': f.lods([base]), 'coluna-fuste': [fmod(4, SEG), fmod(2, SEG0)], 'coluna-capitel': f.lods([colo, volt, canto], 1040)})  # (the far ones: the temple's front asks for them by the dozen, 40 thousand in all)




def _volutas():
    """The front face of the capital's upper part: the canalis, its two volutes, the abacus — clay on a curved plate."""
    X0 = .405; z0, z1 = .338, .405; pot = 2.6; xs = np.linspace(0, .5, 2000); zx = z0 + (z1 - z0) * (xs / X0) ** pot; ds = np.sqrt(1 + np.gradient(zx, xs) ** 2); sx = np.concatenate([[0], np.cumsum((ds[1:] + ds[:-1]) / 2 * np.diff(xs))])
    S1 = float(np.interp(X0, xs, sx)); R = .198; yc = .668 - R; sc = S1 - .852 * R - .003; rl = .16
    # the plate's picture, in (s, y): the outline and the relief, metres
    px = .0006; W, H = .56 * 2, .40; nx, ny = int(W / px), int(H / px); s = (np.arange(nx) + .5) * px - W / 2; y = .69 - (np.arange(ny) + .5) * px; Y, Sg = np.meshgrid(y, s, indexing='ij'); a = np.abs(Sg)
    e, r = f.espiral(R, 2.75, rl, 900, 1); k = math.log(1 / rl) / (2.75 * TAU); top = np.array([[-.02, yc + R], [sc, yc + R]]); yo = .4895; yv = yc + math.exp(-k * TAU) * R; baixo = np.stack([(q := np.linspace(-.02, sc, 60)), yo + (yv - yo) * np.clip(q / sc, 0, 1) ** 2.1], 1)  # (its lower line sags from the scrolls to rest on the eggs: nothing open between them)
    esp = e + [sc, yc]; fil = lambda L, w: f.risco(a, Y, L, w); wf = lambda r: .0045 + .036 * r
    F = np.maximum.reduce([fil(np.concatenate([top, esp]), np.concatenate([[wf(R)] * 2, wf(r)])), fil(baixo, wf(R * .7))])
    ph = np.arctan2(a - sc, Y - yc) % TAU; rr = np.hypot(a - sc, Y - yc); lim = R * np.exp(-k * ph) + wf(R) * .8; disco = lim - rr; corpo = np.minimum(np.minimum(yc + R + wf(R) * .8 - Y, sc + .03 - a), Y - np.interp(a, baixo[:, 0], baixo[:, 1]) + wf(R)); D = np.maximum(disco, corpo)  # (inside > 0)
    # (the channel: a hollow as deep as it is far from the lines that hold it)
    from scipy import spatial; L = np.concatenate([f.reparte(top, 200), esp, f.reparte(baixo, 200)]); wl = np.concatenate([np.full(200, wf(R)), wf(r), np.full(200, wf(R * .7))]); dl, il = spatial.cKDTree(L).query(np.stack([a.ravel(), Y.ravel()], 1), workers=3); df = np.maximum(dl - wl[il], 0).reshape(a.shape); D = np.maximum(D, .8 * wf(R) - dl.reshape(a.shape)); can = .030 * (1 - np.exp(-df / .020))
    olho = f.domo(rl * R * 1.0 - rr, rl * R); can = np.where(rr < rl * R * 1.2, np.minimum(can, .003), can); Hh = -can + F * .0095 + olho * .016; Hh = nd.gaussian_filter(Hh, 1.2); ouro = np.maximum(f.passo(.05, .3, F), olho > 0).astype(np.float32); azul = 1 - ouro
    FO = f.folhas_agua(256, 256, .7)
    def campo(P):
        x, yy, z = P.T; ax = np.abs(x); q = np.interp(ax, xs, sx); zz = np.interp(ax, xs, zx); dz = np.interp(ax, xs, ds); dep = (z - zz) / dz; rd = lambda I: le_img(I, q * np.sign(x) + W / 2, yy - (.69 - H), W, H, False)
        d1 = np.maximum(np.maximum(-rd(D), dep - rd(Hh)), -(dep + .30))
        # the abacus: the same curve, a little out, its corners cut across, a leaf moulding under a plain fillet
        rec = np.interp(yy, [.670, .676, .7265, .7285, .75], [.004, .004, .030, .034, .034]); rec = rec + np.where((yy > .677) & (yy < .7265), .010 * np.sin(np.clip((yy - .677) / .0495, 0, 1) * math.pi), 0); lf = le_img(FO, q, np.clip((yy - .679) / .046, 0, 1), .0385, 1.0); lf = np.where((yy > .679) & (yy < .725), lf * .008, 0); canto = (ax + z) / math.sqrt(2) - (.548 + rec * .55)
        d2 = np.maximum.reduce([dep - rec - lf, canto, yy - .75, .669 - yy, -(dep + .22)]); return np.minimum(d1, d2) * .8
    p = u(f.Custom(campo, ((-.47, .27, .13), (.47, .752, .47)))); alta = f.barro([p], .0021, it=2, coarse=4)
    V = alta.V; q = np.interp(np.abs(V[:, 0]), xs, sx) * np.sign(V[:, 0]); rd = lambda I: le_img(I, q + W / 2, V[:, 1] - (.69 - H), W, H, False); zz = np.interp(np.abs(V[:, 0]), xs, zx); frente = f.passo(-.034, -.026, V[:, 2] - zz); ab = V[:, 1] > .669
    ouv = rd(ouro) * frente; lf = le_img(FO, q, np.clip((V[:, 1] - .679) / .046, 0, 1), .0385, 1.0); alta.marca(ouro=np.where(ab, 0, ouv), azul=np.where(ab, 0, rd(azul) * frente * f.passo(.002, .005, rd(D))), verm=np.where(ab & (V[:, 1] > .679) & (V[:, 1] < .7255), f.passo(.22, .08, lf) * frente, 0))
    # (only its own quarter: the faces between the diagonals)
    c = V[alta.F].mean(1); full = alta; alta = f.enxuga(f.Malha(full.V, full.F[(np.abs(c[:, 0]) < c[:, 2] + .012)], full.A))
    leve = _volutas_leve(S1, sc, yc, R, k, wf, esp, r, baixo, D, Hh, W, H, sx, xs, zx, ds); print('  volutas', len(alta.F), len(leve.tri())); return Peca('volutas', alta, leve, f.giros(4), id=4, gaiola=.016, modelo='capitel')


def _volutas_leve(S1, sc, yc, R, k, wf, esp, r, baixo, D, Hh, W, H, sx, xs, zx, ds):
    """The light one, laid by hand: the outline, the fillets' line and the bottom of the channel sewn in the plate's own plane, a rim behind,
    and the abacus a moulding carried along the same curve to the corner's cut."""
    from skimage import measure; from scipy.spatial import Delaunay; px = W / D.shape[1]; q = D[:, D.shape[1] // 2:]; c = max(measure.find_contours(np.pad(q, 1, constant_values=-.02), 0), key=len); c = np.stack([(c[:, 1] - .5) * px, .69 - (c[:, 0] - .5) * px], 1); c = c[c[:, 0] > .0012]
    j = np.argmax(np.linalg.norm(np.diff(np.concatenate([c, c[:1]]), axis=0), axis=1)) + 1; c = np.concatenate([c[j:], c[:j]]); c[0, 0] = c[-1, 0] = 0; c = f.reparte(c, 40); at = lambda I, P: le_img(I, P[:, 0] + W / 2, P[:, 1] - (.69 - H), W, H, False)
    ph = np.concatenate([np.arange(0, TAU, TAU / 14), np.arange(TAU, 2 * TAU, TAU / 10), np.arange(2 * TAU, 2.6 * TAU, TAU / 8)]); lin_ = lambda e: np.stack([np.sin(ph) * R * np.exp(-k * (ph + e)), np.cos(ph) * R * np.exp(-k * (ph + e))], 1) + [sc, yc]; xx = np.linspace(0, sc, 4)[:3]; b0 = np.interp(xx, baixo[:, 0], baixo[:, 1])
    dentro = np.concatenate([lin_(0)[1:], lin_(.75 * math.pi), [[sc, yc]], *[np.stack([xx, t], 1) for t in (np.full(3, yc + R - .004), np.full(3, yc + R - .022), (yc + R + b0) / 2, b0 + .018, b0)]]); from scipy.spatial import cKDTree; dentro = dentro[(at(D, dentro) > .004) & (cKDTree(f.reparte(c, 600)).query(dentro)[0] > .0135)]
    P = np.concatenate([c, dentro]); T = Delaunay(P).simplices; g = P[T].mean(1); T = T[(at(D, g) > 0) & (np.abs(np.linalg.det(np.stack([P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]], 1))) > 1e-7)]
    def lugar(s, dep): x = np.interp(np.abs(s), sx, xs); n = nrm2(np.stack([-np.interp(x, xs, np.gradient(zx, xs)), np.ones_like(x)], 1)); return np.stack([np.sign(s) * (x + n[:, 0] * dep), np.interp(x, xs, zx) + n[:, 1] * dep], 1), n
    nrm2 = f.nrm; out = []; h = at(Hh, P); h[:len(c)] = .005; xz, n = lugar(P[:, 0], h); V = np.stack([xz[:, 0], P[:, 1], xz[:, 1]], 1); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])[:, 2]; T = np.where((fn < 0)[:, None], T[:, ::-1], T); m = f.Malha(V, T, uv=P + [.6, 0])
    xf = np.stack([xz[:len(c), 0] - 0, xz[:len(c), 1]], 1); nn = n[:len(c)]; diag = (xf[:, 1] - xf[:, 0]) / np.maximum(nn[:, 1] - nn[:, 0], .2); rn = np.interp(c[:, 1], [.24, .35, .376, .44, .464, .4815, .52], [R1 + .008, R1 + .018, R1 + .012, EQ - .03, EQ - .004, .30, .20]); bq = (xf * nn).sum(1); mic = bq - np.sqrt(np.maximum(bq ** 2 - (xf ** 2).sum(1) + rn ** 2, 0)); mic = np.where(bq ** 2 - (xf ** 2).sum(1) + rn ** 2 > 0, mic, 9); tt = np.clip(np.minimum(diag, mic + .006), .002, .30); tr = np.stack([V[:len(c)], np.stack([xf[:, 0] - n[:len(c), 0] * tt, c[:, 1], xf[:, 1] - n[:len(c), 1] * tt], 1)], 1); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); aro = f.grade(tr, uv=np.stack([np.stack([l, l], 1), np.stack([0 * tt, tt], 1) - .3], -1))
    # (the rim goes back to the neighbour's on the diagonal, or into the neck: the scroll is solid)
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


def _cantos():
    """The half palmette that fills the corner between each scroll and the eggs, one at each side of each face: cut in the plate, laid on the echinus' round."""
    w, h = .092, .104; n = 420; X, Y = np.meshgrid((np.arange(n) + .5) / n * w - w / 2, h - (np.arange(n) + .5) / n * h); H = np.zeros((n, n)); D = np.full((n, n), -1.0); o = (.040, .092)  # (its heart, up by the scroll; five petals fan down and in)
    for an, L, lw in ((-1.60, .064, .017), (-2.62, .074, .018), (-1.94, .078, .021), (-2.28, .082, .021)):
        d, tt, b = f._petala(X, Y, *o, an, L, lw, .70); kk = f.domo(d, .0042) * (.0068 + .0042 * tt) - np.exp(-(b / .0022) ** 2) * .0030 * f.passo(.12, .35, tt) * (d > 0); H = np.where(d > 0, np.maximum(kk, H * .55), H); D = np.maximum(D, d)
    b_ = f.domo(.0105 - np.hypot(X - o[0], Y - o[1]), .0105); H = np.maximum(H, b_ * .0125); D = np.maximum(D, .0105 - np.hypot(X - o[0], Y - o[1])); al, lv = f.recorte(nd.gaussian_filter(H, 1.5), nd.gaussian_filter(D, 2.0), w, h, .010, quinas=30, miolo=9, passo_=.0009, verso=False); al.marca(ouro=1)
    def curva(m):  # (round the axis, leaning with the eggs' own slope)
        V = m.V.copy(); y = V[:, 1] + .384; rr = np.interp(y, [.384, .42, .455, .49], [.352, .374, .388, .390]) + V[:, 2]; a = (V[:, 0] + .092) / .372; m = f.Malha(np.stack([rr * np.sin(a), y, rr * np.cos(a)], 1), m.F, m.A, m.uv); return m
    M = [np.eye(4), f.ESPELHO]; return Peca('canto', curva(al), f.fecha_normais(curva(lv), 60), [G @ E for G in f.giros(4) for E in M], id=5, gaiola=.010, modelo='capitel')


# ------------------------------ the figures of the throne ------------------------------
E = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, R), k)
C2 = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)


def rosto(M, h=.0024, forte=.12, forca=1.5):
    """A head for a figure a hand tall: cut deeper than nature, as a carver does for what is seen small and from afar — its sockets, its
    nose, its mouth drawn out of the skin —, the eyes and the lips marked for the painter."""
    P = f.cabeca(forte=forte); m = f.barro(P, h, it=2); V0 = m.V.copy(); base = m.suaviza(16); m.V = m.V + (m.V - base.V) * forca * f.passo(.0, .05, m.V[:, 2])[:, None]
    ax = np.abs(V0[:, 0]); y, z = V0[:, 1], V0[:, 2]; o = np.hypot((ax - .0318) / 1.25, y - .1226); olho = np.maximum(f.passo(.0078, .0064, o), f.passo(.0030, .0016, np.abs(y - .1300 + .9 * (ax - .0318) ** 2 / .02)) * f.passo(.019, .016, np.abs(ax - .0325))) * (z > .080)
    sob = f.passo(.0042, .0024, np.abs(y - (.1435 - 14 * (ax - .031) ** 2))) * (ax > .008) * (ax < .056) * (z > .05); labio = f.passo(1.0, .8, np.hypot(V0[:, 0] / .0215, (y - .0545) / .0068)) * (z > .085); return m.marca(olho=np.maximum(olho, .55 * sob), labio=labio).move(M)


def asa_plana(L, prim=9, sec=7, esp=.007, quinas=64, miolo=9, curva=.0, enrola=.0, larga=1.0, px=.0004):
    """A wing drawn as a jeweller cuts it: a thin plate L tall, its root at the origin, facing +Z, x out, y up — the bone up to the wrist,
    the long feathers fanned from it, two rows of coverts and the down laid over them like scales, every feather with its shaft, its
    barbs and the step where it lies on the next —, cut round their tips; the same behind. enrola: how much the tips curl back;
    larga: how wide it opens. → (high, light)."""
    lo, hi = np.array([-.10, -.04]) * L, np.array([.86 * larga, 1.02]) * L; L = L * .86; nx, ny = ((hi - lo) / px).astype(int); X, Y = np.meshgrid(lo[0] + (np.arange(nx) + .5) * px, hi[1] - (np.arange(ny) + .5) * px); H = np.zeros((ny, nx)); D = np.full((ny, nx), -1.0)
    osso = f.reparte(f.suave(np.array([(.03, .0), (.015, .20), (-.030, .42), (.02, .585), (.13, .645)]) * [L * larga, L], 200), 200); at = lambda q: np.array([np.interp(q, np.linspace(0, 1, 200), osso[:, 0]), np.interp(q, np.linspace(0, 1, 200), osso[:, 1])])
    def pena(o, an, l, w, alto, k=0.0, fina=.55, barba=1.0):
        nonlocal H, D
        a = X - o[0]; b = Y - o[1]; s_ = (a * math.cos(an) + b * math.sin(an)) / l; c = -a * math.sin(an) + b * math.cos(an); c = c - k * l * np.clip(s_, 0, 1.3) ** 2; t_ = np.clip(s_, 0, 1)
        q = w / 2 * (fina + (1 - fina) * np.sin(np.clip(t_ / .62, 0, 1) * math.pi / 2)) * np.sqrt(np.clip(1 - np.clip((t_ - .80) / .20, 0, 1) ** 2, 0, 1)); d = np.where((s_ > 0) & (s_ < 1), np.minimum(q - np.abs(c), (1 - s_) * l), -np.maximum(np.maximum(-s_, s_ - 1) * l, np.abs(c) - w / 2 - .001))
        h = alto + f.domo(d, w * .22) * w * .10 + c * .10 + np.exp(-(c / (w * .055)) ** 2) * w * .055 * (1 - t_ ** 3) - barba * w * .020 * f.passo(.9, .35, np.abs(((s_ * l - np.abs(c) * 1.1) / (w * .22)) % 1 - .5) * 2) * (np.abs(c) > w * .08)
        H = np.where(d > 0, h, H); D = np.maximum(D, d)
    e = L * .010; g = math.radians
    for i in range(prim): q = i / (prim - 1); pena(at(1 - .22 * q), g(76 - 54 * q ** .75), L * (.40 + .10 * math.sin(math.pi * min(1, q * 1.25 + .1)) + .06 * (1 - q)) * (1 if q < .9 else .97), L * .112, e * (1.0 + .05 * i), -enrola * (.5 + .5 * q))
    for i in range(sec): q = i / (sec - 1); pena(at(.76 - .54 * q), g(24 - 34 * q), L * (.54 - .20 * q) * larga, L * .098 * larga ** 1.2, e * (1.6 + .05 * i), -enrola)
    n = prim + sec
    for i in range(n): q = i / (n - 1); pena(at(.99 - .80 * q), g(76 - 88 * q), L * (.265 - .095 * q), L * .068, e * (2.7 + .02 * i), 0)
    for i in range(n): q = (i + .5) / n; pena(at(1.0 - .84 * q), g(78 - 92 * q), L * (.150 - .045 * q), L * .055, e * (3.6 + .02 * i), 0, barba=0)
    r = np.full(X.shape, 9.0); par = np.zeros(X.shape)
    for k in range(0, 200, 2): dd = np.hypot(X - osso[k, 0], Y - osso[k, 1]); par = np.where(dd < r, k / 199, par); r = np.minimum(r, dd)
    b = L * .046 * (1 - .35 * par); d = b - r; H = np.where(d > 0, np.maximum(H, e * 3.4 + f.domo(d, L * .046) * L * .030 - L * .0045 * f.passo(.8, .3, np.abs((par * 13 + .5 * (r / b) ** 2) % 1 - .5) * 2)), H); D = np.maximum(D, d)
    al, lv = f.recorte(nd.gaussian_filter(H, .7), nd.gaussian_filter(D, 1.0), hi[0] - lo[0], hi[1] - lo[1], esp, quinas=quinas, miolo=miolo, passo_=px * 1.5); out = []
    for q in (al, lv): q = q.t((lo[0] + hi[0]) / 2, lo[1], 0); q.V[:, 2] += curva * q.V[:, 1] ** 2 / L; q.N = None; out.append(q)
    return out[0], f.fecha_normais(out[1], 70)


def cabelo(P0, faixa=True, coque=True, trancas=0):
    """Hair for a head of forma.cabeca, in its frame: waves parted in the middle, drawn back to a knot, held by a band. → [Malha] with their masks."""
    def cap(P):
        x, y, z = P.T; q = np.linalg.norm((P - [0, .150, -.014]) / [.088, .1065, .110], axis=1); d = (q - 1) * .098; ax = np.abs(x); an = np.arctan2(ax, y - .10); w = np.sin(an * 19 + 1.5 * np.sin(z * 70) + z * 24); zl = np.interp(y + .10 * ax, [.02, .10, .150, .196, .212], [-.080, -.016, .028, .078, .25])  # (the hair's edge: the brow, the temple, before the ear, the nape)
        return np.maximum(d - .0050 * w * np.clip((.05 - np.abs(d)) / .05, 0, 1), (z - zl - .003 * w) * .6) * .8
    m = f.barro([u(f.Custom(cap, ((-.105, .03, -.135), (.105, .265, .105))))], P0, it=1); out = [m.marca(ouro=1)]
    if coque: b = f.barro([E((0, .118, -.128), (.036, .034, .030)), E((0, .118, -.150), (.026, .025, .022), .008)], P0, it=1); a = np.arctan2(b.V[:, 0], b.V[:, 1] - .118); out.append(b.desloca(.0025 * np.sin(a * 5 + b.V[:, 2] * 160)).marca(ouro=1))
    if faixa: an = np.linspace(0, TAU, 60, endpoint=False); c = np.stack([.0905 * np.sin(an), .176 + .012 * np.cos(an), -.014 + .1125 * np.cos(an)], 1); out.append(f.varre(f.redonda(10, .0052, .0030), c, fecha=True, up=(0, 1, 0)).marca(ouro=1))
    return out


def esfinge(h=.0014):
    """The sphinx under the arm: seated, .30 tall, facing +Z — ivory, her hair, her wings and her crown gold. → {body, head: high; wing (the
    right one), tail: (high, light)}: each its own piece, so the face has its own share of the picture."""
    P = []; dois = (1, -1)
    P += [C2((0, .080, -.098), (0, .150, -.012), .046, .046), E((0, .165, .006), (.044, .052, .040), .02)]
    for s_ in dois:
        P += [E((.036 * s_, .058, -.100), (.030, .054, .054), .012), C2((.050 * s_, .034, -.075), (.052 * s_, .013, -.030), .016, .012, .008), E((.052 * s_, .010, -.016), (.013, .010, .022), .005)]
        P += [C2((.029 * s_, .150, .014), (.030 * s_, .085, .034), .021, .0145, .012), C2((.030 * s_, .085, .034), (.030 * s_, .018, .036), .0145, .0115, .006), E((.030 * s_, .0115, .050), (.0150, .0115, .024), .006)]
        for k in (-1, 0, 1): P += [E((.030 * s_ + k * .0085, .0085, .069), (.0052, .0072, .0085), .003), E((.052 * s_ + k * .0075, .0075, .003), (.0045, .0065, .0075), .003)]
        P += [tira(f.Tubo([(.030 * s_ + k * .0045, .016, .062), (.030 * s_ + k * .0045, .004, .080)], .0012), .002) for k in (-1, 1)]
    P += [C2((0, .186, .004), (0, .232, .010), .025, .0205, .016)]
    M = mat(rot_x(.06), (0, .214, .010), .385); corpo = f.barro(P, h, it=2)
    # (a collar of beads and a plain bib of cloth: she is dressed to the shoulders)
    y = corpo.V[:, 1]; z = corpo.V[:, 2]; x = corpo.V[:, 0]; pe = np.hypot(x * 1.0, (y - .222) * 1.05); bib = (pe < .076) & (z > -.02) & (y > .148) & (y < .235); corpo = corpo.desloca(np.where(bib, .0016 + .0011 * (np.sin(pe * 520) > 0), 0) + 0 * y); corpo.marca(ouro=f.passo(.5, .6, bib.astype(float)))
    cb = rosto(M); hs = [m.move(M) for m in cabelo(.0030, faixa=False, coque=False)]; tr = []
    for s_ in dois:  # (three long tresses each side, beaded, over the shoulders)
        for k, (a, b) in enumerate((((.030, .270, .012), (.040, .176, .030)), ((.034, .268, .000), (.052, .180, .010)), ((.030, .266, -.014), (.050, .184, -.012)))):
            c = f.suave([(a[0] * s_, a[1], a[2]), ((a[0] + .007) * s_, .236, a[2] + .002), (b[0] * s_, .205, b[2]), (b[0] * s_, b[1], b[2] + .004)], 90); t_ = np.linspace(0, 1, 90); e = (.72 + .28 * np.abs(np.sin(t_ * math.pi * 9))) * (1 - .3 * t_); tr.append(f.varre(f.redonda(12, .0072), c, escala=np.stack([e, e], 1)).marca(ouro=1))
    P2, _ = f.perfil(('p', .0, .305), ('p', .026, .305), ('p', .027, .309), ('p', .0265, .311), ('c', .033, .333, .1), ('p', .0335, .337), ('p', .028, .337), ('p', 0, .334), h=.0012); polo = f.torno(P2[::1], 160, lambda U, V, an, y: np.where((y > .312) & (y < .332), .0012 * np.sin(an * 24), 0)).marca(ouro=1).t(0, 0, .004)
    c = f.suave([(0, .044, -.128), (.002, .024, -.166), (.012, .034, -.204), (.018, .078, -.222), (.012, .124, -.206), (.002, .150, -.174), (-.002, .142, -.150), (.004, .126, -.152)], 160); t_ = np.linspace(0, 1, 160); ra = .0082 - .0022 * f.passo(0, .6, t_) + .0058 * np.exp(-((t_ - .90) / .085) ** 2) - .0040 * f.passo(.93, 1, t_); ca = lambda n, k: f.varre(f.redonda(n, 1.0), c[k], escala=ra[k])  # (her tail, a round S behind her, its tuft)
    al = ca(28, np.arange(160)); V = al.V; q = np.repeat(t_, 28); q = np.concatenate([q, [0, 1]]); al = al.desloca(np.where(q > .80, .0009 * np.sin(np.tile(np.arange(28), 161)[:len(V)] / 28 * TAU * 7 + q * 40), 0)); al.marca(ouro=f.passo(.79, .81, q)); k = np.unique(np.concatenate([np.linspace(0, 159, 17).astype(int), [148, 154]])); lv = ca(6, k)
    aa, al_ = asa_plana(.185, 8, 6, esp=.0060, quinas=62, miolo=8, enrola=-.34, larga=1.3); R = mat(rot_x(-.62), (.036, .150, .002)) @ mat(rot_y(math.radians(-72)))
    return dict(corpo=corpo, cabeca=f.junta(cb, *hs, *tr, polo), asa=(aa.marca(ouro=1).move(R), al_.move(R)), cauda=(al, f.fecha_normais(f.Malha(lv.V, lv.tri(), uv=lv.uv), 80)))


def vitoria(h=.0014):
    """→ {body, head: high; wing: (high, light)}. The winged Victory on the upright: .42 tall, just come down, one foot forward, her dress blown back, a wreath held out before her —
    her dress and her wreath gold, her skin and her wings ivory."""
    dois = (1, -1); ys = np.concatenate([np.linspace(0, .175, 150), np.linspace(.176, .30, 110)]); t_ = ys / .30; lerp = lambda *q: np.interp(ys, [a for a, _ in q], [b for _, b in q])
    from scipy.ndimage import gaussian_filter1d as g1; sv = lambda v: g1(v, 9, mode='nearest')
    rx = sv(lerp((0, .066), (.03, .056), (.09, .044), (.15, .0415), (.175, .040), (.205, .0295), (.24, .034), (.262, .036), (.28, .033), (.292, .019), (.30, .013))); rz = sv(lerp((0, .072), (.03, .058), (.09, .038), (.15, .031), (.175, .030), (.205, .0225), (.24, .027), (.262, .026), (.28, .022), (.292, .016), (.30, .012))); cz = sv(lerp((0, -.030), (.05, -.016), (.10, -.006), (.16, -.002), (.30, .0))); cx = np.zeros_like(ys)
    def rel(an, y, t):
        base = f.passo(.19, .0, y); D = f.dobras(an + .35 * np.sin(y * 22 + an), 17); D2 = f.dobras(an * 1.0 + .5 + .2 * np.sin(y * 40), 26, fase=.4); perna = np.exp(-((an - .42) / .42) ** 2) * f.passo(.20, .13, y) * f.passo(.015, .06, y); d = D * (.0035 + .0125 * base) * (1 - .82 * perna) + perna * .013 * np.exp(-((y - .105) / .045) ** 2) + (y > .19) * (D2 * .0034) * f.passo(.292, .26, y)
        d = d + .009 * np.sin(an * 4 + 1) * f.passo(.05, .0, y); d = d + .0085 * np.exp(-((y - .246) / .017) ** 2) * (np.exp(-((an - .55) / .33) ** 2) + np.exp(-((an + .55) / .33) ** 2)); d = d - .003 * np.exp(-((y - .2075) / .004) ** 2); return d, dict(ouro=np.ones_like(an))
    corpo = f.veste(ys, cx, cz, rx, rz, 620, rel, tampa=True)
    # the overfold to the hip, its hem falling in points
    yo = np.linspace(.142, .214, 70); r2 = lambda a: np.interp(yo, ys, a)
    def rel2(an, y, t): D = f.dobras(an + .15, 15, fase=.2); return .0045 + D * .0105 * f.passo(.214, .15, y) + .006 * f.passo(.17, .142, y), dict(ouro=np.ones_like(an))
    so = f.veste(yo, 0, r2(cz), r2(rx), r2(rz), 520, rel2, tampa=True); an = np.arctan2(so.V[:, 0], so.V[:, 2] - .0); k = f.passo(.175, .142, so.V[:, 1]); so.V[:, 1] += k * (.013 * (np.abs(((an * 15 / TAU + .3) % 1) - .5) * 2 - .5) - .010 * np.cos(an))
    cinto = f.varre(f.redonda(10, .0030, .0022), np.stack([np.sin(a := np.linspace(0, TAU, 60, endpoint=False)) * .0335, 0 * a + .2085, np.cos(a) * .0265], 1), fecha=True, up=(0, 1, 0)).marca(ouro=1)
    P = [C2((0, .268, -.004), (0, .322, .002), .0165, .0125, 0), E((0, .275, -.004), (.034, .014, .017), .012)]
    for s_ in dois: P += [E((.0345 * s_, .273, -.003), (.0125, .0125, .0120), .01), C2((.036 * s_, .272, -.003), (.047 * s_, .222, .012), .0105, .0085, .006), C2((.047 * s_, .222, .012), (.022 * s_, .226, .062), .0085, .0062, .003), E((.0165 * s_, .227, .070), (.0065, .0052, .0095), .003)]; P += [u(f.Tubo([(.015 * s_, .229, .075), (.0135 * s_, .2335, .0795), (.0125 * s_, .232, .0725)], .0022), .001)]
    P += [E((.020, .009, .052), (.0100, .0075, .020), .0), E((-.022, .009, .034), (.0100, .0075, .018), .0)]
    pele = f.barro(P, h, it=2); mangas = []
    for s_ in dois:  # (short sleeves, pinned along the shoulder)
        c = f.suave([(.030 * s_, .278, -.002), (.040 * s_, .262, .000), (.046 * s_, .240, .006)], 40); e = np.stack([np.linspace(.9, 1.25, 40)] * 2, 1); m = f.varre(f.redonda(90, .0145), c, escala=e, relevo=lambda U, V: .0022 * f.dobras(V / .0145, 9)); mangas.append(m.marca(ouro=1))
    M = mat(rot_x(.05), (0, .306, .004), .285); cb = rosto(M); hs = [m.move(M) for m in cabelo(.0032)]
    a = np.linspace(0, TAU, 120, endpoint=False); cor = [f.varre(f.redonda(8, .0026), np.stack([.0255 * np.cos(a), .232 + .0255 * np.sin(a), .0775 + 0 * a], 1), fecha=True).marca(ouro=1)]
    for k in range(30): q = k * TAU / 30; m = f.folha(.0165, .0078, lambda t: (t, -.12 * t * t), n=(9, 5)).r(rot_y((k % 3 - 1) * .8)); m = m.r(rot_z(-.45 if k % 2 else .45)); cor.append(m.r(rot_z(q)).t(.0255 * math.cos(q), .232 + .0255 * math.sin(q), .0785).marca(ouro=1))
    aa, al = asa_plana(.262, 9, 7, esp=.0070, quinas=80, miolo=9, curva=.10, larga=1.25); R = mat(rot_x(-.20), (.010, .235, -.026)) @ mat(rot_y(math.radians(24)))
    pl, _ = f.perfil(('p', 0, -.012), ('p', .060, -.012), ('r', .060, .002, .3), ('p', 0, .003), h=.0015); disco = f.torno(pl, 180).s(1, 1, 1).marca(ouro=1).t(0, 0, .01)
    return dict(corpo=f.junta(corpo, so, cinto, pele, *mangas, *cor, disco), cabeca=f.junta(cb, *hs), asa=(aa.move(R), al.move(R)))


def hipocampo():
    """A horse of the sea, half a relief: rearing toward x = 0, its tail in a coil. In the panel's plane, metres. → (body, mane and fins, the tail's line)."""
    T = lambda p, r, k=0.0, z=0.0, n=0: u(f.Tubo([(q[0], q[1], q[2] if len(q) > 2 else z) for q in p], r, n, achata=((0, 0, 1), .66)), k); cauda = [(.248, .500), (.298, .405), (.336, .305), (.318, .205), (.246, .158), (.172, .182), (.146, .246), (.184, .296), (.226, .262)]
    P = [T(cauda, [.074, .070, .057, .046, .038, .031, .024, .017, .011], n=90), T([(.212, .722), (.262, .672), (.276, .600), (.246, .510)], [.036, .045, .059, .073], .02), E((.196, .488, .004), (.044, .056, .036), .03)]
    P += [T([(.206, .728), (.190, .706)], [.037, .035], .010, .004), T([(.186, .712), (.140, .676), (.112, .657)], [.030, .021, .0185], .012, .006), T([(.112, .655), (.104, .646)], [.0185, .0165], .004, .006), T([(.196, .690), (.152, .660)], [.020, .012], .010, .010)]
    P += [T([(.226, .478, .012), (.150, .528, .016), (.104, .508, .018)], [.040, .0240, .0165], .012), T([(.104, .508, .018), (.092, .448, .016)], [.0165, .0115], .004), T([(.092, .448, .016), (.086, .420, .016)], [.0125, .0185], .003), T([(.232, .446, .004), (.166, .436, .006), (.128, .420, .006)], [.038, .0225, .0155], .012), T([(.128, .420, .006), (.124, .392, .005), (.121, .366, .005), (.119, .354, .005), (.117, .338, .005)], [.0155, .0125, .0112, .0125, .0180], .004)]
    P += [T([(.218, .752, .006), (.214, .792, .008)], [.0115, .0030], .003), T([(.232, .750, 0), (.240, .786, 0)], [.0110, .0030], .003), tira(f.Tubo([(.098, .640, .018), (.128, .650, .024)], .0024), .002), tira(f.Sphere(v3(.108, .662, .0205), .0036), .002), u(f.Sphere(v3(.172, .712, .0265), .0062), .001), T([(.156, .718, .021), (.172, .7225, .026), (.186, .716, .025)], [.002, .0030, .002], .002), tira(f.Tubo([(.186, .676, .030), (.166, .690, .027)], [.003, .002]), .008)]
    C = f.reparte(f.suave([(.206, .756), (.246, .742), (.292, .690), (.322, .620), (.326, .560)], 60), 12); D = f.nrm(np.stack([np.gradient(C[:, 1]), -np.gradient(C[:, 0])], 1)); D = D * np.sign((D * (C - [.20, .60])).sum(1, keepdims=True)); G = []
    for i, (c, d) in enumerate(zip(C, D)):
        a = c - d * .024; dn = v3(d[0] * .95 + .10, d[1] * .80 - .42); l = .062 + .012 * (i % 2); G.append(T([(*a, .009), (*(a + d * l * .50 + [0, .004]), .017), (*(a + dn * l * .85), .015), (*(a + dn * l * 1.12 + [.010, .006]), .009)], [.0060, .0098, .0085, .0018]))
    F = f.reparte(f.suave(cauda, 200), 200); Tn = f.nrm(np.gradient(F, axis=0)); Nn = np.stack([-Tn[:, 1], Tn[:, 0]], 1); raio = np.interp(np.linspace(0, 1, 200), np.linspace(0, 1, 9), [.074, .070, .057, .046, .038, .031, .024, .017, .011])
    for i in range(18, 150, 11): a = F[i] + Nn[i] * raio[i] * .72; t = Nn[i] * .8 + Tn[i] * .75; l = .062 * (raio[i] / .07) ** .5; G.append(T([(*a, .010), (*(a + Nn[i] * l * .5), .011), (*(a + t * l), .006)], [.010, .0105, .002]))
    for dx, dy in ((.052, -.022), (.060, .012), (.036, .044), (.006, .050)): G.append(T([(.224, .264, .010), (.224 + dx * .55, .262 + dy * .55 - .004, .014), (.224 + dx, .262 + dy, .008)], [.008, .0135, .0025]))
    return P, G, F


def _encosto(w=.84, h=1.10, px=.0008):
    """The back's ivory: a palm of scrolls between two horses of the sea, over the running wave. → (H metres, ouro, azul), pictures w × h."""
    nx, ny = int(w / 2 / px), int(h / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px, h - (np.arange(ny) + .5) * px); P, G, F = hipocampo(); a = f.altura(P, X, Y, .07); a = nd.gaussian_filter(a, 1.6 * .0008 / px); b = f.altura(G, X, Y, .05); K = .62; H = np.maximum(a, b) * K
    # the scales of its tail, row by row along the coil
    from scipy import spatial; C = f.reparte(F, 1600); Tn = nrm_(np.gradient(C, axis=0)); dd, j = spatial.cKDTree(C).query(np.stack([X.ravel(), Y.ravel()], 1), workers=2); dd, j = dd.reshape(X.shape), j.reshape(X.shape); lado = (X - C[j, 0]) * -Tn[j, 1] + (Y - C[j, 1]) * Tn[j, 0]; comp = np.linalg.norm(np.diff(F, axis=0), axis=1).sum(); r_ = np.interp(j / 1600, np.linspace(0, 1, 9), [.074, .070, .057, .046, .038, .031, .024, .017, .011]); la = lado / (r_ * .36); fi = j / 1600 * 34; fr = np.floor(fi); q = (la + .5 * (fr % 2)) % 1 - .5; e = (fi % 1) - 1.7 * q * q; esc = np.where(e > 0, 1 - .8 * e, .30); H = H + np.where(b < a, (esc - .6) * .0042 * np.sqrt(r_ / .07) * f.passo(5.5, 8.5, fi) * f.passo(.004, .016, a), 0)
    # the tree: a stem with three pairs of scrolls, a cup at each, a great palmette over it
    S = np.zeros_like(H); fio = lambda L, r: f.risco(X, Y, np.asarray(L), r); st = .013
    for y0, R_, x0 in ((.255, .036, .050), (.60, .034, .046), (.735, .030, .042)):
        L = np.concatenate([f.suave([[.004, y0 - .13], [.010, y0 - .06], [x0 - R_ * .9, y0 + .02 + R_ * .55], [x0, y0 + .02 + R_]], 40), f.espiral(R_, 1.8, .16, 160, 1)[0] + [x0, y0 + .02]]); S = np.maximum(S, fio(L, np.concatenate([np.linspace(.010, .0085, 40), np.linspace(.0085, .005, 160)])))
        S = np.maximum(S, f.domo(f.ell(X, Y, x0, y0 + .02, R_ * .20, R_ * .20), R_ * .2) * 1.1)
        S = np.maximum(S, f.domo(f.ell(X, Y, 0, y0 - .012, .0215, .034), .016) * 1.05)
    S = np.maximum(S, f.domo(st * (1.25 - .55 * Y) - X, st) * ((Y > .10) & (Y < .845)) * .85); PA = f.palmeta(1024, 1024, 1.0, 11, 1.62, .17); pal = le_img(PA, X + .15, Y - .800, .30, .275, False) * (X < .15); S = np.maximum(S, pal * 1.15)
    H = np.maximum(H, S * .017); ON = f.ondas_v(1024, 512, 2.0); w0 = w / 2 / 3; on = le_img(ON, X, Y - .012, w0, .085, True) * (Y > .010) * (Y < .097); H = np.maximum(H, on * .016 * (Y < .097)); H = np.maximum(H, f.domo(.0045 - np.abs(Y - .104), .0045) * .006)
    ouro = np.maximum(f.passo(.10, .25, S), f.passo(.0015, .004, (b * K - a * K + .0005) * (b > .002))); ouro = np.maximum(ouro, (Y < .1085) & (Y > .0995)); az = f.passo(.0022, .0008, H); H, ouro, az = [np.concatenate([q[:, ::-1], q], 1).astype(np.float32) for q in (H, ouro, az)]; return H, ouro, az
nrm_ = f.nrm


def acroterio(w=.66, h=.56, px=.0008):
    """The crest: a great palmette on two pairs of scrolls, cut open. → (H 0..1, D metres inside), pictures w × h."""
    nx, ny = int(w / 2 / px), int(h / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px, h - (np.arange(ny) + .5) * px); PA = f.palmeta(1200, 1200, 1.0, 13, 1.50, .14, rolos=False); H = le_img(PA, X + .235, Y - .115, .47, .455, False) * (X < .235)
    for R_, c, L0, k in ((.088, (.205, .098), [(.0, .030), (.045, .012), (.12, .0085)], -1), (.050, (.085, .165), [(.012, .050), (.022, .110), (.045, .185)], 1)):
        e = f.espiral(R_, 1.75, .16, 260, 1)[0] if k == 1 else f.espiral(R_, 1.75, .16, 260, -1)[0] * [1, -1]
        L = np.concatenate([f.suave([*L0, tuple(e[0] + c)], 60), e + c]); rr = np.concatenate([np.linspace(.0135, .0135, 60), np.linspace(.0135, .0065, 260)]) * (1 if k == -1 else .8); H = np.maximum(H, f.risco(X, Y, L, rr) * .85); H = np.maximum(H, f.domo(f.ell(X, Y, *c, R_ * .22, R_ * .22), R_ * .22) * .95)
    for an, L_, x0, y0 in ((1.35, .115, .240, .175), (.95, .105, .175, .185)): d, t_, b_ = f._petala(X / .4, Y / .4, x0 / .4, y0 / .4, an, L_ / .4, .10, .6); H = np.maximum(H, np.where(d > 0, f.domo(d, .05) * .8, 0))
    H = np.maximum(H, f.risco(X, Y, f.suave([[.206, .180], [.235, .188], [.262, .184]], 20), np.linspace(.0085, .006, 20)) * .8)
    for an, L_, w_, k in ((.62, .115, .17, .80), (.0, .125, .20, 1.0)): d, t_, b_ = f._petala(X / .4, Y / .4, 0, .012 / .4, an, L_ / .4, w_, .5); H = np.where(d > 0, np.maximum(H * (.55 if an == 0 else 1), f.domo(d, .05) * k), H)
    H = np.maximum(H, f.domo(f.ell(X, Y, 0, .138, .020, .024), .02)); M = H > .02; M = nd.binary_closing(np.pad(M, 6), iterations=5)[6:-6, 6:-6]; M |= np.hypot(X, Y - .262) < .158; M = nd.gaussian_filter(M.astype(np.float32), 2.5) > .5  # (the palm's heart a whole plate behind its leaves)
    H = np.concatenate([H[:, ::-1], H], 1).astype(np.float32); M = np.concatenate([M[:, ::-1], M], 1); return H, f.distancia(M, w)


def coxim_leve(w, d, alto, e, rc, n=40, qs=(.999, .975, .92, .80, .55, .25)):
    """A cushion's light shape laid by hand, ring in ring to its middle — its rim |x/a|^e + |z/b|^e = 1 with points at the corners, alto(x, z, q) its
    height q of the way out — and its cord (rc its radius): a clean edge, where a simplified sculpture frays."""
    def ar(q, n): an = np.linspace(0, TAU, n, endpoint=False) + .5 * TAU / n; cs, sn = np.cos(an), np.sin(an); X, Z = np.sign(cs) * np.abs(cs) ** .55, np.sign(sn) * np.abs(sn) ** .55; r = q * (np.abs(X) ** e + np.abs(Z) ** e) ** (-1 / e); return r * X * w / 2, r * Z * d / 2
    P = []
    for q in qs: x, z = ar(q, n); P.append(np.stack([x, np.broadcast_to(alto(x, z, q), x.shape), z], 1))
    V = np.concatenate([*P, [[0, float(alto(0., 0., 0.)), 0]]]); k = np.arange(n); j = np.roll(k, -1); F = [np.concatenate([np.stack([k, k + n, j + n], 1), np.stack([k, j + n, j], 1)]) + i * n for i in range(len(qs) - 1)] + [np.stack([k + (len(qs) - 1) * n, np.full(n, len(V) - 1), j + (len(qs) - 1) * n], 1)]; F = np.concatenate(F); m = f.Malha(V, F, uv=V[:, [0, 2]] * [1, -1])
    if m.normais()[:, 1].sum() < 0: m.F = m.F[:, ::-1]
    b = f.enxuga(f.Malha(V * [1, -1, 1], m.F[m.F.max(1) < 3 * n][:, ::-1], uv=V[:, [0, 2]] + [w * 2, 0])); x, z = ar(1.0, n + 4); c = f.varre(f.redonda(4, rc), np.stack([x, 0 * x, z], 1), fecha=True, up=(0, 1, 0)); return f.fecha_normais(f.junta(m, b), 80), f.fecha_normais(f.Malha(c.V, c.tri(), uv=c.uv), 100)


def petalas(a, b, R, n, r0=.22, fase=0.0, larga=.94, veia=.0024):
    """A rosette inlaid: n petals from r0·R out to R at the points (a, b), metres — each with its three veins left open, a line of ground between two —
    → (how much inlay 0..1, a petal's height 0..1)."""
    r = np.hypot(a, b); an = np.arctan2(a, b) * n / TAU + fase; q = np.abs((an + .5) % 1 - .5) * 2; t_ = np.clip((r / R - r0) / (1 - r0), 0, 1); la = larga * np.clip(1 - np.clip((t_ - .62) / .38, 0, 1) ** 2.2, 0, 1) ** .5; meia = q * math.pi / n * r; borda = la * math.pi / n * r - meia; ve = np.minimum(meia, np.abs(meia - .42 * la * math.pi / n * r) + .5 * veia + .02 * f.passo(.80, .72, t_) * 0); dentro = f.passo(0, .0012, borda) * (r > r0 * R) * (r < R)
    return dentro * (1 - f.passo(veia, veia * .55, ve) * (t_ < .84) * (t_ > .06)), dentro * f.domo(np.maximum(borda, 0), .020)


def chave(w=384, h=320, d=.02):
    """The broad key: every stroke and every gap a fifth of its height — what reads across a hall where the fine one is a grey line. One repeat, 1.2 × its height."""
    M = np.array([[1, 1, 1, 1, 1, 0], [1, 0, 0, 0, 1, 0], [1, 0, 1, 1, 1, 0], [1, 0, 0, 0, 1, 0], [1, 0, 0, 0, 1, 1]], float); M = np.concatenate([M, M, M], 1); I = np.kron(M, np.ones((h // 5, w // 6))); D = f.distancia(np.pad(I, ((8, 8), (0, 0))) > .5, 3 * 1.2)[8:-8, w:2 * w]; return (np.clip(D / d + .5, 0, 1) * .9).astype(np.float32)


def _trono(tam):
    p = []; add = lambda *a, **k: p.append(Peca(*a, **k)); esp = [np.eye(4), f.ESPELHO]; t0 = time.time()
    # --- the turned legs in front
    P, C = f.perfil(('p', .036, 0), ('r', .036, .046, .34, 4), ('p', .030, .048), ('p', .043, .051), ('r', .043, .063, .5, 3), ('p', .032, .064), ('c', .058, .168, .10, 4), ('p', .058, .171), ('r', .058, .186, .5, 3), ('p', .038, .188), ('c', .040, .236, .16, 3), ('p', .049, .238), ('r', .049, .252, .5, 3), ('p', .036, .253), ('c', .062, .318, .16, 4), ('p', .064, .321), ('r', .064, .336, .5, 3), ('p', .054, .34), h=.0008); PM = f.antemio(1024, 512, 2.0, 1); FO = f.folhas_agua(256, 256, .7); CO = f.contas(512, 256)
    def rl(U, V, an, y):
        d = np.zeros_like(U); ou = np.zeros_like(U); mf = np.zeros_like(U); k = (y > .068) & (y < .166); H = le_img(PM, an / TAU * 4, np.clip((y - .070) / .093, 0, 1), 1.0, 1.0) * k; d = d + H * .0042; ou = np.where(k, f.passo(.06, .16, H), ou)
        for a, b in ((.051, .063), (.171, .186), (.238, .252), (.321, .336)): k = (y > a) & (y < b); ou = np.where(k, 1, ou); d = d + k * (le_img(CO, an / TAU * 14, np.clip((y - a) / (b - a), 0, 1), 1.0, 1.0) - .6) * .0040
        k = (y > .255) & (y < .318); H = le_img(FO, an / TAU * 10, 1 - np.clip((y - .256) / .061, 0, 1), 1.0, 1.0) * k; d = d + H * .0045; mf = np.where(k, f.passo(.10, .25, H), mf); k = (y > .189) & (y < .236); mf = np.where(k, 1, mf); d = d + np.where(k, .0016 * np.sqrt(np.clip(1 - (2 * ((an / TAU * 16) % 1) - 1) ** 2, 0, 1)), 0); return d, dict(ouro=ou, marfim=mf)
    add('perna', f.torno(P, 420, rl), f.torno_leve(C, 14), [mat(t=(.50, 0, .395)), mat(t=(-.50, 0, .395))], id=1, gaiola=.007)
    # --- the blocks over them, a rosette on each outer face
    RO = f.roseta(512, 512, 12, 2)
    def rb(face, a, b): H = le_img(RO, a + .048, b + .048, .096, .096, False) * (np.abs(a) < .048) * (np.abs(b) < .048) * (face in 'ZXx'); q = np.maximum(np.abs(a), np.abs(b)); fr = f.domo(.0035 - np.abs(q - .0535), .0035) * (face in 'ZXx'); return H * .0085 + fr * .003, dict(ouro=np.maximum(f.passo(.05, .15, H), f.passo(.1, .3, fr)))
    add('bloco', f.caixa_alta(.126, .126, .126, .003, .0011, rb), f.caixa(.126, .126, .126, .003, faces='xXyYzZ'), [mat(t=(.50, .403, .395)), mat(t=(-.50, .403, .395))], id=2, gaiola=.012)
    # --- the seat's rails: a golden key on blue between two rows of beads
    ME = f.meandro(256, 256)
    def trilho(L):
        def r(face, a, b):
            if face not in 'Zz': return np.zeros_like(a), dict(ouro=np.zeros_like(a), azul=np.zeros_like(a))
            n = max(1, round(L / .062)); k = np.abs(b) < .031; H = le_img(ME, (a + L / 2) / L * n, np.clip((b + .031) / .062, 0, 1), 1.0, 1.0) * k; d = np.where(k, H * .0045 - .002, 0); ou = np.where(k, f.passo(.2, .6, H), 0)
            for y in (-.0425, .0425): q = np.clip((b - y) / .015 + .5, 0, 1); kk = (q > 0) & (q < 1); h = le_img(CO, (a + L / 2) / L * round(L / .03), q, 1.0, 1.0) * kk; d = d + h * .0042; ou = np.where(kk, f.passo(.05, .2, h), ou)
            return d, dict(ouro=ou, azul=k * (1 - ou))
        return f.caixa_alta(L, .108, .05, .003, .0010, r, max_n=1100), f.caixa(L, .108, .05, .003, faces='yYZ')
    a, l = trilho(.876); add('trilho', a, l, [mat(t=(0, .408, .418))], id=3, gaiola=.008); a, l = trilho(.70); add('trilho2', a, l, [mat(rot_y(math.pi / 2), (.518, .408, -.02)), mat(rot_y(-math.pi / 2), (-.518, .408, -.02))], id=3, gaiola=.008)
    # --- under the seat, in front and at the sides: a dark board with a band of dolphins? the wave alone, and its rail
    ON = f.ondas_v(512, 256, 2.0); AN = f.antemio(1024, 256, 4.0, 2)
    def saia(X, Y): H = le_img(AN, X + .44, Y + .055, .176 * 2, .092, True) * (np.abs(Y + .009) < .046); b = np.abs(np.abs(Y) - .064); fr = f.domo(.004 - b, .004); d = H * .009 + fr * .005; return d, dict(marfim=f.passo(.05, .15, H), ouro=f.passo(.1, .4, fr))
    add('saia', f.placa(.944, .15, 820, 140, saia), f.placa(.944, .15, 2, 2), [mat(t=(0, .281, .405))], id=3, gaiola=.012); add('saia2', f.placa(.764, .15, 660, 140, saia), f.placa(.764, .15, 2, 2), [mat(rot_y(math.pi / 2), (.505, .281, -.013)), mat(rot_y(-math.pi / 2), (-.505, .281, -.013))], id=3, gaiola=.012)
    P, C = f.perfil(('p', .016, 0), ('p', .016, .10), ('r', .016, .128, .55, 4), ('p', .016, .17), ('r', .016, .27, .16, 5), ('p', .016, .30), ('r', .016, .335, .5, 3), ('p', .016, .500), h=.0012)
    add('travessa', f.torno(P, 160, lambda U, V, an, y: (np.where((y > .17) & (y < .27), .0010 * np.sin(an * 14), 0), dict(ouro=f.passo(.098, .101, y) * f.passo(.130, .127, y) + f.passo(.299, .302, y) * f.passo(.337, .334, y), marfim=f.passo(.169, .172, y) * f.passo(.272, .269, y)))), f.torno_leve(C, 8), [mat(rot_z(math.pi / 2), (.50, .118, .395)), mat(rot_z(-math.pi / 2), (-.50, .118, .395)), mat(rot_x(math.pi / 2), (.50, .118, -.425)), mat(rot_x(math.pi / 2), (-.50, .118, -.425)), mat(rot_x(-math.pi / 2), (.50, .118, .405)), mat(rot_x(-math.pi / 2), (-.50, .118, .405))], id=1, gaiola=.006, peso=.7)
    # --- the uprights behind, from the floor to the Victories; a vine of ivory on their face
    H0 = 1.90
    def rv(face, a, b):
        z = np.zeros_like(a)
        if face != 'Z' and face not in 'xX': return z, dict(ouro=z, marfim=z)
        y = b + H0 / 2; w_ = .088 if face == 'Z' else .080; bor = w_ / 2 - np.abs(a); fr = f.domo(.0032 - np.abs(bor - .0085), .0032); m = z
        if face == 'Z':
            pas = .150; x0 = .017 * np.sin(y / pas * TAU); st = f.domo(.0034 - np.abs(a - x0) * .8, .0034); fl = z
            for q in (0, 1):
                yc = (np.floor(y / pas - q * .5) + .5 + q * .5) * pas; sg = 1 - 2 * q; cx = -.0125 * sg; e, r = f.espiral(.0185, 1.6, .22, 70, 1); fl = np.maximum(fl, f.risco(a, (y - yc), np.concatenate([[[.012 * sg, -.05]], e * [sg, 1] + [cx * -1 * -1, .004]]), np.concatenate([[.0026], np.linspace(.0032, .0022, 70)]))); d, t_, b_ = f._petala(a / .1, (y - yc) / .1, .008 * sg / .1, -.030 / .1, 1.0 * sg, .25, .11); fl = np.maximum(fl, np.where(d > 0, f.domo(d, .05) * .9, 0))
            m = np.maximum(st, fl) * (bor > .013) * (y > .56) * (y < 1.80); 
        anel = np.zeros_like(a)
        for yy in (.45, .545, 1.815, .06): anel = np.maximum(anel, f.domo(.008 - np.abs(y - yy), .008))
        d = np.maximum(m * .0068, np.maximum(fr * .003 * (y > .56) * (y < 1.80), anel * .006)); ca_ = (bor > .0125) * (y > .56) * (y < 1.80) * (face == 'Z'); d = d - .0014 * ca_ * (m < .02); return d, dict(marfim=ca_ * (1 - f.passo(.06, .2, m)), ouro=np.maximum(np.maximum(f.passo(.06, .2, m), f.passo(.1, .4, fr)) * (y > .56) * (y < 1.80), f.passo(.1, .3, anel)))
    alt = f.caixa_alta(.088, H0, .080, .004, .0013, rv, max_n=1500); lv = f.caixa(.088, H0, .080, .004, faces='xXzZ'); add('montante', alt, lv, [mat(t=(.476, H0 / 2, -.425)), f.ESPELHO @ mat(t=(.476, H0 / 2, -.425))], id=1, gaiola=.009)
    # --- the back's ivory in its frame; behind it, boards
    Hh, ou, az = _encosto(); hw, hh = .84, 1.10; rd = lambda I, X, Y: le_img(I, X + hw / 2, Y + hh / 2, hw, hh, False)
    add('encosto', f.placa(hw, hh, 900, 1180, lambda X, Y: (rd(Hh, X, Y), dict(ouro=rd(ou, X, Y), azul=rd(az, X, Y)))), f.placa(hw, hh, 9, 13, lambda X, Y: rd(nd.gaussian_filter(Hh, 9), X, Y)), [mat(t=(0, 1.11, -.432))], id=4, gaiola=.024, peso=1.25)
    TR = f.tranca(1024, 512, 2.0)
    def cai(X, Y): H = le_img(TR, X, Y + .0165, .10, .033, True) * (np.abs(Y) < .0165); fr = np.maximum(f.domo(.0035 - np.abs(np.abs(Y) - .0215), .0035), 0); return .004 + H * .007 + fr * .006 * 1, dict(ouro=f.passo(.05, .2, fr), marfim=f.passo(.1, .2, H))
    add('friso', f.placa(.864, .052, 900, 60, cai), f.placa(.864, .052, 2, 2, lambda X, Y: .007 + 0 * X, borda=.02), [mat(t=(0, .562, -.420)), mat(t=(0, 1.672, -.420))], id=3, gaiola=.014)
    def tras(X, Y): g = np.abs(((X + .432) / .108 + .5) % 1 - .5) * .108; q = np.abs(np.abs(Y) - .52); return -.004 * np.exp(-(g / .0022) ** 2) + .008 * f.passo(.032, .028, q), dict(ouro=f.passo(.006, .004, np.hypot(((X + .432) / .108 % 1 - .5) * .108, q)))
    add('tabua', f.placa(.866, 1.19, 420, 560, tras), f.placa(.866, 1.19, 2, 2), [mat(rot_y(math.pi), (0, 1.130, -.452))], id=1, gaiola=.012, peso=.42); add('ripa', f.placa(.90, .08, 60, 8), f.placa(.90, .08, 2, 2), [mat(t=(0, 1.690, -.431))], id=3, gaiola=.004, peso=.4)
    # --- the crest: a cornice of eggs, a row of beads, the great palmette
    OV = f.ovos(512, 512, .8); sec = np.array([(.0, -.040), (.018, -.040), (.018, -.030), (.024, -.022), (.034, -.006), (.050, .010), (.050, .014), (.058, .016), (.058, .032), (.0, .032)])
    ds = [np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / .0009)))[:-1] for a, b in zip(sec[:-1], sec[1:])]; S_ = np.concatenate([*ds, sec[-1:]])
    def corni(L, nx):
        x = np.linspace(-L / 2, L / 2, nx); X, J = np.meshgrid(x, np.arange(len(S_)), indexing='ij'); z, y = S_[J, 0], S_[J, 1]; n = f.nrm(np.stack([np.gradient(S_[:, 1]), -np.gradient(S_[:, 0])], 1)); k = (y > -.029) & (y < .0095) & (z > .017); H = le_img(OV, (X + L / 2) / L * round(L / .042), np.clip((y + .029) / .0385, 0, 1), 1.0, 1.0) * k; k2 = (y < -.0302) & (z > .0175); h2 = le_img(CO, (X + L / 2) / L * round(L / .024), np.clip((y + .040) / .0098, 0, 1), 1.0, 1.0) * k2; d = H * .0075 + h2 * .003; return f.grade(np.stack([X, y + n[J, 1] * d, z + n[J, 0] * d], -1), A=dict(ouro=np.maximum(np.where(k, f.passo(.08, .2, H), 0), np.maximum(k2, y > .0155)).astype(float).ravel(), azul=(k * f.passo(.2, .08, H)).ravel()))
    alt = corni(1.056, 1120); y = sec; lv = np.stack([np.stack([np.full(len(y), x), y[:, 1], y[:, 0]], 1) for x in (-.528, .528)]); g = f.grade(lv, uv=np.stack([np.broadcast_to(np.array([[0], [1.056]]), (2, len(y))), np.broadcast_to(np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(y, axis=0), axis=1))]), (2, len(y)))], -1)); c0 = f.Malha(np.stack([np.zeros(len(y)), y[:, 1], y[:, 0]], 1), np.stack([np.zeros(len(y) - 2, int), np.arange(1, len(y) - 1), np.arange(2, len(y))], 1), uv=y[:, ::-1] * [1, 1] + [.1, .3])
    if (g.normais()[:, 2]).mean() < 0: g.F = g.F[:, ::-1]; alt.F = alt.F[:, ::-1]
    sg = 1 if c0.normais()[0, 0] > 0 else -1; pt = [f.Malha(c0.V + [.528, 0, 0], c0.F[:, ::sg], uv=c0.uv), f.Malha(c0.V - [.528, 0, 0], c0.F[:, ::-sg], uv=c0.uv + [.15, 0])]; lf = f.fecha_normais(f.junta(g, *pt), 35); tampa = [f.Malha(q.V, q.F) for q in pt]; add('cornija', f.junta(alt, *tampa), lf, [mat(t=(0, 1.745, -.418))], id=3, gaiola=.007)
    add('topo', f.caixa_alta(1.056, .034, .046, .003, .004), f.caixa(1.056, .034, .046, .003, faces='xXyYz'), [mat(t=(0, 1.761, -.440))], id=3, gaiola=.006, peso=.45)
    Ha, Da = acroterio(); al, lv = f.recorte(Ha * .017, Da, .66, .56, .024, quinas=170, miolo=18, passo_=.0014); al.marca(ouro=1); add('acroterio', al, f.fecha_normais(lv, 45), [mat(t=(0, 1.774, -.425))], id=5, gaiola=.016, angulo=70); add('soco', f.caixa_alta(.63, .030, .034, .004, .0012, None, max_n=700), f.caixa(.63, .030, .034, .004), [mat(t=(0, 1.788, -.425))], id=5, gaiola=.006)
    # --- the caps of the uprights, the Victories on them
    P, _ = f.perfil(('p', .050, 0), ('r', .050, .010, .5), ('p', .046, .011), ('r', .066, .036, .2), ('p', .066, .050), h=.001)
    add('capitel', f.caixa_alta(.112, .05, .104, .006, .0016, lambda fa, a, b: (np.where(np.abs(b) < .014, .004 * np.abs(np.sin(a / .0075 * math.pi / 2)), 0) if fa in 'xXzZ' else 0 * a, dict(ouro=np.ones_like(a)))), f.caixa(.112, .05, .104, .006, faces='xXYyzZ'), [mat(t=(.476, 1.925, -.425)), f.ESPELHO @ mat(t=(.476, 1.925, -.425))], id=5, gaiola=.009)
    print('  corpo do trono: %.0f s' % (time.time() - t0)); s0 = .90; v = vitoria(); K = np.diag([s0, s0, s0, 1.0]); cara = lambda y0, y1, z0: (lambda V: np.where((V[:, 1] > y0) & (V[:, 1] < y1) & (V[:, 2] > z0), .12, 1))
    onde = [mat(rot_y(-.12), (.476, 1.962, -.418)), f.ESPELHO @ mat(rot_y(-.12), (.476, 1.962, -.418))]; c = v['corpo'].move(K); add('vitoria', c, f.leve_de(c, 1560, .0026), onde, id=6, gaiola=.008, peso=1.35); c = v['cabeca'].move(K); add('vit-cabeca', c, f.leve_de(c, 600, .0011, peso=cara(.27, .345, .010)), onde, id=6, gaiola=.004, peso=2.7)
    al, lv = v['asa']; add('vit-asa', al.move(K), lv.move(K), [M @ E_ for M in onde for E_ in esp], id=6, gaiola=.016, peso=1.15)
    s0 = .84; e = esfinge(); K = np.diag([s0, s0, s0, 1.0]); onde = [mat(t=(.503, .466, .372)), f.ESPELHO @ mat(t=(.503, .466, .372))]; c = e['corpo'].move(K); add('esfinge', c, f.leve_de(c, 1250, .0024), onde, id=6, gaiola=.007, peso=1.25); c = e['cabeca'].move(K); add('esf-cabeca', c, f.leve_de(c, 900, .0014, peso=cara(.175, .25, .02)), onde, id=6, gaiola=.005, peso=2.3)
    al, lv = e['asa']; add('esf-asa', al.move(K), lv.move(K), [M @ E_ for M in onde for E_ in esp], id=6, gaiola=.016, peso=1.15); al, lv = e['cauda']; add('esf-cauda', al.move(K), lv.move(K), onde, id=6, gaiola=.004)
    # --- the arms: a dark board from the back, an ivory strip nailed on top, a gold fillet along each side, its end rolled in a scroll whose
    # face shows the whole spiral; it rests on the sphinx's crown by a small capital, her face free under it
    yb, zv, Rv, eb = .8225, .462, .0500, .0165; yv = yb + eb - Rv; lin = f.suave([(0, yb, -.392), (0, yb, -.10), (0, yb, .20), (0, yb, zv)], 60); linha = f.reparte(lin, 320); q = np.array([(eb, -.034), (eb, .034), (.0110, .0385), (-.0110, .0385), (-eb, .034), (-eb, -.034), (-.0110, -.0385), (.0110, -.0385)])[::-1]; qd = np.concatenate([np.linspace(a, b, 34)[:-1] for a, b in zip(q, np.roll(q, -1, 0))]); m = f.varre(qd, linha, up=(0, 1, 0), tampas=False)
    ns = len(qd); n_, b_ = m.V[:, 1] - yb, m.V[:, 0]; topo = n_ > eb - .0004; lat = np.abs(b_) > .033; pr = np.hypot(((m.V[:, 2] / .055 + .25) % 1 - .5) * .055, np.abs(b_) - .0245); prego = np.where(topo & (m.V[:, 2] < zv - .02), np.sqrt(np.clip(1 - (pr / .0062) ** 2, 0, 1)), 0); fil = f.domo(.0030 - np.abs(n_), .0030) * lat; tira_ = topo & (np.abs(b_) < .017); m = m.desloca(prego * .0042 + fil * .0030 + tira_ * .0016); m.marca(ouro=np.maximum(prego > .05, f.passo(.1, .4, fil)), marfim=tira_)
    lv = f.varre(q, f.reparte(lin, 4), up=(0, 1, 0), tampas=False); lv = f.fecha_normais(f.Malha(lv.V, lv.tri(), uv=lv.uv), 32); add('braco', m, lv, [mat(t=(.503, 0, 0)), f.ESPELHO @ mat(t=(.503, 0, 0))], id=8, gaiola=.008)
    e_, r_ = f.espiral(Rv - .0045, 2.35, .20, 420, 1); wv = .0425; na, nr = 720, 190; an = np.linspace(0, TAU, na, endpoint=False); rr = np.linspace(.0002, Rv, nr); An, Rr = np.meshgrid(an, rr, indexing='ij'); fo = f.risco(Rr * np.sin(An), Rr * np.cos(An), e_, np.interp(r_, [.009, Rv], [.0014, .0036])); bo = f.domo(Rr - Rv + .0032, .0032) * 0 + f.domo(.0098 - Rr, .0098); H = np.maximum(fo * .0042, bo * .0066) - .0022 * (1 - np.maximum(fo > .02, Rr < .0098)); rel_ = f.passo(.05, .25, fo); marf = (Rr < .0098) & (Rr > .0042); our = np.maximum(rel_ * (Rr >= .0098), Rr <= .0042)
    face = lambda s_: f.grade(np.stack([s_ * (wv + H * f.passo(Rv, Rv - .002, Rr)), yv + Rr * np.cos(An), zv + Rr * np.sin(An)], -1), fecha_u=True, vira=s_ < 0, A=dict(ouro=our.astype(float).ravel(), marfim=marf.astype(float).ravel()))
    xs = np.linspace(-wv, wv, 90); X_, A_ = np.meshgrid(xs, an, indexing='ij'); ar_ = (Rv * 1.0) + .0016 * (np.abs(X_) < .017) + .0024 * f.domo(.0028 - np.abs(np.abs(X_) - .0375), .0028); aro = f.grade(np.stack([X_, yv + ar_ * np.cos(A_), zv + ar_ * np.sin(A_)], -1), fecha_v=True, A=dict(marfim=(np.abs(X_) < .017).astype(float).ravel(), ouro=f.passo(.0012, .0004, np.abs(np.abs(X_) - .0375) - .0018).ravel()))
    fora = lambda q, c: (q if (q.normais() * (q.V - c)).sum() > 0 else f.Malha(q.V, q.F[:, ::-1], q.A, q.uv)); cv = v3(0, yv, zv); alta = f.junta(*[fora(face(k), cv) for k in (1, -1)], fora(aro, cv)); al = np.linspace(0, TAU, 25); ls = []
    for k in (1, -1): V = np.concatenate([[[k * (wv + .0015), yv, zv]], np.stack([np.full(24, k * wv), yv + Rv * np.cos(al[:24]), zv + Rv * np.sin(al[:24])], 1)]); F = np.stack([np.zeros(24, int), 1 + np.arange(24), 1 + (np.arange(24) + 1) % 24], 1); ls.append(fora(f.Malha(V, F, uv=np.stack([V[:, 2] - zv + k * .2, V[:, 1]], 1)), cv))
    G = np.stack([np.stack([np.full(25, x), yv + Rv * np.cos(al), zv + Rv * np.sin(al)], 1) for x in (-wv, wv)]); ls.append(fora(f.grade(G, uv=np.stack(np.meshgrid([0, 2 * wv], al * Rv + 1, indexing='ij'), -1)), cv)); lv = f.fecha_normais(f.junta(*[f.Malha(q_.V, q_.tri(), uv=q_.uv) for q_ in ls]), 40); add('voluta', alta, lv, [mat(t=(.503, 0, 0)), f.ESPELHO @ mat(t=(.503, 0, 0))], id=8, gaiola=.007, peso=1.3)
    y0, y1 = .466 + .337 * .84 - .004, yb - eb + .001; hc = y1 - y0; P, C = f.perfil(('p', .020, 0), ('p', .020, hc * .10), ('r', .020, hc * .28, .5, 3), ('p', .018, hc * .30), ('c', .034, hc * .72, .12, 4), ('p', .036, hc * .74), ('p', .036, hc), h=.0006); LF = f.folhas_agua(256, 256, .7)
    def rk(U, V, an_, y): k = (y > hc * .31) & (y < hc * .71); H = le_img(LF, an_ / TAU * 10, 1 - np.clip((y - hc * .31) / (hc * .40), 0, 1), 1.0, 1.0) * k; return H * .0036, dict(ouro=np.where(k, f.passo(.1, .25, H), 1), marfim=k * (1 - f.passo(.1, .25, H)))
    add('coxim-braco', f.torno(P, 300, rk), f.torno_leve(C, 10), [mat(t=(.503, y0, .372)), mat(t=(-.503, y0, .372))], id=5, gaiola=.005)
    # --- the cushion: wool, its corners drawn in, a gold band across, a cord round its seam
    def alm(P): x, y, z = P.T; X, Z = np.abs(x) / .452, np.abs(z) / .372; qn = (X ** 7 + Z ** 7) ** (1 / 7); br = np.clip(1 - qn, 0, 1); hh_ = .046 * np.clip(1 - np.clip(qn, 0, 1.2) ** 5, 0, 1) ** .55 - .007 * np.exp(-((x / .24) ** 2 + (z / .20) ** 2)); ru = .0022 * np.sin(np.arctan2(z, x) * 34 + 2 * np.sin(np.arctan2(z, x) * 9)) * f.passo(.55, .95, qn); return np.maximum((qn - 1) * .372, np.abs(y) - hh_ - ru) * .6
    co = f.barro([u(f.Custom(alm, ((-.47, -.06, -.39), (.47, .06, .39))))], .0036, it=1); an = np.linspace(0, TAU, 300, endpoint=False); cs, sn = np.cos(an), np.sin(an); r7 = (np.abs(cs) ** 7 + np.abs(sn) ** 7) ** (-1 / 7); L0 = np.stack([.450 * r7 * cs, 0 * an, .370 * r7 * sn], 1); V = co.V; co.marca(ouro=np.maximum(f.passo(.0165, .0145, np.abs(np.abs(V[:, 0]) - .300)), 0)); cd = f.varre(f.redonda(14, .0072), L0, fecha=True, up=(0, 1, 0), relevo=lambda U, V_: .0016 * np.sin((U / .012 + V_ / .0072) * 2)).marca(ouro=1); bo = []
    for sx in (1, -1):
        c1 = v3(sx * .425, .0, .352); bo += [f.torno(f.perfil(('p', .001, .0), ('r', .001, .022, .6), ('p', .001, .023), h=.001)[0], 60).marca(ouro=1).t(*(c1 + [0, -.012, .018])), f.torno(f.perfil(('p', .017, -.052), ('p', .0125, -.02), ('p', .006, 0), h=.001)[0], 90, lambda U, V_, a_, y: .0018 * np.sin(a_ * 14)).marca(ouro=1).t(*(c1 + [0, -.010, .018]))]
    cima, corda = coxim_leve(.904, .744, lambda x, z, q: .046 * np.clip(1 - np.clip(q, 0, 1.2) ** 5, 0, 1) ** .55 - .007 * np.exp(-((x / .24) ** 2 + (z / .20) ** 2)), 7, .0080)
    add('almofada', co, cima, [mat(t=(0, .492, -.010))], id=7, gaiola=.016, peso=.75); add('cordao', cd, corda, [mat(t=(0, .492, -.010))], id=7, gaiola=.011, peso=.9)
    lvb = f.junta(*[f.torno_leve(np.array([[.017, -.052], [.0125, -.02], [.0125, .0], [.001, .022]]), 8).t(sx * .425, -.010, .370) for sx in (1, -1)]); add('borla', f.junta(*bo), lvb, [mat(t=(0, .492, -.010))], id=7, gaiola=.008)
    add('assento', f.caixa_alta(.985, .02, .80, .002, .02), f.caixa(.985, .02, .80, .0, faces='Yy'), [mat(t=(0, .447, -.01))], id=3, gaiola=.006, peso=.2)
    dens = f.empacota(p, tam, 6); print('  densidade %.0f pontos/m, %d tri, %.0f s' % (dens, sum(len(q.leve.tri()) * len(q.vezes) for q in p), time.time() - t0), {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}, flush=True); m = f.grava(p, tam, ('ouro', 'marfim', 'azul', 'olho', 'labio'), ao_longe=.35, ao_perto=.02); return p, m, dens


@feito
def trono(tam=2048):
    p, m, dens = assado('trono', lambda: _trono(tam)); T = t.Tela(m, dens); P = T.P; ids = T.ids
    # the wood's grain along each piece: up the uprights, along the rails
    for k, e in ((None, (0, 1, 0)), (3, (1, 0, 0)), (8, (0, 0, 1))): T.poe(t.madeira(T, e, '#74431f', '#28130a', rug=.36), 1.0 if k is None else T.id(k))
    ou, mf, az = T['ouro'], T['marfim'], T['azul']; iv = T.id(4, 6); pn = T.id(7); T.poe(t.pano(T, '#7c2417'), pn); T.poe(t.marfim(T), np.maximum(iv, mf)); T.poe(t.tinta_terra(T, '#173a6b', .42, .08, '#0c1a30', brilho=.05), T.sob(az, ou)); T.suja('#2a1a0e', .6, .12, np.where(ou > .5, .25, 1) * (1 - .5 * iv)); T.gasta(.35, 1.2); T.poe(t.ouro(T, rug=.27, falha=.03), np.maximum(ou, T.id(5)) ); T.poe((t.lin('#2a1408') * np.ones_like(P), .35, 0.0, 0.0), T['olho'] * iv); T.poe((t.lin('#a4452c') * np.ones_like(P), .45, 0.0, 0.0), T['labio'] * iv * .75); tex = T.fim(ao=.92)
    guarda('trono', dict(trono=dict(t=tex)), {'trono': dict(lods=f.lods(p), anc=ANC_TRONO)})
ANC_TRONO = dict(assento=(0, .5, .05))


# ------------------------------ the lion ------------------------------
LEAO = mat(rot_x(.02), (0, 1.165, .262), 1.16)  # (the lion's head: its own frame, eyes level, in the beast's)


def _leao(h=.0045):
    """The great cat at rest, sitting up, its forelegs straight, watching: 1.46 tall over its pedestal's top (y 0), facing +Z. → (body, mane locks)."""
    dois = (1, -1); P = []; T = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
    # the trunk: a deep chest, a drawn belly, the back falling to the haunches
    P += [E((0, .70, .10), (.205, .270, .200), 0, rot_x(.35)), E((0, .53, -.14), (.185, .225, .250), .10, rot_x(.62)), E((0, .37, -.38), (.200, .235, .245), .10), E((0, .80, .02), (.150, .180, .165), .08), T([(0, .93, -.02), (0, .76, -.20), (0, .56, -.42), (0, .36, -.60)], [.075, .070, .075, .08], .07)]
    for s_ in dois:
        # haunch, knee, hock, the long foot
        P += [E((.205 * s_, .300, -.445), (.112, .235, .175), .085, rot_x(-.12)), E((.232 * s_, .345, -.265), (.104, .245, .165), .034, rot_x(-.48)), E((.258 * s_, .215, -.130), (.084, .125, .115), .035), T([(.235 * s_, .15, -.50), (.262 * s_, .070, -.36), (.268 * s_, .056, -.10)], [.075, .056, .052], .03), E((.270 * s_, .052, -.015), (.076, .052, .105), .03)]
        # shoulder, foreleg: the elbow behind, the long tendons, the broad paw
        P += [E((.180 * s_, .700, .115), (.095, .225, .150), .045, rot_x(.10)), E((.186 * s_, .500, .050), (.070, .110, .090), .05), T([(.180 * s_, .60, .125), (.183 * s_, .42, .150), (.182 * s_, .24, .175), (.180 * s_, .130, .190)], [.090, .078, .058, .056], .045), E((.180 * s_, .150, .190), (.062, .055, .062), .025), E((.180 * s_, .062, .240), (.082, .062, .110), .035)]
        P += [T([(.215 * s_, .52, .19), (.225 * s_, .34, .19), (.205 * s_, .19, .205)], [.022, .020, .012], .02), T([(.150 * s_, .50, .225), (.155 * s_, .34, .225), (.165 * s_, .19, .235)], [.022, .019, .012], .02)]
        for cx, cz, y, e in ((.180, .315, .044, 1.0), (.270, .070, .040, .92)):
            for k in (-1.5, -.5, .5, 1.5):
                x = cx + k * .041 * e; z = cz + (.026 if abs(k) < 1 else 0); P += [E((x * s_, y + .008, z), (.0255 * e, .043 * e, .060 * e), .010), E((x * s_, y - .010, z + .038), (.0225 * e, .030 * e, .034 * e), .008), u(f.RoundCone(v3(x * s_, y - .004, z + .066), v3(x * s_, y - .034, z + .086), .0095, .0035), .004)]
            for k in (-1, 0, 1): x = cx + k * .041 * e; P += [tira(f.Tubo([(x * s_, y + .062, cz - .025), (x * s_, y + .030, cz + .050), (x * s_, y - .036, cz + .070)], .0050), .010)]
    P += [T([(0, .11, -.66), (.16, .075, -.74), (.34, .056, -.66), (.392, .050, -.44), (.388, .048, -.22), (.376, .050, -.12)], [.056, .044, .036, .030, .026, .026], .05)]  # (the tail, laid round its right side)
    # the head
    L_ = lambda a_, b_, ra, rb, k: u(f.RoundCone(v3(*a_), v3(*b_), ra, rb), k); H = [E((0, .015, -.02), (.124, .122, .155), 0), L_((0, -.104, .06), (0, -.104, .212), .066, .048, .03), E((0, -.116, .234), (.039, .032, .032), .016)]
    for s_ in dois:
        H += [L_((.034 * s_, .112, .020), (.030 * s_, .090, .118), .060, .040, .03), L_((.030 * s_, -.035, .090), (.028 * s_, -.046, .212), .072, .055, .03), L_((.021 * s_, .042, .130), (.026 * s_, -.002, .254), .034, .0315, .016), E((.088 * s_, -.034, .055), (.050, .072, .088), .04), T([(.050 * s_, .000, .172), (.096 * s_, .006, .118), (.124 * s_, .004, .040)], [.014, .021, .024], .03)]
        H += [E((.047 * s_, -.062, .246), (.053, .043, .050), .013), E((.024 * s_, -.004, .268), (.021, .019, .021), .006), T([(.018 * s_, .066, .160), (.054 * s_, .088, .146), (.086 * s_, .068, .106), (.100 * s_, .040, .058)], [.018, .0270, .0205, .009], .018), tira(f.Ellipsoid(v3(.064 * s_, .046, .166), (.028, .015, .028)), .012)]
        c = v3(.0615 * s_, .043, .128); r = .0262; no = lambda dx, dy, e=0.0: c + f.nrm(np.array([dx * s_, dy, math.sqrt(max(2e-5, r * r - dx * dx - dy * dy))])) * (r + e)
        H += [u(f.Sphere(c, r), .002), T([no(-.0215, -.0070), no(-.0100, .0065), no(.0050, .0105), no(.0150, .0070), no(.0235, -.0010)], [.0030, .0052, .0058, .0052, .0036], .003), T([no(-.0215, -.0075), no(-.0080, -.0118), no(.0080, -.0112), no(.0235, -.0015)], [.0026, .0036, .0036, .0030], .003), tira(f.Tubo([no(-.0215, -.0075, .001), no(-.0215, -.0075) + [-.012 * s_, -.016, .012]], [.0036, .0015]), .008), tira(f.Sphere(no(0, .0005, .0030), .0072), .001), T([no(-.004, -.019, .001), no(.014, -.017, .001), no(.027, -.007, -.001)], [.002, .0035, .002], .006)]
        H += [tira(f.Tubo([(.016 * s_, -.009, .301), (.031 * s_, -.005, .297), (.046 * s_, .003, .279)], [.0050, .0088, .0045]), .003)]
        for k in range(2): H += [tira(f.Tubo([(.030 * s_, .030 - k * .020, .197 + k * .022), (.040 * s_, .012 - k * .018, .188 + k * .022)], [.0035, .0015]), .009)]
    H += [E((0, .000, .278), (.044, .0215, .020), .006), E((0, -.022, .284), (.020, .016, .012), .006), tira(f.Tubo([(0, -.036, .289), (0, -.082, .284)], .0036), .004)]
    H0 = [q for q in H if q.op == 'u']; ri = []
    for s_ in dois:
        ri.append(tira(f.Tubo(f.na_pele(H0, [(x * s_, y, z) for x, y, z in ((0, -.088, .28), (.024, -.099, .272), (.047, -.103, .252), (.069, -.099, .220), (.086, -.089, .182), (.098, -.073, .148))]), [.0066, .0090, .0104, .0108, .0088, .0030]), .004))
        for k in range(3): ri.append(tira(f.Tubo(f.na_pele(H0, [((.030 + .005 * k) * s_, -.052 - .0125 * k, .29), (.050 * s_, -.053 - .013 * k, .278), (.072 * s_, -.051 - .013 * k, .250)], .0006), [.0012, .0026, .0010]), .004))
    H += ri
    M = LEAO; P += [E((0, .98, .11), (.150, .200, .165), .08)]; corpo = f.barro(P, h, it=2, pad=.03); cab = f.barro(H, h * .62, it=2); q = np.maximum(cab.V[:, 2] - .14, 0); cab.V = np.stack([cab.V[:, 0] * (1 + .16 * f.passo(.13, .24, cab.V[:, 2])), cab.V[:, 1] * (1 + .06 * f.passo(.13, .24, cab.V[:, 2])), cab.V[:, 2] - .34 * q * q / (q + .025)], 1); cab.N = None; cab = cab.move(M); Or = []  # (a cat's muzzle, short and broad)
    # (under the skin: the ribs of the flank, the strings of the forelegs, the folds where the thigh presses the belly and where the elbow bends)
    V = corpo.V; ax, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; Nc = corpo.normais(); fl = np.exp(-(((y - .60) / .17) ** 4 + ((z + .14) / .17) ** 4)) * f.passo(.10, .15, ax) * f.passo(.2, .6, np.abs(Nc[:, 0])); q = (z + .42 * (y - .6) - .5 * (y - .6) ** 2) / .062; ri_ = np.abs(np.cos(q * math.pi)) ** 1.6
    do = lambda c, n_, w_, am, li: sum(-am * np.exp(-((np.interp(y, np.array(c)[::-1, 0] if c[0][0] > c[-1][0] else np.array(c)[:, 0], np.array(c)[::-1, 1] if c[0][0] > c[-1][0] else np.array(c)[:, 1]) + k * w_ * 3.2 - z) / w_) ** 2) for k in range(n_)) * li  # (n folds side by side along a line z(y))
    d = fl * (ri_ - .45) * .0050; d = d + do([(.58, -.20), (.44, -.095), (.32, -.02)], 2, .0085, .0050, f.passo(.30, .36, y) * f.passo(.60, .52, y) * (ax > .10) * (ax < .30)); d = d + do([(.62, -.005), (.46, -.012)], 2, .0095, .0030, f.passo(.45, .49, y) * f.passo(.63, .58, y) * (ax > .12))
    d = d + .0032 * np.sin(y * 210 + 9 * ax) * np.exp(-(((y - .205) / .030) ** 2)) * f.passo(.10, .05, z) * (ax > .15) * 0 + .0016 * np.sin(y * 330) * np.exp(-((y - .175) / .022) ** 2) * (z > .1); perna_ = f.passo(.16, .24, y) * f.passo(.54, .44, y) * (z > .10) * (z < .30); an_ = np.arctan2(ax - .182, z - (.150 + (.42 - y) * .14)); d = d + perna_ * .0052 * np.abs(np.cos(an_ * 2.5 + .3)) ** 3 - perna_ * .0015
    veia = np.interp(y, [.20, .30, .40, .52], [.205, .192, .210, .196]); d = d + .0032 * np.exp(-((ax - veia) / .0050) ** 2) * perna_ * (Nc[:, 2] > .2); corpo = corpo.desloca(nd.gaussian_filter1d(d, 0) if False else d)
    for s_ in dois: Or += [E((.150 * s_, .165, -.012), (.047, .052, .030), 0, rot_z(-.50 * s_) @ rot_y(.45 * s_)), tira(f.Ellipsoid(v3(.150 * s_, .162, .020), (.029, .035, .028), rot_z(-.50 * s_) @ rot_y(.45 * s_)), .010)]
    orelhas = f.barro(Or, h * .8, it=2).move(M)
    # the mane, in layers from below: a cape of long locks over the withers, the shoulders and the chest, its points breaking on the skin; a ruff
    # over it; short locks close round the face. It falls from the brow back over the nape, from the cheeks out and down
    J = [E((0, 1.180, .150), (.268, .285, .195), 0), E((0, 1.000, .110), (.272, .270, .235), .06), E((0, .790, .180), (.232, .235, .172), .08), E((0, .930, -.050), (.205, .215, .175), .08), u(f.RoundCone(v3(0, .840, -.090), v3(0, .665, -.275), .160, .095), .07), E((0, 1.300, .215), (.180, .140, .165), .06), tira(f.Ellipsoid(v3(0, 1.172, .432), (.146, .152, .205)), .04)]; base = f.barro(J, .010, it=1); cara = v3(0, 1.165, .33); ro = lambda V: np.hypot(V[:, 0] / .150, (V[:, 1] - 1.165) / .164)
    def onde(V): return ((ro(V) > .93) | (V[:, 2] < .235)) & (V[:, 1] > .585) & ~((V[:, 1] < .72) & (V[:, 2] < .15) & (V[:, 2] > -.12))
    def rumo(V): q = V - cara; w_ = f.passo(.30, .10, V[:, 2])[:, None]; frente = f.nrm(q * [1, 1, 0]) + v3(0, -.45, -.10); tras = np.stack([V[:, 0] * 2.0, -.80 - 0 * V[:, 0], -.75 + 0 * V[:, 0]], 1); al_ = f.passo(.04, .20, q[:, 1])[:, None]; return frente * (1 - w_) + tras * w_ + v3(0, .1, -.6) * al_ + np.stack([np.sin(V[:, 1] * 31 + V[:, 2] * 17) * .30, 0 * V[:, 0], np.sin(V[:, 0] * 23 + V[:, 1] * 19) * .15], 1)
    lo_ = lambda V: f.passo(.18, .42, np.linalg.norm(V - cara, axis=1)); ls = f.juba(base, lambda V: onde(V) & ((V[:, 1] < 1.02) | (V[:, 2] < .02)), rumo, .058, lambda V: .22 + .05 * lo_(V), .086, .040, semente=5, ponta=.75, onda=.20)
    ls += f.juba(f.Malha(base.V + base.normais() * .012, base.F), onde, rumo, lambda V: .038 + .022 * lo_(V), lambda V: .130 + .075 * lo_(V), lambda V: .056 + .022 * lo_(V), lambda V: .024 + .012 * lo_(V), semente=8, ponta=.55); ls += f.juba(f.Malha(base.V + base.normais() * .020, base.F), lambda V: onde(V) & (ro(V) < 1.42) & (V[:, 2] > .12), rumo, .030, .115, .040, .021, semente=11, ponta=.45)
    tufo = f.barro([u(f.RoundCone(v3(.374, .052, -.110), v3(.360, .058, .000), .030, .044), 0), u(f.RoundCone(v3(.360, .058, .000), v3(.352, .040, .085), .044, .014), .02)], .008, it=1); ls += f.juba(tufo, lambda V: V[:, 2] < .05, lambda V: np.broadcast_to(v3(-.08, 0, 1), V.shape), .022, .125, .034, .014, semente=2, ponta=.5)
    return corpo, f.junta(cab, orelhas), base, ls


def _pedestal(w, d, h):
    """A moulded block of marble, .9 × 1.8: its foot and its crown running round, a wave cut on red between them — a length that repeats, two
    corners, the top. → [(name, high, light, places, weight)]."""
    assert (w, d) == (.90, 1.80); pr = [('p', 0, 0), ('p', 0, .055), ('p', -.006, .058), ('r', -.006, .090, .5, 3), ('p', -.010, .092), ('c', -.034, .128, .1, 3), ('p', -.034, .133), ('p', -.040, .136), ('p', -.040, h - .100), ('p', -.034, h - .097), ('p', -.034, h - .090), ('r', -.006, h - .050, .15, 4), ('p', -.004, h - .046), ('p', 0, h - .043), ('p', 0, h)]; ON = f.ondas_v(512, 256, 2.0); FO = f.folhas_agua(256, 256, .7)
    def rel(fase):
        def g(x, L, y, r):
            X = x - L / 2 + (fase if abs(L - .27) < .01 else 0); k = (y > .165) & (y < h - .125); H = le_img(ON, X, np.clip((y - .165) / (h - .29), 0, 1), .18, 1.0) * k; de = np.where(k, H * .013 - .005, 0); ve = np.where(k, f.passo(.25, .08, H), 0); fi = np.maximum(f.domo(.0045 - np.abs(y - .158), .0045), f.domo(.0045 - np.abs(y - h + .118), .0045)); de = de + fi * .0045; k = (y > h - .0895) & (y < h - .0505); H = le_img(FO, X, np.clip((y - h + .0895) / .039, 0, 1), .045, 1.0) * k; return de + H * .008, dict(verm=np.where(k, f.passo(.2, .08, H), ve), ouro=f.passo(.1, .4, fi))
        return g
    T = lambda x, z, a_=0.0: mat(rot_y(a_), (x, 0, z)); q = math.pi / 2; k = dict(h=.0022, tol=.012); me = volta(.36, .36, pr, (0,), rel(0), retas={(0, 0), (0, 1)}, **k); c1 = volta(.27, .18, pr, (0, 3), rel(0), retas={(0, 1), (3, 0)}, **k); c2 = volta(.27, .18, pr, (0, 1), rel(.09), retas={(0, 0), (1, 1)}, **k)
    tp = f.placa(w, d, 150, 300).r(rot_x(-q)).t(0, h, 0); tl = f.placa(w, d, 2, 2).r(rot_x(-q)).t(0, h, 0)
    return [('ped-meio', *me, [T(0, d / 2 - .18), T(0, .18 - d / 2, math.pi)] + [T(s_ * (w / 2 - .18), z, s_ * q) for s_ in (1, -1) for z in (-.54, -.18, .18, .54)], .85), ('ped-canto', *c1, [T(w / 2 - .135, d / 2 - .09), T(.135 - w / 2, .09 - d / 2, math.pi)], .85), ('ped-canto2', *c2, [T(.135 - w / 2, d / 2 - .09), T(w / 2 - .135, .09 - d / 2, math.pi)], .85), ('ped-topo', tp, tl, None, .30)]


def _estatua(tam):
    c, k, b, ls = _leao(.0036); hp = .40; juba_ = f.junta(b, *ls).marca(ouro=.0, juba=1); bicho = f.junta(c.marca(juba=0), k.marca(juba=0), juba_).t(0, hp - .002, .02)
    lv = f.leve_de(bicho, 11200, .0070, angulo=64, peso=lambda V: np.where((V[:, 1] > hp + 1.0) & (V[:, 2] > .28), .22, np.where((V[:, 1] < hp + .115) & (V[:, 2] > -.12), .34, np.where(V[:, 1] > hp + .62, .55, 1.0))))
    k = f.ilhas(lv.uv, lv.tri()); co = np.array([np.bincount(k, lv.V[:, j]) for j in range(3)]) / np.maximum(np.bincount(k), 1); face = (co[1] > hp + 1.03) & (co[1] < hp + 1.33) & (co[2] > .33) & (np.abs(co[0]) < .15); lv.uv = lv.uv * np.where(face, 1.7, 1.0)[k][:, None]  # (the face, where the eye rests: its picture finer)
    p = [Peca('leao', bicho, lv, id=1, gaiola=.022)]
    for n, a_, l_, M_, pe_ in _pedestal(.90, 1.80, hp):
        q = Peca(n, a_, l_, M_, id=2, gaiola=.016, peso=pe_); p.append(q)
        if getattr(l_, 'longe', None) is not None: q.de_longe(l_.longe)
    dens = f.empacota(p, tam, 6); print('  densidade %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) * len(q.vezes) for q in p)), flush=True); return p, f.grava(p, tam, ('juba', 'ouro', 'verm'), ao_longe=.6, ao_perto=.04), dens


@feito
def leao(tam=1024):
    p, m, dens = assado('leao', lambda: _estatua(tam)); T = t.Tela(m, dens); ju = T['juba']; ou, ve = T['ouro'], T['verm']; T.poe(t.marmore(T, MARMORE, '#978b7c', .8, .45 * T.id(1) + .06, .30, .6)); T.poe(t.tinta_terra(T, VERM, .62, .16, MARMORE), T.sob(ve, ou)); T.suja('#3a2c1c', .95, .15); T.gasta(.45, 1.12)
    # (the coat a breath of honey over the marble; the mane gilded over a red-ochre ground, which shows deep between the locks and where hands rubbed it; the eyes painted)
    k = f.passo(.35, .8, ju) * T.id(1); co = T.id(1) * (1 - k); T.cor = T.cor * (1 + co[..., None] * (np.array([1.02, .93, .78], np.float32) - 1) * (.55 + .6 * t.ruido(T.P, .25, 17, 3)[..., None])); T.poe(t.tinta_terra(T, '#c39a62', .58, .18, '#8a5a2c'), k * .62); gi = (1 - f.passo(.16, .46, T.fundo)) * k * (.35 + .65 * f.passo(.34, .46, t.ruido(T.P, .035, 23, 3))); T.poe(t.ouro(T, rug=.42, falha=.05, fundo='#7a4418'), np.maximum(ou, gi))  # (leaf only on the backs of the locks, worn away here and there: a marble beast with a gilded mane, not a golden one)
    # (the eye of a cat: amber to its rim, no white; a dark line round it that runs down beside the nose; the nose's leather, the mouth's line, the rows the whiskers grow from)
    A = np.abs(T.P - np.float32([0, 0, 0])); c = np.float32(LEAO[:3, :3] @ [.0615, .043, .128] + LEAO[:3, 3] + [0, .398, .02]); A[..., 1:] = T.P[..., 1:]; q = np.linalg.norm(A - c, axis=-1); d = np.hypot(A[..., 0] - c[0] + .001, A[..., 1] - c[1] - .001); on = f.passo(.0323, .0315, q) * (A[..., 2] > c[2]) * T.id(1); tom = lambda h_, m, ru=.5: T.poe((t.lin(h_) * np.ones_like(T.P), ru, 0.0, 0.0), np.clip(m, 0, 1))
    h_ = (np.stack([A[..., 0], A[..., 1], A[..., 2]], -1) - np.float32(LEAO[:3, 3] + [0, .398, .02])) @ np.float32(np.linalg.inv(LEAO[:3, :3]).T); so = T.id(1) * (1 - k); nariz = f.passo(1.15, .90, np.sqrt((h_[..., 0] / .046) ** 2 + ((h_[..., 1] + .004) / .026) ** 2 + ((h_[..., 2] - .2445) / .034) ** 2)); tom('#5a3426', nariz * so * .85, .46); tom('#4a2a1c', f.passo(.0060, .0030, np.abs(h_[..., 0]) + .4 * np.abs(h_[..., 1] + .055)) * (h_[..., 2] > .205) * so * .8)
    for i in range(3):
        for j in range(4): tom('#5a3a28', f.passo(.0040, .0026, np.hypot(h_[..., 0] - (.044 + .014 * j), h_[..., 1] + .050 + .013 * i)) * (h_[..., 2] > .20) * so * .75)
    tom('#3a1f12', f.passo(.0385, .0345, q) * (1 - on) * (A[..., 2] > c[2]) * T.id(1) * .85); tom('#4a2a1a', f.passo(.0060, .0025, np.abs(h_[..., 0] - np.interp(h_[..., 1], [-.02, .036], [.034, .042]))) * f.passo(-.028, -.016, h_[..., 1]) * f.passo(.042, .032, h_[..., 1]) * (h_[..., 2] > .13) * so * .55)
    T.poe((t.lin('#c07f24') * (.45 + .75 * f.passo(.004, .020, d))[..., None], .16, 0.0, 0.0), on); T.poe((t.lin('#140b06') * np.ones_like(T.P), .10, 0.0, 0.0), on * np.maximum(f.passo(.0088, .0076, d), f.passo(.0225, .0250, d))); tex = T.fim(ao=.92)
    guarda('leao', dict(leao=dict(t=tex)), {'estatua': dict(lods=f.lods(p, 2040), anc=None)})


# ------------------------------ the goddess of the temple ------------------------------
def _deusa(h=.0042):
    """The image in the cella: the goddess of the sea and the olive, standing, of ivory and gold — a gilded peplos in long upright folds over the
    foot she stands on, the other knee pressing through, its overfold belted and falling in points; a sea-blue mantle down her back, hemmed in
    gold; on her open hand a small ship under sail, in the other a tall staff that ends in a palmette. Modelled 2 m tall. → by pieces."""
    dois = (1, -1); g1 = lambda v, k=7: nd.gaussian_filter1d(v, k, mode='nearest'); ys = np.concatenate([np.linspace(0, .98, 260), np.linspace(.985, 1.606, 200)]); L = lambda *q: g1(np.interp(ys, [a for a, _ in q], [b for _, b in q])); T = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
    rx = L((0, .238), (.10, .222), (.52, .204), (.92, .212), (1.02, .200), (1.18, .152), (1.36, .186), (1.46, .190), (1.53, .172), (1.580, .112), (1.602, .076), (1.63, .072)); rz = L((0, .186), (.10, .168), (.52, .150), (.95, .160), (1.18, .118), (1.36, .150), (1.46, .132), (1.55, .100), (1.602, .078), (1.63, .074)); cz = L((0, .0), (.95, -.004), (1.18, .0), (1.36, .006), (1.63, -.012))
    def saia(an, y, t):  # (upright folds like flutes over the left leg, the right one's thigh, knee and shin pressing through)
        d = f.dobras(an, 21) * (.010 + .030 * f.passo(1.10, .10, y)) * f.passo(1.16, 1.02, y); kn = np.exp(-((an + .52) / .42) ** 2); perna = kn * f.passo(1.02, .84, y) * f.passo(.05, .26, y); d = d * (1 - .90 * perna) + perna * (.030 + .034 * np.exp(-((y - .56) / .11) ** 2) - .016 * f.passo(.42, .20, y)); d = d + .012 * np.sin(an * 7 + 1) * f.passo(.06, .0, y)
        n_ = 26; li = np.floor((y - .13) / .092); u_ = an / TAU * n_ + .5 * (li % 2); w_ = np.hypot(((u_ % 1) - .5) * TAU / n_ * .20, ((y - .13) / .092 % 1 - .5) * .092); ro = f.passo(.0125, .0105, w_ * (1 + .16 * np.cos(8 * np.arctan2((y - .13) / .092 % 1 - .5, ((u_ % 1) - .5) * .52)))) * f.passo(.13, .14, y)  # (small gold rosettes sewn on the cloth, row by row)
        ba = np.maximum(f.passo(.092, .088, y) * f.passo(.074, .078, y), f.passo(.020, .016, y)); az_ = f.passo(.076, .072, y) * f.passo(.018, .022, y); return d + .0035 * f.dobras(an * 1.0 + .7, 47, fase=.3) * f.passo(1.1, .9, y) * (1 - perna) + .0030 * ro + .0020 * ba, dict(ouro=np.maximum(ro, ba), azul=az_, alva=(1 - ro) * (1 - ba) * (1 - az_))
    corpo = f.veste(ys, 0, cz, rx, rz, 1100, saia, tampa=True)
    yo = np.linspace(.93, 1.602, 230); q = lambda a: np.interp(yo, ys, a)
    def blusa(an, y, t):  # (the overfold: a deep fold between the breasts, a skirt of zigzag points under the belt)
        b = f.dobras(an + .1, 19, fase=.25); d = .011 + b * (.030 * f.passo(1.20, .95, y) + .009 * f.passo(1.17, 1.24, y)); v = np.exp(-(an / .30) ** 2); d = d + .030 * np.exp(-((y - 1.365) / .072) ** 2) * (np.exp(-((an - .56) / .34) ** 2) + np.exp(-((an + .56) / .34) ** 2)); vv = y + .10 * np.abs(an)
        d = d + v * .010 * np.abs(np.cos((vv - 1.22) / .046 * math.pi)) ** 2 * f.passo(1.24, 1.30, y) * f.passo(1.60, 1.50, y) - .012 * np.exp(-((y - 1.185) / .016) ** 2); m = f.passo(.985, .975, y - .024 * np.cos(an * 19 + .6)); return d, dict(ouro=1 - 0 * y, azul=0 * m)
    so = f.veste(yo, 0, q(cz), q(rx), q(rz), 1100, blusa, tampa=True); an = np.arctan2(so.V[:, 0], so.V[:, 2]); k = f.passo(1.12, .93, so.V[:, 1]); so.V[:, 1] += k * (.046 * (np.abs(((an * 19 / TAU + .25) % 1) - .5) * 2 - .5) - .035 * np.cos(an))
    a = np.linspace(0, TAU, 160, endpoint=False); anel = lambda y, e, r, r2=None: f.varre(f.redonda(14, r, r2 or r), np.stack([np.sin(a) * (np.interp(y, ys, rx) + e), 0 * a + y, np.cos(a) * (np.interp(y, ys, rz) + e)], 1), fecha=True, up=(0, 1, 0)); cinto = anel(1.185, .010, .012, .017).marca(verm=1); no = f.barro([E((0, 1.185, .134), (.022, .020, .014)), T([(.006, 1.18, .140), (.030, 1.10, .160), (.022, 1.02, .182)], [.010, .008, .006], .006), T([(-.006, 1.18, .140), (-.026, 1.11, .158), (-.030, 1.05, .176)], [.010, .008, .006], .006)], .003, it=1).marca(verm=1)
    # the mantle: held at both shoulders, down her back to the calves, folded; its hem and its edges gold
    ym = np.linspace(.13, 1.575, 260); qm = lambda b: np.interp(ym, ys, b)
    def manto(an, y, t):
        A_ = np.abs((an + math.pi) % TAU - math.pi); lim = 1.62 - .22 * f.passo(.9, 1.5, y) + .10 * np.sin(y * 9); on = f.passo(lim - .10, lim + .06, A_); d = -.055 + on * (.090 + .020 * f.passo(1.1, .2, y) + f.dobras(an + .4, 17, fase=.6) * (.012 + .026 * f.passo(1.5, .2, y))); ou = np.maximum(f.passo(.185, .178, y), f.passo(lim + .17, lim + .13, A_)) * (on > .2); return d, dict(azul=(on > .12) * (1 - ou), ouro=ou)
    ma = f.veste(ym, 0, qm(cz), qm(rx), qm(rz), 1000, manto, tampa=True)
    # her skin: the neck, the arms, the hands, the feet in sandals
    P = [u(f.RoundCone(v3(0, 1.545, -.012), v3(0, 1.70, .006), .060, .049), 0), E((0, 1.565, -.004), (.130, .040, .070), .03)]
    P += [T([(.182, 1.525, -.005), (.232, 1.36, -.012), (.262, 1.19, .010)], [.050, .047, .040], .02), T([(.262, 1.19, .010), (.238, 1.185, .16), (.196, 1.215, .325)], [.041, .036, .023], .02), E((.188, 1.222, .372), (.040, .014, .048), .012)]  # (her left arm, held out, the hand open under the ship)
    P += [T([(.150 + .022 * k, 1.224 + .002 * k * k, .40 + .004 * k), (.149 + .024 * k, 1.228, .452 - .004 * abs(k - 1.5))], [.0105, .0070], .006) for k in range(4)] + [T([(.222, 1.224, .355), (.246, 1.240, .392)], [.012, .0075], .008)]
    P += [T([(-.182, 1.525, -.005), (-.248, 1.38, -.025), (-.292, 1.22, -.010)], [.050, .047, .040], .02), T([(-.292, 1.22, -.010), (-.288, 1.30, .060), (-.262, 1.415, .112)], [.041, .036, .024], .02), E((-.254, 1.452, .118), (.026, .040, .026), .012)]  # (her right one raised to the staff)
    P += [T([(-.236, 1.432 + .021 * k, .098), (-.226, 1.434 + .021 * k, .128), (-.246, 1.436 + .021 * k, .146), (-.270, 1.434 + .021 * k, .134)], [.0098, .0100, .0092, .0070], .004) for k in range(4)] + [T([(-.268, 1.448, .104), (-.276, 1.486, .118), (-.262, 1.506, .130)], [.012, .0105, .0080], .006)]
    for x, z in ((.080, .150), (-.092, .178)): P += [E((x, .024, z), (.042, .026, .075), .0)] + [E((x + k * .0165, .016, z + .070 - .006 * abs(k - (1 if x < 0 else -1))), (.0095, .012, .018), .006) for k in (-2, -1, 0, 1, 2)]
    pele = f.barro(P, h, it=2).marca(pele=1); jo = []
    for c, d, r in (((.206, 1.208, .285), (-.12, .09, 1), .030), ((-.270, 1.372, .092), (.2, .9, .4), .030), ((.226, 1.385, -.012), (.2, -1, 0), .050), ((-.240, 1.400, -.022), (-.25, -1, 0), .050)):  # (two bracelets, two armlets)
        d = f.nrm(v3(*d)); e1 = f.nrm(np.cross(d, v3(1, .3, .2))); e2 = np.cross(d, e1); aa = np.linspace(0, TAU, 40, endpoint=False); jo += [f.varre(f.redonda(10, .0062), np.stack([v3(*c) + d * w + (e1 * math.cos(q_) + e2 * math.sin(q_)) * r for q_ in aa]), fecha=True).marca(ouro=1) for w in (-.007, .007)]
    mangas = []
    for s_ in dois:  # (short sleeves pinned down the arm, a gold button between each two)
        c = f.suave([(.120 * s_, 1.570, -.004), (.190 * s_, 1.530, -.006), (.236 * s_, 1.430, -.012), (.256 * s_, 1.325, -.012)], 80); e = np.stack([np.interp(np.linspace(0, 1, 80), [0, .35, 1], [.80, .98, 1.12])] * 2, 1); mangas.append(f.varre(f.redonda(260, .054), c, escala=e, relevo=lambda U, V: .0085 * f.dobras(V / .054, 15)).marca(ouro=1))
        for k in range(4): b = c[20 + k * 17]; mangas.append(f.barro([u(f.Sphere(v3(b[0] + (.026 + .010 * k) * s_, b[1] + .046 - .009 * k, b[2] + .006), .0095), 0)], .0022, it=1).marca(pele=1))
    aa = np.linspace(-1.9, 1.9, 60); mangas += [anel(1.574, .013, .0085).marca(verm=1)] + [f.barro([E((math.sin(q_) * (np.interp(1.545, ys, rx) + .017), 1.548, math.cos(q_) * (np.interp(1.545, ys, rz) + .022)), (.0080, .0200, .0075))], .0022, it=1).marca(pele=1) for q_ in np.linspace(-1.25, 1.25, 13)]  # (a collar of ivory drops)
    # the head: calm, the hair waved from the middle and in three locks over each shoulder; a crown of the running wave
    M = mat(rot_x(.05), (0, 1.690, .012), 1.10); cb = rosto(M, h=.0016, forte=0, forca=.45).marca(pele=1); ca = [m.move(M) for m in cabelo(.0022, faixa=False)]; tr = []
    for s_ in dois:
        for k, (x0, z0, x1, y1, z1) in enumerate(((.082, .002, .094, 1.44, .118), (.080, -.020, .128, 1.46, .092), (.074, -.040, .152, 1.49, .058))):
            c = f.suave([(x0 * s_, 1.80, z0), ((x0 + .012) * s_, 1.70, z0 + .012), ((x1 - .012) * s_, 1.585, (z0 + z1) / 2 + .030), (x1 * s_, y1, z1)], 160); w = np.linspace(0, 1, 160); e = (.80 + .20 * np.abs(np.sin(w * math.pi * 11))) * (1 - .45 * w ** 3); tr.append(f.varre(f.redonda(18, .0165), c, escala=np.stack([e, e], 1), giro=w * 7 if False else None).marca(ouro=1))
    pr, _ = f.perfil(('p', .088, .0), ('p', .1060, .0), ('r', .1075, .014, .4), ('p', .1040, .016), ('p', .1110, .080), ('r', .1160, .096, .4), ('p', .1100, .098), ('p', .088, .090), h=.0016); ON = f.ondas_v(512, 256, 2.0)
    def coroa_(U, V, an, y): k = (y > .0165) * (y < .0795); H = le_img(ON, an / TAU * .70, (y - .018) / .058, .100, 1.0) * k; return H * .0060, dict(ouro=np.where(k > 0, f.passo(.12, .3, H), 1.0), azul=np.where(k > 0, f.passo(.3, .12, H), 0))
    co = f.torno(pr, 720, coroa_).s(1.02, 1, 1.20).move(mat(rot_x(-.16), (0, 1.690 + .163 * 1.10, -.004)))  # (a tall crown of the running wave, over the brow)
    # the staff, its palmette; the ship
    PA = f.palmeta(512, 512, 1.0, 9, 1.55, .16); pa, pl = f.recorte(PA * .014, f.distancia(nd.gaussian_filter(PA, 1.2) > .10, .22), .22, .22, .012, quinas=96, miolo=6, passo_=.0010)
    p1, c1 = f.perfil(('p', 0, 0), ('p', .016, 0), ('p', .0125, .02), ('p', .0125, 1.90), ('r', .022, 1.915, .3), ('r', .022, 1.935, .3), ('p', .0125, 1.945), ('r', .017, 1.965, .3), ('p', .008, 1.99), ('p', 0, 1.99), h=.004); ha = f.torno(p1, 60).marca(ouro=1).t(-.252, 0, .118); hl = f.torno_leve(c1, 10); hl = f.Malha(hl.V, hl.tri(), uv=hl.uv, N=hl.N).t(-.252, 0, .118); pa = pa.marca(ouro=1).t(-.252, 1.955, .112); pl = pl.t(-.252, 1.955, .112)
    ca_ = f.barro([u(f.Tubo(f.suave([(0, .096, -.146), (0, .058, -.105), (0, .040, -.04), (0, .038, .05), (0, .046, .120), (0, .058, .150)], 40), np.interp(np.linspace(0, 1, 40), [0, .15, .5, .85, 1], [.008, .028, .040, .028, .008])), 0), tira(f.Ellipsoid(v3(0, .082, .0), (.026, .024, .115)), .004)], .0026, it=1); ca_.V[:, 0] *= .92; pop = f.varre(f.redonda(10, .0050), f.suave([(0, .088, -.146), (0, .125, -.163), (0, .152, -.146), (0, .150, -.122), (0, .136, -.124)], 40)); pro = f.varre(f.redonda(10, .0058), f.suave([(0, .030, .140), (0, .024, .176), (0, .030, .198)], 20)); mas = f.varre(f.redonda(10, .0034), np.array([(0, .02, .0), (0, .215, .0)])); ver_ = f.varre(f.redonda(8, .0028), np.array([(-.074, .200, .004), (.074, .200, .004)])); U_, V_ = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(0, 1, 50), indexing='ij'); ve_ = f.grade(np.stack([U_ * (.070 - .006 * np.sin(V_ * math.pi)), .200 - V_ * .122, .006 + .034 * np.sin(V_ * math.pi * .85) * (1 - .35 * U_ ** 2) + .0016 * np.sin(U_ * 30)], -1)); vf = f.junta(ve_, f.Malha(ve_.V - [0, 0, .0025], ve_.F[:, ::-1])); conves = f.barro([E((0, .054, -.0), (.028, .006, .120))], .003, it=1); remos = [f.varre(f.redonda(6, .0017), np.array([(s_ * .026, .045, z), (s_ * .062, .008, z - .012)])) for s_ in dois for z in np.linspace(-.085, .085, 9)]
    S = mat(rot_y(-.16), (.186, 1.236, .372), 1.12); nav = f.junta(ca_, conves, pop, pro, mas, ver_, *remos).marca(ouro=1); nav = f.junta(nav, vf.marca(pele=.0, ouro=0, vela=1)).move(S)
    return dict(pano=f.junta(corpo, so, cinto, no, ma), pele=f.junta(pele, *jo, *mangas), cabeca=f.junta(cb, *ca, *tr, co), haste=(ha, hl), palma=(pa, pl), navio=nav)


ALTA = 1.7  # (the goddess's scale over her clay)
def _imagem(tam):
    d = _deusa(); e = mat(s=ALTA); alta = f.junta(d['pano'], d['pele'], d['cabeca']).move(e); print('  barro %d' % len(alta.F), flush=True)
    lv = f.leve_de(alta, 8900, .0085, angulo=64, peso=lambda V: np.where(V[:, 1] > 1.72 * ALTA, .16, np.where((V[:, 1] > 1.15 * ALTA) & (V[:, 2] > .15 * ALTA), .30, np.where(V[:, 2] < -.06 * ALTA, 1.6, .8))))
    k = f.ilhas(lv.uv, lv.tri()); n = np.maximum(np.bincount(k), 1); co = np.array([np.bincount(k, lv.V[:, j]) for j in range(3)]) / n; m = np.where((co[1] > 1.70 * ALTA) & (co[2] > .02), 1.9, np.where(co[2] < -.10 * ALTA, .60, 1.0)); lv.uv = lv.uv * m[k][:, None]
    nv = f.leve_de(d['navio'].move(e), 900, .0050, angulo=60); mv = lambda q: tuple(x.move(e) for x in q); (ha, hl), (pa, pl) = mv(d['haste']), mv(d['palma']); hl.uv = hl.uv * ALTA; pl.uv = pl.uv * ALTA
    p = [Peca('corpo', alta, lv, id=1, gaiola=.026), Peca('navio', d['navio'].move(e), nv, id=2, gaiola=.012), Peca('haste', ha, hl, id=3, gaiola=.010, peso=.5), Peca('palma', pa, pl, id=3, gaiola=.016, peso=.8)]
    dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) for q in p)), flush=True); return p, f.grava(p, tam, ('ouro', 'azul', 'verm', 'pele', 'olho', 'labio', 'vela', 'alva'), ao_longe=.7, ao_perto=.04), dens


@feito
def deusa(tam=1024):
    p, m, dens = assado('deusa', lambda: _imagem(tam)); T = t.Tela(m, dens); pe, az, ve, vl = T['pele'], T['azul'], T['verm'], T['vela']; ou = np.clip(T['ouro'], 0, 1) * (1 - pe) * (1 - az) * (1 - ve) * (1 - vl) * (1 - T['alva'])
    T.poe(t.marfim(T, rug=.40)); T.poe(t.tinta_terra(T, '#24508f', .56, .10, MARMORE), T.sob(az, ou)); T.poe(t.tinta_terra(T, '#8c2f20', .60, .10, MARMORE), T.sob(ve, ou)); T.poe(t.pano(T, '#efe4cb'), vl); T.poe(t.tinta_terra(T, '#ece0c6', .58, .05, '#d8c7a4'), T.sob(T['alva'], ou)); T.suja('#3a2414', .8, .14, np.where(ou > .5, .45, 1) * (1 - .45 * pe)); T.gasta(.35, 1.10)
    T.poe(t.ouro(T, rug=.40, falha=.03, fundo='#6e2a12'), ou * (1 - .75 * f.passo(.66, .92, T.fundo))); T.poe((t.lin('#2a1408') * np.ones_like(T.P), .38, 0.0, 0.0), T['olho'] * pe); T.poe((t.lin('#a4452c') * np.ones_like(T.P), .5, 0.0, 0.0), T['labio'] * pe * .7); tex = T.fim(ao=.92)
    guarda('deusa', dict(deusa=dict(t=tex)), {'deusa': dict(lods=f.lods(p, frac=.22), anc=None)})


# ------------------------------ the bronzes ------------------------------
def pata(e=1.0):
    """A lion's paw, a foot for furniture: .10 wide, .085 high, .15 long, facing +Z, its heel at the origin. → prims (its leg rises from (0, .07, 0), r .03)."""
    P = [E((0, .034, .030), (.040, .034, .055), 0), E((0, .055, .002), (.031, .042, .034), .02)]
    for k in (-1.5, -.5, .5, 1.5): x = k * .0205; z = .078 + (.012 if abs(k) < 1 else 0); P += [E((x, .024, z), (.0128, .0225, .029), .005), E((x, .014, z + .020), (.0112, .0150, .016), .004), C2((x, .016, z + .033), (x, .003, z + .040), .0045, .0016, .002)]
    for k in (-1, 0, 1): x = k * .0205; P += [tira(f.Tubo([(x, .058, .040), (x, .046, .082), (x, .012, .104)], .0024), .005)]
    return P


def cheia(H, k=7):
    """Where a leaf's picture is whole: its narrow gaps closed (k points a side), so a small openwork keeps one clean outline."""
    return nd.binary_closing(np.pad(H > .0006, k), iterations=k)[k:-k, k:-k]


def grifo(h=.0016):
    """A griffin's neck and head, .27 tall, rising from the origin and looking out along +Z: scaled, its beak open, its ears high. → Malha (masks ouro, escuro)."""
    T = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k); L = [(0, -.090, -.012), (0, -.030, -.012), (0, .035, .014), (0, .095, .034), (0, .150, .016), (0, .182, .014)]; P = [T(L, [.014, .0255, .029, .025, .0235, .026], n=48), E((0, .190, .034), (.0255, .0265, .036), .014)]
    P += [T([(0, .198, .058), (0, .197, .086), (0, .180, .106), (0, .160, .108)], [.0175, .0135, .0085, .0016], .010), T([(0, .172, .050), (0, .158, .074), (0, .152, .092)], [.0130, .0088, .0030], .006), T([(0, .170, .064), (0, .170, .086), (0, .176, .094)], [.0050, .0038, .0018], .002)]
    P += [T([(0, .214, .040), (0, .236, .050)], [.0055, .0038], .004), E((0, .243, .052), (.0088, .0088, .0088), .001)]
    for s_ in (1, -1):
        P += [T([(.0165 * s_, .206, .026), (.0230 * s_, .236, .012), (.0215 * s_, .270, .004)], [.0085, .0098, .0012], .005), tira(f.Tubo([(.0190 * s_, .214, .034), (.0255 * s_, .238, .021), (.0225 * s_, .258, .012)], [.0035, .0052, .0012]), .002)]
        P += [T([(.012 * s_, .2125, .070), (.0245 * s_, .2110, .052), (.0265 * s_, .200, .030)], [.0040, .0060, .0035], .004), tira(f.Ellipsoid(v3(.0265 * s_, .198, .055), (.0060, .0085, .0105)), .003), u(f.Sphere(v3(.0195 * s_, .198, .055), .0078), .001), tira(f.Tubo([(.0135 * s_, .178, .060), (.0105 * s_, .172, .084), (.0045 * s_, .168, .100)], [.0020, .0030, .0015]), .002)]
        e, r = f.espiral(.0150, 1.6, .22, 50, 1); P += [T(np.concatenate([[(.0265 * s_, .178, .004)], np.stack([np.full(50, .0262 * s_), .118 + e[:, 1] * 1.0, .018 - e[:, 0]], 1)]), np.concatenate([[.0055], np.linspace(.0050, .0032, 50)]), .0015, liso=False)]
    m = f.barro(P, h, it=2); V = m.V; C = f.reparte(f.suave(L, 200), 400); from scipy import spatial; d, j = spatial.cKDTree(C).query(V); Tn = nrm_(np.gradient(C, axis=0)); B = np.array([1., 0, 0]); N2 = np.cross(Tn[j], B); q = V - C[j]; an = np.arctan2((q @ B), (q * N2).sum(1)); fi = j / 400 * 21; fr = np.floor(fi); la = an / TAU * 14 + .5 * (fr % 2); la = la % 1 - .5; e = fi % 1 - 1.5 * la * la; esc = np.where(e > 0, 1 - .85 * e, .25); k = f.passo(.186, .172, V[:, 1]) * f.passo(-.028, -.010, V[:, 1]) * (d < .038) * f.passo(.0262, .0235, np.abs(V[:, 0]))
    m = m.desloca((esc - .5) * .0026 * k); olho = f.passo(.0092, .0085, np.linalg.norm(np.abs(V) - [.0195, .198, .055], axis=1)); return m.marca(ouro=np.maximum(olho, f.passo(.0105, .0095, np.linalg.norm(V - [0, .243, .052], axis=1))), escuro=0)


def carvoes(n=6, h=.0011):
    """Lumps of charcoal: each a stone broken in flat faces, its edges a little worn. → [(high, light)], about .04 across."""
    from scipy.spatial import ConvexHull; rs = np.random.default_rng(12); out = []
    for i in range(n):
        d = f.nrm(rs.normal(size=(40, 3))); d = d[f_longe(d, 9)]; P = d * [.026, .017, .020] * (.82 + .36 * rs.random((len(d), 1))); q = ConvexHull(P); F = q.simplices; c = P[F].mean(1); nn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = np.where(((nn * c).sum(1) < 0)[:, None], F[:, ::-1], F); eq = q.equations
        campo = lambda X, eq=eq: np.log(np.exp((X @ eq[:, :3].T + eq[:, 3]) / .0011).sum(1)) * .0011 + .0004 * np.sin(X[:, 0] * 430 + 2.3 * np.sin(X[:, 1] * 310 + i)) * np.sin(X[:, 2] * 390 + 1.9 * np.sin(X[:, 0] * 270)); al = f.barro([u(f.Custom(campo, ((-.034, -.026, -.030), (.034, .026, .030))))], h, it=1); out.append((al, f.fecha_normais(f.abre(f.Malha(P, F), 40), 24)))
    return out
def f_longe(P, n):
    """n of the points, each as far as it can be from those before."""
    k = [0]; d = np.linalg.norm(P - P[0], axis=1)
    while len(k) < n: k.append(int(d.argmax())); d = np.minimum(d, np.linalg.norm(P - P[k[-1]], axis=1))
    return k


def folha_de_hera(px=.00016):
    """An ivy leaf, five lobes, .052 long, its veins raised, a little cupped: its root at the origin, along +Y, facing +Z. → (high, light): both faces."""
    q = np.array([(0, .06), (.19, -.05), (.43, .06), (.37, .30), (.52, .52), (.27, .60), (0, 1.0)]); Q = np.concatenate([q, q[-2:0:-1] * [-1, 1]]) * .052; from skimage.draw import polygon; w, h = .060, .064; nx, ny = int(w / px), int(h / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px - w / 2, h - .006 - (np.arange(ny) + .5) * px); M = np.zeros((ny, nx)); rr, cc = polygon((h - .006 - Q[:, 1]) / px, (Q[:, 0] + w / 2) / px, M.shape); M[rr, cc] = 1; M = nd.gaussian_filter(M, .0011 / px) > .5; D = f.distancia(M, w)
    vs = [[(0, 0), (0, .5), (0, .97)], [(0, .06), (.22, .27), (.48, .50)], [(0, .06), (.20, .05), (.39, .06)]]; ve = np.zeros_like(X)
    for l in vs:
        for sg in (1, -1): c = f.suave(np.array(l) * [sg * .052, .052], 40); ve = np.maximum(ve, f.risco(X, Y, c, np.linspace(.0013, .0005, 40)))
    H = ve * .0011 + .0010 * f.passo(0, .009, D) - .0006 * np.sin(np.clip(D, 0, .02) * 900) * (ve < .05) * f.passo(0, .003, D); al, _ = f.recorte(H, D, w, h, .0016, quinas=24, miolo=5, passo_=px * 2); al.V[:, 1] -= .006
    c0 = np.array([[0, .22 * .052], [0, .60 * .052]]); P = np.concatenate([Q, c0]); n = len(Q); F = [(i, (i + 1) % n, n + (1 if 3 <= i < 9 else 0)) for i in range(n)] + [(3, n + 1, n), (9, n, n + 1)]; F = np.array(F); a, b = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]; cr = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; F = np.where((cr < 0)[:, None], F[:, ::-1], F); V = np.concatenate([P, np.zeros((len(P), 1))], 1); fr = f.Malha(V + [0, 0, .0010], F, uv=P + [.03, .01]); tr = f.Malha(V - [0, 0, .0010], F[:, ::-1], uv=P * [-1, 1] + [.10, .01]); lv = f.junta(fr, tr)
    def curva(m): V = m.V.copy(); V[:, 2] += -5.0 * V[:, 0] ** 2 - 4.0 * np.maximum(V[:, 1] - .018, 0) ** 2 + .10 * V[:, 1]; return f.Malha(V, m.F, m.A, m.uv)
    return curva(al).marca(ouro=1), f.fecha_normais(curva(lv), 80)


def _bronze(tam):
    b, l = [], []; tres = f.giros(3); TR = f.tranca(1024, 512, 2.0); CO = f.contas(512, 256); FO = f.folhas_agua(512, 512, .7); PA = f.palmeta(1024, 1024, 1.0, 9, 1.5, .2); OV = f.ovos(256, 256, .8)
    # ---- the tripod: the bowl
    B1 = np.array([(.008, .772), (.10, .780), (.185, .822), (.236, .888), (.254, .950), (.256, .992)]); D1 = f.reparte(f.suave(B1, 300), 330); R2 = np.array([(.256, .992), (.283, 1.004), (.290, 1.018), (.288, 1.034), (.278, 1.043), (.258, 1.050), (.240, 1.044), (.232, 1.020), (.226, .990)]); D2 = f.reparte(f.suave(R2, 120), 90); PR = np.concatenate([D1, D2[1:], f.reparte(np.array([(.226, .990), (.004, .996)]), 160)[1:]])
    def rl(U, V, an, y):
        V = np.broadcast_to(V, an.shape); d = np.zeros_like(U); ou = np.zeros_like(U); br = np.zeros_like(U); s1 = np.linalg.norm(np.diff(D1, axis=0), axis=1).sum(); fora = V < s1; k = fora & (y > .800) & (y < .900); H = le_img(FO, an / TAU * 30, 1 - np.clip((y - .800) / .100, 0, 1), 1.0, 1.0) * k; d = d + H * .0045
        k = fora & (y > .9145) & (y < .9735); H = le_img(TR, an / TAU * 13, np.clip((y - .9145) / .059, 0, 1), 1.0, 1.0) * k; d = d + np.where(k, H * .0098 - .0036, 0); es_ = k * (1 - f.passo(.10, .25, H)); ou = np.where(k, f.passo(.10, .25, H), ou); fi_ = np.maximum(f.domo(.0034 - np.abs(y - .9105), .0034), f.domo(.0034 - np.abs(y - .9772), .0034)) * fora; d = d + fi_ * .0042; ou = np.maximum(ou, f.passo(.1, .4, fi_)); k = fora & (y > .9815) & (y < .992); H = le_img(CO, an / TAU * 60, np.clip((y - .9815) / .0105, 0, 1), 1.0, 1.0) * k; d = d + H * .003
        k = fora * 0 + (V > s1) * (y > 1.005) * (y < 1.033) * (V < s1 + .060); H = le_img(OV, an / TAU * 54, np.clip((y - 1.005) / .028, 0, 1), 1.0, 1.0) * k; d = d + (H - .3) * .0065 * k; ou = np.where(k > 0, f.passo(.10, .25, H), ou)
        aa = (an + math.pi / 3) % (TAU / 3) - math.pi / 3; X = aa * .245; H = le_img(PA, X + .070, y - .826, .14, .135, False) * fora * (np.abs(X) < .070); d = np.where(fora & (H > .05), .003 + H * .0085, d * np.where(fora & (np.hypot(X, y - .885) < .066), .15, 1)); ou = np.where(fora & (np.hypot(X, y - .885) < .066), 0, ou) + 0 * U; ou = np.where(H > .06, f.passo(.06, .15, H), ou)
        return d, dict(ouro=ou, escuro=es_ * (H < .05), brasa=f.passo(.2262, .2255, np.interp(V, Vr, PR[:, 0])) * (V > s1 + .10))
    Vr = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PR, axis=0), axis=1))]); dents = f.torno(PR, 1000, rl); Bs = f.reparte(D1, 400)[[0, 60, 120, 175, 225, 275, 325, 365, 399]]; B2 = np.concatenate([Bs, R2[1:], [(.0, 1.002)]]); lv = f.torno_leve(B2, 32, quina=60); b.append(Peca('bacia', dents, lv, id=1, gaiola=.020, modelo='braseiro'))
    # (the coals: loose lumps, one over the other, a palm across; six stones, each many times, turned)
    rs = np.random.default_rng(5); cs_ = carvoes(); vz = [[] for _ in cs_]; k = 0
    for ra_, n_, y_ in ((.192, 17, .996), (.140, 13, 1.003), (.086, 8, 1.010), (.030, 4, 1.016), (.168, 9, 1.019), (.106, 7, 1.026), (.045, 3, 1.032)):
        for i in range(n_): g_ = (i + rs.random() * .5 + k * .37) / n_ * TAU; e_ = .92 + .42 * rs.random(); q_ = ra_ + .016 * (rs.random() - .5); vz[k % 6].append(mat(rot_y(rs.random() * TAU) @ rot_x((rs.random() - .5) * 1.5) @ rot_z((rs.random() - .5) * 1.1), (q_ * math.sin(g_), y_ + .006 * (rs.random() - .5), q_ * math.cos(g_)), e_)); k += 1
    for i, (al, lv) in enumerate(cs_): b.append(Peca('carvao%d' % i, al.marca(brasa=1), lv, vz[i], id=3, gaiola=.004, modelo='braseiro', peso=.9))
    # the legs: a ribbed strap from the paw to the bowl, the paw, the griffin over it
    C = f.suave([(0, .050, .290), (0, .130, .272), (0, .260, .258), (0, .460, .262), (0, .640, .262), (0, .800, .238), (0, .880, .236)], 140); C = f.reparte(C, 200); sec = np.array([(.010, -.024), (.010, .024), (-.007, .024), (-.007, -.024)]); qd = np.concatenate([np.linspace(a, c_, m)[:-1] for a, c_, m in ((sec[3], sec[0], 8), (sec[0], sec[1], 60), (sec[1], sec[2], 8), (sec[2], sec[3], 20))]); t_ = np.linspace(0, 1, 200); es = np.stack([1 + 0 * t_, 1.15 - .25 * np.sin(t_ * math.pi)], 1)
    alt = f.varre(qd, C, escala=es, up=(0, 0, 1)); ns = len(qd); n = 200 * ns; bb = np.tile(qd[:, 1], 200); nn_ = np.tile(qd[:, 0], 200); A0 = np.concatenate([np.where(nn_ > .0095, .0042 * np.abs(np.sin((bb / .048 + .5) * math.pi * 3)) ** .6 - .0015, 0), np.zeros(len(alt.V) - n)]); alt = alt.desloca(A0); pt = f.barro(pata() + [C2((0, .045, .030), (0, .112, .014), .031, .0275, .018)], .0018, it=2).t(0, 0, .262); an_ = f.torno(f.perfil(('p', .001, 0), ('p', .026, 0), ('r', .026, .020, .5), ('p', .001, .021), h=.0012)[0], 90).s(1.42, 1, 1.02).t(0, .110, .276).marca(ouro=1)
    Cl = f.reparte(C, 10); lv = f.varre(np.array([(-.007, -.024), (.010, -.024), (.0125, 0), (.010, .024), (-.007, .024)]), Cl, escala=np.interp(np.linspace(0, 1, 10), t_, es[:, 1])[:, None] * [0, 1] + [1, 0], up=(0, 0, 1), tampas=False); lv = f.fecha_normais(f.abre(f.Malha(lv.V, lv.tri()), 50), 50); b.append(Peca('perna', f.junta(alt, an_), f.junta(lv, f.torno_leve(np.array([(.001, 0), (.022, .001), (.0275, .010), (.022, .0195), (.001, .0205)]), 11).s(1.42, 1, 1.02).t(0, .110, .276)), tres, id=2, gaiola=.012, modelo='braseiro'))
    b.append(Peca('pata', pt, f.leve_de(pt, 235, .0032), tres, id=2, gaiola=.008, modelo='braseiro')); g = grifo().s(.93).t(0, .855, .262); b.append(Peca('grifo', g, f.leve_de(g, 600, .0030, peso=lambda V: np.where(V[:, 1] > 1.0, .4, 1)), tres, id=2, gaiola=.008, peso=1.5, modelo='braseiro'))
    P, Q = f.perfil(('p', .001, .742), ('p', .015, .744), ('r', .015, .762, .5, 3), ('p', .022, .764), ('c', .0445, .846, .24, 5), ('p', .043, .850), ('p', .001, .838), h=.0008); LO = f.folhas_agua(512, 512, .55)
    def rg(U, V, an, y): V = np.broadcast_to(V, an.shape); k = (y > .766) & (y < .846) & (V < .115); H = le_img(LO, an / TAU * 7, 1 - np.clip((y - .764) / .082, 0, 1), 1.0, 1.0) * k; return H * .0066 + .004 * k * f.passo(.80, .846, y) * np.abs(np.cos(an * 3.5)) ** .6, dict(ouro=np.where(k, f.passo(.05, .2, H), ((y > .744) & (y < .762)).astype(float)))
    b.append(Peca('gola', f.torno(P, 420, rg).t(0, 0, .254), f.torno_leve(Q, 9, quina=50).t(0, 0, .254), tres, id=2, gaiola=.010, peso=1.2, modelo='braseiro'))
    # the ring between the legs, its three rods, a palmette hung under it
    a = np.linspace(0, TAU, 360, endpoint=False); q = np.stack([.120 * np.sin(a), .360 + 0 * a, .120 * np.cos(a)], 1); an_ = f.varre(f.redonda(22, .0125), q, fecha=True, up=(0, 1, 0), relevo=lambda U, V: .0022 * np.abs(np.sin(U / .754 * 48 * math.pi))).marca(ouro=0); a = np.linspace(0, TAU, 21)[:-1]; lv = f.varre(f.redonda(5, .0125), np.stack([.120 * np.sin(a), .360 + 0 * a, .120 * np.cos(a)], 1), fecha=True, up=(0, 1, 0)); b.append(Peca('anel', an_, f.Malha(lv.V, lv.tri(), uv=lv.uv), id=2, gaiola=.007, modelo='braseiro'))
    P, Q = f.perfil(('p', .0075, 0), ('p', .0075, .050), ('r', .0075, .078, .55, 4), ('p', .0075, .142), h=.001); M = mat(rot_x(math.pi / 2), (0, .360, .122)); b.append(Peca('vara', f.torno(P, 60, lambda U, V, an, y: (0 * U, dict(ouro=f.passo(.049, .052, y) * f.passo(.079, .076, y)))).move(M), f.torno_leve(Q, 5).move(M), tres, id=2, gaiola=.005, modelo='braseiro'))
    # ---- the lamp stand: three feet, a palmette between each two, a fluted stem with ivy climbing it, a cup of leaves, the lamp
    e = .78; pt2 = f.barro(pata(), .0018, it=2).s(e).t(0, 0, .125); C = f.reparte(f.suave([(0, .052, .128), (0, .090, .108), (0, .118, .070), (0, .152, .032), (0, .182, .016)], 60), 90); al = f.varre(f.redonda(26, .0150, .0190), C, escala=np.linspace(1.1, .85, 90)[:, None] * [1, 1], up=(0, 0, 1), relevo=lambda U, V: .0016 * np.abs(np.sin(V / .017 * 3))); lv = f.varre(f.redonda(6, .0165, .0205), f.reparte(C, 7), escala=np.linspace(1.1, .85, 7)[:, None] * [1, 1], up=(0, 0, 1), tampas=False); l.append(Peca('pe', f.junta(pt2, al), f.junta(f.leve_de(pt2, 230, .0028), f.fecha_normais(f.abre(f.Malha(lv.V, lv.tri()), 50), 70)), tres, id=2, gaiola=.008, modelo='lampadario'))
    Hp = le_img(PA, *np.meshgrid(np.linspace(0, 1, 260), np.linspace(1, 0, 260)), 1.0, 1.0, False) * .009; al, lv = f.recorte(Hp, f.distancia(cheia(Hp), .10), .10, .10, .006, quinas=76, miolo=7, passo_=.0010); Mp = mat(rot_y(math.pi / 3) @ rot_x(math.pi) @ rot_y(math.pi), (0, 0, 0)); Mq = mat(rot_y(math.pi / 3)) @ mat(rot_x(-.35), (0, .070, .052)); l.append(Peca('palma', al.marca(ouro=1).move(Mq), f.fecha_normais(lv, 60).move(Mq), tres, id=2, gaiola=.006, modelo='lampadario'))
    P, Q = f.perfil(('p', .001, .072), ('r', .001, .098, .62, 4), ('p', .008, .100), ('c', .036, .158, .2, 3), ('p', .036, .165), ('r', .036, .196, .5, 4), ('p', .024, .198), ('p', .022, .240), ('p', .027, .242), ('r', .027, .258, .5, 3), ('p', .0185, .262), ('p', .0140, 1.250), ('p', .021, 1.252), ('r', .021, 1.268, .5, 3), ('p', .015, 1.270), ('c', .050, 1.355, .16, 5), ('p', .046, 1.358), ('p', .030, 1.372), ('p', .030, 1.384), h=.0012)
    def rh(U, V, an, y):
        V = np.broadcast_to(V, an.shape); d = np.where((y > .266) & (y < 1.246), -.0028 * np.abs(np.sin(an * 6)) ** .8 * f.passo(.264, .285, y) * f.passo(1.248, 1.225, y), 0); k = (y > .167) & (y < .195); d = d + k * .003 * np.abs(np.sin(an * 9)); k = (y > 1.274) & (y < 1.354); H = le_img(FO, an / TAU * 8, 1 - np.clip((y - 1.272) / .082, 0, 1), 1.0, 1.0) * k; d = d + H * .0055; an1 = ((y > .242) & (y < .258)) | ((y > 1.252) & (y < 1.268)); ou = np.maximum(an1, k * f.passo(.1, .3, H)).astype(float); k = y < .0985; d = d + k * .0016 * np.abs(np.sin(an * 5)); return d, dict(ouro=np.where(k, 1, ou))
    l.append(Peca('haste', f.torno(P, 260, rh), f.torno_leve(Q, 11, quina=50), id=1, gaiola=.009, modelo='lampadario'))
    P, Q = f.perfil(('p', .022, 1.368), ('p', .034, 1.371), ('c', .128, 1.394, -.10, 3), ('p', .140, 1.396), ('r', .140, 1.420, .5, 5), ('p', .134, 1.4185), ('c', .060, 1.4065, .06, 3), ('p', .001, 1.406), h=.0010)
    def rp(U, V, an, y): V = np.broadcast_to(V, an.shape); ry = np.interp(V, Vp, P[:, 0]); bo_ = (ry > .1395) * (y > 1.3955); em = (V < 0.125); lin_ = f.domo(.0028 - np.abs(ry - .118), .0028) * ~em; fl = np.clip((ry - .040) / .080, 0, 1); go = em * (ry > .036) * (ry < .124); d = bo_ * .0034 * np.abs(np.sin(an * 30)) ** .7 + lin_ * .0018 - go * .0030 * np.abs(np.sin(an * 18)) ** .7 * np.sin(fl * math.pi) ** .5 + .0012 * ~em * (ry > .066) * (ry < .108) * np.sin(an * 24 + ry * 160); return d, dict(ouro=np.maximum(bo_, f.passo(.1, .4, lin_)))
    Vp = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); l.append(Peca('prato', f.torno(P, 900, rp), f.torno_leve(Q, 30, quina=60), id=1, gaiola=.007, modelo='lampadario', peso=.9))
    th = np.linspace(0, TAU * 5.0, 900); y = .29 + (1.20 - .29) * th / th[-1]; r = np.interp(y, [.26, 1.25], [.0215, .0170]) + .0012 * np.sin(th * 3); hx = np.stack([r * np.sin(th), y, r * np.cos(th)], 1); hed = [f.varre(f.redonda(10, .0036), hx, escala=np.linspace(1.1, .6, 900)[:, None] * [1, 1])]; hl = []; ii = np.linspace(20, 880, 21).astype(int); hv = f.varre(f.redonda(3, .0044), f.reparte(hx, 74), escala=np.linspace(1.1, .6, 74)[:, None] * [1, 1], tampas=False); hl.append(f.Malha(hv.V, hv.tri(), uv=hv.uv))
    fa, fl = folha_de_hera(); vz = [mat(rot_y(th[i_]) @ rot_z((.85 if q % 2 else -.85) + .25 * math.sin(q * 2.1)) @ rot_x(.42 + .16 * (q % 3)), (r[i_] * math.sin(th[i_]), y[i_], r[i_] * math.cos(th[i_])), 1.0 - .30 * q / 20 + .10 * (q % 2)) for q, i_ in enumerate(ii)]; l.append(Peca('folha', fa, fl, vz, id=2, gaiola=.004, modelo='lampadario', peso=1.6, inteira=True))
    l.append(Peca('hera', f.junta(*hed).marca(ouro=1), f.fecha_normais(f.junta(*hl), 80), id=2, gaiola=.006, modelo='lampadario', peso=.8))
    P = [E((0, 1.448, 0), (.062, .030, .062), 0), E((0, 1.470, 0), (.034, .012, .034), .010), tira(f.Ellipsoid(v3(0, 1.482, 0), (.024, .010, .024)), .004), C2((0, 1.408, 0), (0, 1.425, 0), .034, .024, .008)]
    for k in range(3): a_ = k * TAU / 3 + math.pi; d_ = v3(math.sin(a_), 0, math.cos(a_)); P += [C2(tuple(d_ * .045 + [0, 1.446, 0]), tuple(d_ * .108 + [0, 1.458, 0]), .017, .0125, .012), E(tuple(d_ * .118 + [0, 1.460, 0]), (.0165, .0125, .0165), .006), tira(f.Ellipsoid(v3(*(d_ * .120 + [0, 1.470, 0])), (.0085, .010, .0085)), .002)]
    P += [u(f.Tubo([(0, 1.470, -.0), (0, 1.505, 0), (0, 1.540, 0)], [.010, .006, .005]), .004), E((0, 1.518, 0), (.0115, .0085, .0115), .002)]; la = f.barro(P, .0018, it=2); al2, lv2 = f.recorte(Hp * .8, f.distancia(cheia(Hp), .10), .075, .075, .006, quinas=100, miolo=7, passo_=.0010); al2 = al2.t(0, 1.532, 0).marca(ouro=1); lv2 = f.fecha_normais(lv2, 60).t(0, 1.532, 0); l.append(Peca('lampada', la, f.leve_de(la, 760, .0030), id=2, gaiola=.007, modelo='lampadario')); l.append(Peca('crista', al2, lv2, id=2, gaiola=.006, modelo='lampadario'))
    dens = f.empacota(b + l, tam, 5); print('  densidade %.0f pontos/m, %s tri' % (dens, [sum(len(q.leve.tri()) * len(q.vezes) for q in w) for w in (b, l)]), {q.nome: len(q.leve.tri()) * len(q.vezes) for q in b + l}, flush=True); return (b, l), f.grava(b + l, tam, ('ouro', 'brasa', 'escuro'), ao_longe=.35, ao_perto=.02), dens


@feito
def bronze(tam=1024):
    (b, l), m, dens = assado('bronze', lambda: _bronze(tam)); T = t.Tela(m, dens); ou, br = T['ouro'], T['brasa']; T.poe(t.bronze(T)); T.suja('#1a140c', .5, .15); T.gasta(.5, 1.25); T.poe((t.lin('#140d08') * np.ones_like(T.P), .55, 0.0, 0.0), T['escuro'] * .85); T.poe(t.ouro(T, rug=.30, falha=.03), ou * (br < .5)); cz = t.ruido(T.P, .03, 9, 4); T.poe((t.mist(t.lin('#0d0b0a'), t.lin('#6d675f'), f.passo(.50, .85, cz + .25 * T.aresta) * .8), .95, 0.0, (cz - .5) * np.float32(.002)), br); tex = T.fim(ao=.92)
    guarda('bronze', dict(bronze=dict(t=tex)), {'braseiro': dict(lods=f.lods(b, 1110), anc=dict(fogo=(0, 1.02, 0))), 'lampadario': dict(lods=f.lods(l), anc={'bico%d' % (k + 1): (.120 * math.sin(a), 1.475, .120 * math.cos(a)) for k, a in enumerate((math.pi, math.pi + TAU / 3, math.pi - TAU / 3))})})


# ------------------------------ the furniture of the court ------------------------------
def outra(p, *vezes):
    """The same piece, its picture baked once, standing in another model."""
    q = copy.copy(p); q.vezes = [np.asarray(M, float) for M in vezes]; return q


def volta(w, d, pr, faces=(0, 1, 2, 3), rel=None, h=.0024, passo_=.0026, retas=(), sobe=False, tol=0):
    """A moulding carried round a block w × d: pr the parts of its profile (how far out of the block, y); its corners mitred. faces: 0 the front
    (+Z), 1 the left, 2 the back, 3 the right. rel(x, L, y, out) → metres or (metres, {mask}); retas: {(face, 0 or 1)} the ends cut square (0 where
    the face begins, going left from the front's right corner); sobe: a frame round a hole, seen from above; tol: how far the far one's profile may leave the light one's (its mesh is
    left in the light one's .longe). → (high, light)."""
    D, C = f.perfil(*pr, h=h); cs = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float) * [w / 2, d / 2]; altas, leves, fars = [], [], []; off = 0; kc = f.poucos(C, tol) if tol else None
    for i in faces:
        a, b = cs[i], cs[(i + 1) % 4]; L = np.linalg.norm(b - a); t_ = (b - a) / L; n_ = np.array([-t_[1], t_[0]]); n_ = n_ * np.sign(n_ @ (a + b)); m0, m1 = (0 if (i, 0) in retas else 1), (0 if (i, 1) in retas else 1)
        def face(Q, n, det, ks=slice(None)):
            X, J = np.meshgrid(np.linspace(0, 1, n), np.arange(len(Q)), indexing='ij'); rec, y = Q[J, 0], Q[J, 1]; pos = -rec * m0 + X * (L + rec * (m0 + m1)); de = np.zeros_like(pos); A = {}
            if det and rel is not None:
                de = rel(pos - L / 2, L, y, rec)
                if isinstance(de, tuple): de, A = de
            P2 = a + pos[..., None] * t_ + (rec if sobe else rec + de)[..., None] * n_; l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); return f.grade(np.stack([P2[..., 0], y + de if sobe else y, P2[..., 1]], -1)[:, ks], uv=np.stack([pos, l[J]], -1)[:, ks], A={k: np.broadcast_to(v, y.shape)[:, ks].ravel() for k, v in A.items()}), l[-1]
        (hi, _), (lo, l) = face(D, max(3, int(L / passo_)), True), face(C, 2, False); fa = [face(C, 2, False, kc)[0]] if tol else []
        for q in (hi, lo, *fa):
            T = q.tri(); ar = np.cross(q.V[T[:, 1]] - q.V[T[:, 0]], q.V[T[:, 2]] - q.V[T[:, 0]])
            if (ar[:, 1].sum() if sobe else (ar[:, [0, 2]] @ n_).sum()) < 0: q.F = q.F[:, ::-1]
        lo.uv = lo.uv + [0, off]; fars += [f.fecha_normais(f.Malha(q.V, q.tri(), uv=q.uv + [0, off]), 38) for q in fa]; off += l + .4; altas.append(hi); leves.append(f.fecha_normais(f.Malha(lo.V, lo.tri(), uv=lo.uv), 38))
    lv = f.junta(*leves); lv.longe = f.junta(*fars) if tol else None; return f.junta(*altas), lv


def busto(passo_=.0042):
    """The lion again, its head and mane down to the chest, 1 tall from the cut (y 0) to its crown, facing +Z: for a chair's arm, a table's leg."""
    c, k, b, ls = _leao(.0085 if passo_ > .004 else .006); m = f.junta(k, b, *ls[:-1]); m = f.Malha(m.V, m.tri()); m = m.t(0, -.70, -.10).s(1 / .79); g = m.V[m.F].mean(1); return f.tampa(f.enxuga(f.Malha(m.V, m.F[g[:, 1] > -.03])))


def _moveis(tam):
    t0 = time.time(); ME = chave(); CO = f.contas(512, 256); AN = f.antemio(2048, 512, 4.0, 2); RO = f.roseta(512, 512, 12, 2); PA = f.palmeta(1024, 1024, 1.0, 9, 1.5, .18); FO = f.folhas_agua(256, 256, .7); ON = f.ondas_v(512, 256, 2.0); p = {}; add = lambda n, *a, **k: p.__setitem__(n, Peca(n, *a, modelo=n, **k))
    # the turned leg of the bench and of the chair, .37 high
    P, C = f.perfil(('p', .020, 0), ('r', .020, .030, .40, 3), ('p', .016, .032), ('p', .026, .035), ('r', .026, .046, .5, 3), ('p', .018, .048), ('c', .034, .150, .10, 3), ('p', .034, .153), ('r', .034, .166, .5, 3), ('p', .021, .168), ('p', .023, .225), ('p', .030, .228), ('r', .030, .242, .5, 3), ('p', .022, .244), ('c', .036, .335, .16, 3), ('p', .036, .370), h=.0009)
    def rp(U, V, an, y):
        d = np.zeros_like(U); ou = np.zeros_like(U); mf = np.zeros_like(U)
        for a, b in ((.035, .046), (.153, .166), (.228, .242)): k = (y > a) & (y < b); ou = np.where(k, 1, ou); d = d + k * (le_img(CO, an / TAU * 10, np.clip((y - a) / (b - a), 0, 1), 1.0, 1.0) - .6) * .0030
        k = (y > .062) & (y < .149); H = le_img(FO, an / TAU * 8, 1 - np.clip((y - .062) / .086, 0, 1), 1.0, 1.0) * k; d = d + H * .0030; ou = np.where(k, f.passo(.12, .3, H), ou); k = (y > .246) & (y < .334); H = le_img(FO, an / TAU * 8, 1 - np.clip((y - .246) / .087, 0, 1), 1.0, 1.0) * k; d = d + H * .0032; mf = np.where(k, f.passo(.10, .25, H), mf); k = (y > .169) & (y < .226); mf = np.where(k, 1, mf); d = d + k * .0010 * np.abs(np.sin(an * 7)); return d, dict(ouro=ou, marfim=mf)
    add('perna', f.torno(P, 360, rp), f.torno_leve(C, 9), id=1, gaiola=.006)
    # rails: the key between beads, a rosette at each end; long (the bench), short (its ends, the chair)
    def trilho(L, h):
        def r(face, a, b):
            z = np.zeros_like(a)
            if face != 'Z': return z, dict(ouro=z, azul=z, marfim=z)
            m = h * .37; Lm = L - .16; n = max(1, round(Lm / (2.4 * m))); k = (np.abs(b) < m) & (np.abs(a) < Lm / 2); H = le_img(ME, (a + Lm / 2) / Lm * n, np.clip((b + m) / (2 * m), 0, 1), 1.0, 1.0) * k; d = np.where(k, H * .0036 - .0014, 0); ou = np.where(k, f.passo(.2, .6, H), 0); ca = np.abs(np.abs(a) - L / 2 + .038); kr = (ca < .026) & (np.abs(b) < .026); H = le_img(RO, np.abs(a) - L / 2 + .064, b + .026, .052, .052, False) * kr; d = d + H * .0070; mf = f.passo(.05, .15, H)
            fi = f.domo(.0026 - np.abs(np.abs(b) - h * .435), .0026); d = d + fi * .0024; ou = np.maximum(ou, f.passo(.1, .4, fi))
            return d, dict(ouro=ou, azul=k * (1 - ou), marfim=mf)
        return f.caixa_alta(L, h, .030, .002, .0011, r, max_n=960), f.caixa(L, h, .030, .002, faces='yZ')
    a, l = trilho(1.10, .062); add('trilho', a, l, id=3, gaiola=.008); a, l = trilho(.42, .062); add('trilhinho', a, l, id=3, gaiola=.008)
    # cushions: red wool, two gold bands, a cord round the seam
    def almofada(n, w, d, alt, bx, tri):
        def alm(P): x, y, z = P.T; X, Z = np.abs(x) / (w / 2), np.abs(z) / (d / 2); qn = (X ** 8 + Z ** 8) ** (1 / 8); hh = alt / 2 * np.clip(1 - np.clip(qn, 0, 1.2) ** 6, 0, 1) ** .5; ru = .0016 * np.sin((x + z) * 90 + 2 * np.sin(z * 40)) * f.passo(.6, .97, qn); return np.maximum((qn - 1) * d / 2, np.abs(y) - hh - ru) * .6
        co = f.barro([u(f.Custom(alm, ((-w / 2 - .02, -alt, -d / 2 - .02), (w / 2 + .02, alt, d / 2 + .02))))], .0036, it=1); an = np.linspace(0, TAU, 240, endpoint=False); cs, sn = np.cos(an), np.sin(an); r8 = (np.abs(cs) ** 8 + np.abs(sn) ** 8) ** (-1 / 8); co.marca(ouro=f.passo(.0130, .0115, np.abs(np.abs(co.V[:, 0]) - bx))); cd = f.varre(f.redonda(12, .0055), np.stack([w / 2 * r8 * cs, 0 * an, d / 2 * r8 * sn], 1), fecha=True, up=(0, 1, 0), relevo=lambda U, V: .0013 * np.sin((U / .010 + V / .0055) * 2)).marca(ouro=1)
        cima, corda = coxim_leve(w, d, lambda x, z, q: alt / 2 * np.clip(1 - np.clip(q, 0, 1.2) ** 6, 0, 1) ** .5, 8, .0062, tri, (.999, .97, .90, .70, .35)); add(n, co, cima, id=7, gaiola=.014, peso=.8); add(n + '-corda', cd, corda, id=7, gaiola=.007, peso=.9)
    almofada('coxim', 1.06, .385, .062, .40, 32); almofada('coxim2', .50, .47, .066, .17, 28)
    # the footstool: each foot a paw whose shank grows into the board through a leaf; from the front ones a lion looks out. The wave runs all round
    bu = busto(.006); bu.marca(ouro=0, marfim=1); Vb = bu.V.copy(); k = .60 + .40 * f.passo(.0, .40, Vb[:, 1]); Vb[:, 0] *= k; Vb[:, 2] = np.maximum(Vb[:, 2], -.30) * k; bu2 = f.Malha(Vb, bu.F, bu.A).s(.096).t(0, .070, .014);  # (its breast drawn in, to sit in the calyx)
    add('leoes', bu2, f.leve_de(bu2, 560, .0024, peso=lambda V: np.where((V[:, 2] > .035) & (V[:, 1] > .10), .30, 1)), id=6, gaiola=.006, peso=1.6)
    Pp = [u(f.Movido(pata(), mat(s=.66)), .0), u(f.Tubo([(0, .034, .002), (0, .062, -.002), (0, .104, 0)], [.019, .0165, .0235]), .008)]; pt = f.barro(Pp, .0014, it=2); V = pt.V; an = np.arctan2(V[:, 0], V[:, 2]); w_ = np.clip((V[:, 1] - .056) / .046, 0, 1); q = np.abs(((an * 6 / TAU) % 1) - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((.42 - w_) / .42, 0, 1) ** 2, 0, 1)); fo_ = np.sqrt(np.clip(1 - (q / np.maximum(la * .95, .05)) ** 4, 0, 1)) * (V[:, 1] > .056) * (.55 + .45 * np.exp(-(q / .15) ** 2)); pt = pt.desloca(.0052 * fo_); pt.marca(marfim=(V[:, 1] <= .056) | (fo_ < .08), ouro=f.passo(.05, .2, fo_)); add('patinha', pt, f.leve_de(pt, 330, .0020), id=6, gaiola=.006, peso=1.2)
    def rs(face, a, b):
        z = np.zeros_like(a)
        if face in 'ZzXx': L_, k = (.40, 5) if face in 'Zz' else (.25, 3); H = le_img(ON, a + L_ / 2, np.clip((b + .020) / .040, 0, 1), L_ / k, 1.0) * (np.abs(b) < .020) * (np.abs(a) < L_ / 2); fr = f.domo(.0020 - np.abs(np.abs(b) - .0238), .0020); return H * .0046 + fr * .0024, dict(marfim=f.passo(.08, .2, H), ouro=f.passo(.1, .4, fr))
        if face == 'Y': q = np.maximum(np.abs(a) - .19, np.abs(b) - .115); fr = np.abs(q - .022) < .0036; pt_ = np.abs(q - .008) < .0022; m_, h_ = petalas(a, b, .098, 12); an_ = np.abs(np.hypot(a, b) - .110) < .0030; mi = np.hypot(a, b) < .017; return h_ * .0022 + mi * .003, dict(marfim=np.maximum(m_, pt_), ouro=(fr | an_ | mi).astype(float))
        return z, dict(marfim=z, ouro=z)
    add('tampo', f.caixa_alta(.46, .056, .31, .004, .0012, rs), f.caixa(.46, .056, .31, .004), id=3, gaiola=.008, peso=1.15)
    # the high-backed chair: posts, a board with a palmette on two scrolls, a crest
    def rm(face, a, b): m = np.zeros_like(a); y = b + .70; k = (face in 'ZxX'); fr = f.domo(.0020 - np.abs(np.abs(a) - .0115), .0020) * k * ((y > .50) & (y < 1.27) | (y > .10) & (y < .33)); an_ = sum(f.domo(.006 - np.abs(y - q), .006) for q in (.045, .070, .36, .455, 1.285, 1.391)); H = le_img(PA, a + .0175, np.clip(y - 1.296, 0, .084), .035, .084, False) * (np.abs(a) < .0172) * (face in 'ZxXz') * (y > 1.296) * (y < 1.380); return fr * .002 + an_ * .004 + H * .003, dict(ouro=np.maximum(f.passo(.1, .4, fr), f.passo(.1, .3, an_)), marfim=f.passo(.1, .25, H))
    add('poste', f.caixa_alta(.040, 1.40, .040, .003, .0016, rm, max_n=1000), f.caixa(.040, 1.40, .040, .003, faces='xXzZY'), id=1, gaiola=.006)
    def rc(X, Y):
        H = le_img(PA, X + .15, Y + .02, .30, .28, False) * (np.abs(X) < .15) * (Y > -.02); A = np.abs(X)
        for c, R_, L0, sg in (((.108, -.105), .060, [(.0, -.125), (.010, -.086), (.045, -.055)], 1), ((.085, -.255), .042, [(.0, -.290), (.009, -.252), (.040, -.221)], 1)): e_, r_ = f.espiral(R_, 1.7, .17, 160, 1); H = np.maximum(H, f.risco(A, Y, np.concatenate([f.suave([*L0, tuple(e_[0] + c)], 40), e_ + c]), np.concatenate([np.full(40, .0095), np.linspace(.0095, .0045, 160)])) * .9); H = np.maximum(H, f.domo(f.ell(A, Y, *c, R_ * .22, R_ * .22), R_ * .22))
        H = np.maximum(H, f.domo(.0095 - A, .0095) * (Y < .036) * (Y > -.336) * .8); H = np.maximum(H, le_img(PA, X + .065, .336 + Y, .13, .12, False) * (A < .065) * (Y < -.216) * (Y > -.336) * (A > .002) * .9); fr = f.domo(.005 - np.abs(np.maximum(A - .225, np.abs(Y) - .355) + .012), .005); return H * .011 + fr * .006 - .0, dict(marfim=f.passo(.06, .16, H) * (fr < .1), ouro=f.passo(.1, .4, fr), azul=np.where((fr < .05) & (np.maximum(A - .225, np.abs(Y) - .355) < -.012), f.passo(.06, .02, H), 0))
    def rcc(face, a, b):
        if face == 'Z': return rc(a, b)
        z = np.zeros_like(a)
        if face != 'z': return z, dict(marfim=z, ouro=z, azul=z)
        q = np.maximum(np.abs(a) - .225, np.abs(b) - .355); lo = np.abs(np.abs(a) / .150 + np.abs(b) / .270 - 1); m_, h_ = petalas(a, b, .072, 10); return -.0016 * (np.abs(q + .030) < .002) + h_ * .002, dict(marfim=np.maximum(m_, (lo < .030) & (lo > .012)), ouro=((np.abs(q + .022) < .0035) | (lo < .010) | (np.hypot(a, b) < .013)).astype(float), azul=z)
    add('costas', f.caixa_alta(.478, .71, .024, .002, .0010, rcc, max_n=900), f.caixa(.478, .71, .024, .002, faces='zZyY'), id=1, gaiola=.016, peso=1.05)
    PB = le_img(PA, *np.meshgrid(np.linspace(0, 1, 360), np.linspace(1, 0, 300)), 1.0, 1.0, False) * .010; al, lv = f.recorte(PB, f.distancia(cheia(PB, 14), .20), .20, .166, .010, quinas=100, miolo=9, passo_=.0013); add('coroa', al.marca(ouro=1), f.fecha_normais(lv, 60), id=5, gaiola=.008)
    # ---- the council's table: one top — a frame of palmettes all round, a great flower of the sea in the middle, lozenges to both sides. Half the
    # wood is the other half's mirror, as a joiner lays veneers from one log: no two edges ever meet that do not match
    LB, HF, L1, L2 = .165, .485, 1.22, 1.11  # (the frame's breadth; the field's half width; the middle's length, a side leaf's)
    def quarto(w, h, fn, **k): add_ = lambda n, x: f.placa(w, h, int(w / .0011), int(h / .0011), lambda X, Y: fn(X + w / 2, Y + h / 2)).r(rot_x(-math.pi / 2)).t(w / 2, 0, -h / 2); return add_(0, 0), f.placa(w, h, 2, 2).r(rot_x(-math.pi / 2)).t(w / 2, 0, -h / 2)
    def lotos(r, an, n, r0, r1, fa=.5): v = (r - r0) / (r1 - r0); k = (v > 0) & (v < 1); return le_img(AN, (an / TAU * n + .25) / 2, np.clip(v, 0, 1), 1.0, 1.0) * k  # (palmettes and lotuses by turns round a circle, a palmette on each axis: n even)
    def centro(a, b):
        r = np.hypot(a, b); an = np.arctan2(a, b); m_, h_ = petalas(a, b, .205, 16); mi = r < .043; m2, _ = petalas(a, b, .040, 8, .15, veia=.0012); aneis = (np.abs(r - .218) < .0055) | (np.abs(r - .392) < .0060) | (np.abs(r - .047) < .0040); per = f.passo(.0085, .0075, np.hypot(r - .4145, ((an * 72 / TAU + .5) % 1 - .5) * TAU / 72 * .4145)); fi = np.abs(r - .436) < .0045
        H = lotos(r, an, 12, .228, .384); k = (r > .223) & (r < .387); da, db = L1 / 2 - .026 - a, HF - b; ca = le_img(PA, (da - db) / math.sqrt(2) + .10, (da + db) / math.sqrt(2) - .062, .20, .185, False) * (r > .452) * (da > 0) * (da + db < .40); bor = np.abs(a - L1 / 2 + .020) < .0045; mf = np.maximum.reduce([m_, m2, per, f.passo(.08, .2, H) * k, f.passo(.08, .2, ca)]); ou = aneis | fi | bor | (r < .0062); return (h_ + H * k + ca) * .0016 + mi * .0010, dict(marfim=mf * ~ou, ouro=ou.astype(float), azul=((k & (H < .06)) | (mi & (m2 < .3) & (r > .0062))).astype(float))
    def losango(a, b):
        W_, K_ = L2 / 2, HF; q = 1 - a / (W_ - .010) - b / (K_ - .012); q = q * (W_ - .010) * (K_ - .012) / math.hypot(W_ - .010, K_ - .012); li = (np.abs(q) < .0050); l2 = np.abs(q - .030) < .0085; s_ = (a * K_ - b * W_) / math.hypot(W_, K_); con = l2 & (np.abs((s_ / .034) % 1 - .5) < .30); r = np.hypot(a, b); m_, h_ = petalas(a, b, .085, 12); aneis = np.abs(r - .096) < .0045; mi = r < .016
        H = np.maximum(le_img(PA, a + .10, b - .100, .20, .185, False) * (a < .10), le_img(PA, b + .10, a - .100, .20, .185, False) * (b < .10)) * (r > .102); az = (q > .046) & ~aneis; ca = le_img(PA, (W_ - a - (K_ - b)) / math.sqrt(2) + .10, (W_ - a + K_ - b) / math.sqrt(2) - .062, .20, .185, False) * (q < -.02); mf = np.maximum.reduce([m_, con.astype(float), f.passo(.08, .2, H), f.passo(.08, .2, ca)]); ou = li | aneis | mi; return (h_ + H + ca) * .0016, dict(marfim=mf * ~ou, ouro=ou.astype(float), azul=(az & (mf < .1) & (r > .10)).astype(float))
    def orla(L, n): return lambda x, y: ((H := le_img(AN, (x / L * n + .25) / 2, np.clip((y - .030) / .098, 0, 1), 1.0, 1.0) * (y > .030) * (y < .128)) * .0016, dict(marfim=f.passo(.08, .2, H), ouro=((np.abs(y - .017) < .0055) | (np.abs(y - .146) < .0055)).astype(float), azul=0 * x))  # (y from the table's edge inward)
    def cantoneira(x, y): m_, h_ = petalas(x - LB / 2, y - LB / 2, .052, 10); q = np.maximum(np.abs(x - LB / 2), np.abs(y - LB / 2)); ou = (np.abs(q - (LB / 2 - .017)) < .0055) | (np.hypot(x - LB / 2, y - LB / 2) < .010); return h_ * .002, dict(marfim=m_ * ~ou, ouro=ou.astype(float), azul=0 * x)
    Lo, Lf = 5.67 / 5, 1.3 - 2 * LB
    for n_, w, h, fn, pe_ in (('t-centro', L1 / 2, HF, centro, .95), ('t-losango', L2 / 2, HF, losango, .95), ('t-orla', Lo, LB, orla(Lo, 6), .95), ('t-orla2', Lf / 2, LB, orla(Lf / 2, 3), .95), ('t-canto', LB, LB, cantoneira, .95)): a_, l_ = quarto(w, h, fn); add(n_, a_, l_, id=3 if n_ != 't-orla2' else 8, gaiola=.005, peso=pe_)
    def testa(L, n):
        def g(x, y): c = np.minimum(np.abs(x), np.abs(L - x)); k = (np.abs(y) < .0265) & (c > .046); H = le_img(ME, (x - .046) / (L - .092) * n, np.clip((y + .0265) / .053, 0, 1), 1.0, 1.0) * k; m_, h_ = petalas(c, y, .026, 8, .2, veia=.0011); fr = f.domo(.0030 - np.abs(np.abs(y) - .0325), .0030); return H * .0030 + fr * .0030 + h_ * .004 * (c < .04), dict(marfim=m_ * (c < .04), ouro=np.maximum(np.maximum(f.passo(.2, .6, H), f.passo(.1, .4, fr)), (np.hypot(c, y) < .0055)), azul=(k * f.passo(.6, .2, H)))
        return f.placa(L, .080, int(L / .0011), 74, lambda X, Y: g(X + L / 2, Y)), f.placa(L, .080, 2, 2)
    a_, l_ = testa(1.2, 17); add('testa', a_, l_, id=3, gaiola=.007, peso=.95); a_, l_ = testa(.65, 9); add('testa2', a_, l_, id=8, gaiola=.007, peso=.95); add('avesso', f.placa(6.0, 1.3, 60, 14).r(rot_x(math.pi / 2)), f.placa(6.0, 1.3, 2, 2).r(rot_x(math.pi / 2)), id=3, gaiola=.01, peso=.045)
    bm = bu.s(.40).t(0, .335, .02); S_ = .40; T = lambda q, r, k=0.0, **o: u(f.Tubo(q, r, **o), k); Pm = [T([(0, .42, -.02), (0, .30, -.005), (0, .18, .015), (0, .09, .010)], [.105, .085, .056, .050], n=40), E((0, .34, .0), (.110, .10, .105), .05)] + [f.Movido(pata(), mat(t=(0, 0, .0), s=1.5))]; Pm[-1] = u(Pm[-1], .03); Pm += [T([(.034 * s_, .32, .075), (.030 * s_, .20, .062), (.024 * s_, .11, .050)], [.016, .013, .008], .015) for s_ in (1, -1)]
    mo = f.barro(Pm, .0040, it=2); vg = f.junta(mo, bm).marca(marfim=1); add('leao', vg, f.leve_de(vg, 560, .0085, peso=lambda V: np.where((V[:, 2] > .09) & (V[:, 1] > .48), .35, 1)), id=6, gaiola=.016, peso=.9)
    # (the calyx the lion rises from: twelve gilded leaves round the leg, hiding where the mane is cut)
    Pc, Cc = f.perfil(('p', .082, .212), ('p', .098, .214), ('r', .098, .232, .5, 3), ('p', .092, .234), ('r', .174, .338, .16, 5), ('p', .150, .333), h=.0011); lad = lambda m: f.Malha(m.V + np.stack([0 * m.V[:, 1], 0 * m.V[:, 1], .024 * f.passo(.225, .335, m.V[:, 1])], 1), m.F, m.A, m.uv)
    def rz(U, V, an, y): k = f.passo(.236, .244, y); w_ = np.clip((y - .236) / .102, 0, 1); q = np.abs(((an * 12 / TAU) % 1) - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((w_ - .60) / .40, 0, 1) ** 2, 0, 1)); H = np.sqrt(np.clip(1 - (q / np.maximum(la * .96, .05)) ** 4, 0, 1)) * (la > .06); H = H * (.62 + .38 * np.exp(-(q / .13) ** 2)) * k; return H * .0085 + .003 * w_ * H, dict(ouro=np.maximum(f.passo(.08, .2, H), y < .233), marfim=0 * y)
    add('calice', lad(f.torno(Pc, 420, rz)), lad(f.torno_leve(Cc, 12)), id=1, gaiola=.014, peso=.9)
    # (boards under the cushions: nothing seen through a seat)
    ta = [[f.placa(.50, .42, *n).r(rot_x(-s_ * math.pi / 2)).t(0, -.008 + .008 * s_, 0) for s_ in (1, -1)] for n in ((60, 50), (2, 2))]; ta[1][1].uv = ta[1][1].uv + [0, .46]; add('taboa', f.junta(*ta[0]), f.junta(*ta[1]), id=3, gaiola=.006, peso=.35)
    def rx(X, Y): H = np.zeros_like(X); A = np.abs(X); e_, r_ = f.espiral(.150, 2.0, .16, 240, 1); H = f.risco(A, Y, np.concatenate([f.suave([(0, .17), (.10, .150), tuple(e_[0] + [.185, -.02])], 40), e_ + [.185, -.02]]), np.concatenate([np.full(40, .017), np.linspace(.017, .008, 240)])); H = np.maximum(H, f.domo(f.ell(A, Y, .185, -.02, .030, .030), .03)); H = np.maximum(H, le_img(PA, X + .13, Y + .30, .26, .24, False) * (A < .13) * (Y < -.05)); fr = f.domo(.007 - np.abs(np.maximum(A - .36, np.abs(Y) - .315) + .016), .007); return H * .016 + fr * .009, dict(marfim=f.passo(.06, .16, H), ouro=f.passo(.1, .4, fr))
    add('trave', f.placa(.72, .63, 520, 460, rx), f.placa(.72, .63, 2, 2), id=1, gaiola=.022, peso=.8); add('sapata', *volta(.16, .92, (('p', .004, 0), ('p', .004, .040), ('s', -.012, .070, .5), ('p', -.012, .072)), rel=lambda x, L, y, r: (0 * x, dict(ouro=((y > .040) & (y < .070)).astype(float))), h=.0016), id=1, gaiola=.008)
    L = list(p.values()); dens = f.empacota(L, tam, 4); print('  moveis: %.0f s, densidade %.0f pontos/m' % (time.time() - t0, dens), {k: len(q.leve.tri()) for k, q in p.items()}); return p, f.grava(L, tam, ('ouro', 'marfim', 'azul'), ao_longe=.30, ao_perto=.02), dens


def _monta(p):
    """The furniture put together from its pieces: {model: [pieces, each where it stands]}."""
    T = lambda x, y, z, r=0.0, rx=0.0: mat(rot_y(r) @ rot_x(rx), (x, y, z)); q = math.pi / 2; o = outra
    banco = [o(p['perna'], *[T(x, 0, z) for x in (.500, -.500) for z in (.160, -.160)]), o(p['trilho'], T(0, .385, .195), T(0, .385, -.195, math.pi)), o(p['trilhinho'], T(.535, .385, 0, q), T(-.535, .385, 0, -q)), o(p['taboa'], *[T(x, .413, 0) @ np.diag([1.06, 1, .92, 1]) for x in (-.265, .265)]), o(p['coxim'], T(0, .426, 0)), o(p['coxim-corda'], T(0, .426, 0))]
    esc = [o(p['tampo'], T(0, .128, 0)), o(p['leoes'], T(.206, 0, .121), T(-.206, 0, .121)), o(p['patinha'], T(.206, 0, .119), T(-.206, 0, .119), T(.196, 0, -.112, math.pi), T(-.196, 0, -.112, math.pi)), o(p['calice'], *[T(x, .0135, .130) @ np.diag([.255, .24, .255, 1]) for x in (.206, -.206)])]
    cad = [o(p['perna'], T(.255, 0, .225), T(-.255, 0, .225)), o(p['poste'], T(.255, .70, -.255), T(-.255, .70, -.255)), o(p['trilhinho'], T(0, .392, .240) @ np.diag([1.333, 1, 1, 1]), T(.265, .392, 0, q) @ np.diag([1.215, 1, 1, 1]), T(-.265, .392, 0, -q) @ np.diag([1.215, 1, 1, 1])), o(p['taboa'], T(0, .420, -.005) @ np.diag([1.05, 1, 1.14, 1])), o(p['coxim2'], T(0, .442, -.005)), o(p['coxim2-corda'], T(0, .442, -.005)), o(p['costas'], T(0, .925, -.255)), o(p['coroa'], T(0, 1.268, -.255))]
    D = lambda *k: np.diag([*k, 1.0]); Y_, LB, HF, L1, L2, Lo, Lf = .778, .165, .485, 1.22, 1.11, 5.67 / 5, .97; qu = [D(sx, 1, sz) for sx in (1, -1) for sz in (1, -1)]
    mesa = [o(p['t-centro'], *[T(0, Y_, 0) @ E_ for E_ in qu]), o(p['t-losango'], *[T(x, Y_, 0) @ E_ for x in (L1 / 2 + L2 / 2, L1 / 2 + L2 * 1.5, -L1 / 2 - L2 / 2, -L1 / 2 - L2 * 1.5) for E_ in qu]), o(p['t-orla'], *[D(1, 1, sz) @ T(-2.835 + i * Lo + (Lo if i % 2 else 0), Y_, .65) @ D(-1 if i % 2 else 1, 1, 1) for i in range(5) for sz in (1, -1)]), o(p['t-orla2'], *[D(sx, 1, sz) @ T(3.0, Y_, 0) @ mat(rot_y(math.pi / 2)) @ D(-1, 1, 1) for sx in (1, -1) for sz in (1, -1)]), o(p['t-canto'], *[D(sx, 1, sz) @ T(3.0 - LB, Y_, .65) for sx in (1, -1) for sz in (1, -1)])]
    mesa += [o(p['testa'], *[T(0, .738, 0, g_) @ T(-2.4 + 1.2 * i, 0, .65) @ D(-1 if i % 2 else 1, 1, 1) for i in range(5) for g_ in (0, math.pi)]), o(p['testa2'], *[D(sx, 1, 1) @ T(3.0, .738, 0, q) @ D(e_, 1, 1) @ T(.325, 0, 0) for sx in (1, -1) for e_ in (1, -1)]), o(p['avesso'], T(0, .698, 0)), o(p['leao'], *[M for x in (-2.15, 0, 2.15) for M in (T(x, .030, .400), T(x, .030, -.400, math.pi))]), o(p['calice'], *[M for x in (-2.15, 0, 2.15) for M in (T(x, .030, .400), T(x, .030, -.400, math.pi))]), o(p['trave'], *[M for x in (-2.15, 0, 2.15) for M in (T(x + .035, .385, 0, q), T(x - .035, .385, 0, -q))]), o(p['sapata'], *[T(x, 0, 0) for x in (-2.15, 0, 2.15)])]
    return {'banco-corte': banco, 'escabelo': esc, 'cadeira-alta': cad, 'mesa-conselho': mesa}


@feito
def moveis(tam=1024):
    p, m, dens = assado('moveis', lambda: _moveis(tam)); T = t.Tela(m, dens)
    for k, e in ((None, (0, 1, 0)), (3, (1, 0, 0)), (8, (0, 0, 1))): T.poe(t.madeira(T, e, '#5d3319', '#1c0e07', rug=.34), 1.0 if k is None else T.id(k))
    ou, mf, az = T['ouro'], T['marfim'], T['azul']; T.poe(t.pano(T, '#7c2417'), T.id(7)); T.poe(t.marfim(T), np.maximum(mf, T.id(6))); T.poe(t.tinta_terra(T, '#173a6b', .42, .08, '#0c1a30', brilho=.05), T.sob(az, ou, mf) * (mf < .5)); T.suja('#2a1a0e', .6, .12, np.where(ou > .5, .25, 1)); T.gasta(.35, 1.2); T.poe(t.ouro(T, rug=.28, falha=.03), np.maximum(ou, T.id(5))); tex = T.fim(ao=.92)
    guarda('moveis', dict(moveis=dict(t=tex)), {k: dict(lods=f.lods(v), anc=dict(assento=(0, .45, 0)) if k in ('banco-corte', 'cadeira-alta') else None) for k, v in _monta(p).items()})


# ------------------------------ the aedicule behind the throne ------------------------------
def _edicula(tam):
    """A temple's front against the wall, 4.6 wide, 6 high, .35 deep: a podium, two half columns, the field for the painting (3.0 × 3.4, plain),
    an entablature, a pediment where a golden sun of sixteen rays rises between two horses of the sea. Its right half, and that one mirrored."""
    ES = f.ESPELHO; I = np.eye(4); S = .42; ZC = .070; XC = 1.90; ZF = .062; B = 2.17; ZB = .215; Y0, Y1, Y2 = .60, 4.35, 4.95; p = []; TX = lambda x, y=0., z=0.: mat(t=(x, y, z)); par = lambda *M: [E_ @ m for m in M for E_ in (I, ES)]
    # (the long mouldings are one short length of the picture, a repeat of their drawing, set end to end: as sharp as a piece held in the hand)
    def add(n, a, l, vezes=(I, ES), longe=None, **k):
        q = Peca(n, a, l, vezes, modelo='edicula', **{'id': 1, 'gaiola': .012, **k}); lo = longe if longe is not None else getattr(l, 'longe', None)
        if lo is not None: q.de_longe(lo)
        p.append(q)
    MO = .434; quadro = lambda w, h: f.placa(w, h, 2, 2); XM = [MO * (i + .5) for i in range(4)]; TOL = .014
    ON = f.ondas_v(512, 256, 2.0); CO = f.contas(512, 256); OV = f.ovos(512, 512, .8); AN = f.antemio(2048, 512, 4.0, 2); ME = f.meandro(256, 256); FO = f.folhas_agua(256, 256, .7); z0 = lambda a: np.zeros_like(a)
    faixa = lambda y, a, b: np.clip((y - a) / (b - a), 0, 1); on = lambda y, a, b: (y > a) & (y < b)
    # the podium: a foot, a die with the running wave in gold on red between two lines of beads, a crown; its returns to the wall
    def rp(x, L, y, r):
        X = x - L / 2 if L > .3 else x; k = on(y, .235, .425); q = .2170; H = le_img(ON, X, faixa(y, .250, .410), q, 1.0) * on(y, .250, .410); d = np.where(k, H * .013 - .005, 0); ou = np.where(k, f.passo(.08, .25, H), 0); ve = np.where(k, 1, 0) * (1 - ou)
        for a, b in ((.205, .224), (.436, .455)): kk = on(y, a, b); hh = le_img(CO, X, faixa(y, a, b), .0434, 1.0); d = d + kk * (hh - .4) * .008; ou = np.where(kk, f.passo(.05, .2, hh), ou)
        k = on(y, .4705, .5195); H = le_img(FO, X, faixa(y, .4705, .5195), .0434, 1.0) * k; d = d + H * .007; ve = np.where(k, f.passo(.2, .08, H), ve); return d, dict(ouro=ou, verm=ve, azul=z0(y))
    pod = (('p', .035, 0), ('p', .035, .090), ('p', .030, .093), ('r', .030, .140, .5, 3), ('p', .026, .142), ('c', .002, .195, .1, 3), ('p', 0, .200), ('p', 0, .460), ('p', .004, .468), ('r', .036, .522, .15, 4), ('p', .040, .528), ('p', .045, .535), ('p', .045, Y0), ('p', -.155, Y0))
    a, l = volta(MO, ZB, pod, (0,), rp, retas={(0, 0), (0, 1)}, tol=TOL); add('podio', a, l, par(*[TX(x, 0, ZB / 2) for x in XM])); a, l = volta(MO, ZB, pod, (0, 3), rp, retas={(0, 1), (3, 0)}, tol=TOL); add('podio-canto', a, l, par(TX(B - MO / 2, 0, ZB / 2)))
    # the half columns: the same column, smaller, its back in the wall
    from math import pi; fu, base, colo, volt, canto = _partes_coluna(); cM = lambda y, r=0.0: mat(rot_y(r), (XC, y, ZC), S); alt = Y1 - Y0 - 1.2 * S; AQ = (-pi / 4, pi / 4)
    fp = lambda *q: np.array(q, float); Pb = f.perfil(('p', .452, 0), ('r', .452, .136, .24, 4), ('p', .425, .138), ('p', .425, .150), ('c', .392, .238, .42, 4), ('p', .404, .240), ('p', .404, .252), ('r', .404, .348, .22, 4), ('p', .372, .350), ('c', R0, .430, .18, 2), ('p', R0, .450))[1]; Pc = f.perfil(('p', R1, 0), ('p', R1, .052), ('p', R1 + .012, .070), ('r', R1 + .012, .094, .5, 3), ('p', R1 + .010, .24), ('p', R1 + .022, .350), ('r', R1 + .024, .374, .5, 3), ('p', R1 + .02, .375), ('r', EQ, .464, .28, 4), ('p', EQ - .010, .4795), ('p', .27, .4815))[1]
    for n, q, y, lv, k in (('col-base', base, Y0, f.torno_leve(Pb, 5, AQ), 1.7), ('col-colo', colo, Y1 - .75 * S, f.torno_leve(Pc, 5, AQ), 1.6), ('col-voluta', volt, Y1 - .75 * S, None, 1.35), ('col-canto', canto, Y1 - .75 * S, None, 1.35)):
        al = q.alta; al.A = {k_: np.broadcast_to(np.asarray(al.A.get(k_, 0), float), len(al.V)) for k_ in ('ouro', 'azul', 'verm')}; lv = lv or f.fecha_normais(f.decima(f.Malha(q.leve.V, q.leve.tri(), uv=q.leve.uv), 390 if n == 'col-voluta' else 30, uv='mantem'), 60); V_ = [np.eye(4)] if n != 'col-canto' else [np.eye(4), f.ESPELHO]; add(n, al, lv, par(*[cM(y, r) @ v_ for r in (0, pi / 2, -pi / 2) for v_ in V_]), gaiola=.030 if n != 'col-canto' else .012, peso=S * k, id=5 if n == 'col-canto' else 2)
    # (the shaft: six lengths, each a little thinner than the one under it, one picture)
    NF = 6; hm = alt / NF; kf = (R1 / R0) ** (1 / NF); arc = (-pi * .56, pi * .56); P = np.array([(R0 * S * (1 - (1 - kf) * t_), t_ * hm) for t_ in np.linspace(0, 1, 40)]); hf = f.torno(P, 620, lambda U, V, an, y: (canelura(an, R0) * S, {}), arc); lv, lo = [f.fecha_normais(f.torno_leve(P[[0, -1]], n_, arc), 80) for n_ in (12, 6)]; add('fuste', hf, lv, par(*[TX(XC, Y0 + .45 * S + i * hm, ZC) @ np.diag([kf ** i, 1, kf ** i, 1]) for i in range(NF)]), lo, id=2, gaiola=.014, peso=1.0)
    # the wall behind: what the painting hides, plain; over it a strip of marble; beside the columns two tall sunk panels, blue in a gilded line — a foot, a length that repeats
    chao_ = lambda n, w, h, M, pe_, c=.02: add(n, f.placa(w, h, 8, 8), quadro(w, h), M, quadro(w, h), peso=pe_, gaiola=c, id=9); chao_('campo', 3.10, 3.68, [TX(0, 2.42, ZF)], .035); chao_('faixa', 1.61, .17, par(TX(.805, 4.275, ZF)), .5); chao_('lado', .07, Y1 - Y0, par(mat(rot_y(pi / 2), (B, (Y0 + Y1) / 2, .035))), .4)
    WP, HP = .57, (Y1 - Y0) / 8; XP = B - WP / 2
    def rq(X, Y, pe_=False): q = np.abs(X) - .235; q = np.maximum(q, .050 - (Y + HP / 2)) if pe_ else q; fr = f.domo(.0085 - np.abs(q), .0085); fi = f.domo(.0030 - np.abs(q + .024), .0030); return np.where(q < -.007, -.006, 0) + fr * .011 + fi * .003, dict(ouro=np.maximum(f.passo(.1, .3, fr), f.passo(.1, .4, fi)), azul=(q < -.006).astype(float), verm=z0(X))
    add('painel', f.placa(WP, HP, 420, 160, rq), quadro(WP, HP), par(*[TX(XP, Y0 + HP * (i + .5), ZF + .008) for i in range(1, 7)]), quadro(WP, HP), peso=.8, gaiola=.014); add('painel-pe', f.placa(WP, HP, 420, 340, lambda X, Y: rq(X, Y, True)), quadro(WP, HP), par(TX(XP, Y0 + HP / 2, ZF + .008), TX(XP, Y1 - HP / 2, ZF + .008) @ np.diag([1, -1, 1, 1])), quadro(WP, HP), peso=.8, gaiola=.014)
    # the frame of the painting: beads, eggs, a flat edge; a quarter of it, four times
    def rm(x, L, y, r): X = np.abs(x - L / 2); X = X if L > 1 else x; k = on(r, .004, .020); hh = le_img(CO, x, faixa(r, .004, .020), .0400, 1.0) * k; d = hh * .006; ou = k.astype(float); k = on(r, .024, .062); H = le_img(OV, x, 1 - faixa(r, .024, .062), .0400, 1.0) * k; return d + H * .008, dict(ouro=ou, verm=np.where(k, f.passo(.22, .08, H), 0), azul=z0(y))
    a, l = volta(1.5, 1.7, (('p', 0, 0), ('p', .001, .010), ('p', .023, .012), ('p', .063, .034), ('p', .066, .034), ('p', .066, .046), ('p', .100, .046), ('p', .100, 0)), (0, 3), rm, retas={(0, 1), (3, 0)}, sobe=True, h=.0018, tol=.02); Mq = mat(rot_x(pi / 2)); C = (0, 2.40, ZF); q0 = mat(t=C) @ np.diag([1., -1, 1, 1]) @ Mq @ mat(t=(.75, 0, .85)); add('caixilho', a, l, [q0, ES @ q0, mat(t=C) @ np.diag([1., -1, 1, 1]) @ mat(t=(0, -C[1], -C[2])) @ q0, ES @ mat(t=C) @ np.diag([1., -1, 1, 1]) @ mat(t=(0, -C[1], -C[2])) @ q0], id=3, peso=1.15)
    # the entablature: three fasciae, beads, the blue frieze with its golden palmettes, eggs, dentils, the corona, the gutter
    def re(x, L, y, r):
        X = x - L / 2 if L > .3 else x; d = z0(y); ou = z0(y); az = z0(y); ve = z0(y); k = on(y, .172, .190); hh = le_img(CO, X, faixa(y, .172, .190), .0434, 1.0) * k; d = d + (hh - .3 * k) * .008; ou = np.where(k, f.passo(.05, .2, hh), ou)
        k = on(y, .204, .386); H = le_img(AN, X, faixa(y, .208, .382), .434, 1.0) * k; d = d + H * .012; ou = np.where(k, f.passo(.05, .15, H), ou); az = np.where(k, 1, az); k = on(y, .392, .436); H = le_img(OV, X, faixa(y, .392, .436), .0434, 1.0) * k; d = d + (H - .35 * k) * .011; ve = np.where(k, f.passo(.22, .08, H), ve)
        k = on(y, .4405, .4825); de = ((X / .0434) % 1 > .42) & on(y, .4405, .478); d = d + np.where(k, np.where(de, .0, -.022), 0); ve = np.where(k & ~de, 1, ve); k = on(y, .552, .592); H = le_img(FO, X, faixa(y, .552, .592), .0434, 1.0) * k; d = d + H * .006; ou = np.where(k, f.passo(.15, .35, H), ou); return d, dict(ouro=ou, azul=az, verm=ve)
    ent = (('p', -.155, 0), ('p', 0, 0), ('p', 0, .050), ('p', .008, .052), ('p', .008, .106), ('p', .016, .108), ('p', .016, .170), ('r', .016, .192, .5, 3), ('p', .022, .194), ('p', .022, .202), ('p', .008, .204), ('p', .008, .388), ('p', .014, .390), ('c', .040, .438, .1, 3), ('p', .062, .440), ('p', .062, .483), ('p', .066, .484), ('p', .105, .486), ('p', .105, .545), ('p', .108, .550), ('c', .128, .594, .15, 3), ('p', .130, .600), ('p', -.12, .600))
    a, l = volta(MO, ZB, ent, (0,), re, retas={(0, 0), (0, 1)}, h=.0016, passo_=.0016, tol=TOL); add('entablamento', a, l, par(*[TX(x, Y1, ZB / 2) for x in XM]), gaiola=.028, peso=1.15); a, l = volta(MO, ZB, ent, (0, 3), re, retas={(0, 1), (3, 0)}, h=.0016, passo_=.0016, tol=TOL); add('entabl-canto', a, l, par(TX(B - MO / 2, Y1, ZB / 2)), gaiola=.028, peso=1.05)
    # the pediment: the raking cornice (a straight moulding, sheared, five lengths), the blue field, its sun and its horses
    XR = B + .125; tg = .304; topo = lambda x: 5.020 + (XR - x) * tg; VR = .150; pr = (('p', -.165, 0), ('p', .058, 0), ('p', .060, .044), ('p', .064, .046), ('p', .098, .047), ('p', .098, .096), ('c', .120, .142, .15, 3), ('p', .122, VR), ('p', -.215, VR)); D_, C_ = f.perfil(*pr, h=.0024)
    ME_ = XR / 5
    def rk(Q, n, det, ks=slice(None)):
        X, J = np.meshgrid(np.linspace(0, ME_, n), np.arange(len(Q)), indexing='ij'); r, y = Q[J, 0], Q[J, 1]; d = z0(X); ou, ve = z0(X), z0(X)
        if det: k = on(y, .003, .043) & (r > .05); de = ((X / .0459) % 1 > .42); d = np.where(k & ~de, -.022, d); ve = np.where(k & ~de, 1, ve); k = on(y, .098, .141); H = le_img(FO, X, faixa(y, .098, .141), .0459, 1.0) * k; d = d + H * .006; ou = np.where(k, f.passo(.15, .35, H), ou)
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); return f.grade(np.stack([X, topo(X) - VR + y, ZB + r + d], -1)[:, ks], uv=np.stack([X, l[J]], -1)[:, ks], vira=True, A=dict(ouro=ou[:, ks].ravel(), verm=ve[:, ks].ravel(), azul=z0(X)[:, ks].ravel()))
    a, l, lo = rk(D_, 300, True), rk(C_, 2, False), rk(C_, 2, False, f.poucos(C_, TOL))
    for q in (a, l, lo):
        T = q.tri(); ar = np.cross(q.V[T[:, 1]] - q.V[T[:, 0]], q.V[T[:, 2]] - q.V[T[:, 0]])
        if ar[:, 2].sum() < 0: q.F = q.F[:, ::-1]
    cap = f.Malha([(XR, topo(XR) - VR, 0), (XR, topo(XR) - VR, ZB + .06), (XR, topo(XR) - .05, ZB + .099), (XR, topo(XR), ZB + .122), (XR, topo(XR), 0)], np.array([(0, 2, 1), (0, 3, 2), (0, 4, 3)])); cap.uv = np.stack([-cap.V[:, 2] - .1, cap.V[:, 1] - 4.8], 1); l, lo = [f.fecha_normais(f.Malha(q.V, q.tri(), uv=q.uv), 38) for q in (l, lo)]; add('empena', a, l, par(*[TX(i * ME_, -i * ME_ * tg) for i in range(5)]), lo, gaiola=.028, peso=1.1); add('topo', cap, cap, longe=f.Malha(cap.V, cap.F, uv=cap.uv), peso=.4)
    px = .0011; LT, HT = 2.12, .66; nx, ny = int(LT / px), int(HT / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px, HT - (np.arange(ny) + .5) * px); P_, G_, F_ = hipocampo(); k = .68; ca, sa = math.cos(.62), math.sin(.62)  # (the horse leaning to the sun, its coil in the corner)
    dx, dy = (X - .700) / k, (Y - .200) / k; U2 = dx * ca + dy * sa + .225; W2 = -dx * sa + dy * ca + .455; Ha = nd.gaussian_filter(f.altura(P_, U2, W2, .07), 1.2) * k; Hb = f.altura(G_, U2, W2, .05) * k; Hc = np.maximum(Ha, Hb) * .85
    r = np.hypot(X, Y - .298); an = np.arctan2(X, Y - .298); fa = (an / TAU * 16 + .5) % 1 - .5; lar = np.clip((.255 - r) / .160, 0, 1); raio_ = np.where((r > .088) & (r < .255), f.domo((lar * .5 * 1.0 - np.abs(fa)) * r * TAU / 16, .012), 0); dis = f.domo(.080 - r, .080); ros = le_img(f.roseta(512, 512, 16, 2), X + .070, Y - .228, .14, .14, False) * (r < .070); Hs = np.maximum(raio_ * .017, np.where(r < .080, dis * .012 + ros * .010, 0)); Hs = np.maximum(Hs, f.domo(.0070 - np.abs(r - .0840), .0060) * .015); fi = f.domo(.005 - np.abs(r - .272), .005) * .008
    lim = topo(X) - VR - Y2 - Y; Ht = np.maximum.reduce([Hc * f.passo(.0, .012, lim), Hs, fi]); ou = np.maximum(f.passo(.0012, .003, Hs), f.passo(.001, .003, fi)); ou = np.maximum(ou, np.where((Hb > Ha + .001), 1, 0)); at = lambda I: (lambda A, B_: le_img(I, A, B_, LT, HT, False)); nxx = 1400; hh = f.placa(LT, HT, nxx, 440, lambda A, B_: (at(Ht)(A + LT / 2, B_ + HT / 2), dict(ouro=at(ou)(A + LT / 2, B_ + HT / 2), azul=f.passo(.0015, .0004, at(Ht)(A + LT / 2, B_ + HT / 2)), verm=z0(A)))).t(LT / 2, HT / 2, 0)
    lt = f.Malha([(0, 0, 0), (LT, 0, 0), (LT, topo(LT) - VR - Y2 + .02, 0), (0, topo(0) - VR - Y2 + .02, 0)], np.array([(0, 1, 2), (0, 2, 3)])); lt.uv = lt.V[:, :2].copy(); add('timpano', hh, lt, [M @ mat(t=(0, Y2, .115)) for M in (I, ES)], f.Malha(lt.V, lt.F, uv=lt.uv), id=4, gaiola=.055, peso=1.15)
    # the crest: a palmette over the peak, a smaller one at each foot
    PB = le_img(f.palmeta(1024, 1024, 1.0, 9, 1.5, .18), *np.meshgrid(np.linspace(0, 1, 360), np.linspace(1, 0, 300)), 1.0, 1.0, False) * .016; al, lv = f.recorte(PB, f.distancia(cheia(PB), .30), .30, .27, .022, quinas=48, miolo=7, passo_=.0012); T_ = lv.V[lv.tri()]; lv = f.enxuga(f.Malha(lv.V, lv.tri()[f.nrm(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]))[:, 2] > -.9], uv=lv.uv)); al.marca(ouro=1); tp = topo(0)  # (its back, a palm from the wall, nobody sees)
    add('acroterio', al, f.fecha_normais(lv, 60), [mat(t=(0, tp + .010, ZB - .02)), mat(t=(XR - .085, topo(XR) - .002, ZB), s=.62), ES @ mat(t=(XR - .085, topo(XR) - .002, ZB), s=.62)], id=5, gaiola=.020)
    dens = f.empacota(p, tam, 4); print('  edicula: densidade %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) * len(q.vezes) for q in p)), {q.nome: (len(q.leve.tri()), len(q.vezes)) for q in p}, 'topo %.2f' % (tp - .01 + .27), flush=True); return p, f.grava(p, tam, ('ouro', 'azul', 'verm'), ao_longe=.45), dens


@feito
def edicula(tam=1024):
    p, m, dens = assado('edicula', lambda: _edicula(tam)); T = t.Tela(m, dens); T.poe(t.marmore(T, MARMORE, '#8f8577', .7, .06, .22, .55))  # (hardly a vein: a length set end to end would show it five times)
    # (the side quarters of the half columns: only what stands out of the wall)
    r_ = []
    for q in p:
        if not q.nome.startswith('col-'): r_.append(q); continue
        lado = [i for i, M in enumerate(q.vezes) if abs(M[2, 0]) > .2]; b = outra(q, *[M for i, M in enumerate(q.vezes) if i not in lado]); r_.append(b)
        for i in lado: c = outra(q, q.vezes[i]); g = c.leve.move(q.vezes[i]); k = g.V[g.tri()][:, :, 2].max(1) > .060; c.leve = f.enxuga(f.Malha(c.leve.V, c.leve.tri()[k], uv=c.leve.uv, N=c.leve.N)); r_.append(c)
    p = r_; ou, az, ve = T['ouro'], T['azul'], T['verm']; T.poe(t.tinta_terra(T, AZUL, .62, .16, MARMORE), T.sob(az, ou)); T.poe(t.tinta_terra(T, VERM, .62, .16, MARMORE), T.sob(ve, ou)); T.suja('#3a2c1c', .75, .15, np.where(ou > .5, .25, 1)); T.gasta(.5, 1.12); T.poe(t.ouro(T, rug=.32), np.maximum(ou, T.id(5))); tex = T.fim(ao=.9)
    guarda('edicula', dict(edicula=dict(t=tex)), {'edicula': dict(lods=f.lods(p, frac=.30), anc=dict(campo=(0, 2.40, .062)))})


if __name__ == '__main__': A.main()
