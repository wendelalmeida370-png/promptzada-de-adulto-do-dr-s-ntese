// movimento-tela: o movimento do corpo no navegador (20b, D-355 a D-369) — as teclas, o mouse, o controle de jogo, o toque, os
// painéis e a câmera pelo jogo de verdade (o 3D desenhado, a qualidade leve, quadros dirigidos à mão):
//   bash qa/navegador.sh node qa/movimento-tela.js PASTA        (as fotos vão para PASTA; ONLY=t1,t5 roda só essas)
//   t1 as teclas: W trota no mesmo quadro, Shift dispara, Caps Lock anda devagar, C agacha e levanta, Q esquiva
//   t2 a janela perde o foco com W segurado: nenhuma tecla fica presa, o corpo para
//   t3 um painel (a ficha, Tab) com W segurado: o corpo para enquanto ele está aberto e volta a andar quando fecha — sem apertar W de
//      novo; o painel pede o mouse de volta (Input3D.free / regain)
//   t4 os botões do mouse são ações: o do meio trava a mira na pessoa à frente (e solta), o esquerdo com o mouse livre não ataca
//   t5 o controle de jogo (a API Gamepad, um controle de mentira): o bastão esquerdo anda (a meio anda, todo trota), o direito vira
//      a câmera, A pula, B esquiva, Start abre o menu
//   t6 o toque: o bastão (a zona morta, a meio, todo, além do anel), os botões que aparecem conforme o momento (o de travar só com
//      alguém à frente), Esquivar esquiva, Agachar agacha
//   t7 a câmera junto das paredes: andando colado a uma casa e girando a câmera em volta, o olho nunca dentro de nada, e sai de
//      novo devagar (sem saltos para fora); a mira travada marcada na tela
//   t8 o corpo desenhado: o rumo e a altura do corpo que o 3D desenha (People3D.avatar) seguem o corpo sem saltos, a 144 quadros
//   t9 sem erro de página, aviso no console nem erro de módulo
//   t10 no celular (em pé, deitado, pequeno) e no tablete: os botões dos dedos acima da barra e dos cantos, longe do corpo, dentro da tela; só a
//      notícia mais nova (L-1246); cada botão com o seu sinal, e a palavra inteira dentro do círculo (D-1077, L-2315); os avisos de
//      baixo e a dica do começo fora dos botões; com todos os botões, os verbos, a meta, um chamado e três falas ao mesmo tempo, nada fica sobre nada (L-2315)
//   t11 o jogo sabe que é dedo desde o primeiro toque, onde quer que ele caia (L-2316): os botões já na tela quando se entra num
//      corpo, a dica em gestos e nunca em teclas, o anel do polegar desenhado até ao primeiro empurrão; uma tecla de verdade e volta
//      o que é do teclado
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const path = require('path'); const fs = require('fs');
const ROOT = path.resolve(__dirname, '..');
const OUT = process.argv[2] || path.join(require('os').tmpdir(), 'movimento-tela'); fs.mkdirSync(OUT, { recursive: true });
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean); const want = k => !ONLY.length || ONLY.includes(k);
(async () => {
  const browser = await chromium.launch({ args: ['--js-flags=--max-old-space-size=8192', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1000, height: 640 }, hasTouch: true });
  const errs = []; page.on('pageerror', e => errs.push(e.message + ' ' + (e.stack || '').split('\n').slice(0, 3).join(' | ')));
  page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver Message|GroupMarkerNotSet|software WebGL/.test(t)) errs.push('console: ' + t.slice(0, 300)); });
  // (the browser's loop off — the frames are the proof's —, and a controller the proof can hold: navigator.getGamepads gives it)
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } window.__pad = null; const g0 = navigator.getGamepads ? navigator.getGamepads.bind(navigator) : null; navigator.getGamepads = () => (window.__pad ? [window.__pad] : g0 ? g0() : []); });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto('file://' + path.join(ROOT, 'index.html')); await page.waitForTimeout(900); await page.waitForFunction(() => !(window.G && G.Ground3D && G.Ground3D.texReady) || G.Ground3D.texReady(), null, { timeout: 120000 });
  await page.waitForFunction(() => !(window.G && G.Movel3D && G.Movel3D.wantAll) || G.Movel3D.wantAll(), null, { polling: 200 }); // (the models' packs in before an inside is photographed: T-2164)
  await page.addScriptTag({ path: __dirname + '/qa.js' });
  await page.addScriptTag({ path: path.join(ROOT, 'worlds', 'cidade.js') });
  const fails = []; const ok = (name, cond, info) => { console.log(`${cond ? 'PASSOU' : 'FALHOU'} | movimento-tela ${name} | ${info}`); if (!cond) fails.push(name); };
  const shot = async (name, antes) => { await page.evaluate(() => { G.Realm.setQuality('media'); for (let k = 0; k < 8; k++) G.Main.frameFor(33); }); if (antes) await page.evaluate(antes); try { await page.screenshot({ path: path.join(OUT, name + '.png'), timeout: 180000 }); } catch (e) { console.log('(foto ' + name + ' não saiu)'); }
    // (back to the light preset, and drawn in it: the verifier reads the beasts' levels against the edges of the preset of now — a
    // picture left at the photo's would be the wrong level for it, T-1388)
    await page.evaluate(() => { G.Realm.setQuality('baixa'); for (let k = 0; k < 2; k++) G.Main.frameFor(33); }); };
  const E = (fn, arg) => page.evaluate(fn, arg);
  await E(() => {
    const X = window.__X = {
      f(n, ms) { for (let k = 0; k < n; k++) G.Main.frameFor(ms || 33, true); },
      until(c, max, ms) { for (let k = 0; k < (max || 400); k++) { if (c()) return k; G.Main.frameFor(ms || 33, true); } return c() ? max : -1; },
      key(k, down, o) { window.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', Object.assign({ key: k, bubbles: true }, o || {}))); },
      body: () => G.Possess.body(), st: () => G.Avatar.state(),
      // (a fresh «cidade», by day, the body a grown-up of the biggest town on open ground, the camera toward open ground)
      fresh() { G.Realm.setQuality('baixa'); G.Save.apply(JSON.parse(G.Ready.data.cidade)); G.Main.mode = 'game'; document.querySelector('#menu').classList.add('hidden'); G.UI.showHUD(true); G.UI.setSpeed(1); if (G.Audio) G.Audio.mute = true;
        const S = G.S; const towns = [...S.settlements.values()].sort((a, b) => G.Village.pop(b.id) - G.Village.pop(a.id));
        const ad = () => [...S.villagers.values()].filter(o => o.age >= 18 && o.age < 50 && !o.inside && !o.sleeping && G.Possess.can(o).ok && (!o.carry || !o.carry.n));
        for (let t = 0; t < G.DAY_LEN * 20 && !ad().length; t++) G.debug.step(0.05);
        const v = ad().filter(o => o.set === towns[0].id)[0] || ad()[0];
        X.base = new Set(QA.check().filter(e => e.sev <= 3).map(e => e.id + '|' + e.msg));
        if (!G.Modes.enter(v)) return null; X.until(() => G.Modes.state === 'INC', 300); X.f(4);
        G.Cam3D.yaw = X.openYaw(v.x, v.y); X.f(4); return v.id; },
      openYaw(x, y) { const okA = a => { for (let r = 0.25; r <= 1.5; r += 0.25) if (!G.W.walkableXY(x + Math.cos(a) * r, y + Math.sin(a) * r)) return false; return true; }; let best = 0, bl = -1;
        for (let k = 0; k < 16; k++) { const a = k * Math.PI / 8; let l = 0; for (let r = 0.25; r <= 3; r += 0.25) { if (!G.W.walkableXY(x + Math.cos(a) * r, y + Math.sin(a) * r)) break; l = r; } if (l > bl) { bl = l; best = a; } } void okA; return best; },
      qa: () => QA.check().filter(e => e.sev <= 2 && !X.base.has(e.id + '|' + e.msg)).map(e => `${e.id}/S${e.sev}: ${e.msg}`),
      // (the stage: the longest straight way of open ground three tiles wide the world has — no tree, stone, building, water or road
      // —; reset puts the body at its start, at rest, the eye along it, the breath whole — as the Node proof's, T-1386)
      corridor() {
        if (X.cor !== undefined) return X.cor; const S = G.S, W = G.W, N = G.N;
        const okT = (x, y) => { if (!W.inb(x, y)) return false; const i = W.idx(x, y); return !(!W.walkable(i) || S.occ[i] || S.treeAt[i] || S.objAt[i] || S.type[i] <= G.T.RIVER || S.slope[i] > 1.0 || S.wall[i] || S.road[i]); };
        const wide = (x, y, dx, dy) => okT(x, y) && okT(x - dy, y + dx) && okT(x + dy, y - dx); let best = 0, at = null;
        for (let y = 2; y < N - 2; y++) for (let x = 2; x < N - 2; x++) for (const [dx, dy] of [[1, 0], [0, 1]]) { let n = 0; while (wide(x + dx * n, y + dy * n, dx, dy)) n++; if (n > best && G.W.reaches(X.body(), x + 0.5, y + 0.5)) { best = n; at = { x, y, dx, dy, n }; } }
        return (X.cor = at);
      },
      reset() { G.Input3D.release(); G.Cam3D.unlock(); X.f(4); const c = X.corridor(); if (c) { G.Avatar.place(c.x + 0.5, c.y + 0.5); X.f(20); G.Cam3D.yaw = Math.atan2(c.dy, c.dx); } else { const v = X.body(); X.f(20); G.Cam3D.yaw = X.openYaw(v.x, v.y); } G.Avatar.state().stamina = 100; X.f(4); },
    };
  });
  const id = await E(() => __X.fresh());
  if (!id) { ok('palco', false, 'ninguém para encarnar'); await browser.close(); process.exit(1); }

  // ================================ t1: as teclas ================================
  if (want('t1')) {
    const r = await E(() => {
      const st = __X.st(); __X.reset(); const P = G.Avatar.paces ? null : null; void P;
      // (W: the first frame after the press already moves; then the jog)
      __X.key('w', true); G.Main.frameFor(16.7, true); const first = st.speed; __X.f(30); const jog = st.speed;
      __X.key('Shift', true); __X.f(35); const sprint = st.speed; const gait = st.gait; __X.key('Shift', false); __X.key('w', false); __X.reset();
      // (Caps Lock: the walk kept to, by its light)
      // (every key the browser gives with the lock on says so — the W too: modifierCapsLock)
      __X.key('CapsLock', true, { modifierCapsLock: true }); __X.key('CapsLock', false, { modifierCapsLock: true }); __X.key('w', true, { modifierCapsLock: true }); __X.f(40); const walk = st.speed; const walkOn = G.Input3D.walk;
      __X.key('CapsLock', true, { modifierCapsLock: false }); __X.key('CapsLock', false, { modifierCapsLock: false }); __X.key('w', false); __X.reset();
      // (C: crouched; C again: up)
      __X.key('w', true); __X.key('c', true); __X.key('c', false); __X.f(30); const cr = st.crouch, crSp = st.speed; __X.key('c', true); __X.key('c', false); __X.f(6); const up = !st.crouch;
      // (Q: the dodge)
      __X.key('q', true); __X.key('q', false); let dg = false; for (let k = 0; k < 10; k++) { G.Main.frameFor(16.7, true); if (st.dodge) dg = true; }
      __X.key('w', false); __X.f(30); const P2 = G.Avatar.paces();
      return { first: +first.toFixed(2), jog: +jog.toFixed(2), sprint: +sprint.toFixed(2), gait, walk: +walk.toFixed(2), walkOn, cr, crSp: +crSp.toFixed(2), up, dg, paces: P2 && { walk: +P2.walk.toFixed(2), jog: +P2.jog.toFixed(2), sprint: +P2.sprint.toFixed(2) } };
    });
    ok('t1 W trota já no quadro do aperto, Shift dispara, Caps Lock anda devagar, C agacha e levanta, Q esquiva', r.first > 0.3 && r.jog > r.walk * 1.4 && r.sprint > r.jog * 1.3 && r.walkOn && r.cr && r.crSp < r.walk && r.up && r.dg, JSON.stringify(r));
  }
  // ================================ t2: o foco perdido ================================
  if (want('t2')) {
    const r = await E(() => { const st = __X.st(); __X.reset(); let ups = 0; G.Input3D.onUp('frente', () => { ups++; });
      __X.key('w', true); __X.f(20); const moving = st.speed; window.dispatchEvent(new Event('blur')); __X.f(30);
      return { moving: +moving.toFixed(2), held: !!G.Input3D.down.frente, after: +st.speed.toFixed(3), ups }; });
    ok('t2 a janela perde o foco com W segurado: a tecla é solta (e ouvida), o corpo para', r.moving > 1 && !r.held && r.after < 0.05 && r.ups === 1, JSON.stringify(r));
  }
  // ================================ t3: o painel ================================
  if (want('t3')) {
    const r = await E(() => { const st = __X.st(); __X.reset();
      __X.key('w', true); __X.f(20); const before = st.speed;
      __X.key('Tab', true); __X.key('Tab', false); __X.f(30); const panel = G.Modes.panel(), inPanel = st.speed, held = !!G.Input3D.down.frente;
      __X.key('Tab', true); __X.key('Tab', false); __X.f(30); const after = st.speed, closed = !G.Modes.panel();
      __X.key('w', false); __X.f(20);
      return { before: +before.toFixed(2), panel, inPanel: +inPanel.toFixed(3), held, closed, after: +after.toFixed(2) }; });
    ok('t3 a ficha aberta com W segurado: o corpo para; fechada, volta a andar sem apertar W de novo', r.before > 1 && r.panel && r.inPanel < 0.05 && r.held && r.closed && r.after > 1, JSON.stringify(r));
  }
  // ================================ t4: os botões do mouse ================================
  if (want('t4')) {
    const r = await E(() => { const st = __X.st(); __X.reset(); const v = __X.body(); const S = G.S;
      // (someone of the world four metres ahead of the eye, held still there)
      const o = [...S.villagers.values()].find(q => q !== v && q.age > 16 && !q.inside && !q.aboard && !q.held && G.Possess.can(q).ok);
      const yaw = G.Cam3D.yaw; G.Vg.endTask(o); o.x = v.x + Math.cos(yaw); o.y = v.y + Math.sin(yaw); o.path = null; o.downT = S.clock + 60; __X.f(10);
      const cv = G.Realm.canvas(); let atk = 0; G.Input3D.on('atacar', () => { atk++; });
      const md = (btn, t) => cv.dispatchEvent(new MouseEvent(t, { button: btn, bubbles: true, clientX: 500, clientY: 320 }));
      md(1, 'mousedown'); window.dispatchEvent(new MouseEvent('mouseup', { button: 1, bubbles: true })); __X.f(6); const locked = G.Cam3D.locked(); const on = !!locked; const who = locked && locked.id;
      __X.f(20); const strafe = st.strafe;
      md(1, 'mousedown'); window.dispatchEvent(new MouseEvent('mouseup', { button: 1, bubbles: true })); __X.f(4); const off = !G.Cam3D.locked();
      // (the left button with the mouse free: it asks for the mouse, it is no blow)
      md(0, 'mousedown'); window.dispatchEvent(new MouseEvent('mouseup', { button: 0, bubbles: true })); __X.f(2);
      o.downT = 0; return { on, strafe, off, atk, alvo: who, posto: o.id }; });
    ok('t4 o botão do meio trava a mira na pessoa à frente e solta; o esquerdo com o mouse livre não ataca', r.on && r.off && r.atk === 0, JSON.stringify(r));
  }
  // ================================ t5: o controle de jogo ================================
  if (want('t5')) {
    const r = await E(() => { const st = __X.st(); __X.reset();
      const pad = window.__pad = { id: 'controle da prova', index: 0, connected: true, mapping: 'standard', timestamp: 0, axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, () => ({ pressed: false, touched: false, value: 0 })) };
      __X.f(4); pad.axes[1] = -0.55; __X.f(40); const half = st.speed; pad.axes[1] = -1; __X.f(40); const full = st.speed; pad.axes[1] = 0; __X.f(30);
      const y0 = G.Cam3D.yaw; pad.axes[2] = 1; __X.f(15); const turned = G.Cam3D.yaw - y0; pad.axes[2] = 0; __X.f(4);
      const press = (i, n) => { pad.buttons[i] = { pressed: true, touched: true, value: 1 }; __X.f(n || 1); pad.buttons[i] = { pressed: false, touched: false, value: 0 }; };
      press(0); const jumped = st.loco === 'air' || st.vy > 0; __X.f(40);
      pad.axes[1] = -1; __X.f(10); press(1); let dg = !!st.dodge; for (let k = 0; k < 6 && !dg; k++) { G.Main.frameFor(16.7, true); dg = !!st.dodge; } pad.axes[1] = 0; __X.f(40);
      press(9); __X.f(2); const menu = G.Modes.menuOpen(); press(9); __X.f(2); const shut = !G.Modes.menuOpen();
      const dev = G.Input3D.device, label = G.Input3D.label('interagir'); window.__pad = null; __X.f(4);
      const P = G.Avatar.paces(); return { half: +half.toFixed(2), full: +full.toFixed(2), walk: +P.walk.toFixed(2), jog: +P.jog.toFixed(2), turned: +turned.toFixed(2), jumped, dg, menu, shut, dev, label }; });
    ok('t5 o controle: a meio anda, todo trota, o bastão direito vira a câmera, A pula, B esquiva, Start abre e fecha o menu; a tela diz os botões dele', r.half < r.walk * 1.2 && r.full > r.jog * 0.85 && r.turned > 0.5 && r.jumped && r.dg && r.menu && r.shut && r.dev === 'pad' && r.label === 'X', JSON.stringify(r));
  }
  // ================================ t11: o dedo desde o primeiro toque (L-2316) ================================
  // (before t6, which pushes the ring: whoever has pushed it once never sees it wait again)
  // (every proof set «touch» by its own hand, and so none saw it: until the picture itself was touched, the body's screen on a
  // phone spoke of keys and had no buttons. Here a real finger touches the page while the god watches, and only then a body is taken)
  if (want('t11')) {
    await page.setViewportSize({ width: 390, height: 844 }); await page.waitForTimeout(300);
    const antes = await E(() => { __X.reset(); G.Modes.leave(); __X.until(() => G.Modes.state === 'GOD', 400); __X.f(4); G.Input3D.touch = false; G.Input3D.device = 'kb'; document.querySelector('#inc-hud .ih-touch').classList.add('hidden'); G.UI.setSpeed(0); return { st: G.Modes.state, dev: G.Input3D.device }; });
    await page.touchscreen.tap(195, 300);
    const r = await E(() => { const dev = G.Input3D.device; G.UI.setSpeed(1);
      const S = G.S; let v = null; for (let t = 0; t < 4000 && !v; t++) { v = [...S.villagers.values()].find(o => o.age >= 18 && o.age < 50 && !o.inside && !o.sleeping && G.Possess.can(o).ok) || null; if (!v) G.debug.step(0.05); }
      if (!v || !G.Modes.enter(v)) return { dev, st: 'sem corpo' }; __X.until(() => G.Modes.state === 'INC', 400); __X.f(6);
      const q = s => document.querySelector('#inc-hud ' + s), ve = e => !!e && !e.classList.contains('hidden') && e.getBoundingClientRect().height > 0;
      const dica = q('.ih-hint'), anel = q('.ih-stick'), raiz = document.querySelector('#inc-root');
      const o = { dev, st: G.Modes.state, botoes: !q('.ih-touch').classList.contains('hidden') && ve(q('.ih-touch button[data-k="pular"]')) ? G.IncUI.touchButtons() : [], dica: ve(dica) ? dica.textContent : '', teclas: dica ? dica.querySelectorAll('kbd').length : -1, dedo: !!dica && dica.classList.contains('dedo'), mao: raiz.classList.contains('toque') };
      // (the first words are read before the ring comes: no word of the moment on the screen any more, within the time of the first hint)
      o.falas = __X.until(() => !document.querySelector('#inc-hud .ih-toasts > *'), 300); __X.f(10); o.anel = !!anel && anel.classList.contains('ghost') && ve(anel);
      // (the first push: the ring is the thumb's from then on, and never waits drawn again)
      const cv = G.Realm.canvas(), T = (x, y) => new Touch({ identifier: 1, target: cv, clientX: x, clientY: y }), ev = (n, x, y, up) => cv.dispatchEvent(new TouchEvent(n, { changedTouches: [T(x, y)], touches: up ? [] : [T(x, y)], cancelable: true, bubbles: true }));
      ev('touchstart', 90, 600); ev('touchmove', 90, 560); __X.f(4); o.naMao = anel.classList.contains('on') && !anel.classList.contains('ghost'); ev('touchend', 90, 560, true); __X.f(4); o.depois = anel.classList.contains('ghost');
      // (a real key, and the screen speaks of keys again)
      __X.key('w', true); __X.f(3); __X.key('w', false); __X.f(3); o.tecla = { dev: G.Input3D.device, mao: raiz.classList.contains('toque'), botoes: ve(q('.ih-touch button[data-k="pular"]')) };
      // (and the finger again: its screen back, whole; the click a browser makes of a tap is not a mouse's — L-2316b)
      ev('touchstart', 300, 500); __X.f(3); ev('touchend', 300, 500, true); cv.dispatchEvent(new MouseEvent('mousedown', { button: 0, bubbles: true, cancelable: true })); __X.f(3);
      o.volta = { dev: G.Input3D.device, mao: raiz.classList.contains('toque'), botoes: ve(q('.ih-touch button[data-k="pular"]')) }; return o; });
    await page.setViewportSize({ width: 1000, height: 640 }); await page.waitForTimeout(300); await E(() => { for (let k = 0; k < 4; k++) G.Main.frameFor(33, true); });
    ok('t11 o jogo sabe que é dedo desde o primeiro toque: os botões já lá ao entrar no corpo, a dica em gestos, o anel do polegar à espera e nunca mais depois do primeiro empurrão; uma tecla, e volta o do teclado, sem os botões do polegar; outro toque, e eles voltam', antes.dev === 'kb' && r.dev === 'touch' && r.st === 'INC' && ['pular', 'interagir', 'correr', 'esquivar', 'agachar', 'menu'].every(a => (r.botoes || []).includes(a)) && !!r.dica && r.teclas === 0 && r.dedo && r.mao && r.anel && r.naMao && !r.depois && r.tecla.dev === 'kb' && !r.tecla.mao && !r.tecla.botoes && r.volta.dev === 'touch' && r.volta.mao && r.volta.botoes, JSON.stringify({ antes, r }));
  }
  // ================================ t6: o toque ================================
  if (want('t6')) {
    const r = await E(() => { const st = __X.st(); __X.reset(); const cv = G.Realm.canvas();
      const T = (id, x, y, tg) => new Touch({ identifier: id, target: tg || cv, clientX: x, clientY: y });
      const thumb = (dy, n) => { __X.reset(); cv.dispatchEvent(new TouchEvent('touchstart', { changedTouches: [T(1, 200, 450)], touches: [T(1, 200, 450)], cancelable: true, bubbles: true }));
        cv.dispatchEvent(new TouchEvent('touchmove', { changedTouches: [T(1, 200, 450 - dy)], touches: [T(1, 200, 450 - dy)], cancelable: true, bubbles: true }));
        let m = 0; for (let k = 0; k < n; k++) { G.Main.frameFor(33, true); if (k > n - 15) m = Math.max(m, st.speed); } const run = st.gait;
        cv.dispatchEvent(new TouchEvent('touchend', { changedTouches: [T(1, 200, 450 - dy)], touches: [], cancelable: true, bubbles: true })); __X.f(20); return [+m.toFixed(2), run]; };
      const dead = thumb(5, 30), half = thumb(30, 40), full = thumb(56, 40), past = thumb(85, 60);
      __X.reset(); __X.f(10); const shown = G.IncUI.touchButtons ? G.IncUI.touchButtons() : []; const cand = !!G.Modes.lockCandidate(true);
      const tap = a => { const b = document.querySelector(`#inc-hud .ih-tb button[data-k="${a}"]`); if (!b) return false; b.dispatchEvent(new TouchEvent('touchstart', { changedTouches: [T(2, 900, 500, b)], touches: [T(2, 900, 500, b)], cancelable: true, bubbles: true })); b.dispatchEvent(new TouchEvent('touchend', { changedTouches: [T(2, 900, 500, b)], touches: [], cancelable: true, bubbles: true })); return true; };
      tap('agachar'); __X.f(4); const cr = st.crouch; tap('agachar'); __X.f(4); const up = !st.crouch;
      tap('esquivar'); let dg = false; for (let k = 0; k < 8; k++) { G.Main.frameFor(16.7, true); if (st.dodge) dg = true; } __X.f(30);
      const P = G.Avatar.paces(); const tb = document.querySelector('#inc-hud .ih-touch');
      return { dead, half, full, past, walk: +P.walk.toFixed(2), jog: +P.jog.toFixed(2), shown, cand, cr, up, dg, visible: !!tb && !tb.classList.contains('hidden') }; });
    ok('t6 o bastão do toque: parado na zona morta, a meio anda, todo trota, além do anel dispara', r.dead[0] < 0.1 && r.half[0] < r.walk * 1.1 && r.half[0] > 0.3 && r.full[0] > r.jog * 0.85 && r.past[1] === 'disparada', JSON.stringify({ dead: r.dead, half: r.half, full: r.full, past: r.past, walk: r.walk, jog: r.jog }));
    ok('t6 os botões do toque pelo registro, conforme o momento; Agachar agacha e levanta, Esquivar esquiva', r.visible && ['pular', 'interagir', 'correr', 'esquivar', 'agachar', 'menu'].every(a => r.shown.includes(a)) && r.shown.includes('travar') === r.cand && r.cr && r.up && r.dg, JSON.stringify({ shown: r.shown, alvo: r.cand, cr: r.cr, up: r.up, dg: r.dg }));
    await shot('t6-toque');
  }
  // ================================ t7: a câmera junto das paredes ================================
  if (want('t7')) {
    const r = await E(() => { const st = __X.st(); __X.reset(); const S = G.S, W = G.W;
      // (a house with open street along its west side: the body put there, the eye turned round it while the body walks along it)
      const B = [...S.buildings.values()].filter(b => b.built && !b.ruin && b.type === 'house').find(b => { for (let y = b.y; y < b.y + b.h; y++) if (!W.walkableXY(b.x - 0.5, y + 0.5) || !W.walkableXY(b.x - 1.5, y + 0.5)) return false; return G.W.reaches(__X.body(), b.x - 0.5, b.y + 0.5); });
      if (!B) return null;
      G.Avatar.place(B.x - 0.45, B.y + 0.3); __X.f(10); let camIn = 0, out = 0, inJ = 0, last = null, fr = 0;
      __X.key('s', true); // (walking along the wall, south)
      G.Cam3D.yaw = Math.PI / 2; // (the eye north of the body, looking south along the wall: then turned round to the wall's side)
      for (let k = 0; k < 150; k++) { G.Cam3D.yaw += 0.045; G.Main.frameFor(16.7, true); fr++; const c = G.Realm.camera().position; if (G.Cam3D.solid(c.x, c.y, c.z)) camIn++;
        const d = G.Cam3D.last && G.Cam3D.last.cur; if (last !== null) { const dd = d - last; if (dd > out) out = dd; if (-dd > inJ) inJ = -dd; } last = d; }
      __X.key('s', false); __X.f(10);
      // (a target held: the mark over it on the screen)
      const v = __X.body(); const o = [...S.villagers.values()].find(q => q !== v && q.age > 16 && !q.inside && !q.aboard && !q.held && G.Possess.can(q).ok); o.x = v.x + 1.2; o.y = v.y + 0.2; o.path = null; o.downT = S.clock + 60; __X.f(4);
      G.Cam3D.lockOn(o); __X.f(10); const mark = G.IncUI.lockAt; G.Cam3D.unlock(); o.downT = 0; __X.f(4);
      return { house: B.id, frames: fr, camIn, outMax: +out.toFixed(3), inMax: +inJ.toFixed(3), mark: !!mark }; });
    if (!r) ok('t7 a câmera junto das paredes', true, 'nenhuma casa com rua livre ao lado (nada a provar)');
    else ok('t7 a câmera junto da parede de uma casa: nunca dentro de nada, sai de novo devagar; a mira travada marcada na tela', !r.camIn && r.outMax < 0.06 && r.mark, JSON.stringify(r));
    await shot('t7-parede');
    // (and indoors — the interiors 2.0, P4: the body put in the biggest room of a house and walked round it, the eye turned all
    // round: the eye never ends a frame wrong (QA.eye: the fourth wall's floor, the drawn without the cut, the line to the body), and
    // the eye's cut reaches the drawing — its boxes first in the town's list, the one the solid material gives way in (D-730))
    const ri = await E(() => { __X.reset(); const S = G.S, In = G.Interiors, Sp = G.Space, L = Sp.TILE;
      const B = [...S.buildings.values()].filter(b => b.built && !b.ruin && (b.type === 'house' || b.type === 'taverna') && In.has(b)).sort((a, b) => b.w - a.w || a.id - b.id).find(b => { const p = Sp.planNow(b); return p && p.ok && p.rooms.some(m => !m.open && (m.r[2] - m.r[0]) > 2.4 && (m.r[3] - m.r[1]) > 2.4); });
      if (!B) return null; const p = Sp.planNow(B); const lv = p.entryLv || 0; const m = p.rooms.filter(q => q.lv === lv && !q.open).sort((a, c) => (c.r[2] - c.r[0]) * (c.r[3] - c.r[1]) - (a.r[2] - a.r[0]) * (a.r[3] - a.r[1]))[0];
      const pts = []; for (let x = m.r[0] + 0.4; x < m.r[2] - 0.4; x += 0.2) for (let z = m.r[1] + 0.4; z < m.r[3] - 0.4; z += 0.2) if (In.walk(B, lv, x, z, 0.36)) pts.push([x, z]); if (pts.length < 2) return null;
      const v = __X.body(); G.Vg.endTask(v); v.inside = B.id; v.x = B.x + pts[0][0] / L; v.y = B.y + pts[0][1] / L; G.Avatar.detach(); G.Avatar.attach(v, 0); __X.f(30);
      let bad = 0, first = '', n = 0, cutsOk = 0, cutsN = 0;
      // (W held, the eye turned all the while: the body goes round the room, along its walls and furniture, the eye behind it)
      __X.key('w', true);
      for (let k = 0; k < 240; k++) { G.Cam3D.yaw += 0.035; G.Main.frameFor(16.7, true); n++;
        const q = QA.eye(); if (q.length) { bad++; if (!first) first = q[0]; }
        const cb = G.Cam3D.cutBoxes(); if (cb.length) { cutsN++; const U = G.Build3D.cutU; if (U.n.value >= cb.length && cb.every((c, i) => Math.abs(U.a.value[i].x - c[0]) < 1e-3 && Math.abs(U.b.value[i].z - c[5]) < 1e-3)) cutsOk++; } }
      __X.key('w', false); __X.f(10); const open = !!G.Cam3D.open(); const cur = +G.Cam3D.last.cur.toFixed(2);
      return { house: B.type + '#' + B.id, frames: n, bad, first, cutsN, cutsOk, open, cur }; });
    if (!ri) ok('t7 dentro de casa', true, 'nenhum prédio com um cômodo de 2,4 m (nada a provar)');
    else ok('t7 dentro de casa: andando e girando o olho, o olho nunca errado, e o corte do olho chega ao desenho', !ri.bad && ri.cutsN > 50 && ri.cutsOk === ri.cutsN && ri.open, JSON.stringify(ri));
    await shot('t7-dentro'); await E(() => __X.reset()); // (back out to the corridor: the proofs after it are of out of doors)
  }
  // ================================ t8: o corpo desenhado ================================
  if (want('t8')) {
    const r = await E(() => { const st = __X.st(); __X.reset(); let worstYaw = 0, worstY = 0, prev = null, n = 0;
      // (at 144 frames a second, walking about with the eye turned now and then: the body the 3D draws, frame to frame)
      __X.key('w', true);
      for (let k = 0; k < 432; k++) { if (k % 70 === 0) G.Cam3D.yaw += 2.4; if (k === 200) __X.key('Shift', true); if (k === 300) __X.key('Shift', false); G.Main.frameFor(1000 / 144, true);
        const a = G.People3D.avatar; if (!a) continue; n++; if (prev && Math.hypot(a.X - prev.X, a.Z - prev.Z) < 0.5) { let dy = a.yaw - prev.yaw; while (dy > Math.PI) dy -= Math.PI * 2; while (dy < -Math.PI) dy += Math.PI * 2; worstYaw = Math.max(worstYaw, Math.abs(dy) * 144); worstY = Math.max(worstY, Math.abs(a.Y - prev.Y)); }
        prev = { X: a.X, Z: a.Z, Y: a.Y, yaw: a.yaw }; }
      __X.key('w', false); __X.f(20); return { frames: n, worstYaw: +worstYaw.toFixed(2), worstY: +worstY.toFixed(3) }; });
    ok('t8 o corpo que o 3D desenha gira e sobe sem saltos, a 144 quadros', r.frames > 400 && r.worstYaw < 19 && r.worstY < 0.06, JSON.stringify(r));
    await shot('t8-andando');
  }
  // ================================ t10: o toque num celular (L-1246) ================================
  // (the owner's phone: the fingers' buttons fell over the hotbar and the body, and two news took half the screen — upright, lying
  // and small, the buttons stand above the foot of the screen, clear of the body's middle, inside the screen, none on another; only
  // the newest news shows)
  if (want('t10')) {
    const out = {}; await E(() => { G.Input3D.touch = true; G.Input3D.device = 'touch'; G.IncUI.touchOn(); }); // (the part before may have ended with a key: this one is of the fingers)
    for (const [nm, w, h] of [['em-pe', 390, 844], ['deitado', 844, 390], ['pequeno', 360, 740], ['tablete', 820, 1180]]) {
      await page.setViewportSize({ width: w, height: h }); await page.waitForTimeout(300);
      out[nm] = await E(() => {
        for (let k = 0; k < 12; k++) G.Main.frameFor(33, true);
        const R = el => { const r = el.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
        const hit = (a, b) => a[0] < b[2] - 1 && b[0] < a[2] - 1 && a[1] < b[3] - 1 && b[1] < a[3] - 1;
        // (two of the thumb's buttons are two circles: they touch when their centres are nearer than the two radii, not when the squares round them do)
        const bola = (a, b) => Math.hypot((a[0] + a[2] - b[0] - b[2]) / 2, (a[1] + a[3] - b[1] - b[3]) / 2) < (a[2] - a[0] + b[2] - b[0]) / 2 - 1;
        const W = innerWidth, H = innerHeight;
        const btns = [...document.querySelectorAll('#inc-hud .ih-tb button')].filter(b => !b.classList.contains('hidden') && !b.classList.contains('canto') && b.offsetParent !== null).map(b => [b.dataset.k, R(b)]);
        const feet = ['.ih-hotbar', '.ih-corner'].map(s => document.querySelector('#inc-hud ' + s)).filter(e => e && e.getBoundingClientRect().height > 0).map(R);
        const mid = [W * 0.4, H * 0.3, W * 0.6, H]; // (where the body stands, the camera behind it)
        const bad = [];
        for (const [k, r] of btns) {
          if (feet.some(f => hit(r, f))) bad.push(k + ' sobre a barra'); if (hit(r, mid)) bad.push(k + ' sobre o corpo');
          if (r[0] < 0 || r[1] < 0 || r[2] > W + 0.5 || r[3] > H + 0.5) bad.push(k + ' fora da tela');
          for (const [k2, r2] of btns) if (k2 < k && bola(r, r2)) bad.push(k + ' sobre ' + k2);
        }
        // (the sign on each button, and the whole word within the circle: the corners of the written line against its edge)
        const semSinal = [], fora = [];
        for (const b of document.querySelectorAll('#inc-hud .ih-tb button')) { if (b.classList.contains('hidden') || b.offsetParent === null) continue; const k = b.dataset.k;
          if (!b.querySelector('svg') || !b.querySelector('svg').children.length || !b.getAttribute('aria-label')) semSinal.push(k); const sp = b.querySelector('span'); if (!sp || !sp.textContent) continue;
          const g = document.createRange(); g.selectNodeContents(sp); const q = b.getBoundingClientRect(), cx = (q.left + q.right) / 2, cy = (q.top + q.bottom) / 2, rr = q.width / 2;
          for (const c of g.getClientRects()) { const d = Math.max(Math.hypot(c.left - cx, c.bottom - cy - 2), Math.hypot(c.right - cx, c.bottom - cy - 2)); if (d > rr) fora.push(`${k} ${(d - rr).toFixed(1)} px`); } }
        if (semSinal.length) bad.push('sem sinal: ' + semSinal.join(' ')); if (fora.length) bad.push('a palavra fora do círculo: ' + fora.join(' '));
        // (the notices of below and the first hint, clear of every button: put in by the proof's hand)
        G.IncUI.show(true); G.IncUI.toast('Você desperta no corpo de alguém desta cidade.'); G.IncUI.toast('Você leva um machado de ferro na mão.'); for (let k = 0; k < 7; k++) G.Main.frameFor(33, true);
        for (const e of document.querySelectorAll('#inc-hud .ih-hint, #inc-hud .ih-toasts > *')) e.style.animation = 'none'; // (they come in by the screen's own clock: on a slow machine not yet seen)
        const avisos = ['.ih-hint', '.ih-toasts > *'].flatMap(s => [...document.querySelectorAll('#inc-hud ' + s)]).filter(e => e.getBoundingClientRect().height > 0 && getComputedStyle(e).opacity > 0.05); const vistos = avisos.length;
        for (const e of avisos) for (const [k, r] of btns) if (hit(R(e), r)) bad.push(k + ' debaixo de um aviso');
        // (the screen as full as it can be, by the proof's hand: every button of the thumb at once, what the body faces with its three verbs at the foot, a goal followed, someone who calls,
        // three words of the moment — and with the first hint, and without it —: nothing lies on anything, nothing out of the screen. The hint, the goal or the call may step back: never the verbs)
        // (the three are copies put in front of the game's own, which wait hidden, made of the same pieces: a frame of the game that runs while the picture is taken writes on them as on its own)
        const cheia = (tag, comNome) => { const hud = document.querySelector('#inc-hud'), q = s => hud.querySelector(s); const fim = [];
          for (const [s, h] of [['.ih-prompt', '<div class="ih-main"><kbd>E</kbd><span>Abrir a porta</span></div><i class="ih-alt"><kbd>F</kbd><b>Trancar a porta</b></i><i class="ih-hold hidden"><kbd>E</kbd><u class="ih-ring"></u><em>segurar</em><b></b></i><i class="ih-cyc"><kbd>Toque</kbd><b>1 de 3 · trocar de alvo</b></i><i class="ih-more hidden"><kbd>Y</kbd><b></b></i>'],
            ['.ih-lead', '<i></i><span>Leve a madeira à obra do templo · 48 m</span>'], ['.ih-calls', '<div class="ih-call"><b>Ptahhotep</b> chama você</div>']]) { const e = q(s), c = document.createElement('div'), d0 = e.style.display; c.className = s.slice(1); c.style.animation = 'none'; c.innerHTML = h; e.parentNode.insertBefore(c, e); e.style.display = 'none'; fim.push(() => { c.remove(); e.style.display = d0; }); }
          for (const t of ['O sino da cidade tocou.', 'Você guardou quatro tábuas de madeira na obra do templo.', 'Ptahhotep agradece.']) G.IncUI.toast(t); hud.querySelectorAll('.ih-toasts > *').forEach(e => { e.style.animation = 'none'; e.style.opacity = ''; }); const nome = document.querySelector('#inc-banner'); if (comNome) { G.IncUI.banner('Sitamun', 60, '33\u00a0anos\u00a0· construtora', 'Cidade Velha, Mênfis'); nome.style.animation = 'none'; fim.push(() => { G.IncUI.banner('', 0.01); nome.style.animation = ''; }); } for (let k = 0; k < 4; k++) G.IncUI.touchLay();
          const V = []; const see = (n, e) => { if (!e || e.classList.contains('hidden')) return; const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity < 0.05) return; const r = e.getBoundingClientRect(); if (r.width > 1 && r.height > 1) V.push([n, [r.left, r.top, r.right, r.bottom]]); };
          for (const s of ['.ih-who', '.ih-clock', '.ih-compass', '.ih-news', '.ih-calls', '.ih-lead', '.ih-prompt', '.ih-hint', '.ih-corner']) see(s.slice(4), q(s)); if (!q('.ih-hotbar').classList.contains('later')) see('mochila', q('.ih-hotbar')); see('o nome', nome);
          hud.querySelectorAll('.ih-toasts > *').forEach((e, k) => see('fala ' + k, e)); const dedos = new Set(); hud.querySelectorAll('.ih-tb button').forEach(b => { if (b.offsetParent) { dedos.add(b.dataset.k); see(b.dataset.k, b); } });
          for (let i = 0; i < V.length; i++) { const [a, r] = V[i]; if (r[0] < -1 || r[1] < -1 || r[2] > W + 1 || r[3] > H + 1) bad.push(`${tag}: ${a} fora da tela`); for (let j = i + 1; j < V.length; j++) if ((dedos.has(a) && dedos.has(V[j][0]) ? bola : hit)(r, V[j][1])) bad.push(`${tag}: ${a} sobre ${V[j][0]}`); }
          if (!V.some(([n]) => n === 'prompt')) bad.push(tag + ': os verbos sumiram'); if (!!comNome !== V.some(([n]) => n === 'o nome')) bad.push(tag + ': o nome ' + (comNome ? 'não se vê' : 'ficou')); if (!comNome !== V.some(([n]) => /^fala/.test(n))) bad.push(tag + ': as palavras do momento ' + (comNome ? 'por baixo do nome' : 'não se veem')); (window.__cheia = window.__cheia || []).push(...fim); return V.map(([n]) => n).join(' '); };
        // (the name the game itself says on entering has its own time: here it goes at once; and a word just said is looked at whole, not in the instant it comes in)
        G.IncUI.banner('', 0.01); G.Main.frameFor(33, true);
        const f0 = G.IncUI.fightNear, w0 = G.Input3D.BUTTONS.map(d => d.when); G.IncUI.fightNear = () => true; for (const d of G.Input3D.BUTTONS) if (d.slot !== 'canto') d.when = () => true;
        const solta = () => { for (const f of (window.__cheia || []).splice(0)) f(); G.Main.frameFor(33, true); }; const cheias = [cheia('com a dica')]; solta(); cheias.push(cheia('com a dica e o nome', 1)); solta(); document.querySelector('#inc-hud .ih-hint').classList.add('hidden'); document.querySelector('#inc-hud .ih-hotbar').classList.remove('later'); cheias.push(cheia('cheia')); solta(); cheias.push(cheia('cheia, com o nome', 1)); solta();
        // (the name first, the words after: said together, the words' time only begins to run when the name has gone)
        if (H < 760 && W < 400) { G.IncUI.banner('Sitamun', 0.9); G.IncUI.toast('As palavras esperam o nome.', 0.8); const e = [...document.querySelectorAll('#inc-hud .ih-toasts > *')].pop(), ve = () => e.isConnected && getComputedStyle(e).visibility !== 'hidden'; for (let k = 0; k < 24; k++) G.Main.frameFor(33, true); if (!e.isConnected || ve()) bad.push('as palavras não esperaram o nome'); for (let k = 0; k < 9; k++) G.Main.frameFor(33, true); if (!ve()) bad.push('as palavras não voltaram depois do nome'); for (let k = 0; k < 30; k++) G.Main.frameFor(33, true); if (e.isConnected) bad.push('as palavras ficaram'); }
        window.__t10 = { f0, w0, de: comNome => { for (const f of window.__cheia.splice(0)) f(); const n = bad.length; cheia('foto', comNome); bad.length = n; } }; // (the picture is taken with the screen full — filled again after the game's own frames, which write on what they find —, and then all is put back)
        // (two news put in by the proof's hand, only the DOM: the newest shows)
        const box = document.querySelector('#inc-hud .ih-news'); const was = box.innerHTML; box.innerHTML = '<div>a primeira notícia</div><div>a segunda notícia</div>';
        const news = [...box.children].filter(d => getComputedStyle(d).display !== 'none').length; box.innerHTML = was;
        return { n: btns.length, feet: feet.length, news, vistos, cheias, bad };
      });
      await shot('t10-' + nm, () => window.__t10.de()); if (nm === 'deitado' || nm === 'pequeno') await shot('t10-nome-' + nm, () => window.__t10.de(1)); await E(() => { for (const f of (window.__cheia || []).splice(0)) f(); G.IncUI.fightNear = window.__t10.f0; G.Input3D.BUTTONS.forEach((d, k) => { if (d.slot !== 'canto') d.when = window.__t10.w0[k]; }); G.IncUI.touchLay(); });
    }
    await page.setViewportSize({ width: 1000, height: 640 }); await page.waitForTimeout(300); await E(() => { for (let k = 0; k < 4; k++) G.Main.frameFor(33, true); });
    const bad = Object.entries(out).flatMap(([k, r]) => r.bad.map(b => k + ': ' + b));
    ok('t10 no celular (em pé, deitado, pequeno) e no tablete: os botões dos dedos acima da barra e dos cantos, longe do corpo, dentro da tela, nenhum sobre outro, cada um com o seu sinal e a palavra dentro do círculo, os avisos fora deles; a tela cheia de propósito, e nada sobre nada; no telefone só a notícia mais nova, no tablete as duas', !bad.length && Object.entries(out).every(([k, r]) => r.n >= 5 && r.feet >= 1 && r.news === (k === 'tablete' ? 2 : 1) && r.vistos >= 2), JSON.stringify(out));
  }
  // ================================ t9: os erros ================================
  { const q = await E(() => ({ qa: __X.qa(), err: JSON.stringify(G.modErr) }));
    ok('t9 sem erro de página, aviso no console nem erro de módulo; o verificador limpo', !errs.length && q.err === '{}' && !q.qa.length, `${errs.slice(0, 3).join(' | ') || 'sem erros'} · módulos ${q.err} · ${q.qa.slice(0, 2).join(' · ') || 'verificador limpo'}`); }
  await browser.close();
  console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'PASSOU (movimento-tela)');
  process.exit(fails.length ? 1 : 0);
})();
