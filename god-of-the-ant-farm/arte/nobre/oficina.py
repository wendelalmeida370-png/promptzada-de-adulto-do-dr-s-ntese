# oficina: what every people's workshop of drawing shares — the strips of moulding (a length that closes on itself, marble under them),
# the small runs of ornament with their gold, the sheet that holds several strips one over the other, the band of figures that must
# not be cut where a hall joins two of them, and the bench: make, look, check, weigh, write. A people's own file (povos/<povo>_plano.py)
# keeps only what is its own: its colours, its mouldings, its scenes.
#
#   from oficina import Oficina, folhagem, camadas
#   of = Oficina('grego', pedra='#e9e3d8', fundo='#1c3d72', ouro='#f0c674', aspero=.33, volta=5.4)
#   def ovos(ppm): F = of.tira(.12, 16, ppm); F.perfil([...]); of.contas(F, .017, .0095, 90); return of.ovo_dardo(F, .034, .106, 72)[0] and F
#   def faixas(P): return of.empilha([('ovos', .12, ovos), …], 1024, 5.4, 'faixas', P)
#   FAZ = dict(faixas=faixas, …); GUARDA = dict(faixas=dict(heroi=1, a=('webp', 66), n=('webp', 42), o=('webp', 32)), …)
#   if __name__ == '__main__': of.banca(FAZ, GUARDA, sufixo='-2')
import json, os, sys, tempfile, time
import numpy as np
from scipy import ndimage as nd
from PIL import Image
import motivos as mo
from relevo import Folha, ver, lin, srgb, hexa, borra
from afresco import marmore
from pacote import Pacote, _uri

M = lambda F, f, *a, **k: F.mascara(lambda c, p: f(c, p, *a, **k))     # (a motif as a mask: M(F, mo.contas, F.w, y, r, n))


def camadas(F, mascaras, alto, jeito='folha', larg=.01, degrau=.002, fresta=.0025, sombra=.45):
    """Things that lie one on the other, the farthest first: each keeps its own section, stands a step over what it covers, and darkens the
    gap round it. mascaras: masks, or (mask, alto). → what they cover together."""
    z0 = F.z.copy(); tudo = np.zeros_like(F.z)
    for i, m in enumerate(mascaras):
        m, h = m if isinstance(m, tuple) else (m, alto); d = m > .5
        if not d.any(): continue
        roda = np.clip(borra(m, fresta * F.px, F.em_x, F.em_y) * 2, 0, 1) * (1 - m); F.c *= (1 - roda * sombra)[..., None]; F.z -= roda * degrau * .8; F.z = np.where(d, z0 + degrau * (1 + i % 2) + F.secao(m, jeito, larg) * h, F.z); tudo = np.maximum(tudo, m)
    return tudo


def folhagem(F, x, y, R, cor=None, alto=.012, larg_=None, onde=None, **k):
    """An acanthus leaf carved whole: lobes behind, lobes before, the rib, the grooves of each layer only where it is seen. onde: where else to repeat it, [(x, y, g), …]. → its mask."""
    onde = onde or [(x, y, k.pop('g', 0.))]; w = larg_ or R * .045; z0 = F.z.copy(); tudo = np.zeros_like(F.z); f = lambda q: F.mascara(lambda c, p: [mo.acanto(c, p, X, Y, R, g, parte=q, **k) for X, Y, g in onde]); ms = [f(q) for q in (0, 1, 2)]
    for q, m in enumerate(ms):
        d = m > .5; roda = np.clip(borra(m, max(R * .006, 1.2 / F.px) * F.px, F.em_x, F.em_y) * 2, 0, 1) * (1 - m); F.c *= (1 - roda * .40)[..., None]; F.z = np.where(d, z0 + F.secao(m, 'folha' if q < 2 else 'redondo', w) * alto + alto * (.7, 1.3, 1.6)[q], F.z)
        if cor: F.pinta(m, cor)
        v = f('veio%d' % q) * m; F.cava(v, alto * .32, 'redondo', R * .005); F.c *= (1 - v * .28)[..., None]; tudo = np.maximum(tudo, m)
    return tudo


def volta(F, w, h, borda, desenha):
    """A run of ornament turned round the four sides of a w × h picture: desenha(c, p, length) draws it with its foot on the outer edge (y = 0)."""
    import skia
    def f(c, p):
        for i in range(4): L, H = (w, h) if i % 2 == 0 else (h, w); c.save(); c.translate(w / 2, h / 2); c.rotate(90 * i); c.translate(-L / 2 + borda, -H / 2); c.clipRect(skia.Rect.MakeLTRB(0, 0, L - 2 * borda, borda)); desenha(c, p, L - 2 * borda); c.restore()
    return F.mascara(f)


def inclina(n):
    """How steep a relief is: the middle angle of its normals, in degrees (n: unit vectors, or bytes)."""
    n = n.astype(np.float32) / 127.5 - 1 if n.dtype == np.uint8 else n.astype(np.float32) / (127 if n.dtype == np.int8 else 1); return float(np.degrees(np.median(np.arctan2(np.hypot(n[..., 0], n[..., 1]), np.maximum(n[..., 2], .01)))))


class Oficina:
    """The bench of one people. pedra, veio, nuvem: its marble (or lime, or wood) under the mouldings; fundo: the colour behind the ornament;
    ouro, aspero: its leaf of gold; volta: the length of a strip of moulding, in metres; mostra: masks may be shown on."""
    def __init__(o, povo, pedra='#e9e3d8', veio='#9a958e', nuvem='#ddd3c2', fundo='#1c3d72', ouro='#f0c674', aspero=.33, volta=5.4, poeira=(.5, .2), grupo=''):
        o.grupo = grupo; o.povo, o.pedra_, o.veio, o.nuvem, o.fundo, o.cor_ouro, o.aspero, o.volta, o.poeira = povo, pedra, veio, nuvem, fundo, ouro, aspero, volta, poeira; o.dir = os.environ.get('NOBRE_RASCUNHO') or os.path.join(tempfile.gettempdir(), 'nobre-' + povo); o.colunas = 2048

    # ---- the ground of a strip, and its gold
    def pedra(o, F, seed=1, forca=.42, cor=None, passo=.7):
        """The people's stone over the whole sheet: faint veins, a warm cloud."""
        c, r = marmore(F.ny // F.ss, F.nx // F.ss, F.px / F.ss, cor=cor or o.pedra_, veio=o.veio, nuvem=o.nuvem, seed=seed, passo=passo, forca=forca, asp=.42, larg=.012, inclina=0); F.c = np.repeat(np.repeat(c, F.ss, 0), F.ss, 1); F.r = np.repeat(np.repeat(r, F.ss, 0), F.ss, 1); return F

    def tira(o, h, seed, ppm, L=None): F = Folha(L or o.volta, h, ppm, 2, seed=seed, W=o.colunas); return o.pedra(F, seed)
    def ouro(o, F, m, k=1.): return F.pinta(m, o.cor_ouro, k, o.aspero, 1)
    def acaba(o, F, po=None, qu=None): F.mao(.0003, .02); F.gasta(k_po=o.poeira[0] if po is None else po, k_qu=o.poeira[1] if qu is None else qu); return F

    # ---- the small runs
    def ovo_dardo(o, F, y0, y1, n, alto=.016, fundo=None):
        """Eggs and darts between two heights, n of them. → the egg, the shell, the dart."""
        L = F.w; h = y1 - y0; g = F.faixa(y0, y1); ov, cs, d = (M(F, mo.ovos, L, y0, y1, n, q) * g for q in ('ovo', 'casca', 'dardo')); F.pinta(np.clip(g - ov - cs - d, 0, 1), fundo or o.fundo, .9)
        F.poe(ov, alto, 'redondo', h * .24, 'max'); F.poe(cs, alto * .72, 'cordao', h * .05); F.poe(d, alto * .60, 'chanfro', h * .05); return ov, cs, d

    def contas(o, F, y, r, n, alto=None, dourada=True):
        """Beads and reels along the strip at height y."""
        a, b = M(F, mo.contas, F.w, y, r, n), M(F, mo.contas, F.w, y, r, n, 'r'); alto = alto or r * .8; base = F.z.copy(); F.poe(a, alto, 'redondo', r, 'soma'); F.z = np.maximum(F.z, base); F.poe(b, alto * .9, 'redondo', r * .5, 'soma')
        if dourada: o.ouro(F, a)
        return a, b

    def grinalda(o, F, y, h, n, cor=None, passo=.034, alto=.0060, laco=.022):
        """A wreath of leaves on a torus of height h at y: n bows, from each the leaves run both ways to the crossed ribbons between. → the leaves, the ribbons."""
        u = F.w / n; tudo = np.zeros_like(F.z); k = int(u / passo); z0 = F.z.copy()
        for e in range(k, -1, -1):
            m = F.mascara(lambda c, p: [mo.ramada(c, p, (i + .5) * u + s * laco * .3, (i + .5) * u + s * (u / 2 - laco * .5), y, h, passo, e) for i in range(-1, n + 1) for s in (1, -1)]) * F.faixa(y - h / 2, y + h / 2); d = m > .5
            if not d.any(): continue
            roda = np.clip(borra(m, .0022 * F.px, F.em_x) * 2, 0, 1) * (1 - m); F.c *= (1 - roda * .55)[..., None]; F.z -= roda * .0016; F.z = np.where(d, z0 + .0022 + F.secao(m, 'folha', .009) * alto, F.z); tudo = np.maximum(tudo, m)
            if cor: F.pinta(m, cor)
            v = F.mascara(lambda c, p: [c.drawPath(mo.fita([(X + s * passo * (.25 + .5 * (j == 1)), y + (j - 1) * h * .333 * .96), (X + s * passo * (1.45 + .5 * (j == 1)), y + (j - 1) * h * .350 * .96)], [.0030, .0012]), p) for i in range(-1, n + 1) for s in (1, -1) for j in range(3) for X in ((i + .5) * u + s * (laco * .3 + passo * e),)]) * m; F.cava(v, .0020, 'redondo', .0012); F.c *= (1 - v * .30)[..., None]
        q = F.mascara(lambda c, p: [c.drawPath(mo.fita([(X - np.tan(a) * h * .53, y - h * .53), (X + np.tan(a) * h * .53, y + h * .53)], laco, (0, 0)), p) for i in range(-1, n + 1) for X, a in (((i + .5) * u, 0), (i * u, .55), (i * u, -.55))]) * F.faixa(y - h / 2, y + h / 2); roda = np.clip(borra(q, .0022 * F.px, F.em_x) * 2, 0, 1) * (1 - q); F.c *= (1 - roda * .5)[..., None]; F.z = np.where(q > .5, z0 + .0070 + F.secao(q, 'cordao', .004) * .004, F.z); return tudo * (1 - q), q

    # ---- strips on a sheet
    def empilha(o, nomes, H, L, set_, P, larg=8):
        """Strips one over the other in one picture (each its own rows, its edge rows repeated into the space between), and their names in the pack.
        nomes: [(name, height in metres, faz(ppm) → a Folha, or the three pictures)]."""
        alto = [int(h * (H - larg * len(nomes)) / sum(h for _, h, _ in nomes)) for _, h, _ in nomes]; A = []; y = H
        for (nome, h, faz), n in zip(nomes, alto):
            t = time.time(); F = faz(n / h); a, n_, orm = F if isinstance(F, tuple) else F.assa(); assert a.shape[0] == n, (nome, a.shape, n); print('  %-12s %4d linhas, %3.0f/m  %.1f s' % (nome, n, n / h, time.time() - t)); p = larg // 2; A.append([np.pad(q, ((p, larg - p), (0, 0), (0, 0)), mode='edge') for q in (a, n_, orm)]); y0 = y - p; P.trim(nome, set_, ((y0 - n) / H, y0 / H), h, L); y -= n + larg
        out = [np.concatenate([q[k] for q in A], 0) for k in range(3)]; falta = H - out[0].shape[0]; return [np.pad(q, ((0, falta), (0, 0), (0, 0)), mode='edge') for q in out]

    def banda(o, nome, L, H, compoe, molde, campo=(.05, .952), fundo=None, ppm=256, seed=30, po=(.45, .18)):
        """A band of figures as a strip for empilha: the people's stone, a painted field, a moulding above and below, and compoe(F, stone) to lay
        the figures. A hall lays its bands in turn: a figure over an end would be cut in half there, so that is refused."""
        def faz(linhas):
            F = Folha(L, H, ppm, 2, seed=seed, W=2048, H=int(round(linhas * H))); o.pedra(F, 5, .2); nua = F.c.copy(); g = F.faixa(*campo); F.pinta(g, fundo or o.fundo, .97, .72); from relevo import ruido
            F.c *= (1 + ruido(F.ny, F.nx, 60, 7, 3) * .22 * g)[..., None]; F.perfil(molde); z0 = F.z.copy(); compoe(F, nua); b = 6; dz = F.z - z0; dz = np.abs(dz - np.median(dz[:, 0])); toca = [round(float(dz[:, p].max()) * 1000, 1) for p in (slice(0, b), slice(-b, None))]
            if max(toca) > .3: raise SystemExit('%s: uma figura passa da ponta da faixa (mm: %s)' % (nome, toca))
            o.acaba(F, *po); return F.assa()
        return faz

    # ---- the bench
    def confere(o, nome, a, n, orm):
        """What the eye would find too late: metal where the paint over it is no metal's colour (gold, bronze or iron); a relief that is no relief."""
        import colorsys
        a, orm = np.asarray(a, np.float32) / (255 if a.dtype == np.uint8 else 1), np.asarray(orm, np.float32) / (255 if orm.dtype == np.uint8 else 1); m = orm[..., 2] > .75; r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx, mn = a.max(-1), a.min(-1); s = (mx - mn) / np.maximum(mx, .02); quente = (r >= g * .97) & (g > b) & ((g - b) > .28 * (r - b)); cinza = s < .16; ruim = m & ~(quente | cinza) & (mx > .12); k = ruim.sum() / max(1, m.sum())
        if m.sum() > 50 and k > .02: L, C = ruim.nonzero(); raise SystemExit('%s: metal sob tinta que não é de metal em %.1f %% do metal (linhas %d–%d, colunas %d–%d)' % (nome, k * 100, L.min(), L.max(), C.min(), C.max()))
        return k

    def comprime(o, im, como, base):
        """One picture as it will be kept. como: (format, quality[, how many times its fine grain is thinned first]). → its uri, and what it became."""
        import base64, io
        fmt, q, fino = (tuple(como) + (1,))[:3]; h, w = im.shape[:2]; I = Image.fromarray(im); I = I if fino == 1 else I.resize((int(w / fino), int(h / fino)), Image.LANCZOS).resize((w, h), Image.BICUBIC); u = _uri(I, fmt, q); return u, np.asarray(Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB'))

    def guarda(o, P, nome, k, perde=.10):
        """One picture and its names into the pack, from what was kept: weighed, and its relief measured — one that lost more than a tenth of its
        steepness in the keeping is refused (the pebbles went flat that way: T-2418)."""
        z = np.load(os.path.join(o.dir, nome + '.npz')); s = k.get('set', nome); h, w = z['a'].shape[:2]; n8 = np.uint8(np.round((z['n'].astype(np.float32) / 127 * .5 + .5) * 255)); t = dict(w=w, h=h); o.confere(nome, z['a'], n8, z['o'])
        for c, im in dict(a=z['a'], n=n8, o=z['o']).items():
            t[c], volta = o.comprime(im, k[c], c)
            if c == 'n': i0, i1 = inclina(n8), inclina(volta)
        if k.get('heroi'): t['heroi'] = 1
        P.d['tex'][s] = t; print('%-13s %4d x %-4d  cor %4.0f  relevo %4.0f  orm %4.0f KB   inclinação %.1f -> %.1f graus' % (s, w, h, *(len(t[c]) * .75 / 1024 for c in 'ano'), i0, i1))
        if i0 > 4 and i1 < i0 * (1 - perde): raise SystemExit('%s: o relevo perdeu %.0f %% da inclinação ao ser guardado' % (s, 100 * (1 - i1 / i0)))
        for tipo, d in json.load(open(os.path.join(o.dir, nome + '.json'))).items(): P.d[tipo].update(d)

    def banca(o, FAZ, GUARDA, sufixo, extra=(), args=None):
        """The command line of a people's file: names make those pictures (all of them without a name; `extra` ones only when asked), each kept as
        numbers (.npz), names (.json) and a lit look (.png); --pesa and --grava make what is missing and write the pack, beside them or in js/."""
        argv = sys.argv[1:] if args is None else args; nomes = [a for a in argv if not a.startswith('--')]; os.makedirs(o.dir, exist_ok=True); todos = [k for k in FAZ if k not in extra]; leva = '--grava' in argv or '--pesa' in argv
        for nome in nomes or ([k for k in todos if not os.path.exists(os.path.join(o.dir, k + '.json'))] if leva else todos):
            t = time.time(); P = Pacote(o.povo); a = FAZ[nome](P); o.confere(nome, *a); np.savez(os.path.join(o.dir, nome + '.npz'), a=np.uint8(np.clip(a[0], 0, 1) * 255 + .5), n=np.int8(np.round(a[1] * 127)), o=np.uint8(np.clip(a[2], 0, 1) * 255 + .5)); json.dump({k: P.d[k] for k in ('trims', 'tiles', 'murais')}, open(os.path.join(o.dir, nome + '.json'), 'w')); ver(a, os.path.join(o.dir, nome + '.png')); print('%s: %s, %.1f s' % (nome, a[0].shape, time.time() - t), flush=True)
        if leva:
            P = Pacote(o.povo, o.grupo)
            for nome in todos: o.guarda(P, nome, GUARDA[nome])
            P.grava(sufixo=sufixo, pasta=None if '--grava' in argv else o.dir)
