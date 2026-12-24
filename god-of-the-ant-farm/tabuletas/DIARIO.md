# Diário das Tabuletas

O que se decidiu, o que quebrou e por quê. O mais novo embaixo.

## O que se decidiu

- **A regra é uma fila de acontecimentos.** O `regra.js` resolve a rodada inteira de uma vez e devolve o que aconteceu, em ordem; a mesa só conta, uma coisa por vez. Por isso o que decide aparece sempre na ordem em que decidiu.
- **A vitória diz por quê em cinco palavras** («13 a 6: Quetzalcóatl levou a Coroa»). A causa é a rodada que passou alguém à frente pela última vez; se ninguém passou, a oferenda mais gorda de quem ganhou.
- **A lição é a primeira partida**, não um texto antes dela. A mesa é sempre a mesma; cada passo acende só o que se toca. Quem já sabe tem «Já sei jogar» na capa e debaixo do pergaminho. A página escrita fica em Ajustes, para quem prefere ler.
- **Uma lição, uma ideia por rodada**: 1 a força, 2 o poder, 3 os dois juntos, 4 a chama, 5 a conta em ordem, 6 o milagre, 7 a chama guardada para a última.
- **O segundo Jogar.** Escolher levanta a tabuleta e diz o que ela fará aqui; só o botão joga. Um toque errado nunca custa uma rodada.
- **A capa são tabuletas de verdade**, de pé no feltro da mesa em que se vai jogar. Cada uma só se levanta quando a sua pintura chegou: nenhuma aparece em branco.
- **A gentileza dos primeiros rivais** (`J.brando`). Medido: quem joga quase ao acaso ganhava 30 % das quatro primeiras mesas, e a campeã só 8 %. Um presente que começa com quatro derrotas não é um presente. Nas primeiras vitórias o rival às vezes joga uma qualquer; e quem perde seguidamente para o mesmo rival o encontra mais distraído. Hoje o novato ganha perto de 65 % da primeira mesa e 55 % das duas seguintes; quem pensa, de 72 a 95 %. Só na primeira roda e só na Jornada.
- **As pequenas são fotografias** (`arte/mini`). O Álbum mostrava cada tábua pintando-a na placa, uma por uma, com a cor e o relevo cheios: 29 tabuletas pediam 5 MB. As pequenas pesam uns 20 KB cada e aparecem na hora; as douradas continuam pintadas na hora.
- **Os relevos guardados em qualidade 66** (`oficina/aperta.py`): dez MB a menos, e a diferença não se acha nem com as duas lado a lado.
- **O brilho é do metal, não da tinta.** A luz batia na tinta como em plástico e lavava a pintura. A tinta agora quase não brilha; o ouro, sim.

## O que quebrou, e por quê

- **A tabuleta em branco na capa**: a tábua se levantava antes de a pintura chegar. Agora espera por ela.
- **O resultado premiava a tabuleta errada**: somava pela última jogada, e na rodada do destino a que decide é a do monte. A conta agora é a da mesa.
- **A lição prendia o dedo na pergunta do milagre**: a pergunta cobria o pergaminho e nada estava aceso. Os passos de pergunta apontam para o próprio botão dela.
- **«A glória dele» para a Tita**: a frase sem causa supunha um homem. Agora diz o nome.
- **Deitado, o título ficava por cima das tabuletas**: a coluna era a do PC. Deitado, o nome vai para cima e os botões para baixo.
- **Os sons nunca se adiantavam**: a página pedia `T.Som.prepara()` sem dizer quais e antes do primeiro toque, quando o navegador ainda não deixa. Pede-se agora o banco da mesa, logo depois do primeiro toque.
- **A fala do rival debaixo da fita do poder**, no celular: as duas moram no mesmo canto. Com a fita no ar, a fala espera.
- **As oferendas ganhas numa caixa preta**: a sombra que se pôs debaixo de cada uma, no altar, entrou também no retrato pequeno. O retrato tira a sombra.
- **A prova que parava o relógio da página**: parar o `requestAnimationFrame` inteiro travava as telas. As provas param só o relógio do jogo (`T.Cena.manual`).
- **As coisas dos milagres eram desenhos de luz por cima das pinturas** (o arco, o punho, a boca do lobo). Agora são peças com volume, sombra e o material do povo, e o arco e o lobo ficam atrás das duas tabuletas (`E.atras`).
- **A Maré tinha facetas**: a cara da água saía da inclinação de cada triângulo. Sai agora da própria conta da altura (`alt()`).
- **O Álbum mostrava só um «?»**: o vulto é o mito talhado raso, lido do mapa de altura da pintura; as alturas pequenas de cada povo vão numa folha só, para o Álbum não baixar as pinturas inteiras.
- **No mapa, as paradas eram botões sobre lugar nenhum**: cada uma tem a sua miniatura, o dia vai até onde se chegou, e a noite cobre o que falta.
- A tabuleta do prêmio, na placa do mapa, nunca se pintava (o `innerHTML` da placa não chamava o `A.liga`): ficava um quadrado escuro. Todo HTML com `A.peq` precisa do `A.liga` logo a seguir.
- O «bloco de gelo» do golpe nórdico era o machado visto de topo: a lâmina entra agora enviesada (`DEITA`, em `js/efeitos-poderes.js`), com o fio polido e o laço de ouro.
- As três arcas eram a mesma madeira com outra tinta: a de bronze e a de ouro são folheadas; as pedras da asteca, da egípcia e da das Primeiras Cidades são postas uma a uma (uma cor por vértice borrava uma na outra), e as rosetas são de marfim em relevo.

## O que se mediu

- Uma partida: 178 a 185 segundos de mesa sem contar o tempo de pensar; perto de 16 por rodada (a rodada abre em 2,6, a virada 2,6, o duelo 2,8, cada poder 0,8, levar 1,6, comprar 1 a 1,5; um milagre ou uma dobra, 2,6; o destino final, 8,5). Com o tempo de pensar, uns quatro minutos.
- A lição: perto de 160 segundos.
- A liderança troca de mãos 1,1 vez por partida; 39 % de quem estava atrás na quarta rodada vira; a última rodada decide 28 %.

## Depois dos quatro críticos (24/12)

- **A partida guarda-se a cada lance**, como lances e não como fotografia: é pouca coisa, não envelhece com o desenho, e a regra a refaz. Quem fecha a página, troca de versão ou é interrompido encontra «Voltar à mesa de Tita, 3.ª rodada, 0 a 2» na capa.
- **O prêmio entra no guardado antes da festa.** A regra diz o fim, o prêmio é escrito, e só depois as moedas voam: quem fecha no meio do louro não perde nada, e ao voltar vê o que ganhou.
- **O nó paga.** Dobrar não dobrava nada que se visse. Agora dobra o pó e as contas, e quem perde não paga. O rival quase não foge: uma vitória por abandono na terceira rodada era a pior das vitórias.
- **A lição ganha-se com a chama.** A sétima rodada ensinava a dobrar; ensina agora a acender a última, porque quem começa chega ao fim com o braseiro cheio e não percebe por que perdeu. A derrota diz a mesma coisa, medida: «Sobraram 5 chamas no seu braseiro».
- **Uma mensagem de cada vez**, sempre no mesmo lugar: a frase espera que o grande acabe (`M.diz`), e o poder que já se vê no número não ganha frase.
- **As costas são do baralho, não da tabuleta.** Uma de fora entregava-se de costas; e a lição, com tabuletas de seis povos, trazia da rede seis versos que ninguém via.
- **A cena espera pela placa.** O primeiro quadro fazia sozinho todos os sombreadores e todas as figuras: um bocado só, de dezenas de segundos na máquina de provas. A cena fica parada até as figuras irem uma a uma, e a barra anda com elas.
- **O altar vazio na primeira partida**: a qualidade baixava sozinha no meio da rodada e as medidas novas apagavam o que as letras tinham posto nas antigas. Se a tela não mudou de tamanho, ficam as de antes.
- **A partida que não começava**: entregar com uma pergunta aberta deixava-a viva por baixo, a comer os toques da mesa seguinte. A pergunta é da partida que a fez (`M.vez`), e sair responde-lhe que não.
- **A arca que não abria.** A folha «A luz apagou» tinha a classe `escuro`, que já era o fundo da tela da arca: ele subiu por cima dela e comeu os toques. Chama-se `luz-fora`. Quem o apanhou foi `qa/partida.js`: uma folha nova por cima de tudo pede a partida inteira pelo dedo, não só a sua foto.
- **A escolhida estava em dois sítios.** Para a regra, a tabuleta escolhida fica na mão até se revelar; a mesa retomada punha-a no altar e também na mão. A `mesa-volta` corta agora com uma já escolhida, a sua e a dele.
