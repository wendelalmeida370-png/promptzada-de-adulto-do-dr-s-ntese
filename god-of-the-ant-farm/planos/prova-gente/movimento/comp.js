const R='/home/user/promptzada-de-adulto-do-dr-s-ntese/.claude/worktrees/sup/god-of-the-ant-farm/';
const L0=require(R+'qa/visual/corpo-rig.js');const{G,THREE,P3,A}=L0;const B=P3.B,D=180/Math.PI,Ga=G.Gait;
function run(v,s=1,extra={}){const fps=240,dt=1/fps;const L=Object.assign({},L0.LOOK,{plant:[{on:0},{on:0}],s,ground:0,gnd:null,lod:0},extra.L||{});const a=A.memory(),p=A.POSE0(),I={};let z=0;const st=v>2.2*Math.sqrt(s)?'run':'walk';const N=100;const acc=Array.from({length:N},()=>({n:0,k:0,t:0,an:0,h:0,he:0,fp:0}));const pops=[];let lk=null;
for(let i=0;i<8*fps;i++){z+=v*dt;Object.assign(I,{st,t:i*dt,sp:v,yaw:Math.PI/2,yawV:0,acc:0,X:0,Z:z,ground:0,s,run:0,walk:0,id:7,porte:extra.porte,clock:i*dt});A.drive(a,I,p,L,dt);const M=P3.rig(0,0,z,Math.PI/2,p,L);if(i<3*fps)continue;
const ph=a.ph-Math.floor(a.ph),b=Math.min(N-1,Math.floor(ph*N));const e=M[B.thL].elements,n=M[B.snL].elements,f=M[B.ftL].elements;const th=Math.atan2(e[6],e[5])*D,sh=Math.atan2(n[6],n[5])*D,fp=Math.atan2(-f[9],Math.hypot(f[8],f[10]))*D;const o=acc[b];o.n++;o.k+=sh-th;o.t+=-th;o.an+=sh-fp;o.h+=M[B.pel].elements[13]/s;o.fp+=fp;o.he+=(f[5]*-0.044+f[9]*-0.062+f[13]);}
return acc.map(o=>({k:o.k/o.n,t:o.t/o.n,an:o.an/o.n,h:o.h/o.n,fp:o.fp/o.n,he:o.he/o.n*100}));}
module.exports={run,L0};
if(require.main===module){
// Winter natural cadence knee flexion, thigh, ankle (dorsi+), approx from normative tables each 10%
const REF={k:[4,16,17,10,5,9,34,62,57,23,4],an:[-1,-5,4,7,9.5,5,-17,-8,0,0,-1],t:[20,19,11,2,-7,-13,-10,6,20,25,20]};
for(const v of [0.9,1.2,1.4,1.6,1.9]){const r=run(v);console.log('v',v);for(const c of ['k','an','t'])console.log(' ',c,Array.from({length:20},(_,i)=>r[i*5][c].toFixed(0).padStart(4)).join(''));console.log('  he',Array.from({length:20},(_,i)=>r[i*5].he.toFixed(1).padStart(5)).join(''));
let e=0;for(let i=0;i<10;i++)e+=(r[i*10].k-REF.k[i])**2;console.log('  rms joelho',Math.sqrt(e/10).toFixed(1));}
console.log('ref k',REF.k.join(' '),'| an',REF.an.join(' '),'| t',REF.t.join(' '));}
