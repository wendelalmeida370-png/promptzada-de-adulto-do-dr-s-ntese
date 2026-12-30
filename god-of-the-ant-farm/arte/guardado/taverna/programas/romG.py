from greG import *
def cacos(w_m,h_m,sem=3,ppm=420,hist=1):   # retalhos de mármore, cada um cortado de um jeito; alguns guardam o que foram: folha, roseta, moldura, coluna, cacho
    W,H=int(w_m*ppm),int(h_m*ppm); R=random.Random(sem); n=int(w_m*h_m*58); P=[]; tent=0
    esp=[]
    if hist:
        k=max(2,int(w_m/.52)); TI=['folha','roseta','moldura','canelura','cacho','ondas']
        for i in range(k): esp.append(((i+.5+.25*(R.random()-.5))*w_m/k,(.30+.42*((i*7)%5)/4)*h_m,1.85+.35*R.random(),TI[(i+sem)%6]))
    for e in esp: P.append((e[0],e[1],e[2],e[3]))
    while len(P)<n and tent<6000:
        tent+=1; x,y=R.random()*w_m,R.random()*h_m
        if all(math.hypot(x-p[0],y-p[1])>.058*(p[2]+.6) for p in P): P.append((x,y,.75+.5*R.random(),None))
    X_,Y_=np.meshgrid((np.arange(W)+.5)/ppm,(np.arange(H)+.5)/ppm); d1=np.full((H,W),9.,np.float32); d2=d1.copy(); ix=np.zeros((H,W),np.int32); jx=(ruido(H,W,30,sem,2)-.5)*.022; 
    for k,(x,y,w,_) in enumerate(P):
        a=R.random()*3.14; u=(X_-x)*math.cos(a)+(Y_-y)*math.sin(a); v=-(X_-x)*math.sin(a)+(Y_-y)*math.cos(a); d=(np.hypot(u*(1.0 if _ else .82+.5*R.random()),v)-.045*(w-1)+jx*.5).astype(np.float32); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); ix=np.where(m,k,ix); d1=np.where(m,d,d1)
    junta=(d2-d1); veio=ruido(H,W,60,sem+2); fino=ruido(H,W,10,sem+4,2); o=np.ones((H,W,4),np.float32); alt=np.full((H,W),.45,np.float32)
    COR=[(228,222,210)]*6+[(208,202,192)]*3+[(190,186,180)]*2+[(222,204,172)]*3+[(150,152,152),(204,170,122),(168,92,72),(112,132,114),(94,98,108),(240,236,228)]
    for k,(x,y,w,t) in enumerate(P):
        m=ix==k
        if not m.any(): continue
        c_=np.array((236,230,216) if t else COR[R.randrange(len(COR))],np.float32)/255.; ve=np.clip(1-np.abs(np.sin((X_[m]*math.cos(k)+Y_[m]*math.sin(k))*(26+k%9*4)+veio[m]*9))*5,0,1); o[m,:3]=c_*(.90+.16*fino[m])[:,None]*(1-.16*ve)[:,None]; alt[m]=.62+.10*fino[m]
        if t:
            a=k*1.7; S=.115*w; u=((X_[m]-x)*math.cos(a)+(Y_[m]-y)*math.sin(a))/S; v=(-(X_[m]-x)*math.sin(a)+(Y_[m]-y)*math.cos(a))/S; r=np.hypot(u,v); th=np.arctan2(v,u)
            if t=='folha': q=v+.0; lob=.34+.26*np.abs(np.sin(u*6.2)); f=(np.abs(q)<lob*(1-np.clip(np.abs(u)*.55,0,1)))*(.75-.55*np.abs(q)/(lob+1e-3))+(np.abs(q)<.05)*.3
            elif t=='roseta': rr=np.hypot(u+.45,v+.30); tt=np.arctan2(v+.30,u+.45); f=(rr<1.0)*(np.abs(np.cos(tt*4))**.6*np.clip(1.15-rr,0,1)*np.clip(rr*3-.6,0,1))+(rr<.20)*.8
            elif t=='moldura': f=(np.abs(v-.42)<.07)*.8+(np.abs(v+.40)<.09)*.8+(np.abs(v)<.27)*np.clip(1-((((u*2.1)%1)-.5)/.40)**2-(v/.27)**2,0,1)
            elif t=='canelura': f=np.abs(np.sin(u*7.5))**.7*.8
            elif t=='cacho': f=.0*u; 
            else: f=np.clip(np.sin(u*5+np.sin(v*4)*1.4),0,1)*.7
            if t=='cacho':
                for cx_,cy_ in ((-.50,-.42),(.02,-.46),(.54,-.40),(-.26,.02),(.28,.0),(.80,.04),(-.78,.02),(.02,.46),(.54,.46),(-.50,.48),(.28,.92),(-.24,.92)): rr=np.hypot(u-cx_,v-cy_); tt=np.arctan2(v-cy_,u-cx_); f=np.maximum(f,np.sqrt(np.clip(1-(rr/.27)**2,0,1)))
            alt[m]=.40+.60*np.clip(f,0,1); o[m,:3]*=(.56+.52*np.clip(f*1.2,0,1))[:,None]
    g_=junta<.0085; o[g_,:3]=np.array((.36,.30,.24)); alt[g_]=.12; o[...,3]=.52+.48*alt; o[...,:3]*=(.90+.14*veio)[...,None]; suj=np.clip((Y_-h_m*.74)/(h_m*.26),0,1)**1.4*.35; o[...,:3]*=(1-suj)[...,None]; return o
def tira(W=2050,H=500):   # as quatro cenas da casa: pedem; os dados; quem serve acompanha dois até a rua; a janelinha e quem escuta do lado da noite
    f=le('roma-tira.png')
    if f is not None: return f
    im=Image.new('RGB',(W,H),(196,66,44)); d=ImageDraw.Draw(im); K=(52,34,26); w=(W-50)/4
    def pes(x,y,h,s,tu,pe,ca,bra=((.20,.60),(.30,.68)),sent=0,manto=None,mul=0):
        q=lambda a,b:(x+s*a*h,y-b*h); L=lambda p,c_,l=4:(d.polygon([q(*v) for v in p],fill=c_),d.line([q(*v) for v in p+[p[0]]],fill=K,width=l,joint='curve')); B=lambda a,b,r,c_:d.line((q(*a),q(*b)),fill=c_,width=int(2*r*h))
        if sent: L([(-.10,.30),(.20,.30),(.24,.24),(.24,.0),(.16,.0),(.14,.18),(-.10,.18)],pe); L([(-.12,.18),(.20,.20),(.19,.34),(.09,.36),(.08,.70),(-.09,.70)],tu)
        else: [L(v,pe) for v in ([(-.07,.0),(.02,.0),(.0,.26),(-.08,.26)],[(.06,.0),(.16,.0),(.11,.26),(.02,.26)])]; L([(-.13,.08 if mul else .20),(.15,.08 if mul else .20),(.11,.72),(-.10,.72)],tu)
        if manto: L([(-.13,.20),(-.02,.24),(.08,.72),(-.10,.74)],manto,3)
        [d.line((q(-.06+.05*k,.68 if not sent else .66),q(-.09+.07*k,.26 if not sent else .36)),fill=tuple(int(v*.82) for v in tu),width=3) for k in range(1,4)]
        B((.05,.66),bra[0],.032,pe); B(bra[0],bra[1],.027,pe); a,b=q(*bra[1]); d.ellipse((a-9,b-9,a+9,b+9),fill=pe)
        B((.0,.70),(.01,.80),.035,pe); L([(-.045,.80),(.05,.80),(.085,.85),(.105,.88),(.080,.905),(.075,.95),(.03,.985),(-.05,.97),(-.075,.90)],pe,3); L([(.07,.95),(.03,1.005),(-.06,.99),(-.105,.92),(-.085,.83),(-.03,.84),(-.02,.92)],ca,3) if not mul else L([(.07,.95),(.03,1.005),(-.05,1.0),(-.12,.96),(-.16,.90),(-.10,.86),(-.06,.82),(-.02,.90)],ca,3); a,b=q(.055,.905); d.ellipse((a-4,b-4,a+4,b+4),fill=K)
    PE,P2,P3=(176,104,66),(150,82,52),(196,124,84); OC,TE,BR,VD=(224,176,86),(170,60,42),(238,226,200),(86,116,96); MAD_=(130,84,52)
    for i in range(4):
        x0=10+i*(w+10); d.rectangle((x0,10,x0+w,H-10),fill=(236,216,174) if i<3 else (236,206,150),outline=K,width=6); b=H-52; d.rectangle((x0+3,b,x0+w-3,H-13),fill=(206,170,120)); d.line((x0,b,x0+w,b),fill=K,width=4)
        X_=lambda a:x0+a*w
        if i==0:   # pedem: dois de pé, quem serve com o jarro alto e o fio de vinho
            pes(X_(.18),b,330,1,OC,PE,(48,34,26),((.20,.66),(.32,.78)),manto=TE); pes(X_(.40),b,310,1,BR,P2,(40,30,24),((.18,.52),(.28,.60)),mul=1); d.rectangle((X_(.64),b-150,X_(.80),b),fill=(210,196,170),outline=K,width=4); [d.polygon([(X_(.65+.05*k),b-140+20*k),(X_(.70+.05*k),b-130+12*k),(X_(.68+.04*k),b-90+20*k)],fill=((176,96,72),(150,150,146),(226,214,190))[k],outline=K) for k in range(3)]
            pes(X_(.88),b,335,-1,VD,P3,(90,58,34),((.20,.72),(.24,.92))); d.polygon([(X_(.70),b-325),(X_(.77),b-335),(X_(.79),b-290),(X_(.73),b-276)],fill=(188,104,62),outline=K); d.line((X_(.695),b-300,X_(.675),b-175),fill=(130,30,38),width=6); d.polygon([(X_(.65),b-180),(X_(.70),b-180),(X_(.69),b-152),(X_(.66),b-152)],fill=(188,104,62),outline=K)
        if i==1:   # os dados: dois sentados, a mesa redonda, um terceiro de braço erguido
            pes(X_(.24),b,350,1,TE,PE,(48,34,26),((.22,.50),(.36,.52)),sent=1); pes(X_(.78),b,350,-1,OC,P2,(120,80,46),((.20,.56),(.30,.70)),sent=1); pes(X_(.52),b,340,1,BR,P3,(40,30,24),((.18,.82),(.12,.98)),manto=VD); d.rectangle((X_(.38),b-150,X_(.64),b-134),fill=MAD_,outline=K,width=4); d.rectangle((X_(.50),b-134,X_(.53),b),fill=MAD_,outline=K,width=3); [d.rectangle((X_(.44+.06*k),b-166,X_(.44+.06*k)+15,b-151),fill=BR,outline=K,width=3) for k in (0,1,2)]
            for a in (.17,.86): d.rectangle((X_(a)-30,b-78,X_(a)+30,b-60),fill=MAD_,outline=K,width=3)
        if i==2:   # quem serve acompanha dois até a rua, pelo cotovelo; um ainda ri
            d.rectangle((X_(.80),b-300,X_(.97),b),fill=(70,92,120),outline=K,width=5); pes(X_(.22),b,340,1,VD,P3,(90,58,34),((.18,.60),(.30,.62))); pes(X_(.46),b,320,1,TE,PE,(48,34,26),((.18,.74),(.26,.92)),manto=OC); pes(X_(.72),b,325,1,BR,P2,(40,30,24),((.20,.56),(.30,.48)))
        if i==3:   # a velha: duas cabeças na janelinha; do lado azul da noite, uma terceira
            d.rectangle((X_(.56),13,X_(1.0)-3,b),fill=(44,62,96)); [d.ellipse((X_(a)-3,q-3,X_(a)+3,q+3),fill=(230,222,190)) for a,q in ((.66,60),(.90,40),(.80,96),(.95,130))]; d.rectangle((X_(.50),13,X_(.60),b),fill=(196,150,98),outline=K,width=5); d.rectangle((X_(.485),b-300,X_(.615),b-190),fill=(236,190,96),outline=K,width=5)
            pes(X_(.20),b,345,1,TE,PE,(48,34,26),((.16,.60),(.24,.70))); pes(X_(.39),b,330,-1,OC,P3,(120,80,46),((.14,.60),(.18,.72)),mul=1); pes(X_(.80),b,335,-1,(96,104,120),P2,(30,24,22),((.14,.70),(.24,.90)))
    a=arr(im).copy(); n1=ruido(H,W,80,3); n2=ruido(H,W,10,5,2); a[...,:3]*=((.84+.30*n1)*(.93+.14*n2))[...,None]; y,x=np.mgrid[0:H,0:W]; ded=np.exp(-(((x-W*.87)/210)**2+((y-H*.86)/120)**2))*.5; a[...,:3]*=(1-ded*(.6+.8*n2))[...,None]; g_=(np.clip((n2*.5+n1*.6-.68)*7,0,1)*.6)[...,None]; a[...,:3]=a[...,:3]*(1-g_)+np.array((.78,.62,.44))*g_; a[...,3]=.7+.3*n2; return a
def bico(c,x,y,z,yaw=0,k=1.0,acesa=1,cor=(176,100,62),s=1.0):   # lamparina de barro de bico: corpo baixo, a alça atrás, a chama na ponta, a fuligem
    f=(math.cos(yaw),math.sin(yaw)); c.el(x,y,z+.022*s,.052*s,.052*s,.024*s,cor); c.el(x,y,z+.044*s,.026*s,.026*s,.006*s,(60,36,24)); c.mb((x+f[0]*.04*s,y+f[1]*.04*s,z+.026*s),(x+f[0]*.092*s,y+f[1]*.092*s,z+.034*s),.020*s,cor,.015*s); c.mb((x-f[0]*.05*s,y-f[1]*.05*s,z+.02*s),(x-f[0]*.085*s,y-f[1]*.085*s,z+.055*s),.009*s,cor); c.el(x+f[0]*.100*s,y+f[1]*.100*s,z+.044*s,.012,.012,.010,(26,20,18))
    if acesa: a,b=x+f[0]*.106*s,y+f[1]*.106*s; c.el(a,b,z+.070*s,.0085,.0085,.026,(0,0,0),0,(17,8.6,2.4)); c.luz(a,b,z+.085,.016,(1.05*k,.52*k,.165*k))
def rom(gente_=1,noite=1,cheio=1,tabuas=0,pobre=1):
    c=Cena(); P=(214,172,112); B=(124,44,34); W=(204,172,130); R=random.Random(8)
    c.cx(-14,-14,-.3,22,.3,0,(120,112,100),LAJE); c.cx(-14,.3,-.3,.3,16,0,(120,112,100),LAJE); c.cx(7.7,.3,-.3,22,16,0,(120,112,100),LAJE); c.cx(.3,.3,-.3,7.7,1.62,.12,(178,168,150),LAJE); c.cx(.3,1.62,-.3,7.7,7.7,.12,(158,120,88),TERRA)
    muro(c,'x',1.62,1.90,.3,7.7,3.3,[(2.75,6.55,.12,2.5),(.90,1.60,1.02,1.62)],P,CAL,.12,(B,1.15)); c.cx(2.55,1.58,2.5,6.75,1.94,2.80,(110,74,48),VX); [c.cx(a,1.60,.12,a+.10,1.92,2.5,(118,80,52),VZ) for a in (2.65,6.55)]
    muro(c,'y',.3,.58,1.62,7.7,3.3,[],P,CAL,.12,(B,1.15)); muro(c,'y',7.42,7.7,1.62,7.7,3.3,[],P,CAL,.12,(B,1.15)); muro(c,'x',7.42,7.7,.3,7.7,3.3,[],P,CAL,.12,(B,1.15))
    for a,b in ((.3,.90),(1.60,2.65),(6.65,7.7)): c.cx(a,1.612,1.15,b,1.622,1.19,(232,216,182),CAL)
    c.cx(.84,1.57,.96,1.66,1.95,1.02,(196,180,154),LISO); c.cx(.84,1.58,1.62,1.66,1.94,1.70,(110,74,48),VX)
    c.cx(.3,1.62,3.0,7.7,7.7,3.12,(120,84,56),TABY); vigas(c,.58,1.9,7.42,7.42,2.93,.62,'x',.075,tex=VX)
    # o telhado e o beiral de telha: canais e capas
    telha(c,.24,7.76,(.36,2.96),(1.95,3.60),.305,.086,(176,92,60),5)
    c.quad((.3,.40,2.95),(7.7,.40,2.95),(7.7,1.9,3.55),(.3,1.9,3.55),(126,64,44)); [c.mb((.6+1.12*i,.50,2.88),(.6+1.12*i,1.7,3.28),.045,(110,78,52),tex=VY) for i in range(7)]; c.quad((.3,1.9,3.3),(7.7,1.9,3.3),(7.7,1.9,3.7),(.3,1.9,3.7),(158,76,50))
    # o balcão em L: cacos com história na frente e do lado; o tampo de retalhos; cinco potes enterrados
    c.cx(3.7,1.62,.12,6.55,2.27,1.02,(186,170,142),LISO); c.cx(3.7,2.27,.12,4.35,3.72,1.02,(186,170,142),LISO)
    c.dec((5.125,1.612,.575),(1.425,0,0),(0,0,.445),tx('cacosA',lambda:cacos(2.85,.89,3)),.07); c.dec((3.692,2.67,.575),(0,-1.05,0),(0,0,.445),tx('cacosB',lambda:cacos(2.10,.89,7)),.07)
    TT=tx('cacosT',lambda:cacos(2.85,.65,11,hist=0)); c.dec((5.125,1.945,1.032),(1.425,0,0),(0,.325,0),TT,.03); c.dec((4.025,2.995,1.032),(0,.725,0),(-.325,0,0),TT,.03); c.cx(3.66,1.585,1.000,6.57,1.625,1.036,(214,204,184),LISO); c.cx(3.66,1.60,1.0,3.70,3.74,1.036,(214,204,184),LISO)
    for x,y in ((4.05,1.98),(4.72,1.98),(5.39,1.98),(4.02,2.72),(4.02,3.32)): c.anel(x,y,1.03,.035,.165,.215,(186,108,72),0,18); c.co(x,y,1.034,.17,.17,.006,(16,12,10))
    # a escadinha dos copos, na ponta
    c.cx(6.0,2.0,1.03,6.55,2.27,1.20,(214,206,190)); c.cx(6.0,2.10,1.20,6.55,2.27,1.38,(204,180,134)); [copo(c,6.08+.1*i,2.05,1.20) for i in range(5)]; [copo(c,6.08+.1*i,2.16,1.38,(150,96,70)) for i in range(4)]
    # lamparinas de barro, desiguais, no degrau de quem serve; uma apagada
    c.cx(4.3,2.27,.92,6.0,2.40,1.14,(196,180,150))
    if noite:
        for x,y,a,k,s,ac in (((4.62,2.33,-1.9,.95,1.0,1),(5.06,2.32,-1.2,.80,.86,1),(5.40,2.34,-1.6,0,1.05,0),(5.86,2.33,-1.4,1.05,1.12,1),(4.25,2.52,2.7,.62,.9,1),(4.27,3.02,3.3,.55,1.0,1),(4.24,3.55,2.9,.60,.85,1)) if cheio else ((4.98,2.33,-1.5,1.0,1.0,1),(4.24,3.5,2.9,.6,.9,1))): bico(c,x,y,1.14 if y<2.4 else 1.035,a,k,ac,((176,100,62),(196,128,86),(158,84,54))[int(x*7)%3],s)
    # o fogo e o caldeirão, com o vapor; réstias de alho e feixes na viga; as ânforas
    c.cx(6.6,2.5,.12,7.42,3.7,.90,(186,112,78),PEDRA); c.co(7.0,3.3,.92,.13,.22,.20,(96,72,52)); c.anel(7.0,3.3,1.10,.03,.17,.22,(130,96,62),0,18); (brasa(c,7.0,3.3,.90,.16,.16,1.0),brasa(c,7.0,2.85,.92,.2,.2,.7)) if noite else 0
    for x,y in ((5.0,2.7),(5.7,2.75),(6.3,2.7)): [c.el(x+.03*(k%2),y,2.80-.075*k,.032,.032,.034,((232,222,200),(150,70,60),(206,176,110))[int(x*3)%3]) for k in range(6)]
    [jarro(c,7.1,4.35+.42*i,.12,.17,.72,(182,116,78)) for i in range(4)]
    # a sala de dentro: o banco de alvenaria, a mesa, a tira
    muro(c,'x',4.1,4.24,4.35,7.42,3.0,[],P,CAL,.12,(B,1.15)); muro(c,'y',4.35,4.47,4.24,7.42,3.0,[(5.0,5.85,.12,2.0)],P,CAL,.12,(B,1.15))
    c.cx(.58,4.4,.12,1.0,7.42,.56,(196,180,154),CAL); c.cx(1.0,6.98,.12,3.1,7.42,.56,(196,180,154),CAL); mesa(c,1.35,4.7,2.15,6.3,.86,(136,92,58)); (bico(c,1.75,5.75,.87,2.2,.95) if noite else 0)
    c.cx(.70,1.92,.12,1.95,2.32,.56,(160,118,78),VX); bancoM(c,2.42,4.85,2.78,5.25,.56); bancoM(c,2.42,5.6,2.78,6.0,.56); c.dec((.588,4.72,1.42),(0,1.025,0),(0,0,.25),tx('tira',tira),.03)
    for i in range(tabuas): c.cx(6.55-.36*(i+1)+.012,1.70,.12,6.55-.36*i-.012,1.75,2.5,((136,96,62),(118,82,54),(150,108,72))[i%3],VZ)
    if not gente_: return c
    if tabuas:
        g(c,5.2,3.3,(4.6,2.0),'pe',1,quem='m',nz=.12,mao=(4.9,2.9,1.0),tun=(214,196,160),longa=1); OUT=0
    else:
        g(c,4.10,1.18,(4.6,2.6),'pe',1,quem='h',nz=.12,tun=(176,72,48),mao=(4.28,1.72,1.10),mao2=(3.95,1.72,1.08)); g(c,5.62,1.16,(5.0,2.6),'pe',0,quem='m',nz=.12,tun=(206,180,130),longa=1,manto=(96,104,84),mao=(5.42,1.72,1.10)); cheio and g(c,6.30,1.18,(5.6,2.4),'pe',4,quem='n',nz=.12,tun=(120,132,140),mao=(6.10,1.70,1.10))
        g(c,4.94,2.96,(4.80,1.5),'pe',2,quem='n',nz=.12,mao=(4.72,2.34,1.42),mao2=(5.10,2.36,1.18),cab=(84,54,34),tun=(222,206,170),longa=1); c.el(4.72,2.18,1.36,.075,.075,.085,(180,104,70)); c.mb((4.72,2.13,1.40),(4.70,2.04,1.44),.022,(180,104,70)); c.mb((4.70,2.03,1.43),(4.70,2.00,1.12),.005,(120,24,34)); copo(c,4.70,2.00,1.035,(196,120,80))
    for i,(x,y) in enumerate(((.82,5.0),(.82,5.75),(1.75,7.2)) if cheio else ((.82,5.4),)): g(c,x,y,(1.75,5.5),'banco',i+3,nz=.10)
    g(c,2.6,5.05,(1.5,5.4),'banco',6,nz=.10,cab=(60,40,30),mao=(2.0,5.3,.92)); cheio and g(c,2.6,5.8,(1.5,5.6),'banco',7,nz=.10)
    # os dois, no banco da janelinha; quem toca, encostado no batente da passagem
    g(c,.97,2.20,(1.75,2.5),'banco',1,quem='h',nz=.10,tun=(92,112,128),manto=(70,52,44),olha=(1.7,2.2)); g(c,1.53,2.20,(1.0,2.6),'banco',4,quem='m',nz=.10,tun=(226,220,204),manto=(66,98,88),olha=(4.6,1.2) if gente_==2 else (1.0,2.2),cab=(60,40,30))
    if cheio and not tabuas:
        x,y=2.50,1.30; g(c,x,y,(3.4,.1),'pe',3,quem='n',nz=.12,tun=(168,56,40),mao=(x+.12,y-.24,1.48),mao2=(x+.24,y-.16,1.48)); [c.mb((x+.075,y-.10,1.655),(x+.10+.16*k,y-.46+.16*k,1.34),.012,(214,180,116)) for k in (0,1)]
    return c
FR=(.55,.0,0,1.6,6.62,2.85,7.42,3.75,.92,.94,1.0,2.2)
