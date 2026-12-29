# miniaturas.py — faz as imagens pequenas do mapa (fotos/p/) a partir das grandes. Rode depois de trocar uma imagem:
#   python3 miniaturas.py            só as que mudaram      (precisa do Pillow)
import hashlib, json, os, re, sys
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); G, P = os.path.join(AQUI, 'fotos'), os.path.join(AQUI, 'fotos', 'p'); INDICE = os.path.join(P, 'indice.json')
os.makedirs(P, exist_ok=True); antes = json.load(open(INDICE)) if os.path.exists(INDICE) else {}; agora = {}; peso = 0
dados = open(os.path.join(AQUI, 'dados.js'), encoding='utf-8').read(); atos = dados[dados.index('atos:'):dados.index('horizonte:')]
usa = set(re.findall(r"arte:\s*\{\s*f:\s*'([\w-]+)'", dados[dados.index('horizonte:'):dados.index('oficios:')]))
for m in re.finditer(r"id:\s*'([\w-]+)'(?=[^{}]*arte:\s*\{([^{}]*)\})", atos): f = re.search(r"\bf:\s*'([\w-]+)'", m.group(2)); usa.add(f.group(1) if f else m.group(1))
for n in sorted(usa):
    g = os.path.join(G, n + '.webp'); p = os.path.join(P, n + '.webp')
    if not os.path.exists(g): print('falta', g); continue
    h = hashlib.sha1(open(g, 'rb').read()).hexdigest()[:12]; agora[n] = h
    if antes.get(n) != h or not os.path.exists(p):
        a = Image.open(g).convert('RGB'); w, k = a.size; r = min(w / k, 1.5); c = int(k * r); a = a.crop(((w - c) // 2, 0, (w - c) // 2 + c, k)); a = a.resize((round(148 * r), 148), Image.LANCZOS); a.save(p, 'WEBP', quality=58, method=6); print('feita', n, a.size, os.path.getsize(p), 'B')
    peso += os.path.getsize(p)
for n in os.listdir(P):
    if n.endswith('.webp') and n[:-5] not in usa: os.remove(os.path.join(P, n)); print('sobrava', n)
json.dump(agora, open(INDICE, 'w'), indent=0, sort_keys=True); print(len(agora), 'miniaturas,', peso // 1000, 'KB')
