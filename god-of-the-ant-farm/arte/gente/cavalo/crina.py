# crina: the mane, the forelock and the tail, carved as a sculptor carves them. A great lock is a bundle of three or four smaller ones; each of those is drawn to
# its own point and ends where it ends, so that no edge is ever cut straight. The heart of a lock falls by its own weight over the horse's own field; its strands
# go with it and are kept out of the skin. Every point knows how far down its lock it is, how many metres of hair are above it and whose lock it is: the
# movement hangs on that. It knows its own tone and the way its strand runs too: the light slides along hair, it does not sit on it.
#   dono: 0 to 1 the place along the crest, for what falls to the animal's right; 10 to 11 the same for what falls to its left; 2 the forelock; 3 the tail; 4 the lashes
import math
import numpy as np
from massa import nrm, Campo, _posa, pesos
COR = (.255, .236, .218); PONTA = .245  # (how far the tail's hair falls below its last bone)


def _campo(c, p, e=.004, vera=False):
    """The distance to the skin and the way out of it. Where two masses melt into one another (along the crest) the field climbs slower than the way does: vera asks for true metres."""
    n = len(p); d = c.mede(np.concatenate([p] + [p + s * e * np.eye(3)[i] for i in range(3) for s in (1, -1)])).reshape(7, n); g = np.stack([d[1 + 2 * i] - d[2 + 2 * i] for i in range(3)], 1); return d[0] / np.clip(np.linalg.norm(g, axis=1) / (2 * e), .3, 1) if vera else d[0], nrm(g + 1e-9)


def cai(c, r, d, comp, folga, onda, fase, peso=.24, n=30, leva=(0, 0, 0), freio=None, prende=1., deita=None, vera=False):
    """The hearts of the locks fall together. r: the roots; d: how each is born; comp: its length; folga: how far it keeps from the skin; onda, fase: its wave, that grows as it goes down. freio: a way (the crest's) it may not slide along at first (prende: how strictly). deita: how strongly each is drawn down to lie on the skin. vera: folga in true metres, along the crest too. Returns the lines (n, locks, 3) and the way out at each point."""
    p = r.copy(); d = nrm(d); ds = (comp / (n - 1))[:, None]; P, G = [p.copy()], [_campo(c, p)[1]]
    for j in range(1, n):
        t = j / (n - 1); g = G[-1]; b = np.cross(d, g); w = (onda * (.45 + .9 * t))[:, None] * np.sin(2 * math.pi * (1.1 * t * comp / .34 + fase))[:, None] * b
        d = nrm(d * (1 - peso) + peso * (np.array([0, -1., 0]) + np.asarray(leva) + w)); d = d if freio is None else nrm(d - freio * ((d * freio).sum(1) * prende * max(1 - t * 1.6, 0))[:, None]); D, g = _campo(c, p + d * ds, vera=vera); d = np.where((D < folga * 1.5)[:, None], d - g * np.minimum((d * g).sum(1), 0)[:, None], d); d = nrm(d); p = p + d * ds
        D, g2 = _campo(c, p, vera=vera); p = p + g2 * np.clip(folga - D, 0, .02)[:, None]
        if deita is not None: p = p - g2 * (np.clip(_campo(c, p, vera=True)[0] - folga, 0, .02) * deita)[:, None]; s = deita > 0; d[s] = nrm(p[s] - P[-1][s])  # (it turns over the crest with the neck, and does not leap from it like a handle)
        a = np.exp(-np.maximum(D, 0) / .05)[:, None]; P.append(p.copy()); G.append(nrm(G[-1] * .55 + .45 * (g2 * a + G[-1] * (1 - a))))
    return np.stack(P), np.stack(G)


def fios(P, N, larg, esp, q=3, ponta=.42, raiz=.28, so=None, largo=None):
    """The skin of the strands. P: their lines (n, m, 3); N: the way each turns its flat side; larg, esp: half breadth and half thickness; so: keep but so many stations of each line, closer at the root, where it goes over the crest. q = 3: a roof of two slopes (what lies under a strand nobody sees); more: a closed cord. Returns v, f, how far down each point is, the way its strand runs (tg), how far it stands from the strand's own line (lg: the lens never lets a strand get thinner than what it can draw), the strand it is of; and, for who can draw but few and broad ones (a page), where across its flat side each point is (-1 to 1), how far along, the strand's number and its half breadth (fita). largo: the way the breadth of the whole lock runs (n, 3): by the root a broad ribbon lies along it, however its own line strays on the way to its place; it turned with its line, and folded over itself."""
    n, m = P.shape[:2]; T = nrm(np.gradient(P, axis=0)); B = nrm(np.cross(T, N))
    if largo is not None: w = np.clip(2 - 4 * np.linspace(0, 1, n), 0, 1)[:, None, None]; w = w * w * (3 - 2 * w); B = nrm(B * (1 - w) + largo[:, None] * w)
    N = np.cross(B, T); t = np.linspace(0, 1, n)[:, None]; teto = q == 3
    perfil = (raiz + (1 - raiz) * np.minimum(t / .12, 1)) * np.clip((1 - t) / (1 - ponta), 0, 1) ** .60; perfil[-1] = .10; a = np.array([math.pi, math.pi / 2, 0]) if teto else np.linspace(0, 2 * math.pi, q, endpoint=False); ca, sa = np.cos(a), np.sin(a)
    if so: i = np.unique(np.round(np.linspace(0, 1, so) ** 1.35 * (n - 1)).astype(int)); lg = lambda a: np.broadcast_to(a, (n, m))[i]; larg, esp = lg(larg), lg(esp); P, B, N, T, t, perfil, n = P[i], B[i], N[i], T[i], t[i], perfil[i], len(i)
    O = (perfil * larg)[..., None, None] * ca[:, None] * B[:, :, None] + (perfil * esp)[..., None, None] * sa[:, None] * N[:, :, None]; plano = lambda a: a.transpose(1, 0, 2, 3).reshape(-1, 3); k = np.arange(q - 1 if teto else q)
    i = np.arange(n - 1)[:, None] * q + k; j = np.arange(n - 1)[:, None] * q + (k + 1) % q; F = np.stack([i, j, j + q, i + q], -1).reshape(-1, 4)[:, ::1 if teto else -1]; F = np.concatenate([F + o * n * q for o in range(m)])
    return dict(v=plano(P[:, :, None] + O), f=F, lg=plano(O), t=np.tile(np.repeat(t[:, 0], q), m), tg=np.repeat(T.transpose(1, 0, 2).reshape(-1, 3), q, 0), fio=np.repeat(np.arange(m), n * q), fita=np.stack([np.tile(ca, n * m), np.tile(np.repeat(t[:, 0], q), m), np.repeat(np.arange(m), n * q), np.repeat(np.broadcast_to(larg, (n, m)).max(0), n * q)], 1))


def mecha(c, P, G, raizes, w, grosso, rng, m, k=3, larg=1., folga=.004, q=4, so=None, curto=.34, abre=.45, solta=.35, onda=.008, ponta=.10, comp=.25, foge=.07, teto=0, chata=False):
    """One lock. P, G: its heart (n, 3) and the way out along it; raizes: the root of each strand (m, 3); w: its half breadth; grosso: its half thickness. Its k smaller locks run side by side, part from solta on and are each drawn to a point of ponta its breadth; curto: how much shorter the shortest may be; foge: the share of strands that leave the others. teto: what stands higher over the skin than this is drawn down toward it. chata: its few strands are broad, and lie flat by the root."""
    n = len(P); t = np.linspace(0, 1, n)[:, None]; T = nrm(np.gradient(P, axis=0)); B = nrm(np.cross(T, G)); N = np.cross(B, T); k = int(np.clip(k, 1, max(m // 2, 1))); s = np.clip((t - solta) / (1 - solta), 0, 1)
    corte = np.concatenate([[-1.], np.sort(np.linspace(-1, 1, k + 1)[1:-1] + rng.uniform(-.55, .55, k - 1) / k), [1.]]); meio, meia = (corte[1:] + corte[:-1]) / 2, np.diff(corte) / 2; b = np.linspace(-1, 1, m) if m > 1 else np.zeros(1); b = b + rng.uniform(-.45, .45, m) / m; j = np.clip(np.searchsorted(corte, b) - 1, 0, k - 1); d = np.clip((b - meio[j]) / meia[j], -1.15, 1.15)
    fim_j = 1 - curto * rng.uniform(0, 1, k) ** .8; fim_j[rng.integers(k)] = 1.; vai_j = meio * abre + rng.normal(0, .30, k) * abre; fa, fb, fr = rng.uniform(0, 1, k), rng.uniform(0, 1, k), rng.uniform(.8, 1.35, k); alto_j = rng.uniform(-.35, .45, k)
    W = w * np.interp(t, [0, .15, .5, 1], [1.10, 1.08, .96, .74]); fecha = np.interp(t, [0, .22, .52, .80, 1], [1.22, 1.10, .86, .46, ponta]); foi = (rng.uniform(0, 1, m) < foge) * rng.choice([-1, 1], m) * rng.uniform(.5, 1.3, m)
    x = meio[j] * W + vai_j[j] * w * s ** 1.5 + d * meia[j] * W * fecha + onda * np.sin(2 * math.pi * (fr[j] * t * comp / .24 + fa[j])) * t ** 1.2 + .0016 * np.sin(2 * math.pi * (2.6 * t + rng.uniform(0, 1, m))) * t + foi * w * .8 * s ** 2
    cheio = np.sqrt(np.clip(1 - (np.clip(d, -1, 1) * .92) ** 2, 0, 1)); z = grosso * (np.interp(t, [0, .08, .3, 1], [.0, .30, 1, .55]) * (cheio + alto_j[j] * np.minimum(t * 3, 1) - .25 + rng.uniform(-.30, .20, m))) + onda * .55 * np.sin(2 * math.pi * (fr[j] * t * comp / .24 + fb[j])) * t ** 1.3 + np.abs(foi) * .010 * s
    S = P[:, None] + B[:, None] * x[..., None] + N[:, None] * z[..., None]; e = np.clip(t / .24, 0, 1); e = (e * e * (3 - 2 * e))[..., None]; S = (raizes[None] + (P - P[0])[:, None] * .92) * (1 - e) + S * e
    # where each strand stops: with its little lock, a little sooner or later; what has left the others is of any length
    fim = fim_j[j] * (1 - .14 * rng.uniform(0, 1, m) ** 1.6 - .06 * np.abs(d) ** 2) * np.where(foi != 0, rng.uniform(.55, 1.05, m), 1); u = np.linspace(0, 1, n); S = np.stack([np.stack([np.interp(u * min(fim[i], 1), u, S[:, i, a]) for a in range(3)], 1) for i in range(m)], 1)
    if c is not None: Z = S[2:].reshape(-1, 3); D, g = _campo(c, Z, vera=teto > 0); Z = Z + g * (np.clip(folga - D, 0, .03) - (.75 * np.clip(D - teto, 0, .05) if teto else 0))[:, None]; S[2:] = Z.reshape(n - 2, m, 3); S[2:-1] = .25 * S[1:-2] + .5 * S[2:-1] + .25 * S[3:]
    # (as many strands as cover the lock twice over: a page has few, each a flat lock as broad as those it stands for)
    l = larg * 2.3 * w / m * rng.uniform(.65, 1.35, m) * np.interp(u, [0, .12, .7, 1], [.8, 1.1, 1, .8])[:, None]; r = fios(S, nrm(N[:, None] + B[:, None] * (d * .55 + b * .35)[:, None]), l, l * (.30 if m < 9 else .60), q, so=so, ponta=.40, largo=B if chata else None)
    r['m'] = r['t'] * comp * np.minimum(fim, 1)[r['fio']]; r['t0'] = r['m'] / comp; r['tom'] = (1 + .10 * rng.normal(0, 1, k))[j][r['fio']] * (1 + .10 * rng.normal(0, 1, m))[r['fio']] * (.88 + .26 * r['t'] ** 1.3); return r


def sopra(g, rng, abre, dirw, amp, onda=.55, cedo=0., largo=.30, e0=1.5, rabo=False):
    """What moves a lock by itself, over and above the bones: g['sop'], six shapes (n, 6, 3), metres when full. The first three are the tail's, the other three the mane's and the forelock's: how the wind of the way opens the lock (abre: the way each of its stations goes, whole), and a wave that runs down it, told by its two quarters (dirw: the way it swings; amp: how far). No two locks go as far or at the same moment."""
    n = len(abre); j = np.clip(g['t0'] * (n - 1), 0, n - 1); i = np.minimum(j.astype(int), n - 2); u = (j - i)[:, None]; em = lambda a: a[i] * (1 - u) + a[i + 1] * u; d = g['m'] + cedo; e = np.clip((d - .5 * cedo) / largo, 0, 1.30)[:, None] ** e0; so = np.clip(1 + .25 * rng.normal(0, 1, g['fio'].max() + 1), .5, 1.6)[g['fio']][:, None]; k = 2 * math.pi / onda; fase = rng.uniform(0, 2 * math.pi); q = g['sop'] = np.zeros((len(d), 6, 3)); o = 0 if rabo else 3
    q[:, o] = em(abre) * e * so; w = em(dirw) * e * amp * so ** .5; q[:, o + 1] = w * np.cos(k * d - fase)[:, None]; q[:, o + 2] = w * np.sin(k * d - fase)[:, None]


def _cede(u, m, pagina=False):
    """How far the hair by the poll goes back at the gallop, before the ears that are laid on it. u: where on the crest its root is; m: metres of hair. (A page's strands are broad: they reach the ear from farther.)"""
    return ((.042 * np.clip((u - .90) / .08, 0, 1) if pagina else .032 * np.clip((u - .94) / .06, 0, 1)) * np.clip(m / .032, 0, 1) ** 1.2)[:, None]


def _ergue(g, G, de=0., ate=.03, alto=.012):
    """Blown back along the neck, a lock of the left goes over where the neck is broader than under its root, and sank into it a hand's breadth from the crest: the wind lifts it, from the root down (a page's only once it is out from under the roof: it stood through it like a handle). G: the way out at its stations."""
    return G[np.round(np.clip(g['t0'], 0, 1) * (len(G) - 1)).astype(int)] * (alto * np.clip((g['m'] - de) / (ate - de), 0, 1))[:, None]


def _passa(g, X, t0, vento=1.05):
    """The wind of the gallop gathers the forelock strand by strand, not only its locks' hearts, where it goes by between the ears (the first hand of hair), and lets it go behind them; there the wave swings it less to the sides. A strand is moved whole, or it would be flattened. vento: how full the shape is then called (passo.js)."""
    j = np.unique(g['fio'] + .9 * g['t0'], return_inverse=True)[1]; n = np.bincount(j); meio = lambda a: (np.bincount(j, a) / n)[j]; q = g['sop']; m = g['m']; r = meio((g['v'] - t0) @ X); x = r + vento * meio(q[:, 3] @ X); w = np.interp(m, [0, .015, .04, .13, .19, .30], [.030, .014, .0075, .0085, .022, .060])
    q[:, 3] += (((x / np.sqrt(1 + (x / w) ** 2) - r) / vento - q[:, 3] @ X))[:, None] * X; q[:, 4:] -= (np.interp(m, [0, .02, .13, .20], [.65, .65, .65, 0])[:, None] * (q[:, 4:] @ X))[..., None] * X


def _entre_orelhas(v, M, H, mole=.005):
    """No strand of the forelock goes into an ear or through it: about each ear stands the room it sweeps when it turns, and what would be in it is drawn in toward the middle, softly, so that the strands keep their order."""
    v = v.copy()
    for l, sx in (('E', 1), ('D', -1)):
        R, t = M['orelha%s1' % l]; b, p = (R @ H(*q) + t for q in ((.052, -.002, .046 * sx), (-.019, .1115, .0687 * sx))); ax = p - b; L = np.linalg.norm(ax); ax = ax / L; m = M['cabeca'][0][:, 0] * -sx; m = nrm(m - ax * (m @ ax)); x = v - b; s = x @ ax; y = x @ m; f = np.abs(x @ np.cross(ax, m)); r = np.interp(s, np.array([-.010, .0, .015, .040, .070, .098, .122, .146]) * .93, [.0, .024, .0285, .0370, .0412, .0352, .0232, .0]); y0 = np.sqrt(np.maximum(r * r - f * f, 0))
        v += m * (np.clip((r - f) / (.2 * r + 1e-9), 0, 1) * (y0 - y + mole * np.logaddexp(0, (y - y0) / mole)) * (r > 0))[:, None]
    return v


def _junta(L):
    o = e = 0; out = {}
    for m, dono in L:
        n = len(m['v']); q = m['fita'].copy() if 'fita' in m else np.zeros((n, 4)); a = e; e += int(q[:, 2].max()) + 1; q[:, 2] = (q[:, 2] + a) * .618034 % 1; m = dict(m, fita=q)  # (each strand a number of its own, 0 to 1, far from its neighbours')
        m = dict(m, dono=np.broadcast_to(np.asarray(dono, float), (n,)), f=m['f'] + o); m.setdefault('m', m['t'] * .3); m.setdefault('tom', np.ones(n)); m.setdefault('lg', np.zeros((n, 3))); m.setdefault('sop', np.zeros((n, 6, 3))); [m.pop(a, None) for a in ('fio', 't0')]; o += n
        for a, x in m.items(): out.setdefault(a, []).append(x)
    return {a: np.concatenate(x) for a, x in out.items()}


# ---- the mane, from the withers to the poll
COMPRIDA = lambda u: np.interp(u, [0, .06, .16, .32, .58, .80, .92, 1], [.090, .145, .225, .300, .340, .318, .250, .180])  # (how long it is along the crest: short on the withers, longest at the middle of the neck, short again behind the ears)
def _mechas():
    """The locks: where each is born along the crest, how much of the crest it gathers, its length, half breadth, how far over the skin it rides, its side (1 the animal's right, where the mane falls; -1 the few that stay on the left), how it strays along the neck, its smaller locks. By a table of its own, so it is the same mane every day."""
    r = np.random.default_rng(23); L = []
    def poe(n, junta, comp, w, alto, lado=1, desvio=.12, k=(3, 4), u0=0., u1=1.):
        for i in range(n): u = u0 + (u1 - u0) * (i + .5 + r.uniform(-.38, .38)) / n; L.append((float(np.clip(u, .008, .985)), r.uniform(*junta), float(COMPRIDA(u) * r.uniform(*comp)), r.uniform(*w), alto + r.uniform(0, .004), lado, r.normal(0, desvio), int(r.integers(k[0], k[1] + 1))))
    poe(22, (.052, .072), (.50, .88), (.028, .042), .0020); poe(18, (.040, .066), (.72, 1.14), (.020, .034), .0055, desvio=.18); poe(13, (.020, .036), (.90, 1.36), (.009, .018), .0090, desvio=.26, k=(2, 3)); poe(20, (.004, .010), (.4, 1.2), (.0025, .005), .0110, desvio=.36, k=(1, 1))
    # (on the left: a few by the withers; past the middle of the neck a whole hand of hair that never learnt its side; two or three strays)
    for u, a, w in ((.022, 1.2, .012), (.060, .95, .016), (.112, .80, .013), (.205, .40, .006), (.355, .50, .012), (.395, .86, .019), (.432, .66, .023), (.468, .94, .017), (.500, .58, .014), (.615, .34, .006), (.735, .55, .009), (.765, .36, .006), (.905, .62, .010), (.945, .95, .008)): L.append((u, w * 1.7, float(COMPRIDA(u) * a), w, .0010, -1, r.normal(0, .14), 3 if w > .012 else 2))
    return L
MECHAS = _mechas()
DEITA, FINA, TETO = .55, .5, .008  # (on the right the locks lie on one another; the few on the left have only the neck to lie on: they turn over the crest close to it, and thin, or they stand on it like handles)


def _telha(P, L, linhas, quantos, tom, ralo):
    """For a page: lines of hair side by side, (31, n + 1, 3), made into one sheet of n ribbons, that share their edges, point for point: thirty short ones, each by itself, were from near a heap of broken slates. L: how long each line is; linhas: the stations kept of each; quantos: the hairs drawn across a ribbon, of the 24 its number stands for (so its edges are never those of a lock, whose hairs thin away there); ralo: how near its tip each line is from the root on. Returns too how a thing of each line goes to its points."""
    n = P.shape[1] - 1; i = np.round(np.array(linhas) * 30).astype(int); t = i / 30; h = len(i); T = nrm(np.gradient(P, axis=0))[i]; P = P[i]; q = np.arange(n)[:, None] + np.array([1, 0]); plano = lambda a: a[:, q].transpose(1, 0, 2, 3).reshape(-1, 3); conta = lambda a: np.repeat(a[q][:, None], h, 1).reshape((-1,) + a.shape[1:]); tt = np.tile(np.repeat(t, 2), n)
    j = np.arange(h - 1)[:, None] * 2; f = np.stack([j, j + 1, j + 3, j + 2], -1).reshape(-1, 4); f = np.concatenate([f + r * 2 * h for r in range(n)])
    return dict(v=plano(P), f=f, lg=np.zeros((2 * h * n, 3)), t=tt, t0=tt, tg=plano(T), fio=conta(np.arange(n + 1)), fita=np.stack([np.tile([-1., 1], n * h) * quantos / 24, np.maximum(tt, conta(ralo)), np.repeat(np.arange(n), 2 * h), np.full(2 * h * n, .0306)], 1), m=tt * conta(L), tom=conta(tom), sop=np.zeros((2 * h * n, 6, 3))), conta


def _manta(c, base, n=26, linhas=(0, .045, .09, .145, .20, .28, .37, .50, .66, .83, 1)):
    """For a page, the roof of the mane: a sheet of hair that rises from the left edge of the crest, goes over it and comes down on the locks."""
    k = 2 * n + 1; x = np.linspace(.004, .996, k); ra, ta, ua, sa = base(x); o = lambda a, b, f: np.sin(x * a + f) * np.sin(x * b + 1.7 * f)  # (how uneven it is: two waves, that do not meet twice alike)
    L = .122 * (1 + .22 * o(23, 9, 1) + .13 * o(97, 41, 2)) * np.interp(x, [0, .05, .9, 1], [.50, 1, 1, .7]); fim = np.interp(x, [0, .04, .955, 1], [-.2, 1, 1, -.2]); beira = np.interp(x, [0, .10, .20, .93, 1], [.001, .003, .009, .009, .001]) + .0015 * o(83, 59, 4) * fim  # (fim: at the withers and between the ears it sinks under the coat: cut, one could look into it as into a tunnel)
    P, G = cai(c, ra - sa * beira[:, None] - ua * .004, ua * ((.62 + .10 * o(61, 37, 3)) * fim)[:, None] + sa * .80 + ta * (-.10 + .10 * np.sin(x * 37))[:, None], L, (.015 + .004 * o(71, 29, 5)) * fim, np.full(k, .15), x * 3, n=31, peso=.09, leva=sa * .9, freio=ta, prende=1., deita=np.full(k, .4), vera=True); assert (((P[6:] - P[0]) * sa).sum(2) > 0).all(), 'a line of the roof falls to the left: the sheet is torn'
    e = np.interp(np.linspace(0, 1, 31), [0, .2, .45, 1], [1, 1, 0, 0])[:, None, None]
    for _ in range(6): P[:, 1:-1] += e * (.25 * P[:, :-2] + .25 * P[:, 2:] - .5 * P[:, 1:-1])  # (over the crest it is one ridge to the eye: against the sky every finger's breadth of it was a step)
    g, conta = _telha(P[:, ::2], L[::2], linhas, 12, (.95 + .12 * o(53, 31, 6))[::2], .85 * np.interp(x, [0, .035, .965, 1], [1, 0, 0, 1])[::2])  # (at its two ends its hairs are few, as at a lock's tip: cut, it was a cloth)
    u = conta(x[::2]); g['sop'][:, 3] = -conta(ta[::2]) * _cede(u, g['m'], True); return g, u


def _franja(c, M, H, n=6, linhas=(0, .045, .09, .15, .22, .30, .40, .52, .66, .82, 1)):
    """The same roof for a page's forelock: from behind the roots of its locks it goes over the poll, between the ears, and comes down on them. Seen from behind the ears they were a bundle of shards."""
    R, t0 = M['cabeca']; X = R[:, 0]; fr, fo = R @ (H(1, 0) - H(0, 0)), R @ (H(0, 1) - H(0, 0)); z = np.linspace(-1, 1, n + 1); t = np.linspace(0, 1, 31)[:, None]; L = .092 * (1 - .20 * z ** 2 + .08 * np.sin(z * 9 + 1))
    f = np.interp(t * L / .125, [0, .10, .20, 1.1], [-.010, -.006, .005, .102]) + (.010 * z ** 2 + .002 * np.sin(z * 11)) * np.clip(1 - t / .5, 0, 1); s = np.linspace(-.01, .11, 40); p = R @ H(0, 0) + t0 + fr * s[:, None] + fo * .03; y = np.zeros(40)
    for _ in range(40): D = .8 * _campo(c, p)[0]; p -= fo * D[:, None]; y -= D
    for _ in range(3): y[1:-1] = .25 * y[:-2] + .5 * y[1:-1] + .25 * y[2:]
    P = R @ H(0, 0) + t0 + fr * f[..., None] + X * (z * np.interp(t, [0, .3, .5, 1], [.025, .025, .027, .034]))[..., None] + fo * (.03 + np.interp(f, s, y) + (.018 - .006 * z ** 2) * np.interp(t, [0, .10, .20, .6, 1], [-.4, .75, 1, 1, .7]))[..., None]  # (its lines side by side: let fall by themselves, they all slid into the valley between the ears)
    P = _entre_orelhas(P.reshape(-1, 3), M, H).reshape(P.shape); q = P[4:, 1:-1].reshape(-1, 3); D, g = _campo(c, q, vera=True); P[4:, 1:-1] = (q + g * np.clip(.006 - D, 0, .02)[:, None]).reshape(P[4:, 1:-1].shape)
    g, _ = _telha(P, L, linhas, 4, .97 + .05 * np.sin(z * 7), .6 * z ** 4); sopra(g, np.random.default_rng(5), np.tile(fo * .012, (31, 1)), np.tile(X * .8 + fo * .3, (31, 1)), .014, largo=.12, e0=1.); _passa(g, X, t0); return g


def _baixa(c, g, teto):
    """Under that roof the locks stand lower, each station whole. teto: how high over the skin, by the metres of hair above it."""
    V = g['v'].reshape(-1, 3, 3); D, n = _campo(c, g['v'], vera=True); D = D.reshape(-1, 3); k = np.arange(len(V)), D.argmax(1); V -= (n.reshape(-1, 3, 3)[k] * np.clip(D[k] - np.interp(g['m'][::3], *teto), 0, .03)[:, None])[:, None]


def _abaixa(c, g, teto, folha, crista, sobe=.012, reto=.05):
    """On a page the locks come out from under that roof: their first hand of hair lies on the skin, each strand on its flat side, leaf over leaf. teto: how high there, by the metres of hair above it; folha: how much higher each strand, from sobe on. reto: for so much of it each goes straight to its place, over the crest (they rose from it and bent over, and pressed flat they went to and fro, and their ribbons folded). crista: its points and the way from them to this side, its two ends and the way in."""
    V = g['v'].reshape(g['fio'].max() + 1, -1, 3, 3); m = g['m'].reshape(V.shape[:3])[:, :, 0]; r = np.minimum(reto, .6 * m[:, -1]); fim = teto[0][-1]; Q, lado, pontas = crista; from scipy.spatial import cKDTree; perto = cKDTree(Q)
    A = V[:, :, 2] - V[:, :, 0]; largo = np.linalg.norm(A, axis=2, keepdims=True); alto = np.linalg.norm(V[:, :, 1] - (V[:, :, 0] + V[:, :, 2]) / 2, axis=2); W = V[:, :, 1].copy()
    for v, s, x in zip(W, m, r): b = s < x; v[b] = v[0] + (np.array([np.interp(x, s, v[:, j]) for j in range(3)]) - v[0]) * (s[b] / x)[:, None]
    p = m < fim; q = p & (m > 0); s = np.clip((fim - m) / (.3 * fim), 0, 1)[..., None]; s = s * s * (3 - 2 * s); h = np.interp(m, *teto) * np.minimum(m / .012, 1) + folha[:, None] * np.minimum(m / sobe, 1)  # (the root itself stays in the skin)
    fica = lambda a: .02 * (np.exp(np.minimum(a / .02, 1) - 1) - np.minimum(a / .02, 1))  # (nothing from two centimetres on; before that, never less than none)
    def recolhe(X, m, s):  # (no hair is seen to be born on the other side of the crest, nor beyond its ends: the edges of some lay there, shards on the bare skin)
        i = perto.query(X)[1]; X = X + (s * fica(((X - Q[i]) * lado[i]).sum(-1) - np.minimum(.1 * m, 1.2 * m - .012)))[..., None] * lado[i]
        for o, d in pontas: X = X + fica((X - o) @ d - .010 + .9 * np.maximum(m - .04, 0))[..., None] * d
        return X
    def deita(X, h, s): D, n = _campo(c, X, vera=True); return X + n * (s * np.clip(h - D, -.03, .03))[:, None]
    for _ in range(8): W[:, 1:-1] += s[:, 1:-1] * (.25 * W[:, :-2] + .25 * W[:, 2:] - .5 * W[:, 1:-1]); W[q] = deita(recolhe(W[q], m[q], s[q][:, 0]), (h + .4 * alto)[q], .8 * s[q][:, 0])  # (pressed alone, the places of a strand went to either side of the crest and crowded there: each time it is drawn even again)
    T = nrm(np.gradient(W, axis=1)); N = np.zeros(W.shape); N[p] = _campo(c, W[p], vera=True)[1]; B = np.cross(N, T); B *= np.sign((B * A).sum((1, 2), keepdims=True) + 1e-12)
    for _ in range(6): B[:, 1:-1] = .25 * B[:, :-2] + .5 * B[:, 1:-1] + .25 * B[:, 2:]
    B = nrm(nrm(A) * (1 - s) + nrm(B) * s); fora = np.cross(T, B); fora *= np.sign((fora * N).sum(2, keepdims=True) + 1e-12)
    for i, x in ((0, -.5), (2, .5)):
        e = W + B * largo * x - fora * alto[..., None]; e[q] = recolhe(e[q], m[q], s[q][:, 0])
        for _ in range(2): e[q] = deita(e[q], h[q], s[q][:, 0])
        V[:, :, i][p] = e[p]
    V[:, :, 1][p] = W[p]; g['tg'] = np.where(p[..., None, None], T[:, :, None], g['tg'].reshape(V.shape)).reshape(-1, 3)


def crina(c, M, est, H, semente=7, m=24, n=34, q=6, so=None, olho=None):
    """est: the crest in the bind pose [(point, bone)]. m: the strands of a lock of middling breadth."""
    rng = np.random.default_rng(semente); from scipy.interpolate import Akima1DInterpolator as Ak; Q = _posa(np.array([e[0] for e in est], float), pesos([e[1] for e in est], len(est)), M); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); s /= s[-1]; ln = Ak(s, Q); out = []; pagina = m < 10
    # (the crest's line is laid on the skin of the day: a root that starts a finger under the hide shows no short hair)
    u = np.linspace(0, 1, 60); Q = ln(u); tg = nrm(np.gradient(Q, axis=0)); up = nrm(np.cross(np.cross(tg, (0, 1, 0)), tg))
    for _ in range(4): Q = Q - up * np.clip(_campo(c, Q)[0], -.008, .008)[:, None]
    ln = Ak(u, Q)
    def base(u): u = np.clip(u, 0, 1); r = ln(u); tg = nrm(ln(np.minimum(u + .02, 1)) - ln(np.maximum(u - .02, 0))); up = nrm(np.cross(np.cross(tg, (0, 1, 0)), tg)); sd = np.cross(tg, up); sd *= -np.sign(sd[:, :1]); return r, tg, up, sd
    A = [a for a in MECHAS if not (pagina and a[3] < .0065)]; u, junta, comp, w, alto, lado, desvio = [np.array([a[i] for a in A], float) for i in range(7)]; u = np.clip(u, junta * .8 + .035, .965 - junta * .8) if pagina else u; r, tg, up, sd = base(u); sd = sd * lado[:, None]; e = base(np.linspace(0, 1, 160)); pontas = ((e[0][0], e[1][0]), (e[0][-1], -e[1][-1])); perto = .005 * np.clip((u - .6) / .2, 0, 1)
    P, G = cai(c, r - up * .003 + sd * .004, sd * 1.0 + up * (.02 + 18 * alto)[:, None] + tg * (-.22 + desvio * .6)[:, None], comp, alto + .003 + perto, rng.uniform(.30, .72, len(A)), rng.uniform(0, 1, len(A)), n=n, peso=.28, leva=tg * desvio[:, None] * .55, freio=tg, prende=.55, deita=np.where(lado < 0, DEITA, 0))
    for i, a in enumerate(A):  # (the low ones are born first, the high ones lie over their edges; a page's first ones stay whole on the crest: half of one hung over its end, and its ribbons crossed there)
        mm = max(int(round(m * (w[i] / .024) ** .8)), 3 if pagina else 4 if a[7] > 1 else 1); x = np.linspace(-1, 1, mm) if mm > 1 else np.zeros(1); ra, ta, ua, sa = base(u[i] + junta[i] * .8 * x); R = ra + sa * (lado[i] * rng.uniform(-.010, .010, mm) + (.008 if lado[i] > 0 else .010) * pagina)[:, None] - ua * .004
        direto = np.dot(nrm(np.cross(nrm(P[6, i] - P[4, i]), G[5, i])), ta[mm // 2]) > 0; g = mecha(c, P[:, i], G[:, i], R[::1 if direto else -1], w[i], (.004 + .15 * w[i]) * (1 if lado[i] > 0 else FINA), rng, mm, k=a[7] if not pagina else min(a[7], 2), q=q, so=so, comp=comp[i], folga=.0032 + alto[i] * .55 + perto[i], onda=.004 + .024 * comp[i], larg=1.45 if pagina else 1., teto=0 if lado[i] > 0 else TETO, chata=pagina)
        if pagina: ouro = (i * .618034 + np.arange(mm) * .381966) % 1; perto_ = np.interp(u[i], [0, .08, .90, 1], [.3, 1, 1, .4]); _abaixa(c, g, *((((0, .04, .08, .12, .165, .21), np.array([.003, .003, .0035, .005, .009, .030]) * perto_), (.30 * alto[i] + .002 * ouro) * perto_) if lado[i] > 0 else (((0, .02, .05, .09, .13, .20, .28), np.array([.0025, .003, .004, .007, .011, .016, .024]) * perto_), .005 * ouro * perto_)), (e[0], e[3] * lado[i], pontas), .012 if lado[i] > 0 else .06)
        if pagina and lado[i] < 0: a = np.bincount(g['fio'], g['tom']) / np.bincount(g['fio']); g['tom'] = g['tom'] * ((a.mean() / a) ** .7)[g['fio']]  # (few and alone on the neck, where two of its flat strands cross one must not see it by their colours)
        uf = np.clip(u[i] + junta[i] * .8 * x, 0, 1)[::1 if direto else -1]; g['tom'] = g['tom'] * (.80 + 12 * min(alto[i], .015)); be = rng.uniform(0, 6.28); sopra(g, rng, G[:, i] * rng.uniform(.030, .070) - tg[i] * rng.uniform(.03, .13), G[:, i] * .35 * math.cos(be) + tg[i] * math.sin(be), rng.uniform(.012, .024)); g['sop'][:, 3] -= tg[i] * _cede(uf[g['fio']], g['m'], pagina) - (_ergue(g, G[:, i], *((.012, .045) if pagina else ())) if lado[i] < 0 else 0); out.append((g, uf[g['fio']] + (10 if lado[i] < 0 else 0)))  # (each strand hangs from its own root)
    # the roots: short hair born on the whole breadth of the crest, most of it a little to the left, rising aslant and going over to lie on the locks; and what has just grown, that stands
    if pagina: out.append(_manta(c, base)); rng.bit_generator.advance(9 * int(7.4 * m))  # (on a page they are one sheet; the chances it does not draw are passed over, so that the forelock stays the one that was measured against the ears)
    for quantos, L0, sobe, tomba, fino in () if pagina else ((17, .105, .50, 1., 1.), (15, .028, 1.0, .75, .34)):
        mm = int(m * quantos)
        x = np.clip((np.arange(mm) + rng.uniform(0, 1, mm)) / mm, .002, .998); ra, ta, ua, sa = base(x); onde = .5 + .5 * np.sin(x * 23 + 1) * np.sin(x * 9 + 1); L = L0 * (.75 + .5 * onde) * np.interp(x, [0, .05, .9, 1], [.45, 1, 1, .8]) * rng.uniform(.55, 1.35, mm)
        P2, G2 = cai(c, ra - sa * rng.uniform(-.006, .015, mm)[:, None] - ua * .004, ua * (sobe + rng.uniform(-.25, .25, mm))[:, None] + sa * (tomba * rng.uniform(.6, 1.2, mm))[:, None] + ta * (-.26 + .20 * np.sin(x * 37) + rng.uniform(-.22, .22, mm))[:, None], L, np.full(mm, .007) * rng.uniform(.6, 1.5, mm), np.full(mm, .3), x * 3, n=max(n // 3, 5), peso=.26 if fino == 1 else .10, freio=ta, prende=.5)
        lw = fino * .0019 * rng.uniform(.7, 1.3, mm); g = fios(P2, G2, lw, lw * .6, q, ponta=.4, so=so and (max(so // 2, 5) if fino == 1 else 4)); g['m'] = g['t'] * L[g['fio']]; g['tom'] = rng.uniform(.80, 1.12, mm)[g['fio']]; g['sop'] = np.zeros((len(g['m']), 6, 3)); g['sop'][:, 3] = -ta[g['fio']] * _cede(x[g['fio']], g['m']); out.append((g, x[g['fio']]))
    # the forelock: from between the ears, over the brow, parting round the eyes; no two of its locks as long
    R, t0 = M['cabeca']; X = R[:, 0]; fr, fo = R @ (H(1, 0) - H(0, 0)), R @ (H(0, 1) - H(0, 0))
    for x0, s0, L, w_, desvio, alto, k in ((-.013, .006, .205, .017, -.30, .005, 3), (.012, .004, .225, .018, .26, .006, 3), (-.002, .000, .275, .019, -.05, .011, 3), (.007, -.012, .250, .012, .13, .016, 2), (-.010, -.014, .300, .011, -.17, .017, 2), (.017, -.004, .165, .009, .46, .010, 2), (-.019, -.002, .150, .008, -.52, .010, 2)):
        mm = max(int(round(m * (w_ / .020))), 2 if pagina else 6); p0 = R @ H(.014 + s0, .002, x0) + t0; P2, G2 = cai(c, p0[None], (fr * .62 + fo * (.42 + 12 * alto) + X * desvio)[None], np.array([L]), np.array([alto]), rng.uniform(.35, .6, 1), rng.uniform(0, 1, 1), n=n, peso=.15, leva=X * desvio * .45, freio=X[None]); x = np.linspace(-1, 1, mm); rz = np.array([R @ H(.008 + s0 + .010 * math.sin(i * 2.4), -.004, (x0 + .012 * z) * (.65 if pagina else 1)) + t0 for i, z in enumerate(x)])
        if np.dot(nrm(np.cross(P2[6, 0] - P2[4, 0], G2[5, 0])), X) < 0: rz = rz[::-1]
        g = mecha(c, P2[:, 0], G2[:, 0], rz, w_, .0065, rng, mm, k=k if not pagina else 1, q=q, so=so, comp=L, folga=.003 + alto * .4, onda=.006, curto=.30, abre=.6, larg=1.3 if pagina else 1.)
        if pagina: _baixa(c, g, ((0, .01, .03, .05, .085), (.002, .005, .009, .012, .060)))
        g['v'] = _entre_orelhas(g['v'], M, H); sopra(g, rng, X * (-.88 * ((P2[:, 0] - t0) @ X) + rng.uniform(-.006, .006) * np.linspace(0, 1, n))[:, None] + fo * rng.uniform(.006, .018), np.tile(X * .8 + fo * .3, (n, 1)), rng.uniform(.010, .018), largo=.12, e0=1.); _passa(g, X, t0); out.append((g, 2.))  # (the wind that puts it back over the poll gathers it: it goes between the ears)
    if pagina: out.append((_franja(c, M, H), 2.))
    # the lashes of the upper lid: three rows of long stiff hairs, out and down, no two alike, leaning together by fours, longest past the middle (a page: one row, and thicker)
    if olho:
        so = 0 if pagina else 1; mm = 84 if so else 18; fila = np.arange(mm) % 3 * so; e1, e2 = olho(1, 0, 0) - olho(0, 0, 0), olho(0, 1, 0) - olho(0, 0, 0); r = .00021 if so else .00072
        for sx in (1, -1):
            x = np.linspace(-.0205, .0178, mm); z, j = rng.uniform(-1, 1, (2, 4, mm)); z = so * (.45 * z + .75 * j[:, np.arange(mm) // 4]); y = lambda i, k: k * np.sqrt(np.clip(1 - (i / .0272) ** 2, 0, 1)); a = np.stack([olho(i, y(i, .0190 + .0007 * q), .0212 + .0003 * q - 15 * (i + .001) ** 2) for i, q in zip(x, fila)])
            fora = nrm(nrm(np.stack([olho(i * 1.25, y(i, .0165) + .001, .040) for i in x]) - np.stack([olho(i, y(i, .0165), .0205) for i in x])) + .10 * z[0][:, None] * e1 + .08 * z[1][:, None] * e2); lg_ = .0182 * (1 - ((x + .004) / .031) ** 2) * (1 - .13 * fila) * rng.uniform(.8, 1.1, mm); tt = np.linspace(0, 1, 7 if so else 3)[:, None, None]
            Pl = a[None] + fora[None] * lg_[None, :, None] * tt + np.array([0, -.0056, 0]) * (1 + .35 * z[2])[None, :, None] * tt ** 1.7; Pl = (Pl * (sx, 1, 1)) @ R.T + t0; g = fios(Pl, np.tile(R[:, 1], (len(tt), mm, 1)), np.full(mm, r), np.full(mm, r * .9), 3, ponta=.15, raiz=1.); g['t'] = g['t'] * 0; g['fita'] = g['fita'] * 0; g['tom'] = np.repeat(.22 + .05 * z[3], len(g['v']) // mm); out.append((g, 4.))
    return _junta(out)


# ---- the tail
def cauda(c, M, ossos, semente=11, m=24, n=44, q=6, so=None):
    """The dock a cone in the middle, the hair born all along it and round it: short at its top and sides, then one mass, narrow at the root, a hand broad from the middle down, that ends in six or seven points."""
    rng = np.random.default_rng(semente); from scipy.interpolate import Akima1DInterpolator as Ak; Q = np.array([M[a][0] @ np.array(h) + M[a][1] for a, h in ossos]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); T0 = nrm(Q[-1] - Q[-2]); Q = np.vstack([Q, Q[-1] + T0 * PONTA]); s = np.append(s, s[-1] + PONTA); ln = Ak(s, Q); tot = s[-1]; out = []; pagina = m < 10
    X = M['bacia'][0][:, 0]; chato = lambda c: np.where(c < 0, .60, 1.) * c  # (flatter toward the body, on which it lies)
    def tubo(y, rx, rz):
        """A closed body round the heart of the tail: y from 0 to 1 along it."""
        k = len(y); ax = np.where(y[:, None] < 0, ln(0.) + (ln(.01) - ln(0.)) * 100 * y[:, None] * tot, ln(np.clip(y, 0, 1) * tot)); tg = nrm(np.gradient(ax, axis=0)); N = np.cross(np.tile(X, (k, 1)), tg); a = np.linspace(0, 2 * math.pi, 8 if pagina else 16, endpoint=False); e = len(a); i = np.arange(k - 1)[:, None] * e + np.arange(e); j = np.arange(k - 1)[:, None] * e + (np.arange(e) + 1) % e
        return dict(v=(ax[:, None] + rx[:, None, None] * np.cos(a)[None, :, None] * X + rz[:, None, None] * chato(np.sin(a))[None, :, None] * N[:, None]).reshape(-1, 3), f=np.stack([i, i + e, j + e, j], -1).reshape(-1, 4), t=np.repeat(np.clip(y, 0, 1), e), tg=np.repeat(tg, e, 0), tom=np.full(k * e, .62), sop=np.concatenate([((rx[:, None, None] * np.cos(a)[None, :, None] * X + rz[:, None, None] * chato(np.sin(a))[None, :, None] * N[:, None]) * np.interp(y, [.12, .30, .44, .60, .74], [0, .17, 0, -.62, -.70])[:, None, None]).reshape(-1, 1, 3), np.zeros((k * e, 5, 3))], 1))
    LX, LZ = lambda y: np.interp(y, [0, .10, .26, .50, .75, 1.], [.030, .042, .064, .080, .075, .062]), lambda y: np.interp(y, [0, .10, .26, .50, .75, 1.], [.028, .038, .054, .068, .070, .064])  # (half its breadth from behind, half its depth from the side)
    y = np.linspace(-.05, .30, 16); out.append((tubo(y, np.interp(y, [-.05, 0, .1, .30], [.030, .030, .024, .012]), np.interp(y, [-.05, 0, .1, .30], [.028, .028, .022, .011])), 3.)); y = np.linspace(.08, .74, 14 if pagina else 22); g = np.interp(y, [.08, .2, .55, .74], [.45, .62, .54, .06]); out.append((tubo(y, LX(y) * g, LZ(y) * g), 3.))  # (under the strands one body of hair, so that no gap between them opens on the dark; the wind that parts them thins it away)
    # the locks: a ring round the heart, each born over a stretch of the dock, the outer ones from its top; ang: from behind (0) round by the side
    MECHAS_ = [(ang + rng.uniform(-.2, .2), u0, ate, w, dentro) for ang, u0, ate, w, dentro in ((-2.5, .02, .76, .030, .98), (-1.75, .00, .90, .034, 1.0), (-1.05, .01, .72, .028, 1.05), (-.45, .00, .83, .033, 1.0), (.15, .01, .92, .036, 1.04), (.75, .00, .75, .030, 1.0), (1.35, .015, .87, .033, 1.03), (2.0, .00, .70, .029, .98), (2.65, .02, .82, .031, .96), (-3.05, .06, .90, .032, .92),
        (-2.2, .15, .97, .034, .70), (-1.3, .18, .84, .032, .74), (-.2, .16, .98, .036, .72), (.95, .20, .90, .034, .72), (1.75, .17, .96, .034, .70), (2.9, .14, .86, .034, .68), (-.7, .24, 1.0, .036, .42), (1.2, .26, 1.0, .036, .40), (2.4, .24, 1.0, .034, .42),
        (-1.5, .02, .62, .014, 1.14), (.5, .03, .70, .016, 1.16), (1.9, .02, .58, .014, 1.12), (-.1, .05, .88, .013, 1.18), (-2.0, .10, .90, .012, 1.16), (1.1, .12, .98, .012, 1.17))]
    for i, (ang, u0, ate, w, dentro) in enumerate(MECHAS_):
        if pagina and i in (19, 21, 23): continue
        y = np.linspace(u0, ate, n); ax = ln(y * tot); tg = nrm(np.gradient(ax, axis=0)); N = np.cross(np.tile(X, (n, 1)), tg); N *= -np.sign(N[:, 2:] + 1e-9); t = np.linspace(0, 1, n); an = ang + (.34 * np.sin(2.4 * t + i * 1.7) + rng.uniform(-.25, .25)) * t; e = np.clip(t / .3, 0, 1); e = e * e * (3 - 2 * e); fase = rng.uniform(0, 6.28)
        rad = nrm(np.sin(an)[:, None] * X + np.cos(an)[:, None] * N); fecha = np.interp(y, [.60, .85, 1.0], [1, .92, .80]); P = ax + X * (((.016 * (1 - e) + e * LX(y) * .74 * dentro) * np.sin(an)) * fecha + .016 * np.sin(4.6 * t * ate + fase) * t ** 1.3)[:, None] + N * (((.016 * (1 - e) + e * LZ(y) * .74 * dentro) * chato(np.cos(an))) * fecha + .012 * np.sin(5.2 * t * ate + fase * 1.7) * t ** 1.3)[:, None]
        mm = max(int(round(m * (w / .028) ** .8)), 3 if pagina else 5); z = np.linspace(-1, 1, mm); b0 = nrm(np.cross(nrm(np.gradient(P, axis=0)), rad)); Rz = P[0] + b0[0] * (z * w * .55)[:, None] - rad[0] * (.010 * z ** 2)[:, None] + tg[0] * (rng.uniform(0, .13, mm) * (u0 > .1) + rng.uniform(0, .03, mm))[:, None]
        g = mecha(None, P, rad, Rz, w, .012, rng, mm, k=(2 if i > 18 else 3 if i % 3 else 4) if not pagina else 2, q=q, so=so, comp=(ate - u0) * tot, onda=.011, curto=.26, abre=.50, solta=.50, ponta=.09, larg=1.35 if pagina else 1.); be = rng.uniform(0, 6.28); lx = (rad @ X)[:, None] * X; fr = np.where(np.cos(an) < 0, .30, 1.15)[:, None]; sopra(g, rng, (lx * .55 + (rad - lx) * fr) * rng.uniform(.6, 1.35) * (.066 if dentro > .9 else .046 if dentro > .5 else .026), N * math.cos(be) * (1 if math.cos(ang) > -.2 else .4) + X * .7 * math.sin(be), rng.uniform(.018, .034), onda=.60, cedo=u0 * tot + .12, largo=.80, rabo=True); g['t'] = u0 + g['m'] / tot; g['tom'] = g['tom'] * (.80 if dentro < .5 else .92 if dentro < .9 else 1.); out.append((g, 3.))
    # the short hair of the dock, lying down its top and its sides
    mm = int(m * (2.4 if pagina else 5)); an = np.linspace(-2.2, 2.2, mm) + rng.uniform(-.1, .1, mm); y0 = .002 + .15 * rng.uniform(0, 1, mm) ** 1.5; L = rng.uniform(.10, .22, mm); P = []; tt = np.linspace(0, 1, 10)
    for t in tt: y = y0 + t * L; ax = ln(y); tg = nrm(ln(y + .01) - ln(np.maximum(y - .01, 0))); N = np.cross(np.tile(X, (mm, 1)), tg); N *= -np.sign(N[:, 2:] + 1e-9); f = y / tot; P.append(ax + np.sin(an)[:, None] * X * (LX(f) * (.86 + .22 * t))[:, None] + np.cos(an)[:, None] * N * (LZ(f) * (.86 + .22 * t))[:, None])
    P = np.stack(P); rad = nrm(P - np.stack([ln(y0 + t * L) for t in tt])); lw = np.full(mm, .0050 * 41 / mm * (1 if pagina else 1.6)); g = fios(P, rad, lw, lw * .5, q, ponta=.3, so=so and (4 if pagina else 7)); g['m'] = (y0[g['fio']] + g['t'] * L[g['fio']]); g['t'] = g['m'] / tot; g['tom'] = rng.uniform(.85, 1.15, mm)[g['fio']]; out.append((g, 3.))
    return _junta(out)
