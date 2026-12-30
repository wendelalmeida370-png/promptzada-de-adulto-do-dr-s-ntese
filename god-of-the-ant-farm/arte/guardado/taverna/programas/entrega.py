# leva as vistas prontas para o livro: python3 entrega.py nome [nome...]; o tom de cada uma vem de TOM, se houver
import sys,os,shutil
from figT import *
D='/tmp/claude-0/s/343347154028/scratchpad/onda-t/livro/luz/fin/'
from cams import VI
TOM={}
try: from tons import TOM
except Exception: pass
def leva(n):
    k=dict(me=VI.get(n,((),(),0,{}))[3].get('me',.12),comp=VI.get(n,((),(),0,{}))[3].get('comp',.95),sat=.98,limpa_=2); k.update(TOM.get(n,{}))
    fecho('L-'+n,sai='fin/P-'+n,**k); shutil.copy('fin/P-%s.png'%n,D+'L-%s.png'%n); shutil.copy('fin/P-%s.png'%n,D+'L-%s.limpa.png'%n); print('entregue',n)
if __name__=='__main__': [leva(n) for n in sys.argv[1:]]
