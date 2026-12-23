// ensaio: a tunica romana (dois retangulos cosidos) caindo num corpo de capsulas, XPBD em passos miudos, 1 fio
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <time.h>
typedef struct{float x,y,z;}V; static V add(V a,V b){return(V){a.x+b.x,a.y+b.y,a.z+b.z};}static V sub(V a,V b){return(V){a.x-b.x,a.y-b.y,a.z-b.z};}static V mul(V a,float s){return(V){a.x*s,a.y*s,a.z*s};}static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static V crs(V a,V b){return(V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}static float len(V a){return sqrtf(dot(a,a));}static V nrm(V a){float l=len(a);return l>1e-9f?mul(a,1/l):a;}
static float ang=1.45f; // braco: 1.45 rad para fora -> 0.24
static float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;}
static float cap(V p,V a,V b,float r0,float r1){V ab=sub(b,a),d=sub(p,a);float t=dot(d,ab)/dot(ab,ab);t=t<0?0:t>1?1:t;return len(sub(d,mul(ab,t)))-(r0+(r1-r0)*t);}
static float ell(V p,V c,V r){V q=sub(p,c);V a={q.x/r.x,q.y/r.y,q.z/r.z},b={a.x/r.x,a.y/r.y,a.z/r.z};float k0=len(a),k1=len(b);return k1>1e-9f?k0*(k0-1)/k1:-fminf(r.x,r.z);}
static float body(V p){ V q=p; q.x=fabsf(q.x);
 float d=ell(q,(V){0,1.26f,0},(V){.155f,.24f,.105f}); d=smin(d,ell(q,(V){.075f,1.36f,.0f},(V){.10f,.13f,.10f}),.05f);
 d=smin(d,ell(q,(V){0,.95f,-.01f},(V){.165f,.16f,.115f}),.09f);
 d=smin(d,cap(q,(V){0,1.44f,-.01f},(V){.17f,1.415f,-.01f},.055f,.05f),.05f);
 d=smin(d,cap(q,(V){0,1.44f,-.015f},(V){0,1.58f,.01f},.055f,.052f),.03f);
 d=smin(d,ell(q,(V){0,1.68f,.01f},(V){.075f,.11f,.092f}),.02f);
 V s={.18f,1.41f,-.01f},e={s.x+sinf(ang)*.29f,s.y-cosf(ang)*.29f,-.01f},w={e.x+sinf(ang)*.26f,e.y-cosf(ang)*.26f,.02f};
 d=smin(d,cap(q,s,e,.052f,.04f),.03f); d=smin(d,cap(q,e,w,.04f,.028f),.01f); d=smin(d,cap(q,w,add(w,mul(nrm(sub(w,e)),.15f)),.03f,.022f),.01f);
 d=smin(d,cap(q,(V){.09f,.9f,0},(V){.095f,.49f,.01f},.082f,.052f),.03f); d=smin(d,cap(q,(V){.095f,.49f,.01f},(V){.1f,.08f,-.01f},.052f,.035f),.02f); d=smin(d,cap(q,(V){.1f,.04f,-.03f},(V){.11f,.03f,.15f},.035f,.03f),.02f); return d;}
static V bgrad(V p){float e=.002f;return nrm((V){body((V){p.x+e,p.y,p.z})-body((V){p.x-e,p.y,p.z}),body((V){p.x,p.y+e,p.z})-body((V){p.x,p.y-e,p.z}),body((V){p.x,p.y,p.z+e})-body((V){p.x,p.y,p.z-e})});}
#define HB 262144
static int head[HB];
static V*P0=0;static int W0,H0;static double SEC=0;
static int run(int c,char**a,int lev,int nlev){ float sp=c>1?atof(a[1]):.01f, larg=c>2?atof(a[2]):1.10f, comp=c>3?atof(a[3]):1.05f; float belt=c>4?atof(a[4]):1; float bend=c>5?atof(a[5]):2e-3f;for(int e=0;e<lev;e++)bend*=.12f; const char*out=c>6?a[6]:"t.ppm";
 int W=(int)(larg/sp)+1,H=(int)(comp/sp)+1;if(lev){W=2*W0-1;H=2*H0-1;for(int e=0;e<lev;e++)sp*=.5f;}int N=2*W*H; V*p=malloc(N*sizeof(V)),*q=malloc(N*sizeof(V)),*v=calloc(N,sizeof(V)); int*nx=malloc(N*sizeof(int));
 #define ID(s,i,j) ((s)*W*H+(j)*W+(i))
 for(int s=0;s<2;s++)for(int j=0;j<H;j++)for(int i=0;i<W;i++){float x=(i-(W-1)*.5f)*sp;p[ID(s,i,j)]=(V){x,1.53f-j*sp,(s?-.14f:.13f)};}
 if(lev){for(int s=0;s<2;s++)for(int j=0;j<H;j++)for(int i=0;i<W;i++){int i0=i/2,j0=j/2,i1=(i+1)/2,j1=(j+1)/2;V A=add(add(P0[s*W0*H0+j0*W0+i0],P0[s*W0*H0+j0*W0+i1]),add(P0[s*W0*H0+j1*W0+i0],P0[s*W0*H0+j1*W0+i1]));p[ID(s,i,j)]=mul(A,.25f);}}
 int cap_=N*8,M=0;int*ca=malloc(cap_*4),*cb=malloc(cap_*4);float*cd=malloc(cap_*4),*cc=malloc(cap_*4);
 #define C(A,B,D,K) {ca[M]=A;cb[M]=B;cd[M]=D;cc[M]=K;M++;}
 for(int s=0;s<2;s++)for(int j=0;j<H;j++)for(int i=0;i<W;i++){int k=ID(s,i,j);if(i<W-1)C(k,k+1,sp,1e-8f);if(j<H-1)C(k,k+W,sp,1e-8f);if(i<W-1&&j<H-1){C(k,k+W+1,sp*1.41421f,3e-5f);C(k+1,k+W,sp*1.41421f,3e-5f);}if(i<W-2)C(k,k+2,sp*2,bend);if(j<H-2)C(k,k+2*W,sp*2,bend);}
 int M0=M; int neck=(int)(.125f/sp),arm=(int)(.27f/sp);
 for(int i=0;i<W;i++)if(abs(i-W/2)>neck)C(ID(0,i,0),ID(1,i,0),0,1e-8f); for(int j=arm;j<H;j++){C(ID(0,0,j),ID(1,0,j),0,1e-8f);C(ID(0,W-1,j),ID(1,W-1,j),0,1e-8f);}
 float mass=.25f*sp*sp,w=1/mass; (void)0; int beltj=(int)(.48f/sp); // cinto: a linha do pano puxada para a cintura
 clock_t t0=clock(); int fr=lev?(lev==1?60:36):420,NS=lev?(lev==1?24:36):16; float h=1/60.f/NS; float gap=.004f;
 for(int f=0;f<fr;f++){ if(0){float ym=0;for(int i=0;i<W;i++)ym+=p[ID(0,i,0)].y;float g=0;int gn=0;for(int m=M0;m<M;m++){g+=len(sub(p[ca[m]],p[cb[m]]));gn++;}fprintf(stderr,"f%d topo %.3f costura %.4f meio(%.2f %.2f %.2f)\n",f,ym/W,g/gn,p[ID(0,W/4,0)].x,p[ID(0,W/4,0)].y,p[ID(0,W/4,0)].z);} float T=lev?20.f+f/60.f:f/60.f; float u=(T-1.2f)/1.8f;u=u<0?0:u>1?1:u;u=u*u*(3-2*u);ang=1.45f+(0.22f-1.45f)*u; float seam=T<.8f?1-T/.8f:0; float bt=(T-3.4f)/1.f;bt=bt<0?0:bt>1?1:bt;
  for(int s=0;s<NS;s++){ float dm=expf(-((f>300||lev)?6.f:2.f)*h);
   for(int k=0;k<N;k++){q[k]=p[k];v[k].y-=(T<.8f?0.f:(T>2.4f&&T<3.2f)?22.f:9.81f)*h;v[k]=mul(v[k],dm);float l=len(v[k]);if(l>4)v[k]=mul(v[k],4/l);p[k]=add(p[k],mul(v[k],h));}
   float ih=1/(h*h); for(int mm=0;mm<M;mm++){int m=((f*NS+s)&1)?M-1-mm:mm;V d=sub(p[ca[m]],p[cb[m]]);float l=len(d);float r=m>=M0?cd[m]+seam*.27f:cd[m];if(m>=M0&&l<=r+1e-6f)continue;if(l<1e-9f)continue;float g=(l-r)/(2*w+cc[m]*ih)/l*w;V x=mul(d,g);p[ca[m]]=sub(p[ca[m]],x);p[cb[m]]=add(p[cb[m]],x);}
   if(belt&&bt>0){ // o cinto: uma faixa de 3 cm a 1,03 m aperta para um anel eliptico
    for(int k=0;k<N;k++)if(fabsf(p[k].y-1.03f)<.014f&&fabsf(p[k].x)<.3f){float rx=.162f+.25f*(1-bt),rz=.118f+.25f*(1-bt);float e=sqrtf(p[k].x*p[k].x/(rx*rx)+p[k].z*p[k].z/(rz*rz));if(e>1){p[k].x/=e;p[k].z/=e;} }}
   if(s%2==0){ // o pano contra o pano
    float R=sp*.8f,cs=1/(sp*1.0f);memset(head,-1,sizeof head);
    #define HH(X,Y,Z) ((unsigned)((X)*73856093^(Y)*19349663^(Z)*83492791)&(HB-1))
    for(int k=0;k<N;k++){int X=floorf(p[k].x*cs),Y=floorf(p[k].y*cs),Z=floorf(p[k].z*cs);unsigned hh=HH(X,Y,Z);nx[k]=head[hh];head[hh]=k;}
    for(int k=0;k<N;k++){int X=floorf(p[k].x*cs),Y=floorf(p[k].y*cs),Z=floorf(p[k].z*cs);for(int dx=-1;dx<=1;dx++)for(int dy=-1;dy<=1;dy++)for(int dz=-1;dz<=1;dz++)for(int o=head[HH(X+dx,Y+dy,Z+dz)];o>=0;o=nx[o])if(o>k){V d=sub(p[k],p[o]);float l2=dot(d,d);if(l2<R*R&&l2>1e-12f){int ss=k/(W*H)==o/(W*H),di=abs(k%(W*H)%W-o%(W*H)%W),dj=abs(k%(W*H)/W-o%(W*H)/W);if(ss&&di<2&&dj<2)continue;if(!ss&&(di<2&&dj<2)&&(k%(W*H)/W<3||k%(W*H)%W<2||k%(W*H)%W>W-3))continue;float l=sqrtf(l2);V x=mul(d,.5f*(R-l)/l);p[k]=add(p[k],x);p[o]=sub(p[o],x);}}}}
   for(int k=0;k<N;k++){float d=body(p[k]);if(d<gap){V n=bgrad(p[k]);p[k]=add(p[k],mul(n,gap-d));V mv=sub(p[k],q[k]);V t=sub(mv,mul(n,dot(mv,n)));p[k]=sub(p[k],mul(t,.35f));}if(p[k].y<.01f)p[k].y=.01f;}
   for(int k=0;k<N;k++)v[k]=mul(sub(p[k],q[k]),1/h);}
 }
 double sec=(double)(clock()-t0)/CLOCKS_PER_SEC; float st=0,pen=0;for(int m=0;m<M0;m++)if(cc[m]<1e-7f){float l=len(sub(p[ca[m]],p[cb[m]]))/cd[m]-1;st+=fabsf(l);}for(int k=0;k<N;k++){float d=-body(p[k]);if(d>pen)pen=d;}
 printf("verts %d  tris %d  %.1f s de CPU (%.2f ms/subpasso)  estica medio %.2f%%  dentro da pele %.1f mm\n",N,4*(W-1)*(H-1),sec,1000*sec/(fr*NS),100*st/M0*2,pen*1000);
 SEC+=sec;P0=p;W0=W;H0=H;if(lev<nlev-1)return 0;printf("total %.1f s\n",SEC);
 // figura: 2 vistas, z-buffer
 int PW=1400,PH=1000;float*zb=malloc(PW*PH*4);V*nb=calloc(PW*PH,sizeof(V));unsigned char*im=malloc(PW*PH*3);char*wh=calloc(PW*PH,1);for(int i=0;i<PW*PH;i++)zb[i]=-1e9;
 V*n=calloc(N,sizeof(V));for(int s=0;s<2;s++)for(int j=0;j<H-1;j++)for(int i=0;i<W-1;i++){int k=ID(s,i,j);int t[6]={k,k+W,k+1,k+1,k+W,k+W+1};for(int z=0;z<2;z++){V g=crs(sub(p[t[z*3+1]],p[t[z*3]]),sub(p[t[z*3+2]],p[t[z*3]]));if(s)g=mul(g,-1);for(int y=0;y<3;y++)n[t[z*3+y]]=add(n[t[z*3+y]],g);}}
 for(int vw=0;vw<3;vw++){float th=vw==0?0.0f:vw==1?.9f:3.6f,cs=cosf(th),sn=sinf(th);float S=560,cx=230+vw*465,cy=20;
  #define PX(P) (cx+S*((P).x*cs-(P).z*sn))
  #define PY(P) (cy+S*(1.72f-(P).y))
  #define PZ(P) ((P).x*sn+(P).z*cs)
  // corpo por marcha de raio
  for(int y=0;y<PH;y++)for(int x=(int)cx-230;x<(int)cx+230;x++){if(x<0||x>=PW)continue;float sx=(x-cx)/S,sy=1.72f-(y-cy)/S;V o={sx*cs+sn*.6f,sy,-sx*sn+cs*.6f},d={-sn,0,-cs};float t=0;for(int i=0;i<70;i++){V P=add(o,mul(d,t));float D=body(P);if(D<.0008f){float z=PZ(P);int k=y*PW+x;zb[k]=z;nb[k]=bgrad(P);wh[k]=1;break;}t+=D*.8f;if(t>1.2f)break;}}
  for(int s=0;s<2;s++)for(int j=0;j<H-1;j++)for(int i=0;i<W-1;i++){int k=ID(s,i,j);int t[6]={k,k+W,k+1,k+1,k+W,k+W+1};for(int z=0;z<2;z++){V A=p[t[z*3]],B=p[t[z*3+1]],G=p[t[z*3+2]];float x0=PX(A),y0=PY(A),x1=PX(B),y1=PY(B),x2=PX(G),y2=PY(G);float ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(ar)<1e-6f)continue;int xa=fmaxf(0,floorf(fminf(x0,fminf(x1,x2)))),xb=fminf(PW-1,ceilf(fmaxf(x0,fmaxf(x1,x2)))),ya=fmaxf(0,floorf(fminf(y0,fminf(y1,y2)))),yb=fminf(PH-1,ceilf(fmaxf(y0,fmaxf(y1,y2))));
   for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){float w1=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/ar,w2=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/ar,w0=1-w1-w2;if(w0<-1e-4||w1<-1e-4||w2<-1e-4)continue;float Z=w0*PZ(A)+w1*PZ(B)+w2*PZ(G);int o=y*PW+x;if(Z>zb[o]){zb[o]=Z;V g=nrm(add(add(mul(n[t[z*3]],w0),mul(n[t[z*3+1]],w1)),mul(n[t[z*3+2]],w2)));if(g.x*sn+g.z*cs<0)g=mul(g,-1);nb[o]=g;wh[o]=2;}}}}}
 for(int vw=0;vw<3;vw++){float th=vw==0?0.0f:vw==1?.9f:3.6f,cs=cosf(th),sn=sinf(th);int xo=vw*465;for(int y=0;y<PH;y++)for(int x=xo;x<xo+465&&x<PW;x++){int k=y*PW+x;float r=.80f,g=.84f,b=.88f;if(wh[k]){V N_=nb[k];float vx=N_.x*cs-N_.z*sn,vz=N_.x*sn+N_.z*cs;float l=fmaxf(0,-.55f*vx+.55f*N_.y+.62f*vz);float ao=0;int cn=0;for(int q_=1;q_<9;q_++)for(int e=0;e<12;e++){float aa=e*.5236f;int X=x+cosf(aa)*q_*4,Y=y+sinf(aa)*q_*4;if(X<0||X>=PW||Y<0||Y>=PH)continue;float dz=zb[Y*PW+X]-zb[k];cn++;if(dz>.004f&&dz<.12f)ao+=1;}ao=1-.75f*ao/(cn+1);
   // sombra do sol
   float sh=1;for(int q_=2;q_<60;q_++){int X=x-q_*.9f,Y=y-q_*.9f;if(X<xo||Y<0)break;if(zb[Y*PW+X]>zb[k]+q_*.62f*1.6f/560+.006f){sh=.35f;break;}}
   V C_=wh[k]==1?(V){.62f,.42f,.31f}:(V){.86f,.80f,.68f};float li=.28f*ao*(.7f+.3f*N_.y)+.95f*l*sh*(.5f+.5f*ao);r=C_.x*li;g=C_.y*li;b=C_.z*(li*.95f+.02f);r=powf(r,.4545f);g=powf(g,.4545f);b=powf(b,.4545f);}im[k*3]=fminf(255,r*255);im[k*3+1]=fminf(255,g*255);im[k*3+2]=fminf(255,b*255);}}
 FILE*F=fopen(out,"wb");fprintf(F,"P6 %d %d 255\n",PW,PH);fwrite(im,1,PW*PH*3,F);fclose(F);return 0;}
int main(int c,char**a){int n=c>7?atoi(a[7]):3;for(int l=0;l<n;l++)run(c,a,l,n);}
