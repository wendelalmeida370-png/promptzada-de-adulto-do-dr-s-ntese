// som: as provas do som, sem navegador (o ffmpeg abre os mp3).
//   node qa/som.js [rápido]
//  s1 tudo o que se pode pedir existe · s2 os tamanhos (≤ 9 MB, cada banco no lugar) · s3 os níveis: nada estala, cada família de altura a ± 3 dB do alvo
//  s4 as emendas das músicas · s5 a faixa do telefone (300 Hz a 4 kHz carrega cada música) · s6 o T.Som sem navegador não quebra
//  s7 o que os outros arquivos da página pedem (T.Som.toca('…'), musica('…')) existe
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process'); const RAIZ = path.resolve(__dirname, '..');
for (const f of ['base', 'som-indice', 'som']) require(path.join(RAIZ, 'js', f + '.js')); const T = globalThis.T, D = T.SONS;
const RAPIDO = process.argv[2] === 'rápido'; let mal = 0; const conta = (ok, nome, o) => { if (!ok) mal++; console.log((ok ? 'ok    ' : 'FALHA ') + nome + (o ? '  ' + o : '')); };
const abre = (bytes, canais, sr) => { const b = execFileSync('ffmpeg', ['-nostdin', '-v', 'error', '-i', 'pipe:0', '-f', 'f32le', '-ac', String(canais), '-ar', String(sr), 'pipe:1'], {
  input: bytes, maxBuffer: 1 << 28 }); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };

// ------------------------------ s1: a lista fechada
const POVOS = ['romano', 'grego', 'egipcio', 'nordico', 'asteca', 'classico']; const MATS = ['pedra', 'barro', 'madeira', 'vidro'];
const OFERENDAS = 'anfora pao lamparina flauta cesta espelho touro elmo mascara lira colar taca manto barco arca coroa fogo trono'.split(' ');
const PODERES = ('forca golpe raio queda troca balanca avesso furia virada legiao bando alto cacada matador desafia sacrificio roda egide vento vinho noite usurpa firme pesagem ' +
  'juiz muralha renasce compra fio guia provoca furto devora presagio estandarte maldicao visao chama graca mare oferenda mordida escudo martelo eco aberta primeira enxame mao').split(' ');
const PEDE = [].concat(...['pega', 'pousa', 'vira', 'desliza', 'batida', 'racha', 'cacos'].map(n => MATS.map(m => n + '-' + m)), OFERENDAS.map(o => 'oferenda-' + o), PODERES, POVOS.map(p => 'milagre-' +
  p), POVOS.map(p => 'vitoria-' + p), POVOS.concat('formigas').map(p => 'destino-' + p),
  ('embaralha leque volta-mao nega pano rodada altar rufar luz-escapa chama-acende chama-ganha chama-apaga chama-gasta gloria gloria-alta gloria-fim gloria-menos valor leva ' +
    'perde-rodada empate dobra dobra-aceita entrega destino conjunto destino-final padrao passa comeca ultima sua-vez voa recua vira-bate desce-oferenda milagre-arma perto ' +
    'forca-sobe forca-desce submundo apaga volta colhe explode descobre ' +
    'botao botao-grande volta-tela aba liga desliga pagina painel painel-fecha poe-baralho tira-baralho ' +
    'novo po doura parada caminho conquista arca-cai arca-treme arca-abre arca-luz arca-sobem arca-carta arca-fim ' +
    'raridade-comum raridade-incomum raridade-rara raridade-lendaria raridade-unica plateia-oh plateia-ri plateia-palmas plateia-viva plateia-ai plateia-murmurio fala-homem fala-mulher derrota').split(' '));
const falta = PEDE.filter(n => !D.s[n]); conta(!falta.length, 's1 os ' + PEDE.length + ' sons pedidos existem', falta.join(' '));
const MUS = POVOS.concat('titulo', 'album', 'campeao', 'ultimo'); const fm = MUS.filter(n => !D.m[n]); conta(!fm.length, 's1 as dez músicas', fm.join(' '));
const apelidos = Object.entries(T.Som.APELIDOS).filter(([k, v]) => !k.startsWith('musica ') && !T.Som.existe(v)); conta(!apelidos.length, 's1 todo apelido leva a um som', apelidos.join(' '));
const so1 = 'pega pousa vira botao pagina'.split(' ').filter(n => D.s[n + '-madeira'] ? D.s[n + '-madeira'].v.length < 3 : (D.s[n] || { v: [] }).v.length < 3);
  conta(!so1.length, 's1 três variações do que se ouve muito', so1.join(' '));

// ------------------------------ s2: os tamanhos
let tudo = 0; const anda = p => { for (const f of fs.readdirSync(p)) { const q = path.join(p, f); if (fs.statSync(q).isDirectory()) anda(q); else tudo += fs.statSync(q).size; } }; anda(path.join(RAIZ, 'som'));
conta(tudo <= 9 * 1048576, 's2 tudo junto cabe em 9 MB', (tudo / 1048576).toFixed(2) + ' MB'); const bytes = {};
for (const b in D.bancos) { bytes[b] = fs.readFileSync(path.join(RAIZ, D.bancos[b].arq)); conta(bytes[b].length === D.bancos[b].bytes, 's2 o banco ' +
  b + ' é o do índice', (bytes[b].length / 1024).toFixed(0) + ' KB'); }

// ------------------------------ s3: os níveis
const ALVOS = {}; for (const n in D.s) ALVOS[n] = D.s[n].f;   // (a família de cada som: o que a oficina quis)
const passa = (x, f0, sr) => { const w = 2 * Math.PI * f0 / sr, c = Math.cos(w), a = Math.sin(w) / Math.SQRT2, y = new Float32Array(x.length);
  const b0 = (1 + c) / 2 / (1 + a), b1 = -(1 + c) / (1 + a), a1 = -2 * c / (1 + a), a2 = (1 - a) / (1 + a); let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < x.length; i++) {
    const v = b0 * x[i] + b1 * x1 + b0 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v; } return y; };
const agudo = (x, sr) => { const k = Math.tan(Math.PI * 1500 / sr), b = 1 / (1 + k), a = (k - 1) / (k + 1); let x1 = 0, y1 = 0; const y = new Float32Array(x.length); for (let i = 0; i < x.length; i++) {
  y1 = b * (x[i] - x1) - a * y1; x1 = x[i]; y[i] = 0.75 * x[i] + 0.75 * y1; } return y; };
const janela = (x, sr) => { const n = Math.floor(0.125 * sr); let s = 0, m = 0; for (let i = 0; i < x.length + n; i++) { const v = i < x.length ? x[i] : 0, w = i >= n ? x[i - n] : 0; s += v * v - w * w;
  if (s > m) m = s; } return 10 * Math.log10(m / n + 1e-12); };
const forca = (x, sr) => Math.max(janela(agudo(passa(x, 260, sr), sr), sr), janela(agudo(passa(x, 60, sr), sr), sr) - 5);
if (!RAPIDO) {
  const fora = [], estala = [], longos = [], mudos = [], conto = [];
  for (const n in D.s) D.s[n].v.forEach((v, i) => {
    const x = abre(bytes[v.b].subarray(v.o, v.o + v.n), 1, 44100); let p = 0; for (const a of x) if (Math.abs(a) > p) p = Math.abs(a); const g = D.s[n].g; const f = forca(x, 44100) + 20 * Math.log10(g);
    if (p * g > 1) estala.push(n + ' ' + p.toFixed(2)); if (p < 0.2) mudos.push(n); if (Math.abs(f - ALVOS[n]) > 3) fora.push(n + '/' + i + ' ' + f.toFixed(1) + ' (alvo ' + ALVOS[n] + ')');
      if (Math.abs(x.length / 44100 - v.d) > 0.09) longos.push(n + ' ' + (x.length / 44100).toFixed(2) + '≠' + v.d);
    let j = 0; while (j < x.length && Math.abs(x[j]) < p * 0.08) j++; const d = j / 44100 - v.a; if (d < -0.012 || d > 0.07) conto.push(n + ' ' + d.toFixed(3));
  });
  conta(!estala.length, 's3 nenhum som estala', estala.join(' · ')); conta(!mudos.length, 's3 nenhum som mudo', mudos.join(' '));
    conta(!fora.length, 's3 cada som a ± 3 dB da sua família', fora.join(' · ')); conta(!longos.length, 's3 as durações são as do índice', longos.join(' · '));
      conta(!conto.length, 's3 o começo de cada som está onde o índice diz', conto.join(' · '));
}

// ------------------------------ s4 e s5: as músicas
if (!RAPIDO) for (const n in D.m) for (const c of ['calma', 'tensao']) {
  const m = D.m[n][c]; if (!m) continue; const sr = 32000; const x = abre(fs.readFileSync(path.join(RAIZ, m.arq)), 1, sr); const L = Math.round(m.dura * sr), a = Math.round(m.de * sr);
  // (o que vem depois do fim do laço é o que vem depois do começo: a emenda é só passar de um ponto a outro igual)
  let e = 0, s = 0; for (let i = -2400; i < 2400; i++) { const d = x[a + i] - x[a + L + i]; e += d * d; s += x[a + i] * x[a + i]; } const r = 10 * Math.log10(e / (s + 1e-9) + 1e-9);
    let p = 0, q = 0, t = 0; for (const v of x) { p = Math.max(p, Math.abs(v)); }
  const dentro = x.subarray(a, a + L), y = passa(dentro, 300, sr); let g = 0, k = 0; const w = Math.exp(-2 * Math.PI * 4000 / sr); for (let i = 0; i < L; i++) { k = k * w + y[i] * (1 - w); g += k * k;
    q += dentro[i] * dentro[i]; } t = 10 * Math.log10(g / q);
  // (o volume não pode cair nem saltar na emenda: meio segundo de cada lado)
  const rm = i => { let z = 0; for (let j = 0; j < sr / 2; j++) { const v = dentro[(i + j + L) % L]; z += v * v; } return 10 * Math.log10(z / (sr / 2) + 1e-9); }; const salto = Math.abs(rm(0) - rm(-sr / 2));
  // (o estalo: a curva do som no ponto da emenda não pode ser mais brusca do que já é em volta dele; o mp3 nunca devolve a mesma onda duas vezes, só a mesma música)
  const J = new Float32Array(8000); J.set(x.subarray(a + L - 4000, a + L)); J.set(x.subarray(a, a + 4000), 4000); let ali = 0, volta = 0; for (let i = 1; i < 7999; i++) {
    const c2 = Math.abs(J[i - 1] - 2 * J[i] + J[i + 1]); if (i > 3997 && i < 4002) ali = Math.max(ali, c2); else volta = Math.max(volta, c2); }
  conta(r < -7 && ali <= volta * 1.05 && p < 1.02, 's4 a emenda de ' + n + '/' + c, 'diferença ' + r.toFixed(0) + ' dB, estalo ' + (ali / volta).toFixed(2) + ' do que há em volta, pico '
      + p.toFixed(2) + ', ' + m.dura.toFixed(1) + ' s, salto ' + salto.toFixed(1) + ' dB');
    conta(t > -9, 's5 num telefone se ouve ' + n + '/' + c, 'de 300 a 4000 Hz: ' + t.toFixed(1) + ' dB do todo');
  if (c === 'tensao') { const v = D.m[n].calma.dura / m.dura; conta(Math.abs(v - Math.round(v)) < 1e-9, 's4 a tensão de ' + n + ' cabe inteira na calma', v + '×'); }
}

// ------------------------------ s6: sem navegador, em silêncio
{ const S = T.Som; let ok = true; try { const h = S.toca('raio', { de: -1, tom: 1.1 }); ok = !!h && h.contato > 0.1; h.para(); S.toca('não-existe'); ok = ok && S.faltam['não-existe'] === 1;
  S.musica('romano', 1); S.tensao(0.5); S.volume({ musica: 0.2, mudo: true }); ok = ok && S.volume().musica === 0.2; S.conta(5); S.musica(null); S.cala(); S.acorda(); } catch (e) { ok = false;
    console.log(e); } conta(ok && !T.erros.length, 's6 o T.Som sem som não quebra'); }

// ------------------------------ s7: o que a página pede
{ const pedidos = {}; for (const f of fs.readdirSync(path.join(RAIZ, 'js'))) { if (/^som/.test(f)) continue; const t = fs.readFileSync(path.join(RAIZ, 'js', f), 'utf8');
  for (const m of t.matchAll(/(?:Som\.toca|\bsom|\btocaSom)\(\s*'([^']+)'(\s*\+)?/g)) if (!m[2]) (pedidos[m[1]] = pedidos[m[1]] || new Set()).add(f); }
  const q = Object.keys(pedidos).filter(n => !T.Som.existe(n)); conta(!q.length, 's7 os ' + Object.keys(pedidos).length + ' sons que a página pede existem', q.map(n => n + ' (' +
    [...pedidos[n]].join(', ') + ')').join(' · ')); }
console.log(mal ? mal + ' FALHA(S)' : 'tudo certo'); process.exit(mal ? 1 : 0);
