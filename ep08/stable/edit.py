"""小宋在路上 EP08 · 3:4 editorial sequence / replaceable camera beats.
Usage: python sound.py && python edit.py qc && python edit.py render && python edit.py mux
"""
from pathlib import Path
import os,sys,json,math,types,time,subprocess as sp
import numpy as np
import cv2 as cv
from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw
from concurrent.futures import ProcessPoolExecutor
here=Path(__file__).resolve().parent
os.chdir(here)
base=here/'assets' if (here/'assets').is_dir() else here.parent
sys.path.insert(0,str(base/'ep07_weak'))
import device
device.use(types.SimpleNamespace(cv=cv),None)
cv.setNumThreads(1)
W,H,FPS,D=1080,1440,60,93
V=[0,6.5,11.5,18,23.5,27.5,32.5,39.5,44,48.5,53,57,60.5,64.5,69.5,74,79,81.5,86.5,91,93]
YEL=(56,209,252);BLU=(241,130,14);GRN=(151,224,30);INK=(41,27,14)
def prog(t,a,b):return min(1.,max(0.,(t-a)/(b-a)))
def E(t,a,b):
 u=prog(t,a,b);return u*u*(3-2*u)
def unit(t,a,b,n=95):return n*prog(t,a,b)
def native(t,start,offset=0):return min(69,max(0,round((t-start)*60))+offset)
@lru_cache(36)
def source(key,j=0):
 if key in ('duo','wrench','topduo','blue'):
  p=here/'concept'/f'{key}-{j:04d}.jpg'
  m={}
 else:
  d='ep07_weak' if key.startswith('weak') else 'ep07_v3' if key.startswith(('carry','unclamp','replay')) else 'ep07'
  p=base/d/'rush'/f'{key}-{j:04d}.jpg'
  m=json.loads(p.with_suffix('.json').read_text())
 im=cv.imread(str(p))
 if im is None:raise FileNotFoundError(p)
 return im,m

# Retiming happens on source plates, before UI elements, at continuous
# source time. Previously round(n*u) repeated a frame up to 10 times.
X,Y=np.meshgrid(np.arange(1080,dtype=np.float32),np.arange(1080,dtype=np.float32))
X.setflags(write=False); Y.setflags(write=False)
@lru_cache(6)
def vector_pair(key,n):
 a,_=source(key,n); b,_=source(key,n+1)
 def gray(x):return cv.resize(cv.cvtColor(x,cv.COLOR_BGR2GRAY),(360,360),interpolation=cv.INTER_AREA)
 A=gray(a);B=gray(b)
 r=[]
 for i,j in ((A,B),(B,A)):
  d=cv.calcOpticalFlowFarneback(i,j,None,.5,3,13,2,5,1.1,0)
  r.append(cv.resize(d,(1080,1080),interpolation=cv.INTER_LINEAR)*3)
 return r
def get(key,j=0):
 n=math.floor(j+1e-7);f=j-n
 a,m=source(key,n)
 if f<.015:return a,m
 b,mb=source(key,n+1)
 if f>.985:return b,mb
 fa,fb=vector_pair(key,n)
 a1=cv.remap(a,X-fa[:,:,0]*f,Y-fa[:,:,1]*f,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 b1=cv.remap(b,X-fb[:,:,0]*(1-f),Y-fb[:,:,1]*(1-f),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 ret=cv.addWeighted(a1,1-f,b1,f,0)
 # If the lamp just switched at this exact source frame, do not dissolve
 # between red and off; retain the nearer source in a small lamp region.
 if m.get('led')!=mb.get('led'):
  x,y=map(round,((1-f)*np.array(m['lamp'])+f*np.array(mb['lamp'])))
  ya,yb=max(0,y-16),min(1080,y+16);xa,xb=max(0,x-16),min(1080,x+16)
  if xa<xb and ya<yb:ret[ya:yb,xa:xb]=(a1 if f<.5 else b1)[ya:yb,xa:xb]
 meta=m.copy()
 for k in ('lamp','pin','lower','upper','tip'):
  if k in m:meta[k]=((1-f)*np.array(m[k])+f*np.array(mb[k])).tolist()
 if f>=.5: meta['led']=mb['led']
 return ret,meta
@lru_cache(70)
def font(n,reg=False):
 path=Path(os.getenv('FONTDIR','/usr/share/fonts/opentype/noto'))/('NotoSansCJK-Regular.ttc' if reg else 'NotoSansCJK-Bold.ttc')
 return ImageFont.truetype(str(path),n,index=2)
@lru_cache(100)
def tag(s,size,bg,fg):
 f=font(size);l=round(f.getlength(s));im=Image.new('RGBA',(l+size,round(1.6*size)),(0,0,0,0));d=ImageDraw.Draw(im)
 if bg:d.rounded_rectangle((0,0,im.width-1,im.height-1),int(size*.28),bg[::-1])
 d.text((im.width/2,im.height/2-size*.045),s,fg[::-1],font=f,anchor='mm')
 ar=np.array(im);return ar[:,:,2::-1],ar[:,:,3:4].astype('float32')/255.
def text(img,s,x,y,size=41,bg=INK,fg=(246,247,244),fade=1):
 arr,m=tag(s,size,bg,fg);h,w=arr.shape[:2]
 ax=round(x-w/2);ay=round(y-h/2)
 if ax<0 or ay<0 or ax+w>img.shape[1] or ay+h>img.shape[0]:return
 a=img[ay:ay+h,ax:ax+w];a[:]=a+(arr.astype('float32')-a)*(m*fade)
def viewport(shape,x,y,z,h):
 # One consistent subpixel transform for both axes. No rounded per-frame
 # framing window and no stretch. Clamp to the content, not a padded area.
 sy,sx=shape[:2];z=max(z,W/sx,h/sy)
 w=W/z;k=h/z
 xx=min(sx-w,max(0.,x-w*.5));yy=min(sy-k,max(0.,y-k*.5))
 return z,xx,yy
def crop(im,x=540,y=540,z=1.34,h=1440):
 z,xx,yy=viewport(im.shape,x,y,z,h)
 tx=(.5-xx)*z-.5;ty=(.5-yy)*z-.5
 a=cv.warpAffine(im,np.array([[z,0,tx],[0,z,ty]],np.float32),(W,h),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 return a, lambda v:(round((v[0]-xx)*z),round((v[1]-yy)*z))
def lens(key,n,x,y,z=1.34,h=1440):return crop(get(key,n)[0],x,y,z,h)[0]
def circle(im,p,r,c,w):
 cv.circle(im,p,round(r),INK,w+4,cv.LINE_AA);cv.circle(im,p,round(r),c,w,cv.LINE_AA)
def ticks(im,x,y,r,c=(201,244,142),n=14,w=4):
 for ix in (-1,1):
  for iy in (-1,1):
   for i,j in [(1,0),(0,1)]:
    a=(x+ix*r,y+iy*r);b=(x+ix*(r-n*i),y+iy*(r-n*j))
    cv.line(im,a,b,INK,w+4,cv.LINE_AA);cv.line(im,a,b,c,w,cv.LINE_AA)
def merge(a,b):
 a[-3:]=b[:3]=INK;return np.vstack([a,b])
def side(key,n,z=3.0,h=1440,mark=True):
 src,m=get(key,n)
 x,y={'weakSide':(767,589),'replaySide':(579,519)}[key];im,at=crop(src,x,y,z,h)
 if mark:
  xx,yy=at(m['lamp']);ticks(im,xx,yy,55,(115,171,255) if m['led'] else (184,196,198),16,5)
 return im
def mapped(key,n,now,t,z=2.09,h=1440,hero=0,center=(451,578),allpts=False):
 src,m=get(key,n); im,at=crop(src,*center,z,h)
 pts=[at(m['pin'][i]) for i in [0,1,2,3,5,6,7,8,9,10,11]]
 for i,(x,y) in enumerate(pts,1):
  if not allpts and i not in (1,2,3,4):continue
  if not 16<x<W-16 or not 16<y<h-16:continue
  ink=GRN if i<now else YEL
  r=round(10*z)
  circle(im,(x,y),r,ink,6 if allpts else 8)
  if i==now:
   radius=r+21;circle(im,(x,y),radius,BLU,12)
  if (i in (now,hero) or (not allpts and i in (1,2,3))):
   xp=x;yp=y-(r+79)
   if i==1:yp=y+r+76
   if i==3:yp=y-r-87
   if yp<30:yp=y+r+76
   if yp>h-30:yp=y-r-76
   col=BLU if i==now else ink
   cv.line(im,(x,y+(-1 if yp<y else 1)*(r+32 if i==now else r+7)),(xp,yp),INK,3,cv.LINE_AA)
   text(im,f'P{i:02}',xp,yp,39,col,(255,255,255) if i==now else INK)
 return im
def couple(t,j,now,hero,z=2.35):
 a=mapped('replayTop',j,now,t,z,807,hero,(414,575))
 b=side('replaySide',j,3.7,633)
 return merge(a,b)
def pinTop(j,t,z=2.57,h=1440):
 src,m=get('replayTop',j);im,at=crop(src,489,582,z,h)
 x,y=at(m['pin'][2]);circle(im,(x,y),46,YEL,8);xx,yy=at(m['lower']);ticks(im,xx,yy+59,135,(208,239,121),30,6);return im
def shift(t,back=False):
 src,m=get('side-reference');z=1.9+(.38*E(t,13,16.4) if not back else .27)
 im,at=crop(src,337+39*E(t,13,16.4),468,z)
 _,before=crop(src,337,468,1.90)
 if back:before=at
 mix=im.copy()
 for i in (0,1,2,3,5,6,7,9):
  p=before(m['pin'][i]); circle(mix,p,21,YEL,5)
  if not back and t>16.4:
   p1=at(m['pin'][i]);cv.line(mix,p,p1,INK,3,cv.LINE_AA);circle(mix,p1,8,(241,245,243),4)
 return cv.addWeighted(im,E(t,21.6,23.2) if back else 0,mix,1-E(t,21.6,23.2) if back else 1,0)
@lru_cache(48)
def ui(which,mode,step,lit=True):
 im=Image.new('RGB',(958,548),'#eef2f0' if which=='l' else '#15242c');d=ImageDraw.Draw(im)
 def tx(x,y,s,n,col='#172932',a='lm'):d.text((x,y),s,col,font=font(n),anchor=a)
 if which=='l':
  tx(49,56,'Codex',44);d.line((46,108,912,108),fill='#cad4d3',width=3)
  request,response={'lamp':('侧面只看灯。','俯拍来定位置。'),'run':('同一批录像，再跑一次。','对比两版结果。'),'model':('换工具，还得改代码吗？','先换兼容的模型。')}[mode]
  n=57;w=font(n).getlength(request)+70
  d.rounded_rectangle((910-w,139,910,252),28,'#c4e7df')
  tx(875,189,request,n,'#183436','rm')
  if step:
   tx(46,310,'Codex',32,'#207365');tx(46,390,response,59)
 else:
  tx(38,57,'BR-SOP',39,'#c8e1df');d.line((39,104,916,104),'#40585e',3)
  if mode=='models':
   tx(36,170,'models / tool_detection',52,'#94e5d2')
   d.rounded_rectangle((39,236,715,335),15,'#243e48')
   tx(65,280,'tool_v2.onnx' if step else 'tool_v1.onnx',57,'#f2f5f2')
  elif mode=='cpu':
   tx(333,58,'同批录像 · CPU 回放',37,'#b5cac9')
   for i,(name,fraction,num) in enumerate([('原来',1,'4:48'),('现在',.608,'2:55')]):
    if step<=i*12:continue
    y=158+i*134;tx(43,y,name,41,'#d8e7ed');f=E(step,i*12,i*12+10)
    if f>.01:d.rounded_rectangle((43,y+41,43+457*f*fraction,y+63),10,'#91a5b0' if i==0 else '#5febbf')
    if f>=1:tx(233,y,num,60,'#c8d7db' if i==0 else '#8eeece')
  else:tx(48,192,'双路回放',66,'#9ee6d0')
 out=cv.cvtColor(np.asarray(im),cv.COLOR_RGB2BGR)
 return out if lit else cv.convertScaleAbs(out,alpha=.50,beta=5)
device.ui=ui
def chat(t,a,b,k,delay=1.95):
 e=E(t,a,b);im=device.device_frame('deskLaptop',k,'idle',int(t>=a+delay),'l')
 return crop(im,565,504,1.60+.13*e)[0]
def monitor(t,a,b,k,n):
 im=device.device_frame('deskMonitor','run',k,n,'r')
 return crop(im,504,453,1.35+.125*E(t,a,b))[0]
def shot(t):
 if t<2.57:
  j=unit(t,.29,2.55,92);im=couple(t,j,2,3,2.11+.24*E(t,0,.83))
  text(im,'画面为模拟',165,68,32,INK,(212,226,225),1-E(t,2.04,2.48))
  return im
 if t<4.19:
  im=mapped('top-reference',0,2,t,2.57+.15*E(t,2.57,4.19),hero=3,center=(386,578));text(im,'请测 P02',540,1185,53,BLU);return im
 if t<6.5:
  if t<5.31:return mapped('one-top',unit(t,4.19,5.27,43),2,t,2.25,hero=2,center=(367,578))
  return mapped('top-reference',0,3,t,2.25+.17*E(t,5.31,6.5),hero=2,center=(367+39*E(t,5.31,6.5),578))
 if t<8.25:return lens('weakTop',unit(t,6.5,8.25,79),365,608,1.64+.31*E(t,6.5,8.25))
 if t<11.5:return side('weakSide',unit(t,8.25,11.5,79),2.11+1.41*E(t,8.25,10.16))
 if t<13:
  im=device.device_frame('workWide','lamp','idle',0,'r');return crop(im,494,506,1.34+.08*E(t,11.5,13))[0]
 if t<18:return shift(t)
 if t<21.25:return pinTop(unit(t,18,21.25),t,1.49+.91*E(t,18,20.1))
 if t<23.5:return shift(t,True)
 if t<27.5:return chat(t,23.5,25.23,'lamp',2.14)
 if t<29.6:return side('replaySide',unit(t,27.5,29.6,42),2.8+.45*E(t,27.5,29.6))
 if t<32.5:
  j=42+unit(t,30.8,32.5,53)
  return merge(pinTop(j,t,2.66,790),side('replaySide',j,3.18,650))
 if t<35.5:return chat(t,32.5,34.19,'run',1.69)
 if t<39.5:return monitor(t,35.5,38.38,'cpu',min(24,1+int((t-35.5)*9.9)))
 if t<41.21:return lens('weakTop',unit(t,39.5,41.21,79),317,610,1.72+.34*E(t,39.5,41.21))
 if t<43.1:return side('weakSide',unit(t,41.21,43.1,79),2.52+.22*E(t,41.21,43.1),mark=False)
 if t<44:return lens('wrench',native(t,42.75),547,531,1.34)
 if t<46.53:
  # Pan across all eleven targets, including rows outside portrait crop.
  return mapped('top-reference',0,1,t,1.36,center=(681-284*E(t,44,46.32),578),allpts=True)
 if t<47.96:return mapped('weakTop',unit(t,46.53,47.96,79),1,t,2,hero=1,center=(346,620))
 if t<49.25:return mapped('top-reference',0,2,t,2.13,hero=3,center=(354,585))
 if t<51.5:return couple(t,unit(t,49.25,51.5),2,3,2.17+.14*E(t,49.25,51.12))
 if t<53:
  im=mapped('top-reference',0,2,t,2.27,hero=3,center=(384,598));text(im,'请测 P02',540,1093,53,BLU);return im
 if t<55:return mapped('one-top',unit(t,53,54.95,43),2,t,2.28,hero=2,center=(384,594))
 if t<57:return mapped('top-reference',0,3,t,2.28+.05*E(t,55,57),hero=2,center=(384+60*E(t,55,56.8),594))
 if t<59.32:return couple(t,unit(t,57,59.32),3,3,2.29)
 if t<60.5:return mapped('top-reference',0,4,t,1.59,hero=3,center=(335,579))
 if t<62.2:return lens('opening',unit(t,60.5,62.2,66),585,555,1.64+.23*E(t,60.5,62.2))
 if t<64.5:return side('replaySide',unit(t,62.2,64.5),2.61+.37*E(t,62.2,64.5),mark=False)
 if t<67:return lens('wrench',native(t,65.18),543,553,1.34+.055*E(t,64.5,67))
 if t<69.5:return lens('blue',native(t,67.63),544,527,1.34+.06*E(t,67,69.5))
 if t<70.5:return lens('unclampV3',unit(t,69.5,70.5,48),562,523,1.55)
 if t<71.77:return lens('carryV3',unit(t,70.5,71.77,70),540,647,1.34)
 if t<74:return lens('duo',min(20,native(t,73.62)),520,540,1.34)
 if t<76.6:return lens('duo',native(t,74.13,20),520+6*E(t,74,76.6),540,1.34+.035*E(t,74,76.6))
 if t<79:return lens('topduo',native(t,76.60,69),546,540,1.34+.035*E(t,76.6,79))
 if t<81.5:return lens('wrench',native(t,79.25),556,543,1.47-.13*E(t,79,81.5))
 if t<83.33:return crop(device.device_frame('deskEst','model','models',0,'all'),602,540,1.34+.07*E(t,81.5,83.33))[0]
 if t<86.5:return monitor(t,83.33,86.5,'models',int(t>85.1))
 if t<91:return chat(t,86.5,88.3,'model',2.52)
 im=crop(device.device_frame('deskWide','model','models',1,'all'),676-72*E(t,91,93),530,1.46-.12*E(t,91,93))[0]
 return cv.convertScaleAbs(im,alpha=1-E(t,92.55,93))
def qa():
 times=[.35,1.24,2.94,4.8,5.8,7.24,9.75,12.1,13.5,16.31,19.33,22.11,24.47,26.3,28.9,31.1,34.3,38.61,42.1,43.61,44.1,47.54,50.35,52.2,54.16,56.09,58.2,60.01,61.44,63.6,65.75,68.41,69.91,71.25,73,75.15,77.95,80.33,82.5,84.2,85.65,89.85,91.49]
 for idx in range(0,len(times),16):
  sheet=np.zeros((4*432,4*324,3),np.uint8)
  for k,q in enumerate(times[idx:idx+16]):
   try:b=shot(q)
   except FileNotFoundError:continue
   b=cv.resize(b,(324,432),interpolation=cv.INTER_AREA);cv.putText(b,str(q),(12,413),0,.61,(250,250,255),2,cv.LINE_AA)
   i,j=divmod(k,4);sheet[i*432:(i+1)*432,j*324:(j+1)*324]=b
  cv.imwrite(f'qc{idx//16}.jpg',sheet)
def render(i):
 a,b=round(FPS*V[i]),round(FPS*V[i+1]);st=time.monotonic()
 output=f'clip{i:02}.mp4'
 cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1440','-r','60','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-maxrate','1270k','-bufsize','1660k','-g','120','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',output]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 try:
  for j in range(a,b):
   im=shot(j/FPS)
   if im.shape!=(1440,1080,3):raise ValueError(j)
   p.stdin.write(np.ascontiguousarray(im).data)
 finally:p.stdin.close()
 if p.wait()!=0:raise RuntimeError(i)
 print('Encoded',i,output,b-a,round(time.monotonic()-st,1),flush=True)
def mux():
 Path('concat.txt').write_text(''.join(f"file 'clip{i:02}.mp4'\n" for i in range(len(V)-1)))
 sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','concat.txt','-i','mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','144k','-movflags','+faststart','EP08_顺序检测与换工具_画面修订版_1080x1440_60帧.mp4'],check=True)
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='qc':qa()
 if cmd=='render':
  with ProcessPoolExecutor(max_workers=int(os.getenv('WORKERS','4'))) as pool:
   list(pool.map(render, map(int,sys.argv[2:]) if len(sys.argv)>2 else range(len(V)-1)))
 if cmd=='mux':mux()
