# moveis_tabela: which model each people's piece is (the interiors 2.0, the front P2, D-710, D-711) — for each kind of the plan's
# catalogue that has models: its sizes (the plan's, w × d × h in metres: int-moveis.js and planos/interiores-2-contrato.md §4 —
# the same numbers the plan places, or the piece would not fit its rectangle), and its styles, each made by a builder and used by
# the peoples listed (the first gives the model its name; 'povo~var' is a variant of that people: ~rico, the rich house's). Every
# kind is someone's for each of the six peoples: no piece of a tavern falls back to the boxes. Three kinds are no piece of the
# plan's catalogue but parts the 3D adds: the amphora (anfora, what the rack shows), the flue over a hearth's hood (chamine), the
# leaf of a door (folha). arte/blender/moveis.py reads it; the game reads what it wrote (js/movelmesh.js: G.MOVEIS.alias).
from moveis_pecas import CIVS, PART_ORDER, COR, RUGO, banquinho, cadeira
from moveis_mesas import mesa_redonda, mesa_longa, banco
from moveis_bar import balcao, balcao_alvenaria, prateleira_bar, anforeira, anfora, barril, cuba, pipas
from moveis_fogo import lareira, chamine, forno_barro, fogao_comal, fogo_comprido
from moveis_quarto import estrado, lampadario, cama
from moveis_porta import folha
from moveis_casa import mesa_terreiro, talha, lar, esteira
from moveis_lar import fogao, lenha, fogareiro, lareira_redonda, tres_pedras, fogo_casa, forno_cupula, lareira_baixa, fogo_canto
from moveis_guarda import jarros, arca, cesto, cesto_pendurado, nicho, prateleira_parede, tabua_trouxa
from moveis_morada import mesa_parede, mesa_casa, banco_comer, banco_fundo, esteira_comer, mo_banco, metate, banco_cama, berco, tear, tear_pano
from moveis_povo import quadro_larario, edicula, regua_tacas, cama_altar, nicho_bustos, altar_miniaturas, poste_entalhado, tronco_pintado, plataforma, parede_maos, parede_oficio, escada_mao, parapeito, poco, varal

ALL = ['romano', 'classico', 'grego', 'egipcio', 'nordico', 'asteca']
TABLE = [
    # ---- the tavern's own (planos/interiores-2-contrato.md §4) ----
    ('banquinho', [(0.40, 0.40, 0.45)], {'romano': ['romano', 'classico'], 'grego': ['grego'], 'egipcio': ['egipcio'], 'tripe': ['nordico'], 'asteca': ['asteca']}, banquinho),
    ('mesa-redonda', [(0.90, 0.90, 0.74)], {'delphica': ['romano', 'classico'], 'monopodio': ['romano~rico', 'classico~rico'], 'grego': ['grego'], 'papiro': ['egipcio'], 'nordico': ['nordico'], 'asteca': ['asteca']}, mesa_redonda),
    ('mesa-taverna', [(1.60, 0.80, 0.74)], {'romano': ['romano', 'classico'], 'romano-rico': ['romano~rico', 'classico~rico', 'grego~rico'], 'grego': ['grego'], 'egipcio': ['egipcio'], 'cavalete': ['nordico'], 'asteca': ['asteca']}, mesa_longa),
    ('banco', [(1.40, 0.35, 0.45), (1.10, 0.35, 0.45)], {'tabuas': ['romano', 'classico'], 'grego': ['grego'], 'egipcio': ['egipcio'], 'meio-tronco': ['nordico'], 'asteca': ['asteca']}, banco),
    ('cadeira', [(0.50, 0.50, 0.45)], {'catedra': ['romano', 'classico'], 'klismos': ['grego'], 'egipcio': ['egipcio'], 'nordico': ['nordico'], 'icpalli': ['asteca']}, cadeira),
    ('balcao', [(1.80, 0.60, 1.00)], {'painel': ['romano', 'classico'], 'grego': ['grego'], 'egipcio': ['egipcio'], 'tabuas': ['nordico'], 'asteca': ['asteca']}, balcao),
    ('balcao-alvenaria', [(2.40, 1.60, 1.00)], {'termopolio': ALL}, balcao_alvenaria),
    ('prateleira-bar', [(1.80, 0.40, 1.90)], {'estante': ['romano', 'classico'], 'grego': ['grego'], 'egipcio': ['egipcio'], 'nordico': ['nordico'], 'asteca': ['asteca']}, prateleira_bar),
    ('anforeira', [(1.20, 0.50, 1.10)], {'suporte': ['romano', 'classico', 'grego', 'egipcio', 'nordico'], 'asteca': ['asteca']}, anforeira),
    ('barril', [(0.60, 0.60, 0.90)], {'aduelado': ['romano', 'classico', 'grego', 'nordico'], 'jarra': ['egipcio', 'asteca']}, barril),
    ('lareira', [(1.40, 0.60, 1.20)], {'focus': ['romano', 'asteca'], 'chamine': ['classico', 'nordico'], 'eschara': ['grego', 'egipcio']}, lareira),
    ('forno-barro', [(1.00, 1.00, 1.10)], {'colmeia': ['egipcio', 'romano', 'classico', 'grego', 'nordico', 'asteca']}, forno_barro),
    ('fogao-comal', [(1.20, 0.70, 0.60)], {'tlecuilli': ['asteca', 'romano', 'classico', 'grego', 'egipcio', 'nordico']}, fogao_comal),
    ('fogo-comprido', [(3.00, 0.90, 0.30), (1.00, 0.55, 0.26)], {'lareira-longa': ['nordico', 'romano', 'classico', 'grego', 'egipcio', 'asteca']}, lambda st: lambda M, w, d, h: (fogo_comprido(st) if w > 2 else fogo_casa('entre-pedras'))(M, w, d, h)),
    ('estrado-musico', [(1.60, 1.20, 0.25)], {'tablado': ['romano', 'classico'], 'grego': ['grego'], 'egipcio': ['egipcio'], 'nordico': ['nordico'], 'asteca': ['asteca']}, estrado),
    # ---- the pieces of before the tavern uses (int-moveis.js, their sizes) ----
    ('mesa', [(1.10, 0.70, 0.75)], {'romano': ['romano', 'classico'], 'grego': ['grego'], 'egipcio': ['egipcio'], 'cavalete': ['nordico'], 'asteca': ['asteca']}, mesa_longa),
    ('cuba', [(1.00, 1.00, 1.10)], {'aduelada': ['romano', 'classico', 'grego', 'nordico'], 'barro': ['egipcio', 'asteca']}, cuba),
    ('pipas', [(1.40, 0.80, 1.00)], {'berco': ['romano', 'classico', 'grego', 'nordico'], 'jarras': ['egipcio', 'asteca']}, pipas),
    ('lampadario', [(0.45, 0.45, 1.60)], {'candelabro': ['romano', 'classico', 'grego'], 'egipcio': ['egipcio'], 'nordico': ['nordico'], 'asteca': ['asteca']}, lampadario),
    ('cama', [(0.90, 1.95, 0.50)], {'lectus': ['romano', 'classico', 'grego'], 'egipcio': ['egipcio'], 'nordico': ['nordico'], 'asteca': ['asteca']}, cama),
    ('cama-casal', [(1.40, 1.95, 0.55)], {'lectus': ['romano', 'classico', 'grego'], 'egipcio': ['egipcio'], 'nordico': ['nordico'], 'asteca': ['asteca']}, cama),
    # (the chest: 0,86 across, so that the small one of a room upstairs, 0,68 × 0,45, and the alcove's, 0,90 × 0,39, are it too, a little drawn in: js/movel3d.js FIT)
    ('arca', [(0.86, 0.50, 0.55)], {'romano': ['romano'], 'classico': ['classico'], 'grego': ['grego'], 'egipcio': ['egipcio'], 'nordico': ['nordico'], 'petlacalli': ['asteca'],
                                    'romano+': ['romano~rico'], 'classico+': ['classico~rico'], 'grego+': ['grego~rico'], 'egipcio+': ['egipcio~rico'], 'nordico+': ['nordico~rico']}, lambda st: arca(st.rstrip('+'), st.endswith('+'))),
    # ---- what the tavern of today still has (the plan's pieces of before, int-moveis.js: also the houses') ----
    ('mesa-terreiro', [(2.20, 1.70, 0.75)], {'tabuas': ['romano', 'classico', 'egipcio'], 'grego': ['grego'], 'cavalete': ['nordico'], 'asteca': ['asteca']}, mesa_terreiro),
    ('talha', [(0.60, 0.60, 1.20)], {'pithos': ['romano', 'classico', 'grego', 'nordico'], 'zir': ['egipcio'], 'olla': ['asteca']}, talha),
    ('jarros', [(0.88, 0.50, 0.78)], {'anforas': ['romano'], 'potes': ['classico'], 'pitoi': ['grego'], 'zires': ['egipcio'], 'barricas': ['nordico'], 'ollas': ['asteca']}, jarros),
    ('fogao', [(1.20, 0.60, 0.90)], {'arco': ALL}, fogao), ('lenha', [(1.00, 0.50, 0.90)], {'pilha': ALL}, lenha),
    ('lar', [(0.80, 1.20, 0.25), (4.00, 1.00, 0.25)], {'pedras': ALL}, lar),
    ('esteira', [(0.72, 1.80, 0.06)], {'junco': ['romano', 'classico', 'grego', 'egipcio', 'asteca'], 'pele': ['nordico']}, esteira),
    ('esteira-casal', [(1.25, 1.85, 0.08)], {'junco': ['romano', 'classico', 'grego', 'egipcio', 'asteca'], 'pele': ['nordico']}, esteira),
    # ---- the houses of ordinary people (the wave B: planos/interiores-3-onda-b.md §5.1; the front B5, D-1542) ----
    # (the fires, each people's own; the little one against a wall has the face of each)
    ('fogareiro', [(0.60, 0.60, 0.50)], {'tambor': ['romano', 'grego', 'classico', 'nordico'], 'ferradura': ['egipcio', 'asteca']}, fogareiro),
    ('lareira-redonda', [(0.70, 0.70, 0.27)], {'hestia': ['grego', 'romano', 'classico', 'egipcio', 'nordico', 'asteca']}, lareira_redonda),
    ('tres-pedras', [(0.70, 0.70, 0.30)], {'tenamaxtle': ['asteca', 'romano', 'classico', 'grego', 'egipcio', 'nordico']}, tres_pedras),
    ('forno-cupula', [(0.90, 0.90, 0.85)], {'colmeia-baixa': ['classico', 'romano', 'grego', 'egipcio', 'nordico', 'asteca']}, forno_cupula),
    ('lareira-baixa', [(0.70, 0.55, 0.20)], {'cercadura': ['classico', 'romano', 'grego', 'egipcio', 'nordico', 'asteca']}, lareira_baixa),
    ('fogo-canto', [(0.50, 0.50, 0.30)], {'tijolos': ['romano'], 'redondo': ['grego'], 'barro': ['egipcio'], 'pedrinhas': ['asteca'], 'lajes': ['nordico'], 'caiado': ['classico']}, fogo_canto),
    # (what is kept, and where)
    ('cesto', [(0.70, 0.50, 0.50)], {'vime': ['romano', 'classico', 'grego', 'nordico'], 'espiral': ['egipcio', 'asteca']}, cesto),
    ('cesto-pendurado', [(0.70, 0.35, 0.50)], {'vara': ALL}, cesto_pendurado),
    ('nicho', [(0.60, 0.20, 0.50)], {'arco': ['romano', 'classico', 'egipcio'], 'reto': ['grego', 'nordico', 'asteca']}, nicho),
    ('prateleira-parede', [(0.80, 0.25, 0.30)], {'tabua': ['romano', 'classico', 'grego', 'nordico'], 'cordas': ['egipcio', 'asteca'], 'tabua+': ['romano~rico', 'classico~rico', 'grego~rico', 'nordico~rico']}, lambda st: prateleira_parede(st.rstrip('+'), st.endswith('+'))),
    ('tabua-trouxa', [(0.90, 0.45, 0.40)], {'duas-pedras': ALL}, tabua_trouxa),
    # (to eat, to sit, to grind, to weave, to rock a child, to sleep; mesa-parede-e: the Roman's table with its end on the other side — the piece's hand −1)
    ('mesa-parede', [(1.10, 0.85, 0.73)], {'romana': ['romano', 'classico', 'grego', 'egipcio', 'nordico', 'asteca'], 'romana+': ['romano~rico']}, lambda st: mesa_parede('romana', 1, st.endswith('+'))),
    ('mesa-parede-e', [(1.10, 0.85, 0.73)], {'romana': ['romano', 'classico', 'grego', 'egipcio', 'nordico', 'asteca'], 'romana+': ['romano~rico']}, lambda st: mesa_parede('romana', -1, st.endswith('+'))),
    ('mesa-casa', [(1.25, 1.35, 0.75), (0.85, 1.10, 0.75)], {'pranchas': ['romano', 'classico', 'grego', 'egipcio', 'nordico', 'asteca']}, mesa_casa),
    ('banco-comer', [(1.10, 0.36, 0.45)], {'romano': ['romano', 'classico', 'egipcio', 'asteca'], 'grego': ['grego'], 'nordico': ['nordico'], 'romano+': ['romano~rico', 'classico~rico'], 'grego+': ['grego~rico'], 'nordico+': ['nordico~rico']}, lambda st: banco_comer(st.rstrip('+'), st.endswith('+'))),
    ('banco-fundo', [(1.30, 0.50, 0.45)], {'mestre': ['grego', 'romano', 'classico', 'egipcio', 'nordico', 'asteca'], 'mestre+': ['grego~rico']}, lambda st: banco_fundo('mestre', st.endswith('+'))),
    ('esteira-comer', [(0.80, 0.80, 0.05), (1.10, 0.40, 0.05)], {'junco': ['egipcio', 'classico', 'romano', 'grego', 'nordico'], 'petate': ['asteca']}, esteira_comer),
    ('mo-banco', [(0.90, 0.50, 0.55)], {'nilo': ['egipcio', 'romano', 'classico', 'grego', 'nordico', 'asteca']}, mo_banco),
    ('metate', [(0.60, 0.40, 0.30)], {'tres-pes': ['asteca', 'romano', 'classico', 'grego', 'egipcio', 'nordico']}, metate),
    ('banco-cama', [(1.45, 0.85, 0.45), (2.10, 0.85, 0.45), (2.80, 0.85, 0.45), (4.20, 0.85, 0.45)], {'jirau': ['nordico', 'romano', 'classico', 'grego', 'egipcio', 'asteca']}, banco_cama),
    ('berco', [(0.55, 0.95, 0.50)], {'cocho': ['romano'], 'barca': ['classico'], 'liknon': ['grego'], 'cestinho': ['egipcio'], 'nordico': ['nordico'], 'tabua': ['asteca'], 'cocho+': ['romano~rico'], 'nordico+': ['nordico~rico']}, lambda st: berco(st.rstrip('+'), st.endswith('+'))),
    ('tear', [(1.30, 0.50, 1.90)], {'pesos': ['grego', 'romano', 'classico', 'egipcio', 'nordico', 'asteca']}, tear),
    ('tear-pano', [(1.06, 0.03, 1.00)], {'feito': ['grego', 'romano', 'classico', 'egipcio', 'nordico', 'asteca']}, tear_pano),
    # (the piece of each people, the workshop's: the noble one of the group `casa` takes its place — js/casa-assina.js; the posts and the ladder are drawn up to the beam of the room they are in)
    ('quadro-larario', [(1.06, 0.10, 1.00)], {'pintado': ['romano', 'classico', 'grego', 'egipcio', 'nordico', 'asteca']}, quadro_larario),
    ('edicula', [(1.10, 0.19, 1.10)], {'madeira': ['romano', 'classico', 'grego', 'egipcio', 'nordico', 'asteca']}, edicula),
    ('regua-tacas', [(1.40, 0.07, 0.30), (1.02, 0.07, 0.30)], {'oito': ['grego', 'romano', 'classico', 'egipcio', 'nordico', 'asteca'], 'oito+': ['grego~rico']}, lambda st: regua_tacas('oito', st.endswith('+'))),
    ('cama-altar', [(1.70, 0.85, 0.67)], {'bes': ['egipcio', 'romano', 'classico', 'grego', 'nordico', 'asteca']}, cama_altar),
    ('nicho-bustos', [(1.25, 0.08, 0.80), (0.94, 0.08, 0.80)], {'arco': ['egipcio', 'romano', 'classico', 'grego', 'nordico', 'asteca']}, nicho_bustos),
    ('altar-miniaturas', [(1.10, 0.45, 0.62)], {'degraus': ['asteca', 'romano', 'classico', 'grego', 'egipcio', 'nordico']}, altar_miniaturas),
    ('poste-entalhado', [(0.15, 0.15, 1.85), (0.15, 0.15, 2.55)], {'corda': ['nordico', 'romano', 'classico', 'grego', 'egipcio', 'asteca']}, poste_entalhado),
    ('tronco', [(0.18, 0.18, 2.40)], {'faixas': ['egipcio', 'romano', 'classico', 'grego', 'nordico', 'asteca']}, tronco_pintado),
    ('plataforma', [(1.90, 0.95, 0.30)], {'branca': ['classico', 'romano', 'grego', 'egipcio', 'nordico', 'asteca']}, plataforma),
    ('parede-maos', [(1.80, 0.07, 1.30)], {'caiada': ['classico', 'romano', 'grego', 'egipcio', 'nordico', 'asteca']}, parede_maos),
    ('parede-oficio', [(1.00, 0.08, 1.00), (0.90, 0.08, 0.55), (0.63, 0.08, 0.92)], {'paus': ALL}, parede_oficio),
    # (the ladder, the rail of a gallery, the well, the line)
    ('escada-mao', [(0.60, 0.65, 2.60)], {'paus': ALL}, escada_mao),
    ('parapeito', [(1.00, 0.10, 0.95)], {'varas': ALL}, parapeito),
    ('poco', [(0.80, 0.80, 0.66)], {'pedra': ALL}, poco),
    ('varal', [(1.20, 0.08, 0.10)], {'corda': ALL}, varal),
    # (what was still a box in a house of today: the brazier is of clay — iron is of who has it —, the oven the first cities', taller, the fire of three stones)
    ('braseiro', [(0.50, 0.50, 0.60)], {'tambor': ALL}, fogareiro),
    ('forno', [(0.90, 0.90, 1.10)], {'colmeia-baixa': ALL}, forno_cupula),
    ('fogo-chao', [(0.50, 0.50, 0.15)], {'pedrinhas': ALL}, fogo_canto),
    # ---- the parts the 3D adds ----
    ('anfora', [(0.30, 0.30, 1.00)], {'classica': ['romano', 'classico', 'grego', 'nordico'], 'egipcia': ['egipcio'], 'olla': ['asteca']}, anfora),
    ('chamine', [(0.50, 0.34, 1.00)], {'cano': ALL}, chamine),
    ('folha', [(1.00, 0.14, 2.00)], {'tabuas': ['classico'], 'romano': ['romano'], 'grego': ['grego'], 'egipcio': ['egipcio'], 'nordico': ['nordico'], 'asteca': ['asteca']}, folha),
]
# (the order of the kinds in the sheet of each people)
KINDS_SHEET = [t[0] for t in TABLE if t[0] not in ('chamine',)]

def cm(x): return str(int(round(x * 100)))

def specs():
    out = []
    for kind, sizes, styles, mk in TABLE:
        for style, users in styles.items():
            owner = users[0]; civ, _, var = owner.partition('~')
            for (w, d, h) in sizes:
                nome = f"movel-{kind}-{civ}{'~' + var if var else ''}-{cm(w)}x{cm(d)}x{cm(h)}"
                out.append({'nome': nome, 'kind': kind, 'civ': civ, 'var': var, 'style': style, 'w': w, 'd': d, 'h': h, 'fn': mk(style), 'users': users})
    return out

def alias():
    """for each kind, the people (and people~variant) that use a model named by another: {kind: {'grego~rico': 'romano~rico', ...}}"""
    out = {}
    for kind, sizes, styles, mk in TABLE:
        a = {}
        for style, users in styles.items():
            for u in users[1:]: a[u] = users[0]
        if a: out[kind] = a
    return out

def check():
    """the table's own proof: every kind a model for each of the six peoples, each people once"""
    bad = []
    for kind, sizes, styles, mk in TABLE:
        seen = [u for us in styles.values() for u in us if '~' not in u]
        for c in CIVS:
            if seen.count(c) != 1: bad.append(f'{kind}: o povo {c} tem {seen.count(c)} modelos')
    return bad
