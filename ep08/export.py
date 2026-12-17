"""Fast export from the approved soundless cuts and separate synthesized accompaniment; no voice is supplied."""
from pathlib import Path
import argparse,json,subprocess as sp
P=Path(__file__).resolve().parent/'stable/forward/expanded/original_cut'
p=argparse.ArgumentParser()
p.add_argument('--name',default='EP08_第八集_公开画面复现.mp4')
p.add_argument('--no-audio',action='store_true')
p.add_argument('--voice',help='Optional user-provided audio already aligned to this timeline; never included here.')
q=p.parse_args()
rows=json.loads((P/'timeline_original.json').read_text(encoding='utf-8'))
target=P/q.name
ls=P/'concat.txt'
ls.write_text('\n'.join("file '"+a['media']+"'" for a in rows)+'\n',encoding='utf-8')
cmd=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(ls)]
if q.no_audio:cmd+=['-map','0:v','-c:v','copy','-an']
else:
    cmd+=['-i','tracks/02_配乐.wav','-i','tracks/03_动作音.wav']
    if q.voice:
        cmd+=['-i',str(Path(q.voice).resolve()),'-filter_complex','[3:a]aformat=sample_rates=48000:channel_layouts=stereo,apad[vo];[1:a][2:a][vo]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.88:latency=1[a]']
    else:cmd+=['-filter_complex','[1:a][2:a]amix=inputs=2:duration=shortest:normalize=0[a]']
    cmd+=['-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','144k']
cmd+=['-movflags','+faststart',str(target)]
sp.run(cmd,cwd=P,check=True)
s=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(target)]))['streams']
v=s[0]
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1080,1440,'60/1',rows[-1]['end_frame'])
print(target.name,v['nb_frames'],'frames')
