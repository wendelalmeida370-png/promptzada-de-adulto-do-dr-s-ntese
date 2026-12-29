# O que este mundo já sabe contar

Esta é a despensa do [`missoes-caderno.md`](missoes-caderno.md): os fatos com drama que o jogo já guarda, quem está neles, por quanto tempo e onde se lê. Uma missão boa nasce de um fato destes, com gente que existe, e a verdade dela sai do que aconteceu.

O bandido com a cabeça a prêmio é só um exemplo de porta. Uma história pode começar na taverna, no porto, no mercado, no quadro da cidade, numa batida na porta, numa coisa vista na rua, num túmulo aberto, numa prece, ou no que o próprio jogador fez ontem.

## Como ler

- **Um dia do mundo é um ano na vida de uma pessoa.** «Ano 42» é o dia 42.
- **Os números vêm de dois mundos prontos**, lidos sem mexer em nada: **metropole** (ano 57, 762 vivos, 87 mortos ainda lembrados, 19 cidades, 6 povos) e **anos500** (ano 501, 1.067 vivos, 1.539 mortos lembrados, só 2 povos de pé: o Clã de Hrafn e a Casa de Amon).
- **anos500 nasceu antes da sociedade existir no jogo.** Por isso traz zero em laços, marcas, fama e boatos (na tabela: «sem medida»). Não quer dizer que essas coisas sejam raras. A fonte certa para elas é metropole.
- `S` é o mundo salvo; `v` é uma pessoa; `f`, um povo; `set`, uma cidade. O número depois do `#` é a pessoa exata: há muitos nomes repetidos, e uma missão nunca deve se guiar só pelo nome.
- **«Quanto lembra» importa muito.** Um fato que dura 30 anos pede missão logo; um que está na biografia espera pelo bisneto.
- **O que os números não dizem:** contei o que ficou guardado no dia da fotografia. Listas com teto (os crimes, o livro das moedas) mostram só o fim da fila.

---

# 1. Os fatos, por família

## 1.1 A morte e quem a causou

| O fato, em palavras simples | Quem está nele | Quanto o mundo lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Alguém morreu, e sabe-se de quê, onde e quem viu | o morto; quem matou, se houve; quem viu (`w`); quem sabe quem foi (`kn`) | 30 anos; mais, se uma história ou uma guerra ainda aponta para ele | `js/stories.js`, `S.saga.facts`, tipo `morte` | metropole 61 · anos500 365 |
| Alguém foi morto **por uma pessoa com nome** | os dois, e a família dos dois | igual | o mesmo fato, campo `b` | metropole 34 · anos500 19 |
| **Alguém matou gente da própria família** (irmão, cônjuge, sogra) | os dois; os filhos dos dois | igual | cruzar `a` e `b` com `v.mother`, `v.father`, `v.partner` | metropole **9 dos 34** · anos500 0 dos 19 |
| Alguém vive **na mesma cidade** de quem matou um seu | o enlutado e o autor, vivos, vizinhos | a marca «matou» gasta-se um pouco por ano, mais devagar em quem guarda rancor | `js/soc-lacos.js`, `v.marcas`, tipo `matou` (quem fez, e o morto no último campo) | metropole 84 pessoas · anos500 sem medida |
| Alguém perdeu pai, mãe, filho ou companheiro | quem ficou; o nome de quem se foi | a vida inteira de quem ficou, e depois junto com o morto lembrado | `js/life.js`, `v.bio`, código `lost` | metropole 464 · anos500 4.781 |
| Alguém ficou viúvo e ainda está de luto | o viúvo; o morto | enquanto não casar de novo; o luto forte dura um dia e meio | `v.widow`, `v.mourn` | viúvos: metropole 17 · anos500 61 |
| Alguém velou o túmulo de quem governava | quem velou; o rei morto; a caverna | biografia | `v.bio`, `note` «Velou o túmulo real» | metropole 17 · anos500 1 |
| Corpos ficaram sem enterro, e a doença veio deles | a cidade; os doentes | uma linha da crônica | `S.history` | metropole 3 nos últimos cinco anos · anos500 1 nos últimos dez |
| Alguém carrega no corpo o que a guerra levou (um braço, uma perna) | ele; o lugar onde foi | a vida inteira | `v.lost`; `v.bio`, `limb` | vivos: metropole 27 · anos500 26 |

## 1.2 O crime e a lei

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Alguém entrou de noite numa casa e levou moedas (até 6) | o ladrão; a casa; quem viu; o guarda | **só os 60 últimos crimes do mundo**; a biografia do preso guarda para sempre | `js/crime.js`, `S.crimes`; `v.thefts`, `v.caught` | metropole 6 · anos500 60 (a lista cheia) |
| O furto foi por fome, por hábito ou por ser pobre entre ricos | o ladrão | não se guarda: lê-se no dia, pela bolsa, pela casa e pelo celeiro | `js/crime.js`, a conta da vontade | — |
| Alguém bateu em alguém no meio da rua | quem bateu; quem apanhou; até 33 pessoas olhando | 60 últimos; a marca «bateu» e a fama de agressor ficam mais | `S.crimes`, tipo `agressao` | metropole 43 · anos500 0 na lista |
| A mesma pessoa voltou a fazer a mesma coisa | o reincidente; a vítima, muitas vezes a mesma | enquanto couber nos 60 | contar `thief` em `S.crimes` | metropole 11 pessoas · anos500 13 |
| O guarda pegou, mas **não havia cela livre**: só a devolução | guarda, culpado, vítima que vê o culpado solto | 60 últimos | `S.crimes`, campo `how` | metropole quase todos |
| O crime **prescreveu**, ou o culpado fugiu | o culpado; a vítima | 60 últimos | `S.crimes`, `st` | metropole 0 · anos500 3 fugiram, 4 abertos |
| Alguém viu um crime e ainda não contou | a testemunha; o culpado | poucos instantes | `v.saw` | 0 na hora da fotografia |
| Condenaram alguém à morte, com um motivo dito em voz alta | os condenados; quem governa; o carrasco | 30 anos | fatos `sentenca` e `executado` (`js/justice.js`) | sentenças: metropole 9 · anos500 6 |
| **O povo deu vivas ou vaiou** no cadafalso | os condenados e a praça | 30 anos | fato `executado`, campos `cheer` e `boo` | metropole, 6 execuções: 121 vivas, **uma** vaia · anos500, 1: 28 vivas |
| Alguém cortou as cordas e tirou o condenado da praça | quem salvou; o salvo; quem ficou segurando os guardas | 30 anos no fato; a vida toda na biografia dos dois | fato `resgatado`; `v.bio` | metropole 2 · anos500 4 |

## 1.3 O poder: pedir, ouvir não, levantar-se

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Um grupo foi à porta de quem governa pedir (pão, soldo, menos imposto, paz) | quem falou pelo grupo; quem governa | biografia de quem falou | `js/polity.js`; `v.bio`, `note` «Levou o povo até…» | metropole 24 · anos500 4 |
| **O governante disse não**, ou mandou prender quem pediu | os dois | o grupo guarda a mágoa por um tempo; o fato, 30 anos | `f.pet`, `q.refused`, `f.grpHurt`; fato `peticao-resposta` | metropole 1 fato |
| O povo tomou a praça com tochas | quem levantou; até 25 vozes; a guarda | o motim só existe enquanto arde; depois, um fato e uma linha | `js/riots.js`, `S.riots`; fato `motim-fim` | metropole 1 fato, e 10 motins ainda contados de boca · anos500 1 |
| Alguém tomou o trono à força, ou foi posto nele | o que caiu; o que subiu; os cúmplices | biografia (`ruler`, `kill`); as cidades lembram por muito tempo | fatos `coroa`, `trama`; `f.memoria` | coroas: metropole 2 · anos500 1 |
| O governante ganhou um apelido do povo («a Sanguinária», «o Breve») | ele | enquanto for lembrado | `v.ep` | metropole 18 · anos500 35 |
| Uma família saiu do palácio porque agora outro governa | a família inteira | biografia | `v.bio`, `note` «Deixou o…» e «Foi morar no…» | metropole 1 · anos500 463 linhas (entradas e saídas) |
| O Estado tomou o negócio ou o cofre de alguém | o dono; os guardas | 30 anos; biografia se virar história | fato `estatizacao` | metropole 1 |
| Quem trabalha para o povo não recebeu o salário | o credor; quem governa | até ser pago | `v.unpaid` | metropole 19 pessoas |
| Um povo inteiro repete um acontecimento de outro povo, já aumentado | os dois povos | os fortes não se apagam; cabem oito | `js/soc-fama.js`, `f.memoria`, com as palavras ditas | metropole: 6 povos, de 1 a 6 memórias cada |

## 1.4 O segredo e a suspeita

As ordens que se encontram de noite já existem no mundo. **Atenção ao lugar-comum:** o drama não é o porão nem o capuz. É quem viu e tem um irmão lá dentro, quem foi acusado de uma coisa que não existe, quem dorme ao lado e não sabe.

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Alguém viu uma reunião escondida | a testemunha; a ordem | 30 anos | fato `testemunha`; `js/secrets.js` | metropole 59 · anos500 26 |
| Compraram o silêncio de quem viu, com um saco de moedas na porta | a testemunha; a ordem | uma linha da crônica, sem dizer quem deixou | `S.history` | metropole 5 em cinco anos · anos500 2 em dez |
| Em vez de calar a testemunha, chamaram-na para dentro | a testemunha | biografia | `v.bio`; fato `iniciacao` | metropole 1 · anos500 1 |
| Alguém jurou lealdade em segredo | ele; o mestre | biografia, e a lista de membros | `S.secrets.socs[].members`; `v.secret` | juramentos: metropole 86 · anos500 283 |
| **Marido e mulher em ordens rivais** | os dois | enquanto viverem | cruzar `v.partner` com os membros | metropole 6 casais; em outros 25, só um dos dois tem segredo |
| **Inventaram uma ordem e puseram um inocente nela** | o acusado; quem inventou, com nome | os 40 últimos rumores | `S.secrets.rumors`, `t:false`, `accused`, `by` | metropole 5 acusações contra 3 inocentes · anos500 16 (sem dizer quem inventou) |
| Mandaram alguém investigar, e ele voltou com nomes ou de mãos vazias | o investigador; quem mandou; quem denunciou | 30 anos | fatos `inquerito` e `exposto` | metropole 8 e 1 · anos500 8 e 2 |

## 1.5 Entre duas pessoas

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Gostar, confiar, respeitar, desejar: o que um sente pelo outro (e nem sempre é igual de volta) | os dois | gasta-se aos poucos; o de quase estranhos some em uns 15 anos | `js/soc-lacos.js`, `v.lacos` (até 16 por pessoa) | metropole 5.534 laços · anos500 sem medida |
| Emprestou 4 moedas a alguém | quem emprestou; quem deve | **não se apaga** até pagar ou romper; o prazo é de 12 anos | `v.marcas`, `emprestou` e `deve` | metropole 12 e 13 (a décima terceira é fiado de taverna) |
| A dívida mais antiga ainda aberta é entre mãe e filha | Nefertiti e Meresankh, de Karnak, desde o ano 46 | igual | igual | uma |
| Pagou o que devia | os dois | a marca fica | `v.marcas`, `pagou` | metropole 6 |
| Não pagou, e ganhou nome de caloteiro | os dois; a cidade | marca e fama | `v.marcas`, `traiu`; `v.fama` | metropole 1 |
| Num dia de fome, alguém deu de comer a alguém | quem deu; quem comeu | marca «ajudou» e uma linha na biografia | `js/soc-vida.js` | o código existe; 0 nas duas fotografias |
| Insultou, humilhou, bateu, roubou | os dois | gasta-se de 4 a 13% por ano | `v.marcas` | metropole: insultou 20, humilhou 1, bateu 26, roubou 12 |
| Um acerto de contas acabou em paz, em grito, em soco, ou, raro, em morte | os dois; quem passava | marca, crime e biografia | `js/soc-vida.js` | dentro das agressões |
| As famílias arranjaram o casamento | o casal; quem arranjou | biografia dos dois | `v.bio`, `note` «arranjado pelas famílias» | metropole 134 linhas · anos500 0 |
| Um órfão passou a ser criado por alguém | a criança; quem criou | enquanto criança; a biografia dos dois, sempre | `js/soc-tutela.js`, `v.tutor` | metropole 1 par |
| Alguém tem fama numa cidade, boa ou má | ele; a cidade | até 4 cidades por pessoa | `js/soc-fama.js`, `v.fama` | metropole 57 pessoas (26 agressores, 14 governantes, 6 valentes, 2 ladrões) |

## 1.6 O que corre de boca em boca

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Um boato existe, com dono, vítima e cidade onde nasceu | o assunto; quem levou para cada cidade | até 90 anos, 120 boatos no máximo | `js/soc-boatos.js`, `S.boatos.list` | metropole 120 guardados, de 219 nascidos |
| O boato chegou **aumentado** | quem levou | com o boato, cidade por cidade | bits da versão em `at` | metropole 41 |
| Inventaram um motivo (ciúme, dívida, amor, mando de alguém) | o acusado | igual | `mp` do boato | metropole 18 |
| **Quem viu desmentiu**, e a cidade continuou a repetir | a testemunha | igual | bit de desmentido | metropole 20 |
| Trocaram o culpado por alguém de má fama | o inocente | igual, até um julgamento corrigir | bit de troca | o código existe; 0 nas fotografias |
| Uma pessoa sabe de um caso pelo nome: viu, soube, ouviu, ou é boato | cada um sabe do seu jeito | até 12 fatos e 6 boatos por pessoa | `S.saga.know`; `v.sabe` | fatos: metropole 254 pessoas · anos500 888 |
| Um caso antigo contado a uma criança, por alguém que tem nome | quem contou; quem ouviu; o caso | biografia (das primeiras a sair quando enche) | `v.bio`, `story` e `told` | metropole 391 e 70 · anos500 2.646 e 615 |

## 1.7 A guerra e quem ela leva

Daqui para baixo, a regra da casa: o cativeiro aparece como violência e perda, e o centro é o caminho de volta. Nunca é prêmio.

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Uma guerra teve causa, dono e fim | os povos; quem declarou | enquanto a guerra apontar para ela | `js/wars.js`; fatos `guerra`, `paz`, `fim-guerra` | metropole 1 · anos500 7 |
| Alguém foi chamado para a tropa | ele; quem ficou em casa | biografia | `v.bio`, `mustered`; fato `convocacao` | metropole 13 · anos500 4 |
| Alguém foi levado cativo, e sabe-se de que casa saiu | o cativo; quem ficou esperando | biografia dos dois lados | `js/war.js`, `v.captive`; `v.bio`, `captive` | metropole 2 · anos500 12 |
| **O cativo voltou para casa** | ele; quem esperou | biografia | `v.bio`, `freed`; fatos `fuga`, `liberdade` | metropole 2 · anos500 6 |
| Alguém defendeu a cidade, comandou, voltou veterano | ele | biografia | `defend`, `command`, `veteran` | metropole 9, 4 e 9 · anos500 21, 5 e 15 |
| Alguém tirou uma vida em combate | os dois | biografia de quem matou | `v.bio`, `kill` | metropole 16 · anos500 21 |
| Cercaram uma caravana e o condutor escapou de mãos vazias | o condutor; os dois povos | uma linha da crônica | `js/trade.js`, `S.history` | metropole 3 linhas em cinco anos |

## 1.8 O mar

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Uma viagem saiu, com capitão, quem pagou, e um diário | a tripulação inteira; quem ficou no cais | a viagem fica guardada | `js/expeditions.js`, `S.exps` | metropole 24 · anos500 90 |
| Alguém embarcou, e voltou um ano depois | ele; a família | biografia | `voyage`, `seaHome` | metropole 103 e 107 · anos500 2.699 e 2.620 |
| **O mar levou uma pessoa do convés, e o diário tem o nome dela** | a pessoa; o capitão; quem esperava | com a viagem | `S.exps[].lost` e o diário | metropole 0 · anos500 4 (Sigrid 428, Halfdan 432, Djoser 455, Runa 489) |
| Voltou sem nada nas mãos, e o filho estava no cais | os dois | biografia e história | história `horizonte` | metropole 4 · anos500 9 |
| Jurou ter visto terra, e riram dele | ele | biografia | `v.bio`, `sawLand` | o código existe; 0 nas fotografias |
| Voltou depois de dado por morto | ele; quem já tinha refeito a vida | biografia | `js/expeditions.js`, `S.castaways` | o código existe; 0 nas fotografias |
| Um navio foi ao fundo, com causa e contagem de perdidos | o navio; quantos (sem nomes) | até 70 naufrágios | `js/naval.js`, `S.wrecks` | 0 nas fotografias |

## 1.9 Cavernas, túmulos e quem se esconde

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Um governante foi enterrado com ouro numa caverna | ele; o povo que desceu com tochas | para sempre | `js/caves.js`, `S.ug.caves[].tombs` | metropole 13 · anos500 21 |
| **O túmulo foi saqueado** | o morto; a família; os bandidos | só o dia | `tombs[].robbed` | metropole 4 · anos500 **15 dos 21** |
| Alguém pintou na pedra um acontecimento «para ninguém esquecer» | quem pintou; o caso | a pintura desbota devagar; 40 por caverna | `paintings` | metropole 118 · anos500 212 |
| Alguém virou a voz de uma caverna, e disse coisas que se cumpriram ou não | o oráculo; quem subiu para ouvir | profecias com prazo e resultado | `oracle` | metropole 6 pessoas, 137 consultas · anos500 14 e 489 |
| Um bando vive numa caverna, com chefe, nome e lista do que levou | os bandidos; as vítimas; quem os caça | enquanto o bando existir | `bandits` (`raids`, `victims`, `loot`) | metropole: os Lobos da Caverna dos Ancestrais, a Irmandade da Lapa dos Mil Olhos, os Sem-Rei · anos500: 2 bandos |
| Alguém achou uma coisa antiga no fundo | quem achou; a coisa | biografia | `v.bio`, `note` «Achou…» | metropole 21 · anos500 102 (contam também achados de praia) |

## 1.10 A casa

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Alguém herdou a casa de um morto | os dois | biografia | `js/act-casa.js`; «Herdou a casa de…» | metropole 52 · anos500 989 |
| Uma família alugou um teto, com preço e nome do dono | as duas famílias | biografia | «Alugou…» | metropole 36 · anos500 90 |
| Venderam a casa porque o bairro ficou caro demais | a família | biografia | «Vendeu a casa…» | metropole 8 · anos500 131 |
| **Sem teto e sem o preço de uma casa, levantaram uma com as mãos** | a família | biografia | «com as próprias mãos» | metropole 28 · anos500 19 |
| Não pagaram o aluguel, e a casa passou ao povo | inquilino e dono | biografia dos dois | «não pagava o aluguel» | o código existe; 0 nas fotografias |
| Alguém mora na rua, e sabe-se por quê | ele | enquanto durar | `js/social.js`, `v.rua`, `v.ruaWhy` | metropole 0 · anos500 28 |

## 1.11 As moedas

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Toda moeda e todo pão que mudou de mão, com origem, destino e motivo | os dois lados | **só os 400 últimos movimentos: coisa de horas** | `js/economy.js`, `S.ledger` | metropole guardou 400 de 63.474 · anos500, 400 de 1.056.125 |
| Uma família abriu banca no mercado, e o caderno diz quantos fregueses saíram sem comprar | o dono; os fregueses, sem nome | dez anos de resumo | `js/act-negocio.js`, `S.biz[].hist` | metropole 13 bancas · anos500 23 |
| Abriu uma rota e fez da família uma casa de mercadores | o mercador; as cidades | história e biografia | história `caravana`; fato `rota` | metropole 3 · anos500 0 |
| Num beco surgiu venda sem imposto, e alguém foi pego com ela | quem vende; quem flagrou | uma linha da crônica | `S.history` | metropole 4 linhas em cinco anos |
| Comprou fiado, e fechou devendo | o dono da banca; o armazém do povo | uma linha na biografia | `js/act-negocio.js` | o código existe; 0 nas fotografias |

## 1.12 A noite na taverna

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Acusaram alguém de roubar no jogo de dados, e a mesa virou briga | os dois | marcas de «roubou» e «humilhou»; uma linha | `v.marcas`; `S.history` | metropole 1 (Liv e Snorri, de Hedeby, ano 52) |
| Jogaram as Tabuletas: quantas vezes, quanto se apostou, quantos trapacearam e foram pegos | **só números, nenhum nome** | para sempre, como soma | `js/cartas-mesa.js`, `S.cartas.n` | metropole 59 jogos, 3 trapaças, 3 pegas |
| Bebeu fiado, e quem serve não esqueceu | o freguês; quem está no balcão | até pagar; quem não paga é marcado por isso | `js/act-taverna.js:1802`, marca `deve` | metropole 1 (Egil deve 0,80 a Brynhild, em Hedeby, desde o ano 54) |
| Bebeu demais e acordou mal | ele; quem o levou para casa | horas | `js/embriaguez.js`, `v.ebrio`, `v.ressaca` | passa depressa demais para contar |
| Alguém brindou ao morto da casa | a mesa | nada fica | `js/act-taverna.js` | ver a parte 2 |

## 1.13 Os bichos

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Este cão é daquela pessoa | os dois | enquanto viverem | `js/pets.js`, `a.owner` | metropole 65 cães · anos500 102 |
| O dono morreu, e o cão ficou com alguém da mesma casa | o cão; o morto; quem ficou | a troca não fica escrita | `js/pets.js` | ver a parte 2 |
| Viram uma fera de cor rara, e alguém foi atrás | quem viu; quem caçou | 30 anos | fatos `fera-rara`, `pele-rara`, `fera-morta` | raras: metropole 22 · anos500 6 |
| A última de uma espécie morreu | ninguém em particular | uma linha | `S.history` | metropole 9 espécies em cinco anos, contadas só as da crônica |
| Há um ninho, e alguém decidiu guardar ou roubar | quem achou | 30 anos | fato `ninho` | metropole 10 · anos500 3 |

## 1.14 A fé, a prece e o desastre

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| Uma cidade pediu chuva, cura, paz ou proteção | **a cidade**, nunca uma pessoa; uma prece por vez no mundo inteiro | até responder ou vencer | `js/events.js`, `S.prayer` | uma ou nenhuma |
| **Pediram, e ninguém respondeu** | a cidade; a devoção cai | uma linha | `S.history` | metropole 1 em cinco anos · anos500 4 em dez |
| Alguém não acredita em mais nada, ou acredita acima de tudo | ele | a vida toda, mudando | `v.devotion` | quase zero: metropole 175 · anos500 147. Muito alta: 7 e 12 |
| Um deus viveu dentro de alguém por uns dias, e deixou atos feitos | a pessoa | uma linha com a soma dos atos | `v.bio`, `god`; `js/possess.js` | só existe com jogador |
| Adoeceu na peste e está vivo | ele; a cidade | biografia | `v.bio`, `plague` | metropole 22 · anos500 40 |

## 1.15 A biografia, a crônica e as histórias

| O fato | Quem está nele | Quanto lembra | Onde se lê | Quantas vezes |
|---|---|---|---|---|
| A vida de cada um, em até 18 linhas; as pequenas saem primeiro | todos | a vida, e depois enquanto o morto for lembrado | `js/life.js`, `v.bio`, `S.dead` | todos os vivos |
| Alguém pediu companhia para uma coisa difícil, e ouviu sim ou não, com a razão | os dois | no capítulo da história | `js/story-party.js` | em quase toda história de grupo |
| **Alguém jurou, e a vida cobrou antes dele** | quem jurou; o alvo, morto na cama | biografia | história `vinganca` | metropole 2 de 2 · anos500 2 de 2. Nas quatro, a morte chegou antes |
| Uma história terminou (bem, mal, interrompida, esquecida) | o elenco | as 48 últimas | `S.saga.stories` | metropole 31 fechadas · anos500 48 |
| O que cada um já viu na vida: o mar, a neve, uma caverna, um lago | cada pessoa | a vida toda | `v.seen`, `js/story-world.js` | todos |
| A crônica do mundo | tudo | 700 linhas: cinco anos em metropole, dez em anos500 | `S.history` | sempre cheia |

---

# 2. O que acontece e ninguém anota

O jogo **grita 95 tipos de aviso**, e o caderno das histórias só escuta 61. Os outros 34 se perdem no ar. Entre eles há drama puro: a petição, a prisão, quem perdeu a eleição, os que fugiram da guerra, o que o deus fez no corpo emprestado. Para esses o aviso já existe, e basta alguém escutar (`js/stories.js`, onde moram os ouvintes `OBS`).

**A. O aviso já existe, falta quem escute**

| O que se perde | Onde escrever |
|---|---|
| Quem prendeu quem. O guarda e o preso se cruzam para sempre, e só o crime lembra | aviso `arrest`, de `js/crime.js:322` → `js/stories.js` |
| Quem **perdeu** a eleição, e por quantos votos. Em Argos, Níobe empatou duas vezes (14 a 14 e 15 a 15) e não levou | aviso `election`, de `js/polity.js:589` → `js/stories.js` |
| A petição no dia em que foi feita: quem estava atrás de quem falou | aviso `petition`, de `js/polity.js:445` → `js/stories.js` |
| Os que fugiram da cidade antes do exército: só se guarda quantos | aviso `refugees`, de `js/wars.js:1074`; pôr os nomes, e uma linha na biografia |
| O que o deus fez com o corpo emprestado, e o dia em que foi embora | avisos `avatarDeed` (`js/interact.js:158`) e `avatarEnd` (`js/possess.js:153`) → `js/stories.js` |
| O comandante que caiu; a cidade tomada; a cidade que se levantou e se libertou | avisos `commanderKilled`, `cityFell`, `cityRose`, de `js/wars.js` → `js/stories.js` |
| A verdade de uma viagem que ninguém em casa ficou sabendo | aviso `expLostTruth`, de `js/expeditions.js` → `js/stories.js` |

**B. Ninguém avisa**

| O que se perde | Onde escrever |
|---|---|
| **Quem achou o corpo, e quem carregou o morto.** Alguém larga o que faz e leva o corpo; o mundo só soma um enterro | `js/carnage.js`, no fim do afazer `corpse` |
| Quem viu e **calou por amor**. O jogo já decide que parente e amigo calam, e joga a decisão fora | `js/soc-vida.js`, `C.denuncia` → uma marca «calou por» em `v.marcas` |
| Uma morte dentro de um motim **não vira crime**. A lista de crimes de metropole não tem nenhum homicídio, e três pessoas mortas por parentes caíram assim | `js/riots.js` e `js/war.js` → `Cr.assault`, ou um fato com o motim como causa |
| O túmulo saqueado guarda o dia, e não **quem** entrou nem o que foi feito da máscara | `js/caves.js:1113`, junto de `tb.robbed` |
| **A promessa.** A marca `prometeu` está prevista e nenhum lugar a escreve | `js/soc-verbos.js`, e as histórias de juramento em `js/story-lib.js` |
| A recusa. Um pedido de casamento negado some em uns quatro anos; a marca `recusou` está prevista e ninguém escreve | `js/soc-lacos.js` |
| Quem ensinou, quem consolou, quem denunciou, quem salvou: marcas previstas em `js/soc-lacos.js:189`, e não achei quem as escreva (o salvamento mexe na fama e no laço, mas a marca não fica) | `js/act-lar.js` (cuidar), `js/life.js` (aprender), `js/crime.js` (denunciar), `js/story-deeds.js` (salvar) |
| O casamento arranjado por cima de outro amor. O laço antigo está lá no dia, e ninguém compara | `js/soc-lacos.js`, na hora do arranjo |
| A criança que mudou de casa: quem a levou, com quem dormia antes | `js/soc-tutela.js` e `js/act-casa.js:865` |
| De quem era o pão. A marca diz quem deu, e não que era o último da casa | `js/soc-vida.js:211` |
| O pai que voltou de mãos vazias: a visita à casa vizinha não fica em lugar nenhum | `js/act-compras.js` e `js/act-lar.js` |
| Quem perdeu tudo nos dados, quem pagou a rodada (só a do corpo do deus deixa marca), **quem foi pego trapaceando**: só ficam somas | `js/cartas-mesa.js` (`S.cartas.n`), `js/act-taverna.js` |
| O brinde ao morto: quem levantou a caneca, quem não levantou | `js/act-taverna.js:1699` |
| Quem deixou o saco de moedas na porta, e o que a testemunha fez com ele | `js/secrets.js` |
| Os nomes de quem foi ao fundo e a carga do navio: o naufrágio guarda só a conta | `js/naval.js`, `S.wrecks` |
| Quem rezou. A prece é da cidade, sem uma voz | `js/events.js`, `S.prayer` |
| De quem era a casa ou o campo que o fogo do céu queimou | `js/miracles.js`, com o dono da casa |
| A corrente de donos de uma casa: cada herança está na biografia de alguém, e a casa não sabe | `js/act-casa.js`, no próprio prédio |
| O cão que trocou de dono porque o dele morreu, e quem o cão ainda procura | `js/pets.js:207` |
| O guarda que desistiu da busca e o que deixou a cela sem ninguém na noite da fuga | `js/crime.js` |
| Quem gritou vivas no cadafalso. Fica o número, e a pessoa ao lado podia ser parente | `js/justice.js`, no fato `executado` |
| Quem ouviu um pedido de ajuda e disse não. Fica no capítulo; os dois saem iguais | `js/story-party.js:101` → uma marca entre os dois |
| Quem inventou a acusação, nos mundos antigos: 16 inocentes sem acusador | `js/secrets.js`, `by` |

---

# 3. Dez histórias que aconteceram de verdade

Ninguém as escreveu. Estão nos dois mundos, com nome e número. O que está em *itálico* no fim é o que as pessoas não sabem, ou o que o mundo não prova que saibam: é ali que cabe o jogador.

### 1. Frida dorme melhor agora (anos500, Argos, 454 a 481)
Frida (#141970), pescadora, não conseguia dormir e saiu para andar. Viu gente de manto em volta de um fogo, no porão de um sobrado. Contou à governante, como manda a lei. Sete anos depois o inquérito chegou aos nomes, e um deles era Knut (#143157), caçador, **irmão dela**, da mesma mãe e do mesmo pai.
Knut foi condenado à fogueira. O filho dele, Gunnar, pediu ajuda para tirá-lo da praça, e Frida foi. Chegaram tarde. A praça deu 28 vivas e nenhuma vaia.
O mundo escreveu na biografia dela: «Por causa do que Frida viu, a Ordem foi descoberta. Frida dorme melhor agora.» No ano da condenação. Ela viveu mais vinte e morreu velha.
*O sobrinho sabia quem tinha contado, quando aceitou a ajuda dela? Nada no mundo diz que sim.*

### 2. A promessa sem ninguém para pagar (anos500, 462 a hoje)
Na noite seguinte à fogueira, Gunnar (#150909) voltou à praça vazia, desceu o corpo do pai e jurou. A mãe, também Frida (#144976), ferreira, começou a treinar com a lança. Quem mandou matar chamava-se Gunnar também (#143996), e morreu de velhice, na cama, em 481.
Um ano depois o filho gritou o nome do pai na praça, e 36 vozes gritaram com ele. Foi preso. A mãe, já velha, cortou as cordas dele no cadafalso de Hedeby, e os dois fugiram para a terra dos egípcios.
Em 495, o trono da Casa de Amon caiu nas mãos dele, por herança. Governou três anos. Hoje tem 60, é coletor em Mênfis e tem pouco mais de uma moeda na bolsa.
*Os quatro filhos de quem mandou queimar Knut estão vivos. O mundo não diz se algum deles soube quem era o estrangeiro no trono.*

### 3. As moedas na porta de Tlalli (metropole, Tenochtitlan, ano 8 a 12)
Tlalli (#2279) era mulher de quem governava, Tezcatl. Numa noite viu gente de capuz no porão do armazém. De manhã havia um saco de moedas na porta. Entendeu, e não falou mais daquela noite.
A gente do porão era da Liga do Selo Dourado. Ameyali (#2281), **filha dela**, tinha jurado à Liga no ano anterior. Quatro anos depois, Ameyali foi condenada por isso, com o próprio pai no trono.
Ao meio-dia, Tlalli foi à praça com o genro, Mazatl, e cortou as cordas da filha. Fugiram para Argos. Ameyali morreu velha, aos 68.
*Tlalli e Tezcatl eram, os dois, de outra ordem secreta. A filha não tem registro de saber. E o mundo não anota se Tlalli reconheceu alguém naquele porão.*

### 4. O homem que faz perguntas (metropole, Tenochtitlan, ano 34 a hoje)
Moctezuma (#4810), sacerdote, 52 anos, é quem mandam descobrir as coisas. No ano 34 seguiu os mantos no escuro e voltou com três nomes: Ocelotl, Itzcóatl e Izel. Itzcóatl era **seu sogro**. Izel, **sua cunhada**. Morreram os três no ano seguinte.
No ano 50 ele viu outra reunião; no 51 investigou de novo. Morreu Cuauhtémoc (#5588), taverneiro sem os dois braços, **irmão dele**. Quem mandou foi Nenetl (#4030), **irmã dos dois**. A praça deu 41 vivas.
Hoje a filha dele é casada com o filho de Cuauhtémoc. No ano 57 chamaram-no outra vez para perguntar.
*A mulher dele, Xochitl, foi presa por bater em quem assinou a morte do pai. O mundo não diz se ela sabe quem trouxe os nomes. E Nenetl, dois anos depois de matar o irmão por ter jurado em segredo, jurou em segredo a outra ordem.*

### 5. A casa nova de Eir (metropole, Hedeby, ano 54 a 56)
Halfdan (#9339), pescador, 36 anos, matou a rainha Ragnhild e tomou o trono. No ano seguinte, outro Halfdan (#12192), um pescador de 27 anos, contou que viu capuzes. O usurpador mandou queimar quatro pessoas de uma vez: Solveig, irmã da rainha morta; Gunnar, tio dele; Ragnar; e Runa (#4032), **mãe de Eir, a mulher dele**. Só duas pessoas deram vivas.
Eir (#10442) tem 32 anos, cinco filhos dele e, no registro do que sente por ele, só mágoa. No ano 56 mudaram-se para uma casa longa grande, paga à vista. Os irmãos dela batem nele na rua.
*Os quatro morreram por pertencer a uma ordem secreta. Halfdan pertence a outra, que o empurrou para o trono. O pai do rapaz que denunciou, Olaf, também é dela. Nem Eir nem o rapaz têm registro de saber.*

### 6. Seis moedas (metropole, Hedeby, ano 46 a hoje)
Ragnhild (#11160), construtora, foi pega roubando seis moedas de uma casa do Bairro da Feira. No ano seguinte houve motim em Hedeby, e Gudrun (#4031), guerreira, morreu pela mão dela. Gudrun era **mãe do marido dela**, Egil (#11132), cervejeiro. Três pessoas viram.
A lei anotou as seis moedas. A morte, não.
Eles continuam casados, na mesma casa, com meia moeda na bolsa. Tiveram mais quatro filhos depois disso; a última nasceu no ano passado. Ele guarda a marca «matou» com o nome dela. O irmão e o pai dele brigam com ela na rua, e ela é que aparece como vítima no papel.
*Ela voltou a roubar no ano 52, outra vez seis moedas. Ninguém anotou para quê. (Para os autores: casaram muito novos; o namoro deles não se conta.)*

### 7. A Bandeira de Khufu (metropole, Luxor, ano 51 a hoje)
«Agora tudo é da rainha», disseram os guardas, levando o cofre de Khufu (#3394), construtor, 58 anos. Ele não disse nada. No mesmo ano houve motim em Luxor, com ele à frente. Do lado do povo estava o irmão Kamose (#6010). Na guarda, com soldo, o irmão Seti (#5049).
Kamose matou Seti. Khufu viu. A viúva e três filhos de Seti também.
Sneferu (#11783), filho do morto, já bateu no tio duas vezes no meio da rua, em 53 e em 55. A lei manda devolver, e não há o que devolver. Sneferu é casado com Ankhesen, **filha de Khufu**.
No ano 54 Khufu pediu à filha que se juntasse à causa. Ela disse que não: tem filhos pequenos.
*Khufu e a mulher, Meritamon, são de ordens secretas rivais há mais de trinta anos. Ela aceitou marchar com ele: «aonde você for, eu vou». E o que Khufu diz a si mesmo sobre quem começou aquilo, ninguém anotou.*

### 8. A mesa de Marco (metropole, Alba Longa, ano 42 a hoje)
Públio mandou executar o próprio irmão, Tito, e a cunhada, Flávia. Marco (#11122), filho deles, viu da multidão e jurou. Treinou três anos batendo num tronco. Quando Públio caiu, foi diante de Agripina (#9135), irmã de Marco. «Marco não estava lá.»
Hoje Marco governa. A mulher dele é Lívia (#12157), guerreira, sem um braço, **filha de Públio**. Têm três filhos. Ela guarda a marca «matou» com o nome da cunhada, que mora na mesma cidade e criou o irmão mais novo deles.
A sogra, Antônia (#5057), viúva de Públio, já foi pega duas vezes batendo em Agripina, e espalhou que ela é dos «Filhos da Cinza».
*Os Filhos da Cinza não existem: Antônia inventou. Mas Antônia também guarda contra o marido morto a marca da execução de Flávia. (Para os autores: casaram muito novos; o namoro não se conta.)*

### 9. O que Ptahhotep inventou (metropole, Tebas, ano 46 a hoje)
Houve motim em Tebas, com Imhotep à frente. O filho dele, Seti (#9130), açougueiro, estava junto. Do outro lado estava Ankhesen (#10064), guerreira, 22 anos, **mulher de Seti**. Ela morreu, e foi pela mão dele. O pai e a mãe dela viram. No mesmo ano executaram Imhotep.
Ficou um filho pequeno, Amenhotep. Seti casou de novo, em casamento arranjado, e tem mais três.
O pai de Ankhesen, Ptahhotep (#5009), mora na mesma cidade. Em 52 bateu em Seti; em 54 foi Seti quem bateu nele. No meio disso, Ptahhotep fez correr que Seti pertence à Irmandade do Corvo, «a que faz chover sangue».
*A Irmandade do Corvo não existe. A cidade não sabe, e já se queimou gente por menos. Ptahhotep conta a mentira porque a verdade a lei nunca escreveu: a morte da filha não consta como crime.*

### 10. «Roubei uma vez» (anos500, Argos, 348 a 396)
Knut (#115890) foi preso seis vezes por roubar moedas: 348, 353, 360, 373, 378 e 385. Sempre seis moedas, sempre um ano de cela. Duas vezes foi a mesma casa. Doze pessoas o viram em 360; vinte, em 378, e entre elas **o filho ou a filha dele** (#124282), então com uns dezenove anos.
Entre uma prisão e outra foi marinheiro, tecelão e mercador. Casou, teve dois filhos, enterrou o pai, a mãe e a mulher. Morreu velho, aos 67, viúvo e em liberdade.
Em cada prisão o diário dele diz a mesma frase: «Roubei uma vez, e paguei na cela de Argos.» Uma vez. Quatro linhas iguais.
*Ninguém anotou para que eram as seis moedas, nem o que ficou dito em casa em 378.*

## Sobras boas, em duas linhas cada

- **Júlia (#5061), que governa Roma.** Lúcio matou o pai dela no ano 13 e tomou o trono. As famílias a casaram com o filho de Lúcio, e ela o chama de companheiro há trinta anos. Cuidado: ele é também filho da irmã dela, coisa que o jogo deixou passar; não usem o parentesco.
- **Melina (#3359) e Leônidas (#5092), de Delfos.** Ela cortou as cordas dele no ano 40, com a irmã segurando os guardas. Ganharam dois anos: ele morreu na guerra em 42, em Alba Longa, numa defesa que ela comandava.
- **Frida (#7476), de Hedeby.** Viúva de um dos quatro da fogueira. O genro, Gunnar (#12664), guerreiro sem um braço, foi o investigador do inquérito que levou ao fogo o pai da própria mulher.
- **Leif, carcereiro de Hedeby (anos500, 439 a 451).** Contou o que viu, a cidade inteira cochichou, e doze anos depois «decidiu que não viu nada. É mais fácil viver assim.»
- **Signy (#158187), carcereira de Hedeby (anos500, ano 501).** Acabou de contar o que viu. A história dela está aberta agora. Tem duas filhas pequenas.
- **Nefertiti e Meresankh, de Karnak.** Mãe e filha. Quatro moedas emprestadas no ano 46, nunca pagas, nunca perdoadas em voz alta.

---

# 4. O que os autores precisam saber antes de usar

1. **A causa de uma morte em motim é dedução minha.** Nas histórias 6, 7 e 9, o mundo diz quem matou, onde, em que ano, quem viu, que houve motim na cidade e que o morto era guerreiro. Não diz «foi no motim». Liguei os pontos.
2. **As palavras do jogo às vezes erram o tom.** «Frida dorme melhor agora» é o exemplo. E «O Golpe de Halfdan» termina dizendo que o golpe se desfez, com Halfdan já no trono. Confiram sempre os fatos, não só o capítulo.
3. **Há gente com menos de 18 anos em lugares onde a regra da casa hoje não a quer:** o motim aceita gente a partir dos 15 (`js/riots.js:74`) e o furto a partir dos 16 (`js/crime.js:102`). Papan, por exemplo, morreu pela mão de alguém de 17. Deixei esse caso fora das dez; não o usem.
4. **O casamento não olha tia e sobrinho** (`js/villagers.js:921`): por isso Júlia ficou fora das dez.
5. **Nomes se repetem muito.** Há dois Halfdan, dois Gunnar e duas Frida na mesma história. Na missão, dê a cada um um ofício, uma casa ou um apelido, antes do nome.
6. **O livro das moedas esquece em horas.** Missão que dependa de «quem pagou a quem» precisa ser fisgada na hora, ou de uma marca nova.
