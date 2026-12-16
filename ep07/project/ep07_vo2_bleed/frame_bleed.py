"""EP07: only replace the scene window layout; maintain composition/safe type."""
from __future__ import annotations
from pathlib import Path
import argparse, functools, json, sys, subprocess as sp
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parent/'ep07_vo2'))
import retime as active
base=active.base
p=base.p
e=base.e
f=base.f
ORIGINAL=HERE.parent/'ep07_vo2'/'EP07_顺着网线干活_重录原声成片_3比4_1080p60.mp4'
ORIGINAL_HASH='260da0ef4746bc02b3c61dc671be8e9e9825e9d886e9fe2a6f0102c2faa42eb8'
OUTPUT=HERE/'EP07_顺着网线干活_重录原声成片_无黑边_3比4_1080p60.mp4'
DUR=active.DUR
FPS=active.FPS
APERTURES=[]
TEXT_STRINGS=set()
from copy_clear import install
install(p,TEXT_STRINGS)
def register(rect):
    APERTURES.append(rect)
def rect_full(rect):
    x,y,w,h=rect
    # Only camera windows originally meant to span the screen. Don't alter
    # near-square UI inserts or the narrow evidence strips / titles.
    if w>=495 and abs((x+w/2)-270)<=1:
        return (0,y,540,h)
    # The timed three-frame ribbon is one continuous block; independently
    # expand panes equally to each edge, preserving the physical aspect.
    if y==457 and w==164 and h==91 and x in (14,188,362):
        i=(x-14)//174
        return (184*i,y,172,h)
    return rect
original_shot=p.shot
def shot(im,src,x,y,w,h,oy=.5,ox=.5,lowlight=0):
    a=rect_full((x,y,w,h))
    register(a)
    return original_shot(im,src,*a,oy=oy,ox=ox,lowlight=lowlight)
p.shot=shot

def focal_rect(im,im0,xy,scale,region=(12,123,516,516),anchor=(.5,.51),dim=0):
    """Native same-scale crop, constrained to actual source (no cloned edges)."""
    x,y,w,h=rect_full(region)
    register((x,y,w,h))
    source_h,source_w=im0.shape[:2]
    ww,hh=p.Q(w),p.Q(h)
    scale=max(scale,ww/source_w,hh/source_h)
    source_x,source_y=np.asarray(xy)*2
    ox=np.clip(ww*anchor[0]-source_x*scale,ww-source_w*scale,0)
    oy=np.clip(hh*anchor[1]-source_y*scale,hh-source_h*scale,0)
    z=p.cv.warpAffine(im0,np.float32([[scale,0,ox],[0,scale,oy]]),(ww,hh),flags=p.cv.INTER_LINEAR,borderMode=p.cv.BORDER_REPLICATE)
    if dim:z=p.cv.convertScaleAbs(z,alpha=1-dim)
    im[p.Q(y):p.Q(y)+hh,p.Q(x):p.Q(x)+ww]=z
    return (x+(source_x*scale+ox)/2, y+(source_y*scale+oy)/2)
e.source_rect=focal_rect
# Make the caption-free timeline definition and timing function the single
# source of truth; isn't a zoom/crop of an already compressed video.
def render(i):
    APERTURES.clear()
    return active.render(i)
def section(i):
    a,b=active.CUTS[i:i+2]
    keys=','.join(f'{q-a:.6f}' for q in active.BEATS if a<=q<b)
    ff=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-framerate','60','-video_size','1080x1440','-pixel_format','bgr24','-i','pipe:0',
        '-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16',
        '-maxrate','1660k','-bufsize','1890k','-color_trc','bt709','-color_primaries','bt709','-colorspace','bt709','-force_key_frames',keys,
        '-movflags','+faststart',str(HERE/f'bleed-s{i}.mp4')]
    only=set()
    with sp.Popen(ff,stdin=sp.PIPE) as q:
        for j in range(round(a*FPS),round(b*FPS)):
            q.stdin.write(render(j).tobytes())
            assert any(x==0 and w==540 and h>190 for x,y,w,h in APERTURES),(i,j,APERTURES)
            assert not any(x>0 and w>=495 for x,y,w,h in APERTURES),(i,j,APERTURES)
            only.update(APERTURES)
            if j%240==0:print(i,'encoding through',round(j/FPS,3),flush=True)
        q.stdin.close();assert q.wait()==0
    (HERE/f'apertures-{i}.json').write_text(json.dumps(sorted(only)))
    (HERE/f'lines-{i}.json').write_text(json.dumps(sorted(TEXT_STRINGS),ensure_ascii=False))
    print(i,'section done',a,b,flush=True)
def mock():
    from PIL import Image,ImageDraw
    z=[.44,1.43,2.11,3.10,4.78,5.98,7.35,8.58,9.50,10.46,11.67,13.65,14.92,19.35,30.17,39.05,46.4,52.04,54.45,58.65,63.0,64.2,66.58,82.6]
    for k in range(0,len(z),12):
        u=z[k:k+12]
        im=Image.new('RGB',(960,338*((len(u)+3)//4)),(16,26,33));d=ImageDraw.Draw(im)
        for j,x in enumerate(u):
            q=render(round(x*60))
            a,b=j%4*240,j//4*338
            y=p.cv.resize(q,(240,320),interpolation=p.cv.INTER_AREA)
            im.paste(Image.fromarray(p.cv.cvtColor(y,p.cv.COLOR_BGR2RGB)),(a,b));d.text((a+8,b+322),f'{x:.2f}',fill='white')
        im.save(HERE/f'check-{k//12+1}.jpg',quality=90)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--section',type=int);ap.add_argument('--mock',action='store_true')
    a=ap.parse_args()
    if a.mock:mock()
    if a.section is not None:section(a.section)
