'use strict';
// ============================================================
//  T.Tabuleta: a tabuleta que se pega. As portas (CONTRATO §7) e o que há a mais:
//   prepara([ids]) → Promise (as figuras e as letras já no aparelho) · nova(id | null, { povo, ouro, costas, forca, semMoeda }) → t
//   face(id, largura, { ouro, sombra, acesa, gira }) → Promise de um canvas · icone(poder, lado, cor) → canvas · selo(povo, lado, cor) → canvas
//   aquece() → Promise: compila tudo e corta os cacos, para a primeira jogada não travar (chame depois de T.Cena.lugar)
//   cor(povo) → { campo, claro, metal, tabua, lado } · RARO[raridade] → cor · temPintura(id)
//   t.obj (THREE.Group, a origem no meio, a cara para +Z, 1 × 1,4) · t.id · t.povo · t.pronta (Promise: as figuras chegaram)
//   t.forca(n, { de }) → Promise: a moeda gira e mostra o número novo (verde-ouro acima do escrito, vermelho abaixo)
//   t.acende(k) · t.brilho(k, cor) · t.olha(id) → Promise (a que estava de costas ganha cara) · t.racha(k, { x, y })
//   t.quebra({ de: Vector3 | {x,y,z}, forca, chao }) → Promise (os cacos) · t.some(s) → Promise · t.solta()
//   t.escurece(k) · t.sombra(k) (o vulto de quem falta no Álbum) · t.perto(k | null) (o fundo da pintura; null: sozinho, pelo tamanho na tela) · t.vira(s) → Promise
//  Quem muda t.obj (lugar, giro, tamanho) é a mesa; daqui só sai o que é da tábua.
// ============================================================
(function (T) {
  const Tb = T.Tabuleta, Ar = Tb.Arte, Pl = Tb.Pele, Fo = Tb.Forma, vivas = new Set(); Tb.vivas = vivas;
  Tb.temPintura = Ar.temPintura; const v1 = new THREE.Vector3(), v2 = new THREE.Vector3();
  const CORN = { normal: new THREE.Color('#fff1cf'), mais: new THREE.Color('#c9ff5e'), menos: new THREE.Color('#ff5538') }, BEIRA = new THREE.Color('#1b0d06');

  // (versos: os povos das costas que se vão ver; sem isso, as de cada tabuleta)
  Tb.prepara = async function (ids, versos) {
    const l = [], povos = new Set(); for (const id of ids || []) { const C = T.carta(id); if (!C) continue; l.push(...Ar.daCarta(id)); povos.add(C.povo); }
    for (const p of povos) l.push(...Ar.daMoldura(p), ...Ar.daMedalha(p)); for (const p of versos || povos) l.push(...Ar.doVerso(p)); await Promise.all([Ar.adianta(l), Ar.letras('numeros'), ...[...povos].map(Ar.letras)]);
  };

  Tb.nova = function (id, o) {
    o = o || {}; if (id && !T.carta(id)) { T.erro('tabuleta', 'não existe: ' + id); id = null; }
    const C = id && T.carta(id), povo = C ? C.povo : o.povo || 'romano', u = Pl.nova(povo), t = { id: null, povo, u, ouro: !!o.ouro, obj: new THREE.Group(), n: 0, escrita: 0 }, minhas = [];
      let solta = false, folha = null, maoA = 0, maoV = 1000, maoW = 100;
    t.obj.name = 'tabuleta'; t.obj.userData.tabuleta = t; u.uFase.value = (T.mistura(T.semente(id || povo), vivas.size) >>> 0) / 4294967296;
    const mat = Pl.material(u), corpo = t.corpo = new THREE.Mesh(Fo.tabua(), mat); corpo.castShadow = corpo.receiveShadow = true; t.obj.add(corpo);
    let moeda = null, um = null, halo = null, giro = 0;
    const pede = async (uni, [k, faz, srgb], oo) => { minhas.push(k); try { const x = await Ar.pega(k, faz, srgb, oo); if (solta) return; uni.value = x; } catch (e) { T.erro('arte', e); } };
    const m0 = Ar.daMoldura(povo), vs = Ar.doVerso(o.verso || povo);
    const veste = () => [pede(u.uVer, vs[0]), pede(u.uVerR, vs[1])];
    async function cara(i) {                                  // a cara inteira aparece de uma vez, quando tudo chegou
      const q = T.carta(i), c = Ar.daCarta(i), nov = Object.fromEntries(['uMol', 'uMolR', 'uMolM', 'uPin', 'uPinR', 'uPinZ'].map(k => [k, { value: null }]));
      await Promise.all([pede(nov.uMol, m0[0]), pede(nov.uMolR, m0[1]), pede(nov.uMolM, m0[2]), pede(nov.uPin, c[0]), pede(nov.uPinR, c[1]), pede(nov.uPinZ, c[2])]);
        const f = await Ar.folha(i, q.povo).catch(e => { T.erro('folha', e); });
      if (solta) return; for (const k in nov) if (nov[k].value) u[k].value = nov[k].value; if (f) { if (folha) folha.dispose(); folha = Ar.textura(f, true, { anisotropy: 8 }); u.uTex.value = folha; u.uTemTex.value = 1; folha.mao = f.mao; poeMao(); } t.temCara = true; if (t.aoTerCara) { const w = t.aoTerCara; t.aoTerCara = null; w(); }
    }
    function poeMoeda() {
      if (moeda || o.semMoeda) return; const d = Ar.daMedalha(povo);
      um = { uMed: { value: Pl.liso('c' + povo, 200, 160, 90, true) }, uMedR: { value: Pl.liso('n', 128, 128, 0) }, uNum: { value: Pl.liso('m', 0, 0, 0) }, uCorN: { value: CORN.normal.clone() },
        uBeiraN: { value: BEIRA.clone() }, uMetal: u.uMetal, uRar: u.uRar, uAcesa: u.uAcesa, uEsc: u.uEsc, uSom: u.uSom, uPulso: { value: 0 } };
      moeda = t.moeda = new THREE.Mesh(Fo.moeda(), Pl.moeda(um)); moeda.position.set(-.375, .565, .0375 + .010); moeda.receiveShadow = true; moeda.userData.semToque = true; t.obj.add(moeda); pede(um.uMed, d[0]);
        pede(um.uMedR, d[1]); Ar.letras('numeros').then(() => { letras = true; if (!solta) numero(t.n); });
    }
    let letras = Ar.prontas.has('TabNumeros'); function numero(n) { if (!um) return; if (letras) um.uNum.value = Ar.numero(n); um.uCorN.value.copy(CORN[n > t.escrita ? 'mais' : n < t.escrita ? 'menos' : 'normal']); }
    // no leque: o sinal e o preço à esquerda, a palavra se couber no que a vizinha deixa ver (larg em milésimos; px, a largura dela na tela)
    function poeMao() { const f = folha && folha.mao; if (!f) return; const em = Math.max(126, 13.4 / Math.max(40, maoW) * 1000), s = em / 112, livre = maoV - 118, palavra = f.w2 * s <= livre + 6;
      u.uMaoM.value.set(f.w1, palavra ? s : Math.min(1.95, livre / f.w1), palavra ? 1 : 0, f.ch); }
    t.mao = (k, larg, px) => { maoA = k ? 1 : 0; if (larg) maoV = Math.min(1000, larg); if (px) maoW = px; poeMao(); };
    const naMao = () => { const v = u.uMao.value; if (v === maoA) return; u.uMao.value = Math.abs(maoA - v) < .02 ? maoA : v + (maoA - v) * .22; if (moeda) { moeda.position.x = -.375 + .024 * u.uMao.value; moeda.position.y = .565 - .024 * u.uMao.value; if (!girando) moeda.scale.setScalar(1 + .36 * u.uMao.value); } };
    let girando = 0; t.temCara = !id;
    t.olha = i => { const q = T.carta(i); if (!q) return Promise.resolve(); t.temCara = false; t.id = i; t.escrita = q.f + (t.ouro ? 1 : 0); t.n = o.forca != null ? o.forca : t.escrita; o.forca = null;
      Pl.poeRaridade(u, q.rar, t.ouro); poeMoeda(); numero(t.n); return (t.pronta = cara(i)); };
    t.pronta = o.soFrente ? Promise.resolve() : Promise.all(veste()); if (id) { const v = t.pronta; t.olha(id); t.pronta = Promise.all([v, t.pronta]); }
    t.forca = (n, q) => {
      if (n === t.n && !(q && q.de != null)) return Promise.resolve(); if (q && q.de != null) numero(t.n = q.de); const de = t.n; t.n = n; if (!moeda || !t.obj.visible) { numero(n); return Promise.resolve(); }
      const vez = ++giro, sobe = n >= de ? 1 : -1; let trocou = false; girando = 1;
      return anima(.52, k => { if (vez !== giro || solta) return; const e = 1 - Math.pow(1 - k, 2.4); moeda.rotation.y = sobe * Math.PI * 2 * e; const s = 1 + Math.sin(Math.min(1, k * 1.15) * Math.PI) * .46;
        moeda.scale.setScalar(s * (1 + .36 * u.uMao.value)); moeda.position.z = .0475 + Math.sin(k * Math.PI) * .10; if (!trocou && e > .30) { trocou = true; numero(n); } um.uPulso.value = k < .3 ? k / .3 : Math.pow(1 - (k - .3) / .7, 2);
          if (k >= 1) { moeda.rotation.y = 0; girando = 0; } });
    };
    const quer = () => { if (halo || solta) return halo; halo = t.halo = new THREE.Mesh(Fo.halo(), Pl.halo(u)); halo.position.z = .012; halo.renderOrder = 3; halo.userData.semToque = true; halo.raycast = () => { };
      t.obj.add(halo); return halo; };
    const vehalo = () => { const v = u.uAcesa.value > .01 || u.uBrilho.value > .01; if (v) quer(); if (halo) halo.visible = v && corpo.visible; };
    t.acende = k => { u.uAcesa.value = Math.max(0, k); vehalo(); }; t.brilho = (k, c) => { u.uBrilho.value = Math.max(0, k); if (c) u.uBriC.value.set(c); vehalo(); };
    // o ouro sobe pela tabuleta, da base ao alto (0 a 1)
    t.doura = k => { u.uOuro.value = T.prende(k, 0, 1); u.uDoura.value = k > 0 && k < 1 ? 1 : 0; }; t.escurece = k => { u.uEsc.value = T.prende(k, 0, 1); }; t.sombra = k => { u.uSom.value = T.prende(k, 0, 1); if (moeda) moeda.visible = k < .5; };
    t.racha = (k, q) => { if (k > 0 && !t.qualRacha) t.qualRacha = 1 + ((u.uFase.value * 97) | 0) % 3; if (k > 0) { u.uRac.value = Fo.racha(t.qualRacha - 1); const a = Fo.cacos(t.qualRacha - 1).alvo;
      u.uImp.value.set((q && q.x != null ? q.x : a[0]) + .5, ((q && q.y != null ? q.y : a[1]) + .7) / 1.4); } u.uRacha.value = T.prende(k, 0, 1); };
    let pertoFixo = null; t.perto = k => { pertoFixo = k == null ? null : T.prende(k, 0, 1); if (pertoFixo != null) u.uPerto.value = pertoFixo; };
    t.vira = s => { const a = t.obj.rotation.y, z = t.obj.position.y; return anima(s || .55, k => { t.obj.rotation.y = a + Math.PI * k; t.obj.position.y = z + Math.sin(k * Math.PI) * .35; }, 'entraSai'); };
    t.some = s => anima(s == null ? .7 : s, k => { u.uDiss.value = k; if (moeda) { moeda.scale.setScalar(Math.max(.001, 1 - k * 1.6)); } if (halo) halo.visible = false; },
      'reta').then(() => { if (!solta) t.obj.visible = false; });
    t.quebra = q => { if (!t.qualRacha) t.racha(.001); return Tb.Quebra(t, t.qualRacha - 1, Object.assign({}, q)); };
    t.esconde = b => { corpo.visible = !b; if (moeda) moeda.visible = !b; if (halo) halo.visible = false; };
    // cada quadro: de perto, a pintura ganha fundo (só quem está grande na tela paga por isso)
    t.quadro = () => {
      naMao();
      if (pertoFixo != null || !T.Cena || !T.Cena.camera) return; if (T.Cena.qualidade === 0) { u.uPerto.value = 0; return; } const c = T.Cena.camera; t.obj.getWorldPosition(v1);
        const esc = t.obj.getWorldScale(v2).x, d = v1.distanceTo(c.getWorldPosition(v2)), px = esc / Math.max(.1, d) / (2 * Math.tan(c.fov * Math.PI / 360)) / T.Cena.rel;
      const alvo = T.prende((px * Math.min(1, T.Cena.rel * 1.25) - .30) / .16, 0, 1) * (px * T.Cena.larg > 150 ? 1 : 0); u.uPerto.value += (alvo - u.uPerto.value) * .2; if (u.uPerto.value < .012) u.uPerto.value = 0;
    };
    t.solta = () => { if (solta) return; solta = true; vivas.delete(t); if (t.obj.parent) t.obj.parent.remove(t.obj); if (t.cacos) t.cacos.solta(); for (const k of minhas) Ar.larga(k); if (folha) folha.dispose();
      mat.dispose(); if (moeda) moeda.material.dispose(); if (halo) halo.material.dispose(); };
    vivas.add(t); if (o.costas) t.obj.rotation.y = Math.PI; return t;
  };
  // aquece(): os programas da tábua, da moeda, do halo e dos cacos ficam prontos antes da primeira jogada (no telefone, compilar no meio de um golpe trava)
  let quente = null;
  Tb.aquece = () => quente || (quente = (async () => {
    const C = T.Cena, R = C.renderer; if (!R) { quente = null; return; } const t = Tb.nova(null, { povo: 'romano' }), g = new THREE.Group(), u = Pl.nova('romano', true),
      um = { uMed: { value: Pl.liso('n', 128, 128, 0) }, uMedR: { value: Pl.liso('n', 128, 128, 0) }, uNum: { value: Pl.liso('m', 0, 0, 0) }, uCorN: { value: CORN.normal.clone() }, uBeiraN: { value: BEIRA.clone() },
        uMetal: t.u.uMetal, uRar: t.u.uRar, uAcesa: t.u.uAcesa, uEsc: t.u.uEsc, uSom: t.u.uSom, uPulso: { value: 0 } };
    g.position.y = -60; const c = new THREE.Mesh(Fo.cacos(0).geo, Pl.material(u, true)); c.receiveShadow = c.castShadow = true; const m = new THREE.Mesh(Fo.moeda(), Pl.moeda(um)); m.receiveShadow = true;
      g.add(t.obj, c, m, new THREE.Mesh(Fo.halo(), Pl.halo(t.u))); C.cena.add(g); vivas.delete(t);
    const a = R.getRenderTarget(); try { R.setRenderTarget(C.Luz.alvo()); const p = R.compileAsync(C.cena, C.camera); R.setRenderTarget(a); await p; } catch (e) { T.erro('aquece', e); } g.visible = false;
      for (const q of [0, 1, 2]) { Fo.cacos(q); Fo.racha(q); }
  })());
  T.ouve('cena:qualidade', () => { quente = null; });
  const anima = (s, f, c) => T.Cena.anima(s, f, c || 'suave');
  T.Cena.cadaQuadro((dt, tt) => { Pl.tempo.value = tt % 3600; for (const t of vivas) t.quadro(); });

  // ------------------------------ a face num canvas ------------------------------
  // o Álbum e os prêmios pedem figuras paradas: a mesma tábua, a mesma luz, pintada à parte pela mesma placa e copiada; uma por vez.
  let est = null, fila = Promise.resolve(); const feitas = new Map();
  function estudio() {
    if (est && est.R === T.Cena.renderer) return est; if (est) est.fim(); let R = T.Cena.renderer, propria = null;
    if (!R) { propria = document.createElement('canvas'); propria.width = propria.height = 8; R = new THREE.WebGLRenderer({ canvas: propria, antialias: false }); }
    const s = new THREE.Scene(), cam = new THREE.OrthographicCamera(-.53, .53, .742, -.742, .1, 10); cam.position.z = 4; let env = T.Cena.Luz.env(), g = null; if (!env) { T.Cena.Luz.abre(R, new THREE.Scene());
      env = T.Cena.Luz.env(); }
    s.environment = env; s.environmentIntensity = .75; const L = new THREE.SpotLight(0xffd9ac, 95, 0, .5, .8, 2); L.position.set(-2.6, 3.6, 4.4); const f = new THREE.DirectionalLight(0x9db8f0, .5);
      f.position.set(3, 1, 2.4); const e = new THREE.DirectionalLight(0xffb070, .55); e.position.set(2, -2.4, 3); s.add(L, L.target, f, e);
    const u = { t: { value: null }, px: { value: new THREE.Vector2() } }, m = T.Cena.Luz.folha.mat(T.Cena.Luz.CURVA + `uniform sampler2D t;
void main() { vec4 c = texture( t, vUv ); vec3 r = gTom( c.rgb / max( c.a, .004 ) ); r = mix( r * 12.92, 1.055 * pow( max( r, vec3( 0. ) ), vec3( 1. / 2.4 ) ) - .055, step( vec3( .0031308 ), r ) ); cor = vec4( r, c.a ); }`, u);
    return (est = { R, s, cam, m, u, fim() { m.dispose(); } });
  }
  Tb.face = function (id, larg, o) {
    o = o || {}; larg = Math.round(larg || 300); const k = [id, larg, o.ouro ? 1 : 0, o.sombra ? 1 : 0, o.acesa ? 1 : 0].join('|'); if (!o.gira && feitas.has(k)) { const c = feitas.get(k); feitas.delete(k);
      feitas.set(k, c); return Promise.resolve(copia(c)); }
    const vez = fila.then(async () => {
      const t = Tb.nova(id, { ouro: o.ouro }); await t.pronta; const E = estudio(), R = E.R, w = larg, h = Math.round(larg * 1.4), S = w < 420 ? 2 : 1.5;
        t.obj.rotation.set(o.gira ? o.gira.x || 0 : 0, o.gira ? o.gira.y || 0 : 0, 0); if (o.sombra) t.sombra(1); if (o.acesa) t.acende(1); t.perto(w >= 200 ? .8 : 0); E.s.add(t.obj);
      const W = Math.round(w * S), H = Math.round(h * S), A = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }), B = new THREE.WebGLRenderTarget(w, h, {}), ca = new THREE.Color(),
        al = R.getClearAlpha(); R.getClearColor(ca); const sm = R.shadowMap.enabled, rt = R.getRenderTarget(); R.setClearColor(0, 0); R.shadowMap.autoUpdate = false;
      try { E.cam.zoom = 1; R.setRenderTarget(A); R.clear(); R.render(E.s, E.cam); E.u.t.value = A.texture; A.texture.minFilter = THREE.LinearFilter; T.Cena.Luz.folha.passa2(R, E.m, B);
        const d = new Uint8Array(w * h * 4); R.readRenderTargetPixels(B, 0, 0, w, h, d);
        const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), im = g.createImageData(w, h);
          for (let y = 0; y < h; y++) im.data.set(d.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4); g.putImageData(im, 0, 0);
            if (!o.gira) { feitas.set(k, c); if (feitas.size > 60) feitas.delete(feitas.keys().next().value); } return copia(c);
      } finally { R.setRenderTarget(rt); R.setClearColor(ca, al); R.shadowMap.enabled = sm; R.shadowMap.autoUpdate = true; A.dispose(); B.dispose(); t.solta(); }
    }); fila = vez.catch(e => { T.erro('face', e); }); return vez;
  };
  const copia = c => { const d = document.createElement('canvas'); d.width = c.width; d.height = c.height; d.getContext('2d').drawImage(c, 0, 0); return d; };
  T.ouve('cena:voltou', () => { feitas.clear(); });
  T.ouve('cena:qualidade', () => { for (const t of vivas) { const m = t.corpo.material; if (Pl.pobre()) m.defines.POBRE = 1; else delete m.defines.POBRE; m.needsUpdate = true; } });
})(window.T = window.T || {});
