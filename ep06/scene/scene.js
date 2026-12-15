import * as THREE from 'three';
import {createMaterials, makeGlowTexture} from './parts.js';
import {buildRoom,addLights} from './lighting.js';
import {buildBench,buildConsole} from './bench.js';
import {buildVision} from './cameras.js';
import {buildFixture} from './fixture.js';
import {buildTool} from './tool.js';
import {createOperator} from './operator.js';

export function buildScene() {
  const scene=new THREE.Scene();
  const M=createMaterials(),glowTex=makeGlowTexture();
  buildRoom(scene,M);
  const camera=new THREE.PerspectiveCamera(36,4/3,.05,60);
  const bench=buildBench(scene,M);
  return {
    scene,camera,M,glowTex,bench,
    ...buildConsole(scene,M),
    ...buildVision(scene,M,glowTex),
    ...buildFixture(scene,M,glowTex),
    ...buildTool(scene,M,glowTex),
    ...createOperator(scene),
    ...addLights(scene),
  };
}
