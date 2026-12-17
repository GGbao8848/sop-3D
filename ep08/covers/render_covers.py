"""EP08 cover made with the verified published EP07 cover renderer."""
from pathlib import Path
import argparse,ast,hashlib,json,os,sys
import cv2 as cv
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
HERE=Path(__file__).resolve().parent
WROOT=HERE.parent.parent
# For production source comparisons, import only the EP07 design function. No rerender
# or modification of EP07 outputs. Compose a new graphic using the existing layout.
SOURCE=HERE/'ep07_published_template.py'
root=ast.parse(SOURCE.read_text(encoding='utf8'))
f=next(n for n in root.body if isinstance(n,ast.FunctionDef) and n.name=='design')
original=ast.get_source_segment(SOURCE.read_text(encoding='utf8'),f)
import numpy as np
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
color=(255,249,236)
yellow=(255,219,113)
def render_source(frame,zoom,center,callout):
    rr=HERE.parent/'stable'; sys.path.insert(0,str(rr))
    import edit
    os.chdir(HERE)
    src,meta=edit.source(frame[0],frame[1])
    assert meta['led'] and src.shape==(1080,1080,3)
    shot,at=edit.crop(src,*center,zoom,1080)
    if callout:
        x,y=at(meta['lamp']);edit.ticks(shot,x,y,77,(115,171,255),24,6)
    return Image.fromarray(cv.cvtColor(shot,cv.COLOR_BGR2RGB)),at(meta['lamp'])
def prep(im,line1,line2A,line2B):
    s=original.replace("'Codex'",repr(line1)).replace("'顺着网线干活'",repr(line2A+line2B)).replace("'顺着网线'",repr(line2A)).replace("'干活'",repr(line2B))
    def layout(n):
        a=ast.parse(n)
        for q in ast.walk(a):
            if hasattr(q,'lineno'):
                for z in ('lineno','col_offset','end_lineno','end_col_offset'):
                    if hasattr(q,z):delattr(q,z)
        return a
    # Ensure the expected 5 literal occurrences are the only edits to the template.
    assert s!=original and s.count(repr(line1))==1 and s.count(repr(line2A))==2
    ns={'np':np,'Image':Image,'ImageDraw':ImageDraw,'ImageFont':ImageFont,'font':font,'color':color,'yellow':yellow,'im':im}
    exec(compile(s,str(SOURCE),'exec'),ns)
    return ns['design']
@lru_cache(2)
def original_refs():
    return [Image.open(f).convert('RGB') for f in sorted((HERE/'references').glob('*.jpg'))]
choices=[
 ('tight',('replaySide',39),2.27,(618,510),False),
 ('target',('replaySide',39),2.45,(606,507),True),
 ('cinema',('replaySide',39),2.00,(578,507),False),
 ('thick',('replaySide',35),2.65,(642,528),False),
]
def checks(p,w,h,portrait,point):
    f1=(91 if portrait else 94);f2=(139 if portrait else 153)
    x,y1,y2=((77,118,249) if portrait else (92,71,188))
    scale=1.08 if portrait else w/1080
    xclip=(round(1080*scale)-w)//2
    offset=307 if portrait else 74
    LED=(round(point[0]*scale-xclip),round(point[1]*scale+offset))
    assert 0<=LED[0]<w and 0<=LED[1]<h,(p,LED)
    a=np.asarray(Image.open(p))
    assert tuple(a.shape)==(h,w,3)
    assert ImageDraw.Draw(Image.open(p)).textbbox((x,y2),'不算！',font=ImageFont.truetype(font,f2,index=2),anchor='lt')[2]<w-50
    return dict(p=p.name,dimensions=[w,h],top_anchors=[[x,y1],[x,y2]],font_sizes=[f1,f2],font='Noto Sans CJK Bold (SC)',stage_lamp_px=LED)
def run(final=None):
    source=choices if not final else [t for t in choices if t[0]==final]
    out=[]
    for key,f,z,c,marks in source:
        base,xy=render_source(f,z,c,marks)
        design=prep(base,'灯亮了，','不算','！')
        for w,h,portrait,name in [(1440,1080,False,'横版4比3'),(1080,1440,True,'竖版3比4')]:
            dest=HERE/(f'EP08_灯亮了不算_{name}.jpg' if final else f'{key}_{name}.jpg')
            art=design(w,h,portrait)
            art.save(dest,quality=96,subsampling=0,optimize=True)
            out.append(checks(dest,w,h,portrait,xy))
            print(out[-1],flush=True)
    if not final:
        paths=sorted([f for f in HERE.glob('*.jpg') if any(f.name.startswith(a[0]) for a in source)])
        s=Image.new('RGB',(250*5,355*2),(38,45,51));d=ImageDraw.Draw(s)
        for i,f in enumerate([*sorted((HERE/'references').glob('*.jpg')), *paths]):
            im=Image.open(f);im.thumbnail((236,315));a,b=divmod(i,2);y=b*355+22;x=a*250+7
            s.paste(im,(x,y));d.text((x,y-16),('Published EP07' if i<2 else f.stem.split('_')[0]),fill='white')
        s.save(HERE/'qa-ref-and-variants.jpg',quality=95)
    else:
        (HERE/'verification.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
run(sys.argv[1] if len(sys.argv)>1 else 'thick')
