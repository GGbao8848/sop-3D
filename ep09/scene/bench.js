import * as THREE from 'three';
import {layout, PALETTE} from './layout.js';
import {V, std, box, cyl, pin, bolt, lathe, emissive, labelTexture} from './parts.js';


function screenTexture(rows) {
  const c = document.createElement('canvas');
  c.width = 1280; c.height = 720;
  const g = c.getContext('2d');
  g.scale(2,2);
  g.fillStyle = '#041019'; g.fillRect(0, 0, 640, 360);
  g.strokeStyle = 'rgba(63,224,255,.25)'; g.lineWidth = 2;
  g.strokeRect(10, 10, 620, 340);
  g.fillStyle = '#3fe0ff'; g.font = 'bold 41px "Microsoft YaHei UI","Noto Sans CJK SC",sans-serif';
  g.fillText('SOP 作业指导', 29, 55);
  g.font = '23px "Microsoft YaHei UI","Noto Sans CJK SC",sans-serif';
  g.fillStyle = '#b0c7d0'; g.fillText('工位 01 · 焊柱掰检', 34, 92);
  g.strokeStyle = 'rgba(120,170,195,.25)';
  g.beginPath(); g.moveTo(34, 112); g.lineTo(606, 112); g.stroke();
  rows.forEach((r, i) => {
    const y = 158 + i * 54;
    g.fillStyle = r.ok ? '#46e6a8' : '#ffb547';
    g.font = 'bold 33px "Microsoft YaHei UI","Noto Sans CJK SC",sans-serif';
    g.fillText(r.ok ? '✓' : '○', 36, y);
    g.fillStyle = '#cfe6f2';
    g.font = 'bold 35px "Microsoft YaHei UI","Noto Sans CJK SC",sans-serif';
    g.fillText(r.name, 74, y);
    g.fillStyle = r.ok ? '#56dec0' : '#ffb547';
    g.font = 'bold 30px "Bahnschrift", monospace';
    g.textAlign = 'right';
    g.fillText(r.ok ? 'PASS' : 'WAIT', 600, y);
    g.textAlign = 'left';
  });
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

// Same plan as the original EP04 bench. Frame profiles meet the top and shelf.
export function buildBench(scene,M) {
  const {width:w,depth:d,top,thickness}=layout.bench;
  const bench=new THREE.Group();
  bench.name='工位 / 绿色操作台';
  const under=top-thickness, halfX=w/2-.03, halfZ=d/2-.06;
  bench.add(box(w,thickness-.009,d,M.bench,0,under+(thickness-.009)/2,0,.004));
  bench.add(box(w,.008,d,M.benchEdge,0,top-.012,0,.002));
  bench.add(box(w-.003,.009,d-.003,M.bench,0,top-.0045,0,.002));
  bench.add(box(w,.012,d,M.benchEdge,0,under,0,.002));
  bench.add(box(w-.18,.03,d-.20,M.shelf,0,.23,0,.003));
  for(const sx of [-1,1]) {
    const x=sx*halfX;
    bench.add(box(.045,.045,d-.10,M.alu,x,.72,0,.002));
    bench.add(box(.04,.032,d-.10,M.aluDark,x-.041*sx,.215,0,.002));
    for(const sz of [-1,1]){
      const z=sz*halfZ;
      pin(bench,M.rubber,x,.009,z,.038,.018);
      pin(bench,M.steel,x,.025,z,.014,.023);
      bench.add(box(.055,under-.034,.055,M.alu,x,(under+.034)/2,z,.002));
      bench.add(box(.01,under-.091,.001,M.aluDark,x,under/2,z+sz*.0276));
      bench.add(box(.001,under-.091,.01,M.aluDark,x+sx*.0276,under/2,z));
      bench.add(box(.064,.059,.064,M.aluDark,x,.72,z,.003));
      bolt(bench,M,x,.72,z+sz*.032,.006,'z',sz);
      bolt(bench,M,x+.032*sx,.72,z,.006,'x',sx);
    }
    const z=sx*halfZ;
    bench.add(box(w-.10,.045,.045,M.alu,0,.72,z,.002));
    bench.add(box(w-.11,.008,.002,M.aluDark,0,.72,z+sx*.022));
  }
  bench.add(box(w,.16,.02,M.aluDark,0,.92,-d/2+.01,.002));
  scene.add(bench);
  return bench;
}

export function buildConsole(scene,M) {
  const ledMat=emissive(0x2f6f86,.25);
  /* ---------------- control desk (separate) ---------------- */
  const desk = new THREE.Group();
  // All positions on the PC desk are local to this group, including the lower shelf.
  desk.name='工位正前方 / 电脑桌总成';
  desk.position.fromArray(layout.desk);
  desk.add(box(1.18, 0.055, 0.72, M.desk, 0, 0.7525, 0,.004));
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
  pc.position.set(-0.36, 0.235, 0.14);
  desk.add(pc);
  const kb = new THREE.Group();

  kb.add(box(.36,.014,.13,M.body,0,.007,0,.003));
  for(let row=0;row<4;row++)for(let col=0;col<13;col++){
    if(row===3 && col>3 && col<9)continue;
    const space=row===3 && col===3;
    kb.add(box(space ? .142:.022,.006,.022,M.aluDark,(col-6)*.024+(space ? .060:0),.017,-.042+row*.028,.0015));
  }
  kb.position.set(-0.06, 0.78, 0.12);
  desk.add(kb);
  scene.add(desk);

  /* ---------------- monitor ---------------- */
  const mon = new THREE.Group();
  mon.add(box(0.3, 0.02, 0.2, M.body, 0, 0.01, 0));
  const monNeck = box(0.06, 0.2, 0.05, M.body, 0, 0.12, -0.01);
  monNeck.rotation.x = -0.06;
  mon.add(monNeck);
  const panel = new THREE.Group();
  panel.position.y=.41;
  panel.rotation.x=THREE.MathUtils.degToRad(-layout.display.tilt);
  panel.add(box(.66,.4,.022,M.body,0,0,0,.004));
  mon.add(panel);
  const guidance = [
    { name: '型号核对', ok: true },
    { name: '零件放置', ok: true },
    { name: '工具使用', ok: true },
    { name: '步骤比对', ok: false },
  ];
  const screenTex=screenTexture(guidance);
  const completedTex=screenTexture(guidance.map(row=>({...row,ok:true})));
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.365), new THREE.MeshBasicMaterial({ map: screenTex, toneMapped:false }));
  const checkComplete=done=>{screen.material.map=done?completedTex:screenTex};
  screen.position.set(0,0,.013);
  panel.add(screen);
  mon.position.set(.02,.78,-.24);
  mon.rotation.y=THREE.MathUtils.degToRad(layout.display.yaw);
  desk.add(mon);

  /* ---------------- PoE switch (on computer desk) ---------------- */
  const sw = new THREE.Group();
  sw.position.set(.30,.811,.26);
  sw.add(box(0.34, 0.062, 0.22, M.body, 0, 0, 0));
  sw.add(box(0.342, 0.006, 0.18, M.aluDark, 0, 0.032, 0.01));
  const swTop = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.05), new THREE.MeshBasicMaterial({ map: labelTexture('PoE SW'), transparent: true }));
  swTop.rotation.x = -Math.PI / 2;
  swTop.position.set(-0.02, 0.0355, 0.0);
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
  desk.add(sw);

  /* ---------------- cables ---------------- */
  function cable(points, radius = 0.007, color = 0x0a0d10) {
    const curve = new THREE.CatmullRomCurve3(points.map((p) => V(...p)));
    const geo = new THREE.TubeGeometry(curve, 96, radius, 6, false);
    const mesh = new THREE.Mesh(geo, std(color, { roughness: 0.75, metalness: 0.05 }));
    mesh.castShadow = true;
    return mesh;
  }
  // Lead from the switch port to the right-hand rear upright, then CAM 01.
  const local=(x,y,z)=>V(x,y,z).add(desk.position).toArray();
  const camCable=cable([
    local(.18,.807,.377),local(.18,.808,.398),local(.23,.803,.409),
    local(.41,.790,.410),local(.59,.780,.410),
    [1.35,.777,-.892],[1.526,.8,-.887],[1.56,.88,-.867],
    [1.56,1.10,-.86],[1.56,2.18,-.86],[1.56,2.37,-.86],
    [1.54,2.44,-.863],[1.46,2.458,-.851],[1.21,2.459,-.821],
    [.48,2.459,-.82],[.23,2.458,-.82],[.163,2.455,-.773],
    [.15,2.44,-.65],[.15,2.433,-.36],[.15,2.37,-.255],[.15,2.34,-.217]
  ],.006,0x14181d);
  camCable.castShadow=false;
  scene.add(camCable);
  const deskLead=cable([[.30,.81,.20],[.23,.8,.05],[.185,.791,-.125],
    [.131,.794,-.228],[.044,.82,-.25],[.022,.995,-.264]],.0048);
  desk.add(deskLead);

  /* ---------------- props ---------------- */
  const cup = new THREE.Group();

  cup.position.set(.48,.78,.063);
  lathe(cup,M.white,[[0,.002],[.033,.002],[.043,.109],[.042,.111],[.039,.111],[.03,.01],[0,.01]]);
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.007, 8, 16, Math.PI * 1.2), M.white);
  handle.position.set(-0.045, 0.06, 0);
  handle.rotation.z = 0.4;
  cup.add(handle);
  desk.add(cup);

  const bin = layout.floorBin ? createFloorBin(M, layout.floorBin) : null;
  if (bin) scene.add(bin);

  const carton = new THREE.Group();
  carton.position.set(2.2, 0, -0.2);
  carton.rotation.y = -0.15;
  carton.add(box(0.46, 0.36, 0.4, M.carton, 0, 0.18, 0));
  carton.add(box(0.47, 0.004, 0.06, std(0xb9a179, { roughness: 0.7 }), 0, 0.362, 0));
  scene.add(carton);

  return {desk,mon,screen,checkComplete,pc,sw,ports,pwrLed,cup,deskLead,camCable,bin,carton};
}

function createFloorBin(M, position) {
  const bin = new THREE.Group();
  bin.position.set(...position);

  bin.add(box(.62,.023,.46,M.blueBin,0,.0115,0,.004));
  for (const sign of [-1,1]){
    bin.add(box(.62,.335,.016,M.blueBin,0,.172,sign*.222,.004));
    bin.add(box(.016,.335,.437,M.blueBin,.302*sign,.172,0,.004));
    for(let i=0;i<4;i++){
      const y=.058+i*.092;
      bin.add(box(.642,.013,.023,M.blueBin,0,y,sign*.226,.003));
      bin.add(box(.023,.013,.463,M.blueBin,.309*sign,y,0,.003));
    }
  }
  return bin;
}
