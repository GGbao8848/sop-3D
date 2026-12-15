from playwright.sync_api import sync_playwright
import os,sys,base64,json,time,http.server,threading,functools,shutil
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
sv=http.server.ThreadingHTTPServer(('localhost',0),functools.partial(Handler,directory='scene'))
threading.Thread(target=sv.serve_forever,daemon=True).start()
os.makedirs('rush',exist_ok=True);k=0;start=time.time();mode=sys.argv[1]
with sync_playwright() as web:
 b=web.chromium.launch(executable_path=os.environ.get('CHROME_BIN'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage'])
 pg=b.new_page();pg.on('pageerror',lambda e:print(e));pg.on('console',lambda m:print(m.text[:180]) if m.type=='error' else None)
 pg.goto('http://localhost:%s/shots.html?%s'%(sv.server_port,sys.argv[2] if len(sys.argv)>2 else 864));pg.wait_for_function('!!window.shot')
 def one(name,kind,i,v,view):
  global k
  if not os.path.exists('rush/'+name+'.json'):
   ret=pg.evaluate('a=>window.shot(...a)',[kind,i,v,view])
   open('rush/'+name+'.jpg','wb').write(base64.b64decode(ret.pop('jpeg')));json.dump(ret,open('rush/'+name+'.json','w'))
   k+=1
   if k%20==1 or mode=='test':print(name,round(time.time()-start,1),flush=True)
 if mode=='smoke':
  one('plateortho000','plate',0,0,'ortho');one('platetop000','plate',0,0,'top');one('usemacro056','use',0,.56,'macro');one('all_angle000','plate',0,0,'all_angle');one('platemid000','plate',0,0,'mid')
 if mode=='test':
  for i,(kind,v,view) in enumerate([('use',.58,'side'),('use',.58,'top'),('use',.1,'mid'),('use',.56,'macro'),('use',.55,'lamp'),('plate',0,'top'),('orbit',.5,'wide'),('studs',.6,'side'),('inspect',.3,'side'),('use',.3,'ortho'),('wide',.55,'wide'),('use',.65,'mid')]):one('test%02d'%i,kind,0,v,view)
 if mode=='preview' or mode=='render':
  for camera in ['all_top','all_angle','all_side']:one(camera+'000','plate',0,0,camera)
 if mode=='cover':
  for v in ['coverH','coverV']:one(v,'use',0,.57,v)
 if mode=='render':
  for kind,view,v in [('plate','top',0),('plate','mid',0),('plate','ortho',0),('plate','side',0),('wide','wide',0),('orbit','wide',.71),('studs','side',.69),('inspect','side',.47),('use','mid',.08),('use','macro',.56),('use','lamp',.56),('use','lamp',.34)]:
   one(kind+view+f'{int(v*100):03}',kind,0,v,view)
  for i in [0,1,4,2]:
   for view in ['side','top']:
    for j in [12,34,56,90,100]:
     one(f'p{i}{view}{j:03}','use',i,j/100,view)
  for i,view in [(0,'side'),(0,'top'),(2,'side'),(2,'top'),(1,'side'),(4,'side'),(1,'top'),(4,'top')]:
   for j in [0,16,20,24,28,31,40,44,48,52,68,72,76,79,83,86,94,97]:
    one(f'p{i}{view}{j:03}','use',i,j/100,view)
 b.close()
