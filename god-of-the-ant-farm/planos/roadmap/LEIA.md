# O mapa do jogo — como se atualiza

A página é o jogo inteiro visto como um formigueiro cortado ao meio. **Os fatos estão num arquivo só, `dados.js`**, e a página lê e conta: nunca se mexe no código dela por causa de um avanço. O cabeçalho do `dados.js` explica os estados, os tipos de imagem e o que cada lista aceita.

A página do dono, privada: https://claude.ai/artifact/9AjcLiR67VHTeYTQgd6VbQ (slug `42250fe7-b506-4895-a647-006007a2a5e3`), criada em 29/12/2026.

## A cada marco, por esta ordem

1. **O que mudou** (`mudou`): é a primeira coisa que o dono vê quando volta, então é a primeira que se escreve. Uma entrada nova **em cima**, com a hora em UTC, e uma linha por novidade:
   `{ quando: '2026-12-29T12:00:00Z', itens: [ { e: 'pronto', t: 'Ficou pronto o corpo do pai e da filha.', etapa: 'gente', leva: 'barro' } ] }`
   - `e`: `'pronto'` (ficou pronto), `'comecou'` (começou) ou `'novo'` (uma novidade: uma ideia que entrou no mapa, uma versão no ar).
   - `t`: uma frase que ele entenda sem nada em volta, até 120 letras. Só o que aconteceu de verdade, e já provado.
   - `etapa`: o id da etapa (a porta que a linha abre), ou `'entrada'` para a entrada do jogo.
   - `leva` (se quiser): o que a formiga traz na abertura; os mesmos nomes de `maos`.
   - `antes` (só quando uma etapa **inteira** fica pronta): guarde a pintura que ela tinha com outro nome (`fotos/<id>-antes.webp`) e escreva aqui esse nome sem o `.webp`; na abertura, a pintura vira a fotografia diante dele.
   Ficam as últimas dez entradas; a mais antiga sai. O que se escreveu não se muda: quem já leu não leria outra vez.
2. **As partes** (`atos` → `etapas` → `partes`): mude o `e` do que andou. O estado da etapa, a luz da câmara, as contas e o «estamos aqui» saem daí.
3. **As mãos** (`maos`): uma linha por mão que trabalha **agora**, com a `etapa` dela (ou `'entrada'`), uma frase do que faz e o que a formiga leva. Quem acabou sai da lista.
4. **A próxima versão** (`proxima`). Quando a versão vai ao ar: `no_ar` recebe o número, o nome, a hora e o endereço; as partes dela passam de `sai` a `pronto`; `proxima` recomeça com a seguinte.
5. **A história** (`historia`): uma linha nova em cima, com a hora em UTC.
6. **As frases do topo**: `onde` (150 letras no máximo; com menos de 100 cabe em duas linhas no celular, e o mapa inteiro fica na primeira tela), e `so_voce` se o que depende do dono mudou: `toque` e `link` fazem o botão (o jogo, ou `'#etapa-gente'`); sem botão, a frase diz o lugar exato.
7. **As imagens**: etapa que ficou pronta troca a pintura por uma fotografia do jogo. Ponha `fotos/<id>.webp` (960 × 540, até 130 KB), mude o `t` para `'foto'` e a descrição `a`, e rode `python3 miniaturas.py` (precisa do Pillow), que refaz as pequenas do mapa.
8. **A hora**: `atualizado`, em UTC. Por último.

## Como a página sabe o que ele já viu

O navegador do dono guarda, para esta página, a hora da última visita e as entradas de `mudou` que já mostrou (`memoria.js`). Com isso a página mostra, logo abaixo do mapa, só o que veio depois; a câmara de cada etapa que mudou brilha até ser aberta; e a abertura começa por ela, uma vez só por novidade. Quem nunca veio, ou está noutro aparelho, vê «A última atualização» e a abertura de sempre. Se nada mudou, a página diz isso. Uma entrada com hora mais antiga também aparece, se ele ainda não a viu.

## O que rodar

```
node confere.js [PASTA_DOS_PLANOS]     os fatos contra o roteiro e o livro dos ofícios, o que mudou, as imagens, as palavras, o peso (sai com 1 se algo falhar;
                                       uma linha «aviso» não é falha: é para se olhar)
node conta.js [PASTA_DO_JOGO]          os números de «O tamanho do que já existe», contados no jogo (uns 20 segundos); a cada versão no ar.
                                       O que contou fica em contado.json, e é com ele que o confere.js compara
```

Sem dizer pasta nenhuma, valem as daqui (`planos/roadmap/` dentro do jogo). Falhou, conserta-se o fato; só se muda o `confere.js` quando o roteiro mudou de forma (ou quando, de propósito, um ato passa a começar noutra etapa).

**Os ofícios** (`oficios`): `['Mineiro', 1, 'mina']` é o nome, 1 se o livro dele já está escrito, e a etapa em que ele entra, que é a linha do roteiro que o nomeia (ou, se nenhuma o nomeia, a da família dele). Sem etapa: nenhum plano lhe deu lugar, e a página diz «ainda sem lugar marcado».

## O que olhar antes de publicar

No celular (390 × 844) e no PC (1440 × 900): a primeira tela inteira, com a frase do topo sem encostar na bandeira; o anel em cima da etapa certa; a etapa que mudou, aberta; «O que mudou», «Sendo feito agora» e «A próxima versão». A bandeira é a porta do jogo: abre o endereço de `no_ar`, e a primeira linha de `abrir` tem de ser o mesmo.

As palavras: as pessoas são «as pessoas», nunca «a gente» (ele lê «nós»); nada de palavra de oficina; nenhum elogio nosso.

Publica-se: `index.html`, `pagina.css`, os oito `.js` da página (`dados`, `terra`, `formigas`, `mapa`, `memoria`, `formigueiro`, `parede`, `pagina`), `arte/`, `fontes/`, `fotos/` (com `fotos/p/`). Ficam em casa: `confere.js`, `conta.js`, `contado.json`, `miniaturas.py` e este papel. Nova publicação é sempre na **mesma** página: o dono guarda um endereço só.
