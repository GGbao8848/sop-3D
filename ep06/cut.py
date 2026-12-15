"""EP06 · 从看见工具到认准螺柱 / 100 BPM / 30 fps / offline motion compositor"""
import numpy as np, cv2 as cv, sys, os, json, math, subprocess, functools
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
cv.setNumThreads(1); tau=math.tau; cache=functools.lru_cache
S=int(os.getenv('SIZE','1080'));F=S/540;Q=lambda x:round(x*F);P=lambda xy:(Q(xy[0]),Q(xy[1]))
def rgb(h):return tuple(bytes.fromhex(h)[::-1])
white,ink,ice,mint,yellow,orange,red,blue,sea,muted=map(rgb,['ffffff','102239','e1fbff','49f4ab','ffce4d','ff8831','fe474a','176fea','034b54','a1bacb'])
A=cv.LINE_AA
def sat(x):return min(1,max(0,x))
def ease(t,a=0,b=1):x=sat((t-a)/(b-a));return x*x*(3-2*x)
def out(x):return 1-(1-sat(x))**3
def lerp(a,b,t):return a+(b-a)*t
def mix(m,n,p):return cv.addWeighted(m,1-sat(p),n,sat(p),0)
def line(im,a,b,c,w=2):cv.line(im,P(a),P(b),c,max(1,Q(w)),A)
def circle(im,p,r,c,w=-1):cv.circle(im,P(p),max(1,Q(r)),c,Q(w) if w>0 else -1,A)
def rr(im,x,y,w,h,r,c):
 r=max(0,min(r,w/2,h/2));x,y,w,h,r=map(Q,(x,y,w,h,r));cv.rectangle(im,(x+r,y),(x+w-r,y+h),c,-1);cv.rectangle(im,(x,y+r),(x+w,y+h-r),c,-1)
 if r:
  for px in [x+r,x+w-r]:
   for py in [y+r,y+h-r]:cv.circle(im,(px,py),r,c,-1,A)
def box4(im,x,y,w,h,c,th=2,l=14):
 for i in [0,1]:
  for j in [0,1]:
   p=x+w*i,y+h*j;line(im,p,(p[0]+l*(1-2*i),p[1]),c,th);line(im,p,(p[0],p[1]+l*(1-2*j)),c,th)
@cache(200)
def font(sz,b):
 return ImageFont.truetype(os.environ.get('NOTO_DIR','/usr/share/fonts/opentype/noto')+'/NotoSansCJK-'+('Bold' if b else 'Regular')+'.ttc',sz,index=2)
@cache(1200)
def textmask(s,sz,b,sw):
 ft=font(sz,b);x,y,r,d=ft.getbbox(s,stroke_width=sw);m=Image.new('L',(max(1,r-x+6),max(1,d-y+6)));ImageDraw.Draw(m).text((3-x,3-y),s,font=ft,fill=255,stroke_width=sw,stroke_fill=255)
 return np.asarray(m)
def text(im,s,x,y,size=20,c=white,align='m',bold=True,edge=0,alpha=1):
 if alpha<=0 or not s:return
 for sw,color in ([(Q(edge),ink),(0,c)] if edge else [(0,c)]):
  mask=textmask(s,Q(size),bold,sw);h,w=mask.shape
  i=Q(x)-({'m':w//2,'r':w,'l':0}[align]);j=Q(y)-h//2
  a=max(0,i);b=max(0,j);r=min(i+w,im.shape[1]);d=min(j+h,im.shape[0])
  if r<=a or d<=b:continue
  m=mask[b-j:d-j,a-i:r-i].astype('float32')*(alpha/255.)
  roi=im[b:d,a:r];m=m[:,:,None];roi[:]=roi*(1-m)+np.array(color,'float32')*m
def ticks(im,x,y,r,c=ink,w=3):
 line(im,(x-r*.48,y),(x-r*.13,y+.36*r),c,w);line(im,(x-r*.13,y+.36*r),(x+r*.54,y-.36*r),c,w)
def tag(im,s,x,y,fg=white,bg=ink,sz=16,align='l'):
 w=textmask(s,Q(sz),True,0).shape[1]/F+19;x-={'l':0,'r':w,'m':w/2}[align]
 rr(im,x,y-15,w,30,8,bg);text(im,s,x+w/2,y,sz,fg)
def vign(im,top=False):
 global shade
 n=Q(146)
 if top:im[:n]=cv.multiply(im[:n],shade[::-1],dtype=cv.CV_8U)
 else:im[-n:]=cv.multiply(im[-n:],shade,dtype=cv.CV_8U)
shade=np.tile((1-.83*np.linspace(0,1,Q(146))**1.06).astype('float32')[:,None,None],(1,S,3))
def cap(im,s,y=470):
 vign(im);text(im,s,270,y,25,white,edge=1.5)
def scale(im,z=1,x=270,y=270,px=270,py=270):
 u=px-z*x;v=py-z*y
 if abs(z-1)<.0001 and abs(u)+abs(v)<.001:return im.copy()
 M=np.float32([[z,0,F*u],[0,z,F*v]])
 return cv.warpAffine(im,M,(S,S),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT101)
@cache(58)
def file(key):
 src=cv.imread(key+'.jpg');assert src is not None,key;return src,json.load(open(key+'.json'))
def cam(k,z=1,x=270,y=270,px=270,py=270):
 m,d=file(('tween/' if k.startswith('p') and k[1].isdigit() else 'rush/')+k)
 a,b=px-z*x,py-z*y;w=z*S/m.shape[1];mat=np.float32([[w,0,F*a],[0,w,F*b]])
 img=cv.warpAffine(m,mat,(S,S),borderMode=cv.BORDER_REFLECT101)
 coords={key:np.array(val)*540*z+np.array([a,b]) for key,val in d.items() if key!='led'}
 return img,coords
def shot(k,f,*arg):return cam(k+f'{round(sat(f)*100):03}',*arg)
def ret(im,p,r,c,t=0,mode=0):
 x,y=p
 circle(im,p,r,ink,4);circle(im,p,r,c,2.35)
 if mode:
  for angle in [0,90,180,270]:
   a=math.radians(angle);d=np.array([math.cos(a),math.sin(a)])
   line(im,p+(r-5)*d,p+(r+6)*d,ink,3.5);line(im,p+(r-5)*d,p+(r+6)*d,c,1.8)
 if 0<=t<.52:
  lay=im.copy();circle(lay,p,r+26*out(t/.52),c,2);im[:]=mix(im,lay,(1-t/.52)*.9)
def ID(im,p,i,c,t=1,at=0,rad=23,mark=False):
 x,y=p;ret(im,p,rad,c,t,1)
 if i==4:
  if mark:
   line(im,(x-8,y-8),(x+8,y+8),red,3.2);line(im,(x+8,y-8),(x-8,y+8),red,3.2)
  return
 d=-1 if at==0 else 1
 cx=x+d*(rad+19);cy=y-rad-3
 circle(im,(cx,cy),16,ink);circle(im,(cx,cy),14,c);text(im,f'{i+1:02}',cx,cy,14,ink)
def light(im,p,t):
 if t>=0:
  ret(im,p,23+2*math.sin(t*4),white,t)
  x,y=p
  if x<367:line(im,(x+23,y),(x+60,y-28),white,2);circle(im,(x+60,y-28),3,white)
def detector(im,d,t):
 l,u=d['lower'],d['upper'];a=min(l[0],u[0])-36;b=u[1]-5;w=abs(l[0]-u[0])+72;h=l[1]-b+15
 extra=24*(1-out(t/.6));a-=extra;b-=extra;w+=extra*2;h+=extra*2
 box4(im,a,b,w,h,ink,5,20);box4(im,a,b,w,h,mint,3,20)
 if a>93:tag(im,'工具',a-10,b+15,ink,mint,15,'r')
 elif b>60:tag(im,'工具',a,b-17,ink,mint,15)
def pointer(im,x,y,click=1):
 pts=np.array([P((x+dx,y+dy)) for dx,dy in [(0,0),(3,28),(10,21),(17,32),(23,28),(16,18),(26,16)]],np.int32)
 cv.fillPoly(im,[pts],white,A);cv.polylines(im,[pts],True,ink,Q(2),A)
 if 0<=click<.4:circle(im,(x,y),6+19*out(click/.4),white,2)
def crop(im,y,h):return im[Q(y):Q(y+h)]
def paste(im,m,x,y,w,h):
 a,b=Q(x),Q(y);u,v=Q(x+w),Q(y+h)
 aa,bb,uu,vv=max(0,a),max(0,b),min(im.shape[1],u),min(im.shape[0],v)
 if aa>=uu or bb>=vv:return
 tile=cv.resize(m,(u-a,v-b),interpolation=cv.INTER_AREA if m.shape[1]>u-a else cv.INTER_LINEAR)
 im[bb:vv,aa:uu]=tile[bb-b:vv-b,aa-a:uu-a]
def blur(im,r):
 w=137;sub=cv.resize(im,(w,w),interpolation=cv.INTER_AREA);sub=cv.GaussianBlur(sub,(0,0),max(.1,r*.245));return cv.resize(sub,(S,S))
def pill(im,x,y,s,sz=15,fg=ink,bg=mint):
 w=textmask(s,Q(sz),True,0).shape[1]/F+22;rr(im,x-w/2,y-16,w,32,16,bg);text(im,s,x,y,sz,fg)
def title(im,s,t):
 vign(im);text(im,s,30,455+14*(1-out(t/.32)),31,white,'l',edge=1.25)
def pair(j,v,tm,track=False,gate=None):
 a,b=shot(f'p{j}side',v,1.04,270,271);u,d=shot(f'p{j}top',v,1.055,270,270)
 l=b['lamp']; p=d['pin'][j]
 if track:detector(a,b,tm)
 if .54<=v<.79:light(a,l,tm)
 ID(u,p,j,(mint if (gate if gate is not None else .53<=v<.95) else yellow) if j!=4 else red,tm,j in [1,2],24,j==4 and v>.53)
 return a,u
def montage(j,v,t,caption):
 a,b=pair(j,v,t);m=a.copy()
 m[:Q(266)]=crop(a,121,266);m[Q(270):]=crop(b,240,270);m[Q(266):Q(270)]=white
 tag(m,'侧面 · 看灯',22,61);tag(m,'顶部 · 找位置',22,297)
 cap(m,caption,503);return m
def manual(t,ai=False):
 x=ease(t,0,2.6);m,d=cam('platetop000',1.78+.13*x,208+6*x,326,270,270);p=d['pin'][0];q=p+np.array([110,-86]);f=ease(t,1.4,2.64 if not ai else 2.0);u=q+(p-q)*f
 if f<.995:
  for i in range(0,12,2):line(m,p+(u-p)*i/12,p+(u-p)*(i+1)/12,ink,2)
  ret(m,p,33,white,1)
 ID(m,u,0,red if f<.98 else mint,t-(2.64 if not ai else 2),1,34)
 if not ai:
  pt=u+np.array([14+65*(1-ease(t,.1,1.23)),12+46*(1-ease(t,.1,1.23))]);pointer(m,*pt,t-1.32)
 else:
  if .2<t<2.24:
   v=round(420*ease(t,.2,2.24)+44);line(m,(v,44),(v,442),mint,2)
   for point in [d['pin'][3],d['pin'][4],d['pin'][1]]:
    if point[0]<v:box4(m,point[0]-19,point[1]-19,38,38,sea,2,10)
 return m
def shift(t,correct=False,side=False,variant=0):
 k='platemid000' if side else 'platetop000'
 z,x,y=(1.32,283,323) if side else (1.37,270,272)
 grow=1+.042*ease(t,0,4.55);z*=grow
 a=ease(t,.49,1.62);dx=a*(-54 if variant else 54);dy=a*(31 if variant else -39)
 b=ease(t,1.65,2.29) if correct else 0
 im,d=cam(k,z,x,y,270+dx,270+dy)
 pts=d['pin'];disp=np.array([dx,dy])*(1-b)
 for j in [0,1,2,3]:
  p=pts[j]
  if any(p < -12) or any(p > 552):continue
  if not side and variant==2 and j!=0:disp=np.zeros(2)
  if np.linalg.norm(disp)>7:
   circle(im,p,16,white,2)
   if j==0 or side:line(im,p,p-disp,sea,2)
  ID(im,p-disp,j,red if np.linalg.norm(disp)>6 else (mint if correct else yellow),t-2.29 if correct else t-1.62,j in [1,2],17 if side else 21)
 return im
THREAD=json.load(open('dialogue.json',encoding='utf-8'))
paper,fg,sub,rule,bubble,mist,accent=map(rgb,['fdfdfc','202123','626870','e8e9e8','f0f0ef','d8dcde','176658'])
def chip(im,txt,x,y,w=None):
 w=w or textmask(txt,Q(13),True,0).shape[1]/F+18
 rr(im,x,y-13,w,26,6,rgb('142125'));text(im,txt,x+9,y,13,white,'l')
def redbox(im,pt,r=30,t=1):
 x,y=pt;c=rgb('e33835')
 cv.rectangle(im,P((x-r,y-r)),P((x+r,y+r)),red,Q(2.5),A)
 if 0<t<.65:
  d=10*(1-out(t/.65));box4(im,x-r-d,y-r-d,2*r+2*d,2*r+2*d,c,2,12)
@cache(5)
def attach_frame(index):
 if index==0:
  im,d=cam('platetop000',1.42,205,338)
  p=d['pin'][0];g=p+np.array([77,-62]);redbox(im,g,31)
  circle(im,p,21,white,2);line(im,p+(18,-14),g+(-29,20),ink,2)
 else:
  im=sidecheck(1.54)
 return crop(im,122,279)
def clipped(img,x,y,w,h,color):
 rr(img,x,y,w,h,11,color)
def chat(q,dur,which):
 # Square, full-screen-contained window over lightly treated industrial footage.
 base,_=cam('all_angle000',1.0+q*.002) if which in [0,2] else cam('platemid000',1.04+q*.003)
 m=mix(base,blur(base,12),.66)
 m=cv.convertScaleAbs(m,alpha=.78,beta=7)
 stage=m.copy()
 x0,y0,w0,h0=22,29,496,481
 rr(stage,25,37,497,480,21,rgb('182326'))
 rr(stage,x0,y0,w0,h0,19,paper)
 text(stage,'ChatGPT',47,55,18,fg,'l')
 text(stage,'车间调试',143,55,13,sub,'l',False)
 text(stage,'对话节选重构',491,55,12,sub,'r',False)
 line(stage,(22,76),(518,76),rule,1)
 vp0,vp1=81,453
 # Row geometry and cumulative thread. Prior exchanges stay in the same transcript.
 rows=[];cy=18;seq=THREAD[:which+1];has_attachment=bool(seq[-1]['attachment'])
 type_start=.62;send=2.95 if has_attachment else 2.23
 wait=send+.52;reply=wait+.66;type_end=reply+1.75
 qq=min(q,dur-.01)
 max_y=0;target_scroll=0
 for i,record in enumerate(seq):
  live=i==which;userp=1 if not live else ease(qq,.48,send-.03)
  aip=1 if not live else sat((qq-reply)/1.75)
  rows.append((i,cy,userp,aip,live))
  cy+=167 if record['attachment'] else 85
  if not live or qq>wait:
   max_y=cy+86;cy+=103
  else:max_y=cy+7
  if live:
   if i==0:
    target_scroll=max(0,max_y-(vp1-vp0))
   else:
    prior=rows[-2][1];start=max(0,prior+144-(vp1-vp0))
    end=max(0,max_y-(vp1-vp0)+24)
    target_scroll=lerp(start,end,ease(qq,.19,1.44))
 # Paint content only within scroll viewport; header/footer cutoffs intentionally fixed.
 content=stage.copy()
 fill=(vp0-target_scroll)
 for i,top,up,ap,live in rows:
  record=seq[i];yy=fill+top;file=record['attachment']
  if yy>vp1+16 or yy+(264 if file else 185)<vp0:continue
  if file:
   rr(content,234,yy,258,89,13,bubble)
   if (not live) or qq>.29:
    paste(content,attach_frame(i),247,yy+9,104,59)
    text(content,record['attachment'][:4],362,yy+28,13,fg,'l')
    text(content,'模拟截图',362,yy+55,11,sub,'l',False)
   yy+=96
  rr(content,164,yy,328,64,14,bubble)
  sz=16 if i!=3 else 16
  chars=round(up*sum(map(len,record['user'])))
  for j,l in enumerate(record['user']):
   outp=l[:max(0,chars)];chars-=len(l)
   text(content,outp,179,yy+19+j*24,sz,fg,'l',False)
  if live and .54<qq<send and math.sin(qq*12)>0 and up<1:
   # In-progress typing kept subtle; no kinetic letter chase.
   circle(content,(478,yy+50),2,accent)
  yy+=80
  if not live or qq>wait:
   line(content,(52,yy+21),(52,yy+76),rule,2)
   text(content,'ChatGPT',66,yy+13,13,fg,'l')
   chars=round(ap*sum(map(len,record['ai'])))
   for j,l in enumerate(record['ai']):
    outp=l[:max(0,chars)];chars-=len(l)
    text(content,outp,66,yy+39+j*22,16,fg,'l',False)
   if live and qq<reply:
    for j in range(3):circle(content,(69+8*j,yy+44),2.1,accent if j==int(qq*9)%3 else mist)
 stage[Q(vp0):Q(vp1)]=content[Q(vp0):Q(vp1)]
 # Layered scroll indication. Composer is inert and conveys that this is a reconstruction.
 line(stage,(503,88),(503,443),rule,2)
 k=355*min(1,(vp1-vp0)/(max(max_y,1)));sy=min(443-k,88+355*target_scroll/max(max_y,1))
 line(stage,(503,sy),(503,sy+k),mist,2)
 line(stage,(22,459),(518,459),rule,1)
 rr(stage,45,469,451,28,14,rgb('f7f7f7'))
 text(stage,'＋',58,483,13,sub,'l',False);text(stage,'消息',77,483,12,sub,'l',False)
 circle(stage,(478,483),8,fg);line(stage,(478,487),(478,479),white,1.4);line(stage,(475,482),(478,479),white,1.4);line(stage,(478,479),(481,482),white,1.4)
 # Open from evidence and return to it; previous user/assistant text is not reset.
 fade=out(qq/.34)*(1-ease(qq,dur-.24,dur))
 return mix(m,stage,fade)
def sidecheck(t):
 m,d=cam('platemid000',1.303+t*.014,285,341);offset=np.array([-55,38])*(1-ease(t,1.53,2.81))
 for j in [0,1,2,3,5]:
  p=d['pin'][j]
  a=d['tip'][j];b=p+offset
  line(m,b,a+offset,ink,4);line(m,b,a+offset,mint if t>=2.72 else red,2)
  ret(m,b,16,mint if t>=2.72 else red,t-2.81)
  circle(m,a+offset,4,sea)
 return m
targets=(0,1,2,3,5,6,7,8,9,10,11)
def index_all(im,d,t,done=()):
 for n,k in enumerate(targets):
  if t<.12+n*.156:continue
  x,y=d['pin'][k];col=mint if n in done else yellow;dt=t-.12-n*.156
  ret(im,d['pin'][k],11,col,dt)
  if n in done:
   line(im,(x-6,y+11),(x+6,y+11),mint,3)
  rr(im,x-11,y-26,22,15,5,ink)
  text(im,f'{n+1:02}',x,y-18,11,col)
def row(im,done=(),at=1,new=-1,y=392):
 left=9;w=43;gap=5
 for j in range(11):
  x=left+j*(w+gap);good=j in done;col=mint if good else yellow;lift=6*math.sin(math.pi*sat(at/.3)) if j==new else 0
  rr(im,x,y-lift,w,64,8,col);text(im,f'{j+1:02}',x+21,y+21-lift,20,ink)
  if good:ticks(im,x+21,y+47-lift,12,ink,2.7)
  else:circle(im,(x+21,y+47-lift),5,ink,1.6)
def sop(j,t,dur,kind):
 delay=kind=='delay';ver=6.2 if delay else 2.65
 if delay:
  v=np.interp(t,[0,1.32,2.45,2.95,3.64,4.91,5.55,dur],[0,.16,.34,.55,.68,.91,1,1])
 else:v=np.interp(t,[0,.48,1.25,1.65,2.5,3.2,4.3,dur],[0,.16,.34,.55,.68,.86,1,1])
 a,u=pair(j,v,t-(2.95 if delay else 1.65),gate=(t>=ver or kind=='repeat'));im=np.full((S,S,3),ink,np.uint8)
 if kind=='intro':u,d=cam('all_top000',1+t*.007);a,_=cam('plateside000')
 if kind=='intro':
  index_all(u,d,t)
 # live views: retain a neutral control rail, not a dashboard.
 paste(im,crop(u,81,375),0,0,540,375)
 x=380 if j in [0,3,4] else 15
 if kind=='intro':x=205
 rr(im,x-3,13,151,151,5,white) if kind!='intro' else None
 paste(im,a,x,16,145,145) if kind!='intro' else None
 if kind!='intro' and .54<=v<.79:circle(im,(x+12,29),5,red)
 if kind=='intro':status='20 颗里，只查这 11 颗' if t<2.5 else '黄色待查，绿色查过'
 elif delay:
  if t<2.94:status='盯住 03，先别看灯'
  elif t<4.15:status='灯已经亮了'
  elif t<6.2:status='工具抬起来了，03 还是黄的'
  else:status='现在才变绿'
 elif kind=='repeat':status='再查一遍 01' if t<2.65 else '还是 01，不多算一次'
 elif kind=='outside':status='这颗不在清单里' if t<2.65 else '灯亮了，也不记'
 elif j==0:status='先检查 01' if t<2.65 else '位置对，灯也亮了'
 else:status='再换到 02' if t<2.65 else '这次，02 也亮绿了'
 done=[] if kind=='intro' or (j==0 and kind!='repeat' and t<ver) else [0]
 if j==1 and t>=ver:done.append(1)
 if delay:done=[0,1]+([2] if t>=ver else [])
 if t>ver and kind in ('pass','delay') and t<ver+.65:
  pulse=lerp(14,22,math.sin(math.pi*sat((t-ver)/.65)));circle(im,(30+48*j,415),pulse,mint,2)
 row(im,done,t-ver,j if kind in ('pass','delay') else -1)
 if delay:
  tag(im,'延迟示意 · 非实测',199,333,white,ink,14,'r')
  y=363;line(im,(0,y),(t*540/dur,y),mint,3)
 text(im,status,270,495,21,white)
 return im
def edcap(im,title,detail=None):
 vign(im)
 text(im,title,29,454 if detail else 471,27,white,'l',edge=1.35)
 if detail:text(im,detail,30,489,16,ice,'l',False,edge=.8)
def check_point(im,d,i,t):
 c=rgb('2abb89') if t>=0 else rgb('f0b759')
 ID(im,d['pin'][i],i,c,t,i in (1,2),16)
def grade(im,f=1.):
 # Restrained colors, darker darks, clean steel highlights.
 g=cv.convertScaleAbs(im,alpha=1.055,beta=-7)
 gray=cv.cvtColor(cv.cvtColor(g,cv.COLOR_BGR2GRAY),cv.COLOR_GRAY2BGR)
 return mix(g,gray,.16*f)
def frame(i):
 t=i/30;k=int(np.searchsorted(cuts,t,side='right'))-1;start=cuts[k];q=t-start;dur=cuts[k+1]-start;p=q/dur;z=ease(p)
 conversation=False
 if k==0:
  im,d=shot('p0side',.22+.67*p,1.08+.025*z,279,285);im=grade(im)
  detector(im,d,.63+q);text(im,'我带 GPT-6.3 进车间',29,114,29,white,'l',edge=1.6)
  chip(im,'模型部署',26,488)
 elif k==1:
  im,d=cam('uselamp034' if q<.56 else 'uselamp056',1.07+.04*z,308,270);im=grade(im)
  if q>=.56:light(im,d['lamp'],q-.56)
  chip(im,'设备调试',26,488)
 elif k==2:
  im=sop(0,q+.69,4.57,'pass');chip(im,'现场验证',26,345)
 elif k==3:
  im,d=shot('p0side',.15+.65*p,1.06+.055*z,281,273);im=grade(im)
  detector(im,d,.45+q);edcap(im,'上集，先让 AI 认得工具')
 elif k==4:
  im,d=cam('platetop000',1.53+.08*z,221,322);im=grade(im)
  point=d['pin'][0];off=point+np.array([107,-64])*ease(q,.46,1.84)
  redbox(im,off,29,q-1.8);circle(im,point,21,white,2)
  if q>1.12:line(im,point+(21,-9),off+(-28,20),ink,2)
  edcap(im,'真正的问题：圈没对准','工具能找到，但不等于认准了哪一颗。')
 elif k==5:
  im=chat(q,dur,0);conversation=True
 elif k==6:
  im=manual(q,True);im=grade(im)
  edcap(im,'先只修红框里的这一颗','按原来的画面，对照改前和改后。')
 elif k==7:
  a=shift(1.75,False,False,2);b=shift(2.64,True,False,2);x=Q(540*ease(q,.63,2.32));im=a
  im[:,:x]=b[:,:x];im=grade(im)
  if 0<x<S:line(im,(x/F,62),(x/F,422),white,2)
  chip(im,'改后' if q>=2.0 else '改前',28,80)
  edcap(im,'同一张图，框回到点上','先验证这一处，不把整个画面一起改。')
 elif k==8:
  im=cam('all_side000',1.04+.11*z,270,296)[0] if q<3.2 else sidecheck(1.43)
  im=grade(im);edcap(im,'换到侧面，不能照搬','工件位置相同，看到的参照点不同。')
 elif k==9:
  im=chat(q,dur,1);conversation=True
 elif k==10:
  im=sidecheck(q*.91);im=grade(im)
  edcap(im,'先复现，再换参照','看不清时，不强行把框吸过去。')
 elif k==11:
  im=chat(q,dur,2);conversation=True
 elif k==12:
  im=montage(1,np.interp(q,[0,1.69,3.3,4.25,6.3,dur],[.05,.34,.55,.68,.88,1]),q-3.3,'同一条录像：灯亮，也得落在目标上')
 elif k==13:
  im=sop(0,np.interp(q,[0,2.7,dur],[0,3.4,6.92]),7.2,'intro')
 elif k in (14,15,16):
  idx,mode={14:(0,'pass'),15:(0,'repeat'),16:(4,'outside')}[k]
  im=sop(idx,np.interp(q,[0,dur],[0,7.18]),7.2,mode)
 elif k==17:
  im=sop(1,np.interp(q,[0,5.1,dur],[0,4.5,7.18]),7.2,'pass')
 elif k==18:
  im=sop(2,q,10.8,'delay')
 elif k==19:
  im=chat(q,dur,3);conversation=True
 elif k==20:
  im,d=cam('all_angle000',1.01+.042*z,270,274);im=grade(im);edcap(im,'这期先到这儿。','下一集，再找哪一步拖慢了。')
 else:
  im,d=cam('widewide000',1.22-.11*z,273,264);im=grade(im);edcap(im,'小宋在路上')
 if not conversation:
  # Explicitly illustrated; subtle upper margin does not interrupt the evidence.
  text(im,'三维模拟',512,28,13,white,'r',edge=1.1)
 if k in (3,4,6,7,8,10,12,20):
  text(im,'SOP  /  06',28,27,13,white,'l',edge=1)
 return im
cuts=[0,2.4,4.8,8.4,12.2,17,27.8,32.3,39,45,57,62.4,74.4,83.1,88,94.8,101.5,108.8,116,126.8,138,141.6,144]
def segment(i):
 begin=i*360;end=begin+360;os.makedirs('work',exist_ok=True)
 ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{S}x{S}','-r','30','-i','-','-an','-threads','2','-c:v','libx264','-crf','21' if S==540 else '19','-preset','veryfast','-maxrate','4200k','-bufsize','8400k','-pix_fmt','yuv420p','-g','60','-movflags','+faststart',f'work/cut{S}_{i:02}.mp4'],stdin=subprocess.PIPE)
 for j in range(begin,end):ff.stdin.write(frame(j).tobytes())
 ff.stdin.close();assert ff.wait()==0;print('segment',i,flush=True)
if __name__=='__main__':
 import multiprocessing as mp
 os.makedirs('export',exist_ok=True);os.makedirs('work',exist_ok=True)
 if len(sys.argv)>1 and sys.argv[1]=='inspect':
  for i,a in enumerate(cuts[:-1]):
   cv.imwrite(f'work/look{i:02}.jpg',frame(round((a+(cuts[i+1]-a)*.674)*30)))
 elif len(sys.argv)>1 and sys.argv[1]=='still':
  for s in sys.argv[2:]:cv.imwrite('export/still'+s+'.jpg',frame(round(float(s)*30)))
 else:
  with mp.Pool(int(os.getenv('JOBS','3'))) as pool:pool.map(segment,range(12),chunksize=1)
  open('work/conform.txt','w').write(''.join(f'file cut{S}_{k:02}.mp4\n' for k in range(12)))
  subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','work/conform.txt','-i','score.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',f'export/EP06_人和AI怎么一起干活_{S}p.mp4'],check=True)
