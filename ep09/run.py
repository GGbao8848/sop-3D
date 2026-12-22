"""EP09 approved source: Python stdlib preview, optional native EGL/FFmpeg rendering."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys,zipfile
P=Path(__file__).resolve().parent;S=P/'scene'
def accepted_operator():
 # The final project reused this exact pre-existing public component; never fetch an entire older scene.
 lock=json.loads((P/'vendor/operator-lock.json').read_text());q=P/lock['path'];expected=lock['sha256']
 if q.exists():
  if hashlib.sha256(q.read_bytes()).hexdigest()!=expected:raise ValueError('operator component checksum mismatch; keep edits in a separate copy')
  return
 spec=lock['commit']+':'+lock['source_path'];data=None
 if os.environ.get('EP09_SOURCE_ARCHIVE'):
  with zipfile.ZipFile(os.environ['EP09_SOURCE_ARCHIVE'])as z:data=z.read('scene/operator.js')
 if data is None:
  try:data=subprocess.check_output(['git','show',spec],cwd=P,stderr=subprocess.DEVNULL)
  except (OSError,subprocess.CalledProcessError):pass
 if data is None:
  import urllib.request
  u='https://raw.githubusercontent.com/'+lock['repository']+'/'+lock['commit']+'/'+lock['source_path']
  try:
   with urllib.request.urlopen(u,timeout=35)as r:data=r.read(500000)
  except OSError as e:raise SystemExit('Cannot fetch the pinned public operator. Set EP09_SOURCE_ARCHIVE to your private final EP09 ZIP for completely offline setup.')from e
 if hashlib.sha256(data).hexdigest()!=expected:raise ValueError('pinned operator component checksum mismatch')
 q.write_bytes(data)
def assemble():
 accepted_operator()
 src=P/'vendor/three-r187-runtime.zip';d=S/'node_modules/three';d.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(src)as z:
  for n in z.namelist():
   assert n in ['LICENSE','package.json','build/three.module.js','build/three.core.js','examples/jsm/geometries/RoundedBoxGeometry.js']
   q=d/n;q.parent.mkdir(parents=True,exist_ok=True);b=z.read(n)
   if not q.is_file()or q.read_bytes()!=b:q.write_bytes(b)
 (S/'package.json').write_text('{"type":"module"}\n')
 cuts=json.loads((P/'edit/final-cuts.json').read_text());assert cuts[0]['final_in']==0 and cuts[-1]['final_out']==9395
 keys=[]
 for c in cuts:
  assert c['final_in']==len(keys) and c['final_out']-c['final_in']==c['b']-c['a'];keys += [(c['source'],i) for i in range(c['a'],c['b'])]
 assert len(keys)==len(set(keys))==9395
 js='\n'.join(f.read_text()for f in sorted((P/'layers').glob('*.js')))
 # The opening side cut follows an already-live top feed. Restore its preceding source state when seeking directly to the cut.
 js+='\nconst CUTS='+json.dumps(cuts,ensure_ascii=False)+';\nglobalThis.renderFinal=n=>{if(!Number.isInteger(n)||n<0||n>=9395)throw Error("outside final timeline");const e=CUTS.find(e=>n<e.final_out),s=e.a+n-e.final_in;if(e.source==="base"&&s===3930)filmRender(3929,"meta");const r=e.source==="base"?filmRender(s,"meta"):spokenBroll(e.source,s);return {...r,n,sourceFrame:s,source:e.source};};\n'
 (S/'.assembly.mjs').write_text(js);return cuts
def native(start,end):
 if start<0 or end<=start or end>9395:raise ValueError('expected 0<=start<end<=9395')
 for n in ['shots','evidence','proof']:(P/'output'/n).mkdir(parents=True,exist_ok=True)
 env=dict(os.environ);env.setdefault('EGL_PLATFORM','surfaceless');env.setdefault('ANGLE_DEFAULT_PLATFORM','gl');env.setdefault('LIBGL_ALWAYS_SOFTWARE','1');env.setdefault('LP_NUM_THREADS','2')
 if not env.get('EP09_NODE_DEPS')and not(P/'native/node_modules/node-gles-webgl2').exists():
  subprocess.run(['npm.cmd'if os.name=='nt'else'npm','ci'],cwd=P/'native',check=True)
 subprocess.run(['node',str(P/'native/render.mjs'),'film',str(start),str(end)],env=env,cwd=P,check=True)
 return P/'output/shots'/f'{start:05d}-{end:05d}.mp4'
def main():
 a=argparse.ArgumentParser();a.add_argument('mode',nargs='?',default='preview',choices=['preview','smoke','render','prepare']);a.add_argument('--start',type=int,default=0);a.add_argument('--end',type=int,default=9395);a.add_argument('--port',type=int,default=8099);a.add_argument('--no-open',action='store_true');x=a.parse_args();assemble()
 if x.mode=='prepare':return
 if x.mode=='render':print(native(x.start,x.end));return
 if x.mode=='smoke':
  ref=json.loads((P/'edit/reference-frames.json').read_text());result=[]
  for i in [0,270,3150,3819,5014,7000,9155]:
   n=3 if not i else 1;f=native(i,i+n);s=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v','-show_entries','stream=width,height,avg_frame_rate,nb_read_frames','-of','json',f]))['streams'][0];assert(s['width'],s['height'],s['avg_frame_rate'],int(s['nb_read_frames']))==(1080,1080,'60/1',n)
   frames=[json.loads(l)for l in(P/'output/evidence'/(f.stem+'.jsonl')).read_text().splitlines()];assert len({q['sourceRGBA']for q in frames})==n
   q=frames[0];r=ref[str(i)];assert(q['view'],q['cam'],q['fov'],q['stripMeters'],q['pixels'],q['last3Dpass'])==(r['view'],r['cam'],r['fov'],.04,[2160,2160],r['last3Dpass'])
   result.append(dict(frame=i,camera=q['view'],matches_historical_rgba=q['sourceRGBA']==r['sourceRGBA']))
  print(json.dumps(result,indent=2,ensure_ascii=False));return
 from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
 from functools import partial
 import threading,webbrowser
 with ThreadingHTTPServer(('127.0.0.1',x.port),partial(SimpleHTTPRequestHandler,directory=str(P)))as server:
  url=f'http://127.0.0.1:{server.server_port}/';print(url,flush=True)
  if not x.no_open:threading.Timer(.4,lambda:webbrowser.open(url)).start()
  server.serve_forever()
if __name__=='__main__':main()
