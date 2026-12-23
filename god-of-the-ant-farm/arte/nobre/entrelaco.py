# entrelaco: ribbons that pass over and under one another, carved — the northern interlace, a braid, a knot, a beast whose own tail
# is woven through its neck. A ribbon is a line with a width; where two meet, one goes over: the crossings of each ribbon alternate
# by themselves (over, under, over…), its height swells over one and dives beneath the next, and nothing is cut.
#   T = Trama(F)                                  # F: a relevo.Folha (it may run on in x: a ribbon with segue=True joins its own start a sheet away)
#   T.fio('cobra', pts, [.02, .05, .012])         # the line's points, its width along it (one number, or some spread from end to end)
#   T.tece(alto=.012, sobe=.010)                  # → T.z (metres over the ground), T.dono (which ribbon, −1 none), T.s (metres along), T.t (−1..1 across)
#   T.m('cobra')                                  # its mask;  T.nos: where the crossings are
import numpy as np
from scipy import ndimage as nd
from relevo import borra, suave


def liso(pts, passo=.004, fecha=False):
    """A smooth line through the points (a centripetal Catmull–Rom), its samples evenly spaced."""
    P = np.asarray(pts, float)
    if len(P) == 2 and not fecha: n = max(2, int(np.hypot(*(P[1] - P[0])) / passo)); return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n + 1)[:, None]
    Q = np.vstack([P[-1:], P, P[:2]]) if fecha else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for a, b, c, d in zip(Q[:-3], Q[1:-2], Q[2:-1], Q[3:]):
        k = [0]; [k.append(k[-1] + max(np.hypot(*(v - u)), 1e-9) ** .5) for u, v in ((a, b), (b, c), (c, d))]; t = np.linspace(k[1], k[2], 24, endpoint=False)[:, None]
        g = lambda p, q, i, j: (p * (k[j] - t) + q * (t - k[i])) / (k[j] - k[i]); A, B, C = g(a, b, 0, 1), g(b, c, 1, 2), g(c, d, 2, 3); D, E = (A * (k[2] - t) + B * (t - k[0])) / (k[2] - k[0]), (B * (k[3] - t) + C * (t - k[1])) / (k[3] - k[1]); out.append((D * (k[2] - t) + E * (t - k[1])) / (k[2] - k[1]))
    R = np.vstack(out + [P[:1] if fecha else P[-1:]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(R, axis=0).T))]; n = max(4, int(round(s[-1] / passo))); q = np.linspace(0, s[-1], n + 1); return np.stack([np.interp(q, s, R[:, 0]), np.interp(q, s, R[:, 1])], 1)


class Trama:
    def __init__(self, F): self.F, self.fios, self.nos = F, [], []

    def fio(self, nome, pts, larg, fecha=False, segue=False, cruza=True, nivel=0., cru=False):
        """larg: its whole width. fecha: a ring. segue: its last point is its first, one sheet further. cruza=False: it lies where nivel says (metres) and weaves with nobody. cru: pts are samples already."""
        P = np.asarray(pts, float) if cru else liso(pts, .0025, fecha); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; w = np.interp(d / d[-1], np.linspace(0, 1, np.size(larg)), np.atleast_1d(larg)) / 2
        self.fios.append(dict(nome=nome, P=P, s=d, w=w, roda=fecha or segue, cruza=cruza, nivel=nivel)); return self

    def _cruza(self):
        L = self.F.w if self.F.em_x else None; X = []
        for i, a in enumerate(self.fios):
            for j in range(i, len(self.fios)):
                b = self.fios[j]
                if not (a['cruza'] and b['cruza']): continue
                for dx in (((0, 1) if i == j else (-1, 0, 1)) if L else (0,)):
                    p, r = a['P'][:-1], np.diff(a['P'], axis=0); q, u = b['P'][:-1] + [dx * (L or 0), 0], np.diff(b['P'], axis=0)
                    if (p.max(0) < q.min(0) - .01).any() or (p.min(0) > q.max(0) + .01).any(): continue
                    for k0 in range(0, len(p), 600):
                        pp, rr = p[k0:k0 + 600, None], r[k0:k0 + 600, None]; d = q[None] - pp; den = rr[..., 0] * u[None, :, 1] - rr[..., 1] * u[None, :, 0]; den = np.where(np.abs(den) < 1e-14, 1e-14, den)
                        t = (d[..., 0] * u[None, :, 1] - d[..., 1] * u[None, :, 0]) / den; v = (d[..., 0] * rr[..., 1] - d[..., 1] * rr[..., 0]) / den; I, J = np.where((t >= 0) & (t < 1) & (v >= 0) & (v < 1))
                        for m, n in zip(I, J):
                            m += k0
                            if i == j and dx == 0 and (n <= m + 2 or (a['roda'] and m == 0 and n >= len(p) - 2)): continue
                            if i == j and dx == 1 and a['roda'] and (m >= len(p) - 2 and n <= 1): continue
                            sa = a['s'][m] + t[m - k0, n] * (a['s'][m + 1] - a['s'][m]); sb = b['s'][n] + v[m - k0, n] * (b['s'][n + 1] - b['s'][n]); se = abs(den[m - k0, n]) / (np.hypot(*r[m]) * np.hypot(*u[n]) + 1e-12)
                            if se < .04: continue   # (two steps of one straight stretch are no crossing: only the rounding says they meet)
                            X.append((i, sa, j, sb, max(se, .35), a['P'][m]))
        return X

    def tece(self, alto=.012, sobe=.010, secao=.45, primeiro=1):
        """Weaves and carves. secao: how much of the height is round (the rest is the step at its edge). primeiro: who goes over first."""
        F = self.F; X = self._cruza(); ev = [[] for _ in self.fios]; self.nos = X
        for k, (i, sa, j, sb, se, p) in enumerate(X): ev[i].append((sa, k, 1)); ev[j].append((sb, k, -1))
        viz = [[] for _ in X]
        for e, f in zip(ev, self.fios):
            e.sort(); par = list(zip(e[:-1], e[1:])) + ([(e[-1], e[0])] if f['roda'] and len(e) > 1 and len(e) % 2 == 0 else [])
            for (s0, a, ra), (s1, b, rb) in par: viz[a].append((b, -ra * rb)); viz[b].append((a, -ra * rb))
        sinal = [0] * len(X)
        for k0 in range(len(X)):
            if sinal[k0]: continue
            sinal[k0] = primeiro; fila = [k0]
            while fila:
                a = fila.pop(0)
                for b, r in viz[a]:
                    if not sinal[b]: sinal[b] = sinal[a] * r; fila.append(b)
        ny, nx = F.ny, F.nx; K = np.full((ny, nx), -1., np.float32); Z = np.zeros((ny, nx), np.float32); self.dono = np.full((ny, nx), -1, np.int16); self.s = np.zeros((ny, nx), np.float32); self.t = np.zeros((ny, nx), np.float32); self.cima = np.zeros((ny, nx), np.float32)
        for i, f in enumerate(self.fios):
            s, w, P = f['s'], f['w'], f['P']; h = np.zeros(len(s)); e = ev[i]; ss = [q[0] for q in e]; Lf = s[-1]
            for n, (sc, k, r) in enumerate(e):
                o = X[k]; g = self.fios[o[2] if r == 1 else o[0]]; wo = np.interp(o[3] if r == 1 else o[1], g['s'], g['w']); ws = np.interp(sc, s, w); R0 = (wo + ws * .3) / o[4]; viz_ = [abs(sc - q) for q in ss if q != sc] + ([Lf - abs(sc - q) for q in ss if q != sc] if f['roda'] else []); R1 = min(R0 * 2.6, max(min(viz_ or [9]) * .98, R0 * 1.15)); R0 = min(R0, R1 * .75); d = np.abs(s - sc)
                if f['roda']: d = np.minimum(d, Lf - d)
                q = 1 - suave(R0, R1, d); v = sinal[k] * r; h = np.where(np.abs(q) > np.abs(h), q * v, h)
            sg = min(float(np.mean(w)) * .55, .020) / max(Lf / max(len(s) - 1, 1), 1e-6); h = nd.gaussian_filter1d(h, sg, mode='wrap' if f['roda'] else 'nearest')   # (a rise, never a cliff)
            h = h * sobe * .5 + (sobe * .5 if f['cruza'] else f['nivel']); A, B = P[:-1], P[1:]; D = B - A; LL = np.maximum((D ** 2).sum(1), 1e-14); cs = np.sqrt(LL)
            for dx in ((-1, 0, 1) if F.em_x else (0,)):
                for k in range(len(A)):
                    ww = max(w[k], w[k + 1])
                    if ww < 2e-4: continue
                    ax, ay = A[k, 0] + dx * F.w, A[k, 1]; e_ = ww + .001; x0 = int((min(ax, ax + D[k, 0]) - e_) * F.px); x1 = int((max(ax, ax + D[k, 0]) + e_) * F.px) + 2; y1 = ny - int((min(ay, ay + D[k, 1]) - e_) * F.py); y0 = ny - int((max(ay, ay + D[k, 1]) + e_) * F.py) - 2; x0, x1, y0, y1 = max(x0, 0), min(x1, nx), max(y0, 0), min(y1, ny)
                    if x0 >= x1 or y0 >= y1: continue
                    x = (np.arange(x0, x1) + .5) / F.px - ax; y = ((ny - np.arange(y0, y1) - .5) / F.py - ay)[:, None]; u = np.clip((x * D[k, 0] + y * D[k, 1]) / LL[k], 0, 1); ex, ey = x - u * D[k, 0], y - u * D[k, 1]; r = np.sqrt(ex * ex + ey * ey); W = w[k] + (w[k + 1] - w[k]) * u; t = r / np.maximum(W, 1e-6); z = h[k] + (h[k + 1] - h[k]) * u + alto * min(1., (ww / .012) ** .5) * (1 - secao + secao * np.sqrt(np.maximum(1 - t * t, 0))); g = (slice(y0, y1), slice(x0, x1)); ch = z - .6 * np.sqrt(np.maximum(r * r - (x * D[k, 1] - y * D[k, 0]) ** 2 / LL[k], 0)); M = (t <= 1) & (ch > K[g])   # (what spills over the end of a piece yields to the piece that is there)
                    if not M.any(): continue
                    K[g] = np.where(M, ch, K[g]); Z[g] = np.where(M, z, Z[g]); self.dono[g] = np.where(M, i, self.dono[g]); self.s[g] = np.where(M, s[k] + cs[k] * u, self.s[g]); self.t[g] = np.where(M, t * np.sign(D[k, 0] * ey - D[k, 1] * ex + 1e-12), self.t[g]); self.cima[g] = np.where(M, h[k], self.cima[g])
        self.z = np.maximum(Z, 0); self.cheio = (self.dono >= 0).astype(np.float32); return self

    def m(self, *nomes):
        """The mask of the ribbons whose name begins so (all, without a name)."""
        ids = [i for i, f in enumerate(self.fios) if not nomes or any(f['nome'].startswith(n) for n in nomes)]; return np.isin(self.dono, ids).astype(np.float32)

    def larg(self):
        """Half the width of the ribbon under each pixel, metres."""
        o = np.zeros_like(self.z)
        for i, f in enumerate(self.fios): q = self.dono == i; o[q] = np.interp(self.s[q], f['s'], f['w'])
        return o

    def junta(self, larg=.003):
        """0..1: the dark beside a ribbon where another, higher, passes over it."""
        F = self.F; a = borra(self.z, larg * F.px, F.em_x, F.em_y); return np.clip((a - self.z) / .003, 0, 1) * self.cheio

    def sulco(self, em, larg=.0016):
        """A line cut along each ribbon at |t| = em (metres wide, whatever the ribbon's width): its mask."""
        W = self.larg(); return np.clip(1.2 - np.abs(np.abs(self.t) - em) * W / (larg * .5), 0, 1) * self.cheio
