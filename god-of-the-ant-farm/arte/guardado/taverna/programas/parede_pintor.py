# a parede do pátio grego com a mão do pintor (cal, carvão, dedo, cal velha), sem a luz da folha: três contornos, o maior no meio
import sys,numpy as np
A='/tmp/claude-0/s/343347154028/scratchpad/onda-t/folhas/arte'; sys.path.insert(0,A)
import skia,sombras_des as sd
from base import srgb
QM=[('ri',110,186,0,13,3.75,'quebrada',1.0,.42),('coque',40,112,0,-2,2.35,'fina',.62,.75),('gorro',214,104,1,0,2.35,'grossa',.50,.85)]
def carvoes(c):
    for i,(nome,x,y,v,a,k,mao,f,am) in enumerate(sd.QUEM):
        g=np.random.default_rng(50+i); C,M=sd.figura(nome); q=1.75 if k>3 else 1.15
        sd.traco(c,sd.poe(C,x,y,v,a,k),1.05*q,mao,f,g); [sd.traco(c,sd.poe(P,x,y,v,a,k),1.05*w*q,mao if mao!='quebrada' or w>.75 else 'fina',f*(.95 if w>.75 else .8),g) for P,w in M]
def faz(W=1500,nua=0):
    sd.LW,sd.LH=255.,272.; sd.QUEM=[] if nua else QM; sd.carvoes=carvoes
    s=open(A+'/sombras_folha.py').read(); s=s[:s.index("if __name__")]
    a=s.index("        d2 = (X - LUZ[0])"); b=s.index("    print(); return Image.fromarray(out)")
    s=s[:a]+"        O = np.clip(C * rel[..., None], 0, 1); saida[j:j + h - 2 * pad] = O[pad:h - pad]; altu[j:j + h - 2 * pad] = Hh[pad:h - pad]\n"+"    return saida, altu\n"
    s=s.replace("out = np.empty((H, W, 3), np.uint8)","out = None; saida = np.empty((H, W, 3), np.float32); altu = np.empty((H, W), np.float32)")
    g={'__file__':A+'/sombras_folha.py'}; exec(compile(s,'copia','exec'),g); C,H=g['faz'](W); o=np.ones(C.shape[:2]+(4,),np.float32); c=srgb(C); c=c/np.percentile(c.max(2),70)*.95; o[...,:3]=np.clip(c,0,1); o[...,3]=.55+.45*np.clip((H-H.min())/(H.max()-H.min()+1e-6),0,1); return o
if __name__=='__main__':
    import time; from PIL import Image; t=time.time(); o=faz(int(sys.argv[1])); print(o.shape,time.time()-t); Image.fromarray(np.uint8(o[...,:3]*255)).save('fin/x-parede.jpg',quality=88)
