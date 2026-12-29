// mala: o que viaja apertado com o jogo abre-se igual ao que se fechou (js/mala.js, D-1288b).
//   node qa/mala.js            a prova: o deflate de cada feitio, os mundos prontos letra por letra, o que veio danificado, o peso da página
//   node qa/mala.js aperta     põe na mala os mundos de worlds/ que ainda viajam em claro (os geradores — qa/prontos.js, qa/visual/palco.js — já os escrevem assim)
//                              e os campos compridos das malhas dos bichos, dos corpos, dos móveis e das coisas de dentro (js/faunamesh.js, js/bodymesh.js, js/movelmesh*, js/decomesh*,
//                              js/mesh-*): rode-o depois do arte/fauna.py, do arte/corpo.py, do arte/blender/pacotes.py e do arte/blender/exporta.py (D-1288c, D-1288d)
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib'), vm = require('vm');
const ROOT = path.resolve(__dirname, '..'), W = path.join(ROOT, 'worlds');
// um mundo pronto, como vai no arquivo: apertado, com os seus bytes
const letras = str => { const u = Buffer.from(str, 'utf8'); return [zlib.deflateRawSync(u, { level: 9, memLevel: 9 }).toString('base64'), u.length]; };
const linha = (key, str) => { const [z, n] = letras(str); return `G.Ready.got(${JSON.stringify(key)}, G.Mala.texto("${z}", ${n}));\n`; };
// um campo de uma malha: «~bytes~letras» apertado, ou como estava, se o aperto não lhe tira nada; e o caminho de volta, pelo zlib do Node (as provas que leem as malhas)
const FORMAS = ['js/faunamesh.js', 'js/bodymesh.js', ...fs.readdirSync(path.join(ROOT, 'js')).filter(f => /^(?:movelmesh|decomesh|mesh-).*\.js$/.test(f)).sort().map(f => 'js/' + f)], // (os bichos, os corpos; os móveis, as coisas e as malhas soltas: D-1288d)
   CAMPO = /"(~\d+~[A-Za-z0-9+/=]+|[A-Za-z0-9+/=]{200,})"/g;
const campo = s => { if (s[0] === '~') return s; const u = Buffer.from(s, 'base64'), z = `~${u.length}~${zlib.deflateRawSync(u, { level: 9, memLevel: 9 }).toString('base64')}`; return z.length < s.length * 0.97 ? z : s; };
const bytes = s => { const k = s[0] === '~' ? s.indexOf('~', 1) : -1; return new Uint8Array(k < 0 ? Buffer.from(s, 'base64') : zlib.inflateRawSync(Buffer.from(s.slice(k + 1), 'base64'))); };
module.exports = { letras, linha, bytes };
if (require.main !== module) return;

const G = {}; vm.runInThisContext('(function (window) {' + fs.readFileSync(path.join(ROOT, 'js/mala.js'), 'utf8') + '\n})')({ G });
const mundos = () => fs.readdirSync(W).filter(f => f.endsWith('.js') && f !== 'lista.js').sort();
const le = f => { let s = null; new Function('G', fs.readFileSync(path.join(W, f), 'utf8'))({ Mala: G.Mala, Ready: { got: (k, t) => { s = t; } } }); return s; };
if (process.argv[2] === 'aperta') {
  let a = 0, d = 0;
  for (const f of mundos()) {
    const t = fs.readFileSync(path.join(W, f), 'utf8'); a += t.length; if (t.includes('G.Mala.texto(')) { d += t.length; continue; }
    const str = le(f), i = t.indexOf('G.Ready.got('); const novo = t.slice(0, i) + linha(f.slice(0, -3), str);
    fs.writeFileSync(path.join(W, f + '.t'), novo); fs.renameSync(path.join(W, f + '.t'), path.join(W, f)); d += novo.length; if (le(f) !== str) throw new Error(f + ' não abriu igual');
  }
  console.log(`worlds/: ${(a / 1e6).toFixed(1)} MB → ${(d / 1e6).toFixed(1)} MB`);
  for (const f of FORMAS) { const g = path.join(ROOT, f), t = fs.readFileSync(g, 'utf8'), z = t.replace(CAMPO, (m, s) => `"${campo(s)}"`); if (z !== t) { fs.writeFileSync(g + '.t', z); fs.renameSync(g + '.t', g); } console.log(`${f}: ${(t.length / 1e6).toFixed(2)} MB → ${(z.length / 1e6).toFixed(2)} MB`); }
  process.exit(0);
}
let mau = 0; const diz = (ok, q, n) => { console.log(`${ok ? 'PASSOU' : 'FALHOU'} | ${q}${n ? ' | ' + n : ''}`); if (!ok) mau++; };
let sem = 7; const R = () => (sem = (sem * 16807) % 2147483647) / 2147483647;
const igual = (a, b) => !!a && a.length === b.length && Buffer.compare(Buffer.from(a), Buffer.from(b)) === 0;
{ // m1: cada feitio do deflate (em claro, o código fixo, o do próprio bloco; o que se repete de perto e de longe; vazio; um byte)
  const Z = zlib.constants, F = [], poe = (n, u) => { for (const strategy of [Z.Z_DEFAULT_STRATEGY, Z.Z_FIXED, Z.Z_HUFFMAN_ONLY, Z.Z_RLE]) for (const level of [0, 1, 6, 9]) F.push([`${n} e${strategy} n${level}`, u, zlib.deflateRawSync(u, { level, strategy })]); };
  poe('vazio', Buffer.alloc(0)); poe('um', Buffer.from([255])); poe('zeros', Buffer.alloc(70000)); poe('acaso', Buffer.from(Array.from({ length: 70001 }, () => R() * 256 | 0)));
  poe('texto', Buffer.from('a cidade acorda e o sol nasce; '.repeat(3000) + 'ção ñ 漢 🜂')); poe('longe', Buffer.concat([Buffer.from(Array.from({ length: 32000 }, () => R() * 256 | 0)), Buffer.alloc(0)].flatMap(b => [b, b, b])));
  poe('passo', Buffer.from(Array.from({ length: 50000 }, (_, i) => (i * i >> 7) & 255)));
  const x = F.filter(([, u, z]) => !igual(G.Mala.abre(z.toString('base64'), u.length), u)); diz(!x.length, 'm1 cada feitio do deflate abre igual', `${F.length} malas${x.length ? ': ' + x.slice(0, 5).map(q => q[0]).join(', ') : ''}`);
}
{ // m2: os mundos prontos: apertados, do tamanho que a lista diz, e um mundo de verdade
  const m = fs.readFileSync(path.join(W, 'lista.js'), 'utf8').match(/G\.Ready\.list\(([\s\S]*)\);\s*$/), lista = JSON.parse(m[1]), x = []; let n = 0, ms = 0, pior = 0;
  for (const f of mundos()) {
    const k = f.slice(0, -3), t = fs.readFileSync(path.join(W, f), 'utf8'); if (!t.includes('G.Mala.texto(')) { x.push(`${k} viaja em claro (node qa/mala.js aperta)`); continue; }
    const t0 = process.hrtime.bigint(), s = le(f), d = Number(process.hrtime.bigint() - t0) / 1e6; ms += d; pior = Math.max(pior, d); n++;
    let o = null; try { o = JSON.parse(s); } catch (e) { /* (dito abaixo) */ } if (!o || !o.villagers) x.push(`${k} não é um mundo`); else if (!lista[k]) x.push(`${k} não está na lista`); else if (lista[k].bytes !== s.length) x.push(`${k}: ${s.length} letras, a lista diz ${lista[k].bytes}`);
  }
  diz(!x.length && n > 0, 'm2 os mundos prontos abrem inteiros', x.join('; ') || `${n} mundos; o mais demorado, ${pior.toFixed(0)} ms`);
}
{ // m3: o que veio danificado: cortado, com uma letra trocada, com o tamanho errado — nulo, ou o texto que não é um mundo; nunca um erro, nunca um laço sem fim
  const u = Buffer.from(JSON.stringify(Array.from({ length: 900 }, (_, i) => ({ i, n: 'gente' + (i * 7919 % 977), x: R() })))), z = zlib.deflateRawSync(u, { level: 9 }); let caiu = 0, calado = 0, t0 = Date.now();
  for (let k = 0; k < 600; k++) {
    const b = Buffer.from(k % 3 ? z : z.subarray(0, R() * z.length | 0)), n = k % 3 === 2 ? u.length + (R() * 9 | 0) - 4 : u.length; if (k % 3 === 1) for (let j = 0; j < 1 + k % 4; j++) b[R() * b.length | 0] ^= 1 << (R() * 8 | 0);
    try { const a = G.Mala.abre(b.toString('base64'), n); if (a && a.length !== n) calado++; } catch (e) { caiu++; }
  }
  const t = G.Mala.texto('AAAA', 9); let mundo = true; try { JSON.parse(t); } catch (e) { mundo = false; }
  diz(!caiu && !calado && !mundo && typeof t === 'string' && Date.now() - t0 < 20000, 'm3 uma mala danificada não derruba nada', `600 malas; ${caiu} erros, ${calado} com o tamanho errado`);
}
{ // m5: as malhas dos bichos, dos corpos, dos móveis e das coisas de dentro: cada campo apertado abre igual ao do zlib, e nenhum que o aperto encurte viaja em claro (os geradores escrevem em claro: node qa/mala.js aperta)
  let n = 0, mal = 0, claro = 0, kb = 0, pior = 0; for (const f of FORMAS) for (const m of fs.readFileSync(path.join(ROOT, f), 'utf8').matchAll(CAMPO)) { const s = m[1]; kb += s.length; if (s[0] !== '~') { if (campo(s) !== s) claro++; continue; } n++; const t = process.hrtime.bigint(), u = G.Mala.bytes(s); pior = Math.max(pior, Number(process.hrtime.bigint() - t) / 1e6); if (u.buffer.byteLength !== u.length || !igual(u, bytes(s))) mal++; }
  diz(n > 5000 && !mal && !claro, 'm5 as malhas dos bichos, dos corpos, dos móveis e das coisas abrem iguais', `${n} campos, ${(kb / 1e6).toFixed(1)} MB; ${mal} diferentes, ${claro} em claro; o mais demorado, ${pior.toFixed(1)} ms`); }
{ // m4: a página inteira cabe no artefato (256 MB por versão, 511 arquivos): a casa para antes
  let b = fs.statSync(path.join(ROOT, 'index.html')).size, q = 1; const p = {};
  const anda = d => { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const f = path.join(d, e.name); if (e.isDirectory()) anda(f); else { const s = fs.statSync(f).size; b += s; q++; const k = path.relative(ROOT, f).split(path.sep)[0]; p[k] = (p[k] || 0) + s; } } };
  for (const d of ['js', 'worlds', 'css', 'capa', 'gente']) anda(path.join(ROOT, d));
  diz(b < 245e6 && q < 500, 'm4 a página cabe no artefato', `${(b / 1e6).toFixed(0)} MB de 245 (${Object.entries(p).map(([k, v]) => `${k} ${(v / 1e6).toFixed(0)}`).join(', ')}); ${q} arquivos de 500`);
}
console.log(mau ? `FALHOU: ${mau}` : 'PASSOU: a mala abre igual'); process.exit(mau ? 1 : 0);
