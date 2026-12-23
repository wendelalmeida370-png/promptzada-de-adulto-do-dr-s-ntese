# romano: the Roman heroes — «a aula do mármore» (planos/vitrine.md §9): the Corinthian column of pavonazzetto, the throne of white
# marble between its griffins under the gilded eagle, the footstool, the apse of the golden shell. The workshop: arte/nobre/LEIA.md.
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/romano.py coluna [abside trono] [ver] [tinta]
#   … romano.py pacote | mais          writes js/nobre-romano.js from what the draft folder has; only its list of the other files
import math, os, pickle, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import forma as f, tinta as t
from grego import asa_plana, coxim_leve  # (two tools of the workshop's first set: the wing cut as a jeweller cuts it, the cushion laid ring in ring)
from atelie import Atelie
from cores import ROMANO as K
from scipy import ndimage as nd
from forma import Peca, TAU, le_img, mat, nrm, passo, risco, rot_x, rot_y, rot_z, v3, u, tira

A = Atelie('romano', herois=('trono',), Q=dict(trono=dict(a=46, n=38, o=56), coluna=dict(a=46, n=40, o=56), abside=dict(a=44, n=36, o=54)), relevo=dict(trono=.5, coluna=.5, abside=.55))
feito, assado, guarda = A.feito, A.assado, A.guarda
q_ = math.pi / 2


# ------------------------------ the acanthus ------------------------------
def acanto(w, L, px=.0007, lobos=4, topo=.79, dedos=5, fundo=.020):
    """The Roman acanthus drawn flat, w × L metres, its root at the foot: on each side lobes of gouged fingers — the upper ones under the lower —,
    an eye drilled where two lobes meet, a pipe from every eye down beside the rib. → (H the relief in metres, D how far inside its outline)."""
    nx, ny = int(w * 1.1 / px), int(L * 1.03 / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px - w * .55, L * 1.03 - (np.arange(ny) + .5) * px); x = np.abs(X); H = np.zeros((ny, nx)); D = np.full((ny, nx), -1.0); hw = w / 2; qs = np.linspace(0, 1, lobos); lobos = [(.07 + .59 * k, 70 - 36 * k, (.90 + .42 * k - .66 * k * k)) for k in qs]; passo_l = .59 / (len(lobos) - 1)
    def dedo(o, an, l, la, alto, lado=None):
        nonlocal H, D
        xx = x if lado is None else X; d, tt, b = f._petala(xx, Y, o[0], o[1], an, l, la, .66); k = f.domo(d, la * .20) * (.55 + .45 * tt); sul = np.exp(-(b / (la * .17)) ** 2); h = fundo * (alto + .46 * k - .34 * sul * passo(.06, .3, tt) * (1 - passo(.80, 1, tt)) * (d > 0)); H = np.where(d > 0, np.maximum(h, H * (H > h + fundo * .45)), H); D = np.maximum(D, d)
    # the body of the leaf the fingers grow from, as wide as told by its lobes' hearts
    def lobo(o, eixo, l, alto, n=dedos, lado=None, abre=17.):
        m = (n - 1) / 2
        for j in sorted(range(n), key=lambda j: -abs(j - m)): e = (j - m) / m; dedo(o - .10 * l * np.array([math.sin(eixo), math.cos(eixo)]), eixo + e * math.radians(abre * m), l * (1.10 - .30 * abs(e) ** 1.4 - (.05 if e > 0 else 0)), l * .37, alto + .10 * (1 - abs(e)), lado)
    lobo(np.array([0, L * topo * .97]), 0.0, L * (1 - topo * .97) / 1.1, .30, 7, lado=0, abre=17.)
    olhos = []
    for i, (y, g, e) in reversed(list(enumerate(lobos))):
        a = math.radians(g); o = np.array([hw * (.30 - .10 * i / len(lobos)), L * y]); l = max((hw * e - o[0]) / max(math.sin(a), .62), passo_l * L * 1.30); l = min(l, (hw * 1.0 - o[0]) / math.sin(min(q_, a + .15))); lobo(o, a, l, .34 - .05 * i); olhos.append((hw * (.40 - .05 * i / len(lobos)), L * (y + passo_l * .74)))
    olhos = olhos[::-1]
    # the web: between the rib and the hearts, whole
    yy = np.clip(Y / L, 0, 1); web = np.interp(yy, [0, .12, .5, .8, .88, .9], [hw * .74, hw * .56, hw * .50, hw * .28, hw * .10, -.01]) - x; web = np.where(Y > 0, np.minimum(web, Y + .002), -1); D = np.maximum(D, web); H = np.where(web > 0, np.maximum(H, fundo * .34 * f.domo(web, hw * .3)), H)
    for i, (ex, ey) in enumerate(olhos):  # (pipes, one from each eye, drawn together as they go down)
        k = (i + 1.0) / len(olhos); c = f.suave([(ex, ey - L * .01), (ex * .86, ey - L * .06), (hw * (.62 - .40 * k), ey * .50), (hw * (.70 - .50 * k), 0)], 160); q = risco(x, Y, c, np.linspace(hw * .035, hw * .062, 160)); H = np.maximum(H, fundo * (.40 + .46 * q) * (q > .02))
    for ex, ey in olhos: q = np.hypot((x - ex) / (hw * .050) - .25 * (Y - ey) / (hw * .1), (Y - ey - hw * .03) / (hw * .13)); H = H - fundo * .75 * passo(1.15, .75, q); H = np.maximum(H, fundo * .02)
    c = np.stack([np.zeros(300), np.linspace(0, L * .93, 300)], 1); rr = np.linspace(hw * .13, hw * .030, 300); ri = risco(x, Y, c, rr); ne = np.exp(-(x / (hw * .035)) ** 2) * (Y < L * .72); H = np.maximum(H, fundo * (.36 + .70 * ri) * (ri > .02)) - fundo * .22 * ne * passo(L * .72, L * .5, Y); D = np.where(Y < 0, -1, D)
    return nd.gaussian_filter(H, 1.0), nd.gaussian_filter(D, 1.2)


def fora(m, c=None):
    """The faces turned out, away from c (or from its middle)."""
    T = m.tri(); g = m.V[T].mean(1) - (m.V.mean(0) if c is None else np.asarray(c)); n = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]])
    if (n * g).sum() < 0: m = f.Malha(m.V, m.F[:, ::-1], m.A, m.uv)
    return m


def dobra(m, linha, L, lado=.0, giro=True):
    """A flat leaf (x across, y up, z out of it) bent along linha [(r, y)] in the plane of its axis, wrapped round the bell: lado lifts its rim
    outward."""
    C = f.reparte(f.suave(linha, 400), 400); s = np.linspace(0, 1, 400); T_ = nrm(np.gradient(C, axis=0)); n = np.stack([T_[:, 1], -T_[:, 0]], 1); V = m.V; tt = np.clip(V[:, 1] / L, 0, 1); at = lambda a: np.interp(tt, s, a); z = V[:, 2] + lado * (V[:, 0] / .15) ** 2 * passo(.05, .5, tt); ex = np.minimum(V[:, 1], 0) + np.maximum(V[:, 1] - L, 0); r = at(C[:, 0]) + at(n[:, 0]) * z + at(T_[:, 0]) * ex; y = at(C[:, 1]) + at(n[:, 1]) * z + at(T_[:, 1]) * ex
    if not giro: return f.Malha(np.stack([V[:, 0], y, r], 1), m.F, m.A, m.uv)
    ro = C[0, 0] + .03; a = V[:, 0] / ro; return f.Malha(np.stack([ro * np.sin(a), y, r * np.cos(a)], 1), m.F, m.A, m.uv)


def folha_solta(w, L, linha, lobos=4, quinas=32, miolo=5, esp=.016, fundo=.020, px=.0007, lado=.022, verso=True, borda=.0045, **k):
    """An acanthus leaf standing free: cut, gouged and bent. → (high, light), the high's masks: ouro along its rim and rib."""
    H, D = acanto(w, L, px, lobos, fundo=fundo, **k); D0 = D; ra_ = w * .055 / px; M_ = np.pad(D > 0, 60); M_[-60:] = M_[-61]; dl = nd.distance_transform_edt(~M_) < ra_; te = (nd.distance_transform_edt(dl) - nd.distance_transform_edt(~dl))[60:-60, 60:-60] * px - ra_ * px; H = np.where(D > 0, H, fundo * .10); D = np.maximum(D, te)  # (a web closes the clefts between the lobes, deep behind them)
    W, Hh = H.shape[1] * px, H.shape[0] * px; nx = H.shape[1]; X = np.abs((np.arange(nx) + .5) * px - W / 2)[None]; Y = Hh - (np.arange(H.shape[0]) + .5)[:, None] * px; ou = np.maximum(passo(borda + .0008, borda - .0008, D0) * (D0 > 0) * passo(L * .70, L * .76, Y), passo(w * .020 + .001, w * .020 - .001, X * (1 + .8 * Y / L)) * (Y < L * .90) * (Y > .02)); al, lv = f.recorte(H, D, W, Hh, esp, quinas=quinas, miolo=miolo, passo_=px * 1.4, verso=verso, mascaras=dict(ouro=ou.astype(np.float32)))
    T = lv.tri(); lv = f.enxuga(f.Malha(lv.V, T[(np.cross(lv.V[T[:, 1]] - lv.V[T[:, 0]], lv.V[T[:, 2]] - lv.V[T[:, 0]])[:, 2] >= -1e-9) | (lv.V[T][..., 1].max(1) > L * .52)], uv=lv.uv))  # (its back is made only where it stands free)
    return dobra(al, linha, L, lado), f.fecha_normais(dobra(lv, linha, L, lado), 75)


# ------------------------------ the column ------------------------------
CAN = 24; R0, R1 = .400, .345; HF = 4.0; HB, HC = .42, .95  # (its flutes; the shaft's radius at its foot and head, its true height; the base's, the capital's)
def raio(y): return R0 - (R0 - R1) * np.clip(np.asarray(y, float) / HF, 0, 1) ** 1.7


def canelura(ang, y, H=HF, cheio=-1.0):
    """The flutes, metres inward at the angle and the height, their ends round (cheio: filled with a rod below it — in the hall it read as a joint)."""
    w = TAU / CAN; q = np.clip(np.abs(((ang / w) % 1) - .5) * 2 / .84, 0, 1); lr = .42 * w * R0; meia = np.sqrt(1 - q ** 2.2); arco = np.sqrt(1 - q * q); fim = lambda d: np.sqrt(np.clip(1 - (1 - np.clip((d / lr - 1 + arco), 0, 1)) ** 2, 0, 1)); oco = -.044 * meia * fim(np.minimum(y - .035, H - .035 - y)); vara = -.044 + .034 * arco + .002; d = cheio - y; vara = np.where(d > 0, -.044 + (.034 * arco + .002) * np.sqrt(np.clip(1 - (1 - np.clip(d / .045, 0, 1)) ** 2, 0, 1)), -1); return np.maximum(oco, np.minimum(vara * meia ** .5 * (q < 1), 0) * (d > 0) - (d <= 0))


SEG, SEG0 = (0, .085, .27, .5, .73, .915), (0, .14, .70)
def fuste_leve(rows, seg, n=12):
    """Half the shaft at its true height: its flutes as geometry; the uv the whole strip."""
    w = TAU / CAN; ys = np.asarray(rows, float); aa = np.concatenate([(k + np.array(seg)) * w for k in range(n)] + [[n * w]]); X, Y = np.meshgrid(aa, ys, indexing='ij'); r = raio(Y) + canelura(X, Y); return f.grade(np.stack([r * np.sin(X - n * w / 2), Y, r * np.cos(X - n * w / 2)], -1), uv=np.stack([X * R0, Y], -1))


def louros(w=512, h=512):
    """A band of laurel, one repeat: three rows of leaves lying one on the next, their points along +u, and a berry between."""
    x, y = f._xy(w, h, 1.0); H = np.zeros((h, w))
    for i in range(-2, 4):
        for fila, (cy, ab) in enumerate(((.18, -.30), (.82, .30), (.5, 0.0))):
            ox = i * .5 + (.25 if fila == 2 else 0) - .1; d, tt, b = f._petala(x, y, ox, cy - ab * .28, q_ - ab, .66, .36, .5); k = f.domo(d, .10) * (.46 + .20 * (fila == 2) + .24 * tt) - .16 * np.exp(-(b / .018) ** 2) * (d > .01) - .03 * np.abs(np.sin((tt * 7 - np.abs(b) * 9) * math.pi)) * (d > .03); H = np.where(d > 0, np.maximum(k, .2), H)
    return H.astype(np.float32)


def _base():
    """The Attic base, a quarter: the plinth's side, the great torus a wreath of laurel bound with gold, the scotia between its fillets, the small torus."""
    A4 = (-q_ / 2, q_ / 2); AA = (-q_ / 2 - .05, q_ / 2 + .05); P, C = f.perfil(('p', .558, .1149), ('p', .558, .118), ('r', .558, .236, .36, 5), ('p', .520, .238), ('p', .520, .250), ('c', .468, .312, .40, 4), ('p', .484, .314), ('p', .484, .325), ('r', .484, .386, .40, 4), ('p', .444, .387), ('p', .444, .397), ('c', .402, .420, .25, 3), h=.0012); LO = louros(); CO = f.contas(512, 256)
    def rl(U, V, an, y):
        lat = np.arccos(np.clip(1 - 2 * np.clip((y - .118) / .118, 0, 1), -1, 1)) / math.pi; k = (y > .1181) & (y < .2359); a = np.abs(an); H = le_img(LO, a * 5.2 - .1, np.clip((lat - .06) / .88, 0, 1), 1.0, 1.0) * k * passo(.05, .09, lat) * passo(.95, .91, lat); d = np.where(k, H * .017 - .003, 0); q = np.abs(a - q_ / 2) * .56; la = np.where(k, passo(.034, .031, q), 0); d = d * (1 - la) + la * (.0125 + .0030 * np.cos(np.clip(q / .031, 0, 1) * math.pi * 5) - .006 * passo(.027, .034, q)); q2 = a * .56; ro = np.where(k, passo(1.0, .9, np.hypot(q2 / .034, (lat - .5) * .20 / .034)), 0); d = np.where(ro > 0, d * (1 - ro) + ro * (.010 + .009 * np.sqrt(np.clip(1 - np.hypot(q2 / .034, (lat - .5) * .20 / .034) ** 2, 0, 1))), d)
        fi = ((y > .2381) & (y < .2499)) | ((y > .3141) & (y < .3249)); return d, dict(ouro=np.maximum(np.maximum(la, ro), fi * 1.0))
    alta = f.torno(P, 1500, rl, AA); leve = f.torno_leve(C, 7, A4)
    # the plinth: one side and its share of the top, mitred
    pr = np.array([(.575, 0), (.575, .1085), (.569, .1145), (.50, .115)]); dens = np.concatenate([f.reparte(pr[:2], 40), f.reparte(f.suave([(.575, .1085), (.5735, .1128), (.569, .1145)], 9), 9)[1:], f.reparte(pr[2:], 24)[1:]])
    def lado_(Q, n): x = np.linspace(-1, 1, n); X = x[:, None] * Q[None, :, 0]; l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); return f.grade(np.stack([X, np.broadcast_to(Q[:, 1], X.shape), np.broadcast_to(Q[:, 0], X.shape)], -1), uv=np.stack([X, np.broadcast_to(l, X.shape)], -1))
    pl = f.fecha_normais(lado_(pr, 2), 38); return [Peca('toro', alta, leve, f.giros(4), id=1, gaiola=.030, modelo='base'), Peca('plinto', lado_(dens, 400), pl, f.giros(4), id=2, gaiola=.008, modelo='base', peso=.8)]


def _voluta(P0, P1, y0, topo, ro, voltas, larg, gros, n, fim=.30, gira=1):
    """The line of a stalk's scroll in the upright plane from P0 to P1 (x, z): up from y0 at P0, over to P1, wound in on itself under topo."""
    P0, P1 = np.array(P0, float), np.array(P1, float); d = P1 - P0; Lh = np.linalg.norm(d); d = d / Lh; cx = Lh - ro; cy = topo - ro; a = np.linspace(0, voltas * TAU, 200); r = ro * fim ** (a / a[-1]); e = np.stack([cx + r * np.sin(a), cy + r * np.cos(a)], 1); s = np.concatenate([f.suave([(0, y0), (cx * .12, y0 + (topo - y0) * .48), (cx * .52, topo - (topo - y0) * .10), (cx, topo)], 60)[:-1], e]); s = f.reparte(s, n) if n > 60 else s[np.unique(np.concatenate([np.linspace(0, 58, 4).astype(int), 59 + np.round(199 * np.linspace(0, 1, n - 4) ** .8).astype(int)]))]
    C = np.stack([P0[0] + d[0] * s[:, 0], s[:, 1], P0[1] + d[1] * s[:, 0]], 1); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); tt = L_ / L_[-1]; esc = np.stack([np.interp(tt, [0, .25, .5, 1], [.55, .85, 1, .62]), np.interp(tt, [0, .5, 1], [.9, 1, .55])], 1); return C, np.array([d[1], 0, -d[0]]), esc, d, np.array([P0[0] + d[0] * cx, cy, P0[1] + d[1] * cx])


def secao(w, g, canal=.40):
    """A band's section (across, out): two round rims, a hollow between. → (dense, the light one's six points)."""
    x = np.linspace(-1, 1, 45); a = np.abs(x); to = 1 - canal * 2 * np.sqrt(np.clip(1 - (a / .74) ** 2, 0, 1)) - .8 * np.clip((a - .87) / .13, 0, 1) ** 2; S = np.concatenate([np.stack([x, to], 1), np.array([(1, -.7), (.92, -1), (0, -1.0), (-.92, -1), (-1, -.7)])]); q = np.array([(-1, .9), (0, 1 - 1.5 * canal), (1, .9), (1, -1), (-1, -1)]); return S * [w / 2, g / 2], q * [w / 2, g / 2]


def varre_fora(sec, C, up, esc):
    m = f.varre(sec, C, escala=esc, up=up); T = m.tri(); g = m.V[T].mean(1); n = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]); vol = (g * n).sum()
    return m if vol > 0 else f.Malha(m.V, T[:, ::-1], m.A, m.uv)


def _capitel(fino=1.0):
    """The Corinthian capital: the bell and its beads, two orders of eight leaves, eight stalks each with a scroll to the corner and one to the middle,
    the hollow-sided abacus and its flowers."""
    w8 = TAU / 8; p = []; add = lambda *a, **k: p.append(Peca(*a, modelo='capitel', **k)); G8 = f.giros(8); mei = [mat(rot_y(w8 / 2)) @ M for M in G8]
    # the bell, an eighth
    P, C = f.perfil(('p', R1, 0), ('p', R1, .006), ('c', R1 + .012, .018, .15, 2), ('r', R1 + .012, .046, .5, 4), ('p', R1 + .002, .048), ('p', R1 + .010, .30), ('p', R1 + .022, .56), ('p', R1 + .055, .72), ('p', R1 + .092, .790), ('r', R1 + .092, .826, .5, 3), ('p', R1 + .02, .830), h=.0014); CO = f.contas(512, 256)
    def rb(U, V, an, y): k = (y > .018) & (y < .046); H = le_img(CO, an / TAU * 32, np.clip((y - .018) / .028, 0, 1), 1.0, 1.0) * k; lb = (y > .790) & (y < .8265); return (H - .5) * .012 * k, dict(ouro=np.maximum(k, lb) * 1.0)
    add('sino', f.torno(P, 260, rb, (-w8 / 2 - .03, w8 / 2 + .03)), f.torno_leve(np.concatenate([C[:1], C[2:7:2], C[7:8], C[9:]]), 3, (-w8 / 2, w8 / 2)), G8, id=3, gaiola=.016, peso=.7)
    # the leaves: the lower ones between the faces' middles and the corners, the upper on them
    q = [(R1 + .020, .040), (R1 + .030, .14), (R1 + .042, .24), (R1 + .080, .322), (R1 + .132, .352), (R1 + .176, .330), (R1 + .186, .288)]; L = np.linalg.norm(np.diff(f.suave(q, 300), axis=0), axis=1).sum(); al, lv = folha_solta(.276, L, q, 4, quinas=30, miolo=5, lado=.034); add('folha-1', al, lv, mei, id=4, gaiola=.018)
    q = [(R1 + .014, .040), (R1 + .022, .22), (R1 + .034, .40), (R1 + .060, .52), (R1 + .112, .592), (R1 + .176, .612), (R1 + .224, .582), (R1 + .232, .535)]; L = np.linalg.norm(np.diff(f.suave(q, 300), axis=0), axis=1).sum(); al, lv = folha_solta(.276, L, q, 5, quinas=34, miolo=5, lado=.034); add('folha-2', al, lv, G8, id=5, gaiola=.018)
    # a stalk and its two scrolls, eight times (four, and their mirror)
    a = w8 / 2; b0 = np.array([math.sin(a), math.cos(a)]); P0 = b0 * (R1 + .050); al, lv = [], []; F1 = [np.eye(4), f.ESPELHO]; ve = [M @ E for M in f.giros(4) for E in F1]
    for (P1, y0, topo, ro, vo, w_, g_, n1, fim) in ((np.array([.462, .462]), .560, .822, .088, 1.45, .070, .034, 16, .26), (np.array([.052, .452]), .565, .775, .062, 1.35, .052, .026, 12, .26)):
        S, s0 = secao(w_, g_); C, up, esc, d, c = _voluta(P0, P1, y0, topo, ro, vo, w_, g_, 260, fim); al.append(varre_fora(S, C, up, esc)); ol = ro * fim * 1.05; Q = rot_y(math.atan2(up[0], up[2])); al.append(f.barro([u(f.Ellipsoid(v3(0, 0, 0), (ol, ol, w_ * .44)))], .002, it=1).r(Q).t(*c)); dc = np.array([(0, w_ * .17), (ro * .93, w_ * .17), (ro * .93, -w_ * .17), (0, -w_ * .17)]); al.append(f.torno(dc, 60).r(rot_x(q_)).r(Q).t(*c))
        # (light: the band as far as its crown, then the scroll a coin whose faces take the turns)
        j = np.round(np.linspace(0, int(np.argmax(C[:, 1])), 5)).astype(int); b_ = varre_fora(s0, C[j], up, esc[j]); lv.append(f.Malha(b_.V, b_.tri(), uv=b_.uv)); k = np.linspace(0, TAU, n1, endpoint=False); re = ro + g_ * .42; wm = w_ * .49; an_ = np.stack([re * np.sin(k), re * np.cos(k)], 1); V = np.concatenate([np.c_[an_, np.full(n1, wm)], np.c_[an_, np.full(n1, -wm)], [[0, 0, wm * .9], [0, 0, -wm * .9]]]); i = np.arange(n1); i2 = (i + 1) % n1
        for F_ in (np.stack([i2, i, np.full(n1, 2 * n1)], 1), np.stack([i + n1, i2 + n1, np.full(n1, 2 * n1 + 1)], 1)): lv.append(f.enxuga(f.Malha(V, F_, uv=V[:, :2])).r(Q).t(*c))
        ii = np.arange(n1 + 1) % n1; aro = f.grade(np.stack([V[ii], V[ii + n1]], 1), uv=np.stack(np.meshgrid(np.arange(n1 + 1) / n1 * TAU * re, [0, 2 * wm], indexing='ij'), -1)); aro = f.Malha(aro.V, aro.tri(), uv=aro.uv); g = np.cross(aro.V[aro.F[:, 1]] - aro.V[aro.F[:, 0]], aro.V[aro.F[:, 2]] - aro.V[aro.F[:, 0]]); aro = aro if (g * aro.V[aro.F].mean(1) * [1, 1, 0]).sum() > 0 else f.Malha(aro.V, aro.F[:, ::-1], uv=aro.uv); lv.append(aro.r(Q).t(*c))
    c0 = lambda y, r: np.array([b0[0] * r, y, b0[1] * r]); T1 = [c0(.36, R1 + .022), c0(.46, R1 + .030), c0(.54, R1 + .042), c0(.585, R1 + .055)]; hs = f.varre(f.redonda(48, 1.0), f.suave(T1, 60), escala=np.interp(np.linspace(0, 1, 60), [0, .72, .80, .88, 1], [.019, .029, .036, .030, .040])[:, None], relevo=lambda U, V: .0022 * np.cos(V * 7)); al.append(fora(hs)); l_ = f.varre(f.redonda(6, 1.0), f.suave(T1, 4), escala=np.array([.019, .027, .034, .040])[:, None]); l_ = fora(l_); l_ = f.Malha(l_.V, l_.tri(), uv=l_.uv * [1, .03])
    dx = 0.0; out = []
    for m in lv + [l_]: m.uv = m.uv - m.uv.min(0) + [0, dx]; dx += np.ptp(m.uv[:, 1]) + .01; out.append(f.fecha_normais(f.Malha(m.V, m.tri(), uv=m.uv), 62))
    add('hastes', f.junta(*[m.marca(ouro=1) for m in al[:-1]], al[-1]), f.junta(*out), ve, id=6, gaiola=.012)
    # the abacus: a side, from one cut corner's middle to the other's
    pr = [(-.26, .8305), (0, .831), (0, .846), (.004, .848), (.030, .892), (.034, .896), (.034, .908), (.040, .910), (.052, .930), (.052, .950), (-.25, .950)]; pd = np.concatenate([f.reparte(np.array(pr[a_:b_ + 1]), n_)[1 if a_ else 0:] for a_, b_, n_ in ((0, 1, 60), (1, 2, 12), (2, 3, 4), (3, 4, 34), (4, 5, 5), (5, 6, 10), (6, 7, 5), (7, 8, 20), (8, 9, 16), (9, 10, 60))]); OV = f.ovos(256, 256, .8)
    def lado_(Q, xs, rel=False):
        ou = np.zeros((len(xs), len(Q))); V = np.zeros((len(xs), len(Q), 3)); U = np.zeros((len(xs), len(Q), 2)); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        for j, (o, y) in enumerate(Q):
            xe, ze, zm = .452 + o * .55, .512 + o * .80, .398 + o; k = np.clip(np.abs(xs), 0, 1); x = np.sign(xs) * k * xe; z = zm + (ze - zm) * k ** 2.0; m = np.abs(xs) > 1; me = (xe + ze) / 2; q = np.clip(np.abs(xs) - 1, 0, 1); x = np.where(m, np.sign(xs) * (xe + (me - xe) * q), x); z = np.where(m, ze + (me - ze) * q, z); e = 0
            if rel and .850 < y < .892 and o >= 0: H = le_img(OV, x * 15, np.full(len(xs), (y - .850) / .042), 1.0, 1.0) * passo(1.0, .97, np.abs(xs)); e = (H - .3) * .012 * passo(1.0, .97, np.abs(xs)); ou[:, j] = passo(.5, .62, H)
            V[:, j] = np.stack([x, np.full(len(xs), y), z + e], 1); U[:, j] = np.stack([x * 1.05, np.full(len(xs), l[j])], 1)
        ou[:, [j for j, (o, y) in enumerate(Q) if .8965 < y < .9075]] = 1; return f.grade(V, uv=U, A=dict(ouro=ou.ravel()))
    add('abaco', lado_(pd, np.concatenate([[-2], np.linspace(-1.5, 1.5, 700), [2]]), True), f.fecha_normais(lado_(np.array([pr[k] for k in (0, 1, 2, 4, 6, 9, 10)]), np.array([-2, -1, -.66, -.33, 0, .33, .66, 1, 2.0])), 40), f.giros(4), id=7, gaiola=.016)
    # its flower: a rose of acanthus
    px = .0004; n = int(.17 / px); X, Y = np.meshgrid((np.arange(n) + .5) * px - .085, .085 - (np.arange(n) + .5) * px); r = np.hypot(X, Y); an = np.arctan2(X, Y); H = np.zeros((n, n)); D = np.full((n, n), -1.0)
    for c_, (m, R, w_, al_, ph) in enumerate(((6, .082, .056, .010, 0), (6, .058, .044, .020, .5), (6, .034, .028, .028, 0))):
        for i in range(m): d, tt, b = f._petala(X, Y, 0, 0, (i + ph) * TAU / m, R, w_, .68); k = al_ + f.domo(d, .006) * .008 + .010 * tt ** 2 - .0060 * np.exp(-(b / .0030) ** 2) * passo(.1, .3, tt) - .003 * np.abs(np.cos(b / w_ * math.pi * 3.5)); H = np.where(d > 0, np.maximum(k, H * (H > k)), H); D = np.maximum(D, d)
    H = np.maximum(H, np.sqrt(np.clip(.012 ** 2 - r ** 2, 0, 1)) + .034 * (r < .012)); D = np.maximum(D, .03 - r); al, lv = f.recorte(nd.gaussian_filter(H, 1.2), nd.gaussian_filter(D, 1.5), .17, .17, .020, quinas=24, miolo=7, passo_=px * 1.5, verso=False); M = mat(t=(0, .806, .434)); add('flor', al.marca(ouro=1).move(M), f.fecha_normais(lv, 80).move(M), f.giros(4), id=8, gaiola=.020); return p


def _coluna(tam):
    t0 = time.time(); w = TAU / CAN; n = 12; aa = np.linspace(-w * .3, n * w + w * .3, 1500); ys = np.unique(np.concatenate([np.linspace(0, .16, 90), np.linspace(.16, 1.24, 60), np.linspace(1.24, 1.42, 110), np.linspace(1.42, 3.84, 90), np.linspace(3.84, 4.0, 90)])); X, Y = np.meshgrid(aa, ys, indexing='ij'); r = raio(Y) + canelura(X, Y); alta = f.grade(np.stack([r * np.sin(X - n * w / 2), Y, r * np.cos(X - n * w / 2)], -1))
    lv = f.fecha_normais(fuste_leve(LINHAS, SEG), 80); fu = Peca('fuste', alta, lv, f.giros(2), id=9, gaiola=.03, lugar=(0, 0, FU, 1), angulo=80, modelo='fuste'); outras = _base() + _capitel(); dens = f.empacota(outras, tam, 5, (FU + .012, 0, 1, 1)); f.empacota([fu], tam)
    print('  densidade %.0f pontos/m, %.0f s' % (dens, time.time() - t0), {q.nome: len(q.leve.tri()) * len(q.vezes) for q in outras}, flush=True); m = f.grava([fu, *outras], tam, ('ouro',), ao_longe=.4); return outras, m, dens
FU = .24; LINHAS = (0, .095, 1.30, 2.60, 3.905, 4.0)


def pavonazzetto(T, P=None, s=0, forca=1.0):
    """The Phrygian marble: white clouds of crystal broken by a purple that runs in rivers and threads between them."""
    P = T.P if P is None else P; est = np.float32([1, .62, 1]); Q = P * est; w = np.stack([t.ruido(Q, .55, s + 1 + k, 3) for k in range(3)], -1) - .5; fr = np.stack([t.ruido(P, .055, s + 20 + k, 3) for k in range(3)], -1) - .5; q = Q + w * .50 + fr * .050  # (fr: the ragged, broken edge of a vein)
    n1 = np.abs(t.ruido(q, .62, s + 5, 2) - .5); larg = .012 + .030 * passo(.35, .75, t.ruido(Q, .30, s + 13, 2)); rio = passo(1.0, .62, n1 / larg); beira = np.exp(-((n1 / larg - .92) / .16) ** 2); n2 = np.abs(t.ruido(q + 3.1, .26, s + 7, 2) - .5); fio = passo(.0125, .0035, n2); n3 = np.abs(t.ruido(q + 7.7, .115, s + 9, 2) - .5); tr = passo(.020, .005, n3)
    area = passo(.40, .60, t.ruido(Q, .9, s + 11, 2)); mancha = passo(.36, .68, t.ruido(P + fr * .04, .075, s + 12, 4)); junto = passo(.16, .02, n1); k = np.clip(rio * (.42 + .40 * mancha) + beira * .34 + fio * (.30 + .45 * area) + tr * (.10 + .55 * junto), 0, 1) * forca; b = t.lin(K['pavonazzetto']) * .92 * (1 + (t.ruido(P, .22, s + 3, 4)[..., None] - .5) * .26); cris = passo(.50, .72, t.ruido(P + fr * .03, .11, s + 14, 3)) * (1 - rio); b = b * (1 - .10 * cris[..., None] * np.float32([.6, 1.0, .7]))
    c = t.mist(b, t.lin(K['veio']) * (.62 + .8 * t.ruido(P, .035, s + 4, 3)[..., None]), k * .92); c = t.mist(c, t.lin('#b98a5e'), fio * (1 - area) * .40); c = c * (1 - .12 * (t.ruido(P, .010, s + 6, 2)[..., None] - .5))
    return c.astype(np.float32), .42 + .10 * (t.ruido(P, .09, s + 7, 3) - .5) - .06 * k + .25 * T.fundo, 0.0, (t.ruido(P, .02, s + 8, 2) - .5) * np.float32(.00015)


@feito
def coluna(tam=2048):
    outras, m, dens = assado('coluna', lambda: _coluna(tam)); k = int(round(FU * tam)); U, V = np.meshgrid((np.arange(k) + .5) / k * TAU, (1 - (np.arange(tam) + .5) / tam) * HF); m['P'][:, :k] = np.stack([.22 * np.cos(U), V, .22 * np.sin(U)], -1) + 5; T = t.Tela(m, dens)  # (the strip in a space that closes on itself round the shaft: half of it, twice)
    fus = T.id(9); ou = T['ouro'] * (1 - fus); T.poe(t.marmore(T, K['marmore'], '#a79c90', .5, .35, .48, .5)); pv, *re = pavonazzetto(T, forca=.62); pv = np.array(pv); pv[:, :k] *= (1 - .30 * (.5 - .5 * np.cos(12 * U)) ** 1.5 * passo(.02, .12, V) * passo(HF - .02, HF - .12, V))[..., None].astype(np.float32); T.poe((pv, *re), fus);  # (its veins quiet, its hollows a shade deeper: the flutes are what is read from the door)
    T.suja('#3b2a22', .85, .14, np.where(ou > .5, .25, 1)); T.gasta(.45, 1.10); T.poe(t.ouro(T, rug=.36, falha=.03), ou); tex = T.fim(ao=.92)
    def fmod(rows, sg): a = f.fecha_normais(fuste_leve(rows, sg), 80); a.uv = a.uv * [FU / (12 * TAU / CAN * R0), 1 / HF]; o = f.junta(*[a.move(M) for M in f.giros(2)]); o.V[:, 1] /= HF; o.N = nrm(o.N * [1, HF, 1]); return o.V, o.N, o.uv, o.tri()
    b = [q for q in outras if q.modelo == 'base']; c = [q for q in outras if q.modelo == 'capitel']; guarda('coluna', dict(coluna=dict(t=tex)), {'coluna-base': f.lods(b), 'coluna-fuste': [fmod(LINHAS, SEG), fmod((0, 1.33, 4.0), SEG0)], 'coluna-capitel': f.lods(c)})



# ------------------------------ the throne ------------------------------
E = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, R), k)
C2 = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)
TB = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)


def garra(e=1.0, z0=0.0, y0=0.0):
    """A lion's foot planted, its four toes with their claws out: its heel at (0, y0, z0), .13 wide, .10 high, .20 long at e = 1. → prims."""
    Q = lambda x, y, z: (x * e, y0 + y * e, z0 + z * e); P = [E(Q(0, .046, .040), (.056 * e, .044 * e, .070 * e), 0), E(Q(0, .078, .004), (.042 * e, .052 * e, .046 * e), .03 * e)]
    for k in (-1.5, -.5, .5, 1.5):
        x = k * .0290; z = .104 + (.018 if abs(k) < 1 else 0); P += [E(Q(x * .92, .050, z - .012), (.0175 * e, .026 * e, .036 * e), .010 * e), E(Q(x, .030, z + .018), (.0180 * e, .024 * e, .026 * e), .007 * e), C2(Q(x * 1.02, .026, z + .036), Q(x * 1.04, .004, z + .054), .0082 * e, .0022 * e, .003 * e)]
    for k in (-1, 0, 1): x = k * .0290; P += [tira(f.Tubo([Q(x * .8, .088, .050), Q(x * .95, .066, .102), Q(x, .016, .146)], .0042 * e), .008 * e)]
    return P


def escamas(m, C, n, voltas, alto, onde, sent=1):
    """Feathers like scales carved on a round body: n rows along its middle line C, voltas a turn, alto metres; onde(V) how much (0..1)."""
    from scipy import spatial; V = m.V; C = f.reparte(f.suave(C, 200), 400); d, j = spatial.cKDTree(C).query(V); Tn = nrm(np.gradient(C, axis=0)); B = np.array([1., 0, 0]); N2 = np.cross(Tn[j], B); q = V - C[j]; an = np.arctan2(q @ B, (q * N2).sum(1)); fi = (j / 400 if sent > 0 else 1 - j / 400) * n; fr = np.floor(fi); la = (an / TAU * voltas + .5 * (fr % 2)) % 1 - .5; e = fi % 1; b = e - 1.9 * la * la  # (each scale a tongue, its point toward the row's end)
    k = np.where(b > 0, 1 - .75 * b, .22); k = k - .18 * np.exp(-(la / .06) ** 2) * (b > .1); return (k - .5) * alto * onde(V)


def grifo_romano(h=.0026):
    """The griffin that is an arm and a leg of the throne, facing +Z, its middle at x = 0: one great lion's foot, the breast rising out of a cup of acanthus,
    a neck of feathers, the eagle's head with its hooked beak, its ears laid back, a crest of locks. The floor at y 0, its brow at .93."""
    L = [(0, .430, .250), (0, .540, .268), (0, .640, .262), (0, .730, .276), (0, .800, .312), (0, .850, .336)]; P = [TB(L, [.066, .094, .087, .070, .057, .050], n=60), E((0, .560, .230), (.084, .130, .120), .05), E((0, .470, .160), (.070, .110, .130), .06)]
    P += garra(1.0, .285) + [TB([(0, .07, .298), (0, .15, .290), (0, .27, .312), (0, .36, .300), (0, .45, .270)], [.050, .043, .058, .070, .070], .025, n=110), TB([(0, .12, .262), (0, .19, .245), (0, .27, .262)], [.012, .017, .010], .02)]
    for s_ in (1, -1): P += [TB([(.034 * s_, .36, .320), (.036 * s_, .25, .342), (.026 * s_, .15, .318)], [.016, .017, .008], .018), E((.048 * s_, .600, .270), (.042, .090, .070), .04)]
    # the head: a broad flat crown, a ledge over the eye, the beak a hook as deep as the skull
    H = [E((0, .868, .352), (.050, .048, .062), .02), E((0, .884, .372), (.043, .030, .050), .02), TB([(0, .878, .392), (0, .874, .436), (0, .846, .470), (0, .812, .474)], [.034, .0275, .0165, .0028], .012, n=30), TB([(0, .838, .378), (0, .824, .420), (0, .818, .444)], [.024, .0155, .005], .008)]
    for s_ in (1, -1):
        H += [TB([(.020 * s_, .900, .418), (.044 * s_, .898, .386), (.050 * s_, .880, .344)], [.0075, .0125, .008], .007), tira(f.Ellipsoid(v3(.050 * s_, .874, .386), (.012, .0135, .019)), .004), u(f.Sphere(v3(.0375 * s_, .873, .386), .0150), .001), TB([(.0475 * s_, .8595, .404), (.0520 * s_, .8585, .386), (.0490 * s_, .8620, .368)], [.003, .005, .003], .003), TB([(.030 * s_, .846, .408), (.044 * s_, .838, .384), (.046 * s_, .836, .356)], [.006, .010, .012], .010)]
        H += [TB([(.034 * s_, .894, .332), (.050 * s_, .922, .296), (.051 * s_, .938, .246)], [.0150, .0165, .0020], .008), tira(f.Tubo([(.045 * s_, .908, .338), (.061 * s_, .927, .304), (.055 * s_, .936, .266)], [.005, .0085, .002]), .003), tira(f.Tubo([(.024 * s_, .848, .400), (.022 * s_, .842, .432), (.010 * s_, .834, .462)], [.0030, .0042, .0020]), .003), tira(f.Sphere(v3(.0225 * s_, .866, .440), .0045), .003)]
    m = f.barro(P + H, h, it=2); V = m.V; m = m.desloca(escamas(m, L, 21, 17, .0062, lambda V: passo(.455, .50, V[:, 1]) * passo(.835, .800, V[:, 1] + (V[:, 2] - .33) * .35) * passo(.10, .16, V[:, 2]), -1)); V = m.V; bico = passo(.400, .408, V[:, 2] - .10 * (V[:, 1] - .85)) * passo(.80, .805, V[:, 1]); q = np.linalg.norm(np.abs(V) - [.0375, .873, .386], axis=1); olho = passo(.0166, .0158, q); un = 0 * V[:, 0]
    for k in (-1.5, -.5, .5, 1.5): z = .285 + .104 + (.018 if abs(k) < 1 else 0); un = np.maximum(un, passo(.0195, .0165, np.linalg.norm((V - [k * .0300, .014, z + .046]) * [1.3, 1, 1], axis=1)))
    m.marca(ouro=np.maximum(bico, un), olho=olho); out = [m]
    # the crest: locks that stand along the nape and curl back; the ruff where the feathers end behind the cheek
    nap = f.suave([(0, .925, .325), (0, .872, .272), (0, .800, .232), (0, .715, .196), (0, .640, .170)], 60)
    for fila, (x0, n, l) in enumerate(((0, 9, .078), (.020, 8, .066), (-.020, 8, .066))):
        for i in range(n):
            a = (i + (.5 if fila else .2)) / n * 58; c = np.array([np.interp(a, np.arange(60), nap[:, k]) for k in range(3)]) + [x0, 0, 0]; j = int(min(a, 57)); tg = nrm(nap[j + 1] - nap[j]); no = np.array([0, -tg[2], tg[1]]); no = no if no[2] < 0 or no[1] > .5 else -no; no = nrm(no + [np.sign(x0) * .55, 0, 0]); p_ = [c - no * .012, c + no * l * .45 + tg * l * .10, c + no * l * .74 + tg * l * .45, c + no * l * .62 + tg * l * .86]; out.append(f.varre(f.redonda(16, 1.0), f.suave(p_, 40), escala=np.stack([.017 * np.interp(np.linspace(0, 1, 40), [0, .35, .75, 1], [.75, 1, .62, .06])] * 2, 1), relevo=lambda U, V: .0014 * np.cos(V * 5)).marca(ouro=1))
    # the cup of leaves the breast rises from
    for a, w, l, y0 in ((0, .135, .185, .325), (.95, .115, .165, .335), (-.95, .115, .165, .335), (1.8, .10, .15, .345), (-1.8, .10, .15, .345)):
        al, _ = folha_solta(w, l, [(.066, 0), (.080, l * .35), (.098, l * .72), (.122, l * .86), (.132, l * .78)], 3, esp=.008, fundo=.010, px=.0007, lado=.0, borda=.0028); out.append(al.r(rot_y(a) @ np.diag([1, 1, 1.0])).t(0, y0, .252 + .012 * math.cos(a)))
    return f.junta(*out)


def aguia(h=.0024):
    """The eagle, gilded bronze, .42 from its feet to its crown, facing +Z, its head turned to its right: legs in their feathers, the talons closed on a globe, the fan of
    its tail. Its feet at y 0. → high mesh (its wings are pieces of their own, from the shoulders (±.070, .27, −.012))."""
    ey = [(0, .070, -.040), (0, .150, -.018), (0, .235, .004), (0, .300, .012), (0, .345, .014)]; P = [TB(ey, [.046, .068, .076, .050, .037], n=50), E((0, .215, .034), (.062, .085, .052), .05)]
    for s_ in (1, -1):
        P += [E((.068 * s_, .262, -.006), (.032, .058, .042), .04), TB([(.048 * s_, .130, .010), (.052 * s_, .070, .028), (.050 * s_, .030, .030)], [.045, .033, .017], .02), TB([(.050 * s_, .034, .030), (.050 * s_, .010, .034)], [.0125, .012], .006)]
        for a in (-.55, 0, .55): d = np.array([math.sin(a), 0, math.cos(a)]); c = np.array([.050 * s_, .006, .034]); P += [TB([c, c + d * .026 + [0, .006, 0], c + d * .048 + [0, -.006, 0]], [.0090, .0085, .0070], .004), TB([c + d * .048 + [0, -.004, 0], c + d * .062 + [0, -.014, 0], c + d * .066 + [0, -.030, 0]], [.0065, .0045, .0012], .003)]
    M = mat(rot_y(-.95), (0, .352, .014)); H = [E((0, .012, .006), (.036, .037, .046), 0), E((0, .024, .016), (.032, .020, .036), .012), TB([(0, .016, .036), (0, .014, .066), (0, -.006, .087), (0, -.027, .089)], [.0225, .0185, .0120, .0036], .008, n=24), TB([(0, -.010, .032), (0, -.018, .058), (0, -.022, .070)], [.016, .0095, .003], .006)]
    for s_ in (1, -1): H += [TB([(.014 * s_, .034, .052), (.030 * s_, .032, .032), (.034 * s_, .020, .004)], [.0050, .0085, .005], .005), tira(f.Ellipsoid(v3(.034 * s_, .015, .030), (.008, .0095, .013)), .003), u(f.Sphere(v3(.0260 * s_, .015, .030), .0100), .001), tira(f.Tubo([(.018 * s_, -.002, .044), (.016 * s_, -.006, .068), (.007 * s_, -.013, .082)], [.0020, .0030, .0015]), .002)]
    def penas(V): c = (V - M[:3, 3]) @ M[:3, :3]; olho = np.linalg.norm(np.abs(c) - [.030, .015, .030], axis=1); return passo(.050, .075, V[:, 1]) * np.where(V[:, 1] > .325, .55 * passo(.034, .022, c[:, 2]) * passo(.016, .024, olho), 1)  # (to the crown, but not on her face)
    m = f.barro(P + [f.Movido(H, M).set('u', .022)], h, it=2); m = m.desloca(escamas(m, ey, 17, 17, .0062, penas, -1)); out = [m]
    for i in range(9):  # (the tail, a fan down behind)
        a = (i - 4) * .115; o = f.grosso(f.pena(.205 - .012 * abs(i - 4), .040, curva=.0, arco=-.02), (26, 7), .006); out.append(o.r(rot_z(math.pi + a)).t(0, 0, .0022 * (4 - abs(i - 4))).r(rot_x(-.30)).t((i - 4) * .0035, .098, -.062))
    return f.junta(*out)


def _coroa(R=.222, n=26, h=.0011):
    """The wreath: a round stem of laurel, leaves in threes lying along it from the knot below to the jewel above, berries between, ribbons that fall in two waves."""
    out = []; px = .0004; w, l = .034, .084; X, Y = np.meshgrid(np.arange(int(w * 1.1 / px)) * px - w * .55, l * 1.02 - np.arange(int(l * 1.04 / px)) * px); d, tt, b = f._petala(X, Y, 0, 0, 0, l, w, .5); H = np.where(d > 0, .004 * (1 - (b / (w * .5)) ** 2) - .0028 * np.exp(-(b / .0016) ** 2) + .0010 * np.sin((tt * 9 - np.abs(b) * 260) * TAU * .5), 0); al, _ = f.recorte(H, d, w * 1.1, l * 1.04, .0030, quinas=20, miolo=4, passo_=px * 1.6)
    for s_ in (1, -1):
        for i in range(n):
            f_ = (i + .3) / n; a = math.pi - f_ * (math.pi - .10); k = i % 3; sai = (-.36, .36, 0)[k]; r = R + (-.012, .012, 0)[k]; e = 1.08 - .35 * abs(f_ - .45); m = al.s(e).r(rot_x(.17 if k == 2 else .10)).r(rot_z(sai)).r(rot_z(math.pi / 2)).t(0, 0, .010 + .006 * (k == 2)); out.append(m.move(mat(rot_z(-a), (r * math.sin(a), r * math.cos(a), 0))).move(np.eye(4) if s_ > 0 else f.ESPELHO))
            if k == 2 and i % 2 == 0: g = a - .06; out.append(f.barro([u(f.Sphere(v3(0, 0, 0), .0085))], .0022, it=1).t(s_ * (R + .020 * (1 if i % 4 else -1)) * math.sin(g), (R + .020 * (1 if i % 4 else -1)) * math.cos(g), .020))
    an = np.linspace(0, TAU, 160, endpoint=False); out.append(f.varre(f.redonda(12, .011), np.stack([R * np.sin(an), R * np.cos(an), 0 * an + .004], 1), fecha=True)); out.append(f.barro([u(f.Ellipsoid(v3(0, R, .018), (.026, .020, .018)))], .002, it=1)); out.append(f.barro([u(f.Ellipsoid(v3(0, -R, .016), (.030, .020, .018)))], .002, it=1))
    for s_ in (1, -1):
        q = np.linspace(0, 1, 110); c = np.stack([s_ * (.018 + .150 * q + .020 * np.sin(q * 9.5)), -R - .008 - .075 * q - .020 * np.sin(q * 9.5 + .6), .012 + .006 * np.cos(q * 9.5)], 1); out.append(varre_fora(np.array([(-1, -1), (0, -.8), (1, -1), (1, 1), (.75, .55), (0, .35), (-.75, .55), (-1, 1)]) * [.0145, .0030], c, (0, .55, .83), np.interp(q, [0, .2, 1], [.7, 1, 1.25])[:, None]))
    a = np.linspace(0, TAU, 720); q = np.linspace(-1, 1, 40); S = np.stack([.043 * q, .0125 * np.sqrt(np.clip(1 - np.abs(q) ** 2.2, 0, 1)) - .0065], 1); g = f.grade(np.stack([(R + S[None, :, 0]) * np.sin(a)[:, None], (R + S[None, :, 0]) * np.cos(a)[:, None], np.broadcast_to(S[None, :, 1], (720, 40))], -1)); g = g if g.normais()[:, 2].sum() > 0 else f.Malha(g.V, g.F[:, ::-1]); out.append(g)  # (the ground the leaves are tied on)
    return f.junta(*out).marca(ouro=1)


def _coroa_leve(R=.222):
    out = []; a = np.linspace(0, TAU, 44, endpoint=False); sec = np.array([(-.043, .000), (-.022, .017), (.0, .024), (.022, .017), (.043, .000)])
    P = np.stack([np.stack([(R + s) * np.sin(a), (R + s) * np.cos(a), np.full(44, z)], 1) for s, z in sec], 1); m = f.grade(np.concatenate([P, P[:1]]), uv=np.stack(np.meshgrid(np.linspace(0, TAU * R, 45), np.linspace(0, .10, 5), indexing='ij'), -1)); m = m if m.normais()[:, 2].sum() > 0 else f.Malha(m.V, m.F[:, ::-1], uv=m.uv); out.append(m)
    for s_ in (1, -1):
        q = np.linspace(0, 1, 12); c = np.stack([s_ * (.018 + .150 * q + .020 * np.sin(q * 9.5)), -R - .008 - .075 * q - .020 * np.sin(q * 9.5 + .6), .016 + .006 * np.cos(q * 9.5)], 1); w = np.interp(q, [0, .2, 1], [.7, 1, 1.25]) * .0165; up = nrm(np.array([0, .55, .0])); P = np.stack([c - up * w[:, None], c + up * w[:, None]], 1); g = f.grade(P, uv=np.stack(np.meshgrid(q * .2, [0, .033], indexing='ij'), -1) + [0, .12 + .04 * (s_ > 0)]); g = g if g.normais()[:, 2].sum() > 0 else f.Malha(g.V, g.F[:, ::-1], uv=g.uv); out.append(g)
    return f.fecha_normais(f.junta(*[f.Malha(m.V, m.tri(), uv=m.uv) for m in out]), 80)


def rinceau(w=.80, h=.25, px=.0006):
    """The front of the seat: from a cup of acanthus in the middle two stems of vine wind out to each side, a rose in every turn. → (H metres, inside mask of the relief)."""
    nx, ny = int(w / px), int(h / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px - w / 2, h - (np.arange(ny) + .5) * px); x = np.abs(X); H = np.zeros((ny, nx)); c = h / 2; r0 = h * .36
    def fio(L, r, alto=.013):
        nonlocal H; H = np.maximum(H, risco(x, Y, np.asarray(L), r) * alto)
    def folha_(o, a, l, la, alto=.012):
        nonlocal H; d, tt, b = f._petala(x, Y, o[0], o[1], a, l, la, .55); k = f.domo(d, la * .3) * alto * (.55 + .45 * tt) - .0045 * np.exp(-(b / (la * .10)) ** 2) * (d > 0) * passo(.05, .3, tt); H = np.where(d > 0, np.maximum(k, H * (H > k + .002)), H)
    cs = [h * .56, h * 1.36]
    for k, (cx, sg) in enumerate(zip(cs, (1, -1))):
        R = r0 * (1.04 - .06 * k); a = np.linspace(-1.9, TAU * 1.12, 150); rr = R * np.exp(-.21 * np.maximum(a + .0, 0)); L = np.stack([cx - rr * np.cos(a) * 1.0, c - sg * rr * np.sin(a)], 1); m = a > -1.2; fio(L[m], np.linspace(.0085, .0040, m.sum()))
        for j, q in enumerate((.35, 1.15, 1.95, 2.75, 3.55, 4.4)):
            p_ = np.array([np.interp(q, a, L[:, 0]), np.interp(q, a, L[:, 1])]); ou = nrm(p_ - [cx, c]); an = math.atan2(ou[0], ou[1]); folha_(p_, an + (-.95 if sg > 0 else .95), .046, .024); folha_(p_ - ou * .004, an + (math.pi - .8 if sg > 0 else math.pi + .8), .034, .018, .009)
        rs = np.hypot(x - cx, Y - c); ag = np.arctan2(x - cx, Y - c)
        for c_, (R_, al_) in enumerate(((.038, .010), (.023, .016))): d = R_ * (.80 + .20 * np.abs(np.cos((ag + c_ * .3) * 3.0))) - rs; H = np.where(d > 0, np.maximum(H * .0, f.domo(d, .006) * al_ - .003 * (np.abs(np.sin((ag + c_ * .3) * 3)) < .10) * (rs > .008)), H)
        H = np.maximum(H, f.domo(.008 - rs, .008) * .021)
    for a_, l, la in ((1.25, .070, .034), (.80, .090, .038), (.38, .105, .040), (0, .115, .044)): folha_((0, h * .10), a_, l * h / .25 * 1.35, la * 1.2, .015)
    fio([(.02, h * .22), (h * .16, h * .10), (h * .30, h * .20)], .0075); fio([(h * .90, h * .80), (h * .97, c), (h * 1.02, h * .20)], .006); return nd.gaussian_filter(H, .9), H > .0004


def _trono(tam):
    t0 = time.time(); p = []
    def add(n, alta, leve, vezes=None, id=1, modelo='trono', **k): k.setdefault('gaiola', .012); p.append(Peca(n, alta, leve, vezes, id=id, modelo=modelo, **k))
    OV, CO, FO, LO = f.ovos(256, 256, .8), f.contas(512, 256), f.folhas_agua(256, 256, .7), louros(); GX = .474; dois = [mat(t=(GX, 0, 0)), f.ESPELHO @ mat(t=(GX, 0, 0))]; cx = lambda w, h, d, faces='xXyYzZ', r=.004: f.fecha_normais(f.caixa(w, h, d, r, faces=faces), 50)
    # --- the plinth: a slab with a moulded edge
    def rp(fc, a, b): k = (np.abs(b) < .009) * (fc in 'xXzZ'); return -.0035 * k, dict(ouro=k * 1.0)
    add('soco', f.caixa_alta(1.20, .05, 1.0, .008, .004, rp), cx(1.20, .05, 1.0, 'xXYzZ', .008), [mat(t=(0, .025, 0))], peso=.55)
    # --- the griffins
    g = grifo_romano(.0026 if tam > 1024 else .004); g = g.t(0, .048, 0); lg = f.leve_de(g, 4500, .0046, angulo=64, peso=lambda V: np.where(V[:, 1] > .85, .25, np.where(V[:, 1] < .16, .45, 1.0))); add('grifo', g, lg, dois, id=2, gaiola=.018, peso=1.15); print('  grifo %.0f s' % (time.time() - t0), flush=True)
    # --- the sides: a slab, its outer face a field of porphyry in a frame of beads, the wing over it; the rail
    zd, z1 = -.42, .27; Ls, Hs = z1 - zd, .735
    def rs(fc, a, b):
        if fc != 'X': return 0 * a, {}
        d = np.minimum(Ls / 2 - np.abs(a), Hs / 2 - np.abs(b)); q = passo(.036, .040, d); k = (d > .024) & (d < .036); u_ = np.where(Ls / 2 - np.abs(a) < Hs / 2 - np.abs(b), b, a); H = le_img(CO, u_, np.clip((d - .024) / .012, 0, 1), .036, 1.0) * k; return -.012 * q + H * .005 - .002 * k, dict(porf=passo(.040, .042, d), ouro=k * 1.0)
    add('lado', f.caixa_alta(.092, Hs, Ls, .004, .003, rs, max_n=1400), cx(.092, Hs, Ls, 'xXzZ'), [M @ mat(t=(0, .05 + Hs / 2, (zd + z1) / 2)) for M in dois], id=1, peso=.75, gaiola=.016)
    aa, al_ = asa_plana(.70, 9, 8, esp=.016, quinas=96, miolo=14, enrola=-.16, larga=.86, px=.0006)
    B = np.stack([nrm(np.array([0, -1.0, -.16])), nrm(np.array([0, .16, -1.0])), np.array([1.0, 0, 0])], 1)  # (its height runs back, its feathers hang down, its face looks out)
    def so_frente(m): T = m.tri(); n_ = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]); q = n_[:, 2] > -.02 * np.linalg.norm(n_, axis=1); return f.enxuga(f.Malha(m.V, T[q], m.A, m.uv))
    aa, al_ = so_frente(aa), so_frente(al_); asa_M = mat(B, (.049, .690, .245))
    aa.marca(ouro=0); add('asa-lado', aa.move(asa_M), f.fecha_normais(al_, 70).move(asa_M), dois, id=3, gaiola=.045)
    sec = np.array([(-.050, .000), (-.058, .004), (-.060, .012), (-.056, .020), (-.0585, .026), (-.060, .034), (-.054, .042), (-.040, .046), (.040, .046), (.054, .042), (.060, .034), (.0585, .026), (.056, .020), (.060, .012), (.058, .004), (.050, .0)])
    zr = np.array([-.40, .262]); nz = np.linspace(0, 1, 400); Cz = np.stack([0 * nz, 0 * nz + .785, zr[0] + (zr[1] - zr[0]) * nz], 1); nar = np.sqrt(np.clip(1 - np.clip((Cz[:, 2] - .20) / .066, 0, 1) ** 2, .03, 1)); mk = lambda C, S, e: varre_fora(S, C, (1, 0, 0), np.stack([e, 0 * e + 1], 1)); sd = f.reparte(np.concatenate([sec, sec[:1]]), 130)[:-1]; ra = mk(Cz, sd, nar); ks = np.unique(np.searchsorted(Cz[:, 2], [-.40, .20, .225, .245, .257, .262]).clip(0, 399)); sl = sec[[0, 2, 5, 7, 8, 10, 13, 15]]; rl_ = mk(Cz[ks], sl, nar[ks]); y = ra.V[:, 1] - .785; ra.marca(ouro=passo(.0165, .0175, y) * passo(.0265, .0255, y)); add('braco', ra, f.fecha_normais(f.Malha(rl_.V, rl_.tri(), uv=rl_.uv), 50), dois, id=1, gaiola=.008)
    # --- the seat: the front's vine on porphyry in its frame, the slab with its eggs
    HR, MR = rinceau(); Wf, Hf = .866, .37
    def rf(fc, a, b):
        if fc != 'Z': return 0 * a, {}
        d = np.minimum(Wf / 2 - np.abs(a), Hf / 2 - np.abs(b)); q = passo(.046, .050, d); k = (d > .034) & (d < .046); u_ = np.where(Wf / 2 - np.abs(a) < Hf / 2 - np.abs(b), b, a); H = le_img(CO, u_, np.clip((d - .034) / .012, 0, 1), .036, 1.0) * k; r = le_img(HR.astype(np.float32), a + .40, b + .125, .80, .25, False) * (np.abs(a) < .40) * (np.abs(b) < .125); return -.016 * q + H * .005 - .002 * k + r, dict(porf=passo(.050, .052, d), ouro=np.maximum(k * 1.0, passo(.0012, .0024, r)))
    add('frente', f.caixa_alta(Wf, Hf, .06, .004, .0022, rf, max_n=1400), cx(Wf, Hf, .06, 'Z'), [mat(t=(0, .05 + Hf / 2, .245))], peso=1.1, gaiola=.024)
    PS = [('p', 0, 0), ('p', 0, .008), ('r', .020, .034, .30, 3), ('p', .024, .036), ('p', .024, .052), ('p', .0, .056)]; Pd, Pl = f.perfil(*PS, h=.0010); W2 = .85
    def lab(Q, xs, det=False):
        V = np.zeros((len(xs), len(Q), 3)); A_ = np.zeros((len(xs), len(Q))); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); e = np.zeros((len(xs), len(Q)))
        if det: Xs, Yq = np.meshgrid(xs, Q[:, 1], indexing='ij'); k = (Yq > .008) & (Yq < .034); H = le_img(OV, Xs, np.clip((Yq - .008) / .026, 0, 1), .0264, 1.0) * k; e = (H - .35) * .008 * k; A_ = np.where((Yq > .0365) & (Yq < .0515), 1, np.where(k, 0, 0))
        V[..., 0] = xs[:, None]; V[..., 1] = Q[:, 1]; V[..., 2] = Q[:, 0] + e; return f.grade(V, uv=np.stack(np.meshgrid(xs, l, indexing='ij'), -1), A=dict(ouro=A_.ravel()))
    add('labio', lab(Pd, np.linspace(-W2 / 2, W2 / 2, 1300), True), f.fecha_normais(lab(Pl, np.linspace(-W2 / 2, W2 / 2, 2)), 40), [mat(t=(0, .420, .278))], gaiola=.010); add('assento', f.caixa_alta(.866, .02, .74, .002, .03), cx(.866, .02, .74, 'Y', 0), [mat(t=(0, .466, -.075))], peso=.25, gaiola=.006)
    # --- the back: a slab under a round arch, the same before and behind; its frame of laurel, gilded, between fillets
    ya, Ra = 1.31, .52; arco = lambda R, n, y0=.05: np.concatenate([[(R, y0)], np.stack([R * np.cos(np.linspace(0, math.pi, n)), ya + R * np.sin(np.linspace(0, math.pi, n))], 1), [(-R, y0)]]); zc = -.44; mz = .058
    # the frame's section: across (its outer edge first), and out of the slab; half of it, before; the other half behind
    fr = [(0, 0), (0, .052), (.006, .058), (.012, .058), (.016, .052), (.020, .050), (.036, .060), (.058, .062), (.076, .054), (.080, .050), (.084, .053), (.092, .053), (.096, .046), (.108, .024)]; fr = np.array(fr); frd = np.concatenate([f.reparte(fr[a:b + 1], n)[1 if a else 0:] for a, b, n in ((0, 1, 20), (1, 4, 14), (4, 9, 70), (9, 12, 16), (12, 13, 16))]); cam = arco(1.0, 17)
    def quadro(S, n, det=False):
        R_ = Ra - S[:, 0]; al = np.linspace(0, math.pi, n); sob = np.linspace(.05, ya, 260 if det else 2)[:-1]; q = np.concatenate([np.stack([np.ones(len(sob)), sob, 0 * sob], 1), np.stack([np.cos(al), 0 * al + ya, np.sin(al)], 1), np.stack([-np.ones(len(sob)), sob[::-1], 0 * sob], 1)]); L_ = np.concatenate([sob - .05, ya - .05 + al * Ra, ya - .05 + math.pi * Ra + (ya - sob[::-1])]); X = q[:, :1] * R_[None]; Y = q[:, 1:2] + q[:, 2:3] * R_[None]; Z = np.broadcast_to(S[:, 1], X.shape).copy(); A_ = np.zeros(X.shape); lv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
        if det: meio = ya - .05 + math.pi * Ra / 2; s_ = np.broadcast_to(L_[:, None], X.shape); v_ = np.broadcast_to(S[:, 0], X.shape); k = (v_ > .0195) & (v_ < .0775) & (np.arange(len(S)) > 20); H = le_img(LO, np.abs(s_ - meio) * -1 / .085, np.clip((v_ - .0195) / .058, 0, 1), 1.0, 1.0) * k; Z = Z + (H - .30) * .0095 * k; A_ = np.maximum(k * 1.0, ((v_ > .0835) & (v_ < .0925)) * 1.0)
        return f.grade(np.stack([X, Y, Z], -1), vira=True, uv=np.stack([np.broadcast_to(L_[:, None], X.shape), np.broadcast_to(lv, X.shape)], -1), A=dict(ouro=A_.ravel()))
    vv = [mat(t=(0, 0, zc)), mat(rot_y(math.pi), (0, 0, zc))]; hi, lo = quadro(frd, 700, True), quadro(fr[[0, 1, 3, 5, 7, 9, 11, 13]], 29); sg = 1 if (hi.normais()[:, 2] > 0).mean() > .5 else -1
    if sg < 0: hi.F, lo.F = hi.F[:, ::-1], lo.F[:, ::-1]
    add('moldura', hi, f.fecha_normais(lo, 42), vv, gaiola=.012)
    # its field: porphyry in the lunette, the vine of the seat's front below, over the cushion, a band of gold leaves between
    Rf, yb = Ra - .106, .955
    def campo(X, Y):
        d = np.zeros_like(X); po = (Y > yb + .028) * 1.0; ou = np.zeros_like(X); k = np.abs(Y - yb) < .028; H = le_img(FO, X, np.clip((Y - yb + .020) / .040, 0, 1), .040, 1.0) * (np.abs(Y - yb) < .020); d = np.where(k, .006 + H * .007, d); ou = np.where(k, np.maximum(passo(.10, .22, H), (np.abs(Y - yb) > .0205) * 1.0), 0); po = np.where(k & (ou < .5), 1.0, po)
        b_ = Y < yb - .028; r = le_img(HR.astype(np.float32), X / .95 + .40, (Y - .787) / .95 + .125, .80, .25, False) * (np.abs(X) < .37) * (np.abs(Y - .787) < .117); d = np.where(b_, r * 1.1 - .004, d); po = np.where(b_, 1.0, po); ou = np.where(b_, passo(.0012, .0024, r), ou); return d, dict(porf=po, ouro=ou)
    nx, ny = 700, 1500; x = np.linspace(-1, 1, nx); yy = np.linspace(.05, ya + Rf, ny); XX, YY = np.meshgrid(x, yy, indexing='ij'); la = np.where(yy > ya, np.sqrt(np.clip(Rf ** 2 - (np.maximum(yy, ya) - ya) ** 2, 1e-6, None)), Rf); XX = XX * la[None]; d, A_ = campo(XX, YY); hi = f.grade(np.stack([XX, YY, d + .026], -1), A={k: v.ravel() for k, v in A_.items()})
    bo = np.concatenate([[(Rf, .05), (Rf, 1.0)], np.stack([Rf * np.cos(np.linspace(0, math.pi, 29)), ya + Rf * np.sin(np.linspace(0, math.pi, 29))], 1), [(-Rf, 1.0), (-Rf, .05)]]); V = np.concatenate([bo, [[0, 1.2]]]); n = len(bo); F = np.stack([np.arange(n), (np.arange(n) + 1) % n, np.full(n, n)], 1); lo = f.Malha(np.concatenate([V, np.full((n + 1, 1), .026)], 1), F, uv=V); add('campo', hi, f.fecha_normais(lo, 40), vv, gaiola=.018)
    add('coroa', _coroa().t(0, ya - .005, .028), _coroa_leve().t(0, ya - .005, .028), vv, id=5, gaiola=.024)
    # (in the wreath, the star of eight rays round a jewel)
    r = .118; n = 400; X, Y = np.meshgrid(np.linspace(-r, r, n), np.linspace(r, -r, n)); rr = np.hypot(X, Y); an = np.arctan2(X, Y); k8 = np.abs(((an / (TAU / 8)) + .5) % 1 - .5) * TAU / 8; k16 = np.abs(((an / (TAU / 8)) % 1) - .5) * TAU / 8; lar = lambda R, w, a: (w * (1 - rr / R)) * np.cos(a) - rr * np.sin(a); d1, d2 = lar(.112, .026, k8), lar(.080, .018, k16); D = np.maximum(np.maximum(d1, d2), .030 - rr); H = np.maximum(np.clip(d1, 0, .02) * .62 * (d1 > 0), np.clip(d2, 0, .02) * .45 * (d2 > 0)); H = np.where(rr < .030, .010 + .012 * np.sqrt(np.clip(1 - (rr / .030) ** 2, 0, 1)) - .006 * (np.abs(rr - .021) < .0022), H); al, lv = f.recorte(nd.gaussian_filter(H, .8), D, 2 * r, 2 * r, .010, quinas=32, miolo=6, passo_=.0010, verso=False); al.marca(ouro=np.where(np.hypot(al.V[:, 0], al.V[:, 1] - r) < .0195, 0, 1), porf=np.hypot(al.V[:, 0], al.V[:, 1] - r) < .0195); add('estrela', al.t(0, ya - .005 - r, .028), f.fecha_normais(lv, 50).t(0, ya - .005 - r, .028), vv, id=5, gaiola=.012)
    # --- the eagle on its globe, on a cup of leaves on the arch's crown
    y0 = ya + Ra; P, C = f.perfil(('p', .118, -.020), ('p', .118, .004), ('r', .118, .020, .5, 3), ('p', .100, .022), ('c', .052, .050, .3, 3), ('p', .058, .054), ('p', .058, .060), ('p', .040, .062), h=.001); add('pe-aguia', f.torno(P, 420, lambda U, V, a_, y: np.where((y > .0045) & (y < .0195), .004 * np.abs(np.cos(a_ * 20)), np.where((y > .024) & (y < .049), .0045 * np.abs(np.cos(a_ * 8)) ** .5, 0))).marca(ouro=1), f.torno_leve(C, 16), [mat(np.diag([1, 1, .62]), (0, y0, zc))], id=4)
    gl = f.torno(np.stack([np.sin(np.linspace(.02, math.pi - .02, 120)) * .070, .070 - .070 * np.cos(np.linspace(.02, math.pi - .02, 120))], 1), 260, lambda U, V, a_, y: -.0024 * (np.abs(y - .070) < .0030) + .0030 * ((np.abs(y - .070) > .0040) & (np.abs(y - .070) < .010))).marca(ouro=1); al = np.linspace(.15, math.pi - .15, 8); add('globo', gl, f.torno_leve(np.stack([np.sin(al) * .070, .070 - .070 * np.cos(al)], 1), 16, quina=80), [mat(t=(0, y0 + .052, zc))], id=4)
    ag = aguia(.0024 if tam > 1024 else .0036).marca(ouro=1); add('aguia', ag, f.leve_de(ag, 3400, .0042, angulo=64, peso=lambda V: np.where(V[:, 1] > .33, .3, np.where(V[:, 1] < .05, .5, 1.0))), [mat(t=(0, y0 + .186, zc))], id=4, gaiola=.010); print('  aguia %.0f s' % (time.time() - t0), flush=True)
    aa, al_ = asa_plana(.50, 9, 7, esp=.010, quinas=96, miolo=13, enrola=-.20, larga=1.25, px=.0005); W = mat(rot_y(-.26) @ rot_z(-.50) @ rot_x(-.10), (.062, y0 + .186 + .225, zc - .010)); add('asa', aa.marca(ouro=1).move(W), al_.move(W), [np.eye(4), f.ESPELHO], id=4, gaiola=.034)
    # --- the cushion, its cord, its tassels
    wa, da = .842, .66
    def alm(P): x, y, z = P.T; X, Z = np.abs(x) / (wa / 2), np.abs(z) / (da / 2); qn = (X ** 7 + Z ** 7) ** (1 / 7); hh_ = .064 * np.clip(1 - np.clip(qn, 0, 1.2) ** 3.4, 0, 1) ** .60 - .016 * np.exp(-((x / .22) ** 2 + (z / .18) ** 2)); an = np.arctan2(z / da, x / wa); ru = .0052 * np.sin(an * 28 + 2 * np.sin(an * 9)) * passo(.45, .95, qn) + .0022 * np.sin(x * 31 + 3 * np.sin(z * 17)) * passo(.2, .6, qn); return np.maximum((qn - 1) * da / 2, np.abs(y) - hh_ - ru) * .6
    co = f.barro([u(f.Custom(alm, ((-.46, -.085, -.36), (.46, .085, .36))))], .0034, it=1); an = np.linspace(0, TAU, 320, endpoint=False); cs, sn = np.cos(an), np.sin(an); r7 = (np.abs(cs) ** 7 + np.abs(sn) ** 7) ** (-1 / 7); L0 = np.stack([wa / 2 * r7 * cs, 0 * an, da / 2 * r7 * sn], 1); V = co.V; q = np.maximum(np.abs(V[:, 0]) - .320, np.abs(V[:, 2]) - .230); co.marca(ouro=np.maximum(passo(.0075, .0055, np.abs(q)), passo(.0030, .0018, np.abs(np.abs(q) - .0125)))); cd = f.varre(f.redonda(14, .0085), L0, fecha=True, up=(0, 1, 0), relevo=lambda U, V_: .0022 * np.sin((U / .013 + V_ / .0085) * 2)).marca(ouro=1); cima, corda = coxim_leve(wa, da, lambda x, z, q: .064 * np.clip(1 - np.clip(q, 0, 1.2) ** 3.4, 0, 1) ** .60 - .016 * np.exp(-((x / .22) ** 2 + (z / .18) ** 2)), 7, .0092)
    M = mat(t=(0, .532, -.030)); add('almofada', co, cima, [M], id=7, gaiola=.018, peso=.75); add('cordao', cd, corda, [M], id=7, gaiola=.012, peso=.9)
    P, C = f.perfil(('p', .0235, -.098), ('p', .0225, -.092), ('s', .0145, -.020), ('p', .0100, -.016), ('p', .0140, -.012), ('r', .0135, .012, .55, 4), ('p', .0050, .014), ('p', .0045, .030), h=.0008); bo = f.torno(P, 200, lambda U, V, a_, y: np.where(y < -.018, .0026 * np.abs(np.sin(a_ * 13)) + .0010 * np.sin(y * 260 + a_ * 3), np.where((y > -.011) & (y < .011), .0016 * np.sin(a_ * 9 + y * 330), 0))).marca(ouro=1); lb = f.torno_leve(C[[0, 2, 4, 6, 7, 9, 12, -1]], 9); add('borla', bo, lb, [M @ mat(rot_x(-.10), (s_ * (wa / 2 - .012), -.024, da / 2 + .022)) for s_ in (1, -1)], id=7, gaiola=.007)
    # ------ the footstool, a model of its own
    Es = 'escabelo'; pt = f.barro(garra(.62), .0018, it=2); add('pata', pt, f.leve_de(pt, 260, .0040, angulo=64), [mat(rot_y(a_), (sx * .245, 0, sz * .100)) for sx, sz, a_ in ((1, 1, .0), (-1, 1, .0), (1, -1, math.pi), (-1, -1, math.pi))], modelo=Es, id=2, gaiola=.007)
    def re_(fc, a, b):
        if fc in 'zZxX': L_ = .30 if fc in 'zZ' else .155; k = np.abs(b) < .017; H = le_img(OV, a, np.clip((b + .017) / .034, 0, 1), .0345, 1.0) * k; return (H - .3) * .008 * k, dict(ouro=np.where((np.abs(b) > .0195) & (np.abs(b) < .027), 1.0, 0))
        d = np.minimum(.30 - np.abs(a if fc == 'Y' else a), .155 - np.abs(b)); return 0 * a, {}
    add('caixilho', f.caixa_alta(.60, .066, .31, .004, .0022, re_), cx(.60, .066, .31, 'xXyzZ'), [mat(t=(0, .100, 0))], modelo=Es, id=1, gaiola=.010)
    def rt(fc, a, b):
        if fc != 'Y': k = np.abs(b) < .006; return -.002 * k, dict(ouro=0 * a)
        d = np.minimum(.315 - np.abs(a), .170 - np.abs(b)); k = (d > .030) & (d < .042); q = passo(.044, .047, d); return .004 * k - .006 * q + .0016 * np.sin(a * 60) * np.sin(b * 55) * 0, dict(ouro=k * 1.0, porf=q)
    add('tampo', f.caixa_alta(.63, .030, .34, .008, .0024, rt), cx(.63, .030, .34, 'xXyYzZ', .007), [mat(t=(0, .148, 0))], modelo=Es, id=1, gaiola=.010)
    dens = f.empacota(p, tam, 6); print('  densidade %.0f pontos/m, %.0f s' % (dens, time.time() - t0), sum(len(q.leve.tri()) * len(q.vezes) for q in p if q.modelo == 'trono'), {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}, flush=True); return p, f.grava(p, tam, ('ouro', 'porf', 'olho'), ao_longe=.35, ao_perto=.02), dens


def porfiro(T, s=0):
    """Imperial porphyry: a deep wine-red ground full of small pale crystals."""
    P = T.P; n = t.ruido(P, .12, s, 3); g = passo(.66, .84, t.ruido(P, .0068, s + 1, 2)); g2 = passo(.68, .86, t.ruido(P, .0040, s + 2, 1)); c = t.lin(K['porfiro']) * [.74, .86, .84] * (.70 + .50 * n[..., None]); c = t.mist(c, t.lin('#a87a70'), np.clip(g * .62 + g2 * .34, 0, .8)); return c, .30 + .10 * (t.ruido(P, .05, s + 3, 3) - .5) + .2 * T.fundo, 0.0, 0.0


@feito
def trono(tam=2048):
    p, m, dens = assado('trono', lambda: _trono(tam)); T = t.Tela(m, dens); P = T.P; ou, po = T['ouro'], T['porf']; pn = T.id(7); T.poe(t.marmore(T, K['marmore'], '#978d86', .42, .42, .46, .4)); T.poe(porfiro(T), T.sob(po, ou)); X_, Z_ = (P[..., 0] / .062) % 2 - 1, (P[..., 2] / .062 + np.floor(P[..., 0] / .124) % 2) % 2 - 1; rs = np.hypot(X_, Z_); flor = passo(.06, -.06, rs - .62 * (.62 + .38 * np.abs(np.cos(np.arctan2(X_, Z_) * 3)))) + passo(.07, .02, np.abs(rs - .84)); T.poe(t.pano(T, K['purpura'], sombra=.5), pn); T.cor = T.cor * (1 + (pn * np.clip(flor, 0, 1) * .55)[..., None]).astype(np.float32); T.suja('#33231c', .85, .12, np.where(ou > .5, .25, 1)); T.gasta(.5, 1.08); mb = T.id(4); T.poe(t.ouro(T, rug=.30, falha=.03), np.maximum(ou, np.maximum(mb, T.id(5) * (1 - po)))); T.cor = T.cor * (1 - .45 * (T['olho'] * T.id(2) * passo(.2, .8, T.fundo))[..., None]); tex = T.fim(ao=.92)
    guarda('trono', dict(trono=dict(t=tex)), {'trono': dict(lods=f.lods([q for q in p if q.modelo == 'trono']), anc=dict(assento=(0, .56, .02))), 'escabelo': dict(lods=f.lods([q for q in p if q.modelo == 'escabelo']))})



# ------------------------------ the apse ------------------------------
RC, YC, RA = 1.88, 3.55, 2.26; WA, HA = 5.0, 6.1  # (the shell's radius, the height its arch springs from, the arch's outer radius; the whole)


def sombreia(m, px, w, h, M):
    """How far a sculpture stands out to who looks along −Z, on a sheet w × h: the front of its skin, point by point, moved by M first. → heights, NaN where it is not, and the marks there."""
    V = m.V @ M[:3, :3].T + M[:3, 3]; T = m.tri(); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; fr = np.cross(b - a, c - a)[:, 2] > 0; T, a, b, c = T[fr], a[fr], b[fr], c[fr]; nx, ny = int(w * px), int(h * px); Z = np.full(nx * ny, -9., np.float32); D = np.zeros(nx * ny, np.int64); L = np.max([np.hypot(*(p - q)[:, :2].T) for p, q in ((a, b), (b, c), (c, a))], 0) * px
    for lo, hi, n in ((0, 1, 1), (1, 2, 3), (2, 5, 7), (5, 12, 16), (12, 1e9, 60)):
        k = np.flatnonzero((L >= lo) & (L < hi))
        for i in range(n):
            for j in range(n - i):
                s, t_ = (i + 1 / 3) / n, (j + 1 / 3) / n; p = a[k] * (1 - s - t_) + b[k] * s + c[k] * t_; x, y = (p[:, 0] * px).astype(int), ny - 1 - (p[:, 1] * px).astype(int); g = (x >= 0) & (x < nx) & (y >= 0) & (y < ny); q = y[g] * nx + x[g]; z = p[g, 2]; o = np.argsort(z, kind='stable'); q, z, kk = q[o], z[o], k[g][o]; v = z > Z[q]; Z[q[v]] = z[v]; D[q[v]] = kk[v]
    Z = Z.reshape(ny, nx); D = D.reshape(ny, nx); fora_ = Z < -8; i = nd.distance_transform_edt(fora_, return_indices=True); perto = i[0] < 1.6; Z, D = Z[tuple(i[1])], D[tuple(i[1])]; Z = np.where(perto, Z, np.nan); cor = {k: np.asarray(v)[T[D, 0]] * perto for k, v in m.A.items()}; return Z, cor


def vitoria(px=760):
    """The spandrel on the right, a relief cut from a whole figure: a winged Victory in a long gown flies up along the arch and holds out a wreath toward its crown.
    → heights in metres and masks, over x 0..2.5, y YC..5.80."""
    import romano_fora as rf
    w, h = 2.50, 2.25; ar = A.em('barro-vitoria.pkl')  # (the Victory of the chariot, the front's workshop's: a clay takes minutes, and is kept)
    if not os.path.exists(ar): pickle.dump(rf._vitoria(), open(ar, 'wb'))
    B = pickle.load(open(ar, 'rb')); co, cb, asa_ = B['corpo'][0], B['cabeca'][0], B['asa'][0]; T = co.tri(); c = co.V[T].mean(1); co = f.Malha(co.V, T[~((c[:, 2] > .405) & (c[:, 1] < 1.2) & (c[:, 1] > .9))], co.A, co.uv)  # (no reins)
    # (she flies: from the hips down she bends along the arch, her gown blown behind her; her wings swept back into the corner)
    def voa(m): V = m.V.copy(); s = np.clip(.92 - V[:, 1], 0, None); V[:, 0] += -.44 * s ** 1.35 + .040 * np.sin(s * 8) * s; V[:, 1] += .06 * s; return f.Malha(V, m.F, m.A, m.uv)
    e = .70; onde = mat(rot_z(.68) @ rot_y(-.46) @ np.diag([e, e, e]), (2.40, .98, 0)); om = np.array([.09, 1.12, -.10]); gira = lambda a, k, x=0., z=0.: mat(t=tuple(om + [x, 0, z])) @ mat(rot_z(a) @ np.diag([k, k, k])) @ mat(t=tuple(-om)); q = B['asa'][2][0]
    ps = [('asa1', asa_.move(gira(-.62, .74, -.12, -.12) @ q)), ('asa2', asa_.move(gira(-1.18, .88) @ q)), ('fig', voa(co)), ('cab', cb)]; H = np.zeros((int(h * px), int(w * px)), np.float32); our = np.zeros_like(H); vi = np.zeros(H.shape, bool); X, Y = np.meshgrid((np.arange(H.shape[1]) + .5) / px, (H.shape[0] - np.arange(H.shape[0]) - .5) / px)
    def poe(q, k, o): nonlocal H, our, vi; borda = np.sqrt(np.clip(nd.distance_transform_edt(k) / (px * .010), 0, 1)); v = k & (q * borda > H - .004); H = np.where(v, np.maximum(q * (.35 + .65 * borda), .006), H); our = np.where(v, o, our); vi |= k
    # (the palm of the victor in her other hand, behind her)
    mao = (onde @ np.array([.178, 1.09, .39, 1.]))[:2]; C = f.suave([tuple(mao), tuple(mao + [.16, -.02]), tuple(mao + [.34, -.12]), tuple(mao + [.46, -.30])], 44)
    for i in range(3, 43, 2):
        tg = C[min(43, i + 1)] - C[i - 1]; an = math.atan2(tg[0], tg[1]); l = .15 * math.sin(math.pi * min(1, .25 + .75 * i / 43)) + .03
        for s_ in (-1, 1): d, tt, b = f._petala(X, Y, C[i][0], C[i][1], an + s_ * .52, l, .028, .6); poe(.032 + f.domo(d, .007) * .012 - .003 * np.exp(-(b / .0025) ** 2), d > 0, 1.0)
    # (each pressed flat over the one behind it: the wings a thin shell, the body half round, the head the most)
    for n, m in ps:
        z, cor = sombreia(m, px, w, h, onde); k = ~np.isnan(z); q = np.where(k, z, 0).astype(np.float64)
        if n[:3] == 'asa': G_ = np.stack([X[k], Y[k], np.ones(k.sum())], 1); c = np.linalg.lstsq(G_[::7], q[k][::7], rcond=None)[0]; q = (.017 if n == 'asa1' else .030) + np.clip(q - (c[0] * X + c[1] * Y + c[2]), -.03, .03) * .42; poe(q, k, 1.0)
        else: lo = np.percentile(z[k], 3); q = np.minimum((.042 if n == 'fig' else .056) + np.clip(q - lo, -.03, None) * (.25 if n == 'fig' else .31), .125); poe(q, k, cor.get('ouro', 0 * z) if n == 'fig' else 0.0)
    r = np.hypot(X - mao[0], Y - mao[1]); poe(H[r < .05].max() - .006 + .012 * np.sqrt(np.clip(1 - (r / .036) ** 2, 0, 1)), r < .036, 0.0)  # (the fist closed on it)
    H = nd.gaussian_filter(H, .6); return H.astype(np.float32), dict(fig=vi & (our < .5), asa=vi & (our >= .5), coroa=np.zeros(H.shape, bool)), px


def _abside(tam):
    t0 = time.time(); p = []; dois = [np.eye(4), f.ESPELHO]; CX, CZ, RF = 2.07, .29, .172; OV, CO, FO = f.ovos(256, 256, .8), f.contas(512, 256), f.folhas_agua(256, 256, .7)
    def add(n, alta, leve, vezes=None, id=1, **k): k.setdefault('gaiola', .014); p.append(Peca(n, alta, leve, vezes, id=id, modelo='abside', **k))
    cxl = lambda w, h, d, faces, r=.006: f.fecha_normais(f.caixa(w, h, d, r, faces=faces), 50); col = [M @ mat(t=(CX, 0, CZ)) for M in dois]
    # --- the columns: yellow marble, plain, on their bases
    fu = lambda n: (lambda y: np.stack([RF * (1 - .14 * ((y - .3) / 2.6) ** 1.8), y], 1))(np.linspace(.3, 2.9, n)); add('fuste', f.torno(fu(200), 300), f.torno_leve(fu(4), 16), col, id=2, peso=.7)
    P, C = f.perfil(('p', .238, .070), ('r', .238, .140, .36, 3), ('p', .222, .142), ('p', .222, .150), ('c', .196, .194, .4, 2), ('p', .204, .196), ('p', .204, .204), ('r', .204, .248, .4, 3), ('p', .188, .250), ('p', .188, .262), ('c', .171, .302, .3, 2), h=.0012); add('base', f.torno(P, 700, lambda U, V, a, y: (0 * y, dict(ouro=(((y > .1421) & (y < .1499)) | ((y > .1961) & (y < .2039))) * 1.0))), f.torno_leve(C, 14), col, id=1); add('plinto', f.caixa_alta(.50, .07, .50, .005, .006), cxl(.50, .07, .50, 'xXYzZ'), [M @ mat(t=(0, .035, 0)) for M in col], id=1, peso=.6)
    # --- their capitals: a ring of eight leaves, four corners of scrolls, the abacus
    r0 = RF * .86; w8 = TAU / 8; pc = lambda vs: [M @ mat(t=(0, 2.90, 0)) @ V for M in col for V in vs]
    P, C = f.perfil(('p', r0, -.004), ('r', r0 + .008, .022, .5, 3), ('p', r0 + .002, .024), ('p', r0 + .012, .26), ('p', r0 + .045, .335), ('r', r0 + .045, .358, .5, 2), ('p', r0 - .02, .360), h=.0012); add('sino', f.torno(P, 400, lambda U, V, a, y: (0 * y, dict(ouro=((y < .022) | (y > .336)) * 1.0))), f.torno_leve(C[::2] if len(C) % 2 else np.concatenate([C[::2], C[-1:]]), 12), pc([np.eye(4)]), id=1, peso=.8)
    q = [(r0 + .010, .024), (r0 + .016, .10), (r0 + .028, .18), (r0 + .060, .232), (r0 + .100, .236), (r0 + .120, .205)]; L = np.linalg.norm(np.diff(f.suave(q, 300), axis=0), axis=1).sum(); al, lv = folha_solta(.138, L, q, 3, quinas=22, miolo=3, esp=.008, fundo=.010, px=.0006, lado=.016, verso=False, borda=.003); add('folha', al, lv, pc(f.giros(8)), id=1)
    a = w8 / 2; b0 = np.array([math.sin(a), math.cos(a)]); P0, P1 = b0 * (r0 + .028), np.array([.222, .222]); S, s0 = secao(.036, .018); C, up, esc, d, c = _voluta(P0, P1, .20, .352, .046, 1.4, .036, .018, 200, .28); Q = rot_y(math.atan2(up[0], up[2])); hi = f.junta(varre_fora(S, C, up, esc), f.torno(np.array([(0, .007), (.043, .007), (.043, -.007), (0, -.007)]), 40).r(rot_x(q_)).r(Q).t(*c), f.barro([u(f.Ellipsoid(v3(0, 0, 0), (.014, .014, .016)))], .0015, it=1).r(Q).t(*c)).marca(ouro=1); j = np.round(np.linspace(0, int(np.argmax(C[:, 1])), 4)).astype(int); b_ = varre_fora(s0, C[j], up, esc[j]); la = 1 if up[2] > up[0] else -1; mo = f.torno_leve(np.array([(.0, .0165), (.054, .0165), (.054, -.0165)][::la]) * [1, la], 11); mo = f.Malha(mo.V, mo.tri(), uv=mo.uv + [0, .12]).r(rot_x(q_)).r(Q).t(*c); add('voluta', hi, f.fecha_normais(f.junta(f.Malha(b_.V, b_.tri(), uv=b_.uv), mo), 60), pc([M @ E for M in f.giros(4) for E in dois]), id=1, gaiola=.008)
    add('abaco', f.caixa_alta(.50, .085, .50, .008, .003, lambda fc, a, b: (-.004 * (np.abs(b) < .006) * (fc in 'xXzZ'), dict(ouro=(np.abs(b) < .006) * 1.0 * (fc in 'xXzZ')))), cxl(.50, .085, .50, 'xXyYzZ', 0), pc([mat(t=(0, .4025, 0))]), id=1, peso=.7)
    # --- the wall behind them: a strip at each side to the cornice, porphyry in a gilt fillet
    ZP = .20; hp = HA - .30; wp = WA / 2 - RA + .03
    def rp(fc, a, b):
        if fc != 'Z': return 0 * a, {}
        d = np.minimum(wp / 2 - np.abs(a), hp / 2 - np.abs(b)); d = np.where(b > YC - hp / 2 - .02, 0, np.minimum(d, YC - hp / 2 - .02 - b)); q = passo(.050, .056, d); k = (d > .036) & (d < .050); return -.012 * q + .002 * k, dict(porf=q, ouro=k * 1.0)
    add('lado', f.caixa_alta(wp, hp, ZP, .004, .005, rp, max_n=1500), cxl(wp, hp, ZP, 'xXZ', 0), [M @ mat(t=(WA / 2 - wp / 2, hp / 2, ZP / 2)) for M in dois], id=1, peso=.6)
    # --- the impost: a moulding that follows the hollow of the apse and breaks forward over each column
    zc = lambda r: .50 - .44 * np.sqrt(np.clip(1 - (r / (RC + .02)) ** 2, 0, 1)); q = [(.0, 0), (.0, .030), (.008, .034), (.008, .066), (.012, .070), (.030, .104), (.034, .108), (.034, .150), (.040, .154), (.050, .188), (.050, .200)]; q = np.array(q); qd = f.reparte(q, 150); y0 = YC - .20
    def imposta(xs, zs, Qs, det=False):
        t_ = np.stack([xs, zs], 1); T_ = nrm(np.gradient(t_, axis=0)); nx, nz = -T_[:, 1], T_[:, 0]; L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(t_, axis=0), axis=1))]); O = np.broadcast_to(Qs[None, :, 0], (len(xs), len(Qs))).copy(); A_ = np.zeros_like(O)
        if det: Yq = np.broadcast_to(Qs[None, :, 1], O.shape); U_ = np.broadcast_to(L_[:, None], O.shape); k = (Yq > .070) & (Yq < .104); H = le_img(OV, U_, np.clip((Yq - .070) / .034, 0, 1), .0345, 1.0) * k; O = O + (H - .3) * .012 * k; k2 = (Yq > .112) & (Yq < .146); A_ = np.maximum(k2 * 1.0, ((Yq > .006) & (Yq < .026)) * 1.0) 
        return f.grade(np.stack([xs[:, None] + nx[:, None] * O * -1 * 0 + 0 * O, y0 + np.broadcast_to(Qs[None, :, 1], O.shape), zs[:, None] + O], -1), uv=np.stack([np.broadcast_to(L_[:, None], O.shape), np.broadcast_to(Qs[None, :, 1] * 1.2, O.shape)], -1), A=dict(ouro=A_.ravel()))
    xd = np.linspace(0, RC, 1500); xl = np.array([0, .5, .95, 1.3, 1.55, 1.72, RC]); al = imposta(xd, zc(xd), qd, True); lv = f.fecha_normais(imposta(xl, zc(xl), q[[0, 3, 5, 7, 10]]), 40); so = np.concatenate([np.stack([xl, 0 * xl + y0, 0 * xl], 1), np.stack([xl, 0 * xl + y0, zc(xl)], 1)]); n = len(xl); i = np.arange(n - 1); Fs = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)]); sot = f.Malha(so, Fs, uv=so[:, [0, 2]] + [0, 1]); sot = sot if sot.normais()[:, 1].sum() < 0 else f.Malha(so, Fs[:, ::-1], uv=sot.uv); sot = f.fecha_normais(sot, 40); add('imposta', f.junta(al, f.Malha(sot.V, sot.tri(), uv=sot.uv)), f.junta(lv, sot), dois, id=1)
    wi = WA / 2 - RC + .03
    def ri(fc, a, b): k = (np.abs(b - .028) < .017) * (fc in 'xXzZ'); H = le_img(OV, a, np.clip((b + .030) / .034, 0, 1), .0345, 1.0) * (np.abs(b + .013) < .017) * (fc in 'xXzZ'); return (H * .008 - .002 * k), dict(ouro=np.maximum(k * 1.0, (np.abs(b + .084) < .010) * 1.0 * (fc in 'xXzZ')))
    add('dado', f.caixa_alta(wi, .20, .56, .006, .003, ri), cxl(wi, .20, .56, 'xXyYzZ', 0), [M @ mat(t=(RC - .03 + wi / 2, YC - .10, .28)) for M in dois], id=1, peso=.9)
    # --- the arch: a tenth of it, ten times: bands stepping out, a wave, beads, leaves
    pa = [(RC - .03, .30), (RC - .03, .500), (RC - .022, .508), (RC + .058, .508), (RC + .064, .500), (RC + .084, .500), (RC + .090, .518), (RC + .190, .518), (RC + .196, .510), (RC + .216, .510), (RC + .222, .522), (RC + .300, .556), (RC + .316, .556), (RC + .322, .548), (RC + .322, ZP - .01)]; pa = np.array(pa); seg = math.pi / 10
    dens_ = np.concatenate([f.reparte(pa[a:b + 1], n)[1 if a else 0:] for a, b, n in ((0, 1, 24), (1, 4, 90), (4, 5, 24), (5, 8, 100), (8, 9, 24), (9, 11, 90), (11, 13, 24), (13, 14, 30))]); ON = f.ondas_v(256, 256)
    def anel(Q, an, det=False):
        R_, Z = Q[:, 0], Q[:, 1]; Rr = np.broadcast_to(R_[None], (len(an), len(Q))).copy(); Zz = np.broadcast_to(Z[None], Rr.shape).copy(); A_ = np.zeros_like(Rr); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        if det:
            U_ = an[:, None] / seg; k = (Rr > RC + .0645) & (Rr < RC + .0835) & (Zz > .45); H = le_img(CO, U_ * 9 + 0 * Rr, np.clip((Rr - RC - .0645) / .019, 0, 1), 1.0, 1.0) * k; Zz = Zz + H * .009; A_ = np.maximum(A_, k * 1.0); k = (Rr > RC + .1965) & (Rr < RC + .2155); H = le_img(CO, U_ * 9 + 0 * Rr, np.clip((Rr - RC - .1965) / .019, 0, 1), 1.0, 1.0) * k; Zz = Zz + H * .009; A_ = np.maximum(A_, k * 1.0)
            k = (Rr > RC - .012) & (Rr < RC + .050) & (Zz > .5); H = le_img(ON, U_ * 8 + 0 * Rr, np.clip((Rr - RC + .012) / .062, 0, 1), 1.0, 1.0) * k; Zz = Zz + H * .010; A_ = np.maximum(A_, passo(.12, .3, H)); k = (Rr > RC + .224) & (Rr < RC + .299); H = le_img(FO, U_ * 9 + 0 * Rr, np.clip((RC + .299 - Rr) / .075, 0, 1), 1.0, 1.0) * k; Zz = Zz + H * .013; k = (Rr > RC + .100) & (Rr < RC + .180) & (Zz > .5); A_ = np.where(k, A_, A_); cr = np.where((Rr > RC + .108) & (Rr < RC + .172) & (Zz > .5), 1, 0)
        else: cr = 0 * Rr
        c_, s_ = np.cos(an)[:, None], np.sin(an)[:, None]; return f.grade(np.stack([Rr * c_, Rr * s_, Zz], -1), vira=False, uv=np.stack([an[:, None] * (RC + .15) + 0 * Rr, np.broadcast_to(l, Rr.shape)], -1), A=dict(ouro=A_.ravel(), porf=cr.ravel() * 1.0))
    al = anel(dens_, np.linspace(-.01, seg + .01, 900), True); lv = anel(pa[[1, 3, 6, 8, 11, 13, 14]], np.linspace(0, seg, 4)); 
    if (al.normais()[:, 2]).sum() < 0: al.F, lv.F = al.F[:, ::-1], lv.F[:, ::-1]
    add('arco', al, f.fecha_normais(lv, 42), [mat(rot_z(seg * k), (0, YC, 0)) for k in range(10)], id=1, peso=1.1)
    # --- the shell: a rib and the hollows at its sides, twenty times about the hinge
    s2 = math.pi / 20; rs = np.concatenate([np.linspace(.10, 1.60, 260), np.linspace(1.605, RC, 120)])
    def valva(rr, aa, det=True):
        R_, A2 = np.meshgrid(rr, aa, indexing='ij'); q = np.abs(A2) / (s2 / 2); lob = RC - .055 - .085 * (1 - np.sqrt(np.clip(1 - q ** 2 * .96, 0, 1))); z = zc(R_); larg = R_ * s2 / 2; fl = np.minimum(.020 / np.maximum(larg, 1e-3) + .05, .34); g = np.clip((1 - q) / np.maximum(1 - fl, .1), 0, 1); oco = np.sqrt(np.clip(1 - (1 - g) ** 2, 0, 1)); fim = passo(0, .05, lob - R_); z = z - .34 * larg * oco * fim * passo(.08, .30, R_); fi = (q > 1 - fl); z = z + np.where(fi, .010 * np.sqrt(np.clip(1 - ((1 - q) / fl) ** 2, 0, 1)), 0) * fim; bd = np.exp(-((R_ - lob) / .012) ** 2); z = z + .010 * bd; ou = np.maximum(np.where(fi & (R_ < lob), 1.0, 0), passo(.35, .6, bd)); po = (R_ > lob + .012) * 1.0
        return f.grade(np.stack([R_ * np.sin(A2), R_ * np.cos(A2), z], -1), uv=np.stack([A2 * 1.4, R_], -1), A=dict(ouro=ou.ravel(), porf=po.ravel()))
    al = valva(rs, np.linspace(-s2 / 2 - .004, s2 / 2 + .004, 420)); lv = valva(np.array([.10, .42, .80, 1.15, 1.45, 1.70, RC]), np.array([-1, -.70, 0, .70, 1]) * s2 / 2)
    if al.normais()[:, 2].sum() < 0: al.F = al.F[:, ::-1]
    if lv.normais()[:, 2].sum() < 0: lv.F = lv.F[:, ::-1]
    add('valva', al, f.fecha_normais(lv, 70), [mat(rot_z(-q_ + s2 * (k + .5)), (0, YC, 0)) for k in range(20)], id=3, gaiola=.05, peso=1.0)
    # its hinge: a cup of leaves and a boss of gold
    px = .0007; n = int(.62 / px); X, Y = np.meshgrid((np.arange(n) + .5) * px - .31, .31 - (np.arange(n) + .5) * px); H, D = np.zeros((n, n)), np.full((n, n), -1.0)
    for k, a_ in enumerate((-1.36, 1.36, -.92, .92, -.46, .46, 0)): d, tt, b = f._petala(X, Y, 0, -.02, a_, .285, .125, .55); h_ = .020 + .010 * k / 6 + f.domo(d, .018) * .020 + .030 * tt ** 2 - .009 * np.exp(-(b / .006) ** 2) - .005 * np.abs(np.sin((tt * 7 - np.abs(b) * 34))) * (tt > .15); H = np.where(d > 0, np.maximum(h_, H * (H > h_)), H); D = np.maximum(D, d)
    rr = np.hypot(X, Y + .01); H = np.where(rr < .085, .050 + .055 * np.sqrt(np.clip(1 - (rr / .085) ** 2, 0, 1)), H); D = np.where(Y < 0, -1, np.maximum(D, .085 - rr)); D = np.minimum(D, Y + px); al, lv = f.recorte(nd.gaussian_filter(H, 1), D, .62, .62, .05, quinas=26, miolo=8, passo_=px * 1.5, verso=False); add('gonzo', al.marca(ouro=1).t(0, YC - .31, .045), f.fecha_normais(lv, 70).t(0, YC - .31, .045), None, id=1, gaiola=.03, peso=1.2)
    # --- the spandrels: the Victories
    Hv, M, pv = vitoria(int(min(760, tam * .37))); zt = lambda a, x, y, s=0: nd.map_coordinates(np.asarray(a, np.float32), [Hv.shape[0] - y * pv - .5, x * pv - .5], order=1, mode='nearest'); w, h = WA / 2, HA - .30 - YC
    def enjunta(n, m, e): t_ = np.linspace(0, 1, n); a = np.pi / 2 * t_; I = np.stack([(RA - .09) * np.cos(a), (RA - .09) * np.sin(a)], 1); k = math.atan2(h, w); O = np.where((a < k)[:, None], np.stack([np.full(n, w), np.minimum(w * np.tan(np.minimum(a, k)), h)], 1), np.stack([np.minimum(h / np.tan(np.maximum(a, k)), w), np.full(n, h)], 1)); v = np.linspace(0, 1, m)[None, :, None]; X = I[:, None] * (1 - v) + O[:, None] * v; z = zt(e, X[..., 0], X[..., 1]); return X, z
    X, z = enjunta(1500, 900, Hv); mk = {'fig': zt(M['fig'] | M['asa'] | M['coroa'], X[..., 0], X[..., 1]), 'ouro': zt(M['coroa'] | M['asa'], X[..., 0], X[..., 1])}; al = f.grade(np.concatenate([X, (ZP + z)[..., None]], -1), A=dict(porf=1 - passo(.35, .65, mk['fig']).ravel(), ouro=passo(.35, .65, mk['ouro']).ravel())); X, z = enjunta(27, 7, nd.gaussian_filter(Hv, .035 * pv)); X, z = X.reshape(27, 7, 2), z; lv = f.grade(np.concatenate([X, (ZP + z * .9)[..., None]], -1), uv=X)
    if al.normais()[:, 2].sum() < 0: al.F, lv.F = al.F[:, ::-1], lv.F[:, ::-1]
    add('vitoria', al.t(0, YC, 0), f.fecha_normais(lv, 80).t(0, YC, 0), dois, id=4, gaiola=.05, peso=1.7, angulo=88); print('  vitoria %.0f s' % (time.time() - t0), flush=True)
    # --- the cornice: half a metre of it, ten times; its ends; the key of the arch
    pr = np.array([(ZP, 0), (ZP + .012, 0), (ZP + .012, .040), (ZP + .020, .044), (ZP + .050, .078), (ZP + .054, .082), (ZP + .150, .140), (ZP + .160, .142), (ZP + .258, .144), (ZP + .262, .150), (ZP + .262, .205), (ZP + .268, .212), (ZP + .330, .278), (ZP + .340, .282), (ZP + .340, .300), (0, .300)]); dd = np.concatenate([f.reparte(pr[a:b + 1], n)[1 if a else 0:] for a, b, n in ((0, 2, 30), (2, 5, 40), (5, 7, 70), (7, 8, 50), (8, 10, 40), (10, 12, 60), (12, 14, 20), (14, 15, 60))]); AN = f.antemio(512, 256)
    def corn(Q, xs, det=False):
        V = np.zeros((len(xs), len(Q), 3)); A_ = np.zeros((len(xs), len(Q))); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); V[..., 0] = xs[:, None]; V[..., 1] = Q[:, 1]; V[..., 2] = Q[:, 0]
        if det:
            y = V[..., 1]; x = V[..., 0]; k = (y > .044) & (y < .078); H = le_img(OV, x, np.clip((y - .044) / .034, 0, 1), .0357, 1.0) * k; V[..., 2] += (H - .3) * .012 * k; k = (y > .083) & (y < .1395); de = (np.abs(((x / .0625) % 1) - .5) < .31); V[..., 2] = np.where(k & de, np.maximum(V[..., 2], ZP + .128 - .004), V[..., 2]); k = (y > .2125) & (y < .277); H = le_img(AN, x, np.clip((y - .2125) / .0645, 0, 1), .125, 1.0) * k; V[..., 2] += H * .012; A_ = np.maximum(passo(.12, .28, H), ((y > .283) & (y < .2995) & (V[..., 2] > .4)) * 1.0); A_ = np.maximum(A_, ((y > .004) & (y < .036)) * 1.0)
        return f.grade(V, uv=np.stack(np.broadcast_arrays(xs[:, None], l[None]), -1), A=dict(ouro=A_.ravel()))
    al, lv = corn(dd, np.linspace(-.253, .253, 1100), True), corn(pr[[0, 2, 4, 6, 8, 10, 12, 14, 15]], np.array([-.25, .25])); 
    if al.normais()[:, 2].sum() < 0: al.F, lv.F = al.F[:, ::-1], lv.F[:, ::-1]
    add('cornija', al, f.fecha_normais(lv, 40), [mat(t=(-WA / 2 + .25 + .5 * k, HA - .30, 0)) for k in range(10)], id=1, peso=1.1, gaiola=.05)
    q = np.concatenate([pr[[0, 2, 4, 6, 8, 10, 12, 14, 15]], [[0, 0]]]); n = len(q); V = np.concatenate([np.stack([0 * q[:, 0], q[:, 1], q[:, 0]], 1), [[0, .15, .10]]]); Fp = np.stack([np.arange(n), (np.arange(n) + 1) % n, np.full(n, n)], 1); m = f.Malha(V, Fp, uv=V[:, [2, 1]]); m = m if m.normais()[:, 0].sum() > 0 else f.Malha(V, Fp[:, ::-1], uv=m.uv); m = f.fecha_normais(m, 40); add('ponta', f.Malha(m.V, m.tri(), uv=m.uv), m, [M @ mat(t=(WA / 2, HA - .30, 0)) for M in dois], id=1, peso=.5)
    q = [(.50 + a, b) for a, b in ((.0, 0), (.012, .10), (.030, .22), (.085, .315), (.150, .330), (.180, .290))]; L = np.linalg.norm(np.diff(f.suave(q, 300), axis=0), axis=1).sum(); al, lv = folha_solta(.27, L, q, 4, quinas=34, miolo=6, esp=.014, fundo=.018, lado=.0, borda=.004); W_ = mat(t=(0, YC + RC - .04, .565 - .50)); al, lv = [f.Malha(m.V, m.F, m.A, m.uv, None if m.N is None else m.N) for m in (al, lv)]; add('chave', al.move(mat(rot_y(0))).move(W_), lv.move(W_), None, id=1, gaiola=.016, peso=1.2)
    dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m, %.0f s' % (dens, time.time() - t0), sum(len(q.leve.tri()) * len(q.vezes) for q in p), {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}, flush=True); return p, f.grava(p, tam, ('ouro', 'porf'), ao_longe=.5), dens


@feito
def abside(tam=2048):
    p, m, dens = assado('abside', lambda: _abside(tam)); T = t.Tela(m, dens); P = T.P; ou, po = T['ouro'], T['porf']; am = T.id(2); T.poe(t.marmore(T, K['marmore'], '#a79c90', .7, .38, .48, .4)); T.poe(t.marmore(T, '#d6ad66', '#9a5a38', .34, .55, .40, .35), am); T.poe(porfiro(T), T.sob(po, ou)); T.suja('#3b2a22', .85, .16, np.where(ou > .5, .25, 1)); T.gasta(.5, 1.10); T.poe(t.ouro(T, rug=.36, falha=.04), ou); tex = T.fim(ao=.92)
    guarda('abside', dict(abside=dict(t=tex)), {'abside': dict(lods=f.lods(p), anc=dict(campo=(0, 0, .02), arco=(0, YC, .30), fecho=(0, YC + RA, .56)))})


if __name__ == '__main__': A.main()
