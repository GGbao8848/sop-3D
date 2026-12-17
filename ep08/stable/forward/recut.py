"""EP08 narration-locked portrait recut and verified media package."""
from pathlib import Path
from functools import lru_cache
import os,subprocess as sp,json,shlex,sys,math,concurrent.futures as futures,hashlib
import cv2 as cv, numpy as np
from scipy import signal
from scipy.io import wavfile
HERE=Path(__file__).resolve().parent
os.chdir(HERE)
P=HERE.parent
FPS=60;RATE=48000;SPF=RATE//FPS
W,H=1080,1440
THRESH=0.012
LABEL='EP08_灯亮不算_第八集高清重剪_临时旁白审片.mp4'
FF=['ffmpeg','-hide_banner','-loglevel','error','-y']
def source():
 for path in (HERE/'assets'/'stable_review.mp4', *sorted(P.glob('EP08_*画面修订版_1080x1440_60帧.mp4'))):
  if path.is_file():return path
 raise FileNotFoundError('stable source')
def locate_stem(name):
 for path in (HERE/'assets'/('old_'+name+'.wav'), P/(name+'.wav')):
  if path.is_file():return path
 raise FileNotFoundError(name)
def beats():return json.loads(Path('beats.json').read_text())
def frame(x):return round(float(x)*FPS)
def secs(i):return round(i/FPS,5)
def stamp(t):
 h, r=divmod(round(t*1000),3600000);m,r=divmod(r,60000);s,i=divmod(r,1000)
 return f'{h:02d}:{m:02d}:{s:02d},{i:03d}'
def timecode(t):
 m,s=divmod(t,60);return f'{int(m):02}:{s:05.2f}'
def tempo(path,rate,ffilter):
 cmd=FF+['-i',str(path),'-ac','1','-ar',str(rate),'-af',ffilter,'-f','f32le','-']
 return np.frombuffer(sp.check_output(cmd),np.float32).copy()
def writewav(path,data):
 wavfile.write(path,RATE,np.round(np.clip(data,-.9999,.9999)*32767).astype(np.int16))
def textdoc(cues,delay):
 s=['# 第八集｜灯亮了，这回偏偏不算','',
    '配音审片版使用云端离线普通话临时旁白，不是创作者本人录音，也不作为发布版。可录本人原声替换。','',
    '## 这集想让人看见什么','',
    '- **保留**：开头的反差、连续的原工位动作、两轮 Codex 交流和推理机上的可见结果。继续用高清画面，不用大标题压画面。',
    '- **改掉**：以前先铺摄像机、后给证据。这一回 4 秒内先给“不记”，接着马上给补测、蓝圈前进和重测转绿。',
    '- **新看点**：把“灯亮却没记”的两种情况放一起：以前是漏记，这次是按顺序正确拦住。开头的一、三、二、三是程序规则演示，不是现场验收结论。',
    '- **下一集的理由**：同一颗螺栓，对一下工具发回来的结果能否与俯拍点位对应。若能稳定对上，再判断这一路红灯是否还需要。','',
    '## 录音稿','']
 by=['skip','last','guide','tease','ask','horizontal','one']
 for r in cues:
  s.append(('' if r['id'] not in by else '\n')+r['vo'])
 s+=['','## 口播与画面对照','', '|时点|口播|画面任务|','|---|---|---|']
 for r in cues:
  s.append(f"|{timecode(secs(r['start']))}|{r['vo']}|{r['goal']}|")
 s+=['','两个验证分开讲：同一批录像的 288.4 → 175.4 秒是简化版离线复跑；“跳第三颗不推进”是按序规则的演示。它们都不证明现场那颗不再漏记，也不代表自动回传扭矩、换件扩展或多人模式已验证。','']
 Path('EP08_新版口播稿与剪辑要点.md').write_text('\n'.join(s),encoding='utf8')
 lines=[]
 for r in cues:
  a=(r['start']*SPF+r['voice_pad'])/RATE
  b=a+r['voice_length']/RATE
  tokens=list(r['vo'])
  parts=[];punc='。？！；，、'
  while len(tokens)>20:
   ims=[i+1 for i,c in enumerate(tokens[:21]) if i>=6 and c in punc]
   k=max(ims) if ims else 18
   parts.append(''.join(tokens[:k]));tokens=tokens[k:]
  if tokens:parts.append(''.join(tokens))
  for token in parts:
   end=a+len(token)/len(r['vo'])*r['voice_length']/RATE
   lines.append(f'{len(lines)+1}\n{stamp(a)} --> {stamp(end)}\n{token.rstrip("，。；")}\n');a=end
 Path('EP08_临时旁白_可编辑字幕.srt').write_text('\n'.join(lines),encoding='utf8')
def audio():
 out=Path('tracks');out.mkdir(exist_ok=True)
 prepared=[]
 cursor=0
 for row in beats():
  a=dict(row)
  ss=[[frame(x),frame(y)] for x,y in row['src']]
  assert all(u<v and u>=0 and v<=5580 for u,v in ss)
  body=sum(v-u for u,v in ss)
  av=Path('vo_lines')/(row['id']+'.wav')
  sample_rate,x=wavfile.read(av)
  raw=len(x)/sample_rate;lead=row['lead'];stop=.09 if row['id'] not in ('skip','repeat','out') else .14
  available=body/FPS-lead-stop
  # Keep natural pace first. Only small per-sentence speed changes, then
  # extend the shot from its stable last frame if a long line needs air.
  speed=max(1.0,min(1.115,raw/max(.4,available)))
  x=tempo(av,RATE,f"highpass=f=68,atempo={speed:.6f},acompressor=threshold=0.16:ratio=1.8:attack=15:release=100")
  dur=max(body,math.ceil((lead+len(x)/RATE+stop)*FPS))
  if row['id'] in ('skip','reject'):
   assert dur<=body+2,(row['id'],raw,speed,dur)
  a.update(sections=ss,base_frames=body,frames=dur,start=cursor,end=cursor+dur,voice_pad=round(lead*RATE),voice_length=len(x),tempo=round(speed,5),voice_s=round(len(x)/RATE,4))
  cursor+=dur
  prepared.append((a,x))
  print(row['id'],body,dur,round(len(x)/RATE,2),round(speed,4),flush=True)
 n=cursor*SPF
 vo=np.zeros(n,np.float32)
 cutsfx=np.zeros((n,2),np.float32)
 bed_s,bed=wavfile.read(locate_stem('music')); fx_s,fx=wavfile.read(locate_stem('fx'))
 assert bed_s==fx_s==RATE
 bed=bed.astype(np.float32)/32768
 bed=np.tile(bed,(math.ceil(n/len(bed)),1))[:n].copy()
 fx=fx.astype(np.float32)/32768
 for a,x in prepared:
  pa=a['start']*SPF+a['voice_pad']
  vo[pa:pa+len(x)]=x
  p=a['start']*SPF
  if a['id']=='tease':
   # Delay the deliberate press accent until the socket seats. The
   # borrowed motion is conceptual; no fake production beep inserted.
   fx_off=round(.13*RATE)
  else:fx_off=0
  for u,v in a['sections']:
   part=fx[u*SPF:v*SPF].copy();g=round(RATE*.018)
   part[:g]*=np.linspace(0,1,g)[:,None];part[-g:]*=np.linspace(1,0,g)[:,None]
   cutsfx[p:p+len(part)]+=part
   p+=len(part)
 def rms(x):return float(np.sqrt(np.mean(x.astype(np.float64)**2)))
 voiced=vo[np.abs(vo)>.003]
 assert len(voiced)>n*.38, len(voiced)/n
 vo=vo*(.112/max(.001,rms(voiced)))
 vo=np.tanh(vo*1.2)/np.tanh(1.2)*.82
 env=signal.sosfilt(signal.butter(1,3.5,fs=RATE,output='sos'),np.minimum(1,np.abs(vo)*7))
 atten=np.clip(1-.50*env,.52,1)
 bed*=atten[:,None]*.47
 cutsfx*=.45
 l=round(1.2*RATE)
 for a in (vo,bed,cutsfx):
  r=np.linspace(1,0,l)
  # Do not lower the narration's last words; only the bed fades with picture.
  if a is not vo: a[-l:]*=r[:,None]
 v2=np.column_stack([vo,vo])
 mix=(v2+bed+cutsfx).astype(np.float32)
 cmd=FF+['-f','f32le','-ar','48000','-ac','2','-i','-','-af','loudnorm=I=-16.5:LRA=10:TP=-1.5:print_format=json','-f','null','-']
 st=sp.run(cmd,input=mix.tobytes(),stdout=sp.PIPE,stderr=sp.PIPE,check=True).stderr.decode()
 # loglevel=error can suppress statistics; measure with info.
 if '"input_i"' not in st:
  cmd[3]='info'
  st=sp.run(cmd,input=mix.tobytes(),stdout=sp.PIPE,stderr=sp.PIPE,check=True).stderr.decode()
 j=json.loads(st[st.rfind('{'):st.rfind('}')+1])
 assert math.isfinite(float(j['input_i'])),j
 g=min(10**((-16.5-float(j['input_i']))/20),.815/max(.001,abs(mix).max()))
 writewav(out/'旁白_临时合成.wav',v2*g)
 writewav(out/'配乐.wav',bed*g)
 writewav(out/'动作声.wav',cutsfx*g)
 writewav(out/'审片混音.wav',mix*g)
 timeline=[a for a,_ in prepared]
 Path('timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2),encoding='utf8')
 textdoc(timeline,0)
 print('runtime',cursor,cursor/FPS,'gain',round(g,3),'original loudness',j['input_i'],flush=True)
def render(a):
 cv.setNumThreads(1)
 src=source()
 out=Path('cuts');out.mkdir(exist_ok=True)
 s=out/(a['id']+'.mp4')
 cap=cv.VideoCapture(str(src));assert cap.isOpened()
 cmd=FF+['-f','rawvideo','-pix_fmt','bgr24','-s','1080x1440','-framerate','60','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-g','120','-maxrate','1550k','-bufsize','2200k','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',str(s)]
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 last=None
 try:
  for u,v in a['sections']:
   cap.set(cv.CAP_PROP_POS_FRAMES,u)
   for n in range(u,v):
    good,last=cap.read()
    assert good and last.shape==(H,W,3),(a['id'],u,n)
    proc.stdin.write(last.data)
  for _ in range(a['frames']-a['base_frames']):
   proc.stdin.write(last.data)
 finally:
  cap.release()
  proc.stdin.close()
 if proc.wait()!=0:raise RuntimeError(a['id'])
 print(a['id'],a['frames'],flush=True)
def mux(timeline):
 Path('concat.txt').write_text('\n'.join(f"file 'cuts/{a['id']}.mp4'" for a in timeline)+'\n',encoding='utf8')
 sp.run(FF+['-f','concat','-safe','0','-i','concat.txt','-i','tracks/审片混音.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','170k','-movflags','+faststart','-metadata','comment=Private review. Mandarin placeholder synthetic VO, not creator recording.',LABEL],check=True)
def qa(timeline):
 report=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-print_format','json',LABEL]))
 v,a=report['streams'];d=timeline[-1]['end']/60
 assert v['width']==W and v['height']==H and v['avg_frame_rate']=='60/1' and int(v['nb_frames'])==timeline[-1]['end']
 assert a['channels']==2 and a['sample_rate']=='48000' and abs(float(a['duration'])-d)<.045
 sp.run(FF+['-xerror','-threads','2','-i',LABEL,'-f','null','-'],check=True)
 cmd=['ffmpeg','-hide_banner','-nostdin','-i',LABEL,'-af','loudnorm=I=-16.5:LRA=10:TP=-1.5:print_format=json','-vn','-f','null','-']
 stats=sp.run(cmd,stdout=sp.PIPE,stderr=sp.PIPE,check=True).stderr.decode()
 j=json.loads(stats[stats.rfind('{'):stats.rfind('}')+1])
 assert -18.0<float(j['input_i'])<-15.2 and float(j['input_tp'])<-.65,(j,report)
 for cue in timeline:
  e=cue['voice_length']+cue['voice_pad']
  assert e<=cue['frames']*SPF-SPF and cue['voice_s']>.2
 frames=[20,83,164,226,312,373,438,510]
 for r in timeline[3:]:
  frames.extend([r['start']+round((r['end']-r['start'])*f) for f in (.37,.8)])
 cv.setNumThreads(1); cap=cv.VideoCapture(LABEL); assert cap.isOpened()
 for h in range(0,len(frames),18):
  sheet=np.zeros((360*3,270*6,3),np.uint8)
  for i,jf in enumerate(frames[h:h+18]):
   cap.set(cv.CAP_PROP_POS_FRAMES,jf);ok,img=cap.read();assert ok
   assert np.mean(img[20:1420,8:1072])>2.8,('unexpected blank',jf)
   ri,bi=divmod(i,6);part=cv.resize(img,(270,360),interpolation=cv.INTER_AREA)
   cv.putText(part,timecode(secs(jf)),(12,345),cv.FONT_HERSHEY_SIMPLEX,.53,(235,240,245),1,cv.LINE_AA)
   sheet[360*ri:360*(ri+1),270*bi:270*(bi+1)]=part
  cv.imwrite(f'qa-{h//18}.jpg',sheet)
 cap.release()
 data={'duration_s':d,'size_bytes':int(report['format']['size']),'width':v['width'],'height':v['height'],'fps':v['avg_frame_rate'],'frames':v['nb_frames'],'audio_rate':a['sample_rate'] if isinstance(a,dict) else '48000','loudness':j,'review_note':'neutral Mandarin synthetic, not user voice'}
 Path('qa.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
 print(data,flush=True)
if __name__=='__main__':
 phase=sys.argv[1:]
 if 'audio' in phase:audio()
 if 'render' in phase:
  timeline=json.loads(Path('timeline.json').read_text())
  cv.setNumThreads(1)
  with futures.ProcessPoolExecutor(max_workers=4) as pool:list(pool.map(render,timeline))
 if 'mux' in phase:mux(json.loads(Path('timeline.json').read_text()))
 if 'qa' in phase:qa(json.loads(Path('timeline.json').read_text()))
