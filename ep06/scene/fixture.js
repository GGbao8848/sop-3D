import {diePanel,ep06StudPlan} from './ep06-sheet.js';
import * as THREE from 'three';
import {layout, PALETTE} from './layout.js';
import {V, box, cyl, pin, bolt} from './parts.js';


// Machined blank with actual through slots and bolt bores, not markings.
function blank(M) {
  const {width:w,depth:d,thickness:h}=layout.part;
  const plan=new THREE.Shape();
  const corner=.009, hw=w/2, hd=d/2;
  plan.moveTo(-hw+corner,-hd);
  plan.lineTo(hw-corner,-hd);plan.lineTo(hw,-hd+corner);
  plan.lineTo(hw,hd-corner);plan.lineTo(hw-corner,hd);
  plan.lineTo(-hw+corner,hd);plan.lineTo(-hw,hd-corner);
  plan.lineTo(-hw,-hd+corner);plan.closePath();
  for(const x of [-.80,-.40,0,.40,.80])for(const z of [-.12,.12]){
    const hole=new THREE.Path();
    hole.absarc(x-.066,z,.014,Math.PI/2,Math.PI*1.5,false);
    hole.absarc(x+.066,z,.014,-Math.PI/2,Math.PI/2,false);
    hole.closePath();plan.holes.push(hole);
  }
  for(const x of [-1,1])for(const z of [-.22,.22]){
    const hole=new THREE.Path();
    hole.absarc(x,z,.020,0,Math.PI*2);plan.holes.push(hole);
  }
  const mesh=new THREE.Mesh(new THREE.ExtrudeGeometry(plan,{
    depth:h-.002,curveSegments:10,bevelThickness:.001,bevelSize:.001,bevelSegments:2,
  }).rotateX(-Math.PI/2),[M.part,M.partDark]);
  mesh.position.y=.001;mesh.castShadow=mesh.receiveShadow=true;
  return mesh;
}

function clamp(M,sx,z) {
  const g=new THREE.Group(),arm=new THREE.Group();
  const {base,thickness}=layout.part;
  const top=base+thickness-layout.bench.top;
  g.position.set(sx*1.135,0,z);
  g.add(box(.109,.024,.11,M.fixture,0,.012,0,.003));
  for(const x of [-.036,.036])for(const dz of [-.037,.037])bolt(g,M,x,.024,dz,.006);
  g.add(box(.034,top+.035,.033,M.aluDark,0,top/2+.036,0,.002));
  arm.position.set(0,top+.045,0);
  arm.add(box(.206,.023,.036,M.steel,-sx*.088,0,0,.004));
  // The original amber keeper, fitted above a cross pin and a preload pad.
  arm.add(box(.052,.019,.045,M.fixtureAccent,-sx*.035,.018,0,.002));
  bolt(arm,M,-sx*.035,.028,0,.0065);
  pin(arm,M.aluDark,0,0,0,.012,.046,'z');
  bolt(arm,M,0,0,.023,.007,'z');bolt(arm,M,0,0,-.023,.007,'z',-1);
  pin(arm,M.steel,-sx*.178,-.005,0,.006,.052);
  pin(arm,M.aluDark,-sx*.178,.016,0,.012,.010,'y',6);
  pin(arm,M.aluDark,-sx*.178,-.029,0,.016,.011);
  pin(arm,M.rubber,-sx*.178,-.0395,0,.017,.011);
  g.add(arm);
  return {group:g,arm,sx,open:-sx*(Math.PI/2.6)};
}

export function buildFixture(scene,M,glowTex) {
  const {base,centerZ,thickness}=layout.part;
  const fixture=new THREE.Group();fixture.name='工装 / 四点定位';
  fixture.position.set(0,layout.bench.top,centerZ);
  const clamps=[];
  for(const sx of [-1,1])for(const z of [-.22,.22]){
    const padHeight=base-layout.bench.top;
    fixture.add(box(.145,padHeight-.004,.15,M.fixture,sx,padHeight/2-.002,z,.003));
    fixture.add(box(.138,.004,.136,M.rubber,sx,padHeight-.002,z,.001));
    const c=clamp(M,sx,z);
    fixture.add(c.group);clamps.push(c);
  }
  scene.add(fixture);
  const part=new THREE.Group();part.name='模拟产品件';
  part.position.set(0,base,centerZ);
  part.add(diePanel(M));
  const STUDS=[];
  const studPlan=ep06StudPlan;
  const markMats = [];
  const silver=new THREE.MeshStandardMaterial({color:0xe2e0dc,metalness:.66,roughness:.35});
  const charcoal=new THREE.MeshStandardMaterial({color:0x19191a,metalness:.08,roughness:.87,envMapIntensity:.34});
  for (const [idx,[x,z]] of studPlan.entries()) {
    const selected=idx!==4&&idx<12;
    const body=selected?silver:charcoal;
    const g = new THREE.Group();
    g.position.set(x, thickness, z);
    // Scale the full threaded pin about its seating datum; preserve center and tool reach.
    g.scale.set(.88,.90,.88);
    const weld = cyl(0.017, 0.021, 0.009, body, 14);
    weld.position.set(x, thickness + .0045, z);
    part.add(weld);
    const stud = cyl(0.0088, 0.0098, 0.052, body, 14);
    stud.position.y = 0.034;
    g.add(stud);
    // Thread crests are carried by the articulated stud group.
    const crests=[];
    for(let i=0;i<=90;i++){
      const a=i*Math.PI/5,r=.0098-.001*i/90;
      crests.push(V(Math.cos(a)*r,.013+i*.00048,Math.sin(a)*r));
    }
    const helix=new THREE.CatmullRomCurve3(crests);
    g.add(new THREE.Mesh(new THREE.TubeGeometry(helix,144,.00064,5,false),body));
    const cap = cyl(0.0115, 0.0115, 0.004, body, 14);
    cap.position.y = 0.062;
    g.add(cap);
    const ringMat = new THREE.MeshBasicMaterial({
      color: PALETTE.amber, transparent: true, opacity: 0.7, side: THREE.DoubleSide,
      depthWrite: false, toneMapped: false,
    });
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.025, 0.043, 44), ringMat);
    ring.rotation.x = -Math.PI / 2;
    ring.position.set(x, thickness+.0004, z);
    part.add(ring);ring.visible=false;
    const haloMat = new THREE.MeshBasicMaterial({
      map: glowTex, color: PALETTE.amber, transparent: true, opacity: 0.34,
      depthWrite: false, toneMapped: false,
    });
    const halo = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 0.15), haloMat);
    halo.rotation.x = -Math.PI / 2;
    halo.position.set(x, thickness+.0002, z);
    part.add(halo);halo.visible=false;
    const tipMat = new THREE.MeshStandardMaterial({
      color:body.color, metalness:body.metalness, roughness:body.roughness, envMapIntensity:body.envMapIntensity, emissive:PALETTE.amber, emissiveIntensity:0,
    });
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.0065, 10, 10), tipMat);
    tip.position.y = 0.066;
    tip.visible=false; // No illustrative yellow/white emitter on the actual machined head.
    g.add(tip);
    markMats.push(ringMat);
    part.add(g);
    STUDS.push({
      group: g, x, z,
      base: V(x, base+thickness, centerZ+z),
      ring, ringMat, halo, haloMat, tip, tipMat,
    });
  }
  part.visible = false;
  scene.add(part);


  return {fixture,part,studs:STUDS,clamps,markMats};
}
