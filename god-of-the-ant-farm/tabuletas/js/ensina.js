'use strict';
// ============================================================
//  Quem ensina (T.Ensina): a primeira partida, contra o Velho Taverneiro.
//  Sete rodadas de mãos combinadas; em cada uma, uma coisa só, dita quando
//  aparece e feita pelo dedo de quem joga. Nada aqui muda a regra: só diz
//  que cartas há e qual se joga agora.
//    1 a mais forte leva · 2 o poder muda a conta · 3 a oferenda tem um jeito
//    4 a chama · 5 o destino · 6 o milagre · 7 o dobro
//  comeca() → Promise de 'fez' | 'pulou' · cartas() (as que a lição mostra, para virem antes)
// ============================================================
(function (T) {
  const N = T.Ensina = { passo: '', viva: false };
  // o placar que elas fazem: 1, 2, 4, 6 a 0; o trovão devolve 6 a 6; o milagre, 9 a 6; a Coroa, 13 a 6
  const EU = ['grego.minotauro', 'egipcio.horus', 'classico.gilgamesh', 'nordico.thor', 'grego.hidra', 'grego.medusa', 'asteca.quetzalcoatl', 'grego.perseu', 'egipcio.ra', 'nordico.fenrir',
    'romano.lupa', 'asteca.tonatiuh', 'classico.inanna', 'nordico.odin', 'romano.marte', 'egipcio.isis'];
  const ELE = ['grego.ciclope', 'classico.ereshkigal', 'romano.pretoriano', 'nordico.jotunn', 'romano.jupiter', 'asteca.cipactli', 'classico.humbaba', 'egipcio.sobek', 'egipcio.carro', 'classico.talo',
    'romano.fauno', 'romano.legionario', 'romano.triunfo', 'grego.hoplita', 'egipcio.medjay', 'nordico.einherjar'];
  const CAMINHO = ['anfora', 'cesta', 'touro', 'colar', 'barco', 'lamparina', 'coroa'];
  N.cartas = () => EU.slice(0, 5).flatMap((id, i) => [id, ELE[i]]).concat(EU.slice(5, 12), ELE.slice(5, 7));
  const nome = id => T.CARTAS[id].nome;

  // cada rodada: a que se joga, o que se diz antes, e o que se diz quando ela está escolhida
  const RODADAS = [null,
    { id: 'classico.gilgamesh', pega: 'Toque na mais forte da sua mão: Gilgamesh, força 8.', joga: 'Agora, jogue. Sem medo.' },
    { id: 'egipcio.horus', pega: 'Hórus tem força 6 e um poder. Pegue-o.', joga: 'Golpe 2: a outra perde 2 de força. Jogue.' },
    { id: 'grego.minotauro', antes: ['Leia a oferenda: hoje, toda criatura tem +2.', 'altar'], pega: 'O Minotauro é uma criatura. Feliz coincidência.', joga: 'Força 6, mais 2 do Touro. Jogue.' },
    { id: 'grego.hidra', acesa: 1, antes: ['Toda rodada, uma chama nova no seu braseiro.', 'braseiro'], pega: 'A Hidra tem força 4. Fraquinha? Pegue.', acende: 'Acenda: gasta uma chama e ganha +4.',
      joga: 'Ficou com 8. Jogue antes que esfrie.' },
    { id: 'nordico.thor', pega: 'Ouviu o trovão? Pegue Thor. Quero ver uma coisa.', joga: 'Jogue Thor. Confie em mim.' },
    { id: 'grego.medusa', milagre: 1, antes: ['Seis a seis. Hora do milagre: um só por partida.', 'milagre'], armar: 'Toque no seu milagre.', pega: 'Medusa olha, e a outra perde 2. Pegue.',
      joga: 'O milagre está armado. Jogue.' },
    { livre: 1, antes: ['Última rodada: a Coroa vale 4. Quem levar, ganha.', 'altar'], dobro: 'Está confiante? Puxe o nó: a partida vale o dobro.', pega: 'Agora é com você. As fortes estão aí.',
      joga: 'É esta? Então jogue.' },
  ];
  const FRACAS = f => T.CARTAS[f].f < 7;

  N.comeca = async () => {
    if (N.viva) return 'pulou'; N.viva = true; let pulou = false, larga = [], botao = null; const Me = T.Mesa, M = T._M, eu = N.viva = {}; const vivo = () => N.viva === eu && !pulou;
    // quem já sabe sai com um toque, a qualquer hora: a saída anda pendurada no pergaminho
    botao = document.createElement('button'); botao.className = 'mz-pula'; botao.textContent = 'Já sei jogar'; botao.onclick = ev => { ev.stopPropagation(); if (N.pula) N.pula(); };
    const fala = (txt, alvo, o) => { if (!vivo()) return Promise.resolve(); const p = Me.conselho(txt, Object.assign({ alvo, furo: 1 }, o || {})), e = M.el.mestre.querySelector('.mz-conselho');
      if (e && N.passo !== 'fim') e.appendChild(botao); return p; };
    const aponta = (passo, txt, alvo, gesto) => { if (!vivo()) return; N.passo = passo; T.diz('ensina', passo); fala(txt, alvo, { botao: null, gesto }); };
    // uma frase que fica o tempo de ser lida e se vai; o toque a apressa
    const conta = async (txt, alvo) => { if (!vivo()) return; N.passo = 'conta'; const p = fala(txt, alvo, { botao: null, toque: 1, furo: 0 }); M.dorme(1.1 + txt.length * .042).then(() => Me.calaConselho()); await p; };
    let r = 0, disse = null;                                 // disse: o que se está pedindo agora
    const R = () => RODADAS[r] || {};
    const pede = async () => {
      if (!vivo() || M.fase !== 'escolha') return; const x = R(), sel = M.sel; if (M.olhando) { Me.calaConselho(); disse = null; return; }
      let k; if (x.milagre && !M.armado) k = M.perguntando ? 'arma2' : 'armar'; else if (x.dobro && !N.dobrou) k = M.perguntando ? 'dobro2' : 'dobro';
      else if (!sel || (!x.livre && sel.id !== x.id)) k = 'pega'; else if (x.acesa && !sel.acesa) k = 'acende'; else k = 'joga';
      const ch = k + (sel ? sel.id : ''); if (disse === ch) return; disse = ch;
      if (k === 'arma2' || k === 'dobro2') { Me.calaConselho(); N.passo = k; N.alvo = k === 'arma2' ? '.mz-pergunta .botao.ouro' : '.mz-pergunta .botao'; return; }   // (o pergaminho já diz)
      const alvo = { armar: 'milagre', dobro: 'no', pega: x.livre ? 'mao' : x.id, acende: 'acender', joga: 'jogar' }[k]; N.alvo = alvo;
      aponta(k, x[k], k === 'joga' || k === 'acende' ? ['sel', 'painel'] : alvo, k === 'joga' ? ['sel', 'oferenda'] : k === 'acende' ? ['braseiro', 'sel'] : null);
    };
    const roteiro = {
      semTroca: 1, mudo: 1, semDobrar: 0, opcoes: { montes: [EU, ELE], caminho: CAMINHO.slice(), dono: 0 },
      comeco: async () => { await fala('Bem-vindo! Está vendo o vinho no altar? É a oferenda.', 'oferenda', { botao: 'Bonito' }); await fala('Cada um põe uma tabuleta. A mais forte leva.', 'mao', { botao: 'Vamos' }); },
      outro: () => ELE[r - 1] || null,
      pode: j => {
        const x = R(); if (x.livre) return FRACAS(j.id) ? 'Essa é valente, mas pequena. Uma das fortes!' : true;
        if (x.milagre && !j.milagre) return 'Antes, o milagre: toque nele'; if (j.id !== x.id) return `Nesta, vá de ${nome(x.id)}`; if (x.acesa && !j.acesa) return 'Apagada ela perde: acenda-a'; return true;
      },
      antes: async p => { if (p.e === 'rodada') { r = p.r; disse = null; } if (p.e === 'vira') Me.calaConselho(); },
      vez: async () => {                                     // (a mesa não espera por aqui: o painel já responde enquanto se lê)
        const x = R(); disse = 'antes'; if (x.antes && !x.dito) { x.dito = 1; await fala(x.antes[0], x.antes[1], { botao: 'Certo' }); } disse = null; pede();
      },
      depois: async p => {
        if (!vivo()) return; if (p.e === 'escolheu' && p.lado === 0) { Me.calaConselho(); N.passo = 'mesa'; }
        if (r === 1 && p.e === 'leva') await conta('Oito contra seis: levou o vinho. É só isso, quase.', 'gloria');
        if (r === 2 && p.e === 'forca') await conta('Viu? O 7 dela virou 5. O poder muda a conta.', '.mz-placa:nth-of-type(1)');
        if (r === 5 && p.e === 'destino') await conta('Um destino! Duas que se conhecem. Há sessenta por aí.');
        if (r === 5 && p.e === 'leva') await conta('Seis de uma vez, para mim. Perdão. Eu não resisti.', 'gloriaDele');
        if (r === 7 && p.e === 'aposta') { N.dobrou = 1; disse = null; }
      },
    };
    N.dobrou = 0; RODADAS.forEach(x => { if (x) x.dito = 0; });
    larga.push(T.ouve('mesa.sel', () => T.espera(60).then(pede)), T.ouve('mesa.acende', () => T.espera(60).then(pede)), T.ouve('mesa.olha', () => { Me.calaConselho(); disse = null; }));
    const olho = setInterval(() => { if (vivo() && M.vivo && disse !== 'antes' && !document.hidden) pede(); }, 260); larga.push(() => clearInterval(olho));
    try {
      const pular = new Promise(ok => { N.pula = () => { if (!vivo()) return; pulou = true; T.tenta('ensina.som', () => T.Som.toca('botao')); ok(null); }; });
      const g = T.Guarda.g; if (Me.ajusta) Me.ajusta({ ligeiro: false });
      const jogo = Me.partida({ voce: { povo: 'romano', baralho: EU.slice(), nome: 'Você' }, outro: { povo: 'romano', baralho: ELE.slice(), nome: 'o Velho', rosto: 'velho', jeito: T.Jornada.RIVAIS.velho.jeito },
        semente: 'a primeira mesa',
        casa: null, forca: 1, lugar: 'A primeira partida', destinos: Object.keys(g.destinos || {}), roteiro });
      const res = await Promise.race([jogo, pular]); if (!res || pulou || res.por === 'desiste') { pulou = true; return 'pulou'; }
      if (g) { for (const k of res.conta.destinos || []) if (!g.destinos[k]) g.destinos[k] = 1; }
      N.passo = 'fim'; await Me.conselho('Ganhou de mim! Agora escolha um baralho que seja seu.', { botao: 'Quero o meu' }); return 'fez';
    } finally { for (const f of larga) if (typeof f === 'function') f(); N.viva = false; N.passo = ''; N.pula = null; if (botao) botao.remove(); T.tenta('ensina.sai', () => { Me.calaConselho(); Me.sai(); }); }
  };
})(window.T = window.T || {});
