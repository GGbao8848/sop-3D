import * as T from 'three';
import {headPositions,headQuads} from './head-data.js';
import {gloveMesh} from './gloves.js';
import {tailor} from './tailor.js';

// Original EP04 dimensions, in metres. The table ends at z=.85. The operator
// faces -Z. The probe's local Y runs from its mouth to the top of the grip.
// No clock, cached poses, random numbers or interpolation from a previous
// frame: seeking or rendering a partial sequence always gives the same pose.
export const OPERATOR = {
  stanceZ: 1.098, stanceWidth: .305, hipY: .969, stride: .85,
  shoulderY: .495, shoulders: .395, upperArm: .318, forearm: .268,
  thigh: .438, shin: .425, gripY: .251, palmOffset: [.045, -.004, .061],
  jacket: 0x284764, yoke: 0x15283f, trousers: 0x20344a, seam: 0x4a6475,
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
  return {textile,navy:cloth(c.jacket),deep:cloth(c.yoke),pants:cloth(c.trousers),
    seam:cloth(c.seam), tape:mat(c.reflective,.49,.15), glove:cloth(c.glove),
    rubber:mat(c.palm), sole:mat(0x171d25,.79),leather:mat(0x2b3036,.62),
    steel:mat(0x8f969c,.42,.65),skin:mat(0xaf7251),hair:mat(0x221e1b),
    mask:cloth(0xabb8bf), glass:mat(0x233640,.24,.33), stitch:mat(0x778895)};
}

function jacket(g,m){
  loft(g,m.navy,[
    [-.012,.162,.126],[.009,.179,.133],[.048,.181,.137],[.072,.188,.142],
    [.086,.179,.126],[.106,.186,.137],[.122,.178,.129],[.167,.172,.124],
    [.202,.177,.126],[.229,.174,.126],[.286,.186,.135,0,-.008],
    [.356,.194,.139,0,-.012],[.423,.208,.135,0,-.01],[.468,.219,.123],
    [.494,.212,.109],[.515,.175,.096],[.538,.106,.077],[.551,.071,.065]
  ],.83,36);
  loft(g,m.deep,[[.427,.212,.138,0,-.010],[.473,.222,.128],[.496,.218,.116],
    [.52,.178,.103],[.543,.110,.081],[.554,.068,.064]],.42);
  loft(g,m.deep,[[.516,.102,.094],[.55,.089,.081],[.576,.085,.079],[.585,.086,.08],[.588,.083,.077]],.25);
  loft(g,m.tape,[[.42,.214,.142,0,-.01],[.428,.214,.14,0,-.01]],.30);
  loft(g,m.deep,[[-.009,.169,.13],[.013,.181,.137],[.031,.183,.14]],.36);
  loft(g,m.seam,[[.03,.182,.14],[.033,.182,.14]],.36);
  cord(g,m.deep,.006,[[0,.018,-.14],[.003,.078,-.141],[.003,.173,-.126],
    [-.003,.291,-.148],[-.001,.428,-.155],[0,.519,-.096],[0,.55,-.084]]);
  block(g,m.steel,0,.461,-.14,.009,.023,.006);
  for(const s of [-1,1]){
    // Sewn front pockets and sloping rear shoulder seams.
    const pocket=group(g,'Pocket',s*.098,.355,-.133);
    pocket.rotation.y=-s*.36;
    block(pocket,m.navy,0,0,0,.105,.097,.011);
    block(pocket,m.deep,0,.04,-.006,.109,.026,.012);
    block(pocket,m.stitch,0,.029,-.012,.106,.0018,.002);
    oval(pocket,m.steel,0,.037,-.013,.004,.004,.002);
    cord(g,m.seam,.0018,[[s*.078,.542,.058],[s*.129,.51,.09],[s*.165,.465,.091],[s*.183,.427,.072]]);
    cord(g,m.deep,.0025,[[s*.16,.061,.078],[s*.145,.21,.08],[s*.162,.33,.071],[s*.172,.413,.07]]);
  }
  loft(g,m.skin,[[.524,.061,.059],[.568,.060,.057],[.594,.055,.055],[.617,.052,.049,0,-.004],[.639,.047,.040,0,-.010]]);
  bake(g);
}

function makeHead(g,m) {
  // The only external geometry is the CC0 hm08 head; the cap, hair,
  // wraparound safety glasses and folded dust mask are original PPE.
  function unpack(s){
    const bytes=Uint8Array.from(atob(s),c=>c.charCodeAt(0));
    const data=new DataView(bytes.buffer);
    return Array.from({length:bytes.length/2},(_,i)=>data.getInt16(2*i,true));
  }
  const skull=new T.BufferGeometry(),ix=[],faces=unpack(headQuads);
  const points=unpack(headPositions).map(x=>x*1e-5);
  const uv=[];
  for(let i=0;i<points.length;i+=3){
    // Pull only the neck opening into the collar, leaving chin and ears
    // intact as the operator pitches down and turns toward a stud.
    const u=ease(-.049,-.089,points[i+1])*ease(-.046,-.01,points[i+2]);
    points[i]*=1-.55*u;
    points[i+2]+=(.012-points[i+2])*.95*u;
    uv.push(points[i]*5,points[i+1]*5);
  }
  for(let i=0;i<faces.length;i+=4){
    const [a,b,c,d]=faces.slice(i,i+4);
    ix.push(a,b,c,c,d,a);
  }
  skull.setAttribute('position',new T.Float32BufferAttribute(points,3));
  skull.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  skull.setIndex(ix);skull.computeVertexNormals();mesh(g,skull,m.skin);
  // Taper the hairline into the neck and keep the ear helices exposed.
  loft(g,m.hair,[[-.062,.026,.017,0,.056],[-.051,.048,.025,0,.056],
    [-.036,.061,.035,0,.053],[-.024,.067,.043,0,.051],
    [-.004,.070,.058,0,.044],[.024,.077,.071,0,.034],
    [.049,.076,.083,0,.017],[.085,.065,.070,0,.014]],.3,38);
  for(const s of [-1,1]){
    oval(g,m.hair,s*.071,.011,-.011,.006,.026,.012);
    oval(g,m.glass,s*.037,.002,-.085,.041,.023,.013).rotation.y=-s*.37;
    cord(g,m.sole,.0038,[[s*.008,.022,-.103],[s*.046,.024,-.097],[s*.076,.016,-.060],
      [s*.081,.011,.002],[s*.076,.008,.026],[s*.073,-.003,.029]]);
    cord(g,m.mask,.00175,[[s*.057,-.023,-.068],[s*.076,-.012,-.04],[s*.081,-.001,-.013],[s*.077,.007,.018],
      [s*.084,-.022,.026],[s*.071,-.037,.018],[s*.060,-.069,-.044]]);
  }
  oval(g,m.sole,0,.006,-.102,.011,.006,.006);
  loft(g,m.mask,[[-.106,.025,.025,0,-.058],[-.097,.038,.034,0,-.065],
    [-.086,.050,.044,0,-.063],[-.067,.060,.046,0,-.07],
    [-.055,.063,.045,0,-.074],[-.039,.064,.042,0,-.078],
    [-.025,.062,.04,0,-.078],[-.014,.043,.03,0,-.087],[-.005,.012,.012,0,-.103]],.09,40);
  for(const y of [-.073,-.052,-.032])cord(g,m.glove,.0012,[[-.056,y+.004,-.087],
    [-.033,y,-.11],[0,y-.003,-.12],[.033,y,-.11],[.056,y+.004,-.087]]);
  loft(g,m.deep,[[.026,.085,.109,0,.004],[.031,.087,.110,0,.004],[.044,.088,.109,0,.004],
    [.068,.084,.105,0,.004],[.085,.079,.096,0,.004],[.102,.066,.081,0,.004],
    [.115,.050,.061,0,.004],[.122,.033,.039,0,.004],[.126,.004,.008,0,.004]],.11,48);
  const brim=oval(g,m.deep,0,.029,-.097,.082,.0055,.068);
  brim.rotation.x=-.135;
  loft(g,m.seam,[[.03,.087,.110,0,.004],[.032,.0875,.111,0,.004]]);
  oval(g,m.deep,0,.126,0,.008,.004,.009);
  for(let i=0;i<6;i++){
    const a=Math.PI*i/3;
    cord(g,m.seam,.00085,[[.088,.11,.033],[.085,.106,.069],[.078,.096,.086],
      [.066,.082,.102],[.05,.061,.115],[.03,.036,.124],[.008,.009,.126]]
      .map(([x,z,y])=>[x*Math.cos(a),y,z*Math.sin(a)+.004]));
    oval(g,m.seam,.081*Math.cos(a+.47),.076,.102*Math.sin(a+.47)+.004,.0025,.0025,.0025);
  }
  // Rear adjustment strap.
  cord(g,m.deep,.0057,[[-.032,.034,.106],[0,.034,.113],[.033,.034,.106]]);
  block(g,m.leather,.014,.034,.113,.017,.011,.003);
  bake(g);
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
  loft(hips,m.sole,[[-.027,.175,.139,0,.008],[.002,.177,.138,0,.006]]);
  block(hips,m.leather,0,-.01,-.136,.063,.033,.007);
  for(const s of [-1,1]){
    block(hips,m.pants,s*.104,-.015,.115,.014,.052,.016);
    block(hips,m.pants,s*.08,-.073,.119,.075,.046,.007).rotation.y=s*.4;
  }
  bake(hips);
  const torso=group(worker,'工装 · 上身');jacket(torso,m);
  const head=group(worker,'头颈与防护');makeHead(head,m);
  function limb(s,arm){
    const root=group(worker,(s>0?'右':'左')+(arm?'臂':'腿'));
    const upper=group(root,arm?'上臂':'大腿'),fore=group(root,arm?'小臂':'小腿');
    const glove=group(root,arm?'防护手套':'工作靴');
    const L1=arm?c.upperArm:c.thigh, L2=arm?c.forearm:c.shin;
    if(arm){
      mesh(glove,gloveMesh(s>0,c),m.textile);
    }else{
      block(upper,m.deep,s*.086,.187,.005,.014,.142,.125);
      block(upper,m.seam,s*.094,.133,.005,.012,.024,.13);
      for(const z of [-.04,.047])oval(upper,m.steel,s*.099,.133,z,.0017,.0035,.0035);
      bake(upper);shoe(glove,m);
    }
    const rig={upper,fore,glove,L1,L2,sgn:s,hand:V(),shoulder:V(),joint:V()};
    tailor(root,rig,arm,c,m.textile);return rig;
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

    // Direct attention to the held probe, even between points.
    head.position.copy(offset(0,.667,-.026));
    const target=grip.clone().sub(head.position);
    const pitch=clamp(Math.atan2(-target.y,Math.hypot(target.x,target.z))*.70,.27,.73);
    head.rotation.set(-pitch,-clamp(Math.atan2(target.x,-target.z)*.67,-.48,.48),.016,'YXZ');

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
