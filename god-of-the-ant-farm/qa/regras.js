// regras: what the project asks of whoever touches a file (CLAUDE.md, «Antes de tocar num arquivo»; D-1239). The manual is two books,
// regras/FUNDACOES.md (the doors the code goes through) and regras/PROVAS.md (what to run), too long to be read whole by every hand: this finds
// the paragraphs that speak of the files one is about to touch. It only reads; it takes less than a second.
//   node qa/regras.js js/build3d.js js/luz3d.js   the doors and the proofs of these files: whole, those that rule them; of the others, the sentences
//   node qa/regras.js                             … of what this tree changed against the trunk, and is changing
//   node qa/regras.js provas [files]              only what to run
//   node qa/regras.js busca riqueza posto         the paragraphs that hold all these words (or pieces of words)
//   node qa/regras.js ler 42 'a forma'            these paragraphs, whole: by number, or by words of the title
//   node qa/regras.js indice                      every title, with its number
//   node qa/regras.js prova casa-cheia            what qa/README.md says of a tool: how it is run, what it proves (that list is 370 KB: never read it whole)
//   node qa/regras.js confere                     (a proof) each paragraph is found by some file, no name in them is of a file that is gone
const fs = require('fs'), path = require('path'), cp = require('child_process');
const LIVROS = path.join(__dirname, '..', 'regras'), le = f => { try { return fs.readFileSync(f, 'utf8'); } catch (e) { return ''; } };
// (the tree looked at is the one it is called from, though the books may be another's: a tree born before them uses the main folder's)
const ROOT = (() => { try { const t = path.join(cp.execFileSync('git', ['rev-parse', '--show-toplevel'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim(), 'god-of-the-ant-farm'); if (fs.existsSync(path.join(t, 'js'))) return t; } catch (e) { /* not in a tree */ } return path.join(__dirname, '..'); })();
const plano = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

// ------------------------------ the books ------------------------------
function livro(nome, letra) {
  const out = []; let tema = '', p = null;
  for (const l of le(path.join(LIVROS, nome)).split('\n')) {
    if (l.startsWith('## ')) { tema = l.slice(3); p = null; continue; }
    if (l.startsWith('- ')) { p = { n: out.length + 1, letra, tema, txt: l.slice(2) }; out.push(p); continue; }
    if (p && l.trim()) p.txt += '\n' + l;
  }
  for (const q of out) {
    const m = q.txt.match(/^\*\*(.+?)\*\*/); q.tit = m ? m[1] : q.txt.split('?')[0].slice(0, 150);
    // (what a paragraph rules is said at its head: of a door, the title and what stands in the brackets after it; of a proof, the question «Mexeu em …?»)
    q.cab = letra === 'P' ? q.txt.split(/\? (?:Também|Troca|`)/)[0] : (m ? m[0] : '') + q.txt.slice(m ? m[0].length : 0, (m ? m[0].length : 0) + 330).split(/\): /)[0];
  }
  return out;
}
const F = livro('FUNDACOES.md', 'F'), P = livro('PROVAS.md', 'P');

// ------------------------------ whom a paragraph speaks of ------------------------------
// (a name of the books may be a family: `js/int-*.js`, `js/nobre-<povo>*.js`, `arte/nobre/**`, a name with no folder, or one that leaves its .js to the one before)
const crases = s => (s.match(/`[^`\n]+`/g) || []).map(x => x.slice(1, -1));
const re = s => new RegExp('(^|/)' + s.replace(/^(\.\/|god-of-the-ant-farm\/|js\/|qa\/visual\/|qa\/|arte\/blender\/|arte\/gente\/|arte\/)/, '').split(/(\*\*|\*|<[a-z]+>|\{[^}]+\})/).map(x => x === '**' ? '.*' : x === '*' ? '[^/]*' : /^</.test(x) ? '[a-z0-9]+' : /^\{/.test(x) ? '(' + x.slice(1, -1).split(',').join('|') + ')' : x.replace(/[.+?^$()|[\]\\]/g, '\\$&')).join('') + '$');
const EXT = /\.(js|py|c|sh|css|html|md|json)$/;
const nomes = s => { const v = []; for (const c of crases(s)) for (const t of c.split(/[\s,;]+/)) if (EXT.test(t) || /\/\*\*$/.test(t)) v.push(re(t)); return v; };
// the doors a file opens: G.Xxx = … ; and the short name it gives them, which the books use too (const V = G.Village = {}: `V.grow`) — of one letter only the town's and the world's, for the others are everybody's
const portas = f => { const s = le(path.join(ROOT, f)), v = new Set(); if (!/^js\/.*\.js$/.test(f) || s.length > 3e6) return [];
  for (const m of s.matchAll(/(?:^|[\s;{(])(?:const (\w+) = )?G\.([A-Z][A-Za-z0-9]+)\s*=(?!=)/g)) { v.add('G.' + m[2]); if (m[1] && (m[1].length > 1 || (m[1] === 'V' && m[2] === 'Village') || (m[1] === 'W' && m[2] === 'World'))) v.add(m[1]); } return [...v]; };
const deP = g => g.startsWith('G.') ? g.replace('.', '\\.') + '\\b' : '\\b' + g + '\\.'; // (the alias only before a dot: `V.grow`)
const acha = f => f.replace(/^\.\//, '').replace(/^.*god-of-the-ant-farm\//, '');
function fala(p, f, ps) {
  if (nomes(p.cab).some(r => r.test(f))) return 2;                        // it rules this file
  if (ps.length && ps.length < 9 && ps.some(g => new RegExp('`' + deP(g).replace(/^\\b/, '')).test(p.tit + ' '))) return 2; // … or the door it opens
  if (nomes(p.txt).some(r => r.test(f)) || ps.some(g => new RegExp(deP(g)).test(p.txt))) return 1; return 0; }
const frases = s => s.split(/(?<=[.;:])\s+(?=[A-ZÀ-Úa-zà-ú*`«(])/);
const so = (p, f, ps) => { const b = path.basename(f); return frases(p.txt).filter(x => x.includes(b) || nomes(x).some(r => r.test(f)) || ps.some(g => new RegExp(deP(g)).test(x))).map(x => x.trim()).join(' … ').slice(0, 900); };

// ------------------------------ what was asked ------------------------------
const git = a => { try { return cp.execFileSync('git', a, { cwd: ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 1e8 }); } catch (e) { return ''; } };
function mudados() {
  const T = process.env.TRONCO || git(['branch', '--list', 'v[0-9]*', '--format=%(refname:short)']).split('\n').filter(x => /^v\d+$/.test(x)).sort((a, b) => b.slice(1) - a.slice(1)).find(t => git(['merge-base', 'HEAD', t]).trim());
  const base = T ? git(['merge-base', 'HEAD', T]).trim() : ''; const de = base && base !== git(['rev-parse', 'HEAD']).trim() ? base : 'HEAD';
  const v = new Set((git(['diff', '--name-only', '--relative', de]) + git(['ls-files', '--others', '--exclude-standard'])).split('\n').map(acha).filter(x => x && EXT.test(x) && !/^(worlds|planos|regras)\/|^(index\.html|qa\/(guard|qa|junta-inv)\.js|qa\/README\.md|js\/int-catalogo\.js)$|AUDIT\.md$/.test(x)));
  console.log(`(o que esta árvore mudou contra ${T && de !== 'HEAD' ? 'o tronco ' + T : 'o último commit'}: ${v.size} arquivos)`); return [...v]; }
const mostra = p => `\n[${p.letra}${p.n}] ${p.txt}`;
// (of a few files the paragraphs that rule them come whole; of many — a front's whole difference — the doors by the sentences that name the files, for one has read them on the way)
function regras(fs_, soProvas) {
  const inf = fs_.map(f => ({ f, ps: portas(f) })), muitos = fs_.length > 6; let nada = 1;
  for (const [L, tit] of soProvas ? [[P, 'AS PROVAS']] : [[F, 'AS PORTAS'], [P, 'AS PROVAS']]) {
    const inteiras = [], partes = [];
    for (const p of L) { let k = 0; const quem = []; for (const { f, ps } of inf) { const n = fala(p, f, ps); if (n) quem.push([n, f, ps]); k = Math.max(k, n); } if (k === 2 && !(muitos && L === F)) inteiras.push(p); else if (k) partes.push([p, quem.filter(q => q[0] === k)]); }
    if (inteiras.length || partes.length) nada = 0;
    console.log(`\n==================== ${tit}: ${inteiras.length} que mandam aqui, inteiras; ${partes.length} ${muitos && L === F ? 'que mandam ou falam daqui, pelas frases (inteiras: ler NÚMERO)' : 'que falam daqui, só as frases'} ====================`);
    for (const p of inteiras) console.log(mostra(p));
    if (partes.length && inteiras.length) console.log('\n-------------------- também falam daqui (inteiras: node qa/regras.js ler NÚMERO) --------------------');
    for (const [p, quem] of partes) console.log(`\n[${p.letra}${p.n}] ${p.tit.slice(0, 120)}\n    ${quem.map(([, f, ps]) => so(p, f, ps)).filter(Boolean).join(' … ').slice(0, 1200)}`);
  }
  if (nada) console.log('\nNenhum parágrafo fala destes arquivos: valem as regras de todo arquivo (CLAUDE.md) e o cabeçalho de cada um. Se é um módulo novo, o parágrafo dele chega com ele.'); }

const todos = F.concat(P);
// (the guard's rule 562 asks the same: a paragraph nobody can find is a rule nobody will keep)
function confere() {
  const T = git(['ls-files']).split('\n').filter(Boolean).map(acha), falhas = []; if (F.length < 121 || P.length < 78) falhas.push(`os livros encolheram: ${F.length} fundações (eram 121), ${P.length} provas (eram 78)`);
  for (const p of todos) { if (!nomes(p.txt).length && !/`(G|W|V|In|P|T|Po|C3|B3)\./.test(p.txt)) falhas.push(`[${p.letra}${p.n}] não diz arquivo nem porta: a ferramenta nunca o acha — ${p.tit.slice(0, 80)}`);
    for (const c of crases(p.txt)) for (const t of c.split(/[\s,;]+/)) if (/^[\w./-]+\.(js|py)$/.test(t) && T.length && !T.some(f => re(t).test(f))) falhas.push(`[${p.letra}${p.n}] fala de um arquivo que não há: ${t}`); }
  return falhas; }
module.exports = { F, P, confere, fala, portas };

if (require.main === module) {
  const [cmd, ...r] = process.argv.slice(2);
  if (cmd === 'indice') { let t = ''; for (const p of todos) { if (p.letra + p.tema !== t) { t = p.letra + p.tema; console.log(`\n## ${p.letra === 'F' ? '' : 'Provas — '}${p.tema}`); } console.log(`[${p.letra}${p.n}] ${p.tit}`); } }
  else if (cmd === 'busca') { const w = r.map(plano); const v = todos.filter(p => { const s = plano(p.txt); return w.every(x => s.includes(x)); }); console.log(`${v.length} parágrafos com ${r.join(' + ')}`); for (const p of v) console.log(v.length <= 8 ? mostra(p) : `[${p.letra}${p.n}] ${p.tit}`); if (v.length > 8) console.log('(inteiros: node qa/regras.js ler NÚMERO…)'); }
  else if (cmd === 'ler') for (const x of r) { const m = x.match(/^([FP]?)(\d+)$/i); const v = todos.filter(p => m ? p.n === +m[2] && (!m[1] || p.letra === m[1].toUpperCase()) : plano(p.tit).includes(plano(x))); if (!v.length) console.log('não achei: ' + x); for (const p of v) console.log(mostra(p)); }
  else if (cmd === 'prova') for (const x of r) { const v = le(path.join(__dirname, 'README.md')).split('\n').filter(l => /^\| `/.test(l) && plano(l.split('|')[1]).includes(plano(x).replace(/\.js$/, ''))); console.log(v.length ? v.map(l => '\n' + l).join('') : 'não achei no qa/README.md: ' + x); }
  else if (cmd === 'confere') {
    const T = git(['ls-files']).split('\n').filter(Boolean).map(acha), J = T.filter(f => /^js\/[^/]+\.js$/.test(f) && !/^js\/(nobre-|movelmesh|decomesh|tex3d|mesh-|int-catalogo|bodymesh|faunamesh|itemicons)/.test(f)), orf = J.filter(f => { const ps = portas(f); return !todos.some(p => fala(p, f, ps)); });
    console.log(`${F.length} fundações, ${P.length} provas; ${J.length} módulos, ${orf.length} de que nenhum parágrafo fala: ${orf.map(f => f.slice(3, -3)).join(', ')}`);
    const falhas = confere(); for (const f of falhas) console.log('FALHA: ' + f); console.log(falhas.length ? 'FALHOU' : 'PASSOU'); process.exit(falhas.length ? 1 : 0); }
  else { const provas = cmd === 'provas', A = (provas ? r : process.argv.slice(2)).map(acha); regras(A.length ? A : mudados(), provas); }
}
