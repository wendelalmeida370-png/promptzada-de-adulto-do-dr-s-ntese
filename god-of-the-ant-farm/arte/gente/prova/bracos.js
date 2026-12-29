// bracos: as mãos do par e a caneca dele, que o bracos.py escreveu (bracos-<pessoa>.js, caneca.js). A parte «bracos» tem a matéria da pele, a mesma do rosto (pele.js, GP.materialDaPele(c, 'braco')), se
// as figuras dela estiverem na mesa (pele-fig-braco-<pessoa>.js, do pele.py); sem elas vem em barro, com o relevo (e com uma
// demão lisa do tom da pele, se a cabeça já vier pintada) — a geometria e a figura são as mesmas portas da cabeça: GP.malhaDe(c, 'bracos') e GP.relevoDe(c, 'bracos') —; a
// «caneca» vem pronta: barro cozido, engobe escuro por fora até onde a mão do oleiro o mergulhou, gasto no lábio por onde ele bebe. As duas estão no
// quadro da pessoa, no gesto: a caneca não segue a mão sozinha — quem mexer o braço leva-a pelo pulso (linhas-braco-pai.json: d.toca).
// A parte «ombros» não desenha nada: a cada quadro vira os braços (e a caneca) com o pano, pelo c.vida.ombros, e o alto deles respira com ele (c.vida.respira); vale para a malha de nome «bracos», seja de quem for a matéria.
(function () {
  const GP = window.__GP;
  const sombra = [['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ...GP.recebe];
  // (a first coat, only so that a painted head does not stand on grey arms before the skin's hand comes: one tone a person — what pele.py says of the quiet skin, a breath more of sun —, turned a little by zone, in the light as skin takes it)
  const TOM = { pai: [184, 142, 120], filha: [206, 167, 148] }, UM = [1, 1, 1], ZONA = { 8: [1.04, 0.95, 0.96], 9: [1.09, 1.07, 1.06], 10: [1.05, 0.95, 0.92], 12: [0.98, 0.84, 0.81], 13: [0.93, 0.97, 1.0] };
  const pele = [sombra[0], ...(GP.acesaCom ? GP.acesaCom('directLight.color *= gpManda( gxWP, gxNW, directLight.direction );') : GP.recebe),
    ['v', '#include <common>', '#include <common>\nattribute float gpLa;\nvarying float vgLa;\n'], ['v', '#include <begin_vertex>', '#include <begin_vertex>\nvgLa = gpLa;\n'], ['f', '#include <common>', '#include <common>\nvarying float vgLa;\n'],
    // (in a hollow — between two fingers, under the other hand, in the mouth of a sleeve — the light has been through flesh: warm and dark, by the law of pele.js)
    ['f', '#include <aomap_fragment>', `{
	float a = 1.0 - 0.6 * vgLa;
#ifdef USE_AOMAP
	a *= texture2D( aoMap, vAoMapUv ).r;
#endif
	a = pow( a, 0.8 ); vec3 al = min( material.diffuseColor * vec3( 1.15, 1.0, 0.95 ), vec3( 0.9 ) );
	vec3 cova = max( vec3( a ), ( ( a * ( 2.0404 * al - 0.3324 ) + ( - 4.7951 * al + 0.6417 ) ) * a + ( 2.7552 * al + 0.6903 ) ) * a );
	reflectedLight.indirectDiffuse *= cova; reflectedLight.directDiffuse *= mix( vec3( 1.0 ), cova, 0.45 ); reflectedLight.indirectSpecular *= a;
}
`]];
  // the turn of the shoulders (c.vida.ombros: radians, toward the person's left) as the clothes take it (pano.js): nothing at the cord, whole a span above it. An arm goes with its sleeve down to the elbow, and from there on with its
  // own hand: the two hands that touch stay where they are, and so does the one that hangs; the one with the mug goes in one piece. Two forms, the first and the second step of a small turn, so that every pass that draws the arms
  // knows them — the shade's too. And a third, the breath: the shoulder and the upper arm rise with the wool that covers them, and it is gone a finger above the elbow — nothing a hand touches breathes.
  const sst = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const daMao = (c, b) => { const cin = (c.pac('pano:' + c.quem) || {}).cinto || 1.05; return b.gesto === 'caneca' ? sst(cin, cin + 0.24, b.juntas.pulso[1]) : 0; };
  GP.giroDosBracos = function (c, g, d) {
    const L = (d.bracos || []).filter(b => b.juntas); if (!L.length) return; const X = c.THREE, P = g.attributes.position.array, N = g.attributes.normal.array, A = [0, 1, 2, 3, 4, 5].map(() => new Float32Array(P.length)), cin = (c.pac('pano:' + c.quem) || {}).cinto || 1.05;
    // (how near a point is to a bone, and how far along it)
    const osso = (p, a, b) => { const u = b.map((v, k) => v - a[k]), l = u[0] ** 2 + u[1] ** 2 + u[2] ** 2, t = ((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1] + (p[2] - a[2]) * u[2]) / l, q = Math.max(0, Math.min(1, t)); return [Math.hypot(...p.map((v, k) => v - a[k] - u[k] * q)), t]; };
    for (const b of L) { const { ombro, cotovelo, pulso } = b.juntas, m = daMao(c, b); for (let i = b.pontos[0]; i < b.pontos[0] + b.pontos[1]; i++) {
      const j = i * 3, p = [P[j], P[j + 1], P[j + 2]], [d1] = osso(p, ombro, cotovelo), [d2, t] = osso(p, cotovelo, pulso), q = d2 < d1 ? sst(0.25, 0.8, t) : 0, w = (1 - q) * sst(cin, cin + 0.24, p[1]) + q * m;
      const r = d2 < d1 && t > 0 ? 0 : sst(cotovelo[1] + 0.01, cotovelo[1] + 0.11, p[1]), s = r ? GP.sopro(p, cin) : p; for (let k = 0; k < 3; k++) A[4][j + k] = r ? r * s[k] : 0;
      for (const [V, k] of [[P, 0], [N, 1]]) { A[k][j] = w * V[j + 2]; A[k][j + 2] = -w * V[j]; A[k + 2][j] = -w * w * V[j] / 2; A[k + 2][j + 2] = -w * w * V[j + 2] / 2; } } }
    const at = (a, nome) => { const o = new X.BufferAttribute(a, 3); o.name = nome; return o; }; g.morphAttributes.position = [at(A[0], 'ombros'), at(A[2], 'ombros2'), at(A[4], 'respira')]; g.morphAttributes.normal = [at(A[1], 'ombros'), at(A[3], 'ombros2'), at(A[5], 'respira')]; g.morphTargetsRelative = true;
  };
  GP.parte('ombros', {
    ordem: 90,
    faz: () => null,
    cada(c) {
      const a = (c.vida && c.vida.ombros) || 0; c.grupo.traverse(o => {
        if (o.name === 'bracos' && o.geometry.morphAttributes.position) { if (!o.morphTargetInfluences) o.updateMorphTargets(); const w = o.morphTargetInfluences, D = o.morphTargetDictionary; if (D.ombros !== undefined) { w[D.ombros] = a; w[D.ombros2] = a * a; } }
        if (o.name === 'caneca') { const b = ((c.pac('bracos:' + c.quem) || {}).bracos || []).find(b => b.gesto === 'caneca' && b.juntas); o.rotation.y = b ? a * daMao(c, b) : 0; } });
    },
  });
  GP.parte('bracos', {
    ordem: 12,
    faz(c) {
      const g = GP.malhaDe(c, 'bracos'); if (!g) return null; const X = c.THREE, pintada = GP.materialDaPele && GP.materialDaPele(c, 'braco'); if (pintada) { const o = new X.Mesh(g, pintada); o.name = 'bracos'; return GP.dobroDe(c, o, c.pac('bracos:' + c.quem)); }
      const tom = c.pac('pelefig:' + c.quem) && TOM[c.quem], m = new X.MeshStandardMaterial({ color: 0x9a958c, roughness: 0.85, metalness: 0, normalMap: GP.relevoDe(c, 'bracos') });
      if (tom) { const z = g.attributes.gpZona.array, C = new Float32Array(z.length * 3), t = new X.Color().setRGB(...tom.map(v => v / 255), X.SRGBColorSpace).toArray(); for (let i = 0; i < z.length; i++) for (let k = 0; k < 3; k++) C[i * 3 + k] = t[k] * (ZONA[z[i]] || UM)[k]; g.setAttribute('color', new X.BufferAttribute(C, 3)); m.vertexColors = true; m.color.set(0xffffff); m.roughness = 0.58; const ceu = c.pac('bracos:' + c.quem).ceu; if (ceu) m.aoMap = GP.imagem(ceu, { aniso: 8 }); }
      m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, tom ? pele : sombra); }; m.customProgramCacheKey = () => (tom ? 'gp:bracos-tom' : 'gp:pele-barro'); const o = new X.Mesh(g, m); o.name = 'bracos'; return GP.dobroDe(c, o, c.pac('bracos:' + c.quem));
    },
  });
  GP.parte('caneca', {
    ordem: 14,
    faz(c) {
      const d = c.pac('caneca'); if (!d || c.quem !== 'pai') return null; const X = c.THREE, g = GP.malhaDe({ THREE: X, quem: 'pai', nivel: c.nivel, pac: () => d }, 'caneca'), f = (k, o) => GP.imagem(d[k], Object.assign({ repete: true }, o));
      const m = new X.MeshStandardMaterial({ map: f('cor', { cor: true }), normalMap: f('relevo'), roughnessMap: f('orm'), roughness: 1, metalness: 0 });
      // (one picture for the sky and for the roughness: the sky is read from the roughness' own reading)
      m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, [...sombra, ['f', '#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= texelRoughness.r;\nreflectedLight.indirectSpecular *= texelRoughness.r;\n']]); }; m.customProgramCacheKey = () => 'gp:caneca'; const o = new X.Mesh(g, m); o.name = 'caneca'; return GP.dobroDe(c, o, d);
    },
  });
})();
