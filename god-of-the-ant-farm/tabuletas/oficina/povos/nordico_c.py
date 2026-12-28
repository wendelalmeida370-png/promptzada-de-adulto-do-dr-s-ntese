# nordico_c: eleven tablets of the Norse — Sleipnir, the runes, Hel, Baldur, Skadi, Sigurd, Nidhogg, the seeress, Ratatoskr, the longship and the relic, the Hammer —
# cut with the gouge of nordico_a (Goiva), and what they needed of their own: dragons (dragao, serpe), light (luz, tinge), an eagle, a squirrel, snow.
#   bash …/py.sh oficina/povos/nordico_c.py hel     (→ arte/cartas/nordico/)
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from nordico_a import *; from nordico_a import _quinas

GELO, GELO_F, GELO_P = '#cfe8ea', '#5f97a8', '#24485a'


# ------------------------------ dragons ------------------------------
def serpe(E, fios, alto=.022, sobe=.014, z=.006, secao=.62, primeiro=1, roda=.7):
    """Bodies woven over and under by themselves. fios: dicts P (its line), w (its widths), cor, and, if wanted: ate (the colour of its end), ventre (the
    belly's colour, on the side lado), pele: 'escama' 'casca' (bark) 'liso', passo (the size of a scale)."""
    F = E.F; T = Trama(F)
    for i, f in enumerate(fios): T.fio('f%03d' % i, liso(E.pts(ab(f['P'], 12) if f.get('macio', 1) else f['P']), .0025), np.multiply(f['w'], E.e), cru=True)
    T.tece(alto=alto, sobe=sobe, secao=secao, primeiro=primeiro); m = T.cheio if E.raiz.clip is None else T.cheio * (E.raiz.clip > .5); d = m > .5
    so = np.pad(m, ((int(.007 * F.py), 0), (int(.004 * F.px), 0)))[:F.ny, :F.nx]
    ro = np.clip(borra(m, .003 * F.px, False, False) * 1.6 + borra(so, .008 * F.px, False, False) * .8, 0, 1) * (1 - m); F.c *= (1 - ro * roda)[..., None]
    F.z = np.where(d, z + T.z, F.z)
    W = T.larg()
    at = np.abs(T.t)
    borda = (1 - at) * W
    t3 = lambda q: q[..., None]
    for i, f in enumerate(fios):
        q = ((T.dono == i) & d).astype(np.float32)
        c = lin(hexa(f['cor']))[None, None]
        p = f.get('passo', .022) * E.e
        la = f.get('lado', 1)
        pl = f.get('pele', 'escama')
        if f.get('ate'): u = np.clip(T.s / T.fios[i]['s'][-1], 0, 1); c = c + (lin(hexa(f['ate'])) - c) * t3(u)
        c = c * t3((1 + F.nu * .16 - .22 * F.grao[0]) * (.62 + .50 * np.sqrt(np.maximum(1 - T.t ** 2, 0))))
        F.c += (c - F.c) * t3(q)
        F.m *= 1 - q
        F.r = np.where(q > .5, .5, F.r)
        cort = lambda k, fu=.0014, al=.75, co=TREVA, q=q: (F.z.__isub__(np.clip(k, 0, 1) * q * fu), F.c.__iadd__((lin(hexa(co)) - F.c) * t3(np.clip(k, 0, 1) * q * al)))
        lin_ = lambda x, l: np.clip(1.25 - np.abs(x) / (l * .5), 0, 1)
        if pl == 'escama':
            v = np.clip((T.t * la - .34) * 40, 0, 1) if f.get('ventre') else 0 * q
            ph = p * .66
            a = T.s / p
            b = T.t * W / ph
            j = np.floor(b + .5)
            x = (a + (j % 2) * .5) % 1 - .5
            h = np.hypot(x * p, (b - j) * ph)
            n = (1 - v) * (borda > W * .10)
            F.z += np.clip(x + .5, 0, 1) * p * .10 * n * q
            F.c *= t3(1 + (np.clip(x + .5, 0, 1) - .5) * .34 * n * q)
            cort(lin_(h - p * .47, p * .13) * (x > -.16) * n, .0016, .72)
            if f.get('ventre'):
                F.c += (lin(hexa(f['ventre'])) * t3(.72 + .4 * np.sqrt(np.maximum(1 - T.t ** 2, 0))) - F.c) * t3(v * q * .95); cort(lin_(((T.s / (p * .8)) % 1 - .5) * p * .8, p * .13) * v, .0016, .7)
                cort(lin_((T.t * la - .34) * W, p * .14), .0018, .8)
        if pl == 'casca':
            r = np.random.default_rng(i + 5)
            for k in np.linspace(-.72, .72, f.get('sulcos', 5)):
                fa, am = r.uniform(0, 6), r.uniform(.03, .09)
                cort(lin_((T.t - k - am * np.sin(T.s / E.e * 26 + fa)) * W, W * .085 + .0006) * (.5 + .5 * np.sin(T.s / E.e * 9 + fa * 3) > .16), .0016, .62)
    F.c *= t3((1 - T.junta(.006) * .75 * d) * (1 - np.clip(at - .82, 0, 1) * 2.4 * m)); return T


def dente_(L, x, y, h, w, cor='#f1e6c8', curva_=.12, **k):
    """A fang from its root at (x, y), h long (minus: downward)."""
    s = np.sign(h); a = abs(h); P = [(x - w / 2, y), (x - w * .34 + curva_ * a * .2, y + s * a * .45), (x + curva_ * a, y + s * a), (x + w * .36, y + s * a * .42), (x + w / 2, y)]
    k.setdefault('sobre', .012); return L.peca(cv(P, 5), (cor, '#b08d58', (x, y + s * a), (x, y)), alto=w * .5, larg=w * .5, jeito='redondo', roda=.45, escuro=.4, **k)


def dragao(L, cor='#4a6b3a', costas='#2a4428', ventre='#cdb878', boca=.35, olho=('#ffe07a', '#d8741c'), z=None, chifres=True, barba=True, meio=None, lingua=True, crista='#a8412a',
        fumo=False):
    """The head of a dragon in profile, looking to +x: its nape at the origin, one unit to its nose; the lip curls back over itself, as on the prows. boca: how wide the
    jaws stand, in radians; meio(): what is laid between them."""
    J = np.array([.22, -.10]); gb = lambda P: mo.poe(np.asarray(P, float) - J, J[0], J[1], -boca); esc = mix(cor, TREVA, .45)
    if chifres:
        for P, w, c in (([(.02, .20), (-.16, .42), (-.44, .52), (-.66, .42)], .13, costas), ([(-.04, .12), (-.26, .26), (-.52, .26), (-.70, .10)], .12, crista),
                ([(-.08, .0), (-.30, .06), (-.52, -.02), (-.62, -.18)], .10, costas)):
            L.mecha(P, [w * .9, w * 1.1, w * .8, w * .4, w * .05], c, 2, z=z, alto=.05)
    if boca > .02:
        L.peca(np.vstack([cv([(.05, -.10), (.30, .02), (.62, .05), (.92, .06)], 4), gb([(.92, -.14), (.5, -.16), (.1, -.20)])]), '#4a1013', z=z, alto=.0, jeito='plano', roda=0)
        [dente_(L, x, .02, -.09, .05, '#d9c79c', 0) for x in (.56, .67, .78)]
        if lingua: L.mecha(gb([(.20, -.14), (.46, -.06), (.72, -.10), (.92, .0), (1.10, -.02), (1.18, .06)]), [.09, .10, .085, .06, .012], '#c8402c', 1, alto=.035)
    inf = gb(np.vstack([ab([(-.14, -.10), (.10, -.13), (.34, -.120), (.60, -.115), (.80, -.105), (.94, -.085), (1.00, -.045)], 6),
            ab([(1.045, -.075), (1.04, -.16), (.96, -.225), (.78, -.245), (.56, -.265), (.34, -.335), (.10, -.375), (-.12, -.34), (-.22, -.22)], 6)]))
    pi_ = L.peca(inf, (cor, esc, (.4, -.12), (.4, -.45)), z=z, alto=.10, larg=.08)
    with L.dentro(pi_):
        L.tinta(gb(cv([(1.0, -.17), (.78, -.205), (.56, -.225), (.34, -.285), (.1, -.32), (-.2, -.28), (-.2, -.5), (1.0, -.4)], 6)), ventre, .92, .006)
        L.risco([gb(ab([(x, -.20 - (.75 - x) * .13), (x - .03, -.26 - (.75 - x) * .14), (x - .07, -.32 - (.75 - x) * .14)], 4)) for x in np.linspace(.0, .84, 9)],
                [.006, .014, .008], .0014, .6, '#5a3f1c')
        L.risco(gb(ab([(.10, -.165), (.40, -.165), (.70, -.155), (.95, -.130)], 6)), [.006, .018, .008], .0016, .7)
    [dente_(L, *gb([(x, -.125)])[0], h, .062) for x, h in ((.50, .09), (.66, .11), (.90, .20))]
    if meio: meio()
    [dente_(L, x, .015, -h, w) for x, h, w in ((.46, .08, .055), (.60, .11, .065), (.74, .09, .055), (.93, .24, .085))]
    if barba:
        for P, w in (([(.02, -.36), (-.06, -.52), (-.02, -.66)], .09), ([(.18, -.38), (.12, -.54), (.18, -.66)], .085), ([(-.16, -.28), (-.28, -.42), (-.28, -.56)], .09)):
            L.mecha(gb(P), w, crista, 1, alto=.04)
    sup = np.vstack([ab([(-.16, -.14), (.06, -.135), (.24, -.10), (.36, -.03), (.52, .025), (.70, .035), (.86, .020), (.97, .025)], 6),
            ab([(1.065, .070), (1.095, .165), (1.055, .270), (.965, .320), (.885, .300), (.845, .235)], 6), ab([(.76, .185), (.64, .175), (.53, .225), (.44, .320),
                (.32, .370), (.16, .350), (.02, .300), (-.14, .27), (-.24, .16), (-.24, .0)], 6)])
    p = L.peca(sup, (costas, cor, (.3, .36), (.42, .02)), z=z, alto=.16, larg=.09, sobre=.02)
    with L.dentro(p):
        for i in range(5):
            for j in range(4):
                x, y = -.17 + i * .075 + .037 * (j % 2), -.08 + j * .085
                L.risco(ab([(x - .03, y + .040), (x + .022, y + .02), (x + .022, y - .02), (x - .03, y - .040)], 4), [.005, .014, .005], .0013, .6)
        L.risco(ab([(.28, -.055), (.40, .035), (.56, .088), (.74, .092), (.90, .078), (1.03, .110)], 6), [.006, .022, .020, .008], .0022, .85)
        L.risco(mo.espiral(.972, .215, .080, .018, pi * 1.15, -1.25, 26), [.010, .026, .026, .012], .0024, .9)
        L.risco([ab([(x, .125), (x + .022, .155), (x + .012, .195)], 4) for x in (.60, .67, .74, .81)], [.005, .015, .005], .0014, .65)
    L.peca(cv([(.175, .125), (.265, .245), (.375, .240), (.505, .125), (.370, .085)], 6), '#120b0a', alto=.012, larg=.02, sobre=.002, roda=.2)
    L.peca(cv([(.215, .137), (.280, .213), (.365, .208), (.462, .130), (.360, .104)], 6), (olho[0], olho[1], (.335, .165), .115), alto=.030, larg=.03, asp=.22, luz=.2, sobre=.004, roda=.0)
    L.tinta(cv([(.330, .212), (.352, .160), (.330, .102), (.308, .160)], 5), '#0b0707', 1); L.tinta(bola(.372, .186, .014, n=12), '#ffffff', 1)
    L.mecha([(.135, .150), (.205, .285), (.330, .312), (.455, .235), (.575, .130)], [.045, .080, .085, .060, .02], mix(cor, ventre, .38), 1, alto=.06, sobre=.012); return p


def verme(L, cor, costas, ventre, boca=.4, olho=('#f2ff9a', '#8fc22a'), z=None, gengiva='#6d2a4a', meio=None, juba=True):
    """Nidhogg's own head, in profile to +x (nape at the origin, one unit to its beak): a long gaunt skull, knobs along its ridge, one horn whole and one broken, needles for teeth, old scars."""
    J = np.array([.10, -.12])
    gb = lambda P: mo.poe(np.asarray(P, float) - J, J[0], J[1], -boca)
    esc = mix(cor, TREVA, .45)
    OS = '#d8c8a4'
    if juba:
        for i, (P, w) in enumerate((([(-.10, .16), (-.34, .24), (-.58, .16), (-.78, .24)], .10), ([(-.14, .02), (-.38, .04), (-.60, -.06), (-.80, -.02)], .11), ([(-.12, -.14), (-.32, -.20), (-.50, -.34), (-.68, -.34)], .10))):
            L.mecha(P, [w, w * 1.1, w * .7, w * .06], (gengiva, costas)[i % 2], 2, z=z, alto=.05)
    h = L.fio(ab([(.02, .24), (-.16, .40), (-.42, .50), (-.74, .50), (-.96, .40)], 8), [.15, .13, .10, .06, .008], '#8a7a6a', z=z, alto=.07, cai=.4)
    with L.dentro(h): L.risco([ab([(x, .22 + .28 * t), (x + .035, .34 + .24 * t), (x + .02, .50 + .12 * t)], 4) for x, t in ((-.06, .1), (-.16, .35), (-.27, .6), (-.38, .8), (-.50, .9), (-.62, .9))], .020, .0016, .7)
    L.peca(np.vstack([cv([(.02, -.10), (.30, .0), (.62, .03), (.98, .0)], 4), gb([(.95, -.10), (.5, -.14), (.1, -.20)])]), '#2a0c14', z=z, alto=.0, jeito='plano', roda=0)
    L.fio(ab([(.10, -.10), (.30, -.040), (.55, .000), (.80, -.010), (1.0, -.035)], 6), .055, gengiva, alto=.03, sobre=.004)
    [dente_(L, x, -.005, -h_, w) for x, h_, w in ((.34, .10, .040), (.43, .15, .042), (.52, .11, .040), (.61, .17, .044), (.70, .12, .040), (.79, .19, .046), (.88, .13, .040))]
    if meio: meio()
    j = L.peca(gb(np.vstack([ab([(-.16, -.10), (.10, -.14), (.34, -.135), (.60, -.120), (.80, -.095), (.93, -.040)], 6), ab([(.985, .01), (1.0, -.08), (.93, -.150), (.76, -.180), (.56, -.200), (.34, -.255),
            (.10, -.320), (-.12, -.33), (-.24, -.20)], 6)])), (cor, esc, (.4, -.12), (.4, -.45)), z=z, alto=.09, larg=.07)
    with L.dentro(j):
        L.tinta(gb(cv([(1.0, -.115), (.76, -.145), (.56, -.165), (.34, -.215), (.1, -.27), (-.2, -.26), (-.2, -.5), (1.0, -.4)], 6)), ventre, .92, .006)
        L.risco([gb(ab([(x, -.15 - (.75 - x) * .12), (x - .03, -.21 - (.75 - x) * .13), (x - .07, -.28 - (.75 - x) * .13)], 4)) for x in np.linspace(-.05, .84, 11)], [.005, .013, .007], .0014, .6, '#3f3040')
    [dente_(L, *gb([(x, -.125 + .05 * (x > .75))])[0], h_, w) for x, h_, w in ((.40, .09, .038), (.50, .13, .040), (.60, .09, .038), (.70, .15, .042), (.81, .10, .038), (.92, .17, .042))]
    p = L.peca(np.vstack([ab([(-.16, -.14), (.06, -.125), (.24, -.075), (.42, .0), (.60, .030), (.80, .015), (.96, -.015), (1.055, -.125)], 6), ab([(1.115, -.02), (1.095, .100), (1.0, .165), (.86, .165),
            (.70, .140), (.57, .170), (.48, .255), (.38, .300)], 6), ab([(.24, .285), (.12, .325), (.0, .275), (-.13, .275), (-.25, .16), (-.25, .0)], 6)]), (costas, cor, (.3, .32), (.42, .02)), z=z, alto=.15,
            larg=.085, sobre=.02)
    with L.dentro(p):
        L.barro(cv([(.02, .12), (.20, .07), (.30, .0), (.12, -.06), (-.04, .0)], 5), -.07, .04, .55); L.barro(cv([(.52, .13), (.70, .10), (.90, .11), (.90, .06), (.62, .055)], 5), -.045, .025, .4)
        for i in range(4):
            for k in range(4): x, y = -.20 + i * .070 + .034 * (k % 2), -.07 + k * .090; L.risco(ab([(x - .028, y + .038), (x + .020, y + .02), (x + .020, y - .02), (x - .028, y - .038)], 4), [.005, .014, .005], .0013, .6)
        for P in ([(.30, .265), (.37, .20), (.40, .02)], [(.36, .275), (.425, .19), (.455, .05)], [(.66, .150), (.70, .10), (.69, .04)]): L.risco(ab(P, 5), [.006, .020, .005], -.0012, .8, mix(ventre, '#ffffff', .3))
        L.risco(ab([(1.055, .080), (1.0, .105), (.945, .085)], 5), [.012, .036, .012], .0022, .95)
    for i, (x, y, r) in enumerate(((-.02, .275, .040), (.12, .315, .046), (.24, .290, .040), (.60, .160, .026), (.70, .148, .030), (.80, .156, .026), (.90, .168, .024))):
        L.peca(bola(x, y, r, n=18), mix(cor, ventre, .30), alto=.05, sobre=.004)
    # the stump of the broken horn
    L.peca([(.105, .25), (.060, .330), (.020, .402), (.040, .398), (.046, .430), (.086, .396), (.104, .404), (.150, .350), (.200, .285), (.215, .25)], ('#a8957e', '#6a5a50', (.09, .4), (.16, .26)), alto=.055, sobre=.01, larg=.05)
    L.peca([(.026, .398), (.044, .392), (.050, .422), (.086, .390), (.102, .396), (.120, .378), (.092, .368), (.050, .376)], OS, alto=.012, sobre=.003, roda=.2)
    L.risco([ab([(.066, .330), (.110, .350), (.158, .338)], 4), ab([(.092, .290), (.145, .308), (.195, .290)], 4)], .018, .0016, .75)
    # a small sunk eye under a bone of a brow, the bone of the cheek
    L.peca(cv([(.285, .110), (.350, .185), (.430, .175), (.500, .085), (.400, .070)], 6), '#0c0708', alto=.008, larg=.02, sobre=.001, roda=.3)
    o = L.peca(cv([(.320, .115), (.365, .160), (.425, .150), (.468, .092), (.395, .088)], 6), (olho[0], olho[1], (.39, .13), .08),
            alto=.025, larg=.03, asp=.2, luz=.35, sobre=.003, roda=0)
    L.tinta(cv([(.395, .165), (.408, .125), (.395, .085), (.382, .125)], 5), '#0b0707', 1); L.tinta(bola(.418, .138, .009, n=12), '#ffffff', 1)
    L.mecha([(.235, .145), (.320, .220), (.430, .215), (.545, .090)], [.04, .070, .070, .015], mix(cor, ventre, .40), 1, alto=.06, sobre=.012)
    L.mecha([(.500, .055), (.330, .030), (.140, .020), (-.02, .085)], [.012, .050, .055, .01], mix(cor, ventre, .22), 0, alto=.05, sobre=.006)
    return p


def proa(L, cor='#c4822f', costas='#8a4a20', claro='#efd49a', boca=.42, z=None):
    """The beast of a prow, in profile to +x: plain oak, no scales — a lip rolled into a great spiral, a round eye let in with gold, a row of square teeth, a crest of three coils, a plait along the jaw."""
    J = np.array([.10, -.10])
    gb = lambda P: mo.poe(np.asarray(P, float) - J, J[0], J[1], -boca)
    esc = mix(cor, TREVA, .4)
    VR = '#b8321f'
    for (x, y, r, v), c in zip(((-.30, .36, .17, 1), (-.46, .10, .15, 1), (-.44, -.18, .13, 1)), (VR, '#2f5f7a', VR)):            # (the crest)
        S = np.vstack([ab([(-.02, .16 + .25 * (y - .1)), (x + r * .7, y + r * .9), (x, y + r)], 6)[:-1], mo.espiral(x, y, r, r * .16, pi / 2, 1.35, 30)])
        L.fio(S, [.13, .12, .11, .09, .05], c, z=z, alto=.06, cai=.35)
        L.risco(S, [.012, .018, .008], .0012, .8, claro)
    L.peca(np.vstack([cv([(.0, -.08), (.30, .0), (.62, .02), (.92, .02)], 4), gb([(.92, -.10), (.5, -.12), (.1, -.18)])]), '#3f1310', z=z, alto=.0, jeito='plano', roda=0)
    T = np.vstack([gb(ab([(.15, -.10), (.45, -.02), (.75, -.05), (1.0, .06), (1.17, .05)], 6))[:-1], mo.espiral(*gb([(1.17, .13)])[0], .080, .014, -pi / 2 - boca, 1.3, 22)])
    L.fio(T, [.10, .12, .10, .075, .06, .035], VR, alto=.035, cai=.3)
    j = L.peca(gb(np.vstack([ab([(-.18, -.10), (.10, -.12), (.40, -.115), (.70, -.105), (.94, -.085)], 6), ab([(1.02, -.12), (1.0, -.21), (.86, -.245), (.60, -.260), (.36, -.320), (.10, -.370), (-.14, -.34), (-.26, -.20)], 6)])),
        (cor, esc, (.4, -.12), (.4, -.45)), z=z,
            alto=.10, larg=.07, jeito='redondo')
    with L.dentro(j): L.risco([gb(ab(P, 6)) for P in ([(-.2, -.155), (.10, -.165), (.40, -.160), (.70, -.148), (.97, -.130)], [(-.2, -.300), (.10, -.325), (.36, -.278), (.60, -.220), (.90, -.208)])], .016, .0018, .8)
    xs = np.linspace(.0, .60, 40)
    trancado(L, [(gb(np.stack([xs, -.235 + .070 * (xs - .05) - .034 * np.sin(xs * 21 + f)], 1)), .020, c) for f, c in ((0, OURO_), (pi, claro))], alto=.004, sobe=.003,
        z=float(np.quantile(L.E.F.z[L.E.F.z > .03], .7)) if hasattr(L, 'E') else .05)
    for i in range(6): L.peca(gb(np.array([(-.034, -.01), (-.028, .080), (.028, .080), (.034, -.01)]) + (.42 + .085 * i, -.118 + .003 * i)), OSSO, alto=.03, sobre=.004)
    p = L.peca(np.vstack([ab([(-.20, -.12), (.10, -.10), (.32, -.02), (.52, .030), (.74, .030), (.92, .010)], 6), ab([(1.08, .03), (1.20, .14), (1.19, .30), (1.07, .39), (.93, .36), (.86, .26)], 7), ab([(.74, .215), (.62, .235), (.50, .315),
            (.34, .375), (.14, .365), (-.06, .300), (-.24, .18), (-.28, .02)], 6)]), (cor, mix(cor, costas, .7), (.4, .36), (.4, -.06)), z=z, alto=.15, larg=.08, sobre=.02, jeito='redondo')
    with L.dentro(p):
        L.risco(mo.espiral(1.035, .205, .135, .022, pi * 1.05, -1.6, 40), [.012, .030, .030, .014], .0030, .9)
        L.risco([ab([(-.26, .06), (.0, .01), (.26, .045), (.50, .100), (.74, .105), (.90, .085)], 7), ab([(-.24, .12), (.0, .065), (.18, .085)], 6)], [.006, .022, .020, .008], .0022, .85)
        L.risco([ab([(x, .135), (x + .02, .165), (x + .012, .205)], 4) for x in (.60, .67, .74, .81)], [.005, .015, .005], .0014, .65)
    for i in range(6): L.peca(np.array([(-.036, .02), (-.030, -.085), (.030, -.085), (.036, .02)]) + (.44 + .083 * i, .030 - .004 * i), OSSO, alto=.03, sobre=.004)
    L.peca(bola(.33, .195, .118, n=40), '#241009', alto=.01, sobre=.002, roda=.3)
    L.peca(bola(.33, .195, .104, n=40), OURO_, metal=1, asp=.3, alto=.035, sobre=.004)
    L.peca(bola(.33, .195, .070, n=36), '#fff6e0', alto=.03, asp=.2, sobre=.006, roda=.2)
    L.tinta(bola(.345, .195, .038, n=24), '#140a08', 1); L.tinta(bola(.332, .212, .012, n=12), '#ffffff', 1)
    L.peca(cv([(.02, .25), (-.03, .48), (-.17, .60), (-.20, .40), (-.12, .24)], 6), cor, alto=.07, sobre=.01); L.risco(ab([(-.05, .28), (-.10, .42), (-.15, .53)], 5), [.03, .05, .008], .0020, .85, VR)
    return p


# ------------------------------ an eagle, a flame of ice, a rune ------------------------------
def aguia_(L, cor='#7a4e2a', claro='#efe3c6', bico='#e6a32c', aberto=.0):
    """The head of an eagle in profile, looking to +x: the neck at the origin, one unit to the bill's bend; the feathers in rows."""
    r = np.random.default_rng(6)
    for fila in range(6):
        for i in range(8):
            f = (i + .5 * (fila % 2)) / 7.5
            x, y = -.78 + fila * .17, .46 - f * .98 + fila * .03
            c_ = mix(cor, claro, min(1, fila * .20 + r.uniform(0, .10)))
            Q = L.em(x, y, 1., pi + (f - .45) * .5 + r.normal(0, .06))
            Q.peca(cv([(-.12, .0), (.0, .085), (.16, .075), (.27, .0), (.16, -.075), (.0, -.085)], 5), (c_, mix(c_, TREVA, .30), (.0, 0), (.26, 0)), alto=.035, larg=.06, sobre=.003, cai=.25)
            Q.risco([(-.05, 0), (.24, 0)], [.012, .004], .001, .55)
    baixo = np.vstack([ab([(.50, -.06), (.72, -.08), (.90, -.13)], 5), ab([(.88, -.20), (.70, -.21), (.50, -.17)], 5)])
    L.peca(mo.poe(baixo - [.5, -.1], .5, -.1, -aberto), mix(bico, TREVA, .25), alto=.05)
    c = L.peca(cv([(-.10, -.26), (-.12, .20), (.06, .42), (.30, .45), (.50, .34), (.58, .16), (.55, -.02), (.42, -.16), (.18, -.28)], 6), claro, alto=.13, larg=.10)
    with L.dentro(c):
        [L.risco(ab([(x + .03, y + .03), (x - .03, y), (x + .01, y - .035)], 4), [.006, .016, .006], .001, .5, '#8a7450') for x,
                y in ((-.02, .10), (.05, .22), (.08, .0), (.16, .32), (.02, -.12), (.17, -.12), (.28, .37), (.30, -.10))]
    L.peca(np.vstack([ab([(.50, .30), (.70, .32), (.90, .24), (1.03, .06), (1.04, -.16)], 6), ab([(.96, -.09), (.84, -.045), (.66, -.06), (.50, -.05)], 5)]),
            (mix(bico, '#fff2b0', .35), mix(bico, '#8a4a10', .35), (.7, .32), (.8, -.1)), alto=.12, larg=.08, asp=.4)
    L.risco(ab([(.47, -.055), (.66, -.02), (.84, -.01), (.95, -.06)], 5), [.008, .018, .006], .0016, .7); L.tinta(bola(.62, .15, .030, .018, .3), '#3a200c', .9)
    L.peca(bola(.36, .17, .095, n=22), '#1a100c', alto=.01, roda=.2)
    L.peca(bola(.365, .17, .075, n=22), ('#ffd84a', '#e08a1a', (.35, .19), .09), alto=.03, asp=.2)
    L.tinta(bola(.375, .165, .038, n=16), '#0a0706', 1)
    L.tinta(bola(.355, .195, .016, n=10), '#ffffff', 1)
    L.mecha([(.14, .20), (.26, .325), (.42, .285), (.54, .185)], [.05, .085, .075, .02], mix(claro, cor, .45), 1, alto=.05, sobre=.012)


MARCAS = [[np.array(p, float) * [.62, .96] + [.22, .5] for p in S] for S in SIGNOS]      # (the marks of nordico_a, their foot at y 0)


def marca(L, i, w=.10, cor=TREVA, fundo=.0022, k=.9): """An invented mark, cut: height 1 at the origin."""; L.risco([np.array(p, float) for p in MARCAS[i % len(MARCAS)]], w, fundo, k, cor, (0, 0))


def cristal(E, x, y, a, l, w, cores=('#eef9f8', '#6ea9b8'), z=.004, alto=.010, seed=0):
    """A shard of ice from its foot at (x, y), going the way a: a ridge down its middle, one face light and one dark."""
    L = E.em(x, y, 1., a - pi / 2); P = [(-w * .5, 0), (-w * .46, l * .74), (-w * .06, l), (w * .44, l * .66), (w * .5, 0)]
    p = L.peca(P, (cores[1], cores[0], (0, 0), (0, l)), z=z, alto=alto, larg=w * .5, jeito='chanfro', asp=.26, grao=.25, luz=.2, escuro=.45, cai=.25)
    with L.dentro(p):
        L.tinta([(w * .02, -.01), (-w * .06, l), (w, l), (w, -.01)], '#2f6478', .34, .002)
        L.risco([(w * .02, 0), (-w * .06, l * .98)], [.002, .004, .002], .0006, .8, '#f4ffff')
        L.risco([(-w * .30, l * .1), (-w * .26, l * .6)], .0022, .0006, .45, '#ffffff')


# ------------------------------ staves ------------------------------
def vara(E, x, y, comp, w, g, sinais, z, acesa=0, cor=('#edcb8c', '#b98246'), cai=.5, topo=1):
    """A split stave: flat-cut wood between two edges of bark, its end grain showing (topo: at which end), bold marks cut across it. comp, w: its length and breadth."""
    L = E.em(x, y, w, g)
    h = comp / w / 2
    r = np.random.default_rng(int(abs(x) * 1000 + abs(y) * 77))
    n = 9
    X = np.linspace(-h, h, n)
    c = np.vstack([np.stack([X, .50 + r.normal(0, .028, n)], 1), np.stack([X, -.50 + r.normal(0, .028, n)], 1)[::-1]])
    L.peca(cv(c, 4), '#4a2f20', z=z, alto=.24, larg=.18, jeito='redondo', cai=cai)
    i = np.stack([X, .34 + r.normal(0, .02, n)], 1); j = np.stack([X, -.34 + r.normal(0, .02, n)], 1)
    p = L.peca(np.vstack([ab(i, 4), ab(j, 4)[::-1]]), (cor[0], cor[1], (0, .3), (0, -.4)), z=z + .003, alto=.20, larg=.10, jeito='chanfro', grao=1.6, luz=.08)
    with L.dentro(p):
        for d in (-.20, -.04, .15): L.risco(ab([(-h, d), (-h * .3, d + .05), (h * .4, d - .03), (h, d + .02)], 8), [.01, .028, .01], .0007, .35, '#7a4a22')
    L.peca(bola(h * topo, 0, .16, .40, n=26), '#f0d8a4', z=z + .004, alto=.06, larg=.05, jeito='redondo', escuro=.5)
    [L.risco(_soma_oval(h * topo, a), .022, .0007, .6, '#8a5a2c') for a in (.7, .4)]
    m = len(sinais)
    for q, s in enumerate(sinais): signo(L.em((q - (m - 1) / 2) * 2 * h / m * .84 - .10 * topo, 0, .50, 0), s, .17, '#8f2418', acesa=acesa)
    return p


def _soma_oval(x, k): return np.array(bola(x, 0, .16 * k, .40 * k, n=22))[list(range(22)) + [0]]


# ------------------------------ the ten ------------------------------
def hel():
    """Hel on her throne of ice: half her face alive, half of it dark blue; the hound at her knee, the gate behind, a cold light in her open hand."""
    E = goiva('#33535f', 61, 5, '#0f1a22', .14, frincha='#0a1016'); luz(E, .40, .64, .30, '#9fd8e0', .8, .10)
    for x in (.045, .115, .185, .255, .545, .615, .685, .755):
        E.fio([(x, .14), (x, .92)], .016, '#1a222b', z=.002, alto=.007, cai=.3)
        E.peca([(x - .013, .875), (x, .915), (x + .013, .875)], '#1a222b', z=.003, alto=.006)
    for y in (.40, .56, .72):
        E.fio([(-.02, y), (.82, y)], .020, '#232c36', z=.004, alto=.008, cai=.3)
        [E.peca(bola(x, y, .012, n=14), '#59646e', alto=.007, asp=.36) for x in (.045, .115, .185, .255, .545, .615, .685, .755)]
    for a, l, w in ((.16, .33, .085), (.94, .33, .085), (.24, .40, .090), (.86, .40, .090), (.33, .43, .095), (.77, .43, .095), (.42, .46, .100), (.67, .46, .100), (.545, .50, .110)):
        cristal(E, .40 + cos(a * pi) * .04, .40, a * pi, l, w)
    for s in (-1, 1): [cristal(E, .40 + s * x, -.03, pi / 2 - s * g, l, .085, z=.006) for x, l, g in ((.35, .30, .10), (.29, .36, .02))]
    MA, VI = '#2b2440', '#6d2142'
    m = E.peca(cv([(.40, .475), (.265, .445), (.165, .375), (.115, .22), (.085, .06), (.06, -.03), (.74, -.03), (.715, .06), (.685, .22), (.635, .375),
            (.535, .445)], 8), MA, z=.012, alto=.026, larg=.07, cai=.4)
    with E.dentro(m):
        E.dobra([ab([(.40 + s * a, .40), (.40 + s * b, .20), (.40 + s * c, -.03)], 6) for s in (-1, 1) for a, b, c in ((.10, .15, .17), (.15, .21, .25), (.19, .26, .32))], .032, .018, .34)
    g = E.peca(cv([(.335, .45), (.465, .45), (.480, .25), (.515, -.03), (.285, -.03), (.320, .25)], 6), VI, z=.016, alto=.016, larg=.05)
    E.dobra([ab([(x, .24), (x * 1.05 - .02, .10), (x * 1.12 - .048, -.03)], 5) for x in (.365, .40, .435)], .022, .012)
    for s in (-1, 1): faixa_(E, ab([(.40 + s * .070, .44), (.40 + s * .084, .25), (.40 + s * .122, -.03)], 6), .026, PRATA, 'losango', MA, metal=1, asp=.33)
    faixa_(E, ab([(.330, .235), (.40, .222), (.470, .235)], 5), .034, PRATA, 'zigue', VI, metal=1, asp=.33)
    H = E.em(.40, .495, .285); CL, PR = '#e9dcb4', '#1b2136'
    for s, c in ((-1, CL), (1, PR)):
        cabeleira(H, [[(s * .04, 1.02), (s * .34, .93), (s * (.45 + .03 * i), .58), (s * (.47 + .05 * i), .12), (s * (.42 + .07 * i), -.30),
                (s * (.44 + .08 * i), -.70 - .05 * i)] for i in (3, 2, 1, 0)], [.10, .17, .18, .16, .12, .015], c, 3, alto=.075, seed=5, cor2='#fff6da' if s < 0 else '#4a5f8a')
    H.peca(cv([(-.17, .20), (.17, .20), (.18, -.10), (.28, -.20), (-.28, -.20), (-.18, -.10)], 5), PELE['clara'], z=.022, alto=.09)
    q = rosto(H, .0, pele=PELE['clara'], pelo='#6b5636', olho='#4f8f9c', mulher=True, boca='seria', z=.027)
    geada = [(.02 + dx, y) for dx, y in zip((.0, .050, -.015, .040, -.030, .020, -.022, .045, -.012, .030, -.030, .040, -.018, .025, -.01, .030, .0), np.linspace(1.08, -.30, 17))]
    meia = np.vstack([geada, [(.8, -.30), (.8, 1.08)]])
    cara = [(0, 1.0), (.17, .975), (.285, .88), (.330, .74), (.330, .58), (.308, .42), (.255, .26), (.165, .105), (.085, .025), (0, 0)]
    with H.dentro([cv(esp(cara), 6), cv([(-.17, .20), (.17, .20), (.18, -.10), (.28, -.20), (-.28, -.20), (-.18, -.10)], 5)]): tinge(H, meia, '#3f7fca', .97, .004, .47)
    with H.dentro([cv(esp(cara), 6)]):                                    # (the dead half has its own bones: the cheek fallen in, the edge of the bone over it, the eye sunk)
        H.barro(q(cv([(.150, .40), (.235, .43), (.265, .33), (.205, .20), (.130, .24)], 5)), -.075, .034, .28)
        H.barro(q(ab([(.095, .435), (.190, .455), (.300, .505)], 6)), .055, .014)
        H.barro(q(bola(.165, .545, .105, .080)), -.055, .030, .45)
        H.barro(q(cv([(.02, .70), (.20, .74), (.27, .66), (.15, .645), (.03, .64)], 5)), .035, .016)
        H.risco([q(ab(P, 6)) for P in ([(.115, .445), (.20, .415), (.285, .46)], [(.07, .13), (.13, .20), (.21, .17)])], [.004, .018, .004], .0018, .7, '#16305c')
        H.risco(ab(geada, 1), [.012, .016, .012], -.0018, .9, '#dff4ff')
    with H.dentro(meia):
        c = q([(.165, .532)], .01)[0]
        H.tinta(bola(*c, .085, .060), '#9fe6ff', .35, .03)
        H.tinta(bola(*c, .046), '#0c1c30', 1)
        H.tinta(bola(*c, .037), '#dff8ff', 1, asp=.2)
        H.tinta(bola(*c, .013), '#0a1420', 1)
        H.risco([q(ab([(x0, y0), (x0 + .03, y0 - .05), (x0 + .01, y0 - .11)], 4)) for x0, y0 in ((.22, .34), (.265, .40), (.09, .80), (.15, .84))], [.004, .012, .004], .0010, .55, '#0f2a4a')
    pelos(E, cv([(.40, .455), (.30, .475), (.205, .435), (.170, .375), (.235, .355), (.325, .385), (.40, .385), (.475, .385), (.565, .355), (.630, .375),
            (.595, .435), (.50, .475)], 6), '#98a2aa', .030, .062, lambda x, y: -pi / 2 + (x - .40) * 3.2, z=.027, alto=.016, seed=3, cor2='#e9eef0')
    for s, c in ((-1, CL), (1, PR)):
        cabeleira(H, [[(s * .01, .985), (s * .20, .945), (s * .32, .78), (s * .385, .56), (s * .43, .30)],
                [(s * .02, 1.03), (s * .24, 1.01), (s * .40, .86), (s * .465, .60), (s * .50, .34)]], [.06, .13, .13, .11, .03], c, 3, alto=.07, vario=.05, cor2='#fff6da' if s < 0 else '#4a5f8a')
    for i in range(7):                                                  # (the crown: seven points of silver, the tallest in the middle)
        f = (i - 3) / 3.
        x, y = f * .345, .895 - .085 * f * f
        h = (.36, .24, .30, .20)[abs(i - 3)]
        g_ = -f * .34
        H.peca(mo.poe([(-.052, 0), (-.030, h * .45), (0, h), (.030, h * .45), (.052, 0)], x, y, g_), PRATA, metal=1, asp=.28, alto=.05, larg=.05, jeito='chanfro', escuro=.4, sobre=.02)
    H.fio(ab([(-.385, .800), (-.20, .872), (0, .895), (.20, .872), (.385, .800)], 8), .085, PRATA, metal=1, asp=.30, alto=.04, sobre=.03)
    [H.peca(bola(x, y, r, n=16), c, alto=.035, asp=.16, luz=.35, sobre=.004) for x, y, r, c in ((0, .895, .040, '#58c8e8'), (-.20, .870, .026, '#c23a5a'), (.20, .870, .026, '#58c8e8'))]
    lobo(E.em(.680, .115, .315, -.03, True), '#26242e', '#8a4038', .38, '#ff9a3a', juba=1.1, seed=6)
    AZ = '#4a86bf'; braco(E, (.575, .395), (.705, .275), (.635, .235), (.115, .098, .070), MA, z=.028, alto=.024, barra=PRATA); luz(E, .52, .16, .16, '#7fd8ff', .35, .08)
    W = np.array([.655, .232]); antebraco(E, (.735, .285), (.690, .250), (.090, .080), MA, None, z=.040); dorso(E.em(*W, .080, .28, True), AZ, .20, z=.044)
    pelos(E, cv([(.580, .218), (.640, .232), (.720, .232), (.715, .212), (.590, .200)], 6), '#4a3038', .018, .040, lambda x, y: 1.75 + (x - .64) * 5, z=.050, alto=.007, seed=12, cor2='#8a5a5c')
    braco(E, (.225, .395), (.095, .250), (.170, .245), (.115, .098, .068), MA, z=.028, alto=.024, barra=PRATA); mao(E.em(.190, .262, .076, -.05), PELE['clara'], (.10, .05, .08, .2), .15, .95)
    chama(E, .196, .335, .175, .062, ('#2f8fb8', '#8fdcf0', '#f2ffff'), 1., z=None, alto=.010); luz(E, .196, .42, .17, '#8fe6ff', .75, .07); return acaba_entalhe(E, .42, viva=1.15)


def baldur():
    """Baldur, whom nothing will hurt: the light is his own; spears and axes bend round him, weave themselves a ring and flower. Only the mistletoe comes straight."""
    E = goiva('#18244c', 71, 5, '#0a0f24', .10, frincha='#05070f'); C = np.array([.40, .585]); R0 = np.array([.40, .455])
    raios_(E, *C, 26, .10, .56, .036, '#e8b048', .55, .08, .003); luz(E, *C, .27, '#ffe9a8', .95, .22, 1.8); r = np.random.default_rng(5)
    for i in range(26):                                                     # (the light leaves him in ribbons, long and short)
        a = i * 2 * pi / 26 + .05
        l = (.30, .262)[i % 2]
        Q = [C + u * np.array([cos(a + g), sin(a + g)]) for u, g in ((.13, 0), (.13 + (l - .13) * .4, .06), (.13 + (l - .13) * .8, -.04), (l, .03))]
        E.mecha(Q, [.034, .036, .028, .004], ('#f6cf62', '#f08f30')[i % 2], 1, z=.003, alto=.006)
    E.peca(bola(*C, .185, n=72), ('#fff6cf', '#f5bf46', tuple(C), .20), z=.004, alto=.006, larg=.04, jeito='redondo')
    TU, OU, PE_ = '#2c69b4', '#f0c24a', PELE['clara']
    # the body: a blue tunic sown with gold, a short cloak of cream on the shoulders
    t = E.peca(cv([(.40, .440), (.300, .425), (.205, .375), (.170, .27), (.215, .16), (.190, -.03), (.610, -.03), (.585, .16), (.630, .27), (.595, .375), (.500, .425)],
            8), TU, z=.010, alto=.030, larg=.07, cai=.4)
    with E.dentro(t):
        for i in range(12):
            for j in range(9):
                x, y = .14 + .052 * i + .026 * (j % 2), .39 - .052 * j
                E.tinta([(x, y + .013), (x + .009, y), (x, y - .013), (x - .009, y)], OU, .9)
                E.tinta(bola(x + .026, y, .0032, n=10), '#dfe8f6', .8)
        E.dobra([ab([(.40 + a, .17), (.40 + a * 1.2, .08), (.40 + a * 1.4, -.03)], 5) for a in (-.13, -.075, -.02, .04, .10, .15)], .026, .016, .32)
        E.dobra([ab([(.30, .40), (.33, .31), (.39, .25)], 5), ab([(.51, .40), (.48, .31), (.43, .25)], 5)], .024, .012, .25)
    faixa_(E, [(.40, .36), (.40, .22)], .046, OURO_, 'losango', VERM, metal=1, asp=.33)
    faixa_(E, ab([(.205, .195), (.40, .172), (.595, .195)], 6), .036, '#7a3a24', 'pontos', OURO_, sobre=.006)
    E.ouro(bola(.40, .176, .027, n=30), z=.030, alto=.010, larg=.012, jeito='redondo')
    E.risco(mo.espiral(.40, .176, .019, .004, .3, 1.7), .0036, .0014, .85)
    # the head: young, a short beard, the eyes half shut, at peace
    H = E.em(.40, .452, .290, .045); LO = '#f0b94e'
    cabeleira(H, [[(x * .05, 1.02), (x * .34, .93), (x * (.45 + .03 * i), .58), (x * (.46 + .05 * i), .20), (x * (.40 + .08 * i), -.06), (x * (.52 + .08 * i), -.17)]
            for x in (-1, 1) for i in (2, 1, 0)], [.10, .16, .18, .15, .12, .015], LO, 3, alto=.075, seed=5, cor2='#fff3c0')
    H.peca(cv([(-.19, .22), (.19, .22), (.20, -.06), (.29, -.15), (-.29, -.15), (-.20, -.06)], 5), PE_, z=.022, alto=.09)
    q = rosto(H, .16, pele=PE_, pelo='#d59a38', olho='#4a93c8', boca='sorri', bigode=0, sobr=.75, z=.026, arregala=.92, zanga=-.35, meia=.50, olhar=(.0, -.03))
    barba_jovem(H, q, '#dfa440')
    for s in (-1, 1):                                                       # (two short locks for a moustache)
        H.mecha(q([(s * .015, .300), (s * .080, .292), (s * .150, .245), (s * .175, .215)]), [.030, .050, .036, .008], '#e2a844', 2, alto=.035, sobre=.006)
    cabeleira(H, [[(.03, .985), (-.17, .945), (-.31, .78), (-.38, .56), (-.42, .32)], [(.05, .985), (.23, .945), (.36, .78), (.41, .56), (.44, .34)],
            [(.02, 1.02), (-.20, 1.01), (-.38, .86), (-.45, .62), (-.49, .36)], [(.06, 1.02), (.27, 1.0), (.42, .84), (.47, .60), (.50, .38)]],
            [.06, .13, .13, .11, .03], LO, 3, alto=.07, vario=.05, cor2='#fff3c0')
    H.fio(ab([(-.34, .795), (-.12, .860), (.10, .865), (.30, .83), (.38, .78)], 8), .040, OURO_, metal=1, asp=.3, alto=.03, sobre=.03)
    for i in range(5): folha_de_louro(H, (-.27 + .10 * i, .845 + .03 * (1 - abs(i - 2) / 2)), 1.25 - .10 * i, .115)
    # one hand on his heart, the other open: he asks for nothing
    braco(E, (.550, .372), (.632, .235), (.500, .272), (.112, .094, .064), TU, z=.025, alto=.024, barra=OURO_)
    dorso(E.em(.440, .300, .062, -.22, True), PE_)
    braco(E, (.250, .372), (.150, .240), (.172, .372), (.112, .094, .064), TU, z=.025, alto=.024, barra=OURO_)
    mao(E.em(.176, .395, .072, .16), PE_, (.0, .05, .10, .18), .17, .9)
    # the ring: six shafts that came for him, each bent away, over one and under the next
    R, A = .322, .021; F_ = []; N = 6
    for i in range(N):
        t0 = i * 2 * pi / N + .30; T = np.linspace(0, 1, 60); a = t0 + T * 2.32
        rr = R + (1 if i % 2 else -1) * A * np.cos((a - .30) * 3) + .10 * suave(.86, 1.0, T) * 0 + .16 * (1 - suave(0, .20, T)) + .020 * suave(.9, 1, T)
        F_.append((np.stack([R0[0] + rr * np.cos(a), R0[1] + rr * np.sin(a)], 1), .0150, ('#a8683a', '#c08a4a', '#8a4a34')[i % 3]))
    trancado(E, F_, alto=.007, sobe=.010, z=.026)
    for i, (P, w, c) in enumerate(F_):
        d = P[-1] - P[-5]; g = atan2(d[1], d[0]); p = P[-1]
        for k_ in (16, 27, 38, 48):                                         # (buds and leaves all along)
            s = (-1) ** (k_ + i)
            n = P[k_] - R0
            n = n / np.hypot(*n) * s
            b = P[k_] + n * .008
            L = E.em(*b, .044, atan2(n[1], n[0]) + .5 * s)
            L.peca(cv([(0, 0), (.45, .28), (1.05, .05), (.50, -.22)], 5), ('#7fb04a', '#4c8a3a')[k_ % 2], z=.032, alto=.16, larg=.25, cai=.3)
            L.risco([(.08, 0), (.85, .04)], [.03, .06, .01], .001, .55, '#25461c')
        L = E.em(*p, (.105, .098)[i % 2], g - pi / 2)
        if i % 2 == 0:
            L.peca(cv([(0, 1.0), (.22, .42), (.14, .05), (.05, -.12), (-.05, -.12), (-.14, .05), (-.22, .42)], 5), '#c8d2d8', z=.034, alto=.07, larg=.14, jeito='folha',
                    asp=.26)
            L.risco([(0, .0), (0, .80)], [.03, .04, .01], .001, .5, '#4a545c')
        else:
            L.peca(cv([(-.10, -.20), (.12, -.12), (.30, -.42), (.62, -.62), (.76, .0), (.62, .60), (.32, .36), (.12, .22), (-.10, .28)], 5), '#b4bec6', z=.034, alto=.10,
                    larg=.12, asp=.28, luz=.3)
            L.fio(ab([(.64, -.56), (.755, .0), (.64, .55)], 6), .07, '#f2f6f8', alto=.0, asp=.24, roda=.2)
            L.risco(mo.espiral(.36, .0, .15, .03, .4, 1.6), .035, .0008, .85, '#4a545c')
        u = p - R0; u = u / np.hypot(*u)
        flor_(E, *(p + np.array([-u[1], u[0]]) * -.004), .034, ('#fdf6e6', '#f7a9a0', '#ffe08a')[i % 3], '#e8892a', 6, i)
        flor_(E, *(P[-9] + u * .016), .022, ('#ffe08a', '#fdf6e6', '#f7a9a0')[i % 3], '#c8542a', 5, i + .4)
    # the mistletoe, alone, near to us: straight as a dart, and cold
    V, VF = ('#c4f4cf', '#3f9a78'), '#0c3a34'
    a0 = np.array([.660, .015])
    b0 = np.array([.468, .218])
    d = b0 - a0
    g = atan2(d[1], d[0])
    lg = np.hypot(*d)
    luz(E, *(b0 - d * .35), .12, '#8ff0cf', .50, .05)
    L = E.em(*a0, lg, g)
    L.peca([(-.30, -.034), (-.30, .034), (.70, .020), (1.02, 0), (.70, -.020)], ('#e6ffe6', '#6fc09a', (1, 0), (0, 0)), z=.040, alto=.05, larg=.04, jeito='chanfro', cai=.5)
    for x, s, l, h in ((.20, 1, .40, .62), (.20, -1, .42, .55), (.44, 1, .36, .70), (.44, -1, .34, .62), (.66, 1, .24, .60), (.66, -1, .24, .55)):
        Q = L.em(x, .012 * s, l, s * h)
        p = Q.peca(cv([(0, 0), (.30, .14), (.75, .20), (1.05, .06), (.92, -.10), (.45, -.14)], 6), (V[1], V[0], (0, -.15), (.6, .2)), z=.043, alto=.10, larg=.16, cai=.55)
        Q.risco(ab([(.05, 0), (.5, .03), (.95, .03)], 5), [.015, .045, .01], .0012, .75, VF)
    for x, y in ((.205, .055), (.225, -.050), (.445, .050), (.462, -.040), (.250, .012)):
        L.peca(bola(x, y, .042, n=18), ('#ffffff', '#b8d8cc', (x - .01, y + .012), .05), z=.050, alto=.05, asp=.18, luz=.3, cai=.4)
    return acaba_entalhe(E, .6, vinheta=.12)


def barba_jovem(H, q, cor, n=13):
    """The short beard of a young man: soft locks from the ear along the jaw, all combed towards the chin."""
    H.peca(q(cv(esp([(0, .150), (.09, .165), (.19, .22), (.30, .42), (.352, .47), (.342, .30), (.27, .13), (.15, .0), (0, -.045)]), 6)), mix(cor, TREVA, .28), alto=.05)
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        f = i / (n - 1) * 2 - 1
        a, s = abs(f), 1 if f >= 0 else -1
        x, y = .335 * a ** .8, .150 + .30 * a ** 2.2
        P = [(s * x, y + .02), (s * (x * 1.01 + .010), y - .09), (s * x * .90, y - .17), (s * (x * .70 + .010), y - .205 - .02 * (1 - a))]
        H.mecha(q(P), [.040, .072, .060, .010], mix(cor, ('#ffe2a0', '#8a4f1c')[i % 2], .22), 2, alto=.045, sobre=.004)


def folha_de_louro(L, p, a, c, cor=OURO_):
    """A leaf of beaten gold on a headband: its root at p, going the way a, c long."""
    Q = L.em(*p, c, a); Q.ouro(cv([(0, 0), (.45, .24), (1.05, 0), (.45, -.24)], 5), cor, alto=.14, larg=.24, sobre=.10); Q.risco([(.1, 0), (.9, 0)], .05, .001, .6)


def neve_(E, P, z, cor=('#f4f6f4', '#9db4cc'), alto=.014, **k):
    ys = np.asarray(P)[:, 1]
    return E.peca(P, (cor[1], cor[0], (0, ys.min() + .05), (0, ys.max())), z=z, alto=alto, larg=.030, jeito='redondo', grao=.4, asp=.5, **k)


def skadi():
    """Skadi of the skis: she comes down the mountain with the bow drawn across the moon, the wolf beside her, the fjord far below."""
    E = goiva('#3c4f8c', 81, 5, '#8d6fa6', .12, frincha='#1c2448'); LU = (.640, .640); luz(E, *LU, .30, '#fff0c8', .5, .10)
    E.peca(bola(*LU, .148, n=72), ('#fffbe6', '#e6d6a4', (LU[0] - .04, LU[1] + .05), .20), z=.002, alto=.008, larg=.05, jeito='redondo')
    [E.tinta(bola(LU[0] + a, LU[1] + b, r, n=24), '#cdbb8c', .55, .006) for a, b, r in ((.03, -.05, .030), (-.03, .03, .022), (.06, .04, .018), (-.07, -.05, .016))]
    for x, y, r in ((.20, .86, .004), (.27, .79, .003), (.35, .87, .005), (.43, .82, .003), (.50, .88, .004), (.21, .70, .003), (.055, .66, .004), (.13, .60, .003), (.44, .73, .003)):
        E.peca(mo.poe([(r * 2.6 * (1 if i % 2 == 0 else .3) * cos(i * pi / 4), r * 2.6 * (1 if i % 2 == 0 else .3) * sin(i * pi / 4)) for i in range(8)], x, y), '#fff6da', alto=.003, roda=.2)
    E.peca([(.30, .20), (.42, .36), (.48, .32), (.56, .42), (.62, .37), (.70, .47), (.76, .41), (.83, .48), (.83, .15)], '#4a4f86', z=.003, alto=.008, larg=.03, jeito='redondo')
    [E.tinta([(x, y), (x - .035, y - .042), (x - .012, y - .030), (x + .006, y - .050), (x + .035, y - .038)], '#e9ecf4', .95, .001) for x, y in ((.42, .355), (.56, .415), (.70, .465))]
    E.peca([(.36, .10), (.44, .245), (.83, .275), (.83, .05)], '#2f3f74', z=.005, alto=.003, jeito='plano')
    [E.fio(ab([(.64 - w, y), (.64, y + .003), (.64 + w, y)], 5), [.002, .007, .002], '#f4e6b8', z=.007, alto=.003) for y,
            w in ((.255, .10), (.238, .075), (.222, .085), (.206, .05), (.190, .06), (.174, .035))]
    enc = lambda x: .395 - .43 * x + .02 * np.sin(x * 9)
    xs = np.linspace(-.03, .83, 30)
    neve_(E, np.vstack([np.stack([xs, enc(xs) + .055 * (xs < .2) * (.2 - xs) * 5], 1), [(.83, -.03), (-.03, -.03)]]), .008, cai=.3)
    for x, y, h in ((.048, .440, .20), (.128, .398, .13)):                 # (pines bent under the snow)
        for i in range(4):
            f = i / 4.
            w = h * (.36 - .22 * f)
            yy = y + h * f * .72
            E.peca(cv([(x, yy + h * .36), (x + w * .5, yy + h * .10), (x + w, yy - .010), (x, yy + .012), (x - w, yy - .010), (x - w * .5, yy + h * .10)], 5),
                    '#20415a', z=.012 + i * .001, alto=.009, cai=.2)
            E.peca(cv([(x, yy + h * .36), (x + w * .42, yy + h * .13), (x + w * .1, yy + h * .13), (x - w * .3, yy + h * .10), (x - w * .4, yy + h * .15)], 5),
                    '#eef3f6', alto=.005, sobre=.002, roda=.3)
    for x, y, r_, v in ((.17, .165, .050, 0), (.30, .070, .060, 0), (.075, .060, .050, 1), (.47, .010, .045, 0)):      # (drifts the wind has rolled up)
        nuvem(E, x, y, r_, '#e4edf6', bool(v), z=.012, alto=.008, cor2='#b4c4dc')
    PE, RO = '#e8dcc4', '#8c2f3e'; LB = '#7f8896'
    # the wolf runs with her, on the far side
    for P, w in (([(.590, .220), (.660, .165), (.735, .150), (.772, .128)], .050), ([(.560, .200), (.625, .125), (.690, .105), (.722, .078)], .054)):
        S = ab(P, 8); E.peca(tubo(S, np.linspace(w, .026, len(S))), LB, z=.011, alto=.014, cai=.3); x, y = S[-1]
        E.peca(cv([(x - .018, y + .012), (x + .010, y + .016), (x + .030, y - .004), (x + .020, y - .018), (x - .016, y - .012)], 5), '#dfe3e4', z=.013, alto=.010, larg=.012, cai=.3)
    pelos(E, cv([(.300, .300), (.420, .330), (.560, .315), (.640, .260), (.600, .180), (.480, .200), (.340, .220)], 7), LB, .028, .060, pi + .15, z=.012, alto=.020, seed=5, cor2='#dfe3e4')
    lobo(E.em(.590, .262, .185, -.20), '#8d95a2', '#eef0ee', .22, '#ffb52e', juba=1.0, seed=9)
    g = -.40
    u, v = np.array([cos(g), sin(g)]), np.array([-sin(g), cos(g)])
    pe = np.array([.330, .262])
    P_ = lambda a, b: tuple(pe + u * a + v * b)
    for d, z in ((.030, .012), (.0, .020)):
        E.fio(ab([P_(-.36, d), P_(0, d - .003), P_(.30, d), P_(.40, d + .022), P_(.445, d + .070)], 8), [.016, .024, .024, .018, .010], '#c2512e', z=z, alto=.009, cai=.45)
        E.risco(ab([P_(-.33, d), P_(0, d - .003), P_(.30, d), P_(.39, d + .020)], 8), .003, .001, .8, '#f1d9a0')
    for a, b, k in ((-.13, .012, .9), (-.19, .022, 1.2), (-.255, .030, 1.0), (-.225, .058, .8), (-.30, .062, .9), (-.165, .050, .6), (-.345, .040, 1.1)):
        x, y = P_(a, b)
        E.peca(bola(x, y, .024 * k, .020 * k, n=18), '#f4f8fa', z=.022, alto=.012, grao=.3, roda=.35)
        E.risco(mo.espiral(x, y, .014 * k, .003, a * 9, 1.1, 12), [.001, .003, .002], .0010, .5, '#8aa2c0')
    [E.peca(bola(*P_(a, b), .005, n=8), '#ffffff', z=.022, alto=.004, roda=.3) for a, b in ((-.12, .055), (-.20, .092), (-.26, .098), (-.31, .108), (-.15, .080))]
    # her legs: the crouch of one who comes down fast — two knees bent, the boots bound to the skis
    CL_ = '#6a3f2c'
    for (a, b, c), z in ((((.375, .425), (.525, .358), (.452, .262)), .020), (((.305, .425), (.462, .372), (.362, .282)), .027)):
        L = ab([a, tuple(np.array(a) * .45 + np.array(b) * .55 + (.004, .012)), b], 10); E.peca(tubo(L, np.linspace(.130, .098, len(L))), CL_, z=z, alto=.026, cai=.45)
        d = np.array(c) - b; S = np.linspace(np.array(b), np.array(c), 14); m_ = E.peca(tubo(S, np.linspace(.098, .066, 14)), CL_, z=z + .003, alto=.024, cai=.35)
        E.dobra([ab([(b[0] - .055, b[1] + .030), (b[0] - .030, b[1] + .002), (b[0] - .040, b[1] - .024)], 5), ab([(b[0] - .085, b[1] + .036), (b[0] - .062, b[1] + .008)], 4)], .020, .012, .34)
        c = np.array(c)
        pelos(E, cv([c + d * -.30 + (-.036, .010), c + d * -.30 + (.040, .004), c + (.040, -.004), c + (-.036, .004)], 5), '#d8c8a8', .020, .040, -pi / 2 - .3, z=z + .006, alto=.014, seed=6,
                                  cor2='#8a6a48')
        E.peca(cv([c + (-.044, .020), c + (.030, .012), c + (.072, -.022), c + (.112, -.048), c + (.092, -.066), c + (.020, -.040), c + (-.048, -.010)], 6), '#4a2a20', z=z + .006, alto=.018, larg=.03, cai=.4)
        E.risco([[tuple(c + (.004 + .024 * i, .016 - .014 * i)), tuple(c + (.018 + .024 * i, -.042 - .010 * i))] for i in range(3)], .0055, -.0010, .9, '#f1d9a0')
    for x, y, l in ((.02, .235, .13), (.05, .165, .10), (.015, .100, .15), (.09, .045, .09), (.12, .195, .07)):   # (the wind's ribbons on the snow)
        P = ab([(x, y), (x + l * .4, y - l * .30), (x + l * .8, y - l * .40), (x + l, y - l * .62)], 6); E.risco(P, [.001, .005, .001], .0016, .55, '#8aa2c0'); E.risco(P + (0, -.012), [.001, .003, .001], .0010, .4, '#8aa2c0')
    # the coat of furs flies behind her
    E.peca(cv([(.315, .575), (.215, .545), (.120, .475), (.055, .455), (.105, .420), (.06, .375), (.155, .385), (.195, .330), (.265, .385), (.345, .42)], 7), RO, z=.018, alto=.018, cai=.35)
    E.dobra([ab([(.30, .55), (.20, .49), (.10, .445)], 5), ab([(.31, .52), (.22, .43), (.15, .395)], 5), ab([(.32, .48), (.26, .41), (.21, .35)], 5)], .024, .014)
    pelos(E, cv([(.335, .605), (.415, .600), (.455, .535), (.460, .470), (.450, .425), (.38, .405), (.290, .400), (.255, .44), (.275, .53)], 7), PE, .030, .056,
            -pi / 2 - .35, z=.024, alto=.022, seed=4, cor2='#a8886a', cai=.35)
    faixa_(E, ab([(.268, .462), (.36, .452), (.458, .474)], 6), .030, COURO, 'pontos', OURO_, sobre=.006)
    # her head, the hood thrown back, the braid flying
    H = E.em(.385, .610, .210, .06); CA = '#2b211f'
    tranca(H, [(-.30, .62), (-.62, .70), (-.95, .55), (-1.28, .66), (-1.55, .54)], [.20, .22, .19, .13], CA, z=.030, fita_=OURO_, alto=.07, cor2='#5a4a48')
    H.peca(cv([(-.20, .42), (.12, .20), (.12, .0), (-.05, -.06), (-.28, .0)], 5), PELE['media'], z=.028, alto=.06)
    cabeleira(H, [[(.10, 1.0), (-.15, 1.03), (-.36, .92), (-.44, .72), (-.36, .55)], [(.15, .98), (-.12, .96), (-.32, .80), (-.40, .60), (-.30, .45)]],
            [.10, .19, .20, .18, .05], CA, 3, z=.029, alto=.08, seed=3, cor2='#5a4a48')
    perfil(H, PELE['media'], CA, olho='#4fa0c8', mulher=True, boca='seria', z=.030, zanga=.6, olhar=.01)
    cabeleira(H, [[(.27, .90), (.05, 1.02), (-.20, .96), (-.36, .74), (-.38, .58)], [(.28, .85), (.12, .93), (-.08, .86), (-.24, .70), (-.34, .60)],
            [(.27, .80), (.14, .84), (.0, .76), (-.12, .64), (-.30, .60)]], [.06, .13, .15, .13, .05], CA, 3, alto=.07, seed=4, cor2='#6a5856')
    H.fio(ab([(.335, .775), (.12, .815), (-.12, .76), (-.36, .64)], 8), .075, '#c2512e', alto=.03, sobre=.03)
    H.risco(ab([(.32, .778), (.12, .815), (-.12, .76), (-.35, .645)], 8), .020, .001, .9, '#f1d9a0')
    cabeleira(H, [[(-.30, .60), (-.36, .40), (-.30, .20), (-.36, .02)], [(-.20, .58), (-.25, .36), (-.18, .14), (-.24, -.02)]], [.12, .17, .14, .02], CA, 3, alto=.06, cor2='#6a5856')
    pelos(H, cv([(-.58, .16), (-.36, .24), (-.05, .14), (.24, .02), (.22, -.22), (-.25, -.28), (-.58, -.10)], 6), '#efe6d2', .10, .22, lambda x, y: -pi / 2 - .5 + x * 1.2, z=.034, alto=.08,
          seed=8, cor2='#b09a78')
    # the bow, the arrow, the arms
    M, D = np.array([.640, .570]), np.array([.458, .574]); braco(E, (.425, .535), (.530, .530), tuple(M - (.030, .004)), (.090, .078, .056), '#54423a', z=.026, alto=.020, barra=OCRE)
    B = [(.622, .805), (.636, .748), (.670, .666), (.655, .570), (.658, .475), (.606, .398), (.580, .350)]
    E.fio([B[0], tuple(D)], .0040, '#f4ead0', z=.036, alto=.003)
    E.fio([B[-1], tuple(D)], .0040, '#f4ead0', z=.036, alto=.003)
    E.fio(ab(B, 10), [.012, .020, .026, .020, .012], '#a8592a', z=.036, alto=.011, cai=.35)
    [anel(E, p, t, .032, .020) for p, t in (((.664, .636), 1.9), ((.658, .505), 1.4))]
    E.fio([tuple(D), (.770, .563)], .0075, '#e8cf9a', z=.038, alto=.005, pontas=(0, 0))
    E.peca([(.800, .562), (.762, .579), (.772, .563), (.762, .547)], '#dfe7ec', z=.039, alto=.006, larg=.01, jeito='chanfro', asp=.25)
    [E.mecha([(.480 + i * .013, .573), (.470 + i * .013, .573 + s * .012), (.455 + i * .013, .573 + s * .018)], [.006, .010, .003], '#c2512e', 1, z=.039, alto=.004) for i in range(3) for s in (-1, 1)]
    punho(E.em(M[0] + .012, M[1], .062, .05), PELE['media'], braco=pi, dorso=True)
    braco(E, (.330, .535), (.222, .580), tuple(D - (.030, -.004)), (.088, .076, .056), '#6a5448', z=.032, alto=.024, barra=OCRE)
    punho(E.em(D[0] - .005, D[1], .058, .1), PELE['media'], braco=pi + .05)
    return acaba_entalhe(E, viva=1.18)


def moedas(E, P, n, seed=1, r=.017, z=.010):
    """Gold heaped along an outline: coins lying every way, a ring, a cup between them."""
    rr = np.random.default_rng(seed)
    via = mo.via(np.asarray(P, float), True)
    b = np.asarray(P).min(0), np.asarray(P).max(0)
    k = 0
    while k < n:
        x, y = rr.uniform(b[0][0], b[1][0]), b[1][1] - (b[1][1] - b[0][1]) * k / n
        k += 1
        if not via.contains(float(x), float(y)): continue
        q, a, s = rr.uniform(.35, 1), rr.uniform(0, 3.14), r * rr.uniform(.8, 1.25)
        E.ouro(bola(x, y, s, s * q, a, n=20), mix(OURO_, '#b5741c', rr.uniform(0, .45)), z=z, alto=.006, larg=s * .3, jeito='redondo', cai=.35)
        E.risco(np.vstack([bola(x, y, s * .62, s * q * .62, a, n=16)]), .0018, .0006, .6, '#6d430f')


def sigurd():
    """Sigurd in the pit: over him the belly of Fafnir, wound about his gold; the sword goes up; on their twig two birds talk of it."""
    E = goiva('#5b3a22', 91, 4, '#1d120d', .10)
    luz(E, .42, .30, .30, '#ffb45a', .5, .05)
    E.peca([(-.03, .56), (.83, .56), (.83, .93), (-.03, .93)], ('#c4752e', '#6d2a1c', (.45, .60), .42), z=.002, alto=.003, jeito='plano', roda=0)
    r = np.random.default_rng(2)
    moedas(E, [(-.03, .50), (-.03, .66), (.10, .72), (.30, .67), (.55, .69), (.83, .62), (.83, .50)], 150, 3)
    VE, VC, BE = '#4f7d42', '#23482c', '#e0c987'
    # the pit's walls, its lip
    for s in (-1, 1):
        X = lambda x: .40 + s * (x - .40)
        E.peca(np.vstack([[(X(.83), -.03)], [(X(.83), .53)], ab([(X(.80), .535), (X(.715), .52), (X(.690), .44), (X(.720), .32), (X(.685), .20), (X(.725), .08),
                (X(.70), -.03)], 6)]), ('#7a4e2c', '#3a2415', (X(.69), .4), (X(.83), .3)), z=.010, alto=.018, larg=.04, cai=.45)
        [E.peca(cv(np.array([(-.030, .0), (-.012, .024), (.022, .018), (.030, -.006), (.004, -.022)]) * k + (X(x), y), 5), '#8d7a62', alto=.010, sobre=.002,
                cai=.3) for x, y, k in ((.765, .42, 1.1), (.755, .24, .8), (.780, .13, 1.2), (.748, .33, .6))]
    # the dragon: three coils across the window, the belly low over the pit
    serpe(E, [dict(P=[(.86, .90), (.70, .86), (.52, .79), (.30, .80), (.13, .72), (.09, .60), (.20, .520), (.42, .500), (.62, .515), (.745, .585), (.735, .70),
            (.62, .745), (.50, .70), (.40, .62), (.30, .655), (.33, .74)], w=[.07, .11, .14, .155, .165, .175, .185, .190, .185, .170, .15, .125, .10, .075, .05,
            .01], cor=VE, ate=VC, ventre=BE, lado=1, passo=.030)], .026, .018, .014)
    for x, y, a in ((.215, .885, 1.9), (.335, .885, 1.6), (.455, .872, 1.35), (.565, .885, 1.2)):
        E.mecha([(x, y - .035), (x + cos(a) * .03, y - .035 + sin(a) * .04), (x + cos(a - .5) * .06, y - .035 + sin(a - .5) * .07)], [.05, .04, .006], '#b5452a', 1, z=.020, alto=.010)
    dragao(E.em(.262, .762, .335, -.30), VE, VC, BE, .40, z=.034, crista='#b5452a')
    [E.fio(np.vstack([ab([(.585 + .012 * i, .690 - .03 * i), (.640, .700 - .055 * i), (.690, .665 - .05 * i)], 6)[:-1], mo.espiral(.690, .640 - .05 * i, .025, .005, pi / 2, -1.2, 16)]), [.010, .022, .020, .008], c, z=.030, alto=.006)
     for i, c in ((1, '#cfd8b0'), (0, '#e9edcb'))]
    # the hero, looking up; the sword he drives with both hands
    TU = '#b23a2c'; malha(E, cv([(.12, -.03), (.135, .10), (.185, .185), (.285, .225), (.385, .190), (.450, .09), (.47, -.03)], 7), .017, '#a4abb0', '#33383e', z=.018, alto=.026)
    faixa_(E, ab([(.205, .200), (.300, .100), (.420, .035)], 6), .036, COURO, 'pontos', OURO_, sobre=.004)
    H = E.em(.268, .205, .262, .62); CA = '#9c5a26'; H.peca(cv([(-.22, .42), (.12, .20), (.10, -.06), (-.05, -.20), (-.34, -.05)], 5), PELE['media'], z=.030, alto=.07)
    cabeleira(H, [[(-.05, .98), (-.34, .90), (-.48 - .03 * i, .62), (-.50 - .04 * i, .28), (-.46 - .06 * i, .02 - .03 * i),
            (-.36 - .10 * i, -.16 + .02 * i)] for i in (3, 2, 1, 0)], [.12, .18, .18, .15, .10, .015], CA, 3, z=.026, alto=.075, seed=5, cor2='#d89a52')
    perfil(H, PELE['media'], CA, olho='#4f94b8', boca='grita', bigode=.0, zanga=1., z=.032); barba_perfil(H, CA, .20, .03, 8)
    cabeleira(H, [[(.27, .92), (.05, 1.03), (-.20, .98), (-.38, .78), (-.46, .50)], [(.27, .86), (.10, .92), (-.10, .84), (-.28, .66), (-.40, .40)],
            [(.25, .80), (.10, .82), (-.04, .72), (-.16, .56), (-.24, .30)]], [.06, .14, .16, .14, .04], CA, 3, alto=.075, seed=4, cor2='#d89a52')
    H.fio(ab([(.33, .765), (.12, .80), (-.12, .76), (-.40, .66)], 8), .055, OURO_, metal=1, asp=.3, alto=.03, sobre=.03)
    S = np.array([.560, .165])
    L = E.em(*S, .285, .27)
    lamina(L, .92, .125, '#dfe8ec', z=.034)
    luz(E, .487, .425, .075, '#ffe9a8', .8, .10)
    braco(E, (.375, .150), (.470, .030), tuple(S + (-.028, -.018)), (.110, .095, .070), mix(TU, TREVA, .22), z=.028, alto=.022, barra=OCRE)
    braco(E, (.200, .130), (.330, -.015), tuple(S + (-.040, .036)), (.120, .100, .070), TU, z=.036, alto=.024, barra=OCRE)
    for P in ([(.340, .195), (.400, .190), (.440, .130), (.410, .085), (.345, .120)], [(.120, .090), (.150, .185), (.235, .205), (.290, .160), (.272, .085), (.195, .045)]):
        malha(E, cv(P, 6), .017, '#b4bbc0', '#33383e', z=.040, alto=.022, larg=.035)
    punho(E.em(S[0] + .006, S[1] - .024, .064, .27), PELE['media'], braco=pi + .5); punho(E.em(S[0] - .006, S[1] + .022, .064, .27), PELE['media'], braco=pi + .15)
    # the twig and its two birds
    E.fio(ab([(.83, .205), (.755, .190), (.690, .160), (.625, .170)], 7), [.022, .017, .012, .006], '#6d4a2c', z=.036, alto=.008, cai=.4)
    [E.peca(mo.poe(cv([(0, 0), (.02, .010), (.042, 0), (.02, -.010)], 5), x, y, a), '#7c9a4a', z=.038, alto=.005, cai=.3) for x, y, a in ((.630, .170, 2.6), (.655, .160, -1.9), (.735, .180, -1.2))]
    for x, y, k, vi, c, d in ((.757, .190, .150, True, '#d8792c', '#f6e6c0'), (.672, .160, .135, True, '#3f7fb0', '#f0d9a8')):
        B_ = E.em(x, y, k, .10, vi)
        [B_.fio([(a, .18), (a, .0)], .05, '#4a3420', z=.038, alto=.03) for a in (-.05, .08)]
        [B_.mecha([(-.28, .36), (-.62, .20 + dy), (-.85, .10 + dy)], [.12, .13, .05], mix(c, TREVA, .25), 1, z=.038, alto=.04) for dy in (.05, -.03)]
        B_.peca(cv([(-.38, .36), (-.22, .66), (.02, .82), (.10, 1.02), (.30, 1.08), (.44, .94), (.40, .70), (.36, .42), (.14, .16), (-.18, .16)], 6), c, z=.038, alto=.16, cai=.4)
        B_.tinta(cv([(.40, .80), (.36, .42), (.14, .16), (.02, .30), (.20, .60)], 5), d, .95, .03)
        B_.peca(cv([(-.30, .48), (-.05, .66), (.10, .50), (-.05, .34), (-.42, .26)], 5), mix(c, TREVA, .30), alto=.06, sobre=.01)
        B_.peca([(.42, 1.0), (.66, .96), (.43, .90)], '#f0b02e', alto=.05, z=.044)
        B_.peca([(.42, .88), (.60, .74), (.38, .80)], '#d8901e', alto=.04, z=.044)
        B_.tinta(bola(.29, .93, .055, n=14), '#ffffff', 1)
        B_.tinta(bola(.30, .93, .034, n=12), '#0d0a0a', 1)
    return acaba_entalhe(E, .6, vinheta=.12)


def runas():
    """The seeress throws the staves: they turn in the air out of her two open hands and fall on the white cloth; the great one lands before us, burning, and lights her face."""
    E = goiva('#231a2e', 91, 5, '#0d0a12', .10, frincha='#050308'); PE_ = '#cf9468'; RO = '#7c1f2a'
    # smoke of herbs in the dark behind her, woven
    trancado(E, [(ab([(-.04, .52), (.06, .66), (.02, .80), (.14, .93)], 12), .036, '#4b3b5c'), (ab([(-.04, .70), (.10, .68), (.10, .82), (-.02, .93)], 12), .024, '#6a5478'),
            (ab([(.84, .52), (.74, .66), (.78, .80), (.66, .93)], 12), .036, '#4b3b5c'), (ab([(.84, .70), (.70, .68), (.70, .82), (.82, .93)], 12), .024, '#6a5478')],
            alto=.005, sobe=.005, z=.003)
    # her: a dark dress, a shawl, a kerchief
    E.peca(cv([(.40, .60), (.27, .575), (.15, .50), (.09, .36), (.10, .18), (.70, .18), (.71, .36), (.65, .50), (.53, .575)], 8), '#3a2440', z=.008, alto=.022, larg=.06, cai=.4)
    H = E.em(.400, .585, .270, -.03)
    x_ = E.peca(cv([(.40, .565), (.30, .60), (.19, .53), (.13, .40), (.25, .385), (.40, .36), (.55, .385), (.67, .40), (.61, .53), (.50, .60)], 8), RO, z=.014, alto=.020,
            larg=.05, cai=.35)
    with E.dentro(x_):
        E.dobra([ab(P, 5) for P in ([(.28, .58), (.25, .50), (.27, .41)], [(.33, .57), (.33, .49), (.37, .40)], [(.52, .58), (.55, .50), (.53, .41)],
            [(.47, .57), (.47, .49), (.43, .40)])], .026, .014, .34)
    H.peca(cv([(-.18, .20), (.18, .20), (.19, -.04), (.27, -.12), (-.27, -.12), (-.19, -.04)], 5), PE_, z=.022, alto=.09)
    H.peca(cv([(0, 1.10), (-.30, 1.02), (-.50, .78), (-.55, .44), (-.52, .14), (-.40, .02), (.40, .02), (.52, .14), (.55, .44), (.50, .78), (.30, 1.02)], 6), mix(RO, TREVA, .45),
            z=.018, alto=.10, larg=.12)
    q = rosto(H, .10, pele=PE_, pelo='#b9b2a8', olho='#d9a53a', mulher=True, boca='seria', idade=1., sobr=1.1, nariz=1.35, z=.024, olhar=(.0, -.016), arregala=1.12)
    cabeleira(H, [[(x * .05, .90), (x * .22, .84), (x * .34, .70), (x * .40, .52), (x * .40, .30), (x * .43, .16)] for x in (-1, 1)], [.04, .10, .10, .09, .07, .01], '#b9b2a8', 3,
            alto=.05, cor2='#f0ebe0')
    # the kerchief's front fold and its knot
    for x in (-1, 1):
        d = H.peca(cv([(x * -.02, 1.12), (x * -.02, .92), (x * .20, .87), (x * .37, .70), (x * .445, .46), (x * .43, .20), (x * .36, .02), (x * .52, .03), (x * .585, .30),
                (x * .56, .66), (x * .42, .96), (x * .20, 1.10)], 6), RO, alto=.075, larg=.09, sobre=.01, cai=.3)
        with H.dentro(d): H.dobra([ab([(x * .06, 1.06), (x * .32, .92), (x * .47, .64), (x * .51, .30)], 6), ab([(x * .10, .97), (x * .30, .84), (x * .43, .58)], 5)], .06, .05, .3)
    faixa_(H, ab([(-.425, .52), (-.355, .73), (-.20, .885), (0, .935), (.20, .885), (.355, .73), (.425, .52)], 8), .062, OCRE, 'pontos', RO, sobre=.02)
    # the cloth, seen from low: white, deep folds, a red border that says nothing
    Y0 = .275; top = ab([(-.05, Y0 - .02), (.10, Y0 + .012), (.27, Y0 - .004), (.42, Y0 + .012), (.58, Y0 - .006), (.72, Y0 + .012), (.85, Y0 - .02)], 8)
    m = E.peca(np.vstack([top, [(.85, -.05), (-.05, -.05)]]), ('#8fa0c8', '#f4f3f0', (0, -.04), (0, .24)), z=.020, alto=.012, larg=.04, jeito='redondo', cai=.0, grao=.3)
    with E.dentro(m):
        E.tinta(mo.fita(top + [0, -.026], .022), '#a22c22', .95); E.tinta(mo.fita(top + [0, -.041], .004), '#2d4a78', .95); P = top[4::6] + [0, -.026]
        [E.tinta(bola(*c, .0062, n=14), '#f4e2b0', .95) for c in P]
        E.dobra([ab(P, 6) for P in ([(.02, .20), (.10, .13), (.13, .02), (.22, -.04)], [(.78, .21), (.70, .14), (.69, .04), (.60, -.04)], [(.22, .22), (.27, .17), (.26, .11)],
                [(.60, .22), (.55, .18), (.57, .12)], [(.33, -.04), (.40, .02), (.50, .0), (.56, -.04)])], .026, .020, .30)
    luz(E, .41, .135, .22, '#ffb24a', .75, .16)
    # those in the air, each at its height, near ones larger
    vara(E, .400, .505, .165, .046, 1.05, (2, 0), .030, topo=-1); vara(E, .285, .425, .185, .054, -.62, (1, 3), .034); vara(E, .520, .405, .200, .058, .70, (5, 4), .036)
    vara(E, .395, .318, .215, .062, -.16, (0, 6), .038, topo=-1)
    # her two hands, open: they have just let go
    for vi in (False, True):
        L = E.em(.80, 0, 1, 0, True) if vi else E
        L.peca(tubo(ab([(.165, .485), (.07, .44), (-.03, .37), (-.10, .33)], 8), np.linspace(.13, .15, 25)), RO, z=.018, alto=.026)
        mao(L.em(.082, .408 + .02 * vi, .098, -1.62 - .18 * vi), PE_, (.0, .06, .0, .12), .15, .95, z=.026)
        a, b = np.array([-.08, .375 + .02 * vi]), np.array([.066, .409 + .02 * vi]); m_ = L.peca(tubo(np.linspace(a, b, 12), np.linspace(.125, .096, 12)), RO, z=.030, alto=.030, cai=.3)
        with L.dentro(m_): L.dobra([ab([b + (-.030 - .034 * i, -.05), b + (-.018 - .034 * i, 0), b + (-.034 - .034 * i, .05)], 6) for i in range(3)], .020, .012, .34)
        u = (b - a) / np.hypot(*(b - a)); V = np.linspace(-1, 1, 9)[:, None]; faixa_(L, b - u * .012 + np.array([-u[1], u[0]]) * V * .050 - u * V ** 2 * .012, .026, OCRE, 'pontos', RO)
    # the great one: it burns
    luz(E, .41, .110, .16, '#ff7a1a', .55, .12)
    for x, h, w, g in ((.20, .115, .062, .10), (.30, .155, .070, -.08), (.40, .125, .066, .06), (.50, .175, .074, -.05), (.605, .120, .064, -.12)):
        chama(E, x, .140 + .10 * (x - .4), h, w, ('#e8541c', '#f79a2c', '#ffe07a'), (-1) ** int(x * 10), z=.034, g=g)     # (its fire, licking up from behind)
    vara(E, .405, .108, .560, .118, .10, (1, 5, 0, 4), .042, acesa=1, cor=('#f6cf86', '#a8652a'), cai=.75)
    r = np.random.default_rng(3)
    for i in range(12):                                                     # (sparks: short ribbons that rise from it)
        x = r.uniform(.18, .64)
        y = .19 + r.uniform(0, .13)
        h = r.uniform(.014, .034)
        s = r.choice([-1, 1])
        E.mecha([(x, y), (x + s * .006, y + h * .5), (x - s * .003, y + h)], [.002, .008, .001], ('#ffd86a', '#ff9a2e')[i % 2], 0, z=.040, alto=.003)
    luz(E, .41, .56, .20, '#ff9a3a', .38, .035); luz(E, .41, .112, .13, '#ffd070', .20, .10, 2.4)
    return acaba_entalhe(E, .55, vinheta=.20, poeira=.30)


def nidhogg():
    """Nidhogg in the dark under the world: woven in the roots of the great ash, it bites the living one, and the sap falls like light."""
    E = goiva('#2c2140', 101, 1, '#120b18', .06); luz(E, .50, .40, .30, '#a8e05a', .55, .05)
    RA, RB = '#8d5f34', '#5e3c22'; r = np.random.default_rng(8)
    for x0, x1, w in ((.02, .13, .05), (.22, .05, .04), (.70, .76, .05), (.82, .60, .045), (.34, .40, .035)):
        E.fio(ab([(x0, .93), ((x0 * 2 + x1) / 3 + .03, .62), ((x0 + 2 * x1) / 3 - .03, .30), (x1, -.03)], 8), [w, w * .9, w * .7, w * .4], '#3d2a33', z=.001, alto=.006)
    PT, PC, VN = '#5f5f92', '#2c2c50', '#c4b4b8'
    fios = [dict(P=[(.115, .93), (.10, .76), (.20, .60), (.13, .42), (.24, .26), (.13, .10), (.17, -.04)], w=[.095, .090, .082, .075, .068, .058, .050], cor=RA, ate=RB, pele='casca'),
        dict(P=[(.66, .93), (.71, .80), (.62, .68), (.70, .54), (.655, .40)], w=[.10, .095, .088, .080, .074], cor=RA, ate=RA, pele='casca'), dict(P=[(.655, .40),
            (.60, .26), (.70, .12), (.66, -.04)], w=[.074, .070, .060, .050], cor=RA, ate=RB, pele='casca'),
        dict(P=[(.38, .93), (.44, .80), (.35, .66), (.27, .52), (.36, .32), (.29, .16), (.38, -.04)], w=[.075, .072, .066, .060, .055, .050, .042], cor=RB, ate=RB, pele='casca'),
        dict(P=[(.30, .480), (.16, .54), (.05, .46), (.055, .32), (.18, .185), (.36, .165), (.52, .215), (.65, .175), (.745, .27), (.74, .42), (.735, .60),
            (.62, .775), (.42, .755), (.22, .735), (.06, .66), (.015, .57)],
            w=[.15, .160, .165, .165, .160, .155, .150, .140, .130, .120, .110, .095, .080, .060, .040, .012], cor=PT, ate=PC, ventre=VN, lado=1, passo=.028)]
    serpe(E, fios, .024, .020, .008)
    # the bite: the living root between the jaws
    def raiz():
        P = ab([(.535, .580), (.585, .490), (.640, .400), (.700, .310)], 10); T = np.array([.55, -.83])
        for i in range(9):                                                  # (its splintered end: fibres torn out, each its own way)
            a = -.98 + (i - 4) * .20; q = P[-1] + np.array([.80, .60]) * (i - 4) * .0085; l = (.075, .11, .06, .13, .085, .12, .07, .10, .06)[i]
            E.mecha([q - T * .02, q + np.array([cos(a), sin(a)]) * l * .6, q + np.array([cos(a + .25 * (-1) ** i), sin(a + .25 * (-1) ** i)]) * l], [.016, .013, .001], ('#f0dca0', '#d9b06a', '#fff2c4')[i % 3], 0, alto=.008,
                sobre=.002)
        p = E.fio(P, [.064, .084, .086, .078], '#b57c3e', alto=.022, sobre=.0, cai=.3, pontas=(0, 0))
        with E.dentro(p):
            E.risco([P + (d, d * .6) for d in (-.026, -.010, .008, .024)], [.002, .006, .002], .0020, .7)
            for x, y in ((.585, .515), (.612, .468), (.640, .425), (.665, .378)): E.risco(ab([(x - .020, y + .012), (x, y), (x + .016, y - .002)], 5), [.002, .013, .002], .0040, .9)
    verme(E.em(.215, .485, .520, .03), PT, PC, VN, .44, z=.036, gengiva='#8a3560', meio=raiz)
    for x, y, k in ((.600, .335, 1.25), (.655, .300, .8), (.575, .235, 1.0), (.628, .170, 1.3), (.590, .095, .9), (.650, .065, .7), (.560, .400, .7)):
        E.peca(cv(np.array([(0, .034), (.012, .006), (.010, -.010), (0, -.015), (-.010, -.010), (-.012, .006)]) * k + (x, y), 6),
                ('#fbffc0', '#9fd038', (x - .003, y + .004), .026 * k), z=.044, alto=.012, asp=.16, luz=.25, cai=.4)
    luz(E, .60, .36, .17, '#c8ff6a', .60, .08); luz(E, .61, .15, .10, '#c8ff6a', .5, .04); tinge(E, cv([(-.02, .60), (.10, .74), (.40, .80), (.70, .78), (.80, .62), (.80, .90), (-.02, .90)], 6), '#8fb4ff', .30, .06)
    for x, y, k, i in ((.10, .055, .040, 1), (.44, .055, .036, 4)):
        E.peca(cv(np.array([(-1, -.5), (-.7, .6), (.2, .9), (1, .4), (.9, -.6), (0, -.9)]) * k + (x, y), 5), '#4a4152', z=.022, alto=.014, cai=.4)
    return acaba_entalhe(E, .6, viva=1.20, vinheta=.14)


def morto_(L, cor, esc, z=.012, alto=.09, vira=1):
    """One of the dead, half made of smoke: a long pale face with shut lids and an open mouth, its chin and hair running off in ribbons (one unit: brow to chin)."""
    f = L.peca(cv([(0, .60), (.26, .52), (.36, .26), (.30, -.02), (.20, -.30), (.10, -.50), (0, -.56), (-.12, -.50), (-.21, -.30), (-.30, -.02), (-.36, .26), (-.26, .52)], 6), cor, z=z, alto=alto,
               larg=.14, luz=.25, cai=.3)
    with L.dentro(f):
        for x in (-1, 1):
            L.barro(bola(x * .155, .10, .115, .085), -.07, .035, .55); L.barro(ab([(x * .30, -.02), (x * .20, -.16), (x * .16, -.32), (x * .30, -.32)], 5), -.05, .04, .35)
            L.risco(ab([(x * .06, .085), (x * .15, .045), (x * .25, .095)], 6), [.010, .034, .010], .0016, .85, esc); L.risco(ab([(x * .05, .23), (x * .16, .29), (x * .29, .22)], 6), [.02, .045, .01], -.0010, .45, '#ffffff')
        L.barro(cv([(-.035, .22), (.035, .22), (.075, -.10), (-.075, -.10)]), .10, .03); L.risco([ab([(x * .02, -.115), (x * .07, -.105)], 4) for x in (-1, 1)], .024, .001, .8, esc)
        L.tinta(bola(0, -.29, .075, .115), esc, .95, .012); L.barro(bola(0, -.29, .07, .11), -.05, .02)
    return f


def volva():
    """The seeress brings the staff down with both hands, and where it strikes the light leaps up; her eyes are turned to what is not here, and out of the smoke the dead lean in to answer."""
    E = goiva('#17323c', 111, 5, '#0a141c', .10, frincha='#04080c'); PT = np.array([.415, .108]); FU, FC, FE = '#5b8791', '#b7dcd6', '#12262e'
    luz(E, *PT, .42, '#7fe8c0', .75, .06, 1.5); raios_(E, *PT, 19, .10, .90, .050, '#6fd8b8', .26, .1, .006)
    # the smoke: broad ribbons that plait themselves, and the dead who take shape at their ends
    trancado(E, [(ab(P, 16), w, c) for P, w, c in (([(.30, .08), (.10, .20), (.03, .33), (.13, .44), (.04, .55), (.07, .66)], .038, FU), ([(.33, .10), (.17, .24), (.13, .34), (.02, .43), (.12, .56), (.17, .66)], .030, '#86b4b6'),
            ([(.52, .08), (.72, .18), (.79, .32), (.69, .42), (.78, .52), (.73, .62)], .038, FU), ([(.50, .10), (.65, .22), (.69, .33), (.80, .42), (.70, .54), (.66, .60)], .030, '#86b4b6'),
            ([(.20, .60), (.24, .74), (.14, .82), (.26, .885), (.42, .86), (.56, .885), (.66, .82), (.60, .74), (.66, .62)], .026, '#48737e'))], alto=.007, sobe=.008, z=.003)
    for x, y, k, g, s in ((.105, .665, .200, .22, 1), (.720, .640, .195, -.24, -1), (.085, .335, .160, .30, 1)):
        L = E.em(x, y, k, g)
        for i in range(5):
            a = (i - 2) * .16; L.mecha([(a, .40), (a * 1.8 - s * .10, .74), (a * 1.6 + s * .16, 1.02), (a * 2.6 - s * .05, 1.28)], [.13, .16, .11, .01], (FC, '#8fc0c0', FU)[i % 3], 2, z=.010, alto=.05)
        morto_(L, FC, FE)
    # the high seat: two posts with one beast's head, behind her
    for s in (-1, 1):
        x = .40 + s * .205; E.peca([(x - .030, .02), (x - .027, .40), (x + .027, .40), (x + .030, .02)], '#6d4426', z=.013, alto=.014, larg=.02, jeito='redondo', cai=.4)
        [E.risco(mo.espiral(x, y, .019, .004, s, 1.4 * s), .004, .0014, .8) for y in (.16, .225, .29, .355)]; E.peca(bola(x, .410, .036, n=30), '#8d5a30', z=.014, alto=.02, larg=.03, cai=.4)
        E.risco(mo.espiral(x, .410, .027, .005, 1, 1.6 * s), [.002, .006, .004], .002, .85)
    # the coat: black wool, its hem of white cat's fur, a string of glass
    NG, VE, PE_ = '#262431', '#a83a2c', '#c99a78'
    m = E.peca(cv([(.40, .485), (.300, .455), (.225, .365), (.190, .22), (.150, .06), (.655, .06), (.610, .22), (.575, .365), (.500, .455)], 8), NG, z=.018, alto=.030, larg=.07, cai=.4, luz=.3)
    with E.dentro(m):
        E.dobra([ab([(.40 + s * a, .34), (.40 + s * b, .20), (.40 + s * c, .06)], 6) for s in (-1, 1) for a, b, c in ((.05, .07, .09), (.10, .14, .18), (.15, .19, .24))], .030, .018, .32)
        for i in range(11):
            for j in range(6): x, y = .16 + .05 * i + .025 * (j % 2), .40 - .055 * j; E.tinta(bola(x, y, .0040, n=10), '#d8d2e6', .9)
    faixa_(E, ab([(.400, .43), (.404, .26), (.410, .07)], 6), .038, VE, 'losango', OCRE)
    [E.peca(bola(.40 + cos(a) * .094, .455 + sin(a) * .066, .0130, n=16), c, z=.034, alto=.012, asp=.16, luz=.4)
     for a, c in zip(np.linspace(pi * 1.02, pi * 1.98, 11), ('#3f9ad0', '#e8b02e', '#c23a2a', '#4fb07a') * 3)]
    # her head thrown back a little, under the hood of white fur; pale eyes, a black band across them, the mouth open on the song
    H = E.em(.392, .480, .262, .10); CZ = '#6a5a52'
    H.peca(cv([(0, 1.20), (.30, 1.10), (.50, .84), (.55, .50), (.48, .10), (.30, -.14), (-.30, -.14), (-.48, .10), (-.55, .50), (-.50, .84), (-.30, 1.10)], 7), NG, z=.026, alto=.10, larg=.10, cai=.4)
    H.peca(cv([(0, 1.04), (.28, .94), (.40, .66), (.40, .30), (.26, .0), (-.26, .0), (-.40, .30), (-.40, .66), (-.28, .94)], 7), '#0a0810', z=.026, alto=.0, jeito='plano', roda=0)
    cabeleira(H, [[(s * .04, .98), (s * .26, .88), (s * .36, .60), (s * (.36 + .02 * i), .24), (s * (.33 + .05 * i), -.10), (s * (.30 + .05 * i), -.30)] for s in (-1, 1) for i in (1, 0)],
            [.08, .13, .13, .11, .09, .012], CZ, 3, alto=.06, seed=5, cor2='#c8b8a8')
    fx = lambda L, q: [L.tinta(q(cv([(-.31, .60), (0, .585), (.31, .60), (.33, .53), (.30, .465), (0, .475), (-.30, .465), (-.33, .53)], 5)), '#141826', .88, .008)] + [
        L.risco([q([(x * .165, .46), (x * .165, .22)]), q([(0, .16), (0, .02)])], .026, .0008, .9, '#141826') for x in (-1, 1)]
    rosto(H, -.20, pele=PE_, pelo='#4a3a34', olho='#eafff6', mulher=True, boca='sopra', idade=.7, nariz=1.2, z=.030, tinta=fx, arregala=1.16, olhar=(-.004, .020), labio='#7a3038')
    cabeleira(H, [[(s * .01, .985), (s * .16, .93), (s * .28, .78), (s * .345, .56), (s * .37, .34)] for s in (-1, 1)], [.05, .10, .10, .08, .02], CZ, 3, alto=.055, cor2='#c8b8a8')
    rr = np.random.default_rng(4)
    for fila, n in ((0, 46), (1, 42), (2, 38)):                             # (the hood's edge: three rows of white tufts)
        for i in range(n):
            a = -.62 + (pi + 1.24) * (i + .5 * (fila % 2)) / (n - 1)
            R = .055 - .045 * fila
            c = np.array([cos(a) * (.425 + R), .51 + sin(a) * (.52 + R)])
            g = a + rr.normal(0, .20) + .25
            d = np.array([cos(g), sin(g)]); l = rr.uniform(.10, .15)
            H.mecha([c - d * .03, c + d * l * .5, c + d * l], [.055, .072, .006], ('#e8e4e0', '#c4c4cc', '#ffffff', '#a4a8b4')[int(rr.integers(4))], 1, z=.036 + fila * .0015, alto=.045, roda=.5, luz=.1)
    # the floor of the scaffold, its boards; four marks that burn round the blow
    E.peca(np.vstack([ab([(-.03, .120), (.20, .132), (.42, .135), (.64, .132), (.83, .120)], 6), [(.83, -.03), (-.03, -.03)]]), '#4a2c20', z=.030, alto=.010, larg=.02, jeito='redondo', cai=.4)
    E.risco([ab([(-.03, .078), (.4, .086), (.83, .078)], 5), ab([(-.03, .012), (.4, .016), (.83, .012)], 5)], .004, .0020, .9)
    for i, (x, y, k, a) in enumerate(((.185, .060, .098, .14), (.300, .052, .100, .05), (.530, .052, .100, -.05), (.645, .060, .098, -.14))):
        luz(E, x, y, .055, '#7affc8', .45, .05); L = E.em(x, y, k, a); P = [np.array(p, float) for p in SIGNOS[(0, 4, 5, 1)[i]]]
        L.tinta([mo.fita(p, .24) for p in P], '#0f5a48', .85, .05); L.risco(P, .15, .0040, 1, '#4fe0a8'); L.risco(P, .06, 0, 1, '#efffe8')
    # the blow: a ring in the wood, and tongues of cold light
    E.peca(bola(*PT, .062, .020, n=40), ('#f4ffe8', '#5fe0b0', tuple(PT), .06), z=.040, alto=.004)
    for i in range(9):
        a = pi * (.08 + .105 * i)
        l = (.095, .15, .115, .16)[i % 4]
        d = np.array([cos(a), sin(a)])
        n_ = np.array([-d[1], d[0]]) * (-1) ** i
        E.mecha([PT + d * .026, PT + d * l * .5 + n_ * .010, PT + d * l * .82 - n_ * .006, PT + d * l], [.016, .020, .010, .001], ('#eafff0', '#8ff0c8', '#4fcfa4')[i % 3], 0, z=.042, alto=.006)
    # the staff and her two hands on it
    S0, S1 = np.array([.605, .845]), PT + (.0, .004)
    E.fio([S1, S0], .023, '#8a5a30', z=.044, alto=.012, cai=.4, pontas=(0, 0))
    at = lambda t: S1 + (S0 - S1) * t
    gS = atan2(*(S0 - S1)[::-1])
    [anel(E, tuple(at(t)), gS, .036, .018) for t in (.08, .30, .74)]
    K = E.em(*at(.80), .120, gS - pi / 2)
    [K.fio(ab([(0, 0), (x * .42, .22), (x * .48, .52), (x * .22, .84), (0, .98)], 7), .070, OURO_, metal=1, asp=.3, z=.046, alto=.05) for x in (-1, 1, -.45, .45)]
    K.peca(bola(0, .47, .18, n=24), ('#eafff4', '#2fae8a', (-.04, .52), .24), z=.046, alto=.10, asp=.16, luz=.3); luz(E, *at(.86), .075, '#8fffd0', .5, .06)
    braco(E, (.520, .400), (.640, .300), tuple(at(.475) + (.050, -.020)), (.112, .100, .076), NG, z=.036, alto=.026, barra=VE)
    braco(E, (.280, .400), (.215, .240), tuple(at(.30) + (-.072, -.014)), (.112, .100, .076), NG, z=.036, alto=.026, barra=VE)
    punho(E.em(*at(.475), .072, gS - pi / 2), PE_, braco=-.10, dorso=False, z=.050); punho(E.em(*at(.30), .072, gS - pi / 2), PE_, braco=pi + .10, dorso=True, z=.050)
    return acaba_entalhe(E, viva=1.16)


def esquilo(L, cor='#c8562a', claro='#f6e2b8', z=.022):
    """A squirrel at full run, to +x, one unit from its rump to its nose: the tail in the air behind it, the ears with their tufts."""
    r = np.random.default_rng(5)
    esc = mix(cor, TREVA, .32)
    C = ab([(-.38, .06), (-.60, .10), (-.70, .34), (-.60, .62), (-.36, .80), (-.10, .80), (.0, .66)], 12)
    n = len(C)
    T = np.gradient(C, axis=0)
    T /= np.hypot(*T.T)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    for k in range(3):
        for i in range(24):
            f = (i + k * .33) / 24.
            j = int(f * (n - 4))
            w = .20 * sin(pi * min(1, .18 + f * .92)) ** .6 + .03
            s = (-1, 1, 0)[k]
            b = C[j] + N[j] * s * w * .35
            d = T[j] * .9 + N[j] * s * .75
            d /= np.hypot(*d)
            L.mecha([b - d * .05, b + d * .10, b + d * .20 + T[j] * .05], [.075, .095, .010],
                    mix(cor, claro if s == 0 or r.random() < .2 else TREVA, r.uniform(.0, .30) if s else r.uniform(.15, .45)), 1, z=z - .004 + k * .002, alto=.045, roda=.5)
    pata = lambda P, w, c, zz: (L.fio(ab(P, 7), w, c, z=zz, alto=.06, cai=.3), [L.mecha([np.array(P[-1]) + (0, .012 * q), np.array(P[-1]) + (.045, .022 * q),
            np.array(P[-1]) + (.085, .030 * q - .012)], [.03, .026, .005], '#2a1710', 0, z=zz + .002, alto=.02) for q in (-1, 0, 1)])
    pata([(.22, .02), (.34, -.10), (.50, -.10), (.60, -.06)], [.11, .085, .06, .05], esc, z - .003)
    pata([(-.26, -.02), (-.18, -.16), (-.34, -.24), (-.44, -.28)], [.17, .11, .07, .055], esc, z - .003)
    b = L.peca(cv([(-.46, .06), (-.44, .24), (-.24, .37), (.02, .36), (.22, .30), (.40, .36), (.50, .20), (.40, .02), (.18, -.06), (-.10, -.05), (-.34, -.08)], 7),
            cor, z=z, alto=.15, larg=.10, cai=.35)
    with L.dentro(b):
        L.tinta(cv([(.52, .14), (.38, .06), (.16, .0), (-.12, .0), (-.16, -.12), (.5, -.12)], 6), claro, .95, .02)
        [L.risco(ab([(x + .03, y + .012), (x - .02, y), (x - .06, y - .02)], 4), [.004, .014, .004], .0012, .5) for x, y in zip(r.uniform(-.38, .36, 40), r.uniform(.05, .34, 40))]
    L.peca(cv([(-.46, .10), (-.36, .24), (-.18, .22), (-.10, .06), (-.18, -.10), (-.36, -.12)], 6), mix(cor, claro, .08), alto=.10, sobre=.01, cai=.3)
    L.risco(mo.espiral(-.27, .07, .10, .02, .4, 1.4), [.008, .020, .016], .0018, .8)
    pata([(-.24, -.04), (-.06, -.17), (-.22, -.27), (-.06, -.32)], [.16, .11, .075, .06], mix(cor, claro, .05), z + .006)
    L.peca(bola(.27, .15, .135, .125, .4), mix(cor, claro, .10), z=z + .003, alto=.07, cai=.3)                    # (the shoulder, the elbow, the hand on the strip)
    pata([(.25, .13), (.385, -.045), (.58, .015), (.77, .12)], [.17, .125, .085, .060], mix(cor, claro, .06), z + .007)
    Q = L.em(.40, .28, 1.04, -.62); D = lambda P: np.asarray(P, float) - [.42, .30]
    for x, a in ((.41, .22), (.50, .06)):
        Q.peca(mo.poe(cv([(-.055, 0), (-.052, .12), (.0, .22), (.045, .11), (.050, 0)], 6), x - .42, .17, a), cor if x > .45 else esc, z=z + .004, alto=.05)
        [Q.mecha([(x - .42 - sin(a) * .17, .33), (x - .42 - .03 - .022 * q, .41), (x - .42 - .05 - .055 * q, .51)], [.035, .042, .006], '#3a1a10', 1, z=z + .006, alto=.03) for q in (-1, 0, 1)]
    h = Q.peca(D(cv([(.26, .20), (.28, .42), (.42, .55), (.58, .52), (.72, .42), (.835, .345), (.840, .295), (.76, .255), (.60, .19), (.42, .12)], 7)), cor, z=z + .006, alto=.15, larg=.10, cai=.35)
    with L.dentro(h): Q.tinta(D(cv([(.86, .32), (.70, .30), (.60, .28), (.46, .20), (.5, .05), (.9, .2)], 5)), claro, .95, .02)
    Q.risco(D(ab([(.80, .275), (.72, .285), (.64, .262)], 5)), [.006, .016, .006], .0016, .8)
    Q.peca(D(cv([(.825, .355), (.862, .335), (.850, .300), (.815, .312)], 5)), '#1a0f0d', alto=.04, asp=.25, sobre=.01)
    Q.peca(D(bola(.600, .400, .064, n=22)), claro, alto=.015, roda=.15)
    Q.peca(D(bola(.603, .400, .050, n=22)), ('#5a2f16', '#120807', (.17, .12), .06), alto=.035, asp=.14, luz=.2)
    Q.tinta(D(bola(.588, .420, .015, n=10)), '#ffffff', 1)
    [Q.fio(D(ab([(.73, .315), (.70, .36 + dy * .4), (.63, .42 + dy)], 5)), [.007, .005, .0015], '#fbf1d8', z=z + .024, alto=.006, roda=.3) for dy in (-.16, -.21, -.26)]; return Q


def ratatoskr():
    """Ratatoskr runs the trunk of the world with an insult in his teeth: the eagle leans down for it, the dragon waits below for the answer."""
    E = goiva('#5fa39a', 121, 5, '#2e5a5e', .12, frincha='#1c3a3c'); luz(E, .60, .72, .32, '#fff2b8', .5, .08)
    r = np.random.default_rng(3)
    folha = lambda x, y, a, k, c, z: E.peca(mo.poe(cv([(0, 0), (.30, .24), (.75, .20), (1.05, 0), (.75, -.20), (.30, -.24)], 5) * k, x, y, a), c, z=z, alto=k * .10, larg=k * .16, cai=.3)
    TR = ab([(.10, -.04), (.30, .20), (.40, .45), (.36, .70), (.46, .94)], 14); W = np.interp(np.linspace(0, 1, len(TR)), [0, .3, .7, 1], [.50, .40, .36, .40])
    for P, w in (([(.42, .66), (.58, .70), (.72, .66), (.83, .70)], [.10, .07, .05, .035]), ([(.30, .60), (.14, .66), (.03, .62), (-.04, .66)], [.09, .06, .045, .03])):
        E.fio(ab(P, 8), w, '#7a4c2a', z=.004, alto=.012, cai=.3)
    for i in range(46):
        s = i % 2
        x, y = (r.uniform(.56, .82), r.uniform(.60, .78)) if s else (r.uniform(-.02, .16), r.uniform(.56, .72))
        folha(x, y, r.uniform(-2.6, .4), r.uniform(.05, .075), ('#8fb24a', '#5f8c3a', '#b9c25a', '#3f6e3a')[i % 4], .008 + (i % 5) * .001)
    t = E.peca(mo.fita(TR, W, (0, 0)), ('#a06a38', '#5a3820', (.24, .5), (.56, .35)), z=.010, alto=.030, larg=.16, jeito='redondo', cai=.45)
    T_ = np.gradient(TR, axis=0)
    T_ /= np.hypot(*T_.T)[:, None]
    N = np.stack([-T_[:, 1], T_[:, 0]], 1)
    s = np.linspace(0, 1, len(TR))
    with E.dentro(t):
        for f in np.linspace(-.46, .46, 12):
            q = TR + N * ((f + .020 * np.sin(s * 17 + f * 20)) * W)[:, None]
            k = r.uniform(0, .25)
            i0 = int(k * len(q))
            E.risco(q[i0:i0 + int(len(q) * r.uniform(.45, .7))], [.002, .0075, .006, .0075, .002], .0028, .80)
            E.risco(q[i0 + int(len(q) * .72):], [.002, .007, .002], .0026, .75)
        E.risco([mo.espiral(.335, .115, .034, .006, 1, 1.7), mo.espiral(.415, .755, .030, .006, 2, -1.6)], .006, .0026, .8)
    Q = esquilo(E.em(.375, .345, .45, .92), z=.030); bo = Q.pts([(.345, -.035)])[0]
    # the strip of bark in its teeth, with its invented marks
    B = E.em(bo[0] + .020, bo[1] - .040, .150, -.42)
    B.peca(np.vstack([ab([(-.62, .22), (-.30, .27), (.10, .20), (.62, .26)], 6), ab([(.68, .02), (.60, -.24), (.10, -.28), (-.30, -.20), (-.64, -.26), (-.60, .0)], 6)]), '#f4ead0', z=.050, alto=.03, larg=.04, jeito='redondo',
        cai=.45)
    [signo(B.em(-.38 + i * .38, -.01, .30), k, .16, '#8a1f16') for i, k in enumerate((5, 0, 4))]
    aguia_(E.em(.735, .800, .215, .50, True), aberto=.0)
    verme(E.em(.690, .045, .330, -.80, True), '#5f5f92', '#2c2c50', '#c4b4b8', .46, ('#f2ff9a', '#8fc22a'), z=.034, gengiva='#8a3560')
    return acaba_entalhe(E, viva=1.16)


def onda_(E, y, amp, passo, cor, z, fase=0., crista='#eef3ea', fundo=.3):
    """A row of waves, each with its curling head."""
    x = np.linspace(-.05, .85, 90)
    Y = y + amp * np.abs(np.sin((x / passo + fase) * pi)) ** .8 * -1 + amp
    p = E.peca(np.vstack([np.stack([x, Y], 1), [(.85, y - fundo), (-.05, y - fundo)]]), (mix(cor, TREVA, .45), cor, (0, y - .16), (0, y + amp)), z=z, alto=.012, larg=.028, jeito='redondo', cai=.4)
    with E.dentro(p): [E.risco(np.stack([x, Y - d], 1), [.003, .005, .003], .0014, .55) for d in (.020, .036, .054)]
    f_ = lambda q: y + amp - amp * np.abs(np.sin((q / passo + fase) * pi)) ** .8
    for k in range(-1, int(.9 / passo) + 2):
        c = (k - fase) * passo; q = np.linspace(c - passo * .46, c, 14); R = amp * .34 + .003          # (the foam runs up the wave's back and rolls over at its head)
        E.peca(bola(c + R, y + amp + .001, R * 1.05, n=24), cor, z=z + .002, alto=.006)
        E.fio(np.vstack([np.stack([q, f_(q)], 1)[:-1], mo.espiral(c + R, y + amp + .001, R, R * .14, pi, -1.35, 22)]), [.002, .006, .011, .012, .010, .007, .004], crista, z=z + .008, alto=.006, roda=.5)


def corcel(L, cor, sombra, olho='#ffc24a', redea='#a02a1c'):
    """The head of a war-horse in profile, to +x, its poll at the origin, its muzzle at (1, −.30): the mouth open on the wind, the nostril flared, a small fierce eye under a hard brow."""
    esc = mix(cor, sombra, .8); L.peca(cv([(-.02, -.02), (-.20, .12), (-.34, .30), (-.12, .22), (.06, .06)], 5), esc, alto=.05)
    # the mouth's dark, the tongue, the lower jaw dropped
    L.peca(cv([(.52, -.30), (.98, -.30), (.96, -.44), (.88, -.58), (.52, -.44)], 5), '#3a100f', alto=.0, jeito='plano')
    L.peca(cv([(.50, -.40), (.70, -.42), (.90, -.47), (.94, -.52), (.84, -.55), (.60, -.50)], 5), '#c4473a', alto=.04, sobre=.01)
    j = L.peca(cv([(.02, -.34), (.30, -.44), (.56, -.47), (.76, -.55), (.90, -.61), (.93, -.68), (.84, -.735), (.70, -.690), (.50, -.625), (.28, -.620), (.06, -.560), (-.06, -.44)], 6), cor, alto=.10, luz=.2)
    with L.dentro(j): L.tinta(cv([(.70, -.50), (1.0, -.55), (1.0, -.80), (.70, -.80)], 4), '#5a4e58', .7, .03)
    for i in range(4): L.peca([(.70 + .052 * i, -.535 - .016 * i), (.742 + .052 * i, -.548 - .016 * i), (.738 + .052 * i, -.488 - .016 * i), (.704 + .052 * i, -.478 - .016 * i)], OSSO, alto=.02, sobre=.008)
    f = L.peca(cv([(-.06, .0), (.08, .060), (.24, .045), (.42, -.035), (.62, -.070), (.82, -.070), (.98, -.110), (1.06, -.200), (1.055, -.300), (.99, -.365), (.88, -.365), (.76, -.345), (.60, -.375),
            (.44, -.460), (.28, -.560), (.08, -.560), (-.06, -.460), (-.14, -.26), (-.13, -.10)], 6), cor, alto=.17, luz=.26)
    with L.dentro(f):
        L.tinta(cv([(.86, -.02), (1.12, -.06), (1.12, -.5), (.80, -.45), (.80, -.22)], 5), '#5a4e58', .75, .035)
        L.barro(cv([(-.02, -.14), (.18, -.10), (.36, -.28), (.32, -.48), (.12, -.52), (-.06, -.36)], 5), .07, .035); L.barro(fitap([(.36, -.04), (.58, -.12), (.84, -.16)], .06), .05, .02)
        L.risco([ab(P, 6) for P in ([(.38, -.22), (.56, -.25), (.76, -.23)], [(.42, -.36), (.56, -.31), (.70, -.29)], [(.30, -.56), (.38, -.42), (.33, -.26)])], [.008, .034, .006], .0016, .55, sombra)
        for i in range(3): L.risco(ab([(.80 + .045 * i, -.10 - .01 * i), (.835 + .045 * i, -.16), (.83 + .04 * i, -.22)], 5), [.004, .018, .004], .0014, .6, TREVA)
    N_ = cv([(.915, -.165), (.985, -.150), (1.02, -.205), (.975, -.255), (.915, -.235)], 5); L.risco(np.vstack([N_, N_[:1]]), .034, -.0014, .8, mix(cor, '#5a4e58', .4)); L.peca(N_, '#2a0d0f', alto=0, jeito='plano')
    for i in range(4): L.peca([(.80 + .050 * i, -.350), (.842 + .050 * i, -.350), (.838 + .050 * i, -.405), (.804 + .050 * i, -.405)], OSSO, alto=.02, sobre=.008)
    O = cv([(.215, -.150), (.270, -.095), (.335, -.105), (.385, -.165), (.32, -.180), (.265, -.178)], 6); L.risco(np.vstack([O, O[:1]]), .040, .0016, 1); o = L.peca(O, olho, alto=.04, asp=.16, sobre=.004, luz=.3)
    with L.dentro(o): L.tinta(bola(.310, -.140, .028, .036), '#0c0605', 1); L.tinta(bola(.294, -.122, .011), '#ffffff', 1)
    L.fio(ab([(.175, -.085), (.27, -.050), (.36, -.085), (.44, -.170)], 6), [.02, .062, .056, .014], esc, alto=.05, sobre=.012)
    L.peca(cv([(-.04, -.03), (-.19, .16), (-.28, .36), (-.08, .28), (.08, .12), (.09, -.01)], 6), cor, alto=.07, sobre=.02); L.tinta(cv([(-.02, .05), (-.14, .18), (-.21, .30), (-.08, .23), (.03, .10)], 5), '#5a4650', .8, .01)
    for P in ([(.64, -.045), (.70, -.20), (.665, -.350)], [(.03, .050), (.14, -.20), (.10, -.55)], [(.14, -.24), (.42, -.25), (.69, -.19)]): faixa_(L, ab(P, 6), .052, redea, 'pontos', OURO_, sobre=.008)
    for x, y in ((.692, -.20), (.130, -.24)): L.ouro(bola(x, y, .046, n=18), alto=.03, sobre=.02)


def crespo(E, x, y, k, v=1, cor='#eef4f0', z=.03, n=3):
    """Spray thrown up out of a crest: tongues of foam, each rolled up at its end, a few drops."""
    for i in range(n):
        a = pi / 2 + (i - (n - 1) / 2) * .62
        l = k * (1.25 if i == n // 2 else .92)
        d = np.array([cos(a), sin(a)])
        s = 1 if cos(a) > .05 or (abs(cos(a)) < .05 and v > 0) else -1
        q = np.array([x, y]) + d * l * .72
        sp = mo.espiral(q[0] + s * k * .17, q[1], k * .17, k * .03, pi / 2 + s * pi / 2, -1.25 * s, 18)
        E.fio(np.vstack([ab([(x + d[0] * .006, y), tuple((np.array([x, y]) + q) / 2 - (s * k * .05, 0)), tuple(sp[0])], 6)[:-1], sp]),
                [k * .16, k * .17, k * .13, k * .10, k * .06], cor, z=z, alto=.006, roda=.5)
        E.peca(bola(*(np.array([x, y]) + d * l * 1.22 + (0, .004)), k * .075, n=14), '#ffffff', z=z, alto=.005)


def sleipnir():
    """Odin's grey horse at the gallop over the crests of the sea: eight legs opened like a fan, the neck bowed, the mouth open on the wind; a worn ochre sky."""
    E0 = goiva('#d79a36', 41, 6, '#8a4a1c', .20, frincha='#5a2c10')
    luz(E0, .26, .62, .36, '#ffe9a8', .6, .10)
    raios_(E0, .26, .60, 17, .06, 1., .040, '#f3cf7c', .34, .1)
    E = E0.em(.80, 0, 1, 0, True)
    G, GE, GC = '#a4aeb8', '#46525f', '#eef0ee'
    # the wind: three ribbons that pass over and under one another
    vt = [(ab(P, 14), w, c) for P, w, c in (([(-.04, .74), (.14, .82), (.30, .78), (.46, .86), (.62, .845), (.645, .80), (.605, .79)], .024, '#f4e8c6'),
            ([(-.04, .82), (.12, .76), (.28, .83), (.40, .80), (.455, .755), (.42, .735)], .020, '#e9cf94'), ([(-.04, .66), (.06, .69), (.15, .665), (.165, .635), (.135, .63)], .016, '#f4e8c6'))]
    trancado(E, vt, alto=.006, sobe=.007, z=.003)
    onda_(E0, .215, .034, .105, '#3f7a94', .004, .2, fundo=.3); onda_(E0, .150, .040, .140, '#2f6482', .008, .62, fundo=.3)
    # the tail
    for i in range(9):
        y = .545 - .015 * i; E.mecha([(.120, y), (.045, y + .062 - .012 * i), (-.02, y + .030 - .016 * i), (-.10, y + .075 - .022 * i)], [.022, .044, .040, .012], (GC, '#c3cbd2', '#ffffff', '#93a0ae')[i % 4], 2, z=.010, alto=.012)
    # the four legs of the far side
    F_ = mix(G, GE, .62); LW = [.092, .070, .044, .035, .029, .034]
    for P in ([(.520, .470), (.620, .512), (.705, .515), (.742, .468), (.752, .425)], [(.450, .400), (.512, .330), (.530, .268), (.490, .222), (.462, .190)],
            [(.200, .420), (.315, .372), (.312, .292), (.365, .242), (.398, .214)], [(.160, .420), (.178, .318), (.118, .258), (.120, .196), (.136, .158)]):
        perna_(E, P, LW, F_, GE, z=.010, tufo='#c9d0d4')
    # body and neck
    co = E.peca(cv([(.120, .570), (.070, .500), (.085, .415), (.150, .375), (.250, .385), (.350, .350), (.470, .345), (.560, .390), (.590, .470), (.560, .570), (.440, .585), (.320, .560), (.220, .590)], 7),
            (GC, mix(G, GE, .55), (0, .62), (0, .35)), z=.014, alto=.032, larg=.07, cai=.4)
    pe = E.peca(cv([(.350, .575), (.405, .680), (.465, .765), (.535, .795), (.590, .765), (.640, .690), (.625, .640), (.590, .600), (.605, .520), (.590, .430), (.510, .400), (.420, .470)], 7),
            (GC, mix(G, GE, .30), (.46, .74), (.60, .44)), z=.017, alto=.030, larg=.06)
    with E.dentro(co):
        E.risco([ab([(.285 + .030 * i, .470 - .006 * i), (.278 + .030 * i, .425 - .006 * i), (.296 + .030 * i, .385 - .005 * i)], 5) for i in range(5)], [.002, .009, .002], .0022, .45, GE)
        E.dobra([ab([(.225, .585), (.270, .510), (.245, .420)], 6)], .034, .020, .3)
    with E.dentro(pe):
        E.dobra([ab(P, 6) for P in ([(.585, .640), (.560, .560), (.572, .470)], [(.545, .665), (.520, .580), (.535, .490)], [(.430, .600), (.440, .520), (.500, .440)])], .028, .016, .32)
    r = np.random.default_rng(8); D_ = []
    for _ in range(400):                                                     # (the dapples: pale coins, thick on the haunch)
        x, y = r.uniform(.09, .60), r.uniform(.39, .72); k = r.uniform(.010, .017) * (1.1 if x < .3 else .85)
        if .275 < x < .415 or any(np.hypot(x - a, y - b) < (k + c) * 1.25 for a, b, c in D_): continue
        D_.append((x, y, k))
    for m in (co, pe):
        with E.dentro(m): [(E.tinta(bola(x, y, k, k * .88), '#f7f8f4', .85, .002), E.tinta(bola(x, y, k * .40, k * .36), mix(G, GE, .3), .5, .002)) for x, y, k in D_ if (x < .30) == (m is co)]
    # the four legs of the near side
    for P, W in (([(.155, .455), (.135, .345), (.062, .302), (.046, .232), (.058, .190)], [.130, .092, .052, .040, .032, .038]), ([(.185, .430), (.252, .352), (.196, .282), (.238, .216), (.270, .184)], [.130, .092, .052, .040, .032, .038]),
            ([(.500, .430), (.600, .420), (.680, .438), (.716, .388), (.732, .346)], [.112, .084, .050, .040, .032, .038]), ([(.485, .410), (.578, .352), (.632, .318), (.618, .254), (.596, .216)], [.112, .084, .050, .040, .032, .038])):
        perna_(E, P, W, G, GE, z=.024, tufo='#ffffff')
    for c_, r_, v, a0 in (((.160, .462), .056, 1, .6), ((.508, .440), .048, -1, 2.4)):
        E.risco(mo.espiral(*c_, r_, r_ * .14, a0, 1.7 * v), [.002, .011, .008], .0032, .85, '#26303c'); E.ouro(bola(*c_, r_ * .15, n=16), alto=.005, sobre=.003)
    # the cloth, the rein drawn tight to it
    p = E.peca(cv([(.290, .575), (.345, .590), (.405, .582), (.420, .500), (.398, .430), (.345, .410), (.300, .438), (.282, .510)], 7), '#a83422', z=.034, alto=.010, larg=.02, cai=.35)
    faixa_(E, ab([(.294, .560), (.292, .490), (.312, .448), (.346, .430), (.384, .450), (.402, .505), (.394, .570)], 7), .024, OCRE, 'zigue', '#7a2418', sobre=.003)
    E.ouro(cv([(.346, .545), (.372, .508), (.346, .470), (.320, .508)], 1), alto=.006, sobre=.003)
    # the mane: great locks torn back
    for k in (1, 0):
        for i in range(7):
            t = i / 6; x, y = .545 - .150 * t - .008 * k, .800 - .165 * t ** 1.1 - .010 * k; l = .20 - .045 * t + .02 * (i % 2)
            E.mecha([(x + .012, y - .006), (x - l * .32, y + .030 - .012 * k), (x - l * .66, y - .004 - .020 * k), (x - l * 1.02, y + .030 - .030 * k)], [.026, .056, .046, .003], (GC, '#ffffff', '#bfc8d0')[(i + k) % 3], 2, z=.022
                + .004 * (1 - k), alto=.014, cor2='#8c9aa8')
    corcel(E.em(.548, .762, .205, -.30), GC, GE)
    E.fio(ab([(.690, .672), (.610, .610), (.500, .590), (.385, .575)], 8), .010, '#a02a1c', z=.052, alto=.005, cai=.4)
    cabeleira(E, [[(.548, .772), (.590, .790), (.628, .765), (.640, .730)], [(.545, .780), (.515, .815), (.470, .825), (.430, .860)], [(.555, .782), (.560, .820), (.520, .850), (.500, .880)]], [.022, .036, .024, .003], '#ffffff',
        2, z=.050, alto=.010, cor2='#8c9aa8')
    # the near crests, the spray where the hooves strike
    for x, y, k, v in ((.268, .160, .062, 1), (.060, .165, .058, -1), (.462, .160, .056, 1), (.600, .190, .060, -1), (.136, .125, .052, 1), (.400, .185, .048, -1)): crespo(E, x, y, k, v, z=.030)
    onda_(E0, .060, .048, .185, '#22506e', .034, .30, fundo=.2); return acaba_entalhe(E0, viva=1.10)


def drakkar():
    """The longship comes out of the mist: the beast of the prow first, then the red and white of the sail, the row of shields, the oars all at once."""
    E = goiva('#a9bdb8', 131, 5, '#6f8f90', .10, frincha='#5a7274'); luz(E, .30, .62, .34, '#fff0c8', .45, .08)
    [E.fio(ab([(-.05, y), (.22, y + .02), (.50, y - .015), (.85, y + .012)], 8), [.03, .05, .06, .04], c, z=.001, alto=.004, roda=.25) for y,
            c in ((.86, '#b9cac4'), (.76, '#c4d3cc'), (.48, '#b3c6c0'), (.40, '#9db4b1'))]
    # the sail
    V = cv([(.255, .845), (.50, .870), (.815, .850), (.835, .60), (.80, .415), (.52, .385), (.250, .430), (.205, .62)], 9); v = E.peca(V, '#f1e6cc', z=.008, alto=.040, larg=.10, cai=.4)
    with E.dentro(v):
        for i in range(4):
            x = .235 + i * .155
            E.tinta(np.vstack([ab([(x, .90), (x - .045, .62), (x - .005, .36)], 8), ab([(x + .080, .36), (x + .042, .62), (x + .082, .90)], 8)]), '#b8321f', 1, .001)
        E.dobra([ab([(x, .86), (x - .035, .62), (x + .005, .40)], 6) for x in (.32, .475, .63, .775)], .034, .012, .22)
        E.risco([ab([(.20, y), (.50, y - .035), (.85, y)], 8) for y in (.76, .655, .55, .46)], .0035, .0012, .55, '#6d4a30')
    E.fio([(.235, .852), (.83, .872)], .022, '#7a4c2a', z=.034, alto=.012, cai=.35)
    E.fio([(.515, .36), (.522, .93)], .020, '#7a4c2a', z=.006, alto=.010)
    [E.fio(P, .0040, '#4a3524', z=.036, alto=.003) for P in ([(.245, .43), (.155, .335)], [(.24, .848), (.13, .56)], [(.80, .415), (.83, .36)])]
    # the hull: the strakes, rising to the prow
    top = ab([(.085, .640), (.100, .520), (.170, .400), (.300, .335), (.480, .315), (.660, .330), (.84, .375)], 10)
    fundo = ab([(.84, .09), (.60, .06), (.36, .075), (.190, .150), (.075, .300), (.035, .460), (.030, .620)], 10)
    h = E.peca(np.vstack([top, fundo]), ('#9a5f32', '#4f2d19', (.40, .36), (.46, .08)), z=.018, alto=.034, larg=.10, jeito='redondo', cai=.5); fr = fundo[::-1]
    with E.dentro(h):
        a = np.linspace(0, 1, 60)
        T_ = np.stack([np.interp(a, np.linspace(0, 1, len(top)), top[:, j]) for j in (0, 1)], 1)
        B_ = np.stack([np.interp(a, np.linspace(0, 1, len(fr)), fr[:, j]) for j in (0, 1)], 1)
        for f in (.14, .30, .46, .62, .78):
            q = T_ + (B_ - T_) * f
            E.risco(q, [.003, .007, .007], .0030, .85)
            [E.peca(bola(*(q[i] + (0, .011)), .0032, n=8), '#c9b48a', alto=.003, roda=.3) for i in range(8, 58, 5)]
    E.fio(top, [.020, .026, .026], '#c98a3e', z=.040, alto=.012, cai=.4, pontas=(0, 0))
    E.risco(top, .004, .0014, .8)
    E.fio(fr[::-1][-34:], [.016, .026, .022], '#7a4522', z=.034, alto=.010, pontas=(0, 0))
    # the crew: helmets over the rail
    for i, x in reversed(list(enumerate((.292, .392, .492, .592, .692)))):
        y = float(np.interp(x, top[:, 0], top[:, 1])) + (.022, .034, .020, .036, .026)[i]; pl, g = ('#c9803a', '#e6c46e', '#6d4526', '#d8d0c0', '#a8522a')[i], (.10, -.10, .20, .0, -.16)[i]; H = E.em(x, y, .118, g, True)
        H.peca(cv([(-.34, .30), (.10, .20), (.16, -.30), (-.40, -.30)], 5), (AZUL, VERM, PINHO, OCRE, VINHO)[i], z=.024, alto=.12)
        cabeleira(H, [[(-.10, .80), (-.36, .62), (-.40, .30), (-.38, -.05)]], [.14, .20, .17, .03], pl, 2, z=.026, alto=.08)
        perfil(H, PELE[('corada', 'clara', 'media', 'palida', 'corada')[i]], pl, olho='#3f7fa8', boca=('grita', 'seria', 'grita', 'seria', 'sorri')[i], bigode=0, nariz=(1.0, .8, 1.35, 1.6, 1.1)[i], idade=float(i == 3),
            arregala=1.25, z=.028)
        barba_perfil(H, pl, (.34, .14, .50, .62, .26)[i], .03, 5, sulcos=1)
        H.peca(np.vstack([ab([(.375, .66), (.34, .86), (.18, 1.06), (-.04, 1.24 if i % 2 else 1.14), (-.28, 1.02), (-.42, .80), (-.43, .56)], 7), ab([(-.30, .565), (-.05, .635), (.15, .70), (.375, .66)], 5)]), '#a4b0b8', alto=.16,
            sobre=.03, asp=.34, luz=.3)
        H.fio(ab([(-.44, .60), (-.20, .625), (.05, .69), (.385, .69)], 6), .10, (OURO_, '#59636b')[i % 2], metal=1 - i % 2, asp=.32, alto=.04, sobre=.02)
    # the oars, the shields
    for i, x in enumerate((.245, .350, .460, .570, .680, .790)):
        y = float(np.interp(x, top[:, 0], top[:, 1])) - .085
        P = ab([(x, y), (x - .070, y - .13), (x - .125, y - .235)], 6)
        E.fio(P, .0115, '#d9ad6a', z=.042, alto=.007, cai=.45, pontas=(0, 0))
        d = P[-1] - P[0]
        E.peca(mo.poe(cv([(-.045, 0), (-.01, .016), (.035, .018), (.060, 0), (.035, -.018), (-.01, -.016)], 5), *P[-1], atan2(d[1], d[0])), '#e8c07a', z=.043, alto=.007, cai=.4)
    for i, x in enumerate((.215, .318, .424, .532, .640, .748)):
        y = float(np.interp(x, top[:, 0], top[:, 1])) - .034
        escudo(E.em(x, y, .056, .1 * i), 1., ((VERM, CREME), ('#2f5f96', OCRE), (PINHO, CREME), (OCRE, VINHO), ('#26262e', VERM), ('#3f86ae', CREME))[i],
                ('giro', 'quartos', 'raios', 'cruz', 'giro', 'aneis')[i], z=.046, cai=.45, rebites=10, n=6)
    # the beast of the prow
    E.fio(ab([(.115, .270), (.060, .36), (.034, .47), (.045, .60), (.085, .690), (.155, .725)], 9), [.020, .060, .096, .100, .092, .085],
            ('#b5722e', '#7a4522', (.10, .7), (.03, .5)), z=.036, alto=.026, cai=.5)
    [E.risco(ab([(x - .030, y + dy), (x, y), (x + .040, y + dy * .3)], 4), [.002, .007, .002], .0022, .8) for x, y,
            dy in ((.040, .52, -.014), (.044, .555, -.012), (.054, .592, -.008), (.066, .628, .0), (.084, .660, .010))]
    proa(E.em(.125, .705, .250, .06), z=.044)
    onda_(E, .135, .050, .150, '#3f7f84', .044, .30); onda_(E, .060, .050, .170, '#2c6670', .050, .75, fundo=.2)
    # the mist, carved: banks that roll over the stern and the sail's far edge, two rags of it at the prow
    for x, y, q, v, c in ((.790, .560, .070, 1, '#a9c2c8'), (.735, .475, .072, 1, '#bcd0d3'), (.815, .400, .075, 1, '#a9c2c8'), (.745, .345, .068, 1, '#cddcdc'), (.800, .270, .060, 1, '#bcd0d3'), (.030, .250, .046, 0, '#cddcdc'),
        (.075, .205, .036, 0, '#bcd0d3')):
        nuvem(E, x, y, q, c, bool(v), z=.054, alto=.012, cor2=mix(c, '#5a7f8c', .5))
    return acaba_entalhe(E, viva=1.18, vinheta=.10)


def mjolnir():
    """The Hammer, alone in the air: iron let with silver and bound in gold, its handle too short since a fly bit the smith; every bolt of the storm comes out of it, the
    mountain below is in two, and the fly sits on the edge and looks on."""
    E = goiva('#33305e', 141, 1, '#11122a', .05)
    C = np.array([.40, .520])
    luz(E, *C, .34, '#7fb4f4', 1.0, .14)
    r = np.random.default_rng(11)
    for x, y, q, v, c in ((.17, .80, .085, 0, '#4c4a7c'), (.62, .82, .080, 1, '#4c4a7c'), (.40, .87, .075, 0, '#5a588c'), (.05, .66, .080, 0, '#3f3d6c'),
            (.75, .67, .085, 1, '#3f3d6c'), (.03, .50, .060, 0, '#35335e'), (.78, .50, .062, 1, '#35335e')):
        nuvem(E, x, y, q, c, bool(v), cor2='#25244a', z=.003, alto=.012)
    def raio(E, P, w, z, largo):                                        # (the bolts of the Hammer are white and blue: the gold is only its own)
        Q = _quinas(P); E.tinta(mo.fita(Q, largo * 1.15), '#2f6fd0', .60, .013); E.tinta(mo.fita(Q, largo * .5), '#8cc8ff', .62, .006)
        E.peca(mo.fita(Q, [w * 1.7, w * 1.4, w, w * .55, w * .06]), '#f3fbff', z=z, alto=.007, larg=w * .5, roda=.4, escuro=.3, luz=.1)
    # the mountain, split: fire of light in the cut
    E.tinta([(.25, .38), (.55, .38), (.49, -.03), (.33, -.03)], '#3f8fe0', .95, .016); E.tinta([(.33, .33), (.47, .33), (.44, -.03), (.36, -.03)], '#d6efff', .9, .016)
    for s, P in ((-1, [(-.03, .12), (.06, .20), (.12, .185), (.20, .285), (.215, .290), (.285, .385), (.300, .300), (.272, .245), (.318, .175), (.292, .110),
            (.345, .040), (.335, -.03), (-.03, -.03)]), (1, [(.83, .14), (.74, .225), (.69, .200), (.61, .300), (.590, .285), (.525, .380), (.495, .300),
            (.522, .235), (.470, .170), (.500, .105), (.452, .045), (.462, -.03), (.83, -.03)])):
        p = E.peca(P, ('#6a6f96', '#262844', (.40, .30), (.40 + s * .36, .05)), z=.010, alto=.022, larg=.035, jeito='chanfro', cai=.4)
        with E.dentro(p):
            E.risco([[(P[i][0], P[i][1]), (P[i][0] - s * .012 + dx, P[i][1] - .10), (P[i][0] + s * .03 + dx, P[i][1] - .22)] for i,
                    dx in ((1, .01), (3, -.02), (5, s * .02), (3, .05), (1, -.04))], [.003, .008, .003], .0026, .75)
            for x, y in (P[1], P[3], P[5]): E.tinta(np.array([(0, .004), (-.040, -.050), (-.018, -.038), (-.004, -.060), (.014, -.036), (.040, -.052)]) + (x, y), '#eef0f6', .95, .001)
    for x, y, k in ((.250, .430, 1.5), (.570, .415, 1.6), (.200, .375, .9), (.640, .365, 1.1), (.395, .330, .8), (.315, .345, 1.0), (.345, .245, .7), (.440, .215, .6), (.170, .440, .7), (.385, .120, .6), (.520, .445, .8),
        (.30, .45, .6)):
        E.peca(cv(np.array([(-.022, -.006), (-.010, .018), (.014, .016), (.024, -.002), (.006, -.018)]) * k + (x, y), 1), '#7d82a6', z=.018, alto=.012, larg=.01, jeito='chanfro', cai=.4)
    # the bolts
    def zig(a, l, n, seed, w=.016, c=C, dobra=.030):
        q = np.random.default_rng(seed)
        d = np.array([cos(a), sin(a)])
        m = np.array([-d[1], d[0]])
        P = [c + d * .10] + [c + d * (.10 + (l - .10) * i / n) + m * dobra * (-1) ** i * q.uniform(.6, 1.2) for i in range(1, n)] + [c + d * l]
        raio(E, P, w, z=.018, largo=w * 3.4)
        return P
    for a, l, n, s, w in ((2.52, .47, 6, 1, .017), (.70, .47, 6, 2, .017), (3.25, .42, 6, 3, .015), (-.10, .43, 6, 4, .015), (1.86, .40, 5, 5, .013),
            (1.18, .40, 5, 6, .013), (-1.555, .50, 6, 7, .021), (-2.55, .40, 5, 8, .012), (-.58, .40, 5, 9, .012)):
        P = zig(a, l, n, s, w)
        p = P[len(P) // 2]
        e = a + (.62 if s % 2 else -.62)
        raio(E, [p, p + np.array([cos(e), sin(e)]) * .05 + (.012, 0), p + np.array([cos(e), sin(e)]) * .11], w * .55, z=.017, largo=w * 1.8)
    for i in range(28):
        a = i * 2 * pi / 28 + .06
        R0, R1 = .255, .290 + .035 * (i % 2)
        E.fio([C + np.array([cos(a), sin(a)]) * R0, C + np.array([cos(a), sin(a)]) * R1], [.002, .008, .001], '#d8ecff', z=.012, alto=.004, roda=.3)
    # the hammer: it hangs in the air, a little turned; the strap still swings
    L = E.em(.446, .252, .415, .20)
    S = ab([(.0, -.22), (.13, -.36), (.30, -.34), (.38, -.18), (.30, -.05), (.17, -.06), (.08, -.13)], 9)
    L.fio(S, [.030, .045, .045, .035, .02], '#8a4a26', z=.028, alto=.03, cai=.4)
    L.risco(S, .010, .0012, .7, '#f0c890')
    L.fio([(0, -.20), (0, .50)], [.115, .125, .135], '#5a3018', z=.034, alto=.075, pontas=(0, 0), cai=.45)
    for s_ in (-1, 1): L.risco([ab([(s_ * -.060, y), (0, y + .035), (s_ * .060, y + .070)], 4) for y in np.linspace(-.17, .34, 8)], .016, .0020, .85, '#e6b870' if s_ > 0 else TREVA)
    anel(L, (0, .40), pi / 2, .185, .100, OURO_)
    anel(L, (0, -.19), pi / 2, .165, .085, OURO_)
    L.ouro(cv([(-.095, -.24), (.095, -.24), (.105, -.30), (.05, -.37), (0, -.385), (-.05, -.37), (-.105, -.30)], 5), alto=.07, z=.034)
    L.peca(bola(0, -.305, .038, n=16), '#d8301c', alto=.04, asp=.14, luz=.35, sobre=.03)
    cab = np.vstack([ab([(-.62, .50), (-.665, .72), (-.62, .97)], 7), ab([(-.50, .925), (-.28, .905)], 4), [(-.10, .985), (0, 1.09), (.10, .985)],
            ab([(.28, .905), (.50, .925)], 4), ab([(.62, .97), (.665, .72), (.62, .50)], 7), ab([(.48, .540), (.26, .530), (0, .490), (-.26, .530), (-.48, .540)], 7)])
    p = L.peca(cab, ('#a9bbd0', '#48566a', (0, 1.0), (0, .50)), z=.036, alto=.19, larg=.095, asp=.26, luz=.4, metal=.45, grao=.15, cai=.5, contorno=(.040, .014))
    with L.dentro(p):
        for s_ in (-1, 1):
            faixa_(L, ab([(s_ * .515, .50), (s_ * .540, .72), (s_ * .515, .96)], 6), .092, OURO_, 'pontos', '#d8301c', metal=1, asp=.3, sobre=.010)
            L.fio(ab([(s_ * .445, .52), (s_ * .465, .72), (s_ * .445, .94)], 6), .020, PRATA, metal=1, asp=.28, alto=.012, sobre=.008)
        # (the blows of the smith)
        for x, y in ((-.36, .88), (.30, .57), (-.18, .56), (.37, .83), (-.40, .62), (.12, .89), (-.05, .55), (.22, .86), (-.28, .74), (.33, .70)):
            L.barro(bola(x, y, .042, .034, n=18), -.030, .014, .35)
        L.risco([ab([(-.41, .555), (-.2, .562), (0, .545), (.2, .562), (.41, .555)], 6), ab([(-.42, .885), (-.24, .872), (0, .900), (.24, .872), (.42, .885)], 6)], .012, .0022, .85)
    # the whole face of the iron plaited: two beasts' bodies of silver and one gold ring that hold one another
    zt = float(np.quantile(E.F.z[E.F.z > .03], .80))
    t = np.linspace(0, 1, 150)
    fi = [(np.stack([-.400 + .800 * t, .722 + .118 * np.sin(t * 6 * pi + f) * np.sin(pi * np.clip(t * 1.02, 0, 1)) ** .35], 1), .034 * .415, c) for f, c in ((0, PRATA), (pi * 2 / 3, '#c8d4e4'), (pi * 4 / 3, OURO_))]
    trancado(L, fi, .006, .006, zt, roda=.7); a = np.linspace(0, 2 * pi, 80)
    for sx in (-1, 1):
        x, y = sx * .425, .722
        L.peca(cv([(x - sx * .06, y - .045), (x + sx * .015, y - .050), (x + sx * .050, y), (x + sx * .015, y + .050), (x - sx * .06, y + .045)], 6), PRATA, metal=1, asp=.3, alto=.03, sobre=.012)
        [L.peca(bola(x - sx * .005, y + v * .024, .011, n=12), '#d8301c', alto=.012, asp=.15, luz=.4, sobre=.004) for v in (-1, 1)]
    trancado(L, [(np.stack([.062 * np.sin(a + k * pi / 2), .975 + .036 * np.sin(2 * a)], 1), .015 * .415, OURO_) for k in (0,)], .004, .004, zt, roda=.6)
    luz(E, *(C + (-.015, .03)), .10, '#fff6d0', .25, .05)
    # the fly that spoiled the handle, walking on the strap
    M = E.em(.600, .185, .115, 2.05)
    [M.fio(ab(P, 5), .035, '#14100f', z=.040, alto=.02) for s_ in (-1, 1) for P in ([(.05, 0), (.22, s_ * .34), (.42, s_ * .42)],
            [(-.08, 0), (-.05, s_ * .38), (-.02, s_ * .58)], [(-.20, 0), (-.42, s_ * .34), (-.60, s_ * .42)])]
    M.peca(bola(-.34, 0, .34, .20, n=26), ('#4f7a5a', '#141c1a', (-.36, .06), .30), z=.041, alto=.14, asp=.2, luz=.35, cai=.5)
    M.risco([ab([(x, -.17), (x + .03, 0), (x, .17)], 4) for x in (-.52, -.38, -.24)], .03, .001, .8)
    M.peca(bola(.06, 0, .20, .18, n=22), '#2a2c38', z=.041, alto=.14, asp=.3, luz=.35)
    [M.peca(mo.poe(cv([(.04, 0), (-.30, .15), (-.72, .13), (-.80, .0), (-.42, -.07)], 6), 0, 0, -s_ * .30), '#cfe4ee', z=.046, alto=.03, asp=.2, luz=.1,
            cai=.3) if s_ > 0 else M.peca(mo.poe(cv([(.04, 0), (-.30, -.15), (-.72, -.13), (-.80, .0), (-.42, .07)], 6), 0, 0, .30), '#cfe4ee', z=.046, alto=.03,
            asp=.2, luz=.1, cai=.3) for s_ in (-1, 1)]
    M.peca(bola(.30, 0, .13, .15, n=20), '#1c1a22', z=.042, alto=.10, asp=.3)
    [M.peca(bola(.34, s_ * .10, .085, n=16), ('#ff8a5a', '#a8201a', (.33, s_ * .13), .10), z=.045, alto=.06, asp=.15, luz=.3) for s_ in (-1, 1)]
    return acaba_entalhe(E, .35, viva=1.20, vinheta=.14)


FAZ = dict(sleipnir=sleipnir, runas=runas, hel=hel, baldur=baldur, skadi=skadi, sigurd=sigurd, nidhogg=nidhogg, volva=volva, ratatoskr=ratatoskr, drakkar=drakkar, mjolnir=mjolnir)
if __name__ == '__main__': banca('nordico', FAZ)
