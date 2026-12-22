// Native API bridge only: all materials, geometry and timeline still drawn by original THREE.WebGLRenderer.
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';const require=createRequire(process.env.EP09_NODE_DEPS||import.meta.url);
const {createCanvas,ImageData,GlobalFonts,Canvas}=require('@napi-rs/canvas');
const realGL=require('node-gles-webgl2').createWebGLRenderingContext({width:2160,height:2160,majorVersion:3,minorVersion:0,webGLCompatibility:false});
const gl=new Proxy({}, {get(o,k){if(k in o)return o[k];const v=realGL[k];return typeof v==='function'?(o[k]=v.bind(realGL)):v;}});
// WebGL API object identity for numeric GLES framebuffer IDs.
gl.createFramebuffer=()=>({fb:realGL.createFramebuffer()});
for(const k of ['bindFramebuffer','deleteFramebuffer','isFramebuffer'])gl[k]=(...args)=>realGL[k](...args.map(x=>x&&typeof x==='object'&&'fb' in x?x.fb:x));
console.log('GL',gl.getParameter(gl.RENDERER),gl.getParameter(gl.VERSION),gl.getParameter(37446));
const html={width:1080,height:1080,style:{},getContext:()=>gl,addEventListener(){},removeEventListener(){}};gl.canvas=html;
globalThis.self=globalThis.window=globalThis;globalThis.location={search:''};let rootOut;
globalThis.document={getElementById:()=>html,createElement:(type)=>createCanvas(1,1),createElementNS:(ns,type)=>createCanvas(1,1),body:{appendChild:n=>{rootOut=n;}}};
globalThis.requestAnimationFrame=()=>0;globalThis.cancelAnimationFrame=()=>{};
const lib=path.dirname(fileURLToPath(import.meta.url)),p=path.join(lib,'..');
let flip=false;const ps=gl.pixelStorei.bind(gl);gl.pixelStorei=(k,v)=>{if(k===gl.UNPACK_FLIP_Y_WEBGL)flip=v;return ps(k,v);};
const sub=gl.texSubImage2D.bind(gl),tex=gl.texImage2D.bind(gl);
function pixels(c){let w=c.width,h=c.height;let d=c.getContext('2d').getImageData(0,0,w,h).data; if(!flip)return new Uint8Array(d.buffer,d.byteOffset,d.byteLength);
 let a=new Uint8Array(d.length);let row=w*4;for(let yy=0;yy<h;yy++)a.set(d.subarray(yy*row,(yy+1)*row),(h-1-yy)*row);return a;}
gl.texSubImage2D=(...a)=>{let i=a.length-1;const c=a[i];if(c&&c.getContext){const d=pixels(c);if(a.length===7)return sub(...a.slice(0,4),c.width,c.height,a[4],a[5],d); a[i]=d;}return sub(...a);};
gl.texImage2D=(...a)=>{let i=a.length-1;const c=a[i];if(c&&c.getContext){const d=pixels(c);if(a.length===6)return tex(a[0],a[1],a[2],c.width,c.height,0,a[3],a[4],d);a[i]=d;}return tex(...a);};

// True 2× in both axes. Full pass 2160 square; each sensor pass 1920×1080.
let oldW=0,oldH=0,px,canvas,context;
globalThis.blitNative=(ctx,x,y,w,h)=>{const W=w*2,H=h*2;if(W!==oldW||H!==oldH){oldW=W;oldH=H;px=new Uint8Array(W*H*4);canvas=createCanvas(W,H);context=canvas.getContext('2d');}
 gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,px);context.putImageData(new ImageData(new Uint8ClampedArray(px.buffer),W,H),0,0);ctx.save();ctx.translate(x,y+h);ctx.scale(1,-1);ctx.drawImage(canvas,0,0,w,h);ctx.restore();};
const f=path.join(p,'scene/.native.mjs');let s=fs.readFileSync(path.join(p,'scene/.assembly.mjs'),'utf8');
s=s.replaceAll('out.width=out.height=1080','out.width=out.height=2160').replace('out.width=w;out.height=h;','out.width=2*w;out.height=2*h;')
.replace('function clear(){','function clear(){ctx.setTransform(2,0,0,2,0,0);')
.replace('renderer.domElement.width!==w||renderer.domElement.height!==h)renderer.setSize(w,h,false)','renderer.domElement.width!==w*2||renderer.domElement.height!==h*2)renderer.setSize(w*2,h*2,false)')
.replace('ctx.drawImage(renderer.domElement,x,y,w,h);','globalThis.blitNative(ctx,x,y,w,h);')
.replace('antialias: true, preserveDrawingBuffer: true','context: globalThis.nativeGL, antialias: false, preserveDrawingBuffer: true').replace('shadow.mapSize.set(1024,1024)','shadow.mapSize.set(2048,2048)');
globalThis.nativeGL=gl;const tmp=f+'.'+process.pid+'.tmp';fs.writeFileSync(tmp,s);fs.renameSync(tmp,f);await import(f);


import cp from 'node:child_process';import crypto from 'node:crypto';import {once} from 'node:events';
const dst=path.join(p,'output'),mode=process.argv[2];
if(mode==='stills'){
 for(const [key,doit] of [['全站原尺寸',()=>filmRender(140,'meta')],['相机滑动原尺寸',()=>slide4(95,'top')],['俯拍传感器原生1080p',()=>proof4({name:'top',tk:.42,t:103.95,w:960,h:540,stripOn:true})]]){
 const m=doit();fs.writeFileSync(path.join(dst,'proof',key+'.png'),rootOut.toBuffer('image/png'));console.log(key,rootOut.width,rootOut.height,oldW,oldH);}
}else{const lo=Number(process.argv[3]),hi=Number(process.argv[4]),prefix=(mode==='film'?'':mode+'-')+String(lo).padStart(5,'0')+'-'+String(hi).padStart(5,'0');
const vf='scale=1080:1080:flags=lanczos+accurate_rnd:in_range=full:out_range=tv:out_color_matrix=bt709';
const args=['-v','error','-nostdin','-y','-threads','1','-f','rawvideo','-pixel_format','rgba','-video_size','2160x2160','-framerate','60','-i','-','-vf',vf,'-filter_threads','2','-c:v','libx264','-preset','fast','-crf','15','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-threads','2','-g','120','-movflags','+faststart',path.join(dst,'shots',prefix+'.part.mp4')];const e=cp.spawn('ffmpeg',args,{stdio:['pipe','ignore','inherit']});const done=once(e,'close');const log=fs.openSync(path.join(dst,'evidence',prefix+'.jsonl'),'w');
for(let n=lo;n<hi;n++){const m=renderFinal(n);const b=rootOut.data();if(b.length!==2160*2160*4)throw Error('wrong raw dimension');m.sourceRGBA=crypto.createHash('sha256').update(b).digest('hex');m.pixels=[rootOut.width,rootOut.height];m.last3Dpass=[oldW,oldH];fs.writeSync(log,JSON.stringify(m)+'\n');if(!e.stdin.write(b))await once(e.stdin,'drain');if((n-lo)%60===0)console.log(n,hi,oldW,oldH);}
fs.closeSync(log);e.stdin.end();if((await done)[0])throw Error('encoder');fs.renameSync(path.join(dst,'shots',prefix+'.part.mp4'),path.join(dst,'shots',prefix+'.mp4'));}
realGL.destroy();

