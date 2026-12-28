// tira das nossas salas (js/nobre-<povo>*.js do jogo) as figuras de que a mesa precisa: node oficina/mesa-extrai.js PASTA povo nome,nome…
const fs=require('fs'),vm=require('vm'),path=require('path');const J=(process.env.TAB_JOGO||path.resolve(__dirname,"../..")+"/js")+"/";
const [out,povo,nomes]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const q=(nomes||'').split(',');
for(const f of fs.readdirSync(J).filter(f=>f.startsWith('nobre-'+povo)&&f.endsWith('.js'))){
  const G={Nobre3D:{receive:(p,k)=>{for(const n in k.tex||{}){const t=k.tex[n];if(!nomes){console.log(n,JSON.stringify(t,(a,b)=>typeof b==='string'&&b.length>60?b.slice(0,40)+'…'+b.length:b).slice(0,300));continue;}
 if(!q.includes(n))continue;for(const c in t)if(typeof t[c]==='string'&&t[c].length>200){const m=/^data:image\/(\w+);base64,/.exec(t[c]);const ext=m?m[1]:'webp';
   fs.writeFileSync(path.join(out,povo+'-'+n+'.'+c+'.'+ext),Buffer.from(t[c].replace(/^data:[^,]*,/,''),'base64'));}
 console.log(n,t.w,t.h);}
 if(nomes)for(const g of ['tiles','trims','murais'])for(const n in k[g]||{})if(q.includes(n)||q.includes((k[g][n].t||k[g][n].tex)))console.log(g,n,JSON.stringify(k[g][n]).slice(0,200));}}};
 vm.runInNewContext(fs.readFileSync(J+f,'utf8'),{G,window:{G},self:{G}});}
