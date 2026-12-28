# asteca_todas: every picture of the Aztec tablets by its key, whichever file paints it; the sheets of all of them.
#   bash py.sh oficina/povos/asteca_todas.py [KEY …] [--meio | --folha]      (faces: rosto:KEY)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asteca_liso import *
import importlib.util


def _nosso(nome):
    """One of our own files by its place (the palaces' workshop has an asteca_b too)."""
    e = importlib.util.spec_from_file_location('tab_' + nome, os.path.join(os.path.dirname(os.path.abspath(__file__)), nome + '.py')); m = importlib.util.module_from_spec(e); e.loader.exec_module(m); return m


asteca_a, asteca_b, asteca_c, asteca_fim, asteca_rostos = (_nosso(n) for n in ('asteca_a', 'asteca_b', 'asteca_c', 'asteca_fim', 'asteca_rostos'))

ORDEM = ('quetzalcoatl huitzilopochtli tlaloc tezcatlipoca coatlicue tonatiuh mictlantecuhtli xipe aguia jaguar xochiquetzal ahuizotl cipactli chalchiuhtlicue xiuhcoatl '
         'macuahuitl xolotl sacerdote fogonovo eclipse mixcoatl coyolxauhqui itzpapalotl ehecatl centeotl jogador quetzal axolote espelho').split()
TODAS = {}
for m in (asteca_a, asteca_b, asteca_c, asteca_fim): TODAS.update(m.FAZ)
FAZ = {k: TODAS[k] for k in ORDEM}; ROSTOS = asteca_rostos.FAZ

if __name__ == '__main__':
    if '--folha' in sys.argv: folha('asteca', FAZ, 'cartas', 6, 300, 'folha-final'); folha('asteca', ROSTOS, 'gente', 4, 440, 'folha-rostos')
    else:
        pede = [a for a in sys.argv[1:] if not a.startswith('--')]; op = [a for a in sys.argv[1:] if a.startswith('--')]
        for onde, faz, ks in (('cartas', FAZ, [k for k in pede if ':' not in k]), ('gente', ROSTOS, [k[6:] for k in pede if k.startswith('rosto:')])):
            if ks: sys.argv = [sys.argv[0]] + ks + op; banca('asteca', faz, onde)
