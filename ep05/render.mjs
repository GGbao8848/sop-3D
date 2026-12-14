import {chromium} from '../ep04/node_modules/playwright-core/index.mjs';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {mkdirSync,readFileSync,writeFileSync,existsSync} from 'node:fs';
import {spawn} from 'node:child_process';
import {once} from 'node:events';

process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const read=f=>readFileSync(f,'utf8');
const data=JSON.parse(read('production/events.json'));
if(data.fictional!==true)throw Error('Only the fictional event list may be used');
for(const dir of ['media','out'])mkdirSync(dir,{recursive:true});
const html=read('replay.html')
  .replace("import {makeFilm} from './film.mjs';",()=>read('film.mjs').replace('export function','function'))
  .replace("await (await fetch('./production/events.json')).json()",()=>JSON.stringify(data));
writeFileSync('out/offline.html',html);
if(process.argv.includes('--offline'))process.exit(0);

// All cues are synthesized locally. Repeat the same tone when revisiting a point.
function sound(){
  const sr=48000,samples=new Float32Array(sr*data.duration);
  let seed=41;
  function note(at,hz,seconds,vol,end=hz,noise=0){
    let phase=0;
    for(let i=0;i<sr*seconds;i++){
      const u=i/(sr*seconds),a=Math.min(1,i/95)*(1-u)**3;
      phase+=(hz+(end-hz)*u)*Math.PI*2/sr;
      seed=(Math.imul(seed,1664525)+1013904223)>>>0;
      samples[Math.round(at*sr)+i]+=vol*a*(Math.sin(phase)+noise*(seed/2147483648-1));
    }
  }
  for(const {target,second:t} of data.flashes){
    const h=[523.25,659.25,783.99,587.33,880,1046.5][data.targets.indexOf(target)];
    note(t,224,.17,.21,64,.08);
    note(t,2900,.052,.08,1550,.85);
    note(t+.012,h,.39,.15);
    note(t+.012,h*2.01,.21,.027);
  }
  const r=data.reviewStart,k=data.reveal;
  note(r,240,.48,.09,1000,.7);
  for(const t of [r+.52,r+1.36]){
    note(t,784,.4,.16);note(t,1568,.13,.046);
  }
  note(k,148,.66,.26,44);
  note(k,588,.96,.14);note(k+.2,440,1.15,.15);
  const raw=Buffer.alloc(samples.length*2);
  samples.forEach((v,i)=>raw.writeInt16LE(Math.round(31300*Math.tanh(v)),i*2));
  writeFileSync('out/audio.pcm',raw);
}

const chrome=process.env.CHROME||['C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/google-chrome','/usr/bin/chromium'].find(p=>existsSync(p));
const browser=await chromium.launch({executablePath:chrome,headless:true,args:['--disable-gpu']});
try{
  const page=await browser.newPage();
  page.on('pageerror',err=>console.error(err));
  await page.goto(pathToFileURL(resolve('out/offline.html')).href+'?render');
  await page.waitForFunction(()=>window.__ready,null,{timeout:8000});
  await page.evaluate(()=>document.fonts.ready.then(()=>true));
  const jpeg=async t=>Buffer.from(await page.evaluate(v=>{
    window.renderFrame(v);
    return document.querySelector('canvas').toDataURL('image/jpeg',.96).split(',')[1];
  },t),'base64');
  writeFileSync('media/preview.jpg',await jpeg(data.reveal+1.15));
  if(process.argv.includes('--stills')){
    for(const t of [0,2.92,4.1,6.9,7.84,8.64,9.85])writeFileSync('out/'+t+'.jpg',await jpeg(t));
  }else{
    sound();
    const enc=spawn(process.env.FFMPEG||'ffmpeg',[
      '-y','-loglevel','error','-f','image2pipe','-framerate',String(data.fps),'-c:v','mjpeg','-i','pipe:0',
      '-f','s16le','-ar','48000','-ac','1','-i','out/audio.pcm',
      '-map_metadata','-1','-c:v','libx264','-threads','6','-preset','fast','-pix_fmt','yuv420p','-crf','17',
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',
      '-c:a','aac','-b:a','160k','-movflags','+faststart','-t',String(data.duration),'media/ep05-replay.mp4'
    ],{stdio:['pipe','inherit','inherit']});
    const closed=once(enc,'close');
    enc.stdin.on('error',err=>console.error(err.message));
    for(let i=0;i<data.duration*data.fps;i++){
      const frame=await jpeg(i/data.fps);
      if(enc.exitCode!==null)throw Error('Encoder stopped');
      if(!enc.stdin.write(frame))await Promise.race([once(enc.stdin,'drain'),closed]);
      if(i%60===0)console.log('frame',i);
    }
    enc.stdin.end();
    const [code]=await closed;
    if(code!==0)throw Error('FFmpeg exited '+code);
    console.log('media/ep05-replay.mp4');
  }
}finally{await browser.close()}
