'use strict';
// ============================================================
//  mapa-ui: o mapa que se olha (planos/mapa.md §4.3): uma tela só sobre
//  duas superfícies — a folha pintada sobre a mesa do conselho (js/mapa3d.js,
//  com o olho por cima dela: js/passeio.js) e, onde não há mesa vestida ou na
//  vista do deus, a folha que enche a tela sobre uma mesa escura. Os nomes, o
//  toque, a ficha, as camadas que se ligam, a cidade que cresce: os mesmos nas duas.
//
//    G.MapaUI.abre({ b })                      o mapa da mesa do conselho do prédio b (o corpo dentro dele)
//    G.MapaUI.abre({ fid, set })               o do painel do deus: o reino de um povo, ou a planta de uma cidade dele
//    G.MapaUI.aberto() → null ou { fid, set, J, L, tipo: 'mesa' | 'tela', … }     (para as provas e para quem desenha: só ler)
//    G.MapaUI.fecha() · volta()                fechar · o passo de volta (a ficha, a planta para o reino, o reino para fora)
//    G.MapaUI.ferramenta('marchar', { nome, icone, pode(J), toque(J, x, y, feicoes), arrasta(J, x, y, fase), solta(J, x, y), camada })
//        um ofício do mapa: uma ferramenta na mão de cada vez; os toques vêm em casas do mundo, seja qual for a folha.
//        toque que devolve true é dela (senão a coisa tocada mostra a sua ficha); arrasta que devolve true segura a folha
//    G.MapaUI.camada(camada, fn(lapis, feicoes, J))      as marcas de uma camada, por cima da folha, em casas do mundo:
//        lapis.linha(pts, { cor, larg, traco }) · .ponto(x, y, { cor, r }) · .zona(casas, { cor }) · .bandeira(x, y, { cor, n })
//    G.MapaUI.ficha(fn(f, J) → [{ nome, faz }])          mais botões na ficha de uma coisa
//
//  Só se vê: não escreve no mundo nem tira de acaso nenhum (regra 738); o que
//  se sabe é o G.Mapa que diz. As letras são da tela, nunca do quadro pintado.
// ============================================================
(function (G) {
  const U = G.MapaUI = {}, Ma = G.Mapa; const { clamp, mix } = Ma; const esc = s => String(s === undefined || s === null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const agora = () => performance.now(); const Mp = () => G.Mapa3D; const inc = () => !!(G.Modes && G.Modes.inc && G.Modes.inc());
  let M = null; // the map that is open: { fid, set (0: the realm), b, sup (its surface), J, L, V, A (the view and where it goes), liga, sel, … }
  let R0 = null; // (the screen's pieces, made once)

  // ------------------------------ the crafts of the map ------------------------------
  const FER = new Map(), MARCAS = new Map(), FICHAS = [];
  U.ferramenta = function (id, q) { FER.set(id, Object.assign({ id, nome: id, pode: () => true }, q)); if (M) M.sujo = 1; };
  U.ferramentas = J => [...FER.values()].filter(f => f.id === 'olhar' || !J || f.pode(J));
  U.usa = function (id) { if (!M || !FER.has(id)) return false; M.fer = id; const c = FER.get(id).camada; if (c) M.liga[c] = true; M.sel = null; barras(); M.sujo = 1; return true; };
  U.camada = (camada, fn) => MARCAS.set(camada, fn); U.ficha = fn => FICHAS.push(fn);
  U.muda = id => { if (M) (M.mudou = M.mudou || new Set()).add(id); }; // (a craft that changed what its layer says: read again at the next frame, that layer alone)
  // (the one of today: a touch on a thing shows it)
  U.ferramenta('olhar', { nome: 'Olhar', toque: () => false });

  // ------------------------------ what is worth a name ------------------------------
  // the places: how much each kind matters (its order of coming), and from how many points a tile it is named — on a town's plan the great ones
  // always; the crafts and the stores as one comes close; the houses never
  const LUGAR = { palacio: [92, 0], maravilha: [90, 0], templo: [84, 0], mercado: [82, 0], doca: [80, 0], quartel: [78, 0], teatro: [74, 0], banhos: [72, 0], biblioteca: [72, 0], praca: [60, 13], monumento: [58, 13], feira: [60, 13], fogueira: [56, 13], portao: [50, 16], taverna: [54, 16], administracao: [52, 16], cadeia: [48, 18], torre: [46, 20], celeiro: [44, 20], mina: [46, 16], armazem: [40, 24], cemiterio: [36, 24], estatua: [34, 26],
    oficina: [30, 28], poco: [20, 36], ponte: [22, 30], vau: [18, 34], campo: [14, 34], horta: [12, 38], pomar: [12, 36], vinhedo: [14, 34], plantacao: [14, 34], curral: [14, 34], estabulo: [14, 34], apiario: [12, 38], salina: [14, 30], sericultura: [14, 34], cercado: [30, 24] };
  U.LUGAR = LUGAR;
  function nomeia(L) {
    const J = L.J, C = L.camadas, out = [], cidade = J.escala === 'cidade', tudo = new Map();
    // (what a name would lie on: 3 a great work or the mark of another town, 1 a house, a little a street; and the box of all that is of each town)
    const W = Math.ceil(J.w) + 2, A = Math.ceil(J.h) + 2, X = Math.floor(J.x0), Y = Math.floor(J.y0), m = new Float32Array(W * A), pesa = (x, y, w, h, v) => { for (let b = Math.max(0, Math.floor(y - Y)); b < y + h - Y && b < A; b++) for (let a = Math.max(0, Math.floor(x - X)); a < x + w - X && a < W; a++) m[b * W + a] = Math.max(m[b * W + a], v); };
    for (const f of C.ruas || []) for (const q of f.pts) pesa(q[0], q[1], 0.5, 0.5, 0.12); for (const k of ['predios', 'campos', 'muros']) for (const f of C[k] || []) { const q = LUGAR[f.k]; pesa(f.x, f.y, f.w, f.h, f.k === 'praca' ? 0 : k === 'campos' ? 0.35 : q && q[0] >= 70 ? 3 : 1); if (!f.set) continue; const c = tudo.get(f.set); if (!c) tudo.set(f.set, [f.x, f.y, f.x + f.w, f.y + f.h]); else { c[0] = Math.min(c[0], f.x); c[1] = Math.min(c[1], f.y); c[2] = Math.max(c[2], f.x + f.w); c[3] = Math.max(c[3], f.y + f.h); } } for (const f of C.cidades || []) if (f.raio) pesa(f.sx - f.raio, f.sy - f.raio, f.raio * 2, f.raio * 2, 3); out.sob = { m, W, A, X, Y };
    for (const f of C.cidades || []) { if (cidade && f.meu) continue; out.push({ id: 'c' + f.id, f, t: f.nome || '', x: f.raio ? f.sx : f.x, y: f.raio ? f.sy : f.y, est: 'cidade', cap: f.cap, meu: f.meu, pri: (f.meu ? 200 : 150) + (f.cap ? 40 : 0) + (f.t || 0) * 4, de: 0, r: f.r || 5, raio: f.raio, casa: f.meu ? tudo.get(f.id) : null }); }
    for (const f of C.bairros || []) out.push({ id: 'b' + f.id, f, t: f.nome || '', x: f.x, y: f.y, est: 'bairro', pri: 65, de: cidade ? 0 : 1e9, cam: 'bairros' });
    for (const k of ['predios', 'campos', 'muros', 'pontes']) for (const f of C[k] || []) { const q = LUGAR[f.k]; if (!q || !f.nome || f.est === 'ruina') continue; out.push({ id: k[0] + f.id, f, t: f.nome, x: f.x + (f.w || 1) / 2, y: f.y + (f.h || 1), h: f.h || 1, est: 'lugar', pri: q[0] + (f.t || 0) * 3, de: cidade ? q[1] : Math.max(14, q[1] + 4) }); }
    // (a layer that names its own things — nomes: how much they matter — is named here, whatever craft it is of; one that is alive, at each look: arruma)
    for (const c of Ma.camadas(J.escala)) if (c.nomes && !c.viva) for (const f of C[c.id] || []) if (f.nome) out.push(deCamada(c, f));
    const N = out.filter(q => q.t).sort((a, b) => b.pri - a.pri || (a.id < b.id ? -1 : 1)); N.sob = out.sob; return N;
  }
  const deCamada = (c, f) => { const m = f.pts ? f.pts[f.pts.length >> 1] : [f.x + (f.w || 0) / 2, f.y + (f.h || 0)]; return { id: c.id + ':' + f.id, f, t: f.n ? `${f.nome} · ${f.n}` : f.nome, x: m[0], y: m[1], est: 'lugar', pri: c.nomes, de: 0, pt: 1, cam: c.id }; };

  // ------------------------------ the surfaces ------------------------------
  // each: { tipo, asp() (width over height it wants its sheet), e(z) (points of the screen a tile takes at a nearness z), tela(x, y) (a point of the world on
  // the screen, or null), mundo(px, py) (and back), zmax(), quadro(rdt), mostra(J, L) (another sheet), larga() }. The view they serve is M.V: { x, y, z } — the
  // tile at the middle, and how near, 1 the whole sheet
  // over the whole screen: the sheet painted here, on a canvas of its own; once it is still, what is in sight is painted again as fine as the screen (the lupa)
  function naTela() {
    const D = () => R0.fundo; let folhas = [], lupa = null, meia = null, tq = 0, gen = null; /* (meia: the fine window half painted) */ const q = { tipo: 'tela' };
    const area = () => { const W = innerWidth || 1280, H = innerHeight || 720, a = R0.cima.getBoundingClientRect(), b = R0.baixo.getBoundingClientRect(); const t = (a.height > 0 ? a.bottom : 48) + 4, p = (b.height > 0 ? H - b.top : 52) + 4, m = W < 700 ? 5 : 10; return { x: m, y: t, w: Math.max(60, W - 2 * m), h: Math.max(60, H - t - p) }; }; q.area = area;
    const cabe = J => { const a = area(), k = Math.min(a.w / J.w, a.h / J.h); return { k, x: a.x + a.w / 2, y: a.y + a.h / 2 }; };
    q.asp = () => { const a = area(); return clamp(a.w / a.h, 0.42, 2.4); };
    q.e = z => cabe(M.J).k * z; q.tela = (x, y) => { const c = cabe(M.J), e = c.k * M.V.z; return [c.x + (x - M.V.x) * e, c.y + (y - M.V.y) * e]; }; q.mundo = (px, py) => { const c = cabe(M.J), e = c.k * M.V.z; return [M.V.x + (px - c.x) / e, M.V.y + (py - c.y) / e]; }; q.zmax = () => Math.max(2.5, 58 / cabe(M.J).k); q.vista = () => { const a = area(), e = cabe(M.J).k * M.V.z; return [a.w / 2 / e, a.h / 2 / e]; };
    const dpr = () => Math.min(3, window.devicePixelRatio || 1);
    const quadro2d = (w, h, cls) => { const c = document.createElement('canvas'); c.width = w; c.height = h; c.className = cls; return c; };
    const solta = f => { if (!f) return; f.c.remove(); f.c.width = f.c.height = 0; };
    // (in steps; the sheet is in the picture from the first of them: one sees it being painted)
    function* pinta(J, L, f) { const MP = Mp(), D0 = Ma.abre(L), R = yield* Ma.risque(D0); if (f.fora) return; f.R = R; f.L = L; const cx = f.c.getContext('2d'), A = MP.arte(cx, R, f.c.width); if (!f.troca) { D().appendChild(f.c); f.t0 = agora(); } while (!A.anda()) { yield; if (f.fora) return; } f.pronta = true; if (f.troca) { D().appendChild(f.c); f.t0 = -1e9; } f.c.classList.add('ok'); while (folhas[0] !== f) solta(folhas.shift()); tq = 0; if (lupa && lupa.L !== L) { solta(lupa); lupa = null; } }
    q.mostra = function (J, L, troca) { const a = area(), k = Math.min(a.w / J.w, a.h / J.h), lado = clamp(Math.round(Math.max(J.w, J.h) * k * dpr() * 1.1 / 64) * 64, 768, 2048), w = J.w >= J.h ? lado : Math.round(lado * J.w / J.h); for (const f of folhas) if (!f.pronta) f.fora = 1; folhas = folhas.filter(f => (f.fora ? (solta(f), false) : true)); solta(meia); meia = null; if (!troca) { solta(lupa); lupa = null; }
      const f = { J, L, c: quadro2d(w, Math.round(w * J.h / J.w), 'mp-folha' + (troca ? '' : ' nova')), troca }; folhas.push(f); gen = pinta(J, L, f); };
    // (the part in sight, painted over again at the points of the screen: the same drawings, the same steps, only what is there)
    function* fina(de) { const MP = Mp(), J = de.J, e = q.e(M.V.z), d = dpr(), [hx, hy] = q.vista(); const m = 1.12; let x0 = Math.max(J.x0, M.V.x - hx * m), y0 = Math.max(J.y0, M.V.y - hy * m); const x1 = Math.min(J.x0 + J.w, M.V.x + hx * m), y1 = Math.min(J.y0 + J.h, M.V.y + hy * m); const pt = Math.min(e * d, 2600 / Math.max(x1 - x0, y1 - y0)), ox = Math.floor((x0 - J.x0) * pt), oy = Math.floor((y0 - J.y0) * pt); x0 = J.x0 + ox / pt; y0 = J.y0 + oy / pt; /* (on whole points: the strips the colours are laid in leave no seam) */ const c = quadro2d(Math.max(2, Math.round((x1 - x0) * pt)), Math.max(2, Math.round((y1 - y0) * pt)), 'mp-folha lupa'); const f = { c, x0, y0, w: x1 - x0, h: y1 - y0, L: de.L, z: M.V.z }; solta(meia); meia = f; const dentro = o => { if (o.raio && o.sx !== undefined) return o.sx > x0 - 6 && o.sx < x1 + 6 && o.sy > y0 - 6 && o.sy < y1 + 6; if (o.pts) return o.pts.some(p => p[0] > x0 - 8 && p[0] < x1 + 8 && p[1] > y0 - 8 && p[1] < y1 + 8); const w = o.w || 0, h = o.h || 0; return o.x + w > x0 - 4 && o.x < x1 + 4 && o.y + h > y0 - 3 && o.y < y1 + 8; };
      const C = {}; for (const k in de.L.camadas) C[k] = de.L.camadas[k].filter(dentro); const R = Object.assign({}, de.R, { D: Object.assign({}, de.R.D, { L: Object.assign({}, de.L, { camadas: C }) }), montes: de.R.montes.filter(o => dentro({ x: J.x0 + o.x * J.w - 6, y: J.y0 + o.y * J.w - 6, w: 12, h: 12 })), arvores: de.R.arvores.filter(o => dentro({ x: J.x0 + o.x * J.w, y: J.y0 + o.y * J.w })) });
      const cx = c.getContext('2d'); cx.translate(-ox, -oy); const A = MP.arte(cx, R, J.w * pt); while (!A.anda()) yield; solta(lupa); lupa = f; meia = null; D().appendChild(c); c.classList.add('ok'); }
    const poe = (c, x0, y0, w, z) => { const [X, Y] = q.tela(x0, y0); c.style.transform = `translate(${X.toFixed(2)}px,${Y.toFixed(2)}px) scale(${(w * q.e(M.V.z) / c.width).toFixed(5)})`; if (z !== undefined) c.style.zIndex = z; };
    q.quadro = function (rdt, parada) {
      const a = folhas[folhas.length - 1]; for (const f of folhas) if (f.J === M.J || f.J.set === M.J.set) poe(f.c, f.J.x0, f.J.y0, f.J.w); if (lupa) { poe(lupa.c, lupa.x0, lupa.y0, lupa.w); lupa.c.style.opacity = M.cresce && M.cresce.tela ? 0 : 1; } if (M.cresce && M.cresce.tela) poe(M.cresce.tela, M.J.x0, M.J.y0, M.J.w);
      const t0 = agora(); const ms = U.MS; if (gen) { let r; do r = gen.next(); while (!r.done && agora() - t0 < ms); if (r.done) gen = null; }
      else if (a && a.pronta && a.R && !M.cresce) { tq = parada ? tq + rdt : 0; const e = q.e(M.V.z) * dpr(), base = a.c.width / a.J.w; const [hx, hy] = q.vista(); const serve = lupa && lupa.L === a.L && Math.abs(Math.log(lupa.z / M.V.z)) < 0.12 && M.V.x - hx > lupa.x0 - 1e-3 - (lupa.x0 <= a.J.x0 ? 99 : 0) && M.V.x + hx < lupa.x0 + lupa.w + (lupa.x0 + lupa.w >= a.J.x0 + a.J.w - 1e-3 ? 99 : 0) + 1e-3 && M.V.y - hy > lupa.y0 - 1e-3 - (lupa.y0 <= a.J.y0 ? 99 : 0) && M.V.y + hy < lupa.y0 + lupa.h + (lupa.y0 + lupa.h >= a.J.y0 + a.J.h - 1e-3 ? 99 : 0) + 1e-3; if (lupa && !serve && Math.abs(Math.log(lupa.z / M.V.z)) > 0.9) { solta(lupa); lupa = null; } if (tq > 0.16 && !serve && e > base * 1.2) { tq = 0; gen = fina(a); } }
    };
    q.pintando = () => !!gen || !folhas.length || !folhas[folhas.length - 1].pronta; q.folha = () => folhas[folhas.length - 1] || null; q.lupa = () => lupa; q.refaz = () => { if (M.L) q.mostra(M.J, M.L, true); };
    q.cresce = c => { if (c) { c.className = 'mp-folha ok cresce'; if (!c.parentNode) D().appendChild(c); } }; q.apaga = c => { if (c) { c.remove(); c.width = c.height = 0; } };
    q.pousada = () => { const t = agora(); return folhas.some(f => f.J.set === M.J.set && f.t0 !== undefined && t - f.t0 > 480); }; // (the sheet unrolled, whole)
    q.larga = () => { gen = null; for (const f of folhas) { f.fora = 1; solta(f); } folhas = []; solta(lupa); solta(meia); lupa = meia = null; }; return q;
  }
  // on the council's table: the sheet is js/mapa3d.js's, the eye is ours from when it gets there (the way to it and back is js/passeio.js's)
  function naMesa(b) {
    let F = Mp().folha(b), cam = null, P = null, v3 = null; const q = { tipo: 'mesa', b }; const J = () => M.J, W = () => innerWidth || 1280, H = () => innerHeight || 720;
    q.asp = () => F.w / F.d; const lado = (x, y) => [((x - J().x0) / J().w - 0.5) * F.w, ((y - J().y0) / J().h - 0.5) * F.d]; const casa = (a, c) => [J().x0 + (a / F.w + 0.5) * J().w, J().y0 + (c / F.d + 0.5) * J().h]; const pt = (a, y, c) => [F.c[0] + F.ex[0] * a + F.ez[0] * c, F.c[1] + y, F.c[2] + F.ex[2] * a + F.ez[2] * c];
    q.pronta = () => !!P; q.pontas = () => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(k => q.tela(J().x0 + (k[0] + 1) / 2 * J().w, J().y0 + (k[1] + 1) / 2 * J().h));
    // (the eye has come: from where it stands — the last place of its way — the view is taken)
    q.chega = function (Q) { const E = Q.E[Q.E.length - 1], A = Q.A[Q.A.length - 1], de = e => [(e[0] - F.c[0]) * F.ex[0] + (e[2] - F.c[2]) * F.ex[2], e[1] - F.c[1], (e[0] - F.c[0]) * F.ez[0] + (e[2] - F.c[2]) * F.ez[2]], e = de(E), a = de(A); P = { h: e[1], k: (e[2] - a[2]) / e[1], f: Q.F[Q.F.length - 1][0] }; const c = casa(a[0], a[2]); M.V = { x: c[0], y: c[1], z: 1 }; M.A = { x: c[0], y: c[1], z: 1 }; M.casa0 = [c[0], c[1]];
      // (a phone held upright has the sheet in a third of its height: the eye goes on down, to the capital)
      if (W() < H() * 0.8) { const s = F.cap ? casa(F.cap[0], F.cap[1]) : c; M.A = { x: s[0], y: s[1], z: q.alto() }; prende(M.A); } };
    // (how near for the sheet to take most of the height of the screen: a phone held upright)
    q.capital = () => (F.cap ? casa(F.cap[0], F.cap[1]) : null); q.alto = () => clamp(H() * 0.74 / (J().h * q.e(1)), 1, q.zmax());
    // (ult: where the eye was left, for while the sheet is looked at over the whole screen)
    let ult = null; q.pose = function (c) { cam = c; F = Mp().folha(b) || F; if (!ult || M.sup === q) { const h = P.h / M.V.z, [a, z] = lado(M.V.x, M.V.y); ult = [pt(a, h, z + h * P.k), pt(a, 0, z)]; } const [e, o] = ult; c.position.set(e[0], e[1], e[2]); c.fov = P.f; c.near = 0.05; c.far = 1600; c.updateProjectionMatrix(); c.lookAt(o[0], o[1], o[2]); c.updateMatrixWorld(true); };
    q.e = z => (P ? H() * z / (2 * P.h * Math.hypot(1, P.k) * Math.tan(P.f * Math.PI / 360)) * F.w / J().w : 5); q.zmax = () => (P ? clamp(3.2 * Mp().LARGO[clamp(G.Nobre3D ? G.Nobre3D.nivel() || 1 : 1, 1, 3)] / J().w / q.e(1), 1.5, P.h / 0.27) : 1);
    q.vista = () => { const e = q.e(M.V.z); return [W() / 2 / e, H() / 2 / e]; };
    q.tela = function (x, y) { if (!cam || !P) return null; v3 = v3 || cam.position.clone(); const [a, c] = lado(x, y), p = pt(a, 0.004, c); v3.set(p[0], p[1], p[2]).project(cam); if (v3.z > 1) return null; return [(v3.x + 1) / 2 * W(), (1 - v3.y) / 2 * H()]; };
    q.mundo = function (px, py) { if (!cam || !P) return null; v3 = v3 || cam.position.clone(); v3.set(px / W() * 2 - 1, 1 - py / H() * 2, 0.5).unproject(cam).sub(cam.position); if (v3.y > -1e-6) return null; const t = (F.c[1] + 0.004 - cam.position.y) / v3.y, X = cam.position.x + v3.x * t - F.c[0], Z = cam.position.z + v3.z * t - F.c[2]; return casa(X * F.ex[0] + Z * F.ex[2], X * F.ez[0] + Z * F.ez[2]); };
    q.mostra = (J, L, troca) => { if (J.set || troca) Mp().mostra(b, J.set ? J : null, L); else Mp().mostra(b, null); }; q.pintando = () => Mp().pintando(b); q.refaz = () => { }; q.pousada = () => { const o = Mp().segunda && Mp().segunda(b); return !o || (M.set ? o.aberta(M.set) : !o.malha()); }; q.quadro = () => { Mp().olhada = b.id; };
    q.cresce = c => { if (c) Mp().cobre(b, c); }; q.apaga = c => { Mp().cobre(b, null); if (c) c.width = c.height = 0; }; q.larga = () => { if (Mp().olhada === b.id) Mp().olhada = 0; Mp().mostra(b, null); }; return q;
  }
  U.MS = 7; // (ms of painting a frame, over the whole screen: nothing else is asked of the picture meanwhile)

  // ------------------------------ open, go in, go back, shut ------------------------------
  // o: { b } the council's table of a building the body is in; { fid, set } a people's realm, or the plan of a town of its own. longo: the eye takes its
  // long way over the sheet (the tour's first sight). False where there is nothing to show
  U.abre = function (o) {
    if (!G.S || !o) return false; if (M) larga(); const b = o.b ? (o.b.id ? o.b : G.S.buildings.get(o.b)) : null; const f = b ? G.Fac.ofSet(b.set) : o.fid ? G.Fac.get(o.fid) : o.set ? G.Fac.ofSet(o.set.id || o.set) : null; if (!f || !Ma.reino(f.id, 1.4)) return false; const set = o.set ? o.set.id || o.set : 0; if (set && !Ma.temPlanta(f.id, set)) return false;
    const mesa = !!(b && inc() && !o.tela && Mp().folha(b)); monta(); const dentro = inc(); if (dentro) G.IncUI.closeAll(); // (the other sheets first: it is this one's closer too)
    M = { fid: f.id, set: 0, b, inc: dentro, sup: null, J: null, L: null, V: { x: 0, y: 0, z: 1 }, A: { x: 0, y: 0, z: 1 }, liga: { bairros: true, rotas: false, tropas: true }, vivas: {}, mesa: null, op: 0, fer: 'olhar', sel: null, nomes: [], vistos: new Map(), sujo: 1, t: 0, tSig: 0, tVivas: 9, gen: null, de: set || 0, livre: !mesa, dedos: new Map(), cresce: null, sig: '' };
    M.sup = mesa ? naMesa(b) : naTela(); R0.raiz.className = 'mp-raiz ' + (mesa ? 'mesa' : 'tela') + (dentro ? ' inc' : ''); poe(true);
    if (dentro) { G.Modes.setPanel('mapa'); G.Input3D.free(); G.Modes.toma = acao; const r = G.IncUI.root && G.IncUI.root(); if (r && r.classList) r.classList.add('mp-on'); } else window.addEventListener('keydown', tecla, true);
    if (mesa && !G.Passeio.sobe(b, !o.longo)) { larga(); return false; }
    if (!leva(set)) { larga(); return false; } barras(); if (!dentro) laco(); return true;
  };
  U.aberto = () => M; U.agora = () => M && M.fer;
  // to another sheet: the plan of a town (set), or the realm (0)
  // (a phone held upright: a sheet lying on the table, shown whole, is a strip across the screen — the eye goes to as tall as the sheet is, over the town)
  function emPe(c) { if (M.sup.tipo !== 'mesa' || !((innerWidth || 1280) < (innerHeight || 720) * 0.8)) return; const g = c ? [c.cx, c.cy] : M.sup.capital(); if (g) { M.A.x = g[0]; M.A.y = g[1]; } M.A.z = M.sup.alto(); }
  function leva(set, como) {
    const asp = M.sup.asp(), J = set ? Ma.cidade(set, asp, M.fid) : Ma.reino(M.fid, asp); if (!J) return false; para(); const ant = M.J, c = set ? G.S.settlements.get(set) : null; if (ant && !set && M.set) M.volta = M.set; M.set = set || 0; M.J = J; M.L = null; M.nomes = []; M.vistos.clear(); M.sel = null; M.volta = 0;
    const no = M.casa0 && M.sup.tipo === 'mesa' && !ant ? M.casa0 : [J.x0 + J.w / 2, J.y0 + J.h / 2]; if (M.sup.tipo === 'mesa' && ant) no[1] = J.y0 + J.h * 0.48; M.V = { x: no[0], y: no[1], z: como === 'perto' ? 1.12 : 1 }; M.A = { x: no[0], y: no[1], z: 1 }; if (c || ant) emPe(c); prende(M.A); if (M.sup.tipo === 'mesa') prende(M.V);
    const pr = !set && M.sup.tipo === 'mesa' && Mp().leitura ? Mp().leitura(M.b) : null; M.sigDe = pr ? pr.sig : ''; M.vivas = {}; M.tVivas = 9; M.op = 0; M.gen = pr ? (function* () { M.J = pr.J; return pr.L; })() : Ma.lendo(J); if (c && G.Audio && como) G.Audio.play('click'); ficha(); barras(); M.sujo = 1; return true;
  }
  U.vai = set => (M ? leva(set, set ? 'perto' : 'longe') : false);
  // one step back: the growth stopped, the card shut, the plan rolled away, the map left
  U.volta = function () { if (!M) return; if (M.cresce) { para(); return; } if (M.sel) { M.sel = null; ficha(); M.sujo = 1; return; } if (M.set && !M.de) { leva(0, 'longe'); return; } if (M.mesa) { inteira(false); return; } U.fecha(); };
  // the sheet of the table looked at over the whole screen, and back to the table: the eye waits where it was
  function inteira(on) { if (!M || !M.livre || !!M.mesa === on || (on && M.sup.tipo !== 'mesa')) return; para(); if (on) { M.mesa = M.sup; M.sup = naTela(); } else { M.sup.larga(); M.sup = M.mesa; M.mesa = null; } R0.raiz.className = 'mp-raiz ' + (on ? 'tela' : 'mesa') + (M.inc ? ' inc' : ''); leva(M.set); }
  U.inteira = inteira; const naSala = () => (M.mesa || M.sup).tipo === 'mesa';
  U.fecha = function () { if (!M) return; if (naSala() && G.Passeio.filmando() && G.Passeio.filmando().mapa) G.Passeio.filme(false); larga(); };
  function larga() {
    if (!M) return; const m = M; para(); m.sup.larga(); if (m.mesa) m.mesa.larga(); M = null; poe(false); if (m.inc) { if (G.Modes.toma === acao) G.Modes.toma = null; const r = G.IncUI.root && G.IncUI.root(); if (r && r.classList) r.classList.remove('mp-on'); if (G.Modes.panelIs('mapa')) G.Modes.setPanel(null); } else window.removeEventListener('keydown', tecla, true);
    if (R0) { R0.marcas.width = R0.marcas.height = 1; R0.fundo.innerHTML = ''; }
  }
  U.larga = larga;

  // ------------------------------ the view ------------------------------
  // inside the sheet: as far as the picture's edge gets to the sheet's, and a little of the table past it (folga: how much of the way past is let while a finger pulls)
  function prende(A, folga) { const J = M.J; if (!J) return; const zm = M.sup.zmax(); A.z = clamp(A.z, folga ? 0.86 : 1, folga ? zm * 1.12 : zm); const V = M.V, z = V.z; V.z = A.z; const [hx, hy] = M.sup.vista(); V.z = z; const eixo = (v, a, l, h) => { const p = Math.min(h, l / 2) * 0.12, m = a + l / 2, r = Math.max(0, l / 2 - h) + (h < l / 2 ? p : 0); const c = clamp(v, m - r, m + r); return folga ? c + (v - c) * 0.35 : c; }; if (M.sup.tipo === 'mesa' && A.z < 1.02 && !folga && M.casa0) { const larg = hx < J.w / 2; A.x = larg ? eixo(A.x, J.x0, J.w, hx) : J.x0 + J.w / 2; A.y = M.casa0[1]; return; } A.x = eixo(A.x, J.x0, J.w, hx); A.y = eixo(A.y, J.y0, J.h, hy); }
  function chega(k, px, py) { const A = M.A, z0 = A.z; const c = px === undefined ? null : M.sup.mundo(px, py); A.z = clamp(A.z * k, 0.9, M.sup.zmax() * 1.05); if (c) { const r = z0 / A.z; A.x = c[0] + (A.x - c[0]) * r; A.y = c[1] + (A.y - c[1]) * r; } prende(A); M.sujo = 1; }
  U.chega = (k, px, py) => { if (M && M.livre) { para(); chega(k, px, py); } };
  U.olha = (x, y, z) => { if (!M) return; M.A.x = x; M.A.y = y; if (z) M.A.z = z; prende(M.A); M.sujo = 1; };
  function arrasta(dx, dy) { const e = M.sup.e(M.A.z); M.A.x -= dx / e; M.A.y -= dy / e; prende(M.A, 1); M.V.x = M.A.x; M.V.y = M.A.y; M.sujo = 1; }

  // ------------------------------ the fingers, the mouse, the keys ------------------------------
  function toque(px, py) {
    if (!M) return; if (!M.livre) { G.Passeio.apressa(); return; } if (M.cresce) { para(); return; } const p = M.sup.mundo(px, py); if (!p || !M.L) return; const e = M.sup.e(M.V.z), J = M.J, F = acha(p[0], p[1], 12 / e, e); const T = FER.get(M.fer); if (T && T.toque && T.toque(J, p[0], p[1], F) === true) { M.sujo = 1; return; }
    const f = F[0] || null; if (f && M.sel && M.sel.id === f.id && M.sel.c === f.c && f.k === 'cidade' && !J.set && Ma.temPlanta(M.fid, f.id)) { leva(f.id, 'perto'); return; } M.sel = f; if (G.Audio) G.Audio.play('click'); ficha(); M.sujo = 1;
  }
  U.toque = toque;
  // (what is meant by a touch: on the realm seen whole the towns before their houses; then by the order each layer has — Ma.camada, toque)
  function acha(x, y, r, e) { const longe = !M.J.set && (M.V.z < 1.6 || e < 16), p = f => (longe && f.k === 'cidade' ? 0.5 : Ma.toque(f.c, f)); return Ma.em(M.L, x, y, r).concat(Ma.em({ camadas: M.vivas }, x, y, r * 1.6)).filter(f => f.c !== 'arvores' && f.c !== 'ruas' && f.c !== 'barcos' && (M.liga[f.c] !== false || !(f.c in M.liga))).map((f, i) => [p(f), i, f]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(q => q[2]); }
  function dedo(e) {
    if (!M) return; e.preventDefault(); e.stopPropagation(); const D = M.dedos, T = FER.get(M.fer);
    if (e.type === 'pointerdown') { if (e.button > 0) return; if (e.target.setPointerCapture) e.target.setPointerCapture(e.pointerId); D.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: agora(), anda: D.size > 0 }); if (D.size > 1) for (const d of D.values()) d.anda = true; return; }
    const d = D.get(e.pointerId); if (!d) { if (e.type === 'pointermove' && M.L && e.pointerType === 'mouse') { M.sobre = [e.clientX, e.clientY]; M.tSobre = 0.06; } return; }
    if (e.type === 'pointermove') { const dx = e.clientX - d.x, dy = e.clientY - d.y; if (!d.anda && Math.hypot(e.clientX - d.x0, e.clientY - d.y0) > (e.pointerType === 'mouse' ? 4 : 9)) { d.anda = true; if (M.cresce) para(); if (T && T.arrasta && M.livre) { const p = M.sup.mundo(d.x0, d.y0); d.dela = !!p && T.arrasta(M.J, p[0], p[1], 'comeca') === true; } } if (!d.anda || !M.livre) { d.x = e.clientX; d.y = e.clientY; return; }
      if (d.dela) { const p = M.sup.mundo(e.clientX, e.clientY); if (p) T.arrasta(M.J, p[0], p[1], 'anda'); M.sujo = 1; } else if (D.size === 1) arrasta(dx, dy);
      else { const o = [...D.entries()].find(k => k[0] !== e.pointerId); if (o) { const a = Math.hypot(d.x - o[1].x, d.y - o[1].y), c = Math.hypot(e.clientX - o[1].x, e.clientY - o[1].y); arrasta(dx / 2, dy / 2); if (a > 12 && c > 12) { chega(c / a, (e.clientX + o[1].x) / 2, (e.clientY + o[1].y) / 2); M.V.z = M.A.z; M.V.x = M.A.x; M.V.y = M.A.y; } } }
      d.x = e.clientX; d.y = e.clientY; return; }
    D.delete(e.pointerId); if (d.dela) { const p = M.sup.mundo(e.clientX, e.clientY); if (T.solta && p) T.solta(M.J, p[0], p[1]); M.sujo = 1; } else if (!d.anda && e.type === 'pointerup' && agora() - d.t < 900) toque(e.clientX, e.clientY); if (M && !D.size) prende(M.A); if (M) M.sujo = 1;
  }
  function roda(e) { if (!M) return; e.preventDefault(); e.stopPropagation(); if (!M.livre) { G.Passeio.apressa(); return; } para(); chega(Math.exp(-clamp(e.deltaY * (e.deltaMode ? 30 : 1), -240, 240) * 0.0022), e.clientX, e.clientY); }
  // the actions while it is open (the body's screen: js/modes.js hands them here first — Modes.toma); true, always: the hands are on the map
  function acao(a) {
    if (!M) return false; if (a === 'menu' || a === 'esquivar' || a === 'interagir' || a === 'passeioMapa') { if (!M.livre) U.fecha(); else U.volta(); return true; } if (!M.livre) { G.Passeio.apressa(); return true; }
    if (a === 'pular') { M.mira = 1; toque((innerWidth || 1280) / 2, (innerHeight || 720) / 2); return true; } if (a === 'mapaPerto') U.chega(1.4); else if (a === 'mapaLonge') U.chega(1 / 1.4); return true;
  }
  U.acao = acao;
  // (from the god's view: the same actions, by the same keys — nothing of the god's own shortcuts goes by while a sheet covers the world)
  const SETA = { frente: [0, -1], tras: [0, 1], esquerda: [-1, 0], direita: [1, 0] }; function tecla(e) { if (!M || M.inc || e.key === 'F5' || e.key === 'F12' || e.key === 'F2') return; e.stopImmediatePropagation(); const a = G.Input3D.actionOf((e.key || '').toLowerCase()); if (!a) return; e.preventDefault(); if (SETA[a]) { para(); const k = 60 / M.sup.e(M.A.z); M.A.x += SETA[a][0] * k; M.A.y += SETA[a][1] * k; prende(M.A); M.sujo = 1; return; } acao(a); }
  // (held: the arrows and the stick move, the triggers come near)
  function segura(rdt) { if (!M.inc || !M.livre) return; const a = G.Input3D.axes(), p = G.Input3D.pad(); if (a.mx || a.mz) { para(); const k = 620 * rdt / M.sup.e(M.A.z); M.A.x += a.mx * k; M.A.y -= a.mz * k; prende(M.A); M.sujo = 1; } if (p && (p.held[6] || p.held[7])) chega(Math.exp((p.held[7] ? 1 : -1) * rdt * 1.6)); if (p && G.Input3D.device === 'pad') { if (!M.mira) M.sujo = 1; M.mira = 1; } else if (G.Input3D.device === 'touch') M.mira = 0; }

  // ------------------------------ the marks over the sheet ------------------------------
  const TINTA = '#2c1a0c', CLARO = 'rgba(255,245,218,.9)';
  function lapis(cx) {
    const t = (x, y) => M.sup.tela(x, y); const caminho = pts => { let on = false; cx.beginPath(); for (const p of pts) { const q = t(p[0], p[1]); if (!q) { on = false; continue; } if (on) cx.lineTo(q[0], q[1]); else cx.moveTo(q[0], q[1]); on = true; } };
    return { linha(pts, o) { o = o || {}; cx.lineJoin = cx.lineCap = 'round'; caminho(pts); cx.setLineDash([]); cx.strokeStyle = 'rgba(255,245,218,.75)'; cx.lineWidth = (o.larg || 2.6) + 3; cx.stroke(); caminho(pts); if (o.traco) cx.setLineDash(o.traco); cx.strokeStyle = o.cor || '#a3341f'; cx.lineWidth = o.larg || 2.6; cx.stroke(); cx.setLineDash([]); },
      ponto(x, y, o) { o = o || {}; const q = t(x, y); if (!q) return; cx.beginPath(); cx.arc(q[0], q[1], o.r || 5, 0, 7); cx.fillStyle = o.cor || '#a3341f'; cx.fill(); cx.lineWidth = 2; cx.strokeStyle = CLARO; cx.stroke(); },
      // (tiles [x, y] of the world: washed in a colour, their outer edge drawn)
      zona(casas, o) { o = o || {}; const S = new Set(casas.map(c => c[0] + ',' + c[1])), l = o.lado || 1; cx.beginPath(); for (const [x, y] of casas) { const a = t(x, y), b = t(x + l, y), c = t(x + l, y + l), d = t(x, y + l); if (!a || !b || !c || !d) continue; cx.moveTo(a[0], a[1]); cx.lineTo(b[0], b[1]); cx.lineTo(c[0], c[1]); cx.lineTo(d[0], d[1]); cx.closePath(); } cx.globalAlpha = o.a || 0.16; cx.fillStyle = o.cor || '#7a4a1c'; cx.fill(); cx.globalAlpha = 1; cx.beginPath(); for (const [x, y] of casas) { const v = (a, b, c, d) => { const p = t(a, b), q = t(c, d); if (p && q) { cx.moveTo(p[0], p[1]); cx.lineTo(q[0], q[1]); } }; if (!S.has(x + ',' + (y - l))) v(x, y, x + l, y); if (!S.has(x + ',' + (y + l))) v(x, y + l, x + l, y + l); if (!S.has((x - l) + ',' + y)) v(x, y, x, y + l); if (!S.has((x + l) + ',' + y)) v(x + l, y, x + l, y + l); } cx.strokeStyle = o.cor || '#7a4a1c'; cx.globalAlpha = 0.55; cx.lineWidth = 1.4; cx.setLineDash([5, 4]); cx.stroke(); cx.setLineDash([]); cx.globalAlpha = 1; },
      bandeira(x, y, o) { o = o || {}; const q = t(x, y); if (!q) return; const [X, Y] = q; cx.lineJoin = 'round'; cx.beginPath(); cx.ellipse(X, Y, 7, 3.4, 0, 0, 7); cx.fillStyle = 'rgba(30,16,6,.4)'; cx.fill(); cx.beginPath(); cx.moveTo(X, Y); cx.lineTo(X, Y - 27); cx.strokeStyle = CLARO; cx.lineWidth = 5; cx.stroke(); cx.strokeStyle = TINTA; cx.lineWidth = 2.2; cx.stroke(); cx.beginPath(); cx.moveTo(X, Y - 27); cx.lineTo(X + 21, Y - 21); cx.lineTo(X, Y - 14); cx.closePath(); cx.strokeStyle = CLARO; cx.lineWidth = 4; cx.stroke(); cx.fillStyle = o.cor || '#a3341f'; cx.fill(); cx.strokeStyle = TINTA; cx.lineWidth = 1.4; cx.stroke(); } };
  }
  U.camada('rotas', (p, F) => { for (const f of F) p.linha(f.pts, f.sinal === 'mar' ? { cor: '#1f5f86', larg: 2.6, traco: [2, 7] } : { cor: '#9a3a1c', larg: 2.6, traco: [9, 6] }); });
  U.camada('bairros', (p, F, J) => { if (J.escala !== 'cidade') return; const C = ['#8a3b1e', '#2f6a5a', '#7a5a14', '#5a3f7a', '#2e5f8a', '#8a2f55', '#4f6a24']; F.forEach((f, i) => { if (f.casas && f.casas.length) p.zona(f.casas, { lado: f.lado || 6, cor: C[i % C.length], a: 0.1 }); }); });
  U.camada('tropas', (p, F) => { if (naSala() && !M.mesa && !M.set) return; for (const f of F) p.bandeira(f.x, f.y, { cor: f.cor, n: f.n }); }); // (on the table's realm the pieces themselves stand there)

  const FONTE = q => (q.est === 'cidade' ? `${q.cap ? 700 : 600} ${q.cap ? 19 : q.meu ? 16.5 : 14.5}px Cinzel, Georgia, serif` : q.est === 'bairro' ? '700 12px Nunito, system-ui, sans-serif' : q.est === 'eu' ? '800 13px Nunito, system-ui, sans-serif' : `800 ${q.pri > 70 ? 13.5 : 12.5}px Nunito, system-ui, sans-serif`); U.MINIMO = 12; // (points: no word of the map under it)
  // the signs beside the names of the places one looks for, the same for all the peoples: the crown of who governs, the scales of the market, the anchor, the mug
  const SINAL = { palacio: 'coroa', mercado: 'balanca', feira: 'balanca', doca: 'ancora', taverna: 'caneca' }, LS = 17; const sinalDe = q => (q.f && q.est === 'lugar' && q.f.est !== 'obra' ? SINAL[q.f.k] : '') || '';
  const RISCO = {
    coroa(c) { c.moveTo(-6, 5); c.lineTo(-7, -4); c.lineTo(-3, 0); c.lineTo(0, -6); c.lineTo(3, 0); c.lineTo(7, -4); c.lineTo(6, 5); c.closePath(); }, balanca(c) { c.moveTo(0, -6); c.lineTo(0, 6); c.moveTo(-3, 6); c.lineTo(3, 6); c.moveTo(-6, -4); c.lineTo(6, -4); c.moveTo(-8, 1); c.lineTo(-6, -4); c.lineTo(-3.5, 1); c.closePath(); c.moveTo(3.5, 1); c.lineTo(6, -4); c.lineTo(8, 1); c.closePath(); },
    ancora(c) { c.moveTo(1.8, -5); c.arc(0, -5, 1.8, 0, 7); c.moveTo(0, -3); c.lineTo(0, 6); c.moveTo(-3, -1); c.lineTo(3, -1); c.moveTo(-6, 1.5); c.quadraticCurveTo(-5, 6, 0, 6); c.quadraticCurveTo(5, 6, 6, 1.5); }, caneca(c) { c.moveTo(-5, -5); c.lineTo(3, -5); c.lineTo(3, 6); c.lineTo(-5, 6); c.closePath(); c.moveTo(3, -2); c.quadraticCurveTo(7.5, -2, 7, 1); c.quadraticCurveTo(6.6, 3.6, 3, 3.4); c.moveTo(-2.4, -2); c.lineTo(-2.4, 3.4); c.moveTo(0.4, -2); c.lineTo(0.4, 3.4); } };
  function sinal(cx, k, x, y) { cx.save(); cx.translate(x, y); cx.lineJoin = cx.lineCap = 'round'; cx.beginPath(); RISCO[k](cx); cx.strokeStyle = CLARO; cx.lineWidth = 4.6; cx.stroke(); if (k === 'coroa') { cx.fillStyle = '#a3341f'; cx.fill(); } cx.strokeStyle = TINTA; cx.lineWidth = 1.5; cx.stroke(); cx.restore(); }
  const ESP = 2.6; const texto = q => (q.est === 'bairro' ? q.t.toUpperCase() : q.t); const medidas = new Map();
  function mede(cx, q) { const k = FONTE(q) + '|' + texto(q); let m = medidas.get(k); if (m === undefined) { cx.font = FONTE(q); m = cx.measureText(texto(q)).width + (q.est === 'bairro' ? ESP * texto(q).length : 0); if (medidas.size > 2000) medidas.clear(); medidas.set(k, m); } return m; }
  const cruza = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
  // the names that fit, the ones that matter first, none over another nor under the screen's own: a list of { q, r: [x0, y0, x1, y1] }
  function arruma(cx) {
    const e = M.sup.e(M.V.z), W = innerWidth || 1280, H = innerHeight || 720, B = [], out = [], ja = new Map(); const poeCaixa = el => { if (!el || el.classList.contains('hidden')) return; const r = el.getBoundingClientRect(); if (r.width > 0 && r.height > 0) B.push([r.left - 2, r.top - 2, r.right + 2, r.bottom + 2]); }; for (const el of [R0.cima, R0.baixo, R0.ficha, R0.lado, R0.dia]) poeCaixa(el);
    const J = M.J, mo = J.w * Ma.MOLDURA, q0 = M.sup.tela(J.x0 + mo, J.y0 + mo), q1 = M.sup.tela(J.x0 + J.w - mo, J.y0 + J.h - mo), q2 = M.sup.tela(J.x0 + mo, J.y0 + J.h - mo), q3 = M.sup.tela(J.x0 + J.w - mo, J.y0 + mo); // (the frame is the paper's: no name on it)
    const fm = [q0, q1, q2, q3].some(p => !p) ? [4, 4, W - 4, H - 4] : [Math.max(4, Math.min(q0[0], q2[0])), Math.max(4, Math.max(q0[1], q3[1])), Math.min(W - 4, Math.max(q1[0], q3[0])), Math.min(H - 4, Math.min(q1[1], q2[1]))];
    const L = []; const eu = M.eu; if (eu) { const p = M.sup.tela(eu[0], eu[1]); if (p) { B.push([p[0] - 9, p[1] - 27, p[0] + 9, p[1] + 3]); L.push({ id: 'eu', t: 'Você', x: eu[0], y: eu[1], est: 'eu', pri: 300, de: 0, alto: 27, pt: 1 }); } }
    for (const c of Ma.camadas(J.escala)) if (c.viva && M.liga[c.id] !== false) for (const f of M.vivas[c.id] || []) { const p = f.x !== undefined && M.sup.tela(f.x, f.y); if (p) B.push([p[0] - 6, p[1] - 28, p[0] + 22, p[1] + 4]); if (c.nomes && f.nome) L.push(deCamada(c, f)); }
    const cand = L.concat(M.nomes.filter(q => (e >= q.de || (M.sel && M.sel === q.f)) && !(q.cam && M.liga[q.cam] === false))); if (M.sel) cand.sort((a, b) => (b.f === M.sel) - (a.f === M.sel) || 0); let n = 0; const max = W < 700 ? 26 : 60;
    // (the ones already there keep their place against others as good: names do not dance as the sheet goes by)
    const D = cand.map((q, i) => [q, i, q.pri + (M.vistos.has(q.id) ? 6 : 0) + (M.sel && q.f === M.sel ? 1000 : 0)]).sort((a, b) => b[2] - a[2] || a[1] - b[1]);
    // (how much of the town a name there would cover: from nothing to 3, over the tiles under it)
    const S = M.nomes.sob, tapa = b => { if (!S) return 0; const p = M.sup.mundo(b[0], b[1]), r = M.sup.mundo(b[2], b[3]); if (!p || !r) return 0; const x0 = Math.floor(p[0] - S.X), y0 = Math.floor(p[1] - S.Y), x1 = Math.floor(r[0] - S.X), y1 = Math.floor(r[1] - S.Y); let t = 0, c = 0; for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { c++; if (x >= 0 && y >= 0 && x < S.W && y < S.A) t += S.m[y * S.W + x]; } return c ? t / c : 0; };
    const OC = D.filter(d => d[0].est === 'cidade').map(d => [d[0], M.sup.tela(d[0].x, d[0].y)]).filter(d => d[1]); // (a town's name not at the foot of another town)
    for (const [q] of D) { if (n >= max) break; const p = M.sup.tela(q.x, q.y); if (!p || p[0] < -40 || p[0] > W + 40 || p[1] < 0 || p[1] > H + 30) continue; const w = mede(cx, q) + 8 + (sinalDe(q) ? LS : 0), h = q.est === 'cidade' ? 22 : 17, lote = (q.h || 0) * e, l = ((q.f && q.f.w) || 1) * e / 2, bairro = q.est === 'bairro', sel = M.sel && q.f === M.sel; let c;
      if (bairro) { c = [[0, 0]]; for (const y of [0, 22, -22, 44, -44, 66, -66]) for (const x of [0, 50, -50, 100, -100]) if (x || y) c.push([x, y]); c = c.map(o => [p[0] + o[0], p[1] + o[1]]); }
      else if (q.est === 'cidade') { let x0 = p[0], y0 = p[1], x1 = x0, y1 = y0; if (q.casa) { const a = M.sup.tela(q.casa[0], q.casa[1]), b = M.sup.tela(q.casa[2], q.casa[3]); if (a && b) { x0 = a[0]; y0 = a[1]; x1 = b[0]; y1 = b[1]; } } else { const r = q.raio ? q.raio * e : 9; x0 -= r; x1 += r; y0 -= r; y1 += r; } const mx = (x0 + x1) / 2, my = (y0 + y1) / 2; c = [[mx, y1 + 13], [mx, y0 - 14], [x1 + w / 2 + 3, my], [x0 - w / 2 - 3, my]]; if (q.casa) c.push([p[0], p[1] + 14], [p[0], y1 + 13], [p[0], y0 - 14], [p[0], p[1] + 40], [p[0] - w / 2, p[1] + 14], [p[0] + w / 2, p[1] + 14]); }
      else if (q.pt) c = [[p[0], p[1] + 13], [p[0] + w / 2 + 14, p[1] - 12], [p[0] - w / 2 - 12, p[1] - 12]]; else { c = [[p[0], p[1] + (sel ? 15 : 9)], [p[0], p[1] - lote * 1.04 - 8], [p[0] + l + w / 2 + 2, p[1] - lote * 0.5], [p[0] - l - w / 2 - 2, p[1] - lote * 0.5], [p[0] - l + w / 2, p[1] + 9], [p[0] + l - w / 2, p[1] + 9]]; if (q.f.k === 'praca' && lote > 24) c.unshift([p[0], p[1] - lote / 2]); }
      const v = M.vistos.get(q.id), g = ja.get(q.t); if (g && g.some(o => Math.hypot(o[0] - p[0], o[1] - p[1]) < 190)) continue;
      // (each place by what it would cover and how far down the list it is; the one it had, a little better than as good. A quarter's name only on open ground: it has no point of its own)
      let bom = null, nota = bairro ? 0.5 : 1e9; for (let i = 0; i < c.length; i++) { const [x, y] = c[i], b = [x - w / 2, y - h / 2, x + w / 2, y + h / 2]; if (b[0] < fm[0] || b[2] > fm[2] || b[1] < fm[1] || b[3] > fm[3] || B.some(o => cruza(o, b))) continue; const t = tapa(b) + (q.est === 'cidade' && OC.some(o => o[0] !== q && Math.abs(o[1][0] - x) < w / 2 + 14 && Math.abs(o[1][1] - y) < 62) ? 0.7 : 0) + i * (bairro ? 0.004 : 0.09) - (v && v.onde === i ? 0.35 : 0) - (sel ? 1 : 0); if (t < nota) { nota = t; bom = { q, r: b, x, y, onde: i }; } }
      if (!bom) continue; B.push(bom.r); out.push(bom); if (g) g.push(p); else ja.set(q.t, [p]); n++; }
    return out;
  }
  function escreve(cx, o, a) { const q = o.q, bairro = q.est === 'bairro'; cx.font = FONTE(q); cx.textAlign = bairro ? 'left' : 'center'; cx.textBaseline = 'middle'; const t = texto(q); cx.globalAlpha = a * (bairro ? 0.82 : 1); cx.lineJoin = 'round'; cx.strokeStyle = CLARO; cx.lineWidth = q.est === 'cidade' ? 4.6 : 4; cx.fillStyle = q.est === 'eu' ? '#8a1f12' : bairro ? '#5b3a1c' : q.est === 'cidade' && !q.meu ? '#4a3626' : TINTA; if (bairro) { let x = o.r[0] + 4 + ESP / 2; const L = [...t]; const X = L.map(c => { const r = x; x += cx.measureText(c).width + ESP; return r; }); L.forEach((c, i) => cx.strokeText(c, X[i], o.y)); L.forEach((c, i) => cx.fillText(c, X[i], o.y)); } else { const k = sinalDe(q), x = o.x + (k ? LS / 2 : 0); if (k) sinal(cx, k, o.r[0] + 4 + LS / 2 - 1, o.y); cx.strokeText(t, x, o.y); cx.fillText(t, x, o.y); } cx.globalAlpha = 1; }
  // the ring round what was touched: its lot, a little over it; a line, the line itself
  function anel(cx, f, p) { const t = M.sup.tela, k = 0.5 + 0.5 * Math.sin(M.t * 3.4); const risca = () => { cx.lineJoin = 'round'; cx.strokeStyle = 'rgba(40,20,6,.75)'; cx.lineWidth = 6; cx.stroke(); cx.strokeStyle = `rgb(255,${Math.round(206 + 26 * k)},${Math.round(96 + 60 * k)})`; cx.lineWidth = 3; cx.stroke(); }; if (f.pts) { p.linha(f.pts, { cor: '#c4561e', larg: 4.4 }); return; } if (f.casas && f.casas.length) { p.zona(f.casas, { lado: f.lado || 6, cor: '#c4561e', a: 0.24 }); return; }
    if (f.w) { const m = 0.28, a = t(f.x - m, f.y - m), b = t(f.x + f.w + m, f.y - m), c = t(f.x + f.w + m, f.y + f.h + m), d = t(f.x - m, f.y + f.h + m); if (!a || !b || !c || !d) return; const r = Math.min(9, Math.abs(b[0] - a[0]) * 0.2), P = [a, b, c, d]; cx.beginPath(); for (let i = 0; i < 4; i++) { const u = P[i], v = P[(i + 1) % 4], w = P[(i + 3) % 4], l = Math.hypot(v[0] - u[0], v[1] - u[1]) || 1, n = Math.hypot(w[0] - u[0], w[1] - u[1]) || 1; const s = [u[0] + (w[0] - u[0]) / n * r, u[1] + (w[1] - u[1]) / n * r], z = [u[0] + (v[0] - u[0]) / l * r, u[1] + (v[1] - u[1]) / l * r]; if (i) cx.lineTo(s[0], s[1]); else cx.moveTo(s[0], s[1]); cx.quadraticCurveTo(u[0], u[1], z[0], z[1]); } cx.closePath(); risca(); return; }
    const c = f.raio ? t(f.sx, f.sy) : t(f.x, f.y); if (!c) return; const e = M.sup.e(M.V.z), r = f.raio ? f.raio * e * 1.15 : f.k === 'cidade' ? clamp((f.meu ? (f.r || 5) * 0.7 : 2.8) * e, 16, 130) : 15; cx.beginPath(); cx.ellipse(c[0], c[1], r, r * 0.92, 0, 0, 7); risca(); }
  function pino(cx) { const p = M.eu && M.sup.tela(M.eu[0], M.eu[1]); if (!p) return; const [x, y] = p; cx.beginPath(); cx.ellipse(x, y, 5, 2.4, 0, 0, 7); cx.fillStyle = 'rgba(30,16,6,.45)'; cx.fill(); cx.beginPath(); cx.moveTo(x, y); cx.bezierCurveTo(x - 4, y - 8, x - 9, y - 11, x - 9, y - 17); cx.arc(x, y - 17, 9, Math.PI, 0); cx.bezierCurveTo(x + 9, y - 11, x + 4, y - 8, x, y); cx.closePath(); cx.lineWidth = 4; cx.strokeStyle = CLARO; cx.stroke(); cx.fillStyle = '#b3261a'; cx.fill(); cx.lineWidth = 1.3; cx.strokeStyle = '#4a0f08'; cx.stroke(); cx.beginPath(); cx.arc(x, y - 17, 3.4, 0, 7); cx.fillStyle = '#fff3d6'; cx.fill(); }
  function marca(rdt) {
    const c = R0.marcas, W = innerWidth || 1280, H = innerHeight || 720, d = Math.min(2, window.devicePixelRatio || 1); const cx = c.getContext('2d'); if (c.width !== Math.round(W * d) || c.height !== Math.round(H * d)) { c.width = Math.round(W * d); c.height = Math.round(H * d); M.sujo = 1; } if (!M.sujo && !M.sel && !M.some) return; cx.setTransform(d, 0, 0, d, 0, 0); cx.clearRect(0, 0, W, H); if (!M.L || !M.livre) return; M.sujo = 0; const p = lapis(cx), C = M.L.camadas;
    if (!M.cresce) { cx.save(); recorta(cx); for (const q of Ma.camadas(M.J.escala)) { const f = MARCAS.get(q.id); if (!f || M.liga[q.id] === false) continue; const F = (q.viva ? M.vivas : C)[q.id] || []; if (F.length || !C[q.id]) f(p, F, M.J); } for (const [id, f] of MARCAS) if (!Ma.CAMADAS.has(id) && M.liga[id] !== false) f(p, [], M.J); if (M.sel) anel(cx, M.sel, p); cx.restore(); pino(cx); }
    const N = M.cresce ? [] : arruma(cx); M.postos = N; const novo = new Map(); M.some = 0; for (const o of N) { const v = M.vistos.get(o.q.id); const a = Math.min(1, (v ? v.a : 0) + rdt * 6); if (a < 1) M.some = 1; novo.set(o.q.id, { a, onde: o.onde }); escreve(cx, o, a); } M.vistos = novo;
    if (M.mira) { const x = W / 2, y = H / 2; cx.lineWidth = 4; cx.strokeStyle = 'rgba(40,20,6,.7)'; for (const k of [0, 1]) { cx.beginPath(); cx.arc(x, y, 9, 0, 7); cx.moveTo(x - 15, y); cx.lineTo(x - 5, y); cx.moveTo(x + 5, y); cx.lineTo(x + 15, y); cx.moveTo(x, y - 15); cx.lineTo(x, y - 5); cx.moveTo(x, y + 5); cx.lineTo(x, y + 15); cx.stroke(); cx.lineWidth = 1.8; cx.strokeStyle = '#ffe9b4'; } }
  }
  // (the marks of the layers stay on the sheet, inside its border)
  function recorta(cx) { const J = M.J, m = J.w * Ma.MOLDURA, t = M.sup.tela, P = [t(J.x0 + m, J.y0 + m), t(J.x0 + J.w - m, J.y0 + m), t(J.x0 + J.w - m, J.y0 + J.h - m), t(J.x0 + m, J.y0 + J.h - m)]; if (P.some(p => !p)) return; cx.beginPath(); P.forEach((p, i) => (i ? cx.lineTo(p[0], p[1]) : cx.moveTo(p[0], p[1]))); cx.closePath(); cx.clip(); }
  U.postos = () => (M && M.postos ? M.postos.map(o => ({ id: o.q.id, t: o.q.t, est: o.q.est, r: o.r })) : []);

  // ------------------------------ the town that grows ------------------------------
  // from its first fire to today in some eight seconds: the land as it was, and on it all that had been born by each day. Half by the calendar, half by what was built: neither
  // twenty years of nothing nor a town in a blink
  U.DURA = 8;
  function cresce() {
    if (!M || !M.set || !M.L || M.cresce || !M.livre) return; const C = M.L.camadas, P = (C.predios || []).concat(C.campos || [], C.muros || [], C.aquedutos || [], C.pontes || [], C.ruas || []); const B = P.map(f => f.nasceu).filter(d => d !== undefined).sort((a, b) => a - b); if (!B.length) return; const d1 = Math.max(M.L.dia, B[B.length - 1]), d0 = Math.min(B[0], d1);
    M.sel = null; ficha(); M.A.z = 1; emPe(G.S.settlements.get(M.set)); prende(M.A); M.cresce = { t: 0, d0, d1, B, dia: d0, tela: null, gen: null, telas: [], n: 0 }; M.cresce.gen = fazCresce(M.cresce); barras(); M.sujo = 1;
  }
  U.cresce = cresce;
  const diaEm = (g, p) => (p >= 1 ? g.d1 : 0.5 * (g.d0 + (g.d1 - g.d0) * p) + 0.5 * g.B[Math.min(g.B.length - 1, Math.floor(p * g.B.length))]);
  // (the film is the painter's own — Mp.cresce: the same scene, a day painting again only the pieces where something came —; over the table a picture is
  // sent to the card ten times a second)
  function* fazCresce(g) {
    const MP = Mp(), J = M.J, mesa = M.sup.tipo === 'mesa', R = yield* Ma.risque(Ma.abre(M.L)), w = mesa ? 1024 : Math.min(1536, (M.sup.folha() || { c: { width: 1024 } }).c.width), nova = (a, b) => { const c = document.createElement('canvas'); c.width = a; c.height = b; g.telas.push(c); return c; };
    const Q = MP.cresce(R, w, nova); while (!Q.anda()) yield; const c = nova(Q.w, Q.h), cx = c.getContext('2d'); g.anda = true;
    for (;;) { const t = g.t, p = clamp(t / U.DURA, 0, 1), d = diaEm(g, p); Q.dia(cx, d); g.tela = c; g.dia = Math.round(d); g.n++; M.sup.cresce(c); if (p >= 1) return; do yield 'pausa'; while (g.t < U.DURA && ((mesa && g.t - t < 0.1) || diaEm(g, clamp(g.t / U.DURA, 0, 1)) === d)); }
  }
  function anda(rdt) { const g = M.cresce; if (!g) return; if (g.anda) g.t += rdt; if (g.gen) { const t0 = agora(); let r; do r = g.gen.next(); while (!r.done && r.value !== 'pausa' && agora() - t0 < U.MS); if (r.done) { g.gen = null; g.fim = 1.6; } } else if ((g.fim -= rdt) <= 0) { para(); return; } const t = g.anda ? `Dia ${g.dia}` : 'Dia ' + g.d0; if (R0.dia.dataset.t !== t) { R0.dia.dataset.t = t; R0.dia.innerHTML = `<b>${t}</b>`; } R0.dia.style.setProperty('--p', clamp(g.t / U.DURA, 0, 1)); }
  function para() { const g = M && M.cresce; if (!g) return; M.cresce = null; g.gen = null; M.sup.apaga(g.tela); for (const c of g.telas) c.width = c.height = 0; barras(); M.sujo = 1; }
  U.para = para;

  // ------------------------------ each frame ------------------------------
  const daTela = c => !c.pinta; // (the layers the screen draws)
  // (in the body's screen by its frames — IncUI.frames; in the god's view by the page's own, while a sheet is open)
  U.quadro = function (rdt) {
    if (!M) return; rdt = Math.min(rdt, 0.1); const S = G.S; if (!S || M.inc !== inc() || (M.b && !S.buildings.has(M.b.id)) || !G.Fac.get(M.fid) || (M.set && (!S.settlements.has(M.set) || !Ma.temPlanta(M.fid, M.set)))) { U.fecha(); return; } if (naSala() && !(G.Passeio.filmando() && G.Passeio.filmando().mapa)) { larga(); return; }
    M.t += rdt; const W = innerWidth + 'x' + innerHeight; if (M.W !== W) { const novo = M.W; M.W = W; M.sujo = 1; if (novo && M.sup.tipo === 'tela' && M.J && Math.abs(M.sup.asp() / M.J.asp - 1) > 0.03) leva(M.set); }
    // (reading the world, in steps; then the sheet of it is asked for)
    if (M.gen) { const t0 = agora(); let r; do r = M.gen.next(); while (!r.done && agora() - t0 < U.MS); if (r.done) { M.gen = null; const troca = !!M.reler; M.reler = false; if (r.value) { M.L = r.value; M.nomes = nomeia(M.L); M.sig = M.sigDe || Ma.sig(M.J, Ma.PINTA); M.sigs = M.sigDe ? {} : Ma.sigs(M.J, daTela); M.tSig = M.sigDe ? 9 : 0; M.sigDe = ''; M.sel = troca && M.sel ? Object.values(M.L.camadas).flat().find(f => f.id === M.sel.id && f.c === M.sel.c) || null : M.sel; M.sup.mostra(M.J, M.L, troca); ficha(); barras(); M.sujo = 1; } } }
    // (the world goes on: what changed is read again, never while the town grows on the sheet)
    // (what is painted: the sheet again; what the screen draws over it — the ways, the quarters, a plan of war —: that layer alone, and no painting)
    else if (M.rel) { const t0 = agora(); let r; do r = M.rel.next(); while (!r.done && agora() - t0 < U.MS); if (r.done) { M.rel = null; for (const k in r.value.camadas) M.L.camadas[k] = r.value.camadas[k]; M.nomes = nomeia(M.L); if (M.sel && M.sel.c in r.value.camadas) { M.sel = r.value.camadas[M.sel.c].find(f => f.id === M.sel.id) || null; ficha(); } barras(); M.sujo = 1; } }
    else if (M.L && !M.cresce && ((M.tSig += rdt) > 6 || (M.mudou && M.mudou.size))) { const pede = M.mudou || new Set(); M.mudou = null; if (M.tSig > 6) { M.tSig = 0; if (Ma.sig(M.J, Ma.PINTA) !== M.sig) { M.reler = true; M.gen = Ma.lendo(M.J); } const S1 = Ma.sigs(M.J, daTela); for (const k in S1) if (S1[k] !== M.sigs[k]) pede.add(k); M.sigs = S1; } const ids = [...pede].filter(k => Ma.CAMADAS.has(k) && !Ma.CAMADAS.get(k).pinta && !Ma.CAMADAS.get(k).viva); for (const k of pede) if (Ma.CAMADAS.has(k) && Ma.CAMADAS.get(k).viva) M.tVivas = 9; if (ids.length && !M.gen) M.rel = Ma.lendo(M.J, { camadas: ids }); }
    if (M.J && (M.tVivas += rdt) > 1.5) { M.tVivas = 0; M.vivas = Ma.le(M.J, { camadas: Ma.camadas(M.J.escala).filter(c => c.viva).map(c => c.id) }).camadas; if (M.livre) barras(); const v = M.inc && G.Possess.body(), b = v && v.inside ? S.buildings.get(v.inside) : null, eu = v ? (b ? [b.x + b.w / 2, b.y + b.h * 0.6] : [v.x, v.y]) : null; M.eu = eu && eu[0] > M.J.x0 && eu[1] > M.J.y0 && eu[0] < M.J.x0 + M.J.w && eu[1] < M.J.y0 + M.J.h ? eu : null; M.sujo = 1; }
    segura(rdt); const V = M.V, A = M.A, k = 1 - Math.exp(-13 * rdt), dx = A.x - V.x, dy = A.y - V.y, dz = A.z - V.z; const e = M.J ? M.sup.e(V.z) : 1, parada = Math.abs(dx * e) < 0.05 && Math.abs(dy * e) < 0.05 && Math.abs(dz / V.z) < 4e-4; if (parada) { if (dx || dy || dz) { V.x = A.x; V.y = A.y; V.z = A.z; M.sujo = 1; } } else { V.z *= Math.pow(A.z / V.z, k); V.x += dx * k; V.y += dy * k; M.sujo = 1; }
    if (M.J) M.sup.quadro(rdt, parada && !M.dedos.size); anda(rdt); if (M) { const op = M.livre && M.L && M.sup.pousada() ? Math.min(1, M.op + rdt * 3.4) : 0; if (op !== M.op) { M.op = op; R0.marcas.style.opacity = op.toFixed(2); } marca(rdt); } /* (the names come when the sheet lies there, not over a bare table) */ if (M) { const l = !M.livre || M.gen || M.sup.pintando(); if (R0.lendo.dataset.on !== String(!!l && M.livre)) { R0.lendo.dataset.on = !!l && M.livre; R0.lendo.classList.toggle('hidden', !(l && M.livre)); } if (M.sobre && (M.tSobre -= rdt) <= 0) { const p = M.L && M.livre && M.sup.mundo(M.sobre[0], M.sobre[1]); M.sobre = null; R0.marcas.style.cursor = p && acha(p[0], p[1], 6 / M.sup.e(V.z), M.sup.e(V.z)).length ? 'pointer' : 'grab'; } }
  };
  let volta = 0; function laco() { if (volta || typeof requestAnimationFrame !== 'function') return; let t0 = agora(); const f = () => { volta = 0; if (!M || M.inc) return; const t = agora(); U.quadro((t - t0) / 1000); t0 = t; if (M) volta = requestAnimationFrame(f) || 0; }; volta = requestAnimationFrame(f) || 0; }
  // (the eye over the table, asked by the way there — js/passeio.js — from when it has come: true, the camera placed)
  U.olho = function (cam, Q) { if (!M || !naSala()) return false; const s = M.mesa || M.sup; if (!M.livre) { s.chega(Q); M.livre = true; M.sujo = 1; barras(); } s.pose(cam); M.sujo = M.sujo || 0; return true; };

  // ------------------------------ the screen ------------------------------
  const SVG = s => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${s}</svg>`; const IC = { volta: SVG('<path d="M14.5 5.5L8 12l6.5 6.5"/>'), fecha: SVG('<path d="M6 6l12 12M18 6L6 18"/>'), mais: SVG('<path d="M12 5.5v13M5.5 12h13"/>'), menos: SVG('<path d="M5.5 12h13"/>'), inteira: SVG('<path d="M4.5 9V4.5H9M15 4.5h4.5V9M19.5 15v4.5H15M9 19.5H4.5V15"/>'), cresce: SVG('<path d="M12 20V11M12 11C8 11 6 8.6 6 5c3.8 0 6 2 6 6zM12 13.5c0-3 1.8-5 5.5-5 0 3.4-2 5-5.5 5z"/><path d="M5 20.5h14"/>'), rotas: SVG('<circle cx="5.5" cy="18.5" r="2"/><circle cx="18.5" cy="5.5" r="2"/><path d="M7.5 18.5H14a3 3 0 0 0 0-6h-4a3 3 0 0 1 0-6h6.5" stroke-dasharray="3 3"/>'), bairros: SVG('<path d="M4 5h9v7H4zM13 9h7v10h-9v-7"/>'), tropas: SVG('<path d="M6 21V4l12 4-12 4.5"/>'), para: SVG('<path d="M7.5 7.5h9v9h-9z"/>') };
  function monta() {
    if (R0) return; const raiz = document.createElement('div'); raiz.id = 'mapa'; raiz.className = 'mp-raiz hidden'; raiz.setAttribute('role', 'dialog'); raiz.setAttribute('aria-label', 'O mapa');
    const faz = (cls, tag) => { const e = document.createElement(tag || 'div'); e.className = cls; raiz.appendChild(e); return e; }; R0 = { raiz, fundo: faz('mp-fundo'), marcas: faz('mp-marcas', 'canvas'), cima: faz('mp-cima'), lado: faz('mp-lado'), baixo: faz('mp-baixo'), ficha: faz('mp-ficha hidden'), dia: faz('mp-dia hidden'), lendo: faz('mp-lendo hidden') }; R0.lendo.textContent = 'desenhando…';
    for (const k of ['pointerdown', 'pointermove', 'pointerup', 'pointercancel']) R0.marcas.addEventListener(k, dedo); raiz.addEventListener('wheel', roda, { passive: false }); raiz.addEventListener('contextmenu', e => e.preventDefault()); for (const k of ['mousedown', 'mouseup', 'mousemove', 'touchstart', 'touchmove', 'touchend', 'dblclick']) raiz.addEventListener(k, e => e.stopPropagation(), { passive: true });
    raiz.addEventListener('click', e => { e.stopPropagation(); const t = e.target.closest && e.target.closest('[data-mp]'); if (!t || !M) return; const [a, v] = t.dataset.mp.split(':'); if (a !== 'cidade' && G.Audio) G.Audio.play('click'); botao(a, v); }); document.body.appendChild(raiz);
  }
  function botao(a, v) { if (a === 'fecha') { U.fecha(); return; } if (a === 'volta') { if (M.livre) { if (M.set && !M.de) leva(0, 'longe'); else if (M.mesa) inteira(false); else U.fecha(); } else U.fecha(); return; } if (!M.livre) { G.Passeio.apressa(); return; } if (a === 'mais') { para(); chega(1.5); } else if (a === 'menos') { para(); chega(1 / 1.5); } else if (a === 'liga') { M.liga[v] = M.liga[v] === false; if (M.sel && M.sel.c === v && !M.liga[v]) { M.sel = null; ficha(); } barras(); M.sujo = 1; } else if (a === 'cresce') { if (M.cresce) para(); else cresce(); } else if (a === 'cidade') leva(+v, 'perto'); else if (a === 'xficha') { M.sel = null; ficha(); M.sujo = 1; } else if (a === 'inteira') inteira(!M.mesa); else if (a === 'fer') U.usa(v); else if (a === 'mais1' && M.botoes && M.botoes[+v]) M.botoes[+v].faz(M.sel, M.J); }
  U.botao = botao;
  const poe = on => { if (R0) R0.raiz.classList.toggle('hidden', !on); };
  const TITULO = () => { const f = G.Fac.get(M.fid), s = M.set && G.S.settlements.get(M.set); return s ? [s.name, G.City && G.City.tierName ? G.City.tierName(s) : 'Planta da cidade'] : [f ? f.name : '', 'O mapa do reino']; };
  function barras() {
    if (!M || !R0) return; const [t, s] = TITULO(), reino = M.set && !M.de; const tk = a => (!M.inc || G.Input3D.device === 'touch' ? '' : `<kbd>${esc(G.Input3D.label(a))}</kbd>`); const html = (el, h) => { if (el._h !== h) { el._h = h; el.innerHTML = h; } };
    html(R0.cima, `<button class="mp-b" data-mp="volta" aria-label="${reino ? 'Voltar ao reino' : 'Voltar'}">${IC.volta}<span>${reino ? 'O reino' : 'Voltar'}</span>${tk('menu')}</button><div class="mp-tit"><b>${esc(t)}</b><small>${esc(s)}</small></div>${reino ? `<button class="mp-b so" data-mp="fecha" aria-label="Fechar o mapa">${IC.fecha}</button>` : '<i class="mp-b so vazio"></i>'}`);
    html(R0.lado, M.livre ? `${M.sup.tipo === 'mesa' ? `<button class="mp-b so" data-mp="inteira" aria-label="Tela cheia" title="Tela cheia">${IC.inteira}</button>` : ''}<button class="mp-b so" data-mp="mais" aria-label="Mais perto">${IC.mais}</button><button class="mp-b so" data-mp="menos" aria-label="Mais longe">${IC.menos}</button>` : '');
    const C = M.L ? Ma.camadas(M.J.escala).filter(c => c.liga && ((c.viva ? M.vivas : M.L.camadas)[c.id] || []).length) : []; const F = U.ferramentas(M.J); const nome = c => c.nome.replace(/^(As|Os|A|O) /, ''); const N = nome1 => nome1[0].toUpperCase() + nome1.slice(1);
    html(R0.baixo, (F.length > 1 ? F.map(f => `<button class="mp-c fer${M.fer === f.id ? ' on' : ''}" data-mp="fer:${f.id}">${f.icone || ''}<span>${esc(f.nome)}</span></button>`).join('') + '<i class="mp-sep"></i>' : '') + (M.cresce ? '' : C.map(c => `<button class="mp-c${M.liga[c.id] !== false ? ' on' : ''}" data-mp="liga:${c.id}" aria-pressed="${M.liga[c.id] !== false}">${IC[c.id] || ''}<span>${esc(N(nome(c)))}</span></button>`).join('')) + (M.set && M.L ? `<button class="mp-c vai" data-mp="cresce">${M.cresce ? IC.para : IC.cresce}<span>${M.cresce ? 'Parar' : 'Ver a cidade crescer'}</span></button>` : '')); R0.dia.classList.toggle('hidden', !M.cresce);
  }
  function ficha() {
    if (!R0) return; const f = M && M.sel; R0.ficha.classList.toggle('hidden', !f); R0.raiz.classList.toggle('com-ficha', !!f); if (!f) return; const d = Ma.diz(f); M.botoes = []; for (const fn of FICHAS) for (const q of fn(f, M.J) || []) M.botoes.push(q); const cid = M.set ? 0 : f.k === 'cidade' ? f.id : f.set || 0, entra = cid && Ma.temPlanta(M.fid, cid);
    R0.ficha.innerHTML = `<button class="mp-x" data-mp="xficha" aria-label="Fechar">${IC.fecha}</button><b>${esc(d.nome)}</b>${d.linhas.map(l => `<span>${esc(l)}</span>`).join('')}${entra ? `<button class="mp-c vai" data-mp="cidade:${cid}">Ver a cidade de perto</button>` : ''}${M.botoes.map((q, i) => `<button class="mp-c" data-mp="mais1:${i}">${esc(q.nome)}</button>`).join('')}`;
  }

  // ------------------------------ in the game ------------------------------
  // (called once, when the body's own files are there — the last of them, js/passeio.js: this one is read before the keys and the hands are)
  U.liga = function () {
    G.worldHooks.push(() => { larga(); medidas.clear(); }); G.IncUI.frames.push(rdt => { if (M && M.inc) U.quadro(rdt); }); G.IncUI.closers.push(() => { if (M && M.inc) U.fecha(); if (!inc()) G.Passeio.desce(); });
    const In = G.Input3D; In.def('mapaPerto', 'No mapa: chegar mais perto', ['+', '=']); In.def('mapaLonge', 'No mapa: olhar de mais longe', ['-', '_']);
    // «Olhar o mapa»: at the council's table, by the hand's reach from any side of it
    const T = G.Space.TILE, mesa = (b, lv) => { const p = b && G.Space.planNow(b); return p ? p.items.filter(i => i.kind === 'mesa-conselho' && (i.lv | 0) === (lv | 0)) : []; };
    G.Interact.add({ id: 'mapa', prio: 4.1, reach: 1.7,
      find(ctx) { const ind = G.Avatar.indoors(); if (!ind) return []; const b = ind.b, x = ctx.X - b.x * T, z = ctx.Z - b.y * T; return mesa(b, ind.lv).map(it => ({ b, it, X: b.x * T + clamp(x, it.r[0], it.r[2]), Z: b.y * T + clamp(z, it.r[1], it.r[3]), pref: 0.35 })); },
      label: () => 'Olhar o mapa', can(ctx, t) { const w = U.pode(t.b); return w ? { ok: false, why: w } : { ok: true }; }, run(ctx, t) { return U.abre({ b: t.b }) ? { ok: true } : { ok: false, why: 'Não há mapa sobre a mesa agora.' }; } });
  };
  // why there is no map at that table ('' : there is)
  U.pode = function (b) { const f = b && G.Fac.ofSet(b.set); if (!f) return 'Ninguém governa daqui: não há mapa sobre a mesa.'; if (!Mp().pode(b)) return 'O povo ainda não desenhou o que conhece.'; if (!Ma.reino(f.id, 1.4)) return 'O povo não tem nenhuma cidade de pé para pôr no mapa.'; return ''; };
})(window.G);
