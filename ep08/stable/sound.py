import os, pathlib, numpy as np, scipy.signal as sig
from scipy.io import wavfile
D=93.0;R=48000;N=round(D*R)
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
for j,A in enumerate(np.arange(-.1,94,2.56)):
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

# Clicks are editorial accents, not plant alarms or field audio.
for a in [1.13,3.96,6.3,11.3,17.8,23.31,27.3,32.3,35.3,39.3,43.04,47.13,52.8,56.8,60.3,64.3,69.3,71.48,73.87,78.79,81.31,86.25,90.76]: wire(a,'sweep',-.2,.064)
for a in [.35,1.64,2.52,4.58,9.1,13.94,15.88,19,21.78,23.7,25.62,27.99,30.26,32.64,34.16,36.0,37.6,40.19,44.2,47.5,49.92,53.17,57.1,62.1,66.49,68.05,71.2,75.5,78.11,83.4,86.73,89.04]: wire(a,'tick',.05,.17)
for a in [2.68,9.29,29.15,50.44,74.73]: ring(402,a,.24,-.15,.065)
for a in [5.3,47.96,55.01,59.31]:
 ring(660,a,.23,0,.107); ring(990,a+.093,.25,.05,.086)
for a in [14.21,38.46,64.89,69.96,70.37,76.03,80.17,85.2]:wire(a,'clamp',-.13,.18)
wire(70.87,'shuf',.08,.12)
for i in range(7): wire(65.25+i*.121,'tick',.12,.107)
for i in range(5): wire(80.29+i*.108,'tick',.06,.088)
for bus in (music,fx):
 bus[-round(1.6*R):]*=np.linspace(1.,0.,round(1.6*R))[:,None]
 bus[:400]*=np.linspace(0,1,400)[:,None]
for bus,name in [(music,'music'),(fx,'fx'),(music+fx,'mix')]:
 wavfile.write(name+'.wav',R,np.clip(bus*32767,-32600,32600).astype(np.int16))
