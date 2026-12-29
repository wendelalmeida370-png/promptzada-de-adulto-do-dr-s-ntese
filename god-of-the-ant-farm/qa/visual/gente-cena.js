// ============================================================
//  gente-cena: a cena «A gente nova» (js/gente-cena.js; a pasta gente/, que o arte/gente/prova/publica.py escreve): o pai e a filha no salão do palácio
//  grego e na rua, dentro do jogo.
//   node qa/visual/gente-cena.js                                         em Node, segundos:
//    n1  a porta fechada não custa nada: ao abrir o jogo, nos mundos prontos e na exposição, nada da pasta gente/ é pedido, e nada da cena está na 3D
//    n2  os arquivos: dez no máximo, nenhum acima de 8 MB, o conjunto do PC até 18, o do celular até 7, do tamanho que a lista diz; a cor e o relevo em WebP,
//        nenhum JPEG; nenhum manequim; cada pacote diz de que conjunto é
//    n3  os pacotes abrem: cada lista de números do tamanho que diz, cada nível que ficou em casa responde por outro; e, com MESA=pasta, os números do PC são os da mesa
//    n4  a marca do mundo: a hora emprestada e devolvida, seis mil vezes, deixa o mundo como estava; e fora da exposição a hora não se move
//    n5  «Antes»: as duas pessoas de hoje, crescidas e vestidas, no lugar e nas cores dos dois, e o mundo como estava
//   bash qa/navegador.sh node qa/visual/gente-cena.js PASTA [fone|pc]     no navegador (o mais lento é a foto, no fim de cada um):
//    c1  pelo endereço #gente-nova, sem mais nada: a cena de pé, o fio andando com o que se fez, nenhuma tela preta sem palavras
//    c2  um dedo gira, dois aproximam (a roda, no PC): de 6 m a 0,6 m, os olhos nos rostos de perto, nunca abaixo do chão nem dentro de uma parede
//    c3  cada botão: «Antes» e «Agora», a rua e o salão, «Voltar»
//    c4  as imagens de cada material: catorze no máximo; os triângulos, os desenhos e o quadro com e sem eles
//    c5  os casos ruins: aberta duas vezes; largada no meio da carga; um arquivo que não vem; a imagem trocada lá dentro; o celular virado; a placa tirada e devolvida;
//        o endereço com o jogo aberto; o passeio e o corpo depois dela
//    c6  o que fica depois de três visitas: a mesma memória da placa, e a mesma marca do mundo
//   env: ONLY=c1,c3   Q=alta (a imagem)   FOTO=0 (sem fotografias)
// ============================================================
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib'); const JOGO = path.resolve(process.env.JOGO || path.join(__dirname, '..', '..')), GENTE = path.join(JOGO, 'gente'), OUT = process.argv[2] && path.resolve(process.argv[2]), QUAL = process.argv[3] || '';
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean), quer = p => !ONLY.length || ONLY.includes(p), bad = []; let n = 0; const ok = (c, m) => { n++; if (!c) bad.push(m); console.log(`${c ? '  certo  ' : '  FALHOU '} ${m}`); return !!c; }, MB = 1048576;
const fim = () => { console.log(bad.length ? `FALHOU: ${bad.length} de ${n}` : `PASSOU: ${n} conferências`); process.exit(bad.length ? 1 : 0); };

// ------------------------------ em Node ------------------------------
const lista = () => { const w = {}; new Function('window', fs.readFileSync(path.join(GENTE, 'cena.js'), 'utf8').split('\n').slice(0, 12).filter(l => /^window\.__GP/.test(l)).join('\n'))({ __GP: w }); return w; };
const pacotes = f => { const P = {}; new Function('window', fs.readFileSync(f, 'utf8'))({ __GP: { pacote: (k, d, de) => { P[k] = { d, de }; } } }); return P; };
const anda = (v, k, f) => { if (typeof v === 'string') f(v, k); else if (v && typeof v === 'object') for (const q in v) anda(v[q], k + '.' + q, f); };
function noNode() {
  const T = require('./tres-node.js'), pedidos = []; const { G, M, scene } = T.load({ extra: [], root: process.env.JOGO }); const C = G.GenteCena; G.Movel3D.script = (f, done) => { pedidos.push(f); done(false); };
  const marca = () => JSON.stringify(G.Save.serialize());
  if (quer('n1')) { M.pronto('vitrine'); G.Passeio.sedes(); ok(C && !C.on(), 'o módulo está no jogo, e a cena fechada'); ok(!pedidos.some(f => /^gente\//.test(f)) && !global.window.__GP, 'ao abrir o jogo e a exposição nada da pasta gente/ foi pedido'); ok(!G.Realm.palco && !G.People3D.cena, 'e nenhuma porta da 3D está na mão dela');
    const h = fs.readFileSync(path.join(JOGO, 'index.html'), 'utf8'), js = fs.readdirSync(path.join(JOGO, 'js')).filter(f => f.endsWith('.js') && f !== 'gente-cena.js' && fs.statSync(path.join(JOGO, 'js', f)).size < 1.5 * MB); ok(!/["'(]gente\//.test(h) && !js.some(f => /['"`]gente\//.test(fs.readFileSync(path.join(JOGO, 'js', f), 'utf8'))), 'só o js/gente-cena.js nomeia a pasta gente/'); }
  const F = fs.existsSync(GENTE) ? fs.readdirSync(GENTE) : [], L = lista().lista || {}, D = {};
  if (quer('n2')) { const S = f => fs.statSync(path.join(GENTE, f)).size, soma = q => (L[q] || []).reduce((a, x) => a + S(x[0]), 0); ok(F.length > 0 && F.length <= 10, `${F.length} arquivos em gente/ (dez no máximo)`); ok(F.every(f => S(f) <= 8 * MB), `nenhum acima de 8 MB (o maior: ${(Math.max(...F.map(S)) / MB).toFixed(2)})`);
    ok(soma('pc') > 0 && soma('pc') <= 18 * MB, `o conjunto do PC: ${(soma('pc') / MB).toFixed(2)} MB (18 no máximo)`); ok(soma('fone') > 0 && soma('fone') <= 7 * MB, `o do celular: ${(soma('fone') / MB).toFixed(2)} MB (7 no máximo)`); ok(Object.values(L).flat().every(([f, b]) => F.includes(f) && S(f) === b), 'cada arquivo da lista está lá, do tamanho que ela diz');
    ok(F.every(f => f === 'cena.js' || Object.values(L).flat().some(x => x[0] === f)), 'e nenhum está fora dela'); let jpg = 0, webp = 0, manequim = 0, alheio = 0; for (const q in L) for (const [f] of L[q]) { const P = pacotes(path.join(GENTE, f)); for (const k in P) { if (/manequim|antes-do-sob|corpo-nu/.test(k)) manequim++; if (P[k].de !== q) alheio++; anda(P[k].d, k, s => { if (/^data:image\//.test(s)) { if (/^data:image\/webp/.test(s)) webp++; else jpg++; } }); D[q] = Object.assign(D[q] || {}, { [k]: P[k].d }); } }
    ok(webp > 0 && !jpg, `${webp} imagens, todas em WebP (${jpg} noutro formato)`); ok(!manequim, 'nenhum manequim'); ok(!alheio, 'cada pacote diz de que conjunto é'); ok(!/manequim-|corpo-nu/.test(fs.readFileSync(path.join(GENTE, 'cena.js'), 'utf8').replace(/\/\/.*$/gm, '')), 'nem as partes falam deles'); }
  if (quer('n3')) { const erros = [], GP = { erros }; let listas = 0, longe = 0, mal = 0; for (const q in L) { if (!D[q]) for (const [f] of L[q]) { const P = pacotes(path.join(GENTE, f)); for (const k in P) D[q] = Object.assign(D[q] || {}, { [k]: P[k].d }); } anda(D[q], q, s => { if (s[0] !== '~') return; listas++; const v = s.indexOf(','), b = parseInt(s.slice(4, v), 16), u = C.prova.destrama(GP, s); if (u.length !== b) mal++; });
      const conta = v => { if (Array.isArray(v)) v.forEach(x => { if (x && x.$ !== undefined) { longe++; if (!v[x.$] || v[x.$].$ !== undefined) mal++; } else conta(x); }); else if (v && typeof v === 'object') Object.values(v).forEach(conta); }; conta(D[q]); const R = C.prova.remete(JSON.parse(JSON.stringify(D[q]))); if (JSON.stringify(R).includes('{"$":')) mal++; }
    ok(listas > 100 && !mal && !erros.length, `${listas} listas de números abrem do tamanho que dizem; ${longe} níveis que ficaram em casa respondem por outro (${mal} mal, ${erros.length} erros)`);
    if (process.env.MESA) { const O = {}; for (const f of fs.readdirSync(process.env.MESA).filter(f => f.endsWith('.js'))) { const P = pacotes(path.join(process.env.MESA, f)); for (const k in P) O[k] = P[k].d; } let iguais = 0, outros = 0; const par = (a, b, k) => { if (typeof a === 'string') { if (a[0] === '~') { const x = Buffer.from(C.prova.destrama(GP, a)), y = Buffer.from(b, 'base64'); if (x.equals(y)) iguais++; else { outros++; if (outros < 5) console.log('    outro: ' + k); } } } else if (a && typeof a === 'object') for (const q in a) if (b) par(a[q], b[q], k + '.' + q); }; for (const k in D.pc) if (O[k]) par(D.pc[k], O[k], k); ok(iguais > 100 && !outros, `${iguais} listas do PC iguais às da mesa, número por número (${outros} outras)`); } }
  if (quer('n4')) { M.pronto('vitrine'); const a = marca(), Pa = G.Passeio, t0 = G.S.time; let mal = 0; for (let i = 0; i < 6000; i++) { const t = (i * 0.61803398875 + 0.1) % 1; G.S.time = t; Pa.hora(i % 2 ? 21.5 : 14); Pa.relogio(t); if (G.S.time !== t) mal++; } G.S.time = t0; Pa.hora(21.5); Pa.relogio(t0); ok(!mal && marca() === a, `a hora emprestada volta ao mesmo número (${mal} de 6000 não), e o mundo é o mesmo`); M.pronto('cidade'); const t1 = G.S.time; Pa.hora(21.5); Pa.relogio(0.5); ok(G.S.time === t1, 'fora da exposição a hora não se move'); }
  if (quer('n5')) { M.pronto('vitrine'); const a = marca(), P3 = G.People3D, b = [...G.S.buildings.values()].find(x => x.type === 'palacio' && x.style === 'grego'), eu = { antes: true, b, pe: [100, 2, 100], chao: 2, vira: 0.7, GP: { LUGAR: { pai: [-0.26, 0.16], filha: [0.26, -0.16] } } }, corpos = [], corpo = P3.body; void scene; const pele = P3.skin; P3.skin = () => pele() || true; P3.body = (i, X, Y, Z, yaw, pose, look) => { corpos.push({ i, X, Y, Z, yaw, pose, look }); };
    try { for (let k = 0; k < 40; k++) { corpos.length = 0; C.prova.deHoje(eu, 0.05); } } finally { P3.body = corpo; P3.skin = pele; } const [p, f] = corpos; ok(corpos.length === 2 && eu.dantes.pai.v.g === 'm' && eu.dantes.filha.v.g === 'f' && eu.dantes.pai.v.age === 62 && eu.dantes.filha.v.age === 30, 'duas pessoas, um homem de 62 e uma mulher de 30');
    ok(p && f && Math.abs(Math.hypot(p.X - f.X, p.Z - f.Z) - 0.52) < 1e-6 && p.Y === 2, 'uma ao lado da outra, como os dois'); const vira = q => Math.PI / 2 - q.yaw; ok(p && Math.abs(vira(p) - 0.86) < 1e-6 && Math.abs(vira(f) - 0.54) < 1e-6, 'viradas como eles'); ok(p && p.look.out && Math.abs(p.look.out.lin.cloth[0] - 0.58) < 1e-6 && Math.abs(f.look.out.lin.cloth[0] - 0.215) < 1e-6, 'vestidas nas cores deles'); ok([p, f].every(q => q && Object.values(q.pose).every(x => typeof x !== 'number' || Number.isFinite(x))), 'e a pose delas é de números'); ok(marca() === a, 'e ninguém do mundo mudou'); }
  fim();
}
if (!OUT) noNode();
