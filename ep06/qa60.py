"""Verify the whole video and independent source-frame identity, not just stream metadata."""
from pathlib import Path
from collections import Counter
from fractions import Fraction
import hashlib,json,subprocess,sys
plan=json.load(open('capture-plan.json'))
info=[]
for shot in plan:
 k=shot['id'];n=shot['n'];unique=set()
 for i in range(n):
  stem=Path(f'rush/{k}-{i:04}')
  path=stem.with_suffix('.jpg');p=stem.with_suffix('.json')
  b=path.read_bytes();data=json.loads(p.read_text());stamp=shot['t0']+i/60
  assert abs(stamp-data['t'])<1e-8 and data['viewTime']==shot['camera'],(k,i,data)
  hh=hashlib.sha256(b).hexdigest();unique.add(hh)
  info.append({'shot':k,'ordinal':i,'webgl_time':round(stamp,9),'approved_camera_time':shot['camera'],'sha256':hh})
 print(k,n,'captured at individual requested times;',len(unique),'unique JPEGs')
json.dump(info,open('source-frame-manifest.json','w'),ensure_ascii=False,indent=1)
f=sys.argv[1]
subprocess.run(['ffmpeg','-v','error','-i',f,'-f','null','-'],check=True)
data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_streams','-show_entries','frame=pts:stream=codec_name,width,height,avg_frame_rate,r_frame_rate,duration,time_base','-of','json',f]))
s=data['streams'][0];ts=[x['pts'] for x in data['frames']]
steps=Counter((b-a)*Fraction(s['time_base']) for a,b in zip(ts,ts[1:]))
assert (s['width'],s['height'],len(ts),Fraction(s['duration']))==(1080,1080,8640,144) and steps=={Fraction(1,60):8639},(s,steps)
print(f,len(ts),s,steps,Path(f).stat().st_size,'bytes')
