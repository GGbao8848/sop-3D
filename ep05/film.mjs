// EP05 / simulated incident replay. Deterministic, entirely vector-drawn.
const W=1440,H=1080,pi=Math.PI,tau=2*pi,clamp=x=>Math.max(0,Math.min(1,x)),
  ease=x=>{x=clamp(x);return x*x*(3-2*x)},mix=(a,b,u)=>a+(b-a)*u;
const snow='#f3f6f7',mint='#51f1c4',red='#ff5e54',gold='#ffbf5e',blue='#85d9ff',dim='#9ab7cc';
export function makeFilm(canvas,script){
  if(script.fictional!==true)throw Error('Only fictional events are supported');
  const g=canvas.getContext('2d',{alpha:false}),{targets,flashes,reviewStart,reveal}=script;
  const P=[[321,407],[720,407],[1119,407],[1119,651],[720,651],[321,651]];
  const pos=id=>P[targets.indexOf(id)];
  const font='"Noto Sans SC","Microsoft YaHei UI","Microsoft YaHei",sans-serif';
  function txt(s,x,y,sz,c=snow,b=700,a='left',latin=false){
    g.fillStyle=c;g.font=b+' '+sz+'px '+(latin?'"Bahnschrift","Arial",sans-serif':font);
    g.textAlign=a;g.textBaseline='middle';g.fillText(s,x,y);
  }
  function box(x,y,w,h,c,r=0,line=0){
    g.beginPath();g.roundRect(x,y,w,h,r);
    if(line){g.strokeStyle=c;g.lineWidth=line;g.stroke()}else{g.fillStyle=c;g.fill()}
  }
  function disc(x,y,r,c,line=0,s=0,e=tau){
    if(r<=0)return;g.beginPath();g.arc(x,y,r,s,e);
    if(line){g.lineWidth=line;g.strokeStyle=c;g.stroke()}else{g.fillStyle=c;g.fill()}
  }
  function seg(x,y,x2,y2,c,w=1){g.beginPath();g.moveTo(x,y);g.lineTo(x2,y2);g.lineWidth=w;g.strokeStyle=c;g.stroke()}
  function glow(x,y,r,c,v=1){
    const f=g.createRadialGradient(x,y,0,x,y,r);f.addColorStop(0,c);f.addColorStop(1,c+'00');
    g.save();g.globalAlpha*=v;g.fillStyle=f;g.fillRect(x-r,y-r,2*r,2*r);g.restore()
  }
  function gradient(x,y,x2,y2,colors){
    const f=g.createLinearGradient(x,y,x2,y2);colors.forEach((c,i)=>f.addColorStop(i/(colors.length-1),c));return f
  }
  function plate(y,c,stroke=false){
    const a=104,b=1336,h=484,d=43;
    g.beginPath();
    [[a+d,y],[b-d,y],[b,y+d],[b,y+h-d],[b-d,y+h],[a+d,y+h],[a,y+h-d],[a,y+d]].forEach(([x,y])=>g.lineTo(x,y));g.closePath();
    if(stroke){g.lineWidth=2;g.strokeStyle=c;g.stroke()}else{g.fillStyle=c;g.fill()}
  }
  function backdrop(){
    const c=document.createElement('canvas');c.width=W;c.height=H;
    box(0,0,W,H,gradient(0,0,W,H,['#0b1c2b','#09131d','#07111a']));
    glow(640,480,840,'#155270',.34);
    for(let i=0;i<=W;i+=40)seg(i,0,i,H,'#6794ad12',1);
    for(let i=0;i<=H;i+=40)seg(0,i,W,i,'#6794ad12',1);
    for(let i=0;i<3;i++){g.save();g.translate(87+i*16,50);g.transform(1,0,-.35,1,0,0);box(0,0,10,28,mint);g.restore()}
    txt('SOP   /   05',152,66,29,mint,700,'left',true);
    seg(316,51,316,79,'#557285',2);
    txt('双机位回放',340,65,26,dim,500);
    disc(1194,66,6,blue);txt('模拟演示',1356,65,27,blue,600,'right');
    seg(80,108,1360,108,'#385468',1.5);
    g.save();g.shadowColor='#000b';g.shadowBlur=40;g.shadowOffsetY=18;plate(306,'#020b13');g.restore();
    plate(306,'#355064',true);
    plate(288,gradient(105,288,1300,772,['#263c4c','#15293a','#213444','#142937']));plate(288,'#4f6f82',true);
    for(let y of [322,738])for(let x of [150,1290]){
      disc(x,y,13,'#0c1b25');disc(x,y,9,'#7791a0',2);seg(x-6,y+6,x+6,y-6,'#506c7b',3)
    }
    for(let x of [515,925])for(let y of [370,662]){
      box(x-49,y,98,24,'#496173',12);box(x-49,y-3,98,23,'#08141e',11)
    }
    for(let x=232;x<=1210;x+=16){
      const h=x%80===8?12:5;
      seg(x,290,x,290+h,'#7395a6a6',1.6);seg(x,769,x,769-h,'#7395a6a6',1.6)
    }
    g.setLineDash([6,12]);for(let y of [407,651])seg(144,y,1296,y,'#7da6c343',2);
    for(let x of [321,720,1119])seg(x,310,x,752,'#7da6c343',2);g.setLineDash([]);
    txt('06    /    SIM',719,532,24,'#66879c',650,'center',true);
    c.getContext('2d').drawImage(canvas,0,0);return c
  }
  const back=backdrop();
  function bolt(x,y,col,selected,t){
    g.save();g.translate(x,y);
    if(selected)glow(0,0,125,col,.35);
    disc(0,5,66,'#05141e');disc(0,0,63,'#102331');
    disc(0,0,62,col,selected?5:3);
    for(let i=0;i<4;i++)disc(0,0,72,col,3,t*.36+i*pi/2,t*.36+i*pi/2+.25);
    disc(0,3,48,gradient(-20,-50,14,40,['#070f17','#6d8593','#172833']));
    disc(0,-2,43,gradient(-32,-30,35,34,['#4e6979','#d7e2e6','#45647a','#152833','#96aebc']));
    disc(0,-3,36,'#1c3241');
    const poly=()=>{g.beginPath();for(let i=0;i<6;i++){const a=tau*i/6+pi/6;g.lineTo(32*Math.cos(a),32*Math.sin(a)-7)}g.closePath()};
    poly();g.fillStyle=gradient(-25,-30,29,14,['#fffeef','#94acbb','#688392']);g.fill();
    disc(0,-7,16,'#304859');disc(0,-7,12,gradient(-7,-14,9,7,['#071625','#657f8b']));
    g.restore()
  }
  function trace(x,y,u,v,color,t){
    g.save();g.lineCap='round';const a=mix(x,u,t),b=mix(y,v,t);
    seg(x,y,a,b,'#143d40',12);seg(x,y,a,b,color,4);
    if(t<1){glow(a,b,50,mint,.55);disc(a,b,6,snow)}g.restore()
  }
  function burst(x,y,c,k){
    if(k<0||k>=1)return;
    g.save();g.globalAlpha=1-k;
    disc(x,y,62+63*ease(k),c,4*(1-k)+1);
    for(let j=0;j<28;j++){
      const a=j*2.399,d=62+(25+43*Math.cos(j*17)**2)*ease(k);
      disc(x+Math.cos(a)*d,y+Math.sin(a)*d,3-k*2,c)
    }g.restore()
  }
  return function draw(t){
    const done=flashes.filter(f=>t>=f.second),last=done.at(-1),num=done.length,
       visited=new Set(done.map(f=>f.target)),review=t>=reviewStart,final=t>=reveal,
       active=final?'D':review?'C':last?.target;
    const age=last?t-last.second:99;
    g.drawImage(back,0,0);
    const color=final?gold:review?gold:snow;
    const header=final?'D 点还没检到':review?'两次都落在 C 点':'亮了几次，检了几处？';
    const enter=1-ease((t-(final?reveal:review?reviewStart:0))/.27);
    txt(header,79,187+enter*9,final?68:61,color,800);
    for(const [x,name,n,col] of [[959,'亮灯',num,red],[1260,'已检',visited.size,mint]]){
      txt(name,x-60,192,30,dim,600,'right');
      txt(String(n).padStart(2,'0'),x+8,195,86+(!review&&age<.25?9*(1-ease(age/.25)):0),col,750,'center',true)
    }
    seg(1055,150,1055,227,'#415d70',2);
    const sweep=(t*260)%1600-80;
    g.save();g.beginPath();g.rect(133,314,1174,434);g.clip();
    box(sweep-130,310,130,446,gradient(sweep-130,0,sweep,0,['#60e5ff00','#60e5ff12']));
    seg(sweep,310,sweep,756,'#6ce8ff35',2);g.restore();
    const rewind=(t-reviewStart)/.52;
    if(rewind>=0&&rewind<1){
      const m=1330-1220*ease(rewind);
      g.save();g.beginPath();g.rect(115,312,1210,444);g.clip();
      box(m,310,320,450,gradient(m,0,m+320,0,['#75e0ff55','#75e0ff00']));
      for(let i=0;i<3;i++)seg(m+i*14,310,m+i*14,760,'#a9eaff9a',4-i);
      g.restore()
    }
    for(let i=1;i<flashes.length;i++){
      const a=flashes[i-1],b=flashes[i];
      if(t<b.second-.55||a.target===b.target)continue;
      trace(...pos(a.target),...pos(b.target),review?'#4e968d':mint,ease((t-b.second+.55)/.55))
    }
    targets.forEach((id,i)=>{
      const [x,y]=P[i],cnt=done.filter(f=>f.target===id).length;
      const on=active===id,miss=final&&!cnt,twice=cnt>1;
      const c=miss||twice?gold:cnt?mint:'#7490a4';
      bolt(x,y,c,on,t);
      box(x-159,y-32,56,61,'#102331',15);
      txt(id,x-131,y+1,43,c,700,'center',true);
      if(on)burst(x,y,c,(t-(final?reveal:review?reviewStart:last.second))/.7);
      if(twice){
        const xx=x+64,yy=y-56;
        box(xx-6,yy-20,74,42,gold,21);
        txt('×2',xx+31,yy+3,29,'#211a0b',800,'center',true)
      }
      if(id==='C'&&review&&!final){
        for(const dt of [.52,1.36]){
          const age=t-reviewStart-dt;
          burst(x,y,gold,age/.68);
          if(age>=0&&age<.4)glow(x,y,85,gold,.98*(1-age/.4));
        }
      }
      if(miss){disc(x,y,85+4*Math.sin(t*6),gold,3);txt('漏检',x+103,y,32,gold,700)}
      if(on&&!review&&age<.42){glow(x,y,80,red,.78*(1-age/.42));disc(x,y-7,10,red)}
    });
    txt(review?'回看记录':'亮灯记录',83,907,30,snow,650);
    for(let i=0;i<flashes.length;i++){
      const hit=flashes[i],x=367+i*174,u=t-hit.second,dup=(i===2||i===3)&&review;
      const c=dup?gold:u>=0?mint:'#476071';
      box(x-73,847,146,120,dup?'#3a2d1c':'#10222f',14);
      box(x-73,847,146,120,c,14,dup?3:1.5);
      if(dup){
        const p=(t-reviewStart-(i===2?.52:1.36))/.61;
        if(p>=0&&p<1){
          g.save();g.globalAlpha=1-p;
          box(x-79,841,158,132,gold,18,5);
          glow(x,907,85,gold,.42);g.restore()
        }
      }
      txt(String(i+1).padStart(2,'0'),x-51,875,21,c,550,'left',true);
      if(u>=0){
        disc(x+46,874,6,red);if(u<.35)glow(x+46,874,40,red,1-u/.35);
        txt(hit.target,x,922-4*(1-ease(u/.17)),57,c,750,'center',true)
      }else{seg(x-21,923,x+21,923,c,3)}
    }
    if(review){const x=715;seg(x,978,x,989,gold,3);seg(x,989,x+174,989,gold,3);seg(x+174,978,x+174,989,gold,3)}
    const line=final?'6 次亮灯，只覆盖了 5 个位置':review?'第 3 次和第 4 次，位置相同':num===6?'六次都亮了，先别放行。':'每次亮灯，记下对应的编号';
    txt(line,720,1032,33,review?gold:snow,650,'center');
  }
}
