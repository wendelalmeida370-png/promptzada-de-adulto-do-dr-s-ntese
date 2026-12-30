# Guardado

O que uma frente parada deixou feito e ainda não está no jogo. Tudo é trabalho nosso, por código nosso; nada foi baixado. A página do jogo não leva esta pasta.

| O quê | Para que serve | Onde se retoma |
|---|---|---|
| `rosto/um.npz`, `rosto/dois.npz` | As cabeças esculpidas do pai e da filha (olhos a 1,700 m, o rosto para +z) | `arte/gente/cabeca.py`, `arte/gente/barro.py`; a onda 3 do patch G |
| `maos/*.npz` | Os braços e as mãos dos dois, e a caneca na mão | `arte/gente/mao.py` |
| `cavalo/cavalo.npz`, `cavalo/medidas.txt` | O cavalo novo, com o pelo, pronto para virar pacote | `arte/gente/cavalo/`, `qa/gente-pacote.js` |
| `taverna/*.webp`, `taverna/programas/*.py` | As folhas grandes das obras da taverna e os programas que as pintam. No norte, no Egito, no polvo e na Grécia a luz está pintada na folha: o jogo quer uma versão limpa | `planos/interiores-3-onda-t.md` |
| `ramos-por-juntar.bundle` | Cinco ramos de código por juntar ao tronco: `a2-poder` (as armas na parede), `a1-c` (as plantas do palácio), `g0-d1` (a física do pano), `gente-cabeca-q`, `gente-junta-3` | `git fetch god-of-the-ant-farm/arte/guardado/ramos-por-juntar.bundle a2-poder:a2-poder` (e os outros, um a um) |

Quando uma destas coisas entrar no jogo, tire-a daqui no mesmo commit.

As anotações e as ferramentas de trabalho não vêm para cá: estão numa página privada do dono no claude.ai, «Oficina guardada» (o `leia.txt` dela diz como se abre).
