import * as T from 'three';

// Original EP04 dimensions, in metres. The table ends at z=.85. The operator
// faces -Z. The probe's local Y runs from its mouth to the top of the grip.
// No clock, cached poses, random numbers or interpolation from a previous
// frame: seeking or rendering a partial sequence always gives the same pose.
export const OPERATOR = {
  stanceZ: 1.098, stanceWidth: .305, hipY: .969, stride: .85,
  shoulderY: .495, shoulders: .395, upperArm: .318, forearm: .268,
  thigh: .438, shin: .425, gripY: .251, palmOffset: [.045, -.004, .061],
  jacket: 0x294367, yoke: 0x1c2f51, trousers: 0x1f304b, seam: 0x405879,
  glove: 0xc5cacf, palm: 0x525d6b, reflective: 0x97a5af,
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
  function cloth(col){const m=mat(col,.94);m.roughnessMap=weave;return m}
  return {navy:cloth(c.jacket),deep:cloth(c.yoke),pants:cloth(c.trousers),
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
  loft(g,m.deep,[[.516,.102,.094],[.55,.088,.080],[.578,.080,.071]],.25);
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
  loft(g,m.skin,[[.524,.061,.059],[.569,.059,.056],[.637,.057,.056,0,-.012]]);
  bake(g);
}

function makeHead(g,m){
  // Jaw, temples, ears and skull under a six-panel navy shop cap.
  loft(g,m.skin,[[-.098,.032,.035,0,-.039],[-.091,.049,.056,0,-.029],
    [-.067,.064,.069,0,-.020],[-.031,.078,.086,0,-.009],
    [.003,.081,.096],[.036,.079,.096],[.069,.073,.082],
    [.094,.054,.064],[.109,.018,.03]],0,36);
  loft(g,m.hair,[[-.052,.043,.039,0,.048],[-.03,.072,.052,0,.042],
    [.004,.083,.064,0,.038],[.046,.082,.080,0,.018],[.080,.068,.08]]);
  for(const s of [-1,1]){
    oval(g,m.skin,s*.081,-.016,-.003,.012,.026,.016);
    oval(g,m.hair,s*.080,.008,-.025,.005,.022,.008);
    oval(g,m.glass,s*.037,.002,-.089,.046,.026,.016).rotation.y=-s*.32;
    cord(g,m.sole,.0038,[[s*.008,.024,-.109],[s*.050,.026,-.102],[s*.080,.017,-.062],
      [s*.086,.011,.002],[s*.081,-.002,.016]]);
    cord(g,m.mask,.002,[[s*.066,-.016,-.062],[s*.083,-.001,-.011],[s*.085,.001,.012],
      [s*.087,-.026,.014],[s*.069,-.063,-.047]]);
  }
  oval(g,m.sole,0,.006,-.105,.012,.007,.006);
  // Dust mask: profile over the nose, two pleats and edge stitching.
  loft(g,m.mask,[[-.102,.031,.032,0,-.051],[-.09,.05,.044,0,-.063],
    [-.058,.071,.044,0,-.073],[-.034,.072,.04,0,-.079],
    [-.016,.068,.036,0,-.078],[-.007,.021,.019,0,-.095]]);
  for(const y of [-.069,-.04])cord(g,m.glove,.0016,[[-.065,y+.004,-.085],[-.033,y,-.109],
    [0,y-.003,-.116],[.033,y,-.109],[.065,y+.004,-.085]]);
  loft(g,m.deep,[[.029,.088,.108],[.036,.091,.109],[.073,.087,.101],[.099,.072,.082],
    [.113,.045,.055],[.118,.009,.012]],.13,36);
  const brim=oval(g,m.deep,0,.029,-.106,.083,.0058,.061);
  brim.rotation.x=-.135;
  loft(g,m.seam,[[.031,.09,.109],[.034,.091,.11]]);
  oval(g,m.deep,0,.118,0,.009,.004,.01);
  for(const a of [0,1.05,2.09,3.14,4.19,5.24]){
    cord(g,m.seam,.001,[[.088,.109,.034],[.086,.102,.073],[.072,.082,.099],
      [.045,.055,.113],[.005,.01,.118]].map(([x,z,y])=>[x*Math.cos(a),y,z*Math.sin(a)]));
  }
  bake(g);
}

function sleeve(g,m,fore,length){
  // Local +Y from proximal joint to distal joint. Jacket folds gather at
  // the elbow and at the knitted cuff. Length is fixed by the two-bone rig.
  const p=(profile,mat=m.navy,fold=1)=>loft(g,mat,profile.map(([t,a,b])=>[t*length,a,b||a]),fold);
  if(!fore){
    p([[-.198,.014],[-.168,.039],[-.111,.062],[-.03,.079],[.07,.081],[.21,.079],
      [.28,.075],[.36,.071],[.49,.069],[.59,.071],[.70,.064],[.742,.067],[.79,.064],
      [.83,.069],[.89,.061],[.96,.062],[1,.055],[1.09,.046],[1.144,.025],[1.15,.012]]);
    p([[-.115,.064],[-.04,.081],[.032,.083],[.127,.083],[.198,.081]],m.deep,.62);
    p([[.27,.079],[.305,.078]],m.tape,.45);
    p([[.555,.074],[.57,.074]],m.seam,.68);
  }else{
    p([[-.118,.038],[-.066,.054],[.014,.061],[.12,.067],[.17,.063],[.22,.065],
      [.26,.061],[.35,.063],[.56,.055],[.67,.053],[.715,.048],[.76,.053],[.797,.048],
      [.832,.051],[.884,.047],[.90,.042]]);
    p([[.86,.047],[.897,.045],[.959,.039],[1.012,.0365]],m.deep,.4);
    p([[.87,.048],[.887,.048]],m.seam,.3);
    p([[.994,.037],[1.05,.035]],m.rubber,.2);
  }
  bake(g);
}

function holdingHand(g,m){
  // Anthropometric grip: four bent fingers on separate arcs around the
  // 36 mm handle. Keep the lower lip, side screen and LED clear on -X.
  oval(g,m.glove,.031,.0005,.018,.020,.036,.035).rotation.y=.28;
  oval(g,m.glove,.040,-.002,.044,.026,.033,.031).rotation.y=.28;
  oval(g,m.rubber,.045,-.004,.061,.029,.031,.025);
  for(let i=0;i<4;i++){
    const y=[.026,.0085,-.0085,-.024][i],r=[.0083,.0087,.0083,.0072][i];
    const end=[-3.55,-3.80,-3.64,-3.20][i],path=[];
    for(let j=0;j<=9;j++){
      const a=.32+(end-.32)*j/9, radius=.0187+r+(j<3?.009*(1-j/3):0);
      path.push([radius*Math.cos(a),y+(i-1.5)*.00095*Math.cos(a),radius*Math.sin(a)]);
    }
    cord(g,m.glove,r,path);
    cord(g,m.rubber,r+.00027,path.slice(6));
    oval(g,m.rubber,...path[9],r,r,r);
    // Fine knit ridges on the back of the glove.
    cord(g,m.mask,.0015,[[.048,y*.53,.034],[.049,y*.79,.014],[.043,y,-.002]]);
  }
  const thumb=[[.036,.006,.037],[.021,.011,.032],[.006,.016,.031],
    [-.013,.02,.03],[-.029,.022,.022],[-.036,.023,.010]];
  cord(g,m.glove,.011,thumb);oval(g,m.rubber,...thumb.at(-1),.010,.010,.011);
  bake(g);
  // Conform the lining to the solid grip. A small flare at the bottom
  // clears the shoulder of the display housing. The optic remains exposed.
  for(const o of g.children){
    const a=o.geometry.attributes.position;
    for(let i=0;i<a.count;i++){
      const x=a.getX(i),z=a.getZ(i),r=Math.hypot(x,z);
      const minR=.01872+.013*ease(-.028,-.033,a.getY(i));
      if(r<minR)a.setXYZ(i,x*minR/r,a.getY(i),z*minR/r);
    }
    o.geometry.computeVertexNormals();
  }
}

function bracingHand(g,m){
  oval(g,m.rubber,0,.009,.014,.036,.021,.048);
  oval(g,m.glove,0,.014,-.011,.045,.018,.044);
  for(let i=0;i<4;i++){
    const x=(i-1.5)*.0205, z=[-.091,-.108,-.113,-.102][i];
    const path=[[x,.017,-.026],[x,.015,-.053],[x*1.1,.007,z+.023],[x*1.18,.003,z]];
    cord(g,m.glove,.0093,path);oval(g,m.rubber,...path[3],.0095,.009,.011);
  }
  cord(g,m.glove,.0115,[[.019,.01,.006],[.042,.011,-.012],[.061,.007,-.044],[.071,.006,-.059]]);
  bake(g);
}

function leg(g,m,lower,s,length){
  const p=(rows,mat=m.pants)=>loft(g,mat,rows.map(([t,rx,rz])=>[t*length,rx,rz||rx]),.82);
  if(lower){
    p([[-.139,.031],[-.073,.063],[.01,.072],[.13,.074],[.26,.073],[.41,.066],
       [.62,.063],[.67,.065],[.72,.061],[.81,.068],[.84,.063],[.875,.065],[.93,.059],[.96,.058]]);
    p([[.86,.066],[.883,.067]],m.deep);
    p([[.89,.067],[.907,.066]],m.seam);
  }else{
    p([[-.13,.079],[-.06,.092,.113],[.17,.096,.114],[.28,.091,.108],
      [.54,.084,.095],[.69,.081],[.79,.075],[.825,.08],[.86,.073],[.94,.076],[1.05,.067],[1.13,.042]]);
    block(g,m.deep,s*.083,.187,.005,.018,.141,.125);
    block(g,m.seam,s*.092,.133,.005,.014,.024,.132);
    for(const z of [-.04,.047])oval(g,m.steel,s*.098,.133,z,.0017,.0035,.0035);
  }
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
}

export function createOperator(scene,settings={}){
  const c={...OPERATOR,...settings},m=materials(c);
  const worker=group(scene,'EP04 · 操作员');
  const hips=group(worker,'腰胯');
  loft(hips,m.pants,[[-.145,.136,.101,0,.009],[-.126,.156,.121,0,.01],
    [-.069,.174,.136,0,.014],[.007,.17,.128],[.03,.16,.116]],.58);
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
      sleeve(upper,m,false,L1);sleeve(fore,m,true,L2);
      if(s>0)holdingHand(glove,m);else bracingHand(glove,m);
    }else{
      leg(upper,m,false,s,L1);leg(fore,m,true,s,L2);shoe(glove,m);
    }
    return {upper,fore,glove,L1,L2,sgn:s,hand:V(),shoulder:V(),joint:V()};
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
