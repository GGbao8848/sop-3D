"""Render a separate two-computer side desk in the exact original scene."""
import base64,functools,http.server,json,os,sys, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(os.getenv('EP07_BASE',Path(__file__).resolve().parent.parent/'ep07')).resolve()
out=Path('rush');out.mkdir(exist_ok=True)
shade=Path('relight.js').read_text()
motion=(base/'newMotion.js').read_text()
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  if self.path.split('?')[0]=='/main.js':
   js=(base/'scene'/'main.js').read_text()
   old='  applyWorld(t,viewTime);applyCamera(viewTime);'
   assert js.count(old)==1
   js=js.replace(old,old+' lightV3(id);seatRemote(id,t);')
   js=js.replace('jpg:fit.toDataURL', "screenLaptop:remoteQuad('lap'),screenHost:remoteQuad('host'),sightline:sightline(),workcellAudit:auditRemote,screenMask:remoteMask(),jpg:fit.toDataURL")
   raw=('\n'.join([js,motion,shade,Path('remote_rig.js').read_text()])).encode('utf8')
   self.send_response(200);self.send_header('Content-Type','application/javascript');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw);return
  super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(base/'scene')))
threading.Thread(target=srv.serve_forever,daemon=True).start()
spec={key:(18,1,112.0,0) for key in ['releaseWide','releaseEst','releaseLaptop','releaseSend','releaseMonitor','releaseWire']}
spec['workRelease']=(72,1,72.0,0)
keys=sys.argv[1:]
args=['--enable-unsafe-swiftshader','--use-angle=swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage']
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN'),args=args)
 p=b.new_page(viewport={'width':1440,'height':1080})
 p.on('pageerror',lambda e:print('pageerror:',e,flush=True))
 p.goto(f'http://127.0.0.1:{srv.server_port}/index.html?t=34')
 p.wait_for_function('!!window.__ready')
 for key in keys:
  cam,n,t0,v=spec[key];a=time.monotonic()
  for j in range(n):
   pic=out/f'{key}-{j:04}.jpg';meta=pic.with_suffix('.json')
   if pic.is_file() and meta.is_file():continue
   d=p.evaluate('a=>window.captureEP06(...a)',[key,t0+v*j/60,cam,False])
   assert d['rigidStuds'] and abs(d['axisErrorDegrees'])<1e-4
   jpg=base64.b64decode(d.pop('jpg'))
   mask=base64.b64decode(d.pop('screenMask'))
   (out/f'{key}-{j:04}-mask.png').write_bytes(mask)
   tmp=pic.with_suffix('.jpg.tmp');tmp.write_bytes(jpg);tmp.replace(pic)
   tmp=meta.with_suffix('.json.tmp');tmp.write_text(json.dumps(d,ensure_ascii=False));tmp.replace(meta)
   if j==0 or (j+1)%30==0 or j==n-1:print(key,j+1,n,round(time.monotonic()-a,2),flush=True)
 b.close()

