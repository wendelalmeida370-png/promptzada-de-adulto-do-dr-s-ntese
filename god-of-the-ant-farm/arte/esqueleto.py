# esqueleto: the bones and the measures of a person, as js/esqueleto.js has them — the one place where they are written
# (D-1461). The game's own file says them (it prints its two tables as JSON when Node runs it): nothing copied here.
#   from esqueleto import HOJE, MED, OSSOS, NOVO
#   HOJE   today's table: {'versao', 'med', 'ossos'} — MED its measures, OSSOS its 45 names in the mesh's order
#   NOVO   the 96 places of the new body: {'versao', 'n', 'med', 'ossos'} (each: i, nome, apelido, pai, lado, p, q, nivel, jeito)
import json, os, subprocess

_JS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'js', 'esqueleto.js')
NOVO = json.loads(subprocess.run(['node', _JS], check=True, capture_output=True, text=True).stdout)
HOJE = NOVO.pop('hoje')
MED = HOJE['med']
OSSOS = [b['nome'] for b in HOJE['ossos']]
