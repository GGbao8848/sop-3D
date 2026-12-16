"""EP07 V3 · recreate the rule fault and prove the change with identical replay plates."""
from __future__ import annotations
import sys,os,math,json,functools,pathlib,subprocess as sp
V3ROOT=pathlib.Path(__file__).resolve().parent
PREV=pathlib.Path(os.getenv('EP07_DIRECTOR',V3ROOT.parent/'ep07_director')).resolve()
sys.path.insert(0,str(PREV))
from director import *
from director import route as director_route
V3=json.loads((V3ROOT/'v3_timeline.json').read_text(encoding='utf-8'))
SAME=V3['restore']
@lru_cache(18)
def core_plate(k,n):
 stem=V3ROOT/'rush'/f'{k}-{n:04}'
 pic=cv.imread(str(stem)+'.jpg');assert pic is not None,str(stem)
 d=json.loads(stem.with_suffix('.json').read_text())
 assert d['rigidStuds'] and abs(d['axisErrorDegrees'])<1e-4
 return pic,d
def fresh(k,n,z=1,x=270,y=270,px=270,py=270):
 im,d=core_plate(k,n);ax=px-z*x;ay=py-z*y
 im=im.copy() if (z,ax,ay,S)==(1,0,0,1080) else cv.warpAffine(im,np.float32([[z*F/2,0,Q(ax)],[0,z*F/2,Q(ay)]]),(S,S),borderMode=cv.BORDER_REPLICATE)
 w={c:np.array(d[c])*z/2+np.array([ax,ay]) for c in ['pin','tip','lamp','lower','upper']}
 w['led']=d['led'];w['t']=d['t'];return im,w
def phase(u):return min(95,max(0,round(60*u)))
def composited_plates(n,u=0):
 """This exact function drives old and fixed, same frame cache, crop & lighting."""
 zoom=.066*ease(u,2.41,4.7)
 t,dt=fresh('replayTop',n,1.07+zoom,253,265,269,264)
 s,ds=fresh('replaySide',n,1.33+zoom,298,249,292,260)
 result=np.full_like(t,night)
 paste(result,crop(t,180,166),0,62,540,166)
 paste(result,crop(s,181,192),0,231,540,192)
 dt={k:val+np.array([0,62-180]) for k,val in dt.items() if isinstance(val,np.ndarray)}
 ds={k:val+np.array([0,231-181]) for k,val in ds.items() if isinstance(val,np.ndarray)}
 return result,dt,ds
@lru_cache(1)
def led():
 return [json.loads((V3ROOT/'rush'/f'replaySide-{j:04}.json').read_text())['led'] for j in range(96)]
def light_ticks(im,fix,n,x=21,y=388):
 # Each rectangle summarizes a sampled part of the illustrated red-light episode.
 states=[0,18,29,37,46,56,64,74,83,88]
 for i,j in enumerate(states):
  color=blue4
  active=j<=n and led()[j]
  if active:
   if fix or j<60:color=red3
   else:color=rgb('394c56')
  rr(im,x+i*16,y,12,12,3,color)
  if not fix and n>=60 and active and j>=60:
   line(im,(x+i*16+2,y+2),(x+i*16+10,y+10),red3,1.3)
 if n>=60 and not fix:
  p=next(i for i,s in enumerate(states) if s>=60)
  line(im,(x+p*16-3,y-4),(x+p*16-3,y+16),am,1.8)
def row_v3(im,fix,u,y=433):
 ready=fix and u>=1.87
 for j in range(11):
  x=21+j*46
  c=teal2 if j==2 and ready else (am if j==2 else rgb('263842'))
  is3=j==2; e=out((u-1.87)/.32)
  a=(1-e)*3.5 if ready and is3 else 0
  if a:rr(im,x-3,y-3,45,40,7,teal2)
  rr(im,x,y-a,39,35,6,c)
  text(im,f'{j+1:02}',x+19.5,y+17.5-a,20 if is3 else 16,ink2 if is3 else ash2)
def replay(u,fix,preview=True):
 n=phase(u)
 im,top,side=composited_plates(n,u)
 rr(im,0,0,540,62,0,glass)
 text(im,'修后' if fix else '旧版',26,29,27,teal2 if fix else am,'l')
 text(im,'同一动作 · 规则修前/修后示意',511,30,14,white2,'r')
 topS='俯拍 · 找到 03'
 if n>=60:topS='俯拍 · 保留点位' if fix else '俯拍 · 提早收掉'
 tag(im,topS,14,88,white2,night,14)
 p=top['pin'][2];iris_box(im,p,19,teal2 if fix else white2,u/.15)
 lo,up=side['lower'],side['upper']
 x0=max(5,min(lo[0],up[0])-23);x2=max(lo[0],up[0])+29
 y0=max(235,up[1]-22);h=min(422,lo[1]+17)-y0
 if h>15:box4(im,x0,y0,x2-x0,h,teal2,2.0,12)
 status='侧拍 · 仍在看灯' if n<88 else '侧拍 · 本次灯已结束'
 if led()[n]:
  iris_box(im,side['lamp'],16,red3,(u-.25)/.16)
  if n>=60:status='侧拍 · 红灯仍亮'
 tag(im,status,14,256,white2,night,14)
 if n>=20:
  panel(im,15,332,196,78,10,.90)
  if n<60:
   s='正在看这次亮灯'
  elif n<83:
   s='保留后半段红帧' if fix else '后半段红帧被截掉'
  else:
   s='同一次亮灯已收齐' if fix else '侧拍亮过，但没记全'
  text(im,s,24,354,14,teal2 if (n>=60 and fix) else white2,'l')
  light_ticks(im,fix,n,24,376)
 row_v3(im,fix,u)
 if u>=1.88:
  text(im,'这颗才记上' if fix else '这一颗没记上',270,505,25,teal2 if fix else am,edge=1.45)
 else:
  text(im,'先收完侧拍亮灯，再对俯拍' if fix else '工具认到了，为什么这一格还黄？',270,503,21,white2,edge=1.0)
 return im
def first_chat(t):
 still=replay(2.25,False)
 still=cv.convertScaleAbs(mix(still,blur(still,10),.79),alpha=.66,beta=10)
 im=still.copy()
 y0=49+16*(1-out(t/.29))
 rr(im,31,y0+7,483,431,15,ink2)
 rr(im,27,y0,485,431,16,white2)
 text(im,'我发给 Codex',49,y0+32,22,ink2,'l')
 text(im,'对话重构',490,y0+32,13,ash,'r')
 line(im,(49,y0+56),(490,y0+56),rgb('c8d6d2'),1)
 if t>.1:
  # Same image seen before, attached, not a substitute "clean clip".
  pic,_=fresh('replaySide',67,1.27)
  rr(im,238,y0+76,248,70,12,rgb('e0e9e6'))
  roundpaste(im,crop(pic,123,282),246,y0+83,85,56,7)
  text(im,'03 · 刚才那次动作',342,y0+105,15,ink2,'l')
  text(im,'和旧版一样的录像',342,y0+128,12,ash,'l',False)
 if t>.43:
  rr(im,118,y0+159,368,79,13,rgb('e7eeeb'))
  text(im,'侧拍还亮着，俯拍就把它收掉了。',131,y0+180,18,ink2,'l')
  if t>1.13:text(im,'别拿俯拍抬手当侧拍的结束。',131,y0+208,18,ink2,'l')
 if t>1.97:
  text(im,'Codex',51,y0+279,15,teal,'l')
  line(im,(51,y0+293),(51,y0+324),rgb('bdd5ce'),1.5)
  text(im,'先让侧拍收完亮灯，再去对俯拍。',66,y0+306,18,ink2,'l')
 if t>3.48:
  rr(im,232,y0+348,254,48,13,rgb('e7eeeb'))
  text(im,'就拿原来那一段再跑。',248,y0+373,18,ink2,'l')
 return mix(still,im,out(t/.21))
def rewind_v3(t):
 s=1-sat(t/.8)
 im,_,_=composited_plates(round(95*ease(s,0,1)))
 glowmask(im,.65,1,.62)
 tag(im,'倒回同一段，不换镜头',270,463,night,white2,17,'m')
 return im
def proof_lock(t):
 # Clean hero return to the original worker and actual metal finish after the technical overlay.
 im,d=fresh('replaySide',70,1.23-.073*ease(t,0,.90),290,260,277,278)
 safe_title(im,'同一动作，只换收灯规则')
 panel(im,84,390,372,115,14,.87)
 for j,x in enumerate([184,356]):
  c=teal2 if j else am
  text(im,'修后' if j else '旧版',x,411,14,c)
  rr(im,x-33,429,66,39,7,c); text(im,'03',x,449,21,night)
  text(im,'记上了' if j else '漏记',x,487,14,c)
 return im
def transfer_v3(t):
 # Reuses unchanged approved glove/fixture trajectory, rendered through the same v3 overhead light as proof.
 if t<49/60:
  im,d=fresh('unclampV3',min(48,round(t*FPS)),1.13,280,277,282,269)
  safe_title(im,'换件  /  先松夹具')
  lower(im,t+59);return im
 if t<2.0:
  im,d=fresh('carryV3',min(70,round((t-49/60)*FPS)))
  safe_title(im,'换件  /  再拿走工件')
  lower(im,t+59);return im
 if t<7.65:
  im,d=fresh('carryV3',70)
  safe_title(im,'当前轮结束，结果照实存')
  z=out((t-2)/.50);y=173+33*(1-z)
  panel(im,18,y,504,157,17,.94,night)
  text(im,'第 1 轮 · 未查完',40,y+30,23,white2,'l')
  text(im,'照实归档',498,y+30,17,am,'r')
  band(im,y+62,(0,1,2),.99)
  line(im,(45,y+123),(494,y+123),blue4,1.0)
  if t>4.12:text(im,'可把原录像调出来，不只看绿格',270,y+139,15,muted)
 elif t<8.84:
  j=max(0,min(70,70-round((t-7.65)*FPS)))
  im,d=fresh('carryV3',j);safe_title(im,'确认新件到位')
 else:
  im,d=fresh('carryV3',0);safe_title(im,'新件放稳  /  第 2 轮')
  p=out((t-8.84)/.29);band(im,387+12*(1-p),())
  tag(im,'这一轮重新记',22,101,ink2,teal2,17)
  if t>=10.6:
   panel(im,20,104,510,262,17,.92,night)
   text(im,'第 1 轮记录   /   原录像可复核',53,135,20,white2,'l')
   view,dv=fresh('replaySide',int(14+min(2,t-10.6)*34),1.49,256,267)
   roundpaste(im,crop(view,120,255),42,164,283,155,7)
   line(im,(49,330),(317,330),blue4,1.4)
   pos=49+(317-49)*ease(t,10.62,12.7);line(im,(49,330),(pos,330),teal2,1.6);circle(im,(pos,330),4.25,teal2)
   text(im,'设计目标',344,179,15,am,'l')
   text(im,'俯拍主判',344,218,19,white2,'l')
   text(im,'侧拍辅助',344,249,18,muted,'l')
   text(im,'当前仍参考两路',344,311,13,ash2,'l')
 lower(im,t+59)
 return im
def route_v3(i):
 t=i/FPS
 if t<4.8:return replay(t,False)
 if t<11.2:return first_chat(t-4.8)
 if t<12:return rewind_v3(t-11.2)
 if t<16.8:return replay(t-12,True)
 if t<17.7:return proof_lock(t-16.8)
 if 64.7<=t<77.5:return transfer_v3(t-64.7)
 return director_route(i-342)
def main_v3():
 p=argparse.ArgumentParser();p.add_argument('--start',type=float,default=0);p.add_argument('--end',type=float,default=V3['duration']);p.add_argument('--out',required=True);p.add_argument('--sheet',action='store_true')
 q=p.parse_args();fn=pathlib.Path(q.out);fn=fn if fn.is_absolute() else V3ROOT/fn
 if q.sheet:
  times=[.35,1.04,1.35,2.27,4.26,5.47,7.13,10.78,11.59,12.35,13.04,13.35,14.27,16.26,17.4,65.31,66.16,68.3,74.91,77.1]
  w=270; h=293; cols=5;out=np.full((math.ceil(len(times)/cols)*h,w*cols,3),26,np.uint8)
  for j,t in enumerate(times):
   xx,yy=j%cols*w,j//cols*h
   im=route_v3(round(t*FPS));out[yy:yy+w,xx:xx+w]=cv.resize(im,(w,w),interpolation=cv.INTER_AREA)
   cv.putText(out,f'{t:05.2f}',(xx+5,yy+w+16),cv.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1,cv.LINE_AA)
  cv.imwrite(str(fn),out,[cv.IMWRITE_JPEG_QUALITY,91]);return
 keys=','.join(str(a-q.start) for a,b,_ in V3['chapters'] if q.start<=a<q.end)
 cmd=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-video_size',f'{S}x{S}','-framerate',str(FPS),'-pixel_format','bgr24','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']+(['-force_key_frames',keys] if keys else [])+['-movflags','+faststart',str(fn)]
 f=sp.Popen(cmd,stdin=sp.PIPE)
 for i in range(round(q.start*FPS),round(q.end*FPS)):
  f.stdin.write(route_v3(i).tobytes())
  if i%(FPS*3)==0:print(f'{i/FPS:.2f}/{q.end:g}',flush=True)
 f.stdin.close();assert f.wait()==0
if __name__=='__main__':main_v3()

