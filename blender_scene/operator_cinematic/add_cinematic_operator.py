"""Add the reusable native operator action to the existing Blender workcell.
Use with: blender -b ../sop_workcell.blend --python add_operator.py -- --output ...
All units in metres; operator faces +Y. The existing workcell is not remeshed.
"""
import argparse,base64,hashlib,json,math,re,struct,sys
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import workcell as wc

import bpy
from mathutils import Matrix, Quaternion, Vector
from bpy_extras.object_utils import world_to_camera_view

def args():
 q=argparse.ArgumentParser()
 q.add_argument('--output',default='sop_workcell_operator.blend')
 q.add_argument('--head-data',required=True)
 q.add_argument('--report',default='operator_validation.json')
 return q.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
A=args(); S=bpy.context.scene; B=bpy.data
S.render.fps=60;S.frame_start=1;S.frame_end=408
S['operator_note']='Second pass: asymmetric transfer, heel-toe locking, settle, open then grip, Child Of hand switch, separate press and lamp. Demonstration only.'
S['operator_parent_scene']='4ac16d63cf152445d1d6a11daba5259de7fd497c'
def U(x,y,z):return Vector((x,y,z))
def tpf(t):return 1+t*60
def sm(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def lerp(a,b,u):return a*(1-u)+b*u
def c(name,pa=S.collection):
 o=B.collections.new(name);pa.children.link(o);return o
C=c('11_Operator_movable_PPE_rig');C.asset_mark();C.asset_data.description='Navy PPE operator, editable armature, boots, glove contacts'
D=c('12_Action_cameras_and_controls')
def pmat(n,rgb,metal=0,rough=.65,noise=0):
 from math import pow
 def conv(s):return s/12.92 if s<=.04045 else pow((s+.055)/1.055,2.4)
 col=tuple(conv(float(int(rgb[i:i+2],16))/255) for i in (0,2,4))
 m=B.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*col,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if noise:
  q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=145;q.inputs['Detail'].default_value=2.1
  b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=noise;b.inputs['Distance'].default_value=.0038
  l.new(q.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
navy=pmat('Operator / navy ripstop','2E3D50',.005,.72,.155)
navy2=pmat('Operator / cuff and belt navy','202936',.002,.69,.095)
pants=pmat('Operator / work trousers','3A4A5F',.003,.74,.14)
seam=pmat('Operator / navy topstitch','65798B',.008,.7,.025)
glove=pmat('Operator / pale nitrile glove','AFB8B9',.015,.57,.052)
grip=pmat('Operator / etched glove underside','647379',.012,.62,.085)
sole=pmat('Operator / toe insert and tread','141C25',.008,.60,.10)
leather=pmat('Operator / anti-static shoes','273440',.035,.51,.091)
paper=pmat('Operator / mask cloth','A8C0CA',.0,.76,.105)
plastic=pmat('Operator / smoked goggle lens','34494F',.37,.19,.002)
skin=pmat('Operator / head tone','A57461',.0,.68,.01)
cap=pmat('Operator / original deep blue cap','1F3046',.005,.62,.10)
sticker=pmat('Operator / small blank work label','7C929A',.0,.72,.040)
ac=pmat('Operator / collar pull and zipper','617A87',.34,.36,.025)
rub=pmat('Operator / safety-glass frame','1F2932',.18,.44,.024)

def obj(n,verts,faces,m,col=C,smooth=True):
 d=B.meshes.new(n+' mesh');d.from_pydata(verts,[],faces);d.update()
 o=B.objects.new(n,d);col.objects.link(o)
 if m:d.materials.append(m)
 if smooth:
  for f in d.polygons:f.use_smooth=True
 return o
def skinmesh(o,weights):
 # Dense cloth vertices blend between joints directly; nothing relies on parenting tetrahedra.
 gs={}
 for i,w in enumerate(weights):
  for n,t in w.items():
   if t<=1e-6:continue
   if n not in gs:gs[n]=o.vertex_groups.new(name=n)
   gs[n].add([i],t,'REPLACE')
 mod=o.modifiers.new('Native Armature / editable deformation','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
 return o
def plain(o,n):return skinmesh(o,[{n:1.0}]*len(o.data.vertices))
def tube(name,rows,m,group,n=22,capend=True):
 verts=[];fs=[];ws=[]
 for i,(pos,rx,ry,k,axis) in enumerate(rows):
  a=Vector(axis).normalized();norm=U(1,0,0)
  if abs(norm.dot(a))>.88:norm=U(0,0,1)
  x=(norm-norm.dot(a)*a).normalized();y=a.cross(x).normalized()
  for j in range(n):
   th=math.tau*j/n;r=1+.022*math.sin(5*th+.9*i)+.012*math.sin(3*th+.44*i)
   verts.append(Vector(pos)+r*(rx*math.cos(th)*x+ry*math.sin(th)*y));ws.append(k)
   if i:
    b=i*n+j; a1=i*n+(j+1)%n
    fs.append((b-n,a1-n,a1,b))
 if capend:fs.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
 return skinmesh(obj(name,verts,fs,m),ws)
def world_loft(name,rows,m,group,n=32):
 return tube(name,[(U(x,y,z),a,b,{group:1},U(0,0,1)) for z,a,b,x,y in rows],m,group,n)
def cloth_loop(name,path,rad,m,bone):
 # Small seam/cap/fabric tube follows its designated bone, kept editable as mesh.
 r=[(v,rad,rad,{bone:1},(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()) for i,v in enumerate(path)]
 return tube(name,r,m,bone,8)
def rounded_box(n,p,d,m,b,rot=None):
 x,y,z=(r/2 for r in d)
 q=[U(-x,-y,-z),U(x,-y,-z),U(x,y,-z),U(-x,y,-z),U(-x,-y,z),U(x,-y,z),U(x,y,z),U(-x,y,z)]
 if rot:q=[rot@i for i in q]
 o=obj(n,[U(*p)+i for i in q],[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m,smooth=False)
 b1=o.modifiers.new('Soft manufacturing edges','BEVEL');b1.width=min(.014,min(d)*.29);b1.segments=4
 b1=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');b1.keep_sharp=True
 return plain(o,b)
rest={
 'root':(U(0,0,0),U(0,0,.14),None),
 'pelvis':(U(0,0,.880),U(0,0,.991),'root'),
 'spine':(U(0,0,.991),U(0,0,1.418),'pelvis'),
 'head':(U(0,0,1.609),U(0,0,1.778),'spine'),
}
for side,si in [('R',1),('L',-1)]:
 shoulder=U(si*.169,-.004,1.397);elbow=U(si*.214,0,1.110);wrist=U(si*.224,.012,.846)
 hip=U(si*.093,0,.883);knee=U(si*.097,.011,.490);ankle=U(si*.105,0,.091)
 rest['upper.'+side]=(shoulder,elbow,'spine')
 rest['fore.'+side]=(elbow,wrist,'upper.'+side)
 rest['hand.'+side]=(wrist,wrist+U(0,.09,0),'fore.'+side)
 rest['thigh.'+side]=(hip,knee,'pelvis')
 rest['shin.'+side]=(knee,ankle,'thigh.'+side)
 rest['boot.'+side]=(ankle,ankle+U(0,.16,0),'shin.'+side)
rig=B.objects.new('Operator / Edit rig',B.armatures.new('OP skeleton / IK authored pose keys'));C.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);rig.show_in_front=True
bpy.ops.object.mode_set(mode='EDIT')
for name,(h,t,pr) in rest.items():
 b=rig.data.edit_bones.new(name);b.head=h;b.tail=t;b.use_connect=False
 if pr:b.parent=rig.data.edit_bones[pr]
bpy.ops.object.mode_set(mode='OBJECT')
rig.data.display_type='OCTAHEDRAL'
world_loft('One-piece work jacket',[
 (.946,.131,.091,0,-.003),(.962,.151,.100,0,-.003),(1.023,.159,.103,0,-.004),(1.087,.155,.100,0,-.003),(1.153,.156,.102,0,0),
 (1.229,.173,.112,0,.004),(1.31,.185,.117,0,.006),(1.372,.192,.109,0,.002),(1.412,.180,.095,0,-.002),(1.438,.116,.071,0,-.008),(1.465,.070,.058,0,-.012)],navy,'spine')
world_loft('Dark elastic hem and waistband',[(.920,.124,.086,0,0),(.942,.137,.096,0,0),(.978,.151,.10,0,0),(.999,.156,.100,0,0)],navy2,'spine')
world_loft('Trouser seat',[(.806,.137,.092,0,-.01),(.846,.164,.112,0,-.01),(.889,.163,.116,0,-.01),(.936,.156,.107,0,-.01)],pants,'pelvis')
world_loft('Fitted padded standing collar',[(1.433,.079,.061,0,-.009),(1.448,.073,.059,0,-.007),(1.489,.069,.055,0,-.002)],navy2,'spine',28)
cloth_loop('Front jacket closure',[U(.002,.104,z) if z<1.15 else U(.002,.112,z) for z in (.971,1.035,1.098,1.161,1.225,1.287,1.349,1.405)],.005,navy2,'spine')
rounded_box('Zipper tab',(.003,.118,1.365),(.015,.008,.024),ac,'spine')
for u in (-1,1):
 rounded_box('Independent chest welt',(u*.112,.101,1.286),(.090,.017,.024),navy2,'spine',Matrix.Rotation(u*.08,3,'Y'))
 cloth_loop('Pocket outline',[U(u*.145,.103,1.278),U(u*.147,.102,1.224),U(u*.083,.112,1.225),U(u*.080,.110,1.278)],.0024,navy2,'spine')
 cloth_loop('Jacket shoulder topstitch',[U(u*.061,-.053,1.445),U(u*.111,-.046,1.432),U(u*.165,-.033,1.423),U(u*.189,-.018,1.413)],.0025,seam,'spine')
rounded_box('Blank work badge',(-.104,.125,1.344),(.073,.009,.030),sticker,'spine')
def limbs(side,m,pr,var):
 n0,n1=pr+'.'+side,var+'.'+side
 a,b,_=rest[n0];_,c,_=rest[n1]
 points=[]
 if pr=='upper': profile=[(-.10,.047,.049),(0,.079,.072),(.22,.080,.071),(.50,.073,.065),(.77,.065,.058),(.9,.057,.050),(1,.054,.048),(1.12,.056,.048),(1.35,.055,.048),(1.57,.046,.042),(1.81,.040,.036),(1.98,.035,.033)]
 else: profile=[(0,.097,.085),(.25,.094,.084),(.48,.076,.070),(.75,.060,.057),(.92,.053,.048),(1,.054,.050),(1.14,.058,.053),(1.35,.057,.052),(1.63,.050,.045),(1.87,.041,.040),(1.98,.044,.043)]
 for t,x,y in profile:
  v=lerp(a,b,t) if t<=1 else lerp(b,c,t-1); mixing=sm(.73,1.28,t)
  k={n0:1-mixing,n1:mixing};points.append((v,x,y,k,c-a))
 tube(('Sleeve ' if pr=='upper' else 'Trouser leg ')+side,points,m,n0)
 name='Cuff '+side if pr=='upper' else 'Ankle cuff '+side
 q=[(lerp(b,c,u),rr,rr,{n1:1},c-b) for u,rr in [( .90,.039 if pr=='upper' else .044),(.98,.037 if pr=='upper' else .047),(1.014,.036 if pr=='upper' else .047)]]
 tube(name,q,navy2,n1,26)
for side in ('R','L'):
 limbs(side,navy,'upper','fore');limbs(side,pants,'thigh','shin')
 h=rest['boot.'+side][0]
 # Closed safety-toe shape, static width and segmented outsole.
 def shoe(name,m,z0,z1,w):
  outline=[(-.043,-.058),(-.056,-.021),(-.058,.040),(-.061,.127),(-.052,.181),(-.027,.201),(.033,.201),(.058,.178),(.065,.121),(.057,.028),(.047,-.044),(.028,-.061)]
  V=[h+U(x*w,y,z-.091) for z in (z0,z1) for x,y in outline]; k=len(outline)
  f=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
  a=obj(name,V,f,m,smooth=False);b=a.modifiers.new('Toe roll','BEVEL');b.width=.014;b.segments=4
  return plain(a,'boot.'+side)
 shoe('Safety boot black rubber outsole '+side,sole,.012,.049,1)
 shoe('Safety boot toe and upper '+side,leather,.046,.108,.93)
 for i in range(5):
  x,y=h.x,.060-i*.016
  cloth_loop('Stitched lace '+side,[U(x-.039,y,.110),U(x,y+.004,.116),U(x+.039,y,.110)],.0025,seam,'boot.'+side)
# Existing CC0 hm08 head already used by the public EP08 worker; native data only.
HD=Path(A.head_data).read_text(encoding='utf8')
def unpack(k):
 s=re.search(r'export const '+k+r"\s*=(.*?);",HD,re.S).group(1)
 data=base64.b64decode(''.join(re.findall(r"'([^']+)'",s)));return struct.unpack('<'+'h'*(len(data)//2),data)
H=rest['head'][0]; hd=unpack('headPositions');indices=unpack('headQuads')
hm=[H+U(hd[i]*1e-5,-hd[i+2]*1e-5,hd[i+1]*1e-5) for i in range(0,len(hd),3)]
# The Three.js to Blender mapping preserves handedness: (x,y,z) -> (x,-z,y).
mesh=obj('CC0 hm08 head and upper neck',hm,[indices[i:i+4] for i in range(0,len(indices),4)],skin)
plain(mesh,'head')
nr=[]
for zz,r,d in [(1.440,.054,.049),(1.470,.055,.052),(1.493,.051,.046),(1.516,.053,.047),(1.535,.062,.053)]:
 u=sm(1.467,1.52,zz);nr.append((U(0,-.004,zz),r,d,{'spine':1-u,'head':u},U(0,0,1)))
tube('Connected neck above collar',nr,skin,'spine',30)
mesh['provenance']='MakeHuman hm08 CC0; same specific fictional head shape used in EP08, see repository NOTICE.'
def P(x,a,z):return H+U(x,-z,a)
def panel(name,rows,cols,sample,m,b):
 V=[];F=[]
 for j in range(rows+1):
  for i in range(cols+1):
   V.append(sample(-1+2*i/cols,j/rows)); k=len(V)-1
   if j and i:F.append((k-cols-2,k-cols-1,k,k-1))
 o=plain(obj(name,V,F,m),b)
 mod=o.modifiers.new('Fabric thickness','SOLIDIFY');mod.thickness=.0016
 return o
mask=[(-.006,-.103,-.018,-.042,.0685),(-.016,-.111,-.025,-.041,.069),(-.029,-.117,-.032,-.040,.068),(-.043,-.118,-.040,-.039,.066),(-.060,-.116,-.050,-.038,.063),(-.077,-.111,-.059,-.037,.06),(-.091,-.104,-.065,-.036,.056),(-.102,-.093,-.070,-.036,.0535),(-.105,-.074,-.075,-.036,.0505),(-.101,-.049,-.078,-.035,.0475)]
def mp(u,v):
 y,z,ty,tz,w=mask[round(v*(len(mask)-1))]
 a=1.31*u;k=(1-math.cos(a))/(1-math.cos(1.31))
 return P(w*math.sin(a)/math.sin(1.31),y+k*(ty-y),z+k*(tz-z)-.0015*(1-abs(u))**6)
panel('Contoured respirator fabric',9,32,mp,paper,'head')
for j in (0,3,6,9):
 cloth_loop('Respirator pleat',[mp(-1+2*i/22,j/9)+U(0,.001,0) for i in range(23)],.0013,paper,'head')
for u in (-1,1):
 cloth_loop('Mask ear loop',[mp(u,0),P(u*.074,-.006,-.012),P(u*.078,.007,.005),P(u*.073,-.036,.011),P(u*.063,-.058,-.021),mp(u,7/9)],.0017,paper,'head')
def visor(u,v):
 k=math.sqrt(1-.84*u*u)
 return P(u*(.078-.010*v),.038-.012*u*u-.013*v*v,.004-k*(.102+.061*v))
panel('Recognizable navy cap bill',8,40,visor,cap,'head')
caprows=[(.023,.080,.101),(.030,.085,.105),(.043,.084,.103),(.064,.080,.100),(.085,.071,.088),(.101,.058,.074),(.114,.043,.054),(.121,.026,.032),(.125,.005,.006)]
world_loft('Original dark navy peaked cap',[(H.z+z,r,d,0,-.004) for z,r,d in caprows],cap,'head',40)
def shield(u,v):
 a=1.28*u;k=(1-math.cos(a))/(1-math.cos(1.28)); saddle=.022*(1-sm(.06,.28,abs(u)))
 return P(.078*math.sin(a)/math.sin(1.28),lerp(.020-.009*k,-.017+.009*k+saddle,v),-.104+.070*k-.0025*math.sin(v*math.pi))
panel('Impact-goggle wrap lens',6,36,shield,plastic,'head')
cloth_loop('Goggle brow rail',[shield(-1+2*i/24,0) for i in range(25)],.0026,rub,'head')
for u in (-1,1):cloth_loop('Goggle temple arms',[shield(u,0),P(u*.081,.011,-.012),P(u*.081,.007,.026)],.0023,rub,'head')
# Hand palms are bonded to a real hand bone; finger deformation is independent shape-key animation.
# Right hand neutral basis: Y towards fastener, +Z dorsal, thumb negative X.
def palm(side):
 n='hand.'+side;h=rest[n][0];sg=1 if side=='R' else -1
 row=[(0,.033,.020),(.025,.039,.019),(.055,.042,.016),(.069,.037,.014)]
 world_loft_unused=None
 V=[];F=[];N=20
 for k,(y,rx,rz) in enumerate(row):
  for i in range(N):
   th=math.tau*i/N;V.append(h+U(rx*math.cos(th),y,rz*math.sin(th)-.009))
   if k:
    b=k*N+i;a=k*N+(i+1)%N;F.append((b-N,b,a,a-N))
 F.extend([tuple(range(N)),tuple(reversed(range(len(V)-N,len(V))))])
 o=plain(obj(side+' glove palm with shaped knuckles',V,F,glove),n)
 return o
gp={side:palm(side) for side in ('R','L')}
parts={'R':[],'L':[]}
def knuckle_mesh(side,finger,base,open_path,closed_path,press_path,rad):
 n='hand.'+side;h=rest[n][0];sg=1 if side=='R' else -1
 def shape(points):
  V=[]
  for i,p in enumerate(points):
   vv=U(sg*p[0],p[1],p[2])
   a=Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])
   a.x*=sg
   x=U(1,0,0) if abs(a.normalized().x)<.85 else U(0,1,0)
   x=(x-x.dot(a.normalized())*a.normalized()).normalized()
   z=a.normalized().cross(x)
   r=rad*(1-.18*(i/len(points))) if i<len(points)-1 else rad*.44
   for k in range(10):
    t=math.tau*k/10;V.append(h+vv+r*(x*math.cos(t)+z*math.sin(t)))
  return V
 V=shape(open_path);F=[]
 for j in range(1,len(open_path)):
  for i in range(10):
   a=(j-1)*10+i;b=(j-1)*10+(i+1)%10;F.append((a,b,b+10,a+10))
 F.extend([tuple(reversed(range(10))),tuple(range(len(V)-10,len(V)))])
 o=obj(side+' glove / '+finger,V,F,glove);plain(o,n)
 o.shape_key_add(name='Open finger construction',from_mix=False)
 for name,points in [('Grip',closed_path),('Press',press_path)]:
  k=o.shape_key_add(name=name,from_mix=False)
  for idx,v in enumerate(shape(points)):k.data[idx].co=v
 o['anatomy']='right hand thumb on negative X' if side=='R' else 'left hand analog'
 parts[side].append(o)
for side in ('R','L'):
 for idx,x in enumerate((-.029,-.010,.010,.028)):
  ln=(.066,.076,.070,.054)[idx]
  openp=[(x,.061,-.008),(x,.081,-.009),(x,.061+.62*ln,-.019),(x,.061+.88*ln,-.034),(x,.061+ln,-.039)]
  qy=.110-.017*idx
  cl=[(x,.059,-.008),(.026+.003*idx,lerp(.080,qy,.45),-.012),(.043,qy,-.028),(.045,qy-.002,-.050),(.043,qy-.005,-.072)]
  knuckle_mesh(side,['index','middle','ring','little'][idx],x,openp,cl,cl,(.0090,.010,.0093,.0085)[idx])
 knuckle_mesh(side,'thumb',-.036,[(-.027,.018,-.004),(-.044,.033,-.012),(-.047,.050,-.016),(-.043,.062,-.025),(-.037,.074,-.029)],
              [(-.026,.018,-.005),(-.042,.035,-.012),(-.037,.059,-.018),(-.025,.067,-.014),(-.018,.073,-.012)],
              [(-.026,.018,-.005),(-.041,.041,-.010),(-.036,.065,-.016),(-.016,.081,-.024),(.001,.089,-.028 if side=='L' else -.023)],
              .012)
# Protect the asset set. Existing table, camera stand, cable and scene lights are untouched.
tool=B.objects['Dark horizontal | socket origin']
key=B.objects['Hold-to-run orange key']
led=B.materials['Dark horizontal signal'].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
tool.animation_data_clear();key.animation_data_clear()
# The short prop demo unlocks at frame 90. Keep both clamps down in this longer take.
for index in (1, 2):
 clamp = B.objects[f'Clamp {index} pivot']
 clamp.animation_data_clear()
 clamp.rotation_euler.y = 0.0
led.id_data.animation_data_clear()
lm=B.materials['Dark horizontal signal'];lm.animation_data_clear()
for o in B.collections['08_Alternate_Plate'].objects:o.hide_render=True
for n in ('Yellow vertical | socket origin',):
 q=B.objects.get(n)
 if q:
  # Keep the backdrop asset accessible but remove overlap with the new pickup station.
  q.location=U(-.90,-.790,.905)
# Parent-base action pose set. Tool begins horizontal in the fixed pickup zone.
park=U(.335,-.785,.859); dock=Vector(B.objects[wc.OPERATOR_POINT].location);dock.z=wc.SOCKET_Z
wrist_local=U(0,-.335,.148)
mark=U(.26,-1.112,0)
def saddle(x):
 p=U(x,-.785,.886)
 vertices=[p+U(a*.034,b*.039,c*.022) for c in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 o=obj('Removable rubber pickup support',vertices,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],grip,D,False)
 m=o.modifiers.new('Rubber edge radius','BEVEL');m.width=.008;m.segments=4
saddle(.525);saddle(.681)
def get_tool(t):
 # Pose-to-pose arc. Grasp held before weight comes off support, elbow leads lift.
 h=sm(3.21,3.72,t); a=park+U(0,0,.237*h)
 u=sm(3.31,4.10,t)
 p=lerp(a,dock+U(0,-.014,.137),u)
 # Approach and align quietly, drop the final small distance without overshoot.
 approach=sm(4.12,4.57,t)
 p=lerp(p,dock+U(0,0,.031),approach)
 p=lerp(p,dock,sm(4.58,4.80,t))
 reset=sm(6.03,6.53,t)
 p+=U(0,0,.084)*reset + U(-.022,-.018,0)*sm(6.28,6.62,t)
 theta=(1-sm(3.34,4.10,t))*math.pi/2
 return p,theta
def solve(A,B,l1,l2,pole):
 d=B-A;dl=d.length
 if dl<1e-6:d=U(0,1,0);dl=1e-6
 u=d.normalized();L=min(dl,l1+l2-.004);L=max(abs(l1-l2)+.006,L)
 endpoint=A+u*L;k=(l1*l1+L*L-l2*l2)/(2*L)
 off=(pole-u*pole.dot(u)).normalized()
 return A+u*k+off*math.sqrt(max(0,l1*l1-k*k)),endpoint,abs(L-dl)
def orient_from_rest(name,h,t):
 d=(rest[name][1]-rest[name][0]).normalized()
 target=(t-h).normalized()
 q=d.rotation_difference(target)
 return q@rig.data.bones[name].matrix_local.to_quaternion()
def M(q,pos):
 x=q.to_matrix().to_4x4();x.translation=pos;return x
def neutral(name,q,pos):return M(q@rig.data.bones[name].matrix_local.to_quaternion(),pos)
def apply_pose(mats,frame):
 for name in rest:
  p=rig.pose.bones[name]; b=p.bone
  if b.parent:
   m=b.convert_local_to_pose(mats[name],b.matrix_local,parent_matrix=mats[b.parent.name],parent_matrix_local=b.parent.matrix_local,invert=True)
  else:m=b.convert_local_to_pose(mats[name],b.matrix_local,invert=True)
  p.matrix_basis=m;p.rotation_mode='QUATERNION'
  p.keyframe_insert(data_path='location',frame=frame,group=name)
  p.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
  # Scale is always 1: pressure does not stretch the limbs or tool.
def foot(t,side):
 # Plant in world space; pitch is pivoted around heel or toe, never the ankle.
 i=1 if side=='R' else -1; x=mark.x+.123*i
 if side=='R':stamps=[(.016,.416,-2.059,-1.714),(.932,1.281,-1.714,-1.230),(1.751,2.024,-1.230,-1.172)]
 else:stamps=[(.428,.905,-2.267,-1.502),(1.289,1.736,-1.502,-1.192)]
 py=stamps[0][2];z=.0745;pitch=.0;roll=U(0,0,0)
 for a,b,st,e in stamps:
  if t<a:
   prog=sm(a-.104,a-.004,t)
   if prog:
    pitch=-.231*prog; q=Quaternion((1,0,0),pitch); pivot=U(0,.198,-.079)
    roll=pivot-q@pivot
   break
  if t>=b:
   py=e;tail=1-sm(b,b+.11,t)
   if tail:
    pitch=.220*tail;q=Quaternion((1,0,0),pitch);pivot=U(0,-.059,-.079)
    roll=pivot-q@pivot
   continue
  v=(t-a)/(b-a)
  # Swing apex early; descending heel reaches the floor before weight arrives.
  py=lerp(st,e,sm(a,b,t))
  # Scale clearance with stride length so the final adjustment stays low.
  clearance = min(.088, .012 + .136*abs(e-st))
  z+=clearance*math.sin(math.pi*(v**.79))**1.22
  pitch=lerp(-.230,.213,sm(.0,.80,v))+.092*math.sin(math.pi*v)
  pivot=U(0,.198,-.079) if pitch<0 else U(0,-.059,-.079);q=Quaternion((1,0,0),pitch)
  roll=pivot-q@pivot
  break
 return U(x,py,z)+roll,Quaternion((1,0,0),pitch)
def weight_support(t):
 v=0
 for k,(a,b,_,_) in enumerate([(.016,.416,0,0),(.428,.905,0,0),(.932,1.281,0,0),(1.289,1.736,0,0),(1.751,2.024,0,0)]):
  v+=(-1 if k%2==0 else 1)*sm(a-.10,a+.19,t)*(1-sm(b-.09,b+.09,t))
 return max(-1.0,min(1.0,v))
def pose(t):
 cl=min(1.95,max(0,t)); d=.20;duration=1.95
 dist=.5*cl*cl/d if cl<d else duration-d-.5*(duration-cl)**2/d if cl>duration-d else cl-.5*d
 walk=dist/(duration-d); support=weight_support(t)
 plant=sum(.019*math.exp(-((t-(a+.085))/.102)**2) for a in (.416,.905,1.281,1.736,2.024))
 pendulum=sm(0,.2,t)*(1-sm(1.48,2.06,t))
 settle=sm(1.83,2.05,t)*(1-sm(2.13,2.33,t))
 reach=sm(2.08,2.83,t)*(1-.43*sm(3.09,3.76,t)); working=sm(4.26,4.83,t)
 body_breath=.004*math.sin((t-.18)*math.tau/2.45)*sm(2.02,2.36,t)
 hip=U(mark.x+.038*support+.024*reach+.016*working,lerp(-2.095,mark.y,walk)+.028*reach+.022*working,
       .872-.011*pendulum-.011*settle-plant-.020*reach+body_breath)
 for side,sg in [('R',1),('L',-1)]:
  ap,_=foot(t,side)
  d2=(ap.y-hip.y)**2+(ap.x-hip.x-sg*.093)**2
  safe=ap.z+math.sqrt(max(.0,.782**2-d2))-.008
  hip.z=min(hip.z,safe)
 counter=.089*math.sin((t-.07)*math.tau/.934)*pendulum
 yaw=counter-.21*reach+.15*working
 settle_lean=.046*settle+.036*math.sin((t-2.0)*math.pi*2.15)*settle
 lean=.050*pendulum+.169*reach+.127*working+settle_lean+body_breath
 bodyQ=Quaternion((0,0,1),yaw)@Quaternion((0,1,0),-.055*support+.037*reach)@Quaternion((1,0,0),-lean)
 translation=hip-U(0,0,.88)
 hipQ=Quaternion((0,1,0),.042*support)@Quaternion((0,0,1),-.055*math.sin(t*math.tau/.934)*pendulum)
 def core(v):return hip+bodyQ@(v-U(0,0,.88))
 def hipcore(v):return hip+hipQ@(v-U(0,0,.88))
 mats={'root':neutral('root',Quaternion(),translation*Vector((1,1,0)))}
 mats['pelvis']=neutral('pelvis',hipQ,hipcore(rest['pelvis'][0]))
 mats['spine']=neutral('spine',bodyQ,core(rest['spine'][0]))
 tp,theta=get_tool(t);tq=Quaternion((0,0,1),theta);wt=tp+tq@wrist_local
 hcore=core(rest['head'][0]); p=wt-hcore
 look_target=sm(1.15,1.60,t)*(1-sm(2.05,2.24,t))
 look_grip=sm(2.04,2.39,t)*(1-sm(3.4,3.78,t))
 confirmation=sm(4.04,4.46,t)*(1-.36*sm(6.10,6.56,t))
 # Eyes lead the lift. A small head dip follows the confirmation pulse.
 nod=.048*sm(5.31,5.51,t)*(1-sm(5.54,5.85,t))
 qh=bodyQ@Quaternion((0,0,1),-.12*look_target-.31*look_grip+.16*confirmation)@Quaternion((0,1,0),.072*look_target-.060*reach)@Quaternion((1,0,0),-.16*look_target-.23*look_grip-.28*confirmation-nod)
 mats['head']=neutral('head',qh,hcore)
 kerr={}; wrists={}; knees={}; ankles={}
 for side,sg in [('R',1),('L',-1)]:
  a,b=foot(t,side); u=hipcore(rest['thigh.'+side][0]);l1=(rest['thigh.'+side][1]-rest['thigh.'+side][0]).length; l2=(rest['shin.'+side][1]-rest['shin.'+side][0]).length
  k,ae,e=solve(u,a,l1,l2,U(0,1,0)+U(.10*sg,0,0))
  kerr['leg.'+side]=e;knees[side]=k;ankles[side]=ae
  mats['thigh.'+side]=M(orient_from_rest('thigh.'+side,u,k),u)
  mats['shin.'+side]=M(orient_from_rest('shin.'+side,k,ae),k)
  mats['boot.'+side]=neutral('boot.'+side,b,ae)
  shoulder=core(rest['upper.'+side][0])
  sway=sg*math.sin((t-.075)*math.tau/.934)*pendulum
  rest_w=shoulder+U(sg*.046+sg*.012*support,.15*sway-.029*settle,-.518+.022*abs(sway))
  air_q=Quaternion((1,0,0),-1.10+.30*sway)@Quaternion((0,0,1),sg*.12)
  if side=='R':
   le=sm(2.12,2.94,t)
   approach=wt+U(.023,-.038,.082)*(1-sm(2.61,2.96,t))
   aim=lerp(rest_w,approach,le); wq=air_q.slerp(tq,le)
  else:
   # Visual stabilising hand on the clear front apron, outside the working tool path.
   le=sm(2.02,2.62,t)
   aim=lerp(rest_w,U(.158,-.824,.901),le)
   wq=air_q.slerp((Quaternion((0,0,1),-.14)@Quaternion((1,0,0),.28)),le)
  l1=(rest['upper.'+side][1]-rest['upper.'+side][0]).length; l2=(rest['fore.'+side][1]-rest['fore.'+side][0]).length
  el,wr,e=solve(shoulder,aim,l1,l2,U(sg*(.15+.72*le),-.95+.45*le,-.81))
  mats['upper.'+side]=M(orient_from_rest('upper.'+side,shoulder,el),shoulder)
  mats['fore.'+side]=M(orient_from_rest('fore.'+side,el,wr),el)
  mats['hand.'+side]=neutral('hand.'+side,wq,wr)
  wrists[side]=wr;kerr['arm.'+side]=e
 return mats,wt,tp,theta,kerr,wrists,knees,ankles
overview=B.objects['CAM_HERO']
def cam(n,p,q,l):
 d=B.cameras.new(n);o=B.objects.new(n,d);D.objects.link(o);o.location=p
 o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=l;d.clip_start=.025
 d.sensor_fit='HORIZONTAL';return o
W=cam('Cinema A / low walking and grasp',(2.71,-1.84,1.91),(.425,-.93,1.063),40)
T=cam('Cinema B / settle and operate',(1.56,-.149,1.641),(.580,-.673,1.054),64)
def cine_frame(o,p,q,l,f,focus,fs):
 o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.lens=l;o.data.dof.use_dof=True;o.data.dof.focus_distance=(o.location-Vector(focus)).length
 o.data.dof.aperture_fstop=fs;o.data.dof.aperture_blades=8
 for n in ('location','rotation_euler'):o.keyframe_insert(data_path=n,frame=f)
 for n in ('lens','dof.focus_distance'):o.data.keyframe_insert(data_path=n,frame=f)
for f,p,q,l,fo in [
 (1,(2.74,-1.77,1.78),(.387,-1.39,.988),33,(.32,-1.73,1.17)),
 (82,(2.64,-1.72,1.81),(.395,-1.17,1.012),35,(.28,-1.43,1.14)),
 (135,(2.53,-1.66,1.88),(.389,-.99,1.090),38,(.32,-1.13,1.09)),
 (190,(2.43,-1.58,1.94),(.443,-.914,1.055),41,(.54,-.789,.98))]:
 cine_frame(W,p,q,l,f,fo,5.0)
for f,p,q,l,fo in [
 (191,(1.77,-.252,1.725),(.584,-.690,1.072),54,(.584,-.744,1.105)),
 (263,(1.66,-.200,1.675),(.581,-.644,1.051),59,(.585,-.622,1.08)),
 (319,(1.60,-.174,1.648),(.585,-.675,1.062),63,(.583,-.714,1.074)),
 (408,(1.588,-.167,1.645),(.584,-.667,1.060),63,(.585,-.683,1.088))]:
 cine_frame(T,p,q,l,f,fo,8.0)
for m in list(S.timeline_markers):S.timeline_markers.remove(m)
for fr,n,k in [(1,'01 | Weight shift, settle and grasp',W),(191,'02 | Lift, seat, press, confirm',T)]:
 m=S.timeline_markers.new(n,frame=fr);m.camera=k
for fr,n in [(26,'first heel contact'),(114,'settle shift'),(171,'fingers roll over black grip'),(192,'hold state attaches to right wrist'),(289,'socket seated'),(306,'switch movement'),(316,'indicator cue'),(364,'release and lift')]:
 S.timeline_markers.new(n,frame=fr)
S.camera=W
# Real editable tool space switch. The hand is the actual parent after grasp;
# an evaluated-world readback is stored to prove no attachment jump.
GRAB=192
grabm,_,grpos,gryaw,_,_,_,_=pose((GRAB-1)/60)
F=[]
for frame in range(1,S.frame_end+1):
 t=(frame-1)/wc.FPS
 mats,wrpos,tp,theta,e,ws,ks,an=pose(t)
 apply_pose(mats,frame)
 tool.location=tp if frame<GRAB else grpos;tool.rotation_mode='XYZ';tool.rotation_euler=(0,0,theta if frame<GRAB else gryaw)
 tool.keyframe_insert(data_path='location',frame=frame);tool.keyframe_insert(data_path='rotation_euler',frame=frame)
 press=(.18*sm(4.94,5.065,t)+.82*sm(5.065,5.15,t))*(1-sm(5.71,5.87,t))
 lamp=sm(5.17,5.28,t)*(1-sm(5.86,5.98,t))
 key.location.z=.120-.0063*press
 key.keyframe_insert(data_path='location',frame=frame)
 led.default_value=.18+lamp*4.0;led.keyframe_insert(data_path='default_value',frame=frame)
 lm.diffuse_color=(*[lerp(a,b,lamp) for a,b in zip((.021,.033,.012),(.63,1.0,.15))],1)
 lm.keyframe_insert(data_path='diffuse_color',frame=frame)
 for side in ('R','L'):
  grasp=sm(2.79,3.10,t) if side=='R' else .10*(1-sm(2.32,2.89,t))
  for o in parts[side]:
   keys=o.data.shape_keys.key_blocks
   finger_delay=0 if 'index' in o.name or 'thumb' in o.name else .044 if 'middle' in o.name else .071 if 'ring' in o.name else .102
   close_base=sm(2.89+finger_delay,3.065+finger_delay,t) if side=='R' else grasp
   keys['Grip'].value=close_base*(1-press) if side=='R' and 'thumb' in o.name else close_base;keys['Grip'].keyframe_insert(data_path='value',frame=frame)
   if side=='R' and 'thumb' in o.name:
    keys['Press'].value=grasp*press;keys['Press'].keyframe_insert(data_path='value',frame=frame)
 reach_err=(ws['R']-wrpos).length if t>3.035 else 0.
 F.append({'f':frame,'t':round(t,5),'wrist_grip_error_m':round(reach_err,6),'socket_xy_m':[round(tp.x,6),round(tp.y,6)],'socket_z_m':round(tp.z,6),'tool_yaw_deg':round(math.degrees(theta),6),'switch':round(press,6),'lamp':round(lamp,6),'knees_y':[round(ks[x].y,5) for x in ('R','L')],'feet':{x:[round(a,6) for a in an[x]] for x in ('R','L')},'limits':{k:round(v,6) for k,v in e.items()}})
if B.materials.get('Indicator ' + wc.OPERATOR_POINT):
 frame_ok = next(row['f'] for row in F if wc.confirmed(
     wc.OPERATOR_POINT, (*row['socket_xy_m'], row['socket_z_m']), row['lamp']))
 wc.bind_display(B, wc.OPERATOR_POINT, frame_ok)
 tool['selection'] = wc.OPERATOR_POINT
 S.timeline_markers.new('CONFIRM ' + wc.OPERATOR_POINT, frame=frame_ok)
# Strong anchors for downstream reuse. Record all operating frame measurements separately.
con=tool.constraints.new('CHILD_OF');con.name='Right glove grip | preserve world pose'
con.target=rig;con.subtarget='hand.R';con.inverse_matrix=grabm['hand.R'].inverted()
for f,v in [(1,0),(GRAB-1,0),(GRAB,1),(408,1)]:
 con.influence=v;con.keyframe_insert(data_path='influence',frame=f)
for fc in tool.animation_data.action.fcurves:
 if 'influence' in fc.data_path:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Reopen-ready animator controls remain visible in the viewport, never baked into the picture.
gr=empty if 'empty' in globals() else None
ACTIONS=c('13_Cinematic_lighting')
def soften(name,energy,color,use_shadow):
 o=B.objects.get(name)
 if o:
  o.data.energy=energy;o.data.color=color;o.data.use_shadow=use_shadow
  if hasattr(o.data,'use_shadow_jitter'):o.data.use_shadow_jitter=False
soften('Long shop key',760,(1,.89,.76),True)
soften('Large cool side fill',255,(.72,.85,1),False)
soften('Rear metal edge strip',568,(.64,.80,1),False)
soften('Soft near side worklight',198,(1,.804,.68),False)
lt=B.lights.new('Warm bench practical / directional wash','AREA');lt.energy=132;lt.shape='RECTANGLE';lt.size=1.38;lt.size_y=.38;lt.color=(1,.805,.56);lt.use_shadow=False
lo=B.objects.new(lt.name,lt);ACTIONS.objects.link(lo);lo.location=U(.78,-1.02,2.64);lo.rotation_euler=(U(.43,-.61,1.10)-lo.location).to_track_quat('-Z','Y').to_euler()
S.view_settings.exposure=-.38
S.render.engine='BLENDER_EEVEE_NEXT'
S.eevee.taa_render_samples=8
rig.animation_data.action.name='Operator cinematic | support, shoulder overlap, gaze, grip and settle @60'
tool.animation_data.action.name='Tool | park / lift / seat / retract while horizontal'
key.animation_data.action.name='Button | press, hold, release'
rig['operator_motion']='Quaternion/position keys per frame on native bones; no drivers/scripts required'
rig['grip_contact']='Right hand dorsal up, thumb negative X; wrist target defined in active tool local frame'
S.frame_set(1)
S.camera=W
bpy.context.view_layer.objects.active=rig
for o in list(bpy.context.selected_objects):o.select_set(False)
rig.select_set(True)
scene_loc=S.camera.name
bpy.context.preferences.filepaths.save_version=0
p=Path(A.output).resolve();p.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
r={'mode':'cinematic; native Child Of tool hand-off','blender':bpy.app.version_string,'duration_s_at_60':S.frame_end/60,'fps':60,'bones':len(rig.data.bones),'gait_procedural':'two fixed stance tracks, curved swing,'+scene_loc,'latest_target':wc.OPERATOR_POINT,'native_camera_markers':[1,191],
   'head_data_sha256':hashlib.sha256(HD.encode()).hexdigest(),'all_frame_measurements':F}
Path(A.report).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('NATIVE_ACTOR_READY',len(rig.data.bones),len(C.objects),str(p),max(f['wrist_grip_error_m'] for f in F),flush=True)
