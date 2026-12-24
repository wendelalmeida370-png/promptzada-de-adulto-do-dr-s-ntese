// pagina: a pasta do jogo como ela vai à página. Uma página guarda no máximo 512 arquivos, e o jogo tem quase mil: os relevos e as alturas das
// pinturas vão em pacotes de quatro tabuletas, e as pequenas do Álbum num pacote por povo. Um pacote é um JSON { 'arte/…': 'data:…' }, que
// T.figura (js/base.js) abre; os outros arquivos vão como são. Ficam em casa a oficina, as provas e os cadernos.
//   node oficina/pagina.js SAIDA        (a pasta SAIDA fica igual ao jogo: o que sobrou de antes sai dela)
const fs = require('fs'), path = require('path'); const R = path.resolve(__dirname, '..'), S = path.resolve(process.argv[2] || ''); if (!process.argv[2] || S === R || R.startsWith(S + path.sep)) { console.log('diga a pasta de saída'); process.exit(1); }
globalThis.T = {}; for (const f of ['js/base.js', 'js/cartas-dados.js', 'js/colecao.js', 'arte/indice.js']) (0, eval)(fs.readFileSync(path.join(R, f), 'utf8').replace('window.T = window.T', 'globalThis.T = globalThis.T'));
const FORA = f => /^(oficina|qa)\/|^arte\/cartas\/exemplo\/|\.(py|md)$|(^|\/)\.|__pycache__/.test(f); const tudo = [];
(function anda(d) { for (const f of fs.readdirSync(path.join(R, d))) { const g = d ? d + '/' + f : f; if (FORA(g)) continue; fs.statSync(path.join(R, g)).isDirectory() ? anda(g) : tudo.push(g); } })('');
const ha = new Set(tudo), pac = {}, TIPO = { jpg: 'image/jpeg', webp: 'image/webp', png: 'image/png' };
// as seis da capa juntas (é a primeira coisa que se vê); depois, em cada povo, primeiro as do baralho com que se começa
const CAPA = ['classico.tiamat', 'grego.medusa', 'romano.jupiter', 'asteca.quetzalcoatl', 'egipcio.anubis', 'nordico.jormungandr'], quatro = 4;
const pinta = b => ['-r.jpg', '-z.jpg'].map(s => b + s).filter(f => ha.has(f)); const poe = (nome, l) => { l = l.filter(f => ha.has(f)); if (l.length) pac[nome] = l; };
poe('capa', CAPA.flatMap(i => pinta('arte/cartas/' + i.replace('.', '/'))));
for (const o of ['cartas', 'gente']) { const povos = [...new Set(Object.keys(T.ARTE[o]).map(i => i.split('.')[0]))];
  for (const p of povos) { let com = []; if (o === 'cartas') try { com = T.Colecao.primeira(p).map(x => typeof x === 'string' ? x : x.id); } catch (e) { }
    const ids = Object.keys(T.ARTE[o]).filter(i => i.startsWith(p + '.') && !(o === 'cartas' && CAPA.includes(i))), v = i => (com.indexOf(i) + 1) || 99; ids.sort((a, b) => v(a) - v(b));
    for (let i = 0; i < ids.length; i += quatro) poe((o === 'gente' ? 'gente-' : '') + p + (ids.length > quatro ? '-' + (i / quatro + 1) : ''), ids.slice(i, i + quatro).flatMap(k => pinta('arte/' + o + '/' + k.replace('.', '/')))); } }
for (const p of new Set(tudo.filter(f => f.startsWith('arte/mini/')).map(f => f.split('/')[2]))) poe('mini-' + p, tudo.filter(f => f.startsWith('arte/mini/' + p + '/')));
const dentro = new Set(Object.values(pac).flat()), sai = {};
for (const f of tudo) if (!dentro.has(f)) sai[f] = fs.readFileSync(path.join(R, f));
for (const [n, l] of Object.entries(pac)) sai['arte/pacotes/' + n + '.json'] = Buffer.from('{\n' + l.map(f => JSON.stringify(f) + ': "data:' + TIPO[f.split('.').pop()] + ';base64,' + fs.readFileSync(path.join(R, f)).toString('base64') + '"').join(',\n') + '\n}\n');
sai['arte/indice.js'] = Buffer.from(sai['arte/indice.js'].toString() + '// em que pacote vem cada figura (feito por oficina/pagina.js)\nT.ARTE.pacotes = ' + JSON.stringify(pac).replace(/\],"/g, '],\n  "') + ';\n');
let novos = 0, kb = 0, maior = 0; for (const [f, b] of Object.entries(sai)) { const g = path.join(S, f); kb += b.length / 1024; maior = Math.max(maior, b.length); if (fs.existsSync(g) && fs.readFileSync(g).equals(b)) continue;
  fs.mkdirSync(path.dirname(g), { recursive: true }); fs.writeFileSync(g, b); novos++; }
let velhos = 0; (function limpa(d) { for (const f of fs.readdirSync(path.join(S, d))) { const g = d ? d + '/' + f : f; if (fs.statSync(path.join(S, g)).isDirectory()) { limpa(g); continue; } if (!sai[g]) { fs.unlinkSync(path.join(S, g)); velhos++; } } })('');
const n = Object.keys(sai).length; console.log(`${n} arquivos (${Object.keys(pac).length} pacotes, com ${dentro.size} figuras) · ${(kb / 1024).toFixed(1)} MB · o maior, ${(maior / 1048576).toFixed(1)} MB · mudaram ${novos}, saíram ${velhos}`);
if (n > 500) { console.log('MAIS DE 500 ARQUIVOS: a página não aceita mais de 512'); process.exit(1); }
