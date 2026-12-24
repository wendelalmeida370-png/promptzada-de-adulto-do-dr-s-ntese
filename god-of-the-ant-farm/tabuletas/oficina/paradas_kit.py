# as miniaturas do mapa: cada parada da Jornada é uma peça sólida num pedaço de chão, feita de formas simples e
# iluminada de verdade (sol, sombra, céu, reentrâncias) por um traçador de raios de bolso. Só numpy.
#   c = Cena(); c.caixa((x, y, z), (lx, ly, lz), cor, gira=, redondo=); c.cil(...); …; c.pinta(px) → RGBA (0 a 1)
# x para a direita, y para o alto, z para quem olha; a peça inteira cabe num raio de 1.
import numpy as np, math
F = np.float32
def cor(s): return np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], F) ** 2.2
def comp(a): return np.sqrt(np.einsum('ij,ij->i', a, a))
class Cena:
    def __init__(s): s.l = []; s.g = 0.; s.o = np.zeros(3, F); s.e = 1.
    def em(s, x, y, z, gira=0., esc=1.): s.o = np.array([x, y, z], F); s.g = gira; s.e = esc; return s
    def poe(s, f, c, raio, centro, luz=0., brilho=.12, risca=None):
        # f mede em coordenadas da peça; aqui entra o lugar dela
        o, g, e = s.o.copy(), s.g, s.e; C, S = math.cos(g), math.sin(g); centro = np.array(centro, F)
        def d(p):
            q = p - o; x = (C * q[:, 0] - S * q[:, 2]) / e; z = (S * q[:, 0] + C * q[:, 2]) / e; return f(np.stack([x, q[:, 1] / e, z], 1)) * e
        def loc(p): q = p - o; return np.stack([(C * q[:, 0] - S * q[:, 2]) / e, q[:, 1] / e, (S * q[:, 0] + C * q[:, 2]) / e], 1)
        w = np.array([C * centro[0] + S * centro[2], centro[1], -S * centro[0] + C * centro[2]], F) * e + o
        s.l.append(dict(d=d, loc=loc, c=cor(c) if isinstance(c, str) else c, luz=luz, br=brilho, ri=risca, w=w, r=raio * e)); return s
    def caixa(s, c, t, tinta, gira=0., redondo=.012, **k):
        c = np.array(c, F); h = np.array(t, F) / 2 - redondo; C, S = math.cos(gira), math.sin(gira)
        def f(p): q = p - c; a = np.abs(np.stack([C * q[:, 0] - S * q[:, 2], q[:, 1], S * q[:, 0] + C * q[:, 2]], 1)) - h; return comp(np.maximum(a, 0)) + np.minimum(a.max(1), 0) - redondo
        return s.poe(f, tinta, float(np.linalg.norm(h)) + redondo, c, **k)
    def cil(s, c, r, h, tinta, r2=None, redondo=.01, deita=None, **k):   # c: o centro da base; r2: o raio do alto; deita: 'x' ou 'z'
        c = np.array(c, F); r2 = r if r2 is None else r2; inc = (r - r2) / h; co = 1 / math.sqrt(1 + inc * inc)
        def f(p):
            q = p - c; y = q[:, {'x': 0, 'z': 2, None: 1}[deita]]; a, b = {'x': (1, 2), 'z': (0, 1), None: (0, 2)}[deita]; R = np.hypot(q[:, a], q[:, b])
            dx = (R - (r - inc * y)) * co + redondo; dy = np.abs(y - h / 2) - h / 2 + redondo; return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - redondo
        m = c.copy(); m[{'x': 0, 'z': 2, None: 1}[deita]] += h / 2; return s.poe(f, tinta, math.hypot(max(r, r2), h / 2), m, **k)
    def bola(s, c, r, tinta, corta=None, **k):   # r: número ou (rx, ry, rz); corta: só acima desta altura
        c = np.array(c, F); r = np.array([r] * 3 if np.isscalar(r) else r, F)
        def f(p):
            q = (p - c); a = comp(q / r); b = comp(q / (r * r)); d = a * (a - 1) / np.maximum(b, 1e-5); return d if corta is None else np.maximum(d, corta - p[:, 1])
        return s.poe(f, tinta, float(r.max()), c, **k)
    def telha(s, c, t, tinta, gira=0., **k):   # duas águas: c a base no meio; t (comprimento em x, altura, largura em z)
        c = np.array(c, F); L, H, W = t; n = np.array([W / 2, H], F); n = np.array([H, W / 2], F) / math.hypot(H, W / 2); C, S = math.cos(gira), math.sin(gira)
        def f(p): q = p - c; x, z = C * q[:, 0] - S * q[:, 2], S * q[:, 0] + C * q[:, 2]; return np.maximum.reduce([np.abs(z) * n[0] + (q[:, 1] - H) * n[1], np.abs(x) - L / 2, -q[:, 1]])
        return s.poe(f, tinta, math.hypot(L / 2, max(H, W / 2)), c + np.array([0, H / 2, 0], F), **k)
    def cone(s, c, r, h, tinta, lados=0, gira=0., **k):   # lados = 4: pirâmide
        c = np.array(c, F); q0 = math.hypot(r, h)
        def f(p):
            q = p - c
            if lados == 4: C, S = math.cos(gira), math.sin(gira); R = np.maximum(np.abs(C * q[:, 0] - S * q[:, 2]), np.abs(S * q[:, 0] + C * q[:, 2]))
            else: R = np.hypot(q[:, 0], q[:, 2])
            return np.maximum((R * h + (q[:, 1] - h) * r) / q0, -q[:, 1])
        return s.poe(f, tinta, max(r * 1.42, h) , c + np.array([0, h * .3, 0], F), **k)
    def toro(s, c, R, r, tinta, eixo='y', arco=None, **k):   # arco: só acima desta altura
        c = np.array(c, F); i, a, b = {'y': (1, 0, 2), 'z': (2, 0, 1), 'x': (0, 1, 2)}[eixo]
        def f(p): q = p - c; d = np.hypot(np.hypot(q[:, a], q[:, b]) - R, q[:, i]) - r; return d if arco is None else np.maximum(d, arco - p[:, 1])
        return s.poe(f, tinta, R + r, c, **k)
    def pau(s, a, b, r, tinta, r2=None, **k):
        a, b = np.array(a, F), np.array(b, F); v = b - a; vv = float(v @ v); r2 = r if r2 is None else r2
        def f(p): q = p - a; t = np.clip(q @ v / vv, 0, 1); return comp(q - t[:, None] * v) - (r + (r2 - r) * t)
        return s.poe(f, tinta, math.sqrt(vv) / 2 + max(r, r2), (a + b) / 2, **k)
    # ------------------------------ a luz ------------------------------
    def perto(s, p, qual=False):
        d = np.full(len(p), 9., F); m = np.zeros(len(p), np.int16)
        for i, o in enumerate(s.l):
            esf = comp(p - o['w']) - o['r']; k = esf < np.minimum(d, 9.)
            if not k.any(): continue
            v = o['d'](p[k]).astype(F); j = np.nonzero(k)[0]; b = v < d[j]; j = j[b]; d[j] = v[b]; m[j] = i
        return (d, m) if qual else d
    def anda(s, p, v, n, longe, folga=.92):
        t = np.zeros(len(p), F); vivo = np.arange(len(p)); bate = np.zeros(len(p), bool); fresta = np.ones(len(p), F)
        for _ in range(n):
            if not len(vivo): break
            q = p[vivo] + v * t[vivo][:, None]; d = s.perto(q); fresta[vivo] = np.minimum(fresta[vivo], np.where(t[vivo] > .02, 9 * d / np.maximum(t[vivo], .02), 1)); b = d < .0022; bate[vivo[b]] = True; t[vivo] += np.maximum(d, .002) * folga; vivo = vivo[~b & (t[vivo] < longe)]
        return t, bate, fresta
    def pinta(s, px=600, sol=(-.52, .74, .50), quente=(1.0, .84, .60), ceu=(.40, .52, .74), vista=1.30, alto=.36, inc=36., az=24.):
        a, b = math.radians(inc), math.radians(az); fr = np.array([math.sin(b) * math.cos(a), math.sin(a), math.cos(b) * math.cos(a)], F); la = np.array([math.cos(b), 0, -math.sin(b)], F); ci = np.cross(fr, la).astype(F)
        g = (np.arange(px) + .5) / px * 2 - 1; X, Y = np.meshgrid(g, -g); p = (X.ravel()[:, None] * la + Y.ravel()[:, None] * ci) * vista + np.array([0, alto, 0], F) + fr * 4; p = p.astype(F); v = -fr
        t, bate, _ = s.anda(p, v, 90, 9.); H = np.nonzero(bate)[0]; q = p[H] + v * t[H][:, None]; _, m = s.perto(q, True)
        e = .0025; N = np.stack([s.perto(q + np.array(k, F) * e) - s.perto(q - np.array(k, F) * e) for k in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1); N /= np.maximum(comp(N), 1e-5)[:, None]
        sol = np.array(sol, F); sol /= np.linalg.norm(sol); q2 = q + N * .012; _, sb, fresta = s.anda(q2, sol, 46, 3.); luz = np.clip(N @ sol, 0, 1) * np.where(sb, 0, np.clip(fresta, 0, 1) ** .8)
        ao = np.ones(len(q), F)
        for k, h in enumerate((.03, .08, .17, .32)): ao -= np.clip(h - s.perto(q + N * h), 0, h) / h * (.26, .24, .18, .14)[k]
        ao = np.clip(ao, .12, 1); base = np.zeros((len(q), 3), F); emi = np.zeros(len(q), F); br = np.zeros(len(q), F)
        for i, o in enumerate(s.l):
            j = m == i
            if not j.any(): continue
            base[j] = o['c'] if o['ri'] is None else o['ri'](o['loc'](q[j]), o['c'], N[j]); emi[j] = o['luz']; br[j] = o['br']
        meio = sol + fr; meio /= np.linalg.norm(meio); esp = np.clip(N @ meio, 0, 1) ** 34 * luz * br * 5; borda = (1 - np.clip(N @ fr, 0, 1)) ** 3 * .22 * ao
        c = base * (luz[:, None] * np.array(quente, F) * 2.5 + (ao * (.5 + .5 * N[:, 1]))[:, None] * np.array(ceu, F) * .82 + (ao * np.clip(.5 - .5 * N[:, 1], 0, 1))[:, None] * np.array([.30, .20, .12], F)) + esp[:, None] * np.array(quente, F) + borda[:, None] * np.array([.75, .62, .42], F) * .5
        c = c * (1 - np.clip(emi, 0, 1))[:, None] + base * emi[:, None] * 1.6; c = c * (1 + c * .12) / (1 + c * .55); c = np.clip(c, 0, 1) ** (1 / 2.2)
        I = np.zeros((px * px, 4), F); I[H, :3] = c; I[H, 3] = 1
        # a sombra no chão do mapa, para lá do pedaço de terra
        R = np.nonzero(~bate)[0]; k = (0 - p[R][:, 1]) / v[1]; q = p[R] + v * k[:, None]; pe = comp(q * np.array([1, 0, 1], F)) < 1.7; R, q = R[pe], q[pe]; q[:, 1] = .004; _, sb, fr2 = s.anda(q, sol, 34, 3.); ch = np.clip(s.perto(q) / .12, 0, 1)
        I[R, 3] = np.maximum(np.where(sb, .62, .62 * (1 - np.clip(fr2, 0, 1))), .5 * (1 - ch) ** 2); I[R, :3] = np.array([.03, .025, .05], F); return I.reshape(px, px, 4), H
