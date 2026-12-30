from kitG import *
# ------------------------------------------------ ROMANO: a rua entra na casa
MARM=[(226,220,208)]*5+[(206,200,190)]*4+[(188,184,178)]*2+[(214,198,170)]*3+[(150,152,150),(196,164,120),(158,84,66),(112,128,112),(92,96,104),(238,234,226)]
def retalhos(c,eixo,q,a0,a1,z0,z1,sem=3,fora=-1,n=0):   # cacos de mármore: um sobre o outro, cada um cortado de um jeito, a massa aparece entre eles
    R=random.Random(sem); A=(a1-a0)*(z1-z0); N=int(A*58); S=.0
    for k in range(N):
        w=.05+.13*R.random()**1.6; h=.04+.10*R.random()**1.4; a=a0+w+(a1-a0-2*w)*R.random(); z=z0+h+(z1-z0-2*h)*R.random(); cor=MARM[int(R.random()*len(MARM))]; f=.90+.14*R.random(); cor=tuple(min(250,v*f) for v in cor); e=.004+.010*k/N
        if eixo=='x':
            if R.random()<.62: c.cx(a-w,q-e,z-h,a+w,q+.01,z+h,cor,LISO)
            else: c.el(a,q,z,w*1.05,e,h*1.1,cor)
        else:
            if R.random()<.62: c.cx(q-e,a-w,z-h,q+.01,a+w,z+h,cor,LISO)
            else: c.el(q,a,z,e,w*1.05,h*1.1,cor)
    return N
def romano(gente_=1,noite=1,cheio=1,tabuas=0):
    c=Cena(); FIM=tabuas>0; P=(204,176,136); B=(112,46,38); W=(196,166,126)
    c.cx(-8,-9,-.3,16,.3,0,(120,112,100),LAJE); c.cx(.3,.3,-.3,7.7,1.62,.12,(170,160,142),LAJE); c.cx(.3,1.62,-.3,7.7,7.7,.12,(150,112,82),TERRA)
    muro(c,'x',1.62,1.90,.3,7.7,3.3,[(2.75,6.55,.12,2.5),(.95,1.55,1.30,1.80)],P,CAL,.12,(B,1.15)); c.cx(2.55,1.60,2.5,6.75,1.92,2.78,(92,62,42),TAB)
    muro(c,'y',.3,.58,1.62,7.7,3.3,[],P,CAL,.12,(B,1.15)); muro(c,'y',7.42,7.7,1.62,7.7,3.3,[],P,CAL,.12,(B,1.15)); muro(c,'x',7.42,7.7,.3,7.7,3.3,[],P,CAL,.12,(B,1.15))
    c.cx(.3,1.62,3.0,7.7,7.7,3.12,(120,84,56),TABY); vigas(c,.58,1.9,7.42,7.42,2.93,.62,'x',.075)
    for i in range(33): c.mb((.38+.226*i,1.5,3.40),(.38+.226*i,.40,2.96),.075,((168,84,58),(152,72,48),(182,98,70))[i%3],tex=LISO)        # o beiral de telha
    c.cx(.3,.42,2.78,7.7,1.62,2.84,(110,78,52),TABY); c.cy(4.0,.96,3.0,7.4,1.16,.10,0,(150,72,48),LISO)
    # o balcao em L, de pedacos de pedra; cinco potes enterrados
    c.cx(3.7,1.62,.12,6.55,2.27,1.02,(196,180,150),LISO); c.cx(3.7,2.27,.12,4.35,3.72,1.02,(196,180,150),LISO)
    n=retalhos(c,'x',1.62,3.7,6.55,.16,1.0,3)+retalhos(c,'y',3.70,1.62,3.72,.16,1.0,5)
    R=random.Random(8)
    for i in range(70):
        x,y=3.72+2.8*R.random(),1.64+.6*R.random(); s=.05+.07*R.random(); c.cx(max(3.7,x-s),max(1.62,y-s*.8),1.02,min(6.55,x+s),min(2.27,y+s*.8),1.030+.002*R.random(),MARM[int(R.random()*8)])
    for x,y in ((4.05,1.98),(4.72,1.98),(5.39,1.98),(4.02,2.72),(4.02,3.32)): c.anel(x,y,1.03,.03,.17,.215,(170,98,66),0,14); c.co(x,y,1.031,.17,.17,.006,(16,12,10))
    c.cx(6.0,2.0,1.02,6.55,2.27,1.20,(214,206,190)); c.cx(6.0,2.10,1.20,6.55,2.27,1.38,(200,176,130)); [copo(c,6.08+.1*i,2.05,1.20) for i in range(5)]; [copo(c,6.08+.1*i,2.16,1.38,(150,96,70)) for i in range(5)]
    c.cx(4.3,2.27,.92,6.0,2.40,1.14,(196,180,150))                                             # o degrau das lamparinas, do lado de quem serve
    if noite: [lamp(c,x,2.33,1.14,.95) for x in ((4.75,5.15,5.55,5.95) if cheio else (4.98,))]; [lamp(c,4.27,y,1.03,.6) for y in ((2.55,3.02,3.5) if cheio else (3.5,))]
    # o fogo e a agua quente
    c.cx(6.6,2.5,.12,7.42,3.7,.90,(176,104,72),PEDRA); c.co(7.0,3.3,.92,.10,.20,.18,(120,84,48)); c.co(7.0,3.3,1.10,.20,.14,.16,(120,84,48)); brasa(c,7.0,2.85,.92,.2,.2,.9)
    # a sala de dentro
    muro(c,'x',4.1,4.24,4.35,7.42,3.0,[],P,CAL,.12,(B,1.15)); muro(c,'y',4.35,4.47,4.24,7.42,3.0,[(5.0,5.85,.12,2.0)],P,CAL,.12,(B,1.15))
    c.cx(.58,4.4,.12,1.0,7.42,.56,(186,170,144),CAL); c.cx(1.0,6.98,.12,3.1,7.42,.56,(186,170,144),CAL); mesa(c,1.35,4.7,2.15,6.3,.86,(120,82,52)); lamp(c,1.75,5.45,.87,.75)
    c.cx(.70,1.92,.12,1.95,2.32,.56,(150,110,74),TAB); bancoM(c,2.42,4.85,2.78,5.25,.56); bancoM(c,2.42,5.6,2.78,6.0,.56)
    # a pintura: quatro cenas de 0,5 m, a altura de quem senta
    c.cx(.58,3.72,1.13,.586,5.80,1.67,(60,34,26))
    for i in range(4):
        y=3.745+i*.515; c.cx(.586,y,1.15,.590,y+.49,1.65,(228,210,172) if i!=3 else (222,204,168)); A=(60,40,30); V=(150,60,44); V2=(70,92,96)
        q=[[(.14,V),(.33,V2)],[(.12,V2),(.25,V),(.38,V)],[(.10,V),(.36,V2)],[(.12,V),(.21,V2),(.42,A)]][i]
        for a,k in q: c.cx(.590,y+a-.035,1.17,.594,y+a+.035,1.42,k); c.el(.592,y+a,1.47,.004,.032,.045,(150,100,70))
        if i==3: c.cx(.590,y+.29,1.15,.5945,y+.32,1.65,A)
    for i in range(tabuas): c.cx(6.55-.36*(i+1)+.012,1.72,.12,6.55-.36*i-.012,1.76,2.5,((120,84,54),(104,72,48),(136,96,62))[i%3],TABY)
    if FIM and gente_:
        g(c,5.2,3.3,(4.6,2.0),'pe',1,nz=.12,mao=(4.9,2.9,1.0),cab=(60,40,28),tun=(206,190,158),longa=1); g(c,1.05,2.14,(1.6,2.5),'banco',2,nz=.10); g(c,1.62,2.14,(1.1,2.5),'banco',4,nz=.10); gente_=0
    if gente_:
        C=(5.2,2.3)
        g(c,4.12,1.22,(4.5,2.6),'pe',0,nz=.12,mao=(4.25,1.72,1.10)); g(c,5.60,1.20,(5.1,2.6),'pe',2,nz=.12,manto=(110,48,38),mao2=(5.45,1.70,1.10)); cheio and g(c,6.26,1.22,(5.6,2.4),'pe',5,nz=.12)
        g(c,4.92,2.98,(4.86,1.5),'pe',1,nz=.12,mao=(4.74,2.30,1.30),mao2=(5.10,2.36,1.18),cab=(60,40,28),tun=(206,190,158),longa=1); c.el(4.74,2.12,1.24,.075,.075,.085,(170,98,66)); c.mb((4.74,2.12,1.30),(4.76,2.26,1.36),.012,(120,70,48))
        for i,(x,y) in enumerate(((.82,5.0),(.82,5.75),(1.75,7.2)) if cheio else ((.82,5.4),)): g(c,x,y,(1.75,5.5),'banco',i+3,nz=.10)
        g(c,2.6,5.05,(1.5,5.4),'banco',6,nz=.10); cheio and g(c,2.6,5.8,(1.5,5.6),'banco',7,nz=.10)
        g(c,1.05,2.14,(1.6,2.5),'banco',2,nz=.10); g(c,1.62,2.14,(1.1,2.5),'banco',4,nz=.10)
        cheio and g(c,3.22,4.6,(4.1,3.4),'pe',3,nz=.12)
    c.n=n; return c
def contorno(c,x,y,z,k=1.0,lado=1):  # o perfil riscado a carvao de quem foi embora: do peito a nuca, sem ninguem dentro
    pts=[(.30,.0),(.33,.30),(.26,.52),(.17,.66),(.14,.76),(.19,.80),(.20,.86),(.17,.88),(.19,.91),(.17,.94),(.24,.99),(.17,1.06),(.18,1.14),(.12,1.25),(.0,1.31),(-.12,1.27),(-.19,1.16),(-.19,1.02),(-.13,.90),(-.12,.78),(-.24,.66),(-.33,.50),(-.38,.22),(-.39,.0)]
    p=[(x+lado*u*k*.92,y,z+h*k) for u,h in pts]; [c.mb(p[i],p[i+1],.013,(44,38,36),.013) for i in range(len(p)-1)]
def oliveira(c,x,y):
    R=random.Random(4); c.mb((x,y,0),(x-.12,y-.05,1.5),.14,(96,82,66),.10,TAB); c.mb((x-.12,y-.05,1.5),(x-.55,y-.2,3.0),.09,(96,82,66),.05,TAB); c.mb((x-.12,y-.05,1.5),(x+.30,y+.1,3.1),.08,(96,82,66),.05,TAB)
    for i in range(260):
        a=R.random()*6.283; t=R.random()**.5; h=R.random(); r=1.25*t*math.sin(math.pi*(.18+.72*h)); c.el(x-.15+r*math.cos(a),y+r*.9*math.sin(a),2.95+1.75*h,.13+.07*R.random(),.13+.07*R.random(),.05+.04*R.random(),(118+int(30*R.random()),134+int(22*R.random()),96))
# ------------------------------------------------ GREGO: a luz sai do poco
def busto(c,x,y,z,alt=1.02,lado=1):   # o risco a carvão: cabeça e ombros, de perfil, aberto embaixo
    pts=[(-.40,.0),(-.38,.22),(-.30,.33),(-.16,.40),(-.15,.52),(-.22,.66),(-.21,.84),(-.10,.97),(.06,1.0),(.17,.93),(.20,.82),(.25,.74),(.20,.72),(.22,.66),(.19,.62),(.20,.56),(.10,.50),(.05,.42),(.10,.36),(.26,.30),(.36,.18),(.40,.0)]
    p=[(x+lado*u*alt*.92,y,z+h*alt) for u,h in pts]; [c.mb(p[i],p[i+1],.013,(40,36,34),.013) for i in range(len(p)-1)]
def perfilG(c,x,y,s,i,mulher=0,vira=0):   # quem está ao lado do poço, de perfil para a parede: s=1 olha para a direita; vira: graus de rosto para a parede
    pe=PELE_[i%5]; tu=((206,190,158),(150,70,46))[mulher]; ca=((52,40,30),(66,44,30))[mulher]; a=math.radians(vira); f=(s*math.cos(a),math.sin(a)); r=(-f[1],f[0])
    q=lambda u,w,z:(x+f[0]*u+r[0]*w,y+f[1]*u+r[1]*w,z)
    c.co(x,y,.02,.225 if mulher else .19,.140,1.0,tu,PANO); c.mb((x,y,.98),(x-.01*s,y,1.27),.128,tu,.145,PANO); c.mb(q(0,-.12,1.355),q(0,.12,1.355),.075,tu,tex=PANO)
    for k in (-1,1): c.mb(q(.03,.07*k,.05),q(.16,.07*k,.035),.042,(92,62,42),.030)
    c.mb(q(0,0,1.38),q(.03,0,1.52),.045,pe); H=1.63
    c.el(*q(.038,0,H-.005),.076,.076,.108,pe); c.el(*q(-.008,0,H+.028),.088,.086,.090,ca)                                   # o rosto e o cabelo
    c.mb(q(.098,0,H+.012),q(.134,0,H-.030),.013,pe,.016); c.el(*q(.112,0,H-.058),.015,.016,.009,pe); c.el(*q(.109,0,H-.080),.016,.017,.010,pe)  # nariz e boca
    if mulher: c.mb(q(.070,0,H-.095),q(.092,0,H-.100),.026,pe,.018); c.el(*q(-.140,0,H+.050),.052,.052,.050,ca); c.mb(q(-.07,0,H+.045),q(-.13,0,H+.05),.030,ca)
    else: c.mb(q(.062,0,H-.092),q(.100,0,H-.150),.044,ca,.018)
    for k in (-1,1): m=q(-.01,.185*k,1.33); e=q(-.02,.215*k,1.07); c.mb(m,e,.050,tu,.042,PANO); c.mb(e,q(.05,.20*k,.84),.040,pe,.030); c.el(*q(.06,.20*k,.80),.035,.035,.045,pe)
def grego(gente_=1,desce=0,risco=1,arvore=1,noite=1,vago=0):
    c=Cena(); P=(238,236,228); F=(204,196,182); T=(168,92,62)
    if risco: busto(c,1.94,5.694,.98,1.02,1)
    if arvore: oliveira(c,7.16,5.34)
    c.cx(-8,-9,-.3,16,.3,0,(150,142,126),TERRA); c.cx(.3,.3,-.3,7.7,7.7,0,F,TERRA)
    muro(c,'x',.3,.6,.3,7.7,2.75,[(.85,1.85,0,2.1)],P,CAL); muro(c,'y',.3,.6,.3,7.7,2.75,[],P,CAL); muro(c,'y',7.4,7.7,.3,7.7,2.75,[],P,CAL); muro(c,'x',7.4,7.7,.3,7.7,2.9,[],P,CAL)
    c.cx(.78,.27,2.1,1.92,.62,2.24,(120,82,54),TAB); c.cx(.80,.28,0,.85,.62,2.1,(120,82,54),TABY); c.cx(1.85,.28,0,1.90,.62,2.1,(120,82,54),TABY)
    # a cozinha: a parede do corredor, a do pátio com a venda e a porta, e a caixa que passa por cima do poço
    muro(c,'y',2.10,2.25,.6,3.0,2.6,[],P,CAL); muro(c,'x',2.80,3.0,2.25,7.4,2.6,[(2.62,4.08,0,.98),(4.60,5.90,.95,1.95),(6.20,7.20,0,2.0)],P,CAL)
    c.cx(.3,.3,2.62,7.7,3.05,2.74,T,LISO); vigas(c,.6,.6,2.1,2.9,2.55,.52,'x',.05); c.cx(4.55,2.80,.90,5.95,3.05,.95,(150,110,72),TAB)
    # a parede branca do quarto, a varanda ao fundo
    muro(c,'x',5.7,5.9,.6,3.15,2.75,[],(242,240,234),CAL); muro(c,'y',3.0,3.15,5.7,7.4,2.75,[(5.95,6.95,0,2.0)],P,CAL); c.cx(.3,5.72,2.75,3.2,7.7,2.86,T,LISO)
    c.cx(3.15,5.62,2.46,7.7,7.7,2.56,T,LISO); [c.cx(x-.07,5.72,0,x+.07,5.86,2.46,(150,108,70),TABY) for x in (3.6,5.6,7.2)]; c.cx(4.10,6.98,0,7.4,7.4,.42,(226,220,206),CAL)
    for a in (4.2,6.1): c.cx(a,6.0,.30,a+.9,6.42,.36,(150,108,70),TAB); [c.cx(a+q,6.04,0,a+q+.05,6.38,.30,(120,84,54),TABY) for q in (.05,.80)]; copo(c,a+.3,6.2,.36); copo(c,a+.6,6.25,.36)
    # o poço, a roldana, a corda, a lamparina a um metro e vinte
    X,Y=3.35,2.90; YL=3.20; c.anel(X,Y,0,.70,.45,.66,(196,186,166),PEDRA,24); c.co(X,Y,-.2,.45,.45,.205,(8,8,10)); zl=1.22 if not desce else desce
    c.cx(X-.05,2.95,2.30,X+.05,YL+.10,2.40,(120,82,52),TABY); c.el(X,YL,2.24,.025,.09,.09,(90,62,42)); c.mb((X,YL,.2),(X,YL,2.2),.010,(150,120,80))
    if noite: c.el(X,YL,zl+.03,.05,.05,.025,(150,92,60)); c.el(X,YL,zl+.085,.014,.014,.036,(0,0,0),0,(12,6,1.7)); c.luz(X,YL,zl+.09,.012,(3.3,1.65,.55))
    jarro(c,2.46,3.28,0,.25,.52,(176,104,66)); c.co(2.46,3.28,.50,.22,.22,.02,(96,24,34))
    c.co(6.30,4.64,0,.30,.30,.62,(150,108,70),TABY); copo(c,6.2,4.6,.62); copo(c,6.4,4.7,.62); [c.co(a,b,0,.17,.19,.42,(150,112,76)) for a,b in ((5.75,4.64),(6.30,4.09),(6.85,4.64))]
    brasa(c,6.95,1.0,.7,.25,.25,1.0 if noite else .4); c.cx(6.5,.6,0,7.4,1.4,.68,(196,170,140),CAL); noite and lamp(c,5.5,2.95,.95,.45)
    if gente_:
        perfilG(c,2.58,4.11,1,1,0,22); perfilG(c,3.08,4.11,-1,4,1,8)
        for i,x in enumerate((4.35,4.82,5.9,6.4)): g(c,x,7.12,(x,5),'banco',i+2,nz=-.03)
        g(c,5.75,4.64,(6.3,4.64),'banco',0,nz=-.03); g(c,6.30,4.09,(6.3,4.64),'banco',2,nz=-.03); g(c,5.25,2.05,(5.25,4),'pe',1,longa=1)
    if vago: g(c,1.97,5.42,(1.97,7),'pe',3)
    return c
# ------------------------------------------------ EGIPCIO: o preto embaixo, o ceu em cima
def egipcio(gente_=1,tarde=0,embaixo=0):
    c=Cena(); P=(196,156,106); T=(206,176,132); H=2.4; Z=2.65
    c.cx(-8,-9,-.3,16,.3,0,(190,160,118),TERRA); c.cx(.3,.3,-.3,7.7,7.7,0,(176,146,106),TERRA)
    muro(c,'x',.3,.64,.3,7.7,Z,[(1.9,2.8,0,1.8)],P,ADOBE); muro(c,'y',.3,.64,.3,7.7,Z,[],P,ADOBE); muro(c,'y',7.36,7.7,.3,7.7,Z,[],P,ADOBE); muro(c,'x',7.36,7.7,.3,7.7,Z+.9,[],(222,190,140),ADOBE)
    # a platibanda furada (a rua ve as luzes por ela)
    for y0,y1 in ((.3,.5),): 
        c.cx(.3,y0,Z,7.7,y1,Z+.28,P,ADOBE); c.cx(.3,y0,Z+.62,7.7,y1,Z+.9,P,ADOBE); [c.cx(.3+.42*i,y0,Z+.28,.3+.42*i+.24,y1,Z+.62,P,ADOBE) for i in range(18)]
    for x0,x1 in ((.3,.5),(7.5,7.7)): c.cx(x0,.3,Z,x1,7.7,Z+.9,P,ADOBE)
    # o teto de baixo: troncos de palmeira e barro, com o buraco da escada
    hx0,hx1,hy=2.75,6.0,6.36
    c.cx(.3,.3,H,7.7,hy,Z,(150,116,78),PALHA); c.cx(.3,hy,H,hx0,7.7,Z,(150,116,78),PALHA); c.cx(hx1,hy,H,7.7,7.7,Z,(150,116,78),PALHA); vigas(c,.64,.64,7.36,hy,H-.04,.66,'y',.085,(120,88,58))
    # a escada macica no fundo, da esquerda para a direita
    n=15
    for i in range(n): x=1.45+.29*i; c.cx(x,6.40,0,x+.29 if i<n-1 else 6.0,7.36,(i+1)*Z/n,(206,170,120),ADOBE)
    # a parede clara e a gente pintada: uma pessoa por degrau, de meio metro, com o jarro no ombro, subindo
    for i in range(15): c.cx(1.45+.29*i,7.345,(i+1)*Z/n-.02,1.45+.29*(i+1),7.360,min(H,(i+1)*Z/n+.98),(238,222,186),CAL)
    c.cx(.64,7.345,0,1.45,7.360,1.10,(238,222,186),CAL)
    for i in range(0,14):
        e=.33; x=1.45+.29*(i+.42); z=(i+1)*Z/n+.05; y=7.340; k=((150,66,38),(104,54,34),(172,92,54))[i%3]; m=lambda a,b,r,a2,b2,r2,cor:c.mb((x+a*e,y,z+b*e),(x+a2*e,y,z+b2*e),r*e,cor,r2*e)
        if z+1.72*e>H+.10: continue
        m(-.14,.05,.075,-.02,.74,.10,k); m(.30,.30,.065,.20,.62,.08,k); m(.20,.62,.085,.02,.78,.10,k); m(-.02,.62,.17,.0,.92,.13,(250,246,232)); m(0,.92,.125,.02,1.30,.155,k); m(.05,1.55,.105,.07,1.57,.10,k); m(.01,1.62,.125,.02,1.60,.12,(34,24,20)); m(.0,1.30,.05,-.26,1.14,.045,k); m(-.26,1.14,.045,-.20,1.50,.04,k); m(-.22,1.50,.13,-.21,1.74,.19,(214,140,78)); m(-.21,1.80,.09,-.21,1.90,.10,(214,140,78)); m(.02,1.28,.05,.28,1.02,.04,k)
    [c.cx(1.45+.29*i,7.336,(i+1)*Z/n-.004,1.45+.29*(i+1),7.345,(i+1)*Z/n+.03,(150,66,42)) for i in range(15)]
    # os potes grandes, o balcao baixo, a luz de quem serve, o forno, a cuba
    for i,y in enumerate((1.5,2.35,3.2,4.05,4.9)): r=.34+.03*(i%3); jarro(c,1.06,y,0,r,.98+.06*(i%2),((150,96,66),(166,108,74),(140,88,62))[i%3])
    c.cx(4.85,1.5,0,5.30,3.3,.62,(186,150,104),ADOBE); lamp(c,5.05,1.9,.62,1.7); jarro(c,5.25,2.8,.62,.13,.34); copo(c,5.2,1.8,.62)
    c.el(6.85,1.3,.30,.48,.5,.62,(150,110,78),CAL); brasa(c,6.45,1.3,.10,.12,.12,.45); c.co(6.85,2.8,0,.36,.42,.62,(150,96,66))
    # a boca de vento: desce na parede da direita, o banco do segredo embaixo
    c.cx(6.75,4.5,1.75,7.36,5.2,H,P,ADOBE); c.cx(6.55,4.3,Z,7.36,4.45,Z+1.35,P,ADOBE); c.cx(6.55,4.45,Z+1.0,7.36,5.3,Z+1.1,P,ADOBE); c.cx(6.55,4.45,Z,6.65,5.3,Z+1.0,P,ADOBE); c.cx(6.9,3.6,0,7.36,5.8,.42,(186,150,104),ADOBE)
    # embaixo: uma mesa baixa e quatro lugares; em cima: esteiras, a coberta de junco em quatro paus
    c.co(3.75,4.1,0,.34,.34,.30,(150,108,70),TABY); copo(c,3.7,4.05,.30); copo(c,3.9,4.2,.30)
    for x,y in ((1.0,1.2),(6.0,1.2),(1.0,4.6),(6.0,4.6)): c.mb((x,y,Z),(x,y,Z+2.0),.05,(150,110,70))
    c.cx(.8,1.0,Z+2.0,6.2,4.8,Z+2.06,(196,160,96),PALHA)
    if not tarde: lamp(c,3.0,2.1,Z+1.5,2.4); [lamp(c,a,4.86,Z+1.62,3.6) for a in (6.05,3.6,1.0)]
    c.co(2.4,2.4,Z,.30,.30,.28,(150,108,70),TABY); c.co(4.6,3.6,Z,.30,.30,.28,(150,108,70),TABY); c.mb((3.6,4.8,Z),(3.6,4.8,Z+2.0),.045,(150,110,70))
    LI=(236,228,208)
    if gente_:
        g(c,5.95,2.5,(4.6,3.0),'pe',2,tun=LI,mao=(5.4,2.4,.8)); (g(c,3.15,4.1,(3.8,4.1),'chao',0,tun=LI),g(c,4.35,4.35,(3.8,4.1),'chao',3,tun=LI)) if embaixo else 0
        g(c,7.05,4.35,(6.3,4.9),'banco',4,tun=LI,nz=-.06); g(c,7.05,5.15,(6.3,4.6),'banco',1,tun=LI,nz=-.06)
        for i,(x,y,p) in enumerate(((1.7,2.2,(2.4,2.4)),(2.9,1.8,(2.4,2.4)),(4.0,3.3,(4.6,3.6)),(5.2,3.2,(4.6,3.6)))): g(c,x,y,p,'chao',i,tun=LI,nz=Z)
        g(c,3.6,1.25,(4.4,1.2),'pe',1,tun=LI,nz=Z,mao=(3.63,1.12,Z+1.86),mao2=(3.57,1.12,Z+1.86)); g(c,4.7,1.25,(3.8,1.2),'pe',3,tun=LI,nz=Z,mao=(4.73,1.12,Z+1.88),mao2=(4.67,1.12,Z+1.88),longa=1); g(c,1.35,1.2,(2.4,2.4),'pe',5,tun=LI,nz=Z,longa=1)
        g(c,2.45,1.28,(3.4,1.25),'pe',0,tun=LI,nz=Z,longa=1,mao=(2.66,1.14,Z+1.18),mao2=(2.62,1.30,Z+1.20)); g(c,5.75,1.22,(4.8,1.2),'pe',4,tun=LI,nz=Z,mao=(5.52,1.12,Z+1.22),mao2=(5.52,1.28,Z+1.20))
    return c
# ------------------------------------------------ ASTECA: a roda gasta no chao, o tambor com brasa por baixo
def bonecos(c,ex,q,a0,a1,z,fora=1,passo=.40):  # a corrente de gente que dança, como bonecos de papel: saia larga, cabeça redonda, braços caídos e mãos dadas embaixo
    n=max(1,int((a1-a0)/passo)); passo=(a1-a0)/n; B=(244,232,206); O=(226,160,84)
    P=lambda a,h:((a,q+.003*fora,z+h) if ex=='x' else (q+.003*fora,a,z+h))
    def cxa(a,h0,h1,l,cor):
        if ex=='x': c.cx(a-l/2,min(q,q+.008*fora),z+h0,a+l/2,max(q,q+.008*fora),z+h1,cor)
        else: c.cx(min(q,q+.008*fora),a-l/2,z+h0,max(q,q+.008*fora),a+l/2,z+h1,cor)
    for i in range(n):
        a=a0+passo*(i+.5); s=1 if fora>0 else -1; t=.022*(i%2)
        cxa(a-.040*s,.0+t,.10+t,.030,B); cxa(a+.055*s,.055+t,.11+t,.030,B); cxa(a+.075*s,.050+t,.075+t,.055,B)
        for k,l in enumerate((.225,.195,.165,.135,.112)): cxa(a,.09+t+.030*k,.121+t+.030*k,l,B)
        cxa(a,.235+t,.335+t,.108,O if i%2 else B); e=P(a+.012*s,.392+t); c.el(*e,.047 if ex=='x' else .008,.008 if ex=='x' else .047,.050,B)
        c.mb(P(a+.0*s,.435+t),P(a-.055*s,.485+t),.012,(120,170,140),.007)
        for d in (-1,1): c.mb(P(a+.050*d,.318+t),P(a+passo/2*d,.165),.015,B,.013)
def danca(c,x,y,cen,i,mL,mR,tun,longa=0,nz=0):   # quem dança na roda: um joelho no ar, o corpo um pouco de lado, as mãos dadas embaixo
    yaw=math.atan2(cen[0]-x,cen[1]-y)+.55; f=(math.sin(yaw),math.cos(yaw)); r=(f[1],-f[0]); pe=PELE_[i%5]; ca=((36,28,24),(48,36,28),(30,24,22))[i%3]; k=1 if i%2 else -1
    P=lambda a,b,z:(x+r[0]*a+f[0]*b,y+r[1]*a+f[1]*b,nz+z)
    c.mb(P(-.08*k,0,.86),P(-.09*k,.02,.46),.078,pe,.056); c.mb(P(-.09*k,.02,.46),P(-.09*k,-.03,.07),.054,pe,.036); c.mb(P(-.09*k,-.04,.035),P(-.10*k,.12,.03),.038,(120,84,54),.028)
    c.mb(P(.08*k,.02,.86),P(.11*k,.36,.72),.080,pe,.058); c.mb(P(.11*k,.36,.72),P(.10*k,.22,.34),.054,pe,.036); c.mb(P(.10*k,.20,.31),P(.10*k,.34,.24),.036,(120,84,54),.026)
    X,Y,_=P(0,0,0); lo=.26 if longa else .56; c.co(X,Y,nz+lo,.235 if longa else .20,.150,.98-lo,tun,PANO)
    c.mb(P(0,0,.98),P(.02*k,.02,1.27),.135,tun if longa else tun,.150,PANO); c.mb(P(-.13,.01,1.36),P(.13,.01,1.36),.074,tun,tex=PANO); c.mb(P(0,.01,1.40),P(0,.03,1.50),.048,pe); c.el(*P(0,.045,1.60),.082,.086,.110,pe); c.el(*P(0,.005,1.635),.094,.094,.102,ca)
    if longa: c.el(*P(0,-.09,1.60),.060,.060,.075,ca)
    else: c.mb(P(0,-.02,1.72),P(.03,-.05,1.80),.018,(196,60,40),.008)
    for s_,m in ((-1,mL),(1,mR)):
        o=np.array(P(.195*s_,.01,1.345)); m=np.array(m,float); dd=m-o; l=np.linalg.norm(dd)
        if l>.57: m=o+dd*.57/l; l=.57
        e=(o+m)/2+np.array([0,0,-1.])*math.sqrt(max(0,.285**2-(l/2)**2))*.35; c.mb(o,e,.050,pe,.044); c.mb(e,m,.042,pe,.030); c.el(*m,.040,.040,.042,pe)
def huehuetl(c,x,y,z,aceso=1):
    R=.25; K=(104,60,38); K2=(150,92,54)
    for i in range(3):
        a=i*2.094+.52; c.mb((x+R*.86*math.cos(a),y+R*.86*math.sin(a),z),(x+R*.86*math.cos(a),y+R*.86*math.sin(a),z+.34),.075,K,.105)
    c.anel(x,y,z+.30,.62,R-.05,R,K,0,22); c.co(x,y,z+.92,R-.01,R-.01,.03,(222,200,164)); c.anel(x,y,z+.84,.05,R,R+.02,(176,60,40),0,22); c.anel(x,y,z+.33,.04,R,R+.02,(176,60,40),0,22)
    for i in range(14):
        a=i*6.283/14; c.cy(x+(R+.008)*math.cos(a),y+(R+.008)*math.sin(a),z+.42+.12*(i%2),.075,.02,.20,a+1.5708,K2 if i%3 else (196,150,70))
    if aceso: brasa(c,x,y,z,.12,.12,1.5); c.luz(x,y,z+.08,.05,(3.4,1.15,.22))
def asteca(gente_=1,bate=1):
    c=Cena(); P=(226,214,196); V=(130,48,38); F=(134,74,60)
    c.cx(-8,-9,-.3,16,.3,0,(150,140,122),TERRA); c.cx(.3,.3,-.3,7.7,7.7,0,F,CAL)
    # a roda gasta: branca no chao vermelho
    cx_,cy_,R=4.75,3.20,1.80
    for i in range(72):
        a=i*6.283/72; w=.20+.05*math.sin(i*1.7); c.cy(cx_+R*math.cos(a),cy_+R*math.sin(a),0,.17,w*1.5,.004+.0005*(i%3),a+1.5708-1.5708,(226,200,176),CAL)
    M=1.30
    muro(c,'x',.3,.6,.3,7.7,M,[(4.2,5.3,0,M)],P,CAL); muro(c,'y',.3,.6,.3,7.7,2.3,[],P,CAL); muro(c,'y',7.4,7.7,.3,5.7,M,[],P,CAL); muro(c,'y',7.4,7.7,5.7,7.7,2.6,[],P,CAL); muro(c,'x',7.4,7.7,.3,7.7,2.9,[],P,CAL)
    for x in (4.02,5.30): c.cx(x,.26,0,x+.18,.64,2.12,(170,60,42),CAL); c.cx(x-.02,.24,.0,x+.20,.66,.34,(232,222,198),CAL)
    c.cx(3.90,.28,2.12,5.62,.62,2.30,(150,108,70),TAB)
    # a barra vermelha com a corrente de dancarinos
    for ex,q,a0,a1,f in (('y',7.4,.6,5.7,-1),('x',.3,.6,4.0,-1),('x',.3,5.5,7.4,-1),('x',7.4,.6,7.4,-1),('x',.6,5.35,7.4,1),('x',.6,2.4,4.15,1),('y',.6,.6,7.4,1)):
        z0=.30 if (ex=='x' and q==7.4) else -.12
        if ex=='x': c.cx(a0,min(q,q+.004*f),z0+.75,a1,max(q,q+.004*f),z0+1.32,V,CAL)
        else: c.cx(min(q,q+.004*f),a0,z0+.75,max(q,q+.004*f),a1,z0+1.32,V,CAL)
        bonecos(c,ex,q+.004*f,a0,a1,z0+.82,f)
    # a varanda dos velhos, a esquerda; o estrado ao fundo com a coberta
    c.cx(.3,.9,2.25,2.45,5.9,2.38,(150,116,78),PALHA); [c.cx(2.2,y-.08,0,2.36,y+.08,2.25,(170,60,42),CAL) for y in (1.2,3.3,5.3)]
    c.cx(.6,5.7,0,7.4,7.4,.30,(214,200,178),CAL); c.cx(.3,5.9,2.6,7.7,7.7,2.75,(150,116,78),PALHA); [c.cx(x-.09,5.95,.3,x+.09,6.13,2.6,(170,60,42),CAL) for x in (2.6,6.9)]
    c.cx(6.95,1.0,0,7.4,5.2,.40,(214,200,178),CAL); [c.mb((2.75+.21*i,.68,.02),(2.78+.21*i,.63,1.22),.018,((150,108,70),(120,84,54))[i%2]) for i in range(6)]
    huehuetl(c,4.75,6.05,.30,bate); c.mb((3.75,6.1,.52),(4.30,6.0,.52),.11,(120,74,46)); [c.mb((x,6.05,.30),(x+.02,6.05,.42),.03,(90,60,38)) for x in (3.85,4.2)]
    tocha(c,2.42,3.3,1.95,.55); tocha(c,7.32,3.3,1.95,.55); c.co(1.5,6.4,.30,.14,.22,.20,(170,104,66)); brasa(c,1.5,6.4,.52,.13,.13,.5)
    LI=(232,222,198)
    if gente_:
        g(c,4.75,6.55,(4.75,3),'pe',2,nz=.30,tun=(170,60,42),mao=(4.62,6.12,1.28),mao2=(4.90,6.12,1.30)); g(c,3.75,6.55,(4.0,3),'chao',3,nz=.30,tun=LI)
        RD=1.55; an=lambda i:-1.5708+i*6.2832/9; pt=[(cx_+RD*math.cos(an(i)),cy_+RD*math.sin(an(i))) for i in range(10)]   # o lugar 0, de frente para o portão, está vago
        for i in range(1,9):
            x,y=pt[i]; a,b=pt[i-1],pt[(i+1)%9]; q=lambda p,vz:((x+p[0])/2,(y+p[1])/2,.98) if not vz else (x+.30*(p[0]-x),y+.30*(p[1]-y),.93)
            danca(c,x,y,(cx_,cy_),i,q(a,i==1),q(b,i==8),((176,58,40),LI,(226,176,92),(96,128,120),LI,(176,58,40),(226,176,92),LI)[i-1],i%2)
        [(c.cx(1.15,y,.24,1.70,y+.5,.30,(150,108,70),TAB),c.cx(1.36,y+.2,0,1.49,y+.3,.24,(120,84,54)),copo(c,1.35,y+.2,.30),copo(c,1.55,y+.33,.30)) for y in (4.25,2.05)]; [g(c,x,y,(1.42,y0),'chao',i+1,tun=LI,cab=(190,186,178)) for i,(x,y,y0) in enumerate(((1.42,5.10,4.5),(.84,4.5,4.5),(2.05,4.5,4.5),(1.42,2.92,2.3),(.84,2.3,2.3)))]
        g(c,4.35,7.12,(4.9,7.0),'chao',0,nz=.30,tun=(150,120,90)); g(c,5.05,7.12,(4.5,7.0),'chao',4,nz=.30,tun=(110,84,70)); g(c,7.12,2.2,(5,2.6),'banco',1,tun=LI,nz=-.08); g(c,7.12,3.6,(5,3.2),'banco',3,tun=LI,nz=-.08)
    return c
# ------------------------------------------------ NORDICO: o navio emborcado ao longo da rua
XC,XP,YC=7.42,.78,2.70
def cs_(x): return max(0.,min(1.,(XC-x)/(XC-XP)))
def meia(x): s=cs_(x); return 1.95*max(0,1-s**2.7)**.8+.03
def borda(x): s=cs_(x); return 1.97-1.93*s**4.6
def quilha(x): s=cs_(x); return 3.92-3.80*s**8
def casco(x,a,lado): # a: 0 na borda, 1 na quilha
    t=a*math.pi/2; return (x,YC+lado*meia(x)*math.cos(t)**.72,borda(x)+(quilha(x)-borda(x))*math.sin(t)**.92)
FUROS=[1.95,2.65,3.35,4.05,4.75,5.45,6.15]
def lira(c,x,y):   # quem toca, no canto da popa, e a lira de pau no colo
    c.co(x,y,0,.17,.19,.42,(120,86,56)); hx=g(c,x,y,(5.2,2.6),'banco',3,nz=-.04,tun=(120,84,72),calca=(92,82,70),mao=(x-.26,y+.20,.98),mao2=(x-.30,y+.06,.86)); k=(176,124,74); a=(x-.32,y+.20)
    c.cy(a[0],a[1],.66,.20,.055,.30,-.95,k,TABY); c.el(a[0],a[1],.68,.11,.09,.05,k)
    for s_ in (-1,1): c.mb((a[0]+.055*s_,a[1]+.075*s_,.92),(a[0]+.060*s_,a[1]+.085*s_,1.22),.018,k,.016)
    c.mb((a[0]-.075,a[1]-.10,1.22),(a[0]+.075,a[1]+.10,1.22),.020,k); [c.mb((a[0]+.012*q,a[1]+.017*q,.74),(a[0]+.012*q,a[1]+.017*q,1.22),.0035,(232,220,190)) for q in (-3,-1,1,3)]
def bolsa_norte(c,b):   # as outras duas bolsas, por fora: 0 a do porto, 2 a da rua rica
    R=random.Random(12); D=4.3; yf=lambda x: YC-(meia(x)+.325)
    if b==0:
        CO=(196,176,128); n=24; x0,x1=5.18,7.42; tz=lambda x: 1.80-.16*abs(math.sin((x-x0)/(x1-x0)*math.pi*3)); bz=lambda x: .62+.16*math.sin(x*3.1)
        for i in range(n+1):
            for sg in (-1,1):
                ant=None
                for k in range(8):
                    t=k/7; x=x0+(x1-x0)*i/n+sg*.62*t
                    if x<x0-.02 or x>x1+.02: break
                    p=(x,yf(x)-.02-.05*math.sin(t*3.1)-.02*math.sin(x*9),tz(x)*(1-t)+bz(x)*t); (c.mb(ant,p,.0085,CO) if ant else 0); ant=p
        xs=[x0+(x1-x0)*i/22 for i in range(23)]; [c.mb((xs[i],yf(xs[i])-.03,tz(xs[i])),(xs[i+1],yf(xs[i+1])-.03,tz(xs[i+1])),.018,(150,120,80)) for i in range(22)]
        for i in range(9): x=x0+.12+(x1-x0-.24)*i/8; c.el(x,yf(x)-.09,tz(x)-.03,.085,.06,.06,(206,132,72),TAB)
        for i in range(12): x=x0+.1+(x1-x0-.2)*i/11; c.el(x,yf(x)-.07,bz(x)-.02,.035,.035,.045,(120,116,108))
        for x,dx in ((2.05,.55),(2.35,.62)): c.mb((x,-.05,.02),(x+dx,.66,2.55),.034,(176,136,86),.028,TAB); c.el(x-.06,-.12,.30,.10,.03,.36,(186,146,96),TAB)
        c.mb((3.52,.24,1.74),(1.35,-.25,1.86),.010,(150,130,96)); c.mb((1.35,-.25,0),(1.35,-.25,1.95),.035,(120,92,62),tex=TABY)
        for i in range(10): t=(i+.6)/10.4; x,y,z=3.52-2.17*t,.24-.49*t,1.74+.12*t-.10*math.sin(t*3.14); c.el(x,y,z-.15,.022,.045,.13,(186,190,190)); c.el(x,y,z-.28,.012,.05,.035,(150,154,156))
        c.anel(5.45,-.02,0,.10,.12,.25,(176,146,98),PALHA); c.anel(5.45,-.02,.10,.08,.10,.22,(166,136,90),PALHA)
        c.co(3.15,.05,0,.19,.25,.28,(176,140,88),PALHA); [c.el(3.15+.16*math.cos(q*1.1)*.8,.05+.13*math.sin(q*1.1),.30+.02*(q%2),.11,.035,.03,(180,186,188)) for q in range(6)]
        c.mb((5.02,.24,1.78),(5.10,.02,1.74),.014,(110,84,58)); c.mb((5.10,.02,1.74),(5.10,.02,1.46),.005,(110,84,58)); lamp(c,5.10,.02,1.40,1.5,(150,92,60)); lamp(c,1.35,-.30,1.98,1.3,(150,92,60))
        c.co(6.1,-.05,0,.24,.27,.36,(108,78,52),TABY); c.co(6.1,-.05,.36,.27,.24,.36,(108,78,52),TABY); c.anel(6.1,-.05,.10,.03,.245,.275,(90,64,44)); c.anel(6.1,-.05,.60,.03,.245,.275,(90,64,44))
    if b==2:
        CL,ES_,FE=(196,150,96),(92,58,36),(96,92,88)
        ant=None                           # a roda de proa, enrolada em caracol, sem bicho nenhum
        for i in range(56):
            t=i/55; r=.62*(1-t)**.75+.05; g=math.radians(200-640*t); p=(.62+r*math.cos(g),YC-.28,.72+r*math.sin(g)); (c.mb(ant,p,.105-.055*t,CL,.105-.055*(t+.018),TAB) if ant else 0); ant=p
        for sd in (-1,1):
            x=D+sd*.80; c.cx(x-.13,.20,0,x+.13,.32,2.02,CL,TABY)
            for f_ in (0,math.pi):
                ant=None
                for k in range(34): z=.10+1.78*k/33; p=(x+.075*math.sin(z*8.8+f_),.185-.012*math.cos(z*8.8+f_),z); (c.mb(ant,p,.024,ES_ if f_ else (226,182,120)) if ant else 0); ant=p
        c.cx(D-1.02,.18,1.98,D+1.02,.34,2.30,CL,TAB); [c.mb((D-.86+.215*k+.13*math.cos(q*.5236),.165,2.14+.115*math.sin(q*.5236)),(D-.86+.215*k+.13*math.cos((q+1)*.5236),.165,2.14+.115*math.sin((q+1)*.5236)),.017,ES_ if k%2 else (226,182,120)) for k in range(9) for q in range(12)]
        for lado in (-1,):
            for a in (4.35/17,6.35/17,8.35/17): [c.el(*[v+d for v,d in zip(casco(1.6+.26*i,a,lado),(0,-.10,.02))],.024,.024,.024,(176,172,164)) for i in range(22)]
        for i in range(34):
            x=.95+.2*i
            f_=.80+.34*R.random()
            if abs(x-D)>.95: c.el(x,yf(x)-.05,.10,.13+.03*R.random(),.12,.12+.03*R.random(),tuple(int(v*f_) for v in (150,146,138)),PEDRA)
        for x in (2.75,5.85):
            c.mb((x,-.30,0),(x,-.30,1.45),.026,FE); [c.mb((x+.17*math.cos(q*1.047),-.30+.17*math.sin(q*1.047),1.74),(x+.07*math.cos(q*1.047),-.30+.07*math.sin(q*1.047),1.42),.012,FE) for q in range(6)]; c.anel(x,-.30,1.70,.03,.155,.180,FE); c.toras(x,-.30,1.50,.11,3); c.fogo(x,-.30,1.62,.13,.36,3.0,6,int(x*7))
        bancoM(c,6.15,-.05,7.45,.28,.44,(150,108,70)); c.cx(6.3,-.06,.44,7.2,.27,.48,(186,170,146),PALHA); c.cx(6.3,-.09,.24,7.2,-.055,.47,(186,170,146),PALHA)
        c.cx(D-.95,-.55,0,D+.95,.22,.05,(156,150,140),LAJE)
def nordico(gente_=2,tom_=1.0,fechados=(3,),aberto=None,luz_=1,bolsa=1):
    c=Cena(); K,K2,TU=[tuple(v*tom_ for v in q) for q in ((124,92,62),(150,112,74),(94,96,70))]; D=4.3
    c.cx(-8,-9,-.3,16,8,0,(86,84,62),TERRA); c.cx(.44,.44,0,7.56,7.56,.004,(84,70,56),TERRA)
    na=17; xs=[XP+.02+(XC-XP-.02)*(i/16)**.8 for i in range(17)]
    for lado in (-1,1):
        for j in range(na):
            a=(j+.35)/na; cor=(K,K2,(108,78,52))[(j*7+(lado>0))%3]; seg=[(xs[i],xs[i+1]) for i in range(16)]
            if j==2:
                seg=[]; p=xs[0]
                for k,f in enumerate(FUROS):
                    if k in fechados: continue
                    if f-.17>p: seg.append((p,f-.17)); p=f+.17
                seg.append((p,XC)); s2=[]
                for p,q in seg: n=max(1,int((q-p)/.5)); s2+=[(p+(q-p)*i/n,p+(q-p)*(i+1)/n) for i in range(n)]
                seg=s2
            esp=lambda x: .53*max(math.dist(casco(x,a,lado),casco(x,min(1,a+1/na),lado)),math.dist(casco(x,a,lado),casco(x,max(0,a-1/na),lado)) if j else 0)
            for p,q in seg: c.mb(casco(p,a,lado),casco(q,a,lado),max(.045,esp(p)),cor,max(.045,esp(q)),TAB)
        if lado>0: xq=[XP+.05+(XC-XP-.05)*i/16 for i in range(17)]; [c.mb((xq[i],YC,quilha(xq[i])+.02),(xq[i+1],YC,quilha(xq[i+1])+.02),.13,K,.13,TAB) for i in range(16)]
        for x in (1.3,2.2,3.1,4.0,4.9,5.8,6.7):
            pt=[casco(x,i/9*.98,lado) for i in range(10)]; f=lambda p:(p[0],YC+(p[1]-YC)*.94,p[2]-.06); [c.mb(f(pt[i]),f(pt[i+1]),.062,(134,98,64),.060,TAB) for i in range(9)]
        xb=[XP+(XC-XP)*i/20 for i in range(21)]; [c.mb((xb[i],YC+lado*(meia(xb[i])+.03),borda(xb[i])),(xb[i+1],YC+lado*(meia(xb[i+1])+.03),borda(xb[i+1])),.115,(150,110,70),.115,TAB) for i in range(20)]
        for x in ((2.4,3.6,4.8,6.0,7.2) if lado>0 else (2.6,3.70,4.90,6.3)): c.mb((x,YC+lado*(meia(x)+.03),0),(x,YC+lado*(meia(x)+.03),borda(x)),.075,(120,88,58),tex=TABY)
    lb=lambda x,z:(x,YC-(meia(x)+.20),z)   # o lombo de turfa segue a curva do casco, na rua, e acaba onde a proa toca o chao
    Rt=random.Random(8)                     # leivas de turfa, assentadas como tijolo: a terra escura na junta, o capim na face e na beira
    for p,q in ((XP,D-.74),(D+.74,7.6)):
        for i in range(12):
            z=.165*i; x=p-(.23 if i%2 else 0)
            while x<q:
                a,b=max(p,x),min(q,x+.46); x+=.46
                if b-a<.06: continue
                m=(a+b)/2; h=min(.165,borda(m)-.03-z)
                if h<.03: continue
                yw=math.atan2(-(meia(min(q,m+.1))-meia(max(p,m-.1))),min(q,m+.1)-max(p,m-.1)); f=.86+.26*Rt.random(); o=.018*Rt.random(); X0,Y0,_=lb(m,0); L_=(b-a)/math.cos(yw)
                c.cy(X0,Y0+.02,z,L_+.02,.19,h,yw,(58,48,38),TERRA); c.cy(X0,Y0-o,z+.022,L_-.016,.21,max(.02,h-.030),yw,tuple(v*f for v in ((66,67,42),(62,60,39),(70,66,44))[Rt.randrange(3)]),PALHA)
        n=int((q-p)/.035)
        for k in range(n):
            x=p+(q-p)*(k+Rt.random())/n; X0,Y0,_=lb(x,0); z=borda(x)-.05; c.mb((X0,Y0-.07,z),(X0+.05*(Rt.random()-.5),Y0-.14-.05*Rt.random(),z-.10-.10*Rt.random()),.011,(88,92,50),.003)
    for k in range(14):                    # atras da proa, a turfa macica
        xa=.3+.165*k; ya=3.75 if xa<XP+.1 else YC+meia(xa+.08)+.12; c.cx(xa,ya,0,xa+.166,4.80,2.12-.35*max(0,(1.0-xa)),TU,PALHA)
    for i in range(16): t=i/15; c.mb((.5,4.72+2.9*t,2.30-.70*t),(7.6,4.72+2.9*t,2.30-.70*t),.12,TU,tex=PALHA)
    for k in range(15): ya=4.62+.205*k; c.cx(.3,ya,1.5,.5,ya+.206,max(1.62,2.44-.70*(ya-4.72)/2.9),TU,PALHA)   # a empena da turfa
    c.cx(D-.6-.09,.28,0,D-.6,.70,1.87,K2,TABY); c.cx(D+.6,.28,0,D+.6+.09,.70,1.87,K2,TABY); c.cx(D-.74,.26,1.86,D+.74,.72,1.98,(150,110,70),TAB)
    for i in range(24):
        y=.70+4.0*(i+.5)/24; h=1.97+(3.95-1.97)*math.sin(math.acos(min(1,abs(y-YC)/1.98)**(1/.72)))**.92; c.cx(7.42,y-.0835,0,7.52,y+.0835,h,(K2,K,(132,96,62))[i%3],TABY)
    muro(c,'x',7.56,7.7,.3,7.7,1.62,[],TU,PALHA); muro(c,'y',.3,.44,3.8,7.7,1.62,[],TU,PALHA); muro(c,'y',7.42,7.7,4.7,7.7,2.2,[],(120,88,58),TABY)
    # o fogo comprido de frente para a porta: chama do meio para a popa, brasa para o lado da proa
    c.cx(2.8,2.72,0,5.9,3.24,.05,(60,54,50),PEDRA)
    for i in range(11): x=2.88+.295*i; [c.el(x,y,.07,.15,.09,.09,(120,114,106),0) for y in (2.70,3.26)]
    brasa(c,3.55,2.98,.05,.44,.17,.45)
    if luz_: c.toras(4.9,2.98,.04,.28,5); c.fogo(4.62,2.98,.08,.17,.34,2.6,8,2); c.fogo(5.25,2.98,.08,.14,.27,1.6,7,5)
    bancoM(c,2.7,3.86,6.3,4.20,.44,(120,88,58)); bancoM(c,4.95,1.84,6.05,2.16,.44,(120,88,58)); c.cx(.6,5.4,0,4.4,7.5,.34,(110,80,54),TAB)
    c.cx(5.2,5.20,.78,7.30,5.60,.86,(150,112,74),TAB); [c.co(x,5.40,0,.24,.26,.78,(130,94,60),TABY) for x in (5.5,7.0)]; [c.co(x,6.9,.1,.30,.30,.75,(120,86,56),TABY) for x in (5.4,6.1,6.8)]
    c.cx(1.42,2.20,0,1.74,3.20,.40,K2,TAB); lamp(c,6.2,5.30,.86,.7,(120,118,110))
    if gente_:
        L1=[(3.0,5),(3.6,3),(4.8,0),(5.4,6),(6.0,2)] if gente_>1 else [(3.6,3),(4.8,6),(5.4,2)]
        for x,i in L1:
            tr={3.0:(3.9,3.5),3.6:(3.05,3.55),4.8:(5.05,2.5),5.4:(4.6,3.4),6.0:(5.1,3.5)}.get(x,(4.4,2.7)); hk=dict(mao=(4.86,3.58,1.12),mao2=(5.02,3.54,1.14)) if x==4.8 and gente_>1 else {}
            g(c,x+(.05 if x==3.0 else 0),4.02+(.04 if i%2 else -.03),tr,'banco',i,nz=-.04+.02*(i%3),manto=(96,84,72) if i%2 else None,calca=(92,82,70),**hk)
        if gente_>1:
            ch=[(4.90+.40*math.sin(.5*k/3)-.02*k,3.62-.075*k,1.16+.020*k-.0052*k*k) for k in range(7)]; [c.mb(ch[k],ch[k+1],.046-.005*k,(206,186,146),.041-.005*k) for k in range(6)]
        for x,i in ([(5.22,7),(5.78,1)] if gente_>1 else [(5.5,4)]): g(c,x,2.0,(x+.1,3.2),'banco',i,nz=-.04,manto=(84,72,60),calca=(92,82,70))
        g(c,5.75,6.02,(5.2,3.5),'pe',5,longa=1,tun=(120,92,84),mao=(5.6,5.45,1.0))
        lira(c,7.06,1.16); g(c,1.58,2.42,(1.9,3.1),'banco',2,nz=-.08,calca=(92,82,70)); g(c,1.58,2.98,(1.9,2.3),'banco',0,nz=-.08,calca=(92,82,70))
    if bolsa!=1: bolsa_norte(c,bolsa)
    return c
# ------------------------------------------------ PRIMEIRAS CIDADES: a casa e um jarro
def classico(gente_=1,vira=0,fim=0):
    c=Cena(); P=(206,164,120); X,Y,Rr,F=4.0,4.35,3.12,-.5; A=(120,44,34)
    c.cx(-8,-9,-.3,16,.95,0,(176,150,112),TERRA); c.cx(-8,.95,-.3,.6,9,0,(176,150,112),TERRA); c.cx(7.6,.95,-.3,16,9,0,(176,150,112),TERRA); c.cx(.6,.95,-.8,7.6,7.8,F,(170,134,96),TERRA)
    for i in range(28):   # o chao da rua, fechado em volta da casa redonda
        xa=.6+.25*i; dx=min(abs(xa-X),abs(xa+.25-X)); q=math.sqrt(max(0,3.05**2-dx*dx)) if not(xa<X<xa+.25) else 3.05
        c.cx(xa,.95,-.3,xa+.25,max(.95,Y-q),0,(176,150,112),TERRA) if not (abs(xa+.125-X)<.95) else 0; c.cx(xa,Y+q,-.3,xa+.25,9,0,(176,150,112),TERRA)
    z0=F+1.15; n=30; boca=.36
    zo,zg=1.35,4.05
    def rr(z): return (2.98+.14*math.sin(math.pi*max(0,min(1,(z-F)/(zo-F))))) if z<zo else (.50+2.48*max(0,1-((z-zo)/(zg-zo))**1.55) if z<zg else .50+.22*max(0,(z-zg-.42)/.25)*(z<zg+.9))
    zz=F+.06; anel=[]
    while zz<zg+.70:
        r=rr(zz); anel.append((zz,r)); r2=rr(zz+.15); zz+=.15 if abs(r2-r)<.12 else max(.045,.15*.15/math.hypot(.15,r2-r))
    R=random.Random(4)
    for k,(z,r) in enumerate(anel):
        m=max(12,int(44*r/Rr)); f=.92+.13*R.random(); cor=tuple(v*f for v in P); cor=(120,52,40) if 1.62<z<1.80 or 2.05<z<2.16 else cor
        for i in range(m):
            a,b=i*6.283/m,(i+1)*6.283/m; mx=X+r*math.cos((a+b)/2); my=Y+r*math.sin((a+b)/2)
            if my<Y and abs(mx-X)<.84 and z<1.84: continue
            c.mb((X+r*math.cos(a),Y+r*math.sin(a),z),(X+r*math.cos(b),Y+r*math.sin(b),z),.105,cor,.104,ADOBE)
    zt=zg-.05
    # a tampa de junco, de pe num pau: aberta; o forno na esquina da rua
    c.mb((X+.55,Y,zg+.45),(X+.95,Y,zg+1.25),.03,(120,84,54)); c.el(X+.80,Y,zg+1.02,.10,.55,.42,(196,160,96),PALHA)
    c.el(1.05,1.30,.30,.62,.62,.72,(196,150,108),ADOBE); c.cx(.88,.62,.14,1.22,.80,.44,(18,12,10)); brasa(c,1.05,.80,.14,.12,.08,.9)
    # a garganta: o corredor baixo, dois degraus para baixo
    for s in (-1,1): c.cx(min(X+s*.50,X+s*.92),.98,F,max(X+s*.50,X+s*.92),1.80,1.84,P,ADOBE)
    c.cx(X-.92,.98,1.72,X+.92,1.80,2.16,P,ADOBE); c.cx(X-.60,.955,1.70,X+.60,.985,1.80,(120,52,40),CAL); [c.cx(min(X+s*.50,X+s*.60),.955,-.0,max(X+s*.50,X+s*.60),.985,1.72,(120,52,40),CAL) for s in (-1,1)]; c.cx(X-.5,.95,F,X+.5,1.35,-.17,(170,134,96),TERRA); c.cx(X-.5,1.35,F,X+.5,1.72,-.33,(170,134,96),TERRA)
    # o polvo pintado: o corpo em volta da boca, oito bracos ate os oito lugares do banco
    for k in range(8):
        a0=k*6.283/8+.39; ant=None; zt=zg-.05
        for i in range(26):
            t=i/25; z=zt-.10-(zt-.10-(F+.95))*t; r=rr(z)-.014; a=a0+.13*math.sin(t*9+k)*(.3+t); p=(X+r*math.cos(a),Y+r*math.sin(a),z)
            if ant and not (p[1]<Y and abs(p[0]-X)<.75 and z<1.8): c.mb(ant,p,math.hypot(.106,.095*(1-.80*t)+.008),A,math.hypot(.106,.095*(1-.80*(t+.04))+.008))
            ant=p
    # o banco de barro em volta, menos na porta
    for i in range(40):
        a=i*6.283/40; mx,my=X+2.82*math.cos(a),Y+2.82*math.sin(a)
        if my<Y and abs(mx-X)<.8: continue
        c.cy(mx,my,F,.46,.46,.40,a,(190,150,108),ADOBE)
    # o jarro, os seis canudos, os seis banquinhos, a lamparina pendurada da boca
    c.anel(X,Y,F,.10,.22,.40,(150,110,78),PEDRA,12); c.el(X,Y,F+.42,.43,.43,.38,(214,156,108)); c.co(X,Y,F+.70,.30,.26,.10,(214,156,108)); c.anel(X,Y,F+.80,.05,.24,.31,(204,144,98),0,18); c.co(X,Y,F+.79,.24,.24,.01,(120,84,44))
    pj=lambda fi,te,o=.0: (X+(.43+o)*math.cos(te)*math.cos(fi),Y+(.43+o)*math.cos(te)*math.sin(fi),F+.42+(.38+o)*math.sin(te)); TP=(74,30,24)   # o polvo pintado na barriga do jarro
    for lado_ in (0,1):                      # um de frente para a porta, outro do lado de dentro
        f0=-1.571+lado_*3.1416; c.el(*pj(f0,.62,-.02),.078,.050,.085,TP); c.el(*pj(f0,.40,-.03),.055,.05,.05,TP); [c.el(*pj(f0+q,.40,.022),.017,.012,.017,(236,214,176)) for q in (-.07,.07)]
        for k in range(8):
            q=(k-3.5)/3.5; sg=1 if q>0 else -1; ant=None; m=abs(q)
            for i in range(17):
                t=i/16; fi=f0+sg*(.05+.10*m)+sg*t*(.10+1.02*m)+.10*math.sin(t*8+k)*t; te=.34-(1.05-.62*m)*t+.12*math.sin(t*7+k*1.3)*t+(.55*m*max(0,t-.72)/.28 if m>.3 else 0)
                p=pj(fi,te,.004); (c.mb(ant,p,.021*(1-.62*t)+.004,TP,.021*(1-.62*min(1,t+.06))+.004) if ant else 0); ant=p
    zl=F+1.98; c.mb((X,Y,zl+.1),(X,Y,zt+.4),.010,(150,120,80)); c.el(X,Y,zl+.02,.075,.075,.030,(150,92,60)); c.el(X,Y,zl+.075,.020,.020,.045,(0,0,0),0,(12,6,1.7)); c.luz(X,Y,zl-.02,.02,(3.6,1.8,.60) if not fim else (1.5,.72,.22))
    if fim:
        LI=[(214,196,160),(176,96,64),(150,120,90)]
        for a,i,b in ((1.15,0,1),(1.95,1,-1)): x,y=X+1.02*math.cos(a),Y+1.02*math.sin(a); c.co(x,y,F,.17,.19,.34,(150,112,76)); g(c,x,y,(X+.25*math.cos(1.55),Y+.25*math.sin(1.55)),'banco',i,nz=F-.12,tun=LI[i],mao=(X+.42*math.cos(a),Y+.42*math.sin(a),F+.80))
        a=4.35; x,y=X+.86*math.cos(a),Y+.86*math.sin(a); c.co(x,y,F,.17,.19,.34,(150,112,76)); c.mb((x,y,F+.40),(X+.52*math.cos(a),Y+.52*math.sin(a),F+.80),.17,LI[2],.13,PANO); c.el(X+.30*math.cos(a),Y+.30*math.sin(a),F+.93,.11,.11,.10,(48,36,28)); c.mb((X+.10*math.cos(a+.5),Y+.10*math.sin(a+.5),F+.76),(X+.40*math.cos(a+.35),Y+.40*math.sin(a+.35),F+.92),.011,(214,190,120))
        for k in (0,3,5): a=k*1.047+.52; x,y=X+1.13*math.cos(a),Y+1.13*math.sin(a); c.co(x,y,F,.17,.19,.34,(150,112,76)); c.mb((X+.08*math.cos(a),Y+.08*math.sin(a),F+.72),(X+.46*math.cos(a+.2),Y+.46*math.sin(a+.2),F+1.02),.011,(214,190,120))
    if gente_ and not fim:
        LI=[(214,196,160),(176,96,64),(150,120,90),(206,180,130),(120,84,70),(196,150,110)]
        for k in range(6):
            a=k*1.047+.52; x,y=X+1.13*math.cos(a),Y+1.13*math.sin(a); c.co(x,y,F,.17,.19,.34,(150,112,76)); vago=k==4
            if vago: c.mb((X+.10*math.cos(a),Y+.10*math.sin(a),F+.72),(X+.62*math.cos(a+.25),Y+.62*math.sin(a+.25),F+1.10),.011,(214,190,120)); continue
            hx=g(c,x,y,(X,Y),'banco',k,nz=F-.12,tun=LI[k],mao=(X+.72*math.cos(a+.12),Y+.72*math.sin(a+.12),F+.95))
            c.mb((X+.10*math.cos(a),Y+.10*math.sin(a),F+.72),(X+.93*math.cos(a),Y+.93*math.sin(a),F+1.06),.011,(214,190,120))
        for a,i in ((.2,1),(.55,3),(2.75,0)): g(c,X+2.72*math.cos(a),Y+2.72*math.sin(a),(X,Y),'banco',i,nz=F-.08,tun=LI[i])
        g(c,X+1.9,Y-1.75,(X+.3,Y),'pe',5,nz=F,tun=(176,96,64),longa=1)
    if not gente_ and not fim:                # sem ninguem: os seis banquinhos em volta, os seis canudos no jarro
        for k in range(6):
            a=k*1.047+.52; x,y=X+1.13*math.cos(a),Y+1.13*math.sin(a); c.co(x,y,F,.17,.19,.34,(168,124,82)); c.co(x,y,F+.34,.17,.17,.015,(196,152,104))
            c.mb((X-.08*math.cos(a+.3),Y-.08*math.sin(a+.3),F+.60),(X+.66*math.cos(a+.28),Y+.66*math.sin(a+.28),F+1.14),.013,(222,196,126))
    c.cx(5.6,1.35,F,6.5,1.9,F+.62,(190,150,108),ADOBE) if 0 else None
    return c

# ------------------------------------------------ DE DIA: a casa que acabou de abrir, quem serve e uma pessoa
import kitG as kit
class semluz:
    def __enter__(s): G_=globals(); s.v={k:G_[k] for k in('lamp','tocha')}; G_['lamp']=lambda c,x,y,z,k=1,corpo=(150,92,60):c.el(x,y,z+.02,.055,.04,.025,corpo); G_['tocha']=lambda c,x,y,z,k=1:c.mb((x,y,z-.7),(x,y,z),.03,(90,60,38))
    def __exit__(s,*a): globals().update(s.v)
def d_romano():
    with semluz(): c=romano(gente_=0,noite=0)
    g(c,4.95,2.98,(4.9,1.5),'pe',1,nz=.12,mao=(4.74,2.30,1.10),mao2=(5.16,2.36,1.10),cab=(60,40,28),tun=(206,190,158),longa=1); g(c,.82,5.0,(1.75,5.5),'banco',3,nz=.10); g(c,5.60,1.20,(5.1,2.6),'pe',2,nz=.12); return c
def d_grego():
    with semluz(): c=grego(gente_=0,noite=0)
    c.lz=[]; g(c,5.25,2.05,(5.25,4),'pe',1,longa=1); g(c,4.35,7.12,(4.35,5),'banco',2,nz=-.03); return c
def d_egipcio():
    with semluz(): c=egipcio(gente_=0,tarde=1)
    LI=(236,228,208); g(c,5.75,2.4,(4.6,3.0),'pe',2,tun=LI,mao=(5.2,2.4,.8)); g(c,3.75,3.42,(3.75,4.1),'chao',0,tun=LI); return c
def d_asteca():
    with semluz(): c=asteca(gente_=0,bate=0)
    LI=(232,222,198); g(c,1.6,6.55,(1.6,4),'pe',2,nz=.30,tun=(170,60,42),longa=1); g(c,1.42,5.10,(1.42,4),'chao',1,tun=LI,cab=(190,186,178)); g(c,.84,4.5,(1.6,4.5),'chao',2,tun=LI,cab=(190,186,178)); return c
def d_nordico():
    with semluz(): c=nordico(gente_=0,luz_=0,fechados=(),tom_=.62)
    g(c,5.75,6.02,(5.2,3.5),'pe',5,longa=1,tun=(120,92,84),mao=(5.6,5.45,1.0)); g(c,6.0,4.02,(5.1,2.5),'banco',2,nz=-.04,calca=(92,82,70)); return c
def d_classico():
    with semluz(): c=classico(gente_=0)
    c.lz=[]; c.p=[q for q in c.p if not(q[0]==1 and q[14]>5)]
    g(c,5.9,2.6,(4.3,4.35),'pe',5,nz=-.5,tun=(176,96,64),longa=1); g(c,4.0+2.72*math.cos(1.2),4.35+2.72*math.sin(1.2),(4,4.35),'banco',1,nz=-.58,tun=(214,196,160)); return c
