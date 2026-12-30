from figT import *
XPn,XCn,YCn=.78,7.42,2.70; DU_,DV=4.65,.50     # a porta: 1,0 m, com o meio em u 4,65
def sN(x): return max(0.,min(1.,(XCn-x)/(XCn-XPn)))
def meiaN(x): s=sN(x); return 1.95*max(0,1-s**2.7)**.8+.03
def bordaN(x): s=sN(x); return 1.97-1.93*s**4.6
def quilhaN(x): s=sN(x); return 3.90-3.72*s**6.2
def ponto(x,a,l,e=0.):   # a: 0 na borda, 1 na quilha; e: para fora
    def P(x,a):
        t=a*math.pi/2; k=max(0,(a-.72)/.28); w=math.cos(t)**.74*(1-.30*k*k*(3-2*k)); return np.array((x,YCn+l*(meiaN(x)*w+.055*min(1,k*1.0)),bordaN(x)+(quilhaN(x)-bordaN(x))*math.sin(t)**.94))
    p=P(x,a)
    if not e: return p
    da=P(x,min(1,a+.02))-P(x,max(0,a-.02)); dx=P(min(XCn,x+.03),a)-P(max(XPn+.01,x-.03),a); n=np.cross(dx,da); n=n/(np.linalg.norm(n)+1e-9); n=n if n@np.array((0,l,.35))>0 else -n
    return p+n*e
FUROSn=[2.05,2.72,3.39,4.06,4.73,5.40,6.07]
NAn=12
def furo_img(cor,aberto=1,R=random.Random(5)):   # o pedaço de tábua com o furo de remo, redondo, a beira gasta
    w,h=256,150; n=ruido(h,w,40,int(cor[0]))[...,None]; v=ruido(h,w,90,3)
    y,x=np.mgrid[0:h,0:w]; g=.80+.30*ruido(h,w*1,26,7)[...,None]; a=np.zeros((h,w,4),np.float32); a[...,:3]=np.array(cor,np.float32)/255*g; r=np.hypot((x-w/2)/ (w/.50),(y-h/2)/(h/.293)); a[...,3]=.9; a[r<.078,3]=0.; b=(r>=.078)&(r<.098); a[b,:3]*=.55
    return a
def navio(c,tom_=1.0,abre=(),brea=(2,),luzes=(0,4),dentro=1,fora=1,clara=(7,3)):
    R=random.Random(11); xs=[XPn+.015+(XCn-XPn-.015)*(i/20)**.86 for i in range(21)]; E=.034
    for l in (-1,1):
        for j in range(NAn):
            a0,a1=j/NAn,(j+1)/NAn; f=.82+.36*R.random(); base=[(96,72,52),(84,64,48),(106,80,56),(78,60,46)][R.randrange(4)]; co=tuple(v*f*tom_ for v in base); su=max(.42,1-.055*j); ci=tuple(v*su*(.9+.2*R.random()) for v in (142,102,66))
            seg=[(xs[i],xs[i+1]) for i in range(20)]
            if j==1 and l<0:
                seg=[]; p=xs[0]
                for k,h_ in enumerate(FUROSn): seg.append((p,h_-.25)); seg.append((h_-.25,h_+.25,k)); p=h_+.25
                seg.append((p,XCn)); s2=[]
                for q in seg:
                    if len(q)==3: s2.append(q); continue
                    n=max(1,int((q[1]-q[0])/.5)); s2+=[(q[0]+(q[1]-q[0])*i/n,q[0]+(q[1]-q[0])*(i+1)/n) for i in range(n)]
                seg=s2
            for q in seg:
                p0,p1=q[0],q[1]; A,B,C_,D_=ponto(p0,a0,l,E),ponto(p1,a0,l,E),ponto(p1,a1,l,.004),ponto(p0,a1,l,.004); A2,B2=ponto(p0,a0,l,.002),ponto(p1,a0,l,.002); cc=co
                if (j,int(p0*1.0))==clara and l<0: cc=(170,128,84)
                if len(q)==3:
                    k=q[2]; im=furo_img(cc); im2=furo_img(ci)
                    c.dec((A+B+C_+D_)/4,((B-A)+(C_-D_))/4*1.01,((D_-A)+(C_-B))/4*1.03,textura(im),0); I=[ponto(p0,a0,l,-.02),ponto(p1,a0,l,-.02),ponto(p1,a1,l,-.045),ponto(p0,a1,l,-.045)]; c.dec(sum(I)/4,((I[1]-I[0])+(I[2]-I[3]))/4*1.01,((I[3]-I[0])+(I[2]-I[1]))/4*1.03,textura(im2),0)
                    m=(A+B+C_+D_)/4; o=ponto((p0+p1)/2,(a0+a1)/2,l,.05)
                    if k in brea: c.el(*(ponto((p0+p1)/2,(a0+a1)/2,l,.012)),.082,.026,.080,(20,17,16))
                    else: c.el(o[0]+.16,o[1]-.004,o[2]+.055,.076,.014,.076,(150,112,72),TABY)
                    if k in luzes: i_=ponto((p0+p1)/2,(a0+a1)/2,l,-.06); c.el(i_[0],i_[1],i_[2]-.030,.026,.026,.020,(120,110,98)); c.el(i_[0],i_[1]-.0,i_[2]+.018,.013,.013,.030,(0,0,0),0,(16,8.0,2.2)); c.luz(i_[0],i_[1]-.02,i_[2]+.03,.01,(.42,.20,.06))
                    c.quad(A2,B2,B,A,(30,23,18)); continue
                c.quad(A,B,C_,D_,cc,VX); c.quad(A2,B2,B,A,(26,20,16)); c.quad(ponto(p0,a0,l,-.02),ponto(p1,a0,l,-.02),ponto(p1,a1,l,-.045),ponto(p0,a1,l,-.045),ci,VX); c.quad(ponto(p0,a1,l,-.045),ponto(p1,a1,l,-.045),ponto(p1,a1,l,-.02),ponto(p0,a1,l,-.02),(40,28,20))
            if l<0 or 1:
                n=int((XCn-XPn-.3)/.235)
                for i in range(n): x=XPn+.35+.235*i; o=ponto(x,a0+.030,l,E+.002); c.el(*o,.015,.015,.015,(150,140,126) if l<0 else (90,80,70))
        # a tábua da cinta, a viga da borda (o lado de dentro leva o entalhe), as cavernas
        for x in (1.35,2.15,2.95,3.75,4.55,5.35,6.15,6.95):
            pt=[ponto(x,i/10*.985,l,-.075) for i in range(11)]
            for i in range(10): c.mb(pt[i],pt[i+1],.058,(122,86,56) if i<7 else (86,62,42),.055,VX)
    kp=[(x,quilhaN(x)) for x in xs]; kk=(82,62,46)     # a quilha, saliente no lombo, e a roda de proa que toca o chão
    kp=[(XPn-.16,.0)]+[(XPn-.08,.16)]+kp
    for i in range(len(kp)-1):
        (x0,z0),(x1,z1)=kp[i],kp[i+1]; d=np.array((x1-x0,z1-z0)); d=d/np.linalg.norm(d); n=np.array((-d[1],d[0])); w=.075; h=.20; g=lambda x,z,s,t:(x+n[0]*t,YCn+s*w,z+n[1]*t)
        for s in (-1,1): c.quad(g(x0,z0,s,-.06),g(x1,z1,s,-.06),g(x1,z1,s,h),g(x0,z0,s,h),kk,VX)
        c.quad(g(x0,z0,-1,h),g(x1,z1,-1,h),g(x1,z1,1,h),g(x0,z0,1,h),(100,78,56),VX); c.quad(g(x0,z0,-1,-.06),g(x1,z1,-1,-.06),g(x1,z1,1,-.06),g(x0,z0,1,-.06),kk,VX)
    # a popa serrada: as pontas das tábuas, a última caverna à vista, breu no corte, a empena de tábua em pé recolhida meio palmo
    for l in (-1,1):
        for j in range(NAn):
            a0,a1=j/NAn,(j+1)/NAn; A,B,C_,D_=ponto(XCn,a0,l,E),ponto(XCn,a1,l,.004),ponto(XCn,a1,l,-.045),ponto(XCn,a0,l,-.02); o=np.array((.012,0,0)); c.quad(A+o,B+o,C_+o,D_+o,(24,19,17))
        pt=[ponto(XCn-.02,i/12*.985,l,-.105) for i in range(13)]; [c.mb(pt[i],pt[i+1],.066,(132,94,60),.066,VZ) for i in range(12)]
    for i in range(20):
        y=YCn-1.86+3.72*(i+.5)/20; q=abs(y-YCn)/1.96; h=1.97+(3.86-1.97)*(1-q**2.7)**.62; c.cx(XCn-.16,y-.090,0,XCn-.10,y+.090,h-.05,[(118,86,58),(98,72,50),(132,98,64),(108,80,54)][(i*7)%4],VZ)
def fecha_popa(c): c.cx(XCn-.14,4.44,0,7.53,4.60,2.42,(112,82,56),VZ)
def bicho_img(w=4600,h=240):   # enquanto a folha do pintor não chega: um corpo comprido com escamas de faca
    b=le('norte-bicho-viga.png') if os.path.exists(FOL+'norte-bicho-viga.png') else None
    if b is not None: return b
    im=Image.new('RGB',(w,h),(134,92,58)); al=Image.new('L',(w,h),110); d=ImageDraw.Draw(im); da=ImageDraw.Draw(al); R=random.Random(2)
    top=lambda x: 34+16*math.sin(x/190); bot=lambda x: h-34+16*math.sin(x/190)
    d.polygon([(x,top(x)) for x in range(0,w+1,8)]+[(x,bot(x)) for x in range(w,-1,-8)],fill=(158,110,68)); da.polygon([(x,top(x)) for x in range(0,w+1,8)]+[(x,bot(x)) for x in range(w,-1,-8)],fill=220)
    for f in (top,bot):
        for q,cor,al_ in ((0,(48,32,22),20),(14*(1 if f is top else -1),(70,46,30),60)): d.line([(x,f(x)+q) for x in range(0,w+1,8)],fill=cor,width=7); da.line([(x,f(x)+q) for x in range(0,w+1,8)],fill=al_,width=7)
    for i in range(0,w,58):
        for r in range(3):
            x=i+(29 if r%2 else 0); y=top(x)+48+r*44; s=24; k=(36,25,18) if R.random()<.18 else (64,42,28)
            d.arc((x-s,y-s,x+s,y+s),200,340+20,fill=k,width=8); da.arc((x-s,y-s,x+s,y+s),200,360,fill=20,width=8)
    n=ruido(h,w,50,3)[...,None]; a=np.asarray(im,np.float32)*(.80+.40*n); return comalt(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),np.asarray(al.filter(ImageFilter.GaussianBlur(2)),np.float32)/255.)
def viga(c,l=-1,cauda=1):   # a viga da borda: secao 0,24 de alto por 0,17; três faces entalhadas (fora, embaixo, dentro)
    x0,x1=XPn+.10,XCn; n=26; X=[x0+(x1-x0)*i/n for i in range(n+1)]; H_=.24; B=.17
    ax=[np.array((x,YCn+l*(meiaN(x)-.015),bordaN(x)-.02)) for x in X]
    for i in range(n):
        p,q=ax[i],ax[i+1]; t=(q-p)/np.linalg.norm(q-p); f=np.cross(t,(0,0,1.)); f=f/np.linalg.norm(f); f=f if f[1]*l>0 else -f; u=np.cross(f,t); u=u if u[2]>0 else -u
        P=lambda o,a,b:o+f*a+u*b
        c.quad(P(p,B/2,-H_/2),P(q,B/2,-H_/2),P(q,B/2,H_/2),P(p,B/2,H_/2),(120,84,54),VX); c.quad(P(p,-B/2,-H_/2),P(q,-B/2,-H_/2),P(q,-B/2,H_/2),P(p,-B/2,H_/2),(140,98,62),VX); c.quad(P(p,B/2,-H_/2),P(q,B/2,-H_/2),P(q,-B/2,-H_/2),P(p,-B/2,-H_/2),(146,102,64),VX); c.quad(P(p,B/2,H_/2),P(q,B/2,H_/2),P(q,-B/2,H_/2),P(p,-B/2,H_/2),(110,78,50),VX)
    return ax,H_,B
def tira_bicho():   # a folha do pintor: três pedaços que, um depois do outro, são a viga inteira (6,60 m por 0,24; popa à esquerda, proa à direita)
    f=FOL+'norte-bicho.png'
    if not os.path.exists(f): return bicho_img()[:,::-1]
    im=Image.open(f).convert('RGB'); k=im.width/4096.; S=[im.crop((int(116*k),int(y*k),int(3980*k),int((y+422)*k))) for y in (361,867,1373)]; w,h=S[0].size; o=Image.new('RGB',(3*w,h)); [o.paste(s,(i*w,0)) for i,s in enumerate(S)]
    a=arr(o.resize((5796,211),Image.LANCZOS)).copy(); a[...,:3]=np.clip(a[...,:3]*1.18,0,1); return a
def talha(c,ax,H_,B):   # as três faces entalhadas da viga da rua: a boca na proa, a cauda no batente direito; 1:1 da popa até a porta, um pouco esticada dali para a proa
    im=tira_bicho(); W_=im.shape[1]; P=ax[::-1]; s=[0.]; up=[]; fo=[]
    for i in range(1,len(P)): s.append(s[-1]+float(np.linalg.norm(P[i]-P[i-1])))
    T=s[-1]; q=lambda v:(v/6.6 if v<2.95 else (2.95+(v-2.95)*(6.6-2.95)/(T-2.95))/6.6)*(W_-1)
    for i in range(len(P)):
        a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)]; t=(b-a)/np.linalg.norm(b-a); f=np.cross(t,(0,0,1.)); f=f/np.linalg.norm(f); f=f if f[1]<0 else -f; u=np.cross(f,t); u=u if u[2]>0 else -u; up.append(u); fo.append(f)
    for i in range(len(P)-1):
        t=textura(im[:,int(q(s[i])):max(int(q(s[i]))+4,int(q(s[i+1]))+1)]); p0,p1=P[i],P[i+1]; f=(fo[i]+fo[i+1])/2; u=(up[i]+up[i+1])/2
        for m,U,l in ((-f*(B/2+.004),u,H_),(f*(B/2+.004),u,H_),(-u*(H_/2+.004),-f,B)): c.dec((p0+p1)/2+m,(p1-p0)/2*1.004,U*l*.5,t,0)
def turfas(c):   # o lombo de turfa: segue a curva do casco na rua; leivas inclinadas; capim em cima e no pé
    T=turfa(); H,W=T.shape[:2]; R=random.Random(8); face=lambda x: YCn-(meiaN(x)+.26); fundo=lambda x: YCn-(meiaN(x)+.02)
    alto=lambda x: max(.10,bordaN(x)-.16)
    for a,b in ((XPn-.05,DU_-DV-.02),(DU_+DV+.02,7.60)):
        n=max(2,int((b-a)/.42)); xs=[a+(b-a)*i/n for i in range(n+1)]
        for i in range(n):
            x0,x1=xs[i],xs[i+1]; h=(alto(x0)+alto(x1))/2; hh=min(H,int(h/1.0*H)) if h<1 else H; u0=int((x0*560)%(W-300)); im=np.concatenate([T,T[::-1]],0)[-int(h*H):,u0:u0+int((x1-x0)*560)]
            p0,p1=np.array((x0,face(x0),0.)),np.array((x1,face(x1),0.)); c.dec((p0+p1)/2+np.array((0,0,h/2)),(p1-p0)/2*1.01,(0,.0,h/2),textura(im),.06); f0,f1=(x0,fundo(x0)+.1,h),(x1,fundo(x1)+.1,h); c.quad((x0,face(x0),h),(x1,face(x1),h),f1,f0,(74,76,42),TURFA)
        for k in range(int((b-a)/.012)):
            x=a+(b-a)*R.random(); y=face(x)+.02+.16*R.random()**2; z=alto(x)-.01; l=.07+.15*R.random(); v=.8+.5*R.random(); c.mb((x,y,z-.02),(x+.07*(R.random()-.5),y-.05-.05*R.random(),z+l*.75),.0062,(92*v,96*v,46*v),.002)
        for k in range(int((b-a)/.02)):
            x=a+(b-a)*R.random(); y=face(x)-.01-.10*R.random(); l=.08+.16*R.random(); v=.7+.5*R.random(); c.mb((x,y,0),(x+.08*(R.random()-.5),y-.04,l),.0065,(88*v,94*v,46*v),.002)
    for s,x in ((-1,DU_-DV),(1,DU_+DV)):   # os topos da turfa na passagem da porta
        y0,y1=face(x),fundo(x)-.02; im=T[:, 200:200+int(.42*560)]; h=alto(x); hh=np.concatenate([T,T[::-1]],0)[-int(h*H):,300:300+230]; c.dec((x+s*.02,(y0+y1)/2,h/2),(0,(y1-y0)/2*(-s),0),(0,0,h/2),textura(hh),.05)
def forro(c):   # o lado de dentro da parede da rua: tábua em pé, da borda ao chão
    R=random.Random(3); x=XPn+.12
    while x<XCn-.1:
        w=.17+.07*R.random(); x1=min(XCn,x+w)
        if not (x1>DU_-DV-.02 and x<DU_+DV+.02):
            y0,y1=YCn-meiaN(x)+.05,YCn-meiaN(x1)+.05; f=.8+.35*R.random(); h=bordaN((x+x1)/2)-.10
            if h>.1: c.quad((x,y0,0),(x1-.008,y1,0),(x1-.008,y1,h),(x,y0,h),tuple(v*f for v in (112,80,52)),VZ)
        x=x1
def nortec(gente_=2,dois=0,luz_=1,brea=(2,),luzes=(0,4),fora=1,vizinhos=0,tom_=1.0,bolsa=1,fogo_=1.0,furos=1):
    c=Cena(); R=random.Random(5)
    c.cx(-14,-14,-.3,22,10,0,(92,80,62),TERRA); c.cx(.44,.60,0,7.50,7.60,.006,(92,74,56),TERRA)
    fecha_popa(c); navio(c,tom_,brea=brea,luzes=luzes if luz_ else ()); ax,H_,B=viga(c,-1); talha(c,ax,H_,B); viga(c,1); turfas(c); forro(c)
    # a passagem da porta: batentes de tábua, soleira gasta
    yb=YCn-meiaN(DU_)
    for s in (-1,1): c.cx(DU_+s*DV-.045+(s*.045),yb-.26,0,DU_+s*DV+.045+(s*.045),yb+.02,1.84,(126,88,56),VZ)
    c.cx(DU_-DV,yb-.26,0,DU_+DV,yb+.16,.05,(120,92,66),TAB)
    # atrás do casco: a turfa e o telhado baixo, os esteios
    TU=(94,96,60)
    for i in range(18): t=i/17; c.mb((.5,4.55+3.0*t,2.34-.50*t),(7.55,4.55+3.0*t,2.34-.50*t),.10,(70,54,40),tex=TAB)
    c.cx(.3,7.55,0,7.7,7.72,1.95,TU,TURFA); c.cx(.3,3.7,0,.46,7.7,2.2,TU,TURFA); c.cx(7.40,4.55,0,7.52,7.7,2.4,(112,82,56),TABY)
    for i in range(10): c.cx(.3,4.5+.33*i,2.30-.055*i,7.7,4.5+.33*(i+1)+.02,2.52-.055*i,TU,TURFA)
    for k in range(12): xa=.3+.19*k; ya=YCn+meiaN(xa+.1)+.05 if xa>XPn else 3.7; c.cx(xa,ya,0,xa+.195,4.75,2.1-.3*max(0,1.2-xa),TU,TURFA)
    for x in (2.6,3.9,5.2,6.5): c.cx(x-.07,YCn+meiaN(x)+.02,0,x+.07,YCn+meiaN(x)+.16,bordaN(x)-.10,(118,82,54),VZ)
    # o fogo comprido em dois trechos: chama no da popa, brasa no da proa; as pedras chatas servem de tampo
    y0,y1=2.90,3.30; c.cx(2.75,y0,0,5.22,y1,.05,(52,46,42),PEDRA)
    for i in range(8): x=2.72+.314*i; f=.86+.28*R.random(); [c.cx(x+.01,y-.075,0,x+.325,y+.075,.24+.03*R.random(),tuple(v*f for v in (138,132,122)),PEDRA) for y in (y0-.07,y1+.07)]
    for x in (2.68,5.26): c.cx(x-.07,y0-.05,0,x+.07,y1+.05,.22,(130,124,116),PEDRA)
    brasa(c,3.45,3.10,.07,.50,.11,.55 if luz_ else .12); 
    if luz_:
        c.toras(4.95,3.10,.05,.22,5); [c.mb((4.45+.24*i,3.02+.05*(i%2),.10),(4.80+.24*i,3.18-.04*(i%2),.20),.045,(78,54,38),tex=VX) for i in range(3)]
        for x,p,h,s in ((4.64,1.5,.26,3),(4.86,2.6,.40,2),(5.08,1.9,.31,5)): c.fogo(x,3.10,.12,.13,h,p*fogo_,8,s)
    else: c.toras(4.9,3.10,.05,.22,4)
    # os bancos: dois de três no fundo (o buraco entre o primeiro e o último), um de dois do lado de cá, o da proa
    M=(128,90,58)
    def banco(x0,y0,x1,y1,h=.44):
        c.cx(x0,y0,h-.055,x1,y1,h,M,VX if x1-x0>y1-y0 else VY)
        for q in ((x0+.12,x1-.12) if x1-x0>y1-y0 else (y0+.12,y1-.12)): c.cx(*((q-.03,y0+.03,0,q+.03,y1-.03,h-.05) if x1-x0>y1-y0 else (x0+.03,q-.03,0,x1-.03,q+.03,h-.05)),(104,74,50),VZ)
    banco(2.58,3.82,4.22,4.16); banco(4.33,3.82,6.05,4.16); banco(2.92,2.14,3.92,2.42); banco(1.42,2.20,1.74,3.20,.42)
    # a popa: a mesa do jogo (tampo de barril 0,60 x 0,60), quatro cepos, a lamparina de pedra; o chão de tábua do convés, para bater o pé
    tx,ty=6.52,1.90; c.co(tx,ty,0,.23,.25,.62,(128,92,60),VZ); [c.anel(tx,ty,z,.035,.235,.262,(96,70,48)) for z in (.10,.46)]; c.cx(tx-.30,ty-.30,.62,tx+.30,ty+.30,.675,(156,112,70),VX)
    for a,b in ((6.02,1.90),(7.02,1.90),(6.52,2.40),(6.52,1.40)): c.co(a,b,0,.155,.165,.42,(122,88,58),VZ)
    if luz_: lamp(c,tx+.18,ty+.16,.675,.62,(120,116,108))
    for i in range(7): c.cx(3.98+.236*i,.99,.006,3.98+.236*i+.228,2.68,.036,tuple(v*(.86+.24*R.random()) for v in (150,110,72)),VY)
    # a venda sobre barris, atrás; a cama no canto escuro, com a cortina de lã
    c.cx(5.1,5.20,.80,7.20,5.60,.87,(146,106,68),VX); [c.co(x,5.40,0,.24,.26,.80,(120,86,56),VZ) for x in (5.42,6.88)]; [c.co(x,6.95,.1,.30,.30,.75,(112,80,54),VZ) for x in (5.4,6.1,6.8)]
    if luz_: lamp(c,5.95,5.32,.87,.62,(120,118,110))
    c.cx(.62,6.55,0,2.57,7.50,.36,(104,76,52),TAB); c.cx(.70,6.6,.36,2.5,7.45,.44,(96,84,70),PANO); [c.mb((2.66,6.50+.09*i,1.62),(2.66+.03*(i%2),6.50+.09*i,.30),.050,(92,46,38),.060,PANO) for i in range(11)]
    if gente_: povo_norte(c,gente_,dois)
    return c
def lira2(c,x,y,i=3,ro=(4.6,.5)):
    hx=g(c,x,y,ro,'banco',i,nz=-.05,tun=(136,74,50),calca=(92,82,70),mao=(x-.10,y-.40,1.02),mao2=(x-.30,y-.30,.92)); a=(x-.24,y-.36); k=(196,142,86)
    c.cy(a[0],a[1],.64,.22,.05,.30,-.35,k,VZ); [c.mb((a[0]+.085*s*.95,a[1]-.035*s,.92),(a[0]+.10*s*.95,a[1]-.04*s,1.26),.018,k,.016) for s in (-1,1)]
    c.mb((a[0]-.13,a[1]+.05,1.26),(a[0]+.13,a[1]-.05,1.26),.020,k); [c.mb((a[0]+.022*q,a[1]-.008*q-.03,.74),(a[0]+.022*q,a[1]-.008*q-.03,1.25),.003,(236,226,196)) for q in (-3,-1,1,3)]
def povo_norte(c,q=2,dois=0):
    CA=(92,82,70)
    L=[(2.85,5,(3.6,2.6)),(3.40,3,(2.95,3.7)),(3.95,0,(5.0,2.4)),(5.15,6,(4.4,2.9))] if q>1 else [(3.95,3,(5.0,2.9)),(5.15,6,(4.2,2.8))]
    for x,i,p in L:
        hk=dict(mao=(3.82,3.62,1.22),mao2=(3.92,3.72,1.10)) if x==3.95 and q>1 and not dois else (dict(mao=(x-.10,3.62,1.10)) if i%2 else {})
        g(c,x,4.00,p,'banco',i,nz=-.04+.02*(i%3),manto=(96,84,72) if i%2 else None,calca=CA,**hk)
        if i%2: c.co(x-.10,3.60,1.06,.030,.036,.10,(150,110,72))
    if q>1 and not dois:
        ch=[(3.965,3.82,1.135),(3.93,3.70,1.19),(3.86,3.60,1.27),(3.77,3.54,1.37),(3.67,3.52,1.49),(3.58,3.53,1.62),(3.52,3.56,1.75)]; [c.mb(ch[k],ch[k+1],.047-.0062*k,(226,210,170),.041-.0062*k) for k in range(6)]; c.mb(ch[0],(3.96,3.80,1.145),.050,(206,156,70))
    if q>1:
        for x,i in ((3.15,7),(3.68,1)): g(c,x,2.27,(x+.45,3.6),'banco',i,nz=-.04,manto=(84,72,60),calca=CA)
        for a,b,i in ((6.02,1.90,4),(7.02,1.90,2),(6.52,2.40,6)): g(c,a,b,(6.52,1.90),'banco',i,nz=-.06,calca=CA,mao=(6.52+(a-6.52)*.42,1.90+(b-1.90)*.42,.74))
        g(c,7.04,2.70,(6.52,1.90),'pe',1,calca=CA,manto=(110,64,46))
    lira2(c,5.75,4.00); g(c,5.75,6.05,(5.2,3.5),'pe',5,quem='m',longa=1,tun=(70,88,116),mao=(5.6,5.45,1.0),cab=(168,120,70))
    g(c,1.58,2.44,(2.05,2.95),'banco',4,quem='h',nz=-.08,calca=CA,manto=(86,72,58),tun=(120,66,48),olha=(2.2,2.75),mao=(1.86,2.70,.80)); g(c,1.58,2.96,(2.05,2.45),'banco',0,quem='m',nz=-.08,calca=CA,tun=(96,104,92),olha=(4.6,3.6) if dois else (2.1,2.7),mao=(1.90,2.66,.78),cab=(176,128,72))
    [c.co(1.86+.10*k,2.46+.44*k,.0,.09,.10,.30,(118,84,56),VZ) for k in (0,)]; c.co(1.62,2.70,.42,.030,.036,.10,(150,110,72))
