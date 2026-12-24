// som-roteiro: a prova do som num navegador de verdade (nav.sh node qa/foto.js SAIDA celular qa/som-roteiro.js qa/som-bancada.html).
// Mede o que sai de fato: o contexto acorda no toque, os bancos abrem, cada som começa na hora marcada, a emenda da música não falha, a tensão entra sem corte, nada passa de 1.
module.exports = async ({ page, foto, toca, T }) => {
  let mal = 0; const conta = (ok, n, o) => { if (!ok) mal++; console.log((ok ? 'ok    ' : 'FALHA ') + n + (o ? '  ' + o : '')); };
  conta(!(await T('T.Som.acordado()')), 'antes do toque, silêncio'); await toca(200, 20); await page.waitForTimeout(600);
  conta(await T('T.Som.acordado()'), 'o primeiro toque acorda o som'); await T("Promise.all([T.Som.prepara(['mesa','telas']), T.Som.prepara(['poderes','gente'])]).then(() => 1)");
  // (um gravador na saída, sem atrapalhar: o que o limitador recebe e o que vai para o alto-falante)
  await page.evaluate(() => {
    const ac = T.Som.contexto(); window.__grava = async (seg, f) => {
      const p = ac.createScriptProcessor(4096, 2, 2), L = [], t0 = []; const fim = window.__saida; fim.connect(p); p.connect(ac.destination);
      p.onaudioprocess = e => { t0.push(e.playbackTime - 8192 / ac.sampleRate); L.push(new Float32Array(e.inputBuffer.getChannelData(0))); };
      await new Promise(k => setTimeout(k, 260)); const em = ac.currentTime; f && f();
        await new Promise(k => setTimeout(k, seg * 1000)); p.disconnect(); fim.disconnect(p);
      const n = L.reduce((a, x) => a + x.length, 0), y = new Float32Array(n); let o = 0; for (const x of L) { y.set(x, o); o += x.length; } let pico = 0, soma = 0; for (const v of y) {
        pico = Math.max(pico, Math.abs(v)); soma += v * v; }
      const q = Math.round(ac.sampleRate * .02), env = []; for (let i = 0; i + q < n; i += q) { let s = 0; for (let j = 0; j < q; j++) s += y[i + j] * y[i + j]; env.push(+Math.sqrt(s / q).toFixed(4));
        } return { pico, rms: Math.sqrt(soma / n), env, em, t0: t0[0] };
    };
  });
  // (o nó de saída: apanhado pela porta das provas)
  await T('(window.__saida = T.Som.contexto().__fim, 1)'); const temSaida = await T('!!window.__saida'); conta(temSaida, 'a saída está ao alcance da prova'); if (!temSaida) { process.exitCode = 1; return; }
  const muitos = await T("__grava(2.4, () => { for (const n of ['raio','golpe','mare','batida','dobra','plateia-viva','milagre-romano','raridade-lendaria']) T.Som.toca(n); })");
    conta(muitos.pico <= 1 && muitos.pico > .3, 'oito dos grandes de uma vez não estalam', 'pico ' + muitos.pico.toFixed(2));
  const um = await T("__grava(1.2, () => T.Som.toca('botao'))"); conta(um.pico > .01 && um.pico < .5, 'o botão é pequeno e se ouve', 'pico ' + um.pico.toFixed(3));
  const ate = await T("__grava(2.4, () => T.Som.toca('golpe', { ate: 1 }))"); const maior = ate.env.indexOf(Math.max(...ate.env)) * .02; const quer = ate.em - ate.t0 + 1;
    conta(Math.abs(maior - quer) < .12, 'o contato cai na hora pedida', maior.toFixed(2) + ' s, pedido ' + quer.toFixed(2));
  for (const m of ['romano', 'ultimo']) {
    await T(`(T.Som.tensao(0), T.Som.musica('${m}', .1), 1)`); for (let i = 0; i < 40 && await T('T.Som.tocando()') !== m; i++) await page.waitForTimeout(250);
    const c = await T('__grava(5)'); await T('(T.Som.tensao(1), 1)'); await page.waitForTimeout(1500); const t = await T('__grava(5)'); conta(c.rms > .01 && c.pico <= 1, m + ': a música toca', 'rms ' +
      c.rms.toFixed(3) + ' pico ' + c.pico.toFixed(2)); conta(t.rms > c.rms * 1.15 && t.pico <= 1, m + ': a tensão entra por cima', 'rms ' + t.rms.toFixed(3) + ' pico ' + t.pico.toFixed(2));
    const buraco = Math.min(...t.env.slice(20, -5)); conta(buraco > .001, m + ': sem buraco no som', 'o mais baixo ' + buraco);
  }
  await T('(T.Som.musica(null, .2), T.Som.volume({ mudo: true }), 1)'); await page.waitForTimeout(500); const m = await T("__grava(.8, () => T.Som.toca('raio'))"); conta(m.pico < .001, 'mudo é mudo');
    await T('(T.Som.volume({ mudo: false }), 1)');
  const f = await T('Object.keys(T.Som.faltam)'); conta(!f.length, 'nada faltou', f.join(' ')); await foto('bancada'); if (mal) process.exitCode = 1;
};
