// conta.js — conta no próprio jogo os números de «O tamanho do que já existe» (dados.js, `numeros`) e diz os que mudaram.
//   node conta.js [PASTA_DO_JOGO]        a pasta onde está o index.html do jogo; sem dizer nada, a que fica duas acima desta
// Sai com 1 se algum número da página não for o do jogo. No dados.js não mexe: quem o acerta é a mão.
// O que contou fica em contado.json, ao lado: é com ele que o confere.js, que é rápido, compara os números da página.
'use strict';
const fs = require('fs'),
  path = require('path'),
  vm = require('vm');
const aqui = __dirname,
  jogo = path.resolve(process.argv[2] || path.join(aqui, '..', '..'));
if (!fs.existsSync(path.join(jogo, 'qa', 'visual', 'tres-node.js'))) {
  console.log(`Não achei o jogo em ${jogo}.\nDiga a pasta dele: node conta.js /caminho/god-of-the-ant-farm`);
  process.exit(2);
}
const sai = console.log.bind(console);
const quantos = o => (!o ? 0 : Array.isArray(o) ? o.length : o instanceof Map || o instanceof Set ? o.size : Object.keys(o).length);

// o que a página diz
const caixa = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(aqui, 'dados.js'), 'utf8'), caixa);
const pagina = caixa.window.MAPA.numeros,
  contado = {};

// o jogo inteiro aberto em Node, calado (os avisos dele não interessam aqui)
let G = null,
  falhou = '';
try {
  const antes = process.cwd(),
    vozes = ['log', 'info', 'warn', 'error'].map(n => [n, console[n]]);
  process.chdir(jogo);
  vozes.forEach(([n]) => (console[n] = () => {}));
  try {
    G = require(path.join(jogo, 'qa', 'visual', 'tres-node.js')).load({ extra: [], qa: false }).G;
  } finally {
    vozes.forEach(([n, f]) => (console[n] = f));
    process.chdir(antes);
  }
} catch (e) {
  falhou = e.message.split('\n')[0];
}

// as peças nobres não vêm com o jogo aberto: estão nos pacotes, e cada pacote diz os nomes das suas
function pecasNobres() {
  const nomes = new Set(),
    js = path.join(jogo, 'js');
  for (const f of fs.readdirSync(js).filter(f => /^nobre-.+\.js$/.test(f))) {
    const g = { Nobre3D: { receive: (povo, k) => Object.keys(k.modelos || {}).forEach(n => nomes.add(povo + ' ' + n)) } };
    try {
      vm.runInNewContext(fs.readFileSync(path.join(js, f), 'utf8'), { G: g, window: { G: g }, self: { G: g } });
    } catch (e) {
      sai(`  (o pacote ${f} não abriu: ${e.message.split('\n')[0]})`);
    }
  }
  return nomes.size;
}
// as descobertas ainda são plano: uma linha da tabela por descoberta, com a era na primeira casa
function descobertas() {
  const f = path.join(jogo, 'planos', 'saber.md');
  if (!fs.existsSync(f)) return null;
  const t = fs.readFileSync(f, 'utf8'),
    fim = t.indexOf('**A conta:**');
  return (fim < 0 ? t : t.slice(0, fim)).split('\n').filter(l => /^\| *(I|II|III|IV|V|VI) *\|/.test(l)).length;
}

// o nome escrito na página → de onde sai a conta
const FONTES = {
  'espécies de bichos': () => G && quantos(G.Animals.DEF),
  'tipos de prédio': () => G && quantos(G.BDEF),
  'poderes divinos': () => G && quantos(G.POWERS),
  'peças de palácio e templo': pecasNobres,
  'tipos de móvel': () => G && quantos(G.Interiors.ITEMS),
  'objetos que cabem na mão': () => G && G.ItemArt.keys().length,
  'gestos de trabalho': () => G && quantos(G.Act.ANIM),
  'descobertas planejadas': descobertas,
};
if (!G) sai(`O jogo não abriu em Node (${falhou}). Só conto o que está escrito nos arquivos.`);
let mal = 0;
for (const { n, v } of pagina) {
  if (!FONTES[n]) {
    sai(`?       ${n}: ${v} na página, e eu não sei onde contar isto (ponha a fonte em FONTES, no conta.js)`);
    mal++;
    continue;
  }
  let x = null;
  try {
    x = FONTES[n]();
  } catch (e) {
    x = null;
  }
  if (!x) {
    sai(`?       ${n}: ${v} na página, e não consegui contar no jogo`);
    mal++;
  } else contado[n] = x;
  if (x && x !== v) {
    sai(`MUDOU   ${n}: a página diz ${v}, o jogo tem ${x}`);
    mal++;
  } else if (x) sai(`certo   ${n}: ${v}`);
}
if (G)
  fs.writeFileSync(
    path.join(aqui, 'contado.json'),
    JSON.stringify({ versao: String(caixa.window.MAPA.no_ar.versao), numeros: contado }, null, 2) + '\n',
  );
sai(mal ? `${mal === 1 ? 'Um número' : mal + ' números'} por acertar no dados.js.` : 'Tudo certo: os números da página são os do jogo.');
process.exit(mal ? 1 : 0);
