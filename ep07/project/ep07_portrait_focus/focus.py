"""EP07·3:5 聚焦剪辑。原始背景、相机帧与时间点不变；重建最终视觉分层。"""
from __future__ import annotations
import argparse,json,pathlib,subprocess as sp,sys
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'ep07_portrait_balanced'))
import balance as b
p=b.p;d=p.d;v=p.v
C=b.C
P1,P2=b.view_rects()
W=1080;H=1800;FPS=60
PALE=p.rgb('dbe4e4')
MUTED=p.rgb('a3b4be')
GUTTER=p.rgb('202e37')
DARK=p.NAVY
WHITE=p.WHITE;TEAL=p.TEAL;AMBER=p.AMBER;RED=p.RED
CUTS=[0,17.7,39.7,56,64.7,77.5,89.1]
MARKS=[0,4.8,11.2,12,16.8,17.7,22.9,30.7,39.7,50.7,56,64.7,77.5,84.5]
def img(im,src,rect=(12,123,516,516),oy=.53,dim=0):
    return p.shot(im,src,*rect,oy=oy,lowlight=dim)
def cap(im,s,y=749,col=WHITE,size=25,f=1):
    p.text(im,s,270,y,size,col,alpha=f)
def micro(im,s,y=76,c=MUTED):
    p.text(im,s,270,y,14,c,bold=False)
def etched(im,s,x,y):
    p.text(im,s,x,y,13,PALE,'l',False)
def point(im,where,c):
    p.rect_hint(im,where,15,c,1)
def stat(im,num,mode,y,caption,pos=270):
    """One status cluster. No status row when the caption/action is enough."""
    c=TEAL if mode=='yes' else AMBER if mode=='wait' else PALE
    p.rr(im,pos-32,y-28,64,56,9,c)
    p.text(im,num,pos,y,27,DARK)
    p.text(im,caption,pos,y+55,22,c)
def shot_pair(im,phase):
    """Exactly the balanced edition's matched plates and apertures."""
    n=min(95,max(0,round(phase*60)))
    a,da=v.fresh('replayTop',n,1.0)
    z,dz=v.fresh('replaySide',n,1.025,294,260,287,260)
    a1=img(im,a,P1,oy=.59);z1=img(im,z,P2,oy=.60)
    return n,da,dz,a1,z1
def replay(im,t,mode):
    if mode=='reverse':
        shot_pair(im,(1-p.sat(t/.8))*95/60)
        micro(im,'倒回同一段')
        return
    old=mode=='old'
    n,da,dz,pa,pz=shot_pair(im,t)
    # Camera labels stay tiny and still. Main action, diagnosis, then result.
    if t<1.62:
        if t<.72:
            micro(im,'三维演示')
            etched(im,'俯拍',26,94);etched(im,'侧拍',26,404)
        if .92<=t<1.24:
            if old:
                cap(im,'俯拍先收尾',74,col=AMBER,size=22)
            elif dz['led']:
                point(im,pz(dz['lamp']),RED)
        elif 1.24<=t<1.58 and dz['led']:
            point(im,pz(dz['lamp']),RED)
    else:
        # Green timing matches the old 1.87s program-state cue, but the state
        # is now a single result cluster, with all explanatory motion cleared.
        if not old and t<1.87:
            micro(im,'等这次亮灯收完')
        else:
            stat(im,'03','wait' if old else 'yes',746,'这颗没记上' if old else '这颗记上了')
def comparison(im):
    src,_=v.fresh('replaySide',70,1.025,294,260,287,260)
    for j,(x,y,w,h) in enumerate((P1,P2)):
        img(im,src,(x,y,w,h),oy=.60)
        p.label(im,'修后' if j else '旧版',x+13,y+22)
        c=TEAL if j else AMBER
        p.rr(im,x+w-74,y+10,60,38,8,c);p.text(im,'03',x+w-44,y+29,20,DARK)
    cap(im,'同一帧，只改规则',746,size=21)
def singlechat(im,t,kind):
    # The picture itself pauses. One active message, the other side's prior
    # message leaves the stage before a new one arrives. No typing animation.
    first=kind==1
    if first:
        i=0 if t<1.87 else 1 if t<4.15 else 2
        s=['侧拍没看完，别先收。','等侧拍收完，再对俯拍。','拿同一段录像重跑。'][i]
        start=[0,1.87,4.15][i]
        attach=i in (0,2)
    else:
        i=0 if t<2.06 else 1
        s=['同一段，三种情况分开验。','逐个核对，不补绿。'][i]
        start=[0,2.06][i]
        attach=i==0
    assistant=i==1
    micro(im,'对话重构')
    yy=301 if attach else 385
    x=50 if assistant else 78
    w=412
    p.rr(im,x,yy,w,130,17,p.rgb('ecf1ee'))
    p.text(im,'Codex' if assistant else '我',x+25,yy+29,16,p.rgb('16574e' if assistant else '4a6271'),'l')
    p.text(im,s,x+25,yy+76,24,DARK,'l')
    if attach:
        a,_=v.fresh('replaySide',67 if first else 40,1.09,294,260,289,260)
        r=(x+19,yy+150,165,113)
        img(im,a,r,oy=.59,dim=.12)
        p.text(im,'同一段录像',x+201,yy+191,18,PALE,'l')
        p.text(im,'模拟附件',x+201,yy+224,13,MUTED,'l',False)
    # Position indicator, fixed and subdued; not a second line to read.
    for j in range(3 if first else 2):
        p.circle(im,(255+j*15,yy+286 if attach else yy+158),2.4,TEAL if i==j else GUTTER)
def started(im,t):
    if t<2.75:
        a,_=p.cam('wide-reference',0)
        img(im,a,dim=.08)
        if t<.93:
            p.rr(im,197,684,146,48,24,WHITE)
            p.text(im,'开始',270,708,22,DARK)
        else:
            p.rr(im,197,684,146,48,24,TEAL)
            p.text(im,'运行中',270,708,22,DARK)
    else:
        a,_=p.cam('lift',0)
        img(im,a)
        if t>=3.72:cap(im,'工件放稳，开新一轮')
def detect(im,t):
    i=round(t*60) if t<1.1 else 38+round(p.ease(t,1.1,2.1)*20);i=min(i,58)
    src,dd=d.match_cam('side',i,1.09+.71*p.ease(t,.51,2.6))
    xy=img(im,src,oy=.61)
    if t<2.1:
        if t>.46:
            a,z=xy(dd['lower']),xy(dd['upper'])
            x0=min(a[0],z[0])-22; x1=max(a[0],z[0])+23
            y0=max(135,z[1]-19); y1=min(624,a[1]+16)
            if y1-y0>18:p.box4(im,x0,y0,x1-x0,y1-y0,TEAL,2,12)
    elif t<4.35:
        # Do not put two target graphics on the same tool.
        if 2.37<=t<3.48:point(im,xy(dd['lamp']),RED if dd['led'] else WHITE)
    else:
        cap(im,'侧拍只认工具上的灯')
def stacklight(im,t):
    src,dp=d.match_cam('side',max(0,min(77,round(6+t*10))),1.34)
    xy=img(im,src,oy=.61,dim=.08 if t>=3.15 else 0)
    if t<3.15:
        if .85<t<1.85 and dp['led']:point(im,xy(dp['lamp']),RED)
        return
    states=[0,1,1,0,1,1,1,0,1,0,0,0,0,0]
    active=max(0,min(13,int((t-3.15)*7)))
    for j,state in enumerate(states):
        x=65+j*31
        c=RED if state and j<=active else GUTTER if j<=active else p.rgb('16232c')
        p.rr(im,x,710,22,24,4,c)
    if t>=5.55:
        cap(im,'短断一下，还是同一次亮灯' if t<7.5 else '灯灭片刻，再收尾',788,size=21)
def fit(im,src,x,y,w,h):
    """Contain, not squeeze, the full sample inside its equal rectangle."""
    a,z=src.shape[:2];k=min(p.Q(w)/z,p.Q(h)/a)
    aa,zz=max(1,round(a*k)),max(1,round(z*k))
    s=p.cv.resize(src,(zz,aa),interpolation=p.cv.INTER_AREA)
    yy,xx=p.Q(y)+(p.Q(h)-aa)//2,p.Q(x)+(p.Q(w)-zz)//2
    im[yy:yy+aa,xx:xx+zz]=s
def evidence(im,t):
    if t<2.15:
        s,dp=d.match_cam('side',36,1.26)
        xy=img(im,s,oy=.61)
        if .40<t<1.40:point(im,xy(dp['lamp']),RED)
        if t>=1.46:cap(im,'取亮灯的中间一刻')
        return
    # The center pair lights first, then the same-row context is revealed
    # as one stable strip. No scanning cursor, no moving labels, no jumping rail.
    hot_only=t<4.12;stop=t>=8.05
    y0,y1=(200,403) if hot_only else (310,418)
    reveal=0 if hot_only else 1 if t<5.0 else 2 if t<5.75 else 4
    for yy,view,title in [(y0,'top','俯拍'),(y1,'side','侧拍')]:
        etched(im,title,156 if hot_only else 24,yy-23)
        if hot_only:
            q=d.tiles(view,4)
            p.rr(im,153,yy-3,234,151,9,TEAL)
            p.rr(im,156,yy,228,145,6,DARK)
            fit(im,q,156,yy,228,145)
        else:
            for j in range(9):
                x=25+j*55.; w=49.; h=72.
                p.rr(im,x,yy,w,h,6,GUTTER)
                if abs(j-4)>reveal:continue
                fit(im,d.tiles(view,j),x,yy,w,h)
                if j==4:p.box4(im,x-1,yy-1,w+2,h+2,TEAL,1.8,8)
                elif not stop:
                    l=im[p.Q(yy):p.Q(yy+h),p.Q(x):p.Q(x+w)]
                    l[:]=p.cv.convertScaleAbs(l,alpha=.62)
    if hot_only and t>=2.84:cap(im,'对上这一个时刻',612,size=23)
    if stop:cap(im,'两路各往前后再看四帧',578,size=23)
def outcome(im,t):
    side=t>=1.05;ok=t>=1.65
    q='side' if side else 'top'
    src,dp=d.match_cam(q,int(25+t*14),1.64 if side else 1.5)
    xy=img(im,src,oy=.55)
    if t<1.65:
        if side and dp['led']:point(im,xy(dp['lamp']),RED)
        elif not side:point(im,xy(dp['pin'][2]),WHITE)
    else:
        stat(im,'03','yes',712,'点位和亮灯对上')
def exceptions(im,t):
    if t<3.82:return singlechat(im,t,2)
    if t<5.15:
        src,dp=p.cam('zero-top',min(30,12+round((t-3.82)*14)))
        img(im,src,oy=.58)
        if t>4.17:stat(im,'01','wait',712,'看不清，先留黄')
    elif t<6.88:
        src,dp=d.match_cam('side',36+round((t-5.15)*17),1.58,246,307)
        img(im,src,oy=.62)
        if t>5.66:stat(im,'03','yes',712,'同一颗只算一次')
    else:
        img(im,d.distract_source(),oy=.59)
        if t>7.25:cap(im,'不用查的，不记入')
def exchange(im,t):
    a=49/60
    if t<a:key='unclampV3';n=min(48,round(t*60))
    elif t<2:key='carryV3';n=min(70,round((t-a)*60))
    elif t<7.65:key='carryV3';n=70
    elif t<8.84:key='carryV3';n=max(0,min(70,70-round((t-7.65)*60)))
    else:key='carryV3';n=0
    if t>=10.6:
        src,_=v.fresh('replaySide',int(14+min(2,t-10.6)*34),1.12)
        img(im,src,(12,205,516,432),oy=.59)
        cap(im,'需要时，调原录像复核')
        return
    src,_=v.fresh(key,n)
    img(im,src,oy=.61 if key=='unclampV3' else .58)
    # Preserve the quick release of the clamp and the two-hand lift. Text is
    # placed after the completed motion, not in the line of sight beforehand.
    if 2.2<=t<4.55:cap(im,'旧件拿走，照实归档')
    elif 4.55<=t<7.65:
        cap(im,'没查完，也留在记录里',col=AMBER)
    elif 9.12<=t<10.6:cap(im,'新件放稳，重新计数')
def field(im,t):
    s,_=p.cam('wide-reference',0,1.08+.08*p.ease(t,0,6))
    img(im,s,(12,141,516,425),oy=.60,dim=.11)
    micro(im,'两轮现场记录 · 画面为三维演示')
    if t<4.1:
        p.text(im,'第一轮',169,618,16,MUTED)
        p.text(im,'第二轮',375,618,16,MUTED)
        p.text(im,'10 / 11',169,668,36,WHITE)
        p.text(im,'11 / 11',375,668,36,WHITE)
    else:
        cap(im,'P01 有一次待确认',660,col=AMBER,size=27)
def ending(im,t):
    s,_=p.cam('wide-reference',0,1.18-.12*p.ease(t,0,4.5))
    img(im,s,oy=.60)
    if t<2.15:cap(im,'我定规则，交给 AI 去改')
    else:cap(im,'再用原录像验结果',col=TEAL)
def render(i):
    im=p.board('3比5').copy(); t=i/FPS
    if t<4.8:replay(im,t,'old')
    elif t<11.2:singlechat(im,t-4.8,1)
    elif t<12:replay(im,t-11.2,'reverse')
    elif t<16.8:replay(im,t-12,'fixed')
    elif t<17.7:comparison(im)
    elif t<22.9:started(im,t-17.7)
    elif t<30.7:detect(im,t-22.9)
    elif t<39.7:stacklight(im,t-30.7)
    elif t<50.7:evidence(im,t-39.7)
    elif t<56:outcome(im,t-50.7)
    elif t<64.7:exceptions(im,t-56)
    elif t<77.5:exchange(im,t-64.7)
    elif t<84.5:field(im,t-77.5)
    else:ending(im,t-84.5)
    return im
def section(j):
    start,end=CUTS[j:j+2]
    ff=['ffmpeg','-loglevel','error','-nostdin','-y','-f','rawvideo','-framerate','60','-video_size','1080x1800',
        '-pixel_format','bgr24','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        '-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-maxrate','1630k','-bufsize','1650k',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-force_key_frames',
        ','.join(f'{s-start:.5f}' for s in MARKS if start<=s<end),'-movflags','+faststart',str(HERE/f'focus-s{j}.mp4')]
    with sp.Popen(ff,stdin=sp.PIPE) as q:
        for i in range(round(start*FPS),round(end*FPS)):
            q.stdin.write(render(i).tobytes())
            if i%240==0:print(f'S{j} {i/60:.2f}/{end:.2f}',flush=True)
        q.stdin.close()
        assert q.wait()==0
    print(f'S{j} done: {start}–{end}',flush=True)
def sheet():
    from PIL import Image,ImageDraw
    times=[.40,1.05,1.36,2.32,5.6,8,9.75,11.63,12.46,14.12,17.2,19.5,21.94,23.84,26.9,29.56,31.53,35.7,38.15,41.03,43.08,46.1,48.98,51.34,54.3,56.9,59.14,60.73,62.4,64.24,65.10,66.05,67.8,70.6,73.18,74.55,76.4,79.36,82.4,85.82,88.3]
    width,height=216,360
    for block,start in enumerate(range(0,len(times),15)):
        use=times[start:start+15]
        qc=Image.new('RGB',(width*5,(height+18)*((len(use)+4)//5)),(20,29,36));draw=ImageDraw.Draw(qc)
        for i,t in enumerate(use):
            f=render(round(t*60))
            f=p.cv.cvtColor(p.cv.resize(f,(width,height),interpolation=p.cv.INTER_AREA),p.cv.COLOR_BGR2RGB)
            x,y=i%5*width,i//5*(height+18)
            qc.paste(Image.fromarray(f),(x,y));draw.text((x+9,y+362),f'{t:.2f}s',fill='white')
        qc.save(HERE/f'focus-design-{block+1}.jpg',quality=92)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--section',type=int,choices=range(6))
    ap.add_argument('--sheet',action='store_true')
    args=ap.parse_args()
    if args.sheet:sheet()
    else:section(args.section)
