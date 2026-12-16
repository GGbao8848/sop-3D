"""EP07 title cards composed from the original explicit scene, not a separate render world."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'ep07_vo'
sys.path.insert(0,str(ROOT/'ep07_weak_34_hook'))
import portrait34 as e
# Original projection / physical depth and original hardware, bright only where appropriate.
frame=e.dev.device_frame('deskWide','dispatch','ssh',1,'all')
im=Image.fromarray(e.p.cv.cvtColor(frame,e.p.cv.COLOR_BGR2RGB))
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
color=(255,249,236)
yellow=(255,219,113)
def design(w,h,portrait):
    canvas=np.zeros((h,w,3),np.float32); canvas[:]=(9,16,24)
    scale=1.08 if portrait else w/1080
    offset=307 if portrait else 74
    shot=im.resize((round(1080*scale),round(1080*scale)),Image.Resampling.LANCZOS)
    xx=(shot.width-w)//2; height=min(h-offset,shot.height)
    raw=np.asarray(shot.crop((xx,0,xx+w,height)),np.float32)
    base=np.clip(raw*.98+np.sqrt(raw/255)*12,0,255)
    y=np.arange(height)[:,None,None]
    # Photographic shading away from the operator, never an illustrated replacement.
    alpha=np.clip(y/(190 if portrait else 143),0,1)**1.55
    canvas[offset:offset+height]=canvas[offset:offset+height]*(1-alpha)+base*alpha
    pixels=Image.fromarray(np.uint8(canvas),'RGB')
    x=77 if portrait else 92
    textA=ImageFont.truetype(font,91 if portrait else 94,index=2)
    textB=ImageFont.truetype(font,139 if portrait else 153,index=2)
    yA=118 if portrait else 71; yB=249 if portrait else 188
    d=ImageDraw.Draw(pixels)
    d.text((x,yA),'Codex',font=textA,fill=color,anchor='lt',stroke_width=2,stroke_fill=(9,16,24))
    d.text((x,yB),'顺着网线',font=textB,fill=yellow,anchor='lt',stroke_width=2,stroke_fill=(9,16,24))
    step=round(d.textlength('顺着网线',font=textB))
    d.text((x+step,yB),'干活',font=textB,fill=color,anchor='lt',stroke_width=2,stroke_fill=(9,16,24))
    assert d.textbbox((x,yB),'顺着网线干活',font=textB,anchor='lt')[2]<w-50
    return pixels
paths=[]
for (w,h,n,v) in [(1440,1080,'横版4比3',False),(1080,1440,'竖版3比4',True)]:
    out=OUT/f'EP07_Codex顺着网线干活_{n}.jpg'
    image=design(w,h,v)
    image.save(out,quality=96,subsampling=0,optimize=True)
    assert Image.open(out).size==(w,h)
    paths.append(out)
proof=Image.new('RGB',(420,310),(18,25,35))
for j,out in enumerate(paths):
    a=Image.open(out); a.thumbnail((200,280)); proof.paste(a,(10+205*j,12))
proof.save(OUT/'covers-qc.jpg',quality=94)
