// EP07 evening remote desk dressing; no original bench, clamps or cameras move.
import {box as rbox, std as rstd, cyl as rcyl} from './parts.js';
import {layout} from './layout.js';
let deskRig=null;
function buildRemote(){
 if(deskRig)return;
 const desk=new THREE.Group(); desk.name='独立电脑桌 · 与原工作台留空';
 desk.position.set(2.552,0,.033);R.scene.add(desk);
 const M=R.M;
 // Original workbench is not edited, resized, or reparented. The left edge
 // of this 1.34 m table is x=1.882; the original bench ends at x=1.5.
 const matteGray=rstd(0x8b9091,{roughness:.88,metalness:.018});
 desk.add(rbox(1.34,.052,.745,matteGray,0,.754,0,.007));
 desk.add(rbox(1.32,.018,.716,M.shelf,0,.722,0,.003));
 for(const x of [-.619,.619])for(const z of [-.323,.323]){
  desk.add(rbox(.047,.724,.047,M.aluDark,x,.362,z,.0025));
  desk.add(rbox(.061,.019,.061,M.rubber,x,.014,z,.002));
 }
 const lap=new THREE.Group();lap.position.set(.270,.782,.113);lap.rotation.y=-.06;
 desk.add(lap);
 const gun=rstd(0x3d4b54,{roughness:.42,metalness:.47});
 lap.add(rbox(.413,.018,.282,gun,0,.013,0,.005));
 lap.add(rbox(.391,.004,.256,M.body,0,.022,-.008,.002));
 for(let r=0;r<5;r++)for(let c=0;c<14;c++){
  if(r===4&&c>=4&&c<10){
   if(c===4)lap.add(rbox(.151,.004,.015,M.aluDark,0,.027,-.075+r*.021,.0014));
  }else lap.add(rbox(.022,.004,.016,M.aluDark,(c-6.5)*.024,.027,-.075+r*.021,.0013));
 }
 lap.add(rbox(.111,.002,.052,gun,0,.026,.093,.003));
 const lid=new THREE.Group();lid.position.set(0,.019,-.133);
 lid.rotation.x=-.125;lap.add(lid);
 lid.add(rbox(.416,.255,.014,gun,0,.125,-.007,.003));
 const dark=new THREE.MeshBasicMaterial({color:0x111e27,toneMapped:false});
 const face=new THREE.Mesh(new THREE.PlaneGeometry(.382,.219),dark);
 face.position.set(0,.128,.001);lid.add(face);
 // Both displays are the laptop and the one original workbench monitor.
 // Keep that monitor's factory base/neck. Move these three original props
 // onto/under the extended section without creating any duplicate devices.
 const mon=R.mon,screen=R.screen,tower=R.pc,sw=R.sw;
 desk.add(mon,tower,sw);
 mon.position.set(-.207,.782,-.292);mon.rotation.y=.158;
 screen.material=dark.clone();
 tower.position.set(-.025,.014,-.070);tower.rotation.y=.045;
 sw.position.set(.331,.825,-.205);sw.rotation.y=Math.PI+.032;
 // The old front console is empty and out of the shot. Its screen, tower
 // and switch are the three props already transferred above.
 R.desk.visible=false;
 desk.updateMatrixWorld(true);
 const ends=[-.119,-.073,-.028,.017].map(x=>sw.localToWorld(V3(x,-.004,.115)));
 const lapEnd=lap.localToWorld(V3(-.209,.016,-.071));
 const hostEnd=tower.localToWorld(V3(.044,.086,-.204));
 const path=(points,color)=>{
  const curve=new THREE.CatmullRomCurve3(points.map(a=>Array.isArray(a)?V3(...a):a));
  const tube=new THREE.Mesh(new THREE.TubeGeometry(curve,64,.0044,7,false),rstd(color,{roughness:.67}));
  tube.name='沿桌后缘走线 / Ethernet';R.scene.add(tube);
 };
 const world=(x,y,z)=>desk.localToWorld(V3(x,y,z));
 const colors=[0x253741,0x3f5359,0x202c35,0x353e44];
 for(let j=0;j<4;j++){
  const plug=rbox(.022,.014,.034,rstd(colors[j],{roughness:.65}),-.119+j*.045,-.004,.130,.002);
  sw.add(plug);
 }
 const overhead=R.camG.position.clone().add(V3(.05,.035,-.035));
 const side=R.cam2.position.clone().add(V3(-.029,.026,.056));
 // Four separate runs reach the four endpoints through this switch.
 // Longer camera cables descend at the computer table's rear leg and follow
 // the rear perimeter; they never cross the clear gap beside the workbench.
 // Ports face the back of the computer table. Cable runs remain continuous
 // and descend only after passing the rear tabletop edge.
 path([ends[0],world(.449,.822,-.363),world(.449,.816,-.410),world(.38,.803,-.427),
   world(.075,.796,-.443),world(.017,.794,-.365),world(.013,.792,-.103),
   world(.027,.792,.024),lapEnd],colors[0]);
 path([ends[1],world(.404,.822,-.365),world(.406,.811,-.409),world(.410,.728,-.436),
   world(.375,.492,-.443),world(.062,.184,-.425),world(.020,.108,-.323),hostEnd],colors[1]);
 path([ends[2],world(.358,.821,-.367),world(.357,.811,-.410),world(.357,.712,-.438),
   world(.348,.068,-.460),[2.899,.054,-.999],[1.575,.055,-.999],
   [1.565,.092,-.897],[1.567,.31,-.89],[1.568,1.55,-.886],
   [1.568,2.19,-.884],[1.563,2.42,-.871],[1.397,2.449,-.867],
   [1.105,2.449,-.866],[.818,2.449,-.865],[.53,2.45,-.865],[.22,2.45,-.863],
   [.151,2.437,-.639],[.15,2.43,-.394],[.15,2.37,-.255],overhead],colors[2]);
 path([ends[3],world(.314,.821,-.367),world(.313,.811,-.410),world(.312,.706,-.438),
   world(.300,.064,-.465),[2.849,.051,-1.027],[-3.584,.054,-1.029],
   [-3.595,.063,-.078],[-3.59,1.76,-.063],side],colors[3]);
 // A single backless stool in front of the separate desk.
 const c=new THREE.Group();c.name='独立桌前 / 无靠背凳';c.position.set(.255,0,.713);desk.add(c);
 const sit=rcyl(.227,.211,.051,M.body,42);sit.position.y=.462;c.add(sit);
 for(const x of [-.141,.141])for(const z of [-.141,.141]){
  c.add(rbox(.033,.427,.033,M.aluDark,x,.214,z,.005));
 }
 c.add(rbox(.282,.024,.023,M.aluDark,0,.205,.135,.003));
 c.add(rbox(.282,.024,.023,M.aluDark,0,.205,-.135,.003));
 deskRig={desk,lap,face,screen};
}
