# Original EP06 score / mechanism accents. Entirely synthesized.
import numpy as np, scipy.signal as sig, wave,os
R=48000;D=144;ns=D*R; rng=np.random.default_rng(9406)
music=np.zeros((ns,2),np.float32); fx=music.copy()
def emit(a,b,t,p=0,bus=music):
 i=int(t*R); j=min(i+len(a),ns)
 if i<ns and i>=0:
  bus[i:j,0]+=a[:j-i]*b*(.88-.46*p);bus[i:j,1]+=a[:j-i]*b*(.88+.46*p)
def tm(d):return np.arange(int(d*R))/R
def sine(x):return np.sin(2*np.pi*x)
def note(t,n,d=.9,v=.05,p=0,mode='k'):
 s=tm(d);f=440*2**((n-69)/12)
 if mode=='b':
  a=(sine(s*f)+.19*sine(s*2*f)+.115*sine(s*3*f))*(1-np.exp(-s*120))*np.exp(-s*2.3)
 elif mode=='p':
  a=(sine(s*f+.12*np.exp(-20*s)*sine(s*f*2))+.23*sine(s*f*2.003)+.047*sine(s*f*4.04))*(1-np.exp(-s*590))*np.exp(-s*6.3)
 else:
  a=(sine(s*f+.045*np.exp(-s*11)*sine(s*f*4))+.32*sine(f*s*.998)+.12*sine(2*f*s))*(1-np.exp(-s*69))*np.exp(-s*2.5)
 a[-720:]*=np.linspace(1,0,720)
 emit(a,v,t,p)
def hiss(s,h,l):
 return sig.sosfilt(sig.butter(2,[l,h],btype='bandpass',fs=R,output='sos'),rng.normal(size=len(s)))
def ping(t,f=930,p=0,vol=.145):
 s=tm(.47);a=sine(f*s-2.9*np.exp(-60*s))*np.exp(-18*s)*(1-np.exp(-850*s));emit(a,vol,t,p,fx)
def hit(t,mode='ok'):
 if mode=='ok':
  ping(t,659,-.15);ping(t+.088,988,.23,.13);ping(t+.17,1318,.18,.076)
 elif mode=='pop':
  s=tm(.2);emit(sine(395*s+1100*s*s)*np.exp(-32*s)*np.minimum(1,s*1600),.235,t,.2,fx)
 elif mode=='check':
  ping(t,740,-.25,.12);ping(t+.1,587,.21,.1)
 elif mode=='key':
  for j in range(5):
   s=tm(.049);emit((.3*hiss(s,5400,850)+sine((460+j*32)*s))*np.exp(-173*s),.104,t+j*.072,-.2,fx)
 elif mode=='swoop':
  s=tm(.44);emit(hiss(s,4500,230)*np.sin(np.pi*s/.44)**3,.127,t-.255,-.36,fx)
 elif mode=='click':
  s=tm(.15);emit((hiss(s,7000,890)*.66+sine(309*s)+sine(1680*s)*.7)*np.exp(-76*s),.19,t,0,fx)
 elif mode=='shift':
  s=tm(.29);emit((sine(115*s+4*(1-np.exp(-31*s)))+.2*hiss(s,2100,280))*np.exp(-24*s),.228,t,0,fx)
chords=[[50,57,61,66,69],[49,56,61,64,68],[47,54,57,62,66],[45,52,59,62,64],[50,57,61,64,66],[49,56,61,64,68],[47,54,57,62,66],[52,56,59,62,66]]
seq=[[2,4,None,3,1],[4,3,2,None,1],[1,2,4,3,2],[3,None,1,3,2]]
for k in range(60):
 t=k*2.4;c=chords[k%8];block=(k//4)%4; quiet= (k in [0,1,11,17,18,22,23,31,32,33,51,52,53,54,55,58,59])
 if k>=58:c=[45,52,59,61,64]
 for j,n in enumerate(c[1:]):
  note(t+.013*j,n,2.32,.028,(-1)**j*.48)
  if k%4 in [0,3] and k<59:note(t+1.48+.012*j,n,.77,.016,(-1)**j*.48)
 if not k==59:note(t,c[0]-12,1.5,.103,0,'b')
 if not quiet:
  note(t+1.504,c[0]-12 if k%2 else c[1]-12,.82,.082,0,'b')
  for x in [0,1.2]+([2.105] if k%4==2 else []):
   s=tm(.27);emit((sine(51*s+2.07*(1-np.exp(-43*s)))+.22*sine(105*s))*np.exp(-16*s),.197,t+x)
  for x in [.607,1.808]:
   s=tm(.13);emit((hiss(s,5550,1120)+.44*sine(198*s))*np.exp(-27*s),.093,t+x,.22)
  for j in range(8):
   s=tm(.095);emit(hiss(s,12500,6780)*np.exp(-s*(47 if j%2 else 102)),.048 if j%2 else .027,t+.3*j+(j%2)*.019,-.2)
 if k%4!=3 and k not in [52,53,54,55,59]:
  for j,i in enumerate(seq[(k+block)%4]):
   if i is None or (quiet and j not in [0,3]):continue
   at=t+[.013,.462,.932,1.232,1.823][j]
   note(at,c[i]+(12 if i<=2 or block==1 else 0),.94,.045 if quiet else .057,np.sin(at)*.43,'p')
 if k==59:note(t,81,1.7,.056,.12,'p')
for t in [2.4,4.8,8.4,12,15.6,19.2,22.8,27.6,32.4,37.2,42,49.2,54,60,65.4,70.2,76.8,81.6,86.4,93.6,100.8,108,115.2,122.4,126,136.8,141.6]:hit(t,'swoop')
for t in [.32,3.02,9.2,13.04,16.7,20.55,24.1,29.1,34.8,36.01,38.8,40.54,51.2,62.8,68.3,72.9,84.13,88.05,95.25,102.45,109.65,119.1,128.95,137.87]:hit(t,'click')
for t in [.65,20.7,35.1,51.32,62.86,68.51,73.14,89.05,110.65,132.2,142.1]: hit(t)
for t in [3.48,30.11,39.14,96.25,103.45,129.35]:hit(t,'check')
for t in [0,5,15.6,28.2,37.62,49.23,60.05,86.44,108.05,122.54,136.88]:hit(t,'shift')
for t in [42,54,76.8]:
 hit(t+.54,'key');hit(t+1.5,'pop');ping(t+3.14,722,-.22);ping(t+3.24,956,-.28,.112)
for a in (music,fx):
 a[int(143*R):]*=np.linspace(1,0,R)[:,None]
for d,gain in [(15360,.121),(27840,.071)]:
 music[d:]+=music[:-d,::-1]*gain
 fx[d:]+=fx[:-d,::-1]*gain*.66
music[int(126*R):int(136.8*R)]*=.65
def save(path,s):
 with wave.open(path,'wb') as w:
  w.setparams((2,2,R,0,'NONE','not compressed'));w.writeframes((32767*np.tanh(s*1.42)).astype('<i2').tobytes())
save('score.wav',music+fx)
if os.environ.get('STEMS'):save('instrumental.wav',music);save('fx.wav',fx)
