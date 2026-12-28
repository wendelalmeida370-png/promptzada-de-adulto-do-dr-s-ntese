'use strict';
// ============================================================
//  As tábuas da regra (T.Regra.PODERES, OFERENDAS, DESTINOS, CONJUNTOS, MILAGRES, CASAS, MOLDE): só dados e as frases deles.
//  Quem joga é o regra.js; aqui está o que cada coisa se chama e o que ela diz. Carrega-se antes do regra.js.
//  Duas palavras que nunca trocam: «a outra» é a tabuleta do adversário; «o outro» é quem a jogou.
// ============================================================
(function (T) {
  const R = T.Regra = T.Regra || {};
  const pl = (n, um, muitos) => (n === 1 ? um : muitos.replace('#', n));

  // ------------------------------ os poderes ------------------------------
  // palavra: a da tabuleta · icone: o desenho dela · fam: de que família é · num: 1 se o número aparece ao lado da palavra ·
  // texto(n): o que faz · aceso(n): o mesmo poder somado ao dela, quando a chama o repete · alvo: o que se escolhe junto
  const P = {
    // a força
    forca: { palavra: 'Força', icone: 'punho', fam: 'forca', num: 1, texto: n => `+${n} de força.` },
    golpe: { palavra: 'Golpe', icone: 'martelo', fam: 'fere', num: 1, texto: n => `a outra perde ${n}.`, aceso: n => `a outra perde mais ${n}.` },
    raio: { palavra: 'Raio', icone: 'raio', fam: 'fere', texto: () => 'a outra fica com a metade da força, arredondada para cima.' },
    queda: { palavra: 'Queda', icone: 'abismo', fam: 'fere', num: 1, texto: n => `a força da outra cai para ${n}.` },
    troca: { palavra: 'Trapaça', icone: 'setas', fam: 'vira', texto: () => 'as duas forças trocam de lado.' },
    balanca: { palavra: 'Balança', icone: 'balanca', fam: 'vira', num: 1, texto: n => `as duas forças viram ${n}, e esta vence o empate.` },
    avesso: { palavra: 'Avesso', icone: 'mesa', fam: 'vira', num: 1, texto: n => `a menos rara das duas ganha +${n}.` },
    furia: { palavra: 'Fúria', icone: 'garra', fam: 'forca', num: 1, texto: n => `+${n} se você perdeu a rodada anterior.` },
    virada: { palavra: 'Arrancada', icone: 'roda-solta', fam: 'forca', num: 1, texto: n => `+${n} se você está atrás na glória.` },
    legiao: { palavra: 'Legião', icone: 'escudos', fam: 'forca', num: 1, texto: n => `+${n} por rodada que você já venceu (até +${3 * n}).`, aceso: n => `mais +${n} por rodada que você já venceu.` },
    bando: { palavra: 'Bando', icone: 'lancas', fam: 'forca', num: 1, texto: n => `+${n} se há outro herói na sua mão.` },
    alto: { palavra: 'Grandeza', icone: 'sol', fam: 'forca', num: 1, texto: n => `+${n} se a rodada vale 3 ou mais.` },
    cacada: { palavra: 'Caçada', icone: 'arco', fam: 'forca', num: 1, texto: n => `+${n} por tabuleta no seu submundo (até +${4 * n}).` },
    matador: { palavra: 'Matador', icone: 'espada', fam: 'forca', num: 1, texto: n => `+${n} contra criaturas.` },
    desafia: { palavra: 'Desafio', icone: 'punho-ao-ceu', fam: 'forca', num: 1, texto: n => `+${n} contra deuses.` },
    sacrificio: { palavra: 'Sacrifício', icone: 'fogueira', fam: 'forca', texto: () => 'a mais fraca da sua mão vai ao fogo: esta soma a força dela.' },
    roda: { palavra: 'Roda', icone: 'roda', fam: 'forca', texto: () => 'soma a força da tabuleta de cima do seu monte. Você a vê.' },
    // o que apaga e o que protege
    egide: { palavra: 'Égide', icone: 'egide', fam: 'apaga', texto: () => 'cala o poder da outra, não a chama.' },
    vento: { palavra: 'Vento', icone: 'sopro', fam: 'apaga', texto: () => 'apaga a outra; se já está apagada, o outro perde uma chama.' },
    vinho: { palavra: 'Vinho', icone: 'taca', fam: 'apaga', texto: () => 'na próxima rodada, o outro não pode acender.' },
    noite: { palavra: 'Noite', icone: 'lua', fam: 'apaga', texto: () => 'a outra fica sem poder e sem chama: só a força vale.' },
    usurpa: { palavra: 'Usurpa', icone: 'mao-coroa', fam: 'apaga', texto: () => 'o poder da outra passa a ser desta.' },
    firme: { palavra: 'Firme', icone: 'rocha', fam: 'guarda', texto: () => 'nada tira a força dela.' },
    pesagem: { palavra: 'Pesagem', icone: 'pratos', fam: 'guarda', num: 1, texto: n => `se perder por até ${n}, vence: aqui ganha a mais leve.` },
    juiz: { palavra: 'Justiça', icone: 'cetro', fam: 'guarda', texto: () => 'vence os empates.' },
    muralha: { palavra: 'Muralha', icone: 'muro', fam: 'guarda', num: 1, texto: n => `se perder, o outro leva ${n} a menos.` },
    renasce: { palavra: 'Renasce', icone: 'fenix', fam: 'guarda', num: 1, texto: n => (n ? `se não vencer, volta à mão com +${n}, se couber.` : 'se não vencer, volta à mão, se couber.') },
    // a mão, o monte e o submundo
    compra: { palavra: 'Mensageiro', icone: 'asa', fam: 'mao', num: 1, texto: n => pl(n, 'compre uma tabuleta.', 'compre # tabuletas.'), aceso: n => pl(n, 'compre mais uma.', 'compre mais #.') },
    fio: { palavra: 'Fio', icone: 'novelo', fam: 'mao', num: 1, texto: n => `das ${n} de cima do seu monte, a mais forte vem para a mão.` },
    guia: { palavra: 'Guia', icone: 'barca', fam: 'mao', num: 1, texto: n => (n >= 9 ? 'a mais forte do seu submundo volta para a mão.' : `a mais forte do seu submundo, até força ${n}, volta para a mão.`) },
    provoca: { palavra: 'Provoca', icone: 'boca', fam: 'fere', num: 1, texto: n => `a outra perde ${n}, e você compra uma.`, aceso: n => `a outra perde mais ${n}, e você compra uma.` },
    furto: { palavra: 'Furto', icone: 'mao-sombra', fam: 'mao', texto: () => 'se vencer, tome a mais forte da mão do outro.' },
    devora: { palavra: 'Devora', icone: 'dentes', fam: 'mao', texto: () => 'se vencer, o outro perde a mais forte da mão.' },
    // o que vem depois
    presagio: { palavra: 'Sinal', icone: 'estrela', fam: 'depois', num: 1, texto: n => `a sua próxima tabuleta tem +${n}.`, aceso: n => `a sua próxima tem mais +${n}.` },
    estandarte: { palavra: 'Estandarte', icone: 'bandeira', fam: 'depois', num: 1, texto: n => `as suas duas próximas têm +${n}.`, aceso: n => `as suas duas próximas têm mais +${n}.` },
    maldicao: { palavra: 'Maldição', icone: 'corvo', fam: 'depois', num: 1, texto: n => `a próxima do outro perde ${n}.`, aceso: n => `a próxima do outro perde mais ${n}.` },
    visao: { palavra: 'Visão', icone: 'olho', fam: 'depois', texto: () => 'na próxima rodada, o outro mostra primeiro.' },
    // a chama
    chama: { palavra: 'Chama', icone: 'chama', fam: 'chama', num: 1, texto: n => pl(n, 'você ganha uma chama.', 'você ganha # chamas.') },
    graca: { palavra: 'Brasa', icone: 'brasa', fam: 'chama', texto: () => 'a sua próxima acende de graça.' },
    // a glória
    mare: { palavra: 'Maré', icone: 'onda', fam: 'gloria', texto: () => 'a rodada vale o dobro.', aceso: () => 'a rodada vale o triplo.' },
    oferenda: { palavra: 'Tesouro', icone: 'anfora', fam: 'gloria', num: 1, texto: n => `se vencer, +${n} de glória.` },
    mordida: { palavra: 'Mordida', icone: 'presa', fam: 'gloria', num: 1, texto: n => `se vencer, o outro perde ${n} de glória.` },
    // os que só existem numa tabuleta
    escudo: { palavra: 'Ancile', icone: 'escudo', fam: 'guarda', so: 1, texto: () => 'nada tira a força dela, e o poder da outra se cala.' },
    martelo: { palavra: 'Martelo', icone: 'mjolnir', fam: 'fere', num: 1, so: 1, texto: n => `a outra perde ${n}. O martelo sempre volta para a mão.` },
    eco: { palavra: 'Reflexo', icone: 'espelho', fam: 'vira', num: 1, so: 1, texto: n => `vira a outra: a força dela mais ${n}, e o mesmo poder. O que esta já trazia fica.` },
    aberta: { palavra: 'Olho Aberto', icone: 'olho-horus', fam: 'depois', so: 1, texto: () => 'o outro joga de mão aberta até o fim da partida.' },
    primeira: { palavra: 'Primeira', icone: 'polegar', fam: 'vira', so: 1, alvo: 'poder', texto: () => 'usa o poder de uma tabuleta da sua mão, à sua escolha.' },
    enxame: { palavra: 'Enxame', icone: 'formiga', fam: 'forca', num: 1, so: 1, texto: n => `+${n} por formiga que você já jogou.` },
    mao: { palavra: 'A Mão', icone: 'mao', fam: 'vira', so: 1, alvo: 'mao', texto: () => 'você escolhe: a rodada vale o dobro, ou a outra volta para a mão e empata.',
      alvos: [{ k: 'dobro', nome: 'Vale o dobro' }, { k: 'volta', nome: 'Manda embora' }] },
  };
  for (const k in P) { P[k].k = k; if (!P[k].aceso) P[k].aceso = P[k].texto; }
  R.PODERES = P;

  // ------------------------------ as oferendas ------------------------------
  // tipo/mais: a que tipo ela dá força, e quanta
  R.OFERENDAS = {
    anfora: { nome: 'Ânfora de vinho', v: 1, texto: 'quem vence compra uma tabuleta.' },
    pao: { nome: 'Pão da festa', v: 1, texto: 'quem perde ganha uma chama.' },
    lamparina: { nome: 'Lamparina', v: 1, texto: 'os dois ganham uma chama agora.' },
    flauta: { nome: 'Flauta', v: 1, texto: 'presságios têm +3.', tipo: 'pressagio', mais: 3 },
    cesta: { nome: 'Cesta de frutas', v: 1, texto: 'só a glória.' },
    espelho: { nome: 'Espelho de bronze', v: 2, texto: 'vence a mais fraca.' },
    touro: { nome: 'Touro enfeitado', v: 2, texto: 'criaturas têm +2.', tipo: 'criatura', mais: 2 },
    elmo: { nome: 'Elmo do campeão', v: 2, texto: 'heróis têm +2.', tipo: 'heroi', mais: 2 },
    mascara: { nome: 'Máscara do teatro', v: 2, texto: 'poder nenhum vale, nem aceso: só a força.' },
    lira: { nome: 'Lira', v: 2, texto: 'a tabuleta que perder volta para a mão.' },
    colar: { nome: 'Colar de contas', v: 2, texto: 'só a glória.' },
    taca: { nome: 'Taça dos deuses', v: 3, texto: 'deuses têm +2.', tipo: 'deus', mais: 2 },
    manto: { nome: 'Manto de púrpura', v: 3, texto: 'quem vence toma uma chama do outro.' },
    barco: { nome: 'Barco de oferendas', v: 3, texto: 'se empatar, na próxima rodada ela vale o dobro.' },
    arca: { nome: 'Arca de cedro', v: 3, texto: 'quem vence vê a mão do outro na próxima rodada.' },
    coroa: { nome: 'A Coroa', v: 4, texto: 'só a glória, e é muita.' },
    fogo: { nome: 'O Fogo Sagrado', v: 4, texto: 'acender custa uma chama a menos.' },
    trono: { nome: 'O Trono', v: 4, texto: 'as duas mãos se abrem: joga-se à vista.' },
  };
  for (const k in R.OFERENDAS) R.OFERENDAS[k].k = k;
  R.VALORES = [1, 1, 2, 2, 3, 3, 4];

  // ------------------------------ os destinos ------------------------------
  // a, b: quem se encontra (uma ou várias). O que acontece: vence 'a' · empata · fraca (vence a de menor força) · atras (vence quem está
  // atrás na glória) · semPoder · dobro · proxima (a oferenda fica e dobra) · volta [quem volta para a mão] · gloria/chama/compra { a, b }
  // · rouba 'a' (a que perdeu vai para a mão de quem venceu) · maos (na próxima rodada as duas mãos se abrem)
  const g = 'grego.', r = 'romano.', e = 'egipcio.', n = 'nordico.', z = 'asteca.', c = 'classico.', f = 'formigas.';
  R.DESTINOS = [
    { k: 'espelho', nome: 'O olhar no espelho', a: g + 'perseu', b: g + 'medusa', vence: 'a', linha: 'Perseu olha só para o escudo. Medusa vê a si mesma.' },
    { k: 'maodeus', nome: 'A mão do deus', a: n + 'tyr', b: n + 'fenrir', empata: 1, volta: ['a'], linha: 'Tyr segura o lobo pelo que tem à mão. Ninguém vence, e Tyr volta.' },
    { k: 'fimdomundo', nome: 'O fim do mundo', a: n + 'thor', b: n + 'jormungandr', empata: 1, proxima: 1, linha: 'O martelo desce, a serpente se fecha: caem os dois, e a oferenda dobra.' },
    { k: 'barca', nome: 'A barca e a serpente', a: e + 'ra', b: e + 'apofis', vence: 'a', linha: 'Toda noite ela tenta. Toda manhã ele nasce.' },
    { k: 'doissois', nome: 'Dois sóis', a: [e + 'ra', z + 'tonatiuh', c + 'shamash'], semPoder: 1, dobro: 1, linha: 'Dois sóis no mesmo céu: poder nenhum aguenta, e a rodada vale o dobro.' },
    { k: 'paisdoceu', nome: 'Os pais do céu', a: [r + 'jupiter', g + 'zeus', n + 'odin'], atras: 1, linha: 'Dois pais, um céu só. Cede quem já tem mais glória.' },
    { k: 'amigo', nome: 'O amigo', a: c + 'gilgamesh', b: c + 'enkidu', empata: 1, gloria: { a: 1, b: 1 }, linha: 'Lutaram uma vez, e bastou. Cada um ganha 1 de glória.' },
    { k: 'floresta', nome: 'A Floresta de Cedros', a: c + 'gilgamesh', b: c + 'humbaba', vence: 'a', linha: 'O guarda tinha sete esplendores. O rei tinha um machado.' },
    { k: 'planta', nome: 'A planta roubada', a: c + 'cobra', b: c + 'gilgamesh', vence: 'a', volta: ['a'], linha: 'O rei foi tomar banho. A cobra não perdoa, e troca de pele.' },
    { k: 'pena', nome: 'A pena e a fome', a: e + 'maat', b: e + 'ammit', vence: 'a', volta: ['b'], linha: 'Coração leve: hoje não tem janta. Ammit volta para casa.' },
    { k: 'irmao', nome: 'O irmão', a: e + 'horus', b: e + 'seth', vence: 'a', chama: { a: -1 }, linha: 'Hórus vence o tio, mas deixa um olho na briga: uma chama a menos.' },
    { k: 'cofre', nome: 'O cofre sob medida', a: e + 'seth', b: e + 'osiris', vence: 'a', volta: ['b'], linha: '«Quem couber leva o cofre.» Osíris coube. Ísis já vem buscar.' },
    { k: 'novelo', nome: 'A saída do labirinto', a: g + 'ariadne', b: g + 'minotauro', vence: 'a', linha: 'Ele conhece cada corredor. Ela conhece a porta.' },
    { k: 'ninguem', nome: 'Ninguém', a: g + 'odisseu', b: g + 'ciclope', vence: 'a', compra: { a: 1 }, linha: '«Quem te enganou?» «Ninguém!» E os vizinhos voltaram a dormir.' },
    { k: 'trabalhos', nome: 'Mais um trabalho', a: g + 'heracles', b: [g + 'hidra', g + 'cerbero'], vence: 'a', linha: 'Eram dez. O rei disse que dois não valeram.' },
    { k: 'calcanhar', nome: 'O calcanhar', a: g + 'apolo', b: g + 'aquiles', vence: 'a', linha: 'O deus só precisa de um lugar, e sabe qual é.' },
    { k: 'doalto', nome: 'Do alto', a: g + 'pegaso', b: g + 'quimera', vence: 'a', linha: 'Leão, cabra e serpente. Nenhuma das três sabe voar.' },
    { k: 'pedra', nome: 'A pedra nos panos', a: g + 'zeus', b: g + 'cronos', vence: 'a', linha: 'Cronos engoliu uma pedra achando que era o filho. O filho não esqueceu.' },
    { k: 'preco', nome: 'O preço do fogo', a: g + 'pandora', b: g + 'prometeu', vence: 'a', chama: { b: -1 }, linha: 'Pelo fogo roubado, os deuses mandaram um presente. Com tampa.' },
    { k: 'visco', nome: 'O raminho de visco', a: n + 'loki', b: n + 'baldur', vence: 'a', linha: 'Tudo no mundo jurou. Loki perguntou o que era «tudo».' },
    { k: 'cabocurto', nome: 'O dono do martelo', a: n + 'thor', b: n + 'mjolnir', vence: 'a', rouba: 'a', linha: 'O martelo volta para a mão de quem o lança. A mão é esta.' },
    { k: 'todosdias', nome: 'Todo dia, o sol', a: z + 'huitzilopochtli', b: z + 'coyolxauhqui', vence: 'a', volta: ['b'], linha: 'O sol vence de manhã. A lua volta de noite.' },
    { k: 'doisespelhos', nome: 'A serpente e o espelho', a: z + 'quetzalcoatl', b: z + 'tezcatlipoca', empata: 1, volta: ['a', 'b'], linha: 'Fizeram o mundo juntos e brigam desde então. As duas voltam para a mão.' },
    { k: 'sopro', nome: 'O sopro que move o sol', a: z + 'ehecatl', b: z + 'tonatiuh', dobro: 1, chama: { a: 1, b: 1 }, linha: 'O sol estava parado. Um sopro, e o dia anda: vale o dobro, e chama para os dois.' },
    { k: 'muro', nome: 'O muro baixo', a: r + 'romulo', b: r + 'remo', vence: 'a', chama: { a: -1 }, linha: 'Remo pulou o muro para rir. Rômulo venceu, e nunca mais riu.' },
    { k: 'mesmomar', nome: 'O mesmo mar', a: r + 'netuno', b: g + 'poseidon', empata: 1, volta: ['a', 'b'], linha: '— Netuno? — Poseidon? A mesma onda, com outro sotaque. As duas voltam.' },
    { k: 'mesmaguerra', nome: 'A guerra contra a guerra', a: r + 'marte', b: g + 'ares', empata: 1, chama: { a: -1, b: -1 }, linha: 'Gritaram tanto que ninguém venceu. Uma chama a menos para cada um.' },
    { k: 'trapaceiros', nome: 'Dois trapaceiros', a: [g + 'hermes', n + 'loki', c + 'enki', r + 'jano', e + 'seth', z + 'tezcatlipoca'], fraca: 1, linha: 'Cada um deixou o outro ganhar. Vence a mais fraca.' },
    { k: 'caesdoalem', nome: 'Os cães do outro lado', a: [g + 'cerbero', e + 'anubis', z + 'xolotl'], empata: 1, chama: { a: 1, b: 1 }, linha: 'Cheiraram-se, abanaram o rabo e foram embora. Uma chama para cada um.' },
    { k: 'fofoca', nome: 'A fofoca', a: [r + 'gansos', n + 'ratatoskr', n + 'corvos'], maos: 1, linha: 'Contaram tudo um ao outro: na próxima rodada, as duas mãos se abrem.' },
    { k: 'saideira', nome: 'A saideira', a: [c + 'siduri', r + 'baco', e + 'hathor'], compra: { a: 1, b: 1 }, chama: { a: 1, b: 1 }, linha: 'Esta é por conta da casa: cada um compra uma e ganha uma chama.' },
    { k: 'jasabiam', nome: 'Elas já sabiam', a: [r + 'sibila', n + 'volva', g + 'delfos'], empata: 1, compra: { a: 1, b: 1 },
      linha: '«Eu sabia que você viria.» «Eu sabia que você saberia.» Empate, e uma para cada.' },
    { k: 'porteiros', nome: 'Os porteiros', a: [c + 'lamassu', e + 'esfinge'], empata: 1, proxima: 1, linha: '«Você primeiro.» «Não, você.» Ninguém passa, e a oferenda dobra.' },
    { k: 'barqueiros', nome: 'Dois barqueiros', a: c + 'urshanabi', b: e + 'barca', empata: 1, volta: ['a', 'b'], linha: 'O rio é estreito. Cada um dá ré e volta para a sua margem.' },
    { k: 'parafuso', nome: 'Quem montou, desmonta', a: r + 'vulcano', b: c + 'talo', vence: 'a', linha: 'O ferreiro sabe onde fica o prego do calcanhar.' },
    { k: 'marpartido', nome: 'O mar repartido', a: c + 'marduk', b: c + 'tiamat', vence: 'a', gloria: { a: 1 }, linha: 'Da metade de cima fez o céu. Da outra, o chão. +1 de glória pela ideia.' },
    { k: 'roubo', nome: 'O roubo das Tábuas', a: c + 'anzu', b: c + 'destino', vence: 'a', rouba: 'a', linha: 'Enlil foi se lavar, e o pássaro levou o destino do mundo no bico.' },
    { k: 'barcopronto', nome: 'O barco já pronto', a: c + 'utnapishtim', b: c + 'diluvio', vence: 'a', dobro: 1, linha: 'Riram do barco no seco. Depois choveu. A rodada vale o dobro.' },
    { k: 'olhodevolta', nome: 'O olho de volta', a: e + 'horus', b: e + 'olho', vence: 'a', gloria: { a: 1 }, linha: '«Isso é meu.» E era. +1 de glória.' },
    { k: 'atetu', nome: 'Até tu', a: r + 'idos', b: r + 'pretoriano', vence: 'a', linha: 'A guarda pediu folga justo hoje.' },
    // os parentes de povos diferentes: encontram-se nas primeiras caixas
    { k: 'trovoada', nome: 'Trovoada', a: [r + 'jupiter', g + 'zeus'], b: [n + 'thor', z + 'tlaloc', c + 'marduk'], dobro: 1, linha: 'Dois donos para o mesmo trovão. O barulho é o dobro, e a rodada também.' },
    { k: 'folga', nome: 'A folga', a: [r + 'legionario', g + 'hoplita', e + 'medjay', n + 'einherjar', z + 'jaguar', c + 'lanceiro'], empata: 1, compra: { a: 1, b: 1 },
      linha: 'Nenhum dos dois lembrava por que brigava. Dividiram o pão: cada um compra uma.' },
    { k: 'denovo', nome: 'De novo?', a: [g + 'hidra', e + 'bennu', n + 'draugr', c + 'cobra', r + 'fauno', z + 'xipe'], empata: 1, volta: ['a', 'b'], linha: 'Nenhum dos dois sabe a hora de ir embora. Voltam os dois.' },
    { k: 'futuro', nome: 'O futuro discorda', a: [r + 'triunfo', g + 'delfos', e + 'khepri', n + 'runas', z + 'fogonovo', c + 'destino'], empata: 1, proxima: 1,
      linha: 'Um disse sim, o outro disse não. A resposta fica para depois, valendo o dobro.' },
    { k: 'diaruim', nome: 'Dia ruim, dia ruim', a: [r + 'idos', g + 'pandora', e + 'apofis', n + 'fimbulvetr', z + 'eclipse', c + 'diluvio'], empata: 1, chama: { a: 1, b: 1 },
      linha: 'Azar com azar se cancela. Sobrou um pouco de sorte: uma chama para cada um.' },
    { k: 'mortos', nome: 'O senhor de baixo', a: [r + 'plutao', g + 'hades', e + 'osiris', z + 'mictlantecuhtli', c + 'ereshkigal'], atras: 1,
      linha: '«Aqui embaixo mando eu.» «Engraçado, eu também.» Cede quem já tem mais glória.' },
    { k: 'belas', nome: 'O elogio', a: [r + 'venus', n + 'freyja', z + 'xochiquetzal', c + 'inanna'], compra: { a: 1, b: 1 }, chama: { a: 1, b: 1 },
      linha: 'Cada uma elogiou o colar da outra. Ninguém acreditou, mas houve presentes para os dois lados.' },
    { k: 'coruja', nome: 'A mesma coruja', a: r + 'minerva', b: g + 'atena', semPoder: 1, dobro: 1, linha: 'A mesma lança, a mesma coruja, outra cidade. Só a força decide, e vale o dobro.' },
    { k: 'maeloba', nome: 'Modos à mesa', a: r + 'lupa', b: n + 'fenrir', vence: 'a', linha: 'O lobo que engole o sol levou uma mordida na orelha e lembrou que tinha modos.' },
    { k: 'montanha', nome: 'Mais uma montanha', a: g + 'medusa', b: n + 'jotunn', vence: 'a', linha: 'Era um gigante. Agora tem neve no alto e cabras do lado.' },
    { k: 'crocodilos', nome: 'Dois troncos', a: e + 'sobek', b: z + 'cipactli', empata: 1, proxima: 1, linha: 'Cada um achou que o outro era um tronco. Estão assim até agora.' },
    { k: 'touros', nome: 'Dois touros', a: g + 'minotauro', b: c + 'touroceu', dobro: 1, linha: 'Um baixou a cabeça, o outro também. A rodada vale o dobro.' },
    { k: 'resposta', nome: 'A resposta errada', a: g + 'odisseu', b: e + 'esfinge', vence: 'a', compra: { a: 1 }, linha: '«Quem vem lá?» «Ninguém.» A Esfinge procurou nos seus papéis e deixou passar.' },
    { k: 'queda', nome: 'Queda de braço', a: [g + 'heracles', c + 'enkidu', n + 'berserker'], semPoder: 1, gloria: { a: 1, b: 1 },
      linha: 'Mesa, cotovelo e só a força. Apertaram a mão depois: 1 de glória para cada um.' },
    { k: 'essevai', nome: 'Este vai comigo', a: n + 'valquiria', b: e + 'anubis', empata: 1, compra: { a: 1, b: 1 }, linha: 'Os dois vieram buscar a mesma pessoa. Ela aproveitou e foi para casa.' },
    { k: 'mordeuodeus', nome: 'A formiga mordeu o deus', a: f + 'soldado', b: f + 'mao', vence: 'a', gloria: { a: 1 }, linha: 'A mão recua. Do lado de dentro, um silêncio, e depois uma festa.' },
    { k: 'vidro', nome: 'Olhando para cima', a: f + 'rainha', b: f + 'mao', empata: 1, volta: ['a', 'b'], linha: 'Ela não tem medo. Ele não esperava. Ficam os dois olhando.' },
  ];

  // ------------------------------ os conjuntos ------------------------------
  R.CONJUNTOS = [
    { k: 'fundacao', povo: 'romano', nome: 'A fundação', ids: [r + 'lupa', r + 'romulo', r + 'remo'], linha: 'Uma loba, dois meninos e uma cidade.' },
    { k: 'eneida', povo: 'romano', nome: 'O caminho de Troia', ids: [r + 'venus', r + 'eneias', r + 'sibila'], linha: 'A mãe aponta, o filho anda, a velha abre a porta de baixo.' },
    { k: 'irmaos', povo: 'grego', nome: 'Os três irmãos', ids: [g + 'zeus', g + 'poseidon', g + 'hades'], linha: 'Tiraram a sorte: o céu, o mar e o que sobrou.' },
    { k: 'volta', povo: 'grego', nome: 'A volta para casa', ids: [g + 'atena', g + 'odisseu', g + 'ciclope'], linha: 'Dez anos de estrada, e uma deusa que nunca desistiu.' },
    { k: 'familia', povo: 'egipcio', nome: 'A família', ids: [e + 'isis', e + 'osiris', e + 'horus'], linha: 'Mãe, pai e filho: um trono de volta à casa certa.' },
    { k: 'tribunal', povo: 'egipcio', nome: 'O tribunal', ids: [e + 'anubis', e + 'thoth', e + 'ammit'], linha: 'Um pesa, um anota, uma espera com fome.' },
    { k: 'filhosdeloki', povo: 'nordico', nome: 'Os filhos de Loki', ids: [n + 'fenrir', n + 'jormungandr', n + 'hel'], linha: 'Um lobo, uma serpente e uma rainha. O pai está orgulhoso.' },
    { k: 'valhala', povo: 'nordico', nome: 'O salão do Valhala', ids: [n + 'odin', n + 'valquiria', n + 'einherjar'], linha: 'Escolhidos no campo, sentados à mesa, de pé amanhã.' },
    { k: 'criadores', povo: 'asteca', nome: 'O primeiro chão', ids: [z + 'quetzalcoatl', z + 'tezcatlipoca', z + 'cipactli'], linha: 'Dois deuses, um crocodilo, e de repente havia onde pisar.' },
    { k: 'soldados', povo: 'asteca', nome: 'Os soldados do sol', ids: [z + 'huitzilopochtli', z + 'aguia', z + 'jaguar'], linha: 'O dia, a noite e quem os comanda.' },
    { k: 'cedros', povo: 'classico', nome: 'A viagem aos cedros', ids: [c + 'gilgamesh', c + 'enkidu', c + 'humbaba'], linha: 'Foram dois à floresta, e o guarda ouviu os passos.' },
    { k: 'segredo', povo: 'classico', nome: 'O segredo de Enki', ids: [c + 'enki', c + 'utnapishtim', c + 'diluvio'], linha: '«Não contei a ninguém: falei com a parede.» A parede fez um barco.' },
  ];
  R.CONJUNTO_PONTOS = 2;

  // ------------------------------ os milagres ------------------------------
  // quando: 'antes' (de escolher: Regra.milagre) ou 'junto' (em segredo, na escolha) · alvo: o que se escolhe ('sub' do submundo, 'mao' da mão)
  R.MILAGRES = {
    romano: { nome: 'O Triunfo', quando: 'junto', n: 2, texto: 'em segredo: se vencer esta rodada, +2 de glória.' },
    grego: { nome: 'O Oráculo', quando: 'antes', texto: 'veja a tabuleta que o outro escolheu, antes de escolher a sua.' },
    egipcio: { nome: 'O Livro da Volta', quando: 'antes', alvo: 'sub', n: 0, texto: 'traga para a mão uma tabuleta do seu submundo, à sua vontade.' },
    nordico: { nome: 'O Crepúsculo', quando: 'junto', texto: 'em segredo: esta rodada vale o dobro.' },
    asteca: { nome: 'O Quinto Sol', quando: 'junto', alvo: 'mao', texto: 'em segredo: outra da sua mão vai ao fogo, e a jogada soma a força dela.' },
    classico: { nome: 'As Tábuas do Destino', quando: 'antes', texto: 'troque a oferenda do altar pela próxima.' },
  };

  // ------------------------------ as regras da casa ------------------------------
  R.CASAS = {
    saturnalia: { nome: 'Saturnália', povo: 'romano', texto: 'hoje o servo manda: as tabuletas comuns têm +1.' },
    agon: { nome: 'Agón', povo: 'grego', texto: 'quem cai, treina: quem perde a rodada compra uma tabuleta.' },
    pesagem: { nome: 'A Vigília', povo: 'egipcio', texto: 'no fim, quem tiver guardado mais chamas ganha 1 de glória.' },
    inverno: { nome: 'O Longo Inverno', povo: 'nordico', texto: 'nas rodadas pares, ninguém ganha a chama da rodada.' },
    quintosol: { nome: 'O Sol Tem Sede', povo: 'asteca', texto: 'o sol paga o que bebe: quem vence com uma acesa ganha 1 de glória.' },
    primeira: { nome: 'A Primeira Cidade', povo: 'classico', texto: 'nada debaixo do pano: as sete oferendas ficam à vista.' },
  };
  for (const k in R.CASAS) R.CASAS[k].k = k;

  // ------------------------------ o molde do baralho ------------------------------
  R.MOLDE = { total: 20, unica: 1, lendaria: 3, rara: 4, incomum: 6, viajantes: 4 };
  R.RARIDADES = ['comum', 'incomum', 'rara', 'lendaria', 'unica'];
  R.RAR_NOME = { comum: 'comum', incomum: 'incomum', rara: 'rara', lendaria: 'lendária', unica: 'única' };
  R.TIPO_NOME = { deus: 'deus', criatura: 'criatura', heroi: 'herói', pressagio: 'presságio', reliquia: 'relíquia' };
  R.RODADAS = 7; R.MAO = 5; R.MAO_CHEIA = 7; R.CHAMAS = 5; R.CHAMA_INICIAL = 1;
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
