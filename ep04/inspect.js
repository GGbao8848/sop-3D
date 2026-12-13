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
  for(const part of [R.desk,R.sw,R.mon,R.cup,R.camCable,R.deskLead,R.rig,R.camG,R.cam2,R.cam2Stand])part.visible=true;
  for(const lines of [R.cam2Frustum,R.frustum,R.zoneLine])lines.visible=false;
  controls.target.fromArray(segment.q);
  controls.update();controls.saveState();
  canvas.ondblclick=()=>controls.reset();
  window.addEventListener('keydown',e=>{
    if(e.key==='Escape')controls.reset();
    if(e.code==='KeyH'){R.worker.visible=!R.worker.visible;render();}
  });
  render();
}
