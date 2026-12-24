# telas_vultos: os vultos do Álbum. A altura de cada pintura (arte/cartas/POVO/NOME-z.jpg), pequena, todas as de um povo numa folha só, na ordem em
# que as cartas vêm em js/cartas-dados.js: o Álbum talha o vulto dela (js/telas-arte.js, A.talha) sem baixar as pinturas inteiras.
#   python oficina/telas_vultos.py     → arte/telas/vultos-POVO.webp (8 por linha, 200 × 225 cada)
import json, os, subprocess
from PIL import Image
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); W, H, COL = 200, 225, 8
ids = json.loads(subprocess.check_output(['node', '-e', "globalThis.T={};(0,eval)(require('fs').readFileSync('js/cartas-dados.js','utf8').replace('window.T = window.T','globalThis.T = globalThis.T'));console.log(JSON.stringify(Object.keys(T.CARTAS)))"], cwd=RAIZ))
for p in dict.fromkeys(i.split('.')[0] for i in ids):
    l = [i for i in ids if i.startswith(p + '.')]; folha = Image.new('L', (W * COL, H * -(-len(l) // COL))); falta = 0
    for n, i in enumerate(l):
        f = os.path.join(RAIZ, 'arte/cartas', i.replace('.', '/') + '-z.jpg')
        if os.path.exists(f): folha.paste(Image.open(f).convert('L').resize((W, H), Image.LANCZOS), (n % COL * W, n // COL * H))
        else: falta += 1
    s = os.path.join(RAIZ, 'arte/telas/vultos-' + p + '.webp'); folha.convert('RGB').save(s, quality=72, method=6); print(p, len(l), 'faltam', falta, os.path.getsize(s) // 1024, 'KB')
