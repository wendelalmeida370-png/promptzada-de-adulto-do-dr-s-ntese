# crina: the mane, the forelock and the tail, carved as a sculptor carves them — few great masses, unlike one another; each a bundle of strands lying side by
# side, glued together for two thirds of the way and parting only near the tips. The heart of a mass falls by its own weight over the horse's own field; its
# strands go with it and are kept out of the skin. Every point knows how far down its lock it is and whose lock it is: the movement hangs on that.
import math
import numpy as np
from massa import nrm, Campo, _posa, pesos
COR = (.255, .236, .218); PONTA = .53  # (how far the tail's hair falls below its last bone)


def _campo(c, p, e=.004):
    """The distance to the skin and the way out of it."""
    n = len(p); d = c.mede(np.concatenate([p] + [p + s * e * np.eye(3)[i] for i in range(3) for s in (1, -1)])).reshape(7, n); return d[0], nrm(np.stack([d[1 + 2 * i] - d[2 + 2 * i] for i in range(3)], 1) + 1e-9)


def cai(c, r, d, comp, folga, onda, fase, peso=.24, n=30, leva=(0, 0, 0), freio=None):
    """The hearts of the masses fall together. r: the roots; d: how each is born; comp: its length; folga: how far it keeps from the skin. freio: a way (the crest's) it may not slide along at first. Returns the lines (n, masses, 3) and the way out at each point."""
    p = r.copy(); d = nrm(d); ds = (comp / (n - 1))[:, None]; P, G = [p.copy()], [_campo(c, p)[1]]
    for j in range(1, n):
        t = j / (n - 1); g = G[-1]; b = np.cross(d, g); w = onda[:, None] * np.sin(2 * math.pi * (1.1 * t * comp / .34 + fase))[:, None] * b
        d = nrm(d * (1 - peso) + peso * (np.array([0, -1., 0]) + np.asarray(leva) + w)); d = d if freio is None else nrm(d - freio * ((d * freio).sum(1) * max(1 - t * 1.6, 0))[:, None]); D, g = _campo(c, p + d * ds); d = np.where((D < folga * 1.5)[:, None], d - g * np.minimum((d * g).sum(1), 0)[:, None], d); d = nrm(d); p = p + d * ds
        D, g2 = _campo(c, p); p = p + g2 * np.clip(folga - D, 0, .02)[:, None]; a = np.exp(-np.maximum(D, 0) / .05)[:, None]; P.append(p.copy()); G.append(nrm(G[-1] * .55 + .45 * (g2 * a + G[-1] * (1 - a))))
    return np.stack(P), np.stack(G)


def fios(P, N, larg, esp, q, ponta=.42, raiz=.5, so=None):
    """The skin of the strands. P: their lines (n, m, 3); N: the way each turns its flat side; larg, esp: half breadth and half thickness; so: keep but so many stations of each line, closer at the root, where it goes over the crest. Returns v, f and how far down each point is."""
    n, m = P.shape[:2]; T = nrm(np.gradient(P, axis=0)); B = nrm(np.cross(T, N)); N = np.cross(B, T); t = np.linspace(0, 1, n)[:, None]
    perfil = (raiz + (1 - raiz) * np.minimum(t / .10, 1)) * np.sqrt(np.clip((1 - t) / (1 - ponta), 0, 1)) ** 1.2; perfil[-1] = .04; a = np.linspace(0, 2 * math.pi, q, endpoint=False); ca, sa = np.cos(a), np.sin(a)
    if so: i = np.unique(np.round(np.linspace(0, 1, so) ** 1.5 * (n - 1)).astype(int)); lg = lambda a: np.broadcast_to(a, (n, m))[i]; larg, esp = lg(larg), lg(esp); P, B, N, t, perfil, n = P[i], B[i], N[i], t[i], perfil[i], len(i)
    V = P[:, :, None] + (perfil * larg)[..., None, None] * ca[:, None] * B[:, :, None] + (perfil * esp)[..., None, None] * sa[:, None] * N[:, :, None]; V = V.transpose(1, 0, 2, 3).reshape(-1, 3)
    i = np.arange(n - 1)[:, None] * q + np.arange(q); j = np.arange(n - 1)[:, None] * q + (np.arange(q) + 1) % q; F = np.stack([i, j, j + q, i + q], -1).reshape(-1, 4)[:, ::-1]; F = np.concatenate([F + o * n * q for o in range(m)])
    return V, F, np.tile(np.repeat(t[:, 0], q), m)


def feixe(c, P, G, raizes, largura, grosso, rng, m, solta=.62, abre=.55, larg=.0045, folga=.004, q=8, curto=.16, cheio=0, so=None):
    """The strands of one mass. P, G: its heart (n, 3) and the way out along it; raizes: the root of each strand (m, 3); largura, grosso: half breadth and half thickness of the mass along it, from 0 to 1 (functions). They leave the roots, close on the heart, and part from solta on."""
    n = len(P); t = np.linspace(0, 1, n)[:, None]; T = nrm(np.gradient(P, axis=0)); B = nrm(np.cross(T, G)); N = np.cross(B, T); b = np.linspace(-1, 1, m); b = b + rng.uniform(-.35, .35, m) / m; h = np.sqrt(np.clip(1 - (b * .9) ** 2, 0, 1)) + rng.uniform(-.30, .16, m)
    # inside the mass the strands go by threes and fours, each little lock crossing its neighbour a little
    k = np.floor((b + 1) * .5 * max(m / 3.6, 1.01) * .999); f1 = rng.uniform(0, 6.28, int(k.max()) + 1)[k.astype(int)]; f2 = rng.uniform(0, 6.28, m); s = np.clip((t - solta) / (1 - solta), 0, 1); vai = b + .10 * np.sin(f1 + 5.2 * t) * np.minimum(t * 3, 1)
    L = largura(t) * (1 + abre * s ** 1.6); O = B[:, None] * (vai * L)[..., None] + N[:, None] * ((h - .4) * grosso(t))[..., None]
    fr = np.sin(2 * math.pi * (1.6 * t) + f2) * .010 * s ** 1.3 + np.sin(2 * math.pi * 1.1 * t + f1) * .010 * s; O = O + B[:, None] * fr[..., None]; S = P[:, None] + O
    e = np.clip(t / .24, 0, 1); e = (e * e * (3 - 2 * e))[..., None]; ini = raizes[None] + (P - P[0])[:, None] * .92; S = ini * (1 - e) + S * e
    # tips of unlike lengths: each strand stops where it stops
    fim = 1 - curto * rng.uniform(0, 1, m) ** .8 - .10 * np.abs(b) ** 2; x = np.linspace(0, 1, n); S = np.stack([np.stack([np.interp(x * fim[j], x, S[:, j, a]) for a in range(3)], 1) for j in range(m)], 1)
    if c is not None:
        z = S[2:].reshape(-1, 3); D, g = _campo(c, z); z = z + g * np.clip(folga - D, 0, .03)[:, None]; S[2:] = z.reshape(n - 2, m, 3); S[2:-1] = .25 * S[1:-2] + .5 * S[2:-1] + .25 * S[3:]
    NN = nrm(np.repeat(N[:, None], m, 1) + B[:, None] * (b * .8)[:, None]); lw = larg * rng.uniform(.75, 1.3, m) * np.interp(np.linspace(0, 1, n), [0, .12, .7, 1], [.8, 1.1, 1, .8])[:, None]; larga = max(cheio / m, 1); return fios(S, NN, lw * larga ** .92 * (1.22 if so else 1), lw * (.34 if so else .58) * larga ** .35, q, so=so)  # (a page has fewer strands: each is a flat lock as broad as those it stands for, thin as a leaf, so the mass keeps covering the neck and does not read as so many cords)


def _junta(L):
    V, F, T, O, o = [], [], [], [], 0
    for v, f, t, dono in L: V.append(v); F.append(f + o); T.append(t); O.append(np.broadcast_to(np.asarray(dono, float), (len(v),))); o += len(v)
    return dict(v=np.concatenate(V), f=np.concatenate(F), t=np.concatenate(T), dono=np.concatenate(O))


# the great masses of the mane, from the withers to the poll: where each is born along the crest, how much of the crest it gathers, its length, half breadth, and how far over the skin it rides
def _massas(n=30):
    """Thirty free locks in two layers, no two alike; by a table of its own, so it is the same mane every day."""
    r = np.random.default_rng(5); out = []
    for camada in (0, 1):
        k = n // 2; u = (np.arange(k) + .5 + camada * .45) / (k + .3); u = u + r.uniform(-.012, .012, k)
        for i in range(k): out.append((float(min(u[i], .965)), float(r.uniform(.062, .080)), float(np.interp(u[i], [0, .07, .25, .6, .9, 1], [.20, .27, .33, .37, .33, .27]) * r.uniform(.70, 1.18)), float(r.uniform(.024, .040)), (.003 if camada == 0 else .010) + float(r.uniform(0, .004))))
    return out
MASSAS = _massas()
def crina(c, M, est, H, semente=7, m=24, n=34, q=6, so=None, olho=None):
    """est: the crest in the bind pose [(point, bone)]. The masses fall to the animal's right; from the other side one sees only the short hair rising and going over. dono: the place along the crest, 0 to 1 (the forelock: 2)."""
    rng = np.random.default_rng(semente); mt = m; m = max(int(round(m * .66)), 3); from scipy.interpolate import Akima1DInterpolator as Ak; Q = _posa(np.array([e[0] for e in est], float), pesos([e[1] for e in est], len(est)), M); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); s /= s[-1]; ln = Ak(s, Q); out = []
    def base(u): u = np.clip(u, 0, 1); r = ln(u); tg = nrm(ln(np.minimum(u + .02, 1)) - ln(np.maximum(u - .02, 0))); up = nrm(np.cross(np.cross(tg, (0, 1, 0)), tg)); sd = np.cross(tg, up); sd *= -np.sign(sd[:, :1]); return r, tg, up, sd
    u = np.array([a[0] for a in MASSAS]); r, tg, up, sd = base(u); comp = np.array([a[2] for a in MASSAS]); g = len(u); P, G = cai(c, r + up * .003 + sd * .008, sd * 1.0 - up * .10 - tg * .10, comp, np.array([a[4] for a in MASSAS]) + .004 + .005 * np.clip((u - .6) / .2, 0, 1), rng.uniform(.30, .66, g), rng.uniform(0, 1, g), n=n, peso=.30, freio=tg)
    for i, (u0, junta, _, w, alto) in enumerate(MASSAS):  # (the low ones are born first, the high ones lie over their edges)
        a = np.linspace(-1, 1, m); ra, ta, ua, sa = base(u0 + junta * .66 * a); lado = rng.uniform(-.008, .006, m); R = ra + sa * lado[:, None] + ua * (.001 + .3 * alto); R[0], R[-1] = R[0], R[-1]
        direto = np.dot(nrm(np.cross(nrm(P[6, i] - P[4, i]), G[5, i])), ta[m // 2]) > 0; uf = np.clip(u0 + junta * .66 * a, 0, 1)[::1 if direto else -1]
        v, f, t = feixe(c, P[:, i], G[:, i], R[::1 if direto else -1], lambda t, w=w: w * np.interp(t, [0, .18, .5, 1], [1.15, 1.08, .92, .26]), lambda t, w=w: (.004 + .12 * w) * np.interp(t, [0, .3, 1], [.5, 1, .6]), rng, m, cheio=16, so=so, larg=.0020 + .024 * w, solta=.40, abre=.70, curto=.34, folga=.0035 + alto * .6 + .005 * min(max((u0 - .6) / .2, 0), 1), q=q); out.append((v, f, t, np.repeat(uf, len(v) // m)))  # (each strand hangs from its own root)
    # the roots: short hair born a little to the left of the crest, rising and going over it to lie on the masses
    for lado, mm, comp, solo in ((1, int(mt * (7.4 if mt < 10 else 13)), .095, .010),):
        x = (np.arange(mm) + .5) / mm; ra, ta, ua, sa = base(.01 + .98 * x); L = comp * (1 + .22 * np.sin(x * 23) + .12 * np.sin(x * 61 + 1)) * np.interp(x, [0, .06, .9, 1], [.6, 1, 1, .8]) * rng.uniform(.82, 1.12, mm); P2, G2 = cai(c, ra - sa * ((.3 if so else 1) * (.0085 + .003 * np.sin(x * 53) + rng.uniform(-.004, .004, mm)))[:, None] - ua * .003, ua * .55 + sa * lado + ta * (.10 * np.sin(x * 37) + .08 * np.sin(x * 90) - .10 + rng.uniform(-.04, .04, mm))[:, None], L, np.full(mm, solo) * (1 + .4 * np.sin(x * 40)), np.full(mm, .2), x * 3, n=max(n // 3, 5), peso=.30, freio=ta)
        lw = .0068 * 78 / mm * rng.uniform(.8, 1.25, mm); v, f, t = fios(P2, G2, lw, lw * (.25 if so else .5), q, ponta=.5, raiz=.3, so=so and max(so // 2, 5)); d = np.repeat(.01 + .98 * x, len(v) // mm); o = (v, f, t * comp / .32, 0.); out.append(o); out[-1] = (v, f, t * comp / .32, d)
    # the forelock: from between the ears, parting in two over the brow
    R, t0 = M['cabeca']; X = R[:, 0]; fr, fo = R @ (H(1, 0) - H(0, 0)), R @ (H(0, 1) - H(0, 0))
    for x0, L, w, desvio, mm in ((.004, .285, .021, .10, max(mt - 2, 3)), (-.009, .235, .017, -.24, max(mt - 4, 3))):
        p0 = R @ H(.018, .010, x0) + t0; P2, G2 = cai(c, p0[None], (fr * .8 + fo * .25 + X * desvio)[None], np.array([L]), np.array([.012 if x0 > 0 else .006]), np.array([.35]), np.array([.15 if x0 > 0 else .6]), n=n, peso=.16, leva=X * desvio * .5); a = np.linspace(-1, 1, mm); rz = np.array([R @ H(.010 + .012 * math.sin(i * 2.4), .006, x0 + .013 * z) + t0 for i, z in enumerate(a)])
        if np.dot(nrm(np.cross(P2[6, 0] - P2[4, 0], G2[5, 0])), X) < 0: rz = rz[::-1]
        v, f, t = feixe(c, P2[:, 0], G2[:, 0], rz, lambda t, w=w: w * np.interp(t, [0, .3, 1], [.7, 1, .5]), lambda t: .008 * np.interp(t, [0, .3, 1], [.8, 1, .5]), rng, mm, cheio=20, so=so, larg=.0030, folga=.003, q=q, solta=.5); out.append((v, f, t, 2.))
    # the lashes of the upper lid: a short stiff row, out and a little down
    if olho and not so:
        for sx in (1, -1):
            x = np.linspace(-.0165, .0145, 27); a = np.stack([olho(i, .0145 - 26 * (i + .001) ** 2 - .0052, .0205 - 14 * (i + .002) ** 2) for i in x]); d = nrm(np.stack([olho(i * 1.35, .0125, .036) for i in x]) - np.stack([olho(i, .0085, .0195) for i in x])); lg_ = .0105 * (1 - (x / .024) ** 2) * rng.uniform(.8, 1.1, len(x)); tt = np.linspace(0, 1, 6)[:, None, None]
            Pl = a[None] + d[None] * lg_[None, :, None] * tt + np.array([0, -.0035, 0]) * tt ** 2; Pl = Pl * (sx, 1, 1); Pl = Pl @ R.T + t0; v, f, t = fios(Pl, np.tile(R[:, 1], (6, len(x), 1)), np.full(len(x), .00045), np.full(len(x), .00045), 5, ponta=.2, raiz=1.); out.append((v, f if sx > 0 else f, t * 0, 4.))  # (4: the lashes, which are dark; 3 is the tail)
    return _junta(out)


def cauda(c, M, ossos, semente=11, m=24, n=44, q=6, so=None):
    """The tail: the dock a cone in the middle, the hair born all along it; then one mass, full at half its length, that opens in strands only near the end. dono: 3."""
    rng = np.random.default_rng(semente); from scipy.interpolate import Akima1DInterpolator as Ak; Q = np.array([M[a][0] @ np.array(h) + M[a][1] for a, h in ossos]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); T0 = nrm(Q[-1] - Q[-2]); fim = Q[-1] + T0 * PONTA; Q = np.vstack([Q, fim]); s = np.append(s, s[-1] + PONTA); ln = Ak(s, Q); tot = s[-1]; out = []
    X = M['bacia'][0][:, 0]; x = np.linspace(-.05, .30, 26); eixo = np.where(x[:, None] < 0, ln(0.) + (ln(.01) - ln(0.)) * 100 * x[:, None], ln(np.maximum(x, 0)))[:, None]; G = np.tile(np.array([0, .3, -1.]), (26, 1, 1)); r = np.interp(x, [-.05, 0, .1, .30], [.030, .030, .024, .012])
    B = np.tile(X, (26, 1)); T = nrm(np.gradient(eixo[:, 0], axis=0)); N = np.cross(B, T); a = np.linspace(0, 2 * math.pi, 16, endpoint=False); v = (eixo + r[:, None, None] * (np.cos(a)[None, :, None] * B[:, None] + .92 * np.sin(a)[None, :, None] * N[:, None])).reshape(-1, 3); i = np.arange(25)[:, None] * 16 + np.arange(16); j = np.arange(25)[:, None] * 16 + (np.arange(16) + 1) % 16; F = np.stack([i, i + 16, j + 16, j], -1).reshape(-1, 4); out.append((v, F, np.repeat(np.clip(x, 0, 1) / tot, 16), 3.))
    # the masses: a ring round the heart of the tail; each born over a stretch of the dock, the outer ones from its top
    grande = lambda y: np.interp(y, [0, .12, .30, .55, .78, 1.], [.031, .044, .062, .074, .072, .080])
    for k, (ang, u0, ate, w, dentro) in enumerate(((-2.35, .02, .82, .030, 1.), (-1.45, .0, .95, .036, 1.), (-.55, .015, .87, .031, 1.06), (.35, .0, 1.0, .038, 1.), (1.2, .02, .80, .029, 1.05), (2.1, .01, .92, .034, 1.), (-2.9, .16, .95, .034, .75), (0., .20, 1.0, .040, .55), (1.7, .22, .98, .036, .5), (-1.9, .2, .97, .036, .5), (3.1, .1, .86, .032, .9))):
        y = np.linspace(u0, ate, n); ax = ln(y * tot); tg = nrm(np.gradient(ax, axis=0)); N = np.cross(np.tile(X, (n, 1)), tg); N *= -np.sign(N[:, 2:] + 1e-9); t = np.linspace(0, 1, n); an = ang + .30 * np.sin(2.6 * t + k * 1.7) * t; e = np.clip(t / .3, 0, 1); e = e * e * (3 - 2 * e); rad = np.sin(an)[:, None] * X + np.cos(an)[:, None] * N; rr = (.017 * (1 - e) + e * grande(y) * .74 * dentro)[:, None]
        P = ax + rad * rr + X * (.012 * np.sin(4.1 * t + k) * t)[:, None]; z = np.linspace(-1, 1, m); b0 = nrm(np.cross(nrm(np.gradient(P, axis=0)), rad)); Rz = P[0] + (b0[0] * (z * w * .55)[:, None]) - rad[0] * (.010 * z ** 2)[:, None] + tg[0] * (rng.uniform(0, .16, m) * (k > 5) + rng.uniform(0, .03, m))[:, None]
        v, f, t = feixe(None, P, rad, Rz, lambda t, w=w: w * np.interp(t, [0, .3, .62, .85, 1], [.55, 1.05, .95, .55, .16]), lambda t, w=w: .013 * np.interp(t, [0, .3, 1], [.7, 1, .6]), rng, m, cheio=24, so=so, larg=.0026 + .025 * w, q=q, solta=.55, abre=.50, curto=.30); out.append((v, f, u0 + t * (ate - u0), 3.))
    # the heart of the tail: one body of hair under the strands, so that no gap between them opens on the dark
    y = np.linspace(.10, .74, 22); ax = ln(y * tot); tg = nrm(np.gradient(ax, axis=0)); N = np.cross(np.tile(X, (22, 1)), tg); rr = grande(y) * .60 * np.interp(y, [.10, .2, .55, .74], [.5, 1, .9, .12]); v = (ax[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * X + np.sin(a)[None, :, None] * N[:, None])).reshape(-1, 3); i = np.arange(21)[:, None] * 16 + np.arange(16); j = np.arange(21)[:, None] * 16 + (np.arange(16) + 1) % 16; F = np.stack([i, i + 16, j + 16, j], -1).reshape(-1, 4); out.append((v, F, np.repeat(y, 16), 3.))
    # the short hair at the root of the dock, lying down its sides
    mm = int(m * 2.4); an = np.linspace(-2.1, 2.1, mm); y0 = .004 + .05 * np.abs(np.sin(np.arange(mm) * 2.4)); P = []
    for t in np.linspace(0, 1, 10): y = y0 + t * .17; ax = ln(y); tg = nrm(ln(y + .01) - ln(np.maximum(y - .01, 0))); N = np.cross(np.tile(X, (mm, 1)), tg); N *= -np.sign(N[:, 2:] + 1e-9); P.append(ax + (np.sin(an)[:, None] * X + np.cos(an)[:, None] * N) * (.027 + .016 * t))
    P = np.stack(P); rad = nrm(P - np.stack([ln(y0 + t * .17) for t in np.linspace(0, 1, 10)])); lw = np.full(mm, .0045 * 41 / mm); v, f, t = fios(P, rad, lw, lw * .6, q, ponta=.4, so=so and 4); out.append((v, f, t * .17 / tot, 3.))
    return _junta(out)
