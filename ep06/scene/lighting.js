import * as THREE from 'three';
import {layout} from './layout.js';
import { std, box } from './parts.js';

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

export function buildRoom(scene,M) {
  scene.fog = new THREE.Fog(0x05080b, 5.5, 15);
  scene.environment = makeEnvTexture();
  scene.environmentIntensity = 0.72;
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
}

export function addLights(scene) {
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
  key.shadow.bias = -0.00021;
  key.shadow.normalBias = 0.003;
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
  deskLight.position.fromArray(layout.desk).add(new THREE.Vector3(.10,1.55,.20));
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
  monLight.position.fromArray(layout.desk).add(new THREE.Vector3(.02,1.19,-.14));
  scene.add(monLight);

  const closeLight = new THREE.PointLight(0x9fc8e8, 2.2, 2.6, 2);
  closeLight.position.set(0.55, 2.0, 0.55);
  scene.add(closeLight);

  return {hemi, key, rim, warm, fillBack, fillLeft, deskLight, camSpot, inspect, monLight, closeLight};
}

export function setExposure(R) {
  R.hemi.intensity = 0.62;
  R.key.intensity = 3.20;
  R.rim.intensity = 2.10;
  R.warm.intensity = 5.20;
  R.fillBack.intensity = 9.0;
  R.fillLeft.intensity = 4.1;
  R.deskLight.intensity = 3.2;
  R.monLight.intensity = .36;
  R.camSpot.intensity = 5.0;
  R.inspect.intensity = 0;
  R.closeLight.intensity = 0;
}
