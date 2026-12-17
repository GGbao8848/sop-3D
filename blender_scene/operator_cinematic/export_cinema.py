"""Exact-cadence JPEG sequence -> full HD H.264 with optional original foley."""
import argparse, math, json, subprocess as sp, wave, struct, random
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--frames',required=True);p.add_argument('--output',required=True)
p.add_argument('--fps',type=int,choices=(24,30,60),default=24);p.add_argument('--silent',action='store_true');p.add_argument('--foley')
q=p.parse_args();d=Path(q.frames).resolve();out=Path(q.output).resolve()
n=round(408/60*q.fps);duration=n/q.fps
fs=[d/f'c{i:04d}.jpg' for i in range(1,n+1)]
assert all(a.exists() and a.stat().st_size>2048 and a.read_bytes()[-2:]==b'\xff\xd9' for a in fs),'Missing/truncated original Blender frame; refusing to repeat or interpolate'
def run(*a):return sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*a],check=True)
def foley(output):
 rate=48000;N=round(duration*rate);snd=[[0.,0.] for i in range(N)]
 rng=random.Random(195468)
 def add(at,d,pan,fn):
  i0=round(at*rate)
  for i in range(min(round(d*rate),N-i0)):
   x=fn(i/rate);snd[i0+i][0]+=x*(.85-pan*.22);snd[i0+i][1]+=x*(.85+pan*.22)
 def env(t,a,d):return min(1,t/a)*math.exp(-t/d)
 def noise():return rng.random()*2-1
 for t,amp,pan in [(.416,.067,-.42),(.905,.053,-.26),(1.281,.064,-.12),(1.736,.050,-.01),(2.024,.044,.08)]:
  add(t,.19,pan,lambda x,amp=amp:amp*env(x,.008,.045)*(.81*math.sin(math.tau*(84*x-123*x*x))+.19*noise()))
 add(3.183,.18,.12,lambda x:.020*env(x,.011,.046)*(.67*math.sin(math.tau*(403*x-438*x*x))+.33*noise()))
 for t,amp,hz in [(4.802,.069,755),(5.071,.029,1002),(6.034,.016,410)]:
  add(t,.16,.17,lambda x,amp=amp,hz=hz:amp*env(x,.002,.028)*(.75*math.sin(math.tau*hz*x)+.25*noise()))
 add(5.083,.224,.16,lambda t:.023*min(1,t/.028,max(0,(.224-t)/.071))*(math.sin(math.tau*(156*t+205*t*t))+.35*math.sin(math.tau*(314*t+365*t*t))+.11*noise()))
 with wave.open(str(output),'wb') as a:
  a.setnchannels(2);a.setsampwidth(2);a.setframerate(rate)
  a.writeframes(b''.join(struct.pack('<hh',int(max(-1,min(1,x))*32750),int(max(-1,min(1,y))*32750)) for x,y in snd))
base=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','4','-f','image2pipe','-framerate',str(q.fps),'-vcodec','mjpeg','-i','pipe:0']
if not q.silent:
 z=Path(q.foley).resolve() if q.foley else out.with_name('action_original_foley.wav')
 foley(z);base+=['-i',str(z),'-c:a','aac','-b:a','128k']
base+=['-map','0:v:0']+([] if q.silent else ['-map','1:a:0'])+['-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','4','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
with sp.Popen(base,stdin=sp.PIPE) as io:
 for a in fs:io.stdin.write(a.read_bytes())
 io.stdin.close()
 assert io.wait()==0
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]));v=meta['streams'][0]
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1080,1440,f'{q.fps}/1',n)
assert abs(float(v['duration'])-duration)<1/q.fps
run('-xerror','-i',str(out),'-f','null','-')
print('CINEMA_MASTER_VALID',out.name,(1080,1440),q.fps,n,round(duration,3),out.stat().st_size)
