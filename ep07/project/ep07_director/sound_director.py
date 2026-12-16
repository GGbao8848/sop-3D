import os, pathlib, numpy as np, scipy.signal as sig
from scipy.io import wavfile
D=83.4;R=48000;N=round(D*R)
rng=np.random.default_rng(3407)
music=np.zeros((N,2),np.float32);fx=np.zeros_like(music)
def t(d):return np.arange(round(d*R))/R
sine=lambda x:np.sin(2*np.pi*x)
def cutoff(a,rel):
 n=min(len(a),round(rel*R))
 if n:a[-n:]*=np.linspace(1,0,n)
 return a
def add(bus,sound,s,gain=1,pan=0):
 i=int(s*R);a=sound.copy()*gain
 if i<0:a=a[-i:];i=0
 n=min(len(a),N-i)
 if n<=0:return
 bus[i:i+n,0]+=a[:n]*(.75-.30*pan);bus[i:i+n,1]+=a[:n]*(.75+.30*pan)
def ring(f,s,d=.24,p=0,g=.14,m=fx):
 x=t(d);a=(sine(f*x+2*np.exp(-60*x))+.16*sine((2.03*f)*x))*np.exp(-19*x)*np.minimum(1,320*x)
 add(m,cutoff(a,.035),s,g,p)
def wire(s,mode='tick',pan=.0,g=.14):
 x=t(.27);c=rng.normal(size=len(x));bn=sig.sosfilt(sig.butter(2,[1420,8100],btype='bandpass',fs=R,output='sos'),c)
 if mode=='clamp':
  a=(.68*bn+.36*sine(195*x)+.2*sine(348*x)+.15*sine(1030*x))*np.exp(-43*x)
 elif mode=='sweep':
  a=(bn+.15*sine(97*x))*np.sin(np.pi*x/.27)**2
  a*=.47
 elif mode=='shuf':
  a=(bn+.22*sine(76*x))*np.sin(np.pi*x/.27)**3
 elif mode=='start':
  a=(.4*bn+.61*sine(528*x)+.21*sine(1320*x))*np.exp(-61*x)
 else:
  a=(.35*bn+.17*sine(719*x))*np.exp(-112*x)
 add(fx,cutoff(a,.024),s,g,pan)
def chord(t0,p,d,v=.041,pan=0,soft=False):
 x=t(d);f=440*2**((p-69)/12)
 a=(sine(x*f+.11*np.exp(-8*x)*sine(3.01*f*x))+.15*sine(1.994*f*x)+.09*sine(3.99*f*x))
 env=np.minimum(1,np.maximum(0,x/.045 if not soft else x/.22))*(.85*np.exp(-x*(2.11 if not soft else .45))+.15)
 add(music,cutoff(a*env,.17),t0,v,pan)
CHORDS=[[45,52,59,64,67],[43,50,57,62,66],[48,55,62,64,67],[40,52,57,59,66],[45,52,59,64,69],[43,50,57,60,66],[48,55,59,64,67],[47,54,57,62,66]]
for j,A in enumerate(np.arange(-.1,84,2.56)):
 p=CHORDS[j%len(CHORDS)]
 for k,n in enumerate(p):
  chord(A+k*.019,n,2.55,.035 if k else .056,(-1)**k*.43,True)
 if not (4.7<A<11.7 or 46.1<A<48.5 or 57.8<A<61.8):
  for k,d0 in enumerate([.16,.95,1.71]):
   chord(A+d0,p[(k+2+j)%4+1]+12,1.13,.054,(-1)**(k+j)*.31,False)
 for d0 in (.04,1.28):
  if not (4.5<A<12.1 or 26<A<34 or 57<A<62.2):
   x=t(.38);a=(sine(x*53+1.45*(1-np.exp(-34*x)))+.13*sine(106*x))*np.exp(-14*x)
   add(music,cutoff(a,.055),A+d0,.055)
# one cut accent, one meaningful click; never layer a wall of notifications over speech
for a in [.54,1.18,2.32,10.71,12.01,14.75,18.1,20.88,25.13,28.8,34.015,42.07,45.0,50.3,54.12,55.47,57.19,59,61.03,66.64,69.63,71.8,78.8]:
 wire(a,'sweep',-.2,.073)
for a in [.217,.54,1.18,2.34,4.81,5.32,7.13,12.94,16.12,21.68,27.26,31.56,44.48,46.06,50.65,51.74,54.25,55.53,57.19,62.88,67.93,69.73]:
 wire(a,'tick',.16,.16)
for a in [12.93,20.22,66.68,69.05]:
 wire(a,'start',0,.13)
for a in [5.55,50.84]:
 for j in range(4):
  wire(a+j*.095,'tick',(-1)**j*.17,.10)
 ring(a+.56,584,d=.24,p=.16,g=.079)
for j in range(9):
 ring(35.88+j*.385,420+j*13,d=.19,p=-.48+j*.10,g=.055)
for a in [2.34,20.03,32.21,39.69,54.37,67.65,71.80,80.27]:
 ring(a,680,g=.076)
for j,n in enumerate([594,920,1260]):
 ring(46.65+.072*j,n,.33,.08*(-1)**j,.15*.75**j)
wire(59.28,'clamp',-.14,.22);wire(59.60,'clamp',-.12,.105)
wire(60.26,'shuf',.22,.11);wire(61.12,'shuf',.06,.09)
for bus in (music,fx):
 bus[-round(.85*R):]*=np.linspace(1.,0.,round(.85*R))[:,None]
 bus[:320]*=np.linspace(0,1,320)[:,None]
# Separate stems, normalization must not change their timebase.
for bus,name in [(music,'music'),(fx,'fx'),(music+fx,'mix')]:
 wavfile.write(name+'.wav',R,np.clip(bus*32767,-32600,32600).astype(np.int16))

