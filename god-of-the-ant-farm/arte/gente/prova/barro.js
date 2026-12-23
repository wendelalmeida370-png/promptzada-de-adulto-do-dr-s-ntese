// barro: a parte mais simples do palco (palco.js) — a escultura do primeiro portão, em barro, dentro do motor do jogo. Serve de molde para
// as outras partes e de régua: a mesma forma, na mesma luz, sem matéria nenhuma. O pacote é do empacota.py: { v, n, i } em base64.
(function () {
  const GP = window.__GP;
  GP.parte('barro', {
    ordem: 0,
    faz(c) {
      const d = c.pac(c.quem); if (!d || !d.v) return null; const X = c.THREE, g = new X.BufferGeometry(), n = d.nv;
      const q = GP.abre(d.v, Uint16Array), p = new Float32Array(n * 3); for (let k = 0; k < 3; k++) { const a = d.caixa[k], s = (d.caixa[k + 3] - a) / 65535; for (let i = 0; i < n; i++) p[i * 3 + k] = a + q[i * 3 + k] * s; }
      const m = GP.abre(d.n, Int8Array), nn = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) nn[i] = m[i] / 127;
      g.setAttribute('position', new X.BufferAttribute(p, 3)); g.setAttribute('normal', new X.BufferAttribute(nn, 3)); g.setIndex(new X.BufferAttribute(GP.abre(d.i, Uint32Array), 1));
      // (the mould of every material of the stage: the engine's own standard one, its program patched — each patch in its place or said out loud)
      const m2 = new X.MeshStandardMaterial({ color: 0x9a958c, roughness: 0.85, metalness: 0 }); m2.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, [['f', '#include <common>', '#include <common>'], ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ...GP.recebe]); }; m2.customProgramCacheKey = () => 'gp:barro';
      return new X.Mesh(g, m2);
    },
  });
})();
