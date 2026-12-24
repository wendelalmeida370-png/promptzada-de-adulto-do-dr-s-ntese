# romano_b_coisas: what the people of hand B wear and hold, and the places they stand in — the tunic and the skirt that hang on a body, the cuirass and its
# straps, the helmets, the shields, the columns, the trees and their leaves —, and what is painted on the field behind: moon, stars, clouds, dust of gold.
from romano_b_corpo import *
from romano_b_corpo import _rx, _ry, _rz
from romano_b_feras import Couro, pena3


# ------------------------------ cloth on a body ------------------------------
def veste(G, tag='tunica', seed=1, folga=.012, ate=.42, n=11, manga=.55, vento=(0, 0, 0), cinto='cinto', r=.012, gola=.0, saia=True, abre=1., tronco=True, barra=None, pregas=False, arcos=4):
    """A tunic pinned and girt: the trunk under cloth, folds from the shoulders to the belt, short sleeves, the skirt (saia3)."""
    Q, g = G.Q.em(tag=tag), np.random.default_rng(seed); Q.grupo(); R = np.stack([G.x, G.y, G.z], 1); e = folga; h, k = G.h, G.g
    C = Couro(Q, tag, .07); at = lambda x, y, z: h + R @ v3(x, y, z)
    C.elip(at(0, .03, 0), (.150 + e, .11, .100 + e), R); C.elip(at(0, .16, .004), (.128 * k + e, .15, .092 * k + e), R); C.elip(at(0, .345, 0), (.164 * k + e, .160, .116 * k + e), R); C.cap(at(-.140, .470, -.016), at(.140, .470, -.016), .056 * k + e)
    P = []
    if not tronco: Q.M.I, Q.M.X, Q.M.T = Q.M.I[:-4], Q.M.X[:-4], Q.M.T[:-4]   # (a cuirass goes there: the sleeves and the skirt only)
    if tronco:   # (the cloth falls from the two shoulders: folds that gather to the girdle, others that hang in slack bows from shoulder to shoulder)
        for lado in (1, -1):
            for i in range(n):
                s = 1 if i % 2 else -1; t = (i // 2 + .5) / (n / 2); x0 = s * (.150 - .075 * t + g.normal(0, .008)); x1 = s * (.128 - .150 * t + g.normal(0, .016)); m_ = (x0 + x1) / 2 + s * g.uniform(.0, .022)
                P.append((curva3([at(x0, .515, .02 * lado), at(x0 * 1.02, .43, .12 * lado), at(m_, .29, .13 * lado), at(x1 * .95, .16, .12 * lado), at(x1 * .9, .10, .11 * lado)], 4), g.uniform(.55, 1.45), (.35, .8, 1., 1.15, .8)))
            for j in range(arcos if lado > 0 else min(arcos, 2)):
                d_ = .035 + .052 * j; w_ = .105 + .010 * j
                P.append((curva3([at(u * w_ + g.normal(0, .003), .515 - d_ * (1 - u * u) + .006 * abs(u), .12 * lado) for u in np.linspace(-1, 1, 7)], 3), g.uniform(.8, 1.25), (.25, .9, 1.1, .9, .25)))
    for L, w, q in P:
        for _ in range(2): N = C.normal(L); N /= np.maximum(np.linalg.norm(N, axis=1)[:, None], 1e-6); L = L - N * C.dist(L)[:, None]
        Q.fio(L + N * r * .25, np.array(q) * r * w, r * .75, tag)
    if tronco:   # (the slack that falls over the girdle)
        for i in range(16):
            a = 2 * pi * (i + g.uniform(.2, .8)) / 16; u = v3(cos(a) * .130 * k, 0, .004 + sin(a) * .096 * k); o_ = v3(cos(a), 0, sin(a))
            Q.fio([at(*(u + o_ * e + (0, .20, 0))), at(*(u + o_ * (e + .014) + (0, .145, 0))), at(*(u + o_ * (e + .018) + (0, .112, 0))), at(*(u + o_ * (e - .004) + (0, .088 + g.uniform(-.006, .006), 0)))],
                    [r * .8, r * 1.5, r * 1.7, r * .7], r * 1.1, tag)
    if manga:
        for l in 'ED':
            o, c = G.o[l], G.c[l]; d = un(c - o); L = np.linalg.norm(c - o) * manga; Q.cap(o - d * .01, o + d * (L - .045), .060 * k + e, .055 * k + e * 1.3, .05); b = un(np.cross(d, G.z)); f = np.cross(b, d)
            for i in range(10):
                a = 2 * pi * i / 10 + g.uniform(-.2, .2); w = b * cos(a) + f * sin(a); w0 = .053 * k + e
                Q.fio([o + d * .01 + w * w0, o + d * L * .5 + w * (w0 + .003), o + d * (L + .012 * (i % 2)) + w * (w0 + .008)], [r * .4, r * .9, r * .7], r * .8, tag)
            Q.cap(o + d * (L - .02), o + d * (L + .05), .049 * k + e * .6, .056, .008, tira=True)
    if cinto and tronco:
        P_ = [at(.128 * k * cos(a) * 1.0, .092, .004 + (.094 * k + e) * sin(a)) for a in np.linspace(0, 2 * pi, 25)]; Q.fio([p + (p - at(0, .092, .004)) * .10 for p in P_], .0135, .006, cinto)
    if saia and pregas: saia3(G, ate, n * 2 + 2, tag, seed + 1, vento, r * 1.25, abre)
    elif saia: saia_solta(G, ate, tag, seed + 1, vento, 2.15 * abre, barra)
    return C


def vulto(G, folga=0., saia=.05):
    """The body as the cloth feels it, plain and round: what a cloak let loose falls on."""
    O = Massa(); Q = Lugar3(O, G.Q.o, G.Q.R, G.Q.e); k = G.g; f = folga; Q.cap(G.h + G.y * .05, G.gola - G.y * .12, .150 + f, .150 * k + f, .06); Q.cap(G.o['E'], G.o['D'], .068 * k + f, k=.06)
    Q.elip(G.cab, .125 + f, k=.03); Q.cap(G.gola, G.cab, .065 + f, k=.04)
    for l in 'ED': Q.cap(G.o[l], G.c[l], .070 * k + f, .054 * k + f, .04); Q.cap(G.c[l], G.m[l], .054 * k + f, .040 + f, .03); Q.cap(G.cx[l], G.j[l], .098 * k + f + saia, .068 + f + saia, .06); Q.cap(G.j[l], G.p[l], .068 + f, .050 + f, .04)
    return O


def capa(G, larg=1.5, comp=1.25, pinos=None, de=None, vento=(0, 0, 0), nu=46, nv=42, folga=.02, seed=1, passos=300, extra=None, abre=.62, franze=.05, onda=0., **k):
    """A cloak pinned at the shoulders and let loose over the body → its points. pinos: the line it hangs from; de: the way it is held out before it is let go."""
    e = G.Q.e
    L = curva3([G.Q.p(q) for q in (pinos or [G.o['D'] + G.z * .06 + G.y * .04, G.o['D'] - G.z * .07 + G.y * .05, G.gola - G.z * .10 + G.y * .02, G.o['E'] - G.z * .07 + G.y * .05, G.o['E'] + G.z * .06 + G.y * .04])], 8)
    u = np.linspace(0, 1, nu); A = ao_longo(L, u); d = un(G.Q.d(de if de is not None else -G.zb + v3(0, -.15, 0))); g = np.random.default_rng(seed)
    lado = un(A[-1] - A[0]); f = np.linspace(0, 1, nv)[:, None, None]; m = A.mean(0); up = un(np.cross(lado, d)); t = np.linalg.norm(np.diff(A, axis=0), axis=1).sum()
    P = A[None] + d * comp * e * f + (u - .5)[None, :, None] * lado * (larg * e * abre - t * .5) * f + up * (np.sin(u * pi * 13 + g.uniform(0, 6)) * franze * e)[None, :, None] * np.clip(f * 3, 0,
            1) + up * onda * e * np.sin(f * 2 * pi * 1.1 + u[None, :, None] * 1.5) * f ** .5
    presos = np.zeros((nv, nu), bool); presos[0] = True; O = vulto(G, folga)
    if extra: extra(O)
    return solta(P, O, presos, larg * e / nu, comp * e / nv, passos, vento=vento, **k)


def saia_solta(G, ate=.42, tag='tunica', seed=1, vento=(0, 0, 0), roda=2.15, barra=None, nu=92, nv=20, alto=.105, passos=230, folga=0., dobra=.18, extra=None):
    """The skirt as cloth: gathered at the girdle, let loose over the thighs whatever they do; its opening is behind."""
    e = G.Q.e; R = np.stack([G.x, G.y, G.z], 1); a = np.linspace(-pi * .5 - .25, pi * 1.5 + .25, nu); g = np.random.default_rng(seed); comp = .09 + ate * .855
    T = np.array([G.h + R @ v3(.134 * G.g * cos(t), alto, .004 + .104 * G.g * sin(t)) for t in a]); D = np.array([G.xb * cos(t) + G.zb * sin(t) for t in a]); f = np.linspace(0, 1, nv)[:, None, None]
    q = (G.j['E'] + G.j['D']) / 2 - G.h; q = un(q * (1, .6, 1) + v3(0, -.25, 0)); on = np.sin(a * 11 + g.uniform(0, 6)) * .5 + np.sin(a * 7 + g.uniform(0, 6)) * .5
    P = T[None] + (D[None] * (.62 + .10 * on[None, :, None]) + q * .72) * comp * f; presos = np.zeros((nv, nu), bool); presos[0] = True; O = vulto(G, folga, 0.)
    if extra: extra(O)
    C = solta(np.array([[G.Q.p(p) for p in L] for L in P]), O, presos, roda * e / nu, comp * e / nv, passos, vento=vento, esp=.017 * e, dobra=dobra, atrito=.35); M_ = G.Q; M_.grupo()
    M_.malha(C, np.interp(np.linspace(0, 1, 5), [0, .3, 1], [.011, .0155, .0145]) * e, tag, None, .014 * e)
    if barra: Lugar3(M_.M, np.zeros(3), np.eye(3), 1.).fio(C[-1], .0165 * e, .004, barra)
    else: Lugar3(M_.M, np.zeros(3), np.eye(3), 1.).fio(C[-1], .0165 * e, .012, tag)
    return C


def saia3(G, ate=.42, n=24, tag='tunica', seed=1, vento=(0, 0, 0), r=.016, abre=1., alto=.105, barra=None, k=None):
    """The skirt: it hangs from the girdle over whatever the legs do; `ate`: how far down the way hip → ankle its hem comes; vento: where the hem is blown."""
    Q, g = G.Q.em(tag=tag), np.random.default_rng(seed); Q.grupo(); vt = v3(vento); R = np.stack([G.x, G.y, G.z], 1); topo = lambda a: G.h + R @ v3(.130 * G.g * cos(a), alto, .004 + .100 * G.g * sin(a)); passos = 6
    perna = lambda l, f: (G.cx[l] + (G.j[l] - G.cx[l]) * min(f / .5, 1)) if f <= .5 else G.j[l] + (G.p[l] - G.j[l]) * (f - .5) / .5
    c0 = G.h + (0, .02, 0); w = np.exp(g.normal(0, .35, n)); A = (np.cumsum(w) - w / 2) / w.sum() * 2 * pi; barra_ = []
    for i, a in enumerate(A):
        d = un(G.xb * cos(a) + G.zb * sin(a)); C = [topo(a)]; fora = np.dot(C[0] - c0, d)
        for s in range(1, passos + 1):
            f = ate * s / passos; q = [perna('E', f), perna('D', f)]; m = (q[0] + q[1]) / 2; raio = np.interp(f, [0, .3, .5, 1], [.110, .092, .075, .070]) + .012 + .034 * abre * s / passos; ext = max((p - c0) @ d for p in q) + raio
            fora = max(ext, fora - .015); pe_ = [np.exp(9 * ((p - c0) @ d)) for p in q]; alt = (q[0][1] * pe_[0] + q[1][1] * pe_[1]) / sum(pe_) * .75 + min(p[1] for p in q) * .25; lado = m - c0
            lat = lado - d * (lado @ d); lat[1] = 0; C.append(c0 + d * fora + lat * .9 + v3(0, alt - c0[1], 0) + vt * (s / passos) ** 1.6 + d * g.normal(0, .004))
        C = np.array(C); rr = r * (.55 + .75 * w[i] / w.mean()); fr = np.interp(np.linspace(0, 1, len(C)), [0, .75, 1], [.45, 1.2, .72]); B_ = C[:-1].tolist() + [C[-1] + (C[-2] - C[-1]) * .25]
        Q.fio(np.array(B_) - d * r * .9, np.interp(np.linspace(0, 1, len(C)), [0, .8, 1], [r * 1.2, r * 2.5, r * 1.9]), r * 1.8, tag, d, .55); Q.fio(C, fr * min(rr, r * 1.5), r * .8, tag); barra_.append(C[-1])
    Q.fio(barra_ + barra_[:1], r * .42, r * .9, tag); Q.fio(np.array(barra_ + barra_[:1]) - (0, r * .3, 0), r * .55, .004, barra) if barra else None
    return Q


def feixe(Q, caminho, lado, larg, n=9, r=.014, tag='manto', seed=1, k=None, vario=.5, fundo=.6, pontas=(.7, 1.), barra=None, frente=None):
    """A sash or a roll of cloth along a line of points: n folds that run WITH it, side by side along `lado` (a way, or one way for each point), `larg` wide (a number, or along it)."""
    Q = Q.em(tag=tag); g = np.random.default_rng(seed); P = curva3(caminho, 6); m = len(P); L = np.array([un(q) for q in curva3(lado, 6)]) if np.ndim(lado) == 2 else np.array([un(lado)] * m)
    W = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, np.size(larg)), np.atleast_1d(larg)); w = np.exp(g.normal(0, vario, n)); u = (np.cumsum(w) - w / 2) / w.sum() - .5; T = np.gradient(P, axis=0)
    F = np.array([un(np.cross(a, b)) for a, b in zip(T, L)])
    if frente is not None: F = np.array([f if f @ un(frente) >= 0 else -f for f in F])
    rr = np.interp(np.linspace(0, 1, m), [0, .5, 1], [pontas[0], 1, pontas[1]])
    for i in range(n):
        fase = g.uniform(0, 6); on = .35 * larg_media(W) / n * np.sin(fase + np.linspace(0, 5, m)); C = P + L * (W * u[i] + on)[:, None] + F * (cos(u[i] * pi) * W * .22)[:, None]
        Q.fio(C - F * r * fundo, rr * r * 1.7, r * 1.4, tag); Q.fio(C + F * r * .3, rr * r * min(1.5, .55 + .6 * w[i] / w.mean()), r * .7, tag)
        if barra and i in (0, n - 1): Q.fio(C + F * r * .9 + L * (r * .8 * (1 if i else -1)), rr * r * .5, .003, barra)
    return P
def larg_media(W): return float(np.mean(W))


# ------------------------------ arms ------------------------------
def couraca(G, tag='couraca', orla='ouro', tiras='couro', tunica='tunica', seed=1, ombreiras=True, emblema=True):
    """The muscled cuirass, its shoulder straps, the leather strips at the arms and the loins."""
    Q = G.Q.em(tag=tag); Q.grupo(); g0 = G.g; G.g = g0 * 1.09; T = G.tronco(tag); G.g = g0; R = np.stack([G.x, G.y, G.z], 1); at = lambda x, y, z: G.h + R @ v3(x, y, z)
    Q.elip(at(0, .575, .03), (.074, .070, .10), R, .012, tira=True); a = np.linspace(0, 2 * pi, 25); Q.fio([at(cos(t) * .082, .515 - .018 * sin(t), .030 + sin(t) * .100) for t in a], .0075, .004, orla)
    Q.fio([at(.150 * g0 * cos(t), .060 - .030 * max(0, sin(t)), .010 + .118 * g0 * sin(t)) for t in a], .0100, .006, orla)
    if ombreiras:
        for s in (-1, 1):
            Q.grupo(); Q.fio([at(s * .100, .535, -.03), at(s * .108, .528, .055), at(s * .098, .455, .118 * g0), at(s * .088, .400, .128 * g0)], [.030, .030, .026, .020], .01, tag, R @ v3(0, .35, 1), .35)
            Q.elip(at(s * .087, .392, .136 * g0), .0125, k=.002, tag=orla)
    if emblema:
        Q.grupo(); c = at(0, .335, .136 * g0); E = Q.em(c, R, 1., orla); E.elip((0, 0, 0), (.020, .026, .012)); E.elip((0, .032, .004), (.011, .012, .010))
        for s in (-1, 1): [pena3(E, (s * .012, .008 - .006 * i, .002), (s * 1, .55 - .30 * i, -.12), .070 - .008 * i, .015, (0, 0, 1), orla, seg=2) for i in range(5)]
    for l in 'ED':
        o, c = G.o[l], G.c[l]; d = un(c - o); b = un(np.cross(d, G.z)); f = np.cross(b, d); Q.grupo()
        for camada, L in ((0, .135), (1, .085)):
            for i in range(11):
                a = 2 * pi * (i + .5 * camada) / 11; w = b * cos(a) + f * sin(a); p = o + d * .035 + w * (.072 + .006 * camada) * g0; e = p + d * L + w * .010
                Q.fio([p, (p + e) / 2 + w * .003, e], [.017, .0185, .0170], .002, tiras, w, .28); Q.elip(e + w * .004, .0075, k=.002, tag=orla)
    Q.grupo(); H = lambda t, y, m: G.h + G.xb * cos(t) * .150 * g0 * m + G.zb * sin(t) * .120 * g0 * m + v3(0, y, 0)
    for camada, (y0, y1, m) in enumerate(((.03, -.235, 1.34), (.035, -.115, 1.28))):
        for i in range(22):
            t = 2 * pi * (i + .5 * camada) / 22; p, e = H(t, y0, 1.06 + .04 * camada), H(t, y1, m); w = un(H(t, 0, 2) - H(t, 0, 1)); q = [(G.cx[l], G.j[l]) for l in 'ED']
            for u, v in q: s = np.clip((e - u) @ (v - u) / ((v - u) @ (v - u)), 0, 1); x = u + (v - u) * s; r = np.linalg.norm(e - x); e = x + (e - x) / max(r, 1e-6) * max(r, .125)
            Q.fio([p, (p + e) / 2 + w * .012, e], [.020, .0215, .0200], .002, tiras, w, .28); Q.elip(e + w * .005, .0095, k=.002, tag=orla)
    return T


def _casco(C, tag, r=(.0920, .100, .1130), corte=.030, inc=.10):
    """The bowl over the skull, cut clean over the brow."""
    H = C.em(tag=tag); H.grupo(); H.elip((0, .038, -.014), r, k=.004); H._g(2, (0, corte + .20, -.02), _rx(inc), [.20 * H.e, .20 * H.e, .20 * H.e, .002 * H.e], .35, .003, tag, False); H.M.I[-1] = (2, H.M.I[-1][1], 2, -1, -1); return H


def galea(C, tag='ferro', orla='ouro', crista=None, penas='pluma', seed=1):
    """The legionary's helmet: the bowl, the brow guard, the cheek pieces, the neck guard. crista: 'plumas' (a high tuft, fore and aft), 'cerda' (the brush), None."""
    H = _casco(C, tag, corte=.014, inc=-.36); r = lambda t, m=1.: v3(sin(t) * .0935 * m, .038 + .000, -.014 + cos(t) * .1150 * m)
    H.grupo(); L = [r(t, 1.0) + v3(0, .010 - .012 * cos(t), 0) for t in np.linspace(-1.9, 1.9, 17)]; H.fio(L, [.004, .0085, .0100, .0085, .004], .003, orla); H.fio([p + v3(0, .016, -.002) for p in L], .0030, .002, orla)
    H.grupo(); [H.caixa((sin(t) * .100, -.048 - .010 * cos(t - pi), -.020 + cos(t) * .118), (.021, .008, .030), _ry(t) @ _rx(.35), .005, .012, tag) for t in np.linspace(pi - 1.15, pi + 1.15, 9)]
    H.fio([(sin(t) * .124, -.060, -.020 + cos(t) * .150) for t in np.linspace(pi - 1.15, pi + 1.15, 9)], .0050, .003, orla)
    for s in (-1, 1):   # (the cheek pieces, hinged at the temple, that leave the mouth and the eyes free)
        H.grupo(); P = [(s * .0880, .020, .022), (s * .0860, -.020, .036), (s * .0790, -.062, .046), (s * .0600, -.098, .054), (s * .0420, -.118, .058)]
        H.fio(P, [.022, .030, .027, .019, .007], .012, tag, (s * .92, -.05, .40), .28)
        E = [(s * .0800, .018, .054), (s * .0775, -.010, .062), (s * .0730, -.032, .076), (s * .0660, -.058, .0745), (s * .0570, -.082, .0780), (s * .0380, -.120, .0660)]; H.fio(E, .0036, .003, orla)
        H.elip((s * .0920, -.030, .036), .0080, k=.002, tag=orla)
    if crista:
        H.grupo(); H.cap((0, .135, -.012), (0, .158, -.012), .012, .010, .004, orla); g = np.random.default_rng(seed)
        if crista == 'plumas':
            for t in (1.15, .75, .35, -.05, -.45, -.85):   # (ostrich plumes, the hindmost first: each a shaft and its two curling sides, broad to the front as to the side)
                for j in (-1.5, -.5, .5, 1.5) if abs(t) > .2 else (-2, -1, 0, 1, 2):
                    a = j * .27 + g.normal(0, .03); d = un((sin(a), cos(a) * cos(t * .6), -sin(t) * .75)); L = (.235 - .018 * abs(j)) * (1 - .10 * abs(t)) * g.uniform(.94, 1.06)
                    cai = v3(sin(a) * .55, -.30, -.35 if t > 0 else .30); p = v3(j * .006, .148, -.012 - .020 * t); C_ = [p + d * L * f + cai * L * .42 * f ** 2.4 for f in np.linspace(0, 1, 7)]
                    H.fio(C_, [.010, .022, .026, .022, .010], .004, penas, un(np.cross(np.cross(d, (0, .15, 1)), d)), .16); H.fio([c + (0, 0, .005) for c in C_], [.004, .0045, .003, .002], .002, penas); lat = un(np.cross(d, (0, .15, 1)))
                    for m in range(1, 20):
                        f = m / 20; b = ao_longo(C_, .06 + .90 * f); w_ = .034 * sin(pi * min(f * .85 + .12, 1)) ** .7 + .006
                        for s in (-1, 1): H.fio([b, b + lat * s * w_ * .55 + d * w_ * .85 + (0, 0, .005), b + lat * s * w_ * 1.05 + d * w_ * 1.05 - (0, w_ * .20, 0)], [.0034, .0046, .0014], .0015, penas)
        else:
            H.fio([(0, .128, .070), (0, .152, .010), (0, .140, -.075), (0, .085, -.125)], [.0100, .0120, .0120, .0100], .004, orla)
            for i in range(44):
                f = i / 43; b = ao_longo(curva3([(0, .128, .072), (0, .154, .010), (0, .140, -.078), (0, .080, -.130)], 6), f); d = un(b - v3(0, .030, -.020))
                [H.fio([b + v3(s * .005, 0, 0), b + d * .035 + v3(s * .012, 0, 0), b + d * (.070 + g.uniform(-.006, .006)) + v3(s * .013 + g.normal(0, .003), 0, 0)], [.0060, .0078, .0040], .003, penas) for s in (-1, 1)]
    return H


def murmilo(C, tag='bronze', orla='ouro', penas='pluma', seed=1):
    """The great helmet of the arena: the broad brim, the pierced visor, the high fin and its plumes."""
    H = _casco(C, tag, (.0980, .104, .1200), .020, .0); H.grupo(); V = H.em(tag=tag); V.elip((0, -.030, .010), (.0900, .1080, .1080), k=.01); V.elip((0, -.030, .004), (.0840, .1020, .1020), k=.002, tira=True)
    V.caixa((0, .10, 0), (.2, .080, .2), q=.002, tira=True); V.caixa((0, -.03, -.135), (.2, .2, .10), q=.002, tira=True)
    for s in (-1, 1):   # (the eyes: a grating of round holes)
        for i in range(5):
            for j in range(5):
                x, y = s * (.016 + i * .0135), -.004 - j * .0135 + (i % 2) * .006
                if hypot((abs(x) - .043) / .034, (y + .030) / .036) < 1: V.elip((x, y, .098), (.0050, .0050, .040), k=.0015, tag='breu', tira=True)
        V.anel((s * .0415, -.030, .092), .0375, .0042, _ry(s * .42), .003, orla)
    V.fio([(0, .018, .121), (0, -.050, .124), (0, -.125, .088)], [.007, .0055, .008], .004, orla)
    H.grupo(); t = np.linspace(-pi, pi, 41); aba = lambda a, m: v3(sin(a) * (.100 + .062 * m), .022 + .012 * cos(a) + .026 * m * abs(sin(a)) ** 1.5 - .010 * m, -.004 + cos(a) * (.122 + .050 * m))
    for m0, m1, w in ((0, .5, .011), (.5, 1., .010)): [H.cap(aba(a, m0), aba(a, m1), w, w, .010, tag, (0, 1, 0), .42) for a in np.linspace(-pi, pi, 48, endpoint=False)]
    H.fio([aba(a, 1.05) for a in t], .0058, .003, orla)
    H.grupo(); F = curva3([(0, .100, .150), (0, .205, .120), (0, .240, .020), (0, .215, -.080), (0, .120, -.140), (0, .040, -.150)], 5)
    [H.cap((0, .045, -.012 + .75 * (p[2] + .012)), p, .016, .010, .012, tag, (1, 0, 0), .55) for p in F]; H.fio(F, .0095, .003, orla); g = np.random.default_rng(seed)
    for i in range(24):
        f = i / 23; b = ao_longo(F, .10 + .86 * f); d = un(b - v3(0, .05, -.03))
        [pena3(H, b + v3(s * .004, 0, 0), d + v3(s * .10, 0, -.35), .085 + .055 * sin(pi * f) + g.normal(0, .006), .024, (1, 0, .3), penas, curva=-.6, f=.35, seg=3) for s in (-1, 1)]
    return H


def scutum(Q, c, R=None, larg=.40, alto=.56, tag='escudo', orla='ouro', curvo=.62, emblema=True, umbo=True, seed=1, e=1.):
    """The legion's bowed shield: painted, bound in metal, the boss, the wings and the bolts of the thunder."""
    S = Q.em(c, R, e, tag); S.grupo(); S.placa((0, 0, 0), curvo, larg, alto, .010, q=.030)
    X = lambda u, v, z=.014: (sin(u / curvo) * (curvo + z), v, cos(u / curvo) * (curvo + z) - curvo); a, b, q = larg - .006, alto - .006, .032
    B = [(-a + q, b), (0, b), (a - q, b), (a, b - q), (a, 0), (a, -b + q), (a - q, -b), (0, -b), (-a + q, -b), (-a, -b + q), (-a, 0), (-a, b - q), (-a + q, b)]; D = []
    for p, r in zip(B[:-1], B[1:]): D += [(p[0] + (r[0] - p[0]) * f, p[1] + (r[1] - p[1]) * f) for f in np.linspace(0, 1, 6)[:-1]]
    S.fio([X(u, v, .006) for u, v in D + D[:1]], .0135, .004, orla)
    if umbo: S.caixa((0, 0, .012), (.105, .115, .008), q=.008, k=.004, tag=orla); S.elip((0, 0, .018), (.078, .078, .060), k=.014, tag=orla); [S.elip((x * .088, y * .098, .024), .0085, k=.002, tag=orla) for x in (-1, 1) for y in (-1, 1)]
    if emblema:
        for sy in (-1, 1):
            Z = [(0, .125), (.032, .215), (-.020, .265), (.026, .345), (0, .440)]; S.fio([X(x, sy * y) for x, y in Z], [.011, .012, .011, .011, .003], .002, 'emblema', (0, 0, 1), .5)
            S.fio([X(x, sy * y) for x, y in ((-.040, .395), (0, .445), (.040, .395))], [.004, .009, .004], .002, 'emblema', (0, 0, 1), .5)
            for sx in (-1, 1):
                for i in range(5, -1, -1):   # (feather laid over feather, the longest lowest)
                    f = i / 5; p0 = v3(sx * (.085 + .022 * i), sy * (.036 + .034 * i - .002 * i * i)); d = un((sx * (1 - .50 * f), sy * (.22 + .85 * f))); L = (.215 - .085 * f) * larg / .40
                    C = [X(*(p0 + d * L * t)[:2], .012 + .010 * (1 - f)) for t in np.linspace(0, 1, 5)]
                    S.fio(C, [.007, .0135, .0160, .0140, .0060], .001, 'emblema', (0, 0, 1), .42); S.fio([v3(q) + (0, 0, .0072) for q in C[:-1]], [.0024, .0020, .0010], .002, tira=True)
    return S


def lanca(Q, a, b, r=.011, ponta='ferro', haste='madeira'):
    """A spear from its foot a to the root of its blade b."""
    Q = Q.em(); Q.grupo(); a, b = v3(a), v3(b); d = un(b - a); Q.cap(a, b, r, r * .85, tag=haste); n = un(np.cross(d, (0, .3, 1))); Q.cap(b - d * .04, b + d * .02, r * 1.25, r * 1.1, .004, ponta)
    [Q.cap(b + d * (.10 if s else .02), b + d * (.26 if s else .10), .030 if s else .008, .002 if s else .030, .004, ponta, np.cross(d, n), .25) for s in (0, 1)]; return Q


# ------------------------------ places ------------------------------
def coluna(Q, p, alto=4., r=.32, canal=20, tag='coluna', base=True, capitel=True, e=1., frente=True):
    """A fluted column on its foot, its capital of leaves told broadly."""
    K = Q.em(p, None, e, tag); K.grupo(); y0 = .28 if base else 0; y1 = alto - (.55 if capitel else 0); K.cil((0, (y0 + y1) / 2, 0), r, (y1 - y0) / 2, q=.01, r1=r * .86)
    for i in range(canal): a = 2 * pi * (i + .5) / canal; w = v3(cos(a), 0, sin(a)); K.cap(w * r * 1.012 + v3(0, y0 + .09, 0), w * r * .872 + v3(0, y1 - .09, 0), r * .118, r * .104, .012, tira=True)
    if base: K.caixa((0, .06, 0), (r * 1.42, .06, r * 1.42), q=.012); K.anel((0, .165, 0), r * 1.18, .058, _rx(pi / 2)); K.anel((0, .25, 0), r * 1.06, .038, _rx(pi / 2))
    if capitel:
        K.anel((0, y1, 0), r * .88, .030, _rx(pi / 2)); K.cil((0, y1 + .24, 0), r * .82, .24, r1=r * 1.02, q=.01)
        for fila, (h, m, l) in enumerate(((.20, 12, .15), (.36, 12, .20))):
            for i in range(m):
                a = 2 * pi * (i + .5 * fila) / m; w = v3(cos(a), 0, sin(a)); t = v3(-sin(a), 0, cos(a))
                K.fio([w * r * .84 + v3(0, y1 + .02, 0), w * r * .98 + v3(0, y1 + h * .7, 0), w * r * 1.16 + v3(0, y1 + h, 0), w * r * 1.24 + v3(0, y1 + h * .84, 0)], [r * .15, r * .22, r * .15, r * .05], .02, tag, w, .4)
        for i in range(4): a = pi / 4 + i * pi / 2; w = v3(cos(a), 0, sin(a)); K.anel(w * r * 1.22 + v3(0, y1 + .42, 0), .060, .026, mira(v3(-sin(a), 0, cos(a))), .01)
        K.caixa((0, y1 + .515, 0), (r * 1.22, .035, r * 1.22), q=.01)
    return K


def folha3(Q, p, d, comp, larg, n, tag='folha', curva=.3, f=.18, nervo=True):
    """A leaf: from its stalk along d, facing n, bending to its tip."""
    d = un(d); n = un(n - d * (v3(n) @ d)) if abs(un(n) @ d) < .98 else un(np.cross(d, (1, .3, 0))); C = [v3(p) + d * comp * t - n * curva * comp * t * t * .6 for t in np.linspace(0, 1, 7)]
    Q.fio(C, [larg * q for q in (.12, .36, .50, .50, .40, .22, .03)], larg * .12, tag, n, f)
    if nervo: Q.fio([c + n * larg * f * .52 for c in C[:-1]], [larg * .035, larg * .045, larg * .01], larg * .06, tira=True)


def ramada(Q, P, r, tag_f='folha', tag_r='ramo', n=16, comp=.10, larg=.045, seed=1, olho=(0, 0, 1), abre=.9, cai=.2, k=.01):
    """A branch along points, with its leaves to both sides."""
    Q.grupo(); L = curva3(P, 6); Q.fio(L, r, k, tag_r); g = np.random.default_rng(seed); Q.grupo()
    for i in range(n):
        u = (i + .6) / n; p = ao_longo(L, u); t = un(ao_longo(L, min(u + .03, 1)) - ao_longo(L, max(u - .03, 0))); b = un(np.cross(t, olho)); s = 1 if i % 2 else -1
        d = t * (1 - abre * .5) + b * s * abre + v3(0, -cai, 0) + v3(olho) * g.uniform(-.1, .35)
        folha3(Q, p, d, comp * g.uniform(.75, 1.2), larg * g.uniform(.85, 1.15), v3(olho) + g.normal(0, .35, 3), tag_f, g.uniform(.1, .6))
    folha3(Q, L[-1], L[-1] - L[-2], comp, larg, olho, tag_f); return L


def petalas(Q, cam, n, tags, seed=1, z=(2., 6.), r=.016, onde=lambda x, y: True):
    """Petals in the air, near and far, sown over the sheet."""
    g = np.random.default_rng(seed); Q.grupo(); i = 0
    while i < n:
        x, y, d = g.uniform(.02, .78), g.uniform(.02, .88), g.uniform(*z)
        if not onde(x, y): i += .2; continue
        i += 1; p = cam.raio(x, y, d); a, b = g.normal(size=3), g.normal(size=3); a = un(a); b = un(b - a * (a @ b)); s = r * g.uniform(.7, 1.3); Q.cap(p, p + a * s * 1.1, s * .55, s * .9, .001, tags[int(g.integers(len(tags)))], b, .22)
    return Q


# ------------------------------ what is painted on the field ------------------------------
def halo(F, x, y, r, cor, k=.8, p=1.6):
    X, Y = grade(F); d = np.hypot(X - x, Y - y); q = np.exp(-(d / r) ** p)[..., None] * k; F.c += (lin(hexa(cor)) - F.c) * q; return F


def lua(F, x, y, r, cor='#f3e6c4', fundo='#c9b48c', seed=3, alto=.004, fase=None, claro=.45, brilho='#8fa6c8'):
    """The moon laid in the stone: its seas in lower relief, and the light round it."""
    X, Y = grade(F); halo(F, x, y, r * 2.3, brilho, claro, 1.5); d = np.hypot(X - x, Y - y); m = np.clip((r - d) * F.px * .7 + .5, 0, 1)
    if fase: m = m * (1 - np.clip((r * 1.02 - np.hypot(X - x - fase[0] * r, Y - y - fase[1] * r)) * F.px * .7 + .5, 0, 1))
    n = up2(F, ruido(F.H, F.W, .16 * r * 4 * F.W / F.w, seed, 4)); s = np.clip(.5 - n * 1.6, 0, 1); c = lin(hexa(cor)) * (1 - s[..., None] * .55) + lin(hexa(fundo)) * s[..., None] * .55; b = np.clip(1.02 - (d / r) ** 3 * .22, 0, 1)[..., None]
    F.cob = np.maximum(F.cob, m); F.c += (c * b - F.c) * m[..., None]; F.z += m * (alto * (.6 + .4 * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))) - s * .0008); return F


def estrelas(F, n, seed=1, onde=lambda x, y: y > .5, r=(.0012, .0030), ouro=True):
    """Stars: grains of gold set in the field."""
    g = np.random.default_rng(seed); P = []
    while len(P) < n:
        x, y = g.uniform(.03, .77), g.uniform(.03, .87)
        if onde(x, y) and all(hypot(x - a, y - b) > .03 for a, b, _ in P): P.append((x, y, g.uniform(*r)))
    for x, y, q in P:
        m = F.mascara(lambda c, p: c.drawPath(mo.via(estrela_(x, y, q * 1.9, q * .62), True), p)); F.poe(m, .0012, 'redondo', .001, 'soma'); F.pinta(m, FOLHA_OURO, 1, .30, 1) if ouro else F.pinta(m, '#f4ecd8')
    return F
def estrela_(x, y, R, r, n=8): t = np.arange(n) * pi / (n / 2) + pi / 2; q = np.where(np.arange(n) % 2 == 0, R, r); return np.stack([x + np.cos(t) * q, y + np.sin(t) * q], 1)


def nuvens(F, bancos, cor, campo, seed=1, luz=(-.4, .7, .6), z=.0015, alto=.006, k=.75):
    """Banks of cloud in the second layer of the stone, very low: bancos: [(x, y, length, height)] in the sheet's metres; flat below, heaped above, drawn out at the ends."""
    M = Massa(); g = np.random.default_rng(seed); Q = M.raiz
    for x, y, L, h in bancos:
        Q.grupo(); topo = [g.uniform(.5, 1.) for _ in range(4)]; alt = lambda f: h * sin(pi * min(max(f, .01), .99)) ** .8 * np.interp(f, [0, .3, .6, 1], topo)
        for i in range(int(L / h * 8)): f = g.beta(1.5, 1.5); r = h * g.uniform(.12, .30) * (.4 + .6 * sin(pi * f)); Q.elip((x - L / 2 + L * f, y + g.uniform(0, .75) * alt(f), g.uniform(-.3, .3) * h), (r * 2.1, r, r * .8), k=h * .42, tag='nuvem')
        for i in range(5): d = g.uniform(-.16, .16) * L; w = L * g.uniform(.30, .52); Q.elip((x + d, y - h * (.06 + .05 * i), 0), (w, h * g.uniform(.06, .11), h * .20), k=h * .22, tag='nuvem')
    V = Vista(M, Camera((.4, .45, 5), (.4, .45, 0), alto=ALTO)); poe(F, V, {'*': Pedra(cor)}, luz, z, alto, campo=campo, sombras=False, lava=1 - k, vulto=.6, fina=.7); return F


def borrao(F, M, cam, pedras, campo, **k):
    """A farther layer of the scene: seen, washed, laid low."""
    V = Vista(M, cam); poe(F, V, pedras, campo=campo, **k); return V
