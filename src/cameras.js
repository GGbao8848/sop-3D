import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// Metres, Y up. Positions are housing centres; both look down local -Z.
export const CAMERA_DEFAULTS = {
  overhead: { position:[0,2.15,0], target:[0,1.05,0], fov:53, aspect:16/9 },
  side: { position:[-3.15,1.8,0], target:[-.06,1.23,0], fov:13, aspect:16/9 }
};

const V = (...a) => new T.Vector3(...a);
const vec = a => a.isVector3 ? a.clone() : V(...a);
const Y=V(0,1,0);
const metal=(color,metalness=.45,roughness=.29)=>new T.MeshStandardMaterial({color,metalness,roughness});
function palette(){
  return {
    shell:metal(0xe4ebf0,.23), alloy:metal(0xa7b5c4,.58), bevel:metal(0xd4dde4,.52),
    dark:metal(0x1e2b37,.42,.38), rubber:metal(0x121c25,.04,.65),
    groove:metal(0x334453), black:metal(0x090f1b,.26,.42), ring:metal(0x19787e),
    glass:new T.MeshPhysicalMaterial({color:0x062744,roughness:.1,metalness:.28,
      clearcoat:1,clearcoatRoughness:.08,emissive:0x021227}),
    glint:new T.MeshBasicMaterial({color:0x90dfef}),
    led:new T.MeshStandardMaterial({color:0x52efc6,emissive:0x19c295,emissiveIntensity:.85})
  };
}

function group(parent,name){
  const g=new T.Group();
  g.name=name;
  parent.add(g);
  return g;
}
function part(g,geometry,material,xyz){
  const m=new T.Mesh(geometry,material);
  m.castShadow=m.receiveShadow=true;
  m.position.copy(vec(xyz));
  g.add(m);
  return m;
}
function box(g,mat,pos,dims,r=0){
  return part(g,r ? new RoundedBoxGeometry(...dims,1,r) : new T.BoxGeometry(...dims),mat,pos);
}
function rod(g,mat,pos,r,h,axis='y',n=24){
  const geo=new T.CylinderGeometry(r,r,h,n);
  if(axis==='z') geo.rotateX(Math.PI/2);
  if(axis==='x') geo.rotateZ(Math.PI/2);
  return part(g,geo,mat,pos);
}
function screw(g,m,pos,axis='y',s=.006){
  rod(g,m.bevel,pos,s,s*.55,axis,12);
  rod(g,m.black,pos,s*.52,s*.6,axis,6);
}
function cable(g,m,path){
  const curve=new T.CatmullRomCurve3(path.map(vec));
  part(g,new T.TubeGeometry(curve,path.length*5,.006,8,false),m.rubber,[0,0,0]);
}

// Merge rigid details into a single draw per material. Housings, mounts
// and sight lines can still be hidden or transformed independently.
function batch(g){
  g.updateWorldMatrix(true,true);
  const inv=g.matrixWorld.clone().invert(), buckets=new Map();
  g.traverse(mesh=>{
    if(!mesh.isMesh) return;
    const geo=mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry;
    geo.applyMatrix4(new T.Matrix4().multiplyMatrices(inv,mesh.matrixWorld));
    const list=buckets.get(mesh.material)||[];
    list.push(geo); buckets.set(mesh.material,list);
    if(mesh.geometry!==geo) mesh.geometry.dispose();
  });
  g.clear();
  for(const [mat,list] of buckets){
    const mesh=part(g,mergeGeometries(list),mat,[0,0,0]);
    mesh.name=g.name+' · '+mat.color.getHexString();
    list.forEach(geo=>geo.dispose());
  }
}

// Aluminium profile with inset T-slots and machined edges.
function rail(g,m,a,b,w){
  const start=vec(a),end=vec(b),axis=end.clone().sub(start),len=axis.length();
  const p=group(g,'T slot');
  p.position.lerpVectors(start,end,.5);
  p.quaternion.setFromUnitVectors(Y,axis.normalize());
  box(p,m.alloy,[0,0,0],[w,len,w],.004);
  for(let k=0;k<4;k++){
    const face=group(p,'Slot');
    face.rotation.y=k*Math.PI/2;
    box(face,m.groove,[0,0,w*.5],[w*.2,len,.001]);
    for(const s of [-1,1]) box(face,m.bevel,[s*w*.134,0,w*.5],[w*.038,len,.0012]);
  }
}

function machineCamera(g,m,color,tele){
  const paint=metal(color,.25);
  box(g,m.dark,[0,0,0],[.126,.112,.145],.012);
  box(g,m.shell,[0,0,.004],[.13,.116,.108],.012);
  box(g,paint,[0,0,-.048],[.132,.118,.012],.006);
  box(g,m.groove,[0,0,-.066],[.133,.119,.018],.008);
  box(g,m.alloy,[0,0,.064],[.129,.115,.009],.004);
  for(const x of [-.052,.052]) for(const y of [-.046,.046]){
    screw(g,m,[x,y,-.075],'z',.005);
    screw(g,m,[x,y,.0725],'z',.0045);
  }
  // Cooling fins, identification stripes and status lights.
  for(const s of [-1,1]){
    const x=s*.065;
    box(g,m.groove,[x,.002,.008],[.002,.068,.076],.001);
    for(let k=-3;k<=3;k++)
      box(g,m.alloy,[x+s*.0016,.002,.008+k*.01],[.004,.068,.005],.0015);
    box(g,paint,[x,-.044,-.011],[.003,.007,.05],.001);
    box(g,m.dark,[x,-.044,.032],[.003,.007,.021],.001);
    box(g,m.led,[x+s*.001,-.044,.036],[.004,.003,.007]);
  }
  // Threaded connector, locking nut and strain relief.
  for(const [r,z,len,mat] of [
    [.015,.076,.009,m.bevel],[.011,.086,.013,m.groove],
    [.012,.095,.008,m.alloy],[.008,.108,.021,m.rubber],
  ]) rod(g,mat,[.034,0,z],r,len,'z',16);

  let z=-.075;
  const section=(r,len,mat)=>{
    rod(g,mat,[0,0,z-len/2],r,len,'z',40);
    z-=len;
  };
  section(.046,.006,m.bevel); section(.041,.012,m.dark);
  section(.043,.005,m.alloy); section(.044,.014,m.black);
  section(.040,tele?.029:.010,m.groove);
  section(.043,.005,paint); section(.043,.004,m.dark);
  const focusStart=z;
  section(.047,.024,m.black);
  for(let i=0;i<32;i++){
    const a=i*Math.PI/16;
    box(g,m.groove,[.0468*Math.sin(a),.0468*Math.cos(a),focusStart-.012],
      [.004,.002,.021]).rotation.z=-a;
  }
  section(.046,.003,m.bevel); section(.0465,.011,m.dark);
  section(.044,.003,m.black); section(.039,.0008,m.ring);
  section(.037,.0009,m.black); section(.033,.0009,m.glass);
  section(.022,.0006,m.black); section(.018,.0005,m.glass);
  const lens=part(g,new T.SphereGeometry(.015,24,12),m.glass,[0,0,z]);
  lens.scale.z=.25;
  const glint=part(g,new T.SphereGeometry(.003,12,8),m.glint,[-.008,.007,z-.003]);
  glint.scale.set(1.48,.6,.3);
  glint.rotation.z=.45;
  return z-.007;
}

// Back-edge base and braced cantilever over the centre of the station.
function cantilever(g,m,body,benchY,rearZ){
  const anchor=body.localToWorld(V(0,0,.104)),port=body.localToWorld(V(.034,0,.115));
  const x=anchor.x,y=anchor.y+.055,z=Math.min(rearZ,anchor.z-.13);
  box(g,m.dark,[x,benchY+.013,z],[.181,.026,.122],.006);
  for(const sx of [-1,1]) for(const sz of [-1,1])
    screw(g,m,[x+sx*.073,benchY+.026,z+sz*.041],'y',.008);
  rail(g,m,[x,benchY+.026,z],[x,y-.032,z],.072);
  rail(g,m,[x,y,z-.043],[x,y,anchor.z+.043],.064);
  for(const p of [z-.05,anchor.z+.05]) box(g,m.dark,[x,y,p],[.064,.064,.015],.004);
  box(g,m.groove,[x,benchY+.066,z],[.093,.08,.093],.006);
  box(g,m.ring,[x,benchY+.111,z],[.085,.012,.085],.003);
  for(const s of [-1,1]){
    const sx=x+s*.04;
    box(g,m.dark,[sx,y-.036,z],[.012,.142,.076],.004);
    box(g,m.dark,[sx,y,z+.056],[.012,.065,.115],.004);
    for(const [dy,dz] of [[0,0],[0,.083],[-.083,0]])
      screw(g,m,[sx+s*.006,y+dy,z+dz],'x',.009);
  }
  const length=Math.min(.245,(anchor.z-z)*.7);
  box(g,m.alloy,[x,y-length*.55,z+length*.55],[.04,.032,length*1.35],.004).rotation.x=-Math.PI/4;
  for(const [dy,dz] of [[-length,.04],[-.04,length]])
    box(g,m.dark,[x,y+dy,z+dz],[.058,.044,.044],.005);
  rod(g,m.dark,[x,anchor.y+.014,anchor.z],.033,.031);
  part(g,new T.SphereGeometry(.025,16,12),m.groove,anchor);
  rod(g,m.bevel,body.localToWorld(V(0,0,.084)),.015,.033);
  cable(g,m,[port,port.clone().add(V(.014,.044,0)),[x+.063,y+.047,anchor.z-.01],
    [x+.033,y+.05,anchor.z-.1],[x+.024,y+.044,z+.085],
    [x+.049,y+.033,z-.032],[x+.049,y-.048,z-.04],
    [x+.044,y-.153,z-.028],[x+.044,benchY+.18,z-.028],
    [x+.063,benchY+.062,z-.035],[x+.06,benchY+.025,z-.035]]);
  for(const h of [benchY+.26,y-.16]) box(g,m.rubber,[x+.004,h,z],[.097,.015,.087],.003);
  box(g,m.rubber,[x,y+.005,(z+anchor.z)/2],[.086,.094,.015],.003);
}

// Free-standing side camera: weighted cross-base, levelling feet and swivel.
function pedestal(g,m,body,floorY){
  const seat=body.localToWorld(V(0,-.09,0)),port=body.localToWorld(V(.034,0,.115));
  const x=seat.x,z=seat.z,y=seat.y,b=floorY;
  const p=group(g,'Floor stand');
  p.position.set(x,b,z);
  const h=y-b;
  for(const s of [-1,1]){
    box(p,m.groove,[s*.137,.05,0],[.082,.046,.46],.01);
    for(const t of [-1,1]){
      const position=[s*.137,.0155,t*.184];
      rod(p,m.rubber,position,.032,.031);
      rod(p,m.alloy,[position[0],.078,position[2]],.016,.013,'y',6);
      screw(p,m,[position[0],.084,position[2]],'y',.008);
      box(p,m.alloy,[position[0],.05,t*.226],[.073,.039,.012],.004);
    }
  }
  box(p,m.dark,[0,.083,0],[.35,.045,.215],.009);
  box(p,m.alloy,[0,.1175,0],[.163,.024,.164],.006);
  rail(p,m,[0,.129,0],[0,h-.07,0],.077);
  for(const s of [-1,1]) for(const t of [-1,1]){
    screw(p,m,[s*.068,.13,t*.068],'y',.008);
    screw(p,m,[s*.137,.107,t*.072],'y',.008);
  }
  box(p,m.groove,[0,.213,0],[.1,.165,.1],.006);
  box(p,m.ring,[0,.299,0],[.098,.014,.098],.003);
  for(const a of [.42,h*.55,h-.29]) box(p,m.dark,[-.006,a,0],[.104,.016,.084],.003);
  box(p,m.dark,[0,h-.119,0],[.098,.086,.098],.007);
  box(p,m.ring,[0,h-.075,0],[.097,.011,.097],.003);
  rod(p,m.groove,[0,h-.065,0],.052,.019);
  rod(p,m.bevel,[0,h-.048,0],.042,.015);
  rod(p,m.dark,[0,h-.028,0],.047,.027);
  rod(p,m.groove,[0,h,0],.032,.1,'z');
  for(const t of [-1,1]){
    rod(p,m.alloy,[0,h,.054*t],.024,.012,'z');
    screw(p,m,[0,h,.061*t],'z',.012);
  }
  const saddle=group(g,'Tilt cradle');
  saddle.position.copy(seat);
  saddle.quaternion.copy(body.quaternion);
  box(saddle,m.bevel,[0,.025,0],[.098,.015,.112],.004);
  box(saddle,m.dark,[0,.032,0],[.095,.006,.092],.002);
  cable(g,m,[port,port.clone().add(V(-.054,0,0)),[x-.215,y+.052,z+.021],
    [x-.198,y-.068,z],[x-.075,y-.155,z],[x-.047,y-.208,z],
    [x-.047,b+.38,z],[x-.056,b+.329,z],[x-.083,b+.28,z]]);
  box(p,m.dark,[-.077,.212,0],[.061,.136,.096],.008);
  box(p,m.alloy,[-.106,.213,0],[.008,.108,.079],.003);
  rod(p,m.groove,[-.083,.284,0],.014,.019);
}

function fieldOfView(parent,camera,distance,color){
  const g=group(parent,'Field of view');
  g.position.copy(camera.position);
  g.quaternion.copy(camera.quaternion);
  const h=distance*Math.tan(T.MathUtils.degToRad(camera.fov/2)), w=h*camera.aspect;
  const corners=[[-w,h,-distance],[w,h,-distance],[w,-h,-distance],[-w,-h,-distance]];
  const edges=[],sides=[];
  for(let i=0;i<4;i++){
    const a=corners[i],b=corners[(i+1)%4];
    edges.push(0,0,0,...a,...a,...b);
    sides.push(0,0,0,...a,...b);
  }
  const geo=points=>new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(points,3));
  g.add(new T.LineSegments(geo(edges),new T.LineBasicMaterial({
    color,transparent:true,opacity:.52,depthWrite:false,toneMapped:false
  })));
  const fill=new T.MeshBasicMaterial({
    color,transparent:true,opacity:.058,depthWrite:false,side:T.DoubleSide,toneMapped:false
  });
  fill.forceSinglePass=true;
  g.add(new T.Mesh(geo(sides),fill));
  return g;
}

/**
 * Build both rigs in an untransformed scene. Positions and targets accept
 * arrays or Vector3. Rebuild after changing the configuration to update
 * supports, wiring and optics together. No screen overlays are baked in.
 */
export function addCameras(scene,options={}){
  const m=palette(),root=group(scene,'Vision · 双机位');
  const setup=key=>{
    const top=key==='overhead';
    const config={...CAMERA_DEFAULTS[key],...options[key]};
    const target=vec(config.target);
    const tint=config.color ?? (top ? 0x199ea2 : 0xf2942e);
    const assembly=group(root,top ? 'A · 顶视' : 'B · 侧视');
    const body=group(assembly,top ? 'A · Camera' : 'B · Camera');
    body.position.copy(vec(config.position));
    const aim=new T.Matrix4().lookAt(body.position,target,top ? V(0,0,-1) : Y);
    body.quaternion.setFromRotationMatrix(aim);
    const lensZ=machineCamera(body,m,tint,!top);
    batch(body);
    const support=group(assembly,top ? 'A · Cantilever' : 'B · Pedestal');
    if(top) cantilever(support,m,body,options.benchY ?? .94,options.rearZ ?? -.46);
    else pedestal(support,m,body,options.floorY ?? 0);
    batch(support);

    // Render from just in front of the outermost optical surface.
    const position=body.localToWorld(V(0,0,lensZ));
    const camera=new T.PerspectiveCamera(config.fov,config.aspect,.017,35);
    camera.name=top ? 'Camera A' : 'Camera B';
    camera.position.copy(position);
    camera.quaternion.copy(body.quaternion);
    assembly.add(camera);
    const fov=fieldOfView(assembly,camera,position.distanceTo(target),config.fovColor ?? tint);
    return {group:assembly,body,support,position,target,camera,fov};
  };
  const overhead=setup('overhead'),side=setup('side');
  function setFov(on){
    overhead.fov.visible=on===true || on==='overhead';
    side.fov.visible=on===true || on==='side';
  }
  setFov(options.showFov ?? false);
  return {group:root,overhead,side,setFov};
}

