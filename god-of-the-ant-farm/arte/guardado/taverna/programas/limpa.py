# tira o manchado da luz indireta sem borrar as bordas (filtro bilateral em passos), sobre a luz guardada
import numpy as np
def limpa(im,sr=.22,n=4,vezes=1):
    im=im.astype(np.float32); K=[1/16,1/4,3/8,1/4,1/16]
    for _ in range(vezes):
        for i in range(n):
            st=2**i; g=np.log(im@np.array([.2126,.7152,.0722],np.float32)+.004); cr=im/(im.sum(2,keepdims=True)+1e-4)
            num=np.zeros_like(im); den=np.zeros(im.shape[:2]+(1,),np.float32); H,W=g.shape; yy,xx=np.mgrid[0:H,0:W]
            for a in range(5):
                for b in range(5):
                    y=np.clip(yy+(a-2)*st,0,H-1); x=np.clip(xx+(b-2)*st,0,W-1)
                    w=K[a]*K[b]*np.exp(-((g[y,x]-g)**2)/(2*sr*sr)-((cr[y,x]-cr)**2).sum(2)/(2*.05**2)); w=w[...,None]
                    num+=w*im[y,x]; den+=w
            im=num/den
    return im
