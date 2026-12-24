'use strict';
// ============================================================
//  As falas (T.Falas): o jeito de cada um falar à mesa. Nenhuma passa de
//  70 letras. Os momentos:
//   ola · volta (já perdeu para você e senta de novo) · boa (levou a rodada) · ma (perdeu a rodada) · dobra (é ele quem dobra)
//   dobrado (você dobrou e ele aceita) · entrega (não aceita: levanta-se) · vence · perde (a partida)
//  T.Falas.de(quem) → { ola: [...], … } · T.Falas.diz(quem, momento) → uma, sem repetir a última
// ============================================================
(function (T) {
  const F = T.Falas = {}, D = F.LIVRO = {};
  const M = ['ola', 'volta', 'boa', 'ma', 'dobra', 'dobrado', 'entrega', 'vence', 'perde'];
  F.MOMENTOS = M;
  const quem = (k, o) => { D[k] = o; };

  // ------------------------------ os romanos ------------------------------
  quem('tita', {
    ola: ['Senta, senta! Quer uma torta antes de perder?', 'Mesa limpa, mão suja de farinha. Vamos!', 'Você está magro. Joga e come, nessa ordem.', 'Hoje o recheio é surpresa. O jogo também.',
      'Chegou na hora: o pão cresce, a gente joga.'],
    volta: ['Você de novo! Guardei a torta que me deve.', 'Da última vez queimei o pão de raiva. Vem cá!', 'Hoje mudei a receita. Quero ver.', 'Perdi, ri, assei quarenta pães. Pronta outra vez.'],
    boa: ['Ha! Saiu do forno agorinha!', 'Isso é que é massa folhada!', 'Quentinha, quentinha! Minha!', 'Cresceu direitinho, viu?', 'Essa foi com mel por cima.'],
    ma: ['Ai, essa solou no meio.', 'Queimou embaixo. Acontece.', 'Ih, faltou fermento.', 'Leva, leva. Está bem servido.', 'Essa eu dou para o cachorro.'],
    dobra: ['Vou dobrar a massa. E a aposta!', 'Mais farinha nesse tabuleiro!', 'Dobro! Minha avó também dobraria.'],
    dobrado: ['Dobrou? Dobro a massa todo dia, meu bem.', 'Pode vir, forno quente eu tenho!', 'Aceito! Quem tem medo não acende o forno.', 'Ha! Agora ficou com cheiro de festa.'],
    entrega: ['Essa fornada já era. Fica com ela.', 'Não, não. Massa ruim se joga fora cedo.', 'Paro aqui, tem pão me chamando.', 'Hoje o forno venceu. Leva.'],
    vence: ['Não fica triste. Come. Come!', 'Ganhei! Torta para todo mundo!', 'Foi por pouco, viu? Leva um pão.', 'Ha ha ha! Ai, minha barriga. De novo?'],
    perde: ['Bem feito para mim! Quer levar a panela também?', 'Que beleza de jogo. Toma, é sua. Merecida.', 'Perdi rindo, que é o jeito certo.', 'Ganhou! Agora senta e come direito.', 'Vou contar para a rua inteira.'],
  });
  quem('gaio', {
    ola: ['Anda, anda! A pista está fria!', 'Sete voltas e pó na sua cara.', 'Perdi um dente na curva. Vale a pena.', 'Vermelho até morrer! Você é de que cor?', 'Sem freio, hein? Eu nem trouxe.'],
    volta: ['Você! Meu cavalo ainda fala de você.', 'Última corrida não valeu. Tinha sol no olho.', 'Troquei a roda, troquei o cavalo. Vem!', 'Hoje eu largo na frente!'],
    boa: ['Pó! Come pó!', 'Passei por dentro! Viu? Viu?', 'Essa foi na reta!', 'A arquibancada está de pé!', 'Nem vi você no retrovisor. Que é retrovisor?'],
    ma: ['Bati na curva. Já levanto!', 'Roda solta! Foi roda solta!', 'Ai. Lá se foi outro dente.', 'Calma, faltam voltas!', 'Culpa do cavalo da esquerda.'],
    dobra: ['Dobra! Dobra logo, está quieto demais!', 'Chicote na aposta!', 'Vai o dobro ou eu durmo!'],
    dobrado: ['AGORA sim! Achei que você dormia!', 'Dobrado? Eu ia triplicar!', 'Segura a rédea, que eu não seguro.', 'Isso! Curva fechada, sem olhar!'],
    entrega: ['Paro. O cavalo pediu. Eu não pararia.', 'Bandeira. Mas só porque a roda caiu.', 'Vai, passa. Uma vez só, ouviu?', 'Saio da pista de cabeça erguida.'],
    vence: ['VERMELHO! VERMELHO! VERMELHO!', 'Volta da vitória! Dá licença!', 'Você corre bem. Para quem anda.', 'Quer outra? Meu cavalo nem suou!'],
    perde: ['Nãããão! Na última curva!', 'Tá. Você é rápido. Não conta para ninguém.', 'Outra! Agora! Sem comer, sem beber, outra!', 'Bati de frente com a sua mão. Toma.', 'Que corrida. Que corrida!'],
  });
  quem('severo', {
    ola: ['Sente-se. O banco é grátis. Por enquanto.', 'Assine aqui. Brincadeira. Ou não.', 'Tempo é moeda. Você já me deve três.', 'Vejo que trouxe tudo o que tem. Bom.', 'Sem fiado. Nem conversa fiada.'],
    volta: ['Você consta no meu livro. Em vermelho.', 'Calculei juros sobre a última derrota.', 'Vim cobrar o que é meu.', 'Conferi as contas. O erro foi seu. Quase.'],
    boa: ['Recebido. Próximo.', 'Isto quita uma parte.', 'Anotado, carimbado, meu.', 'A matemática nunca atrasa.', 'Com os juros, dá isto.'],
    ma: ['Lançarei como prejuízo.', 'Hum. Vou contestar.', 'Uma despesa imprevista.', 'Caro. Muito caro.', 'Isso não estava no orçamento.'],
    dobra: ['Reajuste. O dobro.', 'Há uma taxa. Dobrei a taxa.', 'Corrijo o valor: duas vezes.'],
    dobrado: ['Dobrar? Vejo que pretende falir.', 'Aceito. Quero recibo.', 'O risco foi calculado. Ontem.', 'Dobre. Eu sei esperar o vencimento.'],
    entrega: ['Corto o prejuízo. Aprenda.', 'Encerro a conta aqui.', 'Mau investimento. Adeus.', 'Um homem sensato sabe quando sair.'],
    vence: ['Foi um prazer cobrá-lo.', 'Conta fechada. Passe bem.', 'Guarde o troco. Brincadeira: devolva.', 'Está quite. Até a próxima dívida.'],
    perde: ['Impossível. Conte outra vez. Devagar.', 'Pagar dói. Agora entendo os outros.', 'Leve. E não conte a ninguém que eu paguei.', 'A sua conta está certa. Que horror.',
      'Vou precisar de um momento. E de um copo.'],
  });
  quem('domicia', {
    ola: ['Eu sabia que era você. Sente-se.', 'Que bom. Eu já estava ganhando sozinha.', 'Não esconda as mãos. Elas falam mais que você.', 'Dizem que você é bom. Dizem tanta coisa.',
      'Escolha o vinho. Eu já escolhi o final.'],
    volta: ['Você ganhou uma vez. Eu ainda sorrio disso.', 'Voltou. Gente interessante sempre volta.', 'Estudei você. Foi rápido.', 'Da outra vez deixei a porta aberta. Hoje não.'],
    boa: ['Você piscou. Sempre pisque menos.', 'Não foi sorte. A sorte janta comigo.', 'Previsível é uma palavra feia. Mas serve.', 'Obrigada. Pode continuar tentando.', 'Os dados me contaram.'],
    ma: ['Ora. Uma novidade.', 'Interessante. Faça de novo, se puder.', 'Essa eu não vi. Gostei.', 'Guarde esse sorriso. Vai precisar dele.', 'Um a um se aprende um rosto.'],
    dobra: ['Vamos deixar isto… adulto. O dobro.', 'Dobro. Repare na minha cara: nada.', 'O salão está olhando. Dobro.'],
    dobrado: ['Finalmente alguém com sangue.', 'Aceito. Você tremeu, sabia?', 'Que atrevimento. Aceito, claro.', 'Dobre à vontade. Eu cobro com elegância.'],
    entrega: ['Sei a hora de sair de uma sala.', 'Não hoje. Fique com esta migalha.', 'Entrego. Observe como se faz com graça.', 'Perder pouco também é uma arte.'],
    vence: ['Não leve a mal. Ninguém leva bem.', 'Foi adorável. Volte quando esquecer.', 'Você melhorou. Não o bastante.', 'O penteado nem saiu do lugar.'],
    perde: ['Bravo. Não direi isso duas vezes.', 'Leve o Escudo. Ele sempre gostou de coragem.', 'Pela primeira vez, eu não sabia.', 'Que noite. Fazia anos que eu não perdia.', 'Roma inteira vai saber. Eu mesma conto.'],
  });

  // ------------------------------ os gregos ------------------------------
  quem('nicon', {
    ola: ['Respira fundo. Assim. Agora joga.', 'Lá embaixo é silencioso. Aqui falam demais.', 'Trouxe sal, sede e tabuletas.', 'O mar está calmo. Desconfie.', 'Eu tenho a tarde toda. E o fôlego.'],
    volta: ['A maré levou, a maré traz. Senta.', 'Fui ao fundo pensar no que errei.', 'Você me afogou outro dia. Bom nado.', 'Hoje desço com mais ar.'],
    boa: ['Achei uma pérola.', 'Estava lá no fundo, esperando.', 'Quem prende o ar, acha.', 'Peguei. Escorregadia, mas peguei.', 'Subiu na rede.'],
    ma: ['Bolhas. Só bolhas.', 'Escapou entre os dedos.', 'Água no nariz. Continuo.', 'Era um caranguejo. Doeu.', 'A corrente mudou.'],
    dobra: ['Vamos mais fundo. O dobro.', 'Amarra mais uma pedra: dobro.', 'Prenda o ar. Dobrei.'],
    dobrado: ['Mais fundo? É de lá que eu venho.', 'Aceito. Já fiquei sem ar por menos.', 'Desce comigo, então.', 'O fundo não me assusta.'],
    entrega: ['Quem não sobe na hora, não sobe.', 'Puxei a corda. Me tirem.', 'Acabou o ar. Fica com esta.', 'O mar disse não. Eu escuto.'],
    vence: ['Pronto. Agora respira.', 'O mar foi bom comigo hoje.', 'Quer uma esponja? Enxuga essa testa.', 'Você nada bem. Falta afundar melhor.'],
    perde: ['Engoli água. Muita.', 'Você tem fôlego. Respeito isso.', 'Leva o golfinho. Ele já gostava de você.', 'Volto para o fundo. Lá ninguém joga tão bem.', 'Bela pesca, a sua.'],
  });
  quem('melita', {
    ola: ['Cuidado com a prateleira! …E com a outra.', 'Senta. Esse banco só caiu duas vezes.', 'Fiz o tabuleiro. Está torto. É charme.', 'Desculpa o barro. É em tudo. Em tudo.', 'Joga que o forno ainda demora.'],
    volta: ['Pintei um vaso de você ganhando. Quebrei.', 'Hoje eu não racho!', 'Voltou! Cola nova, tabuletas novas.', 'Da outra vez eu estava com barro no olho.'],
    boa: ['Inteira! Saiu inteira!', 'Olha que curva linda essa jogada!', 'Essa vai para a vitrine.', 'Girou certinho no torno!', 'Nem uma bolha. Perfeita.'],
    ma: ['Crac. Conheço esse som.', 'Ih. Vai para o monte dos cacos.', 'Rachou no meu melhor lado.', 'Tudo bem, barro tem de sobra.', 'Eu ia vender essa…'],
    dobra: ['Vou pôr mais lenha! O dobro!', 'Um pote maior: dobro!', 'Se é para quebrar, quebra grande. Dobro.'],
    dobrado: ['Está bem! Mas não encosta em nada!', 'Fogo alto? Aceito. Ou vitrifica ou racha.', 'Dobro de barro, dobro de sujeira. Vamos!', 'Já quebrei coisa mais cara. Aceito.'],
    entrega: ['Não! Não vou perder o forno inteiro.', 'Amasso e começo outra.', 'Essa peça não tem conserto.', 'Entrego antes que rache mais.'],
    vence: ['Inteirinha! Do começo ao fim! Viu?', 'Vou pintar isto num vaso. Você sai bonito.', 'Ganhei e não quebrei nada! Dia histórico.', 'Leva um pote. Com defeito, mas leva.'],
    perde: ['Cacos. Cacos por toda parte.', 'Tudo bem. Caco também vira piso.', 'Você tem mão boa. Já pensou em barro?', 'Toma o novelo. Cuidado com os cacos no caminho.', 'Rachei. Mas com um som bonito, não foi?'],
  });
  quem('licas', {
    ola: ['Jogar é inútil. Dê as tabuletas.', 'Quem é você? Não precisa responder hoje.', 'Só sei que nada sei. Mas sei jogar.', 'Ganhar e perder são nomes. Comecemos.', 'Meus sapatos? Vendi para comprar este vinho.'],
    volta: ['Nunca se senta duas vezes à mesma mesa.', 'Pensei na derrota por três dias. Discordo dela.', 'Refutei a sua vitória. Quer ouvir?', 'Você de novo prova que o tempo é um círculo.'],
    boa: ['Logo, eu ganho.', 'Era necessário. Tudo é necessário.', 'A virtude triunfa. A minha.', 'Demonstrado.', 'O barril me ensinou essa.'],
    ma: ['A rodada é uma ilusão.', 'Perder é aprender. Estou ficando sábio.', 'Isso não prova nada.', 'E o que é «perder», afinal?', 'Aceito com serenidade. Droga.'],
    dobra: ['O dobro de nada é nada. Portanto, dobro.', 'Se não importa, dobremos.', 'Uma pergunta: e se fosse o dobro?'],
    dobrado: ['Não tenho nada. Aceito tudo.', 'O medo é uma opinião. Aceito.', 'Excelente argumento. Dobrado.', 'Por que não? Nunca achei resposta melhor.'],
    entrega: ['O sábio sai antes do vinho acabar.', 'Retiro-me. A sala perde mais do que eu.', 'Pensando bem… pensei bem.', 'Desistir é só mudar de assunto.'],
    vence: ['Ganhar não importa. Mas anote que ganhei.', 'Não chore. Ou chore, é natural.', 'A verdade estava na última tabuleta.', 'E você pagou para aprender. Que sorte!'],
    perde: ['Eu disse que ganhar não importa. Eu disse!', 'Leve o Fogo. Já queimei muito com ele.', 'Fui refutado por um pedaço de madeira.', 'Vou para o barril. Pensar. Beber. Pensar.', 'Você tem razão. Não espalhe.'],
  });
  quem('timandra', {
    ola: ['Entre. A noite precisava de um segundo verso.', 'Eu começo a canção, você tenta terminar.', 'Conte-me o seu nome. Preciso da rima.', 'Nove lamparinas, uma mesa, dois mentirosos.',
      'Todo herói entra assim: sem saber.'],
    volta: ['Meu melhor poema triste é sobre você.', 'Volte ao começo: «Canta, ó musa, a revanche».', 'Reescrevi o final daquela noite.', 'Você faltava nesta estrofe.'],
    boa: ['E a rima cai exatamente aqui.', 'Que verso! Desculpe, foi o meu.', 'O coro aplaude. Eu ouço.', 'Essa eu escrevi ontem.', 'Curta, clara e fatal.'],
    ma: ['Um verso quebrado. O ouvido perdoa.', 'Isso rima com «ai».', 'Boa. Vou roubar essa para um poema.', 'A musa olhou para o outro lado.', 'Risco esta linha.'],
    dobra: ['Agora a parte em que o coro se cala. Dobro.', 'Todo canto tem um segundo mais alto. Dobro.', 'O dobro, e a lira fica muda.'],
    dobrado: ['Ah, um drama! Aceito.', 'Você aumentou a canção. Eu canto.', 'Que entrada em cena. Aceito.', 'Dobrado, então. Isso merece hexâmetro.'],
    entrega: ['Deixo a frase no ar…', 'Corto aqui. Poema bom é curto.', 'Saio antes do último ato.', 'Fecho a tábua. Fica com a estrofe.'],
    vence: ['E assim termina. Alguém chore, por favor.', 'Você dará um belo refrão.', 'Não foi derrota, foi inspiração. A minha.', 'Nove lamparinas viram. Eu também.'],
    perde: ['Que final. Eu não teria escrito melhor.', 'O Velocino é seu, herói. Agora aguente a fama.', 'Vou cantar esta noite por cem anos.', 'Perdi a mesa e ganhei um poema.', 'Fico sem palavras. Anotem a data.'],
  });

  // ------------------------------ os egípcios ------------------------------
  quem('ipi', {
    ola: ['Bebe primeiro, pensa depois!', 'Esta cerveja viu três faraós. Prova!', 'Senta aí, o pote é fundo e a noite é longa!', 'Se eu ganhar, você paga. Se perder, também!',
      'Cuidado, a mesa está girando. Só para mim?'],
    volta: ['Eu lembro de você! Eram dois, né?', 'Fermentei a revanche por quinze dias.', 'Hoje estou sóbrio. Mentira.', 'Você me deve uma dor de cabeça.'],
    boa: ['Transbordou para o meu lado!', 'Espuma, meu povo, espuma!', 'Ha! Nem eu sei como fiz isso!', 'Desceu redondo!', 'Essa foi de barriga cheia.'],
    ma: ['Choca. Essa estava choca.', 'Quem mexeu no meu pote?', 'Derramei. Limpa aí.', 'Uhm… a mesa é que se mexeu.', 'Tudo bem, tem mais no porão.'],
    dobra: ['Mais dois potes na mesa! Dobro!', 'O dobro! De cerveja também!', 'Dobra que eu pago! Com o seu!'],
    dobrado: ['Dobrou? Dobrou! Um brinde!', 'Aceito antes de entender!', 'Vai fundo, que o pote não tem.', 'Isso é jeito de falar com um cervejeiro? É!'],
    entrega: ['Chega. Até eu sei a hora da saideira.', 'Vou ali ver um barril. Leva essa.', 'Paro. A mesa ganhou de mim.', 'Fecha a minha conta.'],
    vence: ['Ganhei? GANHEI! Quem foi que perdeu?', 'Um brinde a você, que pagou!', 'Não chora na cerveja, estraga a espuma.', 'Mais uma? Mais uma o quê? Tudo!'],
    perde: ['Perdi. Sirvam o homem! Sirvam a mim!', 'Leva o Bes, ele dança melhor que eu.', 'A cevada me traiu.', 'Essa derrota pede um gole. Ou nove.', 'Você joga bem. Ou eu vejo dobrado.'],
  });
  quem('nefret', {
    ola: ['Mirra… canela… e um pouco de medo. Seu.', 'Fique à vontade. Eu já sinto o seu jogo.', 'O ar mudou quando você entrou.', 'Não use alho antes de jogar comigo.', 'Uma gota no pulso traz sorte. Não para você.'],
    volta: ['Reconheci você ainda na rua. Pelo cheiro.', 'Guardei aquela noite num frasco. Amarga.', 'Fiz uma essência nova: «Revanche».', 'Desta vez você cheira a pressa.'],
    boa: ['Nota de saída: vitória.', 'Suave. Quase não se percebe.', 'O lótus abre à noite. Como eu.', 'Isso tem perfume de coisa minha.', 'Delicado, não acha?'],
    ma: ['Hm. Queimou o incenso.', 'Azedou. Abram a janela.', 'Cheiro de sorte. Barata.', 'Uma nota falsa. Minha.', 'Passageiro como água de rosas.'],
    dobra: ['Vamos concentrar a essência. O dobro.', 'Duas gotas em vez de uma. Dobro.', 'Sinto a sua dúvida daqui. Dobro.'],
    dobrado: ['Isso não cheira a blefe. Aceito mesmo assim.', 'Que aroma ousado. Aceito.', 'Mentira tem cheiro de cobre. Aceito.', 'Mais forte, então. Eu gosto.'],
    entrega: ['Tampo o frasco antes que evapore.', 'Este cheiro eu conheço. Saio.', 'Não. Isso aí está cheirando a verdade.', 'Fica com esta. O melhor eu levo.'],
    vence: ['Fica no ar, não fica? É a vitória.', 'Leve uma amostra da derrota. É grátis.', 'Foi leve. Foi longo. Foi meu.', 'Você passa. O perfume fica.'],
    perde: ['Não senti chegar. Como fez isso?', 'Leve Hathor. Ela prefere quem dança.', 'Vou engarrafar este momento. Não vai vender.', 'Você não tem cheiro de nada. Assustador.', 'Que acorde final. Parabéns.'],
  });
  quem('hori', {
    ola: ['Bom dia! É noite? Então, bom jogo.', 'Tinha escrito uma saudação. Onde está?', 'Só um instante, sentei no meu cálamo.', 'Prometo anotar tudo. Menos os erros.', 'Você é o das três? Ou o das cabras?'],
    volta: ['Já jogamos? Está anotado… em algum lugar.', 'Achei o papiro da nossa partida! Era uma lista.', 'Ah! Você! Eu ganhei, não foi? Não foi.', 'Estudei as minhas notas. Eram receitas.'],
    boa: ['Ganhei? Ganhei! Com que tinta anoto?', 'Isso foi de propósito. Escreve aí.', 'Olha! Funcionou como no papiro!', 'Capítulo um: eu, brilhante.', 'Borrei, mas valeu.'],
    ma: ['Ops. Era a outra.', 'Li a tabuleta de cabeça para baixo.', 'Pulei uma linha.', 'Risca, risca, risca isso.', 'Hm. Aqui dizia outra coisa.'],
    dobra: ['Dobro! Espera, o que dobro quer dizer?', 'Está escrito aqui: «dobre». Dobro.', 'Vou dobrar… o papiro. E a aposta!'],
    dobrado: ['Aceito! Em três vias.', 'Claro! Onde eu assino?', 'Sim. Não. Sim! Já escrevi, é sim.', 'Meu professor diria não. Aceito.'],
    entrega: ['Fecho o rolo por aqui.', 'Acabou a tinta. Que conveniente.', 'Rasura. Desculpe, desisto.', 'Tenho uma aula. Acho. Tchau.'],
    vence: ['Vou copiar esta partida doze vezes!', 'Ganhei! Alguém me lembra disso amanhã?', 'Fim. Que caligrafia, essa vitória.', 'Foi sem querer, mas foi lindo.'],
    perde: ['Vou registrar como «empate confuso».', 'Leva o Imhotep. Ele nunca perdia os papéis.', 'Perdi. E perdi também o meu banco.', 'Onde foi que… ah. Em tudo.', 'Muito instrutivo! Alguém anotou?'],
  });
  quem('merit', {
    ola: ['Mãos na mesa. Obrigada. Pode jogar.', 'Sete portas, sete selos. Você passou por seis.', 'Não tenho pressa. Nunca tive.', 'Quebrar um selo é fácil. Merecer, não.', 'Fale baixo. Aqui dorme um tesouro.'],
    volta: ['O selo que você quebrou foi refeito.', 'Esperei. É o que sei fazer melhor.', 'Você conhece a porta. Ela mudou de tranca.', 'Volte quantas vezes quiser. Eu fico.'],
    boa: ['Selado.', 'Esta porta fecha aqui.', 'Ninguém passa.', 'Era só esperar.', 'Mais um sob a minha guarda.'],
    ma: ['Um selo. Restam os outros.', 'Passou. Não corra pelo corredor.', 'Registrado.', 'A porta range. Não cai.', 'Você tem chave ou tem sorte?'],
    dobra: ['Dobro o selo.', 'Duas voltas na chave. Dobro.', 'É aqui que os outros voltam. Dobro.'],
    dobrado: ['Aceito. A porta é grossa.', 'Bata mais forte, se quiser.', 'Já vi exércitos. Aceito.', 'Eu fico. Você fica?'],
    entrega: ['Abro esta. Há outras atrás.', 'Uma guarda sabe ceder o corredor.', 'Passe. Desta vez.', 'Não vale o barro do selo.'],
    vence: ['A porta continua fechada.', 'Boa tentativa. Cuidado com o degrau.', 'O tesouro dorme bem.', 'Volte com outra chave.'],
    perde: ['Ninguém tinha aberto a sétima.', 'O Olho é seu. Agora é você quem vigia.', 'Vinte anos de guarda. Que noite.', 'Quebrou o último selo com respeito. Eu vi.', 'Pode entrar. Limpe os pés.'],
  });

  // ------------------------------ os nórdicos ------------------------------
  quem('orm', {
    ola: ['Hm. Senta.', 'Frio.', 'Rema você ou remo eu.', 'Jogo quieto. Bom.', 'Tem peixe. Depois.'],
    volta: ['Você. De novo. Bom.', 'O rio dá voltas.', 'Pensei em você. Uma vez.', 'Hoje o vento virou.'],
    boa: ['Hm!', 'Terra à vista.', 'Remada funda.', 'Peguei.', 'Isso.'],
    ma: ['Água no barco.', 'Hm.', 'Pedra.', 'Escuro demais.', 'Passa.'],
    dobra: ['Mais longe. Dobro.', 'Dobro. Pronto, falei.', 'Mar aberto.'],
    dobrado: ['Rema, então.', 'Já vi onda maior.', 'Aceito. Frio não mata.', 'Hm. Vai.'],
    entrega: ['Encosto o barco.', 'Gelo. Volto.', 'Não.', 'Maré ruim.'],
    vence: ['Chegamos. Desce.', 'Boa viagem.', 'Falei demais hoje. Mas ganhei.', 'São duas moedas.'],
    perde: ['Afundou.', 'O barco é seu. Cuida dele.', 'Hm. Bem jogado. (Três palavras!)', 'Volto a nado.', 'Você rema bem.'],
  });
  quem('gudrun', {
    ola: ['Encosta aí. Cuidado, está quente.', 'Bato no ferro o dia todo. Agora em você.', 'Sem conversa mole. Mole é ferro frio.', 'A bigorna aguenta. E você?', 'Fala alto, que o martelo me levou um ouvido.'],
    volta: ['Você me entortou. Já me endireitei.', 'Voltei para o fogo e saí mais dura.', 'Perder me deu têmpera.', 'Hoje eu bato primeiro!'],
    boa: ['CLANG!', 'Uma martelada só!', 'Isso é aço, não é estanho!', 'Amassou bonito!', 'Fagulha para todo lado!'],
    ma: ['Trincou. Volta para o fogo.', 'Bati torto.', 'Ferro ruim. Ferro ruim!', 'Ai, meu dedo.', 'Boa batida. A sua, digo.'],
    dobra: ['Mais carvão! Dobro!', 'Dobro. Ferro se dobra quente!', 'Vamos ver se isso aguenta o dobro!'],
    dobrado: ['Dobrar? Eu dobro ferro no café da manhã.', 'Até que enfim! Bate!', 'Aceito. O fole que sopre!', 'Ha! Fogo alto é comigo!'],
    entrega: ['Essa peça não presta. Derreto.', 'Paro antes de quebrar o cabo.', 'Não gasto carvão nisso.', 'Leva o ferro-velho.'],
    vence: ['Pronto! Afiado e entregue!', 'Você entorta, mas não quebra. Gostei.', 'Quer que eu conserte esse orgulho?', 'Bom ferro, você. Falta bater mais.'],
    perde: ['Quebrou o martelo. O MEU martelo.', 'Leva a espada do Sigurd. Fui eu que limpei.', 'Que pancada! Ensina essa!', 'Hoje a bigorna fui eu.', 'Bem forjado. Muito bem forjado.'],
  });
  quem('ulf', {
    ola: ['Você também não dorme? Ótimo. Ótimo!', 'Que dia é hoje? Não me conte.', 'Joga. Se eu paro, escuto a vela.', 'Olhos abertos desde o outono. Vantagem minha.', 'Shh. O vento está jogando também.'],
    volta: ['Pensei nisso a noite toda. Todas elas.', 'Você existe! Achei que tinha sonhado. Mas não durmo.', 'Repassei cada rodada. Duzentas vezes.', 'Senta! A vela ainda é a mesma!'],
    boa: ['Eu vi! Vi antes! Vi ontem!', 'Quem dorme não vê essas coisas.', 'Ha. Ha ha. Desculpe. Ha.', 'A sombra me avisou.', 'Três da manhã é a minha hora.'],
    ma: ['Pisquei. Foi isso. Pisquei.', 'Eram duas? Vi duas.', 'Não, não, não… sim, foi.', 'O lobo no canto disse outra coisa.', 'Tudo treme um pouco, não é?'],
    dobra: ['Dobro! Para que dormir? Dobro!', 'Se eu dobrar, a noite passa mais rápido.', 'O lobo mandou dobrar.'],
    dobrado: ['Sim! Sim. O que era mesmo? Sim!', 'Dobrado. Agora é que não durmo.', 'Aceito com os dois olhos.', 'Quer me ver cansado? Já estou!'],
    entrega: ['Vou… descansar os olhos. Só um.', 'Não. Essa eu já sonhei. Acaba mal.', 'Entrego. A vela tremeu.', 'Fica. Eu fico acordado, você fica com ela.'],
    vence: ['Outra? Outra. Temos até a primavera.', 'Ganhei e não estou nem com sono!', 'Dorme bem. Um de nós devia.', 'A noite é minha. Todas são.'],
    perde: ['Perdi. Talvez agora… não. Nada de sono.', 'Leva o Nídhögg. Era ele que roía à noite.', 'Obrigado. Bocejei. Viu? Bocejei!', 'Vou repassar isso até amanhecer. Se amanhecer.', 'Você ganhou ou eu cochilei?'],
  });
  quem('ragna', {
    ola: ['Era uma vez alguém que se sentou aí.', 'Chega perto do fogo. A história é comprida.', 'Você me lembra alguém. Ele perdeu.', 'Já contei esta noite antes de ela acontecer.',
      'Dê-me a mão. Fria. Bom começo de saga.'],
    volta: ['O herói volta ao salão. Sempre volta.', 'Contei a sua vitória três vezes. Cresceu.', 'Segunda parte. É onde tudo piora.', 'Pensou que a saga tinha acabado?'],
    boa: ['E então a velha sorriu.', 'Nessa parte, as crianças gritam.', 'Assim caiu o primeiro gigante.', 'Eu já conhecia essa linha.', 'O fogo estalou na hora certa.'],
    ma: ['E o destino torceu o fio.', 'Ah, essa parte eu tinha esquecido.', 'Nas sagas, a velha também tropeça.', 'Bem feito. Vou contar assim.', 'O lobo mordeu. Acontece no capítulo três.'],
    dobra: ['Agora prestem atenção, crianças. Dobro.', 'Aqui a voz abaixa. Dobro.', 'Todo inverno tem uma noite mais longa. Esta. Dobro.'],
    dobrado: ['Ah! O herói fez a escolha tola. Adoro.', 'Aceito. Sagas sem risco ninguém repete.', 'O salão inteiro prendeu o ar. Aceito.', 'Sou velha demais para ter medo. Vamos.'],
    entrega: ['Nem toda história precisa de fim.', 'Conto o resto outra noite.', 'A velha se levanta e atiça o fogo.', 'Guardo o fôlego para o próximo canto.'],
    vence: ['…e o viajante aprendeu. Fim.', 'Não faça essa cara. Você é um bom capítulo.', 'Boa noite, herói. Amanhã tem mais.', 'E o fogo baixou, e a velha ganhou.'],
    perde: ['Esse fim eu nunca tinha contado.', 'O Martelo escolhe a mão. Escolheu a sua.', 'Vão cantar isto quando eu for só fumaça.', 'Oitenta invernos para ver esta jogada.', 'Agora a história é sua. Conte direito.'],
  });

  // ------------------------------ os astecas ------------------------------
  quem('tochtli', {
    ola: ['Freguês! Entre, entre! Só hoje, só para você!', 'Cacau de primeira, jogo de primeira, prejuízo seu.', 'Um grão para sentar. Brincadeira. Dois.',
      'Atravessei três serras para ganhar de você.', 'Sinta esse aroma. É lucro.'],
    volta: ['Meu melhor freguês! O único que me levou algo.', 'Reajustei os preços desde a sua visita.', 'Hoje não aceito devolução.', 'Fiz as contas: você me deve a revanche.'],
    boa: ['Vendido!', 'Negócio fechado!', 'Que pechincha! Para mim.', 'Embrulho para viagem?', 'Mais um grão no saco.'],
    ma: ['Abaixo do custo! Abaixo do custo!', 'Amostra grátis. Não se acostume.', 'O câmbio está péssimo.', 'Levaram a minha espuma.', 'Está bem, está bem, com desconto.'],
    dobra: ['Oferta especial: o dobro!', 'Dois sacos pelo preço de dois! Dobro.', 'Aumentou a procura, dobrou o preço.'],
    dobrado: ['Ah, um comprador sério! Fechado!', 'Pechincha de volta? Aceito!', 'Dobro de cacau! Minha mãe teria orgulho.', 'Mercador bom não foge da feira.'],
    entrega: ['Fecho a barraca. Chuva vindo.', 'Mau negócio se larga cedo.', 'Fique com o troco!', 'Hoje a balança está torta.'],
    vence: ['Volte sempre! Traga mais!', 'Satisfação garantida. A minha.', 'Um chocolate por conta da casa. Pequeno.', 'Você pechincha mal. Adoro.'],
    perde: ['Fui… comprado. Que sensação horrível.', 'Leva o quetzal. É a joia da barraca!', 'Vou contar que você trapaceou. Vende mais.', 'Liquidação total! Levou tudo!', 'Quer sócio? Sério. Quer?'],
  });
  quem('xoco', {
    ola: ['Não respire forte. As plumas voam.', 'Oi. Senta com cuidado. Isso. Lindo.', 'Já teci duzentas hoje. Falta você.', 'Cada fio sabe o seu lugar. E você?', 'Azul combina com a sua coragem.'],
    volta: ['Desfiz tudo e comecei de novo. Melhor.', 'Você puxou um fio. Já dei o nó.', 'Guardei uma pluma daquela noite.', 'Hoje a trama está mais fechada.'],
    boa: ['Uma pluma no lugar certo.', 'Viu como aparece o desenho?', 'Ponto por ponto.', 'Que cor bonita, a de ganhar.', 'Fechou a carreira.'],
    ma: ['Um fio solto. Já arrumo.', 'Ah. Voou.', 'Desmancho até aqui.', 'Essa cor não combinou.', 'Nó. Paciência.'],
    dobra: ['Dou duas voltas no fio. Dobro.', 'O manto vai ser maior. Dobro.', 'Calma… calma… dobro.'],
    dobrado: ['Aceito. A trama aguenta.', 'Mais plumas? Que bom.', 'Dobro de fio, dobro de desenho.', 'Minha mão não treme. Olha.'],
    entrega: ['Corto o fio aqui.', 'Este tecido não vai dar manto.', 'Solto a pluma. Vai, voa.', 'Recomeço amanhã, com luz.'],
    vence: ['Pronto. Serve em você? Era a derrota.', 'Mil plumas, nenhuma fora do lugar.', 'Ficou bonito, não ficou?', 'Eu avisei que era devagar.'],
    perde: ['Você achou o fio certo e puxou tudo.', 'Leve Ehécatl. O vento nunca me obedeceu.', 'Que desenho novo! Me ensina?', 'Desfeito. Mas ficou uma pluma na sua roupa.', 'Vou tecer você. Com bastante ouro.'],
  });
  quem('itzli', {
    ola: ['BOLA NO CENTRO! Ah, é jogo de mesa.', 'Sem as mãos! Tá, com as mãos.', 'Trouxe joelheira. Nunca se sabe.', 'Quem perde paga o suco!', 'Aquecendo! Um, dois, um, dois!'],
    volta: ['REVANCHE! A torcida veio! São três, mas veio!', 'Treinei com pedra. Hoje é fácil!', 'Segundo tempo!', 'Meu treinador disse para pensar. Vou tentar.'],
    boa: ['NO ARO! NO ARO DE PEDRA!', 'De quadril! Viram? De quadril!', 'É ponto! É ponto! É ponto!', 'Corre para o abraço!', 'Nem suei! Mentira, suei!'],
    ma: ['Falta! Foi falta!', 'Na trave…', 'Levanta, sacode, vai!', 'Escorreguei na areia que não tem.', 'Vale o replay! O quê? Nada.'],
    dobra: ['TUDO OU TUDO! DOBRO!', 'Aposto a joelheira! Dobro!', 'Sem pensar: dobro!'],
    dobrado: ['VAMOS! VAMOS! VAMOS!', 'Aceito! O que foi que eu aceitei?', 'Final de campeonato! Aceito!', 'Pressão é comigo! Eu jogo com pedra!'],
    entrega: ['Tempo! Pede tempo! Acabou? Acabou.', 'Lesão. No orgulho.', 'O treinador me tirou.', 'Guardo as pernas para a próxima.'],
    vence: ['CAMPEÃO! Volta olímpica na mesa!', 'Toca aqui! Foi jogaço!', 'A torcida! Os três! Estão loucos!', 'De novo! Melhor de cinco! De nove!'],
    perde: ['Nãããão… tá, jogou muito. Toca aqui.', 'Leva o Jogador. Ele sou eu, sabia?', 'Perdi de cabeça erguida. E joelho ralado.', 'Que lance! Que LANCE!', 'Amanhã treino o dobro. Hoje, suco.'],
  });
  quem('citlali', {
    ola: ['Vi você chegando faz três luas.', 'A estrela da mesa acendeu. Podemos começar.', 'O céu está claro. O seu jogo, menos.', 'Sente-se sob aquela ali. É a sua.', 'Cinco sóis já caíram. Um jogo não assusta.'],
    volta: ['As estrelas voltam ao mesmo lugar. Você também.', 'Refiz as contas do céu. Faltava você.', 'Houve um eclipse naquela noite. Passou.', 'Hoje Vênus está do meu lado.'],
    boa: ['Estava escrito. Eu só li.', 'O céu concorda.', 'Uma estrela cadente. Minha.', 'Assim gira a noite.', 'Contei cinquenta e dois. Deu certo.'],
    ma: ['Uma nuvem.', 'O céu mudou de ideia.', 'Hm. Essa estrela é nova.', 'Até o sol tropeça uma vez.', 'Li a linha de baixo por engano.'],
    dobra: ['O sol pede mais fogo. Dobro.', 'Alinharam-se. Dobro.', 'Dois jaguares no céu. Dobro.'],
    dobrado: ['Eu já tinha aceitado. Ontem.', 'Sob este céu? Aceito.', 'Que seja grande como a noite.', 'Você brilha. Vamos ver se queima.'],
    entrega: ['Apago esta estrela.', 'Não é a hora. As horas são minhas.', 'O céu fecha. Eu também.', 'Deixo passar o cometa.'],
    vence: ['Não foi nada pessoal. Foi astronomia.', 'Olhe para cima. Ajuda.', 'O dia nasce. Para mim.', 'Você brilhou um bom tempo.'],
    perde: ['Isso não estava no céu. Estava em você.', 'O Espelho agora mostra o seu rosto.', 'Nasceu uma estrela. Vou precisar de um nome.', 'Vou refazer o mapa inteiro. Obrigada.', 'Que noite para estar errada.'],
  });

  // ------------------------------ as Primeiras Cidades ------------------------------
  quem('zizi', {
    ola: ['Não olha o chão, acabei de pisar!', 'Oi! Desculpa o pé. Os dois.', 'Fiz esta mesa. E a parede. E a rua.', 'Joga aí, que o tijolo está secando.', 'Quem pisa barro não tem medo de nada!'],
    volta: ['Você deixou pegada aqui, viu?', 'Pisei quarenta tijolos pensando em você.', 'Hoje o barro está no ponto!', 'Voltou! Tira o sapato e joga!'],
    boa: ['Plof! Direto na fôrma!', 'Firme feito parede!', 'Esse secou ao sol!', 'Mais um tijolo no meu muro!', 'Pisei bonito!'],
    ma: ['Escorreguei. Clássico.', 'Desmanchou na chuva.', 'Era barro mole.', 'Ih, foi o tijolo e o pé.', 'Faz outro! Barro não falta.'],
    dobra: ['Mais um andar! Dobro!', 'Pisa com os dois pés! Dobro!', 'Vamos fazer uma torre! Dobro!'],
    dobrado: ['Torre alta! Adoro! Aceito!', 'Se cair, a gente faz de novo!', 'Aceito com barro até o joelho!', 'Dobro de tijolo? É meu dia normal.'],
    entrega: ['Esse muro ia cair. Paro.', 'Deixo secar. Outro dia.', 'Tiro o pé dessa.', 'Leva o tijolo quebrado.'],
    vence: ['De pé! Meu muro ficou de pé!', 'Limpa o pé e volta amanhã!', 'Olha que vista daqui de cima!', 'Foi divertido! Você tem bom barro.'],
    perde: ['Desabou tudo! Ha! Que barulho!', 'Leva o zigurate. Eu pisei a base dele!', 'Você construiu melhor. Olha isso!', 'Amanhã o sol seca as lágrimas. E o barro.', 'Caiu, amassa, recomeça.'],
  });
  quem('puzur', {
    ola: ['Um banco. Uma mesa. Dois jogadores. Confere.', 'Sente-se a três palmos. Obrigado.', 'A medida rasa, nunca a cheia.', 'Sete rodadas. Nem uma a mais.', 'Cerveja: uma. Conversa: nenhuma.'],
    volta: ['Uma derrota. Falta uma vitória para o zero.', 'Medi o meu erro: dois dedos.', 'Aferi a balança. Podemos repetir.', 'Você consta: 1. Eu constarei: 1.'],
    boa: ['Exato.', 'Na medida.', 'Mais uma. Total atualizado.', 'Sem sobra nem falta.', 'Confere com o previsto.'],
    ma: ['Diferença de um grão.', 'Conferirei.', 'Perda dentro do tolerado.', 'Isso transbordou.', 'Arredondado para baixo.'],
    dobra: ['Duas medidas.', 'Multiplico por dois. É só isso.', 'A conta fecha melhor no dobro.'],
    dobrado: ['Duas vezes a mesma conta. Aceito.', 'O celeiro comporta. Aceito.', 'Probabilidade adequada. Aceito.', 'Aceito. Anote a hora.'],
    entrega: ['A conta não fecha. Encerro.', 'Perder um é menos que perder dois.', 'Tampo o celeiro.', 'Recolho a medida.'],
    vence: ['Resultado: correto.', 'Foi justo. Eu medi.', 'Pode conferir. Eu espero.', 'Aceite uma medida de cevada. Rasa.'],
    perde: ['Refiz a conta. Você ganhou mesmo.', 'Leve Nisaba. Ela nunca errou um grão.', 'Um desvio. Que… revigorante.', 'Pela primeira vez, faltou.', 'Hoje sirvo a medida cheia. Só hoje.'],
  });
  quem('adad', {
    ola: ['Sobe! Cuidado com a cabra. As cabras.', 'Aqui em cima o jogo é mais perto do céu.', 'Essa aí é a Rainha. Não olha nos olhos dela.', 'Quer queijo? Foi feito a dois passos daqui.', 'Mééé. Foi ela, não eu.'],
    volta: ['As cabras lembram de você. Uma não gostou.', 'A Rainha comeu as minhas tabuletas. Vim com outras.', 'Subiu a escada de novo! Pernas boas.', 'Hoje ela me disse o que jogar.'],
    boa: ['A cabra acertou!', 'De cima se vê tudo!', 'Pulo de cabrito!', 'Mééé! Isso foi um viva.', 'Encurralei!'],
    ma: ['A cabra me distraiu.', 'Fugiu pelo telhado.', 'Quem deixou o portão aberto?', 'Ela comeu a boa.', 'Ora, bode expiatório eu tenho.'],
    dobra: ['A Rainha bateu o casco: dobro!', 'Dobro! Dois cabritos na mesa!', 'Do telhado não se cai pela metade. Dobro.'],
    dobrado: ['Mééé quer dizer sim.', 'Aceito! Pastor não foge do lobo!', 'Dobro? Conto as cabras depois.', 'Ela abanou o rabo. Aceito.'],
    entrega: ['Recolho o rebanho.', 'Tem lobo nesse mato. Saio.', 'A cabra puxou a minha manga.', 'Deixo esta. Há mais nove no telhado.'],
    vence: ['Rainha, ganhamos! Não come o prêmio!', 'Desce devagar, o degrau é da cabra.', 'Quer adotar uma? Leva a que perdeu.', 'O céu viu! E dez cabras!'],
    perde: ['Eu avisei a cabra. Ela não me ouve.', 'Leva o Dumuzi. Era pastor também, coitado.', 'Vocês viram isso? Mééé. Viram.', 'Perdi para você e para o vento.', 'Volta sempre! A Rainha gostou. Eu acho.'],
  });
  quem('kubau', {
    ola: ['Já servi reis. Hoje sirvo a mim. Sente-se.', 'Coroa de um lado, caneca do outro. Jogue.', 'Conheço todo tipo de freguês. Você é do tipo três.', 'Aqui paga-se adiantado. Em coragem.',
      'Não se ajoelhe. Puxe um banco.'],
    volta: ['O freguês que saiu sem pagar. Bem-vindo.', 'Uma rainha não esquece. Uma taverneira, menos.', 'Mandei polir o trono para esta noite.', 'Pendurei a sua vitória na parede. Vou tirar.'],
    boa: ['A casa agradece.', 'Põe na conta dele.', 'Reino é isto: um gole por vez.', 'Aprendi essa atrás do balcão.', 'Ordem da rainha.'],
    ma: ['Esta foi por conta da casa.', 'Atrevido. Sirvam-lhe outra.', 'Já varri coisa pior deste chão.', 'Anote. Eu cobro.', 'Hum. Do tipo quatro, então.'],
    dobra: ['Rodada dupla. Por decreto.', 'A rainha dobra. A taverneira também.', 'Fechem a porta. Dobro.'],
    dobrado: ['Ninguém dobra a casa. Mas tente.', 'Comecei com um barril e um banco. Aceito.', 'Aceito. Que tragam a caneca grande.', 'Finalmente um freguês com sede.'],
    entrega: ['Fecho o balcão. Só este.', 'Uma rainha escolhe as suas guerras.', 'Desço do trono por um minuto.', 'Leve. Barril vazio faz mais barulho.'],
    vence: ['A casa sempre ganha. A casa sou eu.', 'Limpe a mesa antes de sair.', 'Foi bom. Diga ao próximo que eu espero.', 'Cem anos de reinado. E contando.'],
    perde: ['A coroa pesa menos hoje.', 'Leve a Primeira Tabuleta. Abra outra história.', 'Sirvam o vencedor! Eu mesma sirvo.', 'Derrubada na minha própria taverna. Lindo.', 'Tipo cinco. Só vi um até hoje: eu.'],
  });

  // ------------------------------ quem ensina e quem olha ------------------------------
  quem('velho', {
    ola: ['Ah, gente nova. Puxe o banco, esse não morde.', 'Esta mesa é mais velha que eu. E eu sou velho.', 'Vela acesa, pano limpo. Vamos com calma.', 'Sente-se. O resto se aprende sentado.',
      'Trouxe só as mãos? É o bastante.'],
    volta: ['Voltou para treinar? Bom sinal.', 'Já me ganhou uma vez. Fingi surpresa.', 'A mesa sentiu sua falta. Eu também, um pouco.', 'Mais uma com o velho? Com gosto.'],
    boa: ['Essa é antiga. Como eu.', 'Viu? Não foi força, foi hora.', 'Guarde essa na memória.', 'Anos de balcão.', 'Assim.'],
    ma: ['Isso mesmo! Assim!', 'Olhe só. Aprende depressa.', 'Boa. Muito boa.', 'Eu ensinei bem demais.', 'Essa eu mereci.'],
    dobra: ['Só para você ver como é: dobro.', 'Um susto faz bem. Dobro.', 'Dobro. Respire antes de responder.'],
    dobrado: ['Coragem! Aceito, para ver no que dá.', 'Assim é que se vive. Aceito.', 'Dobrou no velho! Aceito, aceito.', 'Meu coração aguenta. Acho.'],
    entrega: ['Saber parar também é jogar.', 'Fico por aqui. O joelho pediu.', 'Esta é sua. Bem dobrada.', 'Levanto com dignidade. E com um estalo.'],
    vence: ['Não se aprende ganhando. Outra?', 'Eu também perdi a primeira. E a segunda.', 'Quase. Faltou uma chama e uma soneca.', 'Está indo bem. Beba água.'],
    perde: ['Pronto. Já não tenho o que ensinar. Mentira.', 'Vá. O mundo tem mesas melhores que esta.', 'Ganhou do velho! Conte para todo mundo.', 'Agora sim: sente-se com os grandes.', 'Meu orgulho dói. O bom, digo.'],
  });
  quem('deus', {
    ola: ['.  .  .   ah. Você olhou para cima.', 'Eu ponho uma pedrinha. Vocês fazem uma cidade.', 'Não bata no vidro. Fui eu que ensinei isso.', 'Vi todas as suas partidas. Todas.', 'Aqui fora é grande. E quieto.'],
    volta: ['Você voltou. As formigas nunca voltam.', 'Limpei o vidro para te ver melhor.', 'Contei aos outros de você. Não há outros.', 'Joguei sozinho desde então.'],
    boa: ['Desculpe. Tenho a mão pesada.', 'Só movi um grão.', 'Vocês chamam isso de destino.', 'Foi um sopro. Só um sopro.', 'Choveu aí dentro, não foi?'],
    ma: ['Oh.', 'Você me mordeu. Que coisa pequena e linda.', 'Faça de novo. Devagar.', 'Isso eu não pus aí.', 'Encostei o olho no vidro para ver.'],
    dobra: ['E se eu inclinar o mundo? Um pouco só.', 'Aproximo a lâmpada. Dobro.', 'Segurem-se.'],
    dobrado: ['Uma formiga me desafia. Que dia bom.', 'Aceito. Nunca me pediram nada tão grande.', 'Você sabe o meu tamanho? Aceito.', 'O vidro embaçou. Fui eu. Aceito.'],
    entrega: ['Recolho a mão. Olhe como fica claro.', 'Não quero quebrar nada.', 'Fique com esta. Eu fico olhando.', 'Tampo a luz e volto depois.'],
    vence: ['Não fique triste. Eu ponho açúcar.', 'Recomeça. Vocês sempre recomeçam.', 'Eu gosto de vocês. Era para dizer antes.', 'Amanhã limpo o vidro e jogamos de novo.'],
    perde: ['Então é assim que se sente. Pequeno. Bom.', 'Leve a minha mão. Seja gentil com ela.', 'Obrigado por olhar de volta.', 'Do lado de fora, também há um vidro.', 'Ganhou do deus. Agora cuide do formigueiro.'],
  });

  // ------------------------------ as portas ------------------------------
  F.de = k => D[k] || D.velho;
  const ult = {};
  F.diz = (k, momento, x) => {
    const l = F.de(k)[momento]; if (!l || !l.length) return ''; let i = Math.floor((x == null ? Math.random() : x) * l.length) % l.length;
    const c = k + momento; if (l.length > 1 && ult[c] === i) i = (i + 1) % l.length; ult[c] = i; return l[i];
  };
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
