# pacote: the pack of a people's noble art — the sets of pictures (colour, relief, AO/roughness/metal) and the shapes
# (points, normals, uv, index, in levels) — written as js/nobre-<povo>.js, which the game reads (js/nobre3d.js,
# G.Nobre3D.receive). The format is the contract's: planos/vitrine.md §3. Units are metres, Y up, the front toward +Z;
# v = 0 is the foot of a picture (its last row).
#
#   from pacote import Pacote
#   P = Pacote('grego')
#   P.tex('trono', a, n, o, heroi=True)          # numpy (h, w, 3): a sRGB 0..1 (or uint8), n unit vectors or 0..1, o AO, roughness, metal 0..1
#   P.modelo('trono', 'trono', [(V, N, UV, F), (V1, N1, UV1, F1)], anc={'assento': (0, .5, .1)})
#   P.trim('friso', 'faixas', v=(.62, .74), h=.9, len=3.6); P.tile('reboco', 'parede', (2.4, 2.4)); P.mural('emblema', 'piso', (0, 0, .5, .5), (3.2, 3.2))
#   P.grava()                                    # js/nobre-grego.js, and -2, -3… when it grows past PARTE; says what weighs what
#   Pacote('grego', 'corte')                     # a group of its own (GRUPOS, D-1206): js/nobre-grego-corte.js, that only the rooms drawing with it ask for
#   python arte/nobre/pacote.py confere [povo]   # reads the packs back and checks them against the contract
#   python arte/nobre/pacote.py prova            # the packer's own proof, in a folder of its own: the groups apart, what each file asks for, what confere refuses
#   python arte/nobre/pacote.py lista povo       # the first file of the people asks for all the others there are (mais): after a file is born or dies
import base64, io, json, os, re, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
JS = os.path.join(ROOT, 'js')
PARTE = 8 * 1024 * 1024    # (a file of the pack at most)
TOTAL = 14 * 1024 * 1024   # (a people's pack at most — palace and temple: the contract's budget, D-1288)
GRUPOS = {'corte': int(6.5 * 1024 * 1024), 'disco': 1536 * 1024, 'anel': 1536 * 1024, 'barra': 1536 * 1024, 'fio': 1536 * 1024, 'grao': 1536 * 1024, 'mesa': 2048 * 1024, 'cozinha': 3072 * 1024, 'miudo': 2048 * 1024, 'fogo': 1024 * 1024, 'armas': 3072 * 1024, 'casa': 1536 * 1024, 'taverna': 3072 * 1024}  # (the pack's other groups and what each may weigh, apart from the first: 'corte', the lived palace's — the banquet, the treasury, the study —,
#                            come only when a room whose recipe says «grupo» is opened: js/nobre3d.js N.want(povo, g), D-1206; and the moneys of the
#                            pack every people shares, 'bens' — a group each form of coin —, that come only where a people of that coin shows its treasury; 'mesa', the plain things of a table and a larder, 'cozinha', what is cooked and hung in a kitchen, 'miudo', the small lamps, the cups, the pegs, and 'fogo', the brazier and the pine torch, only in a seat of power: D-1107; as 'armas', the arms of the six peoples: D-1105b)
SO = ('casa', 'taverna')  # (the groups that come ALONE — the same list as N.SO, js/nobre3d.js, qa/visual/nobre.js n10 —: the piece of a people's poor houses, its tavern. No palace stands in
#                            a poor street, and its fourteen megabytes are not brought down for a lararium of lime: every picture such a group is drawn with is its own, D-1540)
Q = dict(a=88, n=90, o=84)  # (the pictures' qualities: colour in WebP; relief and ORM in JPEG 4:4:4 — WebP's halved chroma smears both)
CONTORNO = .25   # (what a far level may lose of its outline: the good ones lose under .08, the leaves about .2)
TETO = {'trono': 20000, 'coluna': 9000, 'estatua': 12000, 'deusa': 12000, **dict.fromkeys(('cratera', 'harpa', 'biombo', 'parede', 'aparador', 'arca', 'cofre', 'estante', 'leito', 'cama'), 9000)}  # (triangles, by the first word of a model's name; the others 6000. The nine thousand: what a room of the lived palace may have for its hero, D-1206)


def _u8(a):
    a = np.asarray(a)
    if a.dtype != np.uint8: a = np.clip(np.round(a.astype(np.float32) * 255), 0, 255).astype(np.uint8)
    if a.ndim == 2: a = np.repeat(a[..., None], 3, -1)
    return a[..., :3]


def vetores(n):
    """A relief as unit vectors, whether it came as vectors or as a picture (0..1, 0..255). Told by the length — a vector's is 1 —, never by
    its least number: a relief quite flat, (0, 0, 1), has nothing below nought and was taken for a picture, every face of it lit from a corner (L-2499)."""
    n = np.asarray(n); n = n[..., :3].astype(np.float32) / (255. if n.dtype == np.uint8 else 1.); l = np.linalg.norm(n, axis=-1, keepdims=True)
    if np.median(np.abs(l - 1)) > .02: n = n * 2 - 1; l = np.linalg.norm(n, axis=-1, keepdims=True)
    return n / np.maximum(l, 1e-6)


def _nor8(n):
    if np.asarray(n).dtype == np.uint8: return np.asarray(n)[..., :3]
    return np.clip(np.round((vetores(n) * .5 + .5) * 255), 0, 255).astype(np.uint8)


def _uri(im, fmt, q):
    f = io.BytesIO()
    if fmt == 'webp': im.save(f, 'WEBP', quality=q, method=6)
    else: im.save(f, 'JPEG', quality=q, subsampling=0, optimize=True)
    return 'data:image/%s;base64,%s' % (fmt, base64.b64encode(f.getvalue()).decode())


# The fine press (D-1095e). WebP keeps the colour at half the picture's size: a red lily a line thick on blue comes back magenta, the edge of a carving smeared of
# what is beside it. The picture is bent beforehand, so that what the reader gives back is right: at every texel what counts most — a picture's light, a relief's two
# slopes —, and the colour of every four taken together. Measured on the first cities' coffer: a picture, at the same quality, 6 % heavier and a tenth less of its colour
# lost (a red line a texel thick, a quarter less); a relief 7 % lighter, and its worst hundredth 17.7 degrees out instead of 22.
_YUV = np.array([[.25678824, .50412941, .09790588], [-.14822290, -.29099279, .43921569], [.43921569, -.36778831, -.07142737]]); _RGB = np.linalg.inv(_YUV); _ZERO = np.array([16., 128, 128])
LUZ, ENCOSTAS = (.299, .587, .114), (1., 1., .3)


def _dobra(c):
    """The half-size colour as the reader gives it back: nine parts of its own, three of each neighbour, one of the corner's."""
    p = np.pad(c, ((1, 1), (1, 1), (0, 0)), 'edge'); h, w = c.shape[:2]; o = np.empty((h * 2, w * 2, c.shape[2]))
    for i, a in ((0, 0), (1, 2)):
        for j, b in ((0, 0), (1, 2)): o[i::2, j::2] = (9 * c + 3 * p[a:a + h, 1:-1] + 3 * p[1:-1, b:b + w] + p[a:a + h, b:b + w]) / 16
    return o


def fino(x, conta=LUZ, voltas=8):
    """A picture (uint8) bent for WebP; conta: what of its three numbers must come back exact at every texel."""
    x = np.asarray(x, np.float64); h, w = x.shape[:2]; k = np.array(conta) / np.sum(conta); meia = lambda c: c.reshape(h // 2, 2, w // 2, 2, 2).mean((1, 3)); volta = lambda y, c: (np.concatenate([y, c], -1) - _ZERO) @ _RGB.T
    q = x @ _YUV.T + _ZERO; y, c = q[..., :1], meia(q[..., 1:])
    for _ in range(voltas): e = x - volta(y, _dobra(c)); y = y + (e @ k)[..., None] / 1.164; c = c + meia((e @ _YUV.T)[..., 1:])
    return np.clip(np.round(volta(np.clip(y, 16, 235), c.repeat(2, 0).repeat(2, 1))), 0, 255).astype(np.uint8)


def _figura(x, q, fmt, conta):
    """A picture pressed: q its quality, or its format too — ('webp', 62), ('jpeg', 90), ('fino', 50)."""
    fmt, q = q if isinstance(q, tuple) else (fmt, q)
    return _uri(Image.fromarray(fino(x, conta) if fmt == 'fino' else x), 'webp' if fmt == 'fino' else fmt, q)


def _leve(o, q):
    """AO and roughness in R and G, and the metal as the alpha's upper half (128 none, 255 metal — never nought: a browser that multiplies the
    colour by its alpha must still be able to give the shadow back). WebP keeps an alpha to the letter: ten thousand bytes for a set's gold."""
    m = o[..., 2] > 127; return _uri(Image.fromarray(np.dstack([o[..., 0], o[..., 1], np.full_like(o[..., 0], 255), np.where(m, 255, 128).astype(np.uint8)])), 'webp', q)


def _oct(N):
    N = np.asarray(N, np.float64); N = N / np.maximum(np.abs(N).sum(1, keepdims=True), 1e-9)
    x, y, z = N[:, 0].copy(), N[:, 1].copy(), N[:, 2]; m = z < 0
    ax, ay = np.abs(x), np.abs(y); sx, sy = np.where(x >= 0, 1, -1), np.where(y >= 0, 1, -1)
    x[m], y[m] = ((1 - ay) * sx)[m], ((1 - ax) * sy)[m]
    return np.round(np.stack([x, y], 1) * 127).astype(np.int8)


def _b(a): return base64.b64encode(a.tobytes()).decode()


def solda(V, N, UV, F, casa=1e-5):
    """Points alike (place, normal, uv) made one: a triangle soup from a baker back to an index."""
    V, N, UV = np.asarray(V, np.float32), np.asarray(N, np.float32), np.asarray(UV, np.float32); F = np.asarray(F).reshape(-1)
    k = np.concatenate([np.round(V / casa), np.round(N * 500), np.round(UV * 65535)], 1).astype(np.int64)
    _, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    return V[first], N[first], UV[first], inv.reshape(-1)[F].reshape(-1, 3)


class Pacote:
    def __init__(self, povo, grupo=''):
        assert not grupo or grupo in GRUPOS, 'não sei do grupo «%s» (%s)' % (grupo, ', '.join(GRUPOS)); self.povo, self.grupo = povo, grupo; self.d = dict(tex={}, modelos={}, trims={}, tiles={}, murais={})

    def tex(self, nome, a, n, o, heroi=False, q=None, leve=False):
        """q: the qualities; a and n may say their format too: ('webp', 62) — for a broad relief: half the JPEG's weight, a tenth of the steepness lost —,
        ('fino', 50) — WebP by the fine press: thin drawing and carved edges keep their own colour.
        leve: the AO and the polish in WebP and the metal, whole, in its alpha (D-1214) — a third of the JPEG's weight, and the gold's edges exact."""
        q = dict(Q, **(q or {})); a, n, o = _u8(a), _nor8(n), _u8(o); h, w = a.shape[:2]
        for s in (w, h): assert s in (128, 256, 512, 1024, 2048), 'lado %d: potência de 2 até 2048' % s
        t = dict(w=w, h=h, a=_figura(a, q['a'], 'webp', LUZ), n=_figura(n, q['n'], 'jpeg', ENCOSTAS), o=_leve(o, q['o']) if leve else _uri(Image.fromarray(o), 'jpeg', q['o']))
        if heroi: t['heroi'] = 1
        self.d['tex'][nome] = t; return t

    def modelo(self, nome, set, lods, anc=None, duplo=False):
        box = None; out = []
        for V, N, UV, F in lods:
            V, N, UV = np.asarray(V, np.float64).reshape(-1, 3), np.asarray(N, np.float64).reshape(-1, 3), np.asarray(UV, np.float64).reshape(-1, 2); F = np.asarray(F).reshape(-1)
            lo, hi = V.min(0), V.max(0); hi = np.maximum(hi, lo + 1e-4); u0, u1 = UV.min(0), UV.max(0); u1 = np.maximum(u1, u0 + 1e-5); b = [round(float(x), 5) for x in (*lo, *hi)]
            i32 = len(V) > 65535
            L = dict(nv=len(V), nt=len(F) // 3, p=_b(np.round((V - lo) / (hi - lo) * 65535).astype('<u2')), n=_b(_oct(N)), t=_b(np.round((UV - u0) / (u1 - u0) * 65535).astype('<u2')),
                     i=_b(F.astype('<u4' if i32 else '<u2')), ub=[round(float(x), 6) for x in (*u0, *u1)])
            if i32: L['i32'] = 1
            if box is None: box = b
            else: L['box'] = b
            out.append(L)
        m = dict(set=set, box=box, lod=out)
        if anc: m['anc'] = {k: [round(float(x), 4) for x in v] for k, v in anc.items()}
        if duplo: m['duplo'] = 1
        self.d['modelos'][nome] = m; return m

    def trim(self, nome, set, v, h, len): self.d['trims'][nome] = dict(set=set, v=[round(float(x), 6) for x in v], h=h, len=len)
    def tile(self, nome, set, m): self.d['tiles'][nome] = dict(set=set, m=[float(x) for x in m])
    def mural(self, nome, set, uv, m): self.d['murais'][nome] = dict(set=set, uv=[round(float(x), 6) for x in uv], m=[float(x) for x in m])

    def grava(self, sufixo='', pasta=None):
        """sufixo: a part of its own ('-2'…) when two workshops write one people's pack; the first file must then list it (mais)."""
        dump = lambda x: json.dumps(x, separators=(',', ':'), ensure_ascii=False); base = _base(self.povo, self.grupo) + sufixo
        itens = [(k, n, v, len(dump(v))) for k in self.d for n, v in self.d[k].items()]; partes = [[]]; soma = 0
        for it in sorted(itens, key=lambda q: (q[0] == 'tex' or q[0] == 'modelos', -q[3])):
            if soma + it[3] > PARTE and partes[-1]: partes.append([]); soma = 0
            partes[-1].append(it); soma += it[3]
        mais = list(getattr(self, 'mais', [])) + ['%s-p%d.js' % (base, k + 2) for k in range(len(partes) - 1)]; total = 0
        for f in os.listdir(pasta or JS):
            if re.match(re.escape(base) + r'-p\d+\.js$', f): os.remove(os.path.join(pasta or JS, f))
        for k, its in enumerate(partes):
            d = {'v': 1}
            if self.grupo: d['g'] = self.grupo
            if self.grupo in SO: d['so'] = 1
            for kind, n, v, _ in its: d.setdefault(kind, {})[n] = v
            if k == 0 and mais: d['mais'] = mais
            f = os.path.join(pasta or JS, base + ('' if k == 0 else '-p%d' % (k + 1)) + '.js')
            with open(f, 'w', encoding='utf-8') as fo:
                fo.write("// %s: made by arte/nobre (povos/%s.py) — never by hand: the pictures and the shapes of the people's noble art (planos/vitrine.md §3)\n" % (os.path.basename(f), self.povo))
                fo.write('G.Nobre3D.receive(%s,%s);\n' % (json.dumps(self.povo), dump(d)))
            z = os.path.getsize(f); total += z; print('%s: %.2f MB' % (os.path.basename(f), z / 1048576))
        for it in sorted(itens, key=lambda q: -q[3])[:24]: print('   %-9s %-22s %7.0f KB%s' % (it[0], it[1], it[3] / 1024, '' if it[0] != 'modelos' else '   ' + ' / '.join(str(L['nt']) for L in it[2]['lod']) + ' tri'))
        return total


    def troca(self, sufixo='', fora=(), pasta=None):
        """Only the changed pieces of a file that is already there (its sufixo: '', '-2'…): what this bench holds goes over what the file has, what fora
        names goes out of it, whatever its kind, and everything else stays byte for byte — a hand that made one picture again needs no draft of the others (D-1251)."""
        f = os.path.join(pasta or JS, _base(self.povo, self.grupo) + sufixo + '.js'); s = open(f, encoding='utf-8').read(); i, j = s.index('receive('), s.rindex(')'); povo, d = s[i + 8:j].split(',', 1); assert json.loads(povo) == self.povo; d = json.loads(d); novo = {k: dict(d.get(k, {})) for k in self.d}
        for n in fora: assert any(n in novo[k] for k in novo), '%s não tem «%s»' % (os.path.basename(f), n); [novo[k].pop(n, None) for k in novo]
        for k in self.d: novo[k].update(self.d[k])
        out = {k: v for k, v in d.items() if k not in novo}; out.update({k: v for k, v in novo.items() if v}); mais = out.pop('mais', None)
        if mais is not None: out['mais'] = mais
        s = s[:i] + 'receive(%s,%s' % (povo, json.dumps(out, separators=(',', ':'), ensure_ascii=False)) + s[j:]; assert len(s.encode()) <= PARTE, 'passa de um arquivo'; open(f, 'w', encoding='utf-8').write(s); print('%s: %.2f MB' % (os.path.basename(f), len(s.encode()) / 1048576))


# ------------------------------ the files of a people ------------------------------
def _base(povo, g=''): return 'nobre-' + povo + ('-' + g if g else '')
def _grupo(povo, f):
    """The group a file of the people is of: '' the first (halls, fronts, temples)."""
    m = re.match(r'nobre-%s-([a-z]+)(-|\.js$)' % re.escape(povo), f); return m.group(1) if m and m.group(1) in GRUPOS else ''
def _json(f): q = open(f, encoding='utf-8').read(); return json.loads(q[q.index('receive(') + 8:q.rindex(')')].split(',', 1)[1])


# ------------------------------ read back ------------------------------
def le(povo, pasta=None):
    """The whole pack, its groups together. de: which group each name is of; pesos: what each weighs; fora: files that say another group than their name's."""
    d = dict(tex={}, modelos={}, trims={}, tiles={}, murais={}); peso = 0; dois = []; de = {}; pesos = {}; fora = []
    for f in sorted(os.listdir(pasta or JS)):
        if not re.match(r'nobre-%s(-[\w-]+)?\.js$' % povo, f): continue
        z = os.path.getsize(os.path.join(pasta or JS, f)); g = _grupo(povo, f); peso += z; pesos[g] = pesos.get(g, 0) + z; q = _json(os.path.join(pasta or JS, f)); fora += [f] if q.get('g', '') != g or bool(q.get('so')) != (g in SO) else []
        for k in d: dois += ['%s %s' % (k, n) for n in q.get(k, {}) if n in d[k]]; d[k].update(q.get(k, {})); de.update({(k, n): g for n in q.get(k, {})})
    d.update(peso=peso, dois=dois, de=de, pesos=pesos, fora=fora); return d


def figura(uri):
    im = Image.open(io.BytesIO(base64.b64decode(uri.split(',', 1)[1])))
    if im.mode != 'RGBA': return np.asarray(im.convert('RGB'))
    q = np.asarray(im); return np.dstack([q[..., :2], np.minimum(q[..., 2], np.clip(q[..., 3].astype(np.int16) * 2 - 255, 0, 255)).astype(np.uint8)])  # (the metal in the alpha: _leve)


def forma(m, k=0):
    L = m['lod'][min(k, len(m['lod']) - 1)]; b = np.array(L.get('box', m['box'])); g = lambda s, t: np.frombuffer(base64.b64decode(s), t)
    V = b[:3] + g(L['p'], '<u2').reshape(-1, 3) / 65535 * (b[3:] - b[:3]); o = g(L['n'], np.int8).reshape(-1, 2) / 127; z = 1 - np.abs(o).sum(1); x, y = o[:, 0].copy(), o[:, 1].copy(); m2 = z < 0
    ax, ay = np.abs(x), np.abs(y); x2, y2 = (1 - ay) * np.where(x >= 0, 1, -1), (1 - ax) * np.where(y >= 0, 1, -1); x[m2], y[m2] = x2[m2], y2[m2]
    N = np.stack([x, y, z], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); ub = np.array(L.get('ub', [0, 0, 1, 1]))
    UV = ub[:2] + g(L['t'], '<u2').reshape(-1, 2) / 65535 * (ub[2:] - ub[:2]); return V, N, UV, g(L['i'], '<u4' if L.get('i32') else '<u2').reshape(-1, 3)


def _outros(povo, pasta=None, g=''):
    """The files of a group besides its first."""
    return sorted(f for f in os.listdir(pasta or JS) if re.match(r'nobre-%s-[\w-]+\.js$' % povo, f) and _grupo(povo, f) == g and f != _base(povo, g) + '.js')
def _pedidos(povo, pasta=None, g=''):
    """Every file the game comes to ask, beginning by the group's first."""
    tem = []; fila = [_base(povo, g) + '.js']
    while fila:
        f = fila.pop(0)
        if f in tem: continue
        tem.append(f); a = os.path.join(pasta or JS, f)
        if os.path.exists(a): fila += _json(a).get('mais', [])
    return tem


def lista(povo, pasta=None):
    """The first file of the people — and of each group there is — asks for all the others of it on the disk: the workshops write theirs apart, in their own branches."""
    for g in [''] + [g for g in GRUPOS if any(_grupo(povo, f) == g for f in os.listdir(pasta or JS) if f.startswith('nobre-%s-' % povo))]:
        f = os.path.join(pasta or JS, _base(povo, g) + '.js'); out = _outros(povo, pasta, g)
        if os.path.exists(f): s = open(f, encoding='utf-8').read()
        else: s = "// %s: made by arte/nobre — never by hand: the pictures and the shapes of the people's noble art (planos/vitrine.md §3)\nG.Nobre3D.receive(%s,{\"v\":1%s});\n" % (os.path.basename(f), json.dumps(povo), (',"g":"%s"' % g if g else '') + (',"so":1' if g in SO else ''))
        i, j = s.index('receive(') + 8, s.rindex(')'); nome, corpo = s[i:j].split(',', 1); d = json.loads(corpo); d.pop('mais', None)
        if out: d['mais'] = out
        with open(f, 'w', encoding='utf-8') as fo: fo.write(s[:i] + nome + ',' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + s[j:])
        print('%s pede: %s' % (os.path.basename(f), ', '.join(out) or 'só ele'))


def contorno(perto, longe, lado=160):
    """How much of a piece's outline its far level loses: along the worst of the three axes, the points that only one of the two covers, over the largest
    face of the piece (the holes filled: a far leaf may close them). Of a piece taller than a man nobody sees the top; under 90 cm it counts by its size.
    A decimated far level shrinks at its open edges and takes boards apart (L-2695)."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import binary_fill_holes
    a0 = perto[0].min(0); vai = perto[0].max(0) - a0; passo = (lado - 3) / max(vai.max(), 1e-6)
    def sombra(m, k):
        o = [j for j in range(3) if j != k]; im = Image.new('1', (lado, lado)); d = ImageDraw.Draw(im); q = (m[0][:, o] - a0[o]) * passo + 1
        for t in np.asarray(m[3]).reshape(-1, 3): d.polygon([tuple(q[j]) for j in t], fill=1, outline=1)
        return binary_fill_holes(np.asarray(im))
    S = [(sombra(perto, k), sombra(longe, k)) for k in range(3) if k != 1 or vai[1] < 1.8]
    return min(1, vai.max() / .9) * max(int((x ^ y).sum()) for x, y in S) / max(1, max(int(x.sum()) for x, y in S))


def _chega(figuras, peca):
    """Are the pictures of one group there when a piece of another is drawn? Its own, always; the halls' too, but not for a group that comes alone (SO, D-1540)."""
    return figuras == peca or (not figuras and peca not in SO)


def confere(povo, pasta=None):
    d = le(povo, pasta); bad = []; say = bad.append; ped = {g: _pedidos(povo, pasta, g) for g in d['pesos']}
    for g in d['pesos']:
        for f in _outros(povo, pasta, g):
            if f not in ped[g]: say('%s: ninguém o pede, e nunca chega ao jogo (pacote.py lista %s)' % (f, povo))
        for f in ped[g]:
            if not os.path.exists(os.path.join(pasta or JS, f)): say('%s: pedido, e não existe' % f)
            elif _grupo(povo, f) != g: say('%s: pedido pelo grupo «%s», e é do «%s»' % (f, g or 'das salas', _grupo(povo, f) or 'das salas'))
        teto = GRUPOS.get(g, TOTAL)
        if d['pesos'][g] > teto: say('o pacote%s pesa %.1f MB, o teto é %.1f' % (' «%s»' % g if g else '', d['pesos'][g] / 1048576, teto / 1048576))
    for f in d['fora']: say('%s: diz um grupo que não é o do nome dele, ou não diz se vem sozinho' % f)
    for n in d['dois']: say('%s: em dois arquivos do pacote — o que chega por último toma o lugar do outro (dê outro nome a um deles)' % n)  # (L-2577)
    for n, t in d['tex'].items():
        if any(v < 4 or v > 2048 or v & (v - 1) for v in (t['w'], t['h'])): say('%s: %dx%d não é potência de 2 até 2048 (a página o recusa: qa/visual/nobre.js n1)' % (n, t['w'], t['h']))
        for k in 'ano':
            im = figura(t[k])
            if im.shape[:2] != (t['h'], t['w']): say('%s.%s: %s, o pacote diz %dx%d' % (n, k, im.shape, t['w'], t['h']))
            if k == 'n':
                q = im[..., :3].reshape(-1, 3).mean(0)
                if abs(q[0] - 128) > 20 or abs(q[1] - 128) > 20 or q[2] < 170: say('%s.n: o relevo pende para um lado (a média é %s; a de um relevo certo, perto de 128 128 240)' % (n, q.round().astype(int).tolist()))
    for n in sorted({m['set'] for m in d['modelos'].values()} & set(d['tex'])):  # (a sculpture's metal is gold or paint, never half: a point between is a blurred edge — D-1214)
        q = figura(d['tex'][n]['o'])[..., 2].astype(float) / 255; meio = 100 * float(((q > .2) & (q < .8)).mean())
        if meio > 9: say('%s.o: o metal pela metade em %.1f %% dos pontos (as bordas do ouro borradas: guarde-o inteiro)' % (n, meio))
    for n, m in d['modelos'].items():
        if m['set'] not in d['tex']: say('%s: sem as figuras %s' % (n, m['set']))
        elif not _chega(d['de'][('tex', m['set'])], d['de'][('modelos', n)]): say('%s: com as figuras %s, de um grupo que pode não ter chegado (%s)' % (n, m['set'], d['de'][('tex', m['set'])] or 'das salas'))
        teto = TETO.get(n.split('-')[0], 6000)
        for k in range(len(m['lod'])):
            V, N, UV, F = forma(m, k); L = m['lod'][k]
            if len(V) != L['nv'] or len(F) != L['nt'] or F.max() >= len(V): say('%s@%d: as contas não batem' % (n, k))
            if k == 0 and len(F) > teto: say('%s: %d triângulos, o teto é %d' % (n, len(F), teto))
            if k == 1 and len(F) > .3 * m['lod'][0]['nt'] + 60: say('%s: o nível de longe com %d de %d' % (n, len(F), m['lod'][0]['nt']))
            if k == 1 and (c := contorno(forma(m, 0), (V, N, UV, F))) > CONTORNO: say('%s: o nível de longe perde %.0f %% do contorno (faça-o à mão, de formas inteiras, com o mesmo recorte: L-2695)' % (n, 100 * c))
        if len(m['lod']) < 2 and m['lod'][0]['nt'] > 400: say('%s: sem o nível de longe' % n)
    for kind in ('trims', 'tiles', 'murais'):
        for n, t in d[kind].items():
            if t['set'] not in d['tex']: say('%s %s: sem as figuras %s' % (kind, n, t['set']))
            elif not _chega(d['de'][('tex', t['set'])], d['de'][(kind, n)]): say('%s %s: com as figuras %s, de um grupo que pode não ter chegado (%s)' % (kind, n, t['set'], d['de'][('tex', t['set'])] or 'das salas'))
    print('%s: %.2f MB%s, %d jogos de figuras, %d modelos, %d faixas, %d ladrilhos, %d murais — %s' % (povo, d['pesos'].get('', 0) / 1048576, ''.join(' + %s %.2f' % (g, z / 1048576) for g, z in d['pesos'].items() if g), len(d['tex']), len(d['modelos']), len(d['trims']), len(d['tiles']), len(d['murais']), 'confere' if not bad else 'NÃO CONFERE'))
    for b in bad: print('   ' + b)
    return bad


def prova():
    import contextlib, tempfile
    global PARTE; ruim = []; tudo = dict(GRUPOS); parte = PARTE
    def ok(que, c): print('  %s %s' % ('ok   ' if c else 'FALHA', que)); ruim.append(que) if not c else None
    def quieto(fn, *a, **k):
        with contextlib.redirect_stdout(io.StringIO()): return fn(*a, **k)
    V = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], float); N = np.tile([0, 0, 1.], (4, 1)); peca = [(V, N, V[:, :2], np.array([[0, 1, 2], [0, 2, 3]]))]; ruido = np.random.default_rng(1)
    def figs(P, nome): P.tex(nome, ruido.random((128, 128, 3)), np.dstack([np.zeros((128, 128)), np.zeros((128, 128)), np.ones((128, 128))]), np.dstack([np.ones((128, 128)), np.full((128, 128), .5), np.zeros((128, 128))]))
    with tempfile.TemporaryDirectory() as D:
        try:
            A = Pacote('prova'); figs(A, 'muro'); A.modelo('banco', 'muro', peca); quieto(A.grava, pasta=D); B = Pacote('prova'); figs(B, 'chao'); B.tile('laje', 'chao', (1, 1)); quieto(B.grava, sufixo='-2', pasta=D)
            PARTE = 8 * 1024; C = Pacote('prova', 'corte'); figs(C, 'prata'); figs(C, 'couro'); C.modelo('leito', 'couro', peca); C.modelo('mesa', 'muro', peca); C.trim('barra', 'prata', (0, 1), .2, 1); quieto(C.grava, pasta=D); PARTE = parte; quieto(lista, 'prova', D)
            tem = sorted(os.listdir(D)); ok('o grupo em arquivos seus: ' + ', '.join(tem), [f for f in tem if _grupo('prova', f) == 'corte'] == [f for f in tem if 'corte' in f] and 'nobre-prova-corte-p2.js' in tem and _grupo('prova', 'nobre-prova-2.js') == '' and _grupo('prova', 'nobre-prova-p2.js') == '')
            ok('o primeiro do povo pede o -2, e nunca os do grupo', _json(os.path.join(D, 'nobre-prova.js')).get('mais') == ['nobre-prova-2.js']); ok('o primeiro do grupo pede os outros seus, e cada um diz o grupo', _json(os.path.join(D, 'nobre-prova-corte.js')).get('mais') == [f for f in tem if '-corte-p' in f] and all(_json(os.path.join(D, f)).get('g') == 'corte' for f in tem if 'corte' in f))
            ok('confere: a mesa do grupo com o muro das salas pode', not quieto(confere, 'prova', D)); T = Pacote('prova', 'corte'); T.modelo('leito', 'prata', peca); onde = next(f for f in tem if 'leito' in _json(os.path.join(D, f)).get('modelos', {})); quieto(T.troca, sufixo=onde[len('nobre-prova-corte'):-3], pasta=D); d = le('prova', D); ok('uma peça trocada no arquivo do grupo, o resto como estava', d['modelos']['leito']['set'] == 'prata' and d['modelos']['mesa']['set'] == 'muro' and not d['dois'] and not d['fora'])
            GRUPOS['corte'] = 1000; r = quieto(confere, 'prova', D); GRUPOS.update(tudo); ok('acusa o grupo que passa do seu teto', any('«corte» pesa' in q for q in r))
            M = Pacote('prova'); M.modelo('trave', 'prata', peca); quieto(M.troca, sufixo='-2', pasta=D); r = quieto(confere, 'prova', D); ok('acusa a peça das salas com as figuras do grupo', any(q.startswith('trave: com as figuras prata') for q in r))
            M = Pacote('prova'); M.modelo('mesa', 'muro', peca); quieto(M.grava, sufixo='-3', pasta=D); r = quieto(confere, 'prova', D); ok('acusa o mesmo nome em dois grupos, e o arquivo que ninguém pede', any('mesa: em dois' in q for q in r) and any(q.startswith('nobre-prova-3.js: ninguém o pede') for q in r))
            K = Pacote('prova', 'casa'); figs(K, 'cal'); K.modelo('larario', 'cal', peca); quieto(K.grava, pasta=D); quieto(lista, 'prova', D); q = _json(os.path.join(D, 'nobre-prova-casa.js')); r = quieto(confere, 'prova', D)
            ok('o grupo que vem sozinho diz que vem, com as suas figuras confere, e o primeiro do povo não o pede (D-1540)', q.get('so') == 1 and q.get('g') == 'casa' and not any('larario' in x or 'casa' in x for x in r) and 'nobre-prova-casa.js' not in _json(os.path.join(D, 'nobre-prova.js')).get('mais', []))
            K = Pacote('prova', 'casa'); figs(K, 'cal'); K.modelo('larario', 'muro', peca); quieto(K.grava, pasta=D); r = quieto(confere, 'prova', D); ok('acusa a peça da casa com as figuras dos salões, que ela não traz', any(x.startswith('larario: com as figuras muro') for x in r))
            a = os.path.join(D, 'nobre-prova-casa.js'); q = open(a, encoding='utf-8').read(); open(a, 'w', encoding='utf-8').write(q.replace('"so":1,', '')); r = quieto(confere, 'prova', D); ok('acusa o que não diz que vem sozinho', any(x.startswith('nobre-prova-casa.js: diz') for x in r)); os.remove(a)
            f = os.path.join(D, 'nobre-prova-corte.js'); q = open(f, encoding='utf-8').read(); open(f, 'w', encoding='utf-8').write(q.replace('"g":"corte",', '')); r = quieto(confere, 'prova', D); ok('acusa o arquivo que não diz o seu grupo', any('diz um grupo que não é o do nome' in x for x in r))
            def cubo(k): v = np.array([[x, y, z] for x in (0, k) for y in (0, k) for z in (0, k)], float); return (v, np.tile([0, 0, 1.], (8, 1)), v[:, :2], np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]]))
            y, x = np.mgrid[:128, :128]; q = np.where(((x + y // 2) % 16 < 1)[..., None], (150, 40, 26), (31, 75, 102)).astype(np.uint8); perto = lambda u: float(np.abs(figura(u).astype(float) - q)[..., :3][q[..., 0] == 150].mean()); g, h = _figura(q, 60, 'webp', LUZ), _figura(q, ('fino', 60), 'webp', LUZ)
            ok('a prensa fina: o fio vermelho no azul erra um quinto menos (%.1f contra %.1f), e sem ela nada muda' % (perto(h), perto(g)), perto(h) < perto(g) * .8 and g == _uri(Image.fromarray(q), 'webp', 60) and _figura(q, 60, 'jpeg', ENCOSTAS) == _uri(Image.fromarray(q), 'jpeg', 60))
            ok('o contorno: o longe inteiro não perde nada, o que encolhe um terço perde mais do que pode', contorno(cubo(1.), cubo(1.)) == 0 and contorno(cubo(1.), cubo(.7)) > CONTORNO)  # (L-2695)
        finally: PARTE = parte; GRUPOS.update(tudo)
    print('PASSOU' if not ruim else 'FALHOU: ' + '; '.join(ruim)); return ruim


if __name__ == '__main__':
    if sys.argv[1:2] == ['prova']: sys.exit(1 if prova() else 0)
    if sys.argv[1:2] == ['lista']: [lista(q) for q in sys.argv[2:]]; sys.exit(0)
    povos = sys.argv[2:] or sorted({re.match(r'nobre-(\w+)', f).group(1) for f in os.listdir(JS) if re.match(r'nobre-\w+(-[\w-]+)?\.js$', f)})
    sys.exit(1 if sum(len(confere(p)) for p in povos) else 0)
