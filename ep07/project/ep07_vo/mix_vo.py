"""Reuse the EP07 music palette, re-time the meaningful effects and duck by speech."""
from pathlib import Path
import subprocess as sp, json
root=Path(__file__).resolve().parent
src=(root.parent/'ep07_director'/'sound_director.py').read_text().split('# one cut accent')[0]
src=src.replace('D=83.4','D=107.65').replace('np.arange(-.1,84,2.56)','np.arange(-.1,108.5,2.56)')
src=src.replace('4.7<A<11.7 or 46.1<A<48.5 or 57.8<A<61.8','3.3<A<8.8 or 22.4<A<29.2 or 46.5<A<49.5 or 60.2<A<62.6 or 68.6<A<73.7')
src=src.replace('4.5<A<12.1 or 26<A<34 or 57<A<62.2','3.2<A<8.9 or 22<A<29 or 46.4<A<49.6 or 59.8<A<62.7 or 68.5<A<73.8')
exec(src)
for at,g,pan in [(5.28,.100,.09),(19.54,.050,.10),(22.78,.058,.09),(25.34,.053,-.06),
                 (47.04,.058,.09),(48.04,.048,.09),(61.64,.043,-.06),(69.0,.052,-.06)]:
    wire(at,'tick',pan,g)
for at,g,f in [(7.05,.032,700),(10.02,.040,675),(18.10,.027,418),(21.06,.029,669),(66.82,.067,683),
               (67.03,.035,960),(71.02,.027,643)]:
    ring(f,at,d=.23,p=.09,g=g)
wire(74.47,'start',0,.075)
wire(77.66,'clamp',-.08,.165)
wire(77.97,'clamp',-.11,.095)
wire(78.64,'shuf',.14,.090)
wire(79.10,'shuf',.05,.064)
wire(82.47,'shuf',-.06,.060)
r,vo=wavfile.read(root/'voice-clean.wav')
assert r==R and vo.ndim==1
voice=np.zeros(N,np.float32)
voice[:len(vo)]=vo.astype('float32')/2147483648
# Dialogue center, original cadence. Music gives voice an acoustic clearing
# while tiny UI/handling effects remain audible without overscoring.
frame=480
buff=np.pad(voice,(0,(-N)%frame))
power=np.sqrt((buff.reshape(-1,frame)**2).mean(1))
env=(power>.015).astype(np.float32)
env=np.maximum.reduce([np.roll(env,j) for j in range(-7,13)])
env[:13]=env[13];env[-13:]=env[-14]
env=np.convolve(env,np.hanning(35)/np.hanning(35).sum(),mode='same')
gain=np.interp(np.arange(N),frame*np.arange(len(env)),.68-.40*env).astype(np.float32)
music*=gain[:,None];fx*=.51
voice*=1.77
fade=round(1.23*R)
for a in [music,fx]:
    a[-fade:]*=np.linspace(1.,0.,fade)[:,None]
    a[:440]*=np.linspace(0,1,440)[:,None]
mix=voice[:,None]+music+fx
p90=np.abs(mix).max()
if p90>.85:mix=.85*np.tanh(mix/.85)
for bus,name in [(music,'music-stem'),(fx,'sfx-stem'),(mix,'vo-mix')]:
    wavfile.write(str(root/(name+'.wav')),R,np.clip(bus*32767,-32700,32700).astype(np.int16))
    if name!='vo-mix':sp.run(['ffmpeg','-v','error','-nostdin','-y','-i',str(root/(name+'.wav')),'-c:a','flac',str(root/(name+'.flac'))],check=True)
print('Mix peak',float(np.max(np.abs(mix))))
