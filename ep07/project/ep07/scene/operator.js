import * as T from 'three';
import {headPositions,headQuads} from './head-data.js';
import {gloveMesh} from './gloves.js';
import {tailor,twill,cutJacket} from './tailor.js';

// Original EP04 dimensions, in metres. The table ends at z=.85. The operator
// faces -Z. The probe's local Y runs from its mouth to the top of the grip.
// No clock, cached poses, random numbers or interpolation from a previous
// frame: seeking or rendering a partial sequence always gives the same pose.
export const OPERATOR = {
  stanceZ: 1.098, stanceWidth: .305, hipY: .969, stride: .85,
  shoulderY: .495, shoulders: .395, upperArm: .318, forearm: .268,
  thigh: .438, shin: .425, gripY: .251, palmOffset: [.045, -.004, .061],
  jacket: 0x39454f, yoke: 0x15283f, trousers: 0x293138, seam: 0x4a6475,
  glove: 0xc5cacf, palm: 0x606570, reflective: 0x97a5af,
};

const V=(...xyz)=>new T.Vector3(...xyz), UP=V(0,1,0);
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
function ease(a,b,v){const k=clamp((v-a)/(b-a));return k*k*(3-2*k)}
function group(g,name,...p){
  const o=new T.Group();o.name=name;g.add(o);
  if(p.length)o.position.set(...p);
  return o;
}
function mesh(g,geometry,m,p=[0,0,0]){
  const o=new T.Mesh(geometry,m);
  o.position.set(...p);o.castShadow=o.receiveShadow=true;
  g.add(o);return o;
}
function oval(g,m,x,y,z,rx,ry,rz){
  const o=mesh(g,new T.SphereGeometry(1,22,14),m,[x,y,z]);
  o.scale.set(rx,ry,rz);return o;
}
function block(g,m,x,y,z,a,b,c){
  return mesh(g,new T.BoxGeometry(a,b,c),m,[x,y,z]);
}
function cord(g,m,r,points,closed=false){
  const curve=new T.CatmullRomCurve3(points.map(p=>V(...p)),closed);
  return mesh(g,new T.TubeGeometry(curve,Math.max(12,points.length*3),r,8,closed),m);
}

// Tailored cross-sections: [height, half width, half depth, x, z].
// Modulate cloth around each section instead of stacking spheres at joints.
function loft(g,m,rows,fold=0,n=26){
  const p=[],ix=[],uv=[];
  for(let j=0;j<rows.length;j++){
    const [y,rx,rz,x=0,z=0]=rows[j];
    for(let i=0;i<n;i++){
      const a=i*Math.PI*2/n;
      const f=fold*(.016*Math.sin(5*a+2*y)+.011*Math.sin(9*a-4*y)
        +.019*Math.sin(4*a+y*22)+.014*Math.sin(3*a-y*28));
      p.push(x+rx*Math.cos(a)*(1+f),y,z+rz*Math.sin(a)*(1+f));
      uv.push(i/n,y);
      const b=j*n+i,c=j*n+(i+1)%n;
      if(j)ix.push(b-n,b,c,c,c-n,b-n);
    }
  }
  for(let i=1,k=(rows.length-1)*n;i<n-1;i++)ix.push(0,i,i+1,k,k+i+1,k+i);
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(p,3));
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  geo.setIndex(ix);geo.computeVertexNormals();
  return mesh(g,geo,m);
}

// Bake decorations into rigid local pieces. Only the true joints are animated.
function bake(g){
  const bins=new Map();
  g.updateWorldMatrix(true,true);
  const inv=g.matrixWorld.clone().invert();
  g.traverse(o=>{
    if(!o.isMesh)return;
    const a=o.geometry;
    a.applyMatrix4(new T.Matrix4().multiplyMatrices(inv,o.matrixWorld));
    const b=bins.get(o.material)||{position:[],normal:[],uv:[],index:[]};
    const n=b.position.length/3;
    for(const k of ['position','normal','uv']) b[k].push(...a.getAttribute(k).array);
    for(const i of a.index.array)b.index.push(n+i);
    bins.set(o.material,b);a.dispose();
  });
  g.clear();
  for(const [m,b] of bins){
    const geo=new T.BufferGeometry();
    for(const k of ['position','normal','uv'])geo.setAttribute(k,new T.Float32BufferAttribute(b[k],k==='uv'?2:3));
    geo.setIndex(b.index);mesh(g,geo,m);
  }
  return g;
}

function materials(c){
  const mat=(color,r=.84,metalness=0)=>new T.MeshStandardMaterial({color,roughness:r,metalness});
  // Subtle deterministic plain-weave roughness, fully local.
  const data=new Uint8Array(64*64*4);
  for(let i=0;i<4096;i++){
    let v=213+((i+(i>>6))%2)*19+(i*23%18);
    data.set([v,v,v,255],i*4);
  }
  const weave=new T.DataTexture(data,64,64,T.RGBAFormat);
  weave.wrapS=weave.wrapT=T.RepeatWrapping; weave.repeat.set(6,6);
  weave.generateMipmaps=true;weave.minFilter=T.LinearMipmapLinearFilter;weave.needsUpdate=true;
  function cloth(col){
    const m=mat(col,.92);
    m.roughnessMap=weave;m.bumpMap=weave;m.bumpScale=.0018;
    return m;
  }
  const textile=cloth(0xffffff);
  textile.vertexColors=true;
  return {textile,canvas:twill(),navy:cloth(c.jacket),deep:cloth(c.yoke),pants:cloth(c.trousers),
    seam:cloth(c.seam), tape:mat(c.reflective,.49,.15), glove:cloth(c.glove),
    rubber:mat(c.palm), sole:mat(0x171d25,.79),leather:mat(0x2b3036,.62),
    steel:mat(0x8f969c,.42,.65),
    mask:cloth(0xabb8bf), glass:mat(0x233640,.24,.33), stitch:mat(0x778895)};
}

function jacket(g,m,c){
  cutJacket(g,c,m.canvas);
}

// hm08 supplies one continuous head and upper neck. All values in the
// cap, mask and wraparound safety-glass patterns below are metres.
function makeHead(g,m,torso) {
  function unpack(s){
    const bytes=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
    const data=new DataView(bytes.buffer);
    return Array.from({length:bytes.length/2},(_,i)=>data.getInt16(2*i,true));
  }
  const skull=new T.BufferGeometry(),ix=[],faces=unpack(headQuads);
  const points=unpack(headPositions).map(x=>x*1e-5);
  const uv=[],colors=[],neck=[];
  const skin=new T.Color(0xa9745b),hair=new T.Color(0x241f1c),tone=new T.Color();
  const open=new Map();
  for(let i=0;i<faces.length;i+=4){
    const [a,b,c,d]=faces.slice(i,i+4);
    ix.push(a,b,c,c,d,a);
    // Only the original neck edge has no adjacent quad.
    for(const [l,r] of [[a,b],[b,c],[c,d],[d,a]]){
      if(!open.delete(r*65536+l))open.set(l*65536+r,[l,r]);
    }
  }
  for(let i=0;i<points.length;i+=3){
    const x=points[i],y=points[i+1],z=points[i+2];
    // Short tapered hair follows the actual cranium and disappears
    // *inside* the fitted cap. Leave the ear rim exposed.
    const temple=ease(.046,.012,z),ear=ease(.068,.078,Math.abs(x));
    const line=.046-.052*ease(-.052,-.022,z)+.023*ease(-.008,.006,z)
      -.079*ease(.024,.076,z);
    const cover=ease(line-.024,line+.027,y)*(1-ear*temple*ease(.018,.009,y));
    const volume=1+.033*cover-.048*ease(.012,.029,y);
    points[i]=x*volume-Math.sign(x)*.003*ear;
    points[i+2]=z*volume;
    // Keep jaw and ear rigid. Blend below the mastoid, behind the jaw.
    const t=ease(-.041,-.104,y)*ease(-.029,.004,z);
    tone.copy(skin).lerp(hair,cover).multiplyScalar(1-.22*t);
    colors.push(tone.r,tone.g,tone.b);
    uv.push(x*5,y*5);
    if(t>0)neck.push({i:i/3,w:t,rest:V(points[i],y,points[i+2]),
      collar:V(1.08*x,.582+1.12*(y+.108),1.04*(z-.032))});
  }
  // Extend the same unbroken 46-vertex neckline into the jacket, rather
  // than stretching the underside of the jaw to meet a separate cylinder.
  const end=new Map();
  for(const [a] of open.values()){
    const x=points[3*a],y=points[3*a+1],z=points[3*a+2];
    const angle=Math.atan2(z-.032,x);
    const i=points.length/3;
    end.set(a,i);points.push(x,y,z);uv.push(x*5,y*5);
    colors.push(skin.r*.6,skin.g*.6,skin.b*.6);
    neck.push({i,w:1,rest:V(x,y,z),collar:V(.065*Math.cos(angle),.523,.065*Math.sin(angle))});
  }
  for(const [a,b] of open.values())ix.push(b,a,end.get(a),end.get(a),end.get(b),b);
  const pos=new T.Float32BufferAttribute(points,3).setUsage(T.DynamicDrawUsage);
  skull.setAttribute('position',pos);
  skull.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  skull.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  skull.setIndex(ix);
  // Rigid PPE moves with the skull. Each continuous fabric or lens panel
  // runs left to right, with its upper edge at v=0.
  function panel(material,rows,sample){
    const n=44,xyz=[],tex=[],index=[];
    for(let j=0;j<=rows;j++)for(let k=0;k<=n;k++){
      const u=k/n,v=j/rows;
      xyz.push(...sample(2*u-1,v));tex.push(u,v);
      const a=j*(n+1)+k;
      if(j&&k)index.push(a-n-2,a-n-1,a,a,a-1,a-n-2);
    }
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
    geo.setAttribute('uv',new T.Float32BufferAttribute(tex,2));
    geo.setIndex(index);geo.computeVertexNormals();
    material.side=T.DoubleSide;
    mesh(g,geo,material);
  }
  const span=(fn,count=16)=>Array.from({length:count+1},(_,i)=>fn(2*i/count-1));
  // Fitted non-rigid mask: nose bridge and chin cup, tapering back to
  // the cheeks. The two edges and the ear loops share their anchors.
  const mask=[
    // front y,z; side y,z; half width
    [-.006,-.103,-.018,-.042,.0685],
    [-.016,-.111,-.025,-.041,.069],
    [-.029,-.117,-.032,-.040,.068],
    [-.043,-.118,-.040,-.039,.066],
    [-.060,-.116,-.050,-.038,.063],
    [-.077,-.111,-.059,-.037,.060],
    [-.091,-.104,-.065,-.036,.056],
    [-.102,-.093,-.070,-.036,.0535],
    [-.105,-.074,-.075,-.036,.0505],
    [-.101,-.049,-.078,-.035,.0475],
  ];
  function maskPoint(u,i){
    const [y,z,ty,tz,w]=mask[i];
    const a=1.31*u,k=(1-Math.cos(a))/(1-Math.cos(1.31));
    return [w*Math.sin(a)/Math.sin(1.31),y+k*(ty-y),z+k*(tz-z)-.0015*(1-Math.abs(u))**6];
  }
  panel(m.mask,mask.length-1,(u,v)=>maskPoint(u,Math.round(v*(mask.length-1))));
  cord(g,m.mask,.00125,span(u=>maskPoint(u,0)));
  for(const s of [-1,1])cord(g,m.mask,.0013,mask.map((_,i)=>maskPoint(s,i)));
  cord(g,m.mask,.0012,span(u=>maskPoint(u,mask.length-1)));
  // Low-profile curved shield, with clearance for the mask bridge.
  function shield(u,v){
    const a=1.28*u,k=(1-Math.cos(a))/(1-Math.cos(1.28));
    const saddle=.022*ease(.28,.06,Math.abs(u));
    const up=.020-.009*k,bottom=-.017+.009*k+saddle+.008*ease(.75,1,Math.abs(u));
    return [.078*Math.sin(a)/Math.sin(1.28),up+v*(bottom-up),
      -.103+.070*k-.0025*Math.sin(v*Math.PI)];
  }
  panel(m.glass,6,shield);
  cord(g,m.sole,.0028,span(u=>shield(u,0)));
  for(const s of [-1,1]){
    cord(g,m.sole,.0026,[shield(s,0),[s*.079,.011,-.013],[s*.080,.012,.004],
      [s*.079,.010,.019],[s*.078,.001,.028]]);
    cord(g,m.mask,.00135,[maskPoint(s,0),[s*.074,-.006,-.012],[s*.078,.007,.005],
      [s*.078,.006,.023],[s*.075,-.007,.032],[s*.071,-.027,.029],
      [s*.073,-.037,.010],[s*.067,-.049,-.007],[s*.062,-.057,-.024],maskPoint(s,6)]);
  }
  // A fitted crown and curved visor, kept clear of the temple arms.
  loft(g,m.deep,[[.025,.082,.103,0,.004],[.029,.084,.105,0,.004],[.042,.084,.105,0,.004],
    [.063,.080,.100,0,.004],[.082,.073,.091,0,.004],[.100,.060,.076,0,.004],
    [.114,.043,.054,0,.004],[.120,.028,.035,0,.004],[.124,.004,.006,0,.004]],.07,48);
  const cap=m.deep.clone();
  function visor(u,v){
    const c=Math.sqrt(1-.84*u*u);
    return [u*(.078-.010*v),.038-.012*u*u-.013*v*v,.004-c*(.102+.055*v)];
  }
  panel(cap,8,visor);
  cord(g,cap,.0017,span(u=>visor(u,1)));
  for(const s of [-1,1])cord(g,cap,.0015,[0,.25,.5,.75,1].map(v=>visor(s,v)));
  oval(g,m.deep,0,.124,.004,.007,.003,.007);
  for(let i=0;i<6;i++){
    const a=Math.PI*i/3;
    cord(g,cap,.00085,[[.084,.105,.030],[.084,.105,.042],[.08,.100,.063],
      [.073,.091,.082],[.060,.076,.100],[.043,.054,.114],[.028,.035,.120],[.006,.008,.124]]
      .map(([x,z,y])=>[x*Math.cos(a),y,z*Math.sin(a)+.004]));
  }
  bake(g);
  // Keep the skin as one mesh outside the rigid accessory batch.
  const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.88});
  const face=mesh(g,skull,mat);face.name='头部与颈部 · hm08';
  const inv=new T.Quaternion(),turn=new T.Quaternion(),shift=V(),p=V();
  return function fitNeck(){
    inv.copy(g.quaternion).invert();
    turn.multiplyQuaternions(inv,torso.quaternion);
    shift.subVectors(torso.position,g.position).applyQuaternion(inv);
    for(const {i,w,rest,collar} of neck){
      p.copy(collar).applyQuaternion(turn).add(shift).lerp(rest,1-w);
      pos.setXYZ(i,p.x,p.y,p.z);
    }
    pos.needsUpdate=true;
    skull.computeVertexNormals();skull.computeBoundingSphere();
  };
}

function shoe(g,m){
  // Toe points towards -Z. Sole height is exactly zero in a planted frame.
  loft(g,m.sole,[[0,.059,.134,0,-.055],[.011,.061,.143,0,-.056],
    [.028,.06,.142,0,-.056],[.034,.058,.137,0,-.054]]);
  loft(g,m.leather,[[.032,.058,.138,0,-.055],[.061,.058,.133,0,-.055],
    [.078,.056,.118,0,-.044],[.089,.057,.092,0,-.02],[.119,.054,.07],
    [.139,.052,.062],[.145,.053,.062]]);
  oval(g,m.sole,0,.052,-.14,.052,.027,.058);
  for(let i=0;i<4;i++){
    const z=-.093+i*.013,y=.086+i*.009;
    cord(g,m.sole,.003,[[-.028,y-.007,z+.005],[0,y,z],[.028,y-.007,z+.005]]);
  }
  bake(g);
}

function alignSegment(mesh,a,b,rest){
  const y=b.clone().sub(a),length=y.length();y.normalize();
  const ref=Math.abs(y.x)>.97 ? V(0,0,1) : V(1,0,0);
  const z=ref.clone().cross(y).normalize(),x=y.clone().cross(z);
  mesh.position.copy(a);
  mesh.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z));
  mesh.scale.y=length/rest;
}

// Exact two-bone solve in the bend plane indicated by the pole vector.
// A target outside the profile's normal reach stays attached, with a
// diagnostic rather than silently allowing the hand to drift off the tool.
function bend(rig,origin,end,pole){
  const axis=end.clone().sub(origin),d=axis.length();axis.normalize();
  const a=rig.L1,b=rig.L2;
  const path=clamp(d,Math.abs(a-b)+.0001,a+b-.0001);
  const u=(a*a+path*path-b*b)/(2*path);
  const v=Math.sqrt(Math.max(0,a*a-u*u));
  const normal=pole.clone().projectOnPlane(axis).normalize();
  const joint=origin.clone().addScaledVector(axis,u).addScaledVector(normal,v);
  rig.joint.copy(joint); rig.reach=d; rig.shoulder.copy(origin);rig.hand.copy(end);
  alignSegment(rig.upper,origin,joint,a);alignSegment(rig.fore,joint,end,b);
  rig.skin();
}

export function createOperator(scene,settings={}){
  const c={...OPERATOR,...settings},m=materials(c);
  const worker=group(scene,'EP04 · 操作员');
  const hips=group(worker,'腰胯');
  loft(hips,m.pants,[[-.164,.073,.078,0,.010],[-.145,.12,.102,0,.012],[-.122,.152,.117,0,.015],
    [-.085,.172,.134,0,.013],[-.052,.174,.135,0,.010],[.004,.17,.128],[.03,.16,.116]],.58);
  bake(hips);
  const torso=group(worker,'工装 · 上身');jacket(torso,m,c);
  const head=group(worker,'头颈与防护');const fitNeck=makeHead(head,m,torso);
  function limb(s,arm){
    const root=group(worker,(s>0?'右':'左')+(arm?'臂':'腿'));
    const upper=group(root,arm?'上臂':'大腿'),fore=group(root,arm?'小臂':'小腿');
    const glove=group(root,arm?'防护手套':'工作靴');
    const L1=arm?c.upperArm:c.thigh, L2=arm?c.forearm:c.shin;
    if(arm){
      mesh(glove,gloveMesh(s>0,c),m.textile);
    }else{
      shoe(glove,m);
    }
    const rig={upper,fore,glove,L1,L2,sgn:s,hand:V(),shoulder:V(),joint:V()};
    tailor(root,rig,arm,c,m.canvas);return rig;
  }
  const armR=limb(1,true),armL=limb(-1,true),legs=[limb(-1,false),limb(1,false)];
  // Local contact patch supplements the large directional shadow map at
  // sole scale. It stays on the floor and fades as the foot leaves it.
  const shade=new Uint8Array(64*128*4);
  for(let y=0;y<128;y++)for(let x=0;x<64;x++){
    const r=Math.hypot((x-31.5)/31.5,(y-63.5)/63.5);
    shade.set([255,255,255,Math.round(255*ease(1,.33,r))],4*(y*64+x));
  }
  const contactMap=new T.DataTexture(shade,64,128,T.RGBAFormat);
  contactMap.magFilter=T.LinearFilter;contactMap.needsUpdate=true;
  for(const leg of legs){
    const mat=new T.MeshBasicMaterial({color:0x020306,map:contactMap,depthWrite:false,
      transparent:true,opacity:.76});
    leg.contact=new T.Mesh(new T.PlaneGeometry(.215,.406),mat);
    leg.contact.name='Sole contact';leg.contact.rotation.order='YXZ';
    leg.contact.rotation.x=-Math.PI/2;worker.add(leg.contact);
  }
  function pose(st,t=0){
    const p=st.pos,theta=st.theta;
    // Side steps are phase-locked to horizontal travel. Each foot briefly
    // plants while the other moves; entering and leaving each target is deterministic.
    const travel=p.x/c.stride;
    const phase=travel-Math.floor(travel);
    const backRow=ease(.57,.25,p.z);
    const work=ease(.72,.54,p.z);
    const lean=.176+.11*work+.257*backRow;
    const x=p.x-.192,z=c.stanceZ-.025*work;
    const move=Math.sin(phase*Math.PI)**2;
    const y=c.hipY-.048*move-.015*backRow;
    worker.position.set(x,0,z);
    hips.position.set(0,y,0);
    torso.position.copy(hips.position);
    torso.rotation.set(-lean,.055+.07*backRow,.018+.01*Math.sin(t*.69),'YXZ');
    const offset=(a,b,d)=>V(a,b,d).applyQuaternion(torso.quaternion).add(hips.position);
    const local=p.clone().sub(worker.position);
    const rot=new T.Quaternion().setFromAxisAngle(V(1,0,0),theta);
    const grip=local.clone().add(V(0,c.gripY,0).applyQuaternion(rot));

    // Let the eyes take the last part of the downward gaze. Keep the jaw
    // forward of the collar as the shoulders lean into a far-row press.
    head.position.copy(offset(0,.686,-.042));
    const target=grip.clone().sub(head.position);
    const pitch=clamp(Math.atan2(-target.y,Math.hypot(target.x,target.z))*.41,.29,.435);
    head.rotation.set(-pitch,-clamp(Math.atan2(target.x,-target.z)*.50,-.345,.345),.008,'YXZ');
    fitNeck();

    // Set the grasp from the actual tool transform, never from a proxy.
    armR.glove.position.copy(grip);armR.glove.quaternion.copy(rot);
    const wrist=grip.clone().add(V(...c.palmOffset).applyQuaternion(rot));
    bend(armR,offset(c.shoulders/2,c.shoulderY,0),wrist,V(.55,-.68,.62));
    // Supporting hand on the front lip, clear of the four corner clamps.
    armL.glove.position.set(-.178,.8725+.05*move,.827-z+.045*move);
    armL.glove.rotation.y=.095;
    bend(armL,offset(-c.shoulders/2,c.shoulderY,0),V(-.178,.902+.05*move,.864-z+.045*move),V(-.45,-.4,.63));

    for(const leg of legs){
      const s=leg.sgn;
      const step=s>0?ease(.0,.816,phase):ease(.184,1,phase);
      const lift=.045*Math.sin(Math.PI*step);
      const foot=leg.glove;
      foot.position.set(s*c.stanceWidth/2+(step-phase)*c.stride,lift,c.stanceZ-z-s*.016);
      foot.rotation.y=-s*.078;
      leg.contact.position.set(foot.position.x+s*.004,.005,foot.position.z-.056);
      leg.contact.rotation.y=foot.rotation.y;
      leg.contact.material.opacity=.88*ease(.043,0,lift);
      const hip=V(s*.088,y-.018,.018);
      const ankle=foot.position.clone().add(V(0,.107,0));
      bend(leg,hip,ankle,V(s*(.55+move*.56),0,-1));
    }
    return worker;
  }
  worker.userData.pose=pose;
  return {worker,torso,head,armR,armL,legs,hips,pose};
}
