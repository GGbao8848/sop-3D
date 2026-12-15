"""Final EP06: locked original scene + native 60fps shot samples + same 4-round chat cut."""
import drawing as D
from drawing import *
import multiprocessing as mp
FPS=60
cuts=[0,2.4,4.8,8.4,12.2,17,27.8,32.3,39,45,57,62.4,74.4,83.1,88,94.8,101.5,108.8,116,126.8,138,141.6,144]
PLAN={j['id']:j for j in json.load(open('capture-plan.json',encoding='utf-8'))}
@cache(24)
def src(key,i):
 n=f'rush/{key}-{i:04}'
 pic=cv.imread(n+'.jpg');assert pic is not None,n
 return pic,json.load(open(n+'.json'))
def native(key,i=0,z=1,x=270,y=270,px=270,py=270):
 i=min(PLAN[key]['n']-1,max(0,int(i)));pic,meta=src(key,i)
 a,b=px-z*x,py-z*y
 im=pic.copy() if z==1 and a==0 and b==0 and S==1080 else cv.warpAffine(pic,np.float32([[z*F/2,0,a*F],[0,z*F/2,b*F]]),(S,S),borderMode=cv.BORDER_REPLICATE)
 d={k:np.array(meta[k])*z/2+np.array([a,b]) for k in ('pin','tip','lamp','lower','upper')}
 for n in ('led','t'):d[n]=meta[n]
 d['i']=i
 return im,d
def live(key,q,start,*a):
 # Active window advances exactly one physical source frame per output frame; hold only outside it.
 return native(key,round((q-start)*FPS),*a)
def inspect_view(q,side=False,fixed=False):
 key='side-reference' if side else 'top-reference';_,d0=native(key)
 x,y=d0['pin'][0];im,d=native(key,0,1.31 if side else 1.46,x,y,245,283)
 pin=d['pin'][0];delta=np.array([88,-59] if side else [99,-55])
 pt=pin+delta*(1-ease(q,.72,2.18) if fixed else ease(q,.05,.84))
 if fixed and q>=2.08: ret(im,pt,22,mint,q-2.18,1)
 else:
  line(im,pin+(11,-5),pt+(-9,8),ink,2)
  redbox(im,pt,23,q-1.0)
 circle(im,pin,9,white,2)
 return im,d
@cache(5)
def attachment(i):
 im,_=inspect_view(1.5,i==1)
 return crop(im,141,290)
# Same prior chat composition, typography and four rounds; no old workcell in background or thumbnail.
D.cam=lambda name,*_:native('side-reference' if name=='platemid000' else 'wide-reference')
D.attach_frame=attachment
D.detector=detector
def headmark(im):text(im,'三维模拟',511,29,13,white,'r',edge=1.08);return im
def addcap(im,a,b=None):
 vign(im);text(im,a,29,451 if b else 473,26,white,'l',edge=1.2)
 if b:text(im,b,30,488,16,ice,'l',False,edge=.7)
 return headmark(im)
def status(im,cap):
 text(im,cap,270,492,20,white);text(im,'模拟复核',270,26,13,white,edge=1.05)
def btrack(im,d):
 low,up=d['lower'],d['upper']
 box4(im,min(low[0],up[0])-15,up[1]-9,29+abs(low[0]-up[0]),low[1]-up[1]+17,mint,2,13)
 return im
def tabs(im,d,q):
 for n,i in enumerate((0,1,2,3,5,6,7,8,9,10,11)):
  at=.12+n*.151
  if q<at:continue
  pt=d['pin'][i];x,y=pt;ret(im,pt,10,yellow,q-at)
  rr(im,x-12,y-26,24,15,5,ink);text(im,f'{n+1:02}',x,y-18,11,yellow)
def verify(j,q,dur,kind):
 im=np.full((S,S,3),ink,np.uint8)
 if kind=='intro':
  top,d=native('top-reference',0,1,270,294,270,211);tabs(top,d,q)
  im[:Q(372)]=top[:Q(372)];row(im,[]);status(im,'20 颗里，只查这 11 颗' if q<2.3 else '黄色待查，绿色查过');return im
 key={0:'zero',1:'one',2:'two',4:'four'}[j]
 delay=kind=='delay'
 start=2.82 if delay else .58 if dur<4 else 1.16
 top,td=live(key+'-top',q,start,1.04,270,293,270,248)
 side,sd=live(key+'-side',q,start,1.03,240,265,268,265)
 point=td['pin'][j];trigger=98+j*2.5+.62
 lamp_time=start+trigger-PLAN[key+'-top']['t0']
 if kind=='outside' and q>=lamp_time:
  side,sd=native('four-confirm',0,1.03,240,265,268,265)
 green_time=6.2 if delay else max(start+.85,lamp_time+.27)
 done=q>=green_time
 if j==4:
  if q>=lamp_time:ID(top,point,4,red,q-lamp_time,1,16,True)
  else:ret(top,point,12,white,1)
 else:
  color=mint if done or kind=='repeat' else yellow
  ID(top,point,j,color,q-green_time,j in (1,2),15)
 im[:Q(372)]=top[:Q(372)]
 bx=373 if point[0]<282 else 14
 rr(im,bx-3,36,151,151,6,white);paste(im,side,bx,39,145,145)
 text(im,'亮灯瞬间' if (kind=='outside' or sd['i']==PLAN[key+'-side']['n']-1) and q>lamp_time else '侧视',bx+9,53,12,white,'l',edge=1)
 if sd['led']:circle(im,(bx+130,53),4,red)
 if kind=='repeat':
  yes=[0];desc='再查一遍 01' if not done else '还是 01，不能多算'
 elif kind=='outside':
  yes=[0];desc='这颗不在清单里' if not done else '灯亮了，也不记'
 elif delay:
  yes=[0,1]+([2] if done else [])
  desc='盯住 03' if q<lamp_time else '灯已经亮了' if q<4.18 else '工具已抬起来，03 还是黄的' if not done else '这时才变绿'
  tag(im,'延迟示意 · 非实测',21,346,white,ink,13)
  line(im,(0,368),(540*sat(q/dur),368),mint,2)
 else:
  yes=([0] if j==1 or done else [])+([1] if j==1 and done else [])
  desc=('先检查 01' if not done else '落点正确，灯也亮了') if j==0 else ('再换到 02' if not done else '02 也亮绿了')
 row(im,yes,q-green_time,j if kind in ('pass','delay') else -1)
 status(im,desc);return im
def dual(q):
 when=1.72
 a,ad=live('one-side',q,when,1.2,225,221,275,229)
 b,bd=live('one-top',q,when,1.13,216,291,270,249)
 ret(b,bd['pin'][1],16,mint if q>=when+.70 else yellow,q-when-.66,1)
 m=a.copy();m[:Q(266)]=crop(a,78,266);m[Q(271):]=crop(b,126,269);m[Q(266):Q(271)]=ink
 tag(m,'侧面 · 看灯',23,37);tag(m,'顶部 · 看落点',23,294)
 return addcap(m,'灯亮，也得落在目标上')
def frame(i):
 t=i/FPS;k=int(np.searchsorted(cuts,t,side='right'))-1;q=t-cuts[k];dur=cuts[k+1]-cuts[k]
 if k==0:
  im,d=live('hero',q,0);btrack(im,d)
  text(im,'我带 GPT-6.3 进车间',25,82,30,white,'l',edge=1.5);chip(im,'模型部署',25,467);return headmark(im)
 if k==1:
  im,d=live('lamp',q,.41,1.41,230,211,273,243)
  if d['led']:light(im,d['lamp'],q-.97)
  chip(im,'设备调试',25,467);return headmark(im)
 if k==2:
  im=verify(0,q+.43,dur+.43,'pass');chip(im,'现场验证',25,342);return im
 if k==3:
  im,d=live('hero',q,1.16,1.045,270,270,273,275);btrack(im,d)
  return addcap(im,'上集，先让 AI 认得工具')
 if k==4:
  im,d=inspect_view(q);return addcap(im,'真正的问题：圈没对准','找到工具，还不等于知道查的是哪一颗。')
 if k in (5,9,11,19):return D.chat(q,dur,{5:0,9:1,11:2,19:3}[k])
 if k==6:
  im,d=inspect_view(q,False,True);return addcap(im,'先只修红框里的这一颗','按原画面对照改前和改后。')
 if k==7:
  im,_=inspect_view(1.8);b,_=inspect_view(3.6,False,True)
  x=Q(540*ease(q,.7,2.62));im[:,:x]=b[:,:x]
  if 0<x<S:line(im,(x/F,54),(x/F,419),white,2)
  chip(im,'改后' if q>=2.1 else '改前',26,75)
  return addcap(im,'同一张图，框回到点上','先验证这一处，不把整个画面一起改。')
 if k==8:
  im,_=inspect_view(q,True);return addcap(im,'换到侧面，不能照搬','同一个工件，从这里看的参照不一样。')
 if k==10:
  im,_=inspect_view(q,True,True);return addcap(im,'先复现，再换参照','看不清时，不强行把框吸过去。')
 if k==12:return dual(q)
 if k==13:return verify(0,q,dur,'intro')
 if k in (14,15,16,17,18):
  j,kind={14:(0,'pass'),15:(0,'repeat'),16:(4,'outside'),17:(1,'pass'),18:(2,'delay')}[k]
  return verify(j,q,dur,kind)
 im,d=native('wide-reference' if k==20 else 'wide-end')
 return addcap(im,'这期先到这儿。','下一集，再找哪一步拖慢了。') if k==20 else addcap(im,'小宋在路上')
@cache(26)
def freeze(i):return frame(i).tobytes()
def pack(j):
 t=j/FPS;k=int(np.searchsorted(cuts,t,side='right'))-1;q=t-cuts[k];total=cuts[k+1]-cuts[k]
 hold={4:1.9,6:2.86,7:2.9,8:1.9,10:2.86,13:2.62,14:3.48,15:3.48,16:3.48,17:3.48,20:0.,21:0.}.get(k)
 if k in (5,9,11,19) and q<total-.245:hold=6.2
 if hold is not None and q>=hold:
  return freeze(round((cuts[k]+hold)*FPS))
 return frame(j).tobytes()
def render_piece(i):
 out=f'work/native60-{i:02}.mp4'
 if os.path.exists(out):
  try:
   n=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',out]))
   if n==720:return
  except Exception:pass
 ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{S}x{S}','-r','60','-i','-','-an','-threads',os.getenv('ENC_THREADS','2'),'-c:v','libx264','-preset','veryfast','-crf','18','-maxrate','6000k','-bufsize','12000k','-g','120','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
 for j in range(i*720,(i+1)*720):ff.stdin.write(pack(j))
 ff.stdin.close();assert ff.wait()==0
 print('EDITOR 60FPS SEQUENCE',i+1,'/12',flush=True)
if __name__=='__main__':
 os.makedirs('export',exist_ok=True);os.makedirs('work',exist_ok=True)
 if len(sys.argv)>1 and sys.argv[1]=='still':
  for t in sys.argv[2:]:cv.imwrite(f'export/still{t}.jpg',frame(round(float(t)*FPS)))
  sys.exit()
 pieces=[int(i) for i in os.environ['SEGS'].split(',')] if os.getenv('SEGS') else range(12)
 with mp.Pool(int(os.getenv('JOBS','3'))) as p:p.map(render_piece,pieces,chunksize=1)
 if os.getenv('SEGS'):sys.exit(0)
 open('work/conform.txt','w').write(''.join(f'file native60-{i:02}.mp4\n' for i in range(12)))
 subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','work/conform.txt','-i','score.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','export/EP06_螺柱竖直修正版_1080p60.mp4'],check=True)
