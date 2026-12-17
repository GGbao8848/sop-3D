"""Editorial test only: map native Blender renders into EP08 picture apertures."""
import argparse
from pathlib import Path
from PIL import Image, ImageOps
q=argparse.ArgumentParser()
q.add_argument('--renders',default='renders')
q.add_argument('--output',default='layout_test')
s=q.parse_args()
r=Path(s.renders);o=Path(s.output);o.mkdir(exist_ok=True,parents=True)
bg=(15,23,31);topbg=(14,21,29)
def canvas():
    im=Image.new('RGB',(1080,1440),bg)
    im.paste(topbg,(0,0,1080,112))
    return im
def native(name,dimensions):
    im=Image.open(r/(name+'.png')).convert('RGB')
    assert abs(im.width/im.height-dimensions[0]/dimensions[1]) < .02, (name, im.size)
    return im
hero=ImageOps.fit(native('hero',(1080,1440)),(1080,1022),Image.Resampling.LANCZOS,centering=(.5,.5))
im=canvas();im.paste(hero,(0,126));im.save(o/'ep08_single.png')
im=canvas()
for name,y in [('overhead',116),('side',612)]:
    part=native(name,(1080,460)).resize((1080,460),Image.Resampling.LANCZOS)
    im.paste(part,(0,y))
im.save(o/'ep08_equal_evidence.png')
print('Safe apertures: width 1080 native, equal 460px panes, subtitle safe below y=1227')
