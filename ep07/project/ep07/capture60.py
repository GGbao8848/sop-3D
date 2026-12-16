"""Independent WebGL evaluation for every source frame. Native center crop of approved lens."""
import functools,threading,http.server,os,sys,time,json,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
class Handler(http.server.SimpleHTTPRequestHandler):
 def do_GET(self):
  if self.path.split("?")[0]=="/main.js":
   js=Path("scene/main.js").read_text()
   orig="  applyWorld(t,viewTime);applyCamera(viewTime);"
   assert js.count(orig)==1
   js=js.replace(orig,orig+"if(id==='lift')partTrip(Math.round((t-12)*60));if(id==='unclamp')releaseClamp(Math.round((t-12)*60),t);if(id==='carry')transferClamp(Math.round((t-12)*60),t);")
   raw=(js+"\n"+Path("newMotion.js").read_text()).encode("utf8")
   self.send_response(200);self.send_header("Content-Type","application/javascript")
   self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw);return
  super().do_GET()
 def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory='scene'))
threading.Thread(target=srv.serve_forever,daemon=True).start()
lane=int(sys.argv[1]);jobs=[job for job in json.load(open('capture-plan.json')) if job['lane']==lane]
if len(sys.argv)>2:jobs=[job for job in jobs if job['id'] in sys.argv[2:]]
redo=json.load(open(os.environ['REDO_PLAN'])) if os.environ.get('REDO_PLAN') else None
out=Path(os.getenv("RUSH_DIR","rush"));out.mkdir(exist_ok=True)
args=['--enable-unsafe-swiftshader','--use-angle=swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage']
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=args)
 page=browser.new_page(viewport={'width':1440,'height':1080});page.on('pageerror',lambda e:print('[pageerror]',e,flush=True))
 page.goto(f'http://127.0.0.1:{srv.server_port}/index.html?t=34');page.wait_for_function('!!window.__ready')
 for job in jobs:
  start=time.monotonic();n=job['n'];key=job['id']
  for i in (redo.get(key,[]) if redo is not None else range(n)):
   name=out/(key+f'-{i:04}')
   pic=name.with_suffix('.jpg');meta=name.with_suffix('.json')
   if pic.exists() and meta.exists():
    try:
     recovered=json.loads(meta.read_text())
     if redo is None or recovered.get('rigidStuds') is True:continue
    except (ValueError,OSError):pass
   t=job['t0']+i/60
   ret=page.evaluate('a=>window.captureEP06(...a)',[key,t,job['camera'],job.get('view')=='part'])
   jp=pic.with_suffix('.jpg.tmp');mp=meta.with_suffix('.json.tmp')
   jp.write_bytes(base64.b64decode(ret.pop('jpg')));mp.write_text(json.dumps(ret,ensure_ascii=False))
   jp.replace(pic);mp.replace(meta)
   if i in (0,n-1) or (i+1)%30==0:print(key,i+1,'/',n,round(time.monotonic()-start,1),flush=True)
 browser.close()
