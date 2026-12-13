import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { layout } from './config.js';
export const PI=Math.PI, V=(...xyz)=>new T.Vector3(...xyz);
export const paint=(color,metalness=.05,roughness=.42)=>new T.MeshStandardMaterial({color,metalness,roughness});
export const M={
  white:paint(layout.colors.enamel,.18,.31), ink:paint(layout.colors.ink,.22,.43),
  navy:paint(layout.colors.cabinet,.33,.35), teal:paint(layout.colors.petrol,.27,.32),
  orange:paint(layout.colors.orange,.22,.32), rubber:paint(0x101921,.03,.77),
  steel:paint(0x97a4ae,.76,.31), al:paint(0xc0cad1,.65,.3), polished:paint(0xe7e9ec,.92,.21),
  gun:paint(0x3e4a52,.61,.32), black:paint(0x20262c,.28,.53), yellow:paint(0xffba04,.14,.29),
  sky:paint(0x25ccd1,.1,.25), mid:paint(0x83949b,.12,.4)
};
export function group(parent,name,x=0,y=0,z=0){
  const g=new T.Group();g.name=name;g.position.set(x,y,z);parent.add(g);return g;
}
export function mesh(parent,geometry,mat,x=0,y=0,z=0){
  const m=new T.Mesh(geometry,mat);m.position.set(x,y,z);
  m.castShadow=!mat.transparent;m.receiveShadow=true;parent.add(m);return m;
}
const shapes=new Map();
function reuse(key,create){if(!shapes.has(key))shapes.set(key,create());return shapes.get(key)}
export function box(p,m,x,y,z,w,h,d,r=0,n=1){
  const g=reuse([w,h,d,r,n].join(),()=>r?new RoundedBoxGeometry(w,h,d,n,r):new T.BoxGeometry(w,h,d));
  return mesh(p,g,m,x,y,z);
}
export function cyl(p,m,x,y,z,r,h,axis='y',segments=32,top=r){
  const g=reuse('c'+[r,h,segments,top].join(),()=>new T.CylinderGeometry(top,r,h,segments));
  const obj=mesh(p,g,m,x,y,z);
  if(axis==='x')obj.rotation.z=-PI/2;
  if(axis==='z')obj.rotation.x=PI/2;
  return obj;
}
export function ring(p,m,x,y,z,r,thick,axis='y',segments=44){
  const g=reuse('t'+[r,thick,segments].join(),()=>new T.TorusGeometry(r,thick,8,segments));
  const obj=mesh(p,g,m,x,y,z);
  if(axis==='x')obj.rotation.y=PI/2;
  if(axis==='y')obj.rotation.x=PI/2;
  return obj;
}
export function cable(p,m,points,r=.01,n=48){
  const curve=new T.CatmullRomCurve3(points.map(a=>V(...a)));
  return mesh(p,new T.TubeGeometry(curve,n,r,9,false),m);
}
export function screw(g,x,y,z,s=.01,axis='y',sign=1){
  const v=axis==='x'?[1,0,0]:axis==='y'?[0,1,0]:[0,0,1];
  cyl(g,M.gun,x,y,z,s*1.18,.002,axis,20);
  cyl(g,M.polished,x+sign*v[0]*.002,y+sign*v[1]*.002,z+sign*v[2]*.002,s,.004,axis,20);
  cyl(g,M.rubber,x+sign*v[0]*.0041,y+sign*v[1]*.0041,z+sign*v[2]*.0041,s*.55,.0006,axis,6);
}
export function texture(w,h,paint){
  const c=document.createElement('canvas');c.width=w;c.height=h;
  paint(c.getContext('2d'),w,h);
  const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=8;return tex;
}
export function graphic(p,map,x,y,z,w,h,face='top',lit=false){
  const props={map,transparent:true,depthWrite:false};
  const mat=lit?new T.MeshStandardMaterial(props):new T.MeshBasicMaterial({...props,toneMapped:false});
  const o=mesh(p,new T.PlaneGeometry(w,h),mat,x,y,z);
  if(face==='top')o.rotation.x=-PI/2;
  if(face==='left')o.rotation.y=-PI/2;
  if(face==='right')o.rotation.y=PI/2;
  o.receiveShadow=lit;
  return o;
}
export function label(p,text,x,y,z,w,h,face='top',color='#102836',bg=''){
  const t=texture(512,128,(c,W,H)=>{
    if(bg){c.fillStyle=bg;c.fillRect(0,0,W,H)}
    c.fillStyle=color;c.font='bold 90px Arial, sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText(text,W/2,68,W-14);
  });
  return graphic(p,t,x,y,z,w,h,face,true);
}
let shadow;
export function contact(p,x,y,z,w,d,opacity=.39){
  shadow??=texture(128,128,(c,W,H)=>{
    const g=c.createRadialGradient(64,64,0,64,64,64);
    g.addColorStop(0,'rgba(5,19,28,1)');g.addColorStop(.49,'rgba(6,20,29,.65)');g.addColorStop(1,'rgba(8,24,28,0)');
    c.fillStyle=g;c.fillRect(0,0,W,H);
  });
  const a=graphic(p,shadow,x,y,z,w,d);a.material.opacity=opacity;return a;
}
// Batch only the static pieces of a movable module. Keep labels, LEDs and cables editable.
export function batch(g){
  const bins=new Map();g.updateMatrixWorld(true);
  const inv=g.matrixWorld.clone().invert();
  for (const part of [...g.children]){
    if(!part.isMesh||part.material.transparent||part.userData.dynamic)continue;
    const geo=part.geometry.index?part.geometry.toNonIndexed():part.geometry.clone();
    geo.applyMatrix4(new T.Matrix4().multiplyMatrices(inv,part.matrixWorld));
    const list=bins.get(part.material)||[];list.push(geo);bins.set(part.material,list);g.remove(part);
  }
  for(const [mat,geos] of bins){mesh(g,mergeGeometries(geos),mat);for(const geo of geos)geo.dispose()}
  return g;
}
