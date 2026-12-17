import base64,functools,http.server,json,os,sys,threading,time,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
base=Path(os.environ['EP08_SCENE']) if 'EP08_SCENE' in os.environ else here/'assets'/'ep07'
out=here/'concept';out.mkdir(exist_ok=True)
shade=(base.parent/'ep07_weak'/'relight.js').read_text()
extra=(base.parent/'ep07_weak'/'remote_rig.js').read_text()+'\n'+(here/'future.js').read_text()
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  name=self.path.split('?')[0]
  if name in ('/main.js','/operator.js'):
   js=(base/'scene'/name[1:]).read_text()
   if name=='/main.js':
    old='  applyWorld(t,viewTime);applyCamera(viewTime);'
    assert js.count(old)==1
    js=js.replace(old,old+'prototypePose(id,t);')
    js='\n'.join([js,shade,extra])
   else:
    js=js.replace('const rot=new T.Quaternion().setFromAxisAngle(V(1,0,0),theta);','const rot=st.handleQ||new T.Quaternion().setFromAxisAngle(V(1,0,0),theta);')
    js=js.replace("torso.rotation.set(-lean,.055+.07*backRow,.018+.01*Math.sin(t*.69),'YXZ');","torso.rotation.set(-lean,st.aimForward?0:.055+.07*backRow,st.aimForward?0:.018+.01*Math.sin(t*.69),'YXZ');")
   js=js.replace('const grip=local.clone().add(V(0,c.gripY,0).applyQuaternion(rot));','const grip=st.handleQ?local.clone():local.clone().add(V(0,c.gripY,0).applyQuaternion(rot));')
   raw=js.encode('utf8')
   self.send_response(200);self.send_header('Content-Type','application/javascript');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw);return
  super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(base/'scene')))
threading.Thread(target=srv.serve_forever,daemon=True).start()
args=['--enable-unsafe-swiftshader','--use-angle=swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage']
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN') or shutil.which('chromium'),args=args)
 p=b.new_page(viewport={'width':1440,'height':1080})
 p.on('pageerror',lambda e:print('pageerror:',e,flush=True))
 p.goto(f'http://127.0.0.1:{srv.server_port}/index.html?t=34')
 p.wait_for_function('!!window.__ready',timeout=50000)
 for key in [k for k in ('roomOriginal','roomNew') if k in sys.argv] or ('roomOriginal','roomNew'):
  a=time.monotonic()
  for j in ([int(sys.argv[sys.argv.index('at')+1])] if 'at' in sys.argv else [69]):
   pic=out/f'{key}-{j:04}.jpg'
   if pic.is_file() and 'new' not in sys.argv: continue
   d=p.evaluate('a=>({capture:window.captureEP06(...a),ergonomics:window.__ergonomics})',[key,102+j/60,100,False])
   measurements=d['ergonomics'];d=d['capture']
   assert (key=='roomOriginal' or measurements) and all(abs(g['shoulderAngle']-90)<.02 and g['indexTowardSocket']>.99 for g in measurements)
   if j>=29:assert all(g['socketErrorMM']<.05 for g in measurements),measurements
   pic.with_suffix('.json').write_text(json.dumps(measurements,indent=1))
   assert d['rigidStuds'] and abs(d['axisErrorDegrees'])<1e-4
   tmp=pic.with_suffix('.tmp');tmp.write_bytes(base64.b64decode(d.pop('jpg')));tmp.rename(pic)
   if 'probe' in sys.argv or j%12==0:print(key,j,round(time.monotonic()-a,2),flush=True)
 b.close()
