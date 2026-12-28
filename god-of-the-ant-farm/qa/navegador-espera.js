// navegador-espera: posto pelo navegador.sh diante de toda prova que abre o navegador (node --require) — com a máquina cheia, abrir a página do
// jogo leva mais que os 30 s que o Playwright espera, e a prova morria antes de começar (T-2537). A espera de uma página para abrir passa a
// quatro minutos (ESPERA=ms muda); as outras esperas, que são da própria prova, ficam como ela as escreveu.
const M = require('module'), carrega = M._load, MS = +process.env.ESPERA || 240000;
const paciente = p => { p.setDefaultNavigationTimeout(MS); return p; };
M._load = function (nome) {
  const x = carrega.apply(this, arguments); if (!/playwright/.test(nome) || !x || !x.chromium || x.chromium.paciente) return x;
  const abre = x.chromium.launch.bind(x.chromium); x.chromium.paciente = true;
  x.chromium.launch = async o => { const b = await abre(o), pagina = b.newPage.bind(b), contexto = b.newContext.bind(b); b.newPage = async q => paciente(await pagina(q)); b.newContext = async q => paciente(await contexto(q)); return b; };
  return x;
};
