# A oficina da gente

O patch G («A gente e os bichos sublimes»; o plano é o `planos/gente-e-bichos.md`, o contrato o `planos/gente-e-bichos-contrato.md`)
esculpe aqui as cabeças, os corpos e os bichos novos. Três regras de sempre: tudo por código nosso, sem malha, foto nem dado de fora
(D-549); nenhum rosto de pessoa real; **o barro antes da tinta** — nada recebe pele, cabelo ou pano antes de a forma convencer em cinza.

- **`barro.py` (com o `barro.c`) — o estúdio de barro.** Uma peça sem tinta, nas mesmas oito voltas e nas mesmas três luzes de todas
  (o ateliê, o fogo de lado, o sol do meio-dia), para que um rosto, um corpo ou um cavalo sejam julgados só pela forma. Não usa placa nem
  Blender: o que cada ponto vê do céu é achado uma vez, em quinhentas direções, e qualquer luz é uma soma sobre elas; a lâmpada tem quarenta raios só seus (`Cena.lampada`),
  porque com meia dúzia a borda da sombra saía em dentes.
  `python arte/gente/barro.py SAIDA.png MODELO.npz [MODELO.npz …] [vistas=frente,perfil] [luzes=atelie,fogo,sol] [lado=420] [dirs=512]`
  (meio minuto a folha inteira; `dirs=160` e uma vista só, segundos). Um modelo é um `.npz` com `v` (metros, +y para cima, o rosto para
  +z), `f` (triângulos ou quadros) e, se quiser, `n`, `c` (a cor, linear) e `k` (a aspereza). Num roteiro: `barro.folha`,
  `barro.Cena(...).foto(...)`, `barro.filme(...)` (um clipe em barro, com `barro.chao` para a sombra do pé).
- **`cabeca.py` (com o `cabeca.c` e o `trama.c`) — a cabeça mestra.** Um corpo de barro contínuo, feito de números: `mestra` (o osso
  e a carne), `familia` (o que o pai e a filha têm igual), `anos` (o que a idade faz), as rugas, os cordões do pescoço, as sobrancelhas
  fio a fio, o cabelo e o pano (a túnica dos dois, a toga dele: `toga_*`); `pessoa` junta tudo. Uma ruga é carne antes de ser risco: dois
  rolos, e o sulco só onde eles se encontram (`rugas_dele`). A face dela é cortada por moldes, como faz um escultor: `FACE_DELA`
  diz quanto a pele avança a cada altura e a cada distância do meio, e a `talha` põe o que falta, igual dos dois lados (não toca o nariz
  nem a boca). A linha entre os lábios é um sulco liso (`boca_fundo`), nunca um corte direito. O cabelo curto dele é uma camada que nasce do zero na linha
  do cabelo (`casaco_*`, `borda`) com mechas deitadas nela, nenhuma com vão por baixo (`cai`), e que perto da borda se afundam
  inteiras na pele (`mechas_na_borda`); as pregas do pano são uma a uma (`H['pregas']`:
  onde, largura, fundura, de onde a onde, a queda, a forquilha); o cabelo dela é penteado num plano (da risca ao nó, da
  testa à nuca), como uma folha pintada, e assentado na cabeça (`penteado`, `poe_manto`). A malha sai fina do campo e é tecida de novo
  em triângulos iguais (`trama.c`, `tece`): miúda no olho, na linha da boca e nas mechas, larga na pele lisa e no pano. Nenhum triângulo
  fica dobrado por cima do vizinho (`descola`, `desdobra`; o programa diz quantos): onde duas paredes quase se tocam, cada uma tem os seus
  pontos. Quem precisa da forma lê o campo (`campo`, `pousa`), nunca esta malha.
  `python arte/gente/cabeca.py PASTA [um|dois] [passo=.62] [teto=390000]` faz os dois bustos (a entrega é a de `passo=.66`; vinte
  minutos cada com a máquina muito ocupada, muito menos com ela livre; os modelos ficam fora do repositório). **`medidas.py`** mede os dois contra as medidas pedidas.
- **`criticas/`** — o parecer de quem não fez, volta por volta.
