# atelie: the sculptors' common bench — what every people's workshop does alike: a set sculpted, baked, painted and kept in the
# draft folder; the sheets to look at; the pack written from what the folder has. A people's file (povos/<povo>.py) keeps only its art:
#
#   from atelie import Atelie
#   A = Atelie('romano', herois=('trono',), Q=dict(trono=dict(a=50, n=48, o=72)))   # which sets are heroes; the pictures' qualities
#   @A.feito
#   def bronze(tam=1024):
#       pecas, m, dens = A.assado('bronze', lambda: _bronze(tam))      # (pieces, the oven's maps, points a metre); with «tinta» on the line, the last bake
#       … tinta … ; A.guarda('bronze', {'bronze': dict(t=T.fim())}, {'braseiro': dict(lods=f.lods(pecas), anc=…)})
#   if __name__ == '__main__': A.main()
#
#   python povos/romano.py bronze [trono …] [ver] [tinta]     sculpts (or only paints again), and with «ver» a sheet of each model
#   python povos/romano.py pacote | mais                       writes js/nobre-romano.js; only its list of the people's other files
import faulthandler, json, os, pickle, re, sys, time
import numpy as np
from scipy import ndimage as nd
import forma as f


class Atelie:
    def __init__(self, povo, herois=(), Q=None, Q0=None, relevo=None, rasc=None, sufixo='', grupo=''):
        """herois: the sets of the first rank (one step finer on the card). Q: a set's qualities (a the colour, n the relief, o AO and polish), Q0
        the others'. sufixo: '-4' for a bench that writes one of the people's other files. grupo: 'corte' for one whose pieces go into that group of the pack (pacote.GRUPOS). relevo: how much of the relief's grain, under a point's size, is smoothed away (never seen, and half of the file)."""
        self.sufixo, self.grupo = sufixo, grupo; self.povo, self.herois, self.Q, self.Q0 = povo, set(herois), Q or {}, Q0 or dict(a=50, n=54, o=72); self.relevo = relevo or {}
        self.rasc = rasc or os.environ.get('NOBRE_RASCUNHO', '/tmp/nobre-' + povo); os.makedirs(self.rasc, exist_ok=True); self.FEITO = {}; self.so_tinta = 'tinta' in sys.argv; faulthandler.register(10)

    def feito(self, fn): self.FEITO[fn.__name__] = fn; return fn
    def em(self, nome): return os.path.join(self.rasc, nome)

    def assado(self, set_, fn):
        """What fn sculpts and bakes — (the pieces: a list, lists of them, or by name; the maps; …) —, kept for the painter without its sculptures."""
        fo = self.em(set_ + '.assado')
        if self.so_tinta and os.path.exists(fo): return pickle.load(open(fo, 'rb'))
        r = fn(); fila = [r[0]]
        while fila:
            q = fila.pop()
            if isinstance(q, f.Peca): q.alta = None
            else: fila += list(q.values() if isinstance(q, dict) else q)
        pickle.dump(r, open(fo, 'wb'), protocol=5); return r

    def guarda(self, set_, tex, modelos): pickle.dump(dict(tex=tex, modelos=modelos), open(self.em(set_ + '.pkl'), 'wb'))
    def abre(self, set_): return pickle.load(open(self.em(set_ + '.pkl'), 'rb'))

    # ------------------------------ the pack ------------------------------
    @staticmethod
    def _liso(n, k):
        """A relief smoothed is made of unit vectors again: a wide smoothing shortens them, and the packer, that tells a vector by its length,
        took them for a picture and bent every face to one corner (L-2574)."""
        n = nd.gaussian_filter(n, (k, k, 0)); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)

    def leva(self, nome, a, n, o):
        """The pictures ready for the pack. The AO and the polish hold no more than half the side's detail; the metal keeps all of its own — a
        key of gold four points wide, halved, is neither gold nor paint (D-1214)."""
        from pacote import vetores
        k = self.relevo.get(nome, .45 if nome in self.herois else .3); n = self._liso(vetores(n), k) if k else n; o = np.asarray(o, np.float32).copy(); h, w = o.shape[:2]
        o[..., :2] = np.clip(nd.zoom(o[..., :2].reshape(h // 2, 2, w // 2, 2, 2).mean((1, 3)), (2, 2, 1), order=1, grid_mode=True, mode='nearest'), 0, 1); return a, n, o

    def irmaos(self, js):  # (the flat art, the front: from their own workshops)
        from pacote import _outros
        return _outros(self.povo, js, self.grupo) if self.grupo else sorted(k for k in os.listdir(js) if re.match(r'nobre-%s-\d+\.js$' % self.povo, k))

    def mais(self):
        """The list of the people's other files written again in the one that is there (a new one came: nothing is packed anew)."""
        from pacote import JS, _base
        f_ = os.path.join(JS, _base(self.povo, self.grupo) + '.js'); s = open(f_, encoding='utf-8').read(); novo = '"mais":' + json.dumps(self.irmaos(JS), separators=(',', ':')); s, n = re.subn(r'"mais":\[[^\]]*\]', lambda _: novo, s); assert n == 1, 'nobre-%s.js sem a lista' % self.povo; open(f_, 'w', encoding='utf-8').write(s); print(novo)

    def pacote(self, pasta=None):
        from pacote import Pacote, JS
        P = Pacote(self.povo, self.grupo); P.mais = [] if self.sufixo else self.irmaos(JS)  # (only the first file asks for the others)
        for s in self.FEITO:
            if not os.path.exists(self.em(s + '.pkl')): print('sem', s); continue
            d = self.abre(s)
            for n, x in d['tex'].items(): P.tex(n, *self.leva(n, *x['t']), heroi=n in self.herois, q=self.Q.get(n, self.Q0), leve=True)
            for n, x in d['modelos'].items(): x = x if isinstance(x, dict) else dict(lods=x); P.modelo(n, x.get('set', s), x['lods'], x.get('anc'), duplo=bool(x.get('duplo')))
        return P.grava(sufixo=self.sufixo, pasta=pasta)

    # ------------------------------ to look ------------------------------
    def ver(self, s, **kw):
        import ver as w; d = self.abre(s); a, n, o = next(iter(d['tex'].values()))['t']; out = []
        for k, x in d['modelos'].items(): x = x if isinstance(x, dict) else dict(lods=x); fo = self.em('ver-%s.png' % k); print(k, [len(q[3]) for q in x['lods']], '%.0f s' % w.folha(fo, x['lods'][0], a, n, o, legenda='%s %s tri' % (k, [len(q[3]) for q in x['lods']]), **kw)); out.append(fo)
        return out

    def main(self, a=None):
        a = sys.argv[1:] if a is None else a; nada = [k for k in a if k not in self.FEITO and k not in ('ver', 'tinta', 'pacote', 'mais')]
        if nada or not a: print('%s: %s; ver, tinta, pacote, mais' % (self.povo, ', '.join(self.FEITO))); assert not nada, 'não sei: ' + ', '.join(nada)
        for s in self.FEITO:
            if s in a: t0 = time.time(); self.FEITO[s](); print('%s: %.0f s' % (s, time.time() - t0), flush=True)
            if s in a and 'ver' in a: self.ver(s)
        if 'pacote' in a: self.pacote()
        if 'mais' in a: self.mais()
