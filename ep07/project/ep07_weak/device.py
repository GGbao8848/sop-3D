"""Physical display compositor. The laptop chat and the endpoint monitor are distinct."""
from pathlib import Path
from functools import lru_cache
import json,numpy as np
HERE=Path(__file__).resolve().parent
def use(pmodule,fmodule):
    global p,f
    p,f=pmodule,fmodule
@lru_cache(16)
def shallow(key):
    physical=key.replace('desk','release',1).replace('workWide','workRelease',1)
    a=HERE/'rush'/f'{physical}-0000.jpg'
    im=p.cv.imread(str(a))
    if im is None:raise FileNotFoundError(a)
    m=json.loads(a.with_suffix('.json').read_text())
    matte=p.cv.imread(str(a.with_name(a.stem+'-mask.png')))
    if matte is None:raise FileNotFoundError(a.with_name(a.stem+'-mask.png'))
    return im,m,matte
@lru_cache(160)
def ui(which,mode,step,lit=True):
    c=p.rgb
    im=np.full((548,958,3),c('e9eeeb' if which=='l' else '14232b'),np.uint8)
    def tx(s,x,y,z,color='eaf2ec',a='l',bold=True):
        p.text(im,s,x,y,z,c(color),a,bold)
    def bx(x,y,w,h,r,color):
        p.rr(im,x,y,w,h,r,c(color))
    def ln(x,y,w,color):
        p.line(im,(x,y),(w,y),c(color),1.4)
    if which=='l':
        bx(0,0,479,55,0,'dce5e1')
        tx('Codex',33,28,25,'164958')
        tx('远程协作',447,28,15,'52666c','r',False)
        modes={
          'draft':('我','灯亮了，哪一步漏了？'),
          'ask':('我','这颗没记，先查原因。'),
          'diag':('Codex','先分清点位还是亮灯。'),
          'dispatch':('我','我开远程，你到端侧查。'),
          'attach':('我','这批录像，新旧各跑一遍。'),
          'monitor':('Codex','我在端侧跑同一批。'),
          'sync':('Codex','代码已推送。'),
          'next':('Codex','新班次再开新版复测。'),
        }
        k,s=modes[mode]
        x=37 if k=='Codex' else 68
        bx(x,91,379,106,13,'f5f8f5' if k=='Codex' else 'd2e2da')
        tx(k,x+21,117,14,'297b6a' if k=='Codex' else '51666a')
        tx(s,x+21,160,23,'192e34')
        if mode in ('draft','ask','attach'):
            bx(x+8,219,134,27,6,'c4d5ca')
            tx('录像片段 · 示意',x+22,232,13,'3b5653',bold=False)
        elif mode=='dispatch':
            bx(365,219,64,30,7,'277d69')
            tx('发送' if step==0 else '已发',397,234,13,'f5fff7','m')
    else:
        bx(0,0,479,53,0,'192e36')
        tx('推理机',29,26,22)
        tx('运行界面 · 演绎',453,26,15,'9ab0b0','r',False)
        if mode in ('idle','ssh','wire'):
            a='原服务运行中' if mode=='idle' else 'OpenSSH 已连接' if mode=='ssh' else '共用交换机'
            tx(a,239,129,36,'8ae0cc' if mode!='idle' else 'dae5e1','m')
            if mode=='wire':tx('笔记本 · 主机 · 两路相机',239,194,18,'a9bcb6','m',False)
        elif mode=='replay':
            tx('Intel Arc',28,90,32)
            tx('同批录像回放',29,127,19,'d3e1dd')
            for i in range(8):
                bx(29+i*34,155,27,17,4,'82d9c1' if i<step else '3d5961')
        else:
            a,b={
                'push':('代码已推送',''),
                'synced':('端侧文件已更新',''),
                'hold':('原服务继续运行','未重启 · 尚未切换到新版'),
            }[mode]
            tx(a,239,125,34,'8ae0cc' if mode!='hold' else 'f8cb7b','m')
            if b:tx(b,30,159,18,'a9bcb6','l',False)
    if not lit:im=p.cv.convertScaleAbs(im,alpha=.62,beta=3)
    return im
@lru_cache(128)
def device_frame(shot,left,right,inc=0,focus='l'):
    base,meta,matte=shallow(shot);out=base.copy()
    cv=p.cv
    for side,mode,q in [('l',left,'screenLaptop'),('r',right,'screenHost')]:
        pat=ui(side,mode,inc,focus==side or focus=='all')
        quad=np.asarray(meta[q],dtype=np.float32)
        if np.min(quad[:,0])>1080 or np.max(quad[:,0])<0:continue
        src=np.float32([[0,0],[pat.shape[1]-1,0],[pat.shape[1]-1,pat.shape[0]-1],[0,pat.shape[0]-1]])
        mat=cv.getPerspectiveTransform(src,quad)
        l=max(0,math_floor(min(quad[:,0]))); r=min(1080,round(max(quad[:,0])+2))
        t=max(0,math_floor(min(quad[:,1]))); b=min(1080,round(max(quad[:,1])+2))
        if r-l<3 or b-t<3:continue
        shift=np.array([[1,0,-l],[0,1,-t],[0,0,1]],np.float64)
        overlay=cv.warpPerspective(pat,shift@mat,(r-l,b-t),flags=cv.INTER_LINEAR)
        clip=quad-[l,t]
        alpha=np.zeros((b-t,r-l),np.uint8)
        cv.fillConvexPoly(alpha,np.rint(clip).astype(np.int32),255,cv.LINE_AA)
        source=base[t:b,l:r].astype(np.int16)
        # Occlusion comes from a second actual depth-buffer render, not
        # chroma-key guessing. The actor and device housings block the UI.
        original=base[t:b,l:r].astype(np.float32)
        z=matte[t:b,l:r,2 if side=='l' else 1].astype(np.float32)/255.
        a=(alpha.astype(np.float32)/255.*z)[...,None]
        source=original
        out[t:b,l:r]=np.round(overlay*a+source*(1-a)).astype(np.uint8)
    return out
def math_floor(n):
    return int(np.floor(n))
def paint(im,shot,left,right,t=0,inc=0,focus='l'):
    src=device_frame(shot,left,right,inc,focus)
    # Native still reframe through an editorial push rather than a UI cutout.
    d=1+.048*p.ease(t,0,3.1)
    x=12;y=118;w=516;h=516
    if d>1.0001:src=p.scale(src,d,270,250,270,250)
    f.img(im,src,(x,y,w,h),oy=.51)
