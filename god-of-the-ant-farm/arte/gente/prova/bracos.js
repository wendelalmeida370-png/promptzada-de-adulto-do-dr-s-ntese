// bracos: as mãos do par e a caneca dele, que o bracos.py escreveu (bracos-<pessoa>.js, caneca.js). A parte «bracos» vem em barro, com o relevo, até a
// mão da pele lhe dar matéria — a geometria e a figura são as mesmas portas da cabeça: GP.malhaDe(c, 'bracos') e GP.relevoDe(c, 'bracos') —; a
// «caneca» vem pronta: barro cozido, engobe escuro por fora até onde a mão do oleiro o mergulhou, gasto no lábio por onde ele bebe. As duas estão no
// quadro da pessoa, no gesto: a caneca não segue a mão sozinha — quem mexer o braço leva-a pelo pulso (linhas-braco-pai.json: d.toca).
// A parte «ombros» não desenha nada: a cada quadro vira os braços (e a caneca) com o pano, pelo c.vida.ombros; vale para a malha de nome «bracos», seja de quem for a matéria.
(function () {
  const GP = window.__GP;
  const sombra = [['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ...GP.recebe];
  // the turn of the shoulders (c.vida.ombros: radians, toward the person's left) as the clothes take it (pano.js): nothing at the cord, whole a span above it. An arm goes with its sleeve down to the elbow, and from there on with its
  // own hand: the two hands that touch stay where they are, and so does the one that hangs; the one with the mug goes in one piece. Two forms, the first and the second step of a small turn, so that every pass that draws the arms
  // knows them — the shade's too.
  const sst = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const daMao = (c, b) => { const cin = (c.pac('pano:' + c.quem) || {}).cinto || 1.05; return b.gesto === 'caneca' ? sst(cin, cin + 0.24, b.juntas.pulso[1]) : 0; };
  GP.giroDosBracos = function (c, g, d) {
    const L = (d.bracos || []).filter(b => b.juntas); if (!L.length) return; const X = c.THREE, P = g.attributes.position.array, N = g.attributes.normal.array, A = [0, 1, 2, 3].map(() => new Float32Array(P.length)), cin = (c.pac('pano:' + c.quem) || {}).cinto || 1.05;
    // (how near a point is to a bone, and how far along it)
    const osso = (p, a, b) => { const u = b.map((v, k) => v - a[k]), l = u[0] ** 2 + u[1] ** 2 + u[2] ** 2, t = ((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1] + (p[2] - a[2]) * u[2]) / l, q = Math.max(0, Math.min(1, t)); return [Math.hypot(...p.map((v, k) => v - a[k] - u[k] * q)), t]; };
    for (const b of L) { const { ombro, cotovelo, pulso } = b.juntas, m = daMao(c, b); for (let i = b.pontos[0]; i < b.pontos[0] + b.pontos[1]; i++) {
      const j = i * 3, p = [P[j], P[j + 1], P[j + 2]], [d1] = osso(p, ombro, cotovelo), [d2, t] = osso(p, cotovelo, pulso), q = d2 < d1 ? sst(0.25, 0.8, t) : 0, w = (1 - q) * sst(cin, cin + 0.24, p[1]) + q * m;
      for (const [V, k] of [[P, 0], [N, 1]]) { A[k][j] = w * V[j + 2]; A[k][j + 2] = -w * V[j]; A[k + 2][j] = -w * w * V[j] / 2; A[k + 2][j + 2] = -w * w * V[j + 2] / 2; } } }
    const at = (a, nome) => { const o = new X.BufferAttribute(a, 3); o.name = nome; return o; }; g.morphAttributes.position = [at(A[0], 'ombros'), at(A[2], 'ombros2')]; g.morphAttributes.normal = [at(A[1], 'ombros'), at(A[3], 'ombros2')]; g.morphTargetsRelative = true;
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
      const g = GP.malhaDe(c, 'bracos'); if (!g) return null; const X = c.THREE, m = new X.MeshStandardMaterial({ color: 0x9a958c, roughness: 0.85, metalness: 0, normalMap: GP.relevoDe(c, 'bracos') });
      m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, sombra); }; m.customProgramCacheKey = () => 'gp:pele-barro'; const o = new X.Mesh(g, m); o.name = 'bracos'; return o;
    },
  });
  GP.parte('caneca', {
    ordem: 14,
    faz(c) {
      const d = c.pac('caneca'); if (!d || c.quem !== 'pai') return null; const X = c.THREE, g = GP.malhaDe({ THREE: X, quem: 'pai', nivel: c.nivel, pac: () => d }, 'caneca'), f = (k, o) => GP.imagem(d[k], Object.assign({ repete: true }, o));
      const m = new X.MeshStandardMaterial({ map: f('cor', { cor: true }), normalMap: f('relevo'), roughnessMap: f('orm'), roughness: 1, metalness: 0 });
      // (one picture for the sky and for the roughness: the sky is read from the roughness' own reading)
      m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, [...sombra, ['f', '#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= texelRoughness.r;\nreflectedLight.indirectSpecular *= texelRoughness.r;\n']]); }; m.customProgramCacheKey = () => 'gp:caneca'; const o = new X.Mesh(g, m); o.name = 'caneca'; return o;
    },
  });
})();
