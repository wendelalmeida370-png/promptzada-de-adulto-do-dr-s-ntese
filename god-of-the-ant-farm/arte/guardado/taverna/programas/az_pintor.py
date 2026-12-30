# o chão da roda e a fila de mãos dadas, da mão do pintor, sem a luz da folha: viram as imagens do modelo
import sys,numpy as np
A='/tmp/claude-0/s/343347154028/scratchpad/onda-t/folhas/arte'; sys.path.insert(0,A)
import roda_des as rd
from PIL import Image
q=sys.argv[1]; W=int(sys.argv[2])
if q=='chao': rd.JAN=(-194.,194.,-194.,194.)
import faixa_folha as ff
im=ff.chao(W,limpo=True) if q=='chao' else ff.parede(0,752,W,limpo=True)
a=np.ones((im.height,im.width,4),np.float32); a[...,:3]=np.asarray(im.convert('RGB'),np.float32)/255.; a[...,3]=.9
np.save({'chao':'tex_chao_p.npy','muro':'tex_gente_p.npy'}[q],a.astype(np.float16)); im.save('fin/x-%s.png'%q); print(im.size,a[...,:3].mean((0,1)))
