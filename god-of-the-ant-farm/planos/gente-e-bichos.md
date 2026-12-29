# A gente e os bichos sublimes — o plano (o patch G)

*Aberto em 23/12/2026, no dia em que o dono pediu. O contrato técnico da equipe é o
[`gente-e-bichos-contrato.md`](gente-e-bichos-contrato.md).*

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

## 4. O que está feio hoje, e exatamente por quê

Antes de escrever este plano, sete estudos desmontaram a gente e os bichos do jogo: mediram o rosto, o ombro, o joelho, a pata, abriram as
fotos e contaram os defeitos. Depois, dois críticos — um só olhando o que cabe na máquina, outro só olhando a beleza — corrigiram os sete.
O que segue já é o que sobrou de pé.

| Parte | Nota | O que se vê, e por que acontece |
|---|---|---|
| **O rosto** | 2 | É feito de umas vinte bolas grudadas. Bola não tem osso: falta a quina da testa, a maçã, a linha do queixo. |
| **Os olhos** | 2 | O olho tem uma vez e meia o tamanho do de verdade e salta para fora; o branco aparece em volta. Todos parecem assustados. |
| **A pele** | 2 | Fosca e alaranjada, com meia cara numa mancha marrom. A luz não segue a forma: bate no nariz de um como se fosse o de outro. |
| **As idades** | 3 | Aos 25, 45 e 70 o rosto é o mesmo, com três riscos. E a criança é um adulto encolhido. |
| **O corpo** | 2 | Ombros um quinto largos demais e cintura de vespa em todo mundo, da menina ao velho. O gordo não é gordo; a grávida, quase nada. |
| **As mãos** | 1,5 | Uma luva quadrada: um osso só para os quatro dedos. Não segura nada; a coisa fica encostada. |
| **O cabelo** | 2 | Doze capacetes. O do velho é um capacete branco. |
| **A roupa** | 2 a 3 | Tinta pintada no corpo da cintura para cima, um sino duro da cintura para baixo, a mesma gola em ferradura para todos. |
| **O andar** | 4 | Todos andam meio agachados: o joelho fica dobrado bem na hora em que devia segurar o peso. É esse o «tá esquisito». |
| **Os gestos** | 3 | Há 189, mas em quase todos o corpo inteiro começa e acaba junto, como quem é puxado por um fio. O tronco é de pau. |
| **A forma dos bichos** | 3 | O cavalo é um barril com rabo de salsicha; a leoa é um leão sem juba; a galinha tem uma folha colada no lugar da asa. |
| **O pelo e a pena** | 2 | A juba do leão é uma flor de massa; o lobo usa um colar de pão; a ovelha não tem nem boca. |
| **O passo dos bichos** | 2 | As patas andam na ordem errada: é a do macaco, não a do cavalo. E eles viram girando no lugar, como um pião. |
| **A genética** | 8 | Já é boa. Metade do pai, metade da mãe, com os genes escondidos que voltam no neto. **Fica.** |
| **O porquê das coisas** | 8 a 9 | Quem tem frio se encolhe, o caçador fareja contra o vento, a roupa vem do tear. A cabeça do jogo é boa. **Fica.** |

![A gente de hoje, no jogo: o olho saltado, a cara numa mancha, o cabelo de capacete.](pdf/gente/hoje-rostos.jpg)

![Os bichos de hoje em barro, sem a cor: o cavalo de barril, o leão com a juba de massa, a ovelha sem boca.](pdf/gente/hoje-bichos.jpg)

**A conclusão em uma linha:** o jogo sabe *quem* cada um é, *por que* veste aquilo e *por que* anda assim; o que ele não sabe é **esculpir,
vestir e pesar**. É uma casa com boa planta e parede torta. Não se joga fora a planta.

**Dois erros não podem esperar o patch**, e entram antes, no jogo de hoje (seção 18, onda 0):
- **a criança com corpo de mulher em miniatura.** Isto não é estilo, é erro. Abaixo dos 13 anos: tronco reto, roupa solta, cabeça e olho da
  idade. Entra assim que houver uma mão livre, e no corpo novo a criança é esculpida como criança desde o primeiro barro;
- **as patas na ordem errada**, o galope esticado no ar como cavalo de carrossel, e o filhote que patina. É barato e tira logo o pior.

**Com honestidade:** o conserto é remendo. As patas ficam certas, mas o corpo do cavalo continua um saco. O salto só vem com o corpo novo.

## 5. A ideia que amarra tudo

Hoje cada parte de uma pessoa vive sozinha: a cara vem de um lugar, a roupa de outro, o andar de um terceiro. Neste patch é uma corrente
só:

> **Os genes dão a forma. A vida marca a forma. O povo veste a forma. A causa move a forma.**

- **Os genes dão a forma.** O nariz, o ombro, a altura, onde o cabelo rareia. Vem do pai e da mãe, e não muda nunca.
- **A vida marca a forma.** Os anos, a fome de verdade, o ofício pesado, a gravidez, a guerra que levou um braço, o sol na nuca de quem
  lavra.
- **O povo veste a forma.** O pano que o tear daquele povo faz, cortado do jeito dele, na cor que ele tem com que tingir, preso no que ele
  sabe forjar.
- **A causa move a forma.** Quem carrega peso se inclina, quem tem frio se fecha, quem está de luto arrasta o pé, quem manda se senta
  devagar.

O bicho é a mesma corrente: a pelagem vem do pai e da mãe, a vida deixa a orelha rasgada, a chuva cola o pelo, o medo abaixa a orelha.

**A lei continua a mesma:** a aparência **nunca** decide nada. Ninguém é mais corajoso por ter queixo largo, nem mais honesto por ser
bonito. O rosto conta quem a pessoa é para quem olha — não para o jogo.

## 6. O estilo decidido: «escultura pintada viva»

A pergunta era: fotografia ou desenho? Nenhum dos dois. **A pessoa tem de parecer que saiu das estátuas e dos murais dos palácios e começou
a respirar.** É o mesmo mundo do salão que você gostou — hoje, pondo a gente dentro dele, parecem dois jogos.

![O nível dos salões, que você já viu: é deste mundo que a gente nova tem de ter saído.](pdf/gente/palacio.jpg)

- **Proporção de gente.** Cabeça, ombro, mão e pé do tamanho certo. O olho pode ser um nada maior que o real, e só.
- **Osso por baixo.** Um bom escultor não faz bolinhas: faz planos. A testa, a maçã do rosto, a clavícula, o joelho, lidos de longe.
- **O detalhe mora em poucos lugares.** Um décimo da figura tem o capricho máximo — o olho, a boca, as mãos, o broche, a barra da roupa. Um
  terço tem riqueza média. O resto **descansa**: testa lisa, pano calmo. Detalhe em toda parte é barulho.
- **Cor de vida.** Do rosado e do oliva ao marrom profundo, com sangue nas pontas: nariz, orelha, dedos, joelho. Nunca laranja.
- **Sempre um pouco torto.** Nenhum rosto igual dos dois lados.
- **Um traço marcante por pessoa.** O nariz *ou* o queixo *ou* a testa. Dois no extremo viram caricatura; nenhum vira manequim.
- **Bonito não é todo mundo igual.** O velho, o gordo, o feio e quem perdeu um braço recebem o **mesmo** tempo de escultura que a rainha.
  Ninguém é piada.

**O perigo de verdade** é o «boneco quase vivo», aquele arrepio de boneca de cera. Ele nasce de quatro coisas, e cada uma tem o seu
remédio: o olho parado (o nosso nunca para, e a pálpebra cobre a borda de cima da cor do olho); a boca que se mexe sozinha (a bochecha e a
pálpebra vão junto); a pele de plástico (só a testa, o nariz e o lábio brilham); e a pele boa num corpo ruim (nada vai ao ar mais
caprichado que o vizinho). E há um teste de recusa: se alguém que não fez a figura disser **«máscara», «susto», «inchado», «plástico»,
«laranja»** ou **«todos irmãos»**, volta para a oficina.

**Os bichos, a mesma lei:** osso certo, olho da espécie — nunca olhar de gente, nunca sorriso —, superfície calma, tufo onde a natureza põe
tufo. O bicho bonito é o que **tem peso**: cada pata segura o corpo quando pisa.

**Os povos** se leem pelo corte da roupa, pelo cabelo arrumado e pelo metal, com um sinal que se vê a 25 metros — **nunca pela cara**.

## 7. O rosto

**O que você vai ver, a um metro.** Um olho do tamanho certo, dentro da pálpebra, molhado, com o ponto de luz da fogueira nele. Uma pele
que tem sangue por baixo: contra o sol, a orelha acende vermelha. O canto da boca que se move antes da palavra. A sobrancelha feita de
fios. A barba de três dias. Um rosto que olha para você, desvia, e volta.

**A três metros** — que é a distância da câmera de sempre — a forma: você reconhece o ferreiro pelo nariz antes de ler o nome dele.

**De longe**, a cabeça continua uma cabeça: tem testa, queixo e cabelo, não uma bola com chapéu.

**O que muda por baixo do pano.** A cabeça de hoje é uma só, deformada por fora. A nova é uma **cabeça-mestra** esculpida como as estátuas
dos palácios, e dela saem onze idades, do recém-nascido aos oitenta anos, cada uma esculpida de verdade. A velhice é primeiro **forma** — o
osso que aparece, a pele que cede, o pescoço — e só depois ruga.

**De cair o queixo — a conversa ao fogo.** Duas pessoas, um metro, uma fogueira entre elas. A mais velha fala com a mão no ar. A outra ouve
e quase sorri: o canto da boca sobe um nada, e a pálpebra de baixo sobe junto, porque sorriso de verdade é no olho. O fogo treme no olho
dela. A orelha dele está acesa por trás. Se esta cena passar, é gente.

**Também entram:** a lágrima que desce, o nariz que fica vermelho de quem chorou, o soluço nos ombros; o suor na testa do ferreiro; o rubor
de quem levou uma cantada; e uma luz suave de volta — do chão, da parede, do céu — para o rosto nunca mais virar meia mancha preta.

## 8. Ninguém igual a ninguém: como isso se faz, e quanto é verdade

Você pediu os NPCs mais variados do mundo e perguntou se é possível. **É.** E aqui vai a conta honesta, porque é fácil mentir com ela.

**Como uma criança é feita.** Cada pessoa tem **49 genes** (hoje são 29; entram vinte: a dobra do olho, a ponta do nariz, a covinha, a
linha da testa, a largura da bacia, onde se engorda…). De cada gene ela carrega **dois** bilhetes: um veio da mãe, outro do pai. Quando
nasce um filho, a mãe dá um dos seus dois, o pai dá um dos seus dois, e pronto: está feita uma pessoa que nunca existiu.

- Por isso o filho **se parece um pouco** com os dois e não é cópia de nenhum.
- Por isso dois irmãos são diferentes: cada um recebeu outros bilhetes.
- E por isso **o nariz do avô volta no neto**: a mãe carregava o bilhete dele guardado, sem mostrar tanto.

Uma regra nova de desenho ajuda o olho: cada pessoa mostra com mais força **o seu traço mais marcado**. Ninguém reconhece uma família pela
média; reconhece por *um* nariz. E a parecença passa também para o corpo, para o cabelo e para o jeito de andar, porque a três metros é
isso que se vê.

**O número do papel e o número do olho.** No papel, os 49 genes dão mais combinações do que há grãos de areia na Terra. Só que isso não
vale nada se o olho não vê: hoje o jogo tem 44 formas de rosto que, medidas, viram **três** diferenças de verdade. Um estudo prometia 36; o
crítico cortou. O número honesto:

- **de 12 a 18 diferenças que o olho separa** num rosto, contra três hoje. Mesmo contando só «pouco, médio, muito» em cada uma, 12
  diferenças já dão mais de **quinhentos mil** rostos; 18, quase quatrocentos milhões. O maior mundo do jogo tem muito menos gente que
  isso;
- por cima, o corpo (onze medidas), a idade, uns **30 penteados** na primeira leva, a barba, a roupa, o gasto dela, quinze acessórios
  simples, e uns **15 a 20 jeitos de andar** que se notam;
- **o que não se promete:** que dois primos nunca vão se parecer. Vão. Gente de verdade se parece.

**Como se prova.** Quarenta rostos em barro cinza, sem cabelo, na mesma luz. Quem não os fez aponta os repetidos: **menos de três pares** e
está aprovado. Depois, quatro casais e os filhos misturados: metade ou mais dos olhos acerta de quem é cada um (no chute, acertariam um em
quatro).

**A mesma pessoa, a vida inteira.** Você pediu para reencontrar alguém anos depois e reconhecer. Isso também vira prova: a mesma pessoa aos
5, 15, 30, 45, 60 e 75 anos, embaralhada com outras, e alguém de fora tem de juntar as fotos dela. **E o seu mundo de hoje abre com o mesmo
povo**: os genes antigos continuam a dizer o que diziam. Quem tinha nariz largo continua com nariz largo — só que agora é um nariz.

**De cair o queixo — a fonte.** Fim de tarde. Um casal e três filhos enchendo o cântaro. Você não sabe quem são. Mas a do meio tem o queixo
do pai, o menor tem a testa da mãe, e o mais velho anda como o pai anda, com o pé para fora. Ninguém precisou escrever «família» na tela.

## 9. O corpo e as mãos

**O que você vai ver, a dez metros** — e isto vale também no celular: gente de formatos diferentes. O ombro estreita para o tamanho de
gente. O pescoço nasce das costas, em vez de espetado. O **gordo** é gordo: tem dobra no pulso, papada, anda como quem carrega. O **magro**
é magro. A **grávida** aparece aos quatro meses, aos sete e aos nove, e põe a mão nas costas. O **forte** é forte onde o trabalho o fez. A
**velha** curva.

**A mão** é a grande novidade de perto. Hoje a caneca flutua numa luva. A nova tem os cinco dedos, com as três dobras de cada um, a palma
que se fecha em concha, e **dezesseis jeitos de pegar**: o cabo do martelo, a alça da caneca, o pão, a corda, a criança. O dedo encosta na
coisa — a prova mede: menos de meio centímetro.

**De cair o queixo — a caneca.** Você senta à mesa. O homem em frente estende a mão; os dedos abrem antes de chegar, fecham em volta do
barro, um depois do outro. Ele bebe, e o polegar limpa a boca. Nada disso importa para o jogo. É só gente.

## 10. As idades, os corpos de verdade e as marcas da vida

- **O bebê** passa a existir: no colo, com a mão da mãe segurando a cabeça; mamando, coberto pelo pano; engatinhando; os primeiros passos,
  que são uma queda que ainda não aconteceu.
- **A criança** tem corpo de criança, e a de três anos não é a de nove. E é criança em tudo: sempre vestida, com roupa de criança, e namoro no
  jogo é só de gente crescida, de dezoito anos para cima — isto já é lei no mundo desde hoje (D-1196).
- **O adolescente** existe: aquele ano em que o pé e o nariz cresceram e o resto não.
- **Quem perdeu a perna ou o braço** — o mundo já sabe quem — tem o corpo que compensa, a manga presa, a muleta do tamanho certo. A perna
  de pau aparece onde o povo tem a madeira.
- **Quem nasceu com nanismo** tem corpo próprio, esculpido, não um adulto encolhido. **O albinismo e o vitiligo**, raros, vêm do
  nascimento.
- **As costas curvadas** do velho que carregou a vida toda; **a queimadura** e **a cicatriz** de quem passou por aquilo.
- **O cego e o tapa-olho**: a figura é feita agora (o olho leitoso, a venda), mas só aparece quando o mundo souber *por que* alguém ficou
  cego. É uma das suas decisões, no fim.

Tudo tem causa. Ninguém é sorteado para ser triste.

**De cair o queixo — três gerações na porta.** A avó sentada no degrau, a filha em pé com o bebê no quadril, o menino agarrado na saia.
Três corpos, três idades, o mesmo nariz.

## 11. O cabelo e a barba

**O que você vai ver.** Cabelo em **mechas de fios**, com o brilho que corre nele quando a cabeça vira, a linha da testa irregular, os fios
soltos na nuca. O coque, a trança, o crespo, o cacheado, o ralo do velho com o couro aparecendo. A barba que cresce do queixo, não que se
veste. Debaixo do elmo, o cabelo achata; no vento, a trança balança.

**Com honestidade:** o ensaio já feito mostrou o comprido, o grisalho e o crespo ficando **bons** — e o **curto**, que é o da maioria dos
homens, ficando ruim, com riscos no lugar de cabelo. Por isso o curto é a primeira peça a resolver. Se em cinco tentativas os fios não
servirem, ele será esculpido em mechas largas, como nas estátuas, com fio só na borda.

![O primeiro ensaio dos fios, numa cabeça de ovo: o comprido, o grisalho e o crespo já prometem; o curto ainda não.](pdf/gente/ensaio-fios.jpg)

**Cada povo se arruma do seu jeito:** o romano penteado para a frente e o coque das casadas; a grega com o rolo preso na fita; o asteca com
as duas pontas da mulher casada; a nórdica com tranças e contas; as primeiras cidades com a trança em coroa. E o cabelo também tem causa:
quem é pobre não tem quem o arrume; quem está de luto não se penteia; quem acordou agora aparece amassado.

**De cair o queixo — o guerreiro tira o elmo.** O cabelo está colado de suor, com a marca do couro na testa. Ele passa a mão, e o cabelo
volta em mechas.

## 12. A roupa

**O que você vai ver.** Pano. Pano que nasce no ombro, cai, encontra o cinto, dobra por cima dele e desce pela perna. A roupa tem
**espessura**: na gola, na manga e na barra se vê a beirada. A lã é pesada e fosca e tem pelinho contra a luz; o linho é seco e amassa; o
couro brilha onde a mão passa; o bronze do broche segura de fato alguma coisa.

**Como se faz.** A roupa é **cortada e costurada** no nosso ateliê: um molde de pano, como o de um alfaiate, cai sobre o corpo por conta de
física até assentar. O resultado vai pronto para o jogo. A mesma túnica cai diferente no magro e na grávida.

**Com honestidade:** é a parte de maior risco. A primeira túnica de ensaio parece papel amassado. A regra é: **uma** túnica romana que uma
pessoa de fora chame de «pano», e só então a segunda. Se não sair, as grandes dobras são esculpidas à mão, como nos relevos dos palácios,
que já convencem.

| Povo | O sinal que se vê a 25 metros | De perto |
|---|---|---|
| **Romano** | a túnica de queda pesada, com a listra | a estola e o manto das mulheres, a capa de chuva, a sandália amarrada; a toga, para poucos |
| **Grego** | dobras finas que caem retas do ombro | o pano preso com dois alfinetes, a capa curta do viajante |
| **Egípcio** | o branco plissado e o colar largo | o saiote, o vestido de alças, o nó na cintura |
| **Asteca** | a capa com o nó no ombro e a barra desenhada | a blusa larga da mulher; o cocar **só** de quem o mereceu |
| **Nórdico** | a túnica de lã com fita tecida, a calça, a capa presa de lado | os dois broches ovais, as contas entre eles, o cinto comprido |
| **Primeiras cidades** | a saia de babados e a faixa | a camisa **fechada**, o xale de franja |

**E tem causa:** a roupa remendada de quem tem pouco, a barra gasta de quem anda na lama, a cor só onde há com que tingir. Por isso dois
povos esperam: hoje o mundo só tem **lã e seda**. O branco egípcio pede **linho**, o asteca pede **algodão ou agave**, e os dois pedem
**tintas**. Até o mundo plantar isso, vestem-se decentemente com o que há.

**De cair o queixo — a chuva no mercado.** Começa a pingar. O pano escurece nos ombros primeiro, depois cola nas costas. As mulheres puxam
o xale para cima da cabeça. Um homem tira a capa e cobre o menino.

## 13. O andar, os gestos e a gente junta

**O que está errado** tem nome e tem número: o joelho. Quando a perna recebe o peso, ela deve estar quase esticada; a nossa fica dobrada
três vezes mais do que devia. Junte o tronco duro e os braços de remo, e está aí o «tá esquisito». Três coisas mudam tudo, nesta ordem:

1. **o joelho que estica** na hora de pisar — acaba o andar agachado;
2. **o peso que passa** de um pé para o outro, com o quadril e o ombro indo em sentidos contrários;
3. **ninguém parado como poste**: o peso numa perna só, a troca de perna, o ombro na parede.

Custa quase nada para a máquina e vale **igual no celular**. É o melhor negócio do patch.

**O corpo que vira.** Hoje a pessoa gira como um pião. A nova olha primeiro com os olhos, depois a cabeça vai, depois o peito, depois o
quadril, e os pés acompanham. Meio segundo. É a diferença entre um boneco e alguém que ouviu o próprio nome.

**Quinze a vinte jeitos de andar** que se notam: o do velho, o do apressado, o do cansado, o de quem carrega, o da grávida, o do bêbado, o
de quem manda, o de quem está de luto, o do gordo, o do soldado. E diferenças miúdas por cima, para ninguém marchar no mesmo compasso.

**Os gestos.** Os 189 de hoje passam para o corpo novo — nenhum some. **Sessenta** são refeitos do zero, começando pelos que você citou:
tremer e esfregar as mãos no frio, abanar o rosto no calor, enxugar a testa, repreender um filho, andar bêbado, lamentar um morto,
comemorar, conversar em pé e sentado, e a gente dentro das casas.

**A gente junta.** Quem cruza com outro na rua **desvia o ombro**. Quem anda junto acerta o passo. A roda da conversa abre para quem chega.
Na festa, cada um dança com o corpo que tem.

**De cair o queixo — a escada do porto.** Um carregador sobe com um saco nas costas. Inclinado para a frente, a mão livre no joelho a cada
degrau. No alto ele larga o saco, endireita as costas com as duas mãos na cintura, sopra — e o dono do armazém, sem olhar, aponta o
próximo.

**De cair o queixo — reconhecer alguém de costas.** Neblina de manhã, uma figura longe. Você já sabe que é o ferreiro: só ele anda assim.

## 14. Os bichos

Merecem o mesmo que a gente, e na mesma ordem: **osso, peso, pelo, vida**.

**A forma.** Cada bicho é esculpido **do esqueleto para fora**, com a medida da espécie ao lado: a omoplata que desliza sob a pele quando a
perna avança, o jarrete, o pescoço que nasce entre os ombros. O **macho, a fêmea e o filhote são corpos próprios**: a leoa não é um leão
sem juba, e o potro não é um cavalo encolhido — é quase só perna.

**A ordem é a do seu dia, não a do cinema.** Um crítico notou que os estudos caprichavam no lobo e no leão e esqueciam a **galinha, a
ovelha, a cabra, o porco e a vaca** — que você vê cem vezes mais, e de perto, e que hoje são os piores de todos. Elas vêm antes do urso e
da águia.

| Leva | Quem | O que vai pegar no olho |
|---|---|---|
| **Primeira** | o cavalo (com sela, rédea e quem monta) | a veia no pescoço, a crina de fios, a orelha que gira para o som |
| **Primeira** | o cão e o lobo | o pelo do peito em tufos; o cão que ri com o corpo, o lobo que não ri |
| **Segunda** | o boi e a vaca, a ovelha e a cabra, o porco, a galinha | a papada que balança, a lã, a bicada com a cabeça parada no ar |
| **Segunda** | o gato, o leão, o tigre, a onça | a juba que nasce da pele, o ombro alto na espreita |
| **Terceira** | o urso, o elefante, a girafa, o cervo, as aves grandes, a cobra, o crocodilo | a asa que **dobra** pena sobre pena; a tromba; o couro rachado |
| **Por último, sozinho** | o dragão | tudo o que se aprendeu nos outros |

**A pelagem se herda.** O potro sai da cor que os pais lhe dão: o tordilho nasce escuro e embranquece com os anos; dois baios podem ter um
alazão. As vacas têm malhas que nenhuma outra tem. E a vida marca: a orelha rasgada, a cicatriz do lobo, a lama até o joelho, o pelo que
cola na chuva.

**O pelo de verdade**, em camadas, é só para quem está pertinho, e em computador forte: o urso, o lobo, a ovelha, o leão. A crina e a cauda
são da mesma máquina que faz o cabelo da gente.

**O passo.** Cada família anda do seu jeito — **dez a doze jeitos** de verdade, não vinte e cinco no papel: o cavalo que recolhe as quatro
patas no ar, o boi pesado, o gato que põe a pata de trás onde pôs a da frente, o elefante que **nunca trota**, a girafa que quase leva os
dois pés do mesmo lado, a galinha cuja cabeça para no ar enquanto o corpo anda. Quando viram, **a cabeça vai primeiro** e a espinha segue.
Quando freiam, sentam nas pernas de trás.

![O primeiro ensaio do passo certo, ainda no corpo velho: o cavalo ao passo e ao galope, o lobo, o cervo.](pdf/gente/ensaio-passo.jpg)

**A gente com os bichos.** Ninguém tinha ficado com isso, e agora tem dono: a mão no pescoço do cavalo, a criança que abraça o cão, a
ordenha, a tosquia, o boi puxado pela corda, o cavaleiro que **sobe e desce com o cavalo** em vez de deslizar em cima dele.

**De cair o queixo — o cavalo que olha de volta.** Você chega perto de um cavalo parado. A orelha vira para você antes da cabeça. Ele solta
o ar pelas ventas; a pele do ombro treme e espanta uma mosca. Você estende a mão.

**De cair o queixo — o urso sai do rio.** O pelo colado, metade do tamanho. Ele para, e a sacudida começa no focinho e corre o corpo até a
cauda, com a pele indo para um lado e o osso para o outro, e a água sai em roda contra o sol. Quando acaba, ele tem o dobro da largura.

**De cair o queixo — o susto na manada.** Uma gazela levanta a cabeça. Depois três. Depois a onda passa pelas duzentas, e a planície
inteira se vira para o mesmo lado, um instante antes de correr.

## 15. As grandes imagens

Cinco cenas, montadas no jogo de verdade, no mesmo lugar e na mesma luz antes e depois. Cada uma é foto **e** um filme de dez segundos,
porque metade do que você pediu é movimento.

1. **O nariz do avô.** O avô, a mãe e o neto num degrau, sol baixo de lado, o menino no colo. O mesmo nariz em três idades; a mão do velho
   sobre a do menino.
2. **A festa.** A praça à noite, tochas, trinta pessoas e nenhuma igual. A roda dança na contraluz, uma criança nos ombros do pai, um velho
   sentado batendo palma.
3. **A conversa ao fogo.** Um metro. É a foto que decide se é gente.
4. **O galope.** Um cavalo tordilho no instante em que as quatro patas estão recolhidas no ar, a terra saltando, o capim dourado atrás.
5. **Os olhos do lobo.** Noite. A sua tocha. Dois pontos verdes na mata. No instante seguinte, o focinho e o pelo do peito saem do escuro.

E, no salão do trono, a que fecha a conta com os palácios: **o governante se senta.** Os que estavam falando param. A capa dele acaba de se
acomodar depois dele.

## 16. Como vai rodar

- **O alvo é o PC.** Na Alta, uma placa boa segura sessenta quadros por segundo com a praça cheia; na Ultra, é a vitrine.
- **O celular ganha também — e ganha o principal.** O corpo certo, o rosto esculpido, a roupa com dobra, o bicho novo e o **andar** entram
  em **todas** as qualidades. O que fica só para o PC é o luxo de pertinho: o poro, o pelo em camadas, o pano solto ao vento. Você testa
  pelo celular, e a regra é esta: se você abrir e não notar, falhamos.
- **O capricho vai para onde se olha.** A pessoa a um metro tem **quatro vezes** mais desenho do que qualquer pessoa de hoje (de uns 12 mil
  para uns 50 mil triângulos). A dez metros, um pouco mais que hoje. A cinquenta, menos. A troca acontece com a **pessoa inteira de uma
  vez**, de mansinho.
- **Um lugar só para o caríssimo.** Quem está mais perto do seu olho — um rosto, *ou* um cavalo, *ou* um urso — ganha o poro e o fio a fio.
  Nunca dois ao mesmo tempo.
- **O preço foi somado, e doeu.** Cada estudo sozinho era razoável; juntos, com os palácios e a natureza na mesma tela, **não cabiam**:
  davam uns 20 milésimos de segundo por quadro, e o limite é 14. Então o orçamento é **por cena**, porque o pior de tudo nunca aparece
  junto: na praça a gente brilha e a mata descansa; na savana os bichos mandam; no salão, a sala e as pessoas.
- **Um freio.** Se apertar, cedem nesta ordem: as camadas do pelo, os panos soltos, as figuras grandes dos bichos, as dobras miúdas, a ruga
  fina. **Nunca cedem:** a forma, a proporção, a diferença entre as pessoas, o andar.
- **O tamanho do jogo.** Hoje, uns 125 MB. A gente e os bichos trazem uns **64**, e saem uns 11 dos velhos: mais ou menos 53 a mais. A
  natureza, depois, mais uns 28. Só se carrega o povo e os bichos que existem no seu mundo, aos poucos, por trás.
- **A maior incerteza:** nenhum desses tempos foi medido numa placa de vídeo de verdade, porque a máquina da equipe não tem uma. A primeira
  medida que vale é a do seu computador, no protótipo.

## 17. Como se faz, sem copiar ninguém

- **Nada de gente escaneada, nada de bonecos comprados ou baixados, nada de movimento capturado de ator.** Tudo sai do nosso próprio
  código: o mesmo ateliê, no Blender, que esculpiu os tronos e as colunas; o mesmo forno que grava o relevo no mármore grava agora a
  clavícula.
- **Nenhum rosto de pessoa real.** Nem famoso, nem anônimo, nem «inspirado em».
- **Os livros, sim.** Tabelas de medidas do corpo humano, pranchas de anatomia, os estudos de como se anda, como o cavalo galopa, como a
  toga se veste. Medida de livro é régua, não cópia. Fotografia, só de uso livre e só para **trama** — a lã, o couro —, cada uma com a sua
  linha no registro.
- **O método dos palácios.** Foi ele que fez os salões ficarem bons: quem esculpe não julga. Um crítico que não fez a peça olha a foto à
  altura dos olhos e diz o que está ruim, e volta. Rodada sobre rodada. Cada cabeça, cada túnica, cada cavalo passa por isso.
- **Primeiro em barro cinza.** Sem cor, sem cabelo, sem truque. Se a forma não for bonita em cinza, tinta nenhuma salva.
- **O novo atrás de uma chave.** Enquanto não for melhor que o velho **em todas as vistas**, o jogo continua com o velho. No dia da troca,
  troca o mundo inteiro: nunca dois tipos de gente na mesma rua.

## 18. A ordem: em ondas

Nada começa antes de os palácios acabarem, e ninguém sai deles para vir para cá. Só os consertos da onda 0 aproveitam uma mão livre.

| Onda | O que chega | Você pode… |
|---|---|---|
| **0 · Os consertos** · *publica* | a criança com corpo de criança, a pálpebra no lugar, o laranja fora da pele, a luz que segue o rosto, as patas na ordem certa; e as 34 fotos de «antes» | jogar o de hoje já menos feio |
| **1 · O pai e a filha** | o protótipo (abaixo), cinco figuras andando e um cavalo em barro | **dizer se é este o caminho.** Nada seguia antes disso. **O «sim» veio em 29/12/2026, com a cena já dentro do jogo** (versão 32.4): «Ficou lindo o artefato aí mostrando o pai e a filha. Ficou incrível, cara. Parabéns. (…) pode dar continuidade aí no seu trabalho» |
| **2 · O corpo que anda** | o corpo, o esqueleto, as mãos, o andar novo; homem, mulher, criança, velho, gordo, magro, grávida | passear por uma vila de ensaio e trocar, com uma tecla, o velho pelo novo |
| **3 · A cabeça** | o rosto, as onze idades, a pele, o olho, os genes novos, o cabelo curto e o comprido | ver a família na fonte e procurar o nariz do avô |
| **4 · O romano vestido** · *publica* | a gente nova **no mundo inteiro**: o romano completo; os outros cinco no corpo novo, com roupa simples e digna. O cavalo, o cão e o lobo | jogar com a gente nova |
| **5 · A vida** · *publica* | os sessenta gestos, as mãos que seguram, a conversa, o choro, o bebê; o boi, a ovelha, a cabra, o porco, a galinha, os gatos e o leão | sentar na taverna e só olhar |
| **6 · Os povos** · *publica, aos pares* | grego e nórdico; primeiras cidades; egípcio e asteca quando houver linho, algodão e tinta | dar uma festa em cada palácio |
| **7 · As marcas da vida** · *publica* | as pessoas raras, as armaduras, os mortos com respeito; o urso, o elefante, a girafa, o cervo, as aves, a cobra | procurar o cavalo mais velho do mundo |
| **8 · O fecho** · *publica* | o dragão; a vista do deus toda refeita; o celular medido; a limpeza; os cinco filmes | mostrar para alguém |

**O protótipo: «O pai e a filha».** A maior dúvida de todas é uma só: **sabemos fazer um rosto humano que alguém ache bonito, em vez de
boneco?** Todo o resto é trabalho; isto é dúvida. Então é por aí que se começa: um homem de 62 anos e a filha de 30, da cintura para cima,
dentro do jogo. As duas cabeças saem da **mesma** cabeça-mestra, e ela tem o nariz e o queixo dele. O cabelo dela, comprido e preso; o
dele, curto, grisalho e ralo — o que falhou no ensaio. A mão dele fechada na caneca. Um pedaço de túnica de lã. Eles respiram, piscam, se
olham e quase sorriem. Três portões: o barro cinza; a pele, o cabelo e o pano; o jogo de verdade, ao fogo e ao meio-dia, com duas pessoas
**de hoje** ao lado, na mesma luz.

Quem julga é quem não fez. Perguntas: que idade têm? São parentes? É gente ou é boneco? Você recebe a foto do antes e do depois, um filme
de vinte segundos e a cena para abrir no celular.

**E quando parar:** se, depois de umas vinte rodadas de crítica, o barro ainda parecer boneco, a gente para e lhe diz com franqueza. O
caminho de reserva já está escolhido: rostos mais simples, mais perto das estátuas dos palácios, que já convencem. Não se gastam cem
rodadas por teimosia.

**Sem prometer datas.** Os palácios ensinaram que a primeira versão nunca é a que fica. O que se promete são paradas para você ver: o
busto, o andar, o cavalo, a primeira praça vestida.

**Se for preciso cortar,** corta-se por aqui, porque ninguém notaria: o reflexo da sala dentro do olho; os cílios um a um além de três
metros; os penteados além dos trinta; a maior parte das joias; armadura além de uma rica e uma pobre por povo; a escama própria dos peixes.
**Nunca se corta** a forma, a proporção, o andar, a mão e a diferença entre as pessoas.

## 19. Como se sabe que ficou bom

- **Trinta e quatro vistas fixas**, sempre o mesmo mundo, a mesma hora e a mesma câmera, antes e depois: o rosto ao fogo, os seis povos em
  fila de frente e de costas, os corpos, as idades, a feira ao meio-dia, a festa à noite, o terreiro com a galinha e o porco, o galope. A
  última é **a conversa na tela do celular**, porque é ali que você olha.
- **O olho de fora:** quem não fez responde perguntas simples — que idade, de que povo, é parente de quem, quem anda cansado. Se errar, a
  figura volta.
- **A silhueta preta:** o gordo, o magro, a grávida e o velho reconhecidos só pela sombra, a dez metros.
- **A régua:** ombro, cabeça, mão e olho dentro das medidas de gente; o pé que pisa não escorrega; a mão encosta na caneca; o joelho
  estica.
- **O mundo igual:** o mesmo mundo, com o corpo velho e com o novo, vive a mesma história, linha por linha. O que mudou foi só o que se vê.
- **E a última palavra é a sua.**

## 20. O que este patch deixa pronto para os próximos

- **Para a natureza sublime:** a roupa, a capa, a trança, a crina e a cauda já soltas e já com peso, esperando o vento. Quando o vento de
  verdade chegar, ele só sopra. O plano da natureza tinha guardado esse trabalho para si; ele passa para cá, e o de lá é corrigido para não
  se fazer duas vezes.
- **Para «As Vidas»:** o rosto que fala. A boca, a sobrancelha, a cabeça e a mão batem juntas na sílaba forte; quem ouve acompanha com o
  olho. A voz, quando vier, encontra a boca pronta. E os retratos do painel são os rostos novos.
- **Para os ofícios:** mãos que seguram, um corpo que faz força a partir dos pés, e uma gramática de gestos — cada um dos oitenta e tantos
  ofícios escreve os seus como quem escreve uma partitura, em vez de esculpir pose por pose. O cavalo que se ferra, se monta e se atrela
  está pronto.
- **Para a guerra:** corpos que vestem elmo e couraça sem furar.

## 21. O que muda no mundo

**Quase nada, e de propósito.** A aparência não decide nada; o mundo com o corpo velho e com o novo é o mesmo. Só duas coisas pequenas vão
no save: os vinte genes novos de cada pessoa e os da pelagem de cada bicho. O seu mundo de hoje abre, com as mesmas pessoas, reconhecíveis.

Uma coisa **vem de fora**: o linho, o algodão, o agave e as tintas são do mundo — alguém tem de plantar. Isso é da frente das fontes que
faltam, já aprovada.

## 22. O que fica para depois, e por quê

- **O gesto de cada ofício.** Vem com cada ofício. Aqui fica a mão, a força e a gramática.
- **As conversas de verdade e a voz.** São do patch «As Vidas». Aqui fica a boca.
- **O vento grande.** É da natureza. Aqui a roupa e o cabelo balançam com o vento de hoje.
- **Peixes, sapos e passarinhos miúdos.** Ganham o conserto da luz e do passo; o corpo novo, por último. Quase não se veem de perto.
- **A gente que cai de verdade pela física.** Três ensaios; se não ficarem melhores que as quedas feitas à mão, ficam as feitas à mão.
- **Cegueira, surdez, o braço que não mexe, como parte da vida de alguém.** Isso muda o que a pessoa *faz*, e isso é do mundo: melhor com
  «As Vidas».

## 23. As decisões em aberto (cada uma com a minha recomendação)

| # | A pergunta | O que eu recomendo |
|---|---|---|
| 1 | **Quando começa?** Você deixou comigo | Depois dos palácios e antes da natureza, como já está na fila. Os consertos da onda 0, assim que houver mão livre |
| 2 | **O estilo:** «escultura pintada viva» é o que você imagina? | Sim. É o mesmo mundo dos palácios, e é o estilo que envelhece bem |
| 3 | **O tamanho do olho:** o de verdade, 4 % ou 8 % maior? | Você escolhe numa folha com o mesmo rosto nas três versões. Aposto no 4 % |
| 4 | **Trocar todo mundo de uma vez**, ou um povo por vez? | De uma vez, com cinco povos de roupa simples por um tempo. Dois tipos de gente na mesma rua seria pior que hoje |
| 5 | **O jogo cresce uns 53 MB.** Pode? | Sim. Se um dia pedir mais que isso, eu volto e pergunto |
| 6 | **Egípcios e astecas esperam o linho, o algodão e as tintas?** | Sim: é a sua própria regra, «nada vem do nada». Até lá, vestem o que têm |
| 7 | **O cego, o tapa-olho:** quem é cego, e por quê? | A figura fica pronta; a causa (a guerra, a idade, o nascimento) entra no mundo com «As Vidas» |
| 8 | **O bebê que mama**, coberto pelo pano, aparece? | Sim, com respeito. É a cena mais antiga do mundo |
| 9 | **Os feridos e os mortos:** quanto mostrar? | Como hoje: a ferida se vê, o horror não. Só mais bem feito |
| 10 | **O dragão por último?** | Sim. Ele herda tudo o que o cavalo, a águia e o crocodilo ensinarem |
| 11 | **Capturar o rosto por vídeo** para a fala? | Não neste patch. Primeiro a boca feita por nós; se não convencer, conversamos em «As Vidas» |
| 12 | **Se o protótipo não convencer?** | Rostos mais simples, de estátua. Melhor um estilo assumido do que um realismo pela metade |

## 24. Em uma frase

Hoje, quando você entra num palácio, olha para as paredes. Quando este patch acabar, você vai entrar no mesmo palácio, alguém vai virar a
cabeça — e você vai olhar para **ela**.
