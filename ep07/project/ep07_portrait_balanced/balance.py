"""Rebalance EP07 V3 3:5 evidence windows without changing scene, crops' aspect or edit timing."""
from __future__ import annotations
import pathlib,sys,json,math,subprocess as sp,argparse
HERE=pathlib.Path(__file__).resolve().parent
ORIGINAL=(HERE.parent/'ep07_portrait').resolve()
sys.path.insert(0,str(ORIGINAL))
import portrait as p
v=p.v
H=1800; W=1080; FPS=60; S0_END=1062
# Half-resolution editorial units. In the final encode both windows are 1032×556,
# each has 24 px outer horizontal margin, with one 36 px gutter between.
C=p.stature('3比5')
C.update(dict(pairX=12,pairW=516,pairTopH=278,pairSideH=278,pairGap=18))
L=C['L']
def view_rects():
    x=C['pairX']; y=C['stageY']; w=C['pairW']; h=C['pairTopH']
    return (x,y,w,h),(x,y+h+C['pairGap'],w,h)
def plate_rect(content,rect,oy=.57):
    _,_,w,h=rect; height,width=content.shape[:2]
    factor=max(p.Q(w)/width,p.Q(h)/height)
    return (max(0,(width-p.Q(w)/factor)/2),
            max(0,(height-p.Q(h)/factor)*oy),
            p.Q(w)/factor,p.Q(h)/factor)
def replays(im,t,kind,trace=False):
    neutral=kind=='rewind'; old=kind=='old'
    n=min(95,max(0,round(60*(t if not neutral else (1-p.sat(t/.8))*95/60))))
    top,dt=v.fresh('replayTop',n,1.0)
    side,ds=v.fresh('replaySide',n,1.025,294,260,287,260)
    top_y=.59; side_y=.60
    a,b=view_rects()
    x,yt,w,ht=a
    _,ys,_,hs=b
    p.heading(im,'回到同一段' if neutral else ('旧版：过早收尾' if old else '修后：等侧拍收完'),
              '同一动作 · 三维演示',t,C,p.AMBER if old else p.TEAL)
    pt=p.shot(im,top,*a,oy=top_y)
    ps=p.shot(im,side,*b,oy=side_y)
    # Same spacing, padding, text corner, and geometry for old, rewind and fixed.
    st='俯拍 · 找到 03'
    ss='侧拍 · 看指示灯'
    if n>=60:
        st='俯拍 · 提早收掉' if old else '俯拍 · 保留点位'
        if ds['led']:ss='侧拍 · 红灯仍亮'
        elif n>=81:ss='侧拍 · 本次灯已结束'
    p.label(im,'俯拍' if neutral else st,x+14,yt+21)
    p.label(im,'侧拍' if neutral else ss,x+14,ys+21)
    if not neutral:
        p.rect_hint(im,pt(dt['pin'][2]),19,p.WHITE if old else p.TEAL,t/.18)
        lo,up=ps(ds['lower']),ps(ds['upper'])
        x0=max(x+5,min(lo[0],up[0])-24); x1=min(x+w-5,max(lo[0],up[0])+26)
        y0=max(ys+6,up[1]-23);y1=min(ys+hs-4,lo[1]+14)
        if y1-y0>25:p.box4(im,x0,y0,x1-x0,y1-y0,p.TEAL,2.2,12)
        if ds['led']:p.rect_hint(im,ps(ds['lamp']),16,p.RED,(t-.2)/.25)
    if trace:
        def bounds(rect,z):
            x0,y0,w0,h0=rect
            return float(min(z[0]-x0,x0+w0-z[0],z[1]-y0,y0+h0-z[1])*p.F)
        return dict(n=n,top_stud_clearance=bounds(a,pt(dt['pin'][2])),
                    side_lamp_clearance=bounds(b,ps(ds['lamp'])),
                    side_tip_clearance=bounds(b,ps(ds['tip'][2])),led=bool(ds['led']),
                    crop_top=plate_rect(top,a,top_y),crop_side=plate_rect(side,b,side_y))
    y=ys+hs
    if neutral:
        p.foot(im,C,y+72,'倒回同一段，不换镜头')
        return
    ready=not old and t>=1.87
    cc=p.TEAL if ready else p.AMBER
    if n<60:lead='正在看这次亮灯'
    elif n<81:lead='后半段红帧被截掉' if old else '保留后半段红帧'
    else:lead='侧拍亮过，但没记全' if old else '同一次亮灯已收齐'
    p.bar(im,cc,28,y+24)
    p.text(im,lead,58,y+24,17,p.WHITE,'l')
    for j,k in enumerate([0,18,29,37,46,56,64,74,83,88]):
        xx=311+j*19
        hit=k<=n and v.led()[k]
        kept=hit and (not old or k<60)
        p.rr(im,xx,y+17,15,14,3,p.RED if kept else p.BLUE if hit else p.RULE)
        if old and hit and k>=60:p.line(im,(xx+3,y+20),(xx+11,y+28),p.RED,1.5)
    if old and n>=60:p.line(im,(311+6*19-2,y+14),(311+6*19-2,y+32),p.AMBER,1.65)
    p.cells(im,y+47,(2,) if ready else (),() if ready else (2,),2)
    headline='工具认到了，为什么这一格还黄？' if old else '先收完侧拍亮灯，再对俯拍'
    if t>=1.88:headline='这一颗没记上' if old else '这一颗才记上'
    p.foot(im,C,y+114,headline,color=cc if t>=1.88 else p.WHITE)

def compare(im,t):
    # Same raw side camera frame, same scale, same anchor and W/H in both windows.
    # Status is a label, never a different camera image or higher brightness.
    top,bottom = view_rects()
    side,_=v.fresh('replaySide',70,1.025,294,260,287,260)
    p.heading(im,'同一帧，两种结果','规则对照 · 三维演示',t,C)
    for index,rect in enumerate((top,bottom)):
        x,y,w,h=rect
        p.shot(im,side,*rect,oy=.60)
        p.label(im,'修后' if index else '旧版',x+14,y+21)
        col=p.TEAL if index else p.AMBER
        p.rr(im,x+w-119,y+15,102,35,7,p.NAVY)
        p.rr(im,x+w-112,y+20,35,25,5,col)
        p.text(im,'03',x+w-94.5,y+32,15,p.NAVY)
        p.text(im,'记上' if index else '漏记',x+w-52,y+32,16,col)
    p.foot(im,C,bottom[1]+bottom[3]+62,'区别只在收灯规则')

def render(i):
    im=p.board('3比5').copy()
    t=i/FPS
    if t<4.8:replays(im,t,'old')
    elif t<11.2:p.proof_chat(im,C,t-4.8,1)
    elif t<12:replays(im,t-11.2,'rewind')
    elif t<16.8:replays(im,t-12,'fixed')
    else:compare(im,t-16.8)
    return im

def samples():
    import numpy as np
    from PIL import Image,ImageDraw
    ts=[.34,1.05,1.24,1.60,3.1,11.6,12.34,13.05,13.24,13.90,17.23]
    sheet=Image.new('RGB',(324*4,540*3),'#111923'); dd=ImageDraw.Draw(sheet)
    for j,t in enumerate(ts):
        im=render(round(t*60))
        z=Image.fromarray(p.cv.cvtColor(p.cv.resize(im,(324,540),interpolation=p.cv.INTER_AREA),p.cv.COLOR_BGR2RGB))
        x,y=(j%4)*324,(j//4)*540
        sheet.paste(z,(x,y));dd.text((x+10,y+516),str(t),fill='#FFFFFF')
    sheet.save(HERE/'review-layout.jpg',quality=94)
    results=[]
    for j in range(96):
        im=p.board('3比5').copy()
        a=replays(im,j/60,'old',trace=True)
        b=replays(im,j/60,'fixed',trace=True)
        assert a==b
        results.append(a)
    print("rectangles, output pixels:",[[p.Q(n) for n in r] for r in view_rects()])
    print("top pin min margin, side lamp lit min margin, side tip min margin:",
          min(r['top_stud_clearance'] for r in results),
          min(r['side_lamp_clearance'] for r in results if r['led']),
          min(r['side_tip_clearance'] for r in results))
    print("crop rectangles at first frame, pre-stage source pixels:",results[0]['crop_top'],results[0]['crop_side'])
    print("matched geometry confirmed across 96 source frames and both rule versions")
    (HERE/'composition.json').write_text(json.dumps({'screen':(W,H),'bothSourcePanels':[[p.Q(n) for n in r] for r in view_rects()],'sameSourceAcross96Frames':results},ensure_ascii=False,indent=2),encoding='utf-8')

def encode():
    f=HERE/'3比5_S0_balanced.mp4'
    cmds=['ffmpeg','-loglevel','error','-nostdin','-y','-f','rawvideo','-framerate','60',
          '-video_size','1080x1800','-pixel_format','bgr24','-i','pipe:0','-map','0:v:0',
          '-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
          '-c:v','libx264','-threads','2','-preset','veryfast','-crf','17',
          '-maxrate','1520k','-bufsize','1600k','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
          '-force_key_frames','0,4.8,11.2,12,16.8','-movflags','+faststart',str(f)]
    q=sp.Popen(cmds,stdin=sp.PIPE)
    try:
        for i in range(S0_END):
            q.stdin.write(render(i).tobytes())
            if i%180==0:print('recomposed S0',i/60,'/ 17.7s',flush=True)
        q.stdin.close()
    finally:
        assert q.wait()==0,'video encoding failed'
    print(f,flush=True)

if __name__=='__main__':
    app=argparse.ArgumentParser()
    app.add_argument('--samples',action='store_true')
    args=app.parse_args()
    if args.samples:samples()
    else:encode()
