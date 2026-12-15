import * as THREE from 'three';
import { PALETTE } from './layout.js';
import {std, box, pin, bolt, lathe} from './parts.js';


// Local origin is the weld base. Keep y=.245 for grip, LED on -X and knob on top.
export function buildTool(scene,M,glowTex) {
  const tool=new THREE.Group();tool.name='掰检工具 / 开口套筒';
  const darkSteel=std(0x465461,{metalness:.78,roughness:.29});
  const knob=std(0xd89b32,{metalness:.34,roughness:.47});
  // Hollow bored sleeve. Its annular lip stays above the plate at maximum lean.
  lathe(tool,darkSteel,[
    [.015,.086],[.015,.018],[.018,.014],[.026,.014],[.027,.016],[.027,.022],
    [.0258,.024],[.0258,.092],[.028,.096],[.028,.106],[.026,.108],[0,.108],[0,.086],[.015,.086]
  ]);
  for(const y of [.027,.031,.090])pin(tool,M.aluDark,0,y,0,.0262,.001);
  pin(tool,M.fixtureAccent,0,.110,0,.033,.014,'y',6);
  pin(tool,M.steel,0,.119,0,.0305,.004);
  lathe(tool,M.body,[[0,.121],[.029,.121],[.030,.124],[.030,.210],[.026,.2175],[0,.2175]]);
  for(const y of [.127,.207])pin(tool,M.aluDark,0,y,0,.0304,.0014);
  // The clear section of the grip is 65 mm. The channels cut inwards.
  pin(tool,M.rubber,0,.250,0,.01765,.065,'y',40);
  for(let i=0;i<12;i++)pin(tool,M.body,0,.220+i*.00535,0,.018,.0025,'y',40);
  pin(tool,M.steel,0,.2825,0,.015,.003,'y',32);
  pin(tool,knob,0,.289,0,.016,.012,'y',36);
  for(let i=0;i<18;i++){
    const a=2*Math.PI*i/18;
    pin(tool,M.fixtureAccent,Math.cos(a)*.01595,.289,Math.sin(a)*.01595,.0007,.010,'y',6);
  }
  tool.add(box(.018,.0005,.002,M.aluDark,0,.2952,0));
  tool.add(box(.005,.044,.028,M.rubber,-.030,.165,0,.002));
  for(const z of [-.0105,.0105])bolt(tool,M,-.0325,.147,z,.0016,'x',-1);
  pin(tool,M.aluDark,-.031,.190,0,.008,.004,'x');
  pin(tool,M.rubber,-.033,.190,0,.0065,.002,'x');
  const toolScreenMat = new THREE.MeshStandardMaterial({
    color: 0xdff3ff, emissive: 0xbfe9ff, emissiveIntensity: 1.1, roughness: 0.35,
  });
  const toolScreen = new THREE.Mesh(new THREE.PlaneGeometry(0.014, 0.024), toolScreenMat);
  toolScreen.position.set(-0.0328, 0.162, 0);
  toolScreen.rotation.y = -Math.PI / 2;
  tool.add(toolScreen);
  const toolLedMat = new THREE.MeshStandardMaterial({
    color: 0x5a0803, emissive: 0xff2a1a, emissiveIntensity: 0.0, roughness: 0.35,
  });
  const toolLed = new THREE.Mesh(new THREE.SphereGeometry(0.0055, 12, 12), toolLedMat);
  toolLed.position.set(-0.0332, 0.190, 0.0);
  tool.add(toolLed);
  const toolLedGlow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: 0xff2a1a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  toolLedGlow.scale.set(0.050, 0.050, 1);
  toolLedGlow.position.copy(toolLed.position);toolLedGlow.position.x-=.0055;
  tool.add(toolLedGlow);

  tool.visible = false;
  scene.add(tool);

  const hitGlow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: PALETTE.green, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  hitGlow.scale.set(0.14, 0.14, 1);
  scene.add(hitGlow);

  return {tool,toolLed,toolLedMat,toolLedGlow,toolScreenMat,hitGlow};
}
