# nordico_corte_plano: the painter's hand in the northern palace that is lived in — the tapestry of the feast in two lengths (the guests who land
# and the hall at table; the day after: the dance, the board, the bride's wagon, the whale), the great tree carved and painted, the planed pine
# of the private rooms and the checked cloth of the covers. Everything is of the north's own matter: wool in madder, woad and weld, pine, oak,
# earth paint. The figures of the tapestry are drawn by their contour, limb by limb, as a weaver's cartoon: never the game's bodies.
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/nordico_corte_plano.py [name…] [--pesa | --grava]     (→ js/nobre-nordico-corte-2.js)
#   RAPIDO=.5: every picture at half its pixels, for a look.
import os, sys
import numpy as np, skia
from math import pi, sin, cos, atan2, hypot, acos
from scipy import ndimage as nd
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import motivos as mo
from relevo import Folha, hexa, lin, srgb, ruido, borra, suave
from oficina import Oficina
from entrelaco import Trama
from cores import NORDICO as C
import nordico_plano as np_
from nordico_plano import LA, madeira, tinge, risca, px_, pranchas

of = Oficina('nordico', pedra=C['pedra'], fundo=C['vermelho'], ouro='#e0b45e', aspero=.36, volta=6.4, grupo='corte')
LINHA = '#2a1c18'
LA2 = dict(LA, vermelho='#a5382a', vinho='#6f2a22', campo='#99382a', sala='#dcc48e', creme='#ead9b4', azul='#2f527c', noite='#26374f', claro='#7f9db4', amarelo='#d6a13a', verde='#4f7048', limo='#94a35c', rosa='#c97a58', marrom='#6b452b', mel='#b47c44', preto=LINHA, pele='#e6bd94', cinza='#9a948a', ferro='#b9bab4', palha='#e8cd8c', osso='#efe4c8')
cor_ = lambda c: LA2.get(c, c)
def tom(c, k): q = lin(hexa(cor_(c))) * k; return '#%02x%02x%02x' % tuple(int(np.clip(v, 0, 1) * 255 + .5) for v in srgb(np.clip(q, 0, 1)))   # (the same dye, stronger or thinner)
cv = lambda p, n=7, f=False: mo.curva(np.asarray(p, float), n, f)
A2 = lambda *p: np.array(p, float)


# ------------------------------ the cartoon ------------------------------
class Pano:
    """The weaver's cartoon: flat fields of dyed wool, each with its dark thread round it. Drawn once as a list of strokes (it runs on in x), and
    only then turned into cloth. It answers to the names the first tapestry's hand uses (via, fio, disco, F.pinta, F.mascara), so that a ship or a fir is the same hand's."""
    def __init__(s, comp, alt, seed):
        s.w, s.h, s.rng, s.seed = comp, alt, np.random.default_rng(seed), seed; s.rec = skia.PictureRecorder(); s.c = s.rec.beginRecording(skia.Rect.MakeLTRB(-1000 * comp, -1000, 2000 * comp, 2000)); s.c.scale(1000, 1000); s.F = s; s.px = s.py = 640; s.ny = int(alt * 640); s.nx = int(comp * 640)
    def tinta(s, cor): p = skia.Paint(AntiAlias=True); a = hexa(cor_(cor)); p.setColor(skia.Color(*(int(v * 255 + .5) for v in a))); return p
    def mascara(s, f): return f
    def faixa(s, y0, y1): return lambda c, p: mo.ret(c, p, -.002, y0, s.w, y1)
    def pinta(s, f, cor, k=1.): p = s.tinta(cor); p.setAlphaf(k); f(s.c, p); return s
    def via(s, pts, cor, linha='preto', w_=.0058, fecha=True):
        q = mo.via(np.asarray(pts, float), fecha)
        if cor: s.c.drawPath(q, s.tinta(cor))
        if linha: s.c.drawPath(q, mo.traca(s.tinta(linha), w_, 0, 0))
    def fio(s, pts, larg, cor, linha=None, w_=.0045):
        if linha: s.c.drawPath(mo.fita(np.asarray(pts, float), np.asarray(larg, float) + w_ * 2), s.tinta(linha))
        s.c.drawPath(mo.fita(np.asarray(pts, float), larg), s.tinta(cor))
    def disco(s, x, y, r, cor, linha='preto', w_=.0045):
        if linha: mo.disco(s.c, s.tinta(linha), x, y, r + w_)
        mo.disco(s.c, s.tinta(cor), x, y, r)
    def largo(s, pts, larg, cor, linha='preto', w_=.0034):
        """A band across something: its ends are cut square."""
        q = np.asarray(pts, float); s.c.drawPath(mo.fita(q, np.asarray(larg, float) + w_ * 2, (0, 0)), s.tinta(linha)) if linha else None; s.c.drawPath(mo.fita(q, larg, (0, 0)), s.tinta(cor))
    def dentro(s, pts):
        """What is drawn next stays inside this shape (until solta)."""
        s.c.save(); s.c.clipPath(mo.via(np.asarray(pts, float), True), True)
    def solta(s): s.c.restore()


def escudo(T, x, y, r, a, b, tipo=0, ang=0.):
    """A round shield of painted boards: ten wedges, whirling arms, a ring; iron boss, stitched rim."""
    T.disco(x, y, r, a)
    if tipo == 0: T.pinta(lambda c, p: [c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), float(np.degrees(ang)) + 72 * k, 36, True, p) for k in range(5)], b)
    elif tipo == 1: [T.fio(mo.bez((x + r * .2 * cos(g), y + r * .2 * sin(g)), (x + r * .6 * cos(g), y + r * .6 * sin(g)), (x + r * .8 * cos(g + .5), y + r * .8 * sin(g + .5)), (x + r * .93 * cos(g + .9), y + r * .93 * sin(g + .9)), 10), [r * .12, r * .26, r * .3], b) for g in np.arange(5) * 2 * pi / 5 + ang]
    else: T.pinta(lambda c, p: c.drawCircle(x, y, r * .66, mo.traca(p, r * .2)), b)
    T.pinta(lambda c, p: c.drawCircle(x, y, r * .97, mo.traca(p, .0055)), 'preto'); T.disco(x, y, r * .24, 'ferro', 'preto', .003)
np_.escudo = escudo        # (the ship of the first tapestry hangs these at her side)


CAB = dict(louro=('#d3a13f', '#94641f', '#ecca78'), ruivo=('#b2592c', '#74331a', '#d98a52'), castanho=('#7a4e2c', '#472a17', '#a4734a'), grisalho=('#cfc8b8', '#8f897c', '#ece7da'), preto=('#3c2f2a', '#1f1715', '#66544a'))


def cabeca(T, o, g, k, vira, cab='louro', barba=0., corte='longo', fita=None, veu=None, elmo=False, boca=0, gorro=None):
    """A head in profile, k tall from chin to crown, o: the root of the neck, g: how far it nods (up +). The face is a line; the hair a field with its locks."""
    s = -1 if vira else 1; a, b, cl = CAB[cab]; P = lambda p: mo.poe(np.asarray(p, float) - [-.06, -.10], 0, 0, g, k) * [s, 1] + o; w = .0042
    if corte == 'tranca' and not veu:   # (one long braid down the back, behind the shoulder)
        q = cv([(-.34, .30), (-.50, -.05), (-.56, -.55), (-.50, -1.05), (-.54, -1.45)], 12); T.fio(P(q), np.array([.20, .20, .17, .13, .05]) * k, a, 'preto', w)
        for i in range(3, len(q) - 6, 5): d = q[i + 3] - q[i]; T.fio(P([q[i] + [-.09, .02], q[i + 2] + [.0, -.03], q[i] + [.09, .02]]), .030 * k, b)
        T.fio(P(q[-9:-6]), .16 * k, 'vermelho', 'preto', .003)
    T.fio(P([(-.05, .25), (-.08, -.12), (-.10, -.32)]), np.array([.36, .34, .44]) * k, 'pele', 'preto', w)
    rosto = np.vstack([cv([(.22, .92), (.33, .80), (.385, .66), (.375, .565), (.43, .47), (.535, .385), (.50, .345), (.405, .335), (.445, .285), (.375, .255), (.425, .205), (.375, .145), (.395, .06), (.30, -.01), (.10, .04), (-.10, .18)], 5), [(-.25, .55), (-.1, .9)]])
    T.via(P(rosto), 'pele', w_=.0046); T.dentro(P(rosto)); T.disco(*P([(.20, .335)])[0], .075 * k, '#d99a78', None); T.solta()
    if boca: T.via(P([(.38, .30), (.30, .262), (.385, .225)]), '#7a2f26', None)
    else: T.fio(P([(.40, .262), (.27, .250)]), .030 * k, '#8c4a38')
    T.via(P(cv([(.175, .545), (.25, .600), (.345, .545), (.25, .500)], 4, True)), 'osso', 'preto', .0026); T.disco(*P([(.275, .548)])[0], .043 * k, 'preto', None); T.fio(P(cv([(.13, .640), (.24, .700), (.37, .655)], 4)), .040 * k, b)
    if barba:
        m = .22 * barba; q = np.vstack([cv([(-.10, .44), (-.10, .20), (.00, -.02), (.14, -.16 - m * .5), (.30, -.20 - m), (.42, -.08 - m * .4), (.435, .08), (.415, .185)], 5), cv([(.36, .185), (.33, .245), (.40, .325), (.26, .325), (.10, .29), (.0, .44)], 4)]); T.via(P(q), a, w_=w)
        T.dentro(P(q)); [T.fio(P(cv([(-.02 + .1 * i, .34 - .05 * i), (.04 + .09 * i, .05), (.16 + .07 * i, -.42)], 6)), .028 * k, b if i % 2 else cl) for i in range(5)]; T.solta(); T.fio(P(cv([(.42, .325), (.30, .300), (.20, .215)], 4)), [.05 * k, .06 * k, .02 * k], b)
    if veu:     # (a cloth over the hair, knotted at the nape: it falls on the back)
        q = np.vstack([cv([(.27, .86), (.12, 1.05), (-.20, 1.05), (-.46, .82), (-.52, .45), (-.56, .0), (-.72, -.42), (-.60, -.60)], 7), cv([(-.34, -.42), (-.16, -.10), (-.10, .28), (-.02, .55), (.12, .72), (.27, .76)], 6)]); T.via(P(q), veu, w_=.005); T.dentro(P(q)); [T.fio(P(cv([(-.05 - .12 * i, .92 - .06 * i), (-.28 - .08 * i, .40), (-.44 - .10 * i, -.55)], 7)), .030 * k, tom(veu, .62)) for i in range(4)]; T.fio(P(cv([(.27, .80), (.10, .765), (-.05, .58), (-.13, .28)], 5)), .06 * k, 'vermelho'); T.solta(); return
    if corte == 'calvo': cima = [(.10, .66), (-.12, .80), (-.36, .74)]
    elif corte == 'coque': T.via(P(cv([(-.36, .50), (-.54, .66), (-.70, .56), (-.68, .36), (-.50, .28), (-.36, .36)], 5, True)), a, w_=w); T.fio(P(cv([(-.62, .58), (-.50, .46), (-.60, .36)], 5)), .03 * k, b); cima = None
    else: cima = None
    baixo = {'longo': [(-.50, .55), (-.50, .18), (-.52, -.12), (-.42, -.22)], 'curto': [(-.46, .55), (-.40, .26), (-.32, .10), (-.26, .10)], 'calvo': [(-.48, .52), (-.46, .15), (-.44, -.08), (-.36, -.12)]}.get(corte, [(-.47, .58), (-.42, .34), (-.34, .22), (-.28, .22)])
    q = np.vstack([cv((cima or [(.315, .80), (.20, 1.0), (-.06, 1.06), (-.32, .97)]) + baixo, 6), cv([(-.20, -.10) if corte == 'longo' else (-.18, .14), (-.13, .30), (-.10, .52), (.06, .70), (.24, .78)] if not cima else [(-.24, -.05), (-.14, .30), (-.10, .52), (.06, .64)], 5)]); T.via(P(q), a, w_=w)
    T.dentro(P(q)); [T.fio(P(cv([(.24 - .13 * i, 1.02 - .02 * i), (-.10 - .09 * i, .78 - .06 * i), (-.22 - .07 * i, .30), (-.24 - .08 * i, -.25)], 7)), (.030 if i % 2 else .040) * k, b if i % 2 else cl) for i in range(5)]; T.solta()
    if corte != 'longo' or barba: T.via(P(cv([(-.09, .50), (-.03, .54), (.02, .47), (-.02, .36), (-.08, .34)], 4, True)), 'pele', w_=.003)
    if fita: T.fio(P(cv([(.335, .80), (.05, .84), (-.25, .78), (-.49, .60)], 5)), .075 * k, fita, 'preto', .0028)
    if gorro: q = np.vstack([cv([(.36, .74), (.28, .98), (.02, 1.22), (-.18, 1.26), (-.40, 1.02), (-.52, .66)], 6), cv([(-.52, .62), (-.10, .74), (.36, .70)], 5)]); T.via(P(q), gorro); T.fio(P(cv([(.38, .72), (-.08, .77), (-.53, .64)], 6)), .11 * k, 'osso', 'preto', .0034)
    if elmo: q = np.vstack([cv([(.40, .72), (.33, .98), (.04, 1.30), (-.30, 1.02), (-.50, .66)], 6), [(-.05, .70)]]); T.via(P(q), 'ferro'); T.fio(P(cv([(.42, .72), (-.05, .75), (-.51, .65)], 6)), .085 * k, 'amarelo', 'preto', .003); T.fio(P([(.40, .72), (.47, .47)]), .07 * k, 'amarelo', 'preto', .003); T.fio(P([(.04, 1.29), (.05, .78)]), .05 * k, 'amarelo')


def _ik(a, b, l0, l1, lado):
    d = b - a; r = min(max(hypot(*d), abs(l0 - l1) + 1e-4), (l0 + l1) * .999); u = d / max(hypot(*d), 1e-6); x = (r * r + l0 * l0 - l1 * l1) / (2 * r); h = max(l0 * l0 - x * x, 0) ** .5; return a + u * x + np.array([-u[1], u[0]]) * h * lado, a + u * r


def pessoa(T, x, y, e, vira=False, cor='azul', barra='amarelo', roupa='tunica', calca='marrom', capa=None, manga=None, pes=((.13, 0), (-.13, 0)), mao=((.26, .62), (.20, .60)), cotov=(-1, -1), inclina=0., nod=0., quadril=(0, .50), senta=False, meio=False, faz=None, antes=None, cinto='preto', avental=None, vento=0., k=1.10, joelhos=(1, 1), dedos=(0., 0.), so_braco=False, **cab):
    """One of them, drawn by the contour: e — how tall; everything else in heights, +x where they look. mao: (near, far) where the hands go; pes: (near, far) where the feet stand;
    meio: only from the belt up (they sit behind a table); faz(P): what is in the near hand, drawn before it; antes(P): what is behind them."""
    s = -1 if vira else 1; P = lambda p: np.asarray(p, float) * [s * e, e] + [x, y]; hp = A2(*quadril); ca, sa = cos(-inclina), sin(-inclina); R = lambda p: (np.asarray(p, float) - [0, .50]) @ np.array([[ca, sa], [-sa, ca]]) + hp; m2 = manga or cor; esc, luz = tom(cor, .55), tom(cor, 1.45); lar = lambda *v: np.array(v) * e
    omb = R([(.015, .775), (.005, .775)]); L0, L1 = .165, .165
    def braco(i):
        o = omb[i]; c, h = _ik(o, A2(*mao[i]), L0, L1, cotov[i]); q = cv([o, o * .45 + c * .55 + (c - (o + h) / 2) * .10, c, c * .45 + h * .55, h], 5); d = (h - c) / max(hypot(*(h - c)), 1e-6); n = np.array([-d[1], d[0]]); g = dedos[i]; dd = d * cos(g) + n * sin(g); f = 1 if i == 0 else .82
        T.fio(P([h - d * .01, h + dd * .032, h + dd * .058]), lar(.034, .042, .026), tom('pele', f), 'preto', .0036); T.fio(P([h + dd * .010, h + dd * .032 + np.array([-dd[1], dd[0]]) * .030]), lar(.018, .013), tom('pele', f), 'preto', .003)
        T.fio(P(q), lar(.092, .086, .074, .062, .050), tom(m2, f), 'preto', .0048); T.fio(P(q[2:-3] - [0, .018]), lar(.010, .022, .008), tom(m2, .55 * f)); T.largo(P([h - d * .034, h - d * .004]), lar(.060, .058), barra); return q
    def perna(i):
        f = A2(*pes[i]); a = hp + [.012 if i == 0 else -.008, -.02]; kn, an = _ik(a, f + [-.015, .045], .235, .235, joelhos[i]); fz = 1 if i == 0 else .72; q = cv([a, (a + kn) / 2 + [.012, 0], kn, (kn + an) / 2 - [.012, 0], an], 5); T.fio(P(q), lar(.105, .098, .078, .070, .044), tom(calca, fz), 'preto', .0048)
        [T.fio(P([kn + (an - kn) * t + [-.034, .010], kn + (an - kn) * t + [.034, -.008]]), .010 * e, tom(calca, fz * .5)) for t in (.30, .45, .60, .75)]     # (the bands wound round the shin)
        T.via(P(np.vstack([cv([f + p_ for p_ in np.array([(-.040, .0), (-.046, .040), (-.032, .080), (.012, .074), (.042, .042), (.080, .024), (.088, .002)])], 4)])), tom('#5a3622', fz), w_=.0048)
    if so_braco: braco(0); return     # (a hand again, over what it holds)
    if capa and not meio:
        v = vento; q = np.vstack([cv([R((.055, .800)), R((-.03, .845)), R((-.115, .77)), hp + [-.165 - v * .3, .02], hp + [-.225 - v * .8, -.27], hp + [-.255 - v, -.345]], 7), cv([hp + [-.16 - v * .7, -.375], hp + [-.06, -.36], hp + [.03, -.33], hp + [.035, .05], R((.075, .70))], 7)]); T.via(P(q), capa); T.dentro(P(q)); [T.fio(P(cv([R((-.06 + .03 * i, .80)), hp + [-.13 + .05 * i - v * .4, -.05], hp + [-.21 + .07 * i - v * .8, -.40]], 7)), lar(.006, .018, .024), tom(capa, .55)) for i in range(4)]; T.fio(P(cv([hp + [-.27 - v, -.330], hp + [-.15 - v * .7, -.362], hp + [.05, -.325]], 7)), .026 * e, barra); T.solta()
    if antes: antes(P)
    braco(1)
    if roupa == 'vestido' and not (meio or senta): [T.via(P(cv([A2(*f) + p_ for p_ in np.array([(-.05, .0), (-.05, .05), (.02, .065), (.06, .040), (.098, .022), (.102, .002)])], 4)), tom('#5a3622', z)) for f, z in ((pes[1], .7), (pes[0], 1))]
    elif not meio: perna(1); perna(0)
    cos_ = R([(-.040, .842), (-.092, .800), (-.098, .700), (-.072, .580)]); fr = R([(.076, .575), (.094, .690), (.070, .790), (.030, .838)])
    if meio: baixo = np.array([hp + [-.10, -.04], hp + [.10, -.04]])
    elif senta: j = _ik(hp + [.012, -.02], A2(*pes[0]) + [-.015, .045], .235, .235, joelhos[0])[0]; cai = -.30 if roupa == 'vestido' else -.075; baixo = np.vstack([cv([hp + [-.095, .0], hp + [-.105, -.075], hp + [.02, -.095], j + [-.075, cai - .01], j + [.025, cai], j + [.052, -.01], j + [.02, .050], hp + [.09, .062]], 6)])
    elif roupa == 'vestido': f0, f1 = max(p[0] for p in pes), min(p[0] for p in pes); v = vento; baixo = np.vstack([cv([hp + [-.108, -.05], hp + [-.135 - v * .3, -.25], (f1 - .125 - v, .040)], 7), cv([(f1 - .04 - v * .5, .016), ((f0 + f1) / 2, .030), (f0 + .062, .018)], 5), cv([(f0 + .096, .034), hp + [.118, -.22], hp + [.094, -.04]], 6)])
    else: f0, f1 = max(p[0] for p in pes), min(p[0] for p in pes); ab = (f0 - f1) * .22; v = vento; baixo = np.vstack([cv([hp + [-.10, -.04], hp + [-.135 - v * .3, -.13], hp + [-.125 - ab - v, -.215]], 5), cv([hp + [-.05 - v * .5, -.232], hp + [.04, -.222], hp + [.105 + ab, -.228]], 5), cv([hp + [.115 + ab * .8, -.20], hp + [.098, -.05]], 4)])
    corpo = np.vstack([cv(cos_, 5), baixo, cv(fr, 5)]); T.via(P(corpo), cor, w_=.0056); T.dentro(P(corpo))
    T.via(P([R((-.13, .86)), hp + [-.17, 0], hp + [-.20, -.5], hp + [-.075, -.5], hp + [-.045, 0], R((-.045, .72))]), esc, None)          # (its back in the shade)
    T.fio(P(cv([R((.045, .77)), R((.052, .68)), R((.036, .60))], 5)), lar(.012, .030, .008), luz)
    if not meio:
        if senta: [T.fio(P(cv([hp + [.05 + .02 * i, .05 - .03 * i], j * .6 + hp * .4 + [0, .015 - .03 * i], j + [.03, -.02 - .05 * i]], 5)), lar(.004, .013, .006), esc) for i in range(3)]; [T.fio(P([j + [-.03 + .03 * i, -.03], j + [-.05 + .035 * i, cai]]), lar(.006, .016), esc) for i in range(3) if roupa == 'vestido']; cb = [j + [-.10, cai - .004], j + [-.02, cai + .006], j + [.05, cai + .010]]
        else:
            z0, z1 = baixo[:, 1].min(), hp[1] - .05; xb = [baixo[baixo[:, 1] < z0 + .03][:, 0].min(), baixo[baixo[:, 1] < z0 + .03][:, 0].max()]
            for i, t in enumerate((.30, .50, .70, .88)): T.fio(P(cv([hp + [-.05 + .10 * t, -.01], (hp[0] - .06 + .13 * t + (xb[0] + (xb[1] - xb[0]) * t - hp[0]) * .4, z0 * .45 + z1 * .55), (xb[0] + (xb[1] - xb[0]) * t, z0)], 6)), lar(.004, .016, .024), esc if i % 2 == 0 else luz)
            cb = [(xb[0] - .02, z0 + .040), ((xb[0] + xb[1]) / 2, z0 + .026), (xb[1] + .02, z0 + .036)]
        T.fio(P(cv(cb, 6)), .042 * e, 'preto'); T.fio(P(cv(cb, 6)), .030 * e, barra)
        q = cv(cb, 9); [T.disco(*P([q[i]])[0], .0072 * e, cor, None) for i in range(1, len(q), 2)]
    T.solta()
    if avental:   # (the woman's apron on its two straps, a brooch on each)
        zb = baixo[:, 1].min() + .07; q = P(np.vstack([[R((-.02, .735)), R((.088, .725))], cv([hp + [.10, -.02], hp + [.125, -.22], (hp[0] + .115 + max(p[0] for p in pes) * .4, zb)], 5), [(hp[0] - .02, zb - .01)], [hp + [-.03, -.05]]])); T.dentro(P(corpo)); T.via(q, avental, w_=.0046); T.largo(P(cv([(hp[0] - .018, zb + .016), (hp[0] + .20, zb + .026)], 4)), .024 * e, barra); T.fio(P(cv([hp + [.03, .02], hp + [.035, -.2], (hp[0] + .05, zb)], 5)), lar(.004, .016, .016), tom(avental, .6)); T.solta(); [T.fio(P([R((a, .735)), R((b, .81))]), .016 * e, avental, 'preto', .003) for a, b in ((-.01, -.02), (.076, .045))]; [T.disco(*P([R((a, .735))])[0], .017 * e, 'amarelo', 'preto', .003) for a in (.000, .076)]; T.fio(P(cv([R((.0, .725)), R((.04, .69)), R((.076, .725))], 4)), .010 * e, 'vermelho')
    if cinto and not meio: T.fio(P(cv([hp + [-.088, .055], hp + [.0, .044], hp + [.090, .055]], 5)), .024 * e, cinto, 'preto', .002); T.disco(*P([hp + [.055, .047]])[0], .014 * e, 'amarelo', 'preto', .003)
    T.fio(P(cv([R((-.050, .832)), R((-.010, .806)), R((.040, .826))], 5)), .026 * e, barra, 'preto', .0032)
    cabeca(T, P([R((-.004, .845))])[0], nod - inclina * .4, .148 * k * e, vira, **cab)
    if capa: q = np.vstack([cv([R((.075, .795)), R((-.02, .852)), R((-.120, .775)), R((-.130, .62))], 6), cv([R((-.075, .60)), R((-.035, .72)), R((.035, .765))], 6)]); T.via(P(q), capa, w_=.005); T.dentro(P(q)); T.fio(P(cv([R((.04, .81)), R((-.07, .76)), R((-.10, .60))], 6)), lar(.010, .02, .02), tom(capa, .55)); T.solta(); T.disco(*P([R((.052, .782))])[0], .020 * e, 'amarelo', 'preto', .0034)
    if faz: faz(P)
    braco(0)


# ------------------------------ what stands about them ------------------------------
CHAO, COMP, ALTURA = .128, 6.4, .8


def casco(T, x, y, L_, vira=False, cores=('amarelo', 'mel', 'marrom', 'mel', 'marrom'), escudos=(), cab='mel', dentro=None):
    """A hull out of the water: the clinker strakes with their rivets, the stem up into a beast's neck, the stern into a curl; her mast lies along her on two forks."""
    s = -1 if vira else 1; P = lambda p: np.asarray(p, float) * [s * L_, L_] + [x, y]; borda = lambda u: .19 + .20 * abs(u) ** 3.2; fundo = lambda u: .0 + .235 * abs(u) ** 2.9; us = np.linspace(-.92, .92, 50)
    T.fio(P([(-.60, .345), (.62, .375)]), .022 * L_ + .003, 'mel', 'preto'); [T.fio(P([(u, .20), (u, .315), (u - .025, .37)]), .016 * L_, 'marrom', 'preto') or T.fio(P([(u, .315), (u + .025, .37)]), .014 * L_, 'marrom', 'preto') for u in (-.42, .44)]
    v = P(np.vstack([cv([(-.44, .372), (-.20, .425), (.10, .432), (.40, .398)], 7), cv([(.40, .372), (.05, .352), (-.44, .345)], 7)])); T.via(v, 'creme'); T.dentro(v); [T.fio(P([(-.40 + .10 * i, .33), (-.33 + .10 * i, .46)]), .032 * L_, 'vermelho') for i in range(9)]; T.solta(); [T.fio(P(cv([(u - .012, .345), (u + .012, .385), (u + .004, .435)], 4)), .010 * L_, 'preto') for u in (-.30, -.06, .20)]       # (the sail, rolled on its yard)
    if dentro: dentro(P)
    pro = cv([(.84, .27), (.93, .36), (.99, .48), (1.0, .60), (.97, .70)], 12); pop = cv([(-.84, .27), (-.94, .37), (-.99, .50), (-.965, .60), (-.90, .645), (-.845, .60), (-.865, .55), (-.90, .56)], 9); T.fio(P(pro), np.linspace(.085, .045, len(pro)) * L_, cab, 'preto'); T.fio(P(pop), np.linspace(.080, .024, len(pop)) * L_, cab, 'preto')
    for q in range(5): f0, f1 = q / 5, (q + 1) / 5; T.via(P([(u, borda(u) + (fundo(u) - borda(u)) * f0) for u in us] + [(u, borda(u) + (fundo(u) - borda(u)) * f1) for u in us[::-1]]), cores[q], w_=.0046); [T.disco(*P([(u, borda(u) + (fundo(u) - borda(u)) * (f0 + .10))])[0], .0026, 'preto', None) for u in np.linspace(-.78, .78, 14)]
    T.fio(P([(u, borda(u) + .006) for u in us]), .022 * L_, 'vermelho', 'preto')
    for i, (u, a, b, t) in enumerate(escudos): c = P([(u, borda(u) - .02)])[0]; escudo(T, *c, .085 * L_, a, b, t, i * .7)
    q0 = P([(.968, .695)])[0]; np_.bicho(T, *q0, (pi - .72 if vira else .72), .190 * L_, vira, cab)


def corno(T, m, e, vira, k=1., ergue=.5):
    """A drinking horn in a hand: two bands of metal on it."""
    s = -1 if vira else 1; q = mo.poe(cv([(-.150, -.030), (-.085, -.072), (.0, -.052), (.050, .008), (.070, .080)], 6), 0, 0, ergue - .5, k * e) * [s, 1] + m; w = np.interp(np.linspace(0, 1, len(q)), [0, .5, .9, 1], [.004, .034, .062, .074]) * e * k; T.fio(q, w, 'osso', 'preto', .0036); T.largo(q[-6:], w[-6:], 'osso', None); T.largo(q[-4:], w[-4:], 'amarelo', 'preto', .0026); T.largo(q[10:13], w[10:13], 'amarelo', 'preto', .0022); d = q[-1] - q[-3]; d /= hypot(*d); n = np.array([-d[1], d[0]]); T.via(q[-1] + (np.stack([np.cos(np.arange(16) * pi / 8), np.sin(np.arange(16) * pi / 8) * .26], 1) @ np.array([n, d])) * w[-1] * .56, '#f3e6c2', 'preto', .0030)


def cao(T, x, y, k, vira=False, jeito='deitado', cor='cinza'):
    """A lean hound: lying with its nose on its paws, gnawing, or sitting with its head up."""
    s = -1 if vira else 1; P = lambda p: np.asarray(p, float) * [s * k, k] + [x, y]; esc = tom(cor, .55); w = .0046
    if jeito == 'deitado':
        T.fio(P(cv([(-.88, .10), (-1.10, .06), (-1.30, .14), (-1.36, .28)], 7)), np.array([.10, .08, .04]) * k, cor, 'preto', w); T.fio(P([(.30, .10), (.78, .05), (.98, .05)]), np.array([.17, .11, .10]) * k, esc, 'preto', w)
        T.via(P(np.vstack([cv([(-.92, .04), (-.98, .28), (-.74, .50), (-.30, .46), (.10, .52), (.36, .58), (.52, .62)], 6), cv([(.60, .34), (.50, .14), (.30, .04), (-.30, .02), (-.92, .02)], 6)])), cor, w_=w); T.via(P(cv([(-.94, .04), (-.92, .30), (-.66, .40), (-.44, .22), (-.40, .06), (-.22, .05), (-.22, .0), (-.90, .0)], 5, True)), cor, w_=w); [T.fio(P(cv([(-.10 + .12 * i, .42), (-.05 + .12 * i, .26), (-.10 + .12 * i, .12)], 5)), .022 * k, esc) for i in range(3)]; o, g = (.54, .46), -.18
        T.fio(P([(.34, .20), (.80, .05), (1.02, .05)]), np.array([.19, .12, .11]) * k, cor, 'preto', w)
    else:
        T.fio(P(cv([(-.42, .06), (-.66, .03), (-.86, .10), (-.92, .26)], 7)), np.array([.10, .08, .04]) * k, cor, 'preto', w); T.fio(P([(.22, .62), (.30, .30), (.27, .05), (.38, .03)]), np.array([.18, .11, .09, .09]) * k, esc, 'preto', w)
        T.via(P(np.vstack([cv([(-.40, .02), (-.52, .22), (-.36, .46), (-.12, .78), (.02, 1.06), (.08, 1.20)], 6), cv([(.34, 1.02), (.34, .80), (.26, .56), (.10, .36), (.10, .12), (.18, .0)], 6)])), cor, w_=w); T.via(P(cv([(-.42, .0), (-.46, .24), (-.20, .40), (.02, .26), (.0, .08), (.16, .06), (.18, .0)], 5, True)), cor, w_=w); T.fio(P([(.10, .66), (.17, .32), (.15, .05), (.27, .03)]), np.array([.20, .12, .10, .10]) * k, cor, 'preto', w); o, g = (.16, 1.10), .10
    H = lambda p: P(mo.poe(np.asarray(p, float), *o, g, .56)); T.via(H(np.vstack([cv([(-.30, .16), (-.12, .36), (.14, .40), (.34, .28), (.66, .20), (.96, .14), (1.02, .02), (.90, -.04)], 5), cv([(.60, -.10), (.30, -.14), (.06, -.26), (-.26, -.20)], 5)])), cor, w_=w); T.via(H(cv([(-.10, .34), (-.36, .30), (-.52, .02), (-.36, -.12), (-.12, .06), (.04, .26)], 5, True)), esc, w_=w); T.disco(*H([(.36, .17)])[0], .032 * k, 'preto', None); T.disco(*H([(.98, .08)])[0], .040 * k, 'preto', None); T.fio(H([(.92, -.02), (.58, -.01)]), .022 * k, 'preto'); T.fio(H(cv([(-.30, .20), (-.20, .0), (-.24, -.20)], 5)), .10 * k, 'vermelho', 'preto', .003)
    if jeito == 'deitado': T.fio(P([(.86, .16), (1.20, .12)]), .05 * k, 'osso', 'preto', .003); [T.disco(*P([q])[0], .040 * k, 'osso', 'preto', .003) for q in ((.84, .20), (.85, .12), (1.21, .16), (1.22, .08))]


def salao(T, x0, x1):
    """The hall cut open: its bowed roof of shingles with a beast at each end of the ridge, the carved posts, the light within — a field of weld yellow, the wall-boards faint in it."""
    xm, l = (x0 + x1) / 2, (x1 - x0) / 2; forro = lambda x: .510 + .078 * (1 - ((x - xm) / l) ** 2); cume = lambda x: .612 + .066 * (1 - ((x - xm) / l) ** 2); xs = np.linspace(x0, x1, 60); y0 = CHAO - .026
    T.via(np.vstack([[(x0, y0)], np.stack([xs, forro(xs)], 1), [(x1, y0)]]), 'sala', None); [T.fio([(x, CHAO), (x, forro(x))], .0032, '#c3a56c') for x in np.arange(x0 + .12, x1, .118)]; T.via([(x0, y0), (x0, CHAO), (x1, CHAO), (x1, y0)], 'marrom', None); T.fio([(x0, CHAO), (x1, CHAO)], .005, 'preto')
    ts = np.linspace(x0 - .10, x1 + .10, 70); te = np.vstack([np.stack([ts, cume(ts)], 1), np.stack([ts[::-1], forro(ts[::-1]) - .006], 1)]); T.via(te, 'azul'); T.dentro(te); u = .066
    for j in range(4):
        for i in range(int((x1 - x0 + .3) / u) + 2): x = x0 - .15 + (i + .5 * (j % 2)) * u; y = forro(x) + .070 - j * .025; T.via(np.vstack([[(x - u * .5, y + .034)], cv([(x - u * .47, y + .008), (x - u * .25, y - .010), (x + u * .25, y - .010), (x + u * .47, y + .008)], 4), [(x + u * .5, y + .034)]]), ('azul', 'claro', '#3d638c', 'azul', '#567796')[(i * 3 + j * 2) % 5], w_=.0032)
    T.solta(); T.fio(np.stack([ts, cume(ts)], 1), .022, 'amarelo', 'preto'); T.fio(np.stack([ts[3:-3], forro(ts[3:-3]) - .008], 1), .018, 'mel', 'preto')
    for s, x in ((1, x1 + .10), (-1, x0 - .10)): np_.bicho(T, x, cume(x) + .002, (.55 if s > 0 else pi - .55), .088, s < 0, 'amarelo')
    for x in (x0, x1): poste(T, x, CHAO, forro(x) - .012, .048)
    return forro


def poste(T, x, y0, y1, w_, cor='vermelho', cabeca_=0):
    """A carved post: a foot, a head, a cord of two strands climbing it."""
    T.via([(x - w_ / 2, y0), (x - w_ / 2, y1), (x + w_ / 2, y1), (x + w_ / 2, y0)], cor); n = int(round((y1 - y0) / .052)); t = np.linspace(0, 1, n * 10); T.dentro([(x - w_ / 2, y0), (x - w_ / 2, y1), (x + w_ / 2, y1), (x + w_ / 2, y0)])
    for f, c in ((0, 'amarelo'), (pi, 'osso')): T.fio(np.stack([x + sin(1) * 0 + w_ * .27 * np.sin(t * n * pi + f), y0 + (y1 - y0) * t], 1), w_ * .20, c, 'preto', .0028)
    T.solta(); [T.via([(x - w_ * .72, a), (x - w_ * .72, b), (x + w_ * .72, b), (x + w_ * .72, a)], 'amarelo') for a, b in ((y0, y0 + .022), (y1 - .020, y1))]
    if cabeca_: np_.bicho(T, x, y1 + .006, (.75 if cabeca_ > 0 else pi - .75), .078, cabeca_ < 0, 'amarelo')


def mesa(T, x0, x1, topo):
    """The long table on its trestles, a cloth on it with a woven edge; what is eaten on it is as in life: loaves, a salmon on its board, bowls, cheese, apples."""
    for x in np.linspace(x0 + .13, x1 - .13, 3): T.fio([(x - .055, CHAO), (x, topo - .03)], .018, 'marrom', 'preto'); T.fio([(x + .055, CHAO), (x, topo - .03)], .018, 'marrom', 'preto'); T.fio([(x - .035, CHAO + .045), (x + .035, CHAO + .045)], .011, 'marrom', 'preto')
    y = topo - .078; n = int(round((x1 - x0) / .085)); u = (x1 - x0) / n; pe = np.vstack([cv([(x1 - i * u, y + .006), (x1 - (i + .5) * u, y - .008), (x1 - (i + 1) * u, y + .006)], 4) for i in range(n)]); pan = np.vstack([[(x0, topo), (x1, topo)], pe]); T.via(pan, 'osso', w_=.0052); T.dentro(pan); T.fio([(x0, y + .024), (x1, y + .024)], .020, 'vermelho'); [T.via([(x0 + (i + .5) * .028 - .010, y + .024), (x0 + (i + .5) * .028, y + .033), (x0 + (i + .5) * .028 + .010, y + .024), (x0 + (i + .5) * .028, y + .015)], 'amarelo', None) for i in range(int((x1 - x0) / .028) + 1)]; [T.fio(cv([(x1 - i * u, topo), (x1 - i * u + .005, topo - .035), (x1 - i * u - .003, y)], 4), [.003, .009, .012], '#c9b68e') for i in range(1, n)]; T.solta(); T.fio([(x0 - .012, topo + .004), (x1 + .012, topo + .004)], .017, 'mel', 'preto')


def pao(T, x, y, r): T.via(cv([(x - r, y), (x - r * .9, y + r * .55), (x, y + r * .85), (x + r * .9, y + r * .55), (x + r, y)], 5), 'mel', w_=.0036); [T.fio([(x + r * a - r * .12, y + r * .30), (x + r * a + r * .12, y + r * .68)], .0036, 'marrom') for a in (-.4, 0, .4)]
def tigela(T, x, y, r, cor='vermelho', dentro_=None):
    if dentro_: [T.disco(x + (i - 1) * r * .5, y + r * (.95 + .25 * (i == 1)), r * .32, dentro_, 'preto', .003) for i in range(3)]
    T.via(cv([(x - r, y + r * .85), (x - r * .75, y + r * .2), (x - r * .35, y), (x + r * .35, y), (x + r * .75, y + r * .2), (x + r, y + r * .85)], 5), cor, w_=.0036); T.fio([(x - r, y + r * .85), (x + r, y + r * .85)], .006, 'amarelo', 'preto', .0024)
def salmao(T, x, y, k, vira=False, cor='claro', barriga='rosa'):
    """A salmon: the hooked jaw, the spotted back, the small fin before the tail."""
    s = -1 if vira else 1; P = lambda p: np.asarray(p, float) * [s * k, k] + [x, y]; T.via(P([(-.80, .0), (-1.04, .20), (-.96, .0), (-1.04, -.20)]), cor, w_=.0036); [T.via(P(q), cor, w_=.0032) for q in ([(.10, .15), (-.08, .30), (-.18, .13)], [(-.52, .08), (-.62, .17), (-.64, .05)], [(.0, -.15), (-.10, -.27), (-.18, -.12)])]
    c = np.vstack([cv([(-.86, .05), (-.40, .13), (.10, .19), (.60, .15), (.92, .03)], 6), cv([(.96, -.03), (.60, -.13), (.10, -.18), (-.40, -.12), (-.86, -.05)], 6)]); T.via(P(c), cor, w_=.0040); T.dentro(P(c)); T.fio(P(cv([(-.9, -.10), (.0, -.15), (.62, -.12), (.95, -.08)], 6)), .15 * k, barriga); T.solta(); T.fio(P(cv([(.55, .16), (.48, .0), (.55, -.14)], 5)), .030 * k, 'preto'); T.disco(*P([(.72, .05)])[0], .036 * k, 'osso', 'preto', .003); [T.disco(*P([(a, b)])[0], .016 * k, 'preto', None) for a, b in ((.3, .09), (.1, .11), (-.1, .08), (-.3, .07), (-.5, .04))]


def caldeirao(T, x, y, k, chama=1):
    """The great cauldron on its tripod and chain, the fire under it."""
    P = lambda p: np.asarray(p, float) * k + [x, y]
    for q, c in (((-.26, 0, .20, .46), 'vermelho'), ((.0, 0, .15, .62), 'amarelo'), ((.24, 0, .17, .42), 'vermelho'), ((-.10, 0, .11, .36), 'palha'), ((.13, 0, .10, .32), 'palha')): a, b, l, h = q; T.via(P(cv([(a - l * .6, .02), (a - l * .5, h * .35), (a - l * .1, h * .60), (a + l * .05, h), (a + l * .35, h * .62), (a + l * .55, h * .30), (a + l * .5, .02)], 6)), c, w_=.0036)
    [T.fio(P(q), .075 * k, 'marrom', 'preto') for q in ([(-.42, .03), (.34, .08)], [(-.30, .09), (.42, .02)])]; [T.fio(P(q), .040 * k, 'ferro', 'preto') for q in ([(-.66, .0), (.0, 1.72)], [(.66, .0), (.0, 1.72)])]; [T.disco(*P([(0, 1.60 - .10 * i)])[0], .035 * k, 'ferro', 'preto', .003) for i in range(5)]; T.fio(P(cv([(-.38, .84), (-.22, 1.06), (.0, 1.13), (.22, 1.06), (.38, .84)], 6)), .034 * k, 'ferro', 'preto', .0034)
    T.via(P(np.vstack([cv([(-.44, .84), (-.50, .66), (-.36, .46), (.0, .39), (.36, .46), (.50, .66), (.44, .84)], 7)])), '#4a4440', w_=.0050); T.fio(P(cv([(-.38, .70), (-.32, .56), (-.18, .48)], 5)), .03 * k, 'cinza'); T.largo(P([(-.47, .85), (.47, .85)]), .075 * k, 'amarelo'); [T.fio(P(cv([(a, .98), (a + .06, 1.14), (a - .05, 1.30), (a + .04, 1.46)], 6)), [.03 * k, .06 * k, .01 * k], 'osso') for a in (-.16, .16)]


def harpa(T, x, y, k, vira=False):
    """A round-shouldered lyre of six strings, amber-coloured pegs."""
    s = -1 if vira else 1; P = lambda p: mo.poe(np.asarray(p, float), 0, 0, -.12, k) * [s, 1] + [x, y]; f = cv([(-.24, -.62), (-.27, .0), (-.26, .42), (-.12, .60), (.12, .60), (.26, .42), (.27, .0), (.24, -.62), (.0, -.68)], 6, True); d = cv([(-.15, .06), (-.16, .36), (-.06, .47), (.06, .47), (.16, .36), (.15, .06), (.0, .02)], 6, True); T.via(P(f), 'mel', w_=.005); T.via(P(d), 'osso', w_=.004); [T.fio(P([(-.11 + .044 * i, -.48), (-.11 + .044 * i, .52)]), .0026, 'preto') for i in range(6)]; [T.disco(*P([(-.11 + .044 * i, .535)])[0], .0042, 'amarelo', None) for i in range(6)]; T.fio(P([(-.14, -.46), (.14, -.46)]), .035 * k, 'preto')


def banquinho(T, x, y, h, w_=.12, cor='mel'): [T.fio([(x + s * w_ * .32, y + h), (x + s * w_ * .46, y)], .016, cor, 'preto') for s in (-1, 1)]; T.fio([(x - w_ / 2, y + h), (x + w_ / 2, y + h)], .022, 'vermelho', 'preto')
def abeto(T, x, h): T.c.save(); T.c.translate(0, CHAO - np_.CHAO); np_.pinheiro(T, x, h); T.c.restore()
def mar(T, x0, x1, y): T.c.save(); T.c.translate(0, CHAO - np_.CHAO); np_.onda_mar(T, x0, x1, y, .014, .19); T.c.restore()
def corvo(T, x, y, k, vira=False, voa=False): np_.corvo_la(T, x, y, k, vira, voa)


def moita(T, x, k=1., t=0):
    """A tuft between two things: a cranberry, a cotton grass, a fern."""
    for j in (-1, 0, 1):
        h = .075 * k * (1 if j == 0 else .74); q = mo.bez((x, CHAO), (x + j * .006, CHAO + h * .5), (x + j * .020 * k, CHAO + h * .8), (x + j * .034 * k, CHAO + h), 9); T.fio(q, .0062, 'limo', 'preto', .0026)
        if t == 0: T.disco(*q[-1], .011 * k, 'amarelo', 'preto', .003)
        elif t == 1: T.fio([q[-1] - [0, .008], q[-1] + [0, .016]], [.010, .018, .008], 'osso', 'preto', .003)
        else: [T.fio(mo.poe(mo.bez((0, 0), (.3, .1), (.7, .1), (1, 0), 8), *q[m], 1.57 + s_ * .95, .026 * k), [.004, .012, .010, .002], 'limo', 'preto', .0024) for m in (3, 5, 7) for s_ in (1, -1)]


def orla(T):
    """The borders: tablet-woven steps in four colours between two cords, below; a running cord of two strands above, with the loops it hangs by; the knotted fringe at the foot."""
    h, L = T.h, T.w; T.pinta(T.faixa(0, .052), '#1b120d'); T.pinta(T.faixa(h - .020, h), '#1b120d')
    n = 160; u = L / n; r = np.random.default_rng(T.seed); dx = r.normal(0, .0055, n)
    for k, c in enumerate(('osso', 'amarelo', 'rosa', 'osso', 'claro')): T.pinta(lambda cc, p: [cc.drawPath(mo.fita(mo.bez((i * u + u * .5, .058), (i * u + u * .5, .036), (i * u + u * .5 + dx[i], .022), (i * u + u * .5 + dx[i] * 1.3, .001 + .004 * (i % 3)), 8), [.013, .021, .023, .028]), p) for i in range(k, n, 5)], c)
    [T.fio([(i * u + u * .5 - .011, .038), (i * u + u * .5 + .011, .038)], .0055, 'preto') for i in range(n)]
    y0, y1 = .054, .100; T.pinta(T.faixa(y0, y1), 'noite'); m = 64; v = L / m; ym = (y0 + y1) / 2; q = (y1 - y0) / 2 - .006
    for i in range(m):
        x = (i + .5) * v; c = ('amarelo', 'osso', 'vermelho', 'osso')[i % 4]
        for a, b, cc in ((1., .98, c), (.62, .60, 'noite'), (.34, .32, c)): T.via([(x - v * .46 * a, ym), (x - v * .23 * a, ym + q * .5 * b), (x - v * .23 * a, ym + q * b), (x + v * .23 * a, ym + q * b), (x + v * .23 * a, ym + q * .5 * b), (x + v * .46 * a, ym), (x + v * .23 * a, ym - q * .5 * b), (x + v * .23 * a, ym - q * b), (x - v * .23 * a, ym - q * b), (x - v * .23 * a, ym - q * .5 * b)], cc, None)
    y2, y3 = h - .070, h - .020; T.pinta(T.faixa(y2, y3), 'noite'); m = 80; ym = (y2 + y3) / 2; on = lambda a, b, f: (lambda t: np.stack([t * L / m, ym + .0115 * np.sin(t * pi + f)], 1))(np.linspace(a, b, 15))
    for i in range(m):                         # (two strands: at each meeting the other one goes over)
        for f, c in (((0, 'amarelo'), (pi, 'vermelho')) if i % 2 else ((pi, 'vermelho'), (0, 'amarelo'))): T.largo(on(i - .5, i + .5, f), .0098, c, 'preto', .0024); T.largo(on(i - .54, i + .54, f), .0098, c, None)
    for y in (.054, .100, y2, y3): T.pinta(T.faixa(y - .0045, y + .0045), 'preto'); T.pinta(T.faixa(y - .0020, y + .0020), 'palha')
    n = 40; [T.via([((i + .5) * L / n - .014, h - .018), ((i + .5) * L / n - .014, h), ((i + .5) * L / n + .014, h), ((i + .5) * L / n + .014, h - .018)], 'creme', w_=.003) for i in range(n)]


# ------------------------------ the two lengths ------------------------------
def chao(T): T.pinta(T.faixa(0, T.h), 'campo'); T.pinta(T.faixa(.10, CHAO), 'verde'); T.pinta(T.faixa(CHAO - .0030, CHAO + .0030), 'preto')
H = .425      # how tall a grown person stands on it


def festa():
    """The first length: a ship comes in, another is drawn up on the shore; the guests come with their gift, a child by the hand; the hall stands open, the harper plays, they sit at the long
    table on both sides of the pair in the high seat, two hounds before it; the bread is brought; outside, the cauldron and the cook."""
    T = Pano(COMP, ALTURA, 501); chao(T)
    abeto(T, .13, .46)
    T.c.save(); T.c.translate(0, CHAO - np_.CHAO); np_.navio(T, .80, .262, .47, ('amarelo', 'azul'), gente_=6); T.c.restore(); mar(T, .24, 1.50, .228)
    corvo(T, 1.36, .625, .085, True, True); corvo(T, 1.60, .585, .070, True, True)
    # the ships on the shore: one behind the other, on their rollers
    casco(T, 2.02, CHAO + .046, .50, cores=('azul', 'marrom', 'mel', 'marrom', 'mel'), cab='marrom'); [T.disco(x, CHAO + .015, .015, 'mel') for x in (1.52, 1.70, 1.88, 2.06, 2.24)]
    casco(T, 1.90, CHAO + .030, .56, escudos=[(-.60 + .24 * i, a, b, t) for i, (a, b, t) in enumerate((('osso', 'vermelho', 1), ('amarelo', 'preto', 0), ('claro', 'noite', 2), ('vermelho', 'osso', 0), ('noite', 'amarelo', 1), ('osso', 'verde', 2)))])
    # the guests
    pessoa(T, 2.70, CHAO, H, cor='azul', barra='amarelo', capa='creme', cab='ruivo', barba=.8, pes=((.12, 0), (-.13, .012)), mao=((.205, .565), (.225, .60)), cotov=(-1, -1), vento=.05,
        faz=lambda P: (T.via(P([(.13, .565), (.12, .655), (.33, .675), (.335, .585)]), 'mel'), T.via(P(cv([(.115, .655), (.13, .715), (.235, .742), (.335, .725), (.338, .672)], 5)), 'vermelho'), [T.largo(P([(a, .568), (a + .003, .735)]), .020 * H, 'amarelo') for a in (.165, .285)], T.disco(*P([(.225, .655)])[0], .008, 'amarelo')))
    pessoa(T, 3.015, CHAO, H * .97, cor='verde', barra='palha', roupa='vestido', avental='creme', cab='louro', veu='osso', capa=None, pes=((.075, 0), (-.05, 0)), mao=((.25, .60), (-.17, .395)), cotov=(-1, 1), vento=.03)
    pessoa(T, 2.895, CHAO, H * .60, cor='amarelo', barra='vermelho', cab='louro', corte='curto', k=1.40, pes=((.12, 0), (-.13, .01)), mao=((.215, .74), (.15, .45)), cotov=(-1, -1), nod=.25)
    # the hall
    x0, x1 = 3.26, 5.40; forro = salao(T, x0, x1); topo = CHAO + .172
    corvo(T, 3.74, .662, .058); corvo(T, 4.93, .664, .058, True); escudo(T, 3.885, .478, .044, 'osso', 'azul', 2)
    pessoa(T, 3.475, CHAO, H * .97, True, cor='vermelho', barra='amarelo', roupa='vestido', avental='azul', cab='louro', corte='tranca', fita='azul', pes=((.05, 0), (-.05, 0)), mao=((.26, .745), (.235, .70)), faz=lambda P: corno(T, P([(.285, .765)])[0], H, True, 1.15, .55))
    banquinho(T, 3.705, CHAO, .100)
    pessoa(T, 3.71, CHAO, H, cor='verde', barra='amarelo', cab='grisalho', barba=1.2, fita='vermelho', senta=True, quadril=(0, .265), pes=((.27, 0), (.20, 0)), mao=((.185, .47), (.21, .56)), cotov=(-1, -1), nod=-.06, faz=lambda P: harpa(T, *P([(.205, .50)])[0], .155))
    for x, v in ((4.505, -1), (4.835, 1)): poste(T, x, CHAO, .505, .036, 'azul', v)
    gente = [(4.075, 0, dict(cor='azul', barra='osso', cab='castanho', barba=.7), (.24, .72), 1), (4.335, 1, dict(cor='creme', barra='vermelho', cab='louro', corte='tranca'), (.20, .56), 0),
             (4.60, 0, dict(cor='vermelho', barra='amarelo', capa='azul', cab='grisalho', barba=1.1, fita='amarelo'), (.215, .715), 1), (4.775, 1, dict(cor='amarelo', barra='azul', cab='ruivo', veu='osso'), (.18, .55), 0),
             (5.00, 0, dict(cor='verde', barra='osso', cab='louro', barba=.5, corte='curto'), (.23, .57), 0), (5.215, 1, dict(cor='azul', barra='amarelo', cab='preto', barba=.9), (.22, .73), 1)]
    for i, (x, v, k, m, bebe) in enumerate(gente): pessoa(T, x, topo - .205, H, bool(v), meio=True, mao=(m, (.17, .54)), cotov=(-1, -1), nod=(.10, 0, .04, -.03, -.05, .12)[i], faz=(lambda P, v=v, m=m: corno(T, P([A2(*m) + [.02, .02]])[0], H, bool(v), 1.05, .8)) if bebe else None, **k)
    mesa(T, 3.935, 5.345, topo); y = topo + .012
    pao(T, 4.05, y, .036); tigela(T, 4.17, y, .030, 'vermelho', 'amarelo'); salmao(T, 4.345, y + .022, .088); pao(T, 4.50, y, .030); tigela(T, 4.60, y, .026, 'azul'); pao(T, 4.695, y, .040); tigela(T, 4.80, y, .030, 'verde', 'vermelho'); salmao(T, 4.965, y + .020, .080, True, 'cinza'); pao(T, 5.105, y, .034); tigela(T, 5.215, y, .027, 'vermelho', 'palha'); pao(T, 5.30, y, .026)
    cao(T, 4.30, CHAO, .118, False, 'deitado', 'cinza'); cao(T, 4.93, CHAO, .108, True, 'sentado', 'mel')
    # without: the bread comes, the cauldron, the cook
    pessoa(T, 5.625, CHAO, H * .97, True, cor='amarelo', barra='azul', roupa='vestido', avental='vermelho', cab='castanho', corte='coque', pes=((.08, 0), (-.05, 0)), mao=((.235, .60), (.255, .585)), vento=.03, faz=lambda P: (T.fio(P([(.10, .615), (.38, .615)]), .014, 'mel', 'preto'), [pao(T, *P([(a, .632)])[0], .026) for a in (.16, .24, .32)], pao(T, *P([(.20, .685)])[0], .026), pao(T, *P([(.28, .685)])[0], .026)))
    caldeirao(T, 5.905, CHAO, .235)
    pessoa(T, 6.175, CHAO, H, True, cor='creme', barra='vermelho', cab='ruivo', barba=.5, corte='curto', calca='azul', inclina=.10, pes=((.10, 0), (-.12, 0)), mao=((.26, .66), (.22, .60)), faz=lambda P: T.fio(P([(.20, .77), (.60, .50)]), .013, 'mel', 'preto'))
    for x, t in ((.33, 1), (1.28, 2), (2.50, 0), (5.52, 1), (6.35, 0)): moita(T, x, 1., t)
    orla(T); return T


def cavalo(T, x, y, k, vira=False, cor='baio', passo=0, sela=None):
    """A stout northern horse at a walk or a trot: the high crest with its cut mane, the round quarters, feathered heels."""
    a, b, cl, cr = dict(baio=('#b9773f', '#7d4a26', '#d39a5c', '#e8cd8c'), tordo=('#d9cfba', '#9d9380', '#efe8d6', '#6f675b'), preto=('#4b4350', '#2b2630', '#6b6272', '#c9bca4'), castanho=('#8a4a2c', '#56291a', '#a9663f', '#e8cd8c'))[cor]; s = -1 if vira else 1; P = lambda p: np.asarray(p, float) * [s * k, k] + [x, y]; w = .0050
    def perna(q, larg, tom_):
        T.fio(P(cv(q, 6)), np.array(larg) * k, tom_, 'preto', w); d = np.array(q[-1], float); T.fio(P(cv([d + [-.055, .13], d + [-.075, .055], d + [-.02, .06]], 4)), .05 * k, cr, 'preto', .003); T.via(P([d + [-.045, .02], d + [.045, .02], d + [.075, -.055], d + [-.055, -.055]]), '#3a2a20', w_=.004)
    F_ = [[(.36, .60), (.40, .36), (.47, .20), (.44, .055)], [(.36, .60), (.56, .42), (.66, .27), (.55, .16)]][passo]; F0 = [[(.30, .60), (.24, .34), (.13, .18), (.06, .075)], [(.30, .60), (.28, .32), (.27, .18), (.24, .055)]][passo]; T0 = [[(-.42, .70), (-.36, .48), (-.40, .28), (-.30, .055)], [(-.42, .70), (-.32, .50), (-.34, .30), (-.20, .16)]][passo]; T1 = [[(-.46, .70), (-.50, .46), (-.72, .30), (-.76, .075)], [(-.46, .70), (-.52, .46), (-.70, .28), (-.64, .055)]][passo]
    T.fio(P(cv([(-.62, .90), (-.80, .84), (-.90, .58), (-.86, .26), (-.96, .12)], 7)), np.array([.09, .15, .19, .16, .04]) * k, cr, 'preto', w); [T.fio(P(cv([(-.66, .86), (-.82 - .04 * i, .72), (-.88 + .035 * i, .22)], 6)), .016 * k, tom(cr, .55)) for i in range(3)]
    perna(F0, [.20, .12, .075, .07], b); perna(T0, [.28, .17, .085, .075], b)
    pesc = np.vstack([cv([(-.64, .60), (-.68, .82), (-.54, .99), (-.32, 1.01), (-.05, .945), (.18, .985), (.34, 1.14), (.52, 1.38), (.70, 1.47)], 6), cv([(.90, 1.20), (.76, 1.06), (.68, .86), (.60, .66), (.46, .52), (.26, .46), (-.04, .44), (-.32, .49), (-.52, .52)], 6)]); T.via(P(pesc), a, w_=.0056); T.dentro(P(pesc)); T.via(P(cv([(-.7, .58), (-.35, .60), (.05, .53), (.36, .56), (.60, .74), (.8, .9), (.8, .3), (-.7, .3)], 6)), b, None); T.fio(P(cv([(-.50, .93), (-.30, .955), (-.05, .895), (.16, .925)], 6)), .035 * k, cl); T.fio(P(cv([(.30, .90), (.44, .78), (.46, .62)], 5)), .022 * k, b); T.fio(P(cv([(-.30, .86), (-.24, .70), (-.32, .54)], 5)), .022 * k, b); T.solta()
    perna(T1, [.34, .20, .095, .08], a); perna(F_, [.23, .135, .085, .075], a)
    T.via(P(np.vstack([cv([(.12, .99), (.26, 1.16), (.46, 1.42), (.68, 1.56), (.80, 1.50)], 6), cv([(.72, 1.40), (.58, 1.28), (.42, 1.10), (.28, .98)], 6)])), cr, w_=w); [T.fio(P([(.24 + .10 * i, 1.12 + .10 * i), (.31 + .09 * i, 1.03 + .095 * i)]), .016 * k, tom(cr, .5)) for i in range(5)]
    [T.via(P(q), a, w_=.004) for q in ([(.66, 1.46), (.68, 1.66), (.78, 1.50)],)]; c = np.vstack([cv([(.68, 1.45), (.82, 1.46), (.96, 1.32), (1.10, 1.13), (1.20, 1.03), (1.21, .95)], 5), cv([(1.13, .90), (1.03, .96), (.96, 1.06), (.82, 1.10), (.72, 1.22)], 5)]); T.via(P(c), a, w_=w); T.disco(*P([(.885, 1.315)])[0], .030 * k, 'preto', None); T.disco(*P([(1.165, 1.00)])[0], .017 * k, 'preto', None); T.fio(P([(1.14, .945), (1.05, .985)]), .016 * k, 'preto'); T.fio(P(cv([(.62, 1.52), (.78, 1.60), (.90, 1.44)], 4)), [.05 * k, .09 * k, .02 * k], cr, 'preto', .003)
    for q in ([(.74, 1.47), (.84, 1.10)], [(1.03, 1.24), (.95, 1.05)], [(.80, 1.32), (1.0, 1.15)]): T.fio(P(q), .032 * k, 'vermelho', 'preto', .0022)
    if sela: q = cv([(-.18, .98), (.10, .985), (.18, .78), (.13, .60), (-.18, .58), (-.24, .78)], 5, True); T.via(P(q), sela); T.dentro(P(q)); T.fio(P([(-.3, .63), (.3, .65)]), .05 * k, 'amarelo'); T.solta()
    T.dentro(P(pesc)); T.fio(P(cv([(.72, .86), (.50, .80), (.24, .77), (.06, .80), (-.02, 1.0)], 7)), .050 * k, 'vermelho', 'preto', .003); T.fio(P([(.06, .80), (.12, .40)]), .045 * k, 'vermelho', 'preto', .003); T.solta(); return P


def baleia(T, x, y, k, vira=False):
    """The whale: a long back out of the water, the throat in pleats, a small wise eye, her tail lifted, her breath."""
    s = -1 if vira else 1; P = lambda p: np.asarray(p, float) * [s * k, k] + [x, y]
    for j, a in enumerate((-.10, .0, .10)): T.fio(P(cv([(.42 + a * .1, .30), (.42 + a * .8, .46), (.42 + a * 2.0, .53), (.42 + a * 3.0, .42 - abs(a) * .5)], 6)), np.array([.018, .030, .034, .012]) * k, 'osso', 'preto', .003)
    T.via(P(np.vstack([cv([(-.86, .16), (-1.00, .30), (-1.20, .36), (-1.34, .30)], 5), cv([(-1.20, .30), (-1.06, .25), (-1.10, .20)], 4), cv([(-1.22, .16), (-1.32, .06), (-1.16, .06), (-.98, .10), (-.80, .02)], 5)])), 'noite', w_=.005)
    c = np.vstack([cv([(-.92, .12), (-.70, .14), (-.40, .24), (.05, .32), (.45, .30), (.78, .20), (.95, .06), (.92, -.06)], 7), cv([(.60, -.24), (.10, -.26), (-.40, -.10), (-.90, .06)], 7)]); T.via(P(c), 'noite', w_=.0056); T.dentro(P(c)); T.via(P(np.vstack([cv([(1.0, .02), (.62, .05), (.30, -.02), (-.10, -.06), (-.5, -.10)], 6), [(-.5, -.4), (1., -.4)]])), 'osso', None); [T.fio(P(cv([(.98, -.03 - .038 * i), (.60, -.02 - .046 * i), (.05, -.10 - .040 * i)], 6)), .009 * k, 'preto') for i in range(5)]; T.fio(P(cv([(.96, .05), (.62, .055), (.34, .0)], 6)), .016 * k, 'preto'); T.fio(P(cv([(-.6, .13), (-.2, .23), (.3, .255), (.6, .20)], 6)), np.array([.01, .03, .01]) * k, 'claro'); T.solta(); T.disco(*P([(.40, .075)])[0], .022 * k, 'osso', 'preto', .003); T.disco(*P([(.40, .075)])[0], .010 * k, 'preto', None); T.via(P(cv([(.16, -.02), (.10, -.16), (-.12, -.26), (-.04, -.12), (.04, .0)], 5, True)), 'azul', w_=.0045); T.via(P(cv([(-.42, .225), (-.52, .32), (-.60, .31), (-.56, .18)], 4, True)), 'noite', w_=.0045)


def ganso(T, x, y, k, fase=0):
    """A wild goose on the wing: the long neck, the wings up, level or down."""
    P = lambda p: np.asarray(p, float) * k + [x, y]; g = (.62, .10, -.42)[fase]; T.via(P(cv([(-.05, .06), (-.30, g * .8), (-.62, g * 1.25), (-.40, g * .55), (-.34, .02)], 5, True)), 'cinza', w_=.0036); T.via(P(cv([(-1.0, .03), (-.55, .13), (.0, .15), (.38, .09), (.86, .12), (1.02, .17), (1.14, .10), (.98, .04), (.40, -.03), (.0, -.13), (-.55, -.08)], 5, True)), 'osso', w_=.0036); T.fio(P([(1.08, .11), (1.24, .07)]), [.07 * k, .02 * k], 'amarelo', 'preto', .0024); T.disco(*P([(1.0, .12)])[0], .0030, 'preto', None); T.via(P(cv([(.12, .08), (-.06, g * .9), (-.34, g * 1.5), (-.52, g * 1.62), (-.40, g * .9), (-.34, .04), (-.10, .0)], 5, True)), 'creme', w_=.0036); T.fio(P(cv([(-.02, .06), (-.18, g * .8), (-.40, g * 1.35)], 5)), .05 * k, 'cinza')


def ondas(T, x0, x1, y, k0=0, n=4):
    """The sea before what swims in it."""
    for k in range(k0, n):
        xs = np.linspace(x0, x1, int((x1 - x0) * 90)); ra = np.clip(np.minimum(xs - x0, x1 - xs) / .28, 0, 1); ra = ra * ra * (3 - 2 * ra); ys = (CHAO - .026) + (y - .030 * k + .013 * np.sin(xs / .19 * 2 * pi + k * 1.9) - CHAO + .026) * ra; T.via(np.r_[np.stack([xs, ys], 1), [[x1, CHAO - .026], [x0, CHAO - .026]]], ('claro', 'azul')[k % 2], None); T.fio(np.stack([xs, ys], 1), .0070, 'osso' if k % 2 == 0 else 'preto')


def dia():
    """The second length, the day after: two in a boat with their line, the salmon that leaps, the whale that comes to look; a game on its board; the dance, hand in hand, and the one who pipes for it;
    the bride and the groom come home in the carved wagon."""
    T = Pano(COMP, ALTURA, 502); chao(T)
    # the sea
    baleia(T, 1.55, .285, .40, True); ondas(T, .22, 2.18, .285, 0, 1)
    X, y = .72, .262; k = .36; P = lambda p: np.asarray(p, float) * k + [X, y]; borda = lambda u: .15 + .20 * abs(u) ** 3; fundo = lambda u: -.10 + .30 * abs(u) ** 2.6; us = np.linspace(-1, 1, 40)
    pessoa(T, X - .16, y - .135, H * .92, cor='amarelo', barra='azul', cab='grisalho', barba=1., gorro='vermelho', meio=True, mao=((.24, .60), (.22, .56)))
    pessoa(T, X + .12, y - .135, H * .92, cor='verde', barra='osso', cab='louro', barba=.4, corte='curto', meio=True, mao=((.23, .72), (.21, .66)), faz=lambda Q: (T.fio(cv([Q([(.18, .66)])[0], Q([(.45, .92)])[0], Q([(.72, 1.02)])[0]], 6), [.012, .009, .004], 'mel', 'preto', .003), T.fio(cv([Q([(.72, 1.02)])[0], Q([(.76, .75)])[0], (X + .435, .262)], 6), .0030, 'osso')))
    [T.fio(P(cv([(a * .95, .30), (a * 1.08, .44), (a * 1.13, .60), (a * 1.05, .74), (a * .95, .72)], 7)), np.array([.11, .09, .075, .055, .02]) * k, 'mel', 'preto') for a in (-1, 1)]
    for q in range(4): f0, f1 = q / 4, (q + 1) / 4; T.via(P([(u, borda(u) + (fundo(u) - borda(u)) * f0) for u in us] + [(u, borda(u) + (fundo(u) - borda(u)) * f1) for u in us[::-1]]), ('vermelho', 'mel', 'marrom', 'mel')[q], w_=.0046)
    T.fio([(X - .035, y + .150), (X - .175, y + .020), (X - .275, y - .075)], [.012, .013, .036], 'mel', 'preto'); pessoa(T, X - .16, y - .135, H * .92, cor='amarelo', barra='azul', so_braco=True, mao=((.24, .60), (.22, .56)), cab='grisalho'); ondas(T, .22, 2.18, .285, 1); T.c.save(); T.c.translate(1.16, .330); T.c.rotate(38); salmao(T, 0, 0, .090); T.c.restore(); [T.disco(1.10 + .03 * i, .262 + .012 * (i % 2), .0055, 'osso', None) for i in range(4)]
    corvo(T, 1.07, .60, .075, False, True); corvo(T, .33, .63, .065, False, True); corvo(T, 2.66, .600, .070, True, True); corvo(T, 5.05, .640, .066, False, True); corvo(T, 5.62, .655, .062, False, True)
    # the game: a board on their knees between two stools
    pessoa(T, 2.40, CHAO, H, cor='creme', barra='azul', capa='vermelho', cab='grisalho', barba=1.3, senta=True, quadril=(0, .265), pes=((.25, 0), (.17, 0)), mao=((.24, .52), (.16, .43)), nod=-.12, antes=lambda P: banquinho(T, 2.395, CHAO, .100))
    pessoa(T, 2.86, CHAO, H, True, cor='azul', barra='amarelo', cab='ruivo', barba=.5, corte='curto', senta=True, quadril=(0, .265), pes=((.25, 0), (.17, 0)), mao=((.12, .62), (.20, .40)), nod=-.10, antes=lambda P: banquinho(T, 2.865, CHAO, .100))
    [T.fio([(2.63 + a * .05, CHAO), (2.63 - a * .05, CHAO + .130)], .013, 'marrom', 'preto') for a in (-1, 1)]; T.via([(2.53, CHAO + .132), (2.73, CHAO + .132), (2.73, CHAO + .156), (2.53, CHAO + .156)], 'mel'); [T.via([(2.535 + .0245 * i, CHAO + .137), (2.535 + .0245 * i + .012, CHAO + .137), (2.535 + .0245 * i + .012, CHAO + .151), (2.535 + .0245 * i, CHAO + .151)], 'osso', None) for i in range(8)]; [T.via([(x - .007, CHAO + .156), (x + .007, CHAO + .156), (x + .004, CHAO + .176 + h_), (x - .004, CHAO + .176 + h_)], c, w_=.003) for x, c, h_ in ((2.555, 'osso', 0), (2.585, 'osso', 0), (2.625, 'amarelo', .012), (2.665, 'vermelho', 0), (2.705, 'vermelho', 0))]
    # the dance: a chain of hands
    xs = [3.17 + .235 * i for i in range(7)]; ds = [dict(cor='verde', barra='amarelo', cab='castanho', barba=.6, corte='curto'), dict(cor='amarelo', barra='vermelho', roupa='vestido', avental='azul', cab='louro', corte='tranca', fita='vermelho'), dict(cor='azul', barra='osso', cab='louro', barba=.7, calca='marrom'), dict(cor='osso', barra='azul', roupa='vestido', avental='verde', cab='ruivo', corte='tranca', fita='azul'), dict(cor='amarelo', barra='azul', cab='preto', barba=.4, corte='curto', calca='azul'), dict(cor='azul', barra='amarelo', roupa='vestido', avental='creme', cab='castanho', corte='tranca', fita='amarelo'), dict(cor='creme', barra='verde', cab='ruivo', barba=.9, calca='marrom')]
    for i, (x, d) in enumerate(zip(xs, ds)):
        h_ = [.0, .016][i % 2]; m = (.235 / H / 2 + .01, .655); fem = d.get('roupa') == 'vestido'; pessoa(T, x, CHAO + h_, H * (.97 if fem else 1), pes=(((.085, 0), (-.09, .025)) if fem else (((.15, .05), (-.13, -.0)) if i % 4 == 0 else ((.13, 0), (-.17, .06)))), mao=((m[0], m[1] - h_ / H), (-m[0], m[1] - h_ / H)) if i < 6 else ((.215, .80), (-m[0], m[1])), cotov=(-1, 1), inclina=.03, nod=(.05, .0, .08, -.04, .06, .02, .10)[i], vento=.045, dedos=(.3, -.3), **d)
    pessoa(T, 4.90, CHAO, H, True, cor='creme', barra='azul', capa='verde', cab='louro', barba=.6, gorro='azul', pes=((.10, 0), (-.08, 0)), mao=((.185, .73), (.225, .66)), nod=.05, faz=lambda P: (T.fio(P([(.105, .865), (.285, .590)]), np.array([.022, .036]) * H, 'osso', 'preto', .0034), [T.disco(*P([(.135 + .022 * i, .82 - .0337 * i)])[0], .0030, 'preto', None) for i in range(6)]))
    # the wagon home
    X = 5.98; P = lambda p: np.asarray(p, float) + [X, CHAO]
    pessoa(T, X - .075, CHAO + .165 - .27 * H, H, True, cor='azul', barra='amarelo', capa='palha', cab='castanho', barba=.7, fita='amarelo', meio=True, mao=((.24, .58), (.22, .55))); pessoa(T, X + .115, CHAO + .165 - .27 * H, H * .97, True, cor='osso', barra='azul', cab='louro', corte='tranca', fita='amarelo', meio=True, mao=((.20, .52), (.16, .50)))
    caixa = np.vstack([cv([(-.27, .285), (-.225, .17), (0, .125), (.225, .17), (.27, .30)], 8), cv([(.20, .262), (0, .240), (-.20, .255)], 6)]); T.via(P(caixa), 'mel'); T.dentro(P(caixa)); [T.fio(P(np.stack([np.linspace(-.26, .26, 60), .188 + .16 * np.linspace(-1, 1, 60) ** 2 * .25 + .016 * np.sin(np.linspace(0, 9 * pi, 60) + f)], 1)), .011, c, 'preto', .0030) for f, c in ((0, 'amarelo'), (pi, 'vermelho'))]; T.solta()
    np_.bicho(T, *P([(-.265, .285)])[0], pi - .8, .075, True, 'amarelo'); np_.bicho(T, *P([(.268, .300)])[0], .8, .075, False, 'amarelo'); T.fio(P([(-.18, .115), (-.42, .175), (-.66, .235)]), .013, 'marrom', 'preto')
    for x_ in (-.150, .150):
        r = .088; T.pinta(lambda c, p: c.drawCircle(X + x_, CHAO + r, r - .010, mo.traca(p, .028)), 'preto'); T.pinta(lambda c, p: c.drawCircle(X + x_, CHAO + r, r - .010, mo.traca(p, .018)), 'amarelo'); [T.fio([(X + x_ + .015 * cos(g), CHAO + r + .015 * sin(g)), (X + x_ + .068 * cos(g), CHAO + r + .068 * sin(g))], .011, 'vermelho', 'preto', .003) for g in np.arange(8) * pi / 4 + .2]; T.disco(X + x_, CHAO + r, .019, 'amarelo')
    Q = cavalo(T, 5.42, CHAO + .001, .295, True, 'tordo', 1); T.fio(cv([Q([(1.08, 1.00)])[0], (5.30, .43), (5.60, .40), (X - .075 - .235 * H, .375)], 8), .0065, 'vermelho', 'preto', .0022)
    [ganso(T, x, y, .084, f) for x, y, f in ((3.36, .612, 1), (3.62, .642, 0), (3.90, .656, 2), (4.20, .650, 1), (4.46, .625, 0))]
    for x, t in ((.10, 2), (2.20, 0), (3.00, 1), (5.10, 1), (6.33, 0)): moita(T, x, 1., t)
    orla(T); return T


def pinta_pano(T, W, Hh, ss=2):
    """The cartoon on a sheet of wool, as colour."""
    F = Folha(T.w, T.h, W / T.w, ss, True, False, LA2['campo'], .92, T.seed, W=W, H=Hh); pic = T.rec.finishRecordingAsPicture(); s = skia.Surface(F.nx, F.ny); c = s.getCanvas()
    for d in (0, -1, 1): c.save(); c.translate(d * F.nx, F.ny); c.scale(F.px / 1000, -F.py / 1000); c.drawPicture(pic); c.restore()
    F.c = lin(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32) / 255).astype(np.float32); return F


def tece(T, W, Hh, folga=.030):
    """The cartoon become wool: the weft beaten down over the warp's ribs, each pick a tone of its own; the dye never twice the same (long bars across a field); where two colours
    meet a small slit; worn paler on the ribs; and the cloth hangs: it sways between the loops it hangs by."""
    F = pinta_pano(T, W, Hh); s = F.ss; h, w = Hh, W; c = F.c.reshape(h, s, w, s, 3).mean((1, 3)); r = np.random.default_rng(T.seed + 5); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); on = ruido(h, w, 22, T.seed + 6, 3, wy=False) * 1.1
    c = np.stack([nd.map_coordinates(c[..., k], [np.clip(yy + on, 0, h - 1), xx], order=1, mode='grid-wrap') for k in range(3)], -1); L = c.mean(-1); g = np.hypot(np.gradient(borra(L, .6, True), axis=0), np.gradient(borra(L, .6, True), axis=1)); fenda = np.clip(g * 5, 0, 1)
    fio = r.standard_normal((h, w)).astype(np.float32); fio = nd.gaussian_filter1d(fio, 4, axis=1, mode='wrap'); fio /= fio.std(); barra = nd.gaussian_filter1d(nd.gaussian_filter1d(r.standard_normal((h, w)), 1.1, axis=0), 70, axis=1, mode='wrap'); barra /= barra.std(); nuvem = ruido(h, w, 120, T.seed + 7, 3, wy=False)
    c = c * (1 + fio * .075 + barra * .065 + nuvem * .16)[..., None]; m = c.mean(-1, keepdims=True); c = m + (c - m) * (.91 + .06 * barra[..., None])
    Y, X = np.arange(h * s) + .5, np.arange(w * s) + .5; costela = np.abs(np.sin(X / s * pi / 4.)) ** .7; batida = .5 - .5 * np.cos(Y[:, None] / s * 2 * pi / 2 + (np.floor(X / s / 4.) % 2)[None] * pi); up = lambda a: np.repeat(np.repeat(a, s, 0), s, 1)
    x_m = X / F.px; y_m = (h * s - Y) / F.py; k = T.w / 20; cai = np.cos(x_m / k * 2 * pi)[None] * np.clip(y_m / T.h, .15, 1)[:, None] ** 2 * .6 + up(ruido(h, w, 150, T.seed + 8, 2, wy=False)) * .9; F.z = (costela[None] * .00072 + batida * .00042 * costela[None] + up(fio * .00010 - fenda * .0008) + cai * folga * .28).astype(np.float32)
    F.c = np.clip(up(c) * (.76 + .30 * costela[None] * (.55 + .45 * batida))[..., None] * (1 - up(fenda) * .16)[..., None] * (1 + cai * .05)[..., None], 0, 1).astype(np.float32); F.r[:] = .93; F.m[:] = 0; return F.assa(ao=.55, raios=(.004, .012))


def tapete_festa(P): return of.empilha([('tapete-festa', ALTURA, lambda ppm: tece(festa(), px_(2048), int(round(ppm * ALTURA)))), ('tapete-festa-2', ALTURA, lambda ppm: tece(dia(), px_(2048), int(round(ppm * ALTURA))))], px_(512), COMP, 'tapete-festa', P)



# ------------------------------ the great tree ------------------------------
LARG, ALTO, MOLD = 1.6, 2.4, .115


def talha(F, m, cor, base, alto, larg=.03, jeito='redondo', sombra=.5, asp=.56, k=.95):
    """A shape left standing by the chisel over what is there, painted, the dark close round it."""
    ro = np.clip(borra(m, .0032 * F.px, F.em_x) * 2.2, 0, 1) * (1 - m); F.c *= (1 - ro * sombra)[..., None]; F.z -= ro * .0016; F.z = np.where(m > .5, base + F.secao(m, jeito, larg) * alto, F.z); tinge(F, m, cor, k, asp); return m


def cervo(F, P, d, cor, claro, base, alto, chifre=None):
    """A deer carved and painted, by its contour. d: 'corpo', 'cabeca' (where its root is, the angle, the length), 'longe' and 'perto': the legs [(points, widths)]; its hair in rows, a spiral on the shoulder and the haunch, a string of pale spots."""
    k = d['k']; via_ = lambda q: F.mascara(lambda c, p: c.drawPath(mo.via(P(q), True), p)); fio_ = lambda q, w_, n=8: F.mascara(lambda c, p: c.drawPath(mo.fita(P(cv(q, n)), np.array(w_, float) * k), p)); esc = tom(cor, .52)
    def perna(q, w_, c_, b, a):
        m = fio_(q, w_); talha(F, m, c_, b, a, .035 * k); e, u = np.array(q[-1], float), np.array(q[-1], float) - np.array(q[-2], float); g = atan2(u[1], u[0]); h = F.mascara(lambda c, p: [c.drawPath(mo.via(P(mo.poe(cv(np.array(r_) * .92, 4), *e, g)), True), p) for r_ in ([(-.02, .045), (.05, .052), (.115, .012), (.03, -.002)], [(-.02, -.045), (.05, -.040), (.105, -.020), (.03, .002)])]); talha(F, h, TREVA2, b + .001, a * .9, .02 * k)
    for q, w_ in d['longe']: perna(q, w_, esc, base * .55, alto * .6)
    if chifre:
        for q, w_ in chifre: m = fio_(q, w_); talha(F, m, '#d9c08a', base * .8, alto * .7, .018 * k)
    c_ = d['corpo']; m = via_(c_); talha(F, m, cor, base, alto, .085 * k); tudo = m.copy(); q = via_(d['ventre']) * m; tinge(F, q, claro, .95); risca(F, F.mascara(lambda c, p: c.drawPath(mo.fita(P(cv(d['beira'], 8)), .012 * k), p)) * m, .0014, .7)
    for i, (l0, n_) in enumerate(d['pelo']):                              # (the hair: short cuts in rows along the back and the neck)
        L_ = cv(l0, 14); D_ = np.gradient(L_, axis=0); A_ = np.arctan2(D_[:, 1], D_[:, 0]); js = np.linspace(2, len(L_) - 3, n_).astype(int); risca(F, F.mascara(lambda c, p: [c.drawPath(mo.fita(P(mo.poe([(-.030, .006), (.0, .010), (.026, .0)], *L_[j_], A_[j_])), np.array([.004, .011, .002]) * k), p) for j_ in js]) * m, .0014, .55)
    q = F.mascara(lambda c, p: [mo.disco(c, p, *t, .0125 * k) for t in P(cv(d['pintas'], 9))[::d.get('cada', 6)]]) * m; F.z += F.secao(q, 'redondo', .012 * k) * .003; F.pinta(q, claro, .95, .5)
    for q, w_ in d['perto']: perna(q, w_, cor, base + .002, alto)
    for (x, y, r, a0, v) in d['juntas']:
        x, y = P([(x, y)])[0]; r *= k; m = F.mascara(lambda c, p: mo.disco(c, p, x, y, r)); talha(F, m, tom(cor, 1.12), base + alto * .7, alto * .55, r * .9); risca(F, F.mascara(lambda c, p: c.drawPath(mo.fita(mo.espiral(x, y, r * .86, r * .14, a0, v), [.10 * r, .17 * r, .18 * r]), p)) * m, .0022, .82); mm = F.mascara(lambda c, p: mo.disco(c, p, x, y, r * .16)); F.pinta(mm, claro, .95, .5)
    (x, y), g, t = d['cabeca']; H = lambda q: P(mo.poe(np.asarray(q, float), x, y, g, t)); vh = lambda q: F.mascara(lambda c, p: c.drawPath(mo.via(H(q), True), p)); fh = lambda q, w_: F.mascara(lambda c, p: c.drawPath(mo.fita(H(cv(q, 7)), np.array(w_) * t * k), p))
    talha(F, vh(cv([(-.06, .20), (-.22, .44), (-.46, .56), (-.56, .50), (-.44, .26), (-.20, .08)], 6, True)), esc, base + alto * .6, alto * .5, .02 * k)
    m = vh(np.vstack([cv([(-.26, .02), (-.12, .20), (.06, .27), (.28, .23), (.55, .13), (.84, .075), (.98, .02)], 6), cv([(1.02, -.05), (.98, -.13), (.88, -.165), (.66, -.17), (.36, -.24), (.10, -.27), (-.16, -.24)], 6)])); talha(F, m, cor, base + alto * .8, alto * .7, .05 * k); tinge(F, vh(cv([(1.1, -.03), (.80, -.075), (.45, -.12), (.10, -.18), (-.2, -.2), (.1, -.4), (1.1, -.3)], 5, True)) * m, claro, .92); q = fh([(.90, .06), (.99, -.02), (.99, -.08)], [.07, .10, .06]) * m; F.pinta(q, TREVA2, .9, .4); risca(F, fh([(.98, -.10), (.80, -.085), (.64, -.11)], [.018, .022, .01]) * m, .002, .85)
    q = vh(cv([(.18, .075), (.28, .135), (.42, .105), (.30, .045)], 5, True)); F.pinta(q, OSSO2, .95, .5); risca(F, F.mascara(lambda c, p: c.drawPath(mo.via(H(cv([(.17, .075), (.28, .145), (.44, .105), (.30, .035)], 5, True)), True), mo.traca(p, .020 * t * k))), .0016, .85); F.pinta(F.mascara(lambda c, p: mo.disco(c, p, *H([(.300, .088)])[0], .046 * t * k)), TREVA2, 1., .3)
    talha(F, vh(cv([(-.02, .16), (-.12, .42), (-.34, .62), (-.48, .62), (-.42, .40), (-.24, .14), (-.12, .06)], 6, True)), cor, base + alto * 1.1, alto * .5, .02 * k); q = vh(cv([(-.10, .20), (-.20, .40), (-.38, .55), (-.34, .38), (-.20, .16)], 6, True)); tinge(F, q, claro, .85); F.z -= F.secao(q, 'redondo', .01) * .0016


TREVA2, OSSO2, CAL = '#1d130e', '#efe2c0', '#dcc593'


def arvore(P):
    """The great tree, carved in pine and painted. Its trunk is three stems twisted; its boughs pass over and under one another and end in curls; a stag stands up against it to reach the leaves,
    a hind stretches her neck on the other side, a squirrel runs up between, two ravens sit in the crown; under the earth a serpent lies woven through the roots, and there the water is.
    (Baked on the grid it is kept on: 640 to the metre is finer than any chisel here, and twice that is four times the work.)"""
    F = Folha(LARG, ALTO, 640, 1, False, False, C['pinho'], .6, 611, W=px_(1024), H=px_(2048)); w, h, a = LARG, ALTO, MOLD; s = F.ss
    # planed boards standing: the grain runs up
    G = Folha(ALTO, LARG, 640, 1, False, False, C['pinho'], .6, 612, W=px_(2048), H=px_(1024)); madeira(G, '#9a6a3c', seed=613, anel=.020, nos=[(.55, .42, .015), (1.62, 1.16, .012), (2.05, .33, .010)], z=.0007); F.c, F.z, F.r = np.rot90(G.c).copy(), np.rot90(G.z).copy(), np.rot90(G.r).copy(); G = None
    X, Y = (np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py; d = np.minimum.outer(np.minimum(Y, h - Y), np.minimum(X, w - X)); campo = np.clip((d - a) * F.py + .5, 0, 1).astype(np.float32)
    n = ruido(F.ny, F.nx, .32 * F.px, 614, 4, wx=False, wy=False); n2 = np.rot90(ruido(F.nx, F.ny, .05 * F.px, 615, 3, wx=False, wy=False)); terra = .46 + .030 * np.sin(X * 4.6 + .7) + .016 * np.sin(X * 11 + 2); sob = np.clip((terra[None] - Y[:, None]) * F.py + .5, 0, 1).astype(np.float32) * campo; ceu = campo * (1 - sob)
    tinge(F, ceu, CAL, .93, .78); F.c *= (1 - ceu * (.05 + n * .10 + n2 * .05 + .30 * np.exp(-(d - a) / .10)))[..., None]; tinge(F, sob, '#7c2c20', .94, .8); F.c *= (1 - sob * (.12 + n * .25))[..., None]; F.z += np.where(d < a, .018, 0); xx, yy = X[None], Y[:, None]
    ris = lambda q, f=.0022, k=.8: risca(F, np.clip(q, 0, 1), f, k); fio_ = lambda x, l: np.clip(1.25 - np.abs(x) / (l * .5), 0, 1); cx = .80
    # the water under the left root, its rings
    m = F.mascara(lambda c, p: c.drawPath(mo.via(cv([(a, .27), (.24, .285), (.42, .262), (.54, .205), (.52, .150), (.44, a - .02), (a - .02, a - .02)], 9, True), True), p)) * campo; F.z -= F.secao(m, 'suave', .02) * .004; tinge(F, m, '#4d7a90', .95, .45); q = np.abs(((np.hypot((xx - .27) / 1.7, yy - .19)) / .022) % 1 - .5); ris(np.clip(1.2 - q * .022 / .0022, 0, 1) * m, .0014, .5); F.pinta(F.mascara(lambda c, p: [c.drawPath(mo.fita(cv([(x - .05, y), (x, y + .008), (x + .05, y)], 6), [.002, .007, .002]), p) for x, y in ((.22, .235), (.37, .205), (.27, .165))]) * m, '#cfe0dc', .9)
    # what is woven: roots, trunk, boughs, serpent
    T = Trama(F); t = np.linspace(0, 1, 17)
    # (each of the three stems goes on as a bough: none of them ends in the air)
    segue = ([(-.17, 1.565), (-.37, 1.63), (-.55, 1.74), (-.58, 1.92), (-.45, 1.99), (-.36, 1.88), (-.43, 1.80)], [(.035, 1.62), (.10, 1.74), (.03, 1.92), (-.13, 2.00), (-.19, 2.13), (-.09, 2.22), (.0, 2.15), (-.05, 2.08)], [(.19, 1.545), (.40, 1.60), (.56, 1.72), (.575, 1.90), (.46, 1.97), (.36, 1.87), (.42, 1.78)]); u1 = .985 / 1.2; ram = []
    for k in range(3):
        pe = [(cx + .048 * sin((u - u1) * 2 * pi * 1.45 + (-pi / 2, 5 * pi / 6, pi / 6)[k]) + .010 * sin(u * 5), .43 + 1.20 * u) for u in np.linspace(0, u1, 14)]; q = pe + [(cx + x, y) for x, y in segue[k]]; m_ = len(segue[k]); T.fio('tronco%d' % k, q, np.r_[np.linspace(.100, .082, 14), np.linspace(.070, .010, m_)]); ram.append(cv([(cx + x, y) for x, y in segue[k]], 40))
    for i, q in enumerate(([(.775, .60), (.765, .50), (.70, .43), (.56, .40), (.42, .345), (.30, .385), (.205, .335), (.215, .285)], [(.79, .56), (.78, .46), (.72, .36), (.60, .29), (.61, .19), (.70, .165), (.74, .215)], [(.825, .60), (.838, .50), (.91, .43), (1.05, .415), (1.18, .35), (1.31, .385), (1.42, .33), (1.40, .275)], [(.81, .56), (.82, .46), (.88, .35), (1.01, .30), (1.03, .20), (.94, .165), (.89, .21)], [(.80, .54), (.80, .45), (.80, .36), (.83, .27), (.80, .20)])): T.fio('raiz', q, [.020, .074, .074, .058, .046, .036, .026, .010])
    def galho(q, l0=.062): q = [(cx + x, y) for x, y in q]; T.fio('galho', q, [l0 * .22, l0 * .80, l0 * .78, l0 * .62, l0 * .48, l0 * .36, l0 * .22, .008]); ram.append(cv(q, 40))
    galho([(.030, 1.635), (.0, 1.735), (-.11, 1.79), (-.26, 1.76), (-.33, 1.92), (-.32, 2.10), (-.43, 2.21), (-.54, 2.14), (-.50, 2.06)], .056); galho([(.036, 1.575), (.045, 1.70), (.12, 1.81), (.26, 1.74), (.32, 1.93), (.30, 2.10), (.42, 2.21), (.54, 2.13), (.49, 2.04)], .056)
    galho([(.0, 1.58), (.10, 1.72), (.03, 1.92), (-.13, 2.00), (-.19, 2.13), (-.09, 2.22), (.0, 2.15), (-.05, 2.08)], .048); galho([(.045, 1.66), (.05, 1.82), (.06, 1.95), (.14, 2.02), (.20, 2.13), (.12, 2.22), (.045, 2.17)], .044)
    # (the twigs that hang to the mouths)
    galho([(-.32, 1.625), (-.29, 1.55), (-.215, 1.50), (-.15, 1.455)], .020); galho([(.33, 1.575), (.27, 1.50), (.185, 1.44), (.150, 1.345)], .020)
    T.fio('serpe', [(1.455, .235), (1.36, .160), (1.22, .205), (1.14, .330), (1.24, .430), (1.36, .30), (1.30, .165), (1.10, .163), (.95, .245), (.86, .380), (.72, .325), (.66, .225), (.52, .245), (.50, .345), (.42, .375)], [.010, .030, .042, .050, .054, .058, .060, .062, .062, .062, .060, .056, .052, .046, .044])
    T.tece(alto=.024, sobe=.024, secao=.62); d0 = T.cheio > .5; F.z = np.where(d0, .002 + T.z, F.z); ro = np.clip(borra(T.cheio, .006 * F.px, False) * 2, 0, 1) * (1 - T.cheio); F.c *= (1 - ro * .42)[..., None]
    for n_, c_ in (('tronco0', '#8a5a34'), ('tronco1', '#a87443'), ('tronco2', '#74482a'), ('raiz', '#8a5a34'), ('galho', '#80512e'), ('serpe', '#7d9a8c')): tinge(F, T.m(n_), c_, .94, .56)
    W = T.larg(); at = np.abs(T.t); lenha = T.m('tronco') + T.m('raiz') + T.m('galho'); sp = T.m('serpe'); borda = (1 - at) * W
    fibra = np.abs(((T.t * W / .0125) + .35 * np.sin(T.s / .09) + .2 * np.sin(T.s / .037 + 1)) % 1 - .5); ris(np.clip(1.25 - fibra * .0125 / .0017, 0, 1) * lenha * (W > .014) * (borda > .004), .0016, .55); F.c *= (1 + lenha * .10 * np.sin(T.s / .05 + T.t * 2))[..., None]        # (the bark: long cuts along each stem)
    e = .030; a1, b1 = T.s / e, T.t * W / (e * .60); fb = np.floor(b1 + .5); x_ = (a1 + (fb % 2) * .5) % 1 - .5; costas = np.clip((T.t + .30) * 40, 0, 1); ris(fio_(np.hypot(x_ * e, (b1 - fb) * e * .60) - e * .40, .0036) * (x_ > -.12) * sp * costas * (borda > .006), .002, .62); q = sp * (1 - costas); tinge(F, q, OSSO2, .92, .5); ris(fio_(((T.s / .019) % 1 - .5) * .019, .0034) * q, .0016, .6); q = np.clip(1.4 - np.hypot(x_ * e, (b1 - fb) * e * .60) / .0050, 0, 1) * sp * costas * (np.abs(fb) < 1); F.pinta(q, '#cf9a36', .9, .5)
    F.c *= (1 - T.junta(.006) * .62)[..., None]; F.c *= (1 - np.clip(at - .80, 0, 1) * 2.4 * T.cheio)[..., None]
    # the leaves: by layers, each with its rib and its side veins; berries between
    r = np.random.default_rng(616); FO = []
    for j, q in enumerate(ram):
        L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; fino = j >= len(ram) - 2; passo = .038 if fino else .052; i = 0; s0 = .04 if fino else .22
        while s0 < L_[-1] - .004:
            k = min(np.searchsorted(L_, s0), len(q) - 2); u = q[k + 1] - q[k - 1]; g = atan2(u[1], u[0]) + (1 if i % 2 else -1) * r.uniform(.75, 1.15); c_ = r.uniform(.088, .118) * (.62 if fino else 1); FO.append((q[k], g, c_, int(r.integers(0, 4)))); s0 += passo * r.uniform(.85, 1.15); i += 1
        u = q[-1] - q[-4]; [FO.append((q[-1], atan2(u[1], u[0]) + z, (.062 if fino else .092), 1)) for z in (-.7, .0, .7)]
    dentro = lambda p_, m_=.02: a + m_ < p_[0] < w - a - m_ and a + m_ < p_[1] < h - a - m_; FO = [f for f in FO if dentro(f[0] + np.array([cos(f[1]), sin(f[1])]) * f[2], .012)]; r.shuffle(FO); forma = np.vstack([cv([(0, 0), (.16, .15), (.42, .225), (.72, .135), (1, 0)], 5), cv([(1, 0), (.72, -.135), (.42, -.225), (.16, -.15), (0, 0)], 5)]); VE = ['#5f8048', '#48683f', '#7d9550', '#3f6350']
    camadas_ = 5
    for q in range(camadas_):
        fs = FO[q::camadas_]; ms = [F.mascara(lambda c, p: [c.drawPath(mo.via(mo.poe(forma * [1, .95], *o, g, c_), True), p) for o, g, c_, v in fs if v == vv]) for vv in range(4)]; m = np.clip(sum(ms), 0, 1); ro = np.clip(borra(m, .0034 * F.px, False) * 2.2, 0, 1) * (1 - m); F.c *= (1 - ro * .48)[..., None]; b = np.minimum(np.where(m > .5, np.maximum(borra(F.z, .012 * F.px, False), 0) * .55 + .012, 0), .042); F.z = np.where(m > .5, b + F.secao(m, 'folha', .020) * .010, F.z)
        for mm, c_ in zip(ms, VE): tinge(F, mm, c_, .95, .58)
        nerv = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.poe([(.02, 0), (.5, .012), (.92, 0)], *o, g, c_), [.0050, .0036, .0014]), p) for o, g, c_, v in fs]) * m; F.z -= nerv * .0022; F.pinta(nerv, '#c4cf8c', .75); lat = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.poe([(t_, 0), (t_ + .15, s_ * .13)], *o, g, c_), [.0026, .0012]), p) for o, g, c_, v in fs for t_ in (.22, .40, .58) for s_ in (1, -1)]) * m; risca(F, lat, .0012, .45)
    bag = F.mascara(lambda c, p: [mo.disco(c, p, o[0] + dx, o[1] + dy, .0135) for o, g, c_, v in FO[::9] if min(hypot(*(o - q)) for q in ((1.24, 1.75), (.36, 2.09))) > .17 for dx, dy in ((.0, .0), (.020, .013), (.004, .024))]); talha(F, bag, '#b8402c', .034, .010, .012); F.c += (bag * np.clip(1 - np.abs(bag - 1), 0, 1) * 0)[..., None]
    # the beasts
    q0 = np.array([.183, .468]); k = .700; PS = lambda q: np.asarray(q, float) * k + q0
    stag = dict(k=k, corpo=np.vstack([cv([(.03, .40), (-.045, .50), (.0, .615), (.13, .765), (.245, .90), (.285, 1.04), (.355, 1.215)], 7), cv([(.445, 1.175), (.458, 1.03), (.515, .90), (.475, .755), (.36, .615), (.245, .500), (.17, .40)], 7)]), ventre=cv([(.49, 1.18), (.436, 1.02), (.48, .88), (.44, .775), (.32, .645), (.20, .52), (.10, .44), (.2, .3), (.6, .7), (.7, 1.1)], 6, True), beira=[(.436, 1.02), (.478, .88), (.44, .775), (.32, .645), (.20, .52)],
        longe=[([(.12, .50), (.225, .385), (.115, .195), (.165, .045)], [.19, .10, .052, .046]), ([(.42, .84), (.535, .895), (.650, .985), (.720, .930)], [.15, .085, .052, .042])], perto=[([(.075, .50), (.150, .355), (-.030, .190), (.020, .045)], [.235, .125, .058, .050]), ([(.42, .83), (.515, .765), (.640, .820), (.715, .730)], [.17, .095, .056, .046])],
        juntas=[(.075, .505, .105, 1.2, 1.7), (.405, .835, .092, 2.6, -1.7)], pelo=[([(.03, .58), (.15, .735), (.27, .875), (.32, 1.03), (.39, 1.17)], 13), ([(.10, .60), (.21, .73), (.33, .87), (.385, 1.02), (.44, 1.14)], 11), ([(.19, .62), (.28, .71)], 3)], pintas=[(.06, .625), (.18, .765), (.285, .905), (.335, 1.05), (.395, 1.17)], cabeca=((.420, 1.225), .62, .285))
    chif = [([(.360, 1.300), (.250, 1.335), (.140, 1.420), (.095, 1.540), (.140, 1.640)], [.040, .036, .030, .024, .008]), ([(.290, 1.318), (.300, 1.400), (.345, 1.455)], [.028, .022, .006]), ([(.185, 1.375), (.205, 1.465), (.255, 1.525)], [.026, .020, .006]), ([(.105, 1.480), (.030, 1.520), (.000, 1.585)], [.022, .016, .005])]
    cervo(F, PS, stag, '#ad5a30', '#efdcb2', .024, .022, chif)
    k2 = .425; q1 = np.array([1.248, .452]); PD = lambda q: np.asarray(q, float) * [-k2, k2] + q1
    hind = dict(k=k2, corpo=np.vstack([cv([(-.44, .62), (-.475, .76), (-.36, .905), (-.14, .885), (.08, .875), (.235, .945), (.32, 1.13), (.385, 1.37), (.43, 1.50)], 7), cv([(.60, 1.41), (.56, 1.18), (.535, .92), (.45, .68), (.26, .585), (.0, .575), (-.24, .615), (-.36, .56)], 7)]), ventre=cv([(.62, 1.45), (.535, 1.18), (.50, .93), (.42, .74), (.24, .655), (-.02, .645), (-.26, .69), (-.40, .60), (-.2, .4), (.4, .4), (.8, .9)], 6, True), beira=[(.535, 1.18), (.50, .93), (.42, .74), (.24, .655), (-.02, .645), (-.26, .69)],
        longe=[([(-.30, .70), (-.22, .48), (-.34, .30), (-.24, .045)], [.24, .12, .066, .054]), ([(.33, .74), (.44, .46), (.46, .28), (.42, .045)], [.18, .095, .060, .050])], perto=[([(-.34, .72), (-.31, .50), (-.50, .31), (-.45, .045)], [.31, .16, .072, .060]), ([(.31, .76), (.30, .48), (.28, .28), (.22, .045)], [.22, .115, .066, .054])],
        juntas=[(-.325, .725, .135, 1.2, 1.7), (.325, .775, .115, 2.6, -1.7)], pelo=[([(-.38, .85), (-.12, .835), (.12, .83), (.28, .95), (.36, 1.15), (.42, 1.36)], 15), ([(-.20, .765), (.02, .755), (.18, .76)], 6), ([(.40, .95), (.44, 1.12), (.49, 1.32)], 6)], pintas=[(-.36, .86), (-.12, .842), (.10, .84), (.25, .95), (.34, 1.16)], cabeca=((.525, 1.485), .60, .335), cada=5)
    cervo(F, PD, hind, '#c58a3a', '#f1e2ba', .022, .018)
    # the squirrel on the trunk
    k3 = .150; S = lambda q: mo.poe(np.asarray(q, float), .800, 1.300, 1.42, k3); vq = lambda q: F.mascara(lambda c, p: c.drawPath(mo.via(S(q), True), p)); fq = lambda q, w_: F.mascara(lambda c, p: c.drawPath(mo.fita(S(cv(q, 8)), np.array(w_) * k3), p)); RU = '#a53e24'
    talha(F, fq([(-.42, .10), (-.78, .16), (-.98, .48), (-.74, .74), (-.42, .66)], [.16, .30, .40, .36, .10]), RU, .050, .014, .022); ris(fq([(-.52, .12), (-.80, .22), (-.92, .48), (-.72, .66)], [.02, .035, .03, .01]), .0018, .6)
    for q, w_ in (([(-.30, .02), (-.42, -.16), (-.22, -.26)], [.20, .13, .07]), ([(.28, .02), (.44, -.12), (.62, -.10)], [.14, .10, .07])): talha(F, fq(q, w_), tom(RU, .6), .050, .010, .012)
    talha(F, vq(cv([(-.52, .02), (-.40, .22), (-.10, .28), (.20, .22), (.38, .26), (.52, .34), (.66, .28), (.82, .13), (.72, .04), (.50, .02), (.30, -.10), (.0, -.12), (-.34, -.12)], 6, True)), RU, .054, .018, .03); talha(F, vq(cv([(.40, .28), (.33, .44), (.36, .60), (.46, .48), (.54, .32)], 5, True)), RU, .064, .008, .01); F.pinta(F.mascara(lambda c, p: mo.disco(c, p, *S([(.60, .20)])[0], .034 * k3)), TREVA2, 1, .3)
    # the ravens, the serpent's head at the root, the ferns
    np_.corvo(F, 1.235, 1.632, .235, True, base=.040, alto=.018); np_.corvo(F, .345, 2.000, .200, False, base=.040, alto=.018)
    np_.cabeca(F, .430, .372, 2.70, .150, '#7d9a8c', True, 1.25, base=.026, alto=.018, dentro='#a5382a', lingua=[(.40, -.12), (.80, -.10), (1.10, -.02), (1.32, -.14)])
    for x, k, g in ((.150, .13, .2), (1.05, .10, -.25), (1.10, .13, .25), (1.455, .12, -.3), (.62, .085, .3), (.565, .11, -.2)): np_.samambaia(F, x, .452 + .030 * sin(x * 4.6 + .7), k, g, '#6f8b4c', .006, .010)
    # the frame: a cord of two strands on red, a bead in each eye of it, a boss in each corner
    G = Folha(w, h, 640, 1, False, False, '#ffffff', .6, 5, W=F.W, H=F.H); Q = Trama(G); m0 = a * .5; olhos = []; fm = (d < a).astype(np.float32); fu = ((d > .016) & (d < a - .016)).astype(np.float32); tinge(F, fm, '#a5733f', .6); tinge(F, fu, '#8c2c20', .95, .7); F.z -= fu * .012
    for eixo, Lg, nn in ((0, w, 9), (1, h, 14)):
        for lado_ in (0, 1):
            c0 = m0 if lado_ == 0 else (h if eixo == 0 else w) - m0; olhos += [((t_, c0) if eixo == 0 else (c0, t_)) for t_ in (a + (np.arange(nn * 2) + .5) / (nn * 2) * (Lg - 2 * a))]
            for f in range(2): t_ = np.linspace(a * .92, Lg - a * .92, nn * 24); c_ = c0 + .0255 * np.sin((t_ - a) / (Lg - 2 * a) * nn * 2 * pi + f * pi); Q.fio('p%d' % f, np.stack([t_, c_] if eixo == 0 else [c_, t_], 1), .0215, cru=True)
    Q.tece(alto=.011, sobe=.010); e_ = Q.cheio > .5; ro = np.clip(borra(Q.cheio, .004 * F.px, False) * 2, 0, 1) * (1 - Q.cheio) * fu; F.c *= (1 - ro * .5)[..., None]; F.z = np.where(e_, .008 + Q.z, F.z); tinge(F, Q.m('p0'), '#d6a13a', .94, .54); tinge(F, Q.m('p1'), '#e3d2a6', .94, .54); ris(Q.sulco(0, .0030), .0018, .7); F.c *= (1 - Q.junta(.004) * .6)[..., None]
    m = F.mascara(lambda c, p: [mo.disco(c, p, *o, .0100) for o in olhos]); talha(F, m, '#e3d2a6', .010, .009, .010)
    for x in (m0, w - m0):
        for y in (m0, h - m0): m = F.mascara(lambda c, p: c.drawRoundRect(skia.Rect.MakeLTRB(x - .055, y - .055, x + .055, y + .055), .014, .014, p)); talha(F, m, '#a5733f', .016, .008, .010, 'suave'); m = F.mascara(lambda c, p: mo.disco(c, p, x, y, .038)); talha(F, m, '#d6a13a', .022, .012, .036); pt = F.mascara(lambda c, p: [c.drawPath(mo.via(mo.poe(cv([(.004, 0), (.016, .009), (.034, .0), (.016, -.009)], 5, True), x, y, g), True), p) for g in np.arange(6) * pi / 3]); risca(F, pt, .003, .8, '#8c2c20')
    for q_ in (.0, a - .015): m = ((d >= q_) & (d < q_ + .015)).astype(np.float32); F.z += F.secao(m, 'redondo', .0065) * .007; tinge(F, m, '#c08a4c', .85, .55)
    F.mao(.0004, .03); F.gasta(k_po=.34, k_qu=.34); P.mural('arvore', 'arvore', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012, .035))



# ------------------------------ the private rooms: a panelling, a cloth ------------------------------
def pinho(P):
    """The panelling of the small rooms: planed pine, bead and butt, the colour of honey; no nail seen, few knots; what shines a little is where hands and shoulders pass."""
    F = pranchas(1.92, px_(1024), [.128, .150, .118, .142, .124, .156, .132, .146, .120, .138, .152, .126, .144, .134], ['#c48f55', '#bd864c', '#cb9860', '#c08a51', '#b98249'], 641, True, frincha=.0026, tortas=.0003, friso=.0056, polida=.20, anel=.0105, k=.66, asp=.54, zf=.00050, nos=0)
    L = F.c.mean(-1); m = nd.gaussian_filter1d(L, .07 * F.py, axis=0, mode='wrap'); F.c *= np.clip(L.mean(0, keepdims=True) / np.maximum(m, 1e-4), .6, 1.7)[..., None] ** .75      # (one board, one even colour: only the grain moves in it)
    F.c = np.maximum(F.c, lin(hexa('#5e3618'))); F.gasta(k_po=.16, k_qu=.16); P.tile('pinho', 'pinho', (1.92, 1.92)); return F.assa(raios=(.003, .010))


def trama(P):
    """The household's cloth: a diamond twill of raw wool, two threads over two, the pale warp and the brown weft drawing the lozenges; one madder band between two thin ones, along the warp alone. The thread 2.5 mm."""
    l, h, n, m = .64, .32, 1024, 512; F = Folha(l, h, n / l, 2, True, True, '#b9a884', .95, 651, W=n, H=m); r = np.random.default_rng(652); N, M = F.nx, F.ny; e = N // 256; fio = lambda c: lin(hexa(c)); dobra = lambda t, p: np.minimum(t % (2 * p), 2 * p - 1 - t % (2 * p))
    urde = np.stack([fio('#d3c4a2')] * 256); urde[116:140] = fio('#94321f'); urde[108:112] = urde[144:148] = fio('#94321f'); trama_ = np.stack([fio('#8f7654')] * 128)
    j, i = np.mgrid[0:M, 0:N]; ti, tj = i // e, j // e; u, v = (i % e + .5) / e - .5, (j % e + .5) / e - .5; k = dobra(ti, 16) + dobra(tj, 16); cima = k % 4 < 2; ta, tb = r.normal(0, .055, 256), r.normal(0, .055, 128); vermelha = np.abs(ti - 127.5) < 21
    quem = np.where(cima[..., None], urde[ti] * (1 + ta[ti])[..., None], trama_[tj] * (1 + tb[tj])[..., None] * np.where(vermelha[..., None], np.float32((.95, .62, .52)), 1)); t_ = np.where(cima, u, v); alto = np.sqrt(np.clip(1 - (t_ * 1.7) ** 2, 0, 1)); fibra = ruido(M, N, 3.0, 653, 2) * .5; torce = np.sin((np.where(cima, v + tj, u + ti) * 2 + t_ * 1.4) * 2 * pi) * .5
    g = ruido(M, N, .14 * F.px, 654, 3); F.c = np.clip(quem * (.62 + .44 * alto)[..., None] * (1 + fibra * .26 + torce * .07 + g * .14)[..., None], 0, 1).astype(np.float32); F.z = (alto * .0008 + cima * .0004 + torce * .00005 + fibra * .00008 + g * .0010).astype(np.float32); F.r[:] = .94; P.tile('trama', 'trama', (l, h)); return F.assa(ao=.6, raios=(.0025, .008))


FAZ = {'tapete-festa': tapete_festa, 'arvore': arvore, 'pinho': pinho, 'trama': trama}
w, j = (lambda q, *f: ('webp', q, *f)), (lambda q: ('jpeg', q))
GUARDA = {'tapete-festa': dict(heroi=1, a=w(80), n=j(76), o=w(26, 2)), 'arvore': dict(heroi=1, a=w(74), n=w(52), o=w(16, 2)), 'pinho': dict(heroi=1, a=w(80), n=j(66), o=w(28, 2)), 'trama': dict(a=w(58), n=w(54), o=w(24, 4))}
if __name__ == '__main__': of.banca(FAZ, GUARDA, '-2')
