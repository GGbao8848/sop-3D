import {layout,timeline} from './layout.js';
import {V} from './parts.js';

const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
const smooth=(a,b,v)=>{const t=clamp((v-a)/(b-a));return t*t*(3-2*t)};
const {firstStud:ST_T0,step:ST_DUR,hitDelay}=timeline;
const {home,pressAngle,restAngle,clearance}=layout.tool;

// Seekable absolute-time motion: lifting and clearing the plate is separate
// from XY travel. This keeps the socket off the part during the return home.
export function createSequence(studs) {
  const SEQ_END=ST_T0+studs.length*ST_DUR;
  const studHit=i=>ST_T0+i*ST_DUR+hitDelay;
  const rest=()=>({i:-1,theta:restAngle,pos:V(...home),lift:0});
  function press(i,u) {
    const theta=pressAngle*smooth(.14,.34,u)*(1-smooth(.46,.62,u));
    const lift=clearance*(1-smooth(0,.14,u)+smooth(.62,.70,u));
    const pos=studs[i].base.clone();pos.y+=lift;
    return {i,theta,pos,lift};
  }
  function travel(a,b,u) {
    const t=smooth(.14,.86,u);
    const pos=a.pos.clone().lerp(b.pos,t);
    const high=studs[0].base.y+clearance;
    pos.y=a.pos.y+(high-a.pos.y)*smooth(0,.14,u)
          +(b.pos.y-high)*smooth(.86,1,u)+.009*Math.sin(Math.PI*t);
    const theta=a.theta*(1-smooth(0,.14,u))+b.theta*smooth(.86,1,u);
    return {i:t<.5?a.i:b.i,theta,pos,lift:pos.y-studs[0].base.y};
  }
  function sequence(t) {
    const n=clamp((t-ST_T0)/ST_DUR,0,studs.length-1e-6);
    const i=Math.floor(n),u=n-i;
    if(u<=.70||i===studs.length-1)return press(i,u);
    const p=smooth(.70,1,u);
    const pos=studs[i].base.clone().lerp(studs[i+1].base,p);
    const lift=clearance+.016*Math.sin(Math.PI*p);
    pos.y+=lift;
    return {i:p<.5?i:i+1,theta:0,lift,pos};
  }
  function toolState(t) {
    if(t<34)return rest();
    if(t<35.5)return travel(rest(),press(0,0),(t-34)/1.5);
    if(t<37.5)return press(0,.62*smooth(35.5,37.5,t));
    if(t<39.5)return press(0,.62);
    if(t<41)return travel(press(0,.62),rest(),(t-39.5)/1.5);
    if(t<79.5)return rest();
    if(t<80.5)return travel(rest(),press(0,.50),t-79.5);
    if(t<95)return press(0,.50);
    if(t<96)return press(0,.50*(1-smooth(95,96,t)));
    if(t<=SEQ_END)return sequence(t);
    if(t<SEQ_END+1.3)return travel(sequence(SEQ_END),rest(),(t-SEQ_END)/1.3);
    return rest();
  }
  function ledOn(t) {
    if (t >= 37.5 && t < 39.2) return true;
    if (t >= 88.0 && t < 90.0) return true;
    for (let i = 0; i < studs.length; i++) {
      const h = studHit(i);
      if (t >= h && t < h + 0.85) return true;
    }
    return false;
  }

  return {SEQ_END,studHit,toolState,ledOn};
}
