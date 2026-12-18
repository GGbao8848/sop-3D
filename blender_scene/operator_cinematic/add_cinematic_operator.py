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
S['operator_note']='V7: CMU 16_34, 15_06, 62_04 and UJI glove, planted stance, shoulder and hand IK, separate press and lamp. Demonstration only.'
S['operator_asset']='MakeHuman hm08 | see CREDITS.md'
# Older standalone workcells may predate the motion credits.
credits=B.texts.get('CREDITS.md') or B.texts.new('CREDITS.md')
credits.clear()
credits.write((ASSETS / 'CREDITS.md').read_text(encoding='utf8'))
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

operation=json.loads((ASSETS/'operation.json').read_text(encoding='utf8'))
def cap(name,t):
 return operation[name][round(t*wc.FPS)]
def trigger(t):
 return cap('press',t)*(1-cap('unpress',t))

def fingers(mats,side,q,wrist,t,tool_q):
 # Rotate each phalanx about its fitted joint. Four fingers roll around
 # the grip in sequence. The thumb follows the moving button separately.
 h='hand.'+side
 for finger,delay in zip(('Index','Middle','Ring','Pinky','Thumb'),(0,.035,.061,.087,0)):
  close=cap(finger,t) if finger!="Thumb" and side=="R" else 0
  if side=='R' and finger=='Thumb':close=cap('thumb',t)
  rotation=q
  parent=h
  start=wrist
  for k in range(3):
   name='Hand'+finger+str(k+1)+'.'+side
   a,b,_=rest[name]
   joint=start+rotation@(a-rest[parent][0])
   base=q@(b-a)
   if finger!='Thumb':
    # Soft resting curl while walking. Open before reaching the work surface.
    ease=1-sm(2.05 if side=='R' else 1.87,2.46,t)
    rotation=q@palm[side].inverted()@ry(ease*(.06,.33,.52)[k])@palm[side]
   if close:
    if finger=='Thumb':
     target=U(*[(-.044,-.263,.144),(-.023,-.245,.147),(.002,-.246,.135-.008*trigger(t))][k])
     direction=wrist+tool_q@(target-wrist_local)-joint
    else:
     angle={'Index':(.963,1.55,2.04),'Middle':(1.011,1.55,2.21),
            'Ring':(.853,1.53,2.09),'Pinky':(.54,1.16,1.73)}[finger][k]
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
wrist_local=U(-.069,-.318,.169)

def saddle(x):
 p=U(x,-.785,.886)
 vertices=[p+U(a*.034,b*.039,c*.022) for c in (-1,1) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 o=obj('Removable rubber pickup support',vertices,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],grip,D,False)
 m=o.modifiers.new('Rubber edge radius','BEVEL');m.width=.008;m.segments=4
saddle(.386);saddle(.584)
def get_tool(t):
 # Animate the grip pivot, not the tip: orient in transit, then seat vertically.
 # Leave enough shaft clearance for the 11 locator heads during the sweep.
 heading=.55
 theta=lerp(math.pi/2,heading,cap('turn',t))
 a=park+rz(math.pi/2)@wrist_local
 b=dock+rz(heading)@wrist_local
 transfer=cap('carry',t)
 wrist=lerp(a,b,transfer)
 wrist.z=a.z+(b.z-a.z+.073)*cap('up',t)-.073*cap('down',t)
 wrist.y-=.072*math.sin(math.pi*transfer)
 wrist.x+=.031*math.sin(math.pi*transfer)
 wrist+=U(0,0,.072)*cap('lift',t)+U(-.027,-.015,0)*cap('out',t)
 return wrist-rz(theta)@wrist_local,theta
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
  previous=p.rotation_quaternion.copy()
  p.rotation_mode='QUATERNION';p.matrix_basis=m
  if frame>1 and p.rotation_quaternion.dot(previous)<0: p.rotation_quaternion.negate()
  p.keyframe_insert(data_path='location',frame=frame,group=name)
  p.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
  # Scale is always 1: pressure does not stretch the limbs or tool.
# Shoulder-relative arm paths, foot rolls and weight transfer retargeted from
# the CMU slow walk/stop. The final sample is the standing workstation pose.
walk=json.loads((ASSETS/'approach.json').read_text(encoding='utf8'))
assert walk['fps']==wc.FPS
def rx(a): return Quaternion((1,0,0),a)
def ry(a): return Quaternion((0,1,0),a)
def rz(a): return Quaternion((0,0,1),a)
def rot(v): return rz(v.z)@ry(v.y)@rx(v.x)

def pose(t):
 i=min(round(t*wc.FPS),len(walk['hip'])-1)
 def track(part):return Vector(walk[part][i])
 # The head finds the handle before the hand arrives. The hips counterbalance
 # a forward hinge, then transfer load toward the supporting left hand.
 brace=cap('brace',t)
 reach=cap('lean',t)*(1-cap('straight',t))
 carry=cap('up',t)*(1-cap('down',t))
 work=cap('work',t)
 load=cap('load',t)*(1-cap('relax',t))
 release=cap('release',t)
 breath=.02*cap('base',t)[0]*work
 hip=track('hip')+U(.017*brace+.025*reach-.018*carry+.009*load-.016*release,
                    -.012*brace-.018*reach-.01*load-.012*release,
                    -.012*brace-.016*reach+.004*carry-.011*load+.004*release+breath)
 hp=track('pelvis')+U(-.066*brace-.045*reach-.035*load,.024*reach,-.065*reach+.049*work)
 chest=track('chest')+U(-.172*brace-.117*reach-.056*work-.062*load+.047*release+breath,
                         .063*reach-.041*carry+.033*load,
                         -.129*reach+.114*work+.043*carry)
 # Build along the spine, preserving the distance between successive joints.
 mats={}
 orientation={}
 def place(name,q,pos=None):
  a,b,parent=rest[name]
  if pos is None:
   pos=mats[parent].translation+orientation[parent]@(a-rest[parent][0])
  orientation[name]=q
  mats[name]=neutral(name,q,pos)
  return pos
 chest+=Vector(cap('torso',t))*work
 hp+=Vector(cap('base',t))*(.4*work)
 hipQ=rot(hp)
 place('pelvis',hipQ,hip+hipQ@(rest['pelvis'][0]-U(0,0,.923)))
 for bone,amount in [('spine',.42),('spine1',.74),('spine2',1.)]:
  place(bone,rot(lerp(hp,chest,amount)))
 look=cap('head',t)
 change=cap('look',t)
 nod=-cap('neck',t)[0]*work
 gaze=track('head')+U(-.486*look-.101*reach-.081*load-.044*change-nod+.082*release,
                       -.064*reach+.025*work,-.51*look+.092*change)
 place('neck',rot(lerp(chest,gaze,.39)))
 place('head',rot(gaze))
 tp,theta=get_tool(t);tq=rz(theta);wt=tp+tq@wrist_local
 kerr={};wrists={};knees={};ankles={}
 for side,sg in [('R',1),('L',-1)]:
  def bone(n):return n+'.'+side
  def length(n):return (rest[bone(n)][1]-rest[bone(n)][0]).length
  a=walk[bone('boot')][i]
  u=hip+hipQ@(rest[bone('thigh')][0]-U(0,0,.923))
  k,ae,e=solve(u,Vector(a[:3]),length('thigh'),length('shin'),U(.14*sg,1,0))
  kerr['leg.'+side]=e;knees[side]=k;ankles[side]=ae
  mats[bone('thigh')]=M(orient_from_rest(bone('thigh'),u,k),u)
  mats[bone('shin')]=M(orient_from_rest(bone('shin'),k,ae),k)
  place(bone('boot'),rz(a[4])@rx(a[3]),ae)
  place(bone('ToeBase'),orientation[bone('boot')])
  # Shoulder girdle advances ahead of extension, rises under load and relaxes
  # after contact. Do not stretch a disconnected shoulder toward the target.
  right=side=='R'
  swing=track(bone('arm'))
  forward=(.16*reach+.16*carry+.21*work if right else .29*brace)
  up=(.16*carry+.065*work+.071*release if right else -.041*brace)
  cq=rot(chest)@rz(sg*(.41*swing.y+forward))@ry(-sg*up)
  clav=place(bone('clavicle'),cq)
  shoulder=clav+cq@(rest[bone('upper')][0]-rest[bone('clavicle')][0])
  rest_w=shoulder+swing
  air_q=rx(-1.38+1.99*swing.y)@ry(sg*1.23)@rz(math.pi/2)@palm[side]
  if right:
   le=cap('right',t)
   # Clear the bench lip with the fingertips before translating over it.
   arc=math.sin(math.pi*le)
   aim=lerp(rest_w,wt,le)+U(.033,-.021,.100)*arc
   aim.z+=.069*cap('clear',t)*(1-cap('lower',t))
   wq=air_q.slerp(tq@ry(.32)@palm[side],cap('rotateR',t))
  else:
   le=cap('left',t)
   arc=math.sin(math.pi*le)
   aim=lerp(rest_w,U(-.108,-.915,.9735),le)+U(-.027,-.046,.108)*arc
   wq=air_q.slerp(rz(1.70)@ry(.368)@palm[side],cap('rotateL',t))
  # The elbow moves on the two-bone IK circle. Bias its plane toward the
  # palm axis to avoid sideways wrist flexion during the change of heading.
  palm_axis=wq@((rest[bone('HandMiddle1')][0]-rest[bone('hand')][0]).normalized())
  loose=U(sg*.17,-1,-.37)
  guide=-palm_axis+U(sg*.055,-.08,-.27)
  pole=lerp(loose,guide,le)
  el,wr,e=solve(shoulder,aim,length('upper'),length('fore'),pole)
  mats[bone('upper')]=M(orient_from_rest(bone('upper'),shoulder,el),shoulder)
  mats[bone('fore')]=M(orient_from_rest(bone('fore'),el,wr),el)
  place(bone('hand'),wq,wr)
  fingers(mats,side,wq,wr,t,tq)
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
 (1,(2.80,-2.12,1.68),(.275,-1.877,.945),34,(.18,-2.38,1.18)),
 (82,(2.64,-1.89,1.76),(.354,-1.17,1.012),35,(.28,-1.43,1.14)),
 (135,(2.44,-1.96,1.67),(.289,-.938,.995),41,(.32,-1.13,1.09)),
 (190,(2.34,-1.89,1.82),(.33,-.90,1.00),42,(.54,-.789,.98))]:
 cine_frame(W,p,q,l,f,fo,5.0)
for f,p,q,l,fo in [
 (191,(1.77,-.252,1.725),(.510,-.730,1.155),49,(.584,-.744,1.105)),
 (263,(1.66,-.200,1.675),(.543,-.739,1.101),55,(.585,-.622,1.08)),
 (319,(1.53,-.265,1.646),(.579,-.794,1.077),57,(.583,-.714,1.074)),
 (408,(1.519,-.262,1.642),(.558,-.789,1.077),57,(.585,-.683,1.088))]:
 cine_frame(T,p,q,l,f,fo,8.0)
for m in list(S.timeline_markers):S.timeline_markers.remove(m)
for fr,n,k in [(1,'01 | Weight shift, settle and grasp',W),(191,'02 | Lift, seat, press, confirm',T)]:
 m=S.timeline_markers.new(n,frame=fr);m.camera=k
for fr,n in [(18,'left heel contact'),(48,'right heel contact'),(84,'left foot forward'),(118,'right foot settles'),(171,'fingers roll over black grip'),(192,'hold state attaches to right wrist'),(289,'socket seated'),(306,'switch movement'),(316,'indicator cue'),(364,'release and lift')]:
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
r={'mode':'cinematic; native Child Of tool hand-off','blender':bpy.app.version_string,'duration_s_at_60':S.frame_end/60,'fps':60,'bones':len(rig.data.bones),'gait_procedural':'CMU 16_34 retargeted approach and stance, '+scene_loc,'latest_target':wc.OPERATOR_POINT,'native_camera_markers':[1,191],
   'character':'MakeHuman hm08 / MPFB','all_frame_measurements':F}
Path(A.report).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('NATIVE_ACTOR_READY',len(rig.data.bones),len(C.objects),str(p),max(f['wrist_grip_error_m'] for f in F),flush=True)
