import json,numpy as np
from PIL import Image,ImageDraw
d=json.load(open('tira2.json'));rows={}
for o in d: rows.setdefault((o['k'],o['v']),[]).append(o)
W,HH=230,190;im=Image.new('RGB',(W*8,HH*len(rows)),(222,216,204));dr=ImageDraw.Draw(im)
for r,(key,os_) in enumerate(rows.items()):
  for o in os_:
    P=np.array(o['P']).reshape(-1,3);I=np.array(o['idx']).reshape(-1,3);s=min(150/o['H']*.8,190/max(o['L']*1.5,.1));cx=W*o['i']+W/2;gy=HH*(r+1)-14
    A,B,C=P[I[:,0]],P[I[:,1]],P[I[:,2]];n=np.cross(B-A,C-A);l=np.linalg.norm(n,axis=1)+1e-9;n/=l[:,None];dep=(A+B+C)[:,0]
    sh=np.clip(.35+.55*np.maximum(0,n@np.array([.6,.7,.35])),0,1)
    for t in np.argsort(dep):
      if n[t,0]<=0: continue
      c=int(sh[t]*200);tri=[(cx+P[j,2]*s,gy-P[j,1]*s) for j in I[t]];dr.polygon(tri,fill=(c,int(c*.85),int(c*.7)))
  dr.line([(0,HH*(r+1)-14),(W*8,HH*(r+1)-14)],fill=(90,80,70));dr.text((4,HH*r+3),f'{key[0]} {key[1]} m/s',fill=(0,0,0))
im.save('tiras-novo.png')
