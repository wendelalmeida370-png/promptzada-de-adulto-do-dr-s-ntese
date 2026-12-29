"""pele: the skin of the horse on its bones — who carries each point, and what corrects it where turning alone fails.
The sculpture itself says both. Each mass of the form knows the bones that carry it, so a point of the skin follows the masses it lies on, spread over a
few centimetres (skin is not nailed to the flesh). And the masses, posed and grown together again, are the horse sculpted in that pose: where the turned skin
departs from it (point of the shoulder, stifle, throat, flank) the difference is learnt over many moments of the three gaits, as a few shapes that the joints' angles call.
    VENV/bin/python arte/gente/cavalo/pele.py faz PASTA [h=.0034]       -> PASTA/cavalo-estudio.npz (fine), PASTA/cavalo-pagina.npz (for a page), and the page's own cavalo-pagina.bin + .json (pagina.js opens them) and cavalo-relevo.png (relevo.py: what its triangles are too wide to say)
    VENV/bin/python arte/gente/cavalo/pele.py pagina PASTA [tmp=]       the page's alone, out of PASTA/cavalo-estudio.npz and of the sculpture kept in tmp
    VENV/bin/python arte/gente/cavalo/pele.py penteia PASTA             the page's hair alone, when only crina.py has changed (less than half a minute)
    VENV/bin/python arte/gente/cavalo/pele.py confere PASTA             the page's file dressed by pagina.js against the same frames dressed here
"""
import ctypes, json, math, os, subprocess, sys, time
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import barro, cavalo as C, crina as cr, massa
from massa import ABRE, CORDA, FECHA, LOFT, OVO, RELEVO, Campo, nrm
from scipy.sparse import coo_matrix, csr_matrix, diags
from scipy.sparse.csgraph import connected_components
AQUI = os.path.dirname(os.path.abspath(__file__)); NOMES = [o[0] for o in C.OSSOS]; IDX = {n: i for i, n in enumerate(NOMES)}; F32 = np.float32


# ================================================================================================================ the frames of the movement
def quadros(saida, **k):
    """The frames of passo.js, by juiz.js: a dict of arrays (R n×72×3×3, t n×72×3, the way, the hour, the joints, the works, the hours of the feet)."""
    subprocess.run(['node', os.path.join(AQUI, 'juiz.js'), 'quadros', saida] + ['%s=%s' % a for a in k.items()], check=True); j = json.load(open(saida + '.json')); B = np.fromfile(saida, F32).reshape(j['n'], j['W']).astype(float); N = j['N']; assert j['nomes'] == NOMES, 'the two lists of bones differ'
    cab = np.array(j['cab']).reshape(N, 3); assert np.abs(cab - np.array([o[2] for o in C.OSSOS])).max() < 2e-3, [(NOMES[i], cab[i], C.OSSOS[i][2]) for i in np.flatnonzero(np.abs(cab - np.array([o[2] for o in C.OSSOS])).max(1) >= 2e-3)]
    a = N * 12; na = len(j['ajustes']); return dict(R=B[:, :N * 9].reshape(-1, N, 3, 3), t=B[:, N * 9:a].reshape(-1, N, 3), w=B[:, a], fase=B[:, a + 1], junta=B[:, a + 2:a + 20], ajuste=B[:, a + 20:a + 20 + na], rel=B[:, a + 20 + na:], passada=j['passada'], n=j['n'])
def moldura(q, i): return {n: (q['R'][i, b], q['t'][i, b]) for b, n in enumerate(NOMES)}


# ================================================================================================================ who carries each point
def _vizinhos(f, n):
    f = np.asarray(f); a = f.ravel(); b = np.roll(f, -1, 1).ravel(); A = coo_matrix((np.ones(2 * len(a), F32), (np.r_[a, b], np.r_[b, a])), (n, n)).tocsr(); A.data[:] = 1; return diags((1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)).astype(F32)) @ A


def pesos_pele(v, f, L, tau=.007, carnuda=.042, justa=.010, larga=.062):
    """v: the skin at the bind. The masses near a point vote with the bones of the place on them that is nearest; then the votes are spread on the skin: far over the flesh (farther still inside the thigh and in the flank's fold, where the hide is loose), little over bone and tendon."""
    S = [m for m in L if m.sinal > 0 and m.tipo in (LOFT, OVO, CORDA)]; D = np.full((len(S), len(v)), 9., F32)
    for i, m in enumerate(S): D[i] = Campo([m]).mede(v)
    d0 = D.min(0); W = np.zeros((len(v), 72), F32)
    for i, m in enumerate(S):
        e = np.exp(-(D[i] - d0) / tau); g = np.flatnonzero(e > .01)
        if not len(g): continue
        T = np.zeros((len(m.P), 72), F32)
        for k, o in enumerate(m.ossos):
            for b, w in o.items(): T[k, IDX[b]] = w / sum(o.values())
        if len(m.P) == 1: W[g] += e[g, None] * T[0]; continue
        best = np.full(len(g), 9e9); w = np.zeros((len(g), 72), F32)
        for k in range(len(m.P) - 1):
            a, b = m.P[k], m.P[k + 1]; u = np.clip((v[g] - a) @ (b - a) / max((b - a) @ (b - a), 1e-9), 0, 1); d = ((v[g] - a - u[:, None] * (b - a)) ** 2).sum(1); q = d < best; best[q] = d[q]; w[q] = T[k] * (1 - u[q, None]) + T[k + 1] * u[q, None]
        W[g] += e[g, None] * w
    W /= W.sum(1, keepdims=True); A = _vizinhos(f, len(v)); f = np.asarray(f); aresta = np.linalg.norm(v[f] - v[np.roll(f, -1, 1)], axis=2).mean(); carne = C.seco(L, C.ESQ.quadros({}), v)
    perna = np.clip((v[:, 1] - .62) / .25, 0, 1); casco = np.clip((v[:, 1] - .075) / .05, .0, 1); cab = np.linalg.norm(v - np.array(C.H(.30, -.05)), axis=1) < .34; dentro = np.exp(-((v[:, 1] - 1.0) / .13) ** 2 - ((v[:, 2] + .50) / .15) ** 2) * np.clip((.125 - np.abs(v[:, 0])) / .05, 0, 1); flanco = np.exp(-((v[:, 1] - 1.0) / .11) ** 2 - ((v[:, 2] + .26) / .10) ** 2) * (np.abs(v[:, 0]) > .10); k = (justa ** 2 + (carnuda ** 2 + (larga ** 2 - carnuda ** 2) * np.maximum(dentro, flanco) - justa ** 2) * (carne * perna) ** 1.5) * casco; k = np.where(cab, justa ** 2, k); n = max(int(larga ** 2 / (.25 * aresta ** 2) + .5), 1); k = (.5 * np.sqrt(k / larga ** 2))[:, None].astype(F32)
    for _ in range(n): W += k * (A @ W - W)
    return nas_palpebras(v, W)


def palpebras(p):
    """The upper lids (p: at the bind). They go round the globe: how much of the lid's turn each point takes (all of it at the rim, midway between the corners; none at the corners, none at the fold under the brow, none on the lower lid), and what the straight blend of two turns would lose of its distance from the globe (metres, eyes shut), with the way it lies."""
    G = C.H(C.OLHO['s'], C.OLHO['t'], C.OLHO['x']); q = np.c_[np.abs(p[:, 0]), p[:, 1:]] - G; i, j, h = q @ C.OE1, q @ C.OE2, q[:, 0]; r = np.linalg.norm(q, axis=1); ro = np.hypot(j, h); te = np.arctan2(j, h); a = np.clip(1 - np.abs((i - .0005) / .0236) ** 1.9, 0, 1) ** (1 / 1.8); cima, baixo = np.arcsin(.0163 * a / .0262), np.arcsin(.0139 * a / .0262); A = math.radians(70)
    w = np.clip((cima + baixo) / A, 0, 1); f = np.clip((te - cima - .05) / np.maximum(1.42 - cima - .05, .1), 0, 1); w = w * (1 - f * f * (1.6 - .6 * f)) * (te > (cima - baixo) / 2) * np.clip((.041 - r) / .006, 0, 1) * (h > -.004); perde = ro * (1 - np.sqrt(np.maximum(1 - 2 * w * (1 - w) * (1 - math.cos(A)), 0)))
    fora = (h[:, None] * np.array([1., 0, 0]) + j[:, None] * C.OE2) / np.maximum(ro, 1e-6)[:, None]; fora[:, 0] *= np.where(p[:, 0] < 0, -1, 1); return w, perde, fora
def nas_palpebras(v, W):
    """The lids' own share put in the table of who carries each point: the upper one turns, the lower one stays on the head."""
    w = palpebras(v)[0].astype(F32); W = W.copy(); b = IDX['palpebraE'], IDX['palpebraD']; W[:, IDX['cabeca']] += W[:, b[0]] + W[:, b[1]]; W[:, b] = 0; g = np.flatnonzero(w > 0); W[g] *= (1 - w[g])[:, None]; W[g, np.where(v[g, 0] >= 0, *b)] = w[g]; return W


def poucos(W, n):
    """The n strongest carriers of each point: bones and weights."""
    i = np.argsort(-W, 1)[:, :n]; w = np.take_along_axis(W, i, 1); w[w < .004] = 0; return i.astype(np.uint8), (w / w.sum(1, keepdims=True)).astype(F32)


def pesos_pelo(g):
    """The hair: its root on the skin that bears it, its fall on the hangers. m: the metres of hair above a point; dono: the place along the crest (0 to 1 what falls to the right, 10 to 11 to the left), 2 the forelock, 3 the tail, 4 the lashes, on the lids."""
    m, d = g['m'], g['dono']; W = np.zeros((len(m), 72), F32); est = [o for _, o in C.CRISTA]; s = np.linalg.norm(np.diff(np.array([p for p, _ in C.CRISTA]), axis=0), axis=1); s = np.concatenate([[0], np.cumsum(s)]); s /= s[-1]; sobe = lambda x: (lambda q: q * q * (3 - 2 * q))(np.clip(x, 0, 1))
    from massa import pesos; T = np.zeros((len(est), 72), F32)
    for k, o in enumerate(pesos(est, len(est))):
        for b, w in o.items(): T[k, IDX[b]] = w
    # the mane. Between two hangers the share is straight: so, when both turn, the roots between them stay on the crest. Each lock is more or less deep in its hangers than the next: no two are carried alike
    a = np.flatnonzero((d < 1.5) | (d > 9)); x = np.clip(np.where(d[a] > 9, d[a] - 10, d[a]), 0, 1); esq = d[a] > 9; j = np.clip(np.searchsorted(s, x, 'right') - 1, 0, len(s) - 2); u = ((x - s[j]) / (s[j + 1] - s[j]))[:, None]; raiz = T[j] * (1 - u) + T[j + 1] * u
    Q = np.array([p for p, _ in C.CRISTA]); fx = np.linspace(0, 1, 400); fina = np.stack([np.interp(fx, s, Q[:, k]) for k in range(3)], 1); onde = lambda b: fx[np.argmin(((fina - C.ESQ.cab[b]) ** 2)[:, 1:].sum(1))]; H3 = [onde('crina%d' % i) for i in (1, 2, 3)]; eu = onde('crinaE')
    solta = .86 + .14 * np.sin(x * 61 + 1.3) * np.sin(x * 23 + .4); baixo = 1 + .30 * np.sin(x * 47 + 2.) * np.sin(x * 29); q = sobe((m[a] - .004) / .080) * solta; z = sobe((m[a] - .055) / (.140 * baixo)); c = np.interp(x, H3, np.arange(3)); j = np.minimum(c.astype(int), 1); u = c - j; r = np.arange(len(a)); sol = np.zeros_like(raiz)
    for k, w in ((0, 1 - u), (1, u)): sol[r, IDX['crina1'] + j + k] += w * (1 - z); sol[r, IDX['crina4'] + j + k] += w * z
    sol[esq] = 0; sol[esq, IDX['crinaE']] = 1; q = np.where(esq, sobe((m[a] - .004) / .080) * np.clip((.125 - np.abs(x - eu)) / .04, 0, 1), q)[:, None]; W[a] = raiz * (1 - q) + sol * q
    a = np.flatnonzero((d > 1.5) & (d < 2.5)); q = sobe(m[a] / .045); z = sobe((m[a] - .060) / .100); W[a, IDX['cabeca']] = 1 - q; W[a, IDX['topete1']] = q * (1 - z); W[a, IDX['topete2']] = q * z
    a = np.flatnonzero((d > 3.5) & (d < 5)); f = g['f'][(g['f'] >= a[0]).all(1) & (g['f'] <= a[-1]).all(1)] - a[0] if len(a) else np.zeros((0, 4), int); fio = connected_components(coo_matrix((np.ones(3 * len(f)), (np.repeat(f[:, 0], 3), f[:, 1:].ravel())), (len(a), len(a))), False)[1]; w = palpebras(g['v'][a][np.unique(fio, return_index=True)[1][fio]])[0]; W[a, IDX['cabeca']] = 1 - w; W[a, np.where(g['v'][a, 0] >= 0, IDX['palpebraE'], IDX['palpebraD'])] = w  # (a lash goes, whole, with the rim at its root: the first point of each strand)
    a = np.flatnonzero((d > 2.5) & (d < 3.5)); y = np.array(C.RABO); e = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(y, axis=0), axis=1))]); x = g['t'][a] * e[-1]; c = np.clip(np.interp(x, e, np.arange(7)) - .5, -.5, 5); j = np.clip(np.floor(c).astype(int), 0, 4); u = np.clip(c - j, 0, 1); W[a, IDX['cauda1'] + j] = 1 - u; W[a, IDX['cauda1'] + j + 1] += u
    b = np.clip(-c, 0, .5); W[a] *= (1 - b)[:, None]; W[a, IDX['bacia']] += b
    return W


# ================================================================================================================ turning the skin
def mistura(W, R, t):
    """W: a sparse n×72. Each point's own turn and shift: n×12."""
    return W @ np.concatenate([R.reshape(72, 9), t], 1)
def leva(v, B): return np.einsum('nij,nj->ni', B[:, :9].reshape(-1, 3, 3), v) + B[:, 9:]
def normais(v, f): v = np.ascontiguousarray(v, float); n = np.empty_like(v); massa.lib().normais(massa._p(v), ctypes.c_long(len(v)), massa._p(np.ascontiguousarray(f, np.int32)), ctypes.c_long(len(f)), massa._p(n)); return n
def volta(d, B): return np.einsum('nji,nj->ni', B[:, :9].reshape(-1, 3, 3), d)
def esparsa(i, w): n, k = i.shape; return csr_matrix((w.ravel(), i.ravel().astype(int), np.arange(0, n * k + 1, k)), (n, 72))


# ================================================================================================================ what corrects it
# five regions of the skin, each called by its own joints: the four quarters (each leg with its shoulder or thigh) and the neck. A point obeys one region only, so a page keeps few numbers a point.
FRENTE, TRAS = ['escapula', 'umero', 'antebraco', 'canela', 'quartela', 'casco'], ['femur', 'tibia', 'canelaT', 'quartelaT', 'cascoT']
REGIOES = [('E', [b + 'E' for b in TRAS]), ('D', [b + 'D' for b in TRAS]), ('E', [b + 'E' for b in FRENTE]), ('D', [b + 'D' for b in FRENTE]), ('', ['pescoco1', 'pescoco2', 'pescoco3', 'pescoco4', 'cabeca'])]; FORMAS = 6


def dobras(R):
    """How far each bone is turned on its father (about the axis that runs from side to side; radians), 72 of them."""
    pai = [IDX.get(o[1], -1) if o[1] else -1 for o in C.OSSOS]; q = np.zeros(72)
    for b, p in enumerate(pai):
        if p >= 0: r = R[p].T @ R[b]; q[b] = math.atan2(r[2, 1], r[2, 2])
    return q
def chamada(q, bs): x = q[[IDX[b] for b in bs]]; return np.concatenate([[1], x, x * x])  # (what the joints of a region say: a line and its bend)


def _liso(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mascaras(v, W):
    """For each point its region and how much of the correction it takes: nothing on the hooves, on the face, on the middle lines where two regions meet."""
    b = lambda ns: W[:, [IDX[n] for n in ns]].sum(1); x, y, z = v.T; pesc = (y - 1.42) * .80 + (z - .62) * .60; tr = z < .02; reg = np.where(pesc > 0, 4, np.where(tr, 0, 2) + (x < 0)); casco = b(['cascoE', 'cascoD', 'cascoTE', 'cascoTD'])
    k = _liso(np.abs(z - .02), .02, .14) * np.maximum(_liso(np.abs(x), .004, .05), 0) * (1 - _liso(casco, .75, .98)); u = _liso(np.abs(pesc), .01, .12)
    k = np.where(reg == 4, u, k * u); s = (np.array([x, y - 2.0, z - 1.035]).T) @ C.Hd; face = b(['cabeca', 'mandibula']) * _liso(s, .10, .22); return reg, k * (1 - face)


def assenta_no_campo(V, alvo, c, e=.003, voltas=5, teto=.05):
    """Moves each point along the field's slope to the level it had at the bind."""
    X = V.copy()
    for j in range(voltas):
        f = c.mede(X)
        if j % 2 == 0: g = np.stack([c.mede(X + d) - f for d in np.eye(3) * e], 1) / e; g2 = np.maximum((g * g).sum(1), .25)
        X -= (np.clip(f - alvo, -.012, .012) / g2)[:, None] * g
    d = X - V; m = np.linalg.norm(d, axis=1, keepdims=True); return d * np.minimum(1, teto / np.maximum(m, 1e-9))


def aprende(v, f, W, L, tmp, por=16, fala=True):
    """The shapes: over many moments of the three gaits, what the sculpture has and the turned skin has not. Returns region, shapes (n×FORMAS×3, before the turn) and, for each region, how its joints call them."""
    S = csr_matrix(W); reg, k = mascaras(v, W); alvo = Campo(L).mede(v); A = _vizinhos(f, len(v)); aresta = np.linalg.norm(v[f[:, 0]] - v[f[:, 1]], axis=1).mean(); D, Q = [], []; t0 = time.time(); couro = .5 * C.onde_couro(v)[:, None]
    for vel, S_ in ((1.7, 1.69), (3.6, 2.36), (11, 5.6)):
        q = quadros(os.path.join(tmp, 'aprende.f32'), v=vel, n=por, fps=por * vel / S_ * .97)
        for i in range(por):
            t = q['t'][i].copy(); t[:, 2] -= q['w'][i]; R = q['R'][i]; T = mistura(S, R, t); V = leva(v, T); c = Campo(L, {n: (R[b], t[b]) for b, n in enumerate(NOMES)}); d = volta(assenta_no_campo(V, alvo, c), T) * k[:, None]
            for _ in range(max(int((.017 / aresta) ** 2 * 2), 2)): d += .5 * (A @ d - d)
            for _ in range(max(int((.048 / aresta) ** 2 * 2), 2)): d += couro * (A @ d - d)  # (the hide of the ribs glides whole: it takes no print of what stirs under it)
            D.append(d.astype(F32)); Q.append(dobras(R))
        if fala: print('  learnt from %.1f m/s, %.0f s' % (vel, time.time() - t0), flush=True)
    D.append(np.zeros_like(D[0])); Q.append(np.zeros(72)); D = np.stack(D); F = np.zeros((len(v), FORMAS, 3), F32); cham = []
    for r, (_, bs) in enumerate(REGIOES):
        g = np.flatnonzero(reg == r); Y = D[:, g].reshape(len(D), -1); f_, G, falta = _ensina(Y, Q, bs); F[g] = f_.reshape(FORMAS, len(g), 3).transpose(1, 0, 2); cham.append(G)
        if fala: print('  region %d: %d points, greatest %.1f mm; of what it lacked %.0f %% is given back' % (r, len(g), np.abs(Y).max() * 1e3, 100 * (1 - falta)), flush=True)
    return reg, F, cham


def _ensina(Y, Q, bs, lam=.35):
    """From many moments (Y, one a row; Q, the joints in each; the last the bind) the few shapes that give them back, how the joints call them, and the share that is lost."""
    X = np.array([chamada(q, bs) for q in Q]); esc = X.std(0) + 1e-3; Z = X / esc; Z[:, 0] = 1; peso = np.ones(len(Z)); peso[-1] = 12; P = Z * peso[:, None]  # (at the bind, nothing)
    H = np.linalg.solve(P.T @ P + np.eye(Z.shape[1]) * lam, P.T @ (Y * peso[:, None])); U, s, Vt = np.linalg.svd(Z @ H, full_matrices=False); n = math.sqrt(len(Z)); F = Vt[:FORMAS] * s[:FORMAS, None] / n; G = np.linalg.lstsq(Z, U[:, :FORMAS] * n, rcond=None)[0]; G[1:] /= esc[1:, None]
    return F, G, float(((Y - X @ G @ F) ** 2).sum() / max(float((Y ** 2).sum()), 1e-12))


# where the flesh folds and the hide does not follow it down (a place at the bind, how far about it, how much): behind the stifle when the thigh comes forward, before the elbow when the arm does, behind it, in the flank; and behind the knee, where it folds as skin does and is only kept from turning over
PONTES = [((.160, .860, -.605), .25, 1.), ((.115, .830, .600), .17, .7), ((.125, .855, .385), .15, .6), ((.180, .930, -.215), .18, .5), ((.118, .475, .425), .08, .04)]
PONTES_PAGINA = PONTES[:3] + [((.190, .960, -.225), .24, 1.), ((.212, 1.055, .375), .15, .7)] + PONTES[4:]  # (the page's triangles are four times as large: its flank needs more room to give way, and behind the triceps, when the arm comes forward, they shut like a knife)
def membrana(p, f, A, w, h, L):
    """The hide as a thin sheet over the flesh: where w is 1 it is drawn tight over L metres, bridges the hollows and never cuts into what lies beneath. Where the skin has been turned in upon itself it is first laid open. Returns how far each point leaves the flesh."""
    n = normais(p, f); m = n
    for _ in range(6): m = A @ m
    dobra = ((n * nrm(m)).sum(1) < .62).astype(float) * (w > 0)
    for _ in range(7): np.maximum.at(dobra, f.ravel(), np.repeat(dobra[f].max(1), 3) * .88)
    x = p.astype(F32); k = (.5 * dobra * (w > 0)).astype(F32)[:, None]
    for _ in range(int(.040 ** 2 / (.25 * h * h)) if dobra.any() else 0): x = x + k * (A @ x - x)
    q = x.copy(); n = normais(q, f).astype(F32); k = (.5 * w.astype(F32))[:, None]
    for _ in range(int(L * L / (.25 * h * h))): x = x + k * (A @ x - x); x -= n * np.minimum(((x - q) * n).sum(1), 0)[:, None]
    return (x - p).astype(float)
def pontes(v, f, W, reg, F, cham, tmp, L=.10, por=16, fala=True, onde=PONTES):
    """The lesson fitted again with those bridges in it. What is hollow at the bind already is little touched: it is what the pose digs that is filled."""
    a = np.stack([np.abs(v[:, 0]), v[:, 1], v[:, 2]], 1); w = np.zeros(len(v))
    for c, r, q in onde: w = np.maximum(w, q * np.clip(1.6 * (1 - np.linalg.norm(a - c, axis=1) / r), 0, 1))
    w *= np.clip(np.abs(v[:, 0]) / .03, 0, 1); f = _tri(f); j = f[w[f].max(1) > 0]; u, t_ = np.unique(j, return_inverse=True); j = t_.reshape(-1, 3); A = _vizinhos(j, len(u)); vu_ = v[u]; h = np.linalg.norm(vu_[j[:, 0]] - vu_[j[:, 1]], axis=1).mean(); S = csr_matrix(W)[u]; vu, wu, k = v[u], w[u], mascaras(v, W)[1][u]
    s0 = np.linalg.norm(membrana(vu, j, A, wu, h, L), axis=1); Q, E, t0 = [], [], time.time()
    for vel, S_ in ((1.7, 1.69), (3.6, 2.36), (11, 5.6)):
        q = quadros(os.path.join(tmp, 'aprende.f32'), v=vel, n=por, fps=por * vel / S_ * .97)
        for i in range(por):
            x = dobras(q['R'][i]); d = vu.copy(); T = mistura(S, q['R'][i], q['t'][i])
            for r, (_, bs) in enumerate(REGIOES): g = reg[u] == r; d[g] += np.einsum('k,nkj->nj', chamada(x, bs) @ cham[r], F[u][g])
            V = leva(d, T); e = membrana(V, j, A, wu, h, L); s = np.linalg.norm(e, axis=1); E.append((volta(e, T) * (k * np.clip(1 - .6 * s0 / np.maximum(s, 1e-9), 0, 1))[:, None]).astype(F32)); Q.append(x)
    E.append(np.zeros_like(E[0])); Q.append(np.zeros(72)); E = np.stack(E); F2, novo = F.copy(), []
    for r, (_, bs) in enumerate(REGIOES):
        g = np.flatnonzero(reg == r); m = np.full(len(v), -1); m[g] = np.arange(len(g)); z = m[u] >= 0; antes = np.array([chamada(q, bs) for q in Q]) @ cham[r] @ F[g].transpose(1, 0, 2).reshape(FORMAS, -1); Y = antes.reshape(len(Q), len(g), 3).copy(); Y[:, m[u[z]]] += E[:, z]
        if not z.any() or np.abs(E[:, z]).max() < 1e-4: novo.append(cham[r]); continue
        f_, G, falta = _ensina(Y.reshape(len(Q), -1), Q, bs, .1); F2[g] = f_.reshape(FORMAS, len(g), 3).transpose(1, 0, 2); novo.append(G)
        if fala: d = (np.array([chamada(q, bs) for q in Q]) @ G @ f_).reshape(len(Q), len(g), 3) - antes.reshape(len(Q), len(g), 3); p = d[:, m[u[z]]]; e = E[:, z]; print('  region %d: the hide bridges at most %.1f mm; the shapes give back %.0f %% of the bridge and %.1f %% of all' % (r, np.linalg.norm(e, axis=2).max() * 1e3, 100 * (1 - ((p - e) ** 2).sum() / (e ** 2).sum()), 100 * (1 - falta)), flush=True)
    if fala: print('  the bridges, %d points, %.0f s' % (len(u), time.time() - t0), flush=True)
    return F2, novo


def pontes_da_pagina(v, f, w, reg, F, cham, tmp):
    """The same bridges fitted once more, on the page's own net and with its own four carriers: a fold that shuts cleanly on the studio's skin turned over on triangles four times as large."""
    i, k = poucos(w, 4); return pontes(v, f, np.asarray(esparsa(i, k).todense(), F32), reg, F, cham, tmp, onde=PONTES_PAGINA)


def leva_a_licao(z, v, W):
    """An older lesson, for a form that has changed a little since (a finger here and there): each point takes it from the nearest of its own region."""
    from scipy.spatial import cKDTree; reg = mascaras(v, W)[0]; F = np.zeros((len(v), FORMAS, 3), F32)
    for r in range(5): a, b = np.flatnonzero(z['reg'] == r), np.flatnonzero(reg == r); D, i = cKDTree(z['v'][a]).query(v[b], k=4); p = 1 / (D + 1e-5) ** 2; p /= p.sum(1, keepdims=True); F[b] = np.einsum('nk,nkfx->nfx', p, z['F'][a[i]])
    return reg, F, [np.array(q, float) for q in z['cham']]


def prova(v, W, reg, F, cham, L, tmp):
    """How far the skin in movement is from the sculpture in the same pose, without the corrections and with them: two moments of each gait."""
    S = csr_matrix(W); alvo = Campo(L).mede(v); vale = mascaras(v, W)[1] > .5; sai = []
    for vel, fps in ((1.7, 4.1), (3.6, 4.1), (11, 7.3)):
        q = quadros(os.path.join(tmp, 'prova.f32'), v=vel, n=3, fps=fps)
        for i in (1, 2):
            t = q['t'][i].copy(); t[:, 2] -= q['w'][i]; R = q['R'][i]; T = mistura(S, R, t); c = Campo(L, {n: (R[b], t[b]) for b, n in enumerate(NOMES)}); x = dobras(R); d = np.zeros_like(v)
            for r, (_, bs) in enumerate(REGIOES): g = reg == r; d[g] = np.einsum('k,nkj->nj', chamada(x, bs) @ cham[r], F[g])
            sai.append([np.abs(c.mede(leva(v + e, T)) - alvo)[vale] for e in (0 * v, d)])
    a, b = [np.concatenate([s[k] for s in sai]) for k in (0, 1)]; print('  against the sculpture, %d points in 6 poses: bones alone %.1f mm in the mean, %.1f mm at the worst twentieth; corrected %.1f and %.1f' % (vale.sum(), a.mean() * 1e3, np.quantile(a, .95) * 1e3, b.mean() * 1e3, np.quantile(b, .95) * 1e3), flush=True); return a.mean(), b.mean()


# ================================================================================================================ the masses at work, the breath, the nostrils, the lids: each a push along the skin's own normal (metres when full)
OBRA = ['respira', 'narina', 'pisca', 'peito', 'triceps', 'gluteo', 'perna', 'barriga', 'tremor', 'nadega', 'corvejao']
def obras(v, n, L):
    """n×11: how far each work moves each point. Left and right are told by the point's own side."""
    def perto(nomes, larga):
        d = Campo([m for m in L if m.nome.rstrip("'") in nomes and m.sinal > 0 and m.tipo not in (ABRE, FECHA, RELEVO)]).mede(v); return np.exp(-np.maximum(d - .004, 0) ** 2 / larga ** 2)
    x, y, z = v.T; O = np.zeros((len(v), len(OBRA)), F32); lado = np.abs(n[:, 0])
    O[:, 0] = .009 * np.exp(-((z - .02) / .26) ** 2 - ((y - 1.10) / .20) ** 2) * lado - .012 * np.exp(-((z + .24) / .08) ** 2 - ((y - 1.17) / .13) ** 2) * lado  # (the ribs open, the flank falls in: then the other way)
    s = np.abs(x)[:, None] * (1, 0, 0) + np.stack([0 * x, y, z], 1); q = s - np.array(C.H(.525, -.045, .040)); fora = nrm(v - np.stack([0 * x, y, z], 1) * 1.) ; O[:, 1] = .0080 * np.exp(-(q ** 2).sum(1) / .020 ** 2); _, perde, r_ = palpebras(v); O[:, 2] = (perde * 1.06) * (n * r_).sum(1)
    for i, nomes, a, w in ((3, ('peitoral', 'braquiocefalico'), .007, .018), (4, ('triceps-longo', 'triceps-lateral'), .014, .020), (5, ('gluteo', 'biceps-femoral', 'semitendinoso', 'fascia-lata'), .016, .024), (6, ('perna', 'gastrocnemio', 'extensor-longo'), .006, .014)): O[:, i] = a * perto(nomes, w)
    O[:, 3] *= _liso(z, .50, .60) * (1 - _liso(y, 1.16, 1.36)); O[:, 5] *= _liso(y, .80, 1.0); O[:, 6] *= _liso(y, .62, .74) * (1 - _liso(y, .92, 1.0))
    O[:, 7] = -.040 * (1 - _liso(y, .90, 1.12)) * _liso(y, .70, .80) * np.exp(-((z + .02) / .25) ** 4) * np.maximum(-n[:, 1], 0) ** .5 * _liso(z, -.34, -.16) * (1 - _liso(z, .22, .36))
    # (a fly: the thin muscle of the hide shivers over the shoulder, in ripples a hand long that run down; and the buttock, drawn flatter where it juts, its muscles long, when the thigh comes forward)
    O[:, 8] = .0032 * np.exp(-((z - .40) / .13) ** 2 - ((y - 1.10) / .15) ** 2) * lado * np.sin((y * .9 + z * .5) / .034 * 2 * math.pi / 2)
    O[:, 9] = _liso(-z, .44, .56) * lado ** .3 * -.022 * np.exp(-((y - 1.14) / .115) ** 2)
    O[:, 10] = _liso(-z, .50, .62) * lado ** .3 * .026 * np.exp(-((y - .97) / .075) ** 2); return O  # (and the string that stands off behind the thigh when the hock is drawn up: it bridges buttock and shin)  # (the belly: 1 drawn up four centimetres, less than nothing hanging)


# ================================================================================================================ the models
def _tri(f): f = np.asarray(f); return f if f.shape[1] == 3 else np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
def _passa(de, v, n, *A):
    """What the fine skin knows, taken to another skin: from the four nearest points that look the same way."""
    from scipy.spatial import cKDTree; D, i = cKDTree(np.hstack([de['v'], .02 * de['n']])).query(np.hstack([v, .02 * n]), k=4); p = 1 / (D + 1e-5) ** 2; p /= p.sum(1, keepdims=True); return [np.einsum('nk,nk...->n...', p, a[i]) for a in A]


PELO, SOPRO, DO_AR = 5, 4., 14  # (the hair is a region of its own: its six shapes are called by the air — ajuste 14 to 19 — and are kept a quarter of their size)
def junta(pele, olhos, pelos, W, reg, F, cham, O, n):
    """One body of skin, eyes and hair: n carriers a point."""
    V, T, N, C_, K, WW, k = [], [], [], [], [], [], 0; cab = np.zeros((1, 72), F32); cab[0, IDX['cabeca']] = 1
    for m, w in [(pele, W)] + [(o, np.repeat(cab, len(o['v']), 0)) for o in olhos] + [(g, pesos_pelo(g)) for g in pelos]: V.append(m['v']); T.append(_tri(m['f']) + k); N.append(m['n']); C_.append(m['c']); K.append(m.get('k', np.full(len(m['v']), .55))); WW.append(w); k += len(m['v'])
    tl = [np.concatenate([np.asarray(m[a]) if m.get(a) is not None else np.zeros((len(m['v']), 3)) for m in [pele, *olhos, *pelos]]).astype(F32) for a in ('tg', 'lg')]; p = len(pele['v']); r = np.full(k, 255, np.uint8); r[:p] = reg; G = np.zeros((k, FORMAS, 3), F32); G[:p] = F; e = k
    for g in pelos[::-1]: a = len(g['v']); r[e - a:e] = PELO; G[e - a:e] = g['sop'] / SOPRO; e -= a
    Q = np.zeros((k, O.shape[1]), F32); Q[:p] = O; i, w = poucos(np.concatenate(WW), n)
    v = np.concatenate(V).astype(F32); f = np.concatenate(T).astype(np.int32); return dict(v=v, f=f, n=np.concatenate(N).astype(F32), c=np.concatenate(C_).astype(F32), k=np.concatenate(K).astype(F32), i=i, w=w, reg=r, F=G, O=Q, tg=tl[0], lg=tl[1], partes=np.array([p, sum(len(o['v']) for o in olhos)]), n0=barro.normais(v, f, 0).astype(F32), **{'cham%d' % j: c for j, c in enumerate(cham)})


def _saidas(v, m):
    """The ways out of a model; the points that a seam of the sheet parted (gemeos) take theirs together."""
    if 'gemeos' not in m: return normais(v, m['f'])
    if '_u' not in m: u = np.arange(len(v)); u[m['gemeos'][:, 0]] = m['gemeos'][:, 1]; m['_u'] = u, u[m['f']]
    u, f = m['_u']; return normais(v, f)[u]


def veste(m, R, t, ajuste=None):
    """The skin in a frame of the movement: turned by its bones, corrected by what the joints call, filled by what works. Returns a model of the studio."""
    if '_W' not in m: m['_W'] = esparsa(m['i'], m['w']); m['_g'] = [np.flatnonzero(m['reg'] == r) for r in range(6)]
    v = m['v'].astype(float).copy(); q = dobras(R)
    for r, (_, bs) in enumerate(REGIOES): g = m['_g'][r]; v[g] += np.einsum('k,nkj->nj', chamada(q, bs) @ m['cham%d' % r], m['F'][g])
    if ajuste is not None:
        g = m['_g'][PELO]; v[g] += SOPRO * np.einsum('k,nkj->nj', np.asarray(ajuste)[DO_AR:DO_AR + FORMAS], m['F'][g]); a = np.asarray(ajuste); p = m['partes'][0]; O = m['O'][:p]; e = m['v'][:p, 0] >= 0; ld = lambda k: np.where(e, a[k], a[k + 1]); d = O[:, 0] * (a[0] - .3) * 1.4 + O[:, 1] * a[1] + O[:, 2] * np.where(e, a[2], a[3]) + O[:, 3] * (ld(4) - .15) * 1.5 + O[:, 4] * (ld(6) - .15) * 1.5 + O[:, 5] * (ld(8) - .15) * 1.5 + O[:, 6] * (ld(10) - .15) * 1.5 + O[:, 7] * a[12] + O[:, 8] * (a[13] if len(a) > 13 else 0) + O[:, 9] * np.where(e, *[np.clip((-q[IDX['femur' + l]] - .03) / .32, 0, 1) for l in 'ED']) + O[:, 10] * np.where(e, *[np.clip((q[IDX['tibia' + l]] - .45) / .6, 0, 1) * np.clip((q[IDX['femur' + l]] + .35) / .35, 0, 1) for l in 'ED']); v[:p] += d[:, None] * m['n0'][:p]
    if '_t' not in m: m['_t'] = np.flatnonzero(np.where((m['i'] == IDX['topete1']) | (m['i'] == IDX['topete2']), m['w'], 0).sum(1) > .3)
    T = mistura(m['_W'], R, t); V = leva(v, T); n1 = _saidas(V, m); gira = lambda a: np.einsum('nij,nj->ni', T[:, :9].reshape(-1, 3, 3), a.astype(float)); r = dict(v=V, f=m['f'], n=nrm(n1 + gira(m['n'] - m['n0'])), c=m['c'], k=m['k']); a = m['_t']; r['n'][a] *= np.where(r['n'][a, 1:2] < 0, -1, 1); return r if 'tg' not in m else dict(r, tg=gira(m['tg']), lg=gira(m['lg']))  # (blown over the poll the forelock shows its other side: a strand is lit on the side it shows)


def faz(pasta, h=.0034, tmp=None, pele=130000, pagina=18450):
    """Both models. The fine one keeps the sculptor's form for the studio; the other is what a page carries."""
    t0 = time.time(); fala = lambda s: print('%5.0f s  %s' % (time.time() - t0, s), flush=True); tmp = tmp or pasta; os.makedirs(pasta, exist_ok=True); os.makedirs(tmp, exist_ok=True); L = C.massas(); M = C.ESQ.quadros({})
    guarda = os.path.join(tmp, 'forma-%g.npz' % h); c = Campo(L, M)
    if not os.path.exists(guarda): g, _, _ = C.esculpe(.006, {}); W0 = pesos_pele(g['v'], g['f'], L); fina, _, _ = C.esculpe(h, {}); np.savez(guarda, W0=W0.astype(np.float16), **{'g_' + a: g[a] for a in 'vfnc'}, **{'f_' + a: fina[a] for a in 'vfnc'})  # (kept: throw it away when the sculpture changes)
    z = np.load(guarda); W0 = z['W0'].astype(F32); g, fina = [{a: z[q + a] for a in 'vfnc'} for q in ('g_', 'f_')]; fala('the skin at the bind, %d points' % len(fina['v'])); ol = C.globos(M)
    poupar = C.poupa(fina, M); est = C.alisa(C.reduz(fina, pele, poupar), M, fina='corta'); W, = _passa(g, est['v'], est['n'], W0); W = nas_palpebras(est['v'], W / W.sum(1, keepdims=True)); fala('the studio\'s skin: %d points, %d triangles' % (len(est['v']), len(est['f'])))
    guarda = os.path.join(tmp, 'licao-%d.npz' % pele)
    if not os.path.exists(guarda): reg, F, cham = aprende(est['v'], est['f'], W, L, tmp); np.savez(guarda, v=est['v'], reg=reg, F=F, cham=np.array(cham, object))
    z = np.load(guarda, allow_pickle=True); igual = len(z['v']) == len(est['v']) and np.abs(z['v'] - est['v']).max() < 1e-6; reg, F, cham = (z['reg'], z['F'], [np.array(q, float) for q in z['cham']]) if igual else leva_a_licao(z, est['v'], W); print('' if igual else '  the lesson kept is of an earlier form: carried over'); prova(est['v'], W, reg, F, cham, L, tmp); F, cham = pontes(est['v'], est['f'], W, reg, F, cham, tmp); O = obras(est['v'], est['n'], L); fala('the corrections')
    a = junta(est, ol, [C.de_pelo(q) for q in C.pelos(c, M, m=30, so=13, q=3)], W, reg, F, cham, O, 8); np.savez_compressed(os.path.join(pasta, 'cavalo-estudio.npz'), **a); fala('the studio\'s model: %d points, %d triangles' % (len(a['v']), len(a['f'])))
    faz_pagina(pasta, h, tmp, pagina)


def faz_pagina(pasta, h=.0034, tmp=None, pele=18450, olho=(40, 12)):
    """What a page carries, out of the sculpture kept in tmp and of the studio's model in PASTA, which teaches it all it knows: thirty thousand triangles in all, four carriers a point."""
    t0 = time.time(); fala = lambda s: print('%5.0f s  %s' % (time.time() - t0, s), flush=True); tmp = tmp or pasta; L = C.massas(); M = C.ESQ.quadros({}); c = Campo(L, M); z = np.load(os.path.join(tmp, 'forma-%g.npz' % h)); fina = {a: z['f_' + a] for a in 'vfnc'}
    z = np.load(os.path.join(pasta, 'cavalo-estudio.npz')); p = int(z['partes'][0]); est = dict(v=z['v'][:p].astype(float), n=z['n'][:p].astype(float), f=z['f'][(z['f'] < p).all(1)]); W, reg, F, O, cham = np.asarray(esparsa(z['i'][:p], z['w'][:p]).todense(), F32), z['reg'][:p], z['F'][:p], z['O'][:p], [z['cham%d' % r].astype(float) for r in range(5)]
    pag = C.alisa(C.reduz(fina, pele, C.poupa(fina, M)), M, 6, olho=olho); fala('the page\'s skin: %d points, %d triangles' % (len(pag['v']), len(pag['f']))); w, f2, o2 = _passa(est, pag['v'], pag['n'], W, F, O); from scipy.spatial import cKDTree; r2 = reg[cKDTree(est['v']).query(pag['v'])[1]]; w = nas_palpebras(pag['v'], w / w.sum(1, keepdims=True)); o2[:, 2] = obras(pag['v'], pag['n'], L)[:, 2]
    fp, cp = pontes_da_pagina(pag['v'], pag['f'], w, r2, f2, cham, tmp); b = junta(pag, [], [], w, r2, fp, cp, o2, 4); poses = []  # (the first bridges only show the edges what they will live through)
    for vel, S, n in ((1.7, 1.69, 12), (3.6, 2.36, 12), (11, 5.6, 24)):
        q = quadros(os.path.join(tmp, 'aprende.f32'), v=vel, n=n, fps=n * vel / S * .97)
        for i in range(n): V = veste(b, q['R'][i], q['t'][i], q['ajuste'][i])['v']; poses.append((V, np.einsum('nij,nj->ni', mistura(b['_W'], q['R'][i], q['t'][i])[:, :9].reshape(-1, 3, 3), pag['n'])))
    a = np.sort(pag['f'], 1); pag = C.arestas_do_fino(pag, est, M, poses); fala('edges turned: %d triangles are others' % (len(np.unique(np.concatenate([a, np.sort(pag['f'], 1)]), axis=0)) - len(a)))
    f2, cham = pontes_da_pagina(pag['v'], pag['f'], w, r2, f2, cham, tmp); pag = C.luz_do_fino(pag, est, M); fala('its corrections and its light'); pelos = pelos_da_pagina(c, M); fala('hair for a page: %s triangles' % [len(_tri(q['f'])) for q in pelos])
    b = junta(pag, C.globos(M, 24), pelos, w, r2, f2, cham, o2, 4); b['fita'] = np.concatenate([q['fita'] for q in pelos]).astype(F32); assert len(b['f']) <= 30000, len(b['f']); np.savez_compressed(os.path.join(pasta, 'cavalo-pagina.npz'), **b); escreve_pagina(pasta, b); fala('the page\'s model: %d points, %d triangles' % (len(b['v']), len(b['f']))); import relevo; relevo.faz(pasta, tmp, h=h)


def _deita(g):
    """A page's strand is made as a roof of two slopes, and goes as a flat ribbon, half as high, lit across as the round lock it stands for: without its ridge it can bend at twice as many places for the same triangles."""
    x, f = g['fita'][:, 0], g['f']; meio = (np.abs(x) < .05) & (g['fita'][:, 3] > 0); p = np.flatnonzero(meio); v, n = g['v'].copy(), g['n'].copy(); sobe = (v[p] - (v[p - 1] + v[p + 1]) / 2) / 2
    for e in (p - 1, p + 1): v[e] += sobe; n[e] = nrm(1.8 * n[e] - .8 * n[p])
    a = f[meio[f[:, 1]]]; f = np.concatenate([f[~meio[f].any(1)], np.stack([a[:, 0], a[:, 1] + 1, a[:, 2] + 1, a[:, 3]], 1)]); j = np.cumsum(~meio) - 1; g = {k: (a if k == 'f' else a[~meio]) for k, a in dict(g, v=v, n=n).items()}; g['f'] = j[f]; return g


def pelos_da_pagina(c, M):
    """The page's hair: few and broad ribbons. Those that share an edge (the two roofs, the mane's and the forelock's) are lit there as one."""
    pelos = [_deita(C.de_pelo(q)) for q in C.pelos(c, M, m=4, so=13, q=3)]
    for q in pelos: j = np.unique(np.round(q['v'] * 1e7).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); n = np.zeros((j.max() + 1, 3)); np.add.at(n, j, q['n']); a = np.bincount(j)[j] > 1; q['n'][a] = nrm(n[j[a]])
    return pelos


def penteia(pasta):
    """The page's hair alone, made again: the skin, the eyes and the sheet of the relief stay as they are, to the last bit. For when only crina.py changes."""
    a = os.path.join(pasta, 'cavalo-pagina.npz'); b = abre(a); n = len(b['v']); k = n - len(b['fita']); M = C.ESQ.quadros({}); pelos = pelos_da_pagina(Campo(C.massas(), M), M)
    x = junta(dict(v=np.zeros((0, 3)), f=np.zeros((0, 3), int), n=np.zeros((0, 3)), c=np.zeros((0, 3))), [], pelos, np.zeros((0, 72), F32), np.zeros(0, np.uint8), np.zeros((0, FORMAS, 3), F32), [], np.zeros((0, b['O'].shape[1]), F32), 4); fita = np.concatenate([q['fita'] for q in pelos]).astype(F32); fita[fita[:, 3] == 0, 3] = .002
    d = {q: np.concatenate([b[q][:k], x[q].astype(b[q].dtype)]) for q in b if len(b[q]) == n and q != 'uv'}; d['f'] = np.concatenate([b['f'][(b['f'] < k).all(1)], x['f'] + k]).astype(b['f'].dtype); d['fita'] = fita; d = dict(b, **d); d['uv'] = np.concatenate([b['uv'][:k], np.zeros((len(fita), 2), F32)]); assert len(d['f']) <= 30000, len(d['f']); np.savez_compressed(a + '.novo.npz', **d); os.replace(a + '.novo.npz', a); escreve_pagina(pasta, d); print('the page\'s model, combed: %d points, %d triangles' % (len(d['v']), len(d['f'])))


LARGA = .051
def escreve_pagina(pasta, m):
    """The page's file: a .bin of plain arrays, and a .json that says of each where it begins, of what kind its numbers are and how many of them make one (um)."""
    def inteiros(nome, a, um, t): q = np.round(np.asarray(a, float) * (um or 1)); lim = np.iinfo(t); assert q.min() >= lim.min and q.max() <= lim.max, '%s does not fit in %s: %g to %g' % (nome, t, q.min(), q.max()); return q.astype(t)  # (it was clipped in silence: the belly, drawn up four centimetres, stopped at three and a quarter)
    tg = m['tg'].copy(); pl = m.get('pelame', tg[:0]); tg[:len(pl)] = pl  # (in the model the coat's way has a name of its own: the studio lights as hair whatever has a tg)
    partes = [('v', m['v'], 12000, '<i2', 'where, metres'), ('n', m['n'], 127, 'i1', 'the way out'), ('c', m['c'], 255, 'u1', 'colour'), ('k', m['k'], 255, 'u1', 'how rough; a fifth or less is water'), ('tg', tg, 127, 'i1', 'the way the hair runs; on the skin, the way its coat does (relevo.py)'), ('i', m['i'], 0, 'u1', 'the four bones that carry it'), ('w', m['w'], 65535, '<u2', 'how much each (divide by their sum)'), ('reg', m['reg'], 0, 'u1', 'region of the corrections (5: hair, whose six shapes are called by ajuste 14 to 19, four times; 255: none)'),
              ('F', m['F'].reshape(len(m['v']), -1), 400000, '<i2', 'metres: %d shapes' % FORMAS), ('O', m['O'], 500000, '<i2', 'metres: the works, along the normal (pisca: ajuste[2] at the left, x >= 0, ajuste[3] at the right); the last two are called by the thigh and the shin (their turns on their fathers, radians): nadega clamp((-femur - .03) / .32); corvejao clamp((tibia - .45) / .6) * clamp((femur + .35) / .35)'), ('f', m['f'], 0, '<u2', 'triangles'), ('fita', m['fita'] * (.5, 1, 1, 1 / LARGA) + (.5, 0, 0, 0), 255, 'u1', 'the hair only (the last points): across its ribbon, along it from the root, a number of the ribbon\'s own, its half breadth (one: %g m; .004 or less: a hair by itself, a lash)' % LARGA)] + ([('uv', m['uv'], 65535, '<u2', 'its place on the sheet of cavalo-relevo.png, the first row at 0 (relevo.py; the skin only)'), ('gemeos', m['gemeos'], 0, '<u2', 'a point that a seam of the sheet parted, and the one it was: their ways out are worked out together')] if 'uv' in m else [])
    o, B, j = 0, [], dict(pontos=len(m['v']), triangulos=len(m['f']), ossos=NOMES, regioes=[bs for _, bs in REGIOES], chamadas=[m['cham%d' % r].round(5).tolist() for r in range(5)], obras=OBRA, pelo=dict(regiao=PELO, ajuste=DO_AR, vezes=SOPRO), listas={})
    for n, a, um, t, que in partes: a = np.ascontiguousarray(inteiros(n, a, um, t)); b = a.tobytes(); b += b'\0' * (-len(b) % 4); j['listas'][n] = dict(inicio=o, por=int(a.size // len(a)), quantos=len(a), tipo={'<i2': 'i16', 'i1': 'i8', 'u1': 'u8', '<u2': 'u16'}[t], um=um, que=que); o += len(b); B.append(b)
    open(os.path.join(pasta, 'cavalo-pagina.bin'), 'wb').write(b''.join(B)); json.dump(j, open(os.path.join(pasta, 'cavalo-pagina.json'), 'w'), separators=(',', ':'))


def confere(pasta, tmp=None):
    """The page's file, opened and dressed by pagina.js, against the same frames dressed here: they may differ by what the whole numbers round off, less than a millimetre. And the two sides of a seam of the sheet stay in one place, to the last bit."""
    tmp = tmp or pasta; os.makedirs(tmp, exist_ok=True); m = abre(os.path.join(pasta, 'cavalo-pagina.npz')); mau = 0
    for v, n, fps in ((0, 4, 3), (1.7, 5, 6), (3.6, 5, 9), (11, 5, 12)):
        a = os.path.join(tmp, 'confere.f32'); q = quadros(a, v=v, n=n, fps=fps); fala = subprocess.run(['node', os.path.join(AQUI, 'pagina.js'), pasta, a, a + '.v'], check=True, capture_output=True, text=True).stdout.strip(); J = np.fromfile(a + '.v', F32).reshape(n, -1, 3); d = max(np.linalg.norm(veste(m, q['R'][i], q['t'][i], q['ajuste'][i])['v'] - J[i], axis=1).max() for i in range(n)); g = m.get('gemeos', np.zeros((0, 2), int)); s = float(np.abs(J[:, g[:, 0]] - J[:, g[:, 1]]).max(initial=0)); mau += d > .001 or s > 0; print('%4.1f m/s: greatest difference %.2f mm; the seams open by %g mm; %s%s' % (v, d * 1e3, s * 1e3, fala, '   <<' if d > .001 or s > 0 else ''))
    return mau


def abre(arquivo): z = np.load(arquivo); return {k: z[k] for k in z.files}


if __name__ == '__main__':
    k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); r = [a for a in sys.argv[1:] if '=' not in a]
    if r[0] == 'faz': faz(r[1], float(k.get('h', .0034)))
    if r[0] == 'pagina': faz_pagina(r[1], float(k.get('h', .0034)), k.get('tmp'))
    if r[0] == 'penteia': penteia(r[1])
    if r[0] == 'confere': sys.exit(1 if confere(r[1], k.get('tmp')) else 0)
