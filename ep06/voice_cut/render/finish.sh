#!/bin/bash
set -euo pipefail
for i in $(seq -w 0 23);do echo "file seq-$i.mp4";done >work/concat.txt
out=EP06_小宋原声版_1080p60.mp4
ffmpeg -v error -y -f concat -safe 0 -i work/concat.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 144k -movflags +faststart -map_metadata -1 "$out"
ffmpeg -v error -xerror -i "$out" -f null -
stat -c %s "$out"
sha256sum "$out"
python - "$out" <<'PY'
import sys,subprocess as sp,json,fractions
f=sys.argv[1]
i=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,avg_frame_rate,time_base,width,height,r_frame_rate,sample_rate,duration,nb_frames,channels','-of','json',f]))['streams']
print(i)
v,a=i
assert v['width']==v['height']==1080 and int(v['nb_frames'])==8640 and v['r_frame_rate']=='60/1' and float(v['duration'])==144.
assert a['codec_name']=='aac' and int(a['channels'])==2 and abs(float(a['duration'])-144)<.02
pts=sorted(map(int,sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts','-of','csv=p=0',f]).split()))
st=fractions.Fraction(v['time_base'])
assert len(pts)==8640 and all(st*p==fractions.Fraction(j,60) for j,p in enumerate(pts))
print('60 fps: all timestamps stable, exact 144 s.')
PY
