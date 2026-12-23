# ensaio: fios crescidos num cranio (elipsoide), com e sem tufo, brilho duplo, linha do cabelo rala. so numpy.
import numpy as np, time
from PIL import Image
t0=time.time(); R=np.random.default_rng(7)
def N(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
rad=np.array([.082,.108,.1])
def cresce(n,estilo):
    d=N(R.normal(size=(n*3,3))); d=d[d[:,1]>-.75]
    az=np.abs(np.arctan2(d[:,0],d[:,2])); el=d[:,1]
    lin=.42*np.cos(az)-.12-.16*np.exp(-((az-1.25)/.2)**2)                  # a linha da nascenca (altura) por angulo
    lin=np.where(az>1.7,-.62,lin)
    dist=el-lin; ok=R.random(len(d))<np.clip(dist/.13+.05,0,1); d=d[ok][:n]
    p=d*rad; L={'curto':.055,'longo':.34,'crespo':.075}[estilo]; m=64; out=np.zeros((len(p),m,3)); out[:,0]=p
    # tufos: cada fio pertence a um guia
    g=d[R.choice(len(d),420 if estilo!='crespo' else 900,replace=False)]; k=np.argmax(d@g.T,1); gd=g[k]
    nrm=N(d/rad); lado=np.sign(p[:,0:1]+.012)
    if estilo=='curto': fl=np.concatenate([lado*.15,np.full((len(p),1),-.25),np.where(d[:,2:3]>.1,.9,-.7)],1)
    else: fl=np.concatenate([lado*1.0,np.full((len(p),1),-.55),np.full((len(p),1),-.55)],1)
    fl=N(fl-(fl*nrm).sum(1,keepdims=True)*nrm)
    v=N(nrm*(.55 if estilo!='crespo' else 1.6)+fl*(1 if estilo!='crespo' else .1)); ds=L*(.82+.18*R.random((len(p),1)))/m
    ph=R.random((len(p),1))*.9+k[:,None]*2.4
    for i in range(1,m):
        t=i/m; q=out[:,i-1]+v*ds
        r=np.linalg.norm(q/rad,axis=1,keepdims=True); casca=1.05+.10*np.minimum(1,dist[ok][:n][:,None]*2)*(1-.5*(k[:,None]%3)/3)
        q=np.where((r<casca)&(q[:,1:2]>-.075),q/r*casca,q)
        if estilo=='curto': v=N(v*.9+fl*.12+nrm*.0)
        elif estilo=='longo':
            v=N(v+np.array([0,-.16,0])); rn=np.hypot(q[:,0:1],q[:,2:3]+.0); s=np.where(q[:,1:2]<-.02,np.maximum(1,.088/np.maximum(rn,1e-4)),1); q=q*np.concatenate([s,np.ones_like(s),s],1)
            face=(q[:,2]>.02)&(q[:,1]<.03)&(np.abs(q[:,0])<.085); q[face,0]=np.sign(q[face,0]+1e-6)*.085
        out[:,i]=q
    # tufo: puxa para o fio guia, mais para a ponta
    if estilo!='crespo':
        c=np.zeros((len(g),m,3)); cnt=np.bincount(k,minlength=len(g))[:,None,None]
        np.add.at(c,k,out); c/=np.maximum(cnt,1); w=(np.linspace(0,1,m)**.8)[None,:,None]*(.55 if estilo=='curto' else .72); out=out*(1-w)+c[k]*w
        T=np.linspace(0,1,m)[None,:]; on=.0045 if estilo=='longo' else .001
        a=T*(L/.055)*2*np.pi*(1 if estilo=='longo' else .5)+ph; out[:,:,0]+=on*np.sin(a)*T; out[:,:,2]+=on*np.cos(a)*T
    else:
        T=np.linspace(0,1,m)[None,:]; a=T*L/.0085*2*np.pi*.55+ph*3; e1=N(np.cross(nrm,[0.,1.,.01])); e2=np.cross(nrm,e1); rr=.0042*np.minimum(1,T*6)
        out+= (rr*np.cos(a))[:,:,None]*e1[:,None]+(rr*np.sin(a))[:,:,None]*e2[:,None]
    return out,R.random(len(out))
def pinta(S,idr,cor,gris,giro,W=460):
    c,s=np.cos(giro),np.sin(giro); M=np.array([[c,0,-s],[0,1,0],[s,0,c]]); n,m,_=S.shape; ss=2; w=W*ss
    esc=w/.42; Li=N(np.array([.55,.7,.6])); V=np.array([0,0,1.])
    # cabeca
    y,x=np.mgrid[0:w,0:w]; X=(x-w/2)/esc; Y=(w*.36-y)/esc; img=np.zeros((w,w,3))+np.array([.40,.45,.52]); zb=np.full((w,w),-9.)
    A=np.linalg.inv(M@np.diag(rad**2)@M.T); 
    a=A[2,2]; b=2*(A[0,2]*X+A[1,2]*Y); cc=A[0,0]*X*X+A[1,1]*Y*Y+2*A[0,1]*X*Y-1; D=b*b-4*a*cc; h=D>0; Z=(-b+np.sqrt(np.maximum(D,0)))/(2*a)
    P=np.stack([X,Y,Z],-1); nn=N(P@A); sk=np.array([.62,.40,.28])*(np.clip(nn@Li,0,1)[...,None]*.9+.32); img[h]=sk[h]; zb[h]=Z[h]
    Q=S@M.T; T=N(np.gradient(Q,axis=1)); jm=6 if m*esc/ss*0+1 else 1
    sL=(T@Li); sV=T[...,2]; cs=lambda x:np.sqrt(np.clip(1-x*x,0,1))
    f=lambda sh,e:np.clip(cs(sL)*cs(sV)-(sL+sh)*(sV+0),0,1)**e
    pr=np.linalg.norm(Q/np.array([.1,.12,.11]),axis=-1); nl=np.clip((N(Q)@Li)*.6+.4,0,1); fun=np.clip((pr-.8)*2.2,.18,1)
    base=np.where((idr<gris)[:,None,None],np.array([.62,.60,.57]),np.array(cor))*(.75+.5*((idr*97)%1))[:,None,None]
    C=base*(cs(sL)*nl*fun*1.5+.22*fun)[...,None]+(.16*f(.10,60)*nl*fun)[...,None]+base*(1.3*f(-.16,18)*nl*fun)[...,None]
    pts=[];col=[]
    for u in np.linspace(0,1,7)[:-1]: pts.append(Q[:,:-1]*(1-u)+Q[:,1:]*u); col.append(C[:,:-1]*(1-u)+C[:,1:]*u)
    q=np.concatenate([p.reshape(-1,3) for p in pts]); co=np.concatenate([p.reshape(-1,3) for p in col])
    ix=np.round(q[:,0]*esc+w/2).astype(int); iy=np.round(w*.36-q[:,1]*esc).astype(int); g=(ix>=0)&(ix<w)&(iy>=0)&(iy<w); ix,iy,q,co=ix[g],iy[g],q[g],co[g]
    o=np.argsort(q[:,2],kind='stable'); ix,iy,q,co=ix[o],iy[o],q[o],co[o]; v=q[:,2]>zb[iy,ix]; img[iy[v],ix[v]]=co[v]
    im=img.reshape(W,ss,W,ss,3).mean((1,3)); return Image.fromarray((np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8))
F=Image.new('RGB',(460*4,460*2))
for i,(e,cor,g) in enumerate([('curto',(.045,.025,.014),0),('longo',(.20,.085,.03),0),('longo',(.02,.013,.01),.45),('crespo',(.018,.012,.01),0)]):
    S,idr=cresce(15000 if e!='crespo' else 12000,e)
    for j,a in enumerate((.35,1.35)): F.paste(pinta(S,idr,cor,g,a),(i*460,j*460))
    F.save('fios.png'); print(e,round(time.time()-t0,1),flush=True)
import sys; F.save(sys.argv[1] if len(sys.argv) > 1 else 'fios.png')
