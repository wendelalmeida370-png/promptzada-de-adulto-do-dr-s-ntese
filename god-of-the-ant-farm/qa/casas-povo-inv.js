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
