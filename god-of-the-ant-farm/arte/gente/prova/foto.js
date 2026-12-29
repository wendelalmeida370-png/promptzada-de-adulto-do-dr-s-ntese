// foto: fotografa o pai e a filha dentro do motor do jogo (o palco é o palco.js, ao lado), por um estúdio já aberto — segundos por foto.
// A luz da gente é o luz.js, que vai junto com o palco em cada pedido.
//   node arte/gente/prova/foto.js ESTUDIO SAIDA "fundo=cinza hora=9.5 cams=pai@30,0.9;filha@-20,0.9;par@0,2.4 w=700 h=900 tag=a1" [ARQUIVO.js …]
//     ESTUDIO   a pasta de um estúdio aberto (node qa/visual/estudio.js abre ESTUDIO --mundo PALCO.json); várias mãos podem pedir ao mesmo
//     SAIDA     a pasta das fotos: SAIDA/<tag>-<câmera>.png, e SAIDA/<tag>.jpg com todas lado a lado (folha=0 sem ela)
//     fundo     cinza (só as pessoas: segundos) | rua (diante do palácio) | salao (dentro dele, na sala do trono)
//     povo, tipo, id, sala   outro lugar: povo=romano; tipo=taverna (a primeira do povo); id=3489 (um prédio certo); sala=salao (o ofício do cômodo; o trono, sem ela)
//     hora      a hora do relógio (sol nasce às 23.6 e se põe às 17.6: 9.5 meio do dia, 15.5 a tarde de ouro, 21.5 noite)
//     cams      quem@grau,distância[,fov[,alto[,tomba]]] separadas por «;» — quem: pai, filha ou par; grau 0 de frente, 90 o lado esquerdo
//               dela; a distância em metros; fov em graus (30); alto: sobe o alvo, em metros (0 = 4 cm abaixo dos olhos); tomba: o olho
//               mais alto (radianos)
//               um sexto número: os segundos da vida só daquela câmera; e «|pose» no fim, a pose só dela (as partes juntas por +)
//     mede      1: mede o que os dois custam (os triângulos, os desenhos, as imagens de cada material, o tempo do quadro com e sem eles)
//     hoje      1: duas pessoas de hoje do jogo ao lado do par
//     quem      pai,filha (o padrão) ou um só     nivel  0 perto · 1 rua · 2 praça     sem  partes a deixar de fora (sem=fios,pano)
//     manda     sol | fogo: de onde vem a chave (sem isto, a mais forte)     t  os segundos da vida mínima (0)
//     vida      uma pose no lugar da cena: vida=olha:camera;pisca:0.5;sorriso:0.4;cabeca:10,0,0;olhar:0,0;pai.olha:outro  (olha: camera, outro, frente)
//     q         media | alta | ultra     ss  2: desenhada no dobro e reduzida     gira  o par girado, em graus     lugar  x,z no quadro do lugar (na sala: do meio dela, −z o trono)
//     encara    quanto cada corpo do par se volta para o outro, em graus: sem isto, os 9 em que as mãos se encontram (palco.js, LUGAR)
//   Vários pedidos de uma vez, separados por « // », esperam na fila do estúdio uma vez só: e aqui sai uma linha por pedido. O registro de cada um fica em SAIDA/<tag>.txt.
//     ARQUIVO.js  os pacotes e as partes, na ordem em que se registram (os de sempre, sem nenhum: os do prova.json desta pasta)
// Sai 1 se um remendo não achou o seu lugar, se uma parte quebrou ou se o console reclamou.
'use strict';
const fs = require('fs'), path = require('path');
const [, , EST, SAIDA, TXT, ...ARQS] = process.argv; if (!EST || !SAIDA || TXT === undefined) { console.log('uso: node arte/gente/prova/foto.js ESTUDIO SAIDA "fundo=cinza cams=pai@30,0.9 …" [ARQUIVO.js …]  (veja o cabeçalho)'); process.exit(2); }
const espera = ms => new Promise(r => setTimeout(r, ms)); const lê = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch (e) { return null; } };
const F = n => path.join(path.resolve(EST), n), vivo = pid => { try { process.kill(pid, 0); return true; } catch (e) { return false; } };
const num = (v, d) => (v === undefined || v === '' ? d : +v);
const KV = TXT.split(' // ').map(x => { const kv = {}; for (const a of x.trim().split(/\s+/)) { const i = a.indexOf('='); if (i > 0) kv[a.slice(0, i)] = a.slice(i + 1); } return kv; });
const camsDe = kv => (kv.cams || 'pai@25,0.95;filha@-25,0.95;par@0,2.4').split(';').filter(Boolean).map(c => { const [c1, vida] = c.split('|'), [quem, r] = c1.split('@'), [g, d, f, a, t, seg] = (r || '').split(',').map(x => (x === undefined || x === '' ? undefined : +x)); return { n: c.replace(/[^\w.-]+/g, '_'), quem, grau: g || 0, dist: d || 1, fov: f || 30, alto: a || 0, tomba: t, t: seg, vida }; });
const arqs = (ARQS.length ? ARQS.map(a => path.resolve(a)) : ((lê(path.join(__dirname, 'prova.json')) || {}).arqs || []).map(a => path.join(__dirname, a)));
for (const a of arqs) if (!fs.existsSync(a)) { console.log('FALHOU: não há ' + a); process.exit(1); }
// (the seal of the files' text: two hands of one studio, or two versions of one hand, never share a program)
const PALCO = ['palco.js', 'luz.js'].map(a => path.join(__dirname, a)), selo = require('crypto').createHash('sha1').update(PALCO.concat(arqs).map(a => fs.readFileSync(a)).reduce((x, y) => Buffer.concat([x, y]), Buffer.alloc(0))).digest('hex').slice(0, 10);
const PEDIDOS = KV.map(kv => ({ selo, arqs: arqs.map(a => 'file://' + a), fundo: kv.fundo || 'cinza', povo: kv.povo || 'grego', tipo: kv.tipo || '', id: num(kv.id, 0), sala: kv.sala || '', hora: num(kv.hora, 9.5), quem: (kv.quem || 'pai,filha').split(','), nivel: num(kv.nivel, 0), encara: num(kv.encara, 0), sem: (kv.sem || '').split(',').filter(Boolean), manda: kv.manda || '', t: num(kv.t, 0), vida: kv.vida || '', hoje: num(kv.hoje, 0), mede: num(kv.mede, 0), q: kv.q || '', ss: num(kv.ss, 1), w: num(kv.w, 700), h: num(kv.h, 900), gira: num(kv.gira, 0), lugar: kv.lugar ? kv.lugar.split(',').map(Number) : null, cams: camsDe(kv) }));
(async () => {
  let e = lê(F('estudio.json')); if (!e || !vivo(e.pid)) { console.log(`FALHOU: nenhum estúdio aberto em ${EST}`); process.exit(1); }
  fs.mkdirSync(SAIDA, { recursive: true }); const n = Date.now() + '-' + process.pid, src = path.join(path.resolve(SAIDA), `.pedido-${n}.js`);
  // (one expression: the stage written again from the disk, the requests one after the other, the photographs; one that breaks does not take the others with it)
  fs.writeFileSync(src, `(async () => {\n${PALCO.map(a => fs.readFileSync(a, 'utf8')).join('\n')}\nconst R = []; for (const o of ${JSON.stringify(PEDIDOS)}) try { R.push(JSON.parse(await window.__GP.foto(o))); } catch (e) { R.push({ fotos: [], erros: [String((e && e.stack) || e).slice(0, 500)] }); }\nreturn R;\n})()`);
  fs.writeFileSync(F('pedidos/' + n + '.tmp'), JSON.stringify({ tipo: 'roda', txt: src })); fs.renameSync(F('pedidos/' + n + '.tmp'), F('pedidos/' + n + '.json')); let r = null;
  for (;;) { r = lê(F('respostas/' + n + '.json')); if (r) break; if (!vivo(e.pid)) { console.log('FALHOU: o estúdio caiu; veja ' + F('estudio.log')); process.exit(1); } await espera(120); }
  try { fs.unlinkSync(src); fs.unlinkSync(F('respostas/' + n + '.json')); } catch (x) { }
  let bad = !r.ok, T = null; const geral = []; for (const l of r.linhas) { if (l.startsWith('devolveu: ')) { T = JSON.parse(l.slice(10)); continue; } if (!/^PRONTO/.test(l)) bad = true; geral.push(l.slice(0, 600)); }
  const varios = KV.length > 1; if (varios || !T) for (const l of geral) console.log(l);
  for (const [i, D] of (T || []).entries()) { const kv = KV[i], tag = kv.tag || 'foto', feitas = [], L = varios ? [] : geral.slice(), diz = x => L.push(x); let mal = false; if (D.custo) L.push(...D.custo);
    for (const f of D.fotos) { const a = path.join(SAIDA, `${tag}-${f.n}.png`); fs.writeFileSync(a, Buffer.from(f.png.split(',')[1], 'base64')); feitas.push(a); diz(`${a}  ${(f.ms / 1000).toFixed(1)} s, ${Math.round(f.tris / 1000)} mil triângulos, ${f.calls} chamadas, a chave é do ${f.chave}`); for (const x of f.luz || []) diz('    ' + x); } for (const x of [...new Set(D.erros)]) { bad = mal = true; diz('ERRO: ' + x); }
    if (feitas.length > 1 && kv.folha !== '0') { const out = path.join(SAIDA, tag + '.jpg'); const py = process.env.PY || 'python3'; const c = require('child_process').spawnSync(py, ['-c', 'import sys\nfrom PIL import Image\nI=[Image.open(f).convert("RGB") for f in sys.argv[2:]]\nh=I[0].height\nw=sum(i.width for i in I)\no=Image.new("RGB",(w,h))\nx=0\nfor i in I:\n o.paste(i,(x,0)); x+=i.width\no.save(sys.argv[1],quality=92)', out, ...feitas]); if (!c.status) diz('folha ' + out); }
    if (kv.tag) fs.writeFileSync(path.join(SAIDA, tag + '.txt'), (varios ? (mal ? 'COM ERROS\n' : 'PRONTO\n') : '') + L.join('\n') + '\n'); if (varios) console.log(`${mal ? 'FALHOU ' : ''}${tag}: ${D.fotos.length} fotos${mal ? ' — ' + L.filter(x => x.startsWith('ERRO')).join('; ').slice(0, 300) : ''}`); else for (const l of L) console.log(l); }
  process.exit(bad ? 1 : 0);
})();
