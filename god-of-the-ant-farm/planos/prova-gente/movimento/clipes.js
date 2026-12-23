const {run,L0}=require('./comp.js');const{G,THREE,P3,A}=L0;const B=P3.B;
const C=Object.values(A.CLIPS).filter(c=>!/~m$/.test(c.id));
const LEG=new Set(A.LEGS);const st={n:C.length,legs:0,stance:0,wrist:0,shy:0,head:0,shift:0,tilt:0,pel:0,gripvar:0};let nk=[],sync=[],chs=[],lag=[];const by={};
for(const c of C){const ks=Object.entries(c.keys).filter(([j,k])=>k.length>2||(k.length==2&&k[0][1]!=k[1][1]));const mv=ks.map(k=>k[0]);
if(mv.some(j=>LEG.has(j)&&j!='shift'))st.legs++;if(c.stance)st.stance++;if(mv.includes('wrist')||mv.includes('wristL'))st.wrist++;if(mv.includes('shRy')||mv.includes('shLy'))st.shy++;if(mv.includes('shift'))st.shift++;if(mv.includes('tilt')||mv.includes('sway'))st.tilt++;if(mv.some(j=>/^pel/.test(j)))st.pel++;if(mv.includes('grip')||mv.includes('gripL'))st.gripvar++;
chs.push(mv.length);for(const[,k]of ks)nk.push(k.length);
// synchrony: extreme time of every channel; share of channels whose main extreme falls at the same time as another's
const ex=ks.map(([j,k])=>{let m=0,mu=0;const m0=k.reduce((s,p)=>s+p[1],0)/k.length;for(const p of k)if(Math.abs(p[1]-m0)>m){m=Math.abs(p[1]-m0);mu=p[0];}return mu;});if(ex.length>2){let s=0;for(let i=0;i<ex.length;i++)if(ex.some((e,j)=>j!=i&&Math.abs(e-ex[i])<1e-3))s++;sync.push(s/ex.length);}
// key time grid
const T=new Set();let tot=0;for(const[,k]of ks)for(const p of k){T.add(p[0].toFixed(3));tot++;}lag.push(tot/Math.max(1,T.size));}
const med=a=>a.slice().sort((x,y)=>x-y)[a.length>>1],mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
console.log(st,'canais que mexem: med',med(chs),'chaves/canal med',med(nk),'média',mean(nk).toFixed(1),'canais com extremo sincronizado',mean(sync).toFixed(2),'chaves por instante',mean(lag).toFixed(1));
const byf={};for(const c of C){const p=c.id.split('-')[0];byf[p]=(byf[p]||0)+1;}console.log(JSON.stringify(byf));
// Center of mass: segment masses (Winter): head+neck .081, trunk .497, upper arm .028, forearm .016, hand .006, thigh .1, shank .0465, foot .0145
const pt=(M,b,x,y,z)=>{const e=M[b].elements;return[e[0]*x+e[4]*y+e[8]*z+e[12],e[1]*x+e[5]*y+e[9]*z+e[13],e[2]*x+e[6]*y+e[10]*z+e[14]]};
function com(M){const S=[[.081,pt(M,B.head,0,.08,0)],[.355,pt(M,B.chest,0,.25,0)],[.142,pt(M,B.pel,0,0,0)]];for(let k=0;k<2;k++)S.push([.028,pt(M,B.shL+k,0,-.13,0)],[.016,pt(M,B.faL+k,0,-.12,0)],[.006,pt(M,B.hdL+k,0,-.06,0)],[.1,pt(M,B.thL+k,0,-.19,0)],[.0465,pt(M,B.snL+k,0,-.17,0)],[.0145,pt(M,B.ftL+k,0,-.03,.03)]);let w=0,c=[0,0,0];for(const[m,p]of S){w+=m;for(let i=0;i<3;i++)c[i]+=m*p[i];}return c.map(x=>x/w);}
const out=[];
for(const c of C){if(c.feet!=='plant'||c.base!=='idle')continue;const L=Object.assign({},L0.LOOK,{plant:[{on:0},{on:0}],s:1,ground:0,gnd:null,lod:0,held:null,inv:null});const a=A.memory(),p=A.POSE0(),I={};let worst=0,cn=0,lat=0,peak=0,prev=null,pv=null,pa=null;let mxz=-9,mnz=9;
for(let i=0;i<60*(2+Math.min(8,c.dur));i++){const t=i/60;Object.assign(I,{st:c.id,t,sp:0,yaw:Math.PI/2,X:0,Z:0,yawV:0,acc:0,ground:0,s:1,id:7,clock:t});A.drive(a,I,p,L,1/60);const M=P3.rig(0,0,0,Math.PI/2,p,L);if(i<120)continue;const g=com(M);const ps=[];for(let k=0;k<2;k++){ps.push(pt(M,B.ftL+k,0,-.044,-.062),pt(M,B.ftL+k,0,-.044,.19));}const z0=Math.min(...ps.map(q=>q[2])),z1=Math.max(...ps.map(q=>q[2]));const d=Math.max(g[2]-z1,z0-g[2],0);worst=Math.max(worst,d);if(d>0)cn++;const m=(g[2]-z0)/(z1-z0);mxz=Math.max(mxz,m);mnz=Math.min(mnz,m);}
out.push([c.id,+(worst*100).toFixed(1),+mnz.toFixed(2),+mxz.toFixed(2)]);}
const badc=out.filter(o=>o[1]>0);console.log('clipes de pé',out.length,'com o centro de massa fora dos pés',badc.length,badc.sort((a,b)=>b[1]-a[1]).slice(0,14).join(' | '));
console.log('faixa media do CM na base',mean(out.map(o=>o[2])).toFixed(2),mean(out.map(o=>o[3])).toFixed(2));
