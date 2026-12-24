// As tabuletas pequenas: fotografa cada uma no próprio jogo (a mesma tábua, a mesma luz) e grava arte/mini/<povo>/<k>.webp.
// O Álbum, os baralhos e os prêmios abrem na hora por elas, sem pôr 179 tábuas na placa do celular.
//   node qa/foto.js /tmp/minis pc oficina/minis.js        (SO=romano só um povo)
// Mudou a moldura, a luz ou uma pintura? Rode de novo.
const fs = require('fs'), path = require('path'), DE = path.resolve(__dirname, '..', 'arte', 'mini');
module.exports = async ({ page }) => {
  await page.waitForFunction(() => window.T && T.pronta, null, { timeout: 200000 }); await page.waitForTimeout(3000);
  await page.evaluate(() => { T.Cena.manual = 1; });
  const ids = (await page.evaluate(() => Object.keys(T.CARTAS))).filter(i => !process.env.SO || i.startsWith(process.env.SO + '.')); let soma = 0;
  for (const id of ids) {
    const u = await page.evaluate(async i => (await T.Tabuleta.face(i, 256, { viva: 1 })).toDataURL('image/webp', .84), id);
    if (!u.startsWith('data:image/webp')) throw new Error('sem webp: ' + id);
    const [p, k] = id.split('.'), b = Buffer.from(u.split(',')[1], 'base64'); fs.mkdirSync(path.join(DE, p), { recursive: true }); fs.writeFileSync(path.join(DE, p, k + '.webp'), b); soma += b.length;
  }
  console.log(ids.length + ' pequenas, ' + Math.round(soma / 1024) + ' KB');
};
