# romano_a: the Roman cameos, first hand — the gods and the augur (jupiter marte netuno jano minerva plutao vulcano venus vesta augure);
# and the KIT of the Roman figures, modelled in clay in the round (romano_a_barro.c looks at it) and pressed into a cameo: from romano_a import *
#
#   B = Barro(); B.novo('pele')                             a body of clay; everything after melts into it (k), until the next novo(matter)
#   J = pose((0, .95, 0), olha=20, ...)                     a stance in metres of a person of 1.8 m: x right, y up, z to the eye
#   with B.em((x, y, z), R, s): corpo(B, J); cabeca(B, J)   set in the picture's metres (the sheet: .80 × .90)
#   assenta(F, B, MATS, z0, alto)                           pressed into the sheet F: height, colour by height and hollow, polish, metal
import ctypes, hashlib, os, subprocess, sys, tempfile
from contextlib import contextmanager
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *

V = lambda *a: np.array(a, np.float64)
def un(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)
def rad(a): return a * pi / 180
def rx(a): c, s = cos(rad(a)), sin(rad(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(a): c, s = cos(rad(a)), sin(rad(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def ry(a):
    """Turns what looks to the right (+x) toward the eye (+z): 0 right, 90 to us, 180 left."""
    c, s = cos(rad(a)), sin(rad(a)); return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
def giro(olha=0., sobe=0., tomba=0.): return rz(tomba) @ ry(olha) @ rz(sobe)       # (where it looks; the chin up; leaning in the picture)


# ------------------------------ the clay ------------------------------
_LIB = None
def _lib():
    global _LIB
    if _LIB is None:
        fonte = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'romano_a_barro.c')
        so = os.path.join(tempfile.gettempdir(), 'tab-romano-%s.so' % hashlib.md5(open(fonte, 'rb').read()).hexdigest()[:10])
        if not os.path.exists(so):
            t = '%s.%d' % (so, os.getpid())
            subprocess.run(['cc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-pthread', fonte, '-o', t, '-lm'], check=True); os.replace(t, so)
        _LIB = ctypes.CDLL(so)
    return _LIB


class Barro:
    """Rounded pieces, each melting into what its body already is. novo(matter) begins another body, that stands clear of the others."""
    def __init__(self): self.P = []; self.mats = []; self.T = [(np.eye(3), V(0, 0, 0), 1.)]; self.tons = []; self.tom = 1.; self.cadeia = 0
    def novo(self, mat): self.mats.append(mat); return self
    @contextmanager
    def em(self, t=(0, 0, 0), R=None, s=1.):
        R0, t0, s0 = self.T[-1]; self.T.append((R0 @ (np.eye(3) if R is None else R), t0 + R0 @ V(*t) * s0, s0 * s))
        try: yield self
        finally: self.T.pop()
    def onde(self, p): R, t, s = self.T[-1]; return t + R @ np.asarray(p, float) * s     # (where a point falls in the picture)
    def _poe(self, tipo, k, neg, resto, lo, hi):
        q = np.zeros(32, np.float32); q[0], q[1], q[2], q[3] = tipo, len(self.mats) - 1, neg, k
        q[4], q[5], q[6], q[7], q[8], q[9] = lo[0] - k, hi[0] + k, lo[1] - k, hi[1] + k, lo[2] - k, hi[2] + k; q[10:10 + len(resto)] = resto; self.P.append(q); self.tons.append(self.tom); return self
    def cap(self, a, b, ra, rb=None, k=.02, ch=1., n=None, neg=0, sulco=0., cadeia=0):
        """A rod with round ends, tapering. ch < 1: flattened along n."""
        R, t, s = self.T[-1]; a, b = self.onde(a), self.onde(b); rb = ra if rb is None else rb; ra, rb = ra * s, rb * s; k = k * s; d = un(b - a)
        n = V(0, 0, 1) if n is None else R @ np.asarray(n, float)
        n = n - d * (n @ d); n = un(n) if np.linalg.norm(n) > 1e-6 else un(np.cross(d, V(.3, .5, .8))); r = max(ra, rb) * max(1, ch)
        return self._poe(0, k, neg, [*a, *b, ra, rb, ch, *n, sulco, cadeia], np.minimum(a, b) - r, np.maximum(a, b) + r)
    def fio(self, pts, r, k=.01, ch=1., n=None, neg=0, sulco=0.):
        """A rod along points; r: a number, or a run of them from end to end; n: the flat side's way (one, or one a point)."""
        pts = np.asarray(pts, float); m = len(pts); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r))
        self.cadeia += 1
        for i in range(m - 1): self.cap(pts[i], pts[i + 1], r[i], r[i + 1], k, ch, None if n is None else (n if np.ndim(n) == 1 else n[i]), neg, sulco, self.cadeia)
        return self
    def elip(self, c, r, R=None, k=.02, neg=0):
        """An egg: r its three half lengths, R its turn."""
        R0, t, s = self.T[-1]; c = self.onde(c); r = np.asarray(r, float) * s; M = (R0 @ (np.eye(3) if R is None else R)); e = np.sqrt((M ** 2 @ (r ** 2)))
        return self._poe(1, k * s, neg, [*c, *r, *M.T.ravel()], c - e, c + e)
    def caixa(self, c, r, R=None, k=.004, canto=.004, neg=0):
        R0, t, s = self.T[-1]; c = self.onde(c); r = np.asarray(r, float) * s; M = (R0 @ (np.eye(3) if R is None else R)); e = np.abs(M) @ r
        return self._poe(2, k * s, neg, [*c, *r, *M.T.ravel(), canto * s], c - e, c + e)
    def tambor(self, a, b, ra, rb=None, k=.004, canto=.003, neg=0):
        """A drum, a cone, a disc: from a to b."""
        R, t, s = self.T[-1]; a, b = self.onde(a), self.onde(b); rb = ra if rb is None else rb; r = max(ra, rb) * s
        return self._poe(3, k * s, neg, [*a, *b, ra * s, rb * s, canto * s], np.minimum(a, b) - r, np.maximum(a, b) + r)
    def anel(self, c, raio, r, eixo=(0, 0, 1), k=.004, ch=1., neg=0):
        R0, t, s = self.T[-1]; c = self.onde(c); z = un(R0 @ np.asarray(eixo, float)); x = un(np.cross(z, V(.31, .77, .55))); y = np.cross(z, x); e = (raio + r) * s * np.ones(3)
        return self._poe(4, k * s, neg, [*c, raio * s, r * s, 0, *x, *y, *z, ch], c - e, c + e)
    def torno(self, a, eixo, perfil, k=.004):
        """A turned thing: [(height, radius) …] along an axis from a."""
        a, e = np.asarray(a, float), un(eixo)
        for (h0, r0), (h1, r1) in zip(perfil[:-1], perfil[1:]):
            if h1 - h0 > 1e-6: self.tambor(a + e * h0, a + e * h1, max(r0, 1e-4), max(r1, 1e-4), k, min(.002, (h1 - h0) * .3))
        return self

    def olha(self, F):
        """Seen from the front on the sheet F → the depth (−inf where nothing), the body and the piece met."""
        ordem = np.argsort([q[1] for q in self.P], kind='stable'); P = np.ascontiguousarray(np.array(self.P, np.float32)[ordem]); n = F.nx * F.ny
        D = np.empty(n, np.float32); O = np.empty(n, np.int32); Q = np.empty(n, np.int32); p = lambda a: a.ctypes.data_as(ctypes.c_void_p); f = ctypes.c_float
        _lib().olha(p(P), len(P), f(0), f(0), f(F.px), F.nx, F.ny, p(D), p(O), p(Q), 2); s = (F.ny, F.nx); return D.reshape(s), O.reshape(s), Q.reshape(s), np.array(self.tons)[ordem]


def media(a, m, s):
    """A blur that only drinks from inside a mask."""
    m = m.astype(np.float32); return borra(a * m, s, False, False) / np.maximum(borra(m, s, False, False), 1e-3)


# what a matter is: (its light, its hollow, roughness, metal, how much its thin edge lets the field through)
IVORY, IVORY2 = '#f4e6cf', '#b98a62'
MATS = dict(pele=(IVORY, '#c08d64', .40, 0, .30), pano=('#f1e7d6', '#9a8068', .46, 0, .25), sarda=('#b9653a', '#4a1c12', .38, 0, .25), mel=('#d9a464', '#6d3d1c', .40, 0, .25),
            cabelo=('#c98f55', '#4e2814', .42, 0, .2), cinza=('#e4dccb', '#7d6a58', .44, 0, .2), leite=('#a9b9c6', '#4a5b70', .50, 0, .5), ouro=(FOLHA_OURO, '#8a5a1e', .30, 1, 0),
            bronze=('#b98a4e', '#3f2412', .36, 0, 0), ferro=('#8d9099', '#2b2b33', .34, 0, 0), escuro=('#3a2418', '#150c08', .5, 0, 0), olho=('#fbf3e2', '#8f6a50', .30, 0, 0))


def fecha(F, poeira=.25, brilho=.10, foco=(.42, .58), r=.60, sombra=.42, **k):
    """The sheet done: the lamp that falls on its middle, a little dust in the cuts, the edges rubbed; and the four pictures for the bench."""
    d = np.hypot((F.X - foco[0]) * .92, (F.Y - foco[1]) * (.80 if foco[1] > .45 else 1)) / r; l = 1 - sombra * np.clip(suave(.35, 1.30, d), 0, 1)
    F.c = (F.c * (l * (1.06 - .04 * d))[..., None]).astype(np.float32)
    F.gasta('#4a3524', poeira, brilho); return acaba(F, 0, **k)


VARIA = ('aguia', 'cinza', 'cabelo', 'mel', 'folha', 'turquesa', 'cinza', 'escuro2', 'esmeralda', 'verde')     # (matters cut in many small pieces: no two of quite the same tone)
def assenta(F, B, mats=None, z0=.004, alto=.026, alfa=2.2, corta=3., miudo=.9, campo=None, sombra=.5, ref=None, veu=0., cor_veu='#000000'):
    """The clay pressed into the sheet as a cameo cutter does: the great depths made shallow, the small things said again (miudo); the matter pale where it stands
    high, stained in its hollows, thin at its edge. sombra: the shade it lays on what is behind. veu: how far a farther layer sinks into the colour of the air."""
    M = dict(MATS, **(mats or {})); D, O, Q, tons = B.olha(F); m = np.isfinite(D) & (O >= 0)
    if not m.any(): return m
    h, _ = achata(np.where(m, D, -np.inf), F.px, alfa, corta); px = F.px
    fino = h - media(h, m, .012 * px); h = np.maximum(h + miudo * fino, 0); h = h / (ref or np.percentile(h[m], 99.3)); z = z0 + alto * np.minimum(h, 1.15)
    # (the shade it throws, down and to the right: the lamp of a tavern stands at the left)
    if sombra:
        mm = m.astype(np.float32); s = borra(np.roll(np.roll(mm, int(.010 * px), 0), int(.008 * px), 1), .008 * px, False, False) * .75 + borra(mm, .004 * px, False, False) * .5
        s = np.clip(s, 0, 1) * (1 - mm) * sombra; F.c *= (1 - s)[..., None]
    c1 = (z - media(z, m, .0035 * px)) / .0011; c2 = (z - media(z, m, .014 * px)) / .0040; c3 = (z - media(z, m, .045 * px)) / .0080
    t = np.clip(.54 + .30 * np.tanh(c1) + .36 * np.tanh(c2) + .16 * np.tanh(c3), 0, 1); t = t * t * (3 - 2 * t)
    b = borra(m.astype(np.float32), .0035 * px, False, False); fina = np.clip((1 - b) * 2, 0, 1) * m; nomes = [M[n] for n in B.mats]; tom = tons[np.maximum(Q, 0)]
    vr = np.array([n in VARIA for n in B.mats])[np.maximum(O, 0)]; tom = tom * (1 + vr * .20 * (np.modf(np.abs(np.sin(np.maximum(Q, 0) * 12.9898) * 43758.5453))[0] - .5))
    ca = np.array([lin(hexa(n[0])) for n in nomes])[np.maximum(O, 0)]; cb = np.array([lin(hexa(n[1])) for n in nomes])[np.maximum(O, 0)]
    g = lambda i: np.array([n[i] for n in nomes], np.float32)[np.maximum(O, 0)]
    c = (cb + (ca - cb) * t[..., None]) * tom[..., None]; tr = (fina * g(4))[..., None]; c = c + (F.c * .6 + cb * .4 - c) * tr
    if veu: c = c + (lin(hexa(cor_veu)) - c) * veu
    F.z = np.where(m, np.maximum(z, F.z * .0 + z), F.z); F.c = np.where(m[..., None], c, F.c).astype(np.float32); F.r = np.where(m, g(2) + .10 * (1 - t), F.r).astype(np.float32)
    F.m = np.where(m, g(3), F.m).astype(np.float32); F.ultimo = dict(D=D, O=O, m=m, z=z); return m


# ------------------------------ bones: a stance ------------------------------
def ik(a, alvo, l1, l2, polo):
    """Two bones from a to a point: → the joint between, and where the end really comes. polo: which way the joint bends."""
    a, alvo = np.asarray(a, float), np.asarray(alvo, float); d = alvo - a; L = np.linalg.norm(d); L = np.clip(L, abs(l1 - l2) * 1.02 + 1e-4, (l1 + l2) * .999); u = un(d); p = np.asarray(polo, float)
    p = un(p - u * (p @ u)); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); y = sqrt(max(l1 * l1 - x * x, 0)); return a + u * x + p * y, a + u * L
from math import sqrt

MED = dict(tronco=.50, ombro=.195, quadril=.095, braco=.300, ante=.262, coxa=.435, perna=.430)


def pose(q=(0, .96, 0), olha=0., olha_q=None, inclina=0., curva=0., mao_d=None, mao_e=None, cot_d=(0, -1, -.3), cot_e=(0, -1, -.3), pe_d=None, pe_e=None, joe_d=None, joe_e=None, olha_c=None, sobe=0.,
    tomba=0., ombro=1., pescoco=.13):
    """A stance. q: the hips' middle; olha, olha_q: which way the chest and the hips look; inclina: the trunk leaning in the picture (+ to the left), curva: bowed forward;
    mao_*, pe_*: where the wrist and the ankle go; cot_*, joe_*: which way the elbow and the knee point; olha_c, sobe, tomba: the head. Right (d) is the figure's own right."""
    J = dict(q=V(*q)); Rq = giro(olha if olha_q is None else olha_q); Rp = rz(inclina) @ ry(olha) @ rz(-curva); J['Rq'], J['Rp'] = Rq, Rp
    J['f'], J['u'], J['s'] = Rp.T[0] * 1, Rp.T[1] * 1, Rp.T[2] * 1
    J['pe'] = J['q'] + (rz(inclina * .8) @ ry(olha) @ rz(-curva * .7)).T[1] * MED['tronco']; J['c'] = J['pe'] - J['u'] * .19 + J['f'] * .012
    J['Rc'] = giro(olha if olha_c is None else olha_c, sobe, tomba); J['cab'] = J['pe'] + (J['u'] * .6 + J['Rc'].T[1] * .4) * pescoco + J['Rc'].T[0] * .025 + J['Rc'].T[1] * .055
    for l, s in (('d', 1), ('e', -1)):
        o = J['pe'] - J['u'] * .055 + J['s'] * s * MED['ombro'] * ombro; J['o' + l] = o; m = {'d': mao_d, 'e': mao_e}[l]; m = o + V(0, -.5, .02) + J['f'] * .08 if m is None else V(*m)
        if (m - o)[1] > .05: o = o + V(0, .035, 0) + J['s'] * s * -.012; J['o' + l] = o
        J['c' + l], J['m' + l] = ik(o, m, MED['braco'], MED['ante'], {'d': cot_d, 'e': cot_e}[l])
        h = J['q'] - V(0, .045, 0) + Rq.T[2] * s * MED['quadril']; J['h' + l] = h; p = {'d': pe_d, 'e': pe_e}[l]; p = h + V(0, -.85, 0) if p is None else V(*p); j = {'d': joe_d, 'e': joe_e}[l]
        J['j' + l], J['t' + l] = ik(h, p, MED['coxa'], MED['perna'], Rq.T[0] if j is None else j)
    return J


def _quadro(a, b, flex):
    """The frame of a limb: along, the side it bends to, across."""
    t = un(b - a); f = np.asarray(flex, float); f = f - t * (f @ t); f = un(f) if np.linalg.norm(f) > 1e-5 else un(np.cross(t, V(0, 0, 1))); return np.stack([t, f, np.cross(t, f)], 1)


def torso(B, J, larg=1., forte=1., fem=False, k=.035):
    """The trunk: ribs, breast, belly, flanks, the shoulders' yoke."""
    R = J['Rp']; q, c, pe = J['q'], J['c'], J['pe']; at = lambda x, y, z, o=c: o + R @ V(x, y, z); Rq = J['Rq']; aq = lambda x, y, z: q + Rq @ V(x, y, z); L = larg
    B.elip(at(-.005, .0, 0), (.115 * L, .175, .150 * L), R, k); B.elip(aq(-.005, .0, 0), (.110 * L, .115, .150 * L if not fem else .168 * L), Rq, k); m = (q * .5 + c * .5)
    B.elip(m, (.092 * L, .14, .125 * L if not fem else .108 * L), R, .06); B.cap(at(-.03, .13, -.13), at(-.03, .13, .13), .062, k=.04); B.cap(pe - J['u'] * .06, pe + J['u'] * .03, .078, .06, .04)
    for s in (1, -1):
        B.elip(at(-.035, .155, .085 * s), (.045, .040, .10), R @ rx(20 * s), .03); B.elip(at(-.055, .01, .115 * s), (.06, .14, .055), R, .03)   # (the yoke, the back's wing)
        if fem:
            B.elip(at(.085, .015, .068 * s), (.062, .066, .064), R, .022)   # (the breast, that the gown covers)
        else:
            B.elip(at(.078, .055, .068 * s), (.044 * forte, .062, .082), R @ rx(-12 * s), .016)
            for i in range(3): B.elip(at(.093 - .008 * i, -.065 - .062 * i, .036 * s), (.026 * forte, .030, .033), R, .010)
            B.elip(aq(.02, .06, .115 * s), (.075, .07, .045), Rq, .02); [B.elip(at(.045 - .01 * i, -.055 - .038 * i, .108 * s), (.05, .013, .03), R @ rz(-25), .012) for i in range(3)]
        B.elip(aq(-.07, -.03, .07 * s), (.085, .095, .078), Rq, .03)
    return B


def braco(B, J, l, forte=1., k=.016, so=None):
    """An arm from the shoulder to the wrist: the cap of the shoulder that ends in a point on the arm, biceps and triceps with the groove between, the point of the elbow,
    the forearm full under it and dry at the wrist with its two bones. so: 'cima' or 'baixo', only that half."""
    o, c, m = J['o' + l], J['c' + l], J['m' + l]; w = forte * 1.08; A = _quadro(o, c, (m - c) - un(c - o) * ((m - c) @ un(c - o)) + 1e-4); at = lambda t, f, s, a=o, M=A: a + M @ V(t, f, s)
    if so != 'baixo':
        B.cap(at(0, 0, 0), at(.30, 0, 0), .040 * w, .029 * w, k); B.elip(at(.030, .002, 0), (.082 * w, .060 * w, .062 * w), A, k)
        for s in (1, -1): B.cap(at(.05, .010, .030 * s), at(.155, .004, .012 * s), .030 * w, .012 * w, .010)
        B.elip(at(.185, .021 * w, .004), (.080, .028 * w, .031 * w), A, .007); B.elip(at(.145, -.024 * w, .0), (.100, .026 * w, .035 * w), A, .008)
    if so != 'cima':
        reto = abs(un(c - o) @ un(m - c)) > .98; E = _quadro(c, m, A[:, 1] if reto else -(c - o)); af = lambda t, f, s: c + E @ V(t, f, s)
        B.elip(c, (.030 * w, .030 * w, .031 * w), None, k); B.cap(c, af(.262, 0, 0), .029 * w, .0185 * w, .012); B.elip(c + (un(o - c) + un(c - m)) * .013 * w, (.019 * w, .019 * w, .020 * w), None, .012)
        B.elip(af(.066, .012 * w, .012), (.082, .027 * w, .027 * w), E @ rz(-5), .007); B.elip(af(.080, -.011 * w, -.010), (.092, .025 * w, .028 * w), E @ rz(4), .007)
        B.elip(af(.240, 0, 0), (.032, .0165 * w, .0245 * w), E, .012); B.elip(af(.236, -.006, -.021 * w), (.011, .010, .009), E, .010)
    return B


def perna(B, J, l, forte=1., k=.03, pe=True, dedo=None, so=None):
    """A leg: the thigh's three muscles, the knee, the calf, the shin, the foot (its toes toward `dedo`)."""
    h, j, p = J['h' + l], J['j' + l], J['t' + l]; w = forte; fr = un((j - h) - un(p - h) * ((j - h) @ un(p - h)) + J['Rq'].T[0] * .02); A = _quadro(h, j, fr); at = lambda t, f, s: h + A @ V(t, f, s)
    E = _quadro(j, p, fr); ae = lambda t, f, s: j + E @ V(t, f, s)
    if so != 'baixo':
        B.cap(at(.0, 0, 0), at(.43, 0, 0), .080 * w, .050 * w, k); B.elip(at(.19, .028, .0), (.19, .055 * w, .068 * w), A, .02); B.elip(at(.17, -.030, 0), (.18, .052 * w, .062 * w), A, .02)
        [B.elip(at(.335, .022, .030 * s), (.070, .026 * w, .026 * w), A, .014) for s in (1, -1)]
    if so != 'cima':
        B.elip(ae(0, .016, 0), (.040, .036 * w, .038 * w), E, .016); B.cap(j, ae(.42, .0, 0), .046 * w, .027 * w, .02); B.elip(ae(.13, -.032, .012), (.115, .042 * w, .040 * w), E, .016)
        B.elip(ae(.12, -.026, -.018), (.105, .038 * w, .036 * w), E, .016); B.cap(ae(.03, .024, 0), ae(.38, .014, 0), .018, .012, .014)
        if pe: _pe(B, p, un(J['Rq'].T[0] if dedo is None else dedo), un(j - p), w)
    return B


def _pe(B, p, d, cima, w=1.):
    n = un(np.cross(d, cima)); u = np.cross(n, d); at = lambda x, y, z: p + d * x + u * y + n * z
    B.elip(at(-.035, -.050, 0), (.040, .034, .030), np.stack([d, u, n], 1), .02); B.cap(at(-.01, -.012, 0), at(.105, -.058, .004), .036 * w, .026 * w, .02, .9, n)
    B.cap(at(.0, -.066, 0), at(.12, -.070, 0), .024, .024, .016)
    for i in range(5): z = -.030 + .015 * i; B.cap(at(.115 - .006 * i * (i > 1), -.066, z), at(.165 - .011 * i, -.074, z * 1.05), .013 if i else .016, .010 if i else .014, .004)
    return B


def mao(B, p, f, palma, tipo='punho', haste=None, r=.012, e=1.08, abre=1., polegar=1):
    """A hand at the wrist p, along f, its palm looking to `palma`. 'punho': closed round a shaft of radius r that runs along `haste` (→ the middle of the shaft);
    'aberta': the fingers out; 'aponta'; 'cuia': the fingers a little bent, as what carries or gives."""
    f = un(f); n = un(np.asarray(palma, float) - f * (np.asarray(palma, float) @ f)); s = np.cross(f, n) * polegar
    if tipo == 'punho':
        h = un(haste if haste is not None else s); c = p + f * .088 * e; s = h * (1 if h @ s >= 0 else -1); f = un(f - s * (f @ s)); n = un(np.cross(s, f)) * (1 if np.cross(s, f) @ n >= 0 else -1)
        eixo = c + n * (r + .016) * e
        B.elip(p + f * .055 * e, (.052 * e, .022 * e, .042 * e), np.stack([f, n, s], 1), .014); R = (r + .0115) * 1.0
        for i in range(4):
            o = eixo + s * (i - 1.5) * .0205 * e * -1; q = [o + (f * cos(a) + n * sin(a)) * (R + (.004 if j < 2 else .0)) * e for j, a in enumerate(np.linspace(-.95, 3.5, 8))]
            B.fio([p + f * .045 * e + s * (i - 1.5) * -.019 * e, q[0]], [.016 * e, .0125 * e], .008); B.fio(q, [.0128 * e, .0125 * e, .011 * e, .0098 * e], .0022)
        o = eixo + s * .026 * e; B.fio([p + f * .025 * e + s * .030 * e + n * .008, o + s * .010 + (f * -.55 + n * .35) * R * e, o + (f * .15 + n * 1.0) * R * 1.1 * e,
            o + (f * .95 + n * .55) * R * 1.12 * e - s * .008], [.017 * e, .015 * e, .0125 * e, .0100 * e], .006); return eixo
    B.elip(p + f * .052 * e, (.054 * e, .017 * e, .043 * e), np.stack([f, n, s], 1), .012); C = {'aberta': (.10, .16, .12), 'cuia': (.35, .45, .35), 'aponta': (.0, .05, .05)}[tipo]
    for i in range(4):
        L = (.040, .044, .041, .033)[i] * e; a = 0; o = p + f * .092 * e + s * (1.5 - i) * .0205 * e; d0 = un(f + s * (1.5 - i) * .10 * abre); q = [p + f * .06 * e + s * (1.5 - i) * .018 * e, o]
        b = C if not (tipo == 'aponta' and i) else (1.2, 1.5, 1.1)
        for j in range(3): a += b[j] * (1 + .25 * i * (tipo == 'cuia')); o = o + (d0 * cos(a) + n * sin(a)) * L * (1, .72, .55)[j]; q.append(o)
        B.fio(q, [.0135 * e, .0130 * e, .0120 * e, .0105 * e, .0085 * e], .003)
    B.fio([p + f * .018 * e + s * .026 * e, p + f * .055 * e + s * .058 * e + n * .010, p + f * .088 * e + s * .066 * e + n * .020, p + f * .110 * e + s * .062 * e + n * .028],
        [.018 * e, .0150 * e, .0125 * e, .0095 * e], .008); return p + f * .10 * e + n * .02


# ------------------------------ the head (one head is 1 from chin to crown; x forward, y up from the eyes, z to its right) ------------------------------
def cranio(B, nariz=0., corcova=0., testa=0., queixo=0., magro=0., cheio=0., cenho=0., boca=0., fem=False, velho=0., orelha=True, pesc=True, labio=1., olhos=1., sorri=0.):
    """The bare head. nariz: longer; corcova: its hump; testa: the brow's jut; queixo: the chin's; magro, cheio: the cheeks; cenho: the brows drawn down; boca: open; velho: the years."""
    E = lambda c, r, R=None, k=.05, neg=0: B.elip(c, r, R, k, neg); f = 1. if fem else 0.; dois = (1, -1)
    E((-.04, .13, 0), (.42, .36, .325)); E((.13, .16, 0), (.265 + .01 * f, .25, .265), None, .08); E((.12, -.16, 0), (.265, .33, .235), None, .10)
    for s in dois:
        E((.215, -.085, .165 * s), (.115, .075, .085), rz(20), .06); E((.185 - .012 * f, -.235, (.115 - .012 * f) * s), (.13, .15, .10 + .03 * cheio), None, .06 + .02 * f)
        if fem or cheio: E((.13, -.200, .160 * s), (.17, .13, .070 - .012 * f), rz(20), .09)
        if magro: E((.275, -.225, .195 * s), (.10, .11, .05 + .03 * magro), rz(20), .06, 1)
        B.cap((-.03, -.24, .205 * s), (.285, -.425, .055 * s), .072 - .012 * f, .062, .06)
    # (the chin; the muzzle)
    E((.346 - .014 * f + .02 * queixo, -.438 + .012 * f, 0), (.080 - .014 * f, .072 - .008 * f, .092 - .026 * f), None, .05 + .02 * f)
    E((.326 - .006 * f, -.255, 0), (.104, .115, .125 + .004 * f), None, .06 + .02 * f)
    # the brow, the sockets
    j = .020 * testa - .012 * f; ay = -.02 * cenho
    for s in dois:
        B.fio([(.388 + j, .085 + ay * 1.8, .030 * s), (.375 + j, .105 + ay * .4, .100 * s), (.325 + j, .098, .180 * s), (.235, .060, .240 * s)], [.034, .036 - .008 * f, .032 - .008 * f, .022], .060)
        E((.425, -.004, .128 * s), (.082, .050, .080), rz(-6), .050, 1); E((.390, -.03, .070 * s), (.05, .06, .030), None, .04, 1)
        c = V(.300, -.004, .125 * s); E(c, (.080, .076, .080), None, .020)                                                                       # (the ball of the eye under its lids)
    # the nose
    E((.350, -.060, 0), (.080, .150, .058), None, .03); n = .030 * nariz; h = .016 * corcova
    B.fio([(.372 + j * .5, .110, 0), (.408 + j * .3 + h * .4, .040, 0), (.446 + h + n * .4, -.035, 0), (.482 + n, -.108, 0)], [.040, .036, .036, .038], .045)
    E((.478 + n, -.124 - .012 * nariz, 0), (.044, .034, .040), rz(-12), .035)
    for s in dois:
        E((.434 + n * .6, -.142, .046 * s), (.048, .032, .028), rz(-14), .024); E((.452 + n * .6, -.177, .028 * s), (.012, .007, .007), rz(-15), .006, 1)
        if velho or not fem: B.cap((.405, -.150, .088 * s), (.345, -.265, .140 * s), .006 + .005 * velho, .005, .030, neg=1)
    # the mouth
    b = .030 * boca + DB; dx = -.018 - .003 * f; sr = .022 * sorri; w = 1.02 + .1 * sorri; lb = labio * (1.02 if fem else .96)
    B.fio([(.402 + dx, -.252 + sr - DB, -.112 * w), (.438 + dx, -.236 - DB, -.055 * w), (.450 + dx, -.235 - DB, 0), (.438 + dx, -.236 - DB, .055 * w), (.402 + dx, -.252 + sr - DB, .112 * w)],
        [.007, .020 * lb, .022 * lb, .020 * lb, .007], .018)
    B.fio([(.398 + dx, -.262 - b + sr, -.104 * w), (.428 + dx, -.285 - b, -.052), (.431 + dx, -.289 - b, 0), (.428 + dx, -.285 - b, .052), (.398 + dx, -.262 - b + sr, .104 * w)],
        [.007, .024 * lb, .027 * lb, .024 * lb, .007], .018)
    o_ = .030 * boca; m_ = DB + o_ * .5; B.fio([(.405 + dx, -.256 + sr * 1.1 - DB, -.116 * w), (.440 + dx, -.260 - m_, -.045), (.470 + dx, -.261 - m_, 0), (.440 + dx, -.260 - m_, .045), (.405 + dx, -.256 + sr * 1.1 - DB, .116 * w)],
        [.004, .005 + o_ * .7, .0055 + o_ * .9, .005 + o_ * .7, .004], .010, neg=1); E((.460 + dx, -.350 - b, 0), (.050, .022, .07), None, .035, 1)
    if pesc:
        B.cap((-.09, -.20, 0), (-.16, -.95, 0), .205 - .035 * f, .235 - .04 * f, .08)
        [B.cap((-.10, -.18, (.215 - .03 * f) * s), (.05 - .02 * f, -.90, .055 * s), .044 - .012 * f, .040 - .012 * f, .05) for s in dois]
    if pesc and not fem: E((.075, -.60, 0), (.045, .05, .035), None, .06)
    if orelha:
        for s in dois:
            c = V(-.045, -.045, .315 * s); ex = V(-.35, 0, .94 * s); B.elip(c, (.055, .100, .022), ry(20 * s) @ rz(-10), .012)
            B.fio([c + V(.030, -.01, .012 * s), c + V(.035, .06, .014 * s), c + V(-.01, .105, .02 * s), c + V(-.062, .070, .03 * s), c + V(-.060, -.01, .028 * s), c + V(-.025, -.085, .014 * s)],
                [.013, .015, .017, .017, .015, .020], .008); B.elip(c + V(.004, .0, .024 * s), (.024, .045, .016), rz(-10), .010, 1)
    if velho:
        for s in dois: B.fio([(.30, -.115, .215 * s), (.355, -.085, .165 * s), (.395, -.080, .105 * s)], [.004, .008, .005], .012, neg=1)
        for i in range(3):
            B.fio([(.33, .185 + .045 * i, -.17), (.392 - .008 * i, .172 + .048 * i, -.06), (.392 - .008 * i, .172 + .048 * i, .06), (.33, .185 + .045 * i, .17)], [.004, .0075, .0075, .004], .014,
                neg=1)
    if cenho > .4: [B.fio([(.43, .125, .022 * s), (.415, .06, .026 * s)], [.004, .010], .012, neg=1) for s in dois]


def olhos(B, mat='olho', fem=False, fecha=0., mira=0., baixa=0., aberto=1., cenho=0.):
    """The eyes, asked while the head's skin is still the body at work: the almond cut in the lids (fecha: how far shut), the crease over them, then the ball
    with its pupil drilled as the Romans drilled it. mira: to its right (+) or left; baixa: looking down."""
    ab_ = (1 - fecha) * aberto; cs = []; pele_ = B.mats[-1]
    for s in (1, -1):
        c = V(.300, -.004, .125 * s); d = un(V(1, 0, .22 * s)); cs.append((c, d, s)); e = un(np.cross(d, V(0, 1, 0))) * -1; M = np.stack([d, V(0, 1, 0), e], 1)
        if ab_ > .15: B.elip(c + d * .080 + V(0, -.004 - .012 * fecha, 0), (.055, .040 * ab_ * (1.12 if fem else 1), .075), M @ rx(-5 * s), .006, 1)
        else: B.fio([c + (d * cos(t) + e * sin(t)) * .084 + V(0, -.014 * cos(t), 0) for t in np.linspace(-.85, .85, 7)], .005, .006, neg=1)
        B.fio([c + (d * cos(t) + e * sin(t)) * .088 + V(0, .046 * cos(t * 1.25) + .004 - .01 * cenho, 0) for t in np.linspace(-.95, .95, 9)], [.003, .0055, .0055, .003], .014, neg=1)
    if ab_ <= .15: return
    B.novo(mat); iris = []
    for c, d, s in cs:
        B.elip(c, (.070, .070, .070), None, .001); o = un(d + V(0, .02 - baixa * .4, mira * .5 - .10 * s)); a = c + o * .0705; u_ = un(np.cross(o, V(0, 1, 0))); v_ = np.cross(u_, o)
        iris.append((a, np.stack([o, v_, u_], 1)))
    B.novo('iris'); [B.elip(a - M_[:, 0] * .003 + M_[:, 1] * .004, (.007, .031, .031), M_, .001) for a, M_ in iris]
    B.novo('escuro'); [B.elip(a - M_[:, 0] * .0015 + M_[:, 1] * .004, (.008, .0165, .0165), M_, .001) for a, M_ in iris]
    B.novo(pele_)   # (the lids' own edges)
    for c, d, s in cs:
        e = un(np.cross(d, V(0, 1, 0))) * -1; h_ = .040 * ab_ * (1.12 if fem else 1)
        for v, r_, f_ in ((1, .0105, .92), (-1, .0070, .86)):
            B.fio([c + (d * cos(t) + e * sin(t)) * .0755 + V(0, v * h_ * f_ * max(0, 1 - (t / 1.0) ** 2) ** .6 - .004, 0) for t in np.linspace(-1., 1., 13)], [r_ * .5, r_, r_ * .5], .003)


# ------------------------------ cloth: heavy folds, each a rod that hangs from edge to edge ------------------------------
def roda(c, M, a, b, abre=105, n=25):
    """The side that we see of a ring round a body (c: its middle, M: its frame, a: its half depth, b: its half width), from left to right."""
    A, C = M[:, 0] * a, M[:, 2] * b; f0 = atan2(C[2], A[2]); P = [np.asarray(c, float) + A * cos(f0 + t) + C * sin(f0 + t) for t in np.linspace(-rad(abre), rad(abre), n)]; P = np.array(P)
    return P if P[0][0] < P[-1][0] else P[::-1]


def pano(B, linhas, n=16, cheio=1., vario=.35, seed=1, m=16, k=.42, bainha=.02, onda=0., fundo=.42, ritmo=3, quina=.22, solta=.35, pico=1.7):
    """Cloth between rows of points (each row an edge across the folds, from where it hangs to its hem): a soft ground of n broad strips, and on it the ridges of the
    folds — the great ones (one in `ritmo`) from edge to edge, the small ones born and lost on the way (solta). quina: how thin a ridge; k: how it melts (of a fold's width)."""
    g = np.random.default_rng(seed); u = (np.arange(n) + g.uniform(-.30, .30, n)) / (n - 1); u[0], u[-1] = 0, 1; u = np.clip(u, 0, 1); R = []
    for q in linhas:
        q = np.asarray(q, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); s /= max(s[-1], 1e-9)
        R.append(np.stack([np.interp(u, s, q[:, j]) for j in range(3)], 1))
    R = np.array(R); C = np.stack([_curva3(R[:, i], m) for i in range(n)]); t = np.linspace(0, 1, m); T = np.gradient(C, axis=1); S = np.gradient(C, axis=0); N = np.cross(S, T)
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N *= np.sign(N[..., 2:3] + 1e-6); W = np.linalg.norm(S, axis=2); W = np.maximum(W, W.max() * .12); wm = float(np.median(W))
    kk = k * wm * 1.7
    ondas = [np.sin(t * 2 * pi * g.uniform(.6, 1.2) + g.uniform(0, 6)) * onda * t for i in range(n)]
    grande = [(i % ritmo) == 0 or i == n - 1 for i in range(n)]; fim = [bainha * (g.uniform(.45, 1.1) if grande[i] else g.uniform(-.9, .1)) for i in range(n)]
    for i in range(n):   # (the ground)
        P = C[i] - N[i] * (W[i] * .30)[:, None] + S[i] * ondas[i][:, None]
        if bainha: P[-1] = P[-1] + un(T[i, -1]) * fim[i]
        B.fio(P, W[i] * .82 * cheio, kk * .5, .42, N[i])
    for i in range(n):   # (the ridges)
        G = grande[i]; h = fundo * (1. if G else g.uniform(.35, .75)); forma_ = np.ones(m)
        if not G: a, b = g.uniform(-.3, .30), g.uniform(.65, 1.4); forma_ = np.clip(np.sin(np.clip((t - a) / (b - a), 0, 1) * pi), 0, 1) ** .6 if solta else forma_
        P = C[i] + N[i] * (W[i] * (h * forma_ - .16))[:, None] + S[i] * (ondas[i] + g.uniform(-.12, .12))[:, None]
        r = W[i] * quina * (1.35 if G else 1.) * g.uniform(1 - vario * .5, 1 + vario * .5) * (.45 + .55 * forma_) * np.interp(t, [0, .12, .85, 1], [.75, 1, 1.05, 1.35])
        if bainha: P[-1] = P[-1] + un(T[i, -1]) * (fim[i] + .10 * bainha)
        B.fio(P, r, kk, pico, N[i])
    return C


# the hair
DB = .024                                                                # (how much lower the mouth stands: a third of the way from the nose to the chin)
SK = V(-.04, .13, 0); SR = V(.44, .385, .350)
def expressao(B, sob='cabelo', nariz=0., corcova=0., testa=0., queixo=0., magro=0., cheio=0., cenho=0., boca=0., fem=False, velho=0., sorri=0., **k):
    """What gives a face its word: the brows in the hair's own colour, the lips in a warmer stone. The same measures the skull was asked with."""
    j = .020 * testa - .012 * (1. if fem else 0.); ay = -.02 * cenho; d = (.036, .011) if fem else (.032, .017); B.novo(sob)
    for s in (1, -1):
        B.fio(_curva3([(.394 + j + d[0], .092 + ay * 1.6, .040 * s), (.380 + j + d[0], .120 + ay * .5, .100 * s), (.330 + j + d[0] * 1.5, .118 + ay * .2, .178 * s),
            (.245 + d[0] * 1.6, .078, .245 * s)], 11), np.array([.8, 1.2, .9, .3]) * d[1], .004, .8)
    dx = -.018 - (.003 if fem else 0); b = .030 * boca + DB; sr = .022 * sorri; w = 1.0 + .1 * sorri; lb = 1.0 if fem else .94; B.novo('labio')
    B.fio(_curva3([(.405 + dx, -.252 + sr - DB, -.108 * w), (.441 + dx, -.238 - DB, -.055 * w), (.451 + dx, -.242 - DB, 0), (.441 + dx, -.238 - DB, .055 * w), (.405 + dx, -.252 + sr - DB, .108 * w)], 11),
        np.array([.005, .019 * lb, .019 * lb, .019 * lb, .005]), .004)
    B.fio(_curva3([(.402 + dx, -.263 - b + sr, -.098 * w), (.432 + dx, -.284 - b, -.052), (.435 + dx, -.288 - b, 0), (.432 + dx, -.284 - b, .052), (.402 + dx, -.263 - b + sr, .098 * w)], 11),
        np.array([.005, .022 * lb, .026 * lb, .022 * lb, .005]), .004)


def coroa(B, mat='ouro', folga=.12, alto=.14, n=13):
    """A fillet with its rays, each ending in a bead."""
    B.novo(mat); P = _curva3([na_cabeca(q, folga) for q in ((-.16, .20, -.36), (.10, .27, -.33), (.29, .35, -.17), (.35, .39, 0), (.29, .35, .17), (.10, .27, .33), (-.16, .20, .36))], n * 3)
    B.fio(P, .022, .003); B.fio(P + V(0, .030, 0), .010, .003)
    for i in range(1, n * 3, 3):
        d = un(un(P[i] - SK) + V(0, 1.1, 0)); h = alto * (.7 + .5 * sin(pi * i / (n * 3))); B.fio([P[i], P[i] + d * h], [.019, .009], .003); B.elip(P[i] + d * h, (.018, .018, .018), None, .002)


def bandos(B, mat='mel', r=.056, seed=1):
    """A woman's hair at the brow: parted, and drawn in waves along the forehead to behind the ears."""
    B.novo(mat); H = _curva3([(.350, .385, .008), (.352, .320, .085), (.300, .215, .205), (.190, .095, .290), (.065, .010, .322), (-.06, -.08, .315), (-.20, -.14, .26)], 21)
    for i in range(3, -1, -1):
        for s in (1, -1):
            q = [na_cabeca(p * V(1, 1, s) + V(-.055 * i, .035 * i, 0), .035 + .045 * (i > 0) + .015 * i) for p in H]
            mecha(B, q[::2], r * (1.05 if i else .95), .020, i + 1, .66, .006, None, 0, 1, 25, 1.3 * i + s, .40, corpo_=(.7, 1, 1, .95, .7), vezes=2.6)


def na_cabeca(p, folga=0.): d = (np.asarray(p, float) - SK) / SR; return SK + d / max(np.linalg.norm(d), 1e-9) * SR * (1 + folga)
def normal(p): return un((np.asarray(p, float) - SK) / SR ** 2)


def caracol(B, p, n, r, t, g=0., voltas=1.15, s=1, k=.006, sobe=.5, sulco=0.):
    """One snail curl: a rod that winds in on itself, its middle standing up and drilled."""
    n = un(n); a = un(np.cross(n, V(0, 1, .1) if abs(n[1]) < .9 else V(1, 0, 0))); b = np.cross(n, a); m = 13
    q = [p + (a * cos(g + s * 2 * pi * voltas * u) + b * sin(g + s * 2 * pi * voltas * u)) * (r * (1 - u * .72)) + n * r * sobe * u for u in np.linspace(0, 1, m)]
    B.fio(q, [t * 1.05, t, t * .8], k, .85, n, sulco=sulco)
    B.elip(p + n * r * (.55 + sobe), (r * .20, r * .20, r * .20), None, .004, 1)


def mecha(B, q, r, onda=.0, seed=0, ch=.62, k=.006, n=None, enrola=0., s=1, m=15, fase=0., sulco=.42, corpo_=(.45, .95, 1., .80, .30), vezes=1.15):
    """A lock along points: it swells and thins, waves, is parted in strands (sulco), and may wind up at its end (enrola: the curl's size)."""
    P = _curva3(q, m); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    N = np.array([normal(p) for p in P]) if n is None else np.broadcast_to(un(n), P.shape); L = np.cross(T, N); u = np.linspace(0, 1, m)
    P = P + L * (np.sin(u * 2 * pi * vezes + fase) * onda * (.25 + .75 * u))[:, None]; w = np.interp(u, np.linspace(0, 1, len(corpo_)), corpo_) * r
    if enrola:
        w = np.maximum(w, .52 * r * (u > .5)); a = L[-1] * s; g = np.linspace(0, 2 * pi * 1.1, 13); R = enrola * (1 - .70 * g / g[-1]); c = P[-1] + a * enrola
        Q = c - a * (np.cos(g) * R)[:, None] + T[-1] * (np.sin(g) * R)[:, None] + N[-1] * (g / g[-1] * enrola * .5)[:, None]; P = np.vstack([P, Q[1:]])
        w = np.concatenate([w, np.linspace(.55, .34, 12) * r]); N = np.vstack([N, np.repeat(N[-1:], 12, 0)])
    B.fio(P, w, k, ch, N, sulco=sulco); return P


def _curva3(q, m):
    q = np.asarray(q, float); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); t /= t[-1]
    from scipy.interpolate import CubicSpline, PchipInterpolator
    return (CubicSpline(t, q, axis=0, bc_type='natural') if len(q) > 2 else PchipInterpolator(t, q, axis=0))(np.linspace(0, 1, m))


def _linha(p):
    """Is a point of the skull under the hair? Above the brow, round the temple, before the ear and behind it to the nape."""
    x, y, z = p; return y > np.interp(x, [-.50, -.30, -.12, -.02, .06, .20, .33, .42], [-.32, -.36, -.20, .06, -.02, .12, .27, .315])


def _touca(B, k=.02): B.elip(SK + V(-.055, .015, 0), SR * V(.96, 1.0, .985), None, k)


def cachos(B, r=.068, t=.026, n=170, seed=1, alto=.03):
    """A head of short drilled curls."""
    g = np.random.default_rng(seed); ga = pi * (3 - sqrt(5)); _touca(B)
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; a = ga * i; d = V(cos(a) * sqrt(1 - y * y), y, sin(a) * sqrt(1 - y * y)); p = SK + d * SR * (1 + alto)
        if _linha(p) and _linha(p - V(.0, .02, 0)): caracol(B, p + g.normal(0, .006, 3), normal(p), r * g.uniform(.85, 1.15), t, g.uniform(0, 6.3), 1.15, 1 if i % 2 else -1, sulco=.30)


def fluxo_mane(p):
    """How a god's mane runs: up and back from the brow, over the temples, down behind the ears."""
    f = float(suave(.12, .34, p[0])) * float(suave(.05, .22, p[1])); return V(-.75, -.62 + 1.55 * f, .30 * np.sign(p[2]) * (1 - f))
def fluxo_curto(p): d = p - V(-.16, .50, 0); return V(d[0] * 1.1 + .1, d[1] - .10, d[2])      # (cut short: from the crown to every side, over the brow in commas)
def fluxo_vento(v=(-1., .15, 0)): return lambda p: V(*v) + V(0, .5 * float(suave(.15, .36, p[0])), 0)


def pelo(B, fluxo=fluxo_curto, comp=.24, r=.044, onda=.018, enrola=.030, n=120, seed=1, folga=(.0, .13), cai=1., linha=_linha, sulco=.42):
    """Hair in locks laid like tiles: each starts under the one above it and lies over the one below; it follows `fluxo` on the skull, and off the skull it hangs."""
    g = np.random.default_rng(seed); ga = pi * (3 - sqrt(5)); _touca(B)
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; a = ga * i; p = SK + V(cos(a) * sqrt(1 - y * y), y, sin(a) * sqrt(1 - y * y)) * SR
        if not linha(p): continue
        L = comp(p) if callable(comp) else comp; L *= g.uniform(.82, 1.2); passo = L / 4; q = [na_cabeca(p, folga[0])]; v = None; jit = g.normal(0, .16, 3)
        for j in range(1, 5):
            o = q[-1]; d = np.asarray(fluxo(o), float) + jit
            if o[1] > -.16 + .10 * (o[0] > -.1):
                m = normal(o); d = un(d - m * (d @ m)); v = d if v is None else un(v * .35 + d); q.append(na_cabeca(o + v * passo, folga[0] + (folga[1] - folga[0]) * (j / 4) ** .8))
            else: v = un((v if v is not None else V(-.1, -1, 0)) * .5 + V(-.12, -1., .12 * np.sign(o[2])) * cai); q.append(o + v * passo)
        mecha(B, q, r * g.uniform(.85, 1.2), onda, 0, .62, .005, None, enrola * g.uniform(.75, 1.2), 1 if i % 2 else -1, 13, g.uniform(0, 6), sulco)


def curto(B, seed=1, **k): pelo(B, **dict(dict(comp=.20, r=.042, onda=.010, enrola=.0, n=140, seed=seed), **k))
def juba(B, seed=1, comp=1., **k):
    pelo(B, **dict(dict(fluxo=fluxo_mane, comp=lambda p: comp * (.30 + .22 * float(suave(.25, -.15, p[1]))), r=.052, onda=.026, enrola=.040, n=110, folga=(.01, .20), seed=seed), **k))


BK, BR = V(.105, -.215, 0), V(.300, .310, .265)


def barba(B, comp=1., seed=1, n=150, r=.034, enrola=.030, bigode=1., onda=.014, frente=.25):
    """A beard of wound locks, laid as the hair is, longer to the chin; and the moustache that parts under the nose."""
    g = np.random.default_rng(seed + 50); ga = pi * (3 - sqrt(5)); B.elip((.135, -.345, 0), (.235, .155, .215), None, .05); B.elip((.315, -.46, 0), (.085, .09, .10), None, .05)
    [B.cap((-.02, -.10, .245 * s), (.10, -.33, .215 * s), .035, .06, .05) for s in (1, -1)]
    nn = lambda p: un((p - BK) / BR ** 2); no = lambda p, f: BK + (p - BK) / np.linalg.norm((p - BK) / BR) * (1 + f)
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; a = ga * i; p = BK + V(cos(a) * sqrt(1 - y * y), y, sin(a) * sqrt(1 - y * y)) * BR; z = abs(p[2])
        if p[0] < -.06 or p[1] > np.interp(p[0], [-.06, .02, .18, .28, .36, .42], [.02, .0, -.20, -.27, -.325, -.35]): continue
        c = float(suave(-.05, .38, p[0])); L = (.10 + .16 * c) * comp * g.uniform(.82, 1.2); q = [no(p, .02)]; v = V(.10 + frente * c, -1., .16 * np.sign(p[2]) * (1 - c)) + g.normal(0, .13, 3)
        for j in range(1, 4): o = q[-1]; q.append(o + un(v * V(1 - .25 * j, 1, 1)) * L / 3 + nn(p) * V(1, .3, 1) * (.020 if j == 1 else .006))
        mecha(B, q, r * g.uniform(.85, 1.2) * (.85 + .3 * c), onda, 0, .66, .005, nn(p) * V(1, .4, 1), enrola * g.uniform(.8, 1.2), 1 if i % 2 else -1, 11, g.uniform(0, 6))
    if bigode:
        for s in (1, -1):
            for d in (1, 0):
                mecha(B, [(.448, -.200 - .014 * d, .014 * s), (.434, -.232 - .016 * d, .070 * s), (.375, -.290 - .024 * d, .140 * s), (.330, -.385 - .05 * d, .175 * s)], .032 * bigode, .004, 0, .8,
                    .008, un(V(1, .3, .6 * s)), .022, -s, 12, sulco=.35)


def coque(B, seed=1, n=9, r=.050, diadema=None, no=(-.50, .04), solto=1, onda=.020, tranca=0):
    """A goddess's hair: parted in the middle, drawn back in waves over the ears to a knot; a lock or two let down on the neck."""
    g = np.random.default_rng(seed); _touca(B); fim = V(no[0] + .05, no[1], 0)
    H = _curva3([(.345, .375, .012), (.355, .300, .075), (.300, .200, .200), (.180, .100, .290), (.06, .020, .322), (-.04, -.09, .325), (-.13, -.20, .29)], 41)
    for s in (1, -1):
        for i in range(n):
            f = i / (n - 1); a = na_cabeca(H[int(f * 40)] * V(1, 1, s), .015); m1 = na_cabeca(SK + V(.17 - .24 * f, np.interp(f, [0, .5, 1], [.36, .20, -.19]), (.10 + .26 * f) * s), .10 - .02 * f)
            m2 = na_cabeca(SK + V(-.24, np.interp(f, [0, .5, 1], [.32, .12, -.22]), (.08 + .18 * f * (1 - .4 * f)) * s), .08)
            mecha(B, [a, m1, m2, fim + V(0, .05 * (1 - 2 * f), .03 * s)], r * g.uniform(.95, 1.12) * (1.15 if i == n - 1 else 1), onda, i, .62, .005, None, 0, 1, 18, f * 5, .45,
                corpo_=(.8, 1, 1, .9, .6), vezes=1.8)
    c = V(no[0], no[1], 0); B.elip(c, (.10, .11, .11), None, .01)
    for i in range(6):
        a = 2 * pi * i / 6; Q = np.array([V(.06 - .17 * u, cos(a + u * 2.4) * .130 * sin(.35 + u * 2.4), sin(a + u * 2.4) * .130 * sin(.35 + u * 2.4)) for u in np.linspace(0, 1, 11)])
        B.fio(c + Q, [.036, .046, .034], .005, .7, Q + 1e-4, sulco=.42)
    if solto:
        for s in (1, -1):
            mecha(B, [(-.13, -.16, .295 * s), (-.17, -.38, .28 * s), (-.09, -.62, .24 * s), (-.02, -.84, .21 * s)], .036, .030, 1, .66, .006, V(.2, .1, s), .032, s, 17)
            mecha(B, [(-.16, -.18, .275 * s), (-.23, -.42, .26 * s), (-.18, -.70, .23 * s)], .030, .028, 1, .66, .006, V(.2, .1, s), .028, -s, 15, 2.)
    if diadema: tiara(B, diadema)


def tiara(B, mat='ouro', folga=.15, alto=.095, raio=1.):
    """A diadem over the brow, with its beads and its little palms."""
    B.novo(mat); P = np.array([na_cabeca(p, folga) for p in _curva3([(-.16, .22, -.36), (.10, .30, -.33), (.29, .39, -.17), (.35, .44, 0), (.29, .39, .17), (.10, .30, .33), (-.16, .22, .36)], 41)])
    for i in range(41):
        u = i / 40; h = .020 + alto * sin(pi * u) ** 2; up = un(un(P[i] - SK) + V(0, .6, 0)); n_ = normal(P[i]); B.cap(P[i], P[i] + up * h, .020, .013, .006, .7, n_)
        if i % 4 == 0: B.elip(P[i] + up * (h + .012), (.016, .016, .016), None, .004); B.elip(P[i] + up * h * .45 + n_ * .016, (.011, .011, .011), None, .003)
    B.fio(P, .017, .003); B.fio(P + np.array([normal(p) for p in P]) * .004 - V(0, .022, 0), .010, .003)


def louro(B, mat='ouro', folga=.12, n=13, seed=1):
    """A wreath of laurel round the head, open over the brow."""
    B.novo(mat)
    for s in (1, -1):
        for i in range(n):
            f = i / (n - 1); az = .16 + f * 2.75; p = na_cabeca(SK + V(cos(az) * .42, .175 - .16 * f, s * sin(az) * .36), folga)
            q = na_cabeca(SK + V(cos(az - .28) * .42, .175 - .16 * (f - .10) + .05, s * sin(az - .28) * .36), folga + .05)
            for k in (1, -1):
                d = un(q - p); u = un(np.cross(d, normal(p))) * k; e = p + d * .105 + u * .060 + normal(p) * .02; B.cap(p, (p + e) / 2 + normal(p) * .012, .012, .030, .010, .35, normal(p))
                B.cap((p + e) / 2 + normal(p) * .012, e, .030, .004, .010, .35, normal(p))
    [B.elip(na_cabeca(V(.40, .33, .02 * k), folga + .02), (.022, .022, .022)) for k in (1, -1)]


# ------------------------------ what they wear ------------------------------
def tunica(B, J, mat='pano', ate=.46, abre=(.19, .24), n=15, seed=1, larg=1., manga=.5, cinto='ouro', fem=False, bainha=.02, sopro=(0, 0, 0), cint=.13, pernas='', broche='ouro', decote=.05,
    forca=None, pele='pele'):
    """A tunic pinned at the shoulders, girt, its skirt falling `ate` metres under the hips (abre: how deep and how wide its hem stands). The body shows its weight under it:
    from pin to pin the cloth falls in hollow folds, then down to the girdle, over which it hangs a little. sopro: the wind on the hem; pernas: the legs felt under the skirt."""
    Rq, q, c, pe, f_, u_, s_ = J['Rq'], J['q'], J['c'], J['pe'], J['f'], J['u'], J['s']; cc = q + u_ * cint; L = larg; H = np.linalg.norm(pe - cc); g = np.random.default_rng(seed)
    larg_ = lambda h: np.interp(h / H, [0, .13, .45, .80, 1], [.105, .165, .178, .158, .146]) * L
    fundo_ = lambda h: np.interp(h / H, [0, .13, .45, .72, 1], [.070, .108, .172 if fem else .150, .140, .124]) * L
    surf = lambda h, a, d=0.: pe - u_ * h + (q - pe - (q - pe) @ u_ * u_) * (h / H) * .8 + f_ * (fundo_(h) + d) * cos(a) + s_ * (larg_(h) + d) * sin(a)
    forca = forca or (.86 if fem else 1.02); B.novo(pele); B.cap(pe - u_ * .07, pe + u_ * .02, .080, .062, .04); B.elip(c + u_ * .13 + f_ * .01, (.085, .075, .11 * L), J['Rp'], .05); B.novo(mat)
    torso(B, J, .97 * L, .7, fem); B.elip(pe + f_ * .105 + u_ * .010, (.085, .050 + decote, .080), J['Rp'], .02, 1)
    ab = rad(60); baixo = []
    for i in range(5):   # (from pin to pin)
        t = np.linspace(-1, 1, 15); sag = decote + .012 + .036 * i + g.uniform(-.006, .006); y = .030 + sag * (1 - np.abs(t) ** 1.8)
        P = [surf(y[j], ab * t[j] * (1 + .05 * i), .006) for j in range(15)]; B.fio(P, np.interp(np.abs(t), [0, .8, 1], [.013, .010, .005]) * (1.05 if i % 2 == 0 else .75), .012, 1.4, f_)
    t = np.linspace(-1, 1, 21); y0 = .052 + (.13 + decote) * np.maximum(0, 1 - np.abs(t * 100 / 66) ** 2)   # (from there to the girdle: one cloth, that blouses over it)
    fila = lambda f, d: [surf(y0[j] + (H - y0[j]) * f, t[j] * rad(100), d) for j in range(21)]
    pano(B, [fila(0, -.004), fila(.35, .008), fila(.80, .026), fila(.97, .020), fila(1.05, -.004)], n + 2, seed=seed + 7, bainha=0, vario=.6, ritmo=3, fundo=.40, quina=.20)
    if ate:
        b = V(*sopro); base = q - V(0, ate, 0) + b
        [B.fio(_curva3([J['h' + l] + V(0, .04, 0), J['h' + l] * .4 + J['j' + l] * .6 + V(0, 0, .02), J['j' + l], J['j' + l] * .5 + J['t' + l] * .5 - V(0, 0, .01), J['t' + l] + V(0, .05, 0)], 9),
            [.076 * L, .076 * L, .054, .044, .026], .11) for l in pernas]
        pano(B, [roda(cc, Rq, .118 * L, .142 * L), roda(q - V(0, .03, 0), Rq, .158 * L, .195 * L), roda(q * .45 + base * .55 - b * .25, Rq, (.16 + abre[0]) / 2, (.20 + abre[1]) / 2),
            roda(base, Rq, *abre)], n, seed=seed + 1, bainha=bainha, onda=.006, vario=.5, ritmo=3)
    if manga:
        for l, s in (('d', 1), ('e', -1)):
            o, k = J['o' + l], J['c' + l]; e = o + (k - o) * manga; E = _quadro(o, k, V(0, .2, 1)); E = np.stack([E[:, 1], -E[:, 0], E[:, 2]], 1); B.novo(mat)
            B.elip(o + (k - o) * .08, (.100 * forca, .080 * forca, .082 * forca), E, .03); B.cap(o + (k - o) * .10, o + (k - o) * max(manga - .20, .12), .078 * forca, .080 * forca, .04)
            B.cap(o + u_ * .01, pe - u_ * .05 + s_ * s * .09, .062, .052, .04); H_ = roda(e, E, .088 * forca, .096 * forca, 125, 11); top = o + u_ * .078 * forca - s_ * s * .012 + f_ * .015
            for i, h in enumerate(H_):
                m_ = top * .5 + h * .5; m_ = m_ + un(m_ - (o * .5 + e * .5)) * .022
                B.fio(_curva3([top, m_, h + un(k - o) * g.uniform(-.004, .006)], 9), [.007, .010 if i % 2 else .014, .009 if i % 2 else .012], .012, 1.7, un(m_ - (o + e) / 2))
            B.novo(mat); B.fio(_curva3(H_ + un(k - o) * .004, 31), .0115 * forca, .008, .8, un(k - o))
            if broche: B.novo(broche); B.elip(top + V(0, 0, .012) + f_ * .01, (.018, .018, .014)); B.anel(top + V(0, 0, .014) + f_ * .01, .019, .0045, un(f_ + V(0, .3, .6)))
    if cinto: B.novo(cinto); r = roda(cc, Rq, .182 * L, .210 * L, 110); B.fio(r, .013, .002, .6, V(0, 0, 1)); B.fio(r + V(0, .016, .0), .005, .001); B.fio(r - V(0, .016, .0), .005, .001)


def veu(B, mat='pano', orla=None, frente=52, desce=1.05, folga=1.16, n=10, seed=1, solta=.32):
    """A veil over the head, in the head's own measures: it stands off the brow, and its folds, side by side with its edge, fall behind the cheek to the shoulders and down the back."""
    g = np.random.default_rng(seed); B.novo(mat); R = SR * folga; K = SK + V(-.03, .02, 0); arco = []
    for i in range(n):
        u = i / (n - 1); a = rad(frente + (176 - frente) * u ** 1.05); w = 1 + .035 * (i % 3 == 0) + g.uniform(-.008, .012); off = .10 - 1.05 * u; P = []
        for s in (-1, 1):
            X = []
            for x in np.linspace(0, rad(80), 7): d = un(V(cos(a) * cos(x) + off * sin(x) ** 1.5, sin(a) * cos(x) - .10 * sin(x), s * sin(x) * (1 - .45 * u))); X.append(K + d * R * w)
            e = X[-1]; X += [V(e[0] - .03 - .14 * u, -.45, s * (.385 - .10 * u)), V(e[0] - .04 - (.10 + solta) * u, -desce, s * (.46 - .06 * u))]; P.append(X)
        arco.append(np.array(P[0][::-1] + P[1][1:]))
    B.elip(K + V(-.05, 0, 0), R * V(.95, .98, .98), None, .02); B.caixa(K + V(.50 + .02, -.18, 0), (.42, .62, .6), rz(frente - 78), .02, .03, 1)
    B.cap((-.22, -.05, 0), (-.34 - solta * .5, -desce, 0), .33, .36, .06)
    for i, P in enumerate(arco): B.fio(_curva3(P, 33), (.046 if i % 3 == 0 else .032) if i else .034, .045, 1.5, (0, 0, 0) if 0 else None)
    if orla: B.novo(orla); B.fio(_curva3(arco[0] + V(.012, .012, 0), 33), .022, .004)


def couraca(B, J, mat='bronze', orla='ouro', larg=1.):
    """A moulded breastplate: the body's own muscles in metal, its edges gold; the straps under it are `tiras`."""
    B.novo(mat); torso(B, J, 1.10 * larg, 1.25); M = J['Rp']; B.novo(orla); a = roda(J['pe'] - J['u'] * .055, M, .100, .125, 100); t = np.linspace(-1, 1, len(a))
    B.fio(a - J['u'] * (.045 * np.exp(-(t / .5) ** 2))[:, None] + M[:, 0] * .02, .009, .002)
    b = roda(J['q'] + J['u'] * .02, J['Rq'], .140 * larg, .175 * larg, 100); B.fio(b - V(0, 1, 0) * (.030 * np.cos(np.linspace(-1.5, 1.5, len(b))))[:, None], .010, .002)


def tiras(B, J, mat='sarda', orla='ouro', comp=.24, n=13, larg=1., duas=True):
    """The leather straps under a breastplate, each with its gold end."""
    for k in range(2 if duas else 1):
        c = comp * (1 - .38 * k); r0 = roda(J['q'] + J['u'] * (.0 + .012 * k), J['Rq'], (.120 + .018 * k) * larg, (.160 + .016 * k) * larg, 110, n)
        r1 = roda(J['q'] - V(0, c, 0), J['Rq'], (.185 + .012 * k) * larg, (.225 + .012 * k) * larg, 110, n); B.novo(mat)
        for i in range(n):
            a, b = r0[i], r1[i]; nn = un(np.cross(r1[min(i + 1, n - 1)] - r1[max(i - 1, 0)], a - b)); nn = nn * np.sign(nn[2] + 1e-6); w = np.linalg.norm(r1[1] - r1[0]) * .5 if 0 < i < n - 1 else .02
            w = max(np.linalg.norm(r1[min(i + 1, n - 1)] - r1[max(i - 1, 0)]) * .27, .016); B.fio([a, a * .5 + b * .5 + nn * .008, b], [w * .8, w, w], .002, .35, nn); B.novo(orla) if 0 else None
        B.novo(orla)
        for i in range(n):
            a, b = r0[i], r1[i]; w = max(np.linalg.norm(r1[min(i + 1, n - 1)] - r1[max(i - 1, 0)]) * .27, .016); nn = un(np.cross(r1[min(i + 1, n - 1)] - r1[max(i - 1, 0)], a - b))
            nn = nn * np.sign(nn[2] + 1e-6); B.elip(b + un(a - b) * .004 + nn * .006, (w * .62, w * .62, w * .4), None, .002)
            B.fio([b + un(a - b) * .035 + nn * .010 + un(r1[-1] - r1[0]) * w * .7 * s for s in (-1, 1)], .004, .001)


def capa(B, linhas, mat='vinho', n=15, seed=1, **k): B.novo(mat); return pano(B, linhas, n, seed=seed, **dict(dict(bainha=.03, onda=.02, vario=.6, ritmo=3, m=18, fundo=.45), **k))


def elmo(B, mat='ouro', crina='vinho', viseira=.0, alto=1., e=1.):
    """A helmet pushed back from the face, in the head's own measures: the bowl, the brow's edge, the neck guard, the cheek pieces turned up, the crest of horsehair."""
    with B.em(SK * (1 - e), None, e):
        B.novo(mat); B.elip(SK + V(-.03, .05, 0), SR * V(1.10, 1.06, 1.10), None, .01); B.caixa((.34, -.38, 0), (.34, .42, .6), rz(-16), .015, .02, 1)
        B.caixa((.10, -.42, 0), (.6, .34, .6), rz(2), .02, .02, 1)
        P = _curva3([(-.20, -.14, .37), (.0, -.07, .385), (.18, .10, .345), (.36, .24, .19), (.43, .285, 0), (.36, .24, -.19), (.18, .10, -.345), (.0, -.07, -.385), (-.20, -.14, -.37)], 33)
        B.fio(P, .022, .01); B.fio(P + V(.0, .055, 0), .010, .004)
        B.fio([(-.20, -.14, .36), (-.42, -.16, .20), (-.50, -.18, 0), (-.42, -.16, -.20), (-.20, -.14, -.36)], .034, .03)
        B.fio([(-.22, -.20, .34), (-.50, -.26, .20), (-.60, -.29, 0), (-.50, -.26, -.20), (-.22, -.20, -.34)], .018, .03)
        for s in (1, -1):
            caracol(B, V(.02, .17, .395 * s), V(0, .1, s), .085, .018, 0, 1.4, s, .004)
            B.fio(_curva3([(.38, .30, .12 * s), (.26, .40, .27 * s), (.02, .42, .33 * s), (-.20, .34, .31 * s)], 12), .010, .004)
        h = alto; B.fio(_curva3([(.34, .47, 0), (.10, .60, 0), (-.22, .56, 0), (-.46, .34, 0), (-.54, .08, 0)], 15), .030, .01, .8, (0, 0, 1)); B.novo(crina); g = np.random.default_rng(3)
        A = _curva3([(.34, .48, 0), (.10, .62, 0), (-.22, .58, 0), (-.48, .36, 0), (-.56, .08, 0)], 41); T = np.gradient(A, axis=0)
        for i in range(41):
            for z in (-.03, .0, .03):
                t = un(T[i]); n_ = V(-t[1], t[0], 0) * (-1 if -t[1] * 0 + t[0] > 0 else 1); n_ = V(t[1], -t[0], 0); n_ = n_ if n_ @ (A[i] - V(-.05, .1, 0)) > 0 else -n_; u = i / 40
                c = h * (.20 + .06 * sin(pi * u) + .10 * u); d = un(n_ + t * (.35 + .4 * u))
                B.fio(_curva3([A[i] + V(0, 0, z), A[i] + d * c * .55 + V(0, 0, z * 1.6), A[i] + un(d + t * .5) * c + V(0, 0, z * 1.1)], 6), np.array([.030, .034, .014]), .004, .7, V(0, 0, 1),
                    sulco=.4)


# ------------------------------ wings and eagles ------------------------------
def plumas(B, c, r, R, fluxo, n=70, L=.10, w=.035, seed=1, onde=None, k=.003, fora=.02):
    """Small feathers laid like tiles over an egg (c, r, R), running along `fluxo`."""
    ga = pi * (3 - sqrt(5)); g = np.random.default_rng(seed); r = np.asarray(r, float); f = R.T @ np.asarray(fluxo, float)
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; a = ga * i; u = V(cos(a) * sqrt(1 - y * y), y, sin(a) * sqrt(1 - y * y)); p = u * r
        if (R @ p)[2] < -.02 * r[2] or (onde and not onde(c + R @ p)): continue
        m = un(p / r ** 2); d = f - m * (f @ m); q = [p * .985]
        if np.linalg.norm(d) < .15: continue
        for j in (1, 2): e = q[-1] + un(d) * L * .5; e = e / np.linalg.norm(e / r) * (1 + fora * j); q.append(e)
        B.fio([c + R @ e for e in q], [w * .7, w, w * .55], k, .40, R @ m, sulco=.25)


def asa(B, S, W, T, a, comp, n=(8, 9), z=(0, 0, 0), larg=1., s=1, k=.0025, curva_=.12, camadas=((1., 0, 1.), (.52, .022, 1.05), (.28, .040, 1.0)), braco_=.05, perto=1):
    """A wing: the arm from the shoulder S by the wrist W to the hand T; its quills swing from the angle a[0] by the body to a[1] at the tip (radians in the picture),
    comp their lengths (by the body, at the wrist, at the tip); then the coverts, tile on tile. perto: −1 for the wing on the far side."""
    S, W, T = (np.asarray(v, float) for v in (S, W, T)); N = sum(n); at = lambda f: S + (W - S) * f / .5 if f < .5 else W + (T - W) * (f - .5) / .5
    esp = (np.linalg.norm(W - S) + np.linalg.norm(T - W)) / N
    for q, (e, dz, lg) in enumerate(camadas):
        m = int(N * (1, 1, 1.25)[min(q, 2)])
        for i in range(m):
            f = (i + .5) / m; o = at(f); g = a[0] + (a[1] - a[0]) * f ** 1.1; L = np.interp(f, [0, .5, .82, 1], [comp[0], comp[1], comp[2], comp[2] * .84]) * e; d = V(cos(g), sin(g), 0)
            u = V(-sin(g), cos(g), 0); w = esp * lg * larg * (.62 + .30 * e * (q == 0)) * (1.25 if q == 2 else 1)
            zz = perto * dz + .0030 * (m - i) / m * 4 * s; P = [o + V(0, 0, zz), o + d * L * .4 + u * curva_ * L * .12 * s + V(0, 0, zz + .010),
                o + d * L * .78 + u * curva_ * L * .10 * s + V(0, 0, zz + .006), o + d * L - u * curva_ * L * .10 * s + V(0, 0, zz)]
            B.fio(_curva3(P, 9), np.interp(np.linspace(0, 1, 9), [0, .3, .75, .93, 1], [.6, .95, 1.05, .8, .35]) * w, k, .26, un(V(.25 * s * u[0], .25 * s * u[1], 1)), sulco=.0)
            B.fio(_curva3([p + V(0, 0, w * .22) for p in P], 7), [w * .16, w * .10, w * .04], .002)
    B.fio(_curva3([S, S * .5 + W * .5 + V(0, .02, 0), W, W * .5 + T * .5, T], 15) + V(0, 0, perto * .045), [braco_ * 1.3, braco_ * 1.15, braco_, braco_ * .75, braco_ * .35], .01, .7, V(0, 0, 1))
    g = np.random.default_rng(4); A = _curva3([S, S * .5 + W * .5 + V(0, .02, 0), W, W * .5 + T * .5, T], 16) + V(0, 0, perto * .045)
    for i in range(15):   # (the small tiles over the arm)
        for j in (-1, 0, 1):
            t = un(A[i + 1] - A[i]); u = V(-t[1], t[0], 0); h = braco_ * np.interp(i / 14, [0, .5, 1], [1.2, 1., .45]); o = A[i] + u * j * h * .62 + V(0, 0, h * .68 * sqrt(1 - .36 * j * j))
            f = i / 14; ga = a[0] + (a[1] - a[0]) * f; d = V(cos(ga), sin(ga), 0)
            B.fio([o, o + d * h * .7 + V(0, 0, h * .10), o + d * h * 1.35 - V(0, 0, h * .10)], [h * .32, h * .42, h * .22], .002, .4, V(0, 0, 1), sulco=.25)


def aguia(B, bate=0., boca=0., mat='aguia', mat2=None, bico='ouro', garras=True, cabeca_=0., longe=True, seed=1, branco='pele'):
    """An eagle that flies to the right, some 1 long: bate: its wings (0 raised high, 1 spread low); its head hooked and hard-browed."""
    m2 = mat2 or mat; b = bate; R = rz(14)
    if longe: B.novo(m2); asa(B, (.10, .10, -.10), (.24 + .06 * b, .50 - .25 * b, -.16), (.10 + .25 * b, .92 - .42 * b, -.16), (pi * .98, pi * (.62 - .10 * b)), (.34, .52, .60), s=1, perto=-1)
    B.novo(m2)
    for i in range(9):
        f = (i - 4) / 4; g = pi + rad(16) + f * .30; o = V(-.20, -.045 + .02 * f, .02 - .004 * abs(i - 4)); d = V(cos(g), sin(g), 0)
        B.fio([o, o + d * .20 + V(0, 0, .02), o + d * .40], [.030, .046, .034], .002, .3, V(0, 0, 1), sulco=0.); B.fio([o + V(0, 0, .02), o + d * .36 + V(0, 0, .012)], [.008, .003], .002)
    B.novo(mat); B.elip((0, 0, 0), (.27, .150, .145), R, .05); B.elip((.13, .035, 0), (.17, .145, .135), rz(30), .06)
    B.fio(_curva3([(.18, .06, 0), (.30, .15, .01), (.385, .215, .01)], 7), [.125, .098, .078], .05)
    plumas(B, V(.0, .0, 0), (.285, .158, .150), R, (-1, -.18, 0), 170, .11, .034, seed); plumas(B, V(.27, .13, .01), (.155, .108, .108), rz(40), (-1, -.55, 0), 90, .095, .026, seed + 1)
    B.novo(branco or mat)
    with B.em((.425 + .0, .245, .01), rz(cabeca_), 1.):
        B.elip((0, .0, 0), (.088, .070, .062), rz(-6), .02); B.elip((.045, .010, .0), (.055, .046, .045), None, .02)
        [B.cap((.082, .034, .030 * s), (-.005, .040, .052 * s), .012, .014, .010) for s in (1, -1)]
        for i in range(12):
            a = 2.0 + 2.6 * i / 11; o = V(-.02, .0, .0) + V(cos(a), sin(a), 0) * V(.05, .05, 0) + V(0, 0, .045)
            B.fio([o, o + V(-.075, -.045 + .02 * sin(a), -.006)], [.014, .016, .006], .003, .5, V(0, 0, 1))
        B.novo(bico); B.fio(_curva3([(.070, .012, 0), (.115, .018, 0), (.150, -.004, 0), (.158, -.045, 0), (.150, -.066, 0)], 11), [.034, .032, .024, .012, .004], .004, .8, V(0, 0, 1))
        B.fio(_curva3([(.068, -.022, 0), (.108, -.026 - .02 * boca, 0), (.130, -.032 - .035 * boca, 0)], 6), [.020, .014, .005], .003, .8, V(0, 0, 1)); B.novo('escuro')
        B.elip((.050, .012, .046), (.016, .015, .010)); B.novo('ouro'); B.anel((.050, .012, .048), .0165, .004, (.1, 0, 1), .002)
    if garras:
        B.novo(mat); B.elip((.0, -.13, .06), (.105, .075, .055), rz(35), .02); plumas(B, V(.0, -.13, .06), (.110, .080, .060), rz(35), (.3, -1, 0), 40, .08, .026, seed + 3); B.novo(bico)
        for z, dx in ((.07, 0), (-.03, .06)):
            o = V(.055 + dx, -.215, z); B.cap((.02 + dx, -.16, z), o, .022, .018)
            [B.fio(_curva3([o, o + V(.05, .012 + .022 * j, .012 * j), o + V(.085, -.010 + .022 * j, .014 * j), o + V(.085, -.045 + .022 * j, .014 * j)], 8), [.016, .014, .010, .003],
                .004) for j in (-1, 0, 1)]; B.fio(_curva3([o, o + V(-.045, .0, 0), o + V(-.055, -.045, 0)], 6), [.015, .011, .003], .004)
    B.novo(m2); asa(B, (.09, .085, .115), (-.10 + .10 * b, .46 - .22 * b, .19), (-.38 + .20 * b, .82 - .50 * b, .17), (pi * 1.04, pi * (.76 - .02 * b)), (.32, .54, .62), s=1)


# ------------------------------ the field, and what stands far off ------------------------------
def campo(centro, borda, onde=(.40, .52), r=.62, seed=1, faixas=.10, gira=.0, asp=.36):
    """The dark stone under the figures: its light in one place, faint bands as an agate has."""
    F = nova(borda, seed).folha(mao=.0002, vario=0, grao=.0); x = (np.arange(F.nx) + .5) / F.px; y = (F.ny - np.arange(F.ny) - .5) / F.py; X, Y = np.meshgrid(x, y)
    X, Y = X.astype(np.float32), Y.astype(np.float32); up = lambda A: np.repeat(np.repeat(A, F.ss, 0), F.ss, 1)
    n = up(ruido(F.H, F.W, .30 * F.W / F.w, seed + 3, 4, False, False)); n2 = up(ruido(F.H, F.W, .06 * F.W / F.w, seed + 4, 4, False, False))
    d = np.hypot((X - onde[0]) * 1.05, (Y - onde[1])) / r + n * .22; k = np.clip(1 - d, 0, 1) ** 1.25
    b = np.sin(d * 34 + n2 * 2.2) * .5 + np.sin(d * 71 + 2) * .3; c = lin(hexa(borda)) + (lin(hexa(centro)) - lin(hexa(borda))) * k[..., None]
    F.c = np.clip(c * (1 + faixas * b * (.4 + k) + n2 * .16)[..., None], 0, 1).astype(np.float32); F.r[:] = asp; F.X, F.Y = X, Y; return F


def clareia(F, x, y, r, cor, k=.5, ry_=None, m=None):
    """A breath of light on what is there."""
    d = np.hypot((F.X - x) / r, (F.Y - y) / (ry_ or r)); a = np.exp(-d * d * 2) * k
    if m is not None: a = a * m
    F.c += (lin(hexa(cor)) * a[..., None]) * (1 - F.c); return F


def nuvem(B, pts, r, mat='leite', seed=1, n=5, chato=.55):
    """Clouds as the Romans cut them: heaped rounds, each wound on itself."""
    g = np.random.default_rng(seed); B.novo(mat); P = _curva3(pts, max(len(pts) * n, 6)) if len(pts) > 1 else np.asarray(pts, float)
    for p in P:
        q = p + V(g.normal(0, r * .30), g.normal(0, r * .22), g.uniform(-.2, .2) * r); R = r * g.uniform(.65, 1.25); B.elip(q, (R * 1.15, R * .85, R * chato), rz(g.uniform(-20, 20)), r * .10)
        g.random() < .55 and caracol(B, q + V(0, 0, R * chato * .8), (0, 0, 1), R * .52, R * .13, g.uniform(0, 6), 1.3, g.choice((-1, 1)), .012 * r / .05, .1)


def raio(B, p, d, comp=.36, r=.020, mat='ouro', dentes=3, brasa=None):
    """The thunderbolt: a turned grip held in the middle, a sheath of leaves at each side, and out of each three tongues, the middle one jagged. brasa: another matter for the tongues."""
    d = un(d); u = un(np.cross(d, V(0, 0, 1))); z = np.cross(d, u); p = np.asarray(p, float); B.novo(mat); c = comp * .5
    B.fio([p - d * c * .30, p, p + d * c * .30], [r * .62, r * .5, r * .62], .002); [B.anel(p + d * c * .13 * i, r * .62, r * .20, d, .002) for i in (-2, -1, 1, 2)]
    for s in (1, -1):
        o = p + d * s * c * .30
        for i in range(8):
            a = 2 * pi * i / 8; w = u * cos(a) + z * sin(a); B.fio(_curva3([o - d * s * c * .04 + w * r * .3, o + d * s * c * .05 + w * r * 1.0, o + d * s * c * .17 + w * r * 1.25], 6),
                [r * .30, r * .42, r * .10], .002, .6, w)
    B.novo(brasa or mat)
    for s in (1, -1):
        o = p + d * s * c * .32; n = 5
        q = [o] + [o + d * s * c * (.16 + .17 * i + (.05 if i % 2 else 0)) + u * r * (1.05 - .14 * i) * (1 if i % 2 else -1) for i in range(n - 1)] + [p + d * s * c * 1.22]
        B.fio(q, [r * .85, r * .80, r * .66, r * .52, r * .36, r * .03], .001, .55, z)
        for l in (1, -1):
            q = _curva3([o, o + d * s * c * .12 + u * l * r * 1.9, o + d * s * c * .36 + u * l * r * 2.9, o + d * s * c * .62 + u * l * r * 2.2, o + d * s * c * .80 + u * l * r * 2.9], 17)
            B.fio(q, [r * .40, r * .78, r * .74, r * .46, r * .03], .002, .55, z, sulco=.3)
            if dentes > 3:
                q = _curva3([o, o + d * s * c * .04 + u * l * r * 2.4, o + d * s * c * .16 + u * l * r * 4.2, o + d * s * c * .34 + u * l * r * 4.6], 13)
                B.fio(q, [r * .30, r * .55, r * .40, r * .03], .002, .55, z)


VINHO = dict(aguia=('#b07a45', '#3c2010', .42, 0, .2), vinho=('#a03a48', '#3a0e1a', .42, 0, .2), azul=('#5d7fa8', '#1d2f4c', .42, 0, .2), verde=('#6f9476', '#24402f', .42, 0, .2),
    purpura=('#83507e', '#321634', .42, 0, .2), turquesa=('#6fb0b0', '#1f4a52', .42, 0, .2), rosa=('#d98f86', '#7a3338', .42, 0, .2), noite=('#4a4670', '#1a1734', .42, 0, .2))
MATS.update(VINHO)


def rosto(B, J, k, cab, cr={}, ol={}, sob=None):
    """The head on its neck: k its height in the stance's metres; cab: the hair and what it wears, asked in the head's own measures."""
    with B.em(J['cab'], J['Rc'], k): B.novo('pele'); cranio(B, **cr); olhos(B, fem=cr.get('fem', False), **ol); expressao(B, sob or ('mel' if cr.get('fem') else 'cabelo'), **cr); cab(B)


# ------------------------------ the pictures ------------------------------
# ------------------------------ painted straight on the sheet ------------------------------
_CALOR = [(0, '#5a0f08'), (.16, '#a82408'), (.36, '#e2550e'), (.58, '#ff9a24'), (.78, '#ffd468'), (1., '#fff6d2')]
def _rampa(h, tab=_CALOR):
    x = [a for a, _ in tab]; C = np.array([lin(hexa(b)) for _, b in tab]); return np.stack([np.interp(h, x, C[:, j]) for j in range(3)], -1)


def labareda(F, x, y, larg, alto, n=7, seed=1, z0=.006, rel=.012, vento=0., veu=0., cor_veu='#000000', tab=_CALOR, corte=None, calor=1.):
    """A fire: broad tongues that lean and lick, the far ones red, the near ones shorter and paler, each clear at its root and gone to nothing at its point.
    x, y: the middle of its bed; larg: half the bed; vento: how far the points lean. corte: a mask (0…1) the fire keeps to."""
    g = np.random.default_rng(seed); L = []
    for q, (k, m) in enumerate(((1., n), (.70, max(n - 1, 3)), (.44, max(n - 2, 3)))):
        for i in range(m):
            f = ((i + .5) / m * 2 - 1) * (1 - .13 * q); L.append((q, x + f * larg * .86, larg * g.uniform(.72, 1.05) / m * 1.9, alto * k * (1 - .52 * abs(f) ** 1.5) * g.uniform(.72, 1.12),
                g.uniform(0, 6.3), g.uniform(.5, 1.) * g.choice((-1, 1)), f))
    for q, x0, w, H, fa, am, f in L:
        t = (F.Y - y) / H; d = (t > -.06) & (t < 1); tt = np.clip(t, 0, 1); xc = x0 + w * am * .55 * np.sin(tt * 4.6 + fa) * tt + vento * H * tt ** 1.7 - f * w * .8 * tt ** 1.4
        W = w * np.clip(.62 + 1.15 * tt - 2.3 * tt ** 2 + .53 * tt ** 3, .0, 2) * (1 - tt ** 3) + 1e-5; u = (F.X - xc) / W; m = d & (np.abs(u) < 1)
        if corte is not None: m = m & (corte > .5)
        h = np.clip((1 - np.abs(u) ** 2.2) * (1.02 - .62 * tt) * (.62 + .24 * q) * calor, 0, 1); risca = .07 * np.sin(u * 9 + tt * 7 + fa) * (1 - tt); h = np.clip(h + risca * (h > .05), 0, 1)
        a = np.clip((1 - np.abs(u)) * W * F.px / 1.6, 0, 1) * m * np.clip((1 - tt) * 9, 0, 1); c = _rampa(h, tab); c = c + (lin(hexa(cor_veu)) - c) * veu
        z = z0 + rel * (np.sqrt(np.clip(1 - u * u, 0, 1)) * (.55 + .15 * q) + .12 * q) * (1 - .55 * tt)
        F.c = (F.c * (1 - a[..., None]) + c * a[..., None]).astype(np.float32); F.z = np.where(a > .4, np.maximum(F.z * .0 + z, z), F.z).astype(np.float32)
        F.r = np.where(a > .4, .55, F.r).astype(np.float32); F.m = np.where(a > .4, 0, F.m).astype(np.float32)
    return F


def lambe(F, x, y, r, cor='#ff8a30', k=.5, lado=None):
    """The light of a fire on what stands before it: only on the relief already laid that looks toward the flame."""
    h = borra(F.z, .0025 * F.px, False, False); gx, gy = np.gradient(h, axis=1) * F.px, -np.gradient(h, axis=0) * F.py; dx, dy = x - F.X, y - F.Y; d = np.hypot(dx, dy) + 1e-4
    e = np.clip(-(gx * dx + gy * dy) / d * 1.3 + .16, 0, 1) * np.exp(-(d / r) ** 2 * 1.4) * k * (F.z > .009); F.c = (F.c + lin(hexa(cor)) * e[..., None] * (1.05 - F.c)).astype(np.float32); return F


def tinge(F, m, cor, k): a = (np.asarray(m, np.float32) * k)[..., None]; F.c = (F.c + (lin(hexa(cor)) - F.c) * a).astype(np.float32); return F


def noite(F, x, y, cor='#0a1226', k=.75):
    """The dark side: what turns away from a flame at (x, y) sinks into the colour of the night."""
    h = borra(F.z, .010 * F.px, False, False); gx, gy = np.gradient(h, axis=1) * F.px, -np.gradient(h, axis=0) * F.py; dx, dy = x - F.X, y - F.Y; d = np.hypot(dx, dy) + 1e-4
    e = np.clip((gx * dx + gy * dy) / d * 3.2 + .34 + .75 * np.clip(d - .24, 0, 1), 0, 1) * k * (F.z > .007); return tinge(F, e, cor, 1.)


def jupiter():
    F = campo('#2f5f9a', '#0a1430', (.47, .62), .66, 3); clareia(F, .42, .83, .30, '#ffe9b0', .55)
    B = Barro(); nuvem(B, [(.02, .30, 0), (.20, .26, 0), (.42, .22, 0), (.64, .27, 0), (.80, .36, 0)], .075, 'leite', 4, 5)
    nuvem(B, [(.0, .60, 0), (.10, .64, 0), (.16, .60, 0)], .045, 'leite', 5, 4); nuvem(B, [(.62, .72, 0), (.74, .68, 0), (.82, .72, 0)], .045, 'leite', 6, 4)
    assenta(F, B, z0=.001, alto=.006, veu=.52, cor_veu='#22406e', sombra=.2)
    B = Barro()   # (the far pair of eagles)
    with B.em((.70, .40, -.2), rz(18), .30): aguia(B, .1, .3, mat='leite', garras=False, bico='leite', seed=5, branco='leite')
    assenta(F, B, z0=.004, alto=.008, veu=.25, cor_veu='#2b4a78', sombra=.4)
    B = Barro(); s = .56; P0 = (.355, -.315, 0)
    with B.em(P0, None, s):
        J = pose((0, .95, 0), olha=48, olha_q=38, inclina=5, mao_d=(-.06, 1.88, .18), cot_d=(-1, .15, .2), mao_e=(.60, 1.50, .16), cot_e=(.2, -1, 0), olha_c=8, sobe=-3, tomba=-3, ombro=1.08)
        o = J['oe']; capa(B, [[J['pe'] + V(-.10, .02, -.12), J['pe'] + V(-.02, .06, -.05), o + V(.02, .05, .02)], [(-.42, 1.42, -.16), (-.30, 1.30, -.14), (-.10, 1.20, -.12)],
            [(-.66, 1.10, -.12), (-.46, .98, -.10), (-.18, .85, -.12)], [(-.74, .66, -.05), (-.50, .55, -.06), (-.20, .45, -.08)]], 'vinho', 17, 3)
        B.novo('pele'); [braco(B, J, l, 1.18) for l in 'de']; eixo = mao(B, J['md'], J['md'] - J['cd'], (.3, -.2, 1), 'punho', (1, -.14, .1), .020, 1.18)
        mao(B, J['me'], J['me'] - J['ce'], (0, -1, .2), 'aberta', e=1.12)
        tunica(B, J, 'pano', .50, (.20, .26), 15, 2, 1.05, manga=.42)
        q = J['q']; oe = J['oe']; capa(B, [[q + V(-.26, .26, .10), q + V(-.02, .17, .22), q + V(.26, .20, .10)], [q + V(-.26, .05, .16), q + V(.0, .0, .25), q + V(.27, .02, .13)],
            [q + V(-.24, -.42, .20), q + V(.05, -.45, .24), q + V(.30, -.42, .12)]], 'vinho', 15, 6, fundo=.35)
        rosto(B, J, .285, lambda b: (b.novo('cinza'), juba(b, 2), b.novo('cinza'), barba(b, 1.05), louro(b)), dict(nariz=.3, corcova=.4, testa=1., cenho=.7), dict(cenho=.7, mira=0), 'cinza')
        eixo = B.onde(eixo)
    raio(B, eixo, (1, -.14, .02), .48, .025, dentes=5)
    # the car: its curved front, its rail, its wheel
    B.novo('ouro'); C = V(.27, .16, .06); r = [(C + V(cos(t) * .215, .17 - .05 * cos(t) , sin(t) * .13)) for t in np.linspace(pi, 0, 25)]; B.fio(r, .0125, .002)
    B.fio(np.array(r) - V(0, .024, 0), .005, .001)
    B.novo('mel'); [B.fio([np.array(r)[i] - V(0, .03, .004), np.array(r)[i] - V(0, .30, .004)], .0135, .010) for i in range(25)]
    B.novo('ouro'); [B.fio(np.array(r) - V(0, h_, -.012), w_, .001) for h_, w_ in ((.062, .0045), (.116, .0045))]
    [B.elip(np.array(r)[i] - V(0, .089, -.014), (.0085, .0085, .006), None, .001) for i in range(1, 24, 2)]
    W = V(.165, .075, .24); B.novo('ouro'); B.anel(W, .125, .0125, (.10, 0, 1), .002, .9); B.anel(W, .108, .004, (.10, 0, 1), .001); B.elip(W + V(0, 0, .012), (.028, .028, .022))
    [B.fio([W + V(cos(a), sin(a), 0) * .02, W + V(cos(a), sin(a), 0) * .07, W + V(cos(a), sin(a), 0) * .12], [.009, .0055, .009], .003) for a in np.arange(8) * pi / 4 + .2]
    with B.em((.560, .165, .26), rz(20), .43): aguia(B, 1.25, .5, seed=2)
    B.novo('ouro'); X_ = V(.560, .165, .26); u_ = rz(20) @ V(.30, .15, 0) * .43
    B.fio([X_ + u_ + rz(20) @ (V(-.40 * cos(a) * .35, sin(a), 0) * .055) + V(0, 0, .062 * cos(a)) for a in np.linspace(-1.45, 1.45, 11)], .0062, .001)
    B.fio(_curva3([V(.485, .305, .16), V(.52, .235, .33), X_ + u_ + V(-.01, .02, .064)], 13), .0035, .001)
    assenta(F, B, z0=.006, alto=.027, sombra=.6); return fecha(F)


def importa(B, C, mats, so=None, vira=False):
    """The workshop's beasts (figura.cavalo, figura.felino) taken into this clay. mats: { tag: matter }; what has none is left out; so: which pieces (a function of tag and place)."""
    s = -1 if vira else 1; m = lambda v: V(v[0] * s, v[1], v[2]); grupos = {}
    for q in C.p:
        t = q[6]; c = (q[1] + q[2]) / 2 if q[0] == 'cap' else q[1]
        if t and t not in mats or (so and not so(t, c)): continue
        grupos.setdefault(mats.get(t) or mats['corpo'], []).append(q)
    for mat, qs in grupos.items():
        B.novo(mat)
        for q in qs:
            if q[0] == 'cap': B.cap(m(q[1]), m(q[2]), q[3], q[4], q[5], min(1., q[7]), (0, 0, 1))
            elif q[0] == 'anel': B.anel(m(q[1]), q[2], q[3], (0, 0, 1), q[5], q[7])
            else: B.elip(m(q[1]), q[2], rz(np.degrees(q[3]) * s), q[5], 1 if q[0] == 'fora' else 0)
    return lambda n: m(C.pontos[n])


def hipocampo(B, vira=False, mat='leite', crina='pele', cauda='turquesa', passo='empina', seed=1, pescoco=.1, cabeca_=-.1, volta=1., barb='ouro'):
    """A horse of the sea: the fore half of a horse, fins at its knees, and a scaled tail that winds."""
    import figura as fg
    C = fg.cavalo(passo, pescoco=pescoco, cabeca=cabeca_, seed=seed, boca=.7); s = -1 if vira else 1
    pt = importa(B, C, dict(corpo=mat, perna=mat, pescoco=mat, cabeca=mat, orelha=mat, casco='mel', olho='escuro'), lambda t, c: c[0] > (-.16 if t in ('corpo', 'cabeca', 'pescoco', '') else .12),
        vira); g = np.random.default_rng(seed); m = lambda x, y, z=0.: V(x * s, y, z)
    # the mane: locks thrown back from the crest
    A = _curva3([pt('testa') + m(-.02, .03), pt('nuca') + m(-.02, .06)] + [pt('crista%d' % i) for i in (1, 2, 3)], 25); B.novo(crina)
    for i in range(25):
        for j in range(2):
            o = A[i] + V(0, 0, (j - .5) * .10); t = un(A[min(i + 1, 24)] - A[max(i - 1, 0)]); d = un(m(-1., .28 - .5 * i / 24) + g.normal(0, .12, 3))
            L = (.30 + .18 * sin(pi * i / 24)) * g.uniform(.8, 1.2)
            mecha(B, [o, o + d * L * .4 + V(0, .05, .03), o + d * L * .75 + V(0, .01, .03), o + d * L + V(0, -.05, .02)], .040, .035, 0, .6, .006, V(0, 0, 1), .032, 1 if (i + j) % 2 else -1, 13,
                g.uniform(0, 6))
    # the tail: great scaled turns, and its fan
    B.novo(cauda); q = _curva3([m(.05, 1.16), m(-.30, 1.02), m(-.62, .76), m(-.95, .72), m(-1.18, 1.00), m(-1.02, 1.30), m(-.78, 1.28)], 41) * V(1, 1, 1); q = q[0] + (q - q[0]) * V(volta, 1, 1)
    r = np.interp(np.linspace(0, 1, 41), [0, .15, .5, .85, 1], [.27, .255, .165, .070, .040]); B.fio(q, r, .02); T = np.gradient(q, axis=0)
    for i in range(1, 40):
        t = un(T[i]); u = V(-t[1], t[0], 0)
        for j in range(-3, 4):
            a = (j + .5 * (i % 2)) * .42; o = q[i] + (u * sin(a) + V(0, 0, cos(a))) * r[i] * .97; n_ = u * sin(a) + V(0, 0, cos(a))
            B.cap(o - t * r[i] * .10, o + t * r[i] * .30 + n_ * r[i] * .05, r[i] * .20, r[i] * .23, r[i] * .02, .35, n_)
    for i in range(7):
        a = atan2(*(un(T[-1])[[1, 0]])) + (i - 3) * .38; o = q[-1]; d = V(cos(a), sin(a), 0)
        B.fio(_curva3([o, o + d * .16 + V(0, 0, .02), o + d * .32], 7), [.03, .055, .006], .006, .4, V(0, 0, 1), sulco=.4)
    B.novo(cauda)
    for l in (0, 1):   # (the fins behind the shoulder and along the back)
        for i in range(5):
            o = m(.10 - .02 * i, 1.22 - .07 * i, .24); a = rad(150 + 14 * i); d = V(cos(a) * s, sin(a), .25)
            B.fio(_curva3([o, o + d * .17, o + d * .34 + V(0, .02, 0)], 7), [.03, .045, .006], .006, .35, V(0, 0, 1), sulco=.4)
        break
    return pt


def onda(B, x0, x1, y, h, n=5, mat='turquesa', espuma='pele', z=0., seed=1, s=1):
    """A row of breakers: each a swelling cut in long furrows, its crest thrown over and wound, with foam on it. s: which way they break."""
    g = np.random.default_rng(seed); L = (x1 - x0) / n
    for i in range(n):
        c = x0 + (i + .5 + g.uniform(-.12, .12)) * L; H = h * g.uniform(.8, 1.2); zz = z + g.uniform(-.01, .01); B.novo(mat)
        for j in range(7):   # (the long lines that climb to the crest)
            f = j / 6; r = H * .11; a = V(c - s * L * (.95 - .55 * f), y - H * .9, zz - .02 * f); b = V(c - s * L * (.35 - .20 * f), y - H * .10 * f, zz + .03 - .03 * f)
            t = V(c + s * L * (.10 - .02 * f), y + H * (.86 - .52 * f), zz + .03 - .02 * f); e = V(c + s * L * (.42 - .16 * f), y + H * (.62 - .34 * f), zz + .03 - .01 * f)
            B.fio(_curva3([a, b, t, e], 13), [r * 1.2, r * 1.2, r * 1.0, r * .75], .004, .7, V(0, 0, 1), sulco=.25)
        B.novo(espuma); o = V(c + s * L * .36, y + H * .66, zz + .045); caracol(B, o, (0, 0, 1), H * .20, H * .060, 0 if s > 0 else pi, 1.5, -s, .003, .2)
        for j in range(6):
            f = j / 5; t = V(c + s * L * (-.16 + .50 * f), y + H * (.66 + .30 * sin(pi * (.25 + .6 * f))), zz + .042)
            caracol(B, t + V(*g.normal(0, H * .02, 2), 0), (0, 0, 1), H * g.uniform(.07, .11), H * .035, g.uniform(0, 6), 1.2, -s, .003, .3)


def escudo_longo(B, c, w, h, R=None, mat='mel', orla='ouro', sinal=1, k=1.):
    """The long curved shield of the legions: its face, its rim, the boss and what is painted on it in relief: wings and a bolt."""
    with B.em(c, R, 1.):
        B.novo(mat); xs = np.linspace(-1, 1, 9); f = lambda x, y, z=0.: V(x * w * .5, y * h * .5, w * .30 * (1 - x * x) + z + (w * .012 if z else 0))
        for i in range(8): B.fio([f((xs[i] + xs[i + 1]) / 2, y) for y in (-.97, 0, .97)], w * .076, w * .010, .38, un(V((xs[i] + xs[i + 1]) / 2 * .8, 0, 1)))
        B.novo(orla); r = w * .024; [B.fio([f(x, y) for x in xs], r, .001) for y in (-1, 1)]; [B.fio([f(x, y) for y in (-1, 0, 1)], r, .001) for x in (-1, 1)]
        B.elip(f(0, 0), (w * .13, w * .13, w * .10)); B.anel(f(0, 0, w * .01), w * .15, w * .018, (0, 0, 1), .001)
        if sinal:
            for s in (1, -1):
                for sx in (1, -1):
                    for i in range(3):
                        B.fio(_curva3([f(.12 * sx, .16 * s + .10 * i * s, .004), f(.45 * sx, (.24 + .13 * i) * s, .006), f((.80 - .10 * i) * sx, (.24 + .20 * i) * s, .004)], 7),
                            [w * .018, w * .030, w * .006], .001, .5, V(0, 0, 1))
                B.fio([f(0, .18 * s, .006), f(.07, .42 * s, .006), f(-.05, .52 * s, .006), f(0, .88 * s, .006)], [w * .022, w * .022, w * .004], .001)


def legionario(B, x, y, e, z=0., olha=150, mat='mel', met='mel'):
    """A soldier of the line far off: the helmet with its crest, the shield that covers him, the javelin."""
    with B.em((x, y, z), None, e):
        with B.em((0, .30, 0), giro(olha), .22):
            B.novo(mat); cranio(B, orelha=False); B.novo(met); B.elip(SK + V(-.03, .06, 0), SR * V(1.12, 1.06, 1.12), None, .01); B.caixa((.36, -.38, 0), (.34, .42, .6), rz(-16), .015, .02, 1)
            B.caixa((.10, -.46, 0), (.6, .34, .6), rz(2), .02, .02, 1); B.fio([(.40, .20, 0), (.30, .16, .30), (.02, .02, .39), (-.30, -.10, .32), (-.52, -.16, 0)], .03, .01)
            B.cap((.02, .02, .33), (.18, -.36, .24), .09, .06, .02, .4, V(.3, 0, 1))
            B.fio(_curva3([(.34, .52, 0), (.05, .74, 0), (-.30, .66, 0), (-.56, .30, 0)], 13), [.05, .11, .05], .01, .5, (0, 0, 1), sulco=.4)
        B.novo(mat); B.elip((0, 0, -.05), (.17, .20, .12)); escudo_longo(B, (-.04, -.16, .12), .30, .50, ry(-6), mat, met); B.novo(met); B.fio([(.16, -.5, .06), (.10, .78, .02)], .010)
        B.fio([(.10, .72, .02), (.092, .92, .02)], [.020, .002], .002, .5, (0, 0, 1))


def picapau(B, vira=False, mat='pele', topete='vinho', asa_='escuro'):
    """A woodpecker on its perch, 1 long, looking to the right."""
    s = -1 if vira else 1; m = lambda x, y, z=0.: V(x * s, y, z); B.novo(mat); B.fio(_curva3([m(-.02, -.10), m(.06, .12), m(.10, .32), m(.10, .46)], 9), [.12, .17, .13, .10], .03)
    B.elip(m(.13, .52), (.115, .095, .09), None, .03); B.novo('ouro'); B.fio([m(.22, .53), m(.44, .51)], [.040, .006], .002); B.novo(topete)
    [B.fio(_curva3([m(.16 - .05 * i, .58), m(.06 - .06 * i, .66 - .02 * i), m(-.05 - .06 * i, .64 - .05 * i)], 7), [.035, .040, .006], .004) for i in range(3)]
    B.novo(asa_); [B.fio(_curva3([m(.02 - .015 * i, .30 - .05 * i, .12), m(-.07 - .02 * i, .08 - .06 * i, .13), m(-.14 - .03 * i, -.20 - .04 * i, .08)], 8), [.045, .055, .010], .003, .5, (0, 0, 1),
        sulco=.25) for i in range(4)]; [B.fio([m(-.06, -.14, .01), m(-.16 - .05 * i, -.46 + .03 * i, 0)], [.05, .025], .004, .5, (0, 0, 1)) for i in range(3)]
    B.elip(m(.17, .54, .085), (.018, .018, .012)); B.novo('ouro'); B.fio([m(.08, -.02, .08), m(.14, -.12, .10), m(.13, -.16, .10)], [.03, .02, .016])


def marte():
    F = campo('#9a2b34', '#24070d', (.40, .62), .62, 11); clareia(F, .40, .60, .30, '#ff9a5a', .16); B = Barro()
    for fila, (e, y, n, x0) in enumerate(((.20, .600, 7, .10), (.26, .500, 6, .06))):
        [legionario(B, x0 + i * e * .52 + .02 * fila, y + .018 * i, e, .0 + .1 * fila, 172, 'mel', 'mel') for i in range(n)]
    assenta(F, B, z0=.001, alto=.007, veu=.62, cor_veu='#5a1c22', sombra=.3); B = Barro(); [legionario(B, .02 + i * .185, .325 + .022 * i, .36, .0, 170, 'mel', 'ouro') for i in range(5)]
    B.novo('ouro'); X = .625; B.fio([(X, .1, .1), (X, .80, .1)], .0075); B.fio([(X - .085, .735, .1), (X + .085, .735, .1)], .0062)
    [B.elip((X + s * .088, .735, .1), (.011, .011, .011)) for s in (1, -1)]; B.anel((X, .670, .11), .036, .0075)
    [B.fio([V(X + cos(a) * .036, .670 + sin(a) * .036, .115), V(X + cos(a + .5) * .046, .670 + sin(a + .5) * .046, .115)], [.007, .002], .001) for a in np.linspace(0, 6.1, 16)]; B.novo('vinho')
    pano(B, [[(X - .055, .615, .1), (X + .055, .615, .1)], [(X - .058, .54, .11), (X + .058, .54, .11)], [(X - .055, .47, .1), (X + .055, .47, .1)]], 7, seed=3, bainha=.01, m=8)
    for s in (1, -1):
        with B.em((X + s * .055, .755, .1), None, .115): picapau(B, s > 0)
    assenta(F, B, z0=.004, alto=.012, veu=.24, cor_veu='#5a1c22', sombra=.5)
    B = Barro(); s = .60
    with B.em((.37, -.275, 0), None, s):
        J = pose((0, .95, 0), olha=128, olha_q=136, inclina=3, mao_d=(-.47, 1.33, .20), cot_d=(-.5, -1, .2), mao_e=(.30, 1.02, .30), cot_e=(1, -.4, 0), pe_d=(.10, .10, -.12), pe_e=(-.40, .20, .16),
            joe_e=(-.8, .3, .5), olha_c=171, sobe=0, tomba=2, ombro=1.10)
        pe = J['pe']; capa(B, [[pe + V(-.13, .0, .10), pe + V(.02, .05, -.05), pe + V(.20, .0, -.02)], [pe + V(.10, -.12, -.22), pe + V(.28, -.16, -.18), pe + V(.42, -.16, -.10)],
            [pe + V(.10, -.50, -.25), pe + V(.38, -.48, -.20), pe + V(.66, -.40, -.14)], [pe + V(.06, -.95, -.25), pe + V(.36, -.98, -.20), pe + V(.76, -.80, -.14)]], 'vinho', 17, 5)
        B.novo('pele'); [braco(B, J, l, 1.2) for l in 'de']; [perna(B, J, l, 1.12) for l in 'de']; e1 = mao(B, J['md'], J['md'] - J['cd'], (.2, 0, 1), 'punho', (.16, 1, 0), .014, 1.15)
        e2 = mao(B, J['me'], J['me'] - J['ce'], (-.3, 0, -1), 'punho', (.1, 1, .1), .012, 1.1)
        tiras(B, J, 'sarda', comp=.27, larg=1.06); couraca(B, J, 'ouro', 'mel', 1.03)
        a, b, cc = pe + V(-.15, -.01, .10), pe + V(-.04, -.10, .17), pe + V(.17, .01, .12)
        capa(B, [[a + V(.02, .02, 0), a + V(.04, -.05, .02)], [b + V(0, .01, .01), b + V(.01, -.06, .02)], [cc + V(.0, .06, .0), cc + V(.02, -.04, .02)]], 'vinho', 6, 8, bainha=.0, m=12)
        B.novo('ouro'); B.elip(pe + V(.15, -.01, .16), (.032, .032, .018)); B.anel(pe + V(.15, -.01, .165), .034, .007, (.3, 0, 1))
        rosto(B, J, .315, lambda b: (b.novo('cabelo'), curto(b, 3, comp=.13, r=.034), b.novo('cabelo'), barba(b, .62, 2, enrola=.024), elmo(b, 'ouro', 'vinho', e=1.09)),
            dict(nariz=.1, testa=1., cenho=.9, queixo=.6), dict(cenho=1., mira=0))
        B.novo('sarda'); B.fio([e1 + V(-.24, -1.5, 0), e1 + V(.105, .60, 0)], .0125); B.novo('ouro')
        B.fio([e1 + V(.100, .57, 0), e1 + V(.112, .66, 0), e1 + V(.142, .86, 0)], [.018, .040, .003], .002, .4, (0, 0, 1)); B.elip(e1 + V(.100, .565, 0), (.020, .020, .020))
        # the round shield on the near arm: a wolf's mask in a wreath
        with B.em(e2 + V(.10, -.06, .08), ry(28) @ rx(4), 1.):
            B.novo('ouro'); B.elip((0, 0, 0), (.33, .33, .085)); B.anel((0, 0, .012), .325, .018, (0, 0, 1), .002); B.anel((0, 0, .052), .245, .007, (0, 0, 1), .001); B.novo('vinho')
            for i in range(22):
                x = rad(16 * (i % 11) - 80); s_ = 1 if i < 11 else -1; p = V(s_ * cos(x) * .285, sin(x) * .285, .040); d = V(-s_ * sin(x), cos(x), 0); n_ = V(s_ * cos(x), sin(x), 0)
                [B.fio([p, p + d * .030 + n_ * k_ * .016, p + d * .062 + n_ * k_ * .020], [.005, .014, .001], .001, .4, (0, 0, 1)) for k_ in (1, -1)]
            B.novo('ouro'); B.elip((0, .03, .085), (.105, .095, .055), None, .02); B.cap((0, .0, .115), (0, -.095, .135), .062, .040, .03); B.elip((0, -.108, .165), (.022, .016, .012))
            for s_ in (1, -1):
                B.fio([(.060 * s_, .095, .09), (.085 * s_, .155, .085), (.096 * s_, .205, .075)], [.040, .030, .003], .012, .6, (0, 0, 1)); B.elip((.046 * s_, .038, .135), (.024, .013, .02), rz(-24 * s_), .006, 1)
                [B.fio(_curva3([(.070 * s_, .03 - .035 * i, .09), (.120 * s_, .0 - .045 * i, .085), (.150 * s_, -.045 - .045 * i, .068)], 7), [.022, .020, .002], .006, .5, (0, 0, 1)) for i in range(4)]
    assenta(F, B, z0=.007, alto=.027, sombra=.6); return fecha(F)


def netuno():
    F = campo('#2f8f8c', '#052429', (.42, .62), .64, 21); clareia(F, .45, .70, .30, '#d8fff0', .35); B = Barro(); nuvem(B, [(.0, .66, 0), (.16, .70, 0), (.34, .66, 0)], .040, 'leite', 7, 4)
    onda(B, -.05, .85, .40, .16, 4, 'leite', 'leite', 0, 5, -1); assenta(F, B, z0=.001, alto=.006, veu=.50, cor_veu='#1c5f63', sombra=.2)
    B = Barro()
    with B.em((.455, .035, -.2), None, .285): hipocampo(B, True, 'leite', 'leite', 'leite', 'empina', 4, .25, -.05)
    assenta(F, B, z0=.004, alto=.010, veu=.22, cor_veu='#1d5a60', sombra=.4); B = Barro(); s = .62
    with B.em((.565, -.255, 0), None, s):
        J = pose((0, .95, 0), olha=132, olha_q=140, inclina=6, mao_d=(-.52, 1.22, .28), cot_d=(-.3, -1, .1), mao_e=(.21, 1.40, .30), cot_e=(1, -.7, .1), olha_c=165, sobe=-2, tomba=3, ombro=1.1)
        B.novo('pele'); [braco(B, J, l, 1.2) for l in 'de']; e1 = mao(B, J['me'], J['me'] - J['ce'], (-.2, 0, 1), 'punho', (-.05, 1, 0), .016, 1.15)
        e2 = mao(B, J['md'], J['md'] - J['cd'], (0, -1, .3), 'punho', (.2, .1, 1), .010, 1.12)
        tunica(B, J, 'pano', .45, (.20, .26), 15, 4, 1.04, manga=.40); pe, q, oe = J['pe'], J['q'], J['oe']
        capa(B, [[pe + V(-.16, .03, .08), pe + V(-.02, -.02, .16), pe + V(.14, -.05, .16)], [J['c'] + V(-.10, -.02, .19), J['c'] + V(.06, -.10, .20), oe + V(.05, -.20, .05)],
            [q + V(-.10, .10, .20), q + V(.08, .02, .20), q + V(.24, .06, .06)]], 'turquesa', 12, 6, bainha=.02)
        capa(B, [[oe + V(-.06, .06, -.06), oe + V(.03, .06, -.02)], [oe + V(.10, -.10, -.12), oe + V(.26, .02, -.10)], [oe + V(.16, -.42, -.12), oe + V(.50, -.18, -.10)],
            [oe + V(.20, -.80, -.12), oe + V(.66, -.55, -.08)]], 'turquesa', 13, 7)
        rosto(B, J, .29, lambda b: (b.novo('cinza'), juba(b, 6, 1.25, enrola=.05, fluxo=fluxo_mane), b.novo('cinza'), barba(b, 1.35, 3, onda=.022, enrola=.036), coroa(b)),
            dict(nariz=.4, corcova=.7, testa=.9, cenho=.5), dict(cenho=.4), 'cinza')
        d = un(V(-.05, 1, 0)); u = V(d[1], -d[0], 0); B.novo('ouro'); B.fio([e1 - d * 1.2, e1 + d * .06], .0145); t = e1 + d * .06; B.elip(t, (.030, .030, .030))
        B.fio(_curva3([t + d * .16 - u * .095, t + d * .05 - u * .085, t + d * .02, t + d * .05 + u * .085, t + d * .16 + u * .095], 15), .017)
        for x in (-1, 0, 1):
            o = t + u * .095 * x + d * (.15 if x else .02); f = o + d * (.09 if x else .22); B.fio([o, f], .015)
            B.fio([f - d * .02, f + d * .022, f + d * .10], [.017, .040, .002], .002, .5, (0, 0, 1))
        R1 = B.onde(e2)
    with B.em((.285, -.060, .22), None, .315): pt = hipocampo(B, True, 'pele', 'cinza', 'turquesa', 'empina', 1, .12, -.12); bo = B.onde(pt('boca'))
    B.novo('ouro'); B.fio(_curva3([R1, (R1 + bo) / 2 + V(0, -.045, .10), bo], 15), .0040, .001)
    onda(B, -.10, .90, .055, .13, 5, 'turquesa', 'pele', .36, 9, -1); onda(B, -.02, .95, .0, .11, 4, 'turquesa', 'pele', .44, 3, -1)
    assenta(F, B, z0=.007, alto=.027, sombra=.6); return fecha(F)


def ramo(B, pts, n=12, folha=.05, larg=.30, mat='verde', pau='escuro', fruto=None, r=.006, seed=1, abre=55, nerva=True):
    """A branch with its leaves in pairs, and what it bears."""
    g = np.random.default_rng(seed); P = _curva3(pts, 25); B.novo(pau); B.fio(P, [r, r * .8, r * .35], .002); T = np.gradient(P, axis=0)
    for i in range(n + 1):
        f = min((i + .6) / n, 1.); j = int(f * 24); t = un(T[j]); s = 1 if i % 2 else -1; a = atan2(t[1], t[0]) + rad(abre * g.uniform(.7, 1.2)) * s * (i < n)
        L = folha * g.uniform(.8, 1.2) * (1 - .25 * f); d = V(cos(a), sin(a), .10 * g.normal()); o = P[j] + V(0, 0, .3 * r)
        B.novo(mat); B.fio(_curva3([o, o + d * L * .5 + V(0, 0, L * .14), o + d * L], 9), np.interp(np.linspace(0, 1, 9), [0, .2, .5, .8, 1], [.12, .75, 1, .6, .06]) * L * larg, .0015, .35,
            V(g.normal(0, .25), g.normal(0, .25), 1), sulco=0.)
        if nerva: B.fio(_curva3([o + V(0, 0, L * .04), o + d * L * .5 + V(0, 0, L * (.14 + larg * .33)), o + d * L * .96], 5), L * .022, .001)
        if fruto and i % 3 == 1: B.novo(fruto); B.elip(o - un(V(d[0] * .2, 1, 0)) * folha * .30 + V(0, 0, .012), (folha * .15, folha * .20, folha * .15), rz(g.uniform(-20, 20)), .001)


def rosa(B, c, r, R=None, mat='rosa', seed=1):
    """An open rose: petals over petals round a wound heart."""
    g = np.random.default_rng(seed); B.novo(mat)
    with B.em(c, R, r):
        for anel_, (n, d, w, h, a0) in enumerate(((5, .62, .42, .0, .0), (5, .46, .38, .14, .6), (4, .28, .30, .26, .2), (3, .13, .20, .34, .9))):
            for i in range(n):
                a = a0 + 2 * pi * i / n + g.normal(0, .06); o = V(cos(a) * d, sin(a) * d, h); n_ = un(V(-cos(a) * .55, -sin(a) * .55, 1)); u = V(-sin(a), cos(a), 0)
                B.elip(o, (w * .75, w, w * .20), np.stack([np.cross(u, n_), u, n_], 1), .01)
                B.fio(_curva3([o + u * w * .85 + V(cos(a), sin(a), 0) * w * .1 + V(0, 0, .08), o + V(cos(a), sin(a), 0) * w * .72 + V(0, 0, .22),
                    o - u * w * .85 + V(cos(a), sin(a), 0) * w * .1 + V(0, 0, .08)], 9), [.03, .055, .03], .03)
        B.elip((0, 0, .42), (.12, .12, .10), None, .02)


def pomba(B, vira=False, mat='pano', bico='rosa', voa=1.):
    """A dove on the wing, 1 long, going to the right."""
    s = -1 if vira else 1
    with B.em((0, 0, 0), np.diag([s, 1., 1.]), 1.):
        B.novo(mat); asa(B, (.02, .08, -.08), (.12, .36, -.10), (.0, .66, -.08), (pi * .98, pi * .60), (.24, .36, .34), (5, 6), s=1, braco_=.035, perto=-1); R = rz(16); B.novo(mat)
        B.elip((0, 0, 0), (.23, .115, .11), R, .04); B.elip((.15, .055, 0), (.115, .10, .10), rz(35), .05); B.elip((.265, .150, 0), (.064, .058, .055), None, .05)
        [B.fio([(-.16, -.04, .01 * i), V(-.42, -.11 + .035 * (i - 2), .008 * i)], [.035, .045], .004, .35, (0, 0, 1)) for i in range(5)]
        plumas(B, V(.02, 0, 0), (.24, .120, .115), R, (-1, -.2, 0), 70, .08, .030, 3); B.novo(bico); B.fio([(.315, .150, 0), (.375, .132, 0)], [.018, .003], .003); B.novo('escuro')
        B.elip((.285, .162, .046), (.011, .011, .008)); B.novo(mat); asa(B, (.05, .06, .085), (-.06, .34, .13), (-.26, .60, .11), (pi * 1.02, pi * .72), (.22, .36, .36), (5, 6), s=1, braco_=.035)


def chama(B, c, h, w, n=9, seed=1, mats=('brasa2', 'brasa', 'fogo')):
    """A fire: tongues that part and wind up from a bed, the inner ones paler."""
    g = np.random.default_rng(seed); c = np.asarray(c, float)
    for q, mat in enumerate(mats):
        k = (1, .72, .46)[q]; B.novo(mat); m = max(int(n * .7) - q, 3)
        for i in range(m):
            f = (i + .5) / m * 2 - 1; H = h * k * (1 - .50 * abs(f) ** 1.3) * (1 if i % 2 == 0 else .72) * g.uniform(.88, 1.10); o = c + V(f * w * (1 - .22 * q), 0, .05 * h * q)
            s = 1 if i % 2 else -1; a = w * .15
            q_ = _curva3([o, o + V(s * a * .8 + f * w * .16, H * .24, .05 * h), o + V(-s * a * .7 + f * w * .10, H * .50, .05 * h), o + V(s * a * .6 - f * w * .12, H * .75, .02 * h),
                o + V(-s * a * .5 - f * w * .16, H, 0)], 25)
            B.fio(q_, np.interp(np.linspace(0, 1, 25), [0, .12, .35, .62, .85, 1], [.7, 1., .92, .58, .25, .01]) * w * .31, .004, .34, (0, 0, 1), sulco=.10)


def faiscas(B, o, a0, a1, r0, r1, n, mat='fogo', seed=1, r=.0035, cai=.0):
    """Sparks that fly out in a fan."""
    g = np.random.default_rng(seed); B.novo(mat); o = np.asarray(o, float)
    for i in range(n):
        a = g.uniform(a0, a1); d = r0 + (r1 - r0) * g.random() ** .8; e = V(cos(a), sin(a), 0); p = o + e * d - V(0, cai * d * d, 0); t = un(e - V(0, 2 * cai * d, 0)); L = r * g.uniform(2, 9)
        B.fio([p, p + t * L], [r * .35, r * g.uniform(.6, 1.2)], .001)


def coluna(B, x, y0, y1, r, mat='leite', z=0., n=9, vime=False):
    B.novo(mat); [B.fio([(x + r * sin(a), y0, z + r * cos(a)), (x + r * .86 * sin(a), y1, z + r * .86 * cos(a))], r * .19, r * .03) for a in np.linspace(-1.35, 1.35, n)]
    B.caixa((x, y0 - r * .2, z), (r * 1.5, r * .22, r * 1.3)); B.fio([(x - r * 1.1, y0 + r * .1, z + r * .7), (x + r * 1.1, y0 + r * .1, z + r * .7)], r * .22)
    B.caixa((x, y1 + r * 1.15, z), (r * 1.45, r * .18, r * 1.3))
    for s in (1, -1): caracol(B, V(x + s * r * 1.02, y1 + r * .55, z + r * .95), (0, 0, 1), r * .58, r * .15, pi / 2, 1.4, s, .003, .3)
    B.fio([(x - r * .8, y1 + r * .8, z + r * .9), (x + r * .8, y1 + r * .8, z + r * .9)], r * .2)


def coruja(B, mat='mel', cara='pele', olho_='ouro'):
    """A little owl that stands and looks at us, 1 high from claws to tufts."""
    B.novo(mat); B.elip((0, .40, 0), (.245, .36, .22), rz(-4), .06); plumas(B, V(0, .40, 0), (.255, .37, .23), rz(-4), (0, -1, 0), 150, .10, .040, 2, lambda p: p[1] < .62)
    B.elip((.0, .76, .03), (.265, .205, .20), None, .05); B.novo(cara); [B.elip((.105 * s, .77, .155), (.115, .115, .065), None, .02) for s in (1, -1)]
    for s in (1, -1):
        for i in range(16): a = 2 * pi * i / 16; c = V(.105 * s, .77, .205); B.fio([c + V(cos(a), sin(a), 0) * .055, c + V(cos(a) * .115, sin(a) * .115, -.035)], [.010, .016], .003, .5, (0, 0, 1))
        B.novo(olho_); B.elip((.105 * s, .77, .200), (.056, .056, .036), None, .001); B.novo('escuro'); B.elip((.105 * s, .77, .228), (.030, .030, .016), None, .001); B.novo(mat)
        B.fio(_curva3([(.02 * s, .80, .235), (.10 * s, .865, .20), (.25 * s, .95, .10)], 7), [.020, .032, .012], .01); B.novo(cara)
    B.novo('ouro'); B.fio(_curva3([(0, .755, .24), (0, .72, .27), (0, .675, .245)], 6), [.024, .026, .005], .003); B.novo(mat)
    for s in (1, -1):
        [B.fio(_curva3([V(.19 * s, .62 - .05 * i, .12), V((.265 - .012 * i) * s, .38 - .05 * i, .10 + .01 * i), V((.17 - .035 * i) * s, .06 - .02 * i, .06)], 9), [.045, .062, .012], .004, .45,
            V(.5 * s, 0, 1), sulco=.25) for i in range(4)]
    B.novo('ouro'); [B.fio(_curva3([(x + .03 * j, .07, .12), (x + .045 * j, .02, .19), (x + .05 * j, -.05, .17)], 6), [.024, .024, .006], .004) for x in (-.10, .10) for j in (-1, 0, 1)]


MATS.update(fogo=('#fff0b8', '#ffb040', .5, 0, .1), brasa=('#ffab3a', '#d8481a', .5, 0, .1), brasa2=('#e8571f', '#7a1a10', .5, 0, .3), folha=('#8fae6a', '#2f4a26', .42, 0, .2),
    pedra=('#8d7f86', '#33293a', .55, 0, .2),
            rubi=('#d83a4c', '#5a0a18', .18, 0, .1), safira=('#4a78d0', '#14245a', .18, 0, .1), esmeralda=('#48b07a', '#0d3a26', .18, 0, .1), porta=('#7a5a38', '#2e1d12', .40, .5, .1),
                carvao=('#4a3330', '#150b0b', .6, 0, .2), noite2=('#5a78a8', '#1a2748', .42, 0, .2))


def jano():
    F = campo('#2c4a8c', '#070c22', (.12, .60), .60, 31); G = campo('#ffcf7a', '#8a4a1c', (.70, .60), .60, 32); f = suave(.36, .44, F.X + .02 * np.sin(F.Y * 9))[..., None]
    F.c = (F.c * (1 - f) + G.c * f).astype(np.float32); B = Barro()
    B.novo('leite'); L_ = V(.262, .770, 0); [B.elip(L_ + V(cos(a) * .0, sin(a) * .0, 0), (.001, .001, .001)) for a in (0,)]
    B.fio([L_ + V(cos(a), sin(a), 0) * .036 for a in np.linspace(rad(60), rad(300), 21)], np.interp(np.linspace(0, 1, 21), [0, .5, 1], [.001, .015, .001]), .002, .5, (0, 0, 1))
    g = np.random.default_rng(3)
    for i in range(34):
        p = V(g.uniform(.02, .32), g.uniform(.12, .82), 0); r = g.uniform(.004, .010)
        if np.linalg.norm(p - L_) > .07: [B.fio([p - V(cos(a), sin(a), 0) * r, p + V(cos(a), sin(a), 0) * r], [r * .06, r * .24, r * .06], .001) for a in (0, pi / 2)]
    assenta(F, B, z0=.002, alto=.006, veu=.12, cor_veu='#3a5a9a', sombra=0); B = Barro(); B.novo('mel'); S = V(.548, .775, 0); B.elip(S, (.034, .034, .02))
    [B.fio([S + V(cos(a), sin(a), 0) * .043, S + V(cos(a), sin(a), 0) * (.075 if i % 2 else .115)], [.0065, .001], .001, .5, (0, 0, 1)) for i, a in enumerate(np.linspace(0, 2 * pi, 25)[:-1])]
    assenta(F, B, z0=.002, alto=.006, veu=.25, cor_veu='#ffe2a0', sombra=0)
    B = Barro()   # (the gate of the temple, its two leaves thrown open)
    for s in (1, -1):
        X = .40 + s * .350; B.novo('porta'); B.caixa((X, .30, -.02), (.052, .56, .02), ry(24 * s), .002, .004); B.novo('ouro')
        for j in range(5):
            y = -.10 + .185 * j; [B.fio([(X - .040, y, .0 + .018 * -s), (X + .040, y, .018 * s)], .004), B.anel((X, y + .092, .006), .021, .0045), B.elip((X, y + .092, .006), (.009, .009, .007))]
            [B.elip((X + sx * .042, y, .005 + .018 * s * sx), (.0065, .0065, .006)) for sx in (1, -1)]
    B.novo('leite'); [coluna(B, .40 + s * .285, .02, .76, .028, 'leite', .02) for s in (1, -1)]; B.caixa((.40, .872, .02), (.40, .035, .03)); B.fio([(.0, .836, .05), (.80, .836, .05)], .007)
    [B.elip((.02 + .04 * i, .853, .055), (.007, .009, .006)) for i in range(20)]
    assenta(F, B, z0=.004, alto=.012, veu=.06, cor_veu='#4a3a3a', sombra=.6); B = Barro(); s = .80
    with B.em((.40, -.765, 0), None, s):
        J = pose((0, .95, 0), olha=90, mao_d=(-.29, 1.14, .36), cot_d=(-1, -.9, .1), mao_e=(.30, 1.18, .36), cot_e=(1, -.9, .1), ombro=1.12); pe = J['pe']
        B.novo('pele'); [braco(B, J, l, 1.2) for l in 'de']; e1 = mao(B, J['md'], J['md'] - J['cd'], (.5, 0, 1), 'punho', (-.14, 1, .1), .016, 1.18)
        e2 = mao(B, J['me'], J['me'] - J['ce'], (-.5, 0, 1), 'punho', (.16, 1, .1), .013, 1.18)
        tunica(B, J, 'pano', .5, (.20, .26), 17, 3, 1.08, manga=.45, cinto='ouro'); a, b = pe + V(-.21, -.04, .06), pe + V(.21, -.04, .06)
        capa(B, [[a + V(-.05, .06, -.04), a + V(.06, .06, .05)], [a + V(-.10, -.20, .0), a + V(.04, -.18, .11)], [a + V(-.16, -.55, .0), a + V(-.02, -.55, .11)],
            [a + V(-.20, -.9, 0), a + V(-.02, -.9, .1)]], 'noite2', 9, 3)
        capa(B, [[b + V(-.06, .06, .05), b + V(.05, .06, -.04)], [b + V(-.04, -.18, .11), b + V(.10, -.20, .0)], [b + V(.02, -.55, .11), b + V(.16, -.55, .0)],
            [b + V(.02, -.9, .1), b + V(.20, -.9, 0)]], 'mel', 9, 4); B.novo('ouro')
        [(B.elip(p_ + V(0, .02, .11), (.030, .030, .016)), B.anel(p_ + V(0, .02, .115), .032, .006)) for p_ in (a + V(.05, 0, 0), b - V(.05, 0, 0))]
        k = .37; c = pe + V(0, .165, .02)
        with B.em(c + V(-.062, 0, 0), giro(180, 0, -2), k):
            B.novo('pele'); cranio(B, nariz=.4, corcova=.6, testa=1., cenho=.6, velho=1.); olhos(B, cenho=.5); expressao(B, 'cinza', testa=1., cenho=.6); B.novo('cinza')
            pelo(B, fluxo_mane, lambda p: .34, .05, .026, .036, 110, 4, linha=lambda p: _linha(p) and p[0] > -.17); B.novo('cinza'); barba(B, 1.25, 5)
        with B.em(c + V(.062, 0, 0), giro(0, 0, -2), k):
            B.novo('pele'); cranio(B, nariz=.0, testa=.4, cenho=.1, queixo=.3, pesc=True, sorri=.4); olhos(B); expressao(B, 'mel', testa=.4, cenho=.1, sorri=.4); B.novo('mel')
            pelo(B, fluxo_curto, .19, .044, .012, .02, 130, 6, linha=lambda p: _linha(p) and p[0] > -.17)
        with B.em(c + V(0, -.012, 0), giro(90), k):
            B.novo('ouro'); [B.fio(_curva3([V(.36 + .02, .33, s_ * .60), V(.40, .42, s_ * .36), V(.38, .46, 0)], 11), .024, .004) for s_ in (1, -1)]
            [B.fio(_curva3([V(.39, .335 + .10 * (1 - (z / .6) ** 2), z), V(.42, .39 + .10 * (1 - (z / .6) ** 2), z * 1.10), V(.39, .44 + .10 * (1 - (z / .6) ** 2), z * 1.2)], 7), [.012, .036, .004],
                .003, .4, (1, 0, 0)) for z in np.linspace(-.62, .62, 17)]
        B.novo('ouro'); u = un(V(-.14, 1, .1)); B.fio([e1 - u * .22, e1 + u * .26], .017); B.anel(e1 - u * .29, .062, .016, (0, 0, 1)); B.anel(e1 - u * .29, .032, .008, (0, 0, 1))
        [B.anel(e1 + u * h, .017, .009, u) for h in (.09, .12, -.18)]; t = e1 + u * .26; B.elip(t + u * .015, (.023, .028, .023))
        [B.caixa(t - u * h + V(-.055, .0, 0), (.055, .017, .013), rz(-6)) for h in (.03, .075, .12)]; B.caixa(t - u * .075 + V(-.105, .010, 0), (.013, .062, .013), rz(-6))
        u = un(V(.16, 1, .1)); B.novo('sarda'); B.fio([e2 - u * 1.2, e2 + u * .40], [.014, .016]); B.novo('ouro'); B.elip(e2 + u * .43, (.030, .034, .030)); B.anel(e2 + u * .38, .017, .008, u)
    assenta(F, B, z0=.007, alto=.027, sombra=.65); return fecha(F)


def minerva():
    F = campo('#2f7a56', '#04180f', (.52, .60), .62, 41); clareia(F, .60, .66, .24, '#dff5c0', .35); B = Barro()
    for i, (p, n) in enumerate(((((.66, .05, 0), (.70, .30, 0), (.62, .50, 0), (.70, .72, 0)), 14), (((.70, .30, 0), (.52, .44, 0), (.42, .60, 0)), 10),
        (((.10, .10, 0), (.06, .34, 0), (.14, .56, 0)), 10), (((.62, .50, 0), (.50, .66, 0), (.44, .82, 0)), 10), (((.06, .30, 0), (.18, .44, 0), (.22, .60, 0)), 8),
        (((.68, .2, 0), (.78, .34, 0), (.77, .55, 0)), 9))):
        ramo(B, p, n, .085, .24, 'folha', 'sarda', 'mel', .012, 10 + i)
    assenta(F, B, z0=.002, alto=.008, veu=.34, cor_veu='#1c5038', sombra=.35); B = Barro(); s = .60
    with B.em((.325, -.335, 0), None, s):
        J = pose((0, .95, 0), olha=42, olha_q=55, inclina=2, mao_d=(-.40, 1.20, .30), cot_d=(-.6, -1, .2), mao_e=(.52, 1.36, .20), cot_e=(.1, -1, -.1), olha_c=20, sobe=3, tomba=-4, ombro=.92)
        pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(-.20, .03, .02), pe + V(-.06, .04, -.10)], [pe + V(-.34, -.30, -.02), pe + V(-.12, -.30, -.12)], [pe + V(-.46, -.72, .02), pe + V(-.16, -.74, -.12)],
            [pe + V(-.50, -1.1, .02), pe + V(-.2, -1.1, -.12)]], 'vinho', 11, 4)
        B.novo('pele'); [braco(B, J, l, .92) for l in 'de']; e1 = mao(B, J['md'], J['md'] - J['cd'], (.2, 0, 1), 'punho', (.09, 1, 0), .012, 1.02)
        e2 = mao(B, J['me'], J['me'] - J['ce'], (0, -1, .2), 'punho', (.3, .1, 1), .010, 1.02); tunica(B, J, 'pano', .85, (.21, .27), 19, 6, .96, fem=True, manga=.40, cinto='ouro', pernas='e')
        # the aegis: scales in rows over the shoulders, its edge wound in little snakes
        M = J['Rp']; B.novo('esmeralda'); R0, R1 = roda(pe - J['u'] * .045 + M[:, 0] * .01, M, .10, .19, 112, 25), roda(c - J['u'] * .055, M, .185, .222, 112, 25)
        R1 = R1 - V(0, 1, 0) * (.10 * np.exp(-(np.linspace(-1, 1, 25) / .5) ** 2))[:, None]
        for i in range(9):
            f = i / 8; A = R0 * (1 - f) + R1 * f + J['f'] * .04 * sin(pi * f); m = 19
            for j in range(m):
                u = (j + .5 * (i % 2)) / (m - .5) * 24; k = min(int(u), 23); p = A[k] + (A[k + 1] - A[k]) * (u - k); n_ = un(p - (pe * (1 - f) + (c - J['u'] * .055) * f) + V(0, 0, .06))
                B.cap(p + V(0, .012, 0), p - V(0, .012, 0) + n_ * .006, .015, .0165, .002, .35, n_)
        B.novo('ouro'); B.fio(R0, .010, .002); B.fio(R1, .009, .002)
        for i in range(1, 25, 2):
            p = R1[i]; s_ = 1 if i % 4 == 1 else -1; B.fio(_curva3([p, p + V(.022 * s_, -.028, .015), p + V(-.016 * s_, -.052, .015), p + V(.020 * s_, -.072, .012), p + V(.036 * s_, -.060, .012)],
                13), [.010, .0095, .008, .0075], .002); B.elip(p + V(.040 * s_, -.056, .013), (.014, .0095, .009), rz(30 * s_))
        g_ = c + J['f'] * .205 + V(0, .01, .03); B.elip(g_, (.062, .064, .022), None, .002)
        with B.em(g_ + V(-.006, .004, .0), giro(74), .105): B.novo('mel'); cranio(B, cenho=.8, testa=.5, cheio=1., boca=.5, orelha=False, pesc=False); olhos(B, cenho=.5)
        B.novo('ouro'); [B.fio(_curva3([g_ + V(cos(a), sin(a), 0) * .05, g_ + V(cos(a + .3), sin(a + .3), .1) * .078, g_ + V(cos(a), sin(a), .05) * .098], 7), [.012, .011, .004],
            .002) for a in np.linspace(rad(-20), rad(200), 11)]
        rosto(B, J, .30, lambda b: (b.novo('mel'), coque(b, 3, no=(-.46, -.16)), elmo(b, 'ouro', 'vinho', e=1.085)), dict(fem=True, nariz=.1, sorri=.2), dict(mira=.2))
        B.novo('sarda'); B.fio([e1 + V(-.13, -1.5, 0), e1 + V(.07, .86, 0)], .0115); B.novo('ouro'); t = e1 + V(.07, .86, 0); B.elip(t, (.018, .018, .018))
        B.fio([t, t + V(.008, .10, 0), t + V(.022, .30, 0)], [.014, .036, .003], .002, .4, (0, 0, 1)); E = B.onde(e2)
    with B.em(E + V(.010, .028, .012), rz(-4), .235): coruja(B)
    assenta(F, B, z0=.007, alto=.027, sombra=.6); return fecha(F)


def gema(B, c, r, mat, R=None, seed=1, lados=8):
    """A cut stone that looks at us: a table, eight slopes round it, a girdle."""
    B.novo(mat); R = R if R is not None else rz(0)
    with B.em(c, R, r):
        for i in range(lados):
            a = 2 * pi * i / lados; n_ = un(V(cos(a), sin(a), 1.05)); u = V(-sin(a), cos(a), 0)
            B.caixa(V(cos(a), sin(a), 0) * .62 + V(0, 0, .02), (.30, .40, .16), np.stack([np.cross(u, n_), u, n_], 1), .001, .015)
        B.tambor((0, 0, -.2), (0, 0, .36), .62, .56, .001, .02)


def moeda(B, c, r, R, mat='ouro', k=0):
    n = R[:, 2]; c = np.asarray(c, float); B.novo(mat); B.tambor(c - n * r * .09, c + n * r * .09, r, None, .002, r * .06); B.anel(c + n * r * .09, r * .90, r * .07, n, .001); u, v = R[:, 0], R[:, 1]
    if k % 3 == 0: B.elip(c + n * r * .12, (r * .36, r * .46, r * .12), R, .002)
    elif k % 3 == 1: [B.fio([c + n * r * .12 + (u * cos(a) + v * sin(a)) * r * .16, c + n * r * .12 + (u * cos(a) + v * sin(a)) * r * .68], [r * .10, r * .03], .001) for a in np.arange(8) * pi / 4]
    else: B.anel(c + n * r * .11, r * .46, r * .08, n, .001); B.elip(c + n * r * .12, (r * .18, r * .18, r * .10), R, .001)


def plutao():
    F = campo('#4c2f78', '#0d0718', (.42, .70), .60, 51); X, Y = F.X, F.Y; r_ = np.random.default_rng(4)
    B = Barro(); B.novo('pedra'); g = np.random.default_rng(6)   # (the vault of the deep: hanging stone at both sides)
    for s in (1, -1):
        for i in range(9):
            x = .40 + s * (.21 + .028 * i) + g.normal(0, .01); y = .86 - .015 * i; L = g.uniform(.12, .22) + .035 * i
            B.fio([(x, y + .1, -.03 + .01 * i), (x + g.normal(0, .01), y - L * .5, 0), (x + g.normal(0, .012), y - L, 0)], [.045, .028, .004], .012, .8, (0, 0, 1))
    assenta(F, B, z0=.001, alto=.008, veu=.40, cor_veu='#2a1844', sombra=.3)
    # the crack: a river of light in the earth
    racha = lambda x: .165 + .030 * np.sin(x * 21) + .016 * np.sin(x * 47 + 1); lar = lambda x: .075 * np.exp(-((x - .40) / .30) ** 2) + .012
    B = Barro(); s = .62
    with B.em((.42, -.24, -.05), None, s):
        J = pose((0, .95, 0), olha=112, olha_q=100, inclina=2, curva=6, mao_d=(-.165, 1.02, .38), cot_d=(-1, -.8, .1), mao_e=(.005, 1.135, .38), cot_e=(1, -.6, .2), olha_c=128, sobe=-12, tomba=4,
            ombro=1.12); pe, c, q = J['pe'], J['c'], J['q']
        capa(B, [[pe + V(-.24, .06, .02), pe + V(-.12, .10, -.10), pe + V(.12, .10, -.10), pe + V(.26, .05, .0)],
            [c + V(-.40, -.12, .02), c + V(-.24, -.1, -.12), c + V(.26, -.1, -.12), c + V(.42, -.14, .02)],
            [q + V(-.52, -.35, .02), q + V(-.24, -.3, -.12), q + V(.28, -.3, -.12), q + V(.54, -.35, .02)]], 'vinho', 21, 5)
        B.novo('pele'); [braco(B, J, l, 1.22) for l in 'de']; ax = un(V(.06, 1, -.02)); e1 = mao(B, J['md'], J['md'] - J['cd'], (.3, 0, -1), 'punho', ax, .017, 1.2)
        e2 = mao(B, J['me'], J['me'] - J['ce'], (-.3, 0, -1), 'punho', ax, .017, 1.2)
        tunica(B, J, 'violeta', .55, (.21, .28), 15, 7, 1.08, manga=.6)
        rosto(B, J, .30, lambda b: (b.novo('escuro2'), juba(b, 9, 1.1), b.novo('escuro2'), barba(b, 1.3, 4, onda=.018), veu(b, 'vinho', 'ouro', 78, 1., 1.24), tiara(b, 'ouro', .16, .12)),
            dict(nariz=.2, corcova=.3, testa=1., cenho=.6, cheio=.4), dict(cenho=.5, baixa=.3), 'escuro2')
        m = (e1 + e2) / 2; K0, K1 = B.onde(m - ax * .66), B.onde(m + ax * .115); L_ = .078
    assenta(F, B, z0=.006, alto=.024, sombra=.6)
    # the earth, in broken plates, and the fire of the deep in the crack
    T_ = F.X * 0 + racha(F.X); m = np.abs(Y - T_) < lar(X) * 1.4; luz = np.exp(-((Y - T_) / (lar(X) * 1.2)) ** 2); borda = Y < T_ + lar(X) + .030
    F.c = np.where((borda & (Y < T_ + lar(X) + .03))[..., None], lin(hexa('#2a130c')) + (lin(hexa('#ffc24a')) - lin(hexa('#2a130c'))) * np.clip(luz * 1.25, 0, 1)[..., None], F.c).astype(np.float32)
    F.c = (F.c + (lin(hexa('#fff3c0')) - F.c) * (borda * np.clip(luz - .55, 0, .45) * 2)[..., None]).astype(np.float32)
    F.z = np.where(borda, .003, F.z); F.m = np.where(borda, 0, F.m)
    B = Barro(); B.novo('pedra')
    for s in (1, -1):
        for i in range(15):
            x = -.02 + .06 * i + g.normal(0, .008); y = racha(x) + s * (lar(x) + .034)
            (s > 0 and abs(x - .375) < .050) or B.caixa((x, y + s * .012, .02 + .012 * (s < 0)), (.034, .036, .030), rz(g.uniform(-16, 16)) @ rx(-30 * s) @ ry(g.uniform(-14, 14)), .004, .005)
    for i in range(18): x = -.02 + .05 * i + g.normal(0, .01); B.caixa((x, .018 + g.normal(0, .008), .05), (.034, .045, .03), rz(g.uniform(-20, 20)) @ ry(g.uniform(-20, 20)) @ rx(-25), .004, .006)
    B.novo('sarda')
    for i, (x, s) in enumerate(((.10, -1), (.24, 1), (.60, 1), (.70, -1), (.50, -1), (.34, 1))):
        y = racha(x); q = [V(x, y - .02, .02), V(x + .02 * s, y + .05, .07), V(x + .055 * s, y + .10, .08), V(x + .05 * s, y + .155, .08), V(x + .09 * s, y + .185, .07)]
        B.fio(_curva3(q, 15), [.013, .010, .007, .002], .003); B.fio(_curva3([q[2], q[2] + V(.045 * s, .0, .01), q[2] + V(.07 * s, .035, .0)], 9), [.006, .0045, .001], .003)
        B.fio(_curva3([q[1], q[1] + V(-.035 * s, .03, .01), q[1] + V(-.045 * s, .075, .0)], 9), [.006, .0045, .001], .003)
    for i in range(30):
        x = float(np.clip(.40 + g.normal(0, .17), .05, .75)); y = racha(x) + g.uniform(-.03, .055) * (1.6 if i % 4 == 0 else 1)
        moeda(B, (x, y, .08 + .02 * g.random()), g.uniform(.022, .030), ry(g.uniform(-45, 45)) @ rx(g.uniform(-60, 15)), 'ouro', i)
    for x, y, r, mt in ((.135, .165, .040, 'rubi'), (.270, .125, .040, 'safira'), (.535, .190, .040, 'esmeralda'), (.665, .150, .038, 'rubi'), (.455, .095, .030, 'safira')):
        gema(B, (x, y, .13), r, mt, rz(g.uniform(-30, 30)))
    assenta(F, B, z0=.008, alto=.024, sombra=.45); B = Barro()
    # the key, as long as a man
    d = un(K1 - K0); u = V(d[1], -d[0], 0); B.novo('ouro'); B.fio([K0, K1], .0145); [B.anel(K0 + (K1 - K0) * f, .0145, .0065, d) for f in (.30, .34, .80, .84, .97)]; o = K1 + d * .070
    [B.anel(o + v, r_, .0105, (0, 0, 1), .003) for v, r_ in ((u * L_ * .50, L_ * .50), (-u * L_ * .50, L_ * .50), (d * L_ * .75, L_ * .46))]; B.elip(o, (.020, .020, .017))
    [B.caixa(K0 + d * h - u * .038, (.036, .010, .010), rz(-6)) for h in (.030, .062, .094)]; B.caixa(K0 + d * .062 - u * .070, (.009, .042, .010), rz(-6))
    assenta(F, B, z0=.022, alto=.010, sombra=.6); B = Barro()   # (and his two fists shut on it)
    with B.em((.42, -.24, -.05), None, .62):
        B.novo('pele'); [mao(B, J['m' + l], J['m' + l] - J['c' + l], (.3 if l == 'd' else -.3, 0, -1), 'punho', ax, .017, 1.2) for l in 'de']
    assenta(F, B, z0=.026, alto=.012, sombra=.5); clareia(F, .40, .20, .30, '#ffb648', .40, .16); return fecha(F)


def ciclope(B, x, y, e, mat='mel'):
    """A smith of one eye, in a leather smock, who works the bellows: the whole of him in one stone, for the plane behind."""
    with B.em((x, y, -.02), None, e):
        J = pose((0, .95, 0), olha=30, olha_q=36, inclina=-6, curva=12, mao_d=(.36, 1.22, .20), cot_d=(-.4, -1, .1), mao_e=(.46, 1.12, .10), cot_e=(0, -1, 0), olha_c=66, sobe=-6, tomba=0, ombro=1.18)
        B.novo(mat); torso(B, J, 1.2, 1.4); [braco(B, J, l, 1.35) for l in 'de']
        tunica(B, J, 'sarda', .5, (.22, .28), 11, 5, 1.16, manga=0, cinto=None, pele=mat)
        with B.em(J['cab'], J['Rc'], .32):
            B.novo(mat); cranio(B, nariz=.2, testa=.3, cheio=.6, queixo=.8); [B.elip((.315, -.005, .125 * s), (.085, .080, .085), None, .05) for s in (1, -1)]; O = V(.325, .085, 0)
            B.elip(O, (.085, .085, .110), None, .04); B.elip(O + V(.085, -.004, 0), (.055, .046, .088), None, .006, 1)
            B.novo('olho'); B.elip(O, (.082, .082, .090), None, .001); B.novo('iris'); B.elip(O + V(.080, .002, -.005), (.007, .036, .036), None, .001); B.novo('escuro')
            B.elip(O + V(.0825, .002, -.005), (.007, .019, .019), None, .001)
            B.novo(mat); [B.fio([O + V(.086 * cos(t * 1.1), .046 * v * max(0, 1 - t * t) ** .6 - .004, .092 * sin(t * 1.25)) for t in np.linspace(-1, 1, 11)], .010, .003) for v in (1, -1)]
            B.novo('cabelo'); B.fio(_curva3([(.33, .150, -.20), (.415, .190, -.08), (.425, .185, .02), (.40, .195, .10), (.30, .150, .21)], 13), [.008, .024, .022, .024, .008], .006)
            barba(B, .8, 3, 120, .034, .030)


def vulcano():
    F = campo('#8a2414', '#0c0404', (.44, .44), .56, 61); clareia(F, .44, .36, .28, '#ffb050', .55); B = Barro(); g = np.random.default_rng(8); B.novo('mel')
    # the mouth of the forge, and the two giants at the bellows, low in the stone
    for i in range(15): a = pi * i / 14; B.caixa((.60 + cos(a) * .185, .34 + sin(a) * .22, 0), (.022, .028, .018), rz(np.degrees(a)), .003, .004)
    ciclope(B, .002, -.47, .54); o = V(.185, .085, .10); B.novo('escuro2')   # (and his bellows: two boards, the pleats between, the nose to the fire)
    for i in range(8): f = i / 7; p = V(.150 - .150 * f, .092 + .02 * f, .10); h = .018 + .062 * f; B.fio(_curva3([p - V(0, h, 0), p + V(.006, 0, .035 + .03 * f), p + V(0, h, 0)], 9), .0125, .002)
    B.novo('palha2'); [B.fio([o, o + V(-.10, s_ * .035 + .012, .02), o + V(-.21, s_ * .088 + .026, .02)], [.012, .020, .024], .004) for s_ in (1, -1)]; B.novo('ferro'); B.fio([o + V(-.01, 0, .01), o + V(.10, .03, 0)], [.018, .010], .003)
    assenta(F, B, z0=.001, alto=.013, veu=.26, cor_veu='#5a1a10', sombra=.25); labareda(F, .60, .27, .165, .33, 9, 3, .003, .010); B = Barro(); s = .62
    with B.em((.32, -.345, 0), None, s):
        J = pose((0, .95, 0), olha=40, olha_q=48, inclina=-4, curva=10, mao_d=(-.30, 1.53, .18), cot_d=(-1, .1, .1), mao_e=(.20, 1.02, .36), cot_e=(.8, -.7, .3), olha_c=14, sobe=-20, tomba=-2,
            ombro=1.16); pe, c, q = J['pe'], J['c'], J['q']
        B.novo('pele'); torso(B, J, 1.14, 1.35); [braco(B, J, l, 1.34) for l in 'de']; h_ = un(V(.55, .84, .12)); e1 = mao(B, J['md'], J['md'] - J['cd'], (.4, -.2, 1), 'punho', h_, .017, 1.25)
        d_ = un(V(1, -.10, .05)); e2 = mao(B, J['me'], J['me'] - J['ce'], (0, -1, .2), 'punho', d_, .018, 1.2)
        # the workman's tunic, and the leather over it: a bib, its straps, its skirt
        tunica(B, J, 'mel', .5, (.24, .29), 13, 5, 1.14, manga=.26, cinto=None); u0 = J['u']; b0, b1 = roda(c + u0 * .02, J['Rp'], .203, .192, 44, 13), roda(q + V(0, .11, 0), J['Rq'], .175, .200, 58, 13); B.novo('escuro2')
        pano(B, [b0, b0 * .5 + b1 * .5 + V(0, 0, .02), b1], 3, seed=5, fundo=.10, quina=.04, bainha=0); B.fio(b0, .012, .003)
        [B.fio(_curva3([p_, (p_ + J[o_] + V(k_, .06, .02)) / 2 + V(0, .02, .05), J[o_] + V(k_, .085, .01)], 9), .020, .003, .5, (0, 0, 1)) for p_, o_, k_ in ((b0[1], 'od', .05), (b0[-2], 'oe', -.03))]
        r_ = roda(q + V(0, .13, 0), J['Rq'], .195, .222, 64); r2 = roda(q - V(0, .42, 0), J['Rq'], .300, .335, 60); B.novo('escuro2')
        pano(B, [r_, r_ * .5 + r2 * .5 + V(0, 0, .02), r2], 5, seed=12, fundo=.14, quina=.08); B.novo('sarda'); B.fio(roda(q + V(0, .125, 0), J['Rq'], .226, .254, 110), .030, .003, .5, (0, 0, 1))
        B.novo('ouro'); B.anel(q + V(0, .125, 0) + J['Rq'][:, 0] * .235, .030, .007, J['Rq'][:, 0])
        rosto(B, J, .29, lambda b: (b.novo('cabelo'), cachos(b, .058, .024, 190, 4), b.novo('cabelo'), barba(b, .95, 5, 170, .032, .030), b.novo('mel'),
            b.elip(SK + V(-.09, .20, 0), SR * V(1.0, .98, 1.10), rz(14), .01), b.elip(SK + V(-.17, .42, 0), (.18, .16, .19), None, .08), b.caixa((.20, -.33, 0), (.62, .42, .6), rz(14), .01, .02, 1),
            b.fio(_curva3([(-.44, .10, .10), (-.30, .10, .33), (-.05, .19, .385), (.20, .29, .28), (.33, .345, .0)], 13), .030, .01)), dict(nariz=.2, corcova=.7, testa=1., cenho=1., cheio=.3),
            dict(cenho=1., baixa=.4, mira=0))
        # the hammer
        B.novo('sarda'); B.fio([e1 - h_ * .20, e1 + h_ * .24], .0165); B.novo('ferro'); t = e1 + h_ * .27; u = un(V(h_[1], -h_[0], 0)); R = np.stack([u, h_, np.cross(u, h_)], 1)
        B.caixa(t, (.115, .050, .052), R, .003, .010); B.novo('ouro'); B.anel(t - h_ * .06, .022, .007, h_)
        # the tongs
        B.novo('ferro'); j = e2 + d_ * .20; [B.fio(_curva3([e2 - d_ * .10 + V(0, .018 * s_, .0), e2 + V(0, .012 * s_, 0), j, j + d_ * .09 - V(0, .030 * s_, 0), j + d_ * .17 - V(0, .012 * s_, 0)],
            13), .010, .002) for s_ in (1, -1)]; B.elip(j, (.018, .018, .020)); P = B.onde(j + d_ * .15)
    # the anvil, on its block
    X = .600; Yb = P[1] - .034; B.novo('ferro'); B.caixa((X, Yb - .030, .20), (.120, .028, .055), None, .004, .006)
    B.fio([(X + .11, Yb - .022, .20), (X + .17, Yb - .010, .20), (X + .235, Yb - .002, .20)], [.032, .024, .004], .012, .7, (0, 1, 0))
    B.cap((X, Yb - .055, .20), (X, Yb - .115, .20), .062, .046, .02, .7, (0, 0, 1)); B.caixa((X, Yb - .135, .20), (.100, .024, .06), None, .012, .006); B.novo('sarda')
    B.tambor((X, -.10, .18), (X, Yb - .155, .18), .125, .115); [B.anel((X, y, .18), .120, .006, (0, 1, 0)) for y in (.10, .04)]
    raio(B, (X + .015, Yb + .022, .22), (1, .06, 0), .34, .018, 'brasa', dentes=3, brasa='fogo')
    assenta(F, B, dict(brasa=('#ff9a3a', '#c8401a', .5, 0, .05), fogo=('#ffe49a', '#ff9a30', .5, 0, .05)), z0=.006, alto=.026, sombra=.6)
    B = Barro(); o = V(X - .01, Yb + .03, .3); faiscas(B, o, rad(8), rad(100), .07, .44, 70, 'fogo', 3, .0042, .3); B.novo('fogo')
    [B.fio([o + V(cos(a), sin(a), 0) * .015, o + V(cos(a), sin(a), 0) * L], [.006, .0006], .002) for a, L in zip(np.linspace(rad(12), rad(168), 13), g.uniform(.05, .10, 13))]
    assenta(F, B, z0=.020, alto=.012, sombra=0); clareia(F, X, Yb + .03, .20, '#ff9a40', .32); lambe(F, X, Yb + .06, .50, '#ff5a24', .60); return fecha(F)


def venus():
    F = campo('#d98a86', '#5a2440', (.40, .66), .62, 71, .06); G = campo('#3f9c9c', '#0b3a46', (.40, .10), .5, 72); f = suave(.300, .285, F.Y)[..., None]
    F.c = (F.c * (1 - f) + G.c * f).astype(np.float32); clareia(F, .40, .62, .30, '#ffe6cc', .45); B = Barro()
    nuvem(B, [(.0, .40, 0), (.10, .42, 0), (.20, .37, 0)], .040, 'leite', 3, 4); nuvem(B, [(.62, .36, 0), (.74, .42, 0), (.82, .40, 0)], .040, 'leite', 4, 4)
    assenta(F, B, z0=.001, alto=.005, veu=.45, cor_veu='#c87a80', sombra=.15); B = Barro(); onda(B, -.05, .85, .20, .085, 7, 'turquesa', 'pele', 0, 5, 1)
    assenta(F, B, z0=.002, alto=.008, veu=.22, cor_veu='#2f7f86', sombra=.25); B = Barro()
    # the shell: ribs that open from its hinge, seen from above its lip
    C = V(.40, .045, -.02); B.novo('mel'); n = 17
    for i in range(n):
        a = pi * (.02 + .96 * i / (n - 1)); e = V(cos(a) * .335, sin(a) * .205, .0)
        B.fio(_curva3([C + e * .06, C + e * .55 + V(0, 0, .035), C + e * .93 + V(0, 0, .02), C + e * 1.02 + V(0, 0, -.01)], 11), [.006, .022, .033, .024], .003, .7, (0, 0, 1))
    assenta(F, B, z0=.005, alto=.012, sombra=.5); B = Barro(); s = .450
    with B.em((.395, .056, 0), None, s):
        J = pose((.0, .95, 0), olha=82, olha_q=100, inclina=-5, mao_d=(-.42, 1.30, .22), cot_d=(-.6, -1, .1), mao_e=(.40, 1.66, .10), cot_e=(1, -.3, .1), olha_c=52, sobe=-2, tomba=5, ombro=.90,
            pe_d=(-.10, .09, .02), pe_e=(.16, .09, .12)); pe, c, q = J['pe'], J['c'], J['q']
        # the cloak, that the wind makes a sail of
        arco = _curva3([J['md'] + V(-.03, -.02, -.02), (-.64, 1.52, -.10), (-.56, 1.80, -.14), (-.20, 1.98, -.16), (.18, 1.99, -.14), (.42, 1.88, -.08), J['me'] + V(.03, .04, -.02)], 40)
        dentro = _curva3([J['md'] + V(.01, -.03, -.02), (-.45, 1.48, -.12), (-.40, 1.68, -.16), (-.12, 1.82, -.18), (.12, 1.84, -.16), (.30, 1.78, -.10), J['me'] + V(.01, .0, -.02)], 40)
        B.novo('purpura'); A_ = [arco * (1 - f) + dentro * f + V(0, 0, .05 * sin(pi * f)) for f in np.linspace(0, 1, 9)]
        [B.fio(a, .044 * np.interp(np.linspace(0, 1, 40), [0, .12, .5, .88, 1], [.35, .8, 1, .8, .35]) * (1.15 if i in (0, 3, 5, 8) else .70), .008, .75, (0, 0, 1)) for i, a in enumerate(A_)]
        capa(B, [[J['md'] + V(-.03, .02, .0), J['md'] + V(.02, .0, .02)], [J['md'] + V(-.16, -.22, -.02), J['md'] + V(.0, -.24, .02)], [J['md'] + V(-.36, -.44, -.04), J['md'] + V(-.10, -.52, .0)],
            [J['md'] + V(-.58, -.52, -.04), J['md'] + V(-.28, -.76, .0)]], 'purpura', 9, 4)
        capa(B, [[J['me'] + V(.0, .02, -.04), J['me'] + V(.05, .02, -.04)], [J['me'] + V(.09, -.20, -.10), J['me'] + V(.20, -.12, -.03)],
            [J['me'] + V(.08, -.50, -.04), J['me'] + V(.34, -.36, -.04)], [J['me'] + V(.0, -.78, -.04), J['me'] + V(.32, -.72, -.04)]], 'purpura', 9, 6)
        B.novo('pele'); [braco(B, J, l, .84) for l in 'de']; mao(B, J['md'], J['md'] - J['cd'], (.2, -1, .2), 'cuia', e=.95); mao(B, J['me'], J['me'] - J['ce'], (-.4, 0, 1), 'cuia', e=.95)
        [_pe(B, J['t' + l], un(V(.25 if l == 'e' else -.35, -.35, 1)), V(0, 1, 0), .85) for l in 'de']
        tunica(B, J, 'pano', .88, (.20, .25), 19, 8, .90, fem=True, manga=.42, cinto='ouro', sopro=(-.10, .02, .0))
        rosto(B, J, .285, lambda b: (b.novo('mel'), coque(b, 5, solto=0), [mecha(b, q_, .055, .05, i, .6, .006, V(0, 0, 1), .06, -1, 19, i, vezes=1.3) for i,
            q_ in enumerate(([(-.30, -.16, -.12), (-.55, -.35, -.12), (-.80, -.40, -.1), (-1.15, -.28, -.1)], [(-.28, -.22, -.05), (-.50, -.50, -.05), (-.80, -.62, -.05), (-1.10, -.58, -.05)],
            [(-.26, -.12, .0), (-.60, -.20, .0), (-.90, -.18, 0), (-1.25, -.02, 0)]))], bandos(b), tiara(b, 'ouro', .22)), dict(fem=True), dict(mira=.1, baixa=.2))
    for i, (x, y, r) in enumerate(((.105, .125, .046), (.180, .075, .040), (.655, .100, .048), (.735, .150, .036), (.055, .060, .034), (.590, .055, .036))):
        rosa(B, (x, y, .12), r, rx(-24 + 8 * (i % 3)) @ ry(14 * (-1) ** i), 'rosa', i)
        [B.novo('folha') and B.fio(_curva3([(x, y, .10), (x + cos(a) * r * 1.0, y + sin(a) * r * 1.0, .115), (x + cos(a) * r * 1.7, y + sin(a) * r * 1.7, .10)], 7), [.004, r * .30, .001], .002, .35,
            (0, 0, 1)) for a in (.5 + i, 2.6 + i)]
    for x, y, e, v, a in ((.165, .600, .19, False, 8), (.655, .620, .17, True, -12), (.690, .420, .13, True, 6)):
        with B.em((x, y, .10), rz(a), e): pomba(B, v)
    for i in range(9):
        x, y = ((.09, .47), (.25, .44), (.61, .50), (.56, .74), (.23, .76), (.72, .53), (.10, .34), (.70, .29), (.30, .30))[i]; B.novo('rosa'); B.elip((x, y, .08), (.013, .0085, .004), rz(40 * i))
    assenta(F, B, z0=.007, alto=.026, sombra=.5); return fecha(F)


def vesta():
    F = campo('#8a3a22', '#16060a', (.56, .46), .56, 81); clareia(F, .57, .47, .30, '#ffc060', .60); B = Barro()   # (the round temple from within)
    for i, x in enumerate((.03, .185, .345, .505, .665, .80)): coluna(B, x, .22, .72, .030 + .003 * abs(i - 2.5), 'mel', -.05 + .02 * abs(i - 2.5))
    B.fio(_curva3([(-.05, .80, 0), (.18, .785, -.02), (.40, .78, -.03), (.62, .785, -.02), (.85, .80, 0)], 30), .016, .002)
    B.fio(_curva3([(-.05, .84, 0), (.18, .825, -.02), (.40, .82, -.03), (.62, .825, -.02), (.85, .84, 0)], 30), .010, .002); assenta(F, B, z0=.001, alto=.008, veu=.45, cor_veu='#5a2018', sombra=.3)
    X = .575
    B = Barro(); labareda(F, X, .300, .165, .47, 9, 5, .006, .012, -.05)
    B.novo('leite'); B.torno((X, -.06, .02), (0, 1, 0), [(0, .21), (.05, .215), (.07, .185), (.10, .165), (.25, .160), (.28, .185), (.31, .205), (.335, .215), (.355, .205)], .006); B.novo('ouro')
    [B.anel((X, y, .02), r, .0055, (0, 1, .0)) for y, r in ((.045, .180), (.218, .182), (.288, .214))]
    for i in range(9):
        a = rad(-64 + 16 * i); a2 = rad(-64 + 16 * (i + 1)); p = V(X + .172 * sin(a), .195, .02 + .172 * cos(a)); q = V(X + .172 * sin(a2), .195, .02 + .172 * cos(a2)); B.novo('mel')
        B.elip(p, (.012, .012, .010)); i < 8 and B.fio(_curva3([p, (p + q) / 2 + V(0, -.050, .012), q], 11), [.007, .017, .007], .003, .8, sulco=.3)
    B.novo('escuro2'); [B.elip((X + .017 * i - .162, .309 + .004 * (i % 2), .07), (.014, .014, .02), None, .003) for i in range(20)]; B.novo('sarda')
    [B.fio([V(X, .315, .06) + V(cos(a), sin(a) * .25, sin(a)) * .12, V(X, .345, .03) + V(cos(a), sin(a) * .25, sin(a)) * -.07], .017, .002) for a in np.linspace(.2, 2.9, 6)]
    assenta(F, B, z0=.008, alto=.022, sombra=.5); B = Barro(); s = .62
    with B.em((.215, -.035, .10), None, s):
        J = pose((0, .42, 0), olha=28, olha_q=22, inclina=-12, curva=6, mao_d=(.33, .74, .26), cot_d=(-.2, -1, .3), mao_e=(.36, .78, -.02), cot_e=(0, -1, -.2), olha_c=16, sobe=-6, tomba=-8,
            ombro=.90); pe, c, q, h = J['pe'], J['c'], J['q'], J['cab']; J['pe'] = pe
        B.novo('pele'); [braco(B, J, l, .88) for l in 'ed']; tora = un(V(1, .10, -.05)); e2 = mao(B, J['me'], J['me'] - J['ce'], (0, 1, .3), 'cuia', e=.98)
        e1 = mao(B, J['md'], J['md'] - J['cd'], (0, 1, .2), 'cuia', e=.98)
        tunica(B, J, 'pano', 0, (.2, .2), 17, 5, .92, fem=True, manga=.75, cinto='ouro'); B.novo('pano')   # (the skirt over the bent legs)
        jo = q + V(.36, -.10, .08); B.elip(q + V(.0, .0, 0), (.17, .15, .16), None, .05); B.cap(q + V(.02, .0, .06), jo, .11, .085, .05)
        pano(B, [[q + V(-.17, .10, .05), q + V(-.02, .13, .15), q + V(.10, .12, .13)], [q + V(-.27, -.12, .08), q + V(.02, -.06, .22), jo + V(.02, .08, .02)],
            [q + V(-.42, -.36, .06), q + V(-.02, -.38, .24), jo + V(.07, -.22, .06)], [q + V(-.56, -.46, .04), q + V(-.05, -.50, .24), jo + V(.12, -.42, .06)]], 17, seed=9, fundo=.6)
        # the veil, from the brow to the ground
        k = .30; od = J['od']; capa(B, [[pe + V(-.17, .06, .14), pe + V(-.04, .07, .19)], [od + V(-.17, -.02, .10), od + V(-.02, .06, .13)], [od + V(-.22, -.22, .12), od + V(-.02, -.12, .15)],
            [od + V(-.30, -.44, .12), od + V(-.10, -.34, .15)]], 'leite', 8, 9, bainha=.012)
        capa(B, [[pe + V(.0, .06, .16), pe + V(-.12, .05, .16), pe + V(-.24, .03, .04), pe + V(-.30, .0, -.08)],
            [c + V(-.05, -.14, .24), c + V(-.18, -.16, .22), c + V(-.32, -.18, .08), c + V(-.40, -.22, -.05)],
            [q + V(-.20, -.10, .24), q + V(-.34, -.16, .20), q + V(-.48, -.22, .06), q + V(-.58, -.28, -.05)],
            [q + V(-.34, -.44, .24), q + V(-.50, -.46, .18), q + V(-.66, -.48, .06), q + V(-.78, -.48, -.05)]], 'leite', 13, 3)
        rosto(B, J, k, lambda b: (b.novo('cabelo'), coque(b, 4, solto=0), bandos(b), veu(b, 'leite', 'vinho', 60)), dict(fem=True), dict(baixa=.25))
        o = (e1 + e2) / 2 + V(.02, .035, .0); B.novo('sarda'); B.fio([o - tora * .08, o + tora * .42], .030, .002)
        [B.fio([o + tora * (-.06 + .09 * i) + V(0, .020 - .013 * (i % 3), .024), o + tora * (.03 + .09 * i) + V(0, .018 - .013 * (i % 3), .026)], .0030, .003, neg=1) for i in range(5)]
        B.novo('palha2'); B.elip(o - tora * .085, (.008, .030, .030), rz(6)); [B.anel(o - tora * .092, r_, .0025, tora, .001) for r_ in (.010, .018, .026)]; B.novo('sarda')
        B.fio([o - tora * .02 + V(0, .045, .02), o + tora * .44 + V(0, .055, .02)], .024, .002); B.fio([o + tora * .12 + V(0, .05, .04), o + tora * .20 + V(0, .11, .06)], [.012, .006], .003)
    B.novo('sarda'); [B.fio([(.02 + .012 * i, .030 + .030 * (i % 2), .22 + .02 * i), (.16 + .012 * i, .036 + .030 * (i % 2), .24)], .0155, .001) for i in range(4)]
    assenta(F, B, z0=.010, alto=.025, sombra=.55); B = Barro(); faiscas(B, (X, .42, 0), rad(50), rad(130), .08, .40, 50, 'fogo', 5, .0026, -.1); assenta(F, B, z0=.020, alto=.008, sombra=0)
    lambe(F, X, .50, .50, '#ff9438', .45); clareia(F, X, .48, .34, '#ffa040', .28); return fecha(F)


def lituo(o, d, L, r, n=70, voltas=1.35):
    """The augur's staff: straight, and wound at its head like a shell. → its line."""
    d = un(d); u = V(d[1], -d[0], 0); t = np.linspace(0, 1, n); a = t * voltas * 2 * pi; R = r * (1 - .72 * t); c = o + d * L + u * r; q = [c - u * cos(x) * k + d * sin(x) * k for x, k in zip(a, R)]
    return np.vstack([[o, o + d * L * .5], q])


def augure():
    F = campo('#c07a78', '#1a1638', (.60, .30), .66, 91, .07); clareia(F, .66, .30, .26, '#ffd9a0', .60); f = suave(.45, .90, F.Y)[..., None] * .55
    F.c = (F.c * (1 - f) + lin(hexa('#241f52')) * f).astype(np.float32); B = Barro()
    nuvem(B, [(.60, .330, 0), (.68, .345, 0), (.80, .350, 0)], .030, 'leite', 3, 4, .4); nuvem(B, [(.38, .365, 0), (.46, .360, 0)], .020, 'leite', 8, 4, .4)
    [B.fio(_curva3([(x0, y_, 0), (x0 * .5 + x1 * .5, y_ + .006, 0), (x1, y_ - .002, 0)], 15), [.001, .007, .001], .002, .4, (0, 0, 1)) for x0, x1,
        y_ in ((.36, .72, .322), (.50, .84, .305), (.55, .74, .385))]; B.novo('leite'); g = np.random.default_rng(5)
    x, w, h, y = .625, .150, .085, .205; B.caixa((x, y - .006, 0), (w * .62, .006, .014)); B.caixa((x, y + h + .004, .004), (w * .56, .006, .012))
    B.fio([(x - w * .60, y + h + .012, .008), (x, y + h + .050, .008), (x + w * .60, y + h + .012, .008)], .0055)
    [B.fio([(x + w * (-.45 + .18 * i), y, .010), (x + w * (-.45 + .18 * i), y + h, .010)], .0062, .001) for i in range(6)]   # (one temple, far off, on its hill, and the wall about it)
    [B.caixa((.42 + .024 * i, .170, .014), (.0085, .010, .008)) for i in range(18)]; B.caixa((.62, .150, .010), (.24, .014, .008))
    B.fio(_curva3([(.30, .15, 0), (.45, .195, .0), (.62, .20, 0), (.85, .19, 0)], 20), [.05, .03, .05], .02, .3, (0, 0, 1)); assenta(F, B, z0=.001, alto=.006, veu=.35, cor_veu='#7a4a66', sombra=.2)
    # what he has cut out of the sky with his staff: the quarters of a wheel, and in it the birds, that make an eagle of birds
    B = Barro(); O_ = V(.580, .605, 0); B.novo('ouro'); [B.fio([O_ + V(cos(a), sin(a), 0) * r for a in np.linspace(0, 2 * pi, 73)], w, .001) for r, w in ((.200, .0028), (.188, .0012))]
    [B.fio([O_ - V(cos(a), sin(a), 0) * .200, O_ + V(cos(a), sin(a), 0) * .200], .0014, .001) for a in (rad(12), rad(102))]; assenta(F, B, z0=.002, alto=.003, sombra=.2); B = Barro()
    A_ = [(0, .100, .9), (.030, .062, .8), (-.030, .062, .8), (0, .020, 1.), (.062, .040, .9), (-.062, .040, .9), (.108, .066, .95), (-.108, .066, .95), (.150, .100, 1.), (-.150, .100, 1.),
        (.142, .036, .9), (-.142, .036, .9), (.092, .006, .8), (-.092, .006, .8),
        (0, -.045, .9), (.036, -.092, .85), (-.036, -.092, .85), (0, -.112, .8)]   # (each a bird; all of them one eagle)
    for i, (x, y, k_) in enumerate(A_):
        v = 1 if x > 0 else -1 if x < 0 else 0; e = .150 * k_ * .74; b = .55 + .3 * (i % 2)
        with B.em(O_ + V(x, y, .01 + .004 * (i % 3)), rz(-20 * v + 6 * (-1) ** i), 1.):
            B.novo('pele')
            for s_ in (1, -1):
                q_ = _curva3([(.02 * s_ * e, .02 * e, 0), (.20 * s_ * e, .20 * b * e, .02 * e), (.46 * s_ * e, .08 * b * e, 0)], 9); B.fio(q_, np.array([.075, .085, .010]) * e, .02 * e, .4, (0, 0, 1))
                [B.fio([q_[k], q_[k] + V(.03 * s_, -.16, 0) * e, q_[k] + V(.05 * s_, -.24, 0) * e], [.030 * e, .034 * e, .004 * e], .008 * e, .4, (0, 0, 1)) for k in (2, 4, 6)]
            B.elip((0, -.02 * e, .02 * e), (.060 * e, .150 * e, .055 * e), None, .02 * e); B.fio([(0, .10 * e, .02 * e), (.02 * e, .20 * e, .02 * e)], [.040 * e, .010 * e], .02 * e)
            [B.fio([(0, -.12 * e, 0), (.07 * s_ * e, -.28 * e, 0)], [.03 * e, .034 * e], .01 * e, .4, (0, 0, 1)) for s_ in (-1, 0, 1)]
    assenta(F, B, z0=.004, alto=.008, sombra=.35); B = Barro(); s = .62
    with B.em((.235, -.305, 0), None, s):
        J = pose((0, .95, 0), olha=36, olha_q=44, inclina=5, mao_d=(.24, 1.40, .30), cot_d=(-.3, -1, .3), mao_e=(.20, 1.10, .22), cot_e=(0, -1, .2), olha_c=10, sobe=12, tomba=2, ombro=.98)
        pe, c, q, h = J['pe'], J['c'], J['q'], J['cab']; Rc = J['Rc']; k = .30; at = lambda *v: h + Rc @ V(*v) * k; od = J['od']
        d = un(V(.10, 1, .05)); B.novo('pele'); braco(B, J, 'd', .92); braco(B, J, 'e', .92); e1 = mao(B, J['md'], J['md'] - J['cd'], (.2, .1, 1), 'punho', d, .012, 1.12)
        mao(B, J['me'], J['me'] - J['ce'], (0, .2, 1), 'cuia', e=1.08); tunica(B, J, 'pano', .85, (.21, .27), 17, 4, 1.0, manga=.55, cinto=None)
        # the toga: over the head, round the back, its great fold from under the arm to the shoulder
        capa(B, [[pe + V(.0, .06, .16), pe + V(-.12, .05, .16), pe + V(-.24, .03, .04), pe + V(-.30, .0, -.08)],
            [c + V(-.13, -.12, .22), c + V(-.22, -.14, .20), c + V(-.30, -.18, .08), c + V(-.36, -.22, -.05)],
            [q + V(-.10, -.10, .24), q + V(-.24, -.2, .20), q + V(-.34, -.3, .06), q + V(-.42, -.34, -.05)],
            [q + V(-.16, -.7, .24), q + V(-.30, -.75, .20), q + V(-.42, -.75, .06), q + V(-.50, -.75, -.05)]], 'purpura', 13, 3)
        capa(B, [[pe + V(-.17, .06, .14), pe + V(-.02, .07, .19)], [od + V(-.17, -.02, .10), od + V(.01, .06, .13)], [od + V(-.20, -.18, .12), od + V(.05, -.11, .17)],
            [od + V(-.20, -.36, .12), od + V(-.03, -.24, .17)]], 'purpura', 8, 9, bainha=.012)
        B.novo('purpura'); pano(B, [[c + V(-.26, -.10, .16), c + V(-.27, -.22, .14), q + V(-.28, .02, .12)], [c + V(-.08, -.16, .24), c + V(-.06, -.30, .25), q + V(-.06, -.06, .26)],
            [c + V(.10, -.04, .20), c + V(.14, -.22, .22), q + V(.16, .02, .20)], [J['oe'] + V(.02, .04, .06), J['ce'] + V(.02, .02, .08), J['ce'] + V(.10, -.12, .02)]], 11, seed=6, bainha=0,
            fundo=.55); pano(B, [[c + V(-.20, -.22, .16), q + V(-.04, .02, .25), q + V(.18, .06, .16)], [q + V(-.20, -.22, .22), q + V(.0, -.26, .27), q + V(.24, -.20, .14)],
            [q + V(-.22, -.70, .22), q + V(.02, -.74, .26), q + V(.30, -.68, .12)]], 13, seed=7, fundo=.55); B.novo('ouro')
        rosto(B, J, k, lambda b: (b.novo('cinza'), pelo(b, fluxo_curto, .15, .042, .012, .03, 120, 5, linha=lambda p: _linha(p) and p[0] > .02), b.novo('cinza'),
            barba(b, 1.45, 8, 150, .036, .036, onda=.024), veu(b, 'purpura', None, 72, .9)), dict(nariz=.5, corcova=.8, testa=1., cenho=.4, velho=1., magro=.0), dict(mira=.0, cenho=.3), 'cinza')
        B.novo('ouro'); L = lituo(e1 - d * .12, d, .30, .085); B.fio(L, np.interp(np.linspace(0, 1, len(L)), [0, .03, 1], [.0125, .0135, .011]), .001)
        [B.anel(e1 + d * h_, .0145, .006, d) for h_ in (.08, .10)]
    B.novo('verde'); g = np.random.default_rng(3); [B.fio(_curva3([(x, -.02, .22), (x + .01, .03, .23), (x + g.normal(0, .02), .055 + .03 * g.random(), .22)], 6), [.007, .008, .001], .002, .4,
        (0, 0, 1)) for x in g.uniform(0, .8, 60)]; assenta(F, B, z0=.007, alto=.026, sombra=.55); return fecha(F)


FAZ = dict(jupiter=jupiter, marte=marte, netuno=netuno, jano=jano, minerva=minerva, plutao=plutao, vulcano=vulcano, venus=venus, vesta=vesta, augure=augure)
MATS.update(violeta=('#5c4a86', '#1c1438', .42, 0, .25), palha2=('#e6bd62', '#7a4a14', .44, 0, .2), labio=('#e0a183', '#93503a', .34, 0, .1), iris=('#8f6238', '#4a2a16', .20, 0, .0), escuro2=('#6a5148', '#1d1211', .42, 0, .2))
if __name__ == '__main__': banca('romano', FAZ)
