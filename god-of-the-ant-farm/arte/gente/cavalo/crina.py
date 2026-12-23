# crina: the mane, the forelock and the tail, carved as a sculptor carves them — the masses first (a tuft drawn to its leader), then the locks, then the
# strands cut along each. A lock is born on the skin, rises, and falls by its own weight; the skin it meets (the horse's own field) turns it aside. So the
# hair follows any pose: nothing here is placed by hand but the roots.
import math
import numpy as np
from massa import nrm, Campo, _posa, pesos
COR = (.255, .236, .218)


def _campo(c, p, e=.004):
    """The distance to the skin and the way out of it."""
    n = len(p); d = c.mede(np.concatenate([p] + [p + s * e * np.eye(3)[i] for i in range(3) for s in (1, -1)])).reshape(7, n); return d[0], nrm(np.stack([d[1 + 2 * i] - d[2 + 2 * i] for i in range(3)], 1) + 1e-9)


def cai(c, r, d, comp, lider, folga, onda, fase, puxa=.5, peso=.24, n=30, leva=(0, 0, 0)):
    """The locks fall together. r: the roots; d: how each is born; comp: its length; lider: the lock it is drawn to; folga: how far its heart keeps from the skin. Returns the lines (n, locks, 3) and the way out at each point."""
    p = r.copy(); d = nrm(d); ds = (comp / (n - 1))[:, None]; P, G = [p.copy()], [_campo(c, p)[1]]
    for j in range(1, n):
        t = j / (n - 1); g = G[-1]; b = np.cross(d, g); w = onda[:, None] * np.sin(2 * math.pi * (1.35 * t * comp / .34 + fase))[:, None] * b; q = p[lider] - p; q -= d * (q * d).sum(1, keepdims=True); l = np.linalg.norm(q, axis=1, keepdims=True); q = q / np.maximum(l, .02) * np.minimum(l / .03, 1)
        d = nrm(d * (1 - peso) + peso * (np.array([0, -1., 0]) + np.asarray(leva) + w + q * puxa * min(t * 1.6, 1))); D, g = _campo(c, p + d * ds); perto = D < folga * 1.5
        d = np.where(perto[:, None], d - g * np.minimum((d * g).sum(1), 0)[:, None], d); d = nrm(d); p = p + d * ds; D, g2 = _campo(c, p); p = p + g2 * np.clip(folga - D, 0, .02)[:, None]; a = np.exp(-np.maximum(D, 0) / .05)[:, None]; P.append(p.copy()); G.append(nrm(G[-1] * .55 + .45 * (g2 * a + G[-1] * (1 - a))))
    return np.stack(P), np.stack(G)


def mechas(P, G, larg, esp, rng, q=20, fios=(4, 6), raiz=.5):
    """The skin of the locks: a flat section with the strands cut in it, turning a little on itself, thin at the end."""
    n, m = P.shape[:2]; T = nrm(np.gradient(P, axis=0)); B = nrm(np.cross(T, G)); N = np.cross(B, T); t = np.linspace(0, 1, n)[:, None]; perfil = (raiz + (1 - raiz) * np.minimum(t / .22, 1) ** .7) * np.maximum(1 - t ** 2.4, 0) ** .75; perfil[0] = .05; perfil[-1] = .02
    a = np.linspace(0, 2 * math.pi, q, endpoint=False); k = rng.integers(fios[0], fios[1] + 1, m); f1, f2 = rng.uniform(0, 6.28, (2, m)); gira = rng.uniform(-2.2, 2.2, m)
    fio = 1 + .115 * np.cos(k[None, :, None] * a + f1[None, :, None] + gira[None, :, None] * t[..., None]) + .055 * np.cos((2 * k + 1)[None, :, None] * a + f2[None, :, None] - 1.4 * gira[None, :, None] * t[..., None])
    torce = (gira * .22)[None, :] * t; ca, sa = np.cos(torce)[..., None], np.sin(torce)[..., None]; B2, N2 = B * ca + N * sa, N * ca - B * sa
    V = P[:, :, None] + (perfil * larg)[..., None, None] * (np.cos(a) * fio)[..., None] * B2[:, :, None] + (perfil * esp * (.35 + .65 * np.minimum(t / .3, 1)))[..., None, None] * (np.sin(a) * fio)[..., None] * N2[:, :, None]
    V = V.transpose(1, 0, 2, 3).reshape(-1, 3); i = np.arange(n - 1)[:, None] * q + np.arange(q); j = np.arange(n - 1)[:, None] * q + (np.arange(q) + 1) % q; F = np.stack([i, j, j + q, i + q], -1).reshape(-1, 4); F = np.concatenate([F + o * n * q for o in range(m)])
    v = V.reshape(m, n, q, 3); cr = np.cross(v[:, 5, 1] - v[:, 5, 0], v[:, 6, 0] - v[:, 5, 0]); fora = (cr * (v[:, 5, 0] - v[:, 5].mean(1))).sum(1) > 0; troca = np.repeat(~fora, (n - 1) * q); F[troca] = F[troca][:, ::-1]; return V, F


def _tufos(m, k, rng):
    """m locks in k tufts, neighbours together: the leader of each."""
    b = np.sort(np.concatenate([[0, m], np.round(np.linspace(0, m, k + 1)[1:-1] + rng.uniform(-1.4, 1.4, k - 1)).astype(int)])); L = np.zeros(m, int)
    for x, y in zip(b, b[1:]): L[x:y] = (x + y) // 2 if y > x else 0
    return L


def crina(c, M, est, H, semente=7):
    """est: the crest in the bind pose [(point, bone)]. Everything falls to the animal's right; a few locks stay on the left."""
    rng = np.random.default_rng(semente); from scipy.interpolate import Akima1DInterpolator as Ak; Q = _posa(np.array([e[0] for e in est], float), pesos([e[1] for e in est], len(est)), M); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); s /= s[-1]; ln = Ak(s, Q); out = []
    # the mane: two layers, the one below longer and flatter
    for m, k, comp, larg, off, lado in ((86, 12, 1.05, .0200, .006, -1), (78, 16, .88, .0165, .012, -1)):
        u = np.clip((np.arange(m) + .5 + rng.uniform(-.3, .3, m)) / m, 0, 1); u = .02 + .96 * u if lado < 0 else .15 + .7 * u; r = ln(u); tg = nrm(ln(np.minimum(u + .02, 1)) - ln(np.maximum(u - .02, 0))); up = nrm(np.cross(np.cross(tg, (0, 1, 0)), tg)); sd = np.cross(tg, up); sd *= -np.sign(sd[:, :1]); sd = -sd if lado > 0 else sd
        L = np.interp(u, [0, .12, .35, .6, .85, 1], [.15, .24, .32, .345, .33, .27]) * comp * rng.uniform(.84, 1.10, m); r = r + sd * rng.uniform(.006, .018, m)[:, None] - up * .001; lid = _tufos(m, k, rng)
        P, G = cai(c, r, up * .14 + sd * rng.uniform(.8, 1.2, m)[:, None] + tg * rng.uniform(.0, .45, m)[:, None], L, lid, np.full(m, off) + rng.uniform(-.002, .004, m), rng.uniform(.25, .55, m), (rng.uniform(0, 1, m)[lid] + rng.uniform(-.08, .08, m)), puxa=.30, leva=(0, 0, 0))
        w = larg * rng.uniform(.75, 1.25, m); out.append(mechas(P, G, w, w * .42, rng, raiz=.7))
    # the ridge where they are all born: the hairs side by side, going over the crest
    u = np.linspace(.0, 1, 520); r = ln(u); tg = nrm(np.gradient(r, axis=0)); up = nrm(np.cross(np.cross(tg, (0, 1, 0)), tg)); sd = np.cross(tg, up); sd *= -np.sign(sd[:, :1]); a = np.linspace(0, 2 * math.pi, 40, endpoint=False); x = np.arange(520)[:, None] * 1.0; o = np.sin(a)[None] * 1.5 + .35 * np.sin(x * .05)
    fio = sum(k_ * np.sin(x * w_ + o * 1.6 + p_ + 2.6 * np.sin(x * (.017 + .011 * i) + i)) * (.6 + .4 * np.sin(x * .031 * (i + 1) + 2 * i)) for i, (w_, k_, p_) in enumerate(((.83, .035, .3), (1.27, .03, 1.1), (1.9, .022, 2.0), (.29, .055, 4.0), (.071, .10, 2.2)))); g = np.minimum(np.minimum(u / .07, (1 - u) / .05), 1)[:, None] ** .6 * .94 + .06; h = (1 + .55 * fio) * g
    V = r[:, None] + sd[:, None] * (.0060 + .0170 * np.cos(a)[None] * h)[..., None] + up[:, None] * (-.006 + .0210 * np.sin(a)[None] * h)[..., None]; i = np.arange(519)[:, None] * 40 + np.arange(40); j = np.arange(519)[:, None] * 40 + (np.arange(40) + 1) % 40; F = np.stack([i, i + 40, j + 40, j], -1).reshape(-1, 4)
    q = V[260]; k_ = np.cross(q[1] - q[0], V[261, 0] - q[0]) @ (q[0] - q.mean(0)); out.append((V.reshape(-1, 3), F if k_ < 0 else F[:, ::-1]))
    # the forelock, down the brow between the eyes, a little to the right of the line
    R, t = M['cabeca']; m = 20; h = np.array([H(rng.uniform(.0, .034), .004, x) for x in np.linspace(-.017, .017, m)]) @ R.T + t; up = R @ np.array([0, .8, .35]); fr = R @ (H(1, 0) - H(0, 0)); L = np.interp(np.arange(m), [0, 7, 14, 19], [.20, .29, .27, .18]) * rng.uniform(.85, 1.1, m); lid = np.array([5] * 11 + [14] * 9)
    P, G = cai(c, h, np.tile(up * .10 + fr * 1., (m, 1)) + R[:, 0] * np.linspace(-.22, .22, m)[:, None], L, lid, .004 + rng.uniform(0, .010, m), rng.uniform(.25, .5, m), rng.uniform(0, .25, m), n=26, puxa=.35, leva=(-.05, 0, 0)); w = .0105 * rng.uniform(.75, 1.25, m); out.append(mechas(P, G, w, w * .5, rng, raiz=.6)); return out


def cauda(c, M, ossos, semente=11):
    """The tail: the dock in the middle, the hair born all along it, longest from the top."""
    rng = np.random.default_rng(semente); from scipy.interpolate import Akima1DInterpolator as Ak; Q = np.array([M[n][0] @ np.array(h) + M[n][1] for n, h in ossos]); s = np.linspace(0, 1, len(Q)); ln = Ak(s, Q); out = []
    for m, k, r0, larg, comp in ((34, 4, .014, .0240, 1.0), (42, 7, .026, .0200, .93), (22, 7, .034, .012, .82)):
        u = rng.uniform(.02, .75, m) ** 1.15; a = np.linspace(-2.5, 2.5, m) + rng.uniform(-.1, .1, m); tg = nrm(ln(np.minimum(u + .05, 1)) - ln(np.maximum(u - .05, 0))); sd = np.tile([1., 0, 0], (m, 1)); bk = np.cross(sd, tg); bk *= -np.sign(bk[:, 2:]); rad = sd * np.sin(a)[:, None] + bk * np.cos(a)[:, None]; r = ln(u) + rad * r0 * .55
        L = (np.interp(u, [0, 1], [1.02, .74]) * comp * rng.uniform(.74, 1.06, m)); lid = _tufos(m, k, rng)
        P, G = cai(c, r, tg * 1. + rad * .42 + bk * .30, L, lid, np.full(m, .012), rng.uniform(.10, .30, m), rng.uniform(0, 1, m)[lid] + rng.uniform(-.1, .1, m), puxa=.24, peso=.13, n=36, leva=(-.03, 0, 0)); G = nrm(G * 0 + np.tile(rad, (36, 1, 1)) + 1e-6); w = larg * rng.uniform(.75, 1.25, m); out.append(mechas(P, G, w, w * .5, rng, raiz=.42))
    P = ln(np.linspace(0, 1, 30))[:, None]; G = np.tile([[0, .3, -1.]], (30, 1, 1)); out.append(mechas(P, G, np.array([.030]), np.array([.026]), rng, raiz=.95)); return out
