// moeda-folha: bash qa/navegador.sh node qa/visual/moeda-folha.js PASTA — as duas folhas do dinheiro dos seis povos. Só fotografa: a prova é a
// moeda-povo d9.
//  moedas-na-tela.png   nas próprias peças da tela (o estilo do jogo, sem abrir o jogo): a linha sob o nome do corpo (26 px), a da economia
//                       (22), a pilha da mesa (30), a que voa (24) e a do diário (52), num celular em pé (2 pontos por px)
//  moedas-de-perto.png  o dinheiro de cada povo de perto, o do valor grande, e o rosto de quem governa em seis governantes de cada povo que cunha
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'); const path = require('path'), fs = require('fs'); const ROOT = path.resolve(__dirname, '../..');
const OUT = path.resolve(process.argv[2] || path.join(require('os').tmpdir(), 'moeda-folha')); fs.mkdirSync(OUT, { recursive: true });
const M = require('../nodemundo.js'); const G = M.load({ extra: ['js/feicao.js'] }), Mo = G.Moeda; const casos = [], rostos = {};
M.novo({ seed: 5, type: 'continente', size: 64, tribes: 3, civs: ['romano', 'grego', 'asteca'] }); const S = G.S;
const REIS = [['m', 24], ['m', 38], ['m', 47], ['m', 68], ['f', 30], ['f', 66]]; const povo = civ => [...S.factions.values()].find(q => q.civ === civ);
const um = (x, nome) => casos.push(`<div class="caso"><div id="inc-root"><div class="bo-chip" style="width:196px"><span class="bo-f">${Mo.fig(x, 26)}</span><b class="bo-n">12,4</b><span class="bo-nm"><span>${Mo.nome(12, x)}</span><small>${nome}</small></span></div></div>
  <div class="rm-money">${Mo.fig(x, 22)} Tesouro <b>${Mo.quanto(340, x)}</b></div><div class="meio"><span id="tab-panel" class="mesa" style="--moeda:url('${Mo.src(x, 30)}')"><span class="tb-coins">${'<i></i>'.repeat(3)}</span></span><i class="jfx-moeda" style="position:static;display:inline-block;--moeda:url('${Mo.src(x, 24)}')"></i>${Mo.fig(x, 52)}</div></div>`);
// (the ruler of each case: a person of that people put on the seat, of the sex and the years asked)
const reina = (f, i) => { const L = [...S.villagers.values()].filter(v => G.Fac.idOfV(v) === f.id && v.age >= 16), v = L[i % L.length]; v.g = REIS[i][0]; v.age = REIS[i][1]; f.leader = v.id; return `rege aos ${v.age}`; };
for (const civ of ['romano', 'grego']) { const f = povo(civ); rostos[civ] = []; REIS.forEach((q, i) => { const diz = reina(f, i); um(f, diz); rostos[civ].push(`<figure>${Mo.fig(f, 178)}<figcaption>${q[0] === 'f' ? 'ela' : 'ele'} ${diz}</figcaption></figure>`); }); }
for (const c of ['egipcio', 'nordico', 'asteca', 'classico']) um(c, 'da casa');
const css = fs.readFileSync(path.join(ROOT, 'css', 'style.css'), 'utf8').replace(/@import[^;]+;/g, '');
const tela = `<!DOCTYPE html><html class="tem-moeda"><head><style>${css}</style><style>html,body{overflow:visible!important;height:auto!important;background:#2a221b!important;margin:0}.grade{display:grid;grid-template-columns:repeat(2,212px);gap:8px;padding:7px;color:#efe4cf;font:700 12.5px Nunito,system-ui,sans-serif}.caso{background:#1c1712;border-radius:10px;padding:7px;overflow:hidden}.caso #inc-root,.caso .mesa{position:static!important;display:inline-block!important;width:auto!important;height:auto!important;inset:auto!important;background:none!important;transform:none!important;padding:0!important;border:0!important;box-shadow:none!important;min-width:0!important;max-width:none!important}.caso .rm-money{display:flex;align-items:center;gap:6px;white-space:nowrap;font-size:11.5px}.meio{display:flex;align-items:center;gap:10px;margin-top:5px}</style></head><body><div class="grade">${casos.join('')}</div></body></html>`;
// (from near: the six, the two of the great value, the faces)
const R = povo('romano'), A = povo('asteca'); G.Dinheiro.prova(R).n.ouro = 6; G.Dinheiro.prova(A).n.tecido = 6; reina(R, 1); reina(povo('grego'), 3);
const DIZ = { romano: ['Roma', 'o denário de prata, com o rosto de quem governa'], grego: ['Os gregos', 'a dracma de prata, com o rosto de quem governa'], egipcio: ['O Egito', 'o deben: cobre pesado na balança'], nordico: ['Os nórdicos', 'prata cortada, paga pelo peso'], asteca: ['Os astecas', 'o grão de cacau, contado um a um'], classico: ['As primeiras cidades', 'o siclo: prata pesada, anotada no barro'] };
const cartao = (x, px, t, s) => `<figure>${Mo.fig(x, px)}<figcaption><b>${t}</b>${s}</figcaption></figure>`;
const perto = `<!DOCTYPE html><html><head><style>body{margin:0;background:#241c16;color:#e9dcc3;font:15px Nunito,system-ui,sans-serif}.f{width:1200px;padding:34px 30px 30px;box-sizing:border-box;background:radial-gradient(120% 90% at 30% 0,#3a2d22,#1d1611 75%)}h2{font:600 19px Georgia,serif;margin:26px 0 12px;color:#f3e7cf;border-bottom:1px solid #5b4733;padding-bottom:7px}h2:first-child{margin-top:0}.l{display:grid;gap:18px 14px}.a{grid-template-columns:repeat(3,1fr)}.b{grid-template-columns:repeat(6,1fr)}.d{grid-template-columns:repeat(2,370px);justify-content:center}figure{margin:0;text-align:center}figcaption{margin-top:9px;line-height:1.35;color:#cdbb9c}figcaption b{display:block;color:#f6ead2;font-size:17px}.b figcaption{margin-top:3px;font-size:13.5px}</style></head><body><div class="f">
  <h2>O dinheiro de cada povo</h2><div class="l a">${Object.keys(DIZ).map(c => cartao(povo(c) && c !== 'asteca' ? povo(c) : c, 232, ...DIZ[c])).join('')}</div>
  <h2>O do valor grande, só do que sobra</h2><div class="l d">${cartao(Mo.grande(R), 200, 'Roma', 'o áureo de ouro, com o mesmo rosto')}${cartao(Mo.grande(A), 200, 'Os astecas', 'a manta de algodão, dobrada e atada')}</div>
  <h2>Outro governante, outro cunho — Roma</h2><div class="l b">${rostos.romano.join('')}</div><h2>Os gregos</h2><div class="l b">${rostos.grego.join('')}</div></div></body></html>`;
(async () => {
  const b = await chromium.launch(); for (const [nome, html, sel, larg, dpr] of [['moedas-na-tela', tela, '.grade', 446, 2], ['moedas-de-perto', perto, '.f', 1200, 1.5]]) {
    const p = await b.newPage({ viewport: { width: larg, height: 900 }, deviceScaleFactor: dpr }); p.setDefaultTimeout(480000);
    await p.setContent(html, { waitUntil: 'commit', timeout: 480000 }); await p.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => 0)))); const f = path.join(OUT, nome + '.png');
    await (await p.$(sel)).screenshot({ path: f, timeout: 480000 }); await p.close(); console.log('foto: ' + f); }
  await b.close();
})();
