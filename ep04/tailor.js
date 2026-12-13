import * as T from 'three';

// Continuous, CPU-skinned sleeve or trouser leg. Cross sections sweep the
// two IK segments and a tangent-continuous quadratic at the joint. Keeping
// the deformed positions in the mesh also makes shadow and ray tests agree.
const sleeve=[
  [-.207,.005],[-.178,.034],[-.125,.058],[-.06,.074],[.015,.080],
  [.105,.081],[.195,.079],[.29,.075],[.42,.071],[.57,.0685],[.72,.065],
  [.86,.061],[.97,.058],[1.05,.059],[1.18,.064],[1.32,.063],[1.47,.059],
  [1.59,.056],[1.72,.053],[1.81,.049],[1.85,.048],[1.877,.0455],
  [1.88,.042],[1.90,.041],[1.94,.038],[1.978,.0365],[1.99,.036],
  [1.995,.034],[2.024,.0335],[2.04,.032],[2.043,.027],[2.047,.016],
];
const trouser=[
  [-.108,.015,.019],[-.07,.042,.067],[-.018,.062,.087],[.055,.082,.104],[.14,.094,.114],[.24,.096,.113],
  [.45,.09,.102],[.62,.082,.092],[.79,.078,.081],[.94,.077,.078],[1.1,.076],
  [1.26,.074],[1.41,.069],[1.54,.066],[1.67,.064],[1.83,.066],[1.91,.062],
  [1.933,.062],[1.94,.060],[1.956,.055]
];

const gauss=t=>Math.exp(-t*t);
function sample(rows,t){
  const i=Math.max(1,rows.findIndex(q=>q[0]>=t));
  const a=rows[i-1],b=rows[i]||a;
  const w=(t-a[0])/(b[0]-a[0]);
  return [(1-w)*a[1]+w*b[1],(1-w)*(a[2]||a[1])+w*(b[2]||b[1])];
}
function folds(t,a,s,isArm){
  // Oblique tension lines thicken outside the elbow; softer accumulation
  // before the cuff. Stagger the two sleeves so their drape isn't mirrored.
  const b=a+s*.86;
  const f=.012*Math.sin(5*b+3*t)+.008*Math.sin(8*b-2*t)+.012*Math.sin(3*a-11*t);
  const ridge=(at,amp,width,phase,skew)=>{
    const d=(t-at+skew*Math.sin(b+phase)+.016*Math.sin(3*b+phase))/width;
    return amp*(gauss(d)-.88*gauss(d+1.45))*(.57+.43*Math.sin(b+phase));
  };
  if(!isArm)return f+ridge(.73,.051,.076,1,.13)+ridge(.9,.054,.051,3,.096)
    +ridge(1.05,.053,.052,.2,.057)+ridge(1.58,.053,.046,2,.09)
    +ridge(1.72,.064,.042,1,.07)+ridge(1.81,.066,.038,3.4,.041);
  if(t>1.877)return .006*Math.cos(29*a);
  return f+ridge(.48,.029,.07,1,.15)+ridge(.70,.054,.048,-1,.096)
    +ridge(.816,.083,.043,3,.063)+ridge(.92,.069,.04,3.5,.074)
    +ridge(1.11,.067,.043,3.4,.059)+ridge(1.22,.05,.063,4,.087)
    +ridge(1.55,.04,.056,.4,.16)+ridge(1.67,.073,.047,.85,.096)
    +ridge(1.754,.068,.035,3.4,.056)+ridge(1.835,.049,.035,1.7,.022);
}

export function tailor(parent,rig,isArm,c,material) {
  const n=48,rows=isArm?sleeve:trouser;
  const keys=new Set(rows.map(r=>r[0]));
  for(let j=1;j<94;j++)keys.add(rows[0][0]+(rows.at(-1)[0]-rows[0][0])*j/94);
  const lines=isArm?[.163,.168,.18,.19,.27,.274,.299,.303,.315,.318,
    1.892,1.899,1.91,1.916,1.985,1.990]:[1.888,1.895,1.908,1.914];
  lines.forEach(t=>keys.add(t));
  const sections=[...keys].sort((a,b)=>a-b);
  const colors=[],uv=[],ix=[],width=[],depth=[];
  const xyz=new T.BufferAttribute(new Float32Array(sections.length*n*3),3);
  xyz.setUsage(T.DynamicDrawUsage);
  const colour=t=>{
    if(!isArm)return t>=1.895&&t<=1.908?c.seam:c.trousers;
    if(t>=.274&&t<=.299)return c.reflective;
    if((t>=.168&&t<=.18)||(t>=.303&&t<=.315)||(t>=1.899&&t<=1.91))return c.seam;
    if(t>=1.99)return c.palm;
    return t<.163||t>1.877?c.yoke:c.jacket;
  };
  for(const [j,t] of sections.entries()){
    const [w,h]=sample(rows,t),col=new T.Color(colour(t));
    for(let i=0;i<n;i++){
      const a=2*Math.PI*i/n;
      const f=folds(t,a,rig.sgn,isArm);
      const seam=i===(rig.sgn===1?Math.floor(n*.45):Math.floor(n*.05));
      const shade=(1+Math.min(0,2.15*f))*(seam ? .77 : 1);
      width.push(w*Math.cos(a)*(1+f));depth.push(h*Math.sin(a)*(1+f));
      colors.push(col.r*shade,col.g*shade,col.b*shade);
      uv.push(i/n,t*.85);
      const k=j*n+i,b=j*n+(i+1)%n;
      if(j)ix.push(k-n,k,b,b,b-n,k-n);
    }
  }
  const end=(sections.length-1)*n;
  for(let i=1;i<n-1;i++)ix.push(0,i,i+1,end,end+i+1,end+i);
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',xyz);
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  geo.setIndex(ix);
  const mesh=new T.Mesh(geo,material);
  mesh.name=isArm?'连续肘袖':'连续裤腿';
  mesh.castShadow=mesh.receiveShadow=true;
  parent.add(mesh);

  const a=new T.Vector3(),b=a.clone(),p=a.clone(),tangent=a.clone(),side=a.clone(),depthAxis=a.clone();
  rig.skin=()=>{
    const {shoulder:start,joint,hand:finish}=rig;
    a.subVectors(joint,start).normalize();b.subVectors(finish,joint).normalize();
    const r=Math.min(rig.L1,rig.L2)*(isArm?.405:.286);
    for(const [j,t] of sections.entries()){
      const d=(t-1)*(t<1?rig.L1:rig.L2);
      p.copy(joint);
      if(Math.abs(d)<r) {
        const v=(d+r)/(2*r),u=1-v;
        p.addScaledVector(a,-u*u*r).addScaledVector(b,v*v*r);
        tangent.copy(a).lerp(b,v).normalize();
      }else{
        tangent.copy(d<0?a:b);
        p.addScaledVector(tangent,d);
      }
      side.set(1,0,0).projectOnPlane(tangent).normalize();
      depthAxis.crossVectors(side,tangent);
      for(let i=0;i<n;i++){
        const k=j*n+i,w=width[k],h=depth[k];
        xyz.setXYZ(k,p.x+side.x*w+depthAxis.x*h,p.y+side.y*w+depthAxis.y*h,p.z+side.z*w+depthAxis.z*h);
      }
    }
    xyz.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
  };
}
