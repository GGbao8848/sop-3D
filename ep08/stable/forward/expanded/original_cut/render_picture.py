"""EP08 edit derived only from the approved original recording and native scene."""
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import hashlib, json, math, os, sys, subprocess as sp
import numpy as np
from scipy import signal
from scipy.io import wavfile
P=Path(__file__).resolve().parent
E=P.parent
os.chdir(P)
SR=48000; F=60
M='EP08_第八集_公开画面复现.mp4'
TRACKS=['01_小宋原声剪辑','02_配乐','03_动作音','04_平衡混音']
def write(path,o):Path(path).write_text(json.dumps(o,indent=2,ensure_ascii=False),encoding='utf8')

def read(path):return json.loads(Path(path).read_text(encoding='utf8'))

def ff(*args,**kw):return sp.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y',*args],check=True,**kw)

def render(entry):
    sys.path.insert(0,str(E))
    import long_select as u
    os.chdir(P)
    u.ep7.install(); os.chdir(P)
    d=[(a,b,t) for a,b,t in read('captions.json') if a<entry['range_s'][1] and b>=entry['range_s'][0]]
    which=entry['id']; tag={'order_p02':'reject'}.get(which,which)
    stage={'id':tag,'voice_length':0,'voice_pad':0,'start':entry['start_frame'],'vo':entry['line']}
    os.environ['EP08_SUBTITLE_LAYER']='external'
    Path('cuts').mkdir(exist_ok=True)
    offsets=np.rint(np.cumsum([0]+[float(b) if isinstance(a,str) else float(b-a) for a,b in entry['refs']])/
                   sum(float(b) if isinstance(a,str) else float(b-a) for a,b in entry['refs'])*entry['frames']).astype(int)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1440','-r','60','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-g','120','-maxrate','1320k','-bufsize','1880k','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',entry['media']]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        for k,(a,b) in enumerate(entry['refs']):
            for i in range(offsets[k],offsets[k+1]):
                z=float((i-offsets[k])/max(1,offsets[k+1]-offsets[k])); dt=(entry['start_frame']+i)/60
                im=u.variant(a,z) if isinstance(a,str) else u.ep7.render_frame(a+(b-a)*z,dt,stage)
                for st,en,text in d:
                    alpha=max(0,min(1,(dt-st)/.035,(en-dt)/.05))
                    if alpha>0:
                        u.ep7.write_text(im,text,540,1290,min(46,round(940/max(len(text),1))),fade=alpha);break
                assert im.shape==(1440,1080,3)
                proc.stdin.write(np.ascontiguousarray(im).data)
    finally:proc.stdin.close()
    assert proc.wait()==0
    print('Original picture edit',which,entry['range_s'],entry['frames'],flush=True)

def qa():
    import cv2 as cv
    cv.setNumThreads(1)
    q=read('timeline_original.json')
    st=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',M]))
    v,a=st['streams'];assert v['width']==1080 and v['height']==1440 and v['avg_frame_rate']=='60/1' and int(v['nb_frames'])==q[-1]['end_frame']
    assert a['sample_rate']=='48000' and a['channels']==2 and abs(float(v['duration'])-float(a['duration']))<.025
    ff('-xerror','-threads','2','-i',M,'-f','null','-')
    cap=cv.VideoCapture(M);assert cap.isOpened()
    for block in range(0,len(q),8):
        allim=[]
        for a in q[block:block+8]:
            for frac in (.10,.72):
                i=a['start_frame']+int(a['frames']*frac)
                cap.set(cv.CAP_PROP_POS_FRAMES,i); ok,im=cap.read()
                assert ok and im.shape==(1440,1080,3),i
                assert max(np.mean(im[350:980,0:9].max(axis=2)<9),np.mean(im[350:980,-9:].max(axis=2)<9))<.90,i
                z=cv.resize(im,(202,270));cv.putText(z,f"{i/60:.2f} {a['id']}",(7,254),cv.FONT_HERSHEY_SIMPLEX,.44,(244,242,232),1,cv.LINE_AA)
                allim.append(z)
        while len(allim)%4:allim.append(np.zeros((270,202,3),np.uint8))
        cv.imwrite(f'qa-{block//8}.jpg',np.vstack([np.hstack(allim[i:i+4]) for i in range(0,len(allim),4)]))
    cap.release()
    write('master_qc.json',{'width':v['width'],'height':v['height'],'frame_rate':v['avg_frame_rate'],'frames':int(v['nb_frames']),'audio':'配乐和动作音；无旁白','size':int(st['format']['size']),'start_reject':q[1]['range_s'][0],'duration':float(v['duration']),'cuts':len(q),'seam_sample_checks':len(q)*2})

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='render':
        pool=[r for r in read('timeline_original.json') if not sys.argv[2:] or r['id'] in sys.argv[2:]]
        with ProcessPoolExecutor(max_workers=int(os.getenv('FINAL_WORKERS','3'))) as p:list(p.map(render,pool))
    elif len(sys.argv)>1 and sys.argv[1]=='qa':
        qa()
    else:
        raise SystemExit('usage: python render_picture.py render [shot-id ...] | qa')
