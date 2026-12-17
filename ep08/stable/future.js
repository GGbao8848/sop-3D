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
    actuator=box(.189,.009,.022,silver,.215,.126,0,.004);actuator.rotation.z=.10;g.add(actuator);
    pin(g,titanium,.14,.119,0,.007,.029,'z',24);
  } else {
    g.add(box(.151,.051,.052,mat,.172,.085,0,.014));g.add(box(.105,.01,.040,poly,.166,.11,0,.004));
  g.add(box(.058,.005,.024,grip,.148,.116,0,.003));
  for(let i=0;i<2;i++)pin(g,orn,.189+i*.014,.116,0,.005,.004);actuator=box(.058,.010,.012,orn,.268,.107,-.006,.005);g.add(actuator);}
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
 const ex=extras??=prototypeBench();
 const u=Math.min(1,Math.max(0,(t-102)/1.15));
 const e=smooth(0,1,u);
 R.part.visible=false;R.tool.visible=false;R.hitGlow.visible=false;
 R.frustum.visible=false;R.zoneLine.visible=false;R.cam2Frustum.visible=false;
 const duo=id==='duo'||id==='topduo'||id==='blue';
 ex.other.worker.visible=duo;
 for(let i=0;i<2;i++){
  const {g,led,actuator}=ex.tools[i];g.visible=!i||duo;
  const a=i?1:-1;
  // Seat the socket vertically, press the electrical actuator, keep the
  // housing orientation fixed. This is not a manually swung wrench.
  const seat=smooth(i*.07,.34+i*.07,u);
  const press=smooth(.43+i*.045,.60+i*.045,u)*(1-smooth(.86,.98,u));
  const lamp=smooth(.64+i*.035,.67+i*.035,u);
  g.position.set(a*.42-.077+.011*(1-seat),1.008+.045*(1-seat),.483+.022*(1-seat));
  g.rotation.y=-.13+.045*i;
  actuator.position.y=(i===1?.126:.107)-(.011+.003*i)*press;
  if(i===1)actuator.rotation.z=.10-.135*press;
  const rot=new THREE.Quaternion().setFromAxisAngle(V3(0,0,1),-Math.PI/2).premultiply(g.quaternion);
  const pos=V3(.301,.085,0).applyQuaternion(g.quaternion).add(g.position);
  const person=i?ex.other:R;
  person.pose({pos,theta:0,handleQ:rot},t);
  person.armR.glove.scale.set(1,.986+.014*(1-press),1);
  led.emissiveIntensity=1.62*lamp;
 }
 camera.up.set(0,1,0);
 if(id==='blue'){
  camera.position.set(.68-.023*e,1.52,-.225+.012*e);
  camera.lookAt(V3(.538,1.077,.475));camera.fov=48;
 } else if(id==='wrench'){
  camera.position.set(-.277-.026*e,1.41,-.220+.015*e);
  camera.lookAt(V3(-.296,1.077,.475));camera.fov=51.8;
 }else if(id==='duo'){
  camera.position.set(-.19+.065*e,2.11,-1.32);
  camera.lookAt(V3(-.025,1.246,.564));camera.fov=55.5;
 }else{
  camera.position.set(0,2.71+.020*e,.45);
  camera.up.set(0,0,-1); camera.lookAt(V3(.093,.9,.45));camera.fov=57;
 }
 camera.updateProjectionMatrix();camera.updateMatrixWorld();
 lightV3(id);
}
