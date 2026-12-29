# O mapa do jogo — como se atualiza

A página é o jogo inteiro visto como um formigueiro cortado ao meio. **Os fatos estão num arquivo só, `dados.js`**, e a página lê e conta: nunca se mexe no código dela por causa de um avanço. O cabeçalho do `dados.js` explica os estados, os tipos de imagem e o que cada lista aceita.

A página do dono, privada: https://claude.ai/artifact/9AjcLiR67VHTeYTQgd6VbQ (slug `42250fe7-b506-4895-a647-006007a2a5e3`), criada em 29/12/2026.

## A cada marco, por esta ordem

1. **As partes** (`atos` → `etapas` → `partes`): mude o `e` do que andou. O estado da etapa, a luz da câmara, as contas e o «estamos aqui» saem daí.
2. **As mãos** (`maos`): uma linha por mão que trabalha **agora**, com a `etapa` dela (ou `'entrada'`), uma frase do que faz e o que a formiga leva. Quem acabou sai da lista.
3. **A próxima versão** (`proxima`). Quando a versão vai ao ar: `no_ar` recebe o número, o nome, a hora e o endereço; as partes dela passam de `sai` a `pronto`; `proxima` recomeça com a seguinte.
4. **A história** (`historia`): uma linha nova em cima, com a hora em UTC.
5. **As frases do topo**: `onde` (uma ou duas frases, 150 letras no máximo), e `so_voce` se o que só o dono pode fazer mudou.
6. **As imagens**: etapa que ficou pronta troca a pintura por uma fotografia do jogo. Ponha `fotos/<id>.webp` (960 × 540, até 130 KB), mude o `t` para `'foto'` e a descrição `a`, e rode `python3 miniaturas.py` (precisa do Pillow), que refaz as pequenas do mapa.
7. **A hora**: `atualizado`, em UTC. Por último.

## O que rodar

```
node confere.js [PASTA_DOS_PLANOS]     os fatos contra o roteiro e o livro dos ofícios, as imagens, as palavras, o peso (sai com 1 se algo falhar)
node conta.js [PASTA_DO_JOGO]          os números de «O tamanho do que já existe», contados no jogo (uns 20 segundos)
```

Sem dizer pasta nenhuma, valem as daqui (`planos/roadmap/` dentro do jogo). Falhou, conserta-se o fato; só se muda o `confere.js` quando o roteiro mudou de forma.

## O que olhar antes de publicar

No celular (390 × 844) e no PC (1440 × 900): a primeira tela inteira, com a frase do topo sem encostar na bandeira; o anel em cima da etapa certa; a etapa que mudou, aberta; «Nas mãos agora» e «A próxima versão».

Publica-se: `index.html`, `pagina.css`, os sete `.js` da página (`dados`, `terra`, `formigas`, `mapa`, `formigueiro`, `parede`, `pagina`), `arte/`, `fontes/`, `fotos/` (com `fotos/p/`). Ficam em casa: `confere.js`, `conta.js`, `miniaturas.py` e este papel. Nova publicação é sempre na **mesma** página: o dono guarda um endereço só.
