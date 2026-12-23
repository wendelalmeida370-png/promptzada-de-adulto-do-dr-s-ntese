# medidas: the ruler held against the horse. Everything is measured on the skin itself (the field), in the standing square and without the hair, but for the four marked (*), which are
# places inside the body and are read from the bones; the last lines look at the moment (the rest): which hooves are on the ground.
#   python arte/gente/cavalo/medidas.py [h=.006]       the table; it ends with an error if anything strays by more than 5 % (the angles: 3 degrees)
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
from cavalo import ESQ, POSES, OLHO, ARTIC, POLL, Hd, H, massas
from massa import Campo, nrm

def mede(h=.006):
    L = massas(False); c = Campo(L); v = c.pele(h)[0]; T = []
    def corte(p, d, alc=1.2, n=2400):
        """Where a line enters and leaves the body, looking from both ends: the breadth it takes there."""
        p, d = np.array(p, float), nrm(d); t = np.linspace(-alc / 2, alc / 2, n); f = c.mede(p + d * t[:, None]); j = np.flatnonzero((f[:-1] < 0) != (f[1:] < 0)); x = t[j] + (t[1] - t[0]) * f[j] / (f[j] - f[j + 1]); return x[0], x[-1]
    vao = lambda p, d, alc=1.2: np.ptp(corte(p, d, alc)); topo = lambda z: corte((0, 1.3, z), (0, 1, 0), 1.6)[1] + 1.3
    z = lambda a, b: np.arange(a, b, .005); m = lambda *q: np.logical_and.reduce(q); X, Y, Z = v.T
    a = lambda nome, quer, tem, grau=False: T.append((nome, quer, tem, grau))
    a('withers, height', 1.48, max(topo(q) for q in z(.30, .43))); a('croup, height', 1.47, max(topo(q) for q in z(-.50, -.25))); a('back, lowest', 1.40, min(topo(q) for q in z(-.18, .22)))
    s = (v - POLL) @ Hd; cab = m(Z > 1.0, Y > 1.4); a('head, poll to muzzle', .58, s[cab].max()); zc = max(z(.30, .43), key=topo); a('neck, poll to withers', .80, math.hypot(POLL[1] - topo(zc), POLL[2] - zc))
    a('point of shoulder to buttock', 1.50, Z[m(X > .09, X < .2, Y > .9, Y < 1.08)].max() - Z[m(X > .03, Y > 1.0, Y < 1.34)].min())
    a('chest, depth', .67, topo(.40) - (corte((0, 1.1, .34), (0, 1, 0), 1.4)[0] + 1.1)); a('elbow, height (*)', .80, ARTIC['antebraco'][1])
    a('neck, deep at the shoulder', .62, vao((0, 1.24, .53), (0, .465, -.385), 1.0)); a('neck, deep behind the jaw', .33, min(w for w in (vao((0, 1.79, .875), (0, math.cos(q), -math.sin(q)), .9) for q in np.radians(np.arange(0, 70, 5))) if w > .2))
    B = lambda *q: 2 * X[m(*q)].max(); q = np.abs(s - OLHO['s']) < .02; a('head, broad at the eyes', .21, B(cab, q)); a('chest, broad', .40, B(Z > .62, Z < .75, Y > .9, Y < 1.15)); a('barrel, broad', .56, B(np.abs(Z) < .12, Y > .9)); a('hips, broad', .50, B(Z < -.25, Z > -.40, Y > 1.24, Y < 1.42))
    # the legs: the joints where the leg swells
    F, T_ = m(X > .04, X < .2, Z > .25), m(X > .04, X < .22, Z < -.35)
    def larga(sel, y0, y1, eixo):
        """The height where the leg is broadest between two heights (the middle of the swelling)."""
        ys = np.arange(y0, y1, .004); w = np.array([np.ptp(v[m(sel, np.abs(Y - y) < .005)][:, eixo]) for y in ys]); j = w > w.max() - .0025; return ys[j].mean()
    a('knee, height', .45, larga(F, .41, .53, 0)); a('fetlock before, height', .215, larga(F, .17, .28, 0)); q = m(T_, Y > .45, Y < .66); a('point of hock, height', .55, Y[q][np.argsort(Z[q])[:12]].mean()); a('fetlock behind, height', .225, larga(T_, .18, .29, 0)); a('stifle, height (*)', .88, ARTIC['tibia'][1])
    a('cannon, from the side', .08, vao((.112, .33, .47), (0, 0, 1), .3)); a('cannon, from before', .045, vao((.112, .33, .499), (1, 0, 0), .12))
    def inclina(x, z0, ya, yb):  # (the front line of the pastern against the ground)
        p = [corte((x, y, z0), (0, 0, 1), .5)[1] + z0 for y in (ya, yb)]; return math.degrees(math.atan2(yb - ya, p[0] - p[1]))
    a('pastern before, degrees', 48, inclina(.112, .52, .115, .175), True); a('pastern behind, degrees', 52, inclina(.118, -.62, .115, .185), True)
    q = m(F, Y < .02); a('hoof, across', .125, np.ptp(X[q])); a('hoof, high at the toe (*)', .085, ARTIC['casco'][1] - .003)
    a('eye, down the head, of its length (*)', .43, OLHO['s'] / s[cab].max()); a('eye, the globe (*)', .021, OLHO['r'])
    return T, L

if __name__ == '__main__':
    k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); T, L = mede(float(k.get('h', .006))); mau = 0; print('%-36s %8s %8s %8s' % ('', 'wanted', 'has', 'off'))
    for n, q, t, g in T: d = t - q if g else 100 * (t / q - 1); ruim = abs(d) > (3 if g else 5); mau += ruim; print('%-36s %8.3f %8.3f %+7.1f%s%s' % (n, q, t, d, '°' if g else '%', '  <<' if ruim else ''))
    M = ESQ.quadros(POSES['repouso']); v = Campo(L, M).pele(.006)[0]
    for o, n in (('cascoE', 'fore left'), ('cascoD', 'fore right'), ('cascoTE', 'hind left (resting on its toe)'), ('cascoTD', 'hind right')):
        R, t = M[o]; q = (v - t) @ R - ESQ.cab[o]; b = np.linalg.norm(q, axis=1) < .14; print('%-36s lowest %+.4f m' % ('hoof, ' + n, v[b, 1].min()))
    sys.exit(mau > 0)
