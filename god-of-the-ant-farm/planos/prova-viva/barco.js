'use strict';
// How the ship rides: water under five stations of her keel, both sides; each pushes up as far as it is drowned. A mass, a spring, a damping:
// she lags the wave, overshoots a little, falls into the trough no faster than a stone.
(function (X) {
  const EST = [-9, -5, 0, 5, 9], AGUA = -.70; // (the waterline, below the boards)
  X.Barco = class {
    constructor(ondas, forma) {
      this.o = ondas; this.q = [0, 0]; this.x = this.z = 0; this.y = .5; this.vy = 0; this.arf = 0; this.varf = 0; this.bal = 0; this.vbal = 0; this.rumo = 0; this.golpe = 0; this.descanso = 0; this.agua = 0; this.proaV = 0; this.surto = null;
      this.p = []; let P = 0, I = 0, J = 0; for (const x of EST) for (const s of [-1, 1]) { const b = forma.boca(x) * .55, w = forma.boca(x); this.p.push({ x: 0, z: 0, lx: x, lz: s * b, w, h: 0, ant: null }); P += w; I += w * x * x; J += w * b * b; } this.P = P; this.I = I; this.J = J; this.g = { x: 0, z: 0 }; this.pp = { x: 0, z: 0 };
    }
    // one step (a thirtieth of a second at most); the waves are already at this instant; raj: the gust, U the wind
    passo(dt, U, raj, rapido) {
      const o = this.o, v = 1.4; this.q[0] += v * dt; const d = o.desloca(this.q[0], this.q[1]); this.x = this.q[0] + d[0] * .85; this.z = this.q[1] + d[2] * .85;
      const ca = Math.cos(this.rumo), sa = Math.sin(this.rumo); let soma = 0, sp, sb; for (const p of this.p) { const h = o.altura(this.x + ca * p.lx - sa * p.lz, this.z + sa * p.lx + ca * p.lz, p, 1); p.ant = p.ant === null ? h : p.h; p.h = h; p.vh = (h - p.ant) / dt; soma += h * p.w; }
      this.agua = soma / this.P; if (rapido) { this.y += (this.agua - this.y - AGUA) * .5; this.vy = 0; }
      // (the water is asked once a frame; the spring is stepped finer, the water rising evenly in between)
      const n = Math.max(1, Math.ceil(dt * 90)), e = dt / n; for (let i = 1; i <= n; i++) { let F = 0, M = 0, R = 0; sp = Math.sin(this.arf); sb = Math.sin(this.bal);
        for (const p of this.p) { const y = this.y + p.lx * sp - p.lz * sb, im = p.ant + (p.h - p.ant) * i / n - (y + AGUA), vy = this.vy + p.lx * this.varf - p.lz * this.vbal, dentro = Math.max(0, Math.min(1, (im + 1.0) / .8)), f = 9.0 * Math.max(-1.05, Math.min(1.5, im)) + 2.9 * dentro * Math.max(-9, Math.min(9, p.vh - vy)); F += p.w * f; M += p.w * p.lx * f; R -= p.w * p.lz * f; }
        // (the roll is the slowest and the longest to die; the gust leans her)
        const adern = -.0020 * U * raj; this.vy += F / this.P * e; this.y += this.vy * e; this.varf += (M / this.I - .25 * this.varf) * e; this.arf += this.varf * e; this.vbal += (R / this.J * .28 - (this.bal - adern) * 1.5 - .42 * this.vbal) * e; this.bal += this.vbal * e; this.arf = Math.max(-.6, Math.min(.6, this.arf)); this.bal = Math.max(-.55, Math.min(.55, this.bal)); }
      this.rumo = .05 * X.onda(o.t * .07, 9) + .025 * X.onda(o.t * .21, 11);
      // the bow against a crest: how fast she buries it
      const px = 10.6, bx = this.x + ca * px, bz = this.z + sa * px, hb = o.altura(bx, bz, this.pp, 1), im = hb - (this.y + px * sp - .1), vi = this.pa === undefined ? 0 : (im - this.pa) / dt; this.pa = im; this.descanso -= dt; this.surto = null; this.proa = im;
      if (this.descanso < 0 && im > -.35 && vi > 1.3 && U > 9) { this.descanso = 1.5; this.surto = { x: bx, y: hb + .1, z: bz, k: Math.min(1, .25 + (vi - 1.3) / 2.2) * X.suave(8, 20, U) }; }
    }
  };
})(window.X = window.X || {});
