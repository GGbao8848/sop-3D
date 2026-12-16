"""EP07 evening, independent native 3:4 layout. Same synthetic plates, cut and mix."""
from __future__ import annotations
import sys,pathlib,json,argparse,subprocess as sp,functools,hashlib,math
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parent/'ep07_portrait_focus'))
sys.path.insert(0,str(HERE.parent/'ep07_weak'))
import focus as f
p=f.p; v=f.v; d=f.d
import device as dev
from lcd34 import install
dev.use(p,f)
install(p,dev)
W,H,FPS=1080,1440,60
RUSH=HERE.parent/'ep07_weak'/'rush'
DUR=97.4
CUTS=[0,16.5,35.15,58,74.2,87,97.4]
HEADING_MARKS=[0,3.5,9.7,16.5,23.8,29.2,35.15,39.5,45.7,50.65,54.25,58,64.4,70,74.2,87,92.2]
WHITE,TEAL,AMBER,RED,MUTED,DARK=f.WHITE,f.TEAL,f.AMBER,f.RED,f.MUTED,f.DARK
GLASS=p.rgb('162831'); STROKE=p.rgb('344851'); GRAY=p.rgb('606a71')
PANEL1,PANEL2=(12,58,516,230),(12,306,516,230)
PORTRAIT=(12,63,516,516)
AUDIO_SOURCE_SHA256='7ee30793aafc58b263b74107fdb4522a32c34ac7e6f146792fb8c7c5ffd09de5'

def paint(im,shot,left,right,t=0,inc=0,focus='l'):
    # Same scene perspective & full spatial geography, with display pixels mapped
    # in their own depth mattes before any reframing. Larger quiet close-ups and
    # separate vertical anchors for device UI, desk geography, and caption shots.
    src=dev.device_frame(shot,left,right,inc,focus)
    if shot in ('deskLaptop','deskSend','deskMonitor'):
        f.img(im,src,(6,92,528,528),oy=.5)
    elif shot=='deskWire':
        f.img(im,src,(10,65,520,504),oy=.52)
    else:
        f.img(im,src,(10,60,520,520),oy=.50)

def status(im,num,mode,caption):
    c=TEAL if mode=='yes' else AMBER
    safe(im,237,583,66,42,8,c)
    write(im,num,270,604,24,DARK)
    write(im,caption,270,655,23,c)

def carry(im,t):
    a=49/60
    if t<a:key,n='unclampV3',min(48,round(t*60))
    elif t<2:key,n='carryV3',min(70,round((t-a)*60))
    elif t<7.65:key,n='carryV3',70
    elif t<8.84:key,n='carryV3',max(0,min(70,70-round((t-7.65)*60)))
    else:key,n='carryV3',0
    if t>=10.6:
        src,_=v.fresh('replaySide',int(14+min(2,t-10.6)*34),1.12)
        f.img(im,src,(12,85,516,485),oy=.59)
        write(im,'需要时，调原录像复核',270,631,24)
        return
    src,_=v.fresh(key,n)
    f.img(im,src,PORTRAIT,oy=.61 if key=='unclampV3' else .58)
    if 2.2<=t<4.55:write(im,'旧件拿走，照实归档',270,631,24)
    elif 4.55<=t<7.65:write(im,'没查完，也留在记录里',270,631,24,AMBER)
    elif 9.12<=t<10.6:write(im,'新件放稳，重新计数',270,631,24)

def count(im,t):
    side=t>=1.05
    src,dp=d.match_cam('side' if side else 'top',int(25+t*14),1.64 if side else 1.5)
    xy=f.img(im,src,PORTRAIT,oy=.55)
    if t<1.65:
        if side and dp['led']:f.point(im,xy(dp['lamp']),RED)
        elif not side:f.point(im,xy(dp['pin'][2]),WHITE)
    else:status(im,'03','yes','点位和亮灯对上')

def write(im,s,x=270,y=634,z=25,c=WHITE,bold=True):
    p.text(im,s,x,y,z,c,bold=bold)
def label(im,s,x=270,y=26):
    write(im,s,x,y,14,MUTED,False)
def safe(im,x,y,w,h,r,c):
    p.rr(im,x,y,w,h,r,c)
def panel(im,x,y,w,h):
    safe(im,x,y,w,h,17,GLASS)
def breathe(im,c,x,y,w,h,amt=1):
    l=min(w/4,12.)
    p.box4(im,x,y,w,h,c,1.65,l*amt)
def dot(im,x,y,c=TEAL,sz=4):
    p.circle(im,(x,y),sz,c)
def source_rect(im,im0,xy,scale,region=PORTRAIT,anchor=(.5,.51),dim=0):
    """A proportional crop inside the view: no painted LED or re-distribution."""
    cx,cy=xy
    x,y,w,h=region
    rx,ry=x+w*anchor[0],y+h*anchor[1]
    frame=p.cv.warpAffine(im0,p.np.float32([[scale,0,p.Q(rx-x-cx*scale)],[0,scale,p.Q(ry-y-cy*scale)]]),(p.Q(w),p.Q(h)),flags=p.cv.INTER_LINEAR,borderMode=p.cv.BORDER_REPLICATE)
    if dim:frame=p.cv.convertScaleAbs(frame,alpha=1-dim)
    im[p.Q(y):p.Q(y+h),p.Q(x):p.Q(x+w)]=frame
    return rx,ry
@functools.lru_cache(155)
def weak(kind,n):
    path=RUSH/f'weak{kind}-{n:04}.jpg'
    im=p.cv.imread(str(path))
    assert im is not None,path
    m=json.loads(path.with_suffix('.json').read_text())
    m={k:p.np.array(x)*.5 if k in ('pin','tip','lamp','lower','upper') else x for k,x in m.items()}
    return im,m
def actframe(t):
    # The exact same time map is used old/fixed. Avoid making a darkened
    # or lighter side in one pass: the algorithm result is the only change.
    return max(0,min(79,round(60*t)))
def views(im,n,draw_labels=False):
    a,da=weak('Top',n); s,ds=weak('Side',n)
    pt=f.img(im,a,PANEL1,oy=.57); ps=f.img(im,s,PANEL2,oy=.58)
    if draw_labels:
        p.label(im,'俯拍',25,75,sz=13)
        p.label(im,'侧拍',25,323,sz=13)
    return da,ds,pt,ps
def hook(im,t):
    n=actframe(t)
    if t<.98:
        s,ds=weak('Side',n)
        scale=1.52+.21*p.ease(t,0,.7)
        xy=source_rect(im,s,ds['lamp'],scale,region=(12,50,516,592),anchor=(.48,.50))
        label(im,'同一次操作 · 三维演绎')
        if .40<t<.88 and ds['led']:
            p.rect_hint(im,xy,13,RED,1)
    else:
        views(im,n,t<1.28)
        if 1.46<=t<2.53:status(im,'P01','wait','红灯亮了，这颗没记')
        elif t>=2.53:write(im,'我发了条消息，',270,622,29)
def intake(im,t):
    label(im,'独立电脑桌 · 对话演绎')
    if t<1.22:
        paint(im,'deskWide','draft','idle',0,focus='none')
        write(im,'Codex 就去另一台电脑干活了',270,628,26)
    elif t<2.87:
        paint(im,'deskLaptop','ask','idle',0,focus='l')
    elif t<4.78:
        paint(im,'deskLaptop','diag','idle',0,focus='l')
    else:
        paint(im,'deskSend','dispatch','idle',0,1,'l')
def terminal(im,t,stage):
    label(im,'工位旁 · 远程操作演绎')
    if stage=='connect':
        if t<2.23:
            paint(im,'deskWire','dispatch','wire',0,1,'all')
            write(im,'笔记本、主机和两路相机共接交换机',270,628,21)
        elif t<4.22:
            paint(im,'deskEst','dispatch','idle',0,1,'none')
            write(im,'装上 OpenSSH，把端侧交给智能体',270,628,21)
        else:
            paint(im,'deskMonitor','dispatch','ssh',0,1,'r')
    elif stage=='replay':
        steps=min(8,max(1,1+int(t*2.15)))
        paint(im,'deskMonitor','monitor','replay',0,steps,'r')
        if t>=3.87:write(im,'同一批录像，旧版新版各跑',270,656,24)
    else:
        if t<1.94:
            paint(im,'deskEst','sync','push',0,focus='r')
        elif t<4.02:
            paint(im,'deskMonitor','sync','synced',0,focus='r')
        else:
            paint(im,'deskMonitor','next','hold',0,focus='r')
            write(im,'原服务没重启，下班次再切换',270,656,23,AMBER)
def diagnose(im,t):
    if t<2.5:
        a,ds=weak('Top',53)
        pt=f.img(im,a,PORTRAIT,oy=.54)
        if t<1.17:
            x,y=pt(ds['pin'][0])
            p.rect_hint(im,(x,y),15,TEAL,1)
        else:write(im,'点位没有认错',270,632,25)
    elif t<4.68:
        s,ds=weak('Side',50)
        rx,ry=source_rect(im,s,ds['lamp'],2.71,region=(12,72,516,489),anchor=(.50,.49))
        if t<3.35:p.rect_hint(im,(rx,ry),13,RED,1)
        else:write(im,'小红灯，留下的帧不够',270,621,25)
    else:
        u=t-4.68
        i=0 if u<.78 else 1 if u<1.68 else 2
        n=[18,49,76][i]
        s,ds=weak('Side',n)
        source_rect(im,s,ds['lamp'],5.4,region=(12,139,516,431),anchor=(.5,.5))
        write(im,['亮起','持续','熄灭'][i],270,622,31,RED if i<2 else PALE)
        for j in range(3):dot(im,249+21*j,664,TEAL if i==j else STROKE,3.4)
PALE=p.rgb('dbe6e3')
def adapt(im,t):
    if t<2.39:
        s,ds=weak('Side',49)
        close=t>=1.13
        scale=2.10 if close else 1.09
        cx,cy=source_rect(im,s,ds['lamp'],scale,region=(12,72,516,503),anchor=(.49,.41))
        # Only illustrative crop size scale; no implementation thresholds.
        q=21*scale
        breathe(im,TEAL,cx-q,cy-q,q*2,q*2)
        if t>=.38:write(im,'按画面里的工具大小找灯',270,630,23)
    else:
        views(im,49,False)
        if t>=2.98:
            write(im,'弱光补记：两路要对上同一点',270,581,22)
            if t>=3.95:write(im,'两路 9/9 一致才补记',270,637,17,TEAL,False)
def matched(im,t):
    if t<3.68:
        n=actframe(t)
        da,ds,pm,qs=views(im,n,t<.54)
        if .48<t<.86 and ds['led']:p.rect_hint(im,qs(ds['lamp']),13,RED,1)
        if t>=1.46:status(im,'P01','yes','同一动作，这次记上')
        elif t<.74:label(im,'同一动作 · 三维重演')
    else:
        s,ds=weak('Side',50)
        for i,(x,y,w,h) in enumerate((PANEL1,PANEL2)):
            f.img(im,s,(x,y,w,h),oy=.59)
            p.label(im,'改后' if i else '改前',x+14,y+19)
            c=TEAL if i else AMBER
            safe(im,x+w-94,y+12,77,38,8,c)
            write(im,'P01',x+w-55,y+31,18,DARK)
        label(im,'同一帧 · 漏检重演')
        write(im,'不是换了一段录像',270,625,23)
def echo_case(im,t):
    if t<2.13:
        s,ds=weak('Side',78)
        f.img(im,s,(12,66,516,497),oy=.59,dim=.08)
        label(im,'另一个场景 · P11（文字说明）')
        write(im,'背景是红的，也不能当成灯亮',270,622,24)
        return
    label(im,'独立电脑桌 · 对话演绎')
    paint(im,'deskSend','attach','ssh',0,1,'l')
def result(im,t):
    label(im,'8 段现场录像 · 候选动作回放')
    if t<4.95:
        write(im,'每轮去重后的确认数',270,205,26)
        xv=[145,397]
        for i,x in enumerate(xv):
            write(im,'旧版回放' if not i else '新版回放',x,303,19,MUTED)
            write(im,'63' if not i else '70',x,395,74,WHITE if not i else TEAL)
        p.line(im,(232,393),(308,393),STROKE,2)
        p.line(im,(308,393),(295,381),STROKE,2);p.line(im,(308,393),(295,405),STROKE,2)
    elif t<8.55:
        write(im,'其中最近一轮 · 同一段回放',270,220,23)
        for i,x in enumerate((153,383)):
            write(im,['旧算法','新算法'][i],x,305,19,MUTED)
            write(im,['8','11'][i],x,397,71,WHITE if i==0 else TEAL)
        write(im,'不是现场跑出了 11',270,512,21,MUTED)
    else:
        write(im,'156 个候选窗口',270,299,37)
        if t<10.45:write(im,'不是从头重放一整班',270,386,24,AMBER)
        else:write(im,'还没独立核对，P11 也非轮轮过',270,386,23,AMBER)
def process(im,t):
    if t<2.75:
        paint(im,'workWide','draft','idle',0,0,'all')
        on=t>=.93
        safe(im,197,605,146,48,24,TEAL if on else WHITE)
        write(im,'运行中' if on else '开始',270,629,22,DARK)
    elif t<4.35:
        a,_=p.cam('lift',0)
        f.img(im,a,PORTRAIT)
        if t>=3.72:write(im,'工件放稳，开新一轮',270,631,24)
    elif t<6.85:
        count(im,max(0,t-4.35))
        label(im,'原 SOP 记数 · 三维演绎')
    else:
        a,ds=weak('Side',76)
        f.img(im,a,PORTRAIT,oy=.59)
        write(im,'对上才记，同一颗只计一次',270,632,23)
def finale(im,t):
    if t<5.2:
        paint(im,'workWide','next','hold',0,0,'all')
        if t<2.35:write(im,'我把漏检录像交给 Codex',270,632,25)
        else:write(im,'远程改规则，再跑同一批录像',270,632,23)
    elif t<7.7:
        paint(im,'deskWide','next','hold',0,0,'none')
        write(im,'同批回放：63 → 70',270,632,31,TEAL)
    else:
        # Finish the original gesture then rest on the same shot, so the next-
        # shift accuracy qualification is never competing with motion.
        n=actframe(min(t-7.7,.87));s,ds=weak('Side',n)
        f.img(im,s,(12,77,516,501),oy=.59)
        if t>8.57:write(im,'下一班再开新版，现场验',270,632,24,AMBER)
def render(i):
    im=p.board('3比4').copy(); t=i/FPS
    if t<3.5:hook(im,t)
    elif t<9.7:intake(im,t-3.5)
    elif t<16.5:terminal(im,t-9.7,'connect')
    elif t<23.8:diagnose(im,t-16.5)
    elif t<29.2:adapt(im,t-23.8)
    elif t<35.15:matched(im,t-29.2)
    elif t<39.5:echo_case(im,t-35.15)
    elif t<45.7:terminal(im,t-39.5,'replay')
    elif t<58:result(im,t-45.7)
    elif t<64.4:terminal(im,t-58,'deploy')
    elif t<74.2:process(im,t-64.4)
    elif t<87:carry(im,t-74.2)
    else:finale(im,t-87)
    return im
def section(i):
    s,e=CUTS[i:i+2]
    key=','.join(f'{z-s:.6f}' for z in HEADING_MARKS if s<=z<e)
    args=['ffmpeg','-loglevel','error','-nostdin','-y','-f','rawvideo','-framerate','60','-video_size','1080x1440','-pixel_format','bgr24',
         '-i','pipe:0','-map','0:v:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
         '-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-maxrate','1650k','-bufsize','1800k',
         '-color_trc','bt709','-color_primaries','bt709','-colorspace','bt709','-force_key_frames',key,
         '-movflags','+faststart',str(HERE/f'native34-s{i}.mp4')]
    with sp.Popen(args,stdin=sp.PIPE) as q:
        for j in range(round(s*FPS),round(e*FPS)):
            q.stdin.write(render(j).tobytes())
            if j%240==0:print(i,'encoded through',round(j/FPS,2),flush=True)
        q.stdin.close()
        assert q.wait()==0,i
    print(f'S{i} ready: {s}–{e}',flush=True)
QC=[.58,1.11,2.16,4.38,6.65,8.34,10.21,12.48,14.7,17.55,19.7,21.5,22.57,23.30,24.54,25.24,27.4,28.51,29.98,31.14,34.11,36.28,38.46,40.42,43.87,46.8,51.71,54.8,56.67,59.22,61.3,63.7,65.58,68.7,72.5,74.6,75.58,77.6,81.15,85.83,88.83,91.1,93.6,96.53]
def sheet():
    from PIL import Image,ImageDraw
    width,height=240,320
    for block,start in enumerate(range(0,len(QC),15)):
        use=QC[start:start+15]
        out=Image.new('RGB',(width*5,(height+18)*((len(use)+4)//5)),(20,29,36))
        draw=ImageDraw.Draw(out)
        for i,t in enumerate(use):
            im=render(round(t*60))
            z=p.cv.cvtColor(p.cv.resize(im,(width,height),interpolation=p.cv.INTER_AREA),p.cv.COLOR_BGR2RGB)
            x,y=(i%5)*width,(i//5)*(height+18)
            out.paste(Image.fromarray(z),(x,y));draw.text((x+8,y+322),f'{t:.2f}s',fill='white')
        out.save(HERE/f'design-native34-{block+1}.jpg',quality=92)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--section',type=int,choices=range(6));parser.add_argument('--sheet',action='store_true')
    a=parser.parse_args();sheet() if a.sheet else section(a.section)
