"""EP07 actual-voice edit. Reuse existing cloud renders; no new or real plant geometry."""
from __future__ import annotations
from bisect import bisect_right
from pathlib import Path
import argparse, json, re, sys, subprocess as sp, functools
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'ep07_weak_34_hook'))
import portrait34 as e
from vo_lcd import install
p,f,v,d=e.p,e.f,e.v,e.d
install(p,e.dev)
W,H,FPS=1080,1440,60
DUR=107.65
CUTS=[0,19.45,36.40,52.05,68.9,84.30,97.00,DUR]
BEATS=[0,2.43,3.83,5.25,6.92,8.72,11.2,13.44,16.1,18.05,19.45,21.0,22.70,25.30,27.65,30.65,33.60,36.40,42.12,45.18,46.95,49.42,52.05,55.48,58.0,60.32,62.66,65.55,68.9,70.9,73.56,75.55,77.38,81.72,84.30,87,89.5,91.08,93.40,97,99.35,101.30,104.30,107.65]
SILENT_TEXT=[(5.25,6.92),(18.05,19.45),(22.7,27.65),(36.4,42.12),(45.18,46.95),(46.95,49.42),(60.32,62.66),(66.84,68.9),(68.9,70.90),(72.1,73.56),(75.55,77.38),(89.5,91.08),(93.4,95.85)]
CUES=json.loads((HERE/'voice-timing.json').read_text())['clips']
DARK=e.DARK;WHITE=e.WHITE;TEAL=e.TEAL;AMBER=e.AMBER;RED=e.RED;MUTED=e.MUTED
PANE=(12,63,516,511)
SHOW=(12,58,516,522)
CUT_ALT=(12,69,516,498)
COVER=(10,60,520,520)

def subtitle_positions():
    blocks=[]
    for o in CUES:
        if o['id']=='sum3':continue
        q=o['text'].rstrip('，。！？')
        a,b=o['timeline']
        if o['id']=='sum2':q+='结果';b=90.84
        arr=[i for i in re.split('[。！？；，]',q) if i]
        if len(q)<=18 or len(arr)<=1:
            common={ 'old_a':['旧规则要求每帧都有','足够多的红色像素'], 'start':['这套程序不用每换一件产品','就点一次开始'],
            'files':['最后我让 Codex 直接把新版文件','推到了推理机上'],
            'ask':['让 Codex 去复核那几轮录像','查查为什么'],
            'reflect':['别把旁边的反光','也算进去']}
            arr=common.get(o['id'],[q])
        weights=[max(1,len(re.sub(r'[A-Za-z]{2,}', '口形', x))) for x in arr]
        length=b-a
        k=a
        for j,part in enumerate(arr):
            size=weights[j]/sum(weights)*length
            blocks.append((k,k+size+.055,part));k+=size
    return blocks
SUBS=subtitle_positions()
SUB_START=[a for a,b,c in SUBS]
def subs(im,t):
    if any(a<=t<b for a,b in SILENT_TEXT):return
    i=bisect_right(SUB_START,t)-1
    if i<0:return
    a,b,s=SUBS[i]
    if not a<=t<=b:return
    # One sentence. Never rendered over hands, UI, lights or data panels.
    p.text(im,s,270,645,min(24,max(21,500/(max(1,len(s))))),WHITE,edge=.0)
def note(im,text,c=MUTED):
    p.text(im,text,270,29,14,c,bold=False)
def say(im,text,c=WHITE,y=644,size=24):
    e.write(im,text,270,y,size,c)
def state(im,yes=False,text='',k='P01'):
    e.safe(im,238,565,64,44,8,TEAL if yes else AMBER)
    e.write(im,k,270,587,24,DARK)
    if text:say(im,text,TEAL if yes else AMBER,y=646,size=23)
def laptop(im,mode,t,inset=False):
    note(im,'对话演绎')
    inc=round(p.ease(t,0,.13)*8)
    source=e.dev.device_frame('deskSend' if mode in ('dispatch','r3a') else 'deskLaptop',mode,'idle',1 if mode=='dispatch' else inc,'l')
    # Fill the same perspective from the close angle; slight width increase,
    # independently tested not to obscure text behind the shoulder.
    f.img(im,source,(6,77,528,528),oy=.5)
def top(im,n=51,pin=False):
    a,m=e.weak('Top',n);pos=f.img(im,a,PANE,oy=.54)
    if pin:p.rect_hint(im,pos(m['pin'][0]),17,TEAL,1)
def side(im,n=49,scale=1.6,rect=PANE,anchor=(.49,.51),pin=False):
    a,m=e.weak('Side',n)
    rx,ry=e.source_rect(im,a,m['lamp'],scale,region=rect,anchor=anchor)
    if pin:p.rect_hint(im,(rx,ry),13,RED,1)
def native_pair(im,t,which):
    n=e.actframe(max(0,t))
    e.views(im,n,t<.37)
    if which=='peek':
        if t>=1.02:state(im,True)
        note(im,'修后回放一瞥 · 演绎')
    elif which=='old':
        if t>=1.23:state(im,False)
    elif t>=1.18:state(im,True)
def optical_strip(im,t):
    # Actual P01 light samples, not a fabricated cutoff or per-frame number.
    side(im,49,2.20,(12,61,516,380),(.51,.52),False)
    ims=[('亮前',15),('亮起',49),('熄灭',78)]
    for i,(tag,n) in enumerate(ims):
        x=14+174*i;a,b=e.weak('Side',n)
        e.source_rect(im,a,b['lamp'],4.9,(x,457,164,91),(.50,.49))
        p.text(im,tag,x+82,570,16,MUTED,bold=False)
    if t>1.75:say(im,'旧规则：小红点没过门槛',AMBER)
    else:say(im,'同一次动作的三帧')
def bench(im,t,stateOn):
    e.paint(im,'workWide','draft','idle',0,0,'none')
    e.safe(im,201,592,138,40,20,TEAL if stateOn else WHITE)
    e.write(im,'运行中' if stateOn else '开始',270,612,21,DARK)
def exchange(im,t):
    if t<.817:key,n='unclampV3',min(48,max(0,round(t*60)))
    elif t<2.05:key,n='carryV3',min(70,max(0,round((t-.817)*57)))
    elif t<4.34:key,n='carryV3',70
    elif t<5.72:key,n='carryV3',max(0,70-round((t-4.34)*51))
    else:key,n='carryV3',0
    a,_=v.fresh(key,n);f.img(im,a,PANE,oy=.61 if key=='unclampV3' else .58)
def render(i):
    t=i/FPS
    im=p.board('3比4').copy()
    if t<2.43:
        side(im,e.actframe(.17+t*.65),1.51,SHOW,pin=.60<t<.95)
        note(im,'车间三维演绎')
    elif t<3.83:
        top(im,51)
    elif t<5.25:
        e.paint(im,'deskWide','draft','idle',0,0,'none')
    elif t<6.92:
        laptop(im,'dispatch',t-5.25)
    elif t<8.72:
        e.paint(im,'deskMonitor','dispatch','ssh',0,1,'r')
        note(im,'端侧状态演绎')
    elif t<11.20:
        native_pair(im,t-8.72,'peek')
    elif t<13.44:
        e.paint(im,'workWide','draft','idle',0,0,'all')
        note(im,'模拟作业留档')
    elif t<16.1:
        top(im,e.actframe((t-13.44)*.89),.5<t-13.44<1.15)
    elif t<18.05:
        side(im,e.actframe(.05+(t-16.1)*.69),2.2,PANE)
    elif t<19.45:
        side(im,77,1.66,(12,62,516,480))
        state(im,False,'亮过，但没记上')
    elif t<21.0:
        e.paint(im,'deskWire','dispatch','wire',0,1,'none')
    elif t<22.70:
        e.paint(im,'deskMonitor','dispatch','ssh',0,1,'r')
        note(im,'笔记本与推理机远程连通 · 演绎')
    elif t<25.30:
        laptop(im,'r1a',t-22.7)
    elif t<27.65:
        laptop(im,'r1b',t-25.30)
    elif t<30.65:
        top(im,49,t<29.25)
    elif t<33.60:
        side(im,e.actframe((t-30.65)*.78),1.89,PANE,pin=31.65<t<32.45)
    elif t<36.40:
        side(im,49,4.0,(12,84,516,499),(.50,.48),pin=33.78<t<34.55)
    elif t<42.12:
        optical_strip(im,t-36.40)
    elif t<45.18:
        side(im,e.actframe((t-42.12)*.7),2.08,PANE)
    elif t<46.95:
        side(im,77,1.66,(12,62,516,480))
        state(im,False,'信号被挡在旧规则外')
    elif t<49.42:
        mode='r2a' if t<47.95 else 'r2b'
        laptop(im,mode,t-(46.95 if mode=='r2a' else 47.95))
    elif t<52.05:
        side(im,49,3.08,PANE,anchor=(.5,.52))
    elif t<55.48:
        side(im,49,1.1 if t<53.55 else 2.13,PANE,anchor=(.49,.41),pin=True)
    elif t<58.0:
        k=0 if t<56.32 else 1 if t<57.15 else 2
        side(im,[18,49,76][k],5.0,PANE)
        # Lighting is the focus; no second line of motion graphics.
        p.circle(im,(263,36),4,RED if k<2 else MUTED)
    elif t<60.32:
        aa,bb=e.weak('Side',78);f.img(im,aa,PANE,oy=.57)
        note(im,'背景反光只作对照')
    elif t<61.58:
        e.paint(im,'deskMonitor','monitor','replay',0,8,'r')
        note(im,'同一批录像，新旧各跑 · 演绎')
    elif t<62.66:
        laptop(im,'r2c',t-61.58)
    elif t<65.55:
        note(im,'同一段回放 · 修前规则演绎')
        native_pair(im,t-62.66,'old')
    elif t<68.9:
        note(im,'同一段回放 · 修后规则演绎')
        native_pair(im,t-65.55,'new')
        if t>=66.84:say(im,'原来没记上的，这次记上了',TEAL)
    elif t<70.90:
        laptop(im,'r3a',t-68.90)
    elif t<73.56:
        e.paint(im,'deskMonitor','sync','synced' if t<72.1 else 'hold',0,0,'r')
        note(im,'远程文件同步 · 演绎')
        if t>=72.1:say(im,'文件已更新，原服务没切换',AMBER)
    elif t<75.55:
        bench(im,t-73.56,t>=74.47)
    elif t<77.38:
        a,_=p.cam('lift',0);f.img(im,a,PANE,oy=.52)
        say(im,'点一次开始，后面不用再点',TEAL)
    elif t<84.30:
        exchange(im,t-77.38)
    elif t<87.0:
        e.paint(im,'deskWide','draft','idle',0,0,'none')
    elif t<89.50:
        e.paint(im,'deskMonitor','monitor','replay',0,8,'r')
        note(im,'同一批录像复核 · 演绎')
    elif t<91.08:
        e.views(im,51,False);state(im,True,'同一批录像，补记了几颗')
    elif t<93.40:
        top(im,51,True)
        note(im,'现场仍要复测 · 示意')
    elif t<97:
        # Avoid claiming this sim port is the real intermittently missed stud.
        side(im,e.actframe((t-93.4)*.8),1.73,(12,58,516,515))
        note(im,'下一次现场复核 · 示意')
        if t<95.85:say(im,'同一颗，有时还是没记上',AMBER)
    elif t<99.35:
        side(im,49,2.05,PANE)
    elif t<101.30:
        side(im,49,3.6,PANE,pin=True)
    elif t<104.30:
        e.views(im,53,True)
        note(im,'下一步：复查亮灯与点位是不是同一刻')
    else:
        e.paint(im,'deskWide','next','hold',0,0,'none')
    subs(im,t)
    return im
def section(i):
    a,b=CUTS[i:i+2]
    keys=','.join(f'{q-a:.7f}' for q in BEATS if a<=q<b)
    out=HERE/f'vo17-s{i}.mp4'
    ff=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-framerate','60','-video_size','1080x1440','-pixel_format','bgr24','-i','pipe:0',
        '-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16',
        '-maxrate','1640k','-bufsize','1870k','-color_trc','bt709','-color_primaries','bt709','-colorspace','bt709','-force_key_frames',keys,'-movflags','+faststart',str(out)]
    with sp.Popen(ff,stdin=sp.PIPE) as q:
        for j in range(round(a*FPS),round(b*FPS)):
            q.stdin.write(render(j).tobytes())
            if j%240==0:print(i,'encoded through',j/FPS,flush=True)
        q.stdin.close();assert q.wait()==0
    print(i,'verified section encode end',b,flush=True)
def sheets():
 from PIL import Image,ImageDraw
 times=[.5,2.7,4.24,5.9,7.3,9.9,12.2,14.5,16.8,18.7,20,21.7,23.9,26.65,28.3,32.4,34.55,38.1,41.0,45.66,47.24,48.69,52.55,54.75,55.55,57.8,59.6,61.22,62.1,63.52,65.0,66.4,67.9,69.8,71.3,72.6,74.8,76.5,77.81,78.54,80.0,83.0,84.95,87.7,90.2,94.9,99.75,102.7,106.45]
 for k in range(0,len(times),16):
  use=times[k:k+16]
  im=Image.new('RGB',(960,338*((len(use)+3)//4)),(12,24,30))
  dr=ImageDraw.Draw(im)
  for j,t in enumerate(use):
   a=p.cv.resize(render(round(t*FPS)),(240,320),interpolation=p.cv.INTER_AREA)
   x,y=(j%4)*240,(j//4)*338
   im.paste(Image.fromarray(p.cv.cvtColor(a,p.cv.COLOR_BGR2RGB)),(x,y))
   dr.text((x+7,y+322),f'{t:.2f}s',fill='white')
  im.save(HERE/f'vo-sheet-{k//16+1}.jpg',quality=91)
def srt():
 def fmt(t):
  c=round(t*1000);x,r=divmod(c,1000);m,s=divmod(x,60);h,m=divmod(m,60)
  return f'{h:02}:{m:02}:{s:02},{r:03}'
 arr=[]
 for i,(a,b,s) in enumerate(SUBS,1):
  arr.append(f'{i}\n{fmt(a)} --> {fmt(b)}\n{s}\n')
 (HERE/'EP07_原声精剪_完整字幕.srt').write_text('\n'.join(arr))
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--section',type=int)
 ap.add_argument('--sheet',action='store_true')
 ap.add_argument('--subs',action='store_true')
 a=ap.parse_args()
 if a.sheet:sheets()
 if a.subs:srt()
 if a.section is not None:section(a.section)
