import json,numpy as np
from PIL import Image,ImageDraw
D=json.load(open('m.json'));S=420;cells=[]
for k,m in D.items():
  P=np.array(m['p']).reshape(-1,3);N=np.array(m['n']).reshape(-1,3)/127.;T=np.array(m['i']).reshape(-1,3);Z=np.array(m['z']);
  for ang in (90,45):
    a=np.radians(ang);r=np.array([np.cos(a),0,-np.sin(a)]);f=np.array([np.sin(a),0,np.cos(a)]);f=f*np.cos(.15)+np.array([0,np.sin(.15),0]);u=np.cross(f,r)
    if ang==45 : pass
    c=(P.min(0)+P.max(0))/2;Q=P-c;x=Q@r;y=Q@u;z=Q@f;s=S*.9/max(np.ptp(x),np.ptp(y));X=S/2+(x-(x.max()+x.min())/2)*s;Y=S/2-(y-(y.max()+y.min())/2)*s
    zb=np.full((S,S),-1e9);im=np.ones((S,S,3))*np.array([.62,.66,.7]);L=np.array([.4,.75,.5]);L/=np.linalg.norm(L)
    for t in T:
      xs,ys=X[t],Y[t];x0,x1=int(max(0,xs.min())),int(min(S-1,xs.max()+1));y0,y1=int(max(0,ys.min())),int(min(S-1,ys.max()+1))
      if x1<x0 or y1<y0: continue
      gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));d=(ys[1]-ys[2])*(xs[0]-xs[2])+(xs[2]-xs[1])*(ys[0]-ys[2])
      if abs(d)<1e-9: continue
      a0=((ys[1]-ys[2])*(gx-xs[2])+(xs[2]-xs[1])*(gy-ys[2]))/d;a1=((ys[2]-ys[0])*(gx-xs[2])+(xs[0]-xs[2])*(gy-ys[2]))/d;a2=1-a0-a1
      ok=(a0>=0)&(a1>=0)&(a2>=0);zz=a0*z[t[0]]+a1*z[t[1]]+a2*z[t[2]];ok&=zz>zb[y0:y1+1,x0:x1+1]
      if not ok.any(): continue
      n=a0[...,None]*N[t[0]]+a1[...,None]*N[t[1]]+a2[...,None]*N[t[2]];n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9
      sh=np.clip(n@L,0,1)*.85+.2+.1*n[...,1];col=np.array([.12,.1,.1]) if Z[t[0]] in(1,2) else np.array([.8,.7,.55]) if Z[t[0]] else np.array([.75,.72,.68])
      zb[y0:y1+1,x0:x1+1][ok]=zz[ok];im[y0:y1+1,x0:x1+1][ok]=(col*sh[...,None])[ok]
    I=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8));ImageDraw.Draw(I).text((5,5),k,fill=(0,0,0));cells.append(I)
C=6;W=Image.new('RGB',(S*C,S*((len(cells)+C-1)//C)))
for i,c in enumerate(cells):W.paste(c,(S*(i%C),S*(i//C)))
W.save('hoje-barro.png')
