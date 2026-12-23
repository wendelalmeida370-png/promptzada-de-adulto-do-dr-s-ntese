import json,base64,numpy as np,sys
s=open('js/bodymesh.js').read();a=s.index('G.BODYMESH = ')+13;b=s.rindex('};')+1
D=json.loads(s[a:b]);B={n:i for i,n in enumerate(D['bones'])}
def dec(m):
    f=lambda k,t:np.frombuffer(base64.b64decode(m[k]),t)
    V=np.array(m['lo'])+f('pos',np.uint16).reshape(-1,3)*np.array(m['sc'])
    return V,f('bi',np.uint8).reshape(-1,4),f('bw',np.uint8).reshape(-1,4)/255.,f('zone',np.uint8),f('idx',np.uint16).reshape(-1,3).astype(int),f('nor',np.int8).reshape(-1,3)/127.
def Rz(t):c,s=np.cos(t),np.sin(t);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def Rx(t):c,s=np.cos(t),np.sin(t);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def hull_girth(P):
    a=np.linspace(0,np.pi,181);U=np.stack([np.cos(a),np.sin(a)],1);w=(P@U.T);return float((w.max(0)-w.min(0))[:-1].mean()*np.pi)
for n in ('corpoM','corpoF'):
    V,bi,bw,z,T,N=dec(D['meshes'][n]);sk=z==0
    out=np.zeros_like(V)
    # rest: arms down by roll .55 about the shoulder
    M={}
    for i in range(len(D['bones'])): M[i]=(np.eye(3),np.zeros(3))
    for sd,S in ((1,'L'),(-1,'R')):
        c=np.array(D['bind']['sh'+S]); R=Rz(-sd*0.55)
        for b in ('sh','fa','elH','hd','fg','tb'): M[B[b+S]]=(R,c-R@c)
        Rh=Rz(-sd*0.275); M[B['shH'+S]]=(Rh,c-Rh@c)
    for k in range(4):
        for i,(R,t) in M.items():
            m=(bi[:,k]==i)&(bw[:,k]>0)
            out[m]+=bw[m,k][:,None]*(V[m]@R.T+t)
    H=V[sk][:,1].max(); print(n,'altura',round(H,3),'verts',len(V))
    w=lambda y0,y1,P: P[(P[:,1]>y0)&(P[:,1]<y1)]
    r=out[sk]
    q=w(1.3,1.5,r); print(' bideltoide (parado)',round(q[:,0].max()-q[:,0].min(),3),'em 1,75 m:',round((q[:,0].max()-q[:,0].min())*1.75/H,3))
    trunk=np.isin(bi[:,0],[B[x] for x in('pel','spine','chest','hpHL','hpHR','thL','thR')])&sk
    for nm,y0,y1 in(('peito',1.28,1.32),('cintura',1.08,1.12),('quadril',.86,.92)):
        q=w(y0,y1,V[trunk]);q=q[abs(q[:,0])<.2];print(' ',nm,'larg',round(np.ptp(q[:,0]),3),'prof',round(np.ptp(q[:,2]),3),'contorno',round(hull_girth(q[:,[0,2]]),3))
    q=w(1.52,1.56,V[sk]);print('  pescoco contorno',round(hull_girth(q[:,[0,2]]),3))
    for nm,t in(('braco',.15),('antebraco',.37),('pulso',.575)):
        c=np.array(D['bind']['shL']);d=np.array([np.sin(.6),-np.cos(.6),0]);o=np.array([np.cos(.6),np.sin(.6),0])
        a=(V[sk]-c)@d; m=(abs(a-t)<.02)&(((V[sk]-c)@o)>-.1)&(((V[sk]-c)@o)<.1)&(V[sk][:,0]>.1); q=V[sk][m]-c; print('  ',nm,round(hull_girth(np.stack([q@o,q[:,2]],1)),3))
    for nm,y in(('coxa',.7),('panturrilha',.32),('tornozelo',.1)):
        q=w(y-.02,y+.02,V[sk]);q=q[(q[:,0]>0.0)&(q[:,0]<.2)];print('  ',nm,round(hull_girth(q[:,[0,2]]),3))
    hands=np.isin(bi[:,0],[B[x] for x in('hdL','fgL','tbL')]); 
    nt=lambda bs: int(np.isin(bi[T[:,0],0],[B[x] for x in bs]).sum())
    print('  tri mao L',nt(('hdL','fgL','tbL')),'cabeca pele',int((np.isin(bi[T[:,0],0],[B['head'],B['jaw']])&(z[T[:,0]]==0)).sum()),'pe L',nt(('ftL','toeL')))
    # elbow bent 120: girth collapse at the elbow
