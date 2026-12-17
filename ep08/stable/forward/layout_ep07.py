"""EP07-compatible non-destructive stage treatment for the current EP08 cut.
Two full-width equal evidence panes; a full-width, 1022px-high native
single aperture; separate dark stage and short quiet subtitle track.
Aspect ratio and original scene transforms are never stretched.
"""
from pathlib import Path
import re,os,sys,json,subprocess as sp,concurrent.futures as pool
from functools import lru_cache
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw
import fit_and_replace as f
import recut
HERE=Path(__file__).resolve().parent
os.chdir(HERE)
SRC=recut.source()
cv.setNumThreads(1)
main=(0,126,1080,1022)
evidence=((0,116,1080,460),(0,612,1080,460))
BG=(31,23,15);BG_TOP=(29,21,14);FG=(240,242,245)
CUE=()
EDIT=None
active_line=None
@lru_cache(180)
def caption(s,size,fg):
    p=EDIT.font(size)
    canvas=Image.new('RGBA',(round(p.getlength(s))+12,round(size*1.58)),(0,0,0,0))
    d=ImageDraw.Draw(canvas)
    d.text((canvas.width/2,canvas.height/2-size*.045),s,fg[::-1],font=p,anchor='mm')
    a=np.array(canvas)
    return a[:,:,:3][:,:,::-1],a[:,:,3:].astype(np.float32)/255
def write_text(im,s,center,y,sz=42,c=FG,fade=1):
    p,m=caption(s,sz,c)
    w,h=p.shape[1],p.shape[0]
    x,y=round(center-w/2),round(y-h/2)
    assert x>=0 and y>=0 and x+w<=1080 and y+h<=1440,(s,sz,x,w)
    r=im[y:y+h,x:x+w]
    r[:]=r+(p.astype(np.float32)-r)*(m*fade)
def _sub_parts(text):
    # Phrases are deliberately one line in the same baseline zone as EP07.
    # Don't repeat whole dialogue or label the cause over a strong action.
    text=text.strip('。？！').replace('，','，')
    out=[]
    while len(text)>19:
        k=max([i+1 for i,c in enumerate(text[:19]) if i>=6 and c in '，。、；？'] or [18])
        out.append(text[:k].rstrip('，、；。'));text=text[k:]
    if text:out.append(text.rstrip('，、；。'))
    return out
def subplan(a):
    if a['id'] in ('guide','ask','next'): # room left for actual LCD dialogue
        return []
    texts=_sub_parts(a['vo'])
    summ=sum(len(t) for t in texts)
    u=(a['start']*800 + a['voice_pad'])/48000
    d=a['voice_length']/48000
    acc=[]
    for t in texts:
        v=u+d*len(t)/summ
        acc.append((u,v,t))
        u=v
    return acc
def install():
    global EDIT,CUE
    if EDIT:return
    EDIT=f.editor()
    sourcecrop=EDIT.crop
    original_text=EDIT.text
    def crop(im,x=540,y=540,z=1.34,h=1440):
        if h==1440:
            # Per-source aperture resizing, never crop/zoom the finished MP4.
            scaled=max(1080/im.shape[1],1.025+.72*(z-1.34))
            return sourcecrop(im,x,y,scaled,main[3])
        if h in (807,633,790,650):
            scaled=max(1.0,z*(.84 if h in (807,790) else .76))
            return sourcecrop(im,x,y,scaled,460)
        raise ValueError(('unmapped aperture',h))
    def text(im,s,*a,**kw):
        if s in ('画面为模拟','请测 P02'):return # laid out once in stage, not in plate
        return original_text(im,s,*a,**kw)
    EDIT.crop=crop
    EDIT.text=text
    CUE=tuple(t for a in f.rows() for t in subplan(a))
def render_frame(src_t,out_t,r):
    out=np.full((1440,1080,3),BG,np.uint8)
    out[:112]=BG_TOP
    picture=EDIT.shot(src_t)
    assert picture.shape[1:]==(1080,3)
    if picture.shape[0]==main[3]:
        out[126:1148]=picture
    elif picture.shape[0]==920:
        out[116:576]=picture[:460];out[612:1072]=picture[460:]
        # Tiny evidence tags in the plate's own top-left safe area.
        EDIT.text(out,'俯拍',59,148,26,(41,27,14))
        EDIT.text(out,'侧拍',59,644,26,(41,27,14))
    else:raise AssertionError((src_t,picture.shape))
    if out_t<2.38:
        u=min(1,max(0,(2.38-out_t)/.35))
        write_text(out,'画面为模拟',540,54,26,(159,172,184),u)
    if r['id']=='reject':
        cv.rectangle(out,(420,1158),(660,1226),EDIT.BLU,-1,cv.LINE_AA)
        write_text(out,'请测 P02',540,1192,43)
    if r['id']=='repeat' and src_t>=59.32:EDIT.text(out,'P03',540,1192,40,EDIT.GRN,EDIT.INK)
    if os.getenv('EP08_SUBTITLE_LAYER')=='external':return out
    for a,b,s in subplan(r):
        if a<=out_t<b:
            write_text(out,s,540,1290,min(48,round(980/max(1,len(s)))));break
    return out
def output_fragments(row):
    install()
    target=Path('cuts')/(row['id']+'.mp4')
    cmd=recut.FF+['-f','rawvideo','-pix_fmt','bgr24','-s','1080x1440','-r','60','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-g','120','-maxrate','1450k','-bufsize','2020k','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',str(target)]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    current=row['start']
    try:
        for a,b in row['sections']:
            for j in range(a,b):
                im=render_frame(j/60,current/60,row)
                proc.stdin.write(im.data)
                current+=1
        while current<row['end']:
            im=render_frame((b-1)/60,current/60,row)
            proc.stdin.write(im.data)
            current+=1
    finally:proc.stdin.close()
    assert proc.wait()==0 and current==row['end'], row['id']
    print('EP07 aperture',row['id'],row['frames'],flush=True)
def qc():
    install()
    print('native portrait apertures: single', main, 'dual', evidence)
    rr=f.rows()
    ids=['skip','reject','correct','guide','tease','two','out']
    for k in ids:
        a=next(a for a in rr if a['id']==k)
        wanted=.8 if k in ('tease','two','guide') else .49
        j=round(a['frames']*wanted)
        it=[f for i,jj in a['sections'] for f in range(i,jj)]
        i=min(len(it)-1,j)
        src,out=it[i]/60,(a['start']+i)/60
        try:q=render_frame(src,out,a)
        except (FileNotFoundError,AssertionError) as e:
            if k in ('tease','two'):
                print('waiting corrected frames:',k,e);continue
            raise
        cv.imwrite(f'aperture_{k}.jpg',cv.resize(q,(432,576),interpolation=cv.INTER_AREA))
        print(k,src,out,q.shape)
def srt():
 install()
 def s(t):return recut.stamp(t)
 Path('EP08_临时旁白_可编辑字幕.srt').write_text('\n'.join(f'{i}\n{s(a)} --> {s(b)}\n{x}\n' for i,(a,b,x) in enumerate(CUE,1)))
if __name__=='__main__':
    if sys.argv[1]=='probe':qc()
    if sys.argv[1]=='srt':srt()
    if sys.argv[1]=='render':
        wanted=set(sys.argv[2:])
        a=[r for r in f.rows() if r['id'] in wanted or not wanted]
        with pool.ProcessPoolExecutor(max_workers=int(os.getenv('LAYOUT_WORKERS','2'))) as work:
            list(work.map(output_fragments,a))
