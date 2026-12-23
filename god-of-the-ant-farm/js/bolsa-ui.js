'use strict';
// ============================================================
//  BolsaUI: the money seen — the coins in sight under the name
//  of the body, and the pieces the other screens show: the line
//  of the bag, the page of the diary, what one has when a stake
//  is chosen, the result of a game in coins. Only the picture:
//  it reads G.Bolsa (how much, and why it changed) and G.Moeda
//  (its name and its figure), writes nothing in the world and
//  draws nothing from its chance.
//
//  The number in sight is the ledger's at every instant: a change rolls to it in less than a second — the coin of the people
//  turns, «+0,4» rises in green, «−0,1» sinks in red, a ring for the one and a duller one for the other —, and a change seen
//  while a panel covers it waits, and rolls when it is seen again. Discreet as one walks; the feast of a win is the table's own.
//
//  A NEW SCREEN THAT SPEAKS OF MONEY (a banca, an audience, a debt to pay) uses the same pieces:
//    G.BolsaUI.tem(v, b)      → «Você tem 12,4 dracmas, da casa.» with the figure (b: the place; its people's name for the
//                               money is said too when it is another), and the no-coin people's words
//    G.BolsaUI.linha(v)       → the line of the bag: the house's, the purse's, what the hands carry
//    G.BolsaUI.fim(v, { ganho, perda, lucro, de }) → the result: «+0,4 dracmas · agora 12,8»; its <b class="bo-conta"> is the
//                               number the feast counts up, from BolsaUI.antes, with BolsaUI.fmt
//    G.BolsaUI.pagina(v)      → the diary's part «O dinheiro»
//    G.BolsaUI.veste(x)       → the coins that fly (G.JogoFX.moedas) take the figure of that people
// ============================================================
(function (G) {
  const BU = G.BolsaUI = {};
  const Bo = () => G.Bolsa, Mo = () => G.Moeda, IU = () => G.IncUI;
  const esc = s => String(s === undefined || s === null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const menos = () => !!(G.JogoFX && G.JogoFX.menos && G.JogoFX.menos());
  const r2 = x => Math.round(x * 100) / 100;
  // (a number on its way to another keeps the places of the one it goes to: no digit comes and goes as it rolls)
  BU.fmt = function (alvo) { const c = (String(r2(alvo)).split('.')[1] || '').length; return x => { if (r2(x) === r2(alvo)) return Mo().num(alvo); const [a, b] = Math.max(0, x).toFixed(c).split('.'); return Mo().num(+a) + (b ? ',' + b : ''); }; };
  let vestida = '';
  BU.veste = function (x) { const s = Mo().src(x); if (s === vestida || typeof document === 'undefined') return; vestida = s; const h = document.documentElement; h.style.setProperty('--moeda', `url("${s}")`); h.classList.add('tem-moeda'); };

  // ============================== the coins in sight ==============================
  const ROLA = 0.7, JUNTA = 0.9; // (seconds: the roll of the number; the changes one after the other that make one «+0,4»)
  let el = null, cur = null, voo = null, tSom = 0, pe = 0; // (pe: where the portrait ends — what stands under it on a phone goes below)
  G.worldHooks.push(() => { cur = null; });
  function monta() {
    const root = IU().root && IU().root(); const quem = root && root.querySelector('.ih-who .ih-bars'); if (!quem) return false;
    el = document.createElement('button'); el.type = 'button'; el.className = 'bo-chip'; el.setAttribute('aria-live', 'off');
    el.innerHTML = '<span class="bo-f"></span><span class="bo-n"></span><span class="bo-nm"><span></span><small></small></span><span class="bo-voo" aria-hidden="true"></span>';
    quem.parentNode.insertBefore(el, quem);
    el.addEventListener('click', e => { e.stopPropagation(); if (G.Modes.is('INC') && !G.Modes.panel()) G.Input3D.press('diario'); }); // (the page that tells where it went)
    for (const k of ['touchstart', 'mousedown', 'pointerdown']) el.addEventListener(k, e => e.stopPropagation(), { passive: true });
    return true;
  }
  const num = n => { const p = el.querySelector('.bo-n'); const t = cur.fmt ? cur.fmt(n) : Mo().num(n); if (p._t !== t) { p._t = t; p.textContent = t; } };
  function rosto(v, q) {
    const k = [q.M.chave, q.casa, q.troca, q.n >= 0.005 ? 1 : 0, Math.abs(q.n - 1) < 0.005, Mo().num(q.n).length, innerWidth, !!el.offsetParent].join(); if (cur.k === k) return; cur.k = k; BU.veste(v);
    el.querySelector('.bo-f').innerHTML = Mo().fig(v, 26); const nm = el.querySelector('.bo-nm'); const seco = q.troca && q.n < 0.005;
    nm.firstChild.textContent = seco ? 'Aqui se troca' : Mo().nome(q.n, v); nm.lastChild.textContent = seco ? 'o povo não usa moeda' : (q.casa ? 'da casa' : 'no bolso') + (q.troca ? ' · o povo troca' : '');
    // (no room for «grãos de cacau» on a phone held upright: the short name, never one cut in the middle)
    const nome = nm.firstChild; if (!seco && nome.clientWidth && nome.scrollWidth > nome.clientWidth + 1) nome.textContent = Math.abs(q.n - 1) < 0.005 ? q.M.curto : q.M.curtos;
    el.classList.toggle('seco', !!seco); el.dataset.forma = q.M.forma; el.title = `${seco ? 'O seu povo troca uma coisa por outra' : q.casa ? 'O pote da sua casa' : 'O que há no seu bolso'} — ${G.Input3D.label('diario')} abre o diário`;
  }
  // (seen: the body's screen on, and nothing over the coins themselves)
  function aVista() { if (!el.offsetParent || document.hidden) return false; const r = el.getBoundingClientRect(); const o = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!o && (o === el || el.contains(o)); }
  const de0 = (c, cls) => { c.classList.remove(cls); void c.offsetWidth; c.classList.add(cls); };
  function muda(v, dn) {
    const up = dn > 0; const agora = performance.now();
    if (voo && voo.up === up && agora - voo.t < JUNTA * 1000 && voo.el.isConnected) voo.n += dn; // (a family that eats, one coin after another: one sum; a loss right after a gain takes its place)
    else { if (voo && voo.up !== up) voo.el.remove(); const e = document.createElement('i'); el.querySelector('.bo-voo').appendChild(e); voo = { el: e, up, n: dn, t: agora }; e.className = up ? 'up' : 'down'; const x = voo; e.addEventListener('animationend', () => { e.remove(); if (voo === x) voo = null; }); }
    voo.el.textContent = Mo().sinal(voo.n);
    const f = el.querySelector('.bo-f'); if (!menos()) de0(f, up ? 'bo-gira' : 'bo-cai'); de0(el, up ? 'bo-mais' : 'bo-menos');
    if (up && dn >= Math.max(1, (cur.vi - dn) * 0.2)) de0(el, 'bo-muito'); // (a fifth more at once, or a whole coin: the light runs along it)
    if (!G.Modes.panel() && G.Audio && G.Audio.ui && agora - tSom > 260) { tSom = agora; G.Audio.ui(up ? 'moeda-entra' : 'moeda-sai', { n: Math.max(1, Math.min(4, Math.ceil(Math.abs(dn) * 2))) }); } // (a table open has its own sounds of the pot)
  }
  function quadro(rdt) {
    const v = G.Possess.body(); if (!v || !(el && el.isConnected || monta())) return;
    const n = Bo().n(v); if (n === null) { el.classList.add('hidden'); cur = null; return; }
    const ref = Bo().onde(v);
    // (another body, another house, a world just opened: its own number from the first, nothing gained nor lost)
    if (!cur || cur.id !== v.id || cur.ref !== ref) { cur = { id: v.id, ref, vi: n, ol: null, de: n, t: 1, k: '', kt: 0 }; el.classList.remove('hidden'); el.querySelector('.bo-voo').textContent = ''; voo = null; rosto(v, Bo().de(v)); num(n); }
    // (a game's table over the coins: the number under its veil is the true one at once; what changed is told as the coins are seen again)
    if (Math.abs(n - cur.vi) >= 0.005 && !aVista()) { if (cur.ol === null) cur.ol = cur.vi; cur.vi = n; cur.t = 1; cur.fmt = null; num(n); }
    else if (Math.abs(n - (cur.ol === null ? cur.vi : cur.ol)) >= 0.005) { if (aVista()) { const foi = cur.ol === null ? cur.vi : cur.ol, dn = r2(n) - r2(foi); cur.de = cur.ol === null && cur.t < 1 ? cur.de + (cur.vi - cur.de) * suave(cur.t) : foi; cur.ol = null; cur.vi = n; cur.t = menos() ? 1 : 0; cur.fmt = BU.fmt(n); rosto(v, Bo().de(v)); if (Math.abs(dn) >= 0.005) muda(v, dn); if (cur.t === 1) num(n); } }
    else cur.ol = null;
    if (cur.t < 1) { cur.t = Math.min(1, cur.t + rdt / ROLA); num(cur.t >= 1 ? cur.vi : cur.de + (cur.vi - cur.de) * suave(cur.t)); }
    if ((cur.kt -= rdt) <= 0) { cur.kt = 0.5; rosto(v, Bo().de(v)); if (el.offsetParent) { const p = Math.round(el.closest('.ih-who').getBoundingClientRect().bottom); if (p !== pe) { pe = p; IU().root().style.setProperty('--ih-who-b', p + 'px'); } } } // (the people that strikes its first coin, the realm that changes hands)
  }
  const suave = t => 1 - Math.pow(1 - t, 3);
  if (IU() && IU().frames) IU().frames.push(quadro);
  // (for the proofs: what the coins in sight say now, and whether they are at rest)
  BU.visto = () => (el && cur ? { txt: el.querySelector('.bo-n').textContent, nome: el.querySelector('.bo-nm').innerText || el.querySelector('.bo-nm').textContent, n: cur.vi, quieto: cur.t >= 1, voo: voo && voo.el.isConnected ? voo.el.textContent : '' } : null);

  // ============================== the pieces of the other screens ==============================
  BU.linha = function (v) {
    const q = Bo().de(v); if (!q) return '';
    const seco = q.troca && q.n < 0.005 && q.bolso < 0.005 && !q.mao;
    if (seco) return `<div class="bo-linha">${Mo().fig(v, 26)}<span>O seu povo não usa moeda: aqui se troca uma coisa por outra.</span></div>`;
    const P = [`<b>${esc(Mo().quanto(q.n, v))}</b> ${q.casa ? 'da casa' : 'no bolso: é tudo o que você tem'}`]; if (q.bolso >= 0.005) P.push(`<b>${esc(Mo().num(q.bolso))}</b> no seu bolso`); if (q.mao) P.push(`<b>${esc(Mo().num(q.mao.n))}</b> nas mãos${q.mao.meu ? '' : ', do tesouro do povo'}`);
    return `<div class="bo-linha">${Mo().fig(v, 26)}<span>${P.map(x => `<span>${x}</span>`).join('')}</span></div>`;
  };
  // (what one has, where a price is to be paid)
  BU.tem = function (v, b) {
    const q = Bo().de(v); if (!q) return ''; const M = q.M, L = b ? Mo().de(b) : M;
    return `<span class="bo-tem">${Mo().fig(v, 22)}<span>Você tem <b>${esc(Mo().quanto(q.n, v))}</b>${q.casa ? ', da casa' : ''}${L.chave !== M.chave && L.plural !== M.plural ? ` <small>(aqui dizem ${esc(L.plural)})</small>` : ''}</span></span>`;
  };
  // the result of a game: what came or went, and what there is now. The pot is won whole, half of it one's own stake: the gain of the
  // game is said under it. (antes: from where the count starts — the coins still flying from the pot)
  BU.antes = (v, ganho) => Math.max(0, (Bo().n(v) || 0) - (ganho || 0));
  BU.fim = function (v, o) {
    const q = Bo().de(v); const up = o.ganho > 0, x = up ? o.ganho : o.perda; if (!(x > 0)) return ''; BU.veste(v);
    const n0 = up && !menos() ? BU.antes(v, x) : q && q.n;
    return `<div class="bo-fim ${up ? 'up' : 'down'}"><span class="bo-de">${Mo().fig(v, 30)}</span><span class="bo-res">${esc(Mo().sinal(up ? x : -x, v))}</span>${q ? `<span class="bo-ag">agora <b class="bo-conta">${esc(up ? BU.fmt(q.n)(n0) : Mo().num(q.n))}</b>${q.casa ? ' na casa' : ''}</span>` : ''}</div>${up && o.lucro > 0 && o.lucro < x - 0.004 ? `<p class="bo-lucro">${esc(Mo().num(x - o.lucro))} do pote ${r2(x - o.lucro) === 1 ? 'era' : 'eram'} seus: você ganhou ${esc(Mo().quanto(o.lucro, v))}.</p>` : ''}`;
  };

  // ============================== the diary: «O dinheiro» ==============================
  const dia = d => { const n = G.S.day - d; return n <= 0 ? 'Hoje' : n === 1 ? 'Ontem' : `Dia ${d}`; };
  const cor = n => (n > 0.004 ? 'up' : n < -0.004 ? 'down' : 'zero');
  BU.pagina = function (v) {
    const q = Bo().de(v); if (!q) return ''; const L = Bo().linhas(v, 24), H = Bo().dia(v), N = Bo().noite(v); const seco = q.troca && q.n < 0.005;
    const caixa = (t, x) => `<div class="bo-sd"><small>${t}</small><b class="${cor(x.n)}">${cor(x.n) === 'zero' ? '0' : esc(Mo().sinal(x.n))}</b><em>${x.g || x.p ? `<i class="up">${esc(Mo().sinal(x.g))}</i> <i class="down">${esc(Mo().sinal(-x.p))}</i>` : 'nada entrou nem saiu'}</em></div>`;
    let h = `<div class="dl-sec bo-pag" data-k="dinheiro"><label>O dinheiro</label><div class="bo-topo">${Mo().fig(v, 52)}<div>${seco ? '<b>O seu povo não usa moeda</b><span>Aqui se troca uma coisa por outra: o que a casa guarda é o que ela tem.</span>' : `<b>${esc(Mo().quanto(q.n, v))}</b><span>${q.casa ? 'no pote da casa' : 'no seu bolso — você não tem casa'}${q.troca ? '; mas o seu povo não usa moeda, e aqui se troca' : ''}</span>`}${q.bolso >= 0.005 ? `<span>e ${esc(Mo().num(q.bolso))} no seu bolso, que o fim do dia junta ao pote</span>` : ''}${q.mao ? `<span>e ${esc(Mo().num(q.mao.n))} nas mãos${q.mao.meu ? '' : ', do tesouro do povo'}</span>` : ''}</div></div>`;
    if (!seco || L.length) h += `<div class="bo-sds">${caixa('Hoje', H)}${caixa(N.agora ? 'Nesta noite' : 'Na última noite', N)}</div>`;
    if (L.length) { let d = null; h += '<div class="bo-mvs">';
      for (const e of L) { if (e.day !== d) { d = e.day; h += `<h5>${dia(d)}</h5>`; }
        h += e.solto ? `<div class="bo-mv nota"><span>${esc(G.cap(e.txt))}.<small>${IU().hora(e.h)} · ${esc(Mo().num(e.s))}</small></span></div>`
          : `<div class="bo-mv"><b class="${cor(e.dn)}">${esc(Mo().sinal(e.dn))}</b><span>${esc(e.txt)}${e.quem ? ` <u>${esc(e.quem)}</u>` : ''}<small>${IU().hora(e.h)} · ficou ${esc(Mo().num(e.s))}</small></span></div>`; }
      h += '</div>'; }
    else if (!seco) h += '<div class="dl-none">Nenhuma moeda entrou nem saiu desde que você vive esta pessoa.</div>';
    return h + '</div>';
  };
})(window.G);
