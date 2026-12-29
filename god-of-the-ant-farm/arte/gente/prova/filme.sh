#!/bin/bash
# filme.sh ESTUDIO MESA SAIDA [leis] [pequeno] [grande] — a cena do cena.js em filme: o par ao pé do fogo, dezasseis segundos que se fecham sobre si mesmos. (MESA: uma pasta de pacotes, ou várias com «:», como no junta.sh.)
#   leis      sem fotografia nenhuma, em segundos: toca a partitura no Node e mede o que ela promete — até onde vai o olho na órbita e quanto tempo lá fica, a cabeça, o fôlego em milímetros, a mão dela no braço dele, os cantos da boca
#             em repouso, se piscam os dois ao mesmo tempo, o que salta de um instante para o outro, se o fim é o princípio. Sai 1 se uma lei não se cumpre. (ESTUDIO pode ser «-»)
#   pequeno   480 por 270, um quadro em cada três (oito por segundo): SAIDA/pequeno/ — folha.jpg (os quadros em ordem), salta.jpg (as diferenças de cada um para o seguinte), salta.txt (quanto muda de cada um para o seguinte, tirado o respirar do fogo: o que salta e o que pára) e o filme.mp4
#   grande    960 por 540, vinte e quatro por segundo: SAIDA/grande/filme.mp4, e as mesmas folhas com um quadro em cada três. (Um em cada três é também o que se faz primeiro: o filme inteiro vê-se cedo, e o resto enche)
#   CAM="par@…": a câmera (grau, metros, lente, alvo, tomba);  DE=4 ATE=9: só esse pedaço;  LUGAR="fundo=… hora=…": noutro sítio. Os quadros já feitos ficam (SAIDA/…/q): um filme parado a meio continua de onde estava, e para o refazer apaga-se a pasta.
E=$1; M=$2; S=$3; shift 3; A=$(cd "$(dirname "$0")" && pwd); PY=${PY:-python3}; mkdir -p "$S"; mau=0; [ $# = 0 ] && set -- leis pequeno
LUGAR=${LUGAR:-"fundo=salao hora=21.5 lugar=-1.7,1.6 gira=189"}; CAM=${CAM:-par@-6,1.3,35,-0.185,0.05}; DE=${DE:-0}; ATE=${ATE:-16}

leis() { node - "$A" "$M" <<'NODE'
const fs = require('fs'), vm = require('vm'), [, , A, M] = process.argv, lê = f => fs.readFileSync(f, 'utf8'); global.window = global;
const GP = window.__GP = { pacs: {}, partes: {}, GLSL: {}, erros: [], LUGAR: { pai: [-0.260, 0.16], filha: [0.260, -0.16] }, grupos: {}, pacote() { }, parte(n, d) { GP.partes[n] = d; } }; for (const f of ['pele-malha', 'cena', 'vida']) vm.runInThisContext(lê(`${A}/${f}.js`), { filename: f + '.js' });
const Q = ['pai', 'filha'], P = {}, rad = Math.PI / 180, D = GP.cena.dura, HZ = 96, N = D * HZ, V = {}, F = {}; for (const q of Q) { let cinto = 1.05; for (const m of M.split(':')) if (fs.existsSync(`${m}/formas-${q}.js`)) F[q] = JSON.parse(lê(`${m}/formas-${q}.js`).match(/\{.*\}/s)[0]); for (const m of M.split(':')) if (fs.existsSync(`${m}/pano-${q}.js`)) cinto = +(lê(`${m}/pano-${q}.js`).match(/"cinto": ?([\d.]+)/) || [0, cinto])[1]; GP.grupos[q] = { quem: q, cinto, pac: () => null, grupo: { position: { x: GP.LUGAR[q][0] }, rotation: { y: GP.LUGAR[q][1] }, parent: P } }; }
for (const q of Q) V[q] = Array.from({ length: N }, (_, i) => ({ ...GP.vive(GP.grupos[q], i / HZ) })); let mau = 0; const lei = (bom, x) => { console.log((bom ? '  bom  ' : '  MAU  ') + x); if (!bom) mau = 1; }, max = L => Math.max(...L), gira = (v, a) => [v[0] * Math.cos(a) + v[2] * Math.sin(a), v[1], v[2] * Math.cos(a) - v[0] * Math.sin(a)], passo = L => { let m = 0, k = 0; L.forEach((x, i) => { const d = Math.abs(L[(i + 1) % N] - x); if (d > m) { m = d; k = i; } }); return [m * HZ, k / HZ]; };
for (const q of Q) {
  const L = V[q], olho = L.map(v => v.olhar[0]), cab = L.map(v => v.cabeca[0]), quieta = L.map((v, i) => Math.abs(cab[(i + 1) % N] - cab[i]) * HZ < 3); let k = 0; const longe = max(olho.concat(olho).map(x => (k = Math.abs(x) > 17 ? k + 1 : 0))) / HZ; console.log(q); lei(max(olho.map(Math.abs)) < 25 && longe <= 0.21, `o olho vai a ${max(olho.map(Math.abs)).toFixed(1)} graus do meio da órbita, e além de 17 fica ${longe.toFixed(2)} s; com a cabeça parada, até ${max(olho.map((x, i) => (quieta[i] ? Math.abs(x) : 0))).toFixed(1)}`);
  const a = passo(cab), b = passo(L.map(v => v.ombros / rad)); lei(a[0] < 200, `a cabeça, de ${Math.min(...cab).toFixed(0)} a ${max(cab).toFixed(0)} graus, nunca a mais de ${a[0].toFixed(0)} graus por segundo (aos ${a[1].toFixed(1)} s); os ombros, até ${max(L.map(v => Math.abs(v.ombros / rad))).toFixed(1)} graus e ${b[0].toFixed(0)} por segundo`);
  const r = L.map(v => v.respira), amp = max(r) - Math.min(...r), mm = p => 1000 * amp * Math.hypot(...GP.sopro(p, GP.grupos[q].cinto)), o = mm([q === 'pai' ? 0.186 : 0.158, 1.424, -0.02]), p = mm([0.04, 1.36, 0.13]); lei(o > 1.9 && o < 4.1 && p > 3.9 && p < 6.1, `o fôlego: os ombros ${o.toFixed(1)} mm, o peito ${p.toFixed(1)} mm, ${r.filter((x, i) => x < 0 && r[(i + 1) % N] >= 0).length} vezes em ${D} s`);
  lei(max(L.map(v => v.sorriso)) <= 0.5, `o sorriso, ${max(L.map(v => v.sorriso)).toFixed(2)} na boca e ${max(L.map(v => v.olhos)).toFixed(2)} nos olhos; os olhos começam ${(() => { const B = L.concat(L), s0 = Math.min(...L.map(v => v.sorriso)), o0 = Math.min(...L.map(v => v.olhos)), k = L.findIndex(v => v.sorriso < s0 + 1e-4), m = B.findIndex((v, j) => j > k && v.sorriso > s0 + 0.01), i = B.findIndex((v, j) => j > m - 1.5 * HZ && v.olhos - B[Math.max(0, m - 1.5 * HZ)].olhos > 0.01); return ((m - i) / HZ).toFixed(2); })()} s antes dela`);
  // (at rest nothing pulls the mouth to one side, and its corners are level with the middle of its line or a hair under it: a corner that stands higher is a smirk. For who comes to look at them there is a thread of a smile: less than a millimetre, and both corners alike)
  const K = F[q] && F[q].cantos, R = GP.cena.repouso[q], alto = (s, l) => K.repouso.map((x, i) => x + K.sorriso[i] * (s || 0) * l[i]), H = K ? [alto(R.sorriso, [1, 1]), alto({ ...R, ...R.visto }.sorriso, [1, 1])] : []; if (K) lei(max(H[0]) <= 0 && max(H[1]) <= 1 && H.every(h => Math.min(...h) >= -1 && Math.abs(h[0] - h[1]) < 0.3), `em repouso, os cantos da boca a ${H[0].map(x => x.toFixed(2)).join(' e ')} mm do meio da linha; no retrato, a ${H[1].map(x => x.toFixed(2)).join(' e ')}`); else console.log(`       a boca em repouso não se mediu: não há na mesa um formas-${q}.js com os cantos`); }
lei(!V.pai.some((v, i) => v.pisca > 0.05 && V.filha[i].pisca > 0.05), 'nunca piscam os dois ao mesmo tempo'); let pior = 0, anda = 0; for (let i = 0; i < N; i++) { const a = gira(V.pai[i].maos.e, 0.16), b = gira(V.filha[i].maos.d, -0.16); pior = Math.max(pior, Math.hypot(...a.map((x, j) => x - b[j]))); anda = Math.max(anda, Math.hypot(...a)); } lei(pior < 1e-4, `a mão dela no braço dele: andam os dois até ${(anda * 1000).toFixed(1)} mm, e separam-se ${(pior * 1000).toFixed(3)}`);
const T = q => ({ ...GP.vive(GP.grupos[q], D - 1e-6) }), Z = q => ({ ...GP.vive(GP.grupos[q], 0) }); lei(Q.every(q => { const a = T(q), b = Z(q); return Math.abs(a.cabeca[0] - b.cabeca[0]) < 0.01 && Math.abs(a.olhar[0] - b.olhar[0]) < 0.05 && Math.abs(a.sorriso - b.sorriso) < 1e-3 && Math.abs(a.respira - b.respira) < 1e-3; }), 'o fim é o princípio'); for (const e of GP.erros) lei(false, e); process.exit(mau);
NODE
}

# filma PASTA LARGURA ALTURA POR_SEGUNDO DE_QUANTOS_EM_QUANTOS PEDIDO
filma() { local d=$1 w=$2 h=$3 hz=$4 cada=$5 x=png; [ "$w" -gt 480 ] && x=jpg; mkdir -p "$d/q"
  while :; do
    local c; c=$($PY - "$d/q" "$CAM" "$DE" "$ATE" "$hz" "$cada" "${LOTE:-24}" "$x" <<'PY'
import sys, os
d, cam, de, ate, hz, cada, n = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:5]), *map(int, sys.argv[5:8]); L = sorted((k for k in range(0, int(ate * hz) + 1, cada) if de <= k / hz < ate and not os.path.exists('%s/%04d.%s' % (d, k, sys.argv[8]))), key=lambda k: (k % 3 > 0, k))[:n]; print(';'.join('%s,%.5f' % (cam, k / hz) for k in L))
PY
); [ -z "$c" ] && break
    local t=lote-$$-$RANDOM; bash "$A/junta.sh" "$E" "$M" "$d/$t" "$LUGAR cams=$c w=$w h=$h folha=0 tag=f ${SS:+ss=$SS}" > "$d/registo.txt" 2>&1 || { mau=1; echo "FALHOU: veja $d/registo.txt"; tail -3 "$d/registo.txt"; ls "$d/$t"/*.png > /dev/null 2>&1 || return; }
    $PY - "$d/$t" "$d/q" "$hz" "$x" <<'PY'
import sys, os, glob, re, shutil
from PIL import Image
de, para, hz, x = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
for f in glob.glob(de + '/f-*.png'):
    a = '%s/%04d.%s' % (para, round(float(re.search(r'_([\d.]+)\.png$', f)[1]) * hz), x)
    if x == 'png': shutil.move(f, a)
    else: Image.open(f).convert('RGB').save(a + '.tmp', 'JPEG', quality=96, subsampling=0); os.replace(a + '.tmp', a)   # (a quarter of the weight: three hundred and eighty-four of them)
PY
    rm -rf "${d:?}/$t"; echo "$(ls "$d/q" | wc -l) quadros"; done
  $PY - "$d" "$hz" "$cada" "$x" <<'PY' || mau=1
import sys, os, glob, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw
d, hz, cada, tipo = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; L = sorted(glob.glob(d + '/q/*.' + tipo)); N = len(L); de3 = 1 if N <= 200 else 3; t = [int(os.path.basename(f)[:4]) / hz for f in L]; m, p, fita, manchas = [], [], [], []
def abre(f): x = Image.open(f).convert('RGB'); return np.asarray(x if x.width <= 480 else x.resize((480, 480 * x.height // x.width), Image.BOX), np.float32)
# what jumps, freezes or boils: how much each picture differs from the next — the last from the first —, over the whole and in the hundredth part of it that changes most. The fire breathes: what the whole picture did together is taken out first
a = abre(L[0])
for i in range(N):
    b = abre(L[(i + 1) % N]); k = a.mean(2) > 24; x = np.abs(b - a * np.median((b[k] + 1) / (a[k] + 1), 0)).mean(2); m.append(x.mean()); p.append(np.sort(x.ravel())[-x.size // 100:].mean())
    if i % de3 == 0: fita.append(Image.fromarray(a.astype(np.uint8))); manchas.append(Image.fromarray(np.clip(x * 5, 0, 255).astype(np.uint8)).convert('RGB'))
    a = b
m, p = np.array(m), np.array(p); med = np.array([np.median(np.r_[p, p, p][N + i - 4:N + i + 5]) for i in range(N)]); mau = [i for i in range(N) if p[i] > 2.2 * med[i] + 4]
open(d + '/salta.txt', 'w').write('segundo  muda em média  o centésimo que mais muda\n' + ''.join('%6.2f  %6.3f  %6.1f%s\n' % (t[i], m[i], p[i], '   <- salta' if i in mau else '') for i in range(N)))
print('no centésimo que mais muda, de um quadro para o seguinte: %.1f no meio, %.1f no menos (aos %.2f s), %.1f no mais (aos %.2f s); saltos: %s' % (np.median(p), p.min(), t[int(p.argmin())], p.max(), t[int(p.argmax())], ', '.join('%.2f' % t[i] for i in mau) or 'nenhum'))
for nome, X in (('folha', fita), ('salta', manchas)):
    if not X: continue
    k, w = 8, 240; h = round(w * X[0].height / X[0].width); F = Image.new('RGB', (k * w, h * ((len(X) + k - 1) // k)))
    for i, x in enumerate(X): x = x.resize((w, h), Image.LANCZOS); ImageDraw.Draw(x).text((4, 2), '%.2f' % t[i * de3], fill=(255, 230, 120)); F.paste(x, (i % k * w, i // k * h))
    F.save('%s/%s.jpg' % (d, nome), quality=88)
os.makedirs(d + '/ordem', exist_ok=True)
for f in glob.glob(d + '/ordem/*'): os.remove(f)
for i, f in enumerate(L): os.symlink(os.path.abspath(f), '%s/ordem/%04d.%s' % (d, i, tipo))
ff = shutil.which('ffmpeg') or __import__('imageio_ffmpeg').get_ffmpeg_exe(); subprocess.run([ff, '-y', '-loglevel', 'error', '-framerate', '%g' % (hz / cada), '-i', d + '/ordem/%04d.' + tipo, '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-movflags', '+faststart', d + '/filme.mp4'], check=True); print(N, 'quadros:', d + '/filme.mp4')
PY
}
for p in "$@"; do case $p in leis) leis || mau=1;; pequeno) filma "$S/pequeno" 480 270 24 3;; grande) filma "$S/grande" 960 540 24 1;; *) echo "não conheço «$p»"; mau=1;; esac; done
exit $mau
