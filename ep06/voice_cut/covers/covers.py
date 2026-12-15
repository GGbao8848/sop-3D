"""Rebuild the native 4:3 and 3:4 EP06 cover pair from Three.js render plates."""
from PIL import Image, ImageDraw, ImageFont
import os
os.makedirs('export',exist_ok=True)
N=os.environ.get('NOTO_DIR','/usr/share/fonts/opentype/noto')+'/NotoSansCJK-Bold.ttc'
I=os.environ.get('COVER_INTER','/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf')
def inter(s):
 try:return ImageFont.truetype(I,s)
 except OSError:return ImageFont.truetype(N,s,index=2)
for name,fn,origin,sz in [('coverH','EP06_封面_4比3_结果版.jpg',(72,179),95),('coverV','EP06_封面_3比4_结果版.jpg',(87,218),87)]:
 im=Image.open('rush/'+name+'.jpg').convert('RGB')
 # Neutral upper matte, fading through the workpiece. Keep the indicator/arm intact.
 grad=Image.new('L',(1,im.height));b=im.height*.38
 grad.putdata([int(198*max(0,min(1,(b-y)/(im.height*.123)))) for y in range(im.height)])
 grad=grad.resize(im.size);im.paste((10,21,31),(0,0,im.width,im.height),grad)
 draw=ImageDraw.Draw(im); x,y=origin
 for token,color,f in [('我带 ','#f5fbfb',ImageFont.truetype(N,sz,index=2)),('GPT‑6.3','#90f1df',inter(int(sz*1.09))),(' 进车间','#f5fbfb',ImageFont.truetype(N,sz,index=2))]:
  draw.text((x,y),token,font=f,fill=color,anchor='ls',stroke_width=1,stroke_fill='#10232d');x+=draw.textlength(token,font=f)+1
 draw.text((origin[0],y+int(sz*1.18)),'它直接把活儿干完了',font=ImageFont.truetype(N,int(sz*.825),index=2),fill='#f5fbfb',anchor='ls',stroke_width=1,stroke_fill='#10232d')
 im.save('export/'+fn,quality=96,subsampling=0)
if os.path.exists('rush/all_top000.jpg'):
 for name,label,top,bottom in [('all_top000','俯视',.296,.713),('all_angle000','斜俯',.296,.738)]:
  im=Image.open('rush/'+name+'.jpg').convert('RGB'); w=im.width; h=im.height
  im=im.crop((0,round(h*top),w,round(h*bottom)))
  im.save(f'export/EP06_20颗_{label}.jpg',quality=95,subsampling=0)
