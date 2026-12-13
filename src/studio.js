import * as T from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { M, paint, mesh, box, label, graphic, contact, texture } from './pieces.js';
import { layout } from './config.js';

export function createStudio(renderer,scene){
  const {key,sky,environment,sunlight}=layout.light;
  const env=new RoomEnvironment(),pmrem=new T.PMREMGenerator(renderer);
  scene.environment=pmrem.fromScene(env,.036).texture;
  scene.environmentIntensity=environment;env.dispose();pmrem.dispose();
  scene.background=new T.Color(0xe1e8e9);
  scene.fog=new T.FogExp2(0xe1e8e9,.052);
  scene.add(new T.HemisphereLight(0xf9fbff,0xb6c5d9,sky));
  const sun=new T.DirectionalLight(0xfff4df,sunlight);
  sun.position.set(...key);sun.castShadow=true;
  sun.target.position.set(-1,0,0);
  Object.assign(sun.shadow.camera,{near:.5,far:17,left:-3.65,right:3.65,top:3.65,bottom:-3.65});
  sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00017;sun.shadow.normalBias=.0027;sun.shadow.radius=3.5;
  scene.add(sun,sun.target);
  const rim=new T.DirectionalLight(0xc6edff,.82);rim.position.set(2,3,-4);scene.add(rim);
  const floorMat=paint(0x8d9da9,.08,.75);
  const ground=mesh(scene,new T.PlaneGeometry(150,150),floorMat);
  ground.rotation.x=-Math.PI/2;ground.castShadow=false;
  // Fine expansion joints, white calibration marks and a low-contrast floor stencil.
  const map=texture(2048,2048,(c,N)=>{
    c.lineWidth=1.8;
    for(let i=0;i<8;i++){
      c.strokeStyle='rgba(74,93,100,.25)';c.strokeRect(i*256,0,256,N);
      c.strokeRect(0,i*256,N,256);
    }
    c.translate(N/2,N/2);c.scale(N/12,N/12);c.lineWidth=.015;c.strokeStyle='#f5f7f4';
    const l=-2.88,r=2.73,f=1.18,b=-1.18;
    for(const x of [l,r])for(const y of [f,b]){
      c.beginPath();c.moveTo(x-Math.sign(x)*.3,y);c.lineTo(x,y);c.lineTo(x,y-Math.sign(y)*.3);c.stroke();
    }
    c.lineWidth=.019;c.setLineDash([.21,.065]);c.strokeStyle='rgba(248,250,249,.58)';
    for(const y of [f,b]){c.beginPath();c.moveTo(l+.39,y);c.lineTo(r-.39,y);c.stroke()}
    c.setLineDash([]);c.font='bold .24px Arial';c.fillStyle='rgba(44,80,91,.54)';
    c.fillText('04',1.85,1.04);c.fillStyle='#f7f9f4';c.fillRect(1.75,.84,.027,.19);
    c.fillStyle='rgba(18,93,104,.7)';c.fillRect(-2.19,.033,1.68,.008);
    for(const a of [-2.19,-.51])c.fillRect(a,0,.008,.07);
  });
  graphic(scene,map,-1,.0005,0,12,12,'top',true);
  contact(scene,0,.0011,0,3.32,1.98,.47);contact(scene,-3.17,.0011,0,.882,1.03,.35);
  contact(scene,-3.17,.0012,0,.48,.65,.52);
}
