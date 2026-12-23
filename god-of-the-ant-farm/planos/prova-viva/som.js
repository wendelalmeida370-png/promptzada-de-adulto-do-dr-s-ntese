'use strict';
// The sound, made in the page: noise shaped by the same numbers that move the sea. The storm that never stops goes
// through one door, what happens (the thunder, the bow, the creak) through another: when something happens the first steps back. One limiter at the end.
(function (X) {
  X.Som = class {
    constructor() {
      const A = window.AudioContext || window.webkitAudioContext, c = this.c = new A(); this.mestre = c.createGain(); this.mestre.gain.value = 0; const k = c.createDynamicsCompressor(), s = c.createGain(); k.threshold.value = -8; k.knee.value = 4; k.ratio.value = 20; k.attack.value = .002; k.release.value = .22; s.gain.value = .85; this.mestre.connect(k); k.connect(s); s.connect(c.destination);
      this.tempo = c.createGain(); this.tempo.gain.value = 1; this.tempo.connect(this.mestre); this.fatos = c.createGain(); this.fatos.connect(this.mestre); this.liga = true;
      this.rosa = this.ruido(7, 0); this.pardo = this.ruido(9, 1); this.branco = this.ruido(5, 2);
      this.vento = this.camada(this.rosa, 'bandpass', 420, .7, 0); this.uivo = this.camada(this.rosa, 'bandpass', 900, 5, .23); this.cordas = this.camada(this.branco, 'bandpass', 2300, 9, -.35); this.mar = this.camada(this.pardo, 'lowpass', 260, .5, 0); this.chia = this.camada(this.rosa, 'highpass', 1500, .4, .1); this.chuva = this.camada(this.branco, 'highpass', 3200, .5, -.1); this.tabuas = this.camada(this.branco, 'bandpass', 1300, .9, .15); this.fundo = this.camada(this.pardo, 'lowpass', 75, .6, -.3);
      this.rangeu = 0; this.lado = 0; this.nivelFundo = .26; this.volume(true, 2.5);
    }
    // pink, brown or white, a few seconds that close on themselves
    ruido(s, tipo) { const c = this.c, n = Math.floor(c.sampleRate * s), b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0), r = X.semente(31 + tipo); let a = 0, p = 0, q = 0, f = 0; for (let i = 0; i < n; i++) { const w = r() * 2 - 1; if (tipo === 2) d[i] = w * .6; else if (tipo === 1) { f = f * .996 + w * .06; d[i] = f * 1.6; } else { a = .99765 * a + w * .099; p = .963 * p + w * .2965; q = .57 * q + w * 1.0527; d[i] = (a + p + q + w * .1848) * .16; } } const m = Math.floor(c.sampleRate * .25); for (let i = 0; i < m; i++) { const t = i / m; d[i] = d[i] * Math.sqrt(t) + d[n - m + i] * Math.sqrt(1 - t); } const e = c.createBuffer(1, n - m, c.sampleRate); e.getChannelData(0).set(d.subarray(0, n - m)); return e; }
    lugar(p) { const c = this.c; if (c.createStereoPanner) { const s = c.createStereoPanner(); s.pan.value = p; return s; } return c.createGain(); }
    camada(b, tipo, f, q, p) { const c = this.c, s = c.createBufferSource(); s.buffer = b; s.loop = true; const fl = c.createBiquadFilter(); fl.type = tipo; fl.frequency.value = f; fl.Q.value = q; const g = c.createGain(); g.gain.value = 0; const l = this.lugar(p); s.connect(fl); fl.connect(g); g.connect(l); l.connect(this.tempo); s.start(0, Math.random() * 2); return { g: g.gain, f: fl.frequency }; }
    volume(l, s) { this.liga = l; const t = this.c.currentTime; this.mestre.gain.cancelScheduledValues(t); this.mestre.gain.setTargetAtTime(l ? .9 : 0, t, (s || .3) / 3); }
    esconde(e) { if (e) this.c.suspend(); else this.c.resume(); }
    mexe(o) { // a frame of the storm: the wind, the gust, the rain, the ship
      const t = this.c.currentTime; if (this.c.state !== 'running' || t - (this.ult || 0) < .05) return; this.ult = t; const v = o.U * o.raj, k = Math.min(1.3, v / 24), d = (p, x) => p.setTargetAtTime(x, t, .18);
      // (the calm is truly quiet, so that the gale is truly loud)
      const calmo = (.42 + .58 * X.suave(5, 20, o.U)) * (1 - .16 * X.suave(24, 30, o.U)), C = (g, x) => d(g, x * calmo * this.nivelFundo);
      C(this.vento.g, .03 + .55 * k * k); d(this.vento.f, 260 + 460 * k); C(this.uivo.g, .55 * Math.max(0, k - .45) ** 1.5); d(this.uivo.f, 560 + 620 * k * o.raj); C(this.cordas.g, .22 * Math.max(0, k * o.raj - .7)); d(this.cordas.f, 1700 + 900 * k * o.raj); C(this.mar.g, .16 + .5 * Math.min(1, o.Hs / 8)); d(this.mar.f, 180 + 190 * k); C(this.chia.g, .03 + .20 * k * (.7 + .3 * Math.abs(o.bal) * 6)); C(this.chuva.g, .16 * o.chuva); C(this.tabuas.g, .13 * o.chuva); C(this.fundo.g, .5 * Math.min(1, o.Hs / 7));
      const s = Math.sign(o.vbal); if (s !== this.lado && Math.abs(o.bal) > .035 && t - this.rangeu > 1.3) { this.rangeu = t; this.range(Math.min(1, Math.abs(o.bal) * 7), s); } if (Math.abs(o.vbal) > .02) this.lado = s;
    }
    // the storm steps back (to q of itself) while something is heard, and returns
    recua(t, q, d) { const g = this.tempo.gain; g.setTargetAtTime(q, t, .06); g.setTargetAtTime(1, t + d, .7); }
    range(k, s) { // the hull creaks at the end of a roll: wood that sticks and slips, faster and slower
      const c = this.c, t = c.currentTime + .02, n = c.createOscillator(), g = c.createGain(), e = c.createGain(), f = c.createBiquadFilter(), f2 = c.createBiquadFilter(), d = .5 + Math.random() * .7, b = 46 + Math.random() * 36; n.type = 'sawtooth'; n.frequency.setValueAtTime(b, t); n.frequency.linearRampToValueAtTime(b * 1.7, t + d * .45); n.frequency.linearRampToValueAtTime(b * .8, t + d); f.type = f2.type = 'bandpass'; f.frequency.value = 520 + Math.random() * 260; f.Q.value = 7; f2.frequency.value = 1150 + Math.random() * 500; f2.Q.value = 9; e.gain.value = .6; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.17 * k, t + d * .3); g.gain.linearRampToValueAtTime(0, t + d);
      const l = this.lugar(.4 * s); n.connect(f); n.connect(f2); f.connect(g); f2.connect(e); e.connect(g); g.connect(l); l.connect(this.fatos); n.start(t); n.stop(t + d + .05);
    }
    golpe(b, t, d, tipo, f0, f1, q, v, p, sobe) { const c = this.c, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), l = this.lugar(p); s.buffer = b; s.loop = true; f.type = tipo; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + d); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + sobe); g.gain.setTargetAtTime(0, t + sobe, d / 3.2); s.connect(f); f.connect(g); g.connect(l); l.connect(this.fatos); s.start(t, Math.random() * 3); s.stop(t + d * 1.6); return g; }
    proa(k) { if (this.c.state !== 'running') return; const t = this.c.currentTime + .01; this.recua(t, .45, .9); this.golpe(this.pardo, t, 1.1, 'lowpass', 340, 70, .8, 1.5 * k, 0, .03); this.golpe(this.rosa, t + .05, 1.9, 'bandpass', 1500, 520, .5, .55 * k, -.1, .12); this.golpe(this.branco, t + .55, 1.5, 'highpass', 2600, 4200, .4, .16 * k, .12, .35); }
    trovao(d, k, atraso) { // after the distance's time: a crack when near, a long roll when far
      if (this.c.state !== 'running' || d > 26000) return; const t = this.c.currentTime + d / 343 + atraso, p = Math.random() * .8 - .4, perto = Math.max(0, Math.min(1, 1.25 - d / 1900)), v = k * Math.min(1.6, 3800 / (d + 900)); if (perto > 0) { this.golpe(this.branco, t, .5, 'highpass', 1400, 500, .5, .9 * perto * k, p, .004); this.golpe(this.rosa, t + .03, .9, 'bandpass', 900, 160, .6, 1.3 * perto * k, p, .01); }
      const c = this.c, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), l = this.lugar(p * .6), dur = 5 + Math.random() * 3 + d / 2500; s.buffer = this.pardo; s.loop = true; f.type = 'lowpass'; const f0 = 150 + 900 * Math.exp(-d / 2200); f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(60, t + dur); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1.7 * v, t + .06 + d / 26000); let x = t + .3; while (x < t + dur) { const e = (1 - (x - t) / dur) ** 1.4; g.gain.linearRampToValueAtTime(1.7 * v * e * (.25 + .75 * Math.random()), x); x += .12 + Math.random() * .5; } g.gain.linearRampToValueAtTime(0, t + dur + .2);
      s.connect(f); f.connect(g); g.connect(l); l.connect(this.fatos); s.start(t, Math.random() * 4); s.stop(t + dur + .4);
      // (a telephone has no low notes: the same roll again, higher, so that it is heard there too)
      const m = c.createBufferSource(), b = c.createBiquadFilter(), h = c.createGain(); m.buffer = this.rosa; m.loop = true; b.type = 'bandpass'; b.Q.value = .6; b.frequency.setValueAtTime(260 + 500 * Math.exp(-d / 2600), t); b.frequency.exponentialRampToValueAtTime(190, t + dur); h.gain.value = 1.5; m.connect(b); b.connect(h); h.connect(g); m.start(t, Math.random() * 4); m.stop(t + dur + .4);
      this.recua(t, perto > 0 ? .25 : .42, dur * .55);
    }
  };
})(window.X = window.X || {});
