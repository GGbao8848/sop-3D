"""Portrait editorial recomposition using exact EP07 V3 plates, timing and audio."""
from __future__ import annotations
import os,sys,json,math,pathlib,functools,subprocess as sp
HERE=pathlib.Path(__file__).resolve().parent
V3=pathlib.Path(os.getenv('EP07_V3', HERE.parent/'ep07_v3')).resolve()
sys.path.insert(0,str(V3))
import cut_v3 as v
import director as d
cam=d.cam
from drawing import *
Pcfg=json.loads((HERE/'layout_portrait.json').read_text(encoding='utf-8'))
H0=int(Pcfg['fps']);K=Pcfg['targets']
NAVY,GLASS,DEEP,TEAL,WHITE,MUTED,RULE,BLUE,AMBER,SHADE,RED=map(rgb,['0c161f','14242e','10202a','80ead1','f6f7f3','9eafb7','30444f','4d626c','ffcf75','0a131b','f46b5a'])
@functools.lru_cache(4)
def board(key):
 h=K[key]['height']
 a=np.empty((h,1080,3),np.uint8)
 for j,p in enumerate(np.linspace(0,1,h)):
  tint=np.array(NAVY)*(1-.28*math.sin(math.pi*p))+np.array(GLASS)*(.28*math.sin(math.pi*p))
  a[j,:]=tint.astype(np.uint8)
 return a
def boxed(im,x,y,w,h,c=GLASS,r=16):
 rr(im,x,y,w,h,r,c)
def stature(key):
 c=K[key].copy();c['L']=c['height']/2;c['A']=(c['height']-1440)/720
 return c
def bar(im,c,x,y,w=2):
 line(im,(x,y),(x+23,y),c,w)
def heading(im,l,lab,t,C,accent=TEAL):
 y=C['titleY']
 text(im,l,28,y,28 if C['A']<.5 else 30,WHITE,'l')
 text(im,lab,512,y,13,MUTED,'r',False)
 line(im,(28,y+28),(512,y+28),RULE,1)
 bar(im,accent,28,y+28)
def label(im,s,x,y,col=WHITE,bg=NAVY,sz=15):
 tag(im,s,x,y,col,bg,sz)
def foot(im,C,y,lead,sub='',color=WHITE):
 y=min(y,C['L']-C['footerSafe']-(23 if sub else 0))
 text(im,lead,270,y,25,color)
 if sub:text(im,sub,270,y+27,15,MUTED,bold=False)
def shot(im,src,x,y,w,h,oy=.5,ox=.5,lowlight=0):
 # Cover a region while preserving the physical aspect scale. Crops change by
 # shot's region, never by squeezing or tilting the physical workpiece.
 H,W=src.shape[:2];u=w*F;v=h*F
 factor=max(u/W,v/H)
 sw,sheight=W*factor,H*factor
 a=(u-sw)*ox;b=(v-sheight)*oy
 f=cv.warpAffine(src,np.float32([[factor,0,a],[0,factor,b]]),(Q(w),Q(h)),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 if lowlight:f=cv.convertScaleAbs(f, alpha=1-lowlight, beta=2)
 im[Q(y):Q(y)+Q(h),Q(x):Q(x)+Q(w)]=f
 def project(p):
  return np.array([x+(p[0]*F*factor+a)/F,y+(p[1]*F*factor+b)/F])
 return project
def round_cover(im,src,x,y,w,h,r=8):
 H,W=src.shape[:2]; k=max(w/W,h/H)
 px=max(1,min(W,round(w/k)));py=max(1,min(H,round(h/k)))
 a=(W-px)//2;b=(H-py)//2
 d.roundpaste(im,src[b:b+py,a:a+px],x,y,w,h,r)
def rect_hint(im,p,size=20,fg=TEAL,amt=1):
 r=lerp(size+6,size,out(amt));x,y=p
 if 0<x<540 and 0<y<im.shape[0]/F:
  box4(im,x-r,y-r,2*r,2*r,fg,2.05,10)
def split_rule(im,C,u,kind):
 # Native per-view plates. Changing the old/fixed state cannot change the
 # camera pixels, sample times, crop, scale or action phase.
 n=min(95,max(0,round(60*(u if kind!='rewind' else (1-sat(u/.8))*95/60))))
 old=kind=='old'
 neutral=kind=='rewind'
 src,dt=v.fresh('replayTop',n,1.0)
 ss,ds=v.fresh('replaySide',n,1.025,294,260,287,260)
 title='回到同一段' if neutral else ('旧版：过早收尾' if old else '修后：等侧拍收完')
 heading(im,title,'同一动作 · 三维演示',u,C,AMBER if old else TEAL)
 yt=C['stageY'];ht=C['pairTopH']; gap=C['pairGap'];ys=yt+ht+gap;hs=C['pairSideH']
 pt=shot(im,src,0,yt,540,ht,oy=.62)
 ps=shot(im,ss,0,ys,540,hs,oy=.575)
 # Labels sit at the edge, not over the tool, board, hands or LED.
 st='俯拍 · 找到 03'
 ss='侧拍 · 看指示灯'
 if n>=60:
  st='俯拍 · 提早收掉' if old else '俯拍 · 保留点位'
  if ds['led']:ss='侧拍 · 红灯仍亮'
  elif n>=81:ss='侧拍 · 本次灯已结束'
 label(im,'俯拍' if neutral else st,20,yt+23)
 label(im,'侧拍' if neutral else ss,20,ys+24)
 if not neutral:
  p=pt(dt['pin'][2]);rect_hint(im,p,19,WHITE if old else TEAL,u/.18)
  low=ps(ds['lower']);up=ps(ds['upper'])
  x0=max(8,min(low[0],up[0])-24); x1=min(526,max(low[0],up[0])+26)
  y0=max(ys+6,up[1]-23);y1=min(ys+hs-4,low[1]+14)
  if y1-y0>25:box4(im,x0,y0,x1-x0,y1-y0,TEAL,2.2,12)
  if ds['led']:rect_hint(im,ps(ds['lamp']),16,RED,(u-.2)/.25)
 y=ys+hs
 if neutral:
  foot(im,C,y+72,'倒回同一段，不换镜头')
  return
 ready=not old and u>=1.87
 cc=TEAL if ready else AMBER
 if n<60:lead='正在看这次亮灯'
 elif n<81:lead='后半段红帧被截掉' if old else '保留后半段红帧'
 else:lead='侧拍亮过，但没记全' if old else '同一次亮灯已收齐'
 bar(im,cc,28,y+24)
 text(im,lead,58,y+24,17,WHITE,'l')
 # Move the sampled light sequence out of the product's photo.
 tt=[0,18,29,37,46,56,64,74,83,88]
 for j,k in enumerate(tt):
  x=311+j*19
  hit=k<=n and v.led()[k]
  kept=hit and (not old or k<60)
  rr(im,x,y+17,15,14,3,RED if kept else BLUE if hit else RULE)
  if old and hit and k>=60:line(im,(x+3,y+20),(x+11,y+28),RED,1.5)
 if old and n>=60:line(im,(311+6*19-2,y+14),(311+6*19-2,y+32),AMBER,1.65)
 y2=y+47
 for j in range(11):
  x=23+j*45.35
  col=cc if j==2 else GLASS
  rr(im,x,y2,39,38,6,col)
  text(im,str(j+1).zfill(2),x+19.5,y2+19,20 if j==2 else 15,NAVY if j==2 else MUTED)
 headline='工具认到了，为什么这一格还黄？' if old else '先收完侧拍亮灯，再对俯拍'
 if u>=1.88:headline='这一颗没记上' if old else '这一颗才记上'
 foot(im,C,y+111+18*C['A'],headline,color=cc if u>=1.88 else WHITE)
def cutscene(im,C,key,n,l,cap='',detail=None,source='original',oy=.52,zoom=1.,tagtext='三维模拟',annotation=True):
 """Main production views, authored card/foot outside the original image."""
 heading(im,l,tagtext,0,C)
 if source=='v3':src,dp=v.fresh(key,n)
 elif source=='d':src,dp=d.match_cam(key,n,zoom)
 elif source=='array':src,dp=key,None
 else:src,dp=cam(key,n,zoom)
 sh=C['mainH']; y=C['stageY']
 p=shot(im,src,0,y,540,sh,oy=oy)
 if detail:
  detail(p,dp,y+sh)
 if cap and annotation:foot(im,C,y+sh+62+20*C['A'],cap)
 return src,dp,p,y+sh
def put_message(im,x,y,w,lines,user=True,delay=0,l=18):
 h=28 if len(lines)==1 else 26
 top=y+10*(1-out(delay/.30))
 boxed(im,x,top,w,22+h*len(lines),rgb('e9efeb') if user else rgb('f9fcfa'),12)
 if not user:line(im,(x+11,top+12),(x+11,top+10+h*len(lines)),TEAL,2.3)
 for i,s in enumerate(lines):
  text(im,s,x+(24 if not user else 17),top+23+i*h,l,NAVY,'l',False)
def proof_chat(im,C,t,kind):
 heading(im,'我发给 Codex','对话重构',t,C)
 n=67 if kind==1 else 40
 src,_=v.fresh('replaySide',n,1.15,294,260,289,260)
 y=C['stageY'];mh=184+111*C['A']
 shot(im,src,0,y,540,mh,oy=.62,lowlight=.05)
 label(im,'03 · 刚才那次动作' if kind==1 else '异常测试 · 同一段录像',19,y+22)
 y+=mh+13
 high=42 + 73 + 92 + (65 if kind==1 else 0)
 # Surround the message content with the platform's dark field; no blurred crop.
 boxed(im,20,y,500,high+22,rgb('f2f6f3'),17)
 text(im,'聊天重构',40,y+25,14,rgb('53676e'),'l',False)
 text(im,'原片重跑' if kind==1 else '三类例外',492,y+25,14,rgb('53676e'),'r',False)
 line(im,(37,y+45),(502,y+45),rgb('cfdad5'),.75)
 if t>.43:
  put_message(im,89,y+54,409,(['侧拍还亮着，俯拍就把它收掉了。','别拿俯拍抬手当侧拍的结束。'] if kind==1 else ['用同一段录像验，别只挑成功片段。','看不清、重复查、查错颗，各跑一次。']),True,t-.43,18)
 if t>1.97 if kind==1 else t>1.45:
  q=1.97 if kind==1 else 1.45
  text(im,'Codex',47,y+146,13,rgb('147e69'),'l')
  put_message(im,38,y+157,418,(['先让侧拍收完亮灯，再去对俯拍。'] if kind==1 else ['三种情况分开给结果，保留原录像。']),False,t-q,17.6)
 if kind==1 and t>3.48:put_message(im,229,y+222,269,['就拿原来那一段再跑。'],True,t-3.48,18)
def cells(im,y,green=(),yellow=(2,),idxFocus=-1,novalid=False):
 for j in range(11):
  col=TEAL if j in green else AMBER if j in yellow else GLASS
  rr(im,23+45.35*j,y,39,38,6,col)
  text(im,str(j+1).zfill(2),42.5+45.35*j,y+19,20 if j==idxFocus else 16,NAVY if j in green or j in yellow else MUTED)
def lock_portrait(im,C,t):
 def detail(p,dp,y):
  y+=41
  for j,x in enumerate([155,385]):
   color=TEAL if j else AMBER
   text(im,'修后' if j else '旧版',x,y-1,17,color)
   rr(im,x-41,y+20,82,52,8,color);text(im,'03',x,y+47,27,NAVY)
   text(im,'记上了' if j else '漏记',x,y+97,16,color)
 cutscene(im,C,'replaySide',70,'同一动作，只换收灯规则',detail=detail,source='v3')
def start_portrait(im,C,t):
 z=0 if t<2.75 else 1
 def detail(p,dp,y):
  if t<2.75:
   cc=TEAL if t>=.93 else WHITE
   rr(im,155,y+30,230,54,26,cc)
   text(im,'运行中' if t>=.93 else '开始',270,y+56,24,NAVY)
   q=ease(t,.18,.95);pointer(im,402-49*q,y+91-20*q,t-.93)
  else:
   label(im,'第 1 轮',25,y+29,NAVY,TEAL)
   cells(im,y+52,(),tuple(range(11)))
  foot(im,C,y+121+14*C['A'],'工件放稳，才开始新一轮')
 cutscene(im,C,'wide-reference' if not z else 'lift',0,'只按一次开始',detail=detail,oy=.58 if not z else .52)

def lamp_portrait(im,C,t):
 i=round(t*60) if t<1.1 else 38+round(ease(t,1.1,2.1)*20)
 i=min(i,58)
 def details(p,dp,y):
  lo,up=p(dp['lower']),p(dp['upper'])
  x0=min(lo[0],up[0])-28;y0=max(C['stageY']+11,up[1]-24)
  x1=max(lo[0],up[0])+32;y1=min(y-5,lo[1]+18)
  if t<4.28 and y1-y0>17:
   box4(im,x0,y0,x1-x0,y1-y0,TEAL,2.2,16)
  ll=p(dp['lamp'])
  if t>=2.65:rect_hint(im,ll,20,RED if dp['led'] else WHITE,(t-2.65)/.32)
  if t>4.07:
   src,dd=d.match_cam('side',i,3.63)
   x,yy=dd['lamp']
   import numpy as np
   f=src[max(0,Q(yy-36)):min(S,Q(yy+36)),max(0,Q(x-49)):min(S,Q(x+49))]
   hold=90+21*C['A']
   if f.size:
    round_cover(im,f,29,y+23,hold,hold*.72,8)
    rect_hint(im,(29+hold*.50,y+23+hold*.36),16,RED if dp['led'] else WHITE,t-4.07)
   text(im,'只看工具上的指示灯',51+hold,y+51+5*C['A'],22,WHITE,'l')
   if C['L']>=720:text(im,'画面别处的红色不算',51+hold,y+80+6*C['A'],16,MUTED,'l')
  else:foot(im,C,y+60,'模型先找工具，再找灯区')
 cutscene(im,C,'side',i,'识别工具和灯',source='d',detail=details,zoom=1.09+.71*ease(t,.51,2.6),oy=.61)
def episode_portrait(im,C,t):
 src,dp=d.match_cam('side',max(0,min(77,round(6+t*10))),1.34)
 heading(im,'侧拍把一次亮灯看完','时序示意',t,C)
 y=C['stageY'];h=min(C['mainH']-22,536)
 shot(im,src,0,y,540,h,oy=.61)
 y+=h
 old=t<3.8; q=0 if old else 3.8
 foot(im,C,y+31,'俯拍抬手，不该提前掐断' if old else '短缺一帧，不拆成两次')
 states=[0,1,1,0,1,1,1,0,1,0,0,0,0,0]
 k0=round(ease(t,q+.22,q+(2.3 if old else 3.5))*(5 if old else 13))
 for j,st in enumerate(states):
  x=51+j*32;y1=y+55
  c=RED if st and j<=k0 else BLUE if j<=k0 else RULE
  rr(im,x,y1,23,25,5,c)
  if st and j<=k0:circle(im,(x+11,y1+12),2.3,WHITE)
 if old and t>1.55:
  line(im,(207,y+51),(207,y+84),AMBER,2)
  text(im,'亮灯证据还没收完',52,y+105,17,AMBER,'l')
 elif not old:
  lead=d.D['evidence']['min'] if t<7.18 else '短间断能容忍；无灯约 0.28 秒后收尾'
  if t>=8.33:lead=d.D['evidence']['fallback']
  text(im,lead,52,y+104,17,MUTED,'l')
def ribbon_portrait(im,C,t):
 # The entire matched evidence rail is rearranged vertically with no squeezed plates.
 heading(im,'两路找同一时刻','匹配证据 · 示意',t,C)
 y=C['stageY'];mh=133+110*C['A']
 src,dd=d.match_cam('side',36,1.26)
 p=shot(im,src,0,y,540,mh,oy=.61)
 rect_hint(im,p(dd['lamp']),20,RED,t/.25)
 text(im,'侧拍亮灯的中间一刻',270,y+mh+34,21,WHITE)
 y0=y+mh+67;h=83+56*C['A'];g=40+17*C['A'];y1=y0+h+g
 shift=71*(1-ease(t,.18,2.66));scan=67+428*ease(t,1.42,5.10)
 tilew=45;rail=im.copy()
 for j in range(9):
  x=270+(j-4)*50-tilew/2+shift
  for n,view in enumerate(['top','side']):
   yy=y0 if n==0 else y1
   if math.floor(x)<43 or math.ceil(x+tilew)>512:continue
   tile=d.tiles(view,j)
   rr(rail,x-1,yy-1,tilew+2,h+2,6,BLUE)
   round_cover(rail,tile,x,yy,tilew,h,5)
   if scan<x+tilew:
    a,b=Q(max(scan,x)),Q(x+tilew)
    m=rail[Q(yy):Q(yy+h),a:b]
    if m.size:m[:]=cv.convertScaleAbs(m,alpha=lerp(.31,.82,ease(t,4.3,5.3)))
   if t>2.65 and j==4:box4(rail,x-2,yy-3,tilew+4,h+6,TEAL,2.0,9)
  if t>5.18:
   text(rail,('+' if j>4 else '')+str(j-4),x+tilew*.5,y0+h+g/2,15 if j!=4 else 17,TEAL if j==4 else MUTED)
 im[Q(y0-11):Q(y1+h+10),Q(46):Q(510)]=rail[Q(y0-11):Q(y1+h+10),Q(46):Q(510)]
 for s,yy in [('俯拍',y0),('侧拍',y1)]:
  text(im,s,32,yy+h/2,13,WHITE)
 for yy in (y0,y1):
  if t<5.05:
   line(im,(scan,yy-8),(scan,yy+h+8),WHITE,1.45);circle(im,(scan,yy-8),2.5,TEAL)
 if t>2.36:line(im,(270,y0+h+3),(270,y1-3),TEAL,1.75)
 tech=d.D['evidence']['window'] if t<7.87 else d.D['evidence']['queue']
 foot(im,C,y1+h+48+5*C['A'],'两路前后都看几帧',tech,TEAL if t>=7.87 else WHITE)
def outcome_portrait(im,C,t,j=2):
 swap=t>=1.05;track='side' if swap else 'top';ok=t>=1.65
 def details(p,dp,y):
  if swap and dp['led']:rect_hint(im,p(dp['lamp']),18,RED,t-1.05)
  rect_hint(im,p(dp['pin'][j]),26,TEAL if ok else WHITE,t-1.05 if swap else t)
  cells(im,y+30,((j,) if ok else ()),(() if ok else (j,)),j)
  foot(im,C,y+98+13*C['A'],'待检点和这次亮灯对上' if ok else '看到了，不等于能判对',color=TEAL if ok else WHITE)
 c=C.copy()
 if not swap:c['mainH']=min(C['mainH'],540)
 cutscene(im,c,track,int(25+t*14),'同一颗 03 · 对上这次证据',source='d',detail=details,zoom=1.64 if swap else 1.5,oy=.55)
def cases_portrait(im,C,t):
 if t<3.82:return proof_chat(im,C,t,2)
 y=C['stageY'];h=min(C['mainH'],540)
 if t<5.15:
  j=min(30,12+round((t-3.82)*14))
  src,dp=cam('zero-top',j)
  heading(im,'用同一段录像验：看不清','重演',t,C)
  p=shot(im,src,0,y,540,h,oy=.58)
  rect_hint(im,p(dp['pin'][0]),22,WHITE,(t-3.82)/.22)
  cells(im,y+h+32,(),(0,),0)
  foot(im,C,y+h+102,'证据不够，先留黄',color=AMBER)
 elif t<6.88:
  src,dp=d.match_cam('side',36+round((t-5.15)*17),1.58,246,307)
  heading(im,'用同一段录像验：重复查','重演',t,C)
  p=shot(im,src,0,y,540,h,oy=.62)
  rect_hint(im,p(dp['pin'][2]),22,TEAL,(t-5.15)/.20)
  cells(im,y+h+32,(2,),(),2)
  foot(im,C,y+h+102,'同一件、同一颗仍只算一次',color=TEAL)
 else:
  src=d.distract_source()
  heading(im,'用同一段录像验：查错颗','重演',t,C)
  shot(im,src,0,y,540,h,oy=.59)
  cells(im,y+h+32,(2,),(),2)
  foot(im,C,y+h+102,'不在待检清单，亮灯也不算')
def change_portrait(im,C,t):
 cut0=49/60
 if t<cut0: key='unclampV3';n=min(48,round(t*60));l='先松夹具'
 elif t<2: key='carryV3';n=min(70,round((t-cut0)*60));l='再抬走工件'
 elif t<7.65: key='carryV3';n=70;l='旧一轮，照实归档'
 elif t<8.84:key='carryV3';n=max(0,min(70,70-round((t-7.65)*60)));l='确认新件到位'
 else:key='carryV3';n=0;l='放稳后，重新记一轮'
 a=C.copy()
 # The top view keeps both clamp ends and the two hands in the true plate area.
 if key=='carryV3':a['mainH']=min(a['mainH'],520)
 def detail(p,dp,y):
  if t<2:
   foot(im,C,y+54+10*C['A'],'夹具松开，再把工件抬离')
  elif t<7.65:
   text(im,'第 1 轮 · 没查完',25,y+28,22,WHITE,'l')
   text(im,'照实归档',508,y+28,17,AMBER,'r')
   cells(im,y+53,(0,1,2),tuple(range(3,11)))
   if t>4.15:foot(im,C,y+124,'可以另调原录像复核')
  elif t<8.84:
   foot(im,C,y+64,'等新件放稳，不沿用旧绿格')
  else:
   cells(im,y+25,(),tuple(range(11)))
   if t<10.6:foot(im,C,y+97,'第 2 轮 · 全部待检')
   else:
    # Portrait archive peek, smaller than the main scene, aligned with the playback time.
    w=176+101*C['A'];h=70+43*C['A'];sy=y+78
    if sy+h > C['L']-C['footerSafe']+30:h=max(56,C['L']-C['footerSafe']+30-sy)
    frame,_=v.fresh('replaySide',int(14+min(2,t-10.6)*34),1.36)
    round_cover(im,crop(frame,120,255),25,sy,w,h,8)
    text(im,'原录像可复核',42+w,sy+17,17,WHITE,'l')
    text(im,'俯拍主判是目标',42+w,sy+43,15,AMBER,'l',False)
    if C['A']>.45:text(im,'当前仍参考两路',42+w,sy+67,13,MUTED,'l',False)
 cutscene(im,a,key,n,l,source='v3',detail=detail,oy=.61 if key=='unclampV3' else .58)
def end_portrait(im,C,t,field=True):
 def detail(p,dp,y):
  if field:
   text(im,'实测两轮，并不是全过',270,y+28,23,WHITE)
   for m,x in enumerate([156,385]):
    o=out((t-.15-.25*m)/.34)
    text(im,'第 1 轮' if m==0 else '第 2 轮',x,y+62,16,MUTED,alpha=o)
    text(im,'10 / 11' if m==0 else '11 / 11',x,y+104,31,WHITE,alpha=o)
   foot(im,C,y+152,'P01 有一次待确认',color=AMBER)
  else:
   text(im,'模型找工具',270,y+39,26,WHITE)
   text(im,'我把判断规则写清楚，再拿录像验',270,y+83,21,TEAL)
   if t>1.82:text(im,'用 AI，不是每段时序都要训练 LSTM',270,y+117,16,MUTED)
 a=C.copy();a['mainH']-=35
 cutscene(im,a,'wide-reference',0,'现场记录' if field else '用同一段录像验',detail=detail,zoom=(1.08+.08*ease(t,0,6)) if field else (1.18-.12*ease(t,0,4.5)),oy=.60,tagtext='画面为三维模拟')
def render(i,key):
 C=stature(key);im=board(key).copy();t=i/60
 if t<4.8:split_rule(im,C,t,'old')
 elif t<11.2:proof_chat(im,C,t-4.8,1)
 elif t<12:split_rule(im,C,t-11.2,'rewind')
 elif t<16.8:split_rule(im,C,t-12,'fixed')
 elif t<17.7:lock_portrait(im,C,t-16.8)
 elif t<22.9:start_portrait(im,C,t-17.7)
 elif t<30.7:lamp_portrait(im,C,t-22.9)
 elif t<39.7:episode_portrait(im,C,t-30.7)
 elif t<50.7:ribbon_portrait(im,C,t-39.7)
 elif t<56:outcome_portrait(im,C,t-50.7)
 elif t<64.7:cases_portrait(im,C,t-56)
 elif t<77.5:change_portrait(im,C,t-64.7)
 elif t<84.5:end_portrait(im,C,t-77.5,True)
 else:end_portrait(im,C,t-84.5,False)
 return im
def tailcode():
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--start',type=float,default=0);p.add_argument('--end',type=float,default=89.1);p.add_argument('--label',default='all');p.add_argument('--ratio',default='all');p.add_argument('--sheet',action='store_true')
 a=p.parse_args();keys=list(K) if a.ratio=='all' else [a.ratio]
 if a.sheet:
  times=Pcfg['verifyCues']
  W=210;H=440;cols=3
  canvas=np.full((len(times)*H,cols*W,3),21,np.uint8)
  for j,t in enumerate(times):
   for z,key in enumerate(keys):
    f=render(round(t*60),key)
    hh=round(f.shape[0]*W/f.shape[1])
    canvas[j*H:j*H+hh,z*W:z*W+W]=cv.resize(f,(W,hh),interpolation=cv.INTER_AREA)
    cv.putText(canvas,f'{t:05.2f}',(W*z+6,j*H+H-5),cv.FONT_HERSHEY_SIMPLEX,.39,(255,255,255),1,cv.LINE_AA)
  for j in range(0,len(times),7):
   cv.imwrite(str(HERE/f'portrait-qc-{j//7+1}.jpg'),canvas[j*H:min(j+7,len(times))*H],[cv.IMWRITE_JPEG_QUALITY,92])
  return
 processes=[];freq=60
 # Keep one decode/compose driver with at most three two-thread encoders.
 for key in keys:
  h=K[key]['height']
  kf=','.join(str(round(s-a.start,5)) for s,_ in Pcfg['chapters'] if a.start<=s<a.end)
  filename=HERE/f'{key}_{a.label}.mp4'
  args=['ffmpeg','-loglevel','error','-nostdin','-y','-f','rawvideo','-framerate','60','-video_size',f'1080x{h}','-pixel_format','bgr24','-i','pipe:0','-map','0:v:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-maxrate','1520k','-bufsize','1600k','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']+(['-force_key_frames',kf] if kf else [])+['-movflags','+faststart',str(filename)]
  processes.append((key,sp.Popen(args,stdin=sp.PIPE)))
 for i in range(round(a.start*60),round(a.end*60)):
  for key,q in processes:q.stdin.write(render(i,key).tobytes())
  if not i%240:print(f'{i/60:.2f} / {a.end} seconds',flush=True)
 for k,q in processes:q.stdin.close()
 for k,q in processes:assert q.wait()==0,k
if __name__=='__main__':tailcode()

