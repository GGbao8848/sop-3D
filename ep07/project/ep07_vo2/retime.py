"""Align the approved complete visual sequence to the isolated second original take."""
from pathlib import Path
from bisect import bisect_right
import argparse,functools,json,re,subprocess as sp,sys,math
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'ep07_vo'))
import cut_vo as base
base.subs=lambda im,t:None
p=base.p
cfg=json.loads((D/'voice-timing.json').read_text())
clips=cfg['clips']
c={q['id']:q['timeline'] for q in clips}
FPS=60
FRAMES=math.ceil((cfg['duration']+.36)*FPS)
DUR=FRAMES/FPS
A=lambda k:c[k][0]; B=lambda k:c[k][1]
M=lambda k,z:A(k)+(B(k)-A(k))*z
# Old time → current time, anchored to new phrases instead of respeeding the MP4.
# Additional gesture hinges keep the hand peeling the clamp open and two hands
# lifting the part at their native speed. Healthy pauses at true beat boundaries.
H=[
    [0,0],[2.43,A('hook1b')],[3.83,M('hook1b',.43)],[5.25,A('hook2')],
    [6.92,M('hook2',.51)],[8.72,A('line1a')],[11.20,A('line1b')],[13.44,A('line2p')],
    [16.10,A('line2b')-.09],[18.05,A('line2c')-.02],[19.45,A('ssh')],
    [21.0,M('ssh',.46)],[22.70,A('ask')-.28],[25.30,A('ask')+.97],[27.65,A('report')+.22],
    [30.65,A('side')],[33.6,A('pixels')],[36.4,A('old_a')],[42.12,A('old_c')],
    [45.18,A('old_e')-.28],[46.95,A('change')-.07],[47.95,A('change')+.86],[49.42,A('small')],
    [52.05,A('scale')],[55.48,A('context')],[58.00,A('reflect')],
    [60.32,A('replay')-.28],[61.58,M('replay',.46)],[62.66,A('before1')],
    [65.55,A('after')-.58],[66.84,A('after')+.52],[68.90,A('files')],
    [70.90,M('files',.48)],[72.10,M('files',.72)],[73.56,A('start')],
    [75.55,M('start',.55)],[77.38,A('clamp_a')-.04],[78.197,A('clamp_a')+.777],[79.43,A('clamp_b')+.396],
    [81.72,A('newpiece')-.03],[84.30,A('sum1')-.02],[87.0,M('sum1',.56)],[89.50,A('sum2')+.16],
    [91.08,A('pending_a')-.018],[93.40,A('pending_c')],[97.00,A('next1a')],[99.35,A('next2')],
    [101.30,A('next3')],[104.30,A('end')],[107.65,DUR]]
H=np.asarray(H)
assert np.all(np.diff(H,axis=0)>0),H
mapped=lambda t:float(np.interp(t,H[:,0],H[:,1]))
reference=lambda t:float(np.interp(t,H[:,1],H[:,0]))
CUTS=[0]+[round(mapped(t)*60)/60 for t in base.CUTS[1:-1]]+[DUR]
BEATS=[round(mapped(t)*60)/60 for t in base.BEATS[:-1]]
DIALOGUE_WAIT=[(base.SILENT_TEXT[i][0],base.SILENT_TEXT[i][1]) for i in range(len(base.SILENT_TEXT))]
def cue_table():
 result=[]
 skip={'line2a','line2c','sum3','next1b'}
 for o in clips:
  id=o['id']
  if id in skip:continue
  a,b=o['timeline'];t=o['text'].strip('。！？')
  if id=='line2p':b=B('line2a');t='发现有几颗螺栓，我明明测了'
  if id=='line2b':b=B('line2c');t='灯也亮了，系统就是没记上'
  if id=='sum2':b=B('sum3');t='再拿同一批录像验结果'
  if id=='next1a':b=B('next1b');t='下一期我就盯着这一颗'
  if id=='old_a':t='旧规则要求每帧都得有，足够多的红色像素'
  if id=='files':t='最后我让 Codex 直接把新版文件，推到了推理机上'
  if id=='start':t='这套程序不用每换一个产品，就点一次开始'
  if id=='pixels':t='红灯在画面里，只占很少的几个像素'
  if len(t)>18:
   parts=[x for x in re.split('[。！？；，]',t) if len(x)>0]
  else:parts=[t.rstrip('，')]
  denom=sum(max(1,len(re.sub(r'[A-Za-z]{2,}','字数',x))) for x in parts)
  now=a
  for part in parts:
   q=(b-a)*max(1,len(re.sub(r'[A-Za-z]{2,}','字数',part)))/denom
   result.append((now,now+q+.052,part));now+=q
 return result
SUBS=cue_table()
SUB_START=[t[0] for t in SUBS]
def draw(im,t,t_old):
 if any(a<=t_old<b for a,b in DIALOGUE_WAIT):return
 i=bisect_right(SUB_START,t)-1
 if i<0:return
 a,b,s=SUBS[i]
 if not a<=t<=b:return
 p.text(im,s,270,645,min(24,max(20,505/max(1,len(s)))),base.WHITE)
def render(i):
 t=i/FPS;old=reference(t)
 j=min(round(base.DUR*FPS)-1,max(0,round(old*FPS)))
 im=base.render(j)
 draw(im,t,old)
 return im
def section(i):
 a,b=CUTS[i:i+2]
 keys=','.join(f'{q-a:.6f}' for q in BEATS if a<=q<b)
 ff=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-framerate','60','-video_size','1080x1440','-pixel_format','bgr24','-i','pipe:0',
     '-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16',
     '-maxrate','1660k','-bufsize','1890k','-color_trc','bt709','-color_primaries','bt709','-colorspace','bt709','-force_key_frames',keys,
     '-movflags','+faststart',str(D/f'pickup-s{i}.mp4')]
 with sp.Popen(ff,stdin=sp.PIPE) as q:
  for j in range(round(a*FPS),round(b*FPS)):
   q.stdin.write(render(j).tobytes())
   if j%240==0:print(i,'encoded through',j/FPS,flush=True)
  q.stdin.close();assert q.wait()==0
 print(i,'section done',a,b,flush=True)
def exports():
 def fmt(x):
  ms=round(x*1000);x,ms=divmod(ms,1000);x,s=divmod(x,60);h,m=divmod(x,60)
  return f'{h:02}:{m:02}:{s:02},{ms:03}'
 (D/'EP07_重录版_完整字幕.srt').write_text('\n'.join(f'{n}\n{fmt(a)} --> {fmt(b)}\n{s}\n' for n,(a,b,s) in enumerate(SUBS,1)))
 (D/'画面对齐_重录版.json').write_text(json.dumps({'priorSource':'ep07_vo/cut_vo.py','frames':FRAMES,'res':(1080,1440),'duration':DUR,'cuts':CUTS,
   'fromOldToNewInSeconds':H.tolist()},ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
 q=argparse.ArgumentParser();q.add_argument('--section',type=int);q.add_argument('--subs',action='store_true');z=q.parse_args()
 if z.subs:exports()
 if z.section is not None:section(z.section)
