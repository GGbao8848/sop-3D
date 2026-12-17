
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

