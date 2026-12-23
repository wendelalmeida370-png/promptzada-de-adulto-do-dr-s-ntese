# A gente e os bichos sublimes — o plano (o patch G)

*Aberto em 23/12/2026, no dia em que o dono pediu.*

**A máxima:** a pessoa olha e pensa «caramba, isso aqui é muito bem feito» — no rosto de perto, na roupa, na mão, no jeito de andar, no pelo
do bicho — e não há duas pessoas iguais no mundo.

## 1. O pedido do dono (23/12/2026, palavra por palavra)

> «Tem uma outra coisa também, Claude, que eu tinha pedido para você quando ainda era o Opus 5.5. E agora também eu acho que você tem
> potencial para fazer muito melhor. Agora que você é o Opus 5.6. Foi em relação à melhora substancial dos personagens, né? Graficamente
> falando, dos NPCs. Tem alguns PDFs sobre isso. Acessa aí, paralelamente, no trabalho que você está fazendo, não é para parar nada que
> você está fazendo. Paralelamente, acessa esse PDF aí e vê se você acha. Só para você me lembrar, né? Porque faz muito tempo, eu não
> lembro exatamente as ideias que eu dei. Mas eu lembro que a gente tinha falado de genética, né? De um NPC filho parecer um pouco com o
> pai e com a mãe, de terem traços, características. Que a minha ideia era fazer o jogo com os NPCs mais variados do mundo. A minha ideia
> era fazer NPCs ultra bem feitos, né? Que atualmente os NPCs são horrorosos, são horríveis, eles merecem de um rework, eles precisam de
> um rework. Dá uma olhada, vê se esses PDFs estão aí.»

> «Isso, era isso mesmo. Só que, cara, lembrando, não é para fazer agora, só se você avaliar que é necessário fazer agora. Se não, não é
> obrigatório botar, não é isso que eu tô falando. Você bota na fila, de uma maneira lógica, né, que faça sentido, que tenha lógica, que
> faça sentido, que tenha lógica, que faça sentido, que tenha lógica para você, tá? Então, não tô obrigando você a fazer agora. É igual a
> questão da natureza, deixei você ter a autonomia de escolher, né? Em que momento você vai abordar essa questão dos NPCs? Qual seria o
> momento mais inteligente? E você tá vendo como é patético os NPCs atualmente? Viu como é que era o plano do Opus 5.5? Horroroso? Muito
> feio, cara, muito feio. Os NPCs estão feios, estão esquisitos. A movimentação tá esquisita, o andar deles tá esquisito, eles são
> esquisitos, são feios. Eu quero um rework completo dos NPCs, tá? Completo. Quero que eles fiquem, incríveis, sabe? Como você fez a água,
> como você tá fazendo os palácios, tudo com muita qualidade, muito cuidado. Nível AAA, entendeu? AAA. Atualmente está muito feio os NPCs,
> tá? O Opus 5.5 não tinha essa capacidade que você tem. Eu quero detalhes, tá? Eu quero os NPCs todos diferentes, se possível, né? Não
> sei se é possível, se é tecnicamente possível. Quero os NPCs incríveis, mano. Com detalhezinhos, porra, graficamente incríveis,
> animações incríveis. Quero coisa de primeiro nível, tá? Com os NPCs e com os animais também. Os animais atualmente são bem porcos. Eles
> também precisam do rework desse nível de detalhamento, né? Com a quantidade né, de triângulos, de shaders, né? Eu não sei, a parte
> gráfica, uma quantidade bem detalhada, bem bonita. Quero coisa de alto nível, entendeu? Que a pessoa olha e pensa, caramba, mano, isso
> aqui é porra, muito bem feito. Tanto as animações quanto a parte gráfica precisam de um rework completo, tá? Dos NPCs e dos animais.
> Precisa de, mano, de muita melhora. E eu sei que você tem essa qualidade, ó, por 5.6. Quero que você faça, né, refine absurdamente,
> melhore muito o detalhamento.»

> «E tudo isso é, obviamente, quando você julgar que mereça ser abordado, tá? Não precisa abordar isso agora, isso aí você que decide, né?
> Talvez você ache que não é o momento, né, agora, tá? Você que decide. E outra coisa, sem parar o que você já está fazendo, tá? Você já
> está fazendo um trabalho maravilhoso nas edificações, vai ter a questão da natureza também, então não para o que você está fazendo.»

**O pedido de antes, de que ele se lembrava, é o de 17/11/2026** — a «Revolução dos NPCs», guardado palavra por palavra em
[`arte/sociedade/pedido.md`](../arte/sociedade/pedido.md): os rostos bonitos e expressivos, todas as idades e todos os corpos (o gordo, o
magro, o forte, o alto, o baixo, a grávida, quem perdeu um braço), as etnias e as feições de verdade, os cabelos, as barbas e as roupas;
reconhecer a mesma pessoa anos depois, já envelhecida; o filho que se parece com o pai e com a mãe; centenas de animações. *«Não quero NPCs que
pareçam cópias uns dos outros com pequenas alterações de cor.»*

## 2. O que já existe e o que está feio

**Fica (é a base):**
- **a genética** (`js/genoma.js`): 29 genes, dois alelos cada um, metade do pai e metade da mãe — a pele, o olho, o cabelo, o crânio, a
  mandíbula, o queixo, o nariz, os lábios, a altura, o peso, a idade em que fica grisalho —; pura, sem sorteio do mundo;
- **a feição** (`js/feicao.js`): a forma de cada um como pesos de alvos lisos, a idade, a gravidez, a fome, o ofício no corpo, a criança com as
  proporções da idade;
- **os canais do rosto** (`js/rosto.js`), **o porte e o ócio com causa** (`js/anim-*.js`), os pés no chão, as centenas de clipes;
- **a lei**: a aparência nunca decide nada (regras 194 a 203, 236 a 245 do guard); figuras sempre vestidas; nenhum rosto de pessoa real.

**Refaz (é a arte):** a malha do rosto, das mãos e do corpo, a pele, o olho, a boca, o cabelo e a barba, o pano e a sua dobra, os ombros
inchados, o andar e o peso dos gestos; e **os bichos** — a forma, o pelo, a pena, a escama, o olho, o andar, a corrida, o bote.

## 3. Onde entra (D-1195)

**Logo depois dos palácios, antes da natureza sublime (N)**, ao lado das sete fundações que faltam (que mexem no mundo, não no desenho):
- **o vento vem depois do pano:** a N traz um vento só, que sopra a roupa, o cabelo, a crina e o rabo; feito sobre os corpos novos, é feito
  uma vez;
- **os ofícios vêm depois do corpo:** cada ofício (do 25 em diante) traz as suas animações, e «As Vidas» (23) traz a conversa de perto e o rosto que
  fala — tudo já no corpo novo;
- **os salões pedem:** o palácio novo com a gente de hoje dentro é o contraste que mais dói.

Até lá, só o plano e o protótipo, sem tirar ninguém dos palácios.

**Os números reservados:** regras do guard 850 a 929, decisões D-1410 a D-1489, bugs L-2800 a L-2899, limites de prova T-2640 a T-2719.
