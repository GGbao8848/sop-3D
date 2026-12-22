// EP07 accepted assembly, not a reconstructed desk.
buildRemote();R.deskLead.visible=false;
const inheritedConfig=config;
config=function(name,k,w,h){
 if(!['overview','pull','tables'].includes(name))return inheritedConfig(name,k,w,h);
 R.camG.visible=R.cam2.visible=R.rig.visible=R.cam2Stand.visible=mount.visible=true;
 if(name==='pull')k=1-k;const close=name==='tables';
 let p=close?V([1.52-.17*k,2.42,4.85-.25*k]):V([1.45-.45*k,2.92-.2*k,6.65-.25*k]);
 let aim=V(close?[1.05,1.08,-.02]:[.10,1.18,.04]);
 let f=close?42:2*Math.atan(Math.max(Math.tan(.34),.542/(w/h)))*180/Math.PI;
 camera.up.copy(Y);camera.position.copy(p);camera.lookAt(aim);camera.aspect=w/h;camera.fov=f;camera.updateProjectionMatrix();camera.updateMatrixWorld();return {p,aim,f};
};
// Both original EP07 screens remain mounted on the approved desk; light their real surfaces.
R.screen.material.color.setHex(0xffffff);
const laptopPanel=document.createElement('canvas');laptopPanel.width=384;laptopPanel.height=220;
const lc=laptopPanel.getContext('2d');lc.fillStyle='#bcc7c4';lc.fillRect(0,0,384,220);lc.fillStyle='#354641';lc.fillRect(0,0,384,23);lc.fillStyle='#edf0e9';lc.fillRect(14,36,96,164);lc.fillRect(121,36,249,164);
for(let i=0;i<5;i++){lc.fillStyle=i%3?'#859791':'#65796e';lc.fillRect(133,55+i*26,84+i*12,6);}
const lt=new T.CanvasTexture(laptopPanel);lt.colorSpace=T.SRGBColorSpace;deskRig.face.material=new T.MeshBasicMaterial({map:lt,toneMapped:false});
// Third-party room camera sees the entire side-camera travel incl. rear stop.
const roomConfig=config;
config=function(name,k,w,h){
 if(name!=='sideRig')return roomConfig(name,k,w,h);
 R.camG.visible=R.cam2.visible=R.rig.visible=R.cam2Stand.visible=mount.visible=true;
 const p=V([-2.9+.26*k,2.62,5.2-.25*k]),aim=V([-1.62,1.22,.04]),f=48;
 camera.up.copy(Y);camera.position.copy(p);camera.lookAt(aim);camera.aspect=w/h;camera.fov=f;camera.updateProjectionMatrix();camera.updateMatrixWorld();return {p,aim,f};
};
