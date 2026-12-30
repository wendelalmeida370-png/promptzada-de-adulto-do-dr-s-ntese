# o que as seis casas novas têm em comum: fitas de imagem, turfa, letreiro nenhum; quadros pintados por código
import os,cenaG
from casasG import *
from PIL import Image,ImageDraw,ImageFilter
FOL='/tmp/claude-0/s/343347154028/scratchpad/onda-t/folhas/'
def fita(c,img,pts,ups,larg,rel=0.0,fora=(0,0,0)):
    # img: matriz h,w,4; pts: o eixo da fita (lista de pontos), ups: o vetor 'para cima' (unitário) em cada ponto; larg: largura (metros) ou lista
    n=len(pts)-1; L=[math.dist(pts[i],pts[i+1]) for i in range(n)]; T=sum(L); H,W=img.shape[:2]; a=0
    for i in range(n):
        x0,x1=int(round(W*a/T)),int(round(W*(a+L[i])/T)); a+=L[i]
        if x1-x0<2: continue
        t=textura(img[:,x0:x1]); p,q=np.array(pts[i],float),np.array(pts[i+1],float); u=(np.array(ups[i],float)+np.array(ups[i+1],float))/2; u/=np.linalg.norm(u); l=(larg if not hasattr(larg,'__len__') else (larg[i]+larg[i+1])/2)
        c.dec((p+q)/2,(q-p)/2*1.004,u*l/2,t,rel)
def le(nome,w=None):   # uma folha do pintor, se já existe
    f=FOL+nome
    if not os.path.exists(f): return None
    im=Image.open(f).convert('RGBA'); im=im if not w else im.resize((w,int(im.height*w/im.width)),Image.LANCZOS); return np.asarray(im,np.float32)/255.
def arr(im): return np.asarray(im.convert('RGBA'),np.float32)/255.
def comalt(rgb,alt):   # junta a cor (PIL) e a altura (matriz 0..1) no canal alfa (0,5..1): relevo sem furo
    a=arr(rgb); a[...,3]=.52+.48*np.clip(alt,0,1); return a
def ruido(h,w,esc,sem=1,oit=4):
    r=np.random.RandomState(sem); o=np.zeros((h,w),np.float32); amp=1; tot=0
    for k in range(oit):
        e=max(1,esc/2**k); a=r.rand(int(h/e)+3,int(w/e)+3).astype(np.float32); im=Image.fromarray(a).resize((int((a.shape[1])*e),int((a.shape[0])*e)),Image.BICUBIC); o+=np.asarray(im)[:h,:w]*amp; tot+=amp; amp*=.55
    return o/tot
def turfa(w=1400,h=560,sem=4):   # leivas inclinadas, em espinha, com o capim nas juntas: 2,5 m por 1,0 m
    R=random.Random(sem); im=Image.new('RGB',(w,h),(38,30,24)); d=ImageDraw.Draw(im); al=Image.new('L',(w,h),60); da=ImageDraw.Draw(al); fh=80
    for k in range(h//fh+2):
        y1=h-k*fh; y0=y1-fh; s=1 if k%2 else -1; x=-120
        while x<w+120:
            lw=46+R.randrange(20); f=.78+.44*R.random(); cor=[(74,70,42),(66,58,40),(82,80,46),(60,50,36)][R.randrange(4)]; cc=tuple(int(v*f) for v in cor); sh=62*s
            q=[(x+3,y1-3),(x+lw-3,y1-3),(x+lw-3+sh,y0+3),(x+3+sh,y0+3)]; d.polygon(q,fill=cc); da.polygon(q,fill=170+R.randrange(60)); x+=lw
        for g_ in range(w//5):
            a=R.random()*w; l=8+R.random()*26; v=(98+R.randrange(50),104+R.randrange(46),44+R.randrange(26)); b=(a+R.uniform(-9,9),y0+l*R.uniform(.5,1)); d.line((a,y0+4,*b),fill=v,width=2); da.line((a,y0+4,*b),fill=250,width=2)
    n=ruido(h,w,60,2)[...,None]; a=np.asarray(im,np.float32)*(.72+.56*n); a=np.clip(a,0,255).astype(np.uint8)
    return comalt(Image.fromarray(a),np.asarray(al.filter(ImageFilter.GaussianBlur(1.6)),np.float32)/255.)
# ------------------------------------------------ gente com rosto: olhos, nariz, boca, barba ou trança (todos adultos, todos vestidos)
from casasG import g as g0
def g(c,x,y,para,pose='banco',i=0,quem=None,inc=0.,**k):
    # quem: 'h' homem de barba, 'm' mulher de trança, 'v' velho grisalho, 'n' sem barba; inc: quanto a cabeça se vira para outro ponto (olhar)
    olha=k.pop('olha',None); hh=k.setdefault('h',1.60+.045*((i*7)%5)); quem=quem or ('m','h','n','m','h','v','m','h')[i%8]
    if quem=='v': k['cab']=(188,184,176)
    cab=k.get('cab',CAB_[i%4]); pele=k.get('pele',PELE_[i%5]); k['cab']=cab; k['pele']=pele
    r_=g0(c,x,y,para,pose,i,**k); yaw=math.atan2(para[0]-x,para[1]-y); s=hh/1.68; nz=k.get('nz',0); zc=0 if pose=='pe' else ((.50 if pose=='banco' else .13)-.92)
    cx_,cy_=x+math.sin(yaw)*.025*s,y+math.cos(yaw)*.025*s; zz=nz+(1.60+zc)*s
    if olha: yaw=math.atan2(olha[0]-x,olha[1]-y)
    f=(math.sin(yaw),math.cos(yaw)); r=(f[1],-f[0]); Q=lambda a,b,z:(cx_+(r[0]*a+f[0]*(b-.025))*s,cy_+(r[1]*a+f[1]*(b-.025))*s,zz+(z-1.60)*s); esc=tuple(v*.45 for v in pele)
    for q in (-1,1):
        c.el(*Q(.033*q,.0985,1.617),.0125*s,.0125*s,.0066*s,(214,202,184)); c.el(*Q(.034*q,.1075,1.617),.0070*s,.0065*s,.0066*s,(34,26,22)); c.mb(Q(.014*q,.109,1.640),Q(.052*q,.090,1.641),.0062*s,cab,.0045*s); c.el(*Q(.082*q,.012,1.600),.010*s,.018*s,.027*s,pele)
    c.mb(Q(0,.108,1.622),Q(0,.128,1.582),.0105*s,pele,.0150*s); c.mb(Q(-.021,.103,1.548),Q(.021,.103,1.548),.0060*s,(134,66,56) if quem!='h' else esc,.0060*s); c.el(*Q(0,.062,1.522),.052*s,.046*s,.036*s,pele)
    if quem in('h','v'): c.el(*Q(0,.058,1.522),.068*s,.054*s,.058*s,cab); c.mb(Q(-.026,.106,1.562),Q(.026,.106,1.562),.0095*s,cab); (c.el(*Q(0,.050,1.470),.040*s,.036*s,.055*s,cab) if i%2 or quem=='v' else 0)
    if quem=='m':
        c.el(*Q(0,-.045,1.60),.094*s,.075*s,.120*s,cab); [c.mb(Q(.080*q,.020,1.585),Q(.088*q,.055,1.44),.020*s,cab,.021*s) for q in (-1,1)]
        for q in (-1,1): [c.el(*Q(.090*q,.062+.006*(j%2),1.42-.040*j),.019*s,.019*s,.024*s,cab) for j in range(5)]; c.el(*Q(.090*q,.066,1.215),.020*s,.020*s,.012*s,(176,60,44))
    return r_
def fecho(nome,sai=None,me=.12,comp=.95,exp=1.62,sat=1.0,chave=.135,brilho=.9,cor=None,gama=1.0,origem='fin/',sombra=None,limpa_=0):
    im=np.load(origem+nome+'.npy').astype(np.float32)
    if limpa_:   # tira o chuvisco do traçado: só onde um ponto foge dos vizinhos; as bordas ficam
        from scipy import ndimage as nd
        for q in range(limpa_):
            m=np.stack([nd.median_filter(im[...,k],3) for k in range(3)],-1); l=np.log(im.sum(-1)+1e-3); lm=np.log(m.sum(-1)+1e-3); w=np.clip((np.abs(l-lm)-.05)/.18,0,1)[...,None]; im=im*(1-w)+m*w
    if cor is not None: im=im*np.array(cor,np.float32)
    o=cenaG.tom(im,exp=exp,brilho=brilho,sat=sat,comp=comp,chave=chave,me=me)
    if sombra is not None: l=(o@np.array([.3,.59,.11]))[...,None]; w=np.clip(1-l/.34,0,1)**1.4; o=np.clip(o*(1-w*.5)+w*.5*np.array(sombra)*(l+.05)*2,0,1)
    o=Image.fromarray((np.clip(o,0,1)**gama*255+.5).astype(np.uint8)); o.save((sai or origem+nome)+'.png' if not (sai or '').endswith('.png') else sai); return o
def folha(nomes,sai='fin/x.jpg',col=2,w=520,h=292):
    L=[n for n in nomes if os.path.exists(n if n.endswith('.png') else 'fin/%s.png'%n)]; o=Image.new('RGB',(col*w,((len(L)+col-1)//col)*h))
    for k,n in enumerate(L): o.paste(Image.open(n if n.endswith('.png') else 'fin/%s.png'%n).convert('RGB').resize((w-3,h-3),Image.LANCZOS),((k%col)*w,(k//col)*h))
    o.save(sai,quality=90)

def telha(c,x0,x1,p0,p1,passo=.31,r=.082,cor=(172,96,66),filas=5,sem=4):   # telhado de canal e capa, de verdade: do beiral (p0) à cumeeira (p1)
    R=random.Random(sem); n=max(1,round((x1-x0)/passo)); y0,z0=p0; y1,z1=p1; c.quad((x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1),tuple(v*.62 for v in cor)); c.quad((x0,y0,z0-.05),(x1,y0,z0-.05),(x1,y0,z0),(x0,y0,z0),tuple(v*.55 for v in cor))
    for i in range(n):
        x=x0+(i+.5)*(x1-x0)/n+R.uniform(-.008,.008)
        for j in range(filas):
            f_=.80+.34*R.random(); k=tuple(v*f_ for v in cor); a,b=j/filas-(.0 if j==0 else .025),(j+1)/filas+.02; P=[]
            for t,s,l in ((a,1.0,.016),(b,.84,.0)): P.append([(x+r*s*math.cos(q),y0+(y1-y0)*t,z0+(z1-z0)*t+l+r*s*.92*math.sin(q)) for q in [math.pi*m/7 for m in range(8)]])
            for m in range(7): c.quad(P[0][m],P[0][m+1],P[1][m+1],P[1][m],k)
            if j==0:
                for m in range(7): c.tri(P[0][m],P[0][m+1],(x,y0,z0),(34,20,14))
            else:
                for m in range(7): c.quad(P[0][m],P[0][m+1],(P[0][m+1][0],P[0][m+1][1],P[0][m+1][2]-.018),(P[0][m][0],P[0][m][1],P[0][m][2]-.018),tuple(v*.5 for v in k))
