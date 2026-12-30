from cams import *
from figT import telha
from cenaG import *
import subprocess,random,math
# as vizinhas, em bruto: a forma da casa comum de cada povo, com a porta escura e uma janela fraca; servem só para ver a taverna entre elas
def agua2(c,x0,x1,y0,y1,h,cum,cor,tex,b=.40,ao='x'):   # telhado de duas águas; ao: para onde corre a cumeeira
    if ao=='x':
        m=(y0+y1)/2; q=(cum-h)/(m-y0); hb=h-b*q
        c.quad((x0-b,y0-b,hb),(x1+b,y0-b,hb),(x1+b,m,cum),(x0-b,m,cum),cor,tex); c.quad((x1+b,y1+b,hb),(x0-b,y1+b,hb),(x0-b,m,cum),(x1+b,m,cum),cor,tex)
        c.quad((x0-b,y0-b,hb-.16),(x1+b,y0-b,hb-.16),(x1+b,y0-b,hb),(x0-b,y0-b,hb),tuple(v*.8 for v in cor),tex); return (('x',x0),('x',x1)),(y0,y1,h,cum)
    m=(x0+x1)/2; q=(cum-h)/(m-x0); hb=h-b*q
    c.quad((x0-b,y1+b,hb),(x0-b,y0-b,hb),(m,y0-b,cum),(m,y1+b,cum),cor,tex); c.quad((x1+b,y0-b,hb),(x1+b,y1+b,hb),(m,y1+b,cum),(m,y0-b,cum),cor,tex)
    return (('y',y0),('y',y1)),(x0,x1,h,cum)
def oitao(c,r,cor,tex):
    L,(a0,a1,h,cum)=r; m=(a0+a1)/2
    for e,q in L: (c.tri((q,a0,h),(q,a1,h),(q,m,cum),cor,tex) if e=='x' else c.tri((a0,q,h),(a1,q,h),(m,q,cum),cor,tex))
def porta(c,x,y,l=.95,h=1.95,mol=None,cor=(58,40,28)):
    if mol: c.cx(x-l/2-.14,y-.06,0,x+l/2+.14,y+.02,h+.16,mol,CAL)
    c.cx(x-l/2,y-.09,0,x+l/2,y+.02,h,cor,VZ)
def janela(c,x,y,z,l=.5,h=.45,acesa=0,cor=(40,30,26)):
    c._(0,0,[x,y,z,l/2,.03,h/2,0],(120,62,26) if acesa else cor,(.060*acesa,.024*acesa,.005*acesa))
def barra(c,x0,x1,y,h,cor): c.cx(x0,y-.02,0,x1,y+.02,h,cor,CAL)
def chato(c,x0,x1,y0,y1,h,cor,tex,par=.35): c.cx(x0,y0,0,x1,y1,h,cor,tex); [c.cx(a,b,h,a1,b1,h+par,cor,tex) for a,b,a1,b1 in ((x0,y0,x1,y0+.2),(x0,y1-.2,x1,y1),(x0,y0,x0+.2,y1),(x1-.2,y0,x1,y1))]
def vizinhas(c,p):
    A,B,C_,D=(-8.7,-.7),(8.7,16.2),(-17.6,-9.4),(16.9,25.5)
    if p=='nordico':
        W=(118,92,66); T1,T2=(104,102,70),(142,120,78)
        for (x0,x1),h,cum,cor,ao in ((A,1.7,4.6,T2,'x'),(C_,1.6,4.2,T1,'x'),(D,1.7,4.7,T1,'x')): c.cx(x0,.6,0,x1,7.4,h,W,VZ); oitao(c,agua2(c,x0,x1,.6,7.4,h,cum,cor,PALHA,.55,ao),W,VZ); porta(c,x0+3.4,.6,.9,1.55); janela(c,x0+5.6,.58,1.15,.34,.26,1 if ao and x0<-9 else 0)
        c.cx(9.3,.3,0,14.7,8,1.9,W,VZ); oitao(c,agua2(c,9.3,14.7,.3,8,1.9,5.2,T1,PALHA,.55,'y'),W,VZ); porta(c,12.0,.3,.95,1.7); janela(c,13.4,.28,1.5,.30,.26,1)
    elif p=='grego':
        P=(232,226,212); T=(178,98,66)
        c.cx(A[0],.3,0,A[1],7.6,5.4,P,CAL); telha(c,A[0]-.2,A[1]+.2,(.0,5.35),(3.9,6.5),.42,.10,T,4); barra(c,*A,.3,.9,(150,76,56)); porta(c,-6.4,.3,1.0,2.0); janela(c,-4.2,.28,4.1,.55,.7,.0); janela(c,-2.2,.28,4.1,.55,.7,1); janela(c,-6.4,.28,4.1,.55,.7)
        c.cx(B[0],.3,0,B[1],7.6,3.2,P,CAL); telha(c,B[0]-.2,B[1]+.2,(.0,3.1),(3.9,4.2),.42,.10,T,4); barra(c,*B,.3,.9,(150,76,56)); porta(c,10.9,.3,1.0,2.0); janela(c,14.0,.28,2.3,.4,.4)
        c.cx(C_[0],.3,0,C_[1],7.6,3.3,P,CAL); telha(c,C_[0]-.2,C_[1]+.2,(.0,3.2),(3.9,4.3),.42,.10,T,3); c.cx(D[0],.3,0,D[1],7.6,5.6,P,CAL); telha(c,D[0]-.2,D[1]+.2,(.0,5.5),(3.9,6.6),.42,.10,T,3); porta(c,19.5,.3); janela(c,22.5,.28,4.2,.55,.7,1)
    elif p=='romano':
        P=(212,184,138); T=(176,92,60); R_=(142,52,42)
        c.cx(A[0],.3,0,A[1],7.6,6.0,P,CAL); telha(c,A[0]-.2,A[1]+.2,(-.25,5.9),(3.9,7.1),.42,.10,T,4); barra(c,*A,.3,1.1,R_); porta(c,-6.2,.3,1.1,2.2); [janela(c,x,.28,4.5,.6,.8,k) for x,k in ((-7.2,0),(-4.7,1),(-2.2,0))]
        c.cx(B[0],.3,0,B[1],7.6,3.6,P,CAL); telha(c,B[0]-.2,B[1]+.2,(-.25,3.5),(3.9,4.7),.42,.10,T,4); barra(c,*B,.3,1.1,R_); porta(c,11.4,.3,1.1,2.2); janela(c,14.3,.28,2.5,.5,.4)
        c.cx(C_[0],.3,0,C_[1],7.6,3.6,P,CAL); telha(c,C_[0]-.2,C_[1]+.2,(-.25,3.5),(3.9,4.7),.42,.10,T,3); c.cx(D[0],.3,0,D[1],7.6,6.2,P,CAL); telha(c,D[0]-.2,D[1]+.2,(-.25,6.1),(3.9,7.3),.42,.10,T,3); janela(c,20,.28,4.6,.6,.8,1)
    elif p=='egipcio':
        P=(176,134,92); M=(226,212,184)
        chato(c,A[0],A[1],.3,7.6,3.2,P,ADOBE); porta(c,-3.0,.3,.9,1.95,M); [janela(c,x,.28,2.6,.36,.26,k) for x,k in ((-7.4,0),(-6.2,1))]
        chato(c,B[0],B[1],.3,7.6,5.9,P,ADOBE); porta(c,10.4,.3,.9,1.95,M); [janela(c,x,.28,z,.36,.30,k) for x,z,k in ((13.2,2.5,0),(10.2,4.7,1),(12.6,4.7,0),(15.0,4.7,0))]
        chato(c,C_[0],C_[1],.3,7.6,5.6,P,ADOBE); chato(c,D[0],D[1],.3,7.6,3.3,P,ADOBE); janela(c,-12,.28,4.5,.36,.30,0)
    elif p=='asteca':
        P=(228,218,198); R_=(150,52,40); T=(150,122,76)
        for (x0,x1),h,ao in ((A,2.4,'x'),(B,2.6,'x')): c.cx(x0,1.4,0,x1,6.9,h,P,CAL); oitao(c,agua2(c,x0,x1,1.4,6.9,h,h+2.6,T,PALHA,.5,ao),P,CAL); barra(c,x0,x1,1.4,.5,R_); porta(c,x0+3.6,1.4,1.0,1.8); janela(c,x0+3.6,1.33,1.1,.55,.9,1 if x0<0 else 0,(58,40,28))
        c.cx(C_[0],.3,0,C_[1],7.6,3.0,P,CAL); barra(c,*C_,.3,.5,R_); c.cx(D[0],.3,0,D[1],7.6,3.2,P,CAL); barra(c,*D,.3,.5,R_); porta(c,19.5,.3)
    else:
        P=(188,146,102); V=(120,84,54)
        chato(c,A[0],A[1],.3,7.6,3.0,P,ADOBE); [c.mb((x,.05,2.75),(x,.4,2.75),.07,V) for x in [A[0]+.6+.9*i for i in range(8)]]; porta(c,-5.2,.3,.95,1.9); janela(c,-2.4,.28,2.1,.34,.30,1)
        chato(c,B[0],B[1],.3,7.6,4.9,P,ADOBE); [c.mb((x,.05,2.6),(x,.4,2.6),.07,V) for x in [B[0]+.6+.9*i for i in range(8)]]; porta(c,13.2,.3,.95,1.9); janela(c,10.6,.28,3.8,.36,.32)
        chato(c,C_[0],C_[1],.3,7.6,4.6,P,ADOBE); chato(c,D[0],D[1],.3,7.6,3.1,P,ADOBE)
S_=dict(nordico=1,egipcio=1,grego=-1,romano=-1,asteca=-1,classico=-1)
for _p,_s in S_.items():
    _c=VI[_p+'-rua']; VI[_p+'-viz']=((4+_s*7.2,-16.5,1.70),(4+_s*.4,2.6,2.05),48,dict(_c[3],**(dict(me=.052) if _p=='nordico' else {})))
def cenaV(p):
    if p=='nordico':
        import norteG; c=norteG.nortec()
    elif p=='romano':
        import romG; c=romG.rom()
    elif p=='grego':
        import greG; c=greG.gre()
    elif p=='egipcio':
        import egiG; c=egiG.egi(vista='rua')
    elif p=='asteca':
        import astG; c=astG.ast()
    else:
        import primG; c=primG.prim()
    vizinhas(c,p); return c
