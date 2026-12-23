'use strict';
// ============================================================
//  T.Tabuleta (PRIMEIRA VERSÃO: as portas todas, a cara ainda simples).
//   prepara([ids]) → Promise · nova(id | null, { povo, ouro, costas, forca }) → t · face(id, largura, { ouro }) → Promise de um canvas
//   icone(poder, lado, cor) → canvas · selo(povo, lado) → canvas · cor(povo) → { campo, claro, metal, letra }
//   t.obj (THREE.Group, a origem no meio, a cara para +Z, 1 × 1,4) · t.id · t.povo
//   t.forca(n, { de, normal }) · t.acende(k) · t.brilho(k, cor) · t.olha(id) · t.racha(k) · t.quebra({ de, forca }) → Promise
//   t.some(s) → Promise · t.solta() · e a mais: t.escurece(k) · t.sombra(k) (a silhueta de quem falta no Álbum) · t.perto(k) (o fundo da pintura; sozinho quando cresce na tela) · t.vira(s) → Promise
// ============================================================
(function (T) {
  const Tb = T.Tabuleta = {};
  const COR = { romano: ['#6e1a26', '#efe3cc', '#d9b25c'], grego: ['#1c1512', '#d9793c', '#d9b25c'], egipcio: ['#1d3f7a', '#ecd9a4', '#e0b34e'], nordico: ['#3b2a1c', '#c9a06a', '#b9bcc4'], asteca: ['#8d2a20', '#f0dfba', '#2f9c8e'], classico: ['#1f4d86', '#e3b98a', '#d9a441'], formigas: ['#4a3018', '#e8a13c', '#e8a13c'] };
  Tb.cor = p => { const c = COR[p] || COR.romano; return { campo: c[0], claro: c[1], metal: c[2], letra: '#2a1a10' }; };
  Tb.icone = (p, lado, cor) => { const c = document.createElement('canvas'); c.width = c.height = lado || 64; const g = c.getContext('2d'); g.fillStyle = cor || '#ffd98a'; g.beginPath(); g.arc(c.width / 2, c.width / 2, c.width * .3, 0, 7); g.fill(); return c; };
  Tb.selo = (p, lado) => Tb.icone(p, lado, Tb.cor(p).claro);
  Tb.prepara = () => Promise.resolve();
  function pinta(id, w, o) {
    const c = document.createElement('canvas'); c.width = w; c.height = Math.round(w * 1.4); const g = c.getContext('2d'), k = w / 1000, C = T.carta(id) || { nome: '', f: 0, p: '', povo: (o && o.povo) || 'romano' }, q = Tb.cor(C.povo);
    g.scale(k, k); g.fillStyle = q.claro; g.fillRect(0, 0, 1000, 1400); g.fillStyle = q.campo; g.fillRect(60, 60, 880, 990); g.fillStyle = q.metal; g.beginPath(); g.arc(125, 135, 108, 0, 7); g.fill();
    g.textAlign = 'center'; g.fillStyle = '#20130a'; g.font = '700 150px Georgia'; g.fillText(String(o && o.n != null ? o.n : C.f), 125, 188); g.font = '700 92px Georgia'; g.fillText(C.nome, 500, 1150, 860); g.font = '600 76px Georgia'; g.fillText(C.p ? C.p + (C.n ? ' ' + C.n : '') : '', 500, 1290, 860); return c;
  }
  Tb.face = (id, w, o) => Promise.resolve(pinta(id, w || 300, o));
  const G = {}; const geo = () => G.g || (G.g = new THREE.BoxGeometry(1, 1.4, .075));
  Tb.nova = function (id, o) {
    o = o || {}; const povo = id ? T.carta(id).povo : o.povo || 'romano', q = Tb.cor(povo), t = { id, povo, obj: new THREE.Group() }; t.obj.name = 'tabuleta'; t.obj.userData.tabuleta = t;
    const lado = new THREE.MeshStandardMaterial({ color: q.claro, roughness: .8 }), costas = new THREE.MeshStandardMaterial({ color: q.campo, roughness: .6 }), cara = new THREE.MeshStandardMaterial({ roughness: .6 });
    const poe = i => { if (cara.map) cara.map.dispose(); cara.map = new THREE.CanvasTexture(pinta(i, 384, { n: t.n, povo })); cara.map.colorSpace = THREE.SRGBColorSpace; cara.needsUpdate = true; };
    const m = new THREE.Mesh(geo(), [lado, lado, lado, lado, cara, costas]); m.castShadow = m.receiveShadow = true; t.obj.add(m);
    t.n = o.forca != null ? o.forca : id ? T.carta(id).f : 0; if (id) poe(id); const E = (s, f, c) => T.Cena.anima(s, f, c);
    t.forca = n => { t.n = n; if (t.id) poe(t.id); }; t.acende = k => { cara.emissive.set('#ff7a1a'); cara.emissiveIntensity = .25 * k; }; t.brilho = k => { lado.emissive.set('#ffd27a'); lado.emissiveIntensity = k; };
    t.olha = i => { t.id = i; t.n = T.carta(i).f; poe(i); }; t.racha = () => { }; t.escurece = k => { cara.color.setScalar(1 - .6 * k); }; t.sombra = t.escurece; t.perto = () => { };
    t.vira = s => { const a = t.obj.rotation.y; return E(s || .5, k => { t.obj.rotation.y = a + Math.PI * k; }); };
    t.some = s => E(s || .5, k => { t.obj.scale.setScalar(Math.max(.001, 1 - k)); }).then(() => { t.obj.visible = false; }); t.quebra = () => t.some(.5);
    t.solta = () => { if (t.obj.parent) t.obj.parent.remove(t.obj); if (cara.map) cara.map.dispose(); cara.dispose(); lado.dispose(); costas.dispose(); };
    return t;
  };
})(window.T = window.T || {});
