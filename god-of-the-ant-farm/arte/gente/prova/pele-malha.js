// pele-malha: a malha da pele que o malha.py escreveu (pac/pele-<pessoa>.js), pronta para quem lhe dá matéria. Traz duas coisas:
//   GP.malhaDaPele(c)   → a geometria da pessoa no nível de c.nivel: position, normal, uv, tangent, gpZona (0 pele, 1 lábio, 2 borda da
//                         pálpebra, 3 canto rosado, 4 narina, 5 couro cabeludo, 6 orelha, 7 pescoço), e as formas como alvos com nome
//                         (pisca1, pisca2, pisca3: o arco sobre o globo; olha_baixo, sorriso, respira), a posição e a normal, relativas.
//   GP.malhaDe(c, 'bracos')   os braços e as mãos (bracos-<pessoa>.js), do mesmo modo; as formas são só as do giro dos ombros (bracos.js); gpZona: 0 pele, 8 unha, 9 lua da
//                         unha, 10 palma, 11 costas da mão, 12 nó dos dedos, 13 veia; userData.bracos: que triângulos são de cada braço.
//                         (É outra porta porque a vida.js põe o sorriso por cima da malhaDaPele, e essa é só da cabeça.)
//   GP.vidaDaPele(malha, c.vida)   põe nela o piscar, o olhar para baixo, o sorriso e a respiração do momento (chama-se no `cada`).
//   GP.relevoDaPele(c)  → a figura do relevo (a normal na tangente), a que o campo tem e os triângulos não; GP.relevoDe(c, 'bracos') a dos braços.
// O v da uv cresce para baixo no quadro: a linha 0 de uma figura do assado é v = 0, e a textura vai sem virar (flipY = false).
// E a parte «pele» em barro, com o relevo e um globo liso no lugar do olho enquanto ninguém traz o seu: é trocada pela da mão da pele.
(function () {
  const GP = window.__GP, FORMAS = ['pisca1', 'pisca2', 'pisca3', 'olha_baixo', 'sorriso', 'respira'];
  // THE BREATH, for all that lies on the breast — the wool, the string of beads —: the way a point of the skin goes when the breath is taken in (metres, c.vida.respira times), the very sum of formas.py (respira), and under the skin's edge the breast
  // that swells, gone at the cord. With a breath of its own the wool stayed behind the shoulders, and the skin came through it
  GP.GLSL.sopro = `
vec3 gpSopro( vec3 p, float cinto ) {
	vec3 q = ( p - vec3( 0.0, 1.7, 0.0 ) ) / 0.93; float a = abs( q.x ), f = smoothstep( - 0.055, 0.020, q.z ), o = 1.0 - smoothstep( - 0.196, - 0.140, q.y ), c = ( q.y + 0.178 + 0.02 * a ) / 0.013; c = exp( - c * c ) * smoothstep( 0.006, 0.024, a ) * f;
	vec3 e = ( p - vec3( 0.0, 1.36, 0.06 ) ) / vec3( 0.20, 0.17, 0.16 );
	return 0.00093 * smoothstep( cinto, cinto + 0.24, p.y ) * vec3( sign( q.x ) * 0.5 * o * smoothstep( 0.04, 0.13, a ), 1.9 * o * ( 0.55 + 0.45 * smoothstep( 0.02, 0.11, a ) ) + 0.4 * c, 2.3 * ( 1.0 - smoothstep( - 0.225, - 0.172, q.y ) ) * f + 0.9 * c + 1.2 * exp( - dot( e, e ) ) * smoothstep( 0.0, 0.06, 1.46 - p.y ) );
}
`;
  // (the same, for who writes a form by points: gpSopro line by line)
  const lisa = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  GP.sopro = function (p, cinto) {
    const q = [p[0] / 0.93, (p[1] - 1.7) / 0.93, p[2] / 0.93], a = Math.abs(q[0]), f = lisa(-0.055, 0.020, q[2]), o = 1 - lisa(-0.196, -0.140, q[1]), c = Math.exp(-(((q[1] + 0.178 + 0.02 * a) / 0.013) ** 2)) * lisa(0.006, 0.024, a) * f,
      e = Math.exp(-((p[0] / 0.20) ** 2 + ((p[1] - 1.36) / 0.17) ** 2 + ((p[2] - 0.06) / 0.16) ** 2)) * lisa(0, 0.06, 1.46 - p[1]), w = 0.00093 * lisa(cinto, cinto + 0.24, p[1]);
    return [w * Math.sign(p[0]) * 0.5 * o * lisa(0.04, 0.13, a), w * (1.9 * o * (0.55 + 0.45 * lisa(0.02, 0.11, a)) + 0.4 * c), w * (2.3 * (1 - lisa(-0.225, -0.172, q[1])) * f + 0.9 * c + 1.2 * e)];
  };
  GP.malhaDe = function (c, nome) {
    const d = c.pac(nome + ':' + c.quem); if (!d) return null; const X = c.THREE, n = d.nv, g = new X.BufferGeometry(), p = new Float32Array(n * 3), q = GP.abre(d.v, Uint16Array), nn = new Float32Array(n * 3), m = GP.abre(d.n, Int16Array), u = new Float32Array(n * 2), uq = GP.abre(d.uv, Uint16Array), t = new Float32Array(n * 4), tq = GP.abre(d.t, Int16Array);
    for (let k = 0; k < 3; k++) { const a = d.caixa[k], s = (d.caixa[k + 3] - a) / 65535; for (let i = 0; i < n; i++) { p[i * 3 + k] = a + q[i * 3 + k] * s; nn[i * 3 + k] = m[i * 3 + k] / 32767; } }
    for (let i = 0; i < n * 2; i++) u[i] = uq[i] / 65535; for (let i = 0; i < n * 4; i++) t[i] = tq[i] / 32767;
    const nv = d.niveis[Math.min(c.nivel || 0, d.niveis.length - 1)], I = GP.abre(nv.i, Uint32Array), I0 = c.nivel ? GP.abre(d.niveis[0].i, Uint32Array) : I;
    g.setAttribute('position', new X.BufferAttribute(p, 3)); g.setAttribute('normal', new X.BufferAttribute(nn, 3)); g.setAttribute('uv', new X.BufferAttribute(u, 2)); g.setAttribute('tangent', new X.BufferAttribute(t, 4)); g.setAttribute('gpZona', new X.BufferAttribute(new Float32Array(GP.abre(d.zona)), 1)); g.setIndex(new X.BufferAttribute(I, 1)); g.userData.bracos = nv.bracos || null; if (d.bracos && GP.giroDosBracos) GP.giroDosBracos(c, g, d); if (!d.formas.pisca) return g;
    // the forms: the way each moved point goes, and how its normal turns with it — found on the near triangles, only where something moves
    const alvo = (nome, f) => {
      const P = new Float32Array(n * 3), N = new Float32Array(n * 3); if (f) { const k = GP.abre(f.k, Uint32Array), w = GP.abre(f.d, Int16Array), mexe = new Uint8Array(n); for (let i = 0; i < k.length; i++) { mexe[k[i]] = 1; for (let j = 0; j < 3; j++) P[k[i] * 3 + j] = w[i * 3 + j] * f.e; }
        const A = new Float32Array(n * 3), B = new Float32Array(n * 3), soma = (O, a, b, e, por) => { const x = i => p[i] + (por ? P[i] : 0), ux = x(b * 3) - x(a * 3), uy = x(b * 3 + 1) - x(a * 3 + 1), uz = x(b * 3 + 2) - x(a * 3 + 2), vx = x(e * 3) - x(a * 3), vy = x(e * 3 + 1) - x(a * 3 + 1), vz = x(e * 3 + 2) - x(a * 3 + 2), nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz) || 1, an = Math.atan2(l, ux * vx + uy * vy + uz * vz) / l; O[a * 3] += nx * an; O[a * 3 + 1] += ny * an; O[a * 3 + 2] += nz * an; };
        for (let i = 0; i < I0.length; i += 3) { const a = I0[i], b = I0[i + 1], e = I0[i + 2]; if (!(mexe[a] || mexe[b] || mexe[e])) continue; soma(A, a, b, e); soma(A, b, e, a); soma(A, e, a, b); soma(B, a, b, e, 1); soma(B, b, e, a, 1); soma(B, e, a, b, 1); }
        for (let i = 0; i < n; i++) { if (!mexe[i]) continue; const j = i * 3, la = Math.hypot(A[j], A[j + 1], A[j + 2]), lb = Math.hypot(B[j], B[j + 1], B[j + 2]); if (la && lb) for (let k2 = 0; k2 < 3; k2++) N[j + k2] = B[j + k2] / lb - A[j + k2] / la; } }
      const a = new X.BufferAttribute(P, 3), b = new X.BufferAttribute(N, 3); a.name = b.name = nome; return [a, b]; };
    const F = d.formas, L = [alvo('pisca1', F.pisca[0]), alvo('pisca2', F.pisca[1]), alvo('pisca3', F.pisca[2]), ...FORMAS.slice(3).map(f => alvo(f, F[f]))]; g.morphAttributes.position = L.map(a => a[0]); g.morphAttributes.normal = L.map(a => a[1]); g.morphTargetsRelative = true; return g;
  };
  GP.malhaDaPele = c => GP.malhaDe(c, 'pele');
  // THE LIGHT DOUBLE: who is seen near throws her shade with the triangles of a farther level (the sheet of luz.js draws every mesh sixteen times over). The points are the same ones, with their forms: only the list of triangles changes. o.userData.dobro is what the sheet draws
  // in the place of o's own geometry
  GP.dobroDe = function (c, o, d, nivel = 1) {
    const g = o.geometry, q = d && d.niveis && d.niveis[nivel]; if (c.nivel || !q || !q.i) return o; const X = c.THREE, h = new X.BufferGeometry(); for (const k in g.attributes) h.setAttribute(k, g.attributes[k]); h.setIndex(new X.BufferAttribute(GP.abre(q.i, Uint32Array), 1));
    for (const k in g.morphAttributes) h.morphAttributes[k] = g.morphAttributes[k]; h.morphTargetsRelative = g.morphTargetsRelative; h.boundingBox = g.boundingBox; h.boundingSphere = g.boundingSphere; o.userData.dobro = h; return o;
  };
  // the blink is three pictures on the way, for the lid goes round the globe and not through it: between two of them, a straight line
  GP.vidaDaPele = function (o, v) {
    if (!o.morphTargetInfluences) o.updateMorphTargets(); const w = o.morphTargetInfluences, D = o.morphTargetDictionary; if (!w || !D) return; v = v || {}; const baixo = Math.max(0, Math.min(1, -((v.olhar && v.olhar[1]) || 0) / 30)), k = Math.max(0, Math.min(1, v.pisca || 0)) * 3, q = i => Math.max(0, 1 - Math.abs(k - i));
    w[D.pisca1] = q(1); w[D.pisca2] = q(2); w[D.pisca3] = k >= 3 ? 1 : q(3); w[D.olha_baixo] = baixo * (1 - k / 3); w[D.sorriso] = v.sorriso || 0; w[D.respira] = v.respira || 0;
  };
  GP.relevoDe = (c, nome) => GP.imagem(c.pac(nome + ':' + c.quem).relevo, { aniso: 8 }); GP.relevoDaPele = c => GP.relevoDe(c, 'pele');

  // (a globe of clay as a sculptor leaves it: the rim of the iris a groove, the pupil a hole; it looks where the eye rests)
  const globo = (c, e) => {
    const X = c.THREE, g = new X.SphereGeometry(e.r, 48, 64), p = g.attributes.position, q = new X.Vector3(), fi = Math.asin(e.iris_r / e.r), sst = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
    for (let i = 0; i < p.count; i++) { q.fromBufferAttribute(p, i); const f = Math.acos(Math.max(-1, Math.min(1, q.y / e.r))) / fi, r = 1 - 0.012 * (1 - sst(0, 0.1, Math.abs(f - 1))) - 0.085 * sst(0.44, 0.34, f); q.multiplyScalar(r); p.setXYZ(i, q.x, q.y, q.z); } g.computeVertexNormals();
    const m = new X.Mesh(g, c.barro()), a = new X.Vector3(...e.eixo), yaw = Math.atan2(a.x, a.z) + e.olhar[0] * Math.PI / 180, alto = Math.asin(a.y) + e.olhar[1] * Math.PI / 180; m.quaternion.setFromUnitVectors(new X.Vector3(0, 1, 0), new X.Vector3(Math.sin(yaw) * Math.cos(alto), Math.sin(alto), Math.cos(yaw) * Math.cos(alto))); m.position.set(...e.c); return m;
  };

  GP.parte('pele', {
    ordem: 10,
    faz(c) {
      const g = GP.malhaDaPele(c); if (!g) return null; const X = c.THREE, d = c.pac('pele:' + c.quem);
      const m = new X.MeshStandardMaterial({ color: 0x9a958c, roughness: 0.85, metalness: 0, normalMap: GP.relevoDaPele(c) });
      m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, [['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ...GP.recebe]); }; m.customProgramCacheKey = () => 'gp:pele-barro';
      const o = new X.Mesh(g, m); o.name = 'pele'; o.updateMorphTargets(); GP.dobroDe(c, o, d); const S = [o];
      if (!GP.partes.olho && d.olho) for (const k of ['e', 'd']) S.push(globo(c, d.olho[k]));
      return S;
    },
    cada(c) { c.grupo.traverse(o => { if (o.name === 'pele') GP.vidaDaPele(o, c.vida); }); },
  });
})();
