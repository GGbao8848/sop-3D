"""EP07 • non-VO preview. Run inside the project directory. All timings are editorial."""
from drawing import *
import subprocess as sp
import argparse
cfg=json.loads(Path('timeline.json').read_text(encoding='utf-8'))
FPS=cfg['fps']
rigid=json.loads(Path("ep06_axis_replacement.json").read_text())
PLAN={job['id']:job for job in json.load(open('capture-plan.json'))}
@cache(13)
def frame(key,n):
 src=Path('rush')/f'{key}-{n:04d}'
 pic=cv.imread(str(src)+'.jpg');assert pic is not None,str(src)
 meta=json.loads(src.with_suffix('.json').read_text())
 if key in ('lift','opening') or n in rigid.get(key,[]):assert meta['rigidStuds'] and meta['axisErrorDegrees']<1e-4
 return pic,meta
def cam(key,n=0,z=1,x=270,y=270,px=270,py=270):
 i=max(0,min(PLAN[key]['n']-1,int(round(n))));pic,meta=frame(key,i)
 a,b=px-z*x,py-z*y
 im=pic.copy() if z==1 and a==0 and b==0 and S==1080 else cv.warpAffine(pic,np.float32([[z*F/2,0,a*F],[0,z*F/2,b*F]]),(S,S),borderMode=cv.BORDER_REPLICATE)
 d={k:np.array(meta[k])*z/2+np.array([a,b]) for k in ('pin','tip','lamp','lower','upper')}
 d.update(led=meta['led'],i=i)
 return im,d
night,lightink,mid,faint,ash,teal,bluegrey,deep=map(rgb,['0a1721','172127','30373a','e7ebe9','5d686b','107b5e','375363','102530'])
def section(im,txt,extra='三维模拟'):
 vign(im,True)
 text(im,txt,24,30,15.5,white,'l',edge=.65)
 text(im,extra,515,30,13,white,'r',False,edge=.75)
def linecap(im,ts):
 for a,b,caption in cfg['captions']:
  if a<=ts<b:
   w=textmask(caption,Q(24),True,0).shape[1]/F
   assert w<511,caption
   vign(im);text(im,caption,270,476+4*(1-out((ts-a)/.18)),24,white,edge=1.4);return
def panel(im,x,y,w,h,r=15,alpha=.93,col=night):
 pp=im.copy();rr(pp,x,y,w,h,r,col);im[:]=mix(im,pp,alpha)
def roundpaste(im,raw,x,y,w,h,r=10):
 i,j,u,v=Q(x),Q(y),Q(x+w),Q(y+h);roi=im[j:v,i:u]
 src=cv.resize(raw,(u-i,v-j),interpolation=cv.INTER_AREA)
 mask=np.zeros_like(roi);rr(mask,0,0,w-0.5,h-0.5,r,white)
 cv.copyTo(src,mask[:,:,0],roi)
def band(im,y,done,age=-1,new=-1):
 for j in range(11):
  x=22+j*45.5;good=j in done;c=mint if good else yellow
  h=4*math.sin(math.pi*sat(age/.36)) if j==new else 0
  rr(im,x,y-h,40,49,8,c)
  text(im,f'{j+1:02}',x+20,y+16-h,17,ink)
  if good:ticks(im,x+20,y+36-h,9,ink,2.25)
  else:circle(im,(x+20,y+36-h),4,ink,1.55)
def hook(t):
 z=1.62+.24*ease(t,0,2.8)
 im,d=cam('opening',t*60,z,296,245,250,211)
 section(im,'小宋在路上   /   07','现象模拟 · 非计时')
 if d['led']:ret(im,d['lamp'],17,white,t-.62)
 ready=t>=2.38
 # A single enlarged UI tile connects the real indicator to its simulated screen state.
 x=401;y=272-5*math.sin(math.pi*sat((t-2.38)/.28))
 panel(im,x-8,y-8,109,128,19,.89)
 c=mint if ready else yellow
 rr(im,x,y,93,76,12,c);text(im,'03',x+46,y+38,38,night)
 if ready:
  ticks(im,x+18,y+96,10,mint,2.5);text(im,'已确认',x+61,y+96,16,mint)
 else:
  cv.ellipse(im,P((x+18,y+96)),P((7,7)),round(235*t),0,244,yellow,Q(2),A)
  text(im,'待确认',x+61,y+96,16,yellow)
 return im
@cache(2)
def backstage():
 raw,_=cam('wide-reference')
 return cv.convertScaleAbs(mix(raw,blur(raw,11),.84),alpha=.82,beta=2)
def conversation(t):
 im=backstage().copy()
 base=im.copy()
 x0,y0=24,33
 rr(im,26,40,492,382,18,night);rr(im,24,33,492,382,18,paper)
 text(im,'Codex',44,59,19,fg,'l');text(im,'模拟对话',494,59,13,sub,'r',False)
 line(im,(24,83),(516,83),rule,1)
 body=im.copy()
 off=71*ease(t,2.93,3.35)+83*ease(t,4.22,4.68)
 clip_y=94-off
 for i,(at,who,lines) in enumerate(cfg['dialogue']):
  if t<at:continue
  s=t-at
  yy=clip_y+[0,151,225,294][i]+9*(1-out(s/.18))
  count=int(sum(map(len,lines))*sat((s-.08)/(.82 if i==0 else .65)))
  if i==0:
   # Body must be clipped to the visible part of the scroll viewport.
   rr(body,263,yy,226,61,13,bubble)
   img,_=cam('opening',40,1.66,299,241,260,260)
   paste(body,crop(img,115,310),271,yy+7,83,47)
   text(body,'现场回放',364,yy+21,15,fg,'l')
   text(body,'模拟录像 · 102',364,yy+43,12,sub,'l',False)
   yy+=67
  if who=='user':
   w=[246,0,345,0][i]
   rr(body,489-w,yy,w,71 if i==0 else 50,14,bubble)
   left=489-w+15;yy+=22 if i==0 else 25
  else:
   text(body,'Codex',50,yy+11,14,teal,'l')
   left=50;yy+=41
  for j,l in enumerate(lines):
   text(body,l[:max(count,0)],left,yy+j*26,19,fg,'l',False)
   count-=len(l)
  if s<.72 and who=='user':circle(body,(476,yy+6),2,teal)
 im[Q(85):Q(405)]=body[Q(85):Q(405)]
 return mix(base,im,out(t/.18))
def timepoints(t):
 im,d=cam('opening',min(43+t*60,125),1.26+.09*t,299,240,253,197)
 section(im,'同一动作 · 预览单独测','计时方法示意')
 # Drawing a timeline of events, not a graph of measured durations.
 panel(im,22,295,496,127,18,.94)
 for j,(x,l) in enumerate(zip([96,270,444],['红灯亮','程序确认','屏幕变绿'])):
  start=[0,.57,1.13][j]
  if j:
   line(im,(x-156,335),(x-18,335),bluegrey,2)
   line(im,(x-156,335),(x-156+138*ease(t,start-.37,start),335),mint,2)
  c=[red,white,mint][j] if t>=start else bluegrey
  circle(im,(x,335),15,c);text(im,str(j+1),x,335,15,ink if j else white)
  text(im,l,x,379,19,white if t>=start else muted)
  if t>start and t-start<.35:circle(im,(x,335),16+8*out((t-start)/.35),c,1.25)
 return im
def stage(t):
 if t<1.01:
  im,d=cam('wide-reference',0,1+.125*ease(t,.05,.98),247,220,247,220)
  section(im,'一键启动')
  rr(im,181,344,178,55,27,mint if t<.73 else white)
  text(im,'开始' if t<.73 else '运行中',270,371,24,ink)
  k=ease(t,.1,.73)
  pointer(im,430-130*k,421-45*k,t-.73)
  return im
 if t<2.95:
  ix=int(t>=1.94);t0=1.94 if ix else 1.01;tm=t-t0
  title=['zero','one'][ix]
  top,d=cam(title+'-top',min(60*tm,31 if not ix else 43))
  side,b=cam(title+'-side',min(60*tm,31 if not ix else 43),1.28,270,230,270,196)
  if b['led']:
   ret(side,b['lamp'],16,mint,tm-.49)
   ret(top,d['pin'][ix],16,mint,tm-.49)
  im=np.full_like(side,night)
  paste(im,crop(top,166,210),0,0,540,210)
  paste(im,crop(side,94,222),0,213,540,222)
  tag(im,'俯拍  ·  看工件',18,28,white,ink,14)
  tag(im,'侧拍  ·  看红灯',18,238,white,ink,14)
  text(im,'三维模拟',517,26,13,white,'r',edge=.9)
  k=ix+int(b['led'])
  band(im,368,tuple(range(k)),tm-.49,ix if b['led'] else -1)
  return im
 idx=round((t-2.95)*60) if t<5.25 else round((7.96-t)*60)
 im,d=cam('lift',idx,1,270,270,270,270)
 if t<4.18:
  section(im,'俯拍  /  工件离台')
  tag(im,'第 1 轮',22,71,white,ink)
  band(im,114,(0,1))
 elif t<6.75:
  section(im,'俯拍  /  确认空台')
  z=out((t-4.18)/.32); yy=185+21*(1-z)
  panel(im,12,yy-45,516,154,17,.9)
  text(im,'第 1 轮',25,yy-16,22,white,'l')
  text(im,'未查完，照实归档',510,yy-16,18,yellow,'r')
  band(im,yy+10,(0,1))
  text(im,'已查 2 颗   /   还差 9 颗',270,yy+84,17,white)
 elif t<8.25:
  section(im,'俯拍  /  等工件放稳')
  tag(im,'第 1 轮已归档',22,75,ink,white)
 else:
  section(im,'俯拍  /  新一轮开始')
  tag(im,'第 2 轮',22,76,ink,white)
  text(im,'全部待检',506,75,18,white,'r',edge=1)
  band(im,363+9*(1-out((t-8.25)/.35)),())
 return im
def arrow(im,x,y,X,Y,c,progress=1):
 cv.arrowedLine(im,P((x,y)),P((X,Y)),c,Q(1.6),A,tipLength=.14)
 if progress<1:circle(im,(lerp(x,X,progress),lerp(y,Y,progress)),4.7,white)
def unit(im,x,y,label,color,f=15,bg=deep):
 rr(im,x-55,y-21,110,42,9,bg)
 text(im,label,x,y,f,color)
def consider(t):
 after=t>=4
 tau=t-4 if after else t
 im,d=cam('one-side' if after else 'zero-side',min(60*tau,43 if after else 31),1.24+.03*tau,311 if after else 240,249,261,182)
 section(im,'同一段录像试两版','方案示意｜数据待实测')
 if d['led']:ret(im,d['lamp'],17,white,tau-.5)
 panel(im,18,243,504,188,16,.95)
 text(im,'B    把写录像挪到后台' if after else 'A    一边取画面，一边写录像',38,272,19,white,'l')
 line(im,(38,294),(501,294),bluegrey,1)
 if not after:
  x=ease(tau,.28,1.17);y=ease(tau,2.53,3.44)
  arrow(im,143,335,210,335,muted,x);arrow(im,330,335,397,335,muted,y)
  unit(im,87,335,'取一帧',white)
  unit(im,270,335,'写录像',ink,16,yellow)
  unit(im,452,335,'取下一帧',white if y>.95 else muted)
  if 1.17<tau<2.53:
   cv.ellipse(im,P((270,378)),P((8,8)),int(tau*303),0,215,yellow,Q(2),A)
  text(im,'写得慢，下一帧可能就得等',270,408,15,yellow)
 else:
  row1=329;row2=390
  unit(im,89,row1,'取一帧',white)
  arrow(im,148,row1,210,row1,mint,tau%1)
  unit(im,270,row1,'取下一帧',ink,15,mint)
  unit(im,450,row1,'预览、判定',white,14)
  arrow(im,330,row1,392,row1,muted,(tau+.33)%1)
  line(im,(89,row1+21),(89,row2),muted,1.5)
  arrow(im,89,row2,210,row2,muted,(tau*.6)%1)
  unit(im,270,row2,'后台录像',white)
  arrow(im,330,row2,392,row2,muted,(tau*.56+.4)%1)
  unit(im,450,row2,'复核材料',white)
 return im
def closing(t):
 variant=os.environ.get('RESULT',cfg['result'])
 data=cfg['log_result']
 im,d=cam('wide-reference',0,1.05+.13*ease(t,0,6),275,203,275,203)
 if variant=='observed':
  section(im,'实测记录  /  '+data['source'],'画面为三维模拟')
  y=286+11*(1-out(t/.38))
  panel(im,20,y-56,500,218,16,.93)
  text(im,'动作记录 → 程序判绿，耗时中位数',270,y-27,18,white)
  for j,x in enumerate([143,397]):
   at=t-j*.54
   opacity=out(at/.3)
   a,b,n=data['points'][j]
   text(im,a+'  ·  '+str(n)+' 次',x,y+10,16,muted,alpha=opacity)
   text(im,b+' 秒',x,y+59-6*opacity,36,white if not j else mint,alpha=opacity)
  arrow(im,235,y+50,301,y+50,muted,ease(t,.18,.53))
  line(im,(47,y+88),(493,y+88),bluegrey,1)
  text(im,'两次相机设置不同，不能只归功于改代码',270,y+123,17,yellow)
  vign(im)
  text(im,'屏幕到底快多少，还得录屏对照',270,485,23,white,edge=1.25)
 else:
  head,body,label=cfg['endings'][variant]
  section(im,'后续验证',label)
  panel(im,22,291,496,124)
  text(im,head,270,326,23,white)
  text(im,body,270,379,21,mint)
 return im
def animate(i):
 ts=i/FPS
 if ts<3.6:im=hook(ts)
 elif ts<9.63:im=conversation(ts-3.6)
 elif ts<12:im=timepoints(ts-9.63)
 elif ts<21.6:im=stage(ts-12)
 elif ts<30:im=consider(ts-21.6)
 else:im=closing(ts-30)
 if os.getenv('SUB','1')!='0':linecap(im,ts)
 return im
def render():
 arg=argparse.ArgumentParser()
 arg.add_argument('--first',type=float,default=0.)
 arg.add_argument('--last',type=float,default=cfg['chapters'][-1][1])
 arg.add_argument('--out',default='video.mp4')
 arg.add_argument('--sheet',action='store_true')
 opt=arg.parse_args()
 if opt.sheet:
  times=[0,1,2.2,2.8,4.9,6.4,7.94,9.48,10.5,11.5,12.5,13.6,14.66,15.6,16.49,18.1,19.21,20.93,23.31,24.99,26.7,29.2,30.8,34.6]
  out=np.zeros((6*350,4*350,3),dtype=np.uint8)
  for j,t in enumerate(times):
   x=j%4*350;y=j//4*350
   out[y:y+350,x:x+350]=cv.resize(animate(round(t*60)),(350,350),interpolation=cv.INTER_AREA)
  cv.imwrite(opt.out,out,[cv.IMWRITE_JPEG_QUALITY,93]);return
 f=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-video_size',str(S)+'x'+str(S),'-framerate','60','-pixel_format','bgr24','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-force_key_frames','3.6,9.633333,12,21.6,25.6,30','-movflags','+faststart',opt.out],stdin=sp.PIPE)
 for i in range(round(opt.first*60),round(opt.last*60)):
  f.stdin.write(animate(i).tobytes())
  if i%240==0:print(i,flush=True)
 f.stdin.close();assert f.wait()==0
if __name__=='__main__':render()

