const fs=require('fs');global.window={G:{}};new Function('window',fs.readFileSync(process.argv[2]+'/js/bodymesh.js','utf8'))(window);
const D=window.G.BODYMESH,b=s=>Buffer.from(s,'base64');
for(const nm of ['corpoM','corpoF','corpoM_1','corpoM_2']){const m=D.meshes[nm];let p=b(m.pos);p=new Uint16Array(p.buffer.slice(p.byteOffset,p.byteOffset+p.length));const z=b(m.zone);let ix=b(m.idx);ix=new Uint16Array(ix.buffer.slice(ix.byteOffset,ix.byteOffset+ix.length));
let nb=b(m.nor);nb=new Int8Array(nb.buffer.slice(nb.byteOffset,nb.byteOffset+nb.length));
const V=[];for(let i=0;i<m.n;i++)V.push([0,1,2].map(k=>m.lo[k]+p[i*3+k]*m.sc[k]));
let face=0,head=0,el=[],mx=0,bad=0,ang=[];let val=new Map();let zc={};
for(let t=0;t<ix.length;t+=3){const T=[ix[t],ix[t+1],ix[t+2]],Q=T.map(i=>V[i]);const c=[0,1,2].map(k=>(Q[0][k]+Q[1][k]+Q[2][k])/3);zc[z[T[0]]]=(zc[z[T[0]]]||0)+1;if(z[T[0]]!==0)continue;if(c[1]>1.55){head++;if(c[2]>0.03&&c[1]<1.76){face++;const E=[[0,1],[1,2],[2,0]].map(([a,d])=>Math.hypot(...[0,1,2].map(k=>Q[a][k]-Q[d][k]))*1000);el.push(...E);mx=Math.max(mx,...E);const u=[0,1,2].map(k=>Q[1][k]-Q[0][k]),v=[0,1,2].map(k=>Q[2][k]-Q[0][k]);const n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const l=Math.hypot(...n);for(const i of T){const N=[nb[i*3],nb[i*3+1],nb[i*3+2]],L=Math.hypot(...N);ang.push(Math.acos(Math.min(1,(N[0]*n[0]+N[1]*n[1]+N[2]*n[2])/l/L))*57.3)}
// aspect
const s=E.slice().sort((a,b)=>a-b);if(s[2]*s[2]/ (2*l*1e6/2/ s[2]*s[2]) >1e9)bad++; if(s[2]/( l*1e6/s[2])>6)bad++;
for(const i of T)val.set(i,(val.get(i)||0)+1)}}}
el.sort((a,b)=>a-b);ang.sort((a,b)=>a-b);const vh={};for(const q of val.values())vh[q]=(vh[q]||0)+1;
console.log(nm,'cabeca tri',head,'rosto tri',face,'aresta mm med',(el[el.length>>1]||0).toFixed(1),'p90',(el[el.length*.9|0]||0).toFixed(1),'max',mx.toFixed(1),'finos',bad,'ang normal-face med',(ang[ang.length>>1]||0).toFixed(1),'p90',(ang[ang.length*.9|0]||0).toFixed(1),'valencias',JSON.stringify(vh),'zonas',JSON.stringify(zc));
if(nm==='corpoM'){// profile at x~0
 const prof={};for(let i=0;i<m.n;i++)if(z[i]===0&&Math.abs(V[i][0])<0.006&&V[i][1]>1.5&&V[i][2]>0.0)prof[V[i][1].toFixed(3)]=V[i][2].toFixed(3);console.log(Object.entries(prof).sort((a,b)=>b[0]-a[0]).map(e=>e.join(':')).join(' '));
 let top=0,w=0,wb=0,wg=0,back=0;for(let i=0;i<m.n;i++)if(z[i]===0){const v=V[i];top=Math.max(top,v[1]);if(v[1]>1.72&&v[1]<1.8)w=Math.max(w,Math.abs(v[0]));if(v[1]>1.655&&v[1]<1.685&&v[2]>0.02)wb=Math.max(wb,Math.abs(v[0]));if(v[1]>1.58&&v[1]<1.605&&v[2]>-.01)wg=Math.max(wg,Math.abs(v[0]));if(v[1]>1.65)back=Math.min(back,v[2])}console.log('topo',top,'larg cranio',2*w,'bizig',2*wb,'gonial',2*wg,'atras',back);
 const lids=[];for(let i=0;i<m.n;i++)if(z[i]===22||z[i]===28)lids.push(V[i][2]);console.log('palpebra z max',Math.max(...lids));
 const nea=(x,y)=>{let bz=-9;for(let i=0;i<m.n;i++)if(z[i]===0&&Math.hypot(V[i][0]-x,V[i][1]-y)<0.008)bz=Math.max(bz,V[i][2]);return bz};console.log('arcada z',nea(.037,1.731),'glabela',nea(0,1.728),'nasio',nea(0,1.712),'infraorb',nea(.037,1.675),'canto fora',nea(.062,1.703));}
}
