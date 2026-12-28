'use strict';
// ============================================================
//  NIVEIS3D: how far each drawing of a person or a beast goes —
//  the one ladder of distances (D-1410). Every number that says
//  «from here on, simpler» for people and beasts is in this file
//  and in no other (guard 851): who draws asks, and never keeps an
//  edge of its own — or the head changes at one step and the
//  clothes at the next, and the eye sees somebody come apart.
//  Two tables: HOJE is the ladder of the bodies the game draws
//  now, to the last bit; ESCADA is the new bodies' (planos/
//  gente-e-bichos-contrato.md §5.1), and G.Niveis.de answers with
//  the one of the key G.Gente3D.nova.
//  Only seen: nothing here reads the world beyond an id, writes in
//  it, or draws a lot.
// ============================================================
(function (G) {
  const Nv = G.Niveis = {};
  const Q = () => (G.Realm && G.Realm.Q ? G.Realm.Q() : null);
  // ------------------------------ today's bodies ------------------------------
  // the fine body near, a lighter one from 12 metres of the eye, the lightest (a few hundred triangles) from 26 — a metre either side of
  // each edge, so nobody standing on it flickers between two. inteiros, multidao: how far from the body the whole people and the crowd's
  // figures go, in parts of the quality's view; cabem: the rows there are (whole people, figures, beasts)
  const HOJE = Nv.HOJE = { bordas: [12, 26], folga: 1, inteiros: 0.22, multidao: 0.55, cabem: { gente: 96, multidao: 320, bichos: 64 } };
  const BD = HOJE.bordas;
  // prev: the level it had (0 the finest); d2: the square of the metres from the eye
  Nv.corpo = function (prev, d2) { let l = 0; for (let k = 0; k < BD.length; k++) { const e = BD[k] + (prev > k ? -1 : 1); if (d2 > e * e) l = k + 1; } return l; };
  // (a beast's, D-322: the people's edges as far again as the beast is bigger than a person — nearer than half of them for none —, and
  // three fifths of that where the quality is low)
  Nv.bicho = function (prev, d2, size) {
    const q = Q(), k = Math.max(0.42, size / 1.75) * (q && q.lod < 0.7 ? 0.6 : 1); let l = 0;
    for (let i = 0; i < BD.length; i++) { const e = BD[i] * k + (prev > i ? -1 : 1); if (d2 > e * e) l = i + 1; }
    return l;
  };
  // (the least a body of a level can be from the eye, for who verifies the drawing: half a metre for the frame's own way)
  Nv.minimo = l => (l > 0 ? BD[l - 1] - HOJE.folga - 0.5 : 0);
  // (how many frames a far pose is kept, D-591: two, or three past twice the last edge)
  Nv.batida = d2 => (d2 > 4 * BD[1] * BD[1] ? 3 : 2);

  // ------------------------------ the new ladder ------------------------------
  const NOMES = Nv.NOMES = ['perto', 'rua', 'praca', 'longe', 'multidao'];
  // ate: metres at the quality «Alta» (times its own lod in the others); folga: the hysteresis, metres either side; ritmo: a pose every so
  // many frames; tris: a whole person of that level — body, head, hair and clothes —, what the budget counts by. The Média's and the
  // Leve's are its own bodies: the same forms, lighter
  const ESCADA = Nv.ESCADA = {
    ate: [3, 10, 26, 60], folga: [0.35, 0.6, 1, 2], ritmo: [1, 2, 4, 4, 0],
    tris: { baixa: [4000, 2600, 1200, 600, 120], media: [14000, 7000, 3000, 1000, 200], alta: [50000, 14000, 4000, 1200, 300], ultra: [50000, 14000, 4000, 1200, 300] },
    // (how many of each, the nearest first: who does not fit is drawn one step down; their sum is the quality's npcs, the crowd past it)
    quantos: { baixa: [1, 2, 3, 6, 160], media: [1, 5, 10, 14, 320], alta: [2, 10, 20, 28, 320], ultra: [4, 16, 30, 40, 320] },
  };
  // what a frame may hold (§5.3, D-1411): triangles (people, their shadow, beasts, fur), calls (people, beasts), beasts with a living
  // skeleton and in the herd, ms of the processor (people, beasts, cloths), megabytes on the card (the aim, the ceiling), people
  // dressed anew in one frame
  Nv.TETO = {
    baixa: { gente: 60e3, sombra: 0, bichos: 30e3, pelo: 0, chamadas: [30, 15], vivos: 8, manada: 40, cpu: [0.6, 0.4, 0], memoria: [30, 60], monta: 1, imagens: 14 },
    media: { gente: 160e3, sombra: 40e3, bichos: 60e3, pelo: 0, chamadas: [40, 20], vivos: 16, manada: 80, cpu: [0.8, 0.5, 0.3], memoria: [45, 90], monta: 1, imagens: 14 },
    alta: { gente: 450e3, sombra: 100e3, bichos: 200e3, pelo: 120e3, chamadas: [70, 40], vivos: 32, manada: 200, cpu: [1.2, 1.0, 0.8], memoria: [90, 200], monta: 1, imagens: 14 },
    ultra: { gente: 700e3, sombra: 150e3, bichos: 300e3, pelo: 360e3, chamadas: [110, 60], vivos: 40, manada: 300, cpu: [1.8, 1.5, 1.4], memoria: [240, 450], monta: 2, imagens: 14 },
  };
  const qn = () => (G.Realm && ESCADA.quantos[G.Realm.q] ? G.Realm.q : 'media');
  Nv.teto = () => Nv.TETO[qn()];
  // the step of a distance d with the step it had, and the quality's lod
  const degrau = (prev, d, k) => { let l = 0; for (let i = 0; i < 4; i++) { const e = ESCADA.ate[i] * k + (prev > i ? -1 : 1) * ESCADA.folga[i]; if (d > e) l = i + 1; } return l; };
  Nv.degrau = degrau;
  // who had which step — by the id the world gives both people and beasts —, and in which frame it was said. ONE ANSWER A FRAME: the body,
  // the head, the hair, the clothes and the shadow of somebody each ask with a distance of their own, and all are told the same (D-1410)
  const MEM = new Map(); let quadro = 0, agora = 0;
  const memo = id => { let m = MEM.get(id); if (!m) MEM.set(id, m = { l: -1, f: -1, t: -9, p: -1, fora: false }); return m; };
  // (t: when it last changed step; p: the step its distance asked for. Whoever has just changed keeps the new step for FICAM seconds, whichever way it went: in a square where everybody
  // runs, the few dear places of the Leve went from hand to hand, and somebody lost one and had it back six frames later. When the eye jumps — what is asked goes two steps in one
  // frame —, or a wall leaves the front of somebody, the step is taken at once: L-2811b)
  const FICAM = Nv.FICAM = 0.6; const muda = (m, l) => { if (l !== m.l && l >= 0 && m.l >= 0) m.t = agora; m.l = l; m.f = quadro; };
  // a new frame: what was said of everybody may be said again (whom nobody asked for in ten seconds is forgotten)
  Nv.quadro = function (rdt) { quadro++; agora += rdt > 0 ? Math.min(rdt, 0.1) : 1 / 30; vagas(); if (quadro % 600 === 0) for (const [id, m] of MEM) if (quadro - m.f > 600) MEM.delete(id); return quadro; };
  // de(v, d) → the name of the step of v (a person, a beast, or an id) at d metres from the eye. tamanho: a beast's height at the
  // shoulder or its length in metres, over a person's (a bear is itself from farther)
  Nv.de = function (v, d, tamanho) { return NOMES[Nv.nivel(v, d, tamanho)] || null; }; // (null: no place left for them in this frame — reparte's)
  // (as a number: 0 perto … 4 multidao, -1 no place)
  Nv.nivel = function (v, d, tamanho) {
    const m = memo(typeof v === 'object' ? v.id : v); if (m.f === quadro) return m.l; m.fora = false;
    const q = Q(), t = tamanho ? Math.max(0.42, tamanho / 1.75) : 1;
    if (nova()) m.l = degrau(m.l < 0 ? 0 : m.l, d / t, q ? q.lod : 1);
    // (today's three bodies by the new names: the fine one is what is near, the crowd what is past the whole people)
    else m.l = q && d > q.view * HOJE.inteiros && !tamanho ? 4 : [0, 2, 3][tamanho ? Nv.bicho([0, 0, 1, 2, 2][Math.max(0, m.l)], d * d, tamanho) : Nv.corpo([0, 0, 1, 2, 2][Math.max(0, m.l)], d * d)];
    m.f = quadro; return m.l;
  };
  // the people of a frame, [[d2, v], …] with the nearest first: each one's step by its distance and by how many fit, step after step — who
  // had this place, or a better one, keeps it against somebody who came less than a hysteresis nearer: without it two people breathing at
  // the same distance would take the last place from each other every frame. Answers how many are in each step; the steps, by de/nivel
  // · whoever somebody already asked about in this frame keeps what was said, and its place: said again otherwise, the body would be of one
  //   step and the hair of another (L-2811). Still: reparte comes before every question of the frame, or the first to ask jump the line
  // · [d2, v, false]: the eye is in a room and no opening of it shows them (Nv.ve; G.Realm.vista, §4.9): the lightest figure, for the sun's
  //   shadow comes in by the door all the same — no mould, no dear place, and a place among the crowd only after everybody who is seen
  // (the list comes sorted and the hysteresis moves nobody far: sorted by insertion, a crowd costs one pass, not five sorts)
  const cheio = [0, 0, 0, 0, 0]; let PED = [], RESTO = [];
  const arruma = L => { for (let i = 1; i < L.length; i++) { const p = L[i]; let j = i - 1; while (j >= 0 && (L[j].o > p.o || (L[j].o === p.o && L[j].id > p.id))) { L[j + 1] = L[j]; j--; } L[j + 1] = p; } };
  Nv.reparte = function (lista) {
    const q = Q(), k = q ? q.lod : 1, cap = ESCADA.quantos[qn()]; cheio.fill(0); PED.length = 0; let at = 0; const DITO = [0, 0, 0, 0, 0], FORA = [];
    for (let i = 0; i < lista.length; i++) { const e = lista[i], m = memo(e[1].id); if (m.f === quadro) { if (m.l >= 0) DITO[m.l]++; continue; } m.fora = e[2] === false; if (m.fora) { FORA.push(m); continue; } const d = Math.sqrt(e[0]); let l = degrau(m.l < 0 ? 0 : m.l, d, k); const preso = m.l >= 0 && agora - m.t < FICAM && Math.abs(l - m.p) < 2; m.p = l; if (preso) l = m.l; PED.push({ m, l, d, o: d, id: e[1].id, era: m.l, preso }); }
    for (let l = 0; l < 5 && at < PED.length; l++) {
      // (who asks for this step or could not have a better one, before those who ask for a farther one)
      const F = ESCADA.folga[l] || ESCADA.folga[3]; const PEDEM = RESTO; PEDEM.length = 0; const LONGE = []; for (let i = at; i < PED.length; i++) { const p = PED[i]; if (p.l <= l) { p.o = p.d - (p.preso ? 1e3 : p.era >= 0 && p.era <= l ? F : 0); PEDEM.push(p); } else LONGE.push(p); }
      if (PEDEM.length > cap[l]) arruma(PEDEM); const n = Math.min(Math.max(0, cap[l] - DITO[l]), PEDEM.length);
      for (let i = 0; i < n; i++) muda(PEDEM[i].m, l); cheio[l] = n;
      RESTO = PED; PED = PEDEM; for (const p of LONGE) PED.push(p); at = n;
    }
    for (let i = at; i < PED.length; i++) { PED[i].m.l = -1; PED[i].m.f = quadro; } PED.length = RESTO.length = 0; // (no place left: not drawn)
    for (const m of FORA) { m.t = -9; m.l = cheio[4] + DITO[4] < cap[4] ? 4 : -1; m.f = quadro; if (m.l === 4) cheio[4]++; } for (let l = 0; l < 5; l++) cheio[l] += DITO[l];
    return cheio.slice();
  };
  // is anything of a body of so many metres, its feet at X, Y, Z of the drawing, shown by the room the eye is in? (in the open air: yes)
  Nv.ve = (X, Y, Z, alto, largo) => { const f = G.Realm && G.Realm.vista, r = largo || 0.6; return !f || f(X - r, Y - 0.2, Z - r, X + r, Y + (alto || 2), Z + r); };
  Nv.fora = v => { const m = MEM.get(typeof v === 'object' ? v.id : v); return !!m && m.f === quadro && !!m.fora; }; // (who was dealt as not seen, in this frame: drawn for the sun's shadow alone)
  // how many people of this frame are in each step (today's bodies do not ask here: theirs are counted where they are drawn, by the new names, and the crowd's figures after them)
  Nv.conta = () => { const n = [0, 0, 0, 0, 0], B = G.Body3D, P = G.People3D; if (!nova()) { for (let r = 0; B && r < B.rows; r++) { const a = B.at(r); if (a) n[[0, 2, 3][a[7] | 0]]++; } n[4] = (P && P.crowd) | 0; return n; }
    for (const m of MEM.values()) if (m.f === quadro && m.l >= 0) n[m.l]++; return n; };

  // ------------------------------ the places there are few of ------------------------------
  // one dear place a frame (D-1412: the skin seen by its pores, the hair strand by strand, the second shadow — a face OR a horse OR a bear),
  // and four in «conversa», the step over «perto» of who talks before the player. Who wants one says so every frame, with its distance;
  // the nearest have it from the next frame on, and who has it keeps it until another is FICA metres nearer
  const LUGARES = Nv.LUGARES = { cara: 1, conversa: 4 }, FICA = 0.4; const PEDE = {}, TEM = {}; for (const k in LUGARES) { PEDE[k] = new Map(); TEM[k] = []; }
  Nv.quer = function (lugar, id, d) { const P = PEDE[lugar]; if (P && d >= 0 && !Nv.fora(id)) P.set(id, d); return Nv.tem(lugar, id); };
  Nv.tem = (lugar, id) => !!TEM[lugar] && TEM[lugar].includes(id);
  function vagas() { for (const k in LUGARES) { const P = PEDE[k], T = TEM[k]; const L = [...P].map(([id, d]) => [id, d - (T.includes(id) ? FICA : 0)]).sort((a, b) => a[1] - b[1] || (a[0] < b[0] ? -1 : 1)); TEM[k] = L.slice(0, LUGARES[k]).map(e => e[0]); P.clear(); } }

  const nova = () => !!(G.Gente3D && G.Gente3D.nova === 'nova');
  Nv.limpa = function () { MEM.clear(); quadro = 0; agora = 0; for (const k in LUGARES) { PEDE[k].clear(); TEM[k] = []; } };
  if (G.worldHooks) G.worldHooks.push(Nv.limpa);
})(window.G);
