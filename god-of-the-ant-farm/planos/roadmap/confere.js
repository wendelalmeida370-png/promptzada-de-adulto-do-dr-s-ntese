// confere.js — confere o mapa antes de publicar: os fatos contra os planos, as imagens, as palavras, o peso.
//   node confere.js [PASTA_DOS_PLANOS]        sem dizer nada: a pasta acima desta (planos/)
// Cada falha é uma linha. Sai com 1 se houver alguma, com 0 se estiver tudo certo.
'use strict';
const fs = require('fs'),
  path = require('path'),
  vm = require('vm'),
  crypto = require('crypto');
const aqui = __dirname,
  planos = path.resolve(process.argv[2] || path.join(aqui, '..'));

const ESTADOS = ['pronto', 'sai', 'agora', 'seguir', 'desenhado', 'plano'];
const IMAGENS = ['foto', 'ensaio', 'desenho', 'pintura'];
const CARGAS = ['torrao', 'folha', 'semente', 'moeda', 'ladrilho', 'tijolo', 'chave', 'lamparina', 'barro', 'pano', 'corda', 'feno'];
const DE_CASA = ['confere.js', 'conta.js', 'LEIA.md', 'miniaturas.py']; // as ferramentas: não vão para a página publicada
const PESO_IMAGEM = 130 * 1024,
  PESO_TOTAL = 4.5e6;

const falhas = [];
const falha = t => falhas.push(t);
const le = f => fs.readFileSync(f, 'utf8');
const ha = f => fs.existsSync(path.join(aqui, f));
const kb = n => Math.round(n / 1024) + ' KB';
const mb = n => (n / 1e6).toFixed(2).replace('.', ',') + ' MB';
const certo = s => String(s).toLowerCase().replace(/\s+/g, ' ').trim();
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
for (const k of ['atos', 'maos', 'historia', 'numeros', 'abrir', 'so_voce', 'leis'])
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

// ---------------------------------------------------------------- o roteiro: cada linha da tabela tem o seu lugar, na mesma ordem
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
      [cod, ...tit] = nome.split(' — ');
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
    if (!M.atos.some(q => q.n === a.ato)) falha(`a família «${a.n}» diz ato ${a.ato}, que não existe`);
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
    if (arte.foco && !/^\d{1,3}% \d{1,3}%$/.test(arte.foco)) falha(`o foco da imagem de ${quem} escreve-se assim: '50% 40%'`);
  };
  for (const s of etapas) {
    quer(s.arte, s.id, `«${s.nome}»`);
    if (s.arte && s.arte.t !== 'foto' && toda(s, 'pronto'))
      falha(`«${s.nome}» está pronta e ainda não mostra uma fotografia (arte.t: '${s.arte.t}')`);
  }
  const doMapa = new Set(usa.keys());
  for (const { g } of grupos) if (g.arte) quer(g.arte, null, `«${g.n}»`);
  for (const p of M.proxima.traz) if (p.arte) quer(p.arte, null, `«${p.n}», na próxima versão`);
  for (const p of M.abrir) if (p.arte) quer(p.arte, null, `«${p.n}», em «abrir»`);
  quer(M.horizonte.arte, null, `«${M.horizonte.nome}»`);
  if (M.horizonte.arte) doMapa.add(M.horizonte.arte.f);
  const lista = d => (ha(d) ? fs.readdirSync(path.join(aqui, d)).filter(f => /\.\w+$/.test(f)) : []);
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
];
const CORREIO = /[\w.+-]+@[\w-]+\.\w+/;
const limpa = (t, onde) => {
  const c = CORREIO.exec(t);
  if (c) falha(`há um endereço de e-mail em ${onde}`);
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
      if (/\d+ ?%/.test(o) || /\b\d+ (?:de|das|dos) \d+\b/.test(o))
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
    if (!/^https:\/\/[^\s]+$/.test(p.link || '')) falha(`o endereço de «${p.n}» não abre: ${p.link}`);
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
if (falhas.length) {
  for (const f of [...new Set(falhas)]) console.log('• ' + f);
  console.log(falhas.length === 1 ? '\nUma falha. Não publique ainda.' : `\n${falhas.length} falhas. Não publique ainda.`);
  process.exitCode = 1;
} else {
  const oficios = M.oficios.familias.reduce((s, a) => s + a.lista.length, 0);
  console.log(
    `Tudo certo: ${M.atos.length} atos, ${etapas.length} etapas, ${partes.length} partes, ${M.maos.length} mãos, ${oficios} ofícios, ${M.oficios.condicoes.length} condições, ${mb(peso)} ao todo.`,
  );
}
