const {FA,D,B,SPD,form,st0,THREE,G,I4,sp0,LEGS}=require('./lib.js');
const ks=Object.keys(D.species).filter(k=>D.species[k].fam==='quad'&&form(k).meta.fam==='quad');
console.log('species',Object.keys(D.species).length,'quad',ks.length);
console.log('kind | perna m (cena) | v passeio m/s | Fr2 | passo | Hz | v corrida | gait | Hz | corr/bl s | sc');
for(const k of ks){const f=form(k),sc=G.Fauna3D.scaleOf(k),LL0=(f.J[B.flL0*3+1]+f.J[B.hlL0*3+1])/2,LL=LL0*sc;const s=SPD[k];if(!s)continue;
 const o=[];for(const w of [s.sp,s.run]){const v=w*4*0.27;const g=FA.gaitOf(v,LL,f.meta.pillar,f.meta.hop),gp=f.meta.hop?'hop':FA.gaitOf(v/sc,LL0,f.meta.pillar);const S=FA.strideOf(g,LL);o.push(v.toFixed(2)+' m/s Fr²='+(v*v/9.8/LL).toFixed(2)+' '+g+(gp!==g?'!='+gp:'')+' '+(v/S).toFixed(2)+'Hz');}
 console.log(k.padEnd(12),LL.toFixed(2),'|',o.join(' | '),'| H',(f.meta.H*sc).toFixed(2),'L',(f.meta.L*sc).toFixed(2),'sc',sc.toFixed(2));}
