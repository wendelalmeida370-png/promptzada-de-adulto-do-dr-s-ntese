# nordico_templo: what the Norse temple of staves wears and the palace does not — «a floresta entalhada» (planos/vitrine.md §9, D-1293):
# the portal, a stag that climbs one jamb and a serpent that comes down the other to meet its antlers over the door; the great gable, two
# stags at the tree with the serpent in its roots and the eagle at its head; the openwork arches between the gallery's staves; the carved
# frame of the small high windows; the picture stone of the tree; the gilded vane of the spire.
#   VENV/bin/python arte/nobre/povos/nordico_templo.py [what …] [--rapido] [--pesa | --grava]
# what: portal empena janela arco pedra vane (all by default), kept in $NOBRE_RASCUNHO/templo; --grava writes js/nobre-nordico-5.js.
# The hand, the ribbons that weave, the heads: nordico_fora's.
import os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import nordico_fora as nf
from nordico_fora import f, mo, nd, np, skia, Folha, Pacote, ruido, lin, hexa, ver, mapas, recorte, longe, leves, fio, trama, cabeca, espelha, tira_fundo, lenho, acaba, espir, cur, bez, fita, via, P_, S_, VERM, AMAR, VERDE, MEL, LA, PRETO, FUNDO, CARV, FERRO, PEDRA, RAP, SS, cavalo_
import grego_fora as gf

DIR = os.path.join(os.path.dirname(nf.DIR), 'templo'); W, H = 2048, 1024
RUBRO, OSSO = '#a8412b', '#e2cfa4'
# (the picture stone stands on the sheet in the portal's own doorway)
LUG = {'portal': (0, 0, 1024, 1024), 'pedra': (306, 226, 412, 792), 'empena': (1024, 0, 1024, 552), 'janela': (1024, 560, 456, 456), 'vane': (1488, 560, 560, 260), 'arco': (1488, 828, 560, 196)}
folha = lambda n, w, h, seed, cor=CARV, **k: nf.folha(LUG, n, w, h, seed, cor, **k)
uvde = lambda n: nf.uvde(LUG, n, W, H)


def risca(F, pts, k=.6, w=(.010, .022, .008), a=-.006):
    q = F.mascara(lambda c, p: c.drawPath(fita(np.asarray(pts, float), list(w)), p)); F.poe(q, a, 'redondo', .008, 'soma'); F.pinta(q, PRETO, k); return q


# ------------------------------ the stag ------------------------------
encolhe = lambda P, c: np.stack([np.where((P := np.asarray(P, float).reshape(-1, 2))[:, 0] > 1., 1 + (P[:, 0] - 1) * c, P[:, 0]), P[:, 1]], 1)
def veado(x, y, k=1., s=1, cor=MEL, w=1., curto=1.):
    """A stag that climbs, seen from its side: its ribbons (the body, the legs, the tail), told from its hind hooves' ground; s −1: looking left; curto: how far its forelegs reach."""
    T = lambda P: encolhe(P, curto) * [s * k, k] + [x, y]; r = lambda *a: [v * k * w for v in a]; fe = lambda P, W_, a: fio(T(P), r(*W_), a, cor, tipo='fera')
    return [fe([(.20, .60), (.34, .80), (.50, 1.16), (.74, 1.52), (.84, 1.92), (.93, 2.22), (1.00, 2.34)], (.085, .155, .112, .150, .098, .070, .055), .044),
            fe([(.36, .84), (.66, .66), (.50, .36), (.62, .08)], (.120, .072, .040, .044), .032), fe([(.28, .74), (.30, .46), (.06, .26), (.12, .04)], (.090, .062, .036, .040), .026),
            fe([(.78, 1.56), (1.08, 1.40), (1.34, 1.58), (1.24, 1.84)], (.095, .054, .036, .036), .032), fe([(.70, 1.40), (1.02, 1.12), (1.32, 1.20), (1.40, .98)], (.080, .050, .034, .036), .026),
            fe([(.22, .66), (.06, .78), (.04, .94)], (.040, .038, .012), .026)]


def cascos(F, x, y, k, s=1, curto=1.):
    for a, b, g in ((.62, .06, -1.4), (.12, .02, -1.45), (1.22, 1.88, 1.9), (1.405, .95, -1.2)):
        a = float(encolhe((a, b), curto)[0, 0]); c = np.array([x + s * a * k, y + b * k]); g = g if s > 0 else np.pi - g; q = F.mascara(lambda cv, p: cv.drawPath(via(mo.poe([(-.045, .034), (.045, .048), (.050, -.034), (-.045, -.034)], c[0], c[1], g, k), True), p)); F.poe(q, .012, 'redondo', .012 * k, 'soma'); F.pinta(q, PRETO, .92, .5)


def cara(F, x, y, g, k=1., s=1, cor=MEL, base=.062):
    """The stag's head in profile, from its nape (x, y) along g: a long straight muzzle, the leaf of the ear thrown back, the almond eye."""
    g = g if s > 0 else -g; T = lambda pts: mo.poe(np.asarray(pts, float), x, y, g, k, s < 0); C = lambda pts, n=8: T(cur(np.asarray(pts, float), n, True)); tudo = np.zeros_like(F.z)
    for pts, c, h in (([(-.02, .05), (-.10, .15), (-.23, .22), (-.29, .16), (-.21, .07), (-.08, .0)], cor, .7), ([(-.10, -.07), (-.10, .05), (-.02, .105), (.09, .095), (.20, .050), (.34, .030), (.43, .025), (.465, -.015), (.43, -.055), (.33, -.062), (.22, -.080), (.12, -.115), (.0, -.12)], cor, 1.)):
        m = F.mascara(lambda cv, p: cv.drawPath(via(C(pts), True), p)); F.z = np.where(m > .5, base + F.secao(m, 'redondo', .045 * k) * .030 * h * k ** .5, F.z).astype(np.float32); F.pinta(m, c, .95, .5); q = np.exp(-((F.dist(m, teto=.04 * k) - .012 * k) / (.0036 * k)) ** 2) * (m > .5); F.z -= (q * .0035).astype(np.float32); F.c *= (1 - .55 * q)[..., None]; tudo = np.maximum(tudo, m)
    e = F.mascara(lambda cv, p: cv.drawPath(via(C([(.02, .035), (.07, .070), (.13, .055), (.165, .030), (.11, .018), (.05, .018)]), True), p)); F.poe(e, .008 * k, 'redondo', .02 * k, 'soma'); F.pinta(e, LA, .97, .5); e = F.mascara(lambda cv, p: mo.disco(cv, p, *T([(.095, .043)])[0], .020 * k)); F.pinta(e, PRETO, .97, .3)
    risca(F, T([(.445, -.022), (.36, -.028), (.27, -.030)]), .8, [.006 * k, .012 * k, .005 * k]); risca(F, T([(-.06, .06), (-.14, .13), (-.24, .175)]), .7, [.02 * k, .03 * k, .008 * k]); e = F.mascara(lambda cv, p: mo.disco(cv, p, *T([(.425, .002)])[0], .010 * k)); F.pinta(e, PRETO, .95)
    return tudo


def volutas(F, itens, cor=AMAR, a=.010):
    """The whorls of a hip and a shoulder."""
    for x, y, r, g, v in itens: q = F.mascara(lambda c, p: c.drawPath(fita(espir(x, y, r, g, v), [r * .30, r * .14]), p)); F.poe(q, a, 'redondo', r * .12, 'soma'); F.pinta(q, cor, .95, .5)


def folhas(F, itens, cor=VERDE, a=.030):
    """Leaves of three lobes on their stalks: (x, y, the way they point, how long)."""
    for x, y, g, k in itens:
        T = lambda pts: mo.poe(np.asarray(pts, float), x, y, g, k); q = F.mascara(lambda c, p: [c.drawPath(via(T(cur(np.asarray(P, float), 7, True)), True), p) for P in ([(0, -.05), (.30, -.20), (.62, -.16), (1.0, .0), (.62, .16), (.30, .20), (0, .05)], [(.05, .05), (.18, .32), (.48, .52), (.50, .28), (.30, .10)], [(.05, -.05), (.18, -.32), (.48, -.52), (.50, -.28), (.30, -.10)])])
        F.poe(q, a, 'redondo', .10 * k); F.pinta(q, cor, .94, .6); risca(F, T([(.05, 0), (.45, .0), (.85, 0)]), .6, [.05 * k, .05 * k, .02 * k])


def pele(F, r, passo, n, dentro, tri):
    """The sheet's heights as a skin in front of its wall, only where dentro(x, y) (of a cell's middle)."""
    V, N, U, T = gf.pano_(F, r, passo, uvde(n), None, None, True); c = V[T].mean(1); T = T[dentro(c[:, 0], c[:, 1])]; m = f.enxuga(f.Malha(V, T, uv=U)); m = f.decima(m, tri, uv='mantem') if len(T) > tri else m; m = f.fecha_normais(m, 75); return m.V, m.N, m.uv, m.tri()


# ------------------------------ the portal ------------------------------
PW, PH, VW, VH = 3.8, 3.8, 1.6, 3.0
def portal():
    F = folha('portal', PW, PH, 7); lenho(F, '#8a5a33', 3, 'y', .30); a, b = (PW - VW) / 2, (PW + VW) / 2; B = .085; R = lambda x0, y0, x1, y1: F.mascara(lambda c, p: mo.ret(c, p, x0, y0, x1, y1))
    campo = np.clip(R(B, B, PW - B, PH - B) - R(a - B, -1, b + B, VH + B), 0, 1); tira_fundo(F, campo, .016); q = np.clip(R(0, 0, PW, PH) - campo, 0, 1); F.poe(q, .056, 'chanfro', .012)
    for z in (.5,): l = F.mascara(lambda c, p: [c.drawRect(skia.Rect.MakeLTRB(B * z, B * z, PW - B * z, PH - B * z), mo.traca(p, .026)), c.drawRect(skia.Rect.MakeLTRB(a - B * z, -1, b + B * z, VH + B * z), mo.traca(p, .026))]); F.cava(l * q, .008, 'chanfro', .006); F.pinta(l * q, VERM, .92, .6)
    k = .74; x0, y0 = .075, .72; cervo = veado(x0, y0, k, 1, MEL, 1.28, .42)
    # (the antlers: up the corner and along over the door, the tines rising; the great serpent down the other jamb)
    ch = [fio([(.80, 2.56), (.62, 2.74), (.42, 2.92), (.26, 3.18), (.36, 3.46), (.58, 3.60)], [.034, .036, .034, .030, .026, .010], .030, OSSO, tipo='liso'), fio([(.84, 2.60), (.80, 2.86), (.88, 3.12), (1.16, 3.30), (1.56, 3.36), (1.92, 3.50), (2.10, 3.66)], [.034, .038, .036, .034, .030, .026, .010], .030, OSSO, tipo='liso'),
          fio([(.36, 2.98), (.20, 2.88), (.15, 2.66)], [.026, .024, .008], .026, OSSO, tipo='liso'), fio([(.29, 3.32), (.18, 3.46), (.17, 3.64)], [.024, .022, .008], .026, OSSO, tipo='liso'), fio([(.93, 3.18), (.88, 3.40), (.98, 3.64)], [.028, .026, .008], .026, OSSO, tipo='liso'), fio([(1.32, 3.32), (1.30, 3.50), (1.44, 3.66)], [.026, .024, .008], .026, OSSO, tipo='liso'), fio([(1.66, 3.38), (1.72, 3.24), (1.90, 3.16)], [.024, .022, .008], .026, OSSO, tipo='liso')]
    cob = fio([(3.02, .20), (3.36, .18), (3.62, .42), (3.50, .78), (3.10, .92), (2.92, 1.24), (3.14, 1.54), (3.54, 1.66), (3.60, 2.02), (3.28, 2.24), (2.95, 2.44), (2.98, 2.80), (3.36, 2.94), (3.62, 3.20), (3.46, 3.56), (3.08, 3.62), (2.80, 3.40), (2.56, 3.26)], [.014, .050, .076, .092, .104, .112, .118, .122, .124, .126, .126, .124, .120, .114, .106, .098, .090, .080], .042, RUBRO)
    # (the thin ones: runners through both jambs, over the lintel)
    t = np.linspace(.16, 3.0, 300); s = np.sin; asc = lambda cx, amp, p, fz, sg=1: np.stack([cx + amp * s(2 * np.pi * t / p + fz) * np.clip((3.12 - t) / .3, .35, 1), t], 1); lin2 = lambda P, w, c, al=.015: fio(P, w, al, c, liso=True)
    A = fio([(.16, .16), (.52, .30), (.92, .20), (.94, .52), (.52, .62), (.18, .40), (.14, .92), (.20, 1.42), (.62, 1.26), (.94, 1.06), (.92, 1.62), (.52, 1.98), (.16, 2.10), (.22, 2.50), (.60, 2.36), (.94, 2.70), (.92, 3.02)], [.012, .030, .035, .036, .036, .036, .036, .036, .036, .036, .036, .036, .036, .036, .036, .036, .038], .019, AMAR)
    B2 = fio([(.94, .16), (.60, .16), (.28, .30), (.30, .62), (.62, .84), (.94, .84), (.90, 1.34), (.46, 1.50), (.16, 1.72), (.36, 2.12), (.74, 2.12), (.94, 2.36), (.74, 2.52), (.46, 2.66), (.18, 2.32), (.16, 1.94)], [.012, .026, .030, .030, .030, .030, .030, .030, .030, .030, .030, .030, .030, .030, .026, .012], .016, VERDE)
    C1 = lin2(asc(3.27, .33, 1.32, .9), .036, AMAR, .019); C2 = lin2(asc(3.27, .30, .94, 3.6), .030, VERDE, .017)
    D = fio([(.62, 3.02), (.96, 3.50), (1.24, 3.62), (1.52, 3.18), (1.86, 3.18), (2.12, 3.62), (2.44, 3.62), (2.62, 3.20), (2.96, 3.14), (3.20, 3.40), (3.52, 3.42), (3.60, 3.64)], [.034, .034, .034, .034, .034, .034, .034, .034, .034, .034, .028, .010], .018, VERM)
    E = fio([(.66, 3.66), (1.06, 3.18), (1.38, 3.60), (1.70, 3.62), (2.02, 3.20), (2.36, 3.20), (2.66, 3.62), (2.98, 3.30), (3.30, 3.18), (3.60, 2.86), (3.50, 2.56)], [.010, .028, .030, .030, .030, .030, .030, .030, .030, .024, .010], .016, AMAR)
    trama(F, [*cervo, *ch, cob, A, B2, C1, C2, D, E], .013, .010)
    cascos(F, x0, y0, k, 1, .42); volutas(F, ((x0 + .35 * k, y0 + .80 * k, .085, 1.2, 1.7), (x0 + .76 * k, y0 + 1.54 * k, .080, 3.4, 1.7)), VERM)
    cara(F, .800, 2.47, -.36, .72); cabeca(F, 2.54, 3.28, np.pi + .02, 1.10, True, RUBRO, .056, AMAR, LA); cabeca(F, .92, 3.05, 1.45, .30, True, AMAR, .044, VERM, LA); cabeca(F, .60, 3.00, 2.5, .28, False, VERM, .044, AMAR, LA)
    acaba(F, .45, .35, .012, .55); hole = lambda x, y: ~((np.abs(x) < VW / 2) & (y < VH)); A_ = pele(F, .010, .025, 'portal', hole, 6000); return dict(mapa=mapas(F, .010), modelos={'portal-cervo': [A_, longe(A_, 1100)]})


# ------------------------------ the great gable ------------------------------
EW, EH = 9.2, 4.96
def empena():
    F = folha('empena', EW, EH, 11); m = EW / 2; lenho(F, '#8a5a33', 5, 'y', .30); teto = lambda x: EH * np.clip(1 - np.abs(x - m) / m, 0, 1); b = .24
    tri = F.mascara(P_([(b * 2.0, b * .8), (EW - b * 2.0, b * .8), (m, EH - b * 1.25)])); tira_fundo(F, tri, .03, larg=.016); fora = F.mascara(P_([(0, 0), (EW, 0), (m, EH)])) - tri; F.poe(np.clip(fora, 0, 1), .080, 'chanfro', .02)
    l = F.mascara(lambda c, p: c.drawPath(via([(b * 1.15, b * .42), (EW - b * 1.15, b * .42), (m, EH - b * .80)], True), mo.traca(p, .06))); F.cava(l, .014, 'chanfro', .014); F.pinta(l, VERM, .92, .6)
    k = 1.08; x0, y0 = 2.90, .46; G = 1.9  # (the stags as deep as the size asks)
    meio = veado(x0, y0, k, 1, MEL, 1.42); cx, cy = x0 + 1.00 * k, y0 + 2.36 * k
    os_ = [fio([(cx - .06, cy + .10), (cx - .30, cy + .26), (cx - .62, cy + .14), (cx - .86, cy - .16), (cx - 1.02, cy - .42)], [.050, .054, .048, .040, .014], .036, OSSO, tipo='liso'), fio([(cx - .30, cy + .24), (cx - .40, cy + .44)], [.040, .012], .030, OSSO, tipo='liso'), fio([(cx - .60, cy + .14), (cx - .80, cy + .01)], [.036, .010], .030, OSSO, tipo='liso'), fio([(cx - .84, cy - .14), (cx - 1.02, cy - .30)], [.034, .010], .030, OSSO, tipo='liso'), fio([(cx - .44, cy + .20), (cx - .52, cy - .12), (cx - .70, cy - .30)], [.036, .032, .010], .030, OSSO, tipo='liso')]
    # (tendrils of the tree that fill the corner; a small serpent)
    A = fio([(m - .10, 1.10), (3.86, .72), (3.30, .42), (2.60, .40), (2.10, .80), (2.36, 1.30), (2.96, 1.36), (3.10, 1.84), (2.66, 2.06), (2.30, 1.78)], [.050, .044, .042, .040, .040, .040, .038, .034, .028, .012], .028, VERDE, tipo='liso')
    B = fio([(1.02, .36), (1.50, .60), (2.02, .42), (2.44, .72), (2.20, 1.16), (1.70, 1.02), (1.66, .62), (2.10, .30), (2.90, .62), (3.30, 1.10), (3.80, 1.30), (4.22, 1.72)], [.012, .044, .050, .052, .052, .052, .052, .050, .046, .042, .034, .012], .032, AMAR)
    C = fio([(m - .06, 1.9), (4.20, 1.96), (3.70, 1.60), (3.24, 2.10), (3.10, 2.62), (3.44, 2.96), (3.90, 2.70), (4.30, 2.96), (4.36, 3.36)], [.040, .036, .034, .034, .034, .034, .034, .030, .012], .024, VERDE, tipo='liso')
    meio += os_ + [A, B, C]
    tronco = fio([(m, .30), (m, 1.2), (m, 2.2), (m, 3.2), (m, 4.0)], [.20, .13, .115, .10, .05], .050, '#7d5a34', tipo='cobra'); cob = fio([(1.60, .26), (2.60, .22), (3.40, .44), (4.10, .70), (4.92, .62), (5.40, .34), (5.80, .56), (5.30, .96), (4.50, .98), (4.02, 1.40), (4.50, 1.84), (5.04, 1.56), (5.36, 1.26)], [.02, .06, .080, .092, .100, .100, .100, .098, .096, .092, .086, .078, .070], .048, RUBRO)
    trama(F, meio + espelha(meio, m) + [tronco, cob], .022, .014)
    for s in (1, -1):
        X = lambda x: x if s > 0 else EW - x; cascos(F, X(x0), y0, k, s); volutas(F, ((X(x0 + .35 * k), y0 + .80 * k, .150, 1.2 if s > 0 else 1.9, 1.7 * s), (X(x0 + .76 * k), y0 + 1.54 * k, .125, 3.4 if s > 0 else -.3, 1.7 * s)), VERM, .016)
        cara(F, X(cx - .03), cy - .06, .16, k * .98, s, MEL, .078); g = lambda a: a if s > 0 else np.pi - a
        folhas(F, [(X(2.30), 1.80, g(2.6), .34), (X(4.35), 3.34, g(1.9), .30), (X(1.62), .36, g(3.0), .26), (X(3.40), 1.62, g(1.2), .24), (X(3.42), 2.94, g(2.2), .26)], VERDE, .046)
        cabeca(F, X(1.02), .37, g(np.pi - .1), .50, s < 0, AMAR, .052, VERM, LA)
    cabeca(F, 5.36, 1.27, -.55, .92, False, RUBRO, .070, AMAR, LA)
    # (the eagle at the head of the tree, its wings along the two slopes)
    for s in (-1, 1):
        for i in range(7):
            t = i / 6; q = F.mascara(lambda c, p: c.drawPath(fita(bez((m + s * .06, 3.90 - t * .10), (m + s * (.22 + .10 * t), 3.98 - t * .24), (m + s * (.34 + .20 * t), 3.86 - t * .34), (m + s * (.40 + .24 * t - .10 * (t > .9)), 3.66 - t * .42), 12), [.05, .085, .03]), p)); F.poe(q, .050 + .010 * (i % 2), 'redondo', .03); F.pinta(q, (AMAR, OSSO)[i % 2], .92, .55)
    q = F.mascara(S_([(m - .10, 3.58), (m - .13, 3.90), (m - .09, 4.12), (m, 4.22), (m + .09, 4.12), (m + .13, 3.90), (m + .10, 3.58), (m, 3.36)])); F.poe(q, .085, 'redondo', .08); F.pinta(q, AMAR, .94, .55); q = F.mascara(lambda c, p: [c.drawPath(fita(bez((m - s * .02, 4.18), (m + .10, 4.24), (m + .20, 4.16), (m + .15, 4.06), 8), [.07, .05, .01]), p) for s in (1,)]); F.poe(q, .095, 'redondo', .02); F.pinta(q, OSSO, .95); q = F.mascara(lambda c, p: mo.disco(c, p, m + .035, 4.125, .022)); F.pinta(q, PRETO, .95)
    for j in range(3): risca(F, [(m - .08, 3.86 - j * .12), (m, 3.80 - j * .12), (m + .08, 3.86 - j * .12)], .6, [.012, .022, .012])
    acaba(F, .45, .35, .02, .55); A_ = gf.pano_(F, .020, .070, uvde('empena'), teto, 6000); return dict(mapa=mapas(F, .020), modelos={'empena-cervos': [A_, longe(A_, 900)]})


# ------------------------------ the window, the arches ------------------------------
JW = 1.5
def janela():
    """The frame of a small high window (0.62 m): two serpents round it, each with the other's tail in its mouth."""
    F = folha('janela', JW, JW, 17); lenho(F, '#8a5a33', 6, 'y', .30); m = JW / 2; v = .31; R = lambda a: F.mascara(lambda c, p: mo.ret(c, p, m - a, m - a, m + a, m + a)); campo = np.clip(R(m - .06) - R(v + .05), 0, 1); tira_fundo(F, campo, .012); q = np.clip(1 - campo, 0, 1); F.poe(q, .045, 'chanfro', .010); l = F.mascara(lambda c, p: [c.drawRect(skia.Rect.MakeLTRB(a, a, JW - a, JW - a), mo.traca(p, .022)) for a in (.03, m - v - .025)]); F.pinta(l, VERM, .92, .6)
    r = np.linspace(0, 2 * np.pi, 400, endpoint=False); quad = lambda a, n=5: np.stack([m + a * np.sign(np.cos(r)) * np.abs(np.cos(r)) ** (2 / n), m + a * np.sign(np.sin(r)) * np.abs(np.sin(r)) ** (2 / n)], 1)
    on = lambda c, amp, k, fz: quad(1.) * 1 if False else (lambda Q, N: Q + N * (amp * np.sin(k * r + fz))[:, None])(quad(c), f.nrm(quad(1.) - m) if False else (quad(1.) - m) / np.maximum(np.linalg.norm(quad(1.) - m, axis=1), 1e-6)[:, None])
    A = on(.53, .085, 8, 0)[20:372]; B = on(.53, .085, 8, np.pi)[220:400]; B = np.vstack([B, on(.53, .085, 8, np.pi)[0:172]]); C = on(.53, .11, 12, .6)
    trama(F, [fio(A, [.018, .050, .056, .056, .050], .030, MEL, liso=True), fio(B, [.018, .050, .056, .056, .050], .030, RUBRO, liso=True), fio(C, .017, .013, AMAR, fecha=True, liso=True)], .011, .010)
    for P, c in ((A, MEL), (B, RUBRO)): d = P[-1] - P[-8]; cabeca(F, P[-1][0], P[-1][1], float(np.arctan2(d[1], d[0])), .42, False, c, .046, AMAR, LA)
    acaba(F, .45, .35, .012, .5); fu = lambda x, y: ~((np.abs(x) < v) & (np.abs(y - m) < v)); A_ = pele(F, .010, .0155, 'janela', fu, 1800); return dict(mapa=mapas(F, .010), modelos={'janela-serpentes': [A_, longe(A_, 260)]})


AW, AH = 1.90, .66
def arco():
    """What hangs between two staves of the gallery: a round arch of plait under a rail, a beast's whorl in each corner, cut through."""
    F = folha('arco', AW, AH, 19); lenho(F, '#8a5a33', 7, 'x', .30); m = AW / 2; r = .86; ce = lambda R, n=80: np.stack([m + np.cos(t := np.linspace(np.pi * .985, np.pi * .015, n)) * R, -.36 + np.sin(t) * R], 1); t = np.linspace(0, 1, 160); P = ce(.90, 160); N = f.nrm(P - [m, -.36]); o = lambda k, fz: P + N * (.036 * np.sin(k * 2 * np.pi * t + fz))[:, None]
    fs = [fio(o(5, a), .022, .016, c, liso=True) for a, c in ((0, MEL), (2.094, VERM), (4.189, AMAR))]; band = fio(ce(.835), .024, .020, '#7a4c2a', liso=True, tipo='liso'); band2 = fio(ce(.965), .020, .020, '#7a4c2a', liso=True, tipo='liso'); vi = []
    for s in (0, 1): X = lambda x: AW - x if s else x; vi.append(fio([(X(.06), .10), (X(.09), .36), (X(.20), .50), (X(.33), .47), (X(.32), .37), (X(.22), .37)], [.030, .036, .034, .030, .024, .012], .022, VERDE if s else VERDE, tipo='cobra')); vi.append(fio([(X(.36), .56), (X(.50), .50), (X(.62), .545)], [.022, .020, .008], .018, AMAR, tipo='liso'))
    ID, Z = trama(F, [band, band2, *fs, *vi], .009, .014); g = F.faixa(.58, .66); F.z = np.where(g > .5, .040, F.z).astype(np.float32); F.pinta(g, '#7a4c2a', .85); l = F.faixa(.607, .633); F.cava(l, .006, 'chanfro', .005); F.pinta(l, VERM, .9); pe = F.mascara(lambda c, p: [mo.ret(c, p, a, 0, a + .05, AH) for a in (0, AW - .05)]); F.z = np.where(pe > .5, .036, F.z).astype(np.float32); F.pinta(pe, '#7a4c2a', .85)
    M = np.maximum.reduce([(ID >= 0).astype(np.float32), g, pe]); acaba(F, .5, .3, .012, .45); A_ = recorte(F, M, uvde('arco'), .030, .030, .0115, 1300, .008, True, .020); return dict(mapa=mapas(F, .008), modelos={'arco-galeria': [A_, longe(A_, 150)]})


# ------------------------------ the vane, the picture stone ------------------------------
XW, XH = 1.55, .72
def vane():
    """The gilded vane of a great ship set on the spire: a leaf of bronze cut through, a beast that looks back among its own coils, a small lion walking along its upper edge, tongues along the round one."""
    F = folha('vane', XW, XH, 23, '#a8772c'); F.z += 0; con = np.vstack([[(.10, .52), (1.36, .52)], bez((1.36, .52), (1.30, .18), (.86, .03), (.10, .04), 40)]); M = F.mascara(P_(con)); d = F.dist(M, teto=.2); aro = ((d < .045) & (M > .5)).astype(np.float32)
    fs = [fio([(.22, .14), (.34, .34), (.58, .42), (.84, .36), (1.02, .24), (1.14, .36), (1.02, .45), (.84, .43)], [.040, .062, .048, .056, .044, .034, .030, .028], .016, AMAR, tipo='fera'), fio([(.18, .44), (.44, .22), (.74, .16), (.92, .30), (.70, .44), (.40, .40), (.22, .26)], [.010, .020, .022, .022, .022, .018, .008], .010, AMAR, tipo='cobra'), fio([(.50, .10), (.62, .30), (.96, .42), (1.20, .46)], [.010, .020, .020, .010], .010, AMAR, tipo='cobra')]
    ID, Z = trama(F, fs, .006, .006); boca = cabeca(F, .85, .425, np.pi + .1, .34, True, AMAR, .016, VERM, LA); fera = F.mascara(lambda c, p: [c.drawPath(fita(np.array([(.42, .585), (.56, .62), (.72, .61)]), [.05, .065, .06]), p), c.drawPath(fita(np.array([(.72, .61), (.80, .655), (.86, .64)]), [.07, .06, .03]), p), c.drawPath(fita(bez((.42, .60), (.30, .64), (.34, .70), (.40, .69), 8), [.02, .016]), p)] + [c.drawPath(fita(np.array([(a, .60), (a + .02, .51)]), [.03, .022]), p) for a in (.42, .50, .66, .73)])
    F.z = np.where(fera > .5, .006 + F.secao(fera, 'redondo', .02) * .014, F.z).astype(np.float32); lg = F.mascara(lambda c, p: [c.drawPath(via([(x - .03, y), (x + .03, y), (x + .012, y - .055), (x, y - .075), (x - .012, y - .055)], True), p) for x, y in ()]); has = F.mascara(lambda c, p: mo.ret(c, p, .04, .0, .10, XH)); F.poe(np.maximum(aro, has), .020, 'redondo', .02)
    tudo = np.maximum.reduce([(ID >= 0).astype(np.float32) * M, boca * M, aro, fera, has, lg]); F.c[:] = lin(hexa('#d8a243')); F.r[:] = .34; F.m[:] = 1; fu = F.fundos(.010); F.c *= (1 - .55 * fu)[..., None]; A_ = recorte(F, tudo, uvde('vane'), .012, .012, .009, 1500, .006, True, .012); V, N, U, T = A_; A_ = (V + [XW / 2 - .07, 0, 0], N, U, T); return dict(mapa=mapas(F, .006), modelos={'vane': [A_, longe(A_, 260)]})


TW, TH = 1.04, 2.0
def pedra():
    """A picture stone: the tree with the eagle on its head and the serpent in its root, a stag either side of it; above, the moon and the sun; below, a rider with his spear. No writing on it."""
    F = folha('pedra', TW, TH, 63, PEDRA, asp=.82); n = ruido(F.ny, F.nx, .10 * F.px, 13, 6, False); g = ruido(F.ny, F.nx, 4, 15, 3, False); F.c[:] = lin(hexa('#8b867d')); F.c *= (1 + n * .22 + g * .16)[..., None]; F.z += n * .007 + g * .0010; m = TW / 2; Y = np.arange(F.ny)[::-1, None] / F.py
    con = np.concatenate([[(.07, 0), (.05, .6), (.07, 1.2)], cur([(.09, 1.40), (.14, 1.70), (.32, 1.92), (.58, 1.985), (.82, 1.86), (.95, 1.60), (.985, 1.30)], 8), [(.99, 1.1), (.975, .5), (.95, 0)]]); M = F.mascara(P_(con)); d = F.dist(M, teto=.2); cores = dict(claro='#cbc0a8', verm='#a23c28', preto='#2a2522', am='#c08f3c', verde='#6d7d55')
    campo = ((d > .070) & (Y > .26)).astype(np.float32); F.z -= nd.gaussian_filter(campo, .004 * F.px) * .020; F.pinta(campo, '#3b2c28', .72, .85); F.c *= (1 + n * .4 * campo)[..., None]; orla = np.exp(-((d - .036) / .009) ** 2) * (Y > .24); F.z -= (orla * .010).astype(np.float32); F.pinta(np.clip(orla, 0, 1), cores['verm'], .85, .8)
    def poe(tipo, quem, a=.016, l=.012):
        k = F.mascara(lambda c, p: [quem(c, p)] if callable(quem) else [c.drawPath(q if isinstance(q, skia.Path) else via(q, True), p) for q in quem]) * campo; F.poe(k, a, 'chanfro', l, 'soma'); F.pinta(k, cores[tipo], .85, .75)
    y0 = .86; poe('claro', [fita([(m, y0), (m, y0 + .4), (m, y0 + .84)], [.075, .050, .030])]); poe('claro', [fita(bez((m, y0 + h), (m + s * .10, y0 + h + .14), (m + s * w * .8, y0 + h + .16), (m + s * w, y0 + h + .02), 12), [.030, .022, .012]) for s in (-1, 1) for h, w in ((.36, .34), (.54, .28), (.70, .19))])
    poe('verde', lambda c, p: [mo.disco(c, p, m + s * a, y0 + b, .028) for s in (-1, 1) for a, b in ((.34, .35), (.28, .47), (.16, .50), (.28, .53), (.22, .67), (.12, .68), (.19, .69), (.13, .82), (.06, .84))], .014, .010)
    poe('am', [fita(bez((m, y0 + .92), (m + s * .10, y0 + 1.02), (m + s * .20, y0 + .98), (m + s * .22, y0 + .86), 10), [.04, .05, .012]) for s in (-1, 1)] + [fita([(m, y0 + .84), (m, y0 + .98)], [.07, .05]), fita(bez((m, y0 + .97), (m + .05, y0 + 1.02), (m + .08, y0 + .99), (m + .07, y0 + .95), 8), [.04, .012])])
    poe('verm', [fita(cur(np.array([(.20, y0 - .02), (.34, y0 - .10), (.48, y0 - .02), (.62, y0 - .10), (.76, y0 - .02), (.84, y0 + .06), (.78, y0 + .12)]), 8), [.010, .034, .038, .038, .036, .034, .030]), fita(bez((m - .12, y0 + .02), (m - .02, y0 + .10), (m + .08, y0 + .02), (m + .12, y0 - .10), 8), .024)])
    for s in (-1, 1):  # (the stags, in the flat way of these stones)
        T = lambda P: np.asarray(P, float) * [-s * .25, .27] + [m + s * .245, y0 + .06]; poe('claro', [T(cur(np.array([(-.42, .42), (-.30, .52), (.10, .48), (.30, .60), (.42, .82), (.58, .80), (.56, .72), (.46, .68), (.38, .46), (.26, .32), (-.16, .32), (-.36, .28)]), 6, True))] + [fita(T([(a, .38), (a + e, .18), (a + e * .4, .0)]), .018) for a, e in ((-.34, .06), (-.24, -.04), (.20, .06), (.28, -.03))] + [fita(T([(.42, .82), (.30, 1.0), (.40, 1.18)]), .012), fita(T([(.45, .82), (.52, 1.0), (.44, 1.16)]), .012), fita(T([(.33, .96), (.20, 1.02)]), .010), fita(T([(.50, .95), (.62, 1.04)]), .010)], .014, .008)
    for t, q in cavalo_(m - .03, .315, .34, False): poe(t, [q])
    v = np.clip(ruido(F.ny, F.nx, .13 * F.px, 71, 5, False) * 1.8 - .5, 0, .8); F.pinta(v, '#a3a58a', .55, .9); v = np.clip(ruido(F.ny, F.nx, .06 * F.px, 73, 5, False) * 2 - .9, 0, .8) * np.clip(1.2 - Y / .8, 0, 1); F.pinta(v, '#4d5a35', .7, .95); F.gasta(k_po=.5, k_qu=.35, r=.012); fu = F.fundos(.014); F.c *= (1 - .45 * fu)[..., None]
    A_ = recorte(F, M, uvde('pedra'), .120, .120, .016, 2600, .012, False, .06); return dict(mapa=mapas(F, .012), modelos={'pedra-arvore': [A_, longe(A_, 420)]})


FAZ = dict(portal=portal, pedra=pedra, empena=empena, janela=janela, vane=vane, arco=arco)
def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ if os.path.exists(os.path.join(DIR, k + '.pkl'))}
    P.tex('templo', *leves(*nf.cola(d, LUG, W, H, [.25, .15, .09])), heroi=True, q=dict(a=60, n=32, o=22), leve=True)
    for k in d:
        for n, l in d[k]['modelos'].items(): P.modelo(n, 'templo', l)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); leva = '--grava' in sys.argv or '--pesa' in sys.argv
    for nome in args or ([] if leva else list(FAZ)):
        t = time.time(); d = FAZ[nome](); pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb')); print('%s: %.0f s' % (nome, time.time() - t), {k: [len(l[3]) for l in v] for k, v in d['modelos'].items()}, flush=True); ver(d['mapa'], os.path.join(DIR, nome + '.png'))
    if leva: P = Pacote('nordico'); monta(P); P.grava(sufixo='-5', pasta=None if '--grava' in sys.argv else DIR)
