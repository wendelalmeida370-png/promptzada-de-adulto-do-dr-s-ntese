# romano_b_barro: the clay of the Roman cameos of hand B — bodies, beasts and things modelled whole in three dimensions (rounded pieces melted
# into one another), seen by a camera that may stand anywhere, and pressed into a cameo: the pale layer of the stone over a dark field.
#   M = Massa(); Q = M.em((0, 1, 0), gira(.4)); Q.grupo(); Q.elip((0, 0, 0), (.1, .2, .1)); Q.cap(a, b, .05, .02)      # clay, in a place's own measures
#   V = olha(M, Camera((0, 1, 5), (0, 1, 0), 20)); poe(F, V, {'pele': MARFIM}, luz=…, z=.004, alto=.022)               # seen, then carved on the sheet
# World: x to the right, y up, z to the eye. Pieces melt only inside their own `grupo`; a new group stands before or behind, never glued.
import ctypes, hashlib, os, subprocess, sys, tempfile
import numpy as np
from math import pi, sin, cos, tan, atan2, sqrt, radians, hypot
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *

C_FONTE = r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define CAMPOS 24
typedef struct { int tipo, grupo, op, id, fio; float k, c[3], br, f[19]; } Peca;
typedef struct { float amp, f[3]; int oit; } Ruga;
static inline float dot(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline float grao(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&65535)/32767.5f-1.f;}
static float ruido(float x,float y,float z){int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);float u=x-i,v=y-j,w=z-k,s=0;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);
  for(int a=0;a<8;a++){int p=a&1,q=(a>>1)&1,r=a>>2;s+=grao(i+p,j+q,k+r)*(p?u:1-u)*(q?v:1-v)*(r?w:1-w);}return s;}
static float peca(const Peca*p,const float*P){const float*f=p->f;float q[3]={P[0]-f[0],P[1]-f[1],P[2]-f[2]};
  if(p->tipo==0){float b[3]={f[3]-f[0],f[4]-f[1],f[5]-f[2]},fl=f[11];if(fabsf(fl-1)>.001f){float e=1/fl-1,h=(q[0]*f[8]+q[1]*f[9]+q[2]*f[10])*e;for(int i=0;i<3;i++)q[i]+=f[8+i]*h;
      h=(b[0]*f[8]+b[1]*f[9]+b[2]*f[10])*e;for(int i=0;i<3;i++)b[i]+=f[8+i]*h;} /* (flattened: the whole of space is, the rod with it: so its lengths meet without a step) */
    float u=dot(q,b)/(dot(b,b)+1e-12f);u=u<0?0:u>1?1:u;float x=q[0]-u*b[0],y=q[1]-u*b[1],z=q[2]-u*b[2];return (sqrtf(x*x+y*y+z*z)-(f[6]+(f[7]-f[6])*u))*(fl<1?fl:1);}
  float l[3]={dot(q,f+3),dot(q,f+6),dot(q,f+9)};const float*r=f+12;
  if(p->tipo==1){float a=l[0]/r[0],b=l[1]/r[1],c=l[2]/r[2],k0=sqrtf(a*a+b*b+c*c);a/=r[0];b/=r[1];c/=r[2];float k1=sqrtf(a*a+b*b+c*c);return k1<1e-6f?-fminf(r[0],fminf(r[1],r[2])):k0*(k0-1)/k1;}
  if(p->tipo==2){float a=fabsf(l[0])-r[0]+r[3],b=fabsf(l[1])-r[1]+r[3],c=fabsf(l[2])-r[2]+r[3],m=fmaxf(a,fmaxf(b,c));a=fmaxf(a,0);b=fmaxf(b,0);c=fmaxf(c,0);return sqrtf(a*a+b*b+c*c)+fminf(m,0)-r[3];}
  if(p->tipo==3){float a=sqrtf(l[0]*l[0]+l[1]*l[1])-r[0],z=l[2]/r[2];return (sqrtf(a*a+z*z)-r[1])*(r[2]<1?r[2]:1);}
  if(p->tipo==4){float t=(l[1]/r[1]+1)*.5f;t=t<0?0:t>1?1:t;float R=r[0]+(r[3]-r[0])*t,a=sqrtf(l[0]*l[0]+l[2]*l[2])-R+r[2],b=fabsf(l[1])-r[1]+r[2],m=fmaxf(a,b);a=fmaxf(a,0);b=fmaxf(b,0);return (sqrtf(a*a+b*b)+fminf(m,0)-r[2])*.96f;}
  /* 5: a bowed plate (a shield): bent about the y axis, its hollow behind it */
  float w=l[2]+r[0],a=atan2f(l[0],w)*r[0],R=sqrtf(l[0]*l[0]+w*w)-r[0],e=r[4];a=fabsf(a)-r[1]+e;float b=fabsf(l[1])-r[2]+e,c=fabsf(R)-r[3]+fminf(e,r[3]*.9f),e2=fminf(e,r[3]*.9f),h;
  a=fmaxf(a,0);b=fmaxf(b,0);h=sqrtf(a*a+b*b)-e+e2;c=c;{float m=fmaxf(h,c);h=fmaxf(h,0);c=fmaxf(c,0);return (sqrtf(h*h+c*c)+fminf(m,0)-e2)*.9f;}}
static float campo(const Peca*p,const int*L,int n,const Ruga*G,const float*P,int*qual){float best=1e3f;int bi=-1,i=0;
  while(i<n){int g=p[L[i]].grupo,mi=-1;float d=1e3f;for(;i<n&&p[L[i]].grupo==g;i++){const Peca*q=p+L[i];
      if(q->fio>=0){ /* a cord: its lengths meet hard, and the whole of it melts once */
        int j=i,me=-1,f=q->fio;float e=1e3f,k=q->k;for(;j<n&&p[L[j]].fio==f;j++){const Peca*t=p+L[j];float a=P[0]-t->c[0],b=P[1]-t->c[1],c=P[2]-t->c[2],lb=sqrtf(a*a+b*b+c*c)-t->br;
          if(lb>e||(q->op==1?-lb<d-k:(lb>d+k||lb>best+k+.02f)))continue;a=peca(t,P);if(a<e){e=a;me=L[j];}}
        i=j-1;if(me<0)continue;if(q->op==1){float h=k-fabsf(d+e);d=fmaxf(d,-e);if(h>0)d+=h*h/k*.25f;}else{float h=k-fabsf(d-e);if(e<d)mi=me;d=fminf(d,e);if(h>0)d-=h*h/k*.25f;}continue;}
      float a=P[0]-q->c[0],b=P[1]-q->c[1],c=P[2]-q->c[2],lb=sqrtf(a*a+b*b+c*c)-q->br,k=q->k;
      if(q->op==1){if(-lb<d-k)continue;float e=peca(q,P),h=k-fabsf(d+e);if(-e>d)mi=q->id>=0?L[i]:mi;d=fmaxf(d,-e);if(h>0)d+=h*h/k*.25f;continue;}
      if(q->op==2){float e=peca(q,P),h=k-fabsf(d-e);d=fmaxf(d,e);if(h>0)d+=h*h/k*.25f;continue;}
      if(lb>d+k||lb>best+k+.02f)continue;float e=peca(q,P),h=k-fabsf(d-e);if(e<d)mi=L[i];d=fminf(d,e);if(h>0)d-=h*h/k*.25f;}
    const Ruga*r=G+g;if(r->amp>0&&d<r->amp*4+.02f){float s=0,a=1,t=0,m=1;for(int o=0;o<r->oit;o++){s+=a*ruido(P[0]*r->f[0]*m+7*o,P[1]*r->f[1]*m,P[2]*r->f[2]*m+3*o);t+=a;a*=.5f;m*=2.03f;}d=(d+s/t*r->amp)*.75f;}
    if(d<best){best=d;bi=mi;}}
  *qual=bi;return best;}
static void carrega(const int*I,const float*X,int n,const float*Gf,int ng,Peca*p,Ruga*G){
  for(int i=0;i<n;i++){p[i].tipo=I[i*5];p[i].grupo=I[i*5+1];p[i].op=I[i*5+2];p[i].id=I[i*5+3];p[i].fio=I[i*5+4];const float*x=X+i*CAMPOS;p[i].k=x[0];p[i].c[0]=x[1];p[i].c[1]=x[2];p[i].c[2]=x[3];p[i].br=x[4];memcpy(p[i].f,x+5,19*4);}
  for(int i=0;i<ng;i++){G[i].amp=Gf[i*5];for(int k=0;k<3;k++)G[i].f[k]=Gf[i*5+1+k];G[i].oit=(int)Gf[i*5+4];}}
static inline void puxa(float*P,const float*w,int a,int b,float L,float rijo,int so){float d[3]={P[b*3]-P[a*3],P[b*3+1]-P[a*3+1],P[b*3+2]-P[a*3+2]},l=sqrtf(dot(d,d))+1e-9f,s=w[a]+w[b];
  if(s<=0||(so&&l>L))return;float c=(l-L)/l/s*rijo;for(int k=0;k<3;k++){P[a*3+k]+=d[k]*c*w[a];P[b*3+k]-=d[k]*c*w[b];}}
/* a cloth of nu x nv points let loose over the clay: weight, wind, its own stiffness, the friction where it lies */
void pano(const int*I,const float*X,int n,const float*Gf,int ng,float*P,const float*w,int nu,int nv,float du,float dv,int passos,int iter,const float*g,const float*vento,float atrito,float esp,float dobra,float freio,int fios){
  Peca*p=malloc(sizeof(Peca)*(n+1));Ruga*G=malloc(sizeof(Ruga)*(ng+1));carrega(I,X,n,Gf,ng,p,G);int N=nu*nv,*L=malloc(sizeof(int)*(n+1));for(int i=0;i<n;i++)L[i]=i;
      float*Q=malloc(sizeof(float)*N*3),dd=sqrtf(du*du+dv*dv),dt2=1.f/(110*110);memcpy(Q,P,sizeof(float)*N*3);
  for(int s=0;s<passos;s++){
    for(int i=0;i<N;i++)if(w[i]>0)for(int k=0;k<3;k++){float o=P[i*3+k],v=(o-Q[i*3+k])*freio,t=ruido(P[i*3]*2.3f,P[i*3+1]*2.3f+s*.013f,P[i*3+2]*2.3f+k*9)*.5f+1;Q[i*3+k]=o;P[i*3+k]=o+v+(g[k]+vento[k]*t)*dt2;}
    for(int t=0;t<iter;t++)for(int j=0;j<nv;j++)for(int i=0;i<nu;i++){int a=j*nu+i;
      if(i+1<nu)puxa(P,w,a,a+1,du,1,0);if(j+1<nv)puxa(P,w,a,a+nu,dv,1,0);if(i+1<nu&&j+1<nv){puxa(P,w,a,a+nu+1,dd,.35f,0);puxa(P,w,a+1,a+nu,dd,.35f,0);}if(i+2<nu)puxa(P,w,a,a+2,du*2,dobra,1);if(j+2<nv)puxa(P,w,a,a+nu*2,dv*2,dobra,1);}
    #pragma omp parallel for schedule(static,64) num_threads(fios)
    for(int i=0;i<N;i++){int z;float*q=P+i*3;if(w[i]<=0||!n)continue;float d=campo(p,L,n,G,q,&z);if(d>=esp)continue;
      float h=.004f,e[3],m=0;for(int k=0;k<3;k++){float A[3]={q[0],q[1],q[2]};A[k]+=h;e[k]=campo(p,L,n,G,A,&z)-d;m+=e[k]*e[k];}m=1/sqrtf(m+1e-16f);for(int k=0;k<3;k++)e[k]*=m;
      for(int k=0;k<3;k++)q[k]+=e[k]*(esp-d);float u[3]={q[0]-Q[i*3],q[1]-Q[i*3+1],q[2]-Q[i*3+2]},c=dot(u,e);for(int k=0;k<3;k++)q[k]-=(u[k]-e[k]*c)*atrito;}}
  free(p);free(G);free(L);free(Q);}
/* cam: pos(3) right(3) up(3) fwd(3) half(1: tan of half the height, or half the height when persp = 0) persp(1) near(1) */
void ve(const int*I,const float*X,int n,const float*Gf,int ng,const float*cam,int W,int H,int fios,float*D,float*N,int*T){
  Peca*p=malloc(sizeof(Peca)*n);Ruga*G=malloc(sizeof(Ruga)*ng);
  carrega(I,X,n,Gf,ng,p,G);
  const float*o=cam,*r=cam+3,*u=cam+6,*w=cam+9;float half=cam[12],asp=(float)W/H,near=cam[14];int persp=cam[13]>.5f;const int S=16;int nt=((H+S-1)/S)*((W+S-1)/S),tw=(W+S-1)/S;
  #pragma omp parallel for schedule(dynamic,4) num_threads(fios)
  for(int q=0;q<nt;q++){int*L=malloc(sizeof(int)*n),m=0,x0=(q%tw)*S,y0=(q/tw)*S,x1=x0+S<W?x0+S:W,y1=y0+S<H?y0+S:H;float cx=((x0+x1)*.5f/W*2-1)*half*asp,cy=(1-(y0+y1)*.5f/H*2)*half,tr=half*2/H*S*.75f,dt[3],oo[3],a0=1e9f,a1=-1e9f;
    if(persp){for(int k=0;k<3;k++){dt[k]=w[k]+r[k]*cx+u[k]*cy;oo[k]=o[k];}float e=1/sqrtf(dot(dt,dt));for(int k=0;k<3;k++)dt[k]*=e;}else for(int k=0;k<3;k++){dt[k]=w[k];oo[k]=o[k]+r[k]*cx+u[k]*cy;}
    for(int i=0;i<n;i++){float c[3]={p[i].c[0]-oo[0],p[i].c[1]-oo[1],p[i].c[2]-oo[2]},s=dot(c,dt),d2=dot(c,c)-s*s,R=p[i].br+p[i].k+G[p[i].grupo].amp+(persp?tr*fmaxf(s+p[i].br,0):tr);
      if(p[i].op!=2&&(d2>R*R||s+p[i].br<near))continue;L[m++]=i;if(p[i].op==0){a0=fminf(a0,s-R);a1=fmaxf(a1,s+R);}}
    for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){int j=y*W+x;D[j]=1e9f;T[j]=-1;N[j*3]=N[j*3+1]=0;N[j*3+2]=1;if(!m)continue;float sx=((x+.5f)/W*2-1)*half*asp,sy=(1-(y+.5f)/H*2)*half,d[3],O[3],P[3],e=1;
      if(persp){for(int k=0;k<3;k++){d[k]=w[k]+r[k]*sx+u[k]*sy;O[k]=o[k];}e=1/sqrtf(dot(d,d));for(int k=0;k<3;k++)d[k]*=e;}else for(int k=0;k<3;k++){d[k]=w[k];O[k]=o[k]+r[k]*sx+u[k]*sy;}
      float t=fmaxf(near,a0),pix=half*2/H;int id=-1,hit=0;for(int s=0;s<220&&t<a1;s++){for(int k=0;k<3;k++)P[k]=O[k]+d[k]*t;float v=campo(p,L,m,G,P,&id),eps=(persp?t*pix:pix)*.22f;if(v<eps){hit=1;break;}t+=fmaxf(v*.92f,eps*.7f);}
      if(!hit||id<0)continue;D[j]=t*e;T[j]=id;float h=(persp?t*pix:pix)*.8f,g[3]={0,0,0};int z;static const float K[4][3]={{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}};
      for(int k=0;k<4;k++){float A[3]={P[0]+K[k][0]*h,P[1]+K[k][1]*h,P[2]+K[k][2]*h},v=campo(p,L,m,G,A,&z);for(int a=0;a<3;a++)g[a]+=K[k][a]*v;}
      float l=1/sqrtf(dot(g,g)+1e-20f);for(int a=0;a<3;a++)g[a]*=l;N[j*3]=dot(g,r);N[j*3+1]=dot(g,u);N[j*3+2]=-dot(g,w);}
    free(L);}
  free(p);free(G);}
'''
_LIB = None
def _lib():
    """The C of the seeing, made once and kept by the hash of its text."""
    global _LIB
    if _LIB is None:
        d = os.path.join(tempfile.gettempdir(), 'tabuletas-barro'); os.makedirs(d, exist_ok=True); so = os.path.join(d, hashlib.sha1(C_FONTE.encode()).hexdigest()[:14] + '.so')
        if not os.path.exists(so):
            c = so[:-3] + f'-{os.getpid()}.c'; open(c, 'w').write(C_FONTE)
            subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', c, '-o', c + '.so', '-lm'], check=True); os.replace(c + '.so', so); os.remove(c)
        _LIB = ctypes.CDLL(so)
    return _LIB


# ------------------------------ places and turns ------------------------------
v3 = lambda *a: np.array(a[0] if len(a) == 1 else a, float)
def un(a): a = np.asarray(a, float); return a / max(np.linalg.norm(a), 1e-9)
def _rx(a): c, s = cos(a), sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def _ry(a): c, s = cos(a), sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def _rz(a): c, s = cos(a), sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def gira(yaw=0., pitch=0., roll=0.):
    """A turn: roll about z first, then pitch (+ the front goes down), then yaw (+ the front goes to the right)."""
    return _ry(yaw) @ _rx(pitch) @ _rz(roll)
def mira(z, y=(0, 1, 0)):
    """The turn whose z axis looks along z, its y as near as may be to y."""
    z = un(z); x = np.cross(y, z); x = un(x) if np.linalg.norm(x) > 1e-6 else un(np.cross((0, 0, 1), z)); return np.stack([x, np.cross(z, x), z], 1)
def eixo_y(y, z=(0, 0, 1)):
    """The turn whose y axis runs along y, its z as near as may be to z."""
    y = un(y); x = np.cross(y, z); x = un(x) if np.linalg.norm(x) > 1e-6 else un(np.cross(y, (1, 0, 0))); return np.stack([x, y, np.cross(x, y)], 1)
def curva3(pts, m=8):
    """A smooth line through points of space (Catmull-Rom), m steps between two."""
    P = np.asarray(pts, float)
    if len(P) < 3: return np.stack([np.interp(np.linspace(0, 1, m + 1), np.linspace(0, 1, len(P)), P[:, i]) for i in range(P.shape[1])], 1)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, 1, m, endpoint=False)[:, None]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [P[-1:]])
def ao_longo(P, u):
    """The points at parts u (0..1) of a line's length."""
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s /= max(s[-1], 1e-9); return np.stack([np.interp(u, s, P[:, i]) for i in range(P.shape[1])], -1)


# ------------------------------ the clay ------------------------------
class Massa:
    """All the pieces of a scene. The pieces are put through a Lugar3 (M.em, or M itself, which is the world)."""
    def __init__(self): self.I, self.X, self.T, self.G, self.nomes, self.fio, self.fios = [], [], [], [], {}, -1, 0; self.raiz = Lugar3(self, np.zeros(3), np.eye(3), 1.); self.novo_grupo()
    def novo_grupo(self, ruga=0., freq=(20, 20, 20), oit=3): self.G.append((ruga, *freq, oit)); return len(self.G) - 1
    def tag(self, nome): return self.nomes.setdefault(nome, len(self.nomes))
    def em(self, *a, **k): return self.raiz.em(*a, **k)
    def __getattr__(self, n): return getattr(object.__getattribute__(self, 'raiz'), n)
    def bota(self, tipo, k, tag, c, br, f, op=0):
        self.I.append((tipo, len(self.G) - 1, op, -1 if op and tag is None else len(self.I), self.fio)); self.T.append(self.tag(tag or 'corte')); x = np.zeros(24, np.float32); x[0] = max(k, 1e-5); x[1:4] = c
        x[4] = br; x[5:5 + len(f)] = f; self.X.append(x)


class Lugar3:
    """A place in the clay with its own measures: where (o), how it is turned (R, its columns the axes), how large (e), mirrored in x or not."""
    def __init__(self, M, o, R, e): self.M, self.o, self.R, self.e, self.tag, self.esp = M, np.asarray(o, float), R, e, 'pele', 1
    def em(self, o=(0, 0, 0), R=None, e=1., tag=None, espelha=False):
        """A place inside this one."""
        r = np.eye(3) if R is None else R; r = r @ np.diag([-1., 1, 1]) if espelha else r
        Q = Lugar3(self.M, self.p(o), self.R @ r, self.e * e); Q.tag = tag or self.tag; return Q
    def p(self, q): return self.o + self.R @ (np.asarray(q, float) * self.e)
    def d(self, q): return self.R @ np.asarray(q, float)
    def dentro(self, P): return (np.asarray(P, float) - self.o) @ self.R / self.e
    def grupo(self, ruga=0., freq=(20, 20, 20), oit=3): self.M.novo_grupo(ruga * self.e, tuple(f / self.e for f in freq), oit); return self
    def cap(self, a, b, ra, rb=None, k=.02, tag=None, n=None, f=1., tira=False):
        """A tapering rod from a to b, round at its ends; n, f: flattened along n to f of its thickness."""
        a, b = self.p(a), self.p(b); ra, rb = ra * self.e, (ra if rb is None else rb) * self.e; n = un(self.d(n)) if n is not None else np.zeros(3)
        r = max(ra, rb) * max(1., f); self.M.bota(0, k * self.e, tag or (None if tira else self.tag), (a + b) / 2, np.linalg.norm(b - a) / 2 + r, [*a, *b, ra, rb, *n, f], int(tira)); return self
    def _g(self, tipo, c, R, r, br, k, tag, tira): c = self.p(c); R = self.R if R is None else self.R @ R; self.M.bota(tipo, k * self.e, tag or (None if tira else self.tag), c, br * self.e, [*c, *R.T.ravel(), *r], int(tira)); return self
    def elip(self, c, r, R=None, k=.03, tag=None, tira=False): r = (r,) * 3 if np.isscalar(r) else r; return self._g(1, c, R, [v * self.e for v in r], max(r), k, tag, tira)
    def caixa(self, c, r, R=None, q=.01, k=.0, tag=None, tira=False): return self._g(2, c, R, [r[0] * self.e, r[1] * self.e, r[2] * self.e, q * self.e], sqrt(sum(v * v for v in r)), k, tag, tira)
    def anel(self, c, R0, r, R=None, k=.0, tag=None, f=1., tira=False): return self._g(3, c, R, [R0 * self.e, r * self.e, f], R0 + r, k, tag, tira)          # (a ring about its z)
    # (about its y; r1: at the top)
    def cil(self, c, r, h, R=None, q=.004, k=.0, tag=None, r1=None, tira=False):
        return self._g(4, c, R, [r * self.e, h * self.e, q * self.e, (r if r1 is None else r1) * self.e], hypot(max(r, r1 or r), h), k, tag, tira)
    # (a bowed shield: half its width along the bow, half its height)
    def placa(self, c, curvo, larg, alto, esp, R=None, q=.02, k=.0, tag=None, tira=False):
        return self._g(5, c, R, [curvo * self.e, larg * self.e, alto * self.e, esp * self.e, q * self.e], hypot(larg, alto) + esp, k, tag, tira)
    def fio(self, P, r, k=.01, tag=None, n=None, f=1., tira=False):
        """A cord along points, as thick as told along it."""
        P = np.asarray(P, float); rr = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, np.size(r)), np.atleast_1d(r)); nn = n if n is not None and np.ndim(n) == 2 else [n] * len(P)
        self.M.fios += 1; self.M.fio = self.M.fios
        for i in range(len(P) - 1): self.cap(P[i], P[i + 1], rr[i], rr[i + 1], k, tag, nn[i], f, tira)
        self.M.fio = -1
        return self
    def curva(self, pts, r, m=5, **k): return self.fio(curva3(pts, m), r, **k)
    def malha(self, P, r, tag=None, barra=None, k=.016, orla=1):
        """A sheet of points (nv × nu × 3, the world's own measures) as cloth: cords side by side, melted; barra: the name of its border, `orla` cords wide."""
        # (cords near enough to be one skin)
        nv, nu = P.shape[:2]; W = Lugar3(self.M, np.zeros(3), np.eye(3), 1.); W.tag = tag or self.tag; passo = np.median(np.linalg.norm(np.diff(P, axis=1), axis=2))
        m = max(1, int(np.ceil(passo / (.62 * np.max(r)))))
        if m > 1: P = np.stack([curva3(P[j], m) for j in range(nv)]); nu = P.shape[1]; orla = (orla - 1) * m + 1
        for i in range(nu): b = barra and (i < orla or i >= nu - orla); W.fio(P[:, i], np.multiply(r, .85) if b else r, k, barra if b else None)
        if barra: W.fio(P[-1], np.max(r) * .85, k * .4, barra)
        return self
    def do_barro(self, B, muda=None, sem=()):
        """A heap of figura.Barro (the workshop's horse, its bull) taken in whole, with all its depth."""
        for q in B.p:
            t = q[6]
            if t in sem: continue
            t = (muda or {}).get(t, t); z = (0, 0, 1)
            if q[0] == 'cap': self.cap(q[1], q[2], q[3], q[4], q[5], t, z if q[7] < 1 else None, min(q[7], 1.))
            elif q[0] == 'anel': self.anel(q[1], q[2], q[3], None, q[5], t, min(q[7], 1.))
            else: self.elip(q[1], q[2], _rz(q[3]), q[5], None if q[0] == 'fora' else t, tira=q[0] == 'fora')
        return self


def solta(P, obst=None, presos=None, du=None, dv=None, passos=260, iter=22, peso=9.8, vento=(0, 0, 0), atrito=.6, esp=.022, dobra=.12, freio=.985):
    """A cloth let loose: P (nv × nu × 3) where it starts; obst: a Massa it falls on; presos: which points are pinned → where it comes to rest."""
    nv, nu = P.shape[:2]; Q = np.ascontiguousarray(P.reshape(-1, 3), np.float32).copy(); w = np.ones(nu * nv, np.float32); O = obst or Massa(); p = lambda a: a.ctypes.data_as(ctypes.c_void_p); f = ctypes.c_float; i_ = ctypes.c_int
    if presos is not None: w[np.asarray(presos).ravel()] = 0
    I = np.array(O.I, np.int32).reshape(-1, 5); X = np.array(O.X, np.float32).reshape(-1, 24); G = np.array(O.G, np.float32); g = np.array([0, -peso, 0], np.float32); vt = np.array(vento, np.float32)
    _lib().pano(p(I), p(X), i_(len(I)), p(G), i_(len(G)), p(Q), p(w), i_(nu), i_(nv), f(du), f(dv), i_(passos), i_(iter), p(g), p(vt), f(atrito), f(esp), f(dobra), f(freio), i_(FIOS)); return Q.reshape(nv, nu, 3).astype(float)


# ------------------------------ the eye ------------------------------
class Camera:
    """Where the eye stands, what it looks at, how wide it sees (degrees of the height; 0: no perspective, `alto` metres seen in the height)."""
    def __init__(self, de, para, abre=24., alto=None, roll=0., perto=.02):
        self.o = v3(de); f = un(v3(para) - self.o); r = un(np.cross(f, (0, 1, 0))) if abs(f[1]) < .999 else v3(1, 0, 0); u = np.cross(r, f); c, s = cos(roll), sin(roll)
        self.r, self.u, self.f = r * c + u * s, u * c - r * s, f; self.persp = alto is None; self.half = tan(radians(abre) / 2) if self.persp else alto / 2; self.perto = perto
    def vet(self): return np.array([*self.o, *self.r, *self.u, *self.f, self.half, float(self.persp), self.perto], np.float32)
    def ponto(self, P):
        """World → the sheet (its metres: .80 × .90) and the depth."""
        q = np.asarray(P, float) - self.o; z = q @ self.f; k = (1 / np.maximum(z, 1e-6) if self.persp else 1.) / self.half * ALTO / 2; return np.stack([LARG / 2 + q @ self.r * k, ALTO / 2 + q @ self.u * k, z], -1)
    def raio(self, x, y, z):
        """A point of the sheet at a depth → the world."""
        k = self.half / (ALTO / 2) * (z if self.persp else 1.); return self.o + self.f * z + self.r * (x - LARG / 2) * k + self.u * (y - ALTO / 2) * k


FIOS = int(os.environ.get('OMP_NUM_THREADS') or 2)
def _ve(M, cam, W, H):
    I = np.array(M.I, np.int32); X = np.array(M.X, np.float32); G = np.array(M.G, np.float32); D = np.empty((H, W), np.float32); N = np.empty((H, W, 3), np.float32); T = np.empty((H, W), np.int32); c = cam.vet()
    p = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    _lib().ve(p(I), p(X), ctypes.c_int(len(I)), p(G), ctypes.c_int(len(G)), p(c), ctypes.c_int(W), ctypes.c_int(H), ctypes.c_int(FIOS), p(D), p(N), p(T)); return D, N, T


class Vista:
    """What the eye met: depth, the surface's own turn, whose it is."""
    def __init__(self, M, cam, W=None, H=None):
        k = 1 if MEIO else 2; self.W, self.H = W or (PX // 2 * 2 if MEIO else PX * k), H or (PY if MEIO else PY * k); self.M, self.cam = M, cam; self.D, self.N, I = _ve(M, cam, self.W, self.H); self.I = I; self.ok = I >= 0
        lut = np.array(M.T + [-1]); self.T = lut[I]; self.Z = np.where(self.ok, self.D, np.nan)
    def e(self, *nomes):
        """The mask of some names (or of the names that begin so, with a star)."""
        q = np.zeros(self.ok.shape, bool)
        for n, i in self.M.nomes.items():
            if any(n == a or (a.endswith('*') and n.startswith(a[:-1])) for a in nomes): q |= self.T == i
        return q
    def mundo(self):
        y, x = np.mgrid[0:self.H, 0:self.W]; X = ((x + .5) / self.W - .5) * LARG + LARG / 2; Y = ALTO - (y + .5) / self.H * ALTO; z = np.where(self.ok, self.D, 1.)[..., None]; c = self.cam; k = c.half / (ALTO / 2) * (z if c.persp else 1.)
        return c.o + c.f * z + c.r * (X - LARG / 2)[..., None] * k + c.u * (Y - ALTO / 2)[..., None] * k


def sombra(V, luz, raio=None, n=900, mole=2.2, viez=None):
    """0..1 where a light far away (its way of coming, world) reaches what V sees: the same clay seen from the light."""
    P = V.mundo()[V.ok]; m = P.min(0); M_ = P.max(0); c = (m + M_) / 2; R = raio or np.linalg.norm(M_ - m) / 2; l = un(luz); cam = Camera(c + l * R * 3, c, alto=2 * R); D, _, _ = _ve(V.M, cam, n, n); q = P - cam.o
    x = (q @ cam.r / R + 1) / 2 * n - .5; y = (1 - (q @ cam.u / R + 1) / 2) * n - .5; z = q @ cam.f
    b = viez or R * .012; D = np.minimum(D, 1e6); s = np.zeros(len(P))
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)):
        i = np.clip(np.rint(x + dx * mole).astype(int), 0, n - 1); j = np.clip(np.rint(y + dy * mole).astype(int), 0, n - 1); s += np.clip(1.5 - (z - D[j, i]) / b, 0, 1)
    out = np.ones(V.ok.shape, np.float32); out[V.ok] = s / 9; return nd.gaussian_filter(out, .7)


# ------------------------------ the stone ------------------------------
class Pedra:
    """How a thing is made of the stone: its colour in the light, its colour where the layer thins to the field (None: made of the field), roughness, metal."""
    def __init__(self, cor, fundo=None, asp=.44, metal=0, vario=.05): self.cor, self.fundo, self.asp, self.metal, self.vario = cor, fundo, asp, metal, vario


def folha_nova(cima, baixo, seed=1, meio=None, centro=None, asp=.40):
    """The field of a cameo: the dark layer of the stone, banded by the years of the agate; brighter round `centro` (x, y, radius, colour)."""
    T = nova(cima, seed); F = T.folha(vario=0, grao=0, mao=0); y = np.linspace(1, 0, F.ny)[:, None, None]; a, b = lin(hexa(cima)), lin(hexa(baixo)); c = a * y + b * (1 - y)
    if meio: k = np.clip(1 - np.abs(y - .5) * 2, 0, 1) ** 1.5; c = c * (1 - k) + lin(hexa(meio)) * k
    F.c = np.broadcast_to(c, F.c.shape).astype(np.float32).copy(); X, Y = grade(F); n = up2(F, ruido(F.H, F.W, .30 * F.W / F.w, seed + 3, 4)); f = up2(F, ruido(F.H, F.W, .02 * F.W / F.w, seed + 4, 2))
    if centro: x0, y0, r, cor = centro; q = np.exp(-(((X - x0) / r) ** 2 + ((Y - y0) / r) ** 2))[..., None]; F.c += (lin(hexa(cor)) - F.c) * q
    band = np.sin((Y * 9 + X * 3 + n * 5) * 2.2) * .5 + .5; F.c *= (1 + .16 * n + .07 * band + .05 * f)[..., None]; F.r[:] = asp; F.z[:] = 0; F.n3 = np.zeros((F.ny, F.nx, 3), np.float32); F.n3[..., 2] = 1
    F.cob = np.zeros((F.ny, F.nx), np.float32); return F


def grade(F): return np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py)


def poe(F, V, pedras, luz=(-.5, .6, .6), z=.002, alto=.022, forma=1., campo='#20283a', fina=.35, sombras=True, claro=1.0, escuro=.34, frio=None, contra=None, lava=0., so=None, aresta=.4, corta=3.0, alfa=2.2, vulto=.9, nevoa=None):
    """Lays what V sees on the sheet as one layer of the cameo. pedras: { name: Pedra } ('*' for the rest). luz: whence the painted light comes, seen by
    the eye. campo: the field the stone thins to. fina: how much the thin edges take of it. escuro: what the shade keeps. contra: (way, colour, strength) of
    a second light. lava: all of it washed towards the field (what is far). nevoa: (near, far, colour, how much) by depth."""
    ok = V.ok if so is None else V.ok & so; F_ = F; cam = V.cam; L = un(luz); Lw = cam.r * L[0] + cam.u * L[1] - cam.f * L[2]
    ny, nx = F.ny, F.nx; assert (V.H, V.W) == (ny, nx), ((V.H, V.W), (ny, nx))
    d = np.where(ok, -V.D, -np.inf); med = np.median(V.D[ok]); px = ny / ALTO * (ALTO / 2 / cam.half) / (med if cam.persp else 1.); h, _ = achata(d, px, alfa, corta, forma); r = np.percentile(h[ok], 98); q = np.minimum(h / max(r, 1e-6), 1.25)
    a = nd.gaussian_filter(ok.astype(np.float32), .6) * ok; base = np.where(ok, F.z, 0); w = .02 * F.px; okf = ok.astype(np.float32); base = nd.gaussian_filter(base, w) / np.maximum(nd.gaussian_filter(okf, w), 1e-3)
    F.z = np.where(ok, base * .55 + z + q * alto, F.z)
    N = V.N; nl = np.clip(N @ L, 0, 1); sh = sombra(V, Lw) if sombras else 1.; di = (nl * sh) ** .85
    cav = np.clip(.5 + (h - nd.gaussian_filter(np.where(ok, h, 0), .006 * F.px) / np.maximum(nd.gaussian_filter(okf, .006 * F.px), 1e-3)) / max(r, 1e-6) * 14, 0, 1)
    ao = np.clip(.55 + .45 * N[..., 2], 0, 1); tom = escuro + (claro - escuro) * np.clip(di * 1.12, 0, 1); tom = tom * (.62 + .38 * ao) * (.70 + .42 * cav); rim = np.clip(1 - N[..., 2], 0, 1) ** 2.2
    C = np.zeros((ny, nx, 3), np.float32); R_ = np.zeros((ny, nx), np.float32); Mt = np.zeros((ny, nx), np.float32); cp = lin(hexa(campo)); ru = up2(F, ruido(F.H, F.W, .05 * F.W / F.w, F.seed + 21, 3))
    for nome, i in V.M.nomes.items():
        m = V.T == i
        if not m.any(): continue
        P = pedras.get(nome) or next((v for k, v in pedras.items() if k.endswith('*') and len(k) > 1 and nome.startswith(k[:-1])), None) or pedras['*']; c = lin(hexa(P.cor))
        f = lin(hexa(P.fundo)) if P.fundo else c * .35 + cp * .65; t = tom[m][:, None]
        # (light: the stone's own colour; shade: the colour of the layer thinning to the field; the metal keeps its leaf)
        if P.metal: k = c * (.42 + .58 * t)
        else: s = np.clip((t - escuro * .5) / (1 - escuro * .5), 0, 1); k = (f * (.55 + .45 * s) + (c - f) * s ** .8); k = k * (1 - rim[m][:, None] * fina) + cp * rim[m][:, None] * fina * .8
        C[m] = k * (1 + ru[m] * P.vario * 2)[:, None]; R_[m] = P.asp; Mt[m] = P.metal
    if contra: dv, cor, k = contra; b = np.clip(N @ un(dv), 0, 1) ** 1.6 * np.clip(1.25 - N[..., 2], 0, 1); C += (lin(hexa(cor)) * k * b[..., None]) * (1 - Mt[..., None] * .5)
    if nevoa: p0, p1, cor, k = nevoa; g = np.clip((V.D - p0) / (p1 - p0), 0, 1)[..., None] * k; C += (lin(hexa(cor)) - C) * g; Mt = np.where(g[..., 0] > .35, 0, Mt)
    if lava: C += (cp - C) * lava
    C = nd.gaussian_filter(C * okf[..., None], (.45, .45, 0)) / np.maximum(nd.gaussian_filter(okf, .45), 1e-3)[..., None]; F.c += (C - F.c) * a[..., None]; F.r += (R_ - F.r) * a; F.m = np.where(ok, Mt, F.m)
    F.n3 = np.where(ok[..., None], N, F.n3); F.cob = np.where(ok, vulto, F.cob)
    # (the contact shade the layer throws on what is behind it)
    if sombras: s = nd.gaussian_filter(np.roll(okf, (int(.006 * F.py), int(.006 * F.px * -np.sign(L[0]))), (0, 1)), .010 * F.px) * (1 - okf); F.c *= (1 - .50 * s)[..., None]
    return h


def pronta(F, forca=1., corte=.55, gasto=.5, raios=(.003, .008, .022, .05), vinheta=.35, campo=.55, alisa=0.):
    """The last hand: the turn of the clay said by the relief beside the slopes of the sheet, a little dust in the hollows → what carta.grava asks."""
    X, Y = grade(F); v = np.clip(((X - .4) / .52) ** 2 + ((Y - .45) / .58) ** 2 - .45, 0, 1); F.c *= (1 - v * vinheta)[..., None]; F.gasta('#4a3a2c', .28 * gasto, .10 * gasto, .010); F.c = np.clip(F.c, 0, .82)
    a, n, o = F.assa(forca=forca, raios=raios); dn = lambda q: q.reshape(F.H, F.ss, F.W, F.ss, *q.shape[2:]).mean((1, 3)); k = dn(F.cob)[..., None]; N = dn(F.n3); m = n.copy()
    m[..., :2] = n[..., :2] * (1 - .55 * k) + N[..., :2] * .78 * k; m[..., 2] = np.maximum(m[..., 2], .30); m /= np.linalg.norm(m, axis=-1, keepdims=True)
    if alisa: m = nd.gaussian_filter(m, (alisa, alisa, 0)); m /= np.linalg.norm(m, axis=-1, keepdims=True)
    o = o.copy(); o[..., 0:1] *= 1 - campo * (1 - k)   # (the field drinks the light of the room: it stays dark)
    return [a, m.astype(np.float32), o, dn(F.z)]
