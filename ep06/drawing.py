"""EP06 · 从看见工具到认准螺柱 / 共享字幕、聊天和证据绘图组件"""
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
# compose60.py supplies new approved backdrop and attachments of the same scene.
def cam(*_):raise NotImplementedError('use compose60.py')
def attach_frame(*_):raise NotImplementedError('use compose60.py')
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
def row(im,done=(),at=1,new=-1,y=392):
 left=9;w=43;gap=5
 for j in range(11):
  x=left+j*(w+gap);good=j in done;col=mint if good else yellow;lift=6*math.sin(math.pi*sat(at/.3)) if j==new else 0
  rr(im,x,y-lift,w,64,8,col);text(im,f'{j+1:02}',x+21,y+21-lift,20,ink)
  if good:ticks(im,x+21,y+47-lift,12,ink,2.7)
  else:circle(im,(x+21,y+47-lift),5,ink,1.6)
