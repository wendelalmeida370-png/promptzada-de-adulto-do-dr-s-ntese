// how many faces are told apart: today's 14 genes -> 20 blobs, against the design's axes; and parent/child
const fs=require('fs'),R=process.argv[2];global.window={G:{}};const G=window.G;G.worldHooks=[];G.hex2rgb=h=>{const n=parseInt(h.slice(1),16);return[n>>16,n>>8&255,n&255]};G.clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
for(const f of['genoma','feicao'])new Function('window',fs.readFileSync(R+'/js/'+f+'.js','utf8'))(window);
const Ge=G.Genoma,F=G.Feicao,X=F.IDX;
// landmarks on today's face (m)
const LM=[[0,1.76,.087],[0,1.728,.111],[0,1.712,.116],[0,1.69,.125],[0,1.663,.143],[0,1.64,.111],[.0166,1.656,.115],[0,1.622,.114],[0,1.6145,.102],[0,1.604,.111],[.0232,1.6145,.104],[0,1.585,.108],[0,1.567,.109],[0,1.556,.10],[.062,1.592,.012],[.053,1.6716,.07],[.09,1.67,0],[.0371,1.7036,.107],[.021,1.703,.1],[.058,1.703,.09],[.03,1.731,.102],[.07,1.73,.05],[.093,1.72,-.03],[.093,1.7,-.013],[.045,1.63,.08]];
const civs=['nordico','grego','romano','egipcio','asteca'];const N=1500;
function shape(v){const o=F.of(v);const D=[];for(const p of LM){const d=[0,0,0];for(let k=0;k<20;k++){const w=o.w[k];if(!w)continue;const q=F.at(k,...p);for(let a=0;a<3;a++)d[a]+=w*q[a]*1000}D.push(...d)}return D}
const all=[];for(let i=1;i<=N;i++){const c=civs[i%5];const v={id:i,g:i&1?'m':'f',age:30,genoma:Ge.founder(i,c,0,777)};all.push({c,g:v.genoma,s:shape(v)})}
const dist=(a,b)=>{let s=0;for(let i=0;i<a.length;i++)s+=(a[i]-b[i])**2;return Math.sqrt(s/LM.length)};
function med(l){l.sort((a,b)=>a-b);return l[l.length>>1]}
const ds=[];for(let i=0;i<4000;i++){const a=all[(i*7)%N],b=all[(i*7+5*(1+i%137))%N];if(a!==b&&a.c===b.c)ds.push(dist(a.s,b.s))}
console.log('hoje: distancia mediana entre dois do mesmo povo (mm rms nos 25 pontos)',med(ds).toFixed(2),'p5',ds[ds.length*.05|0].toFixed(2));
// PCA dims
const M=LM.length*3,mean=new Float64Array(M);for(const a of all)a.s.forEach((x,i)=>mean[i]+=x/N);const C=[];for(let i=0;i<M;i++){C[i]=new Float64Array(M);}for(const a of all)for(let i=0;i<M;i++)for(let j=0;j<M;j++)C[i][j]+=(a.s[i]-mean[i])*(a.s[j]-mean[j])/N;
let tr=0,tr2=0;for(let i=0;i<M;i++){tr+=C[i][i];for(let j=0;j<M;j++)tr2+=C[i][j]**2}console.log('hoje: eixos efetivos (participação)',(tr*tr/tr2).toFixed(1));
// per landmark sd
console.log('sd (mm) por ponto x,y,z:',['trichion','glabela','nasio','rinio','ponta','subnas','asa','labio sup','estomio','labio inf','canto boca','sulco','pogonio','menton','gonio','malar','zigio','olho','canto int','canto ext','sobranc','tempora','cranio','orelha','bochecha'].map((n,i)=>n+' '+[0,1,2].map(a=>Math.sqrt(C[i*3+a][i*3+a]).toFixed(1)).join('/')).join(' | '));
// monte carlo with K independent axes in units of what the eye can tell (sd/jnd=r), memory threshold T
function rnd(){let u=0;while(!u)u=Math.random();return Math.sqrt(-2*Math.log(u))*Math.cos(6.283*Math.random())}
function look(K,r,T){let c=0;const P=400000;for(let i=0;i<P;i++){let s=0;for(let k=0;k<K;k++)s+=(rnd()*r*1.4142)**2;if(Math.sqrt(s)<T)c++}return c/P}
for(const [n,K,r] of [['hoje perto (7 eixos, r 1.2)',7,1.2],['novo a 15 m (10 eixos r1)',10,1],['novo a 5 m (18, r1.2)',18,1.2],['novo a 1.5 m (36, r1.4)',36,1.4]]){console.log(n,'T=3:',look(K,r,3),'T=4:',look(K,r,4),'T=5',look(K,r,5))}
// kinship: K axes additive diploid; nearest-parent test (is the child nearer its own parents' pair than a random pair of the same people), extra major genes
function kin(K,noise){let hit=0,h1=0;const P=6000;for(let i=0;i<P;i++){const mk=()=>Array.from({length:K},()=>[rnd(),rnd()]);const m=mk(),f=mk(),q=mk(),c=m.map((g,k)=>[g[Math.random()*2|0],f[k][Math.random()*2|0]]);const ph=g=>g.map(a=>(a[0]+a[1])/1.4142+rnd()*noise);const pc=ph(c),pm=ph(m),pf=ph(f),pq=ph(q);const d=(a,b)=>a.reduce((s,x,k)=>s+(x-b[k])**2,0);if(d(pc,pm)<d(pc,pq))hit++;}return hit/P}
for(const [K,no] of [[7,.7],[20,.7],[36,.7],[36,1.2]])console.log('filho mais perto da mae que de uma estranha: eixos',K,'ruido do olho',no,kin(K,no).toFixed(3));
