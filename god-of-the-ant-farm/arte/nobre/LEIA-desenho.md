# A oficina do desenho (V6)

A arte plana dos salões: as molduras, os frisos, os caixotões, os mosaicos, as pinturas e as pedras. Tudo é **desenho em metros**
que a oficina entalha, assenta em seixos ou pinta; de cada um saem as três figuras que o motor lê — a cor, o relevo (as normais) e o
ORM (sombra, aspereza, metal) —, e o `pacote.py` as grava. Nada é baixado, nada é copiado de uma obra; nada aqui toca o mundo.

| arquivo | o que faz |
|---|---|
| `relevo.py` | a folha (`Folha`) em que se entalha: `mascara` desenha, `poe`/`cava` dão altura com um perfil (`redondo`, `chanfro`, `cordao`, `folha`), `perfil` corre uma moldura, `pinta` dá cor, aspereza e metal, `gasta` põe a poeira nos fundos e lustra as quinas, `assa` tira as três figuras; `ver` é a olhada honesta, com luz de lado e de cima |
| `motivos.py` | o vocabulário: `meandro`, `greca`, `onda`, `espirais`, `tranca`, `agua`, `ovos`, `contas`, `denticulos`, `folhas_agua`, `palmeta`, `lotus`, `acanto`, `roseta`, `sol`, `louro`, `escamas`, `guirlanda`, `gavinha` (a rama com flores), `flor`; e os traços (`fita`, `espiral`, `bez`, `curva`, `poe`) |
| `gente.py` | as pessoas desenhadas: `cabeca` (o perfil, o cabelo — curto, crespo, longo, coque, tranças, preso, calvo —, a barba, a fita, o louro, o véu, o chapéu, o elmo, a criança), `punho` (a mão fechada em volta do que segura), e a roupa sobre o corpo do jogo — `tunica`, `peplo`, `manto`, `capa`, cada prega com a sua altura —; `vulto` veste um corpo posado, `Pessoa` o põe inteiro num quadro pintado (o rosto, os braços, as mãos por cima) |
| `feras.py` | as feras desenhadas: `cabeca_leao` (a juba em mechas), `cabeca_grifo`, `penas`, `asa` (as três fileiras), `cabeca_cao` |
| `figura.py` | os corpos: `figuras` (pede ao jogo as pessoas na pose que se diz), `cavalo`, `felino` (com `desenhada=True` ele só tem o pescoço: a cabeça é do `feras.py`), o `Barro` para o resto (carros, escudos, vasos) e a `Cena`, que põe um diante do outro em baixo-relevo (`Cena.cabeca` entalha nela uma cabeça desenhada) |
| `figuras.js` | (Node) tira do jogo os corpos posados |
| `cortejo.py` | a procissão de um friso, de qualquer povo: uma lista de quem vai onde e como (`cavalo(…)`, `gente(…)`), com as tintas do povo (`TINTAS`) |
| `entrelaco.py` | o entrelaçado, de qualquer povo: as fitas de uma `Trama` (uma linha com a sua largura) passam por cima e por baixo umas das outras sozinhas; devolve a altura, de quem é cada ponto, o caminho ao longo e de lado (para as escamas, os sulcos, as contas) |
| `mosaico.py` | `assenta`: um desenho em cores vira pedras de verdade, em fiadas que seguem os contornos, cada uma com o seu tom e a sua barriga (`tipo='seixo'` ou `'tessela'`) |
| `afresco.py` | `Mural`: a parede caiada, a tinta com o rastro do pincel (`chapa`), a sombra riscada, a linha da mão (`linha`), as trincas, o gasto e os pedaços caídos perto do chão (`tempo(pe=…)`); `marmore` e `veios` (a fratura: a linha aberta que segue o rumo da pedra, quebra, abre em duas e morre) e `lajes` (o piso polido); o `Quadro`, que pinta as figuras em tons chapados com contorno |
| `tela.py` | a folha para quem desenha pelo contorno (o egípcio, o asteca): a `Tela` pinta e entalha na mesma passada — `forma` (a tinta chapada, o nível, a borda arredondada, a linha), `ouro`, `linha`, `mancha`, `dentro` (recorta), `em` (o lugar de uma figura, com as medidas dela); `T.pena` faz a linha engrossar para um lado, como a do pincel; `pena`, `asa`, `escamas_em`; no fim, `folha()` e `tempo()`. Uma faixa que corre a volta toda desenha-se bem além das duas pontas (L-2576) |
| `oficina.py` | a bancada de todos: as tiras (`Oficina.tira`), as corridas (`ovo_dardo`, `contas`, `grinalda`), o que se sobrepõe (`camadas`, `folhagem`, `volta`), a folha com várias faixas (`empilha`), a faixa de figuras que não se corta na emenda (`banda`), e a linha de comando inteira (`banca`: fazer, olhar, conferir, pesar, gravar) |
| `prancha.py` | a prancha do vocabulário, abaixo |
| `povos/<povo>_plano.py` | só o que é do povo: as cores, as molduras, as cenas, o peso de cada figura. O do grego é o molde |

![o vocabulário](prancha-motivos.jpg)

## Fazer

```
NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/grego_plano.py friso      # faz um, guarda os números e a olhada (friso.png)
NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/grego_plano.py --pesa     # faz o que falta e pesa o pacote, sem tocar no jogo
NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/grego_plano.py --grava    # faz o que falta e escreve js/nobre-grego-2.js
```

(o VENV pede numpy, scipy, Pillow e skia-python; o conjunto inteiro leva uns dez minutos numa máquina livre)

## Um povo novo, pelo molde

```python
from oficina import Oficina, M, folhagem, camadas, volta
from cortejo import cortejo, cavalo, gente, T_, P_, M_, K_, TINTAS
of = Oficina('egipcio', pedra='#d9c39a', fundo='#1f5a66', ouro='#f0c674', volta=5.4)          # a pedra, o fundo do ornato, o ouro do povo
def ovos(ppm): F = of.tira(.12, 16, ppm); F.perfil([(0, 0), …]); of.contas(F, .017, .0095, 90); of.ovo_dardo(F, .034, .106, 72); return of.acaba(F)
def faixas(P): return of.empilha([('ovos', .12, ovos), …], 1024, 5.4, 'faixas', P)
CENA = [('cav', 1.7, cavalo('canter', 11, 'baio'), gente(cor='mar', cab=dict(barba=.4), lanca=.6)), ('pe', 4.7, gente(fem=1, veste=[P_()], leva='bandeja')), …]
def friso(P): return of.empilha([('friso', 1.0, of.banda('friso', 8., 1., lambda F, pedra: cortejo(CENA, F, of.dir + '/g-friso', pedra, TINTAS), MOLDE))], 256, 8., 'friso', P)
FAZ = dict(faixas=faixas, friso=friso); GUARDA = dict(faixas=dict(heroi=1, a=('webp', 66), n=('webp', 42), o=('webp', 32)), …)
if __name__ == '__main__': of.banca(FAZ, GUARDA, sufixo='-2')
```

1. **As faixas:** cada moldura é uma função `faz(ppm)` que devolve uma `Folha`; o `empilha` as põe na mesma figura e diz os nomes ao pacote.
   Um número inteiro de repetições no comprimento, senão a emenda aparece. O que tem folhas umas sobre as outras vai em camadas
   (`camadas`, `folhagem`, `grinalda`): um degrau e uma fresta escura entre cada uma, ou vira um cano liso.
2. **O friso:** 8 m sem duas figuras iguais — a pose, a roupa, o cabelo, o que cada um leva, para onde olha; alguém de volta para trás, uma
   criança, dois que conversam. A ordem manda no baixo-relevo: de trás para a frente. A cena começa e acaba no fundo (a `banda` recusa a
   figura que passa da ponta).
3. **As cabeças e as mãos se desenham** (`gente.py`, `feras.py`); o corpo do jogo dá só a pose. O rosto fica livre: nem o braço dele, nem a
   juba do bicho por cima (`shRp` ≈ −3,4 com `elR` ≈ 1,1 é o braço erguido por trás da cabeça).
4. **O mosaico:** o desenho em poucas cores chapadas (três tons por matéria), as linhas em `Quadro.fio`; a pedra de 1,1 cm não conta nada
   menor que 2,5 cm — um olho precisa de quatro ou cinco pedras, ou não é um olho. O campo que ladrilha não tem uma pedra que se destaque:
   ela conta as repetições para quem olha ao longo do chão.
5. **A pintura:** o fundo, as figuras, o ouro, a moldura e só no fim o `tempo` — a trinca passa por cima de tudo. A tinta por cima do ouro
   apaga o metal (`pinta`, `chapa`); a bancada recusa metal debaixo de tinta que não é cor de metal.
6. **O peso:** o `GUARDA` diz, por figura, (formato, qualidade[, quantas vezes a finura é afinada antes]) da cor, do relevo e do ORM. O WebP
   guarda dois dos três canais do relevo pela metade, seja qual for a qualidade: serve às molduras e à tinta, **nunca às pedras miúdas** — o
   relevo dos seixos vai em JPEG 4:4:4, inteiro (T-2418). A bancada mede a inclinação antes e depois e recusa quem perde mais de um décimo.
7. **O que o olho pega:** o ouro só nas quinas e nos centros (um décimo, não mais); o fundo escuro atrás do relevo claro; a poeira neutra,
   nunca amarela; a figura olhada de longe, na luz do salão, antes de ser olhada de perto.

## O grego

| nome | o que é | tamanho |
|---|---|---|
| `rodape` `moldura` `meandro` `denticulo` `cornija` `ovos` `arquitrave` `batente` `degrau` | as molduras (figura `faixas`, 5,4 m de volta) | 0,12 a 0,50 m |
| `friso` e `friso-2` | a cavalgada, em **duas faixas diferentes** de 8 m: usadas uma depois da outra dão 16 m sem repetir | 1,0 m |
| `borda-ondas` `borda-flores` | as bordas do tapete de seixos | 0,30 e 0,60 m |
| `ortostato` `reboco` `marmore` `seixo` `caixao` | o que ladrilha: as lajes cinzentas, o reboco vermelho em blocos, o piso, o campo do tapete, um caixotão inteiro | 3,3 × 1,1 · 2,4 · 2,4 · 0,92 · 1,4 m |
| `emblema` | a caçada ao leão, em seixos | 3,2 × 3,2 m |
| `painel-trono` | os dois grifos e a palmeira, pintados | 3,0 × 3,4 m |
