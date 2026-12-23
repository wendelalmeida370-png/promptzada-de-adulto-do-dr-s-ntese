global.window={};window.G=global.G={};global.atob=s=>Buffer.from(s,'base64').toString('binary');
require('/home/user/promptzada-de-adulto-do-dr-s-ntese/.claude/worktrees/sup/god-of-the-ant-farm/js/faunamesh.js');const D=G.FAUNAMESH;const fs=require('fs');
function bytes(s){return new Uint8Array(Buffer.from(s,'base64'))}
const src=fs.readFileSync('/home/user/promptzada-de-adulto-do-dr-s-ntese/.claude/worktrees/sup/god-of-the-ant-farm/js/fauna3d.js','utf8');const a=src.indexOf('  function unpack(m)'),b=src.indexOf('  F3.unpack = unpack');
const unpack=eval('(()=>{'+bytes.toString()+src.slice(a,b)+';return unpack})()');
const out={};for(const k of process.argv.slice(2)){const u=unpack(D.meshes[k]);out[k]={p:[...u.pos].map(x=>+x.toFixed(5)),n:[...u.nor],z:[...u.zone],i:[...u.idx],ao:[...u.ao]}}
fs.writeFileSync('m.json',JSON.stringify(out));
