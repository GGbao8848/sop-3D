import * as THREE from 'three';
import {layout, PALETTE} from './layout.js';
import {V, std, box, cyl, pin, bolt, labelTexture, emissive} from './parts.js';


// Preserve the two cylindrical camera silhouettes. Rear connector, gasket,
// retaining ring and end-cap hardware are all children of the moving housing.
function detailHousing(g,M,r,len) {
  const back=-len/2;
  pin(g,M.aluDark,0,0,back,r*.96,.009,'z',36);
  pin(g,M.rubber,0,0,back-.009,r*.38,.012,'z');
  pin(g,M.steel,0,0,back-.018,r*.27,.012,'z',12);
  for(let i=0;i<4;i++){
    const a=Math.PI*.25+i*Math.PI*.5;
    bolt(g,M,Math.sin(a)*r*.71,Math.cos(a)*r*.71,back-.0045,.004,'z',-1);
  }
  for(const s of [-1,1]){
    for(let i=0;i<5;i++)g.add(box(.002,.024,.003,M.aluDark,s*r,0,-len*.27+i*.011));
    g.add(box(.009,.019,.108,M.aluDark,s*r*.72,r*.86,0,.002));
  }
  pin(g,M.aluDark,0,0,.33*len,r*1.012,.005,'z',40);
}

export function buildVision(scene,M,glowTex) {
  const camLedMat=emissive(0x2f6f86,.25);
  /* ---------------- overhead frame + camera ---------------- */
  const rig = new THREE.Group();
  rig.add(box(0.06, 2.42, 0.06, M.alu, -1.56, 1.21, -0.82));
  rig.add(box(0.06, 2.42, 0.06, M.alu, 1.56, 1.21, -0.82));
  for (const x of [-1.56, 1.56]) {
    rig.add(box(0.075, 0.05, 0.075, M.aluDark, x, 2.42, -0.82));
    rig.add(box(0.05, 0.05, 0.8, M.alu, x, 2.42, -0.45));
  }
  rig.add(box(3.18, 0.06, 0.06, M.alu, 0, 2.42, -0.82));
  rig.add(box(0.04, 0.04, 0.62, M.aluDark, 0.15, 2.395, -0.5));
  rig.add(box(0.1, 0.1, 0.1, M.aluDark, 0.15, 2.35, -0.19));

  const camG = new THREE.Group();
  camG.position.fromArray(layout.cam1.position);
  const camBody = cyl(0.072, 0.072, 0.23, M.shell, 32);
  camBody.rotation.x = Math.PI / 2;
  camG.add(camBody);
  const camFront = cyl(0.074, 0.074, 0.03, M.shell, 32);
  camFront.rotation.x = Math.PI / 2;
  camFront.position.z = 0.125;
  camG.add(camFront);
  const camBand = cyl(0.0755, 0.0755, 0.028, M.body, 32);
  camBand.rotation.x = Math.PI / 2;
  camBand.position.z = 0.096;
  camG.add(camBand);
  const lensRing = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.009, 12, 32), M.body);
  lensRing.position.z = 0.142;
  camG.add(lensRing);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.046, 32), M.glass);
  lens.position.z = 0.143;
  camG.add(lens);
  const lensGlow = new THREE.Mesh(new THREE.CircleGeometry(0.03, 24), emissive(PALETTE.cyan, 0.0));
  lensGlow.position.z = 0.1445;
  camG.add(lensGlow);
  camG.add(box(0.16, 0.02, 0.26, M.shell, 0, 0.075, 0.02));
  const camLed = new THREE.Mesh(new THREE.SphereGeometry(0.008, 10, 10), camLedMat);
  camLed.position.set(0.055, 0.045, 0.09);
  camG.add(camLed);
  const ledGlow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: PALETTE.cyan, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  ledGlow.scale.set(0.1, 0.1, 1);
  ledGlow.position.copy(camLed.position);
  camG.add(ledGlow);
  const namePlate = new THREE.Mesh(
    new THREE.PlaneGeometry(0.09, 0.032),
    new THREE.MeshBasicMaterial({ map: labelTexture('CAM 01'), transparent: true })
  );
  namePlate.position.set(0, 0.0853, 0.02);
  namePlate.rotation.x = -Math.PI / 2;
  camG.add(namePlate);
  camG.lookAt(...layout.cam1.aim);

  detailHousing(camG,M,.072,.23);
  for(const x of [-1.56,1.56]){
    rig.add(box(.010,2.326,.002,M.aluDark,x,1.19,-.789));
    rig.add(box(.099,.012,.124,M.aluDark,x,.006,-.82,.002));
    for(const z of [-.773,-.867])bolt(rig,M,x,.012,z,.008);
    bolt(rig,M,x,2.42,-.79,.006,'z');
  }
  rig.add(camG);
  scene.add(rig);

  /* ---------------- CAM 02: left-side LED camera ---------------- */
  const cam2 = new THREE.Group();
  cam2.position.fromArray(layout.cam2.to);
  const cam2Body = cyl(0.058, 0.058, 0.19, M.shell, 28);
  cam2Body.rotation.x = Math.PI / 2;
  cam2.add(cam2Body);
  const cam2Front = cyl(0.06, 0.06, 0.026, M.shell, 28);
  cam2Front.rotation.x = Math.PI / 2;
  cam2Front.position.z = 0.104;
  cam2.add(cam2Front);
  const cam2Ring = new THREE.Mesh(new THREE.TorusGeometry(0.041, 0.008, 10, 28), M.body);
  cam2Ring.position.z = 0.118;
  cam2.add(cam2Ring);
  const cam2Lens = new THREE.Mesh(new THREE.CircleGeometry(0.037, 28), M.glass);
  cam2Lens.position.z = 0.119;
  cam2.add(cam2Lens);
  const cam2Glow = new THREE.Mesh(new THREE.CircleGeometry(0.022, 20), emissive(PALETTE.amber, 0.0));
  cam2Glow.position.z = 0.1205;
  cam2.add(cam2Glow);
  cam2.add(box(0.13, 0.018, 0.21, M.shell, 0, 0.062, 0.01));
  const cam2LedMat = new THREE.MeshStandardMaterial({
    color: 0x2a2220, emissive: PALETTE.amber, emissiveIntensity: 0.3, roughness: 0.4,
  });
  const cam2Led = new THREE.Mesh(new THREE.SphereGeometry(0.0075, 10, 10), cam2LedMat);
  cam2Led.position.set(0.045, 0.038, 0.07);
  cam2.add(cam2Led);
  const cam2LedGlow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: PALETTE.amber, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  cam2LedGlow.scale.set(0.09, 0.09, 1);
  cam2LedGlow.position.copy(cam2Led.position);
  cam2.add(cam2LedGlow);
  const cam2Plate = new THREE.Mesh(
    new THREE.PlaneGeometry(0.09, 0.032),
    new THREE.MeshBasicMaterial({ map: labelTexture('CAM 02'), transparent: true })
  );
  cam2Plate.position.set(0, 0.0713, 0.015);
  cam2Plate.rotation.x = -Math.PI / 2;
  cam2.add(cam2Plate);
  cam2.lookAt(...layout.cam2.aim);
  scene.add(cam2);

  const cam2Stand = new THREE.Group();
  cam2Stand.position.set(layout.cam2.to[0],0,layout.cam2.to[2]);
  const cam2Pole = cyl(0.012, 0.014, 1.75, M.alu, 12);
  cam2Pole.position.y = 0.875;

  detailHousing(cam2,M,.058,.19);
  cam2Stand.name='CAM 02 · 升降三脚架';
  const feet=new THREE.Group();
  cam2Stand.add(feet);
  pin(feet,M.aluDark,0,.012,0,.112,.024);
  pin(feet,M.aluDark,0,.260,0,.018,.488);
  pin(feet,M.body,0,.492,0,.025,.039);
  pin(feet,M.alu,0,.65,0,.015,.314);
  pin(feet,M.body,0,.783,0,.021,.032);
  for(let i=0;i<3;i++){
    const a=i*2*Math.PI/3+.4;
    const foot=V(Math.cos(a)*.265,.012,Math.sin(a)*.265);
    const pivot=V(0,.49,0);
    const u=pivot.clone().sub(foot);
    const leg=cyl(.007,.009,u.length(),M.aluDark,12);
    leg.position.copy(foot).lerp(pivot,.5);
    leg.quaternion.setFromUnitVectors(V(0,1,0),u.normalize());
    feet.add(leg);
    pin(feet,M.rubber,foot.x,.011,foot.z,.016,.022);
  }
  cam2Stand.add(cam2Pole);
  const cam2Mount=box(.07,.05,.07,M.aluDark,0,1.77,0,.005);
  cam2Stand.add(cam2Mount);
  scene.add(cam2Stand);
  cam2.updateMatrixWorld(true);
  const cam2LensPos = V(0, 0, 0.12).applyMatrix4(cam2.matrixWorld);
  const roiPts = [
    [-1.10, 0.94, 0.02], [1.10, 0.94, 0.02],
    [1.10, 0.94, 0.78], [-1.10, 0.94, 0.78],
  ];
  const cam2Frustum = new THREE.Group();
  for (const p of roiPts) {
    const g = new THREE.BufferGeometry().setFromPoints([cam2LensPos, V(...p)]);
    cam2Frustum.add(new THREE.Line(g, new THREE.LineBasicMaterial({
      color: PALETTE.amber, transparent: true, opacity: 0.0, depthWrite: false,
    })));
  }
  scene.add(cam2Frustum);

  const zonePts = [
    [-1.16, 0.862, -0.62], [1.46, 0.862, -0.62],
    [1.46, 0.862, 0.74], [-1.16, 0.862, 0.74],
  ];
  const zoneGeo = new THREE.BufferGeometry().setFromPoints([
    ...zonePts.map((p) => V(...p)), V(...zonePts[0]),
  ]);
  const zoneLine = new THREE.Line(zoneGeo, new THREE.LineDashedMaterial({
    color: PALETTE.cyan, dashSize: 0.07, gapSize: 0.05, transparent: true, opacity: 0.35,
  }));
  zoneLine.computeLineDistances();
  scene.add(zoneLine);

  const frustum = new THREE.Group();
  const camPos = camG.position.clone();
  for (const p of zonePts) {
    const g = new THREE.BufferGeometry().setFromPoints([camPos, V(...p)]);
    frustum.add(new THREE.Line(g, new THREE.LineBasicMaterial({ color: PALETTE.cyan, transparent: true, opacity: 0.2, depthWrite: false })));
  }
  scene.add(frustum);

  function moveSide(k){
    const {from,to,aim}=layout.cam2;
    const {lerp,smoothstep}=THREE.MathUtils;
    // Move the tripod around the bin before rolling it back along the left side.
    const x=lerp(from[0],to[0],smoothstep(k,0,.78));
    const y=lerp(from[1],to[1],k);
    const stageZ=lerp(from[2],1.14,smoothstep(k,0,.32))
      +(to[2]-1.14)*smoothstep(k,.73,1);
    // Small transverse slide on the head: the lens, not just the rear casing,
    // ends exactly in the same centre plane as the stand, while aiming at the part.
    const dx=aim[0]-x,dy=aim[1]-y;
    let z=stageZ;
    for(let i=0;i<12;i++)z=stageZ-.12*(aim[2]-z)/Math.hypot(dx,dy,aim[2]-z);
    cam2.position.set(x,y,z);cam2.lookAt(...aim);
    cam2Stand.position.set(x,0,stageZ);
    cam2Mount.position.y=y-.080;
    const extension=y-.095-.768;
    cam2Pole.position.y=.768+extension/2;
    cam2Pole.scale.y=extension/1.75;
    cam2LensPos.copy(cam2.localToWorld(V(0,0,.12)));
    cam2Frustum.children.forEach(line=>{
      const attr=line.geometry.getAttribute('position');
      attr.setXYZ(0,cam2LensPos.x,cam2LensPos.y,cam2LensPos.z);
      attr.needsUpdate=true;line.geometry.computeBoundingSphere();
    });
  }
  moveSide(1);
  return {rig,camG,camBody,lens,lensGlow,camLed,ledGlow,cam2,cam2Stand,
    cam2Led,cam2LedGlow,cam2Frustum,cam2LensPos,moveSide,frustum,zoneLine};
}
