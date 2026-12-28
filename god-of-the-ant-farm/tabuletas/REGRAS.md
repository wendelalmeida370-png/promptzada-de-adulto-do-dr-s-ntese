# Tabuletas — a regra, contada a um amigo

Senta aí. É simples: em cima da mesa há um **altar**, e em cada rodada desce nele uma **oferenda**, que vale a **glória** escrita nela. Nós dois escolhemos uma tabuleta da mão, de costas, e viramos juntos. **A mais forte leva a oferenda.** Empatou, ela fica no altar e a próxima se soma a ela. São sete rodadas. Quem juntar mais glória ganha. Pronto, você já sabe jogar.

**O começo.** Vinte tabuletas cada um, cinco na mão. Não gostou? Troque até duas antes da primeira rodada. A cada rodada nova, compra-se uma. Na mão cabem sete. As oferendas valem sempre 1, 1, 2, 2, 3, 3 e 4: as pequenas primeiro, a grande no fim. A da vez e as duas seguintes estão à vista; as outras, debaixo do pano. Cada uma tem o seu jeito: o Espelho dá a vitória à mais *fraca*, a Taça ajuda os deuses, a Máscara não deixa poder nenhum valer.

**O poder.** Cada tabuleta faz o que o mito dela fazia: Thor bate, Loki troca as duas forças de lado, Freyja volta para a mão. Acontece sozinho, quando ela vira. A mesma palavra quer dizer sempre a mesma coisa.

**A chama.** Você começa com uma e ganha uma por rodada (cabem cinco no braseiro). Gaste as que a tabuleta pede e ela vira **acesa**: além do poder, acontece o segundo, mais forte. O outro vê quantas chamas você *tem*, mas não se você gastou. Só na hora de virar.

**O milagre.** Um por partida, o do povo do seu baralho. Alguns se pedem antes de escolher; outros vão em segredo, junto com a tabuleta.

**O nó.** Da terceira rodada em diante, antes de escolher, cada um pode uma vez puxar o nó: quem vencer leva duas vezes o pó e as contas do colar (quatro, se os dois puxarem). O outro aceita, ou se levanta e entrega a partida. Quem perde não paga nada. Na Jornada, o nó só aparece da terceira mesa em diante; e um rival nunca se levanta antes da quinta rodada.

**Os destinos.** Certas tabuletas têm história uma com a outra. Quando Perseu encontra a Medusa, não adianta ela ser mais forte. E quem jogar, na mesma partida, as três de um **conjunto** ganha 2 de glória na hora da terceira.

**Empatou logo na última?** Aí não há próxima rodada para somar: cada um vira a tabuleta de cima do monte, sem poder nenhum, e a mais forte leva tudo o que está ali. **Deu a mesma glória no fim?** Do mesmo jeito: viram-se as duas de cima, e a mais forte ganha a partida. Nenhuma acaba empatada.

## Se der briga na mesa: a ordem do virar

1. As duas viram, com o que já pesava sobre elas (um Sinal, uma Maldição, a casa). As chamas se gastam. O milagre em segredo aparece.
2. **O destino**, se houver. Se ele já diz quem vence, poder nenhum acontece.
3. **O que apaga**, tudo ao mesmo tempo: Máscara, Égide (cala o poder), Vento (apaga a chama), Noite (os dois), Usurpa. Quem vira outra coisa (Reflexo, Primeira, Usurpa) vira antes.
4. **Os poderes**, o da mais fraca primeiro. Com a mesma força, o de quem está atrás na glória; se também isso empata, o do dono da casa.
5. **As acesas**, na mesma ordem.
6. **O jeito da oferenda** (os +2 e +3 de cada tipo).
7. **A comparação.** Depois dela, a Justiça (vence o empate) e a Pesagem (quem perdeu por pouco vence: a balança prefere a mais leve; duas Pesagens se anulam).
8. **O que vem de vencer ou perder**: a glória, o Tesouro, a Mordida, o Furto, o que a oferenda dá, quem volta para a mão, o conjunto.

Miudezas: a força nunca passa abaixo de zero, nem a glória. Dois «vale o dobro» na mesma rodada fazem o triplo, e mais que isso não sobe. Duas Visões se anulam. *A outra* é a tabuleta do adversário; *o outro* é quem a jogou. O **submundo** é onde ficam as tabuletas já jogadas. Trazer uma de volta, tomar, perder: sempre a mais forte. Queimar no Sacrifício: sempre a mais fraca.

**O molde do baralho:** vinte tabuletas, uma de cada; no máximo 1 única (a relíquia conta), 3 lendárias, 4 raras e 6 incomuns; o resto, comuns. Até 4 viajantes de outros povos. O milagre é o do povo da maioria. A dourada tem +1 de força.

<!-- tabelas: feitas por `node qa/regra.js tabelas`; não escreva daqui para baixo -->

## Os poderes

| a palavra | o que faz | em quantas |
|---|---|---|
| Força *n* | +3 de força. (*n* = 3) | só acesa |
| Golpe *n* | A outra perde 2. (*n* = 2) | 12 |
| Raio | A outra fica com a metade da força, arredondada para cima. | 2 |
| Queda *n* | A força da outra cai para 1. (*n* = 1) | só acesa |
| Trapaça | As duas forças trocam de lado. | 6 |
| Balança *n* | As duas forças viram 5, e esta vence o empate. (*n* = 5) | 1 |
| Avesso *n* | A menos rara das duas ganha +3. (*n* = 3) | 1 |
| Fúria *n* | +3 se você perdeu a rodada anterior. (*n* = 3) | 7 |
| Arrancada *n* | +3 se você está atrás na glória. (*n* = 3) | 2 |
| Legião *n* | +1 por rodada que você já venceu (até +3). (*n* = 1) | 2 |
| Bando *n* | +2 se há outro herói na sua mão. (*n* = 2) | 12 |
| Grandeza *n* | +2 se a rodada vale 3 ou mais. (*n* = 2) | 3 |
| Caçada *n* | +1 por tabuleta no seu submundo (até +4). (*n* = 1) | 1 |
| Matador *n* | +4 contra criaturas. (*n* = 4) | 1 |
| Desafio *n* | +3 contra deuses. (*n* = 3) | 2 |
| Sacrifício | A mais fraca da sua mão vai ao fogo: esta soma a força dela. | 2 |
| Roda | Soma a força da tabuleta de cima do seu monte. Você a vê. | 1 |
| Égide | Cala o poder da outra, não a chama. | 5 |
| Vento | Apaga a outra; se já está apagada, o outro perde uma chama. | 2 |
| Vinho | Na próxima rodada, o outro não pode acender. | 1 |
| Noite | A outra fica sem poder e sem chama: só a força vale. | 1 |
| Usurpa | O poder da outra passa a ser desta. | 1 |
| Firme | Nada tira a força dela. | 8 |
| Pesagem *n* | Se perder por até 2, vence: aqui ganha a mais leve. (*n* = 2) | 6 |
| Justiça | Vence os empates. | 1 |
| Muralha *n* | Se perder, o outro leva 2 a menos. (*n* = 2) | 1 |
| Renasce *n* | Se não vencer, volta à mão, se couber. | 15 |
| Mensageiro *n* | Compre uma tabuleta. (*n* = 1) | 12 |
| Fio *n* | Das 3 de cima do seu monte, a mais forte vem para a mão. (*n* = 3) | 4 |
| Guia *n* | A mais forte do seu submundo, até força 6, volta para a mão. (*n* = 6) | 5 |
| Provoca *n* | A outra perde 2, e você compra uma. (*n* = 2) | 2 |
| Furto | Se vencer, tome a mais forte da mão do outro. | 3 |
| Devora | Se vencer, o outro perde a mais forte da mão. | 5 |
| Sinal *n* | A sua próxima tabuleta tem +3. (*n* = 3) | 6 |
| Estandarte *n* | As suas duas próximas têm +2. (*n* = 2) | 1 |
| Maldição *n* | A próxima do outro perde 2. (*n* = 2) | 6 |
| Visão | Na próxima rodada, o outro mostra primeiro. | 6 |
| Chama *n* | Você ganha uma chama. (*n* = 1) | 3 |
| Brasa | A sua próxima acende de graça. | 1 |
| Maré | A rodada vale o dobro. | 6 |
| Tesouro *n* | Se vencer, +2 de glória. (*n* = 2) | 2 |
| Mordida *n* | Se vencer, o outro perde 1 de glória. (*n* = 1) | 1 |
| Ancile | Nada tira a força dela, e o poder da outra se cala. | 1 |
| Martelo *n* | A outra perde 3. O martelo sempre volta para a mão. (*n* = 3) | 1 |
| Reflexo *n* | Vira a outra: a força dela mais 1, e o mesmo poder. O que esta já trazia fica. (*n* = 1) | 1 |
| Olho Aberto | O outro joga de mão aberta até o fim da partida. | 1 |
| Primeira | Usa o poder de uma tabuleta da sua mão, à sua escolha. | 1 |

## As oferendas

| a oferenda | vale | o jeito |
|---|---|---|
| Ânfora de vinho | 1 | Quem vence compra uma tabuleta. |
| Pão da festa | 1 | Quem perde ganha uma chama. |
| Lamparina | 1 | Os dois ganham uma chama agora. |
| Flauta | 1 | Presságios têm +3. |
| Cesta de frutas | 1 | Só a glória. |
| Espelho de bronze | 2 | Vence a mais fraca. |
| Touro enfeitado | 2 | Criaturas têm +2. |
| Elmo do campeão | 2 | Heróis têm +2. |
| Máscara do teatro | 2 | Poder nenhum vale, nem aceso: só a força. |
| Lira | 2 | A tabuleta que perder volta para a mão. |
| Colar de contas | 2 | Só a glória. |
| Taça dos deuses | 3 | Deuses têm +2. |
| Manto de púrpura | 3 | Quem vence toma uma chama do outro. |
| Barco de oferendas | 3 | Se empatar, na próxima rodada ela vale o dobro. |
| Arca de cedro | 3 | Quem vence vê a mão do outro na próxima rodada. |
| A Coroa | 4 | Só a glória, e é muita. |
| O Fogo Sagrado | 4 | Acender custa uma chama a menos. |
| O Trono | 4 | As duas mãos se abrem: joga-se à vista. |

## Os milagres

| povo | o milagre | quando | o que faz |
|---|---|---|---|
| Romanos | O Triunfo | junto, em segredo | em segredo: se vencer esta rodada, +2 de glória. |
| Gregos | O Oráculo | antes de escolher | veja a tabuleta que o outro escolheu, antes de escolher a sua. |
| Egípcios | O Livro da Volta | antes de escolher | traga para a mão uma tabuleta do seu submundo, à sua vontade. |
| Nórdicos | O Crepúsculo | junto, em segredo | em segredo: esta rodada vale o dobro. |
| Astecas | O Quinto Sol | junto, em segredo | em segredo: outra da sua mão vai ao fogo, e a jogada soma a força dela. |
| Primeiras Cidades | As Tábuas do Destino | antes de escolher | troque a oferenda do altar pela próxima. |

## As regras da casa

| a casa | de quem | a regra |
|---|---|---|
| Saturnália | Romanos | hoje o servo manda: as tabuletas comuns têm +1. |
| Agón | Gregos | quem cai, treina: quem perde a rodada compra uma tabuleta. |
| A Vigília | Egípcios | no fim, quem tiver guardado mais chamas ganha 1 de glória. |
| O Longo Inverno | Nórdicos | nas rodadas pares, ninguém ganha a chama da rodada. |
| O Sol Tem Sede | Astecas | o sol paga o que bebe: quem vence com uma acesa ganha 1 de glória. |
| A Primeira Cidade | Primeiras Cidades | nada debaixo do pano: as sete oferendas ficam à vista. |

## Os destinos

| o destino | quem se encontra | a história |
|---|---|---|
| O olhar no espelho | Perseu × Medusa | Perseu olha só para o escudo. Medusa vê a si mesma. |
| A mão do deus | Tyr × Fenrir | Tyr segura o lobo pelo que tem à mão. Ninguém vence, e Tyr volta. |
| O fim do mundo | Thor × Jörmungandr | O martelo desce, a serpente se fecha: caem os dois, e a oferenda dobra. |
| A barca e a serpente | Rá × Apófis | Toda noite ela tenta. Toda manhã ele nasce. |
| Dois sóis | duas entre Rá, Tonatiuh, Shamash | Dois sóis no mesmo céu: poder nenhum aguenta, e a rodada vale o dobro. |
| Os pais do céu | duas entre Júpiter, Zeus, Odin | Dois pais, um céu só. Cede quem já tem mais glória. |
| O amigo | Gilgamesh × Enkidu | Lutaram uma vez, e bastou. Cada um ganha 1 de glória. |
| A Floresta de Cedros | Gilgamesh × Humbaba | O guarda tinha sete esplendores. O rei tinha um machado. |
| A planta roubada | A Serpente da Planta × Gilgamesh | O rei foi tomar banho. A cobra não perdoa, e troca de pele. |
| A pena e a fome | Maat × Ammit | Coração leve: hoje não tem janta. Ammit volta para casa. |
| O irmão | Hórus × Seth | Hórus vence o tio, mas deixa um olho na briga: uma chama a menos. |
| O cofre sob medida | Seth × Osíris | «Quem couber leva o cofre.» Osíris coube. Ísis já vem buscar. |
| A saída do labirinto | Ariadne × Minotauro | Ele conhece cada corredor. Ela conhece a porta. |
| Ninguém | Odisseu × Ciclope | «Quem te enganou?» «Ninguém!» E os vizinhos voltaram a dormir. |
| Mais um trabalho | Héracles × Hidra, Cérbero | Eram dez. O rei disse que dois não valeram. |
| O calcanhar | Apolo × Aquiles | O deus só precisa de um lugar, e sabe qual é. |
| Do alto | Pégaso × Quimera | Leão, cabra e serpente. Nenhuma das três sabe voar. |
| A pedra nos panos | Zeus × Cronos | Cronos engoliu uma pedra achando que era o filho. O filho não esqueceu. |
| O preço do fogo | A Caixa de Pandora × Prometeu | Pelo fogo roubado, os deuses mandaram um presente. Com tampa. |
| O raminho de visco | Loki × Baldur | Tudo no mundo jurou. Loki perguntou o que era «tudo». |
| O dono do martelo | Thor × Mjölnir | O martelo volta para a mão de quem o lança. A mão é esta. |
| Todo dia, o sol | Huitzilopochtli × Coyolxauhqui | O sol vence de manhã. A lua volta de noite. |
| A serpente e o espelho | Quetzalcóatl × Tezcatlipoca | Fizeram o mundo juntos e brigam desde então. As duas voltam para a mão. |
| O sopro que move o sol | Ehécatl × Tonatiuh | O sol estava parado. Um sopro, e o dia anda: vale o dobro, e chama para os dois. |
| O muro baixo | Rômulo × Remo | Remo pulou o muro para rir. Rômulo venceu, e nunca mais riu. |
| O mesmo mar | Netuno × Poseidon | — Netuno? — Poseidon? A mesma onda, com outro sotaque. As duas voltam. |
| A guerra contra a guerra | Marte × Ares | Gritaram tanto que ninguém venceu. Uma chama a menos para cada um. |
| Dois trapaceiros | duas entre Hermes, Loki, Enki, Jano, Seth, Tezcatlipoca | Cada um deixou o outro ganhar. Vence a mais fraca. |
| Os cães do outro lado | duas entre Cérbero, Anúbis, Xólotl | Cheiraram-se, abanaram o rabo e foram embora. Uma chama para cada um. |
| A fofoca | duas entre Os Gansos do Capitólio, Ratatoskr, Hugin e Munin | Contaram tudo um ao outro: na próxima rodada, as duas mãos se abrem. |
| A saideira | duas entre Siduri, Baco, Hathor | Esta é por conta da casa: cada um compra uma e ganha uma chama. |
| Elas já sabiam | duas entre A Sibila de Cumas, A Völva, Oráculo de Delfos | «Eu sabia que você viria.» «Eu sabia que você saberia.» Empate, e uma para cada. |
| Os porteiros | duas entre Lamassu, Esfinge | «Você primeiro.» «Não, você.» Ninguém passa, e a oferenda dobra. |
| Dois barqueiros | Urshanabi × A Barca da Noite | O rio é estreito. Cada um dá ré e volta para a sua margem. |
| Quem montou, desmonta | Vulcano × Talo | O ferreiro sabe onde fica o prego do calcanhar. |
| O mar repartido | Marduk × Tiamat | Da metade de cima fez o céu. Da outra, o chão. +1 de glória pela ideia. |
| O roubo das Tábuas | Anzu × As Tábuas do Destino | Enlil foi se lavar, e o pássaro levou o destino do mundo no bico. |
| O barco já pronto | Utnapishtim × O Dilúvio | Riram do barco no seco. Depois choveu. A rodada vale o dobro. |
| O olho de volta | Hórus × O Olho de Hórus | «Isso é meu.» E era. +1 de glória. |
| Até tu | Os Idos de Março × Pretoriano | A guarda pediu folga justo hoje. |
| Trovoada | Júpiter, Zeus × Thor, Tláloc, Marduk | Dois donos para o mesmo trovão. O barulho é o dobro, e a rodada também. |
| A folga | duas entre Legionário, Hoplita, Medjay, Einherjar, Guerreiro-Jaguar, Lanceiro de Uruk | Nenhum dos dois lembrava por que brigava. Dividiram o pão: cada um compra uma. |
| De novo? | duas entre Hidra, Bennu, Draugr, A Serpente da Planta, Fauno, Xipe Tótec | Nenhum dos dois sabe a hora de ir embora. Voltam os dois. |
| O futuro discorda | duas entre O Triunfo, Oráculo de Delfos, O Escaravelho, As Runas, O Fogo Novo, As Tábuas do Destino | Um disse sim, o outro disse não. A resposta fica para depois, valendo o dobro. |
| Dia ruim, dia ruim | duas entre Os Idos de Março, A Caixa de Pandora, Apófis, Fimbulvetr, O Eclipse, O Dilúvio | Azar com azar se cancela. Sobrou um pouco de sorte: uma chama para cada um. |
| O senhor de baixo | duas entre Plutão, Hades, Osíris, Mictlantecuhtli, Ereshkigal | «Aqui embaixo mando eu.» «Engraçado, eu também.» Cede quem já tem mais glória. |
| O elogio | duas entre Vênus, Freyja, Xochiquétzal, Inanna | Cada uma elogiou o colar da outra. Ninguém acreditou, mas houve presentes para os dois lados. |
| A mesma coruja | Minerva × Atena | A mesma lança, a mesma coruja, outra cidade. Só a força decide, e vale o dobro. |
| Modos à mesa | A Loba × Fenrir | O lobo que engole o sol levou uma mordida na orelha e lembrou que tinha modos. |
| Mais uma montanha | Medusa × Jötunn | Era um gigante. Agora tem neve no alto e cabras do lado. |
| Dois troncos | Sobek × Cipactli | Cada um achou que o outro era um tronco. Estão assim até agora. |
| Dois touros | Minotauro × O Touro do Céu | Um baixou a cabeça, o outro também. A rodada vale o dobro. |
| A resposta errada | Odisseu × Esfinge | «Quem vem lá?» «Ninguém.» A Esfinge procurou nos seus papéis e deixou passar. |
| Queda de braço | duas entre Héracles, Enkidu, Berserker | Mesa, cotovelo e só a força. Apertaram a mão depois: 1 de glória para cada um. |
| Este vai comigo | Valquíria × Anúbis | Os dois vieram buscar a mesma pessoa. Ela aproveitou e foi para casa. |

## Os conjuntos (+2 de glória na terceira)

| o conjunto | as três | a história |
|---|---|---|
| A fundação | A Loba, Rômulo, Remo | Uma loba, dois meninos e uma cidade. |
| O caminho de Troia | Vênus, Eneias, A Sibila de Cumas | A mãe aponta, o filho anda, a velha abre a porta de baixo. |
| Os três irmãos | Zeus, Poseidon, Hades | Tiraram a sorte: o céu, o mar e o que sobrou. |
| A volta para casa | Atena, Odisseu, Ciclope | Dez anos de estrada, e uma deusa que nunca desistiu. |
| A família | Ísis, Osíris, Hórus | Mãe, pai e filho: um trono de volta à casa certa. |
| O tribunal | Anúbis, Thoth, Ammit | Um pesa, um anota, uma espera com fome. |
| Os filhos de Loki | Fenrir, Jörmungandr, Hel | Um lobo, uma serpente e uma rainha. O pai está orgulhoso. |
| O salão do Valhala | Odin, Valquíria, Einherjar | Escolhidos no campo, sentados à mesa, de pé amanhã. |
| O primeiro chão | Quetzalcóatl, Tezcatlipoca, Cipactli | Dois deuses, um crocodilo, e de repente havia onde pisar. |
| Os soldados do sol | Huitzilopochtli, Guerreiro-Águia, Guerreiro-Jaguar | O dia, a noite e quem os comanda. |
| A viagem aos cedros | Gilgamesh, Enkidu, Humbaba | Foram dois à floresta, e o guarda ouviu os passos. |
| O segredo de Enki | Enki, Utnapishtim, O Dilúvio | «Não contei a ninguém: falei com a parede.» A parede fez um barco. |

## Romanos

| a tabuleta | raridade | força | o poder | acesa: chamas | o que a chama soma |
|---|---|---|---|---|---|
| Júpiter | única | 7 | Raio | 3 | **A Cólera do Capitólio.** A força da outra cai para 1; a rodada vale o dobro. |
| Marte | lendária | 6 | Legião 1 | 3 | **As Legiões Marcham.** Mais +1 por rodada que você já venceu; as suas duas próximas têm +1. |
| Netuno | lendária | 6 | Maré | 3 | **O Tridente.** A outra perde 2; vence os empates. |
| Jano | lendária | 1 | Trapaça | 2 | **As Duas Portas.** Na próxima rodada, o outro mostra primeiro; se não vencer, volta à mão, se couber. |
| Minerva | rara | 5 | Égide | 2 | **A Guerra Justa.** +2 de força; vence os empates. |
| Plutão | rara | 5 | Furto | 2 | **A Chave do Tesouro.** +3 de força; se vencer, +1 de glória. |
| Vulcano | rara | 4 | Golpe 2 | 2 | **A Forja do Etna.** A outra perde mais 2; a sua próxima acende de graça. |
| A Loba | rara | 6 | Renasce | 1 | +3 de força. |
| Rômulo | incomum | 5 | Bando 2 | 2 | **O Sulco.** +2 de força; se perder, o outro leva 2 a menos. |
| Remo | incomum | 4 | Bando 2 | 1 | +3 se você perdeu a rodada anterior. |
| Vênus | incomum | 6 | Mensageiro 1 | 2 | A outra perde 3, e você compra uma. |
| Vesta | incomum | 3 | Pesagem 2 | 1 | +2 de força; você ganha uma chama. |
| O Áugure | incomum | 5 | Visão | 1 | +3 de força. |
| Gladiador | incomum | 3 | Fúria 2 | 2 | +4 de força. |
| Legionário | comum | 4 | Legião 1 | 1 | +2 de força. |
| Pretoriano | comum | 6 | só a força | 1 | A outra perde 2. |
| Fauno | comum | 3 | Renasce | 1 | +4 de força; compre uma tabuleta. |
| Os Gansos do Capitólio | comum | 5 | Mensageiro 1 | 1 | +3 de força. |
| O Triunfo | comum | 3 | Sinal 3 | 1 | +4 de força. |
| Os Idos de Março | comum | 4 | Maldição 2 | 1 | A outra perde 4. |
| Eneias | lendária | 6 | Guia 9 | 2 | **O Pai nos Ombros.** +4 de força; a sua próxima tabuleta tem +2. |
| Baco | rara | 5 | Vinho | 2 | **O Vinho do Cônsul.** A outra perde 2; apaga a outra; se já está apagada, o outro perde uma chama. |
| Saturno | rara | 5 | Avesso 3 | 2 | **A Mesa Virada.** As duas forças trocam de lado. |
| Fortuna | incomum | 0 | Roda | 1 | +2 de força. |
| A Sibila de Cumas | incomum | 3 | Fio 3 | 1 | A sua próxima tabuleta tem +2. |
| Flora | comum | 3 | Chama 1 | 1 | A sua próxima tabuleta tem +2. |
| O Auriga | comum | 5 | Arrancada 2 | 1 | +2 de força. |
| A Águia da Legião | comum | 1 | Estandarte 2 | 1 | Você ganha uma chama. |
| O Escudo que Caiu do Céu | única | 6 | Ancile | 2 | **Os Onze Iguais.** +2 de força; se não vencer, volta à mão, se couber. |

## Gregos

| a tabuleta | raridade | força | o poder | acesa: chamas | o que a chama soma |
|---|---|---|---|---|---|
| Zeus | única | 7 | Raio | 3 | **O Raio dos Ciclopes.** Cala o poder da outra, não a chama; a outra perde 3. |
| Poseidon | lendária | 6 | Maré | 3 | **A Terra Sacudida.** A outra perde 2; se vencer, o outro perde a mais forte da mão. |
| Hades | lendária | 6 | Furto | 2 | **O Elmo da Sombra.** +2 de força; a mais forte do seu submundo, até força 6, volta para a mão. |
| Hermes | lendária | 1 | Trapaça | 2 | **As Sandálias Aladas.** Compre uma tabuleta; se não vencer, volta à mão, se couber. |
| Atena | rara | 4 | Égide | 2 | **O Conselho da Coruja.** +3 de força; na próxima rodada, o outro mostra primeiro. |
| Apolo | rara | 5 | Visão | 2 | **A Lira e o Arco.** A outra perde 4; a sua próxima tabuleta tem +1. |
| Ares | rara | 4 | Fúria 3 | 2 | **O Grito de Ares.** A outra perde 2; se vencer, o outro perde 1 de glória. |
| Medusa | rara | 4 | Golpe 2 | 2 | **O Olhar de Pedra.** A força da outra cai para 1. |
| Héracles | incomum | 4 | Bando 1 | 2 | +3 de força. |
| Perseu | incomum | 5 | Bando 2 | 1 | Cala o poder da outra, não a chama. |
| Aquiles | incomum | 3 | Firme | 2 | +3 de força. |
| Minotauro | incomum | 6 | só a força | 1 | A outra perde 2. |
| Odisseu | incomum | 3 | Mensageiro 2 | 2 | As duas forças trocam de lado. |
| Cérbero | incomum | 3 | Pesagem 2 | 2 | A outra perde 3. |
| Hoplita | comum | 5 | Bando 1 | 1 | +2 de força. |
| Ciclope | comum | 6 | só a força | 1 | +2 de força. |
| Hidra | comum | 4 | Renasce | 1 | +4 de força. |
| Pégaso | comum | 6 | Mensageiro 1 | 1 | +2 de força. |
| Oráculo de Delfos | comum | 3 | Sinal 3 | 1 | +4 de força; na próxima rodada, o outro mostra primeiro. |
| A Caixa de Pandora | comum | 4 | Maldição 2 | 1 | A outra perde 4; a sua próxima tabuleta tem +1. |
| Cronos | lendária | 6 | Devora | 3 | **O Tempo Engole Tudo.** A força da outra cai para 2; se vencer, o outro perde 1 de glória. |
| Prometeu | lendária | 6 | Chama 2 | 1 | **O Fogo É de Todos.** +3 de força; a sua próxima acende de graça. |
| Nix | rara | 6 | Noite | 2 | **O Véu.** +3 de força. |
| Atlas | rara | 6 | Firme | 2 | **O Céu nos Ombros.** +2 de força; se perder, o outro leva 2 a menos. |
| Tifão | rara | 5 | Desafio 3 | 2 | **Cem Cabeças.** A outra perde 4. |
| Quimera | incomum | 4 | Fúria 3 | 2 | A outra perde 4. |
| Ariadne | incomum | 3 | Fio 3 | 1 | A mais forte do seu submundo, até força 5, volta para a mão. |
| O Golfinho de Aríon | comum | 5 | Renasce | 1 | +3 de força; compre uma tabuleta. |
| O Velocino de Ouro | única | 5 | Tesouro 2 | 2 | **A Proa da Argo.** +4 de força. |

## Egípcios

| a tabuleta | raridade | força | o poder | acesa: chamas | o que a chama soma |
|---|---|---|---|---|---|
| Rá | única | 7 | Grandeza 1 | 3 | **A Barca do Sol.** A rodada vale o dobro; você ganha 3 chamas. |
| Hórus | lendária | 6 | Golpe 2 | 2 | **O Falcão Desce.** A outra perde mais 2; a sua próxima tabuleta tem +1. |
| Osíris | lendária | 6 | Renasce | 2 | **O Rei do Outro Lado.** +3 de força; a mais forte do seu submundo volta para a mão. |
| Seth | lendária | 1 | Trapaça | 2 | **A Tempestade Vermelha.** Apaga a outra; se já está apagada, o outro perde uma chama; a próxima do outro perde 2. |
| Ísis | rara | 5 | Égide | 2 | **As Asas Abertas.** +2 de força; a mais forte do seu submundo, até força 6, volta para a mão. |
| Anúbis | rara | 4 | Pesagem 2 | 2 | **A Balança de Ouro.** +2 de força; se vencer, +1 de glória. |
| Thoth | rara | 4 | Visão | 1 | +4 de força. |
| Ammit | rara | 5 | Devora | 2 | **O Coração Pesado.** +3 de força; se vencer, o outro perde 1 de glória. |
| Sekhmet | incomum | 3 | Fúria 3 | 2 | A outra perde 3. |
| Bastet | incomum | 6 | Firme | 1 | Se não vencer, volta à mão, se couber. |
| Esfinge | incomum | 4 | Justiça | 2 | **O Enigma.** Cala o poder da outra, não a chama; a outra perde 2. |
| Bennu | incomum | 4 | Renasce | 1 | +4 de força. |
| A Cheia do Nilo | incomum | 4 | Maré | 1 | +2 de força; compre uma tabuleta. |
| Sobek | incomum | 5 | só a força | 2 | A outra perde 4. |
| O Escriba | comum | 5 | Mensageiro 1 | 1 | +3 de força. |
| Medjay | comum | 6 | Bando 1 | 1 | A outra perde 2. |
| Carro de Guerra | comum | 6 | só a força | 1 | +3 se você está atrás na glória. |
| Uraeus | comum | 4 | Golpe 2 | 1 | A outra perde mais 3. |
| O Escaravelho | comum | 5 | Sinal 3 | 1 | +3 de força; você ganha uma chama. |
| Apófis | comum | 4 | Maldição 2 | 1 | A outra perde 4; na próxima rodada, o outro não pode acender. |
| Maat | lendária | 3 | Balança 5 | 3 | **Só a Verdade.** Cala o poder da outra, não a chama; apaga a outra; se já está apagada, o outro perde uma chama. |
| Hathor | rara | 4 | Mensageiro 2 | 2 | **A Grande Festa.** Você ganha uma chama; a sua próxima tabuleta tem +3. |
| Ptah | rara | 4 | Brasa | 1 | **O Nome das Coisas.** A sua próxima tabuleta tem +2. |
| Bes | incomum | 5 | Provoca 2 | 1 | Se não vencer, volta à mão, se couber. |
| Imhotep | incomum | 4 | Grandeza 3 | 2 | +4 de força. |
| Taweret | comum | 4 | Firme | 1 | Se perder, o outro leva 2 a menos. |
| O Guarda da Tumba | comum | 5 | Renasce | 1 | A outra perde 3. |
| A Barca da Noite | comum | 1 | Guia 6 | 1 | Você ganha 2 chamas. |
| O Olho de Hórus | única | 5 | Olho Aberto | 2 | **A Lua Cheia.** +3 de força; na próxima rodada, o outro mostra primeiro. |

## Nórdicos

| a tabuleta | raridade | força | o poder | acesa: chamas | o que a chama soma |
|---|---|---|---|---|---|
| Odin | única | 7 | Visão | 3 | **O Preço da Sabedoria.** A outra fica sem poder e sem chama: só a força vale; +2 de força. |
| Thor | lendária | 6 | Golpe 2 | 3 | **O Trovão.** A outra perde mais 2; se não vencer, volta à mão, se couber. |
| Fenrir | lendária | 6 | Devora | 3 | **O Sol Engolido.** A outra fica com a metade da força, arredondada para cima; se vencer, o outro perde 1 de glória. |
| Loki | lendária | 1 | Trapaça | 2 | **A Cara de Outro.** Se vencer, tome a mais forte da mão do outro; a próxima do outro perde 2. |
| Heimdall | rara | 5 | Égide | 2 | **A Trombeta da Ponte.** +2 de força; as suas duas próximas têm +2. |
| Freyja | rara | 6 | Renasce | 2 | **O Campo de Freyja.** +2 de força; a mais forte do seu submundo volta para a mão. |
| Jörmungandr | rara | 4 | Grandeza 2 | 2 | **O Mundo Apertado.** A outra perde 3; a próxima do outro perde 1. |
| Ragnarök | rara | 4 | Maré | 3 | **O Fim e o Começo.** A outra fica com a metade da força, arredondada para cima; a rodada vale o triplo. |
| Tyr | incomum | 4 | Firme | 2 | +3 de força. |
| Valquíria | incomum | 5 | Guia 5 | 1 | +3 de força. |
| Berserker | incomum | 3 | Fúria 3 | 2 | +4 de força. |
| Sleipnir | incomum | 5 | Mensageiro 1 | 1 | +3 se você está atrás na glória. |
| Hugin e Munin | incomum | 3 | Mensageiro 1 | 1 | +4 de força. |
| Yggdrasil | incomum | 4 | Pesagem 2 | 1 | As suas duas próximas têm +1. |
| Jötunn | comum | 6 | só a força | 1 | A outra perde 3. |
| Einherjar | comum | 5 | Bando 1 | 1 | +2 de força. |
| Escudeira | comum | 4 | Firme | 1 | +2 de força. |
| Draugr | comum | 6 | Renasce | 1 | +3 se você perdeu a rodada anterior. |
| As Runas | comum | 4 | Sinal 3 | 1 | +4 de força; das 3 de cima do seu monte, a mais forte vem para a mão. |
| Fimbulvetr | comum | 5 | Maldição 2 | 1 | A outra perde 3; na próxima rodada, o outro não pode acender. |
| Hel | lendária | 7 | Guia 9 | 2 | **Metade Azul.** A outra perde 3; se não vencer, volta à mão, se couber. |
| Baldur | rara | 6 | Firme | 2 | **Tudo Jurou.** +2 de força; a sua próxima tabuleta tem +2. |
| Skadi | rara | 5 | Golpe 2 | 2 | **A Neve que Não Acaba.** A outra perde mais 2; a próxima do outro perde 3. |
| Sigurd | rara | 5 | Matador 4 | 2 | **O Sangue do Dragão.** Na próxima rodada, o outro mostra primeiro; +2 de força. |
| Nídhögg | incomum | 5 | Mordida 1 | 2 | A outra perde 4. |
| A Völva | incomum | 4 | Fio 3 | 1 | +3 de força. |
| Ratatoskr | comum | 5 | Provoca 1 | 1 | A outra perde 2. |
| O Drakkar | comum | 3 | Arrancada 3 | 1 | Vence os empates. |
| Mjölnir | única | 5 | Martelo 3 | 2 | **Cabo Curto, Braço Longo.** A outra perde 3. |

## Astecas

| a tabuleta | raridade | força | o poder | acesa: chamas | o que a chama soma |
|---|---|---|---|---|---|
| Quetzalcóatl | única | 8 | Renasce | 3 | **A Promessa da Volta.** Cala o poder da outra, não a chama; se vencer, +2 de glória. |
| Huitzilopochtli | lendária | 6 | Tesouro 1 | 3 | **Nasceu Armado.** A outra perde 3; você ganha uma chama. |
| Tláloc | lendária | 6 | Maré | 3 | **Os Quatro Jarros.** A outra perde 2; apaga a outra; se já está apagada, o outro perde uma chama. |
| Tezcatlipoca | lendária | 1 | Trapaça | 2 | **O Avesso de Cada Um.** Na próxima rodada, o outro mostra primeiro; a próxima do outro perde 2. |
| Coatlicue | rara | 4 | Égide | 2 | **A Saia de Serpentes.** A mais fraca da sua mão vai ao fogo: esta soma a força dela; se não vencer, volta à mão, se couber. |
| Tonatiuh | rara | 5 | Visão | 2 | **O Sol Pede.** A mais fraca da sua mão vai ao fogo: esta soma a força dela; você ganha uma chama. |
| Mictlantecuhtli | rara | 5 | Devora | 2 | **A Casa dos Ossos.** +1 por tabuleta no seu submundo (até +4). |
| Xipe Tótec | rara | 4 | Sacrifício | 1 | **A Pele Nova.** Se não vencer, volta à mão, se couber. |
| Guerreiro-Águia | incomum | 4 | Bando 2 | 2 | A outra perde 3. |
| Guerreiro-Jaguar | incomum | 4 | Bando 2 | 1 | +3 se você perdeu a rodada anterior. |
| Xochiquétzal | incomum | 5 | Mensageiro 2 | 1 | +3 de força. |
| Ahuízotl | incomum | 4 | Golpe 2 | 1 | A outra perde mais 2. |
| Cipactli | incomum | 5 | só a força | 2 | +1 por tabuleta no seu submundo (até +4). |
| Chalchiuhtlicue | incomum | 3 | Pesagem 2 | 1 | +2 de força; compre uma tabuleta. |
| Xiuhcóatl | comum | 5 | Golpe 1 | 1 | A outra perde mais 2. |
| Guerreiro | comum | 3 | Bando 1 | 1 | A mais fraca da sua mão vai ao fogo: esta soma a força dela. |
| Xólotl | comum | 4 | Renasce | 1 | +4 de força. |
| O Sacerdote | comum | 3 | Sacrifício | 1 | Você ganha 2 chamas. |
| O Fogo Novo | comum | 3 | Sinal 3 | 1 | +4 de força; a sua próxima acende de graça. |
| O Eclipse | comum | 3 | Maldição 2 | 1 | A outra perde 2; apaga a outra; se já está apagada, o outro perde uma chama. |
| Mixcóatl | lendária | 6 | Caçada 1 | 2 | **A Estrada Branca.** A outra perde 2; compre uma tabuleta. |
| Coyolxauhqui | rara | 5 | Desafio 3 | 2 | **A Lua dos Guizos.** +2 de força; se não vencer, volta à mão, se couber. |
| Itzpapálotl | rara | 4 | Golpe 3 | 2 | **Asas de Obsidiana.** A outra perde mais 2; se vencer, o outro perde 1 de glória. |
| Ehécatl | incomum | 4 | Vento | 2 | +4 de força. |
| Centéotl | incomum | 3 | Chama 1 | 1 | Compre 2 tabuletas. |
| O Jogador de Bola | incomum | 4 | Fúria 3 | 1 | Se vencer, +1 de glória. |
| O Quetzal | comum | 3 | Mensageiro 1 | 1 | A sua próxima tabuleta tem +2. |
| O Axolote | comum | 5 | Renasce | 1 | +2 de força; você ganha uma chama. |
| O Espelho Fumegante | única | 0 | Reflexo 1 | 2 | **Ninguém Está Olhando.** Apaga a outra; se já está apagada, o outro perde uma chama; se vencer, +1 de glória. |

## Primeiras Cidades

| a tabuleta | raridade | força | o poder | acesa: chamas | o que a chama soma |
|---|---|---|---|---|---|
| Gilgamesh | única | 8 | só a força | 3 | **A Muralha de Uruk.** Nada tira a força dela; se vencer, +2 de glória. |
| Tiamat | lendária | 6 | Golpe 2 | 3 | **Onze Monstros.** A outra perde mais 2; a próxima do outro perde 3. |
| Inanna | lendária | 6 | Renasce | 2 | **As Sete Portas.** +3 de força; a sua próxima tabuleta tem +2. |
| Enki | lendária | 1 | Trapaça | 2 | **As Águas Doces.** Compre uma tabuleta; a mais forte do seu submundo, até força 6, volta para a mão. |
| Marduk | rara | 4 | Golpe 2 | 3 | **A Rede e os Quatro Ventos.** A outra perde mais 2; apaga a outra; se já está apagada, o outro perde uma chama. |
| Shamash | rara | 5 | Visão | 2 | **O Juiz de Tudo.** +4 de força; vence os empates. |
| Ereshkigal | rara | 7 | Devora | 2 | **A Casa do Pó.** Cala o poder da outra, não a chama; a mais forte do seu submundo, até força 6, volta para a mão. |
| Enkidu | rara | 5 | Bando 2 | 2 | **O Que Veio do Mato.** +2 de força; se não vencer, volta à mão, se couber. |
| Humbaba | incomum | 6 | só a força | 2 | A outra perde 3. |
| Anzu | incomum | 4 | Furto | 1 | +4 de força. |
| O Touro do Céu | incomum | 4 | Fúria 3 | 2 | A outra perde 3. |
| Utnapishtim | incomum | 4 | Maré | 1 | +2 de força. |
| Nanna | incomum | 3 | Pesagem 2 | 1 | +2 de força; na próxima rodada, o outro mostra primeiro. |
| O Homem-Escorpião | incomum | 5 | Golpe 1 | 1 | A outra perde mais 2. |
| Lamassu | comum | 6 | só a força | 1 | Cala o poder da outra, não a chama. |
| Siduri | comum | 4 | Mensageiro 1 | 1 | +4 de força. |
| Lanceiro de Uruk | comum | 4 | Bando 1 | 1 | +3 de força. |
| A Serpente da Planta | comum | 4 | Renasce | 1 | +4 de força. |
| As Tábuas do Destino | comum | 4 | Sinal 3 | 1 | +4 de força; compre uma tabuleta. |
| O Dilúvio | comum | 5 | Maldição 2 | 1 | A outra perde 4. |
| A Senhora das Serpentes | lendária | 6 | Usurpa | 2 | **Uma em Cada Mão.** A outra perde 2; apaga a outra; se já está apagada, o outro perde uma chama. |
| Pazuzu | rara | 5 | Vento | 2 | **O Pior dos Ventos.** A outra perde 3; você ganha uma chama. |
| Talo | rara | 6 | Firme | 2 | **Três Voltas por Dia.** +2 de força; se perder, o outro leva 2 a menos. |
| Dumuzi | incomum | 4 | Renasce 1 | 1 | +3 de força. |
| O Sábio-Peixe | incomum | 3 | Fio 3 | 1 | Compre uma tabuleta. |
| Nisaba | incomum | 3 | Mensageiro 2 | 1 | A sua próxima tabuleta tem +2. |
| Urshanabi | comum | 3 | Guia 5 | 1 | Se não vencer, volta à mão, se couber. |
| O Zigurate | comum | 3 | Muralha 2 | 1 | +3 se a rodada vale 3 ou mais. |
| A Primeira Tabuleta | única | 5 | Primeira | 2 | **A Marca do Polegar.** +2 de força; compre uma tabuleta. |
