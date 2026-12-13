import {OrbitControls} from './node_modules/three/examples/jsm/controls/OrbitControls.js';
import {SEGS} from './layout.js';

// Optional free inspection. This does not change the authored playback or render API.
export function inspect(R,renderer,params) {
  const {scene,camera}=R;
  document.body.classList.add('inspect');
  const canvas=renderer.domElement;
  const controls=new OrbitControls(camera,canvas);
  controls.minDistance=.13;controls.maxDistance=8;
  controls.maxPolarAngle=Math.PI*.49;
  const render=()=>renderer.render(scene,camera);
  controls.addEventListener('change',render);
  const t=Number(params.get('t'))||0;
  const segment=SEGS.find(s=>s.t0<=t&&s.t1>t)||SEGS[0];
  // Optional study angles only. They never alter the timed camera cuts.
  const presets={
    overview:{p:[-4.62,5.29,5.98],q:[-1.04,1,-.18],f:32.4},
    aisle:{p:[.68,1.67,2.47],q:[.20,1.17,-.42],f:32},
    grip:{p:[-1.64,1.44,.67],q:[-.807,1.105,.33],f:28.7},
  };
  const angle=params.get('inspect');
  const shot=Object.hasOwn(presets,angle) ? presets[angle] : null;
  if(shot){
    camera.up.set(0,1,0);camera.position.fromArray(shot.p);camera.fov=shot.f;
    camera.updateProjectionMatrix();
  }
  for(const part of [R.desk,R.sw,R.mon,R.cup,R.camCable,R.deskLead,R.rig,R.camG,R.cam2,R.cam2Stand])part.visible=true;
  for(const lines of [R.cam2Frustum,R.frustum,R.zoneLine])lines.visible=false;
  controls.target.fromArray(shot?.q||segment.q);
  controls.update();controls.saveState();
  canvas.ondblclick=()=>controls.reset();
  window.addEventListener('keydown',e=>{
    if(e.key==='Escape')controls.reset();
    if(e.code==='KeyH'){R.worker.visible=!R.worker.visible;render();}
  });
  render();
}
