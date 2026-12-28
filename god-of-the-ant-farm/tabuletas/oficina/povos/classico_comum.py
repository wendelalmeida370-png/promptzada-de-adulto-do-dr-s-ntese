# classico_comum: what the three benches of the First Cities share — the quiet of a ground (its small stones speak lower than the figure that
# stands on them) and the saving of a picture no heavier than a tablet may weigh.
import numpy as np
from scipy import ndimage as nd
import carta

TETO = 226 * 1024                                                     # (what the three files of a picture may weigh)
GRAVA = carta.grava


def acalma(F, chao, k=.60, kz=.50, raio=.030):
    """The stones of a ground (chao: the numbers of their shapes; the bitumen between them goes with them) keep k of what sets each apart from
    its neighbours, and kz of their relief: the seam thins, the pattern sinks, the silhouette before it is read."""
    if not len(chao): return F
    n = int(F.ids.max()) + 1; t = np.zeros(n, bool); t[[i for i in chao if i < n]] = True; t[0] = True; m = t[F.ids]; p = 4
    w = m[::p, ::p].astype(np.float32); s = raio * F.nx / F.w / p; W = np.maximum(nd.gaussian_filter(w, s), 1e-3)
    def media(a): q = nd.gaussian_filter(a[::p, ::p] * w, s) / W; q = np.repeat(np.repeat(q, p, 0), p, 1); return q[:a.shape[0], :a.shape[1]]
    met = getattr(F, 'm', None); v = m & (met < .5) if met is not None else m
    for c in range(3): q = media(F.c[..., c]) * 1.04; F.c[..., c] = np.where(v, q + (F.c[..., c] - q) * k, F.c[..., c])
    q = media(F.z); F.z = np.where(m, q + (F.z - q) * kz, F.z).astype(np.float32); return F


def grava(q, base, *_):
    """The bench's files, their quality lowered only as far as the weight asks."""
    for qc, qr in ((84, 86), (82, 80), (80, 74), (77, 69), (74, 64), (70, 59), (66, 54), (62, 49), (58, 45), (54, 41), (50, 37)):
        b = GRAVA(q, base, qc, qr)
        if b <= TETO: break
    print(f'   ({qc}/{qr})', end=' '); return b


carta.grava = grava
