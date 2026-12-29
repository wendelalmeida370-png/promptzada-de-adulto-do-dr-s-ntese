// soc-tutela: who raises a child whose parents are gone (22b D-632, D-633). v.tutor is the one who took the child in: the town's day
// gives an orphan to who loves it most among those with a house and room for one more — the grandmother, an aunt, a grown sibling,
// a neighbour fond of it; a brother or a sister with the one who took the first —, and the body may take one in (soc-verbos.js). The
// world asks one door, G.Tutela.de: the house the child lives in (village.js assignHousing), the family that goes whole (villagers.js
// familyOf, and so canSend), the stories' kin, the body's kin (Possess.kin), what the two feel (G.Lacos.kin) and who may court whom
// (Vg.relatedClose). Only this file writes v.tutor (guard rule 232), inside the world's step; the readings are pure. The day never
// decides for the body: the god's body takes in only by the player's hands.
// And where the war leaves a child alone (the rule of the eighteen, D-2141): nobody under eighteen is taken (G.War.enslave), so
// the child stays free where it is. A captive parent is an absent one — with no house to give —: the grown free family in the
// child's own house first, then a free relative of the town, then who takes it in as above; a town left with nobody free and
// grown is left at night, on foot, for the nearest one of its people that is reached (another's, with none), and the mother or
// the father free again ends it all: the child goes back.
(function (G) {
  'use strict';
  const T = G.Tutela = {};
  T.MAX = 6; // (the little ones a house takes in: its own under sixteen and the ones it raises)
  T.fora = 0;
  const S_ = () => G.S;
  const alive = id => (id && G.S.villagers.get(id)) || null;
  const oa = v => (v && v.g === 'f' ? 'a' : 'o');
  // ------------------------------ the readings (pure) ------------------------------
  // a mother or a father alive and free, within reach on foot — of the same town, or of one the child can walk to —, the nearest first
  T.livre = function (c) {
    let best = null, bd = Infinity;
    for (const id of [c.mother, c.father]) {
      const p = alive(id); if (!p || p.captive) continue;
      if (p.set === c.set) return p;
      const s = S_().settlements.get(p.set); if (!s || p.aboard || p.wrecked || !G.W.reachesTown(c, s)) continue;
      const d = G.dist2(c.x, c.y, s.cx, s.cy); if (d < bd) { bd = d; best = p; }
    }
    return best;
  };
  // one not yet grown with no parent to go to: dead, taken captive, or where no road goes
  T.orfao = c => !!(c && !G.Vg.grown(c) && !c.captive && !T.livre(c));
  // the one raising the child, alive — or none
  T.de = c => { const t = c && c.tutor ? alive(c.tutor) : null; return t && t !== c ? t : null; };
  // the little ones of a house: one's own under sixteen and the ones one raises, until they are grown
  const conta = (c, id) => c.tutor === id || (c.age < 16 && (c.mother === id || c.father === id));
  T.carga = function (t) {
    let n = 0; for (const c of S_().villagers.values()) if (!G.Vg.grown(c) && (conta(c, t.id) || (t.partner && conta(c, t.partner)))) n++;
    return n;
  };
  // (of the blood: a grandparent, an aunt or uncle, a grown brother or sister — by the records, dead parents included)
  const rec = id => (id && (G.S.villagers.get(id) || (G.S.dead && G.S.dead.get(id)))) || null;
  const shares = (a, b) => !!(a && b && ((a.mother && a.mother === b.mother) || (a.father && a.father === b.father)));
  T.parente = function (c, a) {
    if (!c || !a) return false; if (shares(c, a)) return true;
    for (const p of [rec(c.mother), rec(c.father)]) { if (!p) continue; if (p.mother === a.id || p.father === a.id || shares(p, a)) return true; }
    return false;
  };
  // (who may take one in: grown, free, with a house of beds)
  const pode = t => !!(t && t.age >= 20 && t.age < 66 && !t.captive && !t.jail && !t.aboard && t.home && G.Village.bedsOf && G.S.buildings.get(t.home) && G.Village.bedsOf(G.S.buildings.get(t.home)) > 0);
  T.pode = (t, c) => !!(pode(t) && T.orfao(c) && !T.de(c) && t.set === c.set && T.carga(t) < T.MAX);
  // (grown family of the child's own house: the old grandmother, the sister of nineteen — nobody moves, no bed is asked for)
  const emCasa = (t, c) => !!(t && t.home && t.home === c.home && G.Vg.grown(t) && !t.captive && !t.jail && T.parente(c, t));
  // ------------------------------ the door that writes (only in the world's step) ------------------------------
  T.adota = function (t, c, como) {
    if (!G.inSim) { T.fora++; return false; }
    const S = S_(); if (!t || !c || t === c || !S.villagers.has(t.id) || !S.villagers.has(c.id) || !T.orfao(c) || T.de(c) || !(como === 'casa' ? emCasa(t, c) : pode(t))) return false;
    c.tutor = t.id;
    const pm = alive(c.mother), pp = alive(c.father); const levado = pm && pm.captive ? pm : pp && pp.captive ? pp : null; // (a parent alive, and taken: the story says so)
    if (G.Lacos) G.Lacos.ato(t, c, 'tutela');
    if (G.Life) {
      const que = levado ? `, enquanto ${levado.name}, ${levado.g === 'f' ? 'a mãe' : 'o pai'}, está em cativeiro` : '';
      G.Life.bio(c, 'note', `${como === 'corpo' ? 'Foi adotad' : 'Passou a ser criad'}${oa(c)} por ${t.name}${que}.`); G.Life.bio(t, 'note', `${como === 'corpo' ? 'Adotou' : 'Passou a criar'} ${c.name}.`);
    }
    return true;
  };
  // on foot to another town, to live there: an errand nothing of the day cuts (a child's bedtime put it back in the empty house), left
  // to the feet — a baby goes in the arms of who is there (villagers.js babyUpdate). Never the god's body: the player walks it
  const pronto = c => !(c.held || c.air || c.ug || c.aboard || c.wrecked || c.jail || (c.task && c.task.pri >= 3));
  function parte(c, dest) {
    c.set = dest.id; c.home = 0; if (c.age < 2) return;
    G.Vg.endTask(c); G.Vg.setTask(c, { type: 'migrate', pri: 3.05, kind: 'migrate' });
  }
  // the parent is free again — come home from captivity, or within reach —: who raised the child gives it back, and both lives say it
  T.volta = function (c, p) {
    if (!G.inSim) { T.fora++; return false; }
    const S = S_(); if (!c || !p || p.captive || !S.villagers.has(p.id)) return false; const t = T.de(c); const s = S.settlements.get(p.set);
    const longe = c.set !== p.set; if (longe && (!s || !pronto(c))) return false; // (in the middle of something that cannot wait: another day)
    c.tutor = 0; if (longe) parte(c, s);
    if (!G.Life) return true;
    if ((p.bio || []).some(q => q[1] === 'freed')) {
      G.Life.bio(c, 'note', `${p.name}, ${p.g === 'f' ? 'a mãe' : 'o pai'}, voltou do cativeiro, e ${c.name} voltou para ${p.g === 'f' ? 'ela' : 'ele'}.`);
      G.Life.bio(p, 'note', `Voltou do cativeiro e reencontrou ${c.name}, ${c.g === 'f' ? 'a filha' : 'o filho'}${t ? `, que ${t.name} tinha criado` : ''}.`);
    } else if (longe) G.Life.bio(c, 'note', `Foi viver com ${p.name}, ${p.g === 'f' ? 'a mãe' : 'o pai'}, em ${s.name}.`);
    return true;
  };
  // (who raises the child lives in another town now — a captive let go went home, a move that left no time —: the child goes to them, on
  // foot; false with no road there, and the child is one of the alone again)
  function segue(c, t) {
    const s = S_().settlements.get(t.set); if (!s || !G.W.reachesTown(c, s)) return false;
    if (pronto(c)) { parte(c, s); if (G.Life) G.Life.bio(c, 'note', `Foi viver com ${t.name}, que ${c.g === 'f' ? 'a' : 'o'} cria, em ${s.name}.`); }
    return true;
  }
  // ------------------------------ the town's day (from the ties' day, soc-lacos.js) ------------------------------
  // the one raising a child gone: the child is an orphan again; and each orphan of the town to who loves it most and has room
  T.dayOf = function (set) {
    const S = S_(); const body = S.avatar ? S.avatar.id : 0; const L = G.Lacos;
    const kids = [], adults = [], jovens = []; let gente = 0;
    for (const v of S.villagers.values()) {
      if (v.set !== set.id) continue;
      if (v.tutor) { const t = alive(v.tutor); if (!t || (t.captive && !G.Vg.grown(v))) v.tutor = 0; } // (dead, or taken: the child is alone again)
      if (G.Vg.grown(v)) { if (!v.captive) { gente++; if (pode(v) && v.id !== body) adults.push(v); } } else if (!v.captive && !v.aboard) jovens.push(v);
    }
    if (!jovens.length) return;
    jovens.sort((a, b) => a.id - b.id);
    if (!gente) return sozinhos(set, jovens, body);
    const rei = (G.Fac.get(set.fac) || {}).leader;
    for (const v of jovens) {
      if (v.id === body) { if (T.orfao(v) && !T.de(v)) kids.push(v); continue; }
      const p = T.livre(v);
      if (v.id === rei && ((p && p.set !== v.set) || (!p && T.de(v)))) continue; // (who rules, young as they are, does not leave the seat for a parent's town)
      if (p) { if (v.tutor || p.set !== v.set) T.volta(v, p); continue; }
      const t = T.de(v); if (t && t.set !== v.set && !segue(v, t)) v.tutor = 0;
      if (!T.de(v)) kids.push(v);
    }
    if (!kids.length) return;
    // (first who is family and lives in the same house already)
    for (let i = kids.length - 1; i >= 0; i--) {
      const c = kids[i]; if (!c.home) continue; let q = null;
      for (const a of S.villagers.values()) if (a.home === c.home && a !== c && a.id !== body && emCasa(a, c) && (!q || a.age > q.age || (a.age === q.age && a.id < q.id))) q = a;
      if (q && T.adota(q, c, 'casa')) kids.splice(i, 1);
    }
    if (!kids.length || !adults.length) return;
    // (the little ones each house has now: one pass over the town)
    const load = new Map(); const inc = id => { if (id) load.set(id, (load.get(id) || 0) + 1); };
    for (const c of S.villagers.values()) {
      if (c.set !== set.id || G.Vg.grown(c)) continue; const ids = new Set();
      for (const pid of c.age < 16 ? [c.mother, c.father, c.tutor] : [c.tutor]) { const p = alive(pid); if (!p) continue; ids.add(p.id); if (p.partner) ids.add(p.partner); }
      for (const id of ids) inc(id); // (each little one once in each house that has it)
    }
    // (first the ones of the age that lives with its parents: with few houses, the room is theirs before it is of who is almost grown — D-2141)
    kids.sort((a, b) => (a.age >= 16) - (b.age >= 16) || a.id - b.id);
    for (const c of kids) {
      let best = null, bs = -Infinity; const sangue = adults.some(a => (load.get(a.id) || 0) < T.MAX && T.parente(c, a)); // (a relative before any friend)
      for (const a of adults) {
        const n = load.get(a.id) || 0; if (n >= T.MAX || (sangue && !T.parente(c, a))) continue;
        const s = L ? L.sente(a, c) : null;
        const sib = kids.some(k => k !== c && k.tutor === a.id && shares(k, c));
        const sc = (s ? s.afeto : 0) + (T.parente(c, a) ? 40 : 0) + (sib ? 50 : 0) + (a.partner ? 10 : 0) + (G.Indole ? G.Indole.ax(a, 'ama') / 10 : 5) - n * 6;
        if (sc > bs || (sc === bs && best && a.id < best.id)) { bs = sc; best = a; }
      }
      // (every house full, and one of the age that lives with its parents still alone: the house that has the fewest takes one more, a
      // relative's before the others — in a town the war left with few grown, no little one stays with nobody)
      if (!best && c.age < 16) for (const a of adults) { const sc = -(load.get(a.id) || 0) + (T.parente(c, a) ? 0.5 : 0); if (sc > bs || (sc === bs && best && a.id < best.id)) { bs = sc; best = a; } }
      if (best && T.adota(best, c, 'cidade')) { inc(best.id); if (best.partner) inc(best.partner); }
    }
  };
  // a town with nobody free and grown left in it (a conquest that took them all): its children go, all together, by night — the day
  // of a town begins in the dark —, to the nearest town of their people they can walk to; with none, to the nearest that has who
  // receives them, as people of it. With no road at all they stay, in their houses, and the days ask again
  function sozinhos(set, jovens, body) {
    const S = S_(); const com = new Set(); for (const v of S.villagers.values()) if (!v.captive && G.Vg.grown(v)) com.add(v.set);
    const povo = set.origFac && set.origFac !== set.fac && G.Fac.get(set.origFac) && G.Fac.get(set.origFac).alive ? set.origFac : set.fac;
    const vao = jovens.filter(v => v.id !== body && pronto(v)); const guia = vao.reduce((a, b) => (!a || b.age > a.age ? b : a), null); if (!guia) return;
    let dest = null, bs = Infinity;
    for (const s of S.settlements.values()) {
      if (s === set || !com.has(s.id) || !G.W.reachesTown(guia, s)) continue;
      const d = G.dist2(set.cx, set.cy, s.cx, s.cy) + (s.fac === povo ? 0 : 1e9); if (d < bs) { bs = d; dest = s; }
    }
    if (!dest) return;
    let n = 0; for (const v of vao) { if (!G.W.reachesTown(v, dest)) continue; v.tutor = 0; parte(v, dest); n++; if (G.Life) G.Life.bio(v, 'note', `Deixou ${set.name}, onde não ficou ninguém crescido, e foi a pé para ${dest.name}.`); }
    if (n) G.Village.log(n > 1 ? `Sem ninguém crescido em ${set.name}, ${n} crianças e jovens partiram juntos, de noite, para ${dest.name}.` : `Sem ninguém crescido em ${set.name}, ${guia.name} partiu de noite para ${dest.name}.`, 'flee', set.cx, set.cy);
  }
  // (a save of before: nobody raises anyone — the town's day gives them; a damaged one: only an id of someone alive)
  G.saveHooks.push({
    save() { },
    load() { for (const v of S_().villagers.values()) if (v.tutor !== undefined && !(Number.isInteger(v.tutor) && v.tutor > 0 && v.tutor !== v.id)) v.tutor = undefined; },
  });
})(window.G);
