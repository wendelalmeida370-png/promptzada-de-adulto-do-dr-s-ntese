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
#   python arte/nobre/pacote.py confere [povo]   # reads the packs back and checks them against the contract
#   python arte/nobre/pacote.py lista povo       # the first file of the people asks for all the others there are (mais): after a file is born or dies
import base64, io, json, os, re, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
JS = os.path.join(ROOT, 'js')
PARTE = 8 * 1024 * 1024    # (a file of the pack at most)
TOTAL = 14 * 1024 * 1024   # (a people's pack at most — palace and temple: the contract's budget, D-1288)
Q = dict(a=88, n=90, o=84)  # (the pictures' qualities: colour in WebP; relief and ORM in JPEG 4:4:4 — WebP's halved chroma smears both)
TETO = {'trono': 20000, 'coluna': 9000, 'estatua': 12000, 'deusa': 12000}  # (triangles, by the first word of a model's name; the others 6000)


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
    def __init__(self, povo):
        self.povo = povo; self.d = dict(tex={}, modelos={}, trims={}, tiles={}, murais={})

    def tex(self, nome, a, n, o, heroi=False, q=None, leve=False):
        """leve: the AO and the polish in WebP and the metal, whole, in its alpha (D-1214) — a third of the JPEG's weight, and the gold's edges exact."""
        q = dict(Q, **(q or {})); a, n, o = _u8(a), _nor8(n), _u8(o); h, w = a.shape[:2]
        for s in (w, h): assert s in (128, 256, 512, 1024, 2048), 'lado %d: potência de 2 até 2048' % s
        t = dict(w=w, h=h, a=_uri(Image.fromarray(a), 'webp', q['a']), n=_uri(Image.fromarray(n), 'jpeg', q['n']), o=_leve(o, q['o']) if leve else _uri(Image.fromarray(o), 'jpeg', q['o']))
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
        dump = lambda x: json.dumps(x, separators=(',', ':'), ensure_ascii=False); base = 'nobre-%s%s' % (self.povo, sufixo)
        itens = [(k, n, v, len(dump(v))) for k in self.d for n, v in self.d[k].items()]; partes = [[]]; soma = 0
        for it in sorted(itens, key=lambda q: (q[0] == 'tex' or q[0] == 'modelos', -q[3])):
            if soma + it[3] > PARTE and partes[-1]: partes.append([]); soma = 0
            partes[-1].append(it); soma += it[3]
        mais = list(getattr(self, 'mais', [])) + ['%s-p%d.js' % (base, k + 2) for k in range(len(partes) - 1)]; total = 0
        for f in os.listdir(pasta or JS):
            if re.match(re.escape(base) + r'-p\d+\.js$', f): os.remove(os.path.join(pasta or JS, f))
        for k, its in enumerate(partes):
            d = {'v': 1}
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
        f = os.path.join(pasta or JS, 'nobre-%s%s.js' % (self.povo, sufixo)); s = open(f, encoding='utf-8').read(); i, j = s.index('receive('), s.rindex(')'); povo, d = s[i + 8:j].split(',', 1); assert json.loads(povo) == self.povo; d = json.loads(d); novo = {k: dict(d.get(k, {})) for k in self.d}
        for n in fora: assert any(n in novo[k] for k in novo), '%s não tem «%s»' % (os.path.basename(f), n); [novo[k].pop(n, None) for k in novo]
        for k in self.d: novo[k].update(self.d[k])
        out = {k: v for k, v in d.items() if k not in novo}; out.update({k: v for k, v in novo.items() if v}); mais = out.pop('mais', None)
        if mais is not None: out['mais'] = mais
        s = s[:i] + 'receive(%s,%s' % (povo, json.dumps(out, separators=(',', ':'), ensure_ascii=False)) + s[j:]; assert len(s.encode()) <= PARTE, 'passa de um arquivo'; open(f, 'w', encoding='utf-8').write(s); print('%s: %.2f MB' % (os.path.basename(f), len(s.encode()) / 1048576))


# ------------------------------ read back ------------------------------
def le(povo, pasta=None):
    d = dict(tex={}, modelos={}, trims={}, tiles={}, murais={}); peso = 0; dois = []
    for f in sorted(os.listdir(pasta or JS)):
        if not re.match(r'nobre-%s(-[\w-]+)?\.js$' % povo, f): continue
        s = open(os.path.join(pasta or JS, f), encoding='utf-8').read(); peso += len(s.encode()); q = json.loads(s[s.index('receive(') + 8:s.rindex(')')].split(',', 1)[1])
        for k in d: dois += ['%s %s' % (k, n) for n in q.get(k, {}) if n in d[k]]; d[k].update(q.get(k, {}))
    d['peso'] = peso; d['dois'] = dois; return d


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


def _outros(povo, pasta=None): return sorted(f for f in os.listdir(pasta or JS) if re.match(r'nobre-%s-[\w-]+\.js$' % povo, f))
def _pedidos(povo, pasta=None):
    """Every file the game comes to ask, beginning by the people's first."""
    tem = []; fila = ['nobre-%s.js' % povo]
    while fila:
        f = fila.pop(0)
        if f in tem: continue
        tem.append(f); g = os.path.join(pasta or JS, f)
        if os.path.exists(g): q = open(g, encoding='utf-8').read(); q = json.loads(q[q.index('receive(') + 8:q.rindex(')')].split(',', 1)[1]); fila += q.get('mais', [])
    return tem


def lista(povo, pasta=None):
    """The first file asks for all the others of the people on the disk: the workshops write theirs apart, in their own branches."""
    f = os.path.join(pasta or JS, 'nobre-%s.js' % povo); out = _outros(povo, pasta)
    if os.path.exists(f): s = open(f, encoding='utf-8').read()
    else: s = "// nobre-%s.js: made by arte/nobre — never by hand: the pictures and the shapes of the people's noble art (planos/vitrine.md §3)\nG.Nobre3D.receive(%s,{\"v\":1});\n" % (povo, json.dumps(povo))
    i, j = s.index('receive(') + 8, s.rindex(')'); nome, corpo = s[i:j].split(',', 1); d = json.loads(corpo); d.pop('mais', None)
    if out: d['mais'] = out
    with open(f, 'w', encoding='utf-8') as fo: fo.write(s[:i] + nome + ',' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + s[j:])
    print('nobre-%s.js pede: %s' % (povo, ', '.join(out) or 'só ele')); return out


def confere(povo):
    d = le(povo); bad = []; say = bad.append; ped = _pedidos(povo)
    for f in _outros(povo):
        if f not in ped: say('%s: ninguém o pede, e nunca chega ao jogo (pacote.py lista %s)' % (f, povo))
    for f in ped:
        if not os.path.exists(os.path.join(JS, f)): say('%s: pedido, e não existe' % f)
    for n in d['dois']: say('%s: em dois arquivos do pacote — o que chega por último toma o lugar do outro (dê outro nome a um deles)' % n)  # (L-2577)
    if d['peso'] > TOTAL: say('o pacote pesa %.1f MB, o teto é %.1f' % (d['peso'] / 1048576, TOTAL / 1048576))
    for n, t in d['tex'].items():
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
        teto = TETO.get(n.split('-')[0], 6000)
        for k in range(len(m['lod'])):
            V, N, UV, F = forma(m, k); L = m['lod'][k]
            if len(V) != L['nv'] or len(F) != L['nt'] or F.max() >= len(V): say('%s@%d: as contas não batem' % (n, k))
            if k == 0 and len(F) > teto: say('%s: %d triângulos, o teto é %d' % (n, len(F), teto))
            if k == 1 and len(F) > .3 * m['lod'][0]['nt'] + 60: say('%s: o nível de longe com %d de %d' % (n, len(F), m['lod'][0]['nt']))
        if len(m['lod']) < 2 and m['lod'][0]['nt'] > 400: say('%s: sem o nível de longe' % n)
    for kind in ('trims', 'tiles', 'murais'):
        for n, t in d[kind].items():
            if t['set'] not in d['tex']: say('%s %s: sem as figuras %s' % (kind, n, t['set']))
    print('%s: %.2f MB, %d jogos de figuras, %d modelos, %d faixas, %d ladrilhos, %d murais — %s' % (povo, d['peso'] / 1048576, len(d['tex']), len(d['modelos']), len(d['trims']), len(d['tiles']), len(d['murais']), 'confere' if not bad else 'NÃO CONFERE'))
    for b in bad: print('   ' + b)
    return bad


if __name__ == '__main__':
    if sys.argv[1:2] == ['lista']: [lista(q) for q in sys.argv[2:]]; sys.exit(0)
    povos = sys.argv[2:] or sorted({re.match(r'nobre-(\w+)', f).group(1) for f in os.listdir(JS) if re.match(r'nobre-\w+(-[\w-]+)?\.js$', f)})
    sys.exit(1 if sum(len(confere(p)) for p in povos) else 0)
