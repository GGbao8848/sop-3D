"""EP06 · 从看见工具到认准螺柱 / 100 BPM / 30 fps / offline motion compositor"""
import numpy as np, cv2 as cv, sys, os, json, math, subprocess, functools
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
cv.setNumThreads(1); tau=math.tau; cache=functools.lru_cache
S=int(os.getenv('SIZE','540'));F=S/540;Q=lambda x:round(x*F);P=lambda xy:(Q(xy[0]),Q(xy[1]))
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
 im[b:v,a:u]=cv.resize(m,(u-a,v-b),interpolation=cv.INTER_AREA if m.shape[1]>u-a else cv.INTER_LINEAR)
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
 for j,p in enumerate(pts[:4]):
  if not side and variant==2 and j!=0:disp=np.zeros(2)
  if np.linalg.norm(disp)>7:
   circle(im,p,16,white,2)
   if j==0 or side:line(im,p,p-disp,sea,2)
  ID(im,p-disp,j,red if np.linalg.norm(disp)>6 else (mint if correct else yellow),t-2.29 if correct else t-1.62,j in [1,2],17 if side else 21)
 return im
def chat(t,duration,kind):
 # Attachments, a single message/reply, the same image returned with the edit.
 if kind==0:
  source=shift(2,False,False,2);bg,_=cam('usemacro056',1.05+t*.018)
  request='这颗圈偏了，帮我找找原因。';reply='先把工件对齐，再看圈落在哪。';author='Codex';fn='顶部标记.png'
 elif kind==1:
  source=shift(2,False,True);bg,_=cam('platemid000',1.12+t*.02)
  request='侧面这段也试试，换个位置呢？';reply='换组参照点，再拿原片复查。';author='Codex';fn='侧面回放.mp4'
 else:
  source,_=cam('platetop000');bg,_=cam('widewide000',1.14+t*.043)
  index_all(source,cam('platetop000')[1],4)
  request='排 11 个号。查过亮绿，没查留黄。';reply='接上回放了，来试一遍。';author='Codex';fn='点位示意.png'
 f=out(t/.34)*(1-ease(t,duration-.3,duration));move=45*(1-f)
 cloud=mix(bg,blur(bg,15),f);layer=cloud.copy()
 X=105;Y=123+move+27*(1-out((t-1.22)/.44));w=399;h=159
 rr(layer,X+1,Y+5,w,h,21,sea);rr(layer,X,Y,w,h,21,ink)
 paste(layer,source,X+15,Y+14,109,89)
 text(layer,'我',X+142,Y+30,16,mint,'l');text(layer,fn,X+142,Y+67,19,white,'l')
 txt=request[:max(0,round(len(request)*sat((t-.4)/1.1)))]
 text(layer,txt+('▏' if .4<t<1.5 else ''),X+15,Y+129,19,white,'l')
 if t>1.5:ticks(layer,477,Y+42,11,mint,2)
 if t>1.88:
  ty=310+move+14*(1-out((t-1.88)/.37))
  rr(layer,34,ty+4,385,97,22,sea);rr(layer,34,ty,385,97,22,white)
  text(layer,author,55,ty+25,17,sea,'l')
  if t<3.13:
   for k in [0,1,2]:circle(layer,(66+15*k,ty+65+4*math.sin(t*9-k)),4,sea)
  else:
   text(layer,reply[:int(out((t-3.14)/.6)*len(reply))],54,ty+64,19,ink,'l')
 return mix(cloud,layer,f)
def sidecheck(t):
 m,d=cam('platemid000',1.303+t*.014,285,341);offset=np.array([-55,38])*(1-ease(t,1.53,2.81))
 for j,p in enumerate(d['pin'][:4]):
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
  ret(im,d['pin'][k],17,col,dt)
  if n in done:
   line(im,(x-8,y+17),(x+8,y+17),mint,3)
  rr(im,x-14,y-34,28,18,6,ink)
  text(im,f'{n+1:02}',x,y-25,12,col)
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
 if kind=='intro':u,d=cam('platetop000',1+t*.009);a,_=cam('plateside000')
 if kind=='intro':
  index_all(u,d,t)
 # live views: retain a neutral control rail, not a dashboard.
 paste(im,crop(u,81,375),0,0,540,375)
 x=380 if j in [0,3,4] else 15
 if kind=='intro':x=205
 rr(im,x-3,13,151,151,5,white) if kind!='intro' else None
 paste(im,a,x,16,145,145) if kind!='intro' else None
 if kind!='intro' and .54<=v<.79:circle(im,(x+12,29),5,red)
 if kind=='intro':status='只查这 11 颗' if t<2.5 else '黄色待查，绿色查过'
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
  circle(im,[(85,293),(370,289),(370,93)][j],14,mint);ticks(im,*[(85,293),(370,289),(370,93)][j],13,ink,2.6)
 row(im,done,t-ver,j if kind in ('pass','delay') else -1)
 if delay:
  tag(im,'延迟示意 · 非实测',199,333,white,ink,14,'r')
  y=363;line(im,(0,y),(t*540/dur,y),mint,3)
 text(im,status,270,495,21,white)
 return im
def scene(t):
 k=int(np.searchsorted(cuts,t,side='right'))-1;q=t-cuts[k];dur=cuts[k+1]-cuts[k];p=q/dur;z=ease(p)
 if k==0:
  im,d=shot('p0side',np.interp(q,[0,.27,.58,1.3,1.81,2.4],[.23,.335,.55,.68,.84,.96]),1.072+.09*z,271,289)
  pp=d['pin'][0];c=mint if q>.64 else yellow
  ret(im,pp,35,c,q-.64,1);line(im,pp+(-31,-13),pp+(-83,-63),ink,5);line(im,pp+(-31,-13),pp+(-83,-63),c,2)
  x,y=pp+(-119,-72)
  rr(im,x-42,y-26,84,52,13,c);text(im,'01',x-11,y,26,ink)
  if q>.64:ticks(im,x+19,y,14,ink)
  else:circle(im,(x+19,y),7,ink,2)
  text(im,'AI 盯住这颗',25,102,25,white,'l',edge=1.5)
  if .59<q<1.53:light(im,d['lamp'],q-.59)
 elif k==1:
  im,d=cam('platetop000',1.62+p*.21,212,332)
  point=d['pin'][0];off=point+np.array([110,-78])*ease(q,.13,.64)
  ID(im,off,0,red,q-.77,1,37)
  if q>.64:ret(im,point,31,white,q-.64);line(im,point+(27,-16),off+(-26,19),ink,2)
  cap(im,'圈偏了，查的是哪颗？')
 elif k==2:
  im,d=cam('plateortho000',1.01+.14*z,270,270)
  vign(im);vign(im)
  text(im,'我带 GPT-6.3 进车间',30,421+20*(1-out(q/.4)),32,white,'l',edge=1.5)
  text(im,'让电脑认准我查了哪颗螺丝',31,470,24,mint,'l',edge=1.2,alpha=out((q-.44)/.32))
 elif k==3:
  im,d=shot('p0side',.12+.75*p,1.04+.04*z,270,270)
  detector(im,d,q);cap(im,'上集，AI 学会了找工具')
 elif k==4:
  im,d=cam('studsside069',1.17+.35*z,270,260)
  ret(im,d['tip'][0],32,white,q-.84,1);cap(im,'这回要认的是底下这颗')
 elif k==5:
  if q<1.1:im,d=cam('uselamp034',1.1+.125*p,270,270)
  else:im,d=cam('uselamp056',1.07+.13*p,305,270);light(im,d['lamp'],q-1.1)
  cap(im,'侧面看得清红灯')
 elif k==6:
  im,d=shot('p0top',.04+.96*p,1.07+.14*z,254,280)
  ID(im,d['pin'][0],0,mint if q>1.47 else yellow,q-1.47,False,23)
  cap(im,'从上往下，才看得清位置')
 elif k==7:im=montage(0,np.interp(q,[0,1.31,2.46,3.65,4.8],[.05,.53,.68,.93,1]),q-1.31,'同一下，两边得对得上')
 elif k==8:
  im=shift(q);cap(im,'工件挪了，圈还在原地')
 elif k==9:
  im=manual(q);tag(im,'不用 AI · 手动调',26,85);cap(im,'我能把这个圈拖回来')
 elif k==10:
  im=shift(q,False,False,1);cap(im,'再挪一次，还得手动调？')
 elif k==11:im=chat(q,dur,0)
 elif k==12:
  im=manual(q,True);tag(im,'让 AI 改程序',26,85);cap(im,'先找到工件，再让圈跟着走')
 elif k==13:im=chat(q,dur,1)
 elif k==14:
  im=sidecheck(q);cap(im,'换到侧面，也得重新对一遍')
 elif k==15:
  a=shift(min(q*2.6,1.8),False,False,1);b=shift(min(q*2.6,2.65),True,False,1)
  x=Q(540*ease(q,.97,3.73));im=a;im[:,:x]=b[:,:x]
  if 0<x<S:line(im,(x/F,0),(x/F,540),white,4)
  if q<3:tag(im,'改之前',513,87,white,ink,16,'r')
  if q>1.69:tag(im,'改之后',27,87,ink,mint)
  cap(im,'我再拿同一段画面复查')
 elif k==16:
  im=montage(1,np.interp(q,[0,1.6,2.7,3.7,4.56,6.6],[.01,.34,.55,.68,.89,1]),q-2.7,'灯亮的时候，对准的是 02')
 elif k==17:im=chat(q,dur,2)
 elif k==18:im=sop(0,q,dur,'intro')
 elif 19<=k<=22:
  idx=[0,0,4,1][k-19];mode=['pass','repeat','outside','pass'][k-19];im=sop(idx,q,dur,mode)
  if q>4.37:
   # Macro evidence cut retaining the state strip.
   name=['p0side056','p0top056','p4top056','p1top056'][k-19];x,y=[(270,282),(195,339),(270,263),(342,341)][k-19]
   m,d=cam(name,1.55+.17*ease(q,4.37,dur),x,y)
   if k==19:light(m,d['lamp'],q-4.37)
   else:ID(m,d['pin'][idx],idx,red if idx==4 else mint,q-4.37,idx==1,34,idx==4)
   im[:Q(375)]=crop(m,86,375)
 elif k==23:
  im,d=cam('platetop000',1+.06*z)
  index_all(im,d,q,[0,1])
  cap(im,'查过哪颗、还差哪颗，一眼就知道')
  if q>3:
   pos=d['pin'][2];ret(im,pos,36+4*math.sin(q*6),white,(q-3)%.8)
 elif k==24:
  im,d=cam('p2top034',1.45+.33*z,346,206)
  ID(im,d['pin'][2],2,yellow,q%.96,1,40);cap(im,'不过，再盯一下 03')
 elif k==25:im=sop(2,q,dur,'delay')
 elif k==26:
  im,d=cam('usemacro056',1.16+.29*z,298,234)
  light(im,d['lamp'],q-.82);cap(im,'慢在哪儿？还得接着查')
 else:
  im,d=cam('widewide000',1.46-.34*z,273,264);vign(im);vign(im)
  text(im,'小宋在路上',270,422,32,white,edge=1.3);text(im,'下集，找出这一步慢在哪',270,467,19,mint,edge=1)
 # Small safety mark, kept off picture-in-picture.
 if not (18<=k<=22 or k==25):text(im,'三维模拟' if k not in [11,13,17] else '对话重现',511,30,14,white,'r',edge=1)
 else:text(im,'模拟复核',270,24,13,white,edge=1)
 if k not in [18,19,20,21,22,25]:
  # Frame numbers in the archive, not time telemetry in the video.
  if k in [2,3,4,5,6,8,10,14,16,23,24,26]:line(im,(26,27),(48,27),mint,4);text(im,'SOP   /   06',56,27,13,white,'l',edge=1)
 return im
cuts=[0,2.4,4.8,8.4,12,15.6,19.2,22.8,27.6,32.4,37.2,42,49.2,54,60,65.4,70.2,76.8,81.6,86.4,93.6,100.8,108,115.2,122.4,126,136.8,141.6,144]
def frame(i):
 t=i/30;im=scene(t)
 # 5-frame asymmetric directional camera smear around selected cuts; no hard flashes.
 for b in [2.4,4.8,8.4,15.6,19.2,27.6,37.2,49.2,60,70.2,81.6,115.2,122.4,136.8,141.6]:
  u=(t-b)*30
  if -4<u<4:
   k=(1-abs(u)/4)**2;im=cv.blur(im,(max(1,Q(27*k)),max(1,Q(2*k))));im=cv.convertScaleAbs(im,alpha=1-.09*k,beta=29*k)
   break
 return im
def segment(i):
 begin=i*360;end=begin+360;os.makedirs('work',exist_ok=True)
 ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{S}x{S}','-r','30','-i','-','-an','-threads','2','-c:v','libx264','-crf','21' if S==540 else '17','-preset','veryfast','-pix_fmt','yuv420p','-g','60','-movflags','+faststart',f'work/cut{S}_{i:02}.mp4'],stdin=subprocess.PIPE)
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
  subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','work/conform.txt','-i','score.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',f'export/EP06_11plus3_{S}p.mp4'],check=True)
