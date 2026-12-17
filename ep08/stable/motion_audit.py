"""EP08 focused timing audit: exact resampling geometry plus decoded tracking."""
from pathlib import Path
import hashlib,math,json,sys,subprocess as sp
import numpy as np,cv2 as cv
import edit
cv.setNumThreads(1)
def parts(s):
 return float(s[0]),float(s[1]),int(s[2])
def camstat(a,b,key,sa,sb,nn,h,zfun):
 track=[[],[]]
 reference=edit.source(key,50)[1]['pin'][7] # stationary machined stud
 freqs=[[],[]]
 for k in range(round(60*a),round(60*b)):
  t=k/60;old=round(nn*edit.prog(t,sa,sb));z=zfun(t)
  freqs[0].append(old)
  freqs[1].append(round(nn*edit.prog(t,sa,sb),2))
  p=edit.source(key,old)[1]['lamp']
  w=round(1080/z);ht=round(h/z)
  xx=min(1080-w,max(0,round(p[0]-w/2)));yy=min(1080-ht,max(0,round(p[1]+29-ht/2)))
  track[0].append([(reference[0]-xx)*1080/w,(reference[1]-yy)*h/ht])
  x,y={'weakSide':(767,589),'replaySide':(579,519)}[key]
  z,xx,yy=edit.viewport((1080,1080,3),x,y,z,h)
  track[1].append([(reference[0]-xx)*z,(reference[1]-yy)*z])
 def stat(p):
  # Difference of consecutive velocities (source-clock jitter), with planned
  # gradual crop motion retained. Units: final 1080×1440 screen pixels.
  dist=np.linalg.norm(np.diff(np.asarray(p),n=2,axis=0),axis=1)
  return [round(float(v),4) for v in (np.quantile(dist,.95),dist.max())]
 repeat=[round(float(np.mean(np.diff(n)==0))*100,2) for n in freqs]
 return {'p95_max_screen_acceleration_old':stat(track[0]),'p95_max_screen_acceleration_new':stat(track[1]),'repeated_source_samples_pct':repeat}
def dec(path):
 cap=cv.VideoCapture(str(path))
 tcount=int(cap.get(cv.CAP_PROP_FRAME_COUNT))
 f=int(round(cap.get(cv.CAP_PROP_FPS)))
 assert tcount==5580 and f==60
 while True:
  ok,im=cap.read()
  if not ok:break
  yield im
 cap.release()
specs=[(.42,2.35,900), (8.7,10.9,845),(49.6,51.18,920),(62.45,64.32,835)]
def optical(path):
 cnt=0; allblack=[]; results=[[] for _ in specs]; prev=None
 flags=[(round(a*60),round(b*60),y) for a,b,y in specs]
 fprev={}
 for n,image in enumerate(dec(path)):
  cnt+=1
  if n%10==0:
   # Important: the dark workshop backdrop is legitimate; count only a
   # uniformly dark frame rather than flagging naturally dark scene margins.
   core=image[80:-80:8,80:-80:8]
   if core.max()<12:allblack.append(n)
  for i,(a,b,y) in enumerate(flags):
   if not a<=n<b:continue
   # Sparse stationary regions along the side of the metal tray. Exclude
   # bright indicator and hands at the center of the image.
   g=cv.cvtColor(image[y:1385:2,18:1062:2],cv.COLOR_BGR2GRAY)
   mask=np.zeros_like(g);mask[:,:170]=255;mask[:,369:]=255
   if i in fprev:
    p=fprev[i]
    pts=cv.goodFeaturesToTrack(p,maxCorners=90,qualityLevel=.008,minDistance=8,mask=mask)
    if pts is not None:
     nxt,st,er=cv.calcOpticalFlowPyrLK(p,g,pts,None,winSize=(21,21),maxLevel=3)
     keep=st.ravel()>0
     a1=pts[keep].reshape(-1,2);a2=nxt[keep].reshape(-1,2)
     if len(a1)>=8:
      m,cons=cv.estimateAffinePartial2D(a1,a2,method=cv.RANSAC,ransacReprojThreshold=.7,maxIters=200)
      if m is not None and cons.sum()>=6:
       c=np.array([g.shape[1]*.5,g.shape[0]*.5])
       d=(m[:,:2]@c+m[:,2]-c)*2
       results[i].append((n,d.tolist()))
   fprev[i]=g
 def stat(samples):
  ns,arr=zip(*samples)
  cont=np.diff(ns)==1
  ar=np.asarray(arr); deltas=np.diff(ar,axis=0)[cont]
  n=np.linalg.norm(deltas,axis=1)
  return [len(samples),round(float(np.quantile(n,.95)),3),round(float(np.max(n)),3)]
 return {'full_frames_decoded':cnt,'uniform_dark_frames_sampled':allblack,'static_region_acceleration_measures_frames_p95_max':[stat(x) for x in results]}
def sha_audio(path):
 raw=sp.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c','copy','-f','adts','-'])
 return hashlib.sha256(raw).hexdigest()
def over(a,b,n,ns=70):
 obs=[min(ns-1,max(0,round((i/60-a)*60))) for i in range(round(a*60),round(b*60))]
 orig=[round(n*edit.prog(i/60,a,b)) for i in range(round(a*60),round(b*60))]
 k=obs.index(min(obs[-1],ns-1))
 return [len(set(orig)),len(set(obs)),int((np.diff(obs[:k+1])==0).sum())]
if __name__=='__main__':
 dd={}
 dd['side_geometry']={
 '0.42–2.35':camstat(.42,2.35,'replaySide',.29,2.55,92,633,lambda t:3.7),
 '8.25–11.5':camstat(8.25,11.5,'weakSide',8.25,11.5,79,1440,lambda t:2.11+1.41*edit.E(t,8.25,10.16)),
 '49.25–51.5':camstat(49.25,51.5,'replaySide',49.25,51.5,95,633,lambda t:3.7),
 '62.2–64.5':camstat(62.2,64.5,'replaySide',62.2,64.5,95,1440,lambda t:2.61+.37*edit.E(t,62.2,64.5)),
 }
 dd['concept_native_old_distinct_new_distinct_duplicate_within_new_motion']=over(65.18,67,35)
 print(json.dumps(dd,ensure_ascii=False,indent=1),flush=True)
 if len(sys.argv)==3:
  old,new=map(lambda s:Path(s).absolute(),sys.argv[1:])
  dd['old_video']=optical(old);dd['new_video']=optical(new)
  dd['audio_packet_hash_old']=sha_audio(old);dd['audio_packet_hash_new']=sha_audio(new)
  assert dd['audio_packet_hash_old']==dd['audio_packet_hash_new']
  assert dd['old_video']['full_frames_decoded']==dd['new_video']['full_frames_decoded']==5580
  Path('motion_audit.json').write_text(json.dumps(dd,ensure_ascii=False,indent=2))
  print(json.dumps(dd,ensure_ascii=False,indent=1),flush=True)
