import * as THREE from 'three';
import { RoundedBoxGeometry } from './node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { PALETTE } from './layout.js';

export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);

export function std(color, opt = {}) {
  return new THREE.MeshStandardMaterial({ color, roughness: 0.6, metalness: 0.1, ...opt });
}

export function box(w, h, d, mat, x = 0, y = 0, z = 0, fillet = 0) {
  const geometry = fillet ? new RoundedBoxGeometry(w,h,d,2,fillet) : new THREE.BoxGeometry(w,h,d);
  const m = new THREE.Mesh(geometry, mat);
  m.position.set(x, y, z);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

export function cyl(rt, rb, h, mat, seg = 24) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

export function pin(parent,mat,x,y,z,r,h,axis='y',sides=24) {
  const p=cyl(r,r,h,mat,sides);
  if(axis==='x')p.rotation.z=-Math.PI/2;
  if(axis==='z')p.rotation.x=Math.PI/2;
  p.position.set(x,y,z);parent.add(p);
  return p;
}

// Socket head and recessed hex. The origin is the mounting surface.
export function bolt(parent,M,x,y,z,r=.006,axis='y',direction=1) {
  const stack=(mat,offset,a,h,sides)=>pin(parent,mat,x+(axis==='x'?direction*offset:0),
    y+(axis==='y'?direction*offset:0),z+(axis==='z'?direction*offset:0),a,h,axis,sides);
  stack(M.aluDark,.12*r,1.19*r,.24*r,16);
  stack(M.steel,.39*r,r,.54*r,16);
  stack(M.rubber,.67*r,.54*r,.025*r,6);
}

export function lathe(parent,mat,profile,sides=40) {
  const geom=new THREE.LatheGeometry(profile.map(([r,y])=>new THREE.Vector2(r,y)),sides);
  const a=new THREE.Mesh(geom,mat);
  a.castShadow=a.receiveShadow=true;
  parent.add(a);
  return a;
}

// Directional brush grain in a linear roughness channel. Deterministic between frames.
export function finish(material,brushed=false) {
  const w=512,h=256,data=new Uint8Array(w*h*4);
  let state=113;
  function rand(){state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296;}
  for(let y=0;y<h;y++){
    const row=brushed ? rand()*61 : 39;
    for(let x=0;x<w;x++){
      const v=155+row+rand()*39,o=(y*w+x)*4;
      data[o]=data[o+1]=data[o+2]=v;data[o+3]=255;
    }
  }
  const map=new THREE.DataTexture(data,w,h);
  map.wrapS=map.wrapT=THREE.RepeatWrapping;
  map.magFilter=THREE.LinearFilter;map.minFilter=THREE.LinearMipmapLinearFilter;
  map.generateMipmaps=true;map.anisotropy=4;
  map.needsUpdate=true;
  material.roughnessMap=map;material.roughness*=1.13;
  return material;
}

export function makeGlowTexture() {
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

export function createMaterials() {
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

  for(const k of ['alu','aluDark','steel','fixture','part','partDark'])finish(M[k],true);
  finish(M.bench);finish(M.body);finish(M.shell);
  return M;
}
export const emissive = (color, intensity = 2) => new THREE.MeshStandardMaterial({
    color: 0x111111, emissive: color, emissiveIntensity: intensity, roughness: 0.4, metalness: 0.1,
  });

export function labelTexture(text) {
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
