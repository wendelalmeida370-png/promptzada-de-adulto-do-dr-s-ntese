'use strict';
// ============================================================
//  tabuleta-quebra: a tábua que se parte. Vinte cacos com espessura, a
//  pintura ainda neles, voam do ponto do golpe, batem na mesa com peso (cada
//  um cai com a quina que chega primeiro), sossegam e viram pó.
// ============================================================
(function (T) {
  const Tb = T.Tabuleta, G = 8.6, v = () => new THREE.Vector3(), q0 = new THREE.Quaternion();
  let pol = null;                                             // o pó: um material para todos
  function po(n) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('vida', new THREE.BufferAttribute(new Float32Array(n), 1));
      g.setAttribute('tam', new THREE.BufferAttribute(new Float32Array(n), 1)); g.boundingSphere = new THREE.Sphere(v(), 1e4);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { cor: { value: new THREE.Color() }, px: { value: 1 } },
      vertexShader: 'attribute float vida;\nattribute float tam;\nuniform float px;\nvarying float vV;\nvoid main() { vV = vida; vec4 p = modelViewMatrix * vec4( position, 1. ); gl_Position = projectionMatrix * p; gl_PointSize = max( 1., tam * px / - p.z ); }',
      fragmentShader: 'uniform vec3 cor;\nvarying float vV;\nvoid main() { float d = length( gl_PointCoord - .5 ) * 2.; if ( vV <= 0. || d > 1. ) discard; gl_FragColor = vec4( cor, ( 1. - d ) * ( 1. - d ) * vV );\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
    const p = new THREE.Points(g, m); p.renderOrder = 4; p.userData.semToque = true; p.raycast = () => { }; p.frustumCulled = false; return p;
  }
  Tb.Quebra = function (t, qual, o) {
    if (t.cacos) return t.cacos.fim; const K = Tb.Forma.cacos(qual), C = T.Cena, u0 = t.u, u = Object.assign({}, u0), base = Tb.Pele.nova(t.povo, true); u.uCq = base.uCq; u.uCp = base.uCp; u.uPoC = base.uPoC;
      u.uAcesa = { value: u0.uAcesa.value }; u.uBrilho = { value: 0 }; u.uRacha = { value: 0 }; u.uPerto = { value: 0 }; u.uDiss = { value: 0 };
    const mat = Tb.Pele.material(u, true), fundo = Tb.Pele.fundo(u), m = new THREE.Mesh(K.geo, mat); m.customDepthMaterial = fundo; m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
      m.userData.semToque = true; m.raycast = () => { };
    t.obj.updateMatrixWorld(true); const P0 = v(), Q0 = new THREE.Quaternion(), S0 = v(); t.obj.matrixWorld.decompose(P0, Q0, S0); const esc = S0.x, chao = o.chao == null ? .012 : o.chao,
      f = (o.forca == null ? 1 : o.forca) * esc, A = new T.Acaso((T.semente(t.id || t.povo) ^ (C.t * 1000)) | 0), rr = (a, b) => a + (b - a) * A.um();
    // de onde vem o golpe: um ponto do mundo; sem ele, do meio da cara
    const n0 = v().set(0, 0, 1).applyQuaternion(Q0), alvo = v().set(K.alvo[0], K.alvo[1], 0).multiplyScalar(esc).applyQuaternion(Q0).add(P0),
      dir = o.de ? v().set(P0.x - o.de.x, 0, P0.z - o.de.z) : v().copy(n0).multiplyScalar(-.4); if (dir.lengthSq() > 1e-6) dir.normalize(); dir.y = 0;
    const L = K.lista.map((c, i) => {
      const p = v().set(c.x, c.y, 0).multiplyScalar(esc).applyQuaternion(Q0).add(P0), fora = v().subVectors(p, alvo), d = fora.length() / esc, forte = f * (1.9 * Math.exp(-d * 1.7) + .55),
        leve = 1 + .5 * (.03 / Math.max(.01, c.area)); fora.normalize();
      const vel = fora.multiplyScalar(forte * rr(.5, 1.05) * Math.min(1.7, leve)).addScaledVector(dir, f * rr(.4, 1.2) * (1 - Math.min(.7, d))).addScaledVector(n0, f * rr(-.1, .5));
        vel.y = Math.abs(vel.y) * .4 + f * rr(1.0, 2.7) * Math.min(1.5, leve) * (.4 + Math.exp(-d * 1.4));
      return { c, i, p, q: Q0.clone(), v: vel, w: v().set(rr(-1, 1), rr(-.6, .6), rr(-1, 1)).multiplyScalar(f / esc * (4.5 + 8 * Math.exp(-d)) * Math.min(1.8, leve)), quieto: 0, raio: c.raio * esc, morre: rr(0, .5),
        dt0: rr(0, .02) * d * 8 };
    });
    const N = 150, pp = po(N), pa = pp.geometry.attributes, gr = []; pp.material.uniforms.cor.value.copy(u0.uLadoC.value).multiplyScalar(.8); for (let i = 0; i < N; i++) { gr.push({ v: v(), t: 9, d: 1 });
      pa.vida.array[i] = 0; } let prox = 0;
    const grao = (x, y, z, n, k, sobe) => { while (n-- > 0) { const g = gr[prox], i = prox; prox = (prox + 1) % N; g.t = 0; g.d = rr(.5, 1.3); g.a = k;
      pa.position.setXYZ(i, x + rr(-.06, .06), y + rr(0, .04), z + rr(-.06, .06)); g.v.set(rr(-.5, .5), sobe * rr(.2, 1), rr(-.5, .5)); pa.tam.array[i] = rr(.02, .07); g.s = pa.tam.array[i]; } };
    grao(alvo.x, alvo.y + .02, alvo.z, 50, .55, .9);
    const escreve = () => { for (const c of L) { u.uCq.value[c.i].set(c.q.x, c.q.y, c.q.z, c.q.w); u.uCp.value[c.i].set(c.p.x, c.p.y, c.p.z, esc); } };
    const r = v(), vp = v(), J = v(), Z = .0375 * esc; let tt = 0, fora = false, ok; const fim = new Promise(s => { ok = s; });
    function passo(h) {
      for (const c of L) {
        if (tt < c.dt0) continue; if (c.quieto > .35) continue; c.v.y -= G * esc * h; c.p.addScaledVector(c.v, h); const w = c.w.length();
          if (w > 1e-4) { q0.setFromAxisAngle(J.copy(c.w).multiplyScalar(1 / w), w * h); c.q.premultiply(q0).normalize(); }
        if (c.p.y - c.raio - Z > chao) continue; let toca = 0; const I = c.raio * c.raio * .32 + Z * Z;
        for (const a of c.c.pts) for (const s of [Z, -Z]) {     // cada quina que passou do tampo empurra de volta: é o que faz tombar e assentar
          r.set(a[0] * esc, a[1] * esc, s).applyQuaternion(c.q); const y = c.p.y + r.y - chao; if (y > 0) continue; toca++; if (y < -.001) c.p.y -= y * .55; vp.crossVectors(c.w, r).add(c.v); if (vp.y >= 0) continue;
          const rx = r.x * r.x + r.z * r.z, e = vp.y < -.9 ? .26 : 0, j = -(1 + e) * vp.y / (1 + rx / I); J.set(0, j, 0); const at = Math.min(.42 * j, Math.hypot(vp.x, vp.z) * .5), l = Math.hypot(vp.x, vp.z) || 1;
            J.x = -vp.x / l * at; J.z = -vp.z / l * at;
          if (vp.y < -1.3 && !c.pou) { c.pou = 1; grao(c.p.x, chao + .01, c.p.z, 3, .34, .35); if (o.bate) o.bate(c.p, -vp.y * c.c.area); } c.v.add(J); c.w.add(vp.crossVectors(r, J).multiplyScalar(1 / I));
        }
        if (toca) { c.v.multiplyScalar(1 - 2.2 * h); c.w.multiplyScalar(1 - 5.5 * h); if (c.v.lengthSq() < .02 * esc && c.w.lengthSq() < .6) c.quieto += h; else c.quieto = Math.max(0, c.quieto - h * .5); }
      }
    }
    const desfaz = C.cadaQuadro(dt => {
      let h = Math.min(dt, .1); while (h > 1e-5) { const s = Math.min(h, 1 / 120); tt += s; passo(s); h -= s; } u.uAcesa.value *= Math.exp(-dt * 2.2);
      let vivos = 0; for (const c of L) { const k = T.prende((tt - 1.25 - c.morre) / .85, 0, 1); u.uPoC.value[c.i] = k; if (k < 1) vivos++;
        if (k > .05 && k < .8 && A.um() < dt * 22) grao(c.p.x + rr(-.5, .5) * c.raio, c.p.y + .02, c.p.z + rr(-.5, .5) * c.raio, 1, .30, .5); }
      for (let i = 0; i < N; i++) { const g = gr[i]; if (g.t >= g.d) { pa.vida.array[i] = 0; continue; } g.t += dt; const k = g.t / g.d; g.v.multiplyScalar(1 - 1.8 * dt); g.v.y -= .35 * dt;
        pa.position.array[i * 3] += g.v.x * dt; pa.position.array[i * 3 + 1] = Math.max(chao + .004, pa.position.array[i * 3 + 1] + g.v.y * dt); pa.position.array[i * 3 + 2] += g.v.z * dt;
          pa.vida.array[i] = g.a * (1 - k) * Math.min(1, k * 8); pa.tam.array[i] = g.s * (1 + k * 1.8); }
      pa.position.needsUpdate = pa.vida.needsUpdate = pa.tam.needsUpdate = true; pp.material.uniforms.px.value = C.alt * C.dpr / (2 * Math.tan(C.camera.fov * Math.PI / 360)); escreve(); if (!vivos && tt > 2.6) acaba();
    });
    function acaba() { if (fora) return; fora = true; desfaz(); if (m.parent) m.parent.remove(m); if (pp.parent) pp.parent.remove(pp); mat.dispose(); fundo.dispose(); pp.geometry.dispose(); pp.material.dispose();
      t.obj.visible = false; ok(); }
    escreve(); C.cena.add(m, pp); t.esconde(true); t.cacos = { solta: acaba, fim, malha: m, lista: L }; return fim;
  };
})(window.T = window.T || {});
