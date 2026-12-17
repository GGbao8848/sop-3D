// Original illustrative props. No dimensions or plant geometry from field images.
import {box,pin,std,bolt} from './parts.js';
import {createOperator} from './operator.js';
let extras;
function prototypeBench(){
 const plate=new THREE.Group();R.scene.add(plate);
 const metal=std(0xafb9be,{metalness:.5,roughness:.29}),titanium=std(0x697d8b,{metalness:.58,roughness:.33}),poly=std(0x13191c),gold=std(0xf6b430),grip=std(0x1c2c39),silver=std(0xcdd6d6,{metalness:.55,roughness:.23});
 plate.add(box(2.17,.042,.548,metal,0,.921,.4,.016));
 for(let a of [-1,1]){
   plate.add(box(1.97,.025,.042,titanium,0,.956,.40+a*.237,.009));
   plate.add(box(.30,.05,.27,titanium,.42*a,.963,.42,.025));
   plate.add(box(.255,.019,.239,metal,.42*a,.991,.42,.01));
   for(let z of [.349,.483])for(let s of [-1,1]){
     const x=.42*a+.077*s;
     pin(plate,titanium,x,1.0035,z,.028,.005);
     pin(plate,silver,x,1.013,z,.021,.017,'y',6);
     pin(plate,poly,x,1.022,z,.011,.001,'y',6);
   }
   for (let x=-.85;x<.87;x+=.42)bolt(plate,R.M,x,.9685,.4+a*.237,.017);
 }
 for(let x of [-.835,.835,0]){
  pin(plate,titanium,x,.966,.40,.113,.055);
  pin(plate,metal,x,.996,.40,.103,.021);
  pin(plate,poly,x,1.007,.4,.080,.004);
  pin(plate,titanium,x,1.010,.4,.062,.011);
  for(let i=0;i<5;i++){const th=i*2*Math.PI/5;bolt(plate,R.M,x+.09*Math.cos(th),1.007,.4+.09*Math.sin(th),.012);}
 }
 function wrench(i){
  const g=new THREE.Group();R.scene.add(g);
  const mat=i===0?std(0x21272f):std(0x0869b7);const orn=std(0xff781c);
  pin(g,titanium,0,.04,0,.026,.077); pin(g,silver,0,.019,0,.029,.031);
  pin(g,poly,0,.058,0,.028,.012);pin(g,metal,0,.087,0,.032,.032);
  pin(g,grip,0,.105,0,.024,.008);pin(g,silver,0,.11,0,.016,.006);
  g.add(box(.15,.024,.035,metal,.084,.085,0,.009));
  pin(g,titanium,.073,.085,0,.019,.016,'x'); pin(g,poly,.093,.085,0,.023,.019,'x');
  let actuator;
  if(i===1) {
    pin(g,mat,.173,.085,0,.030,.149,'x',48);
    pin(g,poly,.233,.085,0,.031,.022,'x',40);
    pin(g,poly,.129,.085,0,.032,.014,'x',40);
    actuator=new THREE.Group();actuator.position.set(.127,.117,.023);g.add(actuator);
    actuator.add(box(.195,.008,.019,silver,.084,0,0,.0035));
    pin(g,titanium,.127,.117,.023,.007,.025,'z',24);
  } else {
    g.add(box(.151,.051,.052,mat,.172,.085,0,.014));g.add(box(.105,.01,.040,poly,.166,.11,0,.004));
  g.add(box(.058,.005,.024,grip,.148,.116,0,.003));
  for(let i=0;i<2;i++)pin(g,orn,.189+i*.014,.116,0,.005,.004);actuator=box(.041,.009,.016,orn,.291,.104,.026,.004);g.add(actuator);}
  const led=std(0x0c7a52,{emissive:0x15ff82,emissiveIntensity:0});
  pin(g,led,.104,.085,0,.032,.009,'x');
  g.add(box(.17,.045,.046,poly,.31,.085,0,.021));
  for(let x=.236;x<.397;x+=.012)pin(g,grip,x,.085,0,.023,.004,'x');
  pin(g,i?poly:orn,.391,.085,0,.025,.013,'x');pin(g,poly,.402,.085,0,.025,.012,'x');
  return {g,led,actuator};
 }
 return {plate,tools:[wrench(0),wrench(1)],other:createOperator(R.scene)};
}
function prototypePose(id,t){
 if(id==='roomOriginal'){
   buildRemote();
   R.camG.visible=R.cam2.visible=R.cam2Stand.visible=R.rig.visible=true;
   R.frustum.visible=R.cam2Frustum.visible=R.zoneLine.visible=false;
   R.camCable.visible=R.deskLead.visible=false;
   R.worker.visible=true;R.pose({pos:V3(-.40,.925,.56),theta:0},102);
   parkOriginalTool();
   camera.up.set(0,1,0);
   camera.position.set(1.86,2.82,4.64);
   camera.lookAt(V3(.68,1.22,.09));camera.fov=49.2;
   camera.updateProjectionMatrix();camera.updateMatrixWorld();lightV3(id);
   window.__ergonomics=[];
   return;
 }
 const ex=extras??=prototypeBench();
 const u=Math.min(1,Math.max(0,(t-102)/1.15));
 const e=smooth(0,1,u);
 R.part.visible=false;R.tool.visible=false;R.hitGlow.visible=false;
 R.frustum.visible=false;R.zoneLine.visible=false;R.cam2Frustum.visible=false;
 const duo=id==='duo'||id==='topduo';
 const onlyB=id==='blue';
 R.worker.visible=!onlyB;
 ex.other.worker.visible=duo||onlyB;
 window.__ergonomics=[];
 for(let i=0;i<2;i++){
  const {g,led,actuator}=ex.tools[i];
  g.visible=duo||(onlyB ? i===1 : i===0);
  if(!g.visible)continue;
  const a=i?1:-1;
  const x=a*.42-.077,z=.483;
  const seat=smooth(i*.07,.34+i*.07,u);
  const press=smooth(.43+i*.045,.60+i*.045,u)*(1-smooth(.86,.98,u));
  const lamp=smooth(.64+i*.035,.67+i*.035,u);
  // Origin is the socket's bolt axis. The body extends along +Z toward
  // the worker. From their hand toward the bolt, it points forward (-Z).
  g.position.set(x+.010*(1-seat),1.008+.047*(1-seat),z+.020*(1-seat));
  g.rotation.y=-Math.PI/2;
  if(i===1)actuator.rotation.z=.005-.088*press;
  else actuator.position.y=.104-.006*press;
  // Use the original right-hand grip without mirroring. Index +thumb
  // point toward the socket; wrist and cuff remain on the shoulder side.
  const qTool=g.quaternion.clone();
  const qHand=new THREE.Quaternion().setFromAxisAngle(V3(1,0,0),-Math.PI/2)
      .multiply(new THREE.Quaternion().setFromAxisAngle(V3(0,1,0),.55-.15*press));
  const pos=V3(.306,.085,0).applyQuaternion(qTool).add(g.position);
  const person=i?ex.other:R;
  person.pose({pos,theta:0,handleQ:qHand,aimForward:true},t);
  person.armR.glove.scale.set(1,1,1);
  led.emissiveIntensity=1.62*lamp;
  person.worker.updateMatrixWorld(true);g.updateMatrixWorld(true);
  const forward=V3(0,0,-1).applyQuaternion(person.torso.getWorldQuaternion(new THREE.Quaternion()));
  forward.y=0;forward.normalize();
  const axis=V3(-1,0,0).applyQuaternion(qTool);
  const shoulder=V3(1,0,0).applyQuaternion(person.torso.getWorldQuaternion(new THREE.Quaternion()));
  shoulder.y=0;shoulder.normalize();
  const dir=V3(0,1,0).applyQuaternion(qHand);
  const thumb=V3(-.0348,.0088,.0118);person.armR.glove.localToWorld(thumb);
  const contact=i?actuator.localToWorld(V3(.172,.004,0)):actuator.localToWorld(V3(.005,.004,0));
  const thumbDist=thumb.distanceTo(contact);
  window.__ergonomics.push({tool:i,forward:[forward.x,forward.y,forward.z],
    axis:[axis.x,axis.y,axis.z],shoulderAngle:axis.angleTo(shoulder)*180/Math.PI,
    wristSide:person.armR.hand.x>person.armR.shoulder.x,
    indexTowardSocket:dir.dot(axis), seat, press, lamp,
    thumbDistanceMM:thumbDist*1000,
    socketErrorMM:Math.hypot(g.position.x-x,g.position.z-z)*1000,
    socketBottomMM:(g.position.y+.0035)*1000});
 }
 camera.up.set(0,1,0);
 if(id==='roomNew'){
   buildRemote();
   R.camG.visible=R.cam2.visible=R.cam2Stand.visible=R.rig.visible=true;
   R.frustum.visible=R.cam2Frustum.visible=R.zoneLine.visible=false;
   R.camCable.visible=R.deskLead.visible=false;
   camera.position.set(1.86,2.82,4.64);
   camera.lookAt(V3(.68,1.22,.09));camera.fov=49.2;
 } else if(id==='blue'){
  camera.position.set(-.30-.018*e,1.56,.22+.014*e);
  camera.lookAt(V3(.343,1.085,.667));camera.fov=47.0;
 } else if(id==='wrench'){
  camera.position.set(-1.14-.018*e,1.56,.22+.014*e);
  camera.lookAt(V3(-.497,1.085,.667));camera.fov=47.0;
 }else if(id==='duo'){
  camera.position.set(-.17+.052*e,2.23,-1.17);
  camera.lookAt(V3(-.065,1.204,.625));camera.fov=56.5;
 }else{
  camera.position.set(0,2.71+.020*e,.57);
  camera.up.set(0,0,-1); camera.lookAt(V3(-.071,.9,.57));camera.fov=55.8;
 }
 camera.updateProjectionMatrix();camera.updateMatrixWorld();
 lightV3(id);
}
