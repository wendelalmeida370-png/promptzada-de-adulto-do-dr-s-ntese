/* ver.c: the painter behind ver.py — a z-buffer and the game's own shading (a physical material as three.js has it: GGX, the split-sum
   reflection, the AO on what the room gives, the tangent frame from the uv's slopes), one ray of light with its shadow. Built by ver.py. */
#include <math.h>
#include <stdlib.h>
typedef float f; typedef double d; typedef struct{f x,y,z;} v;
static inline v V3(f a,f b,f c){v r={a,b,c};return r;} static inline v add(v a,v b){return V3(a.x+b.x,a.y+b.y,a.z+b.z);} static inline v sub(v a,v b){return V3(a.x-b.x,a.y-b.y,a.z-b.z);} static inline v mul(v a,f k){return V3(a.x*k,a.y*k,a.z*k);} static inline v had(v a,v b){return V3(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline f dot(v a,v b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline v cross(v a,v b){return V3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static inline v unit(v a){f l=sqrtf(dot(a,a));return l>1e-20f?mul(a,1/l):a;} static inline f sat(f x){return x<0?0:x>1?1:x;} static inline f fmx(f a,f b){return a>b?a:b;}
#define AT(P,i) V3((P)[3*(i)],(P)[3*(i)+1],(P)[3*(i)+2])
void raster(const d*S,const long*F,long nf,long w,long h,long*T,f*B1,f*B2,d*Z){
 for(long t=0;t<nf;t++){const d*A=S+3*F[3*t],*B=S+3*F[3*t+1],*C=S+3*F[3*t+2]; if(!(A[2]<0&&B[2]<0&&C[2]<0)&&Z[0]>1e299)continue; d ax=B[0]-A[0],ay=B[1]-A[1],bx=C[0]-A[0],by=C[1]-A[1],q=ax*by-ay*bx; if(!(fabs(q)>1e-9))continue;
  d x0=fmin(fmin(A[0],B[0]),C[0]),x1=fmax(fmax(A[0],B[0]),C[0]),y0=fmin(fmin(A[1],B[1]),C[1]),y1=fmax(fmax(A[1],B[1]),C[1]); if(x1<0||y1<0||x0>w||y0>h)continue; long i0=x0<0?0:(long)x0,j0=y0<0?0:(long)y0,i1=x1>w-1?w-1:(long)x1,j1=y1>h-1?h-1:(long)y1;
  for(long j=j0;j<=j1;j++)for(long i=i0;i<=i1;i++){d dx=i+.5-A[0],dy=j+.5-A[1],a=(dx*by-dy*bx)/q,b=(ax*dy-ay*dx)/q; if(a<-1e-7||b<-1e-7||a+b>1+1e-7)continue; d z=A[2]+a*(B[2]-A[2])+b*(C[2]-A[2]); long k=j*w+i; if(z<Z[k]){Z[k]=z;T[k]=t;if(B1){B1[k]=a;B2[k]=b;}}}}}
/* the room's tables: 48 x 96 directions; amb the diffuse, tab seven levels of roughness */
#define TH 48
#define TW 96
static v sample(const f*I,v D){f y=acosf(D.y<-1?-1:D.y>1?1:D.y)/M_PI*TH-.5f,x=atan2f(D.x,D.z)/(2*M_PI);x=(x-floorf(x))*TW-.5f; if(y<0)y=0;if(y>TH-1)y=TH-1; int j=(int)y,i=(int)floorf(x);f fy=y-j,fx=x-i;int j1=j<TH-1?j+1:j,i0=(i+TW)%TW,i1=(i+1+TW)%TW; v a=add(mul(AT(I,j*TW+i0),1-fx),mul(AT(I,j*TW+i1),fx)),b=add(mul(AT(I,j1*TW+i0),1-fx),mul(AT(I,j1*TW+i1),fx));return add(mul(a,1-fy),mul(b,fy));}
static const f RR[7]={0,.12f,.25f,.4f,.55f,.75f,1}; static v refl(const f*tab,v D,f r){int k=0;while(k<5&&r>RR[k+1])k++;f t=sat((r-RR[k])/(RR[k+1]-RR[k]));return add(mul(sample(tab+k*TH*TW*3,D),1-t),mul(sample(tab+(k+1)*TH*TW*3,D),t));}
typedef struct{const f*amb,*tab;const f*luz;long nl;const d*Zs;long rs;v lx,ly,lz;f R,S;} cena;
static f shade(const cena*c,v P){f x=(dot(P,c->lx)/c->R*.5f+.5f)*c->rs,y=(dot(P,c->ly)/c->R*.5f+.5f)*c->rs;d z=-dot(P,c->lz)-c->S*.008;int n=0;for(int a=-2;a<=2;a++)for(int b=-2;b<=2;b++){long i=(long)(x+a),j=(long)(y+b);if(i<0||j<0||i>=c->rs||j>=c->rs){n++;continue;}n+=z<c->Zs[j*c->rs+i];}return n/25.f;}
static v light(const cena*c,v P,v N,v Ng,v E,v alb,f r,int me,f ao){
 v F0=me?alb:V3(.04f,.04f,.04f),dc=me?V3(0,0,0):alb;f nv=fmx(dot(N,E),.02f);if(nv>1)nv=1;v o=mul(had(dc,sample(c->amb,N)),ao);v R=sub(mul(N,2*dot(N,E)),E);f a=r*r,hz=sat(1+dot(R,Ng));hz*=hz;
 f q0=-r+1,q1=-.0275f*r+.0425f,q2=-.572f*r+1.04f,q3=.022f*r-.04f,m=fminf(q0*q0,exp2f(-9.28f*nv)),a4=m*q0+q1;f A=-1.04f*a4+q2,B=1.04f*a4+q3;f so=sat(powf(nv+ao,exp2f(-16*r-1))-1+ao);v e=refl(c->tab,unit(R),r);o=add(o,mul(had(e,add(mul(F0,A),V3(B,B,B))),so*hz));
 for(long i=0;i<c->nl;i++){const f*l=c->luz+7*i;v L=sub(V3(l[0],l[1],l[2]),P);f d2=dot(L,L);L=mul(L,1/sqrtf(d2));f nl=sat(dot(N,L))*sat(dot(Ng,L)*6+.3f);if(nl<=0)continue;v H=unit(add(L,E));f nh=sat(dot(N,H)),vh=sat(dot(E,H)),al=fmx(a,.05f),k=al/2,t=(nh*nh)*(al*al-1)+1,D=al*al/(M_PI*t*t),G=.25f/((nl*(1-k)+k)*(nv*(1-k)+k)),s=powf(1-vh,5);v Fr=add(F0,mul(sub(V3(1,1,1),F0),s));f w=nl/fmx(d2/(c->S*c->S),.05f);if(l[6]>0)w*=shade(c,add(P,mul(Ng,c->S*.006f)));o=add(o,mul(had(add(mul(dc,1/M_PI),mul(Fr,D*G)),V3(l[3],l[4],l[5])),w));}
 return o;}
typedef struct{const f*p;long w,h;} mip;
static void texel(const mip*M,f u,f vv,f*o){f x=u-floorf(u),y=1-vv;y-=floorf(y);x=x*M->w-.5f;y=y*M->h-.5f;long i=(long)floorf(x),j=(long)floorf(y);f fx=x-i,fy=y-j;long i0=(i+M->w)%M->w,i1=(i+1)%M->w,j0=(j+M->h)%M->h,j1=(j+1)%M->h;const f*a=M->p+9*(j0*M->w+i0),*b=M->p+9*(j0*M->w+i1),*c=M->p+9*(j1*M->w+i0),*e=M->p+9*(j1*M->w+i1);for(int k=0;k<9;k++)o[k]=(a[k]*(1-fx)+b[k]*fx)*(1-fy)+(c[k]*(1-fx)+e[k]*fx)*fy;}
/* cam: eye, x, y, z axes; out linear colour */
void pinta(const d*V,const d*N,const d*U,const long*F,long nf,const int*qual,const f*const*mp,const long*mw,const long*mh,const long*m0,const long*T,const f*B1,const f*B2,const d*K,long W,long Hh,const d*cam,d foc,const f*amb,const f*tab,const f*luz,long nl,const d*Zs,long rs,const d*sol,d Rr,d S,d y0,f*out){
 cena c={amb,tab,luz,nl,Zs,rs,V3(sol[0],sol[1],sol[2]),V3(sol[3],sol[4],sol[5]),V3(sol[6],sol[7],sol[8]),Rr,S};v eye=AT(cam,0),X=AT(cam,1),Y=AT(cam,2),Zc=AT(cam,3);
 for(long j=0;j<Hh;j++)for(long i=0;i<W;i++){long k=j*W+i;v D=unit(sub(add(mul(X,(i+.5-W/2.)/foc),mul(Y,-(j+.5-Hh/2.)/foc)),Zc)),o;long t=T[k];
  if(t>=0){const long*q=F+3*t;f b0=(1-B1[k]-B2[k])*K[q[0]],b1=B1[k]*K[q[1]],b2=B2[k]*K[q[2]],s=b0+b1+b2;b0/=s;b1/=s;b2/=s;v p0=AT(V,q[0]),p1=AT(V,q[1]),p2=AT(V,q[2]),P=add(add(mul(p0,b0),mul(p1,b1)),mul(p2,b2)),n=unit(add(add(mul(AT(N,q[0]),b0),mul(AT(N,q[1]),b1)),mul(AT(N,q[2]),b2))),E=unit(sub(eye,P)),e1=sub(p1,p0),e2=sub(p2,p0),g=cross(e1,e2);if(dot(g,E)<0)n=mul(n,-1);
   f u=b0*U[2*q[0]]+b1*U[2*q[1]]+b2*U[2*q[2]],w=b0*U[2*q[0]+1]+b1*U[2*q[1]+1]+b2*U[2*q[2]+1],du1=U[2*q[1]]-U[2*q[0]],dv1=U[2*q[1]+1]-U[2*q[0]+1],du2=U[2*q[2]]-U[2*q[0]],dv2=U[2*q[2]+1]-U[2*q[0]+1],dt=du1*dv2-du2*dv1,sg=dt<0?-1:1;v Tg=unit(mul(sub(mul(e1,dv2),mul(e2,dv1)),sg)),Bt=unit(mul(sub(mul(e2,du1),mul(e1,du2)),sg));Tg=unit(sub(Tg,mul(n,dot(Tg,n))));Bt=unit(sub(Bt,mul(n,dot(Bt,n))));
   int Q=qual[t];long a=m0[Q],z=m0[Q+1];f px=foc*(K[q[0]]+K[q[1]]+K[q[2]])/3,a3=sqrtf(dot(g,g)),den=sqrtf(fabsf(dt)*mw[a]*mh[a]/fmx(a3,1e-14f))/px,lv=log2f(fmx(den,1e-6f))-.2f;if(lv<0)lv=0;if(lv>z-a-1.001f)lv=z-a-1.001f;long l=(long)lv;f fr=lv-l,x0[9],x1[9];mip M0={mp[a+l],mw[a+l],mh[a+l]},M1={mp[a+l+1],mw[a+l+1],mh[a+l+1]};texel(&M0,u,w,x0);texel(&M1,u,w,x1);for(int r=0;r<9;r++)x0[r]=x0[r]*(1-fr)+x1[r]*fr;
   v Ns=unit(add(add(mul(Tg,x0[3]),mul(Bt,x0[4])),mul(n,fmx(x0[5],.02f))));o=light(&c,P,Ns,n,E,V3(x0[0],x0[1],x0[2]),fmx(x0[7],.05f),x0[8]>.5f,x0[6]);}
  else{o=mul(sample(tab+5*TH*TW*3,D),.8f);f tt=D.y<0?(y0-eye.y)/D.y:-1;if(tt>0&&tt<S*14){v P=add(eye,mul(D,tt));f lon=sqrtf(P.x*P.x+P.z*P.z)/S,fa=sat((lon-3)/5);v c0=light(&c,P,V3(0,1,0),V3(0,1,0),mul(D,-1),V3(.30f,.26f,.21f),.45f,0,.35f+.65f*sat((lon-.25f)/.6f));o=add(mul(c0,1-fa),mul(o,fa));}}
  o=mul(o,1.15f);f x=fminf(o.x,fminf(o.y,o.z)),of=x<.08f?x-6.25f*x*x:.04f;o=sub(o,V3(of,of,of));f p=fmx(o.x,fmx(o.y,o.z));if(p>=.76f){f e=1-.0576f/(p+.24f-.76f);o=mul(o,e/p);f gg=1-1/(.15f*(p-e)+1);o=add(mul(o,1-gg),V3(e*gg,e*gg,e*gg));}
  out[3*k]=o.x;out[3*k+1]=o.y;out[3*k+2]=o.z;}}
