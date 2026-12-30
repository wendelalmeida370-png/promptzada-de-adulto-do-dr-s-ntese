from figT import *
X,Y,F=4.0,4.35,-1.0; RI=3.10; RB=.80; ZT=2.62; ZP=.05   # centro, chao, raio de dentro, raio da boca, alto do ombro, onde a parede vira ombro
def perfil(e=0.):   # do chao a boca: (r,z) por comprimento de arco; e: para fora
    P=[(RI+.05*math.sin(math.pi*i/8),F+(ZP-F)*i/8) for i in range(8)]+[(RB+(RI-RB)*max(0,math.cos(t))**.72,ZP+(ZT-ZP)*math.sin(t)**.86) for t in [math.pi/2*i/22 for i in range(23)]]
    if e:
        Q=[]
        for i,(r,z) in enumerate(P):
            a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)]; d=(b[0]-a[0],b[1]-a[1]); l=math.hypot(*d) or 1; Q.append((r+d[1]/l*e,z-d[0]/l*e))
        P=Q
    s=[0]
    for i in range(1,len(P)): s.append(s[-1]+math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]))
    return P,s
PI_,SI=perfil(); PO,SO=perfil(.17); LI_,LO=SI[-1],SO[-1]
def em(P,s,b):   # b de 0 (chao) a 1 (boca)
    q=b*s[-1]; i=1
    while i<len(s)-1 and s[i]<q: i+=1
    k=(q-s[i-1])/(s[i]-s[i-1]); return P[i-1][0]+(P[i][0]-P[i-1][0])*k,P[i-1][1]+(P[i][1]-P[i-1][1])*k
def SUP(P,s): return lambda a,b:(lambda q:(X+q[0]*math.cos(a*2*math.pi),Y+q[0]*math.sin(a*2*math.pi),q[1]))(em(P,s,b))
ZA=1.50   # o alto do arco da garganta
def arco(a,P,s,W,H):   # abre o arco da porta no canal alfa
    for j in range(H):
        r,z=em(P,s,1-(j+.5)/H)
        if z>ZA+.1: continue
        w=.50 if z<ZA-.5 else math.sqrt(max(0,.25-(z-(ZA-.5))**2)); k=w/r/(2*math.pi)*W; m=.75*W; a[j,int(m-k):int(m+k)+1,3]=0
BR=[(k*45+22.5) for k in range(8)]
def polvo_folha(W=3600,H=1240):   # a folha do pintor (vista de baixo, em círculo) aberta em volta do jarro: a corre em volta, a altura vai da boca (0) ao chão
    im=le('primeiras-polvo.png')
    if im is None: return None
    h,w=im.shape[:2]; cx=cy=w/2; Rf=w/2; al=np.arange(W)/W*2*math.pi; s=(np.arange(H)+.5)/H*LI_; SB=LI_-.98; r0,r1=.158,.940   # s: metros desde a boca; SB: as costas de quem se senta
    fi=al+math.radians(200); q=np.minimum(r0+(r1-r0)*s/SB,.972)*Rf*(1530/1536.)
    px=cx+q[:,None]*np.cos(fi)[None,:]; py=cy+q[:,None]*np.sin(fi)[None,:]
    x0=np.clip(px.astype(int),0,w-2); y0=np.clip(py.astype(int),0,h-2); fx=(px-x0)[...,None]; fy=(py-y0)[...,None]
    a=(im[y0,x0]*(1-fx)*(1-fy)+im[y0,x0+1]*fx*(1-fy)+im[y0+1,x0]*(1-fx)*fy+im[y0+1,x0+1]*fx*fy).astype(np.float32)
    # a luz que a folha já traz sai: divide-se pelo barro claro em volta; o barro volta com a cor da casa
    lu=a[...,:3].max(2); p=Image.fromarray(np.uint8(np.clip(lu*255,0,255))).resize((W//24,H//24),Image.BOX).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BICUBIC); L=np.clip(np.asarray(p,np.float32)/255.,.12,1)
    c_=a[...,:3]/L[...,None]; barro=np.array((.94,.76,.46)); cor=np.array((212,176,132))/255.; o=np.clip(c_/barro*cor,0,1.0)
    n=ruido(H,W,70,2); n2=ruido(H,W,18,9,2); sm=s[:,None]; ful=np.clip(1-(sm-.1)/1.5,0,1)**1.5
    k=np.clip((sm-SB-.02)/.10,0,1)[...,None]; o=o*(1-k)+cor*.96*k   # por baixo das costas: barro liso
    o=o*((.84+.32*n)*(.95+.10*n2)*(1-.40*ful))[...,None]; b=np.ones((H,W,4),np.float32); b[...,:3]=np.clip(o,0,1); b[...,3]=.55+.45*np.clip(n*.6+n2*.5,0,1); arco(b,PI_,SI,W,H); return b
def polvo(W=2400,H=1100,sem=3):
    b=polvo_folha()
    if b is not None: return b
    R=random.Random(sem); im=Image.new('RGB',(W,H),(206,170,128)); d=ImageDraw.Draw(im); AZ=(32,40,58)
    def bola(a,s,rm,cor):   # a em graus, s: metros desde a boca, rm: raio em metros
        b=1-s/LI_; r,_=em(PI_,SI,max(0,min(1,b))); x=(a%360)/360*W; y=s/LI_*H; rx=rm/(2*math.pi*r)*W; ry=rm/LI_*H; d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=cor)
        if x<rx+2: d.ellipse((x+W-rx,y-ry,x+W+rx,y+ry),fill=cor)
        if x>W-rx-2: d.ellipse((x-W-rx,y-ry,x-W+rx,y+ry),fill=cor)
    m2g=lambda s,m:(lambda r:math.degrees(m/r))(em(PI_,SI,max(0,min(1,1-s/LI_)))[0])
    # o corpo: um anel gordo em volta da boca, com dois olhos do lado de quem entra
    for i in range(720): bola(i*.5,.28+.07*math.sin(math.radians(i*.5*8)),.30,AZ)
    SB=LI_-1.02   # onde o braço acaba: na altura das costas de quem se senta
    for k,a0 in enumerate(BR):
        P_=[]; n=230; fx=(-1)**k; ph=R.random()*6
        for i in range(n):
            t=i/(n-1); s=.40+(SB-.62)*t; o=(.16+.34*t)*math.sin(t*8.2+ph)*fx*.72; P_.append((a0+m2g(s,o),s,.170*(1-t)**.75+.042))
        # a ponta enrolada
        a_,s_,_=P_[-1]; q0=.21
        for i in range(120):
            t=i/119; th=-math.pi/2+fx*t*7.4; q=q0*(1-t)**.8; cx=q0*0; P_.append((a_+m2g(s_,(math.cos(th)*q)*1.0+0),s_+q0+math.sin(th)*q,.042*(1-.62*t)))
        gasto=k in(4,1)
        for a,s,r in P_: bola(a,s,r,AZ)
        for i in range(0,n,1):
            a,s,r=P_[i]
            if i%6==0 and r>.05: a2,s2,_=P_[min(i+1,len(P_)-1)]; bola(a+m2g(s,r*.52*fx),s,r*.36,(214,196,158)); bola(a+m2g(s,r*.52*fx),s,r*.16,AZ); bola(a-m2g(s,r*.42*fx),s+.02,r*.20,(214,196,158))
        for i in range(0,n,2): a,s,r=P_[i]; bola(a-m2g(s,r*.86*fx),s,.010,(206,170,128)) if r>.05 else 0
    for sg in (-1,1):
        a=90+sg*27; bola(a,.60,.30,AZ); bola(a,.62,.215,(228,212,178)); bola(a+sg*-3,.65,.120,(20,22,28)); bola(a+sg*-6,.60,.034,(236,226,200)); [bola(a+m2g(.62,.25*math.cos(q*.35)),.62+.25*math.sin(q*.35),.014,(228,212,178)) for q in range(18)]
    # entre os braços, algas e conchinhas; em baixo, a faixa de ondas atrás das costas
    for k in range(8):
        a=k*45; s=2.0+.5*R.random()
        for j in range(5): bola(a+m2g(s,.09*(j-2)),s+.03*abs(j-2)*3,.045-.006*abs(j-2),(150,120,84))
    im=im.filter(ImageFilter.GaussianBlur(1.0)); a=arr(im).copy(); n=ruido(H,W,70,2); n2=ruido(H,W,18,9,2); f=(.80+.40*n)*(.94+.12*n2)
    # o gasto de encosto: a tinta some onde as costas batem
    gy=np.linspace(0,1,H)[:,None]; cost=np.exp(-((gy-(1-1.02/LI_))/.045)**2); ax=np.linspace(0,360,W)[None,:]
    for k,q in ((4,.85),(1,.85),(0,.3),(2,.35),(3,.4),(5,.4),(6,.3),(7,.3)): dd=np.abs((ax-BR[k]+180)%360-180); g_=cost*np.exp(-(dd/9.)**2)*q; g_=np.clip(g_*(.5+n2*1.0),0,1)[...,None]; a[...,:3]=a[...,:3]*(1-g_)+np.array((.80,.66,.50))*g_
    ful=np.clip(1-(gy*LI_-.1)/1.5,0,1)**1.5; a[...,:3]*=(f*(1-.42*ful))[...,None]; a[...,3]=.55+.45*np.clip(n*.6+n2*.5,0,1); arco(a,PI_,SI,W,H); return a
def ombro(W=2000,H=700):   # por fora: barro alisado, faixas azul-negras, ondas e triângulos, junto ao pescoço
    im=Image.new('RGB',(W,H),(198,152,108)); d=ImageDraw.Draw(im); K=(40,40,50); y=lambda s:s/LO*H
    def fai(s0,s1,c=K): d.rectangle((0,y(s0),W,y(s1)),fill=c)
    fai(.06,.12); fai(.17,.20); n=40
    for i in range(n): x0=W*i/n; x1=W*(i+1)/n; d.polygon([(x0,y(.30)),(x1,y(.30)),((x0+x1)/2,y(.62))],fill=K if i%2 else (150,70,48))
    fai(.68,.71); fai(.76,.80); n=26
    for i in range(n):   # a onda que corre, em caracol
        x0=W*i/n; w=W/n; pts=[]
        for j in range(40): t=j/39; pts.append((x0+w*t,y(1.20)-(y(1.20)-y(.92))*(.5-.5*math.cos(t*math.pi*2))**1.4))
        d.line(pts,fill=K,width=9); [d.ellipse((x0+w*.5+math.cos(q)*w*.13*(1-j/30)-4,y(1.02)+math.sin(q)*13*(1-j/30)-4,x0+w*.5+math.cos(q)*w*.13*(1-j/30)+4,y(1.02)+math.sin(q)*13*(1-j/30)+4),fill=K) for j,q in ((j,-1.6+j*.32) for j in range(24))]
    fai(1.28,1.32); fai(1.37,1.41)
    a=arr(im).copy(); n=ruido(H,W,60,4); n2=ruido(H,W,12,8); a[...,:3]*=((.78+.44*n)*(.88+.24*n2))[...,None]; g_=np.clip((n2-.62)*5,0,1)[...,None]*.6; a[...,:3]=a[...,:3]*(1-g_)+np.array((.74,.58,.42))*g_; a[...,3]=.55+.45*n2; arco(a,PO,SO,W,H); return a
def faixa_muro(W=2600,H=230):   # a faixa pintada do muro da rua: ondas azul-negras sobre cal amarela, entre dois filetes ocres
    im=Image.new('RGB',(W,H),(216,190,146)); d=ImageDraw.Draw(im); K=(38,42,58); d.rectangle((0,0,W,20),fill=(150,72,48)); d.rectangle((0,H-20,W,H),fill=(150,72,48)); n=17
    for i in range(n):
        x0=W*i/n; w=W/n; p=[(x0+w*t,H-34-(H-86)*math.sin(t*math.pi/1.0*.5)**1.3) for t in [j/30 for j in range(25)]]; d.line(p,fill=K,width=17,joint='curve'); cx,cy=x0+w*.86,58
        q=[(cx+math.cos(a)*(34-6.2*a/1.57),cy+30+math.sin(a)*(30-5.4*a/1.57)) for a in [-1.57+j*.16 for j in range(52)]]; d.line(q,fill=K,width=11,joint='curve'); d.polygon([(x0,H-34),(x0+w,H-34),(x0+w*.62,H-60)],fill=K)
    a=arr(im).copy(); n=ruido(H,W,50,5); n2=ruido(H,W,9,6); a[...,:3]*=((.80+.40*n)*(.86+.28*n2))[...,None]; g_=np.clip((n2-.60)*6,0,1)[...,None]*.7; a[...,:3]=a[...,:3]*(1-g_)+np.array((.70,.54,.38))*g_; a[...,3]=.55+.45*n2; return a
def tijolo(W=1600,H=480,sem=2,cor=(188,146,102)):   # tijolo cru, fiadas desiguais: 3,2 m por 0,96
    R=random.Random(sem); im=Image.new('RGB',(W,H),(140,106,74)); d=ImageDraw.Draw(im); al=Image.new('L',(W,H),70); da=ImageDraw.Draw(al); y=0; k=0
    while y<H:
        h=44+R.randrange(10); x=-R.randrange(120)
        while x<W: w=120+R.randrange(60); f=.86+.28*R.random(); e=[(x+4+R.random()*3,y+4+R.random()*3),(x+w-3,y+3+R.random()*3),(x+w-4,y+h-3),(x+3,y+h-4+R.random()*3)]; d.polygon(e,fill=tuple(int(v*f) for v in cor)); da.polygon(e,fill=215); x+=w
        y+=h; k+=1
    n=ruido(H,W,40,3); a=np.asarray(im,np.float32)*(.78+.44*n[...,None]); return comalt(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),np.asarray(al.filter(ImageFilter.GaussianBlur(2.5)),np.float32)/255.)
_c={}
def tx(nome,f):   # imagens guardadas no disco: a segunda vez não custa
    p='tex_%s.npy'%nome; a=None
    if nome in _c: return textura(_c[nome])
    if os.path.exists(p): a=np.load(p).astype(np.float32)
    else: a=f(); np.save(p,a.astype(np.float16))
    _c[nome]=a; return textura(a)
PA=(196,154,110)
def prim(gente_=2,luz_=1,viz=0):
    c=Cena(); R=random.Random(4); TC=(172,140,104)
    # a rua; o chão alto do lote em volta do jarro, atrás do muro
    c.cx(-14,-14,-.3,22,.28,0,(166,138,104),TERRA); c.cx(-14,.28,-.3,.15,16,0,(166,138,104),TERRA); c.cx(7.85,.28,-.3,22,16,0,(166,138,104),TERRA); c.cx(.15,7.9,-.3,7.85,16,0,(166,138,104),TERRA)
    for i in range(31):
        xa=.15+7.7*i/31; xb=xa+7.7/31+.002; dx=min(abs(xa-X),abs(xb-X)) if not xa<X<xb else 0; q=math.sqrt(max(0,3.22**2-dx*dx)); 
        for (a_,b_) in ((.28,Y-q),(Y+q,7.9)):
            if a_<1 and xb>X-.52 and xa<X+.52: continue
            c.cx(xa,a_,-.3,xb,max(a_+.01,b_),.0,TC,TERRA)
    # o jarro: por dentro e por fora
    A,B=tx('polvo',polvo),tx('ombro',ombro); c.malha(SUP(PI_,SI),60,24,A); c.malha(SUP(PO,SO),60,24,B)
    # o pescoço e o lábio virado
    n=40; pes=[(RB,ZT),(RB-.05,ZT+.22),(RB-.03,ZT+.46),(RB+.10,ZT+.62),(RB+.30,ZT+.70),(RB+.36,ZT+.80),(RB+.24,ZT+.86),(RB+.02,ZT+.80)]; pf=[(r+.15,z) for r,z in pes[:3]]+[(RB+.24,ZT+.55),(RB+.38,ZT+.66)]
    for L_,cor in ((pes,(204,160,116)),(pf,(196,150,106))):
        for i in range(len(L_)-1):
            (r0,z0),(r1,z1)=L_[i],L_[i+1]
            for j in range(n): a,b=j*2*math.pi/n,(j+1)*2*math.pi/n; c.quad((X+r0*math.cos(a),Y+r0*math.sin(a),z0),(X+r0*math.cos(b),Y+r0*math.sin(b),z0),(X+r1*math.cos(b),Y+r1*math.sin(b),z1),(X+r1*math.cos(a),Y+r1*math.sin(a),z1),cor if not(L_ is pf and i==1) else (44,42,50),ADOBE)
    # a tampa de esteira, de pé na vara
    c.mb((X+1.15,Y+.2,ZT-.1),(X+1.30,Y+.2,ZT+1.55),.035,(120,84,54)); ax=np.array((X+.95,Y+.2,ZT+1.22)); un=np.array((.62,0,.785)); vn=np.array((0,1.,0)); wn=np.cross(un,vn)
    for i in range(9): r0=1.06*i/9; [c.mb(tuple(ax+un*math.cos(a)*(r0+.06)+vn*math.sin(a)*(r0+.06)),tuple(ax+un*math.cos(a+.33)*(r0+.06)+vn*math.sin(a+.33)*(r0+.06)),.062,(206,168,100) if (i+j)%2 else (172,132,74)) for j,a in enumerate([q*.3307 for q in range(19)])]
    # a garganta: cinco degraus entre dois muros baixos; o miolo do arco
    for i in range(5): c.cx(X-.5,.28+.30*i,-1.3,X+.5,.28+.30*(i+1) if i<4 else 1.95,-.20*(i+1),(178,144,106),TERRA); c.cx(X-.5,.28+.30*i,-.20*(i+1)-.0,X+.5,.33+.30*i,-.20*(i+1)+.006,(214,186,142),CAL)
    for s in (-1,1): c.cx(X+s*.50-(.16 if s<0 else 0),.28,-1.3,X+s*.50+(.16 if s>0 else 0),1.42,-.01 if 0 else .12,(190,150,108),ADOBE)
    n=16
    for i in range(n):
        t0,t1=math.pi*i/n,math.pi*(i+1)/n; p=lambda t,y:(X+.5*math.cos(t),y,ZA-.5+.5*math.sin(t)); y0=1.02+.20*math.sin((t0+t1)/2)*1.0; y1=y0+.30; c.quad(p(t0,y0),p(t1,y0),p(t1,y1),p(t0,y1),(206,166,122),ADOBE)
        o=lambda t,y,r:(X+r*math.cos(t),y,ZA-.5+r*math.sin(t)); c.quad(o(t0,y0-.07,.5),o(t1,y0-.07,.5),o(t1,y0-.02,.66),o(t0,y0-.02,.66),(44,44,54) if i%2 else (206,176,128),CAL)
    for s in (-1,1): c.quad((X+s*.5,1.02,-1.2),(X+s*.5,1.36,-1.2),(X+s*.5,1.36,ZA-.5),(X+s*.5,1.02,ZA-.5),(206,166,122),ADOBE); c.quad((X+s*.5,.98,-1.2),(X+s*.66,.99,-1.2),(X+s*.66,.99,ZA-.5),(X+s*.5,.98,ZA-.5),(206,176,128),CAL)
    # o muro da rua: tijolo cru, a faixa pintada, a capa de barro arredondada
    T=tx('tij',tijolo); M=tx('fmuro',faixa_muro); h=1.32
    for a,b in ((.15,X-.50),(X+.50,7.85)):
        c.cx(a,.30,-.1,b,.62,h-.01,PA,ADOBE); L=b-a; k=max(1,round(L/1.68))
        for i in range(k): x0,x1=a+L*i/k,a+L*(i+1)/k; c.p.append([5,T,(x0+x1)/2,.297,h/2-.02,(x1-x0)/2,0,0,0,0,h/2,.05,0,0,0,0,0])
        c.dec(((a+b)/2,.290,.94),(L/2,0,0),(0,0,.155),M,.04); [c.mb((a+(b-a)*i/10+.02,.46,h),(a+(b-a)*(i+1)/10-.02,.46,h+.012*(i%2)),.185,(190,148,104),tex=ADOBE) for i in range(10)]
    for x in (.15,7.69): c.cx(x,.6,-.1,x+.16,7.9,h,PA,ADOBE)
    # o banco de volta: do lado esquerdo da garganta ao direito
    for i in range(46):
        a=math.radians(-90+24+i*(312/45)); mx,my=X+2.80*math.cos(a),Y+2.80*math.sin(a); c.cy(mx,my,F,.27,.21,.42,a,(200,160,116),ADOBE); c.cy(X+2.62*math.cos(a),Y+2.62*math.sin(a),F+.42,.42,.21,.03,a,[(150,84,60),(176,140,96),(120,96,84)][i//5%3],PANO)
    for i in range(9):
        a=math.radians(-66+i*5.2); mx,my=X+2.80*math.cos(a),Y+2.80*math.sin(a); c.cy(mx,my,F,.29,.16,.80,a,(206,166,122),ADOBE)
    [copo(c,X+2.66*math.cos(math.radians(q)),Y+2.66*math.sin(math.radians(q)),F+.80,(196,130,86)) for q in (-60,-55,-50)]; jarro(c,X+2.78*math.cos(-.70),Y+2.78*math.sin(-.70),F+.80,.13,.36,(188,120,80)); jarro(c,X+2.80*math.cos(-.58),Y+2.80*math.sin(-.58),F+.80,.10,.28,(206,150,104))
    c.cx(X-3.2,Y-3.2,F-.02,X+3.2,Y+3.2,F,(166,130,94),TERRA)
    # o rasto da roda no chão, um anel batido
    c.anel(X,Y,F,.006,1.62,2.18,(192,156,116),TERRA,30)
    jarra(c); 
    if luz_: zl=.95; c.mb((X,Y,zl+.1),(X,Y,ZT+.6),.010,(150,120,80)); c.el(X,Y,zl+.02,.090,.090,.034,(150,92,60)); [c.el(X+.05*math.cos(q),Y+.05*math.sin(q),zl+.080,.016,.016,.042,(0,0,0),0,(16,8.0,2.2)) for q in (0,2.1,4.2)]; c.luz(X,Y,zl-.02,.03,(5.4,2.55,.80)); lamp(c,1.10,Y+.55,F+.72,.45); c.co(1.10,Y+.55,F+.42,.09,.12,.30,(176,130,90))
    if gente_: povo_prim(c,gente_)
    return c
def jarra(c,x=X,y=Y,k=1.0):   # o jarro da cerveja, com o polvo pequeno na barriga
    c.anel(x,y,F,.10,.22*k,.40*k,(150,110,78),PEDRA,12); c.el(x,y,F+.42*k,.43*k,.43*k,.38*k,(214,160,112)); c.co(x,y,F+.70*k,.30*k,.26*k,.10*k,(214,160,112)); c.anel(x,y,F+.80*k,.05*k,.24*k,.31*k,(204,148,102),0,18); c.co(x,y,F+.79*k,.24*k,.24*k,.01,(140,104,60))
    pj=lambda fi,te,o=.0:(x+(.43*k+o)*math.cos(te)*math.cos(fi),y+(.43*k+o)*math.cos(te)*math.sin(fi),F+.42*k+(.38*k+o)*math.sin(te)); TP=(34,42,60)
    if k<.8: return
    for f0 in (-1.571,):
        c.el(*pj(f0,.62,-.02),.078,.050,.085,TP); c.el(*pj(f0,.40,-.03),.055,.05,.05,TP); [c.el(*pj(f0+q,.40,.022),.017,.012,.017,(236,214,176)) for q in (-.07,.07)]
        for j in range(8):
            q=(j-3.5)/3.5; sg=1 if q>0 else -1; ant=None; m=abs(q)
            for i in range(15):
                t=i/14; fi=f0+sg*(.05+.10*m)+sg*t*(.10+1.02*m)+.10*math.sin(t*8+j)*t; te=.34-(1.05-.62*m)*t+.12*math.sin(t*7+j*1.3)*t+(.55*m*max(0,t-.72)/.28 if m>.3 else 0)
                p=pj(fi,te,.004); (c.mb(ant,p,.021*(1-.62*t)+.004,TP,.021*(1-.62*min(1,t+.06))+.004) if ant else 0); ant=p
LIN=[(230,226,214),(150,54,40),(76,88,64),(214,210,198),(72,84,116),(58,96,98)]; CNA=(222,196,126)
def noc(a,r): return X+r*math.cos(math.radians(a)),Y+r*math.sin(math.radians(a))
DOIS=[(206,2.60),(220,2.60)]   # os dois, na ponta do banco, à esquerda de quem desce
def povo_prim(c,q=2):
    for a in (30,-30,-90,210,150): x,y=noc(a,1.16); c.co(x,y,F,.17,.19,.34,(150,112,76))
    x,y=noc(-90,1.16); c.mb((X+.05,Y-.10,F+.70),(X+.10,Y-.80,F+1.08),.012,CNA)   # o canudo vago, virado para a porta
    for a,i in ((30,0),(-30,1),(210,3),(150,2)) if q>1 else ((-30,1),(150,2)):
        x,y=noc(a,1.16); vx,vy=noc(a+7,.74); g(c,x,y,(X,Y),'banco',i,nz=F-.12,tun=LIN[i],mao=(vx,vy,F+.95)); c.mb((*noc(a,.10),F+.72),(*noc(a,.95),F+1.05),.012,CNA)
    # a lira da casa, debaixo do pescoço, de frente para quem desce
    x,y=noc(90,1.20); c.cx(x-.3,y-.2,F,x+.3,y+.25,F+.46,(196,154,110),ADOBE); g(c,x,y,(X,Y-2),'banco',5,nz=F-.02,tun=(172,48,38),mao=(x-.02,y-.36,F+1.10),mao2=(x-.26,y-.30,F+1.02)); lx,ly=x-.16,y-.36; k_=(206,150,84)
    c.cx(lx-.17,ly-.06,F+.66,lx+.17,ly+.06,F+.92,k_,VX); c.mb((lx-.15,ly,F+.92),(lx-.23,ly,F+1.42),.020,k_,.016); c.mb((lx+.15,ly,F+.92),(lx+.17,ly,F+1.34),.020,k_,.016); c.mb((lx-.27,ly,F+1.42),(lx+.22,ly,F+1.33),.018,k_); [c.mb((lx-.10+.05*i,ly-.05,F+.78),(lx-.15+.07*i,ly-.02,F+1.40),.0032,(238,228,196)) for i in range(5)]; c.el(lx-.20,ly,F+.80,.05,.05,.07,k_)
    # os dois, com o jarro pequeno entre eles, os canudos parados
    for (a,r),i,qm,t,ol in ((DOIS[0],2,'h',(70,88,120),(X-.2,Y-1.3)),(DOIS[1],0,'m',(228,214,184),noc(207,2.5))):
        x,y=noc(a,r); w,z=noc(213,1.6); g(c,x,y,(w,z),'banco',i,quem=qm,nz=F-.06,tun=t,longa=1,olha=ol,manto=(150,64,46) if qm=='h' else None,cinto=(150,64,46))
    w,z=noc(213,2.02); jarra(c,w,z,.55); [c.mb((w,z,F+.36),(*noc(213+o,2.24),F+.80),.010,CNA) for o in (-9,9)]
    if q>1:
        for a,i in ((2,1),(17,3),(330,5),(62,0),(118,4)): x,y=noc(a,2.64); g(c,x,y,(X,Y-.4),'banco',i,nz=F-.06,tun=LIN[(i+2)%6],longa=i%2)
    x,y=noc(-48,2.05); g(c,x,y,(X-.6,Y),'pe',5,nz=F,tun=(64,88,108),longa=1,mao=(x-.25,y+.25,F+1.0)); jarro(c,x-.28,y+.30,F+.92,.10,.24,(196,140,96))
