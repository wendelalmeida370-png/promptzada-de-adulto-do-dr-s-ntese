# exemplo: one picture made with the bench, start to finish (4 s). The feathered serpent, from the painter's hand of the Aztec hall.
#   VENV/bin/python oficina/exemplo.py            → $TAB_RASCUNHO/exemplo/quetzalcoatl.png (and its three files in arte/cartas/exemplo: do not commit them)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carta import *
from asteca_figuras import *                                          # (serpente, onca, quetzal, voluta, joia, flor … and the colours: VERM, TURQ, OCRE …)


def quetzalcoatl():
    T = nova('#a8321f', 5); T.pena = .30; ln = .0042                   # (the sheet: 0.80 × 0.90 m, y up; pena: how much the line swells to one side)
    T.mancha(caixa(-1, -1, 2, 2), ('#b4402a', '#7a1f16', (.42, .52), .62))
    for r, c in ((.40, '#e0a650'), (.355, '#efdcae'), (.30, '#d9843c')): T.mancha(bola(.42, .50, r, n=90), c)
    for i in range(24): a = 2 * pi * i / 24; T.mancha(mo.poe([(.31, -.016), (.350, 0), (.31, .016)], .42, .50, a), VERM if i % 2 else OCRE2)
    P_ = ab([(.80, .02), (.62, .10), (.40, .06), (.20, .10), (.09, .27), (.17, .45), (.38, .49), (.55, .42), (.66, .47), (.64, .60), (.50, .665), (.40, .67)], 30)
    serpente(T, P_, .052, -1, .010, TURQ, TURQ2, (OCRE, VERM), (PLUMA, PLUMA2), CREME, 1.6, .44, ln, True, 4.4, True, True, 4)
    return acaba(T)


if __name__ == '__main__': banca('exemplo', dict(quetzalcoatl=quetzalcoatl))
