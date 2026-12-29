// QA harness injected into the page: deep invariants, canonical state, save audit
(function () {
  const QA = window.QA = {};
  const S = () => G.S;
  const P = id => S().villagers.get(id);
  const person = id => S().villagers.get(id) || S().dead.get(id);
  const fin = x => typeof x === 'number' && isFinite(x);
  // the memory of the dead is judged the moment the world forgets, at the turn of the year: later in the year a widow
  // marries again or the last grandchild dies, and that name rightly waits for the next turn (L-072)
  const staleDead = () => {
    const s = S(); const kin = new Set();
    for (const v of s.villagers.values()) { if (v.widow) kin.add(v.widow); for (const id of [v.mother, v.father]) { if (!id) continue; kin.add(id); const p = person(id); if (p) { if (p.mother) kin.add(p.mother); if (p.father) kin.add(p.father); } } }
    let n = 0, ex = null; for (const [id, d] of s.dead) if (s.day - (d.died || 0) >= 80 && !kin.has(id) && !G.Village.remembered(d)) { n++; ex = d; }
    return { day: s.day, world: s, n, ex };
  };
  if (G.Village.forget && !G.Village.forget.qa) { const f = G.Village.forget; G.Village.forget = function () { const r = f.apply(this, arguments); QA.memAfter = staleDead(); return r; }; G.Village.forget.qa = true; }

  // ---------------- invariants ----------------
  let wallTurn = 0; // (which standing wall this round asks whether it shuts a building of its town off: one a round, L-344)
  let drift0 = new Map(), drift0S = null; // (since when each empty hull has been adrift, in this world: L-807)
  QA.check = function (opts) {
    opts = opts || {};
    const s = S(); const out = []; const N = G.N;
    const add = (sys, sev, msg, id) => { out.push({ sys, sev, msg, id: id || 0, day: s.day }); };
    const ships = new Map(s.ships.map(x => [x.id, x]));
    // ids: living and dead never overlap; nextId above every id
    let maxId = 0;
    for (const v of s.villagers.values()) { if (s.dead.has(v.id)) add('pop', 1, `${v.name} #${v.id} está vivo e morto ao mesmo tempo`, v.id); maxId = Math.max(maxId, v.id); }
    for (const b of s.buildings.values()) maxId = Math.max(maxId, b.id);
    for (const a of s.animals.values()) maxId = Math.max(maxId, a.id);
    if (s.nextId <= maxId) add('ids', 0, `nextId ${s.nextId} <= maior id ${maxId}: colisão possível`);
    // the world's chance lives in the world (and goes into the save): without it a loaded world would not live the same future
    if (G.VR && !Number.isInteger(s.rng)) add('ids', 1, `o acaso do mundo se perdeu (S.rng = ${s.rng})`);
    // the map of where one can walk to must match the ground as it is now (a change nobody told it about leaves it stale)
    if (G.W.reachIds && !opts.noReach) {
      const L = G.W.reachIds(true); const n = N * N; const T = G.T;
      const pass = i => { const t = s.type[i]; if ((t < T.RIVER && !(s.dry && s.dry[i])) || s.cliff[i] || G.W.blocked(i)) return false; if (t === T.RIVER && s.deep[i] && !s.road[i] && !(s.ice && s.ice[i])) return false; const w = s.wall[i]; return !w || w === 2 || w === 3 || w === 4; };
      let bad = 0, ex = '';
      for (let i = 0; i < n && bad < 50; i++) {
        const p = pass(i);
        if (p !== (L[i] >= 0)) { if (!bad) ex = `casa ${i % N},${(i / N) | 0} ${p ? 'pisável sem região' : 'com região mas não pisável'}`; bad++; continue; }
        if (!p) continue;
        if (i % N < N - 1 && pass(i + 1) && L[i + 1] !== L[i]) { if (!bad) ex = `casas vizinhas ${i % N},${(i / N) | 0} em regiões diferentes`; bad++; }
        if (i + N < n && pass(i + N) && L[i + N] !== L[i]) { if (!bad) ex = `casas vizinhas ${i % N},${(i / N) | 0} em regiões diferentes`; bad++; }
      }
      if (bad) add('path', 1, `mapa de alcance desatualizado: ${bad}${bad >= 50 ? '+' : ''} casas (${ex})`);
    }
    // ---- people
    const bandOf = new Map(), armyOf = new Map();
    if (G.War && G.War.bands) for (const b of G.War.bands.values()) for (const id of b.members || []) { if (bandOf.has(id)) add('war', 1, `#${id} em dois bandos (${bandOf.get(id)} e ${b.id})`, id); bandOf.set(id, b.id); }
    const wz = s.wz || {}; const armies = (wz.armies || []).filter(a => !a.done);
    for (const a of armies) for (const id of a.members || []) { if (armyOf.has(id)) add('war', 1, `#${id} em dois exércitos (${armyOf.get(id)} e ${a.id})`, id); armyOf.set(id, a.id); }
    for (const v of s.villagers.values()) {
      const nm = `${v.name} #${v.id}`;
      if (!fin(v.x) || !fin(v.y)) { add('pop', 0, `${nm}: posição inválida ${v.x},${v.y}`, v.id); continue; }
      if (v.x < 0 || v.y < 0 || v.x >= N || v.y >= N) add('pop', 1, `${nm}: fora do mapa`, v.id);
      for (const k of ['age', 'hp', 'hunger', 'energy']) if (!fin(v[k])) add('pop', 1, `${nm}: ${k} = ${v[k]}`, v.id);
      if (v.hp <= 0) add('pop', 1, `${nm}: vivo com hp ${v.hp}`, v.id);
      // (a talk, a hug, a dance with someone: a moment, never forever — a wait that is not a number never runs out)
      if (v.task && v.task.type === 'talk' && (!fin(v.task.wait) || v.task.wait > (v.task.hug ? 3.01 : v.task.dance ? 10.01 : 4.01))) add('ai', 2, `${nm}: ${v.task.hug ? 'abraço' : v.task.dance ? 'dança' : 'conversa'} que não acaba (espera ${v.task.wait})`, v.id);
      // (a fish in the hands is a fish of the world's waters, carried as its food or as its good)
      if (v.carry && typeof v.carry.fish === 'string') { const F = G.Waters && G.Waters.FISH[v.carry.fish]; if (!F) add('eco', 3, `${nm}: carrega um peixe que não existe (${v.carry.fish})`, v.id); else if (v.carry.k !== 'food' && v.carry.k !== F.good) add('eco', 3, `${nm}: carrega ${F.name} como ${v.carry.k}`, v.id); if (!fin(v.carry.n) || v.carry.n <= 0) add('eco', 3, `${nm}: carga de peixe ${v.carry.n}`, v.id); }
      if (!s.settlements.has(v.set)) add('pop', 2, `${nm}: povoado ${v.set} não existe (captive=${!!v.captive})`, v.id);
      { const set = s.settlements.get(v.set); if (set && !v.captive && !v.aboard && !v.ug && !v.wrecked && v.age >= 3 && !(G.Expe && G.Expe.memberOf(v.id)) && !(v.task && (v.task.type === 'band' || v.task.type === 'swim' || v.task.type === 'naufrago' || v.task.type === 'muster')) && !(G.W.reachesTown ? G.W.reachesTown(v, set) : G.W.sameLand(v.x, v.y, set.cx, set.cy))) add('pop', v._stray && s.day - v._stray >= 2 ? 2 : 3, `${nm}: mora em ${set.name}, numa terra aonde não chega a pé${v._stray && s.day - v._stray >= 2 ? ' há ' + (s.day - v._stray) + ' dias' : ' (recente)'} (${v.task ? v.task.type : '-'})`, v.id); }
      const f = G.Fac.ofV(v); if (f && !f.alive) add('pop', 1, `${nm}: pertence a povo extinto ${f.name}`, v.id);
      // (the limbs a body has lost are limbs — armL, armR, leg —: the house lost was written over them, and whoever lived in a
      // house that fell worked and was shown as maimed, L-712)
      if (v.lost) { const odd = Object.keys(v.lost).filter(k => k !== 'armL' && k !== 'armR' && k !== 'leg'); if (odd.length) add('pop', 2, `${nm}: o campo dos membros perdidos guarda outra coisa (${odd.join(', ')}) — L-712`, v.id); }
      if (v.home) { const h = s.buildings.get(v.home); if (!h) add('pop', 2, `${nm}: casa ${v.home} não existe`, v.id); else if (h.set !== v.set && !v.captive) add('pop', 3, `${nm}: mora em outro povoado (${h.set} ≠ ${v.set})`, v.id); }
      if (v.partner) {
        const p = P(v.partner);
        { const p = v.partner && P(v.partner); if (p && (p.id === v.mother || p.id === v.father || v.id === p.mother || v.id === p.father || (v.mother && v.mother === p.mother) || (v.father && v.father === p.father))) add('fam', 2, `${nm}: companheiro ${p.name} é parente próximo`, v.id); }
        // (love is of the grown: D-1196 — a save of before may still hold one married at seventeen)
        if (v.age < 17) add('fam', 2, `${nm}: tem par aos ${Math.floor(v.age)} anos (o amor é de gente crescida, D-1196)`, v.id);
        if (v.partner === v.id) add('fam', 1, `${nm}: companheiro de si mesmo`, v.id);
        else if (p && p.partner !== v.id) add('fam', 2, `${nm}: companheiro ${p.name} não corresponde (aponta para ${p.partner})`, v.id);
        else if (!p && !s.dead.has(v.partner)) add('fam', 2, `${nm}: companheiro ${v.partner} sumiu`, v.id);
        else if (!p) add('fam', 2, `${nm}: companheiro ${v.partner} morto mas ainda registrado`, v.id);
      }
      for (const k of ['mother', 'father']) {
        const pid = v[k]; if (!pid) continue;
        if (pid === v.id) { add('fam', 0, `${nm}: ${k} de si mesmo`, v.id); continue; }
        const q = person(pid); if (!q) { add('fam', 3, `${nm}: ${k} ${pid} desconhecido`, v.id); continue; }
        const qb = q.born !== undefined ? q.born : s.day - q.age; const vb = v.born !== undefined ? v.born : s.day - v.age;
        if (fin(qb) && fin(vb) && vb - qb < 11) add('fam', 1, `${nm}: ${k} ${q.name} nasceu só ${(vb - qb).toFixed(1)} anos antes`, v.id);
        if (q.kids && !q.kids.includes(v.id)) add('fam', 3, `${nm}: ${k} ${q.name} não lista este filho`, v.id);
      }
      if (v.mother && v.mother === v.father) add('fam', 1, `${nm}: mãe e pai são a mesma pessoa`, v.id);
      // ancestors: no cycle (bounded walk)
      { let seen = new Set([v.id]), q = [v.mother, v.father], n = 0; while (q.length && n++ < 200) { const id = q.shift(); if (!id) continue; if (seen.has(id)) { if (id === v.id) add('fam', 0, `${nm}: é ancestral de si mesmo`, v.id); continue; } seen.add(id); const a = person(id); if (a) q.push(a.mother, a.father); } }
      if (v.aboard) { const sh = ships.get(v.aboard); if (!sh) add('sea', 1, `${nm}: a bordo do navio ${v.aboard} que não existe`, v.id); else { if (sh.sunk) add('sea', 1, `${nm}: a bordo de navio afundado`, v.id); if (!(sh.crew || []).includes(v.id)) add('sea', 2, `${nm}: a bordo de ${sh.kind}#${sh.id} mas fora da tripulação`, v.id); } }
      const t = v.task;
      if (t) {
        if (t.type === 'band') { const b = G.War.bands.get(t.band); if (!b) add('war', 2, `${nm}: tarefa de bando ${t.band} sem bando`, v.id); else if (!(b.members || []).includes(v.id)) add('war', 2, `${nm}: no bando ${b.id} mas fora da lista`, v.id); }
        if (t.type === 'muster' || t.army) { const a = (wz.armies || []).find(x => x.id === t.army); if (t.army && (!a || a.done) && t.type === 'muster') add('war', 2, `${nm}: reunindo-se a exército ${t.army} ${a ? 'encerrado' : 'inexistente'}`, v.id); }
        if (t.type === 'scene' && G.Scene && !G.Scene.list.some(x => x.id === t.sc && x.st === 'run')) add('scene', 1, `${nm}: preso numa cena que não está rodando`, v.id);
        if (t.type === 'escorted' && !P(t.by)) add('war', 2, `${nm}: escoltado por ${t.by} que não existe`, v.id);
        if (t.type === 'escorted' && !v.captive) add('war', 2, `${nm}: escoltado sem ser cativo`, v.id);
        // (who is in a riot, or guards it, is in one that is on — the save keeps the riot and what they do in it: L-190)
        if ((t.type === 'riot' || t.type === 'riotguard') && !(s.riots || []).some(R => R.id === t.r)) add('pol', 2, `${nm}: ${t.type === 'riot' ? 'no motim' : 'na guarda do motim'} ${t.r}, que não existe`, v.id);
        if (t.type === 'aboard' && !v.aboard) add('sea', 2, `${nm}: tarefa 'aboard' em terra`, v.id);
        if ((t.type === 'combat' || t.type === 'fight') && t.id && t.age > 60) add('ai', 3, `${nm}: combate há ${Math.round(t.age)} s`, v.id);
        // (who fetches a beast's body gets to it or leaves it: nobody waits beside a body the feet don't reach, L-706)
        if (t.type === 'hunt' && t.id && t.age > 45 && t.sk === undefined && !v.moving && !(v.downT > s.clock)) { const a = s.animals.get(t.id); const d = a && a.dead ? G.dist(v.x, v.y, a.x, a.y) : 0; if (d > 0.8) add('ai', 2, `${nm}: há ${Math.round(t.age)} s sem se mexer diante de uma presa morta que não alcança (a ${d.toFixed(2)}, prioridade ${t.pri || 0})`, v.id); }
        if (t.age > G.DAY_LEN * 3 && !{ aboard: 1, jail: 1, band: 1, swim: 0, scene: 0 }[t.type] && !t.saga) add('ai', 3, `${nm}: mesma tarefa '${t.type}' há ${(t.age / G.DAY_LEN).toFixed(1)} dias`, v.id);
      }
      if (v.captive) {
        const cf = G.Fac.get(v.captive.from);
        if (v.captive.from === G.Fac.idOfV(v)) add('war', 2, `${nm}: cativo do próprio povo`, v.id);
      }
      if ((v._pfN || 0) >= 6) add('path', 3, `${nm}: ${v._pfN} caminhos falhos seguidos (${t ? t.type : '-'})`, v.id);
      if (v.age < 2 && v.carried) continue;
      const i = G.W.idx(v.x, v.y);
      // (the bed of a sea the god parted is ground while it stays open)
      if (!v.aboard && !v.ug && !v.held && s.type[i] === G.T.DEEP && !(s.dry && s.dry[i]) && !(t && (t.type === 'swim' || t.type === 'naufrago'))) add('pop', 2, `${nm}: em mar profundo sem nadar (${t ? t.type : '-'})`, v.id);
    }
    // dead ones are nowhere among the living
    // (a band takes stock of its members every half second — war.js, bandUpdate —: one who broke and ran within that half second
    // is still on its list, and leaves it at the next tick; one in a scene keeps the band as the task it goes back to, T-220)
    const inBand = (v, bid) => { const t = v.task; if (t && t.type === 'band') return t.band === bid; const pt = t && t.type === 'scene' && G.Scene && G.Scene.prevTask(v); return pt ? pt.type === 'band' && pt.band === bid : !!t && (t.age || 0) < 0.6; };
    for (const [id, bid] of bandOf) { const v = P(id); if (!v) add('war', 1, `bando ${bid}: membro morto/inexistente #${id}`, id); else if (!inBand(v, bid)) { const b = G.War.bands.get(bid); if (!(b && b.campaign)) add('war', 3, `bando ${bid}: membro #${id} sem tarefa de bando (${v.task ? v.task.type : '-'})`, id); } }
    for (const a of armies) {
      const live = (a.members || []).filter(id => P(id));
      if ((a.members || []).length && !live.length) add('war', 2, `exército ${a.name}: todos os membros mortos, mas ativo (${a.phase})`);
      const w = (wz.wars || []).find(x => x.id === a.war); if (!w) add('war', 1, `exército ${a.name}: guerra ${a.war} não existe`); else if (w.end) {
        // (after the peace an army walks home and is closed when its band gets there, as on the screen: only one still
        // marching, camped, besieging or fighting is wrong — or one that never gets home — T-021)
        if (a.phase !== 'retorno' && a.phase !== 'retirada' && a.phase !== 'dispersado') add('war', 1, `exército ${a.name}: ativo (${a.phase}) numa guerra que terminou no ano ${w.end}`);
        else if (S().day - w.end > 2) add('war', 3, `exército ${a.name}: voltando para casa há ${S().day - w.end} anos, desde o fim da guerra`);
      }
      if (!G.Fac.get(a.fac) || !G.Fac.get(a.fac).alive) add('war', 1, `exército ${a.name}: povo ${a.fac} extinto`);
      if (S().day - (a.day || 0) > 40) add('war', 3, `exército ${a.name}: em campo há ${S().day - a.day} anos (${a.phase})`);
    }
    for (const w of (wz.wars || [])) {
      if (w.end) continue;
      const sidesA = w.a.filter(id => G.Fac.get(id) && G.Fac.get(id).alive), sidesB = w.b.filter(id => G.Fac.get(id) && G.Fac.get(id).alive);
      // (a people that has just fallen: its wars close at the next tick of the war, half a second on — T-026)
      const fresh = id => { const f = G.Fac.get(id); return f && !f.alive && fin(f.diedT) && s.clock - f.diedT < 1; };
      if (w.a.concat(w.b).some(fresh)) { /* closing */ }
      else if (!sidesA.length || !sidesB.length) add('war', 2, `guerra ${w.name}: um dos lados não existe mais e ela segue`);
      else if (!sidesA.some(a => sidesB.some(b => G.Fac.atWar(a, b)))) add('war', 2, `guerra ${w.name}: ativa sem nenhum par em guerra`);
      if (s.day - w.start > 60) add('war', 3, `guerra ${w.name}: dura ${s.day - w.start} anos`);
    }
    for (const b of (wz.battles || [])) if (b.open && b.t0 !== undefined && s.clock - b.t0 > G.DAY_LEN * 2) add('war', 2, `batalha ${b.name}: aberta há ${((s.clock - b.t0) / G.DAY_LEN).toFixed(1)} dias`);
    if (G.War && G.War.bands) for (const b of G.War.bands.values()) {
      if (!G.Fac.get(b.fac) || !G.Fac.get(b.fac).alive) add('war', 1, `bando ${b.id}: povo extinto`);
      if (b.enemy && !G.Fac.atWar(b.fac, b.enemy) && b.st !== 'retorno' && b.goal !== 'defesa') add('war', 2, `bando ${b.id} (${b.st}): marcha contra ${b.enemy} sem guerra`);
      if (b.life > G.DAY_LEN * 6) add('war', 3, `bando ${b.id}: existe há ${(b.life / G.DAY_LEN).toFixed(1)} dias (${b.st})`);
    }
    // ---- peoples
    for (const f of s.factions.values()) {
      if (!f.alive) continue;
      const sets = G.Fac.settlementsOf(f.id); const pop = G.Fac.pop(f.id);
      if (!sets.length) add('pol', 1, `${f.name}: vivo sem povoado`);
      if (!G.Fac.capitalOf(f.id)) add('pol', 1, `${f.name}: sem capital`);
      else if (G.Fac.capitalOf(f.id).fac !== f.id) add('pol', 1, `${f.name}: capital pertence a outro povo`);
      if (f.leader) { const l = P(f.leader); if (!l) add('pol', 1, `${f.name}: governante ${f.leader} não está vivo`); else if (G.Fac.idOfV(l) !== f.id && !l.captive) add('pol', 2, `${f.name}: governante ${l.name} é de outro povo`); }
      else if (pop >= 4) add('pol', 3, `${f.name}: ${pop} almas e nenhum governante`);
      if (!pop) add('pol', 2, `${f.name}: vivo sem ninguém`);
      for (const k in f.stock) { const x = f.stock[k]; if (typeof x === 'number' && (!isFinite(x) || x < -0.01)) add('eco', 1, `${f.name}: estoque ${k} = ${x}`); }
      for (const k in f.rel) { const g = s.factions.get(+k); if (!g) { add('pol', 3, `${f.name}: relação com povo inexistente ${k}`); continue; } if (g.rel[f.id] !== f.rel[k]) add('pol', 1, `${f.name}↔${g.name}: relação não é o mesmo objeto dos dois lados`); const r = f.rel[k]; if (r.st === 'guerra' && !g.alive) add('pol', 3, `${f.name}: em guerra com povo extinto ${g.name}`); }
      const other = [...s.factions.values()].filter(g => g !== f && g.alive && g.leader && g.leader === f.leader); if (other.length) add('pol', 1, `${f.name}: governante compartilhado com ${other[0].name}`);
    }
    for (const st of s.settlements.values()) { const f = G.Fac.get(st.fac); if (!f) add('pol', 1, `povoado ${st.name}: povo ${st.fac} não existe`); else if (!f.alive) add('pol', 1, `povoado ${st.name}: povo extinto ${f.name}`); }
    // ---- buildings
    for (const b of s.buildings.values()) {
      if (!fin(b.x) || !fin(b.y)) add('city', 1, `prédio ${b.type}#${b.id}: posição inválida`);
      if (b.set && !s.settlements.has(b.set) && b.type !== 'ruin') add('city', 2, `prédio ${b.type}#${b.id}: povoado ${b.set} não existe`);
      if (b.hp !== undefined && !fin(b.hp)) add('city', 1, `prédio ${b.type}#${b.id}: hp ${b.hp}`);
      if (b.progress !== undefined && (!fin(b.progress) || b.progress < -0.001 || b.progress > 1.001)) add('city', 2, `prédio ${b.type}#${b.id}: progresso ${b.progress}`);
      if (b.built && b.progress !== undefined && b.progress < 0.999 && !b.upgradeFrom) add('city', 3, `prédio ${b.type}#${b.id}: pronto com progresso ${b.progress}`);
      for (const k in b.need || {}) if (!fin(b.need[k]) || b.need[k] < -0.01) add('city', 2, `prédio ${b.type}#${b.id}: falta ${k} = ${b.need[k]}`);
      if (fin(b.x) && fin(b.y)) { let bad = 0, by = 0; for (let ty = b.y; ty < b.y + b.h; ty++) for (let tx = b.x; tx < b.x + b.w; tx++) { const o = s.occ[ty * G.N + tx]; if (o !== b.id) { bad++; by = o; } } if (bad) add('city', 2, `prédio ${b.type}#${b.id}: ${bad} casa(s) do terreno marcadas como de ${by ? (s.buildings.get(by) ? s.buildings.get(by).type + '#' + by : 'fantasma #' + by) : 'ninguém'}`); }
    }
    // a merchant house flies its banner over the family that earned it (trade.js, D-158): the town's day saw its holder under
    // it — or away with no roof — within the last two days; a banner left on the walls of a house let to others is L-711
    for (const b of s.buildings.values()) {
      const e = b.elite; if (!e || e.dono === undefined) continue; // (a banner of before the rule: the town's next day reads it)
      const o = e.dono ? s.villagers.get(e.dono) : null; const late = s.day - (fin(e.ok) ? e.ok : -1e9);
      if (late > 2) add('eco', 3, `${b.type}#${b.id}: a bandeira da casa de mercadores de ${e.fam} ${o ? (o.home === b.id ? 'não foi vista pelo dia da cidade' : 'está numa casa onde a família (' + o.name + ') não mora') : 'está numa casa sem ninguém da família'} há ${Math.min(999, Math.round(late))} dias (L-711)`);
    }
    // a block of a metropolis keeps a walkable ring: no building that blocks touches it, not even one it did not pull down (L-077)
    for (const b of s.buildings.values()) {
      if (b.type !== 'quarteirao' || !fin(b.x) || !fin(b.y)) continue;
      let by = null; for (let ty = b.y - 1; ty <= b.y + b.h && !by; ty++) for (let tx = b.x - 1; tx <= b.x + b.w; tx++) { if (ty >= b.y && ty < b.y + b.h && tx >= b.x && tx < b.x + b.w) continue; if (tx < 0 || ty < 0 || tx >= G.N || ty >= G.N) continue; const o = s.buildings.get(s.occ[ty * G.N + tx]); if (o && o.blocks && o !== b) { by = o; break; } }
      if (by) add('city', 3, `quarteirão#${b.id}: ${by.type}#${by.id} encostado nele (o anel de passagem fechou)`);
    }
    // a town's wall never stands inside another town's walls: there it shuts a pocket with no gate of either (L-342)
    // a gate whose way through is shut by blocking buildings on both sides of the wall line (L-348)
    { const blk = j => { const o = s.occ[j]; const b = o && s.buildings.get(o); return !!(b && b.blocks); }; const wl = j => s.wall[j] === 1 || s.wall[j] === 2 || s.wall[j] === 4;
      for (let i = 0; i < N * N; i++) { const w = s.wall[i]; if (w !== 2 && w !== 4) continue; const x = i % N, y = (i / N) | 0; if (x < 1 || y < 1 || x >= N - 1 || y >= N - 1) continue;
        const ew = wl(i - 1) && wl(i + 1), ns = wl(i - N) && wl(i + N); const a = ew ? [i - N, i + N] : ns ? [i - 1, i + 1] : null;
        if (a && blk(a[0]) && blk(a[1])) add('city', 3, `o portão em (${x},${y}) está fechado por prédios dos dois lados`); } }
    // a gate of a wall planned by the rule of the gates that open (w.v >= 2) lets one through: never a blocking building or a wall
    // glued to a side of it across the line, never a corner of the line (L-491, L-689; the gates cut for a pocket, w.ways, apart)
    for (const w of s.walls || []) { if (!(w.v >= 2)) continue; const on = new Set(w.tiles), ways = new Set(w.ways || []); const ln = j => on.has(j) || s.wall[j] === 1 || s.wall[j] === 2 || s.wall[j] === 4; const blk = j => { const o = s.occ[j]; const b = o && s.buildings.get(o); return !!(b && b.blocks); };
      for (const i of w.gates) { if (ways.has(i) || (s.wall[i] !== 2 && s.wall[i] !== 4)) continue; const x = i % N, y = (i / N) | 0; if (x < 1 || y < 1 || x >= N - 1 || y >= N - 1) continue;
        const ew = ln(i - 1) || ln(i + 1), ns = ln(i - N) || ln(i + N); const bad = j => blk(j) || ln(j);
        const why = ew && ns ? 'num canto do muro' : (ew ? bad(i - N) || bad(i + N) : ns ? bad(i - 1) || bad(i + 1) : false) ? 'com um prédio ou um muro colado num lado' : '';
        if (why) add('city', 3, `o portão em (${x},${y}) não deixa passar: ${why} (L-491)`); } }
    // a building of a town shut off by the town's own standing wall, where a gate in it would open the way (L-344)
    if (G.Siege && G.Siege.openWays) { const ws = (s.walls || []).filter(w => w.done && s.settlements.has(w.set)); if (ws.length) { const w = ws[(wallTurn++) % ws.length], st = s.settlements.get(w.set); const o = G.Siege.openWays(st, w, true); if (o.length) add('city', 3, `o muro de ${st.name} (#${w.id}) fecha ${o.length} prédio(s) da cidade: um portão em (${o[0] % N},${(o[0] / N) | 0}) abriria o caminho`); } }
    if (G.Siege && G.Siege.walledIn) for (const w of s.walls || []) { const st = s.settlements.get(w.set); for (const i of w.tiles) if (s.wall[i] && s.wall[i] !== 3 && G.Siege.walledIn(i, w)) { add('city', 3, `o muro de ${st ? st.name : '#' + w.set} (#${w.id}) tem casa de pé em (${i % G.N},${(i / G.N) | 0}), dentro do muro de outra cidade`); break; } }
    // no wall standing on the lot of an open ground with a plan — the square, the fair: the world walks across it, its plan has its
    // floor there (L-466)
    if (G.Interiors && G.Interiors.TYPES) for (const w of s.walls || []) { const st = s.settlements.get(w.set); for (const i of w.tiles) { const ob = s.wall[i] && s.wall[i] !== 3 && s.occ[i] ? s.buildings.get(s.occ[i]) : null; if (ob && !ob.blocks && G.Interiors.TYPES[ob.type]) { add('city', 3, `o muro de ${st ? st.name : '#' + w.set} (#${w.id}) tem casa de pé em (${i % G.N},${(i / G.N) | 0}), no lote de ${ob.type}#${ob.id} (chão aberto de planta)`); break; } } }
    // nor on a fenced ground — a pen, a stable, a captives' pen, a graveyard: its fence is the wall there (L-606)
    if (G.W.FENCED) for (const w of s.walls || []) { const st = s.settlements.get(w.set); for (const i of w.tiles) { const ob = s.wall[i] && s.wall[i] !== 3 && s.occ[i] ? s.buildings.get(s.occ[i]) : null; if (ob && !ob.blocks && G.W.FENCED[ob.type]) { add('city', 3, `o muro de ${st ? st.name : '#' + w.set} (#${w.id}) tem casa de pé em (${i % G.N},${(i / G.N) | 0}), no chão cercado de ${ob.type}#${ob.id}`); break; } } }
    { let ghost = 0, ex = 0; for (let i = 0; i < s.occ.length; i++) { const o = s.occ[i]; if (o && !s.buildings.has(o)) { ghost++; ex = o; } } if (ghost) add('city', 2, `${ghost} casa(s) do mapa ocupadas por prédio inexistente #${ex}`); }
    // ---- the memory of the dead: cemeteries hold twelve, a grave and its record agree, nobody is kept past three
    // generations unless they mattered or the living are their children and grandchildren (L-072)
    // (a cemetery that fell keeps its graves under the ruin, as the stories that go to a grave know: T-191)
    const holds = b => b.type === 'cemetery' || (b.type === 'ruin' && b.origType === 'cemetery');
    for (const b of s.buildings.values()) {
      if (!holds(b)) continue;
      const gr = b.graves || []; if (gr.length > 12) add('mem', 3, `cemitério #${b.id}: ${gr.length} túmulos (cabem 12)`);
      for (const id of gr) { const d = s.dead.get(id); if (d && d.grave !== b.id) add('mem', 3, `cemitério #${b.id}: o túmulo de ${d.name} #${id} aponta para ${d.grave}`); }
    }
    for (const [id, d] of s.dead) if (d.grave) { const b = s.buildings.get(d.grave); if (b && (!holds(b) || !(b.graves || []).includes(id))) add('mem', 3, `${d.name} #${id}: enterrado no cemitério ${d.grave}, que não guarda seu túmulo`); }
    { const m = QA.memAfter; if (m && m.world === s && m.day === s.day && m.n) add('mem', 3, `na virada do ano ficaram ${m.n} morto(s) de mais de 80 anos que ninguém lembra (ex.: ${m.ex.name}, ano ${m.ex.died})`); }
    // ---- quarters of the towns
    if (G.Urban) {
      const owner = new Map(); const NC = Math.ceil(G.N / G.Urban.C);
      for (const st of s.settlements.values()) {
        const u = st.urb; if (!u) continue;
        if (!Array.isArray(u.d)) { add('urb', 1, `${st.name}: bairros não são uma lista`); continue; }
        const names = new Set();
        for (const d of u.d) {
          const nm = `bairro ${d && d.name}#${d && d.id} de ${st.name}`;
          if (!d || !d.id || typeof d.name !== 'string' || !d.name) { add('urb', 1, `${st.name}: bairro sem id ou sem nome`); continue; }
          if (d.set !== st.id) add('urb', 2, `${nm}: diz ser do povoado ${d.set}`);
          if (!G.Urban.KINDS[d.k]) add('urb', 2, `${nm}: vocação desconhecida ${d.k}`);
          if (names.has(d.name.toLowerCase())) add('urb', 2, `${nm}: nome repetido na mesma cidade`); names.add(d.name.toLowerCase());
          if (!Array.isArray(d.cells) || (!d.cells.length && !(d.gone > 0))) add('urb', 2, `${nm}: sem chão`);
          else for (const c of d.cells) { if (!Number.isInteger(c) || c < 0 || c >= NC * NC) { add('urb', 1, `${nm}: célula inválida ${c}`); break; } const o = owner.get(c); if (o && o !== d) add('urb', o.set === d.set ? 2 : 4, `${nm}: divide o chão com ${o.name}${o.set === d.set ? '' : ' (de outra cidade: na virada do dia, um passo)'}`); owner.set(c, d); }
          if (!fin(d.x) || !fin(d.y)) add('urb', 2, `${nm}: centro inválido`);
          if (!(d.born <= s.day)) add('urb', 2, `${nm}: nasceu no futuro (${d.born})`);
          if (d.hist && !Array.isArray(d.hist)) add('urb', 2, `${nm}: história não é uma lista`);
        }
        // (judged by the town's look of the day: one that fell to a village since has not seen its quarters start to fade — T-023)
        const look = G.Urban.peek(st.id);
        if ((st.tier || 0) < 2 && look && look.rank !== undefined && look.rank < 2 && u.d.some(d => d.k !== 'agrario' && (d.gone || 0) === 0)) add('urb', 3, `${st.name}: ${G.City.tierName(st).toLowerCase()} com bairro que não é de campos`);
      }
    }
    // ---- the life of the towns (gardens, shacks, the quay, purses, thefts, the jail)
    {
      const jails = new Map();
      for (const b of s.buildings.values()) {
        if (b.type === 'horta') { const h = s.buildings.get(b.home); if (!h) add('urb', 3, `horta#${b.id}: sem a casa ${b.home}`); if (!fin(b.g || 0) || (b.g || 0) < 0 || (b.g || 0) > 1.0001) add('urb', 2, `horta#${b.id}: crescimento ${b.g}`); }
        if (b.type === 'cadeia') jails.set(b.id, 0);
        if (b.crates && b.crates.length > 10) add('urb', 3, `${b.type}#${b.id}: ${b.crates.length} caixas no cais (máximo 10)`);
        if (b.crates) for (const c of b.crates) if (!c || !fin(c.n) || c.n <= 0) { add('urb', 2, `${b.type}#${b.id}: caixa vazia ou inválida no cais`); break; }
        if (b.coin !== undefined && (!fin(b.coin) || b.coin < -0.01)) add('urb', 2, `${b.type}#${b.id}: ${b.coin} moedas na casa`);
      }
      for (const v of s.villagers.values()) {
        const nm = `${v.name} #${v.id}`;
        if (v.purse !== undefined && (!fin(v.purse) || v.purse < -0.01)) add('urb', 2, `${nm}: bolso com ${v.purse} moedas`);
        if (v._q && G.Life && G.Life.inQueue && !G.Life.inQueue(v)) add('urb', 2, `${nm}: acha que está na fila ${v._q}, que não o conhece (L-085)`);
        if (v.jail) {
          const b = s.buildings.get(v.jail);
          if (!b || b.type !== 'cadeia') add('urb', 2, `${nm}: preso numa cadeia que não existe (${v.jail})`);
          else jails.set(b.id, (jails.get(b.id) || 0) + 1);
          if (!(v.jailUntil >= 0) || v.jailUntil > s.day + 6) add('urb', 2, `${nm}: pena até o ano ${v.jailUntil}`);
          if (!(v.task && (v.task.type === 'cela' || v.task.type === 'levado'))) add('urb', 3, `${nm}: preso fora da cela (${v.task ? v.task.type : '-'})`);
        }
        if (v.rua && !(v.rua <= s.day)) add('urb', 3, `${nm}: sem casa desde o futuro (${v.rua})`);
      }
      for (const [id, n] of jails) if (n > ((G.BDEF.cadeia && G.BDEF.cadeia.cells) || 4)) add('urb', 2, `cadeia#${id}: ${n} presos para ${G.BDEF.cadeia.cells} celas`);
      for (const c of s.crimes || []) {
        if (!c || !c.id || !fin(c.n) || c.n < 0) { add('urb', 2, 'crime sem id ou com valor inválido'); continue; }
        if (!s.villagers.has(c.thief) && !s.dead.has(c.thief)) add('urb', 3, `crime#${c.id}: ladrão ${c.thief} não existe`);
        if (!(c.day <= s.day)) add('urb', 2, `crime#${c.id}: no futuro`);
      }
    }
    // ---- the god's gifts to the towns (citygifts.js): gold on the ground lies where one can walk, the wine flows in a town that exists
    if (s.gifts) {
      const g = s.gifts; const T = G.T;
      if (!Array.isArray(g.piles) || !Array.isArray(g.rains) || !Array.isArray(g.wine)) add('gift', 1, 'S.gifts sem as listas de ouro e vinho');
      else {
        if (g.rains.filter(r => !r.from).length > 2) add('gift', 3, `${g.rains.length} chuvas de ouro ao mesmo tempo (máximo 2)`);
        for (const rn of g.rains) {
          if (!fin(rn.t) || !(rn.drops >= 0) || !fin(rn.street) || !fin(rn.n)) { add('gift', 2, `chuva de ouro#${rn.id}: contas inválidas`); continue; }
          // every coin that fell in the street is in a pile, in somebody's hands, in the town's store, or sunk
          let left = 0; for (const q of g.piles) if (q.rain === rn.id) left += q.n;
          const sum = Object.values(rn.got || {}).reduce((a, b) => a + b, 0);
          if (Math.abs(rn.street - (rn.n + left + rn.found + rn.sunk)) > 0.01) add('gift', 2, `chuva de ouro#${rn.id}: caíram ${rn.street} moedas na rua, ${rn.n} catadas + ${left} no chão + ${rn.found} achadas + ${rn.sunk} perdidas`);
          if (Math.abs(sum - rn.n) > 0.01) add('gift', 2, `chuva de ouro#${rn.id}: ${rn.n} catadas, mas as mãos somam ${sum}`);
        }
        for (const q of g.piles) {
          if (!fin(q.x) || !fin(q.y) || !(q.n > 0) || !fin(q.t)) { add('gift', 1, `ouro#${q.id}: monte inválido`); continue; }
          if (q.x < 0 || q.y < 0 || q.x >= N || q.y >= N) { add('gift', 1, `ouro#${q.id}: fora do mapa`); continue; }
          const i = G.W.idx(q.x, q.y);
          if (s.type[i] < T.SAND || !G.W.walkable(i)) add('gift', 2, `ouro#${q.id}: ${q.n} moedas onde ninguém pisa (${q.x.toFixed(1)},${q.y.toFixed(1)})`);
          if (s.clock - q.t > G.DAY_LEN * 3 + 2) add('gift', 3, `ouro#${q.id}: no chão há mais de três dias`);
        }
        const towns = new Set();
        for (const w of g.wine) {
          if (!s.settlements.has(w.set)) add('gift', 2, `vinho#${w.id}: a cidade ${w.set} não existe`);
          if (towns.has(w.set)) add('gift', 2, `vinho#${w.id}: dois vinhos na mesma cidade`); towns.add(w.set);
          if (!fin(w.until) || w.until - s.clock > G.DAY_LEN * 0.5 + 0.01) add('gift', 2, `vinho#${w.id}: dura até ${w.until}`);
        }
      }
    }
    // ---- the dead who walk (beyond.js): a haunt has its cemetery, a ghost is someone dead (one brought back is no ghost)
    if (s.beyond) {
      const b = s.beyond;
      if (!Array.isArray(b.haunts)) add('alem', 1, 'S.beyond sem a lista de assombrações');
      else for (const h of b.haunts) {
        const cem = s.buildings.get(h.cem);
        if (!cem || cem.type !== 'cemetery') add('alem', 2, `assombração#${h.id}: o cemitério ${h.cem} não existe`);
        if (!fin(h.until) || h.until - s.day > 2) add('alem', 2, `assombração#${h.id}: dura até o ano ${h.until}`);
        if (!Array.isArray(h.ghosts) || h.ghosts.length > 6) add('alem', 3, `assombração#${h.id}: ${h.ghosts ? h.ghosts.length : '?'} fantasmas (máximo 6)`);
        for (const g of h.ghosts || []) {
          if (!fin(g.x) || !fin(g.y) || g.x < 0 || g.y < 0 || g.x >= N || g.y >= N) { add('alem', 1, `fantasma#${g.id}: posição inválida`); continue; }
          if (s.villagers.has(g.vid)) add('alem', 2, `fantasma de ${g.name} #${g.vid}, que está vivo`);
          else if (!s.dead.has(g.vid)) add('alem', 3, `fantasma de ${g.name} #${g.vid}, que nem o registro dos mortos lembra`);
        }
      }
    }
    // ---- hearts, blades and dreams (fates.js): an arrow of love is short and between two free people; one duel at a time,
    // between two of peoples at war; a dream is of a people that exists
    if (s.fates) {
      const F = s.fates;
      if (!Array.isArray(F.loves) || !Array.isArray(F.duels) || !Array.isArray(F.dreams)) add('fado', 1, 'S.fates sem as listas de amores, duelos e sonhos');
      else {
        const inLove = new Set();
        for (const l of F.loves) {
          if (!fin(l.t) || l.t > 151) add('fado', 2, `amor#${l.id}: dura ${l.t}s (máximo 150)`);
          for (const id of [l.a, l.b]) { if (inLove.has(id)) add('fado', 2, `amor#${l.id}: #${id} em dois amores ao mesmo tempo`); inLove.add(id); }
          const a = P(l.a), b = P(l.b);
          if (!l.done && a && b && ((a.partner && a.partner !== b.id) || (b.partner && b.partner !== a.id))) add('fado', 3, `amor#${l.id}: ${a.name} e ${b.name} correm um para o outro, mas um deles já tem par`);
        }
        if (F.duels.length > 1) add('fado', 2, `${F.duels.length} duelos de campeões ao mesmo tempo`);
        for (const d of F.duels) {
          if (!fin(d.t) || d.t > 91) add('fado', 2, `duelo#${d.id}: dura ${d.t}s (máximo 90)`);
          if (!fin(d.x) || !fin(d.y)) add('fado', 1, `duelo#${d.id}: lugar inválido`);
          if (d.a === d.b) add('fado', 1, `duelo#${d.id}: um campeão contra si mesmo`);
        }
        for (const d of F.dreams) if (!s.factions.has(d.fac) || !['obra', 'paz', 'fe', 'mar'].includes(d.k)) add('fado', 3, `sonho de ${d.fac}: povo ou sonho desconhecido (${d.k})`);
      }
    }
    // ---- the sudden winter (winter.js): the ice is on deep water only, and there is ice where — and only where — a winter froze it
    {
      const L = s.winters || []; const T = G.T; const mine = new Set();
      for (const w of L) {
        if (!fin(w.t) || w.t > G.DAY_LEN + 1) add('gelo', 2, `inverno#${w.id}: dura ${w.t}s (máximo ${G.DAY_LEN})`);
        for (const i of w.tiles || []) { mine.add(i); if (s.type[i] !== T.RIVER || !s.deep[i]) add('gelo', 2, `inverno#${w.id}: gelo na casa ${i % N},${(i / N) | 0}, que não é água funda`); if (!(s.ice && s.ice[i])) add('gelo', 2, `inverno#${w.id}: a casa ${i % N},${(i / N) | 0} deveria estar congelada`); }
      }
      if (s.ice) { let stray = 0, ex = -1; for (let i = 0; i < s.ice.length; i++) if (s.ice[i] && !mine.has(i)) { stray++; if (ex < 0) ex = i; } if (stray) add('gelo', 2, `${stray} casa(s) de gelo sem inverno (ex.: ${ex % N},${(ex / N) | 0})`); }
    }
    // ---- the parted sea (seapart.js): the bed is dry where — and only where — an open parting holds the water back
    {
      const L = s.parts || []; const T = G.T; const mine = new Set(); const D = s.dry; const ST = { abre: 1, aberto: 1, fecha: 1 };
      if (L.length > 2) add('marAberto', 3, `${L.length} mares abertos ao mesmo tempo (máximo 2)`);
      for (const p of L) {
        const nm = `mar aberto#${p.id}`;
        if (!ST[p.st]) add('marAberto', 1, `${nm}: estado desconhecido (${p.st})`);
        if (!fin(p.t) || p.t > G.DAY_LEN * 0.75 + 1) add('marAberto', 2, `${nm}: aberto há ${p.t}s (máximo ${G.DAY_LEN * 0.75})`);
        for (const i of p.tiles || []) {
          if (s.type[i] > T.SEA) add('marAberto', 2, `${nm}: a casa ${i % N},${(i / N) | 0} do fundo não é mar`);
          if (p.st === 'abre') { if (D && D[i]) add('marAberto', 2, `${nm}: ainda se abrindo, mas a casa ${i % N},${(i / N) | 0} já é chão`); }
          else { mine.add(i); if (!(D && D[i])) add('marAberto', 2, `${nm}: a casa ${i % N},${(i / N) | 0} deveria estar seca`); }
        }
      }
      if (D) { let stray = 0, ex = -1; for (let i = 0; i < D.length; i++) if (D[i] && !mine.has(i)) { stray++; if (ex < 0) ex = i; } if (stray) add('marAberto', 2, `${stray} casa(s) de fundo seco sem mar aberto (ex.: ${ex % N},${(ex / N) | 0})`); }
      if (D) {
        for (const sh of s.ships) if (G.W.inb(sh.x, sh.y) && D[G.W.idx(sh.x, sh.y)]) add('marAberto', 2, `${sh.kind}#${sh.id}: navio encalhado no fundo do mar aberto`);
        for (const a of s.animals.values()) { if (a.dead || !G.W.inb(a.x, a.y) || !D[G.W.idx(a.x, a.y)]) continue; const sp = G.Animals.DEF[a.kind]; if (sp && sp.cls === 'water') add('marAberto', 3, `${a.kind}#${a.id}: bicho do mar na areia do fundo`); }
        for (const v of s.villagers.values()) if (v.task && v.task.type === 'swim' && G.W.inb(v.x, v.y) && D[G.W.idx(v.x, v.y)]) add('marAberto', 3, `${v.name}#${v.id}: nadando em chão seco`);
      }
      for (const v of s.villagers.values()) if (v.task && (v.task.type === 'fundo' || v.task.type === 'sair') && !L.some(p => p.id === v.task.part)) add('marAberto', 3, `${v.name}#${v.id}: ${v.task.type} num mar aberto que já se fechou`);
    }
    // ---- the incarnation (possess.js): one body lent to the player, and only while it can be lived
    {
      const a = s.avatar; const KINDS = (G.Possess && G.Possess.KINDS) || {};
      let marked = 0;
      for (const v of s.villagers.values()) if (v.task && v.task.type === 'avatar') { marked++; if (!a || a.id !== v.id) add('avatar', 1, `${v.name}#${v.id}: tem a tarefa 'avatar' sem ser o corpo encarnado`, v.id); }
      if (a) {
        const v = s.villagers.get(a.id);
        if (!v) add('avatar', 1, `S.avatar aponta para #${a.id}, que não está entre os vivos${s.dead.has(a.id) ? ' (morreu)' : ''}`);
        else {
          const nm = `${v.name}#${v.id} (encarnado)`;
          if (!v.task || v.task.type !== 'avatar') add('avatar', 1, `${nm}: a tarefa é ${v.task ? v.task.type : 'nenhuma'}, não 'avatar'`, v.id);
          if (v.aboard || v.jail || v.captive || v.held || v.air || v.ug) add('avatar', 1, `${nm}: ${v.aboard ? 'a bordo' : v.jail ? 'preso' : v.captive ? 'cativo' : v.held ? 'na mão do deus' : v.air ? 'no ar' : 'na caverna'} e ainda encarnado`, v.id);
          // (dentro só onde a planta tem lugar para o corpo — um cômodo, uma escada, a casca de um prédio de planta —, ou dormindo na
          // própria cama; fora, na soleira e nos degraus que a planta anda: Possess.onPlan, a mesma regra do passo do mundo — L-162)
          // (the floor of a plan is of a body on that plan — in a room, or out on its steps, its square, its rows —: taken in a
          // room, the mark put the body out at the door, off the plan, with the floor still written, L-741)
          if (!v.inside && a.lv !== null && a.lv !== undefined && !G.Possess.onPlan(v)) add('avatar', 2, `${nm}: fora de qualquer prédio e de qualquer planta com o piso de dentro escrito (${a.lv}) — L-741`, v.id);
          if (v.inside && !(v.sleeping && v.inside === v.home) && !G.Possess.onPlan(v)) add('avatar', 2, `${nm}: dentro de ${v.inside} fora de um lugar da planta e sem estar dormindo em casa`, v.id);
          // (where the world does not walk, the body may only be in the water — swimming, or wading the sea's shallows — and
          // marked so, for the world to leave it there; out of the water the mark goes)
          const ti = G.W.idx(v.x, v.y), wet = s.type[ti] <= G.T.RIVER && !(s.dry && s.dry[ti]) && !(s.ice && s.ice[ti]) && !s.road[ti], afl = G.Possess.afloat(v);
          if (!v.inside && !G.W.walkableXY(v.x, v.y) && !(wet && afl) && !G.Possess.onPlan(v)) add('avatar', 3, `${nm}: ${wet ? 'na água sem a marca de quem nada (o mundo o puxaria para fora)' : 'de pé num lugar onde ninguém pisa'} (${v.x.toFixed(1)},${v.y.toFixed(1)})`, v.id);
          if (afl && G.W.walkableXY(v.x, v.y)) add('avatar', 3, `${nm}: com a marca de quem nada, em chão onde o mundo anda`, v.id);
          if (v.age < 6) add('avatar', 2, `${nm}: criança pequena demais encarnada`, v.id);
        }
        if (!KINDS[a.kind]) add('avatar', 2, `S.avatar: tipo de encarnação desconhecido (${a.kind})`);
        if (!Array.isArray(a.asks) || a.asks.length > 6) add('avatar', 3, `S.avatar: chamados malformados (${a.asks && a.asks.length})`);
        if (!Array.isArray(a.seen) || a.seen.length > 20 || !Array.isArray(a.met) || a.met.length > 60) add('avatar', 3, 'S.avatar: memórias do corpo malformadas ou grandes demais');
        for (const k in a.deeds || {}) if (!fin(a.deeds[k]) || a.deeds[k] < 0) add('avatar', 3, `S.avatar: feito ${k} = ${a.deeds[k]}`);
        if (!fin(a.since) || a.since > s.day) add('avatar', 3, `S.avatar: desde o dia ${a.since} (hoje ${s.day})`);
      }
      if (marked > 1) add('avatar', 1, `${marked} pessoas com a tarefa 'avatar' ao mesmo tempo`);
      // (the view: the mode and the truth agree — never the god's eye on a body nobody lives, never a lived body unseen)
      if (G.Modes && G.Modes.state === 'INC' && !a) add('avatar', 2, 'o Modo Encarnado está ativo sem ninguém encarnado');
    }
    // ---- the 3D of the body (realm3d, ground3d, fx3d): only seen, but it must show the world as it is — the ground's
    // picture painted from the tiles the world has now, the particles in their bounds, the trees falling only while they fall
    if (G.Realm && G.Realm.on && G.Ground3D && G.Ground3D.check) {
      const b = (G.Possess && G.Possess.body()) || null;
      if (b) { const c = G.Ground3D.check(b.x, b.y, 30, 200); if (c.n > 50 && c.bad > c.n * 0.25) add('vista3d', 3, `o chão do 3D não bate com o mundo em ${c.bad} de ${c.n} casas perto do corpo`);
        // (the white of the cold under the grass's picture turns mint and purple — L-125; the snow on the water or in the
        // warm is left to e11, which owns a quiet world: the god's Change of Climate may lag the picture a moment)
        if (c.paleBad) add('vista3d', 3, `o branco do frio debaixo da figura do capim em ${c.paleBad} de ${c.n} casas perto do corpo (a neve ciano e roxa)`); }
      if (G.FX3D && G.FX3D.check) for (const m of G.FX3D.check()) add('vista3d', 2, m);
      if (G.People3D && G.People3D.check) for (const m of G.People3D.check()) add('vista3d', 2, m);
      if (G.Dragon3D && G.Dragon3D.check) for (const m of G.Dragon3D.check()) add('vista3d', 2, m);
      if (G.Things3D && G.Things3D.check) for (const m of G.Things3D.check()) add('vista3d', 2, m);
      // (the eye of the body never ends a frame inside the ground, a house or a wall — L-106; asleep in its own bed the body is indoors)
      // (the feet stand on the floor the body walks on — the earth or a boulder's faces — and never sink into it)
      const ab = b && !b.inside && G.Modes && G.Modes.state === 'INC' && G.Avatar && G.Avatar.state();
      if (ab && ab.loco !== 'climb' && ab.Y < G.Avatar.floorAt(ab.X, ab.Z) - 0.1) add('vista3d', 2, `os pés do corpo afundaram ${(G.Avatar.floorAt(ab.X, ab.Z) - ab.Y).toFixed(2)} m no chão ou numa pedra`);
      // (and indoors too — in a yard, a room, a storey —: only the body asleep in its bed is left out. Left out indoors, the eye in the
      // head through the whole yard of a tavern was never told, L-1860)
      if (b && G.Modes && G.Modes.state === 'INC') for (const m of QA.eye()) add('vista3d', 2, m);
    }
    // ---- the dragon (dragon.js): where it is, what it holds, and who is climbing to its lair
    {
      const L = s.dragons || []; const T = G.T; const ST = { chega: 1, caca: 1, passe: 1, curva: 1, rouba: 1, volta: 1, dorme: 1, luta: 1, parte: 1, morre: 1 };
      if (L.filter(d => d.st !== 'morre').length > 2) add('dragao', 3, `${L.length} dragões vivos ao mesmo tempo (máximo 2)`);
      const ids = new Set();
      for (const d of L) {
        const nm = `dragão#${d.id} (${d.name})`; ids.add(d.id);
        if (!fin(d.x) || !fin(d.y) || !fin(d.h) || !fin(d.hp) || !fin(d.lx) || !fin(d.ly)) { add('dragao', 0, `${nm}: posição ou vida inválida`); continue; }
        if (!ST[d.st]) add('dragao', 1, `${nm}: estado desconhecido (${d.st})`);
        if (d.hp > d.maxHp + 0.01) add('dragao', 2, `${nm}: vida ${d.hp} acima do máximo ${d.maxHp}`);
        if (!(d.hoard >= 0) || !fin(d.hoard)) add('dragao', 1, `${nm}: tesouro inválido (${d.hoard})`);
        // (it flies out over the sea and around the towns, but only the one that is leaving goes beyond the edge of the world)
        if (d.st !== 'parte' && (d.x < -18 || d.y < -18 || d.x > N + 18 || d.y > N + 18)) add('dragao', 2, `${nm}: longe do mundo (${d.x.toFixed(1)},${d.y.toFixed(1)}) sem estar partindo`);
        if (d.st === 'dorme' || d.st === 'luta') {
          const i = G.W.idx(d.lx, d.ly);
          if (!G.W.inb(d.lx, d.ly) || s.type[i] < T.SAND || s.type[i] === T.RIVER) add('dragao', 2, `${nm}: dorme num covil que não é terra firme (${d.lx},${d.ly})`);
          if (G.dist(d.x, d.y, d.lx, d.ly) > 0.5) add('dragao', 2, `${nm}: dorme fora do covil`);
          if (d.h - G.W.groundH(d.x, d.y) > 0.5) add('dragao', 2, `${nm}: pousado, mas flutuando ${(d.h - G.W.groundH(d.x, d.y)).toFixed(1)} acima do chão`);
        } else if (d.st !== 'morre' && d.st !== 'parte' && G.W.inb(d.x, d.y) && d.h < G.W.groundH(d.x, d.y) + 1) add('dragao', 2, `${nm}: voando enterrado no chão`);
      }
      for (const v of s.villagers.values()) if (v.task && v.task.type === 'dragao') {
        const d = L.find(q => q.id === v.task.id);
        if (!d) add('dragao', 2, `${v.name}#${v.id} sobe ao covil de um dragão que não existe (${v.task.id})`);
      }
      for (const b of s.dragonBones || []) if (!fin(b.x) || !fin(b.y) || !G.W.inb(b.x, b.y)) add('dragao', 1, `ossos do dragão ${b.name}: fora do mapa`);
      if ((s.dragonBones || []).length > 6) add('dragao', 3, `${s.dragonBones.length} esqueletos de dragão (máximo 6)`);
    }
    // ---- ships
    if (drift0S !== s) { drift0S = s; drift0 = new Map(); } const drifting = new Map();
    for (const sh of s.ships) {
      const nm = `${sh.kind}#${sh.id}`;
      if (!fin(sh.x) || !fin(sh.y)) { add('sea', 0, `${nm}: posição inválida`); continue; }
      if (sh.sunk) add('sea', 1, `${nm}: afundado mas ainda na lista`);
      // (an empty hull adrift is the sea's: it breaks on a coast or sinks within its drift time — a day and a half at most —, its
      // people gone or not; one still adrift after that, or adrift without the mark that moves it, is one nothing moves: two
      // warships of peoples gone stayed adrift from the year 71 to the year 1001 of the long worlds, L-807)
      const adrift = sh.ghost && sh.st === 'deriva';
      if (!adrift && (!G.Fac.get(sh.fac) || !G.Fac.get(sh.fac).alive)) add('sea', 3, `${nm}: povo ${sh.fac} extinto`);
      if (sh.st === 'deriva' && !sh.ghost) add('sea', 3, `${nm}: à deriva sem a marca de casco vazio (nada o move nem o afunda)`);
      if (adrift) { const since = drift0.has(sh.id) ? drift0.get(sh.id) : s.clock; drifting.set(sh.id, since); if (s.clock - since > G.DAY_LEN * 1.6) add('sea', 3, `${nm}: à deriva há ${Math.round(s.clock - since)} s, além de um dia e meio (nada o afunda)`); }
      const crew = sh.crew || []; const dup = crew.length - new Set(crew).size; if (dup) add('sea', 2, `${nm}: ${dup} tripulante(s) repetido(s)`);
      for (const id of crew) { const v = P(id); if (!v && sh.kind !== 'pesca') add('sea', 3, `${nm}: tripulante ${id} morto ainda na lista`); else if (v && v.aboard && v.aboard !== sh.id) add('sea', 2, `${nm}: tripulante ${v.name} está a bordo de outro navio ${v.aboard}`); }
      const i = G.W.idx(sh.x, sh.y); const moving = !{ idle: 1, build: 1, board: 1, dock: 1, prep: 1, unload: 1, embark: 1, wait: 1, land: 1 }[sh.st];
      if (moving && s.type[i] > G.T.SEA && s.type[i] !== G.T.RIVER) add('sea', 2, `${nm}: navegando (${sh.st}) em terra (${s.type[i]})`);
      // (and one at rest as well: a hull the world left on the sand sails on it the next time it is used — the transport the
      // landing sent across an island lay there at anchor, unseen, until a fleet took it 37 acts later: T-344)
      else if (!moving && s.type[i] > G.T.SEA && s.type[i] !== G.T.RIVER) add('sea', 2, `${nm}: parado (${sh.st}) em terra (${s.type[i]})`);
      const aboard = [...s.villagers.values()].filter(v => v.aboard === sh.id).length;
      // (a merchant sails with its crew aboard — the sailors, D-155 —; one of before, with no crew at all, ends its last voyage)
      if (moving && !aboard && !sh.ghost && sh.st !== 'deriva' && sh.kind !== 'pesca' && (sh.kind !== 'mercante' || sh.tr)) add('sea', sh.kind === 'mercante' ? 2 : 3, `${nm}: navegando (${sh.st}) sem ninguém a bordo`);
      if (sh.kind === 'pesca' && moving && !aboard && sh.st !== 'adrift') add('sea', 3, `${nm}: barco de pesca (${sh.st}) sem ninguém a bordo`);
    }
    // who is aboard comes from v.aboard alone; the index of who is on which ship must not miss anyone (someone put aboard without Naval.board)
    if (G.Naval && G.Naval.aboardIndex && !opts.noReach) { const ix = G.Naval.aboardIndex(true); let miss = 0, ex = ''; for (const v of s.villagers.values()) if (v.aboard && !(ix.get(v.aboard) || []).includes(v)) { if (!miss) ex = `${v.name} #${v.id}`; miss++; } if (miss) add('sea', 1, `índice de quem está a bordo desatualizado: ${miss} pessoa(s) (${ex}) embarcaram sem passar por Naval.board`); }
    if (G.Naval && G.Naval.repairs) add('sea', 3, `tripulações reconciliadas ${G.Naval.repairs}× (alguém a bordo fora da lista do navio)`);
    drift0 = drifting;
    // ---- expeditions & fleets
    if (G.Expe) for (const e of G.Expe.list()) {
      if (!G.Expe.live(e)) continue;
      const crew = e.crew.filter(id => P(id)); const sh = (e.ships || []).filter(id => ships.has(id));
      if (!crew.length && !sh.length) add('sea', 2, `expedição ${e.name} (${e.st}): viva sem gente nem navio`);
      if (!G.Fac.get(e.fac) || !G.Fac.get(e.fac).alive) add('sea', 2, `expedição ${e.name}: povo extinto`);
      if (e.t0 !== undefined && s.day - e.t0 > 25) add('sea', 3, `expedição ${e.name}: há ${s.day - e.t0} anos (${e.st})`);
      // (on the quay, the crew can walk to it: L-346)
      if ((e.st === 'prep' || e.st === 'reunir' || e.st === 'embarque') && e.port) for (const v of crew.map(P)) if (v && !v.aboard && !G.W.reaches(v, e.port[0], e.port[1])) add('sea', 3, `expedição ${e.name} (${e.st}): ${v.name} #${v.id}, da tripulação, não chega a pé ao cais`, v.id);
    }
    for (const fl of (s.fleets || [])) {
      if (fl.st === 'fim') continue;
      const sh = (fl.ships || []).filter(id => ships.has(id));
      if (!sh.length) add('sea', 2, `frota ${fl.name} (${fl.st}): viva sem navios`);
      if (!G.Fac.get(fl.fac) || !G.Fac.get(fl.fac).alive) add('sea', 2, `frota ${fl.name}: povo extinto`);
    }
    // ---- stories
    if (s.saga) {
      const keys = new Set();
      for (const st of s.saga.stories) {
        const nm = `história #${st.id} ${st.type} "${st.title}"`;
        if (st.st === 'ativa') {
          if (keys.has(st.key)) add('story', 1, `${nm}: chave duplicada entre ativas`); keys.add(st.key);
          // (a death the stories have not heard yet — they hear the world on their next turn — is not theirs to have settled)
          if (!P(st.protag) && !st.data.waitHeir && !(G.Stories.unheard && G.Stories.unheard(st.protag))) add('story', 1, `${nm}: ativa com protagonista morto/inexistente`);
          for (const k in st.cast) { const id = st.cast[k]; if (typeof id === 'number' && id > 0 && !person(id) && !s.buildings.has(id) && !s.animals.has(id) && !(G.Caves && G.Caves.guest && G.Caves.guest(id)) && !s.settlements.has(id)) add('story', 3, `${nm}: elenco ${k}=${id} não existe em lugar nenhum`); }
          const def = G.Stories.DEF[st.type]; if (def && def.maxDays && s.day - st.born > def.maxDays * 1.2) add('story', 2, `${nm}: ativa há ${s.day - st.born} anos (máx. ${def.maxDays})`);
        } else if (st.st === 'fim' && !st.end) add('story', 1, `${nm}: terminada sem desfecho`);
        let last = -1; for (const c of st.chapters) { if (c.d < last - 0.01) add('story', 2, `${nm}: capítulo fora de ordem (${c.d} < ${last})`); last = c.d; }
        const ch = st.chapters.map(c => c.txt); const dups = ch.length - new Set(ch).size; if (dups) add('story', 3, `${nm}: ${dups} capítulo(s) com texto idêntico`);
        const ends = st.chapters.filter(c => c.end).length; if (ends > 1) add('story', 1, `${nm}: ${ends} capítulos de fim`);
      }
      // (as with an active story: a death the stories have not heard yet is not theirs to have settled — once heard, its seeds go, L-351)
      for (const sd of s.saga.seeds) if (!P(sd.protag) && !(G.Stories.unheard && G.Stories.unheard(sd.protag))) add('story', 3, `semente ${sd.type}: protagonista morto`);
    }
    // ---- the secret orders (secrets.js): a hunt holds while its man is on it, and a man is marked for one witness of his order
    // at a time; one waiting for the order again waits until a time (L-662, D-148: the order marked its man once and never looked
    // again, and the marks piled up on him — three witnesses on one man asleep in the metrópole, four on one in a band in the mega)
    if (s.secrets && Array.isArray(s.secrets.socs)) for (const q of s.secrets.socs) {
      const on = new Map();
      for (const w of q.wit || []) {
        if (!w || w.done) continue;
        if (w.next !== undefined && !fin(w.next)) add('secret', 2, `${q.name}: a testemunha #${w.id} espera a ordem até ${w.next}`);
        if (!w.hunter) continue;
        if (on.has(w.hunter)) add('secret', 3, `${q.name}: #${w.hunter} marcado para duas testemunhas (#${on.get(w.hunter)} e #${w.id}) — uma no limbo (L-662)`); else on.set(w.hunter, w.id);
      }
    }
    // ---- duplicated events: the same chronicle line twice on the same day
    { const seen = new Map(); for (const h of s.history.slice(-300)) { const k = Math.floor(h.d) + '|' + (h.x === undefined ? '' : Math.round(h.x) + ',' + Math.round(h.y)) + '|' + h.txt; seen.set(k, (seen.get(k) || 0) + 1); } for (const [k, n] of seen) if (n > 1) add('chron', 3, `crônica: linha repetida ${n}× no mesmo dia e lugar: ${k.split('|')[2].slice(0, 90)}`); }
    // ---- history
    { let lastN = -1, lastD = -1; for (const h of s.history) { if (h.n !== undefined) { if (h.n <= lastN) add('chron', 2, `crônica: número fora de ordem (${h.n} ≤ ${lastN})`); lastN = h.n; } if (h.d < lastD) add('chron', 2, `crônica: data fora de ordem (${h.d} < ${lastD}): ${h.txt.slice(0, 60)}`); lastD = h.d; } }
    // ---- animals
    let an = 0; for (const a of s.animals.values()) { if (!fin(a.x) || !fin(a.y)) add('fauna', 1, `animal ${a.kind}#${a.id}: posição inválida`); if (!a.dead) an++; if (a.hp !== undefined && !fin(a.hp)) add('fauna', 1, `animal ${a.kind}#${a.id}: hp ${a.hp}`); }
    // the gesture of a beast (D-276): only one the vocabulary knows and the kind makes (the door refuses the others and counts
    // them: G.Animals.gestErr), its clock a number, never past its own time
    if (G.Animals.gestErr && G.Animals.gestErr.length) add('fauna', 2, `gesto recusado pela porta: ${G.Animals.gestErr.slice(0, 3).join('; ')}${G.Animals.gestErr.length > 3 ? ` (+${G.Animals.gestErr.length - 3})` : ''}`);
    if (G.Gestos) { const l = []; for (const a of s.animals.values()) { if (!a.gest || a.dead) continue; if (!G.Gestos.can(a.kind, a.gest) || !fin(a.gestT) || !fin(a.gestD) || a.gestT < 0 || (a.gestD > 0 && a.gestT > a.gestD + 1)) l.push(`${a.kind}#${a.id} ${a.gest} (${a.gestT}/${a.gestD})`); } if (l.length) add('fauna', 2, `${l.length} bicho(s) com um gesto que não vale: ${l.slice(0, 3).join(', ')}`); }
    // a town's beast (a dog, a cat, a hen, a pigeon) lives with the people, never in a pen (L-637)
    // a beast on the ground inside a building one does not stand in (L-631): none but the bird that lives on the roofs (the town's
    // pigeon on its house), those in flight — a dive, a circle, a take-off —, up a tree, and the one in a hold or in the air. The
    // gull's perch is no roof: it sits on the ground or the water where it is, at the height 0 (L-809)
    { const FLY = { fly: 1, dive: 1, fishdive: 1, circle: 1, tree: 1, swing: 1 }; const l = [];
      for (const a of s.animals.values()) { const sp = G.Animals.DEF[a.kind]; if (!sp || a.dead || a.held || a.caught || a.air || sp.cls === 'water' || a.kind === 'pombo' || FLY[a.state] || a.perch || a.nest || (a.z || 0) > 0.25) continue;
        if (!(a.x >= 0 && a.y >= 0 && a.x < N && a.y < N)) continue; const o = s.occ[(a.y | 0) * N + (a.x | 0)]; const b = o && s.buildings.get(o); if (b && b.blocks) l.push(`${a.kind}#${a.id} (${a.state}) em ${b.type}#${b.id}`); }
      if (l.length) add('fauna', 3, `${l.length} bicho(s) no chão dentro de um prédio que bloqueia: ${l.slice(0, 3).join(', ')}`); }
    { const l = []; for (const a of s.animals.values()) { const sp = G.Animals.DEF[a.kind]; if (a.pen && !a.dead && sp && sp.town) l.push(`${a.kind}#${a.id}`); } if (l.length) add('fauna', 3, `${l.length} bicho(s) da cidade num curral: ${l.slice(0, 4).join(', ')}`); }
    // ---- counts shown vs real
    { let real = 0; for (const v of s.villagers.values()) if (!v.captive) real++; let sum = 0; for (const f of G.Fac.all()) sum += G.Fac.pop(f.id); if (Math.abs(sum - real) > 0) add('pop', 2, `soma das populações dos povos (${sum}) ≠ pessoas livres (${real})`); }
    // ---- NaN / Infinity anywhere in the state of the world (aggregated by field path)
    {
      const bad = new Map(); const seen = new WeakSet();
      const walk = (o, path, depth) => {
        if (!o || typeof o !== 'object' || depth > 4 || seen.has(o)) return; seen.add(o);
        if (ArrayBuffer.isView(o)) return;
        if (o instanceof Map) { for (const v of o.values()) walk(v, path + '[]', depth + 1); return; }
        if (Array.isArray(o)) { for (let k = 0; k < Math.min(o.length, 400); k++) { const v = o[k]; if (typeof v === 'number') { if (!isFinite(v)) bad.set(path + '[]', (bad.get(path + '[]') || 0) + 1); } else walk(v, path + '[]', depth + 1); } return; }
        for (const k in o) { const v = o[k]; if (typeof v === 'number') { if (!isFinite(v)) { const kp = path + '.' + k; bad.set(kp, (bad.get(kp) || 0) + 1); } } else if (v && typeof v === 'object' && k !== 'path' && k !== 'bio') walk(v, path + '.' + k, depth + 1); }
      };
      walk(s.villagers, 'villager', 0); walk(s.factions, 'faction', 0); walk(s.settlements, 'settlement', 0); walk(s.buildings, 'building', 0);
      walk(s.animals, 'animal', 0); walk(s.ships, 'ship', 0); walk(s.wz, 'wz', 0); walk(s.exps, 'exp', 0); walk(s.fleets, 'fleet', 0); walk(s.saga, 'saga', 0); walk(s.weather, 'weather', 0);
      if (G.War && G.War.bands) walk(G.War.bands, 'band', 0);
      for (const [k, n] of bad) add('nan', 1, `valor não finito em ${k} (×${n})`);
    }
    // dedupe identical messages
    // (the checks of a new system in the making, from its own qa file loaded after this one — inlined here when it lands)
    for (const fn of QA.more) fn(add, s, opts);
    const seen = new Map(); for (const q of out) { const k = q.sys + q.msg; if (!seen.has(k)) seen.set(k, q); }
    return [...seen.values()].sort((a, b) => a.sev - b.sev);
  };
  QA.more = [];

  // ---------------- the eye of the body (the interiors 2.0, P4: D-730, L-1860) ----------------
  // the eye never ends a frame inside the ground, the water, a building or a wall of the town — L-106 —, indoors as out of doors
  // (in a yard, a room, a storey): only the body asleep in its bed is left out. What is wrong, as the verifier's lines (the rule
  // «vista3d» of QA.check asks it while the body is lived; the Node proofs of the eye ask it each frame — qa/olho-dentro.js)
  // · with the body under a roof the eye keeps to the room's volume (the fourth wall, D-655, D-738): never over its ceiling less the
  //   gap (C3.ceilAt — and so never over the roof of the body's building), never further out of the room's walls than C3.BEYOND
  //   (C3.roomBox; the glide in of a body just come in is allowed, shrinking), never under the floor of the body's storey, never
  //   inside what is drawn of the building — a wall, a ceiling, a roof, a piece — where the cut does not take it away
  //   (C3.cutBoxes); nor stands any of it, uncut, on the line from the eye to the head (but for the body's own half metre:
  //   C3.CUT_NEAR; and not in the «Vista da sala», whose corner looks at the room, not at the head) — the eye's collision and the cut
  //   say the same thing
  QA.eye = function () {
    const C3 = G.Cam3D, v = G.Possess && G.Possess.body(); if (!C3 || !v || !C3.last || v.sleeping) return [];
    const l = C3.last, P = l.pos; const at = () => P.map(n => n.toFixed(1)).join(', '); const out = [];
    if (C3.inside) out.push(`o olho do corpo terminou o quadro dentro do chão, de um prédio ou de um muro (${at()})${v.inside ? ' — com o corpo dentro' : ''}`);
    const o = C3.open ? C3.open() : null; if (!o || !C3.solidAll || !C3.inCut) return out;
    const L = G.Space.TILE, S = G.S; const inLot = (X, Z) => { const x = X / L, y = Z / L; return G.W.inb(x, y) && S.occ[G.W.idx(x, y)] === o.b.id; };
    if (inLot(P[0], P[2]) && P[1] < o.fy + 0.2) out.push(`o olho debaixo do piso do corpo no ${o.b.type}#${o.b.id} (${at()})`);
    else if (inLot(P[0], P[2]) && C3.solidAll(P[0], P[1], P[2]) && !C3.inCut(P[0], P[1], P[2])) out.push(`o olho dentro do que se desenha do ${o.b.type}#${o.b.id} sem o corte (${at()})`);
    if (!o.kept && C3.ceilAt) { const c = C3.ceilAt(P[0], P[2]); if (c !== null && P[1] > c + 0.03) out.push(`o olho acima do teto do ${o.b.type}#${o.b.id}: ${(P[1] - c).toFixed(2)} m sobre o mais alto que ele pode (${at()})`); }
    if (!o.kept && C3.roomBox) { const r = C3.roomBox(); const d = r ? r.out(P[0], P[2]) : 0; if (r && d > C3.BEYOND + r.allow + 0.03) out.push(`o olho a ${d.toFixed(2)} m fora da sala do corpo no ${o.b.type}#${o.b.id} (${at()})`); }
    if (l.piv && l.body && !(C3.vistaK && C3.vistaK() > 0.5)) { const H = l.piv, B = l.body; const d = Math.hypot(H[0] - P[0], H[1] - P[1], H[2] - P[2]); const near = (C3.CUT_NEAR || 0.45) + 0.05;
      for (let s = 0.1; s < d; s += 0.1) { const X = P[0] + (H[0] - P[0]) * s / d, Y = P[1] + (H[1] - P[1]) * s / d, Z = P[2] + (H[2] - P[2]) * s / d;
        if (Math.hypot(X - B[0], Z - B[2]) < near) break; // (the body's own half metre, round it: the cut keeps out of it)
        if (inLot(X, Z) && C3.solidAll(X, Y, Z) && !C3.inCut(X, Y, Z)) { out.push(`entre o olho e o corpo, o ${o.b.type}#${o.b.id} sem o corte a ${s.toFixed(1)} m do olho (${[X, Y, Z].map(n => n.toFixed(1)).join(', ')})`); break; } } }
    return out;
  };

  // ---------------- canonical state (for save/load comparison) ----------------
  // (the canonical state of a new system in the making: [name, fn] — inlined into canon when it lands)
  QA.canonMore = [];
  // ==== as invariantes dos sistemas novos (geradas por qa/junta-inv.js; não edite aqui: edite o arquivo e rode o junta) ====
  // ---- qa/atividades-inv.js ----
// atividades-inv: the checker's rules for the activities (C1) — the holders, the operations, the ledger, the businesses.
// Loaded after qa/qa.js (QA.more / QA.canonMore); the leader moves it into QA.check when the activities reach integracao.
// It reads the world's fields directly (the same ones G.Depot reads): a fault in the activities' own code is not hidden
// by the code it checks.
(function () {
  if (!window.QA || !QA.more) return;
  const fin = x => typeof x === 'number' && isFinite(x);
  const EPS = 1e-4;
  QA.more.push(function (add, s) {
    if (!G.Act || !G.Depot) return;
    const ops = s.acts || [];
    const LIVE = { plan: 1, rsv: 1, on: 1, wait: 1 }; const ST = { plan: 1, rsv: 1, on: 1, wait: 1, ok: 1, int: 1, cancel: 1, fail: 1 };
    const byId = new Map(); for (const op of ops) byId.set(op.id, op);
    // ---- no holder with a negative or non-number amount
    const neg = (where, k, n) => { if (!fin(n)) add('act', 1, `${where}: ${k} = ${n}`); else if (n < -EPS) add('act', 1, `${where}: ${k} negativo (${n})`); };
    for (const f of s.factions.values()) for (const k in f.stock) neg(`estoque de ${f.name}`, k, f.stock[k]);
    for (const b of s.buildings.values()) {
      if (b.inv) for (const k in b.inv) neg(`${b.type}#${b.id}`, k, b.inv[k]);
      if (b.pantry !== undefined) neg(`${b.type}#${b.id}`, 'despensa', b.pantry);
      if (b.crates) { for (const c of b.crates) { if (!c || !Number.isInteger(c.id)) { add('act', 2, `${b.type}#${b.id}: caixa sem nome no cais`); break; } if (c.op && !(byId.has(c.op) && LIVE[byId.get(c.op).st])) add('act', 2, `${b.type}#${b.id}: caixa ${c.id} de uma operação que acabou (${c.op})`); } }
    }
    for (const v of s.villagers.values()) if (v.carry) { if (!fin(v.carry.n)) add('act', 1, `${v.name} #${v.id}: carga ${v.carry.n}`); else if (v.carry.n < -EPS) add('act', 1, `${v.name} #${v.id}: carga negativa`); }
    for (const x of s.loose || []) if (!fin(x.n) || x.n <= 0 || !fin(x.x) || !fin(x.y)) add('act', 1, `coisa no chão #${x.id} inválida`);
    // ---- the operations
    const ids = new Set();
    for (const op of ops) {
      const nm = `operação ${op.def}#${op.id}`;
      if (ids.has(op.id)) add('act', 1, `${nm}: id repetido`); ids.add(op.id);
      if (!ST[op.st]) add('act', 1, `${nm}: estado inválido ${op.st}`);
      if (!LIVE[op.st]) continue;
      if (!G.Act.DEFS[op.def]) add('act', 1, `${nm}: definição desconhecida`);
      for (const k of ['goods', 'done', 'lost', 'moved']) for (const g in op[k] || {}) if (!fin(op[k][g]) || op[k][g] < -EPS) add('act', 1, `${nm}: ${k}.${g} = ${op[k][g]}`);
      // a key applied twice (the same step twice)
      const seen = new Set(); for (const e of op.keys || []) { if (seen.has(e[0])) { add('act', 1, `${nm}: o passo ${e[0]} aplicado duas vezes`); break; } seen.add(e[0]); }
      // the people: alive, free, not at sea, not in a cell (unless the god's body: it keeps its role)
      for (const id in op.roles || {}) {
        const v = s.villagers.get(+id);
        if (!v) { add('act', 2, `${nm}: participante #${id} não existe (morto?) e continua com papel`); continue; }
        if (!op.roles[id].body && (v.captive || v.jail)) add('act', 2, `${nm}: ${v.name} #${v.id} ${v.captive ? 'cativo' : 'preso'} com papel`);
      }
      // its place
      if (op.at && !s.buildings.has(op.at)) add('act', 2, `${nm}: o lugar ${op.at} não existe e a operação segue`);
      // conservation, good by good: what left the source = what arrived + what was lost with a cause + what is in hands or on the ground, marked with it
      if (G.Act.DEFS[op.def] && G.Act.DEFS[op.def].conserve) {
        const inHands = {}; for (const v of s.villagers.values()) if (v.carry && v.carry.op === op.id && fin(v.carry.n)) inHands[v.carry.k] = (inHands[v.carry.k] || 0) + v.carry.n;
        for (const x of s.loose || []) if (x.op === op.id) inHands[x.k] = (inHands[x.k] || 0) + x.n;
        for (const b of s.buildings.values()) if (b.crates) for (const c of b.crates) if (c.op === op.id && fin(c.n)) inHands[c.k] = (inHands[c.k] || 0) + c.n;
        const taken = op.taken || {};
        for (const k of new Set(Object.keys(taken).concat(Object.keys(op.done || {}), Object.keys(inHands)))) {
          const a = taken[k] || 0, b = (op.done || {})[k] || 0, c = (op.lost || {})[k] || 0, d = inHands[k] || 0, back = (op.back || {})[k] || 0;
          if (Math.abs(a - (b + c + d + back)) > 0.01) add('act', 1, `${nm}: ${k} não fecha — saiu ${a}, chegou ${b}, perdido ${c}, sob a guarda dela (mãos, chão, cais) ${d}, devolvido ${back}`);
        }
      }
      // reservations within what the holder has
      for (const r of op.rsv || []) if (!Array.isArray(r) || typeof r[0] !== 'string' || !fin(r[2]) || r[2] < 0) add('act', 1, `${nm}: reserva inválida`);
    }
    // the reservations of all the operations together never more than what is there
    const R = new Map(); for (const op of ops) if (LIVE[op.st]) for (const r of op.rsv || []) { const key = r[0] + '|' + r[1]; R.set(key, (R.get(key) || 0) + r[2]); }
    for (const [key, n] of R) { const [ref, k] = key.split('|'); const has = G.Depot.get(ref, k); if (n > has + 0.01) add('act', 2, `reservas de ${k} em ${ref}: ${n} para ${has}`); }
    // a load marked with an operation that is gone (two seconds after its end: the hands let go at the next step)
    for (const v of s.villagers.values()) if (v.carry && v.carry.op) { const op = byId.get(v.carry.op); if (!op) add('act', 2, `${v.name} #${v.id}: carrega ${v.carry.k} de uma operação que não existe (${v.carry.op})`); }
    // ---- the ledger
    const L = s.ledger || []; for (let i = 1; i < L.length; i++) if (!(L[i][0] > L[i - 1][0])) { add('act', 2, `livro-razão fora de ordem em ${L[i][0]}`); break; }
    for (const e of L.slice(-200)) if (!fin(e[6]) || e[6] <= 0) { add('act', 2, `livro-razão: lançamento ${e[0]} com quantidade ${e[6]}`); break; }
    // ---- writes from outside the world's step (a frame, a panel): the activities never do that
    if (G.Act.outside) add('act', 1, `${G.Act.outside} operação(ões) criada(s) fora do passo do mundo`);
    // ---- the businesses
    if (G.Biz && G.Biz.audit) G.Biz.audit(add, s);
    // ---- the houses' coins, and their shopping: one of a house out for it at a time
    const out = new Map();
    for (const b of s.buildings.values()) if (b.coin !== undefined) neg(`${b.type}#${b.id}`, 'moedas', b.coin);
    for (const v of s.villagers.values()) if (v.task && v.task.casa) { out.set(v.task.casa, (out.get(v.task.casa) || 0) + 1); if (v.home !== v.task.casa) add('act', 4, `${v.name} #${v.id} faz compras para uma casa que não é mais a sua (${v.task.casa}): mudou no caminho`); }
    for (const [h, n] of out) if (n > 1) add('act', 3, `casa #${h}: ${n} pessoas fazendo as compras dela ao mesmo tempo`);
    // ---- a marked load (an operation's crate, a purchase on its way home, goods for a stall) never leaves the hands
    // without a line in the ledger: what was in them at the last look = what is in them now + what the ledger moved out
    // (the guard's rule 20, read in the world instead of in the code)
    const now = new Map();
    for (const v of s.villagers.values()) { const c = v.carry; if (c && fin(c.n) && c.n > EPS && (c.op || c.to || c.cid)) now.set(v.id, { k: c.k, n: c.n, name: v.name }); }
    if (marked && markedS === s) for (const [id, p] of marked) {
      const c = now.get(id); const left = c && c.k === p.k ? c.n : (() => { const v = s.villagers.get(id); return v && v.carry && v.carry.k === p.k && fin(v.carry.n) ? v.carry.n : 0; })();
      const went = (movedOut.get(id + '|' + p.k) || 0);
      if (p.n - left - went > 0.01) { const v = s.villagers.get(id); add('act', 1, `${p.name} #${id}: ${Math.round((p.n - left - went) * 100) / 100} de ${p.k} de uma carga marcada sumiram sem lançamento no livro (${v ? `agora ${v.task ? v.task.type : 'sem tarefa'}, nas mãos ${v.carry ? v.carry.n + ' de ' + v.carry.k : 'nada'}` : 'a pessoa saiu do mundo'})`); }
    }
    marked = now; markedS = s; movedOut.clear();
    // ---- L-186: the hands are never filled over what they hold — a gathering (berries, fruit, honey, the flats' shellfish)
    // starts with the hands free or holding the same plain good —; and by day a child's load goes to its place before
    // play (the night's sleep cut the errand that took it there): a free child awake with a load, in no errand that carries
    // it and with a store in reach, for more than 30 s of the day; and so a plain load of the one minding the little ones at
    // home by day, who has no working day to take it there either (L-471) — the minder as G.Lar.minder has it (the old of a
    // house with little ones of three to six, well, and none other of the house minding them), read from the world and not
    // from the house's count of the step, which only the step keeps
    const r2 = x => Math.round(x * 100) / 100; const day = s === G.S && G.isNight ? !G.isNight() : false; const kidNow = new Map();
    const minding = v => {
      const h = v.age >= 55 && !(v.sick > 0) && v.hp >= 50 && v.home > 0 ? s.buildings.get(v.home) : null; if (!h || !G.Village.livable(h)) return false;
      let little = false;
      for (const o of s.villagers.values()) {
        if (o.home !== h.id || o.captive) continue;
        if (o.age >= 3 && o.age < 7 && !o.aboard && !o.held && !o.ug && !o.air) little = true;
        if (o !== v && o.task && o.task.type === 'lar' && o.task.what === 'cuidar' && o.task.st === 2) return false;
      }
      return little;
    };
    for (const v of s.villagers.values()) {
      const c = v.carry; const t = v.task; if (!c || !fin(c.n) || c.n <= EPS) continue;
      if (t && (t.type === 'gather' || t.type === 'mariscar' || t.type === 'pick' || t.type === 'honey')) {
        const tr = t.type === 'pick' && s.trees.get(t.id); const K = tr && G.Flora && G.Flora.KIND[tr.kind];
        const want = t.type === 'honey' ? 'mel' : (K && K.good) || 'food';
        if (c.k !== want || c.op || c.to || c.cid) add('act', 3, `${v.name} #${v.id}: ${t.type} com ${r2(c.n)} de ${c.k} nas mãos — a colheita escreveria por cima do que elas levam (L-186)`);
      }
      const kid = v.age >= 2 && v.age < 16;
      if (!day || c.k === 'water' || v.captive || v.jail || v.aboard || v.ug || v.held || v.air || v.sleeping || (s.avatar && s.avatar.id === v.id)) continue;
      if ((t && (t.pri >= 1 || t.type === 'deliver' || t.type === 'carga')) || v._noStore > s.clock) continue;
      // (and of one in the first hours of grief at home by day, L-728: the day at home has no errand that takes it there)
      const mourning = !kid && !!t && t.type === 'lar' && t.what === 'luto';
      if (!kid && !(G.Vg.plainLoad(v) && (mourning || minding(v)))) continue;
      const p = kidMarkS === s && kidMark.get(v.id); const since = p && p.k === c.k ? p.since : s.clock; kidNow.set(v.id, { k: c.k, since });
      if (s.clock - since > 30) add('act', 3, `${v.name} #${v.id}, ${Math.floor(v.age)} anos: ${r2(c.n)} de ${c.k} nas mãos há ${Math.round(s.clock - since)} s, de dia, ${t ? 'em ' + t.type : 'sem afazer'} — a carga não foi ao seu lugar (${kid ? 'L-186' : mourning ? 'L-728: quem está de luto em casa' : 'L-471: quem cuida dos pequenos em casa'})`);
    }
    kidMark = kidNow; kidMarkS = s;
    // ---- L-300: the water in the hands lives inside its errand (the house's jar, the bucket for a fire; a scene only lends
    // the person for a moment): out of it for more than 5 s of the world, it was left in the hands — the next work begins
    // over it (the body the player lives is the player's hands)
    const waterNow = new Map();
    for (const v of s.villagers.values()) {
      const c = v.carry; const t = v.task; if (!c || c.k !== 'water' || !fin(c.n) || c.n <= EPS || (s.avatar && s.avatar.id === v.id)) continue;
      if (t && (t.type === 'water' || t.type === 'fire' || t.type === 'scene')) continue;
      const since = waterMarkS === s && waterMark.has(v.id) ? waterMark.get(v.id) : s.clock; waterNow.set(v.id, since);
      if (s.clock - since > 5) add('act', 3, `${v.name} #${v.id}: ${r2(c.n)} de água nas mãos há ${Math.round(s.clock - since)} s, ${t ? 'em ' + t.type : 'sem afazer'} — fora do recado da água e do fogo (L-300)`);
    }
    waterMark = waterNow; waterMarkS = s;
    // ---- L-200: the two under a heavy crate walk a crate's length apart (G.Porto.PAIR_GAP: the steps of the one who
    // leads draw the helper after him); twice that apart, the crate between them reaches no pair of hands
    const gap = G.Porto && G.Porto.PAIR_GAP;
    if (gap) for (const v of s.villagers.values()) {
      const h = v.carry && v.carry.pair && s.villagers.get(v.carry.pair); const t = h && h.task;
      if (!t || t.type !== 'ajudar' || t.st !== 2 || t.lead !== v.id) continue;
      const d = Math.hypot(h.x - v.x, h.y - v.y); if (d > gap * 2) add('act', 3, `${v.name} #${v.id} e ${h.name} #${h.id} sob uma caixa pesada a ${r2(d)} casa um do outro, e a dupla anda a ${gap} (L-200)`);
    }
    // ---- a family's purchase never ends in a people's store (D-059): what was paid goes home — on the floor, where the
    // furniture is full —, so the line of a purchase put away ('compra-em-casa') always goes into a house
    for (const e of toStore.splice(0)) { const v = s.villagers.get(+String(e[3]).slice(2)); add('act', 2, `a compra de ${v ? v.name + ' #' + v.id : e[3]} (${e[6]} de ${e[5]}) acabou no estoque do povo ${e[4]}, não em casa (livro ${e[0]})`); }
    // ---- the houses (act-casa.js): an owner is a living person (or the people: 0); a house ordered by a family names it,
    // and once built the family has moved in (the order is cleared); a let house has an owner, and what is owed is a number
    if (G.Casa) for (const b of s.buildings.values()) {
      if (b.dono && !s.villagers.has(b.dono)) add('act', 3, `${b.type}#${b.id}: o dono #${b.dono} não existe mais (a herança não passou)`);
      if (b.encomenda) {
        if (!Array.isArray(b.encomenda.fam) || !fin(b.encomenda.paid)) add('act', 2, `${b.type}#${b.id}: encomenda sem família ou sem preço`);
        else if (b.built) add('act', 3, `${b.type}#${b.id}: pronta e a família da encomenda não mudou`);
      }
      if (b.aluga) {
        if (!b.dono) add('act', 3, `${b.type}#${b.id}: alugada e sem dono`);
        if (!fin(b.aluga.deve) || b.aluga.deve < -EPS || !fin(b.aluga.pago)) add('act', 1, `${b.type}#${b.id}: aluguel ${JSON.stringify(b.aluga)}`);
      }
      if (b.poupa && (!fin(b.poupa.alvo) || !(b.poupa.alvo > 0))) add('act', 2, `${b.type}#${b.id}: poupança sem alvo (${JSON.stringify(b.poupa)})`);
      // (a family that let the new house go, for now, does not save for it those days — D-061)
      if (b.poupa && G.Casa.gaveUp) { const sv = s.villagers.get(b.poupa.by); if (sv && G.Casa.gaveUp(sv)) add('act', 3, `${b.type}#${b.id}: a família de ${sv.name} #${sv.id} deixou a casa nova para depois e continua juntando para ela`); }
    }
    // ---- the fishing grounds (act-pesca.js): what a ground holds is a number, never below nothing, never fished in the
    // future, and only where there is water
    if (G.Pesca && s.pesca) for (const id in s.pesca) {
      const g = s.pesca[id];
      if (!Array.isArray(g) || !fin(g[0]) || !fin(g[1]) || g[0] < -EPS) { add('act', 1, `pesqueiro ${id}: ${JSON.stringify(g)}`); continue; }
      if (g[1] > s.clock + 1) add('act', 2, `pesqueiro ${id}: pescado no futuro (${g[1]} > ${Math.round(s.clock)})`);
      if (!(G.Pesca.cap(+id) > 0)) add('act', 3, `pesqueiro ${id}: pescado numa quadra sem água`);
    }
    // ---- hunger with food (L-164, L-165): a town whose people die of hunger with food in their people's stock and no store
    // anywhere to eat it from; someone dying of hunger with food in reach — the people's store, the house's pantry, plain
    // food in the hands —, free (not a captive, in a cell, condemned, at sea, in a cave), not on the way to eat nor running
    // from a danger nor in a fight (a beast, a brawl, a battle), in a calm town (no fight at it nor an army coming —
    // G.War.threat —, no fire burning in it). Held by an errand of any weight, it is still a death with food in reach;
    // with no errand at all, only if the last choice gave none (v.think set by a decision that found nothing) — one whose
    // errand just ended chooses the next at the coming step. (Dying: hunger at the top and under 40 of life.)
    {
      // (the body the player lives is not the world's to feed: it eats when the player says — the world does not even wake it,
      // L-171 —, and starving in it is the player's choice, not a fault of the world: L-177)
      const body = s.avatar ? s.avatar.id : 0;
      const dying = v => v.hunger >= 99.9 && v.hp < 40 && v.age >= 2 && v.id !== body;
      const dyingIn = new Map();
      for (const v of s.villagers.values()) if (dying(v) && !v.captive && !v.aboard && !v.ug) dyingIn.set(v.set, (dyingIn.get(v.set) || 0) + 1);
      for (const [sid, n] of dyingIn) {
        const set = s.settlements.get(sid); const f = set && s.factions.get(set.fac);
        // (a town lighting its fire again — every store of it taken by a disaster since yesterday — eats once the fire burns: Hedeby,
        // in the chaos of seed 13, lost its fire to a volcano, its people to a plague and its berries to a winter in one day, and
        // lit the fire again before the next; a day with no fire rising is still a town that will not eat, T-225)
        const rising = () => { for (const b of s.buildings.values()) if (b.set === sid && b.type === 'campfire' && !b.built && s.day - (b.born || 0) <= 1) return true; return false; };
        // (and a town with no fire at all whose search for one has not failed today has its planner's turn — every 3,5 s — to
        // light another: the lava of the chaos of seed 13 of the generation 21 took Hedeby's fire, its last store, 3 s before the
        // look, and the planner founded a new one 0,3 s after it. The town that will not eat is the one whose search for a fire
        // failed today — V.findSite's mark, 'campfire!' with no store standing —, T-1076)
        const turn = () => { for (const b of s.buildings.values()) if (b.set === sid && b.type === 'campfire') return false; return !(set._noSite && set._noSite['campfire!'] === s.day); };
        if (f && f.stock.food >= 1 && !G.Village.nearestDropoff(set.cx, set.cy, sid) && !rising() && !turn()) add('fome', 1, `${set.name}: ${n} morrendo de fome com ${Math.floor(f.stock.food)} de comida no estoque de ${f.name} e nenhum armazém onde comer`);
      }
      for (const v of s.villagers.values()) {
        if (!dying(v) || v.captive || v.jail || v.aboard || v.ug || v.held || v.air) continue;
        // (the one at the fire is not let off: the starving leave its line to eat, between two buckets — L-725; a town with the
        // alarm of fire ringing is let off for the others, who flee it or are kept from the store by it)
        const t = v.task; const atFire = !!t && t.type === 'fire';
        if (t && (t.type === 'eat' || t.type === 'forage' || t.type === 'flee' || t.type === 'condemned' || t.type === 'escorted' || t.type === 'fight' || t.type === 'combat')) continue;
        // (between two errands, and right after a load — which leaves no task and spreads the choice over [0, 1), save.js —: the
        // choice comes at the next step. One that found nothing leaves 1.4 to 3.0, villagers.js; 0.5 took a freshly loaded child for
        // one that found nothing, and the escala's e5b saw Kamose of Tebas starving with the store in reach — T-495)
        if (!t && !(v.think > 1)) continue;
        const set = s.settlements.get(v.set); if (!set || G.War.threat(v.set) || (!atFire && G.Vg.alarms && (G.Vg.alarms.get(v.set) || []).length)) continue;
        const where = [];
        // (a shift given in place of a meal there was not — the store empty, villagers.js start —: the store in reach again is the
        // next look's, which leaves the shift for it (qa/fome.js h18). Each look that found no meal stamps the shift (noMealT), and
        // the next comes in 1.4 to 3 s, at the step after: the store is left out for 3.5 s from the last look, no longer — a
        // choice that stops looking is caught as before. The pantry and the hands are always looked at — L-649)
        const st = G.Fac.stockV(v); const d = st && st.food >= 1 && !(t && t.noMeal && s.clock - (t.noMealT || -1e9) < 3.5) ? G.Village.nearestDropoff(v.x, v.y, v.set) : null;
        if (d) { const ft = G.Village.frontTile(d); if (G.W.reaches(v, ft[0], ft[1])) where.push(`o armazém (${Math.floor(st.food)} no estoque)`); }
        const h = v.home && s.buildings.get(v.home);
        if (h && h.built && (h.pantry || 0) >= 1) { const ft = G.Village.frontTile(h); if (G.W.reaches(v, ft[0], ft[1])) where.push(`a despensa da casa (${Math.floor(h.pantry)})`); }
        const c = v.carry; if (c && c.k === 'food' && c.n >= 1 && !c.op && !c.to && !c.cid) where.push(`${Math.floor(c.n)} nas mãos`);
        if (where.length) add('fome', 2, `${v.name} #${v.id} (${set.name}) morre de fome com comida ao alcance: ${where.join(', ')}; ${t ? 'tarefa ' + t.type : 'sem tarefa'}, vida ${Math.round(v.hp)}`, v.id);
      }
    }
    // ---- coins are not born in the house, the purse or the hands of someone of a people without coin (L-305): a line of the
    // ledger, since the last look, that brought coins into one of them from outside what was already a person's or a house's
    // own — made by the world, out of a treasury, a shelf, the ground, a hold. An inheritance, a move between houses, a theft,
    // someone who changed people bring no coin that was not already someone's, and are not counted
    for (const [e, fid] of coinIn.splice(0)) { const f = s.factions.get(fid); add('moeda', 2, `${e[6]} moedas nasceram em ${e[4]} (${e[8] || 'sem causa'}, de ${e[3]}), e ${f ? f.name : 'o povo #' + fid} não conhece a moeda`); }
    // ---- the lines (life.js): a line's places are where people can stand in a line — on the ground of its front place (its
    // region of the map), dry, not before another building's door nor on a merchant at his counter, a step from the one
    // before —, no more of them than it asks; read from the world's fields (the ground, the doors), on a line whose ground
    // has not changed since its places were drawn (a line draws them again at its next step, life.js)
    if (G.Life && G.Life.queues && G.Vg && G.Vg.door) {
      const T = G.T; const wet = i => (s.type[i] <= T.SEA || s.type[i] === T.RIVER) && !s.road[i] && !(s.dry && s.dry[i]);
      for (const q of G.Life.queues()) {
        if (!q.fresh || !q.slots || !q.slots.length) continue;
        const nm = `a fila ${q.key}`; const [x0, y0] = q.slots[0];
        if (q.slots.length > q.places) add('fila', 2, `${nm}: ${q.slots.length} lugares, mais que os ${q.places} dela`);
        const near = []; for (const b of s.buildings.values()) if (b.id !== q.own && b.blocks && b.type !== 'ruin' && Math.abs(b.x + b.w / 2 - x0) < q.places + 4 && Math.abs(b.y + b.h / 2 - y0) < q.places + 4) { const d = G.Vg.door(b); if (d) near.push([b, d]); }
        for (let k = 1; k < q.slots.length; k++) {
          const [x, y] = q.slots[k]; const [px, py] = q.slots[k - 1]; const where = `${nm}, lugar ${k + 1} (${Math.round(x * 10) / 10}, ${Math.round(y * 10) / 10})`;
          if (!G.W.walkableXY(x, y)) { add('fila', 3, `${where}: onde não se pisa`); break; }
          if (wet(G.W.idx(x, y))) { add('fila', 3, `${where}: na água`); break; }
          if (!G.W.canWalk(x0, y0, x, y, false)) { add('fila', 3, `${where}: fora do chão do balcão (outra região)`); break; }
          const dr = near.find(([, d]) => Math.hypot(d[0] - x, d[1] - y) < 0.8 - 0.08); if (dr) { add('fila', 3, `${where}: diante da porta de ${dr[0].type}#${dr[0].id}`); break; }
          if (q.avoid.some(p => Math.hypot(p[0] - x, p[1] - y) < (p[2] || 0.5) - 0.08)) { add('fila', 3, `${where}: em cima de um vendedor`); break; }
          if (Math.hypot(x - px, y - py) > 0.6 + 0.15) { add('fila', 3, `${where}: longe do lugar de antes (${Math.round(Math.hypot(x - px, y - py) * 100) / 100})`); break; }
        }
      }
    }
  });
  // (the ledger's lines out of hands since the last look, and the purchases that ended in a people's store, for the rules
  // above; a new world, or a save loaded, starts over)
  let marked = null, markedS = null; const movedOut = new Map(); const toStore = []; let kidMark = new Map(), kidMarkS = null, waterMark = new Map(), waterMarkS = null;
  // (coins that came into a house, a purse or the hands of someone of a people without coin from outside what was already a
  // person's or a house's own — made by the world, out of a treasury, a shelf, the ground, a hold: L-305's rule, below. The
  // people is the one the receiver is of at that moment)
  const coinIn = []; const PRIV = { h: 1, p: 1, v: 1 };
  const priv = r => typeof r === 'string' && PRIV[r[0]] === 1 && r[1] === ':';
  const facOfRef = r => { const id = +r.slice(2); if (r[0] === 'h') { const b = G.S.buildings.get(id); return b ? G.Village.facOfSet(b.set) : 0; } const v = G.S.villagers.get(id); return v ? G.Fac.idOfV(v) : 0; };
  if (G.Depot) G.Depot.onMove.push(e => {
    if (typeof e[3] === 'string' && e[3][0] === 'v' && e[3][1] === ':') { const key = e[3].slice(2) + '|' + e[5]; movedOut.set(key, (movedOut.get(key) || 0) + e[6]); }
    if (e[8] === 'compra-em-casa' && typeof e[4] === 'string' && e[4][0] === 'f') { toStore.push(e); if (toStore.length > 50) toStore.shift(); }
    if (e[5] === 'moedas' && priv(e[4]) && !priv(e[3]) && G.Eco) { const fid = facOfRef(e[4]); if (fid && !G.Eco.coinage(fid)) { coinIn.push([e, fid]); if (coinIn.length > 20) coinIn.shift(); } }
  });
  if (G.worldHooks) G.worldHooks.push(() => { marked = null; markedS = null; movedOut.clear(); toStore.length = 0; kidMark = new Map(); kidMarkS = null; waterMark = new Map(); waterMarkS = null; coinIn.length = 0; });
  QA.canonMore.push(['acts', () => (G.Act ? G.Act.canon() : null)]);
  QA.canonMore.push(['pesca', () => (G.S && G.S.pesca ? Object.keys(G.S.pesca).sort((a, b) => a - b).map(id => [+id, G.S.pesca[id][0], G.S.pesca[id][1]]) : null)]);
  QA.canonMore.push(['casas', () => (G.S ? [...G.S.buildings.values()].filter(b => b.dono || b.encomenda || b.aluga || b.poupa).sort((a, b) => a.id - b.id).map(b => [b.id, b.dono || 0, b.encomenda ? b.encomenda.fam.join('.') + ':' + (b.encomenda.paid || 0) : '', b.aluga ? b.aluga.pago + ':' + b.aluga.deve : '', b.poupa ? b.poupa.by + ':' + b.poupa.alvo : '']) : null)]);
})();
  // ---- qa/interiores-inv.js ----
// interiores-inv: as regras do verificador para os interiores (C2) — o registro de cada prédio (b.ip) e a planta que sai
// dele. Carregado depois do qa/qa.js (QA.more / QA.canonMore); o líder o leva para o QA.check quando os interiores chegam
// ao integracao. Lê os campos do mundo direto; a planta, pelas portas do G.Interiors (fazer uma planta não muda o mundo).
(function () {
  if (!window.QA || !QA.more) return;
  const SIDES = { N: 1, E: 1, S: 1, W: 1 };
  let turn = 0; // (which few plans this round builds: a different few each time, so a long life sees them all)
  let placeTurn = 0; // (and which few buildings with people inside have their places looked at)
  let heard = new Map(), heardS = null; // (the step's words on the way in already asked again here — once each, in this world)
  let pocketAt = new Map(), pocketS = null; // (the day each door was first seen before a pocket, in this world: L-216)
  let tavTurn = 0; // (which tavern's plan this round measures)
  QA.more.push(function (add, s) {
    const In = G.Interiors; if (!In) return;
    const withIp = [];
    for (const b of s.buildings.values()) {
      const T = In.TYPES[b.type]; const nm = `${b.type}#${b.id}`;
      // ---- every building of a type with a plan has its record (a ruin keeps the one it had)
      if (T && !b.ip) { add('int', 2, `${nm}: prédio com planta sem registro (b.ip)`); continue; }
      if (!b.ip) continue;
      const r = b.ip; withIp.push(b);
      // ---- the record is whole: its family is one its type has, its side a side, its counters numbers
      if (r.v !== 4 || !In.TYPES[r.t] || !In.FAMS[r.f] || !SIDES[r.s] || !Number.isInteger(r.r) || r.r < 0 || !Array.isArray(r.h) || !Array.isArray(r.fx) || !r.dr || typeof r.dr !== 'object') { add('int', 1, `${nm}: registro danificado (${JSON.stringify(r).slice(0, 120)})`); continue; }
      if (!In.TYPES[r.t].fams.includes(r.f)) add('int', 1, `${nm}: a família ${r.f} não é de ${r.t}`);
      // ---- a building standing and finished is of the type its record says (a rebuilding is a renovation of the record)
      if (b.built && b.type !== 'ruin' && T && r.t !== b.type) add('int', 2, `${nm}: o registro diz ${r.t}`);
      // ---- a house given up was empty for In.LEFT days at least, and nobody lived in it at the last turn of the day
      if (r.ab && (!(r.vz > 0) || r.ab - r.vz < In.LEFT || r.nm)) add('int', 3, `${nm}: abandonada no dia ${r.ab} sem ter ficado vazia ${In.LEFT} dias (vazia desde ${r.vz}, ${r.nm} moradores)`);
    }
    // ---- a prisoner in his jail is on the straw of one of its cells, behind the grating (where the drawing puts him: the
    // jail's plan has its cells, each with its bed — an invalid plan is said below)
    for (const v of s.villagers.values()) {
      if (!v.jail || v.inside !== v.jail) continue; const b = s.buildings.get(v.jail); const T = b && In.TYPES[b.type];
      if (!b || !b.ip || !T || !T.cells) continue; const cs = In.cells(b); if (!cs.length) continue;
      const at = In.placeOf(v); if (!at || !cs.some(c => c.bed === at.item)) add('int', 3, `pessoa #${v.id}: presa na cadeia #${b.id} fora das celas`);
    }
    // ---- the places of who is inside (D-085): one person a point — never two at one place of a piece, nor two closer than
    // 0.3 m but on one piece made for several (the double bed's two) —, every place a place of its piece; a few buildings with
    // people in them each round, a different few each time
    if (In.places) {
      const occ = []; const seenB = new Set();
      for (const v of s.villagers.values()) { if (!(v.inside > 0) || seenB.has(v.inside)) continue; seenB.add(v.inside); const b = s.buildings.get(v.inside); if (b && b.ip && In.TYPES[b.ip.t]) occ.push(b); }
      occ.sort((a, c) => a.id - c.id);
      for (let k = 0; k < Math.min(3, occ.length); k++) {
        const b = occ[(placeTurn++ * 7919) % occ.length]; const pts = [...In.places(b).by.entries()]; let clash = null;
        for (let i = 0; i < pts.length && !clash; i++) for (let j = i + 1; j < pts.length; j++) { const [ia, a] = pts[i], [ib, c] = pts[j]; if (a.lv !== c.lv) continue; if ((a.it && c.it && a.item === c.item && a.q === c.q) || (Math.hypot(a.x - c.x, a.z - c.z) < 0.3 && !(a.it && c.it && a.item === c.item))) { clash = `#${ia} e #${ib}`; break; } }
        if (clash) add('int', 2, `${b.type}#${b.id}: ${clash} no mesmo lugar`);
        for (const [id, pl] of pts) if (pl.it && (!pl.it.spots[pl.q] || pl.it.spots[pl.q].use !== pl.use)) { add('int', 3, `${b.type}#${b.id}: #${id} num ponto que não é da peça (${pl.item}:${pl.q} ${pl.use})`); break; }
      }
    }
    // ---- the place the body's hands took (S.avatar.use — the verb 'lugar', phase C): of the building the world has the body
    // in, of the plan it was taken in, a place of a piece of it — and the body at it, within a stride (the moment's ease of
    // sitting down and getting up)
    { const A = s.avatar, u = A && A.use;
      if (u && In.placeFor && In.keyOf) {
        const v = s.villagers.get(A.id), b = s.buildings.get(u.b);
        if (!v || !b || v.inside !== u.b || In.keyOf(b) !== u.key) add('int', 2, `o corpo #${A.id} segura um lugar de #${u.b} sem estar nele, ou com outra planta`);
        else { const pl = In.placeFor(b, u.it, u.q); const d = pl ? Math.hypot((v.x - b.x) * 4 - pl.x, (v.y - b.y) * 4 - pl.z) : 0;
          if (!pl) add('int', 2, `o corpo #${A.id} num lugar que a planta de ${b.type}#${b.id} não tem (${u.it}:${u.q})`);
          else if (d > 1.0) add('int', 3, `o corpo #${A.id} a ${d.toFixed(2)} m do lugar que segura em ${b.type}#${b.id} (${u.use})`); }
      } }
    // ---- the way in (L-195): where the step put the door, with this record and this ground (the trees about it too: L-206),
    // the way in fits — or it fits on no side open to the street. Asked again here, made anew: every word of the step the first
    // round after it, the doors left where it does not fit every round (they are few), and the others in the round's few plans.
    // The way in fits with the door before a tile of the street the world walks — the people's door is the plan's, the body's,
    // wherever the step said it fits (L-209)
    if (In.entrySaid && In.entryKey && G.Space && G.Space.entryFits) {
      if (heardS !== s) { heardS = s; heard = new Map(); }
      for (const b of withIp) {
        const said = In.entrySaid(b); if (said === undefined) continue; const k = In.entryKey(b); if (said && heard.get(b.id) === k) continue; heard.set(b.id, k);
        // (a plan with no shell — a form broken — has no way in to judge: said, never a fall of the whole check, T-423)
        const sh = In.shellOf(b); if (!sh) { add('int', 2, `${b.type}#${b.id}: a planta não tem casca — a entrada que a virada do dia julgou não tem porta (T-423)`); continue; }
        const e = G.Space.entryFits(b, sh); const front = !In.frontOpen || In.frontOpen(b); const ok = e.ok && front;
        const why = front ? `${e.kind}, o pé a ${e.foot} m` : 'a porta dá para uma casa da rua que não se anda';
        if (ok !== said) { add('int', 2, `${b.type}#${b.id}: a entrada ${ok ? 'cabe' : `não cabe (${why})`} diante da porta, e a virada do dia disse que ${said ? 'cabia' : 'não cabia'} com o mesmo chão`); continue; }
        if (!ok) { const to = In.fitSide(b); if (to) add('int', 2, `${b.type}#${b.id}: a porta ficou onde a entrada não cabe (${why}), e no lado ${to.s} ela cabe`); }
      }
    }
    // ---- the door onto the street (L-216): the plan's door opens onto the biggest ground round the building — never a pocket
    // smaller than the ground another side opens onto: whoever came out there would be shut in, as the family of a hut whose
    // door faced a tile between three cliffs starved two steps from its store. Where the step judged the door with this ground,
    // at once; anywhere else, a door seen before a pocket at the turn of a day and still there two days on (the ground may close
    // round a door between two turns — a wall, the god —: the next turn moves it). Read from the map of reach as it stands,
    // peeked at, never rebuilt for the clock here
    if (In.entrySaid && In.shellOf && G.W.reachIds) {
      if (pocketS !== s) { pocketS = s; pocketAt = new Map(); }
      const W = G.W, L = W.reachIds(true); let size = null;
      // (the ground as the map of reach has it, the gates open — as the step's door rule reads it: L-777)
      const at = (x, y) => { if (!W.inb(x, y) || L[W.idx(x, y)] < 0) return -1; if (!size) { size = new Map(); for (let i = 0; i < L.length; i++) if (L[i] >= 0) size.set(L[i], (size.get(L[i]) || 0) + 1); } return size.get(L[W.idx(x, y)]) || 0; };
      const out = (b, q, k) => q === 'S' ? [b.x + k + 0.5, b.y + b.h + 0.4] : q === 'N' ? [b.x + b.w - 1 - k + 0.5, b.y - 0.4] : q === 'E' ? [b.x + b.w + 0.4, b.y + b.h - 1 - k + 0.5] : [b.x - 0.4, b.y + k + 0.5];
      const TL = G.Space ? G.Space.TILE : 4; const seen = new Set();
      for (const b of withIp) {
        if (!b.built || !b.blocks || b.type === 'ruin' || !In.TYPES[b.type]) continue;
        const sh = In.shellOf(b); const e = sh && sh.entrance; if (!e || !e.out) continue;
        const g = at(b.x + e.out[0] / TL, b.y + e.out[1] / TL); if (g < 0) continue; // (a closed tile before the door: the way in's rule, above)
        let big = 0, side = ''; for (const q of ['S', 'E', 'W', 'N']) { const n = q === 'S' || q === 'N' ? b.w : b.h; for (let k = 0; k < n; k++) { const p = out(b, q, k); const z = at(p[0], p[1]); if (z > big) { big = z; side = q; } } }
        if (g >= big) continue;
        seen.add(b.id); const d0 = pocketAt.has(b.id) ? pocketAt.get(b.id) : (pocketAt.set(b.id, s.day), s.day);
        if (In.entrySaid(b) !== undefined || s.day - d0 >= 2) add('int', 2, `${b.type}#${b.id}: a porta (lado ${b.ip.s}) dá para um bolsão de ${g} casas, e o lado ${side} dá para um chão de ${big}${In.entrySaid(b) !== undefined ? ' — com o chão que a virada julgou' : ` — desde o dia ${d0}`}`);
      }
      for (const id of [...pocketAt.keys()]) if (!seen.has(id)) pocketAt.delete(id);
    }
    // ---- the tavern of the interiors 2.0 (D-720 to D-724): the taberna of 8 m in its family, the bigger ones in the estalagem's;
    // its wealth's step one of three; and each round one tavern's plan measured — the seats at its tables the pattern's (8, 16,
    // 30: a place on a piece one sits on, by a table of the hall) and nobody seated in the air (every place of sitting and of
    // eating on its piece: the root the 3D gives, In.rootY)
    { const FAM = { 2: 'taberna.salao', 3: 'estalagem.andar', 4: 'estalagem.andar' }, MIN = { 2: 8, 3: 16, 4: 30 };
      const TAB = { 'mesa-taverna': 1, 'mesa-redonda': 1 }, SEAT = { banquinho: 1, banco: 1, cadeira: 1 };
      const tav = withIp.filter(b => b.type === 'taverna' && b.built);
      for (const b of tav) { const r = b.ip; if (FAM[b.w] && r.f !== FAM[b.w]) add('int', 2, `taverna#${b.id} (${b.w * 4} m): a planta da família ${r.f}, não a do padrão (${FAM[b.w]}: D-720)`);
        if (r.q !== undefined && r.q !== 0 && r.q !== 1 && r.q !== 2) add('int', 2, `taverna#${b.id}: o degrau da riqueza ${r.q} (0 a 2: D-724)`); }
      if (tav.length) { const b = tav[(tavTurn++ * 7919) % tav.length]; const p = In.plan(b); const h = p && p.ok && p.rooms.find(q => q.fn === 'salao' && q.lv === 0);
        if (h && MIN[b.w]) { const gap = (a, c) => Math.max(0, Math.max(a[0], c[0]) - Math.min(a[2], c[2]), Math.max(a[1], c[1]) - Math.min(a[3], c[3]));
          const its = p.items.filter(it => it.lv === 0 && it.room === h.id); const tabs = its.filter(it => TAB[it.kind]); let n = 0;
          for (const it of its) if (SEAT[it.kind] && tabs.some(t => gap(t.r, it.r) <= 0.12)) n += it.spots.filter(sp => sp.on && sp.use === 'sentar').length;
          if (n < MIN[b.w]) add('int', 3, `taverna#${b.id} (${b.w * 4} m): ${n} lugares à mesa no salão (o padrão: ${MIN[b.w]}, D-722)`);
          const air = p.items.find(it => it.spots.some(sp => (sp.use === 'sentar' || sp.use === 'comer') && !sp.on));
          if (air) add('int', 3, `taverna#${b.id}: um lugar de ${air.spots.find(sp => !sp.on && (sp.use === 'sentar' || sp.use === 'comer')).use} fora da peça (${air.kind}) — o freguês sentaria no ar (D-722)`); } } }
    // ---- a few plans each round: valid, and the shell seen from afar the whole plan's (the 3D draws the one far, the
    // other near: the same building, always)
    if (!withIp.length) return;
    for (let k = 0; k < 3; k++) {
      const b = withIp[(turn++ * 7919) % withIp.length]; const p = In.plan(b); if (!p) { add('int', 1, `${b.type}#${b.id}: sem planta`); continue; }
      if (!p.ok) add('int', 2, `${b.type}#${b.id}: planta inválida (${(p.errs || []).slice(0, 2).join('; ')})`);
      // (the body's places in a valid plan, D-088: both ends of every flight where its rim stands — L-281 —, every use of every
      // piece with a place ok, where the feet stand — L-282)
      else if (In.landsAt) {
        const s0 = p.stairs.find(st => st.kind !== 'degraus' && (!In.landsAt(p, st.lv0, st.a[0], st.a[1]) || !In.landsAt(p, st.lv1, st.b[0], st.b[1])));
        if (s0) add('int', 3, `${b.type}#${b.id}: o corpo não cabe ${In.landsAt(p, s0.lv0, s0.a[0], s0.a[1]) ? 'no topo' : 'no pé'} de um lance (${s0.kind}, piso ${s0.lv0}→${s0.lv1})`);
        for (const it of p.items) { const bad = [...new Set(it.spots.map(q => q.use))].find(u => u !== 'acesso' && u !== 'entrar' && !it.spots.some(q => q.use === u && q.ok && (q.on || In.standsAt(p, it.lv, q.x, q.z, In.BODY.feet)))); if (bad) { add('int', 3, `${b.type}#${b.id}: o corpo não fica em ${it.kind} (${bad})`); break; } }
      }
      // (the plan of a house given up: what the household takes with it is gone)
      if (p.left && p.items.some(it => In.ITEMS[it.kind] && In.ITEMS[it.kind].leva)) add('int', 3, `${b.type}#${b.id}: a casa abandonada ainda tem as coisas que a família leva`);
      const s1 = In.shellOf(b), s2 = In.shellOfPlan(p); const strip = o => { const x = Object.assign({}, o); delete x.key; return JSON.stringify(x); };
      if (!s1 || strip(s1) !== strip(s2)) add('int', 1, `${b.type}#${b.id}: a casca de longe não é a da planta`);
      // (the yard of a pottery or a tavern, B2d: each of its pieces in a room of the yard open to the sky, on its storey, inside its
      // fence — what the god's view and the 3D from afar draw there, from the shell)
      if (p.ok && p.shell.yard) { const Y = p.shell.yard.r; const it = p.items.find(i => i.yard && !(p.rooms[i.room] && p.rooms[i.room].open && p.rooms[i.room].fn === 'terreiro' && i.lv === (p.shell.yard.lv || 0) && i.r[0] >= Y[0] - 1e-6 && i.r[1] >= Y[1] - 1e-6 && i.r[2] <= Y[2] + 1e-6 && i.r[3] <= Y[3] + 1e-6)); if (it) add('int', 3, `${b.type}#${b.id}: ${it.kind} do terreiro fora dele`); }
      // (the way in where the step said it fits, with this record and this ground: asked again here, made anew — L-195)
      if (In.entrySaid && In.entrySaid(b) === true && s1 && G.Space && G.Space.entryFits) { const e = G.Space.entryFits(b, s1); const front = !In.frontOpen || In.frontOpen(b); if (!e.ok || !front) add('int', 2, `${b.type}#${b.id}: a entrada não cabe (${front ? `${e.kind}, o pé a ${e.foot} m` : 'a porta dá para uma casa da rua que não se anda'}) diante da porta, e a virada do dia disse que cabia com o mesmo chão`); }
      // (the door the world's people use, with the port on: the plan's own wherever the step took it — and the step never
      // took a door onto ground smaller than the biggest round the building, the old corner's among it: a pocket shut in all
      // round shuts in whoever comes out — L-216)
      if (G.Vg && G.Vg.planDoor === In.planDoor && b.built && b.blocks) {
        const pd = In.planDoor(b);
        if (pd) { const d = G.Vg.door(b); if (Math.abs(d[0] - pd[0]) > 1e-6 || Math.abs(d[1] - pd[1]) > 1e-6) add('int', 2, `${b.type}#${b.id}: quem sai não sai pela porta da planta`); }
        const said = In.doorSaid(b);
        if (said) {
          const W = G.W, L = W.reachIds(true); const reg = p => (W.inb(p[0], p[1]) && W.walkableXY(p[0], p[1]) ? L[W.idx(p[0], p[1])] : -1);
          const ring = []; for (let k = 0; k < b.w; k++) ring.push([b.x + k + 0.5, b.y + b.h + 0.4], [b.x + k + 0.5, b.y - 0.4]); for (let k = 0; k < b.h; k++) ring.push([b.x + b.w + 0.4, b.y + k + 0.5], [b.x - 0.4, b.y + k + 0.5]);
          const rd = reg(said), regs = new Set(ring.map(reg).filter(r => r >= 0 && r !== rd));
          if (regs.size) { const n = new Map(); for (let i = 0; i < L.length; i++) if (L[i] === rd || regs.has(L[i])) n.set(L[i], (n.get(L[i]) || 0) + 1); const nd = n.get(rd) || 0; let no = 0; for (const r of regs) no = Math.max(no, n.get(r) || 0); if (nd < no) add('int', 2, `${b.type}#${b.id}: a porta de quem sai dá para um chão fechado de ${nd} casas (outro lado do prédio, para ${no})`); }
        }
      }
    }
    // ---- the door of a building with no plan (a dock, a well, a field), where the step said it: never ground smaller than the
    // biggest round the building when one of its old corners opens onto that — the first corner shut in a pocket shuts out
    // whoever walks to it (the dock of Delfos under its cliff, L-478); made anew here, on the map of reach
    if (In.cornerSaid) {
      const W = G.W; let L = null, size = null;
      for (const b of s.buildings.values()) {
        if (b.ip || In.TYPES[b.type] || !b.built || !b.blocks) continue;
        const said = In.cornerSaid(b); if (said === undefined) continue;
        if (!L) { L = W.reachIds(true); const m = new Map(); for (let i = 0; i < L.length; i++) if (L[i] >= 0) m.set(L[i], (m.get(L[i]) || 0) + 1); size = r => m.get(r) || 0; }
        const g = p => (p && W.inb(p[0], p[1]) && W.walkableXY(p[0], p[1]) ? size(L[W.idx(p[0], p[1])]) : -1);
        const ring = []; for (let k = 0; k < b.w; k++) ring.push([b.x + k + 0.5, b.y + b.h + 0.4], [b.x + k + 0.5, b.y - 0.4]); for (let k = 0; k < b.h; k++) ring.push([b.x + b.w + 0.4, b.y + k + 0.5], [b.x - 0.4, b.y + k + 0.5]);
        const big = Math.max(0, ...ring.map(g)); const corners = [[b.x + b.w - 0.5, b.y + b.h + 0.4], [b.x + b.w + 0.4, b.y + b.h - 0.5], [b.x - 0.4, b.y + 0.5], [b.x + 0.5, b.y - 0.4]];
        const d = G.Vg.door(b);
        if (big > 0 && corners.some(c => g(c) >= big) && g(d) < big) add('int', 2, `${b.type}#${b.id}: a porta (sem planta) dá para um chão de ${Math.max(0, g(d))} casas, e um canto dá para o de ${big}`);
      }
    }
    // ---- the bar is on the inside (D-910): no outer door with a leaf locked by the rule of the hour while someone without its key is within
    // — the guest at a table, the god's body, a neighbour come in —, and the god's body within a building never behind a bar with no door to
    // lift it from inside (the tavern shut for the night with the body in it, its hands with only the knock: L-2160; the house, L-2161)
    if (In.guestIn && In.barOf && In.doorState) {
      const seen = new Set();
      for (const v of s.villagers.values()) {
        if (!(v.inside > 0) || seen.has(v.inside)) continue; seen.add(v.inside); const b = s.buildings.get(v.inside); if (!b || !b.ip || !In.TYPES[b.ip.t] || !In.guestIn(b)) continue;
        const p = In.plan(b); if (!p) continue;
        for (const d of p.doors) {
          if (!d.outer || d.kind === 'vao') continue; const st = In.doorState(b, d.id); if (!st || st.state !== 'trancada' || st.by !== 'regra' || In.barOf(b, d.id)) continue;
          add('int', 1, `${b.type}#${b.id}: a porta ${d.id} trancada pela regra da hora com alguém sem a chave lá dentro (D-910)`);
        }
      }
      const a = s.avatar; const w = a && s.villagers.get(a.id); const B = w && w.inside > 0 ? s.buildings.get(w.inside) : null; const P = B && B.ip ? In.plan(B) : null;
      if (P) for (const d of P.doors) { if (!d.outer || d.kind === 'vao') continue; const bar = In.barOf(B, d.id); if (bar && !bar.can) add('int', 1, `${B.type}#${B.id}: o corpo do deus lá dentro, atrás de uma tranca sem porta por dentro (D-910)`); }
    }
  });
  // (the records go into the save with their buildings: the canonical state carries them, so a round trip that loses one is seen)
  QA.canonMore.push(['interiores', () => {
    const In = G.Interiors; if (!In) return null; let h = 2166136261; let n = 0;
    for (const b of [...G.S.buildings.values()].sort((a, c) => a.id - c.id)) {
      if (!b.ip) continue; n++; const r = b.ip; const str = [b.id, r.t, r.f, r.r, r.s, r.o, r.c, r.h.length, (r.fx || []).length].join('|');
      for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    }
    return [n, (h >>> 0).toString(16)];
  }]);
})();
  // ---- qa/visual/corpo-qa.js ----
// corpo-qa: what must always be true of the body's hands on the world (QA.more, loaded after qa/qa.js by the tests of the
// body — inlined into qa.js when the Modo Encarnado's foundation lands):
//   · what the hands asked of the world and the world has not yet done belongs to the body lived now: a body given back, or
//     dead, leaves nothing waiting (it never happened — Possess.release and the death drop it)
//   · the lead to the work near (Interact.lead: the HUD's line and mark) points only at what the world has — an unloading under
//     way of the body's own people, by day, with crates of it on its quay or on the ground; with a crate of it in the hands, the
//     door of a store that is a store (never a ruin, never a place the crate does not go)
(function (G) {
  QA.more.push(function (add, s) {
    if (!G.Possess || !G.Possess.queued) return;
    const q = G.Possess.queued(); const a = s.avatar;
    if (!a && q.length) add('maos', 1, `${q.length} pedido(s) das mãos esperando o passo do mundo sem ninguém encarnado: o corpo devolvido deixou o que pediu`);
    if (a) { const o = q.filter(id => id !== a.id); if (o.length) add('maos', 1, `${o.length} pedido(s) das mãos de outro corpo (#${o[0]}) esperando o passo do mundo, com #${a.id} encarnado`); }
  });
  QA.more.push(function (add, s) {
    const a = s.avatar; if (!a || !G.Interact || !G.Interact.lead || !G.Act) return;
    const v = s.villagers.get(a.id); const L = v ? G.Interact.lead(v) : null; if (!L) return;
    const op = G.Act.get(L.op);
    if (!op || !G.Act.live(op)) { add('pista', 2, `a pista do corpo aponta uma descarga que não existe mais (#${L.op})`); return; }
    if (op.fac !== G.Fac.idOfV(v)) add('pista', 2, `a pista do corpo aponta a descarga #${op.id}, de outro povo`);
    if (L.step === 'pegar') {
      const d = s.buildings.get(op.at);
      if (!((d && d.crates) || []).some(c => c.op === op.id) && !(s.loose || []).some(o => o.op === op.id)) add('pista', 2, `a pista do corpo chama para a descarga #${op.id}, que não tem caixa no cais nem no chão`);
      if (op.st !== 'on' || G.isNight()) add('pista', 2, `a pista do corpo chama para a descarga #${op.id} ${G.isNight() ? 'de noite' : 'parada'}`);
    } else {
      const b = s.buildings.get(L.b);
      if (!(v.carry && v.carry.op === op.id)) add('pista', 2, `a pista do corpo manda levar ao armazém uma caixa da descarga #${op.id} que não está nas mãos`);
      if (!b || !G.BDEF[b.type] || !G.BDEF[b.type].dropoff) add('pista', 2, `a pista do corpo leva a caixa da descarga #${op.id} a um lugar que não é armazém (#${L.b}${b ? ' ' + b.type : ''})`);
    }
  });
})(window.G);
  // ---- qa/lar-inv.js ----
// lar-inv: as regras do verificador para a vida em casa (P1, Patch 2) — quem está dentro de uma casa e por quê, quem dorme
// e como, quem está fora de casa à noite sem afazer, quem cuida dos pequenos de dia (um por casa, e nenhuma criança presa
// em casa sem ele), o bebê nos braços certos ao alcance (D-074), da casa cheia os moços saem primeiro (D-098), a despensa
// pelo livro-razão, a casa trocada na terra cara pelo menos pelo que custou à família que a tinha (L-236), ninguém dormindo
// ao relento perto da casa que vale para morar — de pé ou em ampliação (L-371); e, no estado canônico, quem está em casa e
// o que cada casa custou
// (a ida e volta pelo save não pode tirar ninguém da cama: D-073). Carregado depois do qa/qa.js (QA.more / QA.canonMore);
// o junta-inv.js o leva para dentro do qa.js. Lê os campos do mundo direto; a planta, pelas portas do G.Interiors.
(function () {
  if (!window.QA || !QA.more) return;
  const r2 = x => Math.round(x * 100) / 100;
  const housing = b => !!(b && G.BDEF[b.type] && G.BDEF[b.type].housing);
  // (a house that serves to live in, read from the world's fields — standing, or being raised further over its family —:
  // the checker's own reading, not the code it checks, L-371)
  const lives = b => housing(b) && b.type !== 'ruin' && (b.built || !!b.upgradeFrom);
  // (what keeps someone in a house: asleep, the evening at home, sheltering from a storm, the end of the day's work, hiding
  // from an enemy, a secret meeting in a house that is a front, the god's body — and the walk out to its door, v.saiT: D-765)
  const IN_OK = { sleep: 1, lar: 1, shelter: 1, goHome: 1, hide: 1, conclave: 1, avatar: 1 };
  // (a pantry changed outside the ledger: S2 — the last two writes by hand, the end of the day at home and the tribute,
  // passed through the ledger in the Patch 2, T-130)
  const PANTRY_SEV = 2;
  let night0 = new Map(), night0S = null; // (since when each grown one has been out at night with nothing to do)
  let held0 = new Map(), held0S = null; // (since when each little one has been kept at home by day with nobody minding)
  let baby0 = new Map(), baby0S = null; // (since when each baby has been in the wrong arms — or in none — with the right ones within reach)
  let pan = new Map(), panS = null; const moved = new Map(); // (each pantry at the last look; what the ledger moved since)
  let crowd = new Map(), crowdS = null; // (the houses too full at the last look: their beds, their people, their old and their young singles — D-098)
  let out0 = new Map(), out0S = null; // (since when each one has slept outdoors near the house that serves them to live in — L-371)
  const sold = []; // (the houses traded between two families since the last look: [house, coins paid, its cost then, the owner lived in it, ledger line])
  QA.more.push(function (add, s) {
    const Lr = G.Lar; if (!Lr) return;
    const body = s.avatar ? s.avatar.id : 0; const In = G.Interiors;
    // ---- inside a house only with a cause; asleep there only to sleep, and lying down
    for (const v of s.villagers.values()) {
      // (a building's id; the underground's mark — caves.js, UGIN — is the caves' own)
      if (!(v.inside > 0) || v.id === body || v.ug) continue;
      const b = s.buildings.get(v.inside); const nm = `${v.name} #${v.id}`;
      if (!b) { add('lar', 2, `${nm}: dentro de um prédio que não existe (${v.inside})`, v.id); continue; }
      // (at prayer inside the temple: at a place of prayer of its plan — the mats, the benches, the altar for the priest —, never
      // standing anywhere: L-224. Only where the plan is made)
      if (b.type === 'temple') {
        const t = v.task;
        if (t && t.type === 'pray' && t.inT === b.id && t.st === 2 && In && In.ready && In.ready(b) && In.placeOf && In.placeRule) { const q = In.placeOf(v); if (!(q && (q.use === 'rezar' || q.use === 'sentar' || (t.priest && q.use === 'oficiar')))) add('lar', 3, `${nm}: rezando em ${b.type}#${b.id} fora de um lugar de rezar da planta (${q ? q.use || q.pose : 'sem lugar'})`, v.id); }
        continue;
      }
      if (!housing(b)) continue;
      // (a baby: in the arms of who carries it, or at home — the house keeps the baby nobody is free to hold, babyUpdate)
      if (v.age < 2) { const c = s.villagers.get(v.carrier); const m = s.villagers.get(v.mother); if (!(c && c.inside === b.id) && v.home !== b.id && !(m && m.home === b.id)) add('lar', 3, `o bebê ${nm} está dentro de ${b.type}#${b.id} sem quem o carrega, e não é a casa dele`, v.id); continue; }
      const t = v.task;
      // (walking out to the door — the next errand waits there: D-765; never longer than the longest walk, taverna-vida-inv.js)
      if (v.saiT > s.clock) continue;
      if (!t || !IN_OK[t.type]) { add('lar', 2, `${nm}: dentro de ${b.type}#${b.id} sem motivo (${t ? 'tarefa ' + t.type : 'sem tarefa'})`, v.id); continue; }
      if (t.type === 'lar' && (t.home !== b.id || t.st !== 2 || !Lr.WHAT[t.what])) add('lar', 3, `${nm}: «${t.what}» da casa ${t.home} (passo ${t.st}) dentro de ${b.type}#${b.id}`, v.id);
      if (v.sleeping && t.type !== 'sleep') add('lar', 2, `${nm}: dormindo dentro de ${b.type}#${b.id} na tarefa ${t.type}`, v.id);
      // (asleep, the plan's place for them is lying down — on the bed, or on the floor —, never standing: L-228. Only where the
      // plan is already made: the checker does not make plans for every house it looks at)
      // (and only where the plan shares its places out by rule — the P4 allocator, In.placeRule, that lays the sleeper on a bed
      // or the floor and the faithful on their mats —: before it lands there is no such place to give, and with these rules in
      // the qa.js the short life of a branch without it saw the sleepers standing, L-228, L-224)
      if (v.sleeping && In && In.ready && In.ready(b) && In.placeOf && In.placeRule) { const q = In.placeOf(v); if (q && q.pose !== 'deitado') add('lar', 3, `${nm}: dormindo ${q.pose} em ${b.type}#${b.id} (o lugar da planta não é de deitar)`, v.id); }
    }
    // ---- after dark, a grown one with a house, awake and out of it with nothing to do, for more than 30 s of the world (a
    // night outdoors is not an evening at home: L-225 — the tavern, the watch, a feast, the war, the sea are causes; a stroll is not)
    const night = s === G.S && G.isNight ? G.isNight() : false;
    if (night0S !== s) { night0S = s; night0 = new Map(); }
    const now = new Map();
    if (night) for (const v of s.villagers.values()) {
      if (v.age < 16 || !v.home || v.inside || v.sleeping || v.captive || v.jail || v.aboard || v.ug || v.held || v.air || v.id === body || v.wrecked || v.guestOf) continue;
      const h = s.buildings.get(v.home); if (!lives(h)) continue; // (standing, or under the works: L-371)
      const t = v.task; if (t && t.type !== 'wander' && t.type !== 'idle') continue;
      const since = night0.has(v.id) ? night0.get(v.id) : s.clock; now.set(v.id, since);
      if (s.clock - since > 30) add('lar', 3, `${v.name} #${v.id}: fora de casa à noite sem afazer há ${Math.round(s.clock - since)} s (${t ? t.type : 'sem tarefa'}${Lr.sleepy(v) ? ', na hora de dormir' : ''})`, v.id);
    }
    night0 = now;
    // ---- nobody asleep outdoors near the house that serves them to live in — standing, or being raised further over them
    // (lives, the checker's own reading) —, in their own town, with the way to its door open by the map, for more than 5 s of the world:
    // under the works the family slept outdoors with no water and no home, L-371. (The way home that ended off its door twice
    // — the night where one is, L-231 —, a captive, the jailed, the sea, a cave, the god's body are other causes; and so is a
    // house given by the town to one already asleep where they lay — the sleep chosen for another bed or for none, t.stay —:
    // they sleep there until they wake. In the metrópole of the generation 14 Arne, with no house, asleep by the fire, was
    // given a new one 5,6 tiles off, and slept on. The family of the L-371 lay down for the house they did not reach, T-485)
    if (out0S !== s) { out0S = s; out0 = new Map(); }
    const outNow = new Map(); const Wd = G.W;
    for (const v of s.villagers.values()) {
      const t = v.task; if (!v.sleeping || v.inside || !t || t.type !== 'sleep' || (t.re || 0) > 2 || v.age < 2) continue;
      if (t.stay !== undefined && t.stay !== v.home) continue;
      if (!v.home || v.captive || v.jail || v.aboard || v.ug || v.held || v.air || v.id === body || v.guestOf) continue;
      const h = s.buildings.get(v.home); if (!lives(h) || h.set !== v.set) continue;
      const [fx, fy] = G.Village.frontTile(h); if (G.dist(v.x, v.y, fx, fy) > 12 || !(Wd && Wd.reaches(v, fx, fy))) continue;
      const since = out0.has(v.id) ? out0.get(v.id) : s.clock; outNow.set(v.id, since);
      if (s.clock - since > 5) add('lar', 3, `${v.name} #${v.id}: dorme ao relento a ${Math.round(G.dist(v.x, v.y, fx, fy))} casas da porta de ${h.type}#${h.id}${h.built ? '' : ' (em ampliação)'}, a casa onde mora — L-371`, v.id);
    }
    out0 = outNow;
    // ---- by day, one of the house minds the little ones at home — one per house —, and a little one stays at home past the
    // day's while (12 s) only while someone minds them there — or waits a while (G.Lar.WAIT_CARE) for the one minding them who
    // stepped out, L-235: none kept at home by a minder who is gone (the request's 3.1)
    const day = s === G.S && G.isNight && G.isEvening ? !G.isNight() && !G.isEvening() : false;
    if (held0S !== s) { held0S = s; held0 = new Map(); }
    const held = new Map();
    if (day) {
      const care = new Map();
      for (const v of s.villagers.values()) { const t = v.task; if (t && t.type === 'lar' && t.what === 'cuidar' && t.st === 2 && v.inside === t.home) { const a = care.get(t.home) || []; a.push(v); care.set(t.home, a); } }
      for (const [hid, a] of care) { const long = a.filter(o => o.actT > 3); if (long.length > 1) add('lar', 3, `casa #${hid}: ${long.length} cuidando dos pequenos ao mesmo tempo (${long.map(o => `${o.name} #${o.id}`).join(', ')})`); }
      for (const v of s.villagers.values()) {
        const t = v.task; if (v.age >= 7 || v.id === body || !t || t.type !== 'lar' || t.st !== 2 || (t.what !== 'conversar' && t.what !== 'descansar') || !(v.actT > 12) || care.has(t.home)) continue;
        const since = held0.has(v.id) ? held0.get(v.id) : s.clock; held.set(v.id, since);
        if (s.clock - since > (Lr.WAIT_CARE || 0) + 5) add('lar', 3, `${v.name} #${v.id}: criança presa em casa (#${t.home}) de dia há ${Math.round(v.actT)} s, sem ninguém da casa cuidando há ${Math.round(s.clock - since)} s`, v.id);
      }
    }
    held0 = held;
    // ---- a baby changes arms where it is (D-074): alone at home with one of its house there who can hold it, or in the arms
    // of another with the mother or the father within reach who can — for more than 3 s of the world (the hand-over looks
    // once a second) —; the body the player lives keeps the baby it holds
    if (baby0S !== s) { baby0S = s; baby0 = new Map(); }
    const bnow = new Map(); const Vg = G.Vg;
    if (Vg && Vg.canHold && Vg.babyReach) for (const b of s.villagers.values()) {
      if (b.age >= 2 || b.captive || b.ug) continue;
      let wrong = '';
      if (!b.carrier) { if (b.inside > 0) for (const o of s.villagers.values()) if (o.id !== body && o.home && o.home === b.home && o.age >= 16 && o.set === b.set && Vg.canHold(o) && Vg.babyReach(b, o)) { wrong = `sozinho em casa com ${o.name} #${o.id} ali, que pode segurá-lo`; break; } }
      else if (b.carrier !== b.mother && b.carrier !== b.father && b.carrier !== body) { const p = [s.villagers.get(b.mother), s.villagers.get(b.father)].find(o => o && o.id !== body && o.set === b.set && Vg.canHold(o) && Vg.babyReach(b, o)); if (p) wrong = `no colo de #${b.carrier} com ${p.name} #${p.id} (${p.id === b.mother ? 'a mãe' : 'o pai'}) ao alcance`; }
      if (!wrong) continue;
      const since = baby0.has(b.id) ? baby0.get(b.id) : s.clock; bnow.set(b.id, since);
      if (s.clock - since > 3) add('lar', 3, `o bebê ${b.name} #${b.id}: ${wrong}, há ${Math.round(s.clock - since)} s`, b.id);
    }
    baby0 = bnow;
    // ---- of a house too full the young single ones leave first (D-098): no one of 62 or more leaves a house that was too full
    // at the last look while a younger single grown one of it still lives there — one who could leave: not its owner, not
    // the old one who minds its little ones, not the parent they follow, not in jail or at sea, not the god's body —; unless
    // the old one's whole family went, and it was the one that did not fit the house
    if (crowdS !== s) { crowdS = s; crowd = new Map(); }
    const homeNow = new Map(); for (const v of s.villagers.values()) homeNow.set(v.id, v.home || 0);
    for (const [hid, c] of crowd) {
      const b = s.buildings.get(hid); if (!lives(b)) continue;
      for (const [id, age] of c.old) {
        const v = s.villagers.get(id); const nh = v ? v.home || 0 : 0;
        if (!v || !nh || nh === hid || v.set !== c.set || v.captive || v.jail || v.aboard) continue;
        const p = v.partner && s.villagers.get(v.partner); if (p && p.home === nh && !c.ppl.includes(p.id)) continue; // (married into another house)
        if (c.ppl.filter(q => homeNow.get(q) === nh).length > c.cap) continue; // (the whole family went: it did not fit)
        const y = c.singles.find(([q, a]) => a < age && homeNow.get(q) === hid); if (!y) continue;
        const o = s.villagers.get(y[0]); const f = o && o.g === 'f';
        add('lar', 3, `${v.name} #${v.id} (${Math.floor(age)} anos) saiu da casa cheia ${b.type}#${hid} (${c.n} para ${c.cap} camas) antes de ${o ? o.name : ''} #${y[0]} (${Math.floor(y[1])}), ${f ? 'solteira mais moça' : 'solteiro mais moço'} dela (D-098)`, v.id);
      }
    }
    crowd = new Map();
    {
      const ppl = new Map(); for (const v of s.villagers.values()) if (v.home && !v.captive) { const l = ppl.get(v.home); if (l) l.push(v); else ppl.set(v.home, [v]); }
      for (const [hid, L] of ppl) {
        // (a house under the works counts too, with the beds of the house it is becoming — as the town's housing and its day of
        // houses count them, L-371)
        const b = s.buildings.get(hid); if (!lives(b)) continue;
        const cap = G.BDEF[b.type].housing; if (L.length <= cap) continue;
        const old = L.filter(o => o.age >= 62).map(o => [o.id, o.age]); if (!old.length) continue;
        const follow = new Set(); for (const k of L) if (k.age < 16) { const m = s.villagers.get(k.mother), f = s.villagers.get(k.father); if (m && m.home === hid) follow.add(m.id); else if (f && f.home === hid) follow.add(f.id); }
        const singles = L.filter(o => o.age >= 18 && !o.partner && o.id !== b.dono && o.id !== body && !o.jail && !o.aboard && !follow.has(o.id) && !(Lr.minder && Lr.minder(o))).map(o => [o.id, o.age]);
        if (singles.length) crowd.set(hid, { cap, n: L.length, set: b.set, ppl: L.map(o => o.id), old, singles });
      }
    }
    // ---- whoever is at a feast is at one under way, in a part of it (L-222: a save no longer ends a festival)
    if (G.Fest && G.Fest.list) {
      const fl = new Map(G.Fest.list().map(f => [f.id, f]));
      for (const v of s.villagers.values()) { const t = v.task; if (!t || t.type !== 'fest') continue; const f = fl.get(t.fid); if (!f) add('lar', 2, `${v.name} #${v.id}: na festa #${t.fid}, que não existe`, v.id); else if (!f.parts.includes(v.id)) add('lar', 3, `${v.name} #${v.id}: na festa #${t.fid} sem estar entre os dela`, v.id); }
    }
    // ---- the pantry moves only by the ledger: each house's food now = at the last look + what the ledger moved in and out
    if (panS !== s) { panS = s; pan = new Map(); moved.clear(); }
    for (const b of s.buildings.values()) {
      if (!housing(b)) continue;
      const n = b.pantry || 0; const p = pan.get(b.id);
      if (p !== undefined) { const m = moved.get(b.id) || 0; if (Math.abs(n - (p + m)) > 0.01) add('lar', PANTRY_SEV, `${b.type}#${b.id}: a despensa foi de ${r2(p)} para ${r2(n)} e o livro moveu ${r2(m)} — mudou fora do livro-razão (T-130)`); }
      pan.set(b.id, n);
    }
    moved.clear();
    // ---- a house traded between two families — the dear land's, social.js moveUp: the price paid from the house sold, where
    // the buyer's things already are, to the seller's new one — is paid at least what it had cost the family that had it
    // (b.custo, G.Casa), and only by its owner's family: a let house is not its tenants' to sell (L-236)
    if (s === G.S) {
      for (const [id, n, c, own, ln] of sold) {
        if (n + 0.01 < c) add('lar', 3, `casa #${id}: trocada por ${r2(n)} moedas, menos do que tinha custado à família que a tinha (${r2(c)}; livro ${ln}) — L-236`);
        if (!own) add('lar', 3, `casa #${id}: trocada por quem morava nela sem ser do dono (livro ${ln}) — L-236`);
      }
      sold.length = 0;
    }
  });
  // (the ledger's lines of a house sold to another family, read as the price is paid: the cost, and whether its owner lived in it)
  if (G.Depot) G.Depot.onMove.push(e => {
    if (e[8] !== 'compra-casa' || e[5] !== 'moedas' || typeof e[3] !== 'string' || typeof e[4] !== 'string' || e[3].slice(0, 2) !== 'h:' || e[4].slice(0, 2) !== 'h:') return;
    const b = G.S.buildings.get(+e[3].slice(2)); const o = b && b.dono ? G.S.villagers.get(b.dono) : null;
    sold.push([+e[3].slice(2), e[6], b && Number.isFinite(b.custo) ? b.custo : 0, !!o && o.home === b.id, e[0]]); if (sold.length > 20) sold.shift();
  });
  // (the ledger's lines of food in and out of the houses, between two looks)
  if (G.Depot) G.Depot.onMove.push(e => {
    if (e[5] !== 'food') return;
    const at = (ref, k) => { if (typeof ref === 'string' && ref[0] === 'h' && ref[1] === ':') { const id = +ref.slice(2); moved.set(id, (moved.get(id) || 0) + k * e[6]); } };
    at(e[3], -1); at(e[4], 1);
  });
  if (G.worldHooks) G.worldHooks.push(() => { night0 = new Map(); night0S = null; held0 = new Map(); held0S = null; baby0 = new Map(); baby0S = null; pan = new Map(); panS = null; moved.clear(); crowd = new Map(); crowdS = null; sold.length = 0; out0 = new Map(); out0S = null; });
  // (who is at home — asleep, in the evening at home, sheltering — and who sleeps outdoors, is the same after a save and a
  // load: the round trip that takes anyone out of bed is seen — D-073, L-220)
  QA.canonMore.push(['lar', () => {
    const s = G.S; if (!s || !G.Lar) return null; const body = s.avatar ? s.avatar.id : 0; const out = [];
    for (const v of [...s.villagers.values()].sort((a, c) => a.id - c.id)) {
      if (v.id === body || v.age < 2 || v.captive || v.jail || v.aboard || v.ug) continue; const t = v.task;
      const b = v.inside ? s.buildings.get(v.inside) : null;
      if (b && lives(b) && t && (t.type === 'sleep' || (t.type === 'lar' && t.st === 2 && b.id === v.home) || (t.type === 'shelter' && b.id === v.home))) out.push([v.id, b.id, v.sleeping ? 1 : 0, t.type, t.what || '']);
      else if (b && b.type === 'temple' && b.built && t && t.type === 'pray' && t.st === 2 && t.inT === b.id) out.push([v.id, b.id, 0, 'pray', t.priest ? 'sacerdote' : '']); // (at prayer inside the temple: L-224)
      else if (!v.inside && v.sleeping && t && t.type === 'sleep' && t.st >= 2) out.push([v.id, 0, 1, 'sleep', '']);
    }
    return out;
  }]);
  // (what each house cost the family that has it — the dear land's price — is the same after a save and a load: L-236)
  QA.canonMore.push(['custo', () => (G.S ? [...G.S.buildings.values()].filter(b => Number.isFinite(b.custo) && b.custo > 0).sort((a, c) => a.id - c.id).map(b => [b.id, b.custo]) : null)]);
  // (the festivals under way, their stage and their people in their parts, the same after a save and a load — L-222)
  QA.canonMore.push(['festas', () => {
    if (!G.S || !G.Fest || !G.Fest.list) return null; const s = G.S;
    return G.Fest.list().slice().sort((a, c) => a.id - c.id).map(f => [f.id, f.key, f.set, f.stage, f.parts.filter(id => { const v = s.villagers.get(id); return v && v.task && v.task.type === 'fest' && v.task.fid === f.id; }).sort((a, c) => a - c).join('.')]);
  }]);
})();
  // ---- qa/forma-inv.js ----
// forma-inv: as regras do verificador para os prédios com planta pela forma (D-093, D-096, D-097; P3) — carregado depois do
// qa/qa.js (QA.more), como o interiores-inv.js; o líder o junta (qa/junta-inv.js). Lê o registro (b.ip) e pergunta às portas
// do G.Interiors e do G.Forma (fazer uma planta não muda o mundo).
(function () {
  if (!window.QA || !QA.more) return;
  let seen = new Map(), seenS = null; // (the records already asked, in this world: a family's trial is a plan made)
  let turn = 0; // (which few ways in this round looks at: a different few each time, so a long life sees them all)
  QA.more.push(function (add, s) {
    const In = G.Interiors, Fo = G.Forma; if (!In || !In.familiesFor || !Fo) return;
    if (seenS !== s) { seen = new Map(); seenS = s; }
    // ---- one building (D-093): a building of a type planned by its form wherever that is laid out has the form's family —
    // the one the god and the 3D draw —, never one of the recipe's where the form's is laid out in it (the body would walk
    // another building than the one seen: the walls, the floor, the door elsewhere). A record of before goes to the form's
    // on opening (In.migrate), a new one is given it (In.found, In.newRecord); a people whose type has no form (the granary
    // that is a hall) keeps the recipe's
    for (const b of s.buildings.values()) {
      const r = b.ip; if (!r || !b.built || b.type === 'ruin') continue; const T = In.TYPES[r.t]; if (!T || !T.formFam || r.f === T.formFam) continue;
      if (!Fo.has(r.t, r.c)) continue;
      const key = `${b.id}:${r.f}:${r.r}:${r.s}`; let fits = seen.get(key);
      if (fits === undefined) { fits = In.familiesFor(r).ok.includes(T.formFam); seen.set(key, fits); }
      if (fits) add('forma', 2, `${b.type}#${b.id} (${r.c}): a planta da família ${r.f}, e a da forma (${T.formFam}) se arma nele — o corpo andaria noutro prédio que o visto`);
    }
    // ---- the way in from the street: where the street before a building's way in, a hand out of its lot on the way's line, is
    // more than a body's step below the form's ground (the plinth's top: where its flight or its floor begins), the steps Space
    // reckons up to it — before the door of a ground on its own base, before the foot of the form's flight up a solid one —;
    // none, the feet meet a wall of the slope's height (a lot falling away to the street; the ground can change under it: L-390)
    const Sp = G.Space; if (!Sp || !Sp.entryFits) return;
    const all = []; for (const b of s.buildings.values()) if (b.built && b.type !== 'ruin' && b.ip && /^forma\./.test(b.ip.f)) all.push(b);
    const TL = Sp.TILE;
    for (let k = 0; k < 3 && all.length; k++) {
      const b = all[(turn++ * 7919) % all.length]; const p = In.plan(b); if (!p || !p.ok || !p.entrance || !p.entrance.out) continue;
      const e = p.entrance, pl = Sp.plinth(b); const ux = e.x - e.out[0], uz = e.z - e.out[1], d = Math.hypot(ux, uz), Lw = b.w * TL, Ld = b.h * TL; if (!(d > 0)) continue;
      let t = 0; for (; t < 8; t += 0.05) { const x = e.x - ux / d * t, z = e.z - uz / d * t; if (x < -0.05 || z < -0.05 || x > Lw + 0.05 || z > Ld + 0.05) break; }
      const sx = b.x * TL + e.x - ux / d * t, sz = b.y * TL + e.z - uz / d * t; const drop = pl.y0 - Math.max(Sp.footAt(sx / TL, sz / TL), Sp.stepTop(sx, sz));
      if (drop <= In.BODY.step + 0.01) continue;
      const ef = Sp.entryFits(b, p);
      if (ef.kind === 'nenhum') add('forma', 2, `${b.type}#${b.id} (${b.ip.f}): a rua ${drop.toFixed(2)} m abaixo do chão da forma diante da entrada, e nenhum degrau até ele`);
    }
  });
})();
  // ---- qa/oficio-inv.js ----
// oficio-inv: the checker's rules for the trades (P2) — the batches of a workshop (G.Oficio: the pottery's bricks, adobes and
// pots), the days of the tavern, the baths and the theatre and the library's book (who is on their lists is there by the errand
// of the place, L-435), the brick of the works (D-075) — and the busy hands (D-094), what a ruin keeps (L-377), the builders
// on the side of the works (L-389) and a plain load left on the ground (L-408). Loaded after qa/qa.js (QA.more); copied into
// qa.js by qa/junta-inv.js. It reads the world's fields directly: a fault in the trades' own code is not hidden by the code it
// checks. Each rule has its name (QA.oficio, QA.maos, QA.ruina, QA.obras, QA.chao, QA.veio): a proof asks for the one it watches by it,
// not by its place in QA.more
(function () {
  if (!window.QA || !QA.more) return;
  const fin = x => typeof x === 'number' && isFinite(x);
  const EPS = 1e-4;
  let lista0 = new Map(), lista0S = null; // (since when each one on a list of a place has been there without its errand)
  QA.more.push(QA.oficio = function (add, s) {
    const O = G.Oficio; if (!O || !G.Act) return;
    const LIVE = { plan: 1, rsv: 1, on: 1, wait: 1 };
    // (who is on the list of a place — the rows, the stage, a table, the water, the library's book — is there by the errand of
    // it, seated, or is the god's body at its door: one who left by another door is let go at the place's next look, within
    // the second. On a list for more than 3 s without it, the list lies, and a load sat them down there again: Khufu of the
    // mundial, in bed in his ínsula, woke from the load reading in the library — L-435. Since when each one has been so,
    // kept from look to look)
    if (lista0S !== s) { lista0S = s; lista0 = new Map(); }
    const lista = new Map();
    const atDoor = (v, b) => !!b && (v.inside === b.id || Math.hypot(v.x - (b.x + b.w / 2), v.y - (b.y + b.h / 2)) < Math.max(b.w, b.h) + 2.5);
    const fine = (v, m, b, ty, opId, bId) => (m && m.body ? !!(s.avatar && s.avatar.id === v.id) && atDoor(v, b) : !!(v.task && v.task.type === ty && (opId ? v.task.op === opId : v.task.id === bId) && v.task.st >= 1));
    const listed = (key, ok, msg) => {
      if (ok) return;
      const since = lista0.has(key) ? lista0.get(key) : s.clock; lista.set(key, since);
      if (s.clock - since > 3) add('oficio', 2, `${msg} há ${Math.round(s.clock - since)} s sem a tarefa daquele lugar (L-435)`);
    };
    const ops = (s.acts || []).filter(op => op.def === 'oficio' && LIVE[op.st]);
    const per = new Map();
    for (const op of ops) {
      const nm = `fornada #${op.id}`; const d = op.data || {};
      const t = O.DEFS[d.of]; const R = t && t.rx[d.p];
      if (!R) { add('oficio', 1, `${nm}: receita desconhecida (${d.of}/${d.p})`); continue; }
      if (!Number.isInteger(d.s) || d.s < 0 || d.s >= R.st.length) add('oficio', 1, `${nm}: etapa ${d.s} fora da receita de ${R.name}`);
      const pools = O.poolsOf ? O.poolsOf(R) : ['massa', 'cru', 'forno'];
      for (const k of ['got', 'calor', 'fogo', 'lenha', 'feitos', 'quebrados', 'usado'].concat(pools)) if (!fin(d[k]) || d[k] < -EPS) add('oficio', 1, `${nm}: ${k} = ${d[k]}`);
      // the books of the transformation close: the input used, in finished pieces, is what is in the pools and what was counted
      const f = {}; let last = null;
      // (the finished pieces each unit of a pool or of the input becomes: a stage that makes them, give/take of what it takes;
      // a stage before it, its own give/take of what the next one makes of its pool)
      for (let i = R.st.length - 1; i >= 0; i--) { const st = R.st[i]; if (st.kind !== 'mao') continue; const k = (st.make ? 1 : (f[st.to] || 0)) * (st.give || st.take) / st.take; if (st.make) last = st; if (st.from) f[st.from] = k; else f.in = k; }
      if (last && f.in) {
        const inP = (d.usado || 0) * f.in; let have = (d.feitos || 0) + (d.quebrados || 0);
        for (const p of pools) if (f[p]) have += (d[p] || 0) * f[p];
        if (Math.abs(inP - have) > 0.01) add('oficio', 1, `${nm}: as contas de ${R.name} não fecham — o que se usou de ${R.in} dá ${Math.round(inP * 100) / 100}, há ${Math.round(have * 100) / 100} (${pools.join(', ')}, prontos, quebrados)`);
      }
      // its place: the building of its trade, standing, of its people
      const b = s.buildings.get(op.at);
      if (!b || b.type !== t.b || !b.built) add('oficio', 2, `${nm}: o lugar ${op.at} ${!b ? 'não existe' : b.type === 'ruin' ? 'é ruína' : 'não é ' + t.b} e a fornada segue`);
      else {
        // what it set aside on the shelf is there, and set aside
        const rsv = (op.rsv || []).filter(r => r[0] === 'b:' + b.id && r[1] === R.in).reduce((n, r) => n + r[2], 0);
        if (Math.abs(rsv - (d.got || 0)) > 0.01) add('oficio', 2, `${nm}: separou ${d.got} de ${R.in}, a reserva diz ${rsv}`);
        const has = (b.inv && b.inv[R.in]) || 0; if ((d.got || 0) > has + 0.01) add('oficio', 2, `${nm}: separou ${d.got} de ${R.in}, a prateleira tem ${has}`);
      }
      const L = per.get(op.at) || []; L.push(op); per.set(op.at, L);
      // what it counted is in the ledger, with it (when the ledger still covers its life)
      const led = s.ledger || [];
      if (led.length && (led[0][1] < op.born || (led[0][1] === op.born && led[0][2] <= op.t0))) {
        let made = 0; for (const e of led) if (e[7] === op.id && e[8] === 'fornada') made += e[6];
        if (Math.abs(made - (d.feitos || 0)) > 0.01) add('oficio', 2, `${nm}: contou ${d.feitos} ${R.name}, o livro-razão diz ${Math.round(made * 100) / 100}`);
      }
    }
    // a building: two batches at most, one of each product, one in the kiln
    for (const [id, L] of per) {
      if (L.length > 2) add('oficio', 2, `prédio #${id}: ${L.length} fornadas vivas`);
      const ps = new Set(); for (const op of L) { if (ps.has(op.data.p)) add('oficio', 2, `prédio #${id}: duas fornadas de ${op.data.p}`); ps.add(op.data.p); }
      const kiln = L.filter(op => { const st = O.stage(op); return st && st.kiln; }); if (kiln.length > 1) add('oficio', 2, `prédio #${id}: ${kiln.length} fornadas no forno ao mesmo tempo`);
    }
    // the day of a tavern (G.Taverna): one at a time, at a tavern standing; its people at the tables are alive; its till is
    // the ledger's payments of it, and in a people of coin nothing was served without one
    if (G.Taverna) {
      const days = new Map();
      for (const op of (s.acts || []).filter(o => o.def === 'taverna' && LIVE[o.st])) {
        const nm = `dia da taverna #${op.id}`; const d = op.data || {}; const b = s.buildings.get(op.at);
        if (days.has(op.at)) add('oficio', 2, `taverna #${op.at}: dois dias abertos (#${days.get(op.at)} e #${op.id})`); days.set(op.at, op.id);
        if (!b || b.type !== 'taverna' || !b.built) { add('oficio', 2, `${nm}: a taverna ${op.at} ${!b ? 'não existe' : 'não está de pé'} e o dia segue`); continue; }
        for (const k of ['servidos', 'receita', 'gasto', 'faltas', 'recusas']) if (!fin(d[k]) || d[k] < -EPS) add('oficio', 1, `${nm}: ${k} = ${d[k]}`);
        for (const id in d.mesa || {}) { const v = s.villagers.get(+id); if (!v) { add('oficio', 2, `${nm}: #${id} à mesa não existe`); continue; } listed(`mesa:${op.id}:${id}`, fine(v, d.mesa[id], b, 'tavern', op.id), `${nm}: ${v.name} #${id} à mesa`); }
        for (const id of d.fila || []) if (!(d.mesa || {})[id]) add('oficio', 3, `${nm}: #${id} na fila sem estar à mesa`);
        const led = s.ledger || [];
        if (led.length && (led[0][1] < op.born || (led[0][1] === op.born && led[0][2] <= op.t0))) {
          let paid = 0, goods = 0, coins = 0; for (const e of led) { if (e[7] !== op.id || e[8] !== 'taverna') continue; if (e[5] === 'moedas') { paid += e[6]; coins++; } else goods++; }
          if (Math.abs(paid - (d.receita || 0)) > 0.01) add('oficio', 2, `${nm}: o caixa diz ${d.receita}, os pagamentos do livro-razão ${Math.round(paid * 100) / 100}`);
          if (G.Eco.coinage(op.fac) && goods !== coins) add('oficio', 2, `${nm}: ${goods} servidos e ${coins} pagamentos num povo de moeda`);
        }
      }
      // nobody kept inside a tavern by a day that is over
      for (const v of s.villagers.values()) {
        const t = v.task; if (!t || t.type !== 'tavern' || !(t.st >= 1) || !v.inside) continue;
        const op = (s.acts || []).find(o => o.id === t.op); if (!op || !LIVE[op.st]) add('oficio', 3, `${v.name} #${v.id}: dentro da taverna #${t.id} num dia que acabou`);
      }
    }
    // the day of the baths (G.Termas): one at a time, at baths standing; its bathers alive; the fire within what the furnace
    // holds; the entries the ledger's payments of it, and the wood burnt the ledger's logs of it
    if (G.Termas) {
      const days = new Map();
      for (const op of (s.acts || []).filter(o => o.def === 'termas' && LIVE[o.st])) {
        const nm = `dia dos banhos #${op.id}`; const d = op.data || {}; const b = s.buildings.get(op.at);
        if (days.has(op.at)) add('oficio', 2, `banhos #${op.at}: dois dias abertos (#${days.get(op.at)} e #${op.id})`); days.set(op.at, op.id);
        if (!b || b.type !== 'banhos' || !b.built) { add('oficio', 2, `${nm}: os banhos ${op.at} ${!b ? 'não existem' : 'não estão de pé'} e o dia segue`); continue; }
        for (const k of ['entradas', 'receita', 'lenha', 'calor', 'quentes', 'frios']) if (!fin(d[k]) || d[k] < -EPS) add('oficio', 1, `${nm}: ${k} = ${d[k]}`);
        if (d.calor > 2 * G.Termas.BURN + EPS) add('oficio', 2, `${nm}: ${d.calor} s de fogo, mais que a fornalha leva (${2 * G.Termas.BURN})`);
        for (const id in d.banho || {}) { const v = s.villagers.get(+id); if (!v) { add('oficio', 2, `${nm}: #${id} nos banhos não existe`); continue; } listed(`banho:${op.id}:${id}`, fine(v, d.banho[id], b, 'termas', op.id), `${nm}: ${v.name} #${id} nos banhos`); }
        const led = s.ledger || [];
        if (led.length && (led[0][1] < op.born || (led[0][1] === op.born && led[0][2] <= op.t0))) {
          // (the entries less the entries given back to one who found no place in the water)
          let paid = 0, logs = 0; for (const e of led) { if (e[7] !== op.id) continue; if (e[8] === 'termas' && e[5] === 'moedas') paid += e[6]; if (e[8] === 'termas-volta' && e[5] === 'moedas') paid -= e[6]; if (e[8] === 'fornalha' && e[5] === 'wood') logs += e[6]; }
          if (Math.abs(paid - (d.receita || 0)) > 0.01) add('oficio', 2, `${nm}: o caixa diz ${d.receita}, as entradas do livro-razão ${Math.round(paid * 100) / 100}`);
          if (Math.abs(logs - (d.lenha || 0)) > 0.01) add('oficio', 2, `${nm}: ${d.lenha} de lenha queimada, o livro-razão diz ${Math.round(logs * 100) / 100}`);
        }
      }
      for (const v of s.villagers.values()) {
        const t = v.task; if (!t || t.type !== 'termas' || !(t.st >= 1) || !v.inside) continue;
        const op = (s.acts || []).find(o => o.id === t.op); if (!op || !LIVE[op.st]) add('oficio', 3, `${v.name} #${v.id}: dentro dos banhos #${t.id} num dia que acabou`);
      }
    }
    // the show of a theatre (G.Teatro): one at a time, at a theatre standing; its audience and its actors alive; the entries the
    // ledger's payments less the ones given back, the actors' pay the ledger's; nobody kept in a show that is over
    if (G.Teatro) {
      const shows = new Map();
      for (const op of (s.acts || []).filter(o => o.def === 'espetaculo' && LIVE[o.st])) {
        const nm = `espetáculo #${op.id}`; const d = op.data || {}; const b = s.buildings.get(op.at);
        if (shows.has(op.at)) add('oficio', 2, `teatro #${op.at}: dois espetáculos vivos (#${shows.get(op.at)} e #${op.id})`); shows.set(op.at, op.id);
        // (where a show is given is the game's own rule — a theatre standing, or the Colosseum's arena, G.Teatro.isShow: L-569)
        if (!b || !(G.Teatro.isShow ? G.Teatro.isShow(b) : b.type === 'teatro' && b.built)) { add('oficio', 2, `${nm}: o teatro ${op.at} ${!b ? 'não existe' : 'não está de pé'} e o espetáculo segue`); continue; }
        for (const k of ['entradas', 'receita', 'voltas', 'pagos']) if (!fin(d[k]) || d[k] < -EPS) add('oficio', 1, `${nm}: ${k} = ${d[k]}`);
        if (!{ preparo: 1, portas: 1, peca: 1, fim: 1 }[d.fase]) add('oficio', 1, `${nm}: fase ${d.fase}`);
        for (const id in d.plateia || {}) { const v = s.villagers.get(+id); if (!v) { add('oficio', 2, `${nm}: #${id} na plateia não existe`); continue; } listed(`plateia:${op.id}:${id}`, fine(v, d.plateia[id], b, 'teatro', op.id), `${nm}: ${v.name} #${id} na plateia`); }
        for (const id in d.atores || {}) { const v = s.villagers.get(+id); if (!v) { add('oficio', 2, `${nm}: #${id} no palco não existe`); continue; } listed(`palco:${op.id}:${id}`, fine(v, d.atores[id], b, 'atuar', op.id), `${nm}: ${v.name} #${id} no palco`); }
        const led = s.ledger || [];
        if (led.length && (led[0][1] < op.born || (led[0][1] === op.born && led[0][2] <= op.t0))) {
          let paid = 0, wages = 0; for (const e of led) { if (e[7] !== op.id || e[5] !== 'moedas') continue; if (e[8] === 'teatro') paid += e[6]; if (e[8] === 'teatro-volta') paid -= e[6]; if (e[8] === 'salario') wages += e[6]; }
          if (Math.abs(paid - (d.receita || 0)) > 0.01) add('oficio', 2, `${nm}: o caixa diz ${d.receita}, as entradas do livro-razão ${Math.round(paid * 100) / 100}`);
          if (Math.abs(wages - (d.pagos || 0)) > 0.01) add('oficio', 2, `${nm}: pagou ${d.pagos} aos atores, o livro-razão diz ${Math.round(wages * 100) / 100}`);
        }
      }
      for (const v of s.villagers.values()) {
        const t = v.task; if (!t || (t.type !== 'teatro' && t.type !== 'atuar') || !(t.st >= 1) || !v.inside) continue;
        const op = (s.acts || []).find(o => o.id === t.op); if (!op || !LIVE[op.st]) add('oficio', 3, `${v.name} #${v.id}: dentro do teatro #${t.id} num espetáculo que acabou`);
      }
    }
    // the library's day (G.Biblioteca): no more readings and copies than a day of it counts; its readers alive
    if (G.Biblioteca) {
      for (const b of s.buildings.values()) {
        const k = b.livros; if (b.type !== 'biblioteca' || !k) continue;
        // (the day of the library's own step: the grand library's counts twice the classic one's — G.Biblioteca.maxOf, D-192)
        const mx = G.Biblioteca.maxOf(b), mc = G.Biblioteca.maxCopias(b);
        if (!fin(k.lidos) || k.lidos < 0 || k.lidos > mx || !fin(k.copias) || k.copias < 0 || k.copias > mc) add('oficio', 2, `biblioteca #${b.id}: ${k.lidos} leituras e ${k.copias} cópias num dia (o dia conta ${mx} e ${mc})`);
        // (and only who reads there: the errand of reading in this library, seated — the rule the library's look lets go by)
        for (const id in k.quem || {}) { const v = s.villagers.get(+id); if (!v) { add('oficio', 2, `biblioteca #${b.id}: #${id} lendo não existe`); continue; } listed(`livro:${b.id}:${id}`, fine(v, null, b, 'ler', 0, b.id), `biblioteca #${b.id}: ${v.name} #${id} no livro`); }
      }
    }
    // the brick of a work: what the foundation took of the stone, and no more
    for (const b of s.buildings.values()) {
      if (!b.brick || b.built || b.type === 'ruin') continue;
      const k = b.brick.k; const def = G.BDEF[b.type];
      if (!fin(b.brick.n) || b.brick.n < -EPS) { add('oficio', 1, `${b.type}#${b.id}: tijolo da obra ${b.brick.n}`); continue; }
      if (!b.need || (b.need[k] || 0) > b.brick.n + EPS) add('oficio', 2, `${b.type}#${b.id}: a obra pede ${b.need ? b.need[k] : '?'} de ${k}, trocou ${b.brick.n}`);
      if (b.need && (b.need.stone || 0) < -EPS) add('oficio', 1, `${b.type}#${b.id}: a obra pede pedra negativa (${b.need.stone})`);
      // (no work waits on a brick that does not come: the new day's rule — village.js, brickBack — sends back to stone the
      // one no brick has reached for twice its wait, V.BRICK_WAIT; one it looked at and left waiting past that is a rule
      // broken, L-720. b.brick.seen: the day the rule last left it waiting)
      if (G.Village.BRICK_WAIT && b.brick.seen !== undefined && b.need) {
        const lack = (b.need[k] || 0) - ((b.incoming && b.incoming[k]) || 0); const since = Math.max(b.brick.day || 0, b.brick.got || 0);
        if (lack > EPS && b.brick.seen - since >= 2 * G.Village.BRICK_WAIT) add('oficio', 2, `${b.type}#${b.id}: espera ${lack} de ${k} há ${b.brick.seen - since} dias sem que um tijolo lhe chegue, e a regra do dia a deixou esperando (L-720)`);
      }
      // (the brick takes the place of stone one for one; a material traded on the way, L-416, changes the bill by its trade; the
      // bill of the building's step — G.Escala.billOf, D-106 —, not its type's: a bigger step's is bigger, L-535)
      if (def && G.Village.bill) { let a = 0, z = 0; const bill = G.Village.bill(b); const cost = G.Escala ? G.Escala.billOf(b).cost : def.cost; for (const q in bill) a += bill[q] || 0; for (const q in cost) z += cost[q] || 0; for (const q in b.troca || {}) z += b.troca[q] || 0; if (Math.abs(a - z) > EPS) add('oficio', 2, `${b.type}#${b.id}: a conta da obra (${a}) não é a do degrau (${z})`); }
    }
    // the works, a holder of the depot ('o', L-246): what a work still needs is within its bill (nothing it got vanished
    // from it, nothing was born in it); what it waits for on the way is what its builders carry for it; what it got is what
    // the ledger brought it — from the checker's first look at it —, and a work that ends ends with no material left unwritten
    if (G.Village.delivered && G.Depot && G.Depot.exists) {
      // (a builder lent to a scene keeps the errand to be given back, with its load on the way: G.Scene.prevTask)
      const carried = new Map();
      for (const v of s.villagers.values()) {
        const t = v.task && v.task.type === 'scene' && G.Scene && G.Scene.prevTask ? G.Scene.prevTask(v) : v.task;
        if (t && t.type === 'build' && t.counted && t.mat) { const key = t.id + '|' + t.mat; carried.set(key, (carried.get(key) || 0) + (t.cn || 0)); }
      }
      const live = new Set();
      for (const b of s.buildings.values()) {
        if (b.built || !b.need || b.type === 'ruin') continue;
        live.add(b.id); const nm = `obra ${b.type}#${b.id}`; const bill = G.Village.bill(b);
        for (const k in b.need) {
          const n = b.need[k];
          if (!fin(n) || n < -EPS) { add('oficio', 1, `${nm}: pede ${n} de ${k}`); continue; }
          if (n > (bill[k] || 0) + EPS) add('oficio', 2, `${nm}: pede ${n} de ${k}, mais que a conta dela (${bill[k] || 0}) — material que sumiu da obra`);
        }
        for (const k in b.incoming || {}) {
          const n = b.incoming[k], c = carried.get(b.id + '|' + k) || 0;
          if (!fin(n) || n < -EPS) add('oficio', 1, `${nm}: ${n} de ${k} a caminho`);
          else if (Math.abs(n - c) > 0.01) add('oficio', 2, `${nm}: espera ${n} de ${k} a caminho, os construtores trazem ${c}`);
        }
        const got = G.Village.delivered(b); let e = sites.get(b.id);
        if (!e) { sites.set(b.id, { base: got, flow: {} }); continue; }
        for (const k of new Set(Object.keys(got).concat(Object.keys(e.base), Object.keys(e.flow)))) {
          const want = (e.base[k] || 0) + (e.flow[k] || 0), has = got[k] || 0;
          if (Math.abs(want - has) > 0.01) { add('oficio', 2, `${nm}: tem ${has} de ${k}, o livro-razão diz ${Math.round(want * 100) / 100} — mudou à mão`); e.base[k] = has - (e.flow[k] || 0); }
        }
      }
      for (const [id, e] of sites) {
        if (live.has(id)) continue;
        for (const k of new Set(Object.keys(e.base).concat(Object.keys(e.flow)))) { const left = (e.base[k] || 0) + (e.flow[k] || 0); if (Math.abs(left) > 0.01) add('oficio', 2, `a obra #${id} acabou com ${Math.round(left * 100) / 100} de ${k} sem linha no livro-razão`); }
        sites.delete(id);
      }
    }
    lista0 = lista;
  });
  if (G.worldHooks) G.worldHooks.push(() => { lista0 = new Map(); lista0S = null; });
  // (what the ledger moves in and out of each work, from the checker's first look at it; a work first met by a line is met
  // with what it had before that line)
  const sites = new Map();
  if (G.Depot) G.Depot.onMove.push(e => {
    for (const [ref, sg] of [[e[3], -1], [e[4], 1]]) {
      if (typeof ref !== 'string' || ref[0] !== 'o' || ref[1] !== ':') continue;
      const id = +ref.slice(2); let x = sites.get(id);
      if (!x) { const b = G.S.buildings.get(id); const got = b && G.Village.delivered ? G.Village.delivered(b) : {}; got[e[5]] = (got[e[5]] || 0) - sg * e[6]; x = { base: got, flow: {} }; sites.set(id, x); }
      x.flow[e[5]] = (x.flow[e[5]] || 0) + sg * e[6];
    }
  });
  if (G.worldHooks) G.worldHooks.push(() => sites.clear());
  // ---- the hands busy (D-094): nobody is at a call of the square — an assembly, a funeral, a celebration, a petition, below
  // 3; an execution, its executioner and herald too, and a feast of the town, whatever their rank (their 5, 4,5 and 3,2 are to
  // keep their people, not to take them) — with busy hands: a load that has somewhere to go (a purchase on its way home, an operation's crate) or the leg of an operation under
  // way (G.Act.leg: the crate kept for one until it is delivered, the material of a work on its way to it, a sale at the
  // counter). The calls ask first (Vg.busy, Vg.handsBusy) and wait for the hands. The body the player lives is the player's
  // (Vg.handsBusy leaves it out)
  const CALL = { justice: 1, assembly: 1, funeral: 1, celebrate: 1, petition: 1 };
  QA.more.push(QA.maos = function (add, s) {
    if (!G.Vg || !G.Vg.handsBusy) return;
    for (const v of s.villagers.values()) {
      const t = v.task; if (!t || !(CALL[t.type] && (t.pri || 0) < 3 || t.type === 'justice' || t.type === 'fest') || !G.Vg.handsBusy(v)) continue;
      const l = (G.Act && G.Act.leg && G.Act.leg(v)) || 'uma carga com destino';
      add('act', 2, `${v.name} #${v.id}: chamado para ${t.type} (${t.pri}) com as mãos ocupadas (${l})`);
    }
  });
  // ---- a ruin keeps nothing (L-377): what a building kept — a house's pantry, coins and chest, a shelf of work — leaves with
  // it in the ledger when it falls, is left to the wind or is closed; a ruin with things in it has them unwritten, and they
  // vanish when it is cleared. It reads the building's own fields (the pantry, the coins, the goods), not the depot's view
  QA.more.push(QA.ruina = function (add, s) {
    for (const b of s.buildings.values()) {
      if (b.type !== 'ruin') continue;
      const has = Object.keys(b.inv || {}).filter(k => (b.inv[k] || 0) > EPS).sort().map(k => `${Math.round(b.inv[k] * 100) / 100} de ${k}`);
      if ((b.pantry || 0) > EPS) has.push(`${Math.round(b.pantry * 100) / 100} de comida na despensa`);
      if ((b.coin || 0) > EPS) has.push(`${Math.round(b.coin * 100) / 100} moedas`);
      if (has.length) add('act', 2, `a ruína #${b.id} (era ${b.origType || '?'}) guarda ${has.join(', ')}: o que um prédio guarda sai com ele pelo livro`);
    }
  });
  // ---- the builders on the side of the works (L-389): a town with a work its streets reach and builders of its own has one of
  // them who can walk to one of those works — none, for more than 30 s of the world, is a fault (the trades are counted every
  // 4 s, every 8 s in the skip). The checker's own reading, by the map of regions (W.reaches, W.townReaches): a work's front
  // or a free side of it. A builder at sea, underground or held is not judged (the map does not see where he stands), nor a
  // town with no people of its own to count its trades
  let cut0 = new Map(), cut0S = null; // (since when each town has had its builders all on the far side of its works)
  QA.more.push(QA.obras = function (add, s) {
    const W = G.W, V = G.Village; if (!W || !W.townReaches || !V) return;
    if (cut0S !== s) { cut0S = s; cut0 = new Map(); }
    const sides = b => { const [fx, fy] = V.frontTile(b); const out = [[fx, fy]]; for (let y = b.y - 1; y <= b.y + b.h; y++) for (let x = b.x - 1; x <= b.x + b.w; x++) { if (y >= b.y && y < b.y + b.h && x >= b.x && x < b.x + b.w) continue; if (W.inb(x, y) && W.walkable(W.idx(x, y))) out.push([x + 0.5, y + 0.5]); } return out; };
    const works = new Map();
    for (const b of s.buildings.values()) {
      if (b.built || b.type === 'ruin' || !b.set) continue; const set = s.settlements.get(b.set); if (!set || !G.Fac.get(set.fac)) continue;
      const P = sides(b); if (!P.some(p => W.townReaches(set, p[0], p[1]))) continue;
      let L = works.get(set.id); if (!L) works.set(set.id, L = { set, list: [] }); L.list.push([b, P]);
    }
    const crews = new Map();
    for (const v of s.villagers.values()) if (v.role === 'construtor' && !v.captive && works.has(v.set)) { let L = crews.get(v.set); if (!L) crews.set(v.set, L = []); L.push(v); }
    const now = new Map();
    for (const [sid, w] of works) {
      const crew = crews.get(sid); if (!crew || !crew.length) continue;
      if (crew.some(v => v.aboard || v.ug || v.held || w.list.some(([, P]) => P.some(p => W.reaches(v, p[0], p[1]))))) continue;
      const since = cut0.has(sid) ? cut0.get(sid) : s.clock; now.set(sid, since);
      if (s.clock - since > 30) add('oficio', 3, `${w.set.name}: ${w.list.length} obra(s) que as ruas alcançam (${w.list.slice(0, 2).map(([b]) => `${b.type}#${b.id}`).join(', ')}) e nenhum dos ${crew.length} construtor(es) com caminho a elas, há ${Math.round(s.clock - since)} s — L-389`);
    }
    cut0 = now;
  });
  if (G.worldHooks) G.worldHooks.push(() => { cut0 = new Map(); cut0S = null; });
  // a plain load of a people on the ground — no operation, not water — with one of them, free and with empty hands, who
  // reaches it within a work's walk (G.Vg.PICK_R) and a store of his town: picked up within 300 s of the world, or a fault
  // (S3) — the hands go to work by day, and a load set down at dusk waits the night. The checker's own reading, by the map of
  // regions; each load's clock from when it was first so. Nothing picked such a load up before: it lay there for ever (L-408)
  let chao0 = new Map(), chao0S = null; // (since when each load has had a hand to pick it up)
  QA.more.push(QA.chao = function (add, s) {
    const W = G.W, V = G.Village; if (!W || !W.reaches || !V || !G.Vg) return;
    if (chao0S !== s) { chao0S = s; chao0 = new Map(); }
    const R = G.Vg.PICK_R || 30; const now = new Map();
    for (const o of s.loose || []) {
      if (o.op || o.k === 'water' || !o.fac || !(o.n > EPS)) continue;
      let who = null;
      for (const v of s.villagers.values()) {
        if (v.age < 16 || v.captive || v.jail || v.aboard || v.held || v.ug || v.air || (v.carry && v.carry.n > 1e-6) || G.Fac.idOfV(v) !== o.fac) continue;
        if ((v.x - o.x) * (v.x - o.x) + (v.y - o.y) * (v.y - o.y) > R * R || !W.reaches(v, o.x, o.y)) continue;
        const st = V.nearestDropoff(v.x, v.y, v.set, v); if (!st || !W.reaches(v, ...V.frontTile(st))) continue;
        who = v; break;
      }
      if (!who) continue;
      const since = chao0.has(o.id) ? chao0.get(o.id) : s.clock; now.set(o.id, since);
      if (s.clock - since > 300) add('oficio', 3, `${Math.round(o.n * 100) / 100} de ${o.k} no chão em ${o.x},${o.y}, sem operação, há ${Math.round(s.clock - since)} s, e ninguém a apanha — ${who.name} #${who.id} a alcança, de mãos vazias, com um armazém ao alcance (L-408)`);
    }
    chao0 = now;
  });
  if (G.worldHooks) G.worldHooks.push(() => { chao0 = new Map(); chao0S = null; });
  // (a post at a mine with its vein worked out, or with none: the shift went down a shaft with nothing in it and ended where it
  // began, step after step — Moctezuma, a miner of Tenochtitlan in the metrópole of the generation 28, stood a third of a day at
  // his door, as tired as at work: L-827. The town's dealing lets the post go — every 4 s of the world, 8 in the skip —: kept 20 s
  // past the vein's end, the post lies. Since when each one has kept it, from look to look)
  let veio0 = new Map(), veio0S = null;
  QA.more.push(QA.veio = function (add, s) {
    if (veio0S !== s) { veio0S = s; veio0 = new Map(); }
    const now = new Map(); const ores = new Map((s.ores || []).map(o => [o.id, o]));
    for (const v of s.villagers.values()) {
      const b = v.job && s.buildings.get(v.job); if (!b || b.type !== 'mina' || !b.built) continue;
      const o = ores.get(b.ore); if (o && o.amt > 0) continue;
      const since = veio0.has(v.id) ? veio0.get(v.id) : s.clock; now.set(v.id, since);
      if (s.clock - since > 20) add('oficio', 3, `${v.name}#${v.id}: posto na mina#${b.id} sem veio (${o ? 'esgotado' : 'sem jazida'}) há ${Math.round(s.clock - since)} s — o turno acaba onde começa (L-827)`, v.id);
    }
    veio0 = now;
  });
  if (G.worldHooks) G.worldHooks.push(() => { veio0 = new Map(); veio0S = null; });
})();
  // ---- qa/escala-inv.js ----
// escala-inv: as regras do verificador para a escala de cada prédio (D-106, a Arquitetura Monumental) — carregado depois do
// qa/qa.js (QA.more), como o forma-inv.js; o líder o junta (qa/junta-inv.js). Lê o prédio e pergunta ao G.Escala, ao G.Forma
// e ao G.Interiors (nenhuma pergunta muda o mundo).
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const Es = G.Escala, Fo = G.Forma, In = G.Interiors; if (!Es) return;
    for (const b of s.buildings.values()) {
      if (b.type === 'ruin' || !G.BDEF[b.type]) continue;
      // ---- the lot is a step of the type's ladder: square, of a size the ladder has (a building of before, its type's own)
      if (b.w !== b.h) add('escala', 2, `${b.type}#${b.id}: o lote de ${b.w} × ${b.h} casas — todo lote é quadrado (D-106)`);
      else if (!Es.steps(b.type).some(st => st.n === b.w)) add('escala', 2, `${b.type}#${b.id}: o lote de ${b.w} casas não é um degrau da escada do tipo (${Es.steps(b.type).map(st => st.n).join(', ')})`);
      // ---- the lot, the form and the plan of one size: a type with a form has one at the building's size (the god and the body
      // draw it, the plan reads it), and the plan's record keeps the building's lot — else the three would be three buildings
      const st = b.style || 'classico';
      if (Fo && Fo.has(b.type, st)) {
        const F = Fo.of(b.type, st, b.w);
        if (!F) add('escala', 1, `${b.type}#${b.id} (${st}): ${b.w} × ${b.w} casas e nenhuma forma desse tamanho — o deus, o corpo e a planta não teriam o que desenhar`);
        else if (Math.abs(F.L - b.w * 4) > 1e-6) add('escala', 1, `${b.type}#${b.id}: a forma de ${F.L} m num lote de ${b.w * 4} m`);
      }
      if (b.ip && In && In.nOf && In.nOf(b.ip) !== b.w) add('escala', 1, `${b.type}#${b.id}: o registro da planta é de um lote de ${In.nOf(b.ip)} casas e o prédio tem ${b.w} — a planta seria de outro prédio`);
    }
    // ---- the lot a capital keeps for a great work (D-121): a step of the work, on the map; no building on it but the town's own
    // fields (a building put down on it lets it go at once — V.addBuilding); the town looks at it every day
    const FIELD = { farm: 1, horta: 1, pomar: 1, plantacao: 1, vinhedo: 1, apiario: 1 }; const N = G.N;
    for (const set of s.settlements.values()) {
      const r = set.urb && set.urb.res; if (!r) continue;
      const tag = `${set.name}: o campo guardado para ${r.type}/${r.esc}`; const st = Es.steps(r.type).find(q => q.id === r.esc);
      if (!st || st.n !== r.n) add('escala', 2, `${tag} tem ${r.n} casas, e não é um degrau do tipo`);
      if (!(r.x >= 0 && r.y >= 0 && r.x + r.n <= N && r.y + r.n <= N)) { add('escala', 2, `${tag} sai do mapa (${r.x}, ${r.y}, ${r.n})`); continue; }
      let on = null; for (let y = r.y; y < r.y + r.n && !on; y++) for (let x = r.x; x < r.x + r.n; x++) { const o = s.occ[y * N + x] ? s.buildings.get(s.occ[y * N + x]) : null; if (o && !(o.set === set.id && (FIELD[o.type] || (o.type === 'ruin' && FIELD[o.origType])))) { on = o; break; } } // (the ruin of a field of its own passes as the fire, D-149)
      if (on) add('escala', 2, `${tag}: ${on.type}#${on.id} em cima dele — no campo guardado não se ergue nada`);
      if ((r.chk || 0) < s.day - 1) add('escala', 3, `${tag}: a cidade não olha para ele desde o ano ${r.chk}`);
    }
    // ---- the audience at the palace (D-124): who is in one goes to the ready palace its people's audience is in, or is in it, at a
    // place of the allotter
    for (const v of s.villagers.values()) {
      const t = v.task; if (!t || t.type !== 'assembly' || t.kind !== 'audiencia') continue;
      const b = s.buildings.get(t.b); const f = G.Fac.get(t.fid);
      if (!b || !b.built || b.type === 'ruin' || !b.ip || !G.Court || !G.Court.RANK[b.type]) add('escala', 2, `${v.name} #${v.id}: em audiência num palácio que não está pronto de pé (#${t.b})`);
      else if (!f || !f.aud || f.aud.b !== b.id) add('escala', 2, `${v.name} #${v.id}: em audiência no palácio #${b.id}, e o povo não tem audiência nele`);
      else if (v.inside && v.inside !== b.id) add('escala', 2, `${v.name} #${v.id}: em audiência no palácio #${b.id}, dentro de outro prédio (#${v.inside})`);
      else if (v.id !== f.aud.ruler && v.set !== b.set) add('escala', 3, `${v.name} #${v.id}: em audiência no palácio #${b.id}, de outra cidade`);
      else if (v.inside === b.id && In && In.places) { const P = In.places(b); if (!P.by.has(v.id) && !P.with.has(v.id)) add('escala', 3, `${v.name} #${v.id}: na audiência dentro do palácio #${b.id} sem um lugar do repartidor`); }
    }
    // ---- the open services with the food safe (D-102): a tavern, a theatre or an arena, a quay with crates and its warehouse have
    // someone of their trade in the town — after three days of the food safe and the service open (the trades are dealt out four
    // seconds at a time, three changes at most: a keeper who dies is replaced within the day). A town of fewer than ten grown
    // hands is not judged (it asks for more than it has); the first day seen kept here, by world, never in the world
    const E = G.Eco; if (E && E.services && G.Village.foodSafe) {
      if (SERV.S !== s) { SERV.S = s; SERV.m.clear(); }
      const roles = new Map(), adults = new Map();
      for (const v of s.villagers.values()) { if (v.captive) continue; let R = roles.get(v.set); if (!R) roles.set(v.set, R = new Set()); R.add(v.role); if (v.age >= 16 && v.age < 62) adults.set(v.set, (adults.get(v.set) || 0) + 1); }
      for (const set of s.settlements.values()) {
        const fac = G.Fac.get(set.fac); const o = fac && (adults.get(set.id) || 0) >= 10 && G.Village.foodSafe(fac.id) ? E.services(set) : null;
        for (const r of E.SERVICE) {
          const key = set.id + ':' + r;
          if (!o || !o[r] || (roles.get(set.id) || new Set()).has(r)) { SERV.m.delete(key); continue; }
          const d0 = SERV.m.get(key); if (d0 === undefined) { SERV.m.set(key, s.day); continue; }
          if (s.day - d0 >= 3) add('escala', 3, `${set.name}: ${r === 'taverneiro' ? 'a taverna' : r === 'ator' ? 'o teatro' : 'o cais com carga'} sem ninguém do ofício há ${s.day - d0} dias, com a comida garantida (D-102)`);
        }
      }
    }
  });
  const SERV = { S: null, m: new Map() };
})();
  // ---- qa/monumental-inv.js ----
// monumental-inv: as regras do verificador para os degraus grandes dos monumentos (D-106 a D-109; o M1; as maravilhas e os
// teatros dos outros povos, a 3ª rodada) — carregado depois do
// qa/qa.js (QA.more), como o escala-inv.js; o líder o junta (qa/junta-inv.js). Lê o prédio e pergunta ao G.Forma e às portas do
// G.Interiors (fazer uma planta não muda o mundo).
(function () {
  if (!window.QA || !QA.more) return;
  // (the Colosseum's least, by its step: the places to watch from seated, reached from its door — its rows seat 742 and 1406
  // with the emperor's box, D-125: the floor a twentieth under them —; and in the box, the throne's place and the court's four,
  // which the body takes)
  const WATCH = { 10: 700, 13: 1340 }, BOX = { trono: 1, corte: 4 };
  // (the places of the rite on the top storey of the Great Pyramid and of the Templo Mayor — the offering before the sarcophagus
  // and those who pray about it; the priest before each shrine's door and at each brazier —, each one the body takes, D-108)
  const RITE = { piramide: { ofertar: 1, rezar: 2 }, mayor: { oficiar: 2, acender: 2 } };
  // (the least a theatre of each step seats, reached from its door — the monumental's 300 of PLANO.md §7, test E, with room to
  // spare: its rows seat 800 and more —, D-109)
  const SEATS = { 6: 250, 8: 350, 10: 600 };
  // (and the great ball court's stands on its walls — the Aztec's theatre: its rows seat 80, 112 and 204 —, D-109)
  const STANDS = { 6: 60, 8: 90, 10: 160 };
  // (the wonders and the theatres of the other peoples: the floors the plan lays at the form's heights — [storey, metres] —, and
  // the places of what is done there, each one the body takes — [storey, use, how many at least]: the benches of the Norse hall
  // (Valhalla's and the mead hall's of a theatre) and the skald; the prayer in the Parthenon's cella and the offering on the
  // rock's top; the priest, the prayer and the braziers on the ziggurat's terrace; the rite before the sacred lake and the crowd
  // standing to watch it)
  const GARDEN = { 6: 50, 8: 90, 10: 140 };
  const OTHER = {
    salao: A => ({ what: 'o salão', floors: [[0, A.yb]], need: [[0, 'sentar', 16], [0, 'atuar', 1]] }),
    acropole: A => ({ what: 'a acrópole', floors: [[0, A.zr], [1, A.ys]], need: [[1, 'rezar', 4], [0, 'ofertar', 2]] }),
    zigurate: A => ({ what: 'o zigurate', floors: [[1, A.yt]], need: [[1, 'oficiar', 1], [1, 'rezar', 4], [1, 'acender', 2]] }),
    jardim: A => ({ what: 'o jardim sagrado', floors: [[0, A.yl]], need: [[0, 'assistir', GARDEN[A.n] || 0], [0, 'atuar', 1]] }),
  };
  QA.more.push(function (add, s) {
    const In = G.Interiors, Fo = G.Forma; if (!In || !Fo) return;
    for (const b of s.buildings.values()) {
      if (b.built && b.ip && b.type === 'monument' && b.w > (G.BDEF.monument || {}).w) {
        // ---- the great monument (D-109): its plan stands, its floor the top step of the form, and before what stands in its
        // middle the place of the offering, which the body takes
        const F = Fo.of(b.type, b.style || 'classico', b.w); if (!F) continue; const p = In.plan(b);
        if (!p || !p.ok) { add('monumental', 1, `${b.type}#${b.id} (${b.style}, ${b.w} casas): a planta do grande monumento não se arma (${p ? p.errs.slice(0, 2).join('; ') : 'sem planta'})`); continue; }
        // (the top: its highest step — the Norse's stone ship has none: its grass, the ground's floor under the lot's middle)
        const st = F.els.filter(e => e.k === 'bloco' && e.degrau === 1), c = F.L / 2, lawn = F.els.find(e => e.k === 'bloco' && e.y0 <= 1e-6 && e.y1 < 0.15 && e.r[0] < c && e.r[2] > c && e.r[1] < c && e.r[3] > c);
        const top = st.length ? st.reduce((y, e) => Math.max(y, e.y1), 0) : lawn ? lawn.y1 : 0, l0 = p.levels.find(l => l.lv === 0);
        if (!l0 || Math.abs(l0.y - top) > 0.01) add('monumental', 1, `${b.type}#${b.id} (${b.style}): o alto do monumento a ${l0 ? l0.y.toFixed(2) : '—'} m na planta e a ${top.toFixed(2)} m na forma`);
        if (!(p.marks || []).some(M => M.use === 'ofertar' && M.pts.some(q => q.ok))) add('monumental', 2, `${b.type}#${b.id} (${b.style}): nenhum lugar de ofertar que o corpo tome diante do grande monumento`);
        continue;
      }
      if (!b.built || !b.ip || (b.type !== 'maravilha' && b.type !== 'teatro')) continue;
      const F = Fo.of(b.type, b.style || 'classico', b.w); const A = F && F.amphi; if (!A) continue;
      const O = A.oval, p = In.plan(b), key = Object.keys(OTHER).find(k => A[k]);
      if (key) {
        // ---- the wonders and the theatres of the other peoples: the plan stands, its floors at the form's heights (else the body
        // walks in the stone or in the air), and the places of what is done there, which the body takes
        const K = OTHER[key](A[key]);
        if (!p || !p.ok) { add('monumental', 1, `${b.type}#${b.id} (${b.style}, ${b.w} casas): a planta de ${K.what} não se arma (${p ? p.errs.slice(0, 2).join('; ') : 'sem planta'})`); continue; }
        let off = false;
        for (const [lv, y] of K.floors) { const l = p.levels.find(q => q.lv === lv); if (!l || Math.abs(l.y - y) > 0.01) { add('monumental', 1, `${b.type}#${b.id} (${b.style}): o piso ${lv} de ${K.what} a ${l ? l.y.toFixed(2) : '—'} m na planta e a ${y.toFixed(2)} m na forma — o corpo andaria noutro chão que o visto`); off = true; } }
        if (off) continue;
        const got = (lv, use) => (p.marks || []).filter(M => M.lv === lv && M.use === use).reduce((n, M) => n + M.pts.filter(q => q.ok).length, 0) + (p.items || []).filter(i => i.lv === lv).reduce((n, i) => n + i.spots.filter(q => q.use === use).length, 0);
        for (const [lv, use, min] of K.need) { const n = got(lv, use); if (n < min) add('monumental', 2, `${b.type}#${b.id} (${b.style}, ${b.w} casas): ${n} lugares de ${use} n${lv ? 'o piso de cima' : 'o chão'} de ${K.what} que o corpo toma (${min} ao menos)`); }
        continue;
      }
      if (!(O || A.piramide || A.mayor || A.teatro || A.campo)) continue;
      if (A.campo) {
        // ---- the great ball court (D-109): its plan stands, the stands on its walls at the form's height, their rows seating the
        // crowd its step is built for
        if (!p || !p.ok) { add('monumental', 1, `${b.type}#${b.id} (${b.style}, ${b.w} casas): a planta do campo de bola não se arma (${p ? p.errs.slice(0, 2).join('; ') : 'sem planta'})`); continue; }
        const l1 = p.levels.find(l => l.lv === 1);
        if (!l1 || Math.abs(l1.y - A.campo.Hw) > 0.01) add('monumental', 1, `${b.type}#${b.id} (${b.style}): as arquibancadas da planta a ${l1 ? l1.y.toFixed(2) : '—'} m e as da forma a ${A.campo.Hw.toFixed(2)} m — o corpo andaria noutro chão que o visto`);
        if ((p.cap.watch || 0) < (STANDS[b.w] || 0)) add('monumental', 2, `${b.type}#${b.id} (${b.style}, ${b.w} casas): ${p.cap.watch || 0} lugares de assistir sentados que a porta alcança (o degrau tem ${STANDS[b.w]} ao menos)`);
        continue;
      }
      if (A.teatro) {
        // ---- the theatre of a city (D-109): its plan stands, the Roman's stage at the form's height, and its rows seat the crowd
        // its step is built for, each seat reached from its door
        const T = A.teatro;
        if (!p || !p.ok) { add('monumental', 1, `${b.type}#${b.id} (${b.style}, ${b.w} casas): a planta do teatro não se arma (${p ? p.errs.slice(0, 2).join('; ') : 'sem planta'})`); continue; }
        const l1 = p.levels.find(l => l.lv === 1);
        if (T.st === 'romano' && (!l1 || Math.abs(l1.y - T.ys) > 0.01)) add('monumental', 1, `${b.type}#${b.id} (${b.style}): o palco da planta a ${l1 ? l1.y.toFixed(2) : '—'} m e o da forma a ${T.ys.toFixed(2)} m — o corpo andaria noutro chão que o visto`);
        if ((p.cap.watch || 0) < (SEATS[b.w] || 0)) add('monumental', 2, `${b.type}#${b.id} (${b.style}, ${b.w} casas): ${p.cap.watch || 0} lugares de assistir sentados que a porta alcança (o degrau tem ${SEATS[b.w]} ao menos)`);
        continue;
      }
      if (O) {
        // ---- the Colosseum (the split oval, D-107): its plan stands, on the form's floors — the sand at the form's height —, and
        // seats the crowd its step is built for, each seat reached from its door (a plan that does not stand leaves the body and
        // the people nowhere to walk in the biggest building of the town)
        if (!p || !p.ok) { add('monumental', 1, `${b.type}#${b.id} (${b.style}, ${b.w} casas): a planta do anfiteatro não se arma (${p ? p.errs.slice(0, 2).join('; ') : 'sem planta'})`); continue; }
        const l1 = p.levels.find(l => l.lv === 1);
        if (!l1 || Math.abs(l1.y - O.ya) > 0.01) add('monumental', 1, `${b.type}#${b.id}: a areia da planta a ${l1 ? l1.y.toFixed(2) : '—'} m e a da forma a ${O.ya.toFixed(2)} m — o corpo andaria noutro chão que o visto`);
        const least = WATCH[b.w] || WATCH[10];
        if ((p.cap.watch || 0) < least) add('monumental', 2, `${b.type}#${b.id} (${b.w} casas): ${p.cap.watch || 0} lugares de assistir sentados que a porta alcança (o Coliseu tem ${least} ao menos)`);
        for (const use in BOX) { const got = (p.items || []).filter(i => i.lv === 2).reduce((n, i) => n + i.spots.filter(q => q.use === use && q.ok).length, 0);
          if (got < BOX[use]) add('monumental', 2, `${b.type}#${b.id} (${b.w} casas): ${got} lugares ${use === 'trono' ? 'do trono' : 'da corte'} no camarote do imperador que o corpo toma (${BOX[use]} ao menos)`); }
        continue;
      }
      // ---- the Great Pyramid and the Templo Mayor (D-108): the plan stands, its top storey — the king's chamber up the gallery, the
      // top of the terraces up the double stair — at the form's height, and there the places of the rite, each one the body takes
      // (a wonder whose chamber or whose top the plan puts elsewhere than the form has it: the body would walk in the stone, or
      // in the air over the shrines)
      const k = A.piramide ? 'piramide' : 'mayor', top = A.piramide ? A.piramide.yK : A.mayor.H;
      const what = A.piramide ? 'a câmara do rei' : 'o alto do templo', where = A.piramide ? 'na câmara do rei' : 'no alto do templo';
      if (!p || !p.ok) { add('monumental', 1, `${b.type}#${b.id} (${b.style}, ${b.w} casas): a planta da maravilha não se arma (${p ? p.errs.slice(0, 2).join('; ') : 'sem planta'})`); continue; }
      const l1 = p.levels.find(l => l.lv === 1);
      if (!l1 || Math.abs(l1.y - top) > 0.01) { add('monumental', 1, `${b.type}#${b.id} (${b.style}): ${what} a ${l1 ? l1.y.toFixed(2) : '—'} m na planta e a ${top.toFixed(2)} m na forma — o corpo andaria noutro chão que o visto`); continue; }
      for (const use in RITE[k]) {
        const got = (p.marks || []).filter(M => M.lv === 1 && M.use === use).reduce((n, M) => n + M.pts.filter(q => q.ok).length, 0);
        if (got < RITE[k][use]) add('monumental', 2, `${b.type}#${b.id} (${b.style}): ${got} lugares de ${use} ${where} que o corpo toma (${RITE[k][use]} ao menos)`);
      }
    }
  });
})();
  // ---- qa/poder-inv.js ----
// poder-inv: as regras do verificador para os degraus maiores dos prédios de poder, fé e convívio (D-106, a Arquitetura
// Monumental; o especialista M2) — carregado depois do qa/qa.js (QA.more), como o escala-inv.js; o líder o junta
// (qa/junta-inv.js). Lê o prédio e o seu registro e pergunta ao G.Forma e ao G.Interiors (nenhuma pergunta muda o mundo).
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const In = G.Interiors, Fo = G.Forma; if (!In || !In.riskOf || !Fo) return;
    for (const b of s.buildings.values()) {
      if (b.type === 'ruin' || !b.ip || !G.BDEF[b.type] || b.w === G.BDEF[b.type].w) continue;
      // ---- the palace and the temple of a bigger step are laid out by their form — the risk the god paints (forma-poder.js) —:
      // the record in the form's family (the risk's: forma.palacio, forma.templo), never in a recipe's (another building than the
      // one drawn: the body would walk other walls; L-510, a record of ten given a recipe's family where the catalogue answered
      // with the classic size's row). A type with no form — the tavern, the house — has its bigger steps' family (stepFam: the
      // inn's, the rich house's): the record of such a step in it, never in a recipe's of the classic lot
      const st = b.style || 'classico'; let fam = null;
      if (Fo.has(b.type, st, b.w)) { const R = In.riskOf(Fo.of(b.type, st, b.w)); if (R) fam = R.fam || 'forma.palacio'; }
      if (!fam && In.TYPES[b.type] && In.TYPES[b.type].stepFam) fam = In.TYPES[b.type].stepFam;
      if (!fam) continue;
      if (b.ip.f !== fam) add('poder', 2, `${b.type}#${b.id} (${st}, ${b.w} casas): a planta da família ${b.ip.f}, não a do degrau (${fam}) — o corpo andaria noutro prédio que o desenhado`);
    }
  });
})();
  // ---- qa/saber-inv.js ----
// saber-inv: as regras do verificador para os degraus maiores do saber e do governo da cidade (D-192, os Bairros Vivos; o
// agente B) — a grande biblioteca. Carregado depois do qa/qa.js (QA.more), como o poder-inv.js; o líder o junta
// (qa/junta-inv.js). Lê o prédio, o livro do dia dele e a tabela dos lugares da planta (nenhuma pergunta muda o mundo: a
// planta é função do registro, e a tabela dela fica na memória do motor das plantas, fora do save).
(function () {
  if (!window.QA || !QA.more) return;
  QA.saber = function (add, s) {
    const In = G.Interiors, Bi = G.Biblioteca, E = G.Eco; if (!In || !In.table || !Bi || !Bi.copistas || !E) return;
    for (const b of s.buildings.values()) {
      if (b.type !== 'biblioteca' || !b.built || !b.ip || !In.TYPES[b.ip.t] || b.ip.t !== b.type) continue;
      const t = In.table(b); if (!t || !t.byUse) continue; // (a plan that is not laid out: the interiors' own rule says so)
      const n = use => (t.byUse.get(use) || []).filter(e => e.ok).length;
      // ---- the hands the library employs have each a desk in its plan: the grand library's three copyists (E.jobsOf) —
      // the plan's own rule only asks for the type's one (BDEF.jobs)
      const j = E.jobsOf(b); const desks = n('escrever');
      if (j && j.n > desks) add('saber', 2, `biblioteca#${b.id} (${b.style || 'classico'}, ${b.w} casas): emprega ${j.n} copistas e a planta só tem ${desks} mesas de escriba`);
      // ---- nobody reads standing: the readers of the book of the day are no more than the places of reading of the plan
      // (G.Biblioteca asks In.freePlace before each one comes in)
      const q = b.livros && b.livros.quem ? Object.keys(b.livros.quem).length : 0; const seats = n('ler');
      if (q > seats) add('saber', 2, `biblioteca#${b.id}: ${q} lendo e a planta só tem ${seats} lugares de ler`);
      // ---- a grand library has what its step promises: twice the readers of the biggest classic one, the three desks
      if (Bi.grande(b) && In.GRANDE_BIBLIOTECA && (seats < In.GRANDE_BIBLIOTECA.ler || desks < In.GRANDE_BIBLIOTECA.escribas)) add('saber', 2, `biblioteca#${b.id} (${b.style || 'classico'}): a grande biblioteca com ${seats} lugares de ler e ${desks} mesas de escriba (o degrau: ${In.GRANDE_BIBLIOTECA.ler} e ${In.GRANDE_BIBLIOTECA.escribas})`);
    }
  };
  QA.more.push(QA.saber); // (by its name too, for the proofs that ask this rule alone: qa/saber.js)
})();
  // ---- qa/bairro-inv.js ----
// bairro-inv: as regras do verificador para a vida do bairro (Bairros Vivos) — carregado depois do qa/qa.js (QA.more), como
// os outros; o qa/junta-inv.js o copia para dentro do qa.js. Lê o mundo e pergunta ao G.Urban (nenhuma pergunta muda o mundo:
// G.Urban.at só refaz o índice dele, que não vai no save).
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const U = G.Urban; if (!U || !U.KEYS) return;
    const fin = Number.isFinite; const NC = Math.ceil(G.N / U.C); const KEY = {}; for (const k of U.KEYS) KEY[k] = 1;
    const VIDA = {}; for (const k of U.VIDA) VIDA[k] = 1; const ORDER = Object.keys(U.TAGS);
    // ---- the day's counts: by patch of ground, of known kinds, never negative
    const acc = s.urbAcc;
    if (acc !== undefined && (!acc || typeof acc !== 'object' || Array.isArray(acc))) add('bairro', 1, 'as contagens do dia (S.urbAcc) não são um registro');
    else for (const c in acc || {}) {
      const e = acc[c]; if (!/^\d+$/.test(c) || +c >= NC * NC || !e || typeof e !== 'object') { add('bairro', 1, `contagem do dia num chão inválido (${c})`); break; }
      if (!fin(e.d) || e.d > s.day) add('bairro', 2, `contagem do dia no chão ${c}: dia ${e.d}`);
      for (const k in e) if (k !== 'd' && (!(KEY[k] || /^m:[a-z]+$/.test(k)) || !fin(e[k]) || e[k] <= 0)) { add('bairro', 2, `contagem do dia no chão ${c}: «${k}» = ${e[k]}`); break; }
    }
    // ---- each quarter, and each town's whole
    for (const st of s.settlements.values()) {
      const u = st.urb; if (!u) continue; const w = u.w;
      if (w) {
        if (!w.whole || w.set !== st.id) add('bairro', 2, `${st.name}: o todo da cidade não é dela`);
        if (!Array.isArray(w.cells) || w.cells.some(c => !Number.isInteger(c) || c < 0 || c >= NC * NC) || new Set(w.cells).size !== w.cells.length) add('bairro', 1, `${st.name}: o chão do todo da cidade é inválido`);
      }
      const ground = w && Array.isArray(w.cells) ? new Set(w.cells) : null;
      for (const q of (w ? [w] : []).concat(Array.isArray(u.d) ? u.d : [])) {
        const nm = q.whole ? `${st.name} (o todo)` : `${st.name} / ${q.name}`;
        if (q.vida !== undefined) {
          if (!q.vida || typeof q.vida !== 'object') { add('bairro', 1, `${nm}: a vida não é um registro`); continue; }
          for (const k in q.vida) { const x = q.vida[k]; if (!VIDA[k] || !fin(x) || x < 0 || ((k === 'rica' || k === 'pobre' || k === 'vazia') && x > 1.0005)) { add('bairro', 2, `${nm}: vida «${k}» = ${x}`); break; } }
          if (!Number.isInteger(q.dias) || q.dias < 1) add('bairro', 2, `${nm}: com vida e ${q.dias} dias contados`);
        }
        for (const k in q.ult || {}) if (!KEY[k] || !fin(q.ult[k]) || q.ult[k] > s.day) { add('bairro', 2, `${nm}: o último dia de «${k}» é ${q.ult[k]}`); break; }
        for (const g in q.luto || {}) if (!fin(q.luto[g]) || q.luto[g] < 0) { add('bairro', 2, `${nm}: luto «${g}» = ${q.luto[g]}`); break; }
        // ---- the profiles: known, each once, in their order; the patience counted in whole days below the four
        const tags = q.tags;
        // (a quarter that lost its ground is fading — six days, then it goes —: nothing is counted on it meanwhile, and its
        // profiles stay as they were)
        const fading = !q.whole && !(Array.isArray(q.cells) && q.cells.length);
        if (tags !== undefined) {
          if (!Array.isArray(tags) || tags.some(id => !U.TAGS[id]) || new Set(tags).size !== tags.length) { add('bairro', 1, `${nm}: perfis inválidos (${JSON.stringify(tags)})`); continue; }
          if (tags.some((id, i) => i && ORDER.indexOf(id) < ORDER.indexOf(tags[i - 1]))) add('bairro', 3, `${nm}: perfis fora de ordem (${tags.join(', ')})`);
          for (const id in q.tp || {}) if (!U.TAGS[id] || !Number.isInteger(q.tp[id]) || q.tp[id] < 1 || q.tp[id] >= U.PATIENCE) { add('bairro', 2, `${nm}: a paciência de «${id}» é ${q.tp[id]}`); break; }
          // ---- the profile agrees with the life: one held below its mark to go, or missing above its mark to come, is
          // counting its days (no profile is kept or denied against what happens, but for the patience)
          if (q.vida && (q.dias || 0) >= U.YOUNG && !fading) for (const id of ORDER) {
            const T = U.TAGS[id]; if (!T.k) continue; const has = tags.includes(id); const x = q.vida[T.k] || 0; const homes = (q._st || {}).homes;
            if (T.homes && homes !== undefined && homes < T.homes) { if (has && !(q.tp || {})[id]) add('bairro', 3, `${nm}: «${T.name}» com ${homes} casas, sem contar os dias para sair`); continue; }
            if (T.homes && homes === undefined) continue; // (a town just loaded: its look not made again yet)
            if (has && x < U.mark(q, id, true) - 1e-9 && !(q.tp || {})[id]) add('bairro', 3, `${nm}: «${T.name}» com ${T.k} ${x} (sai abaixo de ${U.mark(q, id, true)}), sem contar os dias`);
            if (!has && x >= U.mark(q, id, false) && !(q.tp || {})[id]) add('bairro', 3, `${nm}: sem «${T.name}» com ${T.k} ${x} (entra em ${U.mark(q, id, false)}), sem contar os dias`);
          }
        } else if (q.vida && (q.dias || 0) >= U.YOUNG && !fading) add('bairro', 3, `${nm}: com ${q.dias} dias de vida e sem lista de perfis`);
        // ---- a quarter's ground is the town's; and who asks by the ground gets this quarter
        if (!q.whole && ground && Array.isArray(q.cells) && q.cells.length && (q.dias || 0) >= 1) {
          const out = q.cells.filter(c => !ground.has(c)); if (out.length) add('bairro', 3, `${nm}: ${out.length} pedaço(s) de chão fora do chão da cidade`);
          const c = q.cells[0]; const [cx, cy] = U.cellXY(c); const at = U.at(cx + 1, cy + 1);
          if (at !== q && !(at && !at.whole && at.set !== q.set)) add('bairro', 2, `${nm}: quem pergunta pelo chão ${c} recebe ${at ? (at.whole ? 'o todo da cidade' : at.name) : 'nada'} (o índice está velho)`);
        }
      }
    }
    // ---- the memory of the towns that ended
    const past = s.urbPast;
    if (past !== undefined) {
      if (!Array.isArray(past)) add('bairro', 1, 'a memória das cidades que acabaram não é uma lista');
      else for (const p of past) if (!p || typeof p.name !== 'string' || !p.name || typeof p.town !== 'string' || !Array.isArray(p.cells) || !Array.isArray(p.hist) || !(p.ended <= s.day)) { add('bairro', 2, `memória de bairro inválida (${p && p.name})`); break; }
    }
  });
})();
  // ---- qa/som-inv.js ----
// som-inv: as regras do verificador para o que se ouve (Bairros Vivos, D-166, D-167) — carregado depois do qa/qa.js (QA.more),
// como os outros; o qa/junta-inv.js o copia para dentro do qa.js. O som não guarda nada no mundo: o que se confere é a cena
// (G.Audio.scene, pura — perguntar não muda nada) no meio de cada cidade: toda fonte tem dono vivo, os números são números, e
// o fundo do bairro não soa sem mãos; e a tabela gesto→som cobre todo gesto de G.Act.ANIM. E a sala (P9, D-780 a D-786): com o
// ouvido dentro de cada taverna aberta dessas cidades, o burburinho só de quem conversa agora, o fogo só aceso, a chuva no telhado só
// com chuva, a porta só com quem passa, cada som contínuo da sala dela, e o eco em números de uma sala.
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const A = G.Audio; if (!A || !A.scene || !A.earOf || !G.Act || !G.Act.ANIM) return;
    const fin = Number.isFinite;
    // ---- the table: every gesture of the activities has its line, every line's sound is in the library
    const none = A.semLinha(); if (none.length) add('som', 3, `gesto sem linha na tabela gesto→som (G.Audio.GESTO): ${none.slice(0, 6).join(', ')}`);
    const lib = new Set(A.sons ? A.sons() : []);
    if (lib.size) for (const k in A.GESTO) { const L = A.GESTO[k]; if (L.s ? !lib.has(L.s) : !L.por) { add('som', 3, `a linha do gesto «${k}» não tem som da biblioteca nem silêncio dito`); break; } }
    // ---- the scene in the middle of each town (the biggest twelve): every source of something alive, every number a number
    const sets = [...s.settlements.values()].sort((a, b) => G.Village.pop(b.id) - G.Village.pop(a.id) || a.id - b.id).slice(0, 12);
    for (const st of sets) {
      const c = A.scene(A.earOf({ x: st.cx, y: st.cy, yaw: 0, r: 20 })); if (!c) continue;
      for (const f of c.fontes) {
        const de = f.de || {}; let why = '';
        if (de.v !== undefined) { const v = s.villagers.get(de.v); if (!v) why = 'de ninguém'; else if (v.sleeping) why = 'de quem dorme'; else if (f.tipo === 'ocio') { const oc = A.ocioSom ? A.ocioSom(v) : null; if (v.act || v.moving || !oc || oc.s !== f.s) why = 'de uma coisinha do ócio que não está acontecendo'; } else if (f.tipo === 'passos' || f.tipo === 'porta') { if (!(G.Interiors && G.Interiors.passage(v)) && !(s.avatar && s.avatar.id === v.id)) why = 'de quem não está passando'; } else if (f.tipo === 'sala' || f.tipo === 'corte') { if (v.inside !== de.b) why = 'de quem não está nessa sala'; } else if (f.tipo === 'soluco') { if (!(A.ebrioDe(v) >= A.SOLUCO)) why = 'o soluço de quem não bebeu'; } else if (f.tipo === 'coro') { if (!(f.n >= 2) || (f.quem || []).some(id => { const p = s.villagers.get(id); return !p || !A.CORO[p.act]; })) why = 'o coro de quem não grita'; } else if (f.tipo !== 'luta' && !v.act) why = 'de quem não faz nada'; } // (the little thing of the idle that sounds is its owner's doing: the one the scheduler gives now, 22c D-610)
        if (!why && de.op) { const op = G.Act.get(de.op); if (!op || !G.Act.live(op)) why = 'de uma operação que não está viva'; }
        if (!why && de.b && !s.buildings.has(de.b)) why = 'de um prédio que não existe';
        if (!why && de.navio !== undefined && !s.ships.some(x => x.id === de.navio && x.moving)) why = 'de um navio parado ou que não existe';
        if (!why && de.bicho !== undefined) { const a = s.animals.get(de.bicho); if (!a || a.dead) why = 'de um bicho morto ou que não existe'; }
        if (!why && de.v === undefined && !de.b && de.navio === undefined && de.bicho === undefined) why = 'sem dono';
        if (why) { add('som', 3, `${st.name}: uma fonte de som (${f.tipo} «${f.s}») ${why}`); break; }
        if (!fin(f.gain) || f.gain <= 0 || f.gain > 1 || !fin(f.pan) || f.pan < -1 || f.pan > 1 || (f.muf !== 0 && f.muf !== 1) || !fin(f.x) || !fin(f.y) || (lib.size && !lib.has(f.s))) { add('som', 3, `${st.name}: uma fonte de som com número ou som inválido (${f.tipo} «${f.s}», ganho ${f.gain}, pan ${f.pan}, abafado ${f.muf})`); break; }
      }
      // ---- the quarter's bed: each weight between nothing and all, and nothing with no hands at that work
      const F = c.fundo; if (!F) continue;
      for (const k of A.FAMS) {
        const w = F.w[k], h = F.h[k];
        if (!fin(w) || w < 0 || w > 1 || !fin(h) || h < 0 || h > 1) { add('som', 3, `${st.name}: o fundo do bairro «${k}» com peso ${w} e hábito ${h}`); break; }
        if (w > 0 && !(F.maos[k] > 0)) { add('som', 3, `${st.name}: o fundo do bairro soa a «${k}» (peso ${w}) sem mãos nesse trabalho`); break; }
      }
      const m = c.musica; if (!m || !Array.isArray(m.notas) || m.notas.length < 10 || m.notas.some(x => !fin(x) || x <= 0)) add('som', 3, `${st.name}: a música do chão sem escala`);
    }
    // ---- the building of rooms (A4, D-1110 to D-1117): an ear in every air of the seats of those towns (the first three with a plan made) — the
    // echo of that room and not the building's, the court open and with no tail, every number a number, every sound that comes by a door
    // by a door of that building; and no source refused at the waves' door (A.salaDe)
    { const In = G.Interiors; let n = 0; const perto = new Set(sets.map(x => x.id));
      if (In && In.ready && A.mapaDe) for (const b of s.buildings.values()) {
        if (n >= 3 || !b.built || !b.ip || !perto.has(b.set) || !/^(paco|palacio|grande_palacio|palacio_colossal)$/.test(b.type) || !In.ready(b) || !In.tableReady(b)) continue; const M = A.mapaDe(b); if (!M || M.unica >= 0) continue; n++; let why = '';
        for (const z of M.salas) {
          const c = A.scene(A.earOf({ x: b.x + (z.r[0] + z.r[2]) / 8, y: b.y + (z.r[1] + z.r[3]) / 8, yaw: 0, inside: b.id, lv: z.lv })), E = c && c.sala && c.sala.eco; if (!E) { why = `a sala «${z.fn}» sem eco`; break; }
          const Z = M.salas[E.sala]; if (!Z || Z.lv !== z.lv) { why = `o ouvido na sala «${z.fn}» ouve o eco de «${E.fn}»`; break; }
          if (Z.aberta ? E.rt !== 0 || !E.aberto : !fin(E.rt) || E.rt < 0.25 || E.rt > 2) { why = `«${Z.fn}» com ${E.rt} s de eco`; break; }
          if (Z.aberta) { const muro = E.muros && E.muros.some(m => m[1] > 0); if (!fin(E.mix) || E.mix < 0 || E.mix > 0.4 || (E.mix > 0 && !muro)) { why = `«${Z.fn}», a céu aberto, responde ${E.mix} ${muro ? 'com as paredes que tem' : 'sem parede nenhuma'}`; break; } } else if (!(E.mix > 0 && E.mix <= 0.85)) { why = `«${Z.fn}» com ${E.mix} de eco`; break; }
          if ( !fin(E.h) || E.h < 2 || !E.dim || !(E.dim[0] > 0) || !fin(E.tom)) { why = `«${Z.fn}» com um eco sem número`; break; }
          const bad = c.fontes.find(f => (f.abafa !== undefined && !(f.abafa >= 0 && f.abafa <= 1)) || (f.umido !== undefined && !(f.umido > 0 && f.umido <= 2)) || (f.via !== undefined && f.via >= 0 && !M.P.doors[f.via]) || (f.sala && f.sala !== b.id) || !(f.gain > 0 && f.gain <= 1) || !(f.pan >= -1 && f.pan <= 1)); if (bad) { why = `em «${Z.fn}», «${bad.s}» chega sem caminho ou sem número`; break; }
          if (Z.aberta && c.fontes.some(f => f.tipo === 'chuva')) { why = 'chuva num telhado que o pátio não tem'; break; }
        }
        if (why) add('som', 3, `o prédio #${b.id} (${b.type}): ${why}`);
      }
      const er = Object.keys(A.salaErr || {}); if (er.length) add('som', 3, `a porta das salas (G.Audio.salaDe) recusou: ${er.slice(0, 4).join(', ')}`); }
    // ---- the room (P9, D-780 to D-786): an ear inside each open tavern of those towns — the talk only of who talks there now, the fire
    // only lit, the rain on the roof only with rain over it, the door only with someone passing, each bed of the room of the room, and
    // its echo in numbers a room can have
    const In = G.Interiors, At = G.Atmos, T = G.Taverna; if (!In || !In.ready || !At || !T || !A.ecoDe) return;
    const towns = new Set(sets.map(x => x.id));
    for (const b of s.buildings.values()) {
      if (b.type !== 'taverna' || !b.built || !towns.has(b.set) || !b.ip || !In.ready(b) || !In.tableReady(b) || !T.aberta(b)) continue;
      const c = A.scene(A.earOf({ x: b.x + (b.w || 1) / 2, y: b.y + (b.h || 1) / 2, yaw: 0, inside: b.id })); if (!c || !c.sala) { add('som', 3, `a taverna #${b.id}: o ouvido dentro dela sem a sala`); continue; }
      const quem = [...s.villagers.values()].filter(v => v.inside === b.id && !v.sleeping); const fala = quem.filter(v => A.falando(v)).length;
      const mine = c.fontes.filter(f => (f.de && f.de.b === b.id) || f.sala === b.id); const mu = mine.find(f => f.s === 'murmur');
      let why = '';
      if ((fala >= 2) !== !!mu || (mu && mu.fala !== fala)) why = `${fala} conversando e o burburinho ${mu ? 'de ' + mu.fala : 'nenhum'}`;
      else if (!!At.fire(b) !== mine.some(f => f.tipo === 'fogo')) why = `o fogo ${At.fire(b) ? 'aceso e calado' : 'apagado e crepitando'}`;
      else if (mine.some(f => f.tipo === 'chuva') && !(c.sala.chuva > 0.02)) why = 'chuva no telhado sem chuva';
      else if (mine.some(f => f.tipo === 'porta') && !quem.some(v => In.passage(v))) why = 'a porta soa sem ninguém passando';
      else if (mine.some(f => f.q === 'leito' && !(f.de && f.de.b === b.id))) why = 'um som contínuo da sala que não é dela';
      const E = c.sala.eco; if (!why && E && (!fin(E.rt) || E.rt < 0.3 || E.rt > 1.6 || !fin(E.mix) || E.mix < 0.15 || E.mix > 0.45 || !fin(E.pre) || E.pre <= 0)) why = `o eco da sala fora do que uma sala tem (${E.rt} s, ${E.mix})`;
      if (why) { add('som', 3, `a taverna #${b.id}: ${why}`); break; }
    }
  });
})();
  // ---- qa/sabe-inv.js ----
// sabe-inv: as regras do verificador para o que o personagem sabe (Bairros Vivos, BV-6: D-170) — carregado depois do qa/qa.js
// (QA.more / QA.canonMore), como os outros; o qa/junta-inv.js o copia para dentro do qa.js. Só lê o mundo. O registro do que
// uma pessoa viveu nas mãos do deus (v.ken: p, quem conheceu de frente; q, os bairros e as cidades onde os pés estiveram —
// [chave, o dia da primeira vez, 1 quando alguém do lugar disse o nome]; um bairro pelo id, uma cidade por menos o id) é
// pequeno, é da pessoa, vai no save com ela, e só o possess.js escreve.
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const K = G.Possess && G.Possess.knows; const PM = K ? K.P_MAX : 40, QM = K ? K.Q_MAX : 16;
    for (const v of s.villagers.values()) {
      const k = v.ken; if (k === undefined) continue; const nm = `${v.name}#${v.id}`;
      if (!k || typeof k !== 'object' || !Array.isArray(k.p) || !Array.isArray(k.q)) { add('sabe', 1, `${nm}: o registro do que sabe não é um registro`, v.id); continue; }
      // ---- small: a few people, a few places
      if (k.p.length > PM || k.q.length > QM) add('sabe', 2, `${nm}: o registro do que sabe cresceu demais (${k.p.length} pessoas, ${k.q.length} lugares)`, v.id);
      // ---- the people met: ids of the world, each once, never oneself
      if (k.p.some(id => !Number.isInteger(id) || id <= 0 || id >= s.nextId) || new Set(k.p).size !== k.p.length) add('sabe', 2, `${nm}: a lista de quem conheceu é inválida (${JSON.stringify(k.p).slice(0, 80)})`, v.id);
      else if (k.p.includes(v.id)) add('sabe', 3, `${nm}: está na própria lista de quem conheceu`, v.id);
      // ---- the places: [key, the day of the first time — never a day to come —, told 0 or 1], each key once
      const bad = k.q.find(e => !Array.isArray(e) || !Number.isInteger(e[0]) || e[0] === 0 || !Number.isFinite(e[1]) || e[1] > s.day || (e[2] !== 0 && e[2] !== 1));
      if (bad !== undefined) add('sabe', 2, `${nm}: um lugar do registro é inválido (${JSON.stringify(bad)}, hoje é o dia ${s.day})`, v.id);
      else if (new Set(k.q.map(e => e[0])).size !== k.q.length) add('sabe', 3, `${nm}: o mesmo lugar duas vezes no registro`, v.id);
      // ---- a meeting is of two: whom one met has them too (while the other's list has room, and the other is alive)
      if (Array.isArray(k.p)) for (const id of k.p) {
        const o = s.villagers.get(id); if (!o) continue; const ko = o.ken; const lo = ko && Array.isArray(ko.p) ? ko.p : null;
        if (!(lo && (lo.includes(v.id) || lo.length >= PM))) { add('sabe', 3, `${nm}: conheceu ${o.name}#${o.id}, que não o tem entre os que conheceu`, v.id); break; }
      }
    }
  });
  // (the record goes in the save with its person: the canonical state carries it, so a round trip that loses it is seen —
  // and so is a screen that wrote it)
  QA.canonMore.push(['sabe', () => (G.S ? [...G.S.villagers.values()].filter(v => v.ken && typeof v.ken === 'object').sort((a, b) => a.id - b.id).map(v => [v.id, (v.ken.p || []).join('.'), (v.ken.q || []).map(e => (Array.isArray(e) ? e.join(':') : '?')).join('.')]) : null)]);
})();
  // ---- qa/atmos-inv.js ----
// atmos-inv: as regras do verificador para «o que se vê» (Bairros Vivos, BV-4 — D-162 a D-165). O G.Atmos só lê o mundo; estas
// regras conferem, a cada olhada do verificador, que o que ele responde tem a causa que diz ter — contada aqui de novo, direto
// dos campos do mundo (as operações, quem está dentro de cada prédio), nunca pelo próprio G.Atmos:
//   · um telhado só fuma com fogo de verdade embaixo (uma fornada com lenha ardendo, a forja quente com alguém acordado nela,
//     a fornalha dos banhos, a taverna aberta, gente acordada junto ao fogo da casa) — e com esse fogo, fuma;
//   · uma janela só está acesa com gente acordada dentro, e com gente acordada dentro está;
//   · em volta de uma casa vazia não há nada, e a lenha só na casa de um lenhador;
//   · a roupa de cada um diz o grupo que o mundo lhe dá (v.grp), e o frio só em quem está na rua;
//   · quem o mundo tem bêbado cambaleia, e só ele.
// Uma resposta guardada de um instante para o outro (o censo do G.Atmos vale por um instante do mundo) apareceria aqui como
// fumaça sem fogo. Carregado depois do qa/qa.js (QA.more); o junta-inv.js o leva para dentro do qa.js.
(function () {
  if (!window.QA || !QA.more) return;
  const EPS = 1e-6;
  const housing = b => !!(b && G.BDEF[b.type] && G.BDEF[b.type].housing);
  const lodges = b => !!b && G.Village.bedsOf(b) > 0; // (a house, or the seat of who rules: the kitchen and the hearth of a household — T-931)
  QA.more.push(function (add, s) {
    const At = G.Atmos, A = G.Act; if (!At || !A) return;
    // who is inside each building, awake, at the house's fire, cooking; who lives in each house — the checker's own count
    const ins = new Map(), homes = new Map();
    for (const v of s.villagers.values()) {
      if (v.inside > 0) { let e = ins.get(v.inside); if (!e) ins.set(v.inside, e = { n: 0, awake: 0, cook: 0, hearth: 0 }); e.n++; if (!v.sleeping) { e.awake++; const t = v.task; if (t && t.type === 'lar' && t.st >= 2 && t.home === v.inside) { if (t.what === 'cozinhar') e.cook++; else if (t.what !== 'acamado') e.hearth++; } } }
      if (v.home > 0) { let h = homes.get(v.home); if (!h) homes.set(v.home, h = { res: 0, cut: 0 }); h.res++; if ((v.roleBack || v.role) === 'lenhador' && v.age >= 14 && !v.captive) h.cut++; }
    }
    // the fires of the trades and of the services, by building — from the operations themselves
    const fire = new Map();
    for (const op of A.all()) {
      if (!A.live(op)) continue; const d = op.data || {};
      if (op.def === 'oficio') {
        const t = G.Oficio && G.Oficio.DEFS[d.of]; const R = t && t.rx[d.p]; const st = R && R.st[d.s]; if (!st) continue;
        if (st.kind === 'fogo' && d.calor > EPS) fire.set(op.at, 'fornada');
        else if (st.kind === 'mao' && st.kiln && op.st === 'on' && R.st[d.s - 1] && R.st[d.s - 1].kind === 'fogo' && ins.get(op.at) && ins.get(op.at).awake > 0 && fire.get(op.at) !== 'fornada') fire.set(op.at, 'forja');
      } else if (op.def === 'termas') { if (d.calor > EPS) fire.set(op.at, 'fornalha'); }
      else if (op.def === 'taverna') { const b = s.buildings.get(op.at); if (b && op.st === 'on' && G.Taverna && G.Taverna.inHours(b) && G.Depot.get('b:' + b.id, 'wood') > 0.02) fire.set(op.at, 'taverna'); } // (with the wood it bought: L-2428)
    }
    let nf = 0, nl = 0, na = 0;
    for (const b of s.buildings.values()) {
      if (!b.built || b.type === 'ruin') { if (At.fire(b) || At.lit(b)) add('atmos', 2, `${b.type}#${b.id} ${b.built ? 'em ruína' : 'em obra'} com fogo ou janela acesa`, b.id); continue; }
      const dark = !!(G.Fest && G.Fest.darkB && G.Fest.darkB(b)); const e = ins.get(b.id);
      const want = dark ? null : b.type === 'campfire' ? 'fogueira' : b.type === 'banhos' || b.type === 'taverna' ? fire.get(b.id) || null : fire.get(b.id) || (lodges(b) && e ? (e.cook ? 'cozinha' : e.hearth ? 'lareira' : null) : null);
      const got = At.fire(b); const why = got ? got.why : null;
      if (why !== want && nf++ < 3) add('atmos', 2, !want ? `${b.type}#${b.id} fumando (${why}) sem fogo nenhum embaixo` : !why ? `${b.type}#${b.id} com fogo de verdade (${want}) e sem fumaça` : `${b.type}#${b.id} fumando por «${why}» quando o fogo embaixo é «${want}»`, b.id);
      const lit = !dark && !!e && e.awake > 0;
      if (At.lit(b) !== lit && nl++ < 3) add('atmos', 2, lit ? `${b.type}#${b.id} com ${e.awake} acordado(s) dentro e a janela apagada` : `${b.type}#${b.id} com a janela acesa sem ninguém acordado dentro`, b.id);
      if (housing(b)) { const h = homes.get(b.id); const a = At.about(b);
        if ((!h || !h.res) && (a.wood || a.cask || a.bench || a.wash || a.roles.length) && na++ < 3) add('atmos', 3, `${b.type}#${b.id} vazia com coisas em volta (${JSON.stringify({ lenha: a.wood, barril: a.cask, banco: a.bench, varal: a.wash })})`, b.id);
        if (a.wood && !(h && h.cut) && na++ < 3) add('atmos', 3, `${b.type}#${b.id} com lenha em volta sem lenhador na casa`, b.id); }
    }
    // the clothes say the standing the world gives, the cold only out of doors; the drunk weave, and only they
    let nd = 0;
    for (const v of s.villagers.values()) {
      const D = At.dress(v); const want = v.captive || v.age < 16 ? '' : (v.grp || 'povo');
      if (D.grp !== want && nd++ < 3) add('atmos', 3, `${v.name}#${v.id} é d${want ? 'o grupo ' + want : 'e nenhum grupo'} e veste-se como ${D.grp || 'nenhum'}`, v.id);
      if (D.cold && (v.inside || v.aboard) && nd++ < 3) add('atmos', 3, `${v.name}#${v.id} agasalhado para o frio da rua dentro de ${v.inside ? 'casa' : 'um navio'}`, v.id);
      // (the drink in the blood, past one's merry mark — G.Ebrio, T2: one truth with the look)
      { const dk = !!(G.Ebrio && G.Ebrio.alegre(v)); if ((At.drunk(v) > 0) !== dk && nd++ < 3) add('atmos', 3, `${v.name}#${v.id} ${dk ? 'bêbado sem cambalear' : 'cambaleando sem ter bebido'}`, v.id); }
    }
  });
})();
  // ---- qa/quintal-inv.js ----
// quintal-inv: as regras do verificador para o quintal — o que há em volta de um prédio desenhado de perto (Bairros Vivos,
// D-186; ao lado das regras de «o que se vê», qa/atmos-inv.js):
//   · o que o prédio tem pelo mundo está desenhado, onde o desenho tem lugar (S3): a casa habitada algo, a do lenhador a lenha,
//     a que guarda bebida o barril, a taverna com o que servir os barris, a olaria com peças cruas os potes;
//   · nada desenhado sem causa (S3): lenha sem lenhador, barril sem bebida, coisas de um ofício que não mora ali, barris de
//     prateleira vazia, potes sem nada cru, coisa em casa vazia;
//   · nenhuma coisa onde não pode (S3): fora do lote, dentro de uma parede, em chão que se anda, na soleira ou nos degraus de
//     uma porta, na frente de uma porta, sobre uma janela, uma em cima da outra.
// O que o prédio tem é contado aqui de novo dos campos do mundo (quem mora, os ofícios, os bens da casa, a prateleira, as peças
// cruas das fornadas); o que está desenhado é perguntado ao desenho (Props3D.pieces: o prédio desenhado de novo, a caixa de
// cada coisa no lote); onde uma coisa pode ficar é contado da casca e do mapa do mundo, nunca das faixas do Props3D. As regras
// são QA.yard(lista) — as provas dão o mundo inteiro (qa/quintal.js) —; o verificador olha a dúzia de prédios mais perto do
// corpo, onde o 3D está feito: sem ele, ou sem corpo, nada. Carregado depois do qa/qa.js (QA.more); o junta-inv.js o leva
// para dentro do qa.js.
(function () {
  if (!window.QA || !QA.more) return;
  const housing = b => !!(b && G.BDEF[b.type] && G.BDEF[b.type].housing);
  // ------------------------------ the yard: what lies about a building drawn near (D-186) ------------------------------
  // (what a building has is counted here again from the world's own fields; what is drawn is asked of the drawing — Props3D.pieces:
  // the building drawn again with what lies about it, each piece's box on its lot; where a piece may be is reckoned from the
  // shell and the world's map, never from Props3D's own strips)
  const DRINK = ['vinho', 'mel', 'cerveja', 'pulque', 'azeite', 'oleo'], POUR = ['vinho', 'mel', 'cerveja', 'pulque'];
  const TRADES = { pescador: 1, cacador: 1, guerreiro: 1, arqueiro: 1, tecelao: 1, agricultor: 1, coletor: 1, vinhateiro: 1 };
  QA.yard = function (list) {
    const P3 = G.Props3D, B3 = G.Build3D, Sp = G.Space, s = G.S, A = G.Act; const out = []; if (!P3 || !P3.made || !P3.made() || !A) return out;
    const L = Sp.TILE; const homes = new Map();
    for (const v of s.villagers.values()) if (v.home > 0) { let h = homes.get(v.home); if (!h) homes.set(v.home, h = { res: 0, roles: new Set() }); h.res++; if ((v.roleBack || v.role) && v.age >= 14 && !v.captive) h.roles.add(v.roleBack || v.role); }
    const cru = new Map(); for (const op of A.all()) if (op.def === 'oficio' && A.live(op) && op.data && op.data.cru > 0) cru.set(op.at, (cru.get(op.at) || 0) + op.data.cru);
    const q0 = G.Realm && G.Realm.Q ? G.Realm.Q() : null; const whole = !q0 || q0.props === undefined || q0.props >= 1; // (the preset draws all of the decoration)
    for (const b of list) {
      if (!b || !b.built || b.type === 'ruin') continue; const house = housing(b); if (!house && b.type !== 'taverna' && b.type !== 'olaria') continue;
      const pcs = P3.pieces(b); const T = pcs.map(p => p.thing).filter(Boolean); const tag = `${b.type}#${b.id}`; const I = b.inv || {};
      const h = house ? homes.get(b.id) : null; const res = h ? h.res : 0; const roles = h ? h.roles : new Set();
      const drink = DRINK.filter(k => (I[k] || 0) >= 1).length, pour = POUR.reduce((a, k) => a + (I[k] || 0), 0), raw = cru.get(b.id) || 0;
      // drawn with no cause in the world
      if (house && !res && pcs.length) out.push([3, `${tag} vazia com ${pcs.length} coisa(s) desenhada(s) em volta`, b.id]);
      if (T.includes('lenha') && !roles.has('lenhador')) out.push([3, `${tag} com lenha desenhada sem lenhador na casa`, b.id]);
      if (T.includes('barril') && !drink) out.push([3, `${tag} com barril desenhado sem bebida nem óleo na casa`, b.id]);
      for (const t of T) if (TRADES[t] && !roles.has(t)) out.push([3, `${tag} com coisas de ${t} desenhadas sem ${t} na casa`, b.id]);
      if (T.includes('barris') && (b.type !== 'taverna' || pour < 1)) out.push([3, `${tag} com barris desenhados e a prateleira vazia`, b.id]);
      if (T.includes('potes') && (b.type !== 'olaria' || !(raw > 0))) out.push([3, `${tag} com potes desenhados sem nada cru secando`, b.id]);
      // has, and nothing drawn — where its picture has room: a strip a stride long at the least
      const room = P3.roomOf(b) > 0 && P3.spanOf(b) >= 0.9;
      const must = house ? (roles.has('lenhador') ? 'a lenha do lenhador' : drink ? 'bebida' : '') : b.type === 'taverna' ? (pour >= 1 ? 'o que servir' : '') : raw > 0 ? 'potes crus' : '';
      if (room && !pcs.length && (must || (whole && res > 0))) out.push([3, `${tag} tem ${must || res + ' morador(es)'} pelo mundo e nada desenhado em volta (o desenho tem ${P3.roomOf(b)} faixa(s) de lugar)`, b.id]);
      if (!pcs.length) continue;
      // drawn where it may not be
      const Sh = B3.shellOf ? B3.shellOf(b) : null; const sh = Sh && Sh.shell; const X0 = b.x * L, Z0 = b.y * L, lw = b.w * L, ld = b.h * L; const made = !!(Sp.planMade && Sp.planMade(b));
      const solids = sh && sh.kind === 'rect' ? [sh.r].concat((sh.annex || []).map(a => a.r), sh.yard ? [sh.yard.r] : [], (Sh.steps || []).map(q => q.r)) : [];
      const byLv = Sh ? new Map(Sh.levels.map(l => [l.lv, l])) : null; const doors = [], wins = [];
      if (sh && sh.kind === 'rect') for (const hl of Sh.holes) { const w = Sh.byId.get(hl.wall); const l = w && byLv.get(w.lv); if (!l || l.kind === 'terraco') continue; const y0 = l.y + (hl.sill || 0);
        const Lw = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const tx = (w.b[0] - w.a[0]) / Lw, tz = (w.b[1] - w.a[1]) / Lw; const cx = w.a[0] + tx * hl.at, cz = w.a[1] + tz * hl.at; const ax = Math.abs(tz) < 0.5;
        // (the ground before the opening: from its wall out to the lot's edge, away from the middle of what the wall belongs to)
        const mid = w.kind === 'cerca' && sh.yard ? sh.yard.r : sh.r; const sg = ax ? (cz > (mid[1] + mid[3]) / 2 ? 1 : -1) : (cx > (mid[0] + mid[2]) / 2 ? 1 : -1);
        const hw = hl.w / 2 + (hl.kind === 'janela' ? 0.02 : 0.3); const near = ax ? cz : cx, edge = sg > 0 ? (ax ? ld : lw) : 0, far = Math.abs(edge - near) > 1.2 ? near + sg * 1.2 : edge; // (a stride out at the most: a door onto a yard)
        const r = ax ? [cx - hw, Math.min(near, far), cx + hw, Math.max(near, far)] : [Math.min(near, far), cz - hw, Math.max(near, far), cz + hw];
        // (an opening behind an annex is the annex's door, the inside's: no way out there)
        const o3 = ax ? [cx, cz + sg * (w.t / 2 + 0.3)] : [cx + sg * (w.t / 2 + 0.3), cz]; if ((sh.annex || []).some(q => o3[0] > q.r[0] && o3[0] < q.r[2] && o3[1] > q.r[1] && o3[1] < q.r[3])) continue;
        if (hl.kind !== 'janela') { if (y0 < 2.2) doors.push(r); } else if (y0 < 2.4) wins.push({ r, top: y0 - 0.45, sill: y0 }); }
      const over = (p, r, e) => Math.min(p.x1, r[2]) - Math.max(p.x0, r[0]) > e && Math.min(p.z1, r[3]) - Math.max(p.z0, r[1]) > e;
      let n = 0; const bad = msg => { if (n++ < 2) out.push([3, `${tag}: ${msg}`, b.id]); };
      pcs.forEach((p, k) => {
        const what = p.thing || 'coisa';
        if (![p.x0, p.x1, p.z0, p.z1, p.y].every(Number.isFinite)) { bad(`${what} com números que não são números`); return; }
        if (p.x0 < -0.02 || p.z0 < -0.02 || p.x1 > lw + 0.02 || p.z1 > ld + 0.02) bad(`${what} fora do lote (${p.x0.toFixed(2)}..${p.x1.toFixed(2)}, ${p.z0.toFixed(2)}..${p.z1.toFixed(2)} num lote de ${lw} × ${ld} m)`);
        for (const r of solids) if (over(p, r, 0.005)) { bad(`${what} dentro de uma parede (entra ${Math.min(Math.min(p.x1, r[2]) - Math.max(p.x0, r[0]), Math.min(p.z1, r[3]) - Math.max(p.z0, r[1])).toFixed(2)} m)`); break; }
        if (sh && sh.kind === 'round' && [[p.x0, p.z0], [p.x1, p.z0], [p.x0, p.z1], [p.x1, p.z1]].some(c => Math.hypot(c[0] - sh.cx, c[1] - sh.cz) < sh.r - 0.005)) bad(`${what} dentro da parede redonda`);
        // (where a body or anyone stands: the world's map, the plan's doorsteps, the steps before the doors)
        if (sh) for (const [fx, fz] of [[0.5, 0.5], [0.02, 0.02], [0.98, 0.02], [0.02, 0.98], [0.98, 0.98]]) { const X = X0 + p.x0 + (p.x1 - p.x0) * fx, Z = Z0 + p.z0 + (p.z1 - p.z0) * fz;
          if (Sp.surface(X, Z).walk) { bad(`${what} em chão que se anda`); break; }
          if (Sp.stepTop(X, Z) > -Infinity) { bad(`${what} sobre os degraus de uma porta`); break; }
          if (made) { const q = Sp.indoor(X, Z); if (q && q.b === b && q.walk) { bad(`${what} onde o corpo pisa (a soleira de uma porta)`); break; } } }
        for (const r of doors) if (over(p, r, 0.01)) { bad(`${what} na frente de uma porta`); break; }
        if (p.thin) { if (Math.abs(p.y + 0.02) > 1e-6) bad(`${what} fina fora da soleira da fundação (${p.y.toFixed(2)} m)`);
          for (const w of wins) if (p.hgt > w.top + 1e-6 && over(p, w.r, 0.01)) { bad(`${what} (${p.hgt.toFixed(2)} m de alto) sobre uma janela de peitoril a ${w.sill.toFixed(2)} m`); break; } }
        for (let j = 0; j < k; j++) if (over(p, pcs[j], 0.01)) { bad(`${what} em cima de ${pcs[j].thing || 'outra coisa'}`); break; }
      });
    }
    return out;
  };
  QA.more.push(function (add) {
    const P3 = G.Props3D; if (!P3 || !P3.made || !P3.made()) return;
    // (the buildings near the body, the nearest dozen: the ones drawn near — nothing without a body)
    const f = G.Possess && G.Possess.body && G.Possess.body(); if (!f) return;
    const near = [...G.S.buildings.values()].filter(b => b.built && (housing(b) || b.type === 'taverna' || b.type === 'olaria') && G.dist(b.x + b.w / 2, b.y + b.h / 2, f.x, f.y) < 8).sort((a, c) => G.dist(a.x + a.w / 2, a.y + a.h / 2, f.x, f.y) - G.dist(c.x + c.w / 2, c.y + c.h / 2, f.x, f.y)).slice(0, 12);
    for (const [sev, msg, id] of QA.yard(near).slice(0, 4)) add('atmos', sev, msg, id);
  });
})();
  // ---- qa/degraus-inv.js ----
// degraus-inv: as regras do verificador para os degraus grandes que nascem sozinhos (Bairros Vivos, o agente M: D-174 a D-177)
// — carregado depois do qa/qa.js (QA.more), como o escala-inv.js; o líder o junta (qa/junta-inv.js). Lê a cidade e os prédios
// e pergunta ao G.Village e ao G.Escala (nenhuma pergunta muda o mundo).
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const V = G.Village, Es = G.Escala; if (!V || !Es || !V.keeps) return;
    const pub = t => !!G.BDEF[t] && (!!G.BDEF[t].civic || t === 'temple' || t === 'monument');
    for (const set of s.settlements.values()) {
      // ---- the great work that keeps its people's stone (D-174: set.gw, the planner's): a public work of the town going up, of a
      // bigger step than its type's own or being enlarged. One that stood or fell since the planner's last look keeps nothing
      const b = set.gw ? s.buildings.get(set.gw) : null;
      if (b && !b.built && b.type !== 'ruin') {
        if (b.set !== set.id) add('degraus', 2, `${set.name}: guarda a pedra para ${b.type}#${b.id}, que é de outra cidade (D-174)`);
        else if (!pub(b.type) || !(b.amp || b.w !== Es.n0(b.type))) add('degraus', 2, `${set.name}: guarda a pedra para ${b.type}#${b.id} (${b.w} casas), que não é uma obra grande (D-174)`);
      }
      const k = V.keeps(set);
      if (!(k >= 0) || !Number.isFinite(k)) add('degraus', 1, `${set.name}: a pedra guardada para a obra grande é ${k}`);
      // (and the stone it keeps is the stone its work waits for, never more: a work with its stone in keeps nothing)
      else if (b && k > (b.need && b.need.stone || 0) + 1e-6) add('degraus', 2, `${set.name}: guarda ${Math.round(k)} de pedra e a obra só espera ${Math.round((b.need && b.need.stone) || 0)}`);
    }
    // ---- one family, one house being raised (the rich house and the needed one go by the same door: T-447, D-177)
    const seen = new Map();
    for (const b of s.buildings.values()) {
      const o = b.encomenda; if (!o || b.built || !Array.isArray(o.fam)) continue;
      for (const id of o.fam) { if (seen.has(id)) add('degraus', 2, `#${id} espera duas casas encomendadas (${seen.get(id)} e ${b.type}#${b.id})`); else seen.set(id, `${b.type}#${b.id}`); }
      // ---- the rich house is a family's own choice (D-106, T-447): raised only where its people knows the step, paid for
      if (o.why === 'rica' && (b.type !== 'house' || b.w === Es.n0('house'))) add('degraus', 2, `${b.type}#${b.id}: encomendada como casa rica e é ${b.type} de ${b.w} casa(s)`);
      if (o.why === 'rica' && !(o.paid > 0)) add('degraus', 2, `house#${b.id}: a casa rica encomendada sem preço pago`);
    }
    // ---- the people gather on the square (the matrix's «cidade/juntar»): who is called to a vote or to the bread, in a town with
    // a square standing, goes to a square of it (S3: a square finished while the people were on their way is no fault)
    for (const v of s.villagers.values()) {
      const t = v.task; if (!t || t.type !== 'assembly' || (t.why !== 'voto' && t.why !== 'pao')) continue;
      let any = false, on = false;
      for (const b of s.buildings.values()) { if (b.set !== v.set || !b.built || b.type !== 'praca') continue; any = true; if (t.x >= b.x && t.x <= b.x + b.w && t.y >= b.y && t.y <= b.y + b.h) on = true; }
      if (any && !on) add('degraus', 3, `${v.name} #${v.id}: chamado ${t.why === 'voto' ? 'ao voto' : 'ao pão'} fora da praça da cidade (${t.x.toFixed(1)}, ${t.y.toFixed(1)})`);
    }
  });
})();
  // ---- qa/termas-grandes-inv.js ----
// termas-grandes-inv: as regras do verificador para as termas e os lugares na água (T-784, D-183) — carregado depois do
// qa/qa.js (QA.more), como o escala-inv.js; o líder o junta (qa/junta-inv.js). Lê o prédio, o dia dos banhos e a tabela dos
// lugares da planta (G.Interiors) — nenhuma pergunta muda o mundo. Valem para os banhos de qualquer degrau com planta:
//   · nunca mais gente na água que os lugares de banhar da planta (S2) — o repartidor dá um lugar a cada um; um a mais ficaria
//     de pé no chão, «na água» sem estar em piscina nenhuma;
//   · quem está na água está num lugar de banhar (S3) — fora quando o corpo do deus está lá dentro, que toma o lugar que quer;
//   · as termas de um degrau maior, de pé, têm onde o dia dos banhos acontece (S2): piscinas com lugar na água alcançado da
//     porta (três pelo menos), cabides, a fornalha com o posto do foguista — sem isso o prédio é só uma casca grande.
(function () {
  if (!window.QA || !QA.more) return;
  const rule = function (add, s) {
    const In = G.Interiors, A = G.Act, Es = G.Escala; if (!In || !In.table || !A || !G.Termas) return;
    const reached = (t, use) => (t.byUse.get(use) || []).filter(e => e.din < Infinity);
    const body = s.avatar ? s.villagers.get(s.avatar.id) : null;
    // ---- the places in the water
    for (const op of s.acts || []) {
      if (op.def !== 'termas' || !A.live(op)) continue; const b = s.buildings.get(op.at); if (!b || !b.built || b.type !== 'banhos' || !b.ip) continue;
      const t = In.table(b); if (!t) continue; const places = reached(t, 'banhar').length; const inW = [];
      for (const id in (op.data && op.data.banho) || {}) { const v = s.villagers.get(+id); if (!v || v === body || v.inside !== b.id) continue; const k = v.task; if (k && k.type === 'termas' && k.op === op.id && k.st === 2) inW.push(v); }
      if (inW.length > places) add('termas', 2, `banhos#${b.id} (${b.w} casas): ${inW.length} na água e ${places} lugares de banhar na planta — um a mais que as piscinas`);
      else if (!(body && body.inside === b.id)) for (const v of inW) { const pl = In.placeOf(v); if (!pl || pl.use !== 'banhar') { add('termas', 3, `banhos#${b.id}: ${v.name} #${v.id} na água fora de um lugar de banhar (${pl ? pl.use || pl.pose : 'sem lugar'})`); break; } }
    }
    // ---- the thermae standing have where the baths' day happens
    if (!Es) return;
    for (const b of s.buildings.values()) {
      if (b.type !== 'banhos' || !b.built || !b.ip || !(b.w > Es.n0('banhos'))) continue;
      const t = In.table(b); if (!t) { add('termas', 2, `banhos#${b.id} (${b.w} casas): as termas de pé sem a tabela dos lugares — a planta não se arma`); continue; }
      const water = reached(t, 'banhar'); const pools = new Set(water.map(e => e.it.id)).size; const pegs = reached(t, 'despir').length; const fire = reached(t, 'alimentar').filter(e => e.it.job).length;
      if (pools < 3 || water.length < 20 || pegs < 4 || !fire) add('termas', 2, `banhos#${b.id} (${b.w} casas): as termas com ${pools} piscinas alcançadas da porta (${water.length} lugares na água), ${pegs} cabides e ${fire ? 'a' : 'NENHUMA'} fornalha com o posto do foguista — o dia dos banhos não tem onde acontecer`);
    }
  };
  QA.more.push(rule); QA.termasGrandes = rule;
})();
  // ---- qa/morar-palacio-inv.js ----
// morar-palacio-inv: as regras do verificador para a casa de quem governa (Bairros Vivos, o agente R: D-205 a D-207; fecha a
// T-765) — carregado depois do qa/qa.js (QA.more), como o degraus-inv.js; o líder o junta (qa/junta-inv.js). Lê as pessoas, os
// prédios e os povos e pergunta ao G.Court, ao G.Casa, ao G.Vg e ao W (nenhuma pergunta muda o mundo). O parentesco é
// conferido aqui, por conta própria, não pela regra do jogo (G.Casa.ofCourt).
//   P1  só se mora num prédio de morar: uma casa, ou a sede de quem governa (BDEF.housing ou BDEF.aposentos)
//   P2  quem mora numa sede é da família de quem governa o povo dela, e a sede é a do povo (a melhor de pé na capital)
//   P3  quem governa um povo com sede de pé na capital mora nela — ou a causa está dita no mundo: o deus vive na família, a
//       família mora noutra cidade e não tem caminho por terra, alguém dela não pode partir agora, ou foi chamada hoje
//   P4  ninguém mora dentro de uma sede em obra ou caída
//   P5  a sede não é de ninguém: sem dono, sem aluguel, sem encomenda, sem poupança de casa
//   P6  quem mora na sede não precisa de casa (a fila das casas da cidade nunca o chama)
//   P7  numa sede com mais gente que camas só mora quem tem de morar com quem governa: nenhuma casa de filho ou irmão casado,
//       nenhum crescido solteiro sem pequenos
// P2, P3, P4 e P7 dão à porta o tempo dela (G.Casa.reign: a cada dois segundos do mundo; o repartidor de casas, a cada 2,5 s): só
// acusam o que dura mais de GRACE segundos do relógio do mundo.
(function () {
  if (!window.QA || !QA.more) return;
  const GRACE = 8; let world = null; const since = new Map();
  // (how long a fault has lasted, by its key: seen now for the first time, it starts counting; not seen in a check, it is forgotten)
  const lasts = (key, clock, seen) => { seen.add(key); if (!since.has(key)) since.set(key, clock); return clock - since.get(key); };
  QA.more.push(function (add, s) {
    const V = G.Village, Co = G.Court, K = G.Casa; if (!V || !V.bedsOf || !Co || !Co.seatOf || !K || !K.court) return;
    if (world !== s) { world = s; since.clear(); }
    const seen = new Set(); const P = id => (id ? s.villagers.get(id) : null);
    const seat = b => !!b && !!G.BDEF[b.type] && !G.BDEF[b.type].housing && !!G.BDEF[b.type].aposentos;
    const stands = b => !!b && b.built && b.type !== 'ruin';
    const body = s.avatar ? s.avatar.id : 0;
    // (of one blood or one bed: self, the partner, a parent, a child, a brother or a sister)
    const near = (a, o) => !!a && !!o && (a.id === o.id || a.partner === o.id || o.mother === a.id || o.father === a.id || a.mother === o.id || a.father === o.id || (!!a.mother && a.mother === o.mother) || (!!a.father && a.father === o.father));
    // (the family: the ruler's and the partner's — of one blood or one bed —, their children's children and their brothers' and
    // sisters' — the grandchildren, the nephews —; and who the town's housing brings to live with one of them: who is married
    // to one, and the little ones of such a couple. The rule of the game since the L-974 — the husband of a ruler's niece was put
    // out of the seat and brought back to his wife's home every few seconds —, and the checker kept the family of before: in the
    // chaos of seed 13 it accused the husband of a ruler's granddaughter and their baby, whom the seat rightly keeps — T-849)
    const ofFamily = (v, r) => {
      const p = P(r.partner); const fam = o => near(r, o) || near(p, o);
      const kids = (r.kids || []).concat(p ? p.kids || [] : []);
      const own = o => !!o && (fam(o) || fam(P(o.mother)) || fam(P(o.father)) || kids.includes(o.mother) || kids.includes(o.father));
      const mate = o => !!o && (own(o) || own(P(o.partner)));
      return mate(v) || (v.age < 16 && (mate(P(v.mother)) || mate(P(v.father))));
    };
    const res = new Map(); // (who lives in each seat)
    for (const v of s.villagers.values()) {
      if (!v.home) continue; const h = s.buildings.get(v.home); if (!h) continue;
      // ---- P1
      if (h.type !== 'ruin' && !(V.bedsOf(h) > 0)) add('paco', 2, `${v.name} #${v.id} mora em ${h.type}#${h.id}, que não é prédio de morar (D-205)`, v.id);
      if (seat(h)) { const l = res.get(h.id); if (l) l.push(v); else res.set(h.id, [v]); }
    }
    const lord = new Map(); // (seat id → the ruler whose seat it is)
    for (const f of G.Fac.all()) { const b = Co.seatOf(f); const r = G.Politics.ruler(f); if (b && r && !r.captive) lord.set(b.id, [r, f]); }
    for (const [bid, L] of res) {
      const b = s.buildings.get(bid); const e = stands(b) ? lord.get(bid) : null;
      // ---- P4
      if (!stands(b)) { for (const v of L) if (v.id !== body && lasts('P4:' + v.id + ':' + bid, s.clock, seen) > GRACE) add('paco', 1, `${v.name} #${v.id} mora dentro de ${b.type}#${bid}, que ${b.type === 'ruin' ? 'caiu' : 'está em obra'} (D-206)`, v.id); continue; }
      // ---- P2 (the god's body and its household stay where the player has them: D-098)
      const mine = L.some(v => v.id === body);
      for (const v of L) {
        if (mine || (e && ofFamily(v, e[0]))) continue;
        if (lasts('P2:' + v.id + ':' + bid, s.clock, seen) > GRACE) add('paco', 2, `${v.name} #${v.id} mora em ${b.type}#${bid} sem ser da família de quem governa${e ? ' (' + e[0].name + ')' : ': a sede não é a de povo nenhum'} (D-206)`, v.id);
      }
      // ---- P7: a seat with more people than beds keeps only who must live with who rules — the ruler and the partner, their
      // parents, who is under eighteen, who alone has little ones there, who minds them —: never a married household of the
      // family's, never a grown single one (D-206)
      if (e && e[0].home === bid && !mine && L.length > V.bedsOf(b)) {
        const r = e[0], p = P(r.partner); const own = v => !!v && (v.id === r.id || v.id === r.partner || v.id === r.mother || v.id === r.father || (!!p && (v.id === p.mother || v.id === p.father)));
        for (const v of L) {
          if (v.age < 18 || own(v) || own(P(v.partner)) || !ofFamily(v, r)) continue;
          const pair = !!v.partner && L.some(o => o.id === v.partner), kids = L.some(k => k.age < 16 && (k.mother === v.id || k.father === v.id)), minds = !!(G.Lar && G.Lar.minder && G.Lar.minder(v));
          if ((pair || (!kids && !minds)) && lasts('P7:' + v.id + ':' + bid, s.clock, seen) > GRACE) add('paco', 2, `${v.name} #${v.id} mora em ${b.type}#${bid}, cheia demais (${L.length} para ${V.bedsOf(b)} camas), sem ser dos que têm de morar com quem governa (D-206)`, v.id);
        }
      }
      // ---- P6
      for (const v of L) if (v.age >= 18 && K.need && K.need(v)) add('paco', 2, `${v.name} #${v.id} mora em ${b.type}#${bid} e «precisa de casa» (${K.need(v)})`, v.id);
    }
    // ---- P3
    for (const [bid, [r, f]] of lord) {
      const b = s.buildings.get(bid); if (r.home === bid) continue;
      const fam = K.court(r); let why = '';
      if (fam.some(m => m.id === body)) why = 'corpo';
      else if (r.set !== b.set) { const cap = s.settlements.get(b.set); why = !fam.every(m => G.W.reachesTown(m, cap)) ? 'sem caminho' : !fam.every(m => G.Vg.canSend(m)) ? 'ocupado' : G.mod('casa.corte.' + f.id) === s.day ? 'chamado' : ''; }
      if (why) continue;
      if (lasts('P3:' + r.id + ':' + bid, s.clock, seen) > GRACE) add('paco', 2, `${r.name} #${r.id} governa ${f.name} e não mora em ${b.type}#${bid}, a sede de pé na capital, sem causa dita (mora em ${r.home ? (s.buildings.get(r.home) || {}).type + '#' + r.home : 'lugar nenhum'}) (D-205)`, r.id);
    }
    // ---- P5
    for (const b of s.buildings.values()) if (seat(b) && (b.dono || b.aluga || b.encomenda || b.poupa)) add('paco', 2, `${b.type}#${b.id}: a sede com ${b.dono ? 'dono' : b.aluga ? 'aluguel' : b.encomenda ? 'encomenda' : 'poupança de casa'} (D-205)`);
    for (const k of [...since.keys()]) if (!seen.has(k)) since.delete(k);
  });
})();
  // ---- qa/freguesia-inv.js ----
// freguesia-inv: as regras do verificador para a freguesia dos banhos e da biblioteca (Bairros Vivos, D-200, D-201; L-717) —
// carregado depois do qa/qa.js (QA.more), como o termas-grandes-inv.js; o líder o junta (qa/junta-inv.js). Lê as pessoas, o
// livro do dia dos banhos e o da biblioteca — nenhuma pergunta muda o mundo. Valem enquanto houver quem vá aos banhos e à
// biblioteca por vontade sua (G.Termas.urge, G.Biblioteca.urge) ou pelo passeio (G.City.leisureTask):
//   · ninguém cativo ou preso com a ida aos banhos ou à biblioteca (S2) — a vontade é de quem é livre;
//   · ninguém lê num povo sem a escrita, e a idade é a de cada porta: 6 anos nos banhos, 10 na biblioteca (S2);
//   · um banho por dia e um rolo por dia (S3): quem já se banhou hoje (v.bathDay) não está de novo nos banhos sem ser para
//     sair, nem quem já leu hoje (v.readDay) está de novo à mesa — fora o corpo do deus, que se banha e lê quando o jogador manda;
//   · ninguém a caminho com uma carga nas mãos, nem dormindo (S3) — a regra das mãos ocupadas, D-094.
(function () {
  if (!window.QA || !QA.more) return;
  const rule = function (add, s) {
    const A = G.Act; if (!A) return;
    const body = s.avatar ? s.avatar.id : 0;
    const lit = v => { const f = G.Fac && G.Fac.ofV ? G.Fac.ofV(v) : null; return !!(f && f.tech && f.tech.known && f.tech.known.escrita); };
    // ---- who has the errand
    for (const v of s.villagers.values()) {
      const t = v.task; if (!t || (t.type !== 'termas' && t.type !== 'ler')) continue;
      const bath = t.type === 'termas'; const nm = `${v.name} #${v.id}`; const where = bath ? 'aos banhos' : 'à biblioteca';
      if (v.captive || v.jail) add('freguesia', 2, `${nm} ${v.captive ? 'cativo' : 'preso'} com a ida ${where} (${t.st ? 'lá dentro' : 'a caminho'})`);
      if (v.age < (bath ? 6 : 10)) add('freguesia', 2, `${nm}, ${Math.floor(v.age)} anos, com a ida ${where}`);
      if (!bath && !lit(v)) add('freguesia', 2, `${nm} com a ida à biblioteca num povo sem a escrita`);
      if (t.st === 0 && v.id !== body) {
        if (v.carry && v.carry.n > 1e-6) add('freguesia', 3, `${nm} a caminho ${bath ? 'dos banhos' : 'da biblioteca'} com uma carga nas mãos (${v.carry.k})`);
        if (v.sleeping) add('freguesia', 3, `${nm} a caminho ${bath ? 'dos banhos' : 'da biblioteca'} dormindo`);
      }
    }
    // ---- a bath a day
    for (const op of s.acts || []) {
      if (op.def !== 'termas' || !A.live(op) || !op.data || !op.data.banho) continue;
      for (const id in op.data.banho) { const m = op.data.banho[id]; const v = s.villagers.get(+id); if (!v || m.body || v.id === body) continue;
        if (v.bathDay === s.day && !m.done) add('freguesia', 3, `${v.name} #${v.id} já se banhou hoje e está de novo nos banhos #${op.at} — dois banhos num dia`); }
    }
    // ---- a scroll a day
    for (const b of s.buildings.values()) {
      if (b.type !== 'biblioteca' || !b.livros || !b.livros.quem) continue;
      for (const id in b.livros.quem) { const v = s.villagers.get(+id); if (!v || v.id === body) continue;
        if (v.readDay === s.day && v.task && v.task.type === 'ler' && v.task.id === b.id) add('freguesia', 3, `${v.name} #${v.id} já leu hoje e está de novo à mesa da biblioteca #${b.id} — dois rolos num dia`); }
    }
  };
  QA.more.push(rule); QA.freguesia = rule;
})();
  // ---- qa/canteiro-inv.js ----
// canteiro-inv: as regras do verificador para a carroça da obra grande (Bairros Vivos, o agente M, 2ª rodada: D-215) — carregado
// depois do qa/qa.js (QA.more), como o degraus-inv.js; o líder o junta (qa/junta-inv.js). Lê as carroças e as obras; nenhuma
// pergunta muda o mundo.
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const Ci = G.City; if (!Ci || !Ci.workCart) return;
    const aCaminho = new Map();
    for (const c of s.carts || []) {
      if (!c.obra) continue;
      // ---- a great work's cart is no road's: its own way, one material, a load of WORK_LOAD at most
      if (c.route) add('canteiro', 2, `a carroça #${c.id} é de uma obra (#${c.obra}) e de uma rota (#${c.route})`);
      if (!Array.isArray(c.pts) || c.pts.length < 2) add('canteiro', 2, `a carroça da obra #${c.id} não tem caminho`);
      const L = c.back ? c.ret : c.goods; const n = L ? L.n || 0 : 0;
      if (n > Ci.WORK_LOAD + 1e-6) add('canteiro', 2, `a carroça da obra #${c.id} leva ${n} de ${L.k} (mais que ${Ci.WORK_LOAD})`);
      if (!c.back && c.ret && c.ret.n > 1e-6) add('canteiro', 2, `a carroça da obra #${c.id}, de ida, com carga de volta`);
      if (c.back && c.goods && c.goods.n > 1e-6) add('canteiro', 2, `a carroça da obra #${c.id}, de volta, com carga de ida`);
      if (!c.back) aCaminho.set(c.obra, (aCaminho.get(c.obra) || 0) + 1);
    }
    for (const [id, n] of aCaminho) if (n > Ci.WORK_CARTS) add('canteiro', 2, `${n} carroças a caminho da obra #${id} (no máximo ${Ci.WORK_CARTS})`);
  });
})();
  // ---- qa/aterro-inv.js ----
// aterro-inv: as regras do verificador para o chão aplainado da obra grande (D-217) e a renda média de pedra (D-216) — Bairros
// Vivos, o agente M, 2ª rodada. Carregado depois do qa/qa.js (QA.more), como o degraus-inv.js; o líder o junta
// (qa/junta-inv.js). Lê os prédios e os povos; nenhuma pergunta muda o mundo.
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const V = G.Village, Es = G.Escala; if (!V || !V.levelLot || !Es) return;
    const pub = t => !!G.BDEF[t] && (!!G.BDEF[t].civic || t === 'temple' || t === 'monument');
    // ---- the earth a work's lot had moved: a count of levels, on a public work of a bigger step alone (a ruin keeps its past)
    for (const b of s.buildings.values()) {
      if (b.terra === undefined || b.terra === null || b.type === 'ruin') continue;
      if (!(b.terra > 0) || !isFinite(b.terra)) add('aterro', 2, `${b.type}#${b.id}: a terra aplainada da obra é ${b.terra}`);
      else if (!pub(b.type) || b.w === Es.n0(b.type)) add('aterro', 2, `${b.type}#${b.id} (${b.w}×${b.h}) tem terra aplainada (${b.terra}) e não é um degrau maior de obra pública`);
    }
    // ---- the people's stone income: [the day, its stone, the day before's, the day the mean is brought up to, the mean]
    for (const f of s.factions.values()) {
      const p = f.pedra; if (!p) continue;
      if (!Array.isArray(p) || !(p[0] <= s.day) || !(p[1] >= 0) || !(p[2] >= 0)) { add('aterro', 2, `${f.name}: a conta da renda de pedra é ${JSON.stringify(p)} no dia ${s.day}`); continue; }
      if (p[3] !== undefined && p[3] !== null && (!(p[3] <= s.day) || !(p[4] >= 0) || !isFinite(p[4]))) add('aterro', 2, `${f.name}: a média da renda de pedra é ${JSON.stringify(p.slice(3))} no dia ${s.day}`);
    }
  });
})();
  // ---- qa/casa-cheia-inv.js ----
// casa-cheia-inv: as regras do verificador para «a casa cheia que não esvazia» (L-718; Bairros Vivos, o agente H: D-220 a D-224)
// — carregado depois do qa/qa.js (QA.more), como o degraus-inv.js; o líder o junta (qa/junta-inv.js). Só lê: as casas, as obras
// e o que o G.Casa diz (nenhuma pergunta muda o mundo).
//   H1 (S2) a obra das mãos de uma família (b.encomenda.maos) é uma cabana, com alguém da família vivo, e o dono é da família
//   H2 (S2) nela só trabalha gente da família — os construtores do povo nunca (villagers.js, buildTask)
//   H3 (S3) sem mãos crescidas da família na cidade, a obra passa aos construtores no dia da cidade (até lá, um aviso)
//   H4 (S2) o que a família separou na obra não passa dos materiais de uma cabana, e é o que a encomenda diz
//   H5 (S2) a obra das mãos não conta nas duas obras pagas dos construtores (K.cannotRaise)
//   H6 (S3) uma casa de várias famílias com o dobro da lotação, num povo de moeda, cuja família perguntada tem a outra estrada
//           aberta (a casa vazia do povo; ou as próprias mãos, cumprida a paciência — madeira de sobra, chão, vaga) e continua
//           assim mais dias do que a vez explica (uma decisão por dia em cada cidade). A regra lembra o dia em que viu a estrada
//           aberta pela primeira vez (o verificador não tem outra memória): só acusa quem é olhado em dias seguidos
(function () {
  if (!window.QA || !QA.more) return;
  const aberta = { s: null, day: -1, m: new Map() }; // (the houses seen with the road open, by id: the day first seen)
  // (what a save must give back: the works of families' own hands, and since when each house saves — the patience counts from it)
  if (QA.canonMore) QA.canonMore.push(['casa-cheia', () => (G.S ? [...G.S.buildings.values()].filter(b => (b.encomenda && b.encomenda.maos) || b.poupa).sort((a, b) => a.id - b.id).map(b => [b.id, b.encomenda && b.encomenda.maos ? 1 : 0, b.poupa ? b.poupa.d + ':' + (b.poupa.chao || 0) : '']) : null)]);
  QA.more.push(function (add, s) {
    const K = G.Casa, V = G.Village, D = G.Depot; if (!K || !K.road || !V || !D) return;
    const P = id => (id && s.villagers.get(id)) || null; const fin = Number.isFinite;
    const housing = b => !!(b && G.BDEF[b.type] && G.BDEF[b.type].housing);
    let mat = 0; { const c = G.BDEF.hut.cost; for (const k in c) mat += (c[k] || 0) * ((G.Eco.PRICE && G.Eco.PRICE[k]) || 0.3); }
    const works = new Map(); // (the families' own works, by id)
    for (const b of s.buildings.values()) {
      const o = b.encomenda; if (!o || !o.maos || b.built) continue; works.set(b.id, b);
      const nm = `${b.type}#${b.id}`;
      if (b.type !== 'hut') add('casa-cheia', 2, `${nm}: obra das mãos de uma família e não é uma cabana (D-222)`);
      const fam = Array.isArray(o.fam) ? o.fam.map(P).filter(Boolean) : [];
      if (!fam.length) add('casa-cheia', 2, `${nm}: obra das mãos de uma família sem ninguém da família vivo (D-222)`);
      else if (!b.dono || !o.fam.includes(b.dono)) add('casa-cheia', 2, `${nm}: obra das mãos de uma família e o dono (#${b.dono || 0}) não é dela`);
      else if (!fam.some(m => { const q = m.partner ? P(m.partner) : null; return (m.age >= 16 && !m.captive && m.set === b.set) || (!!q && q.home === m.home && q.age >= 16 && !q.captive && q.set === b.set); })) add('casa-cheia', 3, `${nm}: obra das mãos de uma família sem um crescido dela na cidade (passa aos construtores no dia da cidade)`);
      const kept = D.get('h:' + b.id, 'moedas');
      if (!fin(o.paid) || o.paid > mat + 0.011) add('casa-cheia', 2, `${nm}: a família pagou ${o.paid} pela cabana das suas mãos, mais do que os materiais dela (${mat.toFixed(2)})`);
      else if (Math.abs(kept - o.paid) > 0.011) add('casa-cheia', 2, `${nm}: a obra das mãos guarda ${kept.toFixed(2)} moedas e a encomenda diz ${o.paid}`);
    }
    for (const v of s.villagers.values()) {
      const t = v.task; if (!t || t.type !== 'build') continue; const b = works.get(t.id); if (!b) continue;
      if (!K.ownHands(b, v)) add('casa-cheia', 2, `${v.name} #${v.id} (${v.role}) trabalha na cabana das mãos de outra família (${b.type}#${b.id}) (D-222)`);
    }
    for (const set of s.settlements.values()) {
      // ---- the builders' two paid works: a family's own never counts
      let paid = 0, own = 0; for (const b of s.buildings.values()) if (b.set === set.id && b.encomenda && !b.built) { if (b.encomenda.maos) own++; else paid++; }
      if (own && paid < K.MAX_WORKS && /construtores do povo já têm/.test(K.cannotRaise(set, 'hut'))) add('casa-cheia', 2, `${set.name}: ${paid} obra(s) paga(s) e ${own} das mãos de famílias, e os construtores dizem ter casas demais (D-222)`);
      // ---- the house of several families at twice its beds whose asked family has the other road open and is not served
      if (!G.Eco.coinage(set.fac)) continue;
      if (aberta.s !== s || s.day < aberta.day) { aberta.s = s; aberta.m.clear(); } aberta.day = s.day; // (another world, a load: it starts over)
      let q = null;
      for (const b of s.buildings.values()) {
        if (b.set !== set.id || !b.built || !housing(b) || b.type === 'barraco' || b.type === 'ruin') continue;
        const cap = G.BDEF[b.type].housing; if ((b.res || 0) < 2 * cap) continue;
        const L = []; for (const v of s.villagers.values()) if (v.home === b.id && !v.captive) L.push(v);
        if (L.length < 2 * cap) continue;
        if (!q) q = K.queue(set);
        const k = q.findIndex(e => e[0].home === b.id); if (k < 0) continue; const v = q[k][0]; const why = q[k][1];
        const fam = K.family(v);
        // (another family in the house: a grown one, none of the asked family, with a partner or little ones of their own there)
        if (!L.some(o => o.age >= 16 && !fam.includes(o) && K.family(o).length > 1)) { aberta.m.delete(b.id); continue; }
        if (fam.some(m => m.age >= 16 && G.Act.isBody(m)) || K.waiting(v) || K.gaveUp(v)) { aberta.m.delete(b.id); continue; }
        const rd = K.road(v, { why, fam, set });
        if (rd.kind !== 'cede' && !(rd.kind === 'maos' && !rd.wait && !rd.chao)) { aberta.m.delete(b.id); continue; }
        const e = aberta.m.get(b.id); if (!e || e.v !== v.id) { aberta.m.set(b.id, { d: s.day, v: v.id }); continue; }
        const late = s.day - e.d - (k + 2);
        if (late > 0) add('casa-cheia', 3, `${set.name}: ${b.type}#${b.id} com ${L.length} para ${cap} camas; a família de ${v.name} #${v.id} (${fam.length}) tem ${rd.kind === 'cede' ? 'a casa vazia do povo' : 'as próprias mãos e a madeira'} desde o dia ${e.d}, e continua na casa cheia (${late} dia(s) além da vez)`);
      }
    }
  });
})();
  // ---- qa/casa-cheia2-inv.js ----
// casa-cheia2-inv: as regras do verificador da segunda rodada da casa cheia (Bairros Vivos, o agente H: D-235 a D-238, L-973,
// L-974) — carregado depois do qa/qa.js (QA.more), como o casa-cheia-inv.js; o líder o junta (qa/junta-inv.js). Só lê.
//   H7  (S2) a cabana dos moços de uma casa (b.encomenda.mocos) é obra de mãos, só de crescidos, e o dono é o mais velho deles
//   H8  (S3) quem mora numa casa não fica com moedas suas no bolso além de um dia da cidade (L-973: o bolso de quem tem teto
//            vai ao pote da casa; o que um ladrão levou e ainda deve fica escondido). A regra lembra o dia em que viu o bolso
//   H9  (S2) ninguém deixa a sede três vezes no mesmo dia (L-974: o par de quem pode morar nela entrava pelo repartidor de
//            casas e saía pela porta da sede a cada poucos segundos)
//   H10 (S3) a casa vazia do povo que uma família da cidade espera (G.Casa.heldFor) não é tomada por um solteiro sozinho que
//            o repartidor mandou (D-236). A regra lembra as casas guardadas da olhada de antes
(function () {
  if (!window.QA || !QA.more) return;
  const bolso = { s: null, m: new Map() }; // (the purses seen on someone with a roof: id → the day first seen)
  const guard = { s: null, m: new Map() }; // (the houses seen held for a family: id → the day seen)
  if (QA.canonMore) QA.canonMore.push(['casa-cheia2', () => (G.S ? [...G.S.buildings.values()].filter(b => b.encomenda && b.encomenda.mocos).sort((a, b) => a.id - b.id).map(b => [b.id, b.encomenda.mocos, b.encomenda.fam.length]) : null)]);
  QA.more.push(function (add, s) {
    const K = G.Casa, V = G.Village; if (!K || !K.mates || !K.heldFor || !V) return;
    const P = id => (id && s.villagers.get(id)) || null;
    const housing = b => !!(b && G.BDEF[b.type] && G.BDEF[b.type].housing);
    // ---- H7: the hut of the grown single ones of a house
    for (const b of s.buildings.values()) {
      const o = b.encomenda; if (!o || !o.mocos || b.built) continue; const nm = `${b.type}#${b.id}`;
      const fam = Array.isArray(o.fam) ? o.fam.map(P).filter(Boolean) : [];
      if (fam.some(m => m.age < 16)) add('casa-cheia', 2, `${nm}: cabana dos moços de uma casa com um pequeno escrito nela (D-235)`);
      if (!o.maos) continue; // (with no grown hands left it is the people's builders': D-222)
      const eld = fam.slice().sort((a, c) => c.age - a.age || a.id - c.id)[0];
      if (eld && b.dono !== eld.id) add('casa-cheia', 2, `${nm}: cabana dos moços de uma casa e o dono (#${b.dono || 0}) não é o mais velho deles (${eld.name} #${eld.id}) (D-235)`);
    }
    // ---- H8: the purse of who has a roof
    if (bolso.s !== s) { bolso.s = s; bolso.m.clear(); }
    let loot = null; const seen = new Set();
    for (const v of s.villagers.values()) {
      if (!(v.purse > 0.02) || v.captive || !v.home) continue; const h = s.buildings.get(v.home); if (!h || !V.livable(h)) continue;
      if (!loot) { loot = new Map(); for (const c of s.crimes || []) if (c.st === 'aberto') loot.set(c.thief, (loot.get(c.thief) || 0) + (c.n || 0)); }
      const own = v.purse - (loot.get(v.id) || 0); if (!(own > 0.02)) continue;
      seen.add(v.id); const d = bolso.m.get(v.id);
      if (d === undefined || d > s.day) bolso.m.set(v.id, s.day);
      else if (s.day - d >= 2) add('casa-cheia', 3, `${v.name} #${v.id} mora numa casa e tem ${own.toFixed(2)} moedas suas no bolso desde o dia ${d} (L-973)`);
    }
    for (const id of [...bolso.m.keys()]) if (!seen.has(id)) bolso.m.delete(id);
    // ---- H9: out of the seat again and again
    for (const v of s.villagers.values()) {
      let n = 0; for (const m of v.moves || []) if (m[0] === s.day && m[1] === 'deixou a casa de quem governa') n++;
      if (n >= 3) add('casa-cheia', 2, `${v.name} #${v.id} deixou a sede ${n} vezes no dia ${s.day} (L-974)`);
    }
    // ---- H10: the people's empty house kept for a family, taken by one alone
    if (guard.s !== s) { guard.s = s; guard.m.clear(); }
    const now = new Map();
    for (const set of s.settlements.values()) {
      let any = false; for (const b of s.buildings.values()) if (b.set === set.id && b.built && housing(b) && b.type !== 'barraco' && !b.dono && !(b.res > 0)) { any = true; break; }
      if (any) for (const [id, vid] of K.heldFor(set)) now.set(id, { d: s.day, v: vid });
    }
    for (const [id, e] of guard.m) {
      if (now.has(id) || s.day - e.d > 1) continue; const b = s.buildings.get(id); if (!b || !b.built) continue;
      const L = []; for (const v of s.villagers.values()) if (v.home === id && !v.captive) L.push(v);
      // (one alone, grown, who paid nothing for it: sent by the housing — who buys it with the price is the owner by right —,
      // while the family it was kept for still needs a house and has not let it go)
      const w = P(e.v); if (!w || !K.need(w) || K.gaveUp(w) || K.waiting(w)) continue;
      if (L.length === 1 && L[0].age >= 16 && !L[0].partner && !(b.custo > 0)) add('casa-cheia', 3, `${b.type}#${id}: a casa vazia do povo que a família de ${w.name} esperava no dia ${e.d} foi tomada por ${L[0].name} #${L[0].id}, sozinho (D-236)`);
    }
    guard.m = now;
  });
})();
  // ---- qa/terra-guardada-inv.js ----
// terra-guardada-inv: as regras do verificador para o campo cívico (parte da D-160, D-230) e para o fogo nos monumentos de pedra (D-219) —
// Bairros Vivos, o agente M, 3ª rodada. Carregado depois do qa/qa.js (QA.more), como o degraus-inv.js; o líder o junta
// (qa/junta-inv.js). Lê as cidades e os prédios; nenhuma pergunta muda o mundo.
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const V = G.Village, Es = G.Escala; if (!V || !V.civWork || !Es) return;
    const FIELD = { farm: 1, horta: 1, pomar: 1, plantacao: 1, vinhedo: 1, apiario: 1 }; const N = G.N;
    // ---- the civic field a capital keeps (D-230): six tiles a side, on the map; no building on it but the town's own fields
    // (a building put down on it lets it go at once — V.addBuilding); not over the lot of the town's wonder; looked at every day
    for (const set of s.settlements.values()) {
      const r = set.urb && set.urb.civ; if (!r) continue; const tag = `${set.name}: o campo cívico`;
      if (r.type !== 'civico' || r.n !== V.CIVIC_N) add('terra-guardada', 2, `${tag} é de ${r.type}, com ${r.n} casas`);
      if (!(r.x >= 0 && r.y >= 0 && r.x + r.n <= N && r.y + r.n <= N)) { add('terra-guardada', 2, `${tag} sai do mapa (${r.x}, ${r.y}, ${r.n})`); continue; }
      let on = null; for (let y = r.y; y < r.y + r.n && !on; y++) for (let x = r.x; x < r.x + r.n; x++) { const o = s.occ[y * N + x] ? s.buildings.get(s.occ[y * N + x]) : null; if (o && !(o.set === set.id && (FIELD[o.type] || (o.type === 'ruin' && FIELD[o.origType])))) { on = o; break; } }
      if (on) add('terra-guardada', 2, `${tag}: ${on.type}#${on.id} em cima dele — no campo guardado não se ergue nada`);
      const w = set.urb.res; if (w && r.x < w.x + w.n && r.x + r.n > w.x && r.y < w.y + w.n && r.y + r.n > w.y) add('terra-guardada', 2, `${tag} está em cima do campo da maravilha da cidade`);
      if ((r.chk || 0) < s.day - 1) add('terra-guardada', 3, `${tag}: a cidade não olha para ele desde o ano ${r.chk}`);
    }
    // ---- the fire and the great works (D-219): what the fire took of one (b.burnHp) is a count, never negative, never more
    // than the strength it lacks, and only a public work of a bigger step has it; a hall of timber that stands (it burns as a
    // house does) has none — the mark of one burnt going up is undone when it is finished
    for (const b of s.buildings.values()) {
      if (b.type === 'ruin' || !b.burnHp) continue;
      if (!(b.burnHp > 0) || !isFinite(b.burnHp)) add('terra-guardada', 2, `${b.type}#${b.id}: o que o fogo levou é ${b.burnHp}`);
      else if (!V.bigStep(b)) add('terra-guardada', 3, `${b.type}#${b.id} (${b.w}×${b.h}) tem a marca do fogo dos monumentos (${b.burnHp}) e não é um degrau maior de obra pública`);
      else if (!V.stoneWork(b)) add('terra-guardada', 3, `${b.type}#${b.id} (${b.style}) é um salão de madeira de pé e guarda a marca do fogo dos monumentos de pedra (${b.burnHp})`);
      else if (b.burnHp > b.maxHp - b.hp + 1e-6) add('terra-guardada', 3, `${b.type}#${b.id}: o fogo levou ${b.burnHp} e só faltam ${b.maxHp - b.hp} de ${b.maxHp}`);
    }
  });
})();
  // ---- qa/oficio-fica-inv.js ----
// oficio-fica-inv: as regras do verificador para o ofício que fica (Bairros Vivos: D-210 a D-212) — carregado depois do
// qa/qa.js (QA.more / QA.canonMore), como os outros; o qa/junta-inv.js o copia para dentro do qa.js. Só lê o mundo e o registro
// das últimas trocas (G.Village.tradeLog, que não é do mundo: recomeça com cada mundo e não vai no save).
// O ofício é da pessoa: o dia em que o tomou (v.roleDay) e o ofício de que uma emergência a tirou (v.roleBack) vão com ela no
// save; a memória do que cada ofício pede vai com a cidade (set.ofm). Só o repartidor de ofícios (village.js) os escreve.
(function () {
  if (!window.QA || !QA.more) return;
  const KID = { bebe: 1, crianca: 1 };
  QA.more.push(function (add, s) {
    const V = G.Village; if (!V || V.TRADE_MIN === undefined) return;
    const fin = Number.isFinite; const known = r => typeof r === 'string' && !!(G.ROLE && G.ROLE[r]);
    for (const v of s.villagers.values()) {
      const nm = `${v.name}#${v.id}`;
      // ---- the day the trade was taken: a day that has been — and never of a child's years (a first trade's days start
      // V.TRADE_MIN back, so the young are the first to go where the town asks; the years of a life run a little ahead of the
      // world's days — a scene that lingers slows the day, not the ageing —, never behind)
      if (v.roleDay !== undefined && v.roleDay !== null) {
        if (!fin(v.roleDay) || v.roleDay > s.day + 1e-9) add('oficio', 2, `${nm}: tomou o ofício num dia que não houve (${v.roleDay}, hoje é o dia ${s.day})`, v.id);
        else if (fin(v.age) && v.age >= 16 && s.day - v.roleDay > v.age - 16 + V.TRADE_MIN + 1.5) add('oficio', 3, `${nm}: tem o ofício há mais dias (${Math.round((s.day - v.roleDay) * 10) / 10}) do que os anos que tem depois dos dezesseis (${Math.round((v.age - 16) * 10) / 10})`, v.id);
      }
      // ---- the trade an emergency pulled the person from: a trade, another than the one they have, of a grown hand
      if (v.roleBack) {
        if (!known(v.roleBack) || KID[v.roleBack] || v.roleBack === 'anciao' || v.roleBack === 'cativo') add('oficio', 2, `${nm}: o ofício a que volta não é um ofício («${v.roleBack}»)`, v.id);
        else if (v.roleBack === v.role) add('oficio', 3, `${nm}: foi tirad${v.g === 'f' ? 'a' : 'o'} pela emergência do ofício que tem (${v.role})`, v.id);
        else if (KID[v.role] || v.role === 'anciao') add('oficio', 3, `${nm}: ${v.role === 'anciao' ? 'ancião' : 'criança'} com um ofício a que voltar (${v.roleBack})`, v.id);
      }
    }
    // ---- the town's memory of what each trade asks: numbers, never negative, never more hands than the town ever had
    for (const st of s.settlements.values()) {
      const m = st.ofm; if (m === undefined || m === null) continue;
      if (typeof m !== 'object' || Array.isArray(m)) { add('oficio', 1, `${st.name}: a memória dos ofícios não é um registro`); continue; }
      let pop = 0; for (const v of s.villagers.values()) if (v.set === st.id) pop++;
      for (const r in m) if (!fin(m[r]) || m[r] < -1e-9 || m[r] > Math.max(40, pop * 2 + 20)) { add('oficio', 2, `${st.name}: a memória dos ofícios pede ${m[r]} de «${r}»`); break; }
    }
    // ---- nobody changes trades in a hurry: two changes for the need that lasted, of one person, less than V.TRADE_MIN days
    // apart (an emergency's pull and the way back from it are not of these; one with no trade — set free, arrested — takes a
    // first one again, and starts over)
    const last = new Map();
    for (const e of V.tradeLog || []) {
      if (e.why === 'novo') last.delete(e.id);
      if (e.why !== 'falta') continue; const p = last.get(e.id);
      if (p !== undefined && e.day - p < V.TRADE_MIN) { const v = s.villagers.get(e.id); add('oficio', 2, `${v ? v.name : '?'}#${e.id}: trocou de ofício duas vezes pela necessidade em menos de ${V.TRADE_MIN} dias (os dias ${p} e ${e.day}: agora ${e.from} → ${e.to})`, e.id); break; }
      last.set(e.id, e.day);
    }
    // ---- and every change of the dealing says why
    const bad = (V.tradeLog || []).find(e => !e.why || !known(e.to));
    if (bad) add('oficio', 2, `uma troca de ofício sem causa dita (a pessoa #${bad.id}: ${bad.from} → ${bad.to}, «${bad.why}»)`, bad.id);
  });
  // (the day, the trade to go back to and the town's memory go in the save: the canonical state carries them, so a round trip
  // that loses them is seen — and so is a screen that wrote them)
  QA.canonMore.push(['oficio', () => (G.S ? [
    [...G.S.villagers.values()].filter(v => v.roleDay !== undefined && v.roleDay !== null || v.roleBack).sort((a, b) => a.id - b.id).map(v => [v.id, v.roleDay === undefined || v.roleDay === null ? '' : v.roleDay, v.roleBack || '']),
    [...G.S.settlements.values()].filter(st => st.ofm).sort((a, b) => a.id - b.id).map(st => [st.id, Object.keys(st.ofm).sort().map(r => r + ':' + Math.round(st.ofm[r] * 1e6) / 1e6).join(' ')]),
  ] : null)]);
})();
  // ---- qa/praca-inv.js ----
// praca-inv: as regras do verificador para a praça ao fim da tarde (Bairros Vivos, D-225, D-226) — carregado depois do
// qa/qa.js (QA.more), como o freguesia-inv.js; o líder o junta (qa/junta-inv.js). Lê as pessoas e os prédios — nenhuma
// pergunta muda o mundo. Valem enquanto houver quem pare na praça por vontade sua (G.Praca.urge / go, a tarefa 'praca'):
//   · ninguém cativo ou preso, nem criança, com a conversa da praça (S2) — a vontade é de quem é livre e crescido;
//   · a conversa é numa praça ou num mercado de pé, da cidade da pessoa (S2);
//   · ninguém na conversa com uma carga nas mãos, nem dormindo (S3) — as mãos ocupadas, D-094;
//   · ninguém na conversa fora das horas da praça — de noite, de madrugada (S3): o escuro manda para casa;
//   · nenhuma praça com mais gente na conversa do que comporta (S3) — quem vem a caminho conta.
(function () {
  if (!window.QA || !QA.more) return;
  const rule = function (add, s) {
    const Pr = G.Praca; if (!Pr || !Pr.holds) return;
    const at = new Map();
    for (const v of s.villagers.values()) {
      const t = v.task; if (!t || t.type !== 'praca') continue;
      const nm = `${v.name} #${v.id}`; const b = s.buildings.get(t.id);
      if (v.captive || v.jail) add('praca', 2, `${nm} ${v.captive ? 'cativo' : 'preso'} na conversa da praça`);
      if (v.age < 16) add('praca', 2, `${nm}, ${Math.floor(v.age)} anos, na conversa da praça`);
      if (!b || !b.built || (b.type !== 'praca' && b.type !== 'mercado')) { add('praca', 2, `${nm} na conversa de uma praça que não está de pé (#${t.id})`); continue; }
      if (b.set !== v.set) add('praca', 2, `${nm} na conversa da praça de outra cidade (#${b.id})`);
      if (v.carry && v.carry.n > 1e-6) add('praca', 3, `${nm} na conversa da praça com uma carga nas mãos (${v.carry.k})`);
      if (v.sleeping) add('praca', 3, `${nm} na conversa da praça dormindo`);
      if (s.time >= Pr.SHUT + 0.012 || s.time < Pr.OPEN - 0.012) add('praca', 3, `${nm} na conversa da praça às ${s.time.toFixed(2)} — fora das horas dela (${Pr.OPEN} a ${Pr.SHUT})`);
      at.set(b.id, (at.get(b.id) || 0) + 1);
    }
    for (const [id, n] of at) { const b = s.buildings.get(id); if (b && n > Pr.holds(b)) add('praca', 3, `${b.type === 'praca' ? 'a praça' : 'a porta do mercado'} #${id} com ${n} na conversa, e comporta ${Pr.holds(b)}`); }
  };
  QA.more.push(rule); QA.praca = rule;
})();
  // ---- qa/dia-inv.js ----
// dia-inv: as regras do verificador para o dia de cada um (D-240, L-915) — carregado depois do qa/qa.js (QA.more), como o
// praca-inv.js; o líder o junta (qa/junta-inv.js). Lê as pessoas, o relógio e as portas do passo do dia e do descanso
// (G.pace, G.Vg.resting) — nenhuma pergunta muda o mundo. O sistema «dia»:
//   · o passo do dia é o da porta: 1, ou o de uma causa registrada da demora (G.linger: a cena, G.LINGER; o corpo na taverna aberta e
//     o corpo numa partida à mesa, D-960) — nunca outro (S2); e a parte dele que é do corpo (G.paceCorpo) fica entre o passo e 1, e é 1
//     sem corpo nenhum: o mundo sem o corpo anda como antes (D-961; S3 — o corpo solto no último passo ainda o deixa, por um passo);
//   · ninguém descansa a andar, a dormir, nem num afazer de trabalho (S2): o descanso é do corpo parado e à toa — a
//     caminhada cansa como caminhada e o trabalho como trabalho, seja qual for o gesto;
//   · ninguém acordado cansa mais depressa do que o dia (S3): entre duas olhadas do verificador a até doze segundos uma
//     da outra, com o sol a demorar-se no meio, a energia de quem está acordado não cai mais do que os centésimos do dia
//     que passaram deixam (100/80 por centésimo; o velho 1,12; quem foge 1,6). É a marca do L-915: a energia a correr em
//     segundos com o relógio do dia a 0,35. Só olha a queda que os segundos explicam e o dia não: uma queda maior do que
//     os segundos dão é um golpe (o inverno do deus, a ressaca, a mão de uma prova), não o cansaço — fica de fora. Com as
//     olhadas a mais de doze segundos a regra não fala (num salto, numa vida olhada de ano em ano): é das provas que
//     olham de perto (qa/dia.js).
// O que guarda entre duas olhadas (a energia, o relógio do dia e os segundos de cada um) fica aqui, nunca no mundo, e
// recomeça com um mundo novo, um save aberto ou um relógio que voltou atrás.
(function () {
  if (!window.QA || !QA.more) return;
  let prev = new Map(), pS = null, pC = -1;
  const NEAR = 12;   // (seconds between two looks, at the most, for the tiredness to be judged)
  const rule = function (add, s) {
    const Vg = G.Vg; if (!Vg || !Vg.resting || G.pace === undefined) return;
    // ---- the pace of the step is the door's: 1, or the pace of a cause registered — and the body's share of it, 1 without the body
    const L = G.lingers ? G.lingers() : [{ id: 'cena', k: G.LINGER }];
    if (!(G.pace === 1 || L.some(c => c.k === G.pace))) add('dia', 2, `o passo do dia é ${G.pace}: só pode ser 1 ou o de uma causa da demora (${L.map(c => c.id + ' ' + c.k).join(', ')})`);
    const pc = G.paceCorpo === undefined ? 1 : G.paceCorpo;
    if (!(pc >= G.pace - 1e-9 && pc <= 1 + 1e-9)) add('dia', 2, `a parte do corpo no passo do dia é ${pc}: fica entre o passo (${G.pace}) e 1`);
    else if (!s.avatar && pc !== 1) add('dia', 3, `a parte do corpo no passo do dia é ${pc} sem corpo nenhum: o mundo sem o corpo anda como antes (D-961)`);
    const body = s.avatar ? s.avatar.id : 0;
    if (s !== pS || s.clock < pC) prev = new Map();
    const now = new Map(); const tDay = s.day + s.time; const K = G.DAY_K || 2;
    for (const v of s.villagers.values()) {
      const t = v.task; const nm = `${v.name} #${v.id}`;
      // ---- nobody rests on the move, asleep or at work
      if (Vg.resting(v)) {
        if (v.sleeping) add('dia', 2, `${nm} em descanso e a dormir (o descanso é de quem está acordado)`, v.id);
        if (v.moving) add('dia', 2, `${nm} em descanso e a andar (${t ? t.type : 'sem afazer'}): a caminhada cansa como caminhada`, v.id);
        if (v.id !== body && t && t.kind === 'work') add('dia', 2, `${nm} em descanso num afazer de trabalho (${t.type}): o trabalho cansa como trabalho`, v.id);
      }
      // ---- nobody awake tires faster than the day
      if (v.age < 2) continue;
      const flee = !!t && (t.type === 'flee' || t.type === 'swim');
      const p = prev.get(v.id);
      if (p && !p.sl && !v.sleeping && !p.swim && !(t && t.type === 'swim')) {
        const ds = s.clock - p.c; const dc = (tDay - p.t) * 100;
        if (ds > 0 && ds <= NEAR && dc >= 0 && dc * K < ds * 0.9) { // (the sun lingered between the two looks)
          const f = 1.25 * (v.age >= 62 ? 1.12 : 1) * (flee || p.flee ? 1.6 : 1); const tol = 0.15 + 0.05 * ds;
          const drop = p.e - v.energy; const dayMax = dc * f, secMax = (ds / K) * f;
          if (drop > dayMax + tol && drop <= secMax + tol) add('dia', 3, `${nm} cansou ${drop.toFixed(2)} em ${dc.toFixed(2)} centésimos do dia (${ds.toFixed(1)} s, com o sol a demorar-se): o dia dá no máximo ${dayMax.toFixed(2)}`, v.id);
        }
      }
      now.set(v.id, { e: v.energy, t: tDay, c: s.clock, sl: !!v.sleeping, flee, swim: !!t && t.type === 'swim' });
    }
    prev = now; pS = s; pC = s.clock;
  };
  QA.more.push(rule); QA.dia = rule;
})();
  // ---- qa/medo-inv.js ----
// medo-inv: as regras do verificador para o medo das feras (D-310) — carregado depois do qa/qa.js (QA.more), como o dia-inv.js;
// o líder o junta (qa/junta-inv.js). Lê as pessoas, os bichos e as portas do medo (G.Vg.dread, G.Vg.armedFor) — nenhuma
// pergunta muda o mundo. O sistema «medo»:
//   · ninguém que não pode lutar fica à toa ao lado de uma fera que caça gente (S3): a duas casas de um leão, de um tigre, de
//     um urso, de um crocodilo fora d'água, de um lobo, quem não é dos armados, não está a fugir nem a lutar, não está dentro
//     de casa, preso, a bordo, numa cena, nem é o corpo do deus, não fica mais de seis segundos do mundo — a pessoa foge ao
//     ver a fera (o dono viu um aldeão passar tranquilo do lado de um leão). Quem come com a fome acima de 85 come (L-725).
// Com as olhadas a mais de doze segundos uma da outra a regra não fala (é das provas que olham de perto: qa/medo.js).
// O que guarda entre duas olhadas (desde quando cada um está ao lado de cada fera) fica aqui, nunca no mundo, e recomeça com
// um mundo novo, um save aberto ou um relógio que voltou atrás.
(function () {
  if (!window.QA || !QA.more) return;
  let since = new Map(), pS = null, pC = -1;
  const NEAR = 2, LONG = 6;
  const STILL = { flee: 1, fight: 1, combat: 1, band: 1, scene: 1, jail: 1, cela: 1, levado: 1, aboard: 1, embark: 1, condemned: 1, escorted: 1, swim: 1, refugio: 1, hide: 1, army: 1 };
  const rule = function (add, s) {
    const Vg = G.Vg; if (!Vg || !Vg.dread || !Vg.DREAD_HUNTS) return;
    // (looks more than twelve seconds apart say nothing of one standing still: a skip, a life looked at year by year)
    if (s !== pS || s.clock < pC || s.clock - pC > 12) since = new Map();
    const body = s.avatar ? s.avatar.id : 0; const now = new Map();
    const fearsome = []; for (const a of s.animals.values()) if (Vg.DREAD_HUNTS[a.kind] && Vg.dread(a) >= 0.6) fearsome.push(a);
    if (fearsome.length) for (const v of s.villagers.values()) {
      if (v.id === body || v.inside || v.held || v.air || v.aboard || v.ug || v.age < 2 || v.jail || v.captive) continue;
      const t = v.task; if (t && STILL[t.type]) continue;
      if (v.age >= 16 && Vg.armedFor(v)) continue;
      if (v.hunger > 85 && t && (t.type === 'eat' || t.type === 'forage' || (t.type === 'lar' && t.meal))) continue;
      for (const a of fearsome) {
        if (G.dist2(v.x, v.y, a.x, a.y) > NEAR * NEAR) continue;
        const key = v.id + ':' + a.id; const t0 = since.has(key) ? since.get(key) : s.clock; now.set(key, t0);
        if (s.clock - t0 > LONG) add('medo', 3, `${v.name} #${v.id} (${t ? t.type : 'sem tarefa'}) está há ${(s.clock - t0).toFixed(0)} s a ${G.dist(v.x, v.y, a.x, a.y).toFixed(1)} casas de ${G.Animals.DEF[a.kind].nameA} #${a.id} sem fugir`, v.id);
      }
    }
    since = now; pS = s; pC = s.clock;
  };
  QA.more.push(rule); QA.medo = rule;
})();
  // ---- qa/meio-inv.js ----
// meio-inv: as regras do verificador para o meio dos bichos (D-300 a D-309) — carregado depois do qa/qa.js (QA.more), e
// juntado ao qa.js pelo junta-inv.js. Só lê: os bichos, o a.meio de cada um, o que o G.Meio diz do que cada um faz agora
// (G.Meio.phase) e o mapa; nenhuma pergunta muda o mundo. O sistema «meio»:
//   · o a.meio de cada bicho tem os números no lugar: th, wet, mud, dust, cold e hot entre 0 e 1; wx/wy e bx/by uma casa do
//     mapa ou -1 (os dois juntos); al entre 0 e 60; g o índice de um gesto ou 0 (S2);
//   · quem bebe (o estado «beber», já na água) está à beira de água doce — um rio ou um lago a menos de casa e meia, nunca só
//     o mar —, e a água em que bebe é doce (S2);
//   · quem está na toca está na sua toca (a.meio.bx/by, a menos de casa e meia), e quem está no abrigo, no lugar dele (S2);
//   · nenhum bicho da terra que não nada parado na água funda de um rio ou de um lago sem gelo nem ponte (S2);
//   · o bicho num estado do G.Meio tem o registro desse estado (G.Meio.phase) — sem ele, o estado é órfão: nada o move nem o
//     acaba (S3);
//   · na travessia, quem está na água está perto do rio da sua travessia (S3);
//   · o medo das pessoas e os lugares de beber são números: o medo entre 0 e 1, os goles contados nunca negativos (S2);
//   · nas horas dele, o bicho arisco que a cidade afasta (G.Meio.shunned: a fera e o gigante de dia, os outros da manhã ao meio da
//     tarde, a cobra e o crocodilo a qualquer hora; sem a fome de quem caça gente ou rebanho, sem raiva) não ficam à toa dentro
//     de uma cidade: o mesmo bicho visto lá dentro, parado, andando ou num afazer do meio (nem saindo, nem
//     caçando, nem fugindo, nem comendo), em duas olhadas a doze segundos ou mais, é a cidade que não o afastou (S3; D-305);
//   · nenhum bicho vivo do chão (da terra ou anfíbio), solto — fora da mão do deus, do ar, de uma pegada, da caverna, do curral,
//     de cima de uma árvore —, sem uma casa em volta onde pisar (A.walkOK nas oito direções, a meia casa e a uma): sem ela, nada o
//     tira dali (a sucuri que a mão deixou longe da água, L-1062; S3).
(function () {
  if (!window.QA || !QA.more) return;
  const fin = Number.isFinite;
  // (who was seen inside a town by day, and since when: the memory of the checks, of this world only)
  const inTown = new Map(); let inWorld = null;
  const rule = function (add, s) {
    const Mi = G.Meio; if (!Mi || !Mi.phase || !Mi.MINE) return;
    const T = G.T, D = G.Animals.DEF; const N = Math.round(Math.sqrt(s.type.length));
    const water = (x, y) => { for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const tx = Math.floor(x + dx * 0.75), ty = Math.floor(y + dy * 0.75); if (tx < 0 || ty < 0 || tx >= N || ty >= N) continue; const i = ty * N + tx; if (s.type[i] === T.RIVER && !(s.ice && s.ice[i])) return true; } return false; };
    let bad = 0, orphan = 0, wet = 0;
    for (const a of s.animals.values()) {
      if (a.dead) continue; const m = a.meio; const nm = `${a.kind}#${a.id}`;
      if (m) {
        for (const k of ['th', 'wet', 'mud', 'dust', 'cold', 'hot']) if (!fin(m[k]) || m[k] < 0 || m[k] > 1) { if (bad++ < 4) add('meio', 2, `${nm}: a.meio.${k} = ${m[k]} (de 0 a 1)`, a.id); }
        for (const [p, q] of [['wx', 'wy'], ['bx', 'by']]) { const x = m[p], y = m[q]; if (!fin(x) || !fin(y) || (x < 0) !== (y < 0) || x < -1 || y < -1 || x >= N || y >= N || x !== Math.round(x) || y !== Math.round(y)) { if (bad++ < 4) add('meio', 2, `${nm}: a.meio.${p}/${q} = ${x}/${y} não é uma casa do mapa nem -1`, a.id); } }
        if (!fin(m.al) || m.al < 0 || m.al > 60 || !fin(m.g) || m.g < 0 || m.g > G.Gestos.ids.length) { if (bad++ < 4) add('meio', 2, `${nm}: a.meio.al/g = ${m.al}/${m.g}`, a.id); }
      }
      if (!Mi.MINE[a.state]) continue;
      const r = Mi.phase(a);
      if (!r) { if (orphan++ < 3) add('meio', 3, `${nm} no estado «${a.state}» do meio sem o registro dele (G.Meio.phase): nada o move nem o acaba`, a.id); continue; }
      if (a.state === 'beber' && r.p >= 1) {
        const wi = r.wi; const ok = wi >= 0 && s.type[wi] === T.RIVER;
        if (!ok || !water(a.x, a.y) || Math.hypot(a.x - ((wi % N) + 0.5), a.y - (((wi / N) | 0) + 0.5)) > 1.6) { if (wet++ < 4) add('meio', 2, `${nm} bebendo longe de água doce (em ${a.x.toFixed(1)},${a.y.toFixed(1)}; a água dele ${ok ? 'a ' + Math.hypot(a.x - ((wi % N) + 0.5), a.y - (((wi / N) | 0) + 0.5)).toFixed(1) + ' casas' : 'não é rio nem lago'})`, a.id); }
      }
      if (a.state === 'toca' && r.p >= 1 && m && m.bx >= 0 && Math.hypot(a.x - (m.bx + 0.5), a.y - (m.by + 0.5)) > 1.6) add('meio', 2, `${nm} na toca a ${Math.hypot(a.x - (m.bx + 0.5), a.y - (m.by + 0.5)).toFixed(1)} casas da sua toca`, a.id);
      if (a.state === 'abrigo' && r.p >= 1 && Math.hypot(a.x - r.gx, a.y - r.gy) > 1.6) add('meio', 2, `${nm} no abrigo a ${Math.hypot(a.x - r.gx, a.y - r.gy).toFixed(1)} casas do seu lugar`, a.id);
      if (a.state === 'travessia' && r.p === 2) { const c = (Mi.crossings() || []).find(q => Math.hypot(q.x - r.gx, q.y - r.gy) < 12 || Math.hypot(q.fx - r.gx, q.fy - r.gy) < 12); if (!c || Math.hypot(a.x - c.x, a.y - c.y) > 14) add('meio', 3, `${nm} atravessando longe do rio da sua travessia`, a.id); }
    }
    // no land beast that cannot swim standing in deep water
    let deep = 0;
    for (const a of s.animals.values()) {
      // (and a city pigeon in flight — pets.js: a.fly, low as it rises and as it comes down — flies over the water, T-1625)
      if (a.dead || a.held || a.air || a.fly) continue; const sp = D[a.kind]; if (!sp || sp.cls !== 'land' || sp.swims || (a.z || 0) > 3) continue;
      const tx = Math.floor(a.x), ty = Math.floor(a.y); if (tx < 0 || ty < 0 || tx >= N || ty >= N) continue; const i = ty * N + tx;
      if (s.type[i] === T.RIVER && s.deep[i] && !s.road[i] && !(s.ice && s.ice[i]) && a.state !== 'leave' && !a.moving) { if (deep++ < 3) add('meio', 2, `${a.kind}#${a.id} (que não nada) parado na água funda`, a.id); }
    }
    const pl = Mi.places ? Mi.places() : []; for (const p of pl) if (!fin(p.n) || p.n < 0) { add('meio', 2, `um lugar de beber com ${p.n} goles`); break; }
    if (Mi.fearAt) { const f = Mi.fearAt(N / 2, N / 2); if (!fin(f) || f < 0 || f > 1) add('meio', 2, `o medo das pessoas = ${f}`); }
    // the town in the hours of each wary kind: the shunned one does not stay among the houses
    if (Mi.shunned && Mi.townAt) {
      if (inWorld !== s) { inWorld = s; inTown.clear(); } let late = 0; const seen = new Set();
      for (const a of s.animals.values()) {
        const calm = a.state === 'idle' || a.state === 'wander' || a.state === 'graze' || a.state === 'lurk' || (Mi.MINE[a.state] && a.state !== 'beber' && a.state !== 'sair' && !(s.weather && s.weather.storm > 0 && (a.state === 'abrigo' || a.state === 'aconchego' || a.state === 'toca')));
        if (a.dead || !calm || !Mi.shunned(a) || (Mi.noWayOut && Mi.noWayOut(a))) continue; /* (shut in — walls, a spit of land: no way out to take) */ const st = Mi.townAt(a.x, a.y, Mi.WARY && Mi.WARY[a.kind] === 1); if (!st || Math.hypot(a.x - st.cx, a.y - st.cy) >= (st.radius || 8)) continue;
        seen.add(a.id); const t0 = inTown.get(a.id); if (t0 === undefined || t0 > s.clock) { inTown.set(a.id, s.clock); continue; }
        if (s.clock - t0 >= 12 && late++ < 3) add('meio', 3, `${a.kind}#${a.id} afastado e à toa dentro de ${st.name || 'uma cidade'} há ${(s.clock - t0).toFixed(0)} s, ${a.state}, sem sair`, a.id);
      }
      for (const id of [...inTown.keys()]) if (!seen.has(id)) inTown.delete(id);
    }
  };
  // (the beast with no tile round it to step on: nothing moves it, ever — L-1062)
  const stuck = function (add, s) {
    const A = G.Animals; if (!A || !A.walkOK) return; const D = A.DEF; let n = 0;
    for (const a of s.animals.values()) {
      const sp = D[a.kind]; if (!sp || a.dead || a.held || a.air || a.caught || a.shelter || a.pen || a.dom || a.tamed || a.z > 3 || sp.cls === 'water' || sp.cls === 'air') continue;
      let ok = false; for (let k = 0; k < 8 && !ok; k++) { const c = Math.cos(k * 0.785), d = Math.sin(k * 0.785); ok = A.walkOK(a, a.x + c * 0.5, a.y + d * 0.5) || A.walkOK(a, a.x + c, a.y + d); }
      if (!ok && n++ < 3) add('meio', 3, `${a.kind}#${a.id} em ${a.x.toFixed(1)},${a.y.toFixed(1)} (${a.state}) sem uma casa em volta onde pisar: nada o tira dali`, a.id);
    }
  };
  QA.more.push(rule); QA.meio = rule; QA.more.push(stuck);
})();
  // ---- qa/mente-inv.js ----
// mente-inv: as regras do verificador para o cérebro e a luta dos bichos (D-290 a D-299) — carregado depois do qa/qa.js
// (QA.more) e juntado a ele pelo qa/junta-inv.js. Lê os bichos, as mentes (a.mind), as feridas (a.wnd) e as presas seguras
// (a.caught, a.wnd.h) — nenhuma pergunta muda o mundo. Os sistemas «mente» e «luta»:
//   · a presa segura tem quem a segure: vivo e na lista do mundo (ou, se não, a própria presa o vê no seu passo seguinte e se
//     solta — um módulo que roda depois dos bichos, a toca ou a migração, mudou o caçador neste passo: só o bicho que não tem esse
//     passo, o de casa, o da cidade, o do mar e o do céu, falha aqui); quem a segura, segurando-a, perto dela, e a marca da presa
//     (a.wnd.h) diz o mesmo; ninguém é seguro por dois (S1/S2);
//   · a mente: os números de 0 a 1 entre 0 e 1 e finitos, o sexo 0 ou 1, o cio e a prenhez não ao mesmo tempo, a prenhez com pai
//     (S1 o não finito, S2 o resto);
//   · as feridas: o sangue entre 0 e 4, a manqueira e as seis zonas entre 0 e 1, finitos (S1/S2);
//   · a mãe de um filhote existe — ou o laço é desfeito no giro social (no máximo 30 s de relógio depois, S3);
//   · ninguém num estado de caça, de luta ou de corte sem um alvo que existe, nem preso nele além do tempo dele (S2);
//   · o gesto do cérebro e da luta é um que a espécie faz (o qa.js já confere; aqui, o gesto segurado de um estado que acabou).
//   · o bicho selvagem e a pessoa (D-297b, D-297c): nenhum leão, tigre, urso, lobo, elefante, hipopótamo, javali, cervo, zebra…
//     à vontade a um braço de uma pessoa por mais de oito segundos (S3) — ele a vê e reage: vigia, recua, foge, ameaça, investe
//     ou caça; e as vezes que gente o feriu (mente.mh) de 0 a 5 (S2).
// O que guarda entre duas olhadas (desde quando cada um está num estado, desde quando o laço da mãe aponta para ninguém) fica
// aqui, nunca no mundo, e recomeça com um mundo novo, um save aberto ou um relógio que voltou atrás.
(function () {
  if (!window.QA || !QA.more) return;
  const fin = x => typeof x === 'number' && isFinite(x);
  let since = new Map(), orphan = new Map(), ease = new Map(), pS = null, pC = -1;
  // (the longest a beast stays in each state of the brain and the fight, in seconds of the clock, with room)
  const LIMIT = { hold: 110, contest: 70, court: 80, stand: 40, trail: 100, patrol: 70, play: 40, digest: 200, wait: 40, eye: 30, bluff: 10 }; // (not the walk off: wolves that hover at the edge of a person's ground back off again and again)
  const TARGET = { chase: 1, stalk: 1, flank: 1, pounce: 1, hold: 1, strike: 1, trail: 1, stand: 1, contest: 1, court: 1, play: 1, young: 1, suckle: 1, eye: 1, bluff: 1 };
  // (the states of a beast at its ease: a wild hunter in one of them with a person at arm's length, for seconds on end, is the
  // old walk beside people as if nobody were there — D-297b)
  const EASE = { idle: 1, wander: 1, graze: 1, rest: 1, sleep: 1, groom: 1, social: 1, play: 1, seek: 1, range: 1, shun: 1, patrol: 1, mark: 1, heat: 1, court: 1, nurse: 1, suckle: 1, hide: 1, watch: 1, digest: 1 };
  const rule = function (add, s) {
    const A = G.Animals; if (!A || !G.Mente || !G.Luta) return;
    if (s !== pS || s.clock < pC) { since = new Map(); orphan = new Map(); ease = new Map(); }
    if (s.clock - pC > 15) { since = new Map(); ease = new Map(); } // (how long in a state is judged only between looks close together: T-1310)
    const now = new Map(), orph = new Map(), easeNow = new Map(); const holders = new Map();
    for (const a of s.animals.values()) {
      const nm = `${a.kind}#${a.id}`;
      // ---- the hold, from the held one's side
      const D = A.DEF[a.kind];
      const own = D && (D.cls === 'land' || D.cls === 'amph') && !D.dom && !D.town && !a.dom; // (it has the step that lets go)
      if (a.caught) {
        const h = s.animals.get(a.caught); const r = a.wnd && a.wnd.h;
        if (a.dead) add('luta', 1, `${nm} morto e ainda seguro por #${a.caught}`, a.id);
        else if (!own) add('luta', 1, `${nm} (que não tem o passo que se solta) seguro por #${a.caught} — nenhum bicho de casa, da cidade, do mar ou do céu é pegado assim`, a.id);
        else if (h && !h.dead && h.state === 'hold' && h.target === a.id) {
          if (!r || r[0] !== h.id) add('luta', 2, `${nm} seguro por #${h.id} sem a marca da presa (a.wnd.h) dizer o mesmo`, a.id);
          const E = A.DEF[h.kind]; const far = G.dist(a.x, a.y, h.x, h.y);
          if (D && E && far > (D.size + E.size) * 0.6 + 0.6) add('luta', 2, `${nm} seguro por ${h.kind}#${h.id} a ${far.toFixed(2)} dele (os dois corpos de uma pegada ficam juntos)`, a.id);
        }
      } else if (a.wnd && a.wnd.h && !a.dead) add('luta', 2, `${nm} com a marca de presa segura (#${a.wnd.h[0]}) e ninguém a segurando`, a.id);
      // (a prey dead this very step is the holder's meal at its next: not a hold gone wrong)
      if (a.state === 'hold' && !a.dead && !a.held) { const p = s.animals.get(a.target); if (!p || (p.caught !== a.id && !p.dead)) add('luta', 2, `${nm} em «hold» sem presa segura (alvo ${a.target})`, a.id); holders.set(a.target, (holders.get(a.target) || 0) + 1); }
      // ---- the mind
      const m = a.mind;
      if (m) {
        for (const k of ['st', 'en', 'f', 'g', 'rk', 'so']) { const v = m[k]; if (!fin(v)) add('mente', 1, `${nm}: a mente.${k} = ${v}`, a.id); else if (v < -1e-6 || v > 1 + 1e-6) add('mente', 2, `${nm}: a mente.${k} = ${v} fora de 0 a 1`, a.id); }
        if (m.sx !== 0 && m.sx !== 1) add('mente', 2, `${nm}: o sexo ${m.sx}`, a.id);
        for (const k of ['es', 'pg', 'mk', 'wn']) if (!fin(m[k])) add('mente', 1, `${nm}: a mente.${k} = ${m[k]}`, a.id);
        if (m.mh !== undefined && (!fin(m.mh) || m.mh < 0 || m.mh > 5)) add('mente', 2, `${nm}: a mente.mh = ${m.mh} (as vezes que gente o feriu, de 0 a 5)`, a.id);
        if (m.es > 0 && m.pg > 0) add('mente', 2, `${nm}: no cio e prenhe ao mesmo tempo`, a.id);
        if (m.pg > 0 && !m.pa) add('mente', 2, `${nm}: prenhe sem pai`, a.id);
        if (m.pg > 0 && m.sx !== 0) add('mente', 2, `${nm}: um macho prenhe`, a.id);
        if (m.mom && !a.dead) { const mo = A.find(m.mom); if (!mo || mo.dead) { const t0 = orphan.get(a.id); const t = t0 === undefined ? s.clock : t0; orph.set(a.id, t); if (s.clock - t > 30) add('mente', 3, `${nm}: a mãe (#${m.mom}) não existe há ${Math.round(s.clock - t)} s e o laço não foi desfeito`, a.id); } }
      }
      // ---- the wounds
      const w = a.wnd;
      if (w) {
        if (!fin(w.b) || !fin(w.l) || !Array.isArray(w.z) || w.z.length !== 6 || !w.z.every(fin)) add('luta', 1, `${nm}: ferida inválida ${JSON.stringify(w).slice(0, 80)}`, a.id);
        else { if (w.b < 0 || w.b > 4.0001) add('luta', 2, `${nm}: sangrando ${w.b} por segundo`, a.id); if (w.l < 0 || w.l > 1.0001 || w.z.some(z => z < 0 || z > 1.0001)) add('luta', 2, `${nm}: ferida fora de 0 a 1`, a.id); if ((w.j !== undefined && !fin(w.j)) || (w.v !== undefined && !fin(w.v))) add('luta', 1, `${nm}: a mandíbula ou o veneno não finitos`, a.id); }
      }
      // ---- the states: a target, and an end
      if (!a.dead && (LIMIT[a.state] || TARGET[a.state])) {
        const p = since.get(a.id); const t = p && p.st === a.state ? p.t : s.clock; now.set(a.id, { st: a.state, t });
        if (LIMIT[a.state] && s.clock - t > LIMIT[a.state]) add('luta', 2, `${nm} preso em «${a.state}» há ${Math.round(s.clock - t)} s`, a.id);
        // (a target gone this very step — swallowed, into a den — is let go at the next: only one gone for seconds is wrong)
        if (TARGET[a.state] && a.target && s.clock - t > 3 && !s.animals.get(a.target) && !s.villagers.get(a.target) && !A.find(a.target)) add('luta', 2, `${nm} em «${a.state}» com um alvo que não existe (#${a.target})`, a.id);
      }
    }
    for (const [id, n] of holders) if (n > 1) add('luta', 1, `#${id} seguro por ${n} ao mesmo tempo`, id);
    // ---- the wild beast and the person: never at its ease beside one (D-297b, D-297c) — the hunters, the giants, the boar, and
    // the kinds that run at three steps or more (the snake lies still in the grass, the monkey comes to look: not these)
    const TP = G.Luta.TEMPER || {};
    if (A.nearMan) for (const a of s.animals.values()) {
      const tp = TP[a.kind]; if (!(tp === 'hunt' || tp === 'giant' || tp === 'boar' || (tp === 'flight' && (A.DEF[a.kind].fear || 0) >= 3))) continue;
      if (a.dead || !EASE[a.state] || a.tamed || a.dom || a.summoned || a.raid || a.legend || a.caught || a.held || a.mig || a.z > 3 || a.grown < 0.6 || a.angry > 0) continue;
      if (a.kind === 'croc' && s.type[G.W.idx(a.x, a.y)] <= G.T.RIVER) continue; // (the croc in the water: its lurk is its watch)
      let v = null; A.nearMan(a.x, a.y, 2.5, q => { if (!v && !q.dead && !q.inside && !q.aboard && !q.held && !q.air && G.dist2(q.x, q.y, a.x, a.y) < 6.25) v = q; });
      if (!v) continue;
      const p = ease.get(a.id); const t = p && p.v === v.id ? p.t : s.clock; easeNow.set(a.id, { v: v.id, t });
      if (s.clock - t > 8) add('mente', 3, `${a.kind}#${a.id} em «${a.state}» a ${G.dist(a.x, a.y, v.x, v.y).toFixed(1)} de ${v.name || 'uma pessoa'} há ${Math.round(s.clock - t)} s, como se ninguém estivesse ali`, a.id);
    }
    since = now; orphan = orph; ease = easeNow; pS = s; pC = s.clock;
  };
  QA.more.push(rule); QA.mente = rule;
})();
  // ---- qa/corpo-fera-inv.js ----
// corpo-fera-inv: as regras do verificador do corpo diante das feras (D-330 a D-334) — carregado depois do qa/qa.js (QA.more),
// juntado a ele pelo qa/junta-inv.js. Lê o corpo encarnado, os bichos e o G.Corpo — nenhuma pergunta muda o mundo. O sistema
// «corpo-fera»:
//   · o corpo nunca dentro de um bicho (S2): o círculo do corpo que o deus vive não entra mais de 12 cm na pegada de um bicho que
//     fica no caminho (G.Corpo.stands: os pequenos, as cobras, as aves do chão e as carcaças pequenas não contam) — o dono
//     entrou num hipopótamo no rio;
//   · nenhum golpe esquecido (S3): um golpe dado ao corpo (G.Corpo.pending) acerta ou erra no passo em que chega a hora dele —
//     dois segundos depois ainda à espera é golpe preso;
//   · os golpes que o corpo levou (S.avatar.hits) são poucos e com números (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const rule = function (add, s) {
    const Co = G.Corpo; const a = s.avatar; if (!Co || !a) return;
    const v = s.villagers.get(a.id);
    if (v && !v.inside && !v.aboard && !v.ug && !v.held && !v.air && G.Animals && G.Animals.near) {
      const R = Co.BODY_R / Co.TILE;
      G.Animals.near(v.x, v.y, 4, b => {
        if (!Co.stands(b)) return; const f = Co.foot(b); if (!f) return;
        const over = (f[4] + R - Co.near(f, v.x, v.y)[2]) * Co.TILE;
        if (over > 0.12) add('corpo-fera', 2, `${v.name} #${v.id}, o corpo do deus, está ${Math.round(over * 100)} cm dentro de ${G.Animals.DEF[b.kind].nameA} #${b.id} (${b.state})`, v.id);
      });
    }
    for (const p of Co.pending ? Co.pending() : []) if (p.at < s.clock - 2) add('corpo-fera', 3, `um golpe de ${p.kind} #${p.a} no corpo #${p.v} preso: devia ter chegado ${(s.clock - p.at).toFixed(1)} s atrás`, p.v);
    const H = a.hits;
    if (H !== undefined && (!Array.isArray(H) || H.length > 8 || H.some(e => !e || !Number.isFinite(e.n) || !Number.isFinite(e.t) || !Number.isFinite(e.amt) || e.t > s.clock + 1e-6))) add('corpo-fera', 3, 'S.avatar.hits: os golpes que o corpo levou malformados ou demais');
  };
  QA.more.push(rule); QA.corpoFera = rule;
})();
  // ---- qa/anim-inv.js ----
// anim-inv: what must always be true of the people's animation while the game runs (20a, QA.more — loaded after qa/qa.js by
// the tests of the body; to be inlined into qa.js by qa/junta-inv.js at the junction of the wave):
//   · every clip registered whole: no clip refused (a second with one id, keys out of their time, an event out of 0..1, an act
//     shown by two clips — G.Anim3D.clipErr), and every act the table links to a clip links to one that exists (D-342)
//   · the body drawn is the body lived: the controller's feed (G.People3D.avatar) is of the body the player lives now, or of
//     none — never of a body given back, dead, or of a world that ended (L-1112)
(function (G) {
  const inv = function (add, s) {
    const A = G.Anim3D; if (!A || !A.CLIPS) return;
    for (const e of A.clipErr || []) add('animacao', 2, `um clipe recusado: ${e}`);
    const co = A.CLIP_OF || {}; for (const k in co) if (!A.CLIPS[co[k]]) add('animacao', 2, `o ato «${k}» mostra o clipe «${co[k]}», que não existe`);
    const P3 = G.People3D, f = P3 && P3.avatar; if (!f) return;
    const a = s && s.avatar; if (!a) add('animacao', 3, `o desenho de um corpo (#${f.id}) sem ninguém encarnado`);
    else if (f.id !== a.id) add('animacao', 3, `o desenho do corpo #${f.id} com #${a.id} encarnado`);
  };
  G.AnimInv = inv;
  if (typeof QA !== 'undefined' && QA.more) QA.more.push(inv);
})(window.G);
  // ---- qa/movimento-inv.js ----
// movimento-inv: as regras do verificador do movimento do corpo (20b, D-355 a D-369) — carregado depois do qa/qa.js (QA.more),
// juntado a ele pelo qa/junta-inv.js. Lê o controle do corpo que o deus vive (G.Avatar.state(): a memória da vista de um corpo
// que anda) e o mundo — nenhuma pergunta muda nada. Sem corpo vivido, nada a dizer. O sistema «movimento»:
//   · os números do controle são números (S2): o lugar, a altura, o rumo, a velocidade, o giro, a aceleração, o fôlego — um NaN ali
//     leva o corpo do mundo (v.x, v.y) para lugar nenhum;
//   · o corpo do controle é o do mundo (S2): onde o controle tem o corpo é onde o mundo o tem (a menos de um passo: o mundo o escreve
//     a cada passo do corpo);
//   · o fôlego entre 0 e o máximo da pessoa, e sem fôlego só com menos da parte que o devolve (S3, D-361);
//   · a altura desenhada nunca a mais de 0,7 m dos pés (S3, D-356); a esquiva e o pivô com a fase entre 0 e 1 e um tempo (S3, D-363);
//   · o passo nomeado é um dos cinco (S4, D-367).
(function () {
  if (!window.QA || !QA.more) return;
  const GAITS = { parado: 1, andar: 1, trote: 1, disparada: 1, agachado: 1 };
  const rule = function (add, s) {
    const Av = G.Avatar; const a = s.avatar; if (!Av || !Av.on || !a || !Av.state) return;
    const b = Av.state(); if (!b || b.id !== a.id) return; const v = s.villagers.get(a.id); if (!v) return;
    const nm = `${v.name} #${v.id}, o corpo do deus`;
    const nums = { X: b.X, Y: b.Y, Z: b.Z, yaw: b.yaw, vx: b.vx, vz: b.vz, vy: b.vy, yOff: b.yOff, turnV: b.turnV, accX: b.accX, accZ: b.accZ, stamina: b.stamina, yawV: b.yawV };
    const bad = Object.keys(nums).filter(k => nums[k] !== undefined && !Number.isFinite(nums[k]));
    if (bad.length) { add('movimento', 2, `${nm}: o controle tem números que não são números (${bad.join(', ')})`, v.id); return; }
    const L = G.Space ? G.Space.TILE : 4; const off = Math.hypot(b.X / L - v.x, b.Z / L - v.y) * L;
    if (off > 0.75 && !v.held && !v.aboard) add('movimento', 2, `${nm}: o controle o tem a ${off.toFixed(2)} m de onde o mundo o tem`, v.id);
    const max = b.caps ? b.caps.stamina : 100;
    if (b.stamina < -1e-6 || b.stamina > max + 1e-6) add('movimento', 3, `${nm}: o fôlego ${b.stamina.toFixed(1)} fora de 0–${max}`, v.id);
    if (b.winded && b.stamina >= max * ((Av.TUNE && Av.TUNE.winded) || 0.4) + 1) add('movimento', 3, `${nm}: sem fôlego com ${b.stamina.toFixed(1)} de ${max}`, v.id);
    if (Math.abs(b.yOff || 0) > 0.71) add('movimento', 3, `${nm}: a altura desenhada a ${b.yOff.toFixed(2)} m dos pés`, v.id);
    for (const [k, q] of [['esquiva', b.dodge], ['pivô', b.pivot]]) if (q && !(q.u >= 0 && q.u <= 1 && Number.isFinite(q.t) && q.dur > 0)) add('movimento', 3, `${nm}: a ${k} com a fase ${q.u} e o tempo ${q.t}/${q.dur}`, v.id);
    if (b.dodge && b.loco !== 'dodge') add('movimento', 3, `${nm}: uma esquiva guardada fora da esquiva (${b.loco})`, v.id);
    if (b.gait !== undefined && !GAITS[b.gait]) add('movimento', 4, `${nm}: o passo «${b.gait}» não é um dos cinco`, v.id);
  };
  QA.more.push(rule); QA.movimento = rule;
})();
  // ---- qa/inventario-inv.js ----
// inventario-inv: as regras do verificador para o que a pessoa leva e segura (a base do corpo, 20c: D-336, D-370 a D-376) —
// carregado depois do qa/qa.js (QA.more / QA.canonMore), juntado a ele pelo qa/junta-inv.js. Lê os campos do mundo direto (os
// mesmos que o G.Inv lê): um erro do próprio inventário não fica escondido pelo código que ele confere. O sistema «inventario»:
//   · a mochila (v.mochila) é um objeto de chaves conhecidas, na grafia canônica (D-370), cada uma uma contagem finita acima de
//     zero — uma coisa, inteira —, nem água nem moedas (S1/S2); poucas chaves (S3); nunca acima do limite que a pessoa já teve
//     (G.Inv.capPeak: o que os anos tiram do limite fica, D-373) (S2);
//   · o equipamento (v.equip) só tem os seus lugares, o atalho e a marca do kit (S3); cada lugar nomeia uma coisa que cabe nele
//     (S2) e **o que está equipado está na mochila** — nunca mais lugares de uma chave do que a mochila tem dela (S1); uma coisa
//     de duas mãos deixa a outra mão vazia (S2); os cinco atalhos nomeiam coisas da mochila, cada uma uma vez (S3);
//   · uma carga nos braços esvazia as mãos: carga e mão ocupada vistas juntas em duas olhadas seguidas, a 1,5 s do mundo uma
//     da outra, é mão que não largou (S2);
//   · **o livro bate**: o que cada mochila tinha na olhada anterior, mais o que o livro-razão pôs nela e menos o que tirou dela
//     desde então, é o que ela tem agora — uma mochila que muda sem o livro, ou um morto que leva as coisas sem lançamento (S1);
//   · nenhuma coisa no estoque de um povo como coisa: lá ela conta como o bem dela (D-371) (S1);
//   · as portas do inventário pedidas fora do passo do mundo (uma tela que muda o mundo sozinha) (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const fin = x => typeof x === 'number' && isFinite(x);
  const EPS = 1e-4;
  const SLOTS = ['mao', 'outra', 'costas', 'cinto', 'cabeca', 'corpo'], EQ = new Set(SLOTS.concat(['atalhos', 'kit']));
  let snap = null, snapS = null, snapN = 0, both = null; // (the bags at the last look, and the ledger's count then; the loads with full hands)
  QA.more.push(function (add, s) {
    const It = G.Itens, Inv = G.Inv; if (!It || !Inv) return;
    const now = new Map(); const loads = new Map();
    for (const v of s.villagers.values()) {
      const nm = `${v.name} #${v.id}`; const b = v.mochila, e = v.equip;
      if (b !== undefined) {
        if (!b || typeof b !== 'object' || Array.isArray(b)) add('inventario', 1, `${nm}: a mochila não é uma mochila (${JSON.stringify(b).slice(0, 40)})`, v.id);
        else {
          const keys = Object.keys(b); if (keys.length > 48) add('inventario', 3, `${nm}: ${keys.length} chaves na mochila`, v.id);
          const m = {};
          for (const k of keys) {
            const n = b[k];
            if (!fin(n) || n <= EPS) { add('inventario', 1, `${nm}: ${k} = ${n} na mochila`, v.id); continue; }
            if (!It.def(k) || It.canon(k) !== k) add('inventario', 2, `${nm}: chave ${k} na mochila (desconhecida ou fora da grafia canônica)`, v.id);
            else if (k === 'water' || k === 'moedas') add('inventario', 2, `${nm}: ${k} na mochila (a água vai num pote, as moedas no bolso)`, v.id);
            else if (It.THINGS.has(k) && Math.abs(n - Math.round(n)) > EPS) add('inventario', 2, `${nm}: ${n} de ${k} — uma coisa vai inteira`, v.id);
            m[k] = n;
          }
          now.set(v.id, m);
          const w = Inv.weight(v), cap = Inv.capPeak(v); if (w > cap + 0.01) add('inventario', 2, `${nm}: a mochila pesa ${w.toFixed(1)} kg, acima do que ela já aguentou (${cap} kg)`, v.id);
        }
      }
      if (e !== undefined) {
        if (!e || typeof e !== 'object' || Array.isArray(e)) { add('inventario', 1, `${nm}: o equipamento não é um equipamento`, v.id); continue; }
        for (const x in e) if (!EQ.has(x)) add('inventario', 3, `${nm}: lugar desconhecido no equipamento (${x})`, v.id);
        const bag = b && typeof b === 'object' ? b : {}; const used = {};
        for (const sl of SLOTS) {
          const k = e[sl]; if (k === null || k === undefined) continue;
          if (typeof k !== 'string' || !It.THINGS.has(k)) { add('inventario', 2, `${nm}: ${sl} = ${JSON.stringify(k)}`, v.id); continue; }
          if (!It.fits(k, sl)) add('inventario', 2, `${nm}: ${k} não cabe em ${sl}`, v.id);
          used[k] = (used[k] || 0) + 1;
        }
        for (const k in used) if (!(bag[k] + EPS >= used[k])) add('inventario', 1, `${nm}: ${k} equipado em ${used[k]} lugar(es) e ${bag[k] || 0} na mochila — o equipado está sempre na mochila`, v.id);
        const two = k => typeof k === 'string' && It.THINGS.has(k) && It.def(k).maos >= 2;
        if ((two(e.mao) && e.outra) || (two(e.outra) && e.mao)) add('inventario', 2, `${nm}: ${two(e.mao) ? e.mao : e.outra} é de duas mãos e a outra mão segura ${two(e.mao) ? e.outra : e.mao}`, v.id);
        const q = e.atalhos;
        if (q !== undefined && (!Array.isArray(q) || q.length !== 5)) add('inventario', 3, `${nm}: os atalhos não são cinco`, v.id);
        else if (Array.isArray(q)) { const seen = new Set(); for (const k of q) { if (k === null) continue; if (typeof k !== 'string' || !(bag[k] > EPS) || seen.has(k)) { add('inventario', 3, `${nm}: atalho ${JSON.stringify(k)} que não é da mochila (ou repetido)`, v.id); break; } seen.add(k); } }
        if (e.kit !== undefined && !(fin(e.kit) && e.kit >= 0)) add('inventario', 3, `${nm}: a marca do kit é ${JSON.stringify(e.kit)}`, v.id);
        if ((e.mao || e.outra) && v.carry && fin(v.carry.n) && v.carry.n > 1e-6) loads.set(v.id, s.clock);
      }
    }
    // ---- a load in the arms empties the hands (the world's round keeps it within a second)
    if (both && both.s === s) for (const [id, t] of loads) { const t0 = both.m.get(id); if (t0 !== undefined && t - t0 >= 1.5) { const v = s.villagers.get(id); add('inventario', 2, `${v ? v.name : '?'} #${id}: carrega ${v && v.carry ? v.carry.k : '?'} com ${v && v.equip ? v.equip.mao || v.equip.outra : '?'} na mão há ${(t - t0).toFixed(1)} s`, id); } }
    { const m = new Map(); for (const [id, t] of loads) m.set(id, both && both.s === s && both.m.has(id) ? both.m.get(id) : t); both = { s, m }; }
    // ---- the ledger agrees: what each bag had + what the ledger put in − what it took out = what it has now
    const L = s.ledger || []; const lastN = L.length ? L[L.length - 1][0] : (s.ledgerN || 0);
    if (snap && snapS === s && L.length && (L[0][0] <= snapN + 1 || snapN >= lastN)) {
      const delta = new Map();
      for (let i = L.length - 1; i >= 0 && L[i][0] > snapN; i--) {
        const e = L[i]; const k = e[5], n = e[6];
        for (const [ref, sg] of [[e[3], -1], [e[4], 1]]) if (typeof ref === 'string' && ref.charCodeAt(0) === 109 && ref[1] === ':') { const id = +ref.slice(2); const d = delta.get(id) || {}; d[k] = (d[k] || 0) + sg * n; delta.set(id, d); }
      }
      const ids = new Set([...snap.keys(), ...now.keys(), ...delta.keys()]);
      for (const id of ids) {
        const a = snap.get(id) || {}, b = now.get(id) || {}, d = delta.get(id) || {};
        for (const k of new Set(Object.keys(a).concat(Object.keys(b), Object.keys(d)))) {
          const want = (a[k] || 0) + (d[k] || 0), has = b[k] || 0;
          if (Math.abs(want - has) > 0.01) { const v = s.villagers.get(id); add('inventario', 1, `${v ? v.name : 'o morto'} #${id}: ${k} na mochila ${has}, o livro diz ${+want.toFixed(4)} (tinha ${a[k] || 0}, o livro moveu ${+(d[k] || 0).toFixed(4)})`, id); break; }
        }
      }
    }
    snap = now; snapS = s; snapN = lastN;
    // ---- no thing in a people's store as a thing (D-371)
    for (const f of s.factions.values()) for (const k in f.stock || {}) if (It.THINGS.has(k) || It.isThing(k)) { add('inventario', 1, `estoque de ${f.name}: ${k} como coisa (devia contar como ${(It.bemOf(It.canon(k) || k) || {}).k || 'o seu bem'})`); break; }
    for (const o of s.loose || []) if (It.THINGS.has(o.k) && Math.abs(o.n - Math.round(o.n)) > EPS) add('inventario', 3, `no chão #${o.id}: ${o.n} de ${o.k}`);
    // ---- the doors asked from outside the world's step
    if (Inv.outside && Inv.outside() > 0) add('inventario', 3, `${Inv.outside()} pedido(s) às portas do inventário fora do passo do mundo (uma tela que pede sem o Possess.apply)`);
  });
  // (the bags and the equipment go in the save with their people: the canonical state carries them, so a round trip that loses
  // a thing, a place or a quick key is seen — and so is a screen that wrote them)
  QA.canonMore.push(['inventario', () => (G.S ? [...G.S.villagers.values()].filter(v => v.mochila || v.equip).sort((a, b) => a.id - b.id).map(v => {
    const b = v.mochila || {}; const e = v.equip || {};
    return [v.id, Object.keys(b).sort().map(k => k + '=' + Math.round(b[k] * 1e4) / 1e4).join(','), ['mao', 'outra', 'costas', 'cinto', 'cabeca', 'corpo'].map(s => e[s] || '').join('|'), (e.atalhos || []).map(k => k || '').join('|'), e.kit || 0];
  }) : null)]);
})();
  // ---- qa/itens-arte-inv.js ----
// itens-arte-inv: a regra do verificador para a arte das coisas (a base do corpo, 20d: D-385 a D-390) — carregada depois do
// qa/qa.js (QA.more), como as outras; o qa/junta-inv.js a copia para dentro do qa.js. Só lê o mundo e a arte. Tudo o que
// alguém segura, leva às costas ou no cinto, ou veste (G.Inv.held: as coisas dele ou o kit do ofício) tem a sua forma nos três
// níveis e a sua figura; o que está guardado nas costas ou no cinto tem onde ficar no corpo (G.ItemArt.stow).
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const IA = G.ItemArt, It = G.Itens, Inv = G.Inv; if (!IA || !IA.raw || !It || !Inv || !Inv.held) return;
    const seen = new Map(); // (each key judged once a check: the people are many, the keys few)
    const judge = (key, slot) => { const id = key + '@' + slot; if (seen.has(id)) return seen.get(id); let why = null;
      if (!IA.raw(key, 0) || !IA.raw(key, 1) || !IA.raw(key, 2)) why = 'não tem forma';
      else if (!IA.icon(key)) why = 'não tem figura';
      else if ((slot === 'costas' || slot === 'cinto') && !IA.stow(key, slot)) why = `não tem onde ficar ${slot === 'costas' ? 'nas costas' : 'no cinto'}`;
      seen.set(id, why); return why; };
    for (const v of s.villagers.values()) {
      const h = Inv.held(v); if (!h) continue;
      for (const slot of It.SLOTS) { const k = h[slot]; if (!k || !It.isThing(k)) continue; const why = judge(k, slot);
        if (why) { add('itens-arte', 3, `${v.name}#${v.id}: ${k} (${It.SLOT_NOME[slot] || slot}) ${why}`, v.id); break; } }
    }
  });
})();
  // ---- qa/origem-inv.js ----
// origem-inv: as regras do verificador para a origem das coisas (a parte 20h; D-440, D-441 a D-447) — carregado depois do
// qa/qa.js (QA.more), juntado a ele pelo qa/junta-inv.js. Lê os campos do mundo direto (S.orig, o livro-razão, as mochilas, as
// casas, os armazéns): um erro do próprio G.Origem não fica escondido pelo código que ele confere. O sistema «origem»:
//   · cada divisão (S.orig.p) guarda partes conhecidas do seu bem (o cereal de cada campo, o peixe, a carne…; o bronze, o ferro, a
//     pedra das ferramentas e das armas), cada uma uma contagem finita acima de zero (S2);
//   · **a divisão de cada armazém soma a contagem**: o que as partes de um armazém de povo dizem é o que ele tem, sempre que a
//     contagem não mudou desde que as partes foram feitas (S1);
//   · **nenhuma coisa de um material que o povo nunca teve**: o bronze, o ferro, o couro, o ouro de uma coisa na mochila, na casa,
//     ou das ferramentas e armas de um armazém, entrou no povo (S.orig.had: o livro sabe) (S2); e o kit que se desenha também (S2);
//   · **o livro sabe de onde vem**: o minério, o cobre, o estanho, a prata e o ouro nascem só da mina (ou da veia de uma caverna) — nada
//     feito do nada com outro código —, ou voltam: o tesouro velho de uma caverna, o que um bando levou (nunca mais do que ele tinha) e
//     o ouro de uma chuva debaixo de uma obra (só onde choveu) (T-2550, T-2552); as ferramentas e as armas de metal nascem só da fornada da forja que gastou o seu metal (o
//     estanho da liga no bronze), ou voltam de uma coisa feita delas (S2);
//   · as armas e as ferramentas de origem desconhecida (que nada no mundo de agora faz) (S3);
//   · **as fibras e o pano** (I-2, a frente V; D-1060 a D-1064): o linho e o algodão nascem só da colheita (S2); o tecido, só da
//     fornada do tear que gastou a sua fibra, ou volta de uma coisa feita dele (S2); o pano de uma fibra num armazém é de um povo
//     que a teve (S2); o linhal está na beira da água doce e o algodoal no chão quente (S3); o que a roupa e a vela dizem do pano de
//     um povo é uma fibra de que ele teve o pano — nunca a de um campo verde nem a de um tear vazio (S2; L-2304) —, e cada
//     pessoa veste o do seu povo: a fibra do registro do dia, nenhuma onde o povo não tece (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const fin = x => typeof x === 'number' && isFinite(x);
  const EPS = 1e-4;
  const ORE = { minerio: 1, cobre: 1, estanho: 1, prata: 1, ouro: 1 };
  const ORE_OK = { mina: 1, desfeito: 1, teste: 1 };
  // (the one find that is no mine's: what an old people left in a cave when the world was made — a green bronze sword, an idol of gold —,
  // each treasure once, on its own day, and no more than it holds: T-2550)
  const doCave = (k, n, day) => { const C = G.Caves, T = C && C.TREASURE; if (!T) return false;
    for (const cv of C.all()) for (const t of cv.treasures || []) { const d = t.found && T[t.kind]; if (d && d.good === k && Math.abs(t.found - day) < 1.01 && n <= d.n + EPS) return true; }
    return false; };
  // (and two that come back, T-2552: what a band of the caves took — 'resgate', no more than the bands hold, with the tombs they may open, and what the ledger shows them taking
  // since the last look —, and the gold of a rain found under a new wall — only where it fell: its rain still runs, or the chronicle told of it that day)
  const guardado = () => { const h = {}, put = (k, n) => { if (n > 0) h[k] = (h[k] || 0) + n; }; if (G.Caves) for (const cv of G.Caves.all()) { const b = cv.bandits; if (b) for (const k in b.loot) put(k, b.loot[k]); for (const t of cv.tombs || []) if (!t.robbed) { put('ouro', (t.gold || 0) - (t.jo || 0)); put('joias', t.jo || 0); } } return h; };
  const choveu = (s, day) => !!(s.gifts && s.gifts.rains.some(r => r.found > 0)) || (s.history || []).some(h => h.ic === 'gold' && Math.abs(day - h.d) < 1.01);
  const METAL_GOOD = { armas: 1, ferramentas: 1 };
  const FIELD = { linho: 1, algodao: 1 }, FIELD_OK = { colheita: 1, desfeito: 1, teste: 1 }, FIBRE = ['la', 'linho', 'algodao'], GROWS = { flax: 'linho', cotton: 'algodao' };
  let seenN = 0, seenS = null, seenH = {}; // (the ledger's count at the last look, and what the bands held then)
  QA.more.push(function (add, s) {
    const O = G.Origem, It = G.Itens; if (!O || !It) return;
    const o = s.orig; if (!o) return;
    const D = G.Depot;
    // (the parts: known, finite, above zero)
    for (const ref in o.p || {}) {
      const h = o.p[ref]; if (!h || typeof h !== 'object') { add('origem', 2, `${ref}: a divisão não é um objeto`); continue; }
      for (const k in h) {
        if (!O.KEPT[k]) { add('origem', 2, `${ref}: divisão de um bem que não se divide (${k})`); continue; }
        for (const t in h[k]) { const n = h[k][t]; if (!O.KEPT[k][t]) add('origem', 2, `${ref}: parte desconhecida «${t}» de ${k}`); else if (!fin(n) || n <= 0) add('origem', 2, `${ref}: ${k}.${t} = ${n}`); }
      }
    }
    // (each people's store: the parts add up to what it has — when the count has not changed since they were made)
    const T = o.t || {};
    for (const f of s.factions.values()) for (const k in O.KEPT) {
      const ref = 'f:' + f.id; const t = T[ref + '|' + k]; const now = f.stock[k] || 0;
      if (t === undefined || Math.abs(now - t) > 1e-6) continue;
      const p = (o.p[ref] && o.p[ref][k]) || {}; let sum = 0; for (const x in p) sum += p[x];
      if (Math.abs(sum - now) > 0.01) add('origem', 1, `${f.name}: a divisão de ${k} soma ${sum.toFixed(2)} e o armazém tem ${now.toFixed(2)}`);
    }
    // (no thing of a material the people never had: the bags, the houses, the stores' metal tools and weapons, the kit drawn)
    const had = (fid, m) => !!(o.had && o.had[fid] && o.had[fid][m]);
    const needs = m => m === 'bronze' || m === 'ferro' || m === 'couro' || m === 'ouro' || m === 'barro';
    const facOfSet = id => { const st = s.settlements.get(id); return st ? st.fac : 0; };
    for (const v of s.villagers.values()) {
      const fid = facOfSet(v.set); if (!fid) continue;
      const b = v.mochila;
      if (b && typeof b === 'object') for (const k in b) { if (!It.THINGS.has(k) || !(b[k] > EPS)) continue; const m = It.def(k).mat; if (needs(m) && !had(fid, m)) add('origem', 2, `${v.name} #${v.id}: ${k} na mochila, e o povo dele nunca teve ${m}`, v.id); }
      if (!G.Inv || v.age < 2) continue;
      const kit = G.Inv.kit(v); const arts = G.Inv.artsOf(v);
      for (const sl of G.Inv.SLOTS) { const k = kit[sl]; if (!k || !It.THINGS.has(k)) continue; const m = It.def(k).mat; if (!O.matOK(fid, m, arts)) add('origem', 2, `${v.name} #${v.id}: o kit desenha ${k} (${sl}), e o povo dele não tem ${m}`, v.id); }
    }
    for (const bd of s.buildings.values()) {
      const I = bd.inv; if (!I) continue; const fid = facOfSet(bd.set); if (!fid) continue;
      for (const k in I) { if (!It.THINGS.has(k) || !(I[k] > EPS)) continue; const m = It.def(k).mat; if (needs(m) && !had(fid, m)) add('origem', 2, `${bd.type} #${bd.id}: ${k} guardado, e o povo nunca teve ${m}`); }
    }
    for (const f of s.factions.values()) for (const k in METAL_GOOD) {
      const p = (o.p['f:' + f.id] && o.p['f:' + f.id][k]) || {};
      for (const m of ['bronze', 'ferro']) if (p[m] > EPS && !had(f.id, m)) add('origem', 2, `${f.name}: ${k} de ${m} no armazém, e o povo nunca teve ${m}`);
      if (p['?'] > 0.01) add('origem', 3, `${f.name}: ${p['?'].toFixed(1)} de ${k} de metal desconhecido`);
    }
    // (the cloth: of a fibre the people had woven; what its clothes are drawn of, a fibre it has or had; the fields of fibre on their ground)
    for (const bd of s.buildings.values()) { if (!(bd.built && bd.type === 'plantacao' && GROWS[bd.crop])) continue;
      if (bd.crop === 'cotton') { const bi = s.biome ? s.biome[(bd.y + 1) * G.N + bd.x + 1] : 4; if (s.day - (bd.born || 0) < 1 && bi !== 4 && bi !== 5 && bi !== 6) add('origem', 3, `algodoal #${bd.id} em ${bd.x},${bd.y} fundado em chão frio (bioma ${bi})`); continue; } // (as it is founded: the god may freeze the land under it afterwards)
      let near = false; for (let y = bd.y - 3; y < bd.y + 6 && !near; y++) for (let x = bd.x - 3; x < bd.x + 6; x++) if (G.W.inb(x, y) && s.type[y * G.N + x] === G.T.RIVER) { near = true; break; }
      if (!near) add('origem', 3, `linhal #${bd.id} em ${bd.x},${bd.y} longe da água doce`); }
    for (const f of s.factions.values()) {
      if (o.tear && o.tear[f.id] && !had(f.id, o.tear[f.id])) add('origem', 2, `${f.name}: o tear teceu ${o.tear[f.id]} por último, e o povo nunca o teve`);
      if (o.pano) { const p = (o.p['f:' + f.id] && o.p['f:' + f.id].tecido) || {}; for (const t of FIBRE) if (p[t] > EPS && !had(f.id, t)) add('origem', 2, `${f.name}: pano de ${t} no armazém, e o povo nunca o teve`); if (p['?'] > 0.01) add('origem', 3, `${f.name}: ${p['?'].toFixed(1)} de pano de fibra desconhecida`); }
      const w = f.eco && f.eco.last && f.eco.last.veste, t = w && w.fibra; if (!t || !O.pano || f.alive === false) continue;
      if (!FIBRE.includes(t)) add('origem', 2, `${f.name}: vestido de «${t}»`);
      else if (O.pano(f.id) && !had(f.id, t)) add('origem', 2, `${f.name}: vestido de ${t}, e nunca teve o pano dela`);
      if (w.vem !== undefined && (!FIBRE.includes(w.vem) || w.vem === t || !(w.dias >= 1 && w.dias < O.VESTE.dias))) add('origem', 3, `${f.name}: o pano que vem é «${w.vem}» há ${w.dias} dias, vestido de ${t}`);
    }
    if (G.Atmos && G.Atmos.dress) { let nd = 0; for (const v of s.villagers.values()) { if (nd > 2) break; const f = v.set ? s.factions.get(facOfSet(v.set)) : null; const w = f && f.eco && f.eco.last && f.eco.last.veste; if (!w || typeof w !== 'object') continue;
      const want = w.fibra === undefined ? 'la' : w.fibra, wv = (w.tear > 0 || w.pano >= 1) && !!want, D1 = G.Atmos.dress(v); if (D1.weave !== wv || D1.fibra !== (wv ? want : null)) { nd++; add('origem', 3, `${v.name} #${v.id}: vestido de ${D1.fibra || 'pano nenhum'}, e o pano do povo dele é ${wv ? want : 'nenhum'}`, v.id); } } }
    // (the ledger since the last look: the ores only from the mine; the metal tools and weapons only from the forge's batch that
    // used its metal, or back from a thing made of them)
    if (seenS !== s) { seenS = s; seenN = s.ledgerN || 0; seenH = guardado(); }
    const L = D.ledger(); const from = seenN; seenN = s.ledgerN || 0;
    const H = seenH, corte = L.length > 0 && L[0][0] > from + 1; seenH = guardado(); // (corte: lines already let go since the last look — what the bands took meanwhile cannot be counted)
    for (let i = 0; i < L.length; i++) {
      const e = L[i]; if (e[0] <= from) continue;
      if (e[4] === '@uso' && (e[8] === 'bandidos' || e[8] === 'tumulo')) H[e[5]] = (H[e[5]] || 0) + e[6];
      if (e[3] !== '@mundo') continue;
      const k = e[5], code = e[8];
      if (code === 'resgate') { if (!corte && (H[k] || 0) + 0.01 < e[6]) add('origem', 2, `${e[6]} de ${k} de volta de um bando que só tinha ${(H[k] || 0).toFixed(2)} (para ${e[4]})`); H[k] = (H[k] || 0) - e[6]; continue; }
      if (ORE[k] && !ORE_OK[code] && !(code === 'achado' && doCave(k, e[6], e[1])) && !(code === 'ouro-achado' && k === 'ouro' && choveu(s, e[1]))) add('origem', 2, `${k} feito do nada (código «${code}», para ${e[4]}): o minério só sai da mina`);
      if (FIELD[k] && !FIELD_OK[code]) add('origem', 2, `${k} feito do nada (código «${code}», para ${e[4]}): a fibra só nasce do campo`);
      if (k === 'tecido' && code !== 'desfeito' && code !== 'teste') {
        if (code === 'fornada') { const op = G.Act.get(e[7]); const R = op && G.Oficio ? G.Oficio.rx(op) : null; if (op && (!R || R.k !== k || !FIBRE.includes(R.mat) || !(op.data.usado > EPS))) add('origem', 2, `tecido de uma fornada que não gastou fibra (op ${op.id})`); else if (!op && !e[7]) add('origem', 2, `tecido de uma fornada sem operação (para ${e[4]})`); }
        else { let ok = false; for (let j = i - 1; j >= Math.max(0, i - 3) && !ok; j--) { const pr = L[j]; ok = pr[4] === '@uso' && pr[8] === code; } if (!ok) add('origem', 2, `tecido feito do nada (código «${code}», para ${e[4]})`); }
      }
      if (METAL_GOOD[k] && code !== 'desfeito' && code !== 'teste') {
        if (code === 'fornada') {
          // (an operation let go since — kept a day and a half — can no longer be asked: only one still kept is judged)
          const op = G.Act.get(e[7]); const d = op && op.data; const R = op && G.Oficio ? G.Oficio.rx(op) : null;
          if (op && (!R || R.k !== k)) add('origem', 2, `${k} de uma fornada que não é da forja (op ${e[7]})`);
          else if (op && R.mat && !(d.usado > EPS)) add('origem', 2, `${k} de ${R.mat} de uma fornada que não gastou o seu metal (op ${op.id})`);
          else if (op && R.mat === 'bronze' && !(d.liga > EPS)) add('origem', 2, `${k} de bronze de uma fornada sem o estanho da liga (op ${op.id})`);
          else if (!op && !e[7]) add('origem', 2, `${k} de uma fornada sem operação (para ${e[4]})`);
        } else {
          // (a thing back into a store: a line just before is the thing leaving the world, with the same cause)
          let ok = false; for (let j = i - 1; j >= Math.max(0, i - 3) && !ok; j--) { const pr = L[j]; ok = pr[4] === '@uso' && pr[8] === code && It.THINGS.has(pr[5]) && (It.feitoDe(pr[5]) || []).some(x => x.k === k); }
          if (!ok) add('origem', 2, `${k} de metal feito do nada (código «${code}», para ${e[4]})`);
        }
      }
    }
  });
})();
  // ---- qa/combate-inv.js ----
// combate-inv: as regras do verificador do combate do corpo (20f, D-410 a D-424) — carregado depois do qa/qa.js (QA.more),
// juntado a ele pelo qa/junta-inv.js. Lê o registro do combate (S.combate: o duelo, as flechas no ar, as brigas) e o mundo —
// nenhuma pergunta muda nada. O sistema «combate»:
//   · toda flecha no ar é de alguém e é uma flecha (S2): uma chave do catálogo, uma só, números que são números, no mapa, voando
//     há menos do que voa uma flecha — e só com um corpo vivido para voá-la (fora dele, todas descem onde estão);
//   · o lugar 'a:' do livro tem só o que as flechas no ar têm (S2: o livro e o registro, a mesma conta);
//   · o duelo é do corpo vivido, com alguém vivo, dos dois povos em paz (S2), e quem duela luta com o corpo — a tarefa do duelo (S3);
//   · quem briga com alguém (a resposta de um golpe) existe e luta com ele (S3);
//   · a guarda erguida é do corpo vivido (S2), e nenhuma porta do combate foi pedida de fora do passo do mundo (S3);
//   · o tranco de alguém dura segundos, não dias (S3): v.stagT no máximo cinco segundos do mundo adiante.
(function () {
  if (!window.QA || !QA.more) return;
  const fin = x => typeof x === 'number' && isFinite(x);
  const rule = function (add, s) {
    const Cb = G.Combate; if (!Cb) return;
    const c = s.combate; const body = s.avatar ? s.villagers.get(s.avatar.id) : null;
    if (c) {
      if (!Array.isArray(c.fl) || !Array.isArray(c.br)) { add('combate', 1, 'S.combate sem as listas das flechas e das brigas'); return; }
      const TL = Cb.TILE || 4;
      for (const f of c.fl) {
        const nm = `flecha#${f && f.id}`;
        if (!f || !fin(f.id) || !(G.Itens.THINGS.has(f.k) && G.Itens.def(f.k).kind === 'flecha') || !(f.n === 1)) { add('combate', 2, `${nm}: no ar sem ser uma flecha (${f && f.k} × ${f && f.n})`); continue; }
        const bad = ['X', 'Y', 'Z', 'vx', 'vy', 'vz', 't'].filter(k => !fin(f[k])); if (bad.length) { add('combate', 2, `${nm}: números que não são números (${bad.join(', ')})`); continue; }
        if (!G.W.inb(f.X / TL, f.Z / TL)) add('combate', 2, `${nm}: fora do mapa, em ${(f.X / TL).toFixed(1)},${(f.Z / TL).toFixed(1)}`);
        if (f.t > (Cb.FLY || 4) + 0.5) add('combate', 2, `${nm}: voando há ${f.t.toFixed(1)} s (uma flecha voa no máximo ${Cb.FLY} s)`);
        if (!body) add('combate', 2, `${nm}: no ar sem um corpo vivido que a voe (devia ter descido onde estava)`);
        if (!s.villagers.has(f.by) && !s.dead.has(f.by)) add('combate', 3, `${nm}: de alguém que não existe (#${f.by})`);
      }
      const ids = new Set(c.fl.map(f => f.id));
      if (G.Depot && G.Depot.total && G.Depot.KINDS.includes('a')) for (const f of c.fl) if (Math.abs((G.Depot.get('a:' + f.id, f.k) || 0) - f.n) > 1e-6) add('combate', 2, `flecha#${f.id}: o livro tem ${G.Depot.get('a:' + f.id, f.k)} no lugar dela, o registro ${f.n}`);
      void ids;
      const d = c.duel;
      if (d) {
        const a = s.villagers.get(d.a), o = s.villagers.get(d.o);
        if (!a || !o) add('combate', 2, `o duelo de #${d.a} e #${d.o}: um dos dois não existe`);
        else if (!s.avatar || s.avatar.id !== d.a) add('combate', 2, `o duelo de ${a.name} e ${o.name}: não é do corpo vivido`);
        else {
          if (G.Fac.idOfV(a) && G.Fac.idOfV(o) && G.Fac.idOfV(a) !== G.Fac.idOfV(o)) { const r = G.Fac.get(G.Fac.idOfV(a)); const rel = r && r.rel && r.rel[G.Fac.idOfV(o)]; if (rel && rel.st === 'guerra') add('combate', 2, `o duelo de ${a.name} e ${o.name}: os povos deles estão em guerra`); }
          if (!(o.task && o.task.type === 'combat' && o.task.id === a.id && o.task.duel)) add('combate', 3, `o duelo de ${a.name} e ${o.name}: ${o.name} não luta com o corpo (${o.task ? o.task.type : 'sem tarefa'})`);
        }
      }
      for (const q of c.br) {
        const o = s.villagers.get(q.id); if (!o) { add('combate', 3, `briga de #${q.id}: não existe`); continue; }
        if (!(o.task && o.task.type === 'combat' && o.task.id === q.foe && o.task.brawl)) add('combate', 3, `briga de ${o.name} #${o.id}: não briga com #${q.foe} (${o.task ? o.task.type : 'sem tarefa'})`);
      }
    }
    const g = Cb.guarding && Cb.guarding(); if (g && (!s.avatar || s.avatar.id !== g.id)) add('combate', 2, `a guarda erguida de #${g.id}, que não é o corpo vivido`);
    const st = Cb.stats ? Cb.stats() : null; if (st && st.outside > 0) add('combate', 3, `${st.outside} porta(s) do combate pedida(s) de fora do passo do mundo`);
    for (const v of s.villagers.values()) if (v.stagT && v.stagT > s.clock + 5) add('combate', 3, `${v.name} #${v.id}: o tranco até ${(v.stagT - s.clock).toFixed(1)} s adiante`, v.id);
  };
  QA.more.push(rule); QA.combate = rule;
  // (the save's round trip sees the fight's record too)
  if (QA.canonMore) QA.canonMore.push(['combate', () => { const c = G.S && G.S.combate; if (!c) return null; return { duel: c.duel ? [c.duel.a, c.duel.o] : null, fl: c.fl.map(f => [f.id, f.k, f.n, Math.round(f.X * 100), Math.round(f.Z * 100)]), br: c.br.map(q => [q.id, q.foe]) }; }]);
})();
  // ---- qa/interacao-inv.js ----
// interacao-inv: as regras do verificador para a interação do corpo com o ambiente (20e, D-395 a D-409) — carregado depois do
// qa/qa.js (QA.more), como os outros; o qa/junta-inv.js o copia para dentro do qa.js. Só lê o mundo.
//   · o que está no chão (S.loose, fora das caixas de um serviço) é uma coisa ou um bem do catálogo, em quantidade que se pega,
//     num lugar do mapa — o que o corpo pega e larga passa por ali;
//   · as mãos movem as coisas pelas portas certas, no livro: o que se dá vai de uma mochila para outra (G.Inv.give, «dar»), o que
//     se apanha do chão vai do chão para uma mochila («apanhou»), o que se guarda ou se tira de uma casa, uma prateleira, uma
//     banca vai entre a mochila e esse lugar («guardou» / «pegar») — nunca para o estoque do povo como coisa (D-371);
//   · os feitos das mãos do corpo (deu, pegou do chão, guardou, bateu à porta) são contas inteiras, nunca negativas;
//   · quem está dentro de um prédio não tem uma tarefa de conversa nem de resposta com o corpo: as pessoas da sala respondem do lugar (I, L-2171).
(function () {
  if (!window.QA || !QA.more) return;
  const fin = x => typeof x === 'number' && isFinite(x);
  QA.more.push(function (add, s) {
    const It = G.Itens, D = G.Depot; if (!It || !D) return;
    // ---- the ground: what lies there is something a hand can take
    for (const o of s.loose || []) {
      if (o.op) continue;
      if (!It.def(o.k) && o.k !== 'water' && o.k !== 'moedas') add('interacao', 2, `no chão #${o.id}: «${o.k}», que o catálogo não conhece`);
      if (!fin(o.x) || !fin(o.y) || !G.W.inb(o.x, o.y)) add('interacao', 1, `no chão #${o.id}: fora do mapa (${o.x}, ${o.y})`);
    }
    // ---- the doors the hands move things by (the ledger lines of today)
    const L = D.ledger ? D.ledger() : []; const day = s.day; const kind = r => (typeof r === 'string' ? r.split(':')[0] : '');
    for (let i = L.length - 1; i >= 0 && L[i][1] >= day - 1; i--) {
      const e = L[i]; const code = e[8], de = e[3], para = e[4];
      if (code === 'dar' && (kind(de) !== 'm' || kind(para) !== 'm' || de === para)) add('interacao', 1, `o livro: «dar» de ${de} para ${para} — o que se dá vai de uma mochila para a de outra pessoa (G.Inv.give)`);
      // (from the ground always; into a bag — the body's G.Inv.pick — or into the hands of one of the world's people, who picks a
      // plain load up to take it to the store — villagers.js 'apanhar', older than the bag: L-1245)
      if (code === 'apanhou' && (kind(de) !== 'g' || (kind(para) !== 'm' && kind(para) !== 'v'))) add('interacao', 1, `o livro: «apanhou» de ${de} para ${para} — o que se apanha vai do chão para uma mochila (G.Inv.pick) ou para as mãos de quem o leva ao armazém`);
      if ((code === 'guardou' || code === 'pegar') && kind(para) === 'f' && It.THINGS && It.THINGS.has(e[5])) add('interacao', 1, `o livro: uma coisa (${e[5]}) entrou no estoque do povo como coisa por «${code}» (D-371: conta como o seu bem)`);
    }
    // ---- the people of the body's room answer from their place (the wave 4 I, L-2171): an errand of a word with the body — the talk,
    // the answer of a social verb — given to one inside a building walks them out by its door; none such is ever had indoors
    if (s.avatar) for (const o of s.villagers.values()) { const t = o.task; if (o.inside && t && (t.type === 'talk' || t.type === 'resposta') && t.id === s.avatar.id && o.id !== s.avatar.id) add('interacao', 2, `${o.name} (#${o.id}), dentro de um prédio, tem a tarefa «${t.type}» com o corpo — a palavra do corpo o tiraria do lugar (L-2171)`); }
    // ---- the body's deeds of the hands: whole counts
    const a = s.avatar; if (a && a.deeds) for (const k of ['dadiva', 'apanhou', 'guardou', 'porta']) { const n = a.deeds[k]; if (n !== undefined && (!fin(n) || n < 0 || Math.abs(n - Math.round(n)) > 1e-9)) add('interacao', 2, `o feito «${k}» do corpo é ${n}`); }
  });
})();
  // ---- qa/trabalho-inv.js ----
// trabalho-inv: as regras do verificador para os ofícios do corpo (20g: D-425 a D-433) — carregado depois do qa/qa.js (QA.more),
// juntado a ele pelo qa/junta-inv.js. Lê o mundo e o que o G.Inv e o G.Trabalho dizem (só leitura). O sistema «trabalho»:
//   · o que se segura é de verdade (D-426): quem tem as coisas do ofício feitas verdade (equip.kit: o corpo do deus, e quem ele foi)
//     segura na mão só uma coisa da própria mochila — nunca a ferramenta do ofício que não tem (S2);
//   · nenhum trabalho sem a ferramenta que ele pede: o corpo no meio de um golpe de um trabalho que não se faz sem ferramenta
//     (cortar, quebrar, minerar, esfolar) tem uma do tipo — na mochila; a resposta do mundo no contato confere de novo (S2);
//   · o trabalho segurado (G.Trabalho.chain: golpe atrás de golpe) só existe com um corpo vivido (S3);
//   · a carga que o trabalho do corpo pôs nas mãos veio pelo livro: a comida nas mãos do corpo não é de origem desconhecida — a
//     fruta, o peixe, a carne, o grão daquele campo (G.Origem) (S3);
//   · os gestos dos ofícios (onde o 3D está carregado): os atos do mundo que eles tomam — o machado de quem corta, a picareta de
//     quem quebra pedra, a foice de quem colhe — mostram o gesto novo, para o corpo e para as pessoas do mundo (S4).
(function () {
  if (!window.QA || !QA.more) return;
  const TOOL_ONLY = { cortar: 1, quebrar: 1, minerar: 1, esfolar: 1 };
  QA.more.push(function (add, s) {
    const Inv = G.Inv, It = G.Itens, Tr = G.Trabalho; if (!Inv || !It) return;
    // (what anyone with real things holds in the hand: a thing of their own bag — never the trade's unseen tool)
    for (const v of s.villagers.values()) {
      const e = v.equip; if (!e || typeof e !== 'object' || !e.kit) continue;
      const h = Inv.held(v); const b = v.mochila && typeof v.mochila === 'object' ? v.mochila : {};
      for (const sl of ['mao', 'outra']) { const k = h[sl]; if (k && It.THINGS.has(k) && !(b[k] >= 1)) add('trabalho', 2, `${v.name} #${v.id}: segura ${k} na ${sl === 'mao' ? 'mão' : 'outra mão'} sem tê-lo (o ato ${v.act || '—'}; D-426)`, v.id); }
    }
    if (!Tr) return;
    const a = s.avatar && s.villagers.get(s.avatar.id);
    const cur = Tr.now ? Tr.now() : null;
    if (a && cur && TOOL_ONLY[cur.id] && G.Avatar && G.Avatar.busy && G.Avatar.busy()) {
      const t = Tr.tool(a, cur.id); if (!t.key) add('trabalho', 2, `${a.name} #${a.id}: no meio de «${cur.id}» sem a ferramenta que ele pede (D-426)`, a.id);
    }
    if (Tr.chain && Tr.chain() && !a) add('trabalho', 3, 'o trabalho segurado continua sem um corpo vivido', 0);
    if (a && a.carry && a.carry.k === 'food' && a.carry.n > 1e-6 && G.Origem && Tr.last) {
      const l = Tr.last(); const p = G.Origem.parts('v:' + a.id, 'food');
      if (l && l.ok && (p['?'] || 0) > 1e-4 && ['colher', 'pescar', 'esfolar', 'ceifar'].includes(l.id)) add('trabalho', 3, `${a.name} #${a.id}: ${p['?']} da comida nas mãos de origem desconhecida depois de «${l.id}» (o trabalho dá pelo livro, com a origem)`, a.id);
    }
    const A3 = G.Anim3D; if (A3 && A3.CLIP_OF && A3.CLIPS && A3.CLIPS.machado) {
      for (const [act, c] of [['chop', 'machado'], ['cut', 'machado'], ['mine', 'picareta'], ['harvest', 'ceifar']]) if (A3.CLIP_OF[act] !== c) add('trabalho', 4, `o ato «${act}» mostra o clipe «${A3.CLIP_OF[act]}», não o gesto do ofício «${c}» (D-428)`, 0);
    }
  });
})();
  // ---- qa/mata-inv.js ----
// mata-inv: as regras do verificador para a mata (o G.Mata, js/mata.js; D-470 a D-473). O G.Mata só lê o mundo e guarda uma memória
// de regiões de 16 × 16 casas, refeita quando o que a faz muda; estas regras conferem, a cada olhada do verificador, em quatro regiões
// escolhidas pelo dia (nunca por um acaso):
//   · a memória bate com a mata feita do zero agora (G.Mata.fresh) — uma memória atrasada desenharia a mata de ontem;
//   · nada de mata em estrada, prédio, muro e água; a trilha batida (desgaste ≥ 2) aberta;
//   · os caules duros que o corpo não atravessa (Space.stems) nunca em estrada, prédio, trilha ou água, e longe de todo tronco do
//     mundo o bastante para o corpo passar (0,64 m).
// Carregado depois do qa/qa.js (QA.more); o junta-inv.js o leva para dentro do qa.js.
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const Ma = G.Mata; if (!Ma || !s.treeAt || !s.trees) return; const N = G.N, R = Ma.R, T = G.T; const nr = Math.ceil(N / R);
    let nm = 0, nz = 0, ns = 0;
    for (let q = 0; q < 4; q++) {
      const h = G.hash(((s.day | 0) * 4 + q) * 7919 + 13); const rx = Math.floor(h * nr) % nr, ry = Math.floor(G.hash(((s.day | 0) * 4 + q) * 104729 + 7) * nr) % nr;
      const r = Ma.region(rx, ry); if (!r) continue;
      // (one tile of the region against the forest made from nothing)
      const k0 = Math.floor(G.hash(rx * 31 + ry * 17 + (s.day | 0)) * R * R); const i0 = (r.y0 + ((k0 / R) | 0)) * N + r.x0 + k0 % R;
      if (i0 < N * N) { const a = Ma.at(i0), f = Ma.fresh(i0); for (const fd of Ma.FIELDS) if (Math.abs(a[fd] - f[fd]) > 1e-9) { if (nm++ < 2) add('mata', 3, `a memória da mata em ${i0 % N},${(i0 / N) | 0} diz ${fd} ${a[fd].toFixed(2)} e o mundo agora ${f[fd].toFixed(2)}`, i0); break; } }
      for (let k = 0; k < R * R; k++) {
        const x = r.x0 + k % R, y = r.y0 + ((k / R) | 0); if (x >= N || y >= N) continue; const i = y * N + x; const d = r.dens[k];
        if (d && (s.road[i] || s.occ[i] || s.wall[i] || (s.type[i] <= T.RIVER && !(s.dry && s.dry[i])) || G.pathLevel(s.wear[i]) >= 2)) { if (nz++ < 2) add('mata', 3, `mata (${(d / 255).toFixed(2)}) em ${x},${y}, sobre ${s.road[i] ? 'estrada' : s.occ[i] ? 'prédio' : s.wall[i] ? 'muro' : s.type[i] <= T.RIVER ? 'água' : 'trilha batida'}`, i); }
        if (!G.Space || !G.Space.stems) continue;
        for (const st of Ma.stemsOf(i, r)) {
          let why = s.road[i] ? 'estrada' : s.occ[i] ? 'prédio' : G.pathLevel(s.wear[i]) >= 1 ? 'trilha' : s.type[i] <= T.RIVER ? 'água' : '';
          if (!why) for (let dy = -1; dy <= 1 && !why; dy++) for (let dx = -1; dx <= 1; dx++) { const j = (y + dy) * N + x + dx; if (j < 0 || j >= N * N) continue; const t = s.trees.get(s.treeAt[j]); const tr = G.Space.trunk(t); if (tr && Math.hypot(st[0] - t.x * 4, st[1] - t.y * 4) - tr - st[2] < 0.64) { why = `o tronco da árvore #${t.id}, sem lugar para o corpo passar`; break; } }
          if (why && ns++ < 2) add('mata', 2, `um caule duro em ${x},${y} sobre ${why}`, i);
        }
      }
    }
  });
})();
  // ---- qa/ceu-inv.js ----
// ceu-inv: as regras do verificador para o céu, a luz e o ar (21d — D-466, D-520 a D-534). O G.Ceu só lê o mundo; estas regras
// conferem, a cada olhada do verificador, que o que ele responde tem a causa que diz ter — contada aqui de novo, direto dos campos
// do mundo (a chuva, as nuvens do mundo, o relevo, os rios, os biomas, as quedas, o chão queimado), nunca pelo próprio G.Ceu:
//   · com chuva sobre o corpo (a do tempo ou a de uma nuvem do mundo que passa), o céu sobre ele nunca é o de um dia limpo;
//   · o mapa do ar só tem névoa onde a causa existe: o vale (a terra mais baixa que o anel em volta), o rio ou o lago, o pântano,
//     a queda d'água do mundo, a mata úmida debaixo do dossel — num punhado de cantos escolhidos pelo hash, de novo;
//   · nenhum raio desenhado pelo 3D sem um raio do mundo ali há pouco (o chão queimado que o raio deixa na terra);
//   · o mapa do ar e a sombra dos montes que o 3D desenha são da versão do chão de agora (S.typeVer), passados uns segundos;
//   · o vento do céu é o do mundo, o mesmo que os bichos farejam (G.Meio.wind).
// Carregado depois do qa/qa.js (QA.more); o junta-inv.js o leva para dentro do qa.js.
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const Ce = G.Ceu; if (!Ce || !s || !s.H || !s.type) return; const N = G.N, n = N + 1;
    const T = G.T, HM = 1.5;
    // the rain over the body: the sky over it never a fair day's
    const av = s.avatar ? s.villagers.get(s.avatar) : null;
    if (av) { const rainHere = Math.max(s.weather.rain || 0, G.Nature && G.Nature.rainAt ? G.Nature.rainAt(av.x, av.y) : 0);
      const c = Ce.cover(s.time, s.weather, s.clouds.length, s.day, av.x, av.y);
      if (rainHere > 0.3 && c < 0.36 + rainHere * 0.5) add('céu', 3, `chove ${rainHere.toFixed(2)} sobre o corpo e o céu sobre ele é de dia limpo (cobertura ${c.toFixed(2)})`); }
    // the map of the air: every corner with mist has its cause in the world — a handful of corners, by the hash, counted again
    const A = Ce.airMap(); if (A.n !== n) add('céu', 2, `o mapa do ar tem ${A.n} cantos de lado num mapa de ${n}`);
    else {
      const h = (i, j) => s.H[Math.max(0, Math.min(N, j)) * n + Math.max(0, Math.min(N, i))] * HM;
      const tileOf = (i, j, f) => { for (let dj = -1; dj <= 0; dj++) for (let di = -1; di <= 0; di++) { const x = i + di, y = j + dj; if (x >= 0 && y >= 0 && x < N && y < N && f(y * N + x)) return true; } return false; };
      const falls = (s.relief && s.relief.falls) || [];
      for (let k = 0; k < 64; k++) {
        const c = Math.floor(G.hash(k * 131 + (s.day | 0) * 7 + 11) * n * n); if (!(A.dawn[c] + A.last[c] > 0.02)) continue;
        const i = c % n, j = (c / n) | 0; const why = [];
        let ring = 0; for (let a = 0; a < 16; a++) { const an = a / 16 * Math.PI * 2; ring += h(Math.round(i + Math.cos(an) * 8), Math.round(j + Math.sin(an) * 8)); }
        if (ring / 16 - h(i, j) > 1.5) why.push('vale');
        if (tileOf(i, j, t => s.type[t] === T.RIVER)) why.push('rio');
        if (s.biome && tileOf(i, j, t => s.biome[t] === 3)) why.push('pântano');
        if (falls.some(f => Math.hypot(i - f.x - 0.5, j - f.y - 0.5) < 6.5 || Math.hypot(i - f.tx - 0.5, j - f.ty - 0.5) < 6.5)) why.push('queda');
        if (A.cano[c] > 0.3 && G.Mata) why.push('mata');
        if (!why.length) add('céu', 3, `névoa sem causa no canto ${i},${j} do mapa do ar (${(A.dawn[c] + A.last[c]).toFixed(2)})`);
      }
      if (!G.Mata) { let k = 0; for (let c = 0; c < n * n; c += 97) if (A.cano[c] > 0) k++; if (k) add('céu', 3, `o dossel no mapa do ar sem o G.Mata, que é quem o diz (${k} cantos)`); }
    }
    // the 3D's drawn bolts: each where the world struck a moment ago (on the land, a stroke leaves the ground burnt)
    const C3 = G.Ceu3D; if (C3 && C3.live) for (const b of C3.live()) {
      if (s.clock - b.at > 8 || b.at > s.clock + 0.01) add('céu', 3, `um raio desenhado ${(s.clock - b.at).toFixed(1)} s depois do raio do mundo`);
      const x = Math.floor(b.x), y = Math.floor(b.y); if (x < 0 || y < 0 || x >= N || y >= N) continue; const i = y * N + x;
      if (s.type[i] > T.RIVER && s.burnt && !(s.burnt[i] > 0)) add('céu', 3, `um raio desenhado na casa ${x},${y}, onde o mundo não fez cair nenhum (o chão não queimou)`);
    }
    // the 3D's maps of the land: of the land as it is now, a few seconds on
    // (only while the body's view is drawn: off, it keeps the last maps it drew)
    if (C3 && C3.maps && G.Realm && G.Realm.on) { const m = C3.maps(); if (m && m.key && m.key !== Ce.airKey() && s.clock - m.at > 6) add('céu', 3, `o 3D desenha o ar de outra versão do chão (${m.key} ≠ ${Ce.airKey()})`); }
    // one wind: the sky's is the world's, the one the beasts smell by
    if (G.Meio && G.Meio.wind) { const a = Ce.wind(s.weather).a, b = G.Meio.wind().a; let d = Math.abs(a - b) % (Math.PI * 2); if (d > Math.PI) d = Math.PI * 2 - d; if (d > 0.2) add('céu', 4, `o vento do céu (${a.toFixed(2)}) não é o dos bichos (${b.toFixed(2)})`); }
  });
})();
  // ---- qa/geo-inv.js ----
// geo-inv: as regras do verificador para o relevo (o G.Geo, js/geo.js; D-490 a D-499). O G.Geo só lê o mundo e guarda pequenas memórias
// (a dobra das camadas de cada casa, as formações de cada região de 16 × 16 casas); estas regras conferem, a cada olhada do verificador,
// em quatro regiões escolhidas pelo dia (nunca por um acaso):
//   · o entalhe de um penhasco é nada na borda de toda casa que não é entalhada (onde se anda, onde há pedra, estrada, prédio, boca de
//     caverna): o chão desenhado encontra o chão do mundo ao centímetro (S2 — o corpo e as portas pisam ali);
//   · o entalhe é número em todo ponto, e nunca maior que uma camada (S3);
//   · a memória bate com o mundo agora (a rocha e a dobra de uma casa, as formações de uma região: G.Geo.fresh / formsFresh — S3);
//   · cada formação dentro da coluna de uma casa entalhada e longe da borda das casas onde se anda (S3);
//   · a terra além da borda só onde a terra do mapa corre até ela — nunca num mapa de ilhas (S3, D-467).
// Carregado depois do qa/qa.js (QA.more); o junta-inv.js o leva para dentro do qa.js.
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const Ge = G.Geo; if (!Ge || !s.cliff || !s.H) return; const N = G.N, R = Ge.R; const nr = Math.ceil(N / R); const o = [0, 0, 0];
    let ne = 0, nn = 0, nm = 0, nf = 0;
    for (let q = 0; q < 4; q++) {
      const rx = Math.floor(G.hash(((s.day | 0) * 4 + q) * 7919 + 29) * nr) % nr, ry = Math.floor(G.hash(((s.day | 0) * 4 + q) * 104729 + 31) * nr) % nr;
      for (let y = ry * R; y < Math.min(N, ry * R + R); y++) for (let x = rx * R; x < Math.min(N, rx * R + R); x++) {
        const i = y * N + x; if (!Ge.carves(i)) continue;
        // (the edges with a tile not carved: nothing; and the middle a number, no deeper than a layer)
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { if (G.W.inb(x + dx, y + dy) && Ge.carves((y + dy) * N + x + dx)) continue;
          for (let k = 0; k <= 4; k++) { const u = k / 4; const px = dx === 1 ? x + 1 : dx === -1 ? x : x + u, py = dy === 1 ? y + 1 : dy === -1 ? y : y + u; Ge.cliffAt(px, py, o);
            if (Math.abs(o[0]) + Math.abs(o[1]) + Math.abs(o[2]) > 1e-6 && ne++ < 2) add('relevo', 2, `o penhasco entalhado em ${x},${y} sai do chão do mundo (${(o[0]).toFixed(2)} m) na borda com a casa ${x + dx},${y + dy}, onde se anda ou há coisa do mundo`, i); } }
        Ge.cliffAt(x + 0.5, y + 0.5, o);
        if ((!Number.isFinite(o[0] + o[1] + o[2]) || Math.abs(o[0]) > 8 || Math.hypot(o[1], o[2]) > 1.5) && nn++ < 2) add('relevo', 3, `o entalhe do penhasco em ${x},${y} fora da medida (${o.map(v => +(+v).toFixed(2)).join(', ')})`, i);
      }
      // (the memory against the world now: one tile's rock and fold, the region's formations)
      const k0 = Math.floor(G.hash(rx * 31 + ry * 17 + (s.day | 0)) * R * R); const i0 = (ry * R + ((k0 / R) | 0)) * N + rx * R + k0 % R;
      if (i0 < N * N && (i0 % N) < N) { const f = Ge.fresh(i0); if ((f.rock !== Ge.rockAt(i0) || Math.abs(f.fold - Ge.foldAt(i0)) > 1e-6) && nm++ < 2) add('relevo', 3, `a memória do relevo em ${i0 % N},${(i0 / N) | 0} diz a rocha ${Ge.rockAt(i0)} e a dobra ${Ge.foldAt(i0).toFixed(2)}, o mundo agora ${f.rock} e ${f.fold.toFixed(2)}`, i0); }
      const fs = Ge.forms(rx, ry), ff = Ge.formsFresh(rx, ry);
      if (JSON.stringify(fs) !== JSON.stringify(ff) && nm++ < 2) add('relevo', 3, `as formações da região ${rx},${ry} na memória (${fs.length}) não são as do mundo agora (${ff.length})`);
      for (const fm of fs) { const t = G.W.idx(fm.x, fm.y);
        if ((!Ge.carves(fm.i) || t !== fm.i || (fm.kind !== 'arco' && Ge.reach(fm.x, fm.y) < 0.12)) && nf++ < 2) add('relevo', 3, `a formação «${fm.kind}» em ${fm.x.toFixed(1)},${fm.y.toFixed(1)} fora da coluna de uma casa entalhada ou junto da borda de onde se anda`, fm.i); }
    }
    // (the land beyond the edge: none round the island maps)
    if ((s.mapType === 'ilha' || s.mapType === 'arquipelago' || s.mapType === 'mar') && Ge.beyondAny()) add('relevo', 3, `terra além da borda num mapa de ${s.mapType} (D-467: o horizonte de uma ilha é o mar)`);
  });
})();
  // ---- qa/agua-inv.js ----
// agua-inv: as regras do verificador para a água (o G.Agua, js/agua.js, e o desenho dela, js/agua3d.js; D-505 a D-510). O G.Agua só lê
// o mundo e guarda a corrente inteira, refeita quando o chão muda; estas regras conferem, a cada olhada do verificador, em casas escolhidas
// pelo dia (nunca por um acaso):
//   · a memória da corrente bate com a corrente feita do zero agora (G.Agua.fresh) — uma memória atrasada desenharia o rio de ontem;
//   · corrente só na água, com número e no seu limite (0 a 3 m/s, o rumo uma unidade);
//   · cada degrau da água entre duas casas de água, de cima para baixo, nunca numa ponte nem num prédio; toda queda do mundo
//     (S.relief.falls) cujas duas casas ainda são água, em níveis que caem, sem ponte nem prédio, é um degrau — a cachoeira com nome
//     tem a sua lâmina;
//   · a onda desenhada nunca passa de 15 cm (quem nada e o navio ficam no nível plano do mundo: D-506);
//   · o molhado entre 0 e 1, nada na água; nenhuma poça na água, num prédio ou num muro;
//   · com o 3D aberto: o leito que a água lê é o do chão, a água não cobre terra seca nem fica sob prédio, e cada degrau perto do corpo
//     tem a sua lâmina (G.Agua3D.check).
// Carregado depois do qa/qa.js (QA.more); o junta-inv.js o leva para dentro do qa.js.
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const Ag = G.Agua; if (!Ag || !s.wl || !s.type) return; const N = G.N, T = G.T; const day = s.day | 0;
    const f = Ag.field(), fr = Ag.fresh(); let nm = 0;
    for (let q = 0; q < 64; q++) { const i = Math.floor(G.hash(day * 64 + q + 101) * N * N); if (i >= N * N) continue;
      for (const k of ['dx', 'dz', 'sp', 'q', 'dist']) if (Math.abs(f[k][i] - fr[k][i]) > 1e-4) { if (nm++ < 2) add('agua', 3, `a memória da corrente em ${i % N},${(i / N) | 0} diz ${k} ${f[k][i].toFixed(3)} e o mundo agora ${fr[k][i].toFixed(3)}`, i); break; } }
    for (const m of Ag.check(200).slice(0, 2)) add('agua', 3, m);
    // (the steps of the water: high to low, between two waters, never at a bridge or a building)
    const st = Ag.steps(0, 0, N, N); const sk = new Set(); let nb = 0;
    for (const p of st) { sk.add(p.i * 4 + (p.tx > p.x ? 0 : p.tx < p.x ? 1 : p.ty > p.y ? 2 : 3));
      const why = !(p.top - p.low >= Ag.STEP - 0.012) ? 'sem queda' : s.type[p.i] !== T.RIVER ? 'de cima fora do rio' : s.type[p.j] > T.RIVER ? 'de baixo em terra' : s.road[p.i] || s.road[p.j] ? 'numa ponte' : s.occ[p.i] || s.occ[p.j] ? 'num prédio' : '';
      if (why && nb++ < 2) add('agua', 3, `degrau da água em ${p.x},${p.y}→${p.tx},${p.ty} ${why}`, p.i); }
    // (every fall of the world still standing is a step: the named waterfalls are drawn)
    let nf = 0;
    for (const fl of (s.relief && s.relief.falls) || []) { const i = fl.y * N + fl.x, j = fl.ty * N + fl.tx; if (Math.abs(fl.tx - fl.x) + Math.abs(fl.ty - fl.y) !== 1) continue;
      if (s.type[i] !== T.RIVER || s.type[j] > T.RIVER || s.road[i] || s.road[j] || s.occ[i] || s.occ[j] || (s.dry && s.dry[j])) continue;
      if ((Ag.levelQ(i) - Ag.levelQ(j)) / 100 * 1.5 < Ag.STEP) continue;
      if (!sk.has(i * 4 + (fl.tx > fl.x ? 0 : fl.tx < fl.x ? 1 : fl.ty > fl.y ? 2 : 3)) && nf++ < 2) add('agua', 3, `a queda ${fl.name || ''} em ${fl.x},${fl.y} não é um degrau da água (sem lâmina)`, i); }
    // (the drawn wave within its 15 cm, in any wind, at any hour)
    for (let q = 0; q < 24; q++) { const X = G.hash(day * 31 + q) * N * 4, Z = G.hash(day * 37 + q + 7) * N * 4, t = G.hash(q * 13 + day) * 900; const w = [Math.cos(q) * 2.35, Math.sin(q) * 2.35, 2];
      const y = Ag.waveY(X, Z, t, w, q & 1, 9); if (!(Math.abs(y) <= Ag.WAVE.cap + 1e-9)) { add('agua', 2, `a onda desenhada de ${(y * 100).toFixed(0)} cm passa dos ${Ag.WAVE.cap * 100} cm (D-506)`); break; } }
    // (the wet and the puddles: in their range, none on the water, a building, a wall)
    let nw = 0;
    for (let q = 0; q < 48; q++) { const i = Math.floor(G.hash(day * 48 + q + 5003) * N * N); if (i >= N * N) continue; const x = i % N, y = (i / N) | 0; const w = Ag.wet(i), pz = Ag.puddle(x + 0.5, y + 0.5);
      const water = s.type[i] <= T.RIVER && !(s.dry && s.dry[i]);
      const why = !(w >= 0 && w <= 1) ? `molhado ${w}` : water && w > 0 ? 'molhado na água' : !(pz >= 0 && pz <= 1) ? `poça ${pz}` : pz > 0 && (water || s.occ[i] || s.wall[i]) ? `poça sobre ${water ? 'água' : s.occ[i] ? 'prédio' : 'muro'}` : '';
      if (why && nw++ < 2) add('agua', 3, `${why} em ${x},${y}`, i); }
    // (the 3D, open: the water it draws against the world)
    if (G.Realm && G.Realm.on && G.Agua3D && G.Agua3D.check) for (const m of G.Agua3D.check().slice(0, 3)) add('vista3d', 3, m);
  });
})();
  // ---- qa/sociedade-inv.js ----
// sociedade-inv: as regras do verificador da sociedade (22b, D-570 a D-589) — carregado depois do qa/qa.js (QA.more); o líder o junta
// (qa/junta-inv.js). Lê as pessoas, as cidades e as portas puras da sociedade (G.Indole, G.Lacos, G.Fama) — nenhuma pergunta muda o
// mundo. O sistema «sociedade»:
//   · a índole de toda pessoa: nove inteiros de 0 a 99 (S1 — faltar depois do load é um save que perdeu quem a pessoa é);
//   · os laços: no máximo 16 para um adulto e 8 para uma criança (S1); ninguém com laço consigo (S1), nem dois laços para o mesmo
//     (S2); só para quem vive, ou morreu há dois dias ou menos — a passada do dia tira os mortos (S3), nunca para quem não existiu
//     (S2); cada número inteiro e, somado à família implícita, dentro dos seus limites (S1); o dia do último contato não depois de hoje
//     (S2); nenhum laço gravado igual à base da família — quatro zeros: desperdício (S4);
//   · as marcas (fase 2): no máximo 8 (S1), de um tipo conhecido (S2), de alguém que existe ou existiu (S2), de um dia não depois de
//     hoje (S2), peso inteiro de 1 a 100 (S2);
//   · a fama (fase 2): no máximo 4 comunidades (S1), de uma cidade ou de um povo que existe (S3), renome 0..100 e estima −100..100 (S2);
//     a memória da cidade: no máximo 12 lembranças (S2), de um tipo conhecido (S3);
//   · os boatos (fase 3, D-620): no máximo G.Boatos.MAX (S1), de um tipo conhecido, ids únicos (S1); cada linha de uma cidade que
//     existe, uma por cidade (S2), a parte de 0 a 1000 e a fidelidade de 0 a 100 inteiras (S1), o dia não depois de hoje (S2); a versão
//     com o culpado trocado diz quem (S2), e quem ela diz é um dos suspeitos que a cidade tem — nunca um qualquer (S4: a fama do suspeito esmaece; quando a
//     pessoa ainda vive na cidade); quem sabe por nome sabe no máximo seis (S1), só de boatos vivos (S1), de um jeito conhecido (S2);
//     a memória do povo: no máximo 8 lembranças (S2), de um tipo conhecido (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const isInt = x => Number.isInteger(x);
  const rule = function (add, s) {
    const L = G.Lacos, I = G.Indole; if (!L || !I || !I.ok) return;
    for (const v of s.villagers.values()) {
      const nm = `${v.name} #${v.id}`;
      if (!I.ok(v.indole)) add('sociedade', 1, `${nm}: a índole não é de nove inteiros de 0 a 99 (${JSON.stringify(v.indole)})`, v.id);
      const a = v.lacos;
      if (a !== undefined && a !== null) {
        if (!Array.isArray(a)) { add('sociedade', 1, `${nm}: os laços não são uma lista`, v.id); continue; }
        const cap = v.age < 16 ? L.CAP_KID : L.CAP;
        if (a.length > cap) add('sociedade', 1, `${nm}: ${a.length} laços, acima do teto de ${cap}`, v.id);
        const seen = new Set();
        for (const t of a) {
          if (!Array.isArray(t) || t.length !== 7 || !t.every(isInt)) { add('sociedade', 1, `${nm}: um laço que não é de sete inteiros (${JSON.stringify(t)})`, v.id); continue; }
          const id = t[0];
          if (id === v.id) add('sociedade', 1, `${nm}: um laço consigo`, v.id);
          if (seen.has(id)) add('sociedade', 2, `${nm}: dois laços para #${id}`, v.id); seen.add(id);
          const o = s.villagers.get(id), d = s.dead.get(id);
          if (!o && !d) add('sociedade', 2, `${nm}: um laço com #${id}, que nunca existiu`, v.id);
          else if (!o && d && s.day - (d.died || 0) > 2) add('sociedade', 3, `${nm}: um laço com ${d.name} #${id}, morto há ${s.day - (d.died || 0)} dias`, v.id);
          // (the tie with one who died in the last days is on the kinship's base it had — the mother dead is still the mother: the base
          // is read on the record of the dead —; on zero, a son's -123 on the mother's 55 read as -118 out of its bounds: T-1608)
          const b = o || d ? L.base(v, o || d) : [0, 0, 0, 0];
          const lim = [[-100, 100], [-100, 100], [-100, 100], [0, 100]];
          for (let k = 0; k < 4; k++) { const x = b[k] + t[k + 1]; if (x < lim[k][0] || x > lim[k][1]) add('sociedade', 1, `${nm}: o laço com #${id} fora dos limites (${['afeto', 'confiança', 'respeito', 'atração'][k]} ${x})`, v.id); }
          if (t[5] > s.day) add('sociedade', 2, `${nm}: o laço com #${id} de um dia que não chegou (${t[5]} > ${s.day})`, v.id);
          if (!t[1] && !t[2] && !t[3] && !t[4] && !(L.marked && L.marked(v, id))) add('sociedade', 4, `${nm}: um laço com #${id} igual à base da família (quatro zeros)`, v.id);
        }
      }
      const m = v.marcas;
      if (m !== undefined && m !== null) {
        if (!Array.isArray(m)) add('sociedade', 1, `${nm}: as marcas não são uma lista`, v.id);
        else {
          if (m.length > (L.MARCAS || 8)) add('sociedade', 1, `${nm}: ${m.length} marcas, acima do teto`, v.id);
          for (const k of m) {
            if (!Array.isArray(k) || k.length < 4) { add('sociedade', 2, `${nm}: uma marca torta (${JSON.stringify(k)})`, v.id); continue; }
            if (L.MARCA && !Object.prototype.hasOwnProperty.call(L.MARCA, k[0])) add('sociedade', 2, `${nm}: uma marca de tipo desconhecido «${k[0]}»`, v.id);
            if (!s.villagers.has(k[1]) && !s.dead.has(k[1])) add('sociedade', 2, `${nm}: a marca «${k[0]}» de #${k[1]}, que não existe nem existiu`, v.id);
            if (!isInt(k[2]) || k[2] > s.day) add('sociedade', 2, `${nm}: a marca «${k[0]}» de um dia que não chegou`, v.id);
            if (!isInt(k[3]) || k[3] < 1 || k[3] > 100) add('sociedade', 2, `${nm}: a marca «${k[0]}» com peso ${k[3]}`, v.id);
          }
        }
      }
      const sb = v.sabe;
      if (sb !== undefined && sb !== null && G.Boatos) {
        if (!Array.isArray(sb)) add('sociedade', 1, `${nm}: o que sabe por nome não é uma lista`, v.id);
        else {
          if (sb.length > G.Boatos.SABE) add('sociedade', 1, `${nm}: sabe ${sb.length} boatos por nome, acima de ${G.Boatos.SABE}`, v.id);
          for (const e of sb) {
            if (!Array.isArray(e) || !G.Boatos.byId(e[0])) { add('sociedade', 1, `${nm}: sabe por nome um boato que não existe (${JSON.stringify(e)})`, v.id); continue; }
            if (!Object.prototype.hasOwnProperty.call(G.Boatos.HOW, e[1])) add('sociedade', 2, `${nm}: sabe o boato #${e[0]} de um jeito desconhecido «${e[1]}»`, v.id);
          }
        }
      }
      // (who raises the child, 4b: someone who lives, or died two days ago or less — the town's day frees the child —, never oneself,
      // never a child)
      if (v.tutor) {
        const t = s.villagers.get(v.tutor), d = s.dead.get(v.tutor);
        if (v.tutor === v.id) add('sociedade', 1, `${nm}: criad${v.g === 'f' ? 'a' : 'o'} por si mesm${v.g === 'f' ? 'a' : 'o'}`, v.id);
        else if (!t && !d) add('sociedade', 2, `${nm}: criad${v.g === 'f' ? 'a' : 'o'} por #${v.tutor}, que nunca existiu`, v.id);
        else if (!t && s.day - (d.died || 0) > 2) add('sociedade', 3, `${nm}: criad${v.g === 'f' ? 'a' : 'o'} por ${d.name}, morto há ${s.day - (d.died || 0)} dias`, v.id);
        else if (t && t.age < 16) add('sociedade', 2, `${nm}: criad${v.g === 'f' ? 'a' : 'o'} por ${t.name}, uma criança de ${Math.floor(t.age)} anos`, v.id);
      }
      const f = v.fama;
      if (f !== undefined && f !== null) {
        if (!Array.isArray(f)) add('sociedade', 1, `${nm}: a fama não é uma lista`, v.id);
        else {
          if (f.length > 4) add('sociedade', 1, `${nm}: fama em ${f.length} comunidades, acima de 4`, v.id);
          for (const c of f) {
            if (!Array.isArray(c) || c.length < 4) { add('sociedade', 2, `${nm}: uma fama torta`, v.id); continue; }
            if (!s.settlements.has(c[0]) && !(G.Fama && G.Fama.lembrada && G.Fama.lembrada(c[0]))) add('sociedade', 3, `${nm}: fama numa cidade que não existe (#${c[0]})`, v.id);
            if (!isInt(c[1]) || c[1] < 0 || c[1] > 100 || !isInt(c[2]) || c[2] < -100 || c[2] > 100) add('sociedade', 2, `${nm}: a fama fora dos limites (${JSON.stringify(c)})`, v.id);
          }
        }
      }
    }
    for (const set of s.settlements.values()) {
      const m = set.memoria; if (m === undefined || m === null) continue;
      if (!Array.isArray(m)) { add('sociedade', 2, `${set.name}: a memória da cidade não é uma lista`); continue; }
      if (m.length > 12) add('sociedade', 2, `${set.name}: ${m.length} lembranças, acima de 12`);
      for (const k of m) if (!Array.isArray(k) || (G.Fama && G.Fama.TIPOS && !Object.prototype.hasOwnProperty.call(G.Fama.TIPOS, k[0]))) add('sociedade', 3, `${set.name}: uma lembrança de tipo desconhecido (${JSON.stringify(k).slice(0, 60)})`);
    }
    // the rumours (phase 3)
    const BB = G.Boatos; const bo = s.boatos;
    if (BB && bo !== undefined && bo !== null) {
      if (!bo || !Array.isArray(bo.list)) add('sociedade', 1, 'os boatos não são uma lista');
      else {
        if (bo.list.length > BB.MAX) add('sociedade', 1, `${bo.list.length} boatos, acima de ${BB.MAX}`);
        const ids = new Set();
        for (const r of bo.list) {
          if (!r || !BB.KINDS[r.k] || !isInt(r.id) || ids.has(r.id)) { add('sociedade', 1, `um boato torto ou repetido (${JSON.stringify(r).slice(0, 80)})`); continue; }
          ids.add(r.id); const nm = `o boato #${r.id} (${r.k})`;
          if (!Array.isArray(r.at) || !r.at.length) { add('sociedade', 2, `${nm}: sem cidade nenhuma que o diga`); continue; }
          const seen = new Set();
          for (const w of r.at) {
            if (!Array.isArray(w) || w.length < 7) { add('sociedade', 1, `${nm}: uma linha torta`); continue; }
            const set = s.settlements.get(w[0]);
            if (!set) add('sociedade', 2, `${nm}: dito numa cidade que não existe (#${w[0]})`);
            if (seen.has(w[0])) add('sociedade', 2, `${nm}: duas linhas para a mesma cidade`); seen.add(w[0]);
            if (!isInt(w[1]) || w[1] < 0 || w[1] > 1000 || !isInt(w[2]) || w[2] < 0 || w[2] > 100) add('sociedade', 1, `${nm}: a parte ou a fidelidade fora dos limites (${w[1]}, ${w[2]})`);
            if (!isInt(w[5]) || w[5] > s.day) add('sociedade', 2, `${nm}: chegou a uma cidade num dia que não chegou`);
            if (w[3] & BB.VER.TROCA) {
              if (!w[4]) add('sociedade', 2, `${nm}: a versão de ${set ? set.name : '#' + w[0]} troca o culpado e não diz por quem`);
              else { const o = s.villagers.get(w[4]); if (o && set && o.set === set.id && w[3] & BB.VER.TROCA && !BB.suspeitos(r, set).includes(o) && !(r.e || []).includes(o.id)) add('sociedade', 4, `${nm}: em ${set.name} dizem que foi ${o.name}, que a cidade não tinha por suspeit${o.g === 'f' ? 'a' : 'o'}`); }
            }
          }
        }
      }
    }
    for (const f of s.factions.values()) {
      const m = f.memoria; if (m === undefined || m === null) continue;
      if (!Array.isArray(m)) { add('sociedade', 2, `${f.name}: a memória do povo não é uma lista`); continue; }
      if (m.length > 8) add('sociedade', 2, `${f.name}: ${m.length} lembranças do povo, acima de 8`);
      for (const k of m) if (!Array.isArray(k) || (G.Fama && G.Fama.TIPOS_POVO && !Object.prototype.hasOwnProperty.call(G.Fama.TIPOS_POVO, k[0]))) add('sociedade', 3, `${f.name}: uma lembrança do povo de tipo desconhecido`);
    }
  };
  QA.more.push(rule); QA.sociedade = rule;
})();
  // ---- qa/vida-inv.js ----
// vida-inv: what must always be true of the life that is seen while the game runs (22c, QA.more — loaded after qa/qa.js by the
// tests of the 3D; inlined into qa.js by qa/junta-inv.js):
//   · every act a person has now is shown: a gesture, a posture, or its family's pose in the society's vocabulary — none falls
//     to the plain stance but those the world means to stand (S3: a gap of the drawing, not of the world; D-602, D-603)
//   · the porte the reader gives is made of numbers in their range, and never of the look nor the people (S2; D-594)
//   · the face a person is posed with has the channels of G.Rosto, each in its range (S2; D-543, D-601)
//   · the view keeps nobody who is gone: a person of the view's memory is a person of the world (S3; D-591)
//   · inside a building drawn open, nobody drawn in a wall or a piece (S2), nor with the street's hat on under a roof or anything on
//     the head in bed (S3; P6, D-750, D-754)
//   · nobody drawn in the gesture of a thing not in the hands — the toast's cup, the bones, the cloth, the cups gathered, the plate (S2;
//     P6, D-796: never mimed)
//   · a baby in someone's arms — out of doors, or awake inside a building with who carries it — is drawn in no place of its own (S2;
//     the baby of the god's body stood alone on the way in, L-1908)
(function (G) {
  // (the acts that are a stance on purpose: the stance is their pose)
  const STAND = new Set(['', 'stand', 'idle', 'sleep', 'zzz', 'run', 'carry', 'haul', 'lift', 'drag', 'hold', 'carry2', 'arrange', 'give']);
  // (a point on a flight of stairs — over its run, at its own height there, 35 cm at most —: not in the hole of the storey above, T-2426)
  function noLance(p, x, z, y) {
    const yOf = k => (p.levels.find(l => l.lv === k) || {}).y;
    return (p.stairs || []).some(st => {
      const ax = st.b[0] - st.a[0], az = st.b[1] - st.a[1], q = ax * ax + az * az, y0 = yOf(st.lv0), y1 = yOf(st.lv1); if (st.kind === 'degraus' || !(q > 0) || y0 === undefined || y1 === undefined) return false;
      const u = ((x - st.a[0]) * ax + (z - st.a[1]) * az) / q; if (u < 0 || u > 1) return false;
      return Math.abs((x - st.a[0]) * az - (z - st.a[1]) * ax) / Math.sqrt(q) < (st.w || 1) / 2 + 0.1 && Math.abs(y - (y0 + (y1 - y0) * u)) < 0.35;
    });
  }
  const inv = function (add, s) {
    const A = G.Anim3D, V3 = G.Vida3D; if (!A || !A.stateOf || !V3 || !s || !s.villagers) return;
    let n = 0;
    for (const v of s.villagers.values()) {
      if (v.act && !STAND.has(v.act) && !v.sleeping && !(v.task && v.task.type === 'swim')) { const st = A.stateOf(v, 0); if (st === 'idle' && ++n <= 3) add('vida', 3, `#${v.id}: o ato «${v.act}» sem pose no desenho (cai em «parado»)`); }
      const p = V3.porteOf(v, {}); for (const k of V3.PORTE) { const x = p[k], lo = k === 'confia' || k === 'manca' ? -1 : 0; if (!(x >= lo && x <= 1)) { add('vida', 2, `#${v.id}: o porte «${k}» fora da faixa (${x})`); break; } }
    }
    const P3 = G.People3D, R = G.Rosto; if (!P3 || !P3.visOf || !R) return;
    for (const w of P3.walkers || []) { const id = w[7]; const vs = P3.visOf(id); if (!vs) continue;
      if (!s.villagers.has(id)) add('vida', 3, `a vista desenha #${id}, que não está no mundo`);
      const F = vs.pose && vs.pose.face; if (!F) continue; if (F.length !== R.CH.length) { add('vida', 2, `#${id}: o rosto com ${F.length} canais (o G.Rosto tem ${R.CH.length})`); continue; }
      for (let i = 0; i < F.length; i++) if (!(F[i] >= R.LOW[i] && F[i] <= R.HIGH[i])) { add('vida', 2, `#${id}: o canal «${R.CH[i]}» do rosto fora da faixa (${F[i]})`); break; } }
    // (P6, D-750, D-754) inside a building drawn open nobody is drawn in a wall or a piece — standing or walking, but the step onto a
    // seat or off it and the flight of a stair (S2) —; nobody drawn with the street's hat on under a roof, nor anything on the head in
    // bed — the helmet of one at their post, the hood of an order, the signs of an office stay (S3)
    const In = G.Interiors, B3 = G.Build3D, Lk = G.Look3D, At = G.Atmos; if (!In || !B3 || !B3.isOpen) return;
    const BLOCK = [In.CELL.WALL, In.CELL.SOLID, In.CELL.LOW, In.CELL.VOID], TL = G.Space.TILE; let nw = 0, nh = 0, nb = 0, nm = 0;
    for (const w of P3.walkers || []) {
      const v = s.villagers.get(w[7]), vs = P3.visOf(w[7]); if (!v || !vs) continue;
      const o = vs.L && vs.L.out; const D = At && At.dress ? At.dress(v) : null;
      if (o && o.hatM && D && (v.inside > 0 || v.sleeping) && (D.bed || (['chapeu', 'gorro'].includes(o.hatM)) || ((o.hatM === 'elmo' || o.hatM === 'galea') && !D.duty)) && nh++ < 3) add('vida', 3, `#${v.id}: desenhado de «${o.hatM}» ${v.sleeping ? 'dormindo' : 'debaixo de um teto'}`);
      // (D-796: the gesture of a thing — a clip that holds one — drawn only with the thing in that hand, G.Inv.held: never mimed)
      for (const k of [vs.st, vs.ov]) { const C = k && G.Anim3D.CLIPS ? G.Anim3D.CLIPS[k] : null; if (!C || !C.item) continue; const h = C.item.hand === 'outra' ? 'outra' : 'mao';
        if (k === 'limpar-mesa' && vs.L && (vs.L.wipe || vs.L.ombro)) continue; // (the keeper's cloth or the straw of the grain: G.Vida3D.wipeOf)
        if (!(vs.L && vs.L.inv && vs.L.inv[h]) && nm++ < 3) add('vida', 2, `#${v.id}: desenhado no gesto «${k}» sem a coisa na mão`); }
      const ca = v.age < 2 && v.carrier ? s.villagers.get(v.carrier) : null; // (L-1908: the baby in arms, where its arms are)
      if (v.age < 2 && (v.carried || (ca && v.inside > 0 && ca.inside === v.inside && !ca.sleeping && !v.sleeping)) && nb++ < 3) add('vida', 2, `#${v.id}: bebê no colo de #${v.carrier} desenhado sozinho ${v.inside > 0 ? 'dentro de #' + v.inside : 'na rua'}`);
      if (!(v.inside > 0) || !B3.isOpen(v.inside) || vs.waySeat) continue;
      const b = s.buildings.get(v.inside), p = b && G.Space.planMade ? G.Space.planMade(b) : null; if (!p || !p.grid) continue;
      const pl = In.placeOf(v); if (pl && pl.it && (pl.it.spots[pl.q] || {}).on && !vs.way) continue; // (seated or lying on the piece: its place)
      const y = (vs.Y || 0) - G.Space.plinth(b).y0; let lv = -1, bd = 0.3; for (const l of p.levels) { const d = Math.abs(y - l.y); if (d < bd) { bd = d; lv = l.lv; } } if (lv < 0 || noLance(p, vs.X - b.x * TL, vs.Z - b.y * TL, y)) continue; // (on a flight, its last steps too: a hand below the storey above, over its hole — T-2426)
      const lx = vs.X - b.x * TL, lz = vs.Z - b.y * TL, n = p.grid.n, cx = Math.floor(lx / In.CS), cz = Math.floor(lz / In.CS), g = p.grid.lv[lv];
      if (g && cx >= 0 && cz >= 0 && cx < n && cz < n && BLOCK.includes(g[cz * n + cx]) && nw++ < 3) add('vida', 2, `#${v.id}: desenhado dentro de ${g[cz * n + cx] === In.CELL.WALL ? 'uma parede' : 'um móvel'} de ${b.type}#${b.id} (${lx.toFixed(2)}, ${lz.toFixed(2)}; ${vs.way ? 'no caminho ' + vs.way.kind : 'parado'})`);
    }
  };
  G.VidaInv = inv;
  if (typeof QA !== 'undefined' && QA.more) QA.more.push(inv);
})(window.G);
  // ---- qa/feicao-inv.js ----
// feicao-inv: as regras do verificador para o genoma e a feição (22a — D-551 a D-553). O genoma é o que se vê de uma pessoa,
// herdado; estas regras conferem, a cada olhada do verificador, contadas aqui de novo direto dos campos do mundo:
//   · toda pessoa viva tem um genoma válido (56 caracteres do alfabeto: dois alelos de seis bits para cada um dos 28 genes) — S3;
//   · cada alelo de quem nasceu de pais que o mundo lembra e que têm genoma vem de um deles (o da mãe e o do pai, ou a um passo
//     de mutação deles): pega quem escrever o genoma à mão — S2 (num save de antes do genoma, as cores de quem já tinha nascido
//     são as que ele tinha: os genes da cor só de quem nasceu depois, L-1674);
//   · os mortos do registro guardam o genoma que tinham (o pai morto antes do parto ainda passa os genes) — S3;
//   · a feição desenhada (G.Feicao, onde o 3D está) tem números: a cor de cada um é uma cor e a altura fica nos ±8% — S4;
//   · a forma desenhada (os pesos dos alvos, D-554) fica na caixa — S4 —, e o coto e a barriga da gravidez só com a causa no mundo
//     (o membro perdido, v.lost; a gravidez, v.preg) — S3;
//   · a memória dos retratos do painel do deus (G.Retrato3D, D-645) não passa do teto — S4.
// Carregado depois do qa/qa.js (QA.more); o junta-inv.js o leva para dentro do qa.js.
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const Ge = G.Genoma; if (!Ge || !s || !s.villagers) return;
    let bad = 0, kin = 0, ex = '', ek = ''; const desde = G.mod ? G.mod('genoma.desde') : undefined;
    for (const v of s.villagers.values()) {
      if (!Ge.valid(v.genoma)) { if (!bad++) ex = `${v.name} #${v.id} (${typeof v.genoma === 'string' ? v.genoma.length + ' caracteres' : String(v.genoma)})`; continue; }
      const m = v.mother ? G.person(v.mother) : null, f = v.father ? G.person(v.father) : null;
      const old = Number.isFinite(desde) && !(v.born > desde); // (born before an old save got its genomes: the colour is the one it had, L-1674)
      if (m && f && Ge.valid(m.genoma) && Ge.valid(f.genoma) && !Ge.fromParents(v.genoma, m.genoma, f.genoma, old ? Ge.COLOR : null)) { if (!kin++) ek = `${v.name} #${v.id}`; }
    }
    if (bad) add('genoma', 3, `${bad} pessoa(s) viva(s) sem um genoma válido — ${ex}`);
    if (kin) add('genoma', 2, `${kin} pessoa(s) com um alelo que não vem do pai nem da mãe (o genoma escrito à mão?) — ${ek}`);
    let dead = 0, ed = ''; for (const r of s.dead.values()) if (!Ge.valid(r.genoma)) { if (!dead++) ed = `${r.name} #${r.id}`; }
    if (dead) add('genoma', 3, `${dead} morto(s) do registro sem o genoma que tinham — ${ed}`);
    const F = G.Feicao; if (!F) return;
    let n = 0; for (const v of s.villagers.values()) {
      if (n++ > 40) break; const o = F.of(v); if (!o) continue;
      if (!/^#[0-9a-f]{6}$/.test(o.skin) || !/^#[0-9a-f]{6}$/.test(o.hair) || !/^#[0-9a-f]{6}$/.test(o.iris) || !(Math.abs(o.alt - 1) <= 0.0801)) { add('genoma', 4, `a feição desenhada de ${v.name} #${v.id} sem números (pele ${o.skin}, cabelo ${o.hair}, íris ${o.iris}, altura ×${o.alt})`); break; }
    }
    // (the shape: every weight a number in its box; a stump only on who lost that limb, a pregnant belly only on who carries a child —
    // the mark always with its cause in the world, D-556)
    const X = F.IDX; let wb = 0, wc = 0, ew = '', ec = '';
    for (const v of s.villagers.values()) { const o = F.of(v); if (!o || !o.w) continue; const w = o.w, lo = v.lost || {};
      for (let i = 0; i < w.length; i++) if (!(Math.abs(w[i]) <= 1.6)) { if (!wb++) ew = `${v.name} #${v.id} (${F.ALVOS[i].name} ${w[i]})`; break; }
      if (!(o.greyT >= 0 && o.greyT <= 0.92) || (o.greyT > 0 && (v.age || 0) < o.cinza)) { if (!wb++) ew = `${v.name} #${v.id} (o grisalho ${o.greyT} aos ${v.age | 0} anos, o gene diz ${o.cinza})`; } // (the grey only from the gene's age, D-635)
      const leg = (v.id || 0) % 2 ? X.cotoPernaD : X.cotoPernaE, other = leg === X.cotoPernaD ? X.cotoPernaE : X.cotoPernaD;
      const bad = (w[X.cotoBracoE] > 0 && !lo.armL) || (w[X.cotoBracoD] > 0 && !lo.armR) || (w[leg] > 0 && !lo.leg) || w[other] > 0 || (w[X.gestante] > 0 && !(v.preg > 0));
      if (bad && !wc++) ec = `${v.name} #${v.id}`; }
    if (wb) add('genoma', 4, `${wb} pessoa(s) com a forma desenhada fora da caixa — ${ew}`);
    if (wc) add('genoma', 3, `${wc} pessoa(s) com um coto ou a barriga da gravidez sem a causa no mundo (v.lost, v.preg) — ${ec}`);
    // (the portraits of the god's panel, D-645: the view's memory under its cap — a face kept per change of the face, never more)
    const RT = G.Retrato3D; if (RT && RT.size && RT.size() > RT.CAP) add('genoma', 4, `a memória dos retratos do painel com ${RT.size()} rostos, acima do teto de ${RT.CAP}`);
  });
})();
  // ---- qa/luz-inv.js ----
// luz-inv: as regras do verificador para a luz de dentro (os interiores 2.0, a frente P1 — D-700 a D-709, js/luz3d.js):
//   · toda chama desenhada dentro de um prédio tem a sua causa no mundo agora (S3): o fogo de um lar, de um fogão, de uma forja só
//     com o prédio queimando (G.Atmos.fire: a família dormindo, o lar apagado), o lampadário e o altar só com alguém acordado
//     dentro (G.Atmos.lit) — e o lampadário só com o que o seu povo queima nele (G.Atmos.luzPeca, L-2252) —, a lamparina da decoração
//     com o seu porquê (G.Dentro3D.fontes, P5);
//   · a luz de dentro não vaza (S2): no volume desenhado, fora dos cômodos não há fogo, e nenhum voxel de cômodo tem a luz de um
//     fogo de outro andar;
//   · o volume desenhado é o da planta e das fontes de agora, ou o próximo está assando (S3: um volume velho que ficou);
//   · nenhuma luz de verdade de um prédio acende outro (S2): a máscara de cada luz diz o volume do seu prédio; nem atravessa as paredes dele
//     (S2): a vista que o sombreador lê para ela é a da chama em que ela arde, com as portas de agora (D-1197);
//   · num salão nobre a gente é iluminada pelas chamas na mesma medida do mármore, e só nele (S3, L-2673).
// O que o mundo tem é contado aqui de novo das portas do mundo (G.Atmos, a planta, as portas abertas que o 3D desenha); o que está
// desenhado é perguntado ao desenho (Build3D.flames, G.Luz3D.of / state, FX3D.lamps). Só com o 3D do corpo desenhado. Carregado
// depois do qa/qa.js (QA.more); o junta-inv.js o leva para dentro do qa.js.
(function () {
  if (!window.QA || !QA.more) return;
  QA.luz = function () {
    const out = []; const L = G.Luz3D, B3 = G.Build3D, At = G.Atmos, S = G.S; if (!L || !B3 || !B3.opened || !At || !G.Realm || !G.Realm.on) return out;
    // (what is drawn is of the last frame: compared with the world only while the world has not stepped since)
    if (L.frameClock !== S.clock) return out;
    const open = B3.opened(); const byId = new Map(open.map(o => [o.id, o]));
    // the flames drawn inside: each with its cause now
    for (const q of B3.flames || []) {
      const bid = q[4]; if (!bid) continue; const b = S.buildings.get(bid); if (!b) { out.push([3, `uma chama desenhada dentro do prédio #${bid}, que não existe`]); continue; }
      const p = G.Space.planMade ? G.Space.planMade(b) : null; const id = String(q[5] || '').split(':').slice(1).join(':');
      const it = p && p.items.find(i => String(i.id) === id); const tag = `${b.type}#${b.id}`;
      if (it && it.fire && !At.fire(b) && !(At.lit(b) && At.luzPeca && At.luzPeca(b, it.kind))) out.push([3, `${tag}: o fogo de ${it.kind} desenhado aceso sem nada queimando no prédio (G.Atmos.fire)`]);
      else if (it && !it.fire && L.LAMPS[it.kind] && !At.lit(b)) out.push([3, `${tag}: ${it.kind} desenhado aceso sem ninguém acordado dentro (G.Atmos.lit)`]);
      else if (it && !it.fire && L.LAMPS[it.kind] && At.luzPeca && At.luzPeca(b, it.kind) === null) out.push([3, `${tag}: ${it.kind} desenhado aceso sem nada que o seu povo queime nele (G.Atmos.luzPeca: nada vem do nada, L-2252)`]);
      if (!byId.has(bid)) out.push([3, `${tag}: uma chama de dentro desenhada com o prédio fechado`]);
    }
    // the volumes drawn: of the plan and the sources now (or the next one baking); no fire out of the rooms, nor of another storey
    for (const o of open) {
      const b = S.buildings.get(o.id); const p = b && G.Space.planMade ? G.Space.planMade(b) : null; if (!p) continue; const v = L.of(b); const st = L.state(o.id); const tag = `${b.type}#${b.id}`;
      if (!v || !st) continue;
      const want = L.sig(L.sources(b, p), (o.open || []).slice().sort((a, c) => a - c).join('.'));
      if (st.sig !== want && st.jsig !== want && S.clock - (st.at || 0) > 2) out.push([3, `${tag}: o volume de luz desenhado é de outras fontes ou outras portas (${String(st.sig).slice(0, 60)} ≠ ${want.slice(0, 60)})`]);
      const d = v.d1; let leak = 0; for (let q = 0; q < d.length; q += 4) if (d[q + 3] === 0 && d[q + 1] > 0) leak++;
      if (leak) out.push([2, `${tag}: o fogo vaza do volume de luz para fora dos cômodos (${leak} voxels)`]);
      if (!(st.src || []).some(s => s.forca > 0)) { let lit = 0; for (let q = 1; q < d.length; q += 4) if (d[q] > 0) lit++; if (lit) out.push([2, `${tag}: o volume tem fogo sem nenhuma fonte acesa (${lit} voxels)`]); }
    }
    // the real lights: a light of an inside lights its own building's volume only
    const F3 = G.FX3D; if (F3 && F3.lamps && F3.lampsIn) for (const l of F3.lampsIn()) { if (!l.bid || l.i <= 0) continue; const s = L.slotOf(l.bid);
      if (l.mask !== (s >= 0 ? s : 9)) out.push([2, `a luz de uma chama de dentro do prédio #${l.bid} com a máscara de outro volume (${l.mask} ≠ ${s})`]);
      if (l.vista >= 0 && L.vistaEm) { const v = L.vistaEm(l.vista), st = L.state(l.bid), f = st && (st.src || []).find(q => String(q.id) === String(l.key).slice(String(l.bid).length + 2)); if (v && f && v.ch && !v.ch.startsWith(`${f.x.toFixed(2)}/${f.z.toFixed(2)}/${f.lv}|`)) out.push([2, `a luz da chama ${l.key} do prédio #${l.bid} com a vista de outra (${v.ch})`]); } }
    // who stands in a noble hall is lit by its flames as its marble is, and nobody in a room that is not one (gxTeto, a slot each)
    const T = G.Realm.GX && G.Realm.GX.gxTeto, Sa = G.Sala3D; if (T && Sa && Sa.vestida) for (const q of L.drawn) { const nobre = Sa.vestida(q.id), lar = G.S.buildings.get(q.id), quer = nobre ? 1 : lar && L.TETO_CASA && Sa.MORADAS && Sa.MORADAS.has(lar.type) ? L.TETO_CASA : 0, tem = [T.value.x, T.value.y, T.value.z][q.slot];
      if (tem !== quer) out.push([3, `o prédio #${q.id}, ${nobre ? 'com a sala nobre' : quer ? 'uma casa' : 'sem sala nobre'}, com o teto da luz das chamas em ${tem} (devia ser ${quer}): quem está nele é iluminado por outra medida que as paredes (L-2673, L-2946d)`]); }
    return out;
  };
  QA.more.push(function (add) { for (const [sev, msg] of QA.luz()) add('luz', sev, msg); });
})();
  // ---- qa/dentro-inv.js ----
// dentro-inv: as regras do verificador para a decoração com causa (os interiores 2.0, a frente P5 — D-740 a D-749, js/dentro3d.js e
// G.Atmos.within): o que um prédio mostra por dentro é o que o mundo tem, e está onde pode estar.
//   · nada sem causa (S3): cada coisa tem o seu porquê, e o porquê é verdade agora — a jarra só com bebida no livro, o pão só com o
//     grão de um pão na comida, o presunto só com carne, a réstia só com a horta, o saco só com grão, a caneca na mesa só de quem bebeu,
//     a panela só com o fogo cozinhando, a lamparina só com o que queimar, acesa só com alguém acordado no escuro, o pano só onde o
//     povo tece e só de uma casa que o pagou (L-2251), a teia só na casa velha e sem cuidado, os riscos de carvão só dos anos de doses
//     servidas;
//   · nada vem do nada (S2): nenhum barro onde o povo nunca teve a cerâmica, nenhum metal que ele não tem;
//   · nada flutuando (S3): o que pousa, pousa num tampo ou numa prateleira da peça (as âncoras do modelo), no chão do andar; o que
//     pende, pende de uma parede ou do soalho de cima; o que fica na parede, encostado nela;
//   · nada no caminho nem dentro de um móvel (S3): o que fica no chão fora do corredor, das portas, das escadas e de onde se usa uma
//     peça (o keepClear da planta) e fora de toda peça; o que pende do teto acima das cabeças e das peças;
//   · nada fora do lote (S2);
//   · o que se serve é o que o mundo conta (S3; D-748): o prato da mesa é o que a pessoa come, comido no tanto que o mundo diz (o
//     estágio), com vapor só enquanto quente — servido há menos de At.COOL do fogo que cozinha, e um prato que vem quente —; a caneca
//     vazia só da rodada acabada; o chifre só onde o povo teve o couro do abate (S2);
//   · as marcas da noite (S3; D-749): os ossinhos só com um jogo à mesa, os anéis de cerveja só dos anos de doses, os cacos só de uma
//     caneca de barro quebrada (S2 onde o povo não tem barro), a poça só do que se derramou, a vela no tanto que a noite deixou, a pilha
//     de lenha no tanto que há junto do fogo; a lousa da porta com o porte da casa, colada na parede da frente, por fora.
// O que o prédio tem é perguntado ao mundo (G.Atmos.within, e de novo aqui o livro, a comida, a gente); onde cada coisa está, ao
// G.Dentro3D.plan; onde ela pode estar, à planta (as paredes, os andares, a grade, o keepClear) — nunca às contas do dentro3d.js. As
// regras são QA.dentro(lista); o verificador olha os interiores abertos pelo 3D e, sem 3D, as tavernas e meia dúzia de casas com a
// planta já feita. Carregado depois do qa/qa.js (QA.more); o junta-inv.js o leva para dentro do qa.js.
(function () {
  if (!window.QA || !QA.more) return;
  const FLOOR_UP = 0.012;
  const CLAY = { jarra: 1, 'jarra-alta': 1, anforeta: 1, pote: 1, caneca: 1, taca: 1, copo: 1, lamparinaBarro: 1 };
  const has = (W, list, k) => W[list].some(q => q.k === k);
  const cereal = W => W.comida.some(q => ['trigo', 'cevada', 'sorgo', 'arroz', 'milho'].includes(q.k));
  // (a thing's model: the dishes and the drinks by their own names, the rest 'deco-<coisa>' — as js/dentro3d.js)
  const NM = k => (/^(comida|bebida)-/.test(k) ? k : 'deco-' + k); const MD = k => (/^(nb|it|is):/.test(k) ? G.Dentro3D.medida(k) : G.MESH3D[NM(k)]); // (and of another library — a noble pack's, the hands' catalogue: G.Dentro3D.medida, D-1102)
  // (what is on the tables of a tavern, the world's: who eats which dish — the plate of the day where the world no longer says —,
  // whose round of which drink is done; and what the guests left once up)
  const dishK = part => 'comida-' + (part && part !== '?' ? part : 'provisao');
  const eats = (W, k) => W.mesa.concat(W.sujo || []).some(q => q.prato && dishK(q.prato) === k);
  const drank = (W, d) => W.mesa.concat(W.sujo || []).some(q => q.cup === d);
  const DISHES = ['peixe', 'marisco', 'carne', 'arroz', 'trigo', 'cevada', 'milho', 'sorgo', 'horta', 'ovos', 'leite', 'fruta', 'mel', 'azeite', 'provisao'];
  const DRINKS = { 'bebida-cerveja': 'cerveja', 'bebida-cerveja-copo': 'cerveja', 'bebida-vinho': 'vinho', 'bebida-vinho-copo': 'vinho', 'bebida-pulque': 'pulque', 'bebida-mel': 'mel', 'bebida-mel-caneca': 'mel' };
  const HOTD = { 'comida-leite': 0, 'comida-fruta': 0, 'comida-mel': 0, 'comida-azeite': 0 };
  // (the feast of the day, the world's: a decoration of a kind, of a model; its platter)
  // (whose purse paid for what a building shows of its wealth: a household — the house, the seat —, or a building whose use says it — the
  // tavern's keeper: G.Atmos.rulesOf, the use's own rules)
  const dono = b => !!b && (G.Village.bedsOf(b) > 0 || (G.Atmos.rulesOf ? G.Atmos.rulesOf(b).some(r => r.dono) : b.type === 'taverna'));
  const festa = (W, k) => !!W.festa && W.festa.enfeites.some(e => e.k === k);
  // (a lamp of the oil there is, and the one its people makes: the lucerna of Rome and Greece, the saucer of the Nile, the soapstone of the
  // north, the lamp on its foot of the dawn of the cities — never the lake's, which lit no lamp of oil: G.Atmos.LUZ, D-1012)
  const lamp = (W, k) => (!!W.luz && !!W.luz.oleo && W.luz.k === k) || `${k} sem óleo, ou que não é a lamparina do povo (${W.luz && W.luz.k ? W.luz.k : 'nenhuma: o povo não acende lamparina de óleo'})`;
  const festaM = (W, m) => !!W.festa && W.festa.enfeites.some(e => e.modelo === m);
  const pratoF = (W, m) => !!W.festa && !!W.festa.prato && 'comida-festa-' + W.festa.prato.civ === m;
  // the cause of each thing, read again from what the building has now (G.Atmos.within): true, or what is missing
  const CAUSA = {
    jarra: W => W.bebida.length || W.bens.some(q => q.como === 'potes') || 'jarra sem bebida no livro',
    'jarra-alta': W => W.bebida.some(q => q.k === 'cerveja') || 'jarra alta sem cerveja',
    anforeta: W => W.bebida.some(q => q.k === 'vinho') || W.bens.some(q => q.como === 'anforeta') || 'ânfora sem vinho nem azeite',
    pote: W => W.bebida.some(q => q.k === 'mel') || W.bens.some(q => q.como === 'pote' || q.como === 'potes') || 'pote sem hidromel, mel nem a louça da casa',
    cabaca: W => W.bebida.some(q => q.k === 'pulque') || 'cabaça sem pulque',
    'jarro-madeira': W => W.bebida.length || W.bens.some(q => ['anforeta', 'pote', 'potes'].includes(q.como)) || 'jarro sem bebida nem guardados',
    caneca: W => !!W.louca || 'caneca sem louça (nem fregueses nem moradores)', taca: W => !!W.louca || 'taça sem louça', copo: W => !!W.louca || 'copo sem louça', 'caneca-madeira': W => !!W.louca || 'caneca sem louça',
    tigela: W => W.mesa.some(q => q.prato) || W.comida.length > 0 || 'tigela sem comida', prato: W => W.mesa.some(q => q.prato) || W.comida.length > 0 || 'prato sem comida',
    'prato-peixe': W => W.mesa.some(q => q.prato === 'peixe') || has(W, 'comida', 'peixe') || 'prato de peixe sem peixe',
    pao: W => W.comida.some(q => q.pao) || 'pão sem o grão de um pão na comida', tortilhas: W => has(W, 'comida', 'milho') || W.mesa.some(q => q.prato === 'milho') || 'tortilhas sem milho',
    queijo: W => W.bens.some(q => q.k === 'queijo') || 'queijo sem queijo na casa',
    presunto: W => has(W, 'comida', 'carne') || W.bens.some(q => q.k === 'carne_seca') || 'presunto sem carne',
    'peixe-seco': W => has(W, 'comida', 'peixe') || W.bens.some(q => q.k === 'bacalhau' || q.k === 'atum') || 'peixe seco sem peixe',
    alho: W => has(W, 'comida', 'horta') || 'réstia de alho sem a horta', ervas: W => has(W, 'comida', 'horta') || 'ervas sem a horta', milho: W => has(W, 'comida', 'milho') || 'milho pendurado sem milho',
    saco: W => cereal(W) || 'saco sem grão', cesto: W => W.comida.some(q => ['fruta', 'ovos', 'marisco'].includes(q.k)) || 'cesto sem fruta, ovos nem mariscos',
    lenha: W => !!W.lenha || 'lenha sem madeira no armazém do povo',
    panela: W => !!W.cozinha || 'panela sem fogo cozinhando', caldeirao: W => (!!W.cozinha && !!W.metal) || 'caldeirão sem fogo cozinhando ou sem metal',
    // (the lamp of the people's own — its model the one its people makes, At.LUZ — with the oil there is; the candle where it lights candles;
    // the ocote of the lake, the brazier, the lantern of horn by their causes: D-1012)
    lamparina: W => lamp(W, 'lamparina'), 'lamparina-pires': W => lamp(W, 'lamparina-pires'), 'lamparina-pedra': W => lamp(W, 'lamparina-pedra'), 'lamparina-pe': W => lamp(W, 'lamparina-pe'),
    vela: W => (!!W.luz && W.luz.cera) || festa(W, 'vela') || 'vela sem cera nem sebo, ou de um povo que não acende velas (nem a cera da festa)',
    ocote: W => (!!W.luz && !!W.luz.tocha) || 'tocha de ocote sem madeira ou de um povo que não a acende', braseira: (W, t) => (!!W.luz && (!!W.luz.braseira || (/luz-chao/.test(t.key) && !!W.luz.tocha))) || 'braseiro sem frio nem casa rica, sem lenha ou de um povo que não o usa', // (or the splinters of the lake's light, where no wall of the house has room for their holder: L-2959r)
    bula: (W, t, b) => (!!G.CasaAssina && G.CasaAssina.bulas(b).some(id => t.key === 'bula/' + id)) || 'bula de ninguém que tenha crescido na casa', // (L-2959t)
    lanterna: W => (!!W.luz && !!W.luz.lanterna) || 'lanterna de chifre sem o chifre do boi, sem casa rica ou sem o que queimar',
    'pano-dobrado': W => W.weave || W.bens.some(q => q.k === 'tecido') || 'pano onde o povo não tece',
    // (the rug and the hanging of whoever paid for them: a household, a building whose use says whose wealth it shows — L-2251)
    tapete: (W, t, b) => (!!W.pano && (W.pano.tapete || W.weave) && dono(b)) || 'tapete sem tecelagem, sem riqueza ou sem casa que o pagou', tapecaria: (W, t, b) => (!!W.pano && W.pano.tapecaria && dono(b)) || 'tapeçaria sem tecelagem, sem riqueza ou sem casa que a pagou',
    cavilha: () => true, // (the peg of what hangs: its own cause, checked with it)
    suporte: W => (!!W.luz && (!!W.luz.k || W.luz.cera)) || 'suporte de lamparina sem lamparina nem vela',
    'rabisco-a': W => W.rabiscos > 0 || 'riscos de carvão sem doses servidas', 'rabisco-b': W => W.rabiscos > 0 || 'riscos sem doses', 'rabisco-c': W => W.rabiscos > 0 || 'riscos sem doses', 'rabisco-d': W => W.rabiscos > 0 || 'riscos sem doses',
    teia: W => !!W.teia || 'teia numa casa nova ou cuidada',
    // ---- what is served (D-748): the dish of who eats it; the cup of whose round is done
    'comida-peixe': W => eats(W, 'comida-peixe') || 'prato de peixe sem ninguém comendo peixe', 'comida-marisco': W => eats(W, 'comida-marisco') || 'mariscos sem ninguém comendo',
    'comida-carne': W => eats(W, 'comida-carne') || 'carne sem ninguém comendo carne', 'comida-arroz': W => eats(W, 'comida-arroz') || 'arroz sem ninguém comendo arroz',
    'comida-trigo': W => eats(W, 'comida-trigo') || 'pão e caldo sem ninguém comendo', 'comida-cevada': W => eats(W, 'comida-cevada') || 'caldo de cevada sem ninguém comendo',
    'comida-milho': W => eats(W, 'comida-milho') || 'tortilhas sem ninguém comendo', 'comida-sorgo': W => eats(W, 'comida-sorgo') || 'mingau sem ninguém comendo',
    'comida-horta': W => eats(W, 'comida-horta') || 'sopa sem ninguém comendo', 'comida-ovos': W => eats(W, 'comida-ovos') || 'ovos sem ninguém comendo',
    'comida-leite': W => eats(W, 'comida-leite') || 'coalhada sem ninguém comendo', 'comida-fruta': W => eats(W, 'comida-fruta') || 'frutas sem ninguém comendo',
    'comida-mel': W => eats(W, 'comida-mel') || 'pão com mel sem ninguém comendo', 'comida-azeite': W => eats(W, 'comida-azeite') || 'pão com azeite sem ninguém comendo',
    'comida-provisao': W => eats(W, 'comida-provisao') || 'o prato do dia sem ninguém comendo',
    'bebida-cerveja': W => drank(W, 'cerveja') || 'caneca de cerveja sem rodada', 'bebida-cerveja-copo': W => drank(W, 'cerveja') || 'copo de cerveja sem rodada',
    'bebida-vinho': W => drank(W, 'vinho') || 'taça de vinho sem rodada', 'bebida-vinho-copo': W => drank(W, 'vinho') || 'copo de vinho sem rodada',
    'bebida-pulque': W => drank(W, 'pulque') || 'cuia de pulque sem rodada', 'bebida-mel': W => (drank(W, 'mel') && W.couro) || 'chifre de hidromel sem rodada ou sem o couro do abate',
    'bebida-mel-caneca': W => drank(W, 'mel') || 'caneca de hidromel sem rodada',
    // ---- the marks of the night (D-749)
    'mancha-a': W => W.manchas > 0 || 'anel de cerveja sem doses servidas', 'mancha-b': W => W.manchas > 0 || 'anel sem doses', 'mancha-c': W => W.manchas > 0 || 'mancha sem doses', 'mancha-d': W => W.manchas > 0 || 'mancha sem doses',
    ossos: W => W.mesa.some(q => q.jogo) || 'ossinhos sem jogo à mesa',
    cacos: W => (W.chao.some(q => q.k === 'cacos') && W.barro) || 'cacos sem caneca de barro quebrada', 'caneca-caida': W => W.chao.some(q => q.k === 'caneca-caida') || W.caidos.length > 0 || 'caneca caída sem briga nem desmaio',
    poca: W => W.chao.some(q => q.k === 'poca') || W.caidos.length > 0 || 'poça sem nada derramado',
    lousa: W => (!!W.lousa && W.lousa.k === 'lousa') || 'lousa sem o porte da lousa', quadro: W => (!!W.lousa && W.lousa.k === 'quadro') || 'quadro sem o porte do quadro', placa: W => (!!W.lousa && W.lousa.k === 'placa') || 'placa pintada sem casa rica ou grande',
    'pano-ombro': W => !!W.ombro || 'pano no ombro sem taverneiro de povo que tece',
    // ---- the fourth wave (T7, D-880 to D-885): the feast's decorations by what they are made of, its platter; the door barred and
    // broken in; the games at the tables; the cup of who fainted
    'guirlanda-flores': W => festaM(W, 'guirlanda-flores') || 'guirlanda de flores sem festa', 'guirlanda-horta': W => festaM(W, 'guirlanda-horta') || 'guirlanda da horta sem festa',
    bandeirolas: W => (festaM(W, 'bandeirolas') && W.weave) || 'bandeirolas sem festa ou onde o povo não tece', 'pano-festa': W => (festaM(W, 'pano-festa') && W.weave) || 'pano da festa sem festa ou onde o povo não tece',
    'estandarte-classico': W => festaM(W, 'estandarte-classico') || 'estandarte sem festa', 'estandarte-romano': W => festaM(W, 'estandarte-romano') || 'estandarte sem festa',
    'estandarte-grego': W => festaM(W, 'estandarte-grego') || 'estandarte sem festa', 'estandarte-egipcio': W => festaM(W, 'estandarte-egipcio') || 'estandarte sem festa',
    'estandarte-nordico': W => festaM(W, 'estandarte-nordico') || 'estandarte sem festa', 'estandarte-asteca': W => festaM(W, 'estandarte-asteca') || 'estandarte sem festa',
    petalas: W => festa(W, 'petalas') || 'pétalas sem festa',
    'comida-festa-classico': W => pratoF(W, 'comida-festa-classico') || 'prato da festa sem festa', 'comida-festa-romano': W => pratoF(W, 'comida-festa-romano') || 'prato da festa sem festa',
    'comida-festa-grego': W => pratoF(W, 'comida-festa-grego') || 'prato da festa sem festa', 'comida-festa-egipcio': W => pratoF(W, 'comida-festa-egipcio') || 'prato da festa sem festa',
    'comida-festa-nordico': W => pratoF(W, 'comida-festa-nordico') || 'prato da festa sem festa', 'comida-festa-asteca': W => pratoF(W, 'comida-festa-asteca') || 'prato da festa sem festa',
    tranca: W => (!!W.porta && W.porta.estado === 'trancada') || 'tranca numa porta que não está trancada',
    'porta-caida': W => (!!W.porta && W.porta.estado === 'arrombada') || 'porta caída numa porta que não foi arrombada', lascas: W => (!!W.porta && W.porta.estado === 'arrombada') || 'lascas sem arrombamento',
    dado: W => W.jogos.some(q => q.dados) || 'dados sem jogo de dados', 'copo-dados': W => W.jogos.some(q => q.dados && q.dados.copo) || 'copo de dados sem jogo',
    cartas: W => W.jogos.some(q => q.cartas) || 'cartas sem jogo de cartas', monte: W => W.jogos.some(q => q.cartas && q.cartas.monte) || 'monte sem jogo de cartas',
  };
  // ---- the seats of power (js/dentro-poder.js, D-1100 to D-1109): each thing read again from the world — the store of the people, its years, its wars —,
  // not from the record alone
  const fc = b => G.Fac.ofSet(b.set), tem = (b, k) => { const f = fc(b); return !!f && (f.stock[k] || 0) >= 1; };
  const doc = (W, k) => (!!W.poder && W.poder.arq.tipos.includes(k)) || `${k} de um povo que não escreve nisso`;
  const bem = (k, m) => (W, t, b) => (t.bem && (k ? k.includes(t.bem) : true) && !!W.poder && W.poder.tes.some(q => q.k === t.bem) && tem(b, t.bem)) || `${m} sem o bem no armazém do povo`;
  const DP = {
    'saco-selado': (W, t, b) => (!!W.poder && !!W.poder.moeda && W.poder.moeda.sacos > 0 && tem(b, 'moedas')) || 'saco de moedas sem o dinheiro do povo',
    lingote: bem(['ouro', 'estanho', 'prata'], 'barra'), lingotes: bem(['ouro', 'estanho', 'prata'], 'pilha de barras'), 'lingote-boi': bem(['cobre'], 'lingote'), cofrinho: bem(['joias'], 'cofrinho'), 'tigela-contas': bem(['perolas', 'coral'], 'tigela'), presas: bem(['marfim'], 'presas'),
    'rolo-pano': bem(['seda'], 'seda'), tecidos: (W, t, b) => (t.bem === 'moedas' ? (!!W.poder && !!W.poder.grande && W.poder.grande.pano === 1 && tem(b, 'moedas')) || 'mantas do grande valor sem o dinheiro do povo' : bem(['tecido'], 'panos')(W, t, b)), 'pele-rolo': bem(['pele_rara'], 'peles'), 'plumas-feixe': bem(['plumas'], 'plumas'), 'pote-selado': (W, t, b) => (W.barro ? bem(['incenso', 'especiarias'], 'pote')(W, t, b) : 'pote de barro sem a cerâmica'),
    rolos: W => doc(W, 'rolos'), 'rolos-1': W => doc(W, 'rolos'), tabuletas: W => doc(W, 'tabuletas'), 'tabuletas-1': W => doc(W, 'tabuletas'), livros: W => doc(W, 'livros'), 'livros-1': W => doc(W, 'livros'), 'tabuas-barro': W => doc(W, 'tabuas-barro'), 'tabuas-barro-1': W => doc(W, 'tabuas-barro'),
    'varas-conta': W => doc(W, 'varas-conta'), 'nos-conta': W => doc(W, 'varas-conta'), // (the count of who does not write — and of a people whose writing is for stones: P.ESCRITA)
    'rolo-aberto': W => doc(W, 'rolos'), 'tabuleta-aberta': W => doc(W, 'tabuletas'), 'livro-aberto': W => doc(W, 'livros'), 'tabua-barro': W => doc(W, 'tabuas-barro'), tinteiro: W => (!!W.poder && !!W.poder.arq.esc) || 'tinta de quem não escreve', estilete: W => (!!W.poder && !!W.poder.arq.esc) || 'estilete de quem não escreve',
    'folha-couro': W => (!!W.poder && !!W.couro && !!G.DentroPoder.escreve(W.civ, W.poder.arq.tipos[0]).couro) || 'a pele sob a escrita de quem não escreve em tábuas, ou não tem couro',
    selo: (W, t, b) => (!!W.poder && W.poder.selo > 0 && W.poder.selo === fc(b).leader) || 'selo sem quem governe',
    mastro: (W, t, b) => (t.de === 'luto' ? !!G.TavernaContexto.luto(fc(b).id) : ((G.S.wz && G.S.wz.wars || []).some(w => (w.end && w.treaty && w.treaty.winner === fc(b).id && (w.treaty.loser ? w.treaty.loser === t.de : w.a.includes(t.de) || w.b.includes(t.de))) || (w.peaces || []).some(q => q.winner === fc(b).id && (q.a === t.de || q.b === t.de))) || (G.S.factions.get(t.de) || {}).conq === fc(b).id) && (!t.civ || t.civ === ((G.S.factions.get(t.de) || {}).civ || 'classico'))) || 'estandarte de um povo que não foi vencido, ou luto por ninguém',
    manto: (W, t, b) => (W.weave || W.couro) && [...G.S.villagers.values()].some(v => v.inside === b.id && v.role === 'guerreiro' && !v.sleeping && v.task && G.Atmos.POST.has(v.task.type) && G.Fac.idOfV(v) === fc(b).id) || 'manto sem guarda da casa, ao seu posto', trouxa: W => (!!W.poder && W.poder.ajuda + W.poder.mantos > 0) || 'trouxa de ninguém', 'manta-dobrada': W => W.weave || W.couro || 'manta sem lã nem couro',
    'roupa-dobrada': W => W.weave || W.couro || 'roupa sem pano nem couro', brinquedo: W => (!!W.poder && W.poder.filhos > 0) || 'brinquedo sem criança', 'vaso-flores': W => (!!W.poder && !!W.poder.flor && W.barro && !W.poder.luto) || 'flores no frio, sem jarro ou em luto', pimentas: W => has(W, 'comida', 'horta') || 'pimentas sem a horta', 'carne-tiras': W => has(W, 'comida', 'carne') || has(W, 'bens', 'carne_seca') || 'tiras de carne sem carne', cebolas: W => has(W, 'comida', 'horta') || 'cebolas sem a horta', 'tabua-corte': W => has(W, 'comida', 'horta') || 'legumes sem a horta',
  };
  const deForma = (W, f) => !!W.poder && ((!!W.poder.moeda && W.poder.moeda.forma === (f === 'fio' ? 'barra' : f)) || (f === 'disco' && !!W.poder.grande && !W.poder.grande.pano)); // (its own coin; the discs of the great value)
  for (const f of ['disco', 'anel', 'barra', 'fio', 'grao']) for (const z of ['p', 'm', 'g']) DP[`moedas-${f}-${z}`] = (W, t, b) => (deForma(W, f) && tem(b, 'moedas')) || 'moedas sem o dinheiro do povo, ou de outra forma que não a sua';
  // (the money told and weighed; the yarn of who lives there; the feast's garlands, by the city's own feast and the cold: D-1106)
  const emFesta = b => { const q = G.S.settlements.get(b.set), p0 = q && q.festPlan; return !!q && (q.feast > 0 || !!(p0 && p0.day === G.S.day && p0.key && !p0.cancel)); };
  Object.assign(DP, { 'moedas-colunas': (W, t, b) => (deForma(W, 'disco') && tem(b, 'moedas')) || 'colunas de moedas sem o dinheiro do povo', balanca: (W, t, b) => (!!W.poder && !!W.poder.moeda && tem(b, 'moedas') && G.Origem.matOK(fc(b).id, t.mt, fc(b).tech.known)) || 'balança sem dinheiro a pesar, ou de um metal que o povo não tem',
    novelos: (W, t, b) => (W.weave && [...G.S.villagers.values()].some(v => v.home === b.id)) || 'novelos onde ninguém mora, ou o povo não tece', 'guirlanda-gomo': (W, t, b) => (emFesta(b) && !!W.poder && W.poder.festa === 'flores') || 'guirlanda sem festa, ou de flores no frio', 'guirlanda-ramo': (W, t, b) => (emFesta(b) && !!W.poder && W.poder.festa === 'ramos' && tem(b, 'wood')) || 'ramos sem festa ou sem a lenha do povo', 'guirlanda-laco': (W, t, b) => (emFesta(b) && W.weave) || 'laço sem festa, ou de um povo que não tece' });
  const doDom = b => { const f = fc(b), a = f && f.aud; return !!a && a.b === b.id && !!a.dom && a.dom.n > 0; }; // (an embassy heard in this house, that brought something)
  // (and what the workshop's own things are there for in such a house: a basket of the treasury's cacao, the hall's cups on their sideboard)
  const CESTO = CAUSA.cesto, SACO = CAUSA.saco; DP.cesto = (W, t, b) => (t.dom ? doDom(b) || 'presente sem embaixada' : t.bem ? bem(['cacau'], 'cesto')(W, t, b) : CESTO(W, t, b)); DP.saco = (W, t, b) => (t.dom ? doDom(b) || 'presente sem embaixada' : SACO(W, t, b)); const APAR = k => { const f = CAUSA[k]; DP[k] = (W, t, b) => ((t.aparador || t.banq || t.guarda) && W.poder ? (t.guarda && !W.poder.mantos ? 'caneca de guarda sem guarda de serviço' : t.banq && !W.poder.banquete ? 'mesa posta sem banquete' : W.barro || k === 'caneca-madeira' || 'louça do salão sem a olaria do povo') : f(W, t, b)); }; for (const k of ['taca', 'copo', 'caneca', 'caneca-madeira']) APAR(k);
  for (const k in CAUSA) if (/^comida-/.test(k) && !DP[k]) { const f = CAUSA[k]; DP[k] = (W, t, b) => (t.banq ? (!!W.poder && !!W.poder.banquete) || 'mesa posta sem banquete' : f(W, t, b)); } // (the banquet's dishes: rule 595)
  Object.assign(CAUSA, DP);
  // (what hangs on a house's rack is the sign of a trade somebody grown of that house keeps, of a stuff the people has: D-1550, rule 990)
  const FORA = { 'casa-fio-conchas': ['marisco'], 'casa-fio-peixes': ['peixe'], 'casa-fio-frutas': ['fruta'], 'casa-fio-cebolas': ['horta'], 'casa-fio-pimentas': ['horta'], milho: ['milho'], 'sinal-molhos': ['trigo', 'cevada', 'sorgo', 'arroz'] };
  // (a peg's: the tool of a grown one who lives here and is in, or its clean place while they are out — never both, never of another: D-1551)
  const NOPREGO = (W, t, b) => { const v = G.S.villagers.get(t.prego), DC = G.DentroCasa; if (!v || v.home !== b.id) return 'prego de quem não mora na casa'; if (!G.Vg.grown(v) || v.captive) return 'prego de quem não é um crescido livre da casa'; const k = DC.ferramenta(v); if (!k || G.Itens.def(k).kind !== t.k.slice(3).split('.')[0]) return `prego com o que não é a ferramenta de quem é ${v.roleBack || v.role}`; return (t.k[1] === 't') === (v.inside === b.id && G.Inv.ACT_TOOL[v.act] !== G.Itens.def(k).kind && !G.Inv.kitReal(v)) ? true : 'a ferramenta no prego de quem saiu com ela, ou só o lugar dela com o dono em casa'; };
  const OFICIO = (W, t, b) => { const v = G.S.villagers.get(t.v), f = fc(b); if (!v || v.home !== b.id) return 'sinal do ofício de quem não mora na casa'; if (!G.Vg.grown(v)) return 'sinal do ofício de quem ainda não cresceu'; if ((v.roleBack || v.role) !== t.sinal) return `sinal de ${t.sinal} de quem é ${v.roleBack || v.role}`;
    if ((t.pmat === 'ferro' || t.pmat === 'bronze') && !G.Origem.matOK(f.id, t.pmat, f.tech.known)) return `ferramenta de ${t.pmat} de um povo que não o tem`; if (/^sinal-(serra|forja)$/.test(t.k) && !W.metal) return 'serra ou forja sem metal'; if (t.k === 'sinal-pele' && !W.couro) return 'pele sem couro'; if (t.k === 'sinal-potes' && !W.barro) return 'potes sem barro'; if (t.k === 'casa-meada' && !W.weave) return 'meada de um povo que não fia';
    if (t.k === 'casa-fio-pimentas' && W.civ !== 'asteca') return 'pimentas fora da terra delas'; const q = FORA[t.k]; if (q) { const p = G.Origem.parts('f:' + f.id, 'food'); if (!q.some(k => (p[k] || 0) >= 0.24 || W.comida.some(c => c.k === k))) return `${t.k} sem ${q.join(' nem ')} no livro do povo nem na despensa`; } return true; };
  // (the mats of the night, rolled: as many as the room has of somebody's that nobody lies on — D-1553)
  const ROLOS = (W, t, b) => { const n = G.Interiors.esteiras(b).filter(e => !e.it.de && t.salas.includes(e.it.room) && e.donos.length && !e.deitados.length && !e.ocupada).length; return (n > 0 && t.rolo <= n + 1) || `esteira enrolada (${t.rolo}) num cômodo que tem ${n} por abrir`; };
  // (a toy, of a child of three to seven who lives there; the bands, of a baby under two; both of a stuff the people has — D-1554)
  const CRIANCA = (W, t, b) => { const v = G.S.villagers.get(t.v); if (!v || v.home !== b.id) return `${t.k} de quem não mora na casa`; if (t.k === 'faixas') return v.age >= 2 ? 'faixas sem bebê' : !W.weave ? 'faixas de um povo que não tece' : true; return v.age < 3 || v.age >= 8 ? `brinquedo de quem tem ${v.age | 0} anos` : t.k === 'bicho-barro' && !W.barro ? 'bicho de barro sem barro' : t.k === 'boneca' && !W.weave ? 'boneca de pano sem pano' : true; };
  // (what the door tells: one thing — a grown one dead today or yesterday, a birth, the feast of the town — D-1555)
  const COBERTA = (W, t) => { const v = G.S.villagers.get(t.v); return !(W.weave || W.couro) ? 'coberta num povo sem fio nem couro' : (v && v.sleeping && v.age >= 2) || 'coberta sobre quem não dorme'; }; // (D-1556)
  const PORTA = (W, t, b) => { const S = G.S, v = t.v ? S.villagers.get(t.v) : null; if (t.porta === 'luto') { const d = S.dead.get(t.v); if (t.k !== (W.civ === 'romano' ? 'cipreste' : 'pano-cru')) return `${t.k} por luto num povo ${W.civ}`; return (d && d.age >= 18 && S.day - d.died <= 1 && G.Atmos.moradores(b).some(q => q.widow === d.id || q.father === d.id || q.mother === d.id)) || 'luto à porta por quem não morreu ontem, ou não era dali'; }
    if (t.porta === 'nasceu') return !v || v.home !== b.id || v.age >= 2 || S.day - v.born > 1 ? 'nascimento à porta sem quem tenha nascido ontem ou hoje' : t.k === (W.civ === 'romano' ? 'ramo-festa' : W.civ === 'grego' ? (v.g === 'm' ? 'ramo-oliveira' : 'fita-la') : '') || `${t.k} à porta de um povo ${W.civ}`;
    return t.k !== 'ramo-festa' ? `${t.k} por festa` : !emFesta(b) ? 'ramo de festa num dia sem festa' : G.TavernaContexto && G.TavernaContexto.luto(fc(b).id) ? 'ramo de festa num povo de luto' : true; };
  // (the crockery: a bowl of who eats in the house, laid in the hours of the supper and full only when it is cooked; a cloth over the one of who is far; a cloth of no colour for a grown one dead today or yesterday, of those the house wept; the pile, of
  // as many as it says — D-1552)
  const LOUCA = (W, t, b) => { const S = G.S, L = G.Lar, As = G.CasaAssina, v = t.v ? S.villagers.get(t.v) : null, ceia = L.SUPPER(S.time); if (t.louca === 'pilha') return t.n > 0 && t.n <= G.Atmos.moradores(b).filter(q => q.age >= 2).length ? true : `pilha de ${t.n} tigelas numa casa de ${G.Atmos.moradores(b).length}`;
    if (t.louca === 'luto') { const d = S.dead.get(t.v); return (d && d.age >= 18 && S.day - d.died <= 1 && G.Atmos.moradores(b).some(q => q.widow === d.id || q.father === d.id || q.mother === d.id)) || 'pano de luto por quem não morreu ontem, ou não era dali'; }
    if (!v || v.home !== b.id || v.age < 2) return 'tigela de quem não come ali'; if (t.louca === 'fora') return As.fora(v) || 'pano por cima da tigela de quem não está longe'; if (As.fora(v)) return 'mesa posta para quem está longe';
    return !ceia ? 'mesa posta fora da hora da ceia' : t.k === 'tigela-cheia' && !L.cooked(b) ? 'tigela cheia de uma ceia que ninguém fez' : true; };
  // (the hands' catalogue: an arm of those the people forged — no more of a kind than its share —, a ball of a child's, the knife that notches the tallies; a noble pack's small thing has the cause of the workshop's)
  const PODER = t => (/^it:bola/.test(t.k) ? DP.brinquedo : /^it:faca/.test(t.k) ? (W, q, b) => (!!W.poder && 'it:' + W.poder.arq.faca === q.k && G.Origem.matOK(fc(b).id, q.k.split('.')[1], fc(b).tech.known)) || 'faca de entalhar num povo que escreve, ou de um metal que não tem' : /^it:/.test(t.k) ? (W, q, b) => (tem(b, 'armas') && W.arsenal.some(a => 'it:' + a.k === q.k)) || 'arma que o povo não tem no armazém' : /^nb:.*\/taca$/.test(t.k) ? CAUSA.taca : /^nb:.*\/(?:prato|jarra|copinho|pilha-copinhos)$/.test(t.k) ? (W, q) => (!!W.poder && W.barro && (!!q.aparador || (!!q.banq && !!W.poder.banquete))) || 'louça do salão fora do aparador e da mesa posta, ou sem a olaria do povo' : /^nb:.*\/rhyton$/.test(t.k) ? (W, q, b) => (!!q.aparador && ['ouro', 'prata', 'bronze'].some(x => G.Origem.matOK(fc(b).id, x, fc(b).tech.known))) || 'uma cabeça de metal precioso num povo que não o tem' : /^nb:.*\/(?:selo|sinete)$/.test(t.k) ? DP.selo : /^nb:.*\/varas$/.test(t.k) ? DP['varas-conta'] : /^nb:.*\/tabletes-prateleira$/.test(t.k) ? DP['tabuas-barro'] : /^nb:.*\/cacau$/.test(t.k) ? bem(['cacau'], 'cacau') : null);
  for (const c of ['asteca', 'classico', 'egipcio', 'grego', 'nordico', 'romano']) { const f = CAUSA['estandarte-' + c]; CAUSA['estandarte-' + c] = (W, t, b) => (t.de ? (W.poder ? DP.mastro(W, t, b) : 'troféu ou luto fora de uma sede') : f(W, t, b)); } // (hung in a chief's house, where no pole stands: L-2349k)
  for (const c of ['asteca', 'classico', 'egipcio', 'grego', 'nordico', 'romano']) { CAUSA['bandeira-' + c] = (W, t, b) => (!W.poder ? 'troféu fora de uma sede' : t.civ !== c ? `a bandeira de um povo ${c} num troféu de outro (${t.civ})` : DP.mastro(W, t, b)); CAUSA['manto-' + c] = (W, t, b) => (!W.weave ? 'manto de pano de um povo que não tece' : W.civ !== c && G.DentroPoder.ARMA[W.civ] ? `o manto de um povo ${c} em casa de outro` : DP.manto(W, t, b)); CAUSA['guirlanda-gomo-' + c] = (W, t, b) => (W.civ !== c && G.DentroPoder.ARMA[W.civ] ? `a guirlanda de um povo ${c} em casa de outro` : CAUSA['guirlanda-gomo'](W, t, b)); } // (each people's own: L-2349m, L-2349n, L-2349q)
  CAUSA['tabua-corte-asteca'] = (W, t, b) => (W.civ !== 'asteca' ? 'a tábua da terra do milho noutra cozinha' : CAUSA['tabua-corte'](W, t, b)); // (its own food, its own glass: L-2349o)
  QA.dentroCausa = CAUSA; // (for the guard: every thing of the file has its cause here — rule 296)
  // (two things in one place — each box as it lies, the round things by their circles —: a bar of gold inside the cloth, a cup inside another. What a hand heaps
  // is not that: coins run together, the bags' feet in them. [[how far one goes into the other, the one, the other], …], the worst first — T-2246)
  const entra = (p, q) => { const dx = q.t.x - p.t.x, dz = q.t.z - p.t.z; if (p.r && q.r) return p.r + q.r - Math.hypot(dx, dz); if (p.r) return entra(q, p); if (q.r) { const a = Math.abs(dx * p.c - dz * p.z) - p.a, c = Math.abs(dx * p.z + dz * p.c) - p.n; return q.r - (a > 0 && c > 0 ? Math.hypot(a, c) : Math.max(a, c)); }
    let f = 9; for (const [x, z] of [[p.c, -p.z], [p.z, p.c], [q.c, -q.z], [q.z, q.c]]) { const r = o => o.a * Math.abs(o.c * x - o.z * z) + o.n * Math.abs(o.z * x + o.c * z); f = Math.min(f, r(p) + r(q) - Math.abs(dx * x + dz * z)); } return f; };
  const MOEDAS = /^moedas-/, SOLTO = /^(moedas-|saco-selado$)/, ORELHA = /(^|\/)taca$/; // (a cup with ears is its bowl: two may stand ear by ear)
  // (an arm turned as it hangs or leans: its box there; an arm and the peg it hangs from: one mark — D-1105b)
  const caixaPre = (m, M) => { const X = [9, 9, 9, -9, -9, -9]; for (const x of [-m.w / 2, m.w / 2]) for (const y of [0, m.h]) for (const z of [-m.d / 2, m.d / 2]) for (let i = 0; i < 3; i++) { const v = M[i] * x + M[4 + i] * y + M[8 + i] * z + M[12 + i]; X[i] = Math.min(X[i], v); X[3 + i] = Math.max(X[3 + i], v); } return X; }, noPar = t => t.key.replace('/cavilha/', '/armeiro/');
  // (where a thing may hang in a building: the top of each peg, 56 mm out of its wall, and the pegs and the posts a rack's own model says — its anchors)
  const PINO = 0.0276; const pinosDe = (b, p, list) => { const out = list.filter(t => t.k === 'cavilha').flatMap(t => [[0.016, PINO], [0.034, 0.029]].map(([z, y]) => [t.lv, t.x + z * t.s[2] * Math.sin(t.ry || 0), t.y + y, t.z + z * t.s[2] * Math.cos(t.ry || 0)])); /* (where a cord lies, and its button, that a helmet sits on) */ const MV = G.Movel3D; if (MV && MV.pick) for (const it of p.items) { if (it.kind !== 'armeiro') continue; const mv = MV.pick(it.kind, MV.look(b).civ, it.w, it.d, it.h), l = p.levels.find(q => q.lv === it.lv); if (!mv || !l) continue; const c = Math.cos(it.ry || 0), n = Math.sin(it.ry || 0); for (const a of MV.anchorsOf(mv)) if (/^(espada|elmo|lanca|escudo)$/.test(a.k)) out.push([it.lv, it.x + a.x * c + a.z * n, l.y + (it.y || 0) + FLOOR_UP + a.y, it.z - a.x * n + a.z * c, a.k]); } return out; };
  QA.dentroJuntas = list => { const out = [], por = new Map(); for (const t of list) { const m0 = MD(t.k); if (!m0 || !t.it || t.on === 'parede' || t.on === 'teto') continue; const m = t.deita ? { w: m0.h, d: m0.d, h: m0.w } : m0, s = t.s || [1, 1, 1], a0 = m.w * s[0] / 2, n = m.d * s[2] / 2, a = ORELHA.test(t.k) ? Math.min(a0, n) : a0, k = t.lv + '/' + t.it; (por.get(k) || por.set(k, []).get(k)).push({ t, a, n, r: Math.abs(a - n) < 0.12 * a ? (a + n) / 2 : 0, y0: t.y, y1: t.y + m.h * s[1], c: Math.cos(t.ry || 0), z: Math.sin(t.ry || 0) }); if (t.on === 'armeiro' && t.pre) { const o = por.get(k)[por.get(k).length - 1], X = caixaPre(m0, t.pre); Object.assign(o, { a: (X[3] - X[0]) / 2, n: (X[5] - X[2]) / 2, r: 0, y0: t.y + X[1], y1: t.y + X[4], t: Object.assign({}, t, { x: t.x + (X[0] + X[3]) / 2 * o.c + (X[2] + X[5]) / 2 * o.z, z: t.z - (X[0] + X[3]) / 2 * o.z + (X[2] + X[5]) / 2 * o.c }) }); } }
    for (const B of por.values()) for (let i = 1; i < B.length; i++) for (let j = 0; j < i; j++) { const p = B[i], q = B[j]; if (noPar(p.t) === noPar(q.t)) continue; if (Math.min(p.y1, q.y1) - Math.max(p.y0, q.y0) < 0.02 || (MOEDAS.test(p.t.k) && SOLTO.test(q.t.k)) || (MOEDAS.test(q.t.k) && SOLTO.test(p.t.k))) continue; const f = entra(p, q); if (f > 0.025) out.push([f, p.t, q.t]); } return out.sort((a, b) => b[0] - a[0]); };
  // (the walls' faces of a storey, as the plan has them: the distance of a point to the nearest face)
  // (the distance to the nearest face of a wall of the storey — and to the ring of a round hut, the shell's inner face on its ground storey:
  // the plan keeps the ring as the shell, not as a wall, L-2254)
  // (a dressed piece is as long as its room has made it, not as the plan's box: what stands on it is judged by its own boards, as they are drawn)
  const naNobre = (b, p, it, t) => G.Dentro3D.surfacesOf(b, p).some(s => { if (s.it.id !== it.id || !s.nobre) return false; const c = Math.cos(it.ry || 0), n = Math.sin(it.ry || 0), dx = t.x - it.x, dz = t.z - it.z; return Math.abs(dx * c - dz * n - s.x) < s.w / 2 + 0.06 && Math.abs(dx * n + dz * c - s.z) < s.d / 2 + 0.06 && Math.abs(t.y - s.y) < 0.03; });
  const faceDist = (p, lv, x, z) => { let d = 1e9; for (const w of p.walls) { if (w.lv !== lv) continue; const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const L2 = ax * ax + az * az || 1; const t = G.clamp(((x - w.a[0]) * ax + (z - w.a[1]) * az) / L2, 0, 1); d = Math.min(d, Math.hypot(x - w.a[0] - ax * t, z - w.a[1] - az * t) - w.t / 2); }
    const sh = p.shell; if (sh && sh.kind === 'round' && lv === Math.min(...p.levels.map(q => q.lv))) d = Math.min(d, sh.r - sh.t - Math.hypot(x - sh.cx, z - sh.cz)); return d; };
  const ovR = (a, c, m) => a[0] < c[2] + m && c[0] < a[2] + m && a[1] < c[3] + m && c[1] < a[3] + m;
  // (what a storey keeps clear, the plan's own: the doors' ways, the stairs, the corridor — turned to the lot — and where one stands)
  const keep = (p, lv) => { const In = G.Interiors, P0 = p._P, s = p.side, L = p.lot.w; const out = [];
    if (P0 && P0.keepClear) for (const r of P0.keepClear(lv)) { const a = In.toLoc(s, L, r[0], r[1]), c = In.toLoc(s, L, r[2], r[3]); out.push([Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1])]); }
    for (const it of p.items) if (it.lv === lv) for (const sp of it.spots || []) if (!sp.on) out.push([sp.x - 0.25, sp.z - 0.25, sp.x + 0.25, sp.z + 0.25]);
    return out; };
  QA.dentro = function (list) {
    const out = []; const D = G.Dentro3D, At = G.Atmos, In = G.Interiors; if (!D || !D.plan || !At || !At.within || !G.MESH3D) return out;
    for (const b of list) {
      if (!b || !b.built || b.type === 'ruin') continue; const p = G.Space.planMade ? G.Space.planMade(b) : null; if (!p || !p.grid) continue;
      const W = At.within(b); const pl = D.plan(b, p, true); const tag = `${b.type}#${b.id}`; const L = p.lot.w; const S = D.surfacesOf ? D.surfacesOf(b, p) : [], PN = pinosDe(b, p, pl.list);
      const fac = G.Fac.ofSet(b.set); const fid = fac ? fac.id : 0; const known = fac && fac.tech ? fac.tech.known : null;
      const counts = {}; for (const t of pl.list) counts[t.k] = (counts[t.k] || 0) + 1;
      // what the counts may be at most, by the world: a vessel a unit of drink (and the open one), the marks, the cups of the seats
      const units = W.bebida.reduce((n, q) => n + q.n + (q.aberta ? 1 : 0), 0) + 1 + W.bens.reduce((n, q) => n + (['anforeta', 'pote', 'potes'].includes(q.como) ? q.n : 0), 0);
      const vessels = ['jarra', 'jarra-alta', 'anforeta', 'pote', 'cabaca', 'jarro-madeira'].reduce((n, k) => n + (counts[k] || 0), 0);
      if (vessels > units + 1) out.push([3, `${tag}: ${vessels} jarras e ânforas desenhadas para ${units - 1} unidade(s) de bebida e guardados`, b.id]);
      // (the arms drawn are no more than the people has; the coin's heaps and the cups of a laid table by the same count — D-1105)
      if (W.arsenal) { const n = pl.list.filter(t => /^it:/.test(t.k) && !t.prego && !/^it:(bola|faca)/.test(t.k)).length, tot = W.arsenal.reduce((s, q) => s + q.n, 0), q = fac ? Math.floor(fac.stock.armas || 0) : 0; if (n > tot || tot > q) out.push([2, `${tag}: ${n} armas desenhadas, ${tot} da casa, ${q} no armazém do povo (nada vem do nada)`, b.id]);
        // (and each of a metal the store's arms are of, by the ledger — its own, or its fittings': L-2340c)
        const de = fac && G.Origem && G.Origem.parts ? G.Origem.parts('f:' + fac.id, 'armas') : null, sabe = de && Object.keys(de).length && !(de['?'] > 0); if (sabe) for (const t of pl.list) { const x = /^it:(?:lanca|espada|arco|clava|escudo|elmo|couraca)(?:\.(\w+))?$/.exec(t.k), m = x && (t.mt || (/^(?:pedra|bronze|ferro)$/.test(x[1]) ? x[1] : null)); if (m && !(de[m] > 0)) { out.push([2, `${tag}: ${t.k} de ${m}, e as armas do armazém são de ${Object.keys(de).join(' e ')} (nada vem do nada)`, b.id]); break; } } }
      if (pl.list.some(t => t.banq) && !(W.poder && W.poder.banquete)) out.push([3, `${tag}: a mesa posta sem banquete`, b.id]);
      if (W.poder) for (const [f, t, q] of QA.dentroJuntas(pl.list).slice(0, 4)) out.push([3, `${tag}: ${t.k} (${t.key}) ${(f * 100).toFixed(0)} cm dentro de ${q.k} (${q.key})`, b.id]);
      const marks = ['rabisco-a', 'rabisco-b', 'rabisco-c', 'rabisco-d'].reduce((n, k) => n + (counts[k] || 0), 0); if (marks > W.rabiscos) out.push([3, `${tag}: ${marks} riscos de carvão para ${W.rabiscos} (doses servidas: ${b.served || 0})`, b.id]);
      const rings = ['mancha-a', 'mancha-b', 'mancha-c', 'mancha-d'].reduce((n, k) => n + (counts[k] || 0), 0); if (rings > W.manchas) out.push([3, `${tag}: ${rings} anéis de cerveja para ${W.manchas} (doses servidas: ${b.served || 0})`, b.id]);
      // (what is served is as much as the world says is eaten, hot only while it is — D-748)
      const byId = new Map(W.mesa.map(q => [q.id, q]));
      for (const t of pl.list) {
        const g = /\/mesa\/(\d+)\/(prato|caneca)$/.exec(t.key); const q = g ? byId.get(+g[1]) : null; if (!g || !q) continue;
        const st = g[2] === 'prato' ? q.ps : q.cs; if ((t.st | 0) !== st) out.push([3, `${tag}: ${t.k} na mesa de #${q.id} no estágio ${t.st | 0}, o mundo diz ${st} (${q.why})`, b.id]);
        if (t.quente && (HOTD[t.k] === 0 || G.S.clock - (t.t0 || 0) >= At.COOL)) out.push([3, `${tag}: ${t.k} com vapor ${HOTD[t.k] === 0 ? 'num prato que não vem quente' : `servido há ${(G.S.clock - t.t0).toFixed(1)} s (esfria em ${At.COOL})`}`, b.id]);
      }
      for (const t of pl.list) {
        if (t.k === 'vela' && W.luz && (t.vs | 0) !== Math.min(3, Math.floor((1 - W.luz.vela) * 4 + 1e-6))) out.push([3, `${tag}: a vela no tanto ${t.vs | 0}, a noite deixou ${W.luz.vela.toFixed(2)}`, b.id]);
        if (t.k === 'lenha' && W.lenha && (t.st | 0) !== 4 - W.lenha.q) out.push([3, `${tag}: a pilha de lenha no tanto ${4 - (t.st | 0)}/4, há ${W.lenha.q}/4 (${W.lenha.why})`, b.id]);
      }
      for (const t of pl.list) {
        const m = MD(t.k); const what = `${tag}: ${t.k} (${t.on}, ${t.key})`;
        if (!m) { out.push([3, `${what} sem modelo`, b.id]); continue; }
        // the cause
        if (!t.why) out.push([3, `${what} sem o porquê`, b.id]);
        const c = t.sinal ? OFICIO : t.prego ? NOPREGO : t.louca ? LOUCA : t.rolo ? ROLOS : t.crianca ? CRIANCA : t.porta ? PORTA : t.coberta ? COBERTA : CAUSA[t.k] || PODER(t); const r = c ? c(W, t, b) : 'coisa sem regra de causa no verificador'; if (r !== true && !(r && typeof r !== 'string')) out.push([3, `${what}: ${r}`, b.id]);
        if (CLAY[t.k] && !W.barro) out.push([2, `${what} de barro onde o povo nunca teve a cerâmica (nada vem do nada)`, b.id]);
        if (t.k === 'caldeirao' && !W.metal) out.push([2, `${what} de metal onde o povo não tem metal`, b.id]);
        // (the stuff of a light: the clay where the people has had the ware, the bronze and the iron where it has had them — D-1012)
        if (t.lmat === 'barro' && !W.barro) out.push([2, `${what} de barro onde o povo nunca teve a cerâmica (nada vem do nada)`, b.id]);
        if ((t.lmat === 'bronze' || t.lmat === 'ferro') && !G.Origem.matOK(fid, t.lmat, known)) out.push([2, `${what} de ${t.lmat} onde o povo não tem a arte e o metal (nada vem do nada)`, b.id]);
        if (t.lit && W.poder && At.salas) { const s = At.salas(b), m = s && p.rooms.find(q => (q.lv || 0) === (t.lv || 0) && t.x >= q.r[0] && t.x <= q.r[2] && t.z >= q.r[1] && t.z <= q.r[3]); if (m && !s.has(m.id)) out.push([3, `${what} acesa numa sala onde ninguém está acordado (${m.fn}: G.Atmos.salas, L-2349h)`, b.id]); }
        if (t.lit && !(W.luz && W.luz.acesa) && !(t.festa && W.festa && W.festa.acesa) && !(t.conselho && W.conselho && At.lit(b))) out.push([3, `${what} acesa sem ninguém acordado no escuro (${W.luz ? W.luz.why : 'nada para queimar'})`, b.id]);
        // (a part of the feast's platter only of what the recipe spent; a die on a face of its own)
        if (/^comida-festa-/.test(t.k) && W.festa && W.festa.prato && JSON.stringify(t.de || []) !== JSON.stringify(W.festa.prato.de)) out.push([3, `${what}: as partes do prato da festa não são as que a receita gastou`, b.id]);
        if (t.k === 'dado' && !(t.face >= 0 && t.face <= 6)) out.push([3, `${what}: um dado sem a face que o mundo jogou`, b.id]);
        // in the lot
        const pad = t.on === 'fora' ? 0.1 : 0; if (!(t.x > -pad && t.x < L + pad && t.z > -pad && t.z < L + pad)) out.push([2, `${what} fora do lote (${t.x}, ${t.z})`, b.id]);
        const l = p.levels.find(q => q.lv === t.lv); if (!l) { out.push([3, `${what} num andar que a planta não tem`, b.id]); continue; }
        if (/^(tapete|tapecaria)$/.test(t.k) && W.poder && G.Sala3D && G.Sala3D.rooms && G.Sala3D.rooms(b, p).some(r => (r.lv || 0) === t.lv && t.x > r.r[0] && t.x < r.r[2] && t.z > r.r[1] && t.z < r.r[3])) out.push([3, `${what}: um pano da oficina numa sala que a arte nobre veste (ela tem os seus)`, b.id]); // (D-1104)
        if (t.pino && !PN.some(q => q[0] === t.lv && Math.hypot(q[1] - t.pino[0], q[2] - t.pino[1], q[3] - t.pino[2]) < 0.01)) out.push([3, `${what} pendurado de coisa nenhuma: sem cavilha em ${t.pino}`, b.id]);
        const sx = t.s[0], sz = t.s[2], c0 = Math.abs(Math.cos(t.ry)), s0 = Math.abs(Math.sin(t.ry));
        const hw = (m.w / 2 * sx) * c0 + (m.d / 2 * sz) * s0, hd = (m.w / 2 * sx) * s0 + (m.d / 2 * sz) * c0; const R = [t.x - hw, t.z - hd, t.x + hw, t.z + hd];
        // (a household's lamp behind who comes in, on the wall that gives way to the eye at the door, while the house has an empty hollow to keep it in: L-2699g)
        if (t.on === 'parede' && p.quadro && b.type !== 'taverna' && /^parede-luz\//.test(t.key)) { const n = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[p.side || 'S']; if (Math.sin(t.ry) * n[0] + Math.cos(t.ry) * n[1] < -0.5 && S.some(s => s.k === 'prateleira' && s.it.kind === 'nicho' && s.lv === t.lv && !pl.list.some(q => q.it === s.it.id))) out.push([4, `${what} atrás de quem entra, com um nicho vazio na casa`, b.id]); }
        // (and none burns a hand under the boards of a floor — L-2699h)
        if (t.lit && p.quadro && b.type !== 'taverna' && /luz/.test(t.key) && t.on === 'parede') { const l = p.levels.find(q => q.lv === t.lv), f = (pl.fontes || []).find(q => q.id === 'd:' + t.key), teto = l && f ? G.Dentro3D.KIT.ceilAt(p, l, f.x, f.z) : Infinity; if (teto - f.y < 0.24) out.push([4, `${what} com a chama a ${Math.round((teto - f.y) * 100)} cm do sobrado`, b.id]); }
        // nothing floating, nothing in the way, nothing in a piece
        if (t.on === 'tampo' || t.on === 'prateleira') {
          const it = p.items.find(q => q.id === t.it); if (!it) { out.push([3, `${what} sobre uma peça que a planta não tem`, b.id]); continue; }
          if (!(t.x > it.r[0] - 0.06 && t.x < it.r[2] + 0.06 && t.z > it.r[1] - 0.06 && t.z < it.r[3] + 0.06) && !naNobre(b, p, it, t)) out.push([3, `${what} fora do tampo da sua peça (${it.kind})`, b.id]);
          if (!S.some(s => s.it === it && Math.abs(s.y - t.y) < 0.02)) out.push([3, `${what} flutuando: a ${t.y} m, sem tampo nem prateleira de ${it.kind} a essa altura`, b.id]);
        } else if (t.on === 'ladeira') { // (on a board that falls to the front: over it, between its lip and its back — T-2249)
          const it = p.items.find(q => q.id === t.it), s = it && (S.ladeiras || []).find(q => q.it === it && t.key.startsWith(`${it.id}/ladeira${q.i}/`)); if (!s) out.push([3, `${what} numa ladeira que a peça não tem`, b.id]); else if (t.y < s.y - s.cai * s.d / 2 - 0.02 || t.y > s.y + s.cai * s.d / 2 + 0.02 || !(t.x > it.r[0] - 0.06 && t.x < it.r[2] + 0.06 && t.z > it.r[1] - 0.06 && t.z < it.r[3] + 0.06)) out.push([3, `${what} fora da sua ladeira`, b.id]);
        } else if (t.on === 'armeiro') { // (an arm on its rack, inside its rectangle: its foot on the floor or in the rack's own trough, a shield on its ledge; what is short hangs from a peg — D-1105b)
          const it = p.items.find(q => q.id === t.it), pe = it && l.y + (it.y || 0) + FLOOR_UP; if (!it || it.kind !== 'armeiro' || !(t.x > it.r[0] - 0.02 && t.x < it.r[2] + 0.02 && t.z > it.r[1] - 0.02 && t.z < it.r[3] + 0.02)) out.push([3, `${what} fora do armeiro`, b.id]); else if (t.k === 'cavilha') { if (t.y < pe + 1 || t.y > pe + it.h) out.push([3, `${what} fora da armação`, b.id]); }
          else if (!t.pino && Math.abs(t.y - pe) > 0.02 && !PN.some(q => q[0] === t.lv && (q[4] === 'lanca' || q[4] === 'escudo') && Math.hypot(q[1] - t.x, q[3] - t.z) < 0.02 && Math.abs(q[2] - t.y - (q[4] === 'escudo' ? m.h / 2 : 0)) < 0.02)) out.push([3, `${what} flutuando no armeiro`, b.id]);
          else if (!t.pino && !/^it:(lanca|escudo)/.test(t.k)) out.push([3, `${what} encostada a coisa nenhuma: o que é curto pende de uma cavilha`, b.id]);
        } else if (t.on === 'pilha') { // (a pile on another: right over it, resting on its top — D-1109)
          const q = pl.list.find(o => o.key === t.sobre), n = q && MD(q.k); if (!q || !n || q.lv !== t.lv || Math.hypot(q.x - t.x, q.z - t.z) > 0.08 || Math.abs(t.y - q.y - n.h * q.s[1]) > n.h * 0.22 + 0.01) out.push([3, `${what} sobre nada: ${q ? 'fora da pilha de baixo' : 'a de baixo não existe'}`, b.id]);
        } else if (t.on === 'festao') { // (a garland: over the heads, under the ceiling, in a room, through no piece but the column it is tied to)
          const m2 = p.rooms.find(r => (r.lv || 0) === t.lv && t.x > r.r[0] - 0.05 && t.x < r.r[2] + 0.05 && t.z > r.r[1] - 0.05 && t.z < r.r[3] + 0.05), alto = (p.shell && Number.isFinite(p.shell.eave) && !(p.abertos || []).length ? p.shell.eave : 1e9) - l.y; if (!m2) out.push([3, `${what} fora de toda sala`, b.id]); if (t.y - l.y < 1.95 || t.y - l.y > alto - 0.1) out.push([3, `${what} fora da altura (${(t.y - l.y).toFixed(2)} m do chão)`, b.id]);
          for (const it of p.items) if (it.lv === t.lv && it.kind !== 'coluna' && t.x > it.r[0] && t.x < it.r[2] && t.z > it.r[1] && t.z < it.r[3] && t.y - 0.12 < l.y + (it.y || 0) + it.h) { out.push([3, `${what} dentro de ${it.kind}`, b.id]); break; }
        } else if (t.on === 'mastro') { // (a people's banner: by its own mast, its rod at the cross-bar, that mast without a cloth of its own — L-2349m)
          const q = pl.list.find(o => o.k === 'mastro' && o.lv === t.lv && Math.hypot(o.x - t.x, o.z - t.z) < 0.06); if (!q || !q.semPano || q.de !== t.de) out.push([3, `${what} sem o seu mastro, ou por cima de outro pano`, b.id]); else if (Math.abs(t.y + 1.3 - q.y - 2.135) > 0.03) out.push([3, `${what} fora da travessa do mastro (${(t.y + 1.3 - q.y).toFixed(2)} m)`, b.id]);
        } else if (t.on === 'cama') { // (what lies on a cot: over it, on its top)
          const it = p.items.find(q => q.id === t.it); if (!it || !(t.x > it.r[0] - 0.06 && t.x < it.r[2] + 0.06 && t.z > it.r[1] - 0.06 && t.z < it.r[3] + 0.06)) out.push([3, `${what} fora da cama`, b.id]); else if (t.y < l.y + (it.y || 0) + 0.15 || t.y > l.y + (it.y || 0) + it.h + 0.12) out.push([3, `${what} longe do leito (${(t.y - l.y).toFixed(2)} m)`, b.id]);
        } else if (t.coberta) { // (over who sleeps, where the share-out of the places laid them — D-1556)
          const q = In.places(b).by.get(t.v); if (!q || q.lv !== t.lv || Math.hypot(t.x - q.x, t.z - q.z) > 0.03 || Math.abs(t.y - l.y - (q.y || 0)) > 0.03) out.push([3, `${what} longe de quem dorme`, b.id]);
        } else if (t.on === 'chao' && t.rolo) { // (the mats of the night, rolled: in the corner the plan keeps for them, whose floor is its own to prove — D-1553)
          const c = In.CASA.rolos(p).find(q => q.room === t.sala && q.lv === t.lv); if (Math.abs(t.y - (l.y + FLOOR_UP)) > 0.02) out.push([3, `${what} flutuando: a ${(t.y - l.y).toFixed(3)} m do chão`, b.id]);
          if (!c || t.x < c.r[0] - 0.02 || t.x > c.r[2] + 0.02 || t.z < c.r[1] - 0.02 || t.z > c.r[3] + 0.02) out.push([3, `${what} fora do canto dos rolos`, b.id]);
        } else if (t.on === 'chao') {
          if (Math.abs(t.y - (l.y + FLOOR_UP)) > 0.02) out.push([3, `${what} flutuando: a ${(t.y - l.y).toFixed(3)} m do chão`, b.id]);
          const C = In.CELL; const cell = In.cell(b, t.lv, t.x, t.z), roda = t.roda ? p.items.find(q => q.id === t.roda) : null; if (cell !== C.FLOOR && cell !== C.DOOR && !(roda && cell === C.SOLID)) out.push([3, `${what} sobre o que não é chão (${cell})`, b.id]);
          if (t.roda) { // (a bowl laid by the fire: against its stones — a round one's by its circle —, where one sits; in no other piece, over no stair: D-1552)
            const redondo = roda && /^(lareira-redonda|fogo-chao)$/.test(roda.kind), dx = roda ? t.x - roda.x : 9, dz = roda ? t.z - roda.z : 9; if (!roda || !roda.fire || Math.hypot(dx, dz) > Math.hypot(roda.w, roda.d) / 2 + 0.2) out.push([3, `${what} longe do fogo dela`, b.id]);
            else if (redondo ? Math.hypot(dx, dz) < roda.w / 2 + m.w / 2 * sx - 0.005 : ovR(R, roda.r, -0.015)) out.push([3, `${what} dentro do fogo`, b.id]);
            for (const it of p.items) if (it !== roda && it.lv === t.lv && !it.noite && !it.mole && (it.parts || [it.r]).some(q => ovR(R, q, -0.015))) { out.push([3, `${what} dentro de ${it.kind}`, b.id]); break; } if (p.stairs.some(st => (st.lv0 === t.lv || st.lv1 === t.lv) && ovR(R, st.r, -0.02))) out.push([3, `${what} sobre uma escada`, b.id]);
          } else if (t.solto) { if (cell !== C.FLOOR) out.push([3, `${what} caído onde não é chão aberto`, b.id]); } // (what fell lies where it fell: in the way too, until it is cleaned)
          else if (t.k !== 'tapete') {
            for (const it of p.items) if (it.lv === t.lv && (it.parts || [it.r]).some(q => ovR(R, q, -0.015))) { out.push([3, `${what} dentro de ${it.kind}`, b.id]); break; }
            if (keep(p, t.lv).some(q => ovR(R, q, -0.03))) out.push([3, `${what} no caminho (o corredor, uma porta, uma escada, onde se usa uma peça)`, b.id]);
          } else if (p.stairs.some(st => (st.lv0 === t.lv || st.lv1 === t.lv) && ovR(R, st.r, -0.02))) out.push([3, `${what} sobre uma escada`, b.id]);
        } else if (t.prego) { // (from a peg of the rail below: over the floor, under the sign, in no piece and over no stair)
          const it = p.items.find(q => q.id === t.it); if (!it || it.kind !== 'parede-oficio' || it.lv !== t.lv || t.x < it.r[0] - 0.2 || t.x > it.r[2] + 0.2 || t.z < it.r[1] - 0.2 || t.z > it.r[3] + 0.2) out.push([3, `${what} fora da régua`, b.id]);
          else if (t.y < l.y + 0.01 || t.y + m.h > l.y + (it.y || 0) + it.h * 0.7) out.push([3, `${what} abaixo do chão ou por cima do sinal (${(t.y - l.y).toFixed(2)} a ${(t.y + m.h - l.y).toFixed(2)} m)`, b.id]);
          if (faceDist(p, t.lv, t.x, t.z) < -0.01) out.push([3, `${what} dentro da parede`, b.id]); if (p.stairs.some(st => (st.lv0 === t.lv || st.lv1 === t.lv) && ovR(R, st.r, -0.06))) out.push([3, `${what} sobre uma escada`, b.id]);
          for (const q of p.items) if (q !== it && q.lv === t.lv && q.solid && ovR(R, q.r, -0.06) && t.y < l.y + (q.y || 0) + q.h - 0.02 && t.y + m.h > l.y + (q.y || 0) + 0.02) { out.push([3, `${what} dentro de ${q.kind}`, b.id]); break; }
        } else if (t.sinal) { // (the sign of a trade: from the pegs of its own rack — on the wall, or under the loft's beam —, at their height, in no other piece and over no stair: D-1550)
          const it = p.items.find(q => q.id === t.it), topo = t.y + m.h * sz; if (!it || it.kind !== 'parede-oficio' || it.lv !== t.lv || t.x < it.r[0] - 0.25 || t.x > it.r[2] + 0.25 || t.z < it.r[1] - 0.25 || t.z > it.r[3] + 0.25) out.push([3, `${what} fora da régua`, b.id]);
          else if (Math.abs(topo - (l.y + (it.y || 0) + it.h * 0.94)) > 0.15) out.push([3, `${what} longe dos ganchos (${(topo - l.y).toFixed(2)} m)`, b.id]);
          if (faceDist(p, t.lv, t.x, t.z) < -0.01) out.push([3, `${what} dentro da parede`, b.id]); if (p.stairs.some(st => (st.lv0 === t.lv || st.lv1 === t.lv) && ovR(R, st.r, -0.06))) out.push([3, `${what} sobre uma escada`, b.id]);
          for (const q of p.items) if (q !== it && q.lv === t.lv && q.solid && ovR(R, q.r, -0.05) && t.y < l.y + (q.y || 0) + q.h - 0.02 && topo > l.y + (q.y || 0) + 0.02) { out.push([3, `${what} dentro de ${q.kind}`, b.id]); break; }
        } else if (t.on === 'parede') {
          const d = faceDist(p, t.lv, t.x, t.z); if (d > m.d / 2 * sz + 0.1) out.push([3, `${what} longe da parede (${d.toFixed(2)} m)`, b.id]);
          if (d < -0.01) out.push([3, `${what} dentro da parede`, b.id]);
          // (and clear of the stairs along the wall and of a piece that stands as high as it, before it)
          if (p.stairs.some(st => (st.lv0 === t.lv || st.lv1 === t.lv) && ovR(R, st.r, -0.02))) out.push([3, `${what} sobre uma escada`, b.id]);
          for (const it of p.items) if (it.lv === t.lv && !it.fire && ovR(R, it.r, -0.02) && t.y < l.y + (it.y || 0) + it.h - 0.02) { out.push([3, `${what} dentro de ${it.kind}`, b.id]); break; }
        } else if (t.on === 'fora') {
          // (the board at the door: against the front wall, by its outer face; outside the walls; at the eyes of one in the street)
          const sh = p.shell, d = sh && sh.kind === 'round' ? Math.hypot(t.x - sh.cx, t.z - sh.cz) - sh.r : faceDist(p, t.lv, t.x, t.z); /* (a round house: from its ring, the one that is drawn) */ if (d > m.d / 2 * sz + 0.1 || d < -0.01) out.push([3, `${what} solto da parede da frente (${d.toFixed(2)} m)`, b.id]);
          const C = In.CELL; const cell = In.cell(b, t.lv, t.x, t.z); if (cell === C.FLOOR || cell === C.SOLID || cell === C.LOW) out.push([3, `${what} dentro da casa, não na porta`, b.id]);
          const rua = Math.max(l.y, 0); /* (from the threshold: a house of the north has its floor under the street) */ if (t.y - rua < 0.6 || t.y + m.h * t.s[1] - rua > 2.4) out.push([3, `${what} fora da altura dos olhos (${(t.y - rua).toFixed(2)} m)`, b.id]);
        } else if (t.on === 'teto' || t.on === 'canto') {
          let ceil = p.shell && Number.isFinite(p.shell.eave) ? p.shell.eave : Infinity; for (const q of p.levels) if (q.y > l.y + 0.5 && (q.areas || [q.area]).some(r => r && t.x > r[0] && t.x < r[2] && t.z > r[1] && t.z < r[3])) ceil = Math.min(ceil, q.y);
          const top = t.y + m.h * t.s[1]; if (Math.abs(top - ceil) > 0.12) out.push([3, `${what} pendurado a ${top.toFixed(2)} m sem teto ali (${ceil === Infinity ? 'nenhum' : ceil.toFixed(2)})`, b.id]);
          if (t.on === 'teto' && t.y - l.y < 1.9) out.push([3, `${what} pendurado na altura das cabeças (${(t.y - l.y).toFixed(2)} m)`, b.id]);
          if (t.on === 'teto') for (const it of p.items) if (it.lv === t.lv && ovR(R, it.r, -0.02) && t.y < l.y + (it.y || 0) + it.h + 0.05 && !it.fire) { out.push([3, `${what} dentro de ${it.kind}`, b.id]); break; }
        }
      }
      // nothing over another: on the walls (a peg and what hangs from it, a lamp's shelf and its lamp, go together) and on the floor
      const pair = t => t.key.replace(/(^|\/)(cavilha|pende)\//, '$1p/').replace(/^(parede-luz\/\d+).*$/, '$1'); // (a peg and what hangs from it, with the tag of the call that hung them: F7)
      const wall = pl.list.filter(t => t.on === 'parede'), floor = pl.list.filter(t => t.on === 'chao' && t.k !== 'tapete' && !t.solto);
      for (let i = 0; i < wall.length; i++) for (let j = i + 1; j < wall.length; j++) { const a = wall[i], c = wall[j]; if (pair(a) === pair(c)) continue; const ma = MD(a.k), mc = MD(c.k); if (!ma || !mc) continue;
        const dx = Math.hypot(a.x - c.x, a.z - c.z), ya = [a.y, a.y + ma.h * a.s[1]], yc = [c.y, c.y + mc.h * c.s[1]];
        if (dx < (ma.w * a.s[0] + mc.w * c.s[0]) / 2 - 0.02 && Math.min(ya[1], yc[1]) - Math.max(ya[0], yc[0]) > 0.02) out.push([4, `${tag}: ${a.k} e ${c.k} um sobre o outro na parede (${a.key}, ${c.key})`, b.id]); }
      for (let i = 0; i < floor.length; i++) for (let j = i + 1; j < floor.length; j++) { const a = floor[i], c = floor[j]; if (a.lv === c.lv && a.r && c.r && ovR(a.r, c.r, -0.02)) out.push([3, `${tag}: ${a.k} e ${c.k} um dentro do outro no chão`, b.id]); }
      // the lights given to the light of the inside (G.Luz3D) are the lamps lit among the things
      const lit = pl.list.filter(t => t.lit).length; if (pl.fontes.length !== lit) out.push([3, `${tag}: ${pl.fontes.length} luzes da decoração para ${lit} lamparina(s) acesa(s)`, b.id]);
    }
    return out;
  };
  QA.more.push(function (add) {
    const S = G.S; if (!S || !G.Dentro3D) return; const list = [];
    // (the insides the 3D has open; without it, the taverns and a few houses whose plans are made — the checker makes no plan)
    if (G.Build3D && G.Build3D.opened && G.Realm && G.Realm.on) for (const o of G.Build3D.opened()) { const b = S.buildings.get(o.id); if (b) list.push(b); }
    if (!list.length && G.Space && G.Space.planMade) { let h = 0; for (const b of S.buildings.values()) { if (list.length >= 14) break; if (!b.built || !G.Space.planMade(b)) continue; if (b.type === 'taverna') list.push(b); else if (h < 6 && G.BDEF[b.type] && G.BDEF[b.type].housing) { list.push(b); h++; } } }
    for (const [sev, msg, id] of QA.dentro(list)) add('dentro', sev, msg, id);
    // (a rule of a use that says a field no rule declared — refused by the within, counted: G.Atmos.withinErr, F7 D-1010)
    const E = G.Atmos && G.Atmos.withinErr; if (E) for (const k of Object.keys(E).sort()) add('dentro', 3, `a regra do uso ${k.split('.')[0]} diz o campo «${k.split('.').slice(1).join('.')}», que nenhuma regra declarou (${E[k]} vez(es); campos: …, G.Atmos.withinRule)`, 0);
  });
})();
  // ---- qa/taverna-vida-inv.js ----
// taverna-vida-inv: as regras do verificador para a vida da taverna e os lugares de dentro (os interiores 2.0, P7 — D-760 a D-766)
// — carregado depois do qa/qa.js (QA.more); o líder o junta (qa/junta-inv.js). Lê as pessoas, os prédios e o repartidor dos lugares
// (G.Interiors.placeOf, puro) — nenhuma pergunta muda o mundo:
//   · quem está à mesa da taverna (a tarefa 'tavern' sentada, fora do estrado e do balcão) está num lugar de sentar sobre a peça — o
//     banquinho, o banco, a cadeira —, nunca no ar nem de pé (S2);
//   · duas pessoas nunca no mesmo lugar de uma peça, e um lugar guardado (t.lugar, o banquinho de quem está lá) não é dado a
//     outro (S2);
//   · quem está dentro da taverna, pela porta: o mundo o guarda no ponto da porta (S3) — nunca a metros dela, L-1927;
//   · ninguém passando pela porta por mais que a caminhada mais longa (G.Vg.WALK_MAX: S3);
//   · o bebê dentro de um prédio onde está quem o carrega fica no colo dele, em todo prédio (S3, D-660);
//   · a caneca de um dia da taverna só nas mãos de quem está às mesas dele ou de quem serve nele (S3);
//   · o músico do dia está às mesas, no estrado (S3); a porta da taverna aberta enquanto o dia dela está (S4);
//   · o corpo do deus às mesas (D-767): a entrada dele num estado que a taverna conhece, o pedido com o que foi pedido, quem o
//     atende vivo e capaz, o que lhe serviram nas mãos enquanto a entrada diz «servido» (S2, S3);
//   · o que está nas mesas (D-800, D-801): cada coisa do livro sobre a mesa ('t:' do dia) num lugar da planta e de um tipo que a
//     taverna conhece; o pedido do corpo «na mesa» com a sua coisa lá; o lugar guardado só para um pedido que espera; as canecas e os
//     pratos deixados num lugar da planta; quem joga ossinhos está àquela mesa (S2, S3);
//   · a memória dos fregueses de sempre e o grão da cerveja da casa bem formados (S3, D-802, D-804);
//   · a taverna no mundo que acontece (a T1 da quarta onda, D-812 a D-825): ninguém às mesas de um dia que a guerra à porta ou o fogo
//     perto fecham, passado o segundo em que o mundo o fecha (S2); quem se esconde na taverna está nela (S2) e ela não foi arrombada
//     depois (S3); a tranca só com perigo à porta ou na calma logo depois (S3); a porta arrombada, a tranca e o abrigo bem formados
//     (S3); a festa bem formada — o motivo dos que a festa conhece, o dia, o «ate» um dia, os enfeites dos tipos de cada um, os bardos
//     da cidade —, aberta só com o dia da taverna e só onde o mundo deixa haver festa (S3); o concurso de bebida e a queda de braço com
//     quem está às mesas, à mesa da luta (S3); a conta do fiado bem formada e no teto (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const LIVE = { plan: 1, rsv: 1, on: 1, wait: 1 };
  // (a thing wrong for more than the day's look — the tables keep a second whoever left by another door, L-435 —: first seen when)
  const seenAt = new Map(); let seenS = null;
  const late = (k, s) => { if (seenS !== s) { seenAt.clear(); seenS = s; } if (seenAt.size > 400) seenAt.clear(); const e = seenAt.get(k); if (!e || s.clock < e[0] || s.clock - e[1] > 10) { seenAt.set(k, [s.clock, s.clock]); return false; } e[1] = s.clock; return s.clock - e[0] > 2.5; };
  const SEAT = { sentar: 1, comer: 1 };
  const rule = function (add, s) {
    const T = G.Taverna, In = G.Interiors; if (!T || !In || !In.placeOf || !In.places) return;
    const days = (s.acts || []).filter(o => o.def === 'taverna' && LIVE[o.st]);
    const dayOf = new Map(); for (const op of days) dayOf.set(op.at, op);
    const atBldg = new Map(); // (who is inside each tavern)
    for (const v of s.villagers.values()) {
      const nm = `${v.name} #${v.id}`; const t = v.task;
      // (the walks through a door: never longer than the longest)
      if (v.saiT > s.clock + G.Vg.WALK_MAX + 0.05 && v.inside) add('taverna', 3, `${nm}: saindo de #${v.inside} por mais ${Math.round(v.saiT - s.clock)} s (a caminhada mais longa é ${G.Vg.WALK_MAX} s)`);
      if (t && t.inW > s.clock + G.Vg.WALK_MAX + 0.05 && v.inside) add('taverna', 3, `${nm}: entrando em #${v.inside} por mais ${Math.round(t.inW - s.clock)} s`);
      // (the baby in the arms of who carries it, in every building — D-660)
      if (v.age < 2 && v.inside && !(v.sleeping && v.home === v.inside)) { const c = v.carrier && s.villagers.get(v.carrier); const b = s.buildings.get(v.inside);
        if (c && c.inside === v.inside && b && b.ip && In.ready && In.ready(b)) { const pl = In.placeOf(v); if (!pl || pl.with !== c.id) add('taverna', 3, `${nm}, bebê, em ${b.type}#${b.id} fora do colo de ${c.name} #${c.id} (${pl ? pl.use || pl.pose : 'sem lugar'}: D-660)`); } }
      const b = v.inside && s.buildings.get(v.inside); if (!b || b.type !== 'taverna') continue;
      let L = atBldg.get(b.id); if (!L) atBldg.set(b.id, L = []); L.push(v);
      // (in by the door: the world keeps one at it — the walk to the place is the interiors', L-1927)
      if (t && (t.type === 'tavern' || t.type === 'atender')) { const dr = G.Vg.door(b); if (Math.hypot(v.x - dr[0], v.y - dr[1]) > 0.5) add('taverna', 3, `${nm}: dentro da taverna #${b.id} a ${Math.round(Math.hypot(v.x - dr[0], v.y - dr[1]) * 4 * 10) / 10} m da porta — entrou sem passar por ela (L-1927)`); }
      // (at the table: seated on a seat — never in the air, nor standing — D-722, D-762)
      if (t && t.type === 'tavern' && t.st >= 2 && t.st < 6 && !G.Vg.entering(v) && !G.Vg.leaving(v) && In.ready && In.ready(b)) {
        const pl = In.placeOf(v); const sp = pl && pl.it && pl.it.spots ? pl.it.spots[pl.q] : null;
        if (!sp || !sp.on || !SEAT[sp.use]) add('taverna', 2, `${nm}: à mesa da taverna #${b.id} fora de um assento (${pl ? (pl.it ? pl.it.kind + ' ' : '') + (pl.use || pl.pose) : 'sem lugar'}: D-762)`);
      }
    }
    for (const [bid, L] of atBldg) {
      const b = s.buildings.get(bid); if (!b.ip || !(In.ready && In.ready(b))) continue;
      // (one place, one person: of a piece, never two; and a place held is its holder's)
      const P = In.places(b); const seen = new Map(), held = new Map();
      for (const v of L) { const h = v.task && Array.isArray(v.task.lugar) ? v.task.lugar[0] + '#' + v.task.lugar[1] : null; if (h) { if (held.has(h)) add('taverna', 2, `taverna #${bid}: o lugar ${h} tomado por #${held.get(h)} e por #${v.id}`); else held.set(h, v.id); } }
      for (const [vid, pl] of P.by) { if (!pl.it) continue; const k = pl.item + '#' + pl.q; if (seen.has(k)) add('taverna', 2, `taverna #${bid}: #${seen.get(k)} e #${vid} no mesmo lugar (${pl.it.kind}: D-085)`); else seen.set(k, vid);
        const h = held.get(k); const o = h && s.villagers.get(h); if (h && h !== vid && o && o.inside === bid && o.task && o.task.lugar && o.task.lugar[2]) add('taverna', 2, `taverna #${bid}: o lugar que #${h} tomou (${pl.it.kind}) dado a #${vid} (D-762)`); }
    }
    for (const op of days) {
      const b = s.buildings.get(op.at); if (!b || !b.built) continue; const d = op.data || {};
      // (the cups of the day: in the hands of who is at its tables or of who serves in it)
      for (const v of s.villagers.values()) { const c = v.carry; if (!c || c.op !== op.id || !(c.n > 1e-6)) continue; const t = v.task;
        // (taken from the round by another errand a moment ago — the war, the cave —: the day's next look puts the cup down; past it, wrong — L-1986)
        if (!(d.mesa && d.mesa[v.id]) && !(t && t.type === 'atender' && t.op === op.id) && late('c' + v.id + ':' + op.id, s)) add('taverna', 3, `${v.name} #${v.id}: com ${c.k} do dia da taverna #${op.at} nas mãos, sem estar às mesas nem servindo nela`); }
      // (the god's body at the tables — D-767)
      for (const id in d.mesa || {}) {
        const m = d.mesa[id]; if (!m || !m.corpo) continue; const v = s.villagers.get(+id); const nm = v ? `${v.name} #${v.id}` : `#${id}`;
        if (!v) { add('taverna', 2, `taverna #${op.at}: a entrada do corpo ${nm} sem a pessoa (D-767)`); continue; }
        if (!(T.CV && T.CV[m.cv])) add('taverna', 2, `taverna #${op.at}: o corpo ${nm} às mesas num estado que a taverna não conhece («${m.cv}»: D-767)`);
        if (m.cv === 'pedido' && !(m.pedido && m.pedido.k)) add('taverna', 2, `taverna #${op.at}: o pedido do corpo ${nm} sem o que foi pedido (D-767)`);
        if (m.srv > 0) { const k = s.villagers.get(m.srv); if (!k || !G.Act.able(k)) add('taverna', 3, `taverna #${op.at}: o pedido do corpo ${nm} com quem já não pode atender (#${m.srv}: D-767)`); }
        if (m.cv === 'servido' && !(v.carry && v.carry.op === op.id && v.carry.n > 1e-6)) add('taverna', 3, `taverna #${op.at}: o corpo ${nm} «servido» de mãos vazias (D-767)`);
      }
      // (what lies on the tables — D-800, D-801)
      const KIND = { pedido: 1, sobra: 1 }; const na = Array.isArray(d.na) ? d.na : [];
      for (const x of na) { if (!KIND[x.kind] || !(x.n > 1e-6) || !x.it) add('taverna', 2, `taverna #${op.at}: na mesa ${x.k} ${x.n} de um tipo «${x.kind}» ou sem lugar (D-800)`);
        else if (b.ip && In.ready && In.ready(b) && In.table && In.table(b) && !In.slots(b).some(q => q.item && q.item.id === x.it)) add('taverna', 3, `taverna #${op.at}: ${x.k} na mesa num lugar que a planta não tem (${x.it}#${x.q})`); }
      for (const id in d.mesa || {}) { const m = d.mesa[id]; if (!m || !m.corpo) continue;
        if (m.cv === 'mesa' && !na.some(x => x.id === m.na && x.kind === 'pedido')) add('taverna', 2, `taverna #${op.at}: o pedido do corpo #${id} «na mesa» sem nada na mesa (D-800)`);
        if (m.guarda && m.cv !== 'pedido' && m.cv !== 'mesa') add('taverna', 3, `taverna #${op.at}: o lugar guardado para o corpo #${id} sem pedido que espere («${m.cv}»: D-800)`); }
      for (const x of Array.isArray(d.sujo) ? d.sujo : []) if (typeof x.k !== 'string' || !x.it || !Number.isFinite(x.x) || !Number.isFinite(x.z) || !(x.resto >= 0 && x.resto <= 1)) add('taverna', 3, `taverna #${op.at}: deixado na mesa ${x.k} sem lugar ou sem a sua parte (D-801)`);
      for (const x of Array.isArray(d.chao) ? d.chao : []) if ((x.k !== 'cacos' && x.k !== 'poca') || !Number.isFinite(x.x) || !Number.isFinite(x.z)) add('taverna', 3, `taverna #${op.at}: no chão ${x.k} sem lugar (D-801)`);
      if (G.Taverna.luz) { const L = G.Taverna.luz(b); if (L && !(['vela', 'azeite', 'ocote', 'resina'].every(k => L[k] === undefined || (L[k] >= 0 && L[k] <= 1)) && L.lenha >= 0)) add('taverna', 3, `taverna #${op.at}: o fogo e a luz da noite fora da conta (${JSON.stringify(L)}: D-811)`); }
      if (d.jogo) for (const g of Object.keys(d.jogo)) for (const id of d.jogo[g].quem || []) { const m = d.mesa && d.mesa[id]; if (!m || String(m.g) !== g) add('taverna', 3, `taverna #${op.at}: #${id} no jogo de ossinhos da mesa ${g} sem estar a ela (D-806)`); }
      if (d.mus) { const m = d.mesa && d.mesa[d.mus]; const v = s.villagers.get(d.mus); if ((!m || m.st !== 6 || !v || !v.task || v.task.type !== 'tavern' || v.task.st !== 6) && late('m' + d.mus + ':' + op.id, s)) add('taverna', 3, `taverna #${op.at}: o músico #${d.mus} não está no estrado`); }
      if (T.aberta(b) && b.ip && In.doorState && In.plan(b) && In.plan(b).entrance) { const ds = In.doorState(b, In.plan(b).entrance.door); if (ds && ds.state !== 'aberta' && ds.state !== 'bloqueada' && ds.state !== 'arrombada') add('taverna', 4, `taverna #${op.at}: aberta, e a porta ${ds.state} (D-766)`); }
    }
  };
  // (the house's memory and its beer's grain — D-802, D-804)
  const house = function (add, s) {
    for (const b of s.buildings.values()) { if (b.type !== 'taverna') continue;
      if (b.freg !== undefined && !(Array.isArray(b.freg) && b.freg.length <= ((G.Taverna && G.Taverna.FREG) || 40) && b.freg.every(e => Array.isArray(e) && Number.isInteger(e[0]) && e[1] >= 1 && Number.isFinite(e[2]) && e[3] && typeof e[3] === 'object'))) add('taverna', 3, `taverna #${b.id}: a memória dos fregueses mal formada (D-804)`);
      if (b.malte !== undefined && !(b.malte && typeof b.malte === 'object' && Object.keys(b.malte).every(k => (k === '?' || (G.Origem && G.Origem.FOOD[k] && G.Origem.FOOD[k].cereal)) && b.malte[k] > 0))) add('taverna', 3, `taverna #${b.id}: o grão da cerveja da casa mal formado (D-802)`); }
  };
  // (the tavern in the world that happens — T1: the context, the hiding, the door, the feast, the games of a feast, the slate)
  const KINDS = { guirlanda: 1, petalas: 1, fita: 1, pano: 1, estandarte: 1, vela: 1 };
  const LOUD = { attack: 1, battle: 1, fight: 1, alarm: 1 }; // (the town under attack: the bar stays)
  const shutSince = new Map(); let shutS = null;
  const mundo = function (add, s) {
    const T = G.Taverna, TC = G.TavernaContexto, TF = G.TavernaFesta; if (!T || !TC || !TF) return;
    if (shutS !== s) { shutSince.clear(); shutS = s; }
    const live = new Set();
    for (const op of (s.acts || []).filter(o => o.def === 'taverna' && LIVE[o.st])) {
      const b = s.buildings.get(op.at); if (!b) continue; const d = op.data || {};
      // (a day the world round it shuts, still with people at it a moment after)
      if (TC.shut(b)) { live.add(op.id); if (!shutSince.has(op.id)) shutSince.set(op.id, s.clock); else if (s.clock - shutSince.get(op.id) > 2.5 && Object.keys(d.mesa || {}).length) add('taverna', 2, `taverna #${b.id}: ${TC.shut(b)}, e o dia aberto com gente às mesas (D-668)`); }
      const c = d.concurso; if (c) { if (!Array.isArray(c.quem) || c.quem.length < 2 || (c.vence && !c.quem.includes(c.vence))) add('taverna', 3, `taverna #${b.id}: o concurso de bebida mal formado (D-823)`); else if (!c.fim) for (const id of c.quem) if (!c.fora[id] && !(d.mesa || {})[id]) add('taverna', 3, `taverna #${b.id}: #${id} no concurso sem estar às mesas (D-823)`); }
      if (d.braco) for (const g of Object.keys(d.braco)) { const w = d.braco[g]; const ma = (d.mesa || {})[w.a], mb = (d.mesa || {})[w.b]; if (!w.fim && (!ma || !mb || String(ma.g) !== g || String(mb.g) !== g || (w.vence !== w.a && w.vence !== w.b))) add('taverna', 3, `taverna #${b.id}: a queda de braço da mesa ${g} com quem não está a ela (D-824)`); }
    }
    for (const k of [...shutSince.keys()]) if (!live.has(k)) shutSince.delete(k);
    for (const v of s.villagers.values()) { const t = v.task; if (!t || t.type !== 'hide' || t.sh !== 'taverna' || t.st !== 2) continue; const b = s.buildings.get(t.b);
      if (!b || v.inside !== b.id) add('taverna', 2, `${v.name} #${v.id}: escondid${v.g === 'f' ? 'a' : 'o'} na taverna #${t.b} sem estar nela (D-813)`);
      else if (b.porta && b.porta.k === 'arrombada' && b.porta.t < s.clock - 1 && b.porta.t >= (t.t0 || 0)) add('taverna', 3, `${v.name} #${v.id}: ainda escondid${v.g === 'f' ? 'a' : 'o'} na taverna #${b.id} arrombada (D-814)`); }
    for (const b of s.buildings.values()) { if (b.type !== 'taverna') continue;
      if (b.tranca !== undefined && !(b.tranca && Number.isFinite(b.tranca.t))) add('taverna', 3, `taverna #${b.id}: a tranca mal formada (D-812)`);
      else if (b.tranca && !TC.of(b).perigo && !LOUD[TC.of(b).guerra] && s.clock - Math.max(b.tranca.t, (b.abrigo && b.abrigo.calma) || 0) > TC.CALMA + 10) add('taverna', 3, `taverna #${b.id}: a porta trancada sem perigo à porta nem ataque à cidade (D-812)`);
      if (b.porta !== undefined && !(b.porta && b.porta.k === 'arrombada' && Number.isFinite(b.porta.d) && Number.isFinite(b.porta.t))) add('taverna', 3, `taverna #${b.id}: a porta arrombada mal formada (D-814)`);
      if (b.abrigo !== undefined && !(b.abrigo && (b.abrigo.k === 'abrigar' || b.abrigo.k === 'trancar'))) add('taverna', 3, `taverna #${b.id}: o abrigo mal formado (D-813)`);
      const f = b.festa;
      if (f !== undefined) {
        if (!(f && TF.MOTIVOS.includes(f.motivo) && typeof f.causa === 'string' && Number.isFinite(f.dia) && f.ate === f.dia && Array.isArray(f.enfeites) && f.enfeites.every(e => e && KINDS[e.k] && typeof e.de === 'string') && Array.isArray(f.bardos) && f.bardos.every(Number.isInteger) && (f.prato === null || (f.prato && Array.isArray(f.prato.de) && typeof f.prato.nome === 'string'))))
          add('taverna', 3, `taverna #${b.id}: a festa mal formada (D-818)`);
        else if (f.dia === s.day && f.fase >= 1 && f.fase < 9 && !T.dia(b)) add('taverna', 3, `taverna #${b.id}: a festa aberta sem o dia da taverna (D-819)`);
      }
      for (const e of Array.isArray(b.freg) ? b.freg : []) { const q = e[4]; if (!q) continue;
        if (!(Number.isFinite(q.deve) && q.deve > 0 && q.deve <= T.FIADO_MAX + T.PRICE.drink + 1e-6 && Number.isInteger(q.k) && Number.isFinite(q.d))) { add('taverna', 3, `taverna #${b.id}: a conta do fiado de #${e[0]} mal formada (D-825)`); continue; }
      }
    }
  };
  QA.more.push(rule, house, mundo); QA.tavernaVida = rule; QA.tavernaCasa = house; QA.tavernaMundo = mundo;
})();
  // ---- qa/embriaguez-inv.js ----
// embriaguez-inv: as regras do verificador para a bebedeira (a taverna, quarta onda — T2, D-830 a D-839) — carregado depois do qa/qa.js
// (QA.more); o líder o junta (qa/junta-inv.js). Lê as pessoas e o livro dos dias da taverna — nenhuma pergunta muda o mundo:
//   · o álcool de cada um é um número bom: o sangue de 0 ao teto (G.Ebrio.MAX), o estômago e o pico não negativos, a ressaca de 0 a 1
//     (S2); ninguém com menos de 14 anos com álcool no corpo (S2);
//   · quem está desmaiado está num estado de desmaio — a tarefa do desmaio, sendo arrastado, à mesa da taverna (a marca da casa), o
//     corpo do deus dormindo —, e quem tem a tarefa do desmaio está desmaiado (S2);
//   · o desmaiado da tarefa do desmaio está deitado (S3); quem é arrastado tem quem o arraste — a tarefa de arrastar com o id dele —,
//     a não ser saindo pela porta (S3);
//   · a marca do desmaio à mesa da taverna só de quem está desmaiado (S3).
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add, s) {
    const E = G.Ebrio; if (!E || !s || !s.villagers) return;
    let n1 = 0, n2 = 0, n3 = 0;
    const leaving = v => !!(G.Vg && G.Vg.leaving && G.Vg.leaving(v));
    for (const v of s.villagers.values()) {
      const e = v.ebrio;
      if ((e !== undefined && !(Number.isFinite(e) && e >= 0 && e <= E.MAX + 1e-6)) || (v.ebrioG !== undefined && !(Number.isFinite(v.ebrioG) && v.ebrioG >= 0)) || (v.ebrioP !== undefined && !(Number.isFinite(v.ebrioP) && v.ebrioP >= 0)) || (v.ressaca !== undefined && !(Number.isFinite(v.ressaca) && v.ressaca >= 0 && v.ressaca <= 1 + 1e-6))) { if (n1++ < 3) add('ebrio', 2, `${v.name}#${v.id} com o álcool fora da conta (sangue ${e}, estômago ${v.ebrioG}, ressaca ${v.ressaca})`, v.id); }
      if (v.age < 14 && (v.ebrio > 0 || v.ebrioG > 0) && n1++ < 3) add('ebrio', 2, `${v.name}#${v.id}, ${Math.floor(v.age)} anos, com álcool no corpo`, v.id);
      const t = v.task; const body = !!(s.avatar && s.avatar.id === v.id);
      if (v.ebrioD > 0) {
        let held = false;
        if (body) held = !!v.sleeping;
        else if (t && (t.type === 'desmaio' || t.type === 'arrastado')) held = true;
        else if (t && t.type === 'tavern' && t.st >= 1) held = true; // (the house's: act-taverna.js marks the table — below)
        if (!held && n2++ < 3) add('ebrio', 2, `${v.name}#${v.id} desmaiado de bebida ${t ? 'na tarefa ' + t.type : 'sem afazer'}`, v.id);
        if (t && t.type === 'desmaio' && !v.sleeping && t.age > 1 && !leaving(v) && n3++ < 3) add('ebrio', 3, `${v.name}#${v.id} desmaiado de pé`, v.id);
      } else if (t && t.type === 'desmaio' && t.age > 1 && n2++ < 3) add('ebrio', 2, `${v.name}#${v.id} na tarefa do desmaio sem estar desmaiado`, v.id);
      if (t && t.type === 'arrastado' && !v.inside && t.age > 1) { const a = s.villagers.get(t.id); if (!(a && a.task && a.task.type === 'arrastar' && a.task.id === v.id) && n3++ < 3) add('ebrio', 3, `${v.name}#${v.id} sendo arrastado por ninguém`, v.id); }
    }
    for (const op of s.acts || []) {
      if (op.def !== 'taverna' || !op.data || !op.data.mesa) continue;
      for (const id of Object.keys(op.data.mesa)) { const m = op.data.mesa[id]; if (!m.dz) continue; const v = s.villagers.get(+id); if (v && !(v.ebrioD > 0) && n3++ < 3) add('ebrio', 3, `${v.name}#${v.id} com a marca do desmaio à mesa sem estar desmaiado`, v.id); }
    }
  });
})();
  // ---- qa/taverna-cadeia-inv.js ----
// taverna-cadeia-inv: as regras do verificador para a cadeia da taverna (a quarta onda, T3 — D-840 a D-849) — carregado depois do
// qa/qa.js (QA.more), juntado a ele pelo qa/junta-inv.js. Lê o mundo e o livro-razão (G.Depot.ledger) — nenhuma pergunta muda nada:
//   · quem tem o ofício da casa (o cozinheiro, o cervejeiro) trabalha numa taverna de pé, ou em nenhuma; e uma casa tem no máximo um
//     de cada (S2);
//   · cada brassagem e cada panelada vivas estão numa taverna de pé, numa etapa que a receita tem, com os montes finitos e o que
//     separaram na tulha e na despensa ainda lá (S2);
//   · **nada vem do nada**: a tulha só guarda cereal de comida (o grão da cerveja: 20h) e as partes do grão de cada brassagem são de
//     cereal; a cerveja e o hidromel que uma brassagem fez na prateleira não passam do que ela gastou (um jarro por grão, dois potes
//     por mel); nada nasce na despensa nem na tulha — só chega pelas mãos; o prato da panela é a comida da despensa movida à
//     prateleira da mesma casa (S2);
//   · os registros da casa bem formados: a memória das noites (b.tvo), a bebida da casa na prateleira (b.adega: não mais do que ela
//     tem), os pratos da cozinha (b.prato) (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const EPS = 1e-4; const fin = Number.isFinite;
  const LIVE = { plan: 1, rsv: 1, on: 1, wait: 1 };
  const YIELD = { cerveja: 1, mel: 2 }; // (what a batch makes of each unit of its input, at most: act of the vat, js/taverna-oficios.js)
  let seenN = 0, seenS = null; const made = new Map(); // (the ledger's count at the last look; what each batch made since the world began)
  QA.more.push(function (add, s) {
    const TO = G.TavernaOficios, D = G.Depot, O = G.Origem; if (!TO || !D) return;
    const taverna = id => { const b = s.buildings.get(id); return b && b.type === 'taverna' && b.built ? b : null; };
    // ---- the house's people
    const posts = new Map();
    for (const v of s.villagers.values()) {
      if (v.role !== 'cozinheiro' && v.role !== 'cervejeiro') continue; const nm = `${v.name} #${v.id}`;
      if (v.job && !taverna(v.job)) add('tavcadeia', 2, `${nm} (${v.role}): trabalha no prédio #${v.job}, que não é uma taverna de pé`, v.id);
      if (v.job && !v.captive) { const k = v.job + ':' + v.role; if (posts.has(k)) add('tavcadeia', 2, `taverna #${v.job}: dois ${v.role === 'cozinheiro' ? 'cozinheiros' : 'cervejeiros'} (#${posts.get(k)} e #${v.id})`, v.id); else posts.set(k, v.id); }
    }
    // ---- the batches and the pots
    for (const op of s.acts || []) {
      if ((op.def !== 'brassagem' && op.def !== 'panelada') || !LIVE[op.st]) continue; const d = op.data || {}; const nm = `${op.def} #${op.id}`;
      const b = taverna(op.at); if (!b) { add('tavcadeia', 2, `${nm}: o lugar ${op.at} não é uma taverna de pé, e segue`); continue; }
      const R = op.def === 'brassagem' ? TO.BREW[d.k] : null; const st = op.def === 'brassagem' ? (R ? R.st : null) : TO.POT_ST;
      if (!st) { add('tavcadeia', 2, `${nm}: sem receita («${d.k}»)`); continue; }
      if (!fin(d.s) || d.s < 0 || d.s >= st.length) add('tavcadeia', 2, `${nm}: numa etapa que a receita não tem (${d.s})`);
      for (const k of ['got', 'molho', 'mosto', 'panela', 'feito', 'azedas', 'usado', 'lenha']) if (d[k] !== undefined && (!fin(d[k]) || d[k] < -EPS)) add('tavcadeia', 2, `${nm}: o monte ${k} = ${d[k]}`);
      const ref = (op.def === 'brassagem' ? 'e:' : 'k:') + b.id; const kk = op.def === 'brassagem' ? (R.in) : 'food';
      if (d.got > EPS && D.get(ref, kk) + EPS < d.got) add('tavcadeia', 2, `${nm}: separou ${d.got} de ${kk} em ${ref}, que só tem ${D.get(ref, kk)}`);
      if (op.def === 'panelada' && d.panela > d.got + EPS) add('tavcadeia', 2, `${nm}: ${d.panela} na panela de ${d.got} separados`);
      if (op.def === 'brassagem' && d.de && O) for (const t in d.de) if (!(O.FOOD[t] && O.FOOD[t].cereal)) add('tavcadeia', 2, `${nm}: a cerveja de «${t}», que não é cereal (20h)`);
    }
    // ---- the pantries: only on a tavern; the brewer's store keeps only the cereal of the food
    for (const b of s.buildings.values()) {
      for (const f of ['despensa', 'tulha']) { const L = b[f]; if (L === undefined) continue; if (b.type !== 'taverna' && L && Object.keys(L).some(k => L[k] > EPS)) add('tavcadeia', 2, `${b.type} #${b.id}: ${f} cheia num prédio que não é taverna`); if (L && typeof L === 'object') for (const k in L) if (!fin(L[k]) || L[k] < -EPS) add('tavcadeia', 2, `taverna #${b.id}: ${f}.${k} = ${L[k]}`); }
      if (b.type !== 'taverna' || !b.built) continue;
      if (O && D.get('e:' + b.id, 'food') > EPS) { const p = O.parts('e:' + b.id, 'food'); for (const t in p) if (p[t] > EPS && !(O.FOOD[t] && O.FOOD[t].cereal)) add('tavcadeia', t === '?' ? 3 : 2, `taverna #${b.id}: ${p[t].toFixed(2)} de «${t}» na tulha do cervejeiro, que só guarda cereal`); }
      const a = b.adega; if (a !== undefined) { if (!a || typeof a !== 'object') add('tavcadeia', 3, `taverna #${b.id}: a adega não é um registro`); else for (const k in a) { const e = a[k]; if (!e || !fin(e.n) || e.n < -EPS || !fin(e.q) || e.q < -EPS || e.q > 1 + EPS) add('tavcadeia', 3, `taverna #${b.id}: a ${k} da casa mal formada (${JSON.stringify(e)})`); else if (e.n > D.get('b:' + b.id, k) + 0.01) add('tavcadeia', 3, `taverna #${b.id}: ${e.n} de ${k} da casa, e a prateleira tem ${D.get('b:' + b.id, k)}`); } }
      const o = b.tvo; if (o !== undefined) { if (!o || typeof o !== 'object') add('tavcadeia', 3, `taverna #${b.id}: a memória das noites não é um registro`); else for (const k of ['n', 'ref', 'rb', 'sc', 'sb', 'dev']) if (!fin(o[k]) || o[k] < -EPS) { add('tavcadeia', 3, `taverna #${b.id}: a memória das noites com ${k} = ${o[k]}`); break; } }
      const P = b.prato; if (P !== undefined && P && typeof P === 'object') for (const t in P) if (!fin(P[t]) || P[t] < -EPS || !(O && O.FOOD[t])) { add('tavcadeia', 3, `taverna #${b.id}: o prato da cozinha de «${t}» = ${P[t]}`); break; }
    }
    // ---- the ledger since the last look: nothing born in the pantries; the beer and the mead of a batch no more than it used; the pot's
    // dishes only from the pantry to the shelf of the same house
    if (seenS !== s) { seenS = s; seenN = s.ledgerN || 0; made.clear(); }
    const L = D.ledger(); const from = seenN; seenN = s.ledgerN || 0;
    for (const e of L) {
      if (e[0] <= from) continue; const src = e[3], to = e[4], k = e[5], n = e[6], code = e[8];
      if (src === '@mundo' && typeof to === 'string' && (to[0] === 'k' || to[0] === 'e') && to[1] === ':') add('tavcadeia', 2, `${n} de ${k} nasceu na ${to[0] === 'k' ? 'despensa' : 'tulha'} da taverna #${to.slice(2)} (código «${code}»): só chega pelas mãos`);
      if (src === '@mundo' && code === 'fornada' && (k === 'cerveja' || k === 'mel')) {
        const op = G.Act.get(e[7]); if (!op || op.def !== 'brassagem') continue;
        const m = (made.get(op.id) || 0) + n; made.set(op.id, m);
        if (m > (op.data.usado || 0) * (YIELD[op.data.k] || 1) + 0.01) add('tavcadeia', 2, `brassagem #${op.id}: fez ${m.toFixed(2)} de ${k} e gastou ${op.data.usado} de ${op.data.k === 'mel' ? 'mel' : 'grão'} (nada vem do nada)`);
      }
      if (code === 'cozinha' && !(typeof src === 'string' && src[0] === 'k' && src[1] === ':' && to === 'b:' + src.slice(2))) add('tavcadeia', 2, `o prato da panela foi de ${src} para ${to}: só da despensa à prateleira da mesma casa`);
    }
  });
})();
  // ---- qa/jogo-dados-inv.js ----
// jogo-dados-inv: as regras do verificador para o jogo de dados da taverna (a quarta onda, T4 — D-850 a D-859) — carregado depois do
// qa/qa.js (QA.more); o líder o junta (qa/junta-inv.js). Lê as operações do jogo e o livro (só lê):
//   · o pote de uma partida viva é o que cada um pôs nele (pago), até o prêmio; uma partida acabada não guarda moeda (S1);
//   · quem joga ainda tem de 1 a 3 dados, quem está fora tem 0; com os copos na mesa, as faces de cada um são as dos seus dados, de 1 a
//     6, e são as do G.hash da partida, da rodada, de quem joga e do dado (D-669: o lance é do mundo) (S2);
//   · os palpites da rodada são números diferentes, dentro do que os dados da mesa podem dar, um por jogador (S2);
//   · o jogo de dados de uma partida existe de verdade onde ela diz — na prateleira da casa ou na mochila de quem joga (S2);
//   · ninguém está em duas partidas vivas; quem faz o gesto do jogo (o ato 'jogo-dados') joga numa partida viva (S3);
//   · o torneio da noite guarda só o prêmio, e o acabado nada (S2).
(function () {
  if (!window.QA || !QA.more) return;
  const LIVE = { plan: 1, rsv: 1, on: 1, wait: 1 };
  const rule = function (add, s) {
    const JD = G.JogoDados; if (!JD || !JD.R) return;
    const ops = (s.acts || []).filter(o => o.def === 'jogo-dados'); const seen = new Map();
    for (const op of ops) {
      const d = op.data || {}; const nm = `dados #${op.id} (taverna #${op.at})`;
      if (!LIVE[op.st]) { if ((d.pote || 0) > 1e-6) add('dados', 1, `${nm}: acabou com ${d.pote} no pote`); continue; }
      const paid = Object.values(d.pago || {}).reduce((a, x) => a + (x && x[1] || 0), 0);
      if (d.fase !== 'fim' && Math.abs((d.pote || 0) - paid) > 1e-6) add('dados', 1, `${nm}: o pote tem ${d.pote}, e puseram ${Math.round(paid * 100) / 100}`);
      if ((d.pote || 0) < -1e-6) add('dados', 1, `${nm}: pote negativo (${d.pote})`);
      for (const id of d.quem || []) {
        const n = d.n[id] | 0; if (d.fora[id] ? n !== 0 : !(n >= 1 && n <= 3)) add('dados', 2, `${nm}: #${id} com ${n} dados (${d.fora[id] ? 'fora: ' + d.fora[id] : 'jogando'})`);
        if (!d.fora[id] && d.fase !== 'convite' && d.r > 0) { const F = d.faces && d.faces[id];
          // (the cups up: the faces of the round still count the die just burnt)
          const n0 = n + ((d.fase === 'revela' || d.fase === 'fim') && d.res && (d.res.queimou || []).includes(id) ? 1 : 0);
          if (!Array.isArray(F) || F.length !== n0) add('dados', 2, `${nm}: #${id} com ${F ? F.length : 0} faces para ${n0} dados`);
          else F.forEach((f, i) => { const want = JD.R.face(d.seed, d.r, id, i); const turned = d.res && d.res.trap && !d.res.trap.pego && d.res.trap.id === id && d.res.trap.i === i && (d.fase === 'revela' || d.fase === 'fim');
            if (!(f >= 1 && f <= 6) || (f !== want && !turned)) add('dados', 2, `${nm}: o dado ${i} de #${id} mostra ${f}, o mundo jogou ${want}`); }); }
        if (!d.fora[id] && d.fase !== 'fim') { if (seen.has(id)) add('dados', 3, `#${id} em duas partidas (#${seen.get(id)} e #${op.id})`); seen.set(id, op.id); }
      }
      const said = (d.pal || []).map(p => p[1]); if (new Set(said).size !== said.length) add('dados', 2, `${nm}: um palpite repetido (${said.join(', ')})`);
      if ((d.pal || []).some(p => (d.pal || []).filter(q => q[0] === p[0]).length > 1)) add('dados', 2, `${nm}: alguém disse dois palpites na rodada`);
      if (d.set && d.set.ref) { const has = G.Depot.get(d.set.ref, d.set.k); if (!(has >= 1 - 1e-6)) add('dados', 2, `${nm}: joga com ${d.set.k} de ${d.set.ref}, que não tem nenhum`); }
    }
    // (the act is the tavern's, set in the people's step before the games' own: one step behind the game is no fault — a die burnt, the
    // game just ended)
    const near = v => ops.some(op => (op.data.quem || []).includes(v.id) && (LIVE[op.st] || (op.end && s.clock - op.end.t < 1.5)));
    for (const v of s.villagers.values()) if (v.act === 'jogo-dados' && !near(v)) add('dados', 3, `${v.name} #${v.id}: o gesto do jogo de dados sem partida viva`);
    for (const op of (s.acts || []).filter(o => o.def === 'torneio-dados')) { const d = op.data || {};
      if (!LIVE[op.st] && (d.pote || 0) > 1e-6) add('dados', 2, `torneio #${op.id}: acabou com ${d.pote} no pote`);
      if ((d.pote || 0) < -1e-6) add('dados', 2, `torneio #${op.id}: pote negativo`); }
  };
  QA.more.push(rule); QA.jogoDados = rule;
})();
  // ---- qa/jogos-casa-inv.js ----
// jogos-casa-inv: as regras do verificador para os jogos da casa (a quarta onda da taverna, frente J — D-930 a D-939) — carregado depois
// do qa/qa.js (QA.more); o líder o junta (qa/junta-inv.js). Lê o registro dos jogos na mesa (S.jogosMesa), as partidas e o livro (só lê):
//   · cada jogo na mesa é uma coisa de verdade de um dos dois tipos (dados, baralho), uma só, e o lugar 'n:' do livro tem o que ele diz (S2);
//   · um jogo numa mesa tem a sua partida viva — o jogo de dados, a partida das Tabuletas — (S2); o que ficou solto numa mesa é da casa (S3);
//   · cada partida viva tem o seu jogo na mesa: o jogo de dados o seu, a partida das Tabuletas os dois baralhos, um de cada lado (S2);
//   · os jogos da casa — na prateleira e nas mesas — são do material que o povo dela teve: os dados de osso de quem teve osso, o baralho de
//     papiro do povo do junco, o de cera de quem teve a cera, o de barro de quem teve a cerâmica (S3: a cidade tomada guarda os de antes);
//   · o livro do empréstimo («jogo-mesa», «jogo-volta») só leva dados e baralhos (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const LIVE = { plan: 1, rsv: 1, on: 1, wait: 1 };
  const KIND = { dados: 1, baralho: 1 };
  const kindOf = k => { const d = G.Itens && k ? G.Itens.def(k) : null; return d && d.coisa ? d.kind : null; };
  let seenN = 0, seenS = null;
  const rule = function (add, s) {
    const JC = G.JogosCasa; if (!JC) return; const reg = s.jogosMesa; const recs = reg && reg.n ? Object.keys(reg.n).map(k => reg.n[k]) : [];
    const acts = s.acts || []; const byId = new Map(acts.map(o => [o.id, o])); const cj = (s.cartas && s.cartas.j) || {};
    // (each record: one real thing of the two kinds, the ledger's place holding it)
    for (const r of recs) {
      const nm = `jogo na mesa #${r.id} (${r.k}, taverna #${r.b})`;
      if (!KIND[kindOf(r.k)]) { add('jogos', 2, `${nm}: não é um jogo de dados nem um baralho`); continue; }
      if (!(r.n > 1e-6 && r.n <= 1 + 1e-6)) add('jogos', 2, `${nm}: ${r.n} na mesa (um jogo é uma coisa só)`);
      if (Math.abs(G.Depot.get('n:' + r.id, r.k) - r.n) > 1e-6) add('jogos', 2, `${nm}: o livro diz ${G.Depot.get('n:' + r.id, r.k)}, o registro ${r.n}`);
      if (!r.jogo) { if (r.dono || !/^b:/.test(r.ref)) add('jogos', 3, `${nm}: solto numa mesa sem ser da casa (${r.ref}, dono #${r.dono})`); continue; }
      // (its game alive — one moment after the end is no fault: the return is in the same step as the end, the round of the second catches the rest)
      if (r.tipo === 'dados') { const op = byId.get(r.jogo); const late = op && !LIVE[op.st] && op.end && s.clock - op.end.t > 1.5;
        if (!op || op.def !== 'jogo-dados' || late) add('jogos', 2, `${nm}: na mesa do jogo de dados #${r.jogo}, que ${op ? 'acabou' : 'não existe'}`); }
      else { const j = cj[r.jogo]; const late = j && j.fase !== 'jogo' && s.clock - (j.fimT || 0) > 1.5;
        if (!j || late) add('jogos', 2, `${nm}: na mesa da partida de Tabuletas #${r.jogo}, que ${j ? 'acabou' : 'não existe'}`); }
    }
    // (each live game has its own on the table)
    for (const op of acts) { if (op.def !== 'jogo-dados' || !LIVE[op.st]) continue; const d = op.data || {}; if (!d.set || !d.set.n) continue; // (a game of a save from before: its set on the shelf)
      const r = reg && reg.n[d.set.n]; if (!r || r.jogo !== op.id || r.k !== d.set.k || !(r.n > 1 - 1e-6)) add('jogos', 2, `jogo de dados #${op.id}: o jogo da mesa (#${d.set.n}, ${d.set.k}) não está nela`); }
    for (const k of Object.keys(cj)) { const j = cj[k]; if (!j || j.fase !== 'jogo' || !Array.isArray(j.ns)) continue;
      j.ns.forEach((n, i) => { const r = reg && reg.n[n]; if (!r || r.jogo !== j.id || r.k !== (j.bar || [])[i] || !(r.n > 1 - 1e-6)) add('jogos', 2, `Tabuletas #${j.id}: o baralho do lado ${i} (#${n}) não está na mesa`); }); }
    // (the house's sets of the material its people had — a detail, S3: a town taken by another people keeps the sets its old people made)
    const O = G.Origem; if (O && O.matOK) for (const b of s.buildings.values()) { if (b.type !== 'taverna' || !b.built) continue; const fid = G.Village.facOfSet(b.set); if (!fid) continue;
      for (const t of ['dados', 'baralho']) { const c = JC.casa(b, t); for (const k of Object.keys(c.por)) { const m = G.Itens.def(k).mat; if (!O.matOK(fid, m)) add('jogos', 3, `taverna #${b.id}: ${k} da casa, e o povo dela não tem ${m}`); } } }
    // (the ledger of the lending: only dice and decks)
    if (seenS !== s) { seenS = s; seenN = s.ledgerN || 0; }
    const L = G.Depot.ledger(); const from = seenN; seenN = s.ledgerN || 0;
    for (const e of L) { if (e[0] <= from) continue; if ((e[8] === 'jogo-mesa' || e[8] === 'jogo-volta') && !KIND[kindOf(e[5])]) add('jogos', 3, `o livro do empréstimo levou ${e[5]} (${e[3]} → ${e[4]})`); }
  };
  QA.more.push(rule); QA.jogosCasa = rule;
  if (QA.canonMore) QA.canonMore.push(['jogos-casa', () => { const r = G.S && G.S.jogosMesa; if (!r) return null; return Object.keys(r.n).sort((a, c) => a - c).map(k => { const q = r.n[k]; return [q.id, q.jogo, q.b, q.k, q.n, q.ref, q.dono, q.lado]; }); }]);
})();
  // ---- qa/noite-inv.js ----
// noite-inv: as regras do verificador para a noite que dura para quem a vive (a onda 4, N — D-960 a D-964) — carregado depois do
// qa/qa.js (QA.more); o líder o junta (qa/junta-inv.js). Lê as tavernas, as partidas e as mesas (só lê). O sistema «noite»:
//   · o dia de uma taverna passado da hora dela fica aberto só pela última partida do corpo (d.ultima), e só até a paciência do
//     taverneiro (T.ULTIMA): nunca uma casa aberta noite adentro sem causa (S2; o olhar do dia da taverna é de segundo em segundo do
//     mundo — a regra dá esse segundo);
//   · numa partida das Tabuletas do corpo acabada por abandono, o pote é de quem ficou — o fim tem o lado que venceu (S2);
//   · nenhuma partida do corpo começa depois do chamado do fechamento da taverna dela (S2);
//   · as marcas da noite à mesa (o copo, a conversa, a espera que a noite não contou) são números do relógio: finitas, e a espera nunca
//     negativa (S2).
(function () {
  if (!window.QA || !QA.more) return;
  const LIVE = { plan: 1, rsv: 1, on: 1, wait: 1 };
  const GRACE = 0.006; // (of the day: a second of the world at the plain pace — the day's look is once a second)
  const num = x => typeof x === 'number' && Number.isFinite(x);
  const rule = function (add, s) {
    const T = G.Taverna; if (!T || !T.horas) return;
    const days = new Map();
    for (const op of s.acts || []) {
      if (op.def !== 'taverna' || !LIVE[op.st]) continue; const d = op.data || {}; const b = s.buildings.get(op.at); if (!b) continue;
      days.set(op.at, d); const h = T.horas(b); const nm = `a taverna #${b.id}`;
      // ---- past its hour only for the body's last game, and only to the keeper's patience
      if (op.st === 'on' && d.day === s.day && s.time >= h.fecha + GRACE) {
        if (!d.ultima) add('noite', 2, `${nm} aberta às ${s.time.toFixed(3)}, passada a hora dela (${h.fecha}), sem a última partida do corpo`, op.id);
        else if (s.time >= d.ultima.ate + GRACE) add('noite', 2, `${nm} aberta às ${s.time.toFixed(3)}, passada a paciência do taverneiro com a última partida (${d.ultima.ate})`, op.id);
      }
      // ---- the stamps of the night at the tables
      for (const id of Object.keys(d.mesa || {})) { const m = d.mesa[id]; if (!m || m.corpo || m.body) continue;
        for (const k of ['cup', 'nx', 'ws']) if (m[k] !== undefined && !num(m[k])) add('noite', 2, `${nm}: a marca «${k}» de #${id} à mesa não é um número (${m[k]})`, +id);
        if (num(m.ws) && m.ws < -1e-9) add('noite', 2, `${nm}: a espera que a noite não contou de #${id} é negativa (${m.ws})`, +id); }
    }
    // ---- the tablets of the body's: the abandonment pays who stayed; none begun after the closing call
    const c = s.cartas; if (!c || !c.j) return;
    for (const k of Object.keys(c.j)) { const j = c.j[k]; if (!j || !(j.corpo >= 0) || !j.s) continue; const nm = `a partida ${j.id} do corpo (taverna #${j.b})`;
      if (j.s.fim && j.s.fim.por === 'abandono' && !(j.s.fim.w === 0 || j.s.fim.w === 1)) add('noite', 2, `${nm} acabou por abandono sem o lado que ficou — o pote é de quem fica (D-964)`, j.id);
      const d = days.get(j.b); if (d && j.fase === 'jogo' && num(d.fecha) && num(j.t0) && j.t0 > d.fecha && d.day === s.day) add('noite', 2, `${nm} começou às ${j.t0}, depois do chamado do fechamento (${d.fecha})`, j.id); }
  };
  QA.more.push(rule); QA.noite = rule;
})();
  // ---- qa/kit-inv.js ----
// kit-inv: as regras do verificador para o motor da planta dos interiores 3 (a frente K: F1, F6, F13 — D-990 a D-993) —
// carregado depois do qa/qa.js (QA.more), como o praca-inv.js; o líder o junta (qa/junta-inv.js). Lê os registros, a tabela das
// versões e as plantas já feitas (nunca faz uma planta: o que o cache do jogo tem) — nenhuma pergunta muda o mundo:
//   · o degrau de riqueza de um registro (rec.q) é 0, 1 ou 2, só num tipo cujo uso tem a sua regra (In.wealthRule), e é o que o
//     último fato 'riqueza' dele diz — só o interiors.js o escreve, com o fato (S2; sem regra, S3: F6, regra 273);
//   · a versão de cada tipo (In.VERSION_T) é de um tipo do jogo, um inteiro de 1 para cima (S3: F13);
//   · numa planta feita, cada grupo de um posto (plan.groups) tem as suas peças na planta e cada assento dele sobre a peça — ninguém
//     sentado no ar (S2: F1, regra 271); cada zona de um posto (plan.zones) dentro do lote e com o seu papel (S3);
//   · um estrado (plan.estrados, D-1220): cada degrau não mais alto do que o corpo sobe andando (In.BODY.step), e a peça posta sobre ele
//     com o pé na altura dele, nunca no ar nem dentro da pedra (S2); um salão aberto (plan.abertos, D-1221) é um cômodo da planta (S2)
(function () {
  if (!window.QA || !QA.more) return;
  let turn = 0;
  const rule = function (add, s) {
    const In = G.Interiors; if (!In || !In.TYPES) return;
    const blds = [...s.buildings.values()].filter(b => b.ip && In.TYPES[b.ip.t]);
    // ---- the wealth of now (F6)
    if (In.wealthDays) for (const b of blds) {
      const r = b.ip; if (r.q === undefined) continue; const nm = `${b.type}#${b.id}`;
      if (!(Number.isInteger(r.q) && r.q >= 0 && r.q <= 2)) { add('kit', 2, `${nm}: o degrau de riqueza ${r.q} (0 a 2: F6, D-992)`); continue; }
      if (!In.wealthDays(b)) add('kit', 3, `${nm}: o degrau de riqueza ${r.q} num tipo (${r.t}) sem a regra dela (In.wealthRule: F6, D-992)`);
      let last = null; for (const f of r.h || []) if (Array.isArray(f) && f[1] === 'riqueza') last = f;
      if (last && String(r.q) !== String(last[2])) add('kit', 2, `${nm}: o degrau de riqueza ${r.q}, e o último fato dele diz ${last[2]} (dia ${last[0]}) — só o interiors.js o escreve, com o fato (regra 273)`);
    }
    // ---- each type's grammar (F13)
    if (In.VERSION_T) for (const [t, n] of Object.entries(In.VERSION_T)) if (!In.TYPES[t] || !(Number.isInteger(n) && n >= 1)) add('kit', 3, `a versão do tipo ${t}: ${n} (um tipo do jogo, um inteiro de 1 para cima: F13, D-990)`);
    // ---- the posts' groups and zones of the plans made (F1, D-993): a few each round, of the plans the game has made
    const made = blds.filter(b => In.ready && In.ready(b)); if (!made.length) return;
    for (let k = 0; k < Math.min(6, made.length); k++) {
      const b = made[(turn++ * 7919) % made.length]; const p = In.plan(b); if (!p || !p.ok) continue; const nm = `${b.type}#${b.id}`;
      const byId = new Map(p.items.map(it => [it.id, it]));
      for (const g of p.groups || []) {
        if (!g.papel) add('kit', 3, `${nm}: o grupo ${g.id} da planta sem o papel de quem senta ali (F1)`);
        for (const id of g.items || []) { const it = byId.get(id); if (!it) { add('kit', 2, `${nm}: o grupo ${g.id} (${g.papel}) com a peça ${id}, que a planta não tem`); continue; }
          const sit = it.spots.filter(sp => sp.use === 'sentar'); if (sit.some(sp => !sp.on)) add('kit', 2, `${nm}: no grupo ${g.id} (${g.papel}), ${it.kind} com um lugar de sentar fora da peça — sentado no ar (regra 271)`); }
      }
      // ---- the dais and the open hall (the vitrine, D-1220, D-1221)
      if (p.estrados) { const ys = [0, ...new Set(p.estrados.map(q => q.y))].sort((a, c) => a - c); for (let i = 1; i < ys.length; i++) if (ys[i] - ys[i - 1] > In.BODY.step + 0.011) add('kit', 2, `${nm}: um degrau do estrado de ${(ys[i] - ys[i - 1]).toFixed(2)} m, que o corpo não sobe andando (D-1220)`); }
      for (const it of p.items) if (it.sobre) { const y = In.hAt(p, it.lv, it.x, it.z); if (Math.abs(y - it.y) > 0.011) add('kit', 2, `${nm}: ${it.kind} sobre o estrado com o pé a ${it.y} m, e o chão ali a ${y.toFixed(2)} m (D-1220)`); }
      for (const q of p.abertos || []) if (!p.rooms[q.room]) add('kit', 2, `${nm}: um salão aberto até o telhado (${q.room}) que a planta não tem (D-1221)`);
      const L = p.lot ? p.lot.w : 0;
      for (const z of p.zones || []) {
        if (!z.papel) add('kit', 3, `${nm}: a zona ${z.id} da planta sem o papel de quem trabalha ali (F1)`);
        if (!(z.r[0] >= -1e-6 && z.r[1] >= -1e-6 && z.r[2] <= L + 1e-6 && z.r[3] <= L + 1e-6)) add('kit', 3, `${nm}: a zona ${z.id} (${z.papel}) fora do lote (${z.r.join(', ')})`);
      }
    }
  };
  QA.more.push(rule); QA.kit = rule;
})();
  // ---- qa/palacio-inv.js ----
// palacio-inv: as regras do verificador para as salas da corte nos três palácios (a onda A, a frente A1: D-1080 a D-1084) — carregado
// depois do qa/qa.js (QA.more), como o kit-inv.js; o líder o junta (qa/junta-inv.js). Lê só as plantas já feitas (nunca faz uma):
//   · as salas de uma corte estão na planta — o gabinete, o tesouro, a cozinha, a guarda, o serviço, os aposentos e onde se janta: o salão
//     do banquete, ou, no nórdico, a festa do salão (plan.festa) (S2);
//   · o tesouro tem uma porta só, e ela tem a sua chave (door.chave, D-1083) (S2);
//   · a guarda tem o seu posto (o papel «guarda») no portão, no salão, na porta do conselho, na do tesouro e ao pé da escada da família (S2);
//   · o andar que se estende sobre o gabinete e o tesouro cruza uma janela alta só onde sobra ao menos 60 cm dela em cima e embaixo —
//     a mesma janela serve às duas salas — (S2: D-1082);
//   · na festa do nórdico nenhuma peça fica sobre um caminho nem dentro de outra, cada conviva tem a sua mesa, e nenhum fogo arde a menos
//     de 90 cm de quem come (S2: D-1084);
//   · nenhuma escada nasce numa sala de Estado; o hóspede chega à sua cama sem passar pela cozinha, pela guarda nem pelo dormitório do
//     pessoal; quem governa vai da cama à mesa de trabalho sem pisar no pátio — menos nas duas casas grandes do nórdico, todas no chão em
//     volta do pátio: dali a cama dá para o conselho ou para o vestíbulo — (S2: D-1085);
//   · nenhuma folha de porta bate numa peça nem em quem está de pé no seu lugar, e nada sólido fica diante de uma porta, na largura dela e
//     em noventa centímetros de passagem (S3: L-2325);
//   · da porta de uma sala de Estado vê-se a sua peça nobre, nunca um catre, um armário, a lenha, um braseiro nem uma escada; e da porta do
//     gabinete vê-se a mesa de quem governa (S3: D-1085);
//   · a audiência tem quem a dê, no seu estrado, com o escriba das petições; o banquete egípcio não tem braseiro; a cama de quem governa tem
//     passagem dos dois lados (S3: D-1086)
(function () {
  if (!window.QA || !QA.more) return;
  let turn = 0; const TIPOS = new Set(['palacio', 'grande_palacio', 'palacio_colossal']);
  const cruza = (a, b, e) => a[0] < b[2] - e && a[2] > b[0] + e && a[1] < b[3] - e && a[3] > b[1] + e;
  const planta = QA.palacioPlanta = function (p, c) {
    const out = [], fns = new Set(p.rooms.map(m => m.fn)), sala = fn => p.rooms.filter(m => m.fn === fn);
    for (const fn of ['trono', 'conselho', 'gabinete', 'tesouro', 'cozinha', 'guarda', 'servico', 'aposento']) if (!fns.has(fn)) out.push(`sem a sala ${fn} (D-1086)`);
    if (c === 'nordico' ? !p.festa : !fns.has('banquete')) out.push('sem onde a corte janta: nem banquete, nem a festa do salão (D-1080, D-1084)');
    for (const m of sala('tesouro')) { const d = p.doors.filter(q => q.rooms.includes(m.id)); if (d.length !== 1 || !d[0].chave || d[0].kind === 'vao') out.push(`o tesouro com ${d.length} portas${d.length === 1 ? ', sem a chave' : ''} (D-1083)`); }
    // (each guarded door with a guard's post on its floor within five metres of it)
    const postos = (p.marks || []).filter(k => k.papel === 'guarda').flatMap(k => k.pts.map(q => [k.lv, q.x, q.z]));
    const meio = d => { const w = p.walls[d.wall], L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; return [w.lv, w.a[0] + (w.b[0] - w.a[0]) * d.at / L, w.a[1] + (w.b[1] - w.a[1]) * d.at / L]; };
    const guardada = (nome, l) => { if (l.length && !l.some(q => postos.some(k => k[0] === q[0] && Math.hypot(k[1] - q[1], k[2] - q[2]) < 5.2))) out.push(`${nome} sem o posto da guarda (D-1083)`); };
    const entre = (a, b) => p.doors.filter(d => d.rooms.some(r => a.has(r)) && d.rooms.some(r => b.has(r))).map(meio), ids = fn => new Set(sala(fn).map(m => m.id));
    guardada('o portão', p.doors.filter(d => d.outer && sala('patio').some(m => d.rooms.includes(m.id))).map(meio)); guardada('a porta do conselho', entre(ids('conselho'), ids('trono'))); guardada('o tesouro', p.doors.filter(d => d.rooms.some(r => ids('tesouro').has(r))).map(meio));
    if (!(p.marks || []).some(k => k.papel === 'guarda' && ids('trono').has(k.room))) out.push('o salão do trono sem a guarda (D-1083)');
    if (!(p.marks || []).some(k => k.papel === 'guarda' && ids('guarda').has(k.room))) out.push('a sala da guarda sem o seu posto (D-1083)');
    // (the slab of the upper storey's further floor against the windows of the storey under it)
    for (const l of p.levels) for (const a of l.areas || []) for (const h of p.holes) {
      const w = p.walls[h.wall], b = w && p.levels.find(q => q.lv === w.lv); if (!w || !w.outer || h.kind !== 'janela' || w.lv >= l.lv || !b) continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, x = w.a[0] + (w.b[0] - w.a[0]) * h.at / L, z = w.a[1] + (w.b[1] - w.a[1]) * h.at / L;
      if (x < a[0] - 0.5 || x > a[2] + 0.5 || z < a[1] - 0.5 || z > a[3] + 0.5) continue; const y0 = b.y + (h.sill || 0), y1 = y0 + h.h, s0 = l.y - 0.3, s1 = l.y; if (y1 <= s0 || y0 >= s1) continue;
      if (s0 - y0 < 0.6 - 1e-6 || y1 - s1 < 0.6 - 1e-6) out.push(`o andar ${l.lv} corta uma janela a ${(s0 - y0).toFixed(2)} m do pé e ${(y1 - s1).toFixed(2)} do alto dela (D-1082)`); }
    // (the ways between the rooms, by their doors and flights: from a room to another without a kind of room)
    const na = (lv, q) => (p.rooms.find(m => m.lv === lv && q[0] > m.r[0] - 0.4 && q[0] < m.r[2] + 0.4 && q[1] > m.r[1] - 0.4 && q[1] < m.r[3] + 0.4) || { id: -9 }).id, elos = p.doors.map(d => d.rooms).concat(p.stairs.filter(e => e.lv0 >= 0).map(e => [na(e.lv0, e.a), na(e.lv1, e.b)]));
    const fnDe = r => (p.rooms[r] || {}).fn, vai = (de, ate, sem) => { const f = [...de], v = new Set(f); for (let k = 0; k < f.length; k++) { if (ate.has(f[k])) return true; for (const e of elos) if (e.includes(f[k])) for (const r of e) if (r >= 0 && !v.has(r) && (ate.has(r) || !sem.includes(fnDe(r)))) { v.add(r); f.push(r); } } return false; };
    const doPapel = (fn, k) => new Set(p.items.filter(i => i.papel === k && fnDe(i.room) === fn).map(i => i.room));
    for (const m of sala('hospedes')) if (!vai(ids('patio'), new Set([m.id]), ['cozinha', 'servico', 'guarda'])) out.push('o hóspede só chega à sua cama pela casa do serviço (D-1085)');
    { const cama = doPapel('aposento', 'governante'), mesa = doPapel('gabinete', 'governante'); if (cama.size && mesa.size && !(c === 'nordico' && sala('audiencia').length) && !vai(cama, mesa, ['patio'])) out.push('quem governa só chega ao gabinete pelo pátio (D-1085)'); }
    const ESTADO = new Set(['trono', 'conselho', 'audiencia', 'banquete', 'gabinete', 'tesouro', 'aposento', 'jantar']);
    for (const e of p.stairs) { const x = (e.r[0] + e.r[2]) / 2, z = (e.r[1] + e.r[3]) / 2, m = p.rooms.find(q => q.lv === e.lv0 && x > q.r[0] && x < q.r[2] && z > q.r[1] && z < q.r[3]); if (m && ESTADO.has(m.fn)) out.push(`uma escada na sala ${m.fn} (D-1085)`); }
    // (each door: the sweep of its leaf, what stands before it, what one sees from it)
    const FEIO = /^(catre|armario|despensa|lenha|anforeira|jarros$|braseiro-estado|banquinho)/; let mesaVista = false;
    for (const d of p.doors) { if (d.kind === 'grade') continue; const w = p.walls[d.wall], L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / L, tz = (w.b[1] - w.a[1]) / L, cx = w.a[0] + tx * d.at, cz = w.a[1] + tz * d.at, its = p.items.filter(i => i.lv === w.lv && !i.piso && !i.sobre && (i.h || 0) > 0.08), nm = d.rooms.map(r => fnDe(r) || 'rua').join('|');
      const lado = m => { const s = ((m.r[0] + m.r[2]) / 2 - cx) * -tz + ((m.r[1] + m.r[3]) / 2 - cz) * tx >= 0 ? 1 : -1; return [-tz * s, tx * s]; }, m0 = p.rooms[d.rooms[0]];
      if (d.kind !== 'vao' && m0) { const [nx, nz] = lado(m0), o = w.t / 2 - 0.04, bad = new Set(), pes = (p.marks || []).filter(k => k.lv === w.lv).flatMap(k => k.pts.map(q => [q.x, q.z, k.use]));
        for (const [h, W] of d.w > 1.5 ? [['a', d.w / 2], ['b', d.w / 2]] : [[d.hinge, d.w]]) { const s = h === 'b' ? -1 : 1, hx = cx - tx * s * d.w / 2 + nx * o, hz = cz - tz * s * d.w / 2 + nz * o;
          for (let a = 0; a <= 1.45; a += 0.1) for (let q = 0.1; q <= W; q += 0.1) { const x = hx + (tx * s * Math.cos(a) + nx * Math.sin(a)) * q, z = hz + (tz * s * Math.cos(a) + nz * Math.sin(a)) * q; for (const i of its) if (x > i.r[0] + 0.03 && x < i.r[2] - 0.03 && z > i.r[1] + 0.03 && z < i.r[3] - 0.03) bad.add(i.kind); for (const e of pes) if (Math.hypot(e[0] - x, e[1] - z) < 0.12) bad.add('quem está em ' + e[2]); } }
        for (const b of bad) out.push(`a folha ${nm} bate em ${b} (L-2325)`); }
      for (const r of d.rooms) { const m = p.rooms[r]; if (!m) continue; const [nx, nz] = lado(m), a = w.t / 2, h = d.w / 2 - 0.05, P = [[cx - tx * h + nx * a, cz - tz * h + nz * a], [cx + tx * h + nx * (a + 0.9), cz + tz * h + nz * (a + 0.9)]], R = [Math.min(P[0][0], P[1][0]), Math.min(P[0][1], P[1][1]), Math.max(P[0][0], P[1][0]), Math.max(P[0][1], P[1][1])];
        if (d.kind === 'vao' && d.w > 1.5) { // (a wide opening keeps a way of a metre, as every aisle (D-721))
          const ts = its.filter(i => i.room === r && cruza(i.r, R, 0.02)).map(i => { const q = [i.r[0], i.r[2]].flatMap(x => [i.r[1], i.r[3]].map(z => (x - cx) * tx + (z - cz) * tz)); return [Math.min(...q), Math.max(...q), i.kind]; }).sort((x, y) => x[0] - y[0]); let livre = 0, de = -d.w / 2; for (const q of [...ts, [d.w / 2, d.w / 2]]) { livre = Math.max(livre, q[0] - de); de = Math.max(de, q[1]); }
          if (livre < 1) out.push(`o vão ${nm} com ${livre.toFixed(2)} m livres, por ${ts.map(q => q[2]).join(', ')} (L-2325)`); }
        else if (d.w >= 0.85) for (const i of its) if (i.room === r && cruza(i.r, R, 0.02)) out.push(`${i.kind} diante da porta ${nm} (L-2325)`);
        if (!ESTADO.has(m.fn)) continue; let v = null; for (let q = a + 0.1; q < 30 && !v; q += 0.05) { const x = cx + nx * q, z = cz + nz * q; if (x < m.r[0] || x > m.r[2] || z < m.r[1] || z > m.r[3]) break; const i = its.find(o => o.room === r && o.r[0] - 0.05 < x && o.r[2] + 0.05 > x && o.r[1] - 0.05 < z && o.r[3] + 0.05 > z); if (i) v = i.kind; }
        if (v && FEIO.test(v)) out.push(`da porta ${nm} vê-se ${v} (D-1085)`); if (m.fn === 'gabinete' && v === 'mesa-gabinete') mesaVista = true; } }
    if (!mesaVista) out.push('de nenhuma porta do gabinete se vê a mesa de quem governa (D-1085)');
    // (who receives in the hall of audience; the Egyptian's feast; the bed of who governs)
    for (const m of sala('audiencia')) { const l = p.items.filter(i => i.room === m.id), e = l.find(i => i.kind === 'estrado-audiencia'); if (!e || !l.some(i => /^(juiz|mordomo)$/.test(i.papel || '') && i.sobre && cruza(i.r, e.r, 0)) || !l.some(i => i.papel === 'escriba')) out.push('a audiência sem quem a dê: o estrado, a cadeira, o escriba (D-1086)'); }
    if (c === 'egipcio') for (const i of p.items) if (/^brase/.test(i.kind) && fnDe(i.room) === 'banquete') out.push('um braseiro no banquete egípcio (D-1086)');
    for (const i of p.items) if (i.papel === 'governante' && i.kind === 'cama-casal') { const f = [Math.sin(i.ry), Math.cos(i.ry)], v = Math.abs(f[1]) > 0.5; for (const s of [-1, 1]) { const R = v ? [s < 0 ? i.r[0] - 0.8 : i.r[2], i.r[1] + 0.6, s < 0 ? i.r[0] : i.r[2] + 0.8, i.r[3] - 0.3] : [i.r[0] + 0.6, s < 0 ? i.r[1] - 0.8 : i.r[3], i.r[2] - 0.3, s < 0 ? i.r[1] : i.r[3] + 0.8]; const m = p.rooms[i.room].r; if (R[0] < m[0] - 0.01 || R[1] < m[1] - 0.01 || R[2] > m[2] + 0.01 || R[3] > m[3] + 0.01) out.push('a cama de quem governa encostada de um lado (D-1086)'); } }
    // (the feast)
    const F = p.festa; if (F) { const duros = p.items.filter(i => i.room === F.room && i.lv === F.lv && !i.piso && !/^banco/.test(i.kind));
      F.pecas.forEach((q, k) => { for (const r of F.caminhos) if (cruza(q.r, r, 0.011)) out.push(`na festa, ${q.kind} sobre um caminho (D-1084)`); for (const i of duros) if (cruza(q.r, i.r, 0.011)) out.push(`na festa, ${q.kind} dentro de ${i.kind} (D-1084)`); F.pecas.forEach((o, j) => { if (j > k && cruza(q.r, o.r, 0.011)) out.push(`na festa, ${q.kind} dentro de ${o.kind} (D-1084)`); }); });
      for (const q of F.lugares) { const m = F.pecas[q.peca]; if (!m || !/^mesa/.test(m.kind) || Math.hypot(Math.max(m.r[0] - q.x, 0, q.x - m.r[2]), Math.max(m.r[1] - q.z, 0, q.z - m.r[3])) > 0.75) out.push('na festa, um conviva longe da sua mesa (D-1084)'); }
      const fogo = p.items.filter(i => i.room === F.room && i.lv === F.lv && i.fire && !(F.mudadas || []).some(q => cruza(q.de, i.r, 0.1))).map(i => i.r).concat((F.mudadas || []).map(q => q.r));
      for (const q of F.lugares) if (fogo.some(r => Math.hypot(Math.max(r[0] - q.x, 0, q.x - r[2]), Math.max(r[1] - q.z, 0, q.z - r[3])) < 0.9)) { out.push('na festa, um fogo nas costas de quem come (D-1084)'); break; }
      if (F.lugares.filter(q => q.papel === 'honra').length < 1) out.push('a festa sem o lugar de honra (D-1084)'); }
    return out;
  };
  const rule = function (add, s) {
    const In = G.Interiors; if (!In || !In.ready) return; const l = [...s.buildings.values()].filter(b => b.ip && TIPOS.has(b.ip.t) && TIPOS.has(b.type) && b.built && In.ready(b)); if (!l.length) return;
    const b = l[turn++ % l.length], p = In.plan(b); if (!p || !p.ok) return; for (const w of planta(p, b.ip.c)) add('palacio', 2, `${b.type}#${b.id}: ${w}`);
  };
  QA.more.push(rule); QA.palacio = rule;
})();
  // ---- qa/passeio-inv.js ----
// passeio-inv: a regra do verificador para o passeio pelos palácios (js/passeio.js, D-1241 a D-1243) — carregado depois do qa/qa.js
// (QA.more); o qa/junta-inv.js o junta. Só lê. O sistema «passeio»:
//   · a marca do mundo da vitrine (S.mod.vitrine) é 1 ou não existe (S3);
//   · num mundo da vitrine, todo palácio de pé tem de onde se ver o salão do trono: um chão onde os pés ficam, dentro dele (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const rule = function (add, s) {
    const m = s.mod ? s.mod.vitrine : undefined; if (m !== undefined && m !== 1) add('passeio', 3, `a marca do mundo da vitrine é ${JSON.stringify(m)} (1 ou nada)`);
    if (m !== 1 || !G.Passeio || !G.Passeio.sedes) return;
    for (const b of G.Passeio.sedes()) { const at = G.Passeio.ponto(b, 'trono'); if (!at) add('passeio', 3, `o ${b.type} #${b.id} não tem de onde ver o salão do trono`, b.id); }
  };
  QA.more.push(rule); QA.passeio = rule;
})();
  // ---- qa/bolsa-inv.js ----
// bolsa-inv: as regras do verificador para a bolsa do corpo (os interiores 3, frente B — D-1160 a D-1169) — carregado depois do
// qa/qa.js (QA.more); o qa/junta-inv.js o junta. Só lê:
//   · o número que a tela diz é o do livro: a conta da memória do corpo de agora, no pote de agora, é a do G.Depot (S2), e nenhuma moeda do
//     corpo mudou por fora do livro (S3);
//   · a memória só existe depois de um corpo vivido, tem a forma dela e não cresce: quatro corpos, sessenta linhas cada um (S3);
//   · as linhas do pote encadeiam: o que ficou depois de uma é o de antes mais o que ela diz, a não ser onde a casa mudou, onde uma linha se
//     juntou a outra ou saiu (S3);
//   · a conta do dia fecha: o que havia no começo, mais o que entrou, menos o que saiu, mais o que mudou com a casa, é o que há agora, no pote e
//     no bolso (S2: um ganho ou uma perda que não houve, ou um que ninguém contou — L-2406, L-2407); e é a soma das linhas do dia (S3);
//   · todo movimento tem as suas palavras (S4).
(function () {
  if (!window.QA || !QA.more) return;
  let furos = 0; const r4 = x => Math.round(x * 1e4) / 1e4;
  QA.more.push(function (add, s) {
    const Bo = G.Bolsa; if (!Bo) return; const B = s.bolsa; if ((Bo.furos || 0) > furos) add('bolsa', 3, `as moedas do corpo mudaram por fora do livro (${Bo.furos - furos} vez(es))`); furos = Bo.furos || 0;
    if (!B) return; const a = s.avatar; const fin = Number.isFinite;
    if (!Array.isArray(B) || !B.length || B.length > Bo.CORPOS) { add('bolsa', 3, `a memória do dinheiro com ${B && B.length} corpos`); return; }
    if (new Set(B.map(r => r.id)).size !== B.length) add('bolsa', 3, 'o mesmo corpo duas vezes na memória do dinheiro');
    for (const r of B) {
      const nm = `a memória do dinheiro de #${r.id}`; const L = r.L || [];
      if (!Array.isArray(r.L) || L.length > Bo.MAX || !fin(r.n) || !fin(r.b) || !/^[hp]:\d+$/.test(r.ref)) { add('bolsa', 3, `${nm} fora de forma (${L.length} linhas, ${r.ref}, ${r.n})`); continue; }
      const v = a && a.id === r.id && r.t0 === a.t0 ? s.villagers.get(r.id) : null;
      if (v && G.Eco.coinRef(v) === r.ref && Math.abs(r.n - G.Depot.get(r.ref, 'moedas')) > 0.01) add('bolsa', 2, `${nm} diz ${r.n} em ${r.ref}, e o livro tem ${G.Depot.get(r.ref, 'moedas')}`);
      if (v && r.ref[0] === 'h' && Math.abs(r.b - G.Depot.get('p:' + v.id, 'moedas')) > 0.01) add('bolsa', 2, `${nm} diz ${r.b} no bolso, e o livro tem ${G.Depot.get('p:' + v.id, 'moedas')}`);
      if (v && G.Eco.coinRef(v) !== r.ref) add('bolsa', 3, `${nm} é do pote ${r.ref}, e o corpo paga com ${G.Eco.coinRef(v)}`);
      let solta = false, ult = null;
      for (let i = 0; i < L.length; i++) { const x = L[i];
        if (!fin(x.n) || !fin(x.s) || !fin(x.d) || !(x.h >= 0 && x.h <= 1) || !(x.k >= 1)) { add('bolsa', 3, `${nm}: uma linha sem número (${JSON.stringify(x).slice(0, 90)})`); break; }
        if (x.j) solta = true; if (!x.l) { if (ult && !solta && x.c[0] !== '@' && Math.abs(ult.s + x.n - x.s) > 0.03) { add('bolsa', 3, `${nm}: ${ult.s} e ${x.n} dão ${x.s} («${x.c}», dia ${x.d})`); break; } ult = x; solta = false; }
        if (!Bo.temCausa(x.c)) add('bolsa', 4, `${nm}: o movimento «${x.c}» não tem as suas palavras (G.Bolsa.causa)`); }
      const D = r.D; if (D && Math.abs(D.a + D.g - D.p + D.j - r.n - r.b) > 0.02) add('bolsa', 2, `${nm}: o dia ${D.d} começou com ${D.a}, entrou ${D.g}, saiu ${D.p}, mudou ${D.j} com a casa, e há ${r4(r.n + r.b)}`);
      if (D && r.c !== D.d) { let g = 0; for (const x of L) if (x.d === D.d && x.c[0] !== '@') g += x.n; for (const m of Object.values(r.m || {})) g += m; if (Math.abs(g - (D.g - D.p)) > 0.03) add('bolsa', 3, `${nm}: o dia ${D.d} soma ${(D.g - D.p).toFixed(2)}, e as linhas ${g.toFixed(2)}`); }
    }
  });
})();
  // ---- qa/dinheiro-inv.js ----
// dinheiro-inv: as regras do verificador para o dinheiro de cada povo (os interiores 3, frente W — D-1170 a D-1179) — carregado depois do
// qa/qa.js (QA.more); o qa/junta-inv.js o junta. Só lê:
//   · a moeda nasce do seu material: em cada povo, as moedas feitas por «cunhagem», «pesagem» ou «contagem» são as do material que ele gastou
//     pela mesma causa, na conta da tabela dele (G.Dinheiro.POVO), e a causa é a da maneira dele (S2);
//   · quem tem dinheiro conhece a moeda, e a marca (f.din) tem a forma dela: o dia, a causa, as moedas de cada material que é dele (S3);
//   · quem não tem a marca não conta como povo de moeda (S2);
//   · a jazida de prata existe em todo mundo, no seco, e dá prata (S3).
(function () {
  if (!window.QA || !QA.more) return;
  let F = new Map(); G.worldHooks && G.worldHooks.push(() => { F = new Map(); });
  const FAZ = { cunhagem: 'cunha', pesagem: 'pesa', contagem: 'conta' };
  if (G.Depot && G.Depot.onMove) G.Depot.onMove.push(e => {
    const m = FAZ[e[8]]; if (!m || (e[3][0] !== 'f' && e[4][0] !== 'f')) return; const feito = e[5] === 'moedas' && e[3] === '@mundo'; const id = +(feito ? e[4] : e[3]).slice(2); const f = G.Fac.get(id); if (!f || !G.Dinheiro) return;
    const P = G.Dinheiro.do(f); let c = F.get(id); if (!c) F.set(id, c = { deu: 0, fez: 0, mau: '' });
    if (feito) c.fez += e[6]; else { const q = e[5] === P.k ? P : P.grande && e[5] === P.grande.k ? P.grande : null; if (!q) c.mau = `gastou ${e[5]}`; else c.deu += e[6] * q.por; }
    if (m !== P.modo) c.mau = `fez dinheiro por «${e[8]}»`;
  });
  QA.more.push(function (add, s) {
    const Di = G.Dinheiro; if (!Di) return; const fin = Number.isFinite;
    for (const [id, c] of F) { const f = s.factions.get(id); const nm = f ? f.name : '#' + id; if (Math.abs(c.deu - c.fez) > 0.01) add('dinheiro', 2, `${nm} fez ${c.fez} moedas de material que dá ${c.deu}`); if (c.mau) add('dinheiro', 2, `${nm} (${f && f.civ}) ${c.mau} no seu dinheiro`); }
    for (const f of s.factions.values()) {
      const P = Di.do(f), d = f.din;
      if (d) {
        if (!fin(d.d) || typeof d.de !== 'string' || !d.n || typeof d.n !== 'object') { add('dinheiro', 3, `a marca do dinheiro de ${f.name} fora de forma (${JSON.stringify(d).slice(0, 80)})`); continue; }
        if (f.alive !== false && !G.Civ.has(f.id, 'moeda')) add('dinheiro', 3, `${f.name} tem dinheiro sem conhecer a moeda`);
        for (const k in d.n) if (!(d.n[k] >= 0) || (k !== P.k && !(P.grande && P.grande.k === k))) add('dinheiro', 3, `${f.name} (${f.civ}) fez ${d.n[k]} moedas de ${k}`);
      } else if (G.Eco.coinage(f.id)) add('dinheiro', 2, `${f.name} conta como povo de moeda sem nunca ter tido o seu dinheiro`);
    }
    if (s.ores && s.oresV >= 3) { const P = s.ores.filter(o => o.kind === 'prata'); for (const o of P) if (s.type[o.y * G.N + o.x] < G.T.SAND) add('dinheiro', 3, `a jazida de prata #${o.id} está na água`); }
  });
})();
  // ---- qa/fontes-inv.js ----
// fontes-inv: as regras do verificador para as fontes do que arde e a luz que se compra (I-2, a frente Y; D-1180 a D-1185) — carregado
// depois do qa/qa.js (QA.more), juntado a ele pelo qa/junta-inv.js. Lê o livro-razão, os barris e as árvores direto. O sistema «fontes»:
//   · o sebo e o chifre do boi nascem só do abate, no açougue; o copal, só da casca sangrada, nas mãos de quem é de um povo que o
//     sangra; o óleo escumado, só nas mãos, no máximo o de uma escuma; o da salga, só numa salga (S2);
//   · o que uma taverna queima de noite é o que o seu povo acende (G.Atmos.LUZ): nenhuma cera na do lago, nenhum copal na do norte (S2);
//   · o barril de um cais guarda uma conta finita, de zero ao que ele leva, e só o cais tem barril (S2);
//   · a luz acesa numa taverna, e o fogo da lareira dela, são do que está na prateleira dela, não do armazém do povo (S3; L-2427, L-2428);
//   · a árvore sangrada: um dia que já foi (S2); e a esquecida, mais velha do que o descanso dela, fora do livro na sangria seguinte (S4).
(function () {
  if (!window.QA || !QA.more) return;
  const SO = { sebo: { abate: 'b' }, chifre_boi: { abate: 'b' }, copal: { resina: 'v' } }, VOLTA = { desfeito: 1, teste: 1, prova: 1, resgate: 1 };
  const NOITE = { vela: 'velas', lamparina: 'oleos', ocote: 'ocote', 'resina-queimada': 'resinas' }; let seenN = 0, seenS = null;
  QA.more.push(function (add, s) {
    const Fo = G.Fontes, At = G.Atmos, D = G.Depot; if (!Fo || !At || !At.LUZ) return;
    for (const b of s.buildings.values()) if (b.figado !== undefined) { if (b.type !== 'doca') add('fontes', 2, `${b.type} #${b.id} com um barril de fígados`); else if (!(Number.isFinite(b.figado) && b.figado >= 0 && b.figado <= Fo.BARRIL + 1e-6)) add('fontes', 2, `o barril do cais #${b.id} com ${b.figado}`); }
    if (At.within && At.fire) { At.flush(); for (const b of s.buildings.values()) { if (b.type !== 'taverna' || !b.built) continue; const n = k => D.get('b:' + b.id, k), l = At.within(b).luz;
      if (l && l.acesa) for (const [q, k] of [['a lamparina', l.oleo], ['a vela', l.velaDe], ['a tocha', l.tocha ? 'wood' : null], ['o braseiro', l.braseira ? 'wood' : null]]) if (k && !(n(k) > 0)) add('fontes', 3, `a taverna #${b.id} com ${q} acesa e nada de ${k} na prateleira`);
      if (At.fire(b) && !(n('wood') > 0)) add('fontes', 3, `a taverna #${b.id} com a lareira acesa sem lenha`); } }
    for (const id in s.sangria || {}) { const d = s.sangria[id]; if (!Number.isFinite(d) || d > s.day) add('fontes', 2, `a árvore #${id} sangrada no dia ${d}`); }
    if (seenS !== s) { seenS = s; seenN = s.ledgerN || 0; } const L = D.ledger(), from = seenN; seenN = s.ledgerN || 0;
    const civ = ref => { const id = +String(ref).slice(2); const o = ref[0] === 'v' ? s.villagers.get(id) : s.buildings.get(id); const st = o && s.settlements.get(o.set), f = st && s.factions.get(st.fac); return f ? { f, o } : null; };
    for (const e of L) { if (e[0] <= from) continue; const k = e[5], code = e[8], to = String(e[4]);
      if (e[3] === '@mundo') {
        if (SO[k] && !VOLTA[code]) { if (SO[k][code] !== to[0]) { add('fontes', 2, `${k} feito do nada (código «${code}», para ${to})`); continue; }
          const w = civ(to); if (k === 'copal' && w && !Fo.resinaDe(w.f)) add('fontes', 2, `copal sangrado por um povo que não o queima (${w.f.civ})`); if (code === 'abate' && w && w.o.type !== 'acougue') add('fontes', 2, `${k} do abate num ${w.o.type}`); }
        if (k === 'oleo' && code === 'escuma' && (to[0] !== 'v' || e[6] > Fo.ESCUMA + 1e-6)) add('fontes', 2, `${e[6]} de óleo escumado para ${to}`);
        if (k === 'oleo' && code === 'salga') { const w = civ(to); if (to[0] !== 'b' || (w && w.o.type !== 'salga')) add('fontes', 2, `óleo da salga em ${to}`); } }
      else if (e[4] === '@uso' && NOITE[code] && String(e[3])[0] === 'b') { const w = civ(e[3]); if (!w || w.o.type !== 'taverna') continue; const P = At.LUZ[w.o.style || w.f.civ] || At.LUZ.classico, n = NOITE[code];
        const pode = n === 'ocote' ? !!P.tocha && k === 'wood' : n === 'oleos' ? !!P.k && P.oleos.includes(k) : n === 'velas' ? !!P.vela && [P.velas, P.velasRico].some(l => l && l.includes(k)) : (P.resinas || []).includes(k);
        if (!pode && e[1] > Math.floor(s.day - 1)) add('fontes', 2, `a taverna #${w.o.id} (${w.o.style || w.f.civ}) queimou ${k} («${code}»), que o seu povo não acende`); }
    }
  });
})();
  // ---- qa/postos-inv.js ----
// postos-inv: as regras do verificador para os postos de ofício (js/int-postos.js, a frente O: D-971, D-1000 a D-1005) — carregado
// depois do qa/qa.js (QA.more), como o praca-inv.js; o líder o junta (qa/junta-inv.js). Lê só as plantas que o jogo já fez
// (In.ready: nunca faz uma) e os postos delas — nenhuma pergunta muda o mundo:
//   · cada posto com o papel que o jogo conhece (In.PAPEIS), o que se faz nele, o cômodo e o lugar (S2);
//   · alcançado a pé da porta: o corpo cabe ali, ou ao lado da peça em que se senta ou se deita (S2);
//   · quem trabalha sentado tem o assento sobre a peça, na altura dele — ninguém sentado no ar (S2: regra 271);
//   · nada no corredor de 1 m que a receita guardou: nem a peça de um posto, nem quem fica de pé no seu (S2: regra 272);
//   · dois postos nunca com o mesmo nome (S2); uma obra e uma ruína não têm posto (S2);
//   · nenhum posto de uma regra se perde (K.chao sem chão: list.semLugar, S2), e dois postos de pé no chão nunca a menos de meio metro
//     um do outro — o repartidor só dá um deles (S2);
//   · a lista guardada é a que a planta dá agora: uma regra que leia o mundo dá outra depois (S1: D-1000);
//   · nenhuma pergunta torta às portas dos postos (In.postoErr, S2).
//   QA.postosJulga(plano, postos) → as frases do que está errado (as provas perguntam a mesma coisa: qa/postos.js, qa/padrao.js)
(function () {
  if (!window.QA || !QA.more) return;
  const CELL = 0.1; const inR = (r, x, z, e) => x >= r[0] - e && x <= r[2] + e && z >= r[1] - e && z <= r[3] + e;
  const rects = it => (it.parts && it.parts.length ? it.parts : [it.r]);
  // (the corridor as P.aisle swept it: the strips on the raster of their room, 10 cm a cell — not the floor a recipe keeps by hand
  // round a fire or at a counter's ends, in which its own pieces already stand —, turned to the lot. A piece is in it where it goes
  // in by more than a cell; one standing, where his cell and the four round it are the way's)
  const strips = QA.postosCorredor = function (p) {
    const In = G.Interiors, P = p._P; if (!P || !P.zones || !P.rooms) return [];
    const on = (x, o) => { const q = (x - o) / CELL; return Math.abs(q - Math.round(q)) < 0.07; };
    const of = z => P.rooms.findIndex(m => m.lv === z.lv && m.r && on(z.r[0], m.r[0]) && on(z.r[2], m.r[0]) && on(z.r[1], m.r[1]) && on(z.r[3], m.r[1]) && inR(m.r, z.r[0], z.r[1], 0.06) && inR(m.r, z.r[2], z.r[3], 0.06));
    // (a sweep is many strips of one room; one or two that fall on the raster by chance are a floor kept by hand — the axis of State)
    const by = new Map(); for (const z of P.zones) if (z.aisle && z.r) { const k = of(z); if (k >= 0) { if (!by.has(k)) by.set(k, []); by.get(k).push(z); } }
    return [...by.values()].filter(L => L.length >= 6).flat().map(z => { const a = In.toLoc(p.side, p.lot.w, z.r[0], z.r[1]), c = In.toLoc(p.side, p.lot.w, z.r[2], z.r[3]); return { lv: z.lv, r: [Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1])] }; });
  };
  const deep = (a, z) => a[0] + CELL < z[2] && a[2] - CELL > z[0] && a[1] + CELL < z[3] && a[3] - CELL > z[1];
  QA.postosJulga = function (p, L) {
    const In = G.Interiors, why = [], ids = new Set(), its = new Map(p.items.map(it => [it.id, it])), Z = strips(p);
    for (const w of L.semLugar || []) why.push(`${w}: posto perdido — a sala não tem chão livre para ele (a receita dá um P.marks ou um P.zone)`);
    const floor = L.filter(q => q.item === null && q.de === 'regra'); floor.forEach((q, i) => { for (const e of floor.slice(0, i)) if (e.lv === q.lv && Math.hypot(e.x - q.x, e.z - q.z) < 0.5) why.push(`${q.papel}/${q.faz} e ${e.papel}/${e.faz}: dois postos no mesmo chão`); });
    for (const q of L) {
      const nm = `${q.papel}/${q.faz}@${q.fn}`; if (ids.has(q.id)) why.push(`dois postos «${q.id}»`); ids.add(q.id);
      if (!In.PAPEIS[q.papel]) why.push(`${nm}: o papel não está no In.PAPEIS`); if (!q.faz) why.push(`${nm}: sem o que se faz`);
      if (!p.rooms[q.room]) why.push(`${nm}: sem cômodo`); if (!Number.isFinite(q.x) || !Number.isFinite(q.z)) { why.push(`${nm}: sem lugar`); continue; }
      if (!q.ok) why.push(`${nm}: não se chega a pé (${q.item || 'o chão'})`);
      const it = its.get(q.item), sp = it && it.spots[q.q];
      if (q.senta) { const y = sp && sp.on ? In.rootY(it, sp, 'sit') : -1; if (!sp || !sp.on || !rects(it).some(r => inR(r, sp.x, sp.z, 0.03))) why.push(`${nm}: o assento fora da peça (sentado no ar)`); else if (!(y >= 0 && y <= 0.05 + (it.y || 0))) why.push(`${nm}: sentado a ${y.toFixed(2)} m do chão`); }
      const zs = Z.filter(z => z.lv === q.lv).map(z => z.r); if (!zs.length) continue;
      if (it ? rects(it).some(r => zs.some(z => deep(r, z))) : [[0, 0], [CELL, 0], [-CELL, 0], [0, CELL], [0, -CELL]].every(([dx, dz]) => zs.some(z => inR(z, q.x + dx, q.z + dz, 0)))) why.push(`${nm}: ${it ? it.kind : 'quem fica de pé'} no corredor`);
    }
    return why;
  };
  let turn = 0;
  const rule = function (add, s) {
    const In = G.Interiors; if (!In || !In.postos) return;
    if (In.postoErr && In.postoErr.n) add('postos', 2, `${In.postoErr.n} pergunta(s) torta(s) às portas dos postos: ${In.postoErr.last}`);
    const all = [...s.buildings.values()].filter(b => b.ip && In.TYPES[b.ip.t]); if (!all.length) return;
    for (const b of all) if ((b.type === 'ruin' || !b.built) && In.postos(b).length) { add('postos', 2, `${b.type}#${b.id}: ${In.postos(b).length} postos num prédio ${b.type === 'ruin' ? 'em ruína' : 'em obra'}`); break; }
    const made = all.filter(b => b.built && b.type !== 'ruin' && In.ready(b));
    for (let k = 0; k < Math.min(6, made.length); k++) { const b = made[(turn++ * 7919) % made.length]; const p = In.plan(b); if (!p || !p.ok) continue;
      if (JSON.stringify(In.postos(b)) !== JSON.stringify(In.postosDaPlanta(p))) add('postos', 1, `${b.type}#${b.id}: os postos guardados não são os que a planta dá agora — uma regra lê o mundo (int-postos.js: só a planta)`);
      for (const w of new Set(QA.postosJulga(p, In.postos(b)))) add('postos', 2, `${b.type}#${b.id} (${b.ip.c}): ${w}`); }
  };
  QA.more.push(rule); QA.postos = rule;
})();
  // ---- qa/porta-inv.js ----
// porta-inv: as regras do verificador para o mundo pela porta (os interiores 3, a frente Q — D-1040 a D-1046; js/villagers.js «the world
// through the door», js/portas.js) — carregado depois do qa/qa.js (QA.more); o líder o junta (qa/junta-inv.js). Só lê:
//   · quem está dentro de um prédio está num prédio que existe e está de pé (S1), e o mundo o guarda no ponto da porta dele (S3; não o
//     corpo do deus, que tem os seus pés, nem o bebê no colo);
//   · a caminhada de dentro é de quem está naquele prédio, tem começo e fim, e não passa da mais longa (S2);
//   · quem sai chega à rua: ninguém começou mais de cinco saídas do mesmo prédio, uma atrás da outra, sem lá ter chegado (S2, G.Vg.saidas — L-2548, L-2549);
//   · quem está num vão de dentro o acha aberto — a porta de dentro abre para quem passa, D-1041 (S2);
//   · o preso na cadeia está sobre a palha de uma cela, sozinho nela enquanto há celas (S3), e a caminho da cadeia vai pela rua, nunca
//     dentro dela sem ter chegado à porta (S2);
//   · ninguém entrou nem saiu sem a caminhada e sem um porquê dito e conhecido (S2, G.Vg.saltos / G.Vg.PORQUE — D-1044);
//   · nenhuma regra de porta foi recusada: um nome, uma regra, e só os quatro estados (S2, G.Portas.regraErr).
(function () {
  if (!window.QA || !QA.more) return;
  const seenAt = new Map(); let seenS = null;
  // (wrong for more than a look: what a step of the world is in the middle of — a door moved, a building done — is put right in the next)
  const late = (k, s) => { if (seenS !== s) { seenAt.clear(); seenS = s; } if (seenAt.size > 400) seenAt.clear(); const e = seenAt.get(k); if (!e || s.clock < e[0] || s.clock - e[1] > 10) { seenAt.set(k, [s.clock, s.clock]); return false; } e[1] = s.clock; return s.clock - e[0] > 1; };
  const rule = function (add, s) {
    const P = G.Portas, In = G.Interiors, Vg = G.Vg; if (!P || !In || !Vg || !Vg.wayIn) return;
    const palha = new Map();
    for (const v of s.villagers.values()) {
      if (!(v.inside > 0)) continue; const nm = `${v.name} #${v.id}`, b = s.buildings.get(v.inside); const corpo = !!(s.avatar && s.avatar.id === v.id);
      if (!b || !(b.built || G.Village.livable(b))) { // (a house the town raises further over the family stands: L-371)
        add('porta', 1, `${nm}: dentro do prédio #${v.inside}, que ${b ? 'não está de pé' : 'não existe'}`); continue; }
      if (!corpo && !v.carried && v.age >= 2) { const d = Vg.door(b); if (Math.hypot(v.x - d[0], v.y - d[1]) > 1.6 && late('p' + v.id, s)) add('porta', 3, `${nm}: dentro de ${b.type}#${b.id} e o mundo o guarda a ${(Math.hypot(v.x - d[0], v.y - d[1]) * 4).toFixed(1)} m da porta`); }
      { const n = Vg.saidas(v); if (n > 5) add('porta', 2, `${nm}: ${n} saídas de ${b.type}#${b.id} começadas uma atrás da outra, sem chegar à rua (L-2548, L-2549)`); }
      const w = Vg.wayIn(v);
      if (w) {
        if (!(w.s >= 0) || !(w.pace > 0) || w.until - s.clock > w.s + 0.11) add('porta', 2, `${nm}: uma caminhada dentro de ${b.type}#${b.id} sem começo ou sem fim (${w.s} s, faltam ${(w.until - s.clock).toFixed(1)})`);
        const c = P.caminho(v); if (c) for (const q of c.portas) if (Math.abs(q.t - s.clock) * w.pace < 0.5) { const st = In.doorState(b, q.id); if (!st || (st.state !== 'aberta' && st.state !== 'arrombada')) add('porta', 2, `${nm}: no vão da porta ${q.id} de ${b.type}#${b.id}, e ela está ${st ? st.state : 'sem estado'} (D-1041)`); }
      }
      if (v.jail && v.inside === v.jail && !corpo && b.ip && !Vg.onWay(v)) {
        const c = P.cela(v); const livre = (In.cells(b) || []).length >= In.insideOf(b.id).filter(o => o.jail === b.id).length;
        if (!c && livre && late('c' + v.id, s)) add('porta', 3, `${nm}: preso na cadeia #${b.id} fora de uma cela (D-1042)`);
        if (c) { if (palha.has(b.id + ':' + c.sala)) add('porta', 3, `${nm}: na cela de ${palha.get(b.id + ':' + c.sala)}, na cadeia #${b.id}`); palha.set(b.id + ':' + c.sala, nm); }
      }
      if (v.jail === v.inside && v.task && v.task.type === 'levado') add('porta', 2, `${nm}: ainda na corda do guarda e já dentro da cadeia (D-1042)`);
    }
    for (const o of Vg.saltos().L) if (!Vg.PORQUE[o.why]) { const q = s.villagers.get(o.id), b = s.buildings.get(o.b); add('porta', 2, `${q ? q.name + ' #' + q.id : '#' + o.id}: ${o.out ? 'sumiu de dentro de' : 'apareceu dentro de'} ${b ? b.type + '#' + b.id : 'um prédio que já não existe'} sem a caminhada, «${o.why}» (D-1044)`); }
    for (const n of P.regraErr) add('porta', 2, `a regra de porta «${n}» foi recusada (um nome, uma regra, um dos quatro estados)`);
  };
  QA.more.push(rule);
})();
  // ---- qa/gente-inv.js ----
// gente-inv: as regras do verificador para a fundação dos corpos novos (G-G1, D-1410 a D-1419) — carregado depois do qa/qa.js (QA.more). Só lê o que o desenho guarda
// (no jogo sem o 3D aberto não há nada a olhar, e nada se diz):
//   · ninguém nem nada passa dos lugares da escada: em cada nível, no máximo os da qualidade (S3); a chave é 'velha' ou 'nova' (S2)
//   · as imagens de gente e de bicho na placa não passam do teto da qualidade de agora (G.Niveis.TETO: 90 MB na Média, 200 na Alta, 450 na Ultra; S3); um pacote aberto é do esqueleto de agora (S2)
//   · a fila não guarda um trabalho que ninguém acaba: cinco minutos à espera de vez é um trabalho esquecido, do mundo ou da página (S3)
(function () {
  if (!window.QA || !QA.more) return;
  QA.more.push(function (add) {
    const Nv = G.Niveis, Gt = G.Gente3D, Bl = G.Blocos3D, Fl = G.Fila; if (!Nv || !Gt) return;
    if (Gt.nova !== 'velha' && Gt.nova !== 'nova') add('gente nova', 2, `a chave do corpo é «${Gt.nova}»`);
    if (Gt.nova === 'nova') { const q = Nv.ESCADA.quantos[(G.Realm && G.Realm.q) || 'media']; Nv.conta().forEach((n, i) => { if (q && n > q[i]) add('gente nova', 3, `${n} pessoas no nível ${Nv.NOMES[i]}, os lugares são ${q[i]}`); }); }
    const P = Gt.pacotes ? Gt.pacotes() : {}; for (const k in P) if (P[k].st === 'pronto' && !(P[k].malhas > 0)) add('gente nova', 2, `o pacote ${k} está pronto e não tem malha`);
    if (Bl && Bl.check) for (const m of Bl.check()) add('gente nova', 3, m);
    if (Fl && Fl.velhos) for (const k of Fl.velhos(300)) add('a fila', 3, `«${k}» espera há mais de cinco minutos`);
  });
})();
  // ---- qa/casa-inv.js ----
// casa-inv: as regras do verificador para as casas do povo (os interiores 3, a onda B; a frente B0: D-1490 a D-1494) — carregado depois
// do qa/qa.js (QA.more), como o kit-inv.js; o qa/junta-inv.js o junta. Lê só as plantas já feitas (nunca faz uma), umas poucas por volta:
//   · quem dorme numa esteira da noite (it.noite) tem o retângulo dela para si: ninguém PARADO de pé dentro dela — quem passa, a caminho da
//     cama ou da porta (In.passage), passa (S2: D-1492);
//   · a esteira em que alguém dorme é a que a partilha das camas lhe deu (In.beds: regra 930) ou, de quem não é da casa, a que tomou (S2);
//     quem tem a sua dorme nela, nunca no chão com outro deitado na sua — salvo quem já lá estava (v.task.lugar) (S2: L-2904g); e a porta das
//     esteiras (In.esteiras: deitados) diz aberta a que tem alguém, e só essa (S2: L-2904f);
//   · ninguém dorme sobre a louça: com alguém numa esteira que cobre a de comer (plan.quadro.cobre), a mesa da casa está vazia (S3: L-2904k);
//   · a planta de uma casa com quadro: o fogo nunca debaixo do jirau (S2), a peça do povo na planta, nenhuma esteira da noite sobre
//     uma peça de pé, um lance ou um alçapão, e nada pendurado, à altura de uma cabeça, por cima de onde se anda (S2: L-2904v)
// E o que uma casa sabe de si (a frente B1: D-1500 a D-1504), em todas as casas e, os cômodos, numas poucas por volta das que têm a planta feita:
//   · como nasceu (b.nasceu), os riscos das crianças (b.riscos, doze no máximo; o dia em que nasceram também), de quem é cada cômodo (b.lote), o que se
//     gastou (h.uso), quem mora e quem morou ali (b.mora, b.antes) e a conta dos sinais da bolsa (b.fartura) na forma combinada, e a memória das
//     mudanças de cada um (v.moves) com o seu código, seis no máximo (S2);
//   · o degrau de uma casa é 0, 1 ou 2 (S2); quem mora nela está num cômodo, e num só; uma cama é de um cômodo só; uma família não tem dois; duas
//     famílias só dividem um cômodo onde não há outro livre; e a cama que a partilha dá a cada um é uma cama só de um (os dois de uma cama de
//     casal, dois lugares) (S2);
//   · numa cama de dois nunca se deitam um menor de dezoito e um crescido que não é do sangue dele (o tutor também não), nem um estranho ao lado do marido ou da
//     mulher de outro (L-2916, regra 942); nenhum casal dorme separado com uma cama de dois inteira vazia na casa; e ninguém da casa no chão com uma
//     cama livre que podia ser sua (S2)
// QA.casaPlanta(p) → [o que está errado numa planta], para as provas das plantas (qa/casa-planta.js) e para as frentes que vêm depois
(function () {
  if (!window.QA || !QA.more) return;
  const cruza = (a, c, e) => Math.min(a[2], c[2]) - Math.max(a[0], c[0]) > e && Math.min(a[3], c[3]) - Math.max(a[1], c[1]) > e;
  const queima = k => { const D = G.Interiors.ITEMS[k]; return !!(D && D.fire); };
  QA.casaPlanta = function (p) {
    const out = [], In = G.Interiors; if (!p || !p.items) return out; const N = p.items.filter(i => i.noite), de = p.items.filter(i => !i.noite && !i.mole && !i.niche && !i.piso);
    for (const e of N) {
      for (const i of de) if (i.lv === e.lv && cruza(e.r, i.r, 0.03)) out.push(`a ${e.kind} da noite sobre ${i.kind} (piso ${e.lv})`);
      for (const s of p.stairs) if (s.kind !== 'degraus' && ((s.lv0 === e.lv && cruza(e.r, s.r, 0.03)) || (s.lv1 === e.lv && s.hole && cruza(e.r, s.hole, 0.03)))) out.push(`a ${e.kind} da noite sobre a escada (piso ${e.lv})`);
      for (const i of de) if (i.lv === e.lv && queima(i.kind)) { const g = In.fireGap(i.kind) - 0.03; if (g > 0 && cruza(e.r, [i.r[0] - g, i.r[1] - g, i.r[2] + g, i.r[3] + g], 0)) out.push(`a ${e.kind} da noite a menos de ${In.fireGap(i.kind)} m do fogo (${i.kind})`); }
    }
    for (let k = 0; k < N.length; k++) for (let j = k + 1; j < N.length; j++) if (N[k].lv === N[j].lv && cruza(N[k].r, N[j].r, 0.03)) out.push('duas esteiras da noite uma sobre a outra');
    const Q = p.quadro; if (Q) { // (o jirau que está logo por cima do fogo: num sobrado o sótão tem um andar pelo meio — T-2740)
      const J = p.levels.find(l => l.kind === 'jirau' && l.lv === Q.lv + 1), leito = J && p.rooms.find(m => m.lv === J.lv); if (leito) for (const i of de) if (i.lv === Q.lv && queima(i.kind) && cruza(i.r, leito.r, 0.05)) out.push(`o fogo (${i.kind}) debaixo do jirau`);
      if (!p.left && !p.items.some(i => i.id === Q.heroi)) out.push('um quadro sem a peça do povo'); // (de uma casa abandonada a família levou-a: T-2741)
      // (o que pende sem parede atrás e sem peça debaixo, mais baixo que uma cabeça: quem passa atravessa-o — L-2904v)
      const encosta = i => p.walls.some(w => w.lv === i.lv && w.kind !== 'guarda-corpo' && (Math.abs(w.a[1] - w.b[1]) < 1e-6) === (i.r[2] - i.r[0] >= i.r[3] - i.r[1]) && cruza([Math.min(w.a[0], w.b[0]) - w.t / 2, Math.min(w.a[1], w.b[1]) - w.t / 2, Math.max(w.a[0], w.b[0]) + w.t / 2, Math.max(w.a[1], w.b[1]) + w.t / 2], i.r, -0.06));
      for (const i of p.items) if (i.lv === Q.lv && i.y > 0.3 && i.y < In.BODY.h && !encosta(i) && !de.some(d => d !== i && d.lv === i.lv && !(d.y > 0.3) && d.r[0] < i.r[0] + 0.1 && d.r[2] > i.r[2] - 0.1 && cruza(d.r, i.r, 0))) out.push(`${i.kind} pendurado a ${i.y} m por cima de onde se anda: quem passa atravessa-o`);
    }
    return out;
  };
  let volta = 0;
  const regra = function (add, s) {
    const In = G.Interiors; if (!In || !In.TYPES || !In.esteiras) return;
    const casas = [...s.buildings.values()].filter(b => b.built && b.type !== 'ruin' && b.ip && In.TYPES[b.ip.t] && In.TYPES[b.ip.t].use === 'casa' && In.ready && In.ready(b)); if (!casas.length) return;
    for (let k = 0; k < Math.min(8, casas.length); k++) {
      const b = casas[(volta++ * 7919) % casas.length], p = In.plan(b); if (!p || !p.ok) continue; const nm = `${b.type}#${b.id}`;
      if (p.quadro || p.items.some(i => i.noite)) for (const q of QA.casaPlanta(p)) add('casa', 2, `${nm}: ${q} (D-1491)`);
      if (!p.items.some(i => i.noite)) continue;
      const L = In.places(b), E = In.esteiras(b), cama = e => e.it.de || e.it.id; /* (a northern bench's board says whose bench it opens: L-2929e) */ const deita = [...L.by].filter(([id, q]) => q.it && (q.it.noite || q.it.abre) && s.villagers.get(id) && s.villagers.get(id).sleeping);
      for (const [id, q] of deita) { const e = E.find(o => cama(o) === q.it.id), v = s.villagers.get(id); if (v.home === b.id && E.some(o => o.donos.includes(id)) && !(e && e.donos.includes(id)) && !(v.task && v.task.lugar)) add('casa', 2, `${nm}: ${v.name || id} dorme numa esteira que a partilha das camas não lhe deu (regra 930)`); }
      { const diz = new Set(E.flatMap(e => e.deitados.map(id => id + '|' + cama(e)))), sao = new Set(deita.map(([id, q]) => id + '|' + q.it.id)); for (const x of sao) if (!diz.has(x)) add('casa', 2, `${nm}: ${x.split('|')[0]} dorme numa esteira que o jogo diz enrolada (L-2904f)`); for (const x of diz) if (!sao.has(x)) add('casa', 2, `${nm}: a esteira de ${x.split('|')[0]} aberta, e ninguém nela (L-2904f)`); }
      for (const [id, pl] of In.beds(b).by) { const q = L.by.get(id), v = s.villagers.get(id); if (!pl.it.noite || !v || !v.sleeping || !q || q.it) continue; const o = deita.find(([k, d]) => k !== id && d.it.id === pl.it.id && !((s.villagers.get(k).task || {}).lugar)); if (o) add('casa', 2, `${nm}: ${v.name || id} no chão, e outro (${o[0]}) deitado na sua esteira (L-2904g)`); }
      { const C = p.quadro && p.quadro.cobre && p.quadro.cobre.length ? p.items.filter(i => p.quadro.cobre.includes(i.id)) : [], W = C.length && deita.some(([, q]) => C.some(m => m.lv === q.lv && cruza(m.r, q.it.r, 0.01))) && G.Atmos && G.Atmos.within ? G.Atmos.within(b) : null; if (W && W.casa && W.casa.mesa && W.casa.mesa.length) add('casa', 3, `${nm}: alguém dorme sobre a louça da mesa (L-2904k)`); }
      for (const [id, q] of L.by) { if (q.it && q.it.noite || deita.some(([k]) => k === id)) continue; /* (who lies on an opened bench is no one standing in it) */ const v = s.villagers.get(id); if (!v || (In.passage && In.passage(v))) continue;
        const e = deita.find(([, d]) => { const r = In.leito && In.leito(d.it) || d.it.r; return d.lv === q.lv && q.x > r[0] + 0.02 && q.x < r[2] - 0.02 && q.z > r[1] + 0.02 && q.z < r[3] - 0.02; }); if (e) add('casa', 2, `${nm}: ${v.name || id} parado dentro da esteira em que alguém dorme (D-1492)`); }
    }
  };
  // (what a house knows of itself: the records' forms in every house — a glance at each —, the rooms and the beds in a few)
  const COMO = { povo: 1, maos: 1, comprada: 1, dada: 1, aluguel: 1 }, MUDA = { comprou: 1, alugou: 1, levantou: 1, cedida: 1, maos: 1, paco: 1, voltou: 1, saiu: 1, par: 1, deixou: 1, vendeu: 1, paredes: 1, casa: 1 };
  const obj = o => !!o && typeof o === 'object' && !Array.isArray(o), int = n => Number.isInteger(n) && n >= 0;
  QA.casaSabe = function (b, s) { // → [what is wrong in the record of one house]
    const out = [], n = b.nasceu, R = b.riscos, Q = b.lote, U = b.uso;
    if (n && !(obj(n) && COMO[n.como] && int(n.dia) && n.dia <= s.day && int(n.quem))) out.push('nasceu ' + JSON.stringify(n));
    if (R) { const k = obj(R) ? Object.keys(R) : ['?']; if (!obj(R) || k.length > 12) out.push(k.length + ' riscos, ou de outra forma'); else for (const i of k) { const r = R[i]; if (!(Array.isArray(r) && r.length === 3 && int(r[0]) && r[0] <= s.day && int(r[1]) && r[1] <= Math.max(1, s.day) && (!r[1] || r[1] >= r[0]) && Number.isInteger(r[2]) && r[2] <= r[0])) { out.push(`o risco de ${i}: ${JSON.stringify(r)}`); break; } } }
    if (Q && !(obj(Q) && Object.keys(Q).every(k => int(+k) && int(Q[k])))) out.push('lote ' + JSON.stringify(Q).slice(0, 80));
    if (U && !(obj(U) && Object.keys(U).every(k => Array.isArray(U[k]) && U[k][0] > 0 && int(U[k][1]) && U[k][1] <= s.day))) out.push('uso ' + JSON.stringify(U).slice(0, 80));
    const A = b.antes, M = b.mora, of = a => a.length < 5 && a.every(x => typeof x === 'string');
    if (M && !(Array.isArray(M) && int(M[0]) && of(M.slice(1)))) out.push('mora ' + JSON.stringify(M).slice(0, 80));
    if (A && !(Array.isArray(A) && int(A[0]) && int(A[1]) && A[1] <= s.day && of(A.slice(2)))) out.push('antes ' + JSON.stringify(A).slice(0, 80));
    if (b.fartura && !(Array.isArray(b.fartura) && b.fartura.length === 5 && b.fartura.every(x => int(x) && x <= G.Lar.DURA))) out.push('fartura ' + JSON.stringify(b.fartura).slice(0, 80));
    if (b.ip && b.ip.q !== undefined && !(b.ip.q === 0 || b.ip.q === 1 || b.ip.q === 2)) out.push('degrau ' + b.ip.q);
    return out;
  };
  QA.casaComodos = function (b, mora) { // → [what is wrong in the rooms and the beds of one house, its plan made]; mora: the ids of who lives there
    const out = [], C = G.Lar.comodos(b), visto = new Set(), camas = new Set(), fams = new Set();
    for (const c of C) { for (const id of c.fam) { if (visto.has(id)) out.push(`${id} em dois cômodos`); visto.add(id); if (!mora.includes(id)) out.push(`${id} num cômodo de casa que não é a sua`); } for (const q of c.camas) { const k = q.join(':'); if (camas.has(k)) out.push(`a cama ${k} de dois cômodos`); camas.add(k); } for (const f of c.familias || []) { if (fams.has(f)) out.push(`a família ${f} em dois cômodos`); fams.add(f); } }
    for (const id of mora) if (!visto.has(id)) out.push(`${id} sem cômodo`);
    const r = G.Interiors.beds(b), de = new Map(); for (const [id, q] of r.by) { const k = q.it.id + ':' + q.q; if (de.has(k)) out.push(`a cama ${k} dada a ${de.get(k)} e a ${id}`); de.set(k, id); }
    const v = id => G.S.villagers.get(id), menor = id => !(G.Vg.grown ? G.Vg.grown(v(id)) : v(id).age >= 18), fam = new Map(); for (const f of G.Lar.familias(b)) for (const id of f.gente) fam.set(id, f.id);
    const leito = new Map(); for (const [id, q] of r.by) if (q.n > 1) { const l = leito.get(q.it.id); if (l) l.push(id); else leito.set(q.it.id, [id]); }
    const par = id => { const p = v(id).partner; return !!p && mora.includes(p) && v(p).partner === id && !menor(id) && !menor(p); }, varias = new Set(fam.values()).size > 1, alheio = (a, c) => varias && fam.has(a) && fam.has(c) && !G.Lar.sangue(v(a), v(c)) && (menor(a) !== menor(c) ? 'um menor e um crescido que não é do sangue dele' : fam.get(a) !== fam.get(c) && (par(a) || par(c)) ? 'um casado ao lado de quem não é da família' : '');
    for (const [k, l] of leito) for (const a of l) for (const c of l) if (a < c && alheio(a, c)) out.push(`na cama ${k}, ${a} e ${c}: ${alheio(a, c)}`);
    const livres = r.places.filter(q => !q.crib && !de.has(q.it.id + ':' + q.q)); for (const id of r.floor) if (mora.includes(id) && livres.some(q => q.n < 2 || !(leito.get(q.it.id) || []).some(o => alheio(id, o)))) { out.push(`${id} da casa no chão com cama livre`); break; }
    const inteira = livres.some(q => q.double && livres.some(o => o !== q && o.it === q.it)), junto = (a, c) => a && c && (a.it === c.it || (G.Interiors.touching && G.Interiors.touching(a.it, c.it)));
    if (inteira) for (const id of mora) { const p = v(id).partner; if (p > id && mora.includes(p) && v(p).partner === id && !menor(id) && !menor(p) && !junto(r.by.get(id), r.by.get(p))) out.push(`${id} e ${p}, casados, dormem separados com uma cama de dois vazia na casa`); }
    const salas = new Set(C.flatMap(c => c.salas || [])).size; if (C.length > 1 && C.length < salas && C.some(c => c.familias.length > 1)) out.push(`duas famílias num cômodo, e ${salas - C.length} de sobra`);
    return out;
  };
  let vez = 0;
  const sabe = function (add, s) {
    const In = G.Interiors; if (!G.Lar || !G.Lar.comodos || !In) return; const casas = [];
    for (const b of s.buildings.values()) { if (!b.built || !G.BDEF[b.type] || !G.BDEF[b.type].housing) continue; casas.push(b); for (const q of QA.casaSabe(b, s)) add('casa', 2, `${b.type}#${b.id}: ${q} (D-1500)`); }
    for (const v of s.villagers.values()) { const M = v.moves; if (!M) continue; if (!Array.isArray(M) || M.length > 6 || M.some(m => !Array.isArray(m) || !(m[0] <= s.day) || typeof m[1] !== 'string' || (m[2] !== undefined && !MUDA[m[2]]))) add('casa', 2, `${v.name}#${v.id}: a memória das mudanças de outra forma ${JSON.stringify(M).slice(0, 90)} (D-1503)`); }
    const feitas = casas.filter(b => b.type !== 'ruin' && b.ip && In.ready && In.ready(b)); if (!feitas.length) return; const olha = []; for (let k = 0; k < Math.min(4, feitas.length); k++) olha.push(feitas[(vez++ * 7919) % feitas.length]);
    const mora = new Map(olha.map(b => [b.id, []])); for (const v of s.villagers.values()) { const l = v.home && mora.get(v.home); if (l) l.push(v.id); }
    for (const b of new Set(olha)) for (const q of QA.casaComodos(b, mora.get(b.id))) add('casa', 2, `${b.type}#${b.id}: ${q} (D-1501)`);
  };
  QA.more.push(regra); QA.casa = regra; QA.more.push(sabe); QA.casaSabeRegra = sabe;
})();
  // ---- qa/dezoito-inv.js ----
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
  // ---- qa/assina-inv.js ----
// assina-inv: as regras do verificador para o que uma família assina na sua casa (js/casa-assina.js; os interiores 3, a onda B, a frente
// B5: D-1544, D-1545) — carregado depois do qa/qa.js (QA.more); o qa/junta-inv.js o junta. Só lê, umas poucas casas por volta, e só onde o
// desenho está (a página, ou o qa/visual/tres-node.js):
//   · as mãos da parede branca cabem na faixa dela, nenhuma por cima de outra, vinte e duas no máximo, cada uma de quem mora ou morou ali (S3); o que a
//     casa guarda delas (b.palmas: o dia em que chegou, o em que saiu, o em que nasceu, a tinta) tem a sua forma, até quarenta (S2);
//   · numa casa alugada, nem mão nem risco (S3);
//   · os riscos da porta: seis colunas no máximo, cada uma de quem a casa marcou, até os catorze anos, cada traço acima do de antes (S3);
//   · um busto é de um morto da família que mora ali, uma miniatura de quem nasceu na casa, uma taça de quem mora nela e está vivo (S3);
//   · nada disso é sorteado: a mesma pergunta, a mesma resposta (S3).
(function () {
  if (!window.QA || !QA.more) return;
  const POR = 5; let volta = 0; const j = o => JSON.stringify(o);
  QA.more.push(function (add, s) {
    const As = G.CasaAssina, L = G.Lar, Sa = G.Sala3D; if (!As || !L || !L.riscos || !Sa || !Sa.MORADAS) return;
    const T = []; for (const b of s.buildings.values()) if (b.built && (b.riscos || b.palmas) && Sa.MORADAS.has(b.type)) T.push(b); if (!T.length) return;
    for (let q = 0; q < Math.min(POR, T.length); q++) {
      const b = T[(volta++) % T.length], nm = `a assinatura da casa #${b.id}`, R = L.riscos(b), F = L.familias(b), mora = new Set(); for (const f of F) for (const id of f.gente) mora.add(id);
      const H = As.maos(b), W = As.FAIXA; if (H.length > 22) add('assina', 3, `${nm}: ${H.length} mãos`);
      H.forEach((o, i) => {
        if (!(o.x > o.t * 0.5 && o.x < W.w - o.t * 0.5 && o.y > o.t * 0.5 && o.y < W.h - o.t * 0.5) || !(o.k > 0 && o.k <= 1)) add('assina', 3, `${nm}: a mão de ${o.id} sai da faixa da parede`);
        if (!R[o.id] && !mora.has(o.id) && !(b.palmas && b.palmas[o.id])) add('assina', 3, `${nm}: a mão de ${o.id}, que nem morou nem mora ali`);
        for (let k = 0; k < i; k++) if (Math.hypot(o.x - H[k].x, o.y - H[k].y) < (o.t + H[k].t) * 0.42) add('assina', 3, `${nm}: a mão de ${o.id} por cima da de ${H[k].id}`);
      });
      const PM = b.palmas; if (PM) { const k = Object.keys(PM), int = x => Number.isInteger(x) && x >= 0; if (!k.length || k.length > L.PALMAS) add('assina', 2, `${nm}: ${k.length} mãos guardadas`); for (const i of k) { const r = PM[i]; if (!(Array.isArray(r) && r.length === 4 && int(r[0]) && r[0] <= s.day && int(r[1]) && (!r[1] || (r[1] >= r[0] && r[1] <= Math.max(1, s.day))) && Number.isInteger(r[2]) && r[2] <= r[0] && (r[3] === 0 || r[3] === 1))) { add('assina', 2, `${nm}: a mão guardada de ${i}: ${j(r)}`); break; } } }
      const C = As.colunas(b); if (b.aluga && (H.length || C.length)) add('assina', 3, `${nm}: alugada, com ${H.length} mãos e ${C.length} colunas`); if (C.length > As.COLUNAS) add('assina', 3, `${nm}: ${C.length} colunas de riscos`);
      for (const c of C) if (!R[c.id] || c.ate > As.ATE || c.alturas.length > As.ATE || c.alturas.some((y, i) => i && !(y > c.alturas[i - 1]))) add('assina', 3, `${nm}: os riscos de ${c.id} fora de forma (${c.alturas.length} traços, até os ${c.ate})`);
      const M = As.mortos(b), daCasa = id => { for (const m of mora) { const v = s.villagers.get(m); if (v && (v.father === id || v.mother === id || v.widow === id || (v.kids || []).includes(id))) return true; } return false; };
      for (const id of M) if (!s.dead.has(id) || !daCasa(id)) add('assina', 3, `${nm}: o busto de ${id}, que não é um morto da família`);
      const N = As.nascidos(b); if (N.length > 7) add('assina', 3, `${nm}: ${N.length} miniaturas`); for (const c of N) { const r = R[c.id], v = s.villagers.get(c.id), pai = v && [v.mother, v.father].some(i => mora.has(i)); if (r ? r[0] - r[2] > (pai ? 1 : 0) : !mora.has(c.id) || !pai) add('assina', 3, `${nm}: a miniatura de ${c.id}, que não nasceu ali`); }
      const X = As.tacas(b); if (X.length > 8) add('assina', 3, `${nm}: ${X.length} taças`); for (const t of X) if (!mora.has(t.id) || !s.villagers.has(t.id)) add('assina', 3, `${nm}: a taça de ${t.id}, que não mora ali`);
      if (j([H, C, M, N, X]) !== j([As.maos(b), As.colunas(b), As.mortos(b), As.nascidos(b), As.tacas(b)])) add('assina', 3, `${nm}: a mesma pergunta, outra resposta`);
    }
  });
})();
  // ---- qa/casas-povo-inv.js ----
// casas-povo-inv: as regras do verificador para as plantas das cabanas, casas, sobrados e barracos (os interiores 3, a onda B; a frente B2: D-1510 a
// D-1514) — carregado depois do qa/qa.js (QA.more), como o casa-inv.js; o qa/junta-inv.js o junta. Lê só as plantas já feitas (nunca faz uma):
//   · a casa que a conta da porta compõe tem a peça do povo dela, a soleira e um esconderijo só; cada papel do contrato (§6) uma vez — quem
//     cozinha e quem dá à luz podem ter mais um lugar, o da peça que os serve —, no chão do cômodo que diz (S2);
//   · no telhado aberto as esteiras são de uma pessoa: as de casal, que se dão primeiro, estão debaixo de telha — uma larga lá em cima só onde, com uma
//     esteira para cada um, alguém da casa ficava sem nenhuma (S2: D-1512);
//   · quem dorme no chão por costume (In.TRAD: chao) não tem cama de pés em casa, por mais rico que seja (S2: L-2900);
//   · os rolos de dia (In.CASA.rolos) cabem num canto livre do cômodo, fora das peças e das portas (S3);
//   · o quadro do cômodo apertado (o fogo de canto) só num cômodo de menos de 2,80 m de largo: numa sala inteira, o quadro do povo — salvo a casa que já está de pé e em que, com ele, alguém dormia de pé (quadro.aperto) (S2: L-2929c);
//   · nenhuma esteira nem banco aberto da noite a menos de 0,20 m de um fogo, em qualquer casa que os tenha (S2: L-2929g); e um banco do norte onde se dorme de través tem a sua
//     tábua diante dele, do comprimento dele, e só esse (S2: L-2929e);
//   · numa cama de dois, de qualquer maneira que lá se chegue, nunca se deitam um menor e um crescido que não é do sangue dele, nem um estranho ao lado do
//     marido ou da mulher de outro — a metade de quem está no mar também não se dá (S2: L-2929b; o juiz é o da partilha, G.Lar.naoAoLado)
//   · a partilha das camas não dá a ninguém uma esteira ao relento com outra livre debaixo do telhado — salvo ao casal, que fica junto (S3: D-1512)
// QA.casasPovo(p) → [o que está errado numa planta], para as provas (qa/casas-povo.js) e para as frentes que vêm depois
(function () {
  if (!window.QA || !QA.more) return;
  const TIPOS = { hut: 1, house: 1, sobrado: 1, barraco: 1 }, DOIS = { cozinha: 4, parto: 2, mestre: 1, aprendiz: 1 };
  const cruza = (a, c, e) => Math.min(a[2], c[2]) - Math.max(a[0], c[0]) > e && Math.min(a[3], c[3]) - Math.max(a[1], c[1]) > e;
  // (a house of the four types, laid by whichever way; the rich one round its court is the palace's hand: only its beds are asked)
  QA.casasPovo = function (p) {
    const out = [], In = G.Interiors, C = In && In.CASA; if (!p || !p.ok || !p.items || !C || !TIPOS[p.type]) return out;
    const sala = id => p.rooms.find(m => m.id === id), tr = In.TRAD[p.style] || {};
    if (tr.chao) for (const it of p.items) if (/^cama(-casal)?$/.test(it.kind)) out.push(`uma ${it.kind} numa casa de quem dorme no chão (L-2900)`);
    for (const it of C.relento(p)) if (it.places > 1 && p.cap.places - it.places >= ((G.BDEF[p.type] || {}).housing || 0) - 1) out.push(`uma ${it.kind} de ${it.places} com só o céu por cima, e uma de um bastava (D-1512)`);
    if (/^domus/.test(p.fam) || p.ruin) return out;
    const n = {}; for (const M of p.marks || []) if (M.papel && C.PAPEL[M.papel]) { n[M.papel] = (n[M.papel] || 0) + 1; if (M.faz !== C.PAPEL[M.papel]) out.push(`o lugar «${M.papel}» diz «${M.faz}»`); const m = sala(M.room); for (const q of M.pts) if (!m || m.lv !== M.lv || q.x < m.r[0] || q.x > m.r[2] || q.z < m.r[1] || q.z > m.r[3]) out.push(`o lugar «${M.papel}» fora do cômodo que ele diz`); }
    for (const k in n) if (n[k] > (DOIS[k] || 1)) out.push(`${n[k]} lugares de «${k}» numa casa`);
    { const d = (a, c) => Math.hypot(Math.max(0, a[0] - c[2], c[0] - a[2]), Math.max(0, a[1] - c[3], c[1] - a[3])); for (const e of p.items) if (e.noite) for (const f of p.items) if (f.fire && f.lv === e.lv && d(e.r, f.r) < 0.195) out.push(`a ${e.kind} da noite a ${d(e.r, f.r).toFixed(2)} m do fogo (L-2929g)`); }
    for (const b of p.items) if (b.kind === 'banco-cama' && p.quadro) { const T = p.items.filter(i => i.de === b.id), per = b.places ? Math.max(b.w, b.d) / b.places : 9; if (b.abre ? T.length !== 1 || Math.abs(T[0].d - b.abre) > 0.011 || Math.abs(T[0].w - b.w) > 0.011 : T.length || per < 1.7) out.push(`um banco de ${Math.max(b.w, b.d).toFixed(2)} m com ${b.places} a dormir e ${T.length} tábua(s) (L-2929e)`); }
    // (left behind, its people's piece may have gone with them: b.ip.ab)
    if (p.quadro && !p.left && p.type !== 'barraco') { const m = sala(p.quadro.room), h = p.items.find(i => i.id === p.quadro.heroi), L = m ? (/[EW]/.test(p.side) ? m.r[3] - m.r[1] : m.r[2] - m.r[0]) : 0; if (h && h.kind === 'fogo-canto' && !p.quadro.aperto && L >= C.INTEIRA + 0.005) out.push(`o quadro do cômodo apertado numa sala de ${L.toFixed(2)} m (L-2929c)`); }
    if (p.quadro && !p.left) { if (!p.items.some(i => i.id === p.quadro.heroi)) out.push('um quadro sem a peça do povo'); if (!n.soleira) out.push('uma casa sem a soleira de quem chega'); if (!n.esconderijo) out.push('uma casa sem o seu esconderijo'); }
    for (const q of C.rolos(p)) { const m = sala(q.room); if (!m || q.r[0] < m.r[0] - 0.01 || q.r[1] < m.r[1] - 0.01 || q.r[2] > m.r[2] + 0.01 || q.r[3] > m.r[3] + 0.01) out.push('o rolo das esteiras fora do cômodo'); else for (const it of p.items) if (it.lv === q.lv && !it.noite && !it.mole && !it.piso && !it.niche && (it.y || 0) < 0.3 && cruza(it.r, q.r, 0.02)) out.push(`o rolo das esteiras sobre ${it.kind}`); }
    return out;
  };
  let volta = 0;
  const regra = function (add, s) {
    const In = G.Interiors; if (!In || !In.CASA || !In.ready) return; const casas = [...s.buildings.values()].filter(b => b.built && b.type !== 'ruin' && b.ip && TIPOS[b.ip.t] && In.ready(b)); if (!casas.length) return;
    for (let k = 0; k < Math.min(8, casas.length); k++) {
      const b = casas[(volta++ * 7907) % casas.length], p = In.plan(b); if (!p || !p.ok) continue; const nm = `${b.type}#${b.id}`; for (const q of QA.casasPovo(p)) add('casa', 2, `${nm}: ${q}`);
      // (who lies there now, whichever way they came to that bed: never beside one the household's judge refuses — L-2929b)
      if (G.Lar && G.Lar.naoAoLado) { const leito = new Map(); for (const [id, q] of In.places(b).by) { const v = s.villagers.get(id); if (!v || !v.sleeping || !q.it || !(q.it.places > 1)) continue; const l = leito.get(q.it.id) || []; for (const o of l) if (G.Lar.naoAoLado(v, o, b)) add('casa', 2, `${nm}: ${v.name} (${v.age | 0}) dorme na mesma cama que ${o.name} (${o.age | 0}), que não é do seu sangue (L-2929b)`); l.push(v); leito.set(q.it.id, l); } }
      const R = new Set(In.CASA.relento(p).map(i => i.id)); if (!R.size) continue;
      // (a mat under the roof that is nobody's and has nobody on it, and one of the house given a mat in the open — but a couple, who have two that touch. Where two families live, a
      // whole piece: half of a stranger's nobody is given, D-1501)
      const duas = !!(G.Lar && G.Lar.familias) && G.Lar.familias(b).length > 1, P = In.beds(b), tem = new Set([...In.places(b).by.values()].filter(q => q.it).map(q => q.it.id)), dono = [...P.by.values()], livre = P.places.filter(q => !R.has(q.it.id) && !q.crib && !tem.has(q.it.id) && !dono.some(o => o.it.id === q.it.id && (duas || o.q === q.q))); if (!livre.length) continue;
      for (const [id, q] of P.by) { const v = s.villagers.get(id), par = v && v.partner && P.by.get(v.partner); if (R.has(q.it.id) && !(par && R.has(par.it.id))) add('casa', 3, `${nm}: ${(v && v.name) || id} tem a esteira do telhado aberto, e há ${livre.length} livres debaixo de telha (D-1512)`); }
    }
  };
  QA.more.push(regra); QA.casas = regra;
})();
  // ==== fim das invariantes dos sistemas novos ====
  // (the executions a load keeps: one in its aftermath, or with nobody left to execute, is over — the load of justice.js drops it,
  // as the tick would — and is no loss of the save: the mundial of the v37 lived into one and the round trip said «execs: 3 → 2», T-212)
  const liveExec = e => { const s = S(); const f = G.Fac.get(e.fac); return !!f && f.alive && s.settlements.has(e.set) && e.phase !== 'after' && e.phase !== 'done' && (e.ids || []).some(id => s.villagers.has(id) && !(e.done || []).includes(id)); };
  QA.canon = function () {
    const s = S(); const r = x => Math.round(x * 100) / 100;
    const vs = [...s.villagers.values()].sort((a, b) => a.id - b.id).map(v => [v.id, v.name, v.set, v.home, v.partner, v.mother, v.father, (G.Save.ageR ? G.Save.ageR(v.age) : Math.round(v.age * 1000) / 1000), v.captive ? 'c' + v.captive.from : '', v.aboard || 0, v.role || '', v.job || 0, (v.kids || []).length, v.g, v.secret || 0, v.grp || '', v.reigned || 0]);
    const fs = [...s.factions.values()].sort((a, b) => a.id - b.id).map(f => [f.id, f.name, f.alive, f.leader, f.gov, f.capital, Object.keys(f.stock).sort().map(k => k + '=' + Math.round(f.stock[k] || 0)).join(','), Object.keys(f.rel).sort().map(k => k + ':' + f.rel[k].st + ':' + Math.round(f.rel[k].op || 0)).join(','), Object.keys((f.tech && f.tech.known) || {}).length]);
    const ss = [...s.settlements.values()].sort((a, b) => a.id - b.id).map(x => [x.id, x.name, x.fac, x.tier || 0, Math.round(x.loyalty || 0)]);
    const bs = [...s.buildings.values()].sort((a, b) => a.id - b.id).map(b => [b.id, b.type, b.set, b.built ? 1 : 0, Math.round(b.hp || 0)]);
    const sh = s.ships.slice().sort((a, b) => a.id - b.id).map(x => [x.id, x.kind, x.fac, (x.crew || []).slice().sort().join('.'), x.exp || 0, x.fleet || 0, Math.round(x.hp || 0)]);
    const wz = s.wz || {};
    const wars = (wz.wars || []).map(w => [w.id, w.name, w.end || 0, w.a.join('.'), w.b.join('.'), (w.battles || []).length]);
    const arm = (wz.armies || []).map(a => [a.id, a.done ? 1 : 0, a.fac, a.war, (a.members || []).length]);
    const st = s.saga ? s.saga.stories.map(x => [x.id, x.type, x.st, x.protag, x.chapters.length, x.end ? x.end.k : '']) : [];
    const sd = s.saga ? s.saga.seeds.length : 0;
    const ex = (s.exps || []).map(e => [e.id, e.st, e.fac, e.crew.length, (e.ships || []).join('.')]);
    const fl = (s.fleets || []).map(f => [f.id, f.st, f.fac, (f.ships || []).length]);
    const an = {}; for (const a of s.animals.values()) if (!a.dead) an[a.kind] = (an[a.kind] || 0) + 1;
    return {
      day: s.day, nextId: s.nextId, villagers: vs, dead: s.dead.size, factions: fs, settlements: ss, buildings: bs, ships: sh, wars, armies: arm, stories: st, seeds: sd, exps: ex, fleets: fl,
      history: s.history.length, logN: s.logN || 0, animals: an, trees: s.trees.size, rocks: s.rocks.size, bushes: s.bushes.size,
      riots: (s.riots || []).length, execs: (s.execs || []).filter(liveExec).length, secrets: s.secrets ? s.secrets.socs.length : 0, ww: s.worldWar ? [s.worldWar.name, s.worldWar.end] : null,
      walls: (s.walls || []).length, stats: [s.stats.births, s.stats.deaths, s.stats.wars || 0], more: QA.canonMore.map(([k, f]) => [k, f()]),
    };
  };
  // the differences between two canonical states, by section
  QA.diff = function (a, b) {
    const out = [];
    for (const k in a) {
      const x = a[k], y = b[k];
      if (Array.isArray(x) && Array.isArray(y) && x.length && Array.isArray(x[0])) {
        const mx = new Map(x.map(e => [e[0], JSON.stringify(e)])), my = new Map(y.map(e => [e[0], JSON.stringify(e)]));
        let n = 0; const ex = [];
        for (const [id, e] of mx) { const f = my.get(id); if (f === undefined) { n++; if (ex.length < 4) ex.push('-' + e); } else if (f !== e) { n++; if (ex.length < 4) ex.push(e + ' → ' + f); } }
        for (const [id, f] of my) if (!mx.has(id)) { n++; if (ex.length < 4) ex.push('+' + f); }
        if (n) out.push(`${k}: ${n} diferença(s): ${ex.join(' | ')}`);
      } else if (JSON.stringify(x) !== JSON.stringify(y)) out.push(`${k}: ${JSON.stringify(x).slice(0, 160)} → ${JSON.stringify(y).slice(0, 160)}`);
    }
    return out;
  };

  // ---------------- what goes into the save: values JSON would corrupt ----------------
  QA.saveAudit = function () {
    let out = null; const js = JSON.stringify;
    JSON.stringify = function (o) { if (!out && o && o.villagers && o.day !== undefined) out = o; return js.apply(JSON, arguments); };
    let str; try { str = G.Save.serialize(); } finally { JSON.stringify = js; }
    const bad = []; const seen = new WeakSet();
    (function walk(o, path, depth) {
      if (bad.length > 60 || depth > 14) return;
      if (typeof o === 'number') { if (!isFinite(o)) bad.push(`${path} = ${o}`); return; }
      if (typeof o === 'function') { bad.push(`${path}: função`); return; }
      if (!o || typeof o !== 'object') return;
      if (seen.has(o)) return; seen.add(o);
      if (o instanceof Map || o instanceof Set) { bad.push(`${path}: ${o.constructor.name} (${o.size}) vira {} no JSON`); return; }
      if (ArrayBuffer.isView(o)) { bad.push(`${path}: ${o.constructor.name} vira objeto no JSON`); return; }
      for (const k in o) walk(o[k], path + '.' + k, depth + 1);
    })(out, 'save', 0);
    const sizes = {}; for (const k in out) { try { sizes[k] = js(out[k]).length; } catch (e) { sizes[k] = -1; } }
    return { bytes: str.length, bad, top: Object.entries(sizes).sort((a, b) => b[1] - a[1]).slice(0, 12) };
  };

  // ---------------- a round trip: canon → save → load → canon ----------------
  QA.roundTrip = function () {
    // (load re-runs housing and jobs: settle them first so only what the save loses shows — the jobs move at most three
    // people a town at a time, so a growing city needs a few rounds before it stands still; T-022)
    const roles = () => { let t = ''; for (const v of S().villagers.values()) t += v.id + ':' + (v.role || '') + ':' + (v.home || 0) + ';'; return t; };
    for (let k = 0, prev = null; k < 30; k++) { G.Village.forceUpdate(); const r = roles(); if (r === prev) break; prev = r; }
    const a = QA.canon(); const str = G.Save.serialize();
    G.UI.select(null); G.Save.apply(JSON.parse(str));
    const b = QA.canon(); return { bytes: str.length, diff: QA.diff(a, b) };
  };
  QA.run = function (days, every, fn) { const s = S(); const c0 = s.clock; let n = 0; while (s.clock - c0 < G.DAY_LEN * days) { G.debug.step(0.1); if (fn && ++n % (every || 50) === 0 && fn()) return true; } return false; };
})();
