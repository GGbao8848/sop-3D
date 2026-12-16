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

paper,fg,sub,rule,bubble,mist,accent=map(rgb,['fdfdfc','202123','626870','e8e9e8','f0f0ef','d8dcde','176658'])
def chip(im,txt,x,y,w=None):
 w=w or textmask(txt,Q(13),True,0).shape[1]/F+18
 rr(im,x,y-13,w,26,6,rgb('142125'));text(im,txt,x+9,y,13,white,'l')
def redbox(im,pt,r=30,t=1):
 x,y=pt;c=rgb('e33835')
 cv.rectangle(im,P((x-r,y-r)),P((x+r,y+r)),red,Q(2.5),A)
 if 0<t<.65:
  d=10*(1-out(t/.65));box4(im,x-r-d,y-r-d,2*r+2*d,2*r+2*d,c,2,12)
