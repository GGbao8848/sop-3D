import * as THREE from 'three';
import {buildScene} from './scene.js';
import {PALETTE,timeline,SEGS} from './layout.js';
import {createSequence} from './sequence.js';
import {setExposure} from './lighting.js';

const W = 1080, H = 810, DUR = timeline.duration;
const $ = (id) => document.getElementById(id);

/* ---------------- renderer ---------------- */
const renderer = new THREE.WebGLRenderer({ canvas: $('gl'), antialias: true, preserveDrawingBuffer: true, alpha: false });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.10;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const R = buildScene(); R.key.shadow.mapSize.set(1024,1024);
const { scene, camera } = R;
const N_STUDS = R.studs.length;

/* ---------------- math ---------------- */
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

const {moveCamera:T_CAM2_MOVE,online:T_CAM2_ON,firstStud:ST_T0}=timeline;
const {SEQ_END,studHit,toolState,ledOn}=createSequence(R.studs);
function segAt(t) {
  for (const s of SEGS) if (t >= s.t0 && t < s.t1) return s;
  return SEGS[SEGS.length - 1];
}
function applyCamera(t) {
  const s = segAt(t);
  camera.up.set(...(s.up || [0, 1, 0]));
  if(s.feed==='cam2')camera.position.copy(R.cam2LensPos);
  else camera.position.fromArray(s.p);
  camera.lookAt(V3(s.q[0], s.q[1], s.q[2]));
  camera.fov = s.f;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
}

/* ---------------- scene setup ---------------- */
R.part.visible = true;

R.fixture.visible = true;
R.fixture.scale.set(1, 1, 1);
for (const c of R.clamps) c.arm.rotation.z = 0;
R.worker.visible = true;
R.tool.visible=true;
R.frustum.visible = true;
R.frustum.traverse((o) => { if (o.material && o.material.transparent) o.material.opacity = 0.14; });
R.zoneLine.material.opacity = 0.26;
R.cam2Stand.visible = true;
R.cam2Frustum.visible = true;
R.cam2Frustum.traverse((o) => { if (o.material) o.material.opacity = 0.0; });
const camCableIdx = R.camCable.geometry.index;
if (camCableIdx) R.camCable.geometry.setDrawRange(0, camCableIdx.count);
R.pwrLed.material.emissiveIntensity = 2.2;
R.ports.forEach((p) => { p.material.emissiveIntensity = 2.0; });
R.camLed.material.emissive.setHex(PALETTE.cyan);
R.camLed.material.emissiveIntensity = 1.9;
R.ledGlow.material.opacity = 0.55;
R.lensGlow.material.emissive.setHex(PALETTE.cyan);
R.lensGlow.material.emissiveIntensity = 1.6;
R.cam2Led.material.emissive.setHex(PALETTE.amber);
R.cam2Led.material.emissiveIntensity = 1.5;
R.cam2LedGlow.material.opacity = 0.45;

/* ---------------- world update ---------------- */
function applyWorld(t, viewTime=t) {
  setExposure(R);
  const feed = segFeed(viewTime);
  R.camG.visible = feed !== 'cam1';
  R.cam2.visible = feed !== 'cam2';
  R.cam2Stand.visible = feed !== 'cam2';
  R.cam2Frustum.visible = feed !== 'cam2';
  R.rig.visible = feed !== 'cam2';
  // The desk is now on the far side. Leave the complete assembly in both feeds.
  R.camCable.visible=R.rig.visible;

  const k = smooth(T_CAM2_MOVE, T_CAM2_ON, t);
  R.moveSide(k);
  const cam2On = t > T_CAM2_ON - 0.2;
  R.cam2Led.material.emissiveIntensity = cam2On ? 2.0 : 0.25;
  R.cam2LedGlow.material.opacity = cam2On ? 0.42 + 0.10 * Math.sin(t * 2.0) : 0;
  R.cam2Frustum.traverse((o) => { if (o.material) o.material.opacity = cam2On ? 0.30 : 0; });

  const st = toolState(t);
  R.tool.position.copy(st.pos);
  R.tool.rotation.x = st.theta;
  R.tool.updateMatrixWorld(true);
  const on = ledOn(t);
  R.toolLedMat.emissiveIntensity = on ? 3.6 : 0.05;
  R.toolLedGlow.material.opacity = on ? 0.75 + 0.15 * Math.sin(t * 18) : 0;

  let active = -1;
  if (t >= ST_T0 && t <= SEQ_END) active = st.i;
  if (t >= 34.0 && t <= 41.0) active = 0;
  if (t >= 80.0 && t <= 95.0) active = 0;
  for (let i = 0; i < N_STUDS; i++) {
    const s = R.studs[i];
    const done = t >= studHit(i) || (i === 0 && t >= 37.5 && t < 39.5);
    const isActive = i === active;
    // Rigid fastener axes remain normal to the plate. Only the hand-held socket may lean.
    s.group.rotation.x = 0;
    const pulse = isActive ? 0.5 + 0.5 * Math.sin(t * 10) : 0;
    s.ring.scale.setScalar(isActive ? 1 + pulse * 0.28 : 1);
    const col = done ? PALETTE.green : PALETTE.amber;
    s.ringMat.color.setHex(col);
    s.haloMat.color.setHex(col);
    s.tipMat.emissive.setHex(col);
    s.ringMat.opacity = done ? 0.9 : (isActive ? 1.0 : 0.55 + pulse * 0.2);
    s.haloMat.opacity = done ? 0.4 : (isActive ? 0.8 : 0.24 + pulse * 0.15);
    s.tipMat.emissiveIntensity = done ? 2.0 : (isActive ? 3.2 : 0.9);
  }

  R.checkComplete(t>=studHit(N_STUDS-1));
  R.pose(st,t);
  let glow = 0, glowPos = null;
  for (let i = 0; i < N_STUDS; i++) {
    const d = Math.abs(t - studHit(i));
    if (d < 0.25) { glow = 1 - d / 0.25; glowPos = studTop(i); }
  }
  R.hitGlow.material.opacity = glow * 0.85;
  if (glowPos) R.hitGlow.position.copy(glowPos);
}
function studTop(i) { const b = R.studs[i].base; return V3(b.x, b.y + 0.075, b.z); }




// V3 only. Keeps the approved mesh, cloth, fixtures, actors, materials' base
// colors and normal vectors. Builds a neutral ceiling reflection, a broad top
// source, a lower bench bounce and small contact-occlusion regions.
let v3Installed=false, v3ToolShadow=null;
function finishV3() {
 if(v3Installed)return;
 v3Installed=true;
 function tex(w,h,painter){
  const a=document.createElement('canvas');a.width=w;a.height=h;
  painter(a.getContext('2d'),w,h);
  const b=new THREE.CanvasTexture(a);b.colorSpace=THREE.SRGBColorSpace;
  return b;
 }
 const env=tex(1024,512,(ctx,w,h)=>{
  let g=ctx.createLinearGradient(0,0,0,h);
  g.addColorStop(0,'#5b6264');g.addColorStop(.29,'#75807f');g.addColorStop(.53,'#38454b');g.addColorStop(.85,'#262e2f');g.addColorStop(1,'#1c2626');
  ctx.fillStyle=g;ctx.fillRect(0,0,w,h);
  for(const [x,y,l,k,a] of [[157,94,298,26,.89],[553,109,285,22,.74],[438,186,138,15,.29]]){
   ctx.save();ctx.filter='blur(16px)';ctx.fillStyle='rgba(244,242,229,'+a*.67+')';ctx.fillRect(x,y,l,k);ctx.restore();
   ctx.fillStyle='rgba(251,249,238,'+a+')';ctx.fillRect(x,y,l,k);
  }
 });
 env.mapping=THREE.EquirectangularReflectionMapping;
 R.scene.environment=env;
 R.scene.environmentIntensity=.37;
 R.key.position.set(1.66,7.50,2.65);
 R.key.target.position.set(0,.85,.29);
 R.scene.add(R.key.target);
 const sc=R.key.shadow.camera;
 sc.left=-3.02;sc.right=3.02;sc.top=3.32;sc.bottom=-3.32;sc.near=.6;sc.far=13.0;
 sc.updateProjectionMatrix();
 R.key.shadow.bias=-.00019;
 R.key.shadow.normalBias=.0027;
 R.key.shadow.radius=5;
 R.key.color.setHex(0xfff3e7);
 R.hemi.color.setHex(0xabbac0); R.hemi.groundColor.setHex(0x586264);
 R.rim.color.setHex(0xaebdcd);R.warm.color.setHex(0xffe8c9);
 R.fillBack.color.setHex(0xdfe8ef);R.fillLeft.color.setHex(0xd4dfe0);
 R.camSpot.color.setHex(0xe6f2ef);
 renderer.toneMapping=THREE.ACESFilmicToneMapping;
 renderer.toneMappingExposure=1.01;
 const bump=tex(256,256,(ctx,w,h)=>{
  let state=36871;const d=ctx.createImageData(w,h);
  const rnd=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
  for(let y=0;y<h;y++){
   const coarse=16*(rnd()-.5);
   for(let x=0;x<w;x++){
    const o=(y*w+x)*4,v=128+coarse+10*(rnd()-.5);
    d.data[o]=d.data[o+1]=d.data[o+2]=v;d.data[o+3]=255;
   }
  }
  ctx.putImageData(d,0,0);
 });
 bump.colorSpace=THREE.NoColorSpace;bump.wrapS=bump.wrapT=THREE.RepeatWrapping;bump.anisotropy=8;
 bump.repeat.set(4,4);
 const run=new Set();
 R.part.traverse(o=>{
  if(!o.isMesh)return;
  for(const m of (Array.isArray(o.material)?o.material:[o.material])){
   if(m.isMeshStandardMaterial&&m.metalness>.35&&!run.has(m)){
    run.add(m);m.bumpMap=bump;m.bumpScale=.00126;m.roughness=Math.min(.81,m.roughness+.048);m.needsUpdate=true;
   }
  }
 });
 for(const [k,s] of [['bench',.00113],['body',.00071],['fixture',.00112],['shell',.00061],['aluDark',.00093]]){
  const m=R.M[k];m.bumpMap=bump;m.bumpScale=s;m.needsUpdate=true;
 }
 const contact=tex(64,64,(ctx,w,h)=>{
  const g=ctx.createRadialGradient(32,32,0,32,32,31);
  g.addColorStop(0,'rgba(0,0,0,1)');g.addColorStop(.52,'rgba(0,0,0,.59)');g.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle=g;ctx.fillRect(0,0,w,h);
 });
 function occlusion(parent,p,dim,rOpacity){
  const m=new THREE.Mesh(new THREE.PlaneGeometry(dim,dim),new THREE.MeshBasicMaterial({color:0x131d20,map:contact,transparent:true,depthWrite:false,opacity:rOpacity,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1}));
  m.rotation.x=-Math.PI/2;m.position.copy(p);parent.add(m);return m;
 }
 for(const d of R.studs)occlusion(R.part,V3(d.x,.0348,d.z),.079,.41);
 for(const c of R.clamps)occlusion(R.fixture,V3(c.group.position.x,.0023,c.group.position.z),.227,.56);
 v3ToolShadow=occlusion(R.scene,V3(0,.936,0),.095,.44);
}
function lightV3(n){
 finishV3();
 R.hemi.intensity=.67;
 R.key.intensity=2.63;
 R.rim.intensity=.35;
 R.warm.intensity=2.62;
 R.fillBack.intensity=4.3;
 R.fillLeft.intensity=1.75;
 R.deskLight.intensity=2.8;
 R.monLight.intensity=.38;
 R.camSpot.intensity=.78;R.inspect.intensity=0;R.closeLight.intensity=0;
 const p=R.tool.localToWorld(V3(0,.0,0));
 const dist=Math.max(0,p.y-.936);
 v3ToolShadow.position.set(p.x,.9367,p.z);
 v3ToolShadow.visible=R.tool.visible&&dist<.105;
 v3ToolShadow.material.opacity=.5*(1-smooth(.009,.098,dist));
}


function segFeed(t) {return segAt(t).feed || null;}
const zbench=R.M.bench.color.clone();
const zbEdge=R.M.benchEdge.color.clone();
