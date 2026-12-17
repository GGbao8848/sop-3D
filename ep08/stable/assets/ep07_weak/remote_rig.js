// EP07 evening remote desk dressing; no original bench, clamps or cameras move.
import {box as rbox, std as rstd, cyl as rcyl} from './parts.js';
import {layout} from './layout.js';
let deskRig=null;
function buildRemote(){
 if(deskRig)return;
 const desk=new THREE.Group(); desk.name='独立电脑桌 · 与原工作台留空';
 desk.position.set(2.552,0,.033);R.scene.add(desk);
 const M=R.M;
 // Original workbench is not edited, resized, or reparented. The left edge
 // of this 1.34 m table is x=1.882; the original bench ends at x=1.5.
 const matteGray=rstd(0x8b9091,{roughness:.88,metalness:.018});
 desk.add(rbox(1.34,.052,.745,matteGray,0,.754,0,.007));
 desk.add(rbox(1.32,.018,.716,M.shelf,0,.722,0,.003));
 for(const x of [-.619,.619])for(const z of [-.323,.323]){
  desk.add(rbox(.047,.724,.047,M.aluDark,x,.362,z,.0025));
  desk.add(rbox(.061,.019,.061,M.rubber,x,.014,z,.002));
 }
 const lap=new THREE.Group();lap.position.set(.270,.782,.113);lap.rotation.y=-.06;
 desk.add(lap);
 const gun=rstd(0x3d4b54,{roughness:.42,metalness:.47});
 lap.add(rbox(.413,.018,.282,gun,0,.013,0,.005));
 lap.add(rbox(.391,.004,.256,M.body,0,.022,-.008,.002));
 for(let r=0;r<5;r++)for(let c=0;c<14;c++){
  if(r===4&&c>=4&&c<10){
   if(c===4)lap.add(rbox(.151,.004,.015,M.aluDark,0,.027,-.075+r*.021,.0014));
  }else lap.add(rbox(.022,.004,.016,M.aluDark,(c-6.5)*.024,.027,-.075+r*.021,.0013));
 }
 lap.add(rbox(.111,.002,.052,gun,0,.026,.093,.003));
 const lid=new THREE.Group();lid.position.set(0,.019,-.133);
 lid.rotation.x=-.125;lap.add(lid);
 lid.add(rbox(.416,.255,.014,gun,0,.125,-.007,.003));
 const dark=new THREE.MeshBasicMaterial({color:0x111e27,toneMapped:false});
 const face=new THREE.Mesh(new THREE.PlaneGeometry(.382,.219),dark);
 face.position.set(0,.128,.001);lid.add(face);
 // Both displays are the laptop and the one original workbench monitor.
 // Keep that monitor's factory base/neck. Move these three original props
 // onto/under the extended section without creating any duplicate devices.
 const mon=R.mon,screen=R.screen,tower=R.pc,sw=R.sw;
 desk.add(mon,tower,sw);
 mon.position.set(-.207,.782,-.292);mon.rotation.y=.158;
 screen.material=dark.clone();
 tower.position.set(-.025,.014,-.070);tower.rotation.y=.045;
 sw.position.set(.331,.825,-.205);sw.rotation.y=Math.PI+.032;
 // The old front console is empty and out of the shot. Its screen, tower
 // and switch are the three props already transferred above.
 R.desk.visible=false;
 desk.updateMatrixWorld(true);
 const ends=[-.119,-.073,-.028,.017].map(x=>sw.localToWorld(V3(x,-.004,.115)));
 const lapEnd=lap.localToWorld(V3(-.209,.016,-.071));
 const hostEnd=tower.localToWorld(V3(.044,.086,-.204));
 const path=(points,color)=>{
  const curve=new THREE.CatmullRomCurve3(points.map(a=>Array.isArray(a)?V3(...a):a));
  const tube=new THREE.Mesh(new THREE.TubeGeometry(curve,64,.0044,7,false),rstd(color,{roughness:.67}));
  tube.name='沿桌后缘走线 / Ethernet';R.scene.add(tube);
 };
 const world=(x,y,z)=>desk.localToWorld(V3(x,y,z));
 const colors=[0x253741,0x3f5359,0x202c35,0x353e44];
 for(let j=0;j<4;j++){
  const plug=rbox(.022,.014,.034,rstd(colors[j],{roughness:.65}),-.119+j*.045,-.004,.130,.002);
  sw.add(plug);
 }
 const overhead=R.camG.position.clone().add(V3(.05,.035,-.035));
 const side=R.cam2.position.clone().add(V3(-.029,.026,.056));
 // Four separate runs reach the four endpoints through this switch.
 // Longer camera cables descend at the computer table's rear leg and follow
 // the rear perimeter; they never cross the clear gap beside the workbench.
 // Ports face the back of the computer table. Cable runs remain continuous
 // and descend only after passing the rear tabletop edge.
 path([ends[0],world(.449,.822,-.363),world(.449,.816,-.410),world(.38,.803,-.427),
   world(.075,.796,-.443),world(.017,.794,-.365),world(.013,.792,-.103),
   world(.027,.792,.024),lapEnd],colors[0]);
 path([ends[1],world(.404,.822,-.365),world(.406,.811,-.409),world(.410,.728,-.436),
   world(.375,.492,-.443),world(.062,.184,-.425),world(.020,.108,-.323),hostEnd],colors[1]);
 path([ends[2],world(.358,.821,-.367),world(.357,.811,-.410),world(.357,.712,-.438),
   world(.348,.068,-.460),[2.899,.054,-.999],[1.575,.055,-.999],
   [1.565,.092,-.897],[1.567,.31,-.89],[1.568,1.55,-.886],
   [1.568,2.19,-.884],[1.563,2.42,-.871],[1.397,2.449,-.867],
   [1.105,2.449,-.866],[.818,2.449,-.865],[.53,2.45,-.865],[.22,2.45,-.863],
   [.151,2.437,-.639],[.15,2.43,-.394],[.15,2.37,-.255],overhead],colors[2]);
 path([ends[3],world(.314,.821,-.367),world(.313,.811,-.410),world(.312,.706,-.438),
   world(.300,.064,-.465),[2.849,.051,-1.027],[-3.584,.054,-1.029],
   [-3.595,.063,-.078],[-3.59,1.76,-.063],side],colors[3]);
 // A single backless stool in front of the separate desk.
 const c=new THREE.Group();c.name='独立桌前 / 无靠背凳';c.position.set(.255,0,.713);desk.add(c);
 const sit=rcyl(.227,.211,.051,M.body,42);sit.position.y=.462;c.add(sit);
 for(const x of [-.141,.141])for(const z of [-.141,.141]){
  c.add(rbox(.033,.427,.033,M.aluDark,x,.214,z,.005));
 }
 c.add(rbox(.282,.024,.023,M.aluDark,0,.205,.135,.003));
 c.add(rbox(.282,.024,.023,M.aluDark,0,.205,-.135,.003));
 deskRig={desk,lap,face,screen};
}
let auditRemote=null;
function sceneTransforms(){
 const local=o=>({p:o.position.toArray(),q:o.quaternion.toArray(),s:o.scale.toArray()});
 return {bench:local(R.bench),fixture:local(R.fixture),part:local(R.part),overhead:local(R.camG),
  mount:local(R.rig),side:local(R.cam2),sideStand:local(R.cam2Stand)};
}
// In idle shots the exact same tool rests flat in the unoccupied surface
// strip at the operator edge. Use rendered mesh extrema, not a guessed height.
function parkOriginalTool(){
 R.tool.visible=true;
 R.tool.position.set(.12,.86,.758);
 R.tool.rotation.set(0,0,-Math.PI/2);
 R.toolLedGlow.material.opacity=0;
 R.toolLedMat.emissiveIntensity=.028;
 R.tool.updateMatrixWorld(true);
 function physicalBox(){
  const o=new THREE.Box3();
  R.tool.traverse(m=>{
   if(!m.isMesh)return;
   if(m.geometry.boundingBox===null)m.geometry.computeBoundingBox();
   o.union(m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld));
  });
  return o;
 }
 R.tool.position.y+=.86065-physicalBox().min.y;
 R.tool.updateMatrixWorld(true);
 const b=physicalBox();
 if(!Number.isFinite(b.min.y)||Math.abs(b.min.y-.86065)>.00015||b.min.z<.694||b.max.z>.845)
  throw Error('Parked tool not safely seated outside inspection area');
 if(v3ToolShadow){
  v3ToolShadow.visible=true;
  v3ToolShadow.position.set((b.min.x+b.max.x)*.5,.86073,.758);
  v3ToolShadow.scale.set(3.34,.87,1);
  v3ToolShadow.material.opacity=.40;
 }
 return {min:b.min.toArray(),max:b.max.toArray(),rollAngle:R.tool.rotation.z};
}
function seatRemote(shot,t){
 const before=sceneTransforms();
 buildRemote();
 const {desk,face,screen}=deskRig;
 // The locked overhead camera was intentionally omitted only IN its own POV;
 // this is a room camera, so both original cameras and mounting structures stay visible.
 R.camG.visible=R.cam2.visible=R.cam2Stand.visible=R.rig.visible=true;
 const verified=JSON.stringify(before)===JSON.stringify(sceneTransforms());
 if(!verified)throw new Error('Original workcell geometry transform changed');
 auditRemote={unchanged:verified,original:before,overheadVisible:R.camG.visible,sideVisible:R.cam2.visible,
   bracketVisible:R.rig.visible,originalRigChildren:R.rig.children.length,freestandingGap:2.552-.67-1.5};
 R.frustum.visible=R.cam2Frustum.visible=R.zoneLine.visible=false;
 R.camCable.visible=R.deskLead.visible=false;
 screen.material.map=null;screen.material.needsUpdate=true;
 auditRemote.parkedTool=parkOriginalTool();
 if(shot.startsWith('work'))return;
 R.worker.visible=true;
 R.pose({pos:V3(0,.67,.48),theta:.01},t);
 const delta=.576-R.hips.position.y;
 R.hips.position.y+=delta;R.torso.position.y+=delta;R.head.position.y+=delta;
 R.worker.position.set(desk.position.x+.255,0,desk.position.z+.713);
 const shift=(a,b,c)=>V3(a,b,c).applyQuaternion(R.torso.quaternion).add(R.hips.position);
 function match(r,origin,end,hint,gloveAngle){
  const z=end.clone().sub(origin), real=z.length();
  z.normalize();const a=r.L1,b=r.L2,len=Math.min(a+b-.0001,Math.max(.06,real));
  const u=(a*a+len*len-b*b)/(2*len),v=Math.sqrt(Math.max(0,a*a-u*u));
  const joint=origin.clone().addScaledVector(z,u).addScaledVector(hint.projectOnPlane(z).normalize(),v);
  function aim(o,start,finish,rest){
   const y=finish.clone().sub(start),l=y.length();y.normalize();
   const z=V3(Math.abs(y.x)>.97?0:1,0,Math.abs(y.x)>.97?1:0).cross(y).normalize();
   o.position.copy(start);o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(y.clone().cross(z),y,z));o.scale.y=l/rest;
  }
  aim(r.upper,origin,joint,a);aim(r.fore,joint,end,b);
  r.joint.copy(joint);r.shoulder.copy(origin);r.hand.copy(end);r.reach=real;
  r.glove.position.copy(end);r.glove.rotation.copy(gloveAngle);r.skin();
 }
 const phase=shot==='releaseSend'?1.0:0;
 for(const arm of [R.armL,R.armR]){
  const k=arm.sgn;
  const wrist=V3(k*.116,.825+(k>0?.004*phase:0),-.491-(k>0?.028*phase:0));
  const hand=wrist.clone().add(V3(-.012,.000,-.040));
  match(arm,shift(k*.197,.495,0),wrist,V3(k*.73,-.53,.39),new THREE.Euler(k>0?1.54:.085,-k*.16,-k*.04));
  arm.glove.position.copy(hand);
 }
 for(const leg of R.legs){
  const k=leg.sgn,foot=V3(k*.139,0,-.427);
  match(leg,V3(k*.087,.552,.021),foot.clone().add(V3(0,.106,0)),V3(k*.087,.45,-1),new THREE.Euler(0,-k*.074,0));
  leg.glove.position.copy(foot);
  leg.contact.position.copy(foot).add(V3(0,.005,-.061));
  leg.contact.material.opacity=.75;
 }
 // Cameras stay on the same side of both screens for the matched cut.
 // Both screens are to the seated user’s front. Their orientations are
 // preserved at every editorial camera position.
 // Show the continuous flat top first, then cut closer from the same
 // work side to either physical screen or the original switch.
 const shotMap={
  releaseWide:[V3(2.41,2.22,3.14),V3(1.335,1.165,-.085),59.0],
  releaseEst:[V3(2.89,1.69,1.96),V3(1.99,1.025,.045),50.0],
  releaseLaptop:[V3(3.21,1.37,1.115),V3(2.842,.925,.045),32.0],
  releaseSend:[V3(3.21,1.37,1.115),V3(2.842,.925,.045),32.0],
  releaseMonitor:[V3(2.88,1.40,.823),V3(2.350,1.191,-.250),35.0],
  releaseWire:[V3(3.38,1.51,-.937),V3(2.867,.831,-.23),34.0],
 };
 const [where,look,fov]=shotMap[shot];
 camera.up.set(0,1,0);
 camera.position.copy(where);
 camera.lookAt(look);
 camera.fov=fov;camera.updateProjectionMatrix();camera.updateMatrixWorld(true);
}
function remoteQuad(which){
 const {face,screen}=deskRig;
 const o=(which==='lap'?face:screen);
 const w=o.geometry.parameters.width/2,h=o.geometry.parameters.height/2;
 const k=(x,y)=>{
  const v=o.localToWorld(V3(x,y,0)).project(camera);
  return [ ((v.x+1)*720)-180, (1-v.y)*540 ];
 };
 return [k(-w,h),k(w,h),k(w,-h),k(-w,-h)];
}

function sightline(){
 const seatEye=R.head.localToWorld(V3(0,.018,-.081));
 const laptop=deskRig.face.getWorldPosition(V3());
 const host=deskRig.screen.getWorldPosition(V3());
 const work=V3(.83,1.54,1.10);
 const q=deskRig.screen.getWorldQuaternion(new THREE.Quaternion());
 const outward=V3(0,0,1).applyQuaternion(q);
 const ray=(a,b)=>a.clone().sub(b).normalize();
 const h=(e,o)=>{const q=o.clone().sub(e);return Math.atan2(q.x,-q.z)};
 return {
  seat:seatEye.toArray(),lap:laptop.toArray(),display:host.toArray(),normal:outward.toArray(),
  seatTurn:Math.abs(h(seatEye,laptop)-h(seatEye,host))*180/Math.PI,
  seatedOffAxis:outward.angleTo(ray(seatEye,host))*180/Math.PI,
  workEdgeOffAxis:outward.angleTo(ray(work,host))*180/Math.PI
 };
}
function remoteMask(){
 const black=new THREE.MeshBasicMaterial({color:0x000000,toneMapped:false});
 const red=new THREE.MeshBasicMaterial({color:0xff0000,toneMapped:false});
 const green=new THREE.MeshBasicMaterial({color:0x00ff00,toneMapped:false});
 const saved=[];
 R.scene.traverse(o=>{
  if(o.isMesh){
   saved.push([o,'material',o.material]);
   o.material=o===deskRig.face?red:o===deskRig.screen?green:black;
  }else if(o.isSprite||o.isLine){
   saved.push([o,'visible',o.visible]);o.visible=false;
  }
 });
 renderer.render(scene,camera);
 const canvas=window.__remoteID || (window.__remoteID=document.createElement('canvas'));
 if(canvas.width!==1080||canvas.height!==1080)canvas.width=canvas.height=1080;
 canvas.getContext('2d',{alpha:false}).drawImage(renderer.domElement,180,0,1080,1080,0,0,1080,1080);
 const out=canvas.toDataURL('image/png').split(',')[1];
 for(const [o,key,value] of saved)o[key]=value;
 black.dispose();red.dispose();green.dispose();
 return out;
}
