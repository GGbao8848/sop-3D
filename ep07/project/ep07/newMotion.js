// EP07 animation-only override. The 20 approved EP06 scene files remain unmodified.
// The entire fictional sheet and all 20 fasteners translate together. Opening
// the four clamp arms precedes lifting. Play the trajectory in reverse for the return.
const benchHome=R.part.position.clone();
function partTrip(f){
 const k=smooth(0,15,f), h=smooth(12,36,f), d=smooth(26,74,f);
 for (const c of R.clamps) c.arm.rotation.z=c.open*k;
 R.part.position.copy(benchHome);
 R.part.position.y+=0.179*h;
 R.part.position.z+=1.73*d;
 R.part.updateMatrixWorld(true);
}

// Separate shots of the same locked scene, camera picks only. Existing gloves,
// operator, fixture and workpiece are animated; there are no substitute meshes.
function releaseClamp(f,t){
 const latch=R.clamps.find(c=>c.sx>0&&c.group.position.z>0);
 for (const c of R.clamps)c.arm.rotation.z=0;
 latch.arm.rotation.z=latch.open*smooth(17,41,f);
 R.part.position.copy(benchHome);
 R.fixture.updateMatrixWorld(true);
 const k=smooth(0,17,f),a=latch.arm.rotation.z;
 const lever=latch.arm.localToWorld(V3(-.113,.030,.013));
 const hand=lever.clone().add(V3(.018+.22*(1-k),.028+.10*(1-k),.041+.19*(1-k)));
 const theta=.15+Math.abs(a)*.30;
 R.pose({pos:hand.clone().sub(V3(0,.251,0).applyAxisAngle(V3(1,0,0),theta)),theta},t);
 R.tool.visible=false;
 camera.up.set(0,1,0);camera.position.set(2.03,1.72,2.0);camera.lookAt(1.07,1.05,.63);
 camera.fov=26;camera.updateProjectionMatrix();camera.updateMatrixWorld(true);
}
function transferClamp(f,t){
 // Match-cut from the hand unlatching to two palms on the released panel.
 // The panel goes up first. Its displacement is independent of the fixture.
 const h=smooth(3,19,f),d=smooth(17,68,f);
 for (const c of R.clamps)c.arm.rotation.z=c.open;
 R.part.position.copy(benchHome);
 R.part.position.y+=.145*h;
 R.part.position.z+=1.30*d;
 R.fixture.updateMatrixWorld(true);
 R.part.updateMatrixWorld(true);
 R.pose({pos:V3(.192,1.03,.66),theta:0},t);
 R.worker.position.z+=1.30*d;
 const fit=(rig,end)=>{
  const base=rig.shoulder.clone();
  const a=rig.L1,b=rig.L2;
  const axis=end.clone().sub(base);
  const j=Math.max(.05,Math.min(a+b-.0001,axis.length()));
  axis.normalize();
  const u=(a*a+j*j-b*b)/(2*j), v=Math.sqrt(Math.max(0,a*a-u*u));
  const norm=V3(rig.sgn*.82,-.5,.33).projectOnPlane(axis).normalize();
  const pivot=base.clone().addScaledVector(axis,u).addScaledVector(norm,v);
  rig.joint.copy(pivot);rig.reach=end.distanceTo(base);rig.hand.copy(end);
  const set=(m,p,q,rest)=>{
   const y=q.clone().sub(p),len=y.length();y.normalize();
   const z=V3(Math.abs(y.x)>.97?0:1,0,Math.abs(y.x)>.97?1:0).cross(y).normalize();
   m.position.copy(p);m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(y.clone().cross(z),y,z));
   m.scale.y=len/rest;
  };
  rig.glove.position.copy(end);
  rig.glove.position.z-=rig.sgn<0?.052:.018;
  rig.glove.rotation.set(rig.sgn<0?.03:1.08,0,0);
  set(rig.upper,base,pivot,a);set(rig.fore,pivot,end,b);rig.skin();
 };
 const handY=.978-R.worker.position.y+.145*h;
 const handZ=.71+.026+1.30*d-R.worker.position.z;
 fit(R.armR,V3(.44-R.worker.position.x,handY,handZ));
 fit(R.armL,V3(-.44-R.worker.position.x,handY,handZ));
 R.tool.visible=false;
 // Keep action readable from the approved overhead camera; no pan or light changes.
}

