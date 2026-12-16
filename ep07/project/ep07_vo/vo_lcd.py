"""Private, staged reconstruction of Codex collaboration with editable utterances."""
from functools import lru_cache
import numpy as np
DIALOGUE={
    'r1a':(True,'这几颗亮了却没记，查这批录像。','班次录像'),
    'r1b':(False,'位置对上了，侧拍灯的像素太少。',''),
    'r2a':(True,'就按这个改。原来 8 段再跑一次。','8 段原录像'),
    'r2b':(True,'多记的那些，看看有没有误判。',''),
    'r2c':(False,'回放补记了几颗，现场还没实测。',''),
    'r3a':(False,'新版文件已同步到推理机。',''),
}
ORDER=list(DIALOGUE)
def install(p,dev):
    base=dev.ui
    @lru_cache(160)
    def ui(which,mode,step,lit=True):
        if which!='l' or mode not in DIALOGUE:return base(which,mode,step,lit)
        col=p.rgb
        pal=dict(bg='edede9',fg='282925',past='727770',line='d3d6ce',bubble='dedfd8',light='ccd3c9')
        if not lit:pal=dict(bg='a0a3a0',fg='4a514d',past='6d786e',line='90988e',bubble='949c94',light='879388')
        c=lambda k:col(pal[k])
        out=np.full((548,958,3),c('bg'),np.uint8)
        def tx(s,x,y,fs,k='fg',bold=True):
            p.text(out,s,x,y,fs,c(k),'l',bold)
        def box(x,y,w,h,r,k):p.rr(out,x,y,w,h,r,c(k))
        user,active,attach=DIALOGUE[mode]
        i=ORDER.index(mode)
        if i:
            _,previous,_=DIALOGUE[ORDER[i-1]]
            # The previous line scrolls away in only a few frames; it isn't
            # legible content the viewer has to read alongside the new one.
            oy=68-22*max(0,min(8,step))/8
            box(31,oy,398 if i%2 else 362,3,1,'line')
        box(0,0,479,49,0,'bg')
        tx('Codex',27,24,22)
        p.line(out,(27,46),(452,46),c('line'),.65)
        textY=103+round(14*(1-max(0,min(8,step))/8)**2)
        if user:
            box(67,textY-26,386,94 if attach else 56,13,'bubble')
            tx(active,83,textY,20)
            if attach:
                box(84,textY+27,14,10,2,'light')
                tx(attach,106,textY+33,14,'past',False)
        else:
            tx(active,30,textY+8,21)
        return out
    dev.ui=ui
