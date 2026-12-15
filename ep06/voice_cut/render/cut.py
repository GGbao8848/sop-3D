import compose60 as C
from compose60 import *
from layout import subtitles
import bisect
cv.setNumThreads(1)
subs=subtitles(); subts=[e[0] for e in subs]
def words(t):
 k=bisect.bisect_right(subts,t)-1
 return subs[k][2] if k>=0 and t<=subs[k][1] else None
def show(im,t,tone):
 s=words(t)
 if s:
  if tone=='scene':vign(im)
  s01=(s in ('模型部署','设备调试','录像复核'))
  sz=29 if s01 else 22
  w=textmask(s,Q(sz),True,0).shape[1]
  if w>Q(480):sz=math.floor(sz*Q(480)/w)
  text(im,s,270,489 if tone=='status' else 476,sz,mint if s01 else white,edge=.8 if tone=='status' else 1.45)
 return im
def label(im,st,y=61):
 chip(im,st,24,y)
def status(im,cap):
 text(im,'模拟复核',268,20,12,white,edge=1)
 if not words(now): text(im,cap,270,493,20,white)
C.status=status
C.addcap=lambda im,*args:im
targets=(0,1,2,3,5,6,7,8,9,10,11)
# use a fresh camera transform for every 1/60-second output time.
def board(z=1,x=270,y=281,px=270,py=251):return native('top-reference',0,z,x,y,px,py)
def glyph(im,d,j,tm,col=mint,err=(0,0)):
 i=targets[j];p=d['pin'][i]+np.array(err);off=1 if d['pin'][i][1]>277 else -1
 ret(im,p,10,col,tm)
 x,y=p; ny=y+off*34
 line(im,(x,y+off*11),(x,ny),ink,1.6)
 rr(im,x-12,ny-9,24,18,5,ink);text(im,f'{j+1:02}',x,ny,12,col)
def allmarkers(im,d,q,pace=.20,col=mint):
 for i in range(11):
  if q>i*pace:glyph(im,d,i,q-i*pace,col)
def cropfix(q,side=False,fixed=False):
 key='side-reference' if side else 'top-reference'
 xy=native(key)[1]['pin'][0]
 im,d=native(key,0,1.55 if side else 1.85,*xy,245,275)
 p=d['pin'][0];delta=np.array([61,-47] if side else [54,-29]);pt=p+delta*(1-ease(q,.10,1.0) if fixed else 1)
 if fixed and q>.96:ret(im,pt,22,mint,q-.96,1)
 else:
  line(im,p+(6,-3),pt+(-9,8),ink,2)
  circle(im,pt,11,yellow,2)
  if q>.2:redbox(im,pt,23,q-.25)
 circle(im,p,8,white,2)
 return im
@cache(9)
def attach(j):
 if j==2:return crop(cropfix(1.0),129,290)
 if j==4:
  im,d=board(1.02,270,281,285,254)
  allmarkers(im,d,3)
 else:im,d=board()
 return crop(im,100,290)
D.attach_frame=attach
@cache(3)
def back(key):return native(key)[0],{}
D.cam=lambda name,*_:back('side-reference' if name=='platemid000' else 'wide-reference')
def chatx(start,end,ix,rate=1):
 return D.chat((now-start)*rate,(end-start)*rate,ix)
def bench(q,z=1.1):
 im,d=native('wide-reference',0,z+.045*ease(q,0,3.8),270,227,268,243);return im
def reveal(q):
 boardim,d=board(1.08)
 targets_sorted=[3,5,4,0,1,2,6,7,8,9,10]
 u=max(0,q-.8)/.315
 idx=min(10,int(u));m=targets_sorted[idx]
 for j in targets_sorted[:idx+1]:
  glyph(boardim,d,j,q-.8-targets_sorted.index(j)*.315)
 src=d['pin'][targets[m]]
 dst=d['pin'][targets[targets_sorted[min(10,idx+1)]]]
 pos=src+(dst-src)*ease(u%1,.28,1)
 if 0<u<11:pointer(boardim,*pos,click=(u%1)*.45)
 return boardim
def swipe(q):
 tt=ease(q,.18,1.31)
 top=cropfix(.9,False);side=cropfix(.9,True)
 im=np.zeros_like(top)
 for j,orig in enumerate((top,side)):
  x=Q(540*tt);after=cropfix(1.75,bool(j),True);orig[:,:x]=after[:,:x]
  if 0<x<S:line(orig,(x/F,120),(x/F,420),mint,2)
  im[Q(269*j):Q(269*j+267)]=crop(orig,114,267)
  tag(im,('顶部' if not j else '侧面')+(' · 改后' if tt>.5 else ' · 改前'),25,31+j*269)
 return im
def tally(q):
 im,d=board(z=1.01,py=228)
 allmarkers(im,d,1+q,.115,yellow)
 im[Q(370):]=ink
 row(im,[])
 return im
def summary(q):
 im=bench(q,1.0)
 im=mix(im,blur(im,6),.26);vign(im)
 for j,st in enumerate(['我指出哪儿不对','Codex 动手改','我拿原录像验']):
  a=.02+j*1.2;p=ease(q,a,a+.31)
  if p<=0:continue
  sz=25;w=textmask(st,Q(sz),True,0).shape[1]/F+60
  yy=310+j*68+10*(1-p)
  lay=im.copy();rr(lay,24,yy-25,w,50,10,ink)
  text(lay,'0'+str(j+1),47,yy,16,mint);text(lay,st,69,yy,sz,white,'l');im=mix(im,lay,p)
 return im
def motion_board(q):
 z=1.02+.26*ease(q,.06,1.13)-.26*ease(q,1.23,2.31)
 shift=15*ease(q,2.48,4.3);lag=15*ease(q,4.4,5.37)
 im,d=board(z,270,281,270+shift,251-.6*shift)
 for j in range(11):
  g=lag-shift
  glyph(im,d,j,q-5.22,mint if q>5.27 or q<2.53 else yellow,(g,-g*.6))
 label(im,'相机远近 · 示意' if q<2.47 else '工件移位 · 示意' if q<5.27 else '移位后核对编号')
 return im
def pick(t):
 global now
 now=t;tone='scene';labelon=True
 if t<2.4:
  im,d=live('hero',t,0);btrack(im,d)
 elif t<4.65:im=dual(t-2.4+1.15)
 elif t<5.51:
  im,d=live('zero-side',t-4.65,.08,1.1,245,227,266,233);detector(im,d,t-4.65)
 elif t<6.4:
  q=t-5.51;im,d=live('lamp',q,.04,1.41,230,211,273,243)
  if d['led']:light(im,d['lamp'],q-.29)
 elif t<8.10:
  im=verify(0,t-6.4+.34,2.13,'pass');label(im,'回放复核示意',337);tone='status'
 elif t<12.5:im=chatx(8.10,12.5,0,1.42);tone='chat'
 elif t<15.48:
  im,d=live('hero',t-12.5,.26,1.05,265,270,270,266);btrack(im,d);label(im,'上集回顾')
 elif t<17.56:im=dual(t-15.48+1.02)
 elif t<19.68:
  im,d=live('one-side',t-17.56,.43,1.21,230,201,268,199);detector(im,d,t-17.56)
 elif t<23.24:
  im,d=board(1.52,177,304,227,271)
  for j in [0,1,2]:
   q=t-19.69-j*.44
   if q>=0:
    p=d['pin'][j];ret(im,p,17,yellow,q);text(im,'?',p[0],p[1]-36,23,yellow,edge=1.)
 elif t<26.9:im=bench(t-23.24,1.02)
 elif t<28.09:im=dual(t-26.9+1.37)
 elif t<30.7:im,d=board(1+.04*ease(t,28.1,30));label(im,'俯拍画面')
 elif t<34.90:im=reveal(t-30.7)
 elif t<41.97:im=chatx(34.9,41.97,1);tone='chat'
 elif t<47.4:im=verify(0,t-41.97,5.4,'intro');tone='status'
 elif t<50.9:im=cropfix(t-47.4);label(im,'俯拍 · 错位示意')
 elif t<58.0:im=chatx(50.9,58,2);tone='chat'
 elif t<60.08:im=cropfix(t-58.0,False,True);label(im,'俯拍 · 修正示意')
 elif t<64.2:im=swipe(t-60.08);labelon=False
 elif t<71.40:im=chatx(64.2,71.4,3);tone='chat'
 elif t<74.48:im=verify(4,t-71.4,3.08,'outside');tone='status';label(im,'清单外 · 不计入',337)
 elif t<76.2:im=verify(0,t-74.48+.22,1.94,'pass');tone='status';label(im,'第 1 次 · 01',337)
 elif t<77.78:im=verify(0,t-76.2+.22,1.80,'repeat');tone='status';label(im,'第 2 次 · 还是 01',337)
 elif t<80.52:im=verify(4,t-77.78,2.74,'outside');tone='status';label(im,'清单外 · 不计入',337)
 elif t<83.15:im=verify(0,t-80.52,2.63,'repeat');tone='status';label(im,'重复 · 不多记',337)
 elif t<87.12:
  im=verify(1,t-83.15,3.97,'pass');tone='status';label(im,'换到 02',337)
 elif t<95.62:im=motion_board(t-87.12)
 elif t<100:im=cropfix(1.2);label(im,'把出错的画面发给 Codex');pointer(im,330,265,click=t-96)
 elif t<106.4:im=chatx(100,106.4,4,1.15);tone='chat'
 elif t<108.73:im=motion_board(t-102.3)
 elif t<111.85:im=bench(t-108.73,1.06)
 elif t<113.43:im=dual(t-111.85+1.39)
 elif t<114.55:im=tally(t-113.43);tone='status'
 elif t<116.73:im=verify(0,t-114.55+.15,2.42,'pass');tone='status'
 elif t<119.69:im=verify(1,t-116.73+.06,3.1,'pass');tone='status'
 elif t<124.4:im=summary(t-119.69)
 elif t<131.3:
  q=t-124.4+2.1;im=verify(2,q,9,'delay');tone='status'
 elif t<136.99:im=chatx(131.3,136.99,5,1.15);tone='chat'
 elif t<140.3:im,d=native('wide-reference',0,1.17+.046*ease(t,137,140.3),295,216,270,243)
 else:
  im,d=native('wide-end',0,1.05-.05*ease(t,140.3,144),270,270,270,270)
  if t>142.62:
   p=ease(t,142.63,142.94);vign(im);text(im,'小宋在路上',270,459,29,white,edge=1.5,alpha=p)
   im=cv.convertScaleAbs(im,alpha=1-ease(t,143.59,144))
 if tone=='scene' and labelon:headmark(im)
 return show(im,t,tone)
def trial():
 for t in [1,3,5,5.94,7.5,11.64,18,21.3,24,29,34,38.5,41.2,46.4,49.11,56,57.4,59.3,62,70.3,73.4,77.4,80,82,85,89.2,93.1,101.5,106.1,115.2,117.5,123.4,127.85,129.26,136.41,143]:
  cv.imwrite(f'work/p{t:06.2f}.jpg',cv.resize(pick(t),(360,360)))
def part(k):
 out=f'work/seq-{k:02}.mp4'
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1080','-r','60','-i','-','-an','-threads','2','-c:v','libx264','-preset','veryfast','-crf','17.8','-maxrate','5750k','-bufsize','6500k','-g','120','-pix_fmt','yuv420p',out]
 ff=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for j in range(k*360,(k+1)*360):ff.stdin.write(pick(j/60.).tobytes())
 ff.stdin.close();assert ff.wait()==0
 print('finished',k,os.stat(out).st_size,flush=True)
if __name__=='__main__':
 os.makedirs('work',exist_ok=True)
 if 'trial' in sys.argv:trial()
 else:
  indices=list(map(int,sys.argv[1:])) if len(sys.argv)>1 else list(range(24))
  with mp.Pool(4) as p:p.map(part,indices,chunksize=1)
