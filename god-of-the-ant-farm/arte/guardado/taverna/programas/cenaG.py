import numpy as np,ctypes,math,time,sys,os,random
from PIL import Image,ImageFilter,ImageDraw,ImageFont
PL=[]
from sol import sun
D={p.id:p for p in PL}
Lb=ctypes.CDLL('/tmp/claude-0/s/343347154028/scratchpad/onda-t/fim/'+os.environ.get('LUZSO','luzU.so')); FP=ctypes.POINTER(ctypes.c_float)
class G_(ctypes.Structure): _fields_=[('sol',ctypes.c_float*3),('solE',ctypes.c_float*3),('ceu',ctypes.c_float*3),('hor',ctypes.c_float*3),('nev',ctypes.c_float),('agua',ctypes.c_float*5),('exp',ctypes.c_float),('npor',ctypes.c_int),('nluz',ctypes.c_int),('saltos',ctypes.c_int),('interior',ctypes.c_int),('nv',ctypes.c_int),('v',ctypes.c_float*40),('fu',ctypes.c_float*12),('modo',ctypes.c_int)]
c3=lambda c:[(v/255)**2.2 for v in c]
LISO,PEDRA,TAB,TABY,PALHA,CAL,ADOBE,PANO,LAJE,TERRA,AGUA=range(11); VX,VZ,VY,TURFA=13,14,15,16   # VX/VZ/VY: tábua sem emenda, o veio ao longo de x, z ou y
TEX=[]
def textura(im,lin=0):   # imagem (PIL RGBA ou matriz h,w,4 em 0..1): devolve o numero
    a=np.asarray(im,np.float32)/255. if not isinstance(im,np.ndarray) else im.astype(np.float32)
    if a.shape[2]==3: a=np.concatenate([a,np.ones(a.shape[:2]+(1,),np.float32)],2)
    a=np.ascontiguousarray(a,np.float32).copy(); a[...,:3]=a[...,:3]**2.2; TEX.append(a); k=len(TEX)-1; Lb.set_tex(k,a.shape[1],a.shape[0],a.ctypes.data_as(FP)); return 100+k
MAD=(150,106,68); ESC=(96,66,44); CLARA=(188,146,98)
class Cena:
    def __init__(s): s.p=[]; s.por=[]; s.lz=[]; s.agua=None
    def _(s,t,tex,a,c,e=(0,0,0)): s.p.append([t,tex]+list(a)+[0]*(9-len(a))+c3(c)+list(e))
    def cx(s,x0,y0,z0,x1,y1,z1,c,tex=0): 
        if x1-x0>1e-4 and y1-y0>1e-4 and z1-z0>1e-4: s._(0,tex,[(x0+x1)/2,(y0+y1)/2,(z0+z1)/2,(x1-x0)/2,(y1-y0)/2,(z1-z0)/2,0],c)
    def cy(s,x,y,z,w,d,h,yaw,c,tex=0): s._(0,tex,[x,y,z+h/2,w/2,d/2,h/2,yaw],c)
    def el(s,x,y,z,a,b,c_,c,tex=0,e=(0,0,0)): s._(1,tex,[x,y,z,a,b,c_],c,e)
    def mb(s,a,b,ra,c,rb=None,tex=0): s._(2,tex,[*a,*b,ra,rb if rb is not None else ra-1e-4],c)
    def co(s,x,y,z,r0,r1,h,c,tex=0): s._(3,tex,[x,y,z,r0,r1,h],c)
    def luz(s,x,y,z,r,c): s.lz.append([x,y,z,r,*c])
    def tri(s,a,b,c_,c,tex=0): s._(4,tex,[*a,*b,*c_],c)
    def quad(s,a,b,c_,d,c,tex=0): s.tri(a,b,c_,c,tex); s.tri(a,c_,d,c,tex)
    def malha(s,S,nu,nv,t,uv=(0,0,1,1),vira=0):   # superficie S(a,b)->ponto, a e b de 0 a 1, com uma imagem so: a corre a largura, b vai de baixo (0) para cima (1)
        P=[[tuple(S(i/nu,j/nv)) for i in range(nu+1)] for j in range(nv+1)]; u0,v0,u1,v1=uv; X=lambda i:u0+(u1-u0)*i/nu; Y=lambda j:v1+(v0-v1)*j/nv
        for j in range(nv):
            for i in range(nu):
                A,B,C_,D=P[j][i],P[j][i+1],P[j+1][i+1],P[j+1][i]; a,b,c_,d=(X(i),Y(j)),(X(i+1),Y(j)),(X(i+1),Y(j+1)),(X(i),Y(j+1))
                s.p.append([4,t,*A,*B,*C_,*a,*b,*c_]); s.p.append([4,t,*A,*C_,*D,*a,*c_,*d])
    def dec(s,o,U,W,t,rel=0.0):   # imagem num paralelogramo: centro, meia largura, meia altura (para cima); rel: relevo tirado do canal alfa
        s.p.append([5,t,*o,*U,*W,rel,0,0,0,0,0])
    def portal(s,x,y,z,U,W): s.por.append([x,y,z,*U,*W])
    def anel(s,x,y,z,h,ri,re,c,tex=0,n=18,R=random.Random(3)):
        rm=(ri+re)/2
        for i in range(n):
            a=2*math.pi*i/n; g=c if tex==0 else tuple(v*(.9+.2*R.random()) for v in c); s.cy(x+rm*math.cos(a),y+rm*math.sin(a),z,re-ri,2*re*math.tan(math.pi/n)*1.0,h,a,g,tex)
    def fogo(s,x,y,z,r=.16,h=.40,pot=5,n=7,sem=1):
        R=random.Random(sem)
        for i in range(n):
            a,q=R.random()*6.28,r*.7*math.sqrt(R.random()); hh=h*(1-q/r*.55)*(.7+.5*R.random()); k=R.random()
            s.el(x+q*math.cos(a),y+q*math.sin(a),z+hh*.45,r*.26,r*.26,hh*.55,(0,0,0),0,(5.2*pot/5,(1.9+1.2*k)*pot/5,.35*pot/5))
        s.el(x,y,z+.02,r*.9,r*.9,.035,(0,0,0),0,(2.6,.7,.12)); s.luz(x,y,z+h*.6,.06,(pot*1.0,pot*.50,pot*.17))
    def toras(s,x,y,z,r=.3,n=5):
        for i in range(n): a=i*6.28/n+.3; s.mb((x+r*math.cos(a),y+r*math.sin(a),z+.04),(x-.1*r*math.cos(a),y-.1*r*math.sin(a),z+.13),.038,(70,48,34),tex=TAB)
def gente(c,x,y,yaw=0,pose='pe',h=1.68,tun=(150,90,60),pele=(168,116,80),cab=(48,36,28),manto=None,longa=0,mao=None,mao2=None,cinto=None,nz=0,chapeu=None,tb=1,joelho=None,calca=None,carga=None):
    # yaw 0 = olha para o norte (+y); direita = +x
    f=(math.sin(yaw),math.cos(yaw)); r=(f[1],-f[0]); s=h/1.68
    P=lambda a,b,z:(x+r[0]*a*s+f[0]*b*s,y+r[1]*a*s+f[1]*b*s,nz+z*s)
    if pose=='pe':
        q=.86; 
        for k in (-1,1):
            g=.05*k*(1 if pose=='pe' else 0); c.mb(P(.085*k,0,q),P(.10*k,.03+g,.46),.075*s,calca or pele,.056*s); c.mb(P(.10*k,.03+g,.46),P(.105*k,-.02+g,.085),.054*s,calca or pele,.036*s); c.mb(P(.105*k,-.03+g,.045),P(.115*k,.12+g,.035),.040*s,(92,62,42),.030*s)
        lo=.12 if longa else .47; X,Y,_=P(0,.0,0); c.co(X,Y,nz+lo*s,(.215 if longa else .205)*s,.150*s,(.98-lo)*s,tun,PANO)
        zc=0
    else:
        q=.50 if pose=='banco' else .13; zc=q-.92
        for k in (-1,1):
            if pose=='banco': j=P(.12*k,.42,.53); pe_=P(.12*k,.40,.06); c.mb(P(.09*k,0,q+.06),j,.088*s,tun if longa or 1 else pele,.066*s,PANO); c.mb(j,pe_,.055*s,calca or pele,.038*s); c.mb(pe_,P(.13*k,.54,.04),.040*s,(92,62,42),.03*s)
            elif joelho: j=P(.13*k,.30,.46); pe_=P(.12*k,.40,.05); c.mb(P(.09*k,0,q),j,.082*s,calca or tun,.060*s,PANO); c.mb(j,pe_,.052*s,calca or pele,.038*s); c.mb(pe_,P(.13*k,.53,.035),.038*s,(92,62,42),.03*s)
            else: j=P(.36*k,.18,.12); c.mb(P(.09*k,0,q),j,.090*s,tun,.066*s,PANO); c.mb(j,P(-.05*k,.32,.07),.052*s,calca or pele,.04*s)
        X,Y,_=P(0,0,0); c.co(X,Y,nz+(q-.10)*s,.19*s,.15*s,.20*s,tun,PANO)
    Z=lambda a,b,z:P(a,b,z+zc)
    c.mb(Z(0,-.005,.98),Z(0,.0,1.17),.134*s,tun,.124*s,PANO); c.mb(Z(-.080,-.003,1.265),Z(.080,-.003,1.265),.118*s,tun,tex=PANO); c.mb(Z(-.13,-.005,1.36),Z(.13,-.005,1.36),.075*s,tun,tex=PANO)
    if cinto: X,Y,zz=Z(0,0,1.0); c.co(X,Y,zz,.158*s,.156*s,.05*s,cinto)
    if manto: c.mb(Z(-.13,-.055,1.36),Z(.13,-.055,1.36),.095*s,manto,tex=PANO); c.mb(Z(0,-.07,1.28),Z(0,-.10,.62 if pose=='pe' else .98),.150*s,manto,.195*s if pose=='pe' else .19*s,PANO)
    c.mb(Z(0,.0,1.40),Z(0,.015,1.50),.050*s,pele); hx=Z(0,.025,1.60); c.el(*hx,.082*s,.088*s,.112*s,pele); c.el(*Z(0,-.005,1.63),.092*s,.092*s,.105*s,cab); c.el(*Z(0,.112,1.585),.015*s,.018*s,.022*s,pele)
    if chapeu=='elmo': c.el(*Z(0,0,1.655),.115*s,.12*s,.105*s,(176,140,70)); 
    if chapeu=='pano': c.el(*Z(0,-.01,1.645),.108*s,.108*s,.095*s,(226,216,196),PANO); c.mb(Z(-.09,-.03,1.60),Z(-.10,-.02,1.44),.035*s,(226,216,196)); c.mb(Z(.09,-.03,1.60),Z(.10,-.02,1.44),.035*s,(226,216,196))
    if chapeu=='touca': c.co(*Z(0,0,1.62),.112*s,.05*s,.15*s,(120,60,44),PANO)
    for k,m in ((1,mao),(-1,mao2)):
        o=np.array(Z(.20*k,0,1.345)); m=np.array(m if m is not None else (P(.25*k,.05,.83) if pose=='pe' else P(.13*k,.30,(.62 if pose=='banco' else (.50 if joelho else .18)))),float)
        dd=m-o; l=np.linalg.norm(dd); 
        if l>.56*s: m=o+dd*(.56*s/l); l=.56*s
        ax=np.array([r[0]*k*.7-f[0]*.6,r[1]*k*.7-f[1]*.6,-.55]); ax-=dd*(ax@dd)/(dd@dd+1e-9); ax/=np.linalg.norm(ax)+1e-9
        e=(o+m)/2+ax*math.sqrt(max(0,(.285*s)**2-(l/2)**2)); c.mb(o,e,.056*s,tun if tb else pele,.046*s,PANO if tb else 0); c.mb(e,m,.042*s,pele,.030*s); c.el(*(m+dd/l*.03),.040*s,.040*s,.045*s,pele)
    return hx
def deitado(c,x,y,z,yaw,cob=(150,70,50),pele=(168,116,80),cab=(48,36,28)):
    f=(math.sin(yaw),math.cos(yaw)); r=(f[1],-f[0]); P=lambda a,b,q:(x+r[0]*a+f[0]*b,y+r[1]*a+f[1]*b,z+q)
    c.el(*P(0,.72,.13),.10,.10,.10,pele); c.el(*P(.02,.76,.14),.105,.105,.105,cab); c.mb(P(0,.45,.10),P(.05,-.05,.12),.19,cob,.17,PANO); c.mb(P(.05,-.05,.12),P(.22,-.42,.10),.16,cob,.11,PANO); c.mb(P(.22,-.42,.10),P(.02,-.78,.07),.11,cob,.08,PANO)
def coisa(c,k,x,y,z,cor=None):  # pendurada no prego: o topo em z, a parede atras (+y)
    if k=='manto': c.mb((x,y-.05,z-.06),(x,y-.06,z-.62),.05,cor or (120,52,40),.15,PANO)
    if k=='chapeu': c.el(x,y-.05,z-.05,.17,.035,.16,cor or (196,160,96),PALHA); c.el(x,y-.08,z-.05,.08,.06,.08,cor or (186,150,90),PALHA)
    if k=='cinto': c.mb((x-.03,y-.02,z),(x-.03,y-.02,z-.5),.018,(70,44,30)); c.mb((x+.03,y-.02,z),(x+.03,y-.02,z-.42),.018,(70,44,30))
    if k=='bolsa': c.el(x,y-.07,z-.20,.09,.06,.11,cor or (140,100,64)); c.mb((x,y-.03,z),(x,y-.06,z-.12),.012,(80,54,36))
    if k=='faca': c.mb((x,y-.03,z-.02),(x,y-.03,z-.16),.022,(60,40,28)); c.cx(x-.018,y-.04,z-.40,x+.018,y-.03,z-.16,(150,146,136))
    if k=='sandalia': [c.mb((x+q,y-.04,z-.12),(x+q,y-.05,z-.32),.03,(110,74,46)) for q in (-.04,.05)]
    if k=='corda': [c.el(x,y-.04,z-.16-.0*q,.12-.02*q,.03,.15-.025*q,(176,142,92) if q%2==0 else (120,94,60)) for q in range(3)]
    if k=='marca': c.el(x,y+.012,z-.06,.17,.012,.17,cor or (240,232,214))
def jarro(c,x,y,z,r,h,cor=(176,112,72)): c.co(x,y,z,r*.45,r,h*.45,cor); c.co(x,y,z+h*.45,r,r*.55,h*.36,cor); c.co(x,y,z+h*.81,r*.48,r*.48,h*.10,cor); c.co(x,y,z+h*.91,r*.62,r*.66,h*.09,cor)
def cama(c,x0,y0,x1,y1,cob,h=.30,cab_norte=0,mad=MAD,baixa=0):
    H=.18 if baixa else h; c.cx(x0,y0,H-.08,x1,y1,H,mad,TAB if x1-x0>y1-y0 else TABY)
    for a in (x0+.04,x1-.04):
        for b in (y0+.04,y1-.04): c.cx(a-.04,b-.04,0,a+.04,b+.04,H+.05,ESC)
    c.cx(x0+.05,y0+.05,H,x1-.05,y1-.05,H+.09,(214,196,150),PALHA)
    if x1-x0>y1-y0: c.cx(x0+.55,y0+.02,H+.03,x1-.03,y1-.02,H+.125,cob,PANO); c.el(x0+.25,(y0+y1)/2,H+.13,.16,.27,.07,(228,218,196),PANO)
    else: c.cx(x0+.02,y0+.03,H+.03,x1-.02,y1-.55,H+.125,cob,PANO); c.el((x0+x1)/2,y1-.25,H+.13,.27,.16,.07,(228,218,196),PANO)
def mesa(c,x0,y0,x1,y1,h=.74,mad=MAD):
    c.cx(x0,y0,h-.055,x1,y1,h,mad,TAB if x1-x0>y1-y0 else TABY)
    for a in (x0+.07,x1-.07):
        for b in (y0+.07,y1-.07): c.cx(a-.035,b-.035,0,a+.035,b+.035,h-.05,ESC)
def bancoP(c,x0,y0,x1,y1,h=.45,cor=(178,168,150),tex=PEDRA): c.cx(x0,y0,0,x1,y1,h,cor,tex)
def bancoM(c,x0,y0,x1,y1,h=.45,mad=MAD): c.cx(x0,y0,h-.06,x1,y1,h,mad,TAB if x1-x0>y1-y0 else TABY); [c.cx(a-.03,b-.05,0,a+.03,b+.05,h-.06,ESC) for a,b in (((x0+.12,(y0+y1)/2),(x1-.12,(y0+y1)/2)) if x1-x0>y1-y0 else (((x0+x1)/2,y0+.12),((x0+x1)/2,y1-.12)))]
def grade(c,x0,y0,x1,y1,z1,cor=(124,80,50),r=.034,z0=0,n=None):
    dx,dy=x1-x0,y1-y0; l=math.hypot(dx,dy); n=n or max(3,int(round(l/.155)))
    for i in range(n+1): k=i/n; c.mb((x0+dx*k,y0+dy*k,z0),(x0+dx*k,y0+dy*k,z1),r,cor,tex=TAB)
    for z in (z0+(z1-z0)*.18,z0+(z1-z0)*.80): c.mb((x0,y0,z),(x1,y1,z),r*.95,cor)
EST=dict( # parede(cor,tex) barra(cor,alto) chao(cor,tex) teto(cor,tex) madeira rua
 romano=dict(par=((226,206,172),CAL),bar=((150,62,44),1.05),chao=((178,166,146),LAJE),teto=((132,94,62),TABY),mad=(142,98,62),por=2.15,cob=((150,56,42),(182,150,104),(110,84,64)),fora=((206,190,160),PEDRA)),
 grego=dict(par=((236,230,214),CAL),bar=((206,196,176),.7),chao=((190,180,160),LAJE),teto=((150,112,76),TABY),mad=(160,116,74),por=2.15,cob=((214,204,180),(74,98,128),(170,92,60)),fora=((226,220,204),CAL)),
 egipcio=dict(par=((232,212,170),CAL),bar=((196,150,96),.9),chao=((206,180,132),TERRA),teto=((176,140,92),PALHA),mad=(168,126,78),por=1.75,cob=((236,228,206),(208,190,150),(236,228,206)),fora=((214,184,134),ADOBE)),
 asteca=dict(par=((214,196,166),CAL),bar=((160,52,40),1.0),chao=((186,160,126),TERRA),teto=((120,84,54),TAB),mad=(132,88,54),por=2.1,cob=((196,168,104),(196,168,104),(196,168,104)),fora=((226,214,192),CAL)),
 nordico=dict(par=((158,114,74),TAB),bar=None,chao=((156,130,96),TERRA),teto=((112,80,52),TABY),mad=(164,118,76),por=2.05,cob=((120,98,76),(86,96,88),(140,104,70)),fora=((120,88,60),TAB)),
 classico=dict(par=((224,196,154),CAL),bar=((184,140,96),.8),chao=((196,168,128),TERRA),teto=((150,116,76),PALHA),mad=(150,108,68),por=1.95,cob=((186,150,94),(170,120,80),(200,170,120)),fora=((200,160,112),ADOBE)))
CAUST=.10
ITER=2
def casa(p,est,aberta=(),semteto=0,folhas=1):
    c=Cena(); E=EST[est]; L=p.L; H=p.alto; Y=lambda v:L-v; c.p_=p; c.E=E
    us,vs=set(),set()
    def corta(*r): us.update((r[0],r[2])); vs.update((r[1],r[3]))
    ex=.22; su,sv,eu,ev=min(s[1] for s in p.sal),min(s[2] for s in p.sal),max(s[3] for s in p.sal),max(s[4] for s in p.sal); corta(su-ex,sv-ex,eu+ex,ev+ex)
    Vs=[]
    for n,u,v,o,w,k in p.por:
        q=(u-w/2,v-.10-(0 if 'r' not in k else -.08),u+w/2,v+(.10 if 'r' not in k else ex+.02)) if o=='h' else (u-.10,v-w/2,u+.10,v+w/2); Vs.append((q,k,n,o)); corta(*q)
    for s in p.sal: corta(*s[1:5])
    Js=[]
    for u,v,o,w,k in p.jan:
        q={'S':(u-w/2,v,u+w/2,v+ex+.02),'O':(u-ex-.02,v-w/2,u,v+w/2),'N':(u-w/2,v-ex-.02,u+w/2,v),'L':(u,v-w/2,u+ex+.02,v+w/2)}[o]; Js.append((q,k,o,w)); corta(*q)
    us,vs=sorted(us),sorted(vs); zj={'r':(1.55,2.70),'c':(1.5,2.1),'a':(1.0,2.0)}
    for i in range(len(us)-1):
        for j in range(len(vs)-1):
            a,b,cc,d=us[i],vs[j],us[i+1],vs[j+1]; mx,my=(a+cc)/2,(b+d)/2
            if cc-a<1e-3 or d-b<1e-3: continue
            if any(s[1]<mx<s[3] and s[2]<my<s[4] for s in p.sal): continue
            iv=[(0,H)]
            for q,k,n,o in Vs:
                if q[0]<mx<q[2] and q[1]<my<q[3]: iv=[(E['por'] if 'v' not in k else min(H-.35,2.6),H)]
            if p.id=='CC8' and mx>5.2 and my<4.3 and (mx>7.5 or my<.5): iv=[(0,2.0)]
            for q,k,o,w in Js:
                if q[0]<mx<q[2] and q[1]<my<q[3]: iv=[(0,zj[k][0]),(zj[k][1],H)]
            for z0,z1 in iv:
                if E['bar'] and z0<E['bar'][1] : c.cx(a,Y(d),z0,cc,Y(b),min(z1,E['bar'][1]),E['bar'][0],E['par'][1]); z0=E['bar'][1]
                if z1>z0: c.cx(a,Y(d),z0,cc,Y(b),z1,*E['par'])
    # chao, com o buraco da agua; e o teto, com a boca
    bur=[(q[1]+q[3]/2,q[2]+q[4]/2) for q in p.pec if 'boca do ch' in q[0]]
    def lamina(u0,v0,u1,v1,z0,z1,hol,cor,tex):
        X=sorted({u0,u1,*[a for h in hol for a in (h[0]-h[2],h[0]+h[2])]}); W=sorted({v0,v1,*[a for h in hol for a in (h[1]-h[-1],h[1]+h[-1])]})
        X=[x for x in X if u0<=x<=u1]; W=[x for x in W if v0<=x<=v1]
        for i in range(len(X)-1):
            for j in range(len(W)-1):
                if not any(abs((X[i]+X[i+1])/2-h[0])<h[2] and abs((W[j]+W[j+1])/2-h[1])<h[-1] for h in hol): c.cx(X[i],Y(W[j+1]),z0,X[i+1],Y(W[j]),z1,cor,tex)
    lamina(-14,-14,L+14,L+16,-.35,0,[],(178,160,128),TERRA)
    for s in p.sal:
        hol=[(u,v,.001) for u,v in bur if 0 and s[1]<u<s[3] and s[2]<v<s[4]]; ab='a' in s[5]
        cor,tex=(E['chao'] if not ab or est in('romano',) else ((206,184,144),TERRA)); lamina(s[1]-.1,s[2]-.1,s[3]+.1,s[4]+.1,0,.012,hol,cor,tex)
        if not ab and not semteto:
            bo=[(u,v,r) for u,v,r in p.boca if s[1]<u<s[3] and s[2]<v<s[4]]
            if hasattr(p,'fenda') and bo: f_=p.fenda; lamina(s[1]-.1,s[2]-.1,s[3]+.1,s[4]+.1,H,H+.15,[(f_[0],f_[1],f_[2]/2,f_[3]/2)],*E['teto']); c.portal(f_[0],Y(f_[1]),H+.2,(f_[2]/2,0,0),(0,f_[3]/2,0)); bo=[]
            else: lamina(s[1]-.1,s[2]-.1,s[3]+.1,s[4]+.1,H,H+.15,bo,*E['teto'])
            for u,v,r in bo: c.anel(u,Y(v),H-.02,.27,r,r*1.6,(150,120,90)); c.portal(u,Y(v),H+.26,(r*.8,0,0),(0,r*.8,0))
            w,d=s[3]-s[1],s[4]-s[2]; n=max(2,int((w if w>d else d)/.62))
            for i in range(1,n):
                k=i/n; r=.075
                if w>d: 
                    x=s[1]+w*k; 
                    if any(abs(x-u)<q+.12 for u,v,q in bo): continue
                    c.mb((x,Y(s[2]),H-.05),(x,Y(s[4]),H-.05),r,E['mad'],tex=TAB)
                else:
                    y=s[2]+d*k
                    if any(abs(y-v)<q+.12 for u,v,q in bo): continue
                    c.mb((s[1],Y(y),H-.05),(s[3],Y(y),H-.05),r,E['mad'],tex=TAB)
        elif ab: c.portal((s[1]+s[3])/2,Y((s[2]+s[4])/2),H+.02,((s[3]-s[1])/2,0,0),(0,(s[4]-s[2])/2,0))
    for u,v in bur:
        c.anel(u,Y(v),0,.45,.43,.55,(206,196,176),PEDRA); c.co(u,Y(v),.20,.45,.45,.05,(18,40,44),AGUA); c.agua=(u,Y(v),.25,.42,CAUST)
    for q,k,o,w in Js:
        z0,z1=zj[k]; y0,y1=Y(q[3]),Y(q[1])
        if o in 'SN':
            c.portal((q[0]+q[2])/2,y0-.01 if o=='S' else y1+.01,(z0+z1)/2,(w/2,0,0),(0,0,(z1-z0)/2))
            if k!='a': [c.mb((q[0]+w*t,y0+.05,z0),(q[0]+w*t,y0+.05,z1),.030,E['mad']) for t in (1/3,2/3)]
        else:
            x=q[0]-.01 if o=='O' else q[2]+.01; c.portal(x,(y0+y1)/2,(z0+z1)/2,(0,w/2,0),(0,0,(z1-z0)/2)); xx=q[0]+.05 if o=='O' else q[2]-.05
            [c.mb((xx,y0+w*t,z0),(xx,y0+w*t,z1),.030,E['mad']) for t in (1/3,2/3)]
    for q,k,n,o in Vs:
        z=E['por'] if 'v' not in k else min(H-.35,2.6); x0,x1,y0,y1=q[0],q[2],Y(q[3]),Y(q[1]); m=E['mad']
        if 'r' in k: c.portal((x0+x1)/2,y0-.02,z/2,((x1-x0)/2,0,0),(0,0,z/2))
        if 'v' in k: continue
        if o=='h': [c.cx(a,y0-.02,0,b,y1+.02,z,m,TABY) for a,b in ((x0,x0+.07),(x1-.07,x1))]; c.cx(x0-.05,y0-.03,z-.02,x1+.05,y1+.03,z+.12,m,TAB)
        else: [c.cx(x0-.02,a,0,x1+.02,b,z,m,TABY) for a,b in ((y0,y0+.07),(y1-.07,y1))]; c.cx(x0-.03,y0-.05,z-.02,x1+.03,y1+.05,z+.12,m,TAB)
        if 'g' in k and folhas:
            if n in aberta:
                if o=='h': grade(c,x0+.1,y1,x0+.02,y1+(x1-x0)-.15,z-.06,m)
                else: xx=x1 if (x0+x1)/2<L/2 else x0; dx=1 if xx==x0 else -1; grade(c,xx,y1-.08,xx+dx*((y1-y0)-.15),y1-.03,z-.06,m)
            elif o=='h': grade(c,x0+.10,(y0+y1)/2,x1-.10,(y0+y1)/2,z-.06,m)
            else: grade(c,(x0+x1)/2,y0+.10,(x0+x1)/2,y1-.10,z-.06,m)
            if 't' in k and n not in aberta: c.cx((x0+x1)/2+(x1-x0)*.28,(y0+y1)/2-.07,1.0,(x0+x1)/2+(x1-x0)*.42,(y0+y1)/2+.07,1.14,(86,58,38))
        elif 'r' not in k and folhas: 
            if o=='h': c.cx(x0+.07,(y0+y1)/2-.03,.02,x1-.07,(y0+y1)/2+.03,z-.03,m,TABY)
            else: c.cx((x0+x1)/2-.03,y0+.07,.02,(x0+x1)/2+.03,y1-.07,z-.03,m,TABY)
    for w in getattr(p,'muros',[]):
        a,b,cc,d=w; mx,my=(a+cc)/2,(b+d)/2; cut=[q for q in p.vaos if q[0]<=mx<=q[2]+.05 and max(b,q[1])<min(d,q[3])] if d-b>cc-a else [q for q in p.vaos if q[1]<=my<=q[3]+.05 and max(a,q[0])<min(cc,q[2])]
        seg=[(b,d)] if d-b>cc-a else [(a,cc)]
        for q in cut:
            i=(q[1],q[3]) if d-b>cc-a else (q[0],q[2]); seg=[t for s0,s1 in seg for t in ((s0,i[0]),(i[1],s1)) if t[1]>t[0]]
        for s0,s1 in seg:
            if d-b>cc-a: grade(c,mx,Y(s1),mx,Y(s0),2.25,E['mad'],.045)
            else: grade(c,s0,Y(my),s1,Y(my),2.25,E['mad'],.045)
    return c
def moveis(c,skip=()):
    p=c.p_; E=c.E; L=p.L; R=random.Random(7); i=0
    for n,u,v,w,d,k in p.pec:
        if any(s in n for s in skip): continue
        x0,x1,y0,y1=u,u+w,L-v-d,L-v; cx_,cy_=(x0+x1)/2,(y0+y1)/2; m=E['mad']; cob=E['cob'][i%3]; i+=1
        if 'h' in k:
            if 'pregos' in n:
                hz=w>d; c.cx(x0,y0,1.52,x1,y1,1.64,m,TAB if hz else TABY); np_=max(4,int((w if hz else d)/.28))
                its=getattr(c,'pregos',[None,'manto','cinto','chapeu',None,'bolsa'])
                for j in range(np_):
                    t=(j+.5)/np_; 
                    if hz: q=(x0+w*t,y0); c.mb((q[0],q[1],1.56),(q[0],q[1]-.09,1.60),.014,ESC); it=its[j%len(its)]; it and coisa(c,it,q[0],q[1]-.05,1.56)
                    else:
                        s=1 if x0<L/2 else -1; q=(x1 if s>0 else x0,y0+d*t); c.mb((q[0],q[1],1.56),(q[0]+s*.09,q[1],1.60),.014,ESC); it=its[j%len(its)]
                        if it=='manto': c.mb((q[0]+s*.08,q[1],1.50),(q[0]+s*.09,q[1],.95),.05,(120,52,40),.15,PANO)
                        elif it: c.el(q[0]+s*.08,q[1],1.42,.05,.13,.13,(190,152,92),PALHA)
            continue
        if 'boca do ch' in n: continue
        if 'B' in k and 'p' in k: c.cx(x0,y0,.012,x1,y1,.07,(212,180,116) if 'pele' not in n else (112,88,64),PALHA if 'pele' not in n else PANO)
        elif 'B' in k: cama(c,x0,y0,x1,y1,cob,mad=m,baixa='baixa' in n)
        elif 'esteira' in n or 'mesa do mapa (est' in n: c.cx(x0,y0,.012,x1,y1,.028,(206,170,104),PALHA); [c.cx(x0,yy,.012,x1,yy+.05,.031,(150,54,40),PALHA) for yy in (y0,y1-.05)]
        elif 'catre' in n or 'cama' in n: cama(c,x0,y0,x1,y1,cob,mad=m)
        elif 'banco' in n and ('pedra' in n or 'adobe' in n or 'barro' in n or 'pintado' in n): bancoP(c,x0,y0,x1,y1,.44,(196,180,150) if 'pedra' in n else (208,176,128) if 'pint' not in n else (180,60,44),PEDRA if 'pedra' in n else CAL)
        elif 'banco' in n: bancoM(c,x0,y0,x1,y1,mad=m)
        elif 'tamborete' in n or 'banquinho' in n: bancoM(c,x0,y0,x1,y1,.44,m)
        elif 'mesa da visita' in n: mesa(c,x0,y0,x1,y1,.80,m)
        elif 'mesa' in n and 'baixa' not in n: mesa(c,x0,y0,x1,y1,mad=m)
        elif 'coluna' in n: c.co(cx_,cy_,.10,.16,.135,p.alto-.3,(236,228,210),CAL); c.cx(x0,y0,0,x1,y1,.10,(216,206,186)); c.cx(x0,y0,p.alto-.2,x1,y1,p.alto,(216,206,186))
        elif 'esteio' in n: c.cx(x0,y0,0,x1,y1,p.alto,m,TABY)
        elif 'jarro' in n or 'cântaro' in n and w<.6 and d<.6: jarro(c,cx_,cy_,0,min(w,d)*.46,.62)
        elif 'três cântaros' in n: c.cx(x0,y0,.25,x1,y1,.33,m,TABY); [jarro(c,cx_,y0+d*t,.30,.17,.50,(190,130,84)) for t in (.17,.5,.83)]
        elif 'arca' in n: c.cx(x0,y0,.04,x1,y1,.44,m,TAB); c.cx(x0-.015,y0-.015,.42,x1+.015,y1+.015,.49,tuple(q*.86 for q in m),TAB); [c.cx(x0+w*t-.02,y0-.02,.04,x0+w*t+.02,y1+.02,.495,(120,92,52)) for t in (.15,.85)]
        elif 'armeiro' in n:
            c.cx(x0,y0,.05,x1,y1,.14,m,TAB); hz=w>d
            for j in range(6):
                t=(j+.5)/6; q=(x0+w*t,cy_) if hz else (cx_,y0+d*t); c.mb((*q,.12),(q[0]+(0 if hz else (.12 if x0>L/2 else -.12)),q[1]+(.12 if hz else 0),2.05),.018,(140,100,62)); c.co(q[0]+(0 if hz else (.12 if x0>L/2 else -.12)),q[1]+(.12 if hz else 0),2.0,.032,.002,.22,(170,130,70))
        elif 'poste' in n: c.cx(x0,y0,0,x1,y1,.10,ESC); c.mb((cx_,cy_,0),(cx_,cy_,1.55),.095,(170,130,86),tex=PALHA); c.mb((cx_-.34,cy_,1.25),(cx_+.34,cy_,1.25),.05,(150,110,70))
        elif 'fogo comprido' in n:
            c.cx(x0-.0,y0,0,x0+.12,y1,.16,(120,110,98),PEDRA); c.cx(x1-.12,y0,0,x1,y1,.16,(120,110,98),PEDRA); c.cx(x0,y0,0,x1,y0+.12,.16,(120,110,98),PEDRA); c.cx(x0,y1-.12,0,x1,y1,.16,(120,110,98),PEDRA)
            nn=max(2,int(d/.62)); 
            for j in range(nn): yy=y0+.3+(d-.6)*j/(nn-1); c.toras(cx_,yy,.02,.24,4); c.fogo(cx_,yy,.10,.17,.42 if j%2 else .30,3.2,6,j)
        elif 'lareira' in n: c.cx(x0,y0,0,x1,y1,.32,(120,110,98),PEDRA); c.cx(x0,y1-.12,.3,x1,y1,1.5,(110,100,90),PEDRA); c.toras(cx_,cy_,.34,.22,4); c.fogo(cx_,cy_,.42,.15,.40,3.6)
        elif 'braseiro' in n: c.co(cx_,cy_,.0,.10,.10,.35,(120,84,56)); c.co(cx_,cy_,.34,.13,.24,.16,(150,100,66)); c.fogo(cx_,cy_,.48,.15,.28,2.0)
        elif 'fogo' in n: c.anel(cx_,cy_,0,.14,w*.36,w*.5,(130,118,104),PEDRA,12); c.toras(cx_,cy_,.02,w*.34); c.fogo(cx_,cy_,.10,w*.24,.55,5)
        elif 'lenha' in n: [c.mb((x0+.05,y0+.08+.12*(j%5),.07+.12*(j//5)),(x1-.05,y0+.08+.12*(j%5),.07+.12*(j//5)),.055,(140,102,66),tex=TAB) for j in range(20) if y0+.08+.12*(j%5)<y1]
        elif 'balde' in n: c.co(cx_,cy_,0,.13,.17,.30,m,TAB)
        elif 'barris' in n: [c.co(cx_,y0+d*t,0,.28,.28,.85,m,TABY) for t in (.18,.5,.82)]
        elif 'tina' in n: c.co(cx_,cy_,0,w*.42,w*.5,.45,m,TAB); c.co(cx_,cy_,.44,w*.44,w*.44,.012,(40,62,64),AGUA)
        elif 'forno' in n: c.el(cx_,cy_,.35,w*.5,d*.5,.62,(196,150,104),CAL); c.cx(cx_-.17,y0-.02,.18,cx_+.17,y0+.1,.46,(20,14,10))
        elif 'prateleira' in n: [c.cx(x0,y0,z,x1,y1,z+.04,m,TAB) for z in (.8,1.3)]
        elif 'cepo' in n: c.co(cx_,cy_,0,.2,.2,.45,m,TAB)
        elif 'fogão' in n: c.cx(x0,y0,0,x1,y1,.55,(170,120,86),PEDRA)
        elif 'pilar' in n: c.cx(x0,y0,0,x1,y1,1.1,(186,176,156),PEDRA)
        elif 'remos' in n or 'lanças' in n: [c.mb((x0+.1+.05*j,y0+.1,.1+.13*j),(x0+.1+.05*j,y1-.1,.1+.13*j),.03,(170,130,86)) for j in range(6)]
        elif 'vassoura' in n: jarro(c,cx_,cy_,0,.15,.35)
def tom(im,exp=1.0,brilho=.9,sat=.86,frio=0,comp=.74,chave=.21,me=None):
    bl=lambda a,r:np.stack([_g(a[...,i],r) for i in range(3)],2); HH,W=im.shape[:2]
    lw=np.array([.2126,.7152,.0722]); lum=np.maximum(im@lw,1e-4); me=me or np.exp(np.mean(np.log(np.clip(lum,.004,6)))); l2=(lum/me)**comp; im=im/lum[...,None]*l2[...,None]*chave*exp
    im=im+brilho*(bl(np.clip(im-1.0,0,4),3)*.14+bl(np.clip(im-1.0,0,4),11)*.12)
    im=(im*(2.51*im+.03))/(im*(2.43*im+.59)+.14); im=np.clip(im,0,1); l=im@np.array([.3,.59,.11]); im=np.clip(l[...,None]+(im-l[...,None])*sat,0,1)**(1/2.2)
    if frio: im=im*np.array([.94,.97,1.05])
    v=np.linspace(-1,1,W)[None,:]**2+np.linspace(-1,1,HH)[:,None]**2; im=np.clip(im*(1-.10*v[...,None]),0,1)
    return im
def acende(c,cam,alvo,fov=58,hora=12.15,W=640,HH=360,spp=48,nev=.012,exp=1.0,saltos=4,interior=1,ceu=None,sol=None,nome='x',sem=1,brilho=.9,claro=1.0,sat=.86,crepus=0,comp=.74,chave=.21,guarda=1,gira=0,me=None,fumo=None,iter_=2,pasta='fin/'):
    t0=time.time(); A=np.array(c.p,np.float32); g=G_(); s=sun(.02+(hora-6)/13*.71)
    sd=(s[0],-s[2],s[1]) if s else (0,0,1); gq=math.radians(gira); sd=(sd[0]*math.cos(gq)-sd[1]*math.sin(gq),sd[0]*math.sin(gq)+sd[1]*math.cos(gq),sd[2]); k=min(1,max(0,(sd[2]-.02)*3)) if s else 0
    E=(11*k,(10.2-3.5*(1-min(1,sd[2]*1.6)))*k,(8.6-6*(1-min(1,sd[2]*1.6)))*k)
    if sol is not None: E=sol
    ce=ceu or ((.26,.44,.80),(.72,.80,.88))
    g.sol[:]=sd; g.solE[:]=E; g.ceu[:]=ce[0]; g.hor[:]=ce[1]; g.nev=nev; g.agua[:]=c.agua or (0,0,0,0,0); g.saltos=saltos; g.interior=interior; g.fu[:]=fumo or (0,)*12
    por=np.array(c.por if interior else [],np.float32).reshape(-1); lz=np.array(c.lz,np.float32).reshape(-1); g.npor=len(por)//9; g.nluz=len(lz)//7
    v=[]; p_=getattr(c,'p_',None)
    if p_ and interior and s and E[0]>0 and not hasattr(p_,'fenda'):
        ex,ez=s[0]/s[1],s[2]/s[1]; L_=p_.L; zt=getattr(p_,'alvoz',0)
        for (u,vv,r) in p_.boca: ho=p_.alto-zt; fl=math.pi*r*r*s[1]*max(.2,1-math.hypot(ex,ez)*.25/(2*r))*.40/math.pi; v+=[u-ex*ho,L_-(vv-ez*ho),zt,r,*[q*fl for q in E]]
        for u,vv,o,w,k in p_.jan:
            if o!='S': continue
            z0,z1={'r':(1.6,2.2),'c':(1.5,1.8),'a':(1.0,1.6)}[k]; hz=(z0+z1)/2; fl=w*(z1-z0)*.55*s[2]*.40/math.pi; v+=[u-ex*hz,L_-(vv-ez*hz),0,.24,*[q*fl for q in E]]
        if hasattr(p_,'fresta'): u,vv,w,dd,f=p_.fresta; fl=w*dd*s[1]*.4/math.pi; v+=[u-ex*(f-.75),L_-(vv-ez*(f-.75)),.75,.25,*[q*fl for q in E]]
    v=v[:35]; g.nv=len(v)//7
    for i,q in enumerate(v): g.v[i]=q
    d=np.array(alvo,float)-np.array(cam,float); ca=np.array([*cam,*d,math.tan(math.radians(fov/2))],np.float32)
    P=lambda a:a.ctypes.data_as(FP); pp=P(por) if len(por) else P(np.zeros(9,np.float32)); pl=P(lz) if len(lz) else P(np.zeros(7,np.float32))
    def passa(w,h,n,modo,sa):
        g.modo=modo; g.saltos=sa; ar=[np.zeros((h,w,3),np.float32) for _ in range(4)]; dep=np.zeros((h,w),np.float32); nv,em=np.zeros((h,w,3),np.float32),np.zeros((h,w,3),np.float32); so,ind,alb,nor=ar
        Lb.render(P(A),len(A),P(ca),ctypes.byref(g),pp,pl,w,h,n,sem+modo,P(so),P(ind),P(alb),P(nor),P(dep),P(nv),P(em)); nor/=np.linalg.norm(nor,axis=2,keepdims=True)+1e-6; return so,ind,alb,nor,dep,nv,em
    so,i1,alb,nor,dep,_,em=passa(W,HH,spp,1,2)          # a luz direta, a cor e a forma, no tamanho inteiro
    w2,h2=(W+1)//2,(HH+1)//2; _,ind,al2,no2,de2,nv,_=passa(w2,h2,int(spp*1.5+2),2,saltos)   # a luz que volta das paredes e a fumaça, em metade do tamanho
    Lb.atrous(P(ind),P(no2),P(de2),P(al2),w2,h2,iter_,ctypes.c_float(3.0))
    yy=(np.arange(HH)+.5)/2-.5; xx=(np.arange(W)+.5)/2-.5; y0=np.floor(yy).astype(int); x0=np.floor(xx).astype(int); fy=(yy-y0)[:,None]; fx=(xx-x0)[None,:]; I=np.zeros((HH,W,3),np.float32); N_=np.zeros((HH,W,3),np.float32); S_=np.full((HH,W),1e-6,np.float32)
    for dy in (0,1):
        for dx in (0,1):
            j=np.clip(y0+dy,0,h2-1); i=np.clip(x0+dx,0,w2-1); wb=((fy if dy else 1-fy)*(fx if dx else 1-fx)).astype(np.float32)+.02; ji=np.ix_(j,i); w_=wb*(.02+np.clip((no2[ji]*nor).sum(2),0,1)**6)*np.exp(-np.abs(de2[ji]-dep)/(.05*dep+.05)); I+=ind[ji]*w_[...,None]; S_+=w_; N_+=nv[ji]*((fy if dy else 1-fy)*(fx if dx else 1-fx))[...,None]
    ind=I/S_[...,None]+i1; nv=N_; bl=lambda a,r:np.stack([_g(a[...,i],r) for i in range(3)],2)
    im=so+ind*alb+bl(nv,3.0*W/816)+em
    np.save(f'{pasta}{nome}.npy',im.astype(np.float16)) if guarda else 0
    im=tom(im,exp,brilho,sat,s is None or crepus,comp,chave,me)
    o=Image.fromarray((im*255).astype(np.uint8)); o.save(f'{pasta}{nome}.png'); print(nome,len(A),'pecas','%.0f s'%(time.time()-t0),flush=True); return o
def _g(a,r):
    n=int(r*3)+1; k=np.exp(-.5*(np.arange(-n,n+1)/r)**2); k/=k.sum(); H,W=a.shape
    f=np.fft; hh,ww=H+2*n,W+2*n; b=np.pad(a,n,mode='edge'); kk=np.zeros((hh,ww)); kk[:2*n+1,:2*n+1]=np.outer(k,k)
    return f.irfft2(f.rfft2(b)*f.rfft2(kk),(hh,ww))[2*n:2*n+H,2*n:2*n+W]
