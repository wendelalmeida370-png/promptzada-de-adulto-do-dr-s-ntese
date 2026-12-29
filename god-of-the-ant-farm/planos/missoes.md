# M — As missões: a régua é The Witcher 3

O pedido do dono (29/12/2026), depois de ver o mapa do jogo:

> «O objetivo é um mínimo das missões que vão aparecendo, né, dos objetivos e tal, o mínimo é que eles tenham uma qualidade e estrutura,
> né, uma qualidade do nível de The Witcher 3. … Aí eu sei que o jogo, por ter características procedurais, né, e o The Witcher 3 é um jogo
> handcrafted, eu sei que não sei se isso é tecnicamente possível, né? Essa conversa eu já tive com você, inclusive. Mas a ideia é chegar o
> mais perto possível da qualidade das missões, dos objetivos, etc. de The Witcher 3. Fazendo o que for possível, né? Através de técnicas, etc.
> De estruturação de missões, vamos dizer assim, técnicas de roteiro, sei lá, entendeu? Técnicas de estrutura de gameplay, de missão.»

The Witcher 3 é a **régua da qualidade**, nunca a fonte: nenhum personagem, enredo, nome, lugar ou música dele entra aqui.

## 1. Dá? A resposta honesta

A conversa de 18/11 ([`npcs-brainstorm.md`](npcs-brainstorm.md) §5) deu notas ao que uma missão **gerada** alcança, com as secundárias do
The Witcher 3 valendo 10: o texto e a encenação, 5 a 6; o peso de uma história de verdade, 7 a 8; a memória e a consequência passam de 10,
porque o mundo é um só e lembra de tudo.

**O que sobe as duas primeiras notas é não gerar o texto.** A missão é **escrita à mão, com elenco do mundo**:

- **escrito por nós, um por um:** a premissa, as cenas, a virada, as falas (com as variações de cada jeito de ser e de cada laço), os
  finais, o eco;
- **dado pelo mundo:** quem pede, quem esconde, quem perde, onde, por quê. Só entra no papel quem tem mesmo aquele laço, aquele segredo ou
  aquela perda.

Uma história boa contada em dez mundos dá dez histórias diferentes, porque as pessoas, os motivos e o fim mudam. Quanto mais episódios
escritos, mais perto do 10. **O que continua fora do alcance:** a dublagem inteira (temos as vozes curtas e os murmúrios de cada povo, Patch
27) e a câmera dirigida à mão em cada cena; em troca, a câmera de conversa segue regras de cinema e o rosto e o corpo atuam (o patch G e a 23c).

## 2. A régua: as dez perguntas

Uma missão só entra no jogo com dez «sim»:

1. **Quem pede é alguém?** Tem nome, passado e motivo, e valeria a conversa mesmo sem missão.
2. **O motivo aconteceu de verdade** neste mundo?
3. **O começo prende?** Em meio minuto já se quer saber o resto.
4. **O que parecia ser não era?** Há pelo menos uma virada, e ela estava semeada: quem prestou atenção podia ter percebido.
5. **Os dois lados têm razão?** A escolha não tem lado certo, e ninguém avisa qual era a resposta boa.
6. **Há mais de um caminho,** e cada um muda o fim?
7. **Joga-se de mais de um jeito?** Conversar, procurar, seguir, negociar, lutar, viajar: nunca um só do começo ao fim.
8. **O que está em jogo importa?** Uma pessoa, um laço, um nome. As moedas vêm depois.
9. **O mundo mostra o que mudou?** A casa vazia, a criança que voltou a brincar, o lugar que ganhou nome.
10. **Ela volta?** Dias ou anos depois, alguém agradece, cobra ou se vinga.

E a última, que é a do dono: **você contaria essa história para um amigo?**

## 3. A estrutura de um episódio

| Momento | O que acontece | Como se joga |
|---|---|---|
| **O gancho** | algo fora do lugar: um choro na feira, uma porta arrombada, um homem que não quer beber | vê-se ou ouve-se (§3b: a taverna, o porto, o mercado); ninguém tem um sinal em cima da cabeça |
| **O pedido** | quem pede conta a sua versão, e deixa escapar o que esconde | a conversa, com escolhas; aceitar, recusar, cobrar |
| **As pistas** | o que se acha confirma e desmente | procurar, perguntar, seguir; toda conclusão tem pelo menos três pistas |
| **A complicação** | outro também quer, o tempo aperta, alguém mentiu | muda o jeito de jogar |
| **A virada** | o que parecia ser não era | uma cena, um objeto ou uma confissão |
| **A escolha** | dois lados com razão | pelos sistemas do jogo: a conversa, a lei, as moedas, a arma, o silêncio |
| **O fim** | o mundo confirma, nunca um botão | pode falhar pelo tempo ou pela morte de alguém |
| **O eco** | dias ou anos depois | uma visita, um presente, um boato, um inimigo |

O diário conta a missão como relato, na voz do que o personagem sabe, e corrige-se quando ele descobre que foi enganado.

## 3b. Onde as histórias começam: os lugares de ouvir

A ideia do dono (29/12/2026):

> «O porto, taverna, mercado podem ser lugares onde o player vai ouvir burburinhos, … vai ouvir boatos. Isso pode começar uma missão, … pode ser o
> início dele em algum ofício, pode iniciar uma saga.»

**O alicerce já existe.** Os boatos do jogo (`G.Boatos`, `js/soc-boatos.js`) nascem de fatos que aconteceram, correm dentro da cidade justamente
pela taverna e pelo mercado, e só passam de uma cidade a outra na boca de quem viaja: o mercador, o soldado, a tripulação no cais. Cada um tem
quem contou e o quanto já se torceu. Falta o jogador **ouvir**, e a história nascer dali.

| O lugar | Quem fala ali | O que costuma começar |
|---|---|---|
| **a taverna** | quem bebeu demais, quem voltou de viagem, o bardo, dois que cochicham no canto | a dívida, a traição, o mapa que alguém perdeu nos dados, a canção que conta um feito de verdade |
| **o porto** | quem desceu do navio hoje, quem espera um navio que não chega, o mestre a quem falta gente | a saga no mar, a carga que sumiu, a vaga de marinheiro ou de estivador |
| **o mercado** | quem compra, quem foi enganado, o pregoeiro, o ladrão que mede as bolsas | o golpe, o preço estranho, a encomenda, o lugar de aprendiz |
| **os outros**, menores | o poço e o lavadouro, os banhos, a porta do templo, a oficina, a praça, a cela, a fogueira da estrada | o amor escondido, a política em voz baixa, a promessa feita a um deus, o preso que quer contar |

**Como se ouve:**

1. **De longe,** só o tom: uma risada, uma voz que baixa de repente. **De perto,** uma frase solta. **Sentado ao lado,** a conversa. **Perguntando** ou
   pagando a rodada, o resto.
2. **Ninguém tem um sinal em cima da cabeça.** Quem guia é o ouvido e o olho: dois que se calam quando você chega estão dizendo alguma coisa.
3. **O diário guarda «ouvi dizer»,** com quem disse, onde e quando — e se corrige quando a verdade aparece.
4. **Pode ser mentira, pode ser velho, pode ser tarde demais.** Outra pessoa também ouviu, e talvez chegue antes.
5. **A conversa não espera por você.** Ela acontece por causa dela, com ou sem o corpo ali, e o mundo resolve o caso sozinho se ninguém se meter.

**O que nasce dali:** uma **missão** (alguém precisa de ajuda e não vai pedir), um **ofício** (falta um braço no barco, o oleiro procura quem o
ajude) ou uma **saga** (o fio comprido: o navio que não voltou, o rei que ninguém viu desde o inverno).

**Quem faz o quê:** as ondas dos prédios deixam na sala os lugares de ouvir (a taverna, na onda T; o cais, na D; a feira e o mercado, na E); o Patch
23 põe os boatos na boca das pessoas; este patch faz deles episódios; do 25 em diante, cada ofício diz por onde se entra nele.

## 4. A oficina: como se escreve cada uma

1. **A ficha,** antes da primeira fala: o que cada um quer, o que esconde, o que perde; a mentira que segura tudo; as viradas possíveis e o
   fato do mundo que permite cada uma.
2. **As cenas,** cada uma com uma pergunta que a próxima responde («sim, mas…», «não, e ainda por cima…»).
3. **As falas,** curtas, com o que não se diz por baixo; as variações pela índole, pelo laço, pelo povo e pelo que o corpo já fez.
4. **Dois leitores que não a escreveram:** um de roteiro, um que só joga. Se um deles adivinhar tudo na primeira cena, volta.
5. **Dez mundos:** o mesmo episódio com dez elencos; em nenhum pode soar trocado.

**As técnicas a estudar no contrato:** as cenas que esperam a sua condição (os «storylets», que o motor de histórias já tem), o diretor que
dá o ritmo, a peneira que acha nos fatos do mundo os que já são meia história, semear e colher, a regra das três pistas, a consequência que
demora, os personagens que voltam, a marcação de cena (quem fica onde, quem olha para quem, quando se cala).

## 5. Quando entra

- **No Patch 23 (a frente 23d), a máquina e o piloto:** uma missão só, perfeita, como a taverna foi o piloto dos prédios: **o bode sumido**.
  Começa pequena e termina numa escolha que dói: quem levou o bode foi o filho faminto do vizinho.
- **Depois do 24, este patch inteiro:** porque as melhores missões precisam de gente que mente, guarda segredo, faz planos e chantageia, e
  isso nasce no 24. De 20 a 40 episódios na primeira leva (a lista de partida está no [`npcs-brainstorm.md`](npcs-brainstorm.md) §5).
- **Do 25 em diante,** cada ofício traz os seus, pela mesma régua: o pescador, o juiz, o pirata, o rei.

**Antes de começar:** o contrato, com a pesquisa das técnicas, e o livro para o dono ler, como em cada onda dos interiores.

## 6. As provas

- toda missão aponta para um fato que aconteceu; ninguém pede sem laço ou sem ter ouvido a fama do corpo;
- as dez perguntas, respondidas por quem não escreveu;
- os casos ruins: salvar no meio, quem pediu morre, o corpo morre, o deus mexe, o tempo acaba;
- a recompensa sai do que é de quem pediu, pelo livro (nada vem do nada);
- o mundo é o mesmo com ou sem corpo: sem ele, a história segue como antes;
- **a leitura cega:** quem não conhece o jogo lê três relatos do diário e diz se foram escritos por uma pessoa.
