// vida: o rosto que se mexe. Só escreve `c.vida` (a partir de c.t) e leva a cabeça ao olhar; as formas são do formas.py, dentro do pacote da pele.
// Registra-se depois do pele-malha.js: as duas funções dele que tratam das formas passam a ser as daqui, que sabem de todas.
//   c.vida = { pisca 0..1, olhar [graus para a esquerda dela, graus para cima] — em relação à cabeça —, converge (graus que cada olho entra),
//              sorriso 0..1, lados [esquerdo, direito] (quanto do sorriso cabe a cada canto), olhos 0..1 (o sorriso nos olhos), testa 0..1,
//              respira -1..1, cabeca [guinada para a esquerda dela, para cima, tombo para o ombro esquerdo dela] em graus }
//   GP.pesosDaPele(c.pac('pele:pai'), c.vida)   → { nome da forma: peso }: quem precisa saber onde está a pálpebra (a lágrima, os cílios) usa estes
//   GP.vidaDaPele(malha, c.vida)                 põe os pesos numa malha que tenha as formas (chama-se no `cada`), a pele ou o que foi preso a ela
//   GP.prende(geometria, c, o)                   dá a qualquer geometria as formas da pele, ponto por ponto, pela sua raiz: os cílios e a sobrancelha
//                                                andam com a pálpebra e giram com ela, a gola respira. o = { raiz: 'nome do atributo' com o lugar de onde o fio nasce
//                                                (sem ele, o próprio ponto), so: ['pisca1', …] (sem ele, todas), longe: até quantos metros da pele vale (0.02) }
// A cabeça gira pelo pescoço num pedaço do programa de cada material (o que está abaixo da cova do pescoço fica, o que está acima do queixo vai
// inteiro): a parte «vida» o põe sozinha em tudo o que as outras partes fizeram para a pessoa, na sombra também. GP.semPescoco = true o tira.
(function () {
  const GP = window.__GP, rad = Math.PI / 180, prende01 = x => Math.max(0, Math.min(1, x)), sst = (a, b, x) => { const t = prende01((x - a) / (b - a)); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
  const NOMES = ['pisca1', 'pisca2', 'pisca3', 'olha_cima', 'desce', 'sorriso_e', 'sorriso_d', 'olhos', 'testa', 'respira'], SOBE = 0.25;
  const forma = (F, n) => n.startsWith('pisca') ? F.pisca[+n[5] - 1] : F[n];

  // ------------------------------ the skin with every form ------------------------------
  const nua = GP.malhaDaPele, VAZIA = { k: '', d: '', e: 1 };
  // how far each point of the skin goes in a form, and how its normal turns: { P, N } (three numbers a point)
  function caminho(d, g, I0, f) {
    const p = g.attributes.position.array, n = p.length / 3, P = new Float32Array(n * 3), N = new Float32Array(n * 3); if (!f) return { P, N };
    const k = GP.abre(f.k, Uint32Array), w = GP.abre(f.d, Int16Array), mexe = new Uint8Array(n); for (let i = 0; i < k.length; i++) { mexe[k[i]] = 1; for (let j = 0; j < 3; j++) P[k[i] * 3 + j] = w[i * 3 + j] * f.e; }
    // (the normal by the angle of each triangle at the point, before and after; the two sides of a seam of the uv add up as one)
    const A = new Float32Array(n * 3), B = new Float32Array(n * 3), q = new Float32Array(9), soma = (O, a, b, e) => { const ux = q[b] - q[a], uy = q[b + 1] - q[a + 1], uz = q[b + 2] - q[a + 2], vx = q[e] - q[a], vy = q[e + 1] - q[a + 1], vz = q[e + 2] - q[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1e-12, an = Math.atan2(l, ux * vx + uy * vy + uz * vz) / l; O[0] = x * an; O[1] = y * an; O[2] = z * an; }, o = [0, 0, 0], irmao = g.userData.irmao;
    for (let i = 0; i < I0.length; i += 3) { const t = [I0[i], I0[i + 1], I0[i + 2]]; if (!(mexe[t[0]] || mexe[t[1]] || mexe[t[2]])) continue; for (const [O, por] of [[A, 0], [B, 1]]) { for (let c = 0; c < 3; c++) for (let j = 0; j < 3; j++) q[c * 3 + j] = p[t[c] * 3 + j] + (por ? P[t[c] * 3 + j] : 0); for (let c = 0; c < 3; c++) { soma(o, c * 3, ((c + 1) % 3) * 3, ((c + 2) % 3) * 3); const r = irmao[t[c]] * 3; O[r] += o[0]; O[r + 1] += o[1]; O[r + 2] += o[2]; } } }
    for (let i = 0; i < n; i++) { const r = irmao[i] * 3, la = Math.hypot(A[r], A[r + 1], A[r + 2]), lb = Math.hypot(B[r], B[r + 1], B[r + 2]); if (la && lb) for (let j = 0; j < 3; j++) N[i * 3 + j] = B[r + j] / lb - A[r + j] / la; } return { P, N };
  }
  GP.malhaDaPele = function (c) {
    const d = c.pac('pele:' + c.quem); if (!d) return null; if (!d.formas.sorriso_e) return nua(c); const X = c.THREE;
    const g = nua({ ...c, pac: k => (k === 'pele:' + c.quem ? { ...d, formas: { pisca: [VAZIA, VAZIA, VAZIA], olha_baixo: VAZIA, sorriso: VAZIA, respira: VAZIA } } : c.pac(k)) }), p = g.attributes.position.array, irmao = new Uint32Array(p.length / 3), onde = new Map();
    for (let i = 0; i < irmao.length; i++) { const k = `${Math.round(p[i * 3] * 2e5)},${Math.round(p[i * 3 + 1] * 2e5)},${Math.round(p[i * 3 + 2] * 2e5)}`; if (!onde.has(k)) onde.set(k, i); irmao[i] = onde.get(k); } g.userData.irmao = irmao;
    const I0 = GP.abre(d.niveis[0].i, Uint32Array), F = d.caminhos = d.caminhos || Object.fromEntries(NOMES.map(n => [n, caminho(d, g, I0, forma(d.formas, n))])); d.repouso = { p, n: g.attributes.normal.array };
    const at = (a, nome) => { const b = new X.BufferAttribute(a, 3); b.name = nome; return b; }; g.morphAttributes.position = NOMES.map(n => at(F[n].P, n)); g.morphAttributes.normal = NOMES.map(n => at(F[n].N, n)); g.morphTargetsRelative = true; g.userData.palpebra = d.palpebra; return g;
  };

  // ------------------------------ who drives the forms ------------------------------
  // The upper lid has one number, how shut it is, and both the gaze and the blink write it: from where the gaze put it, the blink takes it the rest of the way.
  const naTabela = (T, x) => { const g = T.graus, f = T.fecho; if (x <= g[0]) return f[0]; for (let i = 1; i < g.length; i++) if (x <= g[i]) return mix(f[i - 1], f[i], (x - g[i - 1]) / (g[i] - g[i - 1])); return f[f.length - 1]; };
  GP.pesosDaPele = function (d, v) {
    v = v || {}; const T = d.palpebra || d, alto = (v.olhar && v.olhar[1]) || 0, p = prende01(v.pisca || 0), s = v.sorriso || 0, l = v.lados || [1, 0.8], ol = v.olhos === undefined ? s * 0.8 : v.olhos;
    let u0 = naTabela(T, alto); if (u0 < 0) u0 *= sst(-2, 6, alto) * 0.6 + 0.4; u0 += 0.05 * ol * (1 - u0); const u = u0 + (1 - u0) * p, k = Math.max(0, u) * 3, q = i => Math.max(0, 1 - Math.abs(k - i)), baixo = Math.max(-0.22, Math.min(1.25, -alto / 25));
    return { pisca1: q(1), pisca2: q(2), pisca3: k >= 3 ? 1 : q(3), olha_cima: u < 0 ? -u / SOBE : 0, desce: (baixo + Math.max(0, u0) / 2.3) * (1 - p), sorriso_e: s * l[0], sorriso_d: s * l[1], olhos: ol * (1 - 0.6 * p), testa: v.testa || 0, respira: v.respira || 0,
      // (the names of whoever knows only the first six)
      olha_baixo: Math.max(0, baixo) * (1 - p), sorriso: s };
  };
  GP.vidaDaPele = function (o, v) { if (!o.morphTargetInfluences) o.updateMorphTargets(); const w = o.morphTargetInfluences, D = o.morphTargetDictionary, T = o.geometry.userData.palpebra; if (!w || !D || !T) return; const P = GP.pesosDaPele(T, v); for (const n in D) w[D[n]] = P[n] || 0; };

  // ------------------------------ what grows on the skin, or lies on it ------------------------------
  GP.prende = function (geo, c, o) {
    o = o || {}; const X = c.THREE, d = c.pac('pele:' + c.quem); if (!d.caminhos) GP.malhaDaPele(c).dispose(); const F = d.caminhos, R = d.repouso, nomes = o.so || NOMES, longe = o.longe || 0.02, P = geo.attributes.position, raiz = o.raiz ? geo.attributes[o.raiz] : P, n = P.count, L = 0.006, casa = new Map(), cel = (x, y, z) => `${Math.floor(x / L)},${Math.floor(y / L)},${Math.floor(z / L)}`;
    for (let i = 0; i < R.p.length / 3; i++) { const k = cel(R.p[i * 3], R.p[i * 3 + 1], R.p[i * 3 + 2]); if (!casa.has(k)) casa.set(k, []); casa.get(k).push(i); }
    // the four points of the skin nearest each root (a strand's points ask once), the nearest weighing the most
    const guarda = new Map(), perto = (x, y, z) => { const k = `${Math.round(x * 2e4)},${Math.round(y * 2e4)},${Math.round(z * 2e4)}`; if (guarda.has(k)) return guarda.get(k); let b = []; const a = [x, y, z].map(q => Math.floor(q / L)); for (let r = 1; r <= Math.ceil(longe / L) + 1 && b.length < 4; r++) { b = []; for (let i = -r; i <= r; i++) for (let j = -r; j <= r; j++) for (let m = -r; m <= r; m++) for (const q of casa.get(`${a[0] + i},${a[1] + j},${a[2] + m}`) || []) b.push([Math.hypot(R.p[q * 3] - x, R.p[q * 3 + 1] - y, R.p[q * 3 + 2] - z), q]); } b = b.filter(q => q[0] < longe).sort((s, t) => s[0] - t[0]).slice(0, 4); let t = 0; for (const q of b) { q[0] = 1 / (q[0] * q[0] + 1e-8); t += q[0]; } for (const q of b) q[0] /= t; guarda.set(k, b); return b; };
    const g0 = d.olho, eixo = new X.Vector3(), giro = new X.Quaternion(), va = new X.Vector3(), vb = new X.Vector3(), N = geo.attributes.normal, pos = [], nor = [];
    for (const nome of nomes) { const f = F[nome], D = new Float32Array(n * 3), E = N ? new Float32Array(n * 3) : null, palp = /^(pisca|olha|desce)/.test(nome);
      for (let i = 0; i < n; i++) { const x = raiz.getX(i), y = raiz.getY(i), z = raiz.getZ(i), b = perto(x, y, z); if (!b.length) continue; let dx = 0, dy = 0, dz = 0, nx = 0, ny = 0, nz = 0, mx = 0, my = 0, mz = 0; for (const [w, q] of b) { const j = q * 3; dx += w * f.P[j]; dy += w * f.P[j + 1]; dz += w * f.P[j + 2]; nx += w * R.n[j]; ny += w * R.n[j + 1]; nz += w * R.n[j + 2]; mx += w * f.N[j]; my += w * f.N[j + 1]; mz += w * f.N[j + 2]; }
        if (!(dx || dy || dz)) continue; giro.identity(); const e = palp && g0 ? (x > 0 ? g0.e : g0.d) : null;
        if (e && Math.hypot(x - e.c[0], y - e.c[1], z - e.c[2]) < 0.024) { va.set(x - e.c[0], y - e.c[1], z - e.c[2]); vb.copy(va); vb.x += dx; vb.y += dy; vb.z += dz; giro.setFromUnitVectors(va.normalize(), vb.normalize()); } else if (o.raiz) { va.set(nx, ny, nz).normalize(); vb.set(nx + mx, ny + my, nz + mz).normalize(); giro.setFromUnitVectors(va, vb); }
        eixo.set(P.getX(i) - x, P.getY(i) - y, P.getZ(i) - z); const ax = eixo.x, ay = eixo.y, az = eixo.z; eixo.applyQuaternion(giro); D[i * 3] = dx + eixo.x - ax; D[i * 3 + 1] = dy + eixo.y - ay; D[i * 3 + 2] = dz + eixo.z - az; if (E) { va.fromBufferAttribute(N, i); vb.copy(va).applyQuaternion(giro); E[i * 3] = vb.x - va.x; E[i * 3 + 1] = vb.y - va.y; E[i * 3 + 2] = vb.z - va.z; } }
      const a = new X.BufferAttribute(D, 3); a.name = nome; pos.push(a); if (E) { const b = new X.BufferAttribute(E, 3); b.name = nome; nor.push(b); } }
    geo.morphAttributes.position = pos; if (N) geo.morphAttributes.normal = nor; geo.morphTargetsRelative = true; geo.userData.palpebra = d.palpebra; return geo;
  };

  // ------------------------------ the head turns on the neck ------------------------------
  const GIRA = `
// (from the pit of the neck, that stays, to the jaw and the nape, that go whole: the skin between them shares the turn)
uniform vec4 gpCab;
float gpCabQuanto( vec3 p ) { float s = p.y + 0.35 * p.z; return smoothstep( 1.535, 1.612, s ); }
vec3 gpCabGira( vec3 v, float w ) { float a = gpCab.w * w, c = cos( a ), s = sin( a ); return v * c + cross( gpCab.xyz, v ) * s + gpCab.xyz * dot( gpCab.xyz, v ) * ( 1.0 - c ); }
const vec3 gpCabEixo = vec3( 0.0, 1.600, -0.012 );
`;
  function comPescoco(m, U) {
    if (!m || m.isShaderMaterial || !m.isMaterial) return m; if (m.userData.gpPescoco && m.userData.gpPescoco !== U) { const a = m.userData.gpDe, b = m.clone(); b.onBeforeCompile = a.f; b.customProgramCacheKey = a.k; b.userData = { ...m.userData }; m = b; } else if (m.userData.gpPescoco) return m;
    const f = m.onBeforeCompile, k = m.customProgramCacheKey; m.userData.gpDe = { f, k }; m.userData.gpPescoco = U;
    m.onBeforeCompile = function (sh, r) {
      f.call(m, sh, r); Object.assign(sh.uniforms, U); let s = sh.vertexShader; const poe = (a, b) => { if (s.indexOf(a) < 0) { GP.erros.push('o pescoço não achou o seu lugar: ' + a); return; } s = s.replace(a, () => b + '\n' + a); };
      poe('#include <common>', GIRA); if (s.indexOf('#include <defaultnormal_vertex>') >= 0) poe('#include <defaultnormal_vertex>', 'objectNormal = gpCabGira( objectNormal, gpCabQuanto( position ) );\n#ifdef USE_TANGENT\n\tobjectTangent = gpCabGira( objectTangent, gpCabQuanto( position ) );\n#endif'); poe('#include <project_vertex>', 'transformed = gpCabEixo + gpCabGira( transformed - gpCabEixo, gpCabQuanto( position ) );'); sh.vertexShader = s;
    }; m.customProgramCacheKey = () => k.call(m) + ':pescoco'; return m;
  }
  const euler = v => { const [y, p, r] = v.map(a => a * rad); return [-p, y, -r]; }; // (three.js: x tips the face down, y turns it to its left, z leans it to its right)
  function pescoco(c) {
    const X = c.THREE, U = { gpCab: { value: new X.Vector4(0, 1, 0, 0) } }, rigida = new X.Group(), um = new X.Matrix4(), inv = new X.Matrix4(); rigida.name = 'cabeca'; rigida.position.set(0, 1.6, -0.012); const dentro = new X.Group(); dentro.position.set(0, -1.6, 0.012); rigida.add(dentro);
    c.grupo.updateMatrixWorld(true); inv.copy(c.grupo.matrixWorld).invert(); const base = new X.MeshBasicMaterial({ color: 0, side: X.DoubleSide }); base.colorWrite = false; const sombra = comPescoco(base, U), fundo = comPescoco(new X.MeshDepthMaterial({ depthPacking: X.RGBADepthPacking }), U), longe = comPescoco(new X.MeshDistanceMaterial(), U);
    for (const o of [...c.grupo.children]) { const M = new X.Matrix4().multiplyMatrices(inv, o.matrixWorld), livre = M.elements.some((e, i) => Math.abs(e - um.elements[i]) > 1e-6);
      if (livre && M.elements[13] > 1.6) { dentro.add(o); continue; } // (an eye, set and turned by its own hand: the whole head's way)
      o.traverse(m => { if (!m.isMesh && !m.isLine && !m.isPoints) return; m.material = Array.isArray(m.material) ? m.material.map(q => comPescoco(q, U)) : comPescoco(m.material, U); m.customDepthMaterial = m.customDepthMaterial ? comPescoco(m.customDepthMaterial, U) : fundo; m.customDistanceMaterial = longe; if (!m.userData.semSombra) m.userData.sombra = m.userData.sombra ? comPescoco(m.userData.sombra, U) : sombra; }); }
    const E = new X.Euler(), Q = new X.Quaternion(); c.giraCabeca = v => { E.set(...euler(v), 'YXZ'); Q.setFromEuler(E); const a = 2 * Math.acos(Math.min(1, Math.abs(Q.w))), s = Math.sin(a / 2) * Math.sign(Q.w || 1); if (Math.abs(s) < 1e-6) U.gpCab.value.set(0, 1, 0, 0); else U.gpCab.value.set(Q.x / s, Q.y / s, Q.z / s, a); rigida.quaternion.copy(Q); }; return rigida;
  }

  // ------------------------------ the life itself: everything a function of the second ------------------------------
  const h = (n, s) => { const x = Math.sin(n * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); }, min = t => t * t * t * (t * (t * 6 - 15) + 10), rampa = (t, a, b) => min(prende01((t - a) / (b - a)));
  const FILME = 20, COMO = { pai: { s: 7, sopro: 14, piscas: [2.6, 6.2] }, filha: { s: 3, sopro: 16, piscas: [2.2, 5.4] } };
  // The little scene, twenty seconds: they look out at the street, or at the fire, each on their own; at 6 she looks at him; at 8 he feels it; at 10 a smile begins in her, at 11 in him; at 15 he looks at the
  // mug in his hand, and she goes on looking at him; at 18 both look out again. Each line: when, at what, how much of the way the head goes, how long it takes, its tilt.
  const CENA = {
    pai: [[-9, 'fora', .75, .9, 0], [3.1, 'fora2', .6, .8, 0], [8.0, 'outro', .60, .95, 2.5], [15.0, 'caneca', .52, .9, 1.5], [18.0, 'fora', .75, 1.1, 0]],
    filha: [[-9, 'fora', .75, .9, -1], [2.2, 'fora2', .5, .8, -1.5], [4.3, 'fora', .6, .8, -.5], [6.0, 'outro', .58, .85, 3.5], [18.35, 'fora', .75, 1.2, 1]],
  };
  // (places seen: of the pair's own frame, or the person's; metres)
  const LUGAR = { pai: { fora: [-0.75, 1.50, 4.0], fora2: [0.35, 1.40, 3.6] }, filha: { fora: [0.65, 1.46, 3.8], fora2: [1.45, 1.55, 4.2] } }, CANECA = [0.05, 1.42, 0.42], OLHO = [0, 1.700, 0.075];
  function rumo(c, alvo) {
    const X = c.THREE, g = c.grupo, p = new X.Vector3(); if (alvo === 'caneca') p.set(...CANECA); else {
      const outro = GP.grupos[c.quem === 'pai' ? 'filha' : 'pai'], pai = g.parent; g.updateMatrix(); if (alvo === 'outro') { if (outro && outro.grupo && outro.grupo.parent === pai) { outro.grupo.updateMatrix(); p.set(...OLHO).applyMatrix4(outro.grupo.matrix); } else p.set(...OLHO).add(new X.Vector3(c.quem === 'pai' ? 0.52 : -0.52, 0, 0.32)).applyMatrix4(g.matrix); } else p.set(...LUGAR[c.quem][alvo]); p.applyMatrix4(new X.Matrix4().copy(g.matrix).invert()); }
    p.sub(new X.Vector3(...OLHO)); const l = p.length(); return [Math.atan2(p.x, p.z) / rad, Math.asin(p.y / l) / rad, l];
  }
  // the eye never slides: it jumps, rests, trembles. The list of the places it rests on (degrees of the body's frame), made once a person
  function olhares(c) {
    const K = COMO[c.quem], L = CENA[c.quem], R = []; let n = 0;
    for (let i = 0; i < L.length; i++) { const [t0, alvo, , , ] = L[i], t1 = i + 1 < L.length ? L[i + 1][0] : FILME + 8, [y, p, d] = rumo(c, alvo); let t = t0, prim = true;
      while (t < t1) { n++; const a = h(n, K.s), b = h(n, K.s + 1), e = h(n, K.s + 2); let dy = 0, dp = 0, dura;
        if (alvo === 'outro') { if (!prim) { const q = a; if (q < .42) dy = 1.7; else if (q < .8) dy = -1.7; else { dp = -5.2; dy = (b - .5) * 2; } } dura = prim ? 1.1 + a * .5 : .55 + 1.5 * b * b; } // (from one of the other's eyes to the other, and now and then the mouth)
        else if (alvo === 'caneca') { if (!prim) { dy = (a - .5) * 5; dp = (b - .5) * 3; } dura = .8 + 1.4 * e; }
        else { if (!prim) { dy = (a - .5) * 11; dp = (b - .55) * 4.5; } dura = .5 + 2.5 * e * e; }
        if (t + dura > t1 - .35) dura = t1 - t; R.push({ t, y: y + dy, p: p + dp, d, cena: prim ? L[i] : null }); prim = false; t += dura; } }
    return R;
  }
  const curvaPisca = (t, cheio) => cheio * (t < 0 ? 0 : t < .10 ? sst(0, 1, t / .10) : t < .14 ? 1 : t < .32 ? 1 - min(Math.pow((t - .14) / .18, .8)) : 0);
  function piscas(c, R) {
    const K = COMO[c.quem], P = []; let t = -8 + 3 * h(1, K.s + 9), n = 0; while (t < FILME + 8) { n++; P.push({ t, k: h(n, K.s + 13) < .2 ? .82 : 1 }); if (h(n, K.s + 11) < .16) P.push({ t: t + .36, k: .9 }); t += mix(K.piscas[0], K.piscas[1], h(n, K.s + 10)); }
    // (and almost always when the gaze jumps far: it goes shut as the eye sets out. What was to come just before or after it does not)
    const saltos = R.filter((r, i) => i && Math.hypot(r.y - R[i - 1].y, r.p - R[i - 1].p) > 11 && h(i, K.s + 12) < .92).map(r => ({ t: r.t - .015, k: 1 })); return P.filter(p => !saltos.some(s => Math.abs(p.t - s.t) < 1.1)).concat(saltos).sort((a, b) => a.t - b.t);
  }
  function memoria(c) { if (c.memoria) return c.memoria; const R = olhares(c), M = { R, P: piscas(c, R), L: CENA[c.quem].map(l => ({ t: l[0], para: rumo(c, l[1]), k: l[2], dura: l[3], tomba: l[4], alvo: l[1] })) }; return (c.memoria = M); }
  // the breath: in in two fifths of its time, out in the rest, and a small rest before the next
  const sopro = f => { f -= Math.floor(f); return f < .38 ? -1 + 2 * min(f / .38) : 1 - 2 * Math.pow(sst(.38, .97, f), .85); };

  GP.vive = function (c, t) {
    const K = COMO[c.quem], M = memoria(c), v = { }, el = c.quem === 'pai', lado = el ? 1 : -1;
    // the head: late and soft; a small part of it never still
    let cy = 0, cp = 0, cr = 0, ant = null; for (const l of M.L) { let y = l.para[0] * l.k, p = l.para[1] * l.k; const lim = Math.abs(y) > 34 ? 34 / Math.abs(y) : 1; y *= lim; const a = l.t + .09, w = rampa(t, a, a + l.dura * (.75 + .012 * Math.abs(y - (ant ? ant[0] : 0)))); if (!ant) { cy = y; cp = p; cr = l.tomba * lado; } else { cy = mix(cy, y, w); cp = mix(cp, p, w); cr = mix(cr, l.tomba * lado, rampa(t, a + .1, a + l.dura * 1.5)); } ant = [y, p]; }
    const on = (f, s) => Math.sin(t * f + s) * .6 + Math.sin(t * f * 1.71 + s * 2.3) * .4; cy += .55 * on(.83, K.s); cp += .45 * on(.67, K.s + 2); cr += .4 * on(.49, K.s + 4);
    // the eye: from the last place to this one in three to six hundredths of a second (longer the longer the way), and in between a trembling of a quarter of a degree in tiny jumps
    let i = M.R.length - 1; while (i > 0 && M.R[i].t > t) i--; const r = M.R[i], a = i ? M.R[i - 1] : r, amp = Math.hypot(r.y - a.y, r.p - a.p), w = sst(0, 1, (t - r.t) / Math.min(.075, .024 + .0016 * amp)), j = Math.floor((t - r.t) * 2.6), tre = (n, s) => (h(i * 31 + n, s) - .5) * .5, wj = sst(0, .02, (t - r.t) - j / 2.6), tr = s => mix(j ? tre(j - 1, s) : 0, tre(j, s), wj);
    const gy = mix(a.y, r.y, w) + tr(21), gp = mix(a.p, r.p, w) + tr(22), d = mix(a.d, r.d, w); v.cabeca = [cy, cp, cr]; const cl = (x, m) => m * Math.tanh(x / m); v.olhar = [cl(gy - cy, 40), Math.max(-32, Math.min(24, gp - cp))]; v.converge = Math.atan(.031 / d) / rad;
    v.pisca = 0; for (const p of M.P) if (t >= p.t && t < p.t + .33) v.pisca = Math.max(v.pisca, curvaPisca(t - p.t, p.k));
    // the smile: first in the eyes, then in one corner, then in the other; it does not go away all at once
    const S = el ? [[11.0, 1.9, .42], [12.9, 1.6, .60], [15.2, 1.4, .34], [18.3, 1.8, .14]] : [[7.0, 1.4, .10], [10.0, 1.7, .48], [12.2, 1.8, .74], [15.6, 1.6, .58], [18.6, 1.9, .22]], ate = (atraso, dura) => { let x = 0; for (const [q, u, k] of S) x = mix(x, k, rampa(t, q + atraso, q + atraso + u * dura)); return x; }, forte = ate(0, 1), fraco = ate(.22, 1.1);
    v.sorriso = Math.max(forte, fraco, 1e-4); v.lados = el ? [.78 * fraco / v.sorriso, forte / v.sorriso] : [forte / v.sorriso, .80 * fraco / v.sorriso]; v.olhos = ate(-.25, 1.3) * 1.05;
    // the brow: his goes up a little when he feels her look, and stays a hair; hers, when the smile comes
    v.testa = el ? .55 * rampa(t, 7.95, 8.35) - .33 * rampa(t, 8.6, 9.9) - .22 * rampa(t, 14.9, 15.6) : .30 * rampa(t, 9.9, 10.6) - .18 * rampa(t, 11.4, 13) - .12 * rampa(t, 18.4, 19.4);
    v.respira = sopro(t * K.sopro / 60 + (el ? .15 : .55)) * (el ? .85 : .75); return v;
  };

  // (the stage asks the parts in the order they came: the life first, so that all the others read the c.vida of this very picture)
  const VIDA = {
    ordem: 90,
    faz(c) { c.memoria = null; return GP.semPescoco ? null : pescoco(c); },
    cada(c) { const e = GP.partes.ensaio; c.vida = e && e.pose ? { pisca: 0, olhar: [0, 0], converge: 0, sorriso: 0, testa: 0, respira: 0, cabeca: [0, 0, 0], ...e.pose(c) } : GP.vive(c, c.t || 0); if (c.giraCabeca) c.giraCabeca(c.vida.cabeca); },
  }; const P0 = GP.partes; delete P0.vida; GP.partes = { vida: VIDA, ...P0 };
})();
