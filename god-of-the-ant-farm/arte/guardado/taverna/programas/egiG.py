from astG import *
AD,ADC=(196,152,102),(222,186,136); Z=2.65; N=15
FOLHA=os.path.exists(FOL+'egito-quinze.png')
def folha_quinze(lar=2600):   # a folha do pintor: 804 px por metro; o primeiro espelho em x=440 (u=1,45), o chão em y=3280 (z=0), o alto do parapeito em y=343 (z=3,65)
    im=Image.open(FOL+'egito-quinze.png').convert('RGB'); W,H=im.size; m=W/1600.*314.1; im=im.crop((0,int(134/1600*W),W,int(1281/1600*W))); a=im.resize((lar,int(im.height*lar/W)),Image.LANCZOS)
    A=np.asarray(a,np.float32)/255.; lu=np.asarray(a.convert('L').resize((40,int(40*a.height/a.width))).filter(ImageFilter.GaussianBlur(5)).resize(a.size,Image.BICUBIC),np.float32)/255.
    A=np.clip(A*(np.clip(.60/np.maximum(lu,.12),.8,2.4)**.62)[...,None],0,1); p=np.dstack([A,np.ones(A.shape[:2],np.float32)]).astype(np.float32); f=p.copy()   # tira parte da luz pintada: quem ilumina é a cena
    hh,ww=f.shape[:2]; X=np.arange(ww)/ww*1600.; i=np.floor((X-172)/91.1)+1; z=np.clip(i,0,15)*.1767; y=(3.65-z)/3.65*hh; Y=np.arange(hh)[:,None]; f[...,3]=np.where(Y>=y[None,:],1.,0.); return p,f
def frente_escada(): return folha_quinze()[1]
def quinze(W=2900,H=1830):   # a parede pintada da escada: 5,80 m por 3,66 m; quinze pessoas, uma por degrau, indo a uma festa (até a folha do pintor chegar)
    if FOLHA: return folha_quinze()[0]
    R=random.Random(7); im=Image.new('RGB',(W,H),(240,226,192)); d=ImageDraw.Draw(im); m=500.; K=(70,44,32); X_=lambda x:(x-.0)*m; Y_=lambda z:H-z*m
    deg=lambda i:((.0+.29*i),(i+1)*Z/N)
    PE=[(166,90,54),(140,72,44),(188,112,68),(120,64,42)]; LN=(250,246,234)
    G_=[  # (o que leva, gesto, roupa, cabelo, altura)
     ('jarro ombro','sobe','saia','curto',.70),('flor','de mao com o seguinte','vestido','longo',.68),('nada','de mao com o anterior','saia','curto',.72),('taca','sobe','vestido','longo flor',.69),('bastao','velho','manto','careca',.66),('cao','puxa','saia','curto',.71),('pao cabeca','sobe','vestido','longo',.70),('flauta','toca','saia','curto',.70),('flor','olha para tras','vestido','longo flor',.67),('nada','sentado','saia','curto',.70),('harpa','sobe','manto','careca',.72),('jarro cabeca','sobe','vestido','longo',.70),('nada','bate palma','vestido','longo flor',.69),('nada','bate palma','saia','curto',.71),('taca','ergue','saia','curto',.70)]
    for i,(leva,gesto,roupa,cab,h) in enumerate(G_):
        x0,z0=deg(i); x=X_(x0+.29*.45); y=Y_(z0); pe=PE[(i*3+i//4)%4]; L=lambda pts,cor,w=4:(d.polygon([(x+a*h*m,y-b*h*m) for a,b in pts],fill=cor),d.line([(x+a*h*m,y-b*h*m) for a,b in pts+[pts[0]]],fill=K,width=w,joint='curve')); 
        def mb(p,q,w,cor): a,b=(x+p[0]*h*m,y-p[1]*h*m),(x+q[0]*h*m,y-q[1]*h*m); r=w*h*m; d.line((a,b),fill=cor,width=int(2*r)); [d.ellipse((u-r,v-r,u+r,v+r),fill=cor) for u,v in (a,b)]
        inc=.05 if gesto in('velho','puxa') else .0; subida=Z/N/h
        if gesto=='sentado':   # descansa no degrau, os pés no de baixo
            L([(-.12,.02),(.16,.02),(.16,.16),(-.12,.16)],LN); mb((.10,.12),(.26,.10),.045,pe); mb((.26,.10),(.27,-.20),.038,pe); L([(.24,-.24),(.36,-.24),(.33,-.19),(.24,-.18)],pe,3); L([(-.12,.14),(.10,.14),(.08,.46),(-.10,.46)],pe); mb((.05,.42),(.18,.26),.030,pe); mb((.18,.26),(.10,.16),.026,pe); hx,hy=.02,.58
        else:
            mb((-.05,.44),(-.09,.22),.050,pe); mb((-.09,.22),(-.10,.03),.036,pe); L([(-.14,.0),(.0,.0),(-.02,.035),(-.13,.05)],pe,3)
            mb((.05,.44),(.16,.30+subida*.5),.050,pe); mb((.16,.30+subida*.5),(.15,.04+subida),.036,pe); L([(.11,subida),(.26,subida),(.23,subida+.035),(.12,subida+.05)],pe,3)
            if roupa=='vestido': L([(-.13,.08),(.17,.10+subida*.6),(.12,.40),(.09,.70),(-.09,.70),(-.10,.40)],LN); [d.line((x+(-.10+.045*q)*h*m,y-.66*h*m,x+(-.11+.055*q)*h*m,y-.12*h*m),fill=(214,202,174),width=3) for q in range(1,5)]
            elif roupa=='manto': L([(-.15,.16),(.15,.20),(.12,.74),(-.10,.76)],LN); [d.line((x+(-.08+.05*q)*h*m,y-.72*h*m,x+(-.13+.06*q)*h*m,y-.20*h*m),fill=(214,202,174),width=3) for q in range(1,4)]
            else: L([(-.10,.47),(.11,.47),(.11,.76),(-.10,.76)],pe); L([(-.12,.26),(.19,.30),(.11,.49),(-.10,.49)],LN); L([(.10,.30),(.24,.26),(.12,.46)],LN,3)
            L([(-.11+inc,.74),(.12+inc,.74),(.10+inc,.80),(-.09+inc,.80)],((60,120,130),(176,66,44),(226,176,80))[i%3],3); hx,hy=.02+inc,.89
        s=-1 if gesto=='olha para tras' else 1; F_=lambda a,b:(hx+s*a,hy+b)
        mb((hx-.01,hy-.10),(hx,hy-.02),.036,pe); L([F_(a,b) for a,b in ((-.03,-.07),(.045,-.075),(.075,-.045),(.070,-.02),(.095,-.005),(.070,.03),(.066,.06),(.03,.088),(-.05,.085),(-.075,.03),(-.06,-.04))],pe,3)
        ck=(34,24,22)
        if cab=='careca': pass
        elif cab.startswith('longo'): L([F_(a,b) for a,b in ((.060,.055),(.03,.100),(-.05,.105),(-.105,.05),(-.120,-.06),(-.110,-.17),(-.030,-.17),(-.020,-.02),(.020,.035))],ck,3)
        else: L([F_(a,b) for a,b in ((.062,.050),(.03,.100),(-.05,.102),(-.100,.04),(-.095,-.055),(-.030,-.055),(-.015,.0),(.020,.035))],ck,3)
        if 'flor' in cab: a,b=F_(.055,.115); cx_,cy_=x+a*h*m,y-b*h*m; [d.ellipse((cx_+math.cos(q)*11-8,cy_+math.sin(q)*11-8,cx_+math.cos(q)*11+8,cy_+math.sin(q)*11+8),fill=(110,150,196),outline=K) for q in (0,1.05,2.1,3.14,4.2,5.2)]; d.ellipse((cx_-7,cy_-7,cx_+7,cy_+7),fill=(236,196,90))
        a,b=F_(.040,.022); d.ellipse((x+a*h*m-7,y-b*h*m-4,x+a*h*m+7,y-b*h*m+4),fill=(250,244,230)); d.ellipse((x+a*h*m-3+2*s,y-b*h*m-4,x+a*h*m+3+2*s,y-b*h*m+4),fill=K); d.line((x+a*h*m-10*s,y-b*h*m-11,x+a*h*m+10*s,y-b*h*m-10),fill=K,width=3)
        def pote(px,py,k=1.): L([(px-.030*k,py),(px+.030*k,py),(px+.075*k,py+.09*k),(px+.060*k,py+.15*k),(px+.030*k,py+.18*k),(px+.045*k,py+.21*k),(px-.045*k,py+.21*k),(px-.030*k,py+.18*k),(px-.060*k,py+.15*k),(px-.075*k,py+.09*k)],(206,128,74),3); d.line((x+(px-.068*k)*h*m,y-(py+.10*k)*h*m,x+(px+.068*k)*h*m,y-(py+.10*k)*h*m),fill=(66,104,140),width=6)
        o1,o2=(-.07+inc,.70),(.08+inc,.70)
        if leva=='jarro ombro': pote(-.10,.80); mb(o1,(-.20,.76),.026,pe); mb((-.20,.76),(-.12,.90),.022,pe); mb(o2,(.18,.52),.026,pe); mb((.18,.52),(.24,.40),.022,pe)
        elif leva=='jarro cabeca' or leva=='pao cabeca':
            if leva=='jarro cabeca': pote(.01,1.0)
            else: L([(-.11,1.0),(.13,1.0),(.10,1.05),(-.08,1.05)],(200,150,80),3); [L([(-.08+.055*q,1.05),(-.03+.055*q,1.05),(-.035+.055*q,1.10),(-.075+.055*q,1.10)],(226,180,104),3) for q in range(4)]
            mb(o2,(.17,.84),.026,pe); mb((.17,.84),(.09,1.02),.022,pe); mb(o1,(-.17,.52),.026,pe); mb((-.17,.52),(-.15,.36),.022,pe)
        elif leva=='flor' : mb(o2,(.20,.62),.026,pe); mb((.20,.62),(.27,.78),.022,pe); d.line((x+.27*h*m,y-.74*h*m,x+.30*h*m,y-1.0*h*m),fill=(90,130,70),width=6); L([(.25,.98),(.30,1.0),(.36,.99),(.34,1.09),(.31,1.04),(.29,1.10),(.27,1.03)],(120,156,200),3); mb(o1,(-.18,.55),.026,pe); mb((-.18,.55),(-.27,.47),.022,pe)
        elif leva=='taca': mb(o2,(.19,.72 if gesto!='ergue' else .84),.026,pe); mb((.19,.72 if gesto!='ergue' else .84),(.24,.86 if gesto!='ergue' else 1.02),.022,pe); b0=.88 if gesto!='ergue' else 1.04; L([(.225,b0),(.255,b0),(.285,b0+.07),(.195,b0+.07)],(110,156,176),3); mb(o1,(-.16,.52),.026,pe); mb((-.16,.52),(-.10,.40),.022,pe)
        elif leva=='bastao': d.line((x+.24*h*m,y-.10*h*m,x+.22*h*m,y-.86*h*m),fill=(110,72,44),width=9); mb(o2,(.20,.58),.026,pe); mb((.20,.58),(.225,.62),.022,pe); mb(o1,(-.06,.52),.026,pe); mb((-.06,.52),(-.14,.50),.022,pe)
        elif leva=='cao':
            mb(o1,(-.18,.56),.026,pe); mb((-.18,.56),(-.27,.47),.022,pe); mb(o2,(.18,.60),.026,pe); mb((.18,.60),(.25,.70),.022,pe)
            q0=-.44; b0=-subida; L([(q0-.13,b0+.10),(q0+.09,b0+.14),(q0+.13,b0+.24),(q0+.22,b0+.23),(q0+.20,b0+.28),(q0+.13,b0+.31),(q0+.10,b0+.36),(q0+.07,b0+.29),(q0+.02,b0+.21),(q0-.13,b0+.20),(q0-.20,b0+.31),(q0-.19,b0+.18)],(222,190,130),3); [mb((q0+u,b0+.12),(q0+u+(.03 if v else -.02),b0+.012),.016,(222,190,130)) for u,v in ((-.11,0),(-.07,1),(.05,1),(.09,0))]; d.line((x-.27*h*m,y-.47*h*m,x+(q0+.12)*h*m,y-(b0+.25)*h*m),fill=(150,60,44),width=4)
        elif leva=='flauta': [d.line((x+(hx+.08)*h*m,y-(hy-.03)*h*m,x+(.36+.02*q)*h*m,y-(.62+.05*q)*h*m),fill=(200,160,90),width=6) for q in (0,1)]; mb(o2,(.20,.60),.026,pe); mb((.20,.60),(.24,.76),.022,pe); mb(o1,(.10,.58),.026,pe); mb((.10,.58),(.19,.79),.022,pe)
        elif leva=='harpa': d.line([(x+(-.14-.13*math.sin(t*1.7))*h*m,y-(.46+.62*t)*h*m) for t in [q/14 for q in range(15)]],fill=(150,66,42),width=11); [d.line((x+(-.14-.13*math.sin(t*1.7))*h*m,y-(.46+.62*t)*h*m,x+(-.05+.02*q)*h*m,y-.50*h*m),fill=(240,226,190),width=2) for q,t in enumerate((.35,.5,.65,.8,.95))]; mb(o1,(-.14,.60),.026,pe); mb((-.14,.60),(-.12,.76),.022,pe); mb(o2,(.18,.54),.026,pe); mb((.18,.54),(.25,.44),.022,pe)
        elif gesto=='bate palma': mb(o2,(.18,.62),.026,pe); mb((.18,.62),(.22,.80),.022,pe); mb(o1,(.12,.60),.026,pe); mb((.12,.60),(.205,.79),.022,pe)
        elif gesto=='de mao com o anterior': mb(o1,(-.18,.55),.026,pe); mb((-.18,.55),(-.27,.40),.022,pe); mb(o2,(.18,.58),.026,pe); mb((.18,.58),(.22,.74),.022,pe)
    # a barra de baixo, junto do degrau; flores e rolinhas na beira de cima
    for i in range(N): x0,z0=deg(i); d.rectangle((X_(x0),Y_(z0)-9,X_(x0+.29),Y_(z0)+8),fill=(176,66,44)); d.rectangle((X_(x0)-4,Y_(z0),X_(x0)+4,Y_(z0-Z/N)),fill=(176,66,44))
    a=arr(im).copy(); n1=ruido(H,W,110,3); n2=ruido(H,W,16,5,2); a[...,:3]*=((.84+.30*n1)*(.95+.10*n2))[...,None]; g_=(np.clip((n2*.5+n1*.6-.66)*7,0,1)*.65)[...,None]; a[...,:3]=a[...,:3]*(1-g_)+np.array((.80,.66,.48))*g_; a[...,3]=.7+.3*n2; return a
def egi(gente_=1,noite=1,chuva=0,vista='porta'):
    c=Cena(); R=random.Random(6); H=2.40
    c.cx(-14,-14,-.3,22,.3,0,(184,152,112),TERRA); c.cx(-14,.3,-.3,.3,18,0,(184,152,112),TERRA); c.cx(7.7,.3,-.3,22,18,0,(184,152,112),TERRA); c.cx(.3,.3,-.3,7.7,7.7,0,(170,138,100),TERRA); c.cx(.3,7.7,-.3,7.7,18,0,(184,152,112),TERRA)
    T=tx('tij',tijolo)
    def pare(x0,x1,y,z0,z1,s=-1):   # tijolo cru numa face
        L=x1-x0; k=max(1,round(L/2.4)); h=z1-z0
        for i in range(k): a,b=x0+L*i/k,x0+L*(i+1)/k; c.p.append([5,T,(a+b)/2,y,(z0+z1)/2,(b-a)/2,0,0,0,0,h/2,.05,0,0,0,0,0])
    muro(c,'x',.3,.64,.3,7.7,Z,[(1.85,2.85,0,1.85)],AD,ADOBE); pare(.3,1.55,.296,.0,1.3) ; pare(3.15,7.7,.296,.0,1.3); 
    for (a,b) in ((.3,1.60),(3.10,7.7)): c.cx(a,.285,0,b,.31,.42,(150,64,44),CAL)
    muro(c,'y',.3,.64,.3,7.7,Z,[],AD,ADOBE); muro(c,'y',7.36,7.7,.3,7.7,Z,[],AD,ADOBE); muro(c,'x',7.36,7.7,.3,7.7,Z+.9,[],ADC,ADOBE)
    # a moldura da porta: cal branca larga, a verga com a cornija de folhas
    for a,b in ((1.55,1.86),(2.84,3.15)): c.cx(a,.22,0,b,.66,1.95,(236,224,196),CAL)
    c.cx(1.50,.20,1.85,3.20,.68,2.16,(236,224,196),CAL); C_=tx('corn',cornija); c.dec((2.35,.150,2.32),(.98,0,0),(0,-.09,.16),C_,.05); c.cx(1.40,.16,2.46,3.30,.68,2.52,(236,224,196),CAL); c.cx(1.52,.30,2.14,3.18,.66,2.47,(222,200,160),CAL)
    # a platibanda: renda de tijolo, irregular, com a luz de cima a passar
    y0,y1=.30,.52; c.cx(.3,y0,Z,7.7,y1,Z+.20,AD,ADOBE); c.cx(.3,y0,Z+.80,7.7,y1,Z+.92,(212,170,120),ADOBE); x=.3
    while x<7.7:
        w=.20+.05*R.random(); k=R.randrange(5)
        for j in range(4):
            z=Z+.20+.15*j; o=.10*(j%2)+(.03*R.random()); f=.86+.25*R.random(); cc=tuple(v*f for v in AD)
            if k==0 and j in (1,2): continue
            c.cx(x+o,y0+.01*R.random(),z,min(7.7,x+o+w*.56),y1,z+.142,cc,ADOBE)
        x+=w
    for a,b in ((.3,.5),(7.5,7.7)): c.cx(a,.3,Z,b,7.7,Z+.9,AD,ADOBE)
    # o teto de baixo, com o buraco da escada
    hx0,hx1,hy=2.75,6.0,6.36; c.cx(.3,.3,H,7.7,hy,Z,(150,116,78),PALHA); c.cx(.3,hy,H,hx0,7.7,Z,(150,116,78),PALHA); c.cx(hx1,hy,H,7.7,7.7,Z,(150,116,78),PALHA); vigas(c,.64,.64,7.36,hy,H-.04,.66,'y',.085,(120,88,58),VY)
    # a escada maciça e a parede pintada
    for i in range(N): x=1.45+.29*i; c.cx(x,6.40,0,x+.29 if i<N-1 else 6.0,7.36,(i+1)*Z/N,(212,176,126),ADOBE)
    if FOLHA: c.dec((3.449,7.352,1.826),(2.547,0,0),(0,0,1.826),tx('quinze',quinze),.03); c.dec((3.449,6.392,1.826),(2.547,0,0),(0,0,1.826),tx('escada',frente_escada),.02)
    else: c.dec((1.45+2.9,7.352,1.83),(2.9,0,0),(0,0,1.83),tx('quinze',quinze),.03)
    if noite and vista=='porta': c.luz(8.5,6.78,6.2,.30,(24,15.6,7.2))   # a cunha de mel: desce pela boca da escada e alcança a parede inteira, cada vez mais fraca
    # os jarrões, a venda, o forno, a cuba; o banco do cano do vento, à direita
    for i,y in enumerate((1.5,2.35,3.2,4.05,4.9)): r=.34+.03*(i%3); jarro(c,1.02,y,0,r,1.0+.06*(i%2),((158,104,72),(172,114,80),(148,94,66))[i%3]); c.anel(1.02,y,.62,.03,r*.9,r*1.0,(120,54,40),0,24)
    c.cx(4.65,2.8,0,5.10,4.6,.62,(196,160,112),ADOBE); jarro(c,4.96,4.30,.62,.13,.34,(206,140,90)); copo(c,4.82,3.75,.62,(110,156,176)); copo(c,4.80,3.95,.62,(206,150,100)); lamp(c,4.86,3.12,.62,.42 if vista=='dois' else .95) if noite else 0; (c.luz(2.35,-1.3,1.5,.55,(.95,1.55,3.3)) if noite and vista=='porta' else 0)
    c.el(6.85,1.3,.30,.48,.5,.62,(150,110,78),CAL); c.co(6.85,2.8,0,.36,.42,.62,(150,96,66)); (brasa(c,6.45,1.3,.10,.12,.12,.30) if noite else 0)
    [c.cx(a,b,1.62,a1,b1,H+.3,AD,ADOBE) for a,b,a1,b1 in ((6.70,4.42,6.76,5.28),(6.76,4.42,7.36,4.48),(6.76,5.22,7.36,5.28))]; c.cx(6.70,4.42,H+.28,7.36,5.28,H+.34,(20,26,40),LISO); ((c.luz(7.06,4.85,2.28,.13,(.46,1.0,2.9)) if vista=='dois' else c.luz(7.06,4.85,H+.10,.10,(1.7,2.8,6.0))) if noite else 0); c.cx(6.9,3.6,0,7.36,5.8,.42,(196,160,112),ADOBE)
    # a mesa baixa, vazia: o pé e a taça que se recolhem no limite da luz
    c.co(3.20,3.6,0,.30,.34,.26,(150,108,70),VY); c.co(3.20,3.6,.26,.36,.36,.03,(170,124,82),VX); copo(c,3.10,3.55,.29); copo(c,3.36,3.70,.29,(206,150,100))
    # em cima: o terraço
    c.cx(.5,.52,Z,7.5,7.36,Z+.004,(206,170,122),TERRA) if vista!='porta' else 0
    terr(c,gente_,2 if noite and vista in ('dois','porta') else noite)
    LI=(238,230,210)
    if gente_:
        g(c,5.50,3.72,(3.2,1.9),'pe',2,quem='m',tun=LI,longa=1,mao=(5.02,3.62,.80),mao2=(5.04,3.94,.80),olha=(2.4,.2))
        # os dois, no banco do cano: à luz só o pé de um e a taça de outro
        g(c,7.05,4.35,(5.6,3.6),'banco',4,quem='h',tun=LI,nz=-.06,mao=(6.55,4.12,.72)); g(c,7.05,5.10,(5.8,4.4),'banco',1,quem='m',tun=LI,nz=-.06); copo(c,6.50,4.08,.66,(110,156,176))
    return c
def cornija(W=1300,H=220):   # a cornija da porta: folhas em pé: ocre, vermelho, fuligem (azul e verde pedem cobre, e a casa é pobre)
    im=Image.new('RGB',(W,H),(236,224,196)); d=ImageDraw.Draw(im); n=26
    for i in range(n): x=W*i/n; w=W/n; d.polygon([(x+3,H),(x+3,70),(x+w*.25,24),(x+w*.5,10),(x+w*.75,24),(x+w-3,70),(x+w-3,H)],fill=((206,150,70),(168,60,42),(70,56,50))[i%3],outline=(60,40,30))
    d.rectangle((0,H-26,W,H),fill=(222,176,90)); a=arr(im).copy(); n2=ruido(H,W,12,5,2); a[...,:3]*=(.84+.30*n2)[...,None]; a[...,3]=.7+.3*n2; return a
def terr(c,gente_,noite):
    LI=(238,230,210)
    for x,y in ((1.0,1.2),(6.35,1.2),(1.0,4.6),(6.35,4.6)): c.mb((x,y,Z),(x,y,Z+2.02),.05,(150,110,70))
    [c.mb((.7,1.0+.42*i,Z+2.05),(6.3,1.0+.42*i,Z+2.05),.028,(150,112,70)) for i in range(10)]; c.cx(.8,1.0,Z+2.07,6.2,4.8,Z+2.12,(196,160,96),PALHA)
    # o capuz do vento: a boca virada para o norte, para quem sobe a escada; a voz de baixo sai por aqui
    for a,b in ((6.70,6.76),(7.34,7.40)): c.quad((a,4.42,Z),(a,5.28,Z),(a,5.28,Z+1.02),(a,4.42,Z+.34),AD,ADOBE); c.quad((b,4.42,Z),(b,5.28,Z),(b,5.28,Z+1.02),(b,4.42,Z+.34),AD,ADOBE)
    c.quad((6.66,4.38,Z+.36),(7.44,4.38,Z+.36),(7.44,5.34,Z+1.08),(6.66,5.34,Z+1.08),(216,178,128),ADOBE); c.quad((6.66,4.38,Z+.30),(7.44,4.38,Z+.30),(7.44,5.34,Z+1.02),(6.66,5.34,Z+1.02),AD,ADOBE); c.quad((6.66,5.34,Z+1.0),(7.44,5.34,Z+1.0),(7.44,5.34,Z+1.09),(6.66,5.34,Z+1.09),(226,190,140),ADOBE); c.quad((6.70,4.42,Z),(7.40,4.42,Z),(7.40,4.42,Z+.34),(6.70,4.42,Z+.34),AD,ADOBE); c.cx(6.70,5.22,Z,7.40,5.28,Z+.16,AD,ADOBE)
    if noite==2: lamp(c,3.6,4.7,Z+1.66,1.6); noite=0
    if noite: lamp(c,3.0,2.1,Z+1.6,1.9); [lamp(c,a,b,Z+1.66,2.3) for a,b in ((6.05,4.7),(3.6,4.7),(1.0,4.7))]
    for a,b in ((2.0,2.8),(3.9,2.8),(5.75,3.6)): c.co(a,b,Z,.28,.32,.27,(150,108,70),VY); c.co(a,b,Z+.27,.34,.34,.03,(170,124,82),VX); copo(c,a-.1,b+.05,Z+.30,(110,156,176)); copo(c,a+.12,b-.06,Z+.30,(206,140,90))
    [c.cx(a-.42,b-.95,Z+.002,a+.42,b+.95,Z+.02,k,PALHA) for a,b,k in ((2.0,2.8,(206,170,104)),(3.9,2.8,(190,150,90)),(5.75,3.6,(206,170,104)))]
    [jarro(c,1.2+.5*i,.62,Z,.13,.36,((184,122,80),(160,100,68))[i%2]) for i in range(9)]
    if not gente_: return
    for i,(x,y,p) in enumerate(((2.0,3.5,(2.0,2.8)),(1.3,2.8,(2.0,2.8)),(2.0,2.1,(2.0,2.8)),(3.9,3.5,(3.9,2.8)),(3.9,2.1,(3.9,2.8)),(4.55,2.8,(3.9,2.8)),(5.75,4.3,(5.75,3.6)),(5.75,2.9,(5.75,3.6)))): g(c,x,y,p,'chao',i,tun=LI,nz=Z,mao=(p[0]+(x-p[0])*.45,p[1]+(y-p[1])*.45,Z+.42) if i%3==0 else None)
    # quem bate palma e quem dança, entre as mesas e a borda da escada; a harpa à direita
    for i,(x,y) in enumerate(((2.1,5.35),(3.1,5.55),(4.1,5.45))): g(c,x,y,(3.2,4.4) if i!=1 else (3.1,4),'pe',i+2,tun=(LI,(226,150,90),LI)[i],nz=Z,longa=1,mao=(x-.10,y-.34,Z+1.62),mao2=(x+.10,y-.34,Z+1.66))
    for i,(x,y) in enumerate(((1.7,1.3),(2.9,1.35),(4.7,1.3))): g(c,x,y,(3.2,2.8),'pe',i,tun=LI,nz=Z,mao=(x+.03,y+.28,Z+1.30),mao2=(x-.03,y+.28,Z+1.30),longa=i%2)
    x,y=7.05,5.9; g(c,x,y,(5.0,4.6),'chao',3,quem='v',nz=Z,tun=LI,mao=(6.62,5.62,Z+.74),mao2=(6.70,5.40,Z+.66)); pt=[(6.72-.34*math.sin(t*2.1),5.60-.10*math.sin(t*2.1),Z+.10+1.25*t) for t in [q/9 for q in range(10)]]; [c.mb(pt[i],pt[i+1],.045-.003*i,(150,66,42),.042-.003*i) for i in range(9)]; [c.mb(pt[k],(6.86,5.72,Z+.24+.05*j),.0035,(240,226,190)) for j,k in enumerate((4,5,6,7,8,9))]
def nilo(c):   # para o lado direito de quem entra: os telhados dos vizinhos, a margem, o rio, a outra banda, a lua
    R=random.Random(12); c.cx(27,-70,-.35,86,60,-.30,(22,36,48),AGUA); c.cx(18,-70,-.3,27,60,-.08,(120,104,74),TERRA); c.cx(86,-70,-.3,110,60,.8,(60,60,56),TERRA)
    c.el(80,-64,27.5,2.7,2.7,2.7,(0,0,0),0,(5.4,5.2,4.6))
    for x,y,w,d_,h in ((8.6,1.2,4.2,5.2,2.45),(8.9,-5.4,4.4,5.4,2.9),(13.9,-1.6,3.8,5.0,2.3),(8.8,7.6,4.6,5.0,2.7),(13.6,4.6,4.0,4.6,2.6),(13.4,-8.4,4.4,5.2,2.5),(9.4,-12.4,4.0,5.6,2.4)):
        k=tuple(v*(.8+.3*R.random()) for v in AD); c.cx(x,y,0,x+w,y+d_,h,k,ADOBE)
        for a0,b0,a1,b1 in ((0,0,w,.18),(0,d_-.18,w,d_),(0,0,.18,d_),(w-.18,0,w,d_)): c.cx(x+a0,y+b0,h,x+a1,y+b1,h+.40,k,ADOBE)
        if R.random()<.75: lx,ly=x+w*(.3+.4*R.random()),y+d_*(.3+.4*R.random()); c.cx(lx-.5,ly-.9,h,lx+.5,ly+.9,h+.06,(206,176,120),PALHA); lamp(c,lx+.7,ly,h+.01,.9)
    for i in range(15):   # palmeiras na margem
        x=20+5*R.random(); y=-52+6.6*i+3*R.random(); h=5+3.4*R.random(); c.mb((x,y,0),(x+.5,y,h),.16,(90,70,50),.10); [[c.mb((x+.5+1.0*q0*math.cos(q),y+1.0*q0*math.sin(q),h+.35*q0-.42*q0*q0),(x+.5+(q0+.55)*math.cos(q),y+(q0+.55)*math.sin(q),h+.35*(q0+.55)-.42*(q0+.55)**2),.11,(52,70,44),.06) for q0 in (0,.55,1.1)] for q in [k*.698+i for k in range(9)]]
    for x,y in ((36,-9),(47,-30),(40,-22)): c.mb((x,y-2.2,.12),(x,y+2.2,.12),.40,(90,66,46),.40); c.mb((x,y-2.2,.12),(x,y-3.2,.95),.28,(90,66,46),.08); c.mb((x,y+2.2,.12),(x,y+3.2,1.1),.28,(90,66,46),.08); c.mb((x,y,.4),(x,y,5.4),.07,(110,80,54)); c.quad((x,y-.05,1.2),(x,y+2.4,1.5),(x,y+2.1,4.8),(x,y-.05,5.2),(214,200,170),PANO); lamp(c,x,y-1.4,1.0,3.0)
