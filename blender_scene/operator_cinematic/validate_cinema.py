"""An independent reopened-evaluated Blender audit from the source rig and target sockets."""
import json,math,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as uv
import bpy
import numpy as np
S=bpy.context.scene;B=bpy.data
args=sys.argv[sys.argv.index('--')+1:]
source=json.loads(Path(args[0]).read_text())['all_frame_measurements']
rig=B.objects['Operator / Edit rig'];tool=B.objects['Dark horizontal | socket origin'];node=B.materials['Dark horizontal signal'].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
ctrl=B.objects['Hold-to-run orange key'];keyc=tool.constraints['Right glove grip | preserve world pose']
assert len(B.libraries)==0 and len(rig.data.bones)==52 and S.frame_end==408 and S.render.fps==60
positions=[];errors=[];thumb=[];covered={}
gloves=B.objects['MH / Gloves']
assert all(g.name.startswith(('hand.', 'Hand', 'fore.')) for g in gloves.vertex_groups)
assert all(im.packed_file for im in B.images if im.source=='FILE' and im.filepath)
assert len(source)==S.frame_end
assert max(row['wrist_grip_error_m'] for row in source)<.001
assert all(max(row['limits'].values())<.001 for row in source)

# The solver drives the bones directly. Only the glove surface is sampled here.
# Avoid rebuilding the full subdivided wardrobe on each frame of the audit.
for obj in B.collections['11_Operator_movable_PPE_rig'].objects:
 if obj.type == 'MESH' and obj != gloves:
  obj.hide_viewport=True
sides=('R','L')
wrist_bend={s:[] for s in sides}
stride={s:[] for s in sides}
stance={s:[] for s in sides}
brace_gap=[]
grip_gap=[]

def check_coordination(frame):
 # Compare each wrist relative to its shoulder and each ankle relative to
 # its hip, so forward travel cannot masquerade as a same-side arm swing.
 bones=rig.pose.bones
 for s in sides:
  def at(name):return bones[name+'.'+s].head
  forearm=at('hand')-at('fore')
  palm=at('HandMiddle1')-at('hand')
  wrist_bend[s].append(math.degrees(forearm.angle(palm)))
  if frame<=115:
   stride[s].append((at('hand').y-at('upper').y,at('boot').y-at('thigh').y))
  if frame>=126:stance[s].append(tuple(at('boot')))
 # Sample the actual deformed glove in the approach and at full load.
 if not (140<=frame<=192 or frame in (230,289,315,330,390)):return
 g=gloves.evaluated_get(bpy.context.evaluated_depsgraph_get())
 xyz=np.empty(len(g.data.vertices)*3,dtype=np.float32)
 g.data.vertices.foreach_get('co',xyz)
 world=np.asarray(g.matrix_world)
 points=xyz.reshape((-1,3))@world[:3,:3].T+world[:3,3]
 if frame>=162:
  left=points[(points[:,0]<.1)&(points[:,1]>-.85)]
  brace_gap.append(1000*(left[:,2].min()-.86))
 # Grip outer envelope includes the ridges. Allow slight glove compression.
 local=np.asarray(tool.matrix_world.inverted())
 grip=points[points[:,0]>.22]@local[:3,:3].T+local[:3,3]
 grip=grip[(grip[:,1]>-.411)&(grip[:,1]<-.235)]
 if len(grip):
  radius=np.hypot(grip[:,0],grip[:,2]-.083)
  grip_gap.append(1000*(radius.min()-.036))

for f in range(1,409):
 S.frame_set(f);p=source[f-1];loc=tool.matrix_world.translation
 check_coordination(f)
 ref=Vector((*p['socket_xy_m'],p['socket_z_m']))
 e=(loc-ref).length
 errors.append(e)
 positions.append((f,tuple(loc),ctrl.location.z,node.default_value,keyc.influence))
 if f>=192:
  w=(rig.matrix_world@rig.pose.bones['hand.R'].head)
  assert (w-tool.matrix_world@Vector((-.069,-.318,.169))).length<.003,(f,list(w),list(loc))
 if f in (1,45,96,132,170,190):
  c=B.objects['Cinema A / low walking and grasp']
  obj=[rig.pose.bones['head'].head,rig.pose.bones['boot.L'].head,rig.pose.bones['boot.R'].head]
  o=[uv(S,c,rig.matrix_world@p) for p in obj]
  covered[f]=[tuple(round(float(k),4) for k in v) for v in o]
 if f in (315,330):
  # Sample the deformed thumb pad above the active switch in tool coordinates.
  b=gloves.evaluated_get(bpy.context.evaluated_depsgraph_get())
  world_to_key=ctrl.matrix_world.inverted()@b.matrix_world
  points=[world_to_key@v.co for v in b.data.vertices]
  v=min(points,key=lambda p:(p-Vector((0,0,.0065))).length)
  thumb.append([f,round(v.xy.length*1000,2),round((v.z-.0065)*1000,2)])
assert max(errors)<.0015,max(errors)
assert all(v[4]==(0 if v[0]<192 else 1) for v in positions)
seat=next(f for f,u,b,l,i in positions if f>254 and abs(u[2]-.972)<.0002)
press=next(f for f,u,b,l,i in positions if b<.118)
light=next(f for f,u,b,l,i in positions if l>1)
assert seat<press<light and max(a[1] for a in thumb)<10
assert max(abs(row[2]) for row in thumb)<3,thumb
assert all(0<u<1 and 0<v<1 and depth>0 for frame in covered.values() for u,v,depth in frame)
assert len([m for m in S.timeline_markers if m.camera])==2
coordination={}
for side in sides:
 corr=float(np.corrcoef(np.asarray(stride[side]).T)[0,1])
 drift=float(np.linalg.norm(np.ptp(np.array(stance[side]),axis=0))*1000)
 bend=max(wrist_bend[side])
 # Regression limits for this shot, not ergonomic or safety thresholds.
 assert corr<-.65 and drift<1 and bend<36,(side,corr,drift,bend)
 coordination[side]={'arm_leg_correlation':round(corr,3),
                     'max_forearm_palm_angle_deg':round(bend,2),
                     'planted_ankle_drift_mm':round(drift,4)}
assert max(map(abs,brace_gap))<2,brace_gap
assert -3<min(grip_gap)<2,min(grip_gap)
r={'frames':408,'coordination':coordination,
   'min_grip_envelope_gap_mm':round(float(min(grip_gap)),2),
   'left_support_gap_mm':[round(float(x),2) for x in (min(brace_gap),max(brace_gap))],
   'camera_cuts':1,'native_rig':'52 editable bones and fitted gloves; Child Of tool space switch',
   'socket_switch_light':[seat,press,light],'max_space_switch_error_mm':round(max(errors)*1000,4),
   'thumb_pairs_xy_and_clearance_mm':thumb,'wide_camera_projection_samples':covered}
Path(args[1]).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print('CINEMA_QC',json.dumps(r,ensure_ascii=False),flush=True)
