"""EP07 mechanism explainer: editorial simulation; never a live SOP demonstration."""
from film import *
import argparse, os, subprocess as sp
ep=json.loads(Path('explainer.json').read_text(encoding='utf-8-sig'))
TECH=os.getenv('TECH',str(int(ep['tech'])))!='0'
glass,ash2,glow,mark,gold=map(rgb,['122430','93a4a9','72c7e0','e9edef','c6af69'])
def actual(key,q,limit,loop=True):
 k=round(q*FPS)
 return int(k%limit if loop else min(k,limit-1))
def topseq(q,zoom=1):
 j=actual('one-top',q,44)
 im,d=cam('one-top',j,zoom,270,270,270,270)
 return im,d
def sideseq(q,zoom=1.38,limit=126):
 return cam('opening',actual('opening',q,limit),zoom,310,254,270,250)
def caption(im,t):
 for a,b,s in ep['titles']:
  if a<=t<b:
   vign(im);text(im,s,270,483,24,white,edge=1.2);return
def status_one(im,tagName,subTxt,c,x=445,y=365):
 panel(im,x-49,y-57,98,110,14,.97)
 rr(im,x-36,y-47,72,58,9,c)
 text(im,tagName,x,y-18,30,night)
 text(im,subTxt,x,y+29,15,c)
def crop_to(im,d,x,y,w,h,offset,full=540):
 frame=crop(im,offset,full)
 for k in ('lamp','lower','upper','pin','tip'):
  d[k]=np.array(d[k])*np.array([w/540,h/full])+np.array([x,y-offset*h/full])
 return frame,d
def double(t,ready=False):
 q=min(2.0,.33+t)
 # matched safe cut for paired first signals; a held frame is an intentional review stop
 j=min(43,round(q*60))
 top,d=cam('one-top',j)
 side,b=cam('one-side',j,1.45,356,260,270,255)
 canvas=np.full_like(top,night)
 f,d=crop_to(top,d,0,0,540,207,157,207)
 paste(canvas,f,0,0,540,207)
 f,b=crop_to(side,b,0,209,540,224,115,224)
 paste(canvas,f,0,209,540,224)
 section(canvas,'俯拍   /   看点位')
 tag(canvas,'侧拍   /   看工具灯',16,236,white,night,14)
 if t>.14:
  ret(canvas,d['pin'][1],20,white,t-.14)
 if t>.24 and b['led']:
  ret(canvas,b['lamp'],20,red,t-.24)
  tag(canvas,'看见红灯',b['lamp'][0]+41,b['lamp'][1]-13,white,night,14)
 band(canvas,401,(1,) if ready else (),0,1 if ready else -1)
 return canvas
def ask(t):
 im=backstage().copy()
 rr(im,30,52,489,391,22,night);rr(im,26,44,488,391,22,paper)
 text(im,'Codex',47,71,20,fg,'l');text(im,'对话重构',493,71,13,sub,'r',False)
 line(im,(26,94),(514,94),rule,1)
 yshift=53*ease(t,2.2,2.76)+54*ease(t,4.14,4.69)
 body=im.copy()
 def fill(msg,p):
  return msg[:math.floor(len(msg)*sat(p))]
 yy=106-yshift
 d,_=sideseq(.82,1.25)
 rr(body,273,yy,217,61,10,bubble);roundpaste(body,crop(d,149,216),279,yy+6,75,49,6)
 text(body,'同一次动作',365,yy+20,15,fg,'l');text(body,'双机位 · 三维模拟',365,yy+41,11,sub,'l',False)
 if t>.21:
  yy=174-yshift
  rr(body,175,yy,315,63,13,bubble)
  text(body,fill('就拿这一次，两路对着查。',(t-.21)/.62),190,yy+19,18,fg,'l',False)
  text(body,fill('先找哪一步在等。',(t-.73)/.50),190,yy+43,18,fg,'l',False)
 if t>1.36:
  yy=254-yshift
  text(body,'Codex',49,yy,14,teal,'l')
  text(body,fill('俯拍一抬手，这次亮灯就被提前结算了。',(t-1.63)/.8),49,yy+27,17,fg,'l',False)
 if t>2.87:
  yy=303-yshift
  rr(body,130,yy,360,66,13,bubble)
  text(body,fill('别拿俯拍抬手当结束。',(t-2.87)/.63),145,yy+19,19,fg,'l',False)
  text(body,fill('侧拍先把这次亮灯看完。',(t-3.42)/.66),145,yy+45,19,fg,'l',False)
 if t>4.47:
  yy=389-yshift
  text(body,'Codex',49,yy,14,teal,'l')
  text(body,fill('侧拍收完整，再对两路对应的画面。',(t-4.66)/.84),49,yy+27,17,fg,'l',False)
 im[Q(98):Q(422)]=body[Q(98):Q(422)]
 return mix(backstage(),im,out(t/.17))
def redzone(t):
 im,d=sideseq(min(t,2.08),1.27+.46*ease(t,2.12,3.26))
 section(im,'01   /   找工具里的灯')
 p,q=d['upper'],d['lower']
 left=max(30,min(p[0],q[0])-24)
 top=p[1]-22
 right=max(p[0],q[0])+28
 bottom=q[1]+16
 if t>.13:box4(im,left,top,right-left,bottom-top,mint,2.6,18)
 if t>1.2:
  ll=d['lamp']; ret(im,ll,20,red if d['led'] else white,t-1.2)
 if t<3.1:return im
 # Artistic magnification of the lamp pixel region, with a visible specimen surrounded by
 # the original plate and socket. Do not imply that a random red pixel is enough.
 r=(t-3.1);y=274+12*(1-out(r/.28))
 panel(im,24,y,492,156,16,.96)
 text(im,'指示灯区域',42,y+33,18,white,'l')
 text(im,'只在工具框里的这个小区域找红',42,y+66,16,mark,'l',False)
 text(im,'画面别处的红色，不算亮灯',42,y+108,16,muted,'l',False)
 cx,cy=d['lamp']; gridc=rgb('142735')
 rr(im,386,y+13,111,114,13,gridc)
 dat=np.array([[0,0,0,0,0],[0,0,0,.36,0],[0,.48,1,.72,0],[0,.26,.8,.4,0],[0,0,0,0,0]])
 for i,row in enumerate(dat):
  for j,value in enumerate(row):
   v=ease(r,.23+(i+j)*.08,.31+(i+j)*.08)*value
   c=tuple(round(lerp(a,b,v)) for a,b in zip(bluegrey,red))
   rr(im,399+j*17,y+25+i*17,13,13,3,c)
 return im
def stage_start(t):
 im,d=cam('wide-reference',0,1+.15*ease(t,0,2.05),270,229,270,229)
 section(im,'开始检测   /   工件到位')
 p=ease(t,.12,.57)
 box4(im,146,214,314,145,mint,2,19)
 rr(im,166,359,208,55,25,white if t<.68 else mint)
 text(im,'开始' if t<.68 else '工件放稳 · 第 1 轮',270,387,19,night)
 pointer(im,377-63*p,423-33*p,t-.68)
 if t>=1.33:
  band(im,415,())
 return im
def tickstrip(im,x0,y0,progress):
 # Holes illustrate a brief interruption inside one episode, not three consecutive frames.
 states=[0,1,1,0,1,1,1,0,1,0,0,0,0,0]
 for j,s in enumerate(states):
  x=x0+31*j
  c=red if s else bluegrey
  if j>=progress:
   c=rgb('172934')
  rr(im,x,y0,24,23,4,c)
  if j<progress:
   circle(im,(x+12,y0+11.5),3.1,white if s else ash2)
 return states
def episode(t):
 im,d=sideseq(min(2.08,t*.76),1.28)
 section(im,'02   /   一次亮灯不被抬手打断')
 panel(im,21,263,498,178,17,.96)
 if t<2.27:
  text(im,'原来：俯拍一抬手，就提前收尾',43,293,20,white,'l')
  tickstrip(im,53,329,6)
  x=53+31*6-3
  line(im,(x,320),(x,369),yellow,2)
  text(im,'提前停在这儿',x+70,381,16,yellow)
  line(im,(x+2,367),(x+14,375),yellow,2)
  if TECH:text(im,'侧拍还没看完整',49,413,16,muted,'l',False)
 else:
  u=t-2.27
  text(im,'我让 Codex：侧拍独立看完这一次',43,293,20,white,'l')
  count=lerp(3,14,ease(u,0,2.29))
  tickstrip(im,53,329,count)
  # One bracket spreads across both red segments, not just each adjacent trio.
  x0=84;x1=lerp(118,53+31*8+25,ease(u,.12,1.54))
  line(im,(x0,365),(x1,365),red,2)
  line(im,(x0,364),(x0,357),red,2)
  line(im,(x1,364),(x1,357),red,2)
  if TECH:
   text(im,'至少 3 亮帧 · 中间短缺帧可以',49,394,15,yellow,'l')
   text(im,'通常无灯约 0.28 秒后结束' if t<5.7 else '侧拍卡住，才由俯拍兜底',49,420,15,muted,'l',False)
  else:text(im,'短断不拆；真正没灯，再结束',49,415,17,muted,'l')
 return im
def thumb(key,ord,cropBase=176,cropH=395):
 return crop(frame(key,ord)[0],cropBase,cropH)
def temporal(t):
 # All moving thumbnails reused from accepted EP06, none are real plant frames.
 im,d=cam('wide-reference',0,1+.12*ease(t,0,10),270,229,270,229)
 im=mix(im,blur(im,10),.71)
 section(im,'03   /   两路按同一时刻找证据')
 panel(im,18,80,504,345,18,.96)
 text(im,'侧拍亮灯中间那一刻，做中心',270,110,21,white)
 if t<3.08:
  xx=[99,154,209,264,319,374,429]
  y=225
  for j,x in enumerate(xx):
   cc=red if j not in (0,6) else bluegrey
   w=ease(t,.25+j*.12,.43+j*.12);s=22*w
   if w:rr(im,x-s/2,y-s/2,s,s,6,cc)
  center=264
  line(im,(center,157),(center,190),mint,2)
  if t>.95:
   circle(im,(264,y),24,mint,2.)
   pill(im,264,291,'取中间这一刻',16,night,mint)
  text(im,'先对齐时间，再找同一个动作',270,371,18,muted)
 else:
  u=t-3.08
  # Nine independent samples per view: -4...+4, center has a fixed matching anchor.
  cy=172
  for k,(key,txt) in enumerate([('one-top','俯拍'),('one-side','侧拍')]):
   yy=cy+k*94
   text(im,txt,43,yy+38,15,white,'l')
   for j in range(9):
    x=91+j*46
    if u<(j+1)*.17: continue
    n=min(43,max(0,29+round((j-4)*2.4)))
    img=thumb(key,n,176 if k==0 else 140,382)
    roundpaste(im,img,x,yy,41,68,5)
    if j==4:box4(im,x-1,yy-3,44,73,mint,2,11)
  line(im,(91+4*46+20,238),(91+4*46+20,264),mint,2)
  if u<3.85:
   if TECH:text(im,'每路：前 4 帧 + 中心 + 后 4 帧（约 25 帧/秒）',270,380,17,white)
   else:text(im,'两路都留一点前后画面，对着看',270,380,20,white)
  else:
   if TECH:text(im,'通常等到中心 + 约 1 秒再发复核',270,368,18,mint)
   text(im,'不是从工具抬起来开始计时',270,393 if TECH else 378,16,muted)
 return im
def adjudicate(t):
 im=double(min(t,1.58),ready=t>=2.83)
 panel(im,22,277,382,105,14,.96)
 if t<2.83:
  text(im,'看到了，不等于能判对',46,310,20,white,'l')
  text(im,'点位对不上、证据不够：留黄',46,349,16,yellow,'l')
 elif t<5:
  text(im,'待检点 + 对应那次亮灯',46,310,20,white,'l')
  text(im,'两路证据对上，才变绿',46,349,16,mint,'l')
 else:
  text(im,'同一件，同一个编号计一次',46,310,20,white,'l')
  text(im,'不该查的点，亮灯也不计',46,349,16,muted,'l')
  tag(im,'02 再触发 · 仍计 1 次',495,387,night,white,14,'r')
 return im
def evidence(t):
 im,d=cam('wide-reference',0,1.15+.07*ease(t,0,5),270,221,270,221)
 if t<4.5:
  section(im,'排查记录   /   两路时钟')
  panel(im,19,236,502,192,18,.96)
  text(im,'同一个动作，两个画面角标对不上',270,266,19,white)
  if TECH:
   text(im,'旧记录差约 4 秒',270,310,29,yellow)
  else:text(im,'先核对两个时间戳',270,310,26,yellow)
  if t>1.16:
   text(im,'两台相机改成跟同一台电脑对时',270,356,17,mint)
  text(im,'实时预览仍有少量差异，未另量',270,392,16,muted)
 else:
  u=t-4.5
  section(im,'排查记录   /   日志到判绿','非实际屏幕延迟')
  panel(im,20,233,500,194,18,.96)
  if TECH:
   text(im,'动作记录 → 程序判绿记录 · 中位数',270,259,17,white)
   for i,x in enumerate([142,398]):
    if u>=i*.35:text(im,ep['data']['medians'][i]+' 秒',x,310,29,mint if i else white)
    text(im,['10:38・22 次','11:23・21 次'][i],x,339,14,muted)
   arrow(im,234,311,305,311,muted)
  else:
   text(im,'后一次记录里的判绿更早',270,293,23,white)
  text(im,'相机设置也变了，不能只归功于代码',270,369,16,yellow)
  text(im,'后一段：10/11、11/11，P01 一次待确认',270,403,14,muted)
 return im
def cycle(t):
 if t<49/60:
  im,d=cam('unclamp',min(48,round(t*60)))
  section(im,'04   /   先松夹具')
  tag(im,'仍是第 1 轮',22,93,night,white,15)
 elif t<2.0:
  im,d=cam('carry',min(70,round((t-49/60)*60)))
  section(im,'04   /   双手抬离工位')
  band(im,121,(0,1))
 elif t<2.83:
  im,d=cam('carry',70)
  section(im,'模拟   /   工件已离台')
  panel(im,46,226,448,104)
  text(im,'上一轮未查完，也照实归档',270,261,20,white)
  text(im,'结果和原始录像可以分别复核',270,295,16,muted)
 elif t<4.12:
  j=max(0,min(70,70-round((t-2.83)*60)))
  im,d=cam('carry',j)
  section(im,'模拟   /   放稳才开下一轮')
  if t>=4.05:band(im,378,())
 else:
  im,d=cam('lift',0,1.03)
  section(im,'复核   /   可独立看原录像')
  panel(im,25,304,490,128,16,.96)
  text(im,'第 2 轮从零开始 · 未完成不沿用',49,328,18,white,'l')
  text(im,'旧一轮结果  ·  原录像回放',49,355,17,mint,'l')
  text(im,'侧拍区域已修；俯拍主判仍待专项验收',49,414,15,yellow,'l')
  progress=ease(t,4.17,5.8)
  line(im,(50,383),(443,383),bluegrey,2)
  line(im,(50,383),(50+393*progress,383),mint,2)
  circle(im,(50+393*progress,383),4,mint)
  clip,_=sideseq(max(0,t-4.12),1.36)
  roundpaste(im,crop(clip,146,320),346,92,155,93,9)
  circle(im,(424,140),17,night)
  pts=np.array([P((419,133)),P((430,140)),P((419,147))],np.int32);cv.fillPoly(im,[pts],white,cv.LINE_AA)
 return im
def coda(t):
 im,d=cam('wide-reference',0,1.14+.06*ease(t,0,5.6),275,220,275,220)
 section(im,'我把规则说清楚，回放再验')
 panel(im,19,250,502,176,17,.96)
 text(im,'找工具',145,288,23,white)
 text(im,'视觉检测模型',145,334,19,mint)
 text(im,'算不算查过',391,288,23,white)
 text(im,'明确的时序规则',391,334,19,mint)
 line(im,(269,279),(269,356),bluegrey,1.3)
 line(im,(40,367),(500,367),bluegrey,1)
 text(im,'用 AI，但不是每段时序都要训练 LSTM',270,395,18,muted)
 return im
def animate_long(i):
 t=i/FPS
 if t<5:im=double(t)
 elif t<7.07:im=stage_start(t-5)
 elif t<12:im=ask((t-7.07)*1.28)
 elif t<19:im=redzone(t-12)
 elif t<26:im=episode(t-19)
 elif t<36:im=temporal(t-26)
 elif t<43:im=adjudicate(t-36)
 elif t<51.3:im=evidence(t-43)
 elif t<57.4:im=cycle(t-51.3)
 else:im=coda(t-57.4)
 if os.getenv('SUB','1')!='0':caption(im,t)
 return im
def mainlong():
 a=argparse.ArgumentParser();a.add_argument('--fromsec',type=float,default=0);a.add_argument('--tosec',type=float,default=63);a.add_argument('--out',default='long-video.mp4');a.add_argument('--sheet',action='store_true');o=a.parse_args()
 if o.sheet:
  slices=[.56,2.49,5.61,6.79,8.2,10.3,11.6,13.69,16.8,20.45,24.85,28.35,31.55,34.9,37.63,39.69,42.35,46.65,50.42,52.15,53.13,54.8,56.87,60.81]
  out=np.empty((6*280,4*280,3),np.uint8)
  for j,t in enumerate(slices):
   y,x=280*(j//4),280*(j%4)
   out[y:y+280,x:x+280]=cv.resize(animate_long(round(t*60)),(280,280),interpolation=cv.INTER_AREA)
  cv.imwrite(o.out,out,[cv.IMWRITE_JPEG_QUALITY,91]);return
 keys=','.join(str(a-o.fromsec) for a,_,_ in ep['chapters'] if o.fromsec<=a<o.tosec)
 enc=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-video_size',str(S)+'x'+str(S),'-framerate','60','-pixel_format','bgr24','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']+(['-force_key_frames',keys] if keys else [])+['-movflags','+faststart',o.out]
 pipe=sp.Popen(enc,stdin=sp.PIPE)
 for i in range(round(o.fromsec*60),round(o.tosec*60)):
  pipe.stdin.write(animate_long(i).tobytes())
  if i%300==0:print(i/FPS,flush=True)
 pipe.stdin.close();assert pipe.wait()==0
if __name__=='__main__':mainlong()

