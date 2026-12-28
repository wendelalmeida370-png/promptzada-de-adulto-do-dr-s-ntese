// moeda-folha: bash qa/navegador.sh node qa/visual/moeda-folha.js PASTA — o dinheiro dos seis povos nas próprias peças da tela (o estilo do
// jogo, sem abrir o jogo): a linha sob o nome do corpo (26 px), a da economia (22), a pilha da mesa (30), a que voa (24) e a do diário (52),
// num celular em pé (2 pontos por px). O romano e o grego com seis governantes cada um. Só fotografa: a prova é a moeda-povo d9.
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'); const path = require('path'), fs = require('fs'); const ROOT = path.resolve(__dirname, '../..');
const OUT = path.resolve(process.argv[2] || path.join(require('os').tmpdir(), 'moeda-folha')); fs.mkdirSync(OUT, { recursive: true });
const M = require('../nodemundo.js'); const G = M.load({ extra: ['js/feicao.js'] }), Mo = G.Moeda; const casos = [];
M.novo({ seed: 5, type: 'continente', size: 64, tribes: 2, civs: ['romano', 'grego'] }); const S = G.S;
const um = (x, nome) => casos.push(`<div class="caso"><div id="inc-root"><div class="bo-chip" style="width:172px"><span class="bo-f">${Mo.fig(x, 26)}</span><b class="bo-n">12,4</b><span class="bo-nm"><span>${Mo.nome(12, x)}</span><small>${nome}</small></span></div></div>
  <div class="rm-money">${Mo.fig(x, 22)} Tesouro <b>${Mo.quanto(340, x)}</b></div><div class="meio"><span id="tab-panel" class="mesa" style="--moeda:url('${Mo.src(x, 30)}')"><span class="tb-coins">${'<i></i>'.repeat(3)}</span></span><i class="jfx-moeda" style="position:static;display:inline-block;--moeda:url('${Mo.src(x, 24)}')"></i>${Mo.fig(x, 52)}</div></div>`);
for (const civ of ['romano', 'grego']) { const f = [...S.factions.values()].find(q => q.civ === civ), L = [...S.villagers.values()].filter(v => G.Fac.idOfV(v) === f.id && v.age >= 16); [['m', 24], ['m', 38], ['m', 47], ['m', 68], ['f', 30], ['f', 66]].forEach(([g, a], i) => { const v = L[i % L.length]; v.g = g; v.age = a; f.leader = v.id; um(f, `rege aos ${a}`); }); }
for (const c of ['egipcio', 'nordico', 'asteca', 'classico']) um(c, 'da casa');
const css = fs.readFileSync(path.join(ROOT, 'css', 'style.css'), 'utf8').replace(/@import[^;]+;/g, '');
const html = `<!DOCTYPE html><html class="tem-moeda"><head><style>${css}</style><style>html,body{overflow:visible!important;height:auto!important;background:#2a221b!important;margin:0}.grade{display:grid;grid-template-columns:repeat(2,188px);gap:8px;padding:7px;color:#efe4cf;font:700 12.5px Nunito,system-ui,sans-serif}.caso{background:#1c1712;border-radius:10px;padding:7px;overflow:hidden}.caso #inc-root,.caso .mesa{position:static!important;display:inline-block!important;width:auto!important;height:auto!important;inset:auto!important;background:none!important;transform:none!important;padding:0!important;border:0!important;box-shadow:none!important;min-width:0!important;max-width:none!important}.caso .rm-money{display:flex;align-items:center;gap:6px;white-space:nowrap;font-size:11.5px}.meio{display:flex;align-items:center;gap:10px;margin-top:5px}</style></head><body><div class="grade">${casos.join('')}</div></body></html>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 398, height: 900 }, deviceScaleFactor: 2 }); p.setDefaultTimeout(480000);
  await p.setContent(html, { waitUntil: 'commit', timeout: 480000 }); await p.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => 0)))); const f = path.join(OUT, 'moedas-na-tela.png');
  await (await p.$('.grade')).screenshot({ path: f, timeout: 480000 }); await b.close(); console.log('foto: ' + f);
})();
