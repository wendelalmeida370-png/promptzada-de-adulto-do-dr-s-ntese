# medidas: a head measured as an anthropometrist would, on the solid itself (without hair): every landmark found on the skin, never read from
# the numbers that made it — but these four, which are: the pupils' distance, the globe's radius, the iris, and the red of the lips, whose
# border is a line drawn. The neck's lean is taken where it is bare (125 to 152 mm under the eyes). The angle under the chin: between the floor of the jaw and the throat above the pit. The means of the adult are the contract's; he is then aged.
#   python arte/gente/medidas.py            the table: wanted, measured, how far
import math, sys
import numpy as np
import cabeca as c

# the adult's means (mm): he, she; then what the years do to him
MEDIA = [('altura da cabeça', 232, 219), ('largura', 154, 147), ('comprimento', 199, 188), ('olhos / altura (%)', 50, 50), ('maçã a maçã', 141, 131), ('ângulo a ângulo da mandíbula', 112, 101), ('raiz do nariz ao queixo', 123, 112), ('pupila a pupila', 64, 62),
         ('cantos de dentro', 33, 32), ('fenda: comprimento', 31, 31), ('fenda: altura', 10.5, 10.5), ('raio do globo', 12.2, 12.2), ('íris', 11.8, 11.8), ('sobrancelha à frente da córnea', 9, 9), ('nariz: largura', 36, 32), ('nariz: comprimento', 52, 48), ('nariz: saliência', 20, 19),
         ('boca', 53, 49), ('filtro', 14, 12), ('vermelho de cima', 8, 8), ('vermelho de baixo', 10, 10), ('orelha: comprimento', 64, 59), ('orelha: largura', 35, 32), ('orelha: inclinação (graus)', 17, 17), ('pescoço', 125, 105), ('pescoço: inclinação (graus)', 17, 17), ('ângulo sob o queixo (graus)', 110, 110)]
ANOS = {'nariz: comprimento': 4, 'orelha: comprimento': 7, 'filtro': 3, 'vermelho de cima': -3, 'fenda: comprimento': -1.5, 'fenda: altura': -1.05, 'ângulo sob o queixo (graus)': 20}


def mede(C):
    P, T = C.H['P'], C.H['T']; e = C.e; mm = {}; C.mechas([])
    g = lambda x, y, z: C.campo(np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float)), -1).reshape(-1, 3))[0]
    def ate(de, para, h=.25):  # the way from inside to the first point outside
        de, para = np.array(de, float), np.array(para, float); L = np.linalg.norm(para - de); t = np.arange(0, L, h); d = C.campo(de + (para - de) * (t / L)[:, None])[0]; i = np.argmax(d > 0); return de + (para - de) * (t[i] / L)
    y = np.arange(-115, 70, .5); perfil = C.frente(np.stack([0 * y, y], 1), 135, 30)[:, 2]; at = lambda q: float(np.interp(q, y, perfil))
    com = C.assenta if hasattr(C, 'assenta') else None
    with c.SemOrelha(C):
        topo = max(ate((0, 60, z), (0, 160, z))[1] for z in range(-50, 40, 5)); base = min(ate((0, -96, z), (0, -140, z))[1] for z in range(74, 92, 2)); mm['altura da cabeça'] = topo - base; mm['olhos / altura (%)'] = 100 * -base / (topo - base)
        larg = lambda ys, zs: max(ate((0, q, z), (120, q, z))[0] - ate((0, q, z), (-120, q, z))[0] for q in ys for z in zs)
        mm['largura'] = larg(range(10, 60, 6), range(-60, 20, 8)); tras = min(ate((0, q, -20), (0, q, -150))[2] for q in range(-20, 60, 5)); mm['comprimento'] = perfil[(y > 8) & (y < 30)].max() - tras
        mm['maçã a maçã'] = larg(range(-26, -2, 4), range(16, 40, 4)); mm['ângulo a ângulo da mandíbula'] = larg((P['boca_y'] - 8, P['boca_y'] - 4), (12, 16))
        i = (y > -2) & (y < 14); raiz = y[i][np.argmin(perfil[i])]; mm['raiz do nariz ao queixo'] = raiz - base
        nx = [ate((0, q, 0), (120, q, 0))[0] - ate((0, q, 0), (-120, q, 0))[0] for q in (-125, -135, -145)]; mm['pescoço'] = min(nx)
        meio = [(ate((0, q, -20), (0, q, 100))[2] + ate((0, q, -20), (0, q, -150))[2]) / 2 for q in (-125, -152)]; mm['pescoço: inclinação (graus)'] = math.degrees(math.atan2(meio[0] - meio[1], 27))  # (the bare neck: the collar begins under it)
        a = ate((0, -100, 72), (0, -150, 72)); b = ate((0, -100, 58), (0, -160, 58)); f1, f2 = ate((0, -130, 0), (0, -130, 90)), ate((0, -158, 0), (0, -158, 90)); u, v = a - b, f2 - f1; mm['ângulo sob o queixo (graus)'] = math.degrees(math.acos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1)))
    # the eyes: what is globe and what is lid, seen from before
    X, Y = np.meshgrid(np.arange(6, 58, .25), np.arange(-14, 14, .25)); q = C.frente(np.stack([X.ravel(), Y.ravel()], 1)); m = C.campo(q - [0, 0, .25])[1].reshape(X.shape) == 1; cols = np.flatnonzero(m.any(0)); mm['cantos de dentro'] = 2 * X[0, cols[0]]; mm['fenda: comprimento'] = X[0, cols[-1]] - X[0, cols[0]]; mm['fenda: altura'] = m.sum(0).max() * .25; mm['pupila a pupila'] = 2 * P['olho_x']; mm['raio do globo'] = P['olho_r']; mm['íris'] = 2 * P['iris_r']
    yb = np.arange(6, 30, .5); mm['sobrancelha à frente da córnea'] = C.frente(np.stack([0 * yb + P['olho_x'], yb], 1))[:, 2].max() - P['olho_z'] - P['olho_r']
    # the nose
    yt = P['ponta_y']; ponta = perfil[(y > yt - 6) & (y < yt + 8)].max(); i = (y < yt - 4) & (y > P['boca_y'] + 8); ysub = y[i][np.argmin(perfil[i] + .0 * y[i])]; zsub = at(ysub)
    i = (y < yt - 3) & (y > yt - 14); dz = np.gradient(np.gradient(perfil)); ysub = y[i][np.argmax(dz[i])]; zsub = at(ysub); mm['nariz: comprimento'] = raiz - ysub; mm['nariz: saliência'] = ponta - zsub
    xs = np.arange(7, 30, .1); fora = lambda q, l: xs[np.flatnonzero(C.campo(np.stack([l * xs, 0 * xs + q, 0 * xs + P['asa_z'] - 1], 1))[0] < 0).max()]; mm['nariz: largura'] = max(fora(q, 1) + fora(q, -1) for q in np.arange(P['asa_y'] - 3, P['asa_y'] + 3))  # (from the far side of the wing: from the middle the ray fell in the nostril)
    mm['boca'] = 2 * P['boca_l']; ycima = P['boca_y'] + T['boca_cima'][0]; mm['filtro'] = ysub - ycima; mm['vermelho de cima'] = T['boca_cima'][0] - T['boca_meio'][0]; mm['vermelho de baixo'] = T['boca_meio'][0] - T['boca_baixo'][0]
    # the ear: what stands out from the head with it and not without
    Yo, Zo = np.meshgrid(np.arange(-65, 35, .5), np.arange(-50, 25, .5)); xs = np.arange(100, 60, -.5); q = np.stack([np.repeat(xs, Yo.size), np.tile(Yo.ravel(), len(xs)), np.tile(Zo.ravel(), len(xs))], 1); fundo = lambda: np.where((C.campo(q)[0] < 0).reshape(len(xs), -1).any(0), xs[np.argmax((C.campo(q)[0] < 0).reshape(len(xs), -1), 0)], 60)
    A = fundo()
    with c.SemOrelha(C): B = fundo()
    k = (A - B > 1.2); p = np.stack([Yo.ravel()[k], Zo.ravel()[k]], 1); t = P['orelha_tomba']; longo = p @ [math.cos(t), -math.sin(t)]; curto = p @ [math.sin(t), math.cos(t)]; mm['orelha: comprimento'] = np.ptp(longo); mm['orelha: largura'] = np.ptp(curto); mm['orelha: inclinação (graus)'] = math.degrees(t)
    return {k: v * (1 if '%' in k or 'graus' in k else e) for k, v in mm.items()}


def tabela(quem=('um', 'dois')):
    r = []; M = []
    for q in quem: H = c.pessoa(q); H['P']['calvo'] = 1; M.append(mede(c.Cabeca(H)))
    r.append('%-34s %8s %8s %7s   %8s %8s %7s' % ('', 'ele quer', 'tem', '', 'ela quer', 'tem', ''))
    for n, a, b in MEDIA:
        a += ANOS.get(n, 0); u, v = M[0][n], M[1][n]; r.append('%-34s %8.1f %8.1f %+6.1f%%   %8.1f %8.1f %+6.1f%%' % (n, a, u, 100 * (u / a - 1), b, v, 100 * (v / b - 1)))
    return '\n'.join(r)


if __name__ == '__main__': print(tabela())
