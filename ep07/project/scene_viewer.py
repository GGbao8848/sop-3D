"""A local viewer calling the same synthetic native EP07 camera pipeline."""
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial
root=Path(__file__).resolve().parent
scene=root/'ep07'/'scene';weak=root/'ep07_weak'
base=(scene/'main.js').read_text()
patch='  applyWorld(t,viewTime);applyCamera(viewTime);'
assert base.count(patch)==1
base=base.replace(patch,patch+' lightV3(id);seatRemote(id,t);')
base=base.replace("jpg:fit.toDataURL","screenLaptop:remoteQuad('lap'),screenHost:remoteQuad('host'),sightline:sightline(),workcellAudit:auditRemote,screenMask:remoteMask(),jpg:fit.toDataURL")
main='\n'.join([base]+[p.read_text() for p in [root/'ep07'/'newMotion.js',weak/'relight.js',weak/'remote_rig.js']])
viewer=r'''<!doctype html><html lang="zh"><meta charset="utf-8"><title>EP07 模型查看</title>
<style>body{background:#142228;color:#eee;font:16px system-ui;margin:1.2rem}img{width:min(100%,920px);display:block}iframe{width:1440px;height:1080px;position:fixed;left:200vw;top:0}button{margin:.25rem;padding:.5rem;border-radius:.5rem}</style>
<h1>EP07 真实项目用三维模型</h1><p>虚构场景。用当前 3D 几何实时生成所选视角，不包含现场素材。</p><div id="picks"></div><img id="stage"><iframe id="runtime" src="/index.html?t=34"></iframe>
<script>
const runtime=document.querySelector('#runtime'),img=document.querySelector('#stage'),picks=document.querySelector('#picks');
async function show(id){const d=runtime.contentWindow.captureEP06(id,id==='workRelease'?72:112,id==='workRelease'?72:18,false);img.src='data:image/jpeg;base64,'+d.jpg}
for(const [id,t] of Object.entries({releaseWide:'两张桌与顶摄',releaseLaptop:'笔记本',releaseMonitor:'原监视器',releaseWire:'交换机',workRelease:'工位与横放工具'})){const b=document.createElement('button');b.textContent=t;b.onclick=()=>show(id);picks.append(b)}
runtime.onload=()=>{let i=setInterval(()=>{if(runtime.contentWindow.__ready){clearInterval(i);show('releaseWide')}},40)};
</script></html>'''
class Handler(SimpleHTTPRequestHandler):
 def do_GET(self):
  q=self.path.split('?')[0]
  if q in ('/','/main.js'):
   data=(main if q=='/main.js' else viewer).encode()
   self.send_response(200);self.send_header('Content-Type','application/javascript' if q=='/main.js' else 'text/html; charset=UTF-8')
   self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data);return
  super().do_GET()
if __name__=='__main__':
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(scene)))
 print(f'http://127.0.0.1:{server.server_port}',flush=True)
 server.serve_forever()
