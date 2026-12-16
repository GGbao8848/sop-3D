"""EP07 / director cut. Editorial layer over locked approved Three.js footage."""
from __future__ import annotations
import sys, os, json, argparse, math, csv, hashlib, functools, subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
base=Path(os.environ.get('EP07_BASE', str(here.parent/'ep07'))).resolve()
sys.path.insert(0,str(base));os.chdir(str(base))
from explainer import *
from drawing import rgb
from functools import lru_cache
D=json.loads((here/'director_timeline.json').read_text(encoding='utf-8'))
FPS=int(D['fps']);N=round(D['duration']*FPS)
TECH=os.getenv('SHOW_TECH','1')=='1'
LOG=os.getenv('SHOW_LOG','0')=='1'
ink2,canvas2,board,teal2,blue4,gray4,red3,am,white2=map(rgb,['10161c','081420','142631','74edd1','375869','a8bbc5','ff665c','ffce70','f3f5f2'])
glow=(217,238,62)
def glowmask(im,y0=.56,y1=1.0,strength=.7):
 a=bgmask(y0,y1,strength)
 im[:]=cv.multiply(im,a, dtype=cv.CV_8U)
@lru_cache(12)
def bgmask(y0,y1,s):
 p=np.linspace(0,1,S,dtype=np.float32)
 p=np.clip(np.divide(p-y0,y1-y0),0,1)
 coef=(1-s*p*p).reshape((S,1,1))
 return np.repeat(np.repeat(coef,S,axis=1),3,axis=2)
def headline(im,l,x=32,y=63,size=28,fg=white2):
 text(im,l,x,y,size,fg,'l',edge=.95)
def lower(im,t):
 if os.getenv('SUBS','1')!='1':return
 for a,b,s in D['lines']:
  if a<=t<b:
   glowmask(im,.76,1,.69)
   text(im,s,270,491,24,white2,edge=1.35)
   return
def safe_title(im,s,tagtext='三维模拟'):
 vign(im,True)
 text(im,s,29,33,15,white,'l',edge=.65)
 text(im,tagtext,512,33,12.5,white,'r',False,edge=.65)
def frame_synced(view,idx):
 # two-top (t0=103.44) and opening (t0=103.00), offset ~26.4 frames.
 n=max(0,min(77,int(round(idx))))
 return ('two-top',n) if view=='top' else ('opening',int(round(n+(103.44-103)*60)))
def match_cam(view,idx,level=1.0,px=None,py=None):
 k,n=frame_synced(view,idx)
 im,d=frame(k,n)
 meta=np.array(d['pin'][2])*.5
 return cam(k,n,level,meta[0],meta[1],px or meta[0],py or meta[1])
def iris_box(im,p,r,c=teal2,q=1):
 x,y=p
 r=int(lerp(r+6,r,out(q)))
 box4(im,x-r,y-r,2*r,2*r,c,2,min(12,r))
def ticket(im,x,y,state='wait',n='03',size=82,pulse=-1):
 c={'wait':am,'pass':teal2,'dark':ash2}[state]
 if pulse>=0 and pulse<.4:
  widen=14*out(pulse/.4)
  rr(im,x-widen/2,y-widen/2,size+widen,size*.63+widen,16,blue4)
 panel(im,x-6,y-5,size+12,size*.63+46,12,.93,ink2)
 rr(im,x,y,size,size*.63,9,c)
 text(im,n,x+size*.5,y+size*.315,28 if size>70 else 22,ink2)
 text(im,{'wait':'待确认','pass':'已确认','dark':'不计入'}[state],x+size*.5,y+size*.63+16,14,c)
def wedge(im,shape,col,opacity=1):
 a=np.array([P(p) for p in shape],np.int32)
 if opacity==1:cv.fillConvexPoly(im,a,col,A);return
 fx=im.copy();cv.fillConvexPoly(fx,a,col,A);im[:]=mix(im,fx,opacity)
def pair_split(idx,t,mode=0):
 top,d=match_cam('top',idx,1.20,244,211)
 sid,b=match_cam('side',idx,1.32,316,299)
 im=np.full_like(top,ink2)
 seam=218+12*ease(t,0,.6)-4*ease(t,1.2,2.6)
 paste(im,crop(top,84,232),0,0,540,seam)
 paste(im,crop(sid,128,296),0,seam+2,540,296)
 tag(im,'俯拍 · 编号',19,29,white,ink2,14)
 tag(im,'侧拍 · 找灯',19,seam+24,white,ink2,14)
 p=d['pin'][2]*np.array([1,seam/232])+np.array([0,-84*seam/232])
 iris_box(im,p,24,white2,t/.3)
 lamp=b['lamp']+np.array([0,seam+2-128])
 if b['led']:iris_box(im,lamp,19,red3,t/.3)
 return im,(p,lamp)
def hook_direct(t):
 # One continuous native-time press, same frame clock at every cut.
 i=round(t*60)
 if t<.54:
  im,d=match_cam('side',i,2.12,276,341)
  safe_title(im,'侧拍 · 同一次检测')
  if d['led']:
   iris_box(im,d['lamp'],19,red3,t/.26)
  return im
 if t<1.18:
  im,d=match_cam('top',i,1.82,276,341)
  safe_title(im,'俯拍 · 同一次检测')
  iris_box(im,d['pin'][2],27,white2,(t-.54)/.16)
  return im
 if t<2.32:
  im,d=match_cam('side',i,1.68,288,321)
  safe_title(im,'认到工具，也认到亮灯')
  ticket(im,400,320)
  if d['led']:iris_box(im,d['lamp'],18,red3,(t-1.18)/.22)
  # An isolated image is deliberately held after the source action is over.
  return im
 j=31+round(21*ease(t,2.32,4.24))
 im,(p,q)=pair_split(j,t-2.32)
 ticket(im,408,343,'wait','03',pulse=t-2.32)
 k=ease(t,2.46,3.14)
 if k>0:
  y=93-7*k;x0=p[0];x1=min(390,x0+75*k)
  line(im,(x0+10,p[1]-20),(x0+22,y),white2,1.35)
  if x1>x0+22:line(im,(x0+22,y),(x1,y),white2,1.35)
  if k>.69:tag(im,'同一次动作',x1+10,y,white2,ink2,14)
 return im
def chat_card(t,n):
 # Cut from the exact prior image into these recreated prompts, not a fake task history.
 bg,d=match_cam('side',31,1.17,282,307)
 bg=cv.convertScaleAbs(mix(bg,blur(bg,10),.68),alpha=.67,beta=5)
 slide=1-out(t/.36)
 dx=round(slide*21)
 h=381 if n==1 else 329
 panel(bg,27+dx,68,486,h,21,.90,white2)
 x=48+dx
 text(bg,'我发给 Codex',x,95,17,ink2,'l')
 text(bg,'对话重构',486+dx,95,12,ash,'r',False)
 line(bg,(x,114),(494+dx,114),rgb('d5dedb'),1)
 if n==1:
  # Readable two-message thread, source thumb shows the subject, reveal whole words quickly.
  raw,dm=match_cam('side',32,1.24,282,303)
  rr(bg,232+dx,125,258,73,11,rgb('e0e7e4'))
  roundpaste(bg,crop(raw,122,330),239+dx,132,89,59,7)
  text(bg,'双机位 · 同一次动作',341+dx,148,14,ink2,'l')
  text(bg,'源画面来自三维分镜',341+dx,174,12,ash,'l',False)
  if t>.42:
   rr(bg,134+dx,210,356,77,13,rgb('e8eeeb'))
   text(bg,'同一次动作，两路对着查。',151+dx,236,19,ink2,'l')
   text(bg,'别拿俯拍抬手当侧拍的结束。',151+dx,262,18,ink2,'l')
  if t>2.05:
   text(bg,'Codex',x,318,14,teal,'l')
   line(bg,(x,339),(x,367),rgb('bacac4'),1.6)
   text(bg,'把这次灯看完，再把两路证据对上。',x+14,352,18,ink2,'l',False)
 else:
  if t>.22:
   rr(bg,111+dx,137,380,77,15,rgb('e8eeeb'))
   text(bg,'用同一段录像验，别只挑成功片段。',126+dx,162,18,ink2,'l')
   text(bg,'看不清、重复查、查错颗，各跑一次。',126+dx,188,18,ink2,'l')
  if t>1.45:
   text(bg,'Codex',x,256,14,teal,'l')
   line(bg,(x,279),(x,308),rgb('bacac4'),1.6)
   text(bg,'三种情况分开给结果，保留原录像。',x+14,292,18,ink2,'l',False)
 return bg
def start_direct(t):
 im,d=cam('wide-reference',0,1+.09*ease(t,0,5.2),252,218,252,220)
 safe_title(im,'一次开始  /  逐件记录')
 # Preserve scene motion stage, including operator and console; pointer deliberately illustrative.
 if t<2.75:
  x=270;y=337
  rr(im,x-90,y-23,180,46,22,white2 if t<.93 else teal2)
  text(im,'开始' if t<.93 else '运行中',x,y,23,ink2)
  a=ease(t,.18,.95)
  pointer(im,420-88*a,398-45*a,t-.93)
 else:
  im,d=cam('lift',0,1.015,254,269,254,269)
  safe_title(im,'俯拍 · 工件放稳')
  iris_box(im,(253,271),52,white2,(t-2.75)/.24)
  tag(im,'第 1 轮',27,110,ink2,teal2,17)
  band(im,367,())
 return im
def lamp_direct(t):
 # Progressive crop keeps workpiece context, then ends on a true close detail.
 i=round(t*60) if t<1.1 else 38+round(ease(t,1.1,2.1)*20)
 i=min(i,58)
 im,d=match_cam('side',i,1.09+.71*ease(t,.51,2.6),301,319)
 safe_title(im,'识别工具 → 找灯区')
 lo,up=d['lower'],d['upper']
 if t<4.28:
  x0,y0=min(lo[0],up[0])-31,up[1]-36
  x1,y1=max(lo[0],up[0])+36,lo[1]+24
  box4(im,x0,y0,x1-x0,y1-y0,teal2,2.15,17)
  if t>2.35:tag(im,'工具框',max(19,x0-17),max(85,y0-30),ink2,teal2,14)
 if t>2.65:
  p=d['lamp'];iris_box(im,p,20,red3 if d['led'] else white2,(t-2.65)/.42)
 if t>4.07:
  raw,dest=match_cam('side',i,3.63,d['lamp'][0]-28,214)
  x,y=dest['lamp']
  sl=np.empty_like(im)
  # crop by active light's physical projection; sample is made larger but not recolored.
  f=raw[max(0,Q(y-36)):min(S,Q(y+36)),max(0,Q(x-49)):min(S,Q(x+49))]
  if f.size:
   o=out((t-4.07)/.44);left=380+15*(1-o);top=239
   panel(im,left-11,top-10,123,123,13,.9,night)
   roundpaste(im,f,left,top,100,100,7)
   iris_box(im,(left+50,top+50),22,red3,t-4.07)
   text(im,'只看这个小区',left+50,top+124,15,white2,edge=.75)
 return im

def closeshot_at(t):
 im,d=match_cam('side',36,1.23+.14*ease(t,0,7),275,265)
 return im
@lru_cache(24)
def tiles(view,j):
 # Samples are from the same motion, both at the requested center ± 1/25-second.
 k,n=frame_synced(view,36+round((j-4)*FPS/25))
 raw,obj=frame(k,n)
 center=np.array(obj['pin'][2])
 h=196 if view=='top' else 265
 w=160 if view=='top' else 150
 cx,cy=map(int,center)
 cy-=28 if view=='top' else 77
 cut=raw[max(0,cy-h//2):min(raw.shape[0],cy+h//2),max(0,cx-w//2):min(raw.shape[1],cx+w//2)]
 return cut.copy()
def episode_direct(t):
 im,d=match_cam('side',max(0,min(77,round(6+t*10))),1.39,290,261)
 safe_title(im,'哪一刻，才算这一轮亮灯结束')
 # Keep actual light physically visible above the graphic. Below is abstract episode evidence.
 panel(im,24,263,492,166,16,.93,night)
 broken=t<3.8
 start=0 if broken else 3.8
 text(im,'原来：俯拍抬手，会提前掐断' if broken else '改成：侧拍把同一次亮灯看完',48,293,20,white2,'l')
 x0=53;y=342;w=30
 pulse=[0,1,1,0,1,1,1,0,1,0,0,0,0,0]
 head=round(ease(t,start+.22,start+(2.3 if broken else 3.5))*(5 if broken else 13))
 for j,s in enumerate(pulse):
  x=x0+j*w
  c=red3 if s and j<=head else (blue4 if j<=head else rgb('0f1c28'))
  rr(im,x,y-12,22,24,5,c)
  if j<=head and s:circle(im,(x+11,y),2.55,white2)
  if j==head:line(im,(x+11,y-24),(x+11,y-14),white2,2)
 if broken and t>1.55:
  x=x0+5*w
  line(im,(x,y-24),(x,y+26),am,2)
  text(im,'亮灯证据还没收完',49,396,16,am,'l')
 elif not broken:
  a=x0+w;b=min(x0+8*w+22,x0+30*head+22)
  if b>a:
   line(im,(a,y+21),(b,y+21),red3,2)
   line(im,(a,y+21),(a,y+16),red3,2)
   line(im,(b,y+21),(b,y+16),red3,2)
  if TECH:
   body=D['evidence']['min'] if t<7.18 else '短间断能容忍；无灯约 0.28 秒后收尾'
   if t>=8.33:body=D['evidence']['fallback']
  else: body='允许短断；但要把这一次的灯收完整'
  text(im,body,49,396,16,muted,'l')
 return im
def ribbon_direct(t):
 im,d=match_cam('side',36,1.04+.09*ease(t,0,11),285,294)
 im=mix(im,blur(im,8),.60)
 safe_title(im,'两路画面，用同一个时间中心')
 tileW=45; gap=5; xM=270; h=83
 panel(im,16,82,508,362,16,.94,night)
 text(im,'这次侧拍亮灯的中间一刻',270,113,21,white2)
 layer=im.copy()
 # A moving scan mask turns 9 matched evidence pairs into one readable rail.
 # At rest, the fourth-before through fourth-after columns are always present.
 drift=77*(1-ease(t,.18,2.66))
 scan=64+430*ease(t,1.42,5.10)
 yy0=159;yy1=284
 for j in range(9):
  x=xM+(j-4)*(tileW+gap)-tileW/2+drift
  for k,view in enumerate(['top','side']):
   yy=yy1 if k else yy0
   tile=tiles(view,j)
   if math.floor(x)<43 or math.ceil(x+tileW)>506:continue
   rr(layer,x-1,yy-2,tileW+2,h+4,6,blue4)
   roundpaste(layer,tile,x,yy,tileW,h,5)
   if x+tileW>scan:
    mask=min(tileW,max(x+tileW-scan,0))
    if mask>0.2:
     a,b=Q(x+tileW-mask),Q(x+tileW);row=layer[Q(yy):Q(yy+h),a:b]
     row[:]=cv.convertScaleAbs(row,alpha=lerp(.32,.8,ease(t,4.3,5.3)))
   if t>2.65 and j==4:
    box4(layer,x-2,yy-4,tileW+4,h+8,teal2,2.2,8)
  if t>5.18:
   text(layer,('+' if j>4 else '')+str(j-4),x+tileW*.5,267,13 if j!=4 else 16,teal2 if j==4 else ash2)
 # hard clipped edges preserve the outer design, rails slide through the matte not snap.
 im[Q(145):Q(376),Q(45):Q(505)]=layer[Q(145):Q(376),Q(45):Q(505)]
 for s,y in [('俯',199),('侧',324)]:
  tag(im,s,22,y,white,night,13)
 if t<5.05:
  for yy in (yy0, yy1):
   line(im,(scan,yy-10),(scan,yy+h+9),white2,1.55)
   circle(im,(scan,yy-11),3,teal2)
 if t>2.32:
  hh=out((t-2.32)/.4)
  line(im,(270,124),(270,146),teal2,2)
  line(im,(270,243),(270,249+29*hh),teal2,2)
  line(im,(270,374),(270,383),teal2,2)
 if TECH:
  body=D['evidence']['window'] if t<7.87 else D['evidence']['queue']
  text(im,body,270,411,17,teal2 if t>=7.87 else muted)
 elif t>3.2:text(im,'两路对着看，别从手抬起来开始算',270,413,18,muted)
 return im
def payoff(t):
 # Return to the very same bolt from the opening. UI alone flips, never the part material.
 sw=t>=1.05
 im,d=match_cam('side' if sw else 'top',int(25+t*14),1.64 if sw else 1.63,244,307)
 safe_title(im,'同一颗 03 · 对上这次证据')
 if sw and d['led']:iris_box(im,d['lamp'],17,red3,t-1.05)
 iris_box(im,d['pin'][2],31,teal2 if t>=1.65 else white2,t-1.05 if sw else t)
 ticket(im,393,303,'pass' if t>=1.65 else 'wait','03',93,t-1.65)
 if t>2.77:tag(im,'待检点和亮灯对上',20,122,ink2,teal2,17)
 return im
@lru_cache(4)
def distract_source():
 # Frame belongs to the same exact fictional stud geometry and approved side lens.
 import cv2
 root=Path(os.getenv('EP07_ALT',str(base.parent/'ep06_straight'/'rush')))
 p=root/'four-confirm-0000.jpg'
 if not p.exists():
  p=here/'extra'/'four-confirm-0000.jpg'
 img=cv.imread(str(p))
 assert img is not None,"missing approved EP06 non-target study"
 x=310;y=330;z=1.33
 out=cv.warpAffine(img,np.float32([[z*F/2,0,Q(270-z*x)],[0,z*F/2,Q(262-z*y)]]),(S,S),borderMode=cv.BORDER_REPLICATE)
 return out
def exceptions(t):
 if t<3.82:return chat_card(t,2)
 if t<5.15:
  j=12+round((t-3.82)*14)
  _,m=frame('zero-top',min(30,j))
  px,py=np.array(m['pin'][0])*.5
  im,d=cam('zero-top',min(30,j),1.28,px,py,263,302)
  safe_title(im,'用同一段录像复验  /  01')
  iris_box(im,d['pin'][0],27,white2,t-3.82)
  ticket(im,400,331,'wait','01')
  tag(im,'证据没对上',22,100,white2,ink2,16)
 elif t<6.88:
  im,d=match_cam('side',36+round((t-5.15)*17),1.58,240,311)
  safe_title(im,'用同一段录像复验  /  02')
  ticket(im,400,331,'pass','03')
  tag(im,'03 已有记录',22,100,ink2,teal2,16)
  if t<5.61:
   iris_box(im,d['pin'][2],26,teal2,t-5.15)
 else:
  im=distract_source().copy()
  safe_title(im,'用同一段录像复验  /  03')
  ticket(im,400,331,'dark','—')
  tag(im,'这颗不在待检清单',22,100,white2,ink2,16)
 return im
def transfer(t):
 # Real action: glove and latch move together. Cut only after held latch is open.
 if t<49/60:
  im,d=cam('unclamp',min(48,round(t*FPS)),1.13,280,277,282,269)
  safe_title(im,'换件  /  先松夹具')
  return im
 if t<2.0:
  im,d=cam('carry',min(70,round((t-49/60)*FPS)))
  safe_title(im,'换件  /  再拿走工件')
  return im
 if t<7.65:
  im,d=cam('carry',70)
  safe_title(im,'当前轮结束，结果照实存')
  z=out((t-2)/.50); y=173+33*(1-z)
  panel(im,18,y,504,157,17,.94,night)
  text(im,'第 1 轮 · 未查完',40,y+30,23,white2,'l')
  text(im,'照实归档',498,y+30,17,am,'r')
  band(im,y+62,(0,1,2),.99)
  line(im,(45,y+123),(494,y+123),blue4,1.0)
  if t>4.15:text(im,'可把原录像调出来，不靠绿格猜',270,y+139,15,muted)
  return im
 if t<8.84:
  j=max(0,min(70,70-round((t-7.65)*FPS)))
  im,d=cam('carry',j)
  safe_title(im,'确认新件到位')
  return im
 im,d=cam('carry',0)
 safe_title(im,'新件放稳  /  第 2 轮')
 p=out((t-8.84)/.28)
 band(im,387+12*(1-p),())
 tag(im,'这一轮重新记',22,101,ink2,teal2,17)
 if t>=10.6:
  panel(im,20,104,510,262,17,.92,night)
  text(im,'第 1 轮结果   /   原录像可复核',53,135,20,white2,'l')
  v,d=match_cam('side',int(14+(t-10.6)*31),1.58,256,267)
  roundpaste(im,crop(v,120,255),42,164,283,155,7)
  line(im,(49,330),(317,330),blue4,1.4)
  pos=49+(317-49)*ease(t,10.62,12.7);line(im,(49,330),(pos,330),teal2,1.6);circle(im,(pos,330),4.25,teal2)
  text(im,'设计目标',344,179,15,am,'l')
  text(im,'俯拍主判',344,218,19,white2,'l')
  text(im,'侧拍辅助',344,249,18,muted,'l')
  text(im,'当前仍参考两路',344,311,13,ash2,'l')
 return im
def field_card(t):
 im,d=cam('wide-reference',0,1.04+.08*ease(t,0,7),263,220,269,215)
 safe_title(im,'现场记录  /  画面为三维模拟')
 panel(im,24,253,492,170,16,.94,night)
 if LOG:
  text(im,'两段 102 录像 · 日志动作到判绿',270,280,19,white2)
  text(im,D['evidence']['log'],270,334,28,teal2)
  text(im,'相机设置也变了；并非实际屏幕计时',270,383,15,am)
 else:
  text(im,'两轮记录，并不是全过',270,280,21,white2)
  for n,x in enumerate([157,381]):
   reveal=out((t-.2-n*.29)/.38)
   a=['第 1 轮','第 2 轮'][n]
   b=['10 / 11','11 / 11'][n]
   text(im,a,x,312,14,muted,alpha=reveal)
   text(im,b,x,352,30,white2,alpha=reveal)
  if t>1.3:text(im,'P01 有一次待确认，留着复核',270,390,17,am)
 return im
def close_direct(t):
 im,d=cam('wide-reference',0,1.13-.12*ease(t,0,4.6),265,210,258,205)
 # One line at a time. These are creative signposts, not an additional dashboard.
 a=ease(t,0,.58);panel(im,24,255+15*(1-a),490,131,16,.91,night)
 text(im,'模型找工具',45,283,27,white2,'l')
 text(im,'我把判断规则写清楚，再拿录像验',45,326,20,teal2,'l')
 if t>1.82:text(im,'用 AI，不等于每段时序都要训练 LSTM',45,358,15,muted,'l')
 return im
def route(i):
 t=i/FPS
 if t<5:im=hook_direct(t)
 elif t<12:
  if t<10.70:im=chat_card(t-5,1)
  else:im=pair_split(34+round(10*(t-10.7)),t-10.7)[0]
 elif t<17.2:im=start_direct(t-12)
 elif t<25:im=lamp_direct(t-17.2)
 elif t<34:im=episode_direct(t-25)
 elif t<45:im=ribbon_direct(t-34)
 elif t<50.3:im=payoff(t-45)
 elif t<59:im=exceptions(t-50.3)
 elif t<71.8:im=transfer(t-59)
 elif t<78.8:im=field_card(t-71.8)
 else:im=close_direct(t-78.8)
 lower(im,t)
 return im
def main():
 p=argparse.ArgumentParser();p.add_argument('--start',type=float,default=0);p.add_argument('--end',type=float,default=D['duration']);p.add_argument('--fps',type=int,default=60);p.add_argument('--out',required=True);p.add_argument('--sheet',action='store_true')
 q=p.parse_args();fn=Path(q.out); fn=fn if fn.is_absolute() else here/fn
 if q.sheet:
  times=[.35,.82,1.6,2.65,4.8,5.85,8.42,11.1,13.23,15.79,19.29,22.49,25.2,28.58,32.1,34.27,36.10,39.63,43.22,45.73,47.02,49.82,51.60,54.78,56.27,58.01,59.52,60.45,63.7,67.63,69.46,71.4,74.33,81.1]
  w=220;h=239;cols=5
  sheet=np.full((math.ceil(len(times)/cols)*h,cols*w,3),23,np.uint8)
  for j,t in enumerate(times):
   xx,yy=j%cols*w,j//cols*h
   img=route(round(t*FPS));sheet[yy:yy+w,xx:xx+w]=cv.resize(img,(w,w),interpolation=cv.INTER_AREA)
   cv.putText(sheet,f'{t:05.2f}',(xx+5,yy+w+14),cv.FONT_HERSHEY_SIMPLEX,.37,(255,255,255),1,cv.LINE_AA)
  cv.imwrite(str(fn),sheet,[cv.IMWRITE_JPEG_QUALITY,90]);return
 kf=','.join(str(a-q.start) for a,b,l in D['chapters'] if q.start<=a<q.end)
 args=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-video_size',f'{S}x{S}','-framerate',str(q.fps),'-pixel_format','bgr24','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']+(['-force_key_frames',kf] if kf else [])+['-movflags','+faststart',str(fn)]
 pipe=subprocess.Popen(args,stdin=subprocess.PIPE)
 for i in range(round(q.start*FPS),round(q.end*FPS),FPS//q.fps):
  pipe.stdin.write(route(i).tobytes())
  if i%(FPS*4)==0:print(f'{i/FPS:.2f}/{q.end:g}',flush=True)
 pipe.stdin.close(); assert pipe.wait()==0
if __name__=='__main__':main()

