# o corpo sobe e desce porque os pes empurram: meia onda de forca por pe, integrada duas vezes (periodica)
import numpy as np
def corpo(nome,f,land,duty,share,LB,k=0.3):
    N=1024;u=np.arange(N)/N;F=np.zeros(N);M=np.zeros(N)
    for i,(p,d,s) in enumerate(zip(land,duty,share)):
        x=((u-p)%1)/d;q=np.where(x<1,np.sin(np.pi*x),0)*np.pi/(2*d)*s;F+=q;M+=q*(LB/2 if i<2 else -LB/2)
    T=1/f;w=2*np.pi*np.fft.rfftfreq(N,1/N)*1.0/T
    def int2(a): A=np.fft.rfft(a-a.mean());A[1:]/=-(w[1:]**2);A[0]=0;return np.fft.irfft(A,N)
    y=int2(9.8*F);th=int2(9.8*M/(k*LB)**2) if True else 0
    air=(F<1e-6).mean()
    print(f'{nome:26s} sobe/desce {np.ptp(y)*100:5.1f} cm  arfagem {np.degrees(np.ptp(th)):5.1f} graus  no ar {air*100:4.0f}% carga max {F.max():.2f} pesos')
s=[.28,.28,.22,.22]
corpo('cavalo passo 1,66 m/s',.93,[.22,.72,0,.5],[.62]*4,s,1.2)
corpo('cavalo trote 2,44',1.25,[0,.5,.5,0],[.45]*4,s,1.2)
corpo('cavalo canter 3,4',1.6,[.48,.30,0,.30],[.36]*4,s,1.2)
corpo('cavalo galope 5,6',1.9,[.42,.30,0,.10],[.28]*4,s,1.2)
corpo('elefante 1,2',.45,[.2,.7,0,.5],[.68]*4,s,1.8)
corpo('lobo trote 2,2',1.9,[0,.5,.5,0],[.42]*4,s,.65)
