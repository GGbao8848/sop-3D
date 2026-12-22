// Extra camera coverage for the creator's own edited narration. Seconds below are scene time,
// never copied or repeated image frames. These shots run only in the voice B-roll exporter.
const beforeExtra=config;
config=function(name,k,w,h){
 if(!name.startsWith('vo:'))return beforeExtra(name,k,w,h);
 R.camG.visible=R.cam2.visible=R.rig.visible=R.cam2Stand.visible=mount.visible=true;
 let p,aim,f;const xyz=(a,b)=>V(a).lerp(V(b),e4(k));
 if(name==='vo:right'){p=xyz([2.88,2.40,4.38],[2.37,2.15,4.08]);aim=xyz([1.08,1.15,-.02],[.73,1.12,.08]);f=49-2*k;}
 if(name==='vo:work'){p=xyz([-2.05,1.83,2.20],[-1.48,1.62,1.87]);aim=world.tool.clone().multiplyScalar(.57).add(V([.02,.52,.16]));f=43-3*k;}
 if(name==='vo:desk'){p=xyz([2.95,1.75,2.45],[2.52,1.83,2.11]);aim=xyz([1.78,1.04,-.04],[1.23,1.06,.03]);f=49-2*k;}
 if(name==='vo:table'){p=xyz([1.45,2.15,1.79],[.84,1.95,1.61]);aim=world.tool.clone().multiplyScalar(.54).add(V([.02,.49,.21]));f=41-2*k;}
 if(name==='vo:end'){p=xyz([-1.68,1.87,2.55],[-.88,2.15,3.05]);aim=xyz([.01,1.13,.21],[.43,1.15,.12]);f=44+2*k;}
 if(!p)throw Error(name);camera.up.copy(Y);camera.position.copy(p);camera.lookAt(aim);camera.aspect=w/h;camera.fov=f;camera.updateProjectionMatrix();camera.updateMatrixWorld();return {p,aim,f};
};
window.spokenBroll=(mode,n)=>{const a=n/60;out.width=out.height=1080;clear();
 if(mode==='intro'){chapter=0;prep(109.25+a*.62,false,0,0);if(a<6.6)single('vo:right',a/6.6);else if(a<16.6)single('vo:work',(a-6.6)/10);else single('vo:desk',Math.min(1,(a-16.6)/8));}
 else if(mode==='background'){chapter=3;prep(100.75+a*.65,false,0,0,true);single('vo:table',Math.min(1,a/14));}
 else if(mode==='end'){chapter=5;prep(119.1+a*.61,true,.45,.58,true);single('vo:end',Math.min(1,a/15));}
 else throw Error(mode);return rec(n);};
