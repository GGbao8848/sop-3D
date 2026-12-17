"""EP08 expanded editable timing guide; intentionally no spoken audio."""
from __future__ import annotations
from pathlib import Path
from xml.etree.ElementTree import Element,SubElement,tostring,indent
from functools import lru_cache
import concurrent.futures as cf
import os,sys,json,subprocess as sp,math
import numpy as np, cv2 as cv
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent
os.chdir(HERE)
sys.path.insert(0,str(SOURCE))
import layout_ep07 as ep7
import fit_and_replace as forward
os.chdir(HERE)
cv.setNumThreads(1)
F=60;W,H=1080,1440
FILENAME="EP08_扩展画面排剪_待小宋原声_1080x1440_60帧.mp4"
def manifest():
    plan=json.loads(Path('long_beats.json').read_text());n=0
    for r in plan:
        frames=round(60*r['len'])
        r.update(start_frame=n,end_frame=n+frames,frames=frames,range_s=[round(n/60,3),round((n+frames)/60,3)])
        n+=frames
        r['media']=f"selects/{r['id']}.mp4"
        r['handles_s']=[.20,.26] # reserved trim/hold handles, not an extra claim of film frames
    return plan
@lru_cache(6)
def room(shot):
    key={"oldwide":"roomOriginal","newwide":"roomNew"}[shot]
    path=HERE/'wide'/'concept'/f'{key}-0069.jpg'
    a=cv.imread(str(path));assert a is not None,path
    return a
def manual_pan(im,amount=1.0,center=(540,540),h=1022):
    # bypass the EP07 wrapper here, because viewport parameters are already in frame space.
    sy,sx=im.shape[:2]
    z=max(amount,W/sx,h/sy);x,y=center
    xx=np.clip(x-W/z/2,0,sx-W/z);yy=np.clip(y-h/z/2,0,sy-h/z)
    M=np.float32([[z,0,(.5-xx)*z-.5],[0,z,(.5-yy)*z-.5]])
    return cv.warpAffine(im,M,(W,h),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def wrap(im):
    canvas=np.full((H,W,3),ep7.BG,np.uint8)
    canvas[:112]=ep7.BG_TOP
    canvas[126:1148]=im
    return canvas
def variant(key,u):
    edit=ep7.EDIT
    if key in ('oldwide','newwide'):
        return wrap(manual_pan(room(key),1.0+.044*u,(540+12*u,538)))
    if key=='result_dialogue':
        im=result_frame(int(u>.52))
        return wrap(manual_pan(im,1.20+.05*u,(565,504)))
    if key=='future_pair':
        a=edit.source('topduo',69)[0]; b=edit.source('wrench',69)[0]
        canvas=np.full((H,W,3),ep7.BG,np.uint8);canvas[:112]=ep7.BG_TOP
        canvas[116:576]=manual_pan(a,1.72+.045*u,(275,575),460)
        canvas[612:1072]=manual_pan(b,1.25,(560,580),460)
        edit.text(canvas,'俯拍',59,148,26,(41,27,14))
        edit.text(canvas,'侧拍',59,644,26,(41,27,14))
        return canvas
    raise ValueError(key)
@lru_cache(3)
def result_frame(step):
    edit=ep7.EDIT;old=edit.device.ui
    def result(which,mode,_step,lit=True):
        if which=='r':return old(which,mode,_step,lit)
        im=old('l','model',0,lit).copy()
        im[132:253,22:928]=(239,242,237)
        cv.rectangle(im,(286,135),(909,249),(216,228,202),-1)
        ep7.write_text(im,'工具能发回拧紧结果吗？',596,194,46,(58,49,23))
        if step:
            ep7.write_text(im,'结果和点位，还得对上。',398,360,47,(62,50,22))
        return im
    edit.device.ui=result;edit.device.device_frame.cache_clear()
    im=edit.device.device_frame('deskLaptop','model','idle',int(step),'l')
    edit.device.ui=old;edit.device.device_frame.cache_clear()
    return im

def section_render(a):
    ep7.install();os.chdir(HERE)
    cv.setNumThreads(1)
    weights=[b-a for a,b in a['refs'] if not isinstance(a,str)]
    weights=[float(b) if isinstance(a,str) else float(b-a) for a,b in a['refs']]
    offsets=np.rint(np.cumsum([0]+weights)/sum(weights)*a['frames']).astype(int)
    assert offsets[-1]==a['frames']
    (HERE/'selects').mkdir(exist_ok=True)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1440','-r','60','-i','pipe:0','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-g','120','-maxrate','1360k','-bufsize','1900k','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p',a['media']]
    io=sp.Popen(cmd,stdin=sp.PIPE)
    i=0
    tags={'skip':'skip','reject':'reject','order_p02':'reject','correct':'correct','repeat':'repeat'}
    stage={'id':tags.get(a['id'],a['id']),'voice_length':0,'voice_pad':0,'start':a['start_frame'],'vo':a['line']}
    try:
        for k,(start,end) in enumerate(a['refs']):
            for i in range(offsets[k],offsets[k+1]):
                local=float((i-offsets[k])/max(1,offsets[k+1]-offsets[k]))
                if isinstance(start,str):
                    im=variant(start,local)
                else:
                    t=start+(end-start)*local
                    # Keep switch seats & latch trajectories regular; real hardware
                    # sequences use the parent native samples without reverse loops.
                    im=ep7.render_frame(t,(a['start_frame']+i)/60,stage)
                assert im.shape==(1440,1080,3)
                io.stdin.write(np.ascontiguousarray(im).data)
    finally:io.stdin.close()
    assert io.wait()==0 and i==a['frames']-1, (a['id'],i,a['frames'])
    print('Extended select',a['id'],a['frames'],flush=True)
def xml(plan):
    root=Element('xmeml',version='5');sq=SubElement(root,'sequence',id='EP08-VO-open')
    SubElement(sq,'name').text='EP08 第八集 · 扩展前剪 · 原声待配'
    SubElement(sq,'duration').text=str(plan[-1]['end_frame'])
    def r(e):
        q=SubElement(e,'rate');SubElement(q,'timebase').text='60';SubElement(q,'ntsc').text='FALSE'
    def sc(v):
        e=SubElement(v,'samplecharacteristics');r(e)
        for k,t in (('width','1080'),('height','1440'),('pixelaspectratio','square'),('fielddominance','none')):
            SubElement(e,k).text=t
    r(sq);media=SubElement(sq,'media');vid=SubElement(media,'video');sc(SubElement(vid,'format'));tr=SubElement(vid,'track')
    for c in plan:
        it=SubElement(tr,'clipitem',id=c['id'])
        r(it)
        for k,b in (('name',c['id']),('duration',c['frames']),('start',c['start_frame']),('end',c['end_frame']),('in',0),('out',c['frames'])):
            SubElement(it,k).text=str(b)
        fi=SubElement(it,'file',id='select-'+c['id']);r(fi)
        SubElement(fi,'pathurl').text=c['media']
        SubElement(fi,'name').text=Path(c['media']).name
        sc(SubElement(SubElement(fi,'media'),'video'))
    indent(root)
    Path('EP08_扩展排剪.xml').write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n'+tostring(root,encoding='utf-8',xml_declaration=False))
def docs(plan):
    d=['# 第八集扩展排剪｜待本人录音','',
       f"临时画面节奏：{plan[-1]['end_frame']/60:.2f} 秒。无临时旁白、无本人原声，开头证据不依赖字幕。稿件随录音可调，不用照本表卡秒。镜头上下版式沿第七集最终编辑工程。","",
       "|名义秒位|口播锚点|画面|","|---|---|---|"]
    for a in plan:
        t,s=a['range_s']
        d.append(f"|{t:05.2f}–{s:05.2f}|{a['line']}|{a['why']}|")
    d+=['','取材以原场景和以前的校正动画为底。两张新旧工位匹配远景用同一机位、原工作台和 EP07 原独立电脑桌，未新造背景。上机和多人未来镜头继续作为设想。未发布。','']
    Path('EP08_扩展稿与开放剪点.md').write_text('\n'.join(d))
def mux(plan):
    Path('concat.txt').write_text('\n'.join("file '"+r['media']+"'" for r in plan)+'\n')
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','concat.txt','-map','0:v','-c','copy','-movflags','+faststart',FILENAME],check=True)
def verify(plan):
    d=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-print_format','json',FILENAME]))
    assert len(d['streams'])==1
    v=d['streams'][0]
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1080,1440,'60/1',plan[-1]['end_frame'])
    sp.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',FILENAME,'-f','null','-'],check=True)
    cap=cv.VideoCapture(FILENAME);assert cap.isOpened()
    for group in range(0,len(plan),12):
        sheet=np.zeros((360*3,270*4,3),np.uint8)
        for i,a in enumerate(plan[group:group+12]):
            cap.set(cv.CAP_PROP_POS_FRAMES,a['start_frame']+a['frames']//2)
            good,im=cap.read();assert good and im.max()>32
            im=cv.resize(im,(270,360),interpolation=cv.INTER_AREA)
            cv.putText(im,a['id'],(10,344),cv.FONT_HERSHEY_SIMPLEX,.50,(225,239,240),1,cv.LINE_AA)
            j,k=divmod(i,4);sheet[j*360:(j+1)*360,k*270:(k+1)*270]=im
        cv.imwrite(f'expanded-qa-{group//12}.jpg',sheet)
    cap.release()
    out={'duration_s':float(d['format']['duration']),'frames':int(v['nb_frames']),'width':1080,'height':1440,'fps':60,'audio':False,'proof_reject_s':plan[1]['range_s'][0],'size':int(d['format']['size'])}
    Path('expanded_qa.json').write_text(json.dumps(out,indent=2))
    print(json.dumps(out),flush=True)
if __name__=='__main__':
    plan=manifest()
    if 'prepare' in sys.argv:
        Path('expanded_timeline.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
        xml(plan);docs(plan)
    if 'render' in sys.argv:
        ids=set(x for x in sys.argv[1:] if x not in ('prepare','render','mux','qa'))
        todo=[r for r in plan if not ids or r['id'] in ids]
        with cf.ProcessPoolExecutor(max_workers=int(os.getenv('SELECT_WORKERS','3'))) as pool:
            list(pool.map(section_render,todo))
    if 'mux' in sys.argv:mux(plan)
    if 'qa' in sys.argv:verify(plan)
