import * as T from 'three';

// The material is limited to the work suit. A roughly 14 cm repeat keeps
// the twill at fabric scale; mipmaps suppress crawl in the overhead shot.
export function twill(){
  const n=128,pixels=new Uint8Array(n*n*4);
  let state=4711;
  const rnd=()=>((state=Math.imul(state,1664525)+1013904223|0)>>>0)/4294967296;
  const warp=Array.from({length:n},()=>rnd()*8);
  const weft=Array.from({length:n},()=>rnd()*7);
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
    const strand=((y-x)&3)<2;
    const v=208+(strand?warp[x]+20:weft[y])+rnd()*18;
    pixels.set([v,v,v,255],4*(y*n+x));
  }
  const map=new T.DataTexture(pixels,n,n,T.RGBAFormat);
  map.wrapS=map.wrapT=T.RepeatWrapping;
  map.minFilter=T.LinearMipmapLinearFilter;map.magFilter=T.LinearFilter;
  map.generateMipmaps=true;map.needsUpdate=true;
  return new T.MeshStandardMaterial({map,bumpMap:map,bumpScale:.00065,
    metalness:0,roughness:.99,vertexColors:true});
}

const turn=Math.PI*2,gauss=t=>Math.exp(-t*t);
function ease(a,b,v){
  const t=Math.max(0,Math.min(1,(v-a)/(b-a)));
  return t*t*(3-2*t);
}

// Sample gently tapered widths and depths without sharp ridges.
function sample(rows,t){
  let i=1;
  while(i<rows.length-1&&rows[i][0]<t)i++;
  const a=rows[i-1],b=rows[i],l=rows[i-2]||a,r=rows[i+1]||b;
  const h=b[0]-a[0],u=(t-a[0])/h;
  const spline=(k)=>{
    const da=h*(b[k]-l[k])/(b[0]-l[0]),db=h*(r[k]-a[k])/(r[0]-a[0]);
    return a[k]+(b[k]-a[k])*u*u*(3-2*u)+u*(1-u)*((1-u)*da-u*db);
  };
  return [spline(1),spline(2)];
}

function garment(parent,name,material,xyz,uv,rgb,indices){
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  geo.setIndex(indices);geo.computeVertexNormals();
  const mesh=new T.Mesh(geo,material);
  mesh.name=name;mesh.castShadow=mesh.receiveShadow=true;
  parent.add(mesh);return mesh;
}

// Natural shoulder and a straight unbelted hem. The pocket, covered zipper
// and lap seams follow this same surface, rather than floating on boxes.
const shell=[
  [-.065,.177,.144],[-.056,.182,.150],[-.029,.182,.151],[.001,.185,.153],
  [.041,.182,.146],[.098,.179,.136],[.164,.175,.131],[.222,.178,.130],
  [.287,.187,.136],[.357,.199,.143],[.405,.207,.139],[.448,.214,.130],
  [.474,.218,.122],[.491,.215,.115],[.507,.194,.104],
  [.522,.154,.092],[.539,.106,.079],[.552,.067,.065],
];
export function cutJacket(parent,c,material){
  const cloth=new T.Color(c.jacket);
  const xyz=[],uv=[],rgb=[],indices=[];
  function panel(cols,rows,uRepeat,vRepeat,point){
    const base=xyz.length/3;
    for(let j=0;j<=rows;j++)for(let i=0;i<=cols;i++){
      const u=i/cols,v=j/rows,[x,y,z,shade]=point(u,v);
      xyz.push(x,y,z);uv.push(u*uRepeat,v*vRepeat);
      rgb.push(cloth.r*shade,cloth.g*shade,cloth.b*shade);
      if(i&&j){
        const k=base+j*(cols+1)+i;
        indices.push(k-cols-2,k-1,k,k,k-cols-1,k-cols-2);
      }
    }
  }
  function surface(a,y,extra=0){
    const [w,h]=sample(shell,y);
    const x=Math.cos(a),z=Math.sin(a),back=ease(.1,.9,z);
    const waist=gauss((y-.068)/.107);
    const gather=(.0042*Math.sin(6*a+3*y)+.0025*Math.cos(11*a-4*y))*waist;
    const flank=gauss((Math.abs(x)-.78)/.33);
    const pull=.0024*gauss((y-.115-.061*x-.023*Math.cos(2*a))/.022)
      -.0036*gauss((y-.142-.07*x-.023*Math.cos(2*a))/.020);
    const shoulder=.0035*gauss((y-.325-.125*Math.abs(x))/.037)*flank;
    const fall=.0026*Math.sin(7*a+4*y)*gauss((y-.245)/.18);
    const blade=.003*gauss((y-.285-.14*Math.abs(x))/.035)*back;
    const crease=.0046*gauss((y-.103+.037*x+.019*x*x)/.018)
       -.0021*gauss((y-.082+.038*x+.020*x*x)/.017);
    const rearJoin=back*gauss((y-.429-.019*x*x)/.004);
    const hem=gauss((y+.032)/.0035);
    const drape=gather+fall+pull*flank+shoulder-blade-crease*back*(.55+.3*x)-.0016*rearJoin-.0011*hem;
    const shade=1-.195*rearJoin-.125*hem+1.08*drape/h;
    return [x*(w+drape+extra),y,z*(h+drape+extra)-.009*gauss((y-.387)/.11),shade];
  }
  panel(88,116,8,4.5,(u,v)=>surface((u-.25)*turn,-.065+.617*v));
  // Narrow centre fly. One small left-chest patch pocket with a turned flap.
  function patch(left,right,bottom,top,lift,bevel,shade){
    panel(24,Math.ceil((top-bottom)/.005),2*(right-left),9*(top-bottom),(u,v)=>{
      const a=-Math.PI/2+left+u*(right-left);
      const y=bottom+(top-bottom)*v+bevel*(1-ease(.0,.15,Math.min(u,1-u)))*(1-ease(0,.36,v));
      const edge=Math.min((right-left)*.17*Math.min(u,1-u),(top-bottom)*Math.min(v,1-v));
      const fold=ease(0,.0055,edge);
      const p=surface(a,y,-.0008+fold*(lift+.0008));
      p[3]*=shade*(.82+.18*fold);return p;
    });
  }
  patch(-.079,.106,-.059,.533,.0035,0,.93);
  patch(-.835,-.232,.282,.407,.0035,.012,.915);
  patch(-.85,-.219,.378,.419,.0065,.006,1.06);
  // Low, soft collar. Its folded top is lower at the throat than at the nape.
  panel(64,18,4.5,.6,(u,v)=>{
    const a=-Math.PI/2+u*turn;
    const side=Math.cos(a),z=Math.sin(a),front=ease(.54,1,-z);
    const y=.513+v*(.07-.038*front)-.006*ease(.91,1,v);
    const roll=.0028*gauss((v-.87)/.14)-.029*ease(.88,1,v);
    const rad=.102-.027*v+roll+.005*front;
    return [rad*side,y,z*(rad-.005),.84+.12*ease(0,.9,v)];
  });
  return garment(parent,'工装夹克 · 暗门襟与贴袋',material,xyz,uv,rgb,indices);
}

// Half widths in metres. 0/1/2 correspond to shoulder/elbow/wrist for
// a sleeve and hip/knee/ankle for a trouser leg, with integral cuff turn.
const sleeve=[
  [-.17,.009,.008],[-.152,.034,.032],[-.11,.052,.050],[-.04,.066,.063],
  [.075,.071,.068],[.22,.071,.069],[.39,.068,.065],[.60,.064,.062],
  [.82,.057,.056],[1,.054,.052],[1.16,.056,.055],[1.34,.055,.054],
  [1.54,.051,.048],[1.72,.046,.044],[1.80,.044,.042],
  [1.84,.040,.040],[1.86,.039,.038],[1.90,.039,.037],
  [1.97,.037,.036],[2,.0365,.0355],[2.01,.0355,.034],
  [2.014,.031,.03],[2.016,.024,.023],
];
const trouser=[
  [-.10,.025,.029],[-.04,.056,.069],[.055,.082,.104],[.17,.091,.111],
  [.31,.090,.106],[.49,.085,.098],[.70,.078,.086],[.89,.072,.079],
  [1,.071,.077],[1.18,.071,.073],[1.41,.068,.071],[1.63,.064,.068],
  [1.79,.062,.066],[1.88,.063,.066],[1.93,.061,.064],[1.94,.059,.061],
];

export function tailor(parent,rig,isArm,c,material) {
  const n=60,rows=isArm?sleeve:trouser;
  const keys=new Set(rows.map(r=>r[0]));
  for(let j=1;j<92;j++)keys.add(rows[0][0]+(rows.at(-1)[0]-rows[0][0])*j/92);
  if(isArm)for(const t of [1.842,1.849,1.854,1.863,1.892,1.927,1.985])keys.add(t);
  const sections=[...keys].sort((a,b)=>a-b);
  const col=new T.Color(isArm?c.jacket:c.trousers);
  const colors=[],uv=[],ix=[],width=[],depth=[],bend=[],xyz=[];
  const sign=rig.sgn;
  for(const [j,t] of sections.entries()){
    const [w,h]=sample(rows,t);
    for(let i=0;i<n;i++){
      const a=turn*i/n,x=Math.cos(a),z=Math.sin(a),b=a+.63*sign;
      // Irregular lengthwise tension, not circumferential ribs.
      const grain=.0015*Math.sin(5*b+2.1*t)+.0009*Math.cos(8*b-3*t);
      const bias=.0015*Math.sin(3*a+7*t)*gauss((t-.6)/.53);
      let drape=grain+bias,shade=1;
      if(isArm){
        const cuff=ease(1.83,1.86,t);
        const tab=gauss((z-.10)/.52)*ease(.2,.9,-sign*x);
        const drag=t-1.66+.125*Math.sin(a+1.25*sign)+.032*Math.sin(2*b);
        const wristFold=.0024*Math.sin(6*b+1.8*t)*gauss((t-1.76)/.095)
          +(.0025*gauss((drag-.055)/.052)-.0027*gauss(drag/.039))*gauss((x+.67)/.55);
        const tension=.0025*Math.sin(5*a-2.3*t)*gauss((t-1.29)/.39);
        const join=gauss((t-1.848)/.008);
        drape=(drape+wristFold+tension)*(1-cuff)-.0018*join+.0014*tab*cuff;
        shade-=.04*cuff+.19*join;
      }else{
        const slack=t-1.755+.057*Math.sin(a)+.039*Math.sin(3*b);
        drape+=.0027*Math.sin(6*a-t)*gauss((t-1.74)/.2)
          +.003*gauss((slack-.075)/.06)-.0034*gauss(slack/.049);
        drape+=.0026*Math.sin(4*a-1.8*t)*gauss((t-.53)/.49);
        shade-=.10*gauss((t-1.884)/.009);
      }
      // Diagonal creases taper out before the outside of the bend.
      const line=t-.95+.14*Math.sin(b+.4)+.025*Math.sin(2*a-.3);
      const crease=.0038*gauss((line-.073)/.058)-.0045*gauss(line/.049)
        +.0025*gauss((t-1.15+.07*Math.cos(2*b))/.074);
      bend.push(crease);
      const outseam=gauss((z+.36)/.063)*ease(.68,.95,sign*x);
      drape-=.00048*outseam;shade-=.064*outseam;
      width.push(x*(w+drape));depth.push(z*(h+drape));
      colors.push(col.r*shade,col.g*shade,col.b*shade);
      uv.push(i/n*(isArm?2:3),t*(isArm?2.10:3.16));
      xyz.push(0,0,0);
      const k=j*n+i,next=j*n+(i+1)%n;
      if(j)ix.push(k-n,k,next,next,next-n,k-n);
    }
  }
  const end=(sections.length-1)*n;
  for(let i=1;i<n-1;i++)ix.push(0,i,i+1,end,end+i+1,end+i);
  const mesh=garment(parent,isArm?'长袖与袖口':'直筒工装裤',material,xyz,uv,colors,ix);
  const geo=mesh.geometry,pos=geo.attributes.position;
  pos.setUsage(T.DynamicDrawUsage);

  // Work-shirt cuff: one dark snap on a folded tab, under 10 mm across.
  let snap;
  if(isArm){
    snap=new T.Mesh(new T.CylinderGeometry(.0047,.005,.0018,16),
      new T.MeshStandardMaterial({color:0x1b2228,roughness:.76}));
    snap.name='袖扣';snap.receiveShadow=true;parent.add(snap);
  }
  const a=new T.Vector3(),b=a.clone(),p=a.clone(),tangent=a.clone(),
        side=a.clone(),depthAxis=a.clone(),compression=a.clone(),normal=a.clone(),bendDir=a.clone();
  const UP=new T.Vector3(0,1,0);
  rig.skin=()=>{
    const {shoulder:start,joint,hand:finish}=rig;
    a.subVectors(joint,start).normalize();b.subVectors(finish,joint).normalize();
    compression.subVectors(b,a);
    const flex=Math.min(1,compression.length()/1.32);
    compression.normalize();
    // Same two-bone movement as the operator. Blend only the garment's
    // centreline across the joint so a bent elbow cannot split the sleeve.
    const angle=a.angleTo(b),half=Math.max(.0001,Math.tan(angle*.5));
    // A circular fillet limits curvature on tight reaches. The inside of
    // the sleeve always has room to turn rather than folding through itself.
    const r=Math.max(.285*Math.min(rig.L1,rig.L2),(isArm ? .071 : .091)*half);
    const radius=r/half;
    bendDir.copy(b).projectOnPlane(a).normalize();
    for(const [j,t] of sections.entries()){
      const d=(t-1)*(t<1?rig.L1:rig.L2);
      p.copy(joint);
      if(Math.abs(d)<r) {
        const phi=angle*(d+r)/(2*r),cs=Math.cos(phi),sn=Math.sin(phi);
        p.addScaledVector(a,radius*sn-r).addScaledVector(bendDir,radius*(1-cs));
        tangent.copy(a).multiplyScalar(cs).addScaledVector(bendDir,sn);
      }else{
        tangent.copy(d<0?a:b);
        p.addScaledVector(tangent,d);
      }
      side.set(1,0,0).projectOnPlane(tangent).normalize();
      depthAxis.crossVectors(side,tangent);
      const cx=side.dot(compression),cz=depthAxis.dot(compression);
      for(let i=0;i<n;i++){
        const k=j*n+i,dx=width[k],dz=depth[k];
        const inner=.24+.76*ease(-.044,.042,dx*cx+dz*cz);
        const fold=1+flex*bend[k]*inner/(isArm ? .054 : .072);
        const w=dx*fold,h=dz*fold;
        pos.setXYZ(k,p.x+side.x*w+depthAxis.x*h,p.y+side.y*w+depthAxis.y*h,p.z+side.z*w+depthAxis.z*h);
        if(snap&&t===1.927&&i===(sign>0?29:1)){
          normal.copy(side).multiplyScalar(w).addScaledVector(depthAxis,h).normalize();
          snap.position.fromBufferAttribute(pos,k).addScaledVector(normal,.00048);
          snap.quaternion.setFromUnitVectors(UP,normal);
        }
      }
    }
    pos.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
  };
}
