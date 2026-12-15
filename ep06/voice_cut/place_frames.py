# No symlinks or admin rights required on Windows.
from pathlib import Path
import json,shutil
base=Path(__file__).resolve().parent
dest=base/'render/rush'
dest.mkdir(exist_ok=True)
for shot in json.loads((base/'render/capture-plan.json').read_text('utf8')):
 for i in range(shot['n']):
  for ext in ['jpg','json']:
   name='%s-%04d.%s'%(shot['id'],i,ext)
   shutil.copyfile(base.parent/'rush'/name,dest/name)
