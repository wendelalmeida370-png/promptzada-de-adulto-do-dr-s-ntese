# blocos_imagens: seis imagens de verdade do jogo, abertas para a prova dos blocos (qa/visual/blocos.js) — o Node não abre WebP.
#   VENV/bin/python qa/visual/blocos_imagens.py PASTA      escreve PASTA/<nome>.rgba (RGBA cru) e PASTA/lista.json
import base64, io, json, os, re, sys
from PIL import Image
JS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'js'); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
def ler(f): return open(os.path.join(JS, f), encoding='utf8').read()
def uri(s, depois):  # the first data address after a mark of the file
    i = s.index(depois) + len(depois); m = re.compile(r'data:image/\w+;base64,([A-Za-z0-9+/=]+)').search(s, i); return base64.b64decode(m.group(1))
Q = [('tábuas (cor)', 'cor', 'tex3d.js', 'planks:', 1024), ('viga de perto (cor)', 'cor', 'tex3d-alta-viga.js', '["viga"]', 1024), ('trono grego (cor)', 'cor', 'nobre-grego.js', '"trono":', 1024),
     ('viga de perto (relevo)', 'relevo', 'tex3d-alta-viga.js', None, 1024), ('trono grego (relevo)', 'relevo', 'nobre-grego.js', '"n":', 1024), ('tapete (cor)', 'cor', 'tex3d-alta-tapete.js', '["tapete"]', 1024)]
L = []
for k, (nome, tipo, f, marca, lado) in enumerate(Q):
    s = ler(f)
    if marca is None:  # (the relief is the second picture of the file)
        b = base64.b64decode(re.findall(r'data:image/\w+;base64,([A-Za-z0-9+/=]+)', s)[1])
    else: b = uri(s, marca)
    im = Image.open(io.BytesIO(b)); de = im.size; im = im.convert('RGBA')
    if im.size != (lado, lado): im = im.resize((lado, lado), Image.LANCZOS)
    open(os.path.join(OUT, f'{k}.rgba'), 'wb').write(im.tobytes()); L.append(dict(nome=nome, tipo=tipo, f=f'{k}.rgba', w=lado, h=lado, de=list(de)))
json.dump(L, open(os.path.join(OUT, 'lista.json'), 'w'), ensure_ascii=False); print(L)
