# God of the Ant Farm — como trabalhar neste projeto

O jogo está em `god-of-the-ant-farm/` (HTML + JavaScript puro, sem build: abra `index.html`). As ferramentas de teste estão em `god-of-the-ant-farm/qa/` (a lista delas, com o que cada uma prova, é o `qa/README.md`). O histórico de bugs, reformas e decisões está em `qa/AUDIT.md` (dois livros compridos: procure neles, não os leia de ponta a ponta); o relatório da estabilização, em `qa/RELATORIO.md`.

**Os planos do que vem** (as ideias do dono, os brainstorms, os patches planejados e a ordem deles) ficam em `god-of-the-ant-farm/planos/` — leia o `planos/README.md` antes de planejar ou de começar um patch; ideia nova do dono entra lá.

O dono do projeto fala português e não é programador: responda em português, explique em linguagem simples, dê notícias curtas do andamento. O objetivo dele é que o jogo cresça muito sem acumular bugs — **o protocolo abaixo não é opcional**.

## Antes de tocar num arquivo

O manual do projeto são dois livros, por assunto, compridos demais para se ler inteiros a cada tarefa: `god-of-the-ant-farm/regras/FUNDACOES.md` (**as portas por onde o código passa**, cada uma com o defeito que a fez nascer) e `god-of-the-ant-farm/regras/PROVAS.md` (**o que rodar** quando se mexe em cada coisa). Uma ferramenta acha neles o que vale para o que se vai tocar. **Rode-a antes de escrever a primeira linha e leia tudo o que ela mostrar; rode-a outra vez antes do commit** (sem dizer arquivo nenhum: os que a árvore já mudou):

```
node god-of-the-ant-farm/qa/regras.js js/build3d.js js/luz3d.js      as portas e as provas destes arquivos
node god-of-the-ant-farm/qa/regras.js                                as do que esta árvore mudou, contra o tronco
node god-of-the-ant-farm/qa/regras.js provas                         só o que rodar
node god-of-the-ant-farm/qa/regras.js busca riqueza posto            por palavra (antes de inventar uma porta, procure se já há)
node god-of-the-ant-farm/qa/regras.js ler F42 "a forma"              um parágrafo inteiro; «indice» lista os títulos
node god-of-the-ant-farm/qa/regras.js prova casa-cheia               como se roda uma prova, e o que ela prova
```

(Numa árvore que nasceu antes de 28/12/2026 a ferramenta e os livros ainda não estão: rode os da pasta principal do repositório, ou junte o tronco.) O que está nos livros vale tanto quanto o que está aqui. Fundação nova e prova nova entram neles, com o nome do arquivo entre crases — é por ele que a ferramenta as acha —, e só vem para esta página o que todo mundo precisa saber sempre.

## Protocolo de qualidade (vale para toda mudança, grande ou pequena)

1. **Toda feature nova chega com o seu verificador e o seu cenário.**
   - Uma *invariante* em `qa/qa.js` (`QA.check`): uma regra que precisa ser sempre verdade no mundo enquanto a feature existe (ex.: "ninguém a bordo de navio que não existe", "o mapa de alcance bate com o chão"). Severidade S0 (corrompe) a S4 (detalhe).
   - Um *cenário* (um arquivo em `qa/`, rodado por `ev.js` ou próprio) que provoca a feature de propósito, inclusive nos casos ruins: save/load no meio, a pessoa morre no meio, o deus interfere, o mapa muda.
   - Se a feature tem uma regra que se lê no código (ex.: "só tal função escreve tal campo"), uma regra nova em `qa/guard.js`.
2. **A regressão completa, só quando o dono pedir** (D-666: o dono pediu, em 23/11/2026, que não se rode a regressão nem prova «por garantia» — gastam tempo e tokens): `bash god-of-the-ant-farm/qa/regress.sh` (≈ 7 h). Ela compara o resultado com `qa/linha-de-base.txt`; toda linha `NOVO:` precisa ser explicada (bug novo → corrigir; mudança esperada → atualizar a linha de base e dizer por quê no commit). Erro de página, aviso no console ou erro de módulo (`G.modErr`) é sempre falha. Fases já rodadas na mesma pasta podem ser puladas (`SKIP="mar guerra" bash qa/regress.sh pasta`; as fases: mar, guerra, vida, estado, tela, cidade, poderes, fundacao, encarnado, perf — a «fundacao» é a v37 em Node: as atividades, o porto, o negócio, a economia, a invariância, os interiores e as portas, os muros, o corpo contra as regras do mundo — e o Patch 2: a vida nas casas, os ofícios e os serviços, a forma de cada povo, o espaço do corpo e, depois de todos, a matriz por prédio); a prova de desempenho roda sozinha no fim, porque com a máquina ocupada os tempos não valem nada — se a máquina estiver ocupada (gerando mundos prontos, por exemplo), rode com `SKIP="perf"` e depois, com ela livre, só o desempenho na mesma pasta.
3. **Antes de cada commit:** `node god-of-the-ant-farm/qa/guard.js` (segundos; julgue-o pelo código de saída, nunca por um `| tail`) e uma vida curta com o verificador (`node qa/soak.js 103 continente 128 4 normal 5 1 1`; o navegador sempre pela fila, `bash qa/navegador.sh node …`). **Das provas de cada área (`node qa/regras.js provas`), só as rápidas da parte mexida** (as partes `ONLY=` de segundos ou de poucos minutos); as longas e as marcadas «antes da versão», só quando o dono pedir (D-666). Juntando várias frentes, a vida curta roda uma vez, depois de juntar.
4. **Bug achado = entrada no `qa/AUDIT.md`** (L-xxx bug, T-xxx limite de teste, D-xxx decisão de design), com a causa e a correção. Antes de corrigir, reproduza; depois, mostre que a prova que falhava passa.
5. Corrija a causa, não o sintoma. Nada de esconder um erro com `try/catch`, pular uma prova ou afrouxar uma invariante para ficar verde.

## Nada vem do nada (a regra do dono, D-440)

Tudo o que o mundo faz tem a sua causa material. Uma coisa feita gasta o que a receita dela pede, e esse material veio de uma fonte de verdade do povo — produzido, minerado, colhido, pescado, caçado, comprado, saqueado —, sempre pelo livro (`G.Depot`). **Saber fazer** (a arte, `f.tech`) só permite a receita; **ter o material** é o que a torna possível. O material de uma coisa é o material de que ela foi feita: elmo de ferro só onde há ferro (minério de ferro e a arte do ferro), couraça de couro só onde há couro, bronze só de cobre e estanho, ouro só do ouro achado, aço só do ferro, cerveja só de cereal, prato de peixe só onde se pesca. Nem o kit que o 3D desenha (`G.Inv.kit`) mostra um material que o povo não tem. Sistema novo que faz uma coisa diz de onde vem cada coisa que ele faz e o que ele gasta (o mapa das causas é da parte 20h); um material sem fonte no mundo é um erro, não um detalhe.

## Tudo condiz com o lugar (a regra do dono, D-1226)

**A direção de arte do jogo é a dos seis palácios** (D-1217; `arte/BIBLIA.md` §1, os pontos 8 e 9): essa qualidade — a arte de cada povo entalhada e pintada de verdade, uma ideia por lugar, a luz que conta a hora — vale para tudo o que se faz. **O luxo, não**: a mesma mão, outra bolsa. O casebre de um bairro pobre é de barro, palha, remendo e fuligem; o porto de uma cidade pobre tem estacas tortas e rede remendada; o ouro, o mosaico e o afresco de oficina são do palácio, do templo e, em pouca conta, da casa rica. Antes de pôr uma peça ou um material, quatro perguntas, respondidas pelo mundo: a cidade tem esse material (`G.Origem`, o livro)? de quem é, e quanto pode (`In.wealthRule`)? em que rua (`G.Urban.is`)? em que cidade? A régua inteira e a prova das duas cidades (o mesmo prédio na rua rica e na pobre) estão no `planos/interiores-3.md` §4.4. Pobre não é feio, nem sujo de propósito, nem vazio: é pouco, usado e cuidado — e o descuido tem causa.

## O que vale em todo arquivo

Três famílias inteiras de bugs foram eliminadas reconstruindo a base; código novo usa estas portas (o texto inteiro de cada uma está no `FUNDACOES.md`):

- **Só o passo do mundo muda o mundo.** O desenho, a tela, o som e a câmera só leem: não gravam campo que a simulação lê, não chamam uma porta que cria o que falta (`G.Fac.rel`, `G.Know.of`), não fazem planta nem retrato da cidade na hora de desenhar. O corpo do deus pede pelas mãos (`G.Possess.apply`).
- **Um acaso por sistema** (`js/util.js`). O mundo sorteia com `G.R()`, `G.rr`, `G.ri`, `G.pick`, `G.chance`, `G.shuffle`; o que só se vê ou se ouve, com `G.VR()` e os seus; nunca `Math.random` nem um `sort` que sorteia. A escolha que é **de uma coisa** (a cor de uma casa, o móvel de um prédio) sai do `G.hash` do id dela, nunca de um sorteio. A mesma semente faz o mesmo mundo, com ou sem gente olhando.
- **A mesma causa nos três níveis:** um efeito no mundo tem uma causa no passo do mundo e acontece uma vez só — no salto, no passo ou com o corpo encarnado.
- **Estado de módulo começa de novo a cada mundo** (`G.worldHooks.push`); o relógio que guarda o dia é do mundo (`G.mod('modulo.day')`); identidade nova é `G.S.nextId++`.
- **Os bens e as moedas só mudam de lugar pelo livro** (`G.Depot`), com o motivo e a origem (`G.Origem`); trabalho de vários passos é uma operação do `G.Act`.
- **As pessoas:** tarefa só por `setTask` / `G.Vg.give` (nunca `v.task = …`); campo novo entra no `SHAPE`; entra-se num prédio e toma-se um lugar pelo `G.Vg.goIn` (enquanto o `G.Vg.onWay` diz que anda, o afazer espera), sai-se pelo `endTask`, sempre a pé — sem a caminhada, só com um porquê do `G.Vg.PORQUE` —; quem chama alguém pergunta antes se as mãos estão ocupadas, se é do corpo do deus, se tem fome.
- **O chão:** «alcança?» pergunta-se ao mapa (`W.canWalk`, `W.reaches`), não à busca do instante; quem muda o chão avisa (`W.touchWalk()`).
- **O save:** o que precisa sobreviver entra em `js/save.js` ou num `G.saveHooks`; um save antigo continua abrindo; o load não decide nada — quem decide é o passo do mundo.
- **O que se vê tem causa:** um desenho que mostra atividade, luz, fumaça, roupa ou coisa pergunta ao `G.Atmos`; o que um prédio queima, ao `G.Atmos.queima(b)`; a arquitetura é a do `G.Forma`; a planta, a do `G.Interiors` — nunca uma conta própria do desenho.
- **A aparência e o povo nunca decidem** o que uma pessoa faz ou recebe (regra 194). **O amor é só de gente crescida** (18 anos, `G.Vg.grown`; D-1196, regra 745), e quem não tem 18 fica fora da guerra, da cela, do cativeiro, da bebida e da aposta (D-2140, «A regra dos dezoito»); as figuras vão sempre vestidas.
- **Nada escrito de verdade nas paredes e nas coisas** (nem letras, nem runas, nem sinais que se confundam com os proibidos); arte original, por código nosso — nada baixado sem a sua linha no `arte/LICENCAS.md`.
- **Num sombreador escrito em texto de JavaScript**, todo pedaço termina em linha nova, o comentário fica só no fim da linha, e nada vai depois de um `#endif` / `#else` (regra 236; o c14 do `qa/ceu.js`).
- Cada módulo roda isolado (`G.tryRun`): um que quebra não derruba os outros, mas conta em `G.modErr` — e isso é falha nos testes. Um save danificado é recusado limpo ou carregado sem erro (`qa/corrupt.js`).
- **Um nome, uma função:** duas `function` com o mesmo nome no mesmo arquivo não quebram nada à vista — a última toma o lugar da primeira, em silêncio (regra 30). **Nada depois de um comentário de fim de linha:** o `//` engole o resto da linha em silêncio (L-2224, L-2694; regras 475, 747).
- O estilo: comentários curtos que dizem o porquê, nomes como os vizinhos, uma linha por ideia.
- Nunca se imprime o conteúdo de um pacote gerado (`js/nobre-*`, `js/movelmesh*`, `js/decomesh*`, `js/tex3d*`, `js/bodymesh.js`, `js/faunamesh.js`, `js/int-catalogo.js`, `js/itemicons.js`): são megas de base64; ficam fora das buscas e das diferenças.

## O índice das fundações (`regras.js ler TÍTULO`)

- **O mundo: o acaso, o tempo, o caminho, o save:** Um acaso por sistema · A mesma causa nos três níveis · Aonde se chega a pé · Uma pessoa tem sempre o mesmo molde · O salto vive em dois ritmos · O load não decide nada · O passo do dia · O que sobrevive a um save · Quem descansa cansa menos · A memória dos mortos · Mundos prontos · A mala · A cena empresta a pessoa, não some com a tarefa.
- **Os materiais, os bens e as operações:** Quem move bens e moedas · O trabalho de vários passos · A origem das coisas · As fibras e o pano · A luz que se compra · A expedição procura o metal que falta · O grão é do mundo · O dinheiro de cada povo · O rosto de quem governa na moeda · A moeda viva · O dinheiro do corpo.
- **A cidade, a casa e a obra:** A cidade · A casa mercante é da família · O aluguel é da casa · A casa rica é da família · Quem não cabe e não tem o preço · A sede é a casa de quem governa · A vida em casa · A escala de cada prédio · A forma · A praça de um prédio grande · A pedra da obra grande · A carroça da obra grande · O lote aplainado · A renda de pedra · O campo cívico · O fogo e a obra grande · As últimas pedras · As casas novas pela sobra · A resistência de um prédio · O olhar do planejador · O degrau maior nasce de novo · Onde o povo se junta · A matriz por prédio.
- **A gente: os ofícios, as mãos, a lei, a guerra, o mar:** O ofício é da pessoa · As mãos ocupadas · Quem a cidade manda embora · Os ofícios e os serviços · Quem está preso · A regra dos dezoito · A retirada · O cativo em casa · O povo que acaba leva o que é dele · Quem está a bordo · A tripulação do navio mercante.
- **A sociedade e a gente que se vê:** A sociedade · A sociedade · Os boatos, os verbos do corpo e quem cria um órfão · Quem cria uma criança · Os parentes que não casam · O que se vê de uma pessoa · O chapéu sobre o cabelo · A vida que se vê · Os ossos e as medidas do corpo · A gente na luz · A escada das distâncias e os tetos da gente · O corpo novo entra por uma chave · Uma fila só para o que se faz às fatias · O medidor da placa · A medida da máquina.
- **Os bichos:** O gesto, o cérebro e o meio dos bichos · O cérebro e a luta dos bichos · O mundo nos bichos · O medo das feras · Um bicho sai do mundo por uma porta só · Os bichos do 3D têm a sua casa · O cavalo modelo.
- **O corpo que o jogador vive, e a tela:** O corpo encarnado · O movimento do corpo · O que o personagem sabe · A base do corpo · O combate do corpo · A interação · O trabalho das mãos do corpo · A interação clara · A tela de quem joga com os dedos · A barra do lugar.
- **Os interiores: a planta, os móveis, a luz, o olho:** Os interiores 2.0 · A planta de cada prédio · A casa do povo · As plantas das casas do povo · O banco do norte abre à noite · A parede de cada povo na casa comum · O olho de quem para na porta · O que é do povo numa casa · O pano de cada povo · O telhado inchado tem um plano só · A boca do fumo é uma só · O fogo de uma casa é largo · O fogo deixa marca · A moldura e a quina são do povo · O que a família deixou na casa fica · O sinal do ofício · O que pende de uma parede que dá lugar ao olho · A arte da casa pede-se da rua · A esteira é de junco · Um móvel de tamanho novo quer o seu modelo · O que uma casa sabe de si · Quem dorme ao lado de quem · A bolsa que se vê · O kit da planta · Os prédios grandes aos pedaços · A riqueza de agora · Um lugar, uma pessoa · O lugar tomado e a porta · As portas de um prédio, a ler e a trancar · O degrau da porta e o da arquibancada · O posto de ofício · A tranca é do lado de dentro · Os móveis modelados · As bibliotecas dos modelos de dentro em pacotes · O que um prédio mostra por dentro · A decoração por uso e por ofício · O que uma sede do poder diz de si · Pela peça e pela âncora · O duplo nobre de uma coisa · As coisas de uma sede, uma malha por sala · A luz de uma sede é por cômodo · O que é tecido na página · A luz de cada povo · A luz de dentro · O olho dentro de casa · Quem está dentro, no desenho · As texturas altas dos interiores.
- **A taverna e os seus jogos:** A taverna · A noite da taverna · A taverna no mundo que acontece · O ouvido de uma mesa · A bebedeira · A cadeia da taverna · A noite que dura para quem a vive · O jogo de dados · As Tabuletas · Os jogos da casa · Os jogos se ensinam · A festa das mesas.
- **A vitrine: os palácios e os templos:** A vitrine · O material nobre · As oficinas dos seis povos · As salas nobres · A fachada nobre · De dentro de uma sala, a cidade escondida não é desenhada · O fogo tem corpo · A chama no pavio · O mapa do reino · O mapa de verdade · O salão do trono é da planta · As salas da corte · O palácio vivido de um povo · O passeio pelos palácios · A abertura · A gente nova · A tela tem um canal alfa.
- **O lado de fora, a natureza e o som:** O que se vê tem causa · O quintal · A ponte · A mata · O céu · O relevo e a água · O que se ouve.

## Para quem é o jogo

- **O alvo principal é o PC** (teclado, mouse, placa de vídeo de computador): a qualidade — polígonos, texturas, efeitos, animações — é pensada para ele, e nada se corta pensando no celular.
- **O celular continua funcionando**: os controles de toque ficam, e a tela se adapta (o dono testa pelo celular); se o aparelho tiver potência, roda — mas o celular não põe teto em nada.

## Versões, commits e publicação

- Desenvolva no branch indicado pela sessão; commit e push só depois do protocolo acima.
- O dono acompanha o jogo pelo artefato publicado (claude.ai); atualize a página nos marcos, com as provas rápidas do que mudou (a regressão inteira, só quando ele pedir: D-666). A página leva a pasta `capa/` (as fotografias da abertura).
- **O mapa do jogo** (`planos/roadmap/`) é a página do dono com o projeto inteiro à vista: ele pediu para não se perder (29/12/2026). A cada marco — uma versão no ar, uma etapa ou uma parte que começa ou acaba —, mude `dados.js`, rode `node god-of-the-ant-farm/planos/roadmap/confere.js` e atualize a página (o passo a passo: o `LEIA.md` de lá).
