import {layout} from './layout.js';
import * as T from 'three';
import {pin,box} from './parts.js';
// Intentionally invented shield/rail. Schematic scale only.
export function diePanel(M){
 const g=new T.Group(), metal=M.part.clone(),lip=M.steel.clone();
 metal.color.setHex(0xabc0cd);metal.roughness=.31;metal.metalness=.47;
 lip.color.setHex(0xbac6d1);lip.metalness=.67;lip.roughness=.27;
 const profile=new T.Shape([[-1,-.26],[-.73,-.26],[-.66,-.225],[-.54,-.225],[-.47,-.275],[-.2,-.275],[-.105,-.22],[.345,-.22],[.465,-.27],[1,-.27],[1.09,-.18],[1.09,.19],[1,.268],[.25,.268],[.1,.19],[-.077,.19],[-.167,.268],[-.641,.268],[-.703,.21],[-.826,.21],[-.89,.268],[-1,.268],[-1.085,.17],[-1.085,-.17]].map(a=>new T.Vector2(...a)));
 const holes=[[-.40,-.161,.04],[-.68,.01,.046],[-.12,.037,.028],[-.13,-.102,.013],[-.4,.174,.017],[-.34,.174,.017],[.33,.04,.096],[.68,-.11,.047],[.85,.11,.039],[-.947,.007,.068]];
 for(let [x,z,r] of holes){
  let p=new T.Path();p.absarc(x,-z,r,0,Math.PI*2,false);profile.holes.push(p);
  let ring=new T.Mesh(new T.TorusGeometry(r+.006,.004,9,40),lip);ring.rotation.x=-Math.PI/2;ring.position.set(x,.036,z);g.add(ring);
 }
 let plate=new T.Mesh(new T.ExtrudeGeometry(profile,{depth:.01,curveSegments:16,bevelThickness:.003,bevelSize:.003,bevelSegments:3}).rotateX(-Math.PI/2),[metal,lip]);
 plate.position.y=.022;g.add(plate);
 function rib(x,z,w,d,y=.013,a=0){let m=box(w,y*2,d,lip,x,.033,z,Math.min(y,d*.48));m.rotation.y=a;g.add(m)}
 for(let [x,z,w,a] of [[-.52,.019,.172,Math.PI/2],[-.28,.02,.147,Math.PI/2],[-.566,.225,.136,0],[-.224,.225,.15,0],[-.392,-.077,.112,0],[-.817,.034,.215,Math.PI/2],[-.09,-.151,.208,0],[.243,-.127,.269,0],[.73,.004,.335,-.26],[.597,.093,.184,0],[.748,.186,.29,0],[-.536,-.185,.1,0]])rib(x,z,w,.029,.013,a);
 rib(-.378,-.25,.26,.026,.023);rib(-.387,.258,.42,.023,.018);rib(.544,-.2,.535,.017,.017);
 const satin=metal.clone(); satin.color.setHex(0x181a1d);satin.roughness=.85;satin.metalness=.08;satin.envMapIntensity=.36;
 const steel=lip.clone();steel.color.setHex(0xceced0);steel.metalness=.54;steel.roughness=.34;
 for(const [no,[x,z]] of layout.studs.entries()){
  const bright= no!==4 && no<12;
  pin(g,bright?steel:satin,x,.038,z,.028,.006,'y',40);
  let ring=new T.Mesh(new T.TorusGeometry(.027,.003,8,40),bright?steel:satin);ring.rotation.x=-Math.PI/2;ring.position.set(x,.038,z);g.add(ring);
 }
 g.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true});return g;
}
