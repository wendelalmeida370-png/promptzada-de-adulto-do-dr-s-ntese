# romano_rostos: the five Romans one plays against — tita gaio severo domicia velho —, each a bust cut in sardonyx over a field of its own colour;
# and the KIT of the living head: romano_cabeca's head in the round set among the clay of romano_b (hair, cloth, hands), seen by the same eye.
#   py.sh oficina/povos/romano_rostos.py tita [key …] [--meio] [--folha]          from romano_rostos import Rede, cabeca_viva, …
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from romano_b_corpo import *
from romano_b_corpo import _rx, _ry, _rz
import romano_b_barro as rb
import romano_cabeca as rc
import hashlib
sys.path.insert(0, os.path.join(os.path.dirname(NOBRE), 'gente'))
import barro as tela_z                                                   # (the clay studio's z-buffer: triangles seen by an eye)

RED = os.path.join(os.environ.get('TAB_RASCUNHO') or tempfile.gettempdir(), 'romano', 'c', 'redes')


# ------------------------------ meshes among the clay ------------------------------
class Rede:
    """A mesh that stands in a Massa as if it were clay. v, n in the world; f triangles; l: what each point was before it was moved (for the painter);
    diz(l, m) → a name for every pixel; m: a number a point. Its names are asked for in the same list as the clay's."""
    def __init__(self, v, f, l=None, m=None, diz=None, nome='pele', n=None, rasga=None):
        self.v, self.f = np.asarray(v, float), np.asarray(f, np.int32); self.l = self.v if l is None else l; self.m = np.zeros(len(v), np.int32) if m is None else m
        self.diz, self.nome, self.rasga = diz, nome, rasga; self.n = normais_de(self.v, self.f) if n is None else n


def normais_de(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; k = np.cross(b - a, c - a); n = np.zeros_like(v)
    for i in range(3):
        for j in range(3): n[:, j] += np.bincount(f[:, i], k[:, j], len(v))
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def _poe_rede(q, cam, W, H, D, N, I, base, nomes):
    p = q.v - cam.o; z = p @ cam.f; k = (1 / np.maximum(z, 1e-6) if cam.persp else 1.) / cam.half; hh = H / 2
    S = np.ascontiguousarray(np.stack([W / 2 + p @ cam.r * k * hh, H / 2 - p @ cam.u * k * hh, z], 1), np.float32); f = np.ascontiguousarray(q.f)
    Z = np.full(W * H, 1e30, np.float32); T = np.full(W * H, -1, np.int32); B = np.zeros((W * H, 2), np.float32); b_ = tela_z
    b_.lib().traca(b_._p(S), b_._p(f), b_._l(len(f)), b_._l(W), b_._l(H), b_._p(Z), b_._p(T), b_._p(B)); i = np.flatnonzero(T >= 0)
    if not len(i): return
    t = f[T[i]]; w = np.stack([1 - B[i].sum(1), B[i, 0], B[i, 1]], 1); at = lambda a: (a[t] * w[..., None]).sum(1); zz = Z[i].copy(); r = None
    if q.rasga is not None:                                              # (where the lips part: the hollow of the mouth)
        r = q.rasga[T[i]]; zz[r] += .013
    d = zz < D.ravel()[i]; i, zz, t, w = i[d], zz[d], t[d], w[d]; r = None if r is None else r[d]; n = un_(at(q.n)); l = at(q.l); m = q.m[t[np.arange(len(t)), w.argmax(1)]]
    nome = np.full(len(i), q.nome, object) if q.diz is None else q.diz(l, m)
    if r is not None and r.any(): nome[r] = 'boca'; n[r] = -cam.f
    D.ravel()[i] = zz; N.reshape(-1, 3)[i] = np.stack([n @ cam.r, n @ cam.u, -(n @ cam.f)], 1); u, inv = np.unique(nome.astype(str), return_inverse=True)
    nomes.extend(str(a) for a in u if a not in nomes); I.ravel()[i] = np.array([base + nomes.index(a) for a in u])[inv]
    if q.guarda is not None: q.guarda.append((W, H, i, l, m))


un_ = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
Rede.guarda = None
TODOS = ['pele', 'labio', 'boca', 'dente', 'olho', 'iris', 'pupila', 'lume', 'sobr', 'cabelo', 'pano', 'pano2', 'rede']
_ve0 = rb._ve
def _ve(M, cam, W, H):
    """What romano_b's eye sees, and the meshes with it (also when the eye is the light's)."""
    D, N, I = _ve0(M, cam, W, H); redes = M.__dict__.get('redes', [])
    if not redes: return D, N, I
    n = len(M.I); nomes = TODOS + [q.nome for q in redes if q.nome not in TODOS]; del M.T[n:]
    for q in redes: _poe_rede(q, cam, W, H, D, N, I, n, nomes)
    M.T.extend(M.tag(a) for a in nomes)
    return D, N, I
rb._ve = _ve
def poe_rede(M, q): M.__dict__.setdefault('redes', []).append(q); return q


# ------------------------------ the living head ------------------------------
suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def puxa(v, lista):
    """Pulls the clay: each (where, how wide, which way, …) in mm, on both sides of the face (lado=0) or on one (1: its left)."""
    v = v.copy()
    for c, r, d, *lado in lista:
        for s in ((1, -1) if not lado or lado[0] == 0 else (lado[0],)):
            c_, d_ = np.array(c, float) * [s, 1, 1], np.array(d, float) * [s, 1, 1]; k = np.exp(-(((v - c_) / np.array(r, float)) ** 2).sum(1)); v += d_ * k[:, None] * (1 if abs(c[0]) > .5 else .5)
    return v


def abre_boca(H, v, f, l, m, abre, passo=1.):
    """The jaw let down by `abre` mm about its hinge before the ear: the skin is cut clean along the line of the lips, the upper one stays, the lower goes with
    the jaw, and the two meet in the corners. → v, f, l, m (the points of the line are two now)."""
    P = H['P']; k = sorted(H['T']['boca_meio']); L = P['boca_l']; v = v.copy(); x, z = v[:, 0], v[:, 2]; t = np.abs(x) / L; yl = P['boca_y'] + np.interp(t, k, [H['T']['boca_meio'][q] for q in k]) + np.sign(x) * P['boca_sobe'] * t
    d = yl - v[:, 1]; zona = (t < .985) & (z > 58) & (np.abs(d) < 6); presa = zona & (np.abs(d) < .30 * passo)
    for _ in range(4):                                                   # (a triangle that the line crosses gives it its nearest corner)
        q = f[zona[f].all(1)]; dq = np.where(presa[q], 0, d[q]); c = (dq.min(1) < 0) & (dq.max(1) > 0)
        if not c.any(): break
        i = np.where(presa[q[c]], 1e9, np.abs(d[q[c]])).argmin(1); presa[q[c][np.arange(len(i)), i]] = True
    v[presa, 1] = yl[presa]; l = l.copy(); l[presa, 1] = yl[presa]; d[presa] = 0; n = len(v); novo = np.arange(n); novo[presa] = n + np.arange(presa.sum()); baixo = d[f].mean(1) > 0; f = np.where(baixo[:, None], novo[f], f).astype(np.int32)
    v, l, m, d, t = (np.concatenate([a, a[presa]]) for a in (v, l, m, d, t)); lo = d > 0; lo[n:] = True; y, z = v[:, 1], v[:, 2]; c = 1 - np.sqrt(np.clip(1 - t * t, 0, 1)); h = 15 + 26 * np.clip(t - 1, 0, 2)
    w = np.where(lo, 1 - .6 * c * np.exp(-np.maximum(d, 0) / h), .4 * c * np.exp(-np.maximum(-d, 0) / h)); w = w * suave(-10, 34, z) * (1 - suave(-108, -165, y) * suave(60, 25, z)) * (1 - suave(-128, -190, y))
    a = abre / 95.; q = v.copy(); q[:, 1] -= a * w * (z + 5); q[:, 2] += a * w * (y + 18) * .9; return q, f, l, m


def cabeca_viva(H, passo=.95, boca=0., canto=0., puxoes=(), sobr=None, vira=(0, 0, 0), cabelo=None, nome=None):
    """A person of romano_cabeca as a mesh that lives: the brows put on, the mouth opened (mm), its corners lifted, the clay pulled; the head turned on
    its neck (vira: to its left, down, to its shoulder; radians). In millimetres. → dict(v, f, l, m, rasga, R, o)."""
    import json, pickle
    txt = json.dumps([H['P'], {k: sorted(v.items()) for k, v in H['T'].items()}, H['B'], H['L'], H['G'], H['lado'], H.get('pregas'), passo, sobr, cabelo], default=float, sort_keys=True); os.makedirs(RED, exist_ok=True)
    arq = os.path.join(RED, (nome or 'x') + '-' + hashlib.sha1(txt.encode()).hexdigest()[:12] + '.npz')
    if os.path.exists(arq): d = np.load(arq); v, f, m = d['v'].astype(float), d['f'], d['m']
    else:
        C = rc.Cabeca(H); ms = [] if not cabelo else rc.curto(C) if cabelo == 'curto' else rc.preso(C)
        if sobr: eixo, k = sobr; ms = ms + rc.sobrancelha(C, 2, eixo, **k)
        if ms: C.mechas(ms)
        M = C.malha(passo); v, f, m = rc.inteiras(M['v'], M['f'], M['m']); v = (v - [0, rc.OLHOS_Y, 0]) * 1000 / C.e; f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]).astype(np.int32)
        for a in os.listdir(RED):
            if a.startswith((nome or 'x') + '-'): os.remove(os.path.join(RED, a))
        np.savez_compressed(arq, v=v.astype(np.float32), f=f, m=m)
    l = v.copy(); rasga = None
    if boca: v, f, l, m = abre_boca(H, v, f, l, m, boca, passo)
    P = H['P']; x, y = l[:, 0], l[:, 1]; t = np.abs(x) / P['boca_l']
    if canto: k = np.exp(-((t - 1.02) / .42) ** 2 - ((y - P['boca_y']) / 15) ** 2) * (l[:, 2] > 30); v[:, 1] += canto * k; v[:, 0] += np.sign(x) * abs(canto) * .55 * k; v[:, 2] -= abs(canto) * .25 * k
    if puxoes: v = puxa(v, puxoes)
    g, b, r = vira; u = suave(-172, -66, l[:, 1])[:, None]; Rg = _ry(g) @ _rx(b) @ _rz(r); piv = np.array([0, -112., -28.])
    if any(vira): v = v + ((v - piv) @ Rg.T + piv - v) * u
    return dict(v=v, f=f, l=l, m=m, rasga=rasga, R=Rg, o=piv - Rg @ piv, H=H)


def diz_rosto(H, olhar=(0., 0.), pinta_labio=True):
    """The painter of a head: from where a point of the skin was, what it is."""
    P, T = H['P'], H['T']; tb = lambda n, t: np.interp(t, sorted(T[n]), [T[n][q] for q in sorted(T[n])])
    def diz(l, m):
        r = np.full(len(l), 'pele', object); x, y, z = l.T; s = np.sign(x) + (x == 0); r[m == rc.PANO] = 'pano'; c = m == rc.CABELO; testa = c & (np.abs(x) < 60) & (y < 34) & (y > 0) & (z > 45); r[c] = 'cabelo'; r[testa] = 'sobr'
        if pinta_labio: t = np.abs(x) / P['boca_l']; r[(m == rc.PELE) & (t < 1.0) & (z > 60) & (y < P['boca_y'] + tb('boca_cima', t) - .3) & (y > P['boca_y'] + tb('boca_baixo', t) + .3)] = 'labio'
        o = m == rc.OLHO; a = P['olhar_x'] * s + P['olhar_l'] + olhar[0]; b = P['olhar_y'] + olhar[1]; R = P['olho_r']; gx = x - s * P['olho_x'] - R * np.sin(a); gy = y - s * P['olho_torto'] - R * np.sin(b); d = np.hypot(gx, gy)
        r[o] = 'olho'; r[o & (d < P['iris_r'] * 1.02)] = 'iris'; r[o & (np.hypot(gx, gy - .5) < 2.75)] = 'pupila'; r[o & (np.hypot(gx + 1.7, gy - 2.3) < 1.05)] = 'lume'; return r
    return diz


class Busto:
    """A bust in a Massa: the mesh, and the place of its head (Q: metres, the origin between the eyes, as romano_b's heads) for the hair and what is worn."""
    def __init__(self, M, C, o=(0, 0, 0), R=None, e=1., diz=None, olhar=(0, 0)):
        R = np.eye(3) if R is None else R; o = np.asarray(o, float); k = C['H']['P']['escala'] * e / 1000; self.k = k; w = lambda p: np.asarray(p, float) @ R.T * k + o; self.w = w
        q = Rede(w(C['v']), C['f'], C['l'], C['m'], diz or diz_rosto(C['H'], olhar), rasga=C['rasga']); q.guarda = []; self.rede = poe_rede(M, q); self.Q = M.em(w(C['o']), R @ C['R'], k * 1000); self.B = M.em(o, R, k * 1000); self.C = C
    def pinta(self, F, V, nome, onde, cor, k=1., cobre=False):
        """A breath of colour on the skin: onde(l) → 0..1 by where the point was (mm)."""
        W, H, i, l, m = next(g for g in self.rede.guarda if g[0] == V.W and g[1] == V.H); T = V.T.ravel()[i]; ok = np.isin(T, [V.M.nomes[n] for n in ([nome] if isinstance(nome, str) else nome) if n in V.M.nomes])
        # (only where this mesh is what is seen)
        b = V.I.ravel()[i] >= len(V.M.I); q = (np.clip(onde(l), 0, 1) * k * (ok & b))[:, None]; c = F.c.reshape(-1, 3); a = lin(hexa(cor))
        c[i] = c[i] * (1 - q) + (a * (.35 + .65 * np.clip(c[i].max(1, keepdims=True) / .8, 0, 1)) if cobre else c[i] * a / max(a.max(), 1e-3)) * q


# ------------------------------ hair and beard in drilled curls, laid on the living head ------------------------------
def _pele_de(B):
    """The skin of a bust in its head's own measures (metres), once."""
    if not hasattr(B, 'pele_'):
        from scipy.spatial import cKDTree; q = B.rede; f = (q.l[:, 1] > -150) & ((q.m == rc.PELE) | (q.m == rc.CABELO)); i = np.flatnonzero(f); L = B.Q.dentro(q.v[i]); B.pele_ = (L, q.n[i] @ B.Q.R, q.l[i], cKDTree(L))
    return B.pele_


def na_pele(B, P, h=.004, liso=2.2):
    """Points in the bust's own measures laid on what it wears or on its skin, h above it."""
    if not hasattr(B, 'tudo_'):
        from scipy.spatial import cKDTree; q = B.rede; L = B.B.dentro(q.v); B.tudo_ = (L, q.n @ B.B.R, cKDTree(L))
    L, N, T = B.tudo_; k = T.query(np.asarray(P, float))[1]; return nd.gaussian_filter1d(L[k], liso, axis=0, mode='nearest') + nd.gaussian_filter1d(N[k], liso + 1, axis=0, mode='nearest') * h


def tinge(B, nome, onde):
    """The skin under hair is painted as hair: onde(l) → which points (mm)."""
    d = B.rede.diz
    def diz(l, m): t = d(l, m); t[(t == 'pele') & onde(l)] = nome; return t
    B.rede.diz = diz


def cachos_vivos(B, onde, fluxo, comp=.034, junto=.44, r=.0032, fios=3, corpo=.60, enrola=1.25, cola=1., alto=1., seed=1, tag='cabelo', vario=.22, pinta=True):
    """Locks on the skin where onde(l): each runs along fluxo(l, p, n), then winds in on itself round its drilled eye; `fios` cords in each. comp: metres, or by l.
    corpo: how much of it runs before it winds; cola: 1, it keeps to the skin; 0, it hangs free; alto: how far the ends stand off."""
    L, N, l, T = _pele_de(B); g = np.random.default_rng(seed); i = np.flatnonzero(onde(l)); i = g.permutation(i)[:30000]; vistos = {}; Q = B.Q; Q.grupo(); n_ = 0
    if pinta: tinge(B, tag, onde)
    for a in i:
        p, lm = L[a], l[a]; c = (comp(lm) if callable(comp) else comp); d0 = c * junto; q = tuple(np.floor(p / d0).astype(int))
        perto = [w for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for w in vistos.get((q[0] + dx, q[1] + dy, q[2] + dz), ())]
        if any(((p - w) ** 2).sum() < d0 * d0 for w in perto): continue
        vistos.setdefault(q, []).append(p); n = un(N[a]); c *= g.uniform(1 - vario, 1 + vario); d = v3(fluxo(lm, p, n)) + g.normal(0, .16, 3); d = un(d - n * (d @ n)); b = np.cross(n, d); s = 1 if g.random() < .5 else -1; n_ += 1
        t = np.linspace(0, 1, 5)[:-1]; f = np.linspace(0, 1, 10); R0 = c * (1 - corpo) * .55; ph = f * 2 * pi * enrola; R = R0 * (1 - .66 * f)
        A = np.concatenate([c * corpo * t, c * corpo + R * np.sin(ph)]); S = np.concatenate([-s * c * .10 * np.sin(pi * t), s * R0 - s * R * np.cos(ph)]); u = np.linspace(0, 1, len(A))
        perna = np.concatenate([0 * t, f])
        for j in range(fios):
            w = j - (fios - 1) / 2; bb = S + w * r * 1.30 * (1 - .75 * perna) * np.interp(u, [0, .25, 1], [.6, 1, 1]); P = p + d * A[:, None] + b * bb[:, None]; k = T.query(P)[1]
            m = cola if np.isscalar(cola) else cola(u)[:, None]; P = P * (1 - m) + L[k] * m; h = r * (np.interp(u, [0, .3, .6, 1], [.1, .9, 1.5, 2.3]) * alto - .35 * abs(w))
            Q.fio(P + (N[k] * m + n * (1 - m)) * h[:, None], np.interp(u, [0, .15, .55, .9, 1], [.55, 1., 1., .72, .45]) * r, r * .35, tag)
    return n_


BORDAS = dict(homem=rc.BORDA_DELE, moco={0: 60, 9: 61, 20: 63, 33: 61, 46: 53, 57: 34, 64: 18, 70: 8, 76: 4, 83: 12, 93: 17, 108: 14, 122: -16, 138: -46, 160: -66, 180: -70})
def sobre_a_borda(l, borda='homem', mais=0.): k = BORDAS[borda]; a = np.degrees(np.arctan2(np.abs(l[:, 0]), l[:, 2] + 10)); return l[:, 1] - np.interp(a, list(k), list(k.values())) - mais
def cabeleira(B, jeito='homem', seed=1, r=.0032, comp=None, tag='cabelo'):
    """'homem': commas brought forward from the whorl; 'moco': thick curls; 'calvo': the crown bare, curls round the sides; 'longo': as homem, and locks to the shoulders."""
    red = v3(-9., 104, -58)
    def gira_(l, p, n): d = v3(l) - red; d = d / 60; return v3(d[0] * 1.0, d[1] * .9 - .35, d[2] * 1.0 + .25 * (l[2] > 0))
    if jeito in ('homem', 'moco', 'longo'):
        b = 'moco' if jeito != 'homem' else 'homem'
        c = comp or (.030 if jeito == 'moco' else .038)
        cachos_vivos(B, lambda l: sobre_a_borda(l, b) > 1, gira_, c, .40, r, 3, .30 if jeito == 'moco' else .58, 1.35 if jeito == 'moco' else 1.0, seed=seed, tag=tag, alto=1.5 if jeito == 'moco' else 1.)
    if jeito == 'calvo':
        f = lambda l: (sobre_a_borda(l, 'homem', 2) > 0) & (np.degrees(np.arctan2(np.abs(l[:, 0]), l[:, 2] + 10)) > 66) & (l[:, 1] < 66 - 14 * suave(130, 180, np.degrees(np.arctan2(np.abs(l[:, 0]), l[:, 2] + 10))))
        cachos_vivos(B, f, lambda l, p, n: (np.sign(l[0]) * .1, -.8, -.45), comp or .036, .38, r, 3, .48, 1.2, seed=seed, tag=tag, alto=1.9)
    if jeito == 'longo':
        g = np.random.default_rng(seed + 5); Q = B.Q; Q.grupo()
        for s in (-1, 1):
            for i in range(11):
                z = .030 - .013 * i
                x = .074 + .010 * (i % 2)
                q = v3(s * x, .005 - .003 * i, z)
                c = .135 + .03 * (i % 3) * .6
                w = g.uniform(0, 2)
                u = np.linspace(0, 1, 17)
                P = np.stack([s * (x + .010 * u + .0085 * np.sin(u * 13 + w) * (.3 + u)), .005 - .003 * i - c * u, z + .012 * u + .0085 * np.cos(u * 13 + w) * (.3 + u)], 1)
                [Q.fio(P + v3(0, 0, 0) + np.stack([np.cos(u * 11 + w + j * 2.1), 0 * u, np.sin(u * 11 + w + j * 2.1)], 1) * r * .95, np.interp(u, [0, .15, .8, 1], [.7, 1.2, 1.1, .3]) * r, r * .35, tag) for j in range(3)]


def barba_viva(B, comprida=0., seed=1, r=.0032, tag='barba', bigode=True):
    """A beard of drilled curls from ear to ear; comprida: how far it hangs under the chin (metres)."""
    by = B.C['H']['P']['boca_y']; alto = lambda l: np.interp(np.abs(l[:, 0]), [0, 9, 17, 26, 34, 46, 60, 72], [by - 15, by - 14.5, by - 15, by - 2, by + 9, by + 20, by + 34, by + 74])
    vale = lambda l: (l[:, 1] < alto(l)) & (l[:, 1] > -124 - .12 * (l[:, 2] - 40)) & (l[:, 2] > 2 + 20 * suave(-60, -110, l[:, 1])) & (l[:, 1] > by - 60)
    desce = lambda l, p, n: (l[0] * .010, -1, .25); cachos_vivos(B, vale, desce, .030 if comprida else .024, .42, r, 3, .52, 1.25, seed=seed, tag=tag, alto=1.5)
    if comprida:
        for k, (c, f) in enumerate(((comprida, .0), (comprida * .72, .55))):
            cachos_vivos(B, lambda l, f=f: vale(l) & (l[:, 1] < -92 + 26 * f) & (np.abs(l[:, 0]) < 44 + 8 * f) & (l[:, 2] > 24), lambda l, p, n: (l[0] * .006, -1, .12), c, .24, r * 1.1, 3, .66, 1.15,
                lambda u: np.clip(.55 - u * 3, 0, 1), 1.6, seed + 3 + k, tag, pinta=False)
    if bigode:
        L, N, l, T = _pele_de(B); y0 = by / 1000; Q = B.Q; Q.grupo()
        for s in (-1, 1):
            for j in range(6):
                f = j / 5
                P = curva3([(s * (.0025 + .002 * f), y0 + .0195 - .0075 * f, .1), (s * .013, y0 + .0165 - .0070 * f, .1), (s * (.025 + .002 * f), y0 + .0085 - .0085 * f, .095),
                    (s * (.034 + .003 * f), y0 - .005 - .010 * f, .085), (s * (.041 + .003 * f), y0 - .017 - .009 * f, .078), (s * (.049 + .002 * f), y0 - .018 - .004 * f, .072),
                    (s * (.048 + .001 * f), y0 - .009 - .002 * f, .072)], 4)
                k = T.query(P)[1]; S_ = nd.gaussian_filter1d(L[k] + N[k] * r * (1.1 + .9 * sin(pi * f)), 1.6, axis=0, mode='nearest'); u = np.linspace(0, 1, len(P))
                Q.fio(S_, np.interp(u, [0, .15, .6, 1], [.6, 1.05, 1., .35]) * r, r * .35, tag)


mancha = lambda c, r: (lambda l: np.exp(-(((np.stack([np.abs(l[:, 0]), l[:, 1], l[:, 2]], 1) - c) / r) ** 2).sum(1)))


def dentes(B, H, abre, cima=True, baixo=False, quebrado=None, largo=1.):
    """What is seen when the lips part: the dark, the tongue, the teeth; quebrado: the one that lost its corner."""
    P = H['P']; y0 = P['boca_y'] / 1000; Q = B.Q; a = abre / 1000; Q.grupo(); Q.elip((0, y0 - a * .5, .052), (.031, .014 + a * .6, .026), k=.001, tag='boca'); Q.elip((0, y0 - a * .95 - .004, .064), (.017, .0075, .019), _rx(-.15), .001, 'lingua')
    arco = lambda x: .0845 - 13. * x * x; Q.grupo()
    for i in range(-4, 4):
        x = (i + .5) * .0076 * largo; w = (.0042 if abs(i + .5) < 1 else .0036) * largo; h = .0062 - .0004 * abs(i + .5); q = quebrado == i
        Q.caixa((x, y0 + .0008 + .0042 * q + .0002 * abs(i + .5), arco(x)), (w, h - .0012 * q, .0022), _ry(-x * 24) @ _rz(.30 * q), .0016, tag='dente')
    if baixo:
        for i in range(-3, 3): x = (i + .5) * .0062; Q.caixa((x, y0 - .0045 - a * .86, arco(x) - .004), (.0028, .0045, .0020), _ry(-x * 24), .0012, tag='dente')


MARFIM = dict(pele=rb.Pedra('#f3e2c8', '#a9683f', .42), labio=rb.Pedra('#d98f72', '#8a3a28', .36), boca=rb.Pedra('#4a1712', '#200806', .5), dente=rb.Pedra('#fffaf0', '#dcc4a0', .24),
    lingua=rb.Pedra('#b85c4c', '#5a1c18', .34), olho=rb.Pedra('#fbf4e4', '#b98e6c', .24),
              iris=rb.Pedra('#7a4422', '#3a1c0c', .2), pupila=rb.Pedra('#180b07', '#0c0503', .18), lume=rb.Pedra('#ffffff', '#ffffff', .2), sobr=rb.Pedra('#6a3b1d', '#2f170b', .5), cabelo=rb.Pedra('#a8622c', '#3c1a0b', .44),
              pano=rb.Pedra('#efe3cd', '#8c6a4c', .5), ouro=rb.Pedra('#e8b84e', '#9a641c', .30, 1))
MARFIM['*'] = MARFIM['pano']


# ------------------------------ the five ------------------------------
CAM = lambda yaw=.0, sobe=.0, dist=2.1, alvo=(0, 1.655, 0), abre=11.4: rb.Camera(v3(alvo) + v3(sin(yaw) * cos(sobe), sin(sobe), cos(yaw) * cos(sobe)) * dist, alvo, abre)
def pedras(**k): d = dict(MARFIM); d.update(k); return d
def fecha(F): return acaba_pintura(F)
def acaba_pintura(F, **k): return rb.pronta(F, **dict(dict(forca=1., vinheta=.30), **k))


def anel_de_luz(F, cor, x=.40, y=.52, r=.34, k=.5):
    """The field lit behind the head, as a stone thinner there."""
    X, Y = rb.grade(F); q = np.exp(-(((X - x) / r) ** 2 + ((Y - y) / r) ** 2))[..., None] * k; F.c += (lin(hexa(cor)) - F.c) * q


def fundo(cima, baixo, luz, seed, aro=None):
    """A field of banded stone with a thin rim of gold round the medallion (the game cuts the bust in a circle of .375)."""
    return rb.folha_nova(cima, baixo, seed, centro=(.36, .60, .34, luz))


def gola_de_pano(Q, linhas, r=.010, tag='pano', k=.006, seed=1):
    """A mantle over the shoulders: heavy ropes of cloth, great and small by turns, lying side by side."""
    g = np.random.default_rng(seed); Q.grupo()
    for i, l in enumerate(linhas): q = r * (1.15 if i % 2 == 0 else .72) * g.uniform(.9, 1.15); Q.curva(l, [q * .7, q, q * 1.05, q * .8], k=k, tag=tag, m=6)


def entre(a, b, n):
    """n lines from line a to line b."""
    a, b = np.asarray(a, float), np.asarray(b, float); return [a + (b - a) * t for t in np.linspace(0, 1, n)]


def tita():
    """Tita, the cook: fifty, round, flour to the elbows, and a laugh that takes the whole of her face."""
    H = rc.mestra(1.); rc.familia(H, .3); rc.anos(H, 52); rc.cordoes(H, 1.0); rc.sulcos_asa(H, 1.); P = H['P']; P.update(nariz_rol=.05); P['ponta_r'] += 1.4; P['asa_e'] += .8; P['asa_x'] += .8; P['boca_l'] += 1.0
    rc.bola(H, 'bochecha', 9.0); rc.bola(H, 'maca_frente', 6.0); rc.bola(H, 'sob_queixo_mole', 9.); rc.soma(H, rosto_l=[(-60, 9.5, 36)], palpebra_b=[(2, 3.0, 10)], palpebra_c=[(4, -1.3, 12)], bolsa_v=[(0, 1.2, 14)], tronco_l=[(-120, 7, 40)])
    rc.linha(H, 'nariz_boca2', [(18.5, -35), (24, -40.5), (31, -49), (37, -59), (40, -69)], [.4, 1.2, 1.4, .9, 0], [.6, 2.2, 3.4, 2.6, 0], wv=2.4, wb=11, wt=3.4, e=2.4)
    for i, p in enumerate(([(51, 4), (56, 6.5), (62, 11)], [(52, -1), (59, -2), (67, -5)], [(50, -5.5), (56, -9.5), (61, -15)])): rc.linha(H, 'pe%d' % i, p, [.2, 1.0, 0], [0, .5, 0], wv=1.3, wb=3.4, wt=1.4, e=.5)
    H['pregas'] = rc.pessoa('dois')['pregas']; H['T']['prega_costas'] = rc.pessoa('dois')['T']['prega_costas']
    C = cabeca_viva(H, 1.0, 0., 7.0, [((41, -28, 74), (20, 16, 26), (4.0, 6.5, 6.5)), ((32, 21, 80), (22, 9, 24), (0, 3.8, 0)), ((50, -58, 52), (24, 30, 36), (9.5, 0, 7.0)),
        ((28, -94, 62), (26, 18, 32), (8.0, -5.0, 6.0)), ((0, -112, 60), (26, 14, 26), (0, -6.0, 5.0)), ((0, -40, 110), (15, 11, 16), (0, -.4, 3.0)), ((10, -44, 100), (8, 8, 14), (2.2, 0, 1.0)),
        ((32, -8, 82), (15, 5, 16), (0, 2.6, .8)), ((32, 11, 82), (16, 5, 14), (0, -1.8, 0)), ((27, -66, 84), (10, 9, 16), (2.4, 4.4, -1.0))],
        ([(9.5, 11), (17, 13.6), (27, 16.8), (37, 17), (46, 13), (53, 7)], dict(grosso=.9, alto=.7, n=60)), (.10, -.06, -.13), 'preso', 'tita')
    M = rb.Massa(); B = Busto(M, C, (0, 1.7, 0)); Q = B.Q;
    # her own waves, a lock that got away at each ear, and over them the kerchief knotted above the brow
    g = np.random.default_rng(3); Q.grupo()
    for s in (-1, 1):
        [Q.curva([(s * .076, -.006 - .004 * i, .012 - .006 * i), (s * (.081 + .003 * i), -.030, .014 - .004 * i), (s * .075, -.052, .020 - .008 * i), (s * .082, -.070 - .008 * i, .016)],
            [.0032, .0036, .0028, .0010], k=.002, tag='cabelo') for i in range(3)]
    L = Q.em((0, .004, -.004)); L.grupo(); L.elip((0, .052, -.026), (.0960, .0930, .1080), _rx(-.35), .02, 'lenco')
    for i in range(11):
        f = i / 10
        w = .082 - .010 * f
        L.curva([(-w * 1.10, .008 + .078 * f, -.008 - .018 * f), (-w * .82, .064 + .064 * f, .046 - .050 * f), (0, .098 + .052 * f, .070 - .074 * f), (w * .82, .064 + .064 * f, .046 - .050 * f),
            (w * 1.10, .008 + .078 * f, -.008 - .018 * f)], [.0068, .0088, .0092, .0088, .0068], k=.004, tag='lenco', m=6)
    for s in (-1, 1):
        [L.curva([(.030, .098, .072), (.030 + s * .016 + .002 * j, .110 + .005 * j, .080), (.030 + s * .033 + .003 * j, .108 + .0085 * j, .075), (.030 + s * .046 + .004 * j, .098 + .011 * j, .066)],
            [.006, .0088, .0090, .0068], k=.006, tag='lenco', m=6) for j in (-1, 0, 1)]
    L.elip((.030, .099, .078), (.013, .012, .011), k=.004, tag='lenco'); [Q.anel((s * .080, -.052, .006), .0095, .0022, _ry(.6 * s), tag='ouro') for s in (-1, 1)]
    # the loaf she has just taken out, round, cut in eight, held against her breast: flour on the hand, flour on the crust
    c = v3(-.030, 1.488, .165); R = gira(-.30, -.22, .10); K = M.em(c, R, .98); K.grupo(.0016, (60, 60, 60), 3); K.elip((0, 0, 0), (.066, .066, .034), k=.01, tag='bolo')
    K.elip((0, 0, .012), (.055, .055, .032), k=.012, tag='bolo'); K.anel((0, 0, .008), .0635, .0055, k=.01, tag='bolo', tira=True)
    [K.cap((cos(a) * .008, sin(a) * .008, .046), (cos(a) * .066, sin(a) * .066, .020), .0040, .0055, .008, tira=True) for a in np.arange(8) * pi / 4 + .2]
    [K.elip((cos(i * 2.4) * .050 * sqrt(i / 40), sin(i * 2.4) * .050 * sqrt(i / 40), .0435 - .012 * i / 40), (.0032, .0020, .0016), _rz(i), .001, 'semente') for i in range(40)]
    q = v3(-.108, 1.438, .222); vem = un((.80, .56, .10)); W_ = M.em(tag='mao'); W_.grupo(); W_.cap(q - vem * .22, q, .042, .029, .02); mao(W_, q, vem, palma=(.05, .05, -1.), lado=-1, abre=.85, tag='mao', k=.98)
    V = rb.Vista(M, CAM(-.30, .03, alvo=(-.012, 1.655, 0), abre=11.6)); F = fundo('#17473f', '#0c2a28', '#3f8472', 41)
    poe(F, V, pedras(pele=rb.Pedra('#f4cfa8', '#a85c36', .42), mao=rb.Pedra('#f3d3b0', '#a8623c', .50), lenco=rb.Pedra('#c8502c', '#5a160e', .5), bolo=rb.Pedra('#e2a044', '#7a3c10', .34),
        semente=rb.Pedra('#f7ead0', '#a07a4c', .5), cabelo=rb.Pedra('#7a4a2c', '#2c140a', .44), sobr=rb.Pedra('#6e432a', '#3a1c0e', .5)),
        campo='#123a36', z=.003, alto=.026)
    farinha = lambda l: np.exp(-(((l - [-44, -34, 72]) / [15, 9, 26]) ** 2).sum(1)) * np.clip(1.15 + .45 * np.sin(l[:, 0] * .30 + 1.5 * np.sin(l[:, 1] * .22)), 0, 1.5)
    B.pinta(F, V, 'pele', mancha((40, -30, 74), (19, 15, 30)), '#ff8e74', .42); B.pinta(F, V, 'pele', farinha, '#fffaf0', .45, True)
    B.pinta(F, V, 'pele', mancha((0, -40, 110), (11, 8, 20)), '#ff9a80', .30)
    return acaba_pintura(F)


def caracol3(Q, p, n, r, t, voltas=1.6, s=1, g=0., tag='cabelo', k=.0015):
    """A snail curl on the skull: a cord that winds in on itself round its drilled eye, standing a little out."""
    n = un(n); a = un(np.cross(n, (0, 1, .13))); b = np.cross(n, a); u = np.linspace(0, 1, 17); w = g + s * 2 * pi * voltas * u; R = r * (1 - .80 * u)
    P = v3(p) + (np.cos(w) * R)[:, None] * a + (np.sin(w) * R)[:, None] * b + (r * .75 * u)[:, None] * n; Q.fio(P, [t * .9, t * 1.05, t, t * .8, t * .6], k, tag)


def gaio():
    """Gaio, the charioteer: twenty-four, burnt by the sun, the red band of his stable, and a grin with a corner missing."""
    H = rc.mestra(.0); rc.familia(H, .5); rc.cordoes(H, 3.2); rc.sulcos_asa(H, .8); P = H['P']; P['queixo_l'] += 2; P['boca_l'] -= .8; rc.soma(H, nariz_z=[(-8, 2.2, 7)], palpebra_b=[(3, 1.0, 9)], palpebra_c=[(6, -.4, 9)]); P['nariz_desvio'] = 2.0
    rc.linha(H, 'nariz_boca2', [(18.5, -35), (24, -41), (31, -50), (36.5, -60), (39, -69)], [.2, .7, .8, .5, 0], [.3, 1.2, 1.9, 1.5, 0], wv=2.6, wb=11, wt=3.4, e=2.4); q = rc.pessoa('um')
    H['pregas'] = [q['pregas'][0], []]; H['T']['prega_costas'] = q['T']['prega_costas']
    C = cabeca_viva(H, 1.0, 7.0, 5.0, [((40, -30, 74), (19, 16, 26), (1.5, 3.8, 2.4)), ((29, -65, 82), (9, 9, 16), (3.0, 3.6, -1.0)), ((30, 20, 80), (20, 9, 24), (0, 3.6, 0), 1),
        ((30, 20, 80), (20, 9, 24), (0, -1.0, 0), -1)], ([(9.5, 10.5), (17, 12.6), (27, 15.4), (37, 16), (46, 12.4), (53, 6)], dict(grosso=.80, alto=.72, n=90)), (-.10, -.03, .11), None, 'gaio')
    M = rb.Massa(); B = Busto(M, C, (0, 1.7, 0)); Q = B.Q; dentes(B, H, 7.0, quebrado=0, largo=.98); cabeleira(B, 'moco', 5)
    # the band tied hard over the brow, its two ends in the wind of the course
    Q.grupo(); L = [(sin(a) * .0885, .062 - .020 * (1 - cos(a)) * .5 - .012 * max(0, -cos(a)), -.014 + cos(a) * .1085) for a in np.linspace(-pi, pi, 41)]
    for d in (-.0062, 0, .0062): Q.fio([v3(p) + (0, d, 0) for p in L], .0052, .003, 'faixa', None)
    no = v3(.030, .034, -.120); Q.elip(no, (.013, .012, .012), k=.004, tag='faixa')
    for i, (dy, dz) in enumerate(((.030, -.01), (-.030, -.03))):
        for k_ in (-1, 0, 1):
            Q.curva([no, no + (.045, dy * .6 + .006 * k_, dz), no + (.090, dy * .2 + .012 * k_ + .016, dz - .01), no + (.140, dy * 1.4 + .016 * k_ + .004, dz), no + (.185, dy * 1.1 + .020 * k_ + .020, dz)],
                [.005, .0075, .0085, .0085, .006], k=.004, tag='faixa', m=5)
    # the leather bands laced round his ribs, the strap of the shoulder, the whip in his fist
    T = B.B; T.grupo()
    for i in range(6): y = -.232 - .0185 * i; T.fio(na_pele(B, [(sin(a) * .17, y - .010 * cos(a * 2), -.040 + cos(a) * .15) for a in np.linspace(-1.7, 1.7, 47)], .0036, 4.), .0062, .0010, 'couro')
    for s in (-1, 1):
        [T.fio(na_pele(B, curva3([(s * (.112 + w), -.128, -.05), (s * (.106 + w), -.135, .03), (s * (.085 + w), -.170, .09), (s * (.062 + w), -.222, .12)], 8), .0036, 3.), .0046, .0010, 'couro') for w in (-.0105, -.0035, .0035, .0105)]
        T.elip(na_pele(B, [(s * .088, -.165, .085)], .008)[0], .0115, k=.002, tag='ouro')
    q = v3(.165, 1.500, .120); vem = un((-.30, .75, .55)); W_ = M.em(tag='mao'); W_.grupo(); W_.cap(q - vem * .20, q, .044, .030, .02); c = mao(W_, q, vem, eixo=(.45, 1., -.25), lado=1, tag='mao', k=.90); e = un((.45, 1., -.25))
    M.raiz.grupo(); M.raiz.fio([c - e * .075, c + e * .02, c + e * .16], [.0125, .0125, .0095], .002, 'couro'); [M.anel(c + e * t, .0125, .0030, eixo_y((0, 0, 1), e) if False else mira(e), tag='ouro') for t in (-.070, .062, .150)]
    M.curva([c + e * .16, c + e * .26 + (.02, 0, .0), c + e * .30 + (.09, -.06, .02), c + e * .20 + (.10, -.16, .03), c + (.055, -.12, .03), c + (.03, -.02, .035)], [.0070, .006, .005, .0045, .004, .003], k=.002, tag='couro', m=8)
    V = rb.Vista(M, CAM(.36, -.02, alvo=(.012, 1.655, 0), abre=11.6)); F = fundo('#1c4a78', '#0d2140', '#4f8fb8', 42)
    poe(F, V, pedras(pele=rb.Pedra('#e2ab78', '#7c3c1c', .40), mao=rb.Pedra('#e2ab78', '#7c3c1c', .42), labio=rb.Pedra('#c97a5c', '#7a2e1e', .36), faixa=rb.Pedra('#c02a22', '#4e0c10', .5),
        couro=rb.Pedra('#8a4a24', '#34160a', .42), cabelo=rb.Pedra('#5a3018', '#1c0c06', .42), sobr=rb.Pedra('#3c2010', '#1c0c06', .5), iris=rb.Pedra('#3c6a4c', '#16301f', .2)), luz=(.5, .6, .6),
        campo='#12294a', z=.003, alto=.026)
    B.pinta(F, V, 'pele', mancha((34, -28, 78), (24, 13, 30)), '#ff8560', .34); return acaba_pintura(F)


def bolsa(M, c, k=1.):
    """A purse of soft leather hanging from a fist, drawn tight by its cord; it is full."""
    M.raiz.grupo(); M.elip(c + v3(0, -.062, 0) * k, (.050 * k, .046 * k, .040 * k), k=.02, tag='bolsa'); M.cap(c, c + v3(0, -.04, 0) * k, .013 * k, .030 * k, .02, 'bolsa'); g = np.random.default_rng(4)
    for i in range(13):
        a = -1.7 + 3.4 * i / 12
        M.raiz.fio([c + v3(sin(a) * .013, .004, cos(a) * .013) * k, c + v3(sin(a) * .034, -.036, cos(a) * .030) * k, c + v3(sin(a) * .049, -.066, cos(a) * .040) * k], [.0045 * k, .0060 * k, .0018 * k], .006, 'bolsa')
    for i in range(9): u = un(g.normal(size=3) + (0, -.5, 1.2)); M.elip(c + v3(0, -.066, 0) * k + u * v3(.045, .040, .036) * k, (.013 * k, .013 * k, .006 * k), mira(u), .008, 'bolsa')
    M.anel(c + v3(0, -.008, 0) * k, .0165 * k, .0040 * k, _rx(pi / 2), tag='ouro')


def severo():
    """Severo, the collector: fifty-five, all bone and eyebrow, who has never let go of a coin."""
    H = rc.mestra(0.); rc.anos(H, 58); rc.rugas_dele(H, 1.); rc.cordoes(H, 4.0); rc.sulcos_asa(H, 1.2); P = H['P']; rc.bola(H, 'sob_maca', -4.2); rc.bola(H, 'tempora', -2.6)
    rc.soma(H, nariz_z=[(-13, 5.0, 9), (-36, 2.0, 8)], palpebra_c=[(2, -1.1, 12)], palpebra_b=[(2, .7, 10)], rosto_l=[(-70, -2.5, 26)])
    P['ponta_z'] += 2.6; P['ponta_y'] -= 2.6; P['nariz_sub_y'] -= 1.4; P['boca_l'] -= 1.5; H['T']['boca_cima'] = {k: v * .72 for k, v in H['T']['boca_cima'].items()}; H['T']['boca_baixo'] = {k: v * .84 for k, v in H['T']['boca_baixo'].items()}
    rc.linha(H, 'cenho3', [(-7.5, 27), (-6.6, 19), (-5.4, 11)], [0, 1.6, .3], [0, -1.4, -.6], wv=1.8, wb=4.4, wt=2, e=1.0, lado=2)
    rc.linha(H, 'cenho4', [(6.6, 26), (6.2, 18), (5.4, 11)], [0, 1.5, .3], [0, 1.4, .6], wv=1.8, wb=4.4, wt=2, e=1.0, lado=2)
    q = rc.pessoa('um'); H['pregas'] = q['pregas']; H['T']['prega_costas'] = q['T']['prega_costas']; P.update(toga_h=4.5, toga_barriga=30, toga_x=100, toga_y=-160)
    C = cabeca_viva(H, 1.0, 0, -3.6, [((14, 17, 88), (12, 11, 22), (-1.6, -5.2, 1.6)), ((40, 21, 78), (16, 10, 22), (1.0, .6, 1.8)), ((0, -98, 80), (24, 16, 26), (0, 1.5, 3.0))],
        ([(8, 10.5), (17, 13.6), (27, 17), (37, 18.2), (47, 15), (55, 8)], dict(grosso=1.85, alto=2.3, n=150, treme=2.2)), (.12, .13, .02), 'curto', 'severo')
    M = rb.Massa(); B = Busto(M, C, (0, 1.7, 0)); Q = B.Q
    q = v3(-.118, 1.500, .195); vem = un((.30, .80, .20)); W_ = M.em(tag='mao'); W_.grupo(); W_.cap(q - vem * .22 + v3(-.04, 0, -.02), q, .040, .027, .02)
    c = mao(W_, q, vem, eixo=(.15, .25, 1.), lado=-1, tag='mao'); bolsa(M, c + v3(.018, -.022, .022), .86)
    V = rb.Vista(M, CAM(-.24, .0, alvo=(-.004, 1.640, 0), abre=11.6)); F = fundo('#7a5a1c', '#3a2408', '#c09a40', 43)
    poe(F, V, pedras(pele=rb.Pedra('#eddcc4', '#8f6247', .42), mao=rb.Pedra('#eddcc4', '#8f6247', .42), labio=rb.Pedra('#c39078', '#7a4434', .4), cabelo=rb.Pedra('#cfc8bc', '#5e5148', .46),
        sobr=rb.Pedra('#4a3428', '#1a0f0a', .5), bolsa=rb.Pedra('#a03a20', '#3e100a', .40), pano=rb.Pedra('#8b95a0', '#2c3038', .5), iris=rb.Pedra('#5c6a70', '#20282c', .2)), campo='#3c2609', z=.003,
        alto=.026)
    B.pinta(F, V, 'pele', mancha((0, -38, 112), (10, 9, 16)), '#ff9a80', .30); return acaba_pintura(F)


def dado(M, c, R, a=.030):
    """A die of bone with its golden eyes."""
    M.raiz.grupo(); M.caixa(c, (a / 2,) * 3, R, a * .13, tag='dado'); faces = [((0, 0, 1), 5), ((1, 0, 0), 3), ((0, 1, 0), 6), ((-1, 0, 0), 4), ((0, -1, 0), 1), ((0, 0, -1), 2)]
    o = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, y) for y in (-1, 0, 1)] + [(1, y) for y in (-1, 0, 1)]}
    for n, v in faces: S = mira(n); [M.elip(c + R @ (S @ v3(x * a * .25, y * a * .25, a * .5)), (a * .088, a * .088, a * .05), R @ S, .001, 'pinta') for x, y in o[v]]


def domicia():
    """Domícia, the lady of the dice: a tower of drilled curls, one brow higher than the other, and she has counted already."""
    H = rc.mestra(1.); rc.familia(H, .5); rc.anos(H, 33); rc.sorriso(H, 2.6); rc.cordoes(H, 2.2); rc.sulcos_asa(H, .7); P = H['P']; rc.bola(H, 'maca_frente', 1.4)
    rc.soma(H, palpebra_c=[(1, -1.0, 13)], palpebra_b=[(3, .5, 9)]); P['boca_l'] += .6; q = rc.pessoa('dois'); H['pregas'] = q['pregas']; H['T']['prega_costas'] = q['T']['prega_costas']
    C = cabeca_viva(H, 1.0, 0, .8, [((32, 20, 80), (21, 9, 24), (0, 4.4, .6), 1), ((32, 20, 80), (21, 9, 24), (0, -.6, 0), -1), ((26, -68, 86), (9, 9, 16), (1.2, 2.6, -.4), 1),
        ((46, -74, 40), (20, 24, 34), (-4.0, 1.5, 0)), ((18, -98, 74), (13, 12, 20), (-3.0, 3.5, 0)), ((22, -66, 88), (10, 8, 16), (-1.2, .3, 0))],
        ([(9.5, 11), (17, 13.6), (27, 17.4), (37, 18.2), (46, 14), (54, 7)], dict(grosso=.85, alto=.62, n=70, treme=.6)), (-.16, -.10, -.09), None, 'domicia')
    M = rb.Massa(); B = Busto(M, C, (0, 1.7, 0)); Q = B.Q; g = np.random.default_rng(2)
    # the tower: seven rows of curls on a frame that rises over the brow like a crest; behind, plaits wound into a crown
    Q.grupo(); Q.elip((0, .034, -.018), (.081, .094, .100), k=.02, tag='cabelo'); Q.elip((0, .092, .010), (.078, .070, .044), _rx(-.30), .03, 'cabelo'); Q.elip((0, -.012, .080), (.088, .066, .062), k=.012, tira=True)
    for s in (-1, 1):                                                     # (behind the crest the hair is drawn back in long waves to the crown of plaits)
        for i in range(15):
            f = i / 14
            a = [(s * (.004 + .080 * sin(f * 1.6)), .184 - .150 * f ** 1.3, .012 + .008 * f), (s * (.004 + .092 * sin(f * 1.6)), .160 - .138 * f ** 1.2, -.040),
                (s * (.004 + .082 * sin(f * 1.6)), .122 - .100 * f, -.085), (s * .040 * f, .080 - .050 * f, -.112)]
            P0 = curva3(a, 6)
            u0 = np.linspace(0, 1, len(P0))
            Q.fio(P0 + np.stack([0 * u0, np.sin(u0 * 15 + i) * .0026, 0 * u0], 1), [.0046, .0066, .0064, .0040], .0025, 'cabelo')
    for j in range(7):
        n = 13 - (j > 3) - (j > 5); h = j / 6
        for i in range(n):
            u = (i + .5 + .5 * (j % 2) * .9 - .22) / n * 2 - 1; a = u * 1.42; larg = .084 - .012 * h; y = .050 + .100 * h * cos(u * 1.25) - .058 * abs(u) ** 2.2 * (1 - .4 * h)
            z = .083 - .040 * h - .078 * abs(u) ** 2.4; p = v3(sin(a) * larg / sin(1.42) * .98, y, z); nn = un((sin(a) * .9, .15 + .5 * h, cos(a)))
            caracol3(Q, p + nn * .004, nn, .0118 * g.uniform(.92, 1.08), .0042, 1.45, 1 if u > 0 else -1, g.uniform(-.4, .4))
    for s in (-1, 1): [caracol3(Q, (s * (.079 + .001 * i), .004 - .021 * i, .014 - .004 * i), (s, 0, .5), .0100, .0038, 1.4, s) for i in range(3)]
    N = Q.em((0, .036, -.105), _rx(.25)); N.grupo(); N.elip((0, 0, 0), (.056, .056, .034), k=.01, tag='cabelo')
    for j, (R0, z) in enumerate(((.058, -.002), (.040, -.020), (.022, -.032))): [N.elip((cos(a) * R0, sin(a) * R0, z), (.0135, .0095, .0095), _rz(a + pi / 2 + .5), .003, 'cabelo') for a in np.linspace(0, 2 * pi, int(R0 * 420), endpoint=False)]
    Q.grupo(); [Q.fio([(s * .020, .118, .064), (s * .050, .150, .030)], [.0022, .0022], .001, 'ouro') or Q.elip((s * .017, .114, .068), .0066, k=.001, tag='perola') for s in ()]
    P_ = [(sin(a) * .088, .050 - .042 * (1 - cos(a)) * 1.1, .010 + cos(a) * .078) for a in np.linspace(-1.25, 1.25, 25)]; Q.grupo(); Q.fio(P_, .0034, .002, 'ouro')
    [Q.elip(v3(p) + (0, -.001, .003), .0046, k=.001, tag='perola' if i % 3 else 'gema') for i, p in enumerate(P_)]
    for s in (-1, 1):
        E = Q.em((s * .078, -.050, .008))
        E.grupo()
        E.anel((0, -.004, 0), .0075, .0016, _ry(.9 * s), tag='ouro')
        E.elip((0, -.020, .002), .0068, k=.001, tag='gema')
        E.cap((-.010, -.030, .002), (.010, -.030, .002), .0022, k=.001, tag='ouro')
        [E.cap((x, -.030, .002), (x, -.048, .002), .0012, k=.001, tag='ouro') or E.elip((x, -.052, .002), .0044, k=.001, tag='perola') for x in (-.009, 0, .009)]
    T = B.B; T.grupo(); K = [(sin(a) * .074, -.148 - .030 * cos(a) ** 3, -.022 + cos(a) * .078) for a in np.linspace(-1.9, 1.9, 29)]; T.fio(K, .0030, .001, 'ouro')
    [T.elip(v3(p) + un((p[0], .0, p[2] + .02)) * .003, .0058 if i % 2 else .0044, k=.001, tag='gema' if i % 4 == 1 else 'perola') for i, p in enumerate(K)]
    T.elip((0, -.193, .061), (.010, .013, .006), k=.001, tag='ouro'); T.elip((0, -.193, .066), (.006, .009, .005), k=.001, tag='gema')
    gola_de_pano(T, entre([(-.060, -.140, -.090), (-.105, -.135, -.030), (-.120, -.190, .045), (-.090, -.270, .100), (-.020, -.330, .130)],
        [(-.120, -.150, -.090), (-.180, -.170, -.030), (-.200, -.240, .040), (-.170, -.310, .080), (-.120, -.360, .110)], 6), .0135, 'manto', seed=3)
    gola_de_pano(T, entre([(.060, -.140, -.090), (.105, -.135, -.030), (.122, -.190, .040), (.120, -.270, .085), (.090, -.340, .115)],
        [(.120, -.150, -.090), (.180, -.170, -.030), (.205, -.240, .030), (.205, -.310, .060), (.180, -.370, .080)], 6), .0135, 'manto', seed=5)
    # the open hand, and the dice that have just left it
    q = v3(.176, 1.432, .120); vem = un((-.02, .95, .45)); W_ = M.em(tag='mao'); W_.grupo(); W_.cap(q - vem * .20 + v3(.04, 0, -.02), q, .036, .0235, .02)
    mao(W_, q, vem, palma=(-.55, .62, .35), lado=1, abre=.45, tag='mao', k=.86); W_.anel(q + vem * .002, .0285, .0036, mira(vem), tag='ouro')
    dado(M, q + vem * .150 + v3(-.018, 0, .030), _rz(.35) @ _rx(.5) @ _ry(-.5), .036); dado(M, v3(.232, 1.682, .070), _rz(-.55) @ _rx(-.45) @ _ry(-.75), .036)
    V = rb.Vista(M, CAM(.46, -.03, alvo=(.044, 1.665, 0), abre=12.6)); F = fundo('#5c1c4c', '#260a26', '#a0506e', 44)
    poe(F, V, pedras(pele=rb.Pedra('#f8e6d0', '#b0745a', .38), mao=rb.Pedra('#f8e6d0', '#b0745a', .40), labio=rb.Pedra('#c4504a', '#6e1a20', .30), cabelo=rb.Pedra('#a4562a', '#34120a', .40),
        sobr=rb.Pedra('#5a2c18', '#2a120a', .5), manto=rb.Pedra('#3f6f9c', '#122640', .46), gema=rb.Pedra('#a02038', '#3c0612', .16), perola=rb.Pedra('#fbf4ea', '#a89a98', .2),
        dado=rb.Pedra('#fbf3e2', '#b4926e', .3), pinta=rb.Pedra('#6a1420', '#2a060c', .3), iris=rb.Pedra('#5a7a3c', '#22300f', .2)), luz=(.5, .6, .6), campo='#2c0c2c', z=.003, alto=.026)
    B.pinta(F, V, 'pele', mancha((41, -30, 72), (17, 12, 26)), '#ff8a86', .30); return acaba_pintura(F)


def velho():
    """The old tavern-keeper, who teaches: seventy, a beard like foam, the cloth on his shoulder, a finger up — listen."""
    H = rc.mestra(0.); rc.familia(H, .6); rc.anos(H, 70); rc.rugas_dele(H, 1.1); rc.sorriso(H, 2.4); rc.cordoes(H, 2.); rc.sulcos_asa(H, 1.2); P = H['P']; P['ponta_r'] += 2.2; P['asa_e'] += 1.0
    P['asa_x'] += 1.0; P['nariz_rol'] = .05; rc.bola(H, 'maca_frente', 4.4); rc.bola(H, 'bochecha', 2.0); rc.soma(H, palpebra_b=[(2, 1.1, 10)], bolsa_v=[(-1, 1.0, 13)])
    q = rc.pessoa('um'); H['pregas'] = [q['pregas'][0], []]; H['T']['prega_costas'] = q['T']['prega_costas']
    C = cabeca_viva(H, 1.0, 0, 4.0, [((40, -28, 74), (18, 15, 26), (1.5, 3.0, 1.6)), ((36, 21, 80), (24, 9, 24), (0, 2.6, 0))],
        ([(9, 10.5), (17, 13.6), (27, 17.2), (37, 18), (47, 13.4), (56, 5)], dict(grosso=1.7, alto=2.6, n=130, treme=2.4)), (.02, -.02, .10), None, 'velho')
    M = rb.Massa(); B = Busto(M, C, (0, 1.7, 0)); Q = B.Q; cabeleira(B, 'calvo', 8); barba_viva(B, .050, 4)
    T = B.B
    gola_de_pano(T, entre([(.066, -.150, -.110), (.082, -.112, -.040), (.090, -.135, .040), (.082, -.215, .090), (.074, -.330, .115)],
        [(.150, -.170, -.110), (.160, -.135, -.040), (.170, -.160, .030), (.165, -.235, .080), (.155, -.340, .105)], 7), .0125, 'toalha', seed=6)
    T.fio([(.074 + .012 * i, -.300, .130 - .001 * i) for i in range(8)], .0045, .003, 'faixa')
    q = v3(-.166, 1.492, .130); vem = un((-.07, 1., .10)); W_ = M.em(tag='mao'); W_.grupo(); W_.cap(q - vem * .22 + v3(.02, 0, -.02), q, .043, .029, .02)
    mao(W_, q, vem, palma=(.45, 0, .9), lado=-1, dedos=[.04, .92, .96, 1.], abre=.9, tag='mao', k=1.05)
    V = rb.Vista(M, CAM(-.30, .02, alvo=(-.014, 1.650, 0), abre=11.8)); F = fundo('#74301c', '#30100c', '#c0703c', 45)
    poe(F, V, pedras(pele=rb.Pedra('#f0cfae', '#9c5636', .40), mao=rb.Pedra('#f0cfae', '#9c5636', .42), labio=rb.Pedra('#cf8a72', '#8a4434', .4), cabelo=rb.Pedra('#f6f0e4', '#94806c', .46),
        barba=rb.Pedra('#f8f2e6', '#9a8672', .46), sobr=rb.Pedra('#f6efe2', '#8c7864', .46), toalha=rb.Pedra('#e8dcc4', '#7c6248', .5), faixa=rb.Pedra('#8c2a22', '#3c0c0e', .5),
        pano=rb.Pedra('#5f7f6a', '#1f3428', .5), iris=rb.Pedra('#4a7690', '#18303c', .2)), campo='#38140e', z=.003, alto=.026)
    B.pinta(F, V, 'pele', mancha((40, -28, 74), (17, 13, 28)), '#ff8468', .40); B.pinta(F, V, 'pele', mancha((0, -38, 112), (14, 10, 18)), '#ff7c64', .42); return acaba_pintura(F)


FAZ = dict(tita=tita, gaio=gaio, severo=severo, domicia=domicia, velho=velho)
if __name__ == '__main__': banca('romano', FAZ, onde='gente')
