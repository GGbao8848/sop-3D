import csv, numpy as np,scipy.signal as sig,subprocess as sp
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
from scipy.io import wavfile
R=48000
n=lambda t:round(R*t)
cuts=[(float(r['srcstart']),float(r['srcend']),float(r['after']),r['caption']) for r in csv.DictReader(open('edit.csv'))]
def make():
 y=np.fromfile('source.raw','f4').astype('f8')
 # remove DC and near-field rumble, cut down breaths/room floor with 10 ms speech RMS activity mask
 y=sig.sosfilt(sig.butter(2,83,btype='highpass',fs=R,output='sos'),y)
 def rms(x):
  return 10*np.log10(1e-12+np.mean(x[:len(x)//480*480].reshape(-1,480)**2,axis=1))
 e=rms(y)
 env=gaussian_filter1d(maximum_filter1d(e,size=7),1.5)
 db=np.interp(env,[-100,-46,-32,-24,-11,5],[-14,-13,0,0,-2,-4])
 y*=10**(np.interp(np.arange(len(y))/480,np.arange(len(e)),db)/20)
 dest=np.zeros(n(165)); ind=0;records=[]
 for j,(a,b,c,s) in enumerate(cuts):
  wav=y[n(a):n(b)].copy()
  e=rms(wav); u=np.sqrt(np.mean(wav**2)); val=20*np.log10(u)
  i=round(ind/R,5); o=round((ind+len(wav))/R,5)
  db=np.clip((-20-val)*.65,-3,4)
  wav*=10**(db/20)
  print(f'{j:02d} {i:7.3f} {o:7.3f}  rms{val:4.1f} gain{db:4.1f}  edge{int(e[:4].max())} {int(e[-4:].max())} {s}')
  wav[:n(.048)]*=np.sin(np.linspace(0,np.pi/2,n(.048)))**2
  wav[-n(.082):]*=np.cos(np.linspace(0,np.pi/2,n(.082)))**2
  dest[ind:ind+len(wav)]+=wav
  records.append((j,i,o,s))
  ind+=len(wav)+n(c)
 dest=dest[:ind]
 np.array(dest,'f4').tofile('rawcut.raw')
 with open('clean.csv','w') as f:csv.writer(f).writerows(records)
for_single=__name__=='__main__'
if for_single:make()
