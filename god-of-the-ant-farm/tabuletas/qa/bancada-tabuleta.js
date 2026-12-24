'use strict';
// a bancada da cena e da tabuleta: ?ver=mesa&povo=romano · ver=raras · ver=duas&a=povo.k&b=povo.k · ver=quebra · ver=uma&id=…
// ex=1: as que não têm pintura mostram a do exemplo · prova: o relógio é de quem fotografa (T.Cena.quadro)
(function (T) {
  const p = new URLSearchParams(location.search), B = window.B = {}; const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const DE = { romano: ['jupiter', 'marte', 'minerva', 'romulo', 'legionario', 'netuno', 'lupa'] };
  if (p.get('ex')) { const e = {}; for (const i of T.CARTAS_IDS) if (!(T.ARTE.cartas || {})[i]) e[i] = 'cartas/exemplo/quetzalcoatl'; T.Tabuleta.Arte.exemplo = e; }
  if (p.get('prova') != null) T.Cena.manual = true;
  B.anda = (s, h) => { h = h || .05; for (let t = 0; t < s; t += h) { const L = T.Cena.Luz, d = L.desenha; L.desenha = () => { }; T.Cena.quadro(h); L.desenha = d; } T.Cena.quadro(.001); };
  B.pronta = (async () => {
    await T.Cena.abre(document.getElementById('c')); await (B[p.get('ver') || 'mesa'] || B.mesa)(p.get('povo') || 'romano'); T.Cena.manual || T.Cena.liga(); return 1;
  })().catch(e => { T.erro('bancada', e); return 0; });
  const poe = t => { T.Cena.cena.add(t.obj); return t; };
  B.mesa = async povo => {
    const ids = T.CARTAS_IDS.filter(i => i.startsWith(povo + '.')), M = T.Cena.marcas(), q = (DE[povo] || []).map(k => povo + '.' + k).concat(ids).slice(0, 7), eu = povo === 'asteca' ? 'nordico' : 'asteca', meus = T.CARTAS_IDS.filter(i => i.startsWith((p.get('eu') || eu) + '.')); await T.Cena.lugar(povo); await T.Cena.camara('mesa', 0); B.mao = []; const tds = [];
    for (let i = 0; i < 5; i++) { const t = poe(T.Tabuleta.nova(meus[i])), a = (i - 2) * .11; t.obj.position.set((i - 2) * (M.pe ? .60 : .92), M.mao.y - Math.abs(i - 2) * .05, M.mao.z + i * .012); t.obj.rotation.set(-.95, 0, -a); t.obj.scale.setScalar(M.pe ? .82 : .95); B.mao.push(t); tds.push(t.pronta); }
    for (let i = 0; i < 4; i++) { const t = poe(T.Tabuleta.nova(null, { povo })); t.obj.position.set((i - 1.5) * .34, M.maoDela.y, M.maoDela.z + i * .02); t.obj.rotation.set(.35, Math.PI, (i - 1.5) * .1); t.obj.scale.setScalar(.62); tds.push(t.pronta); }
    B.a = poe(T.Tabuleta.nova(meus[5])); B.b = poe(T.Tabuleta.nova(q[0])); for (const [t, m] of [[B.a, M.minha], [B.b, M.dela]]) { t.obj.position.copy(m); t.obj.position.y += .04; t.obj.rotation.x = -Math.PI / 2; tds.push(t.pronta); } await Promise.all(tds);
  };
  B.raras = async () => {                                     // uma de cada raridade, e a dourada, girando na mão
    await T.Cena.lugar(p.get('povo') || 'romano'); await T.Cena.camara('carta', 0); const pe = T.Cena.rel < 1, ids = ['comum', 'incomum', 'rara', 'lendaria', 'unica'].map(r => T.CARTAS_IDS.find(i => i.startsWith((p.get('eu') || 'asteca') + '.') && T.carta(i).rar === r)); ids.push(ids[1]);
    B.r = ids.map((i, k) => { const t = poe(T.Tabuleta.nova(i, { ouro: k === 5 })); t.obj.position.set(pe ? (k % 2 - .5) * .72 : (k - 2.5) * .70, pe ? 1.92 - Math.floor(k / 2) * .98 : .95, .75); t.obj.scale.setScalar(pe ? .64 : .62); return t; }); B.gira = (x, y) => B.r.forEach(t => t.obj.rotation.set(x, y, 0)); await Promise.all(B.r.map(t => t.pronta));
  };
  B.uma = async () => { await T.Cena.lugar(p.get('povo') || 'romano'); await T.Cena.camara('carta', 0); const t = B.t = poe(T.Tabuleta.nova(p.get('id') || 'asteca.quetzalcoatl', { ouro: !!p.get('ouro') })); t.obj.position.set(0, .95, .6); t.obj.scale.setScalar(T.Cena.rel < 1 ? 1.32 : 1.2); await t.pronta; };
  B.quebra = async povo => { await T.Cena.lugar(povo); await T.Cena.camara('duelo', 0); const M = T.Cena.marcas(), ids = T.CARTAS_IDS.filter(i => i.startsWith(povo + '.')); B.a = poe(T.Tabuleta.nova('asteca.quetzalcoatl')); B.b = poe(T.Tabuleta.nova(ids[0])); for (const [t, m] of [[B.a, M.minha], [B.b, M.dela]]) { t.obj.position.copy(m); t.obj.position.y += .04; t.obj.rotation.x = -Math.PI / 2; } await Promise.all([B.a.pronta, B.b.pronta]); };
})(window.T);
