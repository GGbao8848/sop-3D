"""Retime the same music palette and keyed SFX to the more concise narration."""
from pathlib import Path
import re
import retime as r
D=Path(__file__).resolve().parent
source=(D.parent/'ep07_vo'/'mix_vo.py').read_text()
source=source.replace('D=107.65','D='+repr(r.DUR)).replace('108.5','88.3')
source=source.replace("4.7<A<11.7 or 46.1<A<48.5 or 57.8<A<61.8", "4.7<A<11.7 or 46.1<A<48.5 or 57.8<A<61.8")
source=source.replace('wire(at,\'tick\',pan,g)','wire(r.mapped(at),\'tick\',pan,g)')
source=source.replace('ring(f,at,d=.23,p=.09,g=g)','ring(f,r.mapped(at),d=.23,p=.09,g=g)')
for time in ('74.47','77.66','77.97','78.64','79.10','82.47'):
    source=source.replace(f'wire({time},',f'wire(r.mapped({time}),')
source=source.replace('voice*=1.77','voice*=1.64')
source=source.replace('r,vo=wavfile.read','sr,vo=wavfile.read').replace('assert r==R','assert sr==R')
# In the original module the root is the script's location. Here __file__
# remains this file, so the previous deliverables and stems are untouched.
exec(source)
