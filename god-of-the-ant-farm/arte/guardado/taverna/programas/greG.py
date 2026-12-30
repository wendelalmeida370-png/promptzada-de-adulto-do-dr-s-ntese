from egiG import *
def crom(P,n=14,fecha=0):   # curva macia pelos pontos (Catmull-Rom)
    P=[np.array(p,float) for p in P]; Q=[P[0]]+P+[P[-1]] if not fecha else [P[-1]]+P+[P[0],P[1]]; o=[]
    for i in range(1,len(Q)-2):
        a,b,c_,d=Q[i-1:i+3]
        for k in range(n): t=k/n; o.append(.5*((2*b)+(-a+c_)*t+(2*a-5*b+4*c_-d)*t*t+(-a+3*b-3*c_+d)*t**3))
    return o+[Q[-2]]
ROS=dict(   # contornos de perfil, olhando para a direita; a altura da cabeça = 1 (queixo em 0, alto em 1)
 barba=[(-.62,-.42),(-.44,-.30),(-.30,-.20),(-.27,-.02),(-.34,.10),(-.45,.28),(-.50,.52),(-.46,.76),(-.32,.94),(-.10,1.03),(.12,1.02),(.27,.94),(.33,.82),(.37,.72),(.385,.655),(.43,.62),(.44,.585),(.415,.555),(.485,.49),(.475,.452),(.40,.44),(.425,.40),(.395,.372),(.42,.34),(.415,.31),(.50,.25),(.52,.12),(.47,-.03),(.36,-.12),(.24,-.07),(.14,-.02),(.10,-.14),(.13,-.27),(.26,-.38),(.44,-.46)],
 coque=[(-.52,-.42),(-.30,-.31),(-.17,-.20),(-.15,-.04),(-.22,.08),(-.33,.16),(-.42,.24),(-.56,.24),(-.70,.34),(-.72,.50),(-.61,.62),(-.47,.62),(-.44,.74),(-.34,.92),(-.12,1.03),(.10,1.01),(.25,.90),(.31,.78),(.345,.68),(.345,.62),(.40,.53),(.445,.478),(.415,.448),(.355,.435),(.385,.395),(.36,.365),(.375,.335),(.34,.30),(.35,.25),(.335,.17),(.26,.10),(.15,.07),(.05,.04),(.02,-.10),(.05,-.24),(.17,-.36),(.32,-.44)],
 gorro=[(-.60,-.42),(-.42,-.30),(-.27,-.20),(-.25,-.02),(-.32,.12),(-.42,.24),(-.45,.40),(-.52,.44),(-.50,.60),(-.42,.86),(-.22,1.10),(-.02,1.22),(.10,1.16),(.20,.98),(.33,.80),(.41,.74),(.36,.70),(.365,.64),(.425,.55),(.51,.505),(.505,.455),(.41,.445),(.43,.405),(.40,.375),(.425,.34),(.38,.30),(.40,.22),(.37,.12),(.27,.06),(.12,.05),(.05,-.08),(.07,-.24),(.20,-.36),(.36,-.44)])
def carvao(a,P,W_,R,forte=1.0,larg=1.0):   # risca a carvão numa matriz h,w (0..1 de preto)
    H,W=a.shape; pts=crom(P); acc=0.; ult=None; falta=0
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for i in range(len(pts)-1):
        p,q=pts[i],pts[i+1]; l=np.hypot(*(q-p)); n=max(1,int(l/2.2)); 
        for k in range(n):
            acc+=l/n
            if falta<=0 and R.random()<.0035: falta=8+R.random()*26
            falta-=l/n
            if falta>0 and R.random()<.86: continue
            pr=.55+.45*math.sin(acc*.011+1.3)+.25*(R.random()-.5); x,y=p+(q-p)*k/n
            for z in range(int(3+4*larg)): r=(.5+1.5*R.random()**2)*larg; ox,oy=R.gauss(0,2.1*larg*(.6+pr)),R.gauss(0,2.1*larg*(.6+pr)); v=int(255*min(1,max(.12,pr))*R.random()**.45); d.ellipse((x+ox-r,y+oy-r,x+ox+r,y+oy+r),fill=v)
    b=np.asarray(im,np.float32)/255.; s=np.asarray(im.filter(ImageFilter.GaussianBlur(10*larg)),np.float32)/255.; s2=np.roll(np.asarray(im.filter(ImageFilter.GaussianBlur(5*larg)),np.float32)/255.,int(9*larg),1)
    return np.maximum(a,np.clip(b*forte+s*.34*forte+s2*.16*forte,0,.96))
def parede_branca(nua=0,W=1500,H=1600):   # 2,55 m por 2,72: a cal, os contornos de quem não voltou
    f=le('grecia-sombras-parede.png')
    a=np.zeros((H,W),np.float32); R=random.Random(9); m=W/2.55
    if not nua:
        def poe(nome,x,z,h,forte,larg,esp=1): nonlocal a; a=carvao(a,[((x+esp*p[0]*h)*m,H-(z+p[1]*h)*m) for p in ROS[nome]],W,R,forte,larg)
        poe('barba',1.18,1.36,.86,1.0,2.3); poe('coque',.44,.62,.40,.62,1.25,-1); poe('gorro',2.16,.60,.40,.50,1.2)
        q=lambda x,z:(int(x*m),int(H-z*m))   # o olho e a orelha do de barba, o brinco da de coque
        a=carvao(a,[(q(1.18+.27*.86,1.36+.635*.86)),(q(1.18+.33*.86,1.36+.65*.86)),(q(1.18+.36*.86,1.36+.625*.86))],W,R,.8,1.6); a=carvao(a,[q(1.18-.02*.86,1.36+.60*.86),q(1.18-.10*.86,1.36+.62*.86),q(1.18-.12*.86,1.36+.52*.86),q(1.18-.04*.86,1.36+.44*.86)],W,R,.6,1.5)
        a=carvao(a,[q(1.18+.12*.86,1.36+.40*.86),q(1.18+.02*.86,1.36+.26*.86),q(1.18+.06*.86,1.36+.10*.86),q(1.18+.22*.86,1.36+.02*.86)],W,R,.42,2.0)
    o=np.ones((H,W,4),np.float32); n1=ruido(H,W,170,3); n2=ruido(H,W,24,5,2); b=(.80+.18*n1+.05*n2)[...,None]*np.array((1.0,.985,.945)); o[...,:3]=b*(1-a[...,None]*.93)+np.array((.055,.05,.05))*a[...,None]*.93; o[...,3]=.7+.3*n2; return o
def seixos(W=1700,H=1275):   # o chão de seixo de rio: 6,8 m por 5,1; branco e preto; a onda corre da porta até o poço
    m=W/6.8; M=Image.new('L',(W,H),0); d=ImageDraw.Draw(M); q=lambda x,y:((x-.6)*m,H-(y-.6)*m)
    cam=[(1.35,.6),(1.35,1.2),(1.35,2.0),(1.35,2.8),(1.38,3.5),(1.75,4.05),(2.4,4.22),(3.0,4.05),(3.35,3.70)]; P=crom(cam,30); L=[0.]
    for i in range(1,len(P)): L.append(L[-1]+np.hypot(*(P[i]-P[i-1])))
    def em_(s):
        i=1
        while i<len(L)-1 and L[i]<s: i+=1
        k=(s-L[i-1])/(L[i]-L[i-1]+1e-9); p=P[i-1]+(P[i]-P[i-1])*k; t=P[i]-P[i-1]; t=t/np.linalg.norm(t); return p,np.array((-t[1],t[0]))
    def lin(o,w,v=255): pts=[q(*(p+nn*o)) for p,nn in (em_(L[-1]*i/120) for i in range(121))]; d.line(pts,fill=v,width=int(w*m),joint='curve')
    for o in (-.52,.52): lin(o,.05); 
    for o in (-.43,.43): lin(o,.022)
    n=round(L[-1]/.44)
    for i in range(n):   # a onda que corre, em caracol
        s0=L[-1]*i/n; w=L[-1]/n; K=[]
        for j in range(26): t=j/25; K.append((s0+w*(t*1.02),-.30+.46*math.sin(t*math.pi*.5)**1.5))
        for j in range(30): a_=1.57-j*.24; r=.155*(1-j/34); K.append((s0+w*1.02+.0+math.cos(a_)*r*1.0,.02+math.sin(a_)*r*.95))
        pts=[]
        for s,o in K:
            p,nn=em_(min(L[-1],max(0,s))); pts.append(q(*(p+nn*o)))
        d.line(pts,fill=255,width=int(.062*m),joint='curve'); b=[q(*(em_(min(L[-1],s0+w*t))[0]+em_(min(L[-1],s0+w*t))[1]*o)) for t,o in ((0,-.36),(1,-.36),(1,-.30),(.55,-.22),(0,-.30))]; d.polygon(b,fill=255)
    mk=np.asarray(M); R=random.Random(4); im=Image.new('RGB',(W,H),(150,138,118)); d2=ImageDraw.Draw(im); al=Image.new('L',(W,H),40); da=ImageDraw.Draw(al); g_=6.0
    for j in range(int(H/g_)+1):
        for i in range(int(W/g_)+1):
            x=(i+.5*(j%2))*g_+R.uniform(-1.4,1.4); y=j*g_+R.uniform(-1.4,1.4); X_=min(W-1,max(0,int(x))); Y_=min(H-1,max(0,int(y))); pr=mk[Y_,X_]>127; f=.82+.34*R.random()
            c_=tuple(int(v*f) for v in ((44,46,52) if pr else ((232,226,210),(218,208,188),(240,236,226),(206,200,190))[R.randrange(4)])); rx,ry=2.9+R.random()*.9,2.3+R.random()*.8; d2.ellipse((x-rx,y-ry,x+rx,y+ry),fill=c_); da.ellipse((x-rx*.8,y-ry*.8,x+rx*.8,y+ry*.8),fill=220)
    n1=ruido(H,W,120,3)[...,None]; a=np.asarray(im,np.float32)*(.82+.34*n1); return comalt(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),np.asarray(al.filter(ImageFilter.GaussianBlur(.8)),np.float32)/255.)
LUA=(.17,.215,.32)
PG=[(2.90,3.78),(3.36,3.80)]; LG=(3.60,3.10,1.30)
def gre(gente_=1,noite=1,nua=0,desce=0,flauta=1):
    c=Cena(); P=(240,238,230); T=(172,96,66); R=random.Random(5)
    c.cx(-14,-14,-.3,22,.3,0,(150,142,126),TERRA); c.cx(-14,.3,-.3,.3,18,0,(150,142,126),TERRA); c.cx(7.7,.3,-.3,22,18,0,(150,142,126),TERRA); c.cx(.3,7.7,-.3,7.7,18,0,(150,142,126),TERRA); c.cx(.3,.3,-.3,7.7,7.7,-.004,(196,186,168),TERRA)
    c.dec((4.0,3.15,.0),(3.4,0,0),(0,2.55,0),tx('seixos',seixos),.03); c.cx(2.25,.6,0,7.4,2.8,.004,(190,176,152),TERRA)
    muro(c,'x',.3,.6,.3,7.7,2.75,[(.85,1.85,0,2.1)],P,CAL); muro(c,'y',.3,.6,.3,7.7,2.75,[],P,CAL); muro(c,'y',7.4,7.7,.3,7.7,2.75,[],P,CAL); muro(c,'x',7.4,7.7,.3,7.7,2.9,[],P,CAL)
    # a porta: o batente de madeira, a verga, a soleira gasta; a barra ocre do pé da parede
    for a,b in ((.72,.86),(1.84,1.98)): c.cx(a,.24,0,b,.62,2.22,(130,90,58),VZ)
    c.cx(.66,.22,2.10,2.04,.64,2.30,(130,90,58),VX); c.cx(.60,.16,2.30,2.10,.66,2.36,(150,108,72),VX); c.cx(.80,.10,0,1.90,.62,.055,(210,204,190),LISO); [c.cx(a,.285,0,b,.31,.50,(176,104,70),CAL) for a,b in ((.3,.72),(1.98,7.7))]
    telha(c,.24,7.76,(.12,2.80),(.72,2.97),.312,.078,T,3)
    # a cozinha: o corredor, a janela da venda, a porta, a caixa por cima do poço
    muro(c,'y',2.10,2.25,.6,3.0,2.6,[],P,CAL); muro(c,'x',2.80,3.0,2.25,7.4,2.6,[(2.62,4.08,0,.98),(4.60,5.90,.95,1.95),(6.20,7.20,0,2.0)],P,CAL)
    c.cx(.3,.3,2.62,7.7,3.05,2.74,T,LISO); telha(c,.3,7.7,(3.16,2.70),(.62,3.02),.31,.078,T,6); vigas(c,.6,.6,2.1,2.9,2.55,.52,'x',.05,tex=VX); c.cx(4.55,2.80,.90,5.95,3.08,.95,(160,118,76),VX)
    # a parede branca do quarto (nela, o carvão), a varanda ao fundo
    muro(c,'x',5.7,5.9,.6,3.15,2.75,[],(242,240,234),CAL); c.dec((1.875,5.692,1.375),(1.275,0,0),(0,0,1.375),tx('nua' if nua else 'branca',lambda:parede_branca(nua)),0); muro(c,'y',3.0,3.15,5.7,7.4,2.75,[(5.95,6.95,0,2.0)],P,CAL); c.cx(.3,5.72,2.75,3.2,7.7,2.86,T,LISO)
    c.cx(3.15,5.62,2.46,7.7,7.7,2.56,T,LISO); telha(c,3.12,7.72,(5.46,2.58),(7.6,2.80),.306,.080,T,5); [c.co(x,5.79,0,.095,.080,2.46,(160,116,76),VZ) for x in (3.6,5.6,7.2)]; c.cx(3.5,5.70,2.34,7.4,5.88,2.46,(150,108,70),VX); c.cx(3.15,5.62,0,7.4,7.4,.10,(214,206,190),TERRA)
    for a,b in ((4.10,5.55),(5.75,7.40)): c.cx(a,7.00,.10,b,7.38,.52,(230,224,212),CAL)
    for a in (4.45,6.15): c.cx(a,6.28,.50,a+.82,6.72,.55,(168,124,82),VX); [c.cx(a+q,6.32,.1,a+q+.05,6.68,.50,(124,88,58),VZ) for q in (.05,.72)]; copo(c,a+.25,6.5,.55,(176,96,64)); copo(c,a+.55,6.55,.55,(40,36,38))
    # o poço, com o sulco da corda gasto na borda; a roldana, a corda, a lamparina
    X,Y=3.35,2.90; n=26
    for i in range(n):
        a=i*6.283/n; mx,my=X+.575*math.cos(a),Y+.575*math.sin(a); dx=abs(a-1.24); h=.70-(.055 if dx<.13 else 0); c.cy(mx,my,0,.145,.085,h,a+1.5708,tuple(v*(.90+.2*R.random()) for v in (204,196,178)),PEDRA)
    c.co(X,Y,-.2,.49,.49,.205,(8,8,10)); x,y,z=LG; zl=z if not desce else desce
    c.cx(x-.05,2.9,2.30,x+.05,y+.12,2.40,(130,90,58),VY); c.el(x,y,2.24,.025,.09,.09,(96,66,44)); c.mb((x,y,.2),(x,y,2.2),.010,(190,160,110))
    if noite: c.el(x,y,zl-.075,.055,.055,.028,(150,92,60)); c.el(x,y,zl-.01,.014,.014,.038,(0,0,0),0,(16,8,2.2)); c.luz(x,y,zl,.009,(4.4,2.2,.74))
    jarro(c,2.46,3.30,0,.25,.56,(182,106,68)); c.anel(2.46,3.30,.30,.05,.24,.255,(36,32,34),0,24); c.co(2.46,3.30,.50,.22,.22,.02,(96,24,34))
    c.co(6.30,4.64,0,.28,.32,.62,(160,116,76),VZ); c.co(6.30,4.64,.62,.36,.36,.035,(176,130,86),VX); copo(c,6.2,4.6,.655,(40,36,38)); copo(c,6.4,4.7,.655,(176,96,64)); [c.co(a,b,0,.17,.19,.42,(160,120,82),VZ) for a,b in ((5.70,4.64),(6.30,4.05),(6.90,4.64))]; oliveira(c,7.16,5.34) if 'oliveira' in globals() else 0
    brasa(c,6.95,1.0,.7,.25,.25,.9 if noite else .3); c.cx(6.5,.6,0,7.4,1.4,.68,(196,170,140),CAL); (lamp(c,5.35,2.95,.95,.38) if noite else 0)
    if gente_:
        (a,b),(e,f)=PG; g(c,a,b,(e,f-.05),'pe',1,quem='h',h=1.70,tun=(214,200,170),manto=(120,60,46),mao=(3.02,3.56,.76),olha=(e,f)); g(c,e,f,(a,b),'pe',0,quem='m',h=1.63,tun=(150,70,48),longa=1,mao=(3.30,3.56,.76),olha=(a,b),cab=(54,40,30))
        for i,x in enumerate((4.40,4.86,6.05,6.55,7.05)): g(c,x,7.14,(x,5),'banco',i+2,nz=.02)
        if flauta: xf,yf=4.12,5.60; c.co(xf,yf+.05,.1,.17,.18,.34,(160,120,82),VZ); hx=g(c,xf,yf,(xf-.5,4.0),'banco',3,quem='n',nz=.02,tun=(196,130,70),mao=(xf-.16,yf-.36,1.02),mao2=(xf+.04,yf-.42,1.02)); [c.mb((xf-.03,yf-.12,1.20),(xf-.19+.24*k,yf-.55,.98),.012,(206,170,104)) for k in (0,1)]
        g(c,5.70,4.64,(6.3,4.64),'banco',0,nz=-.03,mao=(6.05,4.62,.70)); g(c,6.30,4.05,(6.3,4.64),'banco',2,nz=-.03); g(c,5.25,2.05,(5.25,4),'pe',5,quem='m',longa=1,tun=(214,200,170))
    return c
