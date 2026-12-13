import * as T from 'three';
import { PI, M, paint, group, mesh, box, cyl, cable, screw, texture, graphic, label, contact, batch } from './pieces.js';
import { layout } from './config.js';

function operatorPanel(bench,w,h,d){
  const c=group(bench,'HMI · 模拟控制屏',w*.38,h,-d*.286);
  c.rotation.y=-.45;
  box(c,M.ink,0,.015,0,.22,.03,.16,.008);
  cyl(c,M.steel,0,.154,0,.034,.265);
  for(const y of [.05,.271])cyl(c,M.gun,0,y,0,.042,.03);
  const display=group(c,'Panel',0,.32,.058);display.rotation.x=-.18;
  box(display,M.ink,0,0,0,.477,.326,.079,.019);
  box(display,M.white,0,0,.026,.487,.337,.036,.016);
  box(display,M.gun,0,.012,.043,.464,.278,.016,.01);
  const screen=texture(840,466,(a,W,H)=>{
    a.fillStyle='#102330';a.fillRect(0,0,W,H);
    a.fillStyle='#5bd2c5';a.fillRect(35,35,19,19);
    a.font='bold 24px Arial';a.fillStyle='#f7fbfc';a.fillText('STUD INSPECTION',68,56);
    a.textAlign='right';a.fillStyle='#9fb4bf';a.fillText('SIM  /  04',804,56);
    a.fillStyle='#1c3545';a.fillRect(35,98,486,300);
    a.lineWidth=4;a.strokeStyle='#486474';a.strokeRect(79,139,396,218);
    const pts=[[148,306],[148,186],[406,186],[406,306]];
    a.lineWidth=5;a.beginPath();
    pts.forEach(([x,y])=>a.lineTo(x,y));a.strokeStyle='#529797';a.stroke();
    pts.forEach(([x,y],i)=>{
      a.beginPath();a.arc(x,y,26,0,Math.PI*2);a.fillStyle='#59d2c5';a.fill();
      a.font='bold 24px Arial';a.fillStyle='#153040';a.textAlign='center';a.fillText('0'+(i+1),x,y+9);
    });
    a.textAlign='left';a.font='bold 27px Arial';a.fillStyle='#9cb4c2';
    a.fillText('CAM 01',565,141);a.fillText('CAM 02',565,279);
    a.font='bold 38px Arial';a.fillStyle='#62ded0';a.fillText('TOP',565,193);
    a.fillStyle='#ffac60';a.fillText('SIDE',565,331);
    a.fillStyle='#315361';a.fillRect(36,428,765,3);
  });
  graphic(display,screen,0,.012,.0515,.436,.244,'front');
  label(display,'VISION  /  04',0,-.142,.0445,.133,.029,'front','#304153');
  for(const [i,m] of [M.teal,M.black,M.orange].entries())cyl(display,m,.128+.035*i,-.144,.047,.009,.012,'z');
  cable(c,M.rubber,[[-.07,.27,-.002],[-.095,.164,-.04],[-.07,.06,-.101],[0,.025,-.143],[.148,.024,-.163],[.153,-.057,-.21]]);
  batch(display);batch(c);
}

export function addBench(scene){
  const {w,h,d}=layout.size;
  const g=group(scene,'01 · 工位基座',...layout.bench);
  const ox=w/2-.103,oz=d/2-.099;
  const deskTop=paint(0xe0e5e3,.19,.36);
  // Laminated top, integrated edge bumper and a continuous witness stripe.
  box(g,M.ink,0,h-.06,0,w-.044,.058,d-.034,.018);
  box(g,M.teal,0,h-.042,0,w-.009,.011,d-.007,.004);
  box(g,deskTop,0,h-.019,0,w,.038,d,.012,2);
  for(const a of [-1,1]){
    const x=ox*a;
    for(const b of [-1,1]){
      const z=oz*b;
      contact(g,x,.001,z,.32,.33,.38);
      cyl(g,M.rubber,x,.016,z,.065,.032);
      cyl(g,M.steel,x,.036,z,.058,.016);
      cyl(g,M.polished,x,.071,z,.025,.065);
      cyl(g,M.gun,x,.067,z,.038,.022,'y',6);
      box(g,M.gun,x,.123,z,.116,.078,.116,.011);
      box(g,M.white,x,(h+.065)/2,z,.102,h-.226,.102,.011);
      for(const sign of [-1,1]){
        box(g,M.gun,x,(h+.069)/2,z+sign*.051,.012,h-.236,.002);
        box(g,M.gun,x+sign*.051,(h+.069)/2,z,.002,h-.236,.012);
      }
      box(g,M.ink,x,h-.132,z,.118,.091,.12,.007);
      for(const s of [-1,1])screw(g,x+s*.033,h-.132,z+b*.061,.01,'z',b);
    }
    box(g,M.ink,x,h-.14,0,.088,.10,2*oz-.10,.004);
    box(g,M.navy,x,.21,0,.086,.081,2*oz-.101,.004);
    box(g,M.navy,x,.515,0,.058,.484,2*oz-.126,.014);
    box(g,M.white,x+a*.031,.515,0,.013,.451,2*oz-.158,.006);
    for(let j=0;j<14;j++)box(g,M.gun,x+a*.038,.603,(j-6.5)*.036,.004,.091,.016,.002);
    for(const z of [-oz+.108,oz-.108])for(const y of [.332,.689])screw(g,x+a*.038,y,z,.009,'x',a);
    label(g,'X S   /   0 4',x+a*.0385,.415,0,.41,.105,a<0?'left':'right','#154450');
  }
  box(g,M.ink,0,h-.143,oz,w-.317,.105,.092,.005);
  box(g,M.navy,0,h-.128,-oz,w-.317,.089,.092,.005);
  box(g,M.navy,0,.21,-oz,w-.31,.081,.086,.005);
  box(g,M.steel,0,.281,-.158,w-.328,.025,.508,.006);
  box(g,M.navy,0,.261,-.158,w-.335,.036,.511,.004);
  for(let i=-8;i<=8;i++)box(g,M.gun,i*.109,.294,-.161,.013,.002,.412);
  // Powder-coated drawer block.
  const cabX=-ox+.418;
  box(g,M.ink,cabX,h-.419,.037,.701,.523,.744,.021);
  box(g,M.teal,cabX,h-.182,.044,.703,.024,.751,.006);
  for(let k=0;k<3;k++){
    const y=h-.273-k*.155;
    box(g,k===0?M.teal:M.navy,cabX,y,.422,.672,.145,.044,.012);
    box(g,M.ink,cabX,y+.026,.448,.418,.041,.014,.005);
    box(g,M.al,cabX,y+.046,.456,.428,.021,.031,.005);
    label(g,'0'+(k+1),cabX-.272,y-.01,.445,.061,.036,'front','#d6e9ef');
  }
  // A fanless controller, with physical fins and front panel connectors.
  const px=ox-.354,py=h-.344;
  box(g,M.navy,px,py,.097,.529,.33,.669,.014);
  box(g,M.ink,px,py,.436,.513,.313,.022,.01);
  box(g,M.white,px,py,.454,.495,.301,.022,.008);
  for(let i=0;i<16;i++)box(g,M.gun,px-.205+i*.017,py+.061,.465,.009,.106,.004,.002);
  for(let i=0;i<3;i++){
    const x=px-.181+i*.095;
    box(g,M.steel,x,py-.068,.474,.082,.066,.018,.005);
    box(g,M.ink,x,py-.068,.485,.066,.045,.007,.003);
    for(let j=0;j<5;j++) box(g,M.yellow,x+(j-2)*.01,py-.069,.489,.003,.022,.002);
  }
  cyl(g,M.gun,px+.146,py-.058,.467,.044,.021,'z');
  cyl(g,M.teal,px+.146,py-.058,.48,.032,.012,'z');
  label(g,'IPC',px+.152,py+.061,.467,.109,.036,'front','#163443');
  label(g,'XS    /    MACHINE VISION',-.693,h-.14,oz+.047,.524,.049,'front','#f7fafa');
  for(let i=0;i<8;i++)box(g,M.al,.1+.019*i,h-.138,oz+.048,.008,.041,.004);
  box(g,M.yellow,.77,h-.137,oz+.062,.194,.112,.048,.008);
  cyl(g,M.rubber,.77,h-.137,oz+.096,.045,.031,'z');
  cyl(g,paint(0xb62321),.77,h-.137,oz+.128,.044,.044,'z');
  // Inlaid metric marks along the leading edge.
  const rule=texture(2048,46,(c,W,H)=>{
    c.fillStyle='#74828b';for(let i=0;i<=200;i++)c.fillRect(i*10+23,H,2,-(i%10===0?40:i%5===0?27:13));
  });
  graphic(g,rule,0,h+.0003,d*.468,w*.90,.039,'top',true);
  batch(g);operatorPanel(g,w,h,d);
  return g;
}
