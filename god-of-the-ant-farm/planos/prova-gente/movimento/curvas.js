const R='/home/user/promptzada-de-adulto-do-dr-s-ntese/.claude/worktrees/sup/god-of-the-ant-farm/';
const L0=require(R+'qa/visual/corpo-rig.js');const{G,THREE,P3,A}=L0;const B=P3.B,D=180/Math.PI;
const v=+process.argv[2]||1.4,st=v>2.2?'run':'walk',fps=240,dt=1/fps,N=20;
const L=Object.assign({},L0.LOOK,{plant:[{on:0},{on:0}],s:1,ground:0,gnd:null,lod:0});const a=A.memory(),p=A.POSE0(),I={};let z=0;
const rows=[];
const q=(M)=>new THREE.Quaternion().setFromRotationMatrix(M);
// local euler of bone relative to heading frame. forward=+Z world (yaw=PI/2)
function ang(M){const e=M.elements;const X=[e[0],e[1],e[2]],Y=[e[4],e[5],e[6]],Z=[e[8],e[9],e[10]];const n=u=>{const l=Math.hypot(...u);return u.map(x=>x/l)};const x=n(X),y=n(Y),zz=n(Z);
 return {yaw:Math.atan2(zz[0],zz[2])*D,pitch:Math.atan2(y[2],y[1])*D,roll:Math.atan2(x[1],Math.hypot(x[0],x[2]))*D};}
let f=Ga=G.Gait;
for(let i=0;i<8*fps;i++){z+=v*dt;Object.assign(I,{st,t:i*dt,sp:v,yaw:Math.PI/2,yawV:0,acc:0,X:0,Z:z,ground:0,s:1,run:0,walk:0,id:7});A.drive(a,I,p,L,dt);const M=P3.rig(0,0,z,Math.PI/2,p,L);
 if(i>4*fps){const ph=a.ph-Math.floor(a.ph);const g=k=>ang(M[k]);const ps=k=>{const e=M[k].elements;return[e[12],e[13],e[14]-z]};
 const pel=g(B.pel),ch=g(B.chest),hd=g(B.head),th=g(B.thL),sh=g(B.snL),ft=g(B.ftL),ar=g(B.shL),fa=g(B.faL);const pp=ps(B.pel),hp=ps(B.head);
 rows.push([ph,pp[1]*1,pp[0],pel.pitch,pel.roll,pel.yaw,ch.pitch,ch.roll,ch.yaw,hd.pitch,hd.roll,hd.yaw,-(th.pitch),0,ft.pitch,ar.pitch,fa.pitch,p.hipL*D,p.knL*D,p.anL*D,p.shLp*D,p.elL*D,p.lean*D,p.twist*D,L.plant[0].on?1:0,
 Math.atan2(M[B.thL].elements[6],M[B.thL].elements[5])*D, Math.atan2(M[B.snL].elements[6],M[B.snL].elements[5])*D]);}}
const H=['ph','pelY','pelX','pelTilt','pelList','pelRot','chTilt','chList','chRot','hdTilt','hdList','hdRot','-','-','footP','armP','foreP','hipK','knK','anK','shLp','elL','lean','twist','on','thigh','shank'];
const bins=Array.from({length:N},()=>null);for(const r of rows){const b=Math.floor(r[0]*N);if(!bins[b])bins[b]=r;}
const show=['pelY','pelX','pelTilt','pelList','pelRot','chTilt','chList','chRot','hdTilt','hdList','hdRot','hipK','thigh','shank','footP','armP','foreP','elL','on'];
console.log('v',v,'cad',(Ga.freq(v,1,st=='run'?1:0)*120).toFixed(0));console.log('u%   '+show.map(s=>s.padStart(7)).join(''));
bins.forEach((r,i)=>r&&console.log(String(Math.round(i*100/N)).padStart(3)+'  '+show.map(s=>{const x=r[H.indexOf(s)];return(s[0]=='p'&&s.length==4&&s!='pelY'?x*100:x).toFixed(s=='pelY'?3:1).padStart(7)}).join('')));
