const fs=require('fs'),path=require('path'),vm=require('vm');
const ROOT='/home/user/promptzada-de-adulto-do-dr-s-ntese/.claude/worktrees/sup/god-of-the-ant-farm';
global.window=global;global.G={worldHooks:[]};window.G=G;
const run=f=>vm.runInThisContext(fs.readFileSync(path.join(ROOT,f),'utf8'),{filename:f});
run('js/lib/three.min.js');run('js/faunamesh.js');(process.env.NOVO?vm.runInThisContext(fs.readFileSync(require('path').join(__dirname, 'anim-novo.js'),'utf8')):run('js/fauna-anim.js'));run('js/fauna3d.js');
{const u=fs.readFileSync(path.join(ROOT,'js/util.js'),'utf8');vm.runInThisContext(u.match(/G\.hash = \(i\) => \{[\s\S]*?\n {2}\};/)[0]);}
run('js/fauna-gestos.js');run('js/fauna-gesto3d.js');run('js/fauna-receitas.js');
const FA=G.FaunaAnim,D=G.FAUNAMESH,B=FA.B;
// DEF speeds
const src=fs.readFileSync(path.join(ROOT,'js/animals.js'),'utf8');const SPD={};
for(const m of src.matchAll(/^\s{4}(\w+): \{ name: [^\n]*/gm)){const l=m[0];const g=r=>+((l.match(r)||[])[1]||0);SPD[m[1]]={sp:g(/\bsp: ([\d.]+)/),run:g(/\brun: ([\d.]+)/),size:g(/\bsize: ([\d.]+)/),cls:(l.match(/cls: '(\w+)'/)||[])[1]};}
const form=k=>{const f=D.forms[D.species[k].mesh];return f._f||(f._f={J:new Float32Array(f.bind),box:f.box,meta:f.meta});};
const st0=o=>Object.assign({v:0,ph:0,t:3,graze:0,look:0,id:0,ears:0,tail:0,jaw:0,sit:0,young:0},o);
module.exports={FA,D,B,SPD,form,st0,THREE,G,I4:new THREE.Matrix4(),sp0:{browse:false,swish:1},LEGS:['flL','flR','hlL','hlR']};
