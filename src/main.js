import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { layout } from './config.js';
import { createStudio } from './studio.js';
import { addBench } from './bench.js';
import { addFixture, addProbe } from './process.js';
import { addCameras } from './cameras.js';

const $=s=>document.querySelector(s);
const params=new URLSearchParams(location.search);
const canvas=$('#scene');
const renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,preserveDrawingBuffer:false});
renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1));
renderer.outputColorSpace=T.SRGBColorSpace;
renderer.toneMapping=T.ACESFilmicToneMapping;
renderer.toneMappingExposure=.93;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
const world=new T.Scene();
createStudio(renderer,world);
const table=addBench(world),fixture=addFixture(table),probe=addProbe(fixture.group);
const rigs=addCameras(world,{...layout.cameras,benchY:layout.size.h});
const eye=new T.PerspectiveCamera(30,1,.012,110);
const orbit=new OrbitControls(eye,canvas);
orbit.enableDamping=true;orbit.dampingFactor=.115;
orbit.minDistance=.22;orbit.maxDistance=15;orbit.maxPolarAngle=Math.PI*.492;
orbit.zoomToCursor=true;
let view='overview',field=false,play=false,request=0;
let currentCam=eye;
function invalidate(){if(!request)request=requestAnimationFrame(frame)}
orbit.addEventListener('change',invalidate);
const buttons=[...document.querySelectorAll('[data-view]')];
const tags=[[$('#topTag'),rigs.overhead],[$('#sideTag'),rigs.side]];
function select(name,restore=true){
  view=name;
  const ratio=canvas.clientWidth/canvas.clientHeight;
  const v=layout.views[name];
  if(v){
    orbit.enabled=true;currentCam=eye;
    eye.aspect=ratio;
    const widen=Math.max(1,(name==='overview'?1.5:1.19)/ratio);
    eye.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(T.MathUtils.degToRad(v.fov)*.5)*widen));
    if(restore){eye.position.fromArray(v.eye);orbit.target.fromArray(v.look);orbit.update()}
  }else{
    orbit.enabled=false;currentCam=rigs[name].camera;
    currentCam.aspect=ratio;
    const scale=Math.max(1,(name==='side'?1.5:1.3)/ratio);
    currentCam.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(T.MathUtils.degToRad(layout.cameras[name].fov)*.5)*scale));
  }
  currentCam.updateProjectionMatrix();
  for(const b of buttons)b.setAttribute('aria-pressed',String(b.dataset.view===name));
  rigs.setFov(field&&!!v);
  $('#field').disabled=!v;
  $('#field').setAttribute('aria-pressed',String(field&&!!v));
  $('#hint').textContent=v?'拖动旋转 · 滚轮缩放':'固定机位 · 切回全景可旋转';
  $('#tags').hidden=name!=='overview';
  invalidate();
}
function resize(){
  renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);
  select(view,false);
}
function positionLabels(){
  if(view!=='overview')return;
  for(const [tag,c] of tags){
    const center=c.body.getWorldPosition(new T.Vector3()).add(new T.Vector3(0,.23,0)).project(eye);
    const x=(center.x+1)*canvas.clientWidth/2,y=(1-center.y)*canvas.clientHeight/2;
    tag.hidden=center.z>1||Math.abs(center.x)>.98||y<70;
    tag.style.transform='translate('+x+'px,'+y+'px) translate(-50%,-100%)';
  }
}
function indicate(i,on){
  probe.light(on);
  fixture.markers.forEach((m,k)=>m.material.color.setHex(k===i&&on?0x19ccaf:0x557681));
  $('#status').textContent='P0'+(i+1)+'  /  04 · '+(on?'红灯亮':'移位')+' · 模拟';
}
let clock=0,last=0;
function cycle(t){
  const f=t/2100,i=Math.floor(f)%4,fraction=f%1;
  const a=layout.studs[i],b=layout.studs[(i+1)%4];
  const k=T.MathUtils.smoothstep(fraction,.48,.91);
  const high=T.MathUtils.smoothstep(fraction,.35,.53)*(1-T.MathUtils.smoothstep(fraction,.82,1));
  probe.move(T.MathUtils.lerp(a[0],b[0],k),T.MathUtils.lerp(a[1],b[1],k),.097*high);
  indicate(i,fraction<.35);
}
function frame(now){
  request=0;
  if(play){
    if(last)clock+=Math.min(now-last,100);
    last=now;cycle(clock);invalidate();
  }
  if(orbit.enabled)orbit.update();
  renderer.render(world,currentCam);
  positionLabels();
  canvas.dataset.ready='true';
}
function clean(){
  document.body.classList.toggle('clean');
  $('#clean').setAttribute('aria-label',document.body.classList.contains('clean')?'显示界面':'隐藏界面');
}
buttons.forEach(b=>b.onclick=()=>select(b.dataset.view));
$('#field').onclick=()=>{field=!field;select(view,false)};
$('#clean').onclick=clean;
canvas.ondblclick=clean;
$('#run').onclick=()=>{
  play=!play;last=0;
  $('#run').textContent=play?'暂停':'演示';
  $('#run').setAttribute('aria-pressed',String(play));invalidate();
};
window.addEventListener('keydown',e=>{
  if(e.code==='KeyH')clean();
  if(e.key==='Escape')document.body.classList.remove('clean');
  if(['1','2','3','4'].includes(e.key))buttons[Number(e.key)-1].click();
});
window.addEventListener('resize',resize);
if(params.has('clean'))clean();
if(params.has('fov'))field=true;
resize();select(['overview','close','bench','overhead','side'].includes(params.get('view'))?params.get('view'):'overview');
cycle(0);
