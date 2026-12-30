import math
def sun(t):
    T0,T1=-.015,.735; u=(t-T0)/(T1-T0)
    if u<=0 or u>=1: return None
    alt=.96*math.sin(math.pi*u)**1.3; az=math.pi*u; v=(math.cos(az)*math.cos(alt),math.sin(alt),.45*math.cos(alt)+.2); l=math.hypot(*v)
    return tuple(x/l for x in v)       # x leste, y alto, z sul
H=lambda t:6+(t-.02)/.71*13
def hm(h): m=int(round(h*60)); return '%dh%02d'%(m//60,m%60)
if __name__=='__main__':
    from plantas import PL
    for p in PL:
        if not p.alvo: continue
        u0,v0,w,d,n=p.alvo; zt=getattr(p,'alvoz',0); ab=[]
        for q in range(0,1420):
            t=q*.0005+.02; s=sun(t)
            if not s: continue
            ex=s[0]/s[1]; ez=s[2]/s[1]
            if p.boca:
                u,v,r=p.boca[0]; Ho=p.alto-zt; c=.15
                off=math.hypot(ex,ez)*c; 
                if off>2*r-.05: continue
                x=u-ex*(Ho+c/2); y=v-ez*(Ho+c/2); rr=r*(1-off/(2*r))
            elif hasattr(p,'fresta'):
                u,v,fw,fd,fh=p.fresta; x=u-ex*(fh-zt); y=v-ez*(fh-zt); rr=.25
                top=3.4; vs=max(q[2]-.0 for q in p.sal if 'guarda' in q[0]) # a empena do sul
                if v-0+ (top-fh)*ez*0 <0: continue
                if vs-(top-fh)*ez < v: continue
            else:
                ju,jv,o,jw,k=p.jan[0]; hz=1.7+.30; dist=0 # centro do vao, face de fora
                k_=hz/s[1]; x=ju-s[0]*k_; y=jv+.0-s[2]*k_+.0; rr=.25
            if x+rr*.6>u0 and x-rr*.6<u0+w and y+rr*.6>v0 and y-rr*.6<v0+d: ab.append((H(t),x,y))
        if ab:
            m=min(ab,key=lambda a:abs(a[1]-u0-w/2)+abs(a[2]-v0-d/2)); du=(ab[-1][0]-ab[0][0])/13*.71*740
            print(f"{p.id:5s} {n:24s} de {hm(ab[0][0])} a {hm(ab[-1][0])} ({du:.0f} s do corpo); no meio às {hm(m[0])}: ({m[1]:.2f}; {m[2]:.2f}) alvo ({u0+w/2:.2f}; {v0+d/2:.2f})")
        else: print(p.id,n,'NUNCA')
    # a agua do CR12: o raio que bate na agua e volta: agua a h abaixo da borda, boca r .45
    for hh in (.3,.45,.6,.9,3.2):
        n=0; al=[]
        for q in range(0,1420):
            t=q*.0005+.02; s=sun(t)
            if not s: continue
            ex=s[0]/s[1]; ez=s[2]/s[1]; m=math.hypot(ex,ez)*hh*2
            x=6.40-ex*3.05; y=2.82-ez*3.05
            if math.hypot(x-6.40,y-1.17)<.45 and m<.9-.1: n+=1; al.append((H(t),1-m/.9))
        print('agua a',hh,'m: volta',f"de {hm(al[0][0])} a {hm(al[-1][0])}, {len(al)*.0005*740:.0f} s do corpo, melhor {max(a[1] for a in al):.0%}" if al else 'nunca')
