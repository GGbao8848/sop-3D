import * as THREE from 'three';
import {buildScene} from './scene.js';
import {PALETTE,timeline,SEGS} from './layout.js';
import {createSequence} from './sequence.js';
import {setExposure} from './lighting.js';

const W = 1440, H = 1080, DUR = timeline.duration;
const $ = (id) => document.getElementById(id);

/* ---------------- renderer ---------------- */
const renderer = new THREE.WebGLRenderer({ canvas: $('gl'), antialias: true, preserveDrawingBuffer: true, alpha: false });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.10;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

const R = buildScene();
const { scene, camera } = R;
const N_STUDS = R.studs.length;

/* ---------------- math ---------------- */
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

const {moveCamera:T_CAM2_MOVE,online:T_CAM2_ON,firstStud:ST_T0}=timeline;
const {SEQ_END,studHit,toolState,ledOn}=createSequence(R.studs);
function segAt(t) {
  for (const s of SEGS) if (t >= s.t0 && t < s.t1) return s;
  return SEGS[SEGS.length - 1];
}
function applyCamera(t) {
  const s = segAt(t);
  camera.up.set(...(s.up || [0, 1, 0]));
  if(s.feed==='cam2')camera.position.copy(R.cam2LensPos);
  else camera.position.fromArray(s.p);
  camera.lookAt(V3(s.q[0], s.q[1], s.q[2]));
  camera.fov = s.f;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
}

/* ---------------- scene setup ---------------- */
R.part.visible = true;

R.fixture.visible = true;
R.fixture.scale.set(1, 1, 1);
for (const c of R.clamps) c.arm.rotation.z = 0;
R.worker.visible = true;
R.tool.visible=true;
R.frustum.visible = true;
R.frustum.traverse((o) => { if (o.material && o.material.transparent) o.material.opacity = 0.14; });
R.zoneLine.material.opacity = 0.26;
R.cam2Stand.visible = true;
R.cam2Frustum.visible = true;
R.cam2Frustum.traverse((o) => { if (o.material) o.material.opacity = 0.0; });
const camCableIdx = R.camCable.geometry.index;
if (camCableIdx) R.camCable.geometry.setDrawRange(0, camCableIdx.count);
R.pwrLed.material.emissiveIntensity = 2.2;
R.ports.forEach((p) => { p.material.emissiveIntensity = 2.0; });
R.camLed.material.emissive.setHex(PALETTE.cyan);
R.camLed.material.emissiveIntensity = 1.9;
R.ledGlow.material.opacity = 0.55;
R.lensGlow.material.emissive.setHex(PALETTE.cyan);
R.lensGlow.material.emissiveIntensity = 1.6;
R.cam2Led.material.emissive.setHex(PALETTE.amber);
R.cam2Led.material.emissiveIntensity = 1.5;
R.cam2LedGlow.material.opacity = 0.45;

/* ---------------- world update ---------------- */
function applyWorld(t, viewTime=t) {
  setExposure(R);
  const feed = segFeed(viewTime);
  R.camG.visible = feed !== 'cam1';
  R.cam2.visible = feed !== 'cam2';
  R.cam2Stand.visible = feed !== 'cam2';
  R.cam2Frustum.visible = feed !== 'cam2';
  R.rig.visible = feed !== 'cam2';
  // The desk is now on the far side. Leave the complete assembly in both feeds.
  R.camCable.visible=R.rig.visible;

  const k = smooth(T_CAM2_MOVE, T_CAM2_ON, t);
  R.moveSide(k);
  const cam2On = t > T_CAM2_ON - 0.2;
  R.cam2Led.material.emissiveIntensity = cam2On ? 2.0 : 0.25;
  R.cam2LedGlow.material.opacity = cam2On ? 0.42 + 0.10 * Math.sin(t * 2.0) : 0;
  R.cam2Frustum.traverse((o) => { if (o.material) o.material.opacity = cam2On ? 0.30 : 0; });

  const st = toolState(t);
  R.tool.position.copy(st.pos);
  R.tool.rotation.x = st.theta;
  R.tool.updateMatrixWorld(true);
  const on = ledOn(t);
  R.toolLedMat.emissiveIntensity = on ? 3.6 : 0.05;
  R.toolLedGlow.material.opacity = on ? 0.75 + 0.15 * Math.sin(t * 18) : 0;

  let active = -1;
  if (t >= ST_T0 && t <= SEQ_END) active = st.i;
  if (t >= 34.0 && t <= 41.0) active = 0;
  if (t >= 80.0 && t <= 95.0) active = 0;
  for (let i = 0; i < N_STUDS; i++) {
    const s = R.studs[i];
    const done = t >= studHit(i) || (i === 0 && t >= 37.5 && t < 39.5);
    const isActive = i === active;
    // Rigid fastener axes remain normal to the plate. Only the hand-held socket may lean.
    s.group.rotation.x = 0;
    const pulse = isActive ? 0.5 + 0.5 * Math.sin(t * 10) : 0;
    s.ring.scale.setScalar(isActive ? 1 + pulse * 0.28 : 1);
    const col = done ? PALETTE.green : PALETTE.amber;
    s.ringMat.color.setHex(col);
    s.haloMat.color.setHex(col);
    s.tipMat.emissive.setHex(col);
    s.ringMat.opacity = done ? 0.9 : (isActive ? 1.0 : 0.55 + pulse * 0.2);
    s.haloMat.opacity = done ? 0.4 : (isActive ? 0.8 : 0.24 + pulse * 0.15);
    s.tipMat.emissiveIntensity = done ? 2.0 : (isActive ? 3.2 : 0.9);
  }

  R.checkComplete(t>=studHit(N_STUDS-1));
  R.pose(st,t);
  let glow = 0, glowPos = null;
  for (let i = 0; i < N_STUDS; i++) {
    const d = Math.abs(t - studHit(i));
    if (d < 0.25) { glow = 1 - d / 0.25; glowPos = studTop(i); }
  }
  R.hitGlow.material.opacity = glow * 0.85;
  if (glowPos) R.hitGlow.position.copy(glowPos);
}
function studTop(i) { const b = R.studs[i].base; return V3(b.x, b.y + 0.075, b.z); }


/* ---------------- HUD ---------------- */
const dom = {
  tc: $('tc'), camstat: $('camstat'), cam2stat: $('cam2stat'), feed: $('feed'), live: $('live'),
  feedmeta: $('feedmeta'), boxes: $('boxes'),
  cardCam1: $('cardCam1'), cardCam2: $('cardCam2'), cardData: $('cardData'), cardFix: $('cardFix'),
  sop: $('sop'), ptCount: $('ptCount'), end: $('end'), fade: $('fadeout'),
  passBadge: $('passBadge'),
  agent: $('agent'), agLines: $('agLines'),
  rows: [...document.querySelectorAll('.row')],
};
const op = (el, o) => { if (el) el.style.opacity = o.toFixed(3); };
const BASE_SEC = 18 * 3600 + 4 * 60 + 12;
dom.cardCam2.style.left = '27%';
dom.cardFix.style.left = '27%';

const AGENT_LINES = [
  { t: 65.8, html: '&gt; SAM3 自动标注 · 241 帧' },
  { t: 67.5, html: '&gt; 单类 TOOL · YOLOX-Tiny 416' },
  { t: 69.0, html: '&gt; train 193 / val 48 / test 62' },
  { t: 72.0, html: '<span class="ok">✓ 数据集就绪</span>' },
];
let agentShown = -1;
function updateAgent(t) {
  const on = smooth(64.5, 65.0, t) * (1 - smooth(79.3, 80.0, t));
  op(dom.agent, on);
  if (on <= 0) return;
  let n = 0;
  for (const l of AGENT_LINES) if (t >= l.t) n++;
  if (n !== agentShown) {
    agentShown = n;
    dom.agLines.innerHTML = AGENT_LINES.slice(0, n).map((l) => `<div>${l.html}</div>`).join('');
  }
}

const _v = new THREE.Vector3();
function project(v) {
  _v.copy(v).project(camera);
  return [(_v.x * 0.5 + 0.5) * W, (-_v.y * 0.5 + 0.5) * H];
}
function makeBox(label, cls = '') {
  const el = document.createElement('div');
  el.className = 'box ' + cls;
  el.innerHTML = `<span class="tag">${label}</span>`;
  dom.boxes.appendChild(el);
  return el;
}
function placeBox(el, min, max, pad = 5) {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (let i = 0; i < 8; i++) {
    const v = V3(i & 1 ? max.x : min.x, i & 2 ? max.y : min.y, i & 4 ? max.z : min.z);
    const [sx, sy] = project(v);
    x0 = Math.min(x0, sx); x1 = Math.max(x1, sx);
    y0 = Math.min(y0, sy); y1 = Math.max(y1, sy);
  }
  x0 = clamp(x0 - pad, 0, W); x1 = clamp(x1 + pad, 0, W);
  y0 = clamp(y0 - pad - 22, 0, H); y1 = clamp(y1 + pad, 0, H);
  el.style.transform = `translate3d(${x0.toFixed(1)}px,${y0.toFixed(1)}px,0)`;
  el.style.width = `${Math.max(24, x1 - x0).toFixed(1)}px`;
  el.style.height = `${Math.max(24, y1 - y0).toFixed(1)}px`;
}
const toolBox = makeBox('TOOL <b>0.96</b>', 'solid');
const knobBox = makeBox('旋钮 ≠ 红灯', 'amber');
const ledBox = makeBox('LED <b>ON</b>', 'pass');

const chips = [];
for (let i = 0; i < N_STUDS; i++) {
  const el = document.createElement('div');
  el.className = 'pt';
  el.innerHTML = `P0${i + 1} <b>PASS</b>`;
  dom.boxes.appendChild(el);
  chips.push(el);
}
const ledTag = document.createElement('div');
ledTag.className = 'ledtag';
ledTag.innerHTML = 'RED LED · OFF';
dom.boxes.appendChild(ledTag);

function segFeed(t) { const s = segAt(t); return s.feed || null; }

function updateHUD(t) {
  const sec = BASE_SEC + Math.floor(t);
  const hh = String(Math.floor(sec / 3600)).padStart(2, '0');
  const mm = String(Math.floor((sec % 3600) / 60)).padStart(2, '0');
  const ss = String(sec % 60).padStart(2, '0');
  dom.tc.textContent = `${hh}:${mm}:${ss}`;

  const cam2on = t > T_CAM2_ON - 0.2;
  dom.camstat.innerHTML = 'CAM 01 · <b>ONLINE</b>';
  dom.cam2stat.innerHTML = cam2on ? 'CAM 02 · <b>ONLINE</b>' : 'CAM 02 · <b style="color:#ff8b84">OFFLINE</b>';

  const feed = segFeed(t);
  op(dom.feed, feed ? 0.92 : 0);
  op(dom.live, feed ? 1 : 0);
  if (feed === 'cam1') {
    dom.live.innerHTML = '<i></i>LIVE · CAM 01 俯拍';
    dom.feedmeta.innerHTML = '1920 × 1080<br>30 FPS · H.265';
  } else if (feed === 'cam2') {
    dom.live.innerHTML = '<i></i>LIVE · CAM 02 左侧';
    dom.feedmeta.innerHTML = '1920 × 1080<br>30 FPS · H.265';
  }

  op(dom.cardCam1, smooth(12.2, 12.5, t) * (1 - smooth(25.4, 25.8, t)));
  op(dom.cardCam2, smooth(34.0, 34.3, t) * (1 - smooth(43.6, 44.0, t)));
  op(dom.cardData, smooth(65.5, 65.8, t) * (1 - smooth(74.1, 74.5, t)));
  op(dom.cardFix, smooth(80.0, 80.3, t) * (1 - smooth(95.0, 95.5, t)));

  updateAgent(t);

  op(dom.sop, t > 94.0 && t < 114.0 ? 1 : 0);
  let hit = 0;
  for (let i = 0; i < N_STUDS; i++) {
    const done = t >= studHit(i) || (i === 0 && t >= 37.5 && t < 39.5);
    if (done) hit = Math.max(hit, i + 1);
    const row = dom.rows[i];
    if (row) {
      row.classList.toggle('done', done);
      row.classList.toggle('wait', !done && t > 94.0);
      row.children[2].textContent = done ? '✓ 通过' : '待检';
      row.children[3].textContent = done ? '0.8s' : '—';
    }
    const chip = chips[i];
    const a = studHit(i), b = a + 1.6;
    if (t < a || t > b) { chip.style.opacity = 0; continue; }
    const p = studTop(i);
    const [sx, sy] = project(p);
    chip.style.transform = `translate3d(${(sx-73).toFixed(1)}px,${(sy + 7).toFixed(1)}px,0) translate(-100%,0)`;
    chip.style.opacity = Math.min(smooth(a, a + 0.15, t), 1 - smooth(b - 0.3, b, t)).toFixed(3);
  }
  dom.ptCount.textContent = `${String(hit).padStart(2, '0')} / 0${N_STUDS}`;

  const pb = smooth(106.2, 106.8, t) * (1 - smooth(113.4, 114.2, t));
  op(dom.passBadge, pb);
  dom.passBadge.style.transform = `translate(-50%,-50%) scale(${(0.9 + 0.1 * smooth(106.2, 107.1, t)).toFixed(3)})`;

  const st = toolState(t);
  const showTool = feed && t > 33 && t < 114;
  op(toolBox, showTool ? 1 : 0);
  if (showTool) {
    const top=R.tool.localToWorld(V3(0,.295,0));
    placeBox(toolBox,
      V3(st.pos.x-.043,st.pos.y+.003,Math.min(top.z,st.pos.z)-.036),
      V3(st.pos.x+.043,top.y+.016,Math.max(top.z,st.pos.z)+.036));
  }
  const fixOn = t > 80.5 && t < 95.5;
  op(knobBox, fixOn ? 1 - smooth(89.0, 89.4, t) : 0);
  if (fixOn) {
    const capP = R.tool.localToWorld(new THREE.Vector3(0, 0.292, 0));
    placeBox(knobBox,
      V3(capP.x - 0.03, capP.y - 0.03, capP.z - 0.03),
      V3(capP.x + 0.03, capP.y + 0.03, capP.z + 0.03));
  }
  const ledP = R.toolLed.getWorldPosition(new THREE.Vector3());
  const ledShow = (fixOn && t > 89.4) || (ledOn(t) && t > 33 && t < 44);
  op(ledBox, ledShow ? 1 : 0);
  if (ledShow) {
    placeBox(ledBox, V3(ledP.x - 0.02, ledP.y - 0.02, ledP.z - 0.02), V3(ledP.x + 0.02, ledP.y + 0.02, ledP.z + 0.02), 6);
  }
  const tagOn = feed === 'cam2' && t > 34 && t < 114;
  if (tagOn) {
    const [sx, sy] = project(ledP);
    const left=clamp(sx-89,180,W-120);
    ledTag.style.transform = `translate3d(${left.toFixed(1)}px,${sy.toFixed(1)}px,0) translate(-100%,-50%)`;
    ledTag.style.opacity = ledOn(t) ? 1 : 0.45;
    ledTag.innerHTML = ledOn(t) ? 'RED LED <b>ON</b>' : 'RED LED · OFF';
  } else ledTag.style.opacity = 0;

  op(dom.end, smooth(132.0, 133.0, t));
  op(dom.fade, smooth(135.2, 136.4, t));
}

/* ---------------- frame ---------------- */
function renderFrame(t) {
  t = clamp(t, 0, DUR);
  applyWorld(t);
  applyCamera(t);
  updateHUD(t);
  renderer.render(scene, camera);
}
// Movie capture harness: keep exact approved cameras and simulation; lens acts as a selectable feed.
window.captureEP06 = function(id, t, viewTime, partOnly=false) {
  applyWorld(t,viewTime);applyCamera(viewTime);
  const workerVisibility=R.worker.visible,toolVisibility=R.tool.visible;
  if(partOnly){R.tool.visible=false;R.worker.visible=false;}
  renderer.render(scene,camera);
  R.worker.visible=workerVisibility;R.tool.visible=toolVisibility;
  const planeNormal=V3(0,1,0).transformDirection(R.part.matrixWorld);
  const normalError=Math.max(...R.studs.map(s=>V3(0,1,0).transformDirection(s.group.matrixWorld).angleTo(planeNormal)))*180/Math.PI;
  if(normalError>1e-4)throw Error('Rigid stud is not perpendicular to plate: '+normalError);
  const screen=(v)=>{const [px,py]=project(v);return [Math.round((px-180)*1e4)/1e4,Math.round(py*1e4)/1e4];};
  const fit=window.__exportCanvas||(window.__exportCanvas=document.createElement('canvas'));
  if(fit.width!==1080||fit.height!==1080)fit.width=fit.height=1080;
  fit.getContext('2d',{alpha:false}).drawImage(renderer.domElement,180,0,1080,1080,0,0,1080,1080);
  return {id,t,viewTime,partOnly,rigidStuds:true,axisErrorDegrees:normalError,pin:R.studs.map(s=>screen(s.base)),
   tip:R.studs.map(s=>screen(s.tip.getWorldPosition(V3()))),
   lamp:screen(R.toolLed.getWorldPosition(V3())), lower:screen(R.tool.localToWorld(V3(0,.014,0))),
   upper:screen(R.tool.localToWorld(V3(0,.295,0))),led:ledOn(t),
   jpg:fit.toDataURL('image/jpeg',.947).split(',')[1]};
};
window.renderFrame = renderFrame;
window.__ready = false;

const params = new URLSearchParams(location.search);

// Match the original 4:3 recording frame at any screen size. The canvas stays
// at native resolution; labels are transformed with the same stage.
function fit() {
  const scale=Math.min(window.innerWidth/W,window.innerHeight/H);
  $('stage').style.transform='scale('+scale+')';
}
addEventListener('resize',fit);
fit();
(async () => {
  try { await document.fonts.ready; } catch (e) {}
  renderFrame(params.has('t') ? (parseFloat(params.get('t')) || 0) : 0);
  window.__ready = true;
  if(params.has('inspect')){
    const {inspect}=await import('./inspect.js');
    inspect(R,renderer,params);
    return;
  }
  if (params.has('play')) {
    const t0 = performance.now();
    const loop = () => {
      const t = ((performance.now() - t0) / 1000) % DUR;
      renderFrame(t);
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
})();
