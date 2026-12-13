import * as T from 'three';
import { PI, M, paint, group, mesh, box, cyl, cable, screw, ring, texture, graphic, label, contact, batch } from './pieces.js';
import { layout } from './config.js';

// A self-contained test piece: four replaceable threaded studs and two toggle clamps.
export function addFixture(bench){
  const [x,y,z]=layout.fixture;
  const g=group(bench,'02 · 模拟件',x,layout.size.h+y,z);
  contact(g,0,.0004,0,1.83,.975,.54);
  box(g,M.rubber,0,.007,0,1.166,.013,.704,.006);
  box(g,M.gun,0,.024,0,1.20,.026,.735,.009);
  box(g,M.steel,0,.037,0,1.186,.011,.717,.005);
  for(let i=-5;i<=5;i++){
    box(g,M.gun,i*.1,.042,0,.018,.002,.69);
    box(g,M.ink,i*.1,.043,0,.008,.001,.69);
  }
  for(const a of [-1,1])for(const b of [-1,1]){
    screw(g,a*.561,.043,b*.324,.014);
    box(g,M.ink,a*.277,.055,b*.178,.224,.025,.14,.007);
    box(g,M.mid,a*.277,.072,b*.178,.194,.017,.123,.004);
    cyl(g,M.polished,a*.374,.075,b*.266,.017,.066);
    cyl(g,M.gun,a*.374,.105,b*.266,.0175,.012);
  }
  // Profile with cut corners and an open machined centre.
  function plate(material,width,depth,base,thick,r,windowWidth,windowDepth){
    const X=width/2,Z=depth/2;
    const s=new T.Shape();
    s.moveTo(-X+r,-Z);s.lineTo(X-r,-Z);s.lineTo(X,-Z+r);s.lineTo(X,Z-r);
    s.lineTo(X-r,Z);s.lineTo(-X+r,Z);s.lineTo(-X,Z-r);s.lineTo(-X,-Z+r);s.closePath();
    const cut=new T.Path(),u=windowWidth/2,v=windowDepth/2,b=.028;
    cut.moveTo(-u+b,-v);cut.lineTo(u-b,-v);cut.quadraticCurveTo(u,-v,u,-v+b);
    cut.lineTo(u,v-b);cut.quadraticCurveTo(u,v,u-b,v);cut.lineTo(-u+b,v);
    cut.quadraticCurveTo(-u,v,-u,v-b);cut.lineTo(-u,-v+b);cut.quadraticCurveTo(-u,-v,-u+b,-v);
    s.holes.push(cut);
    const part=new T.ExtrudeGeometry(s,{depth:thick,bevelEnabled:true,bevelSize:.003,bevelThickness:.003,bevelSegments:2,curveSegments:5});
    mesh(g,part.rotateX(-PI/2),material,0,base,0);
  }
  plate(M.gun,.899,.474,.080,.013,.064,.266,.125);
  plate(M.al,.884,.462,.094,.021,.065,.26,.119);
  for(const a of [-1,1]){
    for(let i=0;i<3;i++){
      box(g,M.mid,0,.118,a*(.117+i*.038),.311,.003,.016,.001);
      box(g,M.steel,0,.1198,a*(.117+i*.038),.288,.001,.009);
    }
    for(const b of [-1,1]){
      screw(g,a*.372,.118,b*.136,.011);
      cyl(g,M.gun,a*.193,.118,b*.082,.014,.0014);
      cyl(g,M.ink,a*.193,.119,b*.082,.01,.0014);
    }
    for(const i of [-1,1]) {
      box(g,M.gun,a*.501,.061,i*.205,.092,.037,.112,.006);
      box(g,M.teal,a*.475,.099,i*.205,.107,.057,.046,.007);
      cyl(g,M.steel,a*.48,.104,i*.205,.014,.067,'z');
      cyl(g,M.polished,a*.48,.104,i*.205,.009,.073,'z');
      box(g,M.orange,a*.53,.155,i*.205,.035,.15,.042,.014).rotation.z=-a*.98;
      box(g,M.al,a*.42,.134,i*.205,.112,.023,.037,.006);
      cyl(g,M.gun,a*.388,.139,i*.205,.014,.05);
    }
  }
  const markers=[];
  layout.studs.forEach(([x,z],i)=>{
    const a=x<0?-1:1,b=z<0?-1:1;
    contact(g,x,.1185,z,.19,.16,.48);
    cyl(g,M.gun,x,.12,z,.051,.005);
    cyl(g,M.polished,x,.124,z,.043,.007);
    cyl(g,M.steel,x,.133,z,.034,.013,'y',6);
    cyl(g,M.polished,x,.154,z,.022,.044);
    for(let k=0;k<7;k++)ring(g,M.gun,x,.143+.0047*k,z,.0216,.0013);
    cyl(g,M.steel,x,.178,z,.022,.004,'y',32,.018);
    cyl(g,M.gun,x,.18,z,.009,.001,'y',6);
    const signal=ring(g,new T.MeshBasicMaterial({color:0x3e616a}),x,.123,z,.055,.003);
    signal.userData.dynamic=true;markers.push(signal);
    const tx=x, tz=.282*b;
    box(g,M.navy,tx,.048,tz,.127,.009,.055,.004);
    label(g,'P0'+(i+1),tx,.053,tz,.09,.038,'top','#f7fafa');
  });
  label(g,'FIXTURE    /    04',0,.046,.311,.265,.042,'top','#1a303b','#d3dadd');
  batch(g);
  return {group:g,markers};
}

// Local tool origin is the metal probe contact point. The LED faces the left camera.
export function addProbe(fixture){
  const g=group(fixture,'03 · 检测工具');
  const lcd=paint(0x101d23,.2,.17),metal=M.polished;
  cyl(g,M.gun,0,.003,0,.028,.006);
  cyl(g,metal,0,.026,0,.025,.042,'y',40,.033);
  for(let k=0;k<3;k++)ring(g,M.gun,0,.015+k*.006,0,.027+k*.001,.0014);
  cyl(g,M.gun,0,.053,0,.04,.02,'y',12);
  cyl(g,M.steel,0,.069,0,.046,.017);
  ring(g,M.ink,0,.075,0,.046,.0027);
  box(g,M.ink,0,.137,0,.145,.137,.153,.025,3);
  box(g,M.orange,.008,.186,0,.146,.178,.166,.027,3);
  box(g,M.rubber,0,.263,0,.137,.034,.147,.012);
  // Front service tag, rubber ribs, yellow selector.
  box(g,M.ink,.007,.187,.083,.104,.101,.007,.003);
  label(g,'S  /  04',.007,.213,.087,.078,.022,'front','#dce8e6');
  for(let i=0;i<5;i++)box(g,M.gun,.007,.153+i*.008,.087,.072,.004,.003,.001);
  for(const z of [-1,1])for(let i=0;i<4;i++)
    box(g,M.ink,.046+i*.008,.141,z*.072,.003,.038,.008,.001);
  box(g,M.gun,-.068,.177,0,.023,.175,.164,.01,2);
  box(g,M.ink,-.081,.177,0,.008,.164,.153,.004);
  box(g,lcd,-.085,.202,0,.006,.059,.111,.002);
  label(g,'0 4. 0',-.089,.202,0,.087,.035,'left','#91e1c2');
  for(let i of [-1,1])for(let j of [-1,1])screw(g,-.085,.176+i*.069,.064*j,.0048,'x',-1);
  cyl(g,M.black,-.092,.131,-.033,.022,.018,'x');
  cyl(g,M.yellow,-.105,.131,-.033,.017,.016,'x',20);
  box(g,M.ink,-.113,.131,-.032,.001,.022,.003).rotation.x=.28;
  cyl(g,M.steel,-.089,.131,.024,.021,.012,'x');
  cyl(g,M.rubber,-.098,.131,.024,.017,.009,'x');
  const led=new T.MeshBasicMaterial({color:0xff2224,toneMapped:false});
  cyl(g,led,-.105,.131,.024,.014,.009,'x');
  const core=new T.MeshBasicMaterial({color:0xffcc9f,toneMapped:false});
  cyl(g,core,-.111,.131,.024,.008,.003,'x');
  const halo=texture(128,128,c=>{
    const radial=c.createRadialGradient(64,64,4,64,64,64);
    radial.addColorStop(0,'rgba(255,124,88,.83)');radial.addColorStop(.22,'rgba(255,26,0,.5)');
    radial.addColorStop(.6,'rgba(255,17,0,.14)');radial.addColorStop(1,'rgba(255,12,0,0)');
    c.fillStyle=radial;c.fillRect(0,0,128,128);
  });
  const glow=graphic(g,halo,-.114,.131,.024,.122,.122,'left');
  glow.material.blending=T.AdditiveBlending;
  // T-handle; underside trim, knurl reliefs, strain relief geometry.
  cyl(g,M.steel,0,.296,0,.052,.038);
  cyl(g,M.black,0,.326,0,.056,.038,'y',32,.045);
  box(g,M.orange,0,.345,0,.117,.056,.134,.022,2);
  box(g,M.rubber,0,.367,0,.115,.081,.278,.034,3);
  box(g,M.orange,0,.391,0,.098,.037,.232,.017,2);
  for(const a of [-1,1]){
    box(g,M.ink,0,.365,a*.14,.097,.078,.024,.011);
    for(let i=0;i<4;i++)box(g,M.gun,0,.36,a*(.067+i*.016),.116,.044,.006,.003);
  }
  for(let i=0;i<5;i++)cyl(g,M.rubber,0,.374,-.156-i*.01,.021-i*.0017,.009,'z');
  batch(g);
  function light(on){
    led.color.setHex(on?0xff1832:0x611517);core.color.setHex(on?0xffd1b5:0x8b0d14);
    glow.visible=on;
  }
  cyl(fixture,M.rubber,.768,.009,-.32,.029,.018);
  cyl(fixture,M.gun,.768,.018,-.32,.018,.011);
  let lead;
  function move(x,z,lift=0){
    g.position.set(x,.18+lift,z);
    const path=[[x,.554+lift,z-.196],[x,.56+lift,z-.27],[x*.85+.05,.482+lift,z-.313],
      [.36,.36,-.317],[.593,.196,-.367],[.704,.061,-.4],[.730,.022,-.394],[.768,.018,-.32]];
    if(!lead)lead=cable(fixture,M.rubber,path,.0085,38);
    else {
      lead.geometry.dispose();
      lead.geometry=new T.TubeGeometry(new T.CatmullRomCurve3(path.map(a=>new T.Vector3(...a))),38,.0085,9,false);
    }
  }
  move(...layout.studs[0]);light(true);
  return {group:g,light,move};
}
