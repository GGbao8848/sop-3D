"""EP08 targeted revision: hand-forward posture with unchanged editorial time."""
from pathlib import Path
from functools import lru_cache
import os,sys,json,math,shutil,subprocess as sp
import numpy as np,cv2 as cv
from scipy.io import wavfile
HERE=Path(__file__).resolve().parent
os.chdir(HERE)
import recut
FORMER=HERE.parent/'narrated'
# The full project also works after unpack via these relative paths.
if (HERE/'assets'/'former').is_dir():FORMER=HERE/'assets'/'former'
STABLE=HERE.parent
if (HERE/'scene_source'/'edit.py').is_file():STABLE=HERE/'scene_source'
LABEL='EP08_灯亮不算_正向握姿和新说明_高清审片.mp4'
recut.LABEL=LABEL
VIS=['tease','horizontal','swap','two','one']
def rows():
 return json.loads(Path('timeline.json').read_text())
def read_track(path):
 sr,x=wavfile.read(path);assert sr==48000 and x.ndim==2 and x.shape[1]==2 and x.dtype==np.int16,path
 return x
def retimed_line(r,speed):
 voice=Path('vo_lines')/(r['id']+'.wav')
 assert voice.is_file(),voice
 return recut.tempo(voice,48000,f"highpass=f=68,atempo={speed:.6f},acompressor=threshold=0.16:ratio=1.8:attack=15:release=100")
def revoice():
 old=json.loads((FORMER/'timeline.json').read_text());new=rows()
 changed=set(json.loads(Path('replace_ids.json').read_text()))
 assert [x['start'] for x in old]==[x['start'] for x in new]
 assert [x['end'] for x in old]==[x['end'] for x in new]
 orig=read_track(FORMER/'tracks'/'旁白_临时合成.wav')
 oldmix=read_track(FORMER/'tracks'/'审片混音.wav')
 voice=orig.copy();n=len(voice)
 assert n==new[-1]['end']*800
 # Fit the existing global loudness normalization to unchanged words, then
 # keep each other PCM sample absolutely identical.
 r0=old[0];x0=retimed_line(r0,r0['tempo'])
 y0=orig[r0['voice_pad']:r0['voice_pad']+len(x0),0].astype(np.float32)/32767
 old_gain=.945
 nodes=np.arctanh(np.clip(y0*math.tanh(1.2)/(.82*old_gain),-.98,.98))
 k=float(np.dot(nodes,x0)/np.dot(x0,x0))
 assert .25<k<4,(k,len(x0))
 for r,o in zip(new,old):
  assert r['id']==o['id']
  if r['id'] not in changed:continue
  a,b=r['start']*800,r['end']*800
  lead=r['voice_pad'];room=(b-a-lead-4600)/48000
  sample_rate,w=wavfile.read(Path('vo_lines')/(r['id']+'.wav'))
  tempo=max(1,min(1.165,len(w)/sample_rate/room))
  x=retimed_line(r,tempo)
  assert lead+len(x)+3100<=b-a,(r['id'],lead,len(x),b-a,tempo)
  y=np.tanh(k*x)/math.tanh(1.2)*.82*old_gain
  y=np.rint(np.clip(y,-.99,.99)*32767).astype(np.int16)
  voice[a:b]=0;voice[a+lead:a+lead+len(y)]=y[:,None]
  r.update(tempo=round(tempo,5),voice_length=len(y),voice_s=round(len(y)/48000,5))
  print(r['id'],round(a/48000,3),round(b/48000,3),r['voice_s'],tempo,flush=True)
 mix=np.clip(oldmix.astype(np.int32)+voice.astype(np.int32)-orig.astype(np.int32),-32690,32690).astype(np.int16)
 for r in new:
  if r['id'] not in changed:
   a,b=r['start']*800,r['end']*800
   assert np.array_equal(mix[a:b],oldmix[a:b])
 for name,x in [('旁白_临时合成',voice),('审片混音',mix)]:
  wavfile.write(Path('tracks')/(name+'.wav'),48000,x)
 for name in ('配乐','动作声'):
  dst=Path('tracks')/(name+'.wav')
  if not dst.exists():shutil.copyfile(FORMER/'tracks'/(name+'.wav'),dst)
 Path('timeline.json').write_text(json.dumps(new,ensure_ascii=False,indent=2))
 recut.textdoc(new,0)
 p=Path('EP08_新版口播稿与剪辑要点.md')
 s=p.read_text().replace('下一集的理由**：同一颗螺栓，对一下工具发回来的结果能否与俯拍点位对应。若能稳定对上，再判断这一路红灯是否还需要。','下一集的理由**：换一把工具，先验能否用新模型认准，再验回传结果能否和同一颗螺栓对上。需不需要重训、能不能代替侧拍灯信号，都以上机为准。')
 s=s.replace('两个验证分开讲：','后来发现侧面相机移动后，原本可记录的几颗也漏记。这才是简化双路相机分工的触发点；不把它当成上次那颗偶发漏检的已证实根因。\n\n两个验证分开讲：')
 p.write_text(s)
def oldcut():
 for a in rows():
  if a['id'] not in VIS:
   x=Path('cuts')/(a['id']+'.mp4')
   if not x.exists():shutil.copyfile(FORMER/'cuts'/(a['id']+'.mp4'),x)
def editor():
 sys.path.insert(0,str(STABLE))
 import edit
 os.chdir(HERE)
 src=edit.source
 @lru_cache(24)
 def pose(key,j=0):
  if key in ('wrench','blue','duo','topduo'):
   path=HERE/'concept'/f'{key}-{j:04d}.jpg'
   im=cv.imread(str(path));assert im is not None,path
   return im,{}
  return src(key,j)
 edit.source=pose
 return edit
def frame_cuts(names):
 edit=editor()
 for a in rows():
  if a['id'] not in names:continue
  file=Path('cuts')/(a['id']+'.mp4')
  cmd=recut.FF+['-f','rawvideo','-pix_fmt','bgr24','-s','1080x1440','-r','60','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-g','120','-maxrate','1550k','-bufsize','2200k','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',str(file)]
  child=sp.Popen(cmd,stdin=sp.PIPE)
  count=0
  try:
   for lo,hi in a['sections']:
    for f in range(lo,hi):
     frame=edit.shot(f/60)
     assert frame.shape==(1440,1080,3)
     child.stdin.write(frame.data);count+=1
   for _ in range(a['frames']-a['base_frames']):child.stdin.write(frame.data);count+=1
  finally:child.stdin.close()
  assert child.wait()==0 and count==a['frames'],(count,a['frames'])
  print('replaced',a['id'],count,flush=True)
def geometry():
 from collections import defaultdict
 import statistics
 rec={}
 for name in ('wrench','blue','duo','topduo'):
  totals=[g for f in sorted(Path('concept').glob(f'{name}-*.json')) if name!='topduo' or f.stem.endswith('0069') for g in json.loads(f.read_text())]
  assert len(totals)=={'wrench':70,'blue':70,'duo':140,'topduo':2}[name],(name,len(totals))
  assert all(abs(g['shoulderAngle']-90)<.02 and g['indexTowardSocket']>.99 and g['wristSide'] for g in totals),(name,'hand')
  assert all(g['socketErrorMM']<.05 for g in totals if g['seat']>.9995)
  press=[g['thumbDistanceMM'] for g in totals if g['press']>.70]
  rec[name]={'evaluated_poses':len(totals),'shaft_vs_shoulder_deg':90,'max_seated_offset_mm':max(g['socketErrorMM'] for g in totals if g['seat']>.9995),'thumb_switch_center_distance_peak_press_mm':[min(press),max(press)] if press else None}
  assert not press or max(press)<13,(name,max(press))
 Path('grip_geometry.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2))
 print(rec,flush=True)
if __name__=='__main__':
 phase=sys.argv[1];cv.setNumThreads(1)
 if phase=='audio':revoice();oldcut()
 if phase=='render':frame_cuts(set(sys.argv[2:]) if len(sys.argv)>2 else VIS)
 if phase=='mux':recut.mux(rows())
 if phase=='qa':
  geometry()
  recut.qa(rows())
