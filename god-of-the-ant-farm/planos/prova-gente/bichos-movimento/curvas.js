const {FA,D,B,SPD,form,st0,THREE,G,I4,sp0,LEGS}=require('./lib.js');
const deg=x=>(x*180/Math.PI);
function joint(R,b){const e=R[b].elements;return [e[12],e[13],e[14]];}
function ang(a,b,c){const u=[a[1]-b[1],a[2]-b[2]],v=[c[1]-b[1],c[2]-b[2]];return deg(Math.acos((u[0]*v[0]+u[1]*v[1])/Math.hypot(...u)/Math.hypot(...v)));}
for(const [k,v] of [['cavalo',1.2],['cavalo',3.4],['cavalo',5.5],['wolf',1.0],['wolf',2.2],['wolf',3.56],['gato',.5],['tiger',1.1],['tiger',4.5],['vaca',.59],['elephant',.76],['elephant',2.05],['deer',1.08],['deer',4.5],['giraffe',.92],['camel',.92],['camel',2.59]]){
 const f=form(k),sc=G.Fauna3D.scaleOf(k),LL=(f.J[B.flL0*3+1]+f.J[B.hlL0*3+1])/2;const g=FA.gaitOf(v/sc,LL,f.meta.pillar,f.meta.hop);const N=48;
 const y=[],hy=[],pitch=[],roll=[],hip=[],kn=[],el=[],ca=[],down=LEGS.map(()=>[]);
 const y3=LEGS.map(L=>f.J[B[L+'3']*3+1]);
 for(let i=0;i<N;i++){const R=FA.quad(THREE,I4,f,sp0,st0({v:v/sc,ph:i/N,kind:k}));
  y.push(joint(R,0)[1]);hy.push(joint(R,B.head)[1]);const e=R[0].elements;pitch.push(deg(Math.atan2(-e[9],e[10])));roll.push(deg(Math.atan2(e[1],e[0])));
  const J=L=>[0,1,2,3].map(q=>joint(R,B[L+q]));const h=J('hlL'),fr=J('flL');hip.push(ang([0,h[0][1]+1,h[0][2]],h[0],h[1]));kn.push(ang(h[0],h[1],h[2]));ca.push(ang(fr[1],fr[2],fr[3]));el.push(ang(fr[0],fr[1],fr[2]));
  }
 const Gt={walk:{off:[.25,.75,0,.5],duty:.62},trot:{off:[0,.5,.5,0],duty:.46},gallop:{off:[.55,.45,0,.1],duty:.34}}[g];
 const line=LEGS.map((L,q)=>{let s='';for(let i=0;i<N;i++){let u=i/N+Gt.off[q];u-=Math.floor(u);s+=u<Gt.duty?'#':'.';}return '   '+['LF','RF','LH','RH'][q]+' '+s;}).join('\n');
 const r=a=>`${(Math.min(...a)).toFixed(1)}..${Math.max(...a).toFixed(1)} (Δ${(Math.max(...a)-Math.min(...a)).toFixed(1)})`,rc=a=>((Math.max(...a)-Math.min(...a))*100).toFixed(1)+'cm';
 console.log(`${k} ${v} m/s → ${g} passada ${(FA.strideOf(g,LL)*sc).toFixed(2)}m ${(v/FA.strideOf(g,LL)/sc).toFixed(2)}Hz\n${line}\n   tronco sobe/desce ${rc(y)} cabeça ${rc(hy)} arfagem ${r(pitch)} rolagem ${r(roll)}\n   quadril ${r(hip)} joelho ${r(kn)} cotovelo ${r(el)} carpo ${r(ca)}`);
}
// salto da pose na troca de andar
console.log('SALTO na troca: maior deslocamento de um pe entre dois quadros, mesma fase');
for(const k of ['cavalo','wolf','deer','tiger','elephant','vaca','gato']){const f=form(k),LL=(f.J[B.flL0*3+1]+f.J[B.hlL0*3+1])/2,V=Math.sqrt(9.8*LL);
 for(const [a,b,n] of [[.41,.43,'passo>trote'],[1.24,1.26,'trote>galope']]){ if(f.meta.pillar)continue;let m=0,mb=0;for(let i=0;i<48;i++){const P=v=>{const R=FA.quad(THREE,I4,f,sp0,st0({v,ph:i/48,kind:k}));return [...LEGS.map(L=>joint(R,B[L+'3'])),joint(R,0)].map(x=>x.slice());};const p=P(a*V),q=P(b*V);for(let l=0;l<4;l++)m=Math.max(m,Math.hypot(p[l][1]-q[l][1],p[l][2]-q[l][2]));mb=Math.max(mb,Math.abs(p[4][1]-q[4][1]));}
 console.log('  ',k,n,(m*100).toFixed(0)+' cm; perna',(LL*100).toFixed(0),'cm; tronco',(mb*100).toFixed(1));}}
