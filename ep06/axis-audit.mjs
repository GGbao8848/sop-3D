import fs from 'node:fs';
import * as T from './scene/node_modules/three/build/three.module.js';
const src=(p)=>fs.readFileSync('./scene/'+p,'utf8');
const mod=await import('data:text/javascript;base64,'+Buffer.from(src('layout.js')).toString('base64'));
const {layout,timeline}=mod;
const ep06StudPlan=JSON.parse(src('ep06-sheet.js').match(/ep06StudPlan=(\[.*?\]);/)[1]);
const sequence=src('sequence.js').replace(/^import .*;\s*$/gm,'').replace('export function createSequence','function createSequence');
const createSequence=new Function('layout','timeline','V',sequence+';return createSequence')(layout,timeline,(...p)=>new T.Vector3(...p));
const {toolState,SEQ_END}=createSequence(ep06StudPlan.map(([x,z])=>({base:new T.Vector3(x,layout.part.base+layout.part.thickness,layout.part.centerZ+z)})));
const a=JSON.parse(fs.readFileSync('capture-plan.json','utf8'));const out={};let counts=0,max=0;
for(let job of a){let x=[];for(let n=0;n<job.n;n++){const t=job.t0+n/60,st=toolState(t);let active=-1;
if(t>=timeline.firstStud&&t<=SEQ_END)active=st.i;if(t>=34&&t<=41||t>=80&&t<=95)active=0;
if(active>=0&&Math.abs(st.theta)>1e-7){x.push(n);max=Math.max(max,Math.abs(st.theta));}
}if(x.length){out[job.id]=x;counts+=x.length;}}
fs.writeFileSync('affected.json',JSON.stringify(out,null,2));console.log(JSON.stringify({maxTiltDeg:max*180/Math.PI,affected:counts,shots:Object.fromEntries(Object.entries(out).map(([k,v])=>[k,v.length]))}));
