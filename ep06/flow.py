import cv2 as cv,numpy as np,json,os,time,glob
from multiprocessing import Pool
from pathlib import Path
cv.setNumThreads(1)
# Subframe optical tween to soften motion at the contact moment.
keys=[0,12,16,20,24,28,31,34,40,44,48,52,56,68,72,76,79,83,86,90,94,97,100]
os.makedirs('tween',exist_ok=True)
def prep(name):
 folder=Path('rush')
 for retry in range(360):
  if all((folder/f'{name}{k:03}.json').exists() for k in keys):break
  time.sleep(1)
 f=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
 f.setFinestScale(1)
 def read(k):
  root=f'rush/{name}{k:03}'
  return cv.imread(root+'.jpg'), json.load(open(root+'.json'))
 a,A=read(0);w=a.shape[0];grid=np.dstack(np.meshgrid(np.arange(w),np.arange(w))).astype('float32')
 def field(a,b):
  gray=lambda im:cv.cvtColor(cv.resize(im,(360,360)),cv.COLOR_BGR2GRAY)
  return cv.resize(f.calc(gray(a),gray(b),None),(w,w))*w/360.
 for u,v in zip(keys,keys[1:]):
  b,B=read(v)
  fa=field(a,b);fb=field(b,a)
  for j in range(u,v):
   t=(j-u)/(v-u)
   if t==0:m=a
   else:
    m1=cv.remap(a,grid-fa*t,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    m2=cv.remap(b,grid-fb*(1-t),None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    m=cv.addWeighted(m1,1-t,m2,t,0.)
   info={key:((1-t)*np.array(A[key])+t*np.array(B[key])).tolist() for key in A}
   path=f'tween/{name}{j:03}';cv.imwrite(path+'.jpg',m,[1,96]);json.dump(info,open(path+'.json','w'))
  a,A=b,B
 path=f'tween/{name}100';cv.imwrite(path+'.jpg',a,[1,96]);json.dump(A,open(path+'.json','w'));print(name,flush=True)
if __name__=='__main__':
 with Pool(2) as p:p.map(prep,[f'p{i}{v}' for i in [0,2,1,4] for v in ['side','top']])
