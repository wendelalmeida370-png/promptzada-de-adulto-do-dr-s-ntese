// vida: o corpo que se mexe. Escreve `c.vida` (a partir de c.t, pela partitura do cena.js) e leva a ela tudo o que as outras partes fizeram para a pessoa: as formas do rosto (formas.py), a cabeça no pescoço, o busto com os
// ombros, o peso de um pé ao outro, os antebraços que se tocam, a caneca. Registra-se depois do pele-malha.js: as duas funções dele que tratam das formas passam a ser as daqui, que sabem de todas.
//   c.vida = { pisca 0..1, olhar [graus para a esquerda dela, graus para cima] — em relação à cabeça —, converge (graus que cada olho entra), olha_a (metros até onde se olha),
//              sorriso 0..1, lados [esquerdo, direito] (quanto do sorriso cabe a cada canto), olhos 0..1 (o sorriso nos olhos, que vem antes), testa 0..1, dentro 0..1 (as pontas de dentro das sobrancelhas: bondade),
//              mole 0..1 (a pálpebra de cima que amolece), respira -1..1, narinas 0..1, engole 0..1, rubor 0..1, fala 0..1 (os lábios que se abrem), polegar -0,5..1 (o dela, ao longo do braço dele: um centímetro) e dedos -1..2 (as pontas dos dele, com a caneca),
//              cabeca [guinada para a esquerda dela, para cima, tombo para o ombro esquerdo dela] em graus, no quadro da pessoa (o que os ombros viraram já lá está), ombros (radianos, para a esquerda; até 0,14),
//              peso [metros para a esquerda dela, metros para a frente] (para onde foram os quadris), caneca (graus que ela rodou na mão, e as pontas dos dedos com ela: dedos 1 são seis graus), maos { e, d } (metros que cada antebraço andou, no quadro da pessoa) }
//   GP.pesosDaPele(c.pac('pele:pai'), c.vida)   → { nome da forma: peso }: quem precisa saber onde está a pálpebra (a lágrima, os cílios) usa estes
//   GP.vidaDaPele(malha, c.vida)                 põe os pesos numa malha que tenha as formas (chama-se no `cada`): a pele, ou o que foi preso a ela
//   GP.vive(c, t)                                a vida no segundo t, sem gravar nada (os brincos perguntam-lhe onde a cabeça esteve)
//   (o que cresce na pele ou pousa nela — os cílios, a lágrima — leva as mesmas formas, pelo mesmo nome, todas as do pacote; o pelo do rosto que só sabe das seis primeiras é preso aqui às outras)
// A POSE pedida com a fotografia (foto.js, vida=…): olha:camera|outro|fogo|frente (primeiro a cabeça, e os olhos acabam), segundo:6.5 ou segundo:encontro (a cena parada ali: os nomes estão no cena.js), e qualquer dos números acima: sorriso:0.4 (os olhos sorriem com
// ele, se nada se disser deles), pisca:1, cabeca:10,0,0 (soma-se), ombros:0.1 …; «pai.» ou «filha.» antes do nome: só dele, só dela.
// A cabeça gira pelo pescoço num pedaço do programa de cada material (o que está abaixo da cova do pescoço fica com os ombros, o que está acima do queixo vai inteiro), na sombra também. GP.semPescoco = true tira tudo isto; GP.semPregas = true, as pregas finas do riso.
(function () {
  const GP = window.__GP, rad = Math.PI / 180, prende01 = x => Math.max(0, Math.min(1, x)), sst = (a, b, x) => { const t = prende01((x - a) / (b - a)); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
  const NOMES = ['aberta', 'pisca1', 'pisca2', 'pisca3', 'olha_cima', 'desce', 'paz', 'labios', 'sorriso_e', 'sorriso_d', 'olhos', 'testa', 'dentro', 'narinas', 'engole', 'corda_e', 'corda_d', 'respira'], SOBE = 0.25;
  const forma = (F, n) => n.startsWith('pisca') ? F.pisca[+n[5] - 1] : F[n];

  // ------------------------------ the skin with every form ------------------------------
  const nua = GP.malhaDaPele, VAZIA = { k: '', d: '', e: 1 };
  // (forms made on other points would pull the flesh anywhere: they are left out, and the photograph says so)
  const daMesma = (f, d, nome) => { const bom = f.de === d.v.length + ':' + d.v.slice(4000, 4064), x = nome + '.js foi feito sobre outra malha: corra o formas.py outra vez'; if (!bom && GP.erros && !GP.erros.includes(x)) GP.erros.push(x); return bom; };
  // how far each point of the skin goes in a form, and how its normal turns: { P, N } (three numbers a point). The forms of the flesh bring their normals (n, f); a lid's are asked of the triangles. ate: the measure at which the normal is asked (a smile is nearly
  // always half a smile: the normal of the whole one, taken by four tenths, lit folds that are not there)
  function caminho(d, g, I0, f, ate = 1) {
    const p = g.attributes.position.array, n = p.length / 3, P = new Float32Array(n * 3), N = new Float32Array(n * 3); if (!f) return { P, N };
    const k = GP.abre(f.k, Uint32Array), w = GP.abre(f.d, Int16Array), mexe = new Uint8Array(n); for (let i = 0; i < k.length; i++) { mexe[k[i]] = 1; for (let j = 0; j < 3; j++) P[k[i] * 3 + j] = w[i * 3 + j] * f.e; }
    if (f.n) { const m = GP.abre(f.n, Int16Array); for (let i = 0; i < k.length; i++) for (let j = 0; j < 3; j++) N[k[i] * 3 + j] = m[i * 3 + j] * f.f; return { P, N }; }
    // (the normal by the angle of each triangle at the point, before and after; the two sides of a seam of the uv add up as one)
    const A = new Float32Array(n * 3), B = new Float32Array(n * 3), q = new Float32Array(9), soma = (O, a, b, e) => { const ux = q[b] - q[a], uy = q[b + 1] - q[a + 1], uz = q[b + 2] - q[a + 2], vx = q[e] - q[a], vy = q[e + 1] - q[a + 1], vz = q[e + 2] - q[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1e-12, an = Math.atan2(l, ux * vx + uy * vy + uz * vz) / l; O[0] = x * an; O[1] = y * an; O[2] = z * an; }, o = [0, 0, 0], irmao = g.userData.irmao;
    for (let i = 0; i < I0.length; i += 3) { const t = [I0[i], I0[i + 1], I0[i + 2]]; if (!(mexe[t[0]] || mexe[t[1]] || mexe[t[2]])) continue; for (const [O, por] of [[A, 0], [B, 1]]) { for (let c = 0; c < 3; c++) for (let j = 0; j < 3; j++) q[c * 3 + j] = p[t[c] * 3 + j] + (por ? P[t[c] * 3 + j] * ate : 0); for (let c = 0; c < 3; c++) { soma(o, c * 3, ((c + 1) % 3) * 3, ((c + 2) % 3) * 3); const r = irmao[t[c]] * 3; O[r] += o[0]; O[r + 1] += o[1]; O[r + 2] += o[2]; } } }
    for (let i = 0; i < n; i++) { const r = irmao[i] * 3, la = Math.hypot(A[r], A[r + 1], A[r + 2]), lb = Math.hypot(B[r], B[r + 1], B[r + 2]); if (la && lb) for (let j = 0; j < 3; j++) N[i * 3 + j] = (B[r + j] / lb - A[r + j] / la) / ate; } return { P, N };
  }
  GP.malhaDaPele = function (c) {
    const dp = c.pac('pele:' + c.quem), f = c.pac('formas:' + c.quem); if (dp && f && daMesma(f, dp, 'formas-' + c.quem)) { dp.formas = f.formas; dp.palpebra = f.palpebra; } // (the forms made apart, on this same skin)
    const d = c.pac('pele:' + c.quem); if (!d) return null; if (!d.formas.sorriso_e) return nua(c); const X = c.THREE;
    const g = nua({ ...c, pac: k => (k === 'pele:' + c.quem ? { ...d, formas: { pisca: [VAZIA, VAZIA, VAZIA], olha_baixo: VAZIA, sorriso: VAZIA, respira: VAZIA } } : c.pac(k)) }), p = g.attributes.position.array, irmao = new Uint32Array(p.length / 3), onde = new Map();
    for (let i = 0; i < irmao.length; i++) { const k = `${Math.round(p[i * 3] * 2e5)},${Math.round(p[i * 3 + 1] * 2e5)},${Math.round(p[i * 3 + 2] * 2e5)}`; if (!onde.has(k)) onde.set(k, i); irmao[i] = onde.get(k); } g.userData.irmao = irmao;
    const I0 = GP.abre(d.niveis[0].i, Uint32Array), F = d.caminhos = d.caminhos || Object.fromEntries(NOMES.map(n => [n, caminho(d, g, I0, forma(d.formas, n), /^(sorriso|olhos)/.test(n) ? 0.45 : 1)])); d.repouso = { p, n: g.attributes.normal.array };
    const at = (a, nome) => { const b = new X.BufferAttribute(a, 3); b.name = nome; return b; }; g.morphAttributes.position = NOMES.map(n => at(F[n].P, n)); g.morphAttributes.normal = NOMES.map(n => at(F[n].N, n)); g.morphTargetsRelative = true; g.userData.palpebra = d.palpebra; return g;
  };

  // The hairs of the face (brows, lashes, beard) come with the lids' forms and one old smile: the rest of the flesh carries them here. Each point of a hair goes as the skin nearest its root goes; what the skin always does — the peace, the lips that touch — it does
  // once and for all. (Who already brings these forms is left alone.)
  const PRESOS = ['sorriso_e', 'sorriso_d', 'olhos', 'testa', 'dentro', 'desce'];
  function prendePelo(c, o) {
    const d = c.pac('pele:' + c.quem), g = o.geometry, M = g.morphAttributes.position; if (!M || !d || !d.caminhos || !d.repouso || M.some(a => a.name === 'sorriso_e')) return; const X = c.THREE, p = d.repouso.p, q = g.attributes.position, n = q.count, F = d.caminhos, S = 0.007, H = new Map(), cel = (x, y, z) => x * 73856093 ^ y * 19349663 ^ z * 83492791;
    for (let i = 0; i < p.length / 3; i++) if (p[i * 3 + 2] > 0) { const k = cel(Math.floor(p[i * 3] / S), Math.floor(p[i * 3 + 1] / S), Math.floor(p[i * 3 + 2] / S)); if (!H.has(k)) H.set(k, []); H.get(k).push(i); }
    const V = PRESOS.map(() => new Float32Array(n * 3)), B = new Float32Array(n * 3), perto = [0, 0, 0], longe = [0, 0, 0];
    for (let i = 0; i < n; i++) {
      const x = q.getX(i), y = q.getY(i), z = q.getZ(i), a = Math.floor(x / S), b = Math.floor(y / S), e = Math.floor(z / S); longe.fill(1); perto.fill(-1);
      for (let r = 1; r < 3 && perto[2] < 0; r++) { longe.fill(1); perto.fill(-1); for (let u = -r; u <= r; u++) for (let v = -r; v <= r; v++) for (let w = -r; w <= r; w++) { const L = H.get(cel(a + u, b + v, e + w)); if (L) for (const j of L) { const l = (p[j * 3] - x) ** 2 + (p[j * 3 + 1] - y) ** 2 + (p[j * 3 + 2] - z) ** 2; if (l < longe[2] && j !== perto[0] && j !== perto[1]) { let k = 2; while (k && l < longe[k - 1]) { longe[k] = longe[k - 1]; perto[k] = perto[k - 1]; k--; } longe[k] = l; perto[k] = j; } } } }
      let s = 0; const w = perto.map((j, k) => (j < 0 ? 0 : 1 / (longe[k] + 1e-7))); for (const k of w) s += k; for (let k = 0; k < 3 && s; k++) for (let j = 0; j < 3 && w[k]; j++) { const f = w[k] / s, I = perto[k] * 3 + j; B[i * 3 + j] += f * (F.paz.P[I] + F.labios.P[I]); PRESOS.forEach((m, h) => { V[h][i * 3 + j] += f * F[m].P[I]; }); }
    }
    const at = (a, nome) => { const b = new X.BufferAttribute(a, 3); b.name = nome; return b; }, novo = new Float32Array(n * 3); for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) novo[i * 3 + j] = q.array[i * 3 + j] + B[i * 3 + j];
    const N = M.filter(a => a.name !== 'sorriso' && a.name !== 'olha_baixo').concat(PRESOS.map((m, h) => at(V[h], m))); for (const h of [g, o.userData.dobro]) if (h) { h.setAttribute('position', at(novo, 'position')); h.morphAttributes.position = N; h.morphTargetsRelative = true; } o.updateMorphTargets();
  }

  // ------------------------------ who drives the forms ------------------------------
  // The upper lid has one number, how shut it is, and the gaze, the blink and the softness write it: from where the gaze put it, the blink takes it the rest of the way.
  const naTabela = (T, x) => { const g = T.graus, f = T.fecho; if (x <= g[0]) return f[0]; for (let i = 1; i < g.length; i++) if (x <= g[i]) return mix(f[i - 1], f[i], (x - g[i - 1]) / (g[i] - g[i - 1])); return f[f.length - 1]; };
  // (the forms of a smile are true at four tenths; past six they are held, and never tear)
  const cabe = (x, m) => (x <= m ? x : m + 0.14 * Math.tanh((x - m) / 0.14));
  GP.pesosDaPele = function (d, v) {
    v = v || {}; const T = d.palpebra || d, alto = (v.olhar && v.olhar[1]) || 0, p = prende01(v.pisca || 0), s = cabe(v.sorriso || 0, 0.6), l = v.lados || [1, 0.86], ol = cabe(v.olhos === undefined ? v.sorriso || 0 : v.olhos, 0.52);
    let u0 = naTabela(T, alto); if (u0 < 0) u0 *= sst(-2, 6, alto) * 0.6 + 0.4; u0 += (0.05 * ol + 0.17 * (v.mole || 0)) * (1 - u0); const u = u0 + (1 - u0) * p, k = Math.max(0, u) * 3, q = i => Math.max(0, 1 - Math.abs(k - i)), baixo = Math.max(-0.22, Math.min(1.25, -alto / 25)), c = v.cordas || [0, 0];
    return { aberta: u < 0 ? 1 + u / SOBE : q(0), pisca1: q(1), pisca2: q(2), pisca3: k >= 3 ? 1 : q(3), olha_cima: u < 0 ? -u / SOBE : 0, desce: (baixo + Math.max(0, u0) / 2.3) * (1 - p), sorriso_e: s * l[0], sorriso_d: s * l[1], olhos: ol * (1 - 0.6 * p), testa: v.testa || 0, dentro: v.dentro || 0, narinas: v.narinas || 0,
      engole: v.engole || 0, corda_e: c[0], corda_d: c[1], respira: v.respira || 0, paz: v.paz === undefined ? 1 : v.paz, labios: 1 - prende01(v.fala || 0),
      // (the names of whoever knows only the first six)
      olha_baixo: 0, sorriso: s };
  };
  GP.vidaDaPele = function (o, v) {
    if (!o.morphTargetInfluences) o.updateMorphTargets(); const w = o.morphTargetInfluences, D = o.morphTargetDictionary; if (!w || !D) return;
    if (o.name === 'bracos') { if (D.respira !== undefined) w[D.respira] = 0; for (const n of ['polegar', 'dedos']) if (D[n] !== undefined) w[D[n]] = (v && v[n]) || 0; return; }   // (the breath of an arm goes on past the elbow: CORPO, below)
    const T = o.geometry.userData.palpebra || (v && v.palpebra); if (!T) return; const P = GP.pesosDaPele(T, v); for (const n in D) w[D[n]] = P[n] || 0;
  };

  // ------------------------------ the body moves, and all that lies on it ------------------------------
  // One text for every material of a person, the shade's too. The head goes round the neck; the bust goes with the shoulders where the head does not take it; the weight carries all of it, from the soles that stay to the hips; a forearm, with its hand and what it holds, goes
  // whole, by a way of its own (gvMaoE, gvMaoD), and the upper arm is drawn between the shoulder and it. (A turn of the neck of fifty degrees wants all the neck there is: from under the pit to the jaw before, from the collar to the hair behind.)
  const CORPO = tipo => `
uniform vec4 gpCab; uniform vec4 gvTronco; uniform vec4 gvNuca;
${tipo === 'braco' ? 'attribute vec2 gvMao;\nuniform vec3 gvMaoE; uniform vec3 gvMaoD; uniform float gvResp;\n' + GP.GLSL.sopro.replace(/gpSopro/g, 'gvSopro') : ''}${tipo === 'caneca' ? 'uniform vec4 gvCaneca; uniform vec3 gvCanecaVai;\n' : ''}
float gpCabQuanto( vec3 p ) {
	float b = gvNuca.y + gvNuca.w * p.z, t = clamp( ( p.y - b ) / ( gvNuca.x + gvNuca.z * p.z - b ), 0.0, 1.0 );
	return mix( t, t * t * ( 3.0 - 2.0 * t ), 0.7 );
}
vec3 gpCabGira( vec3 v, float w ) { float a = gpCab.w * w, c = cos( a ), s = sin( a ); return v * c + cross( gpCab.xyz, v ) * s + gpCab.xyz * dot( gpCab.xyz, v ) * ( 1.0 - c ); }
const vec3 gpCabEixo = vec3( 0.0, 1.600, -0.012 );
vec3 gvOmbro( vec3 v, vec3 p, float w ) { float a = gvTronco.z * ( 1.0 - w ) * smoothstep( gvTronco.w, gvTronco.w + 0.24, p.y ), c = cos( a ), s = sin( a ); return vec3( v.x * c + v.z * s, v.y, v.z * c - v.x * s ); }
vec3 gvPeso( float y ) { return vec3( gvTronco.x, 0.0, gvTronco.y ) * smoothstep( 0.02, 1.0, y ) * ( 1.0 - 0.35 * smoothstep( 0.95, 1.65, y ) ); }
`;
  const passa = (P, y) => { const f = sst(0.02, 1.0, y) * (1 - 0.35 * sst(0.95, 1.65, y)); return [P[0] * f, 0, P[1] * f]; };
  // (the lines the neck shares the turn between: where it is whole at z = 0 and where it is nothing, and how each comes down toward the front. Measured on the two nets: under the chin and at the corner of the jaw it must be whole)
  const NUCA = { pai: [1.606, 1.545, -0.56, -0.42], filha: [1.620, 1.545, -0.56, -0.42] };
  const FIM = { pele: 'transformed = gvOmbro( transformed, position, gvW );\ntransformed = gpCabEixo + gpCabGira( transformed - gpCabEixo, gvW ) + gvPeso( mix( position.y, 1.66, gvW ) );', pano: 'transformed = gpCabEixo + gpCabGira( transformed - gpCabEixo, gvW ) + gvPeso( mix( position.y, 1.66, gvW ) );',
    braco: 'transformed += mix( mix( gvSopro( position, gvTronco.w ) * gvResp + gvPeso( position.y ), gvMaoE, gvMao.x ), gvMaoD, gvMao.y );', caneca: '{ vec2 q = transformed.xz - gvCaneca.xy; float c = cos( gvCaneca.z ), s = sin( gvCaneca.z ); transformed.xz = gvCaneca.xy + vec2( q.x * c + q.y * s, q.y * c - q.x * s ); }\ntransformed += gvCanecaVai;' };
  const NORMAL = { pele: 'gvOmbro( objectNormal, position, gvN )', pano: 'objectNormal', caneca: 'vec3( objectNormal.x * cos( gvCaneca.z ) + objectNormal.z * sin( gvCaneca.z ), objectNormal.y, objectNormal.z * cos( gvCaneca.z ) - objectNormal.x * sin( gvCaneca.z ) )' };
  // (a matter two of them share is copied without what it carries: three.js writes all of that down as text, the pictures too, each made into a file and thrown away)
  function comCorpo(m, U, tipo) {
    if (!m || m.isShaderMaterial || !m.isMaterial) return m; const selo = m.userData.gvCorpo; if (selo && (selo.U !== U || selo.tipo !== tipo)) { const dela = m.userData, a = dela.gvDe; m.userData = {}; const b = m.clone(); m.userData = dela; b.onBeforeCompile = a.f; b.customProgramCacheKey = a.k; b.userData = { ...dela, gvCorpo: null }; m = b; } else if (selo) return m;
    const f = m.onBeforeCompile, k = m.customProgramCacheKey; m.userData.gvDe = { f, k }; m.userData.gvCorpo = { U, tipo };
    m.onBeforeCompile = function (sh, r) {
      f.call(m, sh, r); Object.assign(sh.uniforms, U); let s = sh.vertexShader; const poe = (a, b) => { if (s.indexOf(a) < 0) { GP.erros.push('o corpo não achou o seu lugar: ' + a); return; } s = s.replace(a, () => b + '\n' + a); };
      poe('#include <common>', CORPO(tipo)); const n = NORMAL[tipo], cab = tipo === 'pele' || tipo === 'pano';
      if (n && s.indexOf('#include <defaultnormal_vertex>') >= 0) poe('#include <defaultnormal_vertex>', (cab ? 'float gvN = gpCabQuanto( position );\n' : '') + `objectNormal = ${n};\n` + (cab ? 'objectNormal = gpCabGira( objectNormal, gvN );\n' : '') + `#ifdef USE_TANGENT\n\tobjectTangent = ${n.replace(/objectNormal/g, 'objectTangent')};\n` + (cab ? '\tobjectTangent = gpCabGira( objectTangent, gvN );\n' : '') + '#endif');
      poe('#include <project_vertex>', (cab ? 'float gvW = gpCabQuanto( position );\n' : '') + FIM[tipo]); sh.vertexShader = s; if (m.userData.gvPregas) sh.fragmentShader = pregas(sh.fragmentShader, sh);
    }; m.customProgramCacheKey = () => k.call(m) + ':corpo-' + tipo + (m.userData.gvPregas ? '-pregas' : ''); return m;
  }
  const euler = v => { const [y, p, r] = v.map(a => a * rad); return [-p, y, -r]; }; // (three.js: x tips the face down, y turns it to its left, z leans it to its right)
  const tipoDe = o => (o.name.startsWith('pano') ? 'pano' : /braco|anel/.test(o.name) ? 'braco' : o.name === 'caneca' ? 'caneca' : 'pele');

  // how much of each forearm's own way a point of the arms takes: nothing at the shoulder, all from the elbow on
  const limbo = b => { const { ombro: S, cotovelo: E, pulso: W } = b.juntas, u = menos(E, S), w = menos(W, E), por = (p, a, e) => p.reduce((x, v, k) => x + (v - a[k]) * e[k], 0) / e.reduce((x, v) => x + v * v, 0), perto = (p, a, q, e) => Math.hypot(...p.map((v, k) => v - a[k] - e[k] * prende01(q)));
    return p => { const s = por(p, S, u), a = perto(p, E, por(p, E, w), w), h = perto(p, S, s, u); return { longe: Math.min(a, h), vai: a < h || s > 1 ? 1 : sst(0.02, 0.98, s) }; }; };
  function poeMaos(c, o) {
    const X = c.THREE, d = c.pac('bracos:' + c.quem), g = o.geometry, P = g.attributes.position, A = new Float32Array(P.count * 2), B = ((d && d.bracos) || []).filter(b => b.juntas).map(b => ({ l: b.lado === 'e' ? 0 : 1, de: b.pontos[0], ate: b.pontos[0] + b.pontos[1], onde: limbo(b) })), ponto = i => [P.getX(i), P.getY(i), P.getZ(i)];
    if (o.name === 'miudezas-anel') for (let i = 0; i < P.count; i++) A[i * 2] = 1;   // (the ring: on the left hand that is given)
    else if (o.name === 'bracos') { for (const b of B) for (let i = b.de; i < b.ate; i++) A[i * 2 + b.l] = b.onde(ponto(i)).vai; }
    else if (B.length) { for (let i = 0; i < P.count; i++) { const p = ponto(i), [a, l] = B.map(b => [b.onde(p), b.l]).reduce((x, y) => (y[0].longe < x[0].longe ? y : x)); A[i * 2 + l] = a.vai; }   // (what grows on an arm goes with it; its breath is given here, as the arm's is)
      const M = g.morphAttributes; if (M.position) { M.position = M.position.filter(a => a.name !== 'respira'); if (M.normal) M.normal = M.normal.filter(a => a.name !== 'respira'); o.updateMorphTargets(); } }
    for (const h of [g, o.userData.dobro]) if (h) h.setAttribute('gvMao', h.attributes.position.count === P.count ? new X.BufferAttribute(A, 2) : cheia(X, h.attributes.position.count));
    // (and the two small forms of the hands, if the table brings them: formas.py, gestos-<quem>.js)
    const f = c.pac('gestos:' + c.quem); if (o.name !== 'bracos' || !f || !d || !daMesma(f, d, 'gestos-' + c.quem) || !g.morphAttributes.position) return; const D = { bracos: 1 }, at = (a, nome) => { const b = new X.BufferAttribute(a, 3); b.name = nome; return b; };
    for (const n in f.formas) if (!g.morphAttributes.position.some(a => a.name === n)) { const q = f.formas[n], k = GP.abre(q.k, Uint32Array), w = GP.abre(q.d, Int16Array), m = q.n && GP.abre(q.n, Int16Array), Q = new Float32Array(P.count * 3), N = new Float32Array(P.count * 3); for (let i = 0; i < k.length; i++) for (let j = 0; j < 3; j++) { Q[k[i] * 3 + j] = w[i * 3 + j] * q.e; if (m) N[k[i] * 3 + j] = m[i * 3 + j] * q.f; } g.morphAttributes.position.push(at(Q, n)); if (g.morphAttributes.normal) g.morphAttributes.normal.push(at(N, n)); D[n] = 1; }
    if (o.userData.dobro) o.userData.dobro.morphAttributes = { ...g.morphAttributes }; o.updateMorphTargets();
  }
  const cheia = (X, n) => { const a = new Float32Array(n * 2); for (let i = 0; i < n; i++) a[i * 2] = 1; return new X.BufferAttribute(a, 2); };

  function corpo(c) {
    const X = c.THREE, cin = (c.pac('pano:' + c.quem) || {}).cinto || 1.05, U = { gpCab: { value: new X.Vector4(0, 1, 0, 0) }, gpFrente: { value: new X.Vector3(0, 0, 1) }, gvTronco: { value: new X.Vector4(0, 0, 0, cin) }, gvNuca: { value: new X.Vector4(...NUCA[c.quem]) }, gvMaoE: { value: new X.Vector3() }, gvMaoD: { value: new X.Vector3() }, gvResp: { value: 0 }, gvCaneca: { value: new X.Vector4(0, 0.25, 0, 0) }, gvCanecaVai: { value: new X.Vector3() }, gvRiso: { value: new X.Vector4() }, gvLinha: { value: RUGAS[c.quem].map(l => new X.Vector4(...l.slice(0, 4))) }, gvTraco: { value: RUGAS[c.quem].map(l => new X.Vector4(...l.slice(4, 8))) } };
    c.cinto = cin; const rigida = new X.Group(), um = new X.Matrix4(), inv = new X.Matrix4(); rigida.name = 'cabeca'; rigida.position.set(0, 1.6, -0.012); const dentro = new X.Group(); dentro.position.set(0, -1.6, 0.012); rigida.add(dentro);
    c.grupo.updateMatrixWorld(true); inv.copy(c.grupo.matrixWorld).invert(); const S = {}, caixa = t => S[t] || (S[t] = (() => { const base = new X.MeshBasicMaterial({ color: 0, side: X.DoubleSide }); base.colorWrite = false; return { sombra: comCorpo(base, U, t), fundo: comCorpo(new X.MeshDepthMaterial({ depthPacking: X.RGBADepthPacking }), U, t), longe: comCorpo(new X.MeshDistanceMaterial(), U, t) }; })());
    for (const o of [...c.grupo.children]) { const M = new X.Matrix4().multiplyMatrices(inv, o.matrixWorld), livre = M.elements.some((e, i) => Math.abs(e - um.elements[i]) > 1e-6);
      if (o.userData.rigida || o.name === 'olho' || (livre && M.elements[13] > 1.6)) { dentro.add(o); continue; } // (an eye, whose program places it by itself: it goes whole, with the head)
      o.traverse(m => { if (!m.isMesh && !m.isLine && !m.isPoints) return; const t = tipoDe(m), s = caixa(t); if (t === 'braco') poeMaos(c, m); if (/^fios/.test(m.name) && t === 'pele') prendePelo(c, m); if (m.name === 'pele' && !GP.semPregas) (Array.isArray(m.material) ? m.material : [m.material]).forEach(q => { q.userData.gvPregas = true; });
        m.material = Array.isArray(m.material) ? m.material.map(q => comCorpo(q, U, t)) : comCorpo(m.material, U, t); m.customDepthMaterial = m.customDepthMaterial ? comCorpo(m.customDepthMaterial, U, t) : s.fundo; m.customDistanceMaterial = s.longe; if (!m.userData.semSombra) m.userData.sombra = m.userData.sombra ? comCorpo(m.userData.sombra, U, t) : s.sombra; }); }
    const E = new X.Euler(), Q = new X.Quaternion(), can = ((c.pac('bracos:' + c.quem) || {}).bracos || []).find(b => b.gesto === 'caneca' && b.juntas), centro = (can && can.toca && can.toca.centro) || CANECA; c.move = v => {
      E.set(...euler(v.cabeca || [0, 0, 0]), 'YXZ'); Q.setFromEuler(E); const a = 2 * Math.acos(Math.min(1, Math.abs(Q.w))), s = Math.sin(a / 2) * Math.sign(Q.w || 1), P = v.peso || [0, 0], om = v.ombros || 0; if (Math.abs(s) < 1e-6) U.gpCab.value.set(0, 1, 0, 0); else U.gpCab.value.set(Q.x / s, Q.y / s, Q.z / s, a);
      const h = passa(P, 1.66); rigida.quaternion.copy(Q); rigida.position.set(h[0], 1.6, h[2] - 0.012); U.gvTronco.value.set(P[0], P[1], om, cin); U.gvResp.value = v.respira || 0; const M = v.maos || { e: [0, 0, 0], d: [0, 0, 0] }; U.gvMaoE.value.set(...M.e); U.gvMaoD.value.set(...M.d);
      // (the mug is turned by its own part, about the spine, after this: its way is told before that turn)
      const b = can ? -om * sst(cin, cin + 0.24, can.juntas.pulso[1]) : 0, d = M.d; U.gvCaneca.value.set(centro[0], centro[2], (v.caneca || 0) * rad, 0); U.gvCanecaVai.value.set(d[0] * Math.cos(b) + d[2] * Math.sin(b), d[1], d[2] * Math.cos(b) - d[0] * Math.sin(b));
      const w = v.lados || [1, 0.86], r = cabe(v.sorriso || 0, 0.6) / 0.4, o = cabe(v.olhos === undefined ? v.sorriso || 0 : v.olhos, 0.52) / 0.4; U.gvRiso.value.set(r * w[0], r * w[1], o, v.testa || 0);
      c.grupo.updateWorldMatrix(true, false); U.gpFrente.value.set(0, 0, 1).applyQuaternion(Q).transformDirection(c.grupo.matrixWorld); }; return rigida; // (gpFrente: which way the face looks, in the world — the skin asks it what the cheek and the breast give back)
  }

  // ------------------------------ the fine folds of a smile ------------------------------
  // The net has a point every four millimetres; a crow's foot is half of one wide. So the folds are drawn by the skin's own program, each a bow between two places of the face at rest (millimetres from between the eyes, x from the middle: both sides are one), as deep as
  // the smile of its side: x0, y0, x1, y1, the bow, the depth, half the width, whose it is (0 the mouth's, 1 the eyes'). His are the ones time has cut, and only deepen; hers are light, and leave with the smile.
  const RUGAS = {
    pai: [[18.5, -36.5, 38, -74, 4.4, .32, 1.7, 0], [30.5, -68, 32, -79, 2.2, .20, 1.5, 0], [51, 4, 60, 11, .4, .16, .75, 1], [51.5, -.8, 65, -4.6, .5, .20, .8, 1], [50.5, -5, 59.5, -14.5, .5, .15, .8, 1], [19, -10, 47, -11.5, -4.6, .14, 1.3, 1]],
    filha: [[17, -36, 32, -63, 3.6, .15, 2.0, 0], [26.6, -60, 27.8, -69, 1.7, .15, 1.5, 0], [49, 3.4, 55.5, 7.4, .3, .055, .6, 1], [49.8, -1.4, 58.5, -3.6, .3, .075, .6, 1], [48.4, -5.4, 54.8, -10.6, .3, .05, .6, 1], [18, -9.5, 43, -10.5, -4.2, .10, 1.4, 1]],
  };
  const PREGAS = `
uniform vec4 gvRiso; uniform vec4 gvLinha[ 6 ]; uniform vec4 gvTraco[ 6 ]; uniform mat3 normalMatrix; uniform vec4 gpCab; varying vec3 vGvP;
vec3 gvCabG( vec3 v ) { float c = cos( gpCab.w ), s = sin( gpCab.w ); return v * c + cross( gpCab.xyz, v ) * s + gpCab.xyz * dot( gpCab.xyz, v ) * ( 1.0 - c ); }
// (xy: how the height of the skin climbs across the face, millimetre by millimetre; z: how deep in a fold)
vec3 gvPrega() {
	vec3 r = vec3( 0.0 ); if ( vGvP.z < 0.0 || vGvP.y < 1.60 || gvRiso.x + gvRiso.y + gvRiso.z < 0.002 ) return r;
	float l = vGvP.x < 0.0 ? - 1.0 : 1.0, boca = l > 0.0 ? gvRiso.x : gvRiso.y; vec2 p = vec2( abs( vGvP.x ), vGvP.y - 1.7 ) * 1000.0;
	for ( int i = 0; i < 6; i ++ ) {
		vec4 a = gvLinha[ i ], b = gvTraco[ i ]; vec2 u = a.zw - a.xy, q = p - a.xy; float c = length( u ), t = dot( q, u ) / ( c * c ), f = b.y * ( b.w > 0.5 ? gvRiso.z : boca ) * smoothstep( - 0.06, 0.34, t ) * smoothstep( 1.06, 0.62, t );
		if ( f < 0.0005 ) continue;
		vec2 n = vec2( - u.y, u.x ) / c; float d = ( dot( q, n ) - 4.0 * b.x * t * ( 1.0 - t ) ) / b.z, g = exp( - d * d ), e = ( d - 2.4 ) * 0.6, h = exp( - e * e );
		// (a groove with a soft roll beside it, on its outer side)
		r.xy += n * ( f / b.z ) * ( 2.0 * d * g - 0.42 * 2.0 * e * 0.6 * h ); r.z += g * f;
	}
	r.x *= l; return r;
}
`;
  function pregas(s, sh) {
    const poe = (a, b, antes) => { if (s.indexOf(a) < 0) { GP.erros.push('as pregas não acharam o seu lugar: ' + a); return; } s = s.replace(a, () => (antes ? b + '\n' + a : a + '\n' + b)); }; if (!/#include <clearcoat_normal_fragment_begin>/.test(s)) { GP.erros.push('as pregas não acharam a normal da pele'); return s; }
    poe('#include <common>', PREGAS); const tem = n => new RegExp('\\b' + n + '\\b').test(s);
    // (every reading of the normal that the skin keeps — the blood's, the green's, the blue's — bends with it, the red the least: the light in the flesh rounds a small fold)
    poe('#include <clearcoat_normal_fragment_begin>', `{
	vec3 gvR = gvPrega(), gvG = normalMatrix * gvCabG( vec3( gvR.xy, 0.0 ) );
	normal = normalize( normal - gvG + normal * dot( gvG, normal ) );
${[['gpNr', 0.45], ['gpNg', 0.7], ['gpNb', 0.9], ['gpNm', 0.6]].filter(q => tem(q[0])).map(([n, k]) => `\t${n} = normalize( ${n} - ( gvG - ${n} * dot( gvG, ${n} ) ) * ${k.toFixed(2)} );\n`).join('')}	float gvF = clamp( gvR.z * 3.0, 0.0, 1.0 ); diffuseColor.rgb *= mix( vec3( 1.0 ), vec3( 0.82, 0.70, 0.66 ), gvF );${tem('gpOco') ? ' gpOco *= 1.0 - 0.45 * gvF;' : ''}
}`, true); const v = sh.vertexShader; sh.vertexShader = v.replace('#include <common>', () => 'varying vec3 vGvP;\n#include <common>').replace('#include <project_vertex>', () => 'vGvP = position;\n#include <project_vertex>'); return s;
  }

  // ------------------------------ the life itself: everything a function of the second, and the second goes round ------------------------------
  const h = (n, s) => { const x = Math.sin(n * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); }, min = t => t * t * t * (t * (t * 6 - 15) + 10), rampa = (t, a, b) => min(prende01((t - a) / (b - a)));
  const OLHO = [0, 1.700, 0.075], EIXO = [0, 1.600, -0.012], CANECA = [-0.00415, 1.203, 0.24993], QUEM = { pai: { s: 7, outro: 'filha' }, filha: { s: 3, outro: 'pai' } };
  // (a turn as three.js makes it — YXZ — and back, on three numbers: nothing here needs the engine)
  const gira = (v, H) => { const [y, p, r] = [H[0] * rad, -H[1] * rad, -H[2] * rad], x1 = v[0] * Math.cos(r) - v[1] * Math.sin(r), y1 = v[0] * Math.sin(r) + v[1] * Math.cos(r), y2 = y1 * Math.cos(p) - v[2] * Math.sin(p), z2 = y1 * Math.sin(p) + v[2] * Math.cos(p); return [x1 * Math.cos(y) + z2 * Math.sin(y), y2, z2 * Math.cos(y) - x1 * Math.sin(y)]; };
  const desgira = (v, H) => { const [y, p, r] = [H[0] * rad, -H[1] * rad, -H[2] * rad], x1 = v[0] * Math.cos(y) - v[2] * Math.sin(y), z1 = v[2] * Math.cos(y) + v[0] * Math.sin(y), y2 = v[1] * Math.cos(p) + z1 * Math.sin(p), z2 = z1 * Math.cos(p) - v[1] * Math.sin(p); return [x1 * Math.cos(r) + y2 * Math.sin(r), y2 * Math.cos(r) - x1 * Math.sin(r), z2]; };
  const mais = (a, b) => a.map((v, i) => v + b[i]), menos = (a, b) => a.map((v, i) => v - b[i]), rotY = (v, a) => [v[0] * Math.cos(a) + v[2] * Math.sin(a), v[1], v[2] * Math.cos(a) - v[0] * Math.sin(a)], graus = v => { const l = Math.hypot(...v); return [Math.atan2(v[0], v[2]) / rad, Math.asin(v[1] / l) / rad, l]; };
  // where each of the two stands: in the pair, if both are here; alone, as if the other were (a portrait of one looks the same way)
  const posto = (c, q) => { const g = GP.grupos && GP.grupos[q], eu = c.grupo, L = (GP.LUGAR || { pai: [-0.260, 0.16], filha: [0.260, -0.16] })[q]; return g && eu && g.grupo && eu.parent && g.grupo.parent === eu.parent && GP.grupos[QUEM[q].outro] ? [g.grupo.position.x, g.grupo.rotation.y] : L; };
  const aoPar = (c, q, v) => { const [x, a] = posto(c, q); return mais(rotY(v, a), [x, 0, 0]); }, aDele = (c, q, v) => { const [x, a] = posto(c, q); return rotY(menos(v, [x, 0, 0]), -a); };
  const olhoDe = (H, P) => mais(mais(EIXO, passa(P || [0, 0], 1.66)), gira(menos(OLHO, EIXO), H));

  // THE LAW OF LOOKING. A look asks for so many degrees (y to the left, p up, of the body); this is who gives them. The eyes alone go to ten or so, and never keep more than fourteen; the shoulders give a fifth, as far as a hand on an arm lets them; the head does the rest
  const OMBRO_MAX = 0.14 / rad;
  const reparte = (y, p, olhoMax = 12) => { const a = Math.abs(y), s = Math.sign(y), o = Math.min(olhoMax, a < 10 ? a * 0.55 : 5.5 + (a - 10) * 0.16), b = Math.min(OMBRO_MAX, a * 0.2); return { ombros: s * b, pescoco: s * (a - o - b), alto: p * 0.62 }; };
  const macio = (x, m) => { const k = 0.9 * m, a = Math.abs(x); return a <= k ? x : Math.sign(x) * (k + (m - k) * Math.tanh((a - k) / (m - k))); };

  const VIRADO = 69; // (how far round a head is, when the two look at each other)

  // the score (cena.js) made into tracks, once: a track is a list of [when, how much, in how long], and a value goes from the last to the next, round and round
  const PADRAO = { dura: 16, linhas: [['pai', 0, 'olha', 'fogo'], ['filha', 0, 'olha', 'fogo']] };
  function trilha(L, dura, parado) { const T = L.map(e => [((e[0] % dura) + dura) % dura, e[1], Math.max(0.01, e[2])]).sort((a, b) => a[0] - b[0]); return T.length ? t => { let x = T[T.length - 1][1]; for (const v of [-dura, 0]) for (const e of T) { const a = e[0] + v; if (t <= a) break; x = mix(x, e[1], rampa(t, a, a + e[2])); } return x; } : () => parado; }
  function pulsos(L, dura, f) { return t => { let x = 0; for (const e of L) for (const v of [-dura, 0, dura]) { const a = t - e[0] - v; if (a > -2 && a < 6) x += f(a, ...e.slice(1)); } return x; }; }
  const D3 = (e, n, d) => (e[n] === undefined ? d : e[n]);

  function partitura(q, D) { // (D: the quiet between two times of the scene, cena.js, descanso)
    const P = GP.cena || PADRAO, dura = P.dura, E = (D ? P.descanso : P.linhas).filter(e => e[0] === q).map(e => e.slice(1)).sort((a, b) => a[0] - b[0]), de = n => E.filter(e => e[1] === n), R = (GP.cena && GP.cena.repouso && GP.cena.repouso[q]) || {}, M = { dura, R, olha: de('olha').map(e => ({ t: e[0], alvo: e[2], pressa: D3(e, 3, 1) })) };
    if (!M.olha.length) M.olha.push({ t: 0, alvo: 'fogo', pressa: 1 });
    // the smile: the eyes a quarter of a second before the mouth, one corner two frames before the other; it leaves the mouth first and the eyes last
    const S = { olhos: [], forte: [], fraco: [] }; let ant = R.sorriso || 0; for (const e of de('sorri')) { const v = e[2], d = D3(e, 3, 1.1), sobe = v > ant; S.olhos.push([e[0] + (sobe ? 0 : 0.7), v * D3(e, 4, 1), sobe ? d * 0.75 : d * 1.6]); S.forte.push([e[0] + (sobe ? 0.25 : 0), v, d]); S.fraco.push([e[0] + (sobe ? 0.335 : 0.05), v * 0.86, d * 1.05]); ant = v; }
    for (const k in S) M[k] = trilha(S[k], dura, R.sorriso || 0); for (const [n, z, d] of [['dentro', R.dentro || 0, 0.8], ['mole', R.mole || 0, 0.9], ['tomba', 0, 1.3], ['queixo', 0, 0.8], ['peso', 0, 1.4], ['caneca', 0, 1.2], ['rubor', 0, 3], ['testa', R.testa || 0, 0.9]]) M[n] = trilha([...de(n).map(e => [e[0], e[2], D3(e, 3, d)])], dura, z);
    // the short ones: the brow that knows someone, up and down in a fifth of a second and the chin with it; a nod, and its smaller echo; a swallow; a breath let out by the nose; the thumb that goes and comes back
    M.reconhece = pulsos(de('reconhece').map(e => [e[0], D3(e, 2, 1)]), dura, (a, k) => k * rampa(a, 0, 0.13) * (1 - rampa(a, 0.17, 0.42))); M.queixoAlto = pulsos(de('reconhece').map(e => [e[0], D3(e, 2, 1)]), dura, (a, k) => 4.5 * k * rampa(a, 0.02, 0.34) * (1 - rampa(a, 0.42, 1.25)));
    M.acena = pulsos(de('acena').map(e => [e[0], D3(e, 2, 4)]), dura, (a, k) => -k * (rampa(a, 0, 0.30) * (1 - rampa(a, 0.30, 0.68)) + 0.42 * rampa(a, 0.60, 0.88) * (1 - rampa(a, 0.88, 1.40)))); M.engole = pulsos(de('engole').map(e => [e[0]]), dura, a => rampa(a, 0, 0.22) * (1 - rampa(a, 0.34, 0.80)));
    M.sopra = pulsos(de('sopra').map(e => [e[0], D3(e, 2, 1)]), dura, (a, k) => k * (0.32 * rampa(a, -0.75, 0) * (1 - rampa(a, 0, 0.4)) - 0.30 * rampa(a, 0.15, 0.95) * (1 - rampa(a, 1.1, 2.2)))); M.narinas = pulsos(de('sopra').map(e => [e[0], D3(e, 2, 1)]), dura, (a, k) => k * rampa(a, -0.35, 0.12) * (1 - rampa(a, 0.55, 1.15)));
    M.polegar = pulsos(de('polegar').map(e => [e[0], D3(e, 2, 10) / 10, D3(e, 3, 2.2)]), dura, (a, k, d) => k * (-0.42 * rampa(a, 0, d * 0.30) + rampa(a, d * 0.30, d * 0.68) - 0.58 * rampa(a, d * 0.70, d)));   // (a little back, then along, then home)
    const f = R.folego || { ciclos: 4, fase: 0, alto: 0.8 }; M.sopro = t => { const x = t * f.ciclos / dura + f.fase, n = Math.floor(x), k = x - n, a = 2 * f.alto * (1 + 0.10 * (h(((n % f.ciclos) + f.ciclos) % f.ciclos, QUEM[q].s + 30) - 0.5)); return a * (k < 0.37 ? min(k / 0.37) : 1 - Math.pow(sst(0.37, 0.95, k), 0.88)) - f.alto; };   // (in in two fifths of its time, out in the rest, and a small rest before the next; one is a little deeper than another)
    M.pisca = de('pisca').map(e => ({ t: e[0], k: D3(e, 2, 1) })); return M;
  }

  // everything a person's life is made of, found once and kept in c.memoria: the tracks; each look with who gives it, and the little leaps on what it rests on; the blinks
  function memoria(c, D) {
    const G = c.memoria || (c.memoria = {}); if (G[D ? 1 : 0]) return G[D ? 1 : 0]; const q = c.quem, M = G[D ? 1 : 0] = partitura(q, D), ele = M.dela = c.quemOutro ? null : partitura(QUEM[q].outro, D), dura = M.dura;
    for (const [K, w] of [[M, q], [ele, QUEM[q].outro]]) if (K) {
      let n = 0; const N = K.olha.length; K.olha.forEach((l, i) => { l.ate = i + 1 < N ? K.olha[i + 1].t : K.olha[0].t + dura; let y = 0, p = 0; for (let k = 0; k < 3; k++) { const r = reparte(y, p), H = [r.pescoco + r.ombros, r.alto, 0]; [y, p] = graus(menos(alvoDe(c, w, l.alvo, H, [w === 'pai' ? -VIRADO : VIRADO, 0, 0]), olhoDe(H))); } l.y = y; l.p = p; Object.assign(l, reparte(y, p)); });
      K.olha.forEach((l, i) => { const a = K.olha[(i + N - 1) % N]; l.salto = Math.abs(l.pescoco + l.ombros - a.pescoco - a.ombros); l.dura = Math.min(0.74, 0.46 + 0.0042 * l.salto) * l.pressa;
        // (the gaze rests by little leaps: one eye, the other, the mouth; or one tongue of the fire and the next. The first rest is longer)
        const L = [[0, 0, 0]]; let t = 0.75 + 0.5 * h(++n, QUEM[w].s); while (l.t + t < l.ate - 0.25) { n++; const u = h(n, QUEM[w].s + 1), v = h(n, QUEM[w].s + 2), b = L[L.length - 1]; let o = l.alvo === 'outro' ? [[1.4, 0], [-1.5, 0.2], [0.2, -2.6]][(L.length + (u > 0.7 ? 1 : 0)) % 3] : [(u - 0.5) * 3.6, (v - 0.55) * 2.4]; if (Math.hypot(o[0] - b[1], o[1] - b[2]) < 1) o = [o[0] + (o[0] > b[1] ? 1.1 : -1.1), o[1]]; L.push([t, o[0], o[1]]); t += 0.62 + 0.86 * h(n, QUEM[w].s + 3); } l.saltos = L; }); }
    return M;
  }
  // a place looked at, in the frame of who looks. H, Ho: the heads of the two at that moment
  function alvoDe(c, q, alvo, H, Ho, Po) {
    if (Array.isArray(alvo)) return mais(olhoDe(H), gira([0, 0, 2.6], [alvo[0], alvo[1], 0])); if (alvo === 'caneca') return CANECA; if (alvo === 'outro') { const o = QUEM[q].outro; return aDele(c, q, aoPar(c, o, olhoDe(Ho || [0, 0, 0], Po))); }
    const L = (GP.cena && GP.cena.lugares) || {}; return aDele(c, q, L[alvo] || [0.62, 1.40, 2.3]);
  }

  // the body at a second: what the head, the shoulders, the breath and the weight do. Cheap: the earrings ask for it seventy times a picture
  function tronco(K, q, t) {
    const s = QUEM[q].s, lado = q === 'pai' ? 1 : -1, N = K.olha.length, w0 = 2 * Math.PI / K.dura; t = ((t % K.dura) + K.dura) % K.dura; const ult = K.olha[N - 1]; let ne = ult.pescoco, om = ult.ombros, al = ult.alto;
    for (const v of [-K.dura, 0]) for (const l of K.olha) { const a = l.t + v; if (t <= a) break; const u = t - a - 0.02, d = l.dura, x = 0.92 * rampa(u, 0, d) + 0.08 * rampa(u, 0.3 * d, 2.1 * d); ne = mix(ne, l.pescoco, x); al = mix(al, l.alto, x); om = mix(om, l.ombros, rampa(u, 0.38, 0.38 + 0.95 * l.pressa)); }
    // (the head is never still: half a degree, to and fro)
    const on = (a, b, k) => 0.6 * Math.sin(w0 * a * t + s + k) + 0.4 * Math.sin(w0 * b * t + s * 2.3 + k); ne += 0.42 * on(3, 5, 0); const pe = K.peso(t) / 1000, pd = pe * 1000;
    return { t, cabeca: [ne + om, al + K.queixo(t) + K.queixoAlto(t) + K.acena(t) + 0.34 * on(4, 7, 2), K.tomba(t) * lado + 0.32 * on(2, 5, 4) - 0.10 * pd], ombros: Math.max(-0.14, Math.min(0.14, (om + 0.16 * on(2, 3, 1)) * rad)), respira: Math.max(-1.1, Math.min(1.1, K.sopro(t) + K.sopra(t))), peso: [pe, 0] };
  }

  // THE TOUCH. His forearm and the hand on it are one thing: they go the same way, to the hair, whatever each body does — most of it his, for it is his arm, and a little hers. The arm that holds the mug goes with its own shoulder, and so does the one that hangs
  function maos(c, B, Bo) {
    const q = c.quem, eu = GP.sopro, J = { pai: { e: [0.186, 1.424, -0.02], d: [-0.186, 1.424, -0.02] }, filha: { e: [0.158, 1.434, -0.02], d: [-0.158, 1.434, -0.02] } }, vai = (w, l, K, k) => { const j = J[w][l], s = eu ? eu(j, c.cinto || 1.05) : [0, 0, 0]; return mais(s.map(v => v * K.respira * k), passa(K.peso, j[1])); };
    const pai = q === 'pai' ? B : Bo, ela = q === 'pai' ? Bo : B, a = pai ? rotY(vai('pai', 'e', pai, 0.86), posto(c, 'pai')[1]) : [0, 0, 0], b = ela ? rotY(vai('filha', 'd', ela, 0.86), posto(c, 'filha')[1]) : [0, 0, 0], par = a.map((v, i) => 0.74 * v + 0.26 * b[i]), meu = rotY(par, -posto(c, q)[1]); return q === 'pai' ? { e: meu, d: vai('pai', 'd', B, 0.86) } : { d: meu, e: vai('filha', 'e', B, 0.9) };
  }

  const curvaPisca = (t, k) => k * (t < 0 ? 0 : t < 0.10 ? sst(0, 1, t / 0.10) : t < 0.14 ? 1 : t < 0.33 ? 1 - min(Math.pow((t - 0.14) / 0.19, 0.8)) : 0);
  GP.vive = function (c, t) {
    const q = c.quem, vez = GP.descansa ? Math.floor(t / GP.cena.dura) : -1, M = memoria(c, vez > 0), B = tronco(M, q, t); if (vez === 0 || vez === 1) B.antes = memoria(c, !vez); // (GP.descansa, the game's scene says it: from the end of the score on it is the quiet, and another as long, and another)
    let r = null; const tudo = () => r || (r = rosto(c, M, B));
    // (the head and the shoulders at once; the rest only if somebody asks)
    return new Proxy(B, { get: (o, n) => (n === 'cabeca' || n === 'ombros' || n === 'respira' || n === 'peso' ? o[n] : tudo()[n]), has: (o, n) => n in tudo(), ownKeys: () => Reflect.ownKeys(tudo()), getOwnPropertyDescriptor: (o, n) => ({ value: tudo()[n], enumerable: true, configurable: true }) });
  };
  function rosto(c, M, B) {
    const q = c.quem, t = B.t, dura = M.dura, N = M.olha.length, Bo = M.dela && tronco(M.dela, QUEM[q].outro, t), v = { cabeca: B.cabeca, ombros: B.ombros, respira: B.respira, peso: B.peso, maos: maos(c, B, Bo) }, eu = olhoDe(B.cabeca, B.peso);
    let i = N - 1; for (let k = 0; k < N; k++) if (M.olha[k].t <= t) i = k; const l = M.olha[i], u = ((t - l.t) % dura + dura) % dura, ant = M.olha[(i + N - 1) % N];
    // the eye: what the head has not given yet. A great turn it begins at once, as far as it goes, and waits there no more than a moment: the head comes, and it goes back to the middle
    const quer = (L, x) => { const d = graus(desgira(menos(alvoDe(c, q, L.alvo, B.cabeca, Bo && Bo.cabeca, Bo && Bo.peso), eu), B.cabeca)); let j = L.saltos.length - 1; while (j > 0 && L.saltos[j][0] > x) j--; const s = L.saltos[j], a = L.saltos[Math.max(0, j - 1)], w = sst(0, 0.032, x - s[0]); return [d[0] + mix(a[1], s[1], w), d[1] + mix(a[2], s[2], w), d[2]]; };
    const teto = l.salto > 12 ? mix(22, 16, sst(0.10, 0.30, u)) : 16, A = quer(l, u), Z = u < 0.12 && N > 1 ? quer(ant, 99) : A, w = sst(0, Math.min(0.075, 0.03 + 0.0014 * l.salto), u), y = mix(macio(Z[0], 16), macio(A[0], teto), w), p = mix(Z[1], A[1], w); v.olhar = [y, Math.max(-30, Math.min(20, p))]; v.olha_a = mix(Z[2], A[2], w); v.converge = Math.atan(0.031 / v.olha_a) / rad;
    v.pisca = 0; for (const e of M.pisca) for (const d of [0, dura]) v.pisca = Math.max(v.pisca, curvaPisca(t + d - e.t, e.k));
    const S = B.antes && t < 2.8 ? B.antes : M, piso = M.R.sorriso || 0, f = piso + (1 - piso) * S.forte(t), z = piso + (1 - piso) * S.fraco(t), esq = q === 'filha'; v.sorriso = Math.max(f, z, 1e-4); v.lados = esq ? [f / v.sorriso, z / v.sorriso] : [z / v.sorriso, f / v.sorriso]; v.olhos = 1 - (1 - S.olhos(t)) * (1 - (M.R.olhos || 0)); /* (the last of a smile leaves the eyes after the sixteenth second: in the quiet that comes after, and not in a scene that begins) */ v.testa = M.testa(t) + 1.05 * M.reconhece(t); v.dentro = M.dentro(t) + 0.5 * M.reconhece(t); v.mole = M.mole(t);
    v.narinas = M.narinas(t); v.engole = M.engole(t); v.rubor = M.rubor(t); v.polegar = M.polegar(t); v.caneca = M.caneca(t); v.dedos = v.caneca / 6; return v;
  }

  // WHO COMES NEAR IS SEEN. c.visita, which the game's scene gives (js/gente-cena.js; on the stage nobody does) = { olhos, cabeca, cara: 0 to 1, t: seconds }: the eyes go to who looks (c.olho), the head after them and never all the way, the face is that of
  // `visto`; the breath, the blinks, the weight and the smile of that second stay the score's
  function recebe(c, v) {
    const k = c.visita, s = QUEM[c.quem].s, R = (GP.cena && GP.cena.repouso && GP.cena.repouso[c.quem]) || {}, V = R.visto || {}, p = c.olho.clone().applyMatrix4(c.grupo.matrixWorld.clone().invert()), T = [p.x, p.y, p.z], H0 = v.cabeca, [y, a] = graus(menos(T, olhoDe(H0, v.peso))), r = reparte(y, a, 9), H = [r.pescoco + r.ombros, r.alto, H0[2] * 0.6].map((x, i) => mix(H0[i], x, k.cabeca));
    const d = graus(desgira(menos(T, olhoDe(H, v.peso)), H)), n = Math.floor(k.t / 0.85), anda = i => (h(n, s + i) - 0.5) * 1.5, y0 = v.olhar[0] + H0[0] - H[0], p0 = v.olhar[1] + H0[1] - H[1]; // (while the head turns the eyes stay where they were; and on a face they go from one eye to the other)
    v.cabeca = H; v.olhar = [macio(mix(y0, d[0] + anda(40), k.olhos), 20), Math.max(-30, Math.min(20, mix(p0, d[1] + anda(41), k.olhos)))]; v.olha_a = mix(v.olha_a, d[2], k.olhos); v.converge = Math.atan(0.031 / v.olha_a) / rad; for (const m of ['dentro', 'testa', 'olhos', 'mole']) if (V[m] !== undefined) v[m] = (v[m] || 0) + (V[m] - (R[m] || 0)) * k.cara; v.sorriso = Math.max(v.sorriso, (V.sorriso || 0) * k.cara);
  }

  // a pose asked for with the photograph («vida=» of the foto.js): the same laws, with some of the numbers held
  function posa(c, txt) {
    const q = c.quem, k = {}; for (const a of txt.split(/[;+]/)) { const i = a.indexOf(':'); let n = a.slice(0, i); if (n.includes('.')) { const [w, m] = n.split('.'); if (w !== q) continue; n = m; } const x = a.slice(i + 1).split(',').map(y => (isNaN(+y) ? y : +y)); k[n] = x.length > 1 ? x : x[0]; }
    const R0 = (GP.cena && GP.cena.repouso && GP.cena.repouso[q]) || {}, R = k.olha === 'camera' || k.olha === 'outro' ? { ...R0, ...R0.visto } : R0, F = (GP.cena && GP.cena.fotos) || {}, v = k.segundo !== undefined ? { ...GP.vive(c, typeof k.segundo === 'number' ? k.segundo : F[k.segundo] || 0) } : { pisca: 0, olhar: [0, 0], converge: 1.2, olha_a: 1.5, sorriso: R.sorriso || 0, lados: q === 'filha' ? [1, 0.86] : [0.86, 1], olhos: undefined, testa: R.testa || 0, dentro: R.dentro || 0, mole: R.mole || 0, respira: 0, rubor: 0, cabeca: [0, 0, 0], ombros: 0, peso: [0, 0] };
    if (k.olha && k.olha !== 'frente') {
      // (a portrait: the head comes to within eight degrees of where the eyes go; toward the other, who stands at one's side, to within twelve)
      const ombro = k.ombros === undefined ? 1 : 0; let H = [0, 0, 0], r = null, T = null; if (k.olha === 'camera' && c.olho) { const p = c.olho.clone().applyMatrix4(c.grupo.matrixWorld.clone().invert()); T = [p.x, p.y, p.z]; }
      for (let i = 0; i < 4; i++) { const a = k.olha === 'camera' && !T ? [0, 1.7, 1.5] : T || alvoDe(c, q, k.olha, H, [q === 'pai' ? -VIRADO : VIRADO, 0, 0]), [y, p] = graus(menos(a, olhoDe(H))); r = reparte(y, p, k.olha === 'outro' ? 12 : 8); if (k.vira !== undefined) r.pescoco = y * k.vira - r.ombros; H = [r.pescoco + r.ombros * ombro, r.alto, 0]; }
      v.ombros = r.ombros * rad * ombro; v.cabeca = H; const a = T || alvoDe(c, q, k.olha === 'camera' ? 'fogo' : k.olha, H, [q === 'pai' ? -VIRADO : VIRADO, 0, 0]), H2 = k.cabeca ? H.map((x, i) => x + (k.cabeca[i] || 0)) : H, d = graus(desgira(menos(a, olhoDe(H2)), H2)); v.olhar = [macio(d[0], 24), Math.max(-30, Math.min(20, d[1]))]; v.olha_a = d[2]; v.converge = Math.atan(0.031 / d[2]) / rad; }
    for (const n in k) if (!['olha', 'vira', 'segundo'].includes(n)) v[n] = n === 'cabeca' ? v.cabeca.map((x, i) => x + (k[n][i] || 0)) : k[n]; if (v.olhos === undefined) v.olhos = k.sorriso === undefined ? R.olhos || 0 : v.sorriso; return v;
  }

  // (the stage asks the parts in the order they came: the life first, so that all the others read the c.vida of this very picture)
  const VIDA = {
    ordem: 90,
    faz(c) { c.memoria = null; return GP.semPescoco ? null : corpo(c); },
    cada(c) {
      const e = GP.partes.ensaio; c.vida = e && e.pose ? { pisca: 0, olhar: [0, 0], converge: 0, sorriso: 0, testa: 0, respira: 0, cabeca: [0, 0, 0], ...e.pose(c) } : GP.pose ? posa(c, GP.pose) : { ...GP.vive(c, c.t || 0) }; const v = c.vida, d = c.pac('pele:' + c.quem); if (c.visita && c.olho) recebe(c, v); v.palpebra = d && d.palpebra;
      const y = v.cabeca[0] - (v.ombros || 0) / rad; v.cordas = [sst(8, 58, -y), sst(8, 58, y)]; if (c.move) c.move(v);   // (the cord on the side the face leaves)
      // (and every mesh that has the forms wears them now: whoever reads the lids in this same picture — the tear, the shade of the lashes — finds them where they are)
      c.grupo.traverse(o => { if (o.isMesh && o.geometry.morphAttributes.position) GP.vidaDaPele(o, v); }); },
  }; const P0 = GP.partes; delete P0.vida; GP.partes = { vida: VIDA, ...P0 };
})();
