"""Add the reusable native operator action to the existing Blender workcell.
Use with: blender -b station.blend --python add_cinematic_operator.py -- --output ...
All units in metres; operator faces +Y. The existing workcell is not remeshed.
"""
import argparse,json,math,sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import workcell as wc

import bpy
from mathutils import Matrix, Quaternion, Vector

def args():
 q=argparse.ArgumentParser()
 q.add_argument('--output',default='sop_workcell_operator.blend')
 q.add_argument('--assets',type=Path,default=Path(__file__).resolve().parents[1]/'assets')
 q.add_argument('--report',default='operator_validation.json')
 return q.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
A=args(); ASSETS=A.assets
S=bpy.context.scene; B=bpy.data
S.render.fps=60;S.frame_start=1;S.frame_end=408
S['operator_note']='V5: asymmetric transfer, heel-toe locking, settle, open then grip, Child Of hand switch, separate press and lamp. Demonstration only.'
S['operator_asset']='MakeHuman hm08 | see CREDITS.md'
def U(x,y,z):return Vector((x,y,z))
def sm(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def lerp(a,b,u):return a*(1-u)+b*u
def c(name,pa=S.collection):
 o=B.collections.new(name);pa.children.link(o);return o
with B.libraries.load(str(ASSETS / 'operator.blend')) as (_, loaded):
 loaded.collections=['11_Operator_movable_PPE_rig']
C=loaded.collections[0]
S.collection.children.link(C)
D=c('12_Action_cameras_and_controls')
rig=C.objects['Operator / Edit rig']
rest={b.name:(b.head_local.copy(), b.tail_local.copy(), b.parent.name if b.parent else None)
      for b in rig.data.bones}
grip=B.materials['Soft-touch fixture rubber']
def obj(name,verts,faces,mat,col,smooth):
 data=B.meshes.new(name);data.from_pydata(verts,[],faces);data.materials.append(mat)
 o=B.objects.new(name,data);col.objects.link(o)
 return o

def hand_basis(side):
 # Palm axis from wrist to MCP, with the index on the thumb side.
 wrist=rest['hand.'+side][0]
 x=(rest['HandMiddle1.'+side][0]-wrist).normalized()
 y=rest['HandIndex1.'+side][0]-rest['HandPinky1.'+side][0]
 z=x.cross(y).normalized()
 if side=='L':z=-z
 return Matrix((x,z.cross(x),z)).to_quaternion()
palm={s:hand_basis(s) for s in ('R','L')}

def trigger(t):
 return (.18*sm(4.94,5.065,t)+.82*sm(5.065,5.15,t))*(1-sm(5.71,5.87,t))

def fingers(mats,side,q,wrist,t,tool_q,tp):
 # Rotate each phalanx about its fitted joint. Four fingers roll around
 # the grip in sequence. The thumb follows the moving button separately.
 h='hand.'+side
 for finger,delay in zip(('Index','Middle','Ring','Pinky','Thumb'),(0,.035,.061,.087,0)):
  close=sm(2.84+delay,3.07+delay,t) if side=='R' else 0
  rotation=q
  parent=h
  start=wrist
  for k in range(3):
   name='Hand'+finger+str(k+1)+'.'+side
   a,b,_=rest[name]
   joint=start+rotation@(a-rest[parent][0])
   base=q@(b-a)
   if close:
    if finger=='Thumb':
     target=U(*[(-.044,-.263,.144),(-.023,-.245,.147),(.002,-.246,.135-.008*trigger(t))][k])
     direction=tp+tool_q@target-joint
    else:
     angle=(1.25,1.95,2.53)[k] if finger!="Pinky" else (.75,1.45,2.03)[k]
     direction=tool_q@U(math.cos(angle),0,-math.sin(angle))
    rotation=Quaternion().slerp(base.rotation_difference(direction),close)@q
   mats[name]=neutral(name,rotation,joint)
   parent=name;start=joint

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
park=U(.195,-.785,.859); dock=Vector(B.objects[wc.OPERATOR_POINT].location);dock.z=wc.SOCKET_Z
wrist_local=U(-.069,-.318,.149)
mark=U(.16,-1.156,0)
def saddle(x):
 p=U(x,-.785,.886)
 vertices=[p+U(a*.034,b*.039,c*.022) for c in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 o=obj('Removable rubber pickup support',vertices,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],grip,D,False)
 m=o.modifiers.new('Rubber edge radius','BEVEL');m.width=.008;m.segments=4
saddle(.386);saddle(.541)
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
  p.rotation_mode='QUATERNION';p.matrix_basis=m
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
       .914-.011*pendulum-.011*settle-plant-.020*reach+body_breath)
 for side,sg in [('R',1),('L',-1)]:
  ap,_=foot(t,side)
  d2=(ap.y-hip.y)**2+(ap.x-hip.x-sg*.093)**2
  safe=ap.z+math.sqrt(max(.0,.847**2-d2))-.008
  hip.z=min(hip.z,safe)
 counter=.089*math.sin((t-.07)*math.tau/.934)*pendulum
 yaw=counter-.21*reach+.15*working
 settle_lean=.046*settle+.036*math.sin((t-2.0)*math.pi*2.15)*settle
 lean=.050*pendulum+.169*reach+.127*working+settle_lean+body_breath
 bodyQ=Quaternion((0,0,1),yaw)@Quaternion((0,1,0),-.055*support+.037*reach)@Quaternion((1,0,0),-lean)
 hipQ=Quaternion((0,1,0),.042*support)@Quaternion((0,0,1),-.055*math.sin(t*math.tau/.934)*pendulum)
 def core(v):return hip+bodyQ@(v-U(0,0,.923))
 def hipcore(v):return hip+hipQ@(v-U(0,0,.923))
 mats={}
 mats['pelvis']=neutral('pelvis',hipQ,hipcore(rest['pelvis'][0]))
 for bone in ('spine','spine1','spine2','neck','clavicle.R','clavicle.L'):
  mats[bone]=neutral(bone,bodyQ,core(rest[bone][0]))
 tp,theta=get_tool(t);tq=Quaternion((0,0,1),theta);wt=tp+tq@wrist_local
 hcore=core(rest['head'][0])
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
  toe='ToeBase.'+side
  mats[toe]=neutral(toe,b,ae+b@(rest[toe][0]-rest['boot.'+side][0]))
  shoulder=core(rest['upper.'+side][0])
  sway=sg*math.sin((t-.075)*math.tau/.934)*pendulum
  rest_w=shoulder+U(sg*.046+sg*.012*support,.15*sway-.029*settle,-.488+.022*abs(sway))
  # Relaxed arms with palms toward the thighs, then pronate for contact.
  air_q=Quaternion((1,0,0),-1.34+.30*sway)@Quaternion((0,1,0),sg*1.12)@Quaternion((0,0,1),math.pi/2)@palm[side]
  if side=='R':
   le=sm(2.12,2.94,t)
   approach=wt+U(.023,-.038,.082)*(1-sm(2.61,2.96,t))
   aim=lerp(rest_w,approach,le); wq=air_q.slerp(tq@Quaternion((0,1,0),.32)@palm[side],le)
  else:
   # Visual stabilising hand on the clear front apron, outside the working tool path.
   le=sm(2.02,2.62,t)
   aim=lerp(rest_w,U(-.038,-.907,.932),le)
   wq=air_q.slerp(Quaternion((0,0,1),1.79)@Quaternion((0,1,0),.114)@palm[side],le)
  l1=(rest['upper.'+side][1]-rest['upper.'+side][0]).length; l2=(rest['fore.'+side][1]-rest['fore.'+side][0]).length
  el,wr,e=solve(shoulder,aim,l1,l2,U(sg*(.15+.46*le-1.23*le*sm(3.35,4.1,t) if side=="R" else .15+.46*le),-.95,-.81))
  mats['upper.'+side]=M(orient_from_rest('upper.'+side,shoulder,el),shoulder)
  mats['fore.'+side]=M(orient_from_rest('fore.'+side,el,wr),el)
  mats['hand.'+side]=neutral('hand.'+side,wq,wr)
  fingers(mats,side,wq,wr,t,tq,tp)
  wrists[side]=wr;kerr['arm.'+side]=e
 return mats,wt,tp,theta,kerr,wrists,knees,ankles
def cam(n,p,q,l):
 d=B.cameras.new(n);o=B.objects.new(n,d);D.objects.link(o);o.location=p
 o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=l;d.clip_start=.025
 d.sensor_fit='HORIZONTAL';return o
W=cam('Cinema A / low walking and grasp',(2.71,-1.84,1.91),(.425,-.93,1.063),40)
T=cam('Cinema B / settle and operate',(1.56,-.149,1.641),(.580,-.673,1.054),64)
portrait=cam('CAM_OPERATOR',(1.85,-.092,1.655),(.265,-.918,1.263),57)
portrait.data.dof.use_dof=True
portrait.data.dof.focus_distance=(portrait.location-Vector((.34,-.82,1.305))).length
portrait.data.dof.aperture_fstop=7.1
def cine_frame(o,p,q,l,f,focus,fs):
 o.location=p;o.rotation_euler=(Vector(q)-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.lens=l;o.data.dof.use_dof=True;o.data.dof.focus_distance=(o.location-Vector(focus)).length
 o.data.dof.aperture_fstop=fs;o.data.dof.aperture_blades=8
 for n in ('location','rotation_euler'):o.keyframe_insert(data_path=n,frame=f)
 for n in ('lens','dof.focus_distance'):o.data.keyframe_insert(data_path=n,frame=f)
for f,p,q,l,fo in [
 (1,(2.74,-1.77,1.78),(.387,-1.39,.988),33,(.32,-1.73,1.17)),
 (82,(2.64,-1.72,1.81),(.395,-1.17,1.012),35,(.28,-1.43,1.14)),
 (135,(2.44,-1.96,1.67),(.289,-.938,.995),41,(.32,-1.13,1.09)),
 (190,(2.34,-1.89,1.82),(.33,-.90,1.00),42,(.54,-.789,.98))]:
 cine_frame(W,p,q,l,f,fo,5.0)
for f,p,q,l,fo in [
 (191,(1.77,-.252,1.725),(.584,-.690,1.072),54,(.584,-.744,1.105)),
 (263,(1.66,-.200,1.675),(.581,-.644,1.051),59,(.585,-.622,1.08)),
 (319,(1.53,-.265,1.646),(.56,-.721,1.067),57,(.583,-.714,1.074)),
 (408,(1.519,-.262,1.642),(.557,-.719,1.065),57,(.585,-.683,1.088))]:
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
 press=trigger(t)
 lamp=sm(5.17,5.28,t)*(1-sm(5.86,5.98,t))
 key.location.z=.120-.0063*press
 key.keyframe_insert(data_path='location',frame=frame)
 led.default_value=.18+lamp*4.0;led.keyframe_insert(data_path='default_value',frame=frame)
 lm.diffuse_color=(*[lerp(a,b,lamp) for a,b in zip((.021,.033,.012),(.63,1.0,.15))],1)
 lm.keyframe_insert(data_path='diffuse_color',frame=frame)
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
anim=tool.animation_data
if hasattr(anim.action,'fcurves'):
 curves=anim.action.fcurves
else:
 from bpy_extras.anim_utils import action_get_channelbag_for_slot
 curves=action_get_channelbag_for_slot(anim.action,anim.action_slot).fcurves
for fc in curves:
 if 'influence' in fc.data_path:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
# Reopen-ready animator controls remain visible in the viewport, never baked into the picture.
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
S.view_settings.exposure=-.81
S.render.engine='CYCLES'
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
   'character':'MakeHuman hm08 / MPFB','all_frame_measurements':F}
Path(A.report).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('NATIVE_ACTOR_READY',len(rig.data.bones),len(C.objects),str(p),max(f['wrist_grip_error_m'] for f in F),flush=True)
