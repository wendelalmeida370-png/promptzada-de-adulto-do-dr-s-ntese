const {FA,D,B,form,st0,THREE,G,I4,sp0}=require('./lib.js');const fs=require('fs');
const lista=[['cavalo',1.2],['cavalo',3.4],['cavalo',5.6],['wolf',1.0],['wolf',3.6],['tiger',1.1],['tiger',4.5],['vaca',.6],['elephant',1.2],['deer',4.5],['giraffe',1.2],['galinha',.5]];const N=8;const out=[];
for(const [k,v] of lista){const sp=D.species[k];if(!sp)continue;const f=form(k);const m=G.Fauna3D.unpack(D.meshes[sp.mesh]);const J=f.J;
 for(let i=0;i<N;i++){const fam=f.meta.fam;const R=(FA[fam]||FA.quad)(THREE,I4,f,sp0,st0({v,ph:i/N,kind:k}));const e=R.map(r=>r.elements);const P=new Float32Array(m.n*3);
  for(let q=0;q<m.n;q++){const x=m.pos[q*3],y=m.pos[q*3+1],z=m.pos[q*3+2];for(let c=0;c<4;c++){const w=m.bw[q*4+c]/255;if(!w)continue;const b=m.bi[q*4+c],E=e[b],px=x-J[b*3],py=y-J[b*3+1],pz=z-J[b*3+2];for(let a=0;a<3;a++)P[q*3+a]+=w*(E[a]*px+E[4+a]*py+E[8+a]*pz+E[12+a]);}}
  out.push({k,v,i,H:f.meta.H,L:f.meta.L,P:Array.from(P,x=>+x.toFixed(3)),idx:Array.from(m.idx)});}}
fs.writeFileSync('tira.json',JSON.stringify(out));
