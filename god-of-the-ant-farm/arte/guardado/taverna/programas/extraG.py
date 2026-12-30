# as vistas especiais: o velho no seu braço, as duas bolsas do norte, e as seis casas às cinco da tarde
from cams import *
import random,math,numpy as np
import norteG as N
from norteG import *
import figT as T
def cinza(c,i0,i1,k=.6,l=1.0):   # acinzenta (sol e sal) as cores das peças i0..i1
    for q in range(i0,i1):
        p=c.p[q] if hasattr(c,'p') else None
        if p is None: return
def bolsa_porto():
    c=N.nortec(gente_=1,brea=(2,5),luzes=(3,),tom_=.82); g=c.g if hasattr(c,'g') else None
    CZ=(118,120,116)
    # remendos: tábuas claras e cinzentas, pregadas por cima do casco da rua
    R=random.Random(4)
    for x,a,l,k in ((2.2,.42,.9,(118,108,92)),(3.5,.60,.8,(84,84,80)),(5.7,.36,1.0,(128,112,88)),(6.4,.66,.7,(96,94,88)),(1.6,.62,.6,(100,84,66)),(6.7,.20,.8,(88,90,86)),(4.6,.75,.7,(112,98,78))):
        P=[N.ponto(x+l*q,a+da,-1,.050) for da in (0,.085) for q in (0,1)]; c.quad(P[0],P[1],P[3],P[2],k,VX)
        for q in (.06,.94):
            o=N.ponto(x+l*q,a+.042,-1,.056); c.el(*o,.014,.012,.014,(60,50,44))
    # a rede a secar, da quilha até duas estacas; as boias de cortiça e as pedras
    A,B,C_,D_=np.array((5.75,-.50,1.95)),np.array((8.3,-.35,1.75)),np.array((8.4,-.75,.10)),np.array((5.65,-.90,.12)); f=lambda u,v:(A*(1-u)+B*u)*(1-v)+(D_*(1-u)+C_*u)*v+np.array((0,-.12*math.sin(math.pi*u),-.22*math.sin(math.pi*u)*(1-v)))
    for i in range(27): 
        for j in range(12): c.mb(tuple(f(i/26,j/12)),tuple(f(i/26,(j+1)/12)),.0065,(150,132,98))
    for j in range(15):
        for i in range(20): c.mb(tuple(f(i/20,j/14)),tuple(f((i+1)/20,j/14)),.0065,(150,132,98))
    for i in range(9): c.el(*f((i+.5)/9,0),.055,.045,.040,(186,150,104))
    for i in range(6): c.el(*f((i+.5)/6,1.0),.06,.05,.05,(112,110,104),PEDRA)
    for x,y in ((5.75,-.50),(8.3,-.35)): c.mb((x,y,0),(x,y,2.05),.045,(116,104,88),tex=VZ)
    # os remos, encostados; a escora do casco é um remo quebrado
    for x,dx,h in ((2.35,.35,2.5),(2.62,.20,2.65),(1.55,-.2,1.9)):
        a=np.array((x,.10,0)); b=np.array((x+dx,.95,h)); c.mb(tuple(a),tuple(b),.030,(150,142,124),tex=VZ); d=(b-a)/np.linalg.norm(b-a); m=a+d*.32; c.cy(m[0],m[1],m[2]-.30,.080,.016,.62,.4,(156,146,126),VZ)
    # o peixe seco no varal; o cesto; a água e os mastros à esquerda
    c.mb((-.6,.3,1.75),(.55,.9,1.70),.028,(120,106,86)); [c.mb((-.5+.14*i,.35+.075*i,1.72),(-.5+.14*i,.35+.075*i,1.36),.040,(206,190,150),.018) for i in range(8)]; c.mb((-.6,.3,0),(-.6,.3,1.8),.04,(110,98,80),tex=VZ)
    c.cx(-60,-20,-.02,-2.2,60,.012,(20,30,40),AGUA); 
    for x,y,h in ((-7,3,5.2),(-11,8,6.4),(-15,2.5,5.8)): c.mb((x,y,0),(x,y,h),.07,(96,78,58),.05); c.mb((x-1.3,y,h*.82),(x+1.3,y,h*.82),.05,(96,78,58)); c.mb((x-2.6,y,.35),(x+2.6,y,.35),.34,(70,54,42),.30); c.mb((x+2.6,y,.35),(x+3.4,y,1.3),.22,(70,54,42),.06); c.mb((x-2.6,y,.35),(x-3.3,y,1.1),.22,(70,54,42),.06)
    return c
def bolsa_rica():
    c=N.nortec(gente_=1,brea=(),luzes=(1,2,4,5),tom_=1.0)
    # a roda de proa inteira e baixa: desce da quilha, encosta na laje e acaba num corte reto; sem espiral
    P=[tuple(N.ponto(x,1.0,-1,.05)) for x in (3.4,2.9,2.4,1.95,1.55,1.22,.98,.80)]; P=[(p[0],N.YCn,p[2]) for p in P]+[(.62,N.YCn,.52),(.40,N.YCn,.26),(.08,N.YCn,.15),(-.30,N.YCn,.15)]
    for k,(a,b) in enumerate(zip(P,P[1:])): r=.075+.085*min(1,k/7); c.mb(a,b,r,(126,86,54),.075+.085*min(1,(k+1)/7),VZ)
    for k in range(34):   # a trança rasa que corre na roda, do lado da rua
        t=3.2+k/34*(len(P)-4.2); i=int(t); f=t-i; a,b=P[i],P[min(i+1,len(P)-1)]; x=a[0]+(b[0]-a[0])*f; z=a[2]+(b[2]-a[2])*f; s_=.050*math.sin(k*1.35); r=.075+.085*min(1,t/7); c.el(x+s_,N.YCn-r-.004,z+s_*.4,.036,.018,.036,(186,138,84))
    c.cx(-.50,N.YCn-.30,0,.55,N.YCn+.30,.05,(150,146,136),LAJE)
    # as lajes da frente, o poste do banco, uma luz só: a de dentro da porta
    [c.cx(2.6+.66*i,-.55+.06*(i%2),0,2.6+.66*i+.63,.55,.045+.01*(i%3),(158-8*(i%3),152-6*(i%2),142),PEDRA) for i in range(6)]
    lamp(c,5.02,1.02,1.52,1.5,(150,120,70))
    return c
def velho_no_braco():   # os astecas: o segredo é contado na rua, longe do tambor, por quem você leva para casa
    import astG as A
    c=A.ast(gente_=2); V=(6.93,-4.56); O=(7.80,-5.20)
    T.g(c,V[0],V[1],O,'pe',1,quem='v',h=1.52,olha=(8.3,-5.0),tun=(222,206,172),manto=(70,104,116),longa=1,mao=(7.42,-4.98,1.06),mao2=(7.10,-4.36,1.12))
    # o seu braço, com a mão dele por cima; o ocote que ele leva para ver o chão
    c.mb((8.02,-5.02,1.02),(7.52,-4.80,1.03),.058,(168,110,74),.044); c.el(7.42,-4.88,1.075,.055,.045,.030,(150,96,66)); c.mb((7.98,-5.03,1.04),(7.74,-4.92,1.04),.085,(150,58,44),.075)
    c.mb((7.10,-4.36,.98),(7.12,-4.34,1.30),.012,(150,96,54)); c.fogo(7.12,-4.34,1.30,.026,.12,.30,3,2)
    for x,y,p in ((1.6,-1.2,(3,-4)),(2.3,-1.3,(1.6,-1.2))): T.g(c,x,y,p,'pe',int(x*3),tun=(214,204,180))
    return c
VI.update({'nordico-porto':((8.7,-5.6,1.75),(3.9,1.6,1.65),60,dict(me=.040,fumo=None)),'nordico-rica':((-1.3,-5.7,1.75),(3.7,2.0,1.80),60,dict(me=.040,fumo=None)),
 'asteca-dois':((7.80,-5.20,1.60),(6.42,-3.72,1.42),62,dict(me=.060,fumo=None))})
# ---------------------------------------------------------------- às cinco da tarde: a casa cheia, o sol baixo que vem pela rua, da esquerda
CEU17=((.16,.21,.36),(1.15,.62,.30)); CEI17=((.10,.13,.22),(.62,.36,.20)); SOL17=(9.6,5.0,1.9)
def n17():
    c=N.nortec(gente_=2,luzes=(),fogo_=.55); c.luz(4.65,-1.6,1.5,.7,(17,11.6,6.8)); return c
def r17():
    import romG as Rm
    return Rm.rom(gente_=1,noite=0,cheio=1)
def g17():
    import greG as Gg
    return Gg.gre(gente_=1,noite=0)
def e17():
    import egiG as Eg
    c=Eg.egi(1,noite=0,vista='terraco'); Eg.nilo(c); return c
def a17():
    import astG as A
    return A.ast(gente_=2,noite=0)
def p17():
    import primG as Pg
    c=Pg.prim(2,luz_=0); c.luz(4.0,4.35,3.05,.55,(5.4,4.2,3.0)); c.luz(4.0,-.9,.6,.45,(3.4,2.3,1.3)); return c

VI['bolsa-porto']=VI['nordico-porto']; VI['bolsa-rica']=VI['nordico-rica']
VI['nordico-17h']=(*VI['nordico-porta'][:3],dict(me=.30,comp=1.0,fumo=(.004,.045,1.2,3.1,.3,.3,7.6,7.7,.95,.88,.74,1.2),ce=CEI17))
VI['romano-17h']=((7.35,-3.1,1.66),(3.7,2.3,1.30),66,dict(me=.34,fumo=None,sol=SOL17,hora=16.6,ce=CEU17))
VI['grego-17h']=((1.42,2.95,1.62),(5.3,7.1,1.30),84,dict(me=.32,fumo=None,sol=SOL17,hora=16.2,ce=CEU17))
VI['egipcio-17h']=(*VI['egipcio-terraco'][:3],dict(me=.34,fumo=None,sol=SOL17,hora=16.6,ce=CEU17))
VI['asteca-17h']=((4.75,-.30,1.65),(4.75,8,1.35),84,dict(me=.32,fumo=None,sol=SOL17,hora=16.4,ce=CEU17))
VI['classico-17h']=(*VI['classico-porta'][:3],dict(me=.32,comp=1.0,fumo=(.004,.02,.8,2.6,.6,1.1,7.4,7.7,.8,.76,.66,.8),ce=CEI17))
C17=dict(nordico=n17,romano=r17,grego=g17,egipcio=e17,asteca=a17,classico=p17)
# ---------------------------------------------------------------- de dia, da rua, antes de abrir (≈ 13h)
SOL13=(7.2,6.2,4.7); CEU13=((.20,.33,.60),(.74,.82,.88))
def d_n(): return N.nortec(gente_=0,luzes=(),luz_=0,fogo_=0)
def d_r():
    import romG as Rm
    return Rm.rom(gente_=0,noite=0,cheio=0,tabuas=10)
def d_g():
    import greG as Gg
    return Gg.gre(gente_=0,noite=0)
def d_e():
    import egiG as Eg
    return Eg.egi(0,noite=0,vista='terraco')
def d_a():
    import astG as A
    return A.ast(gente_=0,noite=0)
def d_p():
    import primG as Pg
    return Pg.prim(0,luz_=0)
CD=dict(nordico=d_n,romano=d_r,grego=d_g,egipcio=d_e,asteca=d_a,classico=d_p)
for _p in CD: VI[_p+'-ruadia']=(*VI[_p+'-rua'][:3],dict(me=.44,fumo=None,sol=SOL13,hora=13.4,ce=CEU13))
