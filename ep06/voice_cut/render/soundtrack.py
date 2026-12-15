import numpy as np,scipy.signal as sig, subprocess as sp
from layout import *
from scipy.io import wavfile
from pathlib import Path
src=Path('music.py').read_text().split('for t in [2.4,4.8')[0]
exec(src)
raw=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','../clean.wav','-f','f32le','-ar','48000','-ac','1','-']),np.float32)
vo=np.zeros(ns,np.float32)
for ix,(j,t0) in enumerate(groups):
 start=round(R*v[j][1]);end=round(R*v[groups[ix+1][0]][1]) if ix+1<len(groups) else len(raw)
 vo[round(t0*R):round(t0*R)+end-start]=raw[start:end]
for t in [2.4,4.65,8.1,12.5,19.0,26.5,34.9,44.8,50.9,60.08,64.2,71.4,87.,100.,108.65,124.4,131.3,140.3]:hit(t,'swoop')
for t in [.25,2.7,4.75,5.64,6.75,16.34,22,25.58,29.4,31.7,32.7,33.7,45.6,48.65,50.4,61.2,62.7,75.65,79.2,81.7,88.6,90.3,91.74,93.8,96,106.4,111.9,113.75,118.14,127.4]:hit(t,'click')
for t in [7.24,43.1,62.8,85.75,106.85,115.88,128.55]:hit(t)
for t in [47.6,73.6,78.2,97.7]:hit(t,'check')
for t,attach in [(8.1,0),(34.9,1),(50.9,1),(64.2,0),(100.,1),(131.3,0)]:
 rate=1.42 if t==8.1 else 1.15 if t>=100 else 1
 send=(2.95 if attach else 2.23)/rate
 hit(t+.6/rate,'key');hit(t+send,'pop');ping(t+send+.52/rate,722,-.22,.12)
for a in (music,fx):a[int(143*R):]*=np.linspace(1,0,R)[:,None]
for d,gain in [(15360,.121),(27840,.071)]:
 music[d:]+=music[:-d,::-1]*gain
 fx[d:]+=fx[:-d,::-1]*gain*.66
points=np.arange(0,144,.01)
duck=np.zeros_like(points)
for _,a,b,s in aligned:duck=np.maximum(duck,np.interp(points,[a-.3,a-.07,b+.12,b+.6],[0,1,1,0]))
env=np.interp(np.arange(ns)/R,points,duck).astype('f4')
vout=vo[:,None]+music*(.52-.32*env[:,None])+fx*(.42-.15*env[:,None])
print('mix peak',np.abs(vout).max())
wavfile.write('mix.wav',R,(np.clip(vout,-.95,.95)*32767).astype('i2'))
