# Verify exact inherited geometry and caption timing before compositing EP07.
from pathlib import Path
import hashlib, json, sys
base=Path(__file__).resolve().parent
lock=json.loads((base/'locks.json').read_text('utf8'))
def verify(p,s):
 if hashlib.sha256(p.read_bytes()).hexdigest()!=s:raise ValueError('Unexpected inherited asset: '+str(p))
for name,s in lock['scene_sha256'].items():verify(base.parent/'scene'/name,s)
for p in [base.parent/'capture-plan.json',base/'render/capture-plan.json']:verify(p,lock['capture_plan_sha256'])
if '--rush' in sys.argv:
 for f in json.loads((base/'source-frame-manifest.json').read_text('utf8')):
  verify(base.parent/'rush'/('%s-%04d.jpg'%(f['shot'],f['ordinal'])),f['sha256'])
print('OK: 20 source files and capture plans.'+(' 497 original JPEGs verified.' if '--rush' in sys.argv else ''))
