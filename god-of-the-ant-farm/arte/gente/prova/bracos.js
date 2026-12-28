// bracos: as mãos do par e a caneca dele, que o bracos.py escreveu (bracos-<pessoa>.js, caneca.js). A parte «bracos» vem em barro, com o relevo, até a
// mão da pele lhe dar matéria — a geometria e a figura são as mesmas portas da cabeça: GP.malhaDaPele(c, 'bracos') e GP.relevoDaPele(c, 'bracos') —; a
// «caneca» vem pronta: barro cozido, engobe escuro por fora até onde a mão do oleiro o mergulhou, gasto no lábio por onde ele bebe. As duas estão no
// quadro da pessoa, no gesto: a caneca não segue a mão sozinha — quem mexer o braço leva-a pelo pulso (linhas-braco-pai.json: d.toca).
(function () {
  const GP = window.__GP;
  const sombra = [['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ...GP.recebe];
  GP.parte('bracos', {
    ordem: 12,
    faz(c) {
      const g = GP.malhaDaPele(c, 'bracos'); if (!g) return null; const X = c.THREE, m = new X.MeshStandardMaterial({ color: 0x9a958c, roughness: 0.85, metalness: 0, normalMap: GP.relevoDaPele(c, 'bracos') });
      m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, sombra); }; m.customProgramCacheKey = () => 'gp:pele-barro'; const o = new X.Mesh(g, m); o.name = 'bracos'; return o;
    },
  });
  GP.parte('caneca', {
    ordem: 14,
    faz(c) {
      const d = c.pac('caneca'); if (!d || c.quem !== 'pai') return null; const X = c.THREE, g = GP.malhaDaPele({ THREE: X, quem: 'pai', nivel: c.nivel, pac: () => d }), f = (k, o) => GP.imagem(d[k], Object.assign({ repete: true }, o));
      const m = new X.MeshStandardMaterial({ map: f('cor', { cor: true }), normalMap: f('relevo'), roughnessMap: f('orm'), roughness: 1, metalness: 0 });
      // (one picture for the sky and for the roughness: the sky is read from the roughness' own reading)
      m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, [...sombra, ['f', '#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= texelRoughness.r;\nreflectedLight.indirectSpecular *= texelRoughness.r;\n']]); }; m.customProgramCacheKey = () => 'gp:caneca'; const o = new X.Mesh(g, m); o.name = 'caneca'; return o;
    },
  });
})();
