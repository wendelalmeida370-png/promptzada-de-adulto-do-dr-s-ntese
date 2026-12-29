// dezoito-inv: a regra dos dezoito (D-2140 a D-2142) — carregado depois do qa/qa.js (QA.more) e juntado nele (qa/junta-inv.js). Lê; nenhuma
// pergunta muda o mundo. Quem ainda não tem dezoito anos (G.Vg.grown, a única conta):
//   · não é cativo nem está em cela; não é condenado, preso, levado, chamado à noite de uma ordem nem levado amarrado;
//   · não está em guerra, em tropa, em bando, em chamada às armas, em luta com gente (nem no convés de uma abordagem), em motim, em levante
//     nem em conjura; não é de ordem secreta; e não segue a bordo de um navio de guerra de quem tomou o seu;
//   · não tem bebida das mesas nas mãos nem no corpo, não está à mesa da taverna nem num jogo dela — o corpo do deus senta-se e come;
//   · e nenhuma mão de gente o matou, nenhuma dose lhe foi dada (o que o motor conta: G.Vg.dezoito).
// Tudo S1. O que um save de antes da regra traz, o passo do mundo desfaz logo que o mundo anda (a ordem secreta, no dia dela): conta-se do
// primeiro passo do mundo aberto (G.Vg.dezoito.desde), e por isso uma olhada só basta.
(function () {
  if (!window.QA || !QA.more) return;
  const PENA = { condemned: 'condenado', jail: 'preso à espera', cela: 'numa cela', levado: 'levado preso', escorted: 'levado cativo', escape: 'a fugir do cativeiro', lured: 'chamado por uma ordem', captive: 'cativo' };
  const ARMAS = { muster: 'chamado às armas', praia: 'num desembarque', reembarque: 'num desembarque' };
  const LEVANTE = { riot: 'num motim', riotguard: 'na guarda contra um motim', furto: 'a furtar' };
  const VIVA = { plan: 1, rsv: 1, on: 1, wait: 1 };
  const BEBIDA = { vinho: 1, mel: 1, cerveja: 1, pulque: 1 };
  const FOLGA = 10, FOLGA_ORDEM = 120, FOLGA_COPO = 500; // (segundos do mundo aberto: o passo mais lento dos que soltam, o dos cativos, cada 5 s; o dia de uma ordem; e o corpo a limpar-se)
  const regra = function (add, s) {
    const Vg = G.Vg; if (!Vg || !Vg.grown) return; const dz = Vg.dezoito || { desde: -1e9 };
    if (!Vg.dezoito) add('dezoito', 1, 'o motor não guarda a regra dos dezoito (G.Vg.dezoito)');
    if (dz.mortes) add('dezoito', 1, `${dz.mortes} mortos por mão de gente antes dos 18 anos`);
    if (dz.goles) add('dezoito', 1, `${dz.goles} doses de bebida chegaram a quem não tem 18 anos`);
    const vivido = dz.desde >= 0 ? s.clock - dz.desde : 0; const corpo = s.avatar ? s.avatar.id : 0;
    const mesas = new Map(), dias = new Set(); for (const op of s.acts || []) if (op.def === 'taverna' && VIVA[op.st] && op.data) { dias.add(op.id); for (const id in op.data.mesa || {}) mesas.set(+id, op); }
    const navios = new Map(); for (const n of s.ships || []) navios.set(n.id, n);
    const ordens = new Map(); if (s.secrets && Array.isArray(s.secrets.socs)) for (const q of s.secrets.socs) if (!q.gone) for (const m of q.members || []) ordens.set(m.id, q);
    for (const v of s.villagers.values()) {
      if (Vg.grown(v)) continue;
      const nm = `${v.name} #${v.id}, ${Math.floor(v.age)} anos,`; const t = v.task;
      if (vivido >= FOLGA) {
        if (v.captive) add('dezoito', 1, `${nm} em cativeiro`, v.id);
        if (v.jail) add('dezoito', 1, `${nm} na cadeia`, v.id);
        if (t && PENA[t.type]) add('dezoito', 1, `${nm} ${PENA[t.type]}`, v.id);
        if (t && (t.type === 'band' || t.type === 'escort') && !v.aboard) add('dezoito', 1, `${nm} num bando de guerra`, v.id);
        if (t && (ARMAS[t.type] || (t.type === 'embark' && t.army)) && !v.aboard) add('dezoito', 1, `${nm} ${ARMAS[t.type] || 'a embarcar para a guerra'}`, v.id);
        if (v.aboard) {
          const n = navios.get(v.aboard); if (n && n.grapple && v.act === 'fight') add('dezoito', 1, `${nm} a lutar no convés do navio #${n.id}`, v.id);
          if (n && n.fleet && v.guestOf && v.guestOf.fac === n.fac) add('dezoito', 1, `${nm} levado num navio de guerra de quem tomou o seu (#${n.id})`, v.id);
        }
        if (v.unit && !v.aboard) add('dezoito', 1, `${nm} numa tropa`, v.id);
        if (mesas.has(v.id) && v.id !== corpo) add('dezoito', 1, `${nm} à mesa da taverna #${mesas.get(v.id).at}`, v.id);
      }
      if (vivido >= FOLGA_ORDEM && (v.secret || ordens.has(v.id))) add('dezoito', 1, `${nm} numa ordem secreta`, v.id);
      if (t && LEVANTE[t.type]) add('dezoito', 1, `${nm} ${LEVANTE[t.type]}`, v.id);
      if (v.rebel || v.coup) add('dezoito', 1, `${nm} num levante`, v.id);
      if (t && t.type === 'combat' && s.villagers.has(t.id) && vivido > 1) add('dezoito', 1, `${nm} em luta com gente`, v.id);
      if (vivido >= FOLGA_COPO && v.ebrio > 0) add('dezoito', 1, `${nm} com bebida no corpo`, v.id);
      if (vivido >= FOLGA && v.carry && v.carry.n > 1e-6 && BEBIDA[v.carry.k] && dias.has(v.carry.op) && !(t && t.type === 'atender')) add('dezoito', 1, `${nm} com ${v.carry.k} da taverna nas mãos`, v.id);
      const jogo = (G.JogoDados && G.JogoDados.joga && G.JogoDados.joga(v)) || (G.Cartas && G.Cartas.vivoDe && G.Cartas.vivoDe(v)); if (jogo && vivido >= FOLGA) add('dezoito', 1, `${nm} num jogo da taverna`, v.id);
    }
  };
  QA.more.push(regra); QA.dezoito = regra;
})();
