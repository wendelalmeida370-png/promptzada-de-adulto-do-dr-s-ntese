# as peças comuns dos estudos (x = u, da esquerda para a direita de quem entra; y = 8 - v, da rua para dentro; z alto; metros)
from cenaG import *
import cenaG, random, math
NAT=(142,98,62)
def muro(c,ex,q0,q1,a0,a1,z1,vaos=(),cor=(230,220,200),tex=CAL,z0=0,barra=None):
    cs=sorted(set([a0,a1]+[v[0] for v in vaos]+[v[1] for v in vaos]))
    for i in range(len(cs)-1):
        a,b=cs[i],cs[i+1]; m=(a+b)/2
        if b-a<1e-3 or a<a0-1e-6 or b>a1+1e-6: continue
        zz=[(z0,z1)]
        for v in vaos:
            if v[0]<m<v[1]:
                n=[]
                for p,q in zz:
                    if v[2]>p: n.append((p,min(q,v[2])))
                    if v[3]<q: n.append((max(p,v[3]),q))
                zz=[(p,q) for p,q in n if q-p>1e-3]
        for p,q in zz:
            if ex=='x': c.cx(a,q0,p,b,q1,q,cor,tex)
            else: c.cx(q0,a,p,q1,b,q,cor,tex)
            if barra and p<barra[1]:
                h=min(q,barra[1])
                if ex=='x': c.cx(a,q0-.004,p,b,q0+.001,h,barra[0],CAL); c.cx(a,q1-.001,p,b,q1+.004,h,barra[0],CAL)
                else: c.cx(q0-.004,a,p,q0+.001,b,h,barra[0],CAL); c.cx(q1-.001,a,p,q1+.004,b,h,barra[0],CAL)
def lamp(c,x,y,z,k=1.0,corpo=(150,92,60)):   # lamparina: barro e uma chama de dois dedos
    c.el(x,y,z+.02,.055,.04,.025,corpo); c.el(x+.045,y,z+.065,.012,.012,.030,(0,0,0),0,(9*min(1,k+.3),4.4*min(1,k+.3),1.2)); c.luz(x+.045,y,z+.09,.02,(.95*k,.47*k,.15*k))
def brasa(c,x,y,z,rx,ry,k=1.0):
    R=random.Random(int(x*97+y*31))
    for i in range(16): a,q=R.random()*6.28,math.sqrt(R.random()); b=.2+.8*R.random(); c.el(x+rx*q*math.cos(a),y+ry*q*math.sin(a),z+.02,.05,.05,.035,(60,40,32),0,(2.4*k*b,1.0*k*b**1.6,.16*k*b*b))
    c.luz(x,y,z+.12,min(rx,ry)*.7,(1.0*k,.36*k,.08*k))
def tocha(c,x,y,z,k=1.0): c.mb((x,y,z-.7),(x,y,z),.03,(90,60,38)); c.fogo(x,y,z,.07,.30,1.9*k,6,int(x*10+y*7))
def vigas(c,x0,y0,x1,y1,z,passo=.55,ao='x',r=.07,cor=(120,82,52),tex=TAB):
    n=int(((y1-y0) if ao=='x' else (x1-x0))/passo)
    for i in range(n+1):
        q=(y0 if ao=='x' else x0)+passo*(i+.3)
        if ao=='x' and q<y1: c.mb((x0,q,z),(x1,q,z),r,cor,tex=tex)
        if ao=='y' and q<x1: c.mb((q,y0,z),(q,y1,z),r,cor,tex=tex)
def copo(c,x,y,z,cor=(170,104,66)): c.co(x,y,z,.028,.042,.075,cor)
TUN=[(150,70,46),(206,204,196),(92,104,96),(72,92,116),(120,48,46),(228,224,212),(84,92,120),(74,86,56)]
def g(c,x,y,para,pose='banco',i=0,**k):   # gente voltada para um ponto
    yaw=math.atan2(para[0]-x,para[1]-y); k.setdefault('tun',TUN[i%8]); k.setdefault('pele',PELE_[i%5]); k.setdefault('cab',CAB_[i%4]); return gente(c,x,y,yaw,pose,**k)
PELE_=[(168,116,80),(186,134,96),(146,98,66),(120,80,54),(196,150,112)]; CAB_=[(48,36,28),(70,48,30),(36,28,24),(120,88,56)]
CEU_DUSK=((.020,.034,.085),(.17,.105,.085)); CEU_NOITE=((.006,.010,.026),(.020,.024,.040)); CEU_TARDE=((.22,.36,.62),(.86,.66,.42))
V74=2*math.degrees(math.atan(math.tan(math.radians(37))*9/16))  # abertura vertical de uma tela 16:9 com 74 graus de lado a lado
