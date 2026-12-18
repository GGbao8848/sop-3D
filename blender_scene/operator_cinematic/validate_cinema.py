"""An independent reopened-evaluated Blender audit from the source rig and target sockets."""
import json,math,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as uv
import bpy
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
for f in range(1,409):
 S.frame_set(f);p=source[f-1];loc=tool.matrix_world.translation
 ref=Vector((*p['socket_xy_m'],p['socket_z_m']))
 e=(loc-ref).length
 errors.append(e)
 positions.append((f,tuple(loc),ctrl.location.z,node.default_value,keyc.influence))
 if f>=192:
  w=(rig.matrix_world@rig.pose.bones['hand.R'].head)
  assert (w-tool.matrix_world@Vector((-.069,-.318,.149))).length<.003,(f,list(w),list(loc))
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
r={'frames':408,'camera_cuts':1,'native_rig':'52 editable bones and fitted gloves; Child Of tool space switch',
   'socket_switch_light':[seat,press,light],'max_space_switch_error_mm':round(max(errors)*1000,4),
   'thumb_pairs_xy_and_clearance_mm':thumb,'wide_camera_projection_samples':covered}
Path(args[1]).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print('CINEMA_QC',json.dumps(r,ensure_ascii=False),flush=True)
