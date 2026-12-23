'use strict';
// How the ship rides: water under seven stations of her keel, both sides; each pushes up as far as it is drowned. A mass, a spring, a damping:
// she lags the wave, overshoots a little, falls into the trough no faster than a stone.
(function (X) {
  const EST = [-9, -6, -3, 0, 3, 6, 9], AGUA = -.62; // (the waterline, below the boards)
  X.Barco = class {
    constructor(ondas, forma) {
      this.o = ondas; this.q = [0, 0]; this.x = this.z = 0; this.y = .5; this.vy = 0; this.arf = 0; this.varf = 0; this.bal = 0; this.vbal = 0; this.rumo = 0; this.golpe = 0; this.descanso = 0; this.agua = 0; this.proaV = 0; this.surto = null;
      this.p = []; let P = 0, I = 0, J = 0; for (const x of EST) for (const s of [-1, 1]) { const b = forma.boca(x) * .55, w = forma.boca(x); this.p.push({ x: 0, z: 0, lx: x, lz: s * b, w, h: 0, ant: null }); P += w; I += w * x * x; J += w * b * b; } this.P = P; this.I = I; this.J = J; this.g = { x: 0, z: 0 }; this.pp = { x: 0, z: 0 };
    }
    // one step of 1/60 s; the waves are already at this instant; rajada: the gust, U the wind
    passo(dt, U, raj, rapido) {
      const o = this.o, v = 1.4; this.q[0] += v * dt; const d = o.desloca(this.q[0], this.q[1]); this.x = this.q[0] + d[0] * .85; this.z = this.q[1] + d[2] * .85;
      const ca = Math.cos(this.rumo), sa = Math.sin(this.rumo), sp = Math.sin(this.arf), sb = Math.sin(this.bal); let F = 0, M = 0, R = 0, soma = 0;
      for (const p of this.p) { const x = this.x + ca * p.lx - sa * p.lz, z = this.z + sa * p.lx + ca * p.lz, h = o.altura(x, z, p, 1), vh = p.ant === null ? 0 : (h - p.ant) / dt; p.ant = h; p.h = h; soma += h * p.w;
        const y = this.y + p.lx * sp - p.lz * sb, im = h - (y + AGUA), vy = this.vy + p.lx * this.varf - p.lz * this.vbal, dentro = Math.max(0, Math.min(1, (im + 1.0) / .8)); const f = 9.0 * Math.max(-1.05, Math.min(1.5, im)) + 2.9 * dentro * Math.max(-9, Math.min(9, vh - vy)); p.im = im; F += p.w * f; M += p.w * p.lx * f; R -= p.w * p.lz * f; }
      this.agua = soma / this.P; if (rapido) { this.y += (this.agua - this.y - AGUA) * .5; this.vy = 0; }
      this.vy += F / this.P * dt; this.y += this.vy * dt; this.varf += (M / this.I - .25 * this.varf) * dt; this.arf += this.varf * dt;
      // (the roll is the slowest and the longest to die; the gust leans her)
      const adern = -.0022 * U * raj; this.vbal += (R / this.J * .34 - (this.bal - adern) * 1.3 - .32 * this.vbal) * dt; this.bal += this.vbal * dt; this.arf = Math.max(-.6, Math.min(.6, this.arf)); this.bal = Math.max(-.55, Math.min(.55, this.bal));
      this.rumo = .05 * X.onda(o.t * .07, 9) + .025 * X.onda(o.t * .21, 11);
      // the bow against a crest: how fast she buries it
      const px = 10.6, bx = this.x + ca * px, bz = this.z + sa * px, hb = o.altura(bx, bz, this.pp, 1), im = hb - (this.y + px * sp - .1), vi = this.pa === undefined ? 0 : (im - this.pa) / dt; this.pa = im; this.descanso -= dt; this.surto = null; this.proa = im;
      if (this.descanso < 0 && im > -.35 && vi > 1.3 && U > 9) { this.descanso = 1.5; this.surto = { x: bx, y: hb + .1, z: bz, k: Math.min(1, (vi - 1.0) / 3.2) * X.suave(8, 20, U) }; }
    }
  };
})(window.X = window.X || {});
