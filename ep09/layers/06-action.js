const B=[0,17,44,87,114,143,156],S=1080;let frameViews=[],shotKey='',chapter=0;
function single(name,u){shotKey=name;frameViews=[pass(name,u,0,0,S,S)];}
function pair(a,b,u,la,lb,g=null){shotKey=a+'/'+b;frameViews=[pass(a,u,60,0,960,540,g),pass(b,u,60,540,960,540)];tag(la,70,12);tag(lb,70,552);}
function movement(which,u,t){let k=u<.62?e4(u/.62):1-e4((u-.62)/.38)*(which==='side'?1.82:.40);prep(t,true,which==='top'?k:0,which==='side'?k:0);pair(which==='top'?'mount':'sideRig',which,u,'机位',which==='top'?'俯拍':'侧拍',which);}
function stripPair(u,t){shotKey='stripCompare';prep(t,false);let a=pass('top',u,60,0,960,540);prep(t,true);frameViews=[a,pass('top',u,60,540,960,540)];tag('无遮挡',70,12);tag('有挡条',70,552);}
function tablesPair(u,t,empty){shotKey='benchCompare';prep(t,false,0,0,false,empty);let a=pass('table',u,60,0,960,540);prep(t,false,0,0,true,empty);frameViews=[a,pass('table',u,60,540,960,540)];tag('绿台',70,12);tag('灰台',70,552);}
function rec(n){return {n,tick:n,shot:chapter,view:shotKey,tool:world.tool.toArray(),hand:world.hand.toArray(),lamp:world.led,cam:frameViews.map(q=>q.cam),fov:frameViews.map(q=>q.fov),top:world.top.toArray(),side:world.side.toArray(),bounds:frameViews.at(-1).bounds,strip:world.on,stripMeters:C.width,blocked:frameViews[0].blockedStuds,sideBlocked:frameViews[0].sideBlocked};}
window.slide4=(n,which,count=180)=>{out.width=out.height=1080;clear();chapter=2;movement(which,n/(count-1),98.4+n/95);return rec(n);};
window.filmRender=function(n,ret){let sec=n/60;chapter=B.findIndex((s,i)=>sec>=s&&sec<B[i+1]);if(chapter<0)throw Error(n);let a=sec-B[chapter],d=B[chapter+1]-B[chapter],u=a/d,z=(start,end)=>(a-start)/(end-start),t=98.20+a*.51;out.width=out.height=1080;clear();
if(chapter===0){prep(t,false);if(a<8)single('overview',z(0,8));else if(a<12)single('tables',z(8,12));else pair('top','side',z(12,17),'俯拍','侧拍');}
if(chapter===1){prep(t,true);if(a<6)single('tables',z(0,6));else if(a<12)single('strip',z(6,12));else if(a<20)stripPair(z(12,20),t);else pair('strip','top',z(20,27),'挡条','俯拍','top');}
if(chapter===2){if(a<21.5)movement('top',a/21.5,t);else movement('side',(a-21.5)/21.5,t);}
if(chapter===3){if(a<5){prep(t,false);single('tables',z(0,5));}else if(a<14)tablesPair(z(5,14),t,true);else if(a<21)tablesPair(z(14,21),t,false);else{prep(t,false,0,0,true);single('grip',z(21,27));}}
if(chapter===4){let side=a<11?.87:.25;prep(t,false,0,side);if(a<6)single('sideRig',z(0,6));else if(a<18)pair('lamp','side',z(6,18),'工具','侧拍');else if(a<25)pair('top','side',z(18,25),'俯拍','侧拍');else single('lamp',z(25,29));}
if(chapter===5){prep(t,true,.47,.55,true);if(a<5)single('grip',z(0,5));else if(a<9)pair('top','side',z(5,9),'俯拍','侧拍');else single('pull',z(9,13));}return rec(n);};
