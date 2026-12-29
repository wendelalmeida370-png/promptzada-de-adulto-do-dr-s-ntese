#!/usr/bin/env python3
# publica.py MESA — veste a cena «A gente nova» do jogo (js/gente-cena.js) com o que há na MESA (os pacotes) e nesta pasta (as partes do palco).
#
#   /…/venv/bin/python arte/gente/prova/publica.py /…/gente/prova/mesa2        (da pasta god-of-the-ant-farm; precisa de Pillow e numpy; um minuto e meio)
#   … publica.py MESA OUTRA_PASTA                                               (para experimentar: escreve lá, e o jogo fica como está)
#   A MESA é uma pasta, ou várias com «:», como no junta.sh: a de trás por cima da da frente (mesa2:mesa3/pele:mesa3/fios).
#   … publica.py partes                                                         (um segundo: só o gente/cena.js, quando só mudou uma parte do palco e nenhum pacote)
#
# Lê  MESA/*.js, só os do alto da pasta (window.__GP.pacote("nome", {…})), e as partes na ordem do prova.json — as outras que se registram (GP.parte) entram
#     no fim, como no junta.sh. Nenhuma parte se muda: o que o jogo precisa diferente está nos GANCHOS, aqui em baixo, e no js/gente-cena.js.
# Escreve  gente/cena.js (o palco, a luz e as partes, num arquivo só), gente/pc-*.js e gente/fone-*.js: os mesmos pacotes, apertados.
#   pc    tudo; as imagens em WebP — a cor a 88 ou mais, o relevo e o resto a 90 ou mais, a melhor qualidade que caiba no teto
#   fone  o nível da rua de perto (o nível 0 de cada malha não viaja), as imagens com metade do lado
#   As malhas (já em 16 bits) vão em diferenças e deflate; quem as abre é o gente-cena.js, pela porta do palco (GP.abre).
#   As figuras dos fios (`z`: quatro canais, sem perda) vão em WebP sem perda, um quarto mais leves (fio_a_fio); quem as abre é o fios.js, por um GANCHO.
#   O que já foi ao forno fica guardado em /tmp/gotaf-publica: vestir outra vez com quase a mesma mesa são segundos.
# Uma mesa nova: junta-se o ramo dela, roda-se este comando, e o que é novo está no jogo. Os manequins e o que está debaixo do pano não passam por aqui (NUNCA).
import base64, hashlib, io, json, os, re, shutil, subprocess, sys, tempfile, time, zlib
import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__)); JOGO = os.path.normpath(os.path.join(AQUI, '..', '..', '..')); GENTE = os.path.join(JOGO, 'gente')
MB = 1048576; TETO = {'pc': 18 * MB, 'fone': 7 * MB}; ARQUIVO = 8 * MB - 4096; ARQUIVOS = 10
# (color, all the rest): the best pair that fits under the set's ceiling
QUALIDADES = [(94, 96), (92, 95), (92, 93), (90, 92), (89, 91), (88, 90)]
COR = re.compile(r'(^|\.)(cor|iris|branca|img|ceu|barra)(\.\d+)?$')  # (the pictures that are a color; what is not here is held to the quality of a relief)
NUNCA = re.compile(r'manequim|antes-do-sob|corpo-nu')
# what the game asks of two of the stage's own files: [file, the place, what goes there, why]. A place that is not found stops the command
GANCHOS = [
    ['luz.js', 'LADO = 512, FILA = 4,', 'LADO = 512, FILA = GP.leve ? 2 : 4,', 'the phone: four small lights in a sheet of 1024, not sixteen in one of 2048'],
    ['fios.js', 'const abre = async (s, w, h) => {', '''const abre = async (s, w, h) => { if (s[0] === '!') { // (publica.py, fio_a_fio: three channels and the fourth, two pictures without loss)
      const [A, B] = await Promise.all(s.slice(1).split('!').map(async b => { const im = new Image(); im.src = 'data:image/webp;base64,' + b; await im.decode(); const k = document.createElement('canvas'); k.width = w; k.height = h; const x = k.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); return x.getImageData(0, 0, w, h).data; })), a = new Uint8Array(A.length); a.set(A); for (let i = 3; i < a.length; i += 4) a[i] = B[i - 3]; return a; }''', 'the figures of the hair come in two pictures without loss, a quarter lighter than the letters of the table'],
    ['palco.js', None, '  GP.monta = monta; GP.mede = mede; // (publica.py: the game puts the two together itself, js/gente-cena.js)\n', 'the stage builds a person, and counts what the two cost, inside its photograph; the game has no photograph to ask for'],
]


def le(f):
    with open(f, encoding='utf8') as h: return h.read()


def digital(t):  # (the seal of a part as it was read: the guard says when one has changed and this command was forgotten — rule 872)
    return hashlib.sha1(t.encode('utf8')).hexdigest()[:12]


def pacotes(mesas):  # (a name given twice: the last one is the one that stays, as in the page)
    L = {}
    for m, f in [(m, f) for m in mesas for f in sorted(os.listdir(m))]:
        if not f.endswith('.js') or NUNCA.search(f): continue
        t = le(os.path.join(m, f)); d = json.JSONDecoder(); i = 0
        while True:
            i = t.find('.pacote(', i)
            if i < 0: break
            nome, j = d.raw_decode(t, i + 8); j = re.compile(r'\s*,\s*').match(t, j).end(); dados, i = d.raw_decode(t, j)
            if NUNCA.search(nome): continue
            L[nome] = dados
    return list(L.items())


def partes():
    P = json.loads(le(os.path.join(AQUI, 'prova.json')))['partes']; L = ['palco', 'luz'] + [p for p in P if os.path.exists(os.path.join(AQUI, p + '.js'))]
    for f in sorted(os.listdir(AQUI)):
        n = f[:-3]
        if f.endswith('.js') and n not in L and n not in ('foto', 'barro') and 'GP.parte(' in le(os.path.join(AQUI, f)): L.append(n)
    return L


# ------------------------------ the meshes ------------------------------
# a list of numbers in letters → '~' w c d n , letters: read as numbers of w bytes, c to a point; each less the one of the point before (d); each byte of each of the c in a row of
# its own; deflate. The kind that comes out smallest is the one that travels
def aperta(letras):
    b = base64.b64decode(letras); n = len(b)
    if n < 512: return letras
    melhor = None; cru = np.frombuffer(b, np.uint8)
    for w in (1, 2, 4):
        for c in (1, 2, 3, 4):
            if n % (w * c): continue
            a = np.frombuffer(b, f'<u{w}').reshape(-1, c)
            for d in (0, 1):
                q = np.vstack([a[:1], a[1:] - a[:-1]]) if d else a
                r = q.astype(f'<u{w}').view(np.uint8).reshape(-1, c, w).transpose(1, 2, 0).tobytes(); k = len(zlib.compress(r, 3))
                if melhor is None or k < melhor[0]: melhor = (k, w, c, d, r)
    _, w, c, d, r = melhor; z = zlib.compressobj(9, zlib.DEFLATED, -15, 9); z = z.compress(r) + z.flush()
    s = f'~{w}{c}{d}{n:x},' + base64.b64encode(z).decode()
    assert np.array_equal(abre(s), cru)
    return s if len(s) < len(letras) * 0.97 else letras


def abre(s):
    w, c, d = int(s[1]), int(s[2]), int(s[3]); k = s.index(','); r = zlib.decompress(base64.b64decode(s[k + 1:]), -15)
    a = np.frombuffer(r, np.uint8).reshape(c, w, -1).transpose(2, 0, 1).copy().view(f'<u{w}').reshape(-1, c)
    return (np.cumsum(a, 0, dtype=f'<u{w}') if d else a).copy().view(np.uint8).reshape(-1)


# ------------------------------ the pictures ------------------------------
FEITAS = {}; FORNO = os.path.join(tempfile.gettempdir(), 'gotaf-publica')
def assada(chave, faz):  # (what has been in the oven once is kept: the same picture at the same quality is the same bytes)
    f = os.path.join(FORNO, hashlib.sha1(chave).hexdigest())
    if os.path.exists(f):
        with open(f, 'rb') as h: return h.read()
    v = faz(); os.makedirs(FORNO, exist_ok=True); t = f + '.%d' % os.getpid()
    with open(t, 'wb') as h: h.write(v)
    os.replace(t, f); return v


def fio_a_fio(z, w, h):  # a figure of strands, as the fios.py tightened it (each channel by itself, each row less the one above) → '!' three channels '!' the fourth; or as it came, if that is smaller
    def faz():
        a = np.cumsum(np.frombuffer(zlib.decompress(base64.b64decode(z)), np.uint8).reshape(4, h, w), 1, dtype=np.uint8).transpose(1, 2, 0); s = b''
        for im in (Image.fromarray(a[:, :, :3].copy()), Image.fromarray(np.repeat(a[:, :, 3:], 3, 2))):
            o = io.BytesIO(); im.save(o, 'WEBP', lossless=True, quality=80, method=5); assert np.array_equal(np.asarray(Image.open(io.BytesIO(o.getvalue())).convert('RGB')), np.asarray(im)); s += b'!' + base64.b64encode(o.getvalue())
        return s
    s = assada(b'fio-a-fio:' + z.encode(), faz).decode(); return s if len(s) < len(z) else z


def imagem(url, nome, q, metade):
    k = (hash(url), metade, q[0] if COR.search(nome) else q[1])
    if k in FEITAS: return FEITAS[k]
    b = base64.b64decode(url[url.index(',') + 1:]); im = Image.open(io.BytesIO(b)); fmt = im.format; im = im.convert('RGBA' if 'A' in im.getbands() else 'RGB')
    if metade: im = im.resize((im.width // 2, im.height // 2), Image.Resampling.BOX)
    def faz(): o = io.BytesIO(); im.save(o, 'WEBP', quality=k[2], method=6, exact=True, alpha_quality=100); return o.getvalue()
    v = assada(f'{int(metade)}:{k[2]}:'.encode() + b, faz)
    if not metade and fmt == 'WEBP' and len(b) <= len(v): v = b  # (it came small already: once more through the oven would only wear it)
    FEITAS[k] = 'data:image/webp;base64,' + base64.b64encode(v).decode(); return FEITAS[k]


# ------------------------------ a pack ------------------------------
def niveis(v, k):  # is it a list of levels, the nearest first? (k 'i': each its own triangles; 'z': a picture with its smaller ones, made beforehand and tight already)
    return isinstance(v, list) and len(v) > 1 and all(isinstance(x, dict) and k in x for x in v)


def veste(v, nome, q, fone, corta):
    if isinstance(v, str):
        if v.startswith('data:image/'): return imagem(v, nome, q, fone)
        return aperta(v) if len(v) > 700 and re.fullmatch(r'[A-Za-z0-9+/=]+', v) and not nome.endswith('.z') else v  # (z: tight already)
    if isinstance(v, list):
        if fone and niveis(v, 'i'): v = [{'$': 1}] + v[1:]  # (the nearest level stays at home: who asks for it finds the next one — gente-cena.js)
        return [veste(x, f'{nome}.{i}', q, fone, corta) for i, x in enumerate(v)]
    if isinstance(v, dict) and set(v) == {'w', 'h', 'z'}: return {**v, 'z': fio_a_fio(v['z'], v['w'], v['h'])}
    if isinstance(v, dict):
        if 'largo' in v and niveis(v.get('niveis'), 'z'):  # (its first sizes stay at home: one for the phone, and as many as the ceiling asks)
            N = v['niveis']; N = N[min(int(fone) + corta.get(nome, 0), len(N) - 1):]; v = {**v, 'niveis': N, 'largo': N[0]['w'], 'alto': N[0]['h']}
        r = {k: veste(x, f'{nome}.{k}', q, fone, corta) for k, x in v.items()}
        if fone and 'lado' in v and isinstance(v.get('f'), list): r['lado'] = v['lado'] // 2  # (a pile says how wide its pictures are)
        return r
    return v


def piramides(v, nome, fone, corta, L):  # every picture that brings its own smaller sizes: (letters of its largest one that travels, name, how many are left under it)
    if isinstance(v, dict):
        if 'largo' in v and niveis(v.get('niveis'), 'z'): k = int(fone) + corta.get(nome, 0); N = v['niveis']; L.append((len(N[min(k, len(N) - 1)]['z']), nome, len(N) - 1 - k))
        for k, x in v.items(): piramides(x, f'{nome}.{k}', fone, corta, L)
    elif isinstance(v, list):
        for i, x in enumerate(v): piramides(x, f'{nome}.{i}', fone, corta, L)
    return L


def conjunto(P, qual):
    fone, corta, feitos, teto = qual == 'fone', {}, {}, TETO[qual] - 4096
    def cabe(i):  # the set at the i-th quality, as it stands: its packs in letters, and whether it fits
        k = (i, tuple(sorted(corta.items())))
        if k not in feitos:
            q = QUALIDADES[i]; L = [(n, f'window.__GP.pacote({json.dumps(n)}, {json.dumps(veste(d, n, q, fone, corta), ensure_ascii=False, separators=(",", ":"))}, {json.dumps(qual)});\n') for n, d in P]; t = sum(len(x) for _, x in L)
            print(f'  {qual} a {q[0]} e {q[1]}: {t / MB:.2f} MB', flush=True); feitos[k] = L, t <= teto
        return feitos[k][1]
    # (from the best one down: the first that fits. Not even the lowest: the largest size of the heaviest picture that brings smaller ones stays at home, one at a time, and it is said)
    ate = next((i for i in range(len(QUALIDADES)) if cabe(i)), None)
    while ate is None:
        Z = sorted((z for n, d in P for z in piramides(d, n, fone, corta, []) if z[2] > 0), reverse=True)
        if not Z: sys.exit(f'FALHOU: o conjunto «{qual}» não cabe em {TETO[qual] // MB} MB nem com a menor qualidade')
        corta[Z[0][1]] = corta.get(Z[0][1], 0) + 1; print(f'  ATENÇÃO ({qual}): para caber, {Z[0][1]} viaja sem o seu maior tamanho ({Z[0][0] / MB:.2f} MB)', flush=True)
        ate = next((i for i in range(len(QUALIDADES)) if cabe(i)), None)
    q = QUALIDADES[ate]; cabe(ate); L = feitos[(ate, tuple(sorted(corta.items())))][0]
    print(f'  {qual}, o que pesa: ' + ', '.join(f'{n} {len(x) / MB:.2f}' for n, x in sorted(L, key=lambda e: -len(e[1])) if len(x) > 0.3 * MB), flush=True)
    # (the fewest files, none over the ceiling: the heaviest first, each where there is room; a pack heavier than a file goes in pieces, and the page puts them together)
    A, V = [], dict(P)
    for n, x in list(L):
        if len(x) <= ARQUIVO: continue
        L.remove((n, x)); d = veste(V[n], n, q, fone, corta); S = [[0, {}]]
        for k, v in sorted(d.items(), key=lambda e: -len(json.dumps(e[1]))):
            t = len(json.dumps({k: v}, ensure_ascii=False, separators=(',', ':'))); a = next((a for a in S if a[0] + t <= ARQUIVO - 256), None)
            if a is None: S.append(a := [0, {}])
            a[0] += t; a[1][k] = v
        for _, d in S: L.append((n, f'window.__GP.pacote({json.dumps(n)}, {json.dumps(d, ensure_ascii=False, separators=(",", ":"))}, {json.dumps(qual)});\n'))
    for n, x in sorted(L, key=lambda e: -len(e[1])):
        if len(x) > ARQUIVO: sys.exit(f'FALHOU: um pedaço de {n} ({len(x) / MB:.2f} MB) não cabe num arquivo')
        a = next((a for a in A if a[0] + len(x) <= ARQUIVO), None)
        if a is None: A.append(a := [0, []])
        a[0] += len(x); a[1].append(x)
    return q, A


SELOS = {}
def enganchadas(N):  # the parts as they are in this folder, each with what the game asks different of it
    T = {n: le(os.path.join(AQUI, n + '.js')) for n in N}; SELOS.update({n: digital(T[n]) for n in N})
    for f, onde, poe, _ in GANCHOS:
        n = f[:-3]; t = T[n]
        if onde is None: k = t.rindex('})();'); T[n] = t[:k] + poe + t[k:]; continue
        if t.count(onde) != 1: sys.exit(f'FALHOU: o gancho do {f} não achou o seu lugar: {onde}')
        T[n] = t.replace(onde, poe)
    if not re.search(r'function monta\(quem\)', T['palco']): sys.exit('FALHOU: o palco.js já não tem monta(quem), que o jogo chama')
    return T


def escreve(FORA, N, T, lista):  # gente/cena.js: the list of the packs and the parts, one file
    selo = f'{zlib.crc32(repr(lista).encode() + "".join(T.values()).encode()):08x}'
    s = ('// cena.js: o palco da gente nova, a luz dela e as partes, na ordem do prova.json — feito pelo arte/gente/prova/publica.py: não se escreve à mão.\n// ' + ' · '.join(N) + '\n'
         + f'window.__GP.lista = {json.dumps(lista, separators=(",", ":"))}; window.__GP.selo = "{selo}";\n' + ''.join(f'// ================= {n}.js ================= {SELOS[n]}\n{T[n].rstrip()}\n' for n in N))
    with open(os.path.join(FORA, 'cena.js'), 'w', encoding='utf8') as h: h.write(s)
    if shutil.which('node') and subprocess.run(['node', '--check', os.path.join(FORA, 'cena.js')]).returncode: sys.exit('FALHOU: o cena.js não se lê')
    print('partes: ' + ', '.join(N)); return selo, len(s.encode())


def em_casa(P):  # what nobody would read stays at home; and what was made on a mesh says on which one
    D = dict(P); V = []
    for n, d in P:
        q = n[n.index(':') + 1:] if ':' in n else ''; malha = {'formas': 'pele', 'gestos': 'bracos'}.get(n.split(':')[0]); d = dict(d)
        if malha and 'de' in d:  # (its seal is of the letters of the table — vida.js, daMesma —: asked here, and made again of the letters that travel)
            v = D[f'{malha}:{q}']['v']
            if d['de'] != f'{len(v)}:{v[4000:4064]}': sys.exit(f'FALHOU: {n} foi feito sobre outra malha: corra o formas.py outra vez sobre esta mesa')
            v = aperta(v); d['de'] = f'{len(v)}:{v[4000:4064]}'
        if n.startswith('formas:') and D['pele:' + q].get('formas') == d.get('formas') and D['pele:' + q].get('palpebra') == d.get('palpebra'): continue  # (they say nothing the skin's own pack does not)
        if n.startswith('pele:') and 'formas:' + q in D and D['formas:' + q].get('formas') != d.get('formas'): d['formas'] = {}; d.pop('palpebra', None)  # (the forms made apart take their place)
        if (n.startswith('pele:') and 'pelefig:' + q in D) or (n.startswith('bracos:') and 'pelefigbraco:' + q in D): d.pop('relevo', None); d.pop('ceu', None)  # (the clay's own pictures: a painted skin brings its own)
        V.append((n, d))
    return V


def main():
    t0 = time.time(); N = partes(); T = enganchadas(N)
    if sys.argv[1:] == ['partes']:
        m = re.search(r'window\.__GP\.lista = (\{.*?\}); window', le(os.path.join(GENTE, 'cena.js'))); selo, b = escreve(GENTE, N, T, json.loads(m[1])); print(f'cena.js: {b / 1024:.0f} KB, com os pacotes que lá estavam, selo {selo}'); return
    if len(sys.argv) not in (2, 3) or not all(os.path.isdir(m) for m in sys.argv[1].split(':')): sys.exit('uso: publica.py MESA [OUTRA_PASTA]   (a MESA: uma pasta que existe, ou várias com «:»)   ou   publica.py partes')
    FORA = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else GENTE; P = pacotes(sys.argv[1].split(':'))
    P = em_casa(P)
    os.makedirs(FORA, exist_ok=True); lista, relato = {}, []
    for f in os.listdir(FORA):  # (only what this command writes: the files of the table before)
        if re.fullmatch(r'cena\.js|(pc|fone)-\d+\.js', f): os.remove(os.path.join(FORA, f))
    for qual in ('pc', 'fone'):
        q, A = conjunto(P, qual); lista[qual] = []
        for i, (n, X) in enumerate(A):
            f = f'{qual}-{i + 1}.js'; s = '// feito pelo arte/gente/prova/publica.py: não se escreve à mão\n' + ''.join(X)
            with open(os.path.join(FORA, f), 'w', encoding='utf8') as h: h.write(s)
            lista[qual].append([f, len(s.encode())])
        relato.append(f'{qual}: {len(A)} arquivos, {sum(b for _, b in lista[qual]) / MB:.2f} MB (cor a {q[0]}, relevo a {q[1]}): ' + ', '.join(f'{f} {b / MB:.2f}' for f, b in lista[qual]))
    selo, b = escreve(FORA, N, T, lista); F = os.listdir(FORA)
    if len(F) > ARQUIVOS: sys.exit(f'FALHOU: {len(F)} arquivos, e a casa dá {ARQUIVOS}')
    print('\n'.join(relato)); print(f'cena.js: {b / 1024:.0f} KB; {len(F)} arquivos em gente/, selo {selo}; {time.time() - t0:.0f} s')


main()
