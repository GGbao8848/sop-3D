import * as THREE from 'three';

export const PALETTE = {
  cyan: 0x3fe0ff,
  green: 0x46e6a8,
  amber: 0xffb547,
  red: 0xff5f56,
  bench: 0x2b5f47,
};

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

function std(color, opt = {}) {
  return new THREE.MeshStandardMaterial({ color, roughness: 0.6, metalness: 0.1, ...opt });
}

function box(w, h, d, mat, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

function cyl(rt, rb, h, mat, seg = 24) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

function makeEnvTexture() {
  const c = document.createElement('canvas');
  c.width = 1024; c.height = 512;
  const g = c.getContext('2d');
  const grd = g.createLinearGradient(0, 0, 0, 512);
  grd.addColorStop(0.0, '#0d2433');
  grd.addColorStop(0.38, '#0a1620');
  grd.addColorStop(0.55, '#12242e');
  grd.addColorStop(0.62, '#060b10');
  grd.addColorStop(1.0, '#020406');
  g.fillStyle = grd; g.fillRect(0, 0, 1024, 512);
  const panels = [
    [180, 90, 220, 70, 'rgba(120,205,255,.55)'],
    [690, 120, 180, 55, 'rgba(255,190,120,.30)'],
    [430, 300, 300, 40, 'rgba(70,150,190,.22)'],
  ];
  for (const [x, y, w, h, col] of panels) {
    const rg = g.createRadialGradient(x + w / 2, y + h / 2, 0, x + w / 2, y + h / 2, w * 0.8);
    rg.addColorStop(0, col); rg.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = rg; g.fillRect(x - w, y - h, w * 3, h * 3);
  }
  const t = new THREE.CanvasTexture(c);
  t.mapping = THREE.EquirectangularReflectionMapping;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function makeGlowTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d');
  const rg = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  rg.addColorStop(0, 'rgba(255,255,255,1)');
  rg.addColorStop(0.32, 'rgba(255,255,255,.5)');
  rg.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = rg; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function screenTexture(rows) {
  const c = document.createElement('canvas');
  c.width = 640; c.height = 360;
  const g = c.getContext('2d');
  g.fillStyle = '#041019'; g.fillRect(0, 0, 640, 360);
  g.strokeStyle = 'rgba(63,224,255,.25)'; g.lineWidth = 2;
  g.strokeRect(10, 10, 620, 340);
  g.fillStyle = '#3fe0ff'; g.font = 'bold 24px "Microsoft YaHei UI", sans-serif';
  g.fillText('SOP 作业指导', 34, 62);
  g.font = '18px "Microsoft YaHei UI", sans-serif';
  g.fillStyle = '#6f93a8'; g.fillText('工位 01 · 焊柱掰检', 34, 92);
  g.strokeStyle = 'rgba(120,170,195,.25)';
  g.beginPath(); g.moveTo(34, 112); g.lineTo(606, 112); g.stroke();
  rows.forEach((r, i) => {
    const y = 152 + i * 46;
    g.fillStyle = r.ok ? '#46e6a8' : '#ffb547';
    g.font = 'bold 20px "Microsoft YaHei UI", sans-serif';
    g.fillText(r.ok ? '✓' : '○', 36, y);
    g.fillStyle = '#cfe6f2';
    g.font = '21px "Microsoft YaHei UI", sans-serif';
    g.fillText(r.name, 74, y);
    g.fillStyle = '#5f8193';
    g.font = '16px "Bahnschrift", monospace';
    g.textAlign = 'right';
    g.fillText(r.ok ? 'PASS' : 'WAIT', 600, y);
    g.textAlign = 'left';
  });
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

function labelTexture(text) {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 96;
  const g = c.getContext('2d');
  g.fillStyle = '#d9dee3'; g.fillRect(0, 0, 256, 96);
  g.fillStyle = '#3a424a'; g.font = 'bold 34px Bahnschrift, sans-serif';
  g.fillText(text, 18, 60);
  g.fillStyle = '#3fe0ff'; g.fillRect(18, 70, 54, 4);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export function buildScene() {
  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0x05080b, 5.5, 15);
  scene.environment = makeEnvTexture();
  scene.environmentIntensity = 0.72;

  const camera = new THREE.PerspectiveCamera(36, 1440 / 1080, 0.05, 60);
  camera.position.set(0.5, 2.0, 0.6);

  const glowTex = makeGlowTexture();

  /* ---------------- materials ---------------- */
  const M = {
    bench: std(PALETTE.bench, { roughness: 0.78, metalness: 0.05 }),
    benchEdge: std(0x223a30, { roughness: 0.8 }),
    alu: std(0xaab6c1, { roughness: 0.35, metalness: 0.9 }),
    aluDark: std(0x5c6873, { roughness: 0.5, metalness: 0.8 }),
    steel: std(0xb2bac2, { roughness: 0.34, metalness: 0.95 }),
    part: std(0x4e5862, { roughness: 0.66, metalness: 0.45, envMapIntensity: 0.45 }),
    partDark: std(0x39424b, { roughness: 0.55, metalness: 0.8 }),
    body: std(0x10161c, { roughness: 0.55, metalness: 0.2 }),
    rubber: std(0x0d1114, { roughness: 0.92 }),
    shell: std(0xb9c3cb, { roughness: 0.52, metalness: 0.2 }),
    glass: new THREE.MeshPhysicalMaterial({ color: 0x04080d, roughness: 0.06, metalness: 0.4, clearcoat: 1 }),
    white: std(0xe8eef2, { roughness: 0.6 }),
    blueBin: std(0x1d5a92, { roughness: 0.7 }),
    carton: std(0x8a6b48, { roughness: 0.95 }),
    uniform: std(0x2a4f8a, { roughness: 0.86 }),
    uniformDark: std(0x1b3459, { roughness: 0.9 }),
    glove: std(0xe9eef3, { roughness: 0.85 }),
    skin: std(0xb98968, { roughness: 0.75 }),
    cap: std(0x16233a, { roughness: 0.85 }),
    fixture: std(0x2d353d, { roughness: 0.46, metalness: 0.7 }),
    fixtureAccent: std(0x8a5a24, { roughness: 0.6, metalness: 0.25 }),
    floor: std(0x0a0f14, { roughness: 0.95, metalness: 0 }),
    shelf: std(0x161d23, { roughness: 0.85, metalness: 0.15 }),
    desk: std(0x2b333b, { roughness: 0.7, metalness: 0.15 }),
  };

  const emissive = (color, intensity = 2) => new THREE.MeshStandardMaterial({
    color: 0x111111, emissive: color, emissiveIntensity: intensity, roughness: 0.4, metalness: 0.1,
  });

  const ledMat = emissive(0x2f6f86, 0.25);
  const camLedMat = emissive(0x2f6f86, 0.25);

  /* ---------------- room ---------------- */
  const room = new THREE.Group();
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(26, 26), M.floor);
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  room.add(floor);

  const grid = new THREE.GridHelper(20, 40, 0x1b3a4a, 0x0e1a22);
  grid.position.y = 0.004;
  grid.material.transparent = true;
  grid.material.opacity = 0.5;
  grid.material.depthWrite = false;
  room.add(grid);

  const hz = document.createElement('canvas');
  hz.width = 512; hz.height = 64;
  const hg = hz.getContext('2d');
  hg.fillStyle = '#171a1c'; hg.fillRect(0, 0, 512, 64);
  hg.strokeStyle = '#9a7a1e'; hg.lineWidth = 14;
  for (let x = -64; x < 576; x += 36) {
    hg.beginPath(); hg.moveTo(x, 64); hg.lineTo(x + 64, 0); hg.stroke();
  }
  const hzTex = new THREE.CanvasTexture(hz);
  hzTex.colorSpace = THREE.SRGBColorSpace;
  hzTex.wrapS = THREE.RepeatWrapping; hzTex.repeat.x = 4;
  const hzMat = new THREE.MeshStandardMaterial({ map: hzTex, roughness: 0.9, transparent: true, opacity: 0.55 });
  const hazard = new THREE.Mesh(new THREE.PlaneGeometry(7.5, 0.16), hzMat);
  hazard.rotation.x = -Math.PI / 2;
  hazard.position.set(0, 0.006, 2.15);
  room.add(hazard);

  const wall = new THREE.Mesh(new THREE.PlaneGeometry(18, 6), std(0x0c141b, { roughness: 0.95 }));
  wall.position.set(0, 3, -3.1);
  wall.receiveShadow = true;
  room.add(wall);
  for (let i = -4; i <= 4; i++) {
    room.add(box(0.05, 4.4, 0.06, M.aluDark, i * 1.7, 2.2, -3.04));
  }
  scene.add(room);

  /* ---------------- workbench ---------------- */
  const bench = new THREE.Group();
  bench.add(box(3.0, 0.075, 1.7, M.bench, 0, 0.8225, 0));
  bench.add(box(3.0, 0.012, 1.7, M.benchEdge, 0, 0.786, 0));
  const legPos = [[-1.47, -0.79], [1.47, -0.79], [-1.47, 0.79], [1.47, 0.79]];
  for (const [x, z] of legPos) {
    bench.add(box(0.055, 0.76, 0.055, M.alu, x, 0.38, z));
    bench.add(box(0.012, 0.7, 0.057, M.aluDark, x + 0.021, 0.38, z));
    bench.add(box(0.057, 0.7, 0.012, M.aluDark, x, 0.38, z + 0.021));
  }
  bench.add(box(2.82, 0.03, 1.5, M.shelf, 0, 0.23, 0));
  bench.add(box(2.9, 0.045, 0.045, M.alu, 0, 0.72, -0.79));
  bench.add(box(2.9, 0.045, 0.045, M.alu, 0, 0.72, 0.79));
  bench.add(box(0.045, 0.045, 1.6, M.alu, -1.47, 0.72, 0));
  bench.add(box(0.045, 0.045, 1.6, M.alu, 1.47, 0.72, 0));
  bench.add(box(3.0, 0.16, 0.02, M.aluDark, 0, 0.92, -0.84));
  scene.add(bench);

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
  camG.position.set(0.15, 2.27, -0.12);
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
  namePlate.position.set(0, 0.058, 0.02);
  namePlate.rotation.x = -Math.PI / 2;
  camG.add(namePlate);
  camG.lookAt(0.15, 0.85, 0.78);
  rig.add(camG);
  scene.add(rig);

  /* ---------------- CAM 02: left-side LED camera ---------------- */
  const cam2 = new THREE.Group();
  cam2.position.set(-3.55, 1.85, 0.55);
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
  cam2Plate.position.set(0, 0.052, 0.015);
  cam2Plate.rotation.x = -Math.PI / 2;
  cam2.add(cam2Plate);
  cam2.lookAt(0.15, 0.95, 0.35);
  scene.add(cam2);

  const cam2Stand = new THREE.Group();
  cam2Stand.position.set(-3.55, 0, 0.55);
  const cam2Pole = cyl(0.012, 0.014, 1.75, M.alu, 12);
  cam2Pole.position.y = 0.875;
  cam2Stand.add(cam2Pole);
  const cam2Base = cyl(0.10, 0.12, 0.022, M.aluDark, 24);
  cam2Base.position.y = 0.011;
  cam2Stand.add(cam2Base);
  for (let i = 0; i < 3; i++) {
    const a = i * Math.PI * 2 / 3 + 0.4;
    const leg = cyl(0.008, 0.010, 0.52, M.aluDark, 8);
    leg.position.set(Math.cos(a) * 0.15, 0.26, Math.sin(a) * 0.15);
    leg.rotation.z = Math.cos(a) * 0.32;
    leg.rotation.x = -Math.sin(a) * 0.32;
    cam2Stand.add(leg);
  }
  const cam2Mount = box(0.07, 0.05, 0.07, M.aluDark, 0, 1.77, 0);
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

  /* ---------------- control desk (separate) ---------------- */
  const desk = new THREE.Group();
  desk.position.set(-2.30, 0, -0.10);
  desk.add(box(1.18, 0.055, 0.72, M.desk, 0, 0.7525, 0));
  desk.add(box(1.16, 0.02, 0.7, M.shelf, 0, 0.72, 0));
  for (const [x, z] of [[-0.55, -0.3], [0.55, -0.3], [-0.55, 0.3], [0.55, 0.3]]) {
    desk.add(box(0.045, 0.725, 0.045, M.alu, x, 0.3625, z));
  }
  desk.add(box(1.08, 0.03, 0.6, M.shelf, 0, 0.22, 0));
  const pc = new THREE.Group();
  pc.add(box(0.2, 0.42, 0.4, M.body, 0, 0.21, 0));
  pc.add(box(0.014, 0.36, 0.012, emissive(PALETTE.cyan, 0.6), 0.094, 0.21, 0.202));
  pc.add(box(0.16, 0.014, 0.012, emissive(PALETTE.cyan, 0.35), 0, 0.39, 0.202));
  const fan = cyl(0.055, 0.055, 0.012, M.rubber, 20);
  fan.rotation.z = Math.PI / 2;
  fan.position.set(0.102, 0.22, 0.05);
  pc.add(fan);
  pc.position.set(-0.36, 0, 0.14);
  desk.add(pc);
  const kb = new THREE.Group();
  kb.add(box(0.36, 0.014, 0.13, M.body, 0, 0.007, 0));
  for (let r = 0; r < 4; r++) {
    kb.add(box(0.33, 0.004, 0.02, M.aluDark, 0, 0.016, -0.042 + r * 0.028));
  }
  kb.position.set(-0.02, 0.782, 0.12);
  desk.add(kb);
  scene.add(desk);

  /* ---------------- monitor ---------------- */
  const mon = new THREE.Group();
  mon.add(box(0.3, 0.02, 0.2, M.body, 0, 0.01, 0));
  const monNeck = box(0.06, 0.2, 0.05, M.body, 0, 0.12, -0.01);
  monNeck.rotation.x = -0.06;
  mon.add(monNeck);
  mon.add(box(0.66, 0.4, 0.022, M.body, 0, 0.41, 0.0));
  const screenTex = screenTexture([
    { name: '型号核对', ok: true },
    { name: '零件放置', ok: true },
    { name: '工具使用', ok: true },
    { name: '步骤比对', ok: false },
  ]);
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.365), new THREE.MeshBasicMaterial({ map: screenTex }));
  screen.position.set(0, 0.41, 0.013);
  mon.add(screen);
  mon.position.set(-2.28, 0.78, -0.34);
  mon.rotation.y = 0.62;
  scene.add(mon);

  /* ---------------- PoE switch (on side desk) ---------------- */
  const sw = new THREE.Group();
  sw.position.set(-2.02, 0.81, 0.16);
  sw.add(box(0.34, 0.062, 0.22, M.body, 0, 0, 0));
  sw.add(box(0.342, 0.006, 0.18, M.aluDark, 0, 0.032, 0.01));
  const swTop = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.05), new THREE.MeshBasicMaterial({ map: labelTexture('PoE SW'), transparent: true }));
  swTop.rotation.x = -Math.PI / 2;
  swTop.position.set(-0.02, 0.0335, 0.0);
  sw.add(swTop);
  const ports = [];
  for (let i = 0; i < 5; i++) {
    sw.add(box(0.03, 0.026, 0.008, M.rubber, -0.12 + i * 0.045, -0.004, 0.113));
    const l = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.005, 0.004), ledMat.clone());
    l.position.set(-0.12 + i * 0.045, 0.024, 0.114);
    sw.add(l);
    ports.push(l);
  }
  const pwrLed = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.012, 0.004), emissive(PALETTE.green, 0.0));
  pwrLed.position.set(0.145, 0.0, 0.113);
  sw.add(pwrLed);
  scene.add(sw);

  /* ---------------- cables ---------------- */
  function cable(points, radius = 0.007, color = 0x0a0d10) {
    const curve = new THREE.CatmullRomCurve3(points.map((p) => V(...p)));
    const geo = new THREE.TubeGeometry(curve, 96, radius, 6, false);
    const mesh = new THREE.Mesh(geo, std(color, { roughness: 0.75, metalness: 0.05 }));
    mesh.castShadow = true;
    return mesh;
  }
  const camCable = cable([
    [-2.02, 0.845, 0.16], [-1.98, 1.0, 0.05], [-1.82, 1.7, -0.55],
    [-1.62, 2.30, -0.79], [-1.52, 2.43, -0.80], [0.0, 2.455, -0.8],
    [0.16, 2.40, -0.45], [0.15, 2.33, -0.20], [0.15, 2.31, -0.19],
  ], 0.0075, 0x14181d);
  camCable.geometry.setDrawRange(0, 0);
  camCable.castShadow = false;
  scene.add(camCable);
  scene.add(cable([[-2.02, 0.81, 0.10], [-2.16, 0.80, -0.05], [-2.28, 0.795, -0.24]], 0.006));

  /* ---------------- props ---------------- */
  const cup = new THREE.Group();
  cup.position.set(-1.86, 0.78, 0.02);
  const cupBody = cyl(0.043, 0.033, 0.11, M.white, 24);
  cupBody.position.y = 0.055;
  cup.add(cupBody);
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.007, 8, 16, Math.PI * 1.2), M.white);
  handle.position.set(-0.045, 0.06, 0);
  handle.rotation.z = 0.4;
  cup.add(handle);
  scene.add(cup);

  const bin = new THREE.Group();
  bin.position.set(-2.62, 0.0, 0.55);
  bin.add(box(0.62, 0.34, 0.46, M.blueBin, 0, 0.17, 0));
  for (let i = 0; i < 3; i++) bin.add(box(0.64, 0.015, 0.48, M.aluDark, 0, 0.08 + i * 0.1, 0));
  bin.add(box(0.62, 0.03, 0.03, M.aluDark, 0, 0.35, 0.22));
  scene.add(bin);

  const carton = new THREE.Group();
  carton.position.set(2.2, 0, -0.2);
  carton.rotation.y = -0.15;
  carton.add(box(0.46, 0.36, 0.4, M.carton, 0, 0.18, 0));
  carton.add(box(0.47, 0.004, 0.06, std(0xb9a179, { roughness: 0.7 }), 0, 0.362, 0));
  scene.add(carton);

  /* ---------------- fixture: 4 corner clamps ---------------- */
  const fixture = new THREE.Group();
  fixture.position.set(0, 0.86, 0.40);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    fixture.add(box(0.16, 0.03, 0.16, M.fixture, sx * 1.00, 0.015, sz * 0.22));
  }
  const clamps = [];
  for (const [sx, z] of [[-1, 0.22], [1, 0.22], [-1, -0.22], [1, -0.22]]) {
    const g = new THREE.Group();
    g.position.set(sx * 1.12, 0, z);
    g.add(box(0.11, 0.03, 0.11, M.fixture, 0, 0.015, 0));
    g.add(box(0.028, 0.14, 0.028, M.steel, 0, 0.09, 0));
    const arm = new THREE.Group();
    arm.position.set(0, 0.16, 0);
    arm.add(box(0.2, 0.03, 0.036, M.steel, -sx * 0.1, 0, 0));
    arm.add(box(0.032, 0.022, 0.05, M.rubber, -sx * 0.19, -0.022, 0));
    arm.add(box(0.05, 0.032, 0.05, M.fixtureAccent, -sx * 0.035, 0.02, 0));
    g.add(arm);
    fixture.add(g);
    clamps.push({ group: g, arm, sx, open: -sx * (Math.PI / 2.6) });
  }
  fixture.visible = false;
  scene.add(fixture);

  const ghostMat = new THREE.LineBasicMaterial({
    color: PALETTE.cyan, transparent: true, opacity: 0.65, depthWrite: false,
  });
  const fixtureGhost = fixture.clone(true);
  const ghostReplace = [];
  fixtureGhost.traverse((o) => {
    if (o.isMesh) {
      const l = new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, 26), ghostMat);
      l.position.copy(o.position);
      l.rotation.copy(o.rotation);
      l.scale.copy(o.scale);
      o.parent.add(l);
      ghostReplace.push(o);
    }
  });
  for (const o of ghostReplace) o.parent.remove(o);
  fixtureGhost.visible = false;
  scene.add(fixtureGhost);

  /* ---------------- part: smaller plate + 4 corner studs ---------------- */
  const part = new THREE.Group();
  part.position.set(0, 0.90, 0.40);
  part.add(box(2.20, 0.035, 0.55, M.part, 0, 0.0175, 0));
  part.add(box(2.21, 0.008, 0.56, M.partDark, 0, 0.004, 0));
  part.add(new THREE.LineSegments(
    new THREE.EdgesGeometry(new THREE.BoxGeometry(2.20, 0.035, 0.55), 30),
    new THREE.LineBasicMaterial({ color: PALETTE.cyan, transparent: true, opacity: 0.14 })
  ));
  // vent slots
  for (const x of [-0.8, -0.4, 0, 0.4, 0.8]) {
    for (const z of [-0.12, 0.12]) {
      part.add(box(0.16, 0.006, 0.028, M.rubber, x, 0.0355, z));
    }
  }
  // corner bolt holes
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const h = cyl(0.02, 0.02, 0.04, M.rubber, 16);
    h.position.set(sx * 1.0, 0.0175, sz * 0.22);
    part.add(h);
  }

  const STUDS = [];
  // EP04: 4 corner studs, clockwise from the near-left corner
  const studPlan = [
    [-0.85, 0.15], [0.85, 0.15], [0.85, -0.15], [-0.85, -0.15],
  ];
  const markMats = [];
  for (const [x, z] of studPlan) {
    const g = new THREE.Group();
    g.position.set(x, 0.035, z);
    const weld = cyl(0.018, 0.022, 0.009, M.partDark, 14);
    weld.position.set(x, 0.0395, z);
    part.add(weld);
    const stud = cyl(0.0088, 0.0098, 0.052, M.steel, 14);
    stud.position.y = 0.034;
    g.add(stud);
    const cap = cyl(0.0115, 0.0115, 0.004, M.steel, 14);
    cap.position.y = 0.062;
    g.add(cap);
    const ringMat = new THREE.MeshBasicMaterial({
      color: PALETTE.amber, transparent: true, opacity: 0.7, side: THREE.DoubleSide,
      depthWrite: false, toneMapped: false,
    });
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.025, 0.043, 44), ringMat);
    ring.rotation.x = -Math.PI / 2;
    ring.position.set(x, 0.0398, z);
    part.add(ring);
    const haloMat = new THREE.MeshBasicMaterial({
      map: glowTex, color: PALETTE.amber, transparent: true, opacity: 0.34,
      depthWrite: false, toneMapped: false,
    });
    const halo = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 0.15), haloMat);
    halo.rotation.x = -Math.PI / 2;
    halo.position.set(x, 0.0392, z);
    part.add(halo);
    const tipMat = new THREE.MeshStandardMaterial({
      color: 0x111111, emissive: PALETTE.amber, emissiveIntensity: 1.1, roughness: 0.4,
    });
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.0065, 10, 10), tipMat);
    tip.position.y = 0.066;
    g.add(tip);
    markMats.push(ringMat);
    part.add(g);
    STUDS.push({
      group: g, x, z,
      base: V(x, 0.935, 0.40 + z),
      ring, ringMat, halo, haloMat, tip, tipMat,
    });
  }
  part.visible = false;
  scene.add(part);

  /* ---------------- socket tool ---------------- */
  const tool = new THREE.Group();
  const socketMat = std(0x3a434c, { roughness: 0.34, metalness: 0.85 });
  const socket = cyl(0.026, 0.026, 0.11, socketMat, 20);
  socket.position.y = 0.055;
  tool.add(socket);
  const mouth = cyl(0.029, 0.029, 0.014, M.rubber, 20);
  mouth.position.y = 0.007;
  tool.add(mouth);
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.033, 0.033, 0.018, 6), M.fixtureAccent);
  collar.position.y = 0.11;
  tool.add(collar);
  const shaft = cyl(0.013, 0.014, 0.17, M.steel, 14);
  shaft.position.y = 0.2;
  tool.add(shaft);
  const grip = cyl(0.018, 0.018, 0.075, M.rubber, 16);
  grip.position.y = 0.245;
  tool.add(grip);
  const toolCap = cyl(0.016, 0.016, 0.012, M.fixtureAccent, 16);
  toolCap.position.y = 0.288;
  tool.add(toolCap);

  /* smart tool: side display + red LED, below the glove, facing CAM 02 (-X) */
  const toolShell = cyl(0.030, 0.030, 0.105, M.body, 20);
  toolShell.position.y = 0.165;
  tool.add(toolShell);
  const toolPanel = box(0.004, 0.042, 0.028, M.rubber, -0.0305, 0.165, 0);
  tool.add(toolPanel);
  const toolScreenMat = new THREE.MeshStandardMaterial({
    color: 0xdff3ff, emissive: 0xbfe9ff, emissiveIntensity: 1.1, roughness: 0.35,
  });
  const toolScreen = new THREE.Mesh(new THREE.PlaneGeometry(0.014, 0.024), toolScreenMat);
  toolScreen.position.set(-0.0328, 0.162, 0);
  toolScreen.rotation.y = -Math.PI / 2;
  tool.add(toolScreen);
  const toolLedMat = new THREE.MeshStandardMaterial({
    color: 0x2a0a08, emissive: 0xff2a1a, emissiveIntensity: 0.0, roughness: 0.35,
  });
  const toolLed = new THREE.Mesh(new THREE.SphereGeometry(0.0055, 12, 12), toolLedMat);
  toolLed.position.set(-0.0332, 0.190, 0.0);
  tool.add(toolLed);
  const toolLedGlow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: 0xff2a1a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  toolLedGlow.scale.set(0.06, 0.06, 1);
  toolLedGlow.position.copy(toolLed.position);
  tool.add(toolLedGlow);

  tool.visible = false;
  scene.add(tool);

  const hitGlow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: PALETTE.green, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  hitGlow.scale.set(0.14, 0.14, 1);
  scene.add(hitGlow);

  /* ---------------- worker ---------------- */
  const worker = new THREE.Group();
  worker.position.set(-0.16, 0, 0.95);
  worker.visible = false;
  scene.add(worker);

  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.17, 0.3, 6, 18), M.uniform);
  torso.position.set(0, 1.15, 0);
  torso.scale.set(1.18, 1, 0.72);
  torso.castShadow = true;
  worker.add(torso);
  const hips = new THREE.Mesh(new THREE.CapsuleGeometry(0.14, 0.12, 6, 16), M.uniformDark);
  hips.position.set(0, 0.93, 0);
  hips.scale.set(1.1, 1, 0.72);
  hips.castShadow = true;
  worker.add(hips);
  const neck = cyl(0.045, 0.05, 0.07, M.skin, 16);
  neck.position.set(0, 1.52, 0);
  worker.add(neck);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.102, 32, 24), M.skin);
  head.position.set(0, 1.63, -0.012);
  head.castShadow = true;
  worker.add(head);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.107, 32, 20, 0, Math.PI * 2, 0, Math.PI * 0.55), M.cap);
  cap.position.set(0, 1.636, -0.012);
  cap.castShadow = true;
  worker.add(cap);
  for (const sgn of [-1, 1]) {
    const thigh = new THREE.Mesh(new THREE.CapsuleGeometry(0.062, 0.34, 4, 12), M.uniformDark);
    thigh.position.set(sgn * 0.095, 0.55, 0.0);
    thigh.castShadow = true;
    worker.add(thigh);
    const shin = new THREE.Mesh(new THREE.CapsuleGeometry(0.05, 0.36, 4, 12), M.uniformDark);
    shin.position.set(sgn * 0.095, 0.2, 0.01);
    shin.castShadow = true;
    worker.add(shin);
  }
  const armRig = (side) => {
    const sgn = side === 'R' ? 1 : -1;
    const shoulder = V(sgn * 0.205, 1.4, 0);
    const upper = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.034, 1, 12), M.uniform);
    const fore = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.028, 1, 12), M.uniform);
    const elbow = new THREE.Mesh(new THREE.SphereGeometry(0.038, 16, 12), M.uniform);
    const glove = new THREE.Mesh(new THREE.SphereGeometry(0.048, 20, 16), M.glove);
    glove.scale.set(1.05, 0.85, 1.15);
    for (const m of [upper, fore, elbow, glove]) { m.castShadow = true; worker.add(m); }
    return { sgn, shoulder, upper, fore, elbow, glove, L1: 0.3, L2: 0.3, hand: V() };
  };
  const armR = armRig('R');
  const armL = armRig('L');

  /* ---------------- lights ---------------- */
  const hemi = new THREE.HemisphereLight(0x2c4f6e, 0x04070a, 0.5);
  scene.add(hemi);

  const key = new THREE.DirectionalLight(0xe4f1ff, 3.3);
  key.position.set(4.2, 6.4, 3.8);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.near = 0.5;
  key.shadow.camera.far = 16;
  key.shadow.camera.left = -4.4;
  key.shadow.camera.right = 4.4;
  key.shadow.camera.top = 4.4;
  key.shadow.camera.bottom = -4.4;
  key.shadow.bias = -0.0006;
  key.shadow.normalBias = 0.02;
  scene.add(key);

  const rim = new THREE.DirectionalLight(0x3f86ff, 1.9);
  rim.position.set(-5, 2.6, -4.5);
  scene.add(rim);

  const warm = new THREE.PointLight(0xffa860, 5.2, 6, 2);
  warm.position.set(2.6, 2.2, 1.4);
  scene.add(warm);

  const fillBack = new THREE.PointLight(0xcfe4ff, 9, 6.5, 2);
  fillBack.position.set(1.1, 2.55, 2.5);
  scene.add(fillBack);

  const fillLeft = new THREE.PointLight(0xffcfa8, 4.5, 5.0, 2);
  fillLeft.position.set(-1.9, 1.85, 1.5);
  scene.add(fillLeft);

  const deskLight = new THREE.PointLight(0x9fd8ff, 3.0, 3.2, 2);
  deskLight.position.set(-2.2, 1.55, 0.1);
  scene.add(deskLight);

  const camSpot = new THREE.SpotLight(0x7fe6ff, 0, 7, 0.62, 0.7, 1.6);
  camSpot.position.set(0.15, 2.2, -0.1);
  camSpot.target.position.set(0.15, 0.9, 0.2);
  scene.add(camSpot, camSpot.target);

  const inspect = new THREE.SpotLight(0xbfefff, 0, 5, 0.5, 0.75, 1.5);
  inspect.position.set(0.15, 2.9, 0.55);
  inspect.target.position.set(0.15, 0.95, 0.58);
  scene.add(inspect, inspect.target);

  const monLight = new THREE.PointLight(0x2fd8ff, 0.0, 2.2, 2);
  monLight.position.set(-2.2, 1.2, -0.25);
  scene.add(monLight);

  const closeLight = new THREE.PointLight(0x9fc8e8, 2.2, 2.6, 2);
  closeLight.position.set(0.55, 2.0, 0.55);
  scene.add(closeLight);

  return {
    scene, camera, M, glowTex, bench, rig, camG, camBody, lens, lensGlow, camLed, ledGlow, camCable,
    sw, ports, pwrLed, mon, cup, desk, pc, fixture, fixtureGhost,
    part, studs: STUDS, tool, hitGlow, worker, torso, head, armR, armL, clamps,
    cam2, cam2Stand, cam2Led, cam2LedGlow, cam2Frustum, cam2LensPos,
    toolLed, toolLedMat, toolLedGlow, toolScreenMat,
    hemi, key, rim, warm, fillBack, fillLeft, deskLight, camSpot, inspect, monLight, closeLight,
    frustum, zoneLine, bin, carton, markMats,
  };
}
