import * as THREE from 'three';
import { buildScene, PALETTE } from './scene.js';

const W = 1440, H = 1080, DUR = 136.4;
const $ = (id) => document.getElementById(id);

/* ---------------- renderer ---------------- */
const renderer = new THREE.WebGLRenderer({ canvas: $('gl'), antialias: true, preserveDrawingBuffer: true, alpha: false });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.10;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const R = buildScene();
const { scene, camera } = R;
const N_STUDS = R.studs.length;

/* ---------------- math ---------------- */
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const X_AXIS = new THREE.Vector3(1, 0, 0);

/* ---------------- timeline ---------------- */
const T_CAM2_MOVE = 26.0, T_CAM2_ON = 34.0;
const ST_T0 = 98.0, ST_DUR = 2.5;
const SEQ_END = ST_T0 + N_STUDS * ST_DUR;   // 108.0
const HOME = V3(0.0, 0.90, 0.72);
const HOME_THETA = 0.18;
const workerBase = V3(-0.16, 0, 0.82);
const studHit = (i) => ST_T0 + i * ST_DUR + 0.62;

/* ---------------- camera ---------------- */
const SEGS = [
  { t0: 0, t1: 12, p: [2.90, 2.40, 3.40], q: [0.10, 1.00, 0.30], f: 40 },
  { t0: 12, t1: 26, p: [0.15, 3.45, 0.20], q: [0.10, 0.90, 0.35], f: 52, up: [0, 0, -1], feed: 'cam1' },
  { t0: 26, t1: 34, p: [2.60, 2.00, 3.00], q: [-1.80, 1.35, 0.30], f: 40 },
  { t0: 34, t1: 44, p: [-3.65, 1.87, 0.75], q: [-0.95, 1.02, 0.55], f: 22, feed: 'cam2' },
  { t0: 44, t1: 55, p: [-3.65, 1.87, 0.75], q: [-0.30, 1.05, 0.35], f: 26, feed: 'cam2' },
  { t0: 55, t1: 65, p: [-3.65, 1.87, 0.75], q: [0.00, 1.02, 0.30], f: 30, feed: 'cam2' },
  { t0: 65, t1: 80, p: [2.30, 2.50, 3.00], q: [0.00, 1.00, 0.30], f: 40 },
  { t0: 80, t1: 96, p: [-3.65, 1.87, 0.75], q: [-0.95, 1.05, 0.55], f: 22, feed: 'cam2' },
  { t0: 96, t1: 114, p: [-3.65, 1.87, 0.75], q: [0.00, 1.02, 0.30], f: 30, feed: 'cam2' },
  { t0: 114, t1: 119, p: [2.40, 2.60, 3.20], q: [0.00, 1.00, 0.30], f: 40 },
  { t0: 119, t1: 132, p: [2.90, 2.20, 3.60], q: [0.00, 1.05, 0.30], f: 40 },
  { t0: 132, t1: 136.4, p: [3.20, 2.40, 3.90], q: [0.00, 1.05, 0.30], f: 40 },
];
function segAt(t) {
  for (const s of SEGS) if (t >= s.t0 && t < s.t1) return s;
  return SEGS[SEGS.length - 1];
}
function applyCamera(t) {
  const s = segAt(t);
  camera.up.set(...(s.up || [0, 1, 0]));
  camera.position.set(s.p[0], s.p[1], s.p[2]);
  camera.lookAt(V3(s.q[0], s.q[1], s.q[2]));
  camera.fov = s.f;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
}

/* ---------------- tool state ---------------- */
function pressState(i, u) {
  const b = R.studs[i].base;
  let theta = 0, lift = 0;
  if (u < 0.14) lift = 0.11 * (1 - smooth(0, 0.14, u));
  else if (u < 0.62) theta = 0.36 * smooth(0.14, 0.34, u) * (1 - smooth(0.46, 0.62, u));
  else if (u < 0.78) lift = 0.07 * smooth(0.62, 0.78, u);
  else lift = 0.07;
  return { i, theta, lift, pos: V3(b.x, b.y + lift, b.z) };
}
function homeState() { return { i: -1, theta: HOME_THETA, lift: 0, pos: HOME.clone() }; }
function mixState(a, b, k) {
  return { i: k < 0.5 ? a.i : b.i, theta: lerp(a.theta, b.theta, k), lift: lerp(a.lift, b.lift, k), pos: a.pos.clone().lerp(b.pos, k) };
}
function seqState(t) {
  const n = clamp((t - ST_T0) / ST_DUR, 0, N_STUDS - 1e-6);
  const i = Math.floor(n), u = n - i;
  const b = R.studs[i].base;
  let theta = 0, lift = 0;
  const pos = V3(b.x, b.y, b.z);
  if (u < 0.14) lift = 0.11 * (1 - smooth(0, 0.14, u));
  else if (u < 0.62) theta = 0.36 * smooth(0.14, 0.34, u) * (1 - smooth(0.46, 0.62, u));
  else if (u < 0.78) lift = 0.07 * smooth(0.62, 0.78, u);
  else if (i < N_STUDS - 1) {
    const nb = R.studs[i + 1].base;
    const p = smooth(0.78, 1.0, u);
    pos.x = lerp(b.x, nb.x, p);
    pos.z = lerp(b.z, nb.z, p);
    lift = 0.07 + 0.028 * Math.sin(Math.PI * p);
  } else lift = 0.07;
  pos.y = b.y + lift;
  return { i, theta, lift, pos };
}
function toolState(t) {
  if (t < 34.0) return homeState();
  if (t < 35.5) return mixState(homeState(), pressState(0, 0), smooth(34.0, 35.5, t));
  if (t < 37.5) return pressState(0, 0.62 * smooth(35.5, 37.5, t));
  if (t < 39.5) return pressState(0, 0.62);
  if (t < 41.0) return mixState(pressState(0, 0.62), homeState(), smooth(39.5, 41.0, t));
  if (t < 79.5) return homeState();
  if (t < 80.5) return mixState(homeState(), pressState(0, 0.5), smooth(79.5, 80.5, t));
  if (t < 95.0) return pressState(0, 0.5);
  if (t < 96.0) return mixState(pressState(0, 0.5), pressState(0, 0), smooth(95.0, 96.0, t));
  if (t <= SEQ_END) return seqState(t);
  if (t < SEQ_END + 1.3) return mixState(seqState(SEQ_END), homeState(), smooth(SEQ_END, SEQ_END + 1.3, t));
  return homeState();
}
function gripWorld(s) { return V3(0, 0.245, 0).applyAxisAngle(X_AXIS, s.theta).add(s.pos); }
function ledOn(t) {
  if (t >= 37.5 && t < 39.2) return true;
  if (t >= 88.0 && t < 90.0) return true;
  for (let i = 0; i < N_STUDS; i++) {
    const h = studHit(i);
    if (t >= h && t < h + 0.85) return true;
  }
  return false;
}

/* ---------------- worker ---------------- */
function workerX(t) {
  const base = workerBase.x;
  const t0 = R.studs[0].base.x - 0.10;
  if (t < 33.0) return base;
  if (t < 34.0) return lerp(base, t0, smooth(33.0, 34.0, t));
  if (t < 41.0) return t0;
  if (t < 42.2) return lerp(t0, base, smooth(41.0, 42.2, t));
  if (t < 79.0) return base;
  if (t < 80.0) return lerp(base, t0, smooth(79.0, 80.0, t));
  if (t < 96.0) return t0;
  if (t <= SEQ_END) {
    const n = clamp((t - ST_T0) / ST_DUR, 0, N_STUDS - 1e-6);
    const i = Math.floor(n), u = n - i;
    const cur = R.studs[i].base.x - 0.10;
    if (u < 0.78 || i === N_STUDS - 1) return cur;
    const nxt = R.studs[i + 1].base.x - 0.10;
    return lerp(cur, nxt, smooth(0.78, 1.08, u));
  }
  return lerp(R.studs[N_STUDS - 1].base.x - 0.10, base, smooth(SEQ_END, SEQ_END + 1.6, t));
}
function handTarget(t) {
  if (t >= 33.5 && t <= 42.0) return gripWorld(toolState(t));
  if (t >= 79.5 && t <= 96.0) return gripWorld(toolState(t));
  if (t >= 95.5 && t <= SEQ_END + 1.6) return gripWorld(toolState(t));
  return gripWorld(homeState());
}

/* ---------------- scene setup ---------------- */
R.part.visible = true;
R.part.position.y = 0.90;
R.fixture.visible = true;
R.fixture.scale.set(1, 1, 1);
for (const c of R.clamps) c.arm.rotation.z = 0;
R.worker.visible = true;
R.worker.position.copy(workerBase);
R.armR.glove.scale.set(0.88, 0.70, 0.96);
R.armL.glove.scale.set(0.88, 0.70, 0.96);
R.tool.visible = true;
R.fixtureGhost.visible = false;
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
function applyWorld(t) {
  R.hemi.intensity = 0.62;
  R.key.intensity = 3.20;
  R.rim.intensity = 2.10;
  R.warm.intensity = 5.20;
  R.fillBack.intensity = 9.0;
  R.fillLeft.intensity = 4.1;
  R.deskLight.intensity = 3.2;
  R.monLight.intensity = 1.7;
  R.camSpot.intensity = 5.0;
  R.inspect.intensity = 0;
  R.closeLight.intensity = 0;

  const feed = segFeed(t);
  R.camG.visible = feed !== 'cam1';
  R.cam2.visible = feed !== 'cam2';
  R.cam2Stand.visible = feed !== 'cam2';
  R.cam2Frustum.visible = feed !== 'cam2';
  R.rig.visible = feed !== 'cam2';
  R.desk.visible = feed !== 'cam2';

  const k = smooth(T_CAM2_MOVE, T_CAM2_ON, t);
  const cx = lerp(-1.25, -3.55, k);
  const cy = lerp(1.10, 1.85, k);
  const cz = lerp(0.95, 0.55, k);
  R.cam2.position.set(cx, cy, cz);
  R.cam2Stand.position.set(cx, 0, cz);
  R.cam2.lookAt(0.15, 0.95, 0.35);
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
    s.group.rotation.x = isActive ? st.theta : 0;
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

  const wx = workerX(t);
  R.worker.position.set(wx, 0, workerBase.z);
  const root = V3(wx, 0, workerBase.z);
  const shR = root.clone().add(V3(0.205, 1.4, 0));
  const shL = root.clone().add(V3(-0.205, 1.4, 0));
  const hr = handTarget(t);
  const hl = root.clone().add(V3(-0.10, 0.96, -0.22));
  solveArm(R.armR, shR.clone().sub(root), hr.clone().sub(root), shR.clone().sub(root).add(V3(0.34, -0.22, 0.14)));
  solveArm(R.armL, shL.clone().sub(root), hl.clone().sub(root), shL.clone().sub(root).add(V3(-0.38, -0.06, 0.14)));

  let glow = 0, glowPos = null;
  for (let i = 0; i < N_STUDS; i++) {
    const d = Math.abs(t - studHit(i));
    if (d < 0.25) { glow = 1 - d / 0.25; glowPos = studTop(i); }
  }
  R.hitGlow.material.opacity = glow * 0.85;
  if (glowPos) R.hitGlow.position.copy(glowPos);
}
function studTop(i) { const b = R.studs[i].base; return V3(b.x, b.y + 0.075, b.z); }

/* arm IK */
const UP = V3(0, 1, 0);
const _dir = new THREE.Vector3(), _perp = new THREE.Vector3();
function solveArm(arm, shoulder, target, hint) {
  const toT = target.clone().sub(shoulder);
  let dist = toT.length();
  if (dist < 1e-4) dist = 1e-4;
  const L1 = arm.L1, L2 = arm.L2;
  const reach = Math.min(dist, (L1 + L2) * 0.995);
  const dir = toT.clone().normalize();
  const cosA = clamp((L1 * L1 + reach * reach - L2 * L2) / (2 * L1 * reach), -1, 1);
  const sinA = Math.sqrt(1 - cosA * cosA);
  _perp.copy(hint).sub(shoulder).projectOnPlane(dir);
  if (_perp.lengthSq() < 1e-6) _perp.copy(V3(0, 1, 0)).projectOnPlane(dir);
  _perp.normalize();
  const elbow = shoulder.clone().addScaledVector(dir, L1 * cosA).addScaledVector(_perp, L1 * sinA);
  const handPos = shoulder.clone().addScaledVector(dir, reach);
  placeSeg(arm.upper, shoulder, elbow);
  placeSeg(arm.fore, elbow, handPos);
  arm.elbow.position.copy(elbow);
  arm.glove.position.copy(handPos);
  arm.hand.copy(handPos);
}
function placeSeg(mesh, a, b) {
  _dir.copy(b).sub(a);
  const len = Math.max(1e-4, _dir.length());
  mesh.position.copy(a).addScaledVector(_dir, 0.5);
  mesh.quaternion.setFromUnitVectors(UP, _dir.clone().normalize());
  mesh.scale.set(1, len, 1);
}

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
    chip.style.transform = `translate3d(${sx.toFixed(1)}px,${(sy - 12).toFixed(1)}px,0) translate(-50%,-100%)`;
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
    placeBox(toolBox,
      V3(st.pos.x - 0.06, st.pos.y - 0.015, st.pos.z - 0.06),
      V3(st.pos.x + 0.06, st.pos.y + 0.31, st.pos.z + 0.06));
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
    ledTag.style.transform = `translate3d(${sx.toFixed(1)}px,${(sy - 14).toFixed(1)}px,0) translate(-50%,-100%)`;
    ledTag.style.opacity = ledOn(t) ? 1 : 0.45;
    ledTag.innerHTML = ledOn(t) ? 'RED LED <b>ON</b>' : 'RED LED · OFF';
  } else ledTag.style.opacity = 0;

  op(dom.end, smooth(132.0, 133.0, t));
  op(dom.fade, smooth(135.2, 136.4, t));
}

/* ---------------- frame ---------------- */
function renderFrame(t) {
  t = clamp(t, 0, DUR);
  applyCamera(t);
  applyWorld(t);
  updateHUD(t);
  renderer.render(scene, camera);
}
window.renderFrame = renderFrame;
window.__ready = false;

const params = new URLSearchParams(location.search);
(async () => {
  try { await document.fonts.ready; } catch (e) {}
  renderFrame(params.has('t') ? (parseFloat(params.get('t')) || 0) : 0);
  window.__ready = true;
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
