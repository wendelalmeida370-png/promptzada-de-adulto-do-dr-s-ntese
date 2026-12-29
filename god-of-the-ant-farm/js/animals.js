'use strict';
// ============================================================
//  Fauna & ecology. Grass grows on every tile and is grazed;
//  herbivores eat plants, predators eat herbivores, apex
//  predators eat predators, scavengers clean the carcasses and
//  the rot feeds the soil again. Every species has a habitat
//  (biome, sea temperature, the water's edge), hunger, a life
//  span and a carrying capacity. Birds fly, whales surface,
//  crocodiles wait at the river. People hunt — and are hunted.
// ============================================================
(function (G) {
  let N = G.N; const T = G.T, W = G.W;
  G.mapHooks.push(n => { N = n; });
  const A = G.Animals = {};
  // biomes: 0 temperate, 1 snow, 2 taiga, 3 swamp, 4 jungle, 5 savanna, 6 desert
  // cls: land | water | air | amph (land near water, swims too)
  // diet: herb (grass), browse (leaves & fruit), insect, fish, filter, carn, omni, scav
  // dens: animals per 100 habitat tiles · herd: group size · life: years · breed: young per year when fed
  // (the small ones that breed fast — the rabbit, the hare, the frog, the lizard — keep to a density near the others': at 3 and 4.5
  // a hundred tiles they were a third of all the wild life of a continent for good, the frog and the rabbit one in seven each,
  // every river bank a line of frogs — the owner's «a plague of frogs and rabbits», D-151)
  // fear: flees people inside this radius · bold: will attack people · hunt: people hunt it
  const SP = A.DEF = {
    // ---------------- grazers & browsers ----------------
    rabbit: { name: 'Coelho', g: 'm', cls: 'land', diet: 'herb', hab: [0, 2, 5], dens: 1.7, herd: [2, 3], hp: 10, sp: 1.1, run: 3.0, meat: 3, size: 0.8, fear: 3.5, life: 4, breed: 2.2, app: 0.3, hunt: true, art: 'rabbit', col: ['#b89a7a', '#9a7a5a'] },
    hare: { name: 'Lebre-ártica', g: 'f', cls: 'land', diet: 'herb', hab: [1, 2], dens: 1.5, herd: [1, 3], hp: 10, sp: 1.1, run: 3.2, meat: 3, size: 0.85, fear: 3.5, life: 4, breed: 2, app: 0.3, hunt: true, art: 'rabbit', col: ['#f4f4ee', '#d8d8d0'] },
    deer: { name: 'Cervo', g: 'm', cls: 'land', diet: 'herb', hab: [0, 2], dens: 1.3, herd: [2, 4], hp: 26, sp: 1.0, run: 3.1, meat: 7, size: 1, fear: 5.2, life: 10, breed: 0.8, app: 1, hunt: true, art: 'quad', q: { len: 4, h: 5, leg: 4, neck: 4, col: '#b07a48', belly: '#e8d8c0', antler: 1, tail: 'tuft' } },
    reindeer: { name: 'Rena', g: 'f', cls: 'land', diet: 'herb', hab: [1, 2], dens: 1.2, herd: [3, 6], hp: 30, sp: 0.95, run: 2.9, meat: 8, size: 1.05, fear: 5, life: 10, breed: 0.75, app: 1, hunt: true, art: 'quad', q: { len: 4.2, h: 5, leg: 4, neck: 3.5, col: '#8a7866', belly: '#e8e2d8', antler: 2, collar: '#f0ece4' } },
    muskox: { name: 'Boi-almiscarado', g: 'm', cls: 'land', diet: 'herb', hab: [1], dens: 0.5, herd: [3, 5], hp: 60, sp: 0.7, run: 2.1, meat: 14, size: 1.2, fear: 2.5, defend: true, life: 14, breed: 0.5, app: 1.6, hunt: true, art: 'quad', q: { len: 4.6, h: 3.4, leg: 2.6, neck: 1.2, col: '#4a3a2e', belly: '#6a5646', shag: 1, horn: 'curl' } },
    boar: { name: 'Javali', g: 'm', cls: 'land', diet: 'omni', hab: [0, 2, 4], dens: 0.7, herd: [1, 3], hp: 42, sp: 0.85, run: 2.6, meat: 9, size: 1, fear: 2.2, defend: true, life: 8, breed: 1.1, app: 0.8, hunt: true, art: 'boar' },
    capybara: { name: 'Capivara', g: 'f', cls: 'land', diet: 'herb', hab: [3, 4], near: 'water', swims: 1, dens: 1.7, herd: [3, 6], hp: 22, sp: 0.8, run: 2.4, meat: 8, size: 0.95, fear: 3.2, life: 8, breed: 1.2, app: 0.7, hunt: true, art: 'quad', q: { len: 3.6, h: 3, leg: 1.8, neck: 0.8, col: '#8a5a36', belly: '#a06a42', stout: 1, ear: 0.4, noTail: 1 } },
    tapir: { name: 'Anta', g: 'f', cls: 'land', diet: 'browse', hab: [4], dens: 0.6, herd: [1, 2], hp: 44, sp: 0.8, run: 2.3, meat: 12, size: 1.15, fear: 3, life: 14, breed: 0.45, app: 1.2, hunt: true, art: 'quad', q: { len: 4.4, h: 3.8, leg: 2.4, neck: 0.8, col: '#3e3a40', belly: '#5a5660', stout: 1, snout: 1, noTail: 1 } },
    monkey: { name: 'Macaco', g: 'm', cls: 'land', diet: 'browse', hab: [4], dens: 2.0, herd: [3, 6], hp: 14, sp: 1.1, run: 3.0, meat: 3, size: 0.8, fear: 4.5, life: 12, breed: 0.8, app: 0.4, hunt: true, art: 'monkey', col: ['#7a5230', '#e8c8a0'] },
    zebra: { name: 'Zebra', g: 'f', cls: 'land', diet: 'herb', hab: [5], dens: 1.6, herd: [4, 8], hp: 34, sp: 1.0, run: 3.2, meat: 10, size: 1.08, fear: 5, life: 12, breed: 0.7, app: 1.1, hunt: true, art: 'quad', q: { len: 4.2, h: 4.4, leg: 3.8, neck: 3, col: '#f2f0ea', belly: '#f2f0ea', stripes: '#222', mane: '#222', tail: 'tuft' } },
    gazelle: { name: 'Gazela', g: 'f', cls: 'land', diet: 'herb', hab: [5, 6], dens: 1.8, herd: [3, 7], hp: 18, sp: 1.1, run: 3.7, meat: 6, size: 0.85, fear: 5.5, life: 8, breed: 1, app: 0.6, hunt: true, art: 'quad', q: { len: 3.6, h: 4, leg: 3.8, neck: 3, col: '#c8904e', belly: '#f2e6d0', stripe: '#6a3a1e', horn: 'straight' } },
    giraffe: { name: 'Girafa', g: 'f', cls: 'land', diet: 'browse', hab: [5], dens: 0.5, herd: [2, 4], hp: 60, sp: 0.85, run: 2.6, meat: 16, size: 1.3, fear: 5, life: 20, breed: 0.3, app: 1.6, hunt: true, art: 'giraffe' },
    elephant: { name: 'Elefante', g: 'm', cls: 'land', diet: 'browse', hab: [5, 4], dens: 0.35, herd: [3, 5], hp: 170, sp: 0.7, run: 1.9, meat: 40, size: 1.9, fear: 3, defend: true, life: 40, breed: 0.2, app: 3.5, hunt: true, art: 'elephant' },
    camel: { name: 'Camelo', g: 'm', cls: 'land', diet: 'browse', hab: [6, 5], dens: 0.6, herd: [2, 4], hp: 50, sp: 0.85, run: 2.4, meat: 14, size: 1.25, fear: 3.5, life: 25, breed: 0.35, app: 1, hunt: true, art: 'quad', q: { len: 4.4, h: 5.4, leg: 4.6, neck: 4, col: '#c8a066', belly: '#dcc08c', hump: 1, tail: 'tuft' } },
    hippo: { name: 'Hipopótamo', g: 'm', cls: 'amph', diet: 'herb', hab: [5, 4, 3], near: 'water', dens: 0.9, herd: [2, 4], hp: 130, sp: 0.6, run: 2.2, meat: 30, size: 1.5, fear: 2, defend: true, bold: 0.25, life: 30, breed: 0.3, app: 2.4, hunt: false, art: 'quad', q: { len: 5, h: 3.4, leg: 1.8, neck: 1, col: '#7a6470', belly: '#b08a90', stout: 2, ear: 0.4, noTail: 1, snout: 2 } },
    frog: { name: 'Rã', g: 'f', cls: 'land', diet: 'insect', hab: [3, 4, 0], near: 'water', swims: 1, dens: 2.2, herd: [1, 2], hp: 4, sp: 0.8, run: 2.2, meat: 1, size: 0.6, fear: 2, life: 3, breed: 2.8, app: 0.1, hunt: false, art: 'frog' },
    lizard: { name: 'Lagarto', g: 'm', cls: 'land', diet: 'insect', hab: [6, 5], dens: 1.9, herd: [1, 1], hp: 6, sp: 0.9, run: 2.6, meat: 1, size: 0.65, fear: 2.5, life: 4, breed: 2.2, app: 0.1, hunt: false, art: 'lizard', col: ['#9a8a4a', '#c8b060'] },
    // ---------------- predators ----------------
    fox: { name: 'Raposa', g: 'f', cls: 'land', diet: 'carn', prey: ['rabbit', 'frog', 'lizard'], hab: [0, 2], dens: 0.35, herd: [1, 1], hp: 16, sp: 1.1, run: 3.4, meat: 3, size: 0.8, fear: 4, life: 6, breed: 0.9, app: 0.4, hunt: false, art: 'quad', q: { len: 3.2, h: 3, leg: 2.4, neck: 1.2, col: '#d06a2a', belly: '#f4e8dc', tail: 'bushy', ear: 1.2, pred: 1 } },
    arcticfox: { name: 'Raposa-do-ártico', g: 'f', cls: 'land', diet: 'carn', prey: ['hare', 'rabbit'], hab: [1, 2], dens: 0.3, herd: [1, 1], hp: 15, sp: 1.1, run: 3.4, meat: 3, size: 0.75, fear: 4, life: 6, breed: 0.9, app: 0.4, hunt: false, art: 'quad', q: { len: 3, h: 2.8, leg: 2.2, neck: 1.2, col: '#f4f6f8', belly: '#ffffff', tail: 'bushy', ear: 1, pred: 1 } },
    fennec: { name: 'Feneco', g: 'm', cls: 'land', diet: 'carn', prey: ['lizard'], hab: [6], dens: 0.3, herd: [1, 1], hp: 10, sp: 1.1, run: 3.2, meat: 2, size: 0.6, fear: 4, life: 6, breed: 0.9, app: 0.3, hunt: false, art: 'quad', q: { len: 2.8, h: 2.6, leg: 2, neck: 1.2, col: '#e6c890', belly: '#f8ecd4', tail: 'bushy', ear: 2.4, pred: 1 } },
    wolf: { name: 'Lobo', g: 'm', cls: 'land', diet: 'carn', prey: ['deer', 'reindeer', 'rabbit', 'hare', 'boar', 'muskox'], hab: [0, 1, 2], dens: 0.3, herd: [2, 5], hp: 36, sp: 1.25, run: 3.3, meat: 4, size: 1, fear: 0, bold: 0.35, life: 10, breed: 0.5, app: 0.8, hunt: false, art: 'wolf' },
    hyena: { name: 'Hiena', g: 'f', cls: 'land', diet: 'scav', prey: ['gazelle', 'zebra', 'lizard', 'rabbit'], hab: [5, 6], dens: 0.35, herd: [2, 4], hp: 34, sp: 1.1, run: 3.1, meat: 4, size: 0.95, fear: 3, bold: 0.2, life: 12, breed: 0.5, app: 0.8, hunt: false, art: 'quad', q: { len: 3.8, h: 4, leg: 3.2, neck: 1.6, col: '#b0935e', belly: '#c8b080', spots: '#4a3a2a', slope: 1, ear: 1, tail: 'tuft', pred: 1 } },
    python: { name: 'Jiboia', g: 'f', cls: 'land', diet: 'carn', prey: ['frog', 'monkey', 'capybara', 'lizard', 'rabbit'], ambush: true, hab: [4, 3], dens: 0.4, herd: [1, 1], hp: 24, sp: 0.5, run: 1.8, meat: 4, size: 1, fear: 1.5, life: 15, breed: 0.5, app: 0.5, hunt: false, art: 'snake', col: ['#4a6a2a', '#c8b04a'] },
    viper: { name: 'Víbora', g: 'f', cls: 'land', diet: 'carn', prey: ['lizard', 'rabbit', 'frog'], ambush: true, hab: [6, 5], dens: 0.35, herd: [1, 1], hp: 10, sp: 0.5, run: 1.8, meat: 1, size: 0.75, fear: 1.5, bold: 0.1, life: 10, breed: 0.6, app: 0.3, hunt: false, art: 'snake', col: ['#a8844a', '#6a4a2a'] },
    // ---------------- apex ----------------
    bear: { name: 'Urso', g: 'm', cls: 'land', diet: 'omni', prey: ['deer', 'boar', 'rabbit', 'reindeer'], hab: [0, 2], dens: 0.1, herd: [1, 1], hp: 110, sp: 0.9, run: 2.8, meat: 25, size: 1.45, fear: 2, defend: true, bold: 0.3, life: 25, breed: 0.3, app: 1.6, hunt: false, apex: true, art: 'quad', q: { len: 4.8, h: 4.4, leg: 2.6, neck: 1.2, col: '#5a3e2a', belly: '#6e4e36', stout: 1, ear: 0.7, noTail: 1, pred: 1 } },
    polarbear: { name: 'Urso-polar', g: 'm', cls: 'amph', diet: 'carn', prey: ['seal', 'reindeer', 'hare', 'penguin', 'muskox'], hab: [1], dens: 0.1, herd: [1, 1], hp: 130, sp: 0.9, run: 2.8, meat: 30, size: 1.55, fear: 1.5, defend: true, bold: 0.4, life: 25, breed: 0.3, app: 1.8, hunt: false, apex: true, art: 'quad', q: { len: 5, h: 4.4, leg: 2.6, neck: 1.8, col: '#f2f2ea', belly: '#e4e2d6', stout: 1, ear: 0.6, noTail: 1, pred: 1 } },
    lion: { name: 'Leão', g: 'm', cls: 'land', diet: 'carn', prey: ['zebra', 'gazelle', 'giraffe', 'camel', 'hyena', 'hippo'], hab: [5], dens: 0.18, herd: [2, 4], hp: 90, sp: 1.0, run: 3.3, meat: 18, size: 1.3, fear: 1.5, bold: 0.35, life: 16, breed: 0.45, app: 1.4, hunt: false, apex: true, art: 'quad', q: { len: 4.6, h: 4.2, leg: 3, neck: 1.6, col: '#d4a45a', belly: '#e8c48a', mane: '#8a5a2a', lion: 1, tail: 'tuft', pred: 1 } },
    jaguar: { name: 'Onça', g: 'f', cls: 'land', diet: 'carn', prey: ['capybara', 'tapir', 'monkey', 'boar', 'frog'], ambush: true, hab: [4, 3], dens: 0.15, herd: [1, 1], hp: 80, sp: 1.0, run: 3.4, meat: 14, size: 1.2, fear: 1.5, bold: 0.35, life: 14, breed: 0.45, app: 1.2, hunt: false, apex: true, art: 'quad', q: { len: 4.4, h: 3.6, leg: 2.6, neck: 1.4, col: '#d8a040', belly: '#f2dcae', rosettes: '#3a2a1a', ear: 0.7, tail: 'long', pred: 1 } },
    croc: { name: 'Crocodilo', g: 'm', cls: 'amph', diet: 'carn', prey: ['capybara', 'gazelle', 'zebra', 'deer', 'frog', 'monkey', 'boar', 'tapir', 'camel'], ambush: true, hab: [3, 4, 5], near: 'water', dens: 0.5, herd: [1, 2], hp: 100, sp: 0.6, run: 2.6, meat: 16, size: 1.3, fear: 1, bold: 0.5, life: 40, breed: 0.4, app: 1.2, hunt: false, apex: true, art: 'croc' },
    // ---------------- the sea ----------------
    dolphin: { name: 'Golfinho', g: 'm', cls: 'water', diet: 'fish', sea: 'mild', dens: 0.5, herd: [2, 5], hp: 40, sp: 1.8, run: 3.4, meat: 10, size: 1.1, fear: 0, life: 25, breed: 0.3, app: 1, hunt: false, art: 'dolphin' },
    seal: { name: 'Foca', g: 'f', cls: 'amph', diet: 'fish', sea: 'cold', near: 'sea', hab: [1, 2], dens: 1.1, herd: [2, 5], hp: 30, sp: 0.5, run: 1.4, meat: 10, size: 1, fear: 3, life: 20, breed: 0.45, app: 1, hunt: true, art: 'seal' },
    penguin: { name: 'Pinguim', g: 'm', cls: 'amph', diet: 'fish', sea: 'cold', near: 'sea', hab: [1], dens: 1.4, herd: [4, 8], hp: 12, sp: 0.45, run: 1.2, meat: 4, size: 0.75, fear: 2.5, life: 15, breed: 0.6, app: 0.5, hunt: true, art: 'penguin' },
    whale: { name: 'Baleia', g: 'f', cls: 'water', diet: 'filter', sea: 'any', deep: true, dens: 0.09, herd: [1, 2], hp: 400, sp: 0.9, run: 1.4, meat: 80, size: 3, fear: 0, life: 80, breed: 0.08, app: 5, hunt: false, art: 'whale' },
    shark: { name: 'Tubarão', g: 'm', cls: 'water', diet: 'carn', prey: ['seal', 'turtle', 'dolphin', 'penguin'], sea: 'mild', dens: 0.14, herd: [1, 1], hp: 90, sp: 1.3, run: 3, meat: 14, size: 1.3, fear: 0, bold: 0.6, life: 30, breed: 0.2, app: 1.2, hunt: false, apex: true, art: 'shark' },
    orca: { name: 'Orca', g: 'f', cls: 'water', diet: 'carn', prey: ['seal', 'penguin', 'dolphin', 'shark'], sea: 'cold', dens: 0.1, herd: [2, 4], hp: 160, sp: 1.6, run: 3.3, meat: 30, size: 1.9, fear: 0, life: 50, breed: 0.12, app: 1.8, hunt: false, apex: true, art: 'orca' },
    turtle: { name: 'Tartaruga-marinha', g: 'f', cls: 'water', diet: 'filter', sea: 'warm', dens: 0.35, herd: [1, 1], hp: 40, sp: 0.6, run: 1, meat: 12, size: 0.9, fear: 0, life: 60, breed: 0.25, app: 0.8, hunt: false, art: 'turtle' },
    // ---------------- the sky ----------------
    gull: { name: 'Gaivota', g: 'f', cls: 'air', diet: 'fish', coast: true, hab: [0, 1, 2, 3, 4, 5, 6], dens: 1.4, herd: [3, 6], hp: 6, sp: 2.4, run: 3.4, meat: 1, size: 0.7, fear: 3, life: 12, breed: 0.8, app: 0.2, hunt: false, art: 'bird', b: { col: '#f4f4f0', wing: '#b8c0c8', tip: '#3a3a3a', beak: '#e8b83a', span: 7 } },
    eagle: { name: 'Águia', g: 'f', cls: 'air', diet: 'carn', prey: ['rabbit', 'hare', 'lizard', 'frog', 'monkey', 'fennec'], hab: [0, 1, 2, 5, 6], dens: 0.12, herd: [1, 1], hp: 14, sp: 2.2, run: 4.2, meat: 2, size: 1, fear: 4, life: 20, breed: 0.3, app: 0.4, hunt: false, apex: true, art: 'bird', b: { col: '#5a3e26', wing: '#6e4c2e', tip: '#2a1e14', head: '#f2efe6', beak: '#f2c23a', span: 11 } },
    vulture: { name: 'Abutre', g: 'm', cls: 'air', diet: 'scav', hab: [5, 6, 4], dens: 0.25, herd: [2, 4], hp: 12, sp: 1.8, run: 3, meat: 2, size: 1, fear: 3, life: 20, breed: 0.4, app: 0.5, hunt: false, art: 'bird', b: { col: '#2e2622', wing: '#3a302a', tip: '#1a1412', head: '#d8a0a0', beak: '#c8c0b0', span: 12 } },
    raven: { name: 'Corvo', g: 'm', cls: 'air', diet: 'scav', hab: [0, 1, 2], dens: 0.4, herd: [2, 4], hp: 6, sp: 2.2, run: 3.4, meat: 1, size: 0.65, fear: 1.2, life: 12, breed: 0.7, app: 0.3, hunt: false, art: 'bird', b: { col: '#1e1e26', wing: '#26262e', tip: '#101014', beak: '#2a2a2a', span: 7 } },
    parrot: { name: 'Arara', g: 'f', cls: 'air', diet: 'browse', hab: [4], dens: 1.3, herd: [3, 6], hp: 6, sp: 2.2, run: 3.4, meat: 1, size: 0.7, fear: 3, life: 30, breed: 0.6, app: 0.2, hunt: false, art: 'bird', b: { col: '#d8302a', wing: '#2a6ad0', tip: '#f2c23a', beak: '#f0e8d8', span: 8 } },
    heron: { name: 'Garça', g: 'f', cls: 'air', diet: 'fish', prey: ['frog'], wader: true, hab: [3, 0, 4], near: 'water', dens: 0.6, herd: [1, 2], hp: 8, sp: 1.8, run: 3, meat: 2, size: 0.9, fear: 4, life: 15, breed: 0.5, app: 0.3, hunt: false, art: 'wader', b: { col: '#f6f6f2', wing: '#e8e8e4', tip: '#3a3a3a', beak: '#e8c83a', leg: '#3a3a3a', span: 10 } },
    flamingo: { name: 'Flamingo', g: 'm', cls: 'air', diet: 'filter', wader: true, hab: [3, 5, 6], near: 'water', dens: 1.1, herd: [4, 9], hp: 8, sp: 1.8, run: 3, meat: 2, size: 0.9, fear: 4.5, life: 30, breed: 0.4, app: 0.3, hunt: false, art: 'wader', b: { col: '#f49aa8', wing: '#f07a8e', tip: '#2a2a2a', beak: '#2a2a2a', leg: '#e87a8a', span: 10 } },
    // ---------------- livestock: kept, herded, shorn, milked and eaten by people ----------------
    vaca: { name: 'Vaca', g: 'f', cls: 'land', diet: 'herb', dom: true, hab: [], dens: 0, herd: [1, 1], hp: 70, sp: 0.55, run: 1.8, meat: 16, size: 1.2, fear: 0, life: 16, breed: 0.4, app: 1.4, hunt: false, art: 'quad', q: { len: 4.6, h: 4.4, leg: 2.8, neck: 1.3, col: '#e8e0d2', belly: '#f4efe6', spots: '#4a3a2e', horn: 'cow', tail: 'tuft', mane: '#4a3a2e' } },
    ovelha: { name: 'Ovelha', g: 'f', cls: 'land', diet: 'herb', dom: true, hab: [], dens: 0, herd: [1, 1], hp: 26, sp: 0.55, run: 1.9, meat: 7, size: 0.9, fear: 0, life: 12, breed: 0.8, app: 0.7, hunt: false, art: 'quad', q: { len: 3.4, h: 3.2, leg: 2, neck: 1, col: '#f0ece2', belly: '#e6e0d4', wool: 1, face: '#4a403a', ear: 0.5, noTail: 1 } },
    cabra: { name: 'Cabra', g: 'f', cls: 'land', diet: 'browse', dom: true, hab: [], dens: 0, herd: [1, 1], hp: 24, sp: 0.6, run: 2.2, meat: 6, size: 0.85, fear: 0, life: 12, breed: 0.8, app: 0.6, hunt: false, art: 'quad', q: { len: 3.2, h: 3.4, leg: 2.6, neck: 1.4, col: '#a08262', belly: '#d8c4a4', horn: 'curl', ear: 0.7, tail: 'tuft' } },
    porco: { name: 'Porco', g: 'm', cls: 'land', diet: 'omni', dom: true, hab: [], dens: 0, herd: [1, 1], hp: 34, sp: 0.5, run: 1.7, meat: 10, size: 0.95, fear: 0, life: 10, breed: 1.1, app: 0.9, hunt: false, art: 'quad', q: { len: 3.6, h: 2.8, leg: 1.4, neck: 0.5, col: '#eeaa9a', belly: '#f4bcae', stout: 1, snout: 2, ear: 0.8, tail: 'curly' } },
    peru: { name: 'Peru', g: 'm', cls: 'land', diet: 'insect', dom: true, hab: [], dens: 0, herd: [1, 1], hp: 8, sp: 0.6, run: 2, meat: 3, size: 0.75, fear: 0, life: 6, breed: 1.6, app: 0.3, hunt: false, art: 'turkey' },
    cavalo: { name: 'Cavalo', g: 'm', cls: 'land', diet: 'herb', dom: true, hab: [], dens: 0, herd: [1, 1], hp: 80, sp: 0.9, run: 3.4, meat: 18, size: 1.3, fear: 0, life: 22, breed: 0.3, app: 1.5, hunt: false, art: 'quad', q: { len: 4.6, h: 5, leg: 4.2, neck: 3.2, col: '#8a5a34', belly: '#9a6a44', mane: '#2a1a10', tail: 'tuft' } },
    // ---------------- town animals: they live with people, not in pens ----------------
    cao: { name: 'Cão', g: 'm', cls: 'land', diet: 'omni', town: true, hab: [], dens: 0, herd: [1, 1], hp: 30, sp: 1.2, run: 3, meat: 4, size: 0.95, fear: 0, life: 13, breed: 0, app: 0, hunt: false, art: 'dog' },
    gato: { name: 'Gato', g: 'm', cls: 'land', diet: 'carn', town: true, hab: [], dens: 0, herd: [1, 1], hp: 12, sp: 0.9, run: 3.2, meat: 1, size: 0.68, fear: 0, life: 15, breed: 0, app: 0, hunt: false, art: 'cat' },
    galinha: { name: 'Galinha', g: 'f', cls: 'land', diet: 'insect', town: true, hab: [], dens: 0, herd: [1, 1], hp: 6, sp: 0.6, run: 1.9, meat: 2, size: 0.68, fear: 0, life: 7, breed: 0, app: 0, hunt: false, art: 'hen' },
    pombo: { name: 'Pombo', g: 'm', cls: 'land', diet: 'insect', town: true, hab: [], dens: 0, herd: [1, 1], hp: 3, sp: 0.7, run: 3, meat: 1, size: 0.58, fear: 0, life: 6, breed: 0, app: 0, hunt: false, art: 'pigeon' },
  };
  // ---------------- more of the living world: the great cats, the giants, the river folk, the sky's travellers ----------------
  // stalk: creeps up low on its prey before the pounce · climb: 'tree' hauls its kill up a tree, true climbs rock
  // morphs: chance of a rare coat (albino, melanico) · trophy: what people take from it when they dare to hunt it
  // goods: what a hunted body gives besides meat · migr: follows the grass (herds) or the warmth (birds) · nests: where it nests
  Object.assign(SP, {
    tiger: { name: 'Tigre', g: 'm', cls: 'land', diet: 'carn', prey: ['deer', 'boar', 'capybara', 'tapir', 'monkey', 'reindeer', 'buffalo', 'gnu', 'moose'], stalk: true, hab: [4, 2], swims: 1, dens: 0.06, herd: [1, 1], hp: 115, sp: 1.0, run: 3.5, meat: 20, size: 1.4, fear: 1.2, bold: 0.4, life: 16, breed: 0.4, app: 1.5, hunt: false, apex: true, trophy: true, goods: { peles: 2 }, morphs: { albino: 0.035 }, art: 'quad', q: { len: 5, h: 4, leg: 2.8, neck: 1.4, col: '#e2822a', belly: '#f6ecda', stripes: '#1e1a18', ear: 0.6, tail: 'long', pred: 1, cat: 1 } },
    leopard: { name: 'Leopardo', g: 'm', cls: 'land', diet: 'carn', prey: ['gazelle', 'monkey', 'rabbit', 'boar', 'capybara', 'gnu', 'ibex'], stalk: true, climb: 'tree', hab: [5, 4], dens: 0.09, herd: [1, 1], hp: 64, sp: 1.05, run: 3.6, meat: 10, size: 1.05, fear: 2, bold: 0.25, life: 14, breed: 0.45, app: 1, hunt: false, apex: true, trophy: true, goods: { peles: 1 }, morphs: { melanico: 0.08, albino: 0.01 }, art: 'quad', q: { len: 4.2, h: 3.4, leg: 2.5, neck: 1.3, col: '#d8a848', belly: '#f2e2b8', rosettes: '#2e2216', ear: 0.6, tail: 'long', pred: 1, cat: 1 } },
    snowleopard: { name: 'Leopardo-das-neves', g: 'm', cls: 'land', diet: 'carn', prey: ['ibex', 'hare', 'reindeer', 'muskox', 'rabbit'], stalk: true, climb: true, hab: [1, 2], high: true, dens: 0.05, herd: [1, 1], hp: 58, sp: 1.0, run: 3.4, meat: 8, size: 1, fear: 2.2, bold: 0.15, life: 15, breed: 0.4, app: 0.9, hunt: false, apex: true, trophy: true, goods: { peles: 3 }, morphs: { albino: 0.01 }, art: 'quad', q: { len: 4.2, h: 3.2, leg: 2.3, neck: 1.2, col: '#dcdcd4', belly: '#f2f2ec', rosettes: '#5a5a62', ear: 0.5, tail: 'bushy', pred: 1, cat: 1 } },
    rhino: { name: 'Rinoceronte', g: 'm', cls: 'land', diet: 'herb', hab: [5], dens: 0.11, herd: [1, 2], hp: 200, sp: 0.7, run: 2.7, meat: 34, size: 1.7, fear: 2.2, defend: true, bold: 0.12, life: 35, breed: 0.2, app: 2.6, hunt: true, big: true, goods: { chifre: 1, couro: 3 }, morphs: { albino: 0.004 }, art: 'rhino' },
    buffalo: { name: 'Búfalo', g: 'm', cls: 'land', diet: 'herb', hab: [5, 3], near: 'water', swims: 1, dens: 0.42, herd: [5, 10], hp: 120, sp: 0.75, run: 2.6, meat: 26, size: 1.45, fear: 2.6, defend: true, bold: 0.08, life: 18, breed: 0.4, app: 2.2, hunt: true, goods: { couro: 3 }, morphs: { albino: 0.005 }, art: 'quad', q: { len: 4.8, h: 4, leg: 2.6, neck: 1.1, col: '#38322e', belly: '#48403a', stout: 1, horn: 'buffalo', ear: 0.8, tail: 'tuft' } },
    bison: { name: 'Bisão', g: 'm', cls: 'land', diet: 'herb', hab: [0], migr: 'herd', dens: 0.4, herd: [6, 12], hp: 120, sp: 0.75, run: 2.7, meat: 28, size: 1.5, fear: 3, defend: true, life: 18, breed: 0.45, app: 2.2, hunt: true, goods: { couro: 3, peles: 1 }, morphs: { albino: 0.006 }, art: 'quad', q: { len: 4.8, h: 4.2, leg: 2.6, neck: 1, col: '#5a3e28', belly: '#4a3220', hump: 1, shag: 1, stout: 1, horn: 'short', mane: '#3a2618', ear: 0.5, tail: 'tuft' } },
    gnu: { name: 'Gnu', g: 'm', cls: 'land', diet: 'herb', hab: [5], migr: 'herd', swims: 1, dens: 2.2, herd: [8, 16], hp: 32, sp: 1.0, run: 3.2, meat: 9, size: 1.05, fear: 5, life: 14, breed: 0.8, app: 1.1, hunt: true, goods: { couro: 1 }, art: 'quad', q: { len: 4, h: 4.2, leg: 3.4, neck: 2.2, col: '#5c5c64', belly: '#6c6c72', mane: '#222226', horn: 'cow', slope: 1, face: '#3a3a40', beard: 1, tail: 'tuft' } },
    moose: { name: 'Alce', g: 'm', cls: 'land', diet: 'browse', hab: [2, 0], near: 'water', swims: 1, dens: 0.28, herd: [1, 2], hp: 95, sp: 0.85, run: 2.8, meat: 24, size: 1.5, fear: 3, defend: true, life: 18, breed: 0.35, app: 2, hunt: true, goods: { couro: 2 }, morphs: { albino: 0.01 }, art: 'quad', q: { len: 4.4, h: 5.2, leg: 4.4, neck: 2, col: '#4a3424', belly: '#5a4430', antler: 3, snout: 2, ear: 0.8, tail: 'tuft', beard: 1 } },
    ibex: { name: 'Cabra-montesa', g: 'f', cls: 'land', diet: 'browse', hab: [1, 2, 0, 6], high: true, climb: true, dens: 0.6, herd: [3, 6], hp: 24, sp: 0.9, run: 3, meat: 6, size: 0.9, fear: 5, life: 14, breed: 0.7, app: 0.6, hunt: true, goods: { couro: 1 }, art: 'quad', q: { len: 3.4, h: 3.6, leg: 2.8, neck: 1.6, col: '#a88a62', belly: '#e0ccaa', horn: 'ibex', ear: 0.6, tail: 'tuft', beard: 1 } },
    beaver: { name: 'Castor', g: 'm', cls: 'amph', diet: 'browse', hab: [0, 2], near: 'water', river: true, swims: 1, dens: 0.7, herd: [2, 4], hp: 14, sp: 0.6, run: 1.8, meat: 3, size: 0.75, fear: 3, life: 12, breed: 0.8, app: 0.4, hunt: true, dam: true, goods: { peles: 1 }, art: 'beaver' },
    otter: { name: 'Lontra', g: 'f', cls: 'amph', diet: 'fish', hab: [0, 2, 3, 4], near: 'water', swims: 1, dens: 0.55, herd: [1, 3], hp: 12, sp: 0.8, run: 2.6, meat: 2, size: 0.7, fear: 3.5, life: 10, breed: 0.7, app: 0.3, hunt: true, goods: { peles: 1 }, art: 'otter' },
    sloth: { name: 'Bicho-preguiça', g: 'm', cls: 'land', diet: 'browse', hab: [4], arbor: true, dens: 0.45, herd: [1, 1], hp: 16, sp: 0.07, run: 0.2, meat: 4, size: 0.8, fear: 0, life: 20, breed: 0.3, app: 0.2, hunt: false, art: 'sloth' },
    ostrich: { name: 'Avestruz', g: 'f', cls: 'land', diet: 'herb', hab: [5, 6], dens: 0.5, herd: [3, 6], hp: 34, sp: 1.2, run: 4.3, meat: 10, size: 1.2, fear: 5, life: 30, breed: 0.5, app: 0.9, hunt: true, goods: { plumas: 2 }, art: 'ostrich' },
    walrus: { name: 'Morsa', g: 'm', cls: 'amph', diet: 'filter', sea: 'cold', near: 'sea', hab: [1, 2], dens: 0.4, herd: [3, 8], hp: 110, sp: 0.4, run: 1.1, meat: 30, size: 1.5, fear: 2, defend: true, life: 30, breed: 0.3, app: 1.5, hunt: true, goods: { marfim: 1, oleo: 2 }, art: 'walrus' },
    anaconda: { name: 'Sucuri', g: 'f', cls: 'amph', diet: 'carn', prey: ['capybara', 'tapir', 'boar', 'monkey', 'frog', 'deer', 'otter'], ambush: true, constrict: true, hab: [3, 4], near: 'water', swims: 1, dens: 0.1, herd: [1, 1], hp: 70, sp: 0.5, run: 2, meat: 10, size: 1.6, fear: 1, bold: 0.12, life: 25, breed: 0.3, app: 1, hunt: false, trophy: true, goods: { couro_exotico: 2 }, art: 'snake', col: ['#3e4c2a', '#c8a43a'] },
    stork: { name: 'Cegonha', g: 'f', cls: 'air', diet: 'fish', prey: ['frog', 'lizard'], wader: true, migr: 'bird', nests: 'roof', hab: [0, 3, 5], near: 'water', dens: 0.4, herd: [2, 4], hp: 8, sp: 1.8, run: 3, meat: 2, size: 1, fear: 3.5, life: 20, breed: 0.4, app: 0.3, hunt: false, art: 'wader', b: { col: '#f6f4ee', wing: '#f0eee8', tip: '#1e1e22', beak: '#e04a2a', leg: '#e05a3a', span: 12 } },
    goose: { name: 'Ganso-selvagem', g: 'm', cls: 'air', diet: 'herb', wader: true, hab: [0, 2, 3], near: 'water', migr: 'bird', dens: 0.6, herd: [5, 10], hp: 10, sp: 2.2, run: 3.4, meat: 3, size: 0.85, fear: 4, life: 15, breed: 0.6, app: 0.4, hunt: false, nests: 'ground', art: 'bird', b: { col: '#8a8270', wing: '#6a6458', tip: '#2a2622', head: '#2a2622', beak: '#2a2622', span: 10 } },
    toucan: { name: 'Tucano', g: 'm', cls: 'air', diet: 'browse', hab: [4], dens: 0.8, herd: [1, 3], hp: 6, sp: 2, run: 3, meat: 1, size: 0.72, fear: 3, life: 18, breed: 0.5, app: 0.2, hunt: false, nests: 'tree', art: 'bird', b: { col: '#18181c', wing: '#18181c', tip: '#18181c', head: '#f6e8a0', beak: '#f28a1a', span: 7, toucan: 1 } },
    owl: { name: 'Coruja', g: 'f', cls: 'air', diet: 'carn', prey: ['rabbit', 'frog', 'lizard', 'hare'], night: true, hab: [0, 2, 4, 6], dens: 0.18, herd: [1, 1], hp: 8, sp: 1.8, run: 3.4, meat: 1, size: 0.75, fear: 2.5, life: 20, breed: 0.4, app: 0.2, hunt: false, nests: 'tree', art: 'bird', b: { col: '#9a7a5a', wing: '#8a6a4a', tip: '#5a4a3a', head: '#a88a6a', beak: '#d8c890', span: 9, owl: 1 } },
  });
  // the old residents, in the new web: who else they eat, what their bodies are worth, where they nest
  const more = (k, o) => { if (!SP[k]) return; if (o.prey) SP[k].prey = (SP[k].prey || []).concat(o.prey.filter(p => !(SP[k].prey || []).includes(p))); delete o.prey; Object.assign(SP[k], o); };
  more('lion', { prey: ['gnu', 'buffalo', 'ostrich'], pride: true, stalk: true, trophy: true, goods: { peles: 2 }, morphs: { albino: 0.012 } });
  more('jaguar', { prey: ['sloth', 'otter', 'anaconda'], stalk: true, climb: 'tree', swims: 1, trophy: true, goods: { peles: 2 }, morphs: { melanico: 0.09, albino: 0.006 } });
  more('wolf', { prey: ['bison', 'moose', 'ibex', 'beaver'], pack: true, goods: { peles: 1 }, morphs: { albino: 0.02, melanico: 0.04 } });
  more('hyena', { prey: ['gnu', 'ostrich'], pack: true });
  more('croc', { prey: ['gnu', 'buffalo', 'otter'], lurk: true, goods: { couro_exotico: 2 }, trophy: true });
  more('python', { prey: ['otter'], constrict: true, goods: { couro_exotico: 1 } });
  more('viper', { goods: { couro_exotico: 0.5 } });
  more('bear', { prey: ['beaver', 'moose'], fishes: true, trophy: true, goods: { peles: 2 }, morphs: { albino: 0.008 } });
  more('polarbear', { prey: ['walrus'], trophy: true, goods: { peles: 3 } });
  more('orca', { prey: ['walrus'] });
  more('eagle', { prey: ['otter', 'ibex'], nests: 'cliff' });
  more('fox', { goods: { peles: 1 }, morphs: { melanico: 0.04 } });
  more('arcticfox', { goods: { peles: 1 } });
  more('seal', { goods: { peles: 1, oleo: 1 } });
  more('elephant', { goods: { marfim: 2 }, morphs: { albino: 0.012 }, herdMourn: true });
  more('deer', { goods: { couro: 1 }, morphs: { albino: 0.012 } });
  more('reindeer', { goods: { couro: 1, peles: 1 }, migr: 'herd' });
  more('zebra', { migr: 'herd', swims: 1, goods: { couro: 1 } });
  more('gazelle', { migr: 'herd', goods: { couro: 0.5 } });
  more('boar', { goods: { couro: 1 } });
  more('muskox', { goods: { peles: 2 } });
  more('giraffe', { goods: { couro: 2 } });
  more('camel', { goods: { couro: 2 } });
  more('hippo', { goods: { marfim: 0.5, couro: 2 } });
  more('capybara', { goods: { couro: 1 } });
  more('tapir', { goods: { couro: 1 } });
  more('rabbit', { goods: { peles: 0.3 } });
  more('hare', { goods: { peles: 0.4 } });
  more('parrot', { nests: 'tree', goods: { plumas: 0.5 } });
  more('raven', { nests: 'tree' });
  more('heron', { nests: 'tree' });
  more('gull', { nests: 'cliff' });
  more('monkey', { arbor: 'troop' });
  more('penguin', { nests: 'ground' });
  more('turtle', { goods: { couro_exotico: 0.5 } });
  // predators raid the herds too
  for (const [p, list] of [['wolf', ['ovelha', 'cabra', 'porco', 'peru', 'vaca', 'galinha']], ['fox', ['peru', 'galinha']], ['bear', ['ovelha', 'porco', 'vaca', 'cabra']], ['lion', ['vaca', 'cabra', 'cavalo', 'ovelha']], ['jaguar', ['porco', 'peru', 'cabra']], ['hyena', ['cabra', 'ovelha', 'peru']], ['croc', ['vaca', 'cabra', 'cavalo', 'porco']], ['python', ['peru']], ['viper', ['peru']], ['tiger', ['vaca', 'porco', 'cabra', 'cavalo']], ['leopard', ['cabra', 'ovelha', 'peru', 'porco']], ['snowleopard', ['cabra', 'ovelha']], ['anaconda', ['porco', 'cabra']]]) SP[p].prey = SP[p].prey.concat(list);
  for (const k in SP) { SP[k].id = k; SP[k].nameA = (SP[k].g === 'f' ? 'uma ' : 'um ') + SP[k].name.toLowerCase(); }
  A.ids = Object.keys(SP);
  const DAY = () => G.DAY_LEN;
  const DIET = { herb: 'Herbívoro', browse: 'Herbívoro (folhas e frutos)', insect: 'Insetívoro', fish: 'Come peixes', filter: 'Filtrador', carn: 'Carnívoro', omni: 'Onívoro', scav: 'Carniceiro' };
  A.dietName = k => DIET[SP[k].diet] || '';
  // who eats whom: filled from the prey lists
  A.eatenBy = {}; for (const k in SP) for (const p of SP[k].prey || []) (A.eatenBy[p] = A.eatenBy[p] || []).push(k);

  // ------------------------------ vegetation ------------------------------
  // grass biomass per tile: what the grazers eat; it regrows with fertility and rain
  const VEGCAP = [1, 0.18, 0.6, 0.95, 1.05, 1.1, 0.12];
  A.vegCap = function (i) {
    const S = G.S; const t = S.type[i];
    if (t < T.SAND || t === T.RIVER || S.occ[i] || S.road[i]) return 0;
    const b = S.biome ? S.biome[i] : 0;
    let c = VEGCAP[b] * (0.45 + S.fert[i] * 0.8);
    if (t === T.SAND) c *= b === 6 ? 1 : 0.25; else if (t === T.ROCKY) c *= 0.35; else if (t === T.MEADOW) c *= 1.2;
    if (S.burnt[i] > 0 || S.scar[i] > 0) c *= 0.15;
    if (S.treeAt[i]) c += 0.2; // leaves and fruit for browsers
    return c;
  };
  function ensureVeg() {
    const S = G.S;
    if (!S.veg || S.veg.length !== N * N) { S.veg = new Float32Array(N * N); for (let i = 0; i < N * N; i++) S.veg[i] = A.vegCap(i) * 0.85; }
    return S.veg;
  }
  let vegCursor = 0;
  G.worldHooks.push(() => { vegCursor = 0; }); // (a new world, or a save loaded: it starts over)
  function growVeg(dt) {
    // a slice of the map per tick keeps this cheap on huge worlds
    const S = G.S; const veg = ensureVeg(); const total = N * N;
    const slice = Math.ceil(total / 8); const drought = S.weather.drought > 0;
    const rate = (drought ? 0.25 : 1) * (1 + S.weather.rain) * 8 * dt / DAY();
    for (let k = 0; k < slice; k++) {
      const i = vegCursor; vegCursor = (vegCursor + 1) % total;
      const cap = A.vegCap(i); const v = veg[i];
      if (v < cap) veg[i] = Math.min(cap, v + (cap - v) * 0.9 * rate * G.Nature.zoneMul((i % N) + 0.5, ((i / N) | 0) + 0.5, 'fertility') + 0.01 * rate);
      else if (v > cap) veg[i] = cap;
    }
  }

  // ------------------------------ habitat ------------------------------
  let dWater = null, dSea = null, dLand = null, habKey = null, habVer = -1;
  function distances() {
    const S = G.S;
    if (dWater && habKey === S && habVer === (S.typeVer || 0) && dWater.length === N * N) return;
    habKey = S; habVer = S.typeVer || 0;
    const bfs = test => { const d = new Uint8Array(N * N).fill(99); const q = []; for (let i = 0; i < N * N; i++) if (test(i)) { d[i] = 0; q.push(i); } for (let h = 0; h < q.length; h++) { const a = q[h]; if (d[a] >= 6) continue; const x = a % N, y = (a / N) | 0; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const nx = x + dx, ny = y + dy; if (nx < 0 || ny < 0 || nx >= N || ny >= N) continue; const j = ny * N + nx; if (d[j] > d[a] + 1) { d[j] = d[a] + 1; q.push(j); } } } return d; };
    dWater = bfs(i => S.type[i] <= T.RIVER);
    dSea = bfs(i => S.type[i] <= T.SEA);
    dLand = bfs(i => S.type[i] >= T.SAND);
    habCount = null;
  }
  A.invalidate = () => { habVer = -1; };
  A.invalidateHab = () => { habCount = null; scaleKey = null; };
  const seaTemp = i => { const S = G.S; return S.temp ? S.temp[i] / 255 : 0.5; };
  // (the water a sea creature swims in: the sea, never the bed the god laid dry — S.dry, of seapart.js, ground for everyone
  // else, the boats, the fishers and the 3D: a dolphin swam onto the sand of the open sea, L-369)
  const seaWater = i => G.S.type[i] <= T.SEA && !(G.S.dry && G.S.dry[i]);
  const seaOK = (sp, i) => { const t = seaTemp(i); return sp.sea === 'cold' ? t < 0.36 : sp.sea === 'warm' ? t > 0.55 : sp.sea === 'mild' ? t > 0.22 : true; };
  // can this species live on this tile?
  A.habitat = function (sp, i) {
    const S = G.S; const t = S.type[i];
    if (sp.cls === 'water') { if (!seaWater(i)) return false; if (sp.deep && t !== T.DEEP) return false; return seaOK(sp, i); }
    if (sp.cls === 'amph' && t <= T.SEA) return dLand[i] <= 3 && (sp.sea ? seaOK(sp, i) : sp.id !== 'polarbear' || seaTemp(i) < 0.36);
    if (sp.coast) return t >= T.SAND ? dSea[i] <= 3 && seaTemp(i) > 0.12 : t <= T.SEA && dLand[i] <= 4 && seaTemp(i) > 0.12;
    if (t < T.SAND && !(t === T.RIVER && (sp.near === 'water' || sp.cls === 'amph'))) return false;
    const b = S.biome ? S.biome[i] : 0;
    if (sp.hab && !sp.hab.includes(b)) return false;
    if (sp.near === 'water' && dWater[i] > 3) return false;
    // the high places: ibex and snow leopards live where the land is mountain
    if (sp.high && t !== T.ROCKY && !(G.Relief && G.Relief.meters && G.Relief.meters(W.tileH(i)) >= 520)) return false;
    // beavers want running water (a river), not the sea shore
    if (sp.river && !riverNear(i)) return false;
    if (sp.near === 'sea' && dSea[i] > 2) return false;
    return true;
  };
  function riverNear(i) { const S = G.S; const x = i % N, y = (i / N) | 0; for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) { const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= N || yy >= N) continue; if (S.type[yy * N + xx] === T.RIVER) return true; } return false; }
  let habCount = null;
  G.worldHooks.push(() => { habCount = null; });
  function habitatCounts() {
    distances();
    if (habCount) return habCount;
    const S = G.S; habCount = {}; for (const k in SP) habCount[k] = 0;
    // sample every other tile (x4 later) — plenty precise for capacities
    for (let y = 0; y < N; y += 2) for (let x = (y >> 1) & 1; x < N; x += 2) { const i = y * N + x; for (const k in SP) if (A.habitat(SP[k], i)) habCount[k] += 4; }
    return habCount;
  }
  // how many of each species the world can hold
  A.capacity = function (k) {
    const h = habitatCounts()[k] || 0; if (!h) return 0;
    const sp = SP[k]; const c = h / 100 * sp.dens * scale();
    return Math.max(sp.apex ? 3 : 4, Math.round(c));
  };
  let scaleV = 1, scaleKey = null;
  function scale() {
    // keep the whole zoo within what a browser can animate
    const S = G.S; if (scaleKey === S && habCount) return scaleV;
    scaleKey = S; let tot = 0; const h = habCount || habitatCounts();
    for (const k in SP) tot += h[k] / 100 * SP[k].dens;
    const max = G.clamp(G.Nature.landTiles() * 0.09, 160, 900);
    scaleV = tot > max ? max / tot : 1;
    return scaleV;
  }

  // ------------------------------ spatial grid ------------------------------
  const CELL = 8; let grid = new Map(), vgrid = new Map(), tgrid = new Map(), gridT = 0;
  G.worldHooks.push(() => { grid.clear(); vgrid.clear(); tgrid.clear(); gridT = 0; });
  const key = (x, y) => ((x / CELL) | 0) + ((y / CELL) | 0) * 4096;
  // (the grid is a quarter of a second old: a scan that must not miss one that crossed into the next cell since looks this much
  // farther in cells — the distances are the true ones)
  const LAG = 2;
  function rebuildGrid() {
    const S = G.S; grid.clear(); vgrid.clear(); tgrid.clear();
    for (const a of S.animals.values()) {
      const k = key(a.x, a.y); let l = grid.get(k); if (!l) grid.set(k, l = []); l.push(a);
      // the few that could be coming for someone right now: people only look at these
      if (!a.dead && !a.tamed && (a.summoned || a.raid || a.legend || a.angry > 0 || a.state === 'chase' || a.state === 'lunge' || ((a.state === 'stalk' || a.state === 'pounce' || a.state === 'strike' || a.state === 'bluff') && a.target && S.villagers.has(a.target)))) { let t = tgrid.get(k); if (!t) tgrid.set(k, t = []); t.push(a); }
    }
    for (const v of S.villagers.values()) { if (v.inside || v.held) continue; const k = key(v.x, v.y); let l = vgrid.get(k); if (!l) vgrid.set(k, l = []); l.push(v); }
  }
  function each(g, x, y, r, fn) {
    const x0 = ((x - r) / CELL) | 0, x1 = ((x + r) / CELL) | 0, y0 = ((y - r) / CELL) | 0, y1 = ((y + r) / CELL) | 0;
    for (let cy = y0; cy <= y1; cy++) for (let cx = x0; cx <= x1; cx++) { const l = g.get(cx + cy * 4096); if (l) for (const o of l) if (fn(o) === false) return; }
  }
  A.near = (x, y, r, fn) => each(grid, x, y, r, fn);
  A.nearThreat = (x, y, r, fn) => each(tgrid, x, y, r, fn);
  // (the people out of doors near a point, for the fight's reading of a person seen — D-297b)
  A.nearMan = (x, y, r, fn) => each(vgrid, x, y, r, fn);
  function nearestVillager(a, r, filter) {
    let best = null, bd = r * r;
    each(vgrid, a.x, a.y, r, v => { if (v.inside || v.held || v.air || v.aboard) return; if (filter && !filter(v)) return; const d = G.dist2(a.x, a.y, v.x, v.y); if (d < bd) { bd = d; best = v; } });
    return best;
  }
  function crowdAt(x, y, r) { let n = 0; each(vgrid, x, y, r, v => { if (!v.inside && G.dist2(x, y, v.x, v.y) < r * r) n++; }); return n; }

  // ------------------------------ life ------------------------------
  A.spawn = function (kind, x, y, extra) {
    const S = G.S; const d = SP[kind] || SP.rabbit;
    const a = Object.assign({
      id: S.nextId++, kind, x, y, hp: d.hp, maxHp: d.hp, state: 'idle', tx: x, ty: y, t: G.R() * 3,
      scan: G.R() * 0.5, face: G.R() < 0.5 ? 1 : -1, walkPh: G.R() * 10, dead: false, meat: d.meat, claim: 0, angry: 0,
      target: 0, air: false, held: false, z: d.cls === 'air' ? G.rr(18, 50) : 0, vx: 0, vy: 0, vz: 0, hurt: 0, rot: 0, leader: 0, sated: 0, moving: false,
      leaveT: 0, summoned: false, age: G.rr(0.25, 0.7) * d.life, grown: 1, hunger: G.rr(0.05, 0.4), rest: 0, carc: false,
      // every field up front: one object shape keeps the hot loops fast
      lt: G.R() * 0.5, lifeMul: G.rr(0.8, 1.2), eating: 0, bite: 0, howl: 0, ph: G.R() * 6, leap: 0, spout: 0, flap: 0, ang: 0, perchZ: 0,
      swim: false, onPerson: false, named: null, kills: 0, shoal: 0, seek: false, sink: false, cause: null, raid: false, cd: 0, lod: 0, hx: x, hy: y,
      tamed: 0, guardSet: 0, gt: false, gscan: 0, legend: false, big: 1, epithet: null, mig: false,
      dom: 0, pen: 0, herder: 0, ledBy: 0, wool: 0, milk: 0, eggs: 0, shorn: 0, hold: 0, tended: 0, flee: 0,
      morph: null, seen: 0, prey2: 0, gore: 0, blood: 0, perch: 0, nest: 0, swing: 0, sub: 0, roll: 0, grip: 0, drag: 0, mourn: 0, crouch: 0, flank: null, pounce: 0,
      down: 0, caught: 0, tree: 0, corpse: 0, dragT: 0, dragTo: null, mt: 0, ft: 0, rd: 0, ey: 0, dz: null, cached: false, slow: 0, sw0: null, sw1: null, px: 0, py: 0, fast: false,
      // (and those that come later in a life — a way round, being stuck, a den, a rider, a skin — held empty from the start)
      path: undefined, pi: undefined, pfT: undefined, blk: undefined, blkSeen: undefined, stk: undefined, stkD: undefined, stkGX: undefined, stkGY: undefined, stkT: undefined,
      noGo: undefined, noPrey: undefined, fx: undefined, fy: undefined, sx: undefined, sy: undefined, home: undefined, set: undefined, owner: undefined, ride: undefined, rideCD: undefined,
      shelter: undefined, migFrom: undefined, dam: undefined, coat: undefined, flay: undefined, skinned: undefined, rareSeen: undefined, rooster: undefined, gnawT: undefined, gnawTree: undefined, _denDay: undefined,
      // (the three pillars, D-276: the gesture the body makes now — only through A.gesture —, the brain's mind (G.Mente), the
      // world around it as the beast feels it (G.Meio), its wounds (the fight) — each module's own object, in the save whole)
      gest: null, gestT: 0, gestD: 0, gestO: 0, gestV: 0, mind: null, meio: null, wnd: null,
      // (the brain's and the fight's clocks of now, D-290 to D-299 — lost with a save, as the state is: gestS the state that holds a
      // held gesture, sk the next social round, bp / bt / bq the phase, the clock and the side of a courting or a contest, ch / cg /
      // cgT the seconds, the gap and the clock of a chase, turnT a hunter thrown off by a jink, jk the prey's next jink, kc the next
      // claim at a carcass, hk / hn / hd the helpers' clock, their count and the kind of a hold, dfn / dfnK the young defended)
      gestS: '', sk: 0, bp: 0, bt: 0, bq: 0, ch: 0, cg: 0, cgT: 0, turnT: 0, jk: 0, kc: 0, kq: 0, hk: 0, hn: 0, hd: 0, dfn: 0, dfnK: '', dnT: -99,
    }, extra || {});
    // (the mind and the wounds of a save, or of a cave's guest, back whole — a damaged one is dropped; L-699)
    if (a.mind && G.Mente) G.Mente.unpack(a);
    if (a.wnd && G.Luta) G.Luta.unpack(a);
    if (a.morph === null && !(extra && 'morph' in extra)) a.morph = rollMorph(d);
    if (a.hx === undefined) { a.hx = a.x; a.hy = a.y; }
    S.animals.set(a.id, a);
    return a;
  };
  // a rare coat: the albino (white, pale-eyed) and the black one — a sight, a legend, a fortune in fur
  function rollMorph(d) {
    if (d.dom || d.town || d.cls === 'water' || d.cls === 'air') return null;
    const m = d.morphs || (d.cls === 'land' && d.size >= 0.8 ? { albino: 0.002 } : null); if (!m) return null;
    for (const k in m) if (G.R() < m[k] * G.dv('rare')) return k;
    return null;
  }
  A.rollMorph = rollMorph;
  A.MORPH = { albino: ['branco', 'branca'], melanico: ['negro', 'negra'] };
  // 'o tigre branco', 'a onça negra' — the name people give a rare animal
  A.rareName = function (a) { const sp = SP[a.kind]; const m = A.MORPH[a.morph]; if (!m) return sp.name.toLowerCase(); if (a.morph === 'melanico' && (a.kind === 'leopard' || a.kind === 'jaguar')) return 'pantera-negra'; return sp.name.toLowerCase() + ' ' + m[sp.g === 'f' ? 1 : 0]; };
  // the one door out of the world for an animal that is not a body rotting away. A living one that goes for good (it walked off
  // the map, the sea took it, a flock or a pack dissolved it) tells the stories at once: no cast keeps what is nowhere (L-656)
  A.remove = a => { G.S.animals.delete(a.id); if (!a.dead && G.Stories && G.Stories.left) G.Stories.left(a.id); };
  // ------------------------------ the gesture: one door (D-276) ------------------------------
  // what the body does now, from the vocabulary of js/fauna-gestos.js: the brain, the fight and the world around the beasts
  // ask here, and only here a.gest changes (the guard counts, rule 92). A gesture the kind cannot make, or one nobody knows, is
  // refused and counted (A.gestErr: the verifier reports it) — the views would have no pose for it. dur 0: held until another
  // (or until A.gestEnd); other: the one it is made to (an id); v: a variant the world chose
  A.gestErr = [];
  G.worldHooks.push(() => { A.gestErr.length = 0; });
  A.gesture = function (a, n, dur, other, v) {
    const Ge = G.Gestos; const d = Ge && Ge.DEF[n];
    if (!d || !d.kinds.has(a.kind)) { if (A.gestErr.length < 40) A.gestErr.push(`${a.kind}#${a.id}: gesto ${n}${d ? ' que a espécie não faz' : ' desconhecido'}`); return false; }
    if (a.gest === n && d.loop && (other || 0) === a.gestO) { a.gestD = dur === undefined ? d.d : dur; a.gestV = v || 0; return true; } // (held on: the loop goes on, not begun again)
    a.gest = n; a.gestT = 0; a.gestD = dur === undefined ? d.d : dur; a.gestO = other || 0; a.gestV = v || 0;
    return true;
  };
  // the gesture ends (only that one, when named: a later one stays)
  A.gestEnd = function (a, n) { if (!a.gest || (n && a.gest !== n)) return; a.gest = null; a.gestT = 0; a.gestD = 0; a.gestO = 0; a.gestV = 0; };
  // ------------------------------ the doors of the pillars (D-276) ------------------------------
  // each module registers here what it adds to every beast's life, senses and stride — never by editing the loop of another:
  //  A.lifeHooks: f(a, sp, dt, S) twice a second for each living beast (false: it is gone);
  //  A.senseHooks: f(a, o) → a factor on how far a looks for the other, o, to be noticed (>1 sooner, <1 later: the wind, the
  //    cover, the dark, a mind on guard);
  //  A.speedHooks: f(a) → a factor on its speed (a wound, the mud, the snow, a tired body);
  //  A.behave(name, fn, opts): a state of its own (fn(a, dt, sp, S) → true while it is in it), with opts.busy (no new prey, no
  //    new fear), opts.hunting (taken up with a prey), opts.up (off the ground: in a tree)
  A.lifeHooks = []; A.senseHooks = []; A.speedHooks = [];
  const SENSE_MAX = A.SENSE_MAX = 2.5, SENSE2 = SENSE_MAX * SENSE_MAX; // (the farthest the senses reach, × the old radius: a factor above it is cut there)
  A.senseMul = function (a, o) { let k = 1; for (let i = 0; i < A.senseHooks.length; i++) k *= A.senseHooks[i](a, o); return k > SENSE_MAX ? SENSE_MAX : k; };
  // the farthest the senses can stretch for this one, whoever the other is: a hook may say its own most for it (hook.self(a), a
  // bound on hook(a, o) for every o); one that does not counts SENSE_MAX. The scans look no farther than this — a beast asleep
  // was looked round two and a half times its old radius for what it could only notice at half of it
  A.senseBound = function (a) { let k = 1; for (let i = 0; i < A.senseHooks.length; i++) { const h = A.senseHooks[i]; k *= h.self ? h.self(a) : SENSE_MAX; if (k >= SENSE_MAX) return SENSE_MAX; } return k; };
  A.speedMul = function (a) { let k = 1; for (let i = 0; i < A.speedHooks.length; i++) k *= A.speedHooks[i](a); return k; };
  // the animal wherever it lives: in the open, or under a cave's roof (asleep in a den, out of the storm — L-656)
  A.find = id => G.S.animals.get(id) || ((G.Caves && G.Caves.guest && G.Caves.guest(id)) || {}).a || null;
  A.sp = a => SP[a.kind] || SP.rabbit;
  A.huntable = a => { const sp = SP[a.kind]; return !!(sp && sp.hunt && !a.held && !a.air && !(sp.cls === 'water') && !(a.swim) && !a.tamed && !a.legend && !a.dom); };
  // a wild predator going after somebody's herd
  A.raider = a => !a.dead && !a.dom && a.state === 'chase' && !a.carc && a.target && !!(G.S.animals.get(a.target) || {}).dom;
  // is this animal a danger to people right now?
  // the danger a town knows of from one day to the next: a raid, a beast called up or of legend — not the chase or the
  // rage of this moment (the save keeps neither, so a town's choices made on one changed on loading: L-082)
  A.danger = a => !a.dead && !!SP[a.kind] && !a.tamed && !!(a.summoned || a.raid || a.legend);
  A.threat = function (a) {
    if (a.dead) return false; const sp = SP[a.kind]; if (!sp) return false;
    if (a.tamed) return false; // a city's guardian beast
    if (a.summoned || a.raid || a.legend) return true;
    // (angry at a person, or at nobody in particular; angry at another beast — the buffalo driving the lions off, the moose turning
    // on a wolf — it is no danger to the people by it: read as one, the brave of the town speared the giants that fought the
    // hunters, L-1007f)
    if (a.angry > 0) { const o = a.target && G.S.animals.get(a.target); return !o; }
    // (and the hunter creeping in on a person, or in the air over one: D-297b)
    const tg = a.target && G.S.villagers.get(a.target);
    return !!(tg && (a.state === 'chase' || a.state === 'lunge' || a.state === 'stalk' || a.state === 'pounce' || a.state === 'strike' || a.state === 'bluff'));
  };
  A.predator = k => { const d = SP[k]; return d && (d.diet === 'carn' || (d.diet === 'omni' && d.prey) || d.diet === 'scav'); };

  function walkOK(a, x, y) {
    if (!W.inb(x, y)) return false;
    const S = G.S; const i = W.idx(x, y); const t = S.type[i]; const sp = SP[a.kind];
    if (sp.cls === 'water') return seaWater(i) && (!sp.deep || t === T.DEEP || S.type[i] === T.SEA);
    if (sp.cls === 'amph') {
      if (t <= T.SEA) return dLand[i] <= 3;
      if (W.blocked(i) || S.cliff[i]) return false;
      // (its band is the water's edge; out of it — set down by the god's hand far inland, the pool dried up — every step that
      // takes it at most two tiles farther from the water than it stands, the way round a bank it cannot climb (the distance is
      // the crow's): the anaconda the hand left by a village had not one tile round it to step on, and stood there for good, and
      // the hippo on a bank four tiles over the river, with no step nearer, stood on it, L-1062)
      const far = (D, j) => { if (D[j] <= 3) return false; if (a.x === undefined) return true; const c = D[W.idx(a.x, a.y)]; return !(c > 3 && D[j] <= c + 2); };
      if (sp.near === 'water' && far(dWater, i)) return false;
      if (sp.near === 'sea' && far(dSea, i)) return false;
      return true;
    }
    if (t <= T.SEA) return false;
    if (S.cliff[i] && !sp.climb) return false;
    if (W.blocked(i) || S.wall[i] === 1 || S.wall[i] === 4) return false;
    if (t === T.RIVER && S.deep[i] && !sp.swims) return false;
    if (t === T.RIVER && sp.near !== 'water' && a.kind === 'rabbit') return false;
    return true;
  }
  // (the door asks for the water's distances itself: the verifier asks right after a load, before any beast took a step — L-1064)
  A.walkOK = (a, x, y) => { if (!SP[a.kind]) return false; distances(); return walkOK(a, x, y); };
  // where a gull may sit down at the end of a flight (its perch is the ground or the water under it, at the height 0): never inside
  // a building one does not stand in, nor on a wall — the gulls of the mega sat on the floor of a dock and of a market, and the
  // checker took the perch for a roof (L-809)
  function sitOK(i) { const S = G.S; return !W.blocked(i) && S.wall[i] !== 1 && S.wall[i] !== 4; }
  // can it walk straight there? (no cliff, wall, house or deep water on the way)
  function lineOK(a, x1, y1, x0, y0, ground) {
    if (x0 === undefined) { x0 = a.x; y0 = a.y; }
    const sp = SP[a.kind]; if (sp.cls === 'air' && !ground) return true; // (ground: a bird that would go there on its feet)
    const d = Math.hypot(x1 - x0, y1 - y0); const n = Math.ceil(d / 0.5);
    for (let k = 1; k <= n; k++) { const f = k / n; if (!walkOK(a, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)) return false; }
    return true;
  }
  A.lineOK = lineOK;
  // a beast standing where it cannot stand any more — a wall raised on its tile (L-606), the load of an older save that set it a
  // hair across the edge of its tile (L-607) —: set down on the nearest ground it can stand on from where it reaches its home
  // (its pen, its range: the map of regions), within r tiles — never into a pocket, nor beyond what now stands between it and
  // home —; with no such ground near, on the nearest it can stand on at all
  // (reach: the caller's own way home, when the map of now does not tell it — a wall still going up judges it with its whole line,
  // L-680)
  A.aside = function (a, r, reach) {
    // (a bird in the air is not moved; one on the ground under a new building steps out as any beast — L-631)
    const sp = SP[a.kind]; if (!sp || sp.cls === 'water' || a.held || a.air) return false;
    if (sp.cls === 'air' && ((a.z || 0) > 0.25 || a.state === 'fly' || a.nest)) return false;
    // (a gull sitting where a building now rises takes off — L-809)
    if (sp.cls === 'air' && a.state === 'perch') { if (sitOK(W.idx(a.x, a.y))) return false; a.state = 'fly'; a.t = 0; return true; }
    distances(); // (the shore's distances the amphibians' ground is read by: maybe not built yet, at a load)
    if (walkOK(a, a.x, a.y)) return false;
    const can = (x, y) => walkOK(a, x, y);
    const home = (x, y) => can(x, y) && (!Number.isFinite(a.hx) || !Number.isFinite(a.hy) || (reach ? reach(x, y) : W.canWalk(x, y, a.hx, a.hy)));
    const p = W.nearestLand(a.x, a.y, r || 3, home) || W.nearestLand(a.x, a.y, r || 3, can);
    if (!p) return false;
    a.x = p[0]; a.y = p[1]; a.tx = a.x; a.ty = a.y; a.path = null; a.moving = false; a.blk = 0; a.stk = 0; a.noGo = undefined;
    // (set down on the ground: a swing between two trees or a perch is over — the swing, worked out between its two trees, put the
    // sloth back on the lot it was set aside from, inside the work raised there, L-692)
    if (a.state === 'swing' || a.state === 'tree') { a.state = 'idle'; a.z = 0; a.perch = 0; a.swing = 0; a.slow = 0; a.t = 1; }
    return true;
  };
  // a way around, a few searches a frame: the beast's own — the ground it stands on (walkOK: cliffs, walls and houses in the way),
  // and never across a fence it may not cross, into a fenced ground not its own but by the gate (W.fenceBlocks). The people's
  // way knows no fences: a cow walking home alone was pressed against the fence of a graveyard on that way for good (the cows of
  // Birka by Óstia's cemetery, after a load with the flock at pasture, the r4 of the round 14)
  let pathBudget = 0;
  let pg = null, pcame = null, pseen = null, pshut = null, pgen = 0; const pq = new G.Heap();
  G.worldHooks.push(() => { pathBudget = 0; pg = null; pgen = 0; });
  const DX8 = [1, -1, 0, 0, 1, 1, -1, -1], DY8 = [0, 0, 1, -1, 1, -1, 1, -1];
  function beastPath(a, tx, ty, maxNodes) {
    const n = N * N; if (!pg || pg.length !== n) { pg = new Float32Array(n); pcame = new Int32Array(n); pseen = new Uint32Array(n); pshut = new Uint32Array(n); pgen = 0; }
    pgen++; pq.clear();
    const s = W.idx(a.x, a.y), t = W.idx(tx, ty); const tX = t % N, tY = (t / N) | 0; const onGoal = walkOK(a, tX + 0.5, tY + 0.5);
    const can = (x, y) => walkOK(a, x + 0.5, y + 0.5);
    pg[s] = 0; pseen[s] = pgen; pcame[s] = -1; pq.push(s, 0);
    let found = -1, nodes = 0;
    while (pq.size) {
      const c = pq.pop(); if (pshut[c] === pgen) continue; pshut[c] = pgen;
      const cx = c % N, cy = (c / N) | 0;
      if (onGoal ? c === t : c !== s && Math.max(Math.abs(cx - tX), Math.abs(cy - tY)) <= 1) { found = c; break; }
      if (++nodes > maxNodes) break;
      for (let k = 0; k < 8; k++) {
        const nx = cx + DX8[k], ny = cy + DY8[k]; if (nx < 0 || ny < 0 || nx >= N || ny >= N) continue;
        const j = ny * N + nx; if (pshut[j] === pgen || !can(nx, ny)) continue;
        if (k >= 4 && (!can(nx, cy) || !can(cx, ny))) continue; // (no corner of a house or a rock cut across)
        if (W.fenceBlocks(a, cx + 0.5, cy + 0.5, nx + 0.5, ny + 0.5)) continue;
        const g = pg[c] + (k >= 4 ? 1.4142 : 1);
        if (pseen[j] !== pgen || g < pg[j]) { pseen[j] = pgen; pg[j] = g; pcame[j] = c; const hx = Math.abs(nx - tX), hy = Math.abs(ny - tY); pq.push(j, g + Math.max(hx, hy) + 0.4142 * Math.min(hx, hy)); }
      }
    }
    if (found < 0) return null;
    const tiles = []; for (let c = found; c !== -1; c = pcame[c]) tiles.push(c); tiles.reverse();
    const pts = tiles.map(i => [(i % N) + 0.5, ((i / N) | 0) + 0.5]); pts[0] = [a.x, a.y]; if (onGoal) pts[pts.length - 1] = [tx, ty];
    return pts;
  }
  const canRoute = a => { const sp = SP[a.kind]; return sp.cls === 'land' || (sp.cls === 'amph' && G.S.type[W.idx(a.x, a.y)] > T.RIVER && G.S.type[W.idx(a.tx, a.ty)] > T.RIVER); };
  function route(a) {
    const S = G.S;
    if (!canRoute(a)) return false; // (water, and the edge of the water: no way round to look for)
    if (pathBudget <= 0 || S.clock - (a.pfT || -99) < 1.6) return null; // not this frame
    pathBudget--; a.pfT = S.clock;
    if (!W.canWalk(a.x, a.y, a.tx, a.ty, true)) return false; // (another island, a pocket: no flooding the map for nothing)
    const p = beastPath(a, a.tx, a.ty, 700);
    return p && p.length ? p : false;
  }
  // nowhere to go from here: stop pushing against the rock, and think of something else
  function giveUp(a) {
    const S = G.S; const sp = SP[a.kind];
    a.noGo = { x: a.tx, y: a.ty, until: S.clock + 20 };
    a.tx = a.x; a.ty = a.y; a.moving = false; a.path = null; a.blk = 0; a.stk = 0;
    if (a.dom || a.pen || a.tamed || !sp) return;
    if (a.target && (a.state === 'chase' || a.state === 'lunge' || a.state === 'stalk' || a.state === 'flank')) { a.noPrey = { id: a.target, until: S.clock + 30 }; a.target = 0; a.onPerson = false; a.rest = Math.max(a.rest || 0, 2); a.state = 'idle'; a.t = G.rr(0.5, 1.5); }
    else if (a.state === 'wander' || a.state === 'flee') { a.state = 'idle'; a.t = G.rr(0.3, 1.2); }
  }
  const noGo = (a, x, y) => a.noGo && G.S.clock < a.noGo.until && G.dist(x, y, a.noGo.x, a.noGo.y) < 2.5;
  // strays head back towards their home range
  function homeward(a, r) {
    const dx = a.hx - a.x, dy = a.hy - a.y; const d = Math.hypot(dx, dy); if (d < 1) return null;
    const step = Math.min(d, r);
    let any = null;
    for (let k = 0; k < 7; k++) { const ang = Math.atan2(dy, dx) + (G.R() - 0.5) * (k < 4 ? 1.2 : 2.4); const x = a.x + Math.cos(ang) * step, y = a.y + Math.sin(ang) * step; if (!walkOK(a, x, y) || noGo(a, x, y)) continue; if (lineOK(a, x, y)) return [x, y]; any = any || [x, y]; }
    return any;
  }
  function pickNear(a, r, needHab) {
    const sp = SP[a.kind];
    if (a.hx !== undefined && G.S.animals.has(a.id) && !A.habitat(sp, W.idx(a.x, a.y))) { const h = homeward(a, Math.max(r, 5)); if (h) return h; }
    for (let k = 0; k < 14; k++) {
      const ang = G.R() * 6.28, d = G.R() * r;
      const x = a.x + Math.cos(ang) * d, y = a.y + Math.sin(ang) * d;
      if (!walkOK(a, x, y) || noGo(a, x, y)) continue;
      const i = W.idx(x, y);
      if (G.S.fire[i] > 0) continue;
      if ((needHab || k < 7) && !A.habitat(sp, i)) continue;
      // (a spot behind a cliff is not a place to wander to; the walk there must be open)
      if (k < 12 && a.id && !lineOK(a, x, y)) continue;
      return [x, y];
    }
    return null;
  }
  function fleeTarget(a, fx, fy, dist) {
    let dx = a.x - fx, dy = a.y - fy; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
    let any = null;
    for (const f of [1, 0.6, 0.35]) for (const ang of [0, 0.6, -0.6, 1.2, -1.2, 2, -2]) {
      const c = Math.cos(ang), s = Math.sin(ang);
      const x = a.x + (dx * c - dy * s) * dist * f, y = a.y + (dx * s + dy * c) * dist * f;
      if (!walkOK(a, x, y)) continue;
      if (lineOK(a, x, y)) return [x, y];
      any = any || [x, y];
    }
    return any;
  }
  // a coarse step (the time skip's) walks in pieces: one jump of several tiles would hop a river or a cliff
  // (the screen's steps never get there: a cheetah at full run covers half a tile in one)
  function moveTo(a, dt, sp) {
    if (A.speedHooks.length) sp *= A.speedMul(a);
    if (sp * dt <= 0.9) return moveStep(a, dt, sp);
    const n = Math.ceil(sp * dt * 1.4 / 0.9), h = dt / n;
    for (let k = 0; k < n; k++) if (moveStep(a, h, sp)) return true;
    return false;
  }
  function moveStep(a, dt, sp) {
    const S = G.S; const def = SP[a.kind];
    const fdx = a.tx - a.x, fdy = a.ty - a.y; const fd = Math.hypot(fdx, fdy);
    if (fd < 0.05) { a.moving = false; a.path = null; a.stk = 0; return true; }
    // a way around something: walk it waypoint by waypoint (dropped if the goal moved far from its end)
    let gx = a.tx, gy = a.ty;
    if (a.path) {
      const end = a.path[a.path.length - 1];
      if (G.dist(end[0], end[1], a.tx, a.ty) > 2.5) a.path = null;
      else {
        while (a.path && G.dist(a.x, a.y, a.path[a.pi][0], a.path[a.pi][1]) < 0.3) { a.pi++; if (a.pi >= a.path.length) a.path = null; }
        if (a.path) { gx = a.path[a.pi][0]; gy = a.path[a.pi][1]; }
      }
    }
    const dx = gx - a.x, dy = gy - a.y; const d = Math.hypot(dx, dy) || 1e-6;
    const i = W.idx(a.x, a.y);
    let mul = 1;
    if (def.cls === 'land' && S.type[i] === T.RIVER) mul = 0.55;
    if (def.swims) a.swim = S.type[i] === T.RIVER && S.deep[i] === 1;
    if (def.cls === 'amph') { a.swim = S.type[i] <= T.RIVER; if (a.swim && (a.kind === 'croc' || a.kind === 'hippo' || a.kind === 'seal' || a.kind === 'penguin' || a.kind === 'polarbear')) mul = a.kind === 'polarbear' ? 0.8 : 1.4; }
    if (S.biome && def.cls === 'land') mul *= 0.85 + 0.15 * G.BIOMES[S.biome[i]].speed;
    if (def.cls === 'land' && !def.climb && S.type[i] >= T.SAND) mul /= 1 + S.slope[i] * 0.14;
    const step = Math.min(d, sp * dt * mul * (0.6 + 0.4 * a.grown));
    const nx = a.x + dx / d * step, ny = a.y + dy / d * step;
    const x0 = a.x, y0 = a.y;
    let blocked = false;
    // a fence in the way: slide along it, or give up this way
    // (who walks the ground walks it as a beast of the ground — the wader in the shallows too: a heron went through a pearl shop
    // and a goose through a forge on its feet, the walk of a bird asked nothing of what stood in the way, L-631)
    const walks = def.cls !== 'air' || a.state === 'wade';
    if (walks && W.fenceBlocks(a, a.x, a.y, nx, ny)) {
      blocked = true;
      if (!W.fenceBlocks(a, a.x, a.y, nx, a.y) && walkOK(a, nx, a.y)) a.x = nx; else if (!W.fenceBlocks(a, a.x, a.y, a.x, ny) && walkOK(a, a.x, ny)) a.y = ny;
    } else if (walks && !walkOK(a, nx, ny)) {
      blocked = true;
      if (walkOK(a, nx, a.y)) a.x = nx; else if (walkOK(a, a.x, ny)) a.y = ny;
    } else { a.x = G.clamp(nx, 0.3, N - 0.3); a.y = G.clamp(ny, 0.3, N - 0.3); }
    const moved = Math.hypot(a.x - x0, a.y - y0);
    // up against a cliff or a wall: look for the way round — and if there is none, stop trying
    if (blocked) {
      a.blk = (a.blk || 0) + dt;
      a.blkSeen = 1;
      if (a.blk > 0.2 && !a.path) {
        const p = route(a);
        if (p) { a.path = p; a.pi = 0; a.blk = 0; }
        else if (p === false || a.blk > 1.6) { giveUp(a); return true; }
      } else if (a.path && a.blk > 1.2) { giveUp(a); return true; }
      if (moved < 1e-4) { a.moving = false; return false; }
    } else a.blk = 0;
    // sliding along a wall that leads nowhere: no progress towards the goal for a while
    // (only counted when it has been rubbing against something: a fast hare in the open is not "stuck")
    a.stkT = (a.stkT || 0) + dt;
    if (a.stkT >= 0.8) {
      const left = G.dist(a.x, a.y, a.tx, a.ty);
      const sameGoal = a.stkGX !== undefined && G.dist(a.stkGX, a.stkGY, a.tx, a.ty) < 1.5;
      if (a.blkSeen && sameGoal && a.stkD !== undefined && a.stkD - left < 0.1 * sp && left > 0.4) {
        a.stk = (a.stk || 0) + 1;
        if (a.stk >= 2) { if (!a.path) { const p = route(a); if (p) { a.path = p; a.pi = 0; a.stk = 0; } else if (p === false || a.stk >= 4) { giveUp(a); return true; } } else if (a.stk >= 4) { giveUp(a); return true; } }
      } else a.stk = 0;
      a.stkD = left; a.stkT = 0; a.stkGX = a.tx; a.stkGY = a.ty; a.blkSeen = 0;
    }
    if (Math.abs(dx - dy) > 0.02 || Math.abs(dx + dy) > 0.02) G.faceTo(a, dx, dy);
    a.walkPh += moved * (a.kind === 'rabbit' || a.kind === 'hare' || a.kind === 'frog' ? 6 : 8);
    a.moving = moved > 1e-4;
    return false;
  }

  A.damage = function (a, dmg, by) {
    if (a.dead) return;
    a.hp -= dmg; a.hurt = 0.3;
    if (SP[a.kind].cls !== 'water' || G.VR() < 0.5) G.FX && G.FX.blood(a.x, a.y);
    if (a.hp <= 0) return A.kill(a, by);
    const sp = SP[a.kind];
    // (by another beast: the fight's rule — the much stronger it runs from, a defender turns on it, in jaws nothing: D-297)
    if (by && by.kind && G.Luta && G.Luta.hurtBy(a, by)) return;
    if (by && a.state === 'hold' && G.Luta) G.Luta.drop(a); // (a person's spear: what it held is let go, L-1003)
    if (by && !by.kind && by.id && G.Mente) G.Mente.manHurt(a, by); // (and it remembers who did it, and that people do: D-297b)
    if (by && (sp.defend || sp.bold > 0 || a.kind === 'boar') && a.hp > a.maxHp * 0.25) { a.angry = 14; a.target = by.id; a.state = 'chase'; }
    else if (a.kind === 'wolf' && (a.raid || a.summoned)) { if (by && by.id && G.S.villagers.has(by.id)) a.target = by.id; if (a.hp < a.maxHp * 0.35) a.state = 'leave'; }
    else if (by) { const p = fleeTarget(a, by.x, by.y, 6); if (p) { a.tx = p[0]; a.ty = p[1]; a.state = 'flee'; a.t = 3; } }
  };
  A.kill = function (a, by, cause) {
    if (a.dead) return;
    a.dead = true; a.hp = 0; a.rot = 0; a.moving = false; a.z = SP[a.kind].cls === 'air' ? 0 : a.z; a.cause = cause || (by ? 'hunt' : 'other');
    const S = G.S;
    const stats = S.eco || (S.eco = { deaths: {}, born: {} });
    stats.deaths[a.kind] = (stats.deaths[a.kind] || 0) + 1;
    const cz = stats.cause || (stats.cause = {}); const ck = cz[a.kind] || (cz[a.kind] = {}); const cn = by ? (by.kind ? by.kind : 'gente') : a.cause; ck[cn] = (ck[cn] || 0) + 1;
    if (a.kind === 'wolf' && (a.raid || a.summoned)) {
      S.wolvesKilled = (S.wolvesKilled || 0) + 1;
      if (by && by.name && S._wolfLogDay !== S.day) { S._wolfLogDay = S.day; G.Village.log(`${by.name} matou um lobo defendendo a vila.`, 'wolf', a.x, a.y); }
    } else if (by && by.name && SP[a.kind].apex && S._apexLog !== S.day) { S._apexLog = S.day; G.Village.log(`${by.name} abateu ${SP[a.kind].nameA}.`, 'wolf', a.x, a.y); }
    if (SP[a.kind].cls === 'water' && !by) { a.sink = true; }
    if (by && by.kind && G.Carnage && G.Carnage.decal && SP[a.kind].cls !== 'water' && SP[a.kind].cls !== 'air' && !(a.z > 3)) G.Carnage.decal(a.x, a.y, G.rr(0.14, 0.22) * Math.min(2, SP[a.kind].size), 'pool');
    a.down = 0; G.Luta && G.Luta.onDeath(a, by, a.cause);
    if (SP[a.kind].herdMourn) {
      let n = 0;
      each(grid, a.x, a.y, 14, o => { if (o !== a && !o.dead && o.kind === a.kind && o.state !== 'flee' && !o.angry) { o.state = 'mourn'; o.target = a.id; o.t = G.rr(20, 40); n++; } });
      if (n >= 2 && (S.mournLog || -99) < S.day - 4) { S.mournLog = S.day; const w = G.Stories && G.Stories.where ? G.Stories.where(a.x, a.y).at : ''; G.Village.log(`${n} elefantes voltaram para velar o corpo de um dos seus${w}. Ficaram ali muito tempo, tocando-o com as trombas.`, 'deer', a.x, a.y); }
    }
    G.Lore && a.named && G.Lore.note('beastDied', { name: a.named, kind: a.kind, by: by && by.name ? by.name : null });
  };

  // ------------------------------ behaviours ------------------------------
  const PREYSET = {}; for (const k in SP) PREYSET[k] = new Set(SP[k].prey || []);
  const EATERS = {}; for (const k in A.eatenBy) EATERS[k] = new Set(A.eatenBy[k]);
  const SNAKE = { python: 1, viper: 1, anaconda: 1 };
  // (who reaches whom: the world's own distance — and the lived body by its skin and the beast's, D-331: G.Corpo.reach)
  const touches = (a, o, d0) => (G.Corpo ? G.Corpo.reach(a, o, d0) : G.dist(a.x, a.y, o.x, o.y) < d0);
  // the wild hunters that read a person they see (G.Luta.man, D-297b): the big cats, the bears, the wolf and the hyena, the croc
  const MAN = A.MAN = new Set(['lion', 'tiger', 'leopard', 'jaguar', 'snowleopard', 'bear', 'polarbear', 'wolf', 'hyena', 'croc']);
  // (a hunter of the air or the ground notices its prey by its senses — the old radius times A.senseMul: the wind, the cover, the
  // dark, the hidden fawn —, looked for up to HUNT_SENSE times as far; and takes only what its party can bring down, D-297)
  const HUNT_SENSE = 1.5;
  function findPrey(a, r) {
    const sp = SP[a.kind]; const ps = PREYSET[a.kind]; let best = null, bs = -1e9;
    const sense = A.senseHooks.length > 0 && sp.cls !== 'water'; const R = sense ? r * Math.min(HUNT_SENSE, A.senseBound(a)) : r;
    const Lu = G.Luta && (sp.cls === 'land' || sp.cls === 'amph') ? G.Luta : null; const party = Lu ? Lu.party(a) : 1;
    each(grid, a.x, a.y, R, p => {
      if (p === a || p.dead || p.held || p.air || p.caught || !ps.has(p.kind)) return;
      if (a.noPrey && a.noPrey.id === p.id && G.S.clock < a.noPrey.until) return;
      if (SP[p.kind].cls === 'air' && p.z > 6) return;
      if (p.z > 3 && SP[p.kind].cls !== 'air' && sp.cls !== 'air' && sp.climb !== 'tree') return;
      const d = G.dist2(a.x, a.y, p.x, p.y); if (d > R * R) return;
      if (sense) { const k = r * A.senseMul(a, p); if (d > k * k) return; }
      if (sp.cls === 'water' && !seaWater(W.idx(p.x, p.y))) return;
      if (sp.cls === 'land' && G.S.type[W.idx(p.x, p.y)] <= T.SEA) return;
      if (Lu && !Lu.canTake(a, p, party)) return;
      // weak, young and slow prey first — the wounded, the old and the spent too
      const s = -Math.sqrt(d) - (p.hp / p.maxHp) * 3 - SP[p.kind].hp / 40 + (p.grown < 1 ? 3 : 0) + (Lu ? Lu.weak(p) : 0);
      if (s > bs) { bs = s; best = p; }
    });
    return best;
  }
  A.findPrey = findPrey;
  function findCarcass(a, r) {
    let best = null, bd = r * r;
    const air = SP[a.kind].cls === 'air';
    each(grid, a.x, a.y, r, p => { if (!p.dead || p.meat <= 0 || p.held || p.sink || (p.z > 3 && !air)) return; const d = G.dist2(a.x, a.y, p.x, p.y); if (d < bd) { bd = d; best = p; } });
    return best;
  }
  function bestGrass(a, r) {
    const S = G.S; const veg = S.veg; let best = null, bv = -1;
    for (let k = 0; k < 8; k++) {
      const ang = G.R() * 6.28, d = G.R() * r; const x = a.x + Math.cos(ang) * d, y = a.y + Math.sin(ang) * d;
      if (!walkOK(a, x, y) || noGo(a, x, y)) continue; const i = W.idx(x, y); if (S.type[i] < T.SAND) continue; if (!A.habitat(SP[a.kind], i) && k < 6) continue; if (k < 7 && !lineOK(a, x, y)) continue;
      const v = veg[i] - d * 0.02; if (v > bv) { bv = v; best = [x, y]; }
    }
    return best;
  }
  const eatRate = 7; // hunger units per day while eating
  function graze(a, dt) {
    const S = G.S; const sp = SP[a.kind]; const i = W.idx(a.x, a.y); const veg = S.veg;
    let food = veg[i];
    if (sp.diet === 'browse') { if (S.treeAt[i]) food += 0.5; const oid = S.objAt[i]; const b = oid && S.bushes.get(oid); if (b && b.berries > 0) food += 0.5; }
    if (food < 0.08) return false;
    const want = eatRate * dt / DAY();
    const take = Math.min(veg[i], want * sp.app * 0.25 * a.grown);
    veg[i] -= take;
    a.hunger = Math.max(0, a.hunger - want * Math.min(1, food * 2));
    a.moving = false; a.eating = 0.4;
    return true;
  }
  function eatMeat(a, prey, dt) {
    const sp = SP[a.kind];
    // (a meal on a carcass takes its time — the pride shares it, the hyenas come for it, the vultures wait: D-299)
    const bite = Math.min(prey.meat, dt * (sp.cls === 'air' ? 3 : 1) * sp.size);
    prey.meat -= bite; a.hunger = Math.max(0, a.hunger - bite / Math.max(1, sp.app * 5));
    a.moving = false; a.eating = 0.4;
    if (prey.meat <= 0.05) { prey.meat = 0; return true; }
    return a.hunger < 0.05;
  }

  // prey reaction: flee people, predators and fire
  function fearCheck(a) {
    const S = G.S; const sp = SP[a.kind];
    // (the senses of the pillars, D-276: how far the other is noticed is the old radius times A.senseMul — the wind, the cover,
    // the dark, a mind on guard —; looked for up to as far as they can stretch for this one, A.senseBound, SENSE_MAX at most)
    const sense = A.senseHooks.length > 0; const sb = sense ? A.senseBound(a) : 1, sb2 = sb * sb;
    // (a kind with a temper toward people reads them by it — the fight's look, before this one: the hare that would freeze is not
    // sent running here at the old distance first)
    if (sp.fear > 0 && !(a.angry > 0) && !(G.Luta && G.Luta.TEMPER[a.kind])) {
      const r0 = sp.fear * (sp.defend && a.grown >= 1 ? 0.55 : 1);
      // (the nearest one noticed: one no nearer than the best so far is never asked for — the senses are the dear part)
      let v = null;
      if (sense) { const R = r0 * sb; let bd = R * R; each(vgrid, a.x, a.y, R + LAG, q => { if (q.inside || q.held || q.air || q.aboard) return; const d = G.dist2(a.x, a.y, q.x, q.y); if (d >= bd) return; const k = r0 * A.senseMul(a, q); if (d < k * k) { bd = d; v = q; } }); }
      else v = nearestVillager(a, r0);
      if (v) return v;
    }
    const eaters = EATERS[a.kind]; if (!eaters) return null;
    const rb = (sp.fear || 3) + 1.5; const r = rb * sb + LAG;
    let th = null, td = rb * rb;
    const x0 = ((a.x - r) / CELL) | 0, x1 = ((a.x + r) / CELL) | 0, y0 = ((a.y - r) / CELL) | 0, y1 = ((a.y + r) / CELL) | 0;
    for (let cy = y0; cy <= y1; cy++) for (let cx = x0; cx <= x1; cx++) {
      const l = grid.get(cx + cy * 4096); if (!l) continue;
      for (let k = 0; k < l.length; k++) {
        const p = l[k]; if (p.dead || !eaters.has(p.kind)) continue;
        if (p.z > 25 && p.state !== 'dive') continue;
        if (a.z > 3 && SP[p.kind].cls !== 'air' && SP[p.kind].climb !== 'tree') continue;
        const dx = a.x - p.x, dy = a.y - p.y; let d = dx * dx + dy * dy;
        if (p.state === 'stalk' || p.state === 'flank' || p.state === 'lunge') d *= 7; else if (p.sub > 0) d *= 9; // (and the snake creeping in the grass)
        else if (!p.moving && SNAKE[p.kind]) d *= 5; // (a snake lying still is a stick in the grass)
        // (the senses stretch a distance by sb at most: one that cannot beat the nearest so far is not asked for)
        if (sense) { if (d >= td * sb2) continue; const k = A.senseMul(a, p); d /= k * k; }
        if (d < td) { td = d; th = p; }
      }
    }
    return th;
  }


  // ------------------------------ the hunt, the feast and the trees ------------------------------
  // states in which a hunter is busy with its prey (no new prey, no new fears)
  const UP = { climb: 1, tree: 1, swing: 1, cache: 1, eat: 1 };
  const BUSY = { flee: 1, eat: 1, chase: 1, stalk: 1, pounce: 1, flank: 1, feedman: 1, lurk: 1, strike: 1, drown: 1, roll: 1, mourn: 1, cache: 1, swing: 1, climb: 1 };
  const HUNTING = { chase: 1, eat: 1, stalk: 1, pounce: 1, flank: 1, feedman: 1, strike: 1, drown: 1, roll: 1, cache: 1, mourn: 1 };
  // (the brain's states, D-290: PASSIVE where the body stays — asleep, lying, grooming: no step, the fear and the hunt still looked
  // at, the idle clock runs it —; MINDFUL a state of its own that is not busy: it looks round for danger and a meal before its step)
  const PASSIVE = {}, MINDFUL = {};
  // a tree near here, big enough to climb (the leafy ones; palms and cactus do not hold a monkey troop)
  function treeNear(x, y, r, fn) {
    const S = G.S; let best = null, bd = r * r;
    const x0 = Math.max(0, Math.floor(x - r)), x1 = Math.min(N - 1, Math.ceil(x + r)), y0 = Math.max(0, Math.floor(y - r)), y1 = Math.min(N - 1, Math.ceil(y + r));
    for (let yy = y0; yy <= y1; yy++) for (let xx = x0; xx <= x1; xx++) {
      const id = S.treeAt[yy * N + xx]; if (!id) continue; const t = S.trees.get(id);
      if (!t || t.stage !== 'grow' || t.size < 0.6 || t.kind === 'cactus') continue;
      if (fn && !fn(t)) continue;
      const d = G.dist2(x, y, t.x, t.y); if (d < bd) { bd = d; best = t; }
    }
    return best;
  }
  A.treeNear = treeNear;
  // how high in the canopy an animal sits (screen px above the ground, like the trees' sprites)
  const canopyZ = t => (t.kind === 'jungle' ? 21 : t.kind === 'baobab' ? 20 : t.kind === 'palm' ? 19 : t.kind === 'pine' || t.kind === 'snowpine' ? 17 : 14) * t.size;
  A.canopyZ = canopyZ;
  function startClimb(a, t, fast) {
    a.state = 'climb'; a.tree = t.id; a.tx = t.x + G.rr(-0.15, 0.15); a.ty = t.y + G.rr(-0.15, 0.15); a.perchZ = canopyZ(t) * G.rr(0.75, 1); a.t = fast ? 4 : 10; a.fast = !!fast;
  }
  // where a pack member waits: beside and a little beyond the prey, so a run from the leader ends in its jaws
  function flankSpot(a, L, p) {
    const ang0 = Math.atan2(p.y - L.y, p.x - L.x);
    const side = (G.hash(a.id) < 0.5 ? -1 : 1) * (0.8 + G.hash(a.id * 3) * 0.8);
    const r = 2.6 + G.hash(a.id * 7) * 1.6;
    const x = p.x + Math.cos(ang0 + side) * r + Math.cos(ang0) * 1.4, y = p.y + Math.sin(ang0 + side) * r + Math.sin(ang0) * 1.4;
    return walkOK(a, x, y) ? [x, y] : null;
  }
  // blood and flesh flying from a kill being torn apart
  function feastFX(a, c, dt) {
    a.ft = (a.ft || 0) - dt; if (a.ft > 0 || !G.FX) return;
    a.ft = G.rr(0.9, 1.8);
    const fx = G.wface(a);
    for (let k = 0; k < 5; k++) G.FX.spawn({ x: c.x + G.vrr(-0.2, 0.2), y: c.y + G.vrr(-0.2, 0.2), h: W.groundH(c.x, c.y), z: (c.z || 0) + G.vrr(1, 3), vx: G.vrr(-0.8, 0.8) + fx * 0.3, vy: G.vrr(-0.8, 0.8), vz: G.vrr(15, 40), g: 160, life: G.vrr(0.3, 0.6), s0: 1, s1: 0.4, c: k < 4 ? '#9a1a22' : '#c86a6a', k: 0 });
    if (G.Carnage && G.Carnage.decal && !(c.z > 3) && G.R() < 0.5) G.Carnage.decal(c.x + G.rr(-0.3, 0.3), c.y + G.rr(-0.3, 0.3), G.rr(0.07, 0.13), 'splat');
    if (G.VR() < 0.3) G.Audio && G.Audio.at(c.x, c.y, 'bite');
  }
  // the one being held: pinned under a cat, dragged by a crocodile, crushed in a snake's coils
  // (the hold is the fight's: G.Luta.held asks whether its holder still holds it, and the holder's step places both bodies through
  // the one door, G.Luta.place — rule 98)
  function heldDown(a, dt) { return G.Luta.held(a, dt); }
  const BEHAVE = {
    // creeping in, belly low, freezing whenever the prey lifts its head
    stalk(a, dt, sp, S) {
      const tg = S.animals.get(a.target) || S.villagers.get(a.target);
      if (!tg || tg.dead || tg.inside || tg.held || tg.air || tg.aboard || (tg.z > 3 && sp.climb !== 'tree')) { a.state = 'idle'; a.target = 0; a.crouch = 0; a.onPerson = false; return true; }
      a.crouch = 1; a.t -= dt;
      const d = G.dist(a.x, a.y, tg.x, tg.y);
      const still = !!tg.kind && Math.sin(S.clock * 1.7 + (tg.id || 0)) > 0.78;
      G.Mente && G.Mente.gesto(a, 'stalk', 0, tg.id, still ? 1 : 0);
      if (tg.kind && tg.state === 'flee' && d < 6) { a.state = 'chase'; a.t = 6; a.crouch = 0; return true; } // seen: now it is a race
      // (a person who saw it and runs: the rush now, from near; from far, the moment is gone — D-297b)
      if (!tg.kind && tg.task && tg.task.type === 'flee') { if (d < 7) { a.state = 'chase'; a.t = 6; } else { a.onPerson = false; if (!G.Luta.calmed(a, tg)) { a.state = 'idle'; a.target = 0; } a.rest = G.rr(6, 12); } a.crouch = 0; return true; }
      // a pride waits for its flankers — a few seconds, no more
      let wait = false;
      if ((sp.pride || sp.pack) && a.t > 9) { for (const o of packOf(a)) if (o.state === 'flank' && o.moving) { wait = true; break; } }
      if (d < (sp.stalk ? 3.4 : 2.2) && !wait) {
        a.crouch = 0;
        if (sp.stalk) { a.state = 'pounce'; a.pounce = 0.001; a.px = a.x; a.py = a.y; G.Mente && G.Mente.gesto(a, 'pounce', undefined, tg.id); }
        else a.state = 'chase';
        a.t = 6; for (const o of packOf(a)) if (o.state === 'flank') { o.state = 'chase'; o.t = 7; o.crouch = 0; }
        return true;
      }
      if (!tg.kind && d > 13) { a.onPerson = false; a.crouch = 0; if (!G.Luta.calmed(a, tg)) { a.state = 'idle'; a.target = 0; } a.rest = G.rr(4, 8); return true; } // (the person walked off out of reach)
      if (a.t <= 0 || d > 15) { a.state = 'chase'; a.t = 6; a.crouch = 0; for (const o of packOf(a)) if (o.state === 'flank') { o.state = 'chase'; o.t = 7; o.crouch = 0; } return true; }
      if (wait && d < 5) { a.moving = false; return true; }
      if (still) { a.moving = false; return true; }
      // (on a person: belly low, slow while they stand at their work, keeping up while they walk)
      a.tx = tg.x; a.ty = tg.y; moveTo(a, dt, tg.kind ? sp.sp * 0.42 : tg.moving ? Math.max(sp.sp * 0.85, 1.3) : sp.sp * 0.5);
      return true;
    },
    // a pack member circling round to the far side, low in the grass
    flank(a, dt, sp, S) {
      const tg = S.animals.get(a.target);
      if (!tg || tg.dead) { a.state = 'idle'; a.target = 0; a.crouch = 0; return true; }
      a.crouch = 1; a.t -= dt;
      G.Mente && G.Mente.gesto(a, 'stalk', 0, tg.id, a.moving ? 0 : 1);
      if (tg.state === 'flee' && G.dist(a.x, a.y, tg.x, tg.y) < 5) { a.state = 'chase'; a.t = 7; a.crouch = 0; return true; }
      if (a.t <= 0) { a.state = 'chase'; a.t = 6; a.crouch = 0; return true; }
      if (G.dist(a.x, a.y, a.tx, a.ty) > 0.3) moveTo(a, dt, sp.sp * 1.15); else { a.moving = false; G.faceTo(a, tg.x - a.x, tg.y - a.y); }
      return true;
    },
    // the leap: the body in the air, the claws out, the weight of the cat bringing the prey down
    pounce(a, dt, sp, S) {
      const tg = S.animals.get(a.target) || S.villagers.get(a.target);
      if (!tg || tg.dead || tg.inside || tg.held) { a.state = 'idle'; a.pounce = 0; a.target = 0; return true; }
      a.pounce += dt / 0.42; const f = Math.min(1, a.pounce);
      const nx = a.px + (tg.x - a.px) * f, ny = a.py + (tg.y - a.py) * f;
      if (walkOK(a, nx, ny)) { a.x = nx; a.y = ny; }
      G.faceTo(a, tg.x - a.px, tg.y - a.py); a.moving = true;
      if (f < 1) return true;
      a.pounce = 0; a.moving = false;
      if (G.dist(a.x, a.y, tg.x, tg.y) > 1.4) { a.state = 'chase'; a.t = 4; return true; } // a miss: one short sprint
      if (tg.kind) { G.Luta.pounced(a, tg); if (a.state === 'pounce') { a.state = 'chase'; a.t = 4; } }
      else {
        G.Audio && G.Audio.at(a.x, a.y, 'bite'); a.bite = 0.3; a.blood = Math.max(a.blood || 0, 0.5);
        tg.lastBeast = a.kind; tg.lastBeastId = a.id;
        // thrown to the ground under the weight of the cat: a warrior may get up, a lone woodcutter rarely does
        const armed = tg.role === 'guerreiro' || tg.role === 'arqueiro' || tg.unit; const dmg = 34 + sp.hp * 0.16;
        tg.downT = S.clock + (armed ? 1 : 2.6); tg.stagT = tg.downT;
        G.Carnage && G.Carnage.onHit(a, tg, dmg, tg.hp - dmg <= 0);
        G.Vg.damage(tg, dmg, 'beast', false); G.FX && G.FX.blood(tg.x, tg.y);
        if (!S.villagers.has(tg.id)) afterManKill(a, tg, sp); else { G.Vg.emote(tg, 'fear', 3); a.state = 'chase'; a.t = 6; }
      }
      return true;
    },
    // at the body of a person: drag it to cover, then eat — an arm, a leg, the belly
    feedman(a, dt, sp, S) {
      const C = G.Carnage; const cp = C && C.get(a.corpse);
      a.t -= dt;
      if (!cp || cp.claim || C.stage(cp) === 'bones' || a.t <= 0 || (cp.eaten || 0) >= 1 || a.hunger < 0.02) { if (cp) cp.bdrag = 0; a.state = 'idle'; a.t = 3; a.rest = G.rr(20, 40); a.corpse = 0; a.dragTo = null; return true; }
      // the living come with spears and fire: it lets go (the bolder it is, the longer it stays)
      const v = nearestVillager(a, 3.4, q => q.age >= 14 && !q.captive);
      if (v && G.R() < dt * (1.2 - sp.bold)) { cp.bdrag = 0; const p = fleeTarget(a, v.x, v.y, 7); if (p) { a.tx = p[0]; a.ty = p[1]; } a.state = 'flee'; a.t = 3; a.corpse = 0; return true; }
      const d = G.dist(a.x, a.y, cp.x, cp.y);
      if (d > 0.75 && !cp.bdrag) { a.tx = cp.x; a.ty = cp.y; moveTo(a, dt, sp.sp * 1.1); return true; }
      if (a.dragT > 0) { // dragging it by the neck, away from the open
        if (!a.dragTo) { const tr = treeNear(cp.x, cp.y, 7); a.dragTo = tr ? [tr.x + 0.3, tr.y + 0.3] : [cp.x + G.rr(-3, 3), cp.y + G.rr(-3, 3)]; }
        a.tx = a.dragTo[0]; a.ty = a.dragTo[1];
        const done = moveTo(a, dt, sp.sp * 0.45); G.Mente && G.Mente.gesto(a, 'drag', 0);
        const fx = G.wface(a); cp.bdrag = 1; cp.x = a.x + fx * 0.45; cp.y = a.y - fx * 0.45;
        a.dragT -= dt; if (done || a.dragT <= 0) { a.dragT = 0; cp.bdrag = 0; }
        return true;
      }
      a.moving = false; a.eating = 0.4; a.blood = 1; a.state = 'feedman'; G.faceTo(a, cp.x - a.x, cp.y - a.y); G.Mente && G.Mente.gesto(a, 'tear', 0);
      a.mt = (a.mt || 0) - dt;
      if (a.mt <= 0) { a.mt = G.rr(1.3, 2.3); C.maul(cp, a); a.hunger = Math.max(0, a.hunger - 0.12); feastFX(a, cp, 1); }
      return true;
    },
    // the leopard hauls its kill up into a tree
    cache(a, dt, sp, S) {
      const c = S.animals.get(a.target); const tr = S.trees.get(a.tree);
      a.t -= dt;
      if (!c || !c.dead || c.meat <= 0 || !tr || a.t <= 0) { a.state = 'eat'; a.cached = true; return true; }
      const fx = G.wface(a); G.Mente && G.Mente.gesto(a, 'drag', 0, c.id);
      if (G.dist(a.x, a.y, tr.x, tr.y) > 0.3) { a.tx = tr.x; a.ty = tr.y; moveTo(a, dt, sp.sp * 0.5); c.x = a.x + fx * 0.4; c.y = a.y - fx * 0.3; return true; }
      a.z = Math.min(canopyZ(tr) * 0.7, (a.z || 0) + dt * 14); c.x = a.x + fx * 0.3; c.y = a.y; c.z = a.z;
      if (a.z >= canopyZ(tr) * 0.7 - 0.1) { a.state = 'eat'; a.cached = true; a.t = 30; a.perch = tr.id; }
      return true;
    },
    // a crocodile waiting under the surface at the edge of the river
    lurk(a, dt, sp, S) {
      a.sub = 1; a.moving = false; a.t -= dt;
      if (a.t <= 0 || S.type[W.idx(a.x, a.y)] > T.RIVER) { a.state = 'idle'; a.sub = 0; a.t = 2; return true; }
      a.scan -= dt; if (a.scan > 0) return true; a.scan = 0.4;
      const ok = p => p && !p.dead && dWater[W.idx(p.x, p.y)] <= 1 && G.dist(a.x, a.y, p.x, p.y) < 2.8;
      let p = a.target && S.animals.get(a.target); if (!ok(p)) p = findPrey(a, 3);
      if (ok(p)) { a.target = p.id; a.state = 'strike'; a.t = 2.2; a.sub = 0; G.FX && G.FX.splash(a.x, a.y, 0.8); G.Mente && G.Mente.gesto(a, 'strike', undefined, p.id); G.Luta && G.Luta.begin(a, p); return true; }
      // a person at the water's edge, alone
      if (a.hunger > 0.5 || a.legend) {
        const v = nearestVillager(a, 2.6, q => !q.aboard && dWater[W.idx(q.x, q.y)] <= 1 && crowdAt(q.x, q.y, 3) <= 1);
        if (v && G.R() < sp.bold * 0.5) { a.target = v.id; a.state = 'strike'; a.t = 2.2; a.sub = 0; a.onPerson = true; G.FX && G.FX.splash(a.x, a.y, 0.8); G.Mente && G.Mente.gesto(a, 'strike', undefined, v.id); if (G.Luta) { G.Luta.count('caca-gente'); G.Luta.count('caca-gente:croc'); } }
      }
      return true;
    },
    // out of the water like a thrown log
    strike(a, dt, sp, S) {
      const tg = S.animals.get(a.target) || S.villagers.get(a.target);
      a.t -= dt;
      if (!tg || tg.dead || tg.inside || tg.held || a.t <= 0) { a.state = 'idle'; a.target = 0; a.onPerson = false; return true; }
      const d = G.dist(a.x, a.y, tg.x, tg.y);
      if (touches(a, tg, 0.9)) {
        a.bite = 0.3; G.Audio && G.Audio.at(a.x, a.y, 'bite'); G.FX && G.FX.splash(a.x, a.y, 1);
        if (tg.kind) { if (!G.Luta.hold(a, tg, G.Luta.K.CROC)) { A.damage(tg, 14, a); a.state = tg.dead ? 'eat' : 'idle'; a.t = tg.dead ? 20 : 1; a.carc = !!tg.dead; if (!tg.dead) a.target = 0; } } // (a kept beast: a bite, no hold)
        else { tg.lastBeast = a.kind; tg.lastBeastId = a.id; tg.downT = S.clock + 2.2; G.Vg.damage(tg, 22, 'beast', false); G.FX && G.FX.blood(tg.x, tg.y); if (!S.villagers.has(tg.id)) afterManKill(a, tg, sp); else { G.Vg.emote(tg, 'fear', 3); a.state = 'roll'; a.roll = 1.6; a.t = 1.6; } }
        return true;
      }
      a.tx = tg.x; a.ty = tg.y; moveTo(a, dt, sp.run * 1.9);
      return true;
    },
    // dragging the prey into deep water
    drown(a, dt, sp, S) {
      const tg = S.animals.get(a.target); a.t -= dt;
      if (!tg || tg.dead) { a.state = tg && tg.dead ? 'eat' : 'idle'; a.t = 20; return true; }
      if (a.dz) { a.tx = a.dz[0]; a.ty = a.dz[1]; }
      if (moveTo(a, dt, sp.sp * 0.8) || a.t <= 0) { a.state = 'roll'; a.roll = 2.6; a.t = 2.6; }
      return true;
    },
    // the death roll: over and over in the churning water
    roll(a, dt, sp, S) {
      a.roll -= dt; a.moving = false;
      const tg = S.animals.get(a.target) || S.villagers.get(a.target);
      if (G.FX && G.VR() < dt * 10) G.FX.splash(a.x + G.vrr(-0.4, 0.4), a.y + G.vrr(-0.4, 0.4), 0.5);
      a.rd = (a.rd || 0) - dt;
      if (tg && !tg.dead && a.rd <= 0) {
        a.rd = 0.45;
        if (tg.kind) A.damage(tg, 12, a);
        else { G.Vg.damage(tg, 14, 'beast', false); if (!S.villagers.has(tg.id)) { a.roll = 0; afterManKill(a, tg, sp); return true; } }
      }
      if (G.Carnage && G.Carnage.decal && G.R() < dt * 2) G.Carnage.decal(a.x + G.rr(-0.4, 0.4), a.y + G.rr(-0.4, 0.4), 0.2, 'splat');
      if (a.roll <= 0) { a.roll = 0; if (tg && tg.dead && tg.kind) { a.state = 'eat'; a.t = 25; a.carc = true; } else { a.state = 'idle'; a.t = 2; } }
      return true;
    },
    // the elephants come back to the body of one of their own, and stand there, touching it with their trunks
    mourn(a, dt, sp, S) {
      const c = S.animals.get(a.target); a.t -= dt;
      if (!c || a.t <= 0) { a.state = 'idle'; a.t = 3; a.target = 0; return true; }
      const ang = G.hash(a.id) * 6.28; const tx = c.x + Math.cos(ang) * 1.6, ty = c.y + Math.sin(ang) * 1.6;
      if (G.dist(a.x, a.y, tx, ty) > 0.3) { a.tx = tx; a.ty = ty; moveTo(a, dt, sp.sp * 0.6); }
      else { a.moving = false; G.faceTo(a, c.x - a.x, c.y - a.y); G.Mente && G.Mente.gesto(a, 'mourn', 0, c.id); }
      return true;
    },
    // up the trunk into the canopy
    climb(a, dt, sp, S) {
      const tr = S.trees.get(a.tree); a.t -= dt;
      if (!tr || tr.stage !== 'grow' || a.t <= 0) { a.state = 'idle'; a.z = 0; a.perch = 0; a.t = 1; return true; }
      if (G.dist(a.x, a.y, a.tx, a.ty) > 0.15 && !(a.z > 0.5)) { moveTo(a, dt, (a.fast ? sp.run : sp.sp) * (sp.arbor === true ? 3 : 1)); return true; }
      a.moving = true; a.walkPh += dt * 6;
      a.z = Math.min(a.perchZ, (a.z || 0) + dt * (a.fast ? 26 : 12) * (sp.arbor === true ? 0.3 : 1));
      if (a.z >= a.perchZ - 0.05) { a.state = 'tree'; a.perch = tr.id; a.moving = false; a.t = sp.arbor === true ? G.rr(60, 200) : G.rr(6, 22); }
      return true;
    },
    // in the canopy: eating, grooming, watching — then a swing on a vine to the next tree, or down
    tree(a, dt, sp, S) {
      const tr = S.trees.get(a.perch);
      if (!tr || tr.stage !== 'grow') { a.state = 'idle'; a.z = 0; a.perch = 0; a.t = 1; if (!walkOK(a, a.x, a.y)) A.aside(a, 4); return true; } // (down where a tree stood: on a ground it stands on — the work that cut the tree stands there, L-692)
      a.moving = false; a.t -= dt;
      if (sp.diet === 'browse' || sp.diet === 'omni') { if (a.hunger > 0.2 && G.R() < dt * 0.5) { a.hunger = Math.max(0, a.hunger - (tr.fruit > 0 ? 0.25 : 0.1)); a.eating = 0.8; if (tr.fruit > 0) tr.fruit = Math.max(0, tr.fruit - 0.25); } }
      if (sp.climb === 'tree' && a.target && S.animals.get(a.target) && S.animals.get(a.target).dead) return false; // (a leopard eating in its tree: the eat state carries on)
      if (a.t > 0) return true;
      if (sp.arbor === 'troop') {
        const L = a.leader && S.animals.get(a.leader);
        // follow the troop: the next tree is in the direction the leader went
        const next = treeNear(L && L !== a && !L.dead ? L.x : a.x + G.rr(-3, 3), L && L !== a && !L.dead ? L.y : a.y + G.rr(-3, 3), 4.5, t => t.id !== tr.id && G.dist(t.x, t.y, tr.x, tr.y) > 1.2 && G.dist(t.x, t.y, tr.x, tr.y) < 5);
        if (next && G.R() < 0.75) { a.state = 'swing'; a.swing = 0.001; a.sw0 = [a.x, a.y, a.z]; a.sw1 = [next.x + G.rr(-0.15, 0.15), next.y + G.rr(-0.15, 0.15), canopyZ(next) * G.rr(0.75, 1)]; a.tree = next.id; G.faceTo(a, next.x - a.x, next.y - a.y); return true; }
        if (G.R() < 0.35 || a.hunger > 0.6) { a.state = 'idle'; a.z = 0; a.perch = 0; a.t = G.rr(4, 10); return true; } // down to drink and forage
        a.t = G.rr(5, 14); return true;
      }
      if (sp.arbor === true) { // the sloth: once in a long while, to the tree next door
        const next = treeNear(a.x, a.y, 2.2, t => t.id !== tr.id);
        if (next && G.R() < 0.3) { a.state = 'swing'; a.swing = 0.001; a.slow = 1; a.sw0 = [a.x, a.y, a.z]; a.sw1 = [next.x, next.y, canopyZ(next) * 0.85]; a.tree = next.id; return true; }
        a.t = G.rr(60, 200); return true;
      }
      a.state = 'idle'; a.z = 0; a.perch = 0; a.t = G.rr(2, 6); return true; // the cats come down
    },
    // from tree to tree on a vine: the arc dips in the middle
    swing(a, dt, sp, S) {
      a.swing += dt / (a.slow ? 40 : 1.15); const f = Math.min(1, a.swing);
      const [x0, y0, z0] = a.sw0, [x1, y1, z1] = a.sw1;
      a.x = x0 + (x1 - x0) * f; a.y = y0 + (y1 - y0) * f; a.z = z0 + (z1 - z0) * f - Math.sin(f * Math.PI) * (a.slow ? 2 : 7);
      a.moving = true;
      if (f >= 1) { a.swing = 0; a.slow = 0; a.state = 'tree'; a.perch = a.tree; a.z = z1; a.moving = false; a.t = sp.arbor === true ? G.rr(80, 220) : G.rr(4, 12); if (G.VR() < 0.2) G.Audio && G.Audio.at(a.x, a.y, 'monkey'); }
      return true;
    },
  };
  // (a state of another module's — the brain's, the fight's, the world's around: D-276 — joins the table here, with its flags)
  A.BEHAVE = BEHAVE;
  A.behave = function (name, fn, o) { BEHAVE[name] = fn; o = o || {}; if (o.busy) BUSY[name] = 1; if (o.hunting) HUNTING[name] = 1; if (o.up) UP[name] = 1; if (o.mindful && !o.busy) MINDFUL[name] = 1; };
  A.isBusy = st => !!BUSY[st]; A.isHunting = st => !!HUNTING[st];
  A.passive = name => { PASSIVE[name] = 1; }; A.isPassive = st => !!PASSIVE[st];
  // (the primitives the brain and the fight move a beast with)
  A.moveTo = (a, dt, speed) => moveTo(a, dt, speed);
  A.fleeTarget = (a, x, y, d) => fleeTarget(a, x, y, d);
  A.pickNear = (a, r, hab) => pickNear(a, r, hab);
  A.startClimb = (a, t, fast) => startClimb(a, t, fast);
  A.deepSpot = a => { distances(); return deepSpot(a); }; // (asked by the save's load too — the croc's hold, fauna-luta.js — before any step made the maps: L-1933)
  A.waterD = i => (dWater ? dWater[i] : 99);
  A.seaD = i => (dSea ? dSea[i] : 99); // (how far from the sea — the band of the seal, the walrus, the penguin)
  A.riverNear = i => riverNear(i);
  // run from (x, y): the herd that runs runs together (the leader's way, when it runs too), up from a branch first
  A.flee = function (a, x, y, dist) {
    let p = fleeTarget(a, x, y, dist || 6); if (!p) return false;
    const sp = SP[a.kind]; const L = a.leader && G.S.animals.get(a.leader);
    if (L && !L.dead && L.state === 'flee' && sp.herd && sp.herd[1] >= 4 && G.dist(a.x, a.y, L.x, L.y) < 6) { const bx = p[0] * 0.6 + (L.tx + a.x - L.x) * 0.4, by = p[1] * 0.6 + (L.ty + a.y - L.y) * 0.4; if (walkOK(a, bx, by) && lineOK(a, bx, by)) p = [bx, by]; }
    a.tx = p[0]; a.ty = p[1]; a.state = 'flee'; a.t = 2.5; a.angry = 0; if (a.z > 3) { a.z = 0; a.perch = 0; }
    return true;
  };
  // the others of the same pack, pride or clan
  function packOf(a) {
    const out = []; const L = a.leader || a.id;
    each(grid, a.x, a.y, 14, o => { if (o !== a && !o.dead && o.kind === a.kind && (o.leader === L || o.id === L)) out.push(o); });
    return out;
  }
  A.packOf = packOf;
  // (the world around the beasts, D-300: a state of another module walks with the stride of every state here, fences, ways
  // round and the stride's hooks included, and looks round with the world's own fear scan)
  A.moveTo = moveTo; A.fearOf = fearCheck;
  // deep water a little way from the shore, for the drowning
  function deepSpot(a) {
    distances(); // (the shore's distances may not be built yet: a held prey given back at a load asks first — L-1909)
    const S = G.S; let best = null, bd = -1;
    for (let k = 0; k < 12; k++) { const ang = k / 12 * 6.28; const x = a.x + Math.cos(ang) * 1.6, y = a.y + Math.sin(ang) * 1.6; if (!W.inb(x, y)) continue; const i = W.idx(x, y); if (S.type[i] > T.RIVER) continue; const d = dLand[i]; if (d > bd) { bd = d; best = [x, y]; } }
    return best;
  }
  // a person killed by a beast: it stays with the body
  function afterManKill(a, v, sp) {
    noteManEater(a); a.onPerson = false; a.target = 0;
    const cp = G.Carnage && G.Carnage.byVid ? G.Carnage.byVid(v.id) : null;
    if (cp && (sp.stalk || sp.pack || sp.pride || sp.apex || a.legend)) { a.state = 'feedman'; a.corpse = cp.id; a.t = 45; a.dragT = sp.stalk && !a.legend ? G.rr(3, 6) : 0; a.dragTo = null; a.mt = 1.2; }
    else { a.hunger = Math.max(0, a.hunger - 0.5); a.state = 'idle'; a.rest = 20; }
  }
  function landAI(a, dt) {
    const S = G.S; const sp = SP[a.kind];
    // pinned under a cat, in a crocodile's jaws, in a snake's coils, thrown down: nothing left to decide (before its own anger: a
    // moose that charged and was pulled down does not walk on under the wolves)
    if (heldDown(a, dt)) return;
    // angry defenders & territorial giants charge whoever hurt them (a beast: the fight's blow — the horns, the hooves, the jaws)
    if (a.angry > 0) {
      a.angry -= dt;
      const v = S.villagers.get(a.target) || S.animals.get(a.target);
      // (a prey that drives a hunter off does not run it down: the hunter that runs is let go a few strides on)
      const off = v && v.kind && v.state === 'flee' && !A.predator(a.kind) && G.dist(a.x, a.y, v.x, v.y) > 3.5;
      if (v && !off && !v.dead && !v.inside && !v.held && G.dist(a.x, a.y, v.x, v.y) < 16) {
        a.tx = v.x; a.ty = v.y; a.state = 'chase';
        if (touches(a, v, 0.6 + sp.size * 0.3)) { if (v.kind) G.Luta.strike(a, v, dt); else bite(a, v, dt); return; }
        moveTo(a, dt, sp.run * 0.95); return;
      }
      a.angry = 0; a.state = 'idle';
    }
    if (a.tamed && guardAI(a, dt)) return;
    const own = BEHAVE[a.state];
    if (own && !MINDFUL[a.state] && own(a, dt, sp, S)) return;
    a.scan -= dt;
    const hungry = a.hunger > (sp.diet === 'carn' || sp.diet === 'scav' ? 0.42 : 0.3);
    if (a.scan <= 0) {
      // (asleep or lying down, it looks round half as often: it notices later, and the world spends less on it — D-295)
      a.scan = (0.45 + G.R() * 0.3) * (PASSIVE[a.state] ? 2 : 1);
      // a person in sight: a wild beast reads them by its temper — the hunter hunts, gives way, warns or keeps an eye on them;
      // the deer watches and runs, the hare freezes and bolts, the viper slips off or strikes, the giant warns and charges —;
      // none walks on as if nobody were there (the fight's reading, D-297b, D-297c). The watch waits for the rest of this look
      const man = G.Luta.TEMPER[a.kind] && (!HUNTING[a.state] || a.state === 'eat') && !a.tamed && !a.legend ? G.Luta.man(a, sp) : null;
      if (man === true) return;
      if (!HUNTING[a.state] && !a.tamed && !a.legend) {
        const th = fearCheck(a);
        // (it stands, it rings its young, it climbs, it runs — and calls the alarm: the fight's reaction, D-297)
        if (th && a.state !== 'lunge') G.Luta.react(a, th, 1, false);
        const i = W.idx(a.x, a.y);
        if (S.fire[i] > 0 || S.fire[Math.min(N * N - 1, i + 1)] > 0 || S.fire[Math.max(0, i - 1)] > 0) { const p = fleeTarget(a, a.x + G.rr(-0.5, 0.5), a.y + G.rr(-0.5, 0.5), 6); if (p) { a.tx = p[0]; a.ty = p[1]; a.state = 'flee'; a.t = 2.5; } }
      }
      // hunters look for a meal
      if ((sp.diet === 'carn' || sp.diet === 'omni' || sp.diet === 'scav') && !BUSY[a.state] && a.rest <= 0 && a.grown >= 0.4) {
        if (sp.diet === 'scav' || (hungry && G.R() < 0.5)) { const c = findCarcass(a, sp.diet === 'scav' ? 14 : 8); if (c) { a.target = c.id; a.state = 'chase'; a.carc = true; } }
        if (a.state !== 'chase' && hungry && (sp.diet === 'carn' || a.hunger > 0.6) && a.grown >= 0.6) {
          // packs share their leader's quarry (the one it chases or already holds)
          const L = a.leader && S.animals.get(a.leader);
          let p = L && !L.dead && (L.state === 'chase' || L.state === 'hold') && L.target && !L.carc ? S.animals.get(L.target) : null;
          if (p && a.noPrey && a.noPrey.id === p.id && S.clock < a.noPrey.until) p = null; // (the one that hurt it: let be)
          // the pride closes in: while the leader creeps, the others take places on the far side of the prey
          if ((!p || p.dead) && L && !L.dead && L.state === 'stalk' && L.target && (sp.pack || sp.pride)) {
            const q = S.animals.get(L.target);
            if (q && !q.dead) { const f = flankSpot(a, L, q); if (f) { a.tx = f[0]; a.ty = f[1]; a.state = 'flank'; a.target = q.id; a.t = 9; a.carc = false; return; } }
          }
          if (!p || p.dead) p = findPrey(a, sp.ambush ? 6 : sp.stalk || sp.pack ? 12 : 10);
          if (p) {
            a.target = p.id; a.carc = false; const dd = G.dist(a.x, a.y, p.x, p.y);
            if (a.kind === 'croc' && S.type[W.idx(a.x, a.y)] <= T.RIVER) { a.state = 'lurk'; a.sub = 1; a.t = 30; }
            else if ((sp.stalk || (sp.pack && !a.leader)) && dd > 3.2 && !p.caught) { a.state = 'stalk'; a.t = 16; }
            else { a.state = sp.ambush && dd > 1.5 ? 'lunge' : 'chase'; a.t = 9; }
            if (a.state !== 'lurk' && a.state !== 'lunge') G.Luta.begin(a, p); // (an ambusher's hunt begins at its strike)
          } else if (a.kind === 'croc' && S.type[W.idx(a.x, a.y)] <= T.RIVER && dLand[W.idx(a.x, a.y)] <= 1) { a.state = 'lurk'; a.sub = 1; a.t = 25; a.target = 0; }
          else if ((sp.bold > 0 && a.hunger > 0.7 && !a.tamed && !(MAN && MAN.has(a.kind))) || (a.legend && a.hunger > 0.35)) {
            // hungry and bold: a lone person looks like prey (a legend fears no crowd; the wild hunters the fight reads, above)
            const night = G.isNight();
            const v = nearestVillager(a, a.legend ? 10 : a.kind === 'croc' ? 2.6 : 6, v => v.age >= 0 && (a.legend || crowdAt(v.x, v.y, 3) <= 1) && (a.legend || a.kind !== 'croc' || S.type[W.idx(v.x, v.y)] <= T.RIVER || (dWater[W.idx(v.x, v.y)] <= 1)));
            if (v && G.R() < (a.legend ? 0.7 : sp.bold * (night ? 1.6 : 0.8))) { a.target = v.id; a.state = sp.stalk && !a.legend && G.dist(a.x, a.y, v.x, v.y) > 3.2 ? 'stalk' : 'chase'; a.t = a.legend ? 14 : a.state === 'stalk' ? 14 : 8; a.carc = false; a.onPerson = true; }
          }
        }
      }
      // (nothing better came of this look: the person it saw, it watches)
      if (man && !HUNTING[a.state] && !BUSY[a.state] && !(a.angry > 0) && a.state !== 'eye' && a.state !== 'shy' && a.state !== 'curioso') G.Luta.eye(a, man); // (the curious one gone to look at a person is already looking — the watch took it back from its look, L-1038)
    }
    // (the brain's own states with a step: after the look round for danger and a meal, which may have changed the state)
    if (MINDFUL[a.state] && BEHAVE[a.state](a, dt, sp, S)) return;
    if (a.rest > 0) a.rest -= dt;
    a.t -= dt;
    switch (a.state) {
      case 'flee': if (moveTo(a, dt, sp.run * (0.7 + 0.3 * a.hp / a.maxHp) * (a.grown < 1 ? 0.85 : 1)) || a.t <= 0) { a.state = 'idle'; a.t = G.rr(0.5, 2); } return;
      case 'lunge': case 'chase': {
        const tg = S.animals.get(a.target) || S.villagers.get(a.target);
        if (!tg || tg.held || tg.inside || (tg.air) || (!a.carc && tg.dead && tg.meat <= 0) || (a.carc && (!tg.dead || tg.meat <= 0))) { a.state = 'idle'; a.target = 0; a.onPerson = false; return; }
        // (a charge that is over is no hunt: a zebra whose anger at a crocodile ran out does not go on to chase it and eat it — the
        // chase of a live beast is a hunter's, after one of its prey, L-1000)
        if (!a.carc && tg.kind && !tg.dead && !PREYSET[a.kind].has(tg.kind) && !a.tamed) { a.state = 'idle'; a.target = 0; a.t = G.rr(0.5, 1.5); return; }
        const d = G.dist(a.x, a.y, tg.x, tg.y);
        if (a.state === 'lunge') { // ambushers creep in low and slow, then strike
          if (d < 1.9) { a.state = 'chase'; a.t = 3; if (tg.kind) G.Luta.begin(a, tg); return; }
          if (a.t <= 0 || d > 8) { a.state = 'idle'; a.target = 0; a.rest = 3; return; }
          a.tx = tg.x; a.ty = tg.y; moveTo(a, dt, sp.sp * 0.55);
          return;
        }
        if (tg.dead) {
          // a carcass others are eating: it takes it, it scuffles for it, or it waits its turn (the fight's claim, D-299)
          if (d < 1.8 && !G.Luta.claim(a, tg)) return;
          if (d < 0.7) { a.state = 'eat'; a.t = 20; return; } a.tx = tg.x; a.ty = tg.y; moveTo(a, dt, sp.sp * 1.3); return;
        }
        // (a person's hunt given up: it goes off — L-1007f — and does not stand about where the town comes for it)
        if ((a.t <= 0 && !tg.kind) || d > 16) { a.onPerson = false; if (tg.kind || !G.Luta.calmed(a, tg)) { a.state = 'idle'; a.target = 0; } a.rest = G.rr(6, 12); return; }
        // (a person it is not hunting and no longer angry at: the charge is over — it goes off, L-1007f)
        if (!tg.kind && !a.onPerson && !(a.angry > 0) && !a.tamed && !a.summoned && !a.raid && !a.legend) { if (!G.Luta.calmed(a, tg)) { a.state = 'idle'; a.target = 0; a.t = G.rr(0.5, 1.5); } return; }
        // a beast: the fight's chase — the breath, the jinks, the test of the herd, the takedown
        if (tg.kind) { G.Luta.chase(a, tg, dt, sp); return; }
        if (touches(a, tg, 0.55 + sp.size * 0.25)) { bite(a, tg, dt); return; }
        a.tx = tg.x; a.ty = tg.y; moveTo(a, dt, sp.run * (sp.ambush ? 1.25 : a.t > 5.5 ? 1.3 : 1.02));
        return;
      }
      case 'eat': {
        const c = S.animals.get(a.target);
        if (!c || !c.dead || c.meat <= 0 || a.t <= 0) { a.state = 'idle'; a.target = 0; a.t = G.rr(2, 5); if (a.z > 3 && !sp.arbor) { a.z = 0; a.perch = 0; } return; }
        // a leopard does not eat in the open: up the tree with it, out of the hyenas' reach
        if (sp.climb === 'tree' && !c.z && c.meat > 2 && SP[c.kind].meat <= 14 && !a.cached) { const tr = treeNear(c.x, c.y, 6); if (tr) { a.state = 'cache'; a.tree = tr.id; a.t = 14; return; } }
        if (c.z > 3) a.z = c.z; G.faceTo(a, c.x - a.x, c.y - a.y);
        if (G.Luta.feeding(a, c, dt, sp)) return; // (the meal's gesture; a snake swallows whole)
        if (sp.diet === 'carn' || sp.apex || sp.diet === 'scav') { a.blood = Math.min(1, (a.blood || 0) + dt * 0.4); c.gore = 1; feastFX(a, c, dt); }
        if (eatMeat(a, c, dt)) { a.state = 'idle'; a.target = 0; a.t = G.rr(3, 8); a.rest = G.rr(10, 25); a.cached = false; }
        return;
      }
      case 'graze': {
        if (!graze(a, dt) || a.hunger < 0.05 || a.t <= 0) { a.state = 'idle'; a.t = G.rr(0.5, 2); }
        return;
      }
      case 'wander': if (moveTo(a, dt, sp.sp * (a.seek ? 1.2 : 1))) { a.state = hungry && sp.diet !== 'carn' ? 'graze' : 'idle'; a.seek = false; a.t = hungry ? G.rr(3, 8) : G.rr(1.5, 5); } return;
    }
    // idle: eat, follow the herd, or roam the habitat
    a.moving = false;
    if (a.t > 0) return;
    if (sp.arbor && !(a.z > 3)) { const tr = treeNear(a.x, a.y, sp.arbor === true ? 6 : 4); if (tr && G.R() < (sp.arbor === true ? 1 : 0.75)) { startClimb(a, tr, false); return; } }
    if (sp.climb === 'tree' && !hungry && !G.isNight() && G.R() < 0.25) { const tr = treeNear(a.x, a.y, 4); if (tr) { startClimb(a, tr, false); a.t = G.rr(20, 50); return; } }
    if (a.kind === 'croc' && S.type[W.idx(a.x, a.y)] <= T.RIVER && dLand[W.idx(a.x, a.y)] <= 1 && G.R() < 0.4) { a.state = 'lurk'; a.sub = 1; a.t = G.rr(15, 30); a.target = 0; return; }
    // migrants, guardians and legends keep to the place the god gave them
    if (a.mig || a.tamed || a.legend) {
      const dh = G.dist(a.x, a.y, a.hx, a.hy);
      if (a.mig && dh < 3) a.mig = false;
      else if (dh > (a.mig ? 2.5 : a.tamed ? 5 : 9)) { const h = homeward(a, a.mig ? 7 : 5); if (h) { a.tx = h[0]; a.ty = h[1]; a.state = 'wander'; a.seek = a.mig; return; } }
    }
    // the brain (G.Mente, D-276): the best of the options the modules registered, by their scores — none above the floor, the
    // old ways below
    if (G.Mente && G.Mente.decide(a, dt, sp, S)) return;
    if (hungry && (sp.diet === 'herb' || sp.diet === 'browse' || (sp.diet === 'omni' && a.hunger < 0.6))) {
      if (graze(a, dt)) { a.state = 'graze'; a.t = G.rr(3, 7); if (G.Mente) G.Mente.gesto1(a, sp.diet === 'browse' && S.treeAt[W.idx(a.x, a.y)] ? ['browse'] : ['root', 'peck'], 0); return; }
      if (sp.diet === 'omni') { const b = nearBush(a); if (b) { b.berries = Math.max(0, b.berries - 1); a.hunger = Math.max(0, a.hunger - 0.3); a.t = 3; return; } }
      const p = bestGrass(a, 6); if (p) { a.tx = p[0]; a.ty = p[1]; a.state = 'wander'; a.seek = true; return; }
    }
    if ((sp.diet === 'insect') && a.hunger > 0.2) a.hunger = Math.max(0, a.hunger - 0.25);
    let p = null;
    const L = a.leader && S.animals.get(a.leader);
    const astray = !A.habitat(sp, W.idx(a.x, a.y));
    if (L && !L.dead && L !== a && !astray && G.R() < 0.75) p = pickNear({ x: L.x, y: L.y, kind: a.kind }, 2.5);
    else p = pickNear(a, a.kind === 'rabbit' || a.kind === 'frog' || a.kind === 'lizard' ? 3 : sp.apex ? 8 : 5, true);
    if (p) { a.tx = p[0]; a.ty = p[1]; a.state = 'wander'; } else a.t = 1;
    if (a.kind === 'wolf' && G.isNight() && G.R() < 0.04) { G.Audio && G.Audio.at(a.x, a.y, 'howl', true); a.howl = 2; }
  }
  function nearBush(a) { const S = G.S; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const x = a.x + dx, y = a.y + dy; if (!W.inb(x, y)) continue; const o = S.objAt[W.idx(x, y)]; const b = o && S.bushes.get(o); if (b && b.berries > 0) return b; } return null; }

  // a tamed beast guards its city: it runs down hostile beasts and enemy soldiers near home — a people's weapon as any other, and so never
  // at one not grown (D-2140), whoever a save from before had it after
  function guardAI(a, dt) {
    const S = G.S; const sp = SP[a.kind];
    if (a.gt && a.state !== 'chase') a.gt = false;
    if (a.gt) {
      const tg = S.animals.get(a.target) || S.villagers.get(a.target);
      if (!tg || tg.dead || tg.inside || tg.held || tg.air || (!tg.kind && !G.Vg.grown(tg)) || G.dist(a.hx, a.hy, tg.x, tg.y) > 15) { a.state = 'idle'; a.target = 0; a.gt = false; a.t = 1; return true; }
      if (touches(a, tg, 0.6 + sp.size * 0.3)) { bite(a, tg, dt); return true; }
      a.tx = tg.x; a.ty = tg.y; moveTo(a, dt, sp.run); return true;
    }
    a.gscan -= dt; if (a.gscan > 0) return false;
    a.gscan = 0.7;
    const f = G.Fac.get(a.tamed); if (!f || f.alive === false) { a.tamed = 0; return false; }
    let best = null, bd = 144;
    each(grid, a.hx, a.hy, 10, p => {
      if (p === a || p.dead || p.tamed || p.held || p.air) return; const q = SP[p.kind]; if (!q || q.cls === 'water' || q.cls === 'air') return;
      if (!A.threat(p) && !(p.onPerson && p.state === 'chase')) return;
      const d = G.dist2(a.x, a.y, p.x, p.y); if (d < bd) { bd = d; best = p; }
    });
    if (!best) {
      const foes = G.Fac.enemiesOf(a.tamed);
      if (foes.length) {
        const ids = new Set(foes.map(o => o.id));
        each(vgrid, a.hx, a.hy, 10, v => { if (v.inside || v.held || v.captive || !G.Vg.grown(v) || v.aboard) return; if (!ids.has(G.Fac.idOfV(v))) return; const d = G.dist2(a.x, a.y, v.x, v.y); if (d < bd) { bd = d; best = v; } });
      }
    }
    if (best) { a.target = best.id; a.state = 'chase'; a.gt = true; a.carc = false; a.onPerson = false; a.t = 10; return true; }
    return false;
  }
  function bite(a, tg, dt) {
    const sp = SP[a.kind];
    a.moving = false; G.faceTo(a, tg.x - a.x, tg.y - a.y);
    a.cd = (a.cd || 0) - dt;
    if (a.cd > 0) return;
    a.cd = 1.1; a.bite = 0.25;
    const dmg = (6 + sp.hp * 0.12 + (sp.apex ? 6 : 0)) * (a.legend ? 2.2 : a.tamed ? 1.4 : 1);
    // (the lived body: the blow's gesture now, and the blow itself at its contact — the jaws shut, the paw comes down — if the body
    // is still there; the same blow everybody else gets at once, D-332)
    if (!tg.kind && G.Corpo && G.Corpo.body(tg)) { G.Corpo.blow(a, tg, () => { G.Audio && G.Audio.at(a.x, a.y, 'bite'); manBite(a, tg, sp, dmg); }); return; }
    G.Audio && G.Audio.at(a.x, a.y, 'bite');
    if (tg.kind) { // another animal
      A.damage(tg, dmg * (a.grown) * (sp.constrict ? 0.6 : 1), a);
      if (sp.apex || sp.pack || sp.stalk) a.blood = Math.max(a.blood || 0, 0.4);
      if (tg.dead) { a.state = 'eat'; a.target = tg.id; a.t = 20; a.carc = true; a.onPerson = false; a.grip = 0; }
    } else manBite(a, tg, sp, dmg);
  }
  // the bite of a person
  function manBite(a, tg, sp, dmg) {
    const cause = a.kind === 'wolf' ? 'wolf' : a.kind === 'boar' ? 'boar' : 'beast';
    tg.lastBeast = a.kind; tg.lastBeastId = a.id;
    if (sp.apex || sp.stalk || sp.pack) { G.Carnage && G.Carnage.onHit(a, tg, dmg * 0.8, tg.hp - dmg * 0.8 <= 0); if (tg.downT > G.S.clock - 0.5) tg.downT = G.S.clock + 1.25; }
    G.Vg.damage(tg, dmg * 0.8, cause, a.summoned);
    G.FX && G.FX.blood(tg.x, tg.y);
    if (G.S.villagers.has(tg.id)) { G.Vg.emote(tg, 'fear', 2); tg.lastBeast = a.kind; }
    else afterManKill(a, tg, sp);
  }
  // a beast that has killed people gets a name — and a legend
  function noteManEater(a) {
    a.kills = (a.kills || 0) + 1;
    if (a.kills >= 2 && !a.named && G.mythName) {
      a.named = G.mythName();
      const sp = SP[a.kind]; const where = G.Village.nearSettlementName(a.x, a.y);
      G.Village.log(`${sp.nameA.replace(/^u/, 'U')} devoradora de gente ronda${where ? ' ' + where : ''}. Chamam-na de ${a.named}.`.replace('devoradora', sp.g === 'f' ? 'devoradora' : 'devorador').replace('Chamam-na', sp.g === 'f' ? 'Chamam-na' : 'Chamam-no'), 'wolf', a.x, a.y);
      G.Lore && G.Lore.note('beast', { name: a.named, kind: a.kind, where });
    }
  }

  // ---------------- livestock ----------------
  // whose errand leads a beast on a rope — a module that leads one names its errand here —: the butcher's slaughter of that
  // beast (economy.js), the feast that offers it (festivals.js), the band that drove off a raided herd (army.js), the caravan
  // with its pack horse (trade.js)
  const LEADS = A.LEADS = {
    slaughter: (t, a) => t.a === a.id,
    fest: (t, a) => !!G.Fest && G.Fest.list().some(fe => fe.id === t.fid && fe.victim === a.id),
    band: (t, a) => !!a.stolen,
    trade: (t, a) => !!a.pack,
  };
  const leads = (t, a) => { const f = LEADS[t.type]; return !!f && f(t, a); };
  function domAI(a, dt) {
    const S = G.S; const sp = SP[a.kind];
    if (a.hold > 0) { a.hold -= dt; a.moving = false; return; }
    a.scan -= dt;
    if (a.scan <= 0) {
      a.scan = 0.5 + G.R() * 0.3;
      if (a.state !== 'led') { const th = fearCheck(a); if (th) { const p = fleeTarget(a, th.x, th.y, 4); if (p) { a.tx = p[0]; a.ty = p[1]; a.flee = 2.5; } } }
    }
    if (a.flee > 0) { a.flee -= dt; if (moveTo(a, dt, sp.run)) a.flee = 0; return; }
    if (a.state === 'led') {
      const v = S.villagers.get(a.ledBy);
      // (led only while the leader's errand is about it: any other, and it is let go back to its pen — it stayed led while its
      // leader had any task at all, and with the slaughter cut three cows of Birka followed the butcher about for 400 s, L-608)
      if (!v || !v.task || !leads(v.task, a)) { a.state = 'pen'; a.ledBy = 0; return; }
      const d = G.dist(a.x, a.y, v.x, v.y);
      // (left far behind: brought to the leader — onto his spot when it is ground it stands on, else the nearest ground within two
      // tiles from where it reaches him, off any fence not its own, as the herder's flock, L-609 —; none, it waits. Set on his spot
      // whatever it was, the turkey of a feast of Tenochtitlan was set inside the storehouse its leader was in, and stood there 19 s
      // after he came out, L-729)
      if (d > 12) {
        const F = W.fenceMap(); const fits = (px, py) => walkOK(a, px, py) && W.canWalk(px, py, v.x, v.y) && !(F && F[W.idx(px, py)] && F[W.idx(px, py)] !== a.pen);
        const p = fits(v.x, v.y) ? [v.x, v.y] : W.nearestLand(v.x, v.y, 2, fits);
        if (p) { a.x = p[0]; a.y = p[1]; a.path = null; }
      }
      if (d > 0.75) { a.tx = v.x - v.face * 0.45; a.ty = v.y + 0.15; moveTo(a, dt, Math.max(sp.sp, 1.2) * (d > 2.5 ? 1.7 : 1.05)); } else a.moving = false;
      return;
    }
    if (a.state === 'herd') {
      const v = S.villagers.get(a.herder);
      if (!v || !v.task || v.task.type !== 'herd') { a.state = 'pen'; a.herder = 0; }
      else {
        const d = G.dist(a.x, a.y, v.x, v.y);
        // (left far behind: brought to the herder — within a tile of him, on ground it stands on, from where it reaches him, off any
        // fence not its own; or the nearest such ground. Set anywhere within a tile of him, a sheep of Ivar's was set inside the
        // butcher's shop, and cows of Gunnar's inside a sauna and a wall, L-609)
        if (d > 14) {
          const x = v.x + G.rr(-1, 1), y = v.y + G.rr(-1, 1); const F = W.fenceMap();
          const fits = (px, py) => walkOK(a, px, py) && W.canWalk(px, py, v.x, v.y) && !(F && F[W.idx(px, py)] && F[W.idx(px, py)] !== a.pen);
          const p = fits(x, y) ? [x, y] : W.nearestLand(v.x, v.y, 2, fits);
          if (p) { a.x = p[0]; a.y = p[1]; a.path = null; }
        }
        if (v.task.st === 3) { // spread out around the shepherd and graze
          a.t -= dt;
          if (a.t <= 0) { const ang = G.hash(a.id) * 6.28 + G.R() * 2; const r = G.rr(0.7, 2.8); const tx = v.x + Math.cos(ang) * r, ty = v.y + Math.sin(ang) * r; if (walkOK(a, tx, ty)) { a.tx = tx; a.ty = ty; } a.t = G.rr(2.5, 6); }
          if (a.hunger > 0.03 && graze(a, dt)) { a.moving = false; return; }
          if (G.dist(a.x, a.y, a.tx, a.ty) > 0.15) moveTo(a, dt, sp.sp * 0.6); else a.moving = false;
        } else if (d > 1.1) {
          const ang = G.hash(a.id) * 6.28; a.tx = v.x - v.face * 0.9 + Math.cos(ang) * 0.9; a.ty = v.y + Math.sin(ang) * 0.9;
          moveTo(a, dt, Math.max(sp.sp * 1.4, 1.05) * (d > 4 ? 1.5 : 1));
        } else a.moving = false;
        return;
      }
    }
    const pen = a.pen && S.buildings.get(a.pen);
    if (!pen) { a.t -= dt; if (a.t <= 0) { const p = pickNear({ x: a.hx, y: a.hy, kind: a.kind }, 2.5); if (p) { a.tx = p[0]; a.ty = p[1]; } a.t = G.rr(3, 7); } if (G.dist(a.x, a.y, a.tx, a.ty) > 0.1) moveTo(a, dt, sp.sp * 0.5); else a.moving = false; return; }
    // (a «pen» that is a building one does not stand in — the store or the fire a caravan's pack horse is left at, trade.js: a
    // horse of the mundial stood on the campfire's own tile for 550 s — is the ground before it, the row south of it: L-631)
    const pb = !!pen.blocks, py = pb ? pen.y + pen.h : pen.y, ph = pb ? 1 : pen.h;
    const x0 = pen.x + 0.3, x1 = pen.x + pen.w - 0.3, y0 = py + 0.3, y1 = py + ph - 0.3;
    if (a.x < pen.x - 0.2 || a.x > pen.x + pen.w + 0.2 || a.y < py - 0.2 || a.y > py + ph + 0.2) { // strayed: back through the gate
      a.tx = pen.x + pen.w / 2 + G.rr(-0.5, 0.5); a.ty = py + ph / 2 + (pb ? G.rr(-0.15, 0.15) : G.rr(-0.5, 0.5)); moveTo(a, dt, sp.sp * 1.2); return;
    }
    a.t -= dt;
    if (a.eating > 0) { graze(a, dt); a.moving = false; return; }
    if (a.t <= 0) {
      if (a.hunger > 0.2 && graze(a, dt)) { a.t = G.rr(2, 5); return; }
      a.tx = G.rr(x0, x1); a.ty = G.rr(y0, y1); a.t = G.rr(3, 9);
    }
    if (G.dist(a.x, a.y, a.tx, a.ty) > 0.1) { moveTo(a, dt, sp.sp * 0.45); a.x = G.clamp(a.x, x0 - 0.1, x1 + 0.1); a.y = G.clamp(a.y, y0 - 0.1, y1 + 0.1); } else a.moving = false;
  }

  // raiders and summoned packs: the old wolves that come, bite and go
  function raidWolfAI(a, dt) {
    const S = G.S; const d = SP.wolf;
    a.leaveT -= dt;
    if ((a.leaveT <= 0 || a.hp < a.maxHp * 0.3) && a.state !== 'leave') { a.state = 'leave'; a.tx = null; }
    if (a.state === 'leave') {
      if (a.tx === null || a.tx === undefined) {
        let best = null, bd = 1e9;
        for (let k = 0; k < 24; k++) {
          const ang = k / 24 * 6.28;
          for (let r = 2; r < 40; r += 2) {
            const x = a.x + Math.cos(ang) * r, y = a.y + Math.sin(ang) * r;
            if (!W.inb(x, y)) break;
            if (S.type[W.idx(x, y)] <= T.SEA) { if (r < bd) { bd = r; best = [x, y]; } break; }
          }
        }
        if (!best) { A.remove(a); return; }
        a.tx = best[0]; a.ty = best[1];
      }
      const dx = a.tx - a.x, dy = a.ty - a.y; const dd = Math.hypot(dx, dy);
      if (dd < 0.3) { G.FX && G.FX.splash(a.x, a.y, 0.6); A.remove(a); return; }
      const step = Math.min(dd, d.run * dt);
      a.x += dx / dd * step; a.y += dy / dd * step; G.faceTo(a, dx, dy); a.walkPh += step * 8; a.moving = true;
      return;
    }
    if (a.state === 'eat') { a.t -= dt; a.moving = false; if (a.t <= 0) { a.state = 'idle'; a.t = 2; } return; }
    a.scan -= dt;
    if (a.scan <= 0) {
      a.scan = 0.8 + G.R() * 0.4;
      const hostile = a.summoned || G.isNight() || a.raid;
      let tgt = null;
      const cur = a.target && (S.villagers.get(a.target) || S.animals.get(a.target));
      if (cur && !cur.dead && !cur.inside && !cur.held && G.dist(a.x, a.y, cur.x, cur.y) < 14) tgt = cur;
      if (!tgt && a.sated <= 0) {
        const p = findPrey(a, 12); let bd = p ? G.dist2(a.x, a.y, p.x, p.y) : 1e9; tgt = p;
        if (hostile) { const v = nearestVillager(a, 11); if (v) { const dv = G.dist2(a.x, a.y, v.x, v.y); if (!tgt || dv < bd * 1.3 || a.summoned) tgt = v; } }
      }
      if (tgt) { a.target = tgt.id; a.state = 'chase'; }
      else if (a.state === 'chase') { a.state = 'idle'; a.target = 0; }
    }
    if (a.sated > 0) a.sated -= dt;
    if (a.state === 'chase') {
      const tgt = S.villagers.get(a.target) || S.animals.get(a.target);
      if (!tgt || tgt.dead || tgt.inside || tgt.held) { a.state = 'idle'; a.target = 0; a.t = 1; return; }
      a.tx = tgt.x; a.ty = tgt.y;
      if (touches(a, tgt, 0.65)) {
        a.moving = false; G.faceTo(a, tgt.x - a.x, tgt.y - a.y);
        a.cd = (a.cd || 0) - dt;
        if (a.cd <= 0) {
          a.cd = 1.1; a.bite = 0.25; G.Audio && G.Audio.at(a.x, a.y, 'bite');
          if (tgt.kind) { A.damage(tgt, 14, a); if (tgt.dead) { a.state = 'eat'; a.t = 6; a.sated = 40; tgt.meat = Math.max(0, tgt.meat - 4); } }
          else { const land = () => { G.Vg.damage(tgt, 11, 'wolf', a.summoned); G.FX && G.FX.blood(tgt.x, tgt.y); if (G.S.villagers.has(tgt.id)) G.Vg.emote(tgt, 'fear', 2); };
            if (G.Corpo && G.Corpo.body(tgt)) G.Corpo.blow(a, tgt, land); else land(); } // (the lived body: the blow lands at its contact, D-332)
        }
        return;
      }
      moveTo(a, dt, d.run * (a.summoned ? 1 : 0.95));
      return;
    }
    a.t -= dt;
    if (a.state === 'wander') { if (moveTo(a, dt, d.sp)) { a.state = 'idle'; a.t = G.rr(1, 4); } return; }
    if (a.t <= 0) {
      const L = a.leader && S.animals.get(a.leader);
      const p = (L && !L.dead && G.R() < 0.75) ? pickNear({ x: L.x, y: L.y, kind: 'wolf' }, 2.5) : pickNear(a, 6);
      if (p) { a.tx = p[0]; a.ty = p[1]; a.state = 'wander'; } else a.t = 1;
      if (G.isNight() && G.R() < 0.06) { G.Audio && G.Audio.at(a.x, a.y, 'howl', true); a.howl = 2; }
    }
  }

  // ---------------- the sea ----------------
  function nearestShoal(a, r) { let best = null, bd = r * r; for (const f of G.S.fish) { const d = G.dist2(a.x, a.y, f.x, f.y); if (d < bd && f.n > 0) { bd = d; best = f; } } return best; }
  function waterAI(a, dt) {
    const S = G.S; const sp = SP[a.kind];
    a.t -= dt; a.scan -= dt;
    // dolphins leap, whales blow, everyone bobs
    a.ph = (a.ph || G.R() * 6) + dt;
    if (a.kind === 'whale' && G.R() < dt * 0.06) { a.spout = 1.6; G.FX && G.FX.spawn({ x: a.x, y: a.y, h: G.SEA, z: 6, vz: 70, g: 60, life: 1.2, s0: 3, s1: 9, c: 'rgba(235,245,255,0.7)', k: 2 }); }
    if (a.spout > 0) a.spout -= dt;
    if (a.kind === 'dolphin' && a.moving && G.R() < dt * (a.state === 'ride' ? 0.7 : 0.25) && !(a.leap > 0)) a.leap = 1;
    // dolphins come to play in the bow wave of a passing boat
    if (a.kind === 'dolphin' && a.state !== 'chase') {
      if (a.state === 'ride') {
        const sh = S.ships.find(q => q.id === a.ride);
        if (!sh || !sh.moving || a.t <= 0 || G.dist2(sh.x, sh.y, a.x, a.y) > 36) { a.state = 'idle'; a.ride = 0; a.t = G.rr(4, 10); }
        else {
          const l = Math.hypot(sh.fx || 0, sh.fy || 0) || 1, fx = (sh.fx || 0) / l, fy = (sh.fy || 0) / l, side = (a.id & 1 ? 1 : -1) * (0.25 + Math.sin(a.ph * 0.7) * 0.1);
          a.tx = sh.x + fx * 0.9 - fy * side; a.ty = sh.y + fy * 0.9 + fx * side;
          if (!seaWater(W.idx(a.tx, a.ty))) { a.state = 'idle'; a.ride = 0; a.t = 3; return; }
          moveTo(a, dt, sp.run * 1.05); return;
        }
      } else if (a.scan <= 0 && !(a.rideCD > S.clock)) {
        const sh = S.ships.find(q => q.moving && G.dist2(q.x, q.y, a.x, a.y) < 16);
        if (sh) {
          a.state = 'ride'; a.ride = sh.id; a.t = G.rr(14, 26); a.rideCD = S.clock + 60;
          const f = G.Fac.get(sh.fac);
          if (f && !f.dolph) { f.dolph = 1; G.Village.log(`Golfinhos vieram brincar na proa de um barco de ${f.name}, saltando na onda que ele levanta. Os marinheiros juraram que era sinal de boa viagem.`, 'sea', sh.x, sh.y); }
          for (const id of sh.crew || []) { const v = S.villagers.get(id); if (v && !v.dead) G.Life && G.Life.bio(v, 'note', 'Golfinhos acompanharam o barco, saltando na proa'); }
        }
      }
    }
    if (a.leap > 0) { a.leap -= dt * 1.4; a.z = Math.sin((1 - Math.max(0, a.leap)) * Math.PI) * 14; if (a.leap <= 0) { a.z = 0; G.FX && G.FX.splash(a.x, a.y, 0.5); } }
    if (a.scan <= 0) {
      a.scan = 0.6 + G.R() * 0.4;
      const hungry = a.hunger > 0.35;
      if (sp.diet === 'carn' && hungry && a.state !== 'chase') {
        const p = findPrey(a, 9); if (p) { a.target = p.id; a.state = 'chase'; a.t = 10; }
        else if (sp.bold > 0 && a.hunger > 0.6) { const v = nearestVillager(a, 4, v => seaWater(W.idx(v.x, v.y))); if (v) { a.target = v.id; a.state = 'chase'; a.t = 8; } }
      }
      if (sp.diet === 'fish' && hungry && a.state !== 'chase') { const f = nearestShoal(a, 12); if (f) { a.tx = f.x + G.rr(-0.6, 0.6); a.ty = f.y + G.rr(-0.6, 0.6); a.state = 'fish'; a.shoal = f.id; } }
    }
    if (a.state === 'chase') {
      const tg = S.animals.get(a.target) || S.villagers.get(a.target);
      if (!tg || tg.dead || tg.held || a.t <= 0) { a.state = 'idle'; a.target = 0; a.t = 1; return; }
      if (!seaWater(W.idx(tg.x, tg.y))) { a.state = 'idle'; a.target = 0; return; }
      if (touches(a, tg, 0.8)) { bite(a, tg, dt); if (tg.dead) { a.hunger = Math.max(0, a.hunger - 0.6); tg.meat = 0; tg.sink = true; a.state = 'idle'; a.target = 0; } return; }
      a.tx = tg.x; a.ty = tg.y; moveTo(a, dt, sp.run); return;
    }
    if (a.state === 'fish') {
      if (moveTo(a, dt, sp.sp * 1.3)) {
        const f = S.fish.find(q => q.id === a.shoal);
        if (f && f.n > 0) { const take = Math.min(f.n, 2 * sp.size); f.n -= take; a.hunger = Math.max(0, a.hunger - 0.35); G.FX && G.FX.splash(a.x, a.y, 0.4); }
        a.state = 'idle'; a.t = G.rr(2, 5);
      }
      return;
    }
    // filter feeders and fish-eaters far from shoals still find small fare in the sea
    if (sp.diet === 'filter' || (sp.diet === 'fish' && a.hunger > 0.5)) a.hunger = Math.max(0, a.hunger - dt / DAY() * 1.2);
    if (a.state === 'wander') { if (moveTo(a, dt, sp.sp) || a.t <= 0) { a.state = 'idle'; a.t = G.rr(0.5, 3); } return; }
    a.moving = false;
    if (a.t > 0) return;
    const L = a.leader && S.animals.get(a.leader);
    let p = null;
    if (L && !L.dead && L !== a && G.R() < 0.7) p = pickNear({ x: L.x, y: L.y, kind: a.kind }, 2.5);
    else p = pickNear(a, a.kind === 'whale' ? 10 : 7, true);
    if (p) { a.tx = p[0]; a.ty = p[1]; a.state = 'wander'; a.t = 12; } else a.t = 1;
  }
  // seals, penguins and polar bears: at home on the ice and in the water
  function amphAI(a, dt) {
    const S = G.S; const sp = SP[a.kind];
    if (sp.diet === 'fish') {
      a.scan -= dt;
      if (a.scan <= 0 && a.hunger > 0.4 && a.state !== 'fish' && a.state !== 'flee') {
        a.scan = 1;
        const f = nearestShoal(a, 9);
        if (f) { a.tx = f.x; a.ty = f.y; a.state = 'fish'; a.shoal = f.id; }
      }
      if (a.state === 'fish') {
        if (moveTo(a, dt, sp.run)) { const f = S.fish.find(q => q.id === a.shoal); if (f && f.n > 0) { f.n -= 1; } a.hunger = Math.max(0, a.hunger - 0.5); a.state = 'idle'; a.t = G.rr(2, 6); }
        return;
      }
      if (a.hunger > 0.4 && S.type[W.idx(a.x, a.y)] <= T.SEA) a.hunger = Math.max(0, a.hunger - dt / DAY() * 1.6);
      if (a.hunger > 0.5 && S.type[W.idx(a.x, a.y)] > T.SEA && a.state !== 'flee' && a.state !== 'swimout') { const p = seaNear(a.x, a.y); if (p) { a.tx = p[0]; a.ty = p[1]; a.state = 'swimout'; } }
      if (a.state === 'swimout') { if (moveTo(a, dt, sp.run)) { a.state = 'idle'; a.t = G.rr(4, 10); } return; }
    }
    landAI(a, dt);
  }

  // ---------------- the sky ----------------
  function airAI(a, dt) {
    const S = G.S; const sp = SP[a.kind];
    a.t -= dt; a.scan -= dt; a.flap = (a.flap || 0) + dt * (a.z > 2 ? 9 : 0);
    const alt = sp.wader ? 0 : a.kind === 'eagle' || a.kind === 'vulture' ? 60 : 34;
    const hungry = a.hunger > 0.35;
    if (a.scan <= 0) {
      a.scan = 0.7 + G.R() * 0.5;
      if (a.state !== 'dive' && a.state !== 'eat' && a.state !== 'circle' && a.state !== 'fishdive') {
        const th = nearestVillager(a, a.z < 8 ? sp.fear : 0);
        if (th && a.z < 8) { a.state = 'fly'; const p = fleeTarget(a, th.x, th.y, 7) || [a.x + G.rr(-6, 6), a.y + G.rr(-6, 6)]; a.tx = G.clamp(p[0], 1, N - 1); a.ty = G.clamp(p[1], 1, N - 1); a.t = 6; }
        else if (hungry) {
          // (the scavengers circle the dead — and the dying, a wounded beast that has not fallen yet: D-299)
          if (sp.diet === 'scav') { const c = findCarcass(a, 32) || dyingNear(a, 20); if (c) { a.target = c.id; a.state = 'circle'; a.t = G.rr(3, 6); } }
          else if (sp.diet === 'carn' || sp.prey) { const p = findPrey(a, a.kind === 'heron' ? 3 : 12); if (p) { a.target = p.id; a.state = 'dive'; G.Mente && G.Mente.gesto(a, 'stoop', 0, p.id); } }
          if (a.state !== 'dive' && a.state !== 'circle' && sp.diet === 'fish' && !sp.wader) { const f = nearestShoal(a, 14); if (f) { a.tx = f.x; a.ty = f.y; a.state = 'fishdive'; a.shoal = f.id; } }
        }
      }
    }
    if (sp.diet === 'filter' || sp.diet === 'browse' || sp.diet === 'herb' || (sp.wader && sp.diet === 'fish')) if ((a.z < 4 || a.state === 'perch') && G.R() < dt * 0.5) a.hunger = Math.max(0, a.hunger - 0.1);
    if (sp.diet === 'browse' && a.state === 'fly' && a.hunger > 0.5 && a.t > 1) { const i = W.idx(a.x, a.y); if (S.treeAt[i]) { a.t = 0; } }
    switch (a.state) {
      case 'circle': { // vultures spiral down over the dead
        const c = S.animals.get(a.target);
        if (!c || (!c.dead && !(G.Luta && G.Luta.dying(c))) || c.meat <= 0) { a.state = 'fly'; a.t = 0; return; }
        // (over the dying, high and patient; over a kill a hunter of the ground still eats, round and round until it goes)
        const wait = !c.dead || G.Luta.guarded(c); if (wait) a.t = Math.max(a.t, 1.5);
        a.ang = (a.ang || 0) + dt * 1.4; const r = 1.6 + a.t * 0.4;
        a.tx = c.x + Math.cos(a.ang) * r; a.ty = c.y + Math.sin(a.ang) * r; if (wait) a.z += (14 - a.z) * Math.min(1, dt); else a.z = Math.max(0, a.z - dt * 8);
        moveDirect(a, dt, sp.sp);
        // (down beside the carcass on ground it stands on — the step aside drawn as ever, kept where it leaves the bird in a house, L-631;
        // and a carcass under a roof is eaten from the nearest ground beside it, never from its own spot: a vulture of the mundial
        // came down on one inside a market, L-730. No ground near: up again)
        if (a.t <= 0) {
          const jx = G.rr(-0.4, 0.4), jy = G.rr(-0.4, 0.4); const on = walkOK(a, c.x + jx, c.y + jy); a.state = 'eat'; a.x = on ? c.x + jx : c.x; a.y = on ? c.y + jy : c.y; a.z = 0; a.t = 25;
          if (!on && !walkOK(a, a.x, a.y) && !A.aside(a, 2)) { a.state = 'fly'; a.z = 2; a.t = 0; a.target = 0; }
        }
        return;
      }
      case 'eat': {
        const c = S.animals.get(a.target);
        if (!c || !c.dead || c.meat <= 0 || a.t <= 0) { a.state = 'fly'; a.t = 0; a.target = 0; return; }
        // (a hunter of the ground comes back to its kill: up, and round again)
        if (sp.diet === 'scav' && G.Luta.guarded(c)) { a.state = 'circle'; a.t = 3; a.z = 4; return; }
        if (G.Mente && !(a.gestD > 0 && a.gestT < a.gestD)) G.Mente.gesto1(a, a.kind === 'eagle' || a.kind === 'owl' ? ['mantle', 'tear'] : ['tear', 'peck'], 0, c.id);
        a.z = 0; if (eatMeat(a, c, dt)) { a.state = 'fly'; a.t = 0; a.target = 0; }
        return;
      }
      case 'dive': {
        const p = S.animals.get(a.target);
        if (!p || p.dead || p.held || (p.z > 6 && SP[p.kind].cls === 'air')) { a.state = 'fly'; a.t = 0; return; }
        a.tx = p.x; a.ty = p.y; a.z = Math.max(0, a.z - dt * 45);
        moveDirect(a, dt, sp.run);
        if (G.dist(a.x, a.y, p.x, p.y) < 0.5 && a.z < 3) {
          A.damage(p, 30, a);
          if (p.dead) { a.state = 'eat'; a.target = p.id; a.t = 20; G.Mente && G.Mente.gesto(a, 'talons', 1.4, p.id); if (G.Luta) { G.Luta.count('abate'); G.Luta.count('abate:' + a.kind); G.Luta.count('presa:' + p.kind); } }
          else { a.state = 'fly'; a.t = 0; }
        }
        return;
      }
      case 'fishdive': {
        const tz = G.dist(a.x, a.y, a.tx, a.ty) < 1 ? 0 : 20;
        a.z += (tz - a.z) * Math.min(1, dt * 3);
        if (moveDirect(a, dt, sp.sp) && a.z < 2) {
          const f = S.fish.find(q => q.id === a.shoal); if (f && f.n > 0) f.n -= 0.5; a.hunger = Math.max(0, a.hunger - 0.4);
          G.FX && G.FX.splash(a.x, a.y, 0.3); a.state = 'fly'; a.t = 0;
        }
        return;
      }
    }
    // cruising: gulls follow the coast, parrots hop between trees, waders walk the shallows
    if (sp.wader) {
      if (a.state === 'fly') { a.z += ((a.t > 0 ? 12 : 0) - a.z) * Math.min(1, dt * 2);
        if (moveDirect(a, dt, sp.sp) && a.t <= 0) {
          // (down only where it stands: a spot a building took since it was picked, or one a fright sent it to — a goose came down
          // inside a forge of the mundial and stood there eleven seconds, L-631)
          if (!walkOK(a, a.x, a.y)) { const q = W.nearestLand(a.x, a.y, 4, (x, y) => walkOK(a, x, y)); if (q) { a.tx = q[0]; a.ty = q[1]; a.t = 0.5; return; } }
          a.state = 'idle'; a.z = 0; a.t = G.rr(3, 10); }
        return; }
      if (a.state === 'wade') { if (moveTo(a, dt, 0.35) ) { a.state = 'idle'; a.t = G.rr(2, 6); } return; }
      a.moving = false;
      if (a.t > 0) return;
      const L = a.leader && S.animals.get(a.leader);
      const p = L && !L.dead && L !== a && G.R() < 0.7 ? pickNear({ x: L.x, y: L.y, kind: a.kind }, 1.5, true) : pickNear(a, 4, true);
      // (on its feet only where the walk is open: a house in the way, and it flies the hop — L-631)
      if (p) { const far = G.dist(a.x, a.y, p[0], p[1]) > 2.5 || !lineOK(a, p[0], p[1], undefined, undefined, true); a.tx = p[0]; a.ty = p[1]; a.state = far ? 'fly' : 'wade'; a.t = far ? 2 : 0; } else a.t = 2;
      return;
    }
    if (a.state === 'perch') { a.moving = false; a.z = Math.max(a.perchZ || 0, a.z - dt * 30); if (a.t <= 0) { a.state = 'fly'; a.t = 0; } return; }
    if (a.state !== 'fly') a.state = 'fly';
    a.z += (alt + Math.sin((a.ph = (a.ph || G.R() * 6) + dt)) * 6 - a.z) * Math.min(1, dt * 0.8);
    if (moveDirect(a, dt, sp.sp) || a.t <= 0) {
      // perch on a tree now and then (parrots, ravens) or pick a new patrol point
      if ((a.kind === 'parrot' || a.kind === 'raven' || a.kind === 'gull' || sp.nests === 'tree' || sp.diet === 'browse') && G.R() < (a.hunger > 0.4 ? 0.7 : 0.35)) {
        const i = W.idx(a.x, a.y); const tr = S.treeAt[i] && S.trees.get(S.treeAt[i]);
        if (tr || (a.kind === 'gull' && sitOK(i))) { a.state = 'perch'; a.perchZ = tr ? 22 * tr.size : 0; a.t = G.rr(4, 12); return; }
      }
      const L = a.leader && S.animals.get(a.leader);
      let p = null;
      if (L && !L.dead && L !== a && G.R() < 0.8) p = [L.tx + G.rr(-1.5, 1.5), L.ty + G.rr(-1.5, 1.5)];
      else for (let k = 0; k < 10 && !p; k++) { const q = [a.x + G.rr(-10, 10), a.y + G.rr(-10, 10)]; if (W.inb(q[0], q[1]) && A.habitat(sp, W.idx(q[0], q[1]))) p = q; }
      if (!p) p = [G.clamp(a.x + G.rr(-6, 6), 2, N - 2), G.clamp(a.y + G.rr(-6, 6), 2, N - 2)];
      a.tx = G.clamp(p[0], 1, N - 1); a.ty = G.clamp(p[1], 1, N - 1); a.t = G.rr(4, 10);
    }
  }
  // a dying beast near, for the scavengers of the sky to circle
  function dyingNear(a, r) { let best = null, bd = r * r; if (!G.Luta) return null; each(grid, a.x, a.y, r, p => { if (p.dead || !G.Luta.dying(p)) return; const d = G.dist2(a.x, a.y, p.x, p.y); if (d < bd) { bd = d; best = p; } }); return best; }
  function moveDirect(a, dt, sp) {
    const dx = a.tx - a.x, dy = a.ty - a.y; const d = Math.hypot(dx, dy);
    if (d < 0.1) { a.moving = false; return true; }
    const step = Math.min(d, sp * dt);
    a.x += dx / d * step; a.y += dy / d * step; a.moving = true;
    if (Math.abs(dx - dy) > 0.02) G.faceTo(a, dx, dy);
    return false;
  }

  function landAnimal(a, impact) {
    const S = G.S; const i = W.idx(a.x, a.y); const sp = SP[a.kind];
    if (sp.cls === 'air') { a.z = 20; a.state = 'fly'; a.t = 0; return; }
    if (S.type[i] <= T.SEA && sp.cls !== 'water' && sp.cls !== 'amph') { G.FX && G.FX.splash(a.x, a.y, 1); A.remove(a); return; }
    if (sp.cls === 'water' && !seaWater(i)) { G.FX && G.FX.dust(a.x, a.y, 5); A.kill(a, null, 'stranded'); return; }
    G.FX && G.FX.dust(a.x, a.y, 5);
    const dmg = Math.max(0, (impact - 220) * 0.3);
    if (dmg > 0) A.damage(a, dmg, null);
    if (sp.cls !== 'water' && !W.walkable(i) && S.type[i] > T.SEA) { const n = W.nearestLand(a.x, a.y, 6); if (n) { a.x = n[0]; a.y = n[1]; } }
    a.state = 'idle'; a.t = 1;
  }

  // ------------------------------ the whole zoo ------------------------------
  let tBreed = 0, tVeg = 0, tImm = 30, tDay = 0;
  G.worldHooks.push(() => { tBreed = 0; tVeg = 0; tImm = 30; tDay = 0; });
  // the time skip, far from people: a wild beast out where nobody lives keeps its whole life — hunger, age, births, hunts —
  // but takes its steps two at a time (every other skip step, the time it waited added to the next); one that is hunting
  // or being hunted, near a town, kept, tamed or anyone's legend lives every step
  const lodFar = new Set(), lodAcc = new Map(); let lodT = 0, lodTick = 0;
  G.worldHooks.push(() => { lodFar.clear(); lodAcc.clear(); lodT = 0; lodTick = 0; });
  // far = no person within a dozen tiles or so (cells of 8: the animal's cell and its eight neighbours are empty of
  // people) and outside the heart of every town — what nobody is near enough to hunt, herd or be bitten by
  const FARC = 8;
  function markFar() {
    const S = G.S; lodFar.clear();
    const cw = Math.ceil(N / FARC), people = new Uint8Array(cw * cw);
    for (const v of S.villagers.values()) people[Math.min(cw - 1, (v.y / FARC) | 0) * cw + Math.min(cw - 1, (v.x / FARC) | 0)] = 1;
    const towns = []; for (const s of S.settlements.values()) { const r = (s.radius || 8) + 4; towns.push([s.cx, s.cy, r * r]); }
    for (const a of S.animals.values()) {
      const sp = SP[a.kind]; if (!sp || sp.dom || sp.town || sp.cls === 'air' || a.dom || a.pen || a.raid || a.summoned || a.legend || a.tamed || a.named || a.dead) continue;
      const cx = (a.x / FARC) | 0, cy = (a.y / FARC) | 0; let far = true;
      for (let dy = -1; dy <= 1 && far; dy++) for (let dx = -1; dx <= 1; dx++) { const x = cx + dx, y = cy + dy; if (x >= 0 && y >= 0 && x < cw && y < cw && people[y * cw + x]) { far = false; break; } }
      if (far) for (const t of towns) if (G.dist2(a.x, a.y, t[0], t[1]) < t[2]) { far = false; break; }
      if (far) lodFar.add(a.id);
    }
  }
  A.updateAll = function (dt0) {
    const S = G.S;
    distances(); ensureVeg();
    gridT -= dt0; if (gridT <= 0) { gridT = 0.25; rebuildGrid(); }
    pathBudget = Math.max(3, Math.min(7, Math.round(S.animals.size / 70)));
    const lod = !!(G.Skip && G.Skip.on);
    if (lod) { lodTick++; if ((lodT -= dt0) <= 0) { lodT = 6; markFar(); } } else if (lodAcc.size) lodAcc.clear();
    for (const a of S.animals.values()) {
      if (a.held) continue;
      if (a.air) { G.airUpdate(a, dt0, imp => landAnimal(a, imp)); continue; }
      let dt = dt0;
      if (lod && lodFar.has(a.id)) {
        if (!BUSY[a.state] && ((a.id + lodTick) & 1)) { lodAcc.set(a.id, (lodAcc.get(a.id) || 0) + dt0); continue; }
        const w = lodAcc.get(a.id); if (w) { dt += w; lodAcc.delete(a.id); }
      }
      // (the gesture's clock: one that has its time ends; a held one — no time of its own — lasts as long as the state it was given
      // in: the sleep ends when the beast is up and running, whoever changed its state, D-290)
      if (a.gest) { if (a.gestT === 0) a.gestS = a.state; a.gestT += dt; if (a.gestD > 0 ? a.gestT >= a.gestD : a.gestS !== a.state) A.gestEnd(a); }
      if (a.hurt > 0) a.hurt -= dt;
      if (a.bite > 0) a.bite -= dt;
      if (a.eating > 0) a.eating -= dt;
      const sp = SP[a.kind];
      if (!sp) { dead.push(a); continue; }
      // slow bookkeeping (hunger, age, fire, carrion) twice a second, staggered per animal
      a.lt += dt;
      if (a.lt >= 0.5) {
        const lt = a.lt; a.lt = 0; if (!life(a, sp, lt, S)) continue;
        // a wild beast that wandered into a pen (or stood where a pen was built) walks back out
        if (!a.pen && !sp.dom && !sp.town && sp.cls !== 'air' && a.state !== 'chase' && a.state !== 'eat') {
          const F = W.fenceMap(); const f = F && F[W.idx(a.x, a.y)];
          if (f) { const b = S.buildings.get(f); if (b) { const cx = b.x + b.w / 2, cy = b.y + b.h / 2; const a0 = Math.atan2(a.y - cy, a.x - cx); for (let k = 0; k < 8; k++) { const an = a0 + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 0.785; const tx = cx + Math.cos(an) * (b.w * 0.75 + 0.6), ty = cy + Math.sin(an) * (b.h * 0.75 + 0.6); if (walkOK(a, tx, ty) && walkOK(a, (a.x + tx) / 2, (a.y + ty) / 2)) { a.tx = tx; a.ty = ty; a.state = 'wander'; a.t = 3; break; } } } }
        }
      }
      if (a.dead) continue;
      // resting animals with nothing to decide just let the clock run
      // (and those lying, asleep, grooming: the brain's states where the body stays — D-290)
      if ((a.state === 'idle' || PASSIVE[a.state]) && a.t > dt && a.scan > dt && !(a.angry > 0) && sp.cls !== 'air' && !sp.dom && !a.caught && !(a.down > 0)) { a.t -= dt; a.scan -= dt; if (a.rest > 0) a.rest -= dt; a.moving = false; continue; }
      if (a.kind === 'wolf' && (a.raid || a.summoned)) raidWolfAI(a, dt);
      else if (sp.town) { if (G.Pets && !(G.Skip && G.Skip.on)) G.Pets.ai(a, dt, sp); }
      else if (sp.dom) domAI(a, dt);
      else if (sp.cls === 'water') waterAI(a, dt);
      else if (sp.cls === 'air') airAI(a, dt);
      else if (sp.cls === 'amph') amphAI(a, dt);
      else landAI(a, dt);
    }
    for (const a of dead) S.animals.delete(a.id);
    dead.length = 0;
    const dt = dt0;
    tVeg += dt; if (tVeg >= 0.5) { growVeg(tVeg); tVeg = 0; }
    tBreed += dt; if (tBreed > 6) { breed(tBreed); tBreed = 0; }
    tImm -= dt; if (tImm <= 0) { tImm = DAY() * 0.5; immigrate(); }
    tDay += dt; if (tDay > DAY()) { tDay = 0; census(); }
  };
  // hunger, growth, old age, fire and carrion — returns false when the animal is gone
  function life(a, sp, dt, S) {
    const dayF = dt / DAY();
    if (a.howl > 0) a.howl -= dt;
    if (a.dead) {
      a.rot += dt;
      // carrion feeds the soil when it is gone
      if (a.rot > DAY() * (a.sink ? 0.1 : 1.1) || (a.meat <= 0 && a.rot > DAY() * 0.25)) {
        const i = W.idx(a.x, a.y); if (S.type[i] >= T.SAND) { S.fert[i] = Math.min(1, S.fert[i] + 0.03 * sp.size); S.veg[i] = Math.min(A.vegCap(i) * 1.2, S.veg[i] + 0.3); }
        dead.push(a);
      }
      return false;
    }
    a.age += dayF; if (a.grown < 1) a.grown = Math.min(1, a.grown + dayF / Math.max(0.5, sp.life * 0.12));
    if (a.blood > 0) a.blood = Math.max(0, a.blood - dt / 70);
    if (a.grip > 0) a.grip -= dt;
    // off the branch: whoever is not climbing, perching or eating up there stands on the ground
    if (a.z > 0 && sp.cls !== 'air' && sp.cls !== 'water' && !UP[a.state]) { a.z = 0; a.perch = 0; }
    a.hunger += dayF * (sp.diet === 'carn' ? (sp.apex ? 0.42 : 0.55) : sp.diet === 'scav' ? 0.5 : sp.diet === 'filter' || sp.diet === 'insect' ? 0.35 : 0.8) * (a.summoned || a.raid ? 0 : a.legend ? 0.6 : a.dom ? 0.55 : 1);
    if (a.tamed) a.hunger = Math.max(0, a.hunger - dayF * 1.6); // its people feed it
    if (a.dom && a.grown >= 1) {
      const fed = a.hunger < 0.5 ? 1 : 0.3;
      if (a.kind === 'ovelha') { if (a.shorn > 0) a.shorn -= dt; else a.wool = Math.min(2, a.wool + dayF * 1.8 * fed); }
      else if (a.kind === 'vaca' || a.kind === 'cabra') a.milk = Math.min(1.5, a.milk + dayF * 2.2 * fed);
      else if (a.kind === 'peru') a.eggs = Math.min(1.5, a.eggs + dayF * 2.6 * fed);
      // a lost animal of the herds without a pen joins the nearest pen of its people — a town's beast (a dog, a cat, a hen, a
      // pigeon) lives with the people, never in a pen: the cats of Mênfis took its new pen, before its kind was given (L-637)
      if (sp.dom && (!a.pen || !G.S.buildings.has(a.pen))) { const p = [...G.S.buildings.values()].find(b => (b.type === (a.kind === 'cavalo' ? 'estabulo' : 'curral')) && b.built && G.Village.facOfSet(b.set) === a.dom && (!b.kind || b.kind === a.kind)); a.pen = p ? p.id : 0; if (p) { a.state = 'pen'; a.hx = p.x + 1.5; a.hy = p.y + 1.5; } }
    }
    if (a.hunger >= 1) { a.hunger = 1; a.hp -= dt * sp.hp / (DAY() * 1.1); if (a.hp <= 0) { A.kill(a, null, 'hunger'); return false; } }
    else if (a.hp < a.maxHp && a.hunger < 0.5 && !(a.wnd && a.wnd.b > 0)) a.hp = Math.min(a.maxHp, a.hp + dt * 0.5); // (a wound that bleeds does not close by itself)
    const i = W.idx(a.x, a.y); const t = S.type[i];
    // the productive coasts feed fishers between shoals; scavengers pick at insects and seeds
    if (sp.diet === 'fish' || sp.diet === 'scav') { const w = t <= T.RIVER || (sp.cls === 'air' && dSea[i] <= 2); if (w || sp.diet === 'scav') a.hunger = Math.max(0, a.hunger - dayF * (sp.diet === 'scav' ? 0.35 : 0.7)); }
    else if (sp.diet === 'carn' && (sp.cls === 'water' || a.kind === 'croc' || a.kind === 'polarbear') && a.hunger > 0.5 && t <= T.RIVER) a.hunger = Math.max(0, a.hunger - dayF * 0.55);
    if (a.age > sp.life * a.lifeMul) { A.kill(a, null, 'old'); return false; }
    if (S.fire[i] > 0.1 && a.z < 6) { a.hp -= S.fire[i] * 40 * dt; if (a.hp <= 0) { A.kill(a, null, 'fire'); return false; } }
    if (sp.cls === 'land' && (t <= T.SEA || (S.deep[i] && !sp.swims)) && a.state !== 'leave' && !a.caught) { const n = W.nearestLand(a.x, a.y, 8); if (n) { a.x = n[0]; a.y = n[1]; } else { dead.push(a); return false; } }
    if (sp.cls === 'water' && !seaWater(i)) { const n = seaNear(a.x, a.y); if (n) { a.x = n[0]; a.y = n[1]; } else { A.kill(a, null, 'stranded'); return false; } }
    for (let k = 0; k < A.lifeHooks.length; k++) if (A.lifeHooks[k](a, sp, dt, S) === false || a.dead) return false;
    return true;
  }
  const dead = [];
  function seaNear(x, y) { for (let r = 1; r <= 5; r++) for (let k = 0; k < 12; k++) { const a = k / 12 * 6.28; const px = x + Math.cos(a) * r, py = y + Math.sin(a) * r; if (W.inb(px, py) && seaWater(W.idx(px, py))) return [px, py]; } return null; }

  // births: well-fed adults, while there is room in the habitat
  function breed(dt) {
    const S = G.S; const count = A.counts();
    // a sky grown too crowded (old worlds, before nests had a limit) thins out by itself: the weakest die off
    for (const k in count) {
      const sp = SP[k]; if (!sp || sp.cls !== 'air') continue;
      const cap = A.capacity(k); if (count[k] <= cap * 1.25) continue;
      let cut = Math.min(3, Math.ceil((count[k] - cap) / 20));
      for (const a of S.animals.values()) { if (cut <= 0) break; if (a.kind !== k || a.dead || a.legend || a.tamed || a.held || a.nest || a.named || G.R() > 0.3) continue; A.remove(a); count[k]--; cut--; }
    }
    const Me = G.Mente;
    // (the grown ones of each kind and the females among them: the land's brake is on the whole kind, as it was — where there
    // are few females, each comes into heat the more often, D-293)
    const grownN = {}, femN = {};
    if (Me) for (const a of S.animals.values()) { if (a.dead || a.grown < 1 || a.summoned || a.raid || a.tamed || a.legend || !Me.has(a, SP[a.kind] || {})) continue; grownN[a.kind] = (grownN[a.kind] || 0) + 1; if (Me.sex(a) === 0) femN[a.kind] = (femN[a.kind] || 0) + 1; }
    for (const a of [...S.animals.values()]) {
      if (a.dead || a.summoned || a.raid || a.grown < 1 || a.held || a.air || a.tamed || a.legend) continue;
      const sp = SP[a.kind]; if (!sp) continue;
      if (sp.nests) continue; // (the birds that nest raise their young in the nest, not here)
      const cap = A.capacity(a.kind); const n = count[a.kind] || 0;
      // (a beast with a mind: births come from mothers, D-293 — a female at her term gives birth if the land has room for one more,
      // else the young is lost; one fit for it may come into heat, and her suitor is called: the mating is the brain's)
      const mind = !!Me && Me.has(a, sp);
      if (mind) {
        if (Me.sex(a) !== 0 || a.caught) continue;
        if (Me.due(a)) { let born = 0; for (let j = Me.litter(a.kind); j > 0 && (count[a.kind] || 0) < cap; j--) if (birth(a, sp, count)) born++; if (!born) Me.lose(a); continue; }
        if (!Me.fertile(a)) { Me.count('gate:fertil:' + a.kind); continue; }
      }
      // (a beast with a mind lives a fuller day than the old grazer did — the water, the watch, the flight from a hunter, the
      // shelter —, and its belly sits higher: the heat asks a body in fair condition, not a full one. At 0,45 the gnus of a land
      // of forty years were turned back by hunger ten times for every heat let through, and bore too few to last, D-313)
      if (a.hunger > (A.predator(a.kind) ? 0.65 : mind ? 0.6 : 0.45)) { if (mind) Me.count('gate:fome:' + a.kind); continue; }
      if (n >= cap || n < 2) { if (mind) Me.count('gate:teto:' + a.kind); continue; }
      if (mind) Me.count('gate:ok:' + a.kind);
      const mul = G.Nature.zoneMul(a.x, a.y, 'fertility');
      const share = mind ? Math.max(1, Math.min(3, (grownN[a.kind] || 2) / (2 * (femN[a.kind] || 1)))) : 1;
      const p = dt / DAY() * sp.breed * (mind ? HEAT_X * share : 1) * (1 - Math.pow(n / cap, 3)) * mul;
      if (G.R() >= p) continue;
      if (mind) { Me.heat(a, count); continue; }
      birth(a, sp, count);
    }
  }
  // (half of the grown are mothers, and some heats find no male: a heat comes this much more often than a birth used to)
  const HEAT_X = 10;
  // a young born at its mother's side (where she stands, or beside her; a mother off her ground — inside a building — gives no
  // birth there: a wolf's cub was born in a theatre of the metrópole, its mother inside it, L-681, L-631)
  function birth(a, sp, count) {
    const S = G.S; let q = null;
    for (let k = 0; k < 8 && !q; k++) { const an = G.R() * 6.283, r = 0.4 + G.R() * 0.8, x = a.x + Math.cos(an) * r, y = a.y + Math.sin(an) * r; if (walkOK(a, x, y) && lineOK(a, x, y)) q = [x, y]; }
    if (!q && walkOK(a, a.x, a.y)) q = [a.x, a.y]; if (!q) return false;
    const kid = A.spawn(a.kind, q[0], q[1], { leader: a.leader || a.id, age: 0, grown: 0.35, hunger: 0.2, z: sp.cls === 'air' ? a.z : 0, hx: a.hx, hy: a.hy, morph: a.morph && G.R() < 0.3 ? a.morph : rollMorph(sp) });
    kid.hp = kid.maxHp * 0.6; a.hunger += 0.2; count[a.kind] = (count[a.kind] || 0) + 1;
    const eco = S.eco || (S.eco = { deaths: {}, born: {} }); eco.born[a.kind] = (eco.born[a.kind] || 0) + 1;
    if (G.Mente && G.Mente.has(kid, sp)) G.Mente.born(kid, a);
    return true;
  }
  // the census of the living wild — and of who is under a cave's roof: the bear asleep in its den, the beast out of the storm are
  // out of the world's list, not out of the world (L-656). Uncounted, the bears asleep every night were bears gone: the land sent
  // more from far away, more were born under the cap, and the dens bore cubs over it — eight bears for a cap of three on the
  // continent of the seed 103, L-763. (One being let out of its cave is in both lists for a moment: counted once)
  A.counts = function () {
    const S = G.S; const c = {}; const add = a => { if (!a.dead && !a.summoned && !a.raid && !a.dom) c[a.kind] = (c[a.kind] || 0) + 1; };
    for (const a of S.animals.values()) add(a);
    if (G.Caves && G.Caves.all) for (const cv of G.Caves.all()) { for (const a of cv.sleepers || []) if (!S.animals.has(a.id)) add(a); for (const a of cv.sheltered || []) if (!S.animals.has(a.id)) add(a); }
    return c;
  };
  // species that vanished from a habitat that still exists come back, slowly, from beyond the map
  A.immigrateNow = () => immigrate(); // (the door of the proofs: a round of the arrivals now — qa/fauna.js f8)
  const IMM_P = 0.3; // (each dwindled kind's chance in a round of the arrivals: twice a year, about one in two years)
  function immigrate() {
    const S = G.S; const count = A.counts();
    // the kinds that dwindled away (as before), one of them, now and then; and — the brain's: a kind left with grown ones of one
    // sex only, that the land still has room for — one of the other comes too, in a draw of its own (each kind waiting in its own
    // line: the lone sexes do not take the places of the vanished, D-293)
    const ks = A.ids.filter(k => A.capacity(k) >= 2 && (count[k] || 0) < Math.max(2, A.capacity(k) * 0.3));
    // (the land is a window on a wider one: each kind that dwindled away comes back from beyond in its own time, not one kind of
    // all of them in a round — with a land of forty years missing six to ten kinds at once, each waited years for its turn and
    // the hunters of the land were gone at every count, L-1039; three arrivals in a round at most)
    let came = 0; for (const k of G.shuffle(ks.slice())) { if (came >= 3) break; if (G.R() < IMM_P) { arrive(k, count, false); came++; } }
    const one = G.Mente ? G.Mente.oneSex() : null;
    // (and at the land's measure too: three she-bears on a land of three bore nothing for twenty years and died out of old age
    // together — the one of the other sex comes over the measure, and the births wait for a place as they do, L-1035)
    const lone = one ? A.ids.filter(k => one.has(k) && (count[k] || 0) >= Math.max(2, A.capacity(k) * 0.3) && (count[k] || 0) <= A.capacity(k)) : [];
    if (lone.length) arrive(G.pick(lone), count, true);
  }
  function arrive(k, count, mate) {
    const sp = SP[k];
    const spot = A.wildSpot(12, sp, true, k); if (!spot) return;
    // (a herd from far away no bigger than the room the land has left for its kind: ten buffalo came to a land that holds five,
    // L-1008)
    const n = mate ? 1 : Math.max(1, Math.min(G.ri(sp.herd[0], sp.herd[1]), A.capacity(k) - (count[k] || 0)));
    const L = A.spawn(k, spot[0], spot[1], { grown: 1 }); const g = [L];
    for (let j = 1; j < n; j++) { const q = pickNear(L, 1.5, true); if (q) g.push(A.spawn(k, q[0], q[1], { leader: L.id, grown: 1 })); }
    // (a lone newcomer: a male where there are only females left, or the other way round; a herd: both sexes in it)
    if (G.Mente) { if (g.length > 1) G.Mente.balance(g); else G.Mente.newcomer(L); }
    if (sp.apex || sp.dens < 0.4) { const to = G.Biome && G.S.biome ? G.Biome.toAt(spot[0], spot[1]) : 'à ilha'; G.Village.log(`${n > 1 ? G.cap(plural(sp, n)) + ' chegaram' : G.cap(sp.nameA) + ' chegou'} ${to}, vind${n > 1 ? (sp.g === 'f' ? 'as' : 'os') : (sp.g === 'f' ? 'a' : 'o')} ${sp.cls === 'water' ? 'de mares distantes' : 'de terras distantes'}.`, 'deer', spot[0], spot[1]); }
  }
  const PL = { Leão: 'leões', Urso: 'ursos', 'Urso-polar': 'ursos-polares', Onça: 'onças', Tubarão: 'tubarões', Crocodilo: 'crocodilos', Águia: 'águias', Orca: 'orcas', Elefante: 'elefantes', Girafa: 'girafas', Lobo: 'lobos', Hiena: 'hienas', Hipopótamo: 'hipopótamos', 'Boi-almiscarado': 'bois-almiscarados', Anta: 'antas', Baleia: 'baleias', Abutre: 'abutres', Raposa: 'raposas', 'Raposa-do-ártico': 'raposas-do-ártico', Feneco: 'fenecos', Camelo: 'camelos', Jiboia: 'jiboias', Víbora: 'víboras', Garça: 'garças', Flamingo: 'flamingos', Pinguim: 'pinguins', 'Tartaruga-marinha': 'tartarugas-marinhas', Foca: 'focas', Golfinho: 'golfinhos', Tigre: 'tigres', Leopardo: 'leopardos', 'Leopardo-das-neves': 'leopardos-das-neves', Rinoceronte: 'rinocerontes', Búfalo: 'búfalos', Bisão: 'bisões', Gnu: 'gnus', Alce: 'alces', 'Cabra-montesa': 'cabras-montesas', Castor: 'castores', Lontra: 'lontras', 'Bicho-preguiça': 'bichos-preguiça', Avestruz: 'avestruzes', Morsa: 'morsas', Sucuri: 'sucuris', Cegonha: 'cegonhas', 'Ganso-selvagem': 'gansos-selvagens', Tucano: 'tucanos', Coruja: 'corujas' };
  function plural(sp, n) { return n + ' ' + (PL[sp.name] || (sp.name.toLowerCase() + 's')); }
  A.plural = plural;
  function census() {
    const S = G.S; const c = A.counts();
    const eco = S.eco || (S.eco = { deaths: {}, born: {} });
    eco.hist = eco.hist || [];
    eco.hist.push({ d: S.day, c });
    if (eco.hist.length > 60) eco.hist.shift();
    // a species wiped out entirely is worth a line in the chronicle
    eco.gone = eco.gone || {};
    for (const k of A.ids) {
      const had = eco.hist.length > 1 && (eco.hist[eco.hist.length - 2].c[k] || 0) > 0;
      if (had && !c[k] && !eco.gone[k]) { eco.gone[k] = S.day; G.Village.log(`Não resta ${SP[k].nameA.replace(/^um[a]? /, SP[k].g === 'f' ? 'uma só ' : 'um só ')} no mundo. ${G.cap(plural(SP[k], 2).replace(/^2 /, ''))} desapareceram.`, 'skull'); G.Lore && G.Lore.note('extinctSpecies', { kind: k }); }
      if (c[k]) eco.gone[k] = 0;
    }
  }

  // a spot of the right habitat far from people
  // (edge: the newcomers from far lands — measured from each town's ring, not its middle. From the middle, the newcomers came
  // down inside the grown towns, where the armed went out against them: by the fortieth year the rings were twelve to
  // twenty-three tiles, and 288 of 307 spots for a lion fell inside one or by it, L-1034. minD past every ring when the land has
  // it; in a land the towns have filled, the place of its ground farthest from them — never inside the people's own ground, the
  // ring and EDGE_MIN past it, where the armed go out against a beast)
  const EDGE_MIN = 5, EDGE_LOW = 3;
  A.wildSpot = function (minD, sp, edge, kind) {
    const S = G.S; distances();
    // (and, for a kind of the ground, a tile it can stand on: the habitat does not ask for the cliff — a viper of the first day
    // stood on a cliff over the sea, with cliff and sea all round, and never took a step, L-1063)
    const stand = i => !kind || sp.cls === 'water' || sp.cls === 'air' || walkOK({ kind }, (i % N) + 0.5, ((i / N) | 0) + 0.5);
    const fit = i => { if (W.blocked(i)) return false; if (sp) return A.habitat(sp, i) && (sp.cls === 'water' || sp.cls === 'air' || S.type[i] > T.SEA) && stand(i); return !(S.type[i] < T.SAND || S.type[i] === T.RIVER); };
    const gap = (x, y) => { let e = Infinity; for (const s of S.settlements.values()) { const d = G.dist(x, y, s.cx, s.cy) - (s.radius || 8); if (d < e) e = d; } return e; };
    if (edge) {
      // (the whole map looked over, tile by tile: in a land the towns have filled, the few tiles of a kind's ground still far
      // from them are found — a hundred and twenty draws found the thirteen tiles of savanna the lions had left one time in
      // thirty, and the kinds that dwindled away never came back, L-1061. Past minD, any of them; else the farthest, at least
      // the low edge past every ring: EDGE_MIN for a beast that hunts people — the armed go out against it up to four tiles past
      // a ring, L-1031 —, EDGE_LOW for the rest, out of the ground the wild keep off, G.Meio.townAt)
      const lo = kind && G.Vg && G.Vg.DREAD_HUNTS && !G.Vg.DREAD_HUNTS[kind] ? EDGE_LOW : EDGE_MIN;
      const far = []; let best = null, bd = lo;
      for (let y = 3; y < N - 3; y++) for (let x = 3; x < N - 3; x++) {
        const i = y * N + x; if (!fit(i)) continue; const e = gap(x + 0.5, y + 0.5); if (e < lo) continue;
        if (G.Meio && G.Meio.townAt && G.Meio.townAt(x + 0.5, y + 0.5)) continue;
        if (e >= minD) far.push(i); else if (e >= bd) { bd = e; best = i; }
      }
      const i = far.length ? far[G.ri(0, far.length - 1)] : best; if (i === null || i === undefined) return null;
      return [(i % N) + G.rr(0.2, 0.8), ((i / N) | 0) + G.rr(0.2, 0.8)];
    }
    for (let k = 0; k < 120; k++) {
      const x = G.rr(3, N - 3), y = G.rr(3, N - 3); const i = W.idx(x, y);
      if (!fit(i)) continue;
      let ok = true;
      for (const s of S.settlements.values()) if (G.dist(x, y, s.cx, s.cy) < minD) { ok = false; break; }
      if (ok) return [x, y];
    }
    return null;
  };
  A.EDGE_MIN = EDGE_MIN; A.EDGE_LOW = EDGE_LOW;
  A.spawnPack = function (x, y, n, summoned) {
    let leader = null;
    // (each wolf where a wolf stands — its own ground, no house nor wall —, else at the pack's spot, itself where one stands: the
    // pack of a raid spread a step round its spot and one wolf came down inside a theatre of the metrópole, L-681)
    const WOLF = { kind: 'wolf' }; const at = (px, py) => W.inb(px, py) && walkOK(WOLF, px, py);
    if (!at(x, y)) { const p = W.nearestLand(x, y, 4, at); if (!p) return null; x = p[0]; y = p[1]; }
    for (let k = 0; k < n; k++) {
      const a = G.rr(0, 6.28), r = G.rr(0, 1.2);
      let px = x + Math.cos(a) * r, py = y + Math.sin(a) * r;
      if (!at(px, py)) { px = x; py = y; }
      const w = A.spawn('wolf', px, py, { summoned: !!summoned, raid: !summoned, leader: leader ? leader.id : 0, leaveT: G.DAY_LEN * G.rr(1.2, 1.8), grown: 1, hunger: 0.5 });
      if (!leader) leader = w;
    }
    return leader;
  };
  A.spawnGroup = function (k, x, y, n) {
    const sp = SP[k]; if (!sp) return null;
    const L = A.spawn(k, x, y, { grown: 1 }); const g = [L];
    for (let j = 1; j < (n || G.ri(sp.herd[0], sp.herd[1])); j++) { const q = pickNear(L, 1.5, false); if (q) g.push(A.spawn(k, q[0], q[1], { leader: L.id, grown: 1 })); }
    G.Mente && G.Mente.balance(g); // (a herd that arrives: both sexes in it)
    return L;
  };
  G.saveHooks = G.saveHooks || [];
  G.saveHooks.push({ save(out) { if (G.S.eco) out.eco = G.S.eco; }, load(o) { G.S.eco = o.eco || null; G.S.veg = null; habCount = null; scaleKey = null; habVer = -1; } });
  // the first animals of a new world, spread through their habitats
  A.populate = function () {
    const S = G.S; distances(); habCount = null; scaleKey = null; ensureVeg();
    for (const k of A.ids) {
      const sp = SP[k]; const cap = A.capacity(k); if (!cap) continue;
      let want = Math.round(cap * (sp.apex ? 0.7 : 0.75));
      let guard = 0;
      while (want > 0 && guard++ < 60) {
        const spot = A.wildSpot(sp.cls === 'water' || sp.cls === 'air' ? 4 : 9, sp, false, k); if (!spot) break;
        const n = Math.min(want, G.ri(sp.herd[0], sp.herd[1]));
        const L = A.spawn(k, spot[0], spot[1]);
        for (let j = 1; j < n; j++) { const q = pickNear(L, 1.5, true); if (q) A.spawn(k, q[0], q[1], { leader: L.id }); }
        want -= n;
      }
    }
    G.Mente && G.Mente.balance(); // (every kind with both sexes among its grown, from the first day)
  };
})(window.G);
