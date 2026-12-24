# formigas: the five tablets of the Ant Farm — «o vidro». First the workshop of the glass (the lit earth, the solid bodies of the ants,
# the pane with its reflections and fingerprints), which the frame and the face also use; then the pictures themselves.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *

LAMBAR, AMBAR, MEL, TERRA, UMBRA, FRIO = '#ffd88a', '#f0982e', '#c8741e', '#6b3d1f', '#1d110b', '#8fb9dc'  # (light amber, amber, honey, earth, umber, the glass's one blue)


def cl(c, k=1.): return lin(hexa(c)) * k                                # (a colour as light)
def passo(a, b, x): return suave(a, b, x)
def norm(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)


# ------------------------------ the sheet of light ------------------------------
class Vidro:
    """A picture made of light and of true depth: c the colour (linear), g the light that shines through, n the slopes, z the depth
    in metres (real: an ant is as thick as it is), m the gold, r the roughness. y runs UP, in metres."""
    def __init__(self, seed=1, w=LARG, h=ALTO, W=PX, H=PY, ss=2, cor=UMBRA):
        if MEIO: W, H = W // 2, H // 2
        self.w, self.h, self.W, self.H, self.ss, self.seed = w, h, W, H, ss, seed
        self.nx, self.ny = W * ss, H * ss; self.px = self.nx / w; self.rng = np.random.default_rng(seed)
        self.X, self.Y = np.meshgrid((np.arange(self.nx, dtype=np.float32) + .5) / self.px, (self.ny - .5 - np.arange(self.ny, dtype=np.float32)) / self.px)
        z = lambda *s: np.zeros((self.ny, self.nx) + s, np.float32)
        self.c = z(3) + cl(cor).astype(np.float32); self.g = z(3); self.n = z(2); self.z = z(); self.m = z(); self.r = z() + .62

    def ruido(self, passo_m, seed=0, oit=4, k=.5, estica=1.):
        """A noise whose great grain is so many metres; estica: that many times longer along x."""
        a = ruido(self.ny // 2, max(8, int(self.nx / 2 / estica)), passo_m * self.px / 2, self.seed * 131 + seed, oit, False, False, k)
        return nd.zoom(a, (self.ny / a.shape[0], self.nx / a.shape[1]), order=1).astype(np.float32)

    def masc(self, *formas, traco=0., fecha=True, borrao=0.):
        """The shapes (outlines or skia paths) as a mask; traco: only their stroke, this wide; borrao: softened, metres."""
        s = skia.Surface(self.nx, self.ny); c = s.getCanvas(); c.clear(skia.ColorBLACK); c.translate(0, self.ny); c.scale(self.px, -self.px)
        t = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        if traco: t.setStyle(skia.Paint.kStroke_Style); t.setStrokeWidth(float(traco)); t.setStrokeCap(skia.Paint.kRound_Cap); t.setStrokeJoin(skia.Paint.kRound_Join)
        for f in formas: c.drawPath(f if isinstance(f, skia.Path) else mo.via(np.asarray(f, float), fecha), t)
        a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255
        return self.borra(a, borrao) if borrao else a

    def borra(self, a, r): return borra(a.astype(np.float32), max(r * self.px, .3), False, False)

    def poe(self, m, cor, k=1.):
        """Paint over what a mask covers (cor: a colour, a light, or a whole picture of light)."""
        cor = cl(cor) if isinstance(cor, str) else np.asarray(cor, np.float32); a = np.clip(m * k, 0, 1)[..., None]; self.c += (cor - self.c) * a

    def vezes(self, k): self.c *= k[..., None] if np.ndim(k) == 2 else k
    def brilha(self, m, cor, k=1.): self.g += (m * k)[..., None] * (cl(cor) if isinstance(cor, str) else np.asarray(cor, np.float32))
    def sopro(self, x, y, r, r2=None, g=0.):
        """A round breath of light (a gaussian) at a place."""
        c, s = cos(g), sin(g); dx, dy = self.X - x, self.Y - y; u, v = dx * c + dy * s, -dx * s + dy * c; return np.exp(-(u / r) ** 2 - (v / (r2 or r)) ** 2)

    def relevo_de(self, h, m=None, k=1.):
        """The slopes of a height (metres), taken where a mask says."""
        gy, gx = np.gradient(h, 1 / self.px); n = np.stack([-gx, gy], -1) * k
        self.n = n.astype(np.float32) if m is None else self.n + (n - self.n) * m[..., None]

    def sombra(self, luz, comp=.10, passos=14, mole=.010):
        """Where the solid things keep the light from what lies behind them: the depth walked towards the lamp."""
        l = norm(luz); d = np.array([l[0], l[1]]) / max(np.hypot(l[0], l[1]), 1e-6); sobe = l[2] / max(np.hypot(l[0], l[1]), 1e-6); s = np.zeros_like(self.z)
        for i in range(1, passos + 1):
            t = comp * (i / passos) ** 1.4; dx, dy = int(round(d[0] * t * self.px)), int(round(d[1] * t * self.px))
            if not dx and not dy: continue
            q = desloca(self.z, -dx, dy); s = np.maximum(s, np.clip((q - self.z - t * sobe) / (mole + t * .25), 0, 1))
        return self.borra(s, .0015)

    def oclusao(self, raios=(.004, .010, .025), forca=1.):
        s = np.zeros_like(self.z)
        for r in raios: s += np.clip((self.borra(self.z, r) - self.z) / (r * 1.6), 0, 1)
        return np.clip(1 - s / len(raios) * forca, 0, 1)

    def pronto(self, exp=1., relevo=.75, fundo=.036, teto=.86, ao=.55, cheio=None):
        """→ [colour, relief, shade/roughness/metal, height], as carta.py keeps them."""
        ss, H, W = self.ss, self.H, self.W; dn = lambda a: a.reshape(H, ss, W, ss, *a.shape[2:]).mean((1, 3))
        c = dn((self.c + self.g) * exp); c = np.where(c < .5, c, .5 + (teto - .5) * (1 - np.exp(-(c - .5) / (teto - .5)))); a = np.clip(srgb(np.maximum(c, 0)), 0, 1).astype(np.float32)
        s = dn(self.n) * relevo; q = np.hypot(s[..., 0], s[..., 1]); s *= np.where(q > 1.1, 1.1 / np.maximum(q, 1e-6), 1)[..., None]; n = np.dstack([s, np.ones((H, W), np.float32)])
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        z = dn(self.z); t = cheio or max(float(np.quantile(z, .995)), .02); z = fundo * np.clip(z / t, -.1, 1)
        A = 1 - (1 - horizonte(z, W / self.w, H / self.h, (.003, .008, .02), False, False)) * ao
        return [a, n.astype(np.float32), np.dstack([A, np.clip(dn(self.r), .05, 1), (dn(self.m) > .5).astype(np.float32)]).astype(np.float32), z.astype(np.float32)]


def desloca(a, dx, dy):
    """The picture moved (dx to the right, dy down), its edge held."""
    q = np.roll(a, (dy, dx), (0, 1))
    if dy > 0: q[:dy] = q[dy]
    if dy < 0: q[dy:] = q[dy - 1]
    if dx > 0: q[:, :dx] = q[:, dx:dx + 1]
    if dx < 0: q[:, dx:] = q[:, dx - 1:dx]
    return q


# ------------------------------ the solid things ------------------------------
def gira(yaw=0., pitch=0., roll=0.):
    """The turn of a body: yaw round its height (positive: its front comes to the eye), pitch (its front rises), roll (in the sheet's plane)."""
    c, s = cos(yaw), sin(yaw); A = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]); c, s = cos(pitch), sin(pitch); B = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    c, s = cos(roll), sin(roll); C = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); return C @ B @ A


class Posto:
    """Where a body stands before the eye: its place on the sheet, its size, its turn, how strong the perspective is."""
    def __init__(self, x, y, k, R=None, z=0., persp=.6): self.x, self.y, self.k, self.z, self.persp = x, y, k, z, persp; self.R = np.eye(3) if R is None else R
    def f(self, q): return 1 / np.maximum(1 - q[..., 2] * self.persp, .15)
    def p(self, P):
        q = np.atleast_2d(np.asarray(P, float)) @ self.R.T; f = self.f(q)
        return np.stack([self.x + q[:, 0] * f * self.k, self.y + q[:, 1] * f * self.k, self.z + q[:, 2] * f * self.k], 1), f * self.k
    def em(self, o, R): return Sub(self, o, R)


class Sub(Posto):
    """A part with a turn of its own (a head on its neck), in the body's measures."""
    def __init__(self, pai, o, R): self.pai, self.o, self.Rs = pai, np.asarray(o, float), R; self.R = pai.R @ R
    def p(self, P): return self.pai.p(np.atleast_2d(np.asarray(P, float)) @ self.Rs.T + self.o)


class Corpo:
    """Solid things before the sheet, the nearest kept at each point: ellipsoids and tubes, each with its matter (a number)."""
    def __init__(self, V):
        self.V = V; s = (V.ny, V.nx); self.z = np.full(s, -9., np.float32); self.n = np.zeros(s + (3,), np.float32); self.mat = np.full(s, -1, np.int16)
        self.u = np.zeros(s, np.float32); self.mats = []; self.pelos = []

    def materia(self, cor, brilho=1., asp=.25, trans=0., luz=None, fio=None, metal=0, poro=0., funde=0., rima=1.):
        """cor; brilho: how much it mirrors; asp: how blurred; trans: how much light comes through its thin edges (its colour, luz); fio: what its rings are painted with;
        poro: how deep its pits are; funde: how far (in the body's measures) one part of it melts into the next; rima: how much it takes of the cold light at its edge."""
        self.mats.append(dict(cor=cl(cor), brilho=brilho, asp=asp, trans=trans, luz=cl(luz or AMBAR), fio=None if fio is None else cl(fio), metal=metal, poro=poro, funde=funde, rima=rima))
        return len(self.mats) - 1

    def _caixa(self, x0, x1, y0, y1):
        V = self.V; i0, i1 = max(0, int(x0 * V.px) - 1), min(V.nx, int(x1 * V.px) + 2); j0, j1 = max(0, int(V.ny - y1 * V.px) - 1), min(V.ny, int(V.ny - y0 * V.px) + 2)
        return (slice(j0, j1), slice(i0, i1)) if i1 > i0 and j1 > j0 else None

    def _fica(self, q, z, n, mat, u=0., k=1.):
        f = self.mats[mat]['funde'] * k
        if f:   # (two parts of one shell: where they are nearly as near, one surface)
            j = (self.mat[q] == mat) & (z > -8); d = z - self.z[q]; h = np.clip(.5 + .5 * d / f, 0, 1); perto = j & (np.abs(d) < f)
            zz = self.z[q] + d * h + f * h * (1 - h) * .5; nn = self.n[q] + (n - self.n[q]) * h[..., None]; nn /= np.maximum(np.linalg.norm(nn, axis=-1, keepdims=True), 1e-6)
            z = np.where(perto, zz, z); n = np.where(perto[..., None], nn, n)
        m = z > self.z[q]; self.z[q] = np.where(m, z, self.z[q]); self.n[q] = np.where(m[..., None], n, self.n[q]); self.mat[q] = np.where(m, mat, self.mat[q])
        self.u[q] = np.where(m, u, self.u[q])

    def elip(self, P, c, r, mat, R=None, aneis=(), degrau=.25, bossa=None):
        """An ellipsoid in the place P: its centre, its three radii, its own turn. aneis: rings across its x, where −1…1 (a step at each, as plates overlap);
        bossa: a height (metres) told by where it is on the ellipsoid, three numbers of −1…1."""
        (c,), (k,) = P.p([c]); A = P.R @ (np.eye(3) if R is None else R) @ np.diag(np.asarray(r, float) * k); S = np.sqrt((A ** 2).sum(1))
        b = self._caixa(c[0] - S[0], c[0] + S[0], c[1] - S[1], c[1] + S[1])
        if b is None: return
        V = self.V; x, y = V.X[b] - c[0], V.Y[b] - c[1]; Ai = np.linalg.inv(A); Q = Ai.T @ Ai; h = Q[0, 2] * x + Q[1, 2] * y
        d = h * h - Q[2, 2] * (Q[0, 0] * x * x + 2 * Q[0, 1] * x * y + Q[1, 1] * y * y - 1); ok = d > 0
        z = (-h + np.sqrt(np.maximum(d, 0))) / Q[2, 2]; p = np.stack([x, y, z], -1); n = p @ Q; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); u = p @ Ai[0]
        if len(aneis):
            ex = A[:, 0] / np.linalg.norm(A[:, 0]); t = np.zeros_like(u)
            for s in aneis: w = .10; t += np.where((u > s - w) & (u < s), ((u - s + w) / w) ** 2, 0) - np.where((u >= s) & (u < s + w * .35), 1 - (u - s) / (w * .35), 0) * .9
            n = n + ex * (t * degrau)[..., None]; n /= np.linalg.norm(n, axis=-1, keepdims=True); u = np.clip(sum(np.exp(-((u - s) / .035) ** 2) for s in aneis), 0, 1)
        else: u = np.zeros_like(u)
        if bossa is not None:
            q = p @ Ai.T; h = np.where(ok, bossa(q[..., 0], q[..., 1], q[..., 2]), 0); gy, gx = np.gradient(h, 1 / V.px); n = n + np.stack([-gx, gy, 0 * gx], -1)
            n /= np.linalg.norm(n, axis=-1, keepdims=True); z = z + h
        if self.mats[mat]['poro'] and min(ok.shape) > 6:
            T, L = couro(); w = np.asarray(r, float); q = p @ Ai.T * w; o = np.argmax(np.abs(q / w ** 2), -1)   # (seen along the axis it faces most)
            i = np.where(o == 1, q[..., 2], q[..., 1]) + o * .11; j = np.where(o == 0, q[..., 2], q[..., 0]) + o * .07; i, j = (i / L * T.shape[0]) % T.shape[0], (j / L * T.shape[1]) % T.shape[1]
            t = T[i.astype(int) % T.shape[0], j.astype(int) % T.shape[1]] * self.mats[mat]['poro'] * k; gy, gx = np.gradient(np.where(ok, t, 0), 1 / V.px)
            n = n + np.stack([-gx, gy, 0 * gx], -1) * np.clip(n[..., 2:3] * 1.6 - .1, 0, 1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        self._fica(b, np.where(ok, z + c[2], -9), n.astype(np.float32), mat, u.astype(np.float32), k)

    def tubo(self, P, pts, r, mat, liso=0, u=0.):
        """A tube along points, as thick at each as told (r: a number or a list); liso: this many more points between, on a smooth line."""
        pts = np.asarray(pts, float); r = np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, np.size(r)), np.atleast_1d(r).astype(float))
        if liso: t = np.linspace(0, len(pts) - 1, (len(pts) - 1) * liso + 1); r = np.interp(t, np.arange(len(pts)), r); pts = _macio(pts, t)
        Q, k = P.p(pts); r = r * k; V = self.V; b = self._caixa((Q[:, 0] - r).min(), (Q[:, 0] + r).max(), (Q[:, 1] - r).min(), (Q[:, 1] + r).max())
        if b is None: return
        for i in range(len(Q) - 1):
            a, c, ra, rc = Q[i], Q[i + 1], r[i], r[i + 1]; b = self._caixa(min(a[0] - ra, c[0] - rc), max(a[0] + ra, c[0] + rc), min(a[1] - ra, c[1] - rc), max(a[1] + ra, c[1] + rc))
            if b is None: continue
            X, Y = V.X[b], V.Y[b]; d = c - a; L = d[0] ** 2 + d[1] ** 2 + 1e-12; t0 = ((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / L; t = np.clip(t0, 0, 1)
            x, y = X - a[0] - d[0] * t, Y - a[1] - d[1] * t
            fora = ((t0 < 0) & (i > 0)) | ((t0 > 1) & (i < len(Q) - 2))   # (between two lengths the round end only fills the bend)
            R = ra + (rc - ra) * t; q = R * R - x * x - y * y; zz = np.sqrt(np.maximum(q, 0)); n = np.stack([x, y, zz], -1) / np.maximum(R, 1e-9)[..., None]
            self._fica(b, np.where(q > 0, a[2] + d[2] * t + zz - fora * R * .45, -9), n.astype(np.float32), mat, u)

    def pinta(self, luzes, amb, onde=None, sombra=None, relevo=1., aspereza=None, fria=((.86, .50), .85), costura=.55):
        """The bodies laid on the sheet: lit by lamps (direction, colour, strength), mirroring what is round them (amb: a function of the mirrored ray), light coming through their thin edges.
        fria: whence the cold light of the glass comes, and how strong, down one flank of each; costura: how dark is the seam where a plate goes under the next."""
        V = self.V; m = self.mat >= 0
        if onde is not None: m &= onde > .5
        if not m.any(): return m
        V.z = np.where(m, self.z, V.z); s = V.oclusao((.004, .012, .030), 1.1)[m]; g = lambda k: np.array([M[k] for M in self.mats], np.float32)[self.mat[m]]
        n = self.n[m]; cor, br, asp, tr, lz = g('cor'), g('brilho')[:, None], g('asp')[:, None], g('trans')[:, None], g('luz'); u = self.u[m][:, None]
        fio = np.array([M['cor'] if M['fio'] is None else M['fio'] for M in self.mats], np.float32)[self.mat[m]]; cor = cor + (fio - cor) * u; dif = np.zeros_like(cor)
        sp = np.zeros_like(cor)
        if aspereza is not None: n = n + aspereza[m]; n /= np.linalg.norm(n, axis=-1, keepdims=True)
        for i, (d, c, k) in enumerate(luzes):
            l = norm(d); so = 1. if i or sombra is None else (1 - V.sombra(d, sombra)[m])[:, None]; nl = np.clip((n @ l + .12) / 1.12, 0, 1)[:, None]; h = norm(l + [0, 0, 1])
            nh = np.clip(n @ h, 0, 1)[:, None]
            e = 2 / np.maximum(asp, .06) ** 3; dif += nl * cl(c) * k * so; sp += nh ** e * (e + 8) / 60 * cl(c) * k * so * (.30 if i == 0 else .05)
        fr = .06 + .94 * (1 - np.clip(n[:, 2:3], 0, 1)) ** 4; r = np.stack([2 * n[:, 2] * n[:, 0], 2 * n[:, 2] * n[:, 1], 2 * n[:, 2] ** 2 - 1], -1); e = amb(r, asp)
        borda = (1 - np.clip(n[:, 2:3], 0, 1)) ** 1.6; o = s[:, None]
        V.c[m] = cor * (dif + .10) * o + (sp + e * (fr * 1.6 + .05)) * br * (.35 + .65 * o) + lz * tr * borda * (.5 + .5 * o)
        if fria:
            rm = g('rima'); f = np.array(fria[0]) / np.hypot(*fria[0]); a = np.clip(1 - n[:, 2], 0, 1); a = passo(.30, .92, a) * passo(.05, .80, (n[:, :2] @ f) / np.maximum(np.hypot(n[:, 0], n[:, 1]), 1e-6))
            V.c[m] += (a * rm * fria[1] * (.35 + .65 * s))[:, None] * cl('#9cc8f0')
        if costura:   # (where a plate goes under the next: a fine dark line, and the light on the lip of the upper one)
            zz = np.where(m, self.z, np.nan); e = np.zeros_like(self.z)
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)): d = desloca(zz, dx, dy) - zz; e = np.maximum(e, np.nan_to_num(passo(.0012, .0045, d)))
            V.c[m] *= (1 - np.clip(V.borra(e.astype(np.float32), .0010)[m] * 1.3, 0, 1) * costura)[:, None]
        V.g[m] = 0; V.n[m] = n[:, :2] * relevo; V.r[m] = np.clip(asp[:, 0] + .12, .1, 1); V.m[m] = g('metal'); return m


_COURO = []
def couro(n=1024, L=.36):
    """The skin of an ant seen from very near: a tile (n × n, L of her own measures wide) of small pits, close together, no two alike. → (heights, L)"""
    if not _COURO:
        g = np.random.default_rng(5); a = np.zeros((n, n), np.float32)
        for x, y, r in zip(g.uniform(0, n, 5200), g.uniform(0, n, 5200), g.uniform(4.5, 8.5, 5200)):
            w = int(r * 2.2); i, j = np.arange(int(y) - w, int(y) + w + 1), np.arange(int(x) - w, int(x) + w + 1); d = np.hypot(j[None] - x, i[:, None] - y) / r
            a[np.ix_(i % n, j % n)] = np.minimum(a[np.ix_(i % n, j % n)], -np.exp(-d ** 2.6))
        _COURO.append(a * .0011)
    return _COURO[0], L


def _macio(P, t):
    """A smooth line through points, read at steps t (Catmull–Rom)."""
    P = np.asarray(P, float); n = len(P); i = np.clip(np.floor(t).astype(int), 0, n - 2); f = (t - i)[:, None]; q = lambda j: P[np.clip(i + j, 0, n - 1)]
    a, b, c, d = q(-1), q(0), q(1), q(2)
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def ambiente(quente=AMBAR, onde=(.25, -.55), forca=2.2, larg=.45, janela=(-.42, .52), fria=1.6, teto=.05, cor_teto='#5a3a20'):
    """What a glossy thing mirrors in a farm of ants: the amber light behind the earth and, over it, someone's window, cold, with its cross."""
    def f(r, asp):
        x, y = r[:, 0:1], r[:, 1:2]; b = .05 + asp * .22   # (the lit earth under and round her: a low band that follows the plate, never a round spot)
        q = np.exp(-((y - onde[1] - .10 + .30 * (x - onde[0]) ** 2) / (larg * .42 + asp * .3)) ** 2) * passo(1.05, .25, np.abs(x - onde[0])) * forca * (.62 + .38 * np.cos(x * 9 + 1))
        cx, cy = np.abs(x - janela[0] - .12 * (y - janela[1])), np.abs(y - janela[1]); v = passo(.21 + b, .21 - b * .4, cx) * passo(.24 + b, .24 - b * .4, cy)
        cr = np.maximum(passo(.012 + b * .3, .03 + b * .5, cx), asp) * np.maximum(passo(.012 + b * .3, .03 + b * .5, cy), asp)
        return cl(quente) * q + cl(FRIO) * v * cr * fria / (1 + 6 * asp * asp) + cl(cor_teto) * teto * (1 + y)
    return f


# ------------------------------ an ant ------------------------------
# (in her own measures: x to her front, y up, z to her left; from the jaws to the tip of the belly she is about 1 long, her feet at y = −.26)
PATAS = dict(f=[(.17, .030, .045), (.19, .005, .085), (.27, .12, .185), (.36, -.13, .255), (.43, -.26, .275)], m=[(.07, .020, .045), (.07, -.005, .09), (.08, .15, .22), (.085, -.12, .32), (.10, -.26, .36)],
             t=[(-.02, .015, .045), (-.045, -.005, .085), (-.15, .17, .20), (-.31, -.11, .29), (-.40, -.26, .32)])


def pele(C, casco='#2a120a', ventre='#3a1a0c', perna='#4a200e', luz=AMBAR, fio='#b06a28', brilho=1.):
    """The matters of an ant: head, chest, belly, legs, eyes, jaws, horns."""
    return dict(cabeca=C.materia(casco, .95 * brilho, .24, .10, luz, poro=1., funde=.045),
        peito=C.materia(casco, .85 * brilho, .32, .12, luz, poro=1.4, funde=.010), ventre=C.materia(ventre, 1. * brilho, .18, .22, luz, fio), perna=C.materia(perna, .8 * brilho, .28, .55, luz),
                olho=C.materia('#050304', 3.4, .06, 0., luz), queixo=C.materia('#5a1f0c', 1. * brilho, .20, .35, luz), chifre=C.materia('#5a2a12', .7 * brilho, .30, .60, luz))


def cabeca_f(C, P, M, k=1., boca=.35, antena=None, olho=1., dentes=5, larga=1., mand=1., lados=(1, -1), cenho=0., cova=(.088, .036, .036)):
    """A head: its two lobes, its cheeks, the plate of the brow, the eyes, the toothed jaws (boca: how open), the elbowed horns (antena: for each side, elbow and tip;
    cova: where they are seated); boca may be told for each jaw; cenho: how much she frowns."""
    e = lambda c, r, m, **q: C.elip(P, np.multiply(c, k), np.multiply(r, k), M[m], **q); L = larga
    e((0, 0, 0), (.130, .108, .118 * L), 'cabeca'); [e((-.045, .025, s * .052 * L), (.092, .086, .074 * L), 'cabeca') for s in lados]
    [e((.045, -.035, s * .050 * L), (.080, .066, .064 * L), 'cabeca') for s in lados]
    e((.088, -.030, 0), (.048, .046, .058 * L), 'cabeca'); [e((.030, .026, s * .106 * L), (.036 * olho, .043 * olho, .020 * olho), 'olho') for s in lados]
    for s in lados:
        a = (boca if np.ndim(boca) == 0 else boca[0 if s > 0 else 1]) * s; J = lambda p: (np.array([.100, -.070, s * .050 * L]) + gira(-a, 0, 0) @ np.array([p[0] * mand, p[1] * mand, p[2] * mand * s])) * k
        C.tubo(P, [J(p) for p in ((-.01, .01, .0), (.040, .000, .030), (.085, -.008, .030), (.122, -.014, .008), (.143, -.018, -.016))],
            np.array([.030, .027, .021, .013, .0025]) * k * mand ** .5, M['queixo'], 5)
        for i in range(dentes):
            t = (i + .6) / dentes; b = np.array([.030 + .095 * t, -.008 * t, .022 + .010 * sin(pi * t) - .014 * t * t - .006])
            C.tubo(P, [J(b), J(b + [.008, -.002, -.030 + .010 * t])], np.array([.0090, .0010]) * k * mand ** .5, M['queixo'])
        if antena is None: A = [(.060, .20, .095), (.23, .235, .135), (.36, .13, .15)]
        else: A = antena[0 if s > 0 else 1]
        o = np.array([cova[0], cova[1], cova[2] * L]); f = np.array([1, 1, s]); cot = np.array(A[0]); t = np.linspace(0, 2 * pi, 13)
        C.tubo(P, (o + np.stack([.016 * np.cos(t) * .8, .010 + 0 * t, .016 * np.sin(t)], 1)) * f * k, .0050 * k, M['chifre'])
        if cenho: C.tubo(P, [np.array(q) * f * k for q in ((.054, .050, .022 * L), (.028, .060, .066 * L), (-.012, .045, .116 * L))], np.array([.028, .037, .018]) * k * cenho, M['cabeca'], 5)
        C.tubo(P, [o * f * k, (o * .5 + cot * .5 + [.0, .004, .010]) * f * k, cot * f * k], [.012 * k, .0085 * k, .0125 * k], M['chifre'], 5)
        F = _macio(np.array([cot] + [np.array(q) for q in A[1:]]), np.linspace(0, len(A) - 1, 11))
        for i in range(10):
            g = .0095 + .0050 * (i / 9) ** 2; p, q = F[i], F[i + 1]
            C.tubo(P, [(p * .92 + q * .08) * f * k, (p + q) / 2 * f * k, (p * .10 + q * .90) * f * k], np.array([.70, 1., .62]) * g * k, M['chifre'])


def formiga(C, P, M, cab=(0, 0, 0), k_cab=1., pescoco=(.395, .10, 0), patas=None, ventre=(0, 0), k_ventre=1., passo_=0., lados=(1, -1), no=True, **kc):
    """A whole ant at a place P. cab: the turn of her head; ventre: how the belly hangs (pitch) and swings (yaw); patas: legs said anew, e.g. {('f', 1): [five points]}; passo_: where in her step she is."""
    for j, (n, L) in enumerate(PATAS.items()):
        for s in (-1, 1):
            q = np.array((patas or {}).get((n, s), L), float); dito = (n, s) in (patas or {})
            if not dito and passo_ is not None:
                d = .050 * sin(passo_ + (pi if (j + (s > 0)) % 2 else 0)); q[2:, 0] += np.array([.4, .8, 1.]) * d
                q[3:, 1] += np.array([.4, 1.]) * max(0, cos(passo_ + (pi if (j + (s > 0)) % 2 else 0))) * .035
            q[:, 2] = np.abs(q[:, 2]) * s if not dito else q[:, 2]
            C.tubo(P, q[:2], [.030, .024], M['perna']); C.tubo(P, [q[1], q[1] * .5 + q[2] * .5, q[2]], [.016, .025, .015], M['perna'], 4)
            C.tubo(P, [q[2], q[2] * .45 + q[3] * .55, q[3]], [.0145, .0165, .0100], M['perna'], 3)
            for i in range(4): a, b = q[3] + (q[4] - q[3]) * i / 4, q[3] + (q[4] - q[3]) * (i + .85) / 4; C.tubo(P, [a, b], [.0070 - i * .0008, .0088 - i * .0010], M['perna'])
            d = norm(q[4] - q[3]) * .022; [C.tubo(P, [q[4], q[4] + d * [1, .2, 1] + [0, 0, o]], [.0045, .0010], M['perna']) for o in (-.010, .010)]
    C.elip(P, (.285, .080, 0), (.040, .036, .036), M['peito']); C.elip(P, (.185, .088, 0), (.108, .080, .074), M['peito']); C.elip(P, (.080, .090, 0), (.078, .062, .058), M['peito'])
    C.elip(P, (-.030, .062, 0), (.078, .058, .054), M['peito'], gira(0, 0, .25))
    if no: C.elip(P, (-.128, .058, 0), (.024, .052, .040), M['peito'], gira(0, 0, -.15)); C.tubo(P, [(-.09, .035, 0), (-.18, .045, 0)], [.022, .026], M['peito'])
    G = P.em((-.165, .055, 0), gira(ventre[1], 0, ventre[0]))
    C.elip(G, (-.185 * k_ventre, .020, 0), (.200 * k_ventre, .140 * k_ventre, .138 * k_ventre), M['ventre'], None, (.62, .22, -.20, -.58))
    H = P.em(pescoco, gira(*cab)); cabeca_f(C, H, M, k_cab, **kc); return H, G


def pelos(V, C, n=260, comp=.012, cor=LAMBAR, seed=3, mats=None, alfa=.5):
    """The short hairs that catch the light where a body turns away."""
    nz = C.n[..., 2]; cheio = C.mat >= 0; ok = cheio & (nz < .6) & ~nd.binary_erosion(cheio, iterations=5)
    if mats is not None: ok &= np.isin(C.mat, mats)
    J, I = np.nonzero(ok); pelugem(V, C, int(n * 1.4), comp * .8, seed + 1, mats)
    if not len(I): return
    r = np.random.default_rng(seed); q = r.integers(0, len(I), n); s = skia.Surface(V.nx, V.ny); c = s.getCanvas(); c.clear(skia.ColorBLACK)
    t = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, Style=skia.Paint.kStroke_Style, StrokeWidth=1.3)
    for a in q:
        i, j = I[a], J[a]; d = norm(C.n[j, i, :2]) * comp * V.px * r.uniform(.5, 1.2); g = r.normal(0, .35); d = np.array([d[0] * cos(g) - d[1] * sin(g), d[0] * sin(g) + d[1] * cos(g)])
        c.drawLine(float(i), float(j), float(i + d[0]), float(j - d[1]), t)
    m = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255; V.poe(m, cl(cor) * .8, alfa)


def pelugem(V, C, n, comp, seed, mats=None):
    """The down that lies on her shell: short pale hairs combed backwards, seen only where the light rakes them."""
    ok = (C.mat >= 0) & (C.n[..., 2] > .45) & (C.n[..., 2] < .96) & (C.n[..., 1] > -.55); cs = [i for i, M in enumerate(C.mats) if M['poro']]; ok &= np.isin(C.mat, mats or cs); J, I = np.nonzero(ok)
    if not len(I): return
    r = np.random.default_rng(seed); s = skia.Surface(V.nx, V.ny); c = s.getCanvas(); c.clear(skia.ColorBLACK); t = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.1)
    for a in r.integers(0, len(I), n):
        i, j = I[a], J[a]; v = C.n[j, i]; d = np.array([-v[0] * .5 + r.normal(0, .22), -.75 + v[1] * .5 + r.normal(0, .22)]); d = norm(d) * comp * V.px * r.uniform(.5, 1.1)
        k = int(255 * np.clip(.35 + v[1] * .5 - v[0] * .4, .12, 1)); t.setColor(skia.Color(k, k, k)); c.drawLine(float(i), float(j), float(i + d[0]), float(j - d[1]), t)
    m = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255; V.poe(m * ok, cl('#ffdcae') * .75, .55)


# ------------------------------ the earth and what is cut in it ------------------------------
def terra(V, faixas, seed=5, torto=.020, grao=1., pedras=90, luz=None):
    """The section of the farm: bands from the top down [(their upper height, colour)…], bent and dragged as earth settles, with grains, streaks and stones."""
    y = V.Y + V.ruido(.42, seed, 3) * torto * 2 + V.ruido(.05, seed + 1, 3) * torto * .22; K = np.broadcast_to(cl(faixas[0][1]), V.c.shape).astype(np.float32).copy()
    es = V.ruido(.030, seed + 2, 4, .6, 5.); fi = V.ruido(.0045, seed + 3, 2, .7); me = V.ruido(.10, seed + 4, 4, .6)
    for i, (h, c) in enumerate(faixas[1:]): a = passo(h + .003, h - .003, y + fi * .004)[..., None]; K = K + (cl(c) - K) * a; K *= 1 - (np.exp(-((y - h) / .0035) ** 2) * .30)[..., None]
    K *= np.clip(1 + es * .42 + fi * .42 * grao + me * .38, .25, 2.)[..., None]; V.c = K * (1 if luz is None else luz[..., None]); V.g[:] = 0; h = fi * .0011 * grao + es * .0012 + me * .002
    V.z = h.astype(np.float32); V.relevo_de(h, None, .8); V.r[:] = .85
    r = np.random.default_rng(seed)
    for _ in range(pedras): pedra(V, r.uniform(0, V.w), r.uniform(0, faixas[0][0] if faixas[0][0] < V.h else V.h), r.lognormal(-5.1, .55), r, luz)


def pedra(V, x, y, a, r, luz=None, cor=None):
    """A stone bedded in the earth."""
    a = min(a, .030); b = a * r.uniform(.5, .85); g = r.normal(0, .4)
    i0, i1, j0, j1 = int((x - 1.3 * a) * V.px), int((x + 1.3 * a) * V.px), int(V.ny - (y + 1.3 * a) * V.px), int(V.ny - (y - 1.3 * a) * V.px)
    if i0 < 0 or j0 < 0 or i1 >= V.nx or j1 >= V.ny or i1 - i0 < 4: return
    q = (slice(j0, j1), slice(i0, i1)); dx, dy = V.X[q] - x, V.Y[q] - y; u, v = (dx * cos(g) + dy * sin(g)) / a, (-dx * sin(g) + dy * cos(g)) / b; t = np.arctan2(v, u)
    f = sum(r.uniform(-.08, .08) * np.cos(k * t + r.uniform(0, 6)) for k in (2, 3, 4, 5)); d = np.abs(u) ** 2.3 + np.abs(v) ** 2.3 - 1 + f * 2
    m = passo(.06, -.06, d); s = np.sqrt(np.clip(-d, 0, 1)); n = np.stack([u * cos(g) - v * sin(g), u * sin(g) + v * cos(g)], -1) * .7
    c = cl(cor or ('#a9825a', '#7a5638', '#4e3422', '#c4a27a', '#8a6a52', '#5c4a40')[r.integers(6)]) * r.uniform(.7, 1.2)
    k = np.clip(.55 + .55 * (n[..., 1] * .8 - n[..., 0] * .4), .15, 1.3)
    if luz is not None: k = k * luz[q]
    V.vezes_em(q, 1 - .55 * passo(.5, -.1, d)); V.c[q] += (c * k[..., None] - V.c[q]) * m[..., None]; V.n[q] += (n - V.n[q]) * m[..., None]; V.z[q] += m * s * b * .5


def _vezes_em(self, q, k): self.c[q] *= k[..., None]
Vidro.vezes_em = _vezes_em


def cava(V, m, luz=AMBAR, claro=LAMBAR, forca=1., fundo=.05, borda=.012, halo=.05, foco=None, chao=.55, parede='#8a4a1c', funda=.022):
    """Tunnels and rooms cut through the earth, the light coming from behind: the far wall aglow, the thickness of the cut seen over the
    ceiling and under the floor, and the glow that soaks into the earth round them. foco: where the light is strongest (a picture of 0…1)."""
    m = V.borra(m, .0012); fr = np.clip(V.borra(m, borda) * 1.9 - .9, 0, 1); d = nd.distance_transform_edt(m > .5).astype(np.float32) / V.px; t = 1 - np.exp(-d / funda)
    f = 1. if foco is None else foco
    gr = V.ruido(.018, 41, 4, .6) * (.55 if funda > .03 else 1) + V.ruido(.20, 43, 3, .5) * (.6 if funda > .03 else 0)
    lu = (cl(parede) * .28 + (cl(luz) + (cl(claro) - cl(luz)) * (t ** 2)[..., None]) * (t * .95 + .05)[..., None]) * (forca * f * np.clip(1 + gr * .38, .4,
        1.7) if np.ndim(f) else forca * np.clip(1 + gr * .38, .4, 1.7))[..., None]
    p = int(borda * V.px); teto = np.clip(m - desloca(m, 0, p), 0, 1); piso = np.clip(m - desloca(m, 0, -int(p * chao)), 0, 1)
    hs = (V.borra(m * (f if np.ndim(f) else 1), halo) * .9 + V.borra(m * (f if np.ndim(f) else 1), halo * .3) * .8) * (1 - m); V.c *= (1 + hs * 5. * forca)[..., None]
    V.brilha(hs, luz, .055 * forca)
    V.poe(m, lu); V.poe(teto, cl(parede) * .10, .92); V.poe(piso, (cl(luz) * .55 * forca * (f if np.ndim(f) else 1)[..., None] if np.ndim(f) else cl(luz) * .55 * forca), .55)
    V.n *= (1 - m)[..., None]; e = V.borra(m, .004); gy, gx = np.gradient(e, 1 / V.px); V.n += np.stack([gx, -gy], -1) * .0045 * (1 - m * .6)[..., None]; V.z = V.z * (1 - m) - fundo * fr * m
    return m


def poeira(V, m, n, cor=LAMBAR, k=.5, seed=17):
    """Motes of dust in the lit air of a room, some near and soft, some far and sharp."""
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y = r.uniform(0, V.w), r.uniform(0, V.h)
        if m[min(V.ny - 1, int(V.ny - y * V.px)), min(V.nx - 1, int(x * V.px))] > .9: a = r.lognormal(-6.6, .5); V.sopro_em(x, y, a, cor, k * r.uniform(.3, 1) * min(1, (.0016 / a)))


def veia(pts, larg, n=14): return mo.fita(mo.curva(pts, n), larg)


def raiz(V, C, pts, r, mat, seed=1, ramos=5, fio=.4):
    """A root coming down through the earth, and what branches from it."""
    g = np.random.default_rng(seed); P = _macio(np.asarray(pts, float), np.linspace(0, len(pts) - 1, 26))
    P[:, :2] += np.cumsum(g.normal(0, r * .20, (26, 2)), 0) * np.linspace(0, 1, 26)[:, None]; R = np.linspace(r, r * .12, 26); C.tubo(Posto(0, 0, 1, persp=0), P, R, mat)
    if ramos:
        for _ in range(ramos):
            i = g.integers(3, 21); d = norm(P[i + 1, :2] - P[i, :2]); a = g.choice((-1, 1)) * g.uniform(.5, 1.1)
            v = np.array([d[0] * cos(a) - d[1] * sin(a), d[0] * sin(a) + d[1] * cos(a), 0]); L = r * g.uniform(6, 16)
            raiz(V, C, [P[i], P[i] + v * L * .5 + [0, -L * .1, -r * .2], P[i] + v * L + [0, -L * .4, -r * .6]], R[i] * fio * 1.4, mat, int(g.integers(1e6)), ramos // 3)


# ------------------------------ the pane ------------------------------
def digital(V, x, y, r, g=.3, seed=7, passo_=.0062):
    """The print of a finger on the glass: ridges round a heart, broken where the finger was dry. → 0…1"""
    c, s = cos(g), sin(g); dx, dy = V.X - x, V.Y - y; u, v = (dx * c + dy * s) / r, (-dx * s + dy * c) / (r * 1.32); w1, w2 = V.ruido(.10, seed, 2), V.ruido(.10, seed + 1, 2)
    a, b = u + w1 * .16, v + w2 * .16
    d = np.sqrt(a * a + np.where(b > 0, b * b, b * b * .30) + .010) + np.where(b < 0, -b * .10, 0); k = r / passo_; o = np.cos(2 * pi * d * k + 1.6 * np.arctan2(a, b + .25) * .5) * .5 + .5
    m = passo(1.0, .72, np.hypot(u, v) + w1 * .10); seco = passo(-.55, .25, V.ruido(.016, seed + 2, 3) + .25)
    return passo(.42, .72, o) * m * seco * (.55 + .45 * passo(-.3, .3, V.ruido(.12, seed + 3, 2))), m


def pano(V, faixas=((.10, .10, .9), (.30, .035, .6)), ang=1.12, k=.10, riscos=7, seed=9, poeira=60, cor=FRIO, dedo=None, k_dedo=.20):
    """The pane before everything: slanted sheets of someone's window, hair scratches, dust, the print of a finger (dedo: x, y, r, turn)."""
    r = np.random.default_rng(seed); q = V.X * sin(ang) - V.Y * cos(ang) + V.h * cos(ang) * .5
    for o, w, f in faixas: t = (q - o) / w; b = passo(0, .06, t) * passo(1.0, .78, t) * (.55 + .45 * t); V.brilha(b * (.35 + .65 * passo(0, V.h, V.Y)), cor, k * f)
    for _ in range(riscos):
        x, y, a, L = r.uniform(.05, V.w - .05), r.uniform(.05, V.h - .08), r.normal(.7, .5), r.uniform(.04, .20); t = np.linspace(0, 1, 12)
        P = np.stack([x + np.cos(a + t * r.normal(0, .4)) * L * t, y + np.sin(a) * L * t], 1)
        V.brilha(V.masc(P, traco=.0009, fecha=False) * np.clip(V.ruido(.03, seed + 60, 2) * 1.6 + .5, 0, 1), cor, k * 2.4)
    for _ in range(poeira): x, y = r.uniform(0, V.w), r.uniform(0, V.h); V.sopro_em(x, y, r.uniform(.0006, .0016), cor, k * r.uniform(1, 4))
    if dedo: m, a = digital(V, *dedo, seed=seed + 20); V.brilha(m, cor, k_dedo); V.brilha(a, cor, k_dedo * .10)


def _sopro_em(self, x, y, r, cor, k):
    i, j, w = int(x * self.px), int(self.ny - y * self.px), max(2, int(r * self.px * 3)); q = (slice(max(0, j - w), j + w), slice(max(0, i - w), i + w))
    self.g[q] += (np.exp(-((self.X[q] - x) ** 2 + (self.Y[q] - y) ** 2) / r ** 2) * k)[..., None] * cl(cor)
Vidro.sopro_em = _sopro_em


# ------------------------------ flat things that stand out: stones of a palace, a coin, a leaf ------------------------------
def placa(V, forma, cor, z=.01, luz=(-.5, .6), bisel=.004, k=1., grao=.10, asp=.7, metal=0, bossa=None, sobe=None, grad=None):
    """A flat thing with a rounded edge, lit from a side. bossa: its own height (a function of x, y) in metres; grad: (dark at its foot, light at its head); → its mask and its window."""
    p = forma if isinstance(forma, skia.Path) else mo.via(np.asarray(forma, float), True); b = p.getBounds(); e = bisel * 2.5
    i0, i1 = max(0, int((b.left() - e) * V.px)), min(V.nx, int((b.right() + e) * V.px) + 2)
    j0, j1 = max(0, int(V.ny - (b.bottom() + e) * V.px)), min(V.ny, int(V.ny - (b.top() - e) * V.px) + 2)
    if i1 - i0 < 2 or j1 - j0 < 2: return None
    s = skia.Surface(i1 - i0, j1 - j0); c = s.getCanvas(); c.clear(skia.ColorBLACK); c.translate(-i0, V.ny - j0); c.scale(V.px, -V.px)
    c.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); m = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255
    q = (slice(j0, j1), slice(i0, i1)); X, Y = V.X[q], V.Y[q]; d = nd.distance_transform_edt(np.pad(m > .5, 1))[1:-1, 1:-1] / V.px; t = np.clip(d / bisel, 0, 1)
    h = np.sqrt(1 - (1 - t) ** 2) * bisel * .7
    if bossa is not None: h = h + bossa(X, Y)
    gy, gx = np.gradient(nd.gaussian_filter(h, .8), 1 / V.px); n = np.stack([-gx, gy], -1); L = np.clip(1 + (n[..., 0] * luz[0] + n[..., 1] * luz[1]) * .8, .15, 2.4) * k
    if grad: y0, y1 = b.top(), b.bottom(); L = L * (grad[0] + (grad[1] - grad[0]) * np.clip((Y - y0) / max(y1 - y0, 1e-6), 0, 1))
    if grao: L = L * (1 + np.random.default_rng(int(abs(b.left() * 9e3 + b.top() * 7e3)) % 99991).normal(0, grao, m.shape).astype(np.float32) * .6)
    a = m[..., None]; V.c[q] += (cl(cor) * L[..., None] - V.c[q]) * a; V.g[q] *= 1 - a; V.n[q] += (n - V.n[q]) * a; zz = V.z[q] + z if sobe else z; V.z[q] += (zz + h - V.z[q]) * m
    V.r[q] += (asp - V.r[q]) * m; V.m[q] = np.where(m > .5, metal, V.m[q])
    return m, q


RET = caixa
def tri(x0, x1, y, h, xm=None): return [(x0, y), (x1, y), ((x0 + x1) / 2 if xm is None else xm, y + h)]
def arco_(x0, x1, y0, y1, n=12): r = (x1 - x0) / 2; t = np.linspace(0, pi, n); return [(x0, y0), (x1, y0)] + [(x0 + r + r * cos(a), max(y0, y1 - r) + r * sin(a)) for a in t]
def cupula(x0, x1, y, h, n=22): r = (x1 - x0) / 2; t = np.linspace(0, pi, n); return [(x0 + r + r * cos(a), y + h * sin(a)) for a in t]


def casa(nome):
    """A great house of one of the six peoples, its foot on y = 0, x from 0 to 1: [(outline, colour, level, kind)…] from the back to the front; kind: 'm' a wall, 'l' a light, 'o' gold, 's' a dark opening."""
    q = []; p = lambda f, c, z=0, t='m': q.append((f, c, z, t)); g = np.linspace
    if nome == 'egipcio':
        c, c2 = '#dcb678', '#b98a4c'; p([(.34, 0), (.66, 0), (.66, .42), (.34, .42)], c2); p(arco_(.42, .58, 0, .30, 3), '#f7b04a', 1, 'l')
        for x in (0., .60):
            p([(x, 0), (x + .40, 0), (x + .355, .66), (x + .045, .66)], c, 1); p([(x + .015, .66), (x + .385, .66), (x + .41, .73), (x - .01, .73)], '#3f7f8c', 2)
            p(RET(x + .11, .10, x + .17, .52), '#a4452c', 2); p(RET(x + .23, .10, x + .29, .52), '#2f6f9a', 2)
        for x in (.06, .90): p([(x - .022, 0), (x + .062, 0), (x + .050, .98), (x - .010, .98)], '#e8cfa0', 3); p(tri(x - .010, x + .050, .98, .10), FOLHA_OURO, 3, 'o')
    if nome == 'grego':
        for i in range(3): p(RET(i * .03, i * .035, 1 - i * .03, i * .035 + .035), '#e9dfc8', i)
        p(RET(.10, .105, .90, .60), '#7a2f22'); p(RET(.42, .105, .58, .44), '#f7b04a', 1, 'l')
        for x in g(.09, .91, 6): p([(x - .042, .105), (x + .042, .105), (x + .032, .56), (x - .032, .56)], '#f3ead6', 3); p(RET(x - .055, .555, x + .055, .59), '#f3ead6', 4)
        p(RET(.03, .59, .97, .68), '#e9dfc8', 4); [p(RET(x - .03, .61, x + .03, .66), '#3f6fa0', 5) for x in g(.10, .90, 8)]; p(tri(.0, 1., .68, .25), '#f3ead6', 4)
        p(tri(.13, .87, .705, .175), '#a4452c', 5); p(bola(.5, .765, .045, n=14), FOLHA_OURO, 6, 'o')
        [p(tri(x - .04, x + .04, y, .09), FOLHA_OURO, 5, 'o') for x, y in ((.02, .68), (.98, .68), (.5, .92))]
    if nome == 'nordico':
        w, w2 = '#7a4a28', '#4a2a18'
        for i, (a, y, h) in enumerate(((0., .0, .34), (.14, .44, .22), (.28, .78, .18))):
            p(RET(a + .08, y, .92 - a, y + h), w, i); [p(RET(x - .012, y, x + .012, y + h), w2, i + 1) for x in g(a + .12, .88 - a, 5 - i)]
            p([(a - .04, y + h - .03), (1.04 - a, y + h - .03), (.86 - a * .9, y + h + .20), (.14 + a * .9, y + h + .20)], ('#8a3a24', '#6e4a2c', '#8a3a24')[i], i + 2)
            for s in (-1, 1):
                X = lambda u: .5 + s * u
                p([(X(.54 - a), y + h - .04), (X(.62 - a), y + h + .06), (X(.60 - a), y + h + .13), (X(.55 - a), y + h + .07), (X(.47 - a), y + h + .02)], '#d9a441', i + 3)
        p(tri(.40, .60, 1.12, .26), '#6e4a2c', 6); p(RET(.492, 1.36, .508, 1.50), FOLHA_OURO, 6, 'o'); p(arco_(.42, .58, 0, .26), '#f7b04a', 3, 'l')
        [p(arco_(x, x + .05, .52, .62), '#f7b04a', 4, 'l') for x in (.30, .475, .65)]
    if nome == 'romano':
        p(RET(0, 0, 1, .40), '#e2d3b8'); [p(arco_(x, x + .10, .06, .30), ('#3a2418', '#f7b04a')[i % 2], 1, ('s', 'l')[i % 2]) for i, x in enumerate(g(.04, .86, 6))]
        p(RET(-.02, .40, 1.02, .46), '#f3ead6', 2)
        p(RET(.12, .46, .88, .74), '#d9c4a2', 1); [p(RET(x - .02, .46, x + .02, .71), '#f3ead6', 3) for x in g(.15, .85, 8)]; p(RET(.09, .71, .91, .77), '#f3ead6', 3)
        p(cupula(.13, .87, .77, .40), '#c98a4c', 2)
        [p(mo.fita(np.stack([.5 + s * .37 * np.sin(g(0, pi / 2, 10)), .77 + .40 * np.cos(g(0, pi / 2, 10))], 1), .012), '#f0c674', 3) for s in (-.8, -.4, 0, .4, .8)]
        p(RET(.44, 1.15, .56, 1.24), '#f3ead6', 4); p(cupula(.44, .56, 1.24, .07), FOLHA_OURO, 5, 'o'); [p(RET(x, .46, x + .05, .60), '#c0503a', 2) for x in (.0, .95)]
    if nome == 'classico':
        for i, (a, y, h, c) in enumerate(((0, 0, .30, '#b9793f'), (.13, .30, .24, '#c98f52'), (.26, .54, .20, '#b9793f'))):
            p([(a, y), (1 - a, y), (.98 - a, y + h), (a + .02, y + h)], c, i); [p(RET(x - .010, y, x + .010, y + h - .02), '#8f5628', i + 1) for x in g(a + .07, .93 - a, 11 - i * 3)]
            p(RET(a - .01, y + h - .025, 1.01 - a, y + h + .015), '#e0b27a', i + 2)
        p(RET(.36, .74, .64, .96), '#2f6fa8', 3); p(arco_(.45, .55, .74, .90), '#f7b04a', 4, 'l'); [p(tri(x - .025, x + .025, .96, .05), '#4f9ac8', 4) for x in g(.385, .615, 5)]
        p([(.40, 0), (.60, 0), (.55, .54), (.45, .54)], '#e0b27a', 5); [p(RET(.41 + y * .09, y, .59 - y * .09, y + .012), '#8f5628', 6) for y in g(.03, .50, 11)]
        [p(arco_(x, x + .09, 0, .16), '#3a2418', 5, 's') for x in (.10, .81)]
    if nome == 'asteca':
        for i in range(5):
            a, y = i * .078, i * .145; p([(a, y), (1 - a, y), (.965 - a, y + .145), (a + .035, y + .145)], ('#c8503a', '#d9694a')[i % 2], i)
            p(RET(a + .02, y + .115, .98 - a, y + .145), '#efdcae', i + 1)
        p([(.34, 0), (.66, 0), (.61, .725), (.39, .725)], '#efdcae', 6); [p(RET(.36 + y * .06, y, .64 - y * .06, y + .013), '#a8623a', 7) for y in g(.03, .69, 15)]
        for x, c in ((.375, '#2f8f93'), (.515, '#c8503a')):
            p(RET(x, .725, x + .11, .89), '#efdcae', 6); p(RET(x + .035, .725, x + .075, .84), '#f7b04a', 7, 'l')
            p([(x - .012, .88), (x + .122, .88), (x + .10, 1.02), (x + .01, 1.02)], c, 7); [p(tri(u - .012, u + .012, 1.02, .05), '#efdcae', 7) for u in g(x + .02, x + .09, 4)]
    return q


SEIS = ('egipcio', 'grego', 'nordico', 'romano', 'classico', 'asteca')


def ergue(V, nome, x, y, w, luz=(-.5, .6), k=1., noite=0., z=0., aceso=1., tom=None, dz=.0016, h=None):
    """One of those houses on the sheet: its foot at (x, y), w wide. noite: how far it falls into the dusk (tom: its colour)."""
    h = h or w; B = max(w * .012, .0011)
    for f, c, n, t in casa(nome):
        f = f if isinstance(f, skia.Path) else np.asarray(f, float)
        if isinstance(f, skia.Path): M = skia.Matrix(); M.setAll(w, 0, x, 0, h, y, 0, 0, 1); q = skia.Path(); f.transform(M, q); f = q
        else: f = np.stack([x + f[:, 0] * w, y + f[:, 1] * h], 1)
        cor = mix(c, tom or '#2a2238', noite) if t != 'l' else c
        r = placa(V, f, cor, z + n * dz, luz, B, (k if t != 'l' else .9), .08, .33 if t == 'o' else .8, int(t == 'o'), grad=None if t in 'lo' else (.72, 1.12))
        if t == 'l' and r is not None: V.g[r[1]] += r[0][..., None] * cl('#ffb347') * .55 * aceso


def perfil_de(nome, x, y, w, h=None, vira=False):
    """The outlines of a house's great masses (what a mirror, or a shadow, keeps of it)."""
    s = -1 if vira else 1; h = h or w; o = []
    for f, c, n, t in casa(nome):
        if t in 'ls' or isinstance(f, skia.Path): continue
        o.append(np.stack([x + np.asarray(f)[:, 0] * w, y + s * np.asarray(f)[:, 1] * h], 1))
    return o


# ------------------------------ the hand ------------------------------
# (a true volume, in centimetres: x to the thumb's side, y to the fingers, z out of the back of the hand; the wrist is at 0, a finger bends towards −z)
DEDOS = dict(i=((2.95, 9.1, .25), (4.75, 2.85, 2.2), (1.00, .86, .75, .62)), m=((1.00, 9.6, .45), (5.4, 3.40, 2.35), (1.02, .90, .78, .64)),
             a=((-.95, 9.2, .35), (5.0, 3.20, 2.35), (.96, .84, .74, .60)), n=((-2.65, 8.3, .0), (4.0, 2.35, 2.05), (.86, .72, .64, .52)))


class Mao:
    """A hand in the pose told: flex: for each finger (knuckle, middle, tip) in degrees and how it spreads; polegar: the thumb's four points. Kept as a field of distances."""
    def __init__(self, flex, polegar, passo_=.13, caixa_=((-7.5, 8.5), (-15, 20), (-15.5, 11))):
        self.o = np.array([c[0] for c in caixa_], float); self.h = passo_; n = [int((b - a) / passo_) for a, b in caixa_]
        self.eixos = [np.arange(k, dtype=np.float32) * passo_ + a for k, (a, b) in zip(n, caixa_)]; self.D = np.full(n, 9., np.float32); self.ossos = {}; self.unhas = {}
        W = lambda a, b, ra, rb, k=.5, e=(1, 1, 1): self._cone(a, b, ra, rb, k, e)
        for a, b, ra, rb in (((1.25, -12, 8.4), (1.45, 0, 0), 2.45, 1.75), ((-1.25, -12, 8.4), (-1.35, 0, 0), 2.35, 1.65)): W(a, b, ra, rb, 1.6)
        for k, (M, L, r) in DEDOS.items(): W((M[0] * .52, .8, .0), (M[0], M[1] - .2, M[2] - .25), 1.45, 1.02 * r[0], 1.5)
        W((2.0, 2.2, -1.2), (3.2, 5.4, -1.7), 1.45, 1.10, 1.3); W((-2.3, 1.6, -.9), (-2.75, 6.2, -.9), 1.25, 1.0, 1.4)
        for k, (M, L, r) in DEDOS.items():
            f, ab_ = flex[k]; t = 0; p = np.array(M, float); J = [p]
            for i in range(3): t += np.radians(f[i]); s = np.radians(ab_); p = p + L[i] * np.array([sin(s) * cos(t * .8), cos(s) * cos(t), -sin(t)]); J.append(p)
            self.ossos[k] = J
            for i in range(3): W(J[i], J[i + 1] - (norm(J[i + 1] - J[i]) * r[3] * .75 if i == 2 else 0), r[i], r[i + 1], .28 if i else .8)
            t = np.radians(np.cumsum(f)); [self._bola(J[i] + np.array([0, sin(t[i] - .4), cos(t[i] - .4)]) * r[i] * .22, r[i] * .90, .35) for i in (0, 1)]
            d = norm(J[3] - J[2]); pal = norm(np.cross(d, [1, 0, 0])); pal = pal if pal @ np.array([0, -sin(t[2]), -cos(t[2])]) > 0 else -pal
            self._bola(J[3] - d * r[3] * 1.35 + pal * r[3] * .30, r[3] * .98, .4)
            do = -pal + np.array([.45, 0, 0]); do = norm(do - d * (do @ d)); self.unhas[k] = (J[3], d, do, np.cross(d, do), r[3])
        T = [np.array(q, float) for q in polegar]; self.ossos['p'] = T; W(T[0], T[1], 1.55, 1.12, 1.1); W(T[1], T[2], 1.08, .98, .45); W(T[2], T[3], .98, .74, .35)
        self._bola(T[1] * .97 + T[0] * .03, 1.10, .4)
        W(T[1] * .8 + T[0] * .2, np.array(DEDOS['i'][0]) * [1, .82, 1], .62, .62, 1.7); self.D = np.minimum(self.D, 1.9)
        d = norm(T[3] - T[2]); w = norm(self.ossos['i'][3] - T[3]); do = -(w - d * (w @ d)); do = norm(do) + np.array([.75, 0, 0]); do = norm(do - d * (do @ d)); self.unhas['p'] = (T[3] + d * .74, d, do, np.cross(d, do), .80)
        for c, d, do, la, R in self.unhas.values(): self._placa(c - d * R * .74 + do * R * .74, (d, do, la), (R * .92, R * .22, R * .70))

    def _onde(self, lo, hi, folga):
        s = []; lo, hi = np.asarray(lo) - folga, np.asarray(hi) + folga
        for a in range(3): i0 = max(0, int((lo[a] - self.o[a]) / self.h)); i1 = min(self.D.shape[a], int((hi[a] - self.o[a]) / self.h) + 2); s.append(slice(i0, max(i1, i0)))
        return tuple(s), np.meshgrid(*[e[q] for e, q in zip(self.eixos, s)], indexing='ij', sparse=True)

    def _junta(self, s, d, k): a = self.D[s]; h = np.clip(.5 + .5 * (a - d) / k, 0, 1); self.D[s] = a + (d - a) * h - k * h * (1 - h)
    def _bola(self, c, r, k): s, (X, Y, Z) = self._onde(c, c, r + 2.2); self._junta(s, (np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2) - r).astype(np.float32), k)
    def _placa(self, c, M, r):
        s, (X, Y, Z) = self._onde(c, c, max(r) + .6); M, r = np.array(M), np.array(r); q = [(M[i][0] * (X - c[0]) + M[i][1] * (Y - c[1]) + M[i][2] * (Z - c[2])) / r[i] for i in range(3)]
        q[1] = q[1] + .9 * q[2] ** 2 * r[2] / r[1] * .35; f = (np.abs(q[0]) ** 2.6 + np.abs(q[1]) ** 2 + np.abs(q[2]) ** 2.6) ** .45; self._junta(s, ((f - 1) * r[1] * 1.2).astype(np.float32), .05)

    def _cone(self, a, b, ra, rb, k, e):
        a, b = np.asarray(a, float), np.asarray(b, float); R = max(ra, rb); s, (X, Y, Z) = self._onde(np.minimum(a, b), np.maximum(a, b), R + 2.2); d = b - a; L = d @ d
        t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / L, 0, 1)
        q = np.sqrt((X - a[0] - d[0] * t) ** 2 + (Y - a[1] - d[1] * t) ** 2 + (Z - a[2] - d[2] * t) ** 2) - (ra + (rb - ra) * t); self._junta(s, q.astype(np.float32), k)

    def le(self, P, A=None, o=1): return nd.map_coordinates(self.D if A is None else A, ((P - self.o) / self.h).T, order=o, mode='nearest', prefilter=False)

    def ve(self, V, x, y, k, R, persp=.02, luz=(0, 1, .4), centro=(0, 6, -3)):
        """Looked at: R turns the hand before the eye, k metres of the sheet a centimetre, its `centro` at (x, y). → a dict of pictures (where; the point in the hand; the slope; how thick to the light behind; how open)."""
        c = np.array(centro, float); far = 24.; X, Y = V.X, V.Y; u, v = (X.ravel() - x) / k, (Y.ravel() - y) / k; sp = u.shape[0]
        # (the eye at a distance 1/persp; each ray goes through (u, v) of the middle plane)
        D = 1 / persp; O = np.array([0, 0, D]); d = np.stack([u, v, np.full(sp, -D)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); Oh = O @ R + c; dh = (d @ R).astype(np.float32)
        t = np.full(sp, D - far, np.float32); vivo = np.arange(sp); H = np.zeros(sp, bool)
        for i in range(70):
            P = Oh + dh[vivo] * t[vivo, None]; q = self.le(P); fora = (np.abs(P - self.o - np.array(self.D.shape) * self.h / 2) > np.array(self.D.shape) * self.h / 2).any(1)
            q = np.where(fora, np.maximum(q, .6), q); t[vivo] += np.maximum(q, .004) * .95; bate = q < .012; H[vivo[bate & ~fora]] = True; vivo = vivo[~bate & (t[vivo] < D + far)]
            if not len(vivo): break
        I = np.nonzero(H)[0]; P = Oh + dh[I] * t[I, None]; e = .16; G = nd.gaussian_filter(self.D, .9)
        g = np.stack([self.le(P + np.eye(3)[a] * e, G) - self.le(P - np.eye(3)[a] * e, G) for a in range(3)], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
        # how much flesh the light goes through: along the eye's ray, and towards the lamp
        gr = np.zeros(len(I), np.float32); [gr.__iadd__((self.le(P + dh[I] * s) < 0) * .22) for s in np.arange(.15, 5.5, .22)]; lh = norm(luz) @ R; gl = np.zeros(len(I), np.float32)
        [gl.__iadd__((self.le(P - g * .10 + lh * s) < 0) * .3) for s in np.arange(.2, 9, .3)]
        ab_ = np.ones(len(I), np.float32); [ab_.__isub__(np.clip(s - self.le(P + g * s), 0, s) / s * w) for s, w in ((.35, .25), (.9, .30), (2.0, .30))]; som = np.zeros(len(I), np.float32)
        for s in np.arange(.4, 9, .4): som = np.maximum(som, np.clip(1 - (self.le(P + g * .15 + lh * s) + .05) / (.10 + s * .10), 0, 1))
        im = lambda a, z0=0.: (lambda M: (M.__setitem__(I, a), M.reshape(X.shape + a.shape[1:]))[1])(np.full((sp,) + a.shape[1:], z0, np.float32)); n = g @ R.T
        return dict(m=im(np.ones(len(I), np.float32)), P=im(P.astype(np.float32)), n=im(n.astype(np.float32)), g=im(g.astype(np.float32)),
            z=im(((P - c) @ R.T)[:, 2].astype(np.float32) * k, -9.), fino=im(gr), luz=im(gl), ab=im(np.clip(ab_, 0, 1)), som=im(som))


PINCA = dict(flex=dict(i=((46, 46, 22), 2), m=((34, 30, 14), 2), a=((14, 24, 12), -4), n=((-10, 20, 10), -14)),
    polegar=((2.5, 2.4, -1.0), (4.7, 5.9, -2.9), (4.9, 8.4, -5.2), (3.7, 9.9, -7.5)))   # (the pinch of a jeweller: the other fingers open like a fan)


# ------------------------------ the pictures ------------------------------
LUZ_DE_FORA = [((-.50, .75, .55), '#ffe6bd', 2.1), ((.65, -.25, .45), AMBAR, 1.1),
    ((-.1, -.7, .15), LAMBAR, .8)]   # (the lamp of the room at the left, the amber of the farm behind and under)


def mao_aberta(k=1.):
    """The sign of the god as an ant would strike it: an open hand. (Outlines, about 1 high.)"""
    D = ((-.25, .17, 2.24, .36, .098), (-.14, .33, 1.86, .47, .108), (.02, .36, 1.54, .50, .112), (.18, .30, 1.22, .44, .102), (.25, .00, .52, .38, .118))
    return [mo.via(cv([(-.24, -.34), (-.30, .02), (-.29, .22), (-.10, .34), (.10, .35), (.27, .27), (.27, .02), (.16, -.34)], 8) * k,
        True)] + [mo.fita(np.array([(x, y - .10), (x + cos(a) * L * .55, y + sin(a) * L * .55), (x + cos(a + .05) * L, y + sin(a + .05) * L)]) * k,
        [w * k * 1.1, w * k * 1.1, w * k * .92]) for x, y, a, L, w in D]


def moeda(V, x, y, r, achata=1., g=0., z=.05, luz=(-.5, .6)):
    """A coin of gold, struck with the hand; achata: how much it is turned from the eye (its width, 0…1)."""
    n = 640; s = skia.Surface(n, n); c = s.getCanvas(); c.clear(skia.ColorBLACK); c.translate(n / 2, n / 2); c.scale(n / 2.2, -n / 2.2); T = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
    for f in mao_aberta(.92): c.drawPath(f, T)
    for i in range(44): a = 2 * pi * i / 44; c.drawCircle(cos(a) * .80, sin(a) * .80, .026, T)
    E = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255; E = nd.gaussian_filter(E, 5) * .6 + nd.gaussian_filter(E, 1.6) * .4
    cg, sg = cos(g), sin(g); R_ = r * 1.02; esp = r * .16 * sqrt_(1 - achata ** 2); q = V._jan(x, y, r * 1.25); X, Y = V.X[q] - x, V.Y[q] - y; u, v = (X * cg + Y * sg), (-X * sg + Y * cg)
    corpo = passo(1.006, .990, np.hypot((np.abs(u + esp / 2) - esp / 2 * 0) / (r * achata + 1e-6), v / r))
    corpo2 = np.maximum.reduce([passo(1.006, .990, np.hypot((u + esp * i / 6) / (r * achata), v / r)) for i in range(7)])
    a, b = u / (r * achata), v / r; d = np.hypot(a, b); h = nd.map_coordinates(E, [(1.1 - b) / 2.2 * n, (a + 1.1) / 2.2 * n], order=1)
    h = h * .055 + passo(.86, .90, d) * .06 * passo(1.0, .965, d); h = h * r; f = passo(1.004, .992, d); gy, gx = np.gradient(nd.gaussian_filter(h, .7), 1 / V.px)
    N = np.stack([-gx + a * .20 - .03, gy + b * .20 + .10], -1)
    L = np.clip(.95 + (N[..., 0] * luz[0] + N[..., 1] * luz[1]) * 1.0 + .22 * (b * .8 - a * .5), .14, 1.45); L *= 1 - .50 * passo(.004 * r, 0, h) * passo(.84, .5, d)
    cor = cl('#f6b03a') * L[..., None]
    ris = (.45 + .35 * np.cos(np.arctan2(b, a) * 90)) * (.6 + .5 * b); cb = cl('#c98a34') * ris[..., None]; m = np.maximum(corpo2, f)[..., None]; fim = np.where(f[..., None] > .5, cor, cb)
    V.c[q] += (fim - V.c[q]) * m; V.g[q] = V.g[q] * (1 - m) + m * f[..., None] * ((1.5 - L) * (.10 + .10 * np.clip(a * .7 - b * .7 + .3, 0, 1)))[..., None] * cl('#ff8418')
    V.n[q] += (N * 1.4 - V.n[q]) * m; V.z[q] += (z + h - V.z[q]) * m[..., 0]; V.m[q] = np.maximum(V.m[q], m[..., 0] > .5); V.r[q] += (.30 - V.r[q]) * m[..., 0]; return corpo


def sqrt_(x): return max(x, 0) ** .5
def _jan(self, x, y, r):
    return (slice(max(0, int(self.ny - (y + r) * self.px)), max(1, min(self.ny, int(self.ny - (y - r) * self.px)))),
        slice(max(0, int((x - r) * self.px)), max(1, min(self.nx, int((x + r) * self.px)))))
Vidro._jan = _jan


def folha_viva(V, P, larg, z=.04, verde=('#3d7a1c', '#9fd038'), luz=1., veios_=8, rasgo=None):
    """A leaf with the light coming through it: P its spine (points), larg its widths; veios_=0: a petal."""
    S = mo.curva(np.asarray(P, float), 12); n = len(S); t = np.linspace(0, 1, n); W = np.interp(t, np.linspace(0, 1, len(larg)), larg); T = np.gradient(S, axis=0)
    T /= np.hypot(*T.T)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); se = 1 + (.05 if veios_ else .012) * np.sin(np.arange(n) * (2.1 if veios_ else .7))
    A, B = S + N * (W * se)[:, None], S - N * (W * se)[:, None]; f = mo.via(np.concatenate([A, B[::-1]]), True)
    if rasgo: f = skia.Op(f, mo.via(rasgo, True), skia.PathOp.kDifference_PathOp)
    ner = [S] + [np.array([S[i], S[i] + N[i] * s * W[i] * .55 + T[i] * W[i] * .42, S[i] + N[i] * s * W[i] * .97 + T[i] * W[i] * .75]) for i in np.linspace(n * .06, n * .86,
        veios_).astype(int) for s in (-1, 1)]
    ve = V.masc(*[mo.fita(q, [.0042, .0022] if i == 0 else [.0026, .0010]) for i, q in enumerate(ner)]); ve2 = V.borra(ve, .004); ve = ve if veios_ else ve * .15
    h = -V.borra(ve, .0025) * .0040 + V.ruido(.012, 77, 2) * .0008
    r = placa(V, f, verde[0], z, (-.5, .6), .003, 1.1, .05, .45, bossa=None); m = V.masc(f); q = np.clip(.55 + V.ruido(.10, 78, 3) * .5 + ve2 * .5, 0, 1.3)
    V.poe(m, (cl(verde[0]) + (cl(verde[1]) - cl(verde[0])) * q[..., None]) * luz); V.poe(m * ve, cl(mix(verde[1], '#fff3b0', .55)) * luz, .75)
    e = np.clip(V.borra(m, .003) * 2 - 1, 0, 1); V.vezes(1 - m * (1 - e) * .45); gy, gx = np.gradient(h, 1 / V.px); V.n += (np.stack([-gx, gy], -1) * 1.5 - V.n) * m[..., None]; return m


def fila_longe(V, C, P0, P1, n, k, M, carga=None, seed=1, vira=False):
    """A file of small ants a long way back, each with her load."""
    r = np.random.default_rng(seed); P0, P1 = np.array(P0), np.array(P1); a = atan2(*(P1 - P0)[::-1]); o = []
    for i in range(n):
        p = P0 + (P1 - P0) * ((i + r.uniform(.2, .8)) / n)
        q = Posto(p[0], p[1], k * r.uniform(.92, 1.08), gira((pi - .25) if vira else .25, 0, a - (pi if vira and abs(a) > 1.6 else 0)), persp=.2)
        formiga(C, q, M, cab=(0, .1, 0), passo_=r.uniform(0, 6), dentes=0); o.append(q)
    return o


def operarias():
    V = Vidro(11); terra(V, [(1, '#38200f'), (.80, '#57331a'), (.66, '#6e4320'), (.235, '#452612'), (.10, '#24140a')], 5, pedras=80)
    longe = V.masc(veia([(-.1, .755), (.18, .735), (.42, .775), (.62, .755), (.9, .80)], [.075, .085, .078, .09, .08]), veia([(.60, .75), (.66, .68), (.70, .60)], [.05, .06, .07]),
        veia([(-.1, .085), (.12, .070), (.30, .095), (.52, .060), (.9, .075)], [.06, .07, .062, .068, .06]), veia([(.30, .10), (.27, .16), (.22, .22)], [.03, .04, .06]))
    cava(V, longe, '#d9791e', AMBAR, .62, .03, .006, .03); m = V.masc(veia([(-.15, .24), (.10, .300), (.32, .385), (.55, .465), (.95, .60)], [.40, .44, .50, .50, .46], 20))
    cava(V, m, '#f08a18', '#ffe08a', 1.18, .07, .015, .06, .50 + .80 * V.sopro(.44, .50, .34, .28), funda=.060)
    # someone, watching them go by: his eye is what is behind the tunnel, and the roof and the floor of it are the lids
    e = iris_longe(V, .405, .415, .285, .40, 6, .10, '#ffc258', '#b85a14', '#b4c6cc'); e = e + (cl('#6a3010') - e) * passo(.55, .35, np.hypot(V.X - .405, V.Y - .415) / .285)[..., None]
    so = np.clip(V.borra(m, .030) * 2.0 - 1.0, 0, 1); V.poe(m * (.25 + .60 * so), e * (.30 + .72 * so)[..., None]); poeira(V, m, 40)
    # the file far off, in the tunnel above and in the one below
    C = Corpo(V); M = pele(C, brilho=.6); fila_longe(V, C, (.17, .722), (.66, .742), 6, .085, M, seed=4); fila_longe(V, C, (.05, .062), (.80, .058), 6, .080, M, seed=9, vira=True)
    C.pinta(LUZ_DE_FORA, ambiente()); r = np.random.default_rng(3)
    for i, x in enumerate((.20, .285, .372, .452, .54, .615)):
        y = .753 + .006 * sin(x * 9); [folha_viva_mini(V, x, y, r), semente(V, x, y + .004, .012, .3), folha_viva_mini(V, x, y, r)][i % 3]
    for x in (.12, .27, .38, .52, .66): semente(V, x, .088, .010, r.uniform(-.5, .5), '#e8cf8a')
    # who goes before: her back, and the leaf she carries like a sail
    C = Corpo(V); M = pele(C, '#1f0d08', '#2c1209', '#3e1a0c'); formiga(C, Posto(.822, .552, .35, gira(.30, .05, .33), .0, .3), M, passo_=2.2); C.pinta(LUZ_DE_FORA, ambiente(), sombra=.08)
    pelos(V, C, 90)
    folha_viva(V, [(.742, .570), (.712, .635), (.664, .705), (.618, .778)], [.014, .064, .076, .050, .004], .06, luz=1.05)
    # who comes after: only her head and her haste, a grain of wheat in her jaws
    C = Corpo(V); M = pele(C, '#241009', '#30150a'); formiga(C, Posto(-.085, .165, .46, gira(.35, .05, .28), .0, .3), M, cab=(.25, .10, 0), passo_=4.0, boca=.5)
    C.pinta(LUZ_DE_FORA, ambiente(), sombra=.08); pelos(V, C, 90); semente(V, .165, .218, .046, .55, '#e9c46a')
    # the one of the picture: the coin of the god over her back, as big as she is
    C = Corpo(V); M = pele(C); P = Posto(.345, .365, .64, gira(.42, .10, .25), .08, .35)
    pt = {('t', 1): [(-.02, .015, .045), (-.03, .03, .10), (-.09, .20, .16), (-.02, .33, .06), (.03, .385, .0)], ('f', 1): [(.17, .03, .045), (.19, 0, .09), (.28, .07, .22), (.33, -.13, .27), (.38, -.26, .29)]}
    formiga(C, P, M, cab=(.15, .42, -.08), patas=pt, passo_=.4, boca=.62, antena=[[(.040, .185, .115), (.17, .215, .19), (.29, .10, .22)], [(.070, .19, .10), (.24, .20, .13), (.36, .10, .16)]],
        olho=1.15)
    V.vezes(1 - V.sombra_chao(C, (.012, -.020), .014) * .42); V.vezes(1 - .45 * np.exp(-((np.hypot(V.X - .362, V.Y - .606) - .150) / .016) ** 2) * m); moeda(V, .352, .610, .152, .93, .16, .06)
    V.vezes(1 - np.clip(V.borra((C.mat >= 0).astype(np.float32), .009) * 1.6, 0, 1) * .55 * (np.hypot(V.X - .352, V.Y - .610) < .152)); q = C.pinta(LUZ_DE_FORA + [((0, 1, .30), '#ffbe3a', 1.1)], ambiente(), sombra=.10, fria=((.86, .50), 1.0))
    V.c[q] += (np.clip(C.n[..., 1][q], 0, 1) * np.exp(-((V.X[q] - .35) / .12) ** 2) * .16)[:, None] * cl('#ffb52e'); pelos(V, C, 260)
    pano(V, ((.10, .10, .9), (.36, .035, .6)), k=.075, dedo=(.095, .505, .060, -.35), k_dedo=.15, seed=12); return V.pronto(1.0)


def sombra_chao(self, C, d, r):
    """The soft shade a body leaves on what is behind it."""
    m = (C.mat >= 0).astype(np.float32); return self.borra(desloca(m, int(d[0] * self.px), int(-d[1] * self.px)), r)
Vidro.sombra_chao = sombra_chao


def semente(V, x, y, r, g, cor='#e3b75a'):
    """A grain of wheat, its furrow along it."""
    C = Corpo(V); m = C.materia(cor, .5, .35, .35, LAMBAR)
    C.elip(Posto(x, y, 1, gira(0, 0, g), .08, 0), (0, 0, 0), (r, r * .52, r * .52), m, bossa=lambda a, b, c: -np.exp(-((b + .05) / .10) ** 2) * r * .10 * (np.abs(a) < .85))
    C.pinta(LUZ_DE_FORA, ambiente(forca=.9))


def folha_viva_mini(V, x, y, r):
    g = r.uniform(.9, 1.6); d = np.array([cos(g), sin(g)]) * .034
    folha_viva(V, [(x, y), (x + d[0] * .5 - .003, y + d[1] * .5), (x + d[0], y + d[1])], [.002, .012, .013, .001], .03, luz=.8, veios_=3)


def soldado():
    V = Vidro(21, cor='#1a0a07'); L = .35 + .9 * V.sopro(.40, .42, .50)
    terra(V, [(1, '#5a2415'), (.72, '#8a3a1e'), (.50, '#6e2c18'), (.26, '#4a1c10'), (.12, '#2a100a')], 8, pedras=60, luz=L)
    t = [veia([(.40, .46), (.22, .60), (.05, .66), (-.1, .64)], [.30, .15, .12, .13]), veia([(.40, .46), (.42, .68), (.34, .80), (.36, 1.)], [.30, .15, .11, .12]),
        veia([(.40, .46), (.60, .62), (.70, .71), (.95, .74)], [.30, .15, .11, .12]), veia([(.40, .42), (.62, .36), (.75, .40), (.95, .36)], [.30, .13, .10, .11]),
        veia([(.40, .42), (.16, .34), (.05, .38), (-.1, .33)], [.30, .13, .10, .11])]
    m = V.masc(*t, bola(.40, .44, .265, .275, n=60)); cava(V, m, '#f0701c', '#ffc65a', 1.0, .09, .017, .07, .34 + .85 * V.sopro(.40, .44, .32), funda=.055)
    C = Corpo(V); M = pele(C, luz='#ff7a2a', brilho=.5); fila_longe(V, C, (.04, .625), (.19, .575), 2, .060, M, seed=2)
    fila_longe(V, C, (.60, .600), (.72, .690), 2, .055, M, seed=5, vira=True); C.pinta(LUZ_DE_FORA, ambiente('#ff8a30'))
    # she: seen from the front and from a little under, the great head first
    lz = [((-.45, .70, .60), '#ffe0b8', 2.3), ((.70, -.10, .35), '#ff7a2a', 1.5), ((0, -.8, .3), '#ff9a3a', .9)]; C = Corpo(V)
    M = pele(C, '#2b0f09', '#3a130a', '#4e1c0d', '#ff7a2a', '#c05a20'); P = Posto(.392, .330, .74, gira(1.36, .06, 0), .10, .55); kc = 1.34
    pt = {('f', -1): [(.17, .03, -.045), (.19, .0, -.10), (.26, .16, -.25), (.35, .02, -.35), (.35, .10, -.345)],
        ('f', 1): [(.17, .03, .045), (.19, 0, .10), (.25, .19, .29), (.34, -.12, .40), (.40, -.29, .43)],
        ('m', 1): [(.07, .02, .045), (.07, 0, .10), (.12, .24, .36), (.14, -.02, .56), (.15, -.20, .64)],
        ('m', -1): [(.07, .02, -.045), (.07, 0, -.10), (.10, .24, -.34), (.12, -.10, -.54), (.15, -.30, -.58)]}
    pt[('m', -1)] = [(.07, .02, -.045), (.07, 0, -.10), (.13, .22, -.30), (.20, .04, -.40), (.250, .012, -.387)]
    H, G = formiga(C, P, M, (0, .10, -1.00), kc, (.40, .185, 0), pt, (-.1, 0), .9, None, boca=(.62, .30), mand=1.40, dentes=6, larga=1.14, olho=1.10, cenho=1., cova=(.086, .040, .030),
        antena=[[(.078, .105, .185), (-.05, .150, .245), (-.22, .110, .262)], [(.074, .105, .175), (.175, .165, .225), (.285, .160, .175)]])
    pique(C, P, (.250, .010, -.392), (0, 1, -.03), .37, .40); elmo(C, H, kc); V.vezes(1 - V.sombra_chao(C, (.014, -.026), .018) * .5)
    C.pinta(lz, ambiente('#ff8428', (.15, -.45), 2.2), sombra=.10, fria=((.80, .60), 1.0)); pelos(V, C, 260, .010, '#ffb868')
    # and what she means to bite first: a finger, on our side of the glass
    pano(V, ((.02, .13, 1.), (.42, .03, .6)), k=.075, riscos=9, seed=22); dedo_nosso(V, .632, .150, .078, 2.45); return V.pronto(1.0)


def pique(C, P, m, d=(0, 1, .06), alto=.46, baixo=.50):
    """Her pike: a pin that someone lost, with its head of red glass; and the claw that is closed round it."""
    a = C.materia('#1c242e', 1.5, .13, .0, FRIO, rima=2.2); v = C.materia('#a8101a', 2.4, .08, .7, '#ff5a3a'); g = C.materia('#5a2412', .8, .28, .55, '#ff7a2a'); m = np.array(m); d = norm(d)
    C.tubo(P, [m - d * baixo, m + d * alto], [.0062, .0115], a); C.elip(P, m + d * (alto + .030), (.040, .040, .040), v)
    e = norm(np.cross(d, (0, 0, 1.))); w = np.cross(d, e); t = np.linspace(-.5, 5.4, 17)
    C.tubo(P, m + (e * np.cos(t)[:, None] + w * np.sin(t)[:, None]) * .017 + d * (t * .0065)[:, None], [.0095, .0085, .0040], g)


def elmo(C, H, k):
    """The helmet: the cup of an acorn, its scales, its edge as it was torn from the acorn, and across it a crest of red bristles (someone's brush lost a tuft)."""
    cu = C.materia('#8f5a2c', .30, .50, .10, '#ff9a4a'); be = [C.materia(c, .3, .5, .15, '#ff9a4a') for c in ('#5e3a1c', '#40240f', '#74502a')]
    ve = [C.materia(c, .35, .40, .55, '#ff5a2a', rima=.35) for c in ('#b41e16', '#e03a22', '#8a120e')]; ra = C.materia('#3a0a0a', .2, .5, .2, '#ff5a2a', rima=.2); r = np.random.default_rng(4)
    def escama(a, b, c):
        t = np.arctan2(c, a) * 30 / (2 * pi); f = np.arcsin(np.clip(b, -1, 1)) / (pi / 2) * 10.; i = np.floor(f); u = (t + .5 * (i % 2)) % 1 - .5; v = f - i
        return (np.clip(1 - v, 0, 1) * (1 - (2 * u) ** 2 * .85)) * .0082 * (.8 + .3 * np.sin(i * 7 + np.floor(t + .5 * (i % 2)) * 5)) - .055 * passo(-.02, -.16, b)
    o = np.array([-.082, .012, 0]) * k; E = H.em(o, gira(0, 0, 1.16)); C.elip(E, (0, 0, 0), np.array([.150, .125, .158]) * k, cu, bossa=escama)
    a = np.linspace(0, 2 * pi, 60); C.tubo(E, np.stack([np.cos(a) * .150, .004 + r.normal(0, .0018, 60), np.sin(a) * .158], 1) * k, (.0105 + .0030 * np.sin(np.arange(60) * 2.3)) * k, be[1])
    for a in np.linspace(0, 2 * pi, 420)[:-1] + r.normal(0, .010, 419):   # (the torn edge: splinters of husk, no two as long)
        q, l = r.uniform(.96, 1.04), r.uniform(.010, .034); e = np.array([cos(a) * .152 * q, .006, sin(a) * .160 * q]); d = np.array([cos(a) * .10 + r.normal(0, .15), -1, sin(a) * .10 + r.normal(0, .15)])
        C.tubo(E, [e * k, (e + d * l * .5) * k, (e + d * l) * k], np.array([.0040, .0032, .0006]) * k, be[r.integers(3)])
    for i in range(400):
        t = r.uniform(-1.14, 1.14); fx = r.normal(0, .085); d = norm([fx, cos(t), sin(t)]); b = d * [.12, .118, .150] * k; L = (.118 + .040 * cos(t)) * k * r.uniform(.84, 1.06); m_ = ve[r.choice(3, p=(.45, .35, .20))]
        v = np.array([r.normal(0, .012), r.normal(0, .006), r.normal(0, .010) + (.030 * r.choice((-1, 1)) if r.random() < .06 else 0)]) * k; w = r.uniform(.0021, .0034) * k
        C.tubo(E, [b, b + d * L * .22], w * 1.1, ra); C.tubo(E, [b + d * L * .20, b + d * L * .60 + v * .35, b + d * L + v], [w, w, w * .30], m_, 3)


def dedo_nosso(V, x, y, r, g, cor='#c98a68', mole=.0045):
    """A finger on our side of the glass, too near to be sharp: its tip at (x, y), its nail to us, pointing along g."""
    c, s = cos(g), sin(g); w = .004 * np.sin(V.X * 40); dx, dy = V.X - x + w * 0, V.Y - y; u, v = -(dx * c + dy * s) / r, (-dx * s + dy * c) / r   # (u: from the tip back; v: across)
    lar = 1 + .10 * passo(1.2, 2.6, u) - .05 * np.exp(-((u - 1.9) / .5) ** 2) + .05 * passo(3., 5., u); d = np.where(u < 1.05, np.hypot((1.05 - u) / 1.05, v / lar), np.abs(v) / lar); m = passo(1.01, .99, d)
    h = np.sqrt(np.clip(1 - d * d, 0, 1)); un = (np.abs(v / .62) ** 3 + np.abs((u - .98) / .80) ** 3) ** (1 / 3); unha = passo(1.02, .96, un)
    h = h + .05 * unha - .05 * np.exp(-((un - 1.06) / .06) ** 2) * (u > .5) - .035 * np.exp(-((u - 2.75 + .10 * v * v) / .06) ** 2) - .030 * np.exp(-((u - 3.0 + .14 * v * v) / .06) ** 2) - .020 * np.exp(-((u - 2.5) / .05) ** 2)
    h = h * r; gy, gx = np.gradient(nd.gaussian_filter(h, 2), 1 / V.px); n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); lz = lambda a: np.clip(n @ norm(a), 0, 1)[..., None]
    b = cl(cor) * (1 + V.ruido(.03, 63, 3) * .10)[..., None]; b = b + (cl('#e8b0a0') - b) * (unha * .55)[..., None]; b = b + (cl('#c05a44') - b) * (np.exp(-((u - 2.8) / .5) ** 2) * .25 + passo(.35, .0, u) * .30)[..., None]
    b = b + (cl('#f6dccb') - b) * (unha * np.exp(-(((u - 1.62) / .20) ** 2 + (v / .42) ** 2)) * .6 + unha * passo(.36, .24, u) * .6)[..., None]
    k = b * (lz((-.45, .65, .6)) * cl('#ffe2c0') * 1.25 + lz((.7, .2, .4)) * cl('#9cc4ea') * .55 + cl('#5a2a1a') * .5) + (np.clip(n @ norm((-.25, .40, .9)), 0, 1) ** 30 * unha * .35)[..., None] * cl('#dff0ff')
    mm = V.borra(m, mole); K = np.stack([V.borra(k[..., i] * m, mole) for i in range(3)], -1) / np.maximum(mm, .02)[..., None]; so = V.borra(desloca(m, -10, 8), .022); V.vezes(1 - so * (1 - mm) * .60)
    V.g *= (1 - mm)[..., None]; V.poe(mm, K); V.n *= (1 - mm)[..., None]; V.z += (.075 + V.borra(h, .004) * .6 - V.z) * mm; V.r += (.6 - V.r) * mm; V.brilha(np.exp(-((d - 1.03) / .035) ** 2) * (1 - mm) * passo(5, 1, u), FRIO, .10)


def curvado(V, onde, x, y, k):
    """Someone at his window, a long way behind the glass: head and shoulders against the cold of the evening, bowing. onde: where he can be seen; k: how tall, metres."""
    p = lambda *q: cv([(x + a * k, y + b * k) for a, b in q], 9)
    j = V.masc(p((-.62, -.30), (-.66, .30), (-.52, .86), (.0, 1.02), (.55, .86), (.68, .30), (.64, -.30)), borrao=.034) * onde
    g = np.clip(1 + V.ruido(.10, 95, 3) * .25, .5, 1.5) * (.55 + .6 * V.sopro(x - .05 * k, y + .55 * k, .55 * k)); V.poe(j, cl('#9cc0d8') * g[..., None], .80)
    cz = V.masc([(x + .06 * k, y - .4 * k), (x + .10 * k, y - .4 * k), (x + .13 * k, y + 1.1 * k), (x + .09 * k, y + 1.1 * k)], [(x - .7 * k, y + .50 * k), (x + .7 * k, y + .58 * k), (x + .7 * k, y + .62 * k),
        (x - .7 * k, y + .54 * k)], borrao=.007); V.vezes(1 - cz * onde * .35)
    q = V.masc(p((-.30, .47), (-.335, .39), (-.415, .275), (-.355, .255), (-.365, .205), (-.335, .175), (-.345, .115), (-.255, .075), (-.165, .115), (-.10, .055), (-.20, -.02), (-.34, -.12), (-.42, -.45), (.62, -.45),
        (.55, -.02), (.40, .16), (.235, .285), (.205, .42), (.12, .555), (-.03, .615), (-.19, .575)), borrao=.0048) * onde
    V.poe(q, cl('#3b2030') * (.8 + .5 * V.sopro(x - .3 * k, y + .3 * k, .3 * k))[..., None], .93); V.brilha(np.clip(V.borra(q, .004) - q, 0, 1) * onde, FRIO, .10)


def petala(V, x, y, a, b, g, cor=('#6e0a24', '#e23a5c'), z=.012, luz=(-.5, .7)):
    """A petal lying in its own cup: half-lengths a and b, turn g; its lip stands up and takes the light, its veins run from the claw."""
    c, s = cos(g), sin(g); dx, dy = V.X - x, V.Y - y; u, v = (dx * c + dy * s) / a, (-dx * s + dy * c) / b; t = np.arctan2(v, u); lab = 1 - .10 * np.exp(-(np.abs(t) / .16) ** 2) + .035 * np.sin(t * 5 + x * 40) - .12 * np.exp(-((np.abs(t) - pi) / .5) ** 2)
    d = np.hypot(u, v) / lab; m = passo(1.012, .988, d); vei = np.cos(np.arctan2(v, u + 1.25) * 38 + V.ruido(.05, 7, 2) * 2) ** 6
    h = (.0105 * np.clip(d, 0, 1) ** 3 - .0045 * np.exp(-((d - 1) / .05) ** 2) + .0030 * np.sin(u * 3 + v * 2) - vei * .00045) * passo(1.1, 1., d); gy, gx = np.gradient(h, 1 / V.px); n = np.stack([-gx, gy], -1)
    L = np.clip(.62 + (n[..., 0] * luz[0] + n[..., 1] * luz[1]) * 1.5, .12, 1.8) * (1 - vei * .10); so = V.borra(desloca(m, 4, 9), .010) * (1 - m); V.vezes(1 - so * .55)
    V.poe(m, (cl(cor[0]) + (cl(cor[1]) - cl(cor[0])) * np.clip(.35 + .65 * d ** 2 - .25 * v, 0, 1)[..., None]) * L[..., None]); V.g *= (1 - m)[..., None]
    V.brilha(np.exp(-((d - .985) / .022) ** 2) * m * np.clip(.35 + v * .9 - u * .3, 0, 1), '#ffb0a0', .75); V.n += (n - V.n) * m[..., None]; V.z += (z + h - V.z) * m; V.r += (.45 - V.r) * m


def rainha():
    V = Vidro(31, cor='#170a10'); L = .20 + 1.0 * V.sopro(.40, .50, .46)
    terra(V, [(1, '#3a1826'), (.74, '#5a2430'), (.48, '#4a1c28'), (.24, '#38141e'), (.10, '#220e16')], 12, pedras=46, luz=L)
    sala = cv([(-.06, .18), (-.02, .42), (.06, .60), (.20, .735), (.38, .790), (.56, .765), (.70, .665), (.80, .50), (.87, .30), (.86, .12), (.55, .06), (.20, .07)], 10); S = V.masc(sala)
    cava(V, S, '#a83a22', '#ffb45e', .72, .10, .022, .08, .12 + 1.20 * V.sopro(.27, .60, .26, .25) + .25 * V.sopro(.5, .3, .4, .2), funda=.09)
    curvado(V, V.borra(S, .006) * S, .610, .475, .285); poeira(V, S, 50)
    # the lamps of the hall: rooms of eggs, no two alike, each egg a light; in two of them someone is on duty
    for x, y, r, n in ((.205, .818, .050, 4), (.350, .850, .034, 2), (.485, .846, .058, 7), (.625, .790, .040, 3), (.742, .690, .056, 6), (.028, .640, .036, 3)): camara_de_ovos(V, x, y, r, n)
    C = Corpo(V); M = pele(C, '#1a0a07', '#3a160c', '#4a1c0e'); formiga(C, Posto(.448, .855, .070, gira(.3, 0, -.25), .05, .2), M, passo_=1., dentes=0)
    formiga(C, Posto(.775, .690, .070, gira(pi - .3, 0, .2), .05, .2), M, passo_=2., dentes=0)
    lz = [((-.50, .72, .55), '#ffe8cc', 2.2), ((.5, .75, .15), '#ffb870', .9), ((.6, -.35, .4), '#e8703a', .9)]; am = ambiente('#f0a050', (.10, -.45), 1.9, .42); C.pinta(lz, am)
    # the glory of a queen: a dandelion someone blew on and that did not come apart
    dente_de_leao(V, .318, .570, .290, 150, .55)
    # the mound, and the petals of a rose laid for her
    C = Corpo(V); d = C.materia('#4a2420', .05, .9, .06, rima=0)
    C.elip(Posto(0, 0, 1, persp=0), (.47, .010, -.10), (.64, .172, .24), d, bossa=lambda a, b, c: .0016 * np.sin(a * 70 + 9 * np.sin(c * 6)) * np.cos(c * 30)); C.pinta(lz, am); V.z = np.minimum(V.z, .02)
    for x, y, a, b, g in ((.05, .152, .085, .036, .15), (.70, .150, .10, .040, -.15), (.44, .146, .095, .034, .05), (.205, .085, .115, .048, .12), (.52, .070, .120, .048, -.08), (.77, .060, .10, .044, .2),
        (.02, .030, .10, .040, -.1), (.36, .022, .105, .036, .06)): petala(V, x, y, a, b, g)
    # herself: turned to us, the great head lowered to one of her daughters, the belly behind her like the train of a dress, lit by what she carries in it
    C = Corpo(V); M = pele(C, '#2e110d', '#451309', '#4c1c10', '#ffb060', '#e08a42'); C.mats[M['queixo']]['cor'] = cl('#451809'); P = Posto(.478, .305, .545, gira(pi - .50, .04, -.10), .06, .55); kc = 1.60
    pt = {('f', -1): [(.17, .03, -.045), (.19, 0, -.09), (.27, .17, -.20), (.36, -.06, -.25), (.42, -.22, -.26)], ('m', -1): [(.07, .02, -.045), (.07, 0, -.10), (.09, .17, -.25), (.10, -.06, -.34), (.12, -.22, -.37)],
        ('t', -1): [(-.02, .02, -.045), (-.04, 0, -.10), (-.10, .16, -.26), (-.13, -.06, -.33), (-.13, -.21, -.35)]}
    H, G = formiga(C, P, M, (-.26, -.30, -.20), kc, (.430, .235, 0), pt, (.16, .10), 1.42, None, boca=.36, mand=1.06, dentes=6, olho=1.12,
        antena=[[(.12, .18, .09), (.31, .125, .11), (.375, -.06, .10)], [(.155, .180, .125), (.27, .270, .16), (.42, .235, .18)]])
    C.elip(P, (.17, .115, 0), (.150, .110, .100), M['peito']); C.elip(P, (.03, .115, 0), (.095, .085, .080), M['peito']); C.tubo(P, [(.24, .13, 0), (.36, .20, 0)], [.075, .070], M['peito'])
    gola(C, P, (.315, .180, 0), (1, .42), C.materia('#fff0d8', .5, .4, .9, '#ffe2b0', rima=.5)); coroa(C, H, kc, C.materia(FOLHA_OURO, 1.0, .22, .10, LAMBAR, None, 1, rima=.4))
    V.vezes(1 - V.sombra_chao(C, (.014, -.020), .020) * .5); mv = C.pinta(lz, am, sombra=.10, fria=((.80, .60), 1.05)); v = (C.mat == M['ventre']) & mv
    V.g[v] += (np.clip(C.n[..., 2], 0, 1)[v] ** 2.5 * (.35 + .65 * np.clip(-C.n[..., 1][v] + .4, 0, 1)))[:, None] * cl('#ff8a3a') * .13; ov = np.zeros_like(V.X)
    gx_, gy_ = np.where(v)[1].mean() / V.px, V.h - np.where(v)[0].mean() / V.px   # (the eggs she carries, seen through her as through a paper lantern)
    for i in range(13): a = i * 2.4; q = .036 * np.sqrt(i); ov = np.maximum(ov, V.masc(bola(gx_ + cos(a) * q * 1.15, gy_ + sin(a) * q * .8 - .01, .024, .016, a * .4, 20), borrao=.0045))
    V.brilha(ov * v, '#ffb45e', .46); V.brilha(V.borra(ov, .03) * v, '#ff8a3a', .24); pelos(V, C, 300, .008)
    # the daughter who asks, up on her hind legs; and two who pass, with an egg and a hurry
    C = Corpo(V); M = pele(C, '#1a0a07', '#3a160c', '#46190d')
    formiga(C, Posto(.088, .140, .290, gira(.45, .05, .55), .17, .3), M, cab=(.1, .2, .10), passo_=.8, boca=.3, antena=[[(.05, .16, .10), (.17, .22, .12), (.30, .20, .12)], [(.06, .17, .10), (.20, .25, .11), (.33, .24, .10)]])
    formiga(C, Posto(.600, .070, .195, gira(pi - .5, 0, -.03), .17, .3), M, cab=(0, 0, .25), passo_=3.4, boca=.5)
    V.vezes(1 - V.sombra_chao(C, (.004, -.010), .008) * .5); C.pinta(lz, am, sombra=.05); pelos(V, C, 120, .006); ovo(V, .488, .098, .021, .4)
    pano(V, ((.05, .09, .8), (.66, .04, .6)), k=.065, seed=33); return V.pronto(1.05)


def gola(C, P, o, eixo, mat, r0=.095, r1=.180, n=84):
    """A ruff for her neck: the parasols of a dandelion, laid round it."""
    e = norm((eixo[0], eixo[1], 0)); u = np.array([-e[1], e[0], 0]); w = np.array([0, 0, 1.]); g = np.random.default_rng(3)
    for i in range(n):
        a = 2 * pi * i / n; d = u * cos(a) + w * sin(a); L = r1 * g.uniform(.90, 1.05); s = e * (.022 if i % 2 else -.012); p = np.array(o) + d * r0 * .8; q = np.array(o) + d * L + s
        C.tubo(P, [p, p * .4 + q * .6 + s * .4, q], [.0050, .0034, .0022], mat)
        for b in (-.5, 0, .5): c = u * cos(a + b * .13) + w * sin(a + b * .13); C.tubo(P, [p * .35 + q * .65, np.array(o) + c * L * (1.04 + .05 * (b == 0)) + s], [.0022, .0010], mat)


def dente_de_leao(V, x, y, r, n=120, k=.5, cor='#ffe6b8', seed=8):
    """The clock of a dandelion with the light behind it: stalks from one heart, and on each a little parasol of threads."""
    g = np.random.default_rng(seed); haste, fio = ([], []), ([], [])
    for i in range(n):
        c = 1 - 2 * (i + .5) / n; a = i * 2.39996 + g.normal(0, .06); s = np.sqrt(1 - c * c); d = np.array([cos(a), sin(a)]); o = np.array([x, y]); L = r * g.uniform(.76, .84)
        j = int(c > 0)
        p = o + d * s * L; haste[j].append(np.array([o + d * s * r * .10, p])); b = a + g.normal(0, .10)
        for q in np.linspace(-1.05, 1.05, 11):   # (a parasol seen from the side at the rim, from above in the middle)
            e = np.array([cos(b + q), sin(b + q)]) * s + np.array([cos(b + q * 3), sin(b + q * 3)]) * (1 - s) * .8; fio[j].append(np.array([p, p + e * r * .19 * g.uniform(.85, 1.1)]))
    for j, f in ((0, .5), (1, 1.)):
        V.brilha(V.masc(*haste[j], traco=.0013, fecha=False), cor, k * .55 * f); V.brilha(V.masc(*fio[j], traco=.0008, fecha=False), cor, k * f)
    V.brilha(V.sopro(x, y, r * .75), cor, k * .16); V.brilha(np.exp(-((np.hypot(V.X - x, V.Y - y) / r - .92) / .12) ** 2), cor, k * .10)


def coroa(C, H, k, ouro_, alma=None, r=.070, folhas=9):
    """The crown on a head: a closed band with seed pearls set in it, thin leaves of beaten gold, a pearl on the tip of each, and a cap of wine-coloured velvet inside."""
    E = H.em(np.array([-.040, .098, 0]) * k, gira(0, 0, .10)); a = np.linspace(0, 2 * pi, 34); roda = lambda y, q: np.stack([np.cos(a) * r * q, 0 * a + y, np.sin(a) * r * q], 1) * k
    for y in np.arange(-.006, .030, .0045): C.tubo(E, roda(y, 1), .0040 * k, ouro_)
    for y, q, w in ((-.008, 1.03, .0058), (.032, 1.03, .0052)): C.tubo(E, roda(y, q), w * k, ouro_)
    perola = C.materia('#f4e2d0', 1.1, .14, .3, '#ffd8c0', rima=.8); veludo = C.materia('#5a0a1e', .25, .55, .35, '#ff4a5a', rima=.6)
    C.elip(E, np.array([0, .020, 0]) * k, np.array([r * .95, .046, r * .95]) * k, veludo)
    for t in np.linspace(0, 2 * pi, 27)[:-1]: C.elip(E, np.array([cos(t) * r * 1.04, .012, sin(t) * r * 1.04]) * k, np.array([.0066] * 3) * k, perola)
    for i in range(folhas):
        t = 2 * pi * i / folhas; h = .040 if i % 2 == 0 else .026; R = gira(t) @ gira(0, 0, -.20); o = np.array([cos(t), 0, sin(t)]) * r * 1.05 + [0, .034, 0]; vei = lambda a, b, c: .0010 * k * np.cos((c + .5 * b * np.sign(c)) * 9)
        for w, l in (((.0045, h, .0135), 0), ((.0040, h * .62, .0085), 1), ((.0040, h * .62, .0085), -1)):
            Q = R @ np.array([[1, 0, 0], [0, cos(l * .75), -sin(l * .75)], [0, sin(l * .75), cos(l * .75)]]); C.elip(E, (o + Q @ np.array([0, w[1] * .92, 0])) * k, np.array(w) * k, ouro_, Q, bossa=vei if not l else None)
        C.elip(E, (o + R @ np.array([0, h * 1.95, 0])) * k, np.array([.0062 if i % 2 == 0 else .0045] * 3) * k, perola)


def ovo(V, x, y, r, g, luz='#ffce8a', k=1.):
    """One egg, lying: skin like oiled paper, the light in it, the shadow of who sleeps inside."""
    C = Corpo(V); o = C.materia('#fff0d8', .6, .22, .45, luz, rima=.5); C.elip(Posto(x, y, 1, gira(0, 0, g), .13, 0), (0, 0, 0), (r, r * .62, r * .62), o)
    q = C.pinta([((-.4, .7, .5), '#fff2dc', .7)], ambiente(forca=.4, fria=1.2), costura=0).astype(np.float32); c, s = cos(g), sin(g); u, v = ((V.X - x) * c + (V.Y - y) * s) / r, (-(V.X - x) * s + (V.Y - y) * c) / r
    V.c[q > 0] = V.c[q > 0] * .50 + cl('#ffe2b4') * .40 * k; larva = np.exp(-(((v + .02 + .55 * u * u - .10) / .17) ** 2)) * passo(.62, .30, np.abs(u)); V.poe(larva * q, '#b85a2a', .55); return q


def camara_de_ovos(V, x, y, r, n, luz='#ffb45a', claro='#fff0d0', k=1.):
    """A small room full of eggs that shine like lamps: they lie as they were put, some on others."""
    g = np.random.default_rng(int(x * 1e4)); m = V.masc(cv([(x + cos(a) * r * g.uniform(.88, 1.18), y + sin(a) * r * .82 * g.uniform(.85, 1.12)) for a in np.linspace(0, 2 * pi, 9)[:-1]], 8))
    cava(V, m, '#c8641e', luz, .62 * k, .03, .007, .028); e = r * (.30 if n > 4 else .36); fila = max(2, int(np.ceil(n * .55))); q = np.zeros_like(V.X)
    for i in range(n - 1, -1, -1):
        j, li = i % fila, i // fila; w = min(fila, n - li * fila); a = (j + .5) / w * 2 - 1
        q = np.maximum(q, ovo(V, x + a * r * (.62 if li == 0 else .42) + g.normal(0, .06) * r, y - r * .42 + li * e * .95 + g.normal(0, .05) * r, e * g.uniform(.88, 1.12), g.normal(0, .35), k=k))
    V.brilha(V.borra(q, .010) * (1 - q * .7), luz, .45 * k); V.brilha(V.sopro(x, y, r * 2.0), luz, .10 * k)


PALACIO = (('nordico', .245, .185, 1.05), ('romano', .385, .205, 1.12), ('egipcio', .085, .175, 1.05), ('grego', .215, .150, .90), ('classico', .560, .165, 1.02),
    ('asteca', .650 - .005, .150, 1.05))   # (the palace of the six architectures: name, x, width, how tall)


def palacio(V, x0=0., y0=.575, k=1., noite=.25, tom='#5a3a4a', luz=(-.5, .6), kk=1.):
    for n, x, w, h in PALACIO:
        atras = n in ('nordico', 'romano')
        ergue(V, n, x0 + x * k, y0 + (.018 if atras else 0) * k, w * k, luz, kk * (.86 if atras else 1), noite + (.12 if atras else 0), .012 if atras else .022, tom=tom, h=w * h * k)


def iris_longe(V, x, y, R, pu=.40, seed=1, mole=.07, claro='#ffb84a', escuro='#8a3f10', branco='#a9c0d0'):
    """An eye far behind the glass, out of focus and immense: the threads of the iris, its dark ring, the pupil, the white of the eye, which is cold. → light"""
    r = np.random.default_rng(seed); d = np.hypot(V.X - x, V.Y - y) / R; a = np.arctan2(V.Y - y, V.X - x); f = np.zeros_like(d)
    for k in (9, 14, 17, 23, 29, 34, 41, 47): f += np.cos(k * a + r.uniform(0, 6) + 1.6 * np.sin(d * r.uniform(3, 7) + r.uniform(0, 6))) * r.uniform(.6, 1)
    c = cl(escuro) + (cl(claro) - cl(escuro)) * np.clip(.52 + f * .13 + .30 * passo(.95, .45, d), 0, 1.15)[..., None]
    c = c + (cl('#ffe0a0') - c) * (np.exp(-((d - pu - .13) / .09) ** 2) * .55)[..., None]
    c *= (1 - .80 * passo(.74, 1.0, d))[..., None]; c = c + (cl('#160a08') - c) * passo(pu + mole, pu - mole, d)[..., None]
    b = cl(branco) * (.95 - .45 * passo(1., 2.6, d))[..., None]; return (c + (b - c) * passo(1. - mole, 1. + mole, d)[..., None]).astype(np.float32)


def vira_se(T, V, y_t, y_v, onda=2.2):
    """What another sheet holds, hung head down in this one (its foot, y_t, at the height y_v), a little uneven, as clay keeps a shape. → (mask, light, slopes, depth)"""
    lin = np.clip(np.round(V.ny - .5 - (y_t + y_v - V.Y[:, 0]) * V.px).astype(int), 0, V.ny - 1); fora = (V.Y > y_v)
    w1, w2 = V.ruido(.030, 71, 2) * onda, V.ruido(.030, 72, 2) * onda; J, I = np.meshgrid(np.arange(V.ny), np.arange(V.nx), indexing='ij')
    q = lambda a: nd.map_coordinates(np.where(fora, 0, a[lin]), [J + w1, I + w2], order=1, mode='nearest').astype(np.float32)
    c = T.c + T.g; s = q((T.z > .004).astype(np.float32)); return passo(.35, .65, s), np.stack([q(c[..., i]) for i in range(3)], -1), np.stack([q(T.n[..., 0]), -q(T.n[..., 1])], -1), q(T.z)


def tunel():
    """The palace of six peoples at dusk, someone's eye rising behind it like a sun; and under it, cut in the clay, the same palace, head down,
    found by the lantern of an ant."""
    V = Vidro(41); h0 = .668; sx, sy = .651, .292                      # (the lawn's height; where the lantern is)
    # someone, at the end of the garden: the iris a sun that is half risen, the white of the eye the evening, the lid the night
    V.c = iris_longe(V, .385, .800, .175, .37, 4); X, Y = V.X, V.Y
    V.c *= (1 - .72 * passo(.12, .44, np.abs(X - .385)) - .25 * passo(.80, .70, Y))[..., None] * (1 - .30 * np.clip(V.ruido(.22, 3, 3, .5, 3.), 0, 1))[..., None]
    P = [(-.12, .690), (.02, .765), (.18, .845), (.385, .880), (.59, .848), (.74, .775), (.92, .690)]; l = mo.curva(P, 20); yl = np.interp(X[0], l[:, 0], l[:, 1])[None]
    p = passo(yl - .004, yl + .010, Y); V.poe(p, cl('#4a2432') * (.50 + .8 * passo(.0, .10, Y - yl))[..., None], 1); V.poe(np.exp(-((Y - yl - .034) / .010) ** 2) * p, '#170b10', .65)
    V.vezes(1 - .5 * np.exp(-np.clip(yl - Y, 0, 1) / .030) * (Y < yl)); r = np.random.default_rng(12); f = []
    for t in np.linspace(.10, .90, 46):
        q = l[int(t * (len(l) - 1))]; g = pi / 2 + (.5 - t) * 1.9 + r.normal(0, .06); L = r.uniform(.045, .065)
        f.append(mo.fita(ab([q, q + np.array([cos(g + .3 * (t - .5)), sin(g) * .6]) * L * .5, q + np.array([cos(g), sin(g)]) * L], 6), [.0050, .0036, .0006]))
    V.poe(V.masc(*f, borrao=.0020), '#0c0507', .95)
    # the earth
    G = Vidro(42); luz = .30 + .95 * G.sopro(sx - .10, sy + .05, .46, .40)
    terra(G, [(1, '#6a4a26'), (.655, '#8a5a2c'), (.585, '#7a4320'), (.46, '#9a6632'), (.33, '#6a3a1e'), (.16, '#4a2812'), (.07, '#2c180c')], 15, .016, pedras=80, luz=luz)
    chao = h0 + .006 * np.sin(X * 15 + 1) + V.ruido(.05, 9, 3) * .005; m = passo(chao + .0016, chao - .0016, Y)
    for a in ('c', 'n'): A, B = getattr(V, a), getattr(G, a); A += (B - A) * m[..., None]
    V.g *= (1 - m)[..., None]; V.z = G.z * m - .02 * (1 - m); V.r[:] = .85; V.vezes(1 - m * np.exp(-np.clip(chao - Y, 0, 1) / .008) * .45); grama(V, h0 + .002, 260)
    # the great way: it falls from the lawn at the right, runs under the palace and goes out at our left, by the foot
    boca = cv([(.672, .69), (.655, .625), (.600, .592), (.40, .598), (.20, .592), (.075, .560), (.020, .470), (-.02, .33), (-.09, .20), (-.09, -.05), (.10, .035), (.33, .078),
        (.56, .105), (.715, .185), (.775, .33), (.792, .48), (.772, .60), (.758, .69)], 12)
    foco = .10 + .92 * V.sopro(sx - .03, sy + .01, .22, .20) + .46 * V.sopro(.36, .40, .34, .20); T = V.masc(boca)
    cava(V, T, '#ee8a1c', '#ffcf72', 1.10, .09, .018, .05, foco, funda=.055, chao=.9)
    for x, y, a, b, k in ((.070, .365, .040, .060, .7), (.735, .415, .030, .045, .6)):   # (other ways that leave it, darker as they go)
        q = V.masc(bola(x, y, a, b, n=40), borrao=.002) * T; V.vezes(1 - q * (.55 + .35 * V.sopro(x + a * .3, y + b * .2, a * .8, b * .8))); V.poe(np.clip(q - desloca(q, 5, -4), 0, 1), '#ffd98a', .55)
    # the evening that comes down the shaft, cold
    fr = V.masc([(.670, .72), (.762, .72), (.775, .40), (.60, .36)], borrao=.018) * T * passo(.34, .62, Y); V.poe(fr, '#6f9cbc', .62 * passo(.36, .60, Y)); V.brilha(fr * passo(.50, .68, Y), FRIO, .16)
    poeira(V, T, 70)
    # the palace that every palace has under it: cut in the clay of the roof, lit from below by a seed
    D = Vidro(43, cor='#000000'); D.c[:] = 0; palacio(D, .395 - .44 * .78, .10, .78, .70, '#a05a26', (.62, .55), 1.0); s, c, n, z = vira_se(D, V, .10, .592, 1.5)
    s = np.maximum(s, 0) * passo(.605, .598, Y); q = V.borra(s, .010); V.vezes(1 - np.clip(desloca(q, -10, -14) - s, 0, 1) * .40)
    d = np.hypot(X - sx, Y - sy); lu = .30 + 2.1 * np.exp(-(d / .23) ** 2) + .55 * np.exp(-(d / .42) ** 2)
    gr = np.clip(1 + V.ruido(.012, 81, 3, .6) * .28 + V.ruido(.05, 82, 3) * .25, .4, 1.6)
    V.poe(s, c * (lu * gr * (1 - .55 * passo(.52, .60, Y)))[..., None]); V.g *= (1 - s * .9)[..., None]; V.n += (n - V.n) * s[..., None]; V.z += (z * 1.2 + .012 - V.z) * s
    b = V.borra(s, .0022); gy, gx = np.gradient(b, 1 / V.px); vx, vy = (sx - X) / d, (sy - Y) / d; lab = np.clip(-gx * vx + gy * vy, 0, None) / 200
    V.brilha(np.clip(lab, 0, 1) * s * np.exp(-(d / .30) ** 2), '#ffdf94', 1.15); V.vezes(1 - .5 * np.clip(gx * vx - gy * vy, 0, None) / 200 * s)
    palacio(V, .395 - .44 * .52, h0 - .001, .52, .34, '#4a2c3e', kk=.80)
    # roots, and the small people on their errands
    C = Corpo(V); mr = C.materia('#7a4a26', .25, .5, .25, AMBAR)
    raiz(V, C, [(.06, .67, .01), (.045, .60, .02), (.075, .53, .03), (.050, .45, .035), (.075, .39, .03)], .0105, mr, 3, 6); raiz(V, C, [(.79, .64, .01), (.775, .55, .02), (.79, .47, .03)], .008, mr, 8, 5)
    C.pinta(LUZ_DE_FORA, ambiente()); C = Corpo(V); M = pele(C, brilho=.7)
    [formiga(C, Posto(x, y, k, gira(a, 0, r), .02, .2), M, passo_=i * 1.7, dentes=0) for i, (x, y, k, a, r) in enumerate(((.742, .215, .066, pi - .3, -.75),
        (.755, .365, .058, pi - .3, -1.25), (.760, .500, .048, pi - .3, -1.45), (.748, .610, .040, pi - .3, -1.5), (.600, h0 + .010, .034, .2, 0), (.655, h0 + .008, .034, .2, -.1)))]
    C.pinta(LUZ_DE_FORA, ambiente(), sombra=.03)
    for x, y in ((.768, .236), (.768, .392), (.768, .525)): semente(V, x, y, .008, .9, '#ffe0a0')
    # she who carries the light: the head thrown back, a seed that shines in her jaws, and what it finds
    lz = [((.85, .25, .35), '#ffd88a', 2.6), ((-.4, .8, .5), '#ffb860', .75), ((.2, -.8, .3), AMBAR, .7)]
    C = Corpo(V); M = pele(C, '#241009', '#381809', '#4a200e'); P = Posto(.290, .192, .50, gira(.38, .06, .10), .10, .45)
    formiga(C, P, M, cab=(.18, .30, .34), k_cab=1.12, pescoco=(.385, .135, 0), passo_=1.1, boca=.60, antena=[[(.09, .150, .135), (.25, .125, .21), (.38, .005, .23)], [(.07, .185, .10), (.22, .225, .14), (.36, .15, .17)]],
        olho=1.15, ventre=(-.06, .1))
    V.vezes(1 - V.sombra_chao(C, (-.030, -.016), .016) * .55); C.pinta(lz, ambiente('#ffb040', (.55, -.25), 2.6), sombra=.10, fria=((-.80, .62), 1.0)); pelos(V, C, 260)
    luzeiro(V, sx, sy, .050, 1.05)
    pano(V, ((.02, .10, .8), (.60, .03, .6)), k=.055, riscos=8, dedo=(.700, .070, .050, -.5), k_dedo=.13, seed=44); return V.pronto(1.0)


def luzeiro(V, x, y, r, g):
    """A seed that is a lantern: its shell of horn, ribbed, with the light inside."""
    V.brilha(V.sopro(x, y, r * 5.2), '#ffc860', .16); V.brilha(V.sopro(x, y, r * 2.2), '#ffe2a0', .42)
    C = Corpo(V); m = C.materia('#ffcf70', .8, .20, .8, '#fff0c0', rima=0)
    C.elip(Posto(x, y, 1, gira(0, 0, g), .14, 0), (0, 0, 0), (r, r * .60, r * .60), m, bossa=lambda a, b, c: -np.abs(np.sin(np.arctan2(c, b) * 4)) ** 10 * r * .035 * passo(1., .8, np.abs(a)))
    C.pinta([((-.4, .7, .5), '#fff6e0', .8)], ambiente(forca=.5), fria=None); q = C.mat >= 0; n = C.n[..., 2]
    V.c[q] = V.c[q] * .45 + (np.clip(n[q], 0, 1) ** 2.4)[:, None] * cl('#fff4cc') * .95 + ((1 - np.clip(n[q], 0, 1) ** 2) * .85)[:, None] * cl('#ff9a1e')
    a = np.arctan2(V.Y - y, V.X - x); d = np.hypot(V.X - x, V.Y - y); V.brilha(np.exp(-(d / (r * 4.5)) ** 2) * np.clip(np.cos(a * 5 + .4), 0, 1) ** 18 * (1 - q), '#ffe4a4', .20)


def grama(V, y0, n, k=1.):
    """The short grass of a lawn a palace could stand on."""
    r = np.random.default_rng(6)
    f = [[(x, y0 - .006), (x + r.normal(0, .003) * k, y0 + .008 * k), (x + r.normal(0, .008) * k, y0 + r.uniform(.010, .022) * k)] for x in r.uniform(0, V.w, n)]
    a, b = V.masc(*[mo.fita(q, [.0022 * k, .0016 * k, .0004]) for q in f[::2]]), V.masc(*[mo.fita(q, [.0022 * k, .0016 * k, .0004]) for q in f[1::2]]); V.poe(a, '#3f5a22')
    V.poe(b, '#7a9a35')


def pele_da_mao(M, q, V, k):
    """What the skin has of its own, at each point seen: (a height in metres, the nails, how much a place blushes)."""
    P, g = q['P'], q['g']; h = np.zeros(P.shape[:2], np.float32); unha = np.zeros_like(h); cora = np.zeros_like(h); on = q['m'] > 0
    for d, J in M.ossos.items():
        J = [np.asarray(j) for j in J]; pl = norm(np.cross(J[2] - J[1], J[1] - J[0]) + 1e-6); r = 1.35 if d == 'p' else 1.2
        for i in range(1, len(J) - 1):
            e = norm(norm(J[i + 1] - J[i]) + norm(J[i] - J[i - 1])); do = norm(np.cross(pl, e)); do = do if do @ (2 * J[i] - J[i - 1] - J[i + 1]) > 0 else -do; v = P - J[i]; a = v @ e
            perto = on & (np.linalg.norm(v, axis=-1) < r * 1.25); c = g @ do; lat = v @ pl
            dob = np.cos((a + .10 * np.cos(lat * 3)) * 2 * pi / .30) * np.exp(-(a / .42) ** 2) * passo(.15, .75, c) * .026
            vinco = -np.exp(-((a + .05) / .055) ** 2) * passo(.10, .55, -c) * .055 - np.exp(-((a - .16) / .045) ** 2) * passo(.10, .55, -c) * .030; h += np.where(perto, dob + vinco, 0)
            cora = np.maximum(cora, np.where(perto, np.exp(-(a / .8) ** 2) * .55, 0))
        c0, e, do, la, R = M.unhas[d]; v = P - c0; a, lat, c = v @ e, v @ la, g @ do; perto = np.linalg.norm(v, axis=-1) < R * 2.4
        f = (np.abs(lat / (R * .76)) ** 3.0 + np.abs((a + R * .74) / (R * .94)) ** 3.0) ** (1 / 3.0); m = passo(1.02, .94, f) * passo(.10, .30, c) * on; unha = np.maximum(unha, m * (1 + (a > R * .20)))
        h += (-np.exp(-((f - 1.05) / .06) ** 2) * passo(.05, .3, c) * .060) * on * perto; cora = np.maximum(cora, np.where(on, np.exp(-(np.linalg.norm(v, axis=-1) / 1.5) ** 2), 0))
    for d, (Mc, L, r) in DEDOS.items():
        x = P[..., 0] - Mc[0] * np.clip(P[..., 1] / Mc[1], .25, 1); h += np.exp(-(x / .20) ** 2) * passo(1.5, 4, P[..., 1]) * passo(9.4, 7.5, P[..., 1]) * passo(.45, .85, g[..., 2]) * .050
    return h * k, unha, cora


def acende_mao(V, M, q, k, sol=(1., .82, .52), base='#f3b98a', luz=(.3, .8, -.2), forca=1.):
    """The hand painted with light: the skin, and the sun that comes through the flesh where it is thin."""
    m = q['m']; h, unha, cora = pele_da_mao(M, q, V, k); n = q['n'].copy(); gy, gx = np.gradient(nd.gaussian_filter(h, .8), 1 / V.px); n += np.stack([-gx, gy, 0 * gx], -1) * 1.1
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    b = cl(base) + (cl('#e8705a') - cl(base)) * (cora * .42)[..., None]; b = b * (1 + V.ruido(.030, 91, 4, .6) * .10)[..., None]; ponta_ = np.clip(unha - 1, 0, 1); unha = np.clip(unha, 0, 1)
    b = b + (cl('#ffc4b0') - b) * (unha * .60)[..., None]; b = b + (cl('#fff0e0') - b) * (ponta_ * .75)[..., None]
    ab_, som, fi, gl = q['ab'], q['som'], q['fino'], q['luz']
    ch = norm((-.45, .35, .80)); d1 = np.clip((n @ ch + .25) / 1.25, 0, 1); d2 = np.clip((n @ norm(luz) + .35) / 1.35, 0, 1) * (1 - som * .85)
    T = np.exp(-gl[..., None] / np.array([2.6, 1.05, .55])); E = np.exp(-fi[..., None] / np.array([1.35, .62, .34])); s_ = np.array(sol); borda = (1 - np.clip(n[..., 2], 0, 1)) ** 2.2
    oc = 1 - (1 - ab_)[..., None] * np.array([.55, .80, .92])
    c = b * ((d1 * .62)[..., None] * np.array([1., .93, .86]) + (d2 * 1.25)[..., None] * s_ + .16) * oc + (E * np.array([1.5, .62, .20]) * .95 + T * np.array([1.25, .50,
        .18]) * .42) * s_ * (.45 + .55 * oc) + (borda * .35)[..., None] * s_ * (1 - som * .6)[..., None]
    H = norm(np.array(ch) + [0, 0, 1]); c += ((np.clip(n @ H, 0, 1) ** 40) * (.06 + unha * .55))[..., None]; a = m[..., None]; V.c += (c * forca - V.c) * a; V.g *= 1 - a
    V.n += (n[..., :2] * .8 - V.n) * a; V.z += (np.maximum(q['z'], -.2) * .5 + .12 - V.z) * m; V.r += (.55 - unha * .25 - V.r) * m
    return n


def raios(V, sol, tapa, claro, comp=.75, passos=34):
    """The light that comes past something: from the sun outward, kept back where the thing stands."""
    f = 4; A = (claro * (1 - tapa))[::f, ::f]; s = np.zeros_like(A); hh, ww = A.shape; J, I = np.meshgrid(np.arange(hh), np.arange(ww), indexing='ij')
    sx, sy = sol[0] * V.px / f, (V.h - sol[1]) * V.px / f; w = 0
    for i in range(passos): t = 1 - comp * i / passos; k = .965 ** i; s += k * nd.map_coordinates(A, [sy + (J - sy) * t, sx + (I - sx) * t], order=1, mode='nearest'); w += k
    return nd.zoom(s / w, (V.ny / hh, V.nx / ww), order=1).astype(np.float32)


def gente_miuda(V, lista, cor=('#3a2430', '#4e2c24', '#2c3450', '#5a4028', '#2f4038'), luz='#ffdf9a', borda=.8, dir_=(0, 1)):
    """Minute people: (x, y, height, gesture 0…1 how high the arms are, −1: kneeling). Robes, heads, arms; the light on whoever looks up."""
    grupos = {}
    for i, (x, y, h, b) in enumerate(lista):
        ajo = b < 0; H = h * (.62 if ajo else 1); w = h * (.20 if ajo else .145)
        f = [mo.via(cv([(x - w, y), (x - w * .72, y + H * .48), (x - w * .52, y + H * .78), (x + w * .52, y + H * .78), (x + w * .72, y + H * .48), (x + w, y)], 5), True),
            mo.via(bola(x, y + H * .78 + h * .10, h * .088, h * .10, n=14), True)]
        a = abs(b); s = [(-1, 1)] if not ajo else [(-1, 1)]
        for l in s[0]:
            c = np.array([x + l * w * .5, y + H * .72]); e = c + np.array([l * h * .13, h * (.02 + .10 * a)]); d = e + np.array([l * h * (.10 - .05 * a), h * (-.10 + .30 * a)])
            f.append(mo.fita(ab([c, e, d], 5), [h * .062, h * .050, h * .040]))
        grupos.setdefault(i % len(cor), []).extend(f)
    for i, f in grupos.items(): m = V.masc(*f); V.poe(m, cor[i]); V.g *= (1 - m)[..., None]; e = np.clip(m - desloca(m, -int(dir_[0] * 3), 2), 0, 1); V.poe(e, luz, borda)


def mao():
    V = Vidro(51); sol = (.470, .790); X, Y = V.X, V.Y; d = np.hypot(X - sol[0], (Y - sol[1]) * .9); k = .0335; ox, oy = .500, .655
    M = Mao(**PINCA); A = M.ossos['i'][3] * .5 + M.ossos['p'][3] * .5; a = (VISTA_MAO @ (A - np.array([0, 6, -3]))) * k; px_, py_ = ox + a[0] - .004, oy + a[1] - .010   # (where the pebble is)
    V.c = cl('#060c26') + (cl('#123f9c') - cl('#060c26')) * np.exp(-(d / .50) ** 2)[..., None] + cl('#5fa0c8') * (np.exp(-(d / .30) ** 2) * .50)[..., None]
    V.c *= np.clip(1 + V.ruido(.25, 2, 4, .55, 2.) * .30, .4, 1.6)[..., None]
    r = np.random.default_rng(8); [V.sopro_em(r.uniform(0, .8), r.uniform(.30, .9), r.lognormal(-7.0, .35), '#dcecff', r.uniform(.3, 1.6)) for _ in range(150)]
    nu = V.ruido(.20, 5, 6, .55, 1.7); nuv = passo(.0, .55, nu + 1.1 * np.exp(-(d / .30) ** 2) - .66 - .35 * passo(.62, .40, Y)); lu = np.clip(.55 + (desloca(nu, 6, -8) - nu) * 2.2, .1, 1.6)
    V.poe(nuv, (cl('#e8b27a') * np.exp(-(d / .28) ** 2)[..., None] * .8 + cl('#2c4a80') * .8) * lu[..., None], .70); V.brilha(np.exp(-(d / .13) ** 2), '#fff0c8', .45)
    V.brilha(np.exp(-(d / .22) ** 2), '#ffb560', .12)
    q = M.ve(V, ox, oy, k, VISTA_MAO, persp=.022, luz=(-.10, .80, -.45)); rai = raios(V, sol, q['m'], np.exp(-(d / .16) ** 2) + .06 * nuv, .84)
    # the small world: hills after hills, the cities in the blue of the night but one, that the light has found; a river that carries it
    pe = (px_ + .004, .222); L = .20 + 1.30 * V.sopro(pe[0], pe[1], .20, .13); serra = lambda y, a, b, s: y + a * np.sin(X * b + s) + V.ruido(.07, int(s * 10), 3) * a * .5 - .16 * (X - .40) ** 2
    for y, a, b, s, c, e in ((.292, .016, 11, .4, '#22407a', .45), (.262, .018, 8, 2.1, '#2c4a5a', .75), (.216, .014, 9, 4.0, '#54703a', 1.), (.150, .014, 7, 5.2, '#3a4e2c', .9)):
        t = serra(y, a, b, s); m = passo(t + .0012, t - .0012, Y); g = np.clip(1 + V.ruido(.018, int(s * 100), 4, .6, 2.) * .35, .3, 1.8); fd = np.clip((t - Y) / .10, 0, 1)
        V.poe(m, (cl(c) * (g * (.30 + L * e) * (1 - .55 * fd))[..., None])); V.g *= (1 - m)[..., None]; V.n *= (1 - m)[..., None]
        V.poe(np.exp(-((Y - t + .0016) / .0018) ** 2) * m * (.25 + .9 * np.clip(L - .2, 0, 1)), '#ffd98a', .6 * e); V.z = np.where(m > .5, .01 + .004 * s, V.z)
        cid = {.292: [('nordico', .045, .248, .100, .72), ('asteca', .690, .240, .125, .70)], .262: [('egipcio', .165, .196, .100, .60), ('romano', .555, .212, .110, .42)],
            .216: [('classico', -.030, .138, .120, .50), ('grego', .640, .142, .110, .34)]}.get(y, [])
        for n, x, y_, w, no in cid: cidade(V, n, x, y_, w, r, no)
        V.brilha(np.exp(-((Y - t - .004) / .020) ** 2), '#6f9ad0', .05)
    rio = mo.fita(mo.curva([(.455, .222), (.425, .206), (.470, .186), (.515, .164), (.46, .136), (.38, .110), (.41, .075), (.50, .040)], 16), [.003, .006, .010, .016, .026, .038, .055, .070])
    m = V.masc(rio); ri = np.clip(V.ruido(.007, 61, 3, .6, 9.) * .9 + .5, 0, 1.2); V.poe(m, cl('#16356e') * (.7 + .5 * ri)[..., None] + cl('#ffd58a') * (ri ** 2 * np.exp(-((X - px_ - .03) / .055) ** 2) * 1.1)[..., None])
    V.poe(np.clip(V.borra(m, .002) - m, 0, 1), '#16241a', .7)
    # where it will rest: a ring of stones on a hill, and the light on it; the first who kneel
    V.brilha(V.sopro(pe[0], pe[1] - .014, .075, .015), '#ffdf9a', .70); [pedra(V, pe[0] + cos(a) * .052, pe[1] - .018 + sin(a) * .0125, .0075, r, None, '#c9b08a') for a in np.linspace(0, 2 * pi, 12)[:-1]]
    gente_miuda(V, [(pe[0] + s * (.074 + .018 * i), pe[1] - .028 - .003 * i, .034, (-.7, .6, .9)[(i + (s > 0)) % 3]) for i in range(5) for s in (-1, 1)])
    V.brilha(np.clip(rai - .03, 0, 1) * passo(.02, .20, Y), '#ffd58a', .34); V.brilha(np.exp(-((X - px_ - (py_ - Y) * .02) / (.012 + np.clip(py_ - Y, 0, 1) * .16)) ** 2) * passo(pe[1] - .03, pe[1] + .05, Y) * passo(py_ + .01, py_ - .03, Y), '#ffe2a4', .30)
    # the hand; it comes through the glass, and where it does the glass rings like water and the arm is a little out of its place
    acende_mao(V, M, q, k); V.brilha(V.borra(q['m'], .020) * (1 - q['m']), '#ffb860', .22); V.brilha(V.borra(q['m'], .060) * (1 - q['m']), '#ff9a50', .14); yv = .802
    j = V.Y[:, 0] > yv; dx = int(.011 * V.px); sobe = desloca(V.c + V.g, dx, 0); V.c[j] = sobe[j] * .80 + cl(FRIO) * .06; V.g[j] = 0; w = np.where(q['m'][np.argmin(np.abs(V.Y[:, 0] - yv))] > .5)[0]
    xv, lv = w.mean() / V.px, (w.max() - w.min()) / 2 / V.px
    for a, f, g_ in ((1.10, 1., .0016), (1.55, .55, .0022), (2.15, .30, .0030)):
        e = np.hypot((X - xv) / (lv * a), (Y - yv) / (lv * a * .17)); V.brilha(np.exp(-((e - 1) * lv * a * .30 / g_) ** 2) * (Y < yv + .001 + 9 * (q['m'] < .5)) * (.45 + .55 * np.cos((X - xv) * 30 + a * 5) ** 2), '#dff0ff', .75 * f)
    V.brilha(np.exp(-((Y - yv) / .0011) ** 2) * (.25 + .75 * np.exp(-((X - xv) / .20) ** 2)), '#cfe6ff', .34); seixo(V, px_, py_, .027)
    # those who look up, nearest to us, seen from behind; one points, one shades her eyes, one kneels, and one sleeps through it
    t = .052 + .016 * np.sin(X * 6 + 1) + V.ruido(.05, 7, 3) * .006; m = passo(t + .001, t - .001, Y); V.poe(m, cl('#2c1a10') * np.clip(1 + V.ruido(.012, 8, 4, .6, 3) * .5, .3, 1.8)[..., None])
    V.g *= (1 - m)[..., None]; V.poe(np.exp(-((Y - t + .0015) / .0016) ** 2) * m, '#ffc873', .5); y_ = lambda x: .034 + .016 * sin(x * 6 + 1); C = Corpo(V)
    for x, h, jeito, roupa, pano_, chap in ((.075, .185, 'aponta', '#2f5fa8', '#e8c98a', 'palha'), (.205, .150, 'joelho', '#e6dcc8', '#b0402a', 'veu'), (.335, .172, 'sombra', '#a83a28', '#e8c070', 'coque'),
        (.600, .190, 'ergue', '#d8a23c', '#2f7f78', 'plumas'),
        (.715, .165, 'ergue', '#4a7a4a', '#e0d0b0', 'gorro')): pessoa(C, x, y_(x) - .006, h, jeito, roupa, pano_, chap)
    pessoa(C, .455, .030, .155, 'dorme', '#7a4a7a', '#d8b27a', 'palha'); V.vezes(1 - V.sombra_chao(C, (0, -.008), .008) * .5)
    C.pinta([((.05, .75, -.10), '#ffdf9a', 1.9), ((-.3, .35, .85), '#86a8e8', .62), ((.75, .35, -.1), '#ffb060', .7)], ambiente(forca=.3, fria=.3), sombra=.05, fria=((-.5, .86), .35), costura=.18)
    pano(V, ((.05, .11, 1.), (.47, .04, .7)), k=.055, riscos=6, dedo=None, seed=55); y0 = .017
    V.brilha(np.exp(-((Y - y0) / .0016) ** 2) + .5 * np.exp(-((Y - y0 - .006) / .001) ** 2), FRIO, .30); return V.pronto(1.0, .6)


def pessoa(C, x, y, h, jeito, roupa, pano_, chapeu):
    """One of the small people, a hand high, seen from behind and dressed to the ground: a robe in folds, a shawl over the shoulders, sleeves, something on the head."""
    ro = C.materia(roupa, .12, .8, .25, '#ffdf9a', funde=.05); pa = C.materia(pano_, .12, .8, .30, '#ffdf9a', funde=.03); pe = C.materia('#a8683e', .25, .5, .4, '#ffb070'); ca = C.materia('#20120c', .5, .4, .5, '#ffc070')
    dobra = lambda n, f: (lambda a, b, c: h * .010 * np.cos(np.arctan2(c, a) * n + 1.5 * b) * np.clip(1.1 - b, 0, 1) * f); al = {'joelho': -.30, 'dorme': 0}.get(jeito, 0.)
    if jeito == 'dorme':   # (on the ground, the hat over the face, one knee up)
        P = Posto(x, y, h, gira(.18, .25, 0), .07, .3); C.elip(P, (.02, .09, 0), (.30, .095, .13), ro, bossa=lambda a, b, c: h * .007 * np.cos(a * 16 + c * 3)); C.tubo(P, [(-.18, .10, .04), (-.36, .27, .06), (-.46, .04, .08)], [.080, .070, .055], ro, 12)
        C.tubo(P, [(-.10, .08, .10), (-.35, .07, .16), (-.55, .045, .17)], [.075, .060, .050], ro, 12); C.elip(P, (.24, .13, 0), (.13, .10, .14), pa); C.elip(P, (.43, .11, 0), (.080, .075, .075), ca)
        C.tubo(P, [(.22, .16, .10), (.10, .19, .16), (-.02, .17, .06)], [.045, .040, .030], pa, 12); C.elip(P, (-.05, .175, .04), (.034, .022, .030), pe)
        C.elip(P, (.44, .185, .02), (.150, .020, .145), pa, gira(0, .30, .25)); C.elip(P, (.45, .215, .02), (.070, .055, .070), pa, gira(0, .30, .25)); return
    P = Posto(x, y, h, gira({'aponta': .25, 'sombra': -.3, 'joelho': .35}.get(jeito, 0), .10, 0), .07, .3); o = np.array([0, al, 0])
    if jeito == 'joelho': C.elip(P, (0, .02, .02), (.200, .42, .25), ro, bossa=lambda a, b, c: np.where(b < .012 * np.cos(a * 9), -20, dobra(9, 1.0)(a, b, c)))
    else: C.elip(P, (0, .0, 0), (.180, .74, .160), ro, bossa=lambda a, b, c: np.where(b < .012 * np.cos(a * 9), -20, dobra(11, 1.3)(a, b, c)))   # (a bell of cloth, cut at the ground)
    C.elip(P, o + [0, .66, 0], (.125, .17, .095), ro); C.elip(P, o + [0, .735, .01], (.158, .085, .110), pa, bossa=lambda a, b, c: h * .005 * np.cos(b * 9 + a * a * 5)); C.elip(P, o + [.02, .62, .07], (.10, .15, .045), pa, gira(0, 0, .25))
    C.tubo(P, [o + [0, .78, 0], o + [0, .86, .015]], [.045, .040], pe); c = o + [0, .905, .045]; C.elip(P, c, (.066, .078, .076), ca); C.elip(P, c + [0, .010, -.040], (.058, .066, .050), pe)
    braco = lambda s, cot, mao_: (C.tubo(P, [o + [s * .125, .755, 0], o + np.array(cot) * [s, 1, 1], o + np.array(cot) * [s * .35, .35, .35] + np.array(mao_) * [s * .65, .65, .65]], [.050, .044, .052], pa, 12),
        C.tubo(P, [o + np.array(cot) * [s * .3, .3, .3] + np.array(mao_) * [s * .7, .7, .7], o + np.array(mao_) * [s, 1, 1]], [.024, .020], pe), C.elip(P, o + np.array(mao_) * [s, 1, 1] + [0, .025, 0], (.022, .036, .018), pe))
    if jeito == 'ergue': braco(-1, (.26, .84, -.05), (.30, 1.10, -.10)); braco(1, (.27, .80, -.05), (.34, 1.05, -.10))
    if jeito == 'aponta': braco(1, (.25, .86, -.08), (.40, 1.09, -.14)); braco(-1, (.21, .58, .02), (.12, .50, -.12))
    if jeito == 'sombra': braco(1, (.27, .84, -.02), (.10, .965, -.08)); braco(-1, (.20, .57, .02), (.18, .38, .0))
    if jeito == 'joelho': braco(1, (.22, .60, -.10), (.19, .80, -.24)); braco(-1, (.22, .60, -.10), (.19, .80, -.24))
    if chapeu == 'palha': R = gira(0, .55, 0); C.elip(P, c + [0, .055, .010], (.150, .018, .150), pa, R); C.elip(P, c + [0, .080, .020], (.072, .055, .072), pa, R)
    if chapeu == 'veu': C.elip(P, c + [0, .012, .010], (.076, .086, .082), pa); C.elip(P, c + [0, -.12, .040], (.085, .14, .055), pa, bossa=dobra(8, .6))
    if chapeu == 'coque': C.elip(P, c + [0, .030, .075], (.042, .040, .038), ca); C.tubo(P, [c + [-.060, .035, .068], c + [.060, .045, .068]], [.007, .007], pa)
    if chapeu == 'gorro': C.elip(P, c + [0, .040, .010], (.072, .066, .078), pa); C.tubo(P, [c + [-.070, .010, .02], c + [0, .0, .085], c + [.070, .010, .02]], [.018, .018, .018], ro, 12)
    if chapeu == 'plumas':
        C.tubo(P, [c + [-.068, .020, .02], c + [0, .020, .080], c + [.068, .020, .02]], [.014, .014, .014], pa, 12)
        for i, a in enumerate(np.linspace(-.9, .9, 7)): C.tubo(P, [c + [sin(a) * .06, .04, .03], c + [sin(a) * .12, .10 + .05 * cos(a), .06], c + [sin(a) * .19, .13 + .09 * cos(a), .09]], [.008, .017, .004], (pa, ro)[i % 2], 3)


def seixo(V, x, y, r):
    """The pebble that will be a religion: small, plain, cut by nobody, and already shining between the tips of two fingers."""
    g = np.random.default_rng(3); X, Y = (V.X - x) / r, (V.Y - y) / (r * .86); N = np.array([norm((cos(a) * s, sin(a) * s, c)) for s, c, k, f in ((1, .12, 7, 0), (.75, .75, 5, .5), (0, 1, 1, 0)) for a in f + 2 * pi * np.arange(k) / k + g.normal(0, .16, k)])
    P = np.stack([(np.where(n[2] > .3, .93, 1.) - X * n[0] - Y * n[1]) / n[2] for n in N]); i = P.argmin(0); z = P.min(0); m = V.borra((z > .0).astype(np.float32), .0011); L = np.clip(N @ norm((-.45, .60, .60)), 0, 1)[i]
    V.brilha(V.sopro(x, y, r * 3.4) * (1 - m), '#ffd890', .75); V.poe(m, (cl('#c88a4a') * .55 + cl('#fff0cc') * (L ** 1.2 * 1.05)[..., None]) * np.clip(1 + V.ruido(.004, 77, 3) * .20, .6, 1.3)[..., None]); V.g *= (1 - m)[..., None]
    V.brilha(m * (.10 + .30 * L), '#ffe2a4', 1.); V.n += (N[i][..., :2] * .8 - V.n) * m[..., None]; V.z += (.10 + r * np.clip(z, 0, 1) - V.z) * m; a = np.arctan2(V.Y - y, V.X - x); d = np.hypot(V.X - x, V.Y - y)
    V.brilha(np.exp(-(d / (r * 6.5)) ** 2) * (np.clip(np.cos(a * 2 + .15), 0, 1) ** 60 + .5 * np.clip(np.cos(a * 4 + 1.2), 0, 1) ** 40) * (1 - m), '#ffe9b8', .50)


def cidade(V, nome, x, y, w, r, noite=.12):
    """A city no bigger than a nail: its great house, the small ones round it, their lights; noite: how deep it is in the blue."""
    k = .95 - noite * .45
    for i in range(16):
        a = x + w * r.uniform(-.40, 1.25); h = w * r.uniform(.10, .20); l = w * r.uniform(.09, .16); b = y - w * r.uniform(-.02, .10)
        placa(V, RET(a, b - h * .4, a + l, b + h), mix(('#caa27a', '#a87a52', '#d9c09a')[i % 3], '#1c2c5c', noite), .02, bisel=.001, k=k)
        placa(V, tri(a - l * .1, a + l * 1.1, b + h, h * .5), mix(('#8a3a24', '#5a3a2a', '#a4553a')[i % 3], '#16224c', noite), .021, bisel=.001, k=k)
        if r.random() < .6: V.sopro_em(a + l * .5, b + h * .4, .0016, '#ffc060', 1.6)
    ergue(V, nome, x, y - w * .04, w, k=k, noite=noite, tom='#1c2c5c', z=.022, dz=.0006, h=w * 1.15); V.sopro_em(x + w * .5, y + w * .3, w * .5, '#ffb050', .10)


# (the hand comes down and towards us: its fingers to the foot of the sheet, the thumb's side to the eye)
VISTA_MAO = gira(0, 0, .10) @ gira(0, .08, 0) @ gira(pi - .24, 0, 0) @ np.array([[0, 0, -1.], [0, -1, 0], [-1, 0, 0]])


FAZ = dict(operarias=operarias, soldado=soldado, rainha=rainha, tunel=tunel, mao=mao)
def aperta(limite=230):
    """The three files of a picture never weigh more than the contract says: the quality gives way, a step at a time."""
    import carta; g0 = carta.grava
    def grava_leve(q, base):
        for qc, qr in ((84, 86), (82, 80), (80, 74), (76, 68), (70, 60)):
            b = g0(q, base, qc, qr)
            if b <= limite * 1024: break
        return b
    carta.grava = grava_leve


if __name__ == '__main__': aperta(); banca('formigas', FAZ)
