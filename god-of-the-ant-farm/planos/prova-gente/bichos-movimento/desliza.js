// o que o jogo faz a cada quadro (people3d.js 2370, 2200): pe no mundo durante o apoio
const {FA,D,B,SPD,form,st0,THREE,G,sp0,LEGS}=require('./lib.js');const TAU=Math.PI*2;
function vida(k,cam,T){const f=form(k),J=f.J,LL=(J[B.flL0*3+1]+J[B.hlL0*3+1])/2;let s={X:0,Z:0,yaw:0,v:0,fph:0};let x=0,z=0;const dt=1/60;const last=[null,null,null,null];const slip=[0,0,0,0];let maxr=0;let per=[];
 for(let n=0;n<T*60;n++){const [vx,vz]=cam(n*dt);x+=vx*dt;z+=vz*dt;const dx=x-s.X,dz=z-s.Z,dist=Math.hypot(dx,dz);if(dist>.002){let da=Math.atan2(dz,dx)-s.yaw;while(da>Math.PI)da-=TAU;while(da<-Math.PI)da+=TAU;s.yaw+=da*(1-Math.exp(-8*dt));}
  const v=dist/dt;s.v+=(v-s.v)*(1-Math.exp(-6*dt));s.X=x;s.Z=z;const g=s.v<.04?'walk':FA.gaitOf(s.v,LL,f.meta.pillar,f.meta.hop);s.fph+=dt*s.v/FA.strideOf(g,LL);
  const m=new THREE.Matrix4().makeTranslation(x,0,z).multiply(new THREE.Matrix4().makeRotationY(-s.yaw)).multiply(new THREE.Matrix4().makeRotationY(Math.PI/2));
  const R=FA.quad(THREE,m,f,sp0,st0({v:s.v,ph:s.fph,kind:k,t:n*dt}));
  LEGS.forEach((L,q)=>{const e=R[B[L+'3']].elements;const y3=J[B[L+'3']*3+1];const GT={walk:[[.25,.75,0,.5],.62],trot:[[0,.5,.5,0],.46],gallop:[[.55,.45,0,.1],.34]}[g];let u=s.fph+GT[0][q];u-=Math.floor(u);const on=u<GT[1]&&u>1e-3;const p=[e[12],e[14]];if(on&&last[q]){const d=Math.hypot(p[0]-last[q][0],p[1]-last[q][1]);slip[q]+=d;maxr=Math.max(maxr,d/dt);}last[q]=on?p:null;});}
 return {tot:slip.map(a=>(a*100).toFixed(0)+'cm').join(' '),pico:maxr.toFixed(2)+' m/s'};}
for(const k of ['cavalo','wolf','vaca']){const v=k==='vaca'?.6:1;
 console.log(k,'reto constante 4s',vida(k,t=>[v,0],4));
 console.log(k,'parte de 0, 4 s, para',vida(k,t=>t<1||t>3?[0,0]:[v,0],4));
 console.log(k,'vira 90 graus andando',vida(k,t=>t<2?[v,0]:[0,v],4));
 console.log(k,'vira 180',vida(k,t=>t<2?[v,0]:[-v,.01],4));
}
