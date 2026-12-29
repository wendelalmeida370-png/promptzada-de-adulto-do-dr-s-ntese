// confere.js — confere o mapa antes de publicar: os fatos contra os planos, as imagens, as palavras, o peso.
//   node confere.js [PASTA_DOS_PLANOS]        sem dizer nada: a pasta acima desta (planos/)
// Cada falha é uma linha. Sai com 1 se houver alguma, com 0 se estiver tudo certo.
'use strict';
const fs = require('fs'),
  path = require('path'),
  vm = require('vm'),
  crypto = require('crypto'),
  { spawnSync } = require('child_process');
const aqui = __dirname,
  planos = path.resolve(process.argv[2] || path.join(aqui, '..'));

const ESTADOS = ['pronto', 'sai', 'agora', 'seguir', 'desenhado', 'plano'];
const IMAGENS = ['foto', 'ensaio', 'desenho', 'pintura'];
const CARGAS = ['torrao', 'folha', 'semente', 'moeda', 'ladrilho', 'tijolo', 'chave', 'lamparina', 'barro', 'pano', 'corda', 'feno'];
const DE_CASA = ['confere.js', 'conta.js', 'contado.json', 'LEIA.md', 'miniaturas.py']; // as ferramentas: não vão para a página publicada
const PESO_IMAGEM = 130 * 1024,
  PESO_TOTAL = 4.5e6;

const falhas = [],
  avisos = []; // (o que uma máquina só suspeita: mostra-se, e quem publica decide)
const falha = t => falhas.push(t);
const le = f => fs.readFileSync(f, 'utf8');
const ha = f => fs.existsSync(path.join(aqui, f));
const kb = n => Math.round(n / 1024) + ' KB';
const mb = n => (n / 1e6).toFixed(2).replace('.', ',') + ' MB';
// (uma explicação entre parênteses no fim, «Auriga (piloto de biga)», não faz parte do nome)
const certo = s =>
  String(s)
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .replace(/ \([^)]*\)\s*$/, '')
    .trim();
// uma conferência que tropeça é uma falha com nome, nunca um silêncio
const confere = (o_que, f) => {
  try {
    f();
  } catch (e) {
    falha(`não consegui conferir ${o_que}: ${e.message.split('\n')[0]}`);
  }
};

// ---------------------------------------------------------------- abrir os fatos
let M = null;
try {
  const caixa = { window: {} };
  vm.runInNewContext(le(path.join(aqui, 'dados.js')), caixa);
  M = caixa.window.MAPA;
  if (!M) throw new Error('não há window.MAPA');
} catch (e) {
  console.log(`o dados.js não abre: ${e.message.split('\n')[0]}`);
  process.exit(1);
}
for (const k of ['atos', 'mudou', 'maos', 'historia', 'numeros', 'abrir', 'so_voce', 'leis'])
  if (!Array.isArray(M[k])) {
    falha(`falta a lista «${k}» no dados.js`);
    M[k] = [];
  }
for (const k of ['no_ar', 'proxima', 'horizonte', 'oficios'])
  if (!M[k]) {
    falha(`falta «${k}» no dados.js`);
    M[k] = {};
  }
for (const [dono, k] of [
  [M.proxima, 'traz'],
  [M.oficios, 'familias'],
  [M.oficios, 'condicoes'],
])
  if (!Array.isArray(dono[k])) {
    falha(`falta a lista «${k}» no dados.js`);
    dono[k] = [];
  }
const etapas = M.atos.flatMap(a => (a.etapas || []).map(s => Object.assign({ ato: a }, s)));
// as partes, com a etapa e o grupo de cada uma
const partes = [],
  grupos = [];
for (const s of etapas)
  for (const p of s.partes || [])
    if (p.itens) {
      grupos.push({ s, g: p });
      p.itens.forEach(q => partes.push({ s, g: p, p: q }));
    } else partes.push({ s, p });
const dela = s => partes.filter(q => q.s === s).map(q => q.p);
const toda = (s, e) => (s.partes ? dela(s).length && dela(s).every(p => p.e === e) : s.e === e);

// ---------------------------------------------------------------- os atos, as etapas e os estados
confere('os atos e as etapas', () => {
  const ROMANOS = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII'];
  M.atos.forEach((a, i) => {
    if (a.n !== ROMANOS[i]) falha(`o ${i + 1}.º ato está com o número «${a.n}», e devia ser ${ROMANOS[i]}`);
    const n = (a.etapas || []).length;
    if (n < 1 || n > 12) falha(`o ato ${a.n} tem ${n} etapas; o mapa aceita de 1 a 12`);
  });
  const vistos = new Set();
  for (const { id } of [...M.atos, ...etapas]) {
    if (!/^[a-z][a-z0-9-]*$/.test(id || '')) falha(`o id «${id}» não serve: só letras sem acento, números e traço`);
    if (vistos.has(id)) falha(`há dois com o mesmo id: «${id}»`);
    vistos.add(id);
  }
  for (const s of etapas) {
    if (s.partes && s.e) falha(`a etapa «${s.nome}» tem partes e também um estado; vale o das partes: tire o «e»`);
    if (!s.partes && !ESTADOS.includes(s.e)) falha(`a etapa «${s.nome}» está com o estado «${s.e}», que não existe`);
    if (s.partes && !dela(s).length) falha(`a etapa «${s.nome}» está com a lista de partes vazia`);
  }
  for (const { s, p } of partes) if (!ESTADOS.includes(p.e)) falha(`a parte «${p.n}», de «${s.nome}», está com o estado «${p.e}», que não existe`);
});

// ---------------------------------------------------------------- as chaves: uma letra a mais numa chave some da página em silêncio
confere('as chaves', () => {
  const CHAVES = {
    'um ato': ['id n nome lema porque quando etapas', 'n nome', M.atos],
    'uma etapa': ['id patch nome e quando frase traz arte livro seu_sim partes', 'nome', etapas.map(({ ato, ...s }) => s)],
    'um grupo de partes': ['n arte livro seu_sim itens', 'n', grupos.map(q => q.g)],
    'uma parte': ['n e d', 'n e', partes.map(q => q.p)],
    'uma mão': ['n leva d etapa', 'n d etapa', M.maos],
    'uma linha da história': ['q n d', 'q n d', M.historia],
    'um número': ['v n vem', 'v n', M.numeros],
    'uma linha de «abrir»': ['n d link arte', 'n d link', M.abrir],
    'uma linha de «so_voce»': ['n d toque link', 'n d', M.so_voce],
    'uma lei': ['n d', 'n d', M.leis],
    'uma linha de «mudou»': ['quando itens', 'quando', M.mudou],
    'uma novidade de «mudou»': ['e t etapa leva antes', 'e t etapa', M.mudou.flatMap(m => m.itens || [])],
    'uma linha da próxima versão': ['n e arte d parte', 'n e', M.proxima.traz],
    'uma família de ofícios': ['n lista', 'n', M.oficios.familias],
    'uma imagem': ['t f a foco', 't a', [...etapas, ...grupos.map(q => q.g), ...M.proxima.traz, ...M.abrir].map(q => q.arte).filter(Boolean)],
  };
  for (const [quem, [pode, precisa, lista]] of Object.entries(CHAVES))
    for (const o of lista) {
      const nome = o.nome || o.n || o.t || o.quando || o.id || '';
      for (const k of Object.keys(o)) if (!pode.split(' ').includes(k)) falha(`${quem} («${nome}») tem a chave «${k}», que a página não lê`);
      for (const k of precisa.split(' ')) if (o[k] == null || o[k] === '') falha(`${quem} («${nome}») está sem «${k}»`);
    }
  // dois nomes iguais: alguém escreveu duas vezes a mesma coisa
  const repete = (lista, onde) => {
    const vistos = new Set();
    for (const n of lista.map(certo)) {
      if (vistos.has(n)) falha(`«${n}» aparece duas vezes em ${onde}`);
      vistos.add(n);
    }
  };
  repete(
    M.maos.map(m => m.n),
    'maos',
  );
  repete(
    M.historia.map(h => h.n),
    'historia',
  );
  for (const s of etapas)
    repete(
      dela(s).map(p => p.n),
      `«${s.nome}»`,
    );
});

// ---------------------------------------------------------------- o roteiro: cada linha da tabela tem o seu lugar, na mesma ordem
// { nome, cod, o_que, planos }: uma linha da tabela «A ordem de fazer»
const LINHAS = [];
confere('o roteiro', () => {
  const f = path.join(planos, 'roteiro.md');
  if (!fs.existsSync(f)) return falha(`não achei o roteiro em ${f} (diga a pasta dos planos: node confere.js /caminho/planos)`);
  const t = le(f),
    a = t.search(/^## .*A ordem de fazer/m);
  if (a < 0) return falha('o roteiro.md já não tem a parte «A ordem de fazer»');
  const resto = t.slice(a + 3),
    fim = resto.search(/^## /m),
    linhas = (fim < 0 ? resto : resto.slice(0, fim)).split('\n').filter(l => /^\| *\*\*/.test(l));
  if (!linhas.length) return falha('a tabela «A ordem de fazer» do roteiro.md está vazia');
  const codigos = [];
  for (const l of linhas) {
    const nome = /\*\*(.+?)\*\*/.exec(l)[1],
      [cod, ...tit] = nome.split(' — '),
      colunas = l.replace(/\|\s*$/, '').split(/ \| /);
    // (o que «já veio» noutro patch não é desta linha)
    LINHAS.push({
      nome,
      cod: tit.length ? cod : '',
      o_que: certo((colunas[1] || '').replace(/\([^()]*já veio[^()]*\)/g, '')),
      planos: colunas[colunas.length - 1],
    });
    if (tit.length) {
      codigos.push(cod);
      if (!etapas.some(s => String(s.patch) === cod)) falha(`o roteiro tem «${nome}», e nenhuma etapa da página diz patch: '${cod}'`);
    } else {
      const q = certo(nome),
        nomes = [...etapas.map(s => s.nome), ...partes.map(q => q.p.n), ...grupos.map(q => q.g.n)];
      if (!nomes.some(n => certo(n).includes(q))) falha(`o roteiro tem «${nome}», e nada na página se chama assim`);
    }
  }
  for (const s of etapas) {
    if (s.patch != null && !codigos.includes(String(s.patch)))
      falha(`a etapa «${s.nome}» diz patch: '${s.patch}', que não está na tabela do roteiro`);
    if (s.patch == null && !toda(s, 'pronto')) falha(`a etapa «${s.nome}» ainda não está pronta e não diz a que linha do roteiro pertence (patch)`);
  }
  const ordem = etapas.map(s => codigos.indexOf(String(s.patch))).filter(i => i >= 0);
  const fora = ordem.findIndex((n, i) => i && n < ordem[i - 1]);
  if (fora > 0) falha(`a ordem das etapas não é a do roteiro: «${codigos[ordem[fora]]}» vem na página depois de «${codigos[ordem[fora - 1]]}»`);
  // o livro ilustrado de cada etapa: está em planos/pdf quando os planos da linha dela têm o seu
  const pdf = n => fs.existsSync(path.join(planos, 'pdf', n + '.pdf'));
  if (fs.existsSync(path.join(planos, 'pdf')))
    for (const l of LINHAS) {
      const s = etapas.find(s => l.cod && String(s.patch) === l.cod);
      if (!s || toda(s, 'pronto') || grupos.some(q => q.s.id === s.id)) continue;
      const tem = [...l.planos.matchAll(/\]\(([\w-]+)\.md\)/g)].some(m => m[1] !== 'oficios' && pdf(m[1]));
      if (tem && s.livro !== 'entregue') falha(`o livro de «${s.nome}» está em planos/pdf, e a página não diz que ele foi entregue`);
      if (!tem && s.livro) falha(`a página diz que o livro de «${s.nome}» foi entregue, e em planos/pdf não há nenhum`);
    }
});

// ---------------------------------------------------------------- os atos do mapa: a etapa fica no ato em que o dono a aprovou
confere('em que ato está cada etapa', () => {
  // só os planos de fora do mapa sabem a ordem; o ato, esse, é do próprio mapa: a etapa que abre cada um está escrita aqui, e só se muda de propósito
  const ABRE = { II: 'predios', III: 'calendario', IV: 'pesca', V: 'terra', VI: 'arena', VII: 'comercio', VIII: 'mundogrande' };
  for (const a of M.atos)
    if (ABRE[a.n] && a.etapas[0] && a.etapas[0].id !== ABRE[a.n]) falha(`o ato ${a.n} começa em «${a.etapas[0].nome}»; devia ser em «${ABRE[a.n]}»`);
});

// ---------------------------------------------------------------- o que mudou: é a primeira coisa que o dono lê quando volta
confere('o que mudou', () => {
  const L = M.mudou;
  if (!L.length) return falha('a lista «mudou» está vazia: ponha nela o que esta atualização traz');
  if (L.length > 10) falha(`a lista «mudou» tem ${L.length} entradas; guardam-se as últimas dez`);
  L.forEach((m, i) => {
    const q = Date.parse(m.quando),
      quem = `a entrada de ${m.quando} em «mudou»`;
    if (!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/.test(m.quando) || isNaN(q)) return falha(`${quem} não diz a hora assim: 2026-12-29T04:29:00Z`);
    if (q > Date.now() + 5 * 60e3) falha(`${quem} está no futuro (hora UTC)`);
    if (q > Date.parse(M.atualizado)) falha(`${quem} é depois de «atualizado» (${M.atualizado}): acerte a hora da página`);
    if (i && !(q < Date.parse(L[i - 1].quando))) falha(`${quem} está fora de ordem: a mais nova fica em cima, e não há duas com a mesma hora`);
    if (!Array.isArray(m.itens) || !m.itens.length) return falha(`${quem} não diz nada`);
    for (const x of m.itens) {
      const s = etapas.find(q => q.id === x.etapa);
      if (!['pronto', 'comecou', 'novo'].includes(x.e)) falha(`«${x.t}», em «mudou», está com «${x.e}»; ali cabe pronto, comecou ou novo`);
      if (!s && x.etapa !== 'entrada') falha(`«${x.t}», em «mudou», aponta para a etapa «${x.etapa}», que não existe`);
      if ([...String(x.t)].length > 120) falha(`«${x.t}», em «mudou», tem ${[...x.t].length} letras; o máximo é 120`);
      if (x.leva && !CARGAS.includes(x.leva)) falha(`em «mudou», a formiga leva «${x.leva}», que não está desenhado (há: ${CARGAS.join(', ')})`);
      if (x.antes && !ha(`fotos/${x.antes}.webp`)) falha(`falta a imagem fotos/${x.antes}.webp, a que «${x.t}» tinha antes`);
      if (x.antes && s && !toda(s, 'pronto')) falha(`«${x.t}», em «mudou», guarda a imagem de antes, e «${s.nome}» ainda não está toda pronta`);
    }
  });
  const atraso = Date.parse(M.atualizado) - Date.parse(L[0].quando);
  if (atraso > 864e5) falha(`a página foi atualizada em ${M.atualizado} e a entrada mais nova de «mudou» é de ${L[0].quando}: diga o que mudou`);
});

// ---------------------------------------------------------------- os ofícios e as condições
confere('os ofícios', () => {
  const f = path.join(planos, 'oficios.md');
  if (!fs.existsSync(f)) return falha(`não achei o livro dos ofícios em ${f}`);
  const t = le(f),
    sec = t.split(/\n(?=## )/).find(s => /^## .*Todos os ofícios/.test(s)) || t,
    livro = [];
  let condicoes = null;
  for (const p of sec.split(/\n\s*\n/)) {
    const m = /^\*\*([^*()]+?) \((\d+)\):?\*\*/.exec(p);
    if (!m) continue;
    // tira os parênteses (o que cada um inclui) e fica com os nomes; ★ = já tem o livro
    let c = p.slice(m[0].length).replace(/\[([^\]]+)\]\([^)]*\)/g, (x, n) => (n[0] === '`' ? '' : `**${n}**`));
    for (let q = ''; q !== c; ) c = (q = c).replace(/\([^()]*\)/g, '');
    if (certo(m[1]) === 'as condições') {
      condicoes = c.replace(/[★*:]/g, '').split('·').map(certo).filter(Boolean);
      if (condicoes.length !== +m[2]) falha(`o oficios.md diz ${m[2]} condições e lista ${condicoes.length}`);
      continue;
    }
    const lista = [];
    for (const q of c.matchAll(/(★\s*)?\*\*([^*]+)\*\*(\s*:)?/g)) if (!q[3]) lista.push([certo(q[2]), !!q[1]]);
    if (lista.length !== +m[2]) falha(`o oficios.md diz ${m[2]} em «${m[1]}» e lista ${lista.length}`);
    livro.push({ n: m[1], lista });
  }
  if (!livro.length) return falha('não achei as famílias dos ofícios no oficios.md');
  const mesmo = (pagina, plano) => certo(pagina) === plano || plano.startsWith(certo(pagina) + ' e ');
  const F = M.oficios.familias;
  for (const l of livro) {
    const a = F.find(q => certo(q.n) === certo(l.n));
    if (!a) {
      falha(`falta na página a família de ofícios «${l.n}»`);
      continue;
    }
    for (const [n, tem] of l.lista) {
      const o = a.lista.find(q => mesmo(q[0], n));
      if (!o) falha(`falta na página o ofício «${n}», de «${l.n}»`);
      else if (!!o[1] !== tem)
        falha(
          tem
            ? `o ofício «${o[0]}» já tem o livro escrito, e a página não o marca`
            : `a página diz que o livro de «${o[0]}» está escrito, e o oficios.md não`,
        );
    }
    for (const [n] of a.lista) if (!l.lista.some(q => mesmo(n, q[0]))) falha(`o ofício «${n}», de «${a.n}», não está no oficios.md`);
  }
  for (const a of F) {
    if (!livro.some(l => certo(l.n) === certo(a.n))) falha(`a família «${a.n}» não está no oficios.md`);
  }
  // cada ofício no seu lugar: se uma linha do roteiro o nomeia, a etapa dele é a dessa linha
  const nomeia = (l, n) =>
    new RegExp(`(?<![\\p{L}])${n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![\\p{L}]| de alto| de tesouros)`, 'u').test(l.o_que);
  for (const a of F)
    for (const [n, , id] of a.lista) {
      const s = etapas.find(q => q.id === id),
        nomeado = LINHAS.filter(l => l.cod && nomeia(l, certo(n))),
        doLivro = new RegExp(`\\[${certo(n)}\\]\\((oficio-[\\w-]+\\.md)\\)`).exec(sec),
        // (se a tabela não o nomeia, vale a linha que aponta para o livro dele: a do pescador diz «a Pesca»)
        dizem = nomeado.length || !doLivro ? nomeado : LINHAS.filter(l => l.cod && l.planos.includes(doLivro[1]));
      if (id && !s) falha(`o ofício «${n}» entra na etapa «${id}», que não existe`);
      else if (s && dizem.length && !dizem.some(l => l.cod === String(s.patch)))
        falha(`o ofício «${n}» está em «${s.nome}», e o roteiro põe-no em «${dizem.map(l => l.nome).join('» ou «')}»`);
      else if (!s && dizem.length) falha(`o ofício «${n}» está sem etapa, e o roteiro diz «${dizem[0].nome}»`);
    }
  // e o mesmo para as partes: um ofício nomeado numa parte está na etapa que o roteiro diz
  const nomes = F.flatMap(a => a.lista.map(o => certo(o[0])));
  for (const { s, p } of partes)
    for (const n of nomes) {
      const dizem = LINHAS.filter(l => l.cod && nomeia(l, n));
      if (dizem.length && nomeia({ o_que: certo(p.n) }, n) && !dizem.some(l => l.cod === String(s.patch)))
        falha(`a parte «${p.n}», de «${s.nome}», fala do ofício «${n}», que o roteiro põe em «${dizem.map(l => l.nome).join('» ou «')}»`);
    }
  const conta = /\*\*(\d+) ofícios e (\d+) condições\*\*/.exec(sec),
    total = F.reduce((s, a) => s + a.lista.length, 0);
  if (conta && +conta[1] !== total) falha(`o oficios.md fala em ${conta[1]} ofícios, e a página tem ${total}`);
  if (!condicoes) return falha('não achei as condições no oficios.md');
  for (const n of condicoes) if (!M.oficios.condicoes.some(q => certo(q) === n)) falha(`falta na página a condição «${n}»`);
  for (const n of M.oficios.condicoes) if (!condicoes.includes(certo(n))) falha(`a condição «${n}» não está no oficios.md`);
});

// ---------------------------------------------------------------- as imagens
confere('as imagens', () => {
  const usa = new Map();
  const quer = (arte, id, quem) => {
    if (!arte) return falha(`${quem} está sem imagem (arte)`);
    const n = arte.f || id;
    usa.set(n, quem);
    if (!ha(`fotos/${n}.webp`)) falha(`falta a imagem fotos/${n}.webp, de ${quem}`);
    if (!IMAGENS.includes(arte.t)) falha(`a imagem de ${quem} está com o tipo «${arte.t}», que não existe`);
    if (!arte.a) falha(`a imagem de ${quem} está sem a descrição (a), que o leitor de tela lê`);
    if (arte.foco && (!/^\d{1,3}% \d{1,3}%$/.test(arte.foco) || arte.foco.split(' ').some(q => parseFloat(q) > 100)))
      falha(`o foco da imagem de ${quem} escreve-se assim, de 0 a 100: '50% 40%'`);
  };
  for (const s of etapas) {
    quer(s.arte, s.id, `«${s.nome}»`);
    if (s.arte && s.arte.t === 'foto' && s.partes && !dela(s).some(p => p.e === 'pronto'))
      falha(`«${s.nome}» mostra uma «fotografia do jogo», e nenhuma parte dela está pronta (arte.t: 'foto')`);
    if (s.arte && s.arte.t !== 'foto' && toda(s, 'pronto'))
      falha(`«${s.nome}» está pronta e ainda não mostra uma fotografia (arte.t: '${s.arte.t}')`);
  }
  const doMapa = new Set(usa.keys());
  for (const { g } of grupos) if (g.arte) quer(g.arte, null, `«${g.n}»`);
  for (const p of M.proxima.traz) if (p.arte) quer(p.arte, null, `«${p.n}», na próxima versão`);
  for (const p of M.abrir) if (p.arte) quer(p.arte, null, `«${p.n}», em «abrir»`);
  for (const x of M.mudou.flatMap(m => m.itens || [])) if (x.antes) usa.set(x.antes, 'mudou');
  quer(M.horizonte.arte, null, `«${M.horizonte.nome}»`);
  if (M.horizonte.arte) doMapa.add(M.horizonte.arte.f);
  const lista = d => (ha(d) ? fs.readdirSync(path.join(aqui, d)).filter(f => /\.\w+$/.test(f)) : []);
  // um WebP de verdade começa por RIFF…WEBP (outro formato com o nome trocado abre num aparelho e falta noutro)
  const inteira = f => {
    const b = fs.readFileSync(path.join(aqui, f));
    if (b.length < 1024) falha(`${f} está vazia ou partida (${b.length} bytes)`);
    else if (b.toString('latin1', 0, 4) !== 'RIFF' || b.toString('latin1', 8, 12) !== 'WEBP')
      falha(`${f} tem o nome de .webp e não é uma imagem WebP`);
    else if (b.readUInt32LE(4) + 8 > b.length) falha(`${f} está cortada a meio`);
  };
  for (const d of ['fotos', 'fotos/p', 'arte']) for (const f of lista(d)) if (/\.webp$/.test(f)) inteira(`${d}/${f}`);
  for (const f of lista('fotos')) {
    const tam = fs.statSync(path.join(aqui, 'fotos', f)).size;
    if (!/\.webp$/.test(f)) falha(`fotos/${f} não é .webp`);
    else if (!usa.has(f.slice(0, -5))) falha(`fotos/${f} sobra: nada na página a usa`);
    if (tam > PESO_IMAGEM) falha(`fotos/${f} pesa ${kb(tam)}; o máximo é ${kb(PESO_IMAGEM)}`);
  }
  // as pequenas, do mapa: feitas das grandes de agora
  const indice = ha('fotos/p/indice.json') ? JSON.parse(le(path.join(aqui, 'fotos/p/indice.json'))) : {};
  for (const n of doMapa) {
    if (!ha(`fotos/${n}.webp`)) continue;
    const h = crypto
      .createHash('sha1')
      .update(fs.readFileSync(path.join(aqui, `fotos/${n}.webp`)))
      .digest('hex')
      .slice(0, 12);
    if (!ha(`fotos/p/${n}.webp`) || indice[n] !== h) falha(`a imagem pequena de «${n}» não é a de agora: rode python3 miniaturas.py`);
  }
  for (const f of lista('fotos/p')) if (/\.webp$/.test(f) && !doMapa.has(f.slice(0, -5))) falha(`fotos/p/${f} sobra: rode python3 miniaturas.py`);
});

// ---------------------------------------------------------------- as mãos e a próxima versão
confere('as mãos que trabalham', () => {
  if (M.maos.length > 16) falha(`há ${M.maos.length} mãos; o mapa aceita até 16`);
  for (const m of M.maos) {
    const s = etapas.find(q => q.id === m.etapa);
    if (m.leva && !CARGAS.includes(m.leva)) falha(`a formiga de «${m.n}» leva «${m.leva}», que não está desenhado (há: ${CARGAS.join(', ')})`);
    if (m.etapa === 'entrada') continue;
    if (!s) falha(`a mão «${m.n}» aponta para a etapa «${m.etapa}», que não existe`);
    else if (toda(s, 'pronto')) falha(`a mão «${m.n}» trabalha em «${s.nome}», que já está toda pronta`);
    else if (s.partes ? !dela(s).some(p => p.e === 'agora') : s.e !== 'agora')
      falha(`a mão «${m.n}» trabalha em «${s.nome}», e lá nada está como «agora»`);
    const p = s && dela(s).find(p => certo(p.n) === certo(m.n));
    if (p && p.e !== 'agora') falha(`a mão «${m.n}» trabalha numa parte que a página dá como «${p.e}»`);
  }
  for (const s of etapas)
    if ((s.partes ? dela(s).some(p => p.e === 'agora') : s.e === 'agora') && !M.maos.some(m => m.etapa === s.id))
      falha(`«${s.nome}» tem coisa como «agora», e nenhuma mão está lá`);
});
confere('a próxima versão', () => {
  const numero = v =>
      String(v || '')
        .split('.')
        .map(Number),
    maior = (a, b) => {
      for (let i = 0; i < Math.max(a.length, b.length); i++) if ((a[i] || 0) !== (b[i] || 0)) return (a[i] || 0) > (b[i] || 0);
      return false;
    };
  if (!maior(numero(M.proxima.versao), numero(M.no_ar.versao)))
    falha(`a próxima versão (${M.proxima.versao}) não vem depois da que está no ar (${M.no_ar.versao})`);
  const anunciadas = new Set();
  for (const p of M.proxima.traz) {
    if (!ESTADOS.includes(p.e) || p.e === 'pronto')
      falha(`«${p.n}», na próxima versão, está com o estado «${p.e}»; ali cabe «sai», «agora» ou «seguir»`);
    // a parte que ela traz: a que tem o mesmo nome, ou a que `parte` diz
    const q = partes.find(q => certo(q.p.n) === certo(p.parte || p.n));
    if (p.parte && !q) falha(`«${p.n}», na próxima versão, traz a parte «${p.parte}», que não existe`);
    if (q) {
      anunciadas.add(q.p);
      if (q.p.e !== p.e) falha(`«${p.n}» está como «${p.e}» na próxima versão e como «${q.p.e}» em «${q.s.nome}»`);
    }
    const mao = M.maos.some(m => certo(m.n) === certo(p.n));
    if (p.e === 'agora' && !mao && !q) falha(`«${p.n}» está como «agora» na próxima versão, e nenhuma mão trabalha nela`);
    if (p.e === 'sai' && mao) falha(`«${p.n}» está como «sai» na próxima versão, e ainda há uma mão trabalhando nela`);
  }
  for (const { s, p } of partes)
    if (p.e === 'sai' && !anunciadas.has(p)) falha(`a parte «${p.n}», de «${s.nome}», está como «sai», e a próxima versão não a traz`);
});

// ---------------------------------------------------------------- as datas e a história
confere('as datas', () => {
  const agora = Date.parse(M.atualizado),
    diz = x => new Date(x).toISOString().slice(0, 16).replace('T', ' ');
  if (isNaN(agora)) return falha(`«atualizado» não é uma data: ${M.atualizado}`);
  if (agora > Date.now() + 5 * 60e3) falha(`«atualizado» está no futuro: ${diz(agora)} (hora UTC)`);
  // os planos mudaram depois da página: talvez haja um fato novo que ela ainda não conta
  const g = spawnSync('git', ['-C', planos, 'log', '-1', '--format=%ct', '--', '.', ':(exclude)roadmap'], { encoding: 'utf8' }),
    planosDe = g.status === 0 && +g.stdout.trim() * 1000;
  if (planosDe > agora + 36e5)
    avisos.push(`os planos mudaram em ${diz(planosDe)} e a página é de ${diz(agora)} (UTC): veja se falta contar alguma coisa`);
  const datas = [['a versão no ar', M.no_ar.quando], ...M.historia.map(h => [`«${h.n}», na história`, h.q])];
  for (const [n, q] of datas) {
    const x = Date.parse(q);
    if (isNaN(x) || !/^\d{4}-\d\d-\d\d(T\d\d:\d\d:\d\dZ)?$/.test(q)) falha(`a data de ${n} não se lê: ${q}`);
    else if (x > agora) falha(`a data de ${n} (${diz(x)}) é depois de «atualizado» (${diz(agora)})`);
  }
  M.historia.forEach((h, i) => {
    if (i && Date.parse(h.q) > Date.parse(M.historia[i - 1].q))
      falha(`a história está fora de ordem: «${h.n}» é mais nova do que «${M.historia[i - 1].n}»`);
  });
  const versoes = M.historia.filter(h => /^Versão \d/.test(h.n)).sort((a, b) => Date.parse(b.q) - Date.parse(a.q)),
    v = versoes[0] && /^Versão ([\d.]+\d|\d)(?:: (.+))?/.exec(versoes[0].n);
  if (!v) return falha('a história não tem nenhuma versão («Versão 32: …»)');
  if (v[1] !== String(M.no_ar.versao)) falha(`no ar está a versão ${M.no_ar.versao}, e a mais nova da história é a ${v[1]}`);
  else {
    if (Date.parse(versoes[0].q) !== Date.parse(M.no_ar.quando)) falha(`a hora da versão ${v[1]} na história não é a de «no_ar»`);
    if (v[2] && certo(v[2]) !== certo(M.no_ar.nome)) falha(`a versão ${v[1]} chama-se «${M.no_ar.nome}» em «no_ar» e «${v[2]}» na história`);
  }
});

// ---------------------------------------------------------------- as palavras
const OFICINA = [
  [/\b[A-Z]{1,2}-?\d{1,4}[a-z]?\b/, 'um código nosso'],
  [/\bv\d{2}\b/, 'um número de versão de dentro de casa'],
  [/\b(?:[Oo]nda|[Ff]rente|[Ff]aixa|[Pp]atch|[Ff]ase|[Ll]ote) (?:[A-Z]|\d+)\b/, 'uma divisão do nosso trabalho'],
  [/\b(?:branch|commits?|merge|push|worktree|workflow|agentes?|subagentes?|prompts?|tokens?|scripts?|wf_\w+)\b/i, 'uma palavra de oficina'],
  [/\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b/, 'um código de versão'],
  [/\b[\w-]+\.(?:js|md|py|json|css|html|webp)\b/i, 'um nome de arquivo'],
  [/(?<!\p{L})a gente(?!\p{L})/iu, '«a gente», que ele lê como «nós» (diga «as pessoas»),'],
];
const CORREIO = /[\w.+-]+@[\w-]+\.\w+/;
// o dono fala português do Brasil; estas são de Portugal
const DE_PORTUGAL =
  /(?<!\p{L})(?:ecrã|telemóvel|telemóveis|equipa|equipas|ficheiros?|rato do|utilizador(?:es)?|autocarro|comboio|facto|factos|planeamento|casa de banho|carregar? no botão|registo|registos|connosco|óptimo|acção|direcção|está a \p{L}+[aei]r|estão a \p{L}+[aei]r|estamos a \p{L}+[aei]r|a ser (?:feit|esculpid|refeit)\p{L}+|[aei]mos-lhe|\p{L}+-se-\p{L}+|\p{L}+ámos)(?!\p{L})/iu;
const FRACAO =
  /(?<!\p{L})(?:metade|um terço|dois terços|um quarto|três quartos|um quinto|quase tudo) d[oae]s? (?:jogo|caminho|mapa|trabalho|etapas|partes)/iu;
const limpa = (t, onde) => {
  const c = CORREIO.exec(t);
  if (c) falha(`há um endereço de e-mail em ${onde}`);
  if (/[<>]/.test(t)) falha(`há um sinal de código («<» ou «>») em ${onde}: «${t.slice(0, 60)}»`);
  if (/\p{Extended_Pictographic}/u.test(t)) falha(`há um emoji em ${onde}: «${t.slice(0, 60)}»`);
  const pt = DE_PORTUGAL.exec(t);
  if (pt) falha(`português de Portugal em ${onde}: «${pt[0]}»`);
  for (const [r, n] of OFICINA) {
    const m = r.exec(t);
    if (m) return falha(`${n} à vista em ${onde}: «${m[0]}»`);
  }
};
confere('as palavras', () => {
  // tudo o que se lê na página (os ids, os endereços e as datas não se leem)
  const SURDAS = new Set(['id', 'patch', 'etapa', 'f', 't', 'e', 'leva', 'link', 'foco', 'versao', 'atualizado', 'parte']);
  const anda = (o, onde) => {
    if (typeof o === 'string') {
      if (/^\d{4}-\d\d-\d\d/.test(o)) return;
      limpa(o, onde);
      if (/\d+ ?%/.test(o) || /\b\d+ (?:de|das|dos) \d+\b/.test(o) || FRACAO.test(o))
        falha(`um número de progresso escrito à mão em ${onde}: «${o.slice(0, 60)}» (a página conta sozinha)`);
    } else if (o && typeof o === 'object')
      for (const [k, v] of Object.entries(o))
        if (!SURDAS.has(k))
          anda(v, Array.isArray(o) ? (v && (v.nome || v.n) ? `«${v.nome || v.n}»` : onde) : typeof v === 'object' ? `${onde}` : onde);
  };
  for (const [k, v] of Object.entries(M)) anda(v, `«${k}»`);
  const cabe = (t, n, quem) => {
    if (typeof t === 'string' && [...t].length > n) falha(`${quem} tem ${[...t].length} letras; o máximo é ${n}`);
  };
  const quer = (t, quem) => {
    if (typeof t !== 'string' || !t.trim()) falha(`falta ${quem}`);
  };
  quer(M.onde, 'a frase «onde»');
  cabe(M.onde, 150, 'a frase «onde»');
  for (const a of M.atos) {
    quer(a.nome, `o nome do ato ${a.n}`);
    quer(a.lema, `o lema do ato ${a.n}`);
    cabe(a.nome, 60, `o nome do ato ${a.n}`);
    cabe(a.lema, 110, `o lema do ato ${a.n}`);
    cabe(a.porque, 240, `o porquê do ato ${a.n}`);
  }
  for (const s of etapas) {
    quer(s.nome, `o nome da etapa «${s.id}»`);
    quer(s.frase, `a frase de «${s.nome}»`);
    cabe(s.nome, 60, `o nome da etapa «${s.nome}»`);
    cabe(s.frase, 170, `a frase de «${s.nome}»`);
  }
  for (const { s, p } of partes) {
    quer(p.n, `o nome de uma parte de «${s.nome}»`);
    cabe(p.n, 80, `o nome da parte «${p.n}»`);
    cabe(p.d, 110, `a nota de «${p.n}», em «${s.nome}»,`);
  }
  for (const m of M.maos) {
    quer(m.d, `dizer o que faz a mão «${m.n}»`);
    cabe(m.n, 60, `o nome da mão «${m.n}»`);
    cabe(m.d, 140, `o que faz a mão «${m.n}»`);
  }
  for (const p of M.proxima.traz) {
    cabe(p.n, 60, `«${p.n}», na próxima versão,`);
    cabe(p.d, 140, `a nota de «${p.n}», na próxima versão,`);
  }
  for (const h of M.historia) cabe(h.d, 170, `a nota de «${h.n}», na história,`);
  for (const p of [...M.abrir, { n: 'no ar', link: M.no_ar.link }])
    if (!/^https:\/\/claude\.ai\/artifact\/[\w-]+$/.test(p.link || '')) falha(`o endereço de «${p.n}» não é de uma página nossa: ${p.link}`);
  // o primeiro de «abrir» é o jogo: o endereço e a versão são os que estão no ar
  const jogo = M.abrir[0] || {};
  for (const v of M.so_voce) {
    if (!v.link !== !v.toque) falha(`«${v.n}», em «so_voce», tem só metade do botão: faltam as palavras ou o endereço`);
    if (v.link && v.link.replace(/(.)#[a-z][a-z0-9-]*$/, '$1') !== M.no_ar.link && !(v.link[0] === '#' && etapas.some(e => '#etapa-' + e.id === v.link)))
      falha(`o botão de «${v.n}» não leva à versão no ar nem a uma etapa: ${v.link}`);
  }
  if (jogo.link !== M.no_ar.link) falha(`«${jogo.n}», o primeiro de «abrir», não leva à versão que está no ar`);
  if (!new RegExp(`(?<!\\d)${M.no_ar.versao}(?!\\d)`).test(jogo.d || ''))
    falha(`«${jogo.n}», em «abrir», não fala da versão ${M.no_ar.versao}: «${jogo.d}»`);
  const outros = M.abrir.map(p => p.link).filter((l, i, t) => t.indexOf(l) !== i);
  if (outros.length) falha(`dois de «abrir» levam ao mesmo endereço: ${outros[0]}`);
});
// os números de «O tamanho do que já existe» vêm do conta.js, que os conta no jogo e deixa aqui o que contou
confere('os números do jogo', () => {
  if (!ha('contado.json')) return avisos.push('os números do jogo não foram contados: rode node conta.js');
  const C = JSON.parse(le(path.join(aqui, 'contado.json')));
  for (const n of M.numeros) {
    if (!(n.n in C.numeros)) {
      falha(`«${n.n}» não está entre os números que o conta.js conta`);
      continue;
    }
    if (C.numeros[n.n] !== n.v) falha(`a página diz ${n.v} ${n.n}, e no jogo contam-se ${C.numeros[n.n]}`);
  }
  if (C.versao !== String(M.no_ar.versao))
    avisos.push(`os números foram contados na versão ${C.versao}, e no ar está a ${M.no_ar.versao}: rode node conta.js`);
});

// ---------------------------------------------------------------- a página: os arquivos e o peso
confere('a página', () => {
  const html = le(path.join(aqui, 'index.html')),
    visto = html
      .replace(/<!--[\s\S]*?-->/g, '')
      .replace(/<(script|style|svg)[\s\S]*?<\/\1>/g, '')
      .replace(/<[^>]+>/g, ' ');
  if (!/^<!DOCTYPE html>/i.test(html)) falha('o index.html não começa por <!DOCTYPE html>');
  if (!/<html[^>]*lang="pt-BR"/.test(html)) falha('o index.html não diz lang="pt-BR"');
  const t = /<title>([^<]*)<\/title>/.exec(html);
  if (!t || !t[1].trim()) falha('o index.html está sem título');
  else if (t[1].trim() !== 'O mapa do jogo') falha(`o título da página é «${t[1].trim()}», e devia ser «O mapa do jogo»`);
  const m = /<meta\s+name="claude:search"\s+content="([^"]*)"/.exec(html);
  if (!m || !m[1].trim()) falha('o index.html está sem a descrição claude:search');
  else {
    if ([...m[1]].length >= 600) falha(`a descrição claude:search tem ${[...m[1]].length} letras; tem de ficar abaixo de 600`);
    limpa(m[1], 'a descrição claude:search');
  }
  limpa(visto, 'o index.html');
  // cada arquivo que a página pede existe
  const pede = new Set();
  for (const q of html.matchAll(/\b(?:src|href)="([^"#]+)"/g)) {
    if (/^data:/.test(q[1])) continue;
    if (/^(https?:)?\/\//.test(q[1])) falha(`o index.html busca fora da página: ${q[1]}`);
    else pede.add(q[1].replace(/^\.\//, '').replace(/[?#].*/, ''));
  }
  const css = [...pede].filter(f => /\.css$/.test(f) && ha(f)),
    js = [...pede].filter(f => /\.js$/.test(f) && ha(f));
  for (const f of css)
    for (const q of le(path.join(aqui, f)).matchAll(/url\(\s*['"]?([^'")]+)/g)) {
      if (/^(data:|#)/.test(q[1])) continue;
      if (/^(https?:)?\/\//.test(q[1])) falha(`o ${f} busca fora da página: ${q[1]}`);
      else pede.add(q[1]);
    }
  for (const f of js) for (const q of le(path.join(aqui, f)).matchAll(/['"`]((?:arte|fotos|fontes)\/[\w./-]+\.\w+)['"`]/g)) pede.add(q[1]);
  for (let k = 1; k <= 8; k++) pede.add(`arte/terra-${k}.webp`).add(`arte/t-${k}.webp`); // (as oito terras, de perto e de longe)
  for (const f of pede) if (!ha(f)) falha(`a página pede ${f}, que não existe`);
  for (const f of ha('arte') ? fs.readdirSync(path.join(aqui, 'arte')) : [])
    if (!pede.has('arte/' + f)) falha(`arte/${f} sobra: nada na página o usa`);
  // um erro de escrita num só arquivo deixa a página vazia
  for (const f of js) {
    const r = spawnSync(process.execPath, ['--check', path.join(aqui, f)], { encoding: 'utf8' });
    if (r.status) falha(`o ${f} tem um erro de escrita: ${(/^\w*Error: .*/m.exec(r.stderr) || [''])[0]}`);
  }
  for (const f of ['dados.js', ...js, ...css, 'index.html']) if (CORREIO.test(le(path.join(aqui, f)))) falha(`há um endereço de e-mail em ${f}`);
});
let peso = 0;
confere('o peso', () => {
  const anda = d => {
    for (const f of fs.readdirSync(path.join(aqui, d), { withFileTypes: true })) {
      const r = d ? d + '/' + f.name : f.name;
      if (f.isDirectory()) anda(r);
      else if (!DE_CASA.includes(r)) peso += fs.statSync(path.join(aqui, r)).size;
    }
  };
  anda('');
  if (peso > PESO_TOTAL) falha(`a página inteira pesa ${mb(peso)}; o máximo é ${mb(PESO_TOTAL)}`);
});

// ---------------------------------------------------------------- o que se diz no fim
for (const a of new Set(avisos)) console.log('· aviso: ' + a);
if (falhas.length) {
  for (const f of [...new Set(falhas)]) console.log('• ' + f);
  console.log(falhas.length === 1 ? '\nUma falha. Não publique ainda.' : `\n${falhas.length} falhas. Não publique ainda.`);
  process.exitCode = 1;
} else {
  const oficios = M.oficios.familias.reduce((s, a) => s + a.lista.length, 0),
    semLugar = M.oficios.familias.flatMap(a => a.lista).filter(o => !o[2]).length;
  console.log(
    `Tudo certo: ${M.atos.length} atos, ${etapas.length} etapas, ${partes.length} partes, ${M.maos.length} mãos, ${oficios} ofícios (${semLugar} ainda sem lugar marcado), ${M.oficios.condicoes.length} condições, ${mb(peso)} ao todo.`,
  );
}
