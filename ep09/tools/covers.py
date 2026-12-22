from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,os
p=Path(__file__).resolve().parents[1];cfg=json.loads((p/'covers/layout.json').read_text())
fp=os.environ.get('CJK_BOLD','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc');font=ImageFont.truetype(fp,200,index=2 if fp.endswith('.ttc')else 0)
r={}
for k,c in [('1比1','1080x1080_adapted'),('3比4','1080x1440'),('4比3','1440x1080')]:
 im=Image.open(p/'covers'/({'1比1':'square','3比4':'portrait','4比3':'landscape'}[k]+'-blank.png')).convert('RGB');w,h=im.size;pix=np.array(im,dtype=np.float32)/255
 y,x=np.mgrid[0:h,0:w];top=.48*np.maximum(0,1-y/(h*.40))**1.25*np.maximum(0,1-x/(w*.70));pix=np.minimum(1,pix**.85*1.06);pix=pix*(1-top[:,:,None])+np.array([.028,.038,.047])*top[:,:,None];im=Image.fromarray(np.uint8(np.clip(pix,0,1)*255));r[k]=[]
 for s,b,col in zip(['螺柱检测','模拟异常'],[[i['position'][0],i['position'][1],0,i['position'][1]+i['height']-1] for i in cfg[k]],[(249,246,232),(255,218,109)]):
  a=Image.new('L',(1400,320));ImageDraw.Draw(a).text((4,4),s,font=font,anchor='lt',fill=255);a=a.crop(a.getbbox());H=b[3]-b[1]+1;W=round(a.width*H/a.height);a=a.resize((W,H),Image.Resampling.LANCZOS);assert b[0]+W<w-38;im.paste(col,(b[0],b[1],b[0]+W,b[1]+H),a);r[k].append({'text':s,'position':[b[0],b[1]],'height':H,'width':W,'color':col})
 im.save(p/'covers'/({'1比1':'square','3比4':'portrait','4比3':'landscape'}[k]+'.jpg'),quality=96,subsampling=0)
