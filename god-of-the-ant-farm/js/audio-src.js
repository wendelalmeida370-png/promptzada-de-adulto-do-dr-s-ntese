'use strict';
// ============================================================
//  Audio — a cena: o que soaria agora, para um ouvido.
//  A outra metade do audio.js: aquele toca, este decide. Todo
//  som de lugar vem de uma coisa que o mundo tem perto do
//  ouvido — uma pessoa num gesto, um prédio em atividade, uma
//  operação, um navio que anda, um bicho, um fogo —, com a
//  direção, a distância e as paredes no meio; o fundo do bairro
//  é misturado da vida que o bairro de fato teve (a média lenta
//  do G.Urban) e das mãos que trabalham nele agora; a música
//  tira a escala e o timbre do povo daquele chão e das artes que
//  ele sabe. Puro: lê o mundo, não escreve nada, não tira de
//  acaso nenhum — o mesmo mundo e o mesmo ouvido dão a mesma
//  cena (qa/som.js prova em Node, onde nada toca).
// ============================================================
(function (G) {
  const A = G.Audio || (G.Audio = {});
  const r3 = x => Math.round(x * 1000) / 1000;
  const NONE = {};
  const NADA = Object.freeze([]);

  // ------------------------------ the gestures' sounds ------------------------------
  // every gesture of G.Act.ANIM has its line: its sound (a name of the library, audio.js) or a silence said on purpose (por).
  //   q: 'contato' — once, when the gesture reaches its contact; 'curso' — again every `cada` seconds while it lasts
  //   v: how loud at the ear's side (0..1); alc: how far it carries, in ears (A.EAR tiles each)
  //   fam: the life of the quarter it is part of (G.Urban's keys), when the gesture alone says it
  // (qa/som.js fails on a gesture with no line, on a line with neither sound nor reason, and on a sound the library lacks)
  const still = por => ({ s: null, por });
  A.GESTO = {
    levantar: { s: 'heave', q: 'contato', v: 0.5, alc: 0.8 },
    pousar: { s: 'thud', q: 'contato', v: 0.55, alc: 1 },
    empilhar: { s: 'clack', q: 'contato', v: 0.45, alc: 0.8 },
    carregar: still('o peso vai nos braços: quem carrega não faz um gesto que soe'),
    carregarPesado: still('o peso vai nos braços: quem carrega não faz um gesto que soe'),
    carregarDois: still('a caixa vai entre os dois: só soa quando pousa'),
    porNaBanca: { s: 'clack', q: 'contato', v: 0.3, alc: 0.6, fam: 'troca' },
    tirarDaBanca: { s: 'clack', q: 'contato', v: 0.3, alc: 0.6, fam: 'troca' },
    entregar: still('a coisa passa de uma mão à outra sem ruído'),
    receberMoedas: { s: 'coin', q: 'contato', v: 0.45, alc: 0.5, fam: 'troca' },
    pagar: { s: 'coin', q: 'contato', v: 0.45, alc: 0.5 },
    pechinchar: { s: 'voz', q: 'curso', cada: 1.2, v: 0.5, alc: 0.7, fam: 'troca' },
    examinar: still('olha e apalpa a mercadoria calado'),
    contar: still('conta nos dedos, baixo demais para se ouvir'),
    chamarAjuda: { s: 'hey', q: 'contato', v: 0.7, alc: 1.3 },
    apontar: still('um dedo estendido não soa'),
    esperar: still('quem espera está parado'),
    vender: { s: 'pregao', q: 'curso', cada: 6, v: 0.55, alc: 1.1, fam: 'troca' },
    comprar: still('o freguês olha a banca; a fala dele é a do regateio (pechinchar)'),
    comer: still('come de boca fechada'),
    comerMesa: still('come à mesa da taverna, de boca fechada'), // (P7, D-769: the plate on the table, the hand to the mouth)
    sentar: still('quem está sentado não soa'),
    banhar: { s: 'slosh', q: 'curso', cada: 2.6, v: 0.4, alc: 0.6, fam: 'banho' },
    assistir: still('a plateia assiste calada: soa quem está no palco'),
    pescarMaos: { s: 'splash', q: 'contato', v: 0.35, alc: 0.7, fam: 'pesca' },
    pescarArpao: { s: 'splash', q: 'contato', v: 0.45, alc: 0.8, fam: 'pesca' },
    pescarLinha: { s: 'splash', q: 'contato', v: 0.3, alc: 0.7, fam: 'pesca' },
    pescarRede: { s: 'splash', q: 'contato', v: 0.5, alc: 0.9, fam: 'pesca' },
    cavar: { s: 'dig', q: 'curso', cada: 1.2, v: 0.45, alc: 0.9 },
    amassar: { s: 'squelch', q: 'curso', cada: 1, v: 0.3, alc: 0.5, fam: 'oficio' },
    encher: { s: 'pour', q: 'contato', v: 0.4, alc: 0.5 },
    moldar: { s: 'slap', q: 'curso', cada: 1.1, v: 0.3, alc: 0.5, fam: 'oficio' },
    tornear: { s: 'wheel', q: 'curso', cada: 2, v: 0.3, alc: 0.5, fam: 'oficio' },
    enfornar: { s: 'clack', q: 'contato', v: 0.4, alc: 0.7, fam: 'oficio' },
    desenfornar: { s: 'clack', q: 'contato', v: 0.4, alc: 0.7, fam: 'oficio' },
    alimentarFogo: { s: 'fire', q: 'contato', v: 0.55, alc: 0.9 },
    fiar: { s: 'whirr', q: 'curso', cada: 1.6, v: 0.2, alc: 0.4, fam: 'oficio' },
    tecer: { s: 'loom', q: 'curso', cada: 0.9, v: 0.4, alc: 0.7, fam: 'oficio' },
    forjar: { s: 'anvil', q: 'curso', cada: 0.85, v: 0.9, alc: 1.5, fam: 'oficio' },
    lavrar: { s: 'tink', q: 'curso', cada: 0.6, v: 0.35, alc: 0.6, fam: 'oficio' },
    // (P9: the keeper fills the cup from the jar at the shelf — the drink poured —; who drinks takes a draught and sets the cup down
    // on the table, in the material of the cup in the hand — the kit's, G.Inv.held: the clay of a people that had the potter's ware,
    // else turned wood, mat: 1 —; the player of the tavern plays the instrument in the hand — the lyre, the drum —, or sings, D-764)
    servir: { s: 'verter', q: 'contato', v: 0.45, alc: 0.5, fam: 'noite' },
    beber: { s: 'gole', q: 'contato', v: 0.4, alc: 0.4, mat: 1 },
    tocar: { s: 'lute', q: 'curso', cada: 0.5, v: 0.7, alc: 1.2, fam: 'noite' },
    despir: still('o pano não faz barulho'),
    treinar: { s: 'drill', q: 'curso', cada: 1.1, v: 0.6, alc: 1.2, fam: 'armas' },
    escrever: { s: 'scratch', q: 'curso', cada: 1.3, v: 0.2, alc: 0.3 },
    cunhar: { s: 'mint', q: 'contato', v: 0.6, alc: 0.9 },
    cobrar: { s: 'knock', q: 'contato', v: 0.6, alc: 1 },
    atuar: { s: 'voz', q: 'curso', cada: 1.3, v: 0.7, alc: 1.3, fam: 'noite' },
    lutarJogo: { s: 'clang', q: 'curso', cada: 0.9, v: 0.6, alc: 1.2, fam: 'noite' },
    falar: { s: 'voz', q: 'curso', cada: 1.6, v: 0.5, alc: 0.8 },
    ler: still('lê calado'),
    copiar: { s: 'scratch', q: 'curso', cada: 1.3, v: 0.2, alc: 0.3, fam: 'saber' },
    cozinhar: { s: 'cook', q: 'curso', cada: 1.7, v: 0.3, alc: 0.5 },
    mexerCuba: { s: 'slosh', q: 'curso', cada: 1.4, v: 0.3, alc: 0.5, fam: 'oficio' }, // (the brewer stirs the vat: T3, D-842 — the sound is T8's to make)
    ninar: { s: 'hum', q: 'curso', cada: 3.2, v: 0.25, alc: 0.4 },
    rezar: { s: 'chant', q: 'curso', cada: 2.8, v: 0.35, alc: 0.7, fam: 'fe' },
  };
  // the acts the world shows outside the activities' gestures (the fields, the pens, the feast, the fire brigade): the same
  // line — or a function of the person and the errand, where the same act is two things. `mundo`: the world rings it itself
  // at the blow (G.Audio.at, in its own step): a line here would ring it twice
  const blow = por => ({ s: null, por, mundo: 1 });
  const RING = 'o mundo toca o golpe na hora dele (G.Audio.at)';
  A.ATO = {
    chop: blow(RING), mine: blow(RING), build: blow(RING), hammer: blow(RING), shoot: blow(RING), stab: blow(RING), brandish: blow(RING), axe: blow(RING), sword2: blow(RING),
    // (the fight of the body, 20f — G.Combate: the blow rings by the world's hand at its contact, the arrow's loosing too; the guard
    // held and the bow drawn are still)
    golpe: blow(RING), guarda: still('a guarda erguida espera calada'), mirar: still('o arco retesado não soa: a flecha, quando sai'),
    fight: (v, t) => (t.type === 'drill' || t.type === 'muster' ? { s: 'clack', q: 'curso', cada: 0.85, v: 0.5, alc: 1.1, fam: 'armas' } : blow(RING)),
    beat: (v, t) => (t.type === 'fire' ? { s: 'thud', q: 'curso', cada: 0.7, v: 0.45, alc: 0.9 } : { s: 'hit', q: 'curso', cada: 0.9, v: 0.5, alc: 1 }),
    fill: (v, t) => ({ s: 'pour', q: 'curso', cada: 2.2, v: 0.35, alc: 0.6 }),
    throw: (v, t) => (t.type === 'fire' ? { s: 'splash', q: 'curso', cada: 1.2, v: 0.5, alc: 0.9 } : still('o que se atira soa onde cai')),
    feed: still('o feno no cocho não soa'),
    craft: still('mãos ocupadas com coisa miúda'),
    harvest: { s: 'scythe', q: 'curso', cada: 1.2, v: 0.4, alc: 0.9, fam: 'campo' },
    plant: { s: 'hoe', q: 'curso', cada: 1.3, v: 0.35, alc: 0.8, fam: 'campo' },
    rake: { s: 'hoe', q: 'curso', cada: 1.3, v: 0.3, alc: 0.7, fam: 'campo' },
    pick: { s: 'rustle', q: 'curso', cada: 1.6, v: 0.2, alc: 0.5, fam: 'campo' },
    gather: { s: 'rustle', q: 'curso', cada: 1.9, v: 0.2, alc: 0.5 },
    shear: { s: 'snip', q: 'curso', cada: 0.7, v: 0.3, alc: 0.6, fam: 'campo' },
    milk: { s: 'pour', q: 'curso', cada: 1, v: 0.2, alc: 0.4, fam: 'campo' },
    sweep: { s: 'sweep', q: 'curso', cada: 1.1, v: 0.3, alc: 0.6, fam: 'campo' },
    crank: { s: 'creak', q: 'curso', cada: 1.4, v: 0.4, alc: 0.8, fam: 'campo' },
    press: { s: 'creak', q: 'curso', cada: 1.6, v: 0.4, alc: 0.8, fam: 'campo' },
    herd: { s: 'hey', q: 'curso', cada: 5, v: 0.5, alc: 1.2, fam: 'campo' },
    haul: { s: 'heave', q: 'curso', cada: 2.2, v: 0.35, alc: 0.7 },
    pull: { s: 'heave', q: 'curso', cada: 2.2, v: 0.35, alc: 0.7 },
    butcher: { s: 'cleaver', q: 'curso', cada: 1.2, v: 0.45, alc: 0.8 },
    salt: still('o sal na carne não soa'), skin: still('a faca na pele não se ouve'), smoke: still('o defumador é mudo'),
    mend: still('a agulha na rede não se ouve'), reel: still('a linha recolhida não soa'),
    dance: { s: 'clap', q: 'curso', cada: 0.62, v: 0.4, alc: 1.1 },
    act: { s: 'voz', q: 'curso', cada: 1.3, v: 0.65, alc: 1.2 },
    story: { s: 'voz', q: 'curso', cada: 1.5, v: 0.55, alc: 0.9 },
    sittalk: { s: 'voz', q: 'curso', cada: 2.4, v: 0.35, alc: 0.6 },
    chat: { s: 'voz', q: 'curso', cada: 2, v: 0.4, alc: 0.7 }, question: { s: 'voz', q: 'curso', cada: 2, v: 0.45, alc: 0.7 }, beg: { s: 'voz', q: 'curso', cada: 2.2, v: 0.35, alc: 0.6 },
    shout: { s: 'hey', q: 'curso', cada: 2, v: 0.6, alc: 1.3 }, boo: { s: 'hey', q: 'curso', cada: 1.7, v: 0.5, alc: 1.1 }, riot: { s: 'cheer', q: 'curso', cada: 1.9, v: 0.6, alc: 1.3 }, cheer: { s: 'cheer', q: 'curso', cada: 2.4, v: 0.55, alc: 1.2 },
    scream: { s: 'scream', q: 'curso', cada: 2.6, v: 0.5, alc: 1.4 }, rite: { s: 'chant', q: 'curso', cada: 2.8, v: 0.4, alc: 0.8 },
    mourn: { s: 'sob', q: 'curso', cada: 3.4, v: 0.4, alc: 0.7 }, weep: { s: 'sob', q: 'curso', cada: 3, v: 0.4, alc: 0.7 }, weepk: { s: 'sob', q: 'curso', cada: 3, v: 0.4, alc: 0.7 }, sad: still('a tristeza calada'),
    kneel: still('ajoelhado, calado'), swear: still('a jura é dita baixo'), cower: still('quem se encolhe de medo não soa'), sick: still('o doente está quieto'), zzz: still('quem dorme não soa'), lie: still('quem está deitado não soa'),
    hold: still('segura calado'), catch: still('apanha calado'), reach: still('a mão do ladrão não quer ser ouvida'), cut: still('a faca corta calada'), groom: still('a escova no pelo não se ouve'),
    writhe: still('o corpo se torce sem voz'), stagger: still('o cambaleio é dos pés'), struggle: still('debate-se calado'), shove: still('um empurrão não soa'), lantern: still('a lanterna não soa'), walk: still('o andar é dos pés'), follow: still('o andar é dos pés'),
    joy: { s: 'cheer', q: 'curso', cada: 2.6, v: 0.55, alc: 1.2 },
    swim: { s: 'splash', q: 'curso', cada: 1.4, v: 0.3, alc: 0.7 }, dive: { s: 'splash', q: 'contato', v: 0.5, alc: 0.9 },
    sleep: still('quem dorme não soa'), listen: still('quem escuta está calado'), look: still('quem olha está calado'),
    guard: still('a sentinela fica calada'), sneak: still('quem se esgueira não quer ser ouvido'), lurk: still('quem espreita não quer ser ouvido'),
    hide: still('quem se esconde não quer ser ouvido'), run: still('a corrida é dos pés, não de um gesto'), climb: still('sobe calado'),
    bound: still('o preso vai calado'), cross: still('o condenado não soa'), hangd: still('o enforcado não soa'), drag: still('arrasta o corpo calado'),
    wave: still('um aceno não soa'), hug: still('um abraço não soa'), embrace: still('um abraço não soa'), heart: still('o amor não soa'),
    unmask: still('o gesto de um instante'), torchfwd: still('a tocha à frente não soa'),
    // (22b: the acts the society gives — the argument is voices raised; the help and the being helped are still)
    argue: { s: 'voz', q: 'curso', cada: 1.4, v: 0.6, alc: 1.1 }, help: still('a ajuda é dada em silêncio'), helped: still('quem é ajudado recebe calado'),
    // (phase 4: the answers to the body's word — a greeting, a thanks, a refusal are a word; the insult and the threat are raised;
    // a kiss, a nod and the shoulder that comforts are still; what is told is a voice kept low)
    greet: { s: 'voz', q: 'curso', cada: 2.2, v: 0.35, alc: 0.8 }, nod: still('o aceno de cabeça é calado'), kiss: still('o beijo é calado'),
    insult: { s: 'voz', q: 'curso', cada: 1.2, v: 0.7, alc: 1.2 }, threaten: { s: 'voz', q: 'curso', cada: 1.6, v: 0.6, alc: 1.1 },
    refuse: { s: 'voz', q: 'curso', cada: 2.4, v: 0.35, alc: 0.8 }, accept: { s: 'voz', q: 'curso', cada: 2.4, v: 0.4, alc: 0.9 },
    agree: { s: 'voz', q: 'curso', cada: 2.4, v: 0.35, alc: 0.8 }, disagree: { s: 'voz', q: 'curso', cada: 2.4, v: 0.35, alc: 0.8 },
    laugh: { s: 'riso', q: 'curso', cada: 2, v: 0.45, alc: 0.9 }, tell: { s: 'voz', q: 'curso', cada: 2.2, v: 0.3, alc: 0.7 },
    console: still('quem consola fala baixo demais para se ouvir longe'),
    // (P6, D-796: the acts of the tavern's night the sounds of P9 do not have — the stagger is the feet's, the keeper's call to the body a
    // word; the others are the TAVERNA_ATO below)
    cambalear: still('o cambaleio é dos pés'), 'chamar-pedido': { s: 'voz', q: 'curso', cada: 2.2, v: 0.45, alc: 0.9 },
  };
  // the acts of the tavern's night (P7: the toast, the knucklebones, the dance and the claps and the song with the music, the doze at
  // the table, the cloth on the table, the cups gathered, the coin of the tip, the one thrown out, the closing) — the sounds of P9
  // (D-781). A line the fronts of the acts write in A.ATO comes first; these are the ones the table lacks (only where none is):
  //   em: the seconds into the act its blow falls (an act of no gesture has no contact of its own); mat: the material of the cup in
  //   the hand (the kit); piso: the floor under the feet (the plan's); compasso: on the pulse of the music the room has (A.compasso)
  const TAVERNA_ATO = {
    brinde: { s: 'brinde', q: 'contato', em: 0.55, v: 0.6, alc: 0.8, fam: 'noite', mat: 1 },
    'jogo-ossos': { s: 'ossos', q: 'curso', cada: 3.4, v: 0.5, alc: 0.6, fam: 'noite' },
    danca: { s: 'pe', q: 'curso', cada: 0.6, v: 0.5, alc: 0.8, fam: 'noite', piso: 1, compasso: 1 },
    palmas: { s: 'palmas', q: 'curso', cada: 0.6, v: 0.5, alc: 0.9, fam: 'noite', compasso: 1 },
    'cantar-junto': { s: 'canto', q: 'curso', cada: 0.6, v: 0.45, alc: 0.9, fam: 'noite', compasso: 1 },
    cochilo: { s: 'ronco', q: 'curso', cada: 3.4, v: 0.25, alc: 0.35 },
    'limpar-mesa': { s: 'pano', q: 'curso', cada: 1.2, v: 0.35, alc: 0.5, fam: 'noite' },
    'recolher-canecas': { s: 'canecas', q: 'contato', em: 0.5, v: 0.45, alc: 0.6, fam: 'noite', mat: 1 },
    gorjeta: { s: 'gorjeta', q: 'contato', em: 0.4, v: 0.5, alc: 0.5, fam: 'noite' },
    expulsar: { s: 'expulsa', q: 'curso', cada: 1.8, v: 0.65, alc: 1.1 },
    fechar: { s: 'fechar', q: 'contato', em: 0.5, v: 0.55, alc: 0.8 },
    // (the fourth wave — T8, D-890 to D-899 —: the context, the drink, the trades, the games. fim: the sound when the act ends — the arm
    // slammed on the table, the last cup put down; porta: the act is at a door, and the door's state goes with it — the crash when it yields)
    trancar: { s: 'tranca', q: 'contato', em: 0.6, v: 0.6, alc: 0.8 },
    abrigar: { s: 'chamado', q: 'curso', cada: 2.4, v: 0.6, alc: 1.2 },
    esconder: { s: 'respiro', q: 'curso', cada: 3.2, v: 0.2, alc: 0.18 },
    arrombar: { s: 'arrombar', q: 'curso', cada: 1.5, v: 0.9, alc: 1.3, porta: 1 },
    discurso: { s: 'discurso', q: 'curso', cada: 2.8, v: 0.75, alc: 1.1 },
    'jogar-bebida': { s: 'jogarBebida', q: 'contato', em: 0.45, v: 0.65, alc: 0.8, mat: 1 },
    molhado: { s: 'molhado', q: 'contato', em: 0.25, v: 0.55, alc: 0.7 },
    cantoria: { s: 'cantoria', q: 'curso', cada: 2.4, v: 0.65, alc: 1 },
    desmaio: { s: 'desmaio', q: 'contato', em: 0.55, v: 0.7, alc: 0.8, piso: 1 },
    arrastar: { s: 'arrastar', q: 'curso', cada: 1.3, v: 0.45, alc: 0.6, piso: 1 },
    arrastado: still('o desmaiado vai calado: o chão é de quem arrasta'),
    'mexer-cuba': { s: 'cuba', q: 'curso', cada: 1.5, v: 0.45, alc: 0.6, fam: 'oficio' },
    cozinhar: { s: 'cook', q: 'curso', cada: 1.7, v: 0.35, alc: 0.5 },
    'jogo-dados': { s: 'dados', q: 'curso', cada: 3, v: 0.5, alc: 0.6, fam: 'noite', mat: 1 },
    'jogo-cartas': { s: 'cartas', q: 'curso', cada: 3.6, v: 0.38, alc: 0.5, fam: 'noite', mat: 1 },
    'jogo-cartas-ganha': { s: 'cartas', q: 'contato', em: 0.34, v: 0.55, alc: 0.6, fam: 'noite', mat: 1 }, // (o tapa na mesa de quem venceu as tabuletas: T5, o gesto da T6)
    // (the supervisor's, D-890: the arm wrestle — the strain, and the arm slammed on the table at its end —, the cheat — next to nothing:
    // a slide of the hand; caught, the uproar —, and the drinking match of a feast night — the draughts one after another, the last cup
    // slammed down —, the crowd that cheers it on growing with every one who joins)
    'queda-de-braco': { s: 'bracoForca', q: 'curso', cada: 2.2, v: 0.55, alc: 0.8, fam: 'noite', fim: 'bracoBate' },
    trapaca: { s: 'trapaca', q: 'curso', cada: 4, v: 0.12, alc: 0.15 },
    'trapaca-pega': { s: 'confusao', q: 'contato', em: 0.2, v: 0.75, alc: 1.1 },
    'concurso-bebida': { s: 'goles', q: 'curso', cada: 1.6, v: 0.55, alc: 0.8, mat: 1, fim: 'canecaBate' },
    torcer: { s: 'torcida', q: 'curso', cada: 1.8, v: 0.5, alc: 1 },
  };
  A.TAVERNA_ATO = TAVERNA_ATO;
  for (const k in TAVERNA_ATO) if (!A.ATO[k]) A.ATO[k] = TAVERNA_ATO[k];
  // the acts of the drunk (T2, D-839) the tables above lack: the spit of the quarrelsome drunk (the others — the drink thrown, the wet one,
  // the song alone, the faint, the drag — are the sounds of P9's, T8, above); these only fill what is missing
  const EBRIO_ATO = {
    spit: still('o cuspe não se ouve de longe'),
  };
  A.EBRIO_ATO = EBRIO_ATO;
  for (const k in EBRIO_ATO) if (!A.ATO[k]) A.ATO[k] = EBRIO_ATO[k];
  // a beast's voice (the moment of it is the ear's own chance: `cada` seconds between two, about); `dia` / `noite`: only then
  A.BICHO = {
    cao: { s: 'bark', cada: 9, v: 0.6, alc: 1.3 }, galinha: { s: 'cluck', cada: 7, v: 0.4, alc: 0.7, dia: 1 }, pombo: { s: 'coo', cada: 9, v: 0.25, alc: 0.5, dia: 1 },
    ovelha: { s: 'baa', cada: 11, v: 0.5, alc: 1.1, dia: 1 }, cabra: { s: 'baa', cada: 12, v: 0.45, alc: 1, dia: 1, tom: 1.3 }, vaca: { s: 'moo', cada: 15, v: 0.55, alc: 1.3, dia: 1 },
    porco: { s: 'oink', cada: 10, v: 0.4, alc: 0.8, dia: 1 }, cavalo: { s: 'neigh', cada: 18, v: 0.55, alc: 1.3, dia: 1 }, peru: { s: 'gobble', cada: 12, v: 0.4, alc: 0.8, dia: 1 },
    gato: { s: 'meow', cada: 22, v: 0.3, alc: 0.6 }, gull: { s: 'gull', cada: 9, v: 0.5, alc: 1.4, dia: 1 }, raven: { s: 'caw', cada: 11, v: 0.5, alc: 1.3, dia: 1 },
    frog: { s: 'frog', cada: 4, v: 0.4, alc: 0.8, noite: 1 }, owl: { s: 'owl', cada: 13, v: 0.5, alc: 1.2, noite: 1 }, monkey: { s: 'monkey', cada: 11, v: 0.45, alc: 1.1, dia: 1 },
    parrot: { s: 'trill', cada: 8, v: 0.4, alc: 1, dia: 1 }, toucan: { s: 'cuckoo', cada: 10, v: 0.4, alc: 1, dia: 1 },
  };

  // ------------------------------ which gesture a person is making ------------------------------
  // the world shows an act (v.act); the gesture is the one of G.Act.ANIM with that act — and where several share one, the
  // errand, the batch's stage and the load in the arms say which. Null: no gesture of the activities (A.ATO may have it)
  let byAct = null, byActN = -1;
  function index() {
    const AN = (G.Act && G.Act.ANIM) || NONE; const n = Object.keys(AN).length; if (byAct && byActN === n) return byAct;
    byAct = {}; byActN = n; for (const k in AN) { const a = AN[k].act; if (a) (byAct[a] = byAct[a] || []).push(k); }
    return byAct;
  }
  const loaded = v => !!(v.carry && v.carry.n > 1e-6);
  const opOf = t => (t.op && G.Act && G.Act.get ? G.Act.get(t.op) : null);
  // (the hand stage of a trade's batch says its own gesture: kneading, spinning, hammering)
  function stageAnim(t, act) {
    if (t.type !== 'oficio' || t.do !== 'mao' || !G.Oficio || !G.Oficio.stage) return null;
    const s = G.Oficio.stage(opOf(t)); const g = s && s.anim && G.Act.ANIM[s.anim];
    return g && g.act === act ? s.anim : null;
  }
  const FISH = { maos: 'pescarMaos', arpao: 'pescarArpao', linha: 'pescarLinha', rede: 'pescarRede' };
  const PICK = {
    lift: (v, t) => stageAnim(t, 'lift') || (loaded(v) ? 'pousar' : 'levantar'),
    craft: (v, t) => stageAnim(t, 'craft') || (t.type === 'mint' ? 'cunhar' : null),
    fill: (v, t) => stageAnim(t, 'fill'),
    sit: (v, t) => (t.type === 'termas' ? 'banhar' : t.type === 'teatro' ? 'assistir' : 'sentar'),
    talk: (v, t) => (t.type === 'atuar' ? 'atuar' : 'falar'),
    write: (v, t) => (t.type === 'copiar' ? 'copiar' : 'escrever'),
    pay: (v, t) => (t.type === 'banca' || t.type === 'sell' ? 'receberMoedas' : 'pagar'),
    arrange: (v, t) => (loaded(v) ? 'porNaBanca' : 'tirarDaBanca'),
    fish: (v, t) => FISH[t.how] || 'pescarMaos',
    fight: (v, t) => (t.type === 'atuar' ? 'lutarJogo' : null),
    feed: (v, t) => (t.type === 'fodder' ? null : 'alimentarFogo'),
  };
  A.gestoDe = function (v) {
    const act = v && v.act; if (!act) return null;
    const L = index()[act]; if (!L) return null;
    const pick = PICK[act]; if (pick) { const g = pick(v, v.task || NONE); return g && G.Act.ANIM[g] ? g : null; }
    return L[0];
  };
  // the line of what a person is doing now: { g (the gesture, or null), ato, tipo ('gesto' | 'ato'), linha } — or null
  A.linhaDe = function (v) {
    const act = v && v.act; if (!act) return null;
    const g = A.gestoDe(v); if (g) return { g, ato: act, tipo: 'gesto', linha: A.GESTO[g] || null };
    let L = A.ATO[act]; if (typeof L === 'function') L = L(v, v.task || NONE);
    return { g: null, ato: act, tipo: 'ato', linha: L || null };
  };
  // (for the proofs: the gestures of G.Act.ANIM with no line, the lines of no gesture)
  A.semLinha = () => Object.keys((G.Act && G.Act.ANIM) || NONE).filter(k => !A.GESTO[k]);
  A.linhaSemGesto = () => Object.keys(A.GESTO).filter(k => !(G.Act && G.Act.ANIM && G.Act.ANIM[k]));

  // ------------------------------ the life a pair of hands belongs to ------------------------------
  // (G.Urban's keys: what the world counts where the same work closes — the operation's, the errand's, the gesture's)
  A.FAMS = ['cais', 'pesca', 'troca', 'oficio', 'mina', 'campo', 'armas', 'fe', 'saber', 'noite', 'banho'];
  const FAM_DEF = { descarga: 'cais', negocio: 'troca', pesca: 'pesca', oficio: 'oficio', taverna: 'noite', termas: 'banho', lenhaTermas: 'banho', espetaculo: 'noite', leitura: 'saber' };
  const FAM_TASK = { farm: 'campo', horta: 'campo', estate: 'campo', herd: 'campo', tend: 'campo', penwork: 'campo', fodder: 'campo', slaughter: 'campo', mine: 'mina', minejob: 'mina', quarry: 'mina',
    drill: 'armas', muster: 'armas', pray: 'fe', banca: 'troca', sell: 'troca', shop: 'troca', compra: 'troca', atacado: 'troca', fish: 'pesca', redes: 'pesca', barco: 'pesca',
    tavern: 'noite', atender: 'noite', teatro: 'noite', atuar: 'noite', termas: 'banho', fornalha: 'banho', copiar: 'saber', ler: 'saber', descarga: 'cais', cais: 'cais', conferir: 'cais', oficio: 'oficio' };
  A.famDe = function (v, r) {
    const t = v.task || NONE;
    if (r && r.g === 'cavar') return t.type === 'oficio' ? 'mina' : t.type === 'horta' ? 'campo' : null;
    const op = opOf(t); if (op && FAM_DEF[op.def]) return FAM_DEF[op.def];
    if (r && r.linha && r.linha.fam) return r.linha.fam;
    return FAM_TASK[t.type] || null;
  };

  // ------------------------------ the ear ------------------------------
  A.EAR = 12;    // how far a body hears a plain sound, in tiles
  A.WALL = 0.35; // what a wall leaves of a sound
  A.MIN = 0.02;  // below this nothing is heard
  A.VOZES = 24;  // the ear tells this many sources apart: the loudest
  A.BICHOS = 6;  // (and of them, this many beasts)
  // a building one is shut in: built, roofed — not a ruin, not an open ground (a square, a theatre's rows)
  const closed = b => {
    if (!b || !b.built || b.type === 'ruin') return false;
    const In = G.Interiors; const s = In && In.shellOf ? In.shellOf(b) : null;
    if (s && s.shell) return s.shell.kind !== 'aberta';
    return !!(G.BDEF && G.BDEF[b.type] && G.BDEF[b.type].housing);
  };
  const shut = id => { const b = id ? G.S.buildings.get(id) : null; return closed(b) ? b.id : 0; };
  A.fechado = shut;
  // an ear: where it is, where its right side points (a unit vector on the ground — from the body's eye, yaw, or given by
  // the god's screen), how far it hears (r, tiles), how much of it (k: the god from high above hears little), the building
  // it is shut in (dentro), under the ground or not
  A.earOf = function (o) {
    o = o || NONE; let rx = null, ry = null;
    if (Number.isFinite(o.rx) && Number.isFinite(o.ry)) { const n = Math.hypot(o.rx, o.ry) || 1; rx = o.rx / n; ry = o.ry / n; }
    else if (Number.isFinite(o.yaw)) { rx = -Math.sin(o.yaw); ry = Math.cos(o.yaw); }
    return { x: +o.x || 0, y: +o.y || 0, rx, ry, r: o.r > 0 ? o.r : A.EAR, k: o.k === undefined ? 1 : G.clamp(o.k, 0, 1), dentro: G.S ? shut(o.inside) : 0, lv: Number.isInteger(o.lv) ? o.lv : 0, ug: o.ug ? 1 : 0, modo: o.modo || 'corpo',
      lance: o.lance && Number.isFinite(o.lance.u) ? { s: o.lance.s, u: G.clamp(o.lance.u, 0, 1) } : null, era: o.era || null }; // (on a flight of stairs: which, how far up; the air it was in a moment ago: [building, air] — A.rotas)
  };
  // how a point sounds to an ear: the distance, what is left of it (the distance, the walls between), the side, the muffle
  A.hear = function (ear, x, y, dentro, alc) {
    const dx = x - ear.x, dy = y - ear.y, d = Math.hypot(dx, dy); const reach = ear.r * (alc || 1);
    let g = d >= reach ? 0 : 1 - d / reach; g = g * g * ear.k;
    dentro = dentro || 0; const walls = dentro === ear.dentro ? 0 : (dentro ? 1 : 0) + (ear.dentro ? 1 : 0);
    if (walls) g *= Math.pow(A.WALL, walls);
    const lat = ear.rx === null ? 0 : dx * ear.rx + dy * ear.ry;
    return { d: r3(d), gain: r3(g), pan: r3(d < 1e-6 ? 0 : G.clamp(lat / Math.max(d, 1.5), -1, 1)), muf: walls ? 1 : 0 };
  };

  // ------------------------------ the music of a people and of its age ------------------------------
  // the scale and the timbre are the people's of that ground and of the arts it knows — never a tune by quarter. A people of
  // stone sings on three notes with breath and drum; of bronze, on five with its own instrument; of iron, on its whole mode
  A.MODOS = {
    classico: { nome: 'pentatônica maior', tonica: 261.63, graus: [0, 2, 4, 7, 9], cinco: [0, 1, 2, 3, 4], tres: [0, 2, 3], timbre: { onda: 'triangle', onda2: 'sine', brilho: 2800, ataque: 0.01, cauda: 2.2 } },
    grego: { nome: 'dórico antigo', tonica: 293.66, graus: [0, 1, 3, 5, 7, 8, 10], cinco: [0, 1, 3, 4, 5], tres: [0, 1, 4], timbre: { onda: 'triangle', onda2: 'triangle', brilho: 3600, ataque: 0.004, cauda: 1.6 } },
    nordico: { nome: 'menor com bordão', tonica: 196, graus: [0, 2, 3, 5, 7, 8, 10], cinco: [0, 2, 3, 4, 6], tres: [0, 2, 4], timbre: { onda: 'sawtooth', onda2: 'sine', brilho: 1500, ataque: 0.09, cauda: 2.8 } },
    egipcio: { nome: 'hijaz', tonica: 246.94, graus: [0, 1, 4, 5, 7, 8, 10], cinco: [0, 1, 2, 4, 5], tres: [0, 1, 2], timbre: { onda: 'sine', onda2: 'triangle', brilho: 4200, ataque: 0.006, cauda: 2.6 } },
    asteca: { nome: 'pentatônica sem semitons', tonica: 329.63, graus: [0, 2, 5, 7, 9], cinco: [0, 1, 2, 3, 4], tres: [0, 1, 3], timbre: { onda: 'sine', onda2: 'sine', brilho: 2200, ataque: 0.05, cauda: 1.2, sopro: 0.5 } },
    romano: { nome: 'lídio', tonica: 349.23, graus: [0, 2, 4, 6, 7, 9, 11], cinco: [0, 1, 2, 4, 5], tres: [0, 3, 4], timbre: { onda: 'square', onda2: 'triangle', brilho: 2000, ataque: 0.03, cauda: 1.8 } },
  };
  // the age of a people by its arts: 0 before bronze, 1 with bronze, 2 with iron
  A.eraDe = known => (known && known.ferro ? 2 : known && known.bronze ? 1 : 0);
  A.ERAS = ['da pedra', 'do bronze', 'do ferro'];
  A.musicOf = function (civ, known) {
    const id = A.MODOS[civ] ? civ : 'classico'; const M = A.MODOS[id]; const era = A.eraDe(known);
    const use = era === 2 ? M.graus.map((x, k) => k) : era === 1 ? M.cinco : M.tres;
    const graus = use.map(k => M.graus[k]);
    // (the ladder: three octaves of the degrees in use, from the tonic)
    const notas = []; for (let o = 0; o < 3; o++) for (const g of graus) notas.push(r3(M.tonica * Math.pow(2, o + g / 12))); notas.push(r3(M.tonica * 8));
    const T = M.timbre;
    const timbre = era === 0 ? { onda: 'sine', onda2: 'sine', brilho: Math.min(T.brilho, 1800), ataque: Math.max(T.ataque, 0.05), cauda: Math.min(T.cauda, 1.4), sopro: Math.max(T.sopro || 0, 0.6), dobra: 0 }
      : { onda: T.onda, onda2: T.onda2, brilho: T.brilho, ataque: T.ataque, cauda: T.cauda, sopro: T.sopro || 0, dobra: era === 2 ? 1 : 0 };
    return { civ: id, era, epoca: A.ERAS[era], nome: M.nome, tonica: M.tonica, graus, notas, timbre, tambor: era === 0 ? 1 : id === 'asteca' || id === 'nordico' ? 0.5 : 0 };
  };
  // the people of a ground: the town's whose quarter it is; in the wild, nobody's (the plain scale)
  A.musicAt = function (x, y) {
    const S = G.S; const q = G.Urban && G.Urban.at ? G.Urban.at(x, y) : null; const set = q ? S.settlements.get(q.set) : null;
    const f = set && G.Fac ? G.Fac.get(G.Village.facOfSet(set.id)) : null;
    return A.musicOf(f ? f.civ : null, f && f.tech ? f.tech.known : null);
  };

  // (the music of a person's own people: the lute in a tavern plays its player's scale)
  const povo = v => { const f = v && G.Fac && G.Fac.ofV ? G.Fac.ofV(v) : null; return A.musicOf(f ? f.civ : null, f && f.tech ? f.tech.known : null); };

  // ------------------------------ the quarter's bed ------------------------------
  // what a quarter sounds like from within, beyond the sources one can tell apart: for each life of it, its habit (the slow
  // mean of what really happened there, against the mark that makes a profile of it — G.Urban) times the hands at that
  // work in it now. No cargo on the quay, no hands: the port is silent, whatever it is called. The rain covers what is far
  const TAG_OF = { cais: 'porto', pesca: 'pesqueiro', troca: 'mercado', oficio: 'oficinas', mina: 'minas', campo: 'campo', armas: 'quartel', fe: 'sagrado', saber: 'letrado', noite: 'boemio', banho: 'termal' };
  A.HANDS = 2; // (this many pairs of hands at a work make the whole of its presence)
  A.habito = function (q) {
    const U = G.Urban; const h = {}; const v = (q && q.vida) || NONE;
    for (const f of A.FAMS) h[f] = r3(Math.min(1, (v[f] || 0) / U.mark(q, TAG_OF[f], false)));
    return h;
  };
  // the mix moves slowly towards what the scene asks (dt seconds on, a time constant of A.TAU): no cut between two quarters
  A.TAU = 4;
  A.blend = function (cur, alvo, dt, tau) {
    const k = 1 - Math.exp(-Math.max(0, dt) / (tau || A.TAU)); const out = {};
    for (const f of A.FAMS) { const c = (cur && cur[f]) || 0, a = (alvo && alvo[f]) || 0; out[f] = c + (a - c) * k; }
    return out;
  };

  // ------------------------------ the little things that sound (22c fase 6, D-610) ------------------------------
  // The micro-action of the idle the 3D draws for someone now — the same pure count (G.Anim3D.ocioAt: the id and the world's clock,
  // with the reader's context — the view's own where it draws them, else read from the world) — and its sound at its moment: the
  // cough, the sneeze, the yawn, the sigh, the drunk's hiccup; and the teeth chattering in the cold, a while apart. Only reads
  const OCIO_R2 = 3.5 * 3.5; // (tiles: near the ear only — a cough is heard a few steps off)
  const OC_SOM = { 'oc-tossir': ['cough', 0.3, 0.5], 'oc-espirrar': ['sneeze', 0.42, 0.55], 'oc-bocejar': ['yawn', 0.3, 0.4], 'oc-suspirar': ['sigh', 0.35, 0.35], 'oc-solucar': ['hiccup', 0.3, 0.45] };
  const OC_P = {}, OC_C = {}, OC_R = { s: '', q: '', cada: 0, f: 0, c: 0, v: 0, n: 0, k: '' };
  A.OC_SOM = OC_SOM;
  A.ocioSom = function (v) {
    const A3 = G.Anim3D, V3 = G.Vida3D; if (!A3 || !A3.ocioAt || !A3.stateOf || !V3 || v.moving || v.act || v.sleeping || v.inside || !G.S) return null;
    const st = A3.stateOf(v, 0, null); if (st !== 'idle' && st !== 'sit' && st !== 'rest') return null;
    const p = V3.porteOf(v, OC_P); const vs = G.People3D && G.People3D.visOf ? G.People3D.visOf(v.id) : null; const ctx = vs && vs.ctx ? vs.ctx : V3.ctxOf(v, p, null, OC_C);
    const o = A3.ocioAt(v.id, G.S.clock, ctx, 0); const R = OC_R;
    if (o) { const k = o.k.replace(/~m$/, ''), m = OC_SOM[k], C = A3.CLIPS && A3.CLIPS[o.k];
      if (m && C) { R.s = m[0]; R.q = 'contato'; R.cada = 0; R.f = o.u * C.dur; R.c = m[1] * C.dur; R.v = m[2]; R.n = o.n; R.k = k; return R; } }
    if (p.frio > 0.6) { R.s = 'teeth'; R.q = 'curso'; R.cada = 2.6; R.f = 0; R.c = 0; R.v = 0.3 * p.frio; R.n = 't'; R.k = 'frio'; return R; }
    return null;
  };

  // ------------------------------ the room: a building heard from within (P9, D-780 to D-787) ------------------------------
  // What a room sounds like is what it is made of and how big it is — the plan's (G.Interiors): the floor the feet walk on, the walls,
  // the roof the rain beats on, the air between them (the echo), the people in it (they drink the echo too). Pure, as all of this file
  const TILE = 4; // (the lot's metres to a tile of the map: the plans' own, Space.TILE)
  const shellOf = b => (b && G.Interiors && G.Interiors.shellOf ? G.Interiors.shellOf(b) : null);
  const estilo = b => b.style || ((G.Fac && G.Fac.ofSet ? G.Fac.ofSet(b.set) : null) || NONE).civ || 'classico';
  // the floor under the feet: the one the 3D lays (build3d.js FLOOR and floorMat — the same table; the guard ties the two, rule 332):
  // each people its own floor by the building's standing, boards over a room and in a loft, earth in a cellar, flags on a terrace
  A.CHAO = {
    romano: { noble: 'mosaico', mid: 'lajota', low: 'terra' }, grego: { noble: 'mosaico', mid: 'lajes', low: 'terra' },
    egipcio: { noble: 'lajes', mid: 'terra', low: 'terra' }, asteca: { noble: 'lajes', mid: 'terra', low: 'terra' },
    classico: { noble: 'lajes', mid: 'lajota', low: 'terra' }, nordico: { noble: 'tabuado', mid: 'terra', low: 'terra' },
  };
  const NOBRE = { palacio: 1, paco: 1, grande_palacio: 1, palacio_colossal: 1, temple: 1, biblioteca: 1, banhos: 1, administracao: 1, coletoria: 1 };
  A.chaoDe = function (b, lv) {
    const P = shellOf(b); const l = P ? P.levels.find(x => x.lv === (lv || 0)) || P.levels[0] : null;
    if (l && l.kind === 'terraco') return 'lajes';
    if (l && (l.lv > 0 || l.kind === 'jirau' || l.kind === 'elevado')) return 'tabuado';
    if (l && l.kind === 'porao') return 'terra';
    const F = A.CHAO[estilo(b)] || A.CHAO.classico; return NOBRE[b.type] || (b.type === 'house' && b.w > 1) ? F.noble : b.type === 'taverna' ? F.mid : F.low;
  };
  A.PASSO = { terra: 'terra', tabuado: 'tabua', lajota: 'lajota', lajes: 'laje', mosaico: 'laje' }; // (what each floor sounds like under a foot)
  // the roof over the room, as the 3D lays it (build3d.js: the plan's straw and turf, the flat terrace; a pitched roof of the people's
  // tiles — the Roman's, the Greek's, the classical's, the Egyptian's of fired mud —, the north's shingles of boards, the Aztec's straw):
  // what the rain beats on (rule 332 ties the people's to the 3D's)
  A.TELHA = { classico: 'telha', grego: 'telha', romano: 'telha', egipcio: 'telha', asteca: 'palha', nordico: 'tabua' };
  A.telhadoDe = function (b) {
    const P = shellOf(b); const R = P && P.shell ? P.shell.roof : null; if (!R) return null;
    const k = R.kind; if (k === 'palha' || k === 'palha-conica') return 'palha'; if (k === 'turfa') return 'turfa'; if (k === 'plano') return 'terraco';
    return A.TELHA[estilo(b)] || 'telha';
  };
  // the walls: the boards of the north, the earth (adobe, rammed earth, wattle and daub), the stone and the plaster on it
  const PAREDE = { tabua: 'madeira', madeira: 'madeira', enxaimel: 'madeira', adobe: 'barro', 'adobe-caiado': 'barro', 'adobe-estuque': 'barro', taipa: 'barro', 'pau-a-pique': 'barro' };
  A.paredeDe = b => { const P = shellOf(b); return P && P.shell ? PAREDE[P.shell.mat] || 'pedra' : 'pedra'; };
  // how much of a sound each face drinks (Sabine's coefficients, about the middle of a voice): a soft room is short and dark, a hard
  // one long and bright. The people drink it too (a full tavern echoes less than an empty one), and the tables, the benches, the jars
  A.ABS = { chao: { terra: 0.2, tabuado: 0.1, lajota: 0.03, lajes: 0.02, mosaico: 0.02 }, parede: { madeira: 0.1, barro: 0.06, pedra: 0.03 },
    teto: { palha: 0.45, turfa: 0.15, telha: 0.1, tabua: 0.12, terraco: 0.12 }, gente: 0.45, moveis: 0.15 };
  // the echo of a room: its floor, its height (to the roof's middle where the hall is open to it, a tavern's; a storey's where one
  // is over it), its volume, the time a sound takes to die (rt, s), the first reflection (pre, s), how much of the high end it keeps
  // (tom, Hz) and the share of the echo in what one hears (mix). Null for no room: an open ground, a building with no plan
  // (of one air of a building of rooms — sala, its index: A.mapaDe —, that room's own, D-1110; gente: who is in it, when the caller counted)
  A.ecoDe = function (b, sala, gente0) {
    if (sala !== undefined && sala !== null) { const M = A.mapaDe(b); if (M && M.salas[sala] && M.unica !== sala) return ecoDaSala(b, M, sala, gente0 === undefined ? gentesEm(b, M, sala) : gente0); }
    const P = shellOf(b); if (!P || !P.shell || P.shell.kind === 'aberta' || !P.levels.length) return null;
    const sh = P.shell; const L0 = P.levels.find(l => l.lv === (P.entryLv || 0)) || P.levels[0];
    const round = sh.kind === 'round'; const m2 = round ? Math.PI * sh.r * sh.r : sh.sx * sh.sz; const per = round ? 2 * Math.PI * sh.r : 2 * (sh.sx + sh.sz);
    if (!(m2 > 0.5)) return null;
    const R = sh.roof; const rise = R && R.kind !== 'plano' ? (R.h || 0) : 0;
    const over = P.levels.some(l => l.lv > L0.lv && l.kind !== 'galeria' && l.kind !== 'jirau' && l.kind !== 'terraco');
    const h = Math.max(2.2, over ? L0.h : (sh.eave || L0.y + L0.h) - (L0.y || 0) + rise * 0.5);
    const piso = A.chaoDe(b, L0.lv), parede = A.paredeDe(b), telhado = over ? 'tabua' : A.telhadoDe(b) || 'tabua';
    const gente = G.Atmos && G.Atmos.inside ? G.Atmos.inside(b) : 0;
    const V = m2 * h, Sf = 2 * m2 + per * h;
    const Aa = A.ABS.chao[piso] * m2 + A.ABS.teto[telhado] * m2 + A.ABS.parede[parede] * per * h + A.ABS.moveis * m2 + A.ABS.gente * gente;
    const rt = G.clamp(0.161 * V / Math.max(1, Aa), 0.3, 1.6), pre = G.clamp(4 * V / Sf / 343, 0.004, 0.05);
    const tom = Math.round(G.clamp(9000 - 30000 * Aa / Sf, 2500, 8000) / 250) * 250, mix = r3(G.clamp(0.12 + 0.17 * rt, 0.15, 0.45));
    const o = { b: b.id, m2: r3(m2), h: r3(h), vol: r3(V), piso, parede, telhado, gente, rt: r3(rt), pre: r3(pre), tom, mix };
    o.sig = `${Math.round(rt * 20)}:${Math.round(pre * 500)}:${tom}:${Math.round(Math.min(sh.sx || sh.r * 2, 40) * 2)}`; // (the echo's own figure: what the player makes it from)
    return o;
  };
  // where someone the world has inside a building is: the place the plan gives them (In.placeOf) — on the way in from the door, along
  // the walk the plan times (In.pathIn: the drawing walks it at the same pace); on the way out, at the door —, in the tiles of the
  // map; outside, or with no plan made yet, where the world has them (the door they went in by, for one inside). → [x, y, lv]
  A.ondeDe = function (v) {
    const In = G.Interiors; const b = v && v.inside > 0 && In && In.ready ? G.S.buildings.get(v.inside) : null;
    if (!b || !b.ip || !In.ready(b) || !In.tableReady(b)) return [v.x, v.y, 0];
    const pl = In.placeOf(v); if (!pl) return [v.x, v.y, 0];
    let x = pl.x, z = pl.z, lv = pl.lv || 0; const ps = In.passage(v);
    if (ps && !ps.out) { const w = In.pathIn(b, pl); if (w && w.pts.length > 1 && w.len > 0) {
      let at = Math.max(0, w.len - Math.max(0, ps.until - G.S.clock) * G.Vg.walkMS(v));
      for (let i = 1; i < w.pts.length; i++) { const p0 = w.pts[i - 1], p1 = w.pts[i]; const d = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]); if (at <= d || i === w.pts.length - 1) { const u = d > 1e-6 ? G.clamp(at / d, 0, 1) : 1; x = p0[0] + (p1[0] - p0[0]) * u; z = p0[1] + (p1[1] - p0[1]) * u; lv = u < 0.5 ? p0[2] : p1[2]; break; } at -= d; } } }
    return [b.x + x / TILE, b.y + z / TILE, lv];
  };
  // (and for an ear: inside, the plan's place only near the ear, where one is heard — far off, the door is as good, and asks no plan of
  // the repartidor: the scene is asked four times a second)
  A.lugarDe = (v, ear) => (v.inside > 0 && (v.x - ear.x) * (v.x - ear.x) + (v.y - ear.y) * (v.y - ear.y) < ear.r * ear.r * 6.25 ? A.ondeDe(v) : [v.x, v.y, 0]);
  // a source in the room the ear is in: the same distance and side, but at a room's scale — the voice a metre off is louder than the
  // one across the hall, and a step to the side is a side (pan) — and no wall between: what a room sounds like near (sala, its id)
  A.NEAR = 1.6; // (metres: nearer than this, the whole of a sound)
  A.perto = function (ear, x, y, alc) {
    const h = A.hear(ear, x, y, ear.dentro, alc); const k = G.clamp(A.NEAR / Math.max(A.NEAR, h.d * TILE), 0.3, 1);
    const lat = ear.rx === null ? 0 : (x - ear.x) * ear.rx + (y - ear.y) * ear.ry;
    return { d: h.d, gain: r3(h.gain * k), pan: r3(h.d < 1e-6 ? 0 : G.clamp(lat / Math.max(h.d, 0.35), -1, 1)), muf: 0, sala: ear.dentro };
  };
  // ------------------------------ the rooms of a building, and what goes between them (A4, D-1110 to D-1114) ------------------------------
  // A building is a set of airs: a room, with the loft open over it and the aisles open to it by an arcade. Each air has its own echo, and a
  // sound made in one reaches another by the doors — room by room, as they stand now —, and faintly through the wall or the floor. The map of
  // the airs is the plan's (kept by the plan, which never changes); a building of one closed room on its ground (unica) sounds, in it, as it
  // always did: the whole shell is the room
  const ABRE = { galeria: 1, jirau: 1 }; // (a storey open over the room below)
  const LEVES = { aposento: 1, familia: 1, filhos: 1, hospedes: 1, servico: 1, quarto: 1, leitos: 1, galeria: 1, camarim: 1 }; // (rooms one sleeps and dresses in: a light door)
  const NOBRES = { trono: 1, audiencia: 1, antecamara: 1, conselho: 1, banquete: 1, aposento: 1, familia: 1, jantar: 1, lar: 1, salao: 1 }; // (rooms one hangs a cloth in)
  // what a leaf lets by when shut [how much, how dull it makes it]: a curtain, a bedroom's boards, a plain door, the two bronze-bound leaves
  // of a hall, the iron-bound one of a treasury
  A.FOLHA = { vao: [1, 0], cortina: [0.65, 0.35], leve: [0.34, 0.55], porta: [0.26, 0.65], nobre: [0.2, 0.75], tesouro: [0.07, 0.95] };
  A.folhaDe = (P, d) => (d.kind === 'vao' ? 'vao' : d.kind === 'cortina' ? 'cortina' : d.chave ? 'tesouro' : d.kind === 'portao' || d.w >= 1.5 ? 'nobre' : d.rooms.some(i => P.rooms[i] && LEVES[P.rooms[i].fn]) ? 'leve' : 'porta');
  A.MURO = { madeira: 0.12, barro: 0.07, pedra: 0.05 }; // (what an inner wall lets by, of the timber, of the mud brick, of the stone)
  A.SOBRADO = 0.14; // (and a floor of boards; a foot on it, struck on the wood itself, A.PISADA)
  A.PISADA = 0.5;
  const caixa = m => (m.circ ? [m.circ[0] - m.circ[2], m.circ[1] - m.circ[2], m.circ[0] + m.circ[2], m.circ[1] + m.circ[2]] : m.r);
  const mapas = new WeakMap();
  function mapa(P) {
    const Rs = P.rooms, pai = Rs.map((m, i) => i); const raiz = i => { while (pai[i] !== i) i = pai[i]; return i; };
    const une = (i, j) => { const i0 = raiz(i), j0 = raiz(j); if (i0 !== j0) pai[Math.max(i0, j0)] = Math.min(i0, j0); };
    const nivel = lv => P.levels.find(l => l.lv === lv) || P.levels[0]; const In = G.Interiors; const area = m => In.roomArea(m);
    const sobre = (m, k) => { const c = caixa(m), e = caixa(k); return Math.max(0, Math.min(c[2], e[2]) - Math.max(c[0], e[0])) * Math.max(0, Math.min(c[3], e[3]) - Math.max(c[1], e[1])); };
    Rs.forEach((m, i) => { if (!ABRE[nivel(m.lv).kind]) return; let best = -1, most = 0; Rs.forEach((k, j) => { if (k.lv >= m.lv || k.open) return; const o = sobre(m, k) + k.lv; if (o > most) { most = o; best = j; } }); if (best >= 0) une(i, best); });
    for (const d of P.doors) if (Number.isInteger(d.rooms[0]) && Number.isInteger(d.rooms[1]) && d.rooms[0] >= 0 && d.rooms[1] >= 0) { const w = P.walls[d.wall]; if (w && (w.kind === 'arcada' || w.kind === 'colunata')) une(d.rooms[0], d.rooms[1]); }
    // (two rooms side by side with nothing built between them: two halves of one yard are one air; the passage of a pylon and its court, open to each
    // other though no door says so — they heard one another as through a wall: L-2356)
    const junto = (m, k) => { if (k.lv !== m.lv || m.circ || k.circ) return null; for (const e of [0, 1]) { const f = 1 - e, u = Math.abs(m.r[2 + e] - k.r[e]) <= 0.05 ? k.r[e] : Math.abs(k.r[2 + e] - m.r[e]) <= 0.05 ? m.r[e] : null; if (u === null) continue; const v0 = Math.max(m.r[f], k.r[f]), v1 = Math.min(m.r[2 + f], k.r[2 + f]), v = (v0 + v1) / 2; if (v1 - v0 < 0.6) continue;
      if (P.walls.some(w => w.lv === m.lv && w.a && w.b && !/^(arcada|colunata)$/.test(w.kind) && Math.abs(w.a[e] - u) < 0.4 && Math.abs(w.b[e] - u) < 0.4 && Math.min(w.a[f], w.b[f]) < v && Math.max(w.a[f], w.b[f]) > v)) continue; return [e ? [v, u] : [u, v], v1 - v0]; } return null; };
    Rs.forEach((m, i) => { for (let j = i + 1; j < Rs.length; j++) if (m.open && Rs[j].open && junto(m, Rs[j])) une(i, j); });
    const idx = new Map(), salas = [], de = Rs.map(() => 0); const flat = /^forma\./.test(P.fam || ''), sh = P.shell, rise = sh.roof && sh.roof.kind !== 'plano' ? sh.roof.h || 0 : 0;
    Rs.forEach((m, i) => { const k = raiz(i); let n = idx.get(k); if (n === undefined) { idx.set(k, n = salas.length); salas.push({ i: n, cod: [], m2: 0, jan: 0, janA: 0, vaoA: 0, fora: [], pas: [], ent: [] }); } de[i] = n; salas[n].cod.push(i); });
    for (const z of salas) {
      const m = z.cod.map(i => Rs[i]).sort((p, k) => p.lv - k.lv || area(k) - area(p))[0]; const L = nivel(m.lv), c = caixa(m); const baixo = z.cod.map(i => Rs[i]).filter(k => k.lv === m.lv);
      z.fn = m.fn; z.lv = m.lv; z.y = L.y; z.aberta = m.open ? 1 : 0; z.m2 = baixo.reduce((n, k) => n + area(k), 0);
      z.r = baixo.reduce((q, k) => { const e = caixa(k); return [Math.min(q[0], e[0]), Math.min(q[1], e[1]), Math.max(q[2], e[2]), Math.max(q[3], e[3])]; }, c.slice()); z.W = z.r[2] - z.r[0]; z.D = z.r[3] - z.r[1];
      // (its height: to the ridge's middle where the hall is open to it — the plan's abertos, or a house's own roof —, to the floor over it, else the storey's)
      const ab = (P.abertos || []).find(k => z.cod.includes(k.room)); let cima = null; for (const k of Rs) if (k.lv > m.lv && !ABRE[nivel(k.lv).kind] && nivel(k.lv).kind !== 'terraco' && !z.cod.includes(k.id) && sobre(m, k) > 0.4 * area(m) && (!cima || k.lv < cima.lv)) cima = k;
      z.teto = z.aberta ? '' : ab ? 'cume' : cima ? 'sobrado' : flat ? 'forro' : 'telhado';
      z.h = Math.max(2.2, z.aberta ? (sh.eave || L.y + L.h) - L.y : ab ? ab.y0 + ab.h * 0.5 - L.y : cima ? Math.min(L.h, nivel(cima.lv).y - L.y) : flat ? L.h : L.h + rise * 0.5);
      z.col = 0; z.mov = 0;
    }
    // (an open air answers only from a wall higher than the ear: seen from a few points of it, to its four sides, how much of each side is wall —
    // the back wall of a colonnade, the building's own face —, and how far. A parapet, a low fence, an edge, a row of columns let a voice go: D-1119)
    const MURO_ALTO = 2.2; for (const z of salas) { if (!z.aberta) continue; const ws = P.walls.filter(w => w.lv === z.lv && w.a && w.b && w.h >= MURO_ALTO && !/^(colunata|arcada|borda|parapeito)$/.test(w.kind)); const soma = [0, 0, 0, 0], achou = [0, 0, 0, 0]; let n = 0;
      for (let a = 1; a < 8; a += 2) for (let e = 1; e < 8; e += 2) { const x = z.r[0] + z.W * a / 8, y = z.r[1] + z.D * e / 8; if (!z.cod.some(i => Rs[i].open && In.inRoomPt(Rs[i], x, y, 0))) continue; n++; const d = [1e9, 1e9, 1e9, 1e9];
        for (const w of ws) { const dx = w.b[0] - w.a[0], dy = w.b[1] - w.a[1]; if (Math.abs(dy) > 1e-6) { const u = (y - w.a[1]) / dy; if (u >= 0 && u <= 1) { const q = w.a[0] + dx * u - x, k = q < 0 ? 0 : 1; d[k] = Math.min(d[k], Math.abs(q)); } } if (Math.abs(dx) > 1e-6) { const u = (x - w.a[0]) / dx; if (u >= 0 && u <= 1) { const q = w.a[1] + dy * u - y, k = q < 0 ? 2 : 3; d[k] = Math.min(d[k], Math.abs(q)); } } }
        const fim = [x - z.r[0], z.r[2] - x, y - z.r[1], z.r[3] - y]; for (let k = 0; k < 4; k++) if (d[k] <= fim[k] + 1) { soma[k] += d[k]; achou[k]++; } }
      z.muros = achou.map((k, q) => [k ? soma[q] / k : (q < 2 ? z.W : z.D) / 2, n ? k / n : 0]); z.cerco = z.muros.reduce((t, m) => t + m[1], 0) / 4; }
    // (what it is furnished with: the soft of a bed and a mat, the wood and the stone of the rest; the columns, which scatter an echo)
    for (const it of P.items) { const z = salas[de[it.room]]; if (!z) continue; if (it.kind === 'coluna') { z.col++; continue; } const w = it.w || 0, d = it.d || 0, h = Math.min(it.h || 0, 2.4); z.mov += /^(cama|leito|esteira|catre|divan|almofada|banco-cama)/.test(it.kind) ? 0.45 * w * d : Math.min(3, 0.1 * (w * d + 2 * (w + d) * h)); }
    const salaDe = i => (Number.isInteger(i) && i >= 0 && i < Rs.length ? de[i] : -1);
    // the ways between two airs: a door — its middle, its leaf —, a flight — its foot and its top —; one side out in the street (-1)
    const pas = [];
    for (const d of P.doors) { const w = P.walls[d.wall]; if (!w || !w.a || !w.b) continue; const n = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const x = w.a[0] + (w.b[0] - w.a[0]) * d.at / n, y = w.a[1] + (w.b[1] - w.a[1]) * d.at / n;
      const i0 = salaDe(d.rooms[0]), i1 = salaDe(d.rooms[1]); if (i0 === i1) continue; pas.push({ porta: d.id, folha: A.folhaDe(P, d), l: [i0, i1], p: [[x, y], [x, y]], len: 0, lv: w.lv, w: d.w }); if (d.kind === 'vao' && i0 >= 0 && i1 >= 0) { salas[i0].vaoA += d.w * d.h; salas[i1].vaoA += d.w * d.h; } }
    const em = (lv, x, y) => emSala(salas, Rs, de, lv, x, y);
    for (const st of P.stairs) { if (st.kind === 'degraus' || !st.a || !st.b) continue; const i0 = em(st.lv0, st.a[0], st.a[1]), i1 = em(st.lv1, st.b[0], st.b[1]); if (i0 === i1) continue; pas.push({ porta: -1, folha: 'vao', escada: 1, st: st.id, l: [i0, i1], p: [st.a, st.b], len: Math.hypot(st.b[0] - st.a[0], st.b[1] - st.a[1], st.rise || 0), lv: st.lv0, w: st.w || 1 }); }
    Rs.forEach((m, i) => { for (let j = i + 1; j < Rs.length; j++) { if (de[i] === de[j]) continue; const q = junto(m, Rs[j]); if (q) pas.push({ porta: -1, folha: 'vao', l: [de[i], de[j]], p: [q[0], q[0]], len: 0, lv: m.lv, w: q[1] }); } });
    pas.forEach((k, n) => { k.l.forEach((z, e) => { if (z < 0) return; salas[z].pas.push(n); salas[z].ent.push(2 * n + e); }); const out = k.l.indexOf(-1); if (out >= 0 && salas[k.l[1 - out]]) salas[k.l[1 - out]].fora.push(n); });
    // (the windows of each: the street is heard by them)
    for (const h of P.holes) { if (h.kind !== 'janela') continue; const w = P.walls[h.wall]; if (!w || !w.a || !w.b) continue; const n = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, ux = (w.b[0] - w.a[0]) / n, uy = (w.b[1] - w.a[1]) / n, x = w.a[0] + ux * h.at, y = w.a[1] + uy * h.at;
      const seen = new Set(); for (const e of [-0.7, 0.7]) Rs.forEach((m, i) => { if (m.lv === w.lv && !m.open && In.inRoomPt(m, x - uy * e, y + ux * e, 0.05)) seen.add(de[i]); }); for (const i of seen) { salas[i].jan++; salas[i].janA += h.w * h.h; } }
    // (the ways from one door to the next inside each air: [the state it leads to, the metres])
    const segue = []; pas.forEach((k, n) => k.l.forEach((z, e) => { const L = segue[2 * n + e] = []; if (z < 0) return; for (const j of salas[z].pas) { if (j === n) continue; const J = pas[j], i = J.l[0] === z ? 0 : 1; if (J.l[1 - i] < 0) continue; L.push([2 * j + 1 - i, Math.hypot(J.p[i][0] - k.p[e][0], J.p[i][1] - k.p[e][1]) + J.len]); } }));
    const terreo = salas.filter(z => !z.aberta && z.cod.some(i => Rs[i].lv === (P.entryLv || 0)));
    return { P, salas, de, pas, segue, unica: terreo.length === 1 ? terreo[0].i : -1 };
  }
  // (the air a point of a storey is in: the room round it, else the nearest of its storey — a doorway is the room's one is nearer to)
  function emSala(salas, Rs, de, lv, x, y) {
    let best = -1, bd = Infinity; const In = G.Interiors;
    for (let i = 0; i < Rs.length; i++) { const m = Rs[i]; if (m.lv !== lv) continue; if (In.inRoomPt(m, x, y, 0)) return de[i]; const c = caixa(m); const d = Math.hypot(Math.max(c[0] - x, 0, x - c[2]), Math.max(c[1] - y, 0, y - c[3])); if (d < bd) { bd = d; best = i; } }
    return best >= 0 ? de[best] : 0;
  }
  A.mapaDe = function (b) {
    const In = G.Interiors; if (!b || !b.ip || !In || !In.ready || !In.ready(b)) return null; const P = In.plan(b); if (!P || !P.shell || P.shell.kind === 'aberta' || !P.rooms || !P.rooms.length) return null;
    let M = mapas.get(P); if (!M) mapas.set(P, M = mapa(P)); return M;
  };
  A.salaEm = (M, lv, x, y) => emSala(M.salas, M.P.rooms, M.de, lv || 0, x, y);
  // the echo of one air of a building (A.ecoDe(b, i)): its own floor, height, walls and roof, what it is furnished and hung with, who is in it.
  // The numbers aimed at: a hall of 1 200 m³ dies in about a second and a half — a gallery's murmur; the bare sum of its stone says three and
  // more, a swimming pool, where no word is understood (its gilded coffers, its painted cloths and the crowd's clothes are more than what
  // the plan lists: the knee) — and the share of it (mix: the echo's strength beside a voice four metres off, its whole energy one — the
  // player's irSala) leaves the first 50 ms of that voice 9 dB over the rest, and of one across the hall still 3 (C50): one hears the hall
  // and understands who speaks in it. The court is no room: its walls answer once or twice, and nothing hangs in the air
  A.MEU_PASSO = [0.32, 0.5]; // (one's own step: anywhere, and in the rooms of a great house, where it is what one hears — a silence with one step in it, D-1119)
  A.JOELHO = [0.9, 0.42]; // (past this many seconds, only this much of each more)
  // how much echo beside the voice: by the room's critical distance — how far one stands from a voice when the room gives back as much as the
  // voice itself, the longer the greater the room and the drier its faces (0,057·√(V/rt)) —: a treasury full of chests is close round one, a hall
  // wide. By the duration alone, the treasury was drier than the hall, and the council, the kitchen and the banquet one room (L-2357)
  A.PERTO_ECO = [0.62, 0.3]; // (the share at a critical distance of one metre, and how fast it falls as that grows)
  // (the gains the player gives the two ways out: the place's bus and the room's echo — audio.js builds them with these, and the proofs measure by them)
  A.GANHO = { lugar: 0.55, eco: 0.85 };
  // (the energy a court's walls give back of a voice two metres off: the images of it in its four walls, each as strong as there is wall there. The
  // player makes them, irSala, by the same list)
  const BATE = A.BATE = { madeira: 0.86, barro: 0.88, pedra: 0.94 };
  A.espelhos = function (E) {
    const [w, e, n, s] = E.muros, W = Math.max(1, w[0] + e[0]), D = Math.max(1, n[0] + s[0]), beta = BATE[E.parede] || 0.92, out = []; const ex = w[0] * 0.92, ey = Math.min(n[0] * 0.92, D - 0.4), sx = Math.min(W - 0.2, ex + W * 0.09), sy = Math.min(D * 0.92, ey + 2), d0 = 2;
    const quantas = i => (i > 0 ? [i >> 1, (i + 1) >> 1] : [(1 - i) >> 1, -i >> 1]); // (how many times an image touched the first wall of its pair, and the other)
    for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) { const m = Math.abs(i) + Math.abs(j); if (!m || m > 3) continue; const [a0, a1] = quantas(i), [b0, b1] = quantas(j); const f = Math.pow(w[1], a0) * Math.pow(e[1], a1) * Math.pow(n[1], b0) * Math.pow(s[1], b1); if (!(f > 0.02)) continue;
      const X = i % 2 ? 2 * Math.ceil(i / 2) * W - sx : i * W + sx, Y = j % 2 ? 2 * Math.ceil(j / 2) * D - sy : j * D + sy, dx = X - ex, dy = Y - ey, dd = Math.max(d0, Math.hypot(dx, dy)); out.push([(dd - Math.hypot(sx - ex, sy - ey)) / 343, d0 / dd * Math.pow(beta, m) * f, dx / dd, m]); }
    return out;
  };
  const gentesEm = (b, M, i) => { let n = 0; for (const v of G.S.villagers.values()) if (v.inside === b.id) { const [x, y, lv] = A.ondeDe(v); if (A.salaEm(M, lv, (x - b.x) * TILE, (y - b.y) * TILE) === i) n++; } return n; };
  const paredesDe = z => 2 * (z.W + z.D) * z.h;
  // (under the open sky: what its walls give back, never more than a palace's court does; with no wall higher than the ear, nothing)
  const ceuDe = (z, parede) => { const muros = z.muros.map(m => [r3(m[0]), r3(m[1])]); const L = A.espelhos({ muros, parede }); let en = 0; for (const e of L) en += e[1] * e[1]; const mix = r3(Math.min(0.4, 1.2 * Math.sqrt(en))); return { muros, pre: r3(L.length ? Math.max(0.002, Math.min(...L.map(e => e[0]))) : 0), mix: mix < 0.05 ? 0 : mix, sig: mix < 0.05 ? 'ceu' : 'patio:' + parede + muros.map(m => ':' + Math.round(m[0] * 2) + '/' + Math.round(m[1] * 8)).join('') }; };
  function ecoDaSala(b, M, i, gente) {
    const z = M.salas[i], P = M.P; const dim = [r3(Math.min(z.W, z.D)), r3(Math.max(z.W, z.D))]; const piso = A.chaoDe(b, z.lv), parede = A.paredeDe(b); const nome = { b: b.id, sala: i, fn: z.fn, m2: r3(z.m2), h: r3(z.h), dim, piso, parede };
    if (z.aberta) return Object.assign(nome, { vol: 0, telhado: null, gente: gente || 0, aberto: 1, col: 0, rt: 0, tom: 5000 }, ceuDe(z, parede));
    const telhado = z.teto === 'sobrado' || z.teto === 'forro' ? 'tabua' : A.telhadoDe(b) || 'tabua'; const w = G.Atmos && G.Atmos.within ? G.Atmos.within(b) : null; const pano = w && w.pano && NOBRES[z.fn] ? (w.pano.tapecaria ? 2.4 : 0) + (w.pano.tapete ? 1.6 : 0) : 0;
    const V = z.m2 * z.h, S1 = paredesDe(z), Sf = 2 * z.m2 + S1;
    const Aa = A.ABS.chao[piso] * z.m2 + A.ABS.teto[telhado] * z.m2 + A.ABS.parede[parede] * S1 + z.mov + pano + 0.4 * z.janA + 0.5 * z.vaoA + 0.0032 * V + A.ABS.gente * (gente || 0);
    const seco = 0.161 * V / Math.max(0.5, Aa), J = A.JOELHO; const rt = G.clamp(seco > J[0] ? J[0] + (seco - J[0]) * J[1] : seco, 0.25, 2);
    const tom = Math.round(G.clamp(8600 - 26000 * Aa / Sf, 2500, 7500) / 250) * 250; const pre = G.clamp(2 * Math.min(dim[0] / 2, z.h / 2, 3) / 343, 0.004, 0.03);
    const mix = r3(G.clamp(A.PERTO_ECO[0] * Math.pow(0.057 * Math.sqrt(V / rt), -A.PERTO_ECO[1]), 0.4, 0.8));
    return Object.assign(nome, { vol: r3(V), telhado, gente: gente || 0, col: z.col, rt: r3(rt), seco: r3(seco), pre: r3(pre), tom, mix, sig: `s${Math.round(rt * 20)}:${tom}:${Math.round(dim[0] * 2)}:${Math.round(dim[1] * 2)}:${Math.round(z.h * 2)}:${z.col ? 1 : 0}` });
  }
  // the ear in a building of rooms: the air it is in (s0), and the best way from it to every other — over the doors, each as it stands now
  // (In.doorState), the leaf of each shut one a loss, and every metre. Outside (fora: the building near whose door it is), from the street in
  // by its outer doors. Null where the building is one air only
  // On a flight of stairs (ear.lance) the ear is on its way from one storey to the other: it hears as from the foot and as from the top, the one
  // giving way to the other step by step (A.entre) — it held to the storey below to the last step, and the whole of the one above came at once, 24 dB: L-2356
  A.rotas = function (ear, fora) {
    const b = fora || (ear.dentro ? G.S.buildings.get(ear.dentro) : null); const M = A.mapaDe(b); if (!M || (M.salas.length < 2 && !fora)) return null;
    const la = !fora && ear.lance ? M.pas.find(k => k.escada && k.st === ear.lance.s) : null;
    if (la) { const em = e => { const i = Object.assign({}, ear, { x: b.x + la.p[e][0] / TILE, y: b.y + la.p[e][1] / TILE, lv: M.salas[la.l[e]].lv, lance: null, era: null }); const R = A.rotas(i); R.ear = i; return R; }; const dois = [em(0), em(1)]; return Object.assign({}, dois[ear.lance.u < 0.5 ? 0 : 1], { dois, u: ear.lance.u, ear: null }); }
    const x = (ear.x - b.x) * TILE, y = (ear.y - b.y) * TILE; let s0 = fora ? -1 : A.salaEm(M, ear.lv, x, y);
    // (a body going to and fro on a threshold stays in the room it was in till it is a foot nearer the other: ear.era)
    if (ear.era && ear.era[0] === b.id && ear.era[1] !== s0 && !fora) { const longe = q => { let d = Infinity; if (q) for (const i of q.cod) { const m = M.P.rooms[i]; if (m.lv !== (ear.lv || 0)) continue; const c = caixa(m); d = Math.min(d, Math.hypot(Math.max(c[0] - x, 0, x - c[2]), Math.max(c[1] - y, 0, y - c[3]))); } return d; };
      const z = M.salas[ear.era[1]]; if (longe(z) - (s0 >= 0 ? longe(M.salas[s0]) : 0) < 0.3) s0 = z.i; } const n = M.pas.length * 2; const In = G.Interiors;
    const R = { b, M, x, y, lv: ear.lv || 0, s0, unica: s0 >= 0 && M.unica === s0, len: new Float64Array(n).fill(Infinity), perda: new Float64Array(n), ab: new Float64Array(n), passo: new Float64Array(n), prim: new Int16Array(n).fill(-1), seg: new Array(n).fill(null) };
    const folha = M.pas.map(() => null); const passa = j => folha[j] || (folha[j] = (() => { const k = M.pas[j]; if (k.folha === 'vao') return A.FOLHA.vao; const st = k.porta >= 0 ? In.doorState(b, k.porta) : null; return st && (st.state === 'aberta' || st.state === 'arrombada') ? A.FOLHA.vao : A.FOLHA[k.folha]; })());
    R.solta = j => passa(j)[0]; // (how much of a sound the leaf of a passage lets by, as it stands now)
    const custo = new Float64Array(n).fill(Infinity), feito = new Uint8Array(n); const PESO = 8; // (a loss of e is worth so many metres of way)
    // (each doorway more, a little lost — as one leaves the one before it behind, m metres back: so that passing one is no step in what is heard)
    const VAO = m => 1 - 0.3 * Math.min(1, m / 2);
    const toma = (e, len, perda, ab, passo, prim, seg) => { const j = e >> 1, F = passa(j); const p = perda * F[0]; if (p < 0.002 || len > 80) return; const c = len - PESO * Math.log(p * passo); if (c >= custo[e]) return; custo[e] = c; R.len[e] = len; R.perda[e] = p; R.ab[e] = 1 - (1 - ab) * (1 - F[1]); R.passo[e] = passo; R.prim[e] = prim < 0 ? e : prim; R.seg[e] = seg; };
    M.pas.forEach((k, j) => { const i = k.l[0] === s0 ? 0 : k.l[1] === s0 ? 1 : -1; if (i < 0 || k.l[1 - i] < 0) return; const m = Math.hypot(k.p[i][0] - x, k.p[i][1] - y); toma(2 * j + 1 - i, m + k.len, 1, 0, VAO(m), -1, null); });
    for (;;) { let e = -1, c = Infinity; for (let k = 0; k < n; k++) if (!feito[k] && custo[k] < c) { c = custo[k]; e = k; } if (e < 0) break; feito[e] = 1; for (const [t2, m] of M.segue[e]) if (!feito[t2]) toma(t2, R.len[e] + m, R.perda[e], R.ab[e], R.passo[e] * VAO(m), R.prim[e], R.seg[e] || M.pas[t2 >> 1].p[1 - (t2 & 1)]); }
    return R;
  };
  // how a point of the building sounds to that ear: in its own air, near (A.perto); in another, by the door it comes through — as far as the
  // way is long, less for every doorway not in line with it, duller for the leaf and the corner, and from the side of THAT DOOR —, or, where
  // that is louder, through the wall or the floor, faint and dull (pisada: a foot on the boards overhead, struck on the wood itself)
  // (half way between two hearings of one sound, u of the way: so many dB a step)
  A.entre = function (h, k, u) {
    const a = Math.max(0.004, h.gain), e = Math.max(0.004, k.gain), g = a * Math.pow(e / a, u); if (u <= 0) return h; if (u >= 1) return k; const ab = q => (q.abafa !== undefined ? q.abafa : q.muf ? 0.65 : 0), abafa = r3(ab(h) + (ab(k) - ab(h)) * u); const um = q => (q.umido === undefined ? 1 : q.umido);
    const o = { d: r3(h.d + (k.d - h.d) * u), gain: g < 0.006 ? 0 : r3(g), pan: r3(h.pan + (k.pan - h.pan) * u), muf: abafa > 0.5 ? 1 : 0, abafa, umido: r3(um(h) + (um(k) - um(h)) * u) }; const p = u < 0.5 ? h : k; if (p.sala) o.sala = p.sala; if (p.via !== undefined) o.via = p.via; return o;
  };
  A.porDentro = function (ear, R, x, y, lv, alc, pisada) {
    if (R.dois) return A.entre(A.porDentro(R.dois[0].ear, R.dois[0], x, y, lv, alc, pisada), A.porDentro(R.dois[1].ear, R.dois[1], x, y, lv, alc, pisada), R.u);
    const M = R.M, bx = R.b.x, by = R.b.y; const lx = (x - bx) * TILE, ly = (y - by) * TILE; const i = A.salaEm(M, lv, lx, ly);
    // (across a great room the air of it holds the sound up: never less than a wall would let out to the street — A.WALL —, L-2358)
    if (i === R.s0) { const h = A.perto(ear, x, y, alc); if (!R.unica) { h.umido = r3(G.clamp(h.d * TILE / 4, 0.5, 2)); h.gain = Math.max(h.gain, r3(A.hear(ear, x, y, ear.dentro, alc).gain * (A.WALL + 0.02))); } return h; }
    const reach = ear.r * (alc || 1) * TILE; const alcanca = d => (d >= reach ? 0 : (1 - d / reach) * (1 - d / reach) * ear.k * G.clamp(A.NEAR / Math.max(A.NEAR, d), 0.3, 1));
    const z = M.salas[i], z0 = R.s0 >= 0 ? M.salas[R.s0] : null; const dy = z0 ? Math.abs(z.y - z0.y) : 0; const reta = Math.hypot(lx - R.x, ly - R.y, dy);
    // (by the two best of its ways, their strengths together: from between two doors one hears by both, and neither takes over from the other in a step)
    let g1 = 0, ab1 = 0, ax = lx, ay = ly, via = -1, dv = reta; let m1 = -1, m2 = -1, c1 = Infinity, c2 = Infinity, l1 = 0, l2 = 0;
    for (const e of z.ent) { if (R.len[e] === Infinity) continue; const K = M.pas[e >> 1], p = K.p[e & 1]; const len = R.len[e] + Math.hypot(p[0] - lx, p[1] - ly); const c = len - 8 * Math.log(R.perda[e]); if (c < c1) { m2 = m1; c2 = c1; l2 = l1; m1 = e; c1 = c; l1 = len; } else if (c < c2) { m2 = e; c2 = c; l2 = len; } }
    const vem = (e, ml) => {
      const e1 = R.prim[e], K = M.pas[e1 >> 1], p = K.p[1 - (e1 & 1)]; const d1 = Math.hypot(p[0] - R.x, p[1] - R.y), perto = Math.min(1, d1 / 1.5); const volta = Math.max(0, ml - reta);
      // (round a corner: a doorway in line with the ear lets all by; one at its back, two fifths)
      const g = alcanca(ml) * R.perda[e] * (0.4 + 0.6 * Math.exp(-volta / 2.5)) * R.passo[e]; const s2 = R.seg[e] || [lx, ly]; return { g, ab: 1 - (1 - R.ab[e]) * (1 - 0.35 * (1 - Math.exp(-volta / 3))), x: s2[0] + (p[0] - s2[0]) * perto, y: s2[1] + (p[1] - s2[1]) * perto, via: K.porta, ml };
    };
    if (m1 >= 0) {
      let h = vem(m1, l1); const k = m2 >= 0 ? vem(m2, l2) : null; if (k && k.g > 0 && h.g + k.g > 0) { const w = k.g * k.g / (h.g * h.g + k.g * k.g); const q = w > 0.5 ? k : h; h = { g: Math.sqrt(h.g * h.g + k.g * k.g), ab: h.ab + (k.ab - h.ab) * w, x: h.x + (k.x - h.x) * w, y: h.y + (k.y - h.y) * w, via: q.via, ml: h.ml + (k.ml - h.ml) * w }; }
      g1 = h.g; ab1 = h.ab; ax = h.x; ay = h.y; via = h.via; dv = h.ml;
    }
    // (through: one wall between two rooms side by side, two past that; a floor for each storey, and beside the room below it a wall too, as far as one is from under it)
    let g2 = 0, tx = lx, ty = ly, td = reta; if (z0) {
      const m = A.MURO[A.paredeDe(R.b)] || 0.05; const longe = q => Math.max(0, z.r[0] - q.r[2], q.r[0] - z.r[2], z.r[1] - q.r[3], q.r[1] - z.r[3]);
      const piso = (q, qx, qy) => { const k = pisada && z.lv === q.lv + 1 ? A.PISADA : Math.pow(A.SOBRADO, Math.max(1, Math.abs(z.lv - q.lv))), gap = longe(q); if (gap <= 0.05) return k; const e = Math.hypot(Math.max(z.r[0] - qx, 0, qx - z.r[2]), Math.max(z.r[1] - qy, 0, qy - z.r[3])); return k * Math.pow(m, G.clamp(e - Math.min(gap, 0.8), 0, gap > 0.8 ? 2 : 1)); };
      if (z.lv === z0.lv) g2 = alcanca(reta) * (longe(z0) > 0.8 ? m * m : m);
      else { g2 = alcanca(reta) * piso(z0, R.x, R.y);
        // (or down into a room of this storey, and in by the doors that lead there — the room next door, the kitchen past the gallery: from both sides of a threshold the same, however
        // many doors further the room under it is, L-2480)
        for (let e = 0; e < R.len.length; e++) { if (R.len[e] === Infinity) continue; const K = M.pas[e >> 1], q = M.salas[K.l[e & 1]]; if (!q || q === z0 || q.lv !== z0.lv || K.escada) continue; const p = K.p[e & 1], ml = R.len[e] + Math.hypot(p[0] - lx, p[1] - ly, dy), g = alcanca(ml) * piso(q, p[0], p[1]) * R.perda[e] * R.passo[e];
          if (g > g2) { const e1 = R.prim[e], p1 = M.pas[e1 >> 1].p[1 - (e1 & 1)], s2 = R.seg[e] || [lx, ly], perto = Math.min(1, Math.hypot(p1[0] - R.x, p1[1] - R.y) / 1.5); g2 = g; tx = s2[0] + (p1[0] - s2[0]) * perto; ty = s2[1] + (p1[1] - s2[1]) * perto; td = ml; } } }
    }
    const e1 = g1 * g1, e2 = g2 * g2, som = e1 + e2; if (!(som > 0)) return { d: r3(dv / TILE), gain: 0, pan: 0, muf: 1, abafa: 1, sala: R.b.id };
    const u = e1 / som; const px = (ax * u + tx * (1 - u) - R.x) / TILE, py = (ay * u + ty * (1 - u) - R.y) / TILE; const dd = Math.hypot(px, py); const lat = ear.rx === null ? 0 : px * ear.rx + py * ear.ry; const abafa = r3(ab1 * u + 0.92 * (1 - u));
    return { d: r3((dv * u + td * (1 - u)) / TILE), gain: r3(Math.sqrt(som)), pan: r3(dd < 1e-6 ? 0 : G.clamp(lat / Math.max(dd, 0.35), -1, 1)), muf: abafa > 0.5 ? 1 : 0, abafa, sala: R.b.id, umido: 1.2, via: u > 0.5 ? via : -2 };
  };
  // the floor under a foot in a room of a building of rooms: a mat or a carpet of the plan where it lies, else the floor the 3D lays
  A.pisoEm = function (b, lv, x, y) {
    const P = G.Interiors && G.Interiors.ready && G.Interiors.ready(b) ? G.Interiors.plan(b) : null; const lx = (x - b.x) * TILE, ly = (y - b.y) * TILE;
    if (P) for (const it of P.items) if (it.lv === (lv || 0) && /^(esteira|tapete)/.test(it.kind) && it.r && lx > it.r[0] && lx < it.r[2] && ly > it.r[1] && ly < it.r[3]) return 'pano';
    return A.PASSO[A.chaoDe(b, lv)] || 'terra';
  };
  // ------------------------------ what a room of a use sounds like, beyond gestures and fires (A4, D-1115) ------------------------------
  // THE DOOR FOR THE WAVES: A.salaDe(uso, fn) — fn(c) says the sources the pieces and the people of a building of that use make: a list of
  //   { k (its own name in the building), s (a sound of the library or an engine), x, y (metres of the lot), lv, v (0 to 1), alc (of the
  //     ear's reach), q, cada, de: { v } (who makes it; the building is added), … (what the sound takes: n, mat, piso, forca, tipo) }
  // c = { b, P (the plan), M (its airs: A.mapaDe), quem: [{ v, x, y, lv, sala }] (who is awake in it, where the plan has them), sala (the air
  // of the ear, -1 from the street), fora }. Pure as the scene: it reads and says — no write, no chance —, and every source has its owner: a
  // piece of the plan, a person at it. One with no building's piece nor person, or no number, is refused and counted (A.salaErr)
  const DAS_SALAS = new Map(); A.salaErr = {};
  A.salaDe = (uso, fn) => { DAS_SALAS.set(uso, (DAS_SALAS.get(uso) || []).concat(fn)); };
  A.salaDe.desfaz = (uso, L) => { if (L && L.length) DAS_SALAS.set(uso, L); else DAS_SALAS.delete(uso); }; // (the proofs' own: a use back as it was)
  A.salasDe = uso => DAS_SALAS.get(uso) || NADA;
  const usoDe = b => { const T = G.Interiors && G.Interiors.TYPES && b && b.ip ? G.Interiors.TYPES[b.ip.t] : null; return T ? T.use : null; };
  // the pieces that sound by themselves, wherever a plan has one: the fountain (the running water of a court — standing, not in ruins)
  A.PECA = { fonte: { s: 'fonte', v: 0.35, alc: 0.8, tipo: 'agua' } };
  // the palace (and the chief's hall): the murmur of those who stand and wait on an audience — the errand of the court itself, as many as are
  // there, hushed when who rules is on the throne
  const corte = c => {
    const out = []; const grupo = new Map(); let rei = -1;
    for (const e of c.quem) { const k = e.v.task; if (!k || k.kind !== 'audiencia' || k.b !== c.b.id || !k.st) continue; if (k.throne) { rei = e.sala; continue; } let L = grupo.get(e.sala); if (!L) grupo.set(e.sala, L = []); L.push(e); }
    for (const [i, L] of grupo) { if (L.length < 3) continue; const n = L.length; let x = 0, y = 0; for (const e of L) { x += e.x; y += e.y; } const baixo = rei === i ? 0.28 : 1;
      const o = L.slice().sort((p, k) => p.v.id - k.v.id)[0]; out.push({ k: 'corte' + i, tipo: 'corte', s: 'murmur', q: 'leito', cada: 1.6, x: x / n, y: y / n, lv: o.lv, v: Math.min(0.26, 0.08 + 0.012 * n) * baixo, alc: 0.7, de: { v: o.v.id }, n, fala: Math.max(2, Math.round(n * 0.3 * (rei === i ? 0.5 : 1))), bebado: 0, forca: n * 0.3, povo: ((G.Fac && G.Fac.ofV ? G.Fac.ofV(o.v) : null) || NONE).civ || estilo(c.b), luto: 0, festa: 0 }); }
    return out;
  };
  A.salaDe('palacio', corte); A.salaDe('paco', corte);
  // the acts of the court (the frontiers of the palace give them; only where A.ATO has no line of theirs): the herald's staff on the floor three
  // times — the audience opened by one who holds it —, the guard's beat, who goes out backwards, the trays, the hours called from the tower
  const CORTE_ATO = {
    anunciar: { s: 'bastao', q: 'contato', em: 0.3, v: 0.85, alc: 1.7, piso: 1 }, 'passar-ronda': { s: 'passo', q: 'curso', cada: 0.56, v: 0.4, alc: 0.8, piso: 1 },
    'sair-de-costas': { s: 'passo', q: 'curso', cada: 0.8, v: 0.25, alc: 0.5, piso: 1 }, prostrar: { s: 'pano', q: 'contato', em: 0.5, v: 0.3, alc: 0.4 }, bandeja: { s: 'canecas', q: 'contato', em: 0.5, v: 0.3, alc: 0.5, mat: 1 },
    'toque-horas': v => { const k = A.instrumentoDe(v); return k === 'concha' ? { s: 'concha', q: 'contato', em: 0.4, v: 1, alc: 3 } : k === 'tambor' || k === 'huehuetl' ? { s: 'horas', q: 'contato', em: 0.4, v: 0.9, alc: 2.4 } : still('sem a concha nem o tambor, não há hora que se toque'); },
    posto: still('o guarda no posto fica calado e de pé'), reclinar: still('quem se reclina no leito não soa'), 'esperar-vez': still('quem espera a vez espera calado: o burburinho é da sala'), depor: { s: 'voz', q: 'curso', cada: 1.7, v: 0.5, alc: 0.9 }, julgar: { s: 'voz', q: 'curso', cada: 2.2, v: 0.6, alc: 1.1 },
  };
  A.CORTE_ATO = CORTE_ATO; for (const k in CORTE_ATO) if (!A.ATO[k]) A.ATO[k] = CORTE_ATO[k];
  // (what one writes with, by the people: the reed on papyrus, the stylus on wax, the knife on the stave, the brush on the bark paper)
  A.ESCRITA = { egipcio: 'calamo', grego: 'calamo', romano: 'estilete', classico: 'estilete', nordico: 'faca', asteca: 'pincel' };
  // the talk of a room: who is awake in it and talking now — at a table with company (the pose of the talk), or in an act of the
  // tongue —, how drunk they are (G.Atmos.drunk) and the people whose tongue it is (the timbre; no words). Nobody talking: silence
  A.FALA = new Set(['sittalk', 'talk', 'chat', 'argue', 'laugh', 'tell', 'question', 'greet', 'insult', 'threaten', 'refuse', 'accept', 'agree', 'disagree', 'story', 'brinde', 'jogo-ossos', 'cantar-junto']);
  A.falando = v => !v.sleeping && (A.FALA.has(v.act) || !!(v.task && v.task.pose === 'sittalk'));
  // (the tongue is of who talks — the people most of them are of —, never the building's style: an Egyptian-built tavern in a town of
  // the north talks in the north's voice)
  // (and, of the fourth wave: the mourners in the room — luto, the share of them —, and a feast in it — the hall fuller and louder:
  // festa —, D-890, D-892)
  A.vozesDe = function (b, quem) {
    let fala = 0, beb = 0, dor = 0, n = 0; const civ = {}; let povo = null, pn = 0;
    for (const v of quem || NADA) { if (v.inside !== b.id || v.sleeping) continue; n++; if (LUTO[v.act]) dor++;
      if (A.falando(v)) { fala++; beb += Math.min(1, A.ebrioDe(v)); const c = (G.Fac && G.Fac.ofV ? (G.Fac.ofV(v) || NONE).civ : null) || 'classico'; civ[c] = (civ[c] || 0) + 1; if (civ[c] > pn || (civ[c] === pn && c < povo)) { pn = civ[c]; povo = c; } } }
    const bebado = fala ? r3(beb / fala) : 0; const festa = A.festaDe(b) ? 1 : 0;
    return { fala, bebado, forca: r3(fala * (1 + 0.6 * bebado) * (festa ? 1.25 : 1)), povo: povo || estilo(b), luto: n ? r3(dor / n) : 0, festa };
  };
  A.ROOM_R = 6; // (tiles: as far as a room's own sounds carry out of it — the tavern is heard near, from the street and from the god's eye)
  // the pulse of a people's music (the meter and the pace of its dances: the Greek's seven of the kalamatianós, the north's three, the
  // Egyptian's maqsum, the Aztec's drum) — the pulse the player plays the tune on and the room claps, dances and sings to. The pulse is
  // the world's: it counts from the set's start (the musician's own clock, t.mw) in the world's seconds of a pulse (periodo: the pace
  // of the body, Space.TIME — what the 3D's clap can follow too). Pure
  A.RITMO = { classico: { bpm: 100, ciclo: [1, 0, 0.5, 0] }, grego: { bpm: 132, ciclo: [1, 0, 0, 0.6, 0, 0.6, 0] }, nordico: { bpm: 88, ciclo: [1, 0, 0] },
    egipcio: { bpm: 100, ciclo: [1, 0.5, 0, 0.5, 1, 0, 0.5, 0] }, asteca: { bpm: 116, ciclo: [1, 0, 0.6, 0, 1, 0, 0.6, 0.6] }, romano: { bpm: 108, ciclo: [1, 0, 0.5, 0] } };
  A.compasso = function (v) {
    const m = povo(v); const R = A.RITMO[m.civ] || A.RITMO.classico; const T = (G.Space && G.Space.TIME) || 0.27; const t = v && v.task;
    return { de: v ? v.id : 0, civ: m.civ, era: m.era, bpm: R.bpm, ciclo: R.ciclo, periodo: r3(60 / R.bpm * T), t0: t && Number.isFinite(t.mw) ? t.mw : 0, notas: m.notas, timbre: m.timbre };
  };
  // (the instruments there is a sound for: the world has the lyre and the drum in a hand and the harp on a floor; the double pipe, the sistrum, the
  // conch and the upright drum are ready for the front that makes them, with their stuff — nada vem do nada)
  A.INSTRUMENTO = { lira: 1, tambor: 1, harpa: 1, aulos: 1, sistro: 1, concha: 1, huehuetl: 1 };
  // the instrument in the hands of who plays (the kit's, G.Inv.held — the lyre, the drum, of what the people had: D-764), or none: one sings
  A.instrumentoDe = function (v) {
    const I = G.Inv, It = G.Itens; const k = I && I.held ? I.held(v).mao : null; const d = k && It && It.def ? It.def(k) : null;
    if (d && A.INSTRUMENTO[d.kind]) return d.kind;
    // (one at a harp of the plan plays it: the piece is the instrument)
    if (v && v.act === 'play' && v.inside > 0 && G.Interiors && G.Interiors.placeOf) { const pl = G.Interiors.placeOf(v); if (pl && pl.it && pl.it.kind === 'harpa') return 'harpa'; }
    return null;
  };
  // the thing in the hand — { kind, mat } — and its material as it sounds: the cup's (the kit's: the clay of a people that had the potter's
  // ware, else turned wood; a metal one), the dice's (bone of the slaughter or the hunt, or wood: T4), the tablets of a people's cards
  // (papyrus, amate, wood, wax, clay: T5)
  A.coisaDe = v => { const I = G.Inv, It = G.Itens; const k = I && I.held ? I.held(v).mao : null; const d = k && It && It.def ? It.def(k) : null; return k ? { kind: (d && d.kind) || String(k).split('.')[0], mat: (d && d.mat) || String(k).split('.')[1] || null } : null; };
  const JOGO = { dados: { osso: 'osso', madeira: 'madeira' }, baralho: { papiro: 'papiro', amate: 'papiro', madeira: 'madeira', cera: 'cera', barro: 'barro' } };
  const matDe = v => { const c = A.coisaDe(v); const m = c && c.mat; if (c && JOGO[c.kind]) return JOGO[c.kind][m] || 'madeira'; return m === 'barro' || m === 'madeira' ? m : m ? 'metal' : 'madeira'; };
  // how drunk one is (0 to about 1,5): the drink the T2 counts (v.ebrio), or the tavern's own of before (G.Atmos.drunk) — the slurred
  // voice from 0,5, the hiccup from 0,8 (D-891)
  A.ebrioDe = v => Math.max(Number.isFinite(v && v.ebrio) ? v.ebrio : 0, G.Atmos && G.Atmos.drunk ? G.Atmos.drunk(v) : 0);
  A.SOLUCO = 0.8;
  // a feast in a building (T1's b.festa: the reason, the day it ends, the bards): on while it is there and its day not past (D-890)
  A.festaDe = b => { const f = b && b.festa; return f && !(Number.isFinite(f.ate) && f.ate < G.S.day) ? f : null; };
  // (the acts of a crowd: many in a room cheering are one cheer of the room, as loud as how many — the viva, the crowd at a match)
  A.CORO = { cheer: 'viva', joy: 'viva', torcer: 'torcida' };
  // (the mourners of a room: their grief hushes the talk and the laughter — «o luto calado», D-892)
  const LUTO = { mourn: 1, weep: 1, weepk: 1, sad: 1 };
  // the door an act at a door is at (the one forcing it): the building of its errand, else the plan's way in within a tile and a half
  const portaDe = v => {
    const In = G.Interiors, S = G.S; if (!In || !In.ready) return null; const t = v.task;
    const cands = []; if (t && Number.isInteger(t.id) && S.buildings.has(t.id)) cands.push(S.buildings.get(t.id));
    const X = Math.floor(v.x), Y = Math.floor(v.y); for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) { const W = G.W; if (!W.inb(X + dx, Y + dy)) continue; const id = S.occ[W.idx(X + dx, Y + dy)]; const b = id ? S.buildings.get(id) : null; if (b && !cands.includes(b)) cands.push(b); }
    // (the errand's door within three tiles; else the nearest way in within a tile and a half)
    let best = null, bd = 1e9;
    for (const b of cands) { if (!b.ip || !In.ready(b)) continue; const P = In.plan(b); const e = P && P.entrance; if (!e || !(e.door >= 0)) continue; const ex = b.x + e.x / TILE, ey = b.y + e.z / TILE; const d = Math.hypot(ex - v.x, ey - v.y);
      const mine = !!(t && t.id === b.id && d < 3); if (mine || (d < 1.5 && d < bd)) { bd = mine ? -1 : d; best = { b, e, ex, ey }; if (mine) break; } }
    if (!best) return null; const st = In.doorState(best.b, best.e.door); return { b: best.b.id, door: best.e.door, x: best.ex, y: best.ey, state: st ? st.state : 'fechada' };
  };
  // the rain on a building's roof: the sky's, or a cloud's over it (as the ear has it: audio.js)
  const chuvaEm = (x, y) => { const S = G.S; const N = G.Nature; return r3(Math.max((S.weather && S.weather.rain) || 0, N && N.rainAt ? N.rainAt(x, y) * 0.8 : 0)); };
  // (how loud each fire of a plan crackles: the long fire of the north's hall, the hearth, a stove's covered fire)
  A.FOGO = { 'fogo-comprido': 1.2, 'lar-redondo': 1.2, lar: 1, lareira: 0.9, 'fogo-chao': 0.9, braseiro: 0.6, fogao: 0.7, 'fogao-comal': 0.6, forno: 0.5, 'forno-barro': 0.55, fogareiro: 0.45 };
  A.BRASA = { 'braseiro-estado': 0.2 }; // (a bed of coals ticks and breathes, it does not roar: how loud it is, whatever its size)
  A.LEITO = { 'braseiro-estado': 1, 'fogo-comprido': 1, 'lar-redondo': 1 }; // (the wide fires of a seat, with their own wood: G.Luz3D.LEITO, G.Atmos.luzPeca)
  // (the leaf by its make: what it sounds like opening and shutting — the light one of a bedchamber, the two great ones of a hall, the iron-bound
  // one of the treasury with its lock —, for the source of a door and for the player, A.porta)
  A.SOM_PORTA = { leve: ['portaLeve', 'portaLeveFecha'], porta: ['porta', 'portaFecha'], nobre: ['portaGrande', 'portaGrandeFecha'], tesouro: ['portaForte', 'portaForteFecha'], cortina: ['pano', 'pano'], vao: null };
  const somDaPorta = (o, P, id) => { const S2 = A.SOM_PORTA[A.folhaDe(P, P.doors[id])]; if (S2) { o.s = S2[0]; o.fecha = S2[1]; } };
  // (the sound of one leaf turning now — como: abre, fecha, tranca —, for the player's A.porta: a source like the scene's, of that door)
  A.somDePorta = function (ear, b, id, como) {
    const In = G.Interiors; const P = b && b.ip && In && In.ready && In.ready(b) ? In.plan(b) : null; const d = P && P.doors[id], w = d && P.walls[d.wall]; if (!w || !w.a) return null;
    const n = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, x = b.x + (w.a[0] + (w.b[0] - w.a[0]) * d.at / n) / TILE, y = b.y + (w.a[1] + (w.b[1] - w.a[1]) * d.at / n) / TILE; const M = A.mapaDe(b), R = ear.dentro === b.id && !ear.ug ? A.rotas(ear) : null;
    // (a door is in both its rooms: from either, the ear is before it)
    let h; const K = R && R.M.pas.find(k => k.porta === id); if (ear.dentro === b.id) { if (K && !K.l.includes(R.s0)) h = A.porDentro(ear, R, x, y, w.lv, A.ROOM_R / ear.r); else { h = A.perto(ear, x, y, A.ROOM_R / ear.r); h.sala = b.id; } } else h = A.hear(ear, x, y, 0, A.ROOM_R / ear.r);
    const F = M && M.salas.length > 1 && M.unica < 0 ? A.folhaDe(P, d) : 'porta'; const S2 = A.SOM_PORTA[F] || A.SOM_PORTA.porta; const o = { k: 'p' + b.id + ':' + id, tipo: 'porta', s: como === 'tranca' ? 'fechadura' : como === 'abre' ? S2[0] : S2[1], de: { b: b.id }, x: r3(x), y: r3(y), tom: 1, d: h.d, gain: r3(h.gain * 0.6), pan: h.pan, muf: h.muf }; if (h.sala) o.sala = h.sala; if (h.abafa !== undefined) o.abafa = h.abafa; if (h.umido !== undefined) o.umido = h.umido; return o;
  };
  // (the building of rooms nearest an ear in the street, within a room's reach: by the lots about it)
  const casaPerto = ear => { const S = G.S, N = G.N, X = Math.floor(ear.x), Y = Math.floor(ear.y); let best = null, bd = Infinity; const n = 3; for (let y = Math.max(0, Y - n); y <= Math.min(N - 1, Y + n); y++) for (let x = Math.max(0, X - n); x <= Math.min(N - 1, X + n); x++) { const id = S.occ[y * N + x]; if (!id || (best && best.id === id)) continue; const b = S.buildings.get(id); if (!b || !(b.w >= 4) || !closed(b)) continue; const M = A.mapaDe(b); if (!M || M.unica >= 0) continue; const dd = Math.hypot(x + 0.5 - ear.x, y + 0.5 - ear.y); if (dd < bd) { bd = dd; best = b; } } return best; };
  // a door shut: who passes makes it swing — but the door that stands open by its own rule (the tavern in its hours, the workshop by
  // day with its worker in) swings for nobody: the feet only cross its threshold
  const ficaAberta = (b, quem) => {
    const In = G.Interiors; const T = In && In.TYPES ? In.TYPES[b.ip.t] : null; if (!T) return false;
    if (T.use === 'taverna') return !!(G.Taverna && G.Taverna.aberta && G.Taverna.aberta(b));
    return !!(T.open && !(G.isNight && G.isNight()) && (quem || NADA).some(v => v.job === b.id && v.inside === b.id));
  };

  // ------------------------------ the scene ------------------------------
  // what would sound now for this ear: the sources (each with what it is of — a person, a building and its operation, a
  // ship, a beast —, its sound, how loud, which side, how muffled), the quarter's bed, the people about, the music's people
  A.scene = function (ear) {
    const S = G.S; if (!S || !ear) return null;
    const U = G.Urban; const q = U && U.at ? U.at(ear.x, ear.y) : null; const night = G.isNight ? G.isNight() : false;
    const all = []; const count = {}; const far = {}; let gente = 0;
    // (whose quarter a pair of hands is: where it stands; on a patch of ground no town has, its work's — the building of its
    // operation, where the work is noted (G.Urban.noteB). Lêda heaving a crate of the quay of Corinto, in the metropole of the
    // generation 26, stood beside the quay a hand off the town's last patch, and the port's bed counted no hands while she
    // worked: L-817)
    const handsQ = v => { const at = U.at(v.x, v.y); if (at) return at; const op = opOf(v.task || NONE); const b = op && op.at ? S.buildings.get(op.at) : null; return b ? U.at(b.x + (b.w || 1) / 2, b.y + (b.h || 1) / 2) : null; };
    const push = (o, h, L) => { o.d = h.d; o.gain = r3(h.gain * L.v); o.pan = h.pan; o.muf = h.muf; if (h.sala) o.sala = h.sala; if (h.abafa !== undefined) o.abafa = h.abafa; if (h.umido !== undefined) o.umido = h.umido; if (h.via !== undefined) o.via = h.via; if (o.gain >= A.MIN) all.push(o); return o.gain >= A.MIN; };
    // (the ear in a building of rooms, A4: the ways from its room to the others — A.rotas —; from the street or another building, the walls as
    // always — but in an open court, no roof between; and in a room with neither a window nor a door to the street, next to nothing)
    const R = ear.dentro && !ear.ug ? A.rotas(ear) : null; const z0 = R && !R.unica ? R.M.salas[R.s0] : null;
    // (what of the street an air lets in: under the open sky, all that its walls do not cut; in a room with neither a window nor a door to it, next
    // to nothing — and in any other, less than a house of one room: there is a whole building about it. On a flight, between the two: A.entre)
    const ar = (e, q) => { const z = q && !q.unica ? q.M.salas[q.s0] : null; return { e, z, alto: z && z.aberta ? Object.assign({}, e, { dentro: 0 }) : e, cega: !!z && !z.aberta && !z.jan && !z.fora.length }; }; const ares = R && R.dois ? R.dois.map(q => ar(q.ear, q)) : [ar(ear, R)];
    const chega = (a, x, y, d, alc) => { const h = A.hear(a.alto, x, y, d, alc); if (a.cega) { h.gain = r3(h.gain * 0.2); h.abafa = 1; } else if (a.alto !== a.e) { const c = a.z.cerco; h.gain = r3(h.gain * (1 - 0.5 * c)); if (c > 0.05) h.abafa = r3(h.muf ? 0.75 : 0.45 * c); } else if (a.z) { h.gain = r3(h.gain * 0.4); h.abafa = 0.8; } return h; };
    const deFora = (x, y, d, alc) => (ares.length > 1 ? A.entre(chega(ares[0], x, y, d, alc), chega(ares[1], x, y, d, alc), R.u) : chega(ares[0], x, y, d, alc));
    // (from the street, the building of rooms close by: its court over the wall and by its gate — open, it lets the court out by its side: L-2358)
    const casa = !ear.dentro && !ear.ug && G.Interiors && G.Interiors.ready ? casaPerto(ear) : null, Rc = casa ? A.rotas(ear, casa) : null;
    const daRua = (x, y, lv, alc, pis) => { const h = A.porDentro(ear, Rc, x, y, lv, alc, pis), m = A.hear(ear, x, y, casa.id, alc); m.gain = r3(m.gain * G.clamp(A.NEAR / Math.max(A.NEAR, m.d * TILE), 0.3, 1)); const g = Math.hypot(h.gain, m.gain); if (!(g > 0)) return m; const w = h.gain * h.gain / (g * g), abafa = r3(h.abafa * w + 0.65 * (1 - w)); return { d: r3(h.d * w + m.d * (1 - w)), gain: r3(g), pan: r3(h.pan * w + m.pan * (1 - w)), muf: abafa > 0.5 ? 1 : 0, abafa }; };
    const ouve = (x, y, lv, sin, alc, alcFora, pis) => (ear.dentro && sin === ear.dentro ? (R ? A.porDentro(ear, R, x, y, lv, alc, pis) : A.perto(ear, x, y, alc)) : casa && sin === casa.id ? daRua(x, y, lv, alcFora === undefined ? alc : alcFora, pis) : deFora(x, y, sin, alcFora === undefined ? alc : alcFora));
    const eu = ear.modo === 'corpo' && S.avatar ? S.avatar.id : 0; let conversa = 0;
    // (who is awake inside each building, and who is passing a way in: the rooms' own counts, P9)
    const dentro = new Map(), passam = []; const In = G.Interiors; const At = G.Atmos;
    // (who plays in each building now — the musician of the night, the bards of a feast — is one band (D-890): its order the feast's bards
    // first, then the musician of the day, then by id; its leader the first, whose pulse the band and the room's claps, dance and song go to)
    const banda = new Map();
    for (const v of S.villagers.values()) if (v.act === 'play' && v.inside > 0 && !v.sleeping && !v.aboard) { let L0 = banda.get(v.inside); if (!L0) banda.set(v.inside, L0 = []); L0.push(v); }
    for (const [bid, L0] of banda) { const bb = S.buildings.get(bid); const f = A.festaDe(bb); const B = (f && f.bardos) || NADA; const T = G.Taverna; const op = bb && T && T.dia ? T.dia(bb) : null; const md = op && op.data ? op.data.mus : 0;
      const key = v => (B.includes(v.id) ? B.indexOf(v.id) : 1000 + (v.id === md ? 0 : 1)); L0.sort((a, c) => key(a) - key(c) || a.id - c.id); }
    const musicoEm = bid => (banda.get(bid) || NADA)[0] || null;
    // (the crowds of the rooms: who cheers there — the viva after a speech, the crowd at a match —, one cheer of each room, P9 D-893)
    const coros = new Map();
    // ---- the people: a gesture, an act
    for (const v of S.villagers.values()) {
      if (v.aboard || v.held || v.air || v.sleeping || !!v.ug !== !!ear.ug) continue;
      if (v.inside > 0) { let L0 = dentro.get(v.inside); if (!L0) dentro.set(v.inside, L0 = []); L0.push(v); if (In && In.passage && In.passage(v)) passam.push(v); }
      if (eu && v.task && v.task.kind === 'talk' && v.task.id === eu) conversa = v.id; // (someone talking to the body: the room bows to the voice, D-1117)
      const r = v.act ? A.linhaDe(v) : null; let L = r && r.linha && r.linha.s ? r.linha : null;
      // (the drunk at a table talks louder, slurred, and laughs at his own jokes: the drink's — v.ebrio, G.Atmos.drunk: A.ebrioDe —, never
      // the air's; and from 0,8 the hiccup, between his words, D-891)
      const ebr = A.ebrioDe(v);
      if (L && L.s === 'voz' && ebr >= 0.5) L = Object.assign({}, L, { s: 'vozBebado', v: Math.min(1, L.v * 1.25) });
      if (ebr >= A.SOLUCO && !ear.ug) { const [hx, hy, hlv] = A.lugarDe(v, ear); const hs = shut(v.inside); const dd = (hx - ear.x) * (hx - ear.x) + (hy - ear.y) * (hy - ear.y);
        if (dd < OCIO_R2 || (ear.dentro && hs === ear.dentro)) push({ k: 'h' + v.id, tipo: 'soluco', s: 'hiccup', g: null, ato: null, de: { v: v.id, op: 0, b: v.inside || 0 }, x: r3(hx), y: r3(hy), q: 'curso', cada: r3(3.5 + 4 * G.hash(Math.imul(v.id | 0, 37) + 11)), fase: 0, contato: 0, fam: null, notas: null, ebrio: r3(ebr),
          tom: r3((v.g === 'f' ? 1.5 : 1) * (0.88 + 0.24 * G.hash(v.id))) }, ouve(hx, hy, hlv, hs, 0.3), { v: 0.35 }); }
      const fam = A.famDe(v, r); const mine = !!(fam && q && handsQ(v) === q);
      if (mine) count[fam] = (count[fam] || 0) + 1;
      const dx = v.x - ear.x, dy = v.y - ear.y;
      if (!v.inside && dx * dx + dy * dy < ear.r * ear.r) gente++;
      if (!L) {
        // (no act that sounds: the little thing of the idle that does, near the ear — a cough, a sneeze, a yawn, a sigh, a hiccup, the
        // teeth in the cold; 22c fase 6, D-610)
        const oc = !v.inside && dx * dx + dy * dy < OCIO_R2 ? A.ocioSom(v) : null;
        if (oc) push({ k: 'o' + v.id + ':' + oc.n, tipo: 'ocio', s: oc.s, g: null, ato: oc.k, de: { v: v.id, op: 0, b: 0 }, x: r3(v.x), y: r3(v.y), q: oc.q, cada: oc.cada, fase: r3(oc.f), contato: r3(oc.c), fam: null, notas: null,
          tom: r3((v.g === 'f' ? 1.5 : 1) * (v.age < 14 ? 1.4 : 1) * (0.88 + 0.24 * G.hash(v.id))) }, deFora(v.x, v.y, 0, 0.45), oc);
        continue;
      }
      // (where the one is: inside a building, the place the plan gives them — the room's own side and distance, P9)
      const [px, py, plv] = A.lugarDe(v, ear); const sin = shut(v.inside);
      // (and from outside a shut building, one inside carries only as far as a room's own sounds do: A.ROOM_R — L-1963)
      const h = ouve(px, py, plv, sin, L.alc, sin ? Math.min(L.alc, A.ROOM_R / ear.r) : L.alc, !!L.piso);
      const o = { k: 'v' + v.id, tipo: r.tipo, s: L.s, g: r.g, ato: r.ato, de: { v: v.id, op: (v.task && Number.isInteger(v.task.op) && v.task.op) || 0, b: v.inside || 0 }, x: r3(px), y: r3(py), q: L.q, cada: L.cada || 0,
        fase: r3(v.actT || 0), contato: r.g ? G.Act.ANIM[r.g].contact : L.em || 0, fam, notas: L.s === 'lute' || L.s === 'cantoria' ? povo(v).notas : null, tom: r3((v.g === 'f' ? 1.5 : 1) * (v.age < 14 ? 1.4 : 1) * (0.88 + 0.24 * G.hash(v.id))),
        povo: (G.Fac && G.Fac.ofV ? (G.Fac.ofV(v) || NONE).civ : null) || 'classico' };
      // (P9: the cup's material in the hand; the floor under the feet; the music of who plays — the instrument in the hand, or the voice —
      // and its pulse; and the room's pulse for who claps, dances or sings along with it)
      if (L.mat) o.mat = matDe(v);
      if (L.piso && v.inside > 0) { const bb = S.buildings.get(v.inside); o.piso = bb && bb.ip ? (z0 && bb.id === ear.dentro ? A.pisoEm(bb, plv, px, py) : A.PASSO[A.chaoDe(bb, plv)] || 'terra') : 'terra'; }
      if (L.s === 'scratch' && v.inside > 0) o.s = A.ESCRITA[o.povo] || 'calamo'; // (the scribe at the page: what the people writes with)
      // (the band: each player's part — the first the tune, the second its harmony, the third the low string —, on the leader's pulse)
      if (r.g === 'tocar') { const ins = A.instrumentoDe(v); o.s = ins || 'canto'; const B = banda.get(v.inside) || [v]; o.musica = A.compasso(B[0] || v); o.banda = { n: B.length, papel: Math.max(0, B.indexOf(v)) }; }
      if (L.compasso && v.inside > 0) { const m = musicoEm(v.inside); if (m) o.ritmo = A.compasso(m); }
      // (the fourth wave: the door being forced and its state — the crash when it yields; the vat boiling under the paddle; the sound at
      // an act's end; how drunk the one is — the song out of tune, the throw)
      if (L.porta) { const pd = portaDe(v); if (pd) { o.porta = pd.state; o.alvo = pd.b; } }
      if (L.s === 'cuba' && v.inside > 0 && G.Oficio && G.Oficio.batches) { const bb = S.buildings.get(v.inside); o.ferve = bb && G.Oficio.batches(bb).some(op => { const st = G.Oficio.stage(op); return st && st.kind === 'fogo' && op.data && op.data.calor > 0; }) ? 1 : 0; }
      if (L.fim) o.fim = L.fim;
      if (ebr > 0) o.ebrio = r3(ebr);
      // (one of a crowd in a room: kept for the room's cheer — counted below, the one alone as himself)
      if (A.CORO[r.ato] && v.inside > 0) { const kc = v.inside + ':' + A.CORO[r.ato]; let C = coros.get(kc); if (!C) coros.set(kc, C = { b: v.inside, s: A.CORO[r.ato], quem: [] }); C.quem.push({ v, o, h, L, mine, fam }); continue; }
      // (too far to tell apart, but of this quarter's work: one of the bed's own far voices — the nearest three of each life)
      if (!push(o, h, L) && mine) { const F = far[fam] || (far[fam] = []); F.push(o); }
    }
    // ---- the crowds of the rooms (D-893): two or more cheering in a room are its viva — as loud as how many, from among them, with the cups
    // of who holds one —; one alone is himself
    for (const C of coros.values()) {
      if (C.quem.length < 2) { const e = C.quem[0]; if (!push(e.o, e.h, e.L) && e.mine) { const F = far[e.fam] || (far[e.fam] = []); F.push(e.o); } continue; }
      const Q = C.quem.slice().sort((a, c) => a.v.id - c.v.id); const n = Q.length; let x = 0, y = 0, cups = 0; const clv = A.lugarDe(Q[0].v, ear)[2]; for (const e of Q) { x += e.o.x; y += e.o.y; if (G.Inv && G.Inv.held) { const c = A.coisaDe(e.v); if (c && c.kind === 'caneca') cups++; } } x /= n; y /= n;
      const e0 = Q[0]; const sin = shut(C.b); const hv = ouve(x, y, clv, sin, 1.2, sin ? A.ROOM_R / ear.r : 1.2);
      push({ k: 'c' + C.b + ':' + C.s, tipo: 'coro', s: C.s, g: null, ato: e0.o.ato, de: { v: e0.v.id, b: C.b }, x: r3(x), y: r3(y), q: 'curso', cada: C.s === 'torcida' ? 1.6 : 2.2, fase: 0, contato: 0, fam: 'noite', n, canecas: cups, quem: Q.map(e => e.v.id), povo: e0.o.povo, tom: 1 }, hv, { v: Math.min(0.9, 0.35 + 0.08 * n) });
    }
    // ---- the buildings at work: a room of people at their tables, a kiln or a furnace alight
    const acts = G.Act && G.Act.all ? G.Act.all() : [];
    for (const op of acts) {
      if (!G.Act.live(op) || !op.at || ear.ug) continue; const b = S.buildings.get(op.at); if (!b) continue;
      const bx = b.x + (b.w || 1) / 2, by = b.y + (b.h || 1) / 2; let L = null, n = 0, V = null;
      // (the talk of a tavern's room, P9 — D-780: who is awake in it and talking now, louder with the drink, in the timbre of its people;
      // nobody talking, nothing. n: who is at its tables)
      if (op.def === 'taverna') { n = Object.keys((op.data && op.data.mesa) || NONE).length; V = A.vozesDe(b, dentro.get(b.id)); if (V.fala >= 2) L = { s: 'murmur', q: 'leito', cada: Math.max(0.6, 2.4 - V.fala * 0.25), v: Math.min(0.75, 0.14 + 0.06 * V.forca), alc: A.ROOM_R / ear.r }; }
      // (a batch at its fire: in a kiln, the roar; in a tavern, the vat on the fire boiling — the brew of the T3, D-894)
      else if (op.def === 'oficio') { const s = G.Oficio && G.Oficio.stage ? G.Oficio.stage(op) : null; if (s && s.kind === 'fogo' && op.data.calor > 0) L = b.type === 'taverna' ? { s: 'fervura', q: 'curso', cada: 1.3, v: 0.4, alc: 0.5 } : { s: 'fornalha', q: 'curso', cada: 1.1, v: 0.45, alc: 0.8 }; }
      else if (op.def === 'termas') { if (op.data && op.data.calor > 0) L = { s: 'fornalha', q: 'curso', cada: 1.4, v: 0.3, alc: 0.6 }; }
      if (!L) continue;
      const o = { k: 'b' + b.id + ':' + op.def, tipo: 'predio', s: L.s, g: null, ato: null, de: { b: b.id, op: op.id }, x: r3(bx), y: r3(by), q: L.q, cada: L.cada, fase: 0, contato: 0, fam: FAM_DEF[op.def] || null, n };
      if (V) { o.fala = V.fala; o.bebado = V.bebado; o.forca = V.forca; o.povo = V.povo; o.luto = V.luto; o.festa = V.festa; }
      const meu = ear.dentro && ear.dentro === shut(b.id); const hb = meu && z0 ? A.porDentro(ear, R, bx, by, (In.plan(b) || NONE).entryLv || 0, L.alc) : meu ? A.hear(ear, bx, by, ear.dentro, L.alc) : deFora(bx, by, shut(b.id), L.alc); if (meu) hb.sala = ear.dentro;
      push(o, hb, L);
    }
    // ---- the room the ear is in (P9, D-782 to D-786): the fire burning in it (G.Atmos.fire: lit, never by itself), the pot on it (the
    // fire cooking with food in store, G.Atmos.within), the rain on its roof (the rain over it, on the roof the 3D lays); and, near the
    // ear, the doors someone passes (In.passage: the door swings for them — or stands open by its rule) and the feet of who walks inside
    let sala = null;
    if (!ear.ug && In && In.ready) {
      const eb = ear.dentro ? S.buildings.get(ear.dentro) : null;
      if (eb && eb.ip && In.ready(eb)) {
        const P = In.plan(eb); let ga = 0; if (z0) for (const v of dentro.get(eb.id) || NADA) { const [x, y, lv] = A.ondeDe(v); if (A.salaEm(R.M, lv, (x - eb.x) * TILE, (y - eb.y) * TILE) === R.s0) ga++; }
        const E = z0 ? A.ecoDe(eb, R.s0, ga) : A.ecoDe(eb); const ex = eb.x + (eb.w || 1) / 2, ey = eb.y + (eb.h || 1) / 2;
        const ent = P.entrance; const porta = ent && ent.door >= 0 && In.doorState ? In.doorState(eb, ent.door) : null;
        sala = { b: eb.id, tipo: eb.type, nome: G.Village && G.Village.buildName ? G.Village.buildName(eb) : eb.type, eco: E, piso: E ? E.piso : A.chaoDe(eb, 0), telhado: A.telhadoDe(eb),
          porta: porta ? porta.state : null, fora: porta && porta.state === 'aberta' ? 0.55 : 1, chuva: 0 };
        // (which room of a building of rooms, and how much of the street comes in — [how much, how high it goes, Hz]: under the open sky of a
        // court nearly all; by a door of the room itself standing open; by its windows; and in a blind room, a treasury, next to nothing)
        if (z0) { sala.sala = R.s0; sala.fn = z0.fn; if (z0.aberta) sala.telhado = null; const abre = !z0.aberta && z0.fora.some(j => { const st = In.doorState(eb, R.M.pas[j].porta); return !!st && (st.state === 'aberta' || st.state === 'arrombada'); });
          sala.porta = abre ? 'aberta' : 'fechada'; sala.fora = abre ? 0.55 : 1; 
          const rua = z => (z.aberta ? [r3(0.92 - 0.55 * z.cerco), Math.round(9000 * Math.pow(0.35, z.cerco))] : z.fora.some(j => { const st = In.doorState(eb, R.M.pas[j].porta); return !!st && (st.state === 'aberta' || st.state === 'arrombada'); }) ? [0.5, 1500] : z.jan ? [0.11, 600] : !z.fora.length ? [0.04, 300] : [0.08, 420]); // (through the windows of a great room, a third less than in a house: a whole building stands round it, and the step in it is to be heard)
          sala.rua = rua(z0); if (ares.length > 1) { const [p, k] = ares.map(q => (q.z ? rua(q.z) : [0.35, 650])); sala.rua = [r3(p[0] * Math.pow(k[0] / p[0], R.u)), Math.round(p[1] * Math.pow(k[1] / p[1], R.u))]; } }
        const arde = (it, x, y, fr) => { const k = A.FOGO[it.kind] || 0.6;
          push({ k: 'f' + eb.id + ':' + it.id, tipo: 'fogo', s: 'lareira', g: null, ato: null, de: { b: eb.id }, x: r3(x), y: r3(y), q: 'leito', cada: 0.3, fase: 0, contato: 0, fam: null, forca: k, peca: it.kind, why: fr.why }, ouve(x, y, it.lv, eb.id, 0.6), { v: A.BRASA[it.kind] || G.clamp(0.35 + 0.3 * k, 0.3, 0.8) }); };
        const fire = At && At.fire ? At.fire(eb) : null; const lit = At && At.lit ? At.lit(eb) : false; let lar = null, coz = null;
        if (fire && P.items) for (const it of P.items) {
          if (!it.fire) continue; const x = eb.x + it.x / TILE, y = eb.y + it.z / TILE; if (!lar) lar = { x, y, it }; if (!coz && (P.rooms[it.room] || NONE).fn === 'cozinha') coz = { x, y, it }; arde(it, x, y, fire);
        }
        // (the brazier of state, the long fire and the round hearth, with their own wood, while someone is up — what the light of the inside says,
        // G.Luz3D.sources)
        if (lit && P.items) for (const it of P.items) { const fr = A.LEITO[it.kind] && At.luzPeca && !(it.fire && fire) ? At.luzPeca(eb, it.kind) : null; if (fr) arde(it, eb.x + it.x / TILE, eb.y + it.z / TILE, fr); }
        if (coz) lar = coz; // (the pot is on the kitchen's fire, where the plan has a kitchen: L-2351)
        const w = At && At.within ? At.within(eb) : null;
        if (lar && w && w.cozinha) push({ k: 'n' + eb.id + ':panela', tipo: 'panela', s: 'panela', g: null, ato: null, de: { b: eb.id }, x: r3(lar.x), y: r3(lar.y), q: 'leito', cada: 0.3, fase: 0, contato: 0, fam: null, mat: w.cozinha.mat || 'barro', why: w.cozinha.why }, ouve(lar.x, lar.y, lar.it.lv, eb.id, 0.5), { v: 0.4 });
        const rain = chuvaEm(ex, ey); const tel = sala.telhado;
        if (rain > 0.02 && tel) {
          // (an old roof no one cares for lets the rain in: a drip — G.Atmos.wear, the years and the care of the quarter)
          const wr = At && At.wear ? At.wear(eb) : null; const got = !!(wr && wr.ageLv >= 3 && wr.care === 0 && rain > 0.4);
          sala.chuva = rain;
          push({ k: 'c' + eb.id, tipo: 'chuva', s: 'chuvaTelhado', g: null, ato: null, de: { b: eb.id }, x: r3(ex), y: r3(ey), q: 'leito', cada: 0.3, fase: 0, contato: 0, fam: null, telhado: tel, chuva: rain, goteira: got ? 1 : 0, eco: E ? E.h : 3,
            tempestade: S.weather && S.weather.storm > 0 ? 1 : 0, vento: r3((S.weather && S.weather.windS) || 0) }, { d: 0, gain: 1, pan: 0, muf: 0, sala: eb.id }, { v: G.clamp(0.25 + 0.6 * rain, 0, 0.85) * (z0 && z0.teto === 'sobrado' ? 0.3 : 1) });
        }
      }
      // what the pieces and the people of the building make beyond gestures and fires (A4, D-1115: A.PECA, A.salaDe): of the one the ear is
      // in — and, from the street, of one of rooms close by: its court heard by the gate, past the doorway or over the wall
      const perto = eb && R ? eb : casa; const Q = perto === eb ? R : Rc;
      if (Q) {
        const M = Q.M, P = M.P, b = perto; const som = (x, y, lv, alc) => (b === eb ? A.porDentro(ear, Q, x, y, lv, alc) : daRua(x, y, lv, alc));
        const diz = (e, x, y, lv) => { const o = { k: 'z' + b.id + ':' + e.k, tipo: 'sala', g: null, ato: null, x: r3(x), y: r3(y), q: 'curso', cada: 1, fase: 0, contato: 0, fam: null }; for (const f in e) if (f !== 'v' && f !== 'alc' && f !== 'x' && f !== 'y' && f !== 'k' && f !== 'lv') o[f] = e[f]; o.de = Object.assign({ b: b.id }, e.de); push(o, som(x, y, lv, e.alc || 0.5), { v: e.v }); };
        for (const it of P.items) { const pc = A.PECA[it.kind]; if (pc) diz(Object.assign({ k: it.id, q: 'leito', cada: 0.3, peca: it.kind }, pc), b.x + it.x / TILE, b.y + it.z / TILE, it.lv); }
        const fns = A.salasDe(usoDe(b)); if (fns.length) {
          const quem = (dentro.get(b.id) || NADA).map(v => { const [x, y, lv] = A.ondeDe(v); const lx = (x - b.x) * TILE, ly = (y - b.y) * TILE; return { v, x: lx, y: ly, lv, sala: A.salaEm(M, lv, lx, ly) }; });
          const c = { b, P, M, quem, sala: Q.s0, fora: b !== eb }; for (const fn of fns) for (const e of fn(c) || NADA) { const bom = e && e.k && e.s && Number.isFinite(e.x) && Number.isFinite(e.y) && e.v > 0; if (!bom) { const n = (e && e.s) || '?'; A.salaErr[n] = (A.salaErr[n] || 0) + 1; continue; } diz(e, b.x + e.x / TILE, b.y + e.y / TILE, e.lv || 0); }
        }
      }
      // the doors someone passes (one source a door: who passes, how many), and the feet of who passes inside, on the plan's floor
      const doors = new Map();
      for (const v of passam) {
        const b = S.buildings.get(v.inside); if (!b || !b.ip || !In.ready(b)) continue; const P = In.plan(b); const ent = P && P.entrance; if (!ent) continue;
        const dx = b.x + ent.x / TILE, dy = b.y + ent.z / TILE; if (Math.hypot(dx - ear.x, dy - ear.y) > A.ROOM_R) continue;
        const ps = In.passage(v); const kd = 'p' + b.id + ':' + ent.door; let D = doors.get(kd);
        if (!D) { const st = In.doorState ? In.doorState(b, ent.door) : null; D = { k: kd, tipo: 'porta', s: 'porta', g: null, ato: null, de: { b: b.id, v: v.id }, x: r3(dx), y: r3(dy), q: 'estado', cada: 0, fase: 0, contato: 0, fam: null, estado: st ? st.state : 'aberta', fica: ficaAberta(b, dentro.get(b.id)) ? 1 : 0, n: 0 };
          doors.set(kd, D); const meu = ear.dentro === b.id; if (meu && z0) somDaPorta(D, P, ent.door); const hd = meu && z0 ? A.porDentro(ear, R, dx, dy, ent.lv || 0, A.ROOM_R / ear.r) : meu ? A.hear(ear, dx, dy, b.id, A.ROOM_R / ear.r) : deFora(dx, dy, 0, A.ROOM_R / ear.r); if (meu) hd.sala = b.id; push(D, hd, { v: 0.6 }); }
        D.n++;
        // (the feet: on the way in the walk to the place; on the way out, the steps to the door — with the scrape of the bench one gets up
        // from, or sits down on, where the plan's place is a seat)
        const [px, py, plv] = A.ondeDe(v); const pl = In.placeOf(v); const T = G.Taverna; const keeper = T && T.keeperOf ? T.keeperOf(b) : null;
        const banco = ps.out ? (b.type === 'taverna' && keeper !== v ? 1 : 0) : (pl && pl.use === 'sentar' ? 1 : 0);
        // (and the door of a room they are at, on their way through the building: its own leaf, heard where it is — A4)
        if (z0 && ear.dentro === b.id) for (const K of R.M.pas) { if (K.porta < 0 || K.folha === 'vao' || K.porta === ent.door || K.lv !== plv) continue; const ddx = b.x + K.p[0][0] / TILE, ddy = b.y + K.p[0][1] / TILE; if (Math.hypot(ddx - px, ddy - py) * TILE > 0.9) continue; const kk = 'p' + b.id + ':' + K.porta; if (doors.has(kk)) continue;
          const st = In.doorState(b, K.porta); const D2 = { k: kk, tipo: 'porta', s: 'porta', g: null, ato: null, de: { b: b.id, v: v.id }, x: r3(ddx), y: r3(ddy), q: 'estado', cada: 0, fase: 0, contato: 0, fam: null, estado: st ? st.state : 'fechada', fica: st && st.state !== 'fechada' ? 1 : 0, n: 1 }; doors.set(kk, D2); somDaPorta(D2, R.M.P, K.porta); push(D2, A.porDentro(ear, R, ddx, ddy, K.lv, A.ROOM_R / ear.r), { v: 0.5 }); }
        const hp = ouve(px, py, plv, b.id, 0.4, 0.4, true);
        push({ k: 's' + v.id, tipo: 'passos', s: 'passo', g: null, ato: null, de: { v: v.id, b: b.id }, x: r3(px), y: r3(py), q: 'curso', cada: 0.52, fase: 0, contato: 0, fam: null, piso: z0 && ear.dentro === b.id ? A.pisoEm(b, plv, px, py) : A.PASSO[A.chaoDe(b, plv)] || 'terra', pass: ps.out ? 'sai' : 'entra', banco, tom: r3((v.g === 'f' ? 0.85 : 1) * (v.age < 14 ? 0.7 : 1)) }, hp, { v: 0.4 });
      }
      // (and the body's own feet, on the floor of the room it walks in — the drawing's motion, G.Avatar.motion: the speed of the feet)
      if (sala && ear.modo === 'corpo' && S.avatar && G.Avatar && G.Avatar.motion) {
        const m = G.Avatar.motion(); const me = S.villagers.get(S.avatar.id); const eb = S.buildings.get(sala.b);
        if (m && me && m.ground && m.speed > 0.35) push({ k: 's' + me.id, tipo: 'passos', s: 'passo', g: null, ato: null, de: { v: me.id, b: sala.b }, x: r3(ear.x), y: r3(ear.y), q: 'curso', cada: r3(G.clamp(0.72 - 0.09 * m.speed, 0.3, 0.62)), fase: 0, contato: 0, fam: null, piso: z0 ? A.pisoEm(eb, ear.lv, ear.x, ear.y) : A.PASSO[A.chaoDe(eb, ear.lv)] || 'terra', pass: null, banco: 0, tom: 1, meu: 1 }, { d: 0, gain: 1, pan: 0, muf: 0, sala: sala.b }, { v: A.MEU_PASSO[z0 && !z0.aberta ? 1 : 0] });
      }
    }
    // ---- the ships under way
    if (!ear.ug) for (const s of S.ships) {
      if (!s.moving) continue; const small = G.Naval && G.Naval.small && G.Naval.small(s);
      const L = { v: small ? 0.3 : 0.5, alc: small ? 0.9 : 1.4 };
      push({ k: 'n' + s.id, tipo: 'navio', s: 'sail', g: null, ato: null, de: { navio: s.id }, x: r3(s.x), y: r3(s.y), q: 'curso', cada: small ? 2.6 : 2, fase: 0, contato: 0, fam: null }, deFora(s.x, s.y, 0, L.alc), L);
    }
    // ---- the beasts with a voice
    if (!ear.ug) for (const a of S.animals.values()) {
      const L = A.BICHO[a.kind]; if (!L || a.dead || a.held || (L.dia && night) || (L.noite && !night)) continue;
      const dx = a.x - ear.x, dy = a.y - ear.y; if (dx * dx + dy * dy > ear.r * ear.r * 2.2) continue;
      push({ k: 'a' + a.id, tipo: 'bicho', s: L.s, g: null, ato: null, de: { bicho: a.id }, x: r3(a.x), y: r3(a.y), q: 'acaso', cada: L.cada, fase: 0, contato: 0, fam: null, tom: L.tom || 1 }, R && a.kind === 'cao' && S.occ[(a.y | 0) * G.N + (a.x | 0)] === ear.dentro ? A.porDentro(ear, R, a.x, a.y, R.M.P.entryLv || 0, L.alc) : deFora(a.x, a.y, 0, L.alc), L); // (a dog lying in the hall, in the hall; a bird on its roof is out of doors)
    }
    // ---- a fight (the blows ring by the world's own hand; the press of many is the ear's): the nearest fighter, and how many
    const fighters = (G.War && G.War.fighters) || [];
    if (!ear.ug && fighters.length) {
      let best = null, bd = 1e9, n = 0;
      // (the war's list is made again every half second: who fell since is still in it, and no blow of the dead rings — the
      // nearest fighter of a fight in the second world of the proof was one killed a moment before, L-818)
      for (const v of fighters) { if (!S.villagers.has(v.id)) continue; const d = Math.hypot(v.x - ear.x, v.y - ear.y); if (d < ear.r * 1.3) { n++; if (d < bd) { bd = d; best = v; } } }
      if (best && n > 1) push({ k: 'luta', tipo: 'luta', s: 'clang', g: null, ato: 'fight', de: { v: best.id }, x: r3(best.x), y: r3(best.y), q: 'acaso', cada: G.clamp(4 / (n + 2), 0.2, 1.2), fase: 0, contato: 0, fam: null, n }, deFora(best.x, best.y, 0, 1.3), { v: 0.6 });
    }
    // (the loudest first, the same order for the same world; of the beasts, the ear keeps a few — a yard of hens is no choir)
    const order = (a, b) => b.gain - a.gain || (a.k < b.k ? -1 : a.k > b.k ? 1 : 0);
    // (and under the roof of a building of rooms, one dog at a time: the street barking is the street, not the hall)
    all.sort(order); let beasts = 0, caes = 0;
    const heard = all.filter(o => o.tipo !== 'bicho' || (!(z0 && !z0.aberta && o.s === 'bark' && ++caes > 1) && ++beasts <= A.BICHOS));
    // ---- the quarter's bed
    let fundo = null;
    if (q) {
      const set = S.settlements.get(q.set); const h = A.habito(q); const agora = {}, w = {}, de = {};
      const wet = 1 - 0.5 * G.clamp((S.weather && S.weather.rain) || 0, 0, 1);
      for (const f of A.FAMS) {
        agora[f] = r3(Math.min(1, (count[f] || 0) / A.HANDS)); w[f] = r3(h[f] * agora[f] * wet);
        de[f] = (far[f] || []).sort((a, b) => a.d - b.d || (a.k < b.k ? -1 : 1)).slice(0, 3).map(o => ({ k: o.k, s: o.s, de: o.de, x: o.x, y: o.y, d: o.d, pan: o.pan, muf: o.muf, tom: o.tom, notas: o.notas }));
      }
      fundo = { q: q.whole ? 'w' + q.set : 'd' + q.id, set: q.set, nome: q.whole ? (set ? set.name : '') : q.name, perfil: (q.tags || []).slice(), h, agora, w, de, maos: Object.assign({}, count) };
    }
    // (the ear tells apart the loudest A.VOZES; the beds of the room the ear is in — its talk, its fire, its pot, its rain — are always
    // there under them, P9)
    let told = 0; const fontes = heard.filter(o => o.q === 'leito' || ++told <= A.VOZES);
    return { ear, n: heard.length, fontes, fundo, gente, musica: A.musicAt(ear.x, ear.y), hora: r3(S.time), noite: night, chuva: r3((S.weather && S.weather.rain) || 0), sala, conversa };
  };
})(window.G);
