// Dimensions in metres; physical camera axis and sensor share one actual lens.
const C={top0:[0,2.24,.4],top1:[.23,1.86,-.08],topAim:[0,.945,.4],side0:[-3.3,1.56,.4],side1:[-1.90,1.79,-.27],side2:[-4.03,1.95,-.38],sideAim:[0,1.10,.42],width:.040,gauge:.006,stripY:1.52};
const T=THREE,V=a=>new T.Vector3(...a),Y=V([0,1,0]),Z=V([0,0,1]),D=V([0,0,-1]),e4=t=>(t=Math.max(0,Math.min(1,t)),t*t*(3-2*t));
const out=document.createElement('canvas');out.id='film';out.width=out.height=1080;document.body.appendChild(out);const ctx=out.getContext('2d',{alpha:false});
const strip=new T.Group(),mount=new T.Group(),metal=new T.MeshStandardMaterial({color:0xa9afb3,roughness:.38,metalness:.63}),iron=new T.MeshStandardMaterial({color:0x4d5558,roughness:.52,metalness:.44});scene.add(strip,mount);
function mbox(g,n,dx,dy,dz,x,y,z,m){let q=new T.Mesh(new T.BoxGeometry(dx,dy,dz),m);q.name=n;q.position.set(x,y,z);q.castShadow=q.receiveShadow=true;g.add(q);return q;}
function adj(q,a,b){q.position.copy(a).lerp(b,.5);let d=b.clone().sub(a);q.scale.y=d.length();q.quaternion.setFromUnitVectors(Y,d.normalize());}
function beam(g,n,a,b,w,d,m=iron){let q=mbox(g,n,w,1,d,0,0,0,m);adj(q,a,b);return q;}
const bt=V(C.top0),sy=C.stripY;scene.updateMatrixWorld(true);
const projectTip=i=>{let p=R.studs[i].tip.getWorldPosition(new T.Vector3());return bt.clone().lerp(p,(bt.y-sy)/(bt.y-p.y));},a0=projectTip(1),a1=projectTip(14),xz=z=>(a0.x+a1.x)*.5;
const rear=V([xz(-.64),sy,-.64]),fore=V([xz(.78),sy,.78]),mid=rear.clone().lerp(fore,.5);
const ribbon=mbox(strip,'40 mm 直挡条',C.width,C.gauge,rear.distanceTo(fore),mid.x,mid.y,mid.z,metal);ribbon.rotation.y=Math.atan2(fore.x-rear.x,fore.z-rear.z);
mbox(strip,'后夹柱',.04,sy-.86,.043,rear.x,(sy+.86)/2,-.64,iron);mbox(strip,'底脚',.105,.02,.105,rear.x,.88,-.64,iron);
for(const dy of [-.014,.015])mbox(strip,'夹爪',.066,.017,.08,rear.x,sy+dy,-.64,iron).rotation.y=ribbon.rotation.y;
beam(mount,'导轨',V([0,2.47,-.82]),V([0,2.47,.55]),.033,.043);const carr=mbox(mount,'滑座',.09,.054,.09,0,2.47,.4,iron),post=beam(mount,'支撑',V([0,2.47,.4]),V([0,2.4,.4]),.023,.025),rail=beam(mount,'横滑轨',V([0,2.48,.4]),V([.01,2.48,.4]),.027,.030);
const topB=[],sideB=[];for(const x of [-1.105,1.105])for(const y of [.90,1.005])for(const z of [.12,.68])topB.push(V([x,y,z]));for(const x of [-1.02,1.04])for(const y of [1.08,1.26])for(const z of [.15,.65])sideB.push(V([x,y,z]));
function axis(o,l,target,off,up){let f=target.clone().sub(l).normalize();o.position.copy(l).addScaledVector(f,-off);o.up.copy(up);o.lookAt(target);o.updateMatrixWorld(true);return o.localToWorld(V([0,0,off]));}
function rig(t,s){let l=bt.clone().lerp(V(C.top1),t),ta=V(C.topAim),ls=V(C.side0).lerp(V(s<0?C.side2:C.side1),Math.abs(s)),sa=V(C.sideAim);let top=axis(R.camG,l,ta,.1435,D),side=axis(R.cam2,ls,sa,.12,Y);let b=R.camG.localToWorld(V([0,0,-.123])),a=V([b.x,2.47,b.z]);carr.position.copy(a);adj(post,a,b);adj(rail,V([0,2.47,b.z]),V([Math.abs(b.x)<.001?.001:b.x,2.47,b.z]));R.cam2Stand.position.set(R.cam2.position.x,0,R.cam2.position.z);R.cam2Stand.scale.y=(R.cam2.position.y-.06)/1.77;R.cam2LensPos.copy(side);return {top,side,ta,sa};}
let world,shadowDone=false;
function prep(t,on=true,tk=0,sk=0,gray=false,empty=false,led=null,onlyPart=false){
 applyWorld(t,72);lightV3('replayTop');R.inspect.visible=R.closeLight.visible=R.frustum.visible=R.cam2Frustum.visible=R.zoneLine.visible=R.lensGlow.visible=R.ledGlow.visible=R.cam2LedGlow.visible=R.hitGlow.visible=false;strip.visible=on;R.part.visible=!empty;R.tool.visible=R.worker.visible=!empty&&!onlyPart;R.camCable.visible=false;if(!R.tool.visible)v3ToolShadow.visible=false;shadowDone=false;
 R.M.bench.color.copy(zbench);R.M.benchEdge.color.copy(zbEdge);if(gray){R.M.bench.color.setHex(0x73787c);R.M.benchEdge.color.setHex(0x53585e);}
 let lit=led===null?ledOn(t):!!led;R.toolLedMat.emissiveIntensity=lit?3.6:.05;R.toolLedGlow.material.opacity=lit?.78+.04*Math.sin(t*18):0;const s=rig(tk,sk);scene.updateMatrixWorld(true);
 world={...s,t,tk,sk,on,gray,empty,led:lit,tool:R.tool.localToWorld(V([0,.018,0])),hand:R.armR.glove.getWorldPosition(new T.Vector3()),lamp:R.toolLed.getWorldPosition(new T.Vector3())};}
const ray=new T.Raycaster();function hits(a,b){let d=b.clone().sub(a);ray.set(a,d.clone().normalize());ray.near=.0005;ray.far=d.length()-.0005;return strip.visible&&ray.intersectObject(strip,true).length>0;}
function fit(cp,aim,up,bounds,asp,safe){camera.up.copy(up);camera.position.copy(cp);camera.lookAt(aim);camera.updateMatrixWorld(true);let ma=0;for(const b of bounds){let z=b.clone().applyMatrix4(camera.matrixWorldInverse);ma=Math.max(ma,Math.abs(z.x)/(asp*-z.z),Math.abs(z.y)/-z.z);}return 2*Math.atan(ma/safe)*180/Math.PI;}
function config(name,k,w,h){let p,aim,f,up=Y,x=(a,b)=>a+(b-a)*k,v=(x,y,z)=>V([x,y,z]);R.camG.visible=R.cam2.visible=R.rig.visible=R.cam2Stand.visible=mount.visible=true;
 if(name==='top'||name==='side'){let t=name==='top';p=t?world.top:world.side;aim=t?world.ta:world.sa;up=t?D:Y;f=fit(p,aim,up,t?topB:sideB,w/h,t?.865:.8);if(t)R.camG.visible=false;else R.cam2.visible=R.cam2Stand.visible=false;}
 else if(name==='overview'||name==='pull'){if(name==='pull')k=1-k;p=v(x(3.35,2.68),x(3.03,2.8),x(4.8,4.4));aim=v(x(-.57,-.4),1.22,.1);f=x(45,40);}
 else if(name==='strip'){p=v(x(-1.42,-1.18),x(1.85,1.66),x(1.50,1.26));aim=v(-.08,1.32,.30);f=x(35,31);}
 else if(name==='mount'){p=v(x(2.4,2.18),x(2.48,2.27),x(2.8,2.6));aim=v(.01,1.70,-.08);f=x(39,37);}
 else if(name==='sideRig'){p=v(x(-3.8,-3.3),x(2.6,2.38),x(3.85,3.36));aim=v(x(-1,-.88),1.22,.12);f=x(46,42);}
 else if(name==='grip'||name==='lamp'){p=world.tool.clone().add(v(x(-.92,-.73),x(.48,.53),x(.69,.61)));aim=world.tool.clone().add(v(0,name==='lamp'?.16:.10,0));f=x(32,28);}
 else if(name==='table'){p=v(x(1.82,1.56),x(2.27,2.13),x(2.63,2.37));aim=v(.0,1.08,.23);f=x(39,37);}else throw Error(name);
 camera.up.copy(up);camera.position.copy(p);camera.lookAt(aim);camera.aspect=w/h;camera.fov=f;camera.updateProjectionMatrix();camera.updateMatrixWorld();return {p,aim,f};}
