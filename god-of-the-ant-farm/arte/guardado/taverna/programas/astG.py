from primG import *
VE,CR,ESV=(142,46,34),(226,214,192),(40,34,34)
def faixa_gente(n=9,W=2600,H=640,sem=1,fundo=(150,46,34)):   # gente de perfil, de mãos dadas, cada uma diferente (serve ate a folha do pintor chegar)
    f=le('astecas-faixa.png')
    if f is not None: return f
    R=random.Random(sem); im=Image.new('RGB',(W,H),fundo); d=ImageDraw.Draw(im); K=(36,26,26); d.rectangle((0,0,W,26),fill=(222,190,120)); d.rectangle((0,26,W,34),fill=K); d.rectangle((0,H-46,W,H),fill=(222,190,120)); d.rectangle((0,H-54,W,H-46),fill=K)
    for i in range(int(W/64)): x=i*64; d.polygon([(x+6,H-8),(x+58,H-8),(x+58,H-22),(x+42,H-22),(x+42,H-34),(x+24,H-34),(x+24,H-42),(x+6,H-42)],fill=(60,96,96) if i%2 else (150,46,34),outline=K)
    ROU=[(232,220,196),(70,120,116),(228,170,80),(206,110,70),(236,226,206),(96,132,96)]; PEL=[(150,92,58),(168,106,68),(126,76,50),(180,118,78)]
    s=H/640.; pas=W/n; mao=None
    for i in range(n):
        x=pas*(i+.5); h=(500+R.randrange(-26,40))*s; b=H-56*s; dance=[0,1,2,3][(i*3)%4]; pe=PEL[(i*2)%4]; ro=ROU[(i*5+1)%6]; r2=ROU[(i*3+3)%6]; mul=i%2; inc=[-8,10,0,16][dance]
        t=b-h; cab=.125*h; cx=x+inc; L=lambda pts,cor,w=5: (d.polygon(pts,fill=cor),d.line(pts+[pts[0]],fill=K,width=w,joint='curve'))
        # pernas: uma no chão, outra erguida
        for k,(ax,ay,bx,by) in enumerate(((-.05,.44,-.10,.02),(.05,.44,[.12,.17,.10,.22][dance],[.06,.16,.02,.22][dance]))):
            jx=x+(ax+bx)/2*h+ (.07*h if k else -.01*h); jy=b-(ay+by)/2*h-(.02*h if k else 0); w0=.050*h
            for p,q,w in (((x+ax*h,b-ay*h),(jx,jy),w0),((jx,jy),(x+bx*h,b-by*h),w0*.78)): d.line((p,q),fill=K,width=int(2*w+9)); 
            for p,q,w in (((x+ax*h,b-ay*h),(jx,jy),w0),((jx,jy),(x+bx*h,b-by*h),w0*.78)): d.line((p,q),fill=pe,width=int(2*w)); d.ellipse((q[0]-w,q[1]-w,q[0]+w,q[1]+w),fill=pe)
            fx,fy=x+bx*h,b-by*h; L([(fx-.035*h,fy-.02*h),(fx+.075*h,fy+.012*h),(fx+.078*h,fy+.03*h),(fx-.04*h,fy+.03*h)],(214,180,120),4); 
            if k: [d.ellipse((fx-.03*h+q*9,fy-.075*h,fx-.03*h+q*9+8,fy-.075*h+9),fill=(222,170,70),outline=K) for q in range(4)]
        # braços: dão a mão à pessoa seguinte
        y0=b-.735*h; m1=(x+pas/2,b-(.56+.05*math.sin(i*1.9))*H*.78)
        if mao: d.line((mao,(x-.045*h,y0)),fill=K,width=int(.066*h)+8); d.line((mao,(x-.045*h,y0)),fill=pe,width=int(.066*h))
        # o corpo: saia e huipil, ou manto curto
        if mul: L([(x-.115*h,b-.17*h),(x+.115*h,b-.17*h),(x+.085*h,b-.48*h),(x-.085*h,b-.48*h)],r2); [d.line((x-.112*h+.003*h*q,b-(.19+.035*q)*h,x+.112*h-.003*h*q,b-(.19+.035*q)*h),fill=ROU[(i+q)%6],width=6) for q in range(0,8,2)]; L([(x-.105*h,b-.40*h),(x+.105*h,b-.40*h),(cx+.075*h,b-.79*h),(cx-.075*h,b-.79*h)],ro); [L([(cx-.018*h+q*.0,b-.70*h),(cx,b-.66*h),(cx+.018*h,b-.70*h),(cx,b-.74*h)],(176,52,40),3) for q in (0,)]; d.line((x-.103*h,b-.43*h,x+.103*h,b-.43*h),fill=(176,52,40),width=9)
        else: L([(x-.095*h,b-.33*h),(x+.085*h,b-.33*h),(cx+.080*h,b-.79*h),(cx-.080*h,b-.79*h)],ro); L([(x-.02*h,b-.28*h),(x+.05*h,b-.28*h),(x+.045*h,b-.47*h),(x-.03*h,b-.47*h)],r2,4); L([(cx-.09*h,b-.80*h),(cx+.02*h,b-.80*h),(x-.10*h,b-.38*h),(x-.17*h,b-.40*h)],r2); [d.line((cx-.08*h-.011*h*q,b-(.78-.065*q)*h,cx+.01*h-.017*h*q,b-(.77-.062*q)*h),fill=K,width=4) for q in range(1,6)]
        d.line(((x+.045*h,y0),m1),fill=K,width=int(.066*h)+8); d.line(((x+.045*h,y0),m1),fill=pe,width=int(.066*h)); d.ellipse((m1[0]-.034*h,m1[1]-.034*h,m1[0]+.034*h,m1[1]+.034*h),fill=pe,outline=K,width=4); mao=m1
        # a cabeça de perfil: testa, nariz, boca, queixo; penteado, enfeite de pluma ou de flor
        c_=(cx,b-.885*h); r=cab*.62; fr=[(.0,-1.0),(.62,-.92),(.80,-.45),(1.18,.02),(.86,.16),(.98,.32),(.84,.44),(.88,.62),(.56,.92),(.0,.84),(-.70,.5),(-.92,-.2),(-.60,-.84)]; L([(c_[0]+a*r,c_[1]+q*r) for a,q in fr],pe); d.ellipse((c_[0]+.34*r,c_[1]-.26*r,c_[0]+.66*r,c_[1]-.02*r),fill=(240,230,206),outline=K,width=3); d.ellipse((c_[0]+.47*r,c_[1]-.20*r,c_[0]+.60*r,c_[1]-.07*r),fill=K); d.line((c_[0]+.62*r,c_[1]+.48*r,c_[0]+.90*r,c_[1]+.44*r),fill=K,width=4)
        ca=(30,24,26) if (i%5)!=3 else (170,166,160)
        if mul: L([(c_[0]+.55*r,c_[1]-.98*r),(c_[0]-.1*r,c_[1]-1.12*r),(c_[0]-.95*r,c_[1]-.7*r),(c_[0]-1.12*r,c_[1]+.3*r),(c_[0]-.95*r,c_[1]+1.15*r),(c_[0]-.35*r,c_[1]+1.1*r),(c_[0]-.25*r,c_[1]-.1*r),(c_[0]+.2*r,c_[1]-.62*r)],ca); [(d.ellipse((c_[0]+a*r-13*s,c_[1]+q*r-13*s,c_[0]+a*r+13*s,c_[1]+q*r+13*s),fill=((230,120,70),(240,200,90),(226,220,200))[(i+z)%3],outline=K,width=3)) for z,(a,q) in enumerate(((-.85,-.55),(-.45,-.95),(.05,-1.12)))]
        else: L([(c_[0]+.68*r,c_[1]-.86*r),(c_[0],c_[1]-1.2*r),(c_[0]-1.0*r,c_[1]-.7*r),(c_[0]-1.0*r,c_[1]+.45*r),(c_[0]-.45*r,c_[1]+.4*r),(c_[0]-.15*r,c_[1]-.35*r)],ca); [d.line((c_[0]-.2*r,c_[1]-1.0*r,c_[0]-(.4+.42*z)*r,c_[1]-(2.3-.22*z)*r),fill=((60,130,110),(214,80,60),(226,190,90),(60,130,110))[(z+i)%4],width=int(13*s)) for z in range(2+i%3)]
        d.ellipse((c_[0]-.42*r,c_[1]+.12*r,c_[0]-.10*r,c_[1]+.44*r),fill=(222,176,80),outline=K,width=4)
        if i%4==2: L([(m1[0]-6,m1[1]-.03*h),(m1[0]+6,m1[1]-.03*h),(m1[0]+4,m1[1]-.20*h),(m1[0]-4,m1[1]-.20*h)],(110,140,80),3); [d.ellipse((m1[0]+math.cos(q)*15-10,m1[1]-.23*h+math.sin(q)*15-10,m1[0]+math.cos(q)*15+10,m1[1]-.23*h+math.sin(q)*15+10),fill=(236,150,80),outline=K,width=2) for q in (0,1.26,2.5,3.8,5.0)]
    a=arr(im).copy(); n1=ruido(H,W,60,3); n2=ruido(H,W,8,5); a[...,:3]*=((.82+.36*n1)*(.90+.20*n2))[...,None]; g_=(np.clip((n2-.66)*7,0,1)*.55)[...,None]; a[...,:3]=a[...,:3]*(1-g_)+np.array((.84,.78,.68))*g_; a[...,3]=.6+.4*n2; return a
def chao_roda(W=1500,sem=2):   # o chão polido vermelho: a roda em dois tons e a beirada de flores que os pés comem. 4,6 m de lado
    f=le('astecas-chao.png')
    if f is not None: return f
    R=random.Random(sem); im=Image.new('RGB',(W,W),(150,50,36)); d=ImageDraw.Draw(im); m=W/4.6; C=W/2; K=(58,24,22)
    d.ellipse((C-2.12*m,C-2.12*m,C+2.12*m,C+2.12*m),fill=K); d.ellipse((C-2.06*m,C-2.06*m,C+2.06*m,C+2.06*m),fill=(224,184,120))
    for k in range(26):
        a=k*2*math.pi/26; x,y=C+1.86*m*math.cos(a),C+1.86*m*math.sin(a); q=.155*m
        for z in range(5): b=a+z*1.2566; d.ellipse((x+math.cos(b)*q*.62-q*.44,y+math.sin(b)*q*.62-q*.44,x+math.cos(b)*q*.62+q*.44,y+math.sin(b)*q*.62+q*.44),fill=((206,70,48),(70,116,110),(232,226,206))[k%3],outline=K,width=4)
        d.ellipse((x-q*.3,y-q*.3,x+q*.3,y+q*.3),fill=(236,176,70),outline=K,width=3); a+=math.pi/26; x,y=C+1.86*m*math.cos(a),C+1.86*m*math.sin(a); d.ellipse((x-7,y-7,x+7,y+7),fill=(70,116,110))
    d.ellipse((C-1.66*m,C-1.66*m,C+1.66*m,C+1.66*m),fill=K); d.ellipse((C-1.62*m,C-1.62*m,C+1.62*m,C+1.62*m),fill=(176,66,44)); d.ellipse((C-.92*m,C-.92*m,C+.92*m,C+.92*m),fill=(222,150,92)); d.ellipse((C-.88*m,C-.88*m,C+.88*m,C+.88*m),fill=(162,56,40))
    for k in range(36):
        a=k*2*math.pi/36; p=lambda r,t:(C+r*m*math.cos(a+t),C+r*m*math.sin(a+t)); d.polygon([p(1.60,-.05),p(1.60,.055),p(1.38,.055),p(1.38,.02),p(1.27,.02),p(1.27,-.015),p(1.17,-.015),p(1.17,-.05)],fill=(222,150,92))
    a=arr(im).copy(); n1=ruido(W,W,120,3); n2=ruido(W,W,16,5); y,x=np.mgrid[0:W,0:W]; r=np.hypot(x-C,y-C)/m; pis=np.exp(-((r-1.62)/.33)**2); g_=(np.clip((n2*.6+n1*.5-.50)*5,0,1)*pis*.80)[...,None]; a[...,:3]=a[...,:3]*(1-g_)+np.array((.72,.42,.30))*g_; a[...,:3]*=(.86+.28*n1)[...,None]; a[...,3]=.9; return a
def onda_degrau(W=1300,H=210):   # a faixa de degraus e onda: um friso corrido, a crista de cada onda quebra redonda por cima dos degraus da outra (nunca um gancho de ângulo reto, nunca uma peça solta que se leia como letra)
    Q=4; n=8; w=W*Q/n; h=(H-40)*Q; top=20*Q; y=top+h; im=Image.new('RGB',(W*Q,H*Q),(150,46,34)); K=(36,28,28); m=Image.new('L',(W*Q,H*Q),0); d=ImageDraw.Draw(m); d.rectangle((0,y-h*.15,W*Q,y),fill=255)
    for i in range(-1,n+1):
        x=w*i; q=lambda a,b:(x+a*w,y-b*h)
        bz=[]
        for k in range(25): t=k/24.; bz.append(q((1-t)**2*.46+2*t*(1-t)*.62+t*t*-.02,(1-t)**2*.80+2*t*(1-t)*.16+t*t*.13))
        d.polygon([q(.38,.99),q(.68,.99),q(.68,.78),q(.79,.78),q(.79,.57),q(.90,.57),q(.90,.36),q(1.0,.36),q(1.0,.15),q(1.0,0)]+[q(-.02,0)]+bz[::-1],fill=255)
        for k in range(360):   # a crista: três quartos de volta, afinando
            t=k/359.; a=math.radians(-70-t*172); r=h*(.30-.03*t); e=h*(.135*(1-t)**.75+.006); px,py=x+.345*w+r*math.cos(a)*.98,y-.565*h+r*math.sin(a); d.ellipse((px-e,py-e,px+e,py+e),fill=255)
    g=m.filter(ImageFilter.GaussianBlur(Q*1.0)); fora=m.filter(ImageFilter.GaussianBlur(Q*2.4)).point(lambda v:255 if v>16 else 0).filter(ImageFilter.GaussianBlur(Q*.7)); im.paste(K,(0,0),fora); im.paste((228,218,196),(0,0),g); d=ImageDraw.Draw(im)
    for i in range(-1,n+1):   # a espuma: uma gota ocre em cada degrau de cima
        cx,cy=w*(i+.155),y-h*.70; e=h*.0
        cx,cy=w*(i+.90),y-h*.82; e=h*.075; d.ellipse((cx-e-Q*2.4,cy-e-Q*2.4,cx+e+Q*2.4,cy+e+Q*2.4),fill=K); d.ellipse((cx-e,cy-e,cx+e,cy+e),fill=(212,150,56))
    d.rectangle((0,0,W*Q,14*Q),fill=(228,218,196)); d.rectangle((0,(H-14)*Q,W*Q,H*Q),fill=(206,144,52)); d.rectangle((0,(H-17)*Q,W*Q,(H-14)*Q),fill=K); im=im.resize((W,H),Image.LANCZOS)
    a=arr(im).copy(); n2=ruido(H,W,10,5); n1=ruido(H,W,60,2); g_=(np.clip((n2-.62)*7,0,1)*.6)[...,None]; a[...,:3]=a[...,:3]*(1-g_)+np.array((.80,.74,.66))*g_; a[...,:3]*=(.84+.32*n1)[...,None]; a[...,3]=.6+.4*n2; return a
def degraus(W=660,H=340):   # a faixa dos pilares: serra de degraus, branca de baixo para cima e ocre de cima para baixo, com um caminho vermelho no meio. Sem onda: de perto, uma crista sozinha lê-se como letra
    Q=3; im=Image.new('RGB',(W*Q,H*Q),(150,46,34)); d=ImageDraw.Draw(im); K=(36,28,28); n=2; w=W*Q/n; y0,y1=22*Q,(H-26)*Q; h=y1-y0; N=4
    def serra(cx,base,s,lar,alt,cor):   # s=-1 sobe, s=+1 desce
        P=[]
        for k in range(N): a=lar*(1-k/N); P+=[(cx-a,base+s*alt*k/N),(cx-a,base+s*alt*(k+1)/N)]
        P=P+[(2*cx-x,y) for x,y in P[::-1]]; d.polygon(P,fill=cor); d.line(P+[P[0]],fill=K,width=int(2.6*Q),joint='curve')
    for i in range(-1,n+1):
        serra(w*(i+.5),y1,-1,w*.445,h*.735,(228,218,196)); serra(w*(i+1),y0,1,w*.445,h*.735,(206,144,52))
    d.rectangle((0,0,W*Q,18*Q),fill=(228,218,196)); d.rectangle((0,18*Q,W*Q,21*Q),fill=K); d.rectangle((0,(H-22)*Q,W*Q,H*Q),fill=(228,218,196)); d.rectangle((0,(H-25)*Q,W*Q,(H-22)*Q),fill=K); im=im.resize((W,H),Image.LANCZOS)
    a=arr(im).copy(); n2=ruido(H,W,14,5); n1=ruido(H,W,80,2); g_=(np.clip((n2-.62)*7,0,1)*.6)[...,None]; a[...,:3]=a[...,:3]*(1-g_)+np.array((.80,.74,.66))*g_; a[...,:3]*=(.84+.32*n1)[...,None]; a[...,3]=.6+.4*n2; return a
def pilar(c,x0,x1,y0,y1,z,T):   # pilar grosso de alvenaria caiada, base em talude, a faixa na frente
    P=(228,218,198); b=.13
    B=[(x0-b,y0-b,0),(x1+b,y0-b,0),(x1+b,y1+b,0),(x0-b,y1+b,0)]; U=[(x0,y0,.62),(x1,y0,.62),(x1,y1,.62),(x0,y1,.62)]
    for i in range(4): j=(i+1)%4; c.quad(B[i],B[j],U[j],U[i],P,CAL)
    c.cx(x0,y0,.60,x1,y1,z,P,CAL); c.cx(x0-.05,y0-.05,.60,x1+.05,y1+.05,.70,(214,200,176),CAL); w=x1-x0; c.dec(((x0+x1)/2,y0-.006,1.36),(w/2,0,0),(0,0,.17),T,.05); c.dec((x0-.006,(y0+y1)/2,1.36),(0,-(y1-y0)/2,0),(0,0,.17),T,.05); c.dec((x1+.006,(y0+y1)/2,1.36),(0,(y1-y0)/2,0),(0,0,.17),T,.05)
def tambor(c,x,y,z,aceso=1):   # 0,62 x 1,15: tres pés recortados em degrau, o corpo entalhado, o couro
    R=.31; K=(112,64,40); 
    for i in range(3):
        a0=i*2.094+.52; n=8
        for j in range(n):
            t0,t1=-.62+1.24*j/n,-.62+1.24*(j+1)/n; m=abs((t0+t1)/2)/.62; zz=z+(0 if m<.50 else .13 if m<.76 else .25); a,b=a0+t0,a0+t1; p=lambda q,r,h:(x+r*math.cos(q),y+r*math.sin(q),h)
            for r in (R,R-.05): c.quad(p(a,r,zz),p(b,r,zz),p(b,r,z+.40),p(a,r,z+.40),K,VZ)
            if zz>z+.01: c.quad(p(a,R-.05,zz),p(b,R-.05,zz),p(b,R,zz),p(a,R,zz),K)
    T=tx('tambor',tambor_img); c.malha(lambda a,b:(x+(R+.012*math.sin(b*math.pi))*math.cos(-a*6.2832),y+(R+.012*math.sin(b*math.pi))*math.sin(-a*6.2832),z+.38+.74*b),30,3,T)
    c.co(x,y,z+1.10,R+.012,R+.004,.035,(232,212,176)); c.anel(x,y,z+1.055,.05,R,R+.022,(150,50,36),0,24); [c.el(x+(R+.026)*math.cos(q),y+(R+.026)*math.sin(q),z+1.08,.014,.014,.014,(226,190,110)) for q in [k*.349 for k in range(18)]]
    if aceso:   # o ocote entre os pés: a chama e que desenha os pés no chão
        for q in (0,1.2,2.4): c.mb((x+.13*math.cos(q),y+.13*math.sin(q),z+.03),(x-.05*math.cos(q),y-.05*math.sin(q),z+.12),.022,(150,96,56))
        c.fogo(x,y,z+.05,.05,.20,.9,3,4); c.luz(x,y,z+.17,.022,(8.8,3.7,.95))
def tambor_img(W=1500,H=560):
    im=Image.new('RGB',(W,H),(112,64,40)); al=Image.new('L',(W,H),130); d=ImageDraw.Draw(im); da=ImageDraw.Draw(al); E,L_=(52,28,20),(170,108,64)
    def P(pts,c,h): d.polygon(pts,fill=c); da.polygon(pts,fill=h)
    for y0,y1 in ((0,16),(110,126),(H-126,H-110),(H-16,H)): d.rectangle((0,y0,W,y1),fill=L_); da.rectangle((0,y0,W,y1),fill=235)
    for i in range(20):   # corda torcida em cima e embaixo
        for y in (62,H-62): x=W*(i+.5)/20; P([(x-32,y+34),(x-8,y+34),(x+32,y-34),(x+8,y-34)],L_,225); d.line((x-8,y+34,x+32,y-34),fill=E,width=6); da.line((x-8,y+34,x+32,y-34),fill=20,width=6)
    n=5; m=H/2
    for i in range(n):   # flores grandes entre folhas, entalhadas
        x=W*(i+.5)/n
        for k in range(8): a=k*.7854; P([(x+math.cos(a+t)*r,m+math.sin(a+t)*r) for t,r in ((-.28,46),(-.36,104),(0,142),(.36,104),(.28,46))],L_ if k%2 else (150,92,56),232); d.line((x+math.cos(a)*52,m+math.sin(a)*52,x+math.cos(a)*118,m+math.sin(a)*118),fill=E,width=5); da.line((x+math.cos(a)*52,m+math.sin(a)*52,x+math.cos(a)*118,m+math.sin(a)*118),fill=30,width=5)
        d.ellipse((x-40,m-40,x+40,m+40),fill=E); da.ellipse((x-40,m-40,x+40,m+40),fill=20); d.ellipse((x-28,m-28,x+28,m+28),fill=(214,150,70)); da.ellipse((x-28,m-28,x+28,m+28),fill=245)
        x2=W*i/n
        for s in (-1,1):
            for q in (0,1): P([(x2+a*(1 if q else -1),m+b*s) for a,b in ((0,10),(34,30),(44,78),(16,132),(0,140))],(134,80,50),205)
    n1=ruido(H,W,40,3); a=np.asarray(im,np.float32)*(.80+.40*n1[...,None]); return comalt(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),np.asarray(al.filter(ImageFilter.GaussianBlur(2.2)),np.float32)/255.)
CX,CY=4.75,3.20
def ast(gente_=1,noite=1,cheia=0,visto=0):   # gente_: 1 = a noite de cinco pessoas; 2 = cheia
    c=Cena(); P=(228,218,198); M=1.30
    c.cx(-14,-14,-.3,22,.3,0,(150,140,122),TERRA); c.cx(-14,.3,-.3,.3,16,0,(150,140,122),TERRA); c.cx(7.7,.3,-.3,22,16,0,(150,140,122),TERRA); c.cx(.3,.3,-.3,7.7,7.7,0,(148,52,38),CAL)
    c.dec((CX,CY,.004),(2.3,0,0),(0,2.3,0),tx('chao',chao_roda),0); T=tx('degrau',onda_degrau); T2=tx('degrau3',degraus); FG=tx('gente',faixa_gente)
    # os muros: baixos na rua e à direita; altos na casa
    muro(c,'x',.3,.62,.3,7.7,M,[(3.85,5.65,0,M)],P,CAL); muro(c,'y',.3,.6,.3,7.7,2.5,[],P,CAL); muro(c,'y',7.4,7.7,.3,5.6,M,[],P,CAL); muro(c,'y',7.4,7.7,5.6,7.7,2.6,[],P,CAL); muro(c,'x',7.4,7.7,.3,7.7,2.9,[],P,CAL)
    for a,b in ((.3,3.85),(5.65,7.7)): c.cx(a,.27,M-.10,b,.65,M+.02,(214,200,176),CAL); c.cx(a,.285,0,b,.31,.24,(142,46,34),CAL)
    c.cx(7.37,.62,M-.10,7.73,5.6,M+.02,(214,200,176),CAL)
    # o portão: dois pilares, a verga pesada, o beiral de palha
    pilar(c,3.70,4.25,.18,.78,2.05,T2); pilar(c,5.25,5.80,.18,.78,2.05,T2); c.cx(3.56,.12,2.05,5.94,.84,2.40,P,CAL); c.dec((4.75,.114,2.225),(1.19,0,0),(0,0,.15),T,.05); c.cx(3.50,.06,2.40,6.0,.90,2.46,(214,200,176),CAL)
    pal(c,3.36,6.14,.48,.80,2.44,3.02)
    # a faixa de gente, na altura dos olhos de quem se senta: nas quatro paredes do pátio
    if os.path.exists('tex_gente_p.npy'):   # a fila do pintor: uma pessoa por metro, sempre a andar para o tambor
        FP_=np.load('tex_gente_p.npy').astype(np.float32); HP,WP=FP_.shape[:2]
        def fx(o,U,h,x0,vira=0): w=int(HP*2*max(abs(U[0]),abs(U[1]))/(2*h)); I_=np.concatenate([FP_,FP_],1)[:,x0:x0+w]; c.dec(o,U,(0,0,h),textura(I_[:,::-1] if vira else I_),.0)
        fx((4.05,7.392,1.86),(1.36,0,0),.34,0); fx((7.392,3.05,.87),(0,-1.75,0),.43,1100,1); fx((.608,3.1,1.02),(0,1.65,0),.43,300)
    else:
        def fx(o,U,h=.33): c.dec(o,U,(0,0,h),FG,.05)
        fx((4.05,7.392,1.86),(1.36,0,0),.34); fx((7.392,3.0,.86),(0,-1.65,0),.40); fx((.608,3.1,1.02),(0,1.65,0),.40)
    # a varanda dos velhos à esquerda; a casa ao fundo, com o estrado do tambor
    c.cx(.3,.95,2.36,2.42,5.7,2.42,(96,66,44),TAB); pal(c,.15,2.62,3.3,3.0,2.42,2.62,ao='y'); [c.cx(2.18,y-.10,0,2.38,y+.10,2.36,P,CAL) for y in (1.25,3.35,5.45)]; [c.cx(2.16,y-.12,0,2.40,y+.12,.40,(142,46,34),CAL) for y in (1.25,3.35,5.45)]
    c.cx(2.7,5.55,0,7.4,7.4,.45,(222,208,186),CAL); c.cx(2.7,5.52,.33,7.4,5.56,.45,(142,46,34),CAL); c.cx(4.2,5.25,0,5.3,5.55,.22,(222,208,186),CAL)
    [c.mb((.3,5.9+.36*i,2.72),(7.7,5.9+.36*i,2.72),.06,(110,74,48),tex=VX) for i in range(5)]; pal(c,.1,7.9,6.75,1.25,2.78,3.4); [c.cx(x-.11,5.62,.45,x+.11,5.84,2.70,P,CAL) for x in (2.95,7.1)]
    # o banco de quem escuta, junto do muro da direita
    c.cx(6.98,1.0,0,7.4,5.0,.42,(222,208,186),CAL)
    tambor(c,4.75,6.05,.45,noite); teponaz(c,3.72,6.05)
    # quem serve: a jarra de pulque, a mesa baixa, o fogareiro
    c.cx(.75,5.75,0,2.35,6.15,.72,(222,208,186),CAL); [jarro(c,.98+.42*i,5.95,.72,.13,.30,((184,112,72),(150,60,44),(196,140,96))[i]) for i in range(3)]; c.cx(.62,6.6,0,2.55,7.4,.30,(150,116,78),PALHA); [c.mb((2.62,6.5+.10*i,.0),(2.62,6.5+.10*i,1.7),.028,(150,116,78)) for i in range(9)]
    if noite: tocha(c,2.44,3.35,1.95,.42); tocha(c,7.30,4.9,1.90,.40)
    LI=(234,224,200)
    if gente_:
        g(c,4.75,6.62,(4.75,3),'pe',2,quem='h',nz=.45,tun=(206,96,52),mao=(4.60,6.16,1.62),mao2=(4.94,6.14,1.66),h=1.74); an=lambda i:-1.5708+i*6.2832/9; RD=1.45
        if gente_>1:
            g(c,3.72,6.55,(4.0,3),'chao',3,quem='n',nz=.45,tun=LI,mao=(3.62,6.12,.86),mao2=(3.84,6.12,.86)); QU=range(1,9)
        else: QU=(3,4,6)
        pt=[(CX+RD*math.cos(an(i)),CY+RD*math.sin(an(i))) for i in range(10)]; COR=((196,70,46),LI,(232,180,92),(70,124,118),LI,(196,70,46),(232,180,92),(120,146,98))
        for i in QU:
            x,y=pt[i]; a,b=pt[i-1],pt[(i+1)%9]; ta,tb=(i-1) in QU,((i+1)%9) in QU; q=lambda p,ok:((x+p[0])/2,(y+p[1])/2,1.02) if ok else (x+.34*(p[0]-x),y+.34*(p[1]-y),1.10)
            danca(c,x,y,(CX,CY),i,q(a,ta),q(b,tb),COR[i-1],i%2)
        c.cx(1.20,3.95,.24,1.78,4.55,.30,(150,108,70),TAB); [c.cx(1.26+.40*k,4.02+.40*j,0,1.32+.40*k,4.08+.40*j,.24,(120,84,54)) for k in (0,1) for j in (0,1)]; [copo(c,a,b,.30,(196,120,76)) for a,b in ((1.36,4.10),(1.60,4.36))]
        [g(c,x,y,(1.5,4.25),'chao',i,quem='v',tun=LI) for x,y,i in (((1.50,4.98,1),(.98,4.25,3),(1.50,3.52,2)) if gente_>1 else ((1.50,4.98,1),))]
        g(c,1.55,6.60,(2.4,4),'pe',5,quem='m',tun=LI,longa=1,mao=(1.40,6.15,.98))
        if gente_>1: g(c,7.10,1.9,(5,2.6),'banco',1,tun=LI,nz=-.08); g(c,7.10,2.5,(5,2.9),'banco',4,tun=(70,124,118),nz=-.08); g(c,7.10,3.9,(5,3.2),'banco',3,tun=(196,70,46),nz=-.08); g(c,4.35,7.14,(5.0,7.0),'chao',0,quem='m',nz=.45,tun=(150,120,90)); g(c,5.12,7.14,(4.4,7.0),'chao',4,quem='h',nz=.45,tun=(110,84,70))
    return c
def pal(c,x0,x1,m,l,z0,z1,ao='x'):   # um beiral de palha: duas águas grossas, a ponta aparada
    PL=(190,152,92)
    if ao=='x':
        for s in (-1,1):
            for i in range(5): t0,t1=i/5,(i+1.18)/5; y0,y1=m+s*l*(1-t0),m+s*l*(1-t1); za,zb=z0+(z1-z0)*t0,z0+(z1-z0)*t1; c.quad((x0,y0,za+.10),(x1,y0,za+.10),(x1,y1,zb+.10),(x0,y1,zb+.10),tuple(v*(.86+.05*i) for v in PL),PALHA); c.quad((x0,y0,za-.05),(x1,y0,za-.05),(x1,y0,za+.10),(x0,y0,za+.10),(150,116,70),PALHA); c.quad((x0,y0,za-.05),(x1,y0,za-.05),(x1,y1,zb-.05),(x0,y1,zb-.05),(120,92,58),PALHA)
        c.mb((x0,m,z1+.12),(x1,m,z1+.12),.10,(160,124,74),tex=PALHA)
    else:
        for i in range(4): t0,t1=i/4,(i+1.15)/4; xa,xb=x1+(x0-x1)*t0,x1+(x0-x1)*t1; za,zb=z0+(z1-z0)*t0,z0+(z1-z0)*t1; a,b=m-l+.55,m+l-.55; c.quad((xa,a,za+.10),(xa,b,za+.10),(xb,b,zb+.10),(xb,a,zb+.10),tuple(v*(.88+.05*i) for v in PL),PALHA); c.quad((xa,a,za-.04),(xa,b,za-.04),(xa,b,za+.10),(xa,a,za+.10),(150,116,70),PALHA); c.quad((xa,a,za-.04),(xa,b,za-.04),(xb,b,zb-.04),(xb,a,zb-.04),(120,92,58),PALHA)
def teponaz(c,x,y):   # o tambor deitado, de duas línguas
    c.mb((x-.27,y,.70),(x+.27,y,.70),.105,(130,80,48),tex=VX); [c.mb((x+q,y,.45),(x+q,y,.62),.035,(96,60,40)) for q in (-.2,.2)]; c.cx(x-.17,y-.02,.80,x+.17,y+.02,.812,(40,24,18))
