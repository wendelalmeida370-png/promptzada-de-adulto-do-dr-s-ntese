# A oficina do desenho (V6)

A arte plana dos salões: as molduras, os frisos, os caixotões, os mosaicos, as pinturas e as pedras. Tudo é **desenho em metros**
que a oficina entalha, assenta em seixos ou pinta; de cada um saem as três figuras que o motor lê — a cor, o relevo (as normais) e o
ORM (sombra, aspereza, metal) —, e o `pacote.py` as grava. Nada é baixado, nada é copiado de uma obra; nada aqui toca o mundo.

| arquivo | o que faz |
|---|---|
| `relevo.py` | a folha (`Folha`) em que se entalha: `mascara` desenha, `poe`/`cava` dão altura com um perfil (`redondo`, `chanfro`, `cordao`, `folha`), `perfil` corre uma moldura, `pinta` dá cor, aspereza e metal, `gasta` põe a poeira nos fundos e lustra as quinas, `assa` tira as três figuras; `ver` é a olhada honesta, com luz de lado e de cima |
| `motivos.py` | o vocabulário: `meandro`, `greca`, `onda`, `espirais`, `tranca`, `agua`, `ovos`, `contas`, `denticulos`, `folhas_agua`, `palmeta`, `lotus`, `acanto`, `roseta`, `sol`, `louro`, `escamas`, `guirlanda`, `gavinha` (a rama com flores), `flor`; e os traços (`fita`, `espiral`, `bez`, `curva`, `poe`) |
| `figura.py` | gente e bichos para o relevo e para a pintura: `vulto` (uma pessoa do próprio jogo, vestida, na pose que se pede), `cavalo`, `felino` (o leão, o grifo, com asas), `panejado` (o pano que voa), o `Barro` para o resto (carros, escudos, vasos) e a `Cena`, que põe um diante do outro em baixo-relevo |
| `figuras.js` | (Node) tira do jogo os corpos vestidos e posados que o `vulto` usa |
| `mosaico.py` | `assenta`: um desenho em cores vira pedras de verdade, em fiadas que seguem os contornos, cada uma com o seu tom e a sua barriga (`tipo='seixo'` ou `'tessela'`) |
| `afresco.py` | `Mural`: a parede caiada, a tinta com o rastro do pincel (`chapa`), a sombra riscada, a linha da mão (`linha`), as trincas e o gasto (`tempo`); `marmore` (o veio) e `lajes` (o piso polido); o `Quadro`, que pinta as figuras do barro em tons chapados com contorno — para a pintura e para o risco de um mosaico |
| `povos/grego_plano.py` | o conjunto grego, que é o molde dos outros cinco |

## Fazer

```
NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/grego_plano.py friso      # faz um, guarda os números e a olhada (friso.png)
NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/grego_plano.py --pesa     # faz o que falta e pesa o pacote, sem tocar no jogo
NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/grego_plano.py --grava    # faz o que falta e escreve js/nobre-grego-2.js
```

(o VENV pede numpy, scipy, Pillow e skia-python; o conjunto inteiro leva uns dez minutos numa máquina livre)

## Um povo novo, pelo molde

1. Um arquivo `povos/<povo>_plano.py` com as suas cores e as suas funções, uma por figura, e o `FAZ`, o `GUARDA` e o fim iguais aos do grego.
2. **As faixas:** cada moldura é uma função `faz(ppm)` que devolve uma `Folha`; o `empilha` as põe na mesma figura e diz os nomes ao pacote.
   Um número inteiro de repetições no comprimento, senão a emenda aparece.
3. **O friso:** 8 m sem duas figuras iguais. Quem manda no baixo-relevo é a ordem — de trás para a frente, cada peça `Cena.por` com a
   altura dela por cima do que cobre. A mão que segura algo fica fechada (`grip=1`), e a haste passa pelo punho (`J['punhoD']`).
4. **O mosaico:** o desenho em poucas cores chapadas (três tons por matéria), as linhas em `Quadro.fio`; a pedra de 1,1 cm não conta nada
   menor que 2,5 cm — um olho precisa de quatro ou cinco pedras, ou não é um olho.
5. **A pintura:** o fundo, as figuras (`Quadro.por` com `traco` ≈ 0,25: o pincel leva um tom para dentro do outro), o ouro, a moldura e só
   no fim o `tempo` — a trinca passa por cima de tudo.
6. **O peso:** o `GUARDA` diz, por figura, a qualidade em WebP da cor, do relevo e do ORM e quantas vezes a finura é afinada antes (os
   seixos: 1,8). Um conjunto inteiro cabe em 5 MB; em JPEG 4:4:4 eram 14,7 (T-2418). Compare sempre com o original, na luz e ampliado.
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
