# grego_mar: the painted sea of the Greek palaces — «o marfim e o mar» —: two ships under sail on a sea of running waves, the sun coming up
# between them, dolphins at the leap, an island with its small temple, on a ground of ivory plaster. It hangs where the hall's griffins would
# be a repeat: the council, the banquet, the chambers.
#   VENV/bin/python arte/nobre/povos/grego_mar.py [--grava]      → js/nobre-grego-5.js
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.dirname(AQUI))
from PIL import Image
from grego_plano import *
from afresco import Quadro
from pacote import _uri
import figura as fg
import grego_porta

MARFIM, AGUA, FUNDO, ESPUMA = '#e6d9bd', '#2c5a8c', '#17335f', '#f1e8d4'
GOLFINHO = {'corpo': ('#f4ecdb', '#8fa9bf', '#4f7192'), 'nadadeira': ('#7f9cb6', '#567795', '#33506f'), 'olho': '#1c2230'}


def navio(F, Q, x, y, e, v):
    """A ship under sail, 2 m from stern to beak, turned to the right (v = −1: to the left): the long red hull, its gilded rail and its eye, the stern curled over like a goose's tail, one great sail in stripes, full of wind."""
    mk = F.mascara; T = lambda P: np.stack([x + v * e * np.asarray(P, float)[:, 0], y + e * np.asarray(P, float)[:, 1]], 1); cv = lambda P, n=10: T(mo.curva(P, n)); cheia = lambda P, cor, **k: F.chapa(mk(lambda c, p: c.drawPath(mo.via(P, True), p)), cor, **{'ang': 0, **k})
    fio = lambda P, w, cor, **k: F.chapa(mk(lambda c, p: c.drawPath(mo.fita(P, np.asarray(w) * e, (0, 0)), p)), cor, 0, **k)
    # the stays, the mast, the yard
    for a, b in (((-.03, 1.36), (-.86, .34)), ((-.03, 1.36), (.88, .34)), ((-.60, 1.22), (-.80, .36)), ((.60, 1.22), (.74, .32))): fio(T([a, b]), [.007, .007], '#5c4632')
    fio(T([(-.03, .2), (-.03, 1.46)]), [.040, .026], '#7f5433')
    # the sail: full to the bow, its foot drawn in; the stripes follow its swell, each with its own shade
    n = 9; pe = lambda u, t: ((-.60 + 1.20 * u) * (1 - .10 * t) + .15 * np.sin(np.pi * t * .92) * (1 - .25 * abs(2 * u - 1)) + .05 * t, 1.23 - .76 * t + .055 * np.sin(np.pi * u) * t); ts = np.linspace(0, 1, 26); inteira_ = np.vstack([[pe(0, t) for t in ts], [pe(u, 1) for u in np.linspace(0, 1, 26)], [pe(1, t) for t in ts[::-1]]]); vela = mk(lambda c, p: c.drawPath(mo.via(T(inteira_), True), p)); F.chapa(vela, '#efe5cf', 1.4, vario=.14)
    for i in range(n):
        q = mk(lambda c, p: c.drawPath(mo.via(T(np.vstack([[pe(i / n, t) for t in ts], [pe((i + 1) / n, t) for t in ts[::-1]]])), True), p)); F.chapa(q, ('#f3ead6', '#33609a')[i % 2], 1.45, vario=.18); F.sombra(q, ('#b9a988', '#1b3a68')[i % 2], .55, .030, (v, 1))
    for t in (.26, .52, .78): Q.traco(T([pe(u, t) for u in np.linspace(0, 1, 20)]), .007, '#c9b68e', (1, 1))
    F.sombra(vela, '#3a3a48', .40, .07, (-v, 1)); Q.traco(T(np.vstack([inteira_, inteira_[:1]])), .010, '#2a2a34'); s = pe(.5, .5); m = mk(lambda c, p: mo.sol(c, p, *T([s])[0], .19 * e, 12)); F.pinta(m, OURO, 1, OURO_ASP, 1); m2 = mk(lambda c, p: mo.disco(c, p, *T([s])[0], .085 * e)); F.pinta(m2, '#a4503a', .95, .7)
    fio(T([(-.66, 1.235), (0, 1.25), (.66, 1.235)]), [.020, .034, .020], '#8a5c36')
    # the hull: the keel's long curve up to the stern, the beak at the water
    cima = [(-1.02, .60), (-.86, .37), (-.55, .27), (0, .235), (.55, .26), (.80, .33), (.90, .46)]; baixo = [(1.02, .12), (.84, .07), (.40, .00), (-.30, .00), (-.80, .13), (-1.02, .36)]; casco = np.vstack([mo.curva(cima, 10), [(.955, .47), (.90, .30), (.93, .20), (1.16, .15), (1.17, .115)], mo.curva(baixo, 10)]); C = mk(lambda c, p: c.drawPath(mo.via(T(casco), True), p)); F.chapa(C, '#94402f', 0, vario=.26, passo=.06); F.sombra(C, '#4e1f1a', .75, .07, (0, 1)); F.sombra(C, '#c2674e', .35, .02, (0, -1))
    fio(cv(cima[:-1]) + [0, .004], .030, OURO); F.pinta(mk(lambda c, p: c.drawPath(mo.fita(cv(cima[:-1]), .026 * e), p)), OURO, .95, OURO_ASP, 1); Q.traco(cv([(-.86, .26), (-.5, .165), (0, .135), (.5, .15), (.84, .21)]), .012, '#efe2c8')
    for k in range(3): fio(cv([(-1.00, .56), (-1.10 - .02 * k, .80), (-1.00 + .01 * k, 1.00 - .05 * k), (-.84 + .03 * k, .98 - .07 * k), (-.80 + .03 * k, .89 - .07 * k)]), np.interp(np.linspace(0, 1, 41), [0, .6, 1], [.030, .020, .008]), OURO, metal=1, asp=OURO_ASP)
    for k in range(3): Q.traco(cv([(-1.00 - .028, .56), (-1.128 - .02 * k, .80), (-1.01 + .01 * k, 1.02 - .05 * k), (-.83 + .03 * k, .995 - .07 * k)]), .006, '#6a4a22')
    F.chapa(mk(lambda c, p: mo.oval(c, p, *T([(.80, .20)])[0], .052 * e, .032 * e)), '#f3ead6', 0); F.chapa(mk(lambda c, p: mo.disco(c, p, *T([(.81, .20)])[0], .021 * e)), '#1c2230', 0); Q.traco(T(np.vstack([casco, casco[:1]])), .009, '#2a1a18')
    # the shields along the rail, the oars
    for i in range(8):
        a = -.62 + i * .165; b = .285 + .05 * a * a; o = T([(a, b)])[0]; m = mk(lambda c, p: mo.disco(c, p, *o, .058 * e)); F.chapa(m, ('#f0e6d0', '#33609a')[i % 2], 0); F.sombra(m, '#3a3036', .5, .012); F.pinta(mk(lambda c, p: mo.disco(c, p, *o, .024 * e)), OURO, 1, OURO_ASP, 1); fio(T([(a + .04, .15), (a - .16, -.16)]), [.013, .013], '#b98a55')


def mar(lado=2048):
    w, h = 4.8, 2.4; F = Mural(w, h, lado / w, MARFIM, 1, 83, W=lado, H=lado // 2); F.alma = np.broadcast_to(lin(hexa('#cbbd9d')), F.c.shape).astype(np.float32); Q = Quadro(F); cheio = np.ones_like(F.z); y = np.linspace(h, 0, F.ny)[:, None].astype(np.float32); x = np.linspace(0, w, F.nx)[None].astype(np.float32)
    ou = lambda m, k=1.: F.pinta(m, OURO, k, OURO_ASP, 1); mk = F.mascara
    # the sky: ivory, warmer to the sun, a breath of blue above
    F.chapa(cheio, MARFIM, 0, vario=.16, passo=.10); F.chapa(cheio * suave(1.35, 2.3, y), '#a9bccb', 0, cobre=.62, passo=.10); r = np.hypot(x - w / 2, y - .86); F.chapa(cheio * np.exp(-(r / .85) ** 2), '#e9b984', .4, cobre=.55, passo=.08)
    # low hills far away on both sides, two tones of them
    for pts, c in (([(.1, 1.02), (.45, 1.20), (.85, 1.13), (1.30, 1.27), (1.75, 1.02), (2.0, .84), (2.05, .74), (.1, .74)], '#b9c2c4'), ([(2.75, .74), (3.0, .90), (3.4, 1.10), (3.75, 1.04), (4.15, 1.24), (4.7, 1.06), (4.7, .74)], '#b9c2c4'), ([(.1, .90), (.5, 1.02), (1.0, .94), (1.4, .82), (1.5, .74), (.1, .74)], '#93a9b8'), ([(3.3, .74), (3.6, .84), (4.0, .96), (4.4, .92), (4.7, 1.00), (4.7, .74)], '#93a9b8')):
        m = mk(lambda c_, p: c_.drawPath(mo.via(mo.curva(pts, 8), True), p)); F.chapa(m, c, .5, vario=.25); F.sombra(m, '#7d95a6', .35, .05)
    # the sun, half out of the water: its rays by turns of gold and red
    c0 = (w / 2, .80)
    for par, cor in ((0, OURO), (1, '#b5583f')):
        m = mk(lambda c, p: [c.drawPath(mo.fita([(c0[0] + np.cos(a) * .37, c0[1] + np.sin(a) * .37), (c0[0] + np.cos(a) * .52, c0[1] + np.sin(a) * .52), (c0[0] + np.cos(a) * (.86 if par == 0 else .66), c0[1] + np.sin(a) * (.86 if par == 0 else .66))], [.060, .046, .002]), p) for i in range(17) if i % 2 == par for a in (np.pi * i / 16,)]); (ou if par == 0 else lambda q: F.chapa(q, cor, .8))(m)
    d = mk(lambda c, p: mo.disco(c, p, *c0, .33)); F.chapa(d, '#c9812e', .8, vario=.2)   # (its disc is paint, only its long rays are gold: a plate of metal so wide is a mirror, and a room's dark wall in it was a dark sun)
    for r_, cr in ((.262, '#dc9d3e'), (.180, '#ecbb5c')): F.chapa(mk(lambda c, p: mo.disco(c, p, *c0, r_)), cr, .0, vario=.12)
    a_ = mk(lambda c, p: mo.disco(c, p, *c0, .33)) - mk(lambda c, p: mo.disco(c, p, *c0, .305)); F.c *= (1 - a_ * .55)[..., None]; F.sombra(d, '#8a5a24', .45, .06)
    # the sea: far water in lines, then rows of running waves, darker and larger as they come
    F.chapa(cheio * (y < .80), '#5f8bb0', 0, vario=.25, passo=.09); F.chapa(mk(lambda c, p: mo.agua(c, p, w, .66, .80, 26, 3, .007)), ESPUMA, 0, cobre=.8)
    # the ships ride between the rows
    for vira, xs, ys, e in ((False, 1.18, .66, .88), (True, w - 1.18, .66, .88)): navio(F, Q, xs, ys, e, -1 if vira else 1)
    for y0_, y1_, n, cor, esp, f in ((.44, .70, 22, '#3d6d9d', '#d8dfe0', 0.), (.28, .56, 17, AGUA, ESPUMA, .5), (.14, .42, 13, FUNDO, ESPUMA, .25)):
        u = w / n; crista = mk(lambda c, p: (c.save(), c.translate(f * u, 0), mo.onda(c, p, w + u, y0_, y1_, n + 1, .30), c.restore())); base = np.clip(mk(lambda c, p: mo.ret(c, p, 0, 0, w, y0_ + (y1_ - y0_) * .16)), 0, 1)
        corpo = np.clip(np.maximum.accumulate(nd.maximum_filter(crista, (1, 3)), axis=0) * (y < y0_ + (y1_ - y0_) * .62), 0, 1); F.chapa(np.maximum(base, corpo), cor, 0, vario=.30, passo=.07); F.chapa(crista, esp, .3, cobre=.94, vario=.12); F.sombra(crista, '#5f86ad', .55, .010, (-1, -1))
    F.chapa(mk(lambda c, p: mo.agua(c, p, w, .02, .17, 20, 3, .008)), '#7ea2c2', 0, cobre=.75)
    # the dolphins: three at the leap over the near waves, and the gulls
    for xg, yg, e, v in ((w / 2 - .37, .78, .62, False), (w / 2 + .37, .78, .62, True), (w / 2, .46, .70, False), (.62, .47, .52, False), (w - .60, .47, .52, True)):
        G = fg.molda(grego_porta.golfinho(), F.px * e); Q.por(G, xg, yg, e, GOLFINHO, linha='#22304a', larg=.008, macio=.006, mistura=.35, traco=.10, degraus=(.30, .62), vira=v, dentro=1.)
    for xg, yg, k in ((2.02, 1.86, .10), (2.22, 1.95, .07), (2.86, 1.90, .09), (.55, 1.72, .08)): Q.traco(mo.curva([(xg - k, yg - k * .15), (xg - k * .5, yg + k * .35), (xg, yg), (xg + k * .5, yg + k * .35), (xg + k, yg - k * .15)], 6), .014, '#4a5a68', (0, 0))
    # the frame: as the griffins' panel has it, the band blue
    dd = np.minimum.outer(np.minimum(np.arange(F.ny) + .5, F.ny - np.arange(F.ny) - .5) / F.py, np.minimum(np.arange(F.nx) + .5, F.nx - np.arange(F.nx) - .5) / F.px); faixa_ = lambda a, b: ((dd >= a) & (dd < b)).astype(np.float32); F.chapa(faixa_(0, .17), VERM, .8, vario=.22)
    def volta(desenha):
        def f(c, p):
            for i in range(4): L = w if i % 2 == 0 else h; c.save(); c.translate(w / 2, h / 2); c.rotate(90 * i); c.translate(-L / 2, -(h if i % 2 == 0 else w) / 2); c.clipPath(mo.via([(0, 0), (L, 0), (L - .2, .2), (.2, .2)], True), skia.ClipOp.kIntersect, True); desenha(c, p, L); c.restore()
        return mk(f)
    F.chapa(volta(lambda c, p, L: mo.meandro(c, p, L, .042, .130, int(round(L / .12)), 0)), '#efe2c8', .4); ou(np.maximum(faixa_(.008, .024), faixa_(.146, .170))); q = faixa_(.024, .027) + faixa_(.143, .146) + faixa_(.170, .174); F.c *= (1 - q * .7)[..., None]
    F.tempo(.45, .24, .10, .8); F.r = np.where(F.m > .5, OURO_ASP + .08, np.clip(F.r, .45, 1)); return F.assa(raios=(.004, .012))


if __name__ == '__main__':
    os.makedirs(DIR, exist_ok=True); a = mar(2048 if '--grava' in sys.argv else 1536); ver(a, os.path.join(DIR, 'mar.png')); w = Image.fromarray(np.uint8(np.clip(a[0], 0, 1) * 255 + .5)); w.save(os.path.join(DIR, 'mar-cor.png'))
    if '--grava' in sys.argv:
        P = Pacote('grego'); n = Image.fromarray(np.uint8(np.round((a[1] * .5 + .5) * 255))); o = Image.fromarray(np.uint8(np.clip(a[2], 0, 1) * 255 + .5)); W, H = w.size; fino = lambda im, k: im.resize((int(W / k), int(H / k)), Image.LANCZOS).resize((W, H), Image.BICUBIC)
        P.mural('mar', 'mar', (0, 0, 1, 1), (4.8, 2.4)); P.d['tex']['mar'] = dict(w=W, h=H, heroi=1, a=_uri(w, 'webp', 66), n=_uri(fino(n, 1.4), 'webp', 34), o=_uri(fino(o, 1.4), 'webp', 34)); print({k: round(len(P.d['tex']['mar'][k]) / 1e6, 2) for k in 'ano'}); P.grava(sufixo='-5')
