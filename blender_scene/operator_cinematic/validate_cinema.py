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
assert len(B.libraries)==0 and len(rig.data.bones)==16 and S.frame_end==408 and S.render.fps==60
positions=[];errors=[];thumb=[];covered={}
for f in range(1,409):
 S.frame_set(f);p=source[f-1];loc=tool.matrix_world.translation
 ref=Vector((*p['socket_xy_m'],p['socket_z_m']))
 e=(loc-ref).length
 errors.append(e)
 positions.append((f,tuple(loc),ctrl.location.z,node.default_value,keyc.influence))
 if f>=192:
  w=(rig.matrix_world@rig.pose.bones['hand.R'].head)
  assert (w-tool.matrix_world@Vector((0,-.335,.148))).length<.003,(f,list(w),list(loc))
 if f in (1,45,96,132,170,190):
  c=B.objects['Cinema A / low walking and grasp']
  obj=[rig.pose.bones['head'].head,rig.pose.bones['boot.L'].head,rig.pose.bones['boot.R'].head]
  o=[uv(S,c,rig.matrix_world@p) for p in obj]
  covered[f]=[tuple(round(float(k),4) for k in v) for v in o]
 if f in (315,330):
  b=B.objects['R glove / thumb'].evaluated_get(bpy.context.evaluated_depsgraph_get())
  V=[b.matrix_world@v.co for v in b.data.vertices][-10:];kb=ctrl.matrix_world.translation+Vector((0,0,ctrl.dimensions.z/2))
  mid=sum(V,Vector())/len(V);thumb.append([f,round((mid.xy-kb.xy).length*1000,2),round((min(v.z for v in V)-kb.z)*1000,2)])
assert max(errors)<.0015,max(errors)
assert all(v[4]==(0 if v[0]<192 else 1) for v in positions)
seat=next(f for f,u,b,l,i in positions if f>254 and abs(u[2]-.972)<.0002)
press=next(f for f,u,b,l,i in positions if b<.118)
light=next(f for f,u,b,l,i in positions if l>1)
assert seat<press<light and max(a[1] for a in thumb)<15
r={'frames':408,'camera_cuts':1,'native_rig':'16 editable bones and hand morphs; Child Of tool space switch',
   'socket_switch_light':[seat,press,light],'max_space_switch_error_mm':round(max(errors)*1000,4),
   'thumb_pairs_xy_and_clearance_mm':thumb,'wide_camera_projection_samples':covered}
Path(args[1]).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print('CINEMA_QC',json.dumps(r,ensure_ascii=False),flush=True)
